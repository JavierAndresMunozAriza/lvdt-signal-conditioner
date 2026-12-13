"""Minimal reader for LTspice binary .raw files (transient, uncompressed: .options plotwinsize=0)."""
import numpy as np


def read_raw(path):
    data = open(path, "rb").read()
    enc = "utf-16-le" if data[1:2] == b"\x00" else "latin-1"
    marker = "Binary:\n".encode(enc)
    k = data.index(marker)
    header = data[:k].decode(enc)
    body = data[k + len(marker):]
    nvar = int(next(l for l in header.splitlines() if l.startswith("No. Variables:")).split(":")[1])
    npts = int(next(l for l in header.splitlines() if l.startswith("No. Points:")).split(":")[1])
    flags = next(l for l in header.splitlines() if l.startswith("Flags:")).lower()
    names, on = [], False
    for l in header.splitlines():
        if l.startswith("Variables:"):
            on = True
            continue
        if on and l.strip():
            names.append(l.split()[1])
    if "double" in flags:
        arr = np.frombuffer(body[: npts * nvar * 8], dtype="<f8").reshape(npts, nvar).copy()
    else:
        rec = np.dtype([("t", "<f8")] + [(f"v{i}", "<f4") for i in range(1, nvar)])
        r = np.frombuffer(body[: npts * rec.itemsize], dtype=rec)
        arr = np.column_stack([np.abs(r["t"])] + [r[f"v{i}"].astype(float) for i in range(1, nvar)])
    arr[:, 0] = np.abs(arr[:, 0])
    return {n.lower(): arr[:, i] for i, n in enumerate(names)}
