"""Build, run and post-process the LTspice simulation of the LVDT signal conditioner.

The sensor is replaced by two in-phase 10 kHz sources (A-C and B-C) whose amplitudes come
from the measured Exp. 4 data (setup B). Three sensor cases are stepped, each with its own
gain-pot setting: measured core, a core twice as good, and a weaker core (x0.6).

Usage: python simular.py
Outputs: conditioner.cir, conditioner.log, resultados.csv, fig_salida_vs_x.png
"""
import csv
import os
import math
import re
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
# measured sensor sweep (case study 3, setup B)
DATA = HERE.parent.parent / "data" / "sensor" / "exp4_secundarios.csv"
# LTspice executable: default Windows install path, or the LTSPICE environment variable
LTSPICE = Path(os.environ.get("LTSPICE", Path.home() / "AppData/Local/Programs/ADI/LTspice/LTspice.exe"))

F = 10e3            # excitation frequency [Hz]
G1 = 3.9            # difference amplifier gain (39k/10k)
R_IN_RECT = 20e3    # rectifier summing-stage input resistor
Q_RES = 5e-3        # quadrature residual added to A-C [V peak] (null imperfection)
TARGET = 2.5        # output at x = +10 mm [V]
CASES = {0: ("núcleo medido", 1.0), 1: ("núcleo 2× mejor", 2.0), 2: ("núcleo 0.6×", 0.6)}


def load_sensor():
    rows = list(csv.DictReader(DATA.open(encoding="utf-8")))
    xs = [float(r["x_m"]) * 1e3 for r in rows]
    ac = [float(r["VAC_Vpp"]) / 2 for r in rows]
    bc = [float(r["VBC_Vpp"]) / 2 for r in rows]
    return xs, ac, bc


def rf_for(scale, ac10, bc10):
    """Feedback resistor that gives TARGET volts at +10 mm (ideal average-detector gain)."""
    vd_pk = G1 * scale * (ac10 - bc10)
    return TARGET * R_IN_RECT / (vd_pk * 2 / math.pi)


def table(name, keys, vals):
    pairs = ",".join(f"{k},{v:.6g}" for k, v in zip(keys, vals))
    return f".param {name}=table({{idx}},{pairs})"


def build(xs, ac, bc):
    i10 = xs.index(10.0)
    rfs = {c: rf_for(s, ac[i10], bc[i10]) for c, (_, s) in CASES.items()}
    idx = list(range(len(xs)))
    lines = [
        "* LVDT signal conditioner (Rerkratn et al. 2020 topology, adapted)",
        ".lib ADTL084.lib",
        ".model 1N4148 D(Is=2.52n Rs=.568 N=1.752 Cjo=4p M=.4 tt=20n Iave=200m Vpk=75)",
        ".model 2N7000 VDMOS(Rg=3 Vto=1.6 Rd=0 Rs=.75 Rb=.14 Kp=.17 mtriode=1.25 Cgdmax=80p "
        "Cgdmin=12p Cgs=50p Cjo=50p Is=.04p Vds=60 Ron=1.8 Qg=1.5n)",
        table("aAC", idx, ac), table("aBC", idx, bc),
        f".param scale=table({{case}},{','.join(f'{c},{s}' for c, (_, s) in CASES.items())})",
        f".param Rf=table({{case}},{','.join(f'{c},{rfs[c]:.0f}' for c in CASES)})",
        f".param q={Q_RES}",
        "VCC vcc 0 6", "VEE vee 0 -6",
        "* sensor secondaries, C = circuit ground; series R and L of each winding",
        f"BAC sa 0 V={{scale}}*({{aAC}}*sin(2*pi*{F:g}*time)+{{q}}*cos(2*pi*{F:g}*time))",
        f"BBC sb 0 V={{scale}}*{{aBC}}*sin(2*pi*{F:g}*time)",
        "RSA sa sa1 1.7", "LSA sa1 a 0.45m", "RSB sb sb1 1.6", "LSB sb1 b 0.45m",
        "* U1: difference amplifier, vd = 3.9 (A - B)",
        "R1 b n1 10k", "R2 n1 vd 39k", "R3 a p1 10k", "R4 p1 0 39k",
        "XU1 p1 n1 vcc vee vd ADTL084",
        "* U2: inverting summer, vs = -(A + B)  (phase reference)",
        "R5 a n2 10k", "R6 b n2 10k", "R7 n2 vs 10k",
        "XU2 0 n2 vcc vee vs ADTL084",
        "* U3, U4: comparators with small hysteresis",
        "R10 vd p3 10k", "R11 p3 c1 10Meg", "XU3 p3 0 vcc vee c1 ADTL084",
        "R12 0 p4 10k", "R13 p4 c2 10Meg", "XU4 p4 vs vcc vee c2 ADTL084",
        "* XOR gate CD4070 powered from +-6 V (behavioural)",
        "BX xo0 0 V=if(V(c1)*V(c2)<0,6,-6)", "RXO xo0 xo 200",
        "* XOR output filtered (removes the short pulses at the zero crossings), then base drive",
        "RX1 xo xf 10k", "CX1 xf 0 100n",
        "* second CD4070 gate as buffer (other input tied to -6 V): switching threshold at 0 V",
        "BX2 xg0 0 V=if(V(xf)>0,6,-6)", "RXG xg0 xg 200",
        "RG xg gq 1k",
        "M1 np gq 0 0 2N7000",
        "* U5, U6: precision full-wave rectifier with averaging filter, vr = (Rf/20k)|vd|",
        "R15 vd n5 10k", "R16 n5 va 10k", "D4 va o5 1N4148", "D5 o5 n5 1N4148",
        "XU5 0 n5 vcc vee o5 ADTL084",
        "R17 vd n6 20k", "R18 va n6 10k", "RF n6 vr {Rf}", "CF n6 vr 100n",
        "XU6 0 n6 vcc vee vr ADTL084",
        "* U7: unity-gain amplifier, +1 with M1 off and -1 with M1 on",
        "R19 vr np 10k", "R20 vr n7 10k", "R21 n7 out 10k",
        "XU7 np n7 vcc vee out ADTL084",
        ".save V(out)",
        ".tran 0 200m 150m 0.5u",
        ".meas TRAN vavg AVG V(out) FROM 190m TO 200m",
        ".meas TRAN vrip PP V(out) FROM 190m TO 200m",
        f".step param idx list {' '.join(map(str, idx))}",
        f".step param case list {' '.join(map(str, CASES))}",
        ".options plotwinsize=0 numdgt=7",
        ".end",
    ]
    (HERE / "conditioner.cir").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rfs


