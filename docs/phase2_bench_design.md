# Phase 2 — Single-channel bench (dummy load only)

Schematic: `hardware/vestig_bench/` (KiCad). Full explanation of every block: `docs/report/phase2_schematic.pdf`.

Goal: build one current channel on a breadboard, driven by the NUCLEO-F072RB, and prove on resistor/capacitor dummy loads that
(1) the current is accurate, (2) every fault ends with the output disconnected **without relying on the MCU**, and (3) the board starts up in a safe state.
**Nothing in this phase touches a person.** The board is powered from USB, so it is not isolated: never connect electrodes to it.

## Block overview

```
NUCLEO 3V3 ─┬─ DAC VREF (MCP4922)                        5 V (USB) ─ TMA 0515D ─ ±15 V
            └─ 10k/10k divider ─ U1B buffer ─ VMID = 1.65 V
SPI ─ MCP4922 ch A ─ VCMD (0–3.3 V) ─┐
                                     U1A improved Howland ─ L ─ K1 (reed, NO) ─ LOAD+ ─ dummy load ─ LOAD– ─ RRET 100R ─ GND
                                                                                   │                            │
                                                          U2B  VL monitor ─ ADC1   │            U2A current sense ─ ADC0
                                                                                                          │
                                                                          U3 LM393 window ±3.1 mA ─ FAULT_N
                                                                                                          │
                       RESET button ─ U4 74HCT00 SR latch (powers up FAULTED) ─ AND(ENABLE from MCU) ─ Q1 2N7000 ─ K1 coil
                                                                                       E-STOP (NC) in series with the coil
```

## 1. Current source (U1A, OPA2277)

Improved Howland, same topology as the Phase 1 simulation, values changed to parts stocked in 0.1 % (Arcol MRA0207, RS):

| Part | Value | Built from |
| --- | --- | --- |
| R1 = R3 | 66.3 kΩ | 3 × 22.1 kΩ 0.1 % in series |
| R2 | 10 kΩ | 10 kΩ 0.1 % |
| R4 | 10.1 kΩ | 10 kΩ + 100 Ω 0.1 % in series |
| Rs | 100 Ω | 100 Ω 0.1 % |
| C13 (across R4) | 100 pF C0G | — |

Balance condition R1 = R3 and R2 = R4 − Rs is met exactly by construction.
I = (VCMD − VMID) · R4 / (R3 · Rs) → **±2.51 mA** for VCMD = 0…3.3 V. A DAC stuck at either rail cannot exceed this.
Simulated (`sim/howland_sim.py`): error < 0.45 % (99th percentile, 0.1 % parts), output impedance > 270 kΩ, full current up to ~5.3 kΩ of load (±15 V, OPA2277, including RRET).

## 2. References (U1B, OPA2277)

- DAC VREF = NUCLEO 3V3.
- VMID = 3V3 through a 10 k / 10 k 0.1 % divider, buffered by U1B → 1.65 V.
- Both the command and the midpoint come from the same 3V3, so 3V3 drift cancels out (ratiometric).

## 3. Current measurement (RRET + U2A)

- The load returns to ground through **RRET = 100 Ω 0.1 %** → VSENSE = I × 100 Ω = ±0.25 V full scale.
  This is the *real* load current, independent of the Howland and of the MCU.
- U2A, inverting with offset: Rg = 12 k, Rf = 47 k, non-inverting input from VMID through a 47 k / 12 k divider.
  → VISENSE = 1.65 V − 3.92 × VSENSE (0.67 V … 2.63 V at full scale). The divider uses the same ratio as the gain, so the centre is exactly VMID whatever the values.
- To ADC0 (PA0) through 10 kΩ (corrected from 1 kΩ to limit the current forced into the pin), with 1N4148 clamps to 3V3 and GND (U2 runs on ±15 V and could swing past the ADC range during a fault).

## 4. Load voltage monitor (U2B)

- Same circuit, Rg = 1 MΩ, Rf = 100 kΩ, divider 100 k / 1 M → VVL = 1.65 V − 0.1 × VLOAD+ (0.15 … 3.15 V for ±15 V).
- 1 MΩ keeps the current stolen from the load below 15 µA (0.6 %).
- To ADC1 (PA1), same 10 kΩ + clamp. Firmware computes load impedance = (VLOAD+ − VSENSE) / I.

