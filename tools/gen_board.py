"""Place the parts of board A and write robot-service-probe.kicad_pcb.

Run with the Python that ships with KiCad:
  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools/gen_board.py
It builds the board from the schematic netlist and the PLACE table. It stops when
the board already has tracks, so routing work is not lost, or when KiCad has it open.
--discard-tracks overrides the first check; run tools/route_board.py afterwards.
All coordinates are millimetres from the top left corner of the board.
"""
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
NAME = "robot-service-probe"
BOARD = ROOT / f"{NAME}.kicad_pcb"
KICAD = Path(r"C:\Program Files\KiCad\10.0")
W, H, RADIUS = 80.0, 45.0, 2.5
OX, OY = 50.0, 50.0                      # board corner on the drawing sheet

# ref: (x, y, rotation[, "B" for the bottom side])
PLACE = {
    # connectors, holes
    "J1": (8, 33.5, 90), "J2": (17.4, 4.6, 90), "J4": (50, 3.2, 180), "J5": (8.2, 41.6, 0),
    "JP2": (27, 2.2, 0), "JP1": (31, 2.2, 0), "J3": (35, 2.2, 0),
    "H1": (3, 3, 0), "H2": (3, 42, 0), "H3": (77, 3, 0), "H4": (77, 42, 0),
    # shell RC
    "R44": (12.5, 40.2, 0), "C41": (12.5, 42.9, 0),
    # VIN input
    "F1": (14.3, 34.1, 90), "Q1": (21, 33.9, 180), "Q2": (33.9, 33.9, 0), "D1": (21.2, 41, 180),
    "D2": (28.75, 38.75, 0), "C1": (28.05, 41, 0), "C2": (28.05, 43.15, 0), "R1": (30.65, 42.1, 90),
    "C3": (36.3, 41.1, 0),
    # 5 V buck
    "C4": (43.4, 32.35, 180), "C5": (43.4, 35.7, 180), "C6": (43.4, 39.05, 180), "C7": (43.4, 42.4, 180),
    "C8": (46.85, 33.9, 90), "U2": (51.7, 35.2, 0), "C9": (56, 33.95, 90), "L1": (60.1, 33.5, 0),
    "R4": (48.1, 38.6, 180), "R3": (48.1, 39.7, 180), "R2": (48, 41.15, 0),
    "R7": (54.4, 38.6, 0), "R6": (54.4, 39.7, 180), "C11": (54.4, 40.8, 180), "C10": (57, 40.8, 0),
    "R5": (57, 38.65, 270), "C12": (61.4, 38.55, 180), "C13": (61.4, 41.9, 180),
    # USB and 5 V source select
    "D3": (50, 10.7, 90), "R35": (53.3, 9.2, 180), "R36": (46.7, 9.2, 0), "C15": (53.3, 10.4, 180),
    "R10": (57.1, 9.35, 0), "C16": (57.1, 7.25, 0), "C18": (55.6, 12.6, 0), "U4": (55.5, 15.05, 0),
    "C14": (52.6, 15.5, 180), "R8": (54, 17.1, 0), "R9": (54, 18.2, 0), "C17": (48.7, 14.3, 0),
    "R37": (61.7, 7.1, 270), "R38": (62.97, 7.1, 270),
    # 3.3 V buck
    "U3": (50, 21, 0), "C20": (50, 23.3, 0), "C19": (49.3, 24.9, 0), "C21": (52, 18.7, 180),
    "L2": (55.4, 21.5, 0), "C22": (55.6, 24.9, 180), "C23": (55.6, 27, 180),
    # ESP32, antenna socket to the right edge
    "U1": (69.8, 18, 270), "C24": (74.2, 7, 0), "C25": (77.1, 7.5, 0), "C26": (70.85, 7.4, 180),
    "R12": (70.9, 5.9, 0), "R11": (73.5, 5.3, 0), "U7": (68.2, 3, 0), "C27": (71.7, 3.4, 0),
    "R15": (66.8, 7.15, 90), "R13": (58.2, 16.1, 180), "R14": (58.2, 17.36, 180),
    # CAN
    "D6": (15.2, 26.6, 180), "L3": (20.6, 26.6, 180), "R32": (20.6, 23.8, 180), "R31": (20.6, 29.4, 180),
    "R33": (16, 21.8, 0), "R34": (20.75, 21.8, 0), "C39": (24.4, 21.8, 90),
    "JP3": (15.2, 24.4, 0, "B"), "JP4": (22.2, 24.4, 180, "B"),
    "U10": (27.8, 26.6, 180), "C36": (28.9, 23.2, 180), "C37": (26.6, 23.2, 0), "C38": (28.6, 21.5, 180),
    "R29": (32, 20.9, 0), "Y1": (33.4, 27, 90), "R27": (33.3, 23.2, 180), "C35": (33.3, 24.3, 0),
    "C34": (33.8, 29.75, 180), "U9": (39, 25.4, 0), "C32": (41.2, 20.2, 0), "C33": (41.2, 18.8, 0),
    "R28": (44.2, 22.9, 90), "R30": (44.2, 28.7, 90),
    # target interface
    "D4": (14.2, 13.5, 0), "D5": (14.2, 18.4, 0), "U5": (22, 14.2, 180), "C28": (19.5, 18.4, 0),
    "R25": (23.9, 7.5, 0), "R26": (23.9, 8.6, 180), "C31": (23.9, 9.7, 180),
    "U6": (28.6, 9.7, 0), "C29": (31.8, 8.6, 180), "R16": (31.8, 9.7, 0), "R17": (31.8, 10.8, 0),
    "Q3": (35.2, 9.7, 0), "R18": (38.4, 9.1, 180), "R19": (38.4, 10.2, 0), "R22": (38.6, 7.2, 0),
    "U8": (28.3, 13.2, 180), "C30": (31.1, 12.4, 0), "R20": (31.1, 13.5, 0),
    "R21": (28.3, 15.4, 0), "R23": (28.3, 16.5, 0), "R24": (28.3, 17.6, 0),
    # buttons and LEDs
    "SW1": (67.65, 30.9, 0), "SW2": (75.25, 30.9, 0), "SW3": (68.8, 37.7, 0),
    "R39": (76.4, 35.8, 0), "R40": (76.4, 36.9, 0), "C40": (76.4, 38, 0),
    "R41": (66, 42.35, 0), "R42": (69.2, 42.35, 0), "R43": (72.4, 42.35, 0),
    "D7": (66, 43.8, 180), "D8": (69.2, 43.8, 180), "D9": (72.4, 43.8, 180),
    # test points, bottom side
    "TP1": (18, 33.2, 0, "B"), "TP5": (17.5, 40.5, 0, "B"), "TP2": (57, 16.1, 0, "B"),
    "TP3": (59.5, 27, 0, "B"), "TP17": (59.5, 31, 0, "B"), "TP4": (16.5, 6.5, 0, "B"),
    "TP6": (16.5, 9.9, 0, "B"), "TP7": (16.5, 13.1, 0, "B"), "TP8": (16.5, 16.3, 0, "B"),
    "TP9": (16.5, 19.5, 0, "B"), "TP10": (15.2, 28, 0, "B"), "TP11": (22.2, 28, 0, "B"),
    "TP12": (22.5, 6.5, 0, "B"), "TP13": (57, 12.5, 0, "B"), "TP14": (57, 20, 0, "B"),
    "TP15": (67, 29.5, 0, "B"), "TP16": (71.5, 29.5, 0, "B"),
}

