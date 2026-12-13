"""Analytical prediction of the LVDT winding parameters (R, L, M, k, tau_p).

Model
-----
* Each winding is discretised turn by turn (layer by layer) from parametros.py.
* Air-core mutual inductance between two coaxial circular turns (Maxwell):
      M = mu0*sqrt(a*b)*[(2/k - k)K(k) - (2/k)E(k)],  k^2 = 4ab/((a+b)^2 + d^2)
  and self-inductance of one turn of wire radius rw (low frequency):
      L = mu0*a*(ln(8a/rw) - 1.75)
* Soft-iron core (wire bundle, effective permeability at f0): Amperian (equivalent surface current) model. A coil A with unit
  current produces a mean flux density Phi_A(z)/(pi rc^2) inside the core slice
  at z; the slice magnetises with the APPARENT susceptibility chi_app of a finite
  rod (demagnetising factor Nd), and that magnetisation is an equivalent loop
  current that links coil B. The resulting extra mutual inductance is symmetric:
      dM_AB = chi_app/(mu0*pi*rc^2) * sum_z Phi_A(z) * Phi_B(z) * dz
  For a long solenoid this reduces to the textbook dL = chi*mu0*n^2*A*l.
  It neglects core losses (eddy/hysteresis) and the non-uniform demagnetisation
  along the rod; FEMM (femm_lvdt.py) and the lab measurements calibrate it.
"""

import math

import numpy as np
from scipy.special import ellipe, ellipk

import parametros as P


