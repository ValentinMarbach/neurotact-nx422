"""NeuroTact closed loop, 3D animation (PyVista -> MP4).

Intent in M1 (Utah) -> M1 chip decodes -> wireless out (~3 kb/s) -> relay computer
-> UR arm + PSYONIC Ability Hand grasps a ball -> thumb/index pressure sensors
-> touch data back (~24 kb/s) -> S1 chip encoder -> ICMS on the S1 shanks.

Units: mm. x = anterior(-)/posterior(+) of the head (the person faces -x),
y = lateral, z = up. Head top at z ~ 12, central sulcus along y at x = 0.

Sources (neurotact/DECISIONS.md, 00_admin/team-docs/NeuroTact_our_choices_and_why.pdf):
  D-002/D-004 shanks, sites   D-005 ICMS pulse   D-008 ~27 kb/s (3 out, 24 in)
  D-009 LFP gate + NN on M1 chip   D-010 UR arm + Ability Hand + relay computer
  D-011 Ti package + coil   D-012 8 combs   C1 pitch 800 um   C2 M1 included
Positions of the package, coil, relay and robot are illustrative.

Usage: python3 neurotact_loop.py [--draft] [--out f.mp4] [--frames t1,t2,...]
"""
import argparse
import numpy as np
import pyvista as pv

PITCH = 0.8
N_COMB, N_SHANK = 8, 8
SHANK_W, SHANK_T, SHANK_L = 0.050, 0.010, 4.0
SITE_DEPTHS = (0.8, 1.7, 2.7, 3.7)
SITE_W, SITE_H = 0.030, 0.033
S1_X0 = 1.6

ap = argparse.ArgumentParser()
ap.add_argument("--draft", action="store_true")
ap.add_argument("--out", default="neurotact_loop.mp4")
ap.add_argument("--frames", default="")
args = ap.parse_args()
W, H = (1280, 720) if args.draft else (1920, 1080)
FPS = 24
DURATION = 32.0 if args.draft else 60.0   # V3: pace x0.75 (was 24 / 45 s)

# ================================================================ helpers
HEAD_C = np.array([0.0, 0.0, -60.0])
R_SKIN = np.array([75.0, 95.0, 72.0])
R_SKULL_OUT = np.array([70.0, 90.0, 67.0])
R_SKULL_IN = np.array([64.0, 84.0, 61.0])
R_BRAIN = np.array([63.0, 83.0, 60.0])


def ell_z(x, y, R):
    s = 1 - (x / R[0]) ** 2 - (y / R[1]) ** 2
    return HEAD_C[2] + R[2] * np.sqrt(np.clip(s, 0, None))


def ell_normal(x, y, R):
    z = ell_z(x, y, R) - HEAD_C[2]
    n = np.array([x / R[0] ** 2, y / R[1] ** 2, z / R[2] ** 2])
    return n / np.linalg.norm(n)


def sulcus(x, y):
    fade = np.exp(-(np.clip(np.abs(y) - 14, 0, None) / 4) ** 2)
    return -10.0 * np.exp(-(x / 1.0) ** 2) * fade


def cortex_z(x, y):
    return ell_z(x, y, R_BRAIN) + sulcus(x, y)


def frame_on(normal):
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


def ellipsoid(R, res=160, c=HEAD_C):
    return pv.ParametricEllipsoid(*R, u_res=res, v_res=res, w_res=res).translate(c, inplace=False)


def capsule(a, b, r, res=24):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    cyl = pv.Cylinder(center=(a + b) / 2, direction=d / L, radius=r, height=L, resolution=res)
    return merge([cyl, pv.Sphere(r, a, theta_resolution=res, phi_resolution=res),
                  pv.Sphere(r, b, theta_resolution=res, phi_resolution=res)])


def bezier(p0, p1, p2, n=120):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


def resample(pts):
    """Return (points, cumulative arc length normalised to [0,1])."""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    return pts, s / s[-1]


def along(path, s):
    pts, cs = path
    s = np.clip(s, 0, 1)
    return np.array([np.interp(s, cs, pts[:, k]) for k in range(3)])


def smooth(s):
    s = np.clip(s, 0, 1)
    return s * s * (3 - 2 * s)


def ramp(keys, t):
    us, vs = zip(*keys)
    return float(np.interp(t, us, vs))


# ================================================================ scene
p = pv.Plotter(off_screen=True, window_size=(W, H))
p.set_background("#0d1117", top="#26303d")
p.enable_anti_aliasing("ssaa")
p.enable_depth_peeling(number_of_peels=6)
A = {}


def add(name, mesh, **kw):
    kw.setdefault("smooth_shading", True)
    A[name] = p.add_mesh(mesh, name=name, **kw)
    return A[name]


# ---------------------------------------------------------------- person
SKIN = "#e0ac8f"
BODY = "#7d8fa3"
add("skin", merge([ellipsoid(R_SKIN),
                   ellipsoid((16, 10, 22), 40, (-76, 0, -85)),          # nose
                   ellipsoid((10, 6, 22), 40, (0, 96, -70)),            # ears
                   ellipsoid((10, 6, 22), 40, (0, -96, -70))]),
    color=SKIN, opacity=0.6, specular=0.2)
