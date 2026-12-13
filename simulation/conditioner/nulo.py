"""Fine sweep around the null with a linear sensor model and two quadrature residuals.

Sensor model (from the measured sweep): A-C = Vc + s*x/2, B-C = Vc - s*x/2 (peak values),
with Vc = 212 mV and s = 17.5 mV/mm (35 mV pp/mm differential). Uses the netlist built by
simular.py (measured core gain setting).

Usage: python nulo.py
"""
import re
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import simular as s

HERE = Path(__file__).resolve().parent
XS = [-1.0, -0.5, -0.25, -0.1, 0.0, 0.1, 0.25, 0.5, 1.0]
QS = [0.005, 0.020]


def main():
    vc, sl = 0.212, 0.0175
    ac = [vc + sl * x / 2 for x in XS]
    bc = [vc - sl * x / 2 for x in XS]
    # keep the measured-core gain: same Rf as the main simulation
    xs_m, ac_m, bc_m = s.load_sensor()
    s.build(xs_m, ac_m, bc_m)
    rf = s.rf_for(1.0, ac_m[xs_m.index(10.0)], bc_m[xs_m.index(10.0)])
    t = (HERE / "conditioner.cir").read_text(encoding="utf-8")
    t = re.sub(r"\.param aAC=.*", s.table("aAC", range(len(XS)), ac), t)
    t = re.sub(r"\.param aBC=.*", s.table("aBC", range(len(XS)), bc), t)
    t = re.sub(r"\.param Rf=.*", f".param Rf={rf:.0f}", t)
    t = re.sub(r"\.param scale=.*", ".param scale=1", t)
    t = re.sub(r"\.param q=.*", "", t)
    t = re.sub(r"\.step param idx list .*", f".step param idx list {' '.join(str(i) for i in range(len(XS)))}", t)
    t = re.sub(r"\.step param case list .*", f".step param q list {' '.join(map(str, QS))}", t)
    (HERE / "nulo.cir").write_text(t, encoding="utf-8")
    subprocess.run([str(s.LTSPICE), "-b", "nulo.cir"], cwd=HERE, timeout=1800)
    txt = (HERE / "nulo.log").read_bytes()
    txt = txt.decode("utf-16-le", errors="ignore") if b"\x00" in txt[:50] else txt.decode("latin-1")
    blk = re.search(r"Measurement: vavg\s*\n(.*?)(?:\n\s*\n|\Z)", txt, re.S).group(1)
    vals = [float(re.split(r"\s+", ln.strip())[1]) for ln in blk.splitlines()[1:] if ln.strip()[:1].isdigit()]
    gain = 2.5 / (s.G1 * (ac_m[xs_m.index(10.0)] - bc_m[xs_m.index(10.0)]) * 2 / 3.14159265)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for k, q in enumerate(QS):
        v = vals[k * len(XS):(k + 1) * len(XS)]
        ax.plot(XS, v, "o-", label=f"residuo en cuadratura {q*1e3:.0f} mV pico")
        for x, y in zip(XS, v):
            print(f"q={q*1e3:4.0f} mV  x={x:+5.2f} mm  Vo={y:+.4f} V  ideal={gain*s.G1*sl*x*2/3.14159265:+.4f}")
    ax.plot(XS, [gain * s.G1 * sl * x * 2 / 3.14159265 for x in XS], "k--", lw=1, label="ideal (sin residuo)")
    ax.set(xlabel="x respecto al nulo [mm]", ylabel="V_o [V]", title="Comportamiento cerca del nulo")
    ax.grid(alpha=.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(HERE / "fig_nulo.png", dpi=160)


if __name__ == "__main__":
    main()
