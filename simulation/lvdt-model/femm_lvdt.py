"""FEMM 4.2 axisymmetric model of the LVDT (optional, Windows only).

Requirements: FEMM 4.2 (https://www.femm.info) and `pip install pyfemm`.
NOT executed while preparing the report (FEMM was not installed): run it, then
compare femm_resultados.csv against resultados_modelo.json / the lab data.

For each core position x it solves the time-harmonic problem at f0 with 1 A in the
primary and the secondaries open (0 A), and reads the flux linkage of each circuit:
    Lp = lambda_p / Ip,   M1 = lambda_s1 / Ip,   M2 = lambda_s2 / Ip.
Geometry and materials come from parametros.py (lengths converted to mm).
"""

import csv
import math
from pathlib import Path

import femm  # pyfemm

import parametros as P
from modelo_bobinado import coil_turns

MM = 1e3
OUT = Path(__file__).resolve().parent / "femm_resultados.csv"
CORE_GROUP = 1


def coil_box(z_centre, length, n_turns):
    radii, _ = coil_turns(z_centre, length, n_turns)
    r_out = radii.max() + P.WIRE_D_INSUL / 2
    return (P.R_BOBBIN * MM, (z_centre - length / 2) * MM,
            r_out * MM, (z_centre + length / 2) * MM)


def add_coil(box, circuit, turns):
    r1, z1, r2, z2 = box
    femm.mi_drawrectangle(r1, z1, r2, z2)
    femm.mi_addblocklabel((r1 + r2) / 2, (z1 + z2) / 2)
    femm.mi_selectlabel((r1 + r2) / 2, (z1 + z2) / 2)
    femm.mi_setblockprop("Cu", 1, 0, circuit, 0, 0, turns)
    femm.mi_clearselected()


def build():
    femm.openfemm()
    femm.newdocument(0)
    femm.mi_probdef(P.F0, "millimeters", "axi", 1e-8, 0, 30)
    femm.mi_getmaterial("Air")
    # name, mu_x, mu_y, Hc, J, sigma[MS/m], lam_d, phi_hmax, lam_fill, lam_type,
    # phi_hx, phi_hy, n_strands, wire_d[mm]  (lam_type 3 = magnet wire)
    femm.mi_addmaterial("Cu", 1, 1, 0, 0, 58, 0, 0, 1, 3, 0, 0, 1, P.WIRE_D_BARE * MM)
    # soft-iron wire bundle modelled as an equivalent isotropic non-conductive material
    femm.mi_addmaterial("SoftIron", P.MU_R_CORE, P.MU_R_CORE, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0)
    femm.mi_addcircprop("P", 1, 1)
    femm.mi_addcircprop("S1", 0, 1)
    femm.mi_addcircprop("S2", 0, 1)

    zp, zs1, zs2 = P.section_centres()
    add_coil(coil_box(zp, P.LEN_P, P.NP), "P", P.NP)
    add_coil(coil_box(zs1, P.LEN_S, P.NS), "S1", P.NS)
    add_coil(coil_box(zs2, P.LEN_S, P.NS), "S2", P.NS)

    rc, h = P.CORE_RADIUS * MM, P.CORE_LEN * MM / 2
    femm.mi_drawrectangle(0, -h, rc, h)
    femm.mi_addblocklabel(rc / 2, 0)
    femm.mi_selectlabel(rc / 2, 0)
    femm.mi_setblockprop("SoftIron", 1, 0, "<None>", 0, CORE_GROUP, 0)
    femm.mi_clearselected()
    femm.mi_selectrectangle(-0.01, -h - 0.01, rc + 0.01, h + 0.01, 4)
    femm.mi_setgroup(CORE_GROUP)
    femm.mi_clearselected()

    femm.mi_makeABC(7, 6 * (P.LEN_P / 2 + P.GAP + P.LEN_S) * MM, 0, 0, 0)
    femm.mi_addblocklabel(P.BORE_RADIUS * MM + 0.2, 0)          # air (bore + outside)
    femm.mi_selectlabel(P.BORE_RADIUS * MM + 0.2, 0)
    femm.mi_setblockprop("Air", 1, 0, "<None>", 0, 0, 0)
    femm.mi_clearselected()
    femm.mi_saveas(str(Path(__file__).resolve().parent / "lvdt.fem"))


def solve_position():
    femm.mi_analyze(1)
    femm.mi_loadsolution()
    ip = femm.mo_getcircuitproperties("P")
    s1 = femm.mo_getcircuitproperties("S1")
    s2 = femm.mo_getcircuitproperties("S2")
    femm.mo_close()
    i = ip[0]
    return {"Lp": (ip[2] / i).real, "M1": (s1[2] / i).real, "M2": (s2[2] / i).real}


def main():
    build()
    xs_mm = [round(-P.X_MAX * MM + k * P.X_STEP * MM, 3)
             for k in range(int(round(2 * P.X_MAX / P.X_STEP)) + 1)]
    pos = 0.0
    rows = []
    for x in xs_mm:
        femm.mi_selectgroup(CORE_GROUP)
        femm.mi_movetranslate(0, x - pos)
        femm.mi_clearselected()
        pos = x
        r = solve_position()
        r["x_mm"] = x
        r["Mnet"] = r["M1"] - r["M2"]
        rows.append(r)
        print(f"x={x:+6.2f} mm  Lp={r['Lp']*1e3:.4f} mH  Mnet={r['Mnet']*1e3:+.4f} mH")
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["x_mm", "Lp", "M1", "M2", "Mnet"])
        w.writeheader()
        w.writerows(rows)
    femm.closefemm()
    print(f"written {OUT.name}; slope near null = "
          f"{(rows[len(rows)//2 + 2]['Mnet'] - rows[len(rows)//2 - 2]['Mnet']) / (4 * P.X_STEP * MM) * 1e3:.4f} mH/mm"
          f"  (math check: {math.isfinite(rows[0]['Mnet'])})")


if __name__ == "__main__":
    main()