# Bottom side names of the test points and jumpers.
TP_NAMES = {"TP1": "VIN_F", "TP2": "+5V", "TP3": "+3V3", "TP4": "VTREF", "TP5": "GND", "TP6": "SWDIO",
            "TP7": "SWCLK", "TP8": "SWO", "TP9": "NRST", "TP10": "CANH", "TP11": "CANL", "TP12": "GNDDET",
            "TP13": "IO10", "TP14": "IO14", "TP15": "TXD0", "TP16": "RXD0", "TP17": "GND"}
# Top side texts: (text, x, y, size, rotation)
TOP_TEXT = [
    ("USE J1 OR J2,\nNOT BOTH\n3.3 V TARGET\nONLY", 38.6, 14.8, 1.0, 0),
    ("BOOT", 67.65, 34.25, 0.8, 0), ("RESET", 75.25, 34.25, 0.8, 0), ("ARM", 73.7, 37.7, 1.0, 90),
    ("STAT", 65.6, 41.25, 0.8, 0), ("LINK", 68.9, 41.25, 0.8, 0), ("ARMED", 72.9, 41.25, 0.8, 0),
    ("OFF", 27, 7.2, 0.8, 0), ("TX", 31, 7.2, 0.8, 0), ("BOOT0", 35, 7.2, 0.8, 0),
    ("SHELL", 8.4, 39.45, 0.8, 0), ("J1", 5.4, 38.1, 1.0, 0), ("USB", 46.2, 10.4, 0.8, 0), ("J2", 10.6, 1.6, 1.0, 0),
]
BOTTOM_TEXT = [
    ("ROBOT SERVICE PROBE  REV 0.5", 41, 14, 1.0, 0),
    ("DISABLE MOTOR POWER\nBEFORE DEBUG", 41, 19.5, 1.5, 0),
    ("USE J1 OR J2, NOT BOTH\n3.3 V TARGET ONLY", 41, 25, 1.2, 0),
    ("NOT A SAFETY DEVICE", 41, 29, 1.0, 0),
    ("WI-FI LABEL", 41, 32.6, 1.0, 0),
    ("FIT L3 OR R31+R32", 18, 31, 0.8, 0),
]
LABEL_BOX = (26, 31.6, 56, 44)           # free area for the Wi-Fi label, bottom side

