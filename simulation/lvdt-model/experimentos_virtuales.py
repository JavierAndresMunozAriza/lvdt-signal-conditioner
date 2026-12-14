"""Virtual laboratory: validates each estimation method BEFORE going to the lab.

For every experiment of the design:
  1. synthetic measurements are generated from the "true" parameters predicted by
     modelo_bobinado.py, with instrument noise of realistic magnitude;
  2. the SAME estimator that will be applied to the real data (estimadores.py
     functions below) recovers the parameter;
  3. a Monte Carlo loop gives the bias and the standard uncertainty of each method.
A method is accepted when |bias| < 2*sigma and sigma is small vs. the value.

The estimator functions take plain arrays, so the case-study-3 analysis can import them and
feed the real CSV data directly.
"""

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import parametros as P
from lvdt_doebelin import linear_range, mesh_solution
from modelo_bobinado import summary

FIG_DIR = P.FIG_DIR
OUT_JSON = Path(__file__).resolve().parent / "resultados_experimentos.json"
RNG = np.random.default_rng(2026)
N_MC = 400
T_LAB = 24.0                     # C, lab temperature during the DC test


# ============================ ESTIMATORS (reusable) ==========================
def est_resistance(i_a, v_v, temp_c):
    """Exp. 1: least-squares slope of V = R*I + Voff, referred to 20 C."""
    (r_t, v_off), cov = np.polyfit(i_a, v_v, 1, cov=True)
    r20 = r_t / (1 + P.ALPHA_CU * (temp_c - 20.0))
    return r20, math.sqrt(cov[0, 0]) / (1 + P.ALPHA_CU * (temp_c - 20.0)), v_off


def est_impedance(f_hz, v_coil, v_shunt, theta_deg, r_shunt):
    """Exp. 2: Z = Vcoil/(Vshunt/Rsh) at angle theta; L by LSQ over frequencies."""
    w = 2 * np.pi * np.asarray(f_hz)
    z = np.asarray(v_coil) / (np.asarray(v_shunt) / r_shunt) * np.exp(1j * np.radians(theta_deg))
    L = np.sum(w * z.imag) / np.sum(w ** 2)          # Im Z = w L  (LSQ through origin)
    R_ac = float(np.mean(z.real))
    return L, R_ac, z


def est_mutual_series(l_aid, l_opp):
    """Exp. 3A: series-aiding / series-opposing method, M = (Laid - Lopp)/4."""
    return (l_aid - l_opp) / 4


def est_mutual_voltage(f_hz, v_sec_open, i_prim):
    """Exp. 3B: open-circuit secondary voltage, M = Vs/(w*Ip)."""
    return v_sec_open / (2 * np.pi * f_hz * i_prim)


def est_sweep(x_m, eo_rms, phase_deg, vex_rms, tol_pct=1.0):
    """Exp. 4: signed output, null, sensitivity S [mV/(V*mm)] and non-linearity."""
    x_m, eo_rms, phase_deg = map(np.asarray, (x_m, eo_rms, phase_deg))
    far = x_m > 0.5 * x_m.max()                  # well away from the null
    ref = np.degrees(np.angle(np.mean(np.exp(1j * np.radians(phase_deg[far])))))
    # in-phase projection = phase-sensitive demodulation: keeps the sign of x and
    # rejects the quadrature residual null voltage
    e = eo_rms * np.cos(np.radians(phase_deg - ref))
    xr, slope, icpt, nl = linear_range(x_m, e, tol_pct)
    return {"S_mV_V_mm": slope / vex_rms, "x_null_m": -icpt / slope,
            "range_m": xr, "nl_pct": nl, "e_signed": e, "e_min": float(eo_rms.min())}


# ============================ SYNTHETIC DATA =================================
def noisy(value, rel=0.0, abs_=0.0, size=None):
    sigma = np.sqrt((rel * np.abs(value)) ** 2 + abs_ ** 2)
    return value + RNG.normal(0.0, 1.0, size=np.shape(value) if size is None else size) * sigma


