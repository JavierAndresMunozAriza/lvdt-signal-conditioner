"""Hole-by-hole layout of the LVDT conditioner on two breadboards: data, checks and drawings.

Board model: standard 830-point breadboard, columns 1-63, rows a-e (lower strips) and f-j (upper
strips), two rails below (GND, +6 V) and two above (GND, -6 V).
Checks: every hole used once, no bare lead over a used hole, no crossing bare parts, spans that the
parts can reach, and connectivity equal to the simulated netlist (../simulation/conditioner/conditioner.cir).
Usage: python protoboard.py <output_dir>   (exit code 1 if a check fails)
"""
import math
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyBboxPatch, PathPatch, Rectangle, Wedge
from matplotlib.path import Path as MPath

HERE = Path(__file__).resolve().parent
ROW = {r: y for r, y in zip("abcdefghij", (0, 1, 2, 3, 4, 7, 8, 9, 10, 11))}
RAIL = {"GND-": -2.6, "+6": -3.6, "GND^": 13.6, "-6": 14.6}
RED, BLUE, BLACK, GREEN, ORANGE, PURPLE, TEAL = "#d62828", "#1d5fbf", "#222222", "#2a9d3a", "#e07b00", "#7b2cbf", "#0b8a8f"
RED2 = "#c2185b"

# Two boards. Columns 1-63 = protoboard 1; columns 101-163 = protoboard 2 (printed as 1-63).
# integrated circuits: name -> (first column, label)
ICS = {"U1": (20, "U1  TL084"), "U3": (41, "U3  4070B"), "U2": (120, "U2  TL084")}

