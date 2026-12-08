import html, subprocess
OUT = "/home/claude/deck/diagrams"
FONT = "Carlito, Calibri, 'DejaVu Sans', Arial, sans-serif"
SI = "#a9c8ea"; AL = "#c3c9d3"; PI = "#f2b84b"; MET = "#2f3f66"; TI = "#6b7a99"; SIROF = "#8a5bb5"; PEG = "#bfe3d0"
INK = "#222222"; SUB = "#555555"; LINE = "#666666"; RED = "#c0392b"


class W:
    def __init__(self, w, h, top=0):
        self.w, self.h, self.p, self.top = w, h, [], top

    def a(self, s): self.p.append(s)

    def rect(self, x, y, w, h, fill, stroke=LINE, sw=1.2, dash=None, rx=0, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.a(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, fill, stroke=LINE, sw=1.2):
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.a(f'<polygon points="{s}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, col=LINE, sw=1.4, dash=None, arrow=False, both=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = ' marker-end="url(#ar)"' if arrow else ""
        if both: m += ' marker-start="url(#ar)"'
        self.a(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}"{d}{m}/>')

    def t(self, x, y, s, size=17, col=INK, weight="400", anchor="start", italic=False):
        st = ' font-style="italic"' if italic else ""
        self.a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}"{st}>{html.escape(s)}</text>')

    def legend(self, items, x, y, gap=215):
        for i, (c, lab) in enumerate(items):
            self.rect(x + i * gap, y - 15, 24, 20, c, sw=1)
            self.t(x + i * gap + 32, y + 1, lab, 19)

    def save(self, name):
        H = self.h - self.top
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{H}" viewBox="0 {self.top} {self.w} {H}" font-family="{FONT}">'
               '<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs>'
               f'<rect x="0" y="{self.top}" width="{self.w}" height="{H}" fill="#ffffff"/>' + "".join(self.p) + "</svg>")
        p = f"{OUT}/{name}.svg"; open(p, "w").write(svg)
        png = f"{OUT}/{name}.png"
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={self.w},{H}", "--force-device-scale-factor=2",
                        f"--screenshot={png}", "file://" + p], capture_output=True, timeout=90)
        return png


