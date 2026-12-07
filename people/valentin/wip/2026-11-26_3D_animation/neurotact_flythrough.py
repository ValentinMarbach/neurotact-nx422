"""NeuroTact 3D fly-through animation (PyVista -> MP4).

Camera tour: whole head -> Ti package (S1 ASIC + M1 chip) + coil -> ribbons ->
craniotomy -> 8 combs x 8 polyimide shanks in S1 (+ Utah array in M1)
-> one shank with its 4 SIROF sites -> ICMS pulse on one site.

Units: mm. Frame: x = anterior(-) / posterior(+), y = lateral, z = up.
The central sulcus runs along y at x = 0; M1 is at x < 0, S1 at x > 0.

Geometry sources (neurotact/DECISIONS.md):
  D-002 shanks 10 x 50 um, 4 mm      D-004 64 shanks x 4 sites, 1000 um^2
  D-005 biphasic 200 us/phase 30 uA  D-011 Ti package + coil outside the case
  D-012 8 combs of 8 shanks          C1 pitch = 800 um (option chosen here)
  C2 M1 Utah included (option chosen here)
Not to scale for head/package positions (illustrative).

Usage:  python3 neurotact_flythrough.py [--draft] [--out file.mp4]
"""
import argparse
import numpy as np
import pyvista as pv

# ----------------------------------------------------------------- parameters
PITCH = 0.8            # mm, shank pitch (conflict C1: 0.4 or 0.8)
N_COMB, N_SHANK = 8, 8
SHANK_W, SHANK_T, SHANK_L = 0.050, 0.010, 4.0
SITE_DEPTHS = (0.8, 1.7, 2.7, 3.7)       # mm below the comb backbone
SITE_W, SITE_H = 0.030, 0.033            # ~1000 um^2
INCLUDE_M1 = True
S1_X0 = 1.6                              # first comb, just behind the sulcus lip

ap = argparse.ArgumentParser()
ap.add_argument("--draft", action="store_true", help="720p, 10 s")
ap.add_argument("--out", default="neurotact_flythrough.mp4")
ap.add_argument("--frames", default="", help="comma list of times (s) to dump as PNG instead of a movie")
args = ap.parse_args()
W, H = (1280, 720) if args.draft else (1920, 1080)
FPS = 24
DURATION = 10.0 if args.draft else 30.0

# ------------------------------------------------------------------ helpers
HEAD_C = np.array([0.0, 0.0, -60.0])
R_SKIN = np.array([75.0, 95.0, 72.0])
R_SKULL_OUT = np.array([70.0, 90.0, 67.0])
R_SKULL_IN = np.array([64.0, 84.0, 61.0])
R_BRAIN = np.array([63.0, 83.0, 60.0])


def ell_z(x, y, R):
    """Top height of an ellipsoid centred at HEAD_C."""
    s = 1 - (x / R[0]) ** 2 - (y / R[1]) ** 2
    return HEAD_C[2] + R[2] * np.sqrt(np.clip(s, 0, None))


def ell_normal(x, y, R):
    z = ell_z(x, y, R) - HEAD_C[2]
    n = np.array([x / R[0] ** 2, y / R[1] ** 2, z / R[2] ** 2])
    return n / np.linalg.norm(n)


def sulcus(x, y):
    """Depth offset of the cortex: central sulcus along y at x = 0."""
    fade = np.exp(-(np.clip(np.abs(y) - 14, 0, None) / 4) ** 2)
    return -10.0 * np.exp(-(x / 1.0) ** 2) * fade


def cortex_z(x, y):
    return ell_z(x, y, R_BRAIN) + sulcus(x, y)


def frame_on(normal):
    """3x3 rotation whose z axis is `normal`."""
    z = normal / np.linalg.norm(normal)
    xg = np.array([1.0, 0, 0]) - z[0] * z
    xg /= np.linalg.norm(xg)
    return np.column_stack([xg, np.cross(z, xg), z])


def place(mesh, origin, rot):
    T = np.eye(4)
    T[:3, :3] = rot
    T[:3, 3] = origin
    return mesh.transform(T, inplace=False)


def box(center, size):
    return pv.Cube(center=center, x_length=size[0], y_length=size[1], z_length=size[2])


