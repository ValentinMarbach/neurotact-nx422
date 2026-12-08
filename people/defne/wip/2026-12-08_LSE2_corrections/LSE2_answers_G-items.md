# LSE2 answers to the open gaps

**G16 Pitch and footprint.** The probe is 8 combs of 8 shanks (8 × 8 array). Baseline 400 µm pitch: 2.8 mm square, 7.8 mm², about one finger. 800 µm: 5.6 mm, thumb and index, about 31 mm², half the detail. 4 × 16 at 400 µm: 6.0 × 1.2 mm, 7.2 mm², but needs four combs of 16. The 64 shanks, 256 sites and 256 wires are the same in all three. At 400 µm a 40 µA pulse reaches r = 176 µm, so neighbouring shanks stay independent. Overlap starts at about 52 µA. Still a team decision.

**G2 Craniotomy.** EE's 10 × 5 mm is an assumption. The ≥ 15 × 15 mm layout figure is probably set by the M1 Utah arrays sharing the opening, so a smaller S1 footprint would not shrink it. Check against Valentin's layout.

**G3 One package or two.** The ribbons reach one package (about 30 mm). The limit is the feedthroughs: 460 on a 5–7 mm plate is a pitch of about 250–280 µm. I have no vendor source that this exists. If it does not, split into an S1 package (about 266) and an M1 package (192).

**G12 Current range and compliance.** Cap 50 µA = 10 nC per phase at 200 µs. Compliance V = I × R + 1.5 V polarisation + 0.5 V headroom, at a chronic 140 kΩ.
- 40 µA needs 7.6 V (±8 V). 50 µA needs 9 V (±10 V). 60 µA needs 10.4 V (±10 V is not enough). 100 µA needs 16 V (±16 V).
- Version A (±4 V) covers a fresh site only (49 kΩ), not a chronic one. Version C at ±8 V fails for 60 µA.
- 49 kΩ is the fresh access resistance ρ/(4a) for a 1000 µm² disc; 140 kΩ is an unsourced chronic (scar) estimate.
- Shannon: k = 1.85 is the lowest value where McCreery saw damage, k = 1.5 is the usual safe limit. Ours: 50 µA gives k = 1.0, 100 µA gives k = 1.6 (above safe). Cogan 2016: microelectrodes do not follow Shannon, so charge per phase is the better measure.
- The 4 nC damage figure comes from McCreery's microelectrode studies under long, high-rate stimulation, so it applies to that condition. Our 10 nC is above it; safety rests on the voltage monitors and the duty cycle.
- Power is 3.5 mW at 9 V, about 4.6 mW counted at a 12 V rail.

**G15 SIROF bias.** Stay unbiased and cap at about 50 µA. Bias is a chip-side change and can come later.

**G17 Buckling.** Keep the bare-tip stiffener (no shorter shanks, no shuttle). Bare tip 400 µm.
- Critical load P = π²EI/(0.7L)², with E = 8.5 GPa (to confirm).
- Unsupported 4 mm shank: 0.045 mN. 400 µm tip: 4.5 mN. At E = 2.8 GPa the 400 µm tip still holds 1.5 mN.
- Steps: 3.6 mm ÷ 100–200 µm = 18–36 steps.
- The 1 mN target is rodent data. Human pia force is unknown.

**G18 ACF or flip-chip.** Different joints, so no conflict.
- ASICs are flip-chip on a ceramic inside the package.
- Ribbons are ACF-bonded to the outer feedthrough pads after sealing, then sealed with silicone or parylene.
- Backup: gold ball bonds (needs an Au pad finish).
- PEG is moulded last. Sterilise with ethylene oxide.

**G19 Tracks on a 50 µm shank.** A 36 µm disc leaves about 7 µm per side. Use an elongated site, 20 × 54 µm (same area). That leaves 30 µm for three 4 µm lines with 4 µm gaps. No second metal layer needed. A 2 µm Pt line over 4 mm at 200 nm is about 1 kΩ.

**G20 Impedance at 1 kHz.** A calculation, not a measurement. Access resistance ρ/(4a) = 49 kΩ at 3.5 Ω·m, up to 140 kΩ (LSE1). Use 140 kΩ for compliance and 49 kΩ as the lower bound. Self-check: compare each site to its own day-one value.

**Galvanic corrosion in the Al release.** Anodic Al release in NaCl is published (Metz 2005), but not on a Pt/SIROF stack. Risk is low while polyimide separates them and higher if pads touch Al or are biased. Keep pads floating, keep the bath short, test on a sacrificial wafer first.

**Fallback release.** Thin SiO₂ sacrificial layer (used for one polyimide probe I found, etch to check against Ti). Water-soluble layers do not survive the 350 °C cure. None tried on our stack.

**G27 Figures (mine).** Masks, cross-section and comb top view are done: 6_masks.png and 7_crosssection.png.

**G28 Outdated lines.** Resolved by taking the PDF as correct: Ti/Pt/Ti 20/200/20 nm, 18–36 steps, seven cleanroom steps (four masks), 8 combs of 8.
