"""Write lib/service_probe.kicad_sym and the project footprints.

Only parts that the KiCad 10 libraries do not have are drawn here. Pin numbers come
from the datasheets listed in docs/pin-crosscheck.md.
"""
from pathlib import Path

from ksch import Library, Str, child, children, dump, num, parse

LIB = Path(__file__).resolve().parent.parent / "lib"
G = 2.54
FOOTPRINTS = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")
J1_FP = "MicroFit_43045-1600_BoardEdge"
J2_FP = "PinHeader_2x07_P1.27mm_Samtec_FTSH-107"
J4_FP = "USB_C_Receptacle_HRO_BoardEdge"


def font(hide=False, just=None):
    node = ["effects", ["font", ["size", "1.27", "1.27"]]]
    if just:
        node.append(["justify", just])
    return node


def prop(name, text, y=0.0, hide=True):
    node = ["property", Str(name), Str(text), ["at", "0", num(y * G), "0"]]
    if hide:
        node.append(["hide", "yes"])
    return node + [font()]


def pin(number, name, kind, x, y, angle, length=1.0):
    return ["pin", kind, "line", ["at", num(x * G), num(y * G), str(angle)],
            ["length", num(length * G)], ["name", Str(name), font()], ["number", Str(number), font()]]


def symbol(name, ref, box, pins, footprint, datasheet, description, extra=(), offset=0.508):
    x1, y1, x2, y2 = box
    body = ["symbol", Str(f"{name}_0_1"),
            ["rectangle", ["start", num(x1 * G), num(y1 * G)], ["end", num(x2 * G), num(y2 * G)],
             ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]]
    return ["symbol", Str(name), ["pin_names", ["offset", num(offset)]],
            ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
            prop("Reference", ref, y2 + 0.6, False), prop("Value", name, y1 - 0.6, False),
            prop("Footprint", footprint), prop("Datasheet", datasheet), prop("Description", description),
            body + list(extra), ["symbol", Str(f"{name}_1_1")] + pins]


def renamed(stock, lib_id, name, texts, numbers=None):
    """Copy a stock symbol under a new name, with new texts and pin numbers."""
    tree = stock.get(lib_id).for_schematic()
    old = lib_id.split(":")[1]
    tree[1] = Str(name)
    for unit in children(tree, "symbol"):
        unit[1] = Str(name + str(unit[1])[len(old):])
        for p in children(unit, "pin"):
            number = child(p, "number")
            number[1] = Str((numbers or {}).get(str(number[1]), str(number[1])))
    for p in children(tree, "property"):
        if str(p[1]) in texts:
            p[2] = Str(texts[str(p[1])])
    return tree


