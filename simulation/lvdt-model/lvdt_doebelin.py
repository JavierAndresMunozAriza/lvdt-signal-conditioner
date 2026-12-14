"""Doebelin's LVDT network (Measurement Systems, ch. 4, Eqs. 4.26-4.31).

Uses the inductances predicted by modelo_bobinado.py to compute:
  * M1, M2, (M1 - M2) and Lp versus core position x
  * output eo(x): amplitude, phase (180 deg jump at the null), sensitivity, linearity
  * frequency response: open circuit (Eq. 4.27) vs loaded (Eq. 4.31) vs full mesh
Writes figures to ./figures and key numbers to resultados_modelo.json.

Sign note: with reciprocal mutual coupling the loaded denominator is
(Lp*Ls - Mnet^2) D^2 + ...; the "+Mnet^2" form in the draft breaks reciprocity.
The numerical difference is < 1 % here (Mnet^2 << Lp*Ls), see check_reciprocity().
"""

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import parametros as P
from modelo_bobinado import summary

FIG_DIR = P.FIG_DIR
OUT_JSON = Path(__file__).resolve().parent / "resultados_modelo.json"


def mesh_solution(f, Lp, Ls, Mnet, Rp, Rs, Rm, r_source=0.0, c_par=0.0):
    """Exact phasor solution of the two-mesh network; returns eo/eex (complex).

    eex is the source EMF; r_source is in series with the primary. c_par is a
    lumped capacitance across the output (in parallel with Rm).
    """
    w = 2 * np.pi * np.asarray(f, dtype=float)
    jw = 1j * w
    z_load = Rm / (1 + jw * Rm * c_par)
    zp = r_source + Rp + jw * Lp
    zs = Rs + jw * Ls + z_load
    # [zp, -jwM; -jwM, zs] [ip; is] = [eex; 0]   (reciprocal, dot convention)
    i_s = jw * Mnet / (zp * zs - (jw * Mnet) ** 2)
    return i_s * z_load


def eq_4_27(f, Lp, Mnet, Rp):
    """Open-circuit transfer function, Doebelin Eq. 4.27."""
    jw = 2j * np.pi * np.asarray(f, dtype=float)
    tau = Lp / Rp
    return (Mnet / Rp) * jw / (tau * jw + 1)


def eq_4_31(f, Lp, Ls, Mnet, Rp, Rs, Rm, reciprocal=True):
    """Loaded transfer function, Doebelin Eq. 4.31 (polarity: output ~ +Mnet)."""
    jw = 2j * np.pi * np.asarray(f, dtype=float)
    a = (Lp * Ls - Mnet ** 2) if reciprocal else (Lp * Ls + Mnet ** 2)
    b = Lp * (Rs + Rm) + Ls * Rp
    c = (Rs + Rm) * Rp
    return Rm * Mnet * jw / (a * jw ** 2 + b * jw + c)


def zero_phase_frequency(Lp, Ls, Mnet, Rp, Rs, Rm):
    """Frequency where the loaded output is in phase with eex (Eq. 4.31)."""
    return math.sqrt((Rs + Rm) * Rp / (Lp * Ls - Mnet ** 2)) / (2 * math.pi)


def linear_range(x, e_signed, tol_pct=1.0):
    """Largest symmetric range where a straight-line fit stays within tol % FS."""
    best = None
    for xr in np.sort(np.unique(np.abs(x)))[2:]:
        m = np.abs(x) <= xr + 1e-12
        slope, icpt = np.polyfit(x[m], e_signed[m], 1)
        fs = np.max(np.abs(e_signed[m]))
        nl = 100 * np.max(np.abs(np.polyval([slope, icpt], x[m]) - e_signed[m])) / fs
        if nl <= tol_pct or best is None:          # first range is the fallback
            best = (xr, slope, icpt, nl)
    return best


