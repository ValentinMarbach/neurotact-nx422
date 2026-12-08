# LSE1 v2 (27 Nov 2026) — draft, not validated

Update of `01_application/lse1/LSE1_Decisions_{QA,Full_Explanations}_EN.pdf` (v1, 12 Nov) to the team
decisions of 27 Nov 2026. Source = `build_lse1_v2.py`; the PDFs are exports.

## Corrections of 8 Dec (after Heliya's *scientific problems to fix*, V1–V7)
- k = 1.85 is Shannon's damage boundary, 1.5 the usual safe limit; Cogan 2016 explains why microelectrodes do not follow Shannon (was: "1.85 comes from Cogan").
- Compliance V = I × R + 1.5 V polarisation + 0.5 V headroom: 60 µA → ±10 V, 100 µA → ±16 V at 140 kΩ (was ±8 V / ±12 V).
- Access resistance R = ρ/(4a) ≈ 49 kΩ for a fresh 1000 µm² disc (calc); 70–140 kΩ labelled as a chronic estimate.
- ~4 nC/phase: McCreery's condition stated (hours of continuous 50 Hz), not a general limit.
- Finger spacing: thumb–index 5.7 ± 1.4 mm in 3b (Martuzzi 2014), replaces 15.5 / 4 = 3.9 mm.
- **C1 aligned with the C1 note:** LSE1 recommends 4 combs × 16 shanks at 400 µm = 6.0 × 1.2 mm strip (was 8 × 8 at 800 µm).
- **C7 proposal:** 0–60 µA, 12 nC/phase cap, ±10 V, anodic SIROF bias above ~50 µA; 0–100 µA dropped.
- Self-check: access resistance from the voltage step at pulse onset (end-of-phase voltage includes polarisation); duty cycle → charge over a window (D-030, D-031).

## What changed since v1
- **Motor side inside NeuroTact** (2 Utah arrays in M1 + M1 chip, linear decoder first); v1 called it a companion system.
- **Recalibration** = daily on-chip self-check (electrode side) + weekly threshold staircase answered through the motor BCI.
  No recording in S1, so evoked responses and the ~2 ms blanking move to "next step".
- **Artefact on M1**: filtering only, blanking as fallback (team decision; check = follow-up F5).
- **No fixed 30 µA target** (R4): per site, threshold → min(threshold + ~4 JND, cap).
- **Current cap (C7)** and **pitch (C1)**: see the 8 Dec corrections above; site groups = 4 depth sites of one shank.
- New caveat: a weekly staircase does not track the > 10 µA day-to-day variation (Hughes 2021).
- Section 7 now lists sentences to correct in all team documents (S6, 2-pager, D-005, Defne's LSE2 answers, LSE1 v1).

## Calculations (calc)
- Thumb–index distance 5.7 ± 1.4 mm in 3b (Martuzzi 2014). Footprint: 15 × 400 µm = 6.0 mm by 3 × 400 µm = 1.2 mm (strip); 7 × 800 µm = 5.6 mm; 7 × 400 µm = 2.8 mm.
- Access resistance R = ρ/(4a), a = √(1000 µm²/π) = 17.8 µm, ρ ≈ 3.5 Ω·m → 49 kΩ.
- Activated radius r = √(I/k), k = 1292 µA/mm² (Stoney 1968): 40 µA → 0.176 mm; 60 µA → 0.215 mm.
- Compliance: V = I·R + 2 V → 60 µA × 140 kΩ + 2 V = 10.4 V → ±10 V; 100 µA → 16 V → ±16 V; 40 µA → 7.6 V → ±8 V.
- Charge: Q = I × 200 µs: 60 µA → 12 nC; D = 12 nC / 10⁻⁵ cm² = 1.2 mC/cm²; k = log 1200 + log 0.012 = 3.08 − 1.92 = 1.16.
- Staircase time (assumptions: 20 trials/site, 2 s/trial): 40 s/site → 64 sites ≈ 43 min; 256 sites ≈ 2.8 h.

## To validate with
- Alae / Heliya: content of the daily self-check, staircase design and duration.
- Whole team: C1 (pitch) and C7 (current range) before the slides are frozen.
