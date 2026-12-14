"""Shared helpers for the tests: repository paths and readers (standard library only)."""
import csv
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SENSOR_SWEEP = REPO / "data" / "sensor" / "exp4_secundarios.csv"
LAB = REPO / "data" / "conditioner" / "acondicionador_lab.csv"
SIM = REPO / "simulation" / "conditioner"
REPORT_MACROS = REPO / "report" / "datos.tex"


def read_csv(path):
    with Path(path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sensor_sweep():
    """Measured sweep of case study 3, setup B: x [mm] -> (V_AC, V_BC) [mV pp], sorted by x."""
    rows = read_csv(SENSOR_SWEEP)
    pts = sorted((round(float(r["x_m"]) * 1e3, 3), float(r["VAC_Vpp"]) * 1e3, float(r["VBC_Vpp"]) * 1e3)
                 for r in rows)
    return pts


def least_squares_slope(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def zero_crossing(pts):
    """Linear interpolation of the first sign change of y in a sorted list of (x, y)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if (y0 < 0) != (y1 < 0):
            return x0 - y0 * (x1 - x0) / (y1 - y0)
    raise ValueError("no zero crossing")


def report_macros():
    """Numbers of the final report, as written by report/figuras_informe.py into datos.tex."""
    text = REPORT_MACROS.read_text(encoding="utf-8")
    out = {}
    for name, value in re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}\s*$", text, re.M):
        out[name] = value.replace(r"\ensuremath{-}", "-").replace(r"\ensuremath{+}", "+")
    return out


def ltspice_measurements(log_path, name):
    """Values of one .meas over all .step runs of an LTspice log (UTF-16 or 8-bit)."""
    raw = Path(log_path).read_bytes()
    text = raw.decode("utf-16-le", errors="ignore") if b"\x00" in raw[:50] else raw.decode("latin-1")
    block = re.search(rf"Measurement: {name}\s*\n(.*?)(?:\n\s*\n|\Z)", text, re.S).group(1)
    return [float(ln.split()[1]) for ln in block.splitlines()[1:] if ln.strip()[:1].isdigit()]


def netlist_values(cir_path):
    """Component name -> value string for the two-terminal parts of an LTspice netlist."""
    vals = {}
    for ln in Path(cir_path).read_text(encoding="utf-8").splitlines():
        f = ln.split()
        if len(f) == 4 and f[0][0] in "RC":
            vals[f[0]] = f[3]
    return vals


def si(value):
    """'39k' -> 39000.0, '100n' -> 1e-7, '10Meg' -> 1e7."""
    m = re.fullmatch(r"([-+.\deE]+)(Meg|[kmunp]?)", value)
    mult = {"Meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "": 1.0}[m.group(2)]
    return float(m.group(1)) * mult
