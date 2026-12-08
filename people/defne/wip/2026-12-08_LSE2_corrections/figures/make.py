import html, subprocess, os, sys

BG = "#161c2b"; PANEL = "#1a2133"; PSTROKE = "#2b3550"; FILL = "#1c2640"
BLUE = "#6ea8f0"; ORANGE = "#f59a4a"; GREY = "#8e9ab3"; RED = "#ef6b64"
WHITE = "#f2f5fb"; SUB = "#a9b4c9"
FONT = "Carlito, Calibri, 'DejaVu Sans', Arial, sans-serif"
OUT = "/home/claude/deck/diagrams"


def wrap(text, width, size):
    cw = size * 0.50
    maxc = max(8, int(width / cw))
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            if len(line) + len(w) + (1 if line else 0) <= maxc:
                line = (line + " " + w) if line else w
            else:
                out.append(line); line = w
        out.append(line)
    return out


class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def legend(self, items):
        x = 30
        for col, label, dash in items:
            if dash:
                self.add(f'<circle cx="{x+9}" cy="34" r="8" fill="none" stroke="{col}" stroke-width="2.5" stroke-dasharray="3 3"/>')
            else:
                self.add(f'<circle cx="{x+9}" cy="34" r="8" fill="{col}"/>')
            self.add(f'<text x="{x+26}" y="40" font-size="18" fill="{WHITE}">{html.escape(label)}</text>')
            x += 26 + len(label) * 9.6 + 34

    def box(self, x, y, w, h, title, sub="", col=BLUE, dash=False, fill=FILL, tcol=WHITE, tsize=20, ssize=16, tag=None):
        d = ' stroke-dasharray="7 6"' if dash else ""
        f = fill if fill else "none"
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{col}" stroke-width="2.4"{d}/>')
        ty = y + 14 + tsize
        for ln in wrap(title, w - 28, tsize * 1.06):
            self.add(f'<text x="{x+14}" y="{ty}" font-size="{tsize}" font-weight="700" fill="{tcol}">{html.escape(ln)}</text>')
            ty += tsize + 4
        ty += 3
        for ln in wrap(sub, w - 28, ssize):
            self.add(f'<text x="{x+14}" y="{ty}" font-size="{ssize}" fill="{SUB}">{html.escape(ln)}</text>')
            ty += ssize + 4
        if tag:
            tw = 12 + len(tag) * 11
            self.add(f'<rect x="{x+w-tw-12}" y="{y-12}" width="{tw}" height="24" rx="6" fill="{ORANGE}"/>')
            self.add(f'<text x="{x+w-tw-12+tw/2}" y="{y+5}" font-size="15" font-weight="700" fill="#1a1a1a" text-anchor="middle">{html.escape(tag)}</text>')

    def arrow(self, pts, col=BLUE, dash=False):
        d = "M" + " L".join(f"{a},{b}" for a, b in pts)
        da = ' stroke-dasharray="6 6"' if dash else ""
        m = {BLUE: "mb", ORANGE: "mo", GREY: "mg", RED: "mr", WHITE: "mw"}[col]
        self.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.6"{da} marker-end="url(#{m})"/>')

    def text(self, x, y, s, size=17, col=SUB, weight="400", anchor="start"):
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{html.escape(s)}</text>')

    def caption(self, y, lines):
        for i, ln in enumerate(lines):
            self.text(36, y + i * 26, ln, 18, SUB)

    def save(self, name):
        defs = "".join(
            f'<marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for i, c in [("mb", BLUE), ("mo", ORANGE), ("mg", GREY), ("mr", RED), ("mw", WHITE)])
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">'
               f'<defs>{defs}</defs><rect width="{self.w}" height="{self.h}" fill="{BG}"/>'
               f'<rect x="12" y="62" width="{self.w-24}" height="{self.h-76}" rx="16" fill="{PANEL}" stroke="{PSTROKE}" stroke-width="2"/>'
               + "".join(self.parts) + "</svg>")
        p = f"{OUT}/{name}.svg"
        open(p, "w").write(svg)
        png = f"{OUT}/{name}.png"
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={self.w},{self.h}", "--force-device-scale-factor=2",
                        f"--screenshot={png}", "file://" + p], capture_output=True, timeout=90)
        return png


XS = [50, 440, 830, 1220]; BW = 330


