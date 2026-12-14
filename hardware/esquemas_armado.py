"""Build schematics (with IC pin numbers) and check them against the simulated netlist.

Every wire and component goes through a helper that records its geometry, so the script can
extract the drawn connectivity and compare it with ../simulation/conditioner/conditioner.cir.
Usage: python esquemas_armado.py <output_dir>   (exit code 1 if the check fails)
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schemdraw
import schemdraw.elements as elm
import schemdraw.logic as logic

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
schemdraw.config(fontsize=12, font="DejaVu Sans", lw=1.2, inches_per_unit=0.45)
NET, PIN, TST = "#1f5fa8", "#b3261e", "#1d6b4a"
# REPORT=1: sheets without breadboard holes (for the final report); colors kept
# README=1: same as REPORT, plus English labels, white background and English file names
import os
EN = os.environ.get("README") == "1"
REPORT = os.environ.get("REPORT") == "1" or EN
EN_LABELS = {"SIGNO": "SIGN", "G, a M1": "G, to M1", "G, de RG": "G, from RG"}
EN_FILES = {"armado_1_entrada": "schematic_1_input", "armado_2_fase": "schematic_2_phase",
            "armado_3_rectificador": "schematic_3_rectifier", "armado_4_salida": "schematic_4_output",
            "armado_5_alimentacion": "schematic_5_power"}


def lang(s):
    return EN_LABELS.get(s, s) if EN else s


def fname(name):
    return EN_FILES[name] if EN else name

SEG, TERM = [], []      # (sheet, p, q) wires; (sheet, terminal name, point)
SHEET = [0]
D = [None]


def P(p):
    return (float(p[0]), float(p[1]))


def W(*pts):
    for a, b in zip(pts, pts[1:]):
        if abs(a[0] - b[0]) > 1e-6 and abs(a[1] - b[1]) > 1e-6:
            raise ValueError(f"diagonal wire {a} {b}")
        D[0].add(elm.Line().at(P(a)).to(P(b)))
        SEG.append((SHEET[0], P(a), P(b)))


def term(name, p):
    TERM.append((SHEET[0], name, P(p)))


def comp(ref, val, p, q, kind=elm.Resistor, loc="top"):
    D[0].add(kind().at(P(p)).to(P(q)).label(f"{ref}\n{val}", loc=loc, fontsize=10.5))
    term(f"{ref}.1", p)
    term(f"{ref}.2", q)


def dot(p):
    D[0].add(elm.Dot().at(P(p)))


def gnd(p):
    D[0].add(elm.Ground().at(P(p)))
    term("NET.0", p)


def net(name, p, text=None, loc="right", color=NET):
    """Named net: same name on any sheet is the same node."""
    text = text or name
    if REPORT:
        text = lang(strip_holes(text))
    D[0].add(elm.Dot(open=True).at(P(p)).color(color).label(text, loc=loc, color=color, fontsize=12))
    term(f"NET.{name}", p)


def strip_holes(s):
    """Remove breadboard hole references (P1: 13e, (37e), (proto 2)) from a label."""
    s = re.sub(r"\s*\(P[12]:[^)]*\)", "", s)
    s = re.sub(r"\s+P[12]:.*$", "", s)
    s = re.sub(r"\s*\(\d+[a-j]\)", "", s)
    return s.replace(" (proto 2)", "").strip()


def txt(p, s, color="black", size=10.5, halign="center"):
    if REPORT:
        s = lang(strip_holes(s))
    D[0].add(elm.Label().at(P(p)).label(s, fontsize=size, color=color, halign=halign))


def opamp(name, at, pins, flip=False):
    """pins = (inverting, non-inverting, output); `at` = end of the upper input lead."""
    e = elm.Opamp(leads=True).right()
    if flip:
        e = e.flip()
    o = D[0].add(e.at(P(at)).anchor("in2" if flip else "in1").label(name, loc="center", fontsize=10.5))
    for anchor, pin, dy in ((o.in1, pins[0], 0.28), (o.in2, pins[1], 0.28), (o.out, pins[2], 0.28)):
        dx = -0.35 if anchor is o.out else 0.3
        txt((anchor[0] + dx, anchor[1] + dy), str(pin), PIN, 10)
    u = name.split("-")[0]
    for anchor, pin in ((o.in1, pins[0]), (o.in2, pins[1]), (o.out, pins[2])):
        term(f"{u}.{pin}", anchor)
    return o


def xor(name, at, pins):
    g = D[0].add(logic.Xor(inputs=2).right().at(P(at)).anchor("in1").label(name, loc="bottom", fontsize=10.5))
    u = name.split("-")[0]
    for anchor, pin, dx in ((g.in1, pins[0], 0.0), (g.in2, pins[1], 0.0), (g.out, pins[2], 0.15)):
        txt((anchor[0] + dx, anchor[1] + 0.25), str(pin), PIN, 10)
        term(f"{u}.{pin}", anchor)
    return g


def sheet(n, name, draw):
    SHEET[0] = n
    with schemdraw.Drawing(show=False) as d:
        D[0] = d
        draw()
        d.save(str(OUT / f"{fname(name)}.png"), transparent=not EN, dpi=260)


def s1():
    B, C, A = (0, 4.4), (0, 2.2), (0, 0)
    d = D[0]
    d.add(elm.Inductor2(loops=4).at(B).to(C).label("S2", loc="bottom"))
    d.add(elm.Inductor2(loops=4).at(C).to(A).label("S1", loc="bottom"))
    txt((-0.45, 4.4), "B"); txt((-0.45, 0), "A"); txt((-0.35, 2.55), "C")
    for p in (A, B, C):
        dot(p)
    W(C, (-1.2, 2.2)); gnd((-1.2, 2.2))
    term("NET.b", B); term("NET.a", A)
    u = opamp("U1-A", (5.6, 4.4), (2, 3, 1))
    N, Q = (4.6, u.in1[1]), (4.6, u.in2[1])
    W(B, (1.6, 4.4)); comp("R1", "10k", (1.6, 4.4), (4.0, 4.4)); W((4.0, 4.4), N, u.in1); dot(N)
    xo = u.out[0] + 0.5
    W(N, (N[0], 6.0)); comp("R2", "39k", (N[0], 6.0), (xo, 6.0)); W((xo, 6.0), (xo, u.out[1])); dot((xo, u.out[1]))
    W(A, (1.6, 0), (1.6, Q[1])); comp("R3", "10k", (1.6, Q[1]), (4.0, Q[1]), loc="bottom"); W((4.0, Q[1]), Q, u.in2); dot(Q)
    comp("R4", "39k", Q, (Q[0], Q[1] - 2.2), loc="bottom"); gnd((Q[0], Q[1] - 2.2))
    W(u.out, (xo + 1.2, u.out[1])); net("vd", (xo + 1.2, u.out[1]), "vd   P1: 13e y 37e")
    v = opamp("U1-B", (5.6, -3.6), (6, 5, 7))
    S = (4.6, v.in1[1])
    net("a", (1.2, S[1]), "A (3e)", "left"); comp("R5", "10k", (1.2, S[1]), (4.0, S[1])); W((4.0, S[1]), S, v.in1); dot(S)
    net("b", (1.2, S[1] - 1.7), "B (6e)", "left"); comp("R6", "10k", (1.2, S[1] - 1.7), (4.0, S[1] - 1.7), loc="bottom")
    W((4.0, S[1] - 1.7), (S[0], S[1] - 1.7), S)
    xo = v.out[0] + 0.5
    W(S, (S[0], S[1] + 1.6)); comp("R7", "10k", (S[0], S[1] + 1.6), (xo, S[1] + 1.6)); W((xo, S[1] + 1.6), (xo, v.out[1])); dot((xo, v.out[1]))
    W(v.in2, (v.in2[0], v.in2[1] - 0.7)); gnd((v.in2[0], v.in2[1] - 0.7))
    W(v.out, (xo + 1.2, v.out[1])); net("vs", (xo + 1.2, v.out[1]), "vs   P1: 33e")


def s2():
    u = opamp("U1-C", (3.4, 4.6), (9, 10, 8), flip=True)
    p3 = (2.6, u.in2[1]); xo = u.out[0] + 0.5
    net("vd", (-0.8, p3[1]), "vd (37e)", "left"); comp("R10", "10k", (-0.8, p3[1]), (1.8, p3[1])); W((1.8, p3[1]), p3, u.in2); dot(p3)
    W(p3, (p3[0], p3[1] + 1.6)); comp("R11", "10M", (p3[0], p3[1] + 1.6), (xo, p3[1] + 1.6)); W((xo, p3[1] + 1.6), (xo, u.out[1])); dot((xo, u.out[1]))
    W(u.in1, (u.in1[0], u.in1[1] - 0.7)); gnd((u.in1[0], u.in1[1] - 0.7))
    v = opamp("U1-D", (3.4, -0.6), (13, 12, 14))
    p4 = (2.6, v.in2[1]); xp = v.out[0] + 0.5
    net("vs", (-0.8, v.in1[1]), "vs (33e)", "left"); W((-0.8, v.in1[1]), v.in1)
    W(v.in2, p4); dot(p4)
    comp("R12", "10k", (0.0, p4[1]), p4, loc="bottom"); gnd((0.0, p4[1]))
    W(p4, (p4[0], p4[1] - 1.9)); comp("R13", "10M", (p4[0], p4[1] - 1.9), (xp, p4[1] - 1.9), loc="bottom")
    W((xp, p4[1] - 1.9), (xp, v.out[1])); dot((xp, v.out[1]))
    ym = (u.out[1] + v.out[1]) / 2 + 0.25
    g = xor("U3-A (4070)", (xo + 2.4, ym), (1, 2, 3))
    W(u.out, (xo + 1.1, u.out[1]), (xo + 1.1, g.in1[1]), g.in1); txt((xo + 0.7, u.out[1] + 0.35), "c1 (32f)", TST)
    W(v.out, (xo + 1.7, v.out[1]), (xo + 1.7, g.in2[1]), g.in2); txt((xo + 0.9, v.out[1] + 0.35), "c2 (14f)", TST)
    xf = (g.out[0] + 3.1, g.out[1])
    txt((g.out[0] + 0.6, g.out[1] + 0.8), "XO (50e)", TST); W(g.out, (g.out[0] + 0.5, g.out[1])); comp("RX1", "10k", (g.out[0] + 0.5, g.out[1]), xf); dot(xf)
    txt((xf[0] + 0.9, xf[1] + 0.4), "XF (55e)", TST)
    comp("CX1", "100n", xf, (xf[0], xf[1] - 2.2), elm.Capacitor, "bottom"); gnd((xf[0], xf[1] - 2.2))
    k = xor("U3-B (4070)", (xf[0] + 3.2, xf[1]), (5, 6, 4))
    W(xf, k.in1); W(k.in2, (k.in2[0] - 0.8, k.in2[1]), (k.in2[0] - 0.8, k.in2[1] - 1.3))
    net("vee", (k.in2[0] - 0.8, k.in2[1] - 1.3), "−6 V", "bottom", PIN)
    txt((k.out[0] + 0.75, k.out[1] - 0.6), "SIGNO\n(61e)", TST); W(k.out, (k.out[0] + 0.4, k.out[1])); comp("RG", "1k", (k.out[0] + 0.4, k.out[1]), (k.out[0] + 2.8, k.out[1]))
    net("gq", (k.out[0] + 2.8, k.out[1]), "G, a M1 (proto 2)")


def s3():
    J, N5 = (1.2, 0.0), (4.4, 0.0)
    net("vd", (0.0, 0.0), "vd (P2: 3e)", "left"); W((0.0, 0.0), J); dot(J)
    u = opamp("U2-A", (5.6, 0.0), (2, 3, 1)); o5 = u.out
    comp("R15", "10k", J, N5); W(N5, u.in1); dot(N5)
    W(u.in2, (u.in2[0], u.in2[1] - 0.7)); gnd((u.in2[0], u.in2[1] - 0.7))
    xa = o5[0] + 0.5
    W(N5, (N5[0], 2.0)); comp("D5", "1N4148", (xa, 2.0), (N5[0], 2.0), elm.Diode, "bottom"); W((xa, 2.0), (xa, o5[1])); dot((N5[0], 2.0)); dot((xa, o5[1]))
    W((N5[0], 2.0), (N5[0], 4.0)); va = (7.2, 4.0); xd = o5[0] + 1.5
    comp("R16", "10k", (N5[0], 4.0), va); dot(va); txt((va[0] + 0.1, va[1] - 0.45), "VA (13c)", TST)
    comp("D4", "1N4148", va, (xd, 4.0), elm.Diode); W((xd, 4.0), (xd, o5[1]), o5)
    v = opamp("U2-B", (o5[0] + 7.6, -3.6), (6, 5, 7)); o6 = v.out
    SN = (v.in1[0] - 1.0, v.in1[1])
    W(J, (J[0], SN[1]), (6.0, SN[1])); comp("R17", "20k", (6.0, SN[1]), (8.6, SN[1]), loc="bottom"); W((8.6, SN[1]), SN, v.in1); dot(SN)
    xr = xd + 1.0
    W(va, (va[0], 5.4), (xr, 5.4), (xr, SN[1] + 1.5)); comp("R18", "10k", (xr, SN[1] + 1.5), (SN[0] - 0.4, SN[1] + 1.5))
    W((SN[0] - 0.4, SN[1] + 1.5), (SN[0], SN[1] + 1.5), SN)
    W(v.in2, (v.in2[0], v.in2[1] - 0.5)); gnd((v.in2[0], v.in2[1] - 0.5))
    xo = o6[0] + 1.6; yf, yc = SN[1] - 3.4, SN[1] - 6.0
    W(SN, (SN[0], yc)); dot((SN[0], yf))
    mid = (SN[0] + 2.4, yf)
    comp("RF", "47k", (SN[0], yf), mid, loc="bottom")
    comp("RV1", "200k", (mid[0] + 0.6, yf), (xo - 0.0, yf), elm.ResistorVar, "bottom"); W(mid, (mid[0] + 0.6, yf)); txt((mid[0] + 0.3, yf + 0.35), "T", TST)
    comp("CF", "100n", (SN[0], yc), (xo, yc), elm.Capacitor, "bottom")
    W((xo, yc), (xo, o6[1]), o6); dot((xo, yf)); dot((xo, o6[1]))
    W((xo, o6[1]), (xo + 1.2, o6[1])); net("vr", (xo + 1.2, o6[1]), "vr   P2: 41e")


def s4():
    J2 = (1.2, 0.0)
    w = opamp("U2-C", (6.2, 0.0), (9, 10, 8))
    N7, NP = (5.0, w.in1[1]), (5.0, w.in2[1])
    net("vr", (0.0, 0.0), "vr (41e)", "left"); W((0.0, 0.0), J2); dot(J2)
    comp("R20", "10k", J2, (4.2, 0.0)); W((4.2, 0.0), N7, w.in1); dot(N7)
    xo = w.out[0] + 0.5
    W(N7, (N7[0], 1.8)); comp("R21", "10k", (N7[0], 1.8), (xo, 1.8)); W((xo, 1.8), (xo, w.out[1])); dot((xo, w.out[1]))
    W(J2, (J2[0], NP[1])); comp("R19", "10k", (J2[0], NP[1]), (4.2, NP[1]), loc="bottom"); W((4.2, NP[1]), NP, w.in2); dot(NP)
    m = D[0].add(elm.NFet().theta(0).reverse().at((NP[0], NP[1] - 1.2)).anchor("drain"))
    W(NP, (NP[0], NP[1] - 1.2)); gnd(m.source)
    term("M1.D", m.drain); term("M1.S", m.source); term("M1.G", m.gate)
    side = -1 if m.gate[0] < m.drain[0] else 1
    g = (m.gate[0] + side * 1.2, m.gate[1])
    W(m.gate, g); net("gq", g, "G (38j), de RG", "left" if side < 0 else "right")
    txt((m.drain[0] - side * 1.0, m.gate[1]), "M1\n2N7000")
    txt((m.drain[0] - side * 0.75, m.drain[1] + 0.35), "D 3", PIN, 10)
    txt((m.source[0] - side * 0.75, m.source[1] - 0.1), "S 1", PIN, 10)
    txt((m.gate[0] + side * 0.4, m.gate[1] + 0.28), "G 2", PIN, 10)
    W(w.out, (xo + 1.2, w.out[1])); net("out", (xo + 1.2, w.out[1]), "Vo   P2: 33f")


def power():
    fig, ax = plt.subplots(figsize=(12, 6.4))
    yP, yG, yN = 9, 5, 1
    for y, c, t in ((yP, PIN, "+6 V"), (yG, "black", "ground = sensor C = supply COM" if EN else "tierra = C del sensor = COM de la fuente"), (yN, NET, "−6 V")):
        ax.plot([0, 31], [y, y], color=c, lw=2.2); ax.text(31.3, y, t.replace(" = COM", "\n= COM"), va="center", color=c, fontsize=11)

    def cap(x, y0, y1, name, pol=False):
        m = (y0 + y1) / 2
        ax.plot([x, x], [y0, m + .12], color="k"); ax.plot([x, x], [m - .12, y1], color="k")
        for s in (.12, -.12):
            ax.plot([x - .45, x + .45], [m + s, m + s], color="k", lw=2)
        if pol:
            ax.text(x - .75, m + .35, "+", fontsize=13)
        ax.text(x + .55, m, name, va="center", fontsize=9)
        ax.plot([x, x], [y0, y1], "o", ms=5, color="k", ls="none")
    cap(1.5, yP, yG, "CE1\nCE3", True); cap(1.5, yG, yN, "CE2\nCE4", True)
    for k, (x, n, pp, pn) in enumerate(((7, "U1\nTL084", 4, 11), (15.5, "U2\nTL084", 4, 11), (24, "U3\n4070B", 14, 7))):
        ax.add_patch(plt.Rectangle((x - 1.5, yG - 1.5), 3, 3, fc="#f2f2f2", ec="k", lw=1.5, zorder=3))
        ax.add_patch(plt.Rectangle((x - 2.1, yG - .3), 4.2, .6, fc="white", ec="none", zorder=2))
        ax.plot([x - 2.1, x + 2.1], [yG, yG], color="black", lw=1.2, ls=":", zorder=2.5)
        ax.text(x, yG, n, ha="center", va="center", fontsize=13, zorder=4)
        ax.plot([x, x], [yG + 1.5, yP], color=PIN, lw=1.8); ax.plot([x, x], [yN, yG - 1.5], color=NET, lw=1.8)
        ax.text(x + .25, yG + 1.8, f"pin {pp}", color=PIN, fontsize=11); ax.text(x + .25, yG - 2.1, f"pin {pn}", color=NET, fontsize=11)
        ax.plot([x, x], [yP, yN], "o", ms=6, color="k", ls="none")
        cap(x + 3.2, yP, yG, f"C{2*k+1}\n100 nF"); cap(x + 3.2, yG, yN, f"C{2*k+2}\n100 nF")
    if EN:
        ax.text(0, 0.2, "The ICs have no ground pin: along the dotted stretch the ground rail passes under them without connecting.", fontsize=10.5)
        ax.text(0, -0.5, "Unused pins:   U2 pin 12 to ground, U2 pin 13 tied to U2 pin 14.   U3 pins 8, 9, 12 and 13 to −6 V; "
                "U3 pins 10 and 11 left open.", fontsize=10.5)
    else:
        ax.text(0, 0.2, "Los integrados no tienen pin de tierra: en el tramo punteado la tierra pasa por debajo, sin conectarse a ellos.", fontsize=10.5)
        ax.text(0, -0.5, "Pines sin usar:   U2 pin 12 a tierra y U2 pin 13 unido a U2 pin 14.   U3 pines 8, 9, 12 y 13 a −6 V; "
                "U3 pines 10 y 11 sin conectar.", fontsize=10.5)
    ax.set_xlim(-.5, 38); ax.set_ylim(-1, 10); ax.axis("off")
    fig.savefig(OUT / f"{fname('armado_5_alimentacion')}.png", dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)


def check():
    """Compare the drawn connectivity with the simulated netlist."""
    pts = []
    for s, a, b in SEG:
        pts += [(s, a), (s, b)]
    pts += [(s, p) for s, _, p in TERM]
    key = lambda s, p: (s, round(p[0], 3), round(p[1], 3))
    par = {key(*x): key(*x) for x in pts}

    def find(x):
        while par[x] != x:
            x = par[x]
        return x
    for s, a, b in SEG:
        for (s2_, p) in pts:
            if s2_ == s and min(a[0], b[0]) - 2e-3 <= p[0] <= max(a[0], b[0]) + 2e-3 and \
                    min(a[1], b[1]) - 2e-3 <= p[1] <= max(a[1], b[1]) + 2e-3:
                par[find(key(s, p))] = find(key(s, a))
    nets = {}
    for s, n, p in TERM:
        nets.setdefault(n, []).append(key(s, p))
    for n, ks in nets.items():
        if n.startswith("NET."):
            for k in ks[1:]:
                par[find(k)] = find(ks[0])
    drawn = {}
    for s, n, p in TERM:
        if not n.startswith("NET."):
            drawn.setdefault(find(key(s, p)), set()).add(n)
        else:
            drawn.setdefault(find(key(s, p)), set())
    ground = find(nets["NET.0"][0]); sup = find(nets["NET.vee"][0]); A = find(nets["NET.a"][0]); B = find(nets["NET.b"][0])
    drawn[ground].add("GND"); drawn[sup].add("-6V"); drawn[A].add("A"); drawn[B].add("B")
    # reference: netlist node -> terminals
    sim = {}
    amp = {"XU1": ("U1", 3, 2, 1), "XU2": ("U1", 5, 6, 7), "XU3": ("U1", 10, 9, 8), "XU4": ("U1", 12, 13, 14),
           "XU5": ("U2", 3, 2, 1), "XU6": ("U2", 5, 6, 7), "XU7": ("U2", 10, 9, 8)}
    add = lambda node, t: sim.setdefault(node, set()).add(t)
    keep = set("R1 R2 R3 R4 R5 R6 R7 R10 R11 R12 R13 RX1 CX1 RG R15 R16 D4 D5 R17 R18 RF CF R19 R20 R21".split())
    for ln in (HERE.parent / "simulation" / "conditioner" / "conditioner.cir").read_text(encoding="utf-8").splitlines():
        f = ln.split()
        if not f:
            continue
        if f[0] in amp:
            u, ip, im, o = amp[f[0]]
            add(f[1], f"{u}.{ip}"); add(f[2], f"{u}.{im}"); add(f[5], f"{u}.{o}")
        elif f[0] == "M1":
            add(f[1], "M1.D"); add(f[2], "M1.G"); add(f[3], "M1.S")
        elif f[0] == "RF":                                   # RF in the model = RF + RV1 in series
            add(f[1], "RF.1"); add("T", "RF.2"); add("T", "RV1.1"); add(f[2], "RV1.2")
        elif f[0] in keep:
            add(f[1], f[0] + ".1"); add(f[2], f[0] + ".2")
    # behavioural gates: XOR inputs c1, c2 -> xo; buffer xf -> xg (second input at -6 V)
    for node, t in (("c1", "U3.1"), ("c2", "U3.2"), ("xo", "U3.3"), ("xf", "U3.5"), ("xg", "U3.4"), ("vee", "U3.6")):
        add(node, t)
    sim["0"].add("GND"); sim.setdefault("vee", set()).add("-6V"); sim["a"].add("A"); sim["b"].add("B")
    sym = lambda sset: frozenset(re.sub(r"^([RC]\w*)\.[12]$", r"\1", t) for t in sset)   # R and C are symmetric
    a = sorted(map(sorted, (sym(x) for x in drawn.values() if x)))
    b = sorted(map(sorted, (sym(x) for x in sim.values() if x)))
    miss = [x for x in b if x not in a]; extra = [x for x in a if x not in b]
    print("nets in netlist:", len(b), " nets drawn:", len(a))
    for x in miss:
        print("  ONLY IN NETLIST:", x)
    for x in extra:
        print("  ONLY IN DRAWING:", x)
    return not miss and not extra


sheet(1, "armado_1_entrada", s1)
sheet(2, "armado_2_fase", s2)
sheet(3, "armado_3_rectificador", s3)
sheet(4, "armado_4_salida", s4)
power()
ok = check()
print("CHECK", "OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