body = [pv.Cylinder(center=(0, 0, -160), direction=(0, 0, 1), radius=45, height=110),
        ellipsoid((95, 170, 200), 60, (30, 0, -350)),
        ellipsoid((110, 160, 80), 60, (20, 0, -540))]
for sy in (-1, 1):
    body += [capsule((0, sy * 90, -550), (-420, sy * 95, -550), 65),
             capsule((-420, sy * 95, -550), (-440, sy * 95, -960), 50),
             capsule((20, sy * 185, -230), (-10, sy * 205, -470), 45),
             capsule((-10, sy * 205, -470), (-260, sy * 140, -490), 40)]
add("body", merge(body), color=BODY, specular=0.2)
add("chair", merge([box((10, 0, -605), (460, 460, 40)), box((140, 0, -360), (40, 420, 460)),
                    box((10, 0, -800), (60, 60, 370))]), color="#3a3f47")
add("floor", pv.Plane(center=(-500, 0, -1000), i_size=4000, j_size=4000), color="#1c2028",
    smooth_shading=False)

# ---------------------------------------------------------------- head layers
CRANI_R = 12.0


def holed(R):
    s = ellipsoid(R, 220)
    r = np.hypot(s.points[:, 0], s.points[:, 1] / 1.3)
    s["r"] = np.where(s.points[:, 2] > -40, r, 99)
    return s.clip_scalar("r", value=CRANI_R, invert=False)


add("skull", holed(R_SKULL_OUT), color="#ece4d0", specular=0.15)
add("skull_in", holed(R_SKULL_IN), color="#d8ccb0")
brain = ellipsoid(R_BRAIN, 200)
cap = (np.abs(brain.points[:, 0]) < 24.5) & (np.abs(brain.points[:, 1]) < 24.5) & (brain.points[:, 2] > -30)
brain["keep"] = (~cap).astype(float)
add("brain", brain.clip_scalar("keep", value=0.5, invert=False), color="#d99a96", specular=0.1)

gx = np.linspace(-25, 25, 501)
X, Y = np.meshgrid(gx, gx, indexing="ij")
patch = pv.StructuredGrid(X, Y, cortex_z(X, Y)).extract_surface(algorithm="dataset_surface").triangulate()
xs = patch.points[:, 0]
inband = (np.abs(patch.points[:, 1]) < 10)[:, None]
w_m1 = np.clip((-xs - 0.5) / 2, 0, 1)[:, None] * inband
w_s1 = np.clip((xs - 0.5) / 2, 0, 1)[:, None] * inband
base = np.array([0.85, 0.60, 0.59])
rgb = base * (1 - 0.6 * w_m1 - 0.6 * w_s1) + 0.6 * w_m1 * np.array([0.80, 0.55, 0.66]) \
    + 0.6 * w_s1 * np.array([0.88, 0.66, 0.55])
patch["rgb"] = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
add("cortex", patch, scalars="rgb", rgb=True, specular=0.15)

# ---------------------------------------------------------------- S1 array
shanks, backbones, sites, site_pts = [], [], [], []
comb_x = S1_X0 + PITCH * np.arange(N_COMB)
shank_y = PITCH * (np.arange(N_SHANK) - (N_SHANK - 1) / 2)
comb_top = []
for ci, cx in enumerate(comb_x):
    zt = float(cortex_z(cx, 0.0)) + 0.02
    comb_top.append(zt)
    backbones.append(box((cx, 0.0, zt + 0.01), (0.30, PITCH * N_SHANK + 0.3, 0.02)))
    for si, sy in enumerate(shank_y):
        shanks.append(box((cx, sy, zt - SHANK_L / 2), (SHANK_T, SHANK_W, SHANK_L)))
        shanks.append(pv.Cone(center=(cx, sy, zt - SHANK_L - 0.04), direction=(0, 0, -1),
                              height=0.08, radius=SHANK_W / 2, resolution=12))
        for d in SITE_DEPTHS:
            c = (cx - SHANK_T / 2 - 0.001, sy, zt - d)
            sites.append(box(c, (0.003, SITE_W, SITE_H)))
            site_pts.append((ci, si, d, c))
add("shanks", merge(shanks), color="#c9a227", opacity=0.85, specular=0.5)
add("backbones", merge(backbones), color="#b8860b", opacity=0.9)
add("sites", merge(sites), color="#3b4a6b", specular=0.9, specular_power=40)

# sites stimulated for this grasp: thumb half (combs 0-3) and index half (combs 4-7), 2 deep sites
STIM = np.array([c for (ci, si, d, c) in site_pts if si in (2, 3, 4, 5) and d >= 2.7])

# ---------------------------------------------------------------- M1 Utah
ux = -5.2
uz = float(cortex_z(ux, 0)) + 0.1
needles, tips = [], []
for i in range(10):
    for j in range(10):
        nx_, ny_ = ux + 0.4 * (i - 4.5), 0.4 * (j - 4.5)
        needles.append(pv.Cone(center=(nx_, ny_, uz - 0.75), direction=(0, 0, -1),
                               height=1.5, radius=0.04, resolution=10))
        tips.append((nx_, ny_, uz - 1.45))
