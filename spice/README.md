# spice — LTspice checks

| File | What it checks |
| --- | --- |
| `howland_1ch.cir` | Howland source with a simple behavioural op-amp (same model as `sim/transient_check.py`). |
| `howland_1ch_opa2192.cir` | Same source with the TI OPAx192 macro-model: steps, stability on capacitive loads (`.step` on skin and cable capacitance), compliance. |
| `read_ltspice_raw.py` | Reads a binary LTspice `.raw` file and plots the skin current and the op-amp output. |
| `relay_drive.cir` | Relay coil drive of the safety sheet (5 V, E-STOP, K1 coil, flyback diode, 2N7000) with a behavioural reed relay. |
| `relay_drive_check.py` | Same check in Python: coil current, contact timing, drain voltage at turn-off. |

## TI model

The OPAx192 model is not in the repository (TI licence). Download the *OPA192 PSpice model* from
https://www.ti.com/product/OPA192 (Design & development → Simulation models) and unzip it into `spice/opax192_model/`
so that `spice/opax192_model/OPAx192.LIB` exists.

## Running

Open a `.cir` file in LTspice (File → Open, file type *Netlists*) and press Run. The `.meas` results are in the
SPICE error log (View → SPICE Error Log). Results files (`.raw`, `.log`) are not versioned.

The bench uses the OPA2277PA; the OPA2192 model is used because it is the PCB op-amp and its model was validated first.
A run with the OPA2277 model is still to do.
