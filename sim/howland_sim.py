"""
Phase 1 - DC simulation of a single-channel improved Howland current source for GVS.

Nodal model (finite-gain op-amp, output clipped at the rails), no SPICE needed.
Topology (differential input):

    VCMD --R1--+-- P (+ input)           VMID --R3--+-- N (- input)
               |                                    |
               R2                                   R4
               |                                    |
    Vo --Rs----+-- L (active electrode)             Vo (op-amp output)
               |
              RL (skin + electrodes) --> return electrode

Balance condition: R1 = R3 and R2 = R4 - Rs
Ideal output current: I = (VCMD - VMID) * R4 / (R3 * Rs)

Usage: python3 howland_sim.py   -> writes the figures and results.md into ./out/
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- parameters
NOM = dict(R1=66.3e3, R3=66.3e3, R4=10.1e3, R2=10.0e3, Rs=100.0)  # R1 = R3 = 3 x 22.1k, R4 = 10k + 100R (0.1 % MRA0207)
VREF = 1.65          # mid-scale of a 3.3 V DAC (VMID)
VIN_MIN, VIN_MAX = 0.0, 3.3
A_OL = 10 ** (120 / 20)   # open-loop gain: OPAx192 datasheet minimum at 2 kOhm (134 dB typ.)
HEADROOM = 0.5            # output-to-rail margin: OPAx192 datasheet, 500 mV typ. at 2 kOhm
I_TARGET = 2.5e-3
I_TRIP = 3.0e-3           # target hardware trip level


def solve(Vinp, R, RL, Vsupply=18.0, A=A_OL, Vref=VREF):
    """Returns (I_load, Vo, VL, saturated)."""
    R1, R2, R3, R4, Rs = R["R1"], R["R2"], R["R3"], R["R4"], R["Rs"]
    M = np.array([
        [-1 / R1 - 1 / R2, 0, 1 / R2, 0],
        [0, -1 / R3 - 1 / R4, 0, 1 / R4],
        [1 / R2, 0, -1 / Rs - 1 / R2 - 1 / RL, 1 / Rs],
        [A, -A, 0, -1],
    ])
    b = np.array([-Vinp / R1, -Vref / R3, 0, 0])
    VP, VN, VL, Vo = np.linalg.solve(M, b)
    vsat = Vsupply - HEADROOM
    if abs(Vo) <= vsat:
        return VL / RL, Vo, VL, False
    Vo = np.sign(Vo) * vsat           # output stuck at the rail: solve P and L only
    M2 = np.array([[-1 / R1 - 1 / R2, 1 / R2],
                   [1 / R2, -1 / Rs - 1 / R2 - 1 / RL]])
    b2 = np.array([-Vinp / R1, -Vo / Rs])
    VP, VL = np.linalg.solve(M2, b2)
    return VL / RL, Vo, VL, True


def ideal_gain(R):
    return R["R4"] / (R["R3"] * R["Rs"])  # A/V


def zout(R, Vin=VIN_MAX):
    """Output impedance: change of VL / change of I between two loads."""
    i1, _, v1, _ = solve(Vin, R, 1e3)
    i2, _, v2, _ = solve(Vin, R, 5e3)
    return abs((v2 - v1) / (i2 - i1)) if i1 != i2 else np.inf


def jitter(tol, rng):
    return {k: v * (1 + rng.uniform(-tol, tol)) for k, v in NOM.items()}


res = {}

# ------------------------------------------------ 1. transfer and linearity
vin = np.linspace(VIN_MIN, VIN_MAX, 67)
fig, ax = plt.subplots(figsize=(7, 4.2))
for RL in [500, 2e3, 5e3, 10e3]:
    I = [solve(v, NOM, RL)[0] * 1e3 for v in vin]
    ax.plot(vin, I, label=f"load {RL/1e3:g} kΩ")
ax.axhline(I_TRIP * 1e3, ls="--", c="r", lw=1)
ax.axhline(-I_TRIP * 1e3, ls="--", c="r", lw=1)
ax.text(0.05, I_TRIP * 1e3 + 0.1, "hardware trip ±3 mA", color="r", fontsize=9)
ax.set_xlabel("Command voltage VCMD (V)  -  VMID = 1.65 V")
ax.set_ylabel("Electrode current (mA)")
ax.set_title("Transfer (±18 V supply): ±2.5 mA, independent of the skin up to ~7 kΩ")
ax.grid(alpha=.3); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/1_transfer.png", dpi=150); plt.close(fig)

res["I_fs_ideal_mA"] = ideal_gain(NOM) * (VIN_MAX - VREF) * 1e3
res["I_fs_sim_mA_1k"] = solve(VIN_MAX, NOM, 1e3)[0] * 1e3

# ------------------------------------------------ 2. compliance (maximum load)
fig, ax = plt.subplots(figsize=(7, 4.2))
RLs = np.linspace(100, 20e3, 400)
for vs, c in [(18.0, "C0"), (15.0, "C1"), (12.0, "C2")]:
    I = np.array([solve(VIN_MAX, NOM, r, Vsupply=vs)[0] for r in RLs]) * 1e3
    ax.plot(RLs / 1e3, I, c=c, label=f"supply ±{vs:g} V")
    ok = RLs[np.abs(I - res["I_fs_sim_mA_1k"]) < 0.01 * res["I_fs_sim_mA_1k"]]
    res[f"RL_max_kohm_{vs:g}V"] = ok.max() / 1e3
ax.set_xlabel("Skin + electrode impedance (kΩ)")
ax.set_ylabel("Full-scale current reached (mA)")
ax.set_title("Compliance: beyond it the source saturates and the current drops")
ax.grid(alpha=.3); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/2_compliance.png", dpi=150); plt.close(fig)

# OPA2277 (not rail-to-rail, output ~1.5 V from the rails) on a ±15 V supply
_h = HEADROOM
HEADROOM = 1.5
_I = np.array([solve(VIN_MAX, NOM, r, Vsupply=15.0)[0] for r in RLs]) * 1e3
res["RL_max_kohm_15V_opa2277"] = RLs[np.abs(_I - res["I_fs_sim_mA_1k"]) < 0.01 * res["I_fs_sim_mA_1k"]].max() / 1e3
HEADROOM = _h

# ------------------------------------------------ 3. Monte Carlo on tolerances
rng = np.random.default_rng(1)
mc = {}
for tol, lab in [(0.001, "0.1 %"), (0.01, "1 %")]:
    errs, zs = [], []
    for _ in range(3000):
        R = jitter(tol, rng)
        i = solve(VIN_MAX, R, 2e3)[0]
        errs.append((i / (ideal_gain(NOM) * (VIN_MAX - VREF)) - 1) * 100)
        zs.append(zout(R))
    mc[lab] = (np.array(errs), np.array(zs))
    res[f"err_p99_pct_{lab}"] = np.percentile(np.abs(errs), 99)
    res[f"zout_p1_kohm_{lab}"] = np.percentile(zs, 1) / 1e3

fig, axs = plt.subplots(1, 2, figsize=(9, 3.8))
for lab, (e, z) in mc.items():
    axs[0].hist(e, bins=60, alpha=.6, label=f"{lab} resistors")
    axs[1].hist(np.log10(np.clip(z, 1, 1e12)), bins=60, alpha=.6, label=f"{lab} resistors")
axs[0].set_xlabel("Full-scale current error (%)"); axs[0].legend(fontsize=8)
axs[1].set_xlabel("log10 output impedance (Ω)"); axs[1].legend(fontsize=8)
for a in axs: a.grid(alpha=.3)
fig.suptitle("Monte Carlo, 3000 draws: resistor matching sets the quality")
fig.tight_layout(); fig.savefig(f"{OUT}/3_montecarlo.png", dpi=150); plt.close(fig)

# ------------------------------------------------ 4. faults
# a) DAC stuck at 0 or 3.3 V -> current bounded by design
res["I_dac_stuck_mA"] = max(abs(solve(v, NOM, 1e3)[0]) for v in (0.0, 3.3)) * 1e3


# b) op-amp output shorted to a rail: the output is no longer controlled
def fault_rail(RL, vs=18.0):
    Vo = vs - HEADROOM
    M2 = np.array([[-1 / NOM["R1"] - 1 / NOM["R2"], 1 / NOM["R2"]],
                   [1 / NOM["R2"], -1 / NOM["Rs"] - 1 / NOM["R2"] - 1 / RL]])
    VP, VL = np.linalg.solve(M2, np.array([-VREF / NOM["R1"], -Vo / NOM["Rs"]]))
    return VL / RL


RLf = np.linspace(300, 20e3, 300)
If = np.array([fault_rail(r) for r in RLf]) * 1e3
res["I_opamp_fault_1k_mA"] = fault_rail(1e3) * 1e3
res["I_opamp_fault_500_mA"] = fault_rail(500) * 1e3
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.plot(RLf / 1e3, If, c="C3", label="op-amp stuck at the +18 V rail")
ax.axhline(I_TRIP * 1e3, c="C2", ls="--", label="hardware trip level (3 mA)")
ax.set_xlabel("Skin + electrode impedance (kΩ)"); ax.set_ylabel("Current (mA)")
ax.set_title("Op-amp fault: only an independent cut-off protects")
ax.grid(alpha=.3); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/4_opamp_fault.png", dpi=150); plt.close(fig)

# ------------------------------------------------ summary
md = f"""# Simulation results - single-channel Howland source