TIPS = np.array(tips)
add("utah_base", box((ux, 0, uz + 0.1), (4.0, 4.0, 0.2)), color="#6f7782", specular=0.6)
add("utah_needles", merge(needles), color="#9aa3ad", specular=0.7)

# ---------------------------------------------------------------- package + coil
PKG_XY = (38.0, 16.0)
pn = ell_normal(*PKG_XY, R_SKULL_OUT)
PKG_O = np.array([PKG_XY[0], PKG_XY[1], float(ell_z(*PKG_XY, R_SKULL_OUT))]) + 1.0 * pn
PKG_R = frame_on(pn)
case = pv.ParametricSuperEllipsoid(xradius=13, yradius=10, zradius=2.6, n1=0.25, n2=0.25,
                                   u_res=80, v_res=80, w_res=80)
add("pkg_case", place(case, PKG_O, PKG_R), color="#8c939c", specular=0.8, specular_power=30)
add("pkg_pcb", place(box((0, 0, -0.9), (22, 16, 0.6)), PKG_O, PKG_R), color="#1f6b3a")
ASIC_S1 = PKG_O + PKG_R @ np.array([-4.5, 0, -0.35])
ASIC_M1 = PKG_O + PKG_R @ np.array([4.5, 1.5, -0.35])
add("asic_s1", place(box((-4.5, 0, -0.35), (5, 5, 0.5)), PKG_O, PKG_R), color="#202326", specular=0.6)
add("asic_m1", place(box((4.5, 1.5, -0.35), (4, 4, 0.5)), PKG_O, PKG_R), color="#2b2f33", specular=0.6)
add("pkg_caps", place(merge([box((x, y, -0.45), (0.8, 0.4, 0.4)) for x in (2, 3, 7, 8) for y in (-4, -5)]),
                      PKG_O, PKG_R), color="#b08b5a")

COIL_XY = (36.0, -22.0)
cn = ell_normal(*COIL_XY, R_SKULL_OUT)
COIL_O = np.array([COIL_XY[0], COIL_XY[1], float(ell_z(*COIL_XY, R_SKULL_OUT))]) + 0.8 * cn
add("coil", place(pv.ParametricTorus(ringradius=11, crosssectionradius=0.6), COIL_O, frame_on(cn)),
    color="#c46a2b", specular=0.9, specular_power=50)
add("coil_sil", place(pv.Cylinder(radius=12.5, height=1.6, direction=(0, 0, 1), resolution=80),
                      COIL_O, frame_on(cn)), color="#cfe8f0", opacity=0.25)


def over_skull(x, y, lift=0.6):
    return np.array([x, y, float(ell_z(x, y, R_SKULL_OUT)) + lift])


LEAD = pv.Spline(np.array([COIL_O + np.array([0, 11, 0.3]), over_skull(37, -2), over_skull(36, 6)]), 60)
add("coil_lead", LEAD.tube(radius=0.35), color="#c46a2b")

# ribbons
merge_pt = np.array([8.0, 5.0, 9.0])
ribbons, comb_paths = [], []
for k, (cx, zt) in enumerate(zip(comb_x, comb_top)):
    yend = PITCH * N_SHANK / 2 + 0.15
    pts = np.array([[cx, yend, zt + 0.01], [cx, yend + 1.2, zt + 0.6], [cx, 4.8, 4.0],
                    [merge_pt[0] - 0.1 * (k - 3.5), merge_pt[1], merge_pt[2] - 0.05 * k]])
    sp = pv.Spline(pts, 80)
    comb_paths.append(sp.points[::-1])
    ribbons.append(sp.ribbon(width=0.12, normal=(1, 0, 0)))
TRUNK = pv.Spline(np.array([merge_pt, [14, 9, 9.5], over_skull(22, 13, 0.8), over_skull(30, 15, 0.8),
                            PKG_O - 12.5 * PKG_R[:, 0]]), 200)
ribbons.append(TRUNK.ribbon(width=1.0, normal=(0, 0, 1)))
add("ribbons", merge(ribbons), color="#d4a017", specular=0.5)
WIRE = pv.Spline(np.array([[ux, 2.1, uz + 0.1], [ux, 3.5, uz + 1.5], [-4, 6, 6], [2, 10, 9.5],
                           [14, 12, 9.8], over_skull(24, 18, 1.2),
                           PKG_O - 12.5 * PKG_R[:, 0] + 3 * PKG_R[:, 1]]), 200)
add("m1_wire", WIRE.tube(radius=0.25), color="#e6c35c", specular=0.8)

# ---------------------------------------------------------------- table, relay, ball
TABLE_Z = -440.0
add("table", merge([box((-750, 0, TABLE_Z - 15), (800, 1000, 30))] +
                   [pv.Cylinder(center=(x, y, (TABLE_Z - 30 - 1000) / 2), direction=(0, 0, 1),
                                radius=20, height=TABLE_Z - 30 + 1000)
                    for x in (-380, -1120) for y in (-470, 470)]), color="#8a6a4a", specular=0.1)
