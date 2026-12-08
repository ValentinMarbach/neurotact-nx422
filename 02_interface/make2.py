from make import *

def stadium(x, y, w, l, fill, op=1):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{l:.1f}" rx="{w/2:.1f}" fill="{fill}" opacity="{op}"/>'

def rect(s, x, y, w, h, fill, op=1):
    s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" opacity="{op}"/>')

def masks():
    H = 1225
    s = Svg(1600, H)
    s.legend([(ORANGE, "layer drawn by this mask", False), (GREY, "context, other layers", True)])
    names = [("M1 · Metal", "Ti / Pt / Ti: tracks, site pads and ribbon pads"),
             ("M2 · Openings", "Windows in polyimide layer 2 over sites and pads"),
             ("M3 · SIROF", "Iridium oxide in the site windows only"),
             ("M4 · Outline", "Cuts every shank, the backbone and the ribbon")]
    PW = 370
    X0 = [40, 430, 820, 1210]
    for k in range(4):
        x0 = X0[k]
        s.add(f'<rect x="{x0}" y="90" width="{PW}" height="{H-150}" rx="12" fill="{FILL}" stroke="{PSTROKE}" stroke-width="2"/>')
        s.text(x0 + 16, 122, names[k][0], 22, WHITE, "700")
        for i, ln in enumerate(wrap(names[k][1], PW - 32, 15.5)):
            s.text(x0 + 16, 148 + i * 20, ln, 15.5, SUB)
        s.text(x0 + 16, 205, "One comb of 8 shanks, 400 µm pitch (not to scale)", 14, GREY)
        cx0 = x0 + 55; px = 36
        top = 225; slen = 150; bb = 20
        ocol = BLUE if k == 3 else GREY
        osw = 3 if k == 3 else 1.5
        for j in range(8):
            xx = cx0 + j * px
            s.add(f'<rect x="{xx-3}" y="{top}" width="6" height="{slen}" rx="3" fill="none" stroke="{ocol}" stroke-width="{osw}"/>')
        s.add(f'<rect x="{cx0-12}" y="{top+slen}" width="{7*px+24}" height="{bb}" rx="4" fill="none" stroke="{ocol}" stroke-width="{osw}"/>')
        rx0 = cx0 + 3.5 * px
        s.add(f'<rect x="{rx0-30}" y="{top+slen+bb}" width="60" height="70" fill="none" stroke="{ocol}" stroke-width="{osw}"/>')
        s.text(rx0 + 38, top + slen + bb + 40, "ribbon, ~30 mm", 13, GREY)
        if k == 0:
            for j in range(8):
                xx = cx0 + j * px
                s.add(f'<line x1="{xx}" y1="{top+8}" x2="{xx}" y2="{top+slen}" stroke="{ORANGE}" stroke-width="2"/>')
                tx = rx0 - 24 + j * 6.9
                s.add(f'<path d="M{xx},{top+slen} L{xx},{top+slen+bb/2} L{tx},{top+slen+bb/2} L{tx},{top+slen+bb+60}" fill="none" stroke="{ORANGE}" stroke-width="1.6"/>')
            s.text(x0 + 16, top + slen + bb + 100, "4 tracks per shank, 32 per comb", 14, SUB)
            for j in range(8):
                tx = rx0 - 24 + j * 6.9
                rect(s, tx - 2.5, top + slen + bb + 56, 5, 8, ORANGE)
        if k in (1, 2):
            for j in range(8):
                xx = cx0 + j * px
                for q in range(4):
                    s.add(stadium(xx - 2, top + 18 + q * 32, 4, 11, ORANGE))
            if k == 1:
                for j in range(8):
                    tx = rx0 - 24 + j * 6.9
                    rect(s, tx - 2.5, top + slen + bb + 56, 5, 8, ORANGE)
                s.text(x0 + 16, top + slen + bb + 100, "Window per site and per ribbon pad", 14, SUB)
            else:
                s.text(x0 + 16, top + slen + bb + 100, "No SIROF on the ribbon pads", 14, SUB)
        if k == 3:
            s.text(x0 + 16, top + slen + bb + 100, "Al is dissolved in NaCl afterwards", 14, SUB)
        # ---- shank detail, 1.5 px per um ----
        sc = 1.5
        s.text(x0 + 16, 545, "One shank near the tip, 50 µm wide, to scale across", 14, GREY)
        sx = x0 + 40; sw_ = 50 * sc
        tipy = 585; sp = 115
        site_w, site_l = 20 * sc, 54 * sc
        tw, tg = 4 * sc, 4 * sc
        site_x = sx + 3 * sc
        site_ys = [tipy + 35 + i * sp for i in range(4)]
        syb = site_ys[3] + site_l + 60
        col_o = BLUE if k == 3 else GREY
        lw_o = 3 if k == 3 else 1.5
        s.add(f'<path d="M{sx},{syb} L{sx},{tipy+25} Q{sx},{tipy} {sx+sw_/2},{tipy-6} Q{sx+sw_},{tipy} {sx+sw_},{tipy+25} L{sx+sw_},{syb}" fill="none" stroke="{col_o}" stroke-width="{lw_o}"/>')
        lane_x = {2: site_x + site_w + 4 * sc, 1: site_x + site_w + 4 * sc + (tw + tg), 0: site_x + site_w + 4 * sc + 2 * (tw + tg)}
        for i in range(4):
            yy = site_ys[i]
            cy = yy + site_l / 2
            if k == 0:
                rect(s, site_x + (site_w - tw) / 2 - 0, yy, 0, 0, ORANGE)
                s.add(stadium(site_x, yy, site_w, site_l, ORANGE))
                if i == 3:
                    rect(s, site_x + site_w / 2 - tw / 2, cy, tw, syb - cy, ORANGE)
                else:
                    lx = lane_x[i]
                    rect(s, lx, cy - tw / 2, 0.01, 0.01, ORANGE)
                    rect(s, site_x + site_w / 2, cy - tw / 2, lx + tw - (site_x + site_w / 2), tw, ORANGE)
                    rect(s, lx, cy - tw / 2, tw, syb - cy + tw / 2, ORANGE)
            elif k == 1:
                s.add(stadium(site_x + 3, yy + 3, site_w - 6, site_l - 6, ORANGE))
            elif k == 2:
                s.add(stadium(site_x + 1, yy + 1, site_w - 2, site_l - 2, ORANGE))
        if k != 0:
            for j in range(3):
                cy = site_ys[j] + site_l / 2
                rect(s, lane_x[j], cy, tw, syb - cy, GREY, 0.35)
            rect(s, site_x + site_w / 2 - tw / 2, site_ys[3] + site_l / 2, tw, syb - site_ys[3] - site_l / 2, GREY, 0.35)
        for i in range(3):
            s.text(sx + sw_ + 12, site_ys[i] + site_l + 36, "≈ 500 µm", 13, GREY)
        s.add(f'<line x1="{sx}" y1="{syb+14}" x2="{sx+sw_}" y2="{syb+14}" stroke="{GREY}" stroke-width="1.5"/>')
        s.text(sx + sw_ / 2, syb + 32, "50 µm", 13, GREY, anchor="middle")
        notes = {0: [(site_ys[0] + 20, "Site pad 20 × 54 µm"), (site_ys[0] + 40, "(about 1000 µm²)"),
                     (site_ys[3] + 70, "Passing tracks: 4 µm"), (site_ys[3] + 90, "lines, 4 µm gaps")],
                 1: [(site_ys[0] + 20, "Window 14 × 48 µm,"), (site_ys[0] + 40, "inside the pad")],
                 2: [(site_ys[0] + 20, "SIROF fills the window"), (site_ys[0] + 40, "and laps the rim 1 µm")],
                 3: [(site_ys[0] + 20, "Everything outside this"), (site_ys[0] + 40, "line is etched away")]}
        for yy, tx in notes[k]:
            s.text(sx + sw_ + 14, yy, tx, 13.5, SUB)
    s.caption(H - 40, ["The 20 × 54 µm site is the proposed fix for G19: a 36 µm disc leaves only about 7 µm per side, too little for three passing tracks."])
    return s.save("6_masks")

