"""Prove that check_netlist.py finds wiring errors.

Copies the schematic to a temporary folder, breaks one thing per copy, and expects
the checker to fail and to name the broken pin. The project itself is not changed.
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from check_netlist import ROOT


def swap(text, a, b, nth=0):
    """Swap the nth label of net a with the nth label of net b."""
    spots = []
    for name in (a, b):
        start = -1
        for _ in range(nth + 1):
            start = text.index(f'label "{name}"', start + 1)
        spots.append((start, name))
    (p1, n1), (p2, n2) = sorted(spots)
    end1, end2 = p1 + len(f'label "{n1}"'), p2 + len(f'label "{n2}"')
    return text[:p1] + f'label "{n2}"' + text[end1:p2] + f'label "{n1}"' + text[end2:]


def once(text, old, new):
    assert text.count(old) >= 1, old
    return text.replace(old, new, 1)


CASES = {
    "no change": (None, None, None),
    "SWDIO and SWCLK swapped at the ESP32": ("esp32.kicad_sch", lambda t: swap(t, "ESP_SWDIO", "ESP_SWCLK"), "U1.19"),
    "SWDIO and SWCLK swapped at the bus switch": ("target.kicad_sch", lambda t: swap(t, "T_SWDIO", "T_SWCLK"), "U5.18"),
    "SWDIO and SWCLK swapped at J1": ("target.kicad_sch", lambda t: swap(t, "T_SWDIO", "T_SWCLK", 2), "J1.8"),
    "CANH and CANL swapped at J1": ("target.kicad_sch", lambda t: swap(t, "CANH", "CANL"), "J1.3"),
    "wrong value": ("power.kicad_sch", lambda t: once(t, '"158k"', '"185k"'), "R6"),
    "wrong part number": ("esp32.kicad_sch", lambda t: once(t, '"ESP32-S3-WROOM-1U-N16R2"', '"ESP32-S3-WROOM-1U-N16R8"')
                          .replace('"MPN" "ESP32-S3-WROOM-1U-N16R2"', '"MPN" "ESP32-S3-WROOM-1U-N16R8"'), "U1"),
    "net renamed at one end": ("can.kicad_sch", lambda t: once(t, 'label "CAN_CS"', 'label "CAN_XX"'), "CAN_XX"),
}


def run(case):
    name, (file, change, clue) = case
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder)
        for path in list(ROOT.glob("*.kicad_*")) + list(ROOT.glob("*-lib-table")):
            shutil.copy(path, copy)
        shutil.copytree(ROOT / "lib", copy / "lib")
        if file:
            path = copy / file
            before = path.read_text(encoding="utf-8")
            after = change(before)
            assert after != before, name
            path.write_text(after, encoding="utf-8", newline="\n")
        done = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "checks" / "check_netlist.py"),
                               str(copy / "robot-service-probe.kicad_sch")],
                              capture_output=True, text=True, encoding="utf-8")
    hits = [line.strip() for line in done.stdout.splitlines() if "[FAIL]" in line]
    if clue is None:
        return name, done.returncode == 0 and not hits, "accepted"
    named = [h for h in hits if clue in h]
    return name, done.returncode == 1 and bool(named), named[0] if named else done.stdout + done.stderr


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(run, CASES.items()))
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    sys.exit(not all(ok for _, ok, _ in results))
