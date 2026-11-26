# Phase 2 — Bench bring-up and test procedure

Step-by-step procedure for the single-channel bench (`hardware/vestig_bench/`). Build and test **block by block, in this
order**: each step only adds parts that the previous steps have validated. Fill in the *Measured* column and tick *OK*.
Expected values come from the hand calculations of `docs/report/phase2_schematic.pdf` and the LTspice runs (`spice/README.md`).

Steps 0 to 6 need **no firmware**: the DAC output is replaced by a jumper. Step 7 needs the bench firmware.

> **Safety.** The bench is powered from the PC through USB and is not isolated. Dummy loads only (resistors, capacitors).
> Nothing connected to a person, ever, at this phase.

Date: ............ Tester: ............ Firmware version (step 7): ............

## Equipment

- Multimeter (V, mA, Ω, diode test), ideally a second one for current in series with the load
- NUCLEO-F072RB with its USB cable (5 V and 3.3 V source)
- Dummy loads: 1 kΩ, 4.7 kΩ, 10 kΩ, 4.7 kΩ ∥ 100 nF
- Test resistors: 1 kΩ (to +5 V) and 3.3 kΩ (to −15 V) for fault injection; jumper wires
- Oscilloscope if available (steps 4 and 6)

## Step 0 — Parts check (nothing powered)

| # | Check | Expected | Measured | OK |
| --- | --- | --- | --- | --- |
| 0.1 | K1 coil, pins 2–6 | ≈ 500 Ω | | ☐ |
| 0.2 | K1 pins 1–14 and 7–8 | 0 Ω | | ☐ |
| 0.3 | K1 pins 1–7, coil off | open | | ☐ |
| 0.4 | K1 pins 1–7, 5 V on pins 2–6 | 0 Ω (click) | | ☐ |
| 0.5 | Q1, Q2 2N7000 pinout (diode test: body diode S→D) | pin 1 = S, 2 = G, 3 = D | | ☐ |
| 0.6 | R1 chain (3 × 22.1 kΩ) end to end | 66.30 kΩ ± 0.07 kΩ | | ☐ |
| 0.7 | R3 chain (3 × 22.1 kΩ) end to end | same as 0.6, within 0.1 % of it | | ☐ |
| 0.8 | R4a + R4b in series | 10.10 kΩ ± 0.01 kΩ | | ☐ |
| 0.9 | R2, RS, RRET | 10.00 kΩ, 100.0 Ω, 100.0 Ω (0.1 %) | | ☐ |
| 0.10 | Supply pins of every IC position on the breadboard, to GND | no short | | ☐ |

The current source accuracy depends on 0.6–0.9 matching. Note the measured values: they are the calibration inputs.

## Step 1 — Power (U6 only, no other IC inserted)

| # | Check | Expected | Measured | OK |
| --- | --- | --- | --- | --- |
| 1.1 | +5V at U6 pin 1 | 4.75 … 5.25 V | | ☐ |
| 1.2 | +15V rail, **no load** | +15 … +17 V, **must be < +20 V** | | ☐ |
| 1.3 | −15V rail, **no load** | −15 … −17 V, **must be > −20 V** | | ☐ |
| 1.4 | +15V / −15V with a 4.7 kΩ resistor on each rail | ≈ ±15 V | | ☐ |
| 1.5 | +3V3 (NUCLEO) | 3.25 … 3.35 V | | ☐ |

**Stop if 1.2 or 1.3 is beyond ±20 V**: the OPA2277 absolute maximum would be exceeded.

## Step 2 — VMID (RD1, RD2, U1 inserted, U1A inputs left as wired)

| # | Check | Expected | Measured | OK |
| --- | --- | --- | --- | --- |
| 2.1 | U1 pin 8 / pin 4 | +15 V / −15 V | | ☐ |
| 2.2 | VDIV (U1 pin 5) | 1.650 V ± 5 mV (half of +3V3) | | ☐ |
| 2.3 | VMID (U1 pin 7) | = VDIV ± 1 mV | | ☐ |

## Step 3 — Safety logic, static (U3, U4, Q1, Q2, K1 coil, LEDs, switches; no load current yet)

Do this before the current source output tests: the load is only connected when the relay is closed.
ENABLE comes from a jumper: to GND (off) or to +3V3 (on). Leave the NUCLEO PA9 pin disconnected for now.

| # | Check | Expected | Measured | OK |
| --- | --- | --- | --- | --- |
| 3.1 | VTH_HI (U3 pin 3) | 2.857 V | | ☐ |
| 3.2 | VTH_LO (U3 pin 6) | 0.442 V | | ☐ |
| 3.3 | Power-up (unplug / replug USB) | red LED on, green LED off, K1 open | | ☐ |
| 3.4 | FAULT_IN at power-up | ≈ 3.2 V (latch FAULTED) | | ☐ |
| 3.5 | Press RESET, ENABLE = GND | red LED off, green off, K1 open | | ☐ |
| 3.6 | ENABLE = +3V3 | green LED on, K1 closed (1–7 = 0 Ω), coil current ≈ 10 mA | | ☐ |
| 3.7 | Press E-STOP | green off, K1 open; back on when released | | ☐ |
| 3.8 | ENABLE back to GND | green off, K1 open | | ☐ |
| 3.9 | Force FAULT_N low (jumper U3 pin 1 to GND), ENABLE = +3V3 | red on, K1 open, stays latched after removing the jumper | | ☐ |
| 3.10 | **Q2 test**: FAULT_N held low **and** RESET held down, ENABLE = +3V3 | K1 stays open (both LEDs may show odd states) | | ☐ |

