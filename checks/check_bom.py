"""Every fitted part needs manufacturer, MPN and LCSC number. Exit code 1 when one is missing.

Also: one MPN must not appear with two values or footprints, and every resistor must be 1 %.
"""
import collections
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from check_netlist import ROOT

KICAD = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder) / "n.xml"
    subprocess.run([KICAD, "sch", "export", "netlist", "--format", "kicadxml", "-o", str(out),
                    str(ROOT / "robot-service-probe.kicad_sch")], check=True, capture_output=True)
    root = ET.parse(out).getroot()
errors, use = [], collections.defaultdict(set)
count = 0
for comp in root.iter("comp"):
    if any(p.get("name") == "exclude_from_bom" for p in comp.findall("property")):
        continue
    count += 1
    ref = comp.get("ref")
    fields = {f.get("name"): f.text for f in comp.iter("field")}
    errors += [f"{ref}: no {name}" for name in ("Manufacturer", "MPN", "LCSC") if not fields.get(name)]
    if ref.startswith("R") and fields.get("Tolerance") != "1 %":
        errors.append(f"{ref}: tolerance is not 1 %")
    if ref[0] in "RCL":                       # connectors and test parts may share one part for two functions
        use[fields.get("MPN")].add((comp.findtext("value"), comp.findtext("footprint")))
errors += [f"{number}: used as {sorted(uses)}" for number, uses in use.items() if len(uses) > 1]
print("\n".join("  [FAIL] " + e for e in errors))
print("RESULT:", f"{len(errors)} problems" if errors else f"{count} parts have order data")
sys.exit(bool(errors))