RELAY = np.array([-450.0, 420.0, TABLE_Z + 30])
add("relay", box(RELAY, (180, 120, 60)), color="#2a2e35", specular=0.4)
add("relay_led", box(RELAY + (-91, 0, 10), (2, 60, 8)), color="#5ee7ff", ambient=1.0, diffuse=0.0)
ANT = RELAY + np.array([-40, 30, 30])
ANT_TOP = ANT + np.array([0, 0, 110])
add("antenna", pv.Cylinder(center=(ANT + ANT_TOP) / 2, direction=(0, 0, 1), radius=5, height=110),
    color="#202020")

ROBOT_B = np.array([-800.0, 250.0, TABLE_Z])
CABLE = bezier(RELAY + (-90, -20, -25), np.array([-640, 340, TABLE_Z + 3]), ROBOT_B + (60, 0, 3), 80)
add("cable", pv.Spline(CABLE, 80).tube(radius=5), color="#111111")

BALL_R = 30.0
BALL0 = np.array([-560.0, -40.0, TABLE_Z + BALL_R])

# ---------------------------------------------------------------- UR5e (DH, mm)
DH_A = np.array([0, -425.0, -392.2, 0, 0, 0])
DH_D = np.array([162.5, 0, 0, 133.3, 99.7, 99.6])
DH_AL = np.array([np.pi / 2, 0, 0, np.pi / 2, -np.pi / 2, 0])


def fk(q):
    T = np.eye(4)
    T[:3, 3] = ROBOT_B
    Ts = [T.copy()]
    for i in range(6):
        ct, st = np.cos(q[i]), np.sin(q[i])
        ca, sa = np.cos(DH_AL[i]), np.sin(DH_AL[i])
        Ai = np.array([[ct, -st * ca, st * sa, DH_A[i] * ct],
                       [st, ct * ca, -ct * sa, DH_A[i] * st],
                       [0, sa, ca, DH_D[i]],
                       [0, 0, 0, 1]])
        T = T @ Ai
        Ts.append(T.copy())
    return Ts


R_DOWN = np.column_stack([[1, 0, 0], [0, -1, 0], [0, 0, -1]]).astype(float)
PINCH = np.array([0.0, 22.0, 175.0])      # pinch point in the flange frame


def ik(p_pinch, q0, iters=400):
    target_p = p_pinch - R_DOWN @ PINCH
    q = np.array(q0, float)
    for _ in range(iters):
        T = fk(q)[-1]
        ep = (target_p - T[:3, 3]) / 1000
        R = T[:3, :3]
        eo = 0.5 * sum(np.cross(R[:, k], R_DOWN[:, k]) for k in range(3))
        e = np.concatenate([ep, eo])
        if np.linalg.norm(e) < 1e-7:
            break
        J = np.zeros((6, 6))
        for k in range(6):
            dq = q.copy()
            dq[k] += 1e-6
            T2 = fk(dq)[-1]
            J[:3, k] = (T2[:3, 3] - T[:3, 3]) / 1000 / 1e-6
            R2 = T2[:3, :3]
            J[3:, k] = -(0.5 * sum(np.cross(R2[:, m], R_DOWN[:, m]) for m in range(3)) - eo) / 1e-6
        lam = 1e-3
        q += J.T @ np.linalg.solve(J @ J.T + lam * np.eye(6), e)
    return q, np.linalg.norm(ep) * 1000


Q_HOME0 = np.array([0.0, -np.pi / 2, np.pi / 2, -np.pi / 2, -np.pi / 2, 0.0])
P_HOME = np.array([-680.0, 120.0, -170.0])
P_PRE = BALL0 + np.array([0, 0, 90.0])
P_LIFT = BALL0 + np.array([-30, 30, 170.0])
q_home, e1 = ik(P_HOME, Q_HOME0)
q_pre, e2 = ik(P_PRE, q_home)
q_grasp, e3 = ik(BALL0, q_pre)
q_lift, e4 = ik(P_LIFT, q_grasp)
print(f"IK errors (mm): home {e1:.2f} pre {e2:.2f} grasp {e3:.2f} lift {e4:.2f}")