def merge(meshes):
    out = meshes[0].copy()
    for m in meshes[1:]:
        out = out.merge(m)
    return out


def ellipsoid(R, res=160):
    e = pv.ParametricEllipsoid(*R, u_res=res, v_res=res, w_res=res)
    return e.translate(HEAD_C, inplace=False)


# ------------------------------------------------------------------- scene
pv.global_theme.allow_empty_mesh = True
p = pv.Plotter(off_screen=True, window_size=(W, H))
p.set_background("#0d1117", top="#26303d")
p.enable_anti_aliasing("ssaa")
p.enable_depth_peeling(number_of_peels=6)

A = {}  # name -> actor


def add(name, mesh, **kw):
    kw.setdefault("smooth_shading", True)
    A[name] = p.add_mesh(mesh, name=name, **kw)
    return A[name]


# head layers
CRANI_R = 12.0
skin = ellipsoid(R_SKIN)
add("skin", skin, color="#e0ac8f", opacity=0.45, specular=0.2)

def holed(R):
    s = ellipsoid(R, 220)
    r = np.hypot(s.points[:, 0], s.points[:, 1] / 1.3)
    s["r"] = np.where(s.points[:, 2] > -40, r, 99)
    return s.clip_scalar("r", value=CRANI_R, invert=False)

add("skull", holed(R_SKULL_OUT), color="#ece4d0", specular=0.15, opacity=1.0)
add("skull_in", holed(R_SKULL_IN), color="#d8ccb0", opacity=1.0)

# brain: low-res ellipsoid without its cap + hi-res patch with the sulcus
brain = ellipsoid(R_BRAIN, 200)
cap = (np.abs(brain.points[:, 0]) < 24.5) & (np.abs(brain.points[:, 1]) < 24.5) & (brain.points[:, 2] > -30)
brain["keep"] = (~cap).astype(float)
brain = brain.clip_scalar("keep", value=0.5, invert=False)
add("brain", brain, color="#d99a96", specular=0.1)

gx = np.linspace(-25, 25, 501)
X, Y = np.meshgrid(gx, gx, indexing="ij")
Z = cortex_z(X, Y)
patch = pv.StructuredGrid(X, Y, Z).extract_surface(algorithm="dataset_surface").triangulate()
xs = patch.points[:, 0]
base = np.array([0.85, 0.60, 0.59])
m1 = np.array([0.80, 0.55, 0.66])
s1 = np.array([0.88, 0.66, 0.55])
w_m1 = np.clip((-xs - 0.5) / 2, 0, 1)[:, None] * (np.abs(patch.points[:, 1]) < 10)[:, None]
w_s1 = np.clip((xs - 0.5) / 2, 0, 1)[:, None] * (np.abs(patch.points[:, 1]) < 10)[:, None]
rgb = base * (1 - 0.6 * w_m1 - 0.6 * w_s1) + 0.6 * w_m1 * m1 + 0.6 * w_s1 * s1
patch["rgb"] = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
add("cortex", patch, scalars="rgb", rgb=True, specular=0.15, opacity=1.0)

# ---- S1 array: 8 combs x 8 shanks, 4 sites each
shanks, backbones, sites = [], [], []
comb_x = S1_X0 + PITCH * np.arange(N_COMB)
shank_y = PITCH * (np.arange(N_SHANK) - (N_SHANK - 1) / 2)
comb_top = []
for cx in comb_x:
    zt = float(cortex_z(cx, 0.0)) + 0.02
    comb_top.append(zt)
    backbones.append(box((cx, 0.0, zt + 0.01), (0.30, PITCH * N_SHANK + 0.3, 0.02)))
    for sy in shank_y:
        shanks.append(box((cx, sy, zt - SHANK_L / 2), (SHANK_T, SHANK_W, SHANK_L)))
        # tapered tip
        shanks.append(pv.Cone(center=(cx, sy, zt - SHANK_L - 0.04), direction=(0, 0, -1),
                              height=0.08, radius=SHANK_W / 2, resolution=12))
        for d in SITE_DEPTHS:
            sites.append(box((cx - SHANK_T / 2 - 0.001, sy, zt - d), (0.003, SITE_W, SITE_H)))
