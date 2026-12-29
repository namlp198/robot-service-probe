"""Measure the placement rules of the brief (stage 3) on the board file.

Run with the Python that ships with KiCad. Exit code 1 when a limit is exceeded.
Distances are between pad edges, in millimetres. The limits are design targets of
this project, not datasheet limits; the datasheets only say "as close as possible".
"""
import math
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
board = pcbnew.LoadBoard(str(ROOT / "robot-service-probe.kicad_pcb"))
parts = {f.GetReference(): f for f in board.GetFootprints()}
edge = board.GetBoardEdgesBoundingBox()
fails = 0

# (what, pin A, pin B, limit in mm)
NEAR = [
    ("Buck 5 V: input capacitor to VIN", "C8.1", "U2.2", 1.5),
    ("Buck 5 V: input capacitor to GND", "C8.2", "U2.1", 1.5),
    ("Buck 5 V: SW to inductor", "U2.8", "L1.1", 2.5),
    ("Buck 5 V: bootstrap capacitor", "C9.1", "U2.7", 1.0),
    ("Buck 5 V: feedback divider", "R7.1", "U2.5", 1.5),
    ("Buck 5 V: RON resistor", "R4.1", "U2.4", 1.5),
    ("Buck 3.3 V: input capacitor to VIN", "C20.1", "U3.3", 1.0),
    ("Buck 3.3 V: input capacitor to GND", "C20.2", "U3.4", 1.0),
    ("Buck 3.3 V: SW to inductor", "U3.5", "L2.1", 2.5),
    ("Mux: VIN1 capacitor", "C14.1", "U4.3", 1.5),
    ("ESP32: 100 nF at 3V3", "C25.1", "U1.2", 1.5),
    ("ESP32: 22 uF at 3V3", "C24.1", "U1.2", 5.0),
    ("ESP32: series resistor SWDIO", "R13.1", "U1.19", 2.0),
    ("ESP32: series resistor SWCLK", "R14.1", "U1.20", 2.0),
    ("ESP32: series resistor UART TX", "R15.1", "U1.10", 2.0),
    ("Bus switch: 100 nF", "C28.1", "U5.20", 1.5),
    ("CAN controller: 100 nF", "C32.1", "U9.14", 1.5),
    ("CAN controller: crystal to OSC1", "Y1.1", "U9.6", 3.0),
    ("CAN controller: crystal to OSC2 resistor", "Y1.3", "R27.2", 3.0),
    ("CAN transceiver: 100 nF at VCC", "C36.1", "U10.3", 3.0),
    ("CAN transceiver: 100 nF at VIO", "C37.1", "U10.5", 2.0),
    ("CAN ESD to J1, CANH", "D6.1", "J1.3", 9.0),
    ("CAN ESD to J1, CANL", "D6.2", "J1.11", 6.0),
    ("CAN transceiver to J1", "U10.6", "J1.11", 15.0),
    ("Signal ESD to J1, SWDIO", "D4.1", "J1.8", 6.0),
    ("Signal ESD to J1, SWCLK", "D4.2", "J1.16", 4.0),
    ("Signal ESD to J1, UART", "D5.2", "J1.13", 4.0),
    ("Signal ESD to J2, SWDIO", "D4.1", "J2.4", 10.0),
    ("USB ESD to J4", "D3.6", "J4.A6", 2.5),
    ("Fuse to J1 VIN", "F1.1", "J1.1", 7.0),
]
# Antenna socket of U1: centre of the U.FL drawing on the module (bottom right of U1).
FAR = [("Antenna socket to 5 V inductor", "L1", 15.0), ("Antenna socket to 3.3 V inductor", "L2", 15.0),
       ("SWD resistors to 5 V inductor", ("R13", "L1"), 10.0)]


def pads(name):
    ref, pin = name.split(".")
    return [p for p in parts[ref].Pads() if p.GetNumber() == pin]


def gap(a, b):
    """Smallest gap between the bounding boxes of two pads."""
    best = 1e9
    for p in pads(a):
        for q in pads(b):
            r, s = p.GetBoundingBox(), q.GetBoundingBox()
            dx = max(r.GetLeft() - s.GetRight(), s.GetLeft() - r.GetRight(), 0)
            dy = max(r.GetTop() - s.GetBottom(), s.GetTop() - r.GetBottom(), 0)
            best = min(best, math.hypot(dx, dy) / 1e6)
    return best


def report(ok, text):
    global fails
    fails += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {text}")


for what, a, b, limit in NEAR:
    value = gap(a, b)
    report(value <= limit, f"{what}: {a} to {b} {value:.1f} mm (limit {limit})")
socket = parts["U1"].GetPosition() + pcbnew.VECTOR2I(pcbnew.FromMM(7.0), pcbnew.FromMM(6.0))
for what, target, limit in FAR:
    a, b = (parts[target[0]].GetPosition(), parts[target[1]].GetPosition()) if isinstance(target, tuple) \
        else (socket, parts[target].GetPosition())
    value = math.hypot(a.x - b.x, a.y - b.y) / 1e6
    report(value >= limit, f"{what}: {value:.1f} mm (minimum {limit})")

top = [r for r, f in parts.items() if f.GetLayer() == pcbnew.F_Cu]
bottom = [r for r, f in parts.items() if f.GetLayer() == pcbnew.B_Cu]
report(all(r.startswith(("TP", "JP")) for r in bottom),
       f"one side assembly: {len(top)} parts on top, bottom has only {len(bottom)} test points and solder jumpers")
size = edge.GetWidth() / 1e6 - 0.1, edge.GetHeight() / 1e6 - 0.1
report(size[0] <= 80.01 and size[1] <= 45.01, f"board {size[0]:.1f} x {size[1]:.1f} mm (limit 80 x 45)")
need = {"VIN_F", "+5V", "+3V3", "VTREF", "GND", "SWDIO", "SWCLK", "SWO", "NRST", "CANH", "CANL"}
have = {p.GetNetname().split("/")[-1].replace("T_", "") for r, f in parts.items() if r.startswith("TP") for p in f.Pads()}
report(need <= have, f"test points for {', '.join(sorted(need))}")
print("RESULT:", f"{fails} rules not met" if fails else "all placement rules met")
sys.exit(bool(fails))