VIN_NETS = ["VIN", "VIN_F", "VIN_MID", "VIN_P", "PGATE", "BUCK_SW", "BUCK_BST"]
RULES = '''(version 1)
# 60 V nets keep 0.6 mm (IPC-2221, uncoated external conductors, 51-100 V).
# Two pairs only see a low voltage between them, and their parts are smaller than 0.6 mm:
# BUCK_BST rides about 5 V above BUCK_SW, and D2 holds PGATE within 13 V of VIN_MID.
(rule buck_boot_5V
  (condition "A.NetName == '/Power/BUCK_BST' && B.NetName == '/Power/BUCK_SW'")
  (constraint clearance (min 0.2mm)))
(rule gate_13V
  (condition "A.NetName == '/Power/PGATE' && B.NetName == '/Power/VIN_MID'")
  (constraint clearance (min 0.2mm)))
'''
STACKUP = [("F.Mask", 0.01524, None), ("F.Cu", 0.035, None), ("dielectric 1", 0.2104, ("prepreg", 4.4)),
           ("In1.Cu", 0.0152, None), ("dielectric 2", 1.065, ("core", 4.6)), ("In2.Cu", 0.0152, None),
           ("dielectric 3", 0.2104, ("prepreg", 4.4)), ("B.Cu", 0.035, None), ("B.Mask", 0.01524, None)]


def mm(value):
    return pcbnew.FromMM(float(value))


