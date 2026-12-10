# 02 — Implantable interface (guidelines §1)

**Owner:** Defne (materials, fabrication, surgery / LSE2) — _to confirm_
**Subfolders:** `calculs/` (charge density, buckling, impedance…) · `fabrication/` (process flow) · `masks/` (layout per step)

Legend: `[x]` done · `[ ] 🟡` in progress · `[ ]` missing.

## Guideline questions
- [x] Anatomical target and why → D-001
- [x] Electrode type and why this geometry fits → D-002 (penetrating flexible shanks), D-012 (combs)
- [x] Substrate / insulation material → PI-2611, 2 × 5 µm (D-002)
- [ ] 🟡 Electrode surface material and its effect on biocompatibility, CIC, **impedance** → SIROF (D-003); impedance value at 1 kHz still missing
- [ ] 🟡 Number of electrodes, geometry, dimensions, **spacing** → 256 sites (D-004); 4 × 16 strip at 400 µm, 6.0 × 1.2 mm, 8 combs of 8 (C1 closed 9 Dec, D-012); sites 20 × 50 µm
- [x] Stimulation amplitude and feasibility with the chosen electrode → D-032 (0–50 µA cap, 10 nC, 1.0 mC/cm² = chronic human Utah density; unbiased SIROF); human vs mouse thresholds addressed (Defne Q4)
- [ ] 🟡 Fabrication process flow: steps, **tools/machines per step**, thickness of each layer → layer table in Defne's LSE2 answers; tools per step missing
- [ ] **Device dimensions + mask layout: top-down view of each fabrication step** → `masks/` empty

## TA feedback on this part
- [ ] 🟡 Are the shanks connected or inserted separately → 8 combs of 8, inserted separately, two per row of the strip (D-012, proposed)
- [ ] 🟡 How and when the stiffener is attached → D-013 (proposed): PEG ~60 µm, bare 400 µm tip, 18–36 steps (C5 closed 9 Dec)
- [ ] 🟡 Own diagram of device layers and dimensions (not Fig. 1 of a paper) → draft in `people/defne/wip/`
- [x] Translate mouse thresholds to humans, current range → Defne Q4 (compliance voltage → 03)

## Key numbers (single source; update here)
| Quantity | Value | Source |
|---|---|---|
| Shank cross-section | 10 × 50 µm | D-002 |
| Shank length | up to 4 mm | D-002 |
| Sites | 64 shanks × 4 = 256, 1000 µm² each | D-004 |
| Pitch / footprint | 400 µm; 4 × 16 strip, 6.0 × 1.2 mm; 8 combs of 8 | C1, D-012 |
| Layers | Al 100 nm (sacrificial) / PI 5 µm / Ti-Pt-Ti 20-200-20 nm / PI 5 µm / SIROF ~300 nm | Defne LSE2 |
| Site size | 20 × 50 µm (1000 µm²), elongated for track routing | D-012, Defne G19 (calc) |
| Charge per phase at cap | 50 µA × 200 µs = 10 nC → 1.0 mC/cm² (k = 1.00, reference only) | D-032 |
| Access resistance | ~49 kΩ fresh (ρ/4a), 140 kΩ chronic (compliance sized on this) | Defne G20 (calc) |
| Critical buckling load | 400 µm bare tip: 4.5 mN at E = 8.5 GPa (1.5 mN at 2.8 GPa); unsupported 4 mm shank 0.045 mN | Defne G17 (calc) |

## Open questions
- Polyimide modulus: 8.5 GPa used for buckling, to confirm against the PI-2611 datasheet.
- Galvanic corrosion of Pt/SIROF during anodic Al release.