# ================================================================ timeline (fractions of DURATION)
STAGES = [  # (u0, u1, HUD label, title, technical lines)
    (0.05, 0.15, "Intent in M1", "Movement intent in M1",
     ["Utah array: 10 x 10 = 100 electrodes, 1.5 mm long, 400 \u00b5m pitch",
      "Records spikes + LFP from the hand area of M1"]),
    (0.15, 0.23, "Decode on M1 chip", "Decoding on the M1 chip",
     ["LFP power-threshold gate wakes the decoder only when needed",
      "Shallow neural network -> 3D hand speed + thumb-index opening",
      "MiBMI-class decoder ~0.9 mW, implant budget < 15 mW"]),
    (0.23, 0.32, "Commands out", "Commands out, wireless ~3 kb/s",
     ["Only decoded commands leave the body: ~3 kb/s instead of ~58 Mb/s raw",
      "Through the skin to the relay computer outside the body"]),
    (0.32, 0.50, "Robot arm + hand", "Relay -> UR arm + PSYONIC Ability Hand",
     ["Arm: decoded hand speed -> UR real-time speed command",
      "Hand: thumb-index opening -> Ability Hand pinch (open API)"]),
    (0.50, 0.62, "Pressure sensors", "Touch: fingertip pressure sensors",
     ["Ability Hand pressure sensors on thumb + index",
      "Measure force, contact onset and release"]),
    (0.62, 0.74, "Touch data in", "Touch data in, wireless ~24 kb/s",
     ["Relay -> skin -> implant: ~24 kb/s of touch data",
      "Whole link ~27 kb/s (3 out + 24 in)"]),
    (0.74, 0.85, "Encoder on S1 chip", "Touch encoder on the S1 chip",
     ["Biomimetic rule: I = a\u00b7force + b\u00b7onset + c\u00b7release (fitted on TouchSim)",
      "Daily recalibration from evoked responses; charge limits in hardware"]),
    (0.85, 1.01, "ICMS in S1", "ICMS in S1 -> touch felt on thumb + index",
     ["Cathodic-first biphasic, 200 \u00b5s/phase, 30 \u00b5A (hardware cap 40 \u00b5A)",
      "8 nC/phase on 1000 \u00b5m\u00b2 SIROF sites, Shannon k = 0.81 < 1.85",
      "64 current drivers -> 256 sites in area 1 + 3b"]),
]
INTRO = "NeuroTact: closed loop from movement intent to touch feedback"

# robot / hand schedule
U_MOVE = (0.33, 0.44)
U_DOWN = (0.44, 0.50)
U_CLOSE = (0.50, 0.58)
U_LIFT = (0.63, 0.73)
G_CONTACT = 0.78         # closing fraction at which the pads touch the ball
F_MAX = 2.5              # N


def robot_q(u):
    if u < U_MOVE[0]:
        return q_home
    if u < U_MOVE[1]:
        s = smooth((u - U_MOVE[0]) / (U_MOVE[1] - U_MOVE[0]))
        return q_home + (q_pre - q_home) * s
    if u < U_DOWN[1]:
        s = smooth((u - U_DOWN[0]) / (U_DOWN[1] - U_DOWN[0]))
        return q_pre + (q_grasp - q_pre) * s
    if u < U_LIFT[0]:
        return q_grasp
    s = smooth((u - U_LIFT[0]) / (U_LIFT[1] - U_LIFT[0]))
    return q_grasp + (q_lift - q_grasp) * s


def grip(u):
    return smooth((u - U_CLOSE[0]) / (U_CLOSE[1] - U_CLOSE[0]))


def force(u):
    g = grip(u)
    return F_MAX * np.clip((g - G_CONTACT) / (1 - G_CONTACT), 0, 1)


# ================================================================ robot + hand meshes (rebuilt per frame)
def hand_meshes(T6, g):
    R, o = T6[:3, :3], T6[:3, 3]

    def W(v):
        return o + R @ np.asarray(v, float)

    palm = [pv.Cylinder(center=W((0, 0, 15)), direction=R[:, 2], radius=38, height=30, resolution=40)]
    pb = box((0, 15, 80), (90, 34, 100))
    palm.append(place(pb, o, R))
    P = PINCH
    closed_i, closed_t = P + (-BALL_R - 6, 0, 0), P + (BALL_R + 6, 0, 0)
    open_i, open_t = P + (-72, 0, -5), P + (72, 0, -20)
    ti = open_i + (closed_i - open_i) * min(g / G_CONTACT, 1)
    tt = open_t + (closed_t - open_t) * min(g / G_CONTACT, 1)
    fingers = []
    base_i, base_t = np.array([-32, 22, 128]), np.array([45, 22, 70])
    for b, t, bulge in ((base_i, ti, (-22, 0, 10)), (base_t, tt, (25, 0, -5))):
        mid = (b + t) / 2 + np.array(bulge)
        sp = pv.Spline(np.array([W(b), W(mid), W(t)]), 30)
        fingers.append(sp.tube(radius=9, n_sides=16))
        fingers.append(pv.Sphere(radius=9, center=W(t)))
    for yy in (-12, 5):                       # middle, ring, little: curled
        for xx in (-12, 8, 26):
            pass
    for xx in (-10, 12, 32):
        sp = pv.Spline(np.array([W((xx, 22, 128)), W((xx, 30, 158)), W((xx, 10, 170))]), 20)
        fingers.append(sp.tube(radius=8, n_sides=14))
    pads = [pv.Sphere(radius=7, center=W(ti + (6, 0, 0))), pv.Sphere(radius=7, center=W(tt + (-6, 0, 0)))]
    return merge(palm), merge(fingers), merge(pads), W(ti), W(tt), W(P)


def robot_mesh(Ts):
    parts = [pv.Cylinder(center=ROBOT_B + (0, 0, 40), direction=(0, 0, 1), radius=75, height=80, resolution=48)]
    joints = []
    O = [T[:3, 3] for T in Ts]
    for i in range(6):
        z = Ts[i][:3, 2]
        r = 60 if i < 3 else 45
        joints.append(pv.Cylinder(center=O[i] if i else O[0] + z * 120, direction=z, radius=r,
                                  height=2.4 * r, resolution=40))
    links = [capsule(O[1], O[2], 42), capsule(O[2], O[3], 35), capsule(O[0] + (0, 0, 80), O[1], 55)]
    links += [capsule(O[3], O[4], 32), capsule(O[4], O[5], 32), capsule(O[5], O[6], 30)]
    return merge(parts + links), merge(joints)