# wires: (stage, id, from, to, colour, meaning).  holes are (column, row) or (column, rail)
W = [
    (1, "W1", (1, "GND-"), (1, "GND^"), BLACK, "une los dos rieles de tierra"),
    (1, "W2", (23, "a"), (23, "+6"), RED, "U1 pin 4 a +6 V"),
    (1, "W3", (23, "j"), (23, "-6"), BLUE, "U1 pin 11 a −6 V"),
    (1, "W4", (24, "a"), (24, "GND-"), BLACK, "U1 pin 5 a tierra"),
    (1, "W5", (25, "j"), (25, "GND^"), BLACK, "U1 pin 9 a tierra"),
    (1, "W6", (41, "h"), (39, "+6"), RED, "U3 pin 14 a +6 V"),
    (1, "W7", (47, "d"), (49, "-6"), BLUE, "U3 pin 7 a −6 V"),
    (1, "W8", (46, "b"), (47, "b"), BLUE, "U3 pin 6 a U3 pin 7 (−6 V)"),
    (1, "W9", (42, "j"), (42, "-6"), BLUE, "U3 pin 13 a −6 V"),
    (1, "W10", (42, "h"), (43, "h"), BLUE, "U3 pin 12 a U3 pin 13"),
    (1, "W11", (47, "j"), (47, "-6"), BLUE, "U3 pin 8 a −6 V"),
    (1, "W12", (46, "h"), (47, "h"), BLUE, "U3 pin 9 a U3 pin 8"),
    (1, "B1", (28, "+6"), (37, "+6"), RED, "une las dos mitades del riel"),
    (1, "B2", (28, "GND-"), (37, "GND-"), BLACK, "une las dos mitades del riel"),
    (1, "B3", (28, "GND^"), (37, "GND^"), BLACK, "une las dos mitades del riel"),
    (1, "B4", (28, "-6"), (37, "-6"), BLUE, "une las dos mitades del riel"),
    (1, "B5", (60, "GND-"), (60, "GND^"), BLACK, "segunda unión de los rieles de tierra"),
    (5, "B6", (128, "+6"), (137, "+6"), RED, "une las dos mitades del riel"),
    (5, "B7", (128, "GND-"), (137, "GND-"), BLACK, "une las dos mitades del riel"),
    (5, "B8", (128, "GND^"), (137, "GND^"), BLACK, "une las dos mitades del riel"),
    (5, "B9", (128, "-6"), (137, "-6"), BLUE, "une las dos mitades del riel"),
    (5, "B10", (160, "GND-"), (160, "GND^"), BLACK, "segunda unión de los rieles de tierra"),
    (2, "W13", (9, "a"), (9, "GND-"), BLACK, "C del sensor a tierra"),
    (2, "W14", (3, "a"), (17, "a"), GREEN, "A hacia R3"),
    (2, "W15", (6, "a"), (15, "a"), ORANGE, "B hacia R1"),
    (2, "W16", (3, "b"), (29, "a"), GREEN, "A hacia R5"),
    (2, "W17", (6, "b"), (31, "a"), ORANGE, "B hacia R6"),
    (2, "W18", (20, "a"), (13, "a"), PURPLE, "vd: U1 pin 1 a la columna 13"),
    (2, "W19", (26, "a"), (33, "a"), TEAL, "vs: U1 pin 7 a la columna 33"),
    (2, "W20", (13, "b"), (37, "a"), PURPLE, "vd a la columna 37 (salida a la proto 2)"),
    (3, "W21", (37, "d"), (30, "f"), PURPLE, "vd hacia R10"),
    (3, "W22", (33, "c"), (21, "j"), TEAL, "vs a U1 pin 13"),
    (3, "W23", (16, "j"), (16, "GND^"), BLACK, "R12 a tierra"),
    (3, "W24", (26, "j"), (32, "j"), GREEN, "c1: U1 pin 8 a la columna 32"),
    (3, "W25", (20, "j"), (14, "j"), ORANGE, "c2: U1 pin 14 a la columna 14"),
    (4, "W26", (32, "i"), (41, "a"), GREEN, "c1 a U3 pin 1"),
    (4, "W27", (20, "i"), (42, "a"), ORANGE, "c2 a U3 pin 2"),
    (4, "W28", (43, "a"), (50, "a"), PURPLE, "XO: U3 pin 3 a la columna 50"),
    (4, "W29", (45, "a"), (55, "a"), TEAL, "XF: U3 pin 5 a la columna 55"),
    (4, "W30", (58, "a"), (58, "GND-"), BLACK, "CX1 a tierra"),
    (4, "W31", (44, "a"), (61, "a"), RED2, "SIGNO: U3 pin 4 a la columna 61"),
    (5, "W32", (101, "GND-"), (101, "GND^"), BLACK, "une los dos rieles de tierra"),
    (5, "W33", (123, "a"), (123, "+6"), RED, "U2 pin 4 a +6 V"),
    (5, "W34", (123, "j"), (123, "-6"), BLUE, "U2 pin 11 a −6 V"),
    (5, "W35", (122, "a"), (122, "GND-"), BLACK, "U2 pin 3 a tierra"),
    (5, "W36", (124, "a"), (124, "GND-"), BLACK, "U2 pin 5 a tierra"),
    (5, "W37", (122, "j"), (122, "GND^"), BLACK, "U2 pin 12 a tierra"),
    (5, "W38", (120, "h"), (121, "h"), TEAL, "U2 pin 14 a U2 pin 13 (sin usar)"),
    (5, "W39", (109, "a"), (109, "GND-"), BLACK, "poste de tierra"),
    (6, "W40", (103, "a"), (115, "a"), PURPLE, "vd hacia R15"),
    (6, "W41", (103, "b"), (129, "a"), PURPLE, "vd hacia R17"),
    (6, "W42", (120, "a"), (117, "a"), RED2, "o5: U2 pin 1 a la columna 17"),
    (6, "W43", (113, "a"), (132, "a"), GREEN, "VA hacia R18"),
    (6, "W44", (125, "a"), (138, "a"), ORANGE, "U2 pin 6 a la columna 38 (RF y CF)"),
    (6, "W45", (126, "a"), (141, "a"), TEAL, "vr: U2 pin 7 a la columna 41"),
    (6, "W46", (141, "d"), (146, "b"), TEAL, "vr a RV1"),
    (6, "W47", (145, "c"), (146, "c"), TEAL, "une las patas 2 y 1 de RV1"),
    (7, "W48", (126, "d"), (131, "f"), TEAL, "vr hacia R19 y R20"),
    (7, "W49", (126, "j"), (133, "j"), RED2, "Vo: U2 pin 8 a la columna 33"),
    (7, "W50", (124, "j"), (140, "j"), GREEN, "drenador de M1 a U2 pin 10"),
    (7, "W51", (136, "j"), (136, "GND^"), BLACK, "fuente de M1 a tierra"),
    (5, "X1", (62, "+6"), (102, "+6"), RED, "+6 V de la proto 1 a la proto 2"),
    (5, "X2", (62, "GND-"), (102, "GND-"), BLACK, "TIERRA de la proto 1 a la proto 2"),
    (5, "X3", (62, "-6"), (102, "-6"), BLUE, "−6 V de la proto 1 a la proto 2"),
    (8, "X4", (37, "c"), (103, "c"), PURPLE, "vd de la proto 1 a la proto 2"),
    (8, "X5", (61, "c"), (145, "j"), RED2, "SIGNO de la proto 1 a la proto 2"),
]
# two-terminal parts: (stage, ref, value, from, to, kind)
C2T = [
    (1, "CE1", "10 µF", (59, "+6"), (59, "GND-"), "elco"),       # + lead first
    (1, "CE2", "10 µF", (59, "GND^"), (59, "-6"), "elco"),
    (1, "C1", "100 nF", (23, "d"), (24, "d"), "cer"),
    (1, "C2", "100 nF", (23, "i"), (25, "i"), "cer"),
    (1, "C5", "100 nF", (41, "j"), (41, "GND^"), "cer"),
    (1, "C6", "100 nF", (47, "a"), (47, "GND-"), "cer"),
    (2, "R1", "10k", (15, "c"), (21, "c"), "res"),
    (2, "R2", "39k", (13, "d"), (21, "d"), "res"),
    (2, "R3", "10k", (17, "b"), (22, "b"), "res"),
    (2, "R4", "39k", (22, "a"), (19, "GND-"), "res"),
    (2, "R5", "10k", (25, "c"), (29, "c"), "res"),
    (2, "R6", "10k", (25, "b"), (31, "b"), "res"),
    (2, "R7", "10k", (25, "d"), (33, "d"), "res"),
    (3, "R10", "10k", (24, "h"), (30, "h"), "res"),
    (3, "R11", "10M", (24, "g"), (32, "g"), "res"),
    (3, "R12", "10k", (16, "h"), (22, "h"), "res"),
    (3, "R13", "10M", (14, "g"), (22, "g"), "res"),
    (4, "RX1", "10k", (50, "d"), (55, "d"), "res"),
    (4, "CX1", "100 nF", (55, "b"), (58, "b"), "poly"),
    (5, "CE3", "10 µF", (159, "+6"), (159, "GND-"), "elco"),
    (5, "CE4", "10 µF", (159, "GND^"), (159, "-6"), "elco"),
    (5, "C3", "100 nF", (123, "d"), (124, "d"), "cer"),
    (5, "C4", "100 nF", (122, "g"), (123, "g"), "cer"),
    (6, "R15", "10k", (115, "c"), (121, "c"), "res"),
    (6, "D5", "1N4148", (117, "d"), (121, "d"), "dio"),            # anode first
    (6, "R16", "10k", (113, "b"), (121, "b"), "res"),
    (6, "D4", "1N4148", (113, "e"), (117, "e"), "dio"),
    (6, "R17", "20k", (125, "c"), (129, "c"), "res"),
    (6, "R18", "10k", (125, "b"), (132, "b"), "res"),
    (6, "RF", "47k", (138, "c"), (144, "c"), "res"),
    (6, "CF", "100 nF", (138, "b"), (141, "b"), "poly"),
    (7, "R20", "10k", (125, "g"), (131, "g"), "res"),
    (7, "R21", "10k", (125, "h"), (133, "h"), "res"),
    (7, "R19", "10k", (124, "i"), (131, "i"), "res"),
    (7, "RG", "1k", (138, "f"), (145, "f"), "res"),
]
RV1 = (6, "RV1", [(144, "e"), (145, "e"), (146, "e")])                # legs 3, 2, 1
M1 = (7, "M1", [(136, "h"), (138, "h"), (140, "h")])                  # S, G, D (flat side to row a)
# measuring posts (short bare stiff wires): (stage, label, hole)
POST = [(2, "A", (3, "e")), (2, "B", (6, "e")), (2, "TIERRA", (9, "e")), (2, "vd", (13, "e")), (2, "vs", (33, "e")), (2, "vd", (37, "e")),
        (3, "c1", (32, "f")), (3, "c2", (14, "f")), (4, "XO", (50, "e")), (4, "XF", (55, "e")), (4, "TIERRA", (58, "e")), (4, "SIGNO", (61, "e")),
        (5, "TIERRA", (109, "e")), (6, "vd", (103, "e")), (6, "VA", (113, "c")), (6, "vr", (141, "e")),
        (7, "Vo", (133, "f")), (7, "SIGNO", (145, "h")), (7, "G", (138, "j"))]
