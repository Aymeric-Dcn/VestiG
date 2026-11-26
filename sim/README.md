# sim — Phase 1 model of the current source

| File | What it does |
| --- | --- |
| `howland_sim.py` | DC nodal model of the improved Howland source: transfer, compliance, Monte Carlo on resistor tolerances, op-amp and DAC faults. Writes `out/*.png` and `out/results.md`. |
| `out/results.md` | Summary table of the last run. |

```bash
pip install numpy matplotlib
python3 howland_sim.py
```

Values: R1 = R3 = 66.3 kΩ (3 × 22.1 kΩ), R4 = 10.1 kΩ (10 kΩ + 100 Ω), R2 = 10 kΩ, Rs = 100 Ω, all 0.1 %.
Main results: ±2.51 mA full scale, error < 0.45 % with 0.1 % parts, full current up to 5.3 kΩ on ±15 V with the OPA2277.