add("shanks", merge(shanks), color="#c9a227", opacity=0.85, specular=0.5)   # polyimide amber
add("backbones", merge(backbones), color="#b8860b", opacity=0.9)
add("sites", merge(sites), color="#3b4a6b", specular=0.9, specular_power=40)  # SIROF

# ---- M1 Utah array (10 x 10, 400 um pitch, 1.5 mm needles)
if INCLUDE_M1:
    ux = -5.2
    uz = float(cortex_z(ux, 0)) + 0.1
    needles = []
    for i in range(10):
        for j in range(10):
            nx_, ny_ = ux + 0.4 * (i - 4.5), 0.4 * (j - 4.5)
            needles.append(pv.Cone(center=(nx_, ny_, uz - 0.75), direction=(0, 0, -1),
                                   height=1.5, radius=0.04, resolution=10))
    add("utah_base", box((ux, 0, uz + 0.1), (4.0, 4.0, 0.2)), color="#6f7782", specular=0.6)
    add("utah_needles", merge(needles), color="#9aa3ad", specular=0.7)

# ---- package + coil on the skull
PKG_XY = (38.0, 16.0)
pz = float(ell_z(*PKG_XY, R_SKULL_OUT))
pn = ell_normal(*PKG_XY, R_SKULL_OUT)
PKG_O = np.array([PKG_XY[0], PKG_XY[1], pz]) + 1.0 * pn
PKG_R = frame_on(pn)
case = pv.ParametricSuperEllipsoid(xradius=13, yradius=10, zradius=2.6, n1=0.25, n2=0.25,
                                   u_res=80, v_res=80, w_res=80)
add("pkg_case", place(case, PKG_O, PKG_R), color="#8c939c", specular=0.8, specular_power=30, opacity=1.0)
add("pkg_pcb", place(box((0, 0, -0.9), (22, 16, 0.6)), PKG_O, PKG_R), color="#1f6b3a")
add("asic_s1", place(box((-4.5, 0, -0.35), (5, 5, 0.5)), PKG_O, PKG_R), color="#202326", specular=0.6)
if INCLUDE_M1:
    add("asic_m1", place(box((4.5, 1.5, -0.35), (4, 4, 0.5)), PKG_O, PKG_R), color="#2b2f33", specular=0.6)
caps = [box((x, y, -0.45), (0.8, 0.4, 0.4)) for x in (2, 3, 7, 8) for y in (-4, -5)]
add("pkg_caps", place(merge(caps), PKG_O, PKG_R), color="#b08b5a")

COIL_XY = (36.0, -22.0)
cz = float(ell_z(*COIL_XY, R_SKULL_OUT))
cn = ell_normal(*COIL_XY, R_SKULL_OUT)
COIL_O = np.array([COIL_XY[0], COIL_XY[1], cz]) + 0.8 * cn
torus = pv.ParametricTorus(ringradius=11, crosssectionradius=0.6)
add("coil", place(torus, COIL_O, frame_on(cn)), color="#c46a2b", specular=0.9, specular_power=50)
add("coil_sil", place(pv.Cylinder(radius=12.5, height=1.6, direction=(0, 0, 1), resolution=80),
                      COIL_O, frame_on(cn)), color="#cfe8f0", opacity=0.25)


def over_skull(x, y, lift=0.6):
    return np.array([x, y, float(ell_z(x, y, R_SKULL_OUT)) + lift])


# coil -> package lead
lead = pv.Spline(np.array([COIL_O + 11 * frame_on(cn)[:, 0] * 0 + np.array([0, 11, 0.3]),
                           over_skull(37, -2), over_skull(36, 6)]), 60)
add("coil_lead", lead.tube(radius=0.35), color="#c46a2b")

# ---- ribbons: one per comb, merged above the craniotomy, then to the package
merge_pt = np.array([8.0, 5.0, 9.0])
ribbons = []
for k, (cx, zt) in enumerate(zip(comb_x, comb_top)):
    yend = PITCH * N_SHANK / 2 + 0.15
    pts = np.array([[cx, yend, zt + 0.01], [cx, yend + 1.2, zt + 0.6],
                    [cx, 4.8, 4.0], [merge_pt[0] - 0.1 * (k - 3.5), merge_pt[1], merge_pt[2] - 0.05 * k]])
    ribbons.append(pv.Spline(pts, 80).ribbon(width=0.12, normal=(1, 0, 0)))