# ---------------- 1. fabrication ----------------
def fabrication():
    s = Svg(1600, 740)
    s.legend([(BLUE, "process step", False), (ORANGE, "photomask", False), (RED, "assumed or untested", True)])
    steps = [
        ("1 · Carrier wafer", "4-inch silicon with 100 nm aluminium as a sacrificial release layer", None),
        ("2 · Polyimide, layer 1", "PI-2611, 5 µm: spin-coat, cure at 350 °C in nitrogen", None),
        ("3 · Conductor", "Ti / Pt / Ti, 20 / 200 / 20 nm: e-beam evaporation, lift-off", "M1"),
        ("4 · Polyimide, layer 2", "O₂ plasma activation, then 5 µm PI-2611, cure", None),
        ("5 · Openings", "Aluminium hard mask, O₂/CF₄ reactive ion etch opens pads and sites", "M2"),
        ("6 · Iridium oxide", "O₂ plasma, reactive sputtering of SIROF (about 300 nm), lift-off", "M3"),
        ("7 · Outline, release", "Al hard mask, deep O₂ etch cuts shanks and combs; Al then dissolved anodically in NaCl", "M4"),
    ]
    y1, y2, h = 100, 380, 130
    pos = {}
    for i, (t, sub, tag) in enumerate(steps):
        if i < 4:
            x, y = XS[i], y1
        else:
            x, y = XS[7 - i], y2
        pos[i] = (x, y)
        s.box(x, y, BW, h, t, sub, BLUE, tag=tag)
    for i in range(3):
        x, y = pos[i]
        s.arrow([(x + BW + 4, y + h / 2), (XS[i + 1] - 4, y + h / 2)], BLUE)
    s.arrow([(XS[3] + BW / 2, y1 + h + 4), (XS[3] + BW / 2, y2 - 4)], BLUE)
    for i in range(4, 6):
        x, y = pos[i]
        s.arrow([(x - 4, y + h / 2), (pos[i + 1][0] + BW + 4, y + h / 2)], BLUE)
    s.box(XS[2], 250, BW, 80, "Risk: platinum cracking", "Srik saw cracks at 100 nm Pt; our 200 nm stack is thicker but untested", RED, dash=True, fill=None, tcol=RED, tsize=17, ssize=14.5)
    s.box(XS[2], 535, BW, 80, "Risk: SIROF adhesion", "Delamination from polyimide is plausible, not shown", RED, dash=True, fill=None, tcol=RED, tsize=17, ssize=14.5)
    s.box(XS[0], 535, BW, 80, "Risk: anodic release", "Shown for Al in NaCl (Metz 2005), not for this stack; check the Pt and SIROF", RED, dash=True, fill=None, tcol=RED, tsize=17, ssize=14.5)
    s.caption(665, ["Seven steps, four masks, on one wafer. Route follows the Srik template; changes: PI-2611, a two-layer stack, O₂ plasma activation steps.",
                    "After release: comb and ribbon are one piece of polyimide, so there is no bond at the shank end."])
    return s.save("1_fabrication")


