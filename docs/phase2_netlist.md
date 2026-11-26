# Phase 2 bench — connection list for the KiCad schematic

Companion to `phase2_bench_design.md`. Every IC pin and every passive, grouped by block.
Net names in CAPITALS: in KiCad, give the wire that net label and identical labels are connected.

> **Pinouts:** the dual op-amp, LM393, 74HCT00 and MCP4922 pinouts below are the standard ones for the DIP packages ordered.
> **Check each one against its datasheet before wiring.** TMA 0515D, 2N7000 and reed relay pinouts come from their datasheets (see the tables); confirm the relay coil and the 2N7000 with a multimeter before powering.

KiCad organisation (`hardware/vestig_bench/`): one root sheet + 5 hierarchical sheets — `mcu_dac`, `current_source`, `measurement`, `safety`, `power`. The VMID divider and buffer (U1B) are drawn on `current_source`, next to U1A. Keep this list and the schematic in sync when either changes.

## Global nets

| Net | Meaning |
| --- | --- |
| +5V | NUCLEO 5V pin (USB) |
| +3V3 | NUCLEO 3V3 pin |
| GND | common ground (bench is NOT isolated) |
| +15V / -15V | TMA 0515D outputs |
| VCMD | DAC output, 0–3.3 V |
| VMID | 1.65 V reference |
| L | Howland output node |
| LOAD+ / LOAD- | dummy load terminals |
| VSENSE | = LOAD-, voltage across RRET |
| ISENSE / VVL | conditioned measurements to the ADC |
| FAULT_N, FAULTED, OK, ENABLE, RESET_N, DRIVE | safety logic |

## Sheet `power`

| Part | Connections |
| --- | --- |
| U6 TMA 0515D | pin 1 +Vin → +5V, pin 2 −Vin → GND, pin 6 +Vout → +15V, pin 5 Common → GND, pin 4 −Vout → −15V (no pin 3) |
| C1 10 µF, C2 100 nF | +15V ↔ GND |
| C3 10 µF, C4 100 nF | −15V ↔ GND (mind electrolytic polarity: + to GND) |
| C5 10 µF | +5V ↔ GND |
| J1 NUCLEO header (sheet `mcu_dac`) | 5V → +5V, 3V3 → +3V3, GND → GND |

## Sheet `mcu_dac` (DAC) and VMID (drawn on `current_source`)

U5 MCP4922 (DIP-14)

| Pin | Name | Net |
| --- | --- | --- |
| 1 | VDD | +3V3 (+ C6 100 nF to GND) |
| 2, 6, 7 | NC | — |
| 3 | /CS | DAC_CS → NUCLEO PB6 (D10) |
| 4 | SCK | NUCLEO PA5 (D13) |
| 5 | SDI | NUCLEO PA7 (D11) |
| 8 | /LDAC | GND |
| 9 | **/SHDN** | **+3V3** (low = outputs off; was missing from the design doc) |
| 10 | VOUTB | not used |
| 11 | VREFB | +3V3 |
| 12 | VSS | GND |
| 13 | VREFA | +3V3 |
| 14 | VOUTA | VCMD |

VMID divider + buffer (U1B, second half of U1)

| Part | Connections |
| --- | --- |
| RD1 10 kΩ 0.1 % | +3V3 → VDIV |
| RD2 10 kΩ 0.1 % | VDIV → GND |
| U1 pin 5 (+INB) | VDIV |
| U1 pin 6 (−INB) | tied to pin 7 |
| U1 pin 7 (OUTB) | VMID |

## Sheet `current_source` (U1A)

U1 OPA2277 power: pin 8 → +15V, pin 4 → −15V, 100 nF from each to GND (C7, C8).

| Part | Connections |
| --- | --- |
| R1a, R1b, R1c 22.1 kΩ 0.1 % | in series: VCMD → R1a → R1b → R1c → P |
| R3a, R3b, R3c 22.1 kΩ 0.1 % | in series: VMID → R3a → R3b → R3c → N |
| U1 pin 3 (+INA) | P |
| U1 pin 2 (−INA) | N |
| U1 pin 1 (OUTA) | HOUT |
| R4a 10 kΩ 0.1 % | N → R4MID |
| R4b 100 Ω 0.1 % | R4MID → HOUT |
| C13 100 pF C0G | N ↔ HOUT |
| Rs 100 Ω 0.1 % | HOUT → L |
| R2 10 kΩ 0.1 % | P → L |
| K1 contact (NO) | pin 1 → L, pin 7 → LOAD+ (pins 14 and 8 are tied internally to 1 and 7: leave them free) |
| Dummy load (screw terminal or header) | LOAD+ ↔ LOAD- |
| RRET 100 Ω 0.1 % | LOAD- → GND. Net LOAD- is also named VSENSE |

## Sheet `measurement` (U2)

U2 OPA2277 power: pin 8 → +15V, pin 4 → −15V, 100 nF each to GND (C9, C10).

Current sense, U2A