# ================================================================ data packets
def path_from(pts):
    return resample(np.asarray(pts, float))


ARC_OUT = bezier(PKG_O + 6 * pn, (PKG_O + ANT_TOP) / 2 + np.array([0, 0, 380]), ANT_TOP)
ARC_IN = bezier(ANT_TOP, (COIL_O + ANT_TOP) / 2 + np.array([0, 0, 420]), COIL_O + 6 * cn)
OUT_SEGS = [   # (path, u0, u1)
    (path_from(np.vstack([TIPS[45], [ux, 0, uz + 0.2], WIRE.points])), 0.09, 0.18),
    (path_from([WIRE.points[-1], ASIC_M1, PKG_O + 6 * pn]), 0.18, 0.22),
    (path_from(np.vstack([ARC_OUT, RELAY + (-60, 0, 0)])), 0.22, 0.30),
    (path_from(np.vstack([RELAY + (-60, 0, 0), CABLE])), 0.30, 0.34),
]
STATIC_IN = [
    (path_from(np.vstack([CABLE[::-1], RELAY + (-60, 0, 0), ANT_TOP])), 0.645, 0.67),
    (path_from(np.vstack([ARC_IN, COIL_O])), 0.67, 0.74),
    (path_from(np.vstack([COIL_O, LEAD.points, ASIC_S1])), 0.74, 0.80),
    (path_from(np.vstack([ASIC_S1, TRUNK.points[::-1], comb_paths[0], STIM[3]])), 0.80, 0.87),
]


def packet_positions(segs, u, n=18, gap=0.002):
    out = []
    for k in range(n):
        t = u - k * gap
        for path, u0, u1 in segs:
            if u0 <= t <= u1:
                out.append(along(path, (t - u0) / (u1 - u0)))
                break
    return np.array(out)


# ================================================================ labels, HUD
def label(name, pt, text):
    A[name] = p.add_point_labels(np.array([pt]), [text], font_size=18, text_color="white",
                                 shape_color="#1b2430", shape_opacity=0.75, point_size=0,
                                 always_visible=True, name=name, show_points=False)


label("L_m1", (ux, -2.8, uz + 0.5), "M1: Utah array (100 electrodes)")
label("L_m1chip", ASIC_M1 + 3 * pn, "M1 decoder chip")
label("L_s1chip", ASIC_S1 + 3 * pn, "S1 chip: encoder + 64 current drivers")
label("L_coil", COIL_O + 3 * cn, "Receiving coil")
label("L_relay", RELAY + (0, 0, 60), "Relay computer")
label("L_robot", ROBOT_B + (0, -60, 650), "UR arm + PSYONIC Ability Hand")
label("L_s1", (comb_x.mean(), -4.6, comb_top[-1] + 0.4), "S1: 64 PI shanks, 256 sites")
LABEL_WIN = {"L_m1": (0.11, 0.15), "L_m1chip": (0.16, 0.23), "L_s1chip": (0.75, 0.84),
             "L_coil": (0.70, 0.76), "L_relay": (0.25, 0.32), "L_robot": (0.25, 0.40),
             "L_s1": (0.87, 1.01)}

K = H / 720.0                       # font scale for 1080p


def text_actor(txt, x, y, size, color, bg=None, bold=False):
    a = p.add_text(txt, position=(int(x), int(y)), font_size=int(size * K), color=color)
    tp = a.GetTextProperty()
    tp.SetBold(bold)
    if bg is not None:
        tp.SetBackgroundColor(bg)
        tp.SetBackgroundOpacity(0.78)
        tp.SetFrame(True)
        tp.SetFrameColor((0.37, 0.91, 1.0))
        tp.SetFrameWidth(2)
    return a


p.add_text("NeuroTact", position="upper_left", font_size=int(18 * K), color="#5ee7ff")
intro_txt = text_actor("", 20 * K, 30 * K, 17, "white", bg=(0.06, 0.08, 0.11))
step_title = text_actor("", 20 * K, 150 * K, 17, "#5ee7ff", bg=(0.06, 0.08, 0.11), bold=True)
step_body = text_actor("", 20 * K, 30 * K, 13, "white", bg=(0.06, 0.08, 0.11))
force_txt = text_actor("", W - 440 * K, H - 50 * K, 16, "#ffb347", bg=(0.06, 0.08, 0.11), bold=True)
HUD = []
for i, (_, _, lab, _, _) in enumerate(STAGES):
    HUD.append(text_actor(f"{i + 1}. {lab}", 30 * K, H - (78 + 27 * i) * K, 13, "#6b7685"))
HUD_ARROW = text_actor(">", 4 * K, 0, 13, "#5ee7ff", bold=True)

