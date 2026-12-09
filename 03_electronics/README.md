# 03 — Electronics: recording, stimulation, on-chip processing (guidelines §2)

**Owners:** Heliya (circuits, power — EE) · Alae (on-chip AI, decoder/encoder, latency — CS) — _to confirm_
**Subfolders:** `recording/` · `stimulation/` · `on-chip-ai/`

**Main document (Heliya):** [`electronics_and_power.md`](electronics_and_power.md) — electrodes, stimulator,
safety and supply, wireless link, touch path, package, power budget, M1 channel selection, latency, risks.
PDF export: [`NeuroTact_Electronics_and_Power.pdf`](NeuroTact_Electronics_and_Power.pdf).
Computing side (Alae, draft): [`people/alae/NeuroTact_Computing_and_Signal_Processing.pdf`](../people/alae/NeuroTact_Computing_and_Signal_Processing.pdf).

⚠️ TA: *"since your device both records and stimulates, you must also address the recording part"*.

Legend: `[x]` done · `[ ] 🟡` in progress · `[ ]` missing.

## Recording (guidelines)
- [ ] Expected amplitude range and bandwidth (LFP, spikes, evoked responses) → gain and filter design
- [ ] DC offset and electrode drift in the design
- [ ] 🟡 Sampling rate, derived from bandwidth and required SNR → M1 at 2,048 S/s per channel for spike-band power (300–1000 Hz) and LFP (Alae, deck); anti-alias corner near 1 kHz; justification to write
- [x] On-device processing vs raw transmission; **data rate at each stage** → decoding on the M1 chip, 3.2 kb/s out while moving (0.64 kb/s at rest); 6 zone pressures + slip flags sent in, 12.8 kb/s (one 64-bit packet / 5 ms), encoded on the S1 chip; 80 kb/s up only during calibration; proposed 64-bit packet layouts in the [link section](electronics_and_power.md#wireless-power-and-data-link), D-025, D-029
- [x] Number of simultaneous channels and trade-offs (power, area, multiplexing) → 192 M1 ch (MiBMI front end, 883 µW, 2.46 mm²); no S1 recording (D-026); M1 channel selection 16 at rest / top 96 while grasping — [channel selection](electronics_and_power.md#channel-selection-on-m1), D-023
- [ ] 🟡 Filter + ADC architecture (block diagram) and front-end trade-offs → MiBMI kept as is (Alae: 24 front ends × 8 ch, 10-bit SAR ADC each); block diagram and our own justification still to write

## Stimulation (guidelines)
- [x] Pulse parameters (amplitude, width, frequency, biphasic, timing) → D-032 (0–50 µA, 200 µs/phase, 10 nC, ≤ 300 Hz, charge window 1.0 µC/s per site, D-031)
- [x] Current vs voltage control and why → current-steering drivers, charge set independently of impedance — [stimulator](electronics_and_power.md#stimulator)
- [ ] 🟡 Stimulator circuit architecture (block diagram): 64 drivers + switch matrix to 256 sites → described in text (monopolar, DC-blocking caps, switch matrix); diagram missing
- [x] Compliance voltage from site impedance (TA) → ±10 V = 50 µA × 140 kΩ (chronic access resistance; 49 kΩ fresh, ρ/4a) + 1.5 V polarisation + 0.5 V headroom = 9 V; reaches the 50 µA cap up to 160 kΩ — [stimulator](electronics_and_power.md#stimulator), D-018, C7 closed 9 Dec
- [x] **TA:** safety limits in hardware, independent of the algorithm (max current, charge balance, link loss) → 50 µA / 10 nC cap, 1.0 µC/s per-site charge window, DC-blocking caps (100 mV per phase, ≥ 25 V), brownout off, 15 ms link-loss ramp, CRC before firing, impedance check — [safety and supply](electronics_and_power.md#safety-and-supply), D-019; daily self-check limits E_mc −0.6 V, interphase −1.5 V (D-030)

## On-chip intelligence (TA feedback)
- [ ] 🟡 Define the NN concretely: inputs, outputs, size, update rate; ops/s and power → Alae draft: ridge regression baseline (768 weights, < 0.1 µW); 32-unit network option (~110 k weights, 0.016 mW, budgeted)
- [ ] 🟡 Map TouchSim (peripheral nerve) responses to cortical stimulation patterns; per-patient adaptation → I = a·F + b·onset + c·release + d·slip, a–d per finger, threshold + max per site — [tactile section](electronics_and_power.md#tactile-features-measure-analyze-encode)
- [x] Justify encoder on implant vs external (C6) → resolved 27 Nov: encoder on the S1 chip, next to the site table and hardware limits; robot side sends pressures only — D-025 (supersedes D-016)
- [ ] 🟡 Drift: which recorded signal detects it, how stimulation artifacts are handled (blanking?) → physiology: evoked response on neighbouring sites 2–5 ms after the pulse, ~2 ms blanking (LSE1 full explanations §2); 27 Nov: no S1 recording (evoked responses = next step), M1 artefact filtered, no blanking (D-027); calibration = once + daily self-check + weekly staircase (D-026)
- [x] Latency budget per block → motor ~26 ms, touch ~5–20 ms (5 ms frame) — [latency](electronics_and_power.md#latency-budget)

## Key numbers
| Quantity | Value | Source |
|---|---|---|
| Implant power ceiling | 15 mW | D-014 |
| Implant dissipation | 3.5 mW grasping · 5.2 mW worst · 3.3 mW rest · 3.4 mW daily mean | (calc) [power budget](electronics_and_power.md#power-budget) |
| With M1 channel selection | 2.1–2.4 mW daily mean | (calc) D-023 |
| Current drivers | 64, ±10 V compliance, 50 µA (10 nC) cap, 1.0 µC/s per-site window; bias 18.4 µW each (1.18 mW total) | D-004, D-018, D-032 |
| Data across the skin | ~3 kb/s out + ~13 kb/s in (raw ≥ 100 kb/s each way) | D-025, D-020 |
| MiBMI reference front end | 883 µW, 192 ch; two chips, ~8 mm² total (2.46 mm² BMI chipset) | Shaeri 2024; EPFL news 2024 |
| Latency (electronics) | motor ~26 ms · touch ~5–20 ms | (calc) |
