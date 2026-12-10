# 04 — Integration (guidelines §3)

**Owners:** Heliya (power, link) + Defne (bonding, package, surgery) — _to confirm_

Legend: `[x]` done · `[ ] 🟡` in progress · `[ ]` missing.

## Guideline questions
- [ ] 🟡 Electrical + mechanical connection interface ↔ electronics, and why it fits the electrode count → chips flip-chip on ceramic inside the Ti package, ribbons ACF-bonded to the outer feedthrough pads (C4 closed 9 Dec); 8 comb ribbons merged (D-012); ~460 feedthroughs on one plate still unsourced (C13)
- [x] Fully implanted or external electronics → fully implanted, Ti package, inductive link (D-011)
- [ ] 🟡 Failure points at the integration interface and mitigation → list in Defne's LSE2 docs (delamination, moisture at the bond, ribbon fatigue)
- [x] **Powering + power budget broken down per component** (incl. inductive link losses — TA) → table below; derivations in [`03_electronics/electronics_and_power.md`](../03_electronics/electronics_and_power.md#power-budget)

## TA feedback on this part
- [x] Where the receiving coil sits relative to the Ti package → D-011
- [ ] 🟡 **System block diagram with the data rate on each link and the power of each block** → numbers ready (table below, D-025, D-020); figure to draw
- [x] One package for M1 and S1, or two? → one skull-recessed Ti package for both chips (D-017; scope D-024)

## Power budget (fill here — single source)
Dissipated in the implant, all 192 M1 channels on (conservative reference). Derivation of every row:
[`03_electronics/electronics_and_power.md`](../03_electronics/electronics_and_power.md#power-budget).

| # | Block | Grasping (mW) | Worst case (mW) | Rest (mW) | Source |
|---|---|---|---|---|---|
| 1 | M1 recording front end + ADC, 192 ch (MiBMI) | 0.883 | 0.883 | 0.883 | Shaeri 2024 (measured) |
| 2 | NN decoder, 32 units: compute + weight memory (upper bound; ridge first, D-028) | 0.016 | 0.016 | 0.005 | (calc) |
| 3 | LFP gate | 0.002 | 0.002 | 0.002 | (calc) |
| 4 | S1 recording (none, D-026) | 0 | 0 | 0 | — |
| 5 | Touch encoder + electrode mapping + pulse sequencer | 0.010 | 0.010 | 0.010 | (calc) + assumption |
| 6 | Stimulation delivered, ±10 V (8 sites × 100 Hz × 160 nJ at 40 µA / 64 sites at the 1.0 µC/s window) | 0.128 | 1.280 | 0 | (calc) |
| 7 | Driver bias, 64 drivers (2.76 µW at 3 V scaled to the 20 V span = 18.4 µW each) | 1.178 | 1.178 | 1.178 | Shulyzki 2010 (measured) + scaling |
| 8 | ASK demodulator + LSK modulator | 0.050 | 0.050 | 0.050 | measured + assumption |
| 9 | Safety monitors (POR, brownout, watchdog, self-check ADC) | 0.005 | 0.005 | 0.005 | assumption |
| 10 | Low-voltage regulator loss, 1.2 → 1.0 V | 0.193 | 0.193 | 0.191 | (calc) |
| | **Circuit load** | **2.465** | **3.617** | **2.324** | sum |
| 11 | **Dissipated, load / η (η = 0.70 rectifier)** | **3.52** | **5.17** | **3.32** | (calc) |
| | **Daily mean (20 % grasping)** | | | **3.4** | ≤ 15 mW (D-014) |

With M1 channel selection (D-023): daily mean 2.1–2.4 mW. If the ±10 V rails came from an 80 %
charge pump instead of the rectifier: +0.88 mW worst case. External headpiece: ~18 mW transmitted
while grasping (~26 mW worst) at 20 % coil efficiency, ~50 mW total, ~22 h on 300 mAh (estimate).
SAR bound: typical 1.4 W/kg (under 2 W/kg); worst sustained 2.1 W/kg by the crude all-in-10-g bound,
most of the loss is in the headpiece coil → field simulation needed.
