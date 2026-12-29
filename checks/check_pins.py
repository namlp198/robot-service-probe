"""Compare datasheet pin tables with the schematic symbols and the footprint pads.

Usage: python checks/check_pins.py [--write]
--write also updates docs/pin-crosscheck.md. Exit code 1 when anything differs.
It checks pin numbers and names. Pad position and size are checked at the PCB stage.
"""
import os
import re
import sys
from pathlib import Path

import yaml

from check_netlist import ROOT, export_netlist

FOOTPRINTS = Path(os.environ.get("KICAD_FOOTPRINTS") or (
    r"C:\Program Files\KiCad\10.0\share\kicad\footprints" if os.name == "nt"
    else "/usr/share/kicad/footprints"))
SAME_PART = {"Q2": "Q1", "D5": "D4"}


def norm(name):
    return re.sub(r"[~{}\s]", "", name).upper().replace("−", "-")


def pads(footprint):
    """Pad numbers of a footprint: project library first, then the KiCad one."""
    lib, name = footprint.split(":")
    folder = ROOT / "lib" / f"{lib}.pretty"
    folder = folder if folder.is_dir() else FOOTPRINTS / f"{lib}.pretty"
    text = (folder / f"{name}.kicad_mod").read_text(encoding="utf-8")
    return {p for p in re.findall(r'\(pad "([^"]*)"', text) if p}


def main():
    table = yaml.safe_load((ROOT / "checks" / "datasheet_pins.yaml").read_text(encoding="utf-8"))
    root = export_netlist(ROOT / "robot-service-probe.kicad_sch")
    symbols = {(p.get("lib"), p.get("part")): {n.get("num"): n.get("name") for n in p.iter("pin")}
               for p in root.iter("libpart")}
    parts = {}
    for comp in root.iter("comp"):
        source = comp.find("libsource")
        parts[comp.get("ref")] = (comp.findtext("value"), comp.findtext("footprint"),
                                  symbols[(source.get("lib"), source.get("part"))])
    errors, lines = [], ["# Đối chiếu chân: datasheet ↔ symbol ↔ footprint", "",
                         "Do `python checks/check_pins.py --write` sinh ra từ `checks/datasheet_pins.yaml` (gõ tay từ datasheet).",
                         "Đã so số chân và tên chân. Vị trí và kích thước pad sẽ kiểm ở Giai đoạn 3.", ""]
    for ref, (_, footprint, pins) in sorted(parts.items()):
        if len(pins) > 2 and SAME_PART.get(ref, ref) not in table:
            errors.append(f"{ref}: {len(pins)} pins but no datasheet table")
        if pins and set(pins) != pads(footprint):
            errors.append(f"{ref}: symbol pins {sorted(pins)} differ from pads {sorted(pads(footprint))}")
    for ref, entry in table.items():
        value, footprint, pins = parts[ref]
        pad = pads(footprint)
        twins = [k for k, v in SAME_PART.items() if v == ref]
        lines += [f"## {', '.join([ref] + twins)}: {value}", "",
                  f"Nguồn: {entry['source']}, tr. {entry['page']}. Footprint: `{footprint}`", "",
                  "| Chân | Datasheet | Symbol | Pad | |", "|---|---|---|---|---|"]
        for number, text in entry["pins"].items():
            number, (name, *alias) = str(number), [t.strip() for t in str(text).split("|")]
            wanted, found = (alias or [name])[0], pins.get(number)
            shown = "-" if found in ("", "~") else found
            ok = found is not None and norm(shown) == norm(wanted) and number in pad
            if not ok:
                errors.append(f"{ref}.{number}: datasheet {name}, symbol {found}, pad {number in pad}")
            lines.append(f"| {number} | {name} | {shown} | {number if number in pad else 'thiếu'} | {'✓' if ok else '✗'} |")
        extra = set(pins) - {str(n) for n in entry["pins"]}
        if extra:
            errors.append(f"{ref}: symbol pins {sorted(extra)} are not in the datasheet table")
        lines.append("")
    if "--write" in sys.argv:
        (ROOT / "docs" / "pin-crosscheck.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    for e in errors:
        print("  [FAIL]", e)
    print(f"RESULT: {len(errors)} differences" if errors else
          f"RESULT: {len(table)} part types match; every symbol has matching pads ({len(parts)} components)")
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
