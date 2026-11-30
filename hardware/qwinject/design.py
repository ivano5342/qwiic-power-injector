"""Schematic source for the Qwiic power-injector test board.

    python scripts/gen_schematic.py hardware/qwinject/design.py

A reuse test of the kicad-jlc-toolchain scripts: USB-C 5 V in, PTC fuse,
3.3 V buck, a current-limited load switch with a power-cycle button, a status LED and
two Qwiic ports wired through (I2C passes straight between them).
Format: see scripts/gen_schematic.py.
"""
NAME = "qwinject"
TITLE = "Qwiic power injector (script reuse test)"
REV = "0"

RAILS = {"GND": ("GND", "down"), "+3V3": ("+3V3", "up"), "+5V": ("+5V", "up"),
         "VBUS": ("VBUS", "up")}

R0402 = {"5.1k": "0402WGF5101TCE", "1k": "0402WGF1001TCE", "100k": "0402WGF1003TCE",
         "22k": "0402WGF2202TCE", "12k": "0402WGF1202TCE", "4.7k": "0402WGF4701TCE"}
CAP = {"15p": "0402CG150J500NT", "100n": "CL05B104KO5NNNC",
       "10u": "CL10A106KP8NNNC", "22u": "CL21A226MAQNNNE"}


def R(ref, v, a, b, xy):
    return (ref, R0402[v], xy, v, {"1": a, "2": b})


def C(ref, v, a, b, xy):
    return (ref, CAP[v], xy, v, {"1": a, "2": b})


def qwiic(ref, xy):
    """JST SM04B-SRSS-TB, Qwiic pinout: 1 GND, 2 3V3, 3 SDA, 4 SCL; 5/6 shell tabs."""
    return (ref, "SM04B-SRSS-TB", xy, "SM04B-SRSS-TB",
            {"1": "GND", "2": "QW_3V3", "3": "SDA", "4": "SCL", "5": "GND", "6": "GND"})


PARTS = [
    # USB-C, power only: D+/D-/SBU left unconnected.
    ("J1", "TYPE-C-31-M-12", (30.48, 60.96), "TYPE-C-31-M-12",
     {"A1B12": "GND", "B1A12": "GND", "A4B9": "VBUS", "B4A9": "VBUS", "A5": "CC1", "B5": "CC2",
      "A6": None, "B6": None, "A7": None, "B7": None, "A8": None, "B8": None,
      "1": "GND", "2": "GND", "3": "GND", "4": "GND"}),
    R("R1", "5.1k", "CC1", "GND", (30.48, 106.68)),
    R("R2", "5.1k", "CC2", "GND", (30.48, 116.84)),
    ("F1", "SMD1206P150TF_16", (66.04, 40.64), "PTC 1.5A", {"1": "VBUS", "2": "+5V"}),
    C("C1", "10u", "+5V", "GND", (66.04, 106.68)),
    C("C2", "100n", "+5V", "GND", (66.04, 116.84)),
    # 3V3 buck
    ("U1", "TLV62569DBVR", (101.6, 50.8), "TLV62569DBVR",
     {"4": "+5V", "1": "+5V", "2": "GND", "3": "SW", "5": "FB"}),
    ("L1", "SWPA4030S2R2MT", (101.6, 81.28), "2.2uH", {"1": "SW", "2": "+3V3"}),
    R("R3", "100k", "+3V3", "FB", (127.0, 81.28)),
    C("C3", "15p", "+3V3", "FB", (127.0, 91.44)),
    R("R4", "22k", "FB", "GND", (127.0, 101.6)),
    C("C4", "22u", "+3V3", "GND", (101.6, 101.6)),
    C("C5", "100n", "+3V3", "GND", (101.6, 111.76)),
    # status LED
    ("D1", "KT-0603R", (152.4, 40.64), "RED", {"1": "+3V3", "2": "LED_K"}),
    R("R5", "1k", "LED_K", "GND", (152.4, 55.88)),
    # Qwiic port power switch; SW1 holds EN low (port off) while pressed.
    ("U2", "SY6280AAC", (185.42, 81.28), "SY6280AAC",
     {"5": "+3V3", "4": "EN", "1": "QW_3V3", "2": "GND", "3": "ISET"}),
    R("R6", "12k", "ISET", "GND", (185.42, 106.68)),
    R("R7", "100k", "+3V3", "EN", (152.4, 81.28)),
    ("SW1", "TS-1187A-B-A-B", (152.4, 106.68), "TS-1187A",
     {"1": "EN", "2": "EN", "3": "GND", "4": "GND"}),
    C("C6", "10u", "+3V3", "GND", (152.4, 127.0)),
    C("C7", "10u", "QW_3V3", "GND", (210.82, 106.68)),
    # Qwiic ports, I2C straight through
    qwiic("J2", (243.84, 50.8)),
    qwiic("J3", (243.84, 86.36)),
    R("R8", "4.7k", "QW_3V3", "SDA", (215.9, 50.8)),
    R("R9", "4.7k", "QW_3V3", "SCL", (215.9, 63.5)),
]

FLAGS = [("VBUS", (30.48, 152.4)), ("GND", (45.72, 152.4)), ("+5V", (60.96, 152.4)), ("+3V3", (76.2, 152.4))]

NOTES = [
    (81.28, 142.24,
     "Script reuse test only. Values follow a datasheet-cited design from another project;\n"
     "they are not re-derived here.\n"
     "J1 TYPE-C-31-M-12 power only; R1/R2 5.1k Rd sink termination.\n"
     "U1 TLV62569: EN tied to VIN; VOUT = 0.6 V x (1 + 100k/22k) = 3.33 V; L1 2.2 uH, C4 22 uF.\n"
     "U2 SY6280: Ilim = 6800 / 12k = 0.57 A typ. R7 100k holds EN high (port on); SW1 pulls it low.\n"
     "R8/R9 4.7k I2C pull-ups on the port rail (DNP in NOPULL when the host has its own)."),
]

VARIANTS = {
    "NOLED": {"description": "no status LED", "dnp": ["D1", "R5"]},
    "NOPULL": {"description": "no I2C pull-ups", "dnp": ["R8", "R9"]},
}
