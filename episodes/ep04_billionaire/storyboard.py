"""Storyboard stills for BILLI-ONAIRE. The billi, bowl and cash are quick stand-ins, not the final models.
python storyboard.py [width] [samples] [panel ids...]"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

M = {}
RUPEE_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"   # Baloo 2 here has no rupee sign
_txt = txt
def txt(n, b, *a, **k):
    o = _txt(n, b, *a, **k)
    if b == "₹":
        o.data.font = bpy.data.fonts.load(RUPEE_FONT, check_existing=True)
    return o
def m(n, c, *a, **k):
    return mat(n, c, *a, **k)

def billi(loc, turn=0, s=1.0, fat=1.0, lid=0.5, mouth=0.0, tongue=False, bling=False, lumps=0, tilt=(0, 0), look=(0, 0)):
    fur, dark, pink = m("Fur", (0.93, 0.80, 0.62), 0.85, sheen=0.3), m("Patch", (0.10, 0.075, 0.07), 0.85, sheen=0.3), m("Pink", (0.95, 0.42, 0.45), 0.5)
    white, black, green = m("EyeW", (0.97, 0.97, 0.94), 0.15, coat=1), m("Ink", (0.01, 0.01, 0.012), 0.2, coat=1), m("Iris", (0.25, 0.72, 0.30), 0.2, coat=1)
    gold = m("Gold", (1.0, 0.62, 0.10), 0.18, 1)
    r = empty("BILLI_root", loc, rot=(0, 0, R(turn))); r.scale = (s,) * 3
    f = fat
    bz = 0.72 * (0.55 + 0.45 * f)
    ball("Body", (0, 0.05, bz), (0.62 * f, 0.55 * f, 0.80 * (0.6 + 0.4 * f)), fur, r)
    ball("Belly", (0, -0.13 * f, bz - 0.08), (0.46 * f, 0.43 * f, 0.6 * (0.6 + 0.4 * f)), m("Belly", (1, 0.95, 0.86), 0.9), r)
    ball("Back patch", (0.24 * f, 0.18 * f, bz + 0.25), (0.42 * f, 0.44 * f, 0.42 * f), dark, r)
    for sx in (-1, 1):
        ball("Haunch", (sx * 0.5 * f, -0.02, 0.32), (0.3 * f, 0.42 * f, 0.34), fur, r)
        ball("Foot", (sx * 0.46 * f, -0.46 * f, 0.1), (0.18, 0.27, 0.12), fur, r)
        ball("Leg", (sx * 0.19 * f, -0.42 * f, 0.45), (0.14, 0.15, 0.45), fur, r)
        ball("Paw", (sx * 0.19 * f, -0.52 * f, 0.09), (0.17, 0.2, 0.11), dark if sx < 0 else fur, r)
    tube("Tail", [(0, 0.5 * f, 0.15), (0.6 * f, 0.7 * f, 0.12), (1.05 * f, 0.4, 0.3), (1.1 * f, 0.2, 0.85), (0.92 * f, 0.2, 1.15)], 0.1, dark, r)
    ball("Tail tip", (0.92 * f, 0.2, 1.15), 0.1, dark, r, seg=20)
    hz_ = bz + 0.80 * (0.6 + 0.4 * f) + 0.22
    neck = empty("Neck", (0, -0.1 * f, hz_), r, (R(tilt[0]), R(tilt[1]), 0))
    for i in range(lumps):
        ball("Lump", (0, -0.33 - 0.04 * i, hz_ - 0.42 - 0.24 * i), (0.34 + 0.05 * i, 0.27, 0.135), fur, r)
    h = neck
    ball("Head", (0, 0, 0), (0.68, 0.56, 0.54), fur, h)
    ball("Eye patch", (0.27, -0.05, 0.12), (0.40, 0.475, 0.40), dark, h)
    for sx in (-1, 1):
        c = dark if sx > 0 else fur
        cyl("Ear", (sx * 0.42, 0.02, 0.52), 0.24, 0.42, c, h, (0, R(sx * 22), 0), bev=0.03, r2=0.03)
        cyl("Ear in", (sx * 0.42, -0.1, 0.50), 0.15, 0.3, pink, h, (R(8), R(sx * 22), 0), bev=0.02, r2=0.02)
        e = Vector((sx * 0.25, -0.43, 0.12))
        ball("Eye", e, (0.215, 0.17, 0.215), white, h)
        d = Vector((look[0], -1, look[1])).normalized()
        q = d.to_track_quat("Z", "Y").to_euler()
        ball("Iris", e + d * 0.15, (0.125, 0.125, 0.035), green, h, q)
        ball("Pupil", e + d * 0.178, (0.05, 0.095, 0.02), black, h, q)
        ball("Glint", e + d * 0.20 + Vector((-0.05, 0, 0.06)), 0.024, white, h, seg=16)
        if lid > 0:
            hemi("Lid", e, (0.232, 0.187, 0.232), c, h, (R(75 - lid * 90), 0, 0), th=0)
        ball("Muzzle", (sx * 0.12, -0.54, -0.14), (0.17, 0.13, 0.125), m("Muzzle", (1, 0.95, 0.86), 0.9), h)
        ball("Cheek", (sx * 0.46, -0.34, -0.12), (0.1, 0.05, 0.06), pink, h)
        for k in (-1, 0, 1):
            tube("Whisker", [(sx * 0.2, -0.6, -0.13 + k * 0.03), (sx * 0.5, -0.62, -0.12 + k * 0.08), (sx * 0.82, -0.52, -0.14 + k * 0.13)], 0.008, white, h)
    ball("Nose", (0, -0.665, -0.05), (0.075, 0.05, 0.05), pink, h)
    if mouth:
        ball("Mouth", (0, -0.47, -0.30 - mouth * 0.08), (0.24 + mouth * 0.06, 0.16, 0.06 + mouth * 0.19), m("Mouth", (0.25, 0.02, 0.03), 0.6), h)
        ball("Mouth tongue", (0, -0.56, -0.40 - mouth * 0.12), (0.15, 0.09, 0.07), pink, h)
        if bling:
            for k in range(-2, 3):
                box("Tooth", (k * 0.085, -0.625 + abs(k) * 0.02, -0.245), (0.075, 0.045, 0.10), gold, h, bev=0.012)
    elif bling:
        ball("Grin", (0, -0.55, -0.27), (0.24, 0.12, 0.085), m("Mouth", (0.25, 0.02, 0.03), 0.6), h)
        for k in range(-2, 3):
            box("Tooth", (k * 0.08, -0.665 + abs(k) * 0.018, -0.275), (0.072, 0.04, 0.09), gold, h, bev=0.012)
    if tongue:
        ball("Tongue", (0, -0.74, -0.27), (0.12, 0.2, 0.04), pink, h, (R(8), 0, 0))
    if bling:
        for sx in (-1, 1):
            box("Shade", (sx * 0.27, -0.60, 0.13), (0.42, 0.06, 0.27), black, h, bev=0.05)
            box("Shade rim", (sx * 0.27, -0.585, 0.27), (0.46, 0.07, 0.045), gold, h, bev=0.015)
        box("Bridge", (0, -0.62, 0.23), (0.16, 0.05, 0.05), gold, h, bev=0.015)
        cyl("Brim", (0, 0.02, 0.53), 0.46, 0.05, black, h, (0, R(-8), 0))
        cyl("Hat", (-0.04, 0.02, 0.80), 0.29, 0.52, black, h, (0, R(-8), 0), r2=0.33)
        cyl("Band", (-0.012, 0.02, 0.62), 0.305, 0.1, gold, h, (0, R(-8), 0))
        n = 17
        w, dp = 0.36 + 0.16 * f, 0.30 * f + 0.20
        for i in range(n):
            a = math.pi * i / (n - 1)
            ball("Link", (-math.cos(a) * w, -math.sin(a) * dp - 0.16 * f, hz_ - 0.38 - math.sin(a) * 0.36), 0.068, gold, r, seg=20)
        y = -dp - 0.16 * f - 0.05
        cyl("Coin", (0, y, hz_ - 0.92), 0.2, 0.07, gold, r, (R(80), 0, 0))
        txt("Coin mark", "₹", (0, y - 0.05, hz_ - 0.92), 0.28, m("Coin ink", (0.35, 0.16, 0.01), 0.4), r, (R(80), 0, 0), 0.01, 0.004)
    return r

def bowl(loc, s=1.0):
    r = empty("BOWL_root", loc); r.scale = (s,) * 3
    steel = m("Steel", (0.78, 0.80, 0.84), 0.16, 1)
    cyl("Bowl", (0, 0, 0.27), 0.52, 0.46, steel, r, bev=0.04, r2=0.80)
    tor("Bowl rim", (0, 0, 0.50), 0.80, 0.045, steel, r)
    cyl("Bowl foot", (0, 0, 0.03), 0.42, 0.06, steel, r)
    cyl("Syrup", (0, 0, 0.485), 0.76, 0.03, m("Syrup", (0.98, 0.80, 0.42), 0.05, coat=1), r, bev=0)
    ball("Rasgulla", (0, 0, 0.90), (0.68, 0.68, 0.62), m("Rasgulla", (0.98, 0.94, 0.84), 0.32, coat=0.7), r, seg=64)
    return r

NOTE = (0.16, 0.62, 0.36)
def bundle(loc, rot=(0, 0, 0), s=1.0, par=None):
    r = empty("Bundle", loc, par, [R(a) for a in rot]); r.scale = (s,) * 3
    box("Notes", (0, 0, 0), (0.62, 0.30, 0.17), m("Note", NOTE, 0.7), r, bev=0.015)
    box("Band", (0, 0, 0), (0.15, 0.312, 0.182), m("BandW", (0.98, 0.93, 0.8), 0.7), r, bev=0.01)
    t = m("NoteInk", (0.95, 0.98, 0.85), 0.6)
    txt("R", "₹", (0.19, -0.155, 0), 0.15, t, r, ex=0.004, bev=0)
    txt("R", "₹", (-0.19, 0, 0.09), 0.2, t, r, (0, 0, 0), 0.003, 0)

def note(loc, rot, s=1.0):
    r = empty("Flying", loc, None, [R(a) for a in rot]); r.scale = (s,) * 3
    me = bpy.data.meshes.new("Sheet"); nx = 8; bend = random.uniform(-0.12, 0.12)
    vs = [(-0.32 + 0.64 * i / nx, y, bend * math.sin(math.pi * i / nx)) for i in range(nx + 1) for y in (-0.15, 0.15)]
    me.from_pydata(vs, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(nx)])
    o = bpy.data.objects.new("Sheet", me); bpy.context.collection.objects.link(o)
    fin(o, "Sheet", M["note"], r)
    for z, q in ((0.012, 0), (-0.012, 180)):
        txt("R", "₹", (0, 0, bend + z), 0.24, M["ink"], r, (R(q), 0, 0), 0.002, 0)

def chai(loc, s=1.0, rot=(0, 0, 0)):
    r = empty("Chai", loc, None, [R(a) for a in rot]); r.scale = (s,) * 3
    tea, gl = m("Tea", (0.55, 0.24, 0.07), 0.3), m("Glass", (0.92, 0.95, 0.96), 0.1, coat=1)
    cyl("Base", (0, 0, -0.045), 0.055, 0.035, gl, r, bev=0.006, r2=0.06); cyl("T", (0, 0, 0.012), 0.062, 0.085, tea, r, bev=0.004, r2=0.07)
    cyl("Rim", (0, 0, 0.068), 0.072, 0.028, gl, r, bev=0.006); cyl("Top", (0, 0, 0.084), 0.062, 0.008, tea, r, bev=0)

def guttu(at, sc, pose="lie", turn=0):
    rig = empty("RIG", at, None, (0, 0, R(turn)))
    g = add("guttu", scale=sc, parent=rig); expression(g, "smug"); goggles_on(g)
    for o in [o for o in g.parts if o.name.startswith("Label text")]:
        g.parts.remove(o); bpy.data.objects.remove(o)
    b = g["DABBA_sponsor_slot"]; b.parent = rig; b.scale = (sc,) * 3
    b.location = (-0.2 * sc, 1.3 * sc, 0)
    if pose == "lie":
        a = R(-60); c = Vector((math.sin(a) * 1.2 * sc, 0, math.cos(a) * 1.2 * sc))
        g.root.location = Vector((0, 0, 0.8 * sc)) - c; g.root.rotation_euler = (0, a, 0)
        g["Head_pivot"].rotation_euler = (0, R(36), 0)
    return rig, g

def driver(loc, face, turn=0, s=1.0, look=None, calm=True):
    d = add("driver_v2", loc=loc, rot=(0, 0, turn), scale=s)
    driver_expression(d, face, arms=not calm, look=look)
    if calm:
        for sx, side in ((-1, "L"), (1, "R")):
            d[f"DRIVER_arm_{side}_pivot"].rotation_euler = (R(8), R(sx * 162), 0)
    return d

def scene(studio=False, wall=None, lines=None):
    begin(1, studio)
    M["note"], M["ink"] = m("Note1", NOTE, 0.7), m("Ink1", (0.95, 0.98, 0.85), 0.6)
    st = add("studio" if studio else "terrace")
    if not studio:
        for o in st.all("Tank"):
            if abs(o.matrix_world.translation.x) < 5: o.hide_render = True
    if wall: studio_colour(st, wall, lines)
    random.seed(11)

def flash(target, energy=450):
    """A photographer's flash from beside the camera."""
    c = bpy.context.scene.camera.location
    l = bpy.data.lights.new("Flash", "AREA"); l.energy, l.size, l.color = energy, 0.5, (0.93, 0.97, 1)
    o = bpy.data.objects.new("Flash", l); bpy.context.collection.objects.link(o)
    o.location = c * 0.75 + Vector((1.5, 0, 1.2)); o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()