# ---------------- 2. materials ----------------
def materials():
    s = Svg(1600, 925)
    s.legend([(BLUE, "polymer", False), (ORANGE, "conductor / active", False), (GREY, "removed or temporary", True)])
    rows = [
        ("SIROF", "sputtered iridium oxide, about 300 nm", ORANGE, False,
         "Injects the charge at the site. Design limit 1.0 mC/cm² (50 µA × 200 µs on 1000 µm²), unbiased. Fallback: PEDOT:PSS."),
        ("Polyimide PI-2611", "top layer, 5 µm", BLUE, False,
         "Insulates and seals the metal. Modulus 8.5 GPa (datasheet, to confirm) sets the buckling limit."),
        ("Ti / Pt / Ti", "20 / 200 / 20 nm", ORANGE, False,
         "Platinum carries the current, titanium on both faces holds it to the polyimide. Pt cracked at 100 nm in Srik; ours is 200 nm."),
        ("Polyimide PI-2611", "bottom layer, 5 µm", BLUE, False,
         "Two layers give the 10 µm shank. Halving it would cut the buckling load by 8×."),
        ("Aluminium", "100 nm", GREY, True,
         "Sacrificial layer, dissolved anodically in NaCl to free the combs. Also the hard masks for steps 5 and 7."),
        ("Silicon wafer", "4 inch", GREY, True,
         "Carrier only. Never implanted."),
    ]
    y0, h, gap = 100, 78, 14
    s.text(800, 92, "stack, not to scale", 15, GREY, anchor="middle")
    for i, (name, sub, col, dash, why) in enumerate(rows):
        y = y0 + i * (h + gap)
        s.box(620, y, 360, h, "", "", col, dash=dash, fill=FILL)
        s.text(800, y + 34, name, 21, WHITE, "700", "middle")
        s.text(800, y + 60, sub, 16, SUB, anchor="middle")
        lines = wrap(why, 520, 16.5)
        ty = y + h / 2 - (len(lines) - 1) * 11 + 5
        for ln in lines:
            s.text(1030, ty, ln, 16.5, SUB)
            ty += 22
        s.add(f'<line x1="982" y1="{y+h/2}" x2="1020" y2="{y+h/2}" stroke="{col}" stroke-width="2"/>')
    # left: sides
    s.text(40, 135, "Shank layers (top to bottom)", 20, WHITE, "700")
    s.text(40, 165, "Each layer has one job.", 17, SUB)
    s.text(40, 195, "Only the polyimide, the metal and", 17, SUB)
    s.text(40, 217, "the SIROF stay in the brain.", 17, SUB)
    # bottom: outside the stack
    yb = 700
    s.text(40, yb - 18, "Outside the stack", 20, WHITE, "700")
    s.box(40, yb, 500, 130, "PEG", "Temporary glue between stiffener and comb. Dissolves in tissue after insertion. Cannot take steam, so sterilise with ethylene oxide.", GREY, dash=True)
    s.box(550, yb, 500, 130, "ACF bond", "Anisotropic conductive film joins the ribbon pads to the feedthrough pads after the package is sealed. Backup: gold ball bonds (needs a gold pad finish).", ORANGE)
    s.box(1060, yb, 500, 130, "Silicone or parylene", "Permanent moisture seal over the ACF joint. The only moisture barrier at the joint, since PEG dissolves.", BLUE)
    s.caption(885, ["Values marked in the text as datasheet or assumed still need confirmation: modulus 8.5 GPa, 200 nm Pt, SIROF adhesion, ACF on Pt pads."])
    return s.save("2_materials")


# ---------------- 3. surgery ----------------
def surgery():
    s = Svg(1600, 940)
    s.legend([(BLUE, "surgical step", False), (GREY, "repeated or later", True), (RED, "risk and response", True)])
    steps = [
        ("1 · Plan", "Pre-operative imaging locates the hand area (assumed). Slot planned along the posterior bank of the central sulcus."),
        ("2 · Craniotomy", "Opening of about 15 × 15 mm (layout estimate, still open). It has to take the two M1 Utah arrays and the S1 probe."),
        ("3 · Durotomy", "Dura (0.4–1.2 MPa) is opened: it is too tough for a 50 µm shank to cross."),
        ("4 · Inspect", "Under the microscope, pick avascular gaps. A shank that would hit a vessel stays disabled."),
        ("5 · Insert a comb", "Stiffener carries the comb, 400 µm bare tip, 18–36 steps of 100–200 µm, angled toward area 3b."),
        ("6 · Check sites", "Read each site's access resistance (voltage step at pulse onset ÷ current) and compare with the others. Opens and shorts show now."),
        ("7 · Release", "PEG dissolves in tissue fluid, the stiffener is withdrawn, flexible shanks stay."),
        ("8 · Repeat", "Eight combs in turn, then the M1 Utah arrays (pneumatic insertion, assumed)."),
        ("9 · Route and fix", "Slack loop on each ribbon absorbs brain motion; ribbons fixed at a notch in the skull edge."),
        ("10 · Seat the package", "Titanium package in the skull recess, coil flat on the skull beside it."),
        ("11 · Close", "Dura, skull and scalp are closed over the backbones and the ribbon notch."),
    ]
    h = 140
    ys = [100, 290, 560]
    pos = {}
    for i, (t, sub) in enumerate(steps):
        r = 0 if i < 4 else (1 if i < 8 else 2)
        c = i if r == 0 else ((7 - i) if r == 1 else (i - 8))
        pos[i] = (XS[c], ys[r])
        dash = i in (7,)
        s.box(XS[c], ys[r], BW, h, t, sub, GREY if dash else BLUE, dash=dash)
    for i in range(10):
        x, y = pos[i]; nx, ny = pos[i + 1]
        if y == ny:
            if nx > x:
                s.arrow([(x + BW + 4, y + h / 2), (nx - 4, y + h / 2)], BLUE)
            else:
                s.arrow([(x - 4, y + h / 2), (nx + BW + 4, y + h / 2)], BLUE)
        else:
            s.arrow([(x + BW / 2, y + h + 4), (nx + BW / 2, ny - 4)], BLUE)
    # risks
    x5, y5 = pos[4]; x6, y6 = pos[5]; x10, y10 = pos[9]
    s.box(x5, y5 + h + 22, BW, 100, "If a comb bleeds", "Stop, retract the stiffener, wait. Stepwise insertion allows a stop at any step.", RED, dash=True, fill=None, tcol=RED, tsize=17, ssize=14.5)
    s.box(x6, y6 + h + 22, BW, 100, "If a comb fails", "Cut at the backbone and leave it: 12.5 % of sites lost (32 of 256), about 0.05 % of the tissue block displaced.", RED, dash=True, fill=None, tcol=RED, tsize=17, ssize=14.5)
    s.box(x10, y10 + h + 22, BW, 100, "No connector", "Replacing the package means replacing the probe. To be decided with EE.", RED, dash=True, fill=None, tcol=RED, tsize=17, ssize=14.5)
    s.caption(840, ["Brain swelling after the durotomy is left to the surgical team, but it lifts the backbones: the ribbon slack loop must absorb it.",
                    "Weakest input: the human pia force is not in any source we hold; 1 mN per shank comes from rodent data."])
    return s.save("3_surgery")