# ================================================================ camera
WIDE = ((-150, -2300, 700), (-450, 60, -300))
UTAH_V = ((ux - 5.5, -8.0, 3.5), (ux, 0, -1.2))
DIVE = np.array([-0.1, -0.85, 0.53]) / np.linalg.norm([-0.1, -0.85, 0.53])
HEAD_V = (np.array([-5.0, 0, -40]) + DIVE * 650, (-5.0, 0, -40))
SCALP_V = (np.array([ux, 0, 0]) + DIVE * 110, (ux, 0, -2))
BRAIN_V = (np.array([ux, 0, -1.5]) + DIVE * 22, (ux, 0, -1.5))
IMPL2 = np.array([37.0, -3.0, -5.0])          # between coil and package
HEAD2_V = (IMPL2 + DIVE * 650, IMPL2)
IMPL2_V = (IMPL2 + DIVE * 140, IMPL2)
PKG_V = ((62, -18, 32), (38, 14, -5))
ROBOT_V = ((-1080, -900, 260), (-660, 80, -250))
TIPS_V = (BALL0 + (170, -280, 140), BALL0 + (0, 10, 10))
COIL_V = ((70, -60, 40), (38, -6, -5))
S1_V = ((8.5, -12.5, 5.0), (3.0, 0, -2.8))
S1_V2 = ((5.0, -7.5, 1.0), (3.0, 0, -3.2))
KEYS = [
    (0.00, *WIDE, 30), (0.015, *WIDE, 30),
    (0.05, *HEAD_V, 30), (0.08, *SCALP_V, 30), (0.105, *BRAIN_V, 30),
    (0.12, *UTAH_V, 30), (0.145, *UTAH_V, 30),
    (0.17, *PKG_V, 30), (0.215, *PKG_V, 30),
    (0.27, *WIDE, 30), (0.31, *WIDE, 30),
    (0.37, *ROBOT_V, 30), (0.47, *ROBOT_V, 30),
    (0.52, *TIPS_V, 30), (0.60, *TIPS_V, 30),
    (0.65, *WIDE, 30), (0.69, *WIDE, 30),
    (0.705, *HEAD2_V, 30), (0.725, *IMPL2_V, 30), (0.74, *COIL_V, 30), (0.76, *PKG_V, 30), (0.83, *PKG_V, 30),
    (0.88, *S1_V, 30), (0.93, *S1_V, 30), (1.00, *S1_V2, 30),
]


def camera_at(u):
    for (u0, P0, F0, a0), (u1, P1, F1, a1) in zip(KEYS[:-1], KEYS[1:]):
        if u <= u1:
            s = smooth((u - u0) / max(u1 - u0, 1e-9))
            P0, F0, P1, F1 = map(lambda v: np.asarray(v, float), (P0, F0, P1, F1))
            F = F0 + (F1 - F0) * s
            d0, d1 = np.linalg.norm(P0 - F0), np.linalg.norm(P1 - F1)
            v = (P0 - F0) / d0 * (1 - s) + (P1 - F1) / d1 * s
            v /= np.linalg.norm(v)
            return F + v * d0 * (d1 / d0) ** s, F, a0 + (a1 - a0) * s
    return np.asarray(KEYS[-1][1], float), np.asarray(KEYS[-1][2], float), KEYS[-1][3]


# zoomed-in implant views: hide the layers in front
CLOSE = [(0.0, 0), (0.08, 0), (0.10, 1), (0.15, 1), (0.165, 0), (0.85, 0), (0.875, 1), (1.0, 1)]
PKGOPEN = [(0.0, 0), (0.15, 0), (0.175, 1), (0.215, 1), (0.23, 0), (0.74, 0), (0.765, 1), (0.84, 1), (0.86, 0), (1, 0)]
HEADZOOM = [(0.0, 0), (0.05, 0), (0.075, 1), (0.22, 1), (0.25, 0), (0.70, 0), (0.725, 1), (1.0, 1)]


def set_opacities(u):
    c, po, hz = ramp(CLOSE, u), ramp(PKGOPEN, u), ramp(HEADZOOM, u)
    op = {"skin": 0.6 * (1 - hz), "skull": 1 - 0.9 * c, "skull_in": 1 - c,
          "cortex": 1 - 0.65 * c, "brain": 1 - 0.65 * c, "pkg_case": 1 - 0.82 * po}
    for k, v in op.items():
        A[k].GetProperty().SetOpacity(v)
        A[k].SetVisibility(bool(v > 0.01))


rng = np.random.default_rng(3)


