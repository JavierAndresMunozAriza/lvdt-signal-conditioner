"""Expected values for the bench tests of the two-breadboard build (LTspice).

Cases: whole circuit with sensor at +10 / -10 mm, without sensor (generator on A or B, 0.32 Vpp),
and some build faults (M1 reversed, M1 missing, R11 = 10k, D4/D5 reversed).
Usage: python prueba_protos.py
"""
import os
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# LTspice executable: default Windows install path, or the LTSPICE environment variable
LTSPICE = Path(os.environ.get("LTSPICE", Path.home() / "AppData/Local/Programs/ADI/LTspice/LTspice.exe"))
base = (HERE / "conditioner.cir").read_text(encoding="utf-8").splitlines()
drop = (".step", ".meas", ".save", ".tran", ".end", ".param", "BAC", "BBC", "RSA", "LSA", "RSB", "LSB", ".options")
core = [l for l in base if not l.startswith(drop)]
core = [l.replace("{Rf}", "127458") for l in core]


def run(name, A, B, edit=lambda l: l, extra=()):
    """A, B: peak volts of the two in-phase sources (through 50 ohm)."""
    L = [edit(l) for l in core] + [f"VA ga 0 SIN(0 {A} 10k)", f"VB gb 0 SIN(0 {B} 10k)", "RA ga a 50", "RB gb b 50", *extra,
                                   ".save V(vd) V(vs) V(c1) V(c2) V(xf) V(xg0) V(vr) V(out) V(o5)", ".tran 0 200m 190m 0.5u"]
    for s in ("vd", "vs", "vr", "out", "xf", "xg0", "c1", "c2"):
        L += [f".meas {s}_pp PP V({s})", f".meas {s}_av AVG V({s})"]
    L += [".meas ph AVG V(vd)*V(vs)", ".meas pc AVG V(c1)*V(c2)", ".end"]
    with tempfile.TemporaryDirectory() as d:
        if (HERE / "ADTL084.lib").exists():   # otherwise LTspice finds it in its own lib/sub
            (Path(d) / "ADTL084.lib").write_bytes((HERE / "ADTL084.lib").read_bytes())
        f = Path(d) / "t.cir"
        f.write_text("\n".join(L), encoding="utf-8")
        subprocess.run([str(LTSPICE), "-b", str(f)], check=True, timeout=600)
        raw = (Path(d) / "t.log").read_bytes()
    log = raw.decode("utf-16-le") if b"\x00" in raw[:200] else raw.decode("utf-8", "ignore")
    v = {k.lower(): float(x) for k, x in re.findall(r"^(\w+_\w+|ph|pc):.*?=\s*([-+.\deE]+)", log, re.M)}
    print(f"{name:34s} vd {v['vd_pp']:.2f}pp  vs {v['vs_pp']:.2f}pp  vd-vs {'FASE' if v['ph'] > 0 else 'contrafase'}  "
          f"c1 {v['c1_pp']:.1f}pp av {v['c1_av']:+.1f}  c2 {v['c2_pp']:.1f}pp av {v['c2_av']:+.1f}  c1-c2 {'fase' if v['pc'] > 0 else 'contrafase'}  "
          f"XF {v['xf_av']:+.2f}  SIGNO {v['xg0_av']:+.2f}  vr {v['vr_av']:+.2f}  Vo {v['out_av']:+.2f}")


P, N = (.268, .110), (.115, .261)
run("sensor +10", *P)
run("sensor -10", *N)
run("sin sensor, gen en A, B a tierra", .16, 0)
run("sin sensor, gen en B, A a tierra", 0, .16)
rev = lambda l: "M1 0 gq np np 2N7000" if l.startswith("M1 ") else l
run("M1 al reves, +10", *P, rev)
run("M1 al reves, -10", *N, rev)
no = lambda l: "" if l.startswith("M1 ") else l
run("M1 ausente, -10", *N, no)
run("R11 = 10k, +10", *P, lambda l: "R11 p3 c1 10k" if l.startswith("R11") else l)
dd = lambda l: "D4 o5 va 1N4148" if l.startswith("D4") else ("D5 n5 o5 1N4148" if l.startswith("D5") else l)
run("D4 y D5 al reves, +10", *P, dd)
run("R16 suelta, +10", *P, lambda l: "" if l.startswith("R16") else l)
run("R17 suelta, +10", *P, lambda l: "" if l.startswith("R17") else l)
run("R18 suelta, +10", *P, lambda l: "" if l.startswith("R18") else l)
run("R4 suelta, +10", *P, lambda l: "" if l.startswith("R4 ") else l)
run("R2 suelta, +10", *P, lambda l: "" if l.startswith("R2 ") else l)
run("A suelto, +10 (solo B)", 0, .110)
