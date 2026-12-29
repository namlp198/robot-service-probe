"""Compare the schematic netlist with checks/expected_nets.yaml, pin by pin.

Usage:
    python checks/check_netlist.py [schematic.kicad_sch] [--expected file.yaml]

Exports the netlist with kicad-cli, then reports every missing, extra or wrong
connection, wrong value, wrong part number and unlisted component.
Exit code: 0 = identical, 1 = differences found, 2 = the check could not run.
Needs Python 3.9+ and PyYAML.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"


def find_cli():
    """Return the path of kicad-cli: KICAD_CLI, then PATH, then the default folder."""
    for candidate in (os.environ.get("KICAD_CLI"), shutil.which("kicad-cli"), DEFAULT_CLI):
        if candidate and Path(candidate).is_file():
            return candidate
    sys.exit("kicad-cli not found; set KICAD_CLI")


def export_netlist(schematic):
    """Export the netlist as XML and return its root element."""
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "netlist.xml"
        run = subprocess.run(
            [find_cli(), "sch", "export", "netlist", "--format", "kicadxml",
             "-o", str(target), str(schematic)],
            capture_output=True, text=True)
        if run.returncode or not target.is_file():
            print(run.stdout, run.stderr, file=sys.stderr)
            sys.exit(2)
        return ET.parse(target).getroot()


class UniqueKeyLoader(yaml.SafeLoader):
    """YAML loader that rejects duplicate keys instead of keeping the last one."""

    def construct_mapping(self, node, deep=False):
        keys = [self.construct_object(k, deep=deep) for k, _ in node.value]
        doubles = {k for k in keys if keys.count(k) > 1}
        if doubles:
            raise yaml.YAMLError(f"duplicate keys {doubles} at line {node.start_mark.line + 1}")
        return super().construct_mapping(node, deep=deep)


def short(name):
    """Remove the sheet path: /Power/PGATE -> PGATE."""
    return name if name.startswith("unconnected-") else name.rsplit("/", 1)[-1]


def build_expected(spec, errors):
    """Return {pin: net} and {ref: value} from the YAML file."""
    pins, values = {}, {}

    def add(pin, net):
        if pins.get(pin, net) != net:
            errors.append(f"YAML: {pin} is listed on both {pins[pin]} and {net}")
        pins[pin] = net

    for net, members in spec["nets"].items():
        for pin in members:
            add(pin, net)
    for ref, (value, net1, net2) in spec["polarised"].items():
        values[ref] = str(value)
        add(f"{ref}.1", net1)
        add(f"{ref}.2", net2)
    for pin in spec["unconnected"]:
        if pin in pins:
            errors.append(f"YAML: {pin} is both connected and unconnected")
        pins[pin] = None
    return pins, values


def compare(spec, root):
    """Return the list of differences and a few counters."""
    errors = []
    expected, values = build_expected(spec, errors)

    parts = {c.get("ref"): c for c in root.iter("comp")}
    actual, function, full_names = {}, {}, defaultdict(set)
    for net in root.iter("net"):
        name = short(net.get("name"))
        full_names[name].add(net.get("name"))
        nodes = net.findall("node")
        for node in nodes:
            pin = f"{node.get('ref')}.{node.get('pin')}"
            actual[pin] = None if net.get("name").startswith("unconnected-") else name
            function[pin] = node.get("pinfunction") or ""
    for name, full in full_names.items():
        if len(full) > 1:
            errors.append(f"net {name}: the same name is used by separate nets {sorted(full)}")

    # Two-pin parts without polarity: accept both orientations.
    for ref, (value, net1, net2) in spec["two_pin"].items():
        values[ref] = str(value)
        got = (actual.get(f"{ref}.1"), actual.get(f"{ref}.2"))
        if ref in parts and sorted(map(str, got)) != sorted((net1, net2)):
            errors.append(f"{ref}: expected between {net1} and {net2}, found {got[0]} and {got[1]}")
        for pin in ("1", "2"):
            listed = expected.pop(f"{ref}.{pin}", None)
            if listed and listed not in (net1, net2):
                errors.append(f"YAML: {ref}.{pin} contradicts its two_pin entry")
            if listed and actual.get(f"{ref}.{pin}") != listed:
                errors.append(f"{ref}.{pin}: expected {listed}, found {actual.get(f'{ref}.{pin}')}")

    checked = {f"{ref}.{p}" for ref in spec["two_pin"] for p in "12"}
    for pin, net in expected.items():
        if pin not in actual:
            errors.append(f"{pin}: missing in the schematic, expected {net or 'unconnected'}")
        elif actual[pin] != net:
            errors.append(f"{pin}: expected {net or 'unconnected'}, "
                          f"found {actual[pin] or 'unconnected'}")
    for pin in sorted(set(actual) - set(expected) - checked):
        errors.append(f"{pin}: extra pin on {actual[pin] or 'no net'}, not in the YAML file")

    # Every net name in the schematic must be known, and the reverse.
    known = set(spec["nets"])
    used = {n for n in actual.values() if n}
    for name in sorted(used - known):
        errors.append(f"net {name}: not in the YAML file")
    for name in sorted(known - used):
        errors.append(f"net {name}: missing in the schematic")

    # Components, values, part numbers, fitted state.
    listed = {p.split(".")[0] for p in expected} | set(spec["two_pin"]) | set(spec["no_pins"])
    for ref in sorted(set(parts) - listed):
        errors.append(f"{ref}: component is not in the YAML file")
    for ref in sorted(listed - set(parts)):
        errors.append(f"{ref}: component is missing in the schematic")
    for ref, value in values.items():
        if ref in parts and parts[ref].findtext("value") != value:
            errors.append(f"{ref}: expected value {value}, found {parts[ref].findtext('value')}")
    for ref, mpn in spec["mpn"].items():
        found = {f.get("name"): f.text for f in parts[ref].iter("field")} if ref in parts else {}
        if found.get("MPN") != mpn:
            errors.append(f"{ref}: expected MPN {mpn}, found {found.get('MPN')}")
    absent = {ref for ref, part in parts.items()
              if any(p.get("name") == "dnp" for p in part.findall("property"))}
    if absent != set(spec["not_fitted"]):
        errors.append(f"not fitted: expected {sorted(spec['not_fitted'])}, found {sorted(absent)}")

    # Brief table 2.1, by pin name.
    gpio = spec["gpio"]
    for net, number in gpio["map"].items():
        names = {0: ["IO0"], 19: ["USB_D-", "IO19"], 20: ["USB_D+", "IO20"],
                 43: ["TXD0", "IO43"], 44: ["RXD0", "IO44"]}.get(number, [f"IO{number}"])
        hits = [p for p, n in actual.items() if n == net and p.startswith(gpio["ref"] + ".")]
        labels = [re.split(r"[/_]\d+$", function[p])[0] for p in hits]
        if len(hits) != 1 or labels[0] not in names:
            errors.append(f"brief 2.1: {net} must be on GPIO{number}, found {list(zip(hits, labels))}")

    # Brief table 2.2, J1.
    port = spec["service_port"]
    for contact, (pin, net) in port["map"].items():
        found = actual.get(f"{port['ref']}.{pin}")
        if found != net:
            errors.append(f"brief 2.2: J1 contact {contact} (header pin {pin}) must be {net}, "
                          f"found {found}")
    if len({p for p, _ in port["map"].values()}) != 16:
        errors.append("YAML: the J1 map must use 16 different header pins")

    return errors, len(parts), len(actual), len(used)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("schematic", nargs="?", type=Path)
    parser.add_argument("--expected", type=Path, default=ROOT / "checks" / "expected_nets.yaml")
    args = parser.parse_args()
    spec = yaml.load(args.expected.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    schematic = args.schematic or ROOT / f"{spec['project']}.kicad_sch"
    errors, parts, pins, nets = compare(spec, export_netlist(schematic))
    print(f"{schematic.name}: {parts} components, {pins} pins, {nets} nets")
    for line in errors:
        print(f"  [FAIL] {line}")
    print("RESULT: netlist matches expected_nets.yaml" if not errors
          else f"RESULT: {len(errors)} differences")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
