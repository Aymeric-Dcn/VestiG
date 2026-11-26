# hardware — Phase 2 bench

KiCad project of the single-channel bench: open `vestig_bench/vestig_bench.kicad_sch` (KiCad 7 or later).
The root sheet shows the five blocks and the signals between them; double-click a block to open its sheet:
MCU and DAC, current source, measurement, safety, power.

- How the circuit works: [`docs/report/phase2_schematic.pdf`](../docs/report/phase2_schematic.pdf)
- Pin-by-pin connection list: [`docs/phase2_netlist.md`](../docs/phase2_netlist.md) (keep it in sync with the schematic)
- Bench test procedure: [`docs/phase2_test_procedure.md`](../docs/phase2_test_procedure.md)

Run the ERC (Inspect → Electrical Rules Checker) after every change: it must stay clean.

Before wiring, check with a meter: K1 coil (pins 2–6) ≈ 500 Ω, pins 1–14 and 7–8 at 0 Ω; 2N7000 (Q1, Q2) pins 1 = S, 2 = G, 3 = D.
