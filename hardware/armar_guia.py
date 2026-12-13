"""Single assembly document (two breadboards): 1_armar_el_circuito.pdf and .md.

Run after protoboard.py, esquemas_armado.py and figuras_montaje.py. Hole lists come from protoboard.py.
Page numbers in the text are resolved by building the document twice.
Env OUT_PDF: alternative output path (when the PDF is open in a viewer).
"""
import math
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Flowable, Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

import protoboard as pb
from guia_textos import LAB, STAGES, REVISION, REUSE

HERE = Path(__file__).resolve().parent
F = HERE / "figuras"
for n, f in (("Ar", "arial"), ("Ar-B", "arialbd"), ("Ar-I", "ariali"), ("Ar-BI", "arialbi")):
    pdfmetrics.registerFont(TTFont(n, f"C:/Windows/Fonts/{f}.ttf"))
pdfmetrics.registerFontFamily("Ar", normal="Ar", bold="Ar-B", italic="Ar-I", boldItalic="Ar-BI")
BL = colors.HexColor("#1f4e79")
b = ParagraphStyle("b", fontName="Ar", fontSize=11, leading=15, spaceAfter=4)
s = ParagraphStyle("s", parent=b, fontSize=8.8, leading=11, spaceAfter=0)
sm = ParagraphStyle("sm", parent=b, fontSize=9.6, leading=12, spaceAfter=0)
m_ = ParagraphStyle("m", parent=b, fontSize=10, leading=13, spaceAfter=0)
h1 = ParagraphStyle("h1", parent=b, fontName="Ar-B", fontSize=19, leading=23, textColor=BL, spaceAfter=5)
h2 = ParagraphStyle("h2", parent=b, fontName="Ar-B", fontSize=12.5, leading=16, textColor=BL, spaceBefore=5, spaceAfter=3)
li = ParagraphStyle("li", parent=b, leftIndent=15, bulletIndent=2, spaceAfter=2)
li2 = ParagraphStyle("li2", parent=li, fontSize=10, leading=13)
L_ = ParagraphStyle("L", parent=b, fontSize=17.5, leading=23)
Li = ParagraphStyle("Li", parent=L_, leftIndent=28, bulletIndent=2, bulletFontSize=17.5, spaceAfter=5)
Lt = ParagraphStyle("Lt", parent=L_, fontSize=15.5, leading=19.5, spaceAfter=0)
Lh = ParagraphStyle("Lh", parent=h1, fontSize=24, leading=30)
PW, PH = landscape(A4)
WID = PW - 2.4 * cm
PAGES = {}
plt.rcParams.update({"font.family": "DejaVu Sans"})


class Mark(Flowable):
    """Invisible anchor that stores its page number."""
    def __init__(self, name):
        super().__init__(); self.name = name; self.width = self.height = 0

    def wrap(self, *a):
        return 0, 0

    def draw(self):
        PAGES[self.name] = self.canv.getPageNumber()
        self.canv.bookmarkHorizontal(self.name, 0, 100)


def ref(x, md=False):
    """@name -> link to the page of that mark; #n -> stage n."""
    def f(k):
        name = k.group(1)
        t = (f"etapa {name[1:]}, " if re.fullmatch(r"e\d", name) else "") + f"pág. {PAGES.get(name, '?')}"
        return t if md else f'<a href="#{name}" color="blue"><u>{t}</u></a>'
    return re.sub(r"@(\w+)@", f, x)


def img(name, w, hmax=None):
    iw, ih = ImageReader(str(F / name)).getSize()
    h = w * ih / iw
    if hmax and h > hmax:
        w, h = hmax * iw / ih, hmax
    return Image(str(F / name), width=w, height=h)