def stack(s, ax, base, wafer):
    k = 11.2   # px per um across the shank
    z = 11.2   # px per um in thickness: true scale
    pi = 5 * z
    if wafer:
        s.add(f'<rect x="{ax-30}" y="{base}" width="{50*k+60}" height="46" fill="{GREY}" fill-opacity="0.2" stroke="{GREY}" stroke-width="2" stroke-dasharray="6 5"/>')
        s.text(ax + 50 * k / 2, base + 30, "silicon wafer, carrier only (not to scale)", 15, SUB, anchor="middle")
        rect(s, ax - 30, base - 3, 50 * k + 60, 3, GREY, 0.9)
    y1 = base - pi
    s.add(f'<rect x="{ax}" y="{y1}" width="{50*k}" height="{pi}" fill="{BLUE}" fill-opacity="0.28" stroke="{BLUE}" stroke-width="2"/>')
    ymt = y1 - 4
    px0 = ax + 3 * k
    rect(s, px0, ymt, 20 * k, 4, ORANGE)
    for lane in (27, 35, 43):
        rect(s, ax + lane * k, ymt, 4 * k, 4, ORANGE)
    y2 = ymt - pi
    # PI2 with window over the pad
    wx0, wx1 = ax + 6 * k, ax + 20 * k   # 14 um window inside pad
    s.add(f'<path d="M{ax},{ymt} L{ax},{y2} L{wx0},{y2} L{wx0},{ymt} M{wx1},{ymt} L{wx1},{y2} L{ax+50*k},{y2} L{ax+50*k},{ymt}" fill="{BLUE}" fill-opacity="0.28" stroke="{BLUE}" stroke-width="2"/>')
    # SIROF in window, lapping rim
    rect(s, wx0 - 1 * k, ymt - 4, (wx1 - wx0) + 2 * k, 4, ORANGE)
    s.add(f'<path d="M{wx0-k},{ymt-4} L{wx0-k},{ymt-8} L{wx1+k},{ymt-8} L{wx1+k},{ymt-4}" fill="none" stroke="{ORANGE}" stroke-width="2"/>')
    return y2, ymt, y1, k