EXT = [(2, "A", (3, "c"), GREEN, "cable A del sensor"), (2, "B", (6, "c"), ORANGE, "cable B del sensor"),
       (2, "C", (9, "c"), BLACK, "cable C del sensor")]
PSU = [(1, "+6 V", (63, "+6"), RED), (1, "−6 V", (63, "-6"), BLUE), (1, "COM", (63, "GND-"), BLACK)]
CTRL = {"W6": [(39.2, 7.5)], "W7": [(49.2, 5.0)], "W14": [(10, -1.5)], "W15": [(10.5, -1.0)], "W16": [(16, -3.6)], "W17": [(19, -4.4)],
        "W18": [(16.5, -1.4)], "W19": [(29.5, -1.4)], "W20": [(25, -5.6)], "W21": [(35.5, 5.6)], "W22": [(27.8, 2.2), (28.4, 13.6)],
        "W24": [(29, 12.4)], "W25": [(17, 12.4)], "W26": [(38, 6.5)], "W27": [(33, 15.5), (36, 2.5)], "W28": [(46.5, -1.4)], "W29": [(50, -2.4)],
        "W31": [(52.5, -4.6)], "W40": [(109, -1.4)], "W41": [(116, -5.0)], "W42": [(118.5, -1.0)], "W43": [(122.5, -3.2)], "W44": [(131.5, -2.0)],
        "W45": [(134, -4.0)], "W46": [(141.6, -.6)], "W48": [(129, 5.4)], "W49": [(129.5, 12.5)], "W50": [(132, 13.4)]}


