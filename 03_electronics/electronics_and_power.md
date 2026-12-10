# NeuroTact — Electronics and Power: Design Choices and Budgets

Heliya Shakeri · last updated 9 Dec 2026: S1 stimulation set to 50 µA / 10 nC / ±10 V from the Pittsburgh human charge-density reference (closes C7) · PDF export: [`NeuroTact_Electronics_and_Power.pdf`](NeuroTact_Electronics_and_Power.pdf)

## Summary

The NeuroTact electronics dissipate an estimated 3.5 mW while grasping, 5.2 mW in the worst case and 3.3 mW at rest. That is about a third of the 15 mW ceiling we set to keep tissue heating below 1 °C. NeuroTact is for people with tetraplegia after cervical spinal cord injury: it decodes movement from M1 to drive a robot arm and hand, and restores touch through S1. The design records from two platinum Utah arrays in M1 and stimulates through a 256-site SIROF polyimide array in S1, driven monopolarly by 64 current sources (at most 50 µA, ±10 V compliance) behind DC-blocking capacitors. Both chips sit in one skull-recessed titanium package; the receiving coil lies beside it, and a single 13.56 MHz inductive link carries power and data. The robot side sends the hand's zone pressures and slip flags in one small packet every 5 ms, and the S1 chip turns them into currents, so the electronic part of the touch loop takes about 5–20 ms.

This section covers the electrodes, stimulator, wireless link, package and the power and latency budgets. Every number is either measured in a cited study or estimated, with the assumption stated.

## Electrodes

