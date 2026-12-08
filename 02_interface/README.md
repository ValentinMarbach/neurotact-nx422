# 02 — Implantable interface (guidelines §1)

**Owner:** Defne (materials, fabrication, surgery / LSE2) — _to confirm_
**Subfolders:** `calculs/` (charge density, buckling, impedance…) · `fabrication/` (process flow) · `masks/` (layout per step)

Legend: `[x]` done · `[ ] 🟡` in progress · `[ ]` missing.

## Guideline questions
- [x] Anatomical target and why → D-001
- [x] Electrode type and why this geometry fits → D-002 (penetrating flexible shanks), D-012 (combs)
- [x] Substrate / insulation material → PI-2611, 2 × 5 µm (D-002)
- [ ] 🟡 Electrode surface material and its effect on biocompatibility, CIC, **impedance** → SIROF (D-003); impedance value at 1 kHz still missing
- [ ] 🟡 Number of electrodes, geometry, dimensions, **spacing** → 256 sites (D-004); pitch blocked by conflict C1
- [x] Stimulation amplitude and feasibility with the chosen electrode → D-005 (30/40 µA, k = 0.81); human vs mouse thresholds addressed (Defne Q4)
- [ ] 🟡 Fabrication process flow: steps, **tools/machines per step**, thickness of each layer → layer table in Defne's LSE2 answers; tools per step missing
- [x] **Device dimensions + mask layout: top-down view of each fabrication step** → `6_masks.png` (four masks, comb overview + shank detail), `7_crosssection.png`, `8c_structure.png`

## TA feedback on this part
- [ ] 🟡 Are the 8 × 8 shanks connected or inserted separately → D-012 (proposed)
- [ ] 🟡 How and when the stiffener is attached → D-013 (proposed), buckling issue C5
- [x] Own diagram of device layers and dimensions (not Fig. 1 of a paper) → `2_materials.png`, `8a_layers.png`, `8b_buildup.png`, `8c_structure.png` (proposed, see `lse2_update_2026-12-08/`)
- [x] Translate mouse thresholds to humans, current range → Defne Q4 (compliance voltage → 03)

## Key numbers (single source; update here)
| Quantity | Value | Source |
|---|---|---|
| Shank cross-section | 10 × 50 µm | D-002 |
| Shank length | up to 4 mm | D-002 |
| Sites | 64 shanks × 4 = 256, 1000 µm² each | D-004 |
| Pitch / footprint | **C1 open.** Defne proposal: 4 × 16 at 400 µm = 6.0 × 1.2 mm strip, built as 8 combs of 8 (two per row); alternatives 8 × 8 at 400 µm (2.8 mm) or 800 µm (5.6 mm) | DECISIONS, `lse2_update_2026-12-08/` |
| Layers | Al 100 nm (sacrificial) / PI 5 µm / Ti-Pt-Ti 20-200-20 nm / PI 5 µm / SIROF ~300 nm | Defne LSE2 |
| Charge per phase at cap | D-005: 8 nC → 800 µC/cm², k = 0.81. **Defne proposal (C7):** 50 µA = 10 nC → 1.0 mC/cm², k = 1.0 (100 µA would be k = 1.6, above the usual safe 1.5) | D-005, (calc) |
| Critical buckling load, bare shank | E = 8.5 GPa (PI-2611 datasheet): 1 mN up to ~845 µm free length; 4 mm unsupported 0.045 mN; 400 µm bare tip 4.5 mN, 700 µm 1.46 mN. Bare tip 400 µm, 18–36 steps (C5, Defne) | (calc) |

## Open questions
- Traces for 4 sites on a 50 µm shank: only ~7 µm per side. **Defne proposal:** elongated site 20 × 54 µm (same area), leaves 30 µm for three 4 µm tracks with 4 µm gaps, no second metal layer. Not yet agreed.
- Galvanic corrosion of Pt/SIROF during anodic Al release: published for Al in NaCl (Metz 2005), not on a Pt/SIROF stack; keep pads floating, short bath, test on a sacrificial wafer; fallback = thin SiO₂ sacrificial layer (`lse2_update_2026-12-08/LSE2_answers_G-items.md`).
| Compliance voltage | V = I·R + 1.5 V + 0.5 V: 50 µA × 140 kΩ → 9 V (±10 V); 40 µA → 7.6 V; 60 µA → 10.4 V; 100 µA → 16 V. 49 kΩ is the fresh access resistance ρ/(4a); 140 kΩ is an unsourced chronic estimate | (calc) |
| Ribbon | 8 ribbons, 32 lines of 5 µm / 5 µm (0.32 mm) so four fit in the 0.4 mm row pitch, about 30 mm, about 6 kΩ per line | (calc), assumption |