def build():
    stock = Library(("none", None))
    # Switch channels are passive: a FET switch passes a signal, it does not drive one.
    a_pins = [pin(str(2 + i), f"A{i + 1}", "passive", -5, 4 - i, 0) for i in range(8)]
    b_pins = [pin(str(18 - i), f"B{i + 1}", "passive", 5, 4 - i, 180) for i in range(8)]
    parts = [
        symbol("SN74CBTLV3245A", "U", (-4, -7, 4, 5.5),
               a_pins + b_pins + [pin("19", "~{OE}", "input", -5, -6, 0), pin("1", "NC", "free", 5, -6, 180),
                                  pin("20", "VCC", "power_in", 0, 6.5, 270),
                                  pin("10", "GND", "power_in", 0, -8, 90)],
               "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm",
               "https://www.ti.com/lit/ds/symlink/sn74cbtlv3245a.pdf",
               "Low-voltage octal FET bus switch, no direction pin, Ioff, TSSOP-20"),
        symbol("TCAN3413", "U", (-4, -4, 4, 4),
               [pin("1", "TXD", "input", -5, 2, 0), pin("4", "RXD", "output", -5, 3, 0),
                pin("8", "STB", "input", -5, -2, 0), pin("3", "VCC", "power_in", -1, 5, 270),
                pin("5", "VIO", "power_in", 1, 5, 270), pin("2", "GND", "power_in", 0, -5, 90),
                pin("7", "CANH", "bidirectional", 5, 1, 180), pin("6", "CANL", "bidirectional", 5, -1, 180)],
               "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "https://www.ti.com/lit/ds/symlink/tcan3413.pdf",
               "3.3 V CAN FD transceiver, 8 Mbit/s, VIO, standby, SOIC-8"),
        symbol("TLV803E", "U", (-3, -2, 3, 2),
               [pin("3", "VDD", "power_in", 0, 3, 270), pin("1", "GND", "power_in", 0, -3, 90),
                pin("2", "~{RESET}", "open_collector", 4, 0, 180)],
               "Package_TO_SOT_SMD:SOT-23", "https://www.ti.com/lit/ds/symlink/tlv803e.pdf",
               "Voltage supervisor, open drain, pin 1 = GND version, SOT-23"),
        symbol("ESD2CANFD24", "D", (-2, -1.5, 2, 1.5),
               [pin("1", "IO", "passive", -1, 2.5, 270), pin("2", "IO", "passive", 1, 2.5, 270),
                pin("3", "GND", "passive", 0, -2.5, 90)],
               "Package_TO_SOT_SMD:SOT-23", "https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf",
               "2-channel CAN FD ESD protection, 24 V, SOT-23"),
        symbol("CMC_ACT45B", "L", (-1.5, -1.6, 1.5, 1.6),
               [pin("1", "1", "passive", -2.5, 1, 0), pin("4", "4", "passive", 2.5, 1, 180),
                pin("2", "2", "passive", -2.5, -1, 0), pin("3", "3", "passive", 2.5, -1, 180)],
               "service_probe:CMC_TDK_ACT45B",
               "https://product.tdk.com/system/files/dam/doc/product/emc/emc/cmf_cmc/catalog/cmf_automotive_signal_act45b_en.pdf",
               "Common-mode choke for CAN, windings 1-4 and 2-3"),
        symbol("ServicePort_J1", "J", (-6, -10, 6, 8),
               [pin(n, t, "passive", -7, y, 0) for n, t, y in (
                   ("1", "P1 VIN", 7), ("3", "1 CANH", 5), ("11", "2 CANL", 4), ("5", "4 UART in", 3),
                   ("13", "5 UART out", 2), ("8", "7 SWDIO", 1), ("16", "9 SWCLK", 0), ("6", "11 SWO", -1),
                   ("14", "12 NRST", -2), ("12", "13 VTREF", -3), ("10", "14 PLUG_DET", -4),
                   ("9", "P2 GND", -5), ("2", "3 GND", -6), ("4", "6 GND", -7), ("7", "8 GND", -8),
                   ("15", "10 GND", -9))],
               f"service_probe:{J1_FP}",
               "https://www.molex.com/en-us/products/part-detail/430451600",
               "Service port harness header. Pin number = Micro-Fit pin, name = contact in the brief"),
        renamed(stock, "Interface_CAN_LIN:MCP2517FD-xSL", "MCP2518FD-SL",
                {"Value": "MCP2518FD-SL", "Description": "CAN FD controller with SPI, SOIC-14",
                 "Datasheet": "https://ww1.microchip.com/downloads/en/DeviceDoc/External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf"}),
        renamed(stock, "Transistor_FET:IRF9540N", "IRFR5410",
                {"Value": "IRFR5410", "Description": "P-channel MOSFET, -100 V, -13 A, 205 mohm, DPAK",
                 "Footprint": "Package_TO_SOT_SMD:TO-252-2",
                 "ki_fp_filters": "TO?252*",
                 "Datasheet": "https://www.infineon.com/dgdl/irfr5410pbf.pdf?fileId=5546d462533600a40153563296ee20e8"}),
    ]
    tree = ["kicad_symbol_lib", ["version", "20251024"], ["generator", Str("kicad_symbol_editor")],
            ["generator_version", Str("10.0")]] + parts
    (LIB / "service_probe.kicad_sym").write_text(dump(tree) + "\n", encoding="utf-8", newline="\n")

    # TDK ACT45B land pattern: 5.9 x 3.4 mm outside, 3.2 x 1.6 mm inside.
    pads = [["pad", Str(n), "smd", "rect", ["at", x, y], ["size", "1.35", "0.9"],
             ["layers", Str("F.Cu"), Str("F.Mask"), Str("F.Paste")]]
            for n, x, y in (("1", "-2.275", "-1.25"), ("2", "-2.275", "1.25"),
                            ("3", "2.275", "1.25"), ("4", "2.275", "-1.25"))]

    def line(x1, y1, x2, y2, layer, width):
        return ["fp_line", ["start", x1, y1], ["end", x2, y2],
                ["stroke", ["width", width], ["type", "solid"]], ["layer", Str(layer)]]

    def rect(x, y, layer, width):
        return ["fp_rect", ["start", f"-{x}", f"-{y}"], ["end", x, y],
                ["stroke", ["width", width], ["type", "solid"]], ["fill", "no"], ["layer", Str(layer)]]

    def text(name, value, y, layer):
        return ["property", Str(name), Str(value), ["at", "0", y, "0"], ["layer", Str(layer)],
                ["effects", ["font", ["size", "1", "1"], ["thickness", "0.15"]]]]

    footprint = ["footprint", Str("CMC_TDK_ACT45B"), ["version", "20241229"], ["generator", Str("pcbnew")],
                 ["layer", Str("F.Cu")],
                 ["descr", Str("TDK ACT45B common-mode choke, 4.5 x 3.2 x 2.8 mm, land pattern from datasheet page 3")],
                 ["attr", "smd"], text("Reference", "REF**", "-2.8", "F.SilkS"),
                 text("Value", "CMC_TDK_ACT45B", "2.8", "F.Fab"),
                 line("-1.3", "-1.75", "1.3", "-1.75", "F.SilkS", "0.12"),
                 line("-1.3", "1.75", "1.3", "1.75", "F.SilkS", "0.12"),
                 ["fp_circle", ["center", "-3.4", "-1.25"], ["end", "-3.3", "-1.25"],
                  ["stroke", ["width", "0.2"], ["type", "solid"]], ["fill", "yes"], ["layer", Str("F.SilkS")]],
                 rect("2.25", "1.6", "F.Fab", "0.1"), rect("3.2", "1.95", "F.CrtYd", "0.05")] + pads
    (LIB / "service_probe.pretty" / "CMC_TDK_ACT45B.kicad_mod").write_text(
        dump(footprint) + "\n", encoding="utf-8", newline="\n")

    samtec_ftsh()
    trim_silk("Connector_Molex", "Molex_Micro-Fit_3.0_43045-1600_2x08_P3.00mm_Horizontal", J1_FP, "min", -7.7)
    trim_silk("Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-12", J4_FP, "max", 2.9)


