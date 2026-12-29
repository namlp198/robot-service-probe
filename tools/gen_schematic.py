"""Draw the schematic of board A (robot-service-probe).

Writes the root sheet, five sub sheets, the project file and the library tables.
It overwrites the .kicad_sch files, so edits made in KiCad are lost: use it only
while the script is the source of the drawing. It stops when KiCad has a file open.
It never reads checks/expected_nets.yaml; that file is the independent reference.
"""
import json
import sys
from pathlib import Path

import gen_library
from ksch import Library, Sheet, Str, dump, num, uid, G

ROOT = Path(__file__).resolve().parent.parent
PROJECT = "robot-service-probe"
REV, DATE = "0.5", "2026-12-29"
LIB = "service_probe"

# value -> (footprint, manufacturer, MPN, LCSC, rating shown on the sheet)
R0402 = "Resistor_SMD:R_0402_1005Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
C1210 = "Capacitor_SMD:C_1210_3225Metric"


# (value, footprint): (manufacturer, MPN, LCSC, extra field, its text). Values and stock from
# jlcsearch.tscircuit.com, 2026-12-29. All resistors are 1 %: the dividers R6/R7 and R8/R9 need it.
_UR, _SAM = "UNI-ROYAL", "Samsung"
GENERIC = {
    ("0", R0402): (_UR, "0402WGF0000TCE", "C17168"), ("22", R0402): (_UR, "0402WGF220JTCE", "C25092"),
    ("33", R0402): (_UR, "0402WGF330JTCE", "C25105"), ("470", R0402): (_UR, "0402WGF4700TCE", "C25117"),
    ("1k", R0402): (_UR, "0402WGF1001TCE", "C11702"), ("5.1k", R0402): (_UR, "0402WGF5101TCE", "C25905"),
    ("10k", R0402): (_UR, "0402WGF1002TCE", "C25744"), ("31.6k", R0402): (_UR, "0402WGF3162TCE", "C11463"),
    ("49.9k", R0402): (_UR, "0402WGF4992TCE", "C25897"), ("100k", R0402): (_UR, "0402WGF1003TCE", "C25741"),
    ("158k", R0402): (_UR, "0402WGF1583TCE", "C99856"), ("330k", R0402): (_UR, "0402WGF3303TCE", "C25778"),
    ("0", R0603): (_UR, "0603WAF0000T5E", "C21189"), ("100k", R0603): (_UR, "0603WAF1003T5E", "C25803"),
    ("432k", R0603): (_UR, "0603WAF4323T5E", "C23171"), ("1", R0805): (_UR, "0805W8F100KT5E", "C25271"),
    ("60.4", R1206): (_UR, "1206W4F604JT5E", "C57572"), ("1M", R1206): (_UR, "1206W4F1004T5E", "C17927"),
    ("15p", C0402): ("FH", "0402CG150J500NT", "C1548", "C0G"), ("100p", C0402): ("FH", "0402CG101J500NT", "C1546", "C0G"),
    ("2.2n", C0402): ("Yageo", "CC0402KRX7R9BB222", "C106861", "X7R"), ("3.3n", C0402): ("Yageo", "CC0402KRX7R9BB332", "C107028", "X7R"),
    ("4.7n", C0402): ("Yageo", "CC0402KRX7R9BB472", "C106208", "X7R"), ("100n", C0402): (_SAM, "CL05B104KB54PNC", "C307331", "X7R"),
    ("1u", C0603): (_SAM, "CL10A105KB8NNNC", "C15849", "X5R"), ("100n", C0805): (_SAM, "CL21B104KCFNNNE", "C28233", "X7R"),
}


def generic(value, fp, fields):
    """Order data of a common resistor or capacitor, unless the sheet names a part."""
    if fields or (value, fp) not in GENERIC:
        return fields
    maker, number, lcsc, *kind = GENERIC[value, fp]
    return {**mpn(maker, number, lcsc), **({"Dielectric": kind[0]} if kind else {"Tolerance": "1 %"})}


def mpn(maker, number, lcsc="", datasheet=None):
    fields = {"Manufacturer": maker, "MPN": number, "LCSC": lcsc}
    if datasheet:
        fields["Datasheet"] = datasheet
    return fields


class Board(Sheet):
    """Shortcuts for the parts used many times."""

    def r(self, ref, value, x, y, rot=0, fp=R0402, **kw):
        kw["fields"] = generic(value, fp, kw.get("fields"))
        return self.part("Device:R", ref, value, x, y, rot, fp=fp, **kw)

    def c(self, ref, value, x, y, rot=0, fp=C0402, rating=None, **kw):
        kw["fields"] = generic(value, fp, kw.get("fields"))
        return self.part("Device:C", ref, value, x, y, rot, fp=fp, rating=rating, **kw)

    def cap_to_gnd(self, ref, value, x, rail, fp=C0402, rating=None, **kw):
        """Capacitor from a horizontal rail down to its own ground symbol."""
        self.c(ref, value, x, rail + 3.5, fp=fp, rating=rating, **kw)
        self.wire((x, rail), (x, rail + 2))
        self.gnd((x, rail + 5))

    def tp(self, ref, name, x, y, rot=0, show=True):
        side = {0: {"Reference": (0.6, -1.4, "left"), "Value": (0.6, -0.6, "left")},
                90: {"Reference": (-1.6, 0, "right")}, 270: {"Reference": (1.6, 0, "left")},
                180: {"Reference": (0.6, 0.9, "left"), "Value": (0.6, 1.7, "left")}}[rot]
        if not show:
            side = {**side, "Value": None}
        self.part("Connector:TestPoint", ref, name, x, y, rot, texts={"Value": None, **side},
                  fp="TestPoint:TestPoint_Pad_D1.5mm", in_bom=False)


