# VestiG — multi-axis GVS headset for sim racing

Galvanic vestibular stimulation (GVS) driven by Assetto Corsa telemetry, to *feel* lateral, longitudinal and yaw
accelerations. Personal open-source project, not for sale.

> [!WARNING]
> This project passes an electric current through the head. It is neither a medical device nor a certified product.
> Nothing here may be used on a person before every test on dummy loads has passed. Do not use it with epilepsy,
> an implanted electronic device, a heart condition or a vestibular disorder.

## Status

| Phase | Content | Status |
| --- | --- | --- |
| 1 | Study and simulation of a single-channel Howland current source | done |
| 2 | Single-channel bench on dummy loads, hardware cut-off | schematic done, breadboard in progress |
| 3 | Prototype on a person: NUCLEO-WB55 (Bluetooth), battery, isolation, roll axis | to do |
| 4 | 3-channel SMD PCB, 4 electrodes, IMU | to do |
| 5 | Headset and calibration | to do |
| 6 | Publication | to do |

## Repository layout

```
sim/        Python model of the current source (DC, Monte Carlo, faults, transient)
spice/      LTspice netlists: Howland source with the TI model, relay drive
hardware/   KiCad schematic of the phase 2 bench
docs/       design notes, connection list, datasheet links, schematic report (LaTeX + PDF)
firmware/   bench firmware for the NUCLEO-F072RB (coming)
```

Each folder has its own README.

## Where to start

- **How the bench works:** [`docs/report/phase2_schematic.pdf`](docs/report/phase2_schematic.pdf) explains every block of the schematic.
- **Schematic:** open `hardware/vestig_bench/vestig_bench.kicad_sch` in KiCad 7 or later.
- **Design and test plan:** [`docs/phase2_bench_design.md`](docs/phase2_bench_design.md).
- **Pin-by-pin connections:** [`docs/phase2_netlist.md`](docs/phase2_netlist.md).

## Key design choices

- Full scale ±2.5 mA for a 0–3.3 V DAC command: a stuck DAC or firmware cannot exceed full scale.
- 0.1 % resistors in the current source (error < 0.5 %, output impedance > 270 kΩ).
- An op-amp failure can push more than 15 mA into a low skin impedance: an independent hardware cut-off at ±3.1 mA
  (comparator + latch + normally-open relay), plus an E-STOP, opens the output without any firmware.
- The board powers up with the output disconnected.

## Requirements

- KiCad 7+ (schematic), LTspice (simulations)
- Python 3 with numpy and matplotlib (phase 1 model only)
- A LaTeX distribution with circuitikz to rebuild the report

## Licence

MIT, see [`LICENSE`](LICENSE). The licence comes with no warranty: read the warning at the top of this page.