# ---------------- 4. interface ----------------
def interface():
    s = Svg(1600, 835)
    s.legend([(BLUE, "recording path (M1)", False), (ORANGE, "stimulation path (S1)", False), (GREY, "mechanical, housing", True)])
    # case boundary
    s.add(f'<rect x="1000" y="90" width="570" height="650" rx="20" fill="none" stroke="{GREY}" stroke-width="2.4" stroke-dasharray="9 7"/>')
    s.text(1022, 118, "TITANIUM PACKAGE (IMPLANTED, SEALED)", 16, GREY, "700")
    # M1 lane
    s.box(30, 130, 180, 80, "Motor cortex", "M1 · plans movement", GREY, dash=True, fill=None, tsize=18, ssize=14.5)
    s.box(240, 130, 210, 80, "2 Utah arrays", "192 electrodes", BLUE, tsize=18, ssize=14.5)
    s.box(480, 130, 230, 80, "Polyimide ribbon", "same thin-film process", BLUE, tsize=18, ssize=14.5)
    s.arrow([(212, 170), (238, 170)], BLUE); s.arrow([(452, 170), (478, 170)], BLUE)
    # S1 lane
    s.box(30, 560, 180, 80, "Touch cortex", "S1 · feels touch", GREY, dash=True, fill=None, tsize=18, ssize=14.5)
    s.box(240, 560, 210, 100, "Probe", "8 combs × 8 shanks, 256 sites", ORANGE, tsize=18, ssize=14.5)
    s.box(480, 560, 230, 125, "Polyimide ribbon", "one per comb, continuous with it, about 30 mm, 32 lines each, merged before the package", ORANGE, tsize=18, ssize=14.5)
    s.arrow([(238, 600), (212, 600)], ORANGE); s.arrow([(478, 600), (452, 600)], ORANGE)
    # middle left annotation
    s.box(240, 300, 470, 160, "Mechanics", "Comb backbones rest on the pia. Each ribbon leaves in a slack loop that absorbs brain motion, then is fixed at a notch in the skull edge. S1 and M1 ribbons share one opening.", GREY, dash=True, fill=None, tsize=18, ssize=15)
    # ACF
    s.box(760, 330, 210, 120, "ACF bond", "at the outer pads, sealed with silicone or parylene", ORANGE, tsize=18, ssize=14.5)
    s.arrow([(710, 170), (865, 170), (865, 328)], BLUE)
    s.arrow([(865, 452), (865, 610), (712, 610)], ORANGE)
    # plate
    s.box(1030, 300, 230, 180, "Feedthrough plate", "About 460 hermetic pins on 5–7 mm: 192 M1, 256 S1, about 10 other", ORANGE, tsize=18, ssize=14.5)
    s.arrow([(972, 390), (1028, 390)], BLUE)
    # chips
    s.box(1300, 130, 240, 90, "M1 chip · MiBMI", "records and decodes", BLUE, tsize=18, ssize=14.5)
    s.box(1300, 540, 240, 100, "S1 chip · stimulator", "64 drivers, 256 → 64 matrix", ORANGE, tsize=18, ssize=14.5)
    s.arrow([(1262, 350), (1280, 350), (1280, 175), (1298, 175)], BLUE)
    s.arrow([(1298, 590), (1280, 590), (1280, 430), (1262, 430)], ORANGE)
    s.box(1300, 300, 240, 190, "Ceramic substrate", "ASICs are flip-chip mounted on it with solder bumps. Power, radio and the 15 mW budget are EE's.", GREY, dash=True, fill=None, tsize=18, ssize=14.5)
    s.box(1030, 540, 230, 100, "Return electrode", "Large Pt area on the case: monopolar stimulation", GREY, dash=True, fill=None, tsize=18, ssize=14.5)
    # coil
    s.box(520, 712, 460, 85, "Coil, outside the case", "Flat on the skull beside the package (titanium blocks 13.56 MHz); enters through 2 feedthroughs.", GREY, dash=True, fill=None, tsize=18, ssize=14.5)
    s.arrow([(982, 740), (1034, 740)], GREY, dash=True)
    return s.save("4_interface")