# ---------------------------------------------------------------------------
def power_sheet(s):
    s.frame(5, 10, 73, 41, "VIN INPUT: FUSE, SURGE CLAMP, REVERSE POLARITY, SOFT START")
    y = 22
    s.port("VIN", (9, y), 180, "input")
    s.wire((9, y), (14, y))
    s.tp("TP1", "VIN_F", 20, y)                   # after the fuse, so a slip of the probe blows F1
    s.part("Device:Fuse", "F1", "045201.5MRL", 15.5, y, 90, fp="Fuse:Fuse_Littelfuse-NANO2-451_453",
           rating="1.5 A slow, 125 V DC",
           fields=mpn("Littelfuse", "045201.5MRL", "C151122",
                      "https://docs.rs-online.com/de6f/0900766b8002c943.pdf"),
           texts={"Reference": (0, -1.0, None), "Value": (0, 1.1, None), "Rating": (0, 1.9, None)})
    s.wire((17, y), (24, y))
    s.label("VIN_F", (17.3, y))
    s.wire((21, y), (21, 26))
    s.part("Device:D_TVS", "D1", "SMCJ60CA", 21, 27.5, 90, fp="Diode_SMD:D_SMC",
           fields=mpn("BORN", "SMCJ60CA", "C511910",
                      "https://datasheet.lcsc.com/datasheet/pdf/2fbf12c65b5205f8a570dec2e320393c.pdf?productCode=C511910"),
           rating="VRWM 60 V", texts={"Reference": (-1.0, -0.8, "right"), "Value": (-1.0, 0, "right"),
                                      "Rating": (-1.0, 0.8, "right")})
    s.gnd((21, 29))
    fet = mpn("Infineon", "IRFR5410TRPBF", "C3018")
    fet_fp = "Package_TO_SOT_SMD:TO-252-2"
    s.part(f"{LIB}:IRFR5410", "Q1", "IRFR5410", 26, 23, 90, fp=fet_fp, fields=fet,
           texts={"Reference": (0, -2.9, None), "Value": (0, -2.1, None)})
    s.part(f"{LIB}:IRFR5410", "Q2", "IRFR5410", 42, 23, 90, "y", fp=fet_fp, fields=fet,
           texts={"Reference": (0, -2.9, None), "Value": (0, -2.1, None)})
    s.wire((28, y), (40, y))
    s.label("VIN_MID", (30, y))
    s.wire((26, 25), (26, 29), (43, 29))
    s.wire((42, 25), (42, 29))
    s.label("PGATE", (26.5, 29))
    s.wire((31, y), (31, 24))
    s.c("C1", "1u", 31, 25.5, fp=C0805, rating="50 V", fields=mpn("Samsung", "CL21B105KBFNNNE", "C28323"))
    s.wire((31, 27), (31, 29))
    s.wire((36, y), (36, 24))
    s.part("Device:D_Zener", "D2", "BZT52C12", 36, 25.5, 270, fp="Diode_SMD:D_SOD-123",
           fields=mpn("GOODWORK", "BZT52C12", "C2932744", "https://www.lcsc.com/datasheet/C2932744.pdf"))
    s.wire((36, 27), (36, 29))
    s.wire((34, 29), (34, 31))
    s.r("R1", "100k", 34, 32.5, fp=R0603)
    s.gnd((34, 34))
    s.c("C2", "22n", 44.5, 29, 90, fp=C0805, rating="100 V", fields=mpn("Yageo", "CC0805KRX7R0BB223", "C107137"))
    s.wire((46, 29), (48, 29), (48, y))
    s.wire((44, y), (80, y))
    s.label("VIN_P", (44.5, y))
    s.part("Device:C_Polarized", "C3", "10u", 52, 25.5, fp="Capacitor_SMD:CP_Elec_6.3x7.7",
           rating="100 V", fields=mpn("ROQANG", "RVT2A100M0607", "C72482", "https://www.lcsc.com/datasheet/C72482.pdf"))
    s.wire((52, y), (52, 24))
    s.gnd((52, 27))
    for ref, x in (("C4", 56), ("C5", 60), ("C6", 64), ("C7", 68)):
        s.cap_to_gnd(ref, "2.2u", x, y, fp=C1210, rating="100 V",
                     fields=mpn("Samsung", "CL32B225KCJSNNE", "C55151"))
    s.power("PWR_FLAG", (50, y))
    s.text("Q1: body diode blocks reversed VIN. Q2 with C2: output slope = (VIN - 4 V) / (R1 x C2), inrush at most 0.5 A (60 V).\n"
           "C1 >> C2 keeps Q1/Q2 off during a 60 V hot plug: 60 V x C2 / (C1 + C2) = 1.3 V, below VGS(th) min 2 V.\n"
           "D2 clamps VGS at 12 V (limit 20 V). All parts on VIN: 100 V or more. VIN copper spacing: 60 V.",
           (6.5, 36.5))

    # --- 5 V buck ---
    s.frame(74, 10, 157, 41, "5 V / 1 A BUCK, 396 kHz")
    s.cap_to_gnd("C8", "100n", 76, y, fp=C0805, rating="100 V")
    s.wire((80, y), (89, y))
    s.wire((81, y), (81, 23))
    s.r("R2", "432k", 81, 24.5, fp=R0603)
    s.wire((81, 26), (81, 29))
    s.r("R3", "100k", 81, 30.5)
    s.gnd((81, 32))
    s.wire((81, 27), (86, 27), (86, 24), (89, 24))
    s.label("BUCK_UVLO", (81.3, 27))
    s.part("Regulator_Switching:LM5164DDA", "U2", "LM5164DDAR", 94, 25,
           fp="Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm_ThermalVias",
           fields=mpn("Texas Instruments", "LM5164DDAR", "C477928"))
    s.wire((89, 27), (89, 29))
    s.label("BUCK_RON", (89, 28.6), 180)
    s.r("R4", "31.6k", 89, 30.5)
    s.gnd((89, 32))
    s.wire((93, 30), (95, 30))
    s.gnd((94, 30))
    s.nc((99, 27))
    s.wire((99, 22), (100, 22), (100, 20), (104, 20))
    s.label("BUCK_BST", (100.2, 20))
    s.wire((104, 20), (104, 20.5))
    s.c("C9", "2.2n", 104, 22, rating="50 V")
    s.wire((104, 23.5), (104, 24))
    s.wire((99, 24), (112, 24))
    s.label("BUCK_SW", (106, 24))
    s.part("Device:L", "L1", "33u", 113.5, 24, 90, fp="Inductor_SMD:L_Bourns_SRN6045TA",
           fields=mpn("Bourns", "SRN6045TA-330M", "C2044311",
                      "https://www.bourns.com/docs/Product-Datasheets/SRN6045TA.pdf"), rating="Isat 2 A")
    s.wire((115, 24), (152, 24))
    s.label("5V_BUCK", (118, 24))
    s.wire((110, 24), (110, 29), (111, 29))
    s.r("R5", "100k", 112.5, 29, 90, fp=R0603)
    s.wire((114, 29), (121, 29))
    s.label("BUCK_RAMP", (116, 29))
    s.c("C10", "3.3n", 122.5, 29, 90, rating="50 V")
    s.wire((124, 29), (125, 29), (125, 24))
    s.wire((115, 29), (115, 30))
    s.c("C11", "100p", 115, 31.5, rating="50 V")
    s.wire((115, 33), (115, 34))
    s.wire((99, 26), (102, 26), (102, 34), (129, 34))
    s.label("BUCK_FB", (103, 34))
    s.wire((129, 24), (129, 28))
    s.r("R6", "158k", 129, 29.5)
    s.wire((129, 31), (129, 35))
    s.r("R7", "49.9k", 129, 36.5)
    s.gnd((129, 38))
    for ref, x in (("C12", 135), ("C13", 140)):
        s.cap_to_gnd(ref, "22u", x, 24, fp=C1210, rating="25 V",
                     fields=mpn("Samsung", "CL32A226KAJNNNE", "C52306"))
    s.power("PWR_FLAG", (146, 24))
    s.text("VOUT = 1.2 V x (1 + 158k / 49.9k) = 5.0 V\nUVLO: on 8.0 V, off 7.5 V\n"
           "R5, C10, C11: type 3 ripple injection", (133, 32))

    # --- power mux ---
    s.frame(5, 43, 73, 82, "5 V SOURCE SELECT: ROBOT FIRST, USB SECOND, NO BACK-FEED")
    y = 52
    s.wire((10, y), (36, y))
    s.label("5V_BUCK", (10, y))
    s.cap_to_gnd("C14", "1u", 16, y, fp=C0603, rating="50 V")
    s.wire((22, y), (22, 54))
    s.r("R8", "330k", 22, 55.5)
    s.wire((22, 57), (22, 60))
    s.r("R9", "100k", 22, 61.5)
    s.gnd((22, 63))
    s.wire((22, 58), (28, 58), (28, 53), (36, 53))
    s.label("MUX_PR1", (29, 53))
    s.wire((36, 55), (34, 55), (34, y))
    s.part("Power_Management:TPS2116DRL", "U4", "TPS2116DRLR", 40, 54, fp="Package_TO_SOT_SMD:SOT-583-8",
           fields=mpn("Texas Instruments", "TPS2116DRLR", "C3235557"))
    s.gnd((40, 58))
    s.nc((44, 56))
    s.wire((36, 56), (32, 56), (32, 68), (9, 68))
    s.power("VBUS", (12, 68))
    s.power("PWR_FLAG", (9, 68))
    s.cap_to_gnd("C15", "100n", 16, 68, rating="50 V")
    s.wire((26, 68), (26, 69))
    s.r("R10", "1", 26, 70.5, fp="Resistor_SMD:R_0805_2012Metric")
    s.wire((26, 72), (26, 74))
    s.label("VBUS_DAMP", (26, 73.2))
    s.c("C16", "10u", 26, 75.5, fp=C0805, rating="25 V", fields=mpn("Samsung", "CL21A106KAYNNNE", "C15850"))
    s.gnd((26, 77))
    s.wire((44, y), (66, y))
    s.c("C17", "100u", 49, y + 3.5, fp=C1206, rating="6.3 V", fields=mpn("Samsung", "CL31A107MQHNNNE", "C15008"))
    s.wire((49, y), (49, y + 2))
    s.gnd((49, y + 5))
    s.cap_to_gnd("C18", "22u", 55, y, fp=C0805, rating="25 V",
                 fields=mpn("Samsung", "CL21A226MAQNNNE", "C45783"))
    s.tp("TP2", "+5V", 60, y)
    s.power("+5V", (66, y))
    s.text("Priority mode: MODE and PR1 follow VIN1. The robot supply wins above 4.3 V.\n"
           "R10 + C16 damp the USB hot plug (TPS2116 limit 6 V).", (33, 74))

    # --- 3.3 V buck ---
    s.frame(74, 43, 157, 82, "3.3 V / 2 A BUCK, 1.1 MHz")
    s.power("+5V", (79, y))
    s.wire((79, y), (98, y))
    s.cap_to_gnd("C19", "10u", 83, y, fp=C0805, rating="25 V",
                 fields=mpn("Samsung", "CL21A106KAYNNNE", "C15850"))
    s.cap_to_gnd("C20", "100n", 89, y, rating="50 V")
    s.part("Regulator_Switching:AP63203WU", "U3", "AP63203WU-7", 102, 53, fp="Package_TO_SOT_SMD:TSOT-23-6",
           fields=mpn("Diodes", "AP63203WU-7", "C780769"))
    s.wire((98, 54), (96, 54), (96, y))
    s.gnd((102, 56))
    s.wire((106, 53), (108, 53), (108, 57), (113, 57))
    s.label("BUCK3_BST", (108, 57))
    s.wire((113, 56), (113, 57))
    s.c("C21", "100n", 113, 54.5, rating="50 V")
    s.wire((113, y), (113, 53))
    s.wire((106, y), (118, y))
    s.label("BUCK3_SW", (113.5, y))
    s.part("Device:L", "L2", "3.9u", 119.5, y, 90, fp="Inductor_SMD:L_Sunlord_SWPA4030S",
           fields=mpn("Sunlord", "SWPA4030S3R9MT", "C96899"), rating="3 A")
    s.wire((121, y), (152, y))
    s.wire((106, 54), (107, 54), (107, 60), (124, 60), (124, y))
    for ref, x in (("C22", 128), ("C23", 133)):
        s.cap_to_gnd(ref, "22u", x, y, fp=C0805, rating="25 V",
                     fields=mpn("Samsung", "CL21A226MAQNNNE", "C45783"))
    s.tp("TP3", "+3V3", 139, y)
    s.power("+3V3", (145, y))
    s.power("PWR_FLAG", (151, y))
    s.wire((80, 70), (92, 70))
    s.tp("TP5", "GND", 80, 70)
    s.tp("TP17", "GND", 85, 70)
    s.power("PWR_FLAG", (92, 70))
    s.gnd((88, 70))