def exp1(r20_true):
    i_set = np.array([10, 20, 30, 40, 50]) * 1e-3
    i_meas = noisy(i_set, rel=1e-3, abs_=2e-6)                 # DMM on current
    r_t = r20_true * (1 + P.ALPHA_CU * (T_LAB - 20))
    v = noisy(r_t * i_meas + 40e-6, rel=5e-4, abs_=20e-6)      # thermal EMF offset 40 uV
    t_meas = T_LAB + RNG.normal(0, 0.5)                        # thermometer +-0.5 C
    return est_resistance(i_meas, v, t_meas), (i_meas, v)


def exp2(L_true, R_true, r_sh=None):
    r_sh = P.RSHUNT if r_sh is None else r_sh
    f = np.array(P.FREC_EXP2)
    z = R_true + 2j * np.pi * f * L_true
    i = 1.0 / np.abs(z + r_sh)                                 # 1 V source, value irrelevant
    vc = noisy(np.abs(z) * i, rel=0.01)
    vsh = noisy(r_sh * i, rel=0.01)
    th = noisy(np.degrees(np.angle(z)), abs_=0.5)
    return est_impedance(f, vc, vsh, th, r_sh)


def exp3(s):
    f = P.F0
    w = 2 * np.pi * f
    l_aid = exp2(s["Lp_core"] + s["Ls1_core"] + 2 * s["M1_core"], s["Rp"] + s["Rs1"])[0]
    l_opp = exp2(s["Lp_core"] + s["Ls1_core"] - 2 * s["M1_core"], s["Rp"] + s["Rs1"])[0]
    m_a = est_mutual_series(l_aid, l_opp)
    ip = 1.0 / abs(P.R_GEN + s["Rp"] + 1j * w * s["Lp_core"])
    vs = w * s["M1_core"] * ip
    m_b = est_mutual_voltage(f, noisy(vs, rel=0.01), noisy(ip, rel=0.01))
    return m_a, m_b


def exp4(lv, s, null_quad=1e-3):
    xs = np.arange(-P.X_MAX, P.X_MAX + P.X_STEP / 2, P.X_STEP)
    x_true = xs + RNG.normal(0, 10e-6, xs.size)                  # micrometer +-0.01 mm
    sw = lv.sweep(x_true)
    h = np.array([mesh_solution(P.F0, sw["Lp"][i], sw["Ls"][i], sw["Mnet"][i], s["Rp"], s["Rs"],
                                P.RM_LOAD, P.R_GEN) for i in range(xs.size)])
    # residual null voltage: a fixed phasor in quadrature with the useful signal
    sig_phase = np.exp(1j * np.angle(h[-1]))                     # phase at +x_max
    eo = h * P.VEX_RMS + 1j * null_quad * sig_phase
    amp = noisy(np.abs(eo), rel=0.005, abs_=0.2e-3)
    ph = noisy(np.degrees(np.angle(eo)), abs_=1.0)
    return xs, amp, ph, est_sweep(xs, amp, ph, P.VEX_RMS)


# ============================ MONTE CARLO ====================================
def mc(fn, n=N_MC):
    vals = np.array([fn() for _ in range(n)], dtype=float)
    return float(vals.mean()), float(vals.std(ddof=1))