def tab(rows, widths, st=s):
    d = [[Paragraph(("<b>%s</b>" if i == 0 else "%s") % ref(c), st) for c in r] for i, r in enumerate(rows)]
    t = Table(d, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#b0b8c4")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6eef7"))]))
    return t


def ul(items, num=False, st=li):
    return [Paragraph(ref(x), st, bulletText=f"{k + 1}." if num else "•") for k, x in enumerate(items)]


def hole(h):
    r = {"GND-": "riel TIERRA de abajo", "GND^": "riel TIERRA de arriba", "+6": "riel +6 V", "-6": "riel −6 V"}
    return f"<b>{pb.hn(h)}</b>" if h[1] in pb.ROW else f"{r[h[1]]} (col. {h[0] % 100})"


# ---------------------------------------------------------------- extra figures
def fig_strips():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.add_patch(Rectangle((-.2, -4.4), 14.4, 19.9, fc="#fbf8f1", ec="#999"))
    ax.add_patch(Rectangle((-.2, 4.75), 14.4, 1.5, fc="#e9e3d4", ec="none"))
    for x in range(1, 14):
        for y in list(range(5)) + list(range(7, 12)) + [-2.6, -3.6, 13.6, 14.6]:
            ax.plot(x, y, "s", ms=3.5, color="#b5ae9d")
        ax.text(x, -1.1, str(x), fontsize=8, ha="center", va="center")
    for r, y in pb.ROW.items():
        ax.text(-.8, y, r, fontsize=9, ha="center", va="center")
    for y, c in ((-2.6, "k"), (-3.6, pb.RED), (13.6, "k"), (14.6, pb.BLUE)):
        ax.add_patch(FancyBboxPatch((.7, y - .3), 12.6, .6, boxstyle="round,pad=0", fc="none", ec=c, lw=1.8))
    ax.add_patch(FancyBboxPatch((3.65, -.35), .7, 4.7, boxstyle="round,pad=0", fc="#2a9d3a44", ec="#2a9d3a", lw=2))
    ax.add_patch(FancyBboxPatch((8.65, 6.65), .7, 4.7, boxstyle="round,pad=0", fc="#e07b0044", ec="#e07b00", lw=2))
    for p, q, t, c in (((4.4, 2), (15.2, 1.5), "4a, 4b, 4c, 4d y 4e son el MISMO punto", "#1d6b4a"),
                       ((9.4, 9), (15.2, 9.5), "9f, 9g, 9h, 9i y 9j son el MISMO punto\n(distinto de 9a–9e)", "#a85a00"),
                       ((13.4, 5.5), (15.2, 5.5), "canal central: separa arriba de abajo.\nLos integrados van montados aquí", "#555"),
                       ((13.4, 14.1), (15.2, 14.1), "los rieles van a lo largo. En muchas protoboards\nestán partidos en la mitad: por eso los puentes B", pb.BLUE)):
        ax.annotate(t, p, q, fontsize=10, color=c, va="center", arrowprops=dict(arrowstyle="-|>", color=c))
    ax.set_xlim(-1.4, 29); ax.set_ylim(-4.8, 15.8); ax.axis("off")
    fig.savefig(F / "p2_filas.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_general():
    fig, ax = plt.subplots(figsize=(13.4, 6.6))

    def box(x, y, w, h, t, fc, fs=10):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=.05", fc=fc, ec="#333", lw=1.5))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, fontweight="bold")

    def line(pts, c, t=None, tp=None, ha="center"):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=2.4, solid_joinstyle="round")
        if t:
            ax.text(*tp, t, color=c, fontsize=9.5, ha=ha, va="center", fontweight="bold", bbox=dict(fc="white", ec="none", pad=1))
    box(0, 6.4, 3.6, 2.4, "GENERADOR\n10 kHz senoidal\n5.66 V pp\n(sin carga)", "#efe9dd")
    box(6.4, 6.4, 3.4, 2.4, "SENSOR\nP, S1 y S2", "#e2f1ea")
    box(12.4, 5.6, 8.2, 3.2, "PROTOBOARD 1\nU1 (TL084) y U3 (4070B)\n\nA → 3c     B → 6c     C → 9c", "#fbf8f1", 11)
    box(12.4, -.6, 8.2, 3.2, "PROTOBOARD 2\nU2 (TL084), M1 y RV1\n\nSalida Vo = 33f", "#fbf8f1", 11)
    box(24, 5.9, 4.6, 2.6, "FUENTE DOBLE\n+6 V   COM   −6 V\nlímite 50 mA", "#fbe3e3")
    box(24, -.4, 4.6, 2.6, "OSCILOSCOPIO y\nMULTÍMETRO:\nen los postes", "#e8e7f7")
    line([(3.7, 8.2), (6.3, 8.2)], pb.RED, "P-ini", (5, 8.5)); line([(3.7, 7), (6.3, 7)], "k", "P-fin", (5, 6.65))
    for y, c, t in ((8.3, pb.GREEN, "A"), (7.6, pb.ORANGE, "B"), (6.9, "k", "C")):
        line([(9.9, y), (12.3, y)], c, t, (11.1, y + .27))
    for y, c, t in ((8.2, pb.RED, "+6 V"), (7.2, "k", "COM"), (6.2, pb.BLUE, "−6 V")):
        line([(23.9, y), (20.7, y)], c, t, (22.3, y + .3))
    for x, c, t in ((13.2, pb.RED, "X1\n+6 V"), (14.9, "k", "X2\nTIERRA"), (16.6, pb.BLUE, "X3\n−6 V"), (17.9, pb.PURPLE, "X4: vd\n37c\na 3c"), (19.8, pb.RED2, "X5: SIGNO\n61c\na 45j")):
        line([(x, 5.5), (x, 2.7)], c, t, (x, 4.1))
    line([(20.7, 1.4), (23.9, 1.4)], "#12a150", "puntas", (22.3, 1.7)); line([(20.7, .3), (23.9, .3)], "k", "TIERRA", (22.3, -.05))
    ax.text(0, 4.9, "El primario NO se conecta a las protoboards.", fontsize=11.5, color=pb.RED, va="center")
    ax.text(0, 1.9, "Cómo sacar ±6 V (canales en modo independiente):\n1. Cada canal en 6.0 V y 50 mA.\n2. Une el − del canal 1 con el + del canal 2: es COM.\n"
            "3. El + del canal 1 es +6 V; el − del canal 2 es −6 V.\n4. El borne verde (tierra física) NO se usa.\n    Quita cualquier lámina que una ese borne\n    con un «−»: pondría el −6 V en corto.", fontsize=11, va="center", linespacing=1.5)
    ax.set_xlim(-.3, 29); ax.set_ylim(-1, 9.2); ax.axis("off")
    fig.savefig(F / "p2_general.png", dpi=190, bbox_inches="tight"); plt.close(fig)


def fig_points(name, off, ics, title):
    """Clean map of the measuring posts (no wires)."""
    fig, ax = plt.subplots(figsize=(13, 5.6))
    ax.add_patch(Rectangle((.2, -4.4), 63.6, 19.9, fc="#fbf8f1", ec="#999"))
    ax.add_patch(Rectangle((.2, 4.75), 63.6, 1.5, fc="#e9e3d4", ec="none"))
    for k, c, n in (("GND-", "k", "TIERRA"), ("GND^", "k", "TIERRA"), ("+6", pb.RED, "+6 V"), ("-6", pb.BLUE, "−6 V")):
        ax.plot([1, 63], [pb.RAIL[k]] * 2, color=c, lw=2.2)
        ax.text(64.3, pb.RAIL[k], n, color=c, fontsize=13, va="center", fontweight="bold")
    for u in ics:
        c, lab = pb.ICS[u]
        ax.add_patch(Rectangle((c - off - .4, 4.3), 6.8, 2.4, fc="#3a3a3a", ec="k"))
        ax.text(c - off + 3.1, 5.5, lab, color="white", fontsize=11, ha="center", va="center", fontweight="bold")
    for x in range(1, 64):
        for y in pb.ROW.values():
            ax.plot(x, y, "s", ms=1.6, color="#cfc9ba")
        if x % 5 == 0 or x == 1:
            ax.text(x, -1.2, str(x), fontsize=9.5, ha="center", va="center", color="#555")
    for r, y in pb.ROW.items():
        ax.text(-.6, y, r, fontsize=9.5, ha="center", va="center", color="#555")
    for _, n, h in pb.POST:
        if (h[0] > 100) != (off > 0):
            continue
        x, y = h[0] - off, pb.ROW[h[1]]
        c = "#111" if n == "TIERRA" else ("#c2185b" if n in ("Vo", "vr") else "#12a150")
        ax.plot(x, y, "^", ms=13, color=c, mec="white", zorder=9)
        dy = -1.9 if h[1] in "abcde" else (2.0 if h[1] in "fg" else 0)
        dx = 0 if dy else 2.6
        if n == "TIERRA":
            dx, dy = 0, -4.0
        if h[1] == "h":
            dx = 3.8
        ax.text(x + dx, y + dy, f"{n}\n{pb.hn(h)}", fontsize=12.5, color="white", fontweight="bold", ha="center", va="center", linespacing=1.0, zorder=8,
                bbox=dict(fc=c, ec="white", boxstyle="round,pad=.25"))
    ax.set_xlim(-1.2, 70); ax.set_ylim(-4.7, 15.8); ax.axis("off")
    fig.savefig(F / name, dpi=190, bbox_inches="tight"); plt.close(fig)


fig_strips(); fig_general()
fig_points("p2_puntos1.png", 0, ("U1", "U3"), "")
fig_points("p2_puntos2.png", 100, ("U2",), "")


def rows_for(n):
    L = [(i, a_, b_, m) for st, i, a_, b_, _, m in pb.W if st == n]
    C = [(r, v, hole(a_), hole(b_), {"dio": "ánodo → <b>franja</b>", "elco": "<b>pata larga (+)</b> → franja (−)"}.get(k, ""))
         for st, r, v, a_, b_, k in pb.C2T if st == n]
    ic = {1: ("U1", "TL084"), 4: ("U3", "4070B"), 5: ("U2", "TL084")}.get(n)
    if ic:
        c = pb.ICS[ic[0]][0] % 100
        C.insert(0, (ic[0], ic[1], f"pin 1 en <b>{c}e</b>", f"pin 14 en <b>{c}f</b>", "muesca a la izquierda"))
    if n == 6:
        C.append(("RV1", "200k", "pata 3 en <b>44e</b>", "patas 2 y 1 en <b>45e</b> y <b>46e</b>", "en ≈ 80 kΩ entre 2 y 3"))
    if n == 7:
        C.append(("M1", "2N7000", "S <b>36h</b>, G <b>38h</b>", "D <b>40h</b>", "cara plana hacia la fila a"))
    P = [(name, hole(h)) for st, name, h in pb.POST if st == n]
    X = [(f"sensor {name}", hole(h)) for st, name, h, _, _ in pb.EXT if st == n]
    return C, L, P, X


def end(h, i):
    """Cables between boards: show which board each end is on."""
    return hole(h) if i[0] != "X" else f"{hole(h)} de la proto {1 + (h[0] > 100)}"


def story_():
    st = []
    total = sum(math.dist(pb.xy(a), pb.xy(b_)) * .254 + 2.5 for _, i, a, b_, *_ in pb.W if i[0] != "X") / 100
    st += [Paragraph("Armar el circuito acondicionador del LVDT en dos protoboards", h1),
           Paragraph("<b>Protoboard 1:</b> U1 (TL084) y U3 (4070B). <b>Protoboard 2:</b> U2 (TL084), M1 y el trimmer. Entre ellas solo pasan dos señales, vd y SIGNO. "
                     "Así cada protoboard se prueba sola y se sabe en cuál está el daño.", b),
           Paragraph("El circuito es el mismo (mismas piezas y valores). Cambia dónde va cada cosa: las resistencias quedan acostadas y separadas, y cada señal tiene un "
                     "<b>poste de medida</b> (triángulo verde en los dibujos) para enganchar la punta o el caimán sin tocar nada más.", b),
           Paragraph("Dónde está cada cosa", h2),
           tab([["Parte", "Página"], ["Qué se revisó y qué estaba mal en la guía anterior", "@rev@"], ["Revisar las piezas antes de volver a usarlas", "@reuse@"],
                ["Cómo se lee la protoboard, postes, conexión general y pines", "@leer@"],
                ["<b>Protoboard 1:</b> etapas 1 a 4", "@e1@"], ["<b>Protoboard 2:</b> etapas 5 a 7", "@e5@"], ["Unir las dos (etapa 8) y las dos protoboards completas", "@e8@"],
                ["<b>Guía de laboratorio</b>, letra grande para el celular", "@lab@"], ["Esquemas a página completa", "@esq@"]], [13 * cm, 6 * cm], m_),
           Paragraph("Orden de trabajo", h2)]
    st += ul(["Desarma y <b>revisa las piezas</b> (@reuse@).", "Arma cada etapa y haz su prueba. <b>No pases a la siguiente hasta que salga bien</b>: anota lo medido en la tabla.",
              "Apaga la fuente cada vez que pongas o quites algo.", "Une las dos protoboards solo cuando cada una funcione por separado."], True)
    st += [PageBreak(), Paragraph("Piezas", h1),
           tab([["Pieza", "Cant.", "Cómo reconocerla"],
                ["10k (R1, R3, R5, R6, R7, R10, R12, RX1, R15, R16, R18, R19, R20, R21)", "14", "marrón, negro, negro, rojo, marrón"],
                ["39k (R2, R4) / 20k (R17) / 47k (RF)", "2 / 1 / 1", "naranja, blanco, negro, rojo / rojo, negro, negro, rojo / amarillo, violeta, negro, rojo (y marrón)"],
                ["1k (RG) / <b>10M (R11, R13)</b>", "1 / 2", "marrón, negro, negro, marrón, marrón / marrón, negro, negro, <b>verde</b>, marrón"],
                ["Cerámicos 100 nF (C1 a C6) / poliéster 100 nF (CX1, CF)", "6 / 2", "lenteja marcada 104 / cajita amarilla"],
                ["Electrolíticos 10 µF (CE1 a CE4)", "4", "pata larga = +; la franja marca el −. Son dos más que antes; ya los compraron"],
                ["U1 y U2 TL084 / U3 4070B / M1 2N7000 / D4 y D5 1N4148 / RV1 200k", "2 / 1 / 1 / 2 / 1", "14 patas / 14 patas / 3 patas / franja negra = cátodo / marcado 204"],
                ["Protoboards de 830 puntos", "2", "63 columnas"],
                [f"Alambre para {sum(1 for w in pb.W if w[1][0] != 'X')} puentes, 5 cables entre protoboards y {len(pb.POST)} postes", "—",
                 f"≈ {math.ceil(total + 1.0 + .04 * len(pb.POST))} m por cálculo. Compraron 3 m: revisa cuánto sobra"]],
               [12.2 * cm, 3.2 * cm, WID - 15.4 * cm], m_), PageBreak()]
    # review
    st += [Mark("rev"), Paragraph("Qué se revisó y qué estaba mal en la guía anterior", h1)]
    for k, x in REVISION:
        st += [Paragraph(k, h2)] + ul(x, st=li)
    st += [PageBreak(), Mark("reuse"), Paragraph("Revisar las piezas antes de volver a usarlas", h1),
           Paragraph("Con fuente y generador desconectados. Una pieza dañada en el primer montaje haría fallar también el nuevo.", b),
           tab([["Pieza", "Cómo se revisa", "Debe dar"]] + REUSE, [4.6 * cm, 13 * cm, WID - 17.6 * cm], m_), PageBreak()]
    st += [Mark("leer"), Paragraph("Cómo se lee la protoboard", h1), img("p2_filas.png", WID * .84, 8.2 * cm)]
    st += ul(["Fila <b>a abajo</b> y columna 1 a la izquierda, en las dos protoboards. <b>«13c»</b> = columna 13, fila c.",
              "Rieles: abajo <b>+6 V</b> (afuera) y <b>TIERRA</b> (adentro); arriba <b>−6 V</b> (afuera) y <b>TIERRA</b> (adentro). Ponles etiqueta: los colores impresos no importan.",
              "En los rieles la columna es aproximada: usa el hueco más cercano de <b>esa misma línea</b>. Los puentes B deben quedar con una punta a cada lado del corte del riel. En las filas a–j debe ser <b>exacta</b>.",
              "<b>Postes de medida</b> (triángulo): pela unos 2.5 cm de alambre rígido, mete una punta en el hueco y dobla la otra en forma de aro. Verde = señal; negro = TIERRA. Las columnas vecinas están libres para que nada se toque.",
              "<b>Dibujos:</b> lo nuevo de cada etapa va a color; lo ya puesto, desteñido. Los alambres son aislados y pueden cruzarse; las patas descubiertas no.",
              "La misma columna cambia de señal entre la mitad de abajo (a–e) y la de arriba (f–j): fíjate siempre en la letra."])
    st += [PageBreak(), Paragraph("Conexión general", h1), img("p2_general.png", WID, 14 * cm),
           Paragraph("Pon la protoboard 2 debajo de la 1. Todas las pinzas del osciloscopio van a TIERRA, nunca a P-ini. x es positivo hacia S1.", b),
           PageBreak(), Paragraph("Pines de los componentes", h1), img("pinout.png", WID, 16.2 * cm), PageBreak()]
    # stages
    for n, title, proto, boards, sch, notes, test, fail in STAGES:
        st.append(Mark(f"e{n}"))
        for k, f in enumerate(boards):
            extra = "" if len(boards) == 1 else (" (parte izquierda)" if k == 0 else " (parte derecha)")
            st += [Paragraph(f"Etapa {n}. {title}{extra} — {proto}", h1), img(f, WID, (13.0 if k == 0 else 15.2) * cm)]
            if k == 0:
                st += [Spacer(1, 3)] + ul(notes, st=li2)
            st.append(PageBreak())
        C, L, P, X = rows_for(n)
        hd = lambda x: Paragraph(f"Etapa {n}. {title}: {x} — {proto}", h1)
        left, right = [], []
        if C:
            left += [tab([["Pieza", "Valor", "Un extremo", "Otro extremo", "Nota"]] + [list(c) for c in C], [1.6 * cm, 1.8 * cm, 3.4 * cm, 3.4 * cm, 3.2 * cm], sm), Spacer(1, 6)]
        if P or X:
            left.append(tab([["Postes y cables", "Hueco"]] + [["poste <b>" + x[0] + "</b>", x[1]] for x in P] + [["cable del <b>" + x[0] + "</b>", x[1]] for x in X], [6.8 * cm, 6.6 * cm], sm))
        if L:
            right.append(tab([["Alambre", "Desde", "Hasta", "Qué une"]] + [[l[0], end(l[1], l[0]), end(l[2], l[0]), l[3]] for l in L], [1.95 * cm, 3.4 * cm, 3.4 * cm, WID - 22.95 * cm], sm))
        if not left:
            left, right = right, []
        tb = Table([[left, right]], colWidths=[13.7 * cm, WID - 13.7 * cm])
        tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
        st += [hd("lista de huecos"), tb, PageBreak(), hd("prueba"), Mark(f"t{n}")]
        tt = tab([["Qué medir (negro del multímetro o pinza en TIERRA)", "Debe dar", "Medido"]] + [[a, c, ""] for a, c in test], [13.2 * cm, 7.6 * cm, WID - 20.8 * cm], m_)
        st += [tt, Paragraph("Si no sale", h2)] + ul(fail, st=li2)
        if sch:
            st += [Spacer(1, 4), img(sch, WID, max(5, 13.4 - .66 * len(test) - .62 * len(fail)) * cm)]
        st.append(PageBreak())
    st += [Mark("comp"), Paragraph("Protoboard 1 completa", h1), img("p2_completa1.png", WID, 14.5 * cm), Paragraph("Solo para comparar al final.", b), PageBreak(),
           Paragraph("Protoboard 2 completa", h1), img("p2_completa2.png", WID, 14.5 * cm), Paragraph("Solo para comparar al final.", b)]
    for k, (name, tt, blocks) in enumerate(LAB):
        st += [PageBreak()] + ([Mark("lab")] if k == 0 else []) + [Mark(name), Paragraph("Laboratorio " + tt, Lh)]
        for bl in blocks:
            if bl[0] == "t":
                w = bl[2]
                st += [Spacer(1, 4), tab(bl[1], [WID * x / sum(w) for x in w], Lt if len(bl) < 4 else ParagraphStyle("z", parent=Lt, fontSize=bl[3], leading=bl[3] * 1.25)), Spacer(1, 8)]
            elif bl[0] == "i":
                st += [img(bl[1], WID, 13.6 * cm), Spacer(1, 6), Paragraph(bl[2], L_)]
            elif bl[0] == "p":
                st.append(Paragraph(ref(bl[1]), L_))
            else:
                st += [Paragraph(ref(x), Li, bulletText=f"{i + 1}." if bl[0] == "n" else "•") for i, x in enumerate(bl[1])]
    for k, (f_, t_) in enumerate((("armado_1_entrada.png", "etapa 2 (protoboard 1)"), ("armado_2_fase.png", "etapas 3 y 4 (protoboard 1; RG va en la 2)"),
                                  ("armado_3_rectificador.png", "etapa 6 (protoboard 2)"), ("armado_4_salida.png", "etapa 7 (protoboard 2)"))):
        st += [PageBreak()] + ([Mark("esq")] if k == 0 else []) + [Paragraph(f"Esquema: {t_}", h1), img(f_, WID, 15.4 * cm),
               Paragraph("Rojo: número de pin. Azul: señal que va a otra parte (mismo nombre = mismo punto). Entre paréntesis, el hueco del poste. Punto negro: unión.", s)]
    return st


def foot(c, d):
    c.saveState(); c.setFont("Ar", 8); c.setFillColor(colors.grey)
    c.drawString(1.2 * cm, .65 * cm, "1. Armar el circuito acondicionador del LVDT (dos protoboards)"); c.drawRightString(PW - 1.2 * cm, .65 * cm, f"Página {d.page}")
    c.restoreState()


out = os.environ.get("OUT_PDF", str(HERE / "1_armar_el_circuito.pdf"))
for _ in range(2):
    SimpleDocTemplate(out, pagesize=landscape(A4), leftMargin=1.2 * cm, rightMargin=1.2 * cm, topMargin=.9 * cm, bottomMargin=1.1 * cm,
                      title="Armar el circuito acondicionador del LVDT").build(story_(), onFirstPage=foot, onLaterPages=foot)

# ---------------------------------------------------------------- markdown companion
cl = lambda x: ref(x, True).replace("<b>", "**").replace("</b>", "**").replace("<br/>", "; ")
row = lambda r: "| " + " | ".join(cl(c) for c in r) + " |"
m = ["# Armar el circuito acondicionador del LVDT en dos protoboards", "", "Versión en texto de `1_armar_el_circuito.pdf`. Los dibujos están en `figuras/`.", "",
     "Fila a abajo y columna 1 a la izquierda. Rieles: abajo +6 V (afuera) y TIERRA (adentro); arriba −6 V (afuera) y TIERRA (adentro). En los rieles la columna es aproximada: usa el hueco más cercano de esa misma línea. Los puentes B deben quedar uno a cada lado del corte del riel. La fuente va a los rieles de la protoboard 1 (columna 63 o la más cercana).", ""]
for k, x in REVISION:
    m += [f"## {k}", ""] + ["- " + cl(y) for y in x] + [""]
m += ["## Revisar las piezas", "", "| Pieza | Cómo se revisa | Debe dar |", "|---|---|---|"] + [row(r) for r in REUSE] + [""]
for n, title, proto, boards, sch, notes, test, fail in STAGES:
    C, L, P, X = rows_for(n)
    m += [f"## Etapa {n}. {title} ({proto})", ""] + [f"![](figuras/{f})" for f in boards] + ([f"![](figuras/{sch})"] if sch else []) + [""] + ["- " + cl(x) for x in notes] + [""]
    if C:
        m += ["| Pieza | Valor | Un extremo | Otro extremo | Nota |", "|---|---|---|---|---|"] + [row(c) for c in C] + [""]
    if L:
        m += ["| Alambre | Desde | Hasta | Qué une |", "|---|---|---|---|"] + [row((l[0], end(l[1], l[0]), end(l[2], l[0]), l[3])) for l in L] + [""]
    if P or X:
        m += ["| Poste o cable | Hueco |", "|---|---|"] + [row(("poste " + x[0], x[1])) for x in P] + [row(("cable del " + x[0], x[1])) for x in X] + [""]
    m += ["| Qué medir | Debe dar | Medido |", "|---|---|---|"] + [row((a, c, "")) for a, c in test] + ["", "**Si no sale**", ""] + ["- " + cl(x) for x in fail] + [""]
m += ["# Guía de laboratorio", ""]
for name, tt, blocks in LAB:
    m += [f"## {tt}", ""]
    for bl in blocks:
        if bl[0] == "t":
            m += [row(bl[1][0]), "|" + "---|" * len(bl[1][0])] + [row(r) for r in bl[1][1:]] + [""]
        elif bl[0] == "i":
            m += [f"![](figuras/{bl[1]})", "", cl(bl[2]), ""]
        elif bl[0] == "p":
            m += [cl(bl[1]), ""]
        else:
            m += [f"{i + 1}. {cl(x)}" if bl[0] == "n" else f"- {cl(x)}" for i, x in enumerate(bl[1])] + [""]
(HERE / "1_armar_el_circuito.md").write_text("\n".join(m), encoding="utf-8")
print("ok", PAGES)