def set_frame(u):
    pos, foc, ang = camera_at(u)
    cam = p.camera
    cam.position, cam.focal_point, cam.up = pos, foc, (0, 0, 1)
    cam.view_angle = ang
    d = np.linalg.norm(pos - foc)
    cam.clipping_range = (d * 0.01, d * 60)
    set_opacities(u)

    # robot + hand
    Ts = fk(robot_q(u))
    arm, jts = robot_mesh(Ts)
    g = grip(u)
    palm, fing, pads, ti, tt, pinch = hand_meshes(Ts[-1], g)
    f = force(u)
    p.add_mesh(arm, name="arm", color="#c9d3dc", specular=0.5, smooth_shading=True)
    p.add_mesh(jts, name="joints", color="#3f6e9c", specular=0.6, smooth_shading=True)
    p.add_mesh(palm, name="palm", color="#2b2d31", specular=0.4, smooth_shading=True)
    p.add_mesh(fing, name="fingers", color="#3a3d42", specular=0.4, smooth_shading=True)
    fc = np.array([0.45, 0.47, 0.5]) + (np.array([1.0, 0.25, 0.15]) - [0.45, 0.47, 0.5]) * f / F_MAX
    p.add_mesh(pads, name="pads", color=fc, ambient=0.3 + 0.6 * f / F_MAX, smooth_shading=True)
    ball_c = BALL0 if u < U_LIFT[0] else pinch
    sq = 1 - 0.06 * f / F_MAX
    ball = pv.ParametricEllipsoid(BALL_R * sq, BALL_R, BALL_R).translate(ball_c, inplace=False)
    p.add_mesh(ball, name="ball", color="#e8505b", specular=0.3, smooth_shading=True)

    # M1 spikes
    if 0.09 <= u <= 0.17:
        on = TIPS[rng.random(len(TIPS)) < 0.36]
        p.add_points(on, name="spikes", color="#b6ff5e", point_size=int(20 * K), render_points_as_spheres=True,
                     lighting=False)
    else:
        p.remove_actor("spikes")

    # packets
    po = packet_positions(OUT_SEGS, u)
    O = [T[:3, 3] for T in Ts]
    fing_path = path_from(np.vstack([ti, O[6], O[5], O[4], O[3], O[2], O[1], O[0], ROBOT_B + (60, 0, 3)]))
    pi_ = packet_positions([(fing_path, 0.585, 0.645)] + STATIC_IN, u)
    for name, pts, col in (("pk_out", po, "#b6ff5e"), ("pk_in", pi_, "#ffb347")):
        if len(pts):
            p.add_points(pts, name=name, color=col, point_size=int(28 * K), render_points_as_spheres=True, lighting=False)
        else:
            p.remove_actor(name)
    # wireless arcs while in use
    for name, arc, (a0, a1), col in (("arc_out", ARC_OUT, (0.21, 0.31), "#b6ff5e"),
                                     ("arc_in", ARC_IN, (0.66, 0.75), "#ffb347")):
        if a0 <= u <= a1:
            p.add_mesh(pv.Spline(arc, 120), name=name, color=col, line_width=2, opacity=0.5, lighting=False)
        else:
            p.remove_actor(name)

    # ICMS glow on S1 sites (biphasic bursts, amplitude ~ force)
    if u >= 0.86:
        ph = ((u - 0.86) / 0.14 * 5) % 1
        gl = (0.25 + 0.75 * np.exp(-((ph - 0.25) / 0.15) ** 2)) * max(f, 0.6 * F_MAX) / F_MAX
        p.add_points(STIM, name="glow", color="#5ee7ff", point_size=int((10 + 26 * gl) * K), opacity=1.0,
                     render_points_as_spheres=True, lighting=False)
    else:
        p.remove_actor("glow")

    # labels, HUD, captions
    for name, (u0, u1) in LABEL_WIN.items():
        A[name].SetVisibility(bool(u0 <= u <= u1))
    cur = None
    for i, (u0, u1, _, title_, lines) in enumerate(STAGES):
        tp = HUD[i].GetTextProperty()
        if u0 <= u < u1:
            cur = (i, title_, lines)
            tp.SetColor((0.37, 0.91, 1.0)); tp.SetBold(True)
            tp.SetBackgroundColor((0.06, 0.08, 0.11)); tp.SetBackgroundOpacity(0.8)
            HUD_ARROW.SetPosition(10 * K, H - (78 + 27 * i) * K)
        else:
            tp.SetColor((0.78, 0.80, 0.84) if u >= u1 else (0.42, 0.46, 0.52))
            tp.SetBold(False); tp.SetBackgroundOpacity(0.0)
    HUD_ARROW.SetVisibility(cur is not None)
    if cur is None:
        intro_txt.SetInput(" " + INTRO + " ")
        step_title.SetInput(""); step_body.SetInput("")
        intro_txt.SetVisibility(True); step_body.SetVisibility(False)
    else:
        i, title_, lines = cur
        intro_txt.SetVisibility(False); step_body.SetVisibility(True)
        step_body.SetInput("\n".join(" " + l + " " for l in lines))
        step_title.SetInput(f" STEP {i + 1} / {len(STAGES)}   {title_} ")
        step_title.SetPosition(20 * K, (30 + 24 * len(lines) + 22) * K)
    force_txt.SetInput(f" Thumb {f:.1f} N   Index {f * 0.95:.1f} N " if u >= U_CLOSE[0] else "")
    force_txt.SetVisibility(u >= U_CLOSE[0])


if args.frames:
    for t in [float(x) for x in args.frames.split(",")]:
        set_frame(t / DURATION)
        p.render()
        p.screenshot(f"loop_{t:05.2f}.png")
    print("frames written")
else:
    p.open_movie(args.out, framerate=FPS, quality=8)
    n = int(DURATION * FPS)
    for i in range(n):
        set_frame(i / (n - 1))
        p.write_frame()
        if i % 48 == 0:
            print(f"{i}/{n}", flush=True)
    p.close()
    print("movie written:", args.out)