# ---------------- 5. limits chain ----------------
def limits():
    s = Svg(1600, 770)
    s.legend([(ORANGE, "calculated limit", False), (GREY, "check", True), (RED, "open or above a reported level", True)])
    BW2, h = 440, 150
    X = [50, 590, 1130]
    steps = [
        ("1 · The site", "1000 µm² SIROF (a 36 µm disc) is the most that fits on a 50 µm shank."),
        ("2 · Charge per phase", "Cap 10 nC = 50 µA × 200 µs. Over 1000 µm² that is 1.0 mC/cm². Typical use: 30 µA, 6 nC."),
        ("3 · Site impedance", "Access resistance ρ/(4a) = 49 kΩ at 3.5 Ω·m, 140 kΩ is an unsourced chronic estimate (design value)."),
        ("4 · Voltage", "50 µA × 140 kΩ = 7 V, plus 1.5 V polarisation and 0.5 V headroom = 9 V. Compliance ±10 V (±12 V gives margin)."),
        ("5 · Power", "64 sites × 9 V × 2 × 10 nC × 300 Hz ≈ 3.5 mW, against the 15 mW ceiling."),
        ("6 · Heat at one site", "I²R = 0.35 mW peak, 0.04 mW average (12 % duty). Rise ≈ 0.4 °C with no blood flow (assumed)."),
    ]
    pos = []
    for i, (t, sub) in enumerate(steps):
        if i < 3:
            x, y = X[i], 100
        else:
            x, y = X[5 - i], 320
        pos.append((x, y))
        s.box(x, y, BW2, h, t, sub, ORANGE, tsize=21, ssize=17)
    for i in (0, 1):
        s.arrow([(pos[i][0] + BW2 + 4, 175), (pos[i + 1][0] - 4, 175)], ORANGE)
    s.arrow([(X[2] + BW2 / 2, 254), (X[2] + BW2 / 2, 316)], ORANGE)
    for i in (3, 4):
        s.arrow([(pos[i][0] - 4, 395), (pos[i + 1][0] + BW2 + 4, 395)], ORANGE)
    s.box(X[0], 530, BW2, 120, "Neighbour overlap", "Pulses reach r = √(I/k): 200 µm, half the 400 µm pitch, at about 52 µA. The 50 µA cap sits just under it.", GREY, dash=True, fill=None, tsize=18, ssize=15.5)
    s.box(X[1], 530, BW2, 120, "10 nC is above 4 nC", "McCreery reports damage near 4 nC per phase under long, high-rate stimulation. Safety comes from voltage monitors and the 15 s on / 15 s off duty cycle.", RED, dash=True, fill=None, tcol=RED, tsize=18, ssize=15.5)
    s.box(X[2], 530, BW2, 120, "100 µA does not fit", "100 µA × 200 µs = 20 nC and needs 14 + 2 = 16 V. Only possible with shorter pulses (100 µs).", RED, dash=True, fill=None, tcol=RED, tsize=18, ssize=15.5)
    s.caption(710, ["Read 1 to 6 left to right on the top row, then right to left on the second row. One geometric choice, the site size, fixes every electrical limit."])
    return s.save("5_limits")


if __name__ == "__main__":
    for f in (fabrication, materials, surgery, interface, limits):
        print(f())
