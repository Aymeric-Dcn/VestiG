# hardware — Phase 2 bench

| Path | Content |
| --- | --- |
| `vestig_bench/` | KiCad project: open `vestig_bench.kicad_sch`. Root sheet + 5 sheets: MCU and DAC, current source, measurement, safety, power. |
| `gen_kicad_bench.py` | Generates the KiCad sheets. Before writing, it checks the drawn connectivity pin by pin against the expected netlist, looks for dangling wires and unconnected pins, and for overlapping texts. |
| `preview_sch.py` | Rough PNG preview of the generated sheets (no KiCad needed). |
| `phase2_bench_overview.py` / `.png` / `.pdf` | One-page hand-drawn style overview of the bench. |

**The `.kicad_sch` files are generated: edit `gen_kicad_bench.py`, not the sheets**, then run

```bash
python3 gen_kicad_bench.py   # writes vestig_bench/*.kicad_sch and netlist_check.txt
python3 preview_sch.py       # optional: vestig_bench/preview/*.png
```

How the circuit works: `docs/report/phase2_schematic.pdf`. Connection list: `docs/phase2_netlist.md`.

Before wiring, check with a meter: K1 coil (pins 2–6) ≈ 500 Ω, pins 1–14 and 7–8 at 0 Ω; 2N7000 pins 1 = S, 2 = G, 3 = D.
