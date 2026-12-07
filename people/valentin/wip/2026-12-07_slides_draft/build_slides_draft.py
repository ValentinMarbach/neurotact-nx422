"""Wireframe of the NeuroTact final presentation (8 core slides) — structure proposal for the group.

Each slide says WHAT goes WHERE: proposed message (title), key facts, visuals to draw (dashed boxes),
the choice -> why -> difficulty line, open conflicts, speaker and time. Not a finished deck.
Run: python build_slides_draft.py  -> NeuroTact_slides_draft.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE

INK = RGBColor(0x1F, 0x2A, 0x44)      # dark indigo (titles, dark slides)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)     # facts / pipeline
CORAL = RGBColor(0xE7, 0x6F, 0x51)    # open conflicts, highlighted block
TINT = RGBColor(0xEE, 0xF2, 0xF7)     # text cards
GREY = RGBColor(0x6B, 0x75, 0x86)     # captions
DASH = RGBColor(0x8D, 0x99, 0xAE)     # visual placeholders
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CORAL_TINT = RGBColor(0xFD, 0xEB, 0xE6)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
TITLE_ONLY = prs.slide_layouts[5]

PIPE = ["M1 arrays", "M1 chip", "Wireless link", "Robot side", "Hand sensors", "S1 chip", "S1 probe"]


def text(slide, x, y, w, h, runs, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, italic=False):
    """runs: str or list of str (one paragraph each)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, r in enumerate([runs] if isinstance(runs, str) else runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = r
        f = run.font
        f.size, f.bold, f.italic, f.color.rgb, f.name = Pt(size), bold, italic, color, "Calibri"
    return tb


def box(slide, x, y, w, h, fill=None, line=None, dashed=False, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.06
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.5)
        if dashed:
            s.line.dash_style = MSO_LINE.DASH
    s.shadow.inherit = False
    return s


def card(slide, x, y, w, h, head, bullets, size=14, fill=TINT, head_color=TEAL):
    box(slide, x, y, w, h, fill=fill)
    text(slide, x + 0.15, y + 0.1, w - 0.3, 0.35, head, size=13, bold=True, color=head_color)
    tb = text(slide, x + 0.15, y + 0.45, w - 0.3, h - 0.55, bullets, size=size)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(4)
        p.runs[0].text = "• " + p.runs[0].text


def visual(slide, x, y, w, h, label, desc):
    box(slide, x, y, w, h, line=DASH, dashed=True)
    text(slide, x + 0.2, y + 0.15, w - 0.4, 0.3, "VISUAL — " + label, size=12, bold=True, color=GREY)
    text(slide, x + 0.2, y + 0.5, w - 0.4, h - 0.6, desc, size=12, italic=True, color=GREY)


def warn(slide, x, y, w, h, msg):
    box(slide, x, y, w, h, fill=CORAL_TINT, line=CORAL)
    text(slide, x + 0.15, y + 0.06, w - 0.3, h - 0.12, msg, size=12, color=INK, anchor=MSO_ANCHOR.MIDDLE)


def frame(section, title, speaker, minutes, source, notes):
    s = prs.slides.add_slide(TITLE_ONLY)
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.75), Inches(12.1), Inches(0.8)
    t.text = title
    tp = t.text_frame.paragraphs[0]
    tp.alignment = PP_ALIGN.LEFT
    tp.runs[0].font.size, tp.runs[0].font.bold = Pt(30), True
    tp.runs[0].font.color.rgb, tp.runs[0].font.name = INK, "Cambria"
    # section tag + speaker/time
    tag = box(s, 0.6, 0.3, 3.6, 0.38, fill=INK)
    text(s, 0.7, 0.31, 3.4, 0.36, section, size=11, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 7.7, 0.31, 5.0, 0.36, f"Speaker: {speaker}  ·  ~{minutes}", size=12, color=GREY,
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.6, 7.0, 12.1, 0.3, "Where the content is: " + source, size=10, color=GREY, italic=True)
    s.notes_slide.notes_text_frame.text = notes
    return s


