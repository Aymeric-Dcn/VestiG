"""Rough PNG preview of the generated sheets (boxes = symbol bodies), to check layout without KiCad.
Run after gen_kicad_bench.py: python3 preview_sch.py -> vestig_bench/preview/*.png"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "_sch_geometry.json")))
OUT = os.path.join(HERE, "vestig_bench", "preview")
os.makedirs(OUT, exist_ok=True)
PT = 72 / 25.4  # points per mm


def draw(key, d):
    fig = plt.figure(figsize=(297 / 25.4 * 1.6, 210 / 25.4 * 1.6))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 297); ax.set_ylim(210, 0); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((10, 10), 277, 190, fill=False, lw=0.6, ec="#a33"))
    ax.add_patch(Rectangle((177, 167), 110, 33, fill=False, lw=0.6, ec="#a33"))
    s = 1.6 * PT
    for b in d.get("bodies", []):
        ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=True, fc="#fff6d8", ec="#933", lw=0.8))
    for sh in d.get("sheets", []):
        name, x, y, w, h, pins = sh
        ax.add_patch(Rectangle((x, y), w, h, fill=True, fc="#eef4ff", ec="#539", lw=1.2))
        ax.text(x, y - 0.9, name, fontsize=1.27 * s, va="bottom")
        for n, side, py in pins:
            ax.text(x + 1 if side == "left" else x + w - 1, py, n, fontsize=1.27 * s, va="center", ha="left" if side == "left" else "right", color="#539")
    for a, b in d["wires"]:
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#080", lw=1.0)
    for x, y in d["junctions"]:
        ax.plot(x, y, "o", color="#080", ms=3)
    for x, y in d.get("pins", []):
        ax.plot(x, y, ".", color="#933", ms=1.5)
    for x, y in d.get("ncs", []):
        ax.plot(x, y, "x", color="#00a", ms=4)
    for t, x, y, size, j in d.get("texts", []):
        ax.text(x, y, t, fontsize=size * s * 0.95, va="center", ha={"left": "left", "right": "right"}.get(j, "center"), family="DejaVu Sans")
    fig.savefig(os.path.join(OUT, f"{key}.png"), dpi=110)
    plt.close(fig)


for k, d in D.items():
    draw(k, d)
print("previews in", OUT)