# ---------------------------------------------------------------- A. layer stack
def layers():
    s = W(1030, 760, top=110)
    X0, SC = 90, 8.0            # 1 µm = 8 px, shank 50 µm = 400 px
    xs = lambda um: X0 + um * SC
    yb = 560                     # bottom of lower polyimide
    PIH, TIH, PTH, SH = 100, 14, 30, 46
    # PEG stiffener (temporary)
    s.rect(xs(-6), yb - 2 * PIH - 40, 62 * SC, 2 * PIH + 40 + 6, "none", "#2e8b57", 2, dash="9 6", rx=10)
    s.t(xs(-6) + 8, yb - 2 * PIH - 50, "PEG stiffener (temporary, dissolves in tissue fluid)", 16, "#2e8b57")
    # lower PI
    s.rect(xs(0), yb - PIH, 50 * SC, PIH, PI)
    # upper PI with window over the pad (pad 3..23 um)
    ytop = yb - 2 * PIH
    s.rect(xs(0), ytop, 3 * SC, PIH, PI); s.rect(xs(23), ytop, 27 * SC, PIH, PI)
    s.rect(xs(3), ytop + 55, 20 * SC, PIH - 55, PI)   # PI2 above the pad is opened (window)
    # metal pad: Ti / Pt / Ti
    ym = yb - PIH
    s.rect(xs(3), ym - TIH, 20 * SC, TIH, TI); s.rect(xs(3), ym - TIH - PTH, 20 * SC, PTH, MET); s.rect(xs(3), ym - 2 * TIH - PTH, 20 * SC, TIH, TI)
    # passing tracks
    for u in (27, 35, 43):
        s.rect(xs(u), ym - TIH, 4 * SC, TIH, TI); s.rect(xs(u), ym - TIH - PTH, 4 * SC, PTH, MET); s.rect(xs(u), ym - 2 * TIH - PTH, 4 * SC, TIH, TI)
    # SIROF in window
    s.rect(xs(3), ym - 2 * TIH - PTH - SH, 20 * SC, SH, SIROF)
    # labels (right side)
    xr = xs(50) + 120
    def tag(yy, ty, txt, sub, bx0=None):
        s.line(xs(50) + 14, yy, xr - 10, ty, "#888", 1.2)
        s.t(xr, ty + 5, txt, 19, INK, "700"); s.t(xr, ty + 28, sub, 16, SUB)
    tag(yb - PIH / 2, yb - 40, "Substrate: polyimide PI-2611, 5 µm", "flexible carrier, first layer cured on the wafer")
    tag(ym - TIH - PTH / 2, yb - 190, "Conductor: Ti / Pt / Ti, 20 / 200 / 20 nm", "Ti adhesion layers on both sides of the Pt")
    tag(ytop + 30, yb - 300, "Encapsulation: polyimide PI-2611, 5 µm", "insulates the tracks, window opened over each site")
    tag(ym - 2 * TIH - PTH - SH / 2, yb - 410, "Coating: SIROF, about 300 nm", "iridium oxide in the window, charge injection")
    # sacrificial Al (dashed, under)
    s.rect(xs(-6), yb, 62 * SC, 12, AL, "#999", 1.2, dash="6 5")
    s.t(xr, yb + 40, "Sacrificial: aluminium, 100 nm (fabrication only)", 19, INK, "700")
    s.t(xr, yb + 64, "dissolved at release, absent in the finished probe", 16, SUB)
    s.line(xs(50) + 14, yb + 6, xr - 10, yb + 36, "#888", 1.2)
    # dimension
    s.line(xs(0), yb + 90, xs(50), yb + 90, "#555", 1.4, arrow=True, both=True)
    s.t(xs(25), yb + 116, "50 µm", 17, INK, "700", "middle")
    s.t(xs(13), ym - 2 * TIH - PTH - SH - 12, "site 20 µm", 15, SUB, anchor="middle")
    s.t(xs(39), ym - 2 * TIH - PTH - 12, "3 passing tracks, 4 µm each", 15, SUB, anchor="middle")
    s.legend([(PI, "Polyimide"), (TI, "Ti"), (MET, "Pt"), (SIROF, "SIROF"), (AL, "Aluminium (sacrificial)")], 40, 735, 190)
    return s.save("8a_layers")