def mini_pipe(s, active, y=1.62):
    """Small pipeline strip under the title; active blocks in coral (part 3 motif)."""
    w, gap, x = 1.62, 0.12, 0.6
    for i, name in enumerate(PIPE):
        on = name in active
        b = box(s, x, y, w, 0.36, fill=CORAL if on else TINT, shape=MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
        text(s, x + 0.12, y, w - 0.3, 0.36, name, size=10, bold=on, color=WHITE if on else GREY,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        x += w + gap


# ---------- cover (not one of the 8) ----------
s = prs.slides.add_slide(prs.slide_layouts[6])
box(s, 0, 0, 13.333, 7.5, fill=INK, shape=MSO_SHAPE.RECTANGLE)
text(s, 0.8, 2.2, 11.5, 1.0, "NeuroTact — slide draft", size=44, bold=True, color=WHITE)
text(s, 0.8, 3.3, 11.5, 0.95, "Structure proposal for the group: what goes on each slide, not the final design",
     size=20, color=WHITE)
text(s, 0.8, 4.4, 11.5, 1.4, ["8 core slides · 1) how it works → 2) state of the art vs NeuroTact → "
                              "3) components along the information pipeline → conclusion",
                              "Dashed boxes = visuals to draw · coral boxes = open decisions · notes = what to say"],
     size=16, color=RGBColor(0xCA, 0xDC, 0xFC))
text(s, 0.8, 6.6, 11.5, 0.4, "Draft by Valentin, 7 Dec 2026 — cover not counted in the 8 slides", size=12,
     color=RGBColor(0xCA, 0xDC, 0xFC), italic=True)

# ---------- 1 ----------
s = frame("1 · HOW IT WORKS", "Touch is the missing half of a motor BCI", "Valentin", "1 min",
          "D-015 · 01_application/lse1 · project/animationPourPresentation (video V3)",
          "Who: people with cervical SCI (C4–C6) who already move a robotic arm with an intracortical motor BCI. "
          "Problem: no touch, so grasping relies on vision only. ICMS of S1 brings touch back (Flesher 2021: "
          "task time roughly halved). Then start the video and narrate the loop over it (~30 s).")
card(s, 0.6, 1.8, 5.2, 4.9, "Patient and need (say, don't read)", [
    "Cervical SCI (C4–C6) who already drive a robotic arm with a motor BCI in M1",
    "No touch → grasping by vision only: slow, objects dropped",
    "ICMS of S1 evokes touch on the hand; adding it roughly halved task time (Flesher 2021)",
    "Amputees are a sub-case only: none has a motor BCI (TA question)"])
visual(s, 6.1, 1.8, 6.6, 4.9, "VIDEO (~30 s, voice-over)",
       "Cut from neurotact_loop_V3.mp4: intention in M1 → robot grasps → pressure sensors → "
       "S1 stimulation → the patient feels it.\n\nOne clip, no other animation (Ed guidelines).\n"
       "Update the shank layout in the video once C1 is decided (PITCH = 0.8 today).")

# ---------- 2 ----------
s = frame("1 · HOW IT WORKS", "One closed loop: intention out, touch back in", "Valentin", "1 min",
          "DECISIONS D-011, D-016, D-024 · 03_electronics/electronics_and_power.md (Heliya branch)",
          "Walk once along the loop, no detail yet: M1 arrays record the intention, the M1 chip decodes it, the "
          "wireless link sends 4 numbers out, the robot moves, the hand sensors measure pressure, a touch packet "
          "comes back, the S1 chip turns it into pulses on the S1 probe. Everything is implanted in one titanium "
          "package, powered wirelessly. Point at the anatomy: M1 and S1 face each other across the central sulcus.")
x, y, bw, gap = 0.6, 1.85, 1.6, 0.15
labels = [("M1 arrays", "2 × 96 ch"), ("M1 chip", "decoder, 20 ms"), ("Wireless link", "13.56 MHz"),
          ("Robot side", "arm + hand"), ("Hand sensors", "thumb, index"), ("S1 chip", "64 drivers"),
          ("S1 probe", "256 sites")]
for i, (n, sub) in enumerate(labels):
    box(s, x, y, bw, 1.0, fill=TEAL if i not in (3, 4) else GREY)
    text(s, x, y + 0.1, bw, 0.4, n, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    text(s, x, y + 0.5, bw, 0.4, sub, size=11, color=WHITE, align=PP_ALIGN.CENTER)
    if i < len(labels) - 1:
        a = box(s, x + bw + 0.01, y + 0.4, gap - 0.02, 0.2, fill=INK, shape=MSO_SHAPE.RIGHT_ARROW)
    x += bw + gap
text(s, 0.6, 2.95, 12.1, 0.35, "Teal = implanted (one Ti package)   ·   grey = outside the body   ·   "
     "add on each arrow: data rate (kb/s); under each block: power (mW)", size=11, color=GREY, italic=True)
visual(s, 0.6, 3.45, 6.0, 3.35, "ANATOMY INSET",
       "Head → central sulcus at the hand knob. M1 (precentral) with the 2 Utah arrays; S1 (postcentral) "
       "with area 3b on the posterior bank and area 1 on the crown, where our probe sits. Same colours as "
       "the block diagram.")
card(s, 6.9, 3.45, 5.8, 3.35, "Key words for this slide", [
    "Fully implanted, wireless power and data",
    "One titanium package, receiving coil beside it",
    "Whole implant under the 15 mW heating ceiling",
    "This diagram comes back in part 3, one block highlighted per slide"])

# ---------- 3 ----------
s = frame("2 · STATE OF THE ART VS NEUROTACT", "What exists today, and what NeuroTact adds",
          "Valentin or Alae", "1 min",
          "05_literature: Flesher 2016/2021, Hughes 2021 · LSE1 full explanations §4",
          "Be fair to Utah: it is the only human ICMS device and has worked for over 1500 days. Our claims are "
          "depth (area 3b), soft shanks, no cable through the skin and tuning outside the lab, not a longer "
          "lifetime. Fill the last row from Hughes 2021 before using it.")
rows = [("", "Best today: Utah arrays (Pittsburgh)", "NeuroTact"),
        ("Target area", "Area 1 only (crown of the gyrus)", "Area 1 + superficial 3b, the main touch area"),
        ("Electrodes", "Rigid silicon, 1.5 mm shanks", "Soft polyimide, 10 × 50 µm, up to 4 mm"),
        ("S1 channels", "2 arrays, 64 wired electrodes", "256 sites, 64 drivers, best of 4 per shank"),
        ("Connection", "Pedestal and cable through the skin", "Fully implanted, wireless (13.56 MHz)"),
        ("Track record", "> 1500 days in humans (Hughes 2021)", "Not tested in humans yet (limit)"),
        ("Tuning", "[fill: how thresholds are re-measured]", "Daily self-check + weekly threshold test")]
tbl = s.shapes.add_table(len(rows), 3, Inches(0.6), Inches(1.85), Inches(12.1), Inches(4.0)).table
for c, wdt in enumerate((2.3, 4.9, 4.9)):
    tbl.columns[c].width = Inches(wdt)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = INK if r == 0 else (TINT if c < 2 else RGBColor(0xDD, 0xF1, 0xEE))
        f = cell.text_frame.paragraphs[0].runs[0].font if val else None
        if f:
            f.size, f.name = Pt(14), "Calibri"
            f.bold = r == 0 or c == 0
            f.color.rgb = WHITE if r == 0 else INK
warn(s, 0.6, 6.15, 12.1, 0.6, "Visual idea: small photo of a Utah array next to our comb at the same scale. "
     "Keep 5–6 rows maximum; every cell needs a source.")

# ---------- 4 ----------
s = frame("3 · COMPONENTS ALONG THE PIPELINE", "M1: from neurons to 4 numbers every 20 ms", "Alae", "1 min",
          "people/alae/NeuroTact_Computing_and_Signal_Processing.pdf · D-009, D-017, D-023",
          "Two Utah arrays record 192 channels. A beta-power gate wakes the decoder only when the patient "
          "wants to move. A linear (ridge) decoder outputs hand velocity in 3D and hand opening every 20 ms. "
          "Only these 4 numbers cross the skin. Difficulty: MiBMI classifies letters; we needed continuous control.")
mini_pipe(s, {"M1 arrays", "M1 chip"})
card(s, 0.6, 2.25, 6.0, 4.55, "Key facts", [
    "2 × 96-channel Pt Utah arrays → 192 channels, MiBMI front end",
    "LFP beta gate: decode only when the patient intends to move",
    "Ridge regression: 3D hand velocity + hand opening, < 0.1 µW",
    "Only 4 numbers cross the skin (64-bit packet)",
    "Choice → why → difficulty: MiBMI outputs letters → we need continuous control → "
    "4 continuous outputs on the same hardware"])
visual(s, 6.9, 2.25, 5.8, 4.55, "SIMPLE FLOW",
       "record → spike-band power → gate → decoder → packet, with the update rate under each step. "
       "Optional: one line of the decoder equation y = W·z + b.")

# ---------- 5 ----------
s = frame("3 · COMPONENTS ALONG THE PIPELINE", "Across the skin and back: link and robot side",
          "Alae or Heliya", "1 min",
          "D-010, D-016, D-020, D-022 · electronics_and_power.md · Alae's PDF",
          "One 13.56 MHz inductive link carries power and data. The robot-side computer drives the UR arm and "
          "the hand, analyses touch, and sends one small packet every 5 ms. Difficulty raised by the TA: why run "
          "the encoder on the implant? We moved touch analysis to the robot side: retunable without surgery, "
          "less data across the skin.")
mini_pipe(s, {"Wireless link", "Robot side", "Hand sensors"})
card(s, 0.6, 2.25, 6.0, 3.65, "Key facts", [
    "13.56 MHz inductive link: power + data, receiving coil outside the Ti case",
    "Robot-side computer: UR arm (ur_rtde) + PSYONIC Ability Hand",
    "Touch packet: 6 zone pressures + slip, every 5 ms",
    "Latency: touch ~5–20 ms, motor ~26 ms",
    "Choice → why: touch analysis robot-side (TA question) → retunable, less data"])
visual(s, 6.9, 2.25, 5.8, 3.65, "TIMELINE OF ONE 5 MS FRAME",
       "Downlink packet, uplink packet, pulse timing; or a latency bar from sensor to sensation.")
warn(s, 0.6, 6.1, 12.1, 0.7, "To align before the slides: data rates differ between documents "
     "(3.2 kb/s out / 12.8 kb/s in vs ~13 kb/s for the touch packet) — one number per arrow.")

# ---------- 6 ----------
s = frame("3 · COMPONENTS ALONG THE PIPELINE", "S1 chip: safe stimulation within 15 mW", "Heliya", "1 min",
          "D-011, D-018, D-019, D-021 · electronics_and_power.md · 04_integration power table",
          "64 current drivers reach 256 sites through a switch matrix. Safety is enforced in hardware, "
          "independently of the software (TA request). The whole implant uses about 2–4 mW of the 15 mW "
          "ceiling. The titanium case blocks the field, so the receiving coil sits beside it.")
mini_pipe(s, {"S1 chip"})
card(s, 0.6, 2.25, 6.0, 3.65, "Key facts", [
    "64 drivers, 256→64 switch, biphasic cathodic-first, 200 µs/phase",
    "Hardware safety: charge cap, ramp to zero after 15 ms without packet, CRC, brown-out",
    "Power: 2.2 mW grasping · 3.9 mW worst · 2.1 mW rest (ceiling 15 mW)",
    "Ti package; coil outside (Ti skin depth ~90 µm at 13.56 MHz)"])
visual(s, 6.9, 2.25, 5.8, 3.65, "POWER BUDGET CHART",
       "Bar per block (recording, decoder, drivers, link, losses) against the 15 mW line — "
       "the per-block breakdown the TA asked for.")
warn(s, 0.6, 6.1, 12.1, 0.7, "Open (C7, C10): current cap and compliance — 40 µA at ±4 V (E&P) vs 0–60 µA at "
     "~±8 V or 0–100 µA at ±12 V (LSE1). One answer before this slide is made.")

# ---------- 7 ----------
s = frame("3 · COMPONENTS ALONG THE PIPELINE", "S1 probe: soft shanks that reach area 3b", "Defne", "1 min",
          "02_interface/interface.pdf + figures · D-002–D-004, D-012, D-013 · wip/2026-11-27_C1_opening",
          "End of the pipeline and our main novelty. Thin polyimide shanks with 4 SIROF sites each reach area 3b, "
          "which Utah arrays miss. Combs are inserted one by one with a PEG stiffener, before the M1 arrays. "
          "Difficulties: buckling of long shanks, and a 3b depth that varies between patients (planned on MRI).")
mini_pipe(s, {"S1 probe"})
visual(s, 0.6, 2.25, 6.0, 3.65, "LAYER DIAGRAM + TOP VIEW (TA request)",
       "Cross-section with thicknesses: PI 5 µm / Ti-Pt-Ti 20/200/20 nm / PI 5 µm / SIROF 300 nm. "
       "Top view of one comb: shank 10 × 50 µm, sites at 0.2–1.7 mm from the tip.")
card(s, 6.9, 2.25, 5.8, 3.65, "Key facts", [
    "64 shanks × 4 SIROF sites (1000 µm²) = 256 sites",
    "Shanks 10 × 50 µm, up to 4 mm; separate combs",
    "PEG stiffener, S1 combs inserted before the M1 arrays",
    "Difficulties: buckling → stiffener; 3b depth → planned on the patient's MRI"])
warn(s, 0.6, 6.1, 12.1, 0.7, "Open (C1, C5): footprint 8 × 8 at 800 µm (5.6 mm square) vs 4 × 16 at 400 µm "
     "(6.0 × 1.2 mm strip, LSE1 proposal) · stiffener length for 4 mm shanks.")

# ---------- 8 ----------
s = frame("CONCLUSION", "What NeuroTact brings, and what remains to prove", "Defne (or all)", "1 min",
          "LSE1 v2 §8 (limits) · each section's risks",
          "Three gains, three honest limits, three next steps. Ends on what we would test first. "
          "Keep it short: the 5 minutes of questions follow.")
cols = [("Brings", TEAL, ["Touch from area 3b, not only area 1", "No cable through the skin",
                          "Per-site tuning outside the lab"]),
        ("Limits", CORAL, ["Human thresholds extrapolated (estimate 8–20 µA)",
                           "Weekly test misses day-to-day drift (> 10 µA)",
                           "Insertion of 4 mm shanks not yet shown"]),
        ("Next steps", INK, ["Bench test: insertion and stimulator", "Evoked responses for automatic recalibration",
                             "First-in-human feasibility study"])]
for i, (h, colr, bl) in enumerate(cols):
    card(s, 0.6 + i * 4.1, 1.85, 3.9, 4.0, h, bl, size=15, head_color=colr)
visual(s, 0.6, 6.0, 12.1, 0.85, "ICON PER COLUMN", "Optional: one icon per column; final take-home sentence.")

# ---------- extra (not presented) ----------
s = prs.slides.add_slide(prs.slide_layouts[6])
box(s, 0, 0, 13.333, 7.5, fill=INK, shape=MSO_SHAPE.RECTANGLE)
text(s, 0.8, 0.6, 11.5, 0.8, "For the group meeting (not presented)", size=34, bold=True, color=WHITE)
tb = text(s, 0.8, 1.6, 11.7, 5.4, [
    "Time: 8 min or 13 min? (the Ed screenshot says 13 min; ≤ 8 core slides either way)",
    "Speakers: everyone must present — proposal: Valentin 1–3 · Alae 4–5 · Heliya 6 · Defne 7–8",
    "Decide before making slides: C1 footprint · C7 current cap and compliance · recalibration (daily / once / weekly)",
    "Repo: merge Heliya's branch (D-016–D-024); renumber Valentin's C8 (opening) to avoid a clash with Heliya's C8",
    "Figures to draw (TA asked for our own): block diagram with kb/s and mW · layer diagram · anatomy inset · power chart",
    "Video: cut to ~30 s and update the shank layout after C1",
    "Shared slide tool and one visual style for all 8 slides"], size=18, color=WHITE)
for p in tb.text_frame.paragraphs:
    p.space_after = Pt(10)
    p.runs[0].text = "• " + p.runs[0].text

out = __file__.replace("build_slides_draft.py", "NeuroTact_slides_draft.pptx")
prs.save(out)
print(out)