# ---------- panels ----------
def P1():
    scene(); bowl((-0.75, -0.8, 0), 1.0)
    billi((0.75, -0.15, 0), -52, 1.0, lid=0.28, tilt=(10, 0), look=(0, -0.25))
    cam((-0.1, -7.6, 1.8), (-0.1, 0, 1.3), 48)
def P2():
    scene(); guttu((0.0, -0.6, 0), 0.95); bowl((1.0, 1.7, 0), 0.7); billi((1.45, 3.4, 0), -20, 0.95, lid=0.3)
    cam((-0.1, -9, 2.0), (-0.1, 0, 1.45), 46)
def P3A():
    scene(True, (0.03, 0.30, 0.62), (0.45, 0.85, 1))
    a, b = m("StrandA", (1, 0.35, 0.35), 0.3, coat=0.6), m("StrandB", (1, 0.72, 0.1), 0.3, coat=0.6)
    ru, br = m("Rung", (0.95, 0.96, 1), 0.35), m("Broken", (0.75, 0.05, 0.08), 0.35, coat=0.5)
    H, n = 4.8, 60
    P = lambda i, s: Vector((math.cos(i * 0.16 + 0.35) * 0.95 * s, math.sin(i * 0.16 + 0.35) * 0.95 * s, 0.35 + H * i / n))
    for s, mm in ((1, a), (-1, b)):
        tube("Strand", [P(i, s) for i in range(n + 1)], 0.13, mm)
    for i in range(2, n, 5):
        p, q = P(i, 1), P(i, -1)
        if i == 37:
            d = q - p
            for u, v, w in ((p, p + d * 0.30, -0.10), (q, q - d * 0.30, -0.14)):
                v = v + Vector((0, 0, w)); tube("Rung", [u, u.lerp(v, .5), v], 0.085, br); ball("End", v, 0.1, br, seg=20)
            tube("Bit", [(-0.2, -1.5, 2.55), (0, -1.5, 2.45), (0.2, -1.5, 2.3)], 0.085, br)
            for k in range(8):
                ball("Chip", (random.uniform(-.7, .7), -1.3 + random.uniform(-.3, .3), random.uniform(2.3, 3.7)), random.uniform(.03, .06), br, seg=12)
        else:
            tube("Rung", [p, p.lerp(q, .5), q], 0.075, ru)
    cam((0, -11.5, 2.9), (0, 0, 2.5), 52)
