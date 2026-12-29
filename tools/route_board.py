"""Route board A: tracks, vias and copper areas. Run after tools/gen_board.py, with KiCad's Python:

  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools/route_board.py

Differential pairs and copper areas are listed here by hand. tools/router.mjs (Node.js) routes the
rest. The result is written to robot-service-probe.kicad_pcb; check it with checks/check_drc_full.py.
Coordinates are millimetres from the top left corner of the board, as in gen_board.py.
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import pcbnew

from gen_board import BOARD, H, KICAD, OX, OY, PLACE, RADIUS, ROOT, VIN_NETS, W, at, mm

F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
VIA = (0.5, 0.3)                          # signal via: diameter, drill
PVIA = (0.6, 0.3)                         # power via


def box(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


# (net, layer, outline, price for other nets that cross it). The fill keeps the net class clearance.
AREAS = [
    ("VIN", F, [(7.0, 32.5), (9.1, 32.5), (9.5, 35.0), (16.1, 35.0), (16.1, 38.1), (7.0, 38.1)], 8),
    ("VIN_F", F, [(12.4, 30.4), (23.3, 30.4), (23.3, 37.3), (19.5, 37.3), (19.5, 43.0), (16.1, 43.0), (16.1, 33), (12.4, 33)], 8),
    ("VIN_MID", F, [(24.7, 30.5), (30.3, 30.5), (30.3, 37.2), (28.3, 37.2), (28.3, 42.0), (26.2, 42.0), (26.2, 37.2), (24.7, 37.2)], 8),
    ("VIN_P", F, [(31.0, 30.5), (39.6, 30.5), (39.6, 37.3), (35.9, 37.3), (35.9, 42.3), (31.6, 42.3), (31.6, 37.3), (31.0, 37.3)], 8),
    ("VIN_P", F, [(43.3, 30.7), (45.8, 30.7), (45.8, 34.1), (50.0, 34.1), (50.0, 35.0), (47.8, 35.7), (46.0, 36.2),
                  (46.0, 44.2), (43.3, 44.2)], 8),
    ("VIN_P", B, box(38.2, 30.8, 44.8, 39.2), 8),
    ("BUCK_SW", F, [(53.4, 32.8), (55.4, 32.8), (55.4, 30.8), (59.3, 30.8), (59.3, 36.2), (57.6, 36.2), (57.6, 38.3),
                    (56.4, 38.3), (56.4, 36.0), (56.8, 35.2), (56.8, 33.9), (53.4, 33.8)], 200),
    ("5V_BUCK", F, [(60.8, 30.8), (63.8, 30.8), (63.8, 43.4), (62.1, 43.4), (62.1, 37.1), (60.8, 37.1)], 4),
    ("5V_BUCK", F, [(52.4, 15.0), (55.2, 15.0), (55.2, 15.55), (54.1, 15.7), (54.1, 17.5), (52.4, 17.5)], 3),
    ("+5V", F, [(52.8, 11.85), (55.2, 11.85), (55.2, 13.9), (54.3, 14.0), (54.3, 14.6), (55.1, 14.65), (55.1, 15.05), (52.8, 14.8)], 3),
    ("+5V", F, box(46.2, 13.3, 47.9, 16.4), 3),
    ("+5V", F, [(46.7, 20.5), (49.6, 20.5), (49.6, 22.5), (49.9, 22.9), (49.9, 23.8), (48.9, 23.8), (48.9, 25.7), (46.7, 25.7)], 3),
    ("BUCK3_SW", F, [(50.4, 20.6), (53.2, 20.6), (53.2, 19.5), (54.6, 19.5), (54.6, 23.5), (53.2, 23.5), (53.2, 21.4), (50.4, 21.4)], 200),
    ("+3V3", F, [(56.2, 19.5), (57.6, 19.5), (57.6, 23.9), (58.4, 24.4), (58.4, 27.9), (55.9, 27.9), (55.9, 24.0), (56.2, 23.8)], 3),
    ("SHELL", F, box(6.9, 39.2, 11.8, 44.0), 4),
]
# Copper areas on In2. In1 is one GND area without cuts.
PLANES = [
    ("+3V3", [(18.4, 0.5), (79.5, 0.5), (79.5, 39.0), (64.6, 39.0), (64.6, 29.9), (18.4, 29.9)], 1),
    ("+5V", [(46.0, 11.6), (55.6, 11.6), (55.6, 14.7), (49.6, 14.7), (49.6, 26.0), (46.0, 26.0)], 2),
    ("5V_BUCK", [(52.3, 15.0), (55.7, 15.0), (55.7, 30.4), (64.2, 30.4), (64.2, 37.3), (60.6, 37.3), (60.6, 33.5),
                 (53.2, 33.5), (53.2, 18.0), (52.3, 18.0)], 2),
]
POWER_VIAS = {
    # 2.1 mm apart, so GND copper stays between their 0.6 mm clearance rings on In1
    "VIN_P": [(39.0, y) for y in (31.3, 33.4, 35.5)] + [(43.7, y) for y in (31.5, 33.6, 35.7, 37.8)],
    "5V_BUCK": [(61.3, 36.6), (62.1, 36.6), (62.9, 36.6), (63.6, 35.0), (63.6, 33.6), (53.4, 16.4), (52.7, 16.6), (52.7, 17.4)],
    "+5V": [(53.2, 12.4), (53.2, 13.3), (53.5, 14.2), (46.7, 15.9), (47.5, 15.9), (47.2, 20.9), (47.2, 21.8), (47.2, 22.7)],
    "+3V3": [(58.0, 25.0), (58.0, 25.8), (58.0, 26.6), (58.0, 27.4), (56.2, 26.0), (57.0, 26.0)],
}
# GND vias next to power parts: (reference.pad, how many)
GND_VIAS = [("C8.2", 2), ("U2.1", 2), ("C4.2", 2), ("C5.2", 2), ("C6.2", 2), ("C7.2", 2), ("C12.2", 3), ("C13.2", 3),
            ("C3.2", 2), ("D1.1", 4), ("C20.2", 2), ("C19.2", 2), ("U3.4", 2), ("C22.2", 2), ("C23.2", 2), ("C24.2", 2),
            ("C18.2", 2), ("C17.2", 2), ("C16.2", 2), ("D3.2", 1), ("D4.3", 1), ("D4.8", 1), ("D5.3", 1), ("D5.8", 1),
            ("D6.3", 2), ("C41.2", 2), ("R44.2", 1)]
# Hand-made pairs: net: (layer, width, [polylines])
PAIRS = {
    "USB_DP_C": (F, 0.25, [
        [(49.25, 7.5), (49.25, 8.4), (49.05, 8.6), (49.05, 12.4), (49.6, 12.95), (51.3, 12.95), (52.735, 11.515), (58.486, 11.515),
         (59.35, 10.651), (59.35, 6.686), (59.686, 6.35), (61.7, 6.35)]]),
    "USB_DN_C": (F, 0.25, [
        [(50.75, 7.5), (50.75, 8.4), (50.95, 8.6), (50.95, 11.6), (51.485, 11.065), (58.3, 11.065), (58.9, 10.465),
         (58.9, 6.5), (59.5, 5.9), (62.6, 5.9), (62.97, 6.27), (62.97, 6.59)]]),
    "USB_DP": (F, 0.25, [[(61.7, 7.6), (61.7, 9.25)]]),
    "USB_DN": (F, 0.25, [[(62.97, 7.6), (62.97, 9.25)]]),
    "CANH": (F, 0.25, [[(8, 27.5), (9.5, 29.0), (12.3, 29.0), (13.75, 27.55), (16.3, 27.55), (16.6, 27.85), (18.3, 27.85)]]),
    "CANL": (F, 0.25, [[(11, 27.5), (12.85, 25.65), (17.6, 25.65), (17.9, 25.35), (18.3, 25.35)]]),
    "CANH_X": (F, 0.25, [[(22.9, 27.85), (24.05, 27.85), (24.65, 27.25), (25.3, 27.25)]]),
    "CANL_X": (F, 0.25, [[(22.9, 25.35), (24.05, 25.35), (24.65, 25.95), (25.3, 25.95)]]),
}
WIDTH = {n: 0.3 for n in VIN_NETS} | {n: 0.25 for n in ("USB_DP_C", "USB_DN_C", "CANH", "CANL", "CANH_X", "CANL_X", "SHELL")}
WIDE = {n: 1.0 for n in ("VIN", "VIN_F", "VIN_MID", "VIN_P")} | {n: 0.8 for n in ("VBUS", "+5V", "5V_BUCK", "+3V3", "BUCK3_SW", "VBUS_DAMP")} | \
       {"GND": 0.5, "PGATE": 0.3, "BUCK_BST": 0.5, "BUCK3_BST": 0.4, "TERM_H": 0.5, "TERM_L": 0.5, "TERM_MID": 0.5, "VTREF": 0.4}
ORDER = {"OSC1": 0, "OSC2": 0, "OSC2_X": 0, "BUCK_FB": 1, "BUCK_BST": 1, "BUCK3_BST": 1, "BUCK_RAMP": 1, "PGATE": 1,
         "T_SWCLK": 2, "T_SWO": 2, "T_SWDIO": 2, "SWCLK_A": 3, "SWDIO_A": 3, "ESP_SWO": 3, "GND": 9, "+3V3": 8}
# Clock and trace output stay apart, with GND between them.
SWCLK, SWO = ("T_SWCLK", "SWCLK_A", "ESP_SWCLK"), ("T_SWO", "ESP_SWO")
APART = [(a, b, 0.6, 2.0) for a in SWCLK for b in SWO] + \
        [(a, b, 0.6, 0.6) for a, b in (("T_SWCLK", "T_SWDIO"), ("SWCLK_A", "SWDIO_A"), ("T_SWO", "T_SWDIO"), ("ESP_SWO", "SWDIO_A"),
                                       ("SWCLK_A", "UART_TX_A"), ("ESP_SWO", "ESP_UART_RX"), ("T_SWCLK", "T_NRST"), ("T_SWO", "T_NRST"))]
# SWD stays 2 mm away from the switch nodes of both bucks on F.Cu: (x1, y1, x2, y2).
AVOID = {"nets": SWCLK + SWO + ("T_SWDIO", "SWDIO_A", "ESP_SWDIO"), "layer": 0, "cost": 6,
         "rects": [(48.2, 17.3, 56.8, 25.7), (51.2, 28.6, 61.5, 40.5)]}
FORCE = {"+3V3": [("U3.1", "C22.1")]}     # sense line of the 3.3 V buck goes to its output capacitor
HOLE_KEEPOUT = 3.2                        # radius without copper around the M2.5 holes, F.Cu and B.Cu: screw head and washer
HOLE_INNER = 2.35                         # the same on In1 and In2, 1 mm from the hole wall: the screw thread may cut into it
SOLID = ("U2", "C3", "C4", "C5", "C6", "C7", "C8", "C12", "C13", "C19", "C20", "C22", "C23", "U3", "D1", "D3", "D6", "C41", "C35")


def short(name):
    return name.split("/")[-1]


def nets_of(board):
    return {short(n): i for n, i in ((str(k), v) for k, v in board.GetNetsByName().items()) if n}


def job(board):
    pads, classes = [], {}
    hole_nets = 0
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            r = pad.GetBoundingBox()
            net = short(pad.GetNetname())
            hole = pad.GetDrillSize().x > 0
            if not net and not hole and pad.GetNumber() == "" and not pad.IsOnCopperLayer():
                continue                                             # paste only
            layers = [i for i, l in enumerate((F, B)) if pad.IsOnLayer(l)]
            if hole:
                layers = [0, 1]
            elif not layers:
                continue
            if not net:                                              # hole without a net, or a paste area of a pad
                same = [q for q in fp.Pads() if q.GetNetname() and q.GetBoundingBox().Contains(pad.GetPosition())]
                if same:
                    continue
                hole_nets += 1
            pads.append({"ref": fp.GetReference(), "number": pad.GetNumber(), "net": net or f"-{hole_nets}", "layers": layers,
                         "rect": [round(v / 1e6 - o, 4) for v, o in ((r.GetLeft(), OX), (r.GetTop(), OY), (r.GetRight(), OX), (r.GetBottom(), OY))],
                         "hole": hole, "joined": False,
                         # Tracks must end inside this part of the pad: round pads have no copper in the corners.
                         "shrink": round((0.15 if pad.GetShape() == pcbnew.PAD_SHAPE_CIRCLE else 0.1)
                                         * min(r.GetWidth(), r.GetHeight()) / 1e6, 3)})
            classes[net or f"-{hole_nets}"] = "VIN60" if net in VIN_NETS else "SHELL" if net == "SHELL" else \
                "Power" if net in ("+5V", "+3V3", "VBUS", "5V_BUCK", "BUCK3_SW") else "Default" if net else "hole"
            if fp.GetReference().startswith("H"):                    # round keepout, as strips of 0.4 mm
                x, y = pad.GetPosition().x / 1e6 - OX, pad.GetPosition().y / 1e6 - OY
                for k in range(-8, 8):
                    half = math.sqrt(max(0, HOLE_KEEPOUT ** 2 - (0.4 * min(abs(k), abs(k + 1))) ** 2))
                    hole_nets += 1
                    classes[f"-{hole_nets}"] = "hole"
                    pads.append(pads[-1] | {"net": f"-{hole_nets}", "hole": False, "rect": [round(v, 4) for v in (x - half, y + 0.4 * k, x + half, y + 0.4 * k + 0.4)]})
    pads.sort(key=lambda p: (p["net"], p["ref"], p["number"], p["rect"]))      # same input, same result
    clearance = {"Default": 0.15, "Power": 0.2, "VIN60": 0.6, "SHELL": 1.0, "hole": 0.25}
    nets = []
    planes = {n: [o] for n, o, _ in PLANES} | {"GND": [box(0.5, 0.5, W - 0.5, H - 0.5)]}
    holes = {n: [o for m, o, p in PLANES if m != n and p > next(q for k, _, q in PLANES if k == n)] for n, _, _ in PLANES}
    for net, cls in sorted(classes.items()):
        item = {"name": net, "clr": clearance[cls], "hw": WIDTH.get(net, 0.2) / 2, "wide": WIDE.get(net), "order": ORDER.get(net, 5), "prefer": 0,
                "segs": [], "vias": [{"x": x, "y": y, "r": PVIA[0] / 2, "hole": PVIA[1]} for x, y in POWER_VIAS.get(net, [])]}
        if net in planes:
            item["plane"], item["notPlane"] = planes[net], holes.get(net, [])
        if net in PAIRS:
            _, width, lines = PAIRS[net]
            item["segs"] = [{"l": 0, "x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "hw": width / 2} for p in lines for a, b in zip(p, p[1:])]
        if net in FORCE:
            item["force"] = FORCE[net]
        nets.append(item)
    return {"width": W, "height": H, "radius": RADIUS, "via": {"r": VIA[0] / 2, "hole": VIA[1]}, "pads": pads, "nets": nets,
            "zones": [{"net": n, "layer": 0 if l == F else 1, "poly": o, "cost": c, "solid": n in ("VIN", "VIN_F", "VIN_MID", "VIN_P", "5V_BUCK", "+5V", "SHELL")}
                      for n, l, o, c in AREAS],
            "pairs": [["BUCK_BST", "BUCK_SW", 0.2], ["PGATE", "VIN_MID", 0.2]], "apart": APART, "avoid": AVOID, "seconds": 60,
            "stitch": {"net": "GND", "pads": GND_VIAS, "grid": 5.0}}


def add_zone(board, net, layer, outline, priority, name, solid=False, clearance=0.2):
    zone = pcbnew.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(net)
    zone.SetZoneName(name)
    zone.SetAssignedPriority(priority)
    zone.SetLocalClearance(mm(clearance))
    zone.SetMinThickness(mm(0.2))
    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    zone.SetThermalReliefGap(mm(0.25))
    zone.SetThermalReliefSpokeWidth(mm(0.4))
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    chain = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in outline:
        chain.Append(at(x, y))
    chain.SetClosed(True)
    zone.Outline().AddOutline(chain)
    board.Add(zone)


def no_pour(board, layer, x, y, half_x, half_y):
    """No copper area here on one outer layer: the pin has no room for two thermal spokes; the inner planes carry it."""
    zone = pcbnew.ZONE(board)
    zone.SetLayer(layer)
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowZoneFills(True)
    for allow in (zone.SetDoNotAllowTracks, zone.SetDoNotAllowVias, zone.SetDoNotAllowPads, zone.SetDoNotAllowFootprints):
        allow(False)
    chain = pcbnew.SHAPE_LINE_CHAIN()
    for point in box(x - half_x, y - half_y, x + half_x, y + half_y):
        chain.Append(at(*point))
    chain.SetClosed(True)
    zone.Outline().AddOutline(chain)
    board.Add(zone)


def mounting_hole(board, x, y, on, radius, name):
    """No copper, track or via near a screw: the chassis must not touch GND or +3V3."""
    zone = pcbnew.ZONE(board)
    layers = pcbnew.LSET()
    for layer in on:
        layers.AddLayer(layer)
    zone.SetLayerSet(layers)
    zone.SetZoneName(name)
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowZoneFills(True)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowPads(False)
    zone.SetDoNotAllowFootprints(False)
    chain = pcbnew.SHAPE_LINE_CHAIN()
    for k in range(48):
        angle = math.tau * k / 48
        chain.Append(at(x + radius * math.cos(angle), y + radius * math.sin(angle)))
    chain.SetClosed(True)
    zone.Outline().AddOutline(chain)
    board.Add(zone)


def fix_thermals(board):
    """Find pads without room for two thermal spokes and give them a good connection. Returns how many.

    A small SMD pad joins the copper area directly (it also has its own via). A plated hole loses the
    connection on that one layer and keeps the other planes, so it can still be soldered by hand.
    """
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "drc.json"
        subprocess.run([str(KICAD / "bin/kicad-cli.exe"), "pcb", "drc", "--severity-all", "--format", "json", "-o", str(out), str(BOARD)],
                       check=True, capture_output=True)
        found = [v for v in json.loads(out.read_text(encoding="utf-8"))["violations"] if v["type"] == "starved_thermal"]
    pads = {p.m_Uuid.AsString(): p for f in board.GetFootprints() for p in f.Pads()}
    zones = {z.m_Uuid.AsString(): z for z in board.Zones()}
    for v in found:
        pad = next(pads[i["uuid"]] for i in v["items"] if i["uuid"] in pads)
        zone = next(zones[i["uuid"]] for i in v["items"] if i["uuid"] in zones)
        if pad.GetDrillSize().x:
            r = pad.GetBoundingBox()
            no_pour(board, zone.GetLayer(), pad.GetPosition().x / 1e6 - OX, pad.GetPosition().y / 1e6 - OY,
                    r.GetWidth() / 2e6 + 0.3, r.GetHeight() / 2e6 + 0.3)
        else:
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        print(f"thermal: {pad.GetParentFootprint().GetReference()}.{pad.GetNumber()} on {board.GetLayerName(zone.GetLayer())}")
    return len(found)


def main():
    board = pcbnew.LoadBoard(str(BOARD))
    if len(board.GetTracks()) or len(board.Zones()):
        sys.exit("the board already has tracks; run gen_board.py --discard-tracks first")
    nets = nets_of(board)
    data = job(board)
    with tempfile.TemporaryDirectory() as folder:
        a, b = Path(folder) / "in.json", Path(folder) / "out.json"
        a.write_text(json.dumps(data), encoding="utf-8")
        if "--job" in sys.argv:
            Path(sys.argv[-1]).write_text(json.dumps(data), encoding="utf-8")
            return
        code = subprocess.run(["node", str(ROOT / "tools/router.mjs"), str(a), str(b)]).returncode
        routes = json.loads(b.read_text(encoding="utf-8"))["routes"]
    for item in data["nets"]:
        if item["segs"] or item["vias"]:
            routes.setdefault(item["name"], {"segs": [], "vias": []})
            routes[item["name"]]["segs"] += item["segs"]
            routes[item["name"]]["vias"] += item["vias"]
    for name, route in routes.items():
        if name not in nets:
            continue
        for s in route["segs"]:
            track = pcbnew.PCB_TRACK(board)
            track.SetStart(at(s["x1"], s["y1"]))
            track.SetEnd(at(s["x2"], s["y2"]))
            track.SetWidth(mm(round(2 * s["hw"], 3)))
            track.SetLayer((F, B)[s["l"]])
            track.SetNet(nets[name])
            board.Add(track)
        for v in route["vias"]:
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(at(v["x"], v["y"]))
            via.SetWidth(mm(2 * v["r"]))
            via.SetDrill(mm(v["hole"]))
            via.SetNet(nets[name])
            board.Add(via)
    for i, (net, layer, outline, _) in enumerate(AREAS):
        add_zone(board, nets[net], layer, outline, 10 + i, f"{net} area", solid=True)
    for net, outline, priority in PLANES:
        add_zone(board, nets[net], IN2, outline, priority, f"{net} plane")
    for layer, name in ((F, "GND top"), (IN1, "GND plane"), (IN2, "GND inner 2"), (B, "GND bottom")):
        add_zone(board, nets["GND"], layer, box(0.3, 0.3, W - 0.3, H - 0.3), 0, name)
    for ref, (x, y, *_) in PLACE.items():
        if ref.startswith("H"):
            mounting_hole(board, x, y, (F, B), HOLE_KEEPOUT, "M2.5 screw head")
            mounting_hole(board, x, y, (IN1, IN2), HOLE_INNER, "M2.5 screw thread")
    for ref in SOLID:
        for pad in board.FindFootprintByReference(ref).Pads():
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for pad in board.FindFootprintByReference("J4").Pads():
        if pad.GetNumber() != "SH":
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for _ in range(4):
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        pcbnew.SaveBoard(str(BOARD), board, True)
        if not fix_thermals(board):
            break
    print(f"board routed: {len(board.GetTracks())} tracks and vias, {len(board.Zones())} copper areas")
    sys.exit(code)


if __name__ == "__main__":
    main()