def main():
    lv, s = summary()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    rows = []

    def row(exp, name, unit, true, mean, std, scale=1.0):
        bias = mean - true
        rows.append({"exp": exp, "param": name, "unit": unit, "true": true * scale,
                     "estimate": mean * scale, "u": std * scale,
                     "u_rel_pct": 100 * std / abs(true) if true else float("nan"), "bias_over_u": bias / std,
                     "ok": bool(abs(bias) < 2 * std)})

    for nm in ("Rp", "Rs1", "Rs2"):
        m, sd = mc(lambda: exp1(s[nm])[0][0])
        row(1, nm, "ohm", s[nm], m, sd)
    for nm, rk in (("Lp_core", "Rp"), ("Ls1_core", "Rs1"), ("Lp_air", "Rp")):
        m, sd = mc(lambda: exp2(s[nm], s[rk])[0])
        row(2, nm, "mH", s[nm], m, sd, 1e3)
    m, sd = mc(lambda: exp2(s["Lp_core"], s["Rp"])[1])
    row(2, "Rp desde fase AC", "ohm", s["Rp"], m, sd)
    ma = [exp3(s) for _ in range(N_MC)]
    ma = np.array(ma)
    row(3, "M1 serie aditiva/opuesta", "mH", s["M1_core"], ma[:, 0].mean(), ma[:, 0].std(ddof=1), 1e3)
    row(3, "M1 tension en vacio", "mH", s["M1_core"], ma[:, 1].mean(), ma[:, 1].std(ddof=1), 1e3)
    k_true = s["k1_core"]
    k_est = ma[:, 1] / np.sqrt(s["Lp_core"] * s["Ls1_core"])
    row(3, "k1", "-", k_true, k_est.mean(), k_est.std(ddof=1))

    # Exp 4: the "true" sweep result comes from the noiseless model
    s_true = json.loads((Path(__file__).parent / "resultados_modelo.json").read_text())
    sw_runs = [exp4(lv, s) for _ in range(60)]                  # sweep is costlier
    S = np.array([r[3]["S_mV_V_mm"] for r in sw_runs])
    xn = np.array([r[3]["x_null_m"] for r in sw_runs])
    row(4, "Sensibilidad S", "mV/(V mm)", s_true["sensitivity_mV_per_V_mm"], S.mean(), S.std(ddof=1))
    row(4, "Posicion del nulo", "mm", 0.0, xn.mean(), xn.std(ddof=1), 1e3)

    # --- figures from one realisation --------------------------------------
    (r20, _, voff), (i, v) = exp1(s["Rp"])
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(i * 1e3, v * 1e3, "o", label="datos virtuales")
    ii = np.linspace(0, i.max(), 50)
    ax.plot(ii * 1e3, (r20 * (1 + P.ALPHA_CU * (T_LAB - 20)) * ii + voff) * 1e3, "r-",
            label=f"regresión: $R_{{20}}$={r20:.3f} Ω")
    ax.set(xlabel="I [mA]", ylabel="V [mV]", title="Exp. 1 — Kelvin 4 hilos, primario")
    ax.grid(alpha=.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_exp1_kelvin.png", dpi=150)
    plt.close(fig)

    xs, amp, ph, r = sw_runs[0]
    m = np.abs(xs) <= r["range_m"] + 1e-12
    fit = np.polyfit(xs[m], r["e_signed"][m], 1)
    fs = np.max(np.abs(r["e_signed"][m]))
    fig, ax = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    ax[0].plot(xs * 1e3, r["e_signed"] * 1e3, "o", ms=3, label="$e_o$ con signo (virtual)")
    ax[0].plot(xs[m] * 1e3, np.polyval(fit, xs[m]) * 1e3, "r-",
               label=f"recta, S={r['S_mV_V_mm']:.2f} mV/(V·mm)")
    ax[0].set(ylabel="$e_o$ [mV rms]", title="Exp. 4 — barrido de posición")
    ax[0].grid(alpha=.3)
    ax[0].legend()
    ax[1].plot(xs * 1e3, 100 * (r["e_signed"] - np.polyval(fit, xs)) / fs, "s", ms=3)
    ax[1].axhspan(-1, 1, color="g", alpha=.15, label="±1 % FS")
    ax[1].set(xlabel="$x_i$ [mm]", ylabel="Desviación [% FS]", ylim=(-10, 10))
    ax[1].grid(alpha=.3)
    ax[1].legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_exp4_barrido.png", dpi=150)
    plt.close(fig)

    OUT_JSON.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"{'Exp':>3} {'Parametro':<26}{'Verdadero':>11}{'Estimado':>11}{'u':>10}{'u%':>7}{'sesgo/u':>8}  OK")
    for q in rows:
        print(f"{q['exp']:>3} {q['param']:<26}{q['true']:>11.4g}{q['estimate']:>11.4g}"
              f"{q['u']:>10.3g}{q['u_rel_pct']:>7.2f}{q['bias_over_u']:>8.2f}  {q['ok']}")


if __name__ == "__main__":
    main()