## 5. Hardware trip (U3 LM393 on 5 V)

- Window comparator on VISENSE (after the clamp). Thresholds from 3V3: 1.5 k / 8.2 k / 1.5 k divider → 0.44 V and 2.86 V → **trip at ±3.1 mA**.
- Comparator A: IN− = VISENSE, IN+ = 2.86 V. Comparator B: IN+ = VISENSE, IN− = 0.44 V. Open-collector outputs tied together, 10 kΩ pull-up to 5 V → **FAULT_N** (low = over-current).

## 6. Latch and relay drive (U4 74HCT00, Q1, K1)

- SR latch from two NAND gates: N1 = NAND(FAULT_N, N2), N2 = NAND(RESET_N, N1). N2 = **OK**.
- **Safe power-up:** FAULT_N has 10 kΩ to 5 V and 1 µF to GND, so it starts low → the latch powers up FAULTED. Output stays open until the RESET button is pressed.
- N3 = NAND(OK, ENABLE), N4 = NAND(N3, N3) → OK **AND** ENABLE. 74HCT accepts the 3.3 V ENABLE from the MCU (TTL thresholds). ENABLE has a 100 kΩ pull-down, so an MCU in reset releases the relay.
- N4 drives Q1 (2N7000). Coil path: 5 V → E-STOP button (normally closed) → K1 coil (500 Ω) → Q1 → Q2 → GND. 1N4148 flyback diode across the coil.
- Q2 (2N7000, gate = FAULT_N) is in series with Q1. A NAND latch with both inputs low (RESET held down during an over-current) puts both outputs high, which would let OK close the relay. Q2 opens the coil path whenever an over-current is present, whatever the latch does.
- Status: red LED (1 kΩ) on N1 = FAULTED, green LED (330 Ω) across the coil = output connected.
- MCU reads N1 on FAULT_IN (PA8) through a 10 k / 18 k divider (5 V → 3.2 V).

Independent ways to disconnect the output, none needing firmware: over-current latch, over-current directly through Q2, E-STOP, and loss of ENABLE (MCU reset or crash with the pin floating low).

## 7. NUCLEO-F072RB pin map

| Signal | Pin | Arduino header |
| --- | --- | --- |
| SPI SCK → MCP4922 SCK | PA5 | D13 |
| SPI MOSI → MCP4922 SDI | PA7 | D11 |
| DAC chip select | PB6 | D10 |
| MCP4922 LDAC | tie to GND | — |
| MCP4922 /SHDN | tie to 3V3 | — |
| ADC0 current sense | PA0 | A0 |
| ADC1 load voltage | PA1 | A1 |
| ENABLE → 74HCT00 | PA9 | D8 |
| FAULT_IN ← latch | PA8 | D7 |

## 8. Power

- USB 5 V from the NUCLEO (5V pin) → TMA 0515D → ±15 V, 10 µF + 100 nF on each rail.
- 100 nF on every IC supply pin.
- Measure the TMA 0515D output with no load before plugging the op-amps in: it is unregulated and must stay below the OPA2277 absolute maximum (±20 V).

## 9. Bench test plan

Full step-by-step procedure with expected values and a table to fill in: [`phase2_test_procedure.md`](phase2_test_procedure.md). Summary:

Dummy loads between LOAD+ and LOAD−: 1 kΩ, 4.7 kΩ, 10 kΩ, 4.7 kΩ ∥ 100 nF, open circuit, short circuit.

1. Power-up: relay must stay open, red LED on, until RESET.
2. Accuracy: sweep the DAC code, measure I with a multimeter in series and with ADC0; target ±1 % after calibration.
3. Compliance: confirm full current on 4.7 kΩ and the expected drop on 10 kΩ.
4. Trip: command 2.5 mA, then simulate a fault by pulling VISENSE beyond the window with a test resistor; relay must open and stay open until RESET. Repeat while holding RESET down: the relay must stay open (Q2).
5. Op-amp fault: short U1A output towards +15 V through 1 kΩ with a 1 kΩ load; relay must open.
6. E-STOP and ENABLE: each must open the relay with firmware still commanding current.
7. Firmware watchdog: stop sending frames; current ramps to zero within 200 ms.

Pass criteria for Phase 2: all seven steps pass on every dummy load.