def P3B():
    scene(True, (0.36, 0.14, 0.62), (0.80, 0.62, 1)); bowl((-0.72, -0.85, 0), 0.95)
    billi((0.62, 0, 0), -38, 1.05, lid=0.62, tongue=True, tilt=(6, 0))
    cam((0, -8.6, 2.0), (0, 0, 1.45), 60)
def pile(x, y, k=1.0):
    for z, row in enumerate((4, 3, 2, 1)):
        for i in range(row):
            bundle((x + (i - (row - 1) / 2) * 0.42 * k, y + random.uniform(-.05, .05), (0.09 + z * 0.175) * k), (0, 0, random.uniform(-14, 14)), k * 0.8)
def P4():
    scene(); guttu((-1.2, -1.1, 0), 0.47)
    pile(-0.1, -1.35, 0.9)
    billi((0.1, 0.1, 0), -6, 0.98, fat=1.08, lid=0.35, mouth=0.9, lumps=3, look=(0, -0.3))
    bundle((0.03, -0.95, 1.30), (15, 25, 10), 0.75)
    driver((1.5, 0.2, 0), "shock", -20, 1.0, look=(-0.4, -0.1)); chai((1.28, -0.35, 0.92), 1.5)
    label("100 CRORE", (0.28, 0.3, 3.85), 0.66); txt("Rs", "₹", (-1.52, 0.25, 3.87), 0.62, mat("RsM", (1, 0.65, 0.02), 0.35, coat=0.4), ex=0.1, bev=0.02); label("= 1 BILLION", (0.05, 0.3, 3.22), 0.58, (0.2, 0.85, 0.35))
    cam((0, -10.8, 2.35), (0, 0, 1.95), 47)