We record M1 with two 96-channel Utah arrays with platinum tips, giving 192 recording channels. This matches the 192-channel recording front end of the [MiBMI chipset](https://x-mol.com/paper/1827401830204252160). Platinum is enough because M1 only records. In the longest human bidirectional implant, the stimulated S1 arrays had SIROF tips and the motor arrays had non-stimulated platinum tips ([Hughes et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8500669)).

We stimulate S1 through our polyimide array: 64 shanks with 4 SIROF sites each, 256 sites of about 1000 µm² (A = 10⁻⁵ cm²). The sites are elongated, 20 × 50 µm, so that the tracks to the deeper sites pass beside them on the 50 µm shank without a second metal layer. The 64 shanks form a 6.0 × 1.2 mm strip, 4 rows of 16 at 400 µm pitch along the lip of the central sulcus, made of 8 combs of 8 shanks (two per row). At the hardware current cap of 50 µA and 200 µs per phase, the charge per phase and the charge density are:

*Q* = *I* · *t* = 50 µA × 200 µs = 10 nC = 0.010 µC  ·  *D* = *Q* / *A* = 1000 µC/cm² = 1.0 mC/cm²  ·  *k* = log₁₀ *D* \[µC/cm²\] + log₁₀ *Q* \[µC\] = 3.000 − 2.000 = 1.00 < 1.5

The safety margin depends on the coating's real charge-injection capacity. SIROF on polyimide injects 1–9 mC/cm² on the bench, depending on pulse width, area and bias ([Cogan et al., 2009](https://www.pubmed.gov/18837458/)). In tissue and without bias the usable capacity is several times lower, and unbiased SIROF has been reported to saturate near 50 µA at 200 µs, which is 1.0 mC/cm² on our site. Flexible polyimide shanks with SIROF plus PEDOT:PSS were pulsed at 2.3 mC/cm² (75 % of their maximum) for over 10 billion pulses with barely any change in impedance ([Chalmers flexible-shank study](https://research.chalmers.se/publication/540345/file/540345_Fulltext.pdf)). We therefore cap the current at 50 µA, use SIROF without bias, and keep PEDOT:PSS as the fallback coating.

Shannon's criterion was fitted on McCreery's data from large discs on the surface of cat cortex. In it, k = 1.85 is the lowest value at which damage was seen, and k = 1.5 is the limit usually used as safe ([Shannon, 1992](https://pubmed.ncbi.nlm.nih.gov/1592409/)); our k = 1.00 is below both. But microelectrodes do not follow Shannon's relation between charge per phase and charge density, and damage also depends on pulse rate, duty cycle and duration ([Cogan et al., 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5386002)), so k is only a reference point here.

We set the cap by comparison with human use. The SIROF tips of Utah arrays expose about 2000 µm² ([SIROF microelectrode arrays in cat cortex](https://pmc.ncbi.nlm.nih.gov/articles/PMC7441535)), and in the longest human S1 implant they were driven at 2–100 µA with 200 µs cathodal phases for over 1500 days ([Hughes et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8500669)): at most 20 nC per phase, or 1.0 mC/cm². On our 1000 µm² sites, 50 µA gives 10 nC and the same 1.0 mC/cm², so our cap does not exceed the charge density already used chronically in humans, and it sits where unbiased SIROF saturates, so no bias is needed. McCreery's microelectrode studies, summarised by Cogan et al., saw damage from a few nC per phase under prolonged high-rate stimulation; our 10 nC cap is above that, which we state as a trade-off rather than a claim of zero risk. Most stimulation sits near threshold, which we estimate at 8–20 µA (1.6–4 nC) for our sites; with a just-noticeable difference of about 13–15 µA, a 50 µA cap leaves 2–3 intensity steps above threshold, and a site whose threshold exceeds 40 µA is replaced by another depth on the same shank. The two other options the team weighed were 0–60 µA, which needs an anodic SIROF bias and exceeds the human density by 20 %, and 0–100 µA, which doubles it.

On top of the 10 nC per-phase cap, the hardware limits each site's total charge to 1.0 µC in any 1 s, the charge of 100 Hz at the cap. Holding at 50 Hz and 50 ms bursts at 300 Hz pass; sustained 300 Hz at the cap is clipped. This replaces the 15 s on / 15 s off duty cycle proposed earlier, which would cut touch off in the middle of a grasp.

For the compliance voltage, what matters is the resistance of the tissue between a site and the return electrode, the access resistance, which appears the moment current flows. The 1 kHz impedance quoted for coatings (46.5 kΩ on 15 × 15 µm sites of the same flexible shanks, measured in saline) mostly describes the electrode surface, and saline conducts several times better than cortex, so it cannot be scaled to our site. For a disc of radius a in tissue of resistivity ρ, the access resistance is R = ρ / (4a). Our 1000 µm² site has a = 17.8 µm; with ρ ≈ 3.5 Ω·m for grey matter, R = 3.5 / (4 × 17.8 × 10⁻⁶) ≈ 49 kΩ right after implantation. The scar that forms around a chronic implant raises it; 70–140 kΩ is the team's estimate for a chronic site. We size the compliance on the chronic 140 kΩ (below). The daily self-check measures the real value.

## Stimulator

The S1 chip has 64 independent current-steering drivers, one per shank, routed to the 256 sites through a 256-to-64 switch matrix that picks which of the shank's 4 depths is active, normally the one in area 3b. Compliance is ±10 V. Pulses are cathodic-first and charge-balanced, at most 50 µA (10 nC per phase) and 300 Hz; per unit area this equals the 100 µA used in human S1 for years on Utah tips twice our size ([Pittsburgh ICMS adaptation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10308851)). Active charge-neutralization switches keep residual DC below 10 nA. Stimulation is monopolar: each site returns its current through a large platinum return electrode on the package, so only one site resistance appears in the compliance budget below. Bipolar stimulation between two sites would double the resistive drop.

**Base chip.** We build the S1 chip on the 64-channel stimulator IC of Cheon et al. (JSTS 2025) for its drivers, DACs, SPI control and charge balancing. As published it runs from a single 5 V supply with 4.9 V compliance and passive charge balancing (0.75 nC residual per pulse): with a monopolar return at mid-supply that gives only about ±2.45 V, and the residual would be 7.5 % of a 10 nC phase. We therefore add two things in the 0.18 µm high-voltage process: output stages on ±10 V rails, and active charge neutralization (residual DC below 10 nA). The result is a design choice, not an existing chip.

The compliance voltage has to cover three things: the drop across the access resistance, the electrode polarization, and the driver's own headroom. For polarization we use 1.5 V, because the Pittsburgh team disabled any electrode whose interphase voltage went below −1.5 V ([Hughes et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8500669)).

*V*comp = *I*max · *R*access + *V*pol + *V*head = 50 µA × 140 kΩ + 1.5 V + 0.5 V = 9 V → ±10 V rails

The current sources draw from the ±10 V rails whatever the electrode voltage, so each biphasic pulse costs E = V·(2Q): 10 V × 20 nC = 200 nJ at the 50 µA cap, and 10 V × 16 nC = 160 nJ for a typical 40 µA pulse. The stimulation power is that energy times the pulse rate, summed over active drivers, and the charge window bounds it per site:

*P*stim = *N*active · *V*rail · 2*Q* · *f*, with *Q* · *f* ≤ 1.0 µC/s per site

| Case | Active sites | Rate and current | Stimulation power (mW) |
| --- | --- | --- | --- |
| Typical pinch: 2 fingers × groups of 4 | 8 | 100 Hz at 40 µA | 0.13 |
| Onset or slip burst (50 ms) | 8 | 300 Hz at 50 µA | 0.48 during the burst |
| Worst sustained case: all 64 sites at the charge-window limit | 64 | 1.0 µC/s each | 1.28 |

Stimulation power stays small because of the charge window; without it, all 64 sites at 300 Hz and 50 µA would draw 3.84 mW. The ±10 V rails cover the chronic case: at 140 kΩ the drivers can push (10 − 2) V / 140 kΩ = 57 µA, above the 50 µA cap, and they reach the cap up to 160 kΩ. At ±4 V they would have pushed only 14 µA at 140 kΩ, below most thresholds. If a driver still runs out of voltage, it delivers less current, not more: a loss of function, not a safety risk. The price of ±10 V is the driver bias (row 7 of the power table), which scales with the 20 V span. Lowering the rails for sites whose self-check shows a low resistance, or switching the drivers off at rest, would recover most of it; we do not budget either.

### Safety and supply

**Single-fault DC protection.** Charge neutralization handles normal operation but not a failed part. Implantable stimulator standards expect that a single fault, such as a driver transistor shorted to a rail, does not drive DC into tissue. We therefore put a 100 nF ceramic DC-blocking capacitor in series with each of the 64 drivers, inside the titanium package, between the driver and the switch matrix. One 10 nC phase charges it by only 10 nC / 100 nF = 100 mV; the capacitors are rated for at least 25 V. Placing the capacitors on the driver side needs 64 parts instead of 256. The remaining risk is a switch in the matrix failing towards a rail, which 256 capacitors on the site side would also cover, at four times the board space.

**Supply rails.** The receiver is a dual-output rectifier. One output gives the ±10 V rails for the drivers directly. The other gives about 1.2 V, which a low-dropout regulator brings down to the 1.0 V used by the low-voltage circuits. Stepping 10 V down to 1.0 V with a linear regulator alone would waste 90 % of that power. The 1.2 → 1.0 V regulator wastes 0.2 / 1.2 of its input, which is row 10 of the power table. If the ±10 V rails came from an 80 %-efficient charge pump instead, the 2.46 mW drawn from them in the worst case (stimulation and driver bias) would cost 2.46 / 0.8 − 2.46 = 0.61 mW more load, or 0.88 mW dissipated.

**Power loss.** The implant has no battery, so removing the headpiece or bumping the coil cuts power. A power-on reset and a brownout detector disable all 64 drivers and open the switch matrix as soon as the rectified supply drops, and stimulation restarts only after the start-up check. Separately, stimulation ramps to zero if no valid touch packet arrives for 15 ms.

**Start-up and memory.** The 1 kB site table (thresholds, maxima, groups and usable flags) and the 8 encoder coefficients are kept in non-volatile memory on the S1 chip. The decoder's weights sit in SRAM, which loses its content without power, so the headpiece stores them and reloads them over the 106 kb/s downlink at start-up. The linear decoder (768 weights of 8 bits, 6.1 kbit) reloads in about 0.06 s; the 32-unit network, if it is used, needs 0.88 Mbit / 106 kb/s ≈ 8.3 s. Stimulation and decoding stay off until both the table and the weights pass a CRC check.

**Daily self-check.** Once a day, for about a minute, the S1 chip sends a 5 µA pulse, too weak to feel, through every site. One shared ADC behind a multiplexer samples the electrode voltage twice in each phase, so the chip needs no recording front end. The voltage step at the very start of the phase is the drop across the access resistance, so R = V\_start / I; the rise during the phase is the electrode polarization. Dividing the end-of-phase voltage by the current would mix the two. The electrode potential limits (Eₘc above −0.6 V, interphase above −1.5 V) matter at the working current, so the same ADC also samples them on ordinary stimulation pulses during use. A site is flagged if R doubles or falls to a quarter, if its driver hits the compliance limit, or if either potential limit is crossed; the switch matrix then moves its group to another depth on the same shank. The measured resistances replace our 50 kΩ assumption in the compliance budget.

## Wireless power and data link

One 13.56 MHz inductive link carries both power and data. Its receiving coil sits outside the titanium package, beside it on the skull, because a metal case would block the field. The materials team notes that Wise et al. recommend carriers below 10 MHz for links of a few centimetres; we keep 13.56 MHz because it is an ISM band with standard NFC parts, it allows a small implanted coil, and the demodulators and batteryless links cited here run at it. Its losses are budgeted explicitly: the rectifier loses 30 % (row 11 of the power table) and coil-to-coil coupling through the scalp is 10–30 %, which sets the headpiece power below. 6.78 MHz would lower tissue absorption at the cost of a larger coil. Data going in uses amplitude-shift keying (ASK) at a raw rate of about 106 kb/s. Data coming out uses load-shift keying (LSK) at 100 kb/s or more. There is no radio inside the body. A batteryless implant already runs half-duplex 106 kb/s down and 30 kb/s up over one 13.56 MHz power link ([Sensors and Actuator Networks, 2025](https://www.mdpi.com/2224-2708/14/5/92)). Passive phase-shift keying reaches 1.35 Mb/s up over the same carrier ([UCL PPSK](https://discovery-pp.ucl.ac.uk/id/eprint/1529004/1/07569109.pdf)). So our need is well inside what has been demonstrated.

The raw bit rate matters more than the average traffic. Our average traffic is small: 3.2 kb/s out while moving (one 64-bit decoder packet every 20 ms; 0.64 kb/s at rest, one every 100 ms) and 12.8 kb/s in (one 64-bit touch packet every 5 ms). What sets latency is how long one packet spends on air. A 64-bit packet takes 21 ms at 3 kb/s, 2.1 ms at 30 kb/s, and about 0.6 ms at 100 kb/s. We therefore specify raw rates of at least 100 kb/s each way, even though the average load is small. The one heavy stream is calibration: the M1 chip then sends all 192 channel features every 20 ms, 192 × 8 bits / 20 ms = 76.8 kb/s, about 80 kb/s with headers. This fits the 100 kb/s raw uplink because touch packets are paused during that step.

We propose these packet layouts, to agree with the computing part. Uplink: 4 decoder outputs of 11 bits (3D velocity and hand opening) + engagement score 4 + sequence number 4 + CRC 8 + 4 spare = 64 bits. Downlink: 6 zone pressures of 8 bits + 6 slip bits + CRC 8 + 2 spare = 64 bits. Neither needs a header, because the link layer marks the start of each frame and the half-duplex schedule tells the two directions apart.

The link is half-duplex, so the two directions take turns. Each 5 ms frame holds one 0.6 ms downlink packet, and one 0.64 ms uplink packet is needed every 20 ms, so the uplink fits easily in the 4.4 ms left in a frame.

On the implant side, the rectifier and regulators set how much of the received power turns into heat. Published 13.56 MHz receivers reach 72–75 % efficiency ([references in Sci. China Inf. Sci. 2022](https://ouci.dntb.gov.ua/works/4Vg0q1Yl)). We budget η = 70 %, so the implant dissipates the circuit load divided by 0.7.

**External headpiece power.** The implant takes in about 3.5 mW while grasping and at most 5.2 mW. Coil-to-coil efficiency for a small implanted coil a few millimetres to a centimetre under the scalp is typically 10–30 %. At 20 %, the headpiece must transmit about 18 mW while grasping and 26 mW in the worst case, or 22–32 mW from its battery with an 80 %-efficient coil driver. With its microcontroller and the connection to the robot, the headpiece uses roughly 50 mW in normal use. A 300 mAh lithium battery (about 1.1 Wh) then lasts about 22 hours, and a 500 mAh cell about a day and a half. These are estimates; the link efficiency is the number to confirm.

## Tactile features: measure, analyze, encode

The hand measures, a program on the robot side extracts the touch features (zone pressures and slip), the external headpiece forwards them through the link, and the S1 chip applies the encoder rule and turns the result into pulses on the right electrodes. The outside never computes a current: the implant alone decides every current, next to its site table and its hardware limits (team decision of 27 Nov). The robot-side program runs on a small computer beside the robot, not inside the UR control box: the ur\_rtde library that sends arm commands is a client that runs on an external computer, and code inside the control box would have to be packaged as a URCap.

| Stage | Where | What it does |
| --- | --- | --- |
| Measure | PSYONIC hand and UR arm (bought) | 12 fingertip sensors on thumb and index, 6 per finger ([PSYONIC API](https://pypi.org/project/ability-hand/)); finger positions and motor current; wrist force and torque ([UR5e datasheet](https://cdn.elmark.com.pl/34833)) |
| Extract | Robot side: small computer beside the robot | Per finger: 3 zone pressures, slip flags; grip reflex on slip |
| Forward | External headpiece | One 64-bit packet per 5 ms through the 13.56 MHz link, 12.8 kb/s |
| Encode and stimulate | S1 chip | Contact state, onset and release, encoder rule per zone, per-electrode scaling, current cap, pulse timing, link-loss safety |

Slip is flagged when, during holding, the pressure on a finger drops suddenly while its motor current stays the same (the hand still grips as hard), when the centre of pressure moves quickly across the finger's 6 sensors, or when sideways force at the wrist nears the grip force. Because the analysis runs outside the body, the wrist force costs no link bandwidth. Stiffness is the rise in force per unit of finger closure in the first \~100 ms after contact. The hand closes at a steady speed, so the onset term already tracks how fast force rises, and stiffness may come across without a new term; we test that first with foam, rubber and wooden objects.

The encoder rule gains one term: a short high-frequency burst on slip, computed within the 5 ms frame. Contact location chooses which of the finger's electrode groups receives the pulses.

*I* = *a* · *F* + *b* · onset + *c* · release + *d* · slip

### Processing on the robot side and on the S1 chip

The work is split in two. Every 5 ms frame (200 Hz), the robot-side program runs steps 1–4 and the S1 chip runs steps 5–10.

1. Robot side: read the 12 fingertip sensors, finger positions, motor current and wrist force; subtract each sensor's offset and apply its gain.
2. Sum each finger's sensors per zone (tip, middle, base: 2 sensors each).
3. Flag slip as above and tighten the grip at once (the reflex); the hand command is the tighter of the decoded closure and the reflex, so the reflex never opens the hand against the patient.
4. Pack the 6 zone pressures (8 bits each), 6 slip bits and a CRC into one 64-bit packet.
5. S1 chip: check the packet's CRC. After 3 missing or corrupt frames (15 ms), stimulation ramps to zero.
6. Update each finger's contact state (none, onset, hold, release), with hysteresis on the contact threshold.
7. Low-pass the frame-to-frame force change: its positive part is the onset term, its negative part the release term; a slip bit starts a burst held for about 50 ms.
8. Compute the intensity per zone with the rule above, clipped to 0–1, and set the zone's pulse rate from it, from about 50 Hz while holding to 300 Hz in bursts.
9. For each of the zone's 1–4 recruited sites: current = threshold + intensity × (maximum − threshold), then the hardware current cap.
10. Fire all active sites together.

The coefficients a, b, c and d are shared per finger, not set per site: 8 values in total, stored in the S1 chip's non-volatile memory. They are fitted on TouchSim and adjusted with the patient's reports, and written over the link from the headpiece in the clinic, so retuning them needs no surgery. Each site stores only its threshold, maximum, group number and a usable flag, about 3 bytes, so the 256-site table takes under 1 kB. The weekly threshold staircase updates only the thresholds and maxima, by at most ±20 % per session; a maximum can only go down, and the hardware cap never changes.

The chip's share is the packet check, the contact state and the rule for 6 zones, and up to 24 electrode scalings per frame: a few thousand operations per second, well under 0.1 µW, so row 5 of the power table is unchanged. The robot side's share is trivial for any small computer.

We split the work this way for safety. The implant alone decides every current, next to the site table and the hardware limits, so no fault or bad packet outside the body can command a current. Feature extraction stays outside, where the wrist force and the motor current are available, where it can be retuned freely, and where the grip reflex acts without a round trip through the implant. The packet is the same size either way: 64 bits every 5 ms, 12.8 kb/s, and 0.6 ms of airtime, instead of about 36 kb/s if the raw sensor values were sent. If the link drops, stimulation ramps to zero within 15 ms.

The hand is powered from the arm side, not from the implant budget. The UR marketplace listing asks for a 12 V supply of 10 A or more ([Ability Hand for UR](https://www.universal-robots.com/marketplace/products/01tTt00000BlAFJIA3/)), which a UR5e tool flange may not provide, so a separate supply may be needed.

## Package and thermal

We put all the electronics in one skull-recessed titanium package and put no chips on the cortex. Polyimide ribbons connect the package to the M1 and S1 arrays. M1 and S1 face each other across the central sulcus, so one craniotomy reaches both, and one power-management circuit and one clock serve both chips. The receiving coil is not inside the case: a titanium shell blocks the 13.56 MHz field, so the coil lies flat on the skull beside the package, under the scalp and as close to the skin as possible. It is encapsulated on its own and enters the package through two feedthroughs.

The literature shows why no chip should sit on the cortex:

| Configuration | Power for about 1 °C rise | Source |
| --- | --- | --- |
| One 2 × 2 × 0.5 mm chip in tissue | 5.3 mW | [Silay et al., 2011](https://dx.doi.org/10.1007/s12668-011-0009-2) |
| Two such chips 10 mm apart | 9.3 mW | [Silay et al., 2011](https://dx.doi.org/10.1007/s12668-011-0009-2) |
| Chip mounted on a Utah array | 13 mW gave 1.2–1.3 °C | [Kim et al., Utah](https://collections.lib.utah.edu/dl_files/9d/e4/9de41d767090905977076379a64caa1a98416ac1.pdf) |
| Wireless cortical implant, one body / two bodies | 17.5 mW / 35 mW | [Silay et al., 2011](https://dx.doi.org/10.1007/s12668-011-0009-2) |
| Titanium skull unit | 47–81 mW | [Serrano-Amenos et al., 2023](https://doaj.org/article/aa30c8354ca8418a8cf79bf38a0b4b80) |

Our 15 mW ceiling is therefore conservative for a skull-recessed package. Our estimated 3.3–5.2 mW leaves a wide margin.

The real limit of the package is its feedthrough count, not its temperature. Keeping the switch matrix inside the package, we need about 460 hermetic feedthroughs: 192 for M1, 256 for S1, and about 10 for references, grounds and the coil. Co-fired alumina–platinum feedthroughs reach 1,000 per cm² ([Gill et al., 2013](https://www.cambridge.org/core/product/895CB985606F9C737CEA31AAE76B2F8E)), and an Al₂O₃ system reaches 20 per mm² ([PubMed 22255880](https://www.pubmed.gov/22255880/)). So 460 feedthroughs fit in about 23–46 mm², a plate about 5–7 mm on a side. One package with the switch matrix inside is therefore feasible. Moving the switch matrix out to the array would cut S1 to 64 feedthroughs, but it would put active silicon on the cortex, so we do not do it.

## Power budget

The implant dissipates about 3.5 mW while grasping, 5.2 mW in the worst case and 3.3 mW at rest, or 3.4 mW averaged over a day with 20 % grasping. Two blocks dominate: the bias of the 64 drivers on the ±10 V rails (1.18 mW) and the 192-channel M1 front end (0.88 mW), together about 80 % of the 2.5 mW load during a typical grasp. Rest and grasping are close, because both run all the time. Each row is numbered; its calculation and source follow the table.

| # | Block | Grasping (mW) | Worst case (mW) | Rest (mW) | Basis |
| --- | --- | --- | --- | --- | --- |
| 1 | M1 recording, 192 ch | 0.883 | 0.883 | 0.883 | Measured (upper bound) |
| 2 | NN decoder (32-unit): compute + weight memory | 0.016 | 0.016 | 0.005 | Calculated from measured energies (upper bound; linear decoder first) |
| 3 | LFP gate | 0.002 | 0.002 | 0.002 | Calculated |
| 4 | S1 recording (none in this design) | 0 | 0 | 0 | No recording in S1 (team decision 27 Nov) |
| 5 | Touch encoder + electrode mapping + pulse sequencer | 0.010 | 0.010 | 0.010 | Calculated + assumption |
| 6 | Stimulation delivered (±10 V) | 0.128 | 1.280 | 0 | Calculated; worst case bounded by the charge window |
| 7 | Driver bias, 64 drivers | 1.178 | 1.178 | 1.178 | Measured per driver, scaled to the ±10 V span |
| 8 | ASK demodulator + LSK modulator | 0.050 | 0.050 | 0.050 | Measured + assumption |
| 9 | Safety monitors: power-on reset, brownout, link watchdog, self-check ADC | 0.005 | 0.005 | 0.005 | Assumption |
| 10 | Low-voltage regulator loss, 1.2 → 1.0 V | 0.193 | 0.193 | 0.191 | Calculated |
|  | **Circuit load** | **2.465** | **3.617** | **2.324** | Sum of rows 1–10 |
| 11 | **Dissipated in implant (load / 0.70)** | **3.52** | **5.17** | **3.32** | Calculated |

### How each row is calculated

**Row 1 · M1 recording.** MiBMI records 192 channels and runs a 512-channel decoder in 65 nm CMOS, consuming 883 µW in total. It is a two-chip set, a recording chip and a decoding chip, about 8 mm² together (\[EPFL\](https://actu.epfl.ch/news/an-entire-brain-machine-interface-on-a-chip-7)); the 2.46 mm² in the paper's title is the area of the BMI chipset itself ([Shaeri et al., 2024](https://x-mol.com/paper/1827401830204252160)). We charge the full 883 µW to recording alone. This over-counts, because MiBMI's own decoder is included in that figure. The front end stays on at rest, because the LFP gate needs its signal. Our M1 chip samples at 2,048 S/s per channel (spike-band power and LFP), lower than MiBMI's broadband recording; this mainly saves ADC and digital power, while the amplifiers, usually the largest part, barely change. MiBMI does not publish the breakdown, so 0.883 mW stays an upper bound. At 2,048 S/s the Nyquist frequency is 1,024 Hz, just above the 1,000 Hz top of the spike band, so the anti-alias filter must be steep, or the band narrowed to about 300–800 Hz.

**Row 2 · NN decoder.** We use the shallow network of [Willsey et al., 2022](https://chestekresearch.engin.umich.edu/wp-content/uploads/sites/189/2022/11/Willseyetal_Nature_2022.pdf) with its hidden layers narrowed from 256 to 32 units (see Design risks, item 1). It keeps the time-feature layer (3 time bins → 16 features per electrode), uses 192 electrodes, and has 4 outputs (3D hand velocity and one hand-opening value: thumb and index make the pinch, the other fingers follow). The multiply-accumulates (MACs) per inference are:

*N*MAC = (192 · 3 · 16) + (16 · 192 · 32) + (32 · 32) + (32 · 32) + (32 · 4) = 9,216 + 98,304 + 1,024 + 1,024 + 128 ≈ 1.10 × 10⁵ per inference

One inference per 20 ms bin gives 5.48 × 10⁶ MAC/s. In 45 nm CMOS, an 8-bit multiply costs 0.2 pJ, an 8-bit add 0.03 pJ, and a 32-bit read from an 8 KB SRAM 5 pJ ([Horowitz, ISSCC 2014, table via MIT 6.5930](https://csg.csail.mit.edu/6.5930/lectures/L11-Advanced_Tech.pdf)). Fetching one 8-bit weight therefore costs 5 / 4 = 1.25 pJ, and one MAC about 1.5 pJ. We use 2 pJ to allow for 65 nm.

*P*compute = 5.48 × 10⁶ MAC/s × 2 pJ = 0.011 mW

The network has about 110,000 weights, which is 0.88 Mbit (0.84 Mb in binary units) at 8 bits. A 65 nm low-leakage SRAM macro leaks 12 µA per Mb at its 0.5 V retention voltage, array and periphery included ([Wang et al., Intel, JSSC 2008](https://search.isc.ac/inventory/49/1051357.htm)). That is 0.5 V × 12 µA = 6 µW per Mb, so the weight memory leaks 0.84 × 6 µW = 0.005 mW, at rest too. The total is 0.011 + 0.005 = 0.016 mW.

**Row 3 · LFP gate.** Per channel and per sample, the gate runs one biquad band-pass filter (5 multiplies, 4 adds), then squares and accumulates (1 multiply, 1 add). That is 6 multiplies and 5 adds. With 16-bit operations at 0.62 pJ per multiply and 0.18 pJ per add (45 nm; [Pedram et al.](https://ar5iv.labs.arxiv.org/html/1602.04183)), this is 4.6 pJ per sample. At 1 kS/s on 192 channels: 1.92 × 10⁵ s⁻¹ × 4.6 pJ = 0.9 µW. Doubled for 65 nm, it is 1.8 µW, about 0.002 mW.

**Row 4 · S1 recording.** There is none. The team decided on 27 Nov not to record in S1: calibration uses the patient's answers in a weekly threshold staircase, and the daily self-check reads electrode voltages through one shared ADC (row 9), not through recording channels. Automatic recalibration from evoked responses is a next step; it would add 64 channels at about 4.6 µW each (0.29 mW) while they run.

**Row 5 · Touch encoder, electrode mapping and pulse sequencer.** The S1 chip checks each packet, runs the encoder rule for 6 zones and scales up to 24 electrodes per 5 ms frame: a few thousand operations per second and well under 0.1 µW. The real cost is the sequencer that times pulses for 64 drivers. We allocate 10 µW for its clock and leakage, which is an assumption.

**Row 6 · Stimulation delivered.** As derived in the Stimulator section, a typical 40 µA pulse costs 160 nJ and a pulse at the 50 µA cap 200 nJ on the ±10 V rails. A typical grasp is 8 sites × 100 Hz × 160 nJ = 0.128 mW. The worst sustained case is all 64 sites at the charge-window limit of 1.0 µC/s: 64 × 1.0 µC/s × 2 phases × 10 V = 1.28 mW. Short bursts can briefly exceed this, up to 3.84 mW with all 64 sites at 300 Hz, but the window keeps the average.

**Row 7 · Driver bias.** A compact current-mode stimulator driver for 10–250 µA outputs measured 2.76 µW of quiescent power per driver, in 0.35 µm CMOS from a 3–3.3 V supply ([Shulyzki et al., ISCAS 2010](https://www.eecg.utoronto.ca/~roman/professional/pubs/pdfs/iscas11_stim.pdf)). Our drivers sit between ±10 V rails, a 20 V span. With the same bias current, quiescent power scales with the supply, so we scale by 20 / 3 ≈ 6.7, to 18.4 µW per driver. We keep all 64 drivers biased at all times: 64 × 18.4 µW = 1.178 mW in every state. This is now the largest row and the most conservative one: only the output stage needs the high-voltage rails, so biasing the rest of the driver from the low-voltage supply, or switching drivers off when no finger touches, would cut it substantially. As a cross-check, a complete 64-channel recording-and-stimulation IC dissipates 700 µW in a typical configuration ([Johnson et al.](https://escholarship.org/content/qt3mf489zc/qt3mf489zc_noSplash_afd59fa7f3c5c45d9cc0af7eade9c43e.pdf)), the same order as our S1 rows 4–7 (1.3 mW during a grasp) given our higher supply.

**Row 8 · Data link circuits.** An EPFL ASK demodulator consumes 45 µW at 1.8 V and reaches about 2.7 Mb/s at 13.56 MHz ([Karimi et al., 2024](https://infoscience.epfl.ch/handle/20.500.14299/242865)), far above our 106 kb/s. The LSK modulator is a switch that detunes the coil; we allocate 5 µW for its gate drive, which is an assumption. The total is 0.050 mW, always on.

**Row 9 · Safety monitors.** A power-on reset, a brownout detector and the link watchdog are a few comparators and a counter. We allocate 5 µW for them, which is an assumption. The daily self-check's shared ADC and multiplexer are included in this allocation.

**Row 10 · Low-voltage regulator.** Rows 1–3, 5, 8 and 9 run at 1.0 V from the 1.2 V output of the dual-output rectifier. That is 0.966 mW while grasping and in the worst case, and 0.955 mW at rest. A linear regulator passes the same current at 1.2 V that the load draws at 1.0 V, so it wastes (1.2 / 1.0 − 1) = 0.20 of the load: 0.20 × 0.966 = 0.193 mW and 0.20 × 0.955 = 0.191 mW. The drivers and the stimulation (rows 6 and 7) run from the ±10 V outputs directly.

**Row 11 · Receiver efficiency.** Published 13.56 MHz receivers include a 72 %-efficient passive rectifier and a receiver with 75.4 % power-conversion efficiency ([references in Sci. China Inf. Sci. 2022](https://ouci.dntb.gov.ua/works/4Vg0q1Yl)). We use η = 0.70 for the rectifier; the regulator loss is already in row 10. The lost power is dissipated in the implant too, so dissipation = load / η: 2.465 / 0.70 = 3.52 mW, 3.617 / 0.70 = 5.17 mW, and 2.324 / 0.70 = 3.32 mW.

The mean over a day with 20 % grasping is:

*P*mean = 0.2 × 3.52 mW + 0.8 × 3.32 mW ≈ 3.4 mW

### Channel selection on M1

M1 recording is the largest row: 0.883 mW, 36 % of the load while grasping and 38 % at rest, second only to the driver bias. We keep all 192 electrodes implanted but power only the channels we need, in two tiers. The hardware change is per-channel power gating of the front-end amplifiers, plus a fast-reset switch on each amplifier's high-pass filter so a channel settles within about 5–20 ms of waking. Without that switch, a filter corner near 1 Hz would take hundreds of milliseconds to settle.

**Rest: 16 channels for the LFP gate.** Beta-band power (13–30 Hz) is spread widely across M1, so 16 channels spread over both arrays are enough to detect the beta drop that precedes movement. The other 176 amplifiers are off. When the gate fires, it wakes them. Because beta power starts falling 100–200 ms before movement, the 5–20 ms settling time is mostly hidden.

**Grasping: the 96 most informative channels.** At each calibration session, the external side ranks all 192 channels by how much decoding worsens without them, fits the decoder on the top 96, and reloads it. For the 32-unit network, halving the input layer halves the weights, from 0.88 to 0.45 Mbit, so a reload takes 0.45 Mbit / 106 kb/s ≈ 4.2 s instead of 8.3 s, and decoder compute falls from 0.011 to 0.006 mW; the linear decoder is small either way. Re-ranking at each session lets the selection follow units as they drift or are lost over months, which is why we keep 192 physical electrodes rather than implanting fewer.

The saving depends on how much of the front end's power is shared between channels (bias, ADC, clock, digital back end), which cannot be switched off per channel. MiBMI does not publish that split. We therefore give two bounds: all of the 4.6 µW per channel can be gated, or 25 % of the front end's power is shared and stays on, which is an assumption.

| Dissipated in implant (mW) | All 192 channels (baseline) | Selection, 25 % shared | Selection, nothing shared |
| --- | --- | --- | --- |
| M1 recording at rest (16 ch) | 0.883 | 0.276 | 0.074 |
| M1 recording while grasping (96 ch) | 0.883 | 0.552 | 0.442 |
| Rest | 3.32 | 2.28 | 1.93 |
| Grasping | 3.52 | 2.94 | 2.75 |
| Worst case | 5.17 | 4.59 | 4.40 |
| Daily mean (20 % grasping) | 3.4 | 2.4 | 2.1 |

So channel selection cuts the daily mean by about a third, mostly at rest. With 25 % shared, the 25 % share is 0.221 mW, each gated channel costs 0.883 × 0.75 / 192 = 3.45 µW, and 16 channels give 0.221 + 16 × 3.45 µW = 0.276 mW. The other rows follow the same way: replace row 1 in the load, add the smaller decoder, recompute the regulator loss in row 10 as 0.20 of the smaller low-voltage load, and divide by 0.70. The 1.18 mW of driver bias is then by far the largest load at rest; the drivers could be gated the same way and woken on contact within one 5 ms frame, which would bring the daily mean near 1 mW, but we have not budgeted that.

One result is still to be checked: whether decoding accuracy holds with 96 channels. The offline validation of the decoder should be run at both 192 and 96 channels, and if accuracy drops, the grasping tier can use more channels at about 3.5–4.6 µW each. The main power table above stays at 192 channels as the conservative reference.

The worst case of 5.2 mW is 34 % of our 15 mW ceiling and an order of magnitude below the 47–81 mW skull-unit range. If the ±10 V rails came from an 80 %-efficient charge pump instead of directly from the rectifier, the worst case would rise by about 0.88 mW to 6.1 mW, still 40 %. The remaining risks and their fixes are in Design risks and fixes, below.

## Latency budget

We budget the two loops separately, because they answer different questions. The motor loop is how fast the arm follows intent. The touch loop is how fast the patient feels a contact. The electronics add about 26 ms to the motor loop and about 5–20 ms to the touch loop. The motor loop is dominated by its 20 ms bin, the touch loop by the 5 ms encoder frame and the wait for the next pulse, not by the radio.

| Loop | Step | Latency (ms) | Basis |
| --- | --- | --- | --- |
| Motor | M1 feature bin | 20 | Design choice (one bin) |
| Motor | Gate + NN decoder on chip | < 1 | Estimate: small network, decoder awake |
| Motor | Uplink, 64-bit packet at 100 kb/s | 0.6 | Calculated |
| Motor | External headpiece | \~1 | Assumption |
| Motor | UR arm command cycle | 2 | 500 Hz control ([UR datasheet](https://www.universal-robots.com/media/1827367/05_2023_collective_data-sheet.pdf)) |
| Motor | Hand command over UART | \~2 | A third-party ROS interface runs a 500 Hz loop ([UIUC](https://gh.r-mj.com/uiuckimlab/psyonic_hand_control)) |
| **Motor** | **Electronics total** | **\~26** | Plus mechanical motion; full hand closure takes 0.2 s ([UR marketplace](https://www.universal-robots.com/marketplace/products/01tTt00000BlAFJIA3/)); first movement after rest: see below |
| Touch | Hand pressure sampling | \~2 | Assumption, 500 Hz; at least 200 Hz is needed for 5 ms frames, and at 200 Hz this step is 5 ms (worst case 22.6 ms) |
| Touch | Robot-side feature extraction | \~1 | Assumption |
| Touch | External headpiece | \~1 | Assumption |
| Touch | Downlink, 64-bit packet at 106 kb/s | 0.6 | Calculated |
| Touch | Wait for next encoder frame | 0–5 | 5 ms frame |
| Touch | First pulse of the train at 100 Hz | 0–10 | Calculated |
| **Touch** | **Electronics total** | **\~5–20** | Sum: 4.6–19.6 |

_Latency chart (worst case per step): see the PDF export, [`NeuroTact_Electronics_and_Power.pdf`](NeuroTact_Electronics_and_Power.pdf)._

The perceptual delay of ICMS itself is larger than our electronics. When intensity-matched, vibration on the skin was felt 48 ms faster than ICMS, although in a temporal-order task the two seemed simultaneous ([Christie et al., 2022](https://pubmed.ncbi.nlm.nih.gov/35644516/)). Stronger ICMS is perceived faster, and multi-channel ICMS gave reaction times comparable to natural touch ([David et al.](https://www.vis.caltech.edu/documents/22267/David_2022.pdf)). So we avoid adding delay: a 5 ms encoder frame throughout keeps the electronic touch delay at about 5–20 ms, or about 5–10 ms if the first pulse fires at the moment of contact.

The motor total assumes the decoder is already awake. On the first movement after rest, the LFP gate must first see beta power drop, which takes up to one smoothing window of 100–200 ms. Much of this is hidden, because beta power starts to fall before the movement itself begins, but the first grasp after a pause can still start a little late. We measure missed and late onsets when testing the gate.

## Design risks and fixes

Reviewing the design turned up five risks, and each has a fix that keeps the current architecture. The power table already includes fixes 1 and 2.

**1. Decoder memory.** A 256-unit network needs 7.35 Mbit of weights. With Intel's 0.667 µm² low-leakage memory cell ([Wang et al., Intel, JSSC 2008](https://search.isc.ac/inventory/49/1051357.htm)), the cells alone would take 4.9 mm², twice MiBMI's 2.46 mm² chipset and more than half of its 8 mm² two-chip total. We narrow the three hidden layers to 32 units. That leaves about 110,000 weights (0.88 Mbit, about 0.6 mm² of cells), costing 0.011 mW of computation and 0.005 mW of leakage. Willsey's network used 256 units, so the 32-unit version must be validated offline on recorded M1 data. The computing part starts with a linear (ridge-regression) decoder, 768 weights and under 0.1 µW, and keeps the network only if it decodes clearly better; row 2 budgets the network as the upper bound.

**2. Stimulator process.** ±10 V rails are far more than 65 nm transistors tolerate. The S1 chip is therefore made in 0.18 µm high-voltage CMOS, the process used for a 16-channel stimulator with a ±20 V supply ([16-channel HV stimulator, BioMed Eng OnLine 2017](https://link.springer.com/10.1186/s12938-017-0385-0)). The M1 chip stays in 65 nm, and both dies sit in the same titanium package. The 2.76 µW driver figure came from a 3 V, 0.35 µm design, so the budget scales it to the 20 V span (×6.7).

**3. Stimulation artifacts in M1.** Each S1 pulse appears as an artifact on the M1 channels. All active electrodes fire at the same instant, so each pulse period produces one short artifact. The team decided on 27 Nov to remove it by filtering in the M1 chip, with no link between the two chips: the decoder works on spike-band power at 300–1000 Hz over 20 ms bins, and a sub-millisecond artifact is a small part of each bin. Blanking M1 for about 1 ms around each pulse stays the fallback if filtering is not enough: about 0.5 ms of biphasic pulse plus up to 0.4 ms of front-end recovery, which fast-recovery front ends achieve ([Hall et al., JSSC 2025](<https://bioee.ucsd.edu/papers/A%202.5%E2%80%9320%20kS:s%20In-Pixel%20Direct%20Digitization%20ECoG%20Front%20End%20With%20Submillisecond%20Stimulation%20Artifact%20Recovery%20-%20Hall%20(JSSC,%202025).pdf>)). It would need one wire between the chips inside the package. Whether decoding holds up with stimulation running is still to be tested offline.

**4. Headroom above perceptual threshold.** Human S1 detection thresholds on Utah arrays started at a median of 31.5 µA at day 100 and fell to about 10 µA by day 1500 ([Hughes et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8500669)); for our smaller sites, placed deeper towards area 3b, we estimate 8–20 µA. The 50 µA cap leaves 2–3 just-noticeable steps above that, and intensity is also coded in two other ways: the number of electrodes in a group, from 1 to 4, and pulse frequency, from 50 to 300 Hz, because detection thresholds fall as frequency rises up to about 250 Hz ([Kim et al., PNAS 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4679002)). A site whose threshold exceeds 40 µA is replaced by another depth on the same shank. A higher cap would need PEDOT:PSS (about 3 mC/cm² on flexible shanks, a bench value) or an anodic bias on SIROF, and more than ±10 V at a chronic site.

**5. Coil field and Utah connection.** At 13.56 MHz, the safe exposure limit of 544 µW/mm² allows tens of mW into millimetre-sized implants ([Varkevisser et al., 2025](https://bioelectronics.tudelft.nl/~wout/documents/TCAS-I_2025_Varkevisser.pdf)), so our 5.2 mW worst case is well inside it. The Utah arrays are bonded to thin-film polyimide cables made in the same process as the S1 array. These replace the usual wire bundle and skull pedestal, and are owned by the materials teammate.

## Open values to confirm

| Value | Used here | Why it matters | Who |
| --- | --- | --- | --- |
| Impedance of our 1000 µm² SIROF sites | 50 kΩ (fresh implant); 70–140 kΩ for a chronic site (C7) | Sets compliance voltage and stimulation power | Materials |
| Power of our velocity NN decoder | 0.016 mW with 32-unit hidden layers | The narrower network may lose accuracy; test it offline on recorded M1 data | Computer scientist |
| PSYONIC touch-sensor streaming rate | 500 Hz assumed; ≥ 200 Hz needed | First step of the touch loop | Electronics |
| Driver bias current per channel | 18.4 µW per driver (the 0.35 µm measurement scaled from 3 V to the 20 V span) | 64× multiplier in the budget | Electronics |
| Coil-field tissue heating | Typical case bounded: of \~18 mW sent, \~3.5 mW reaches the implant; even if the other \~14 mW were all absorbed in 10 g of scalp, SAR ≤ 1.4 W/kg, under the 2 W/kg limit. Worst sustained case (\~26 mW sent) would reach 2.1 W/kg by this crude bound; most of the loss heats the headpiece coil rather than the scalp, so a field simulation is needed | Adds to the thermal check | Electronics |

## Sources

- [Shaeri et al., MiBMI, IEEE JSSC 2024](https://x-mol.com/paper/1827401830204252160)
- [Hughes et al., SIROF and Pt arrays in human S1/M1 over 1500 days](https://pmc.ncbi.nlm.nih.gov/articles/PMC8500669)
- [Pittsburgh ICMS adaptation study (100 µA, 300 Hz limits)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10308851)
- [Cogan et al., SIROF on polyimide, J Biomed Mater Res B 2009](https://www.pubmed.gov/18837458/)
- [Chalmers, long-term stimulation through flexible polyimide shanks](https://research.chalmers.se/publication/540345/file/540345_Fulltext.pdf)
- [Silay et al., thermal analysis of a two-body cortical implant, 2011](https://dx.doi.org/10.1007/s12668-011-0009-2)
- [Kim et al., thermal impact of an active Utah array](https://collections.lib.utah.edu/dl_files/9d/e4/9de41d767090905977076379a64caa1a98416ac1.pdf)
- [Serrano-Amenos et al., skull-unit power budget, IEEE TNSRE 2023](https://doaj.org/article/aa30c8354ca8418a8cf79bf38a0b4b80)
- [Gill et al., high-density hermetic feedthroughs, MRS 2013](https://www.cambridge.org/core/product/895CB985606F9C737CEA31AAE76B2F8E)
- [Al₂O₃ high-density feedthroughs, PubMed 22255880](https://www.pubmed.gov/22255880/)
- [Batteryless implant with 13.56 MHz power and data, 2025](https://www.mdpi.com/2224-2708/14/5/92)
- [Passive phase-shift keying at 1.35 Mb/s, UCL](https://discovery-pp.ucl.ac.uk/id/eprint/1529004/1/07569109.pdf)
- [13.56 MHz power and data telemetry, Sci. China Inf. Sci. 2022](https://ouci.dntb.gov.ua/works/4Vg0q1Yl)
- [Universal Robots e-Series datasheet](https://www.universal-robots.com/media/1827367/05_2023_collective_data-sheet.pdf)
- [Ability Hand for UR arms](https://www.universal-robots.com/marketplace/products/01tTt00000BlAFJIA3/)
- [UIUC PSYONIC hand ROS interface](https://gh.r-mj.com/uiuckimlab/psyonic_hand_control)
- [Christie et al., perceived timing of ICMS, Brain Stimulation 2022](https://pubmed.ncbi.nlm.nih.gov/35644516/)
- [David et al., multi-channel ICMS reaction times](https://www.vis.caltech.edu/documents/22267/David_2022.pdf)

* [Willsey et al., shallow NN finger decoder, Nat. Commun. 2022](https://chestekresearch.engin.umich.edu/wp-content/uploads/sites/189/2022/11/Willseyetal_Nature_2022.pdf)
* [Horowitz, ISSCC 2014 energy table (via MIT 6.5930)](https://csg.csail.mit.edu/6.5930/lectures/L11-Advanced_Tech.pdf)
* [Pedram et al., Dark Memory and Accelerator-Rich System](https://ar5iv.labs.arxiv.org/html/1602.04183)
* [Wang et al., Intel 65 nm low-leakage SRAM, JSSC 2008](https://search.isc.ac/inventory/49/1051357.htm)
* [Shulyzki et al., compact current-mode stimulator, ISCAS 2010](https://www.eecg.utoronto.ca/~roman/professional/pubs/pdfs/iscas11_stim.pdf)
* [Johnson et al., 64-channel neuromodulation IC](https://escholarship.org/content/qt3mf489zc/qt3mf489zc_noSplash_afd59fa7f3c5c45d9cc0af7eade9c43e.pdf)
* [Karimi et al., EPFL ASK demodulator, TCAS-II 2024](https://infoscience.epfl.ch/handle/20.500.14299/242865)
* [16-channel stimulator in 0.18 µm HV CMOS, BioMed Eng OnLine 2017](https://link.springer.com/10.1186/s12938-017-0385-0)
* [Hall et al., sub-ms stimulation artifact recovery, JSSC 2025](<https://bioee.ucsd.edu/papers/A%202.5%E2%80%9320%20kS:s%20In-Pixel%20Direct%20Digitization%20ECoG%20Front%20End%20With%20Submillisecond%20Stimulation%20Artifact%20Recovery%20-%20Hall%20(JSSC,%202025).pdf>)
* [Weiss, closed-loop BCI with ICMS and artifact rejection, 2018](https://core.ac.uk/download/158572558.pdf)
* [Kim et al., sensitivity to ICMS of primate S1, PNAS 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4679002)
* [Varkevisser et al., multichannel stimulator power, TCAS-I 2025](https://bioelectronics.tudelft.nl/~wout/documents/TCAS-I_2025_Varkevisser.pdf)

- [PSYONIC Ability Hand Python API](https://pypi.org/project/ability-hand/)
- [UR5e datasheet, force/torque sensing](https://cdn.elmark.com.pl/34833)
