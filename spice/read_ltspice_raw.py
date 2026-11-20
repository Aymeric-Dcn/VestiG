"""Read a binary LTspice .raw file (transient) and plot I(RSER) and V(out).
Usage: python3 read_ltspice_raw.py howland_1ch_opa2192.raw  -> writes howland_1ch_opa2192.png"""
import sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt


def read_raw(path):
    d = open(path, "rb").read()
    mark = "Binary:\n".encode("utf-16-le")
    i = d.find(mark)
    hdr = d[:i].decode("utf-16-le").splitlines()
    nvar = int(next(l for l in hdr if l.startswith("No. Variables")).split(":")[1])
    npts = int(next(l for l in hdr if l.startswith("No. Points")).split(":")[1])
    k = hdr.index("Variables:")
    names = [l.split("\t")[2] for l in hdr[k + 1:k + 1 + nvar]]
    dt = np.dtype([("time", "<f8")] + [(f"v{j}", "<f4") for j in range(1, nvar)])
    a = np.frombuffer(d[i + len(mark):], dtype=dt, count=npts)
    out = {"time": np.abs(a["time"])}
    for j in range(1, nvar):
        out[names[j]] = a[f"v{j}"].astype(float)
    return out


path = sys.argv[1] if len(sys.argv) > 1 else "howland_1ch_opa2192.raw"
r = read_raw(path)
t = r["time"] * 1e3
fig, ax = plt.subplots(3, 1, figsize=(8, 8))
ax[0].plot(t, r["I(RSER)"] * 1e3); ax[0].set_ylabel("Skin current (mA)")
ax[0].set_title("OPA2192 (TI model): ±2.5 mA steps")
ax[1].plot(t, r["V(out)"], c="C1"); ax[1].set_ylabel("Op-amp output (V)")
ax[1].axhline(18, c="r", ls="--", lw=.8); ax[1].axhline(-18, c="r", ls="--", lw=.8)
m = (t > 0.95) & (t < 1.15)
ax[2].plot(t[m], r["I(RSER)"][m] * 1e3, c="C2"); ax[2].set_ylabel("Step zoom (mA)")
for a in ax: a.grid(alpha=.3)
ax[2].set_xlabel("Time (ms)")
fig.tight_layout(); fig.savefig(path.replace(".raw", ".png"), dpi=140)
print("wrote", path.replace(".raw", ".png"))
