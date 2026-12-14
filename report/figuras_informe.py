"""Color figures (Okabe-Ito colorblind-safe palette) and numeric macros for the final IEEE report.

Inputs (all produced earlier, nothing typed by hand):
  ../data/sensor/exp4_secundarios.csv                          sensor sweep, setup B
  ../simulation/conditioner/resultados.csv, nulo.log           LTspice results (simular.py, nulo.py)
  ../data/conditioner/acondicionador_lab.csv                   conditioner measured in the lab
Runs LTspice twice (x = +10 mm and x = -10 mm) to get the waveforms.

Usage:
  python figuras_informe.py                 -> figuras/fig_*.pdf (Spanish labels) and datos.tex
  python figuras_informe.py --en DIR        -> DIR/fig_*.png with English labels (README figures)
"""
import csv
import os
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SIM = REPO / "simulation" / "conditioner"
MEAS = REPO / "data" / "sensor"
LAB = REPO / "data" / "conditioner" / "acondicionador_lab.csv"
# --en DIR: English labels and PNG files for the README; datos.tex is not written
ENGLISH = "--en" in sys.argv
FIG = Path(sys.argv[sys.argv.index("--en") + 1]).resolve() if ENGLISH else HERE / "figuras"
EXT = ".png" if ENGLISH else ".pdf"
FIG.mkdir(parents=True, exist_ok=True)
EN = {'ajuste': 'fit', 'Posición del núcleo $x$ [mm]': 'Core position $x$ [mm]', 'Tensión [mV pp]': 'Voltage [mV pp]', 'ideal (datos del sensor escalados)': 'ideal (scaled sensor data)', 'LTspice, núcleo medido': 'LTspice, measured core', 'núcleo medido': 'measured core', 'núcleo 2× mejor': 'core 2× better', 'núcleo 0.6×': 'core 0.6×', 'medido en el laboratorio': 'measured in the lab', 'Salida $V_o$ [V]': 'Output $V_o$ [V]', 'ideal (sin residuo)': 'ideal (no residual)', 'residuo en cuadratura': 'quadrature residual', 'mV pico': 'mV peak', '$x$ respecto al nulo [mm]': '$x$ from the null [mm]', 'SIGNO': 'SIGN', 'Diferencial': 'Differential', 'Sumador': 'Summer', 'Rectificador': 'Rectifier', 'Comparadores': 'Comparators', 'Ganancia': 'Gain'}


def T(text):
    """Figure text in the report language (Spanish) or in English with --en."""
    if not ENGLISH:
        return text
    for es in sorted(EN, key=len, reverse=True):
        text = text.replace(es, EN[es])
    return text


def save(fig, name):
    fig.savefig(FIG / (name + EXT), dpi=200)
    plt.close(fig)

sys.path.insert(0, str(SIM))
from ltraw import read_raw  # noqa: E402

# LTspice executable: default Windows install path, or the LTSPICE environment variable
LTSPICE = Path(os.environ.get("LTSPICE", Path.home() / "AppData/Local/Programs/ADI/LTspice/LTspice.exe"))
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.edgecolor": "black", "axes.linewidth": 0.6, "lines.linewidth": 1.0, "grid.color": "0.8",
    "grid.linewidth": 0.4, "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})
W1 = 3.45   # one IEEE column [in]
# Okabe-Ito palette (colorblind safe); line style and markers also differ between series
BLUE, RED, GREEN, PURPLE = "#0072B2", "#D55E00", "#009E73", "#CC79A7"
MACROS = {}


def macro(name, value):
    """Store a number for LaTeX; a leading sign becomes a math sign (proper minus in text)."""
    if value[:1] in "+-":
        value = r"\ensuremath{" + value[0] + "}" + value[1:]
    MACROS[name] = value