# ---------------------------------------------------------------------------
def esp32_sheet(s):
    s.frame(5, 6, 42, 46, "RESET AND 3.3 V SUPERVISOR")
    s.power("+3V3", (13, 22))
    s.wire((13, 22), (13, 26))
    s.wire((8, 23), (13, 23))
    s.c("C27", "100n", 8, 24.5)
    s.gnd((8, 26))
    s.part(f"{LIB}:TLV803E", "U7", "TLV803EA29DBZR", 13, 29, fp="Package_TO_SOT_SMD:SOT-23",
           fields=mpn("Texas Instruments", "TLV803EA29DBZR", "C1852114"),
           texts={"Reference": (0.7, -3.3, "left"), "Value": (0.7, -2.5, "left")})
    s.gnd((13, 32))
    s.wire((17, 29), (27, 29))
    s.wire((21, 29), (21, 33), (22, 33))
    s.port("PG_3V3_N", (22, 33))
    s.r("R12", "470", 28.5, 29, 90)
    s.wire((30, 29), (54, 29))
    s.label("ESP_EN", (43, 29))
    s.power("+3V3", (33, 23))
    s.wire((33, 23), (33, 24))
    s.r("R11", "10k", 33, 25.5)
    s.wire((33, 27), (33, 29))
    s.cap_to_gnd("C26", "1u", 37, 29, fp=C0603, rating="50 V")
    s.text("3V3 below 2.93 V or SW2 pressed:\nEN goes low and the bus switch opens.\nEN rises 200 ms after 3V3 is good.",
           (6.5, 38.5))

    # Module. Left pins x = 54, right pins x = 66, IO n at the rows of the stock symbol.
    s.dx = 5
    s.wire((49, 29), (54, 29))
    s.part("RF_Module:ESP32-S3-WROOM-1", "U1", "ESP32-S3-WROOM-1U-N16R2", 60, 38,
           fp="RF_Module:ESP32-S3-WROOM-1U",
           fields=mpn("Espressif", "ESP32-S3-WROOM-1U-N16R2", "C3013945",
                      "https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf"),
           texts={"Reference": (1, -12.4, "left"), "Value": (1, -11.6, "left")})
    s.wire((60, 27), (60, 17), (71, 17))
    s.power("+3V3", (60, 17))
    s.cap_to_gnd("C24", "22u", 66, 17, fp=C0805, rating="25 V",
                 fields=mpn("Samsung", "CL21A226MAQNNNE", "C45783"))
    s.cap_to_gnd("C25", "100n", 71, 17)
    s.gnd((60, 49))
    left = {"BOOT_BTN": (31, "input"), "VTREF_ADC": (32, "input"), "CAN_INT": (33, "input"),
            "CAN_SCK": (35, "output"), "CAN_MOSI": (36, "output"), "ARM_BTN": (37, "input"),
            "ESP_BOOT0": (38, "output"), "BUS_EN_STAT": (39, "input"), "ESP_SWO": (40, "input"),
            "ESP_NRST": (44, "output"), "CAN_MISO": (46, "input"), "CAN_CS": (47, "output")}
    for net, (y, shape) in left.items():
        s.wire((54, y), (52, y))
        s.port(net, (52, y), 180, shape)
    for net, y in (("ESP_SWDIO", 42), ("ESP_SWCLK", 43)):
        s.wire((54, y), (49, y))
        s.label(net, (49, y))
    for net, ref, y in (("TP_IO10", "TP13", 41), ("TP_IO14", "TP14", 45)):
        s.wire((54, y), (43, y))
        s.label(net, (43.5, y))
        s.tp(ref, net, 43, y, 90)
    s.nc((54, 34), *[(66, y) for y in (36, 37, 38, 40, 41, 42, 43, 44, 45)])
    for net, ref, y in (("U0TXD", "TP15", 29), ("U0RXD", "TP16", 30)):
        s.wire((66, y), (73, y))
        s.label(net, (66.8, y))
        s.tp(ref, net, 73, y, 270)
    s.wire((66, 31), (72, 31))
    s.label("ESP_UART_TX", (66.8, 31))
    right = {"ESP_UART_RX": (32, "input"), "USB_DN": (33, "bidirectional"), "USB_DP": (34, "bidirectional"),
             "LED_STATUS": (35, "output"), "CAN_STB": (39, "output"), "LED_LINK": (46, "output"), "LED_ARMED": (47, "output")}
    for net, (y, shape) in right.items():
        s.wire((66, y), (68, y))
        s.port(net, (68, y), 0, shape)
    s.dx = 0

    s.frame(5, 48, 42, 77, "33 OHM SERIES RESISTORS, NEXT TO U1")
    for ref, a, b, y in (("R13", "ESP_SWDIO", "SWDIO_A", 55), ("R14", "ESP_SWCLK", "SWCLK_A", 61),
                         ("R15", "ESP_UART_TX", "UART_TX_R", 67)):
        s.wire((10, y), (17, y))
        s.label(a, (10.5, y))
        s.r(ref, "33", 18.5, y, 90)
        s.wire((20, y), (25, y))
        s.port(b, (25, y), 0, "bidirectional" if ref == "R13" else "output")
    s.text("IO3, IO45 and IO46 are strapping pins: left open.\n"
           "IO10 and IO14: test points only (TDI, nTRST in firmware).\n"
           "IO11 = SWDIO and IO12 = SWCLK are fixed by the firmware.", (46, 53.5))