def xy(h):
    return (h[0], ROW[h[1]] if h[1] in ROW else RAIL[h[1]])


def hn(h):
    """Printed hole name (column restarts at 1 on protoboard 2)."""
    return f"{h[0] - 100 if h[0] > 100 else h[0]}{h[1]}"


def ic_pin(u, pin):
    c = ICS[u][0]
    return (c + pin - 1, "e") if pin <= 7 else (c + 14 - pin, "f")


def node(h):
    if h[1] in RAIL:
        return (h[1], h[0] > 100)
    return (h[0], "low" if h[1] in "abcde" else "up")


def check():
    errs, used = [], {}

    def use(h, who):
        if h in used:
            errs.append(f"hole {h} used by {used[h]} and {who}")
        used[h] = who
    for u in ICS:
        for p in range(1, 15):
            use(ic_pin(u, p), f"{u}.{p}")
    for _, i, a, b, *_ in W:
        use(a, i); use(b, i)
    for _, r, _, a, b, _ in C2T:
        use(a, r); use(b, r)
    for _, r, hs in (RV1, M1):
        for h in hs:
            use(h, r)
    for _, n, h, _, _ in EXT:
        use(h, f"sensor {n}")
    for _, n, h in POST:
        use(h, f"post {n}")
    for _, n, h, _ in PSU:
        use(h, f"supply {n}")
    # bare parts: lead over a used hole, crossings, span
    segs = [(r, xy(a), xy(b), k) for _, r, _, a, b, k in C2T]
    for r, p, q, k in segs:
        L = math.dist(p, q)
        lim = {"res": (1, 8), "dio": (1, 8), "cer": (1, 3.2), "poly": (2, 6), "elco": (.9, 2)}[k]
        if not lim[0] - 1e-6 <= L <= lim[1]:
            errs.append(f"{r}: span {L:.1f} outside {lim}")
        for h, who in used.items():
            if who == r:
                continue
            x, y = xy(h)
            t = ((x - p[0]) * (q[0] - p[0]) + (y - p[1]) * (q[1] - p[1])) / L ** 2
            if 0.02 < t < 0.98 and math.dist((x, y), (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))) < 0.3:
                errs.append(f"{r} lies over hole {h} of {who}")
    ccw = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for i, (r, p, q, _) in enumerate(segs):
        for s, u, v, _ in segs[i + 1:]:
            if ccw(p, q, u) * ccw(p, q, v) < 0 and ccw(u, v, p) * ccw(u, v, q) < 0:
                errs.append(f"{r} crosses {s}")
    # connectivity
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            x = par[x]
        return x
    for _, _, a, b, *_ in W:
        par[find(node(a))] = find(node(b))
    T = [(f"{u}.{p}", node(ic_pin(u, p))) for u in ICS for p in range(1, 15)]
    for _, r, _, a, b, _ in C2T:
        T += [(r + ".1", node(a)), (r + ".2", node(b))]
    T += [("RV1.1", node(RV1[2][0])), ("RV1.2", node(RV1[2][1])), ("RV1.3", node(RV1[2][2]))]
    T += [("M1.S", node(M1[2][0])), ("M1.G", node(M1[2][1])), ("M1.D", node(M1[2][2]))]
    T += [(n, node(h)) for _, n, h, _, _ in EXT]
    T += [(f"post {n} {hn(h)} P{1 + (h[0] > 100)}", node(h)) for _, n, h in POST]
    T += [(n, (r, k)) for n, r in (("+6V", "+6"), ("-6V", "-6"), ("GND", "GND-"), ("GND", "GND^")) for k in (False, True)]
    nets = {}
    for t, n in T:
        nets.setdefault(find(n), set()).add(t)
    sim = {}
    add = lambda n, *t: sim.setdefault(n, set()).update(t)
    amp = {"XU1": ("U1", 3, 2, 1), "XU2": ("U1", 5, 6, 7), "XU3": ("U1", 10, 9, 8), "XU4": ("U1", 12, 13, 14),
           "XU5": ("U2", 3, 2, 1), "XU6": ("U2", 5, 6, 7), "XU7": ("U2", 10, 9, 8)}
    keep = "R1 R2 R3 R4 R5 R6 R7 R10 R11 R12 R13 RX1 CX1 RG R15 R16 D4 D5 R17 R18 CF R19 R20 R21".split()
    for ln in (HERE.parent / "simulation" / "conditioner" / "conditioner.cir").read_text(encoding="utf-8").splitlines():
        f = ln.split()
        if not f:
            continue
        if f[0] in amp:
            u, ip, im, o = amp[f[0]]
            add(f[1], f"{u}.{ip}"); add(f[2], f"{u}.{im}"); add(f[5], f"{u}.{o}")
        elif f[0] == "M1":
            add(f[1], "M1.D"); add(f[2], "M1.G"); add(f[3], "M1.S")
        elif f[0] == "RF":
            add(f[1], "RF.1"); add("T", "RF.2", "RV1.1"); add(f[2], "RV1.2", "RV1.3")
        elif f[0] in keep:
            add(f[1], f[0] + ".1"); add(f[2], f[0] + ".2")
    for n, t in (("c1", "U3.1"), ("c2", "U3.2"), ("xo", "U3.3"), ("xf", "U3.5"), ("xg", "U3.4"), ("a", "A"), ("b", "B")):
        add(n, t)
    # supplies, decoupling, unused pins (design document, sections 3 and 5)
    add("0", "GND", "C", "U2.12", "CE1.2", "CE2.1", "C1.2", "C2.2", "C3.2", "C4.1", "C5.2", "C6.2", "CE3.2", "CE4.1")
    add("vcc", "+6V", "U1.4", "U2.4", "U3.14", "CE1.1", "C1.1", "C3.1", "C5.1", "CE3.1")
    add("vee", "-6V", "U1.11", "U2.11", "U3.7", "U3.6", "U3.8", "U3.9", "U3.12", "U3.13", "CE2.2", "CE4.2", "C2.1", "C4.2", "C6.1")
    add("nc1", "U2.13", "U2.14"); add("nc2", "U3.10"); add("nc3", "U3.11")
    where = {"A": "a", "B": "b", "TIERRA": "0", "vd": "vd", "vs": "vs", "c1": "c1", "c2": "c2", "XO": "xo", "XF": "xf", "SIGNO": "xg",
             "VA": "va", "vr": "vr", "Vo": "out", "G": "gq"}
    for _, n, h in POST:
        add(where[n], f"post {n} {hn(h)} P{1 + (h[0] > 100)}")
    sym = lambda s: sorted({re.sub(r"^((?:R|C(?!E))\w*)\.[123]$", r"\1", t) if not t.startswith("RV1") else t for t in s})
    A, B = sorted(map(sym, nets.values())), sorted(map(sym, sim.values()))
    errs += [f"only on breadboard: {x}" for x in A if x not in B] + [f"only in netlist: {x}" for x in B if x not in A]
    print(f"nets on breadboard {len(A)}, nets expected {len(B)}; holes used {len(used)}")
    for e in errs:
        print("  ERROR", e)
    return not errs