def at(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def netlist():
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "n.xml"
        subprocess.run([str(KICAD / "bin/kicad-cli.exe"), "sch", "export", "netlist", "--format", "kicadxml",
                        "-o", str(out), str(ROOT / f"{NAME}.kicad_sch")], check=True, capture_output=True)
        return ET.parse(out).getroot()


def load_footprint(name):
    lib, item = name.split(":")
    own = ROOT / "lib" / f"{lib}.pretty"
    folder = own if own.is_dir() else KICAD / "share/kicad/footprints" / f"{lib}.pretty"
    footprint = pcbnew.FootprintLoad(str(folder), item)
    if footprint is None:
        sys.exit(f"footprint not found: {name}")
    footprint.SetFPIDAsString(name)
    return footprint


def add_text(board, text, x, y, size, rot, layer):
    for i, line in enumerate(text.split("\n")):
        item = pcbnew.PCB_TEXT(board)
        item.SetText(line)
        item.SetLayer(layer)
        item.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        item.SetTextThickness(mm(max(0.12, size * 0.15)))
        item.SetTextAngleDegrees(rot)
        item.SetMirrored(layer == pcbnew.B_SilkS)
        item.SetPosition(at(x, y + (i - (text.count("\n")) / 2) * size * 1.5))
        board.Add(item)


def add_line(board, start, end, layer, width):
    line = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    line.SetStart(at(*start))
    line.SetEnd(at(*end))
    line.SetLayer(layer)
    line.SetWidth(mm(width))
    board.Add(line)


def outline(board):
    r = RADIUS
    for a, b in (((r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, r))):
        add_line(board, a, b, pcbnew.Edge_Cuts, 0.1)
    k = r * (1 - 2 ** -0.5)
    for a, m, b in (((0, r), (k, k), (r, 0)), ((W - r, 0), (W - k, k), (W, r)),
                    ((W, H - r), (W - k, H - k), (W - r, H)), ((r, H), (k, H - k), (0, H - r))):
        arc = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        arc.SetArcGeometry(at(*a), at(*m), at(*b))
        arc.SetLayer(pcbnew.Edge_Cuts)
        arc.SetWidth(mm(0.1))
        board.Add(arc)


def silk(board):
    for args in TOP_TEXT:
        add_text(board, *args, pcbnew.F_SilkS)
    for args in BOTTOM_TEXT:
        add_text(board, *args, pcbnew.B_SilkS)
    for ref, name in TP_NAMES.items():
        x, y = PLACE[ref][:2]
        add_text(board, name, x, y + 1.6, 0.8, 0, pcbnew.B_SilkS)
    for ref in ("JP3", "JP4"):
        x, y = PLACE[ref][:2]
        add_text(board, "120R", x, y - 1.7, 0.8, 0, pcbnew.B_SilkS)
    x1, y1, x2, y2 = LABEL_BOX
    for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
        add_line(board, a, b, pcbnew.B_SilkS, 0.15)
    # Pin 1 marks of J1 and J2: filled triangle and a number, on the free side of the pin.
    for x, y, dx, dy, tx, ty in ((8, 37.6, 0, -1, 9.6, 38.1), (12.2, 6.55, 1, 0, 10.4, 6.55)):
        mark = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
        points = [(x, y), (x - 0.6 * abs(dy) - 1.1 * dx, y - 0.6 * abs(dx) - 1.1 * dy),
                  (x + 0.6 * abs(dy) - 1.1 * dx, y + 0.6 * abs(dx) - 1.1 * dy)]
        chain = pcbnew.VECTOR_VECTOR2I([at(*p) for p in points])
        mark.SetPolyPoints(chain)
        mark.SetFilled(True)
        mark.SetLayer(pcbnew.F_SilkS)
        mark.SetWidth(mm(0.1))
        board.Add(mark)
        add_text(board, "1", tx, ty, 1.0, 0, pcbnew.F_SilkS)


def place(board, root):
    refs = {c.get("ref") for c in root.iter("comp")}
    if refs != set(PLACE):
        sys.exit(f"not placed: {sorted(refs - set(PLACE))}; not in schematic: {sorted(set(PLACE) - refs)}")
    pins = {}
    for net in root.iter("net"):
        name = net.get("name")
        if name.startswith("unconnected-"):          # KiCad stores a slash of a pin name escaped
            name = name.replace("/", "{slash}")
        item = pcbnew.NETINFO_ITEM(board, name)
        board.Add(item)
        for node in net.iter("node"):
            pins[node.get("ref"), node.get("pin")] = item
    for comp in root.iter("comp"):
        ref = comp.get("ref")
        x, y, rot, *side = PLACE[ref]
        fp = load_footprint(comp.findtext("footprint"))
        fp.SetReference(ref)
        fp.SetValue(comp.findtext("value"))
        for field in comp.iter("field"):
            if field.get("name") not in ("Footprint", "Reference", "Value"):
                fp.SetField(field.get("name"), field.text or "")
        sheet = comp.find("sheetpath")
        fp.SetPath(pcbnew.KIID_PATH(sheet.get("tstamps") + comp.findtext("tstamps")))
        fp.SetSheetname(sheet.get("names"))
        props = {p.get("name"): p.get("value") for p in comp.findall("property")}
        fp.SetSheetfile(props.get("Sheetfile", ""))
        fp.SetExcludedFromBOM("exclude_from_bom" in props)
        fp.SetDNP("dnp" in props)
        board.Add(fp)
        fp.SetPosition(at(x, y))
        if side:
            fp.Flip(at(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            if (ref, pad.GetNumber()) in pins:
                pad.SetNet(pins[ref, pad.GetNumber()])
        for field in fp.GetFields():
            if not field.IsReference():
                field.SetVisible(False)
        text = fp.Reference()
        text.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        text.SetTextThickness(mm(0.12))
        # Assembly drawing: every reference on the Fab layer. The board is too dense for silk
        # references of the small parts; the texts above name what a user has to find.
        text.SetLayer(pcbnew.B_Fab if side else pcbnew.F_Fab)
        text.SetPosition(fp.GetPosition())
        for item in list(fp.GraphicalItems()):
            if isinstance(item, pcbnew.PCB_TEXT) and item.GetText() == "${REFERENCE}":
                fp.Remove(item)


def project_settings():
    """Net classes and the limits of the PCB house. No DRC severity is changed."""
    path = ROOT / f"{NAME}.kicad_pro"
    data = json.loads(path.read_text(encoding="utf-8"))
    base = {"bus_width": 12, "clearance": 0.15, "diff_pair_gap": 0.2, "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.2, "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1,
            "name": "Default", "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647,
            "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": 0.2, "via_diameter": 0.5,
            "via_drill": 0.3, "wire_width": 6}
    extra = [("VIN60", 0.6, 1.0), ("Power", 0.2, 0.8), ("SHELL", 1.0, 1.0)]
    classes = [base] + [dict(base, name=n, clearance=c, track_width=t, priority=i)
                        for i, (n, c, t) in enumerate(extra)]
    patterns = [("*" + n, "VIN60") for n in VIN_NETS]
    patterns += [("*" + n, "Power") for n in ("+5V", "+3V3", "VBUS", "5V_BUCK", "BUCK3_SW")] + [("*SHELL", "SHELL")]
    data["net_settings"] = {"classes": classes, "meta": {"version": 5}, "net_colors": None,
                            "netclass_assignments": None,
                            "netclass_patterns": [{"netclass": c, "pattern": p} for p, c in patterns]}
    design = data.setdefault("board", {}).setdefault("design_settings", {})
    design["rules"] = {"min_clearance": 0.127, "min_track_width": 0.127, "min_via_diameter": 0.4,
                       "min_via_annular_width": 0.1, "min_through_hole_diameter": 0.2,
                       "min_hole_to_hole": 0.25, "min_hole_clearance": 0.2, "min_copper_edge_clearance": 0.3,
                       "min_silk_clearance": 0.0, "min_text_height": 0.8, "min_text_thickness": 0.12}
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    (ROOT / f"{NAME}.kicad_dru").write_text(RULES, encoding="utf-8", newline="\n")


def stackup_text():
    """JLCPCB JLC04161H-7628, 1.6 mm; values from https://jlcpcb.com/impedance."""
    rows = []
    for name, thickness, dielectric in STACKUP:
        kind, er = dielectric or ("copper" if name.endswith("Cu") else
                                  ("Top" if name[0] == "F" else "Bottom") + " Solder Mask", None)
        rows.append(f'\t\t\t(layer "{name}" (type "{kind}") (thickness {thickness})'
                    + (f' (material "FR4") (epsilon_r {er}) (loss_tangent 0.02)' if er else "") + ")")
    return "\t\t(stackup\n" + "\n".join(rows) + '\n\t\t\t(copper_finish "ENIG")\n\t\t\t(dielectric_constraints no)\n\t\t)\n'


def main():
    if list(ROOT.glob("~*.lck")):
        sys.exit("KiCad has this project open; close it first")
    if "--discard-tracks" not in sys.argv and BOARD.exists() and "(segment" in BOARD.read_text(encoding="utf-8"):
        sys.exit("the board has tracks; edit it in KiCad or with the routing script instead")
    board = pcbnew.CreateEmptyBoard()
    board.SetCopperLayerCount(4)
    board.GetDesignSettings().SetBoardThickness(mm(1.6))
    title = board.GetTitleBlock()
    title.SetTitle("Robot service probe - board A")
    title.SetRevision("0.5")
    title.SetDate("2026-12-29")
    place(board, netlist())
    outline(board)
    silk(board)
    pcbnew.SaveBoard(str(BOARD), board, True)
    text = BOARD.read_text(encoding="utf-8")
    text = text.replace("\t(setup\n", "\t(setup\n" + stackup_text(), 1)
    for name, use in (("In1.Cu", "GND"), ("In2.Cu", "PWR")):
        text = text.replace(f'"{name}" signal', f'"{name}" power "{use}"', 1)
    BOARD.write_text(text, encoding="utf-8", newline="\n")
    project_settings()
    print(f"board written: {len(PLACE)} parts")


if __name__ == "__main__":
    main()