# ---------------------------------------------------------------------------
def target_sheet(s):
    s.frame(5, 6, 63, 32, "HARDWARE ENABLE: CLOSED ONLY WITH 3V3 GOOD AND VTREF ABOVE 2.79 V")
    s.wire((13, 21), (20, 21))
    s.label("VTREF", (13, 21))
    s.port("PG_3V3_N", (16, 22), 180, "input")
    s.wire((16, 22), (20, 22))
    s.part("Power_Supervisor:TPS3808DBV", "U6", "TPS3808G30DBVR", 24, 22, fp="Package_TO_SOT_SMD:SOT-23-6",
           fields=mpn("Texas Instruments", "TPS3808G30DBVR", "C189211"),
           texts={"Reference": (0.6, -3.8, "left"), "Value": (0.6, -3.0, "left")})
    s.wire((20, 23), (18, 23), (18, 27), (16, 27))
    s.label("TPS_CT", (18, 26))
    s.r("R16", "100k", 14.5, 27, 90)
    s.wire((13, 27), (11, 27))
    s.power("+3V3", (11, 27))
    s.gnd((24, 25))
    s.wire((24, 19), (24, 10), (31, 10))
    s.power("+3V3", (24, 10))
    s.cap_to_gnd("C29", "100n", 31, 10)
    s.wire((28, 22), (49, 22))
    s.label("BUS_EN", (29, 22))
    s.power("+3V3", (36, 16))
    s.wire((36, 16), (36, 17))
    s.r("R17", "100k", 36, 18.5)
    s.wire((36, 20), (36, 22))
    s.wire((38, 22), (38, 23))
    s.part("Jumper:Jumper_2_Open", "JP2", "FORCE_OFF", 38, 25, 270,
           fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
           fields=mpn("XFCN", "PZ254V-11-02P", "C492401"),
           texts={"Reference": (-1.0, -0.4, "right"), "Value": (-1.0, 0.4, "right")})
    s.gnd((38, 27))
    s.wire((44, 22), (44, 24))
    s.r("R19", "10k", 44, 25.5)
    s.wire((44, 27), (44, 29), (45, 29))
    s.port("BUS_EN_STAT", (45, 29), 0, "output")
    s.part("Transistor_FET:BSS138", "Q3", "BSS138", 51, 22, fp="Package_TO_SOT_SMD:SOT-23",
           fields=mpn("R+O", "BSS138", "C7420339", "https://www.lcsc.com/datasheet/C7420339.pdf"),
           texts={"Reference": (2.3, -0.4, "left"), "Value": (2.3, 0.4, "left")})
    s.gnd((52, 24))
    s.power("+3V3", (52, 12))
    s.wire((52, 12), (52, 13))
    s.r("R18", "10k", 52, 14.5)
    s.wire((52, 16), (52, 20))
    s.wire((52, 18), (57, 18))
    s.label("OE_N", (53, 18))

    s.frame(65, 6, 95, 32, "TARGET VOLTAGE SENSE")
    s.wire((69, 14), (74, 14), (74, 15))
    s.label("VTREF", (70, 14))
    s.tp("TP4", "VTREF", 69, 14, show=False)
    s.r("R25", "100k", 74, 16.5)
    s.wire((74, 18), (74, 21))
    s.wire((74, 20), (83, 20))
    s.port("VTREF_ADC", (83, 20), 0, "output")
    s.r("R26", "100k", 74, 22.5)
    s.gnd((74, 24))
    s.wire((79, 20), (79, 21))
    s.c("C31", "100n", 79, 22.5)
    s.gnd((79, 24))
    s.text("VTREF only measures. It never feeds the target.", (66.5, 28.5))

    s.frame(97, 6, 157, 32, "NRST: OPEN DRAIN, NOT INVERTED")
    s.port("ESP_NRST", (107, 20), 180, "input")
    s.wire((107, 20), (118, 20))
    s.power("+3V3", (111, 15))
    s.wire((111, 15), (111, 16))
    s.r("R20", "10k", 111, 17.5)
    s.wire((111, 19), (111, 20))
    s.part("74xGxx:74LVC1G07", "U8", "SN74LVC1G07DCKR", 124, 20, fp="Package_TO_SOT_SMD:SOT-353_SC-70-5",
           fields=mpn("TECH PUBLIC", "SN74LVC1G07DCKR", "C19829628",
                      "https://datasheet.lcsc.com/datasheet/pdf/6c39ccd5d46e4d1652f05f4c084d954e.pdf?productCode=C19829628"),
           texts={"Reference": (0.8, -2.8, "left"), "Value": (0.8, -2.0, "left")})
    s.wire((122, 16), (122, 12), (134, 12))
    s.power("+3V3", (122, 12))
    s.cap_to_gnd("C30", "100n", 134, 12)
    s.gnd((122, 24))
    s.nc((123, 24))
    s.wire((129, 20), (138, 20))
    s.label("NRST_A", (131, 20))
    s.text("R20 keeps the robot out of reset while the ESP32 boots.", (98.5, 28.5))

    # --- bus switch ---
    s.frame(5, 34, 95, 63, "BUS SWITCH")
    s.part(f"{LIB}:SN74CBTLV3245A", "U5", "SN74CBTLV3245APWR", 48, 49,
           fp="Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm",
           fields=mpn("Texas Instruments", "SN74CBTLV3245APWR", "C7156"),
           texts={"Reference": (0.8, -7.3, "left"), "Value": (0.8, -6.5, "left")})
    s.wire((48, 42.5), (48, 38), (61, 38))
    s.power("+3V3", (48, 38))
    s.cap_to_gnd("C28", "100n", 61, 38)
    s.gnd((48, 57))
    s.nc((53, 55))
    for net, y, shape in (("SWDIO_A", 45, "bidirectional"), ("SWCLK_A", 46, "input"), ("ESP_SWO", 47, "output"),
                          ("ESP_UART_RX", 50, "output"), ("ESP_BOOT0", 51, "input")):
        s.wire((43, y), (36, y))
        s.port(net, (36, y), 180, shape)
    for net, y in (("NRST_A", 48), ("UART_TX_A", 49), ("OE_N", 55)):
        s.wire((43, y), (36, y))
        s.label(net, (37, y))
    s.wire((43, 52), (33, 52))
    s.gnd((33, 52))
    for net, y in (("T_SWDIO", 45), ("T_SWCLK", 46), ("T_SWO", 47), ("T_NRST", 48), ("T_VCP_RX", 49),
                   ("T_VCP_TX", 50), ("BOOT0_SW", 51)):
        s.wire((53, y), (59, y))
        s.label(net, (54, y))
    s.wire((53, 52), (62, 52))
    s.gnd((62, 52))
    s.text("Channel 8 is spare: both ends grounded.\nNo power: the switch isolates (Ioff).\n"
           "3V3 | VTREF | switch\noff | any | open\non  | < 2.75 V | open\non  | > 2.92 V | closed",
           (68, 40))

    # --- ESP side ---
    s.frame(5, 65, 63, 90, "DEFAULT LEVELS AND UART JUMPER")
    s.port("UART_TX_R", (16, 71), 180, "input")
    s.wire((16, 71), (18, 71))
    s.part("Jumper:Jumper_2_Open", "JP1", "UART_TX", 20, 71,
           fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
           fields=mpn("XFCN", "PZ254V-11-02P", "C492401"))
    s.wire((22, 71), (29, 71))
    s.label("UART_TX_A", (23, 71))
    s.text("JP1 open by default: the probe does not\ndrive a UART that the target already uses.", (34, 69.8))
    for ref, net, x in (("R23", "ESP_SWO", 11), ("R24", "ESP_UART_RX", 27)):
        s.power("+3V3", (x, 77))
        s.wire((x, 77), (x, 78))
        s.r(ref, "100k", x, 79.5)
        s.wire((x, 81), (x, 84), (x + 1, 84))
        s.port(net, (x + 1, 84), 0, "output")
    s.port("ESP_BOOT0", (46, 78), 0, "input")
    s.wire((46, 78), (45, 78), (45, 80))
    s.r("R21", "10k", 45, 81.5)
    s.gnd((45, 83))

    # --- target connectors ---
    s.frame(65, 65, 95, 111, "ESD ARRAYS, NEXT TO J1 AND J2")
    esd = mpn("Texas Instruments", "TPD4E05U06DQAR", "C138714")
    for ref, y, nets in (("D4", 75, ("T_SWDIO", "T_SWCLK", "T_SWO", "T_NRST")),
                         ("D5", 90, ("T_VCP_RX", "T_VCP_TX", "VTREF", "T_BOOT0"))):
        s.part("Power_Protection:TPD4E05U06DQA", ref, "TPD4E05U06DQAR", 80, y,
               fp="Package_SON:USON-10_2.5x1.0mm_P0.5mm", fields=esd,
               texts={"Reference": (-3, -5.0, "left"), "Value": (-3, -4.2, "left")})
        for net, ny in zip(nets[:2], (y - 1, y + 1)):
            s.wire((75, ny), (68, ny))
            s.label(net, (68.5, ny))
        for net, ny in zip(nets[2:], (y - 1, y + 1)):
            s.wire((85, ny), (92, ny))
            s.label(net, (86.5, ny))
        s.nc((75, y - 3), (75, y + 3), (85, y - 3), (85, y + 3))
        s.gnd((80, y + 5))
    s.text("CANH and CANL: D6 on the CAN sheet.\nJ1.10 (PLUG_DET) is a ground pin.", (66.5, 103))

    s.frame(97, 34, 157, 63, "J1: SERVICE PORT (HARNESS TO PT06E-14-19P)")
    s.part(f"{LIB}:ServicePort_J1", "J1", "43045-1600", 125, 47,
           fp=f"{LIB}:{gen_library.J1_FP}",
           fields=mpn("Molex", "43045-1600", "C277731"))
    s.wire((118, 40), (112, 40))
    s.port("VIN", (112, 40), 180, "output")
    s.port("CANH", (112, 42), 180)
    s.wire((112, 42), (118, 42))
    s.wire((118, 43), (112, 43))
    s.port("CANL", (112, 43), 180)
    for net, y in (("T_VCP_RX", 44), ("T_VCP_TX", 45), ("T_SWDIO", 46), ("T_SWCLK", 47), ("T_SWO", 48),
                   ("T_NRST", 49), ("VTREF", 50)):
        s.wire((118, y), (113, y))
        s.label(net, (113.4, y))
    s.wire((118, 51), (116, 51), (116, 57))
    for y in range(52, 57):
        s.wire((118, y), (116, y))
    s.gnd((116, 57))
    s.text("USE J1 OR J2, NOT BOTH\n3.3 V TARGET ONLY\nDISABLE MOTOR POWER\nBEFORE DEBUG", (134, 41), 1.8, True)
    s.text("Contact names P1, P2, 1 to 14: see\ndocs/j1-harness.md. All neighbours of\nVIN (pin 1) are ground pins.", (134, 50))
    # Shell of the PT plug: 1 kV capacitor for ESD, 1 Mohm bleeds the static charge.
    s.part("Connector_Generic:Conn_01x01", "J5", "SHELL", 134, 56, 180,
           fp="Connector_Wire:SolderWire-0.5sqmm_1x01_D0.9mm_OD2.1mm", in_bom=False)
    s.wire((136, 56), (150, 56))
    s.label("SHELL", (137, 56))
    for x in (143, 150):
        s.wire((x, 56), (x, 56.5))
        s.gnd((x, 59.5))
    s.r("R44", "1M", 143, 58, fp="Resistor_SMD:R_1206_3216Metric")
    s.c("C41", "4.7n", 150, 58, fp=C1206, rating="1 kV", fields=mpn("Yageo", "CC1206KKX7RCBB472", "C107198"))
    s.text("J5: wire from the metal shell of the PT plug", (131, 62))

    s.frame(97, 65, 157, 89, "J2: STDC14, BENCH USE ONLY (POWER FROM USB-C)")
    s.part("Connector:Conn_ST_STDC14", "J2", "FTSH-107-01-L-DV-K", 122, 78,
           fp="service_probe:PinHeader_2x07_P1.27mm_Samtec_FTSH-107",
           fields=mpn("Samtec", "FTSH-107-01-L-DV-K", "C5307809",
                      "https://suddendocs.samtec.com/catalog_english/ftsh_smt.pdf"),
           texts={"Reference": (-4, -6.9, "left"), "Value": (0.8, -6.9, "left")})
    s.wire((122, 71), (122, 70), (109, 70))
    s.label("VTREF", (113, 70))
    s.power("PWR_FLAG", (109, 70))
    for net, y in (("T_NRST", 73), ("T_SWCLK", 75), ("T_SWDIO", 76), ("T_SWO", 77), ("T_VCP_RX", 82),
                   ("T_VCP_TX", 83)):
        s.wire((127, y), (134, y))
        s.label(net, (128, y))
    s.nc((127, 78), (127, 80))
    s.gnd((122, 85))
    s.wire((121, 85), (121, 86), (112, 86))
    s.label("GNDDETECT", (114, 86))
    s.tp("TP12", "GNDDETECT", 112, 86, 90)
    s.text("Pins 1, 2, 9 and 10: open.\nPin 11: test point only.\nPin 3 only measures VTREF.", (138, 73))

    s.frame(5, 92, 63, 111, "TARGET TEST POINTS AND BOOT0 HEADER")
    for ref, net, y in (("TP6", "T_SWDIO", 97), ("TP7", "T_SWCLK", 99.5), ("TP8", "T_SWO", 102),
                        ("TP9", "T_NRST", 104.5)):
        s.wire((9, y), (15, y))
        s.label(net, (9.5, y))
        s.tp(ref, net, 15, y, 270)
    s.wire((26, 100), (32, 100))
    s.label("BOOT0_SW", (26.5, 100))
    s.r("R22", "1k", 33.5, 100, 90)
    s.wire((35, 100), (46, 100))
    s.label("T_BOOT0", (38, 100))
    s.part("Connector_Generic:Conn_01x02", "J3", "BOOT0", 48, 100,
           fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
           fields=mpn("XFCN", "PZ254V-11-02P", "C492401"))
    s.wire((46, 101), (44, 101), (44, 102))
    s.gnd((44, 102))


