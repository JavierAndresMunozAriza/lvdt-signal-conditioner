"""Assembly figures: component pinouts and breadboard placement plan.

Usage: python figuras_montaje.py <output_dir>
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle, Polygon

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
RED, BLUE, GRN, GRY = "#c0392b", "#1f5fa8", "#1d6b4a", "#555555"


def dip14(ax, x0, y0, title, labels, colors):
    """14-pin DIP seen from above, notch on the left. labels[i] = label of pin i+1."""
    w, h = 7.6, 2.4
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.02", fc="#2b2b2b", ec="black"))
    ax.add_patch(Circle((x0, y0 + h / 2), 0.32, fc="white", ec="black"))
    ax.text(x0 + w / 2, y0 + h / 2, title, color="white", ha="center", va="center", fontsize=11, fontweight="bold")
    for i in range(7):
        xb = x0 + 0.55 + i * 1.08
        # bottom row pins 1..7 (left to right), top row pins 14..8
        for pin, yp, ytxt, va in ((i + 1, y0 - 0.35, y0 - 0.75, "top"), (14 - i, y0 + h, y0 + h + 0.75, "bottom")):
            ax.add_patch(Rectangle((xb - 0.18, yp), 0.36, 0.35, fc="#c8c8c8", ec="black", lw=0.6))
            ax.text(xb, yp + 0.17, str(pin), ha="center", va="center", fontsize=6.5)
            ax.text(xb, ytxt, labels[pin - 1], ha="center", va=va, fontsize=7.2, color=colors[pin - 1],
                    rotation=90)


# ------------------------------------------------------------------ pinouts
fig, ax = plt.subplots(figsize=(10.5, 8.2))
tl_lab = ["1 SAL A", "2 −IN A", "3 +IN A", "4 +6 V", "5 +IN B", "6 −IN B", "7 SAL B",
          "8 SAL C", "9 −IN C", "10 +IN C", "11 −6 V", "12 +IN D", "13 −IN D", "14 SAL D"]
tl_col = ["black"] * 14
tl_col[3], tl_col[10] = RED, BLUE
dip14(ax, 0.5, 9.0, "TL084", [l.split(" ", 1)[1] for l in tl_lab], tl_col)
cd_lab = ["A1", "B1", "Y1", "Y2", "A2", "B2", "VSS −6 V", "A3", "B3", "Y3", "Y4", "A4", "B4", "VDD +6 V"]
cd_col = ["black"] * 14
cd_col[6], cd_col[13] = BLUE, RED
dip14(ax, 0.5, 3.4, "CD4070 (4070B)", cd_lab, cd_col)
ax.text(4.3, 13.6, "Vista desde arriba: muesca o punto a la izquierda; pin 1 abajo a la izquierda", ha="center", fontsize=9)
ax.text(4.3, 1.2, "Y1 = A1 XOR B1, Y2 = A2 XOR B2, etc.", ha="center", fontsize=8.5)
# 2N7000
xm, ym = 10.4, 10.6
ax.add_patch(Polygon([(xm - 1.0, ym), (xm + 1.0, ym), (xm + 1.0, ym + 1.2), (xm - 1.0, ym + 1.2)], fc="#2b2b2b"))
ax.add_patch(matplotlib.patches.Wedge((xm, ym + 1.2), 1.0, 0, 180, fc="#2b2b2b"))
ax.text(xm, ym + 0.9, "2N7000", color="white", ha="center", fontsize=9, fontweight="bold")
for k, (lab, dx) in enumerate((("1 S\nfuente", -0.6), ("2 G\ncompuerta", 0.0), ("3 D\ndrenador", 0.6))):
    ax.plot([xm + dx, xm + dx], [ym, ym - 1.3], color="#999", lw=3)
    ax.text(xm + dx * 1.9, ym - 1.45, lab, ha="center", va="top", fontsize=7.5)
ax.text(xm, ym + 2.5, "Cara plana hacia ti,\npatas hacia abajo", ha="center", fontsize=8)
ax.text(xm, ym - 2.6, "Hoja de datos onsemi NDS7002A/D;\ncomprobar con el multímetro", ha="center", fontsize=7.5, color=GRY)
# 1N4148
yd = 6.9
ax.plot([9.0, 12.0], [yd, yd], color="#999", lw=2)
ax.add_patch(Rectangle((9.9, yd - 0.25), 1.2, 0.5, fc="#e8a33c", ec="black"))
ax.add_patch(Rectangle((10.85, yd - 0.25), 0.18, 0.5, fc="black"))
ax.text(9.2, yd + 0.45, "ánodo", ha="center", fontsize=8)
ax.text(11.8, yd + 0.45, "cátodo\n(lado de la franja)", ha="center", fontsize=8)
ax.text(10.5, yd - 0.9, "1N4148", ha="center", fontsize=9, fontweight="bold")
# trimmer 3296
yt = 3.3
ax.add_patch(Rectangle((9.6, yt), 1.8, 1.6, fc="#3a62a8", ec="black"))
ax.add_patch(Circle((10.85, yt + 1.15), 0.25, fc="#d4af37", ec="black"))
for k, dx in enumerate((-0.6, 0.0, 0.6)):
    ax.plot([10.5 + dx, 10.5 + dx], [yt, yt - 0.8], color="#999", lw=3)
    ax.text(10.5 + dx * 1.9, yt - 0.95,("1\nextremo", "2\ncursor", "3\nextremo")[k], ha="center", va="top", fontsize=7.5)
ax.text(10.5, yt + 2.1, "Trimmer 3296 (200 kΩ)\nse usa entre el pin 2 y el 3", ha="center", fontsize=8)
# electrolytic
ax.add_patch(Rectangle((12.6, 3.6), 0.9, 1.5, fc="#1f3b70", ec="black"))
ax.add_patch(Rectangle((13.3, 3.6), 0.2, 1.5, fc="#cccccc"))
ax.plot([12.85, 12.85], [3.6, 2.6], color="#999", lw=2); ax.plot([13.25, 13.25], [3.6, 2.9], color="#999", lw=2)
ax.text(12.85, 2.45, "+\n(larga)", ha="center", va="top", fontsize=7.5)
ax.text(13.35, 2.75, "−\n(franja)", ha="center", va="top", fontsize=7.5)
ax.text(13.05, 5.4, "10 µF", ha="center", fontsize=8)
ax.set_xlim(-0.2, 14.4); ax.set_ylim(0.6, 14.2); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT / "pinout.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ breadboard plan
fig, ax = plt.subplots(figsize=(11, 5.6))
X0, X1 = 0, 63
rails = [(10.6, "+6 V", RED), (10.0, "tierra (GND = C)", "black"), (0.4, "tierra (GND = C)", "black"), (-0.2, "−6 V", BLUE)]
ax.add_patch(Rectangle((X0 - 1, -1.0), X1 - X0 + 2, 12.4, fc="#f4f1ea", ec="#999"))
for y, lab, c in rails:
    ax.plot([X0, X1], [y, y], color=c, lw=2)
    ax.text(X1 + 1.3, y, lab, va="center", fontsize=8.5, color=c)
ax.add_patch(Rectangle((X0, 5.05), X1 - X0, 0.3, fc="#d9d4c7", ec="none"))
ax.text(X0 + 0.5, 5.2, "canal central", fontsize=7, va="center", color=GRY)
for x in range(X0, X1 + 1):
    for y in (1.4, 2.1, 2.8, 3.5, 4.2, 6.2, 6.9, 7.6, 8.3, 9.0):
        ax.plot(x, y, "s", ms=1.6, color="#bbb")


def chip(x, label, sub):
    ax.add_patch(Rectangle((x, 4.25), 10, 1.95, fc="#2b2b2b", ec="black"))
    ax.add_patch(Circle((x, 5.2), 0.3, fc="white"))
    ax.text(x + 5, 5.45, label, color="white", ha="center", fontsize=10, fontweight="bold")
    ax.text(x + 5, 4.75, sub, color="#ddd", ha="center", fontsize=7)
    ax.text(x + 0.3, 3.75, "pin 1", fontsize=7)


chip(6, "U1  TL084", "entrada y comparadores")
chip(25, "U3  CD4070", "XOR y buffer")
chip(44, "U2  TL084", "rectificador y ±1")
ax.text(1.5, 7.8, "Entrada\nA, B, C\n(sensor)", ha="center", fontsize=8.5, color=GRN)
ax.text(18.5, 2.3, "R10–R13\n(comparadores)", ha="center", fontsize=7.5, color=GRY)
ax.text(37, 7.9, "RX1, CX1, RG\nM1 (2N7000)", ha="center", fontsize=7.5, color=GRY)
ax.text(56, 2.3, "R15–R21, D4, D5\nRF, RV1, CF", ha="center", fontsize=7.5, color=GRY)
ax.text(61.5, 7.8, "Salida\nVo", ha="center", fontsize=8.5, color=GRN)
ax.text(31.5, 12.0, "Fuente doble: +6 V al riel rojo, −6 V al riel azul, COM a los dos rieles de tierra; "
        "un electrolítico de 10 µF en cada riel", ha="center", fontsize=8)
ax.set_xlim(-2, 72); ax.set_ylim(-1.4, 12.6); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT / "protoboard.png", dpi=200, bbox_inches="tight")
print("ok")