def bez(i, a, b, n=60):
    """Sampled path of a wire (default: gentle arc)."""
    p0, p3 = xy(a), xy(b)
    c = CTRL.get(i)
    if c is None:
        d = math.dist(p0, p3)
        bend = 0.0 if abs(p0[0] - p3[0]) < .01 else min(0.16 * d, 1.5) * 1.6
        nx, ny = -(p3[1] - p0[1]) / d, (p3[0] - p0[0]) / d
        low = (p0[1] + p3[1]) / 2 < 5.5
        if (low and ny > 0) or (not low and ny < 0):
            nx, ny = -nx, -ny
        c = [((p0[0] + p3[0]) / 2 + nx * bend, (p0[1] + p3[1]) / 2 + ny * bend)]
    P = [p0] + c + [p3]
    out = []
    for k in range(n + 1):
        u = k / n
        Q = P
        while len(Q) > 1:
            Q = [((1 - u) * q[0] + u * r[0], (1 - u) * q[1] + u * r[1]) for q, r in zip(Q, Q[1:])]
        out.append(Q[0])
    return out


def check_routes():
    """No drawn wire may pass over an IC body or the trimmer."""
    boxes = [(u, c - .42, c + 6.42, 4.45, 6.55) for u, (c, _) in ICS.items()] + [("RV1", 143.2, 146.8, 3.3, 4.8), ("M1", 135.6, 140.4, 8.2, 9.9)]
    bad = []
    for _, i, a, b, *_ in W:
        for x, y in bez(i, a, b):
            for u, x0, x1, y0, y1 in boxes:
                if x0 < x < x1 and y0 < y < y1:
                    bad.append(f"{i} drawn over {u}")
    for e in sorted(set(bad)):
        print("  ERROR", e)
    return not bad


# ------------------------------------------------------------------ drawing
LABEL_AT = {"W16": .62, "W17": .36, "W20": .72, "W22": .3, "W27": .45, "W26": .35, "W14": .5, "W15": .3, "W46": .7, "W33": .85, "W43": .3}


