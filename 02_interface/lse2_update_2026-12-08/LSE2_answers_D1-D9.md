# LSE2: answers to the nine problems D1–D9 (from "NeuroTact – scientific problems to fix", 8 Dec 2026)

Proposed by Defne, not yet validated by the team. Calculations are `(calc)`.

| # | Verdict | Corrected value / action |
|---|---|---|
| D1 | Agreed | E = 8.5 GPa (datasheet). P = π²EI/(0.7L)², I = w·t³/12 = 4.2e-21 m⁴. Free length 845 µm at 1 mN, ~690 µm at 1.5 mN. Replace 2.8 GPa and "2.4–3.2 GPa" in LSE2 answers, interface PDF, 02 README, D-002, C5. |
| D2 | Agreed | A 700 µm tip buckles at ~1.46 mN: say "~690 µm" for 1.5 mN, or keep 700 µm with a ~1.45x margin at 1 mN. The 1 mN target is rodent data. |
| D3 | Agreed | R = ρ/(4a). 50 kΩ needs ~1000 µm² at ρ = 3.5 Ω·m, ~7,800 µm² (a ≈ 50 µm) at ρ ≈ 10 Ω·m. 4000 µm² matches neither. |
| D4 | Agreed | LSE1 cites no higher resistivity. 140 kΩ ⇔ ρ ≈ 10 Ω·m at a 1000 µm² disc: an unsourced chronic (scar) estimate. |
| D5 | Agreed | 100 µA x 200 µs = 20 nC → k = 1.60, above the usual safe 1.5. Shannon does not apply to microelectrodes (Cogan 2016). Cap 50 µA = 10 nC → k = 1.0. 100 µA only at 100 µs, and then needs ±16 V. |
| D6 | Use 20/200/20 nm | D-003 and the 2-pager value; 100 nm Pt cracked in Srik. Figures 1–2 redrawn (`../1_fabrication.png`, `../2_materials.png`). |
| D7 | Agreed | ~15 x 15 mm (C11), not 10 x 5 mm. Surgery figure updated, marked as layout estimate, still open. |
| D8 | Agreed | 49–140 kΩ is access resistance, not 1 kHz impedance. Read the voltage step at pulse onset ÷ current; compare sites with each other and with their day-one value. |
| D9 | Aligned to D-012 | 8 combs of 8, 32 lines per comb. With the proposed 4 x 16 strip (C1) the 8 combs are arranged two per row, so D-012 and C1 agree. |

## Shared corrections (the two boxes at the top of the problems list)
- Shannon: k = 1.85 is Shannon's own damage boundary (lowest k where McCreery saw damage); k = 1.5 is the usual safe limit (Shannon 1992). Cogan 2016: microelectrodes do not follow it, so use charge per phase.
- 4 nC comes from McCreery's microelectrode studies under long, high-rate stimulation. State the condition.
- Compliance V = I·R + 1.5 V + 0.5 V at 140 kΩ: 40 µA → 7.6 V (±8), 50 µA → 9 V (±10), 60 µA → 10.4 V, 100 µA → 16 V (±16).

## Defne's positions on the open conflicts (proposals, 8 Dec)
- **C5:** bare tip 400 µm, 18–36 steps (3.6 mm ÷ 100–200 µm). 4.5 mN at 8.5 GPa, still 1.5 mN at 2.8 GPa; 700 µm gives only 1.46 mN (1.45x over the rodent 1 mN) for 17–33 steps.
- **C1:** 4 rows x 16 at 400 µm = 6.0 x 1.2 mm strip (Valentin's proposal), built as 8 combs of 8 (two per row) so that a failed comb still costs 12.5 %. Needs ribbon lines of 5 µm / 5 µm (0.32 mm) so four ribbons fit in the 0.4 mm row pitch.
- **C11:** about 15 x 15 mm (Valentin's table: about 14 x 13 mm before rounding), for the strip.
- **C4:** agrees with Heliya's 8 Dec proposal: flip-chip on a ceramic inside the package, ACF for the ribbons at the outer feedthrough pads.
- **C7:** LSE2 side supports 50 µA = 10 nC and ±10 V (V = I·R + 1.5 + 0.5 = 9 V at 140 kΩ). 60 µA at 200 µs is 12 nC and needs 10.4 V, so it needs ±12 V or a shorter pulse (about 167 µs for 10 nC). Open with Heliya (stimulator chip at ±10 V, C10) and Valentin (is 60 µA needed).

## Earlier open point on C5 (now settled above)
C5 lists a ~690–700 µm bare tip with 17–33 steps. The 18–36 steps in the earlier PDF values give a 400 µm bare tip. Both work: 400 µm holds 4.5 mN at 8.5 GPa (and 1.5 mN at 2.8 GPa); 700 µm holds 1.46 mN and needs fewer steps. Defne's report uses 400 µm. To be decided.

## Also in this folder
- `LSE2_answers_G-items.md`: answers to the LSE2 gaps G2, G3, G12, G15–G20, G27, G28, galvanic corrosion, fallback release.
- `../1_fabrication.png` … `../7_crosssection.png` with sources `../make.py`, `../make2.py` (6 = masks, 7 = true-scale cross-section).
