"""Run DRC with every check on, also the five that KiCad ignores by default.

Works on a temporary copy, so the project settings stay as they are. Violations that are
not in ACCEPTED, and differences with the schematic, always fail. Open connections fail too,
except with --placement (stage 3, before routing), where they are only counted.
"""
import collections
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from check_netlist import ROOT

KICAD = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
OFF_BY_DEFAULT = ("missing_courtyard", "track_not_centered_on_via", "tuning_profile_track_geometries",
                  "footprint_filters_mismatch", "footprint_type_mismatch")
# (check, reference): reason
ACCEPTED = {
    ("track_not_centered_on_via", "?"): "track turns inside the via pad, up to 0.15 mm from its centre; copper is joined",
    ("footprint_filters_mismatch", "JP1"): "jumper symbol on a 2.54 mm pin header, with a shunt",
    ("footprint_filters_mismatch", "JP2"): "jumper symbol on a 2.54 mm pin header, with a shunt",
    ("footprint_filters_mismatch", "U8"): "TI package DCK = SC-70-5 = SOT-353; the KiCad filter only lists other names",
}

with tempfile.TemporaryDirectory() as folder:
    copy = Path(folder)
    for path in [p for pattern in ("*.kicad_*", "*-lib-table") for p in ROOT.glob(pattern)]:
        shutil.copy(path, copy)
    shutil.copytree(ROOT / "lib", copy / "lib")
    project = copy / "robot-service-probe.kicad_pro"
    data = json.loads(project.read_text(encoding="utf-8"))
    data["board"]["design_settings"].setdefault("rule_severities", {}).update(dict.fromkeys(OFF_BY_DEFAULT, "warning"))
    project.write_text(json.dumps(data), encoding="utf-8")
    report = copy / "drc.json"
    subprocess.run([KICAD, "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", str(report),
                    str(copy / "robot-service-probe.kicad_pcb")], check=True, capture_output=True)
    result = json.loads(report.read_text(encoding="utf-8"))

bad = 0
if result.get("ignored_checks"):
    bad += 1
    print("  [FAIL] still ignored:", [c["key"] for c in result["ignored_checks"]])
counts = collections.Counter()
for v in result["violations"] + result["schematic_parity"]:
    words = [w for item in v["items"] for w in item["description"].replace("(", " ").split()]
    ref = next((w for w in words if w[0].isupper() and w[-1].isdigit() and w.isalnum()), "?")
    reason = ACCEPTED.get((v["type"], ref))
    bad += reason is None
    counts[v["type"]] += 1
    print(f"  [{'ACCEPTED' if reason else 'FAIL'}] {v['type']} {ref}: {reason or v['description']}")
opened = len(result["unconnected_items"])
if opened and "--placement" not in sys.argv:
    bad += 1
print(f"  open connections: {opened}")
print("RESULT:", f"{bad} problems" if bad else "no unexpected violation")
sys.exit(bool(bad))