# ---------------------------------------------------------------------------
def can_sheet(s):
    s.frame(5, 6, 47, 52, "CAN FD CONTROLLER")
    for net, y, shape in (("CAN_MOSI", 31, "input"), ("CAN_MISO", 32, "output"), ("CAN_CS", 33, "input"),
                          ("CAN_SCK", 34, "input")):
        s.port(net, (17, y), 180, shape)
        s.wire((17, y), (24, y))
    s.part(f"{LIB}:MCP2518FD-SL", "U9", "MCP2518FDT-E/SL", 30, 34, fp="Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
           fields=mpn("Microchip", "MCP2518FDT-E/SL", "C626758"),
           texts={"Reference": (0.8, -5.6, "left"), "Value": (0.8, -4.8, "left")})
    s.power("+3V3", (20, 23))
    s.wire((20, 23), (20, 24))
    s.r("R28", "10k", 20, 25.5)
    s.wire((20, 27), (20, 33))
    s.wire((30, 29), (30, 20), (40, 20))
    s.power("+3V3", (30, 20))
    s.cap_to_gnd("C32", "100n", 35, 20)
    s.cap_to_gnd("C33", "1u", 40, 20, fp=C0603, rating="50 V")
    s.gnd((30, 39))
    s.wire((24, 36), (13, 36), (13, 37))
    s.label("OSC2", (14, 36))
    s.r("R27", "0", 13, 38.5)
    s.wire((13, 40), (13, 46))
    s.label("OSC2_X", (13, 42))
    s.wire((13, 45), (16, 45))
    s.wire((24, 37), (22, 37), (22, 46))
    s.label("OSC1", (22, 41))
    s.wire((19, 45), (22, 45))
    s.part("Device:Crystal_GND24", "Y1", "40MHz", 17.5, 45, 0, "y", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
           fields=mpn("YXC", "X322540MMB4SI", "C5210647", "https://www.lcsc.com/datasheet/C5210647.pdf"),
           texts={"Reference": (0, -2.9, None), "Value": (0, -2.1, None)})
    s.gnd((17.5, 47))
    for ref, x in (("C35", 13), ("C34", 22)):
        s.c(ref, "15p", x, 47.5, rating="50 V")
        s.gnd((x, 49))
    s.nc((36, 33))
    s.wire((36, 31), (54, 31))
    s.label("CAN_RXD", (41, 31))
    s.wire((36, 32), (54, 32))
    s.label("CAN_TXD", (41, 32))
    s.wire((36, 35), (38, 35))
    s.port("CAN_INT", (38, 35), 0, "output")
    s.nc((36, 36))
    s.wire((47, 36), (54, 36))
    s.port("CAN_STB", (47, 36), 180, "input")
    s.wire((36, 37), (37, 37), (37, 42), (39, 42))
    s.label("CAN_INT1", (37, 40.5))
    s.r("R30", "10k", 40.5, 42, 90)
    s.wire((42, 42), (44, 42))
    s.power("+3V3", (44, 42))

    s.frame(48, 6, 111, 52, "3.3 V CAN FD TRANSCEIVER, TERMINATION, ESD")
    s.power("+3V3", (50, 23))
    s.wire((50, 23), (50, 24))
    s.r("R29", "10k", 50, 25.5)
    s.wire((50, 27), (50, 36))
    s.part(f"{LIB}:TCAN3413", "U10", "TCAN3413DR", 59, 34, fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
           fields=mpn("Texas Instruments", "TCAN3413DR", "C22433320"),
           texts={"Reference": (1.6, -5.2, "left"), "Value": (1.6, -4.5, "left")})
    s.gnd((59, 39))
    s.wire((58, 29), (58, 18), (77, 18))
    s.wire((60, 29), (60, 18))
    s.power("+3V3", (58, 18))
    s.cap_to_gnd("C36", "100n", 67, 18)
    s.cap_to_gnd("C37", "100n", 72, 18)
    s.cap_to_gnd("C38", "10u", 77, 18, fp=C0805, rating="25 V",
                 fields=mpn("Samsung", "CL21A106KAYNNNE", "C15850"))
    s.wire((64, 33), (72.5, 33))
    s.label("CANH_X", (65, 33))
    s.wire((64, 35), (72.5, 35))
    s.label("CANL_X", (65, 35))
    s.part(f"{LIB}:CMC_ACT45B", "L3", "ACT45B-510-2P", 75, 34, fp=f"{LIB}:CMC_TDK_ACT45B", dnp=True,
           fields=mpn("TDK", "ACT45B-510-2P-TL003", "C76584"),
           texts={"Reference": (4, 0.2, "left"), "Value": None})
    s.wire((70, 33), (70, 29), (73.5, 29))
    s.r("R31", "0", 75, 29, 90, fp=R0603)
    s.wire((76.5, 29), (80, 29), (80, 33))
    s.wire((70, 35), (70, 39), (73.5, 39))
    s.r("R32", "0", 75, 39, 90, fp=R0603)
    s.wire((76.5, 39), (80, 39), (80, 35))
    s.wire((77.5, 33), (104, 33))
    s.port("CANH", (104, 33))
    s.wire((77.5, 35), (104, 35))
    s.port("CANL", (104, 35))
    s.tp("TP10", "CANH", 90, 33)
    s.tp("TP11", "CANL", 91, 35, 180)
    jumper = "Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm"
    s.wire((84, 33), (84, 38))
    s.wire((94, 35), (94, 38))
    for jp, r, x, net in (("JP3", "R33", 84, "TERM_H"), ("JP4", "R34", 94, "TERM_L")):
        s.part("Jumper:SolderJumper_2_Bridged", jp, "TERM", x, 40, 270, fp=jumper, in_bom=False,
               texts={"Reference": (1.0, -0.4, "left"), "Value": (1.0, 0.4, "left")})
        s.wire((x, 42), (x, 43))
        s.label(net, (x, 42.8))
        s.r(r, "60.4", x, 44.5, fp="Resistor_SMD:R_1206_3216Metric")
    s.wire((84, 46), (94, 46))
    s.label("TERM_MID", (87, 46))
    s.wire((89, 46), (89, 47))
    s.c("C39", "4.7n", 89, 48.5, rating="50 V")
    s.gnd((89, 50))
    s.wire((101, 33), (101, 40.5))
    s.wire((103, 35), (103, 40.5))
    s.part(f"{LIB}:ESD2CANFD24", "D6", "ESD2CANFD24DBZR", 102, 43, fp="Package_TO_SOT_SMD:SOT-23",
           fields=mpn("Texas Instruments", "ESD2CANFD24DBZR", "C20345391"),
           texts={"Reference": (2.3, -0.4, "left"), "Value": (-3.5, 5.8, "left")})
    s.gnd((102, 45.5))
    s.text("STB is high (standby, no transmission) unless IO38 drives it low: R29. A software restart does not reset IO38.\n"
           "JP3 and JP4: 120 ohm termination, closed by default. Open both to remove it.\n"
           "L3 not fitted. To use it, remove R31 and R32.\n"
           "Do not connect this bus to the motor CAN bus.", (6, 55))
    s.text("SPI clock: 17 MHz maximum (errata DS80000789F), use 16 MHz.\n"
           "R27: 0 ohm, place to reduce crystal drive after measurement.", (6, 63))