def P5():
    scene(); guttu((-0.88, -1.5, 0), 0.47)
    billi((0.28, 0, 0), -4, 1.08, fat=1.15, lid=0, bling=True)
    driver((1.62, 0.7, 0), "shock", -20, 0.95, look=(-0.4, 0)); chai((1.4, 0.15, 0.88), 1.4)
    cam((0, -9.4, 1.9), (0, 0, 1.6), 46)
def P6():
    scene(); billi((0.55, 0.2, 0), -3, 1.12, fat=2.0, lid=0, mouth=1.0, bling=True, tilt=(-14, 0))
    rig, g = guttu((-0.98, -1.5, 0), 0.6, "stand"); g.root.scale = (0.40, 0.62, 0.68); g.root.rotation_euler = (0, R(-8), 0)
    cam((0.0, -8.0, 0.5), (0.0, 0, 1.85), 40); flash((0.2, 0, 1.6))
def P7():
    scene(); billi((-0.75, 1.4, 0), 42, 1.05, fat=1.45, lid=0, mouth=1.0, bling=True, tilt=(-6, 0))
    src = Vector((-0.1, 0.55, 1.95))
    for i in range(64):
        t = (i / 64) ** 0.8
        p = src + Vector((0.8, -0.35, 0.36)) * (0.25 + t * 3.6) + Vector([random.gauss(0, 0.07 + t * 0.52) for _ in range(3)])
        note(p, [random.uniform(0, 360) for _ in range(3)], 0.62)
    d = driver((0.75, 0.6, 3.75), "panic", 0, 0.95, calm=False); d.root.rotation_euler = (R(-20), R(62), R(10))
    for side, a, k in (("L", -50, 55), ("R", 28, 75)):
        d[f"DRIVER_leg_{side}_pivot"].rotation_euler = (R(a), 0, 0); d[f"Driver_knee_{side}_pivot"].rotation_euler = (R(k), 0, 0)
    guttu((-0.2, -1.9, 0), 0.62); chai((-0.35, -2.75, 0.98), 2.0, (0, -14, 0))
    for _ in range(12):
        note((random.uniform(-2, 2), random.uniform(-2.2, 1), 0.04), (random.uniform(-6, 6), 0, random.uniform(0, 360)), 0.6)
    cam((0.1, -11.4, 2.3), (0.1, 0, 2.1), 47); flash((0.2, 0, 1.6))

W = int(sys.argv[1]) if len(sys.argv) > 1 else 432
S = int(sys.argv[2]) if len(sys.argv) > 2 else 48
ids = sys.argv[3:] or ["1", "2", "3A", "3B", "4", "5", "6", "7"]
out = HERE / "build/board"; out.mkdir(parents=True, exist_ok=True)
for i in ids:
    globals()["P" + i]()
    setup(W, W * 16 // 9, S)
    bpy.context.scene.render.image_settings.file_format = "PNG"
    shot(str(out / f"{i}.png")); print("PANEL", i, flush=True)