def rows(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8")))


# ---------------------------------------------------------------- sensor (case 3, setup B)
def fig_sensor():
    r = rows(MEAS / "exp4_secundarios.csv")
    x = np.array([float(a["x_m"]) * 1e3 for a in r])
    ac = np.array([float(a["VAC_Vpp"]) for a in r]) * 1e3
    bc = np.array([float(a["VBC_Vpp"]) for a in r]) * 1e3
    d = ac - bc
    o = np.argsort(x)
    x, ac, bc, d = x[o], ac[o], bc[o], d[o]
    p = np.polyfit(x, d, 1)
    # null: linear interpolation of the zero crossing of A-C minus B-C
    k = np.where(np.diff(np.sign(d)) != 0)[0][0]
    x0 = x[k] - d[k] * (x[k + 1] - x[k]) / (d[k + 1] - d[k])
    fig, ax = plt.subplots(figsize=(W1, 2.5))
    ax.plot(x, ac, "-o", color=BLUE, ms=3, mfc=BLUE, label=r"$V_{AC}$ (S1)")
    ax.plot(x, bc, "--s", color=RED, ms=3, mfc="white", label=r"$V_{BC}$ (S2)")
    ax.plot(x, d, "-^", color=GREEN, ms=3, mfc=GREEN, label=r"$V_{AC}-V_{BC}$")
    ax.plot(x, np.polyval(p, x), ":", color="black", lw=0.8, label=T(f"ajuste: {p[0]:.1f} mV pp/mm"))
    ax.axhline(0, color="black", lw=0.5)
    ax.set(xlabel=T("Posición del núcleo $x$ [mm]"), ylabel=T("Tensión [mV pp]"))
    ax.grid(True); ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    save(fig, "fig_sensor_secundarios")
    i10, im10 = list(x).index(10.0), list(x).index(-10.0)
    macro("SensSlope", f"{p[0]:.1f}")
    macro("SensNullB", f"{x0:.1f}")
    macro("SensDiffPos", f"{d[i10]:.0f}")
    macro("SensDiffNeg", f"{d[im10]:.0f}")
    macro("SensAsym", f"{(1 - abs(d[im10]) / d[i10]) * 100:.0f}")
    s = ac + bc
    macro("SensSumMin", f"{s.min():.0f}"); macro("SensSumMax", f"{s.max():.0f}")
    return x, ac, bc


# ---------------------------------------------------------------- conditioner: LTspice vs lab
def fig_vo(xs, ac, bc):
    r = rows(SIM / "resultados.csv")
    lab = {a["magnitud"]: a for a in rows(LAB)}
    cases = []
    for c in dict.fromkeys(a["case"] for a in r):
        pts = sorted((float(a["x_mm"]), float(a["vout_V"])) for a in r if a["case"] == c)
        rf = int(next(a["Rf_ohm"] for a in r if a["case"] == c))
        cases.append((c, rf, np.array(pts)))
    name, rf, pts = cases[0]          # measured core
    fig, ax = plt.subplots(figsize=(W1, 2.45))
    i10 = list(xs).index(10.0)
    ideal = 2.5 * (ac - bc) / (ac[i10] - bc[i10])
    ax.plot(xs, ideal, ":", color="black", lw=0.9, label=T("ideal (datos del sensor escalados)"))
    ax.plot(pts[:, 0], pts[:, 1], "-o", color=BLUE, ms=3, label=T("LTspice, núcleo medido"))
    for (c, _, p), st, col in zip(cases[1:], ("--", "-."), (GREEN, PURPLE)):
        ax.plot(p[:, 0], p[:, 1], st, color=col, lw=0.9, label=T(f"LTspice, {c}"))
    pos, neg, zc = lab["Vo maximo positivo"], lab["Vo extremo negativo"], lab["cruce por cero de Vo"]
    for a, mk in ((pos, "D"), (neg, "D")):
        lo, hi = float(a["valor_min"]), float(a["valor_max"])
        ax.errorbar(float(a["x_mm"]), (lo + hi) / 2, yerr=(hi - lo) / 2, fmt=mk, ms=4, mfc="white",
                    mec=RED, ecolor=RED, capsize=2.5, lw=0.9)
    ax.plot(float(zc["x_mm"]), 0, "D", ms=4, mfc="white", mec=RED, label=T("medido en el laboratorio"))
    ax.axhline(0, color="black", lw=0.5); ax.axvline(0, color="black", lw=0.5)
    ax.set(xlabel=T("Posición del núcleo $x$ [mm]"), ylabel=T("Salida $V_o$ [V]"), xlim=(-11.5, 11.5))
    ax.grid(True); ax.legend(loc="upper left", fontsize=6.3)
    save(fig, "fig_vo_vs_x")
    v = dict((round(a, 1), b) for a, b in pts)
    macro("SimRf", f"{rf / 1e3:.1f}")
    macro("SimVoPos", f"{v[10.0]:.2f}"); macro("SimVoNeg", f"{v[-10.0]:.2f}")
    macro("SimVoZero", f"{v[0.0]:.2f}")
    # zero crossing of the simulated curve
    k = next(i for i in range(len(pts) - 1) if pts[i, 1] < 0 <= pts[i + 1, 1])
    xz = pts[k, 0] - pts[k, 1] * (pts[k + 1, 0] - pts[k, 0]) / (pts[k + 1, 1] - pts[k, 1])
    macro("SimZero", f"{xz:.1f}")
    # slope of the simulated curve between 0 and +10 mm, and its extrapolation to +10.5 mm
    macro("SimSlope", f"{(v[10.0] - v[-10.0]) / 20:.2f}")      # mean slope from -10 to +10 mm
    s_end = (v[10.0] - v[8.0]) / 2
    macro("SimSlopeEnd", f"{s_end:.2f}")
    macro("SimVoTenHalf", f"{v[10.0] + 0.5 * s_end:.2f}")
    err = max(abs(b - 2.5 * (a2 - b2) / (ac[i10] - bc[i10])) for (x, b), a2, b2 in
              zip(sorted(pts.tolist()), ac, bc))
    macro("SimMaxDev", f"{err * 1e3:.0f}")
    rip = max(float(a["ripple_mVpp"]) for a in r if a["case"] == name)
    sel = sorted(((float(a["x_mm"]), float(a["vout_V"]), float(a["ripple_mVpp"])) for a in r if a["case"] == name),
                 reverse=True)
    sgn = lambda v: f"{v:+.0f}".replace("-", "$-$").replace("+0", "0") if abs(v) > 0 else "0"
    macro("SimTabX", " & ".join(sgn(x) for x, _, _ in sel))
    macro("SimTabVo", " & ".join(f"{v:.2f}".replace("-", "$-$") for _, v, _ in sel))
    macro("SimTabRip", " & ".join(f"{q:.1f}" for _, _, q in sel))
    macro("SimRipple", f"{rip:.1f}")
    for c, rfc, _ in cases:
        tag = {"núcleo medido": "A", "núcleo 2× mejor": "B", "núcleo 0.6×": "C"}[c]
        macro(f"SimRf{tag}", f"{rfc / 1e3:.1f}")
    rv1 = float(lab["RV1 ajustado"]["valor_min"])
    macro("LabRVone", f"{rv1:.2f}")
    macro("LabRfTotal", f"{47 + rv1:.2f}")
    macro("LabRfDiff", f"{(47e3 + rv1 * 1e3 - rf) / rf * 100:.1f}")
    macro("LabGR", f"{(47 + rv1) / 20:.2f}")
    macro("SimGR", f"{rf / 20e3:.2f}")


# ---------------------------------------------------------------- null behaviour (nulo.log)
def fig_nulo():
    txt = (SIM / "nulo.log").read_bytes()
    txt = txt.decode("utf-16-le", errors="ignore") if b"\x00" in txt[:50] else txt.decode("latin-1")
    blk = re.search(r"Measurement: vavg\s*\n(.*?)(?:\n\s*\n|\Z)", txt, re.S).group(1)
    vals = [float(re.split(r"\s+", ln.strip())[1]) for ln in blk.splitlines()[1:] if ln.strip()[:1].isdigit()]
    xs = [-1.0, -0.5, -0.25, -0.1, 0.0, 0.1, 0.25, 0.5, 1.0]       # same as nulo.py
    n = len(xs)
    fig, ax = plt.subplots(figsize=(W1, 2.1))
    sl, g1 = 0.0175, 3.9
    rf = float(re.search(r"\.param Rf=(\d+)", (SIM / "nulo.cir").read_text(encoding="utf-8")).group(1))
    ideal = [rf / 20e3 * g1 * sl * x * 2 / math.pi for x in xs]
    ax.plot(xs, ideal, ":", color="black", label=T("ideal (sin residuo)"))
    for k, (q, st, col) in enumerate(((5, "-o", BLUE), (20, "--s", RED))):
        v = vals[k * n:(k + 1) * n]
        ax.plot(xs, v, st, color=col, ms=3, mfc="white" if q == 20 else col, label=T(f"residuo en cuadratura {q} mV pico"))
        macro("NullFloor" + ("A" if q == 5 else "B"), f"{v[xs.index(0.0)]:.2f}")
    ax.axhline(0, color="black", lw=0.5)
    ax.set(xlabel=T("$x$ respecto al nulo [mm]"), ylabel="$V_o$ [V]")
    ax.grid(True); ax.legend(loc="lower right")
    save(fig, "fig_nulo")


# ---------------------------------------------------------------- waveforms (LTspice, transient)
def waveforms():
    base = (SIM / "conditioner.cir").read_text(encoding="utf-8").splitlines()
    drop = (".step", ".meas", ".save", ".tran", ".end", ".options")
    core = [ln for ln in base if not ln.startswith(drop)]
    out = {}
    for idx, tag in ((0, "pos"), (10, "neg")):
        net = core + [".param case=0", f".param idx={idx}",
                      ".save V(a) V(b) V(vd) V(vs) V(c1) V(c2) V(xo) V(xf) V(xg0) V(va) V(vr) V(out)",
                      ".tran 0 120m 0 0.5u", ".options plotwinsize=0", ".end"]
        with tempfile.TemporaryDirectory() as d:
            if (SIM / "ADTL084.lib").exists():   # otherwise LTspice finds it in its own lib/sub
                (Path(d) / "ADTL084.lib").write_bytes((SIM / "ADTL084.lib").read_bytes())
            f = Path(d) / "w.cir"
            f.write_text("\n".join(net) + "\n", encoding="utf-8")
            subprocess.run([str(LTSPICE), "-b", str(f)], check=True, timeout=900)
            out[tag] = read_raw(Path(d) / "w.raw")
    return out


def fig_waves(w):
    fig, axs = plt.subplots(4, 2, figsize=(7.1, 4.6), sharex=True)
    sig = (("vd", "vs", r"$v_d$", r"$v_s$", "[V]"), ("c1", "c2", r"$c_1$", r"$c_2$", "[V]"),
           ("xo", "xg0", "XOR", T("SIGNO"), "[V]"), ("va", "vr", r"$V_A$", r"$v_r$", "[V]"))
    for col, (tag, title) in enumerate((("pos", "$x=+10$ mm"), ("neg", "$x=-10$ mm"))):
        t = w[tag]["time"]
        m = t >= 119.7e-3
        tt = (t[m] - t[m][0]) * 1e6
        for row, (s1, s2, l1, l2, u) in enumerate(sig):
            ax = axs[row, col]
            ax.plot(tt, w[tag][f"v({s1})"][m], "-", color=BLUE, lw=0.9, label=l1)
            ax.plot(tt, w[tag][f"v({s2})"][m], "--", color=RED, lw=0.9, label=l2)
            ax.grid(True)
            if col == 0:
                ax.set_ylabel(u)
            ax.legend(loc="upper right", ncol=2, fontsize=6.2, handlelength=1.6, frameon=True, framealpha=1,
                      edgecolor="0.6", fancybox=False, borderpad=0.25)
            ax.margins(y=0.35)
        axs[0, col].set_title(title, fontsize=8)
        axs[-1, col].set_xlabel(r"$t$ [$\mu$s]")
    fig.tight_layout(h_pad=0.3, w_pad=1.0)
    save(fig, "fig_formas_onda")
    # startup of Vo: settling time to 1 % of the final value
    fig, ax = plt.subplots(figsize=(W1, 1.9))
    for tag, st, lab in (("pos", "-", "$x=+10$ mm"), ("neg", "--", "$x=-10$ mm")):
        t, v = w[tag]["time"], w[tag]["v(out)"]
        fin = v[t >= 110e-3].mean()
        ax.plot(t * 1e3, v, st, color=BLUE if tag == "pos" else RED, lw=0.9, label=lab)
        bad = np.where(np.abs(v - fin) > 0.01 * abs(fin))[0]
        ts = t[bad[-1]] * 1e3 if len(bad) else 0
        macro("Settle" + ("Pos" if tag == "pos" else "Neg"), f"{ts:.0f}")
        macro("Final" + ("Pos" if tag == "pos" else "Neg"), f"{fin:.2f}")
    ax.axhline(0, color="black", lw=0.5)
    ax.set(xlabel="$t$ [ms]", ylabel="$V_o$ [V]", xlim=(0, 120)); ax.grid(True); ax.legend(loc="center right")
    save(fig, "fig_arranque")
    p = w["pos"]
    m = p["time"] >= 110e-3
    macro("WaveVdPos", f"{np.ptp(p['v(vd)'][m]):.2f}")
    macro("WaveVsPos", f"{np.ptp(p['v(vs)'][m]):.2f}")
    macro("WaveSignPos", f"{p['v(xg0)'][m].mean():+.1f}")
    macro("WaveSignNeg", f"{w['neg']['v(xg0)'][w['neg']['time'] >= 110e-3].mean():+.1f}")


# ---------------------------------------------------------------- block diagram
def fig_bloques():
    fig, ax = plt.subplots(figsize=(7.1, 1.75))
    ax.set_xlim(0, 100); ax.set_ylim(0, 24); ax.axis("off")

    def box(x, y, w, h, t, fc="#eeeeee"):
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec="black", lw=0.8))
        ax.text(x + w / 2, y + h / 2, T(t), ha="center", va="center", fontsize=6.8)

    def arr(x0, y0, x1, y1, t=None, dy=1.2):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.7, color="black", shrinkA=0, shrinkB=0))
        if t:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, t, ha="center", fontsize=6.5)
    MAG, SGN, OUT = "#cfe3f3", "#fbe0c8", "#d3eee4"   # magnitude path, sign path, output
    box(0, 7, 10, 10, "LVDT\n(A, B, C)")
    box(15, 14, 15, 8, "Diferencial\nU1A, $\\times$3.9")
    box(15, 2, 15, 8, "Sumador\nU1B, $-(A+B)$")
    box(36, 14, 15, 8, "Rectificador\nU2A–U2B", MAG)
    box(36, 2, 15, 8, "Comparadores\nU1C–U1D", SGN)
    box(57, 2, 16, 8, "XOR + RC + buffer\nU3A–U3B", SGN)
    box(79, 8, 15, 8, "Ganancia $\\pm$1\nU2C + M1", OUT)
    arr(10, 13, 15, 17); arr(10, 11, 15, 6)
    arr(30, 18, 36, 18, "$v_d$")
    ax.plot([33, 33], [18, 7.5], color="black", lw=0.7); arr(33, 7.5, 36, 7.5)
    arr(30, 4.5, 36, 4.5, "$v_s$", dy=-2.8)
    arr(51, 6, 57, 6, "$c_1,c_2$")
    arr(51, 18, 79, 14, "$v_r=|v_d|$")
    arr(73, 6, 79, 10)
    ax.text(77.5, 3.2, T("SIGNO"), ha="center", fontsize=6.5)
    arr(94, 12, 99.5, 12, "$V_o$")
    save(fig, "fig_bloques")


def main():
    xs, ac, bc = fig_sensor()
    fig_vo(xs, ac, bc)
    fig_nulo()
    fig_bloques()
    fig_waves(waveforms())
    if ENGLISH:
        return
    with (HERE / "datos.tex").open("w", encoding="utf-8") as f:
        f.write("% Generated by figuras_informe.py from the CSV and LTspice files. Do not edit.\n")
        for k, v in MACROS.items():
            f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
    for k, v in MACROS.items():
        print(f"{k:14s} {v}")


if __name__ == "__main__":
    main()