def main():
    lv, s = summary()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    xs = np.arange(-P.X_MAX, P.X_MAX + P.X_STEP / 2, P.X_STEP)
    sw = lv.sweep(xs)
    Rp, Rs = s["Rp"], s["Rs"]

    # --- Fig 1: inductances vs position -----------------------------------
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(xs * 1e3, sw["M1"] * 1e3, label="$M_1$ (P-S1)")
    ax[0].plot(xs * 1e3, sw["M2"] * 1e3, label="$M_2$ (P-S2)")
    ax[0].plot(xs * 1e3, sw["Mnet"] * 1e3, "k", lw=2, label="$M_1-M_2$")
    ax[0].set(xlabel="Posición del núcleo $x_i$ [mm]", ylabel="Inductancia mutua [mH]",
              title="Inductancias mutuas vs posición")
    ax[0].grid(alpha=.3)
    ax[0].legend()
    ax[1].plot(xs * 1e3, sw["Lp"] * 1e3, label="$L_p$")
    ax[1].plot(xs * 1e3, sw["Ls"] * 1e3, label="$L_s$ (serie opuesta)")
    ax[1].set(xlabel="Posición del núcleo $x_i$ [mm]", ylabel="Autoinductancia [mH]",
              title="Autoinductancias vs posición")
    ax[1].grid(alpha=.3)
    ax[1].legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_inductancias_vs_x.png", dpi=150)
    plt.close(fig)

    # --- Fig 2: output vs position at f0 ----------------------------------
    H = np.array([mesh_solution(P.F0, sw["Lp"][i], sw["Ls"][i], sw["Mnet"][i], Rp, Rs,
                                P.RM_LOAD, P.R_GEN) for i in range(xs.size)])
    eo_rms = np.abs(H) * P.VEX_RMS
    phase = np.degrees(np.angle(H))
    ref_phase = phase[xs > 0].mean()
    sign = np.where(np.cos(np.radians(phase - ref_phase)) >= 0, 1.0, -1.0)
    e_signed = sign * eo_rms
    xr, slope, icpt, nl = linear_range(xs, e_signed)
    S = slope / P.VEX_RMS * 1e-3 * 1e3      # V/m per V -> mV/(V*mm)

    fig, ax = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    ax[0].plot(xs * 1e3, eo_rms * 1e3, "o-", ms=3, label="$|e_o|$ (modelo)")
    m = np.abs(xs) <= xr + 1e-12
    ax[0].plot(xs[m] * 1e3, np.abs(np.polyval([slope, icpt], xs[m])) * 1e3, "r--",
               label=f"ajuste lineal ±{xr*1e3:.1f} mm")
    ax[0].set(ylabel="$e_{o}$ [mV rms]",
              title=f"Salida a $f_0$={P.F0/1e3:g} kHz, $e_{{ex}}$={P.VEX_RMS:g} V rms")
    ax[0].grid(alpha=.3)
    ax[0].legend()
    ax[1].plot(xs * 1e3, phase, "s-", ms=3)
    ax[1].set(xlabel="Posición del núcleo $x_i$ [mm]", ylabel="Fase de $e_o$ vs $e_{ex}$ [°]")
    ax[1].grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_salida_vs_x.png", dpi=150)
    plt.close(fig)

    # --- Fig 3: frequency response at x = +5 mm ----------------------------
    x_ref = 5e-3
    Lx = lv.inductances(x_ref)
    f = np.logspace(1, 6, 600)
    h_open = eq_4_27(f, Lx["Lp"], Lx["Mnet"], Rp)
    h_open_g = eq_4_27(f, Lx["Lp"], Lx["Mnet"], Rp + P.R_GEN)
    h_rm = {rm: eq_4_31(f, Lx["Lp"], Lx["Ls"], Lx["Mnet"], Rp, Rs, rm)
            for rm in (1e6, 10e3, 1e3)}
    h_full = mesh_solution(f, Lx["Lp"], Lx["Ls"], Lx["Mnet"], Rp, Rs, 1e6, 0.0, P.C_PAR_S)

    fig, ax = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    ax[0].loglog(f, np.abs(h_open), "k", lw=2, label="Ec. 4.27 (vacío)")
    ax[0].loglog(f, np.abs(h_open_g), "k:", label=f"Ec. 4.27 con $R_g$={P.R_GEN:g} Ω")
    for rm, h in h_rm.items():
        ax[0].loglog(f, np.abs(h), "--", label=f"Ec. 4.31, $R_m$={rm:g} Ω")
    ax[0].loglog(f, np.abs(h_full), "m", alpha=.7,
                 label=f"malla + $C_{{par}}$={P.C_PAR_S*1e12:g} pF")
    ax[0].set(ylabel="$|e_o/e_{ex}|$", title=f"Respuesta en frecuencia ($x_i$=+{x_ref*1e3:g} mm)")
    ax[0].grid(alpha=.3, which="both")
    ax[0].legend(fontsize=8)
    ax[1].semilogx(f, np.degrees(np.angle(h_open)), "k", lw=2, label="Ec. 4.27: 90°−atan(ωτp)")
    for rm, h in h_rm.items():
        ax[1].semilogx(f, np.degrees(np.angle(h)), "--", label=f"$R_m$={rm:g} Ω")
    ax[1].axhline(0, color="gray", lw=.8)
    ax[1].set(xlabel="Frecuencia [Hz]", ylabel="Fase [°]")
    ax[1].grid(alpha=.3, which="both")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_respuesta_frecuencia.png", dpi=150)
    plt.close(fig)

    # --- Consistency checks ------------------------------------------------
    h_mesh_inf = mesh_solution(f, Lx["Lp"], Lx["Ls"], Lx["Mnet"], Rp, Rs, 1e12)
    err_open = np.max(np.abs(h_mesh_inf - h_open) / np.abs(h_open))
    h_mesh_rm = mesh_solution(f, Lx["Lp"], Lx["Ls"], Lx["Mnet"], Rp, Rs, 10e3)
    err_431 = np.max(np.abs(h_mesh_rm - h_rm[10e3]) / np.abs(h_rm[10e3]))
    h_plus = eq_4_31(f, Lx["Lp"], Lx["Ls"], Lx["Mnet"], Rp, Rs, 10e3, reciprocal=False)
    err_sign = np.max(np.abs(h_plus - h_rm[10e3]) / np.abs(h_rm[10e3]))

    res = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
           for k, v in s.items()}
    res.update({
        "x_ref_m": x_ref,
        "Mnet_x_ref": float(Lx["Mnet"]),
        "dMnet_dx_H_per_m": float(np.polyfit(xs[m], sw["Mnet"][m], 1)[0]),
        "linear_range_m": float(xr),
        "nonlinearity_pct_FS": float(nl),
        "sensitivity_mV_per_V_mm": float(S),
        "eo_rms_at_xr_V": float(np.max(eo_rms[m])),
        "phase_pos_deg": float(phase[xs > 0].mean()),
        "phase_neg_deg": float(phase[xs < 0].mean()),
        "f_zero_phase_Rm_1M": zero_phase_frequency(Lx["Lp"], Lx["Ls"], Lx["Mnet"], Rp, Rs, 1e6),
        "f_zero_phase_Rm_10k": zero_phase_frequency(Lx["Lp"], Lx["Ls"], Lx["Mnet"], Rp, Rs, 10e3),
        "f_corner_primary_Hz": Rp / (2 * math.pi * s["Lp_core"]),
        "f_corner_primary_with_Rg_Hz": (Rp + P.R_GEN) / (2 * math.pi * s["Lp_core"]),
        "Ip_rms_f0_A": float(P.VEX_RMS / abs(P.R_GEN + Rp + 2j * math.pi * P.F0 * s["Lp_core"])),
        "check_mesh_vs_4_27_rel": float(err_open),
        "check_mesh_vs_4_31_rel": float(err_431),
        "check_plus_vs_minus_M2_rel": float(err_sign),
    })
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    for k in ("linear_range_m", "nonlinearity_pct_FS", "sensitivity_mV_per_V_mm",
              "eo_rms_at_xr_V", "phase_pos_deg", "phase_neg_deg", "f_zero_phase_Rm_1M",
              "f_zero_phase_Rm_10k", "f_corner_primary_Hz", "f_corner_primary_with_Rg_Hz",
              "Ip_rms_f0_A", "check_mesh_vs_4_27_rel", "check_mesh_vs_4_31_rel",
              "check_plus_vs_minus_M2_rel"):
        print(f"{k:>30s} = {res[k]:.5g}")


if __name__ == "__main__":
    main()