trunk_pts = np.array([merge_pt, [14, 9, 9.5], over_skull(22, 13, 0.8), over_skull(30, 15, 0.8),
                      PKG_O - 12.5 * PKG_R[:, 0]])
ribbons.append(pv.Spline(trunk_pts, 200).ribbon(width=1.0, normal=(0, 0, 1)))
add("ribbons", merge(ribbons), color="#d4a017", specular=0.5)

if INCLUDE_M1:
    wpts = np.array([[ux, 2.1, uz + 0.1], [ux, 3.5, uz + 1.5], [-4, 6, 6], [2, 10, 9.5],
                     [14, 12, 9.8], over_skull(24, 18, 1.2), PKG_O - 12.5 * PKG_R[:, 0] + 3 * PKG_R[:, 1]])
    add("m1_wire", pv.Spline(wpts, 200).tube(radius=0.25), color="#e6c35c", specular=0.8)

# ---- ICMS pulse on one site (comb 0, shank 3, deepest site -> area 3b)
PULSE_SITE = np.array([comb_x[0] - SHANK_T / 2, shank_y[3], comb_top[0] - SITE_DEPTHS[3]])
glow = pv.Sphere(radius=1.0, center=PULSE_SITE, theta_resolution=40, phi_resolution=40)
add("glow", glow, color="#5ee7ff", opacity=0.0, ambient=1.0, diffuse=0.0, specular=0.0)

# ---- labels (3D) and captions
def label(name, pt, text):
    A[name] = p.add_point_labels(np.array([pt]), [text], font_size=18, text_color="white",
                                 shape_color="#1b2430", shape_opacity=0.75, point_size=0,
                                 always_visible=True, name=name, show_points=False)

label("L_pkg", PKG_O + 4 * PKG_R[:, 2], "Ti package (S1 ASIC + M1 chip)")
label("L_coil", COIL_O + 3 * cn, "Receiving coil, 13.56 MHz")
label("L_s1", (comb_x.mean(), -4.6, comb_top[-1] + 0.4), "S1: 8 combs x 8 PI shanks")
if INCLUDE_M1:
    label("L_m1", (ux, -2.8, uz + 0.5), "M1: Utah array")
label("L_3b", (comb_x[0] - 0.25, shank_y[3], comb_top[0] - 3.9), "area 3b")
label("L_a1", (comb_x[0] + 0.3, shank_y[3] + 0.25, comb_top[0] - 0.9), "area 1")
label("L_asic", PKG_O - 4.5 * PKG_R[:, 0] + 2.5 * PKG_R[:, 2], "S1 stim/record ASIC")

caption = p.add_text("", position="lower_left", font_size=14, color="white")
title = p.add_text("NeuroTact", position="upper_left", font_size=16, color="#5ee7ff")

# ------------------------------------------------------------ animation
# keyframes as fractions of DURATION: (u, camera position, focal point, view angle)
SH = np.array([comb_x[0], shank_y[3], comb_top[0]])
KEYS = [
    (0.00, (260, -260, 170), (0, 0, -40), 30),
    (0.18, (120, -95, 85), (22, 0, -5), 30),
    (0.36, (62, -18, 32), (38, 14, -5), 30),
    (0.52, (24, -26, 26), (3, 2, -1), 30),
    (0.68, (8.0, -12.0, 5.0), (1.0, 0, -2.5), 30),
    (0.84, SH + (-1.1, -1.4, 0.3), SH + (0, 0, -2.2), 30),
    (0.90, PULSE_SITE + (-0.45, -0.55, 0.18), PULSE_SITE, 30),
    (1.00, PULSE_SITE + (-0.40, -0.48, 0.16), PULSE_SITE, 30),
]
CAPTIONS = [
    (0.00, "Fully implanted system: Ti package and coil on the skull, arrays in the hand area"),
    (0.20, "Titanium package: S1 stim/record ASIC and M1 decoder chip; coil sits outside the Ti case"),
    (0.42, "Ribbons leave the package and enter through the craniotomy"),
    (0.58, "S1 (area 1 + 3b): 64 polyimide shanks, 800 um pitch, 5.6 mm footprint  |  M1: Utah array"),
    (0.76, "Each shank: 10 x 50 um, 4 mm long, 4 SIROF sites from area 1 down to area 3b"),
    (0.92, "ICMS: cathodic-first biphasic, 200 us/phase, 30 uA"),
]


