# docs

| File | Content |
| --- | --- |
| `report/phase2_schematic.pdf` | **How the phase 2 schematic works**, block by block, with the equations (source: `report/phase2_schematic.tex`). |
| `phase2_bench_design.md` | Phase 2 design: blocks, values, pin map, bench test plan. |
| `phase2_test_procedure.md` | Bench bring-up and test procedure, block by block, with expected values and a table to fill in. |
| `phase2_netlist.md` | Pin-by-pin connection list; the KiCad generator is checked against it. |
| `opa2192_notes.md` | What the OPA2192 datasheet changes for the project. |
| `links.md` | Datasheet links (datasheets are not stored in the repository). |

Build the report: `cd report && latexmk -pdf phase2_schematic.tex` (needs circuitikz, siunitx, booktabs).