def samtec_ftsh():
    """KiCad 2x07 1.27 mm header with the pads of the Samtec FTSH-1XX-XX-XXX-DV-XXX drawing, revision H.

    Pads 2.79 x 0.74 mm, 6.86 mm outside. KiCad has 2.4 mm pads, 6.3 mm outside. Pin order is the same.
    """
    source = "PinHeader_2x07_P1.27mm_Vertical_SMD"
    text = (FOOTPRINTS / "Connector_PinHeader_1.27mm.pretty" / f"{source}.kicad_mod").read_text(encoding="utf-8")
    tree = parse(text)
    pads = 0
    for item in tree:
        if not isinstance(item, list):
            continue
        if item[0] == "pad":
            place, size = (next(k for k in item if isinstance(k, list) and k[0] == n) for n in ("at", "size"))
            place[1] = "2.035" if float(place[1]) > 0 else "-2.035"
            size[1:3] = ["2.79", "0.74"]
            pads += 1
        elif item[0] == "descr":
            item[1] = Str(f"KiCad footprint {source} with the pads of Samtec drawing FTSH-1XX-XX-XXX-DV-XXX rev H")
    if pads != 14:
        raise SystemExit(f"{source}: expected 14 pads, found {pads}")
    tree[1] = Str(J2_FP)
    (LIB / "service_probe.pretty" / f"{J2_FP}.kicad_mod").write_text(dump(tree) + "\n", encoding="utf-8", newline="\n")


def trim_silk(lib, source, name, keep, limit):
    """Copy a KiCad footprint and cut the silk screen that would lie beyond the board edge.

    The connector body overhangs the edge. Pads, holes, courtyard and Fab layer are unchanged.
    """
    tree = parse((FOOTPRINTS / f"{lib}.pretty" / f"{source}.kicad_mod").read_text(encoding="utf-8"))
    out = []
    for item in tree:
        if isinstance(item, list) and item[0] == "fp_line" and "F.SilkS" in item_layer(item):
            start, end = (next(k for k in item if isinstance(k, list) and k[0] == n) for n in ("start", "end"))
            (x1, y1), (x2, y2) = ((float(k[1]), float(k[2])) for k in (start, end))
            inside = (lambda y: y >= limit) if keep == "min" else (lambda y: y <= limit)
            if not inside(y1) and not inside(y2):
                continue
            if not (inside(y1) and inside(y2)):
                x = x1 + (x2 - x1) * (limit - y1) / (y2 - y1)
                cut = start if not inside(y1) else end
                cut[1:3] = [f"{x:g}", f"{limit:g}"]
        if isinstance(item, list) and item[0] == "descr":
            item[1] = Str(f"KiCad footprint {source}, silk screen cut at the board edge")
        out.append(item)
    out[1] = Str(name)
    (LIB / "service_probe.pretty" / f"{name}.kicad_mod").write_text(dump(out) + "\n", encoding="utf-8", newline="\n")


def item_layer(item):
    return next((k[1] for k in item if isinstance(k, list) and k[0] == "layer"), "")


if __name__ == "__main__":
    build()
    print("library written")