def parse_log():
    txt = (HERE / "conditioner.log").read_bytes()
    txt = txt.decode("utf-16-le", errors="ignore") if txt[:2] == b"\xff\xfe" or b"\x00" in txt[:50] \
        else txt.decode("latin-1")
    out = {}
    for name in ("vavg", "vrip"):
        block = re.search(rf"Measurement: {name}\s*\n(.*?)(?:\n\s*\n|\Z)", txt, re.S)
        vals = []
        if block:
            for ln in block.group(1).splitlines()[1:]:
                parts = ln.split()
                if len(parts) >= 2 and parts[0].isdigit():
                    m = re.search(r"=\s*([-\d.eE+]+)", ln)
                    vals.append(float(parts[1]) if m is None else float(m.group(1)))
        out[name] = vals
    return out, txt


def main():
    xs, ac, bc = load_sensor()
    rfs = build(xs, ac, bc)
    subprocess.run([str(LTSPICE), "-b", "conditioner.cir"], cwd=HERE, check=False, timeout=1800)
    meas, txt = parse_log()
    n = len(xs)
    rows = []
    # LTspice steps the first .step fastest: order is case outer, idx inner
    for k, v in enumerate(meas["vavg"]):
        c, i = divmod(k, n)
        rows.append({"x_mm": xs[i], "case": CASES[c][0], "Rf_ohm": round(rfs[c]),
                     "vout_V": v, "ripple_mVpp": meas["vrip"][k] * 1e3 if k < len(meas["vrip"]) else ""})
    with (HERE / "resultados.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for c, (name, s) in CASES.items():
        pts = [(r["x_mm"], r["vout_V"]) for r in rows if r["case"] == name]
        pts.sort()
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", ms=4, label=f"{name} (R_f = {rfs[c]/1e3:.0f} kΩ)")
    i10 = xs.index(10.0)
    ideal = sorted((x, TARGET * (a - b) / (ac[i10] - bc[i10])) for x, a, b in zip(xs, ac, bc))
    ax.plot([p[0] for p in ideal], [p[1] for p in ideal], "k--", lw=1, label="ideal: A−C − B−C medido, escalado")
    ax.axhline(0, color="#999", lw=0.8); ax.axvline(0, color="#999", lw=0.8)
    ax.set(xlabel="Posición del núcleo x [mm]", ylabel="Salida V_o [V]",
           title="Salida simulada del acondicionador (10 kHz, datos medidos del sensor)")
    ax.grid(alpha=.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(HERE / "fig_salida_vs_x.png", dpi=160)
    for r in rows:
        print(f"{r['x_mm']:+6.1f} {r['case']:16s} Rf={r['Rf_ohm']:7d}  Vo={r['vout_V']:+.3f} V  ripple={r['ripple_mVpp']:.1f} mVpp")


if __name__ == "__main__":
    main()