# ---------------------------------------------------------------- B. build-up
def buildup():
    s = W(1600, 700, top=0)
    PW, PH = 380, 305
    cols = [30, 420, 810, 1200]
    rows = [20, 345]
    K = 2.3
    titles = [("a", "1 · Al on silicon wafer", "Al 100 nm, sacrificial"),
              ("b", "2 · Polyimide layer 1", "PI-2611 5 µm, cure 350 °C"),
              ("c", "3 · Ti / Pt / Ti tracks", "20 / 200 / 20 nm, mask M1"),
              ("d", "4 · Polyimide layer 2", "O₂ plasma, then PI 5 µm"),
              ("e", "5 · Windows opened", "Al hard mask, O₂/CF₄ etch, M2"),
              ("f", "6 · SIROF in windows", "about 300 nm, lift-off, M3"),
              ("g", "7 · Outline etched", "Al hard mask, deep O₂ etch, M4"),
              ("h", "Release", "Al dissolved in NaCl")]
    A_H, P_H, M_H, S_H, HM = 7, 30, 11, 16, 8
    for i, (lab, ttl, sub) in enumerate(titles):
        x0 = cols[i % 4]; y0 = rows[i // 4]
        s.rect(x0, y0, PW, PH, "#fafafa", "#cccccc", 1.2, rx=8)
        s.t(x0 + 12, y0 + 30, f"({lab})", 24, INK, "700")
        xu = lambda um: x0 + 40 + um * K          # 0..130 µm window
        yb = y0 + 150                              # top of silicon
        shank = (40, 90)
        s.rect(x0 + 30, yb, 320, 44, SI, "#7a9cc0")
        s.t(x0 + 340, yb + 30, "Si", 18, "#375a82", anchor="end")
        ya = yb - A_H
        pad = (43, 63); tracks = [(67, 71), (75, 79), (83, 87)]
        def metal(yy):
            for (u0, u1) in [pad] + tracks:
                s.rect(xu(u0), yy - M_H, (u1 - u0) * K, M_H, MET, "#1c2744", 1)
        yp1 = ya - P_H          # top of PI1 (flat region)
        if i == 7:
            # released probe floating
            lift = 34
            ya2 = yb - lift
            yp1 = ya2 - P_H
            s.rect(xu(shank[0]), yp1, 50 * K, P_H, PI)
            ytop2 = yp1 - P_H
            s.rect(xu(shank[0]), ytop2, 50 * K, P_H, PI)
            # window over pad
            s.rect(xu(pad[0]), ytop2 + 14, (pad[1] - pad[0]) * K, P_H - 14, "#ffffff", "#ffffff", 0)
            s.rect(xu(pad[0]), ytop2 + 14, (pad[1] - pad[0]) * K, P_H - 14, "none", "none", 0)
            for (u0, u1) in [pad] + tracks:
                s.rect(xu(u0), yp1 - M_H, (u1 - u0) * K, M_H, MET, "#1c2744", 1)
            s.rect(xu(pad[0]), yp1 - M_H - S_H, (pad[1] - pad[0]) * K, S_H, SIROF, "#5b3a80", 1)
            s.t(x0 + PW / 2, yb - lift + 30, "", 1)
            s.line(x0 + 200, yb - 4, x0 + 200, yb - lift + 4, "#555", 1.4, arrow=True)
            s.t(x0 + 212, yb - lift / 2 + 6, "Al gone: probe lifts off", 17, SUB)
        else:
            if i >= 0:
                s.rect(x0 + 30, ya, 320, A_H, AL, "#8f96a3", 1)
            if i >= 1:
                if i == 6:
                    s.rect(xu(shank[0]), yp1, 50 * K, P_H, PI)
                else:
                    s.rect(x0 + 30, yp1, 320, P_H, PI)
            if i >= 2:
                metal(yp1)
            if i >= 3:
                ytop2 = yp1 - P_H
                if i == 6:
                    s.rect(xu(shank[0]), ytop2, 50 * K, P_H, PI)
                else:
                    s.rect(x0 + 30, ytop2, 320, P_H, PI)
                metal(yp1)  # metal sits inside the lower part of PI2
                # window region (steps 5 to 7)
                if i >= 4:
                    s.rect(xu(pad[0]), ytop2 - 1, (pad[1] - pad[0]) * K, P_H - M_H + 1, "#fafafa", "#fafafa", 0)
                    # white box hides PI above pad, metal pad redrawn
                    s.rect(xu(pad[0]), yp1 - M_H, (pad[1] - pad[0]) * K, M_H, MET, "#1c2744", 1)
            if i == 4:
                # Al hard mask on top of PI2 except above the window
                ytop2 = yp1 - P_H
                s.rect(x0 + 30, ytop2 - HM, (pad[0] - 0) * K + 40 - 30 + 0, HM, AL, "#8f96a3", 1)
                s.rect(xu(pad[1]), ytop2 - HM, x0 + 350 - xu(pad[1]), HM, AL, "#8f96a3", 1)
                s.t(x0 + 190, ytop2 - 16, "Al hard mask", 17, SUB, anchor="middle")
            if i >= 5:
                ytop2 = yp1 - P_H
                s.rect(xu(pad[0]), yp1 - M_H - S_H, (pad[1] - pad[0]) * K, S_H, SIROF, "#5b3a80", 1)
            if i == 6:
                ytop2 = yp1 - P_H
                s.rect(xu(shank[0]), ytop2 - HM, 50 * K, HM, AL, "#8f96a3", 1)
                s.t(x0 + 190, ytop2 - 16, "Al hard mask", 17, SUB, anchor="middle")
                s.t(xu(15), yp1 + 18, "etched", 17, SUB, anchor="middle")
                s.t(xu(115), yp1 + 18, "etched", 17, SUB, anchor="middle")
        s.t(x0 + 12, y0 + PH - 44, ttl, 23, INK, "700")
        s.t(x0 + 12, y0 + PH - 16, sub, 19, SUB)
    s.legend([(SI, "Silicon"), (AL, "Aluminium"), (PI, "Polyimide"), (TI if False else MET, "Ti / Pt / Ti"), (SIROF, "SIROF")], 40, 685, 215)
    return s.save("8b_buildup")


# ---------------------------------------------------------------- C. structure
def structure():
    s = W(1140, 1560, top=55)
    # ---- panel 1: comb + ribbon (top view)
    s.t(40, 92, "1 · One comb (top view, not to scale)", 22, INK, "700")
    cx0, pitch = 110, 56
    top, slen, bbh = 165, 270, 34
    for j in range(8):
        x = cx0 + j * pitch
        s.rect(x - 8, top, 16, slen, PI, "#9c7424", 1.2, rx=8)
        for q in range(4):
            s.rect(x - 4, top + 24 + q * 62, 8, 18, SIROF, "#5b3a80", 1)
    s.rect(cx0 - 24, top + slen - 4, 7 * pitch + 48, bbh, PI, "#9c7424", 1.2, rx=6)
    s.t(cx0 + 3.5 * pitch, top + slen + 24, "backbone", 17, SUB, anchor="middle")
    rw = 120
    rx0 = cx0 + 3.5 * pitch - rw / 2
    s.rect(rx0, top + slen + bbh - 4, rw, 150, PI, "#9c7424", 1.2)
    for j in range(8):
        px_ = rx0 + 10 + j * 14
        s.rect(px_ - 3, top + slen + bbh + 126, 6, 12, MET, "#1c2744", 1)
    s.t(rx0 + rw + 12, top + slen + bbh + 70, "ribbon, about 30 mm,", 17, SUB); s.t(rx0 + rw + 12, top + slen + bbh + 90, "32 lines of 5 µm", 17, SUB)
    s.t(rx0 + rw + 12, top + slen + bbh + 134, "pad windows for bonding", 17, SUB)
    for q, ln in enumerate(["8 shanks per comb,", "400 µm pitch;", "8 combs form the", "array (panel 4)"]):
        s.t(cx0 - 24, top + slen + bbh + 34 + q * 22, ln, 17, SUB)
    s.line(cx0, top - 22, cx0 + 7 * pitch, top - 22, "#555", 1.2, arrow=True, both=True)
    s.t(cx0 + 3.5 * pitch, top - 31, "2.8 mm", 17, INK, "700", "middle")
    # ---- panel 2: single shank (exaggerated width)
    s.t(640, 92, "2 · One shank (width exaggerated about 10 ×)", 22, INK, "700")
    sx, st, sl = 720, 140, 520
    sw = 70
    s.rect(sx - sw / 2, st, sw, sl, PI, "#9c7424", 1.4, rx=sw / 2)
    s.rect(sx - sw / 2, st, sw, 60, PI, PI, 0)    # remove top rounding: shank continues into backbone
    s.rect(sx - sw / 2, st, sw, sl - 30, PI, "#9c7424", 1.4)
    s.rect(sx - sw / 2 + 1.5, st - 1, sw - 3, 4, PI, PI, 0)
    ypos = [st + sl - 30 - q * 120 - 10 for q in range(4)]   # site centres, tip first
    for k, yy in enumerate(ypos):
        s.rect(sx - 28, yy - 14, 24, 28, SIROF, "#5b3a80", 1)
    # tracks
    cols = [sx + 8, sx + 16, sx + 24]
    for k, yy in enumerate(ypos[::-1]):    # k=0 is the top site
        pass
    # draw each site's track: leaves the pad top, jogs to a slot and runs up
    slots = {0: sx - 16, 1: sx + 6, 2: sx + 16, 3: sx + 26}
    order = [3, 2, 1, 0]  # tip site (index 0 in ypos) uses the right-most slot
    for k, yy in enumerate(ypos):
        slot = [sx + 26, sx + 16, sx + 6, sx - 16][k]
        pts = [(sx - 16, yy - 14), (sx - 16, yy - 22), (slot, yy - 22), (slot, st - 30)] if k < 3 else [(sx - 16, yy - 14), (sx - 16, st - 30)]
        d = "M" + " L".join(f"{a},{b}" for a, b in pts)
        s.a(f'<path d="{d}" fill="none" stroke="{MET}" stroke-width="3"/>')
    s.t(sx + sw / 2 + 24, st + sl - 12, "rounded tip", 17, SUB)
    s.line(sx + sw / 2 + 18, st + sl - 16, sx + 14, st + sl - 14, "#888", 1)
    s.t(sx + sw / 2 + 24, ypos[0] + 5, "first site 200 µm from the tip", 17, SUB)
    s.line(sx + sw / 2 + 18, ypos[0], sx + 4, ypos[0], "#888", 1)
    s.line(sx - sw / 2 - 30, ypos[0], sx - sw / 2 - 30, ypos[1], "#555", 1.2, arrow=True, both=True)
    s.t(sx - sw / 2 - 40, (ypos[0] + ypos[1]) / 2 + 5, "500 µm", 17, INK, anchor="end")
    s.t(sx - sw / 2 - 40, st + sl / 2 - 60, "4 sites,", 17, SUB, anchor="end"); s.t(sx - sw / 2 - 40, st + sl / 2 - 40, "4 mm shank", 17, SUB, anchor="end")
    s.t(sx + sw / 2 + 24, st + 24, "tracks run up to the backbone", 17, SUB)
    s.line(sx + sw / 2 + 18, st + 20, sx + 28, st + 20, "#888", 1)
    # ---- panel 3: true-scale site detail (horizontal)
    s.t(40, 720, "3 · True-scale detail at the site closest to the backbone (5 px per µm)", 22, INK, "700")
    U = 5.0
    X0, Y0 = 130, 790          # shank horizontal: x = along shank (0..150 µm), y = across (0..50 µm)
    L = 150
    s.rect(X0, Y0, L * U, 50 * U, PI, "#9c7424", 1.4)
    # pad / window: 54 µm long along shank, 20 µm across (bottom side), tracks on top side
    wx0, wx1 = 20, 74
    s.rect(X0 + wx0 * U, Y0 + 27 * U, (wx1 - wx0) * U, 20 * U, MET, "#1c2744", 1)
    s.rect(X0 + wx0 * U, Y0 + 27 * U, (wx1 - wx0) * U, 20 * U, SIROF, "#5b3a80", 1.6)
    s.rect(X0 + (wx0 - 2) * U, Y0 + 25 * U, (wx1 - wx0 + 4) * U, 24 * U, "none", "#8a6414", 1.4, dash="5 4")
    # three passing tracks (y 3..7, 11..15, 19..23), 4 µm wide
    for q, u in enumerate((3, 11, 19)):
        s.rect(X0, Y0 + u * U, L * U, 4 * U, MET, "#1c2744", 1)
    # the site's own track leaves the pad to the right
    s.rect(X0 + wx1 * U, Y0 + 35 * U, (L - wx1) * U, 4 * U, MET, "#1c2744", 1)
    # dims
    s.line(X0 + wx0 * U, Y0 + 52 * U + 14, X0 + wx1 * U, Y0 + 52 * U + 14, "#555", 1.3, arrow=True, both=True)
    s.t(X0 + (wx0 + wx1) / 2 * U, Y0 + 52 * U + 36, "54 µm", 18, INK, "700", "middle")
    s.line(X0 - 18, Y0 + 27 * U, X0 - 18, Y0 + 47 * U, "#555", 1.3, arrow=True, both=True)
    s.t(X0 - 26, Y0 + 37 * U + 6, "20 µm", 18, INK, "700", "end")
    s.line(X0 - 18, Y0, X0 - 18, Y0 + 50 * U, "#555", 1.3, arrow=True, both=True)
    s.t(X0 - 26, Y0 + 12 * U, "50 µm", 18, INK, "700", "end")
    s.t(X0 + L * U + 24, Y0 + 5 * U, "3 passing tracks", 18, INK, "700")
    s.t(X0 + L * U + 24, Y0 + 5 * U + 22, "4 µm wide, 4 µm gaps", 17, SUB)
    s.t(X0 + L * U + 24, Y0 + 37 * U + 6, "track of this site", 18, INK, "700")
    s.t(X0 + 50 * U, Y0 - 16, "SIROF site, 20 × 54 µm", 18, SIROF, "700", "middle")
    s.t(X0 + 100 * U, Y0 - 16, "dashed: window in polyimide layer 2", 17, "#8a6414", anchor="middle")
    # ---- panel 4: array layout (top view, to scale in the strip direction)
    s.t(40, 1150, "4 · Array layout, top view: 4 rows × 16 shanks at 400 µm = 8 combs of 8", 22, INK, "700")
    U4 = 0.1                     # 1 µm = 0.1 px  -> 400 µm pitch = 40 px
    ax0, ay0 = 280, 1220
    for r in range(4):
        for c in range(16):
            x = ax0 + c * 40; y = ay0 + r * 40
            s.a(f'<circle cx="{x}" cy="{y}" r="7" fill="{SIROF}" stroke="#5b3a80" stroke-width="1"/>')
        # two combs per row
        for k in range(2):
            xa = ax0 + k * 8 * 40 - 14; xb = xa + 7 * 40 + 28
            s.rect(xa, ay0 + r * 40 - 14, xb - xa, 28, "none", "#9c7424", 2, rx=14)
        # ribbons leave to the left and to the right
        s.rect(ax0 - 14 - 110, ay0 + r * 40 - 7, 110, 14, PI, "#9c7424", 1.2)
        s.rect(ax0 + 15 * 40 + 14, ay0 + r * 40 - 7, 110, 14, PI, "#9c7424", 1.2)
    s.t(ax0 - 128, ay0 + 3 * 40 + 46, "4 ribbons, left", 17, SUB)
    s.t(ax0 + 15 * 40 + 14, ay0 + 3 * 40 + 46, "4 ribbons, right", 17, SUB)
    s.line(ax0, ay0 - 34, ax0 + 15 * 40, ay0 - 34, "#555", 1.3, arrow=True, both=True)
    s.t(ax0 + 7.5 * 40, ay0 - 42, "6.0 mm", 18, INK, "700", "middle")
    s.line(ax0 + 15 * 40 + 138, ay0, ax0 + 15 * 40 + 138, ay0 + 3 * 40, "#555", 1.3, arrow=True, both=True)
    s.t(ax0 + 15 * 40 + 150, ay0 + 1.5 * 40 + 6, "1.2 mm", 18, INK, "700")
    s.t(ax0 + 4 * 40, ay0 + 3 * 40 + 46, "comb A (8)", 17, "#9c7424", anchor="middle")
    s.t(ax0 + 11.5 * 40, ay0 + 3 * 40 + 46, "comb B (8)", 17, "#9c7424", anchor="middle")
    s.t(40, 1442, "Each ribbon has 32 lines of 5 µm with 5 µm spaces (0.32 mm), so four of them fit side by side in the 0.4 mm row pitch.", 17, SUB)
    s.legend([(PI, "Polyimide"), (MET, "Ti / Pt / Ti tracks"), (SIROF, "SIROF site (window)")], 40, 1500, 250)
    return s.save("8c_structure")


if __name__ == "__main__":
    for f in (layers, buildup, structure):
        print(f())
