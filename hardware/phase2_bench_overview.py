"""Phase 2 bench — overview schematic (not a KiCad schematic, a readable map of the hardware).
Run: python3 phase2_bench_overview.py  -> phase2_bench_overview.png / .pdf
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

fig, ax = plt.subplots(figsize=(16.54, 11.69))  # A3 landscape
ax.set_xlim(0, 165); ax.set_ylim(0, 117); ax.axis("off")
INK, NET, SAFE, MCU = "#222222", "#1f5fa8", "#b3261e", "#2e7d32"
FS = 8.5


def wire(*pts, c=INK, lw=1.3, ls="-"):
    xs, ys = zip(*pts); ax.plot(xs, ys, c=c, lw=lw, ls=ls, solid_capstyle="round")


def dot(x, y): ax.plot(x, y, "o", c=INK, ms=4)


def text(x, y, s, **kw):
    kw.setdefault("fontsize", FS); kw.setdefault("color", INK)
    ax.text(x, y, s, **kw)


def resistor(x1, y1, x2, y2, label, above=True):
    p1, p2 = np.array([x1, y1], float), np.array([x2, y2], float)
    d = p2 - p1; L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]])
    a, b = p1 + u * L * 0.2, p1 + u * L * 0.8
    pts = [p1, a]
    k = 8
    for i in range(1, k):
        pts.append(a + (b - a) * i / k + n * (1.2 if i % 2 else -1.2))
    pts += [b, p2]
    wire(*[tuple(p) for p in pts])
    m = (p1 + p2) / 2 + n * (2.6 if above else -3.6)
    text(m[0], m[1], label, ha="center", va="center", fontsize=FS - 0.5)


def opamp(x0, y, name):
    ax.add_patch(Polygon([(x0, y + 6), (x0, y - 6), (x0 + 12, y)], closed=True, fill=False, ec=INK, lw=1.4))
    text(x0 + 1, y + 2.2, "−", fontsize=10); text(x0 + 1, y - 4.2, "+", fontsize=10)
    text(x0 + 4.5, y - 0.8, name, fontsize=FS - 1)
    return (x0, y + 3), (x0, y - 3), (x0 + 12, y)


def box(x, y, w, h, title, lines, c=INK, title_c=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fill=False, ec=c, lw=1.4))
    text(x + 1.2, y + h - 2.6, title, fontweight="bold", color=title_c or c, fontsize=FS + 0.5)
    for i, l in enumerate(lines):
        text(x + 1.2, y + h - 6 - 3.1 * i, l, fontsize=FS - 0.5)


def net(x, y, name, ha="left", c=NET):
    text(x, y, name, ha=ha, va="center", color=c, fontweight="bold", fontsize=FS)


def gnd(x, y):
    wire((x, y), (x, y - 2)); wire((x - 2.2, y - 2), (x + 2.2, y - 2)); wire((x - 1.4, y - 2.8), (x + 1.4, y - 2.8)); wire((x - 0.6, y - 3.6), (x + 0.6, y - 3.6))


# ---------------------------------------------------------------- title
text(4, 112, "VestiG — Phase 2 single-channel bench (dummy load only, NOT isolated: never connect to a person)",
     fontsize=13, fontweight="bold")
text(4, 108.3, "Overview schematic. Values from docs/phase2_bench_design.md. Blue = net names (same name = same wire). "
     "Red = safety path, works without the MCU.", fontsize=FS + 0.5, color="#555555")

# ---------------------------------------------------------------- power + MCU
box(4, 86, 33, 18, "Power", ["NUCLEO USB 5V → Traco TMA 0515D → ±15 V", "10 µF + 100 nF on each rail, 100 nF per IC",
                              "NUCLEO 3V3 → DAC VREF and VMID divider", "Check TMA output unloaded < ±20 V first"])
box(4, 30, 26, 52, "NUCLEO-F072RB", ["PA5  D13  SPI SCK", "PA7  D11  SPI MOSI", "PB6  D10  DAC CS", "",
                                     "PA0  A0   ADC ← ISENSE", "PA1  A1   ADC ← VVL", "",
                                     "PA9  D8   ENABLE →", "PA8  D7   FAULT_IN ←", "", "Firmware: Latorre tutos",
                                     "+ watchdog (ramp to 0", "  in 200 ms without frames)"], c=MCU, title_c=MCU)

# DAC
box(36, 66, 20, 14, "U5 MCP4922", ["12-bit DAC, ch A", "VREF = 3V3", "LDAC → GND"])
wire((30, 73), (36, 73)); text(30.5, 74, "SPI", fontsize=FS - 1, color=MCU)
wire((56.6, 75), (62, 75))

# VMID buffer
o_inn, o_inp, o_out = opamp(56, 100, "U1B")
wire((68, 100), (71, 100), (71, 105), (53, 105), (53, 103), o_inn)
wire((49, 97), o_inp); net(48.5, 97, "3V3 → 10k/10k", ha="right", c=INK)
net(72, 100, "VMID = 1.65 V")
text(52, 92, "divider 0.1 %, follower", fontsize=FS - 1.5)

# ---------------------------------------------------------------- Howland U1A
inn, inp, out = opamp(80, 78, "U1A")
text(79, 70, "OPA2277 (U1)", fontsize=FS - 1, color="#555555")
net(61.5, 81, "VMID", ha="right")
resistor(62, 81, 74, 81, "R3 66.3k (3×22.1k)")
wire((74, 81), inn); dot(76, 81)
net(57.5, 77.5, "VCMD")
resistor(62, 75, 74, 75, "R1 66.3k (3×22.1k)", above=False)
wire((74, 75), inp); dot(76, 75)
# R4 + Cf feedback
wire((76, 81), (76, 91)); resistor(76, 91, 96, 91, "R4 10.1k (10k+100R) ∥ C13 100p")
wire((96, 91), (96, 78)); wire(out, (96, 78)); dot(96, 78)
# Rs
resistor(96, 78, 108, 78, "Rs 100R"); dot(110, 78); wire((108, 78), (110, 78))
text(109, 80.5, "L", fontsize=FS, fontweight="bold")
# R2 positive feedback
wire((76, 75), (76, 64)); resistor(76, 64, 110, 64, "R2 10k", above=False); wire((110, 64), (110, 78))
text(60, 51, "I = (VCMD − VMID)·R4 / (R3·Rs) = ±2.51 mA for VCMD 0…3.3 V", fontsize=FS, fontweight="bold")
text(60, 48, "All five resistors 0.1 % (Arcol MRA0207). Stuck DAC cannot exceed full scale.", fontsize=FS - 0.5)

# ---------------------------------------------------------------- relay contact + load
wire((110, 78), (116, 78))
wire((116, 78), (121, 81.5), c=SAFE, lw=1.8); dot(116, 78); dot(122, 78)
wire((122, 78), (128, 78))
text(104, 84, "K1 reed (NO)", color=SAFE, fontsize=FS, fontweight="bold")
wire((119, 80), (119, 92), c=SAFE, ls="--", lw=1)  # mechanical link to coil
# coil drive (top right)
box(112, 92, 38, 13, "Relay drive", ["5V → E-STOP (NC) → K1 coil 500R → Q1 2N7000", "1N4148 across coil, green LED = output ON",
                                      "Q1 gate ← OK·EN"], c=SAFE, title_c=SAFE)
net(151.5, 94, "OK·EN", c=SAFE)
# load
dot(128, 78); text(129, 80, "LOAD+", fontweight="bold"); net(129.5, 74.5, "VLOAD")
wire((128, 78), (128, 72))
ax.add_patch(FancyBboxPatch((123, 60), 10, 12, boxstyle="round,pad=0.2", fill=False, ec=INK, lw=1.4, ls="--"))
text(134.5, 69, "Dummy load", fontweight="bold"); text(134.5, 66, "1k, 4.7k, 10k,", fontsize=FS - 1)
text(134.5, 63.5, "4.7k ∥ 100 nF, open, short", fontsize=FS - 1)
wire((128, 60), (128, 54)); dot(128, 54); text(129, 55.5, "LOAD−", fontweight="bold"); net(126.5, 55.5, "VSENSE", ha="right")
resistor(128, 54, 128, 42, ""); gnd(128, 42)
text(131, 49.5, "RRET 100R 0.1 %", fontsize=FS - 0.5)
text(131, 46.5, "= real load current, ±0.25 V FS", fontsize=FS - 1)

# ---------------------------------------------------------------- bottom row: measurement + safety
y0, h = 5, 26
box(36, y0, 30, h, "U2A current sense", ["Inverting + offset, Rg 12k, Rf 47k", "+in: VMID via 47k/12k divider",
                                          "ISENSE = 1.65 − 3.92·VSENSE", "→ 10k + 1N4148 clamps → PA0"])
net(37, y0 + h + 2, "in: VSENSE"); net(65, y0 + h + 2, "out: ISENSE", ha="right")
box(69, y0, 28, h, "U2B load voltage", ["Rg 1M, Rf 100k (−0.1)", "+in: VMID via 100k/1M",
                                         "VVL = 1.65 − 0.1·VLOAD", "→ 10k + clamps → PA1"])
net(70, y0 + h + 2, "in: VLOAD"); net(96, y0 + h + 2, "out: VVL", ha="right")
box(100, y0, 30, h, "U3 LM393 window", ["5 V supply, thresholds from 3V3", "1.5k / 8.2k / 1.5k → 0.44 V, 2.86 V",
                                         "trip at ±3.1 mA", "open collector, 10k pull-up to 5 V"], c=SAFE, title_c=SAFE)
net(101, y0 + h + 2, "in: ISENSE", c=SAFE); net(129, y0 + h + 2, "FAULT_N", ha="right", c=SAFE)
box(133, y0, 29, h, "U4 74HCT00 latch + AND", ["N1/N2: SR latch, OK = N2", "1 µF on FAULT_N → powers up FAULTED",
                                                "RESET button re-arms", "N3/N4: OK AND ENABLE → OK·EN",
                                                "red LED on N1, N1 → PA8 (10k/18k)"], c=SAFE, title_c=SAFE)
net(134, y0 + h + 2, "FAULT_N, ENABLE", c=SAFE); net(161, y0 + h + 2, "OK·EN", ha="right", c=SAFE)

text(4, 1.2, "Three ways to open the output without firmware: over-current latch (U3/U4), E-STOP in the coil path, ENABLE low "
     "(100k pull-down, MCU in reset).", fontsize=FS + 0.5, color=SAFE, fontweight="bold")

fig.savefig("phase2_bench_overview.png", dpi=170, bbox_inches="tight")
fig.savefig("phase2_bench_overview.pdf", bbox_inches="tight")
print("ok")
