"""Compare the files in outputs/fab with the schematic. Exit code 1 on any difference.

The nets are rebuilt from the Gerber and drill files alone (gerber_nets.mjs, needs Node.js).
"""
import collections
import csv
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from check_netlist import ROOT

KICAD = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
FAB, NAME = ROOT / "outputs" / "fab", "robot-service-probe"
CLOSED_JUMPERS = {"JP3", "JP4"}          # solder jumpers, joined by copper on purpose
errors = []


def check(ok, text):
    print(f"[{'PASS' if ok else 'FAIL'}] {text}")
    if not ok:
        errors.append(text)


with tempfile.TemporaryDirectory() as folder:
    out = Path(folder) / "n.xml"
    subprocess.run([KICAD, "sch", "export", "netlist", "--format", "kicadxml", "-o", str(out),
                    str(ROOT / f"{NAME}.kicad_sch")], check=True, capture_output=True)
    root = ET.parse(out).getroot()
data = json.loads(subprocess.run(["node", str(ROOT / "checks" / "gerber_nets.mjs"), str(FAB / "gerbers"), *sys.argv[1:2]],
                                 check=True, capture_output=True, text=True).stdout)

# nets
wanted = {f"{n.get('ref')}.{n.get('pin')}": net.get("name") for net in root.iter("net") for n in net.iter("node")}
join = {}
for jumper in CLOSED_JUMPERS:
    join[wanted[f"{jumper}.2"]] = wanted[f"{jumper}.1"]
copper, named = collections.defaultdict(set), collections.defaultdict(set)
for pad, spots in data["pads"].items():
    if pad not in wanted:
        continue
    net = join.get(wanted[pad], wanted[pad])
    for number, *_ in spots:
        copper[number].add(net)
        named[net].add(number)
missing = set(wanted) - set(data["pads"])
check(not missing, f"every schematic pin has a pad in the Gerbers ({len(wanted)} pins) {sorted(missing)}")
shorts = [sorted(n) for n in copper.values() if len(n) > 1]
check(not shorts, f"no two nets touch ({len(named)} nets) {shorts}")
opens = sorted(n for n, c in named.items() if len(c) > 1 or 0 in c)
check(not opens, f"every net is one piece of copper {opens}")

# holes, outline, mask
text = (ROOT / f"{NAME}.kicad_pcb").read_text(encoding="utf-8")
vias = len(re.findall(r"^\t\(via$", text, re.M))
pads = len(re.findall(r'^\t\t\(pad "[^"]*" thru_hole', text, re.M))
bare = len(re.findall(r'^\t\t\(pad "[^"]*" np_thru_hole', text, re.M))
check(len(data["plated"]) == vias + pads and vias > 0, f"plated holes: {len(data['plated'])} = {vias} vias + {pads} pads")
check(len(data["bare"]) == bare, f"holes without plating: {len(data['bare'])} = {bare}")
check(data["noRing"] == 0, "every plated hole has copper around it on both outer layers")
check(all(abs(a - b) < 0.15 for a, b in zip(data["size"], (80, 45))), f"outline {data['size'][0]:.1f} x {data['size'][1]:.1f} mm")
check(set(data["closed"]) <= {"U1.41", "U2.9"}, "solder mask open on every pad (except the back of the thermal vias)")

# zip, BOM, placement
with zipfile.ZipFile(FAB / f"{NAME}-gerbers.zip") as z:
    same = {i: z.read(i) for i in z.namelist()} == {f.name: f.read_bytes() for f in (FAB / "gerbers").iterdir()}
check(same, "the zip holds exactly the files in gerbers/")
fitted = {}
for comp in root.iter("comp"):
    flags = {p.get("name") for p in comp.findall("property")}
    if not flags & {"exclude_from_bom", "dnp"}:
        fitted[comp.get("ref")] = {f.get("name"): f.text for f in comp.iter("field")}.get("LCSC")
bom = {}
for row in csv.DictReader(open(FAB / "bom.csv", encoding="utf-8")):
    refs = row["Designator"].split(",")
    check(len(refs) == int(row["Quantity"]), f"quantity of {row['MPN']}") if len(refs) != int(row["Quantity"]) else None
    bom.update(dict.fromkeys(refs, row["LCSC Part #"]))
check(bom == fitted, f"BOM = fitted parts of the schematic, with the same LCSC numbers ({len(bom)})")
cpl = {r["Designator"]: r for r in csv.DictReader(open(FAB / "cpl-jlcpcb.csv", encoding="utf-8"))}
kicad = {r["Ref"] for r in csv.DictReader(open(FAB / "positions-kicad.csv", encoding="utf-8"))}
check(set(cpl) == kicad == set(fitted), f"both placement files list the same {len(cpl)} parts, all on top: "
      f"{ {r['Layer'] for r in cpl.values()} }")
far = {}
for ref, row in cpl.items():
    spots = [s[1:3] for pad, group in data["pads"].items() if pad.split(".")[0] == ref for s in group]
    middle = [(min(v) + max(v)) / 2 for v in zip(*spots)]
    gap = max(abs(float(row[k][:-2]) - m) for k, m in zip(("Mid X", "Mid Y"), middle))
    if gap > 0.4:
        far[ref] = round(gap, 2)
check(not far, f"every placement point is within 0.4 mm of the middle of its pads {far}")
print("RESULT:", f"{len(errors)} problems" if errors else "manufacturing files match the schematic and the board")
sys.exit(bool(errors))