Values: R1 = R3 = 66.3 kΩ (3 x 22.1 kΩ), R4 = 10.1 kΩ (10 kΩ + 100 Ω), R2 = 10 kΩ, Rs = 100 Ω, VMID = 1.65 V,
command 0-3.3 V, op-amp gain 120 dB (datasheet minimum), output {HEADROOM} V from the rails.

| Quantity | Value |
| --- | --- |
| Full-scale current (theory) | ±{res['I_fs_ideal_mA']:.3f} mA |
| Full-scale current, simulated (1 kΩ load) | ±{res['I_fs_sim_mA_1k']:.3f} mA |
| Max load at full scale, ±18 V supply | {res['RL_max_kohm_18V']:.1f} kΩ |
| Max load at full scale, ±15 V supply (TMA 0515D) | {res['RL_max_kohm_15V']:.1f} kΩ |
| Max load at full scale, ±15 V supply, OPA2277 (bench) | {res['RL_max_kohm_15V_opa2277']:.1f} kΩ |
| Max load at full scale, ±12 V supply | {res['RL_max_kohm_12V']:.1f} kΩ |
| Current error (99th percentile), 0.1 % resistors | {res['err_p99_pct_0.1 %']:.2f} % |
| Current error (99th percentile), 1 % resistors | {res['err_p99_pct_1 %']:.2f} % |
| Output impedance (1st percentile), 0.1 % resistors | {res['zout_p1_kohm_0.1 %']:.0f} kΩ |
| Output impedance (1st percentile), 1 % resistors | {res['zout_p1_kohm_1 %']:.0f} kΩ |
| Max current with the DAC stuck at 0 or 3.3 V | {res['I_dac_stuck_mA']:.2f} mA |
| Current with the op-amp stuck at a rail, 1 kΩ load | {res['I_opamp_fault_1k_mA']:.1f} mA |
| Current with the op-amp stuck at a rail, 500 Ω load | {res['I_opamp_fault_500_mA']:.1f} mA |