def wire(ax, i, a, b, col, alpha, lw):
    path = bez(i, a, b)
    ax.plot([q[0] for q in path], [q[1] for q in path], color=col, lw=lw, alpha=alpha, zorder=6 if alpha < 1 else 10,
            solid_capstyle="round")
    for q in (path[0], path[-1]):
        ax.add_patch(Circle(q, .2, fc=col, ec="white", lw=.5, alpha=alpha, zorder=7 if alpha < 1 else 11))
    return path[int(LABEL_AT.get(i, .5) * (len(path) - 1))]


# label positions that avoid pins and neighbours: ref -> (x, y, alignment)
TXT = {"C1": (23.5, 2.3, "center"), "C3": (123.5, 2.3, "center"), "R4": (18.2, -3.15, "right"), "C2": (24, 9.5, "center"), "C4": (121.6, 8.0, "right"), "CF": (139.5, 1, "center"), "CX1": (56.5, 1, "center"),
       "C6": (47.6, -2.0, "left"), "C5": (40.5, 12.75, "right")}


def part(ax, ref, val, a, b, kind, new, fs):
    p, q = xy(a), xy(b)
    al, z = (1, 9) if new else (.28, 5)
    d = math.dist(p, q)
    ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d
    cx, cy = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    ax.plot([p[0], q[0]], [p[1], q[1]], color="#777", lw=1.6, alpha=al, zorder=z, solid_capstyle="round")
    for k in (p, q):
        ax.add_patch(Circle(k, .16, fc="#555", ec="none", alpha=al, zorder=z))
    short = d < 1.6
    L = {"res": 2.6, "dio": 1.7, "cer": .9, "poly": 2.0, "elco": .9}[kind]
    L = min(L, d * .62)
    H = {"res": .62, "dio": .5, "cer": .8, "poly": .95, "elco": .9}[kind]
    ang = math.degrees(math.atan2(uy, ux))
    fc = {"res": "#9fd3e6", "dio": "#f2a65a", "cer": "#f4c542", "poly": "#ffe14d", "elco": "#2f3e66"}[kind]
    ax.add_patch(Rectangle((-L / 2, -H / 2), L, H, fc=fc, ec="#333", lw=.8, alpha=al, zorder=z + .5,
                 transform=matplotlib.transforms.Affine2D().rotate_deg(ang).translate(cx, cy) + ax.transData))
    if kind == "dio":
        ax.add_patch(Rectangle((L / 2 - .28, -H / 2), .18, H, fc="black", ec="none", alpha=al, zorder=z + .7,
                     transform=matplotlib.transforms.Affine2D().rotate_deg(ang).translate(cx, cy) + ax.transData))
    if not new:
        return
    if kind == "elco":
        ax.text(p[0] - .45, p[1], "+", color="#c00", fontsize=fs + 3, ha="right", va="center", fontweight="bold", zorder=12)
    lab = f"{ref} {val}"
    if abs(ux) < .35:
        tx, ty, ha = cx + .75, cy, "left"
    elif short or len(lab) * .33 > L or abs(uy) > .2:
        tx, ty, ha = cx, cy + .66, "center"
    else:
        tx, ty, ha = cx, cy, "center"
    if ref in TXT:
        tx, ty, ha = TXT[ref]
    inside = tx == cx and ty == cy
    ax.text(tx, ty, lab, fontsize=fs, ha=ha, va="center", zorder=13, fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0 if inside else .85, pad=.3))


def tag(ax, s, x, y, tx, ty, col, fs, al):
    ax.annotate(s, (x, y), (tx, ty), fontsize=fs + .8, color=col, ha="center", va="center", fontweight="bold", alpha=al,
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.8, alpha=al, shrinkB=0), zorder=18, bbox=dict(fc="white", ec=col, pad=1.5, alpha=al))


