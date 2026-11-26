# spice — LTspice checks

| File | What it checks |
| --- | --- |
| `howland_1ch.cir` | Howland source with a simple behavioural op-amp (same model as `sim/transient_check.py`). |
| `howland_1ch_opa2192.cir` | Same source with the TI OPAx192 macro-model: steps, stability on capacitive loads (`.step` on skin and cable capacitance), compliance. |
| `howland_1ch_opa2277.cir` | Same source with the TI OPAx277 model (the op-amp on the bench) on ±15 V. |
| `bench_chain_opa2277.cir` | Whole analog chain of the bench with the OPAx277: VMID, Howland, RRET, U2A/U2B measurement with clamps, window comparator. Checks ISENSE, VVL and the ±3.1 mA trip level. |
| `read_ltspice_raw.py` | Reads a binary LTspice `.raw` file and plots the skin current and the op-amp output. |
| `relay_drive.cir` | Relay coil drive of the safety sheet (5 V, E-STOP, K1 coil, flyback diode, 2N7000) with a behavioural reed relay. |
| `relay_drive_check.py` | Same check in Python: coil current, contact timing, drain voltage at turn-off. |

## TI models

The TI models are not in the repository (TI licence). Download the PSpice models from the product pages
(Design & development → Simulation models) and unzip them here:

- OPA192: https://www.ti.com/product/OPA192 → `spice/opax192_model/OPAx192.LIB`
- OPA277 (sbom063): https://www.ti.com/product/OPA2277 → `spice/opa2277_model/OPAx277.LIB`

## Running

Open a `.cir` file in LTspice (File → Open, file type *Netlists*) and press Run. The `.meas` results are in the
SPICE error log (View → SPICE Error Log). Results files (`.raw`, `.log`) are not versioned.

The bench uses the OPA2277PA (`*_opa2277.cir`); the OPA2192 files are for the PCB op-amp.

## Results (LTspice 26.1.1, 26 Nov 2026)

| Netlist | Result |
| --- | --- |
| `howland_1ch_opa2192.cir` (±18 V) | ±2.500…2.514 mA up to 6.8 kΩ total load, no overshoot for Cskin 10 nF–1 µF and Ccable 10 pF–1 nF. 10 kΩ skin: saturates at 1.67 mA (expected). |
| `howland_1ch_opa2277.cir` (±15 V, 1 kΩ) | +2.514 / −2.514 mA, no overshoot, output ±4.3 V. |
| `bench_chain_opa2277.cir` | I(RRET) +2.519 / −2.461 mA, ISENSE 0.663 / 2.614 V, VVL 1.374 / 1.926 V, trip at +3.12 / −3.11 mA, ISENSE stays within −0.29…3.57 V during a 5 mA fault. |

The asymmetry of I(RRET) comes from RGI (12 kΩ): U2A's input network adds (V(isn) − VSENSE) / 12 kΩ to the current
in RRET, i.e. about +7 µA / +49 µA. The load current itself is ±2.514 mA. It is a linear offset + gain error
(about 1 %) on the measurement, removed by the firmware calibration (test plan step 2).