# ---------------------------------------------------------------------------
def usb_sheet(s):
    s.frame(5, 6, 66, 44, "USB-C: BENCH POWER AND ESP32 RECOVERY")
    s.part("Connector:USB_C_Receptacle_USB2.0_16P", "J4", "TYPE-C-31-M-12", 17, 25,
           fp=f"{LIB}:{gen_library.J4_FP}",
           fields=mpn("Korean Hroparts Elec", "TYPE-C-31-M-12", "C165948",
                      "https://www.lcsc.com/datasheet/C165948.pdf"))
    s.wire((23, 19), (28, 19))
    s.power("VBUS", (28, 19))
    for net, y in (("USB_CC1", 21), ("USB_CC2", 22)):
        s.wire((23, y), (28, y))
        s.label(net, (24, y))
    s.nc((23, 30), (23, 31))
    s.wire((17, 34), (17, 35))
    s.wire((14, 34), (14, 35), (17, 35))
    s.gnd((17, 35))
    s.wire((23, 24), (36, 24), (36, 26), (42, 26))
    s.wire((23, 25), (24, 25), (24, 24))
    s.label("USB_DN_C", (26, 24))
    s.wire((23, 26), (33, 26), (33, 25), (42, 25))
    s.wire((23, 27), (24, 27), (24, 26))
    s.label("USB_DP_C", (26, 26))
    s.part("Power_Protection:USBLC6-2SC6", "D3", "USBLC6-2SC6", 44, 25, fp="Package_TO_SOT_SMD:SOT-23-6",
           fields=mpn("UMW", "USBLC6-2SC6", "C2687116",
                      "https://datasheet.lcsc.com/datasheet/pdf/cb339b3dae40ca0f3986b4e9f6690755.pdf?productCode=C2687116"),
           texts={"Reference": (1.0, -2.8, "left"), "Value": (1.0, -2.0, "left")})
    s.wire((44, 23), (44, 21))
    s.power("VBUS", (44, 21))
    s.gnd((44, 28))
    s.wire((46, 25), (52, 25), (52, 23), (53.5, 23))
    s.label("USB_DP_C", (47.5, 25))
    s.r("R37", "22", 55, 23, 90)
    s.wire((56.5, 23), (58, 23))
    s.port("USB_DP", (58, 23))
    s.wire((46, 26), (52, 26), (52, 28), (53.5, 28))
    s.label("USB_DN_C", (47.5, 26))
    s.r("R38", "22", 55, 28, 90)
    s.wire((56.5, 28), (58, 28))
    s.port("USB_DN", (58, 28))
    for ref, net, x in (("R35", "USB_CC1", 34), ("R36", "USB_CC2", 46)):
        s.wire((x - 5, 34), (x, 34), (x, 35))
        s.label(net, (x - 4.7, 34))
        s.r(ref, "5.1k", x, 36.5)
        s.gnd((x, 38))
    s.text("USB joins robot ground and laptop ground: with J1 plugged in, use Wi-Fi.", (6.5, 41.5))

    s.frame(68, 6, 111, 44, "BUTTONS")
    for ref, net, y, pull, what in (("SW1", "BOOT_BTN", 14, "R39", "BOOT"), ("SW2", "PG_3V3_N", 24, None, "RESET"),
                                    ("SW3", "ARM_BTN", 36, "R40", "ARM")):
        s.part("Switch:SW_Push", ref, "TS-1187A-B-A-B", 78, y, fp="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A",
               fields=mpn("XKB Connection", "TS-1187A-B-A-B", "C318884",
                          "https://www.lcsc.com/datasheet/C318884.pdf"),
               texts={"Reference": (-1.5, -1.7, None), "Value": None})
        s.text(what, (78, y - 2.1), 1.27, True)
        s.wire((76, y), (74, y), (74, y + 1))
        s.gnd((74, y + 1))
        s.wire((80, y), (95, y))
        s.port(net, (95, y), 0, "output")
        if pull:
            s.power("+3V3", (86, y - 5))
            s.wire((86, y - 5), (86, y - 4.5))
            s.r(pull, "10k", 86, y - 3)
            s.wire((86, y - 1.5), (86, y))
    s.wire((90, 36), (90, 37))
    s.c("C40", "100n", 90, 38.5)
    s.gnd((90, 40))

    s.frame(5, 46, 66, 66, "STATUS LEDS")
    for ref, net, y, r, colour, part in (
            ("D7", "LED_STATUS", 51.5, "R41", "GREEN", mpn("Hubei KENTO", "KT-0603G", "C12624")),
            ("D8", "LED_LINK", 56.5, "R42", "YELLOW", mpn("Hubei KENTO", "KT-0603Y", "C2287")),
            ("D9", "LED_ARMED", 61.5, "R43", "RED", mpn("Hubei KENTO", "KT-0603R", "C2286"))):
        s.port(net, (15, y), 180, "input")
        s.wire((15, y), (18, y))
        s.r(r, "1k", 19.5, y, 90)
        s.wire((21, y), (30.5, y))
        s.label(net + "_A", (22.5, y))
        s.part("Device:LED", ref, colour, 32, y, 180, fp="LED_SMD:LED_0603_1608Metric", fields=part)
        s.wire((33.5, y), (37, y))
        s.gnd((37, y))

    s.frame(68, 46, 111, 58, "MOUNTING HOLES M2.5")
    for i in range(4):
        s.part("Mechanical:MountingHole", f"H{i + 1}", "M2.5", 73 + 9 * i, 52.5, in_bom=False,
               fp="MountingHole:MountingHole_2.7mm_M2.5",
               texts={"Reference": (1.1, 0, "left"), "Value": None})
    s.text("Free area for the Wi-Fi label: SSID, password, QR code.", (6, 69))


