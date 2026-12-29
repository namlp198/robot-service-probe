"""Write the manufacturing files of board A to outputs/fab. Nothing is uploaded or ordered.

Stops when DRC finds anything. checks/check_fab.py compares the result with board and schematic.
"""
import csv
import io
import math
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
NAME = "robot-service-probe"
OUT = ROOT / "outputs" / "fab"
KICAD = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
BOM = [("Comment", "Value"), ("Designator", "Reference"), ("Footprint", "Footprint"), ("LCSC Part #", "LCSC"),
       ("Quantity", "QUANTITY"), ("Manufacturer", "Manufacturer"), ("MPN", "MPN"), ("Rating", "Rating"),
       ("Tolerance", "Tolerance"), ("Dielectric", "Dielectric")]


def cli(*args):
    done = subprocess.run([KICAD, *map(str, args)], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"kicad-cli {' '.join(map(str, args[:3]))} failed:\n{done.stdout}{done.stderr}")


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\r\n").writerows(rows)


def main():
    board, sheet = ROOT / f"{NAME}.kicad_pcb", ROOT / f"{NAME}.kicad_sch"
    cli("pcb", "drc", "--schematic-parity", "--severity-all", "--exit-code-violations",
        "-o", ROOT / "outputs" / "drc.rpt", board)
    if OUT.exists():
        shutil.rmtree(OUT)                         # only files written by this script
    gerbers = OUT / "gerbers"
    gerbers.mkdir(parents=True)
    cli("pcb", "export", "gerbers", "-l", LAYERS, "-o", f"{gerbers}/", board)
    cli("pcb", "export", "drill", "--excellon-separate-th", "--generate-map", "--map-format", "pdf",
        "-o", f"{gerbers}/", board)
    for file in gerbers.glob("*.pdf"):             # drill maps are for people, not for the zip
        file.rename(OUT / file.name)
    with zipfile.ZipFile(OUT / f"{NAME}-gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for file in sorted(gerbers.iterdir()):
            z.write(file, file.name)

    cli("sch", "export", "bom", "--exclude-dnp", "--fields", ",".join(f for _, f in BOM),
        "--labels", ",".join(l for l, _ in BOM), "--group-by", "Value,Footprint,LCSC", "--ref-range-delimiter", "",
        "-o", OUT / "bom.csv", sheet)

    kicad = OUT / "positions-kicad.csv"
    cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--exclude-dnp", "-o", kicad, board)
    parts = {}
    for row in csv.DictReader(io.StringIO((OUT / "bom.csv").read_text(encoding="utf-8"))):
        parts.update(dict.fromkeys(row["Designator"].split(","), row["MPN"]))
    table = yaml.safe_load((ROOT / "tools" / "jlc_placement.yaml").read_text(encoding="utf-8"))
    unknown = set(table) - set(parts.values())
    if unknown:
        sys.exit(f"jlc_placement.yaml: not in the BOM: {sorted(unknown)}")
    rows = [("Designator", "Mid X", "Mid Y", "Layer", "Rotation")]
    for row in csv.DictReader(io.StringIO(kicad.read_text(encoding="utf-8"))):
        angle, fix = float(row["Rot"]), table.get(parts[row["Ref"]], {})
        dx, dy = fix.get("shift", (0, 0))
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        rows.append((row["Ref"], f"{float(row['PosX']) + dx * c - dy * s:.4f}mm",
                     f"{float(row['PosY']) + dx * s + dy * c:.4f}mm", row["Side"].capitalize(),
                     f"{(angle + fix.get('turn', 0)) % 360:g}"))
    write(OUT / "cpl-jlcpcb.csv", rows)
    print(f"{len(parts)} parts, {len(list(gerbers.iterdir()))} Gerber and drill files -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
