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