# ---------------------------------------------------------------------------
SHEETS = [("Power", "power.kicad_sch", "A3", power_sheet, "VIN 9-48 V, 5 V, USB, 3.3 V"),
          ("ESP32", "esp32.kicad_sch", "A4", esp32_sheet, "Module, reset, series resistors"),
          ("Target interface", "target.kicad_sch", "A3", target_sheet, "J1, J2, bus switch, NRST, ESD"),
          ("CAN", "can.kicad_sch", "A4", can_sheet, "MCP2518FD, TCAN3413, termination"),
          ("USB and UI", "usb_ui.kicad_sch", "A4", usb_sheet, "USB-C, buttons, LEDs")]


def root_items(root_uuid):
    items = []
    for i, (name, file, _, _, what) in enumerate(SHEETS):
        x, y = 14 + (i % 3) * 32, 20 + (i // 3) * 16
        size = ["size", num(24 * G), num(8 * G)]

        def field(key, text, dy, hide=False):
            node = ["property", Str(key), Str(text), ["at", num(x * G), num((y + dy) * G), "0"]]
            if hide:
                node.append(["hide", "yes"])
            return node + [["effects", ["font", ["size", "1.8", "1.8"]], ["justify", "left", "bottom"]]]

        items.append(["sheet", ["at", num(x * G), num(y * G)], size, ["exclude_from_sim", "no"],
                      ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"],
                      ["stroke", ["width", "0.2"], ["type", "solid"]], ["fill", ["color", "0", "0", "0", "0.0"]],
                      ["uuid", uid("sheet", name)], field("Sheetname", name, -0.3), field("Sheetfile", file, 9.2),
                      ["instances", ["project", Str(PROJECT),
                                     ["path", Str(f"/{root_uuid}"), ["page", Str(str(i + 2))]]]]])
        items.append(["text", Str(what), ["exclude_from_sim", "no"],
                      ["at", num((x + 1) * G), num((y + 1) * G), "0"],
                      ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", "left", "top"]],
                      ["uuid", uid("root text", name)]])
    items.append(["sheet_instances", ["path", Str("/"), ["page", Str("1")]]])
    return items


def project_file():
    """Default KiCad settings. No ERC or DRC severity is changed."""
    return {"meta": {"filename": f"{PROJECT}.kicad_pro", "version": 3},
            "sheets": [], "text_variables": {}, "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []}}


def main():
    locks = list(ROOT.glob("~*.lck"))
    if locks:
        sys.exit(f"KiCad has this project open ({locks[0].name}); close it first")
    gen_library.build()
    library = Library((LIB, ROOT / "lib" / f"{LIB}.kicad_sym"))
    root_uuid = uid("Overview", "file")
    root = Board(PROJECT, "Overview", "A4", library, f"/{root_uuid}", 1)
    root.text("ROBOT SERVICE PROBE - BOARD A", (14, 9), 3, True)
    root.text("Nets that cross sheets are global labels. Part choice: docs/parts.md. Pin tables: docs/pin-crosscheck.md.",
              (14, 13))
    root.text("USE J1 OR J2, NOT BOTH\n3.3 V TARGET ONLY\nDISABLE MOTOR POWER BEFORE DEBUG", (14, 56), 2, True)
    root.text("This tool is not a safety function and does not replace the E-stop.", (14, 64))
    (ROOT / f"{PROJECT}.kicad_sch").write_text(dump(root.tree(REV, DATE, root_items(root_uuid))) + "\n",
                                               encoding="utf-8", newline="\n")
    for i, (name, file, paper, draw, _) in enumerate(SHEETS):
        sheet = Board(PROJECT, name, paper, library, f"/{root_uuid}/{uid('sheet', name)}", i + 2)
        draw(sheet)
        (ROOT / file).write_text(dump(sheet.tree(REV, DATE)) + "\n", encoding="utf-8", newline="\n")
    pro = ROOT / f"{PROJECT}.kicad_pro"
    if not pro.exists():
        pro.write_text(json.dumps(project_file(), indent=2) + "\n", encoding="utf-8", newline="\n")
    for table, kind, suffix in (("sym", "sym_lib_table", ".kicad_sym"), ("fp", "fp_lib_table", ".pretty")):
        (ROOT / f"{table}-lib-table").write_text(
            f'({kind}\n  (version 7)\n  (lib (name "{LIB}")(type "KiCad")'
            f'(uri "${{KIPRJMOD}}/lib/{LIB}{suffix}")(options "")(descr "Parts not in the KiCad libraries"))\n)\n',
            encoding="utf-8", newline="\n")
    print("schematic written")


if __name__ == "__main__":
    main()
