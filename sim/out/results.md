# Simulation results - single-channel Howland source

Values: R1 = R3 = 66.3 kΩ (3 x 22.1 kΩ), R4 = 10.1 kΩ (10 kΩ + 100 Ω), R2 = 10 kΩ, Rs = 100 Ω, VMID = 1.65 V,
command 0-3.3 V, op-amp gain 120 dB (datasheet minimum), output 0.5 V from the rails.

| Quantity | Value |
| --- | --- |
| Full-scale current (theory) | ±2.514 mA |
| Full-scale current, simulated (1 kΩ load) | ±2.514 mA |
| Max load at full scale, ±18 V supply | 6.9 kΩ |
| Max load at full scale, ±15 V supply (TMA 0515D) | 5.7 kΩ |
| Max load at full scale, ±15 V supply, OPA2277 (bench) | 5.3 kΩ |
| Max load at full scale, ±12 V supply | 4.5 kΩ |
| Current error (99th percentile), 0.1 % resistors | 0.44 % |
| Current error (99th percentile), 1 % resistors | 4.39 % |
| Output impedance (1st percentile), 0.1 % resistors | 274 kΩ |
| Output impedance (1st percentile), 1 % resistors | 28 kΩ |
| Max current with the DAC stuck at 0 or 3.3 V | 2.51 mA |
| Current with the op-amp stuck at a rail, 1 kΩ load | 15.9 mA |
| Current with the op-amp stuck at a rail, 500 Ω load | 29.1 mA |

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