def board(stage, x0, x1, name, show_all=False, width=15.6, first=1):
    """first: first stage of this protoboard (posts and parts of the other board are outside the window)."""
    h = 21.2
    two = x0 > 100
    scale = width / (x1 - x0 + 6.0)
    fig, ax = plt.subplots(figsize=(width, scale * h))
    fs = max(5.2, min(10, scale * 22))
    ax.add_patch(Rectangle((x0 - 1.1, -4.5), x1 - x0 + 2.2, 20.0, fc="#fbf8f1", ec="#999", lw=1.2))
    ax.add_patch(Rectangle((x0 - .9, 4.75), x1 - x0 + 1.8, 1.5, fc="#e9e3d4", ec="none"))
    for k, c, lab in (("+6", RED, "+6 V"), ("GND-", BLACK, "TIERRA"), ("GND^", BLACK, "TIERRA"), ("-6", BLUE, "−6 V")):
        y = RAIL[k]
        ax.plot([x0 - .8, x1 + .8], [y + (.42 if k in ("GND-", "-6") else -.42)] * 2, color=c, lw=2)
        for s, ha in ((x0 - 1.4, "right"), (x1 + 1.4, "left")):
            ax.text(s, y, lab, color=c, fontsize=fs + 1.5, ha=ha, va="center", fontweight="bold")
        ax.plot(range(x0, x1 + 1), [y] * (x1 - x0 + 1), "s", ms=scale * 4.2, color="#b9b3a4", mew=0)
    for r, y in ROW.items():
        ax.plot(range(x0, x1 + 1), [y] * (x1 - x0 + 1), "s", ms=scale * 4.2, color="#c4beb0", mew=0)
        for s, ha in ((x0 - 1.4, "right"), (x1 + 1.4, "left")):
            ax.text(s, y, r, fontsize=fs + 2, ha=ha, va="center", color="#444")
    for x in range(x0, x1 + 1):
        if x1 - x0 < 50 or x % 5 == 0 or x % 100 == 1:
            for y in (-1.05, 12.05):
                ax.text(x, y, str(x - 100 if two else x), fontsize=fs - (0.6 if x1 - x0 < 50 else 0), ha="center", va="center", color="#444")
    for u, (c, lab) in ICS.items():
        if c > x1 or c + 6 < x0:
            continue
        if u == "U3" and stage < 4:
            ax.add_patch(Rectangle((c - .42, 4.35), 6.84, 2.3, fc="#eeeae0", ec="#666", ls="--", zorder=8))
            ax.text(c + 3, 5.5, "U3 va aquí (etapa 4)", ha="center", va="center", fontsize=fs + 1, color="#444", zorder=9)
            for p in range(1, 15):
                x, y = xy(ic_pin(u, p))
                if x0 - .5 <= x <= x1 + .5:
                    ax.text(x, y, str(p), fontsize=max(4.5, fs - 2.5), ha="center", va="center", color="#666", zorder=9)
            continue
        ax.add_patch(FancyBboxPatch((c - .42, 4.35), 6.84, 2.3, boxstyle="round,pad=0.02,rounding_size=.15", fc="#2b2b2b", ec="black", zorder=8))
        ax.add_patch(Wedge((c - .42, 5.5), .38, -90, 90, fc="#fbf8f1", ec="none", zorder=8.2))
        ax.text(c + 3, 5.5, lab, color="white", ha="center", va="center", fontsize=fs + 3, fontweight="bold", zorder=9)
        for p in range(1, 15):
            x, y = xy(ic_pin(u, p))
            if not x0 - .5 <= x <= x1 + .5:
                continue
            ax.add_patch(Rectangle((x - .2, y - .22), .4, .44, fc="#d0d0d0", ec="#555", lw=.5, zorder=8.5))
            ax.text(x, y, str(p), fontsize=max(4.5, fs - 2.5), ha="center", va="center", zorder=9)
    inside = lambda *hs: all(x0 - .5 <= k[0] <= x1 + .5 for k in hs)
    for s, i, a, b, col, _ in W:
        if s <= stage and inside(a, b) and i[0] != "X":
            new = show_all or s == stage
            lx, ly = wire(ax, i, a, b, col, 1 if new else .18, (2.6 if new else 1.6) * min(1.2, scale * 2.4))
            if new:
                ax.text(lx, ly, i, fontsize=fs - .8, color="white", ha="center", va="center", zorder=14,
                        bbox=dict(fc=col, ec="white", lw=.5, boxstyle="round,pad=.18"))
    for s, r, v, a, b, k in C2T:
        if s <= stage and inside(a, b):
            part(ax, r, v, a, b, k, show_all or s == stage, fs)
    s, r, hs = RV1
    if s <= stage and inside(*hs):
        al = 1 if show_all or s == stage else .28
        ax.add_patch(Rectangle((143.4, 3.35), 3.2, 1.35, fc="#3a62a8", ec="black", alpha=.85 * al, zorder=8.6))
        ax.add_patch(Circle((146.35, 4.45), .18, fc="#d4af37", ec="black", alpha=al, zorder=9))
        for h, n in zip(hs, ("3", "2", "1")):
            ax.text(*xy(h), n, fontsize=fs, color="white", ha="center", va="center", zorder=10, alpha=al)
        if al == 1:
            ax.text(145, 5.4, "RV1 200k", fontsize=fs, ha="center", va="center", fontweight="bold", zorder=12)
    s, r, hs = M1
    if s <= stage and inside(*hs):
        al = 1 if show_all or s == stage else .28
        ax.add_patch(Wedge((138, 8.75), 1.25, 0, 180, fc="#2b2b2b", alpha=al, zorder=8.6))
        ax.add_patch(Rectangle((136.75, 8.62), 2.5, .2, fc="#777", alpha=al, zorder=8.7))
        ax.plot([136, 137.2], [9, 9], color="#777", lw=2, alpha=al, zorder=8.5); ax.plot([138.8, 140], [9, 9], color="#777", lw=2, alpha=al, zorder=8.5)
        for h, n in zip(hs, "SGD"):
            x, y = xy(h)
            ax.add_patch(Circle((x, y), .36, fc="#2b2b2b", ec="white", alpha=al, zorder=9.5))
            ax.text(x, y, n, fontsize=fs - .5, color="white", ha="center", va="center", zorder=10, alpha=al, fontweight="bold")
        if al == 1:
            ax.text(138, 8.15, "M1 2N7000: cara plana hacia abajo", fontsize=fs - .8, ha="center", va="center", zorder=12)
    for s, n, hh, col, _ in EXT:
        if s <= stage and inside(hh):
            x, y = xy(hh)
            tag(ax, f"sensor {n}", x, y, x - .2, y + 5.2, col, fs, 1 if (show_all or s == stage) else .35)
    for s, n, hh in POST:
        if s <= stage and inside(hh):
            al = 1 if show_all or s == stage else .45
            x, y = xy(hh)
            ax.plot(x, y, marker="^", ms=scale * 30, color="#12a150" if n != "TIERRA" else "#111", mec="white", mew=.8, alpha=al, zorder=16)
            dy = 1.15 if y == ROW["e"] else (-1.15 if y == ROW["f"] else .0)
            dx = 0 if dy else 1.0
            if hh[0] in (3, 6):
                dx, dy = -.6, 0
            if hh[0] == 9:
                dx, dy = .6, 0
            if n == "VA":
                dx, dy = -.6, 0
            ax.text(x + dx, y + dy, n, fontsize=fs + 1.2, color="white", fontweight="bold", ha="center" if dy else ("right" if dx < 0 else "left"), va="center", zorder=17, alpha=al,
                    bbox=dict(fc="#12a150" if n != "TIERRA" else "#111", ec="white", lw=.6, boxstyle="round,pad=.2", alpha=al))
    if x1 >= 63 and not two and (show_all or stage == 1):
        for _, n, hh, col in PSU:
            x, y = xy(hh)
            tag(ax, f"fuente {n}", x, y, x1 + 4.6, y + (1.3 if n == "COM" else (-1.0 if n == "+6 V" else 1.0)), col, fs, 1)
    if stage == 7 and not show_all:
        tag(ax, "45i: alambre de prueba\na −6 V o a +6 V", 145, 10, 146.2, 12.9, "#555", fs, 1)
    if show_all or (stage == 5 and two):
        for st_, i, a, b, col, m in W:
            if i[0] != "X" or st_ > stage:
                continue
            for here, there, nb in ((a, b, 2), (b, a, 1)):
                if inside(here):
                    x, y = xy(here)
                    tgt = hn(there) if there[1] in ROW else "riel " + {"+6": "+6 V", "-6": "−6 V"}.get(there[1], "TIERRA")
                    side = {"X1": -1.7, "X2": -1.6, "X3": 1.6}.get(i)
                    if side is None:
                        tx, ty = x + (2.2 if not two and i == "X4" else (-2.4 if not two else (2.6 if i == "X4" else 4.4))), (7.6 if i == "X4" or not two else 12.75)
                    else:
                        tx, ty = x + {"X1": -11, "X2": -.5, "X3": -3.2}[i] * (-1 if two else 1), {"X1": -5.5, "X2": -6.7, "X3": y + side}[i]
                    tag(ax, f"{i} → proto {nb}: {tgt}", x, y, tx, ty, col, fs - .3, 1)
    ax.set_xlim(x0 - 3.6, x1 + (7.4 if x1 == 63 and (show_all or stage == 1) else 3.6))
    ax.set_ylim(-7.3 if show_all or (stage == 5 and two) else -5.9, 16.3)
    ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(OUT / f"{name}.png", dpi=190, bbox_inches="tight", pad_inches=.05)
    plt.close(fig)


# figure name -> (stage, first column, last column)
WINDOWS = {"1a": (1, 1, 38), "1b": (1, 27, 63), "2": (2, 1, 38), "3": (3, 11, 39), "4a": (4, 11, 44), "4b": (4, 38, 63),
           "5a": (5, 101, 138), "5b": (5, 127, 163), "6": (6, 101, 148), "7": (7, 118, 148)}

if __name__ == "__main__":
    OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
    ok = check() and check_routes()
    print("CHECK", "OK" if ok else "FAILED")
    for n, (st, a, b) in WINDOWS.items():
        board(st, a, b, f"p2_{n}")
    board(8, 1, 63, "p2_completa1", show_all=True)
    board(8, 101, 163, "p2_completa2", show_all=True)
    sys.exit(0 if ok else 1)