## Take-aways

1. The values bound the current: even a DAC stuck at either end cannot exceed full scale.
2. An op-amp fault (output stuck at a rail) pushes more than 10 mA into a low-impedance skin.
   The independent hardware cut-off (comparator + normally-open relay) is therefore not optional.
3. 0.1 % resistors are required: with 1 % parts the output impedance collapses and the current
   depends on the skin.
4. With the unregulated ±15 V supply (TMA 0515D) the compliance stays adequate for gel
   electrodes; the real skin + electrode impedance must be measured on the bench.

## Model limits

Static (DC) model: it sees neither the op-amp stability on a capacitive load (skin ≈ R // C)
nor the bandwidth. `transient_check.py` replays the netlist `spice/howland_1ch.cir`
with a one-pole op-amp (GBW 10 MHz). A real op-amp has more poles: stability is confirmed
in LTspice with the TI OPA2192 macro-model (`spice/howland_1ch_opa2192.cir`), then on the bench.

## Parts chosen for the breadboard bench

- Op-amp: OPA2277PA (DIP-8, ±18 V) for the bench; OPA2192 (SMD) for the PCB.
- Resistors: 0.1 % metal film (Arcol MRA0207), values above.
- Supply: TMA 0515D (±15 V isolated, 1 W) from 5 V.
"""
with open(f"{OUT}/results.md", "w") as f:
    f.write(md)
print(md)