| Part | Connections |
| --- | --- |
| RgI 12 kΩ 1 % | VSENSE → U2 pin 2 |
| RfI 47 kΩ 1 % | U2 pin 2 → U2 pin 1 |
| RpI1 47 kΩ 1 % | VMID → U2 pin 3 |
| RpI2 12 kΩ 1 % | U2 pin 3 → GND |
| U2 pin 1 | ISENSE_RAW |
| RcI **10 kΩ** | ISENSE_RAW → ISENSE |
| D1 1N4148 | anode ISENSE, cathode +3V3 |
| D2 1N4148 | anode GND, cathode ISENSE |
| ISENSE | → NUCLEO PA0 (A0), and → U3 (sheet `safety`) |

Load voltage, U2B

| Part | Connections |
| --- | --- |
| RgV 1 MΩ 1 % | LOAD+ → U2 pin 6 |
| RfV 100 kΩ 1 % | U2 pin 6 → U2 pin 7 |
| RpV1 100 kΩ 1 % | VMID → U2 pin 5 |
| RpV2 1 MΩ 1 % | U2 pin 5 → GND |
| U2 pin 7 | VVL_RAW |
| RcV **10 kΩ** | VVL_RAW → VVL |
| D3, D4 1N4148 | same clamp as D1/D2, on VVL |
| VVL | → NUCLEO PA1 (A1) |

**Correction vs design doc:** the ADC series resistors are 10 kΩ, not 1 kΩ. U2 can swing to ±15 V during a fault; with 1 kΩ the current forced into the clamp/ADC pin would be ~11 mA, above the STM32 injected-current limit. 10 kΩ keeps it near 1 mA. The firmware uses a longer ADC sampling time to compensate.

## Sheet `safety`

U3 LM393 (DIP-8): pin 8 → +5V, pin 4 → GND, 100 nF to GND (C11).

| Part | Connections |
| --- | --- |
| RT1 1.5 kΩ 1 % | +3V3 → VTH_HI |
| RT2 8.2 kΩ 1 % | VTH_HI → VTH_LO |
| RT3 1.5 kΩ 1 % | VTH_LO → GND |
| U3 pin 3 (IN1+) | VTH_HI |
| U3 pin 2 (IN1−) | ISENSE |
| U3 pin 1 (OUT1) | FAULT_N |
| U3 pin 5 (IN2+) | ISENSE |
| U3 pin 6 (IN2−) | VTH_LO |
| U3 pin 7 (OUT2) | FAULT_N |
| RPU1 10 kΩ | FAULT_N → +5V |
| CPU 1 µF | FAULT_N → GND (power-up in FAULTED state) |

U4 74HCT00 (DIP-14): pin 14 → +5V, pin 7 → GND, 100 nF to GND (C12).

| Gate | Inputs (pins) | Output (pin) |
| --- | --- | --- |
| N1 | 1 = FAULT_N, 2 = OK | 3 = FAULTED |
| N2 | 4 = FAULTED, 5 = RESET_N | 6 = OK |
| N3 | 9 = OK, 10 = ENABLE | 8 = N3OUT |
| N4 | 12 = N3OUT, 13 = N3OUT | 11 = DRIVE |

| Part | Connections |
| --- | --- |
| RPU2 10 kΩ | RESET_N → +5V |
| SW1 push button (NO) | RESET_N → GND |
| RPD 100 kΩ | ENABLE → GND |
| ENABLE | ← NUCLEO PA9 (D8) |
| RLED1 1 kΩ + LED1 red | FAULTED → RLED1 → LED1 anode, cathode → GND |
| RF1 10 kΩ / RF2 18 kΩ | FAULTED → RF1 → FAULT_IN → RF2 → GND |
| FAULT_IN | → NUCLEO PA8 (D7) |
| Q1 2N7000 | pin 2 gate = DRIVE, pin 1 source = Q1_S, pin 3 drain = COIL_LO (onsemi TO-92; check with the meter diode test) |
| Q2 2N7000 | pin 2 gate = FAULT_N, pin 1 source = GND, pin 3 drain = Q1_S. In series with Q1: an over-current present now opens the relay even if RESET is held down |
| SW2 E-STOP (NC) | +5V → COIL_HI |
| K1 coil | pin 2 → COIL_HI, pin 6 → COIL_LO (no internal diode on the -12L: no polarity). Check 2–6 ≈ 500 Ω with a meter first |
| D5 1N4148 | anode COIL_LO, cathode COIL_HI |
| RLED2 330 Ω + LED2 green | COIL_HI → RLED2 → LED2 anode, cathode → COIL_LO |

## Check before you finish the schematic

- [ ] Every IC has both supply pins connected and a 100 nF capacitor.
- [ ] MCP4922 /SHDN tied to +3V3.
- [ ] U1A: R1 chain goes to the **+** input, R3 chain to the **−** input.
- [ ] Clamp resistors RcI and RcV are 10 kΩ.
- [ ] FAULT_N has both the 10 kΩ pull-up and the 1 µF capacitor.
- [ ] Run KiCad's ERC: it must be clean. The NUCLEO 5V/3V3/GND pins and the TMA 0515D ±Vout pins are declared as power outputs, so no PWR_FLAG is needed.