def section():
    s = Svg(1600, 900)
    s.legend([(BLUE, "polymer", False), (ORANGE, "conductor / active", False), (GREY, "removed or temporary", True)])
    s.text(40, 112, "A · On the wafer, cut across one shank through a site (true scale: 50 µm wide, polyimide 5 µm per layer)", 19, WHITE, "700")
    ax = 120
    y2, ymt, y1, k = stack(s, ax, 380, True)
    # labels with leaders
    lx = ax + 50 * k + 60
    def lab(yy, t, ty=None, sub=False):
        ty = ty if ty is not None else yy
        s.add(f'<line x1="{ax+50*k+4}" y1="{yy}" x2="{lx-8}" y2="{ty-5}" stroke="{PSTROKE}" stroke-width="1.5"/>')
        s.text(lx, ty, t, 16, SUB if sub else WHITE)
    lab(y2 + 30, "Polyimide PI-2611, layer 2, 5 µm", 200)
    lab(ymt + 2, "Ti / Pt / Ti, 20 / 200 / 20 nm (drawn thicker)", 238)
    lab(y1 + 30, "Polyimide PI-2611, layer 1, 5 µm", 300)
    lab(381, "Aluminium 100 nm, sacrificial (drawn thicker)", 352)
    s.text(wx := ax + 13 * k, ymt - 18 - 0, "", 1)
    s.text(ax + 13 * k, y2 - 12, "SIROF about 300 nm in a 14 µm window", 15, ORANGE, anchor="middle")
    s.text(ax + 13 * k, ymt + 38, "site pad 20 µm", 14, SUB, anchor="middle")
    s.text(ax + 35 * k + 22, ymt + 38, "3 passing tracks, 4 µm", 14, SUB, anchor="middle")
    s.text(40, 520, "B · After release: only this stays in the brain", 19, WHITE, "700")
    y2b, ymtb, y1b, k = stack(s, ax, 740, False)
    s.add(f'<line x1="{ax+50*k+30}" y1="{y2b}" x2="{ax+50*k+30}" y2="740" stroke="{WHITE}" stroke-width="1.5"/>')
    s.text(ax + 50 * k + 42, (y2b + 740) / 2 + 5, "about 10.5 µm", 16, WHITE)
    s.text(lx + 130, 620, "Release: Al biased positive in neutral NaCl dissolves (Metz 2005);", 16, SUB)
    s.text(lx + 130, 646, "the wafer is discarded, comb and ribbon stay one piece.", 16, SUB)
    s.text(lx + 130, 690, "Unsupported 4 mm shank buckles at 0.045 mN, so a PEG stiffener", 16, SUB)
    s.text(lx + 130, 716, "carries it during insertion.", 16, SUB)
    s.caption(860, ["Thicknesses are drawn at the same scale as the width, except the metal, Al and SIROF layers, which are 0.1 to 0.3 µm and are drawn at 3 to 4 px."])
    return s.save("7_crosssection")

if __name__ == "__main__":
    print(masks()); print(section())
