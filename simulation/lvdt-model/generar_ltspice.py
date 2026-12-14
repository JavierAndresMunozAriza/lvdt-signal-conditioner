"""Writes lvdt.cir: LTspice netlist of Doebelin's network with the predicted values.

Unlike the draft (which used K as if it were an inductance), every inductance and
coupling coefficient k = M/sqrt(La*Lb) comes from modelo_bobinado.py as a table of
the core position x, and .step sweeps x. Open lvdt.cir in LTspice and Run;
View > SPICE Error Log shows the .meas results (eo rms per x).
"""

import math
from pathlib import Path

import numpy as np

import parametros as P
from lvdt_doebelin import mesh_solution
from modelo_bobinado import Lvdt

OUT = Path(__file__).resolve().parent / "lvdt.cir"


def table(name, xs_mm, values, fmt="{:.6g}"):
    pairs = ", ".join(f"{x:g}, {fmt.format(v)}" for x, v in zip(xs_mm, values))
    return f".param {name} = table(x, {pairs})"


def main():
    lv = Lvdt()
    R = lv.resistances()
    xs = np.arange(-10e-3, 10.01e-3, 1e-3)
    sw = lv.sweep(xs)
    xs_mm = np.round(xs * 1e3, 6) + 0.0          # avoid '-0' in the tables
    k1 = sw["M1"] / np.sqrt(sw["Lp"] * sw["Ls1"])
    k2 = sw["M2"] / np.sqrt(sw["Lp"] * sw["Ls2"])
    k12 = sw["Ms12"] / np.sqrt(sw["Ls1"] * sw["Ls2"])
    expected = [abs(mesh_solution(P.F0, sw["Lp"][i], sw["Ls"][i], sw["Mnet"][i], R["Rp"], R["Rs"],
                                  P.RM_LOAD, P.R_GEN, P.C_PAR_S)) * P.VEX_RMS for i in range(xs.size)]
    vpk = P.VEX_RMS * math.sqrt(2)
    period = 1 / P.F0

    lines = [
        "* LVDT - Doebelin ch.4 network, values from modelo_bobinado.py (auto-generated)",
        "* Primary: L1 (+Rp). Secondaries L2, L3 wired in SERIES OPPOSITION: out = e1 - e2.",
        f"V1 gen 0 SINE(0 {vpk:.4g} {P.F0:g}) Rser={P.R_GEN:g}",
        "L1 gen 0 {Lp} Rser={Rp}",
        "L2 out mid {Ls1} Rser={Rs1}",
        "L3 0 mid {Ls2} Rser={Rs2}",
        f"Rm out 0 {P.RM_LOAD:g}",
        f"Cpar out 0 {P.C_PAR_S:g}",
        "K1 L1 L2 {k1}",
        "K2 L1 L3 {k2}",
        "K3 L2 L3 {k12}",
        f".param Rp={R['Rp']:.5g} Rs1={R['Rs1']:.5g} Rs2={R['Rs2']:.5g}",
        table("Lp", xs_mm, sw["Lp"]),
        table("Ls1", xs_mm, sw["Ls1"]),
        table("Ls2", xs_mm, sw["Ls2"]),
        table("k1", xs_mm, k1),
        table("k2", xs_mm, k2),
        table("k12", xs_mm, k12),
        ".step param x -10 10 1",
        f".tran 0 {40 * period:g} {20 * period:g} {period / 200:g}",
        f".meas TRAN eo_rms RMS V(out) FROM {20 * period:g} TO {40 * period:g}",
        f".meas TRAN ep_rms RMS V(gen) FROM {20 * period:g} TO {40 * period:g}",
        "* Expected eo_rms [mV] from the phasor model (compare with .meas):",
        *[f"*   x={x:+.0f} mm -> {e*1e3:.2f}" for x, e in zip(xs_mm, expected)],
        "* For the frequency response replace .tran/.meas with:",
        "* .ac dec 50 10 1Meg   (and set V1 to: AC 1)",
        ".end",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written {OUT.name}: {len(xs)} positions, k1(0)={k1[len(xs)//2]:.4f}")


if __name__ == "__main__":
    main()