## Step 4 — Current source and measurement (U1A, U2, dummy load)

VCMD comes from a jumper instead of the DAC: to +3V3 (+2.51 mA), to VMID (0 mA), or to GND (−2.51 mA).
Leave U5 (MCP4922) out, or disconnect its pin 14 from VCMD. Re-arm with RESET, ENABLE = +3V3.
Measure the current with a multimeter in series with the dummy load, and VSENSE across RRET.

Load **1 kΩ**:

| # | VCMD | Expected I | Measured I | Expected VSENSE | Measured | Expected ISENSE | Measured | Expected VVL | Measured | OK |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4.1 | +3V3 | +2.51 mA | | +0.251 V | | 0.66 V | | 1.37 V | | ☐ |
| 4.2 | VMID | 0.00 mA (± 0.02) | | 0.000 V | | 1.65 V | | 1.65 V | | ☐ |
| 4.3 | GND | −2.51 mA | | −0.251 V | | 2.62 V | | 1.93 V | | ☐ |

ISENSE carries a ≈ 1 % offset/gain error from RGI loading RRET (see `spice/README.md`): it is calibrated in step 7.

Other loads, VCMD = +3V3:

| # | Load | Expected I | Measured I | Expected op-amp output (U1 pin 1) | Measured | OK |
| --- | --- | --- | --- | --- | --- | --- |
| 4.4 | 4.7 kΩ | +2.51 mA (compliance limit ≈ 5.3 kΩ) | | ≈ +12.6 V | | ☐ |
| 4.5 | 10 kΩ | drops to ≈ 1.3 mA (saturation, expected) | | ≈ +13.5 V | | ☐ |
| 4.6 | 4.7 kΩ ∥ 100 nF | +2.51 mA, no oscillation (scope on LOAD+) | | — | | ☐ |
| 4.7 | open circuit | 0 mA, output saturates, nothing heats | | ≈ +13.5 V | | ☐ |
| 4.8 | short circuit (LOAD+ to VSENSE) | +2.51 mA | | ≈ +0.5 V | | ☐ |

## Step 5 — Trip thresholds (fault injected into RRET)

Load 1 kΩ, VCMD = VMID (0 mA), latch re-armed, ENABLE = +3V3, K1 closed.

| # | Action | Expected | Measured | OK |
| --- | --- | --- | --- | --- |
| 5.1 | Connect 1 kΩ from +5V to VSENSE (≈ +4.5 mA into RRET) | latch trips: red on, K1 open, stays open after removing the resistor | | ☐ |
| 5.2 | RESET, then 3.3 kΩ from −15V to VSENSE (≈ −4.5 mA) | same | | ☐ |
| 5.3 | Optional, finer: inject through a potentiometer and note the trip current | +3.1 mA / −3.1 mA (simulated +3.12 / −3.11) | | ☐ |
| 5.4 | Hold RESET while the 1 kΩ of 5.1 is connected | K1 stays open (Q2) | | ☐ |
| 5.5 | ISENSE during 5.1 and 5.2 | stays between −0.6 V and 3.9 V | | ☐ |

## Step 6 — Op-amp fault (the case the hardware trip exists for)

Load 1 kΩ, VCMD = VMID, latch re-armed, ENABLE = +3V3.

| # | Action | Expected | Measured | OK |
| --- | --- | --- | --- | --- |
| 6.1 | Connect U1 pin 1 (U1A output) to +15V through 1 kΩ | relay opens within a few ms, latch FAULTED | | ☐ |
| 6.2 | Same towards −15V | same | | ☐ |
| 6.3 | Scope: duration of the over-current before K1 opens | < 5 ms (reed relay release ≈ 0.1 ms + comparator) | | ☐ |

## Step 7 — With the bench firmware

Reconnect U5 pin 14 to VCMD and PA9 to ENABLE.

| # | Check | Expected | Measured | OK |
| --- | --- | --- | --- | --- |
| 7.1 | DAC codes 0 / 2048 / 4095, current measured in series | −2.51 / 0 / +2.51 mA | | ☐ |
| 7.2 | Calibration: current from ADC vs multimeter, 5 points from −2.5 to +2.5 mA | after calibration, error < 1 % of full scale | | ☐ |
| 7.3 | Firmware reads FAULT_IN after a trip | FAULTED reported | | ☐ |
| 7.4 | MCU reset button while output on | ENABLE drops (100 kΩ pull-down), K1 opens | | ☐ |
| 7.5 | Watchdog: stop sending command frames | current ramps to 0 within 200 ms | | ☐ |
| 7.6 | Load impedance computed by the firmware, 1 kΩ and 4.7 kΩ | within 2 % | | ☐ |

## Pass criteria

Phase 2 is complete when every line above is OK on every dummy load. Keep the filled-in copy of this file
(`docs/test_reports/phase2_YYYY-MM-DD.md`) as the record of the run.
