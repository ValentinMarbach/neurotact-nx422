# LSE2 update, 8 Dec 2026

Owner: Defne. Status: **proposed**, not yet reconciled with the tables in `../README.md` (those still show the old values: 485 µm buckling length, 8 nC / k = 0.81, empty `masks/`).

| File | What it is |
|---|---|
| `LSE2_answers_D1-D9.md` | Answers to the nine LSE2 problems, plus the Shannon and compliance corrections and the open C5 question |
| `LSE2_answers_G-items.md` | Answers to the LSE2 gaps G2, G3, G12, G15–G20, G27, G28, galvanic corrosion, fallback release |
| `../1_fabrication.png` … `../7_crosssection.png` | The figures themselves, now replacing the older versions in `02_interface/` (1–5 redrawn; 6 = masks, 7 = true-scale cross-section and 8a/8b/8c = layer stack, layer build-up, probe structure on a white background for the report are new). Sources: `../make.py`, `../make2.py`, `../make3.py` |

Proposals in this folder (Defne): C5 = 400 µm bare tip; C1 = 4 x 16 strip at 400 µm built as 8 combs of 8; C11 = about 15 x 15 mm; C7 = 50 µA, ±10 V. See `LSE2_answers_D1-D9.md`.

`report_latex/` has the LSE2 report text in the template's LaTeX: `lse2_sections.tex` (3.1, 3.2, 3.3, 3.5 and Limitations) and `lse2_additions.tex` (optional blocks A–E: figures, design justification, pitch table, buckling derivation, failure modes).