def ramp(keys, t):
    """Piecewise-linear schedule: keys = [(u, value), ...]."""
    us, vs = zip(*keys)
    return float(np.interp(t, us, vs))


OPACITY = {
    "skin":      [(0, 0.45), (0.12, 0.45), (0.2, 0.0), (1, 0.0)],
    "skull":     [(0, 1.0), (0.55, 1.0), (0.66, 0.15), (1, 0.0)],
    "skull_in":  [(0, 1.0), (0.55, 1.0), (0.66, 0.0), (1, 0.0)],
    "pkg_case":  [(0, 1.0), (0.26, 1.0), (0.33, 0.18), (0.45, 0.18), (0.5, 1.0), (1, 1.0)],
    "cortex":    [(0, 1.0), (0.6, 1.0), (0.7, 0.35), (1, 0.3)],
    "brain":     [(0, 1.0), (0.6, 1.0), (0.7, 0.35), (1, 0.3)],
}
LABEL_WIN = {   # visible between u0 and u1
    "L_pkg": (0.08, 0.30), "L_coil": (0.10, 0.30), "L_asic": (0.30, 0.46),
    "L_s1": (0.58, 0.76), "L_m1": (0.58, 0.76), "L_3b": (0.78, 0.88), "L_a1": (0.78, 0.88),
}


def smooth(s):
    return s * s * (3 - 2 * s)


def camera_at(u):
    for (u0, P0, F0, a0), (u1, P1, F1, a1) in zip(KEYS[:-1], KEYS[1:]):
        if u <= u1:
            s = smooth((u - u0) / (u1 - u0))
            P0, F0, P1, F1 = map(np.asarray, (P0, F0, P1, F1))
            F = F0 + (F1 - F0) * s
            d0, d1 = np.linalg.norm(P0 - F0), np.linalg.norm(P1 - F1)
            v = (P0 - F0) / d0 * (1 - s) + (P1 - F1) / d1 * s
            v /= np.linalg.norm(v)
            d = d0 * (d1 / d0) ** s            # geometric zoom: smooth across scales
            return F + v * d, F, a0 + (a1 - a0) * s
    return np.asarray(KEYS[-1][1]), np.asarray(KEYS[-1][2]), KEYS[-1][3]


def set_frame(u):
    pos, foc, ang = camera_at(u)
    cam = p.camera
    cam.position, cam.focal_point, cam.up = pos, foc, (0, 0, 1)
    cam.view_angle = ang
    d = np.linalg.norm(pos - foc)
    cam.clipping_range = (d * 0.01, d * 40)
    for name, keys in OPACITY.items():
        A[name].GetProperty().SetOpacity(ramp(keys, u))
        A[name].SetVisibility(bool(ramp(keys, u) > 0.01))
    for name, (u0, u1) in LABEL_WIN.items():
        if name in A:
            A[name].SetVisibility(u0 <= u <= u1)
    txt = [c for (uc, c) in CAPTIONS if u >= uc][-1]
    caption.SetText(0, txt)
    # pulse: two biphasic bursts in the last 12 %
    g = 0.0
    if u > 0.90:
        ph = ((u - 0.90) / 0.10 * 3) % 1
        g = np.exp(-((ph - 0.3) / 0.12) ** 2)
    A["glow"].GetProperty().SetOpacity(0.55 * g)
    A["glow"].SetVisibility(bool(g > 0.02))
    sc = 0.05 + 0.25 * g
    A["glow"].SetScale(sc, sc, sc)
    A["glow"].SetOrigin(*PULSE_SITE)


if args.frames:
    for t in [float(x) for x in args.frames.split(",")]:
        set_frame(t / DURATION)
        p.render()
        p.screenshot(f"frame_{t:05.2f}.png")
    print("frames written")
else:
    p.open_movie(args.out, framerate=FPS, quality=8)
    n = int(DURATION * FPS)
    for i in range(n):
        set_frame(i / (n - 1))
        p.write_frame()
        if i % 24 == 0:
            print(f"{i}/{n}", flush=True)
    p.close()
    print("movie written:", args.out)