def coil_turns(z_centre, length, n_turns):
    """Return (radius, z) arrays for every turn of a layer-wound section."""
    pitch = P.WIRE_D_INSUL / P.FILL_FACTOR
    per_layer = int(length // pitch)
    radii, zs = [], []
    remaining = n_turns
    layer = 0
    while remaining > 0:
        n = min(per_layer, remaining)
        r = P.R_BOBBIN + (layer + 0.5) * pitch
        # same pitch in every layer; a partial last layer is centred in the section
        z = z_centre + (np.arange(n) - (n - 1) / 2) * (length / per_layer)
        radii.append(np.full(n, r))
        zs.append(z)
        remaining -= n
        layer += 1
    return np.concatenate(radii), np.concatenate(zs)


def loop_mutual(a, za, b, zb):
    """Mutual inductance matrix-sum between turn sets A and B (air), in henries."""
    total = 0.0
    rw = P.WIRE_D_BARE / 2
    for i in range(0, a.size, 200):            # chunks keep memory bounded
        ai = a[i:i + 200, None]
        d = za[i:i + 200, None] - zb[None, :]
        m = 4 * ai * b / ((ai + b) ** 2 + d ** 2)
        same = (m > 1 - 1e-12)                  # a turn with itself
        m = np.where(same, 0.5, m)
        k = np.sqrt(m)
        M = P.MU0 * np.sqrt(ai * b) * ((2 / k - k) * ellipk(m) - (2 / k) * ellipe(m))
        L_self = P.MU0 * ai * (np.log(8 * ai / rw) - 1.75)
        total += np.where(same, L_self, M).sum()
    return total


def flux_through_core_slices(a, z, z_slices):
    """Flux (Wb/A) of a coil through a loop of core radius at each slice."""
    rc = P.CORE_RADIUS
    d = z_slices[:, None] - z[None, :]
    m = 4 * rc * a / ((rc + a) ** 2 + d ** 2)
    k = np.sqrt(m)
    M = P.MU0 * np.sqrt(rc * a) * ((2 / k - k) * ellipk(m) - (2 / k) * ellipe(m))
    return M.sum(axis=1)


def apparent_susceptibility():
    """chi_app of a finite rod: prolate-ellipsoid demagnetising factor."""
    ratio = P.CORE_LEN / (2 * P.CORE_RADIUS)
    s = math.sqrt(ratio ** 2 - 1)
    nd = (ratio / s * math.log(ratio + s) - 1) / (ratio ** 2 - 1)
    mu_app = P.MU_R_CORE / (1 + nd * (P.MU_R_CORE - 1))
    return mu_app - 1, nd, mu_app


def wire_resistance(a, temp_c=20.0):
    length = (2 * math.pi * a).sum()
    area = math.pi * (P.WIRE_D_BARE / 2) ** 2
    r20 = P.RHO_CU_20C * length / area
    return r20 * (1 + P.ALPHA_CU * (temp_c - 20.0)), length


class Lvdt:
    """Pre-computes the geometry; evaluates inductances for any core position."""

    def __init__(self, n_slices=120):
        zp, zs1, zs2 = P.section_centres()
        self.p = coil_turns(zp, P.LEN_P, P.NP)
        self.s1 = coil_turns(zs1, P.LEN_S, P.NS)
        # S2 is the mirror image of S1 (same winding sense from the primary outwards)
        self.s2 = (self.s1[0].copy(), -self.s1[1])
        self.chi, self.nd, self.mu_app = apparent_susceptibility()
        self.n_slices = n_slices
        # air-core part does not depend on the core position
        self.air = {
            "Lp": loop_mutual(*self.p, *self.p),
            "Ls1": loop_mutual(*self.s1, *self.s1),
            "Ls2": loop_mutual(*self.s2, *self.s2),
            "M1": loop_mutual(*self.p, *self.s1),
            "M2": loop_mutual(*self.p, *self.s2),
            "Ms12": loop_mutual(*self.s1, *self.s2),
        }

    def core_terms(self, x):
        """Extra inductances added by the core displaced x metres toward S1."""
        z = x + np.linspace(-P.CORE_LEN / 2, P.CORE_LEN / 2, self.n_slices)
        dz = z[1] - z[0]
        phi = {name: flux_through_core_slices(*coil, z)
               for name, coil in (("p", self.p), ("s1", self.s1), ("s2", self.s2))}
        c = self.chi * dz / (P.MU0 * math.pi * P.CORE_RADIUS ** 2)

        def dot(u, v):
            # trapezoidal weights at both rod ends
            w = u * v
            return c * (w.sum() - 0.5 * (w[0] + w[-1]))

        return {
            "Lp": dot(phi["p"], phi["p"]),
            "Ls1": dot(phi["s1"], phi["s1"]),
            "Ls2": dot(phi["s2"], phi["s2"]),
            "M1": dot(phi["p"], phi["s1"]),
            "M2": dot(phi["p"], phi["s2"]),
            "Ms12": dot(phi["s1"], phi["s2"]),
        }

    def inductances(self, x=0.0, with_core=True):
        core = self.core_terms(x) if with_core else {k: 0.0 for k in self.air}
        L = {k: self.air[k] + core[k] for k in self.air}
        # series-opposing secondary pair seen from the output terminals
        L["Ls"] = L["Ls1"] + L["Ls2"] - 2 * L["Ms12"]
        L["Mnet"] = L["M1"] - L["M2"]
        return L

    def resistances(self, temp_c=20.0):
        rp, lp = wire_resistance(self.p[0], temp_c)
        rs1, ls1 = wire_resistance(self.s1[0], temp_c)
        rs2, ls2 = wire_resistance(self.s2[0], temp_c)
        return {"Rp": rp, "Rs1": rs1, "Rs2": rs2, "Rs": rs1 + rs2,
                "wire_p_m": lp, "wire_s1_m": ls1, "wire_s2_m": ls2}

    def sweep(self, xs):
        rows = [self.inductances(x) for x in xs]
        return {k: np.array([r[k] for r in rows]) for k in rows[0]}


def summary():
    """Nominal parameters at the null position, used by the other scripts."""
    lv = Lvdt()
    R = lv.resistances()
    L0 = lv.inductances(0.0)
    Lair = lv.inductances(0.0, with_core=False)
    w0 = 2 * math.pi * P.F0
    out = dict(R)
    out.update({f"{k}_core": v for k, v in L0.items()})
    out.update({f"{k}_air": v for k, v in Lair.items()})
    out["k1_core"] = L0["M1"] / math.sqrt(L0["Lp"] * L0["Ls1"])
    out["k1_air"] = Lair["M1"] / math.sqrt(Lair["Lp"] * Lair["Ls1"])
    out["tau_p"] = L0["Lp"] / R["Rp"]
    out["Qp_f0"] = w0 * L0["Lp"] / R["Rp"]
    out["Qs1_f0"] = w0 * L0["Ls1"] / R["Rs1"]
    out["chi_app"], out["Nd"], out["mu_app"] = lv.chi, lv.nd, lv.mu_app
    out["f_srf_s"] = 1 / (2 * math.pi * math.sqrt(L0["Ls"] * P.C_PAR_S))
    out["layers_p"] = int(np.unique(lv.p[0]).size)
    out["layers_s"] = int(np.unique(lv.s1[0]).size)
    out["outer_radius_s"] = float(lv.s1[0].max() + P.WIRE_D_INSUL / 2)
    return lv, out


if __name__ == "__main__":
    _, s = summary()
    fmt = {
        "Rp": "ohm", "Rs1": "ohm", "Rs2": "ohm", "Rs": "ohm",
        "wire_p_m": "m", "wire_s1_m": "m",
        "Lp_air": "H", "Lp_core": "H", "Ls1_air": "H", "Ls1_core": "H",
        "Ls_core": "H", "M1_air": "H", "M1_core": "H", "M2_core": "H",
        "Ms12_core": "H", "Mnet_core": "H", "k1_air": "", "k1_core": "",
        "tau_p": "s", "Qp_f0": "", "Qs1_f0": "", "Nd": "", "mu_app": "",
        "f_srf_s": "Hz", "layers_p": "", "layers_s": "", "outer_radius_s": "m",
    }
    for key, unit in fmt.items():
        print(f"{key:>15s} = {s[key]:.5g} {unit}")
