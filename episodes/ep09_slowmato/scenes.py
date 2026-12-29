"""Shots for "SLOWMATO". Built from script.md and build_sheet.md.

Frame numbers are SOURCE frames (30 per second), the same ones episode.json uses.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *
import bmesh
from PIL import Image, ImageDraw, ImageFont

GOLD, WHITE, RED, INK = (1, 0.65, 0.02), (0.97, 0.98, 1), (0.85, 0.02, 0.04), (0.015, 0.02, 0.05)
TEAL, YELLOW, GREEN = (0.0, 0.36, 0.36), (1, 0.72, 0.02), (0.10, 0.55, 0.06)
LENS = 50  # S1, S8 and S9 share it, so S9 can end on the exact S1 framing


# ---------- small helpers ----------
def M(name, c, rough=0.6, emit=0, coat=0):
    return bpy.data.materials.get(name) or mat(name, c, rough, emit=emit, coat=coat)


def word(name, text, loc, size, colour, par=None, ex=0.03, bev=0.006, rot=(R(90), 0, 0), emit=0.15):
    return txt(name, text, loc, size, M("W %s %s %s" % colour, colour, 0.4, emit), par, rot, ex, bev)


def plate(name, loc, w, h, colour, par=None, t=0.08, bev=0.04):
    return box(name, loc, (w, t, h), M("P %s %s %s" % colour, colour, 0.55), par, bev=bev)


def vis(o, f0, f1=None):
    """Show one object (and so everything inside it, in the player) from f0 up to f1."""
    hide(o, 1, f0 > 1)
    if f0 > 1:
        hide(o, f0, False)
    if f1:
        hide(o, f1, True)


def group(name, loc=(0, 0, 0), par=None, rot=(0, 0, 0)):
    return empty(name, loc, par, rot)


def rx(o, f, x=0, y=0, z=0):
    key(o, f, rot=(R(x), R(y), R(z)))


def pop(o, f, s=1.0):
    key(o, max(1, f - 1), sc=0.001)
    key(o, f + 4, sc=s * 1.18)
    key(o, f + 8, sc=s)


def on(part, pivot, loc):
    """Fix a new part to a model's pivot, at `loc` in the pivot's own space."""
    part.parent = pivot
    part.matrix_parent_inverse = Matrix()
    part.location = loc
    return part


# ---------- the sloth's extras ----------
def cap_shape(name, par=None, loc=(0, 0, 0), s=1.0):
    r = group(name, loc, par)
    r.scale = (s,) * 3
    teal = M("Cap teal", TEAL, 0.45)
    hemi(name + " crown", (0, 0, 0), (0.47, 0.45, 0.34), teal, r, (0, 0, 0), 0.02)
    box(name + " brim", (0, -0.50, 0.03), (0.52, 0.34, 0.05), teal, r, (R(8), 0, 0), bev=0.02)
    box(name + " band", (0, -0.425, 0.09), (0.42, 0.05, 0.09), M("Cap yellow", YELLOW, 0.4), r, (R(20), 0, 0), bev=0.015)
    ball(name + " button", (0, 0, 0.35), 0.06, M("Cap yellow", YELLOW, 0.4), r, seg=12)
    return r


def cap_on(s):
    return cap_shape("SCAP", s["SLOTH_head_pivot"], (0, -0.02, 0.70))


def shades(s):
    g = group("SHADES", (0, 0, 0), s["SLOTH_head_pivot"])
    black = M("Shade", (0.004, 0.005, 0.012), 0.08, coat=1)
    for q in (-1, 1):
        ball("Lens", (q * 0.215, -0.655, 0.43), (0.19, 0.05, 0.135), black, g)
        ball("Shine", (q * 0.215 - 0.07, -0.70, 0.47), (0.045, 0.012, 0.018), M("Shine", WHITE, 0.2, 0.8), g, seg=10)
        tube("Arm", [(q * 0.38, -0.66, 0.46), (q * 0.54, -0.40, 0.47), (q * 0.57, -0.05, 0.45)], 0.022, black, g)
    tube("Bridge", [(-0.06, -0.69, 0.47), (0, -0.71, 0.50), (0.06, -0.69, 0.47)], 0.022, black, g)
    return g


# ---------- S1: the hook. S9 ends on this very picture ----------
def hook_pose(s):
    sloth_expression(s, "holding")
    for k in (0, 1):
        s[f"SLOTH_cheek_{'LR'[k]}_pivot"].scale = (1.28,) * 3
    for side, q in (("L", 1), ("R", -1)):
        # both arms hugging his belly, holding it in
        s[f"SLOTH_arm_{side}_pivot"].rotation_euler = (R(-30), R(q * 4), 0)
        s[f"SLOTH_elbow_{side}_pivot"].rotation_euler = (R(-62), R(-q * 62), 0)
        # legs crossed: hips in, knees back
        s[f"SLOTH_leg_{side}_pivot"].rotation_euler = (R(-32 - 6 * q), R(q * 22), 0)
        s[f"SLOTH_knee_{side}_pivot"].rotation_euler = (R(58), 0, 0)
        s[f"SLOTH_foot_{side}_pivot"].rotation_euler = (R(60), 0, 0)


def calendar():
    """Seven days behind him: MON to SAT struck out, SUN left."""
    r = group("CAL", (0, 1.15, 0))
    paper = M("Cal paper", (0.93, 0.90, 0.80), 0.8)
    red = M("Cal red", RED, 0.4, 0.2)
    days = {"MON": (-0.90, 2.22), "TUE": (-0.90, 1.74), "WED": (-0.90, 1.26), "THU": (0.90, 2.22), "FRI": (0.90, 1.74), "SAT": (0.90, 1.26), "SUN": (0.90, 0.66)}
    box("Cal page", (0, 0.10, 1.42), (2.50, 0.06, 2.34), paper, r, bev=0.03)
    box("Cal head", (0, 0.05, 2.64), (2.52, 0.08, 0.24), red, r, bev=0.02)
    for d, (x, z) in days.items():
        box("Cal cell", (x, 0.05, z), (0.54, 0.05, 0.40), M("Cal cell", WHITE, 0.7) if d != "SUN" else M("Cal sun", (0.45, 0.95, 0.25), 0.6, 0.25), r, bev=0.02)
        word("Cal " + d, d, (x, -0.085, z), 0.225, INK, r, ex=0.012, bev=0.006, emit=0)
        if d != "SUN":
            for q in (-1, 1):
                box("Cross", (x, -0.045, z), (0.56, 0.025, 0.036), red, r, (0, R(q * 32), 0), bev=0.008)
    return r


def breathe(s, f0, f1, ref, cheek):
    """Slow breathing, one breath in 45 frames, counted from `ref`: belly and cheeks only."""
    belly = s["Sloth belly"]
    bs = Vector(belly.scale)
    for f in sorted({*range(f0, f1 + 1, 3), f1}):
        b = math.sin((f - ref) * math.tau / 45)
        key(belly, f, sc=(bs.x * (1 + 0.05 * b), bs.y * (1 + 0.07 * b), bs.z * (1 + 0.03 * b)))
        for side in "LR":
            key(s[f"SLOTH_cheek_{side}_pivot"], f, sc=(cheek * (1 + 0.04 * b),) * 3)


def hook_set(f0, f1, ref=1):
    """Branch, green backdrop, calendar and the upside-down sloth, holding it. `ref` is the frame that looks like S1's first."""
    root = group("HOOK")
    box("Backdrop", (0, 5.0, 1.0), (16, 0.1, 18), M("Green sky", (0.10, 0.42, 0.20), 1, 0.25), root, bev=0)
    random.seed(5)
    bark = M("Bark", (0.20, 0.09, 0.03), 0.9)
    leafs = [M(f"Leaf{i}", c, 0.8) for i, c in enumerate(((0.08, 0.38, 0.06), (0.18, 0.52, 0.08), (0.05, 0.28, 0.08)))]
    tube("Branch", [(-3, 0.05, 2.76), (-1, 0, 2.66), (0.2, 0, 2.70), (1.3, 0.02, 2.66), (3, 0.05, 2.80)], 0.11, bark, root)
    for i in range(46):
        x, z = random.uniform(-2.6, 2.6), random.uniform(2.55, 3.6)
        ball("Leaf", (x, random.uniform(0.3, 1.6), z), (random.uniform(0.22, 0.36), 0.05, random.uniform(0.10, 0.18)), leafs[i % 3], root, (0, random.uniform(-0.7, 0.7), 0), seg=14)
    for i in range(16):  # blurred-looking clumps far behind
        q = -1 if i % 2 else 1
        ball("Clump", (q * random.uniform(1.5, 2.6), 3.8, random.uniform(-2.0, 2.6)), random.uniform(0.3, 0.6), leafs[i % 3], root, seg=14)
    calendar().parent = root

    s = add("sloth")
    hook_pose(s)
    s.root.parent = root
    s.root.location, s.root.rotation_euler = (0, 0, 2.75), (0, R(180), 0)
    # one fat drop of sweat, rolling down (world) past the eye
    drop_ = group("DROP", (0.47, -0.70, 0.93), root)
    water = M("Sweat", (0.25, 0.68, 1), 0.08, 0.3, coat=1)
    ball("Drop", (0, 0, 0), (0.095, 0.07, 0.10), water, drop_, seg=24)
    cyl("Drop tip", (0, 0, 0.105), 0.075, 0.13, water, drop_, bev=0, r2=0.004)
    ball("Drop shine", (-0.033, -0.065, 0.02), 0.022, M("Shine", WHITE, 0.2, 0.8), drop_, seg=10)
    # the drop slides slowly down past his eye
    for f in (f0, f1):
        t = (f - ref) / 75
        key(drop_, f, (0.47 + 0.04 * t, -0.70 + 0.04 * t, 0.93 - 0.66 * t))
    steady(drop_)
    breathe(s, f0, f1, ref, 1.28)
    # one glance, there and back
    for k in (0, 1):
        g = s[f"SLOTH_gaze{k}"]
        gx, gy, gz = tuple(g.rotation_euler)
        for d, a in ((28, 0), (35, 0.38), (52, 0.38), (60, 0)):
            if f0 <= ref + d <= f1:
                key(g, ref + d, rot=(gx, gy, gz + a))
    return root, s


HOOK_A = ((0.0, -4.95, 0.80), (0.0, 0.0, 0.80))  # camera position and look-at of S1's first frame
HOOK_B = ((0.02, -4.70, 0.78), (0.0, 0.0, 0.78))


def S1_hook():
    END = 90
    begin(END)
    hook_set(1, END)
    view((1, *HOOK_A), (END, *HOOK_B), lens=LENS)


# ---------- S2: weekly off ----------
def S2_weekly_off():
    END = 120
    begin(END)
    add("terrace")
    rig, g = make_guttu((-0.62, 0.1, 0), 0.85, mood="smug")
    tif = g["DABBA_sponsor_slot"]
    tif.location = (1.38, -0.18, 0.30)
    g["Wing_L_pivot"].rotation_euler = (R(14), R(114), 0)  # resting on the lid of his tiffin
    wood = M("Stool", (0.42, 0.20, 0.06), 0.4, coat=0.5)
    cyl("Stool top", (0.76, -0.08, 0.31), 0.42, 0.09, wood, bev=0.035)
    for k in range(3):
        a = k * math.tau / 3 + 0.5
        tube("Stool leg", [(0.76 + math.cos(a) * 0.26, -0.08 + math.sin(a) * 0.26, 0.30), (0.76 + math.cos(a) * 0.34, -0.08 + math.sin(a) * 0.34, 0.02)], 0.040, wood)
    # the CLOSED sign on its own little stand beside him
    post = M("Post", (0.5, 0.55, 0.65), 0.3, coat=0.5)
    px = 1.22
    cyl("Stand foot", (px + 0.14, 0.45, 0.05), 0.30, 0.10, post, bev=0.04)
    cyl("Stand pole", (px + 0.14, 0.45, 1.33), 0.045, 2.6, post)
    tube("Stand arm", [(px + 0.14, 0.45, 2.58), (px - 0.05, 0.25, 2.64), (px - 0.42, -0.05, 2.60)], 0.035, post)
    ball("Stand knob", (px + 0.14, 0.45, 2.66), 0.08, M("Cap yellow", YELLOW, 0.4), seg=20)
    hang = group("SIGN", (px - 0.40, -0.05, 2.58))
    string = M("String", (0.05, 0.03, 0.02), 0.9)
    for q in (-1, 1):
        tube("String", [(0, 0, 0), (q * 0.27, -0.02, -0.34)], 0.011, string, hang)
    ball("Pin", (0, 0, 0), 0.04, string, hang, seg=10)
    plate("Board rim", (0, 0.02, -0.57), 1.02, 0.52, (0.62, 0.02, 0.02), hang)
    plate("Board", (0, -0.015, -0.57), 0.90, 0.40, (0.97, 0.94, 0.85), hang, t=0.06)
    for q in (-1, 1):
        ball("Screw", (q * 0.40, -0.055, -0.57), 0.022, post, hang, seg=10)
    word("Closed", "CLOSED", (0, -0.06, -0.57), 0.215, (0.70, 0.01, 0.01), hang, ex=0.012, bev=0.003, emit=0.05)
    for f, a in ((1, 30), (8, 30), (14, -22), (20, 16), (26, -10), (32, 6), (40, -2), (48, 0), (END, 0)):
        rx(hang, f, 0, a, 0)
    # one lazy nod on "expert"
    h = g["Head_pivot"]
    r = tuple(h.rotation_euler)
    for f, d in ((1, 0), (58, 0), (68, 9), (86, -4), (96, 0), (END, 0)):
        key(h, f, rot=(r[0] + R(d), r[1], r[2]))
    cz = 1.22
    view((1, (6.5, -9.2, 1.9), (6.0, 0, cz)), (8, (0.10, -9.6, 1.9), (0.0, 0, cz)), (END, (-0.10, -9.1, 1.85), (-0.04, 0, cz)), lens=46)


# ---------- S3: the studio fact ----------
def S3_metabolism():
    END = 158
    begin(END, studio=True)
    studio_colour(add("studio"), (0.02, 0.07, 0.20), (0.10, 0.45, 0.70))
    sp = add("speedometer", loc=(0.42, 0.4, 2.75), scale=1.0)
    set_text(sp, "SPEEDO_text", "METABOLISM")
    sp["SPEEDO_text"].data.size = 0.285
    cyl("Post", (0.42, 0.55, 1.05), 0.09, 2.2, M("Post", (0.5, 0.55, 0.65), 0.3, coat=0.5))
    cyl("Foot", (0.42, 0.55, 0.06), 0.55, 0.12, M("Post", (0.5, 0.55, 0.65), 0.3))
    n = sp["SPEEDO_needle_pivot"]
    # -80 is empty, +80 full: 42% is -13. It labours up, shivers, gives up
    seq = [(1, -80), (62, -80), (76, -55), (80, -60), (92, -26), (96, -31), (104, -4)]
    seq += [(106 + i * 2, -4 + (5 if i % 2 else -5)) for i in range(6)]
    seq += [(122, -24), (127, -9), (131, -16), (135, -13), (END, -13)]
    for f, a in seq:
        rx(n, f, 0, a, 0)
    # the stamp
    st = group("STAMP", (-0.55, -0.3, 4.72))
    red = (0.80, 0.015, 0.02)
    plate("Stamp rim", (0, 0.04, 0), 2.0, 0.74, red, st, t=0.08)
    plate("Stamp face", (0, -0.01, 0), 1.84, 0.58, (0.98, 0.95, 0.88), st, t=0.06)
    word("Asli", "ASLI FACT", (0, -0.07, 0), 0.34, red, st, ex=0.02, emit=0.1)
    vis(st, 3)
    for f, s, a in ((3, 3.0, -28), (6, 0.90, -11), (8, 1.08, -9), (11, 1.0, -10)):
        key(st, f, rot=(0, R(a), 0), sc=s)
    big = group("PCT", (0.25, -0.35, 4.02))
    for dx, dz, c, y in ((0.025, -0.025, INK, 0.03), (0, 0, GOLD, -0.03)):
        word("Pct", "SIRF 40-45%", (dx, y, dz), 0.44, c, big, ex=0.02, emit=0.35 if c == GOLD else 0)
    vis(big, 117)
    pop(big, 118)
    small = group("SMALL", (0.35, -0.35, 3.62))
    word("Hisaab", "apne wazan ke hisaab se", (0, 0, 0), 0.175, WHITE, small, ex=0.012, bev=0.002, emit=0.5)
    vis(small, 123)
    pop(small, 124)
    # the sloth stands beside it, half asleep
    s = add("sloth", loc=(-1.02, -0.45, 0.06), rot=(0, 0, 10), scale=0.90)
    sloth_expression(s, "sleepy", look=(0.2, 0))
    h = s["SLOTH_head_pivot"]
    for f, x, y in ((1, 0, 0), (40, 6, 4), (66, -2, 0), (100, -10, 8), (112, -8, 6), (128, 12, -8), (END, 16, -10)):
        rx(h, f, x, y, 0)
    cz = 2.45
    view((1, (-0.30, -10.6, 2.75), (0.02, 0, cz)), (END, (0.30, -9.9, 2.70), (0.02, 0, cz)), lens=46)


# ---------- the belly: a traffic jam ----------
def bare_auto(loc, rot, s):
    a = add("auto", loc=loc, rot=(0, 0, rot), scale=s)
    for o in [*a["DRIVER_root"].children_recursive, a["DRIVER_root"]]:
        a.parts.remove(o)
        bpy.data.objects.remove(o)
    return a.root


def prism(name, pts, w, m, par, bev=0.05):
    """A side outline (y, z) pushed out to width w, with rounded edges."""
    n = len(pts)
    v = [(-w / 2, y, z) for y, z in pts] + [(w / 2, y, z) for y, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    fin(o, name, m, par, smooth=False)
    if bev:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bev, 4
    return o


def toy_car(name, loc, colour, rot=0, par=None):
    """A small hatchback, 1.3 long, nose towards -y."""
    r = group(name, loc, par, (0, 0, R(rot)))
    paint = M("Car %s %s %s" % colour, colour, 0.22, coat=0.8)
    glass, tyre = M("Car glass", (0.05, 0.13, 0.22), 0.05, coat=1), M("Tyre", (0.015, 0.015, 0.02), 0.7)
    trim, chrome = M("Car trim", (0.03, 0.032, 0.04), 0.5), M("Car chrome", (0.75, 0.77, 0.82), 0.15, coat=1)
    prism(name + " body", [(-0.65, 0.17), (-0.67, 0.34), (-0.60, 0.43), (-0.30, 0.54), (0.55, 0.57), (0.66, 0.46), (0.66, 0.17)], 0.80, paint, r, 0.075)
    prism(name + " cab", [(-0.31, 0.52), (-0.07, 0.86), (0.04, 0.90), (0.42, 0.89), (0.55, 0.81), (0.63, 0.54)], 0.70, paint, r, 0.055)
    for pts in ([(-0.22, 0.58), (-0.04, 0.82), (0.13, 0.82), (0.13, 0.58)], [(0.19, 0.58), (0.19, 0.82), (0.43, 0.81), (0.53, 0.58)]):
        prism(name + " side glass", pts, 0.716, glass, r, 0.006)
    for y0, z0, y1, z1 in ((-0.31, 0.52, -0.07, 0.86), (0.63, 0.54, 0.55, 0.81)):
        d = Vector((0, y1 - y0, z1 - z0))
        a = math.atan2(d.z, d.y)
        nrm = Vector((0, -d.z, d.y)).normalized() * (1 if y0 < 0 else -1)
        mid = Vector((0, (y0 + y1) / 2, (z0 + z1) / 2)) + nrm * 0.012
        box(name + " screen", tuple(mid), (0.60, d.length * 0.78, 0.022), glass, r, (a, 0, 0), bev=0.01)
    tube(name + " wiper", [(-0.20, -0.29, 0.575), (0.06, -0.22, 0.67)], 0.008, trim, r)
    # nose: grille, lamps, bumper, number plate
    box(name + " grille", (0, -0.672, 0.335), (0.34, 0.03, 0.10), trim, r, bev=0.015)
    for z in (0.315, 0.355):
        box(name + " slat", (0, -0.69, z), (0.30, 0.012, 0.012), chrome, r, bev=0.004)
    for q in (-1, 1):
        ball(name + " lamp rim", (q * 0.265, -0.652, 0.36), (0.105, 0.04, 0.078), chrome, r, seg=20)
        ball(name + " lamp", (q * 0.265, -0.675, 0.36), (0.08, 0.033, 0.058), M("Lamp", (1, 0.93, 0.62), 0.1, 0.9, coat=1), r, seg=20)
        ball(name + " tail", (q * 0.29, 0.662, 0.43), (0.07, 0.025, 0.05), M("Tail", (0.85, 0.02, 0.02), 0.2, 0.6, coat=1), r, seg=14)
        tube(name + " mirror arm", [(q * 0.33, -0.22, 0.60), (q * 0.44, -0.23, 0.62)], 0.018, trim, r)
        box(name + " mirror", (q * 0.47, -0.23, 0.64), (0.10, 0.07, 0.085), paint, r, bev=0.028)
        box(name + " handle", (q * 0.402, 0.05, 0.47), (0.014, 0.10, 0.028), chrome, r, bev=0.005)
    for y in (-0.685, 0.67):
        box(name + " bumper", (0, y, 0.215), (0.82, 0.08, 0.11), trim, r, bev=0.038)
    yellow = (colour[0] + colour[1]) < 0.9
    plate(name + " number", (0, -0.735, 0.22), 0.27, 0.085, (1, 0.72, 0.02) if yellow else (0.93, 0.94, 0.96), r, t=0.02, bev=0.008)
    for i, w in enumerate((0.03, 0.02, 0.035, 0.025, 0.04)):
        box(name + " digit", (-0.085 + i * 0.043, -0.748, 0.22), (w * 0.8, 0.006, 0.042), trim, r, bev=0)
    for x in (-0.385, 0.385):
        for y in (-0.41, 0.42):
            q = 1 if x > 0 else -1
            cyl(name + " tyre", (x, y, 0.17), 0.17, 0.15, tyre, r, rot=(0, R(90), 0), bev=0.045)
            cyl(name + " hubcap", (x + q * 0.078, y, 0.17), 0.095, 0.02, chrome, r, rot=(0, R(90), 0), bev=0.008)
            cyl(name + " nut", (x + q * 0.09, y, 0.17), 0.03, 0.016, trim, r, rot=(0, R(90), 0), bev=0.004)
            tube(name + " arch", [(q * 0.41, y + math.cos(R(a)) * 0.195, 0.17 + math.sin(R(a)) * 0.195) for a in (5, 45, 90, 135, 175)], 0.024, trim, r)
    return r


def cave():
    wall, rib, floor = M("Belly wall", (0.55, 0.055, 0.075), 0.55), M("Belly rib", (0.86, 0.18, 0.20), 0.4, coat=0.4), M("Belly floor", (0.72, 0.13, 0.15), 0.7)
    box("Floor", (0, 3, -0.12), (24, 30, 0.2), floor, bev=0)
    box("Back", (0, 8.6, 4), (24, 0.2, 14), wall, bev=0)
    random.seed(9)
    for k, y in enumerate((1.4, 3.9, 6.4)):
        for q in (-1, 1):
            tube("Rib", [(q * 3.9, y, -0.2), (q * 3.25, y, 1.6), (q * 3.35, y + 0.2, 3.6), (q * 2.4, y + 0.3, 5.5), (0, y + 0.4, 6.3)], 0.30 - k * 0.02, rib)
    for i in range(34):
        q = -1 if i % 2 else 1
        y = -2 + i * 0.3
        ball("Fold", (q * random.uniform(3.7, 4.5), y, random.uniform(-0.1, 0.5)), random.uniform(0.6, 1.0), wall if i % 3 else rib, seg=20)
    for i in range(12):
        ball("Bump", (random.uniform(-4, 4), 8.6, random.uniform(2.4, 8.0)), (random.uniform(0.5, 1.0), 0.4, random.uniform(0.5, 1.0)), rib if i % 3 == 0 else wall, seg=20)
    box("Road", (0, 3, 0.0), (3.9, 17, 0.05), M("Road", (0.045, 0.042, 0.055), 0.85), bev=0)
    for x in (-0.65, 0.65):
        for i in range(14):
            box("Dash", (x, -4 + i * 0.9, 0.032), (0.07, 0.45, 0.01), M("Dash", (0.9, 0.85, 0.6), 0.8), bev=0)


def leaf(loc):
    """A bright green leaf with tiny eyes, lying a little tipped up so we see it."""
    r = group("LEAFY", loc)
    r.scale = (1.32,) * 3
    tip = group("LEAFTIP", (0, 0, 0.42), r, (R(48), 0, 0))
    green = M("Leafy", (0.16, 0.78, 0.03), 0.45, 0.18, coat=0.5)
    pts = [(0, 0.72), (0.27, 0.42), (0.44, 0.05), (0.36, -0.34), (0, -0.55), (-0.36, -0.34), (-0.44, 0.05), (-0.27, 0.42)]
    me = bpy.data.meshes.new("Leafblade")
    me.from_pydata([(x, y, 0) for x, y in pts] + [(x, y, 0.07) for x, y in pts], [], [tuple(reversed(range(8))), tuple(range(8, 16))] + [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)])
    o = bpy.data.objects.new("Leafblade", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Leafblade", green, tip, smooth=False)
    vein = M("Vein", (0.04, 0.30, 0.02), 0.6)
    tube("Midrib", [(0, -0.72, 0.09), (0, -0.2, 0.09), (0, 0.66, 0.09)], 0.022, vein, tip)
    for y in (-0.3, 0.05, 0.36):
        for q in (-1, 1):
            tube("Vein", [(0, y, 0.09), (q * 0.24, y + 0.16, 0.09)], 0.012, vein, tip)
    for q in (-1, 1):
        ball("Leye", (q * 0.15, -0.14, 0.15), 0.105, M("Eye white", WHITE, 0.25, 0.3), tip, seg=20)
        ball("Lpup", (q * 0.14, -0.17, 0.245), 0.047, M("Eye black", INK, 0.15), tip, seg=12)
    tube("Lmouth", [(-0.1, -0.36, 0.11), (0, -0.32, 0.11), (0.1, -0.37, 0.11)], 0.017, vein, tip)
    return r


def jam():
    """Everything on the road, bumper to bumper. Returns the vehicles."""
    cave()
    cars = []
    cols = [(0.04, 0.20, 0.75), (0.93, 0.93, 0.96), (0.75, 0.02, 0.03), (0.02, 0.42, 0.42)]
    lanes = {-1.28: [("c", -1.5), ("a", 0.1), ("c", 1.65), ("c", 3.1), ("a", 4.7), ("c", 6.3)],
             0.0: [("c", -1.75), ("a", -0.15), ("c", 1.45), ("a", 3.05), ("c", 4.6), ("c", 6.1)],
             1.28: [("c", -1.2), ("c", 0.25), ("a", 1.85), ("c", 3.45), ("c", 4.9), ("a", 6.5)]}
    random.seed(3)
    i = 0
    for x, row in lanes.items():
        for kind, y in row:
            if kind == "a":
                cars.append(bare_auto((x, y, 0.02), random.uniform(-6, 6), 0.62))
            else:
                cars.append(toy_car(f"CAR{i}", (x, y, 0.02), cols[{0: 2, 6: 0, 12: 1}.get(i, (i * 3 + 1) % 4)], random.uniform(-4, 4)))
                i += 1
    return cars


def honk(o, f0, f1, ph):
    """Impatient: a slight rock and a little hop."""
    l, r = tuple(o.location), tuple(o.rotation_euler)
    for f in range(f0, f1 + 1, 4):
        k = math.sin(f * 0.7 + ph)
        key(o, f, (l[0], l[1], l[2] + max(0, k) * 0.03), (r[0], R(1.6 * k), r[2]))


def honk_marks(loc, f0, f1, ph):
    """Three little curved strokes each side of a horn that is going off."""
    r = group("HONK", loc)
    m = M("Honk", (1, 0.92, 0.35), 0.4, 1.6)
    for q in (-1, 1):
        for a in (-30, 8, 46):
            c, sn = math.cos(R(a)), math.sin(R(a))
            tube("Stroke", [(q * c * 0.52, 0, sn * 0.30), (q * c * 0.70, 0, sn * 0.46)], 0.022, m, r)
    for f in range(f0, f1, 4):
        on_ = ((f + ph) // 8) % 2
        hide(r, f, not on_)
    hide(r, 1, not (((1 + ph) // 8) % 2))


def signal(green_at=None):
    """Traffic light at the roadside with its timer board."""
    r = group("SIGNAL", (1.62, 1.1, 0))
    dark = M("Sig dark", (0.02, 0.025, 0.04), 0.35)
    cyl("Sig pole", (0, 0, 1.0), 0.07, 2.0, dark, r)
    box("Sig head", (0, 0, 2.42), (0.52, 0.34, 1.12), dark, r, bev=0.07)
    for i, c in enumerate(((0.10, 0.01, 0.01), (0.10, 0.07, 0.0), (0.01, 0.09, 0.02))):
        ball("Sig off", (0, -0.16, 2.76 - i * 0.34), (0.135, 0.07, 0.135), M(f"Sig off{i}", c, 0.3), r, seg=20)
    red = ball("Sig red", (0, -0.20, 2.76), (0.16, 0.08, 0.16), M("Sig R", (1, 0.01, 0.01), 0.3, 3.0), r, seg=24)
    if green_at:
        gr = ball("Sig green", (0, -0.20, 2.08), (0.16, 0.08, 0.16), M("Sig G", (0.02, 1, 0.12), 0.3, 3.0), r, seg=24)
        vis(red, 1, green_at)
        vis(gr, green_at)
    b = group("TIMER", (-0.22, -0.15, 3.42), r)
    plate("Timer rim", (0, 0.03, 0), 1.20, 0.68, (0.95, 0.75, 0.05), b)
    plate("Timer face", (0, -0.02, 0), 1.06, 0.54, (0.01, 0.012, 0.02), b, t=0.07)
    word("Din", "6 DIN", (0, -0.08, 0), 0.34, (1, 0.12, 0.04), b, ex=0.015, bev=0.003, emit=1.2)
    return r, b


def S3B_jam():
    END = 82
    begin(END, studio=True)
    # first: the sloth from the shot before, with a round window in his belly
    X = 120.0
    studio_colour(add("studio", loc=(X, 0, 0)), (0.02, 0.07, 0.20), (0.10, 0.45, 0.70))
    s = add("sloth", loc=(X, 0, 0), scale=0.9)
    sloth_expression(s, "sleepy")
    wz, rad = 0.86, 0.33
    cyl("Window glass", (X, -0.40, wz), rad, 0.03, M("Belly floor", (0.72, 0.13, 0.15), 0.7), rot=(R(90), 0, 0), bev=0)
    tor("Window rim", (X, -0.45, wz), rad, 0.04, M("Cap yellow", YELLOW, 0.3), rot=(R(90), 0, 0))
    for k in range(10):
        a = k * math.tau / 10
        ball("Rivet", (X + math.cos(a) * rad, -0.50, wz + math.sin(a) * rad), 0.014, M("Car chrome", (0.75, 0.77, 0.82), 0.15, coat=1), seg=10)
    cols = [(0.04, 0.20, 0.75), (0.93, 0.93, 0.96), (1, 0.62, 0.02), (0.02, 0.42, 0.42)]
    for row, (z, xs) in enumerate(((0.09, (-0.11, 0.09)), (-0.07, (-0.19, 0.0, 0.19)), (-0.21, (-0.10, 0.11)))):
        box("Lane", (X, -0.455, wz + z - 0.012), (0.56 - abs(z) * 0.9, 0.04, 0.018), M("Road", (0.045, 0.042, 0.055), 0.85), bev=0)
        for i, x in enumerate(xs):
            toy_car(f"MINI{row}{i}", (X + x, -0.49, wz + z), cols[(row + i) % 4]).scale = (0.165,) * 3
    cars = jam()
    for i, c in enumerate(cars):
        honk(c, 1, END, i * 1.7)
    for n, (x, y, z) in enumerate(((-1.28, -1.9, 0.72), (1.28, 0.0, 0.92), (-1.28, 1.7, 0.98), (0.0, 1.2, 0.98))):
        honk_marks((x, y - 0.3, z), 1, END, n * 5)
    sg, board = signal()
    for f in range(20, END - 8, 12):
        key(board, f, sc=1)
        key(board, f + 4, sc=1.09)
        key(board, f + 8, sc=1)
    c, t = view((1, (X, -8.4, 1.9), (X, 0, 1.45)), (3, (X, -8.0, 1.85), (X, 0, 1.4)), (7, (X, -4.2, 1.2), (X, 0, 1.0)), (10, (X, -1.75, wz), (X, 0, wz)),
                (11, (0, -12.0, 9.8), (0, 1.0, 1.2)), (16, (0.0, -8.4, 6.9), (0.0, 0.7, 1.35)), (END, (0.25, -7.9, 6.4), (0.02, 0.7, 1.35)), lens=42)
    steady(c)
    steady(t)


DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]


# ---------- S4: leaves, chewed slowly ----------
def big_leaf(name, par, length=0.95, width=0.33, bitten=False):
    """A real leaf: stalk at the origin, tip along +x, folded along the midrib and curved. Faces -y."""
    r = group(name, (0, 0, 0), par)
    light, dark = M("Leaf light", (0.20, 0.62, 0.04), 0.35, coat=0.6), M("Leaf dark", (0.07, 0.40, 0.03), 0.35, coat=0.6)
    vein = M("Leaf vein", (0.55, 0.80, 0.22), 0.45)
    NU, NV = 24, 10

    def end(v):
        return 0.66 + 0.07 * abs(math.sin(v * 7.5)) if bitten else 1.0

    def pt(u, v, lift=0.0):
        w = width * max(0.0, math.sin(math.pi * min(1, u) ** 0.78)) ** 0.85
        serr = 1 + 0.035 * math.sin(u * 46) * (abs(v) > 0.98)
        return (length * u, -0.13 * math.sin(math.pi * u * 0.9) + 0.08 * abs(v) - lift, v * w * serr)

    verts, faces, mats = [], [], []
    for i in range(NU + 1):
        for j in range(NV + 1):
            v = -1 + 2 * j / NV
            verts.append(pt(0.07 + (end(v) - 0.07) * i / NU, v))
    for i in range(NU):
        for j in range(NV):
            a = i * (NV + 1) + j
            faces.append((a, a + NV + 1, a + NV + 2, a + 1))
            mats.append(0 if j >= NV / 2 else 1)
    me = bpy.data.meshes.new(name + " blade")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name + " blade", me)
    bpy.context.collection.objects.link(o)
    me.materials.append(light)
    me.materials.append(dark)
    for p_, m in zip(me.polygons, mats):
        p_.material_index, p_.use_smooth = m, True
    o.parent = r
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.016
    top = end(0) - (0.02 if bitten else 0.03)
    tube(name + " midrib", [pt(u * top, 0, 0.022) if u else (-0.16, 0.0, -0.01) for u in (0, 0.2, 0.4, 0.6, 0.8, 1)], 0.017, vein, r)
    for u in (0.18, 0.32, 0.46, 0.60, 0.74):
        for q in (-1, 1):
            if bitten and u + 0.14 > 0.66:
                continue
            tube(name + " vein", [pt(u, 0, 0.018), pt(u + 0.07, q * 0.42, 0.018), pt(u + 0.14, q * 0.80, 0.016)], 0.0075, vein, r)
    return r


def wall_calendar(loc, flips):
    """A tear-off calendar. flips = the frames at which it turns to TUE ... SUN."""
    cal = group("WCAL", loc)
    plate("Cal back", (0, 0.05, 0), 0.92, 1.02, (0.45, 0.24, 0.09), cal, t=0.08, bev=0.05)
    plate("Cal sheet", (0, -0.015, -0.05), 0.80, 0.80, (0.96, 0.94, 0.87), cal, t=0.06, bev=0.015)
    plate("Cal bar", (0, -0.05, 0.31), 0.82, 0.22, (0.75, 0.02, 0.02), cal, t=0.06, bev=0.02)
    for x in (-0.24, 0.24):
        tor("Cal ring", (x, -0.09, 0.42), 0.06, 0.017, M("Car chrome", (0.75, 0.77, 0.82), 0.15, coat=1), cal, rot=(R(90), 0, R(90)))
    for k in range(3):
        plate("Cal edge", (0, 0.0, -0.455 - k * 0.022), 0.78 - k * 0.03, 0.014, (0.78, 0.75, 0.66), cal, t=0.05, bev=0.003)
    marks = [1, *flips, None]
    for i, d in enumerate(DAYS):
        o = word("W " + d, d, (0, -0.055, -0.13), 0.285, INK if d != "SUN" else (0.03, 0.40, 0.03), cal, ex=0.012, bev=0.004, emit=0)
        vis(o, marks[i], marks[i + 1])
        if i < 6:
            a = marks[i + 1]
            pg = group(f"LEAFPAGE{i}", loc)
            plate("Page", (0, -0.07, -0.12), 0.72, 0.56, (0.98, 0.96, 0.90), pg, t=0.02, bev=0.006)
            word("Page " + d, d, (0, -0.095, -0.12), 0.27, INK, pg, ex=0.006, bev=0.002, emit=0)
            vis(pg, a, a + 9)
            q = 1 if i % 2 else 0.4
            key(pg, a, loc, (0, 0, 0))
            key(pg, a + 9, (loc[0] + 0.3 * q, loc[1] - 0.5, loc[2] - 1.3), (R(55), R(30 * q), R(25)))
    return cal


FACE_PARTS = ["SLOTH_lid0_pivot", "SLOTH_lid1_pivot", "SLOTH_brow0_pivot", "SLOTH_brow1_pivot", "SLOTH_cheek_L_pivot", "SLOTH_cheek_R_pivot",
              "SLOTH_mouth_pivot", "SLOTH_smile_pivot", "SLOTH_press_pivot", "SLOTH_grin_pivot"]


def face_snap(s, f):
    for n in FACE_PARTS:
        o = s[n]
        key(o, f, tuple(o.location), tuple(o.rotation_euler), tuple(o.scale))


def S4_leaf():
    END = 82
    begin(END)
    random.seed(41)
    box("Ground", (0, 20, -4.1), (90, 70, 0.2), M("Grass", (0.20, 0.50, 0.08), 0.95), bev=0)
    greens = [M(f"Tree{i}", c, 0.9) for i, c in enumerate(((0.06, 0.32, 0.08), (0.12, 0.42, 0.10), (0.22, 0.52, 0.12)))]
    for i in range(34):  # tree tops far below, each made of small clumps
        x, y, z, q = random.uniform(-10, 10), random.uniform(12, 24), random.uniform(-4.0, -1.6), random.uniform(0.7, 1.2)
        ball("Far crown", (x, y, z), q * 0.85, greens[i % 3], seg=18)
        for k in range(30):
            a, b = random.uniform(0, math.tau), random.uniform(-0.3, 1.2)
            w = q * random.uniform(0.24, 0.40)
            ball("Far tuft", (x + math.cos(a) * math.cos(b) * q, y - abs(math.sin(a)) * math.cos(b) * q, z + math.sin(b) * q), (w, w * 0.25, w * 0.45), greens[(i + k) % 3], rot=(random.uniform(-0.6, 0.6), random.uniform(-1.4, 1.4), 0), seg=10)
    bark, groove = M("Bark", (0.20, 0.09, 0.03), 0.9), M("Bark dark", (0.09, 0.04, 0.012), 0.95)
    cyl("Trunk", (0.98, 0.75, 0.8), 0.44, 9.0, bark, bev=0, r2=0.36)
    for k in range(9):
        x = 0.98 + random.uniform(-0.3, 0.3)
        z = random.uniform(-0.5, 4.0)
        tube("Groove", [(x, 0.33, z), (x + 0.04, 0.31, z + 0.3), (x - 0.02, 0.33, z + 0.65)], 0.016, groove)
    tube("Branch", [(-2.8, 0.15, 0.90), (-1.4, 0.10, 0.98), (-0.45, 0.10, 0.97), (0.45, 0.25, 1.02), (1.0, 0.60, 1.20)], 0.21, bark)
    for dz, x0, x1 in ((0.19, -1.9, -1.2), (0.20, -0.1, 0.5), (-0.02, -1.5, -0.7)):
        tube("Ridge", [(x0, -0.05, 0.98 + dz - 0.02), ((x0 + x1) / 2, -0.09, 0.98 + dz), (x1, -0.05, 0.98 + dz - 0.01)], 0.014, groove)
    tube("Twig", [(-1.5, 0.12, 1.05), (-1.75, 0.2, 1.45), (-1.7, 0.2, 1.75)], 0.05, bark)
    for i, (x, y, z, a) in enumerate(((-1.72, 0.2, 1.8, 70), (-1.6, 0.18, 1.6, 20), (-1.8, 0.2, 1.5, 150), (-1.5, 0.5, 3.6, 205), (-1.1, 0.6, 3.85, 250), (-0.3, 0.8, 3.95, 300), (0.35, 0.5, 3.9, 230), (-1.6, 0.4, 3.2, 180), (1.35, 0.1, 3.75, 320), (1.45, 0.2, 1.4, -30))):
        lf = big_leaf(f"CANOPY{i}", None, 0.62, 0.20)
        lf.location, lf.rotation_euler = (x, y, z), (0, R(a), 0)

    tube("Top branch", [(1.0, 0.7, 3.7), (0.2, 0.62, 4.02), (-0.8, 0.55, 3.92), (-1.9, 0.45, 3.55)], 0.10, bark)
    for x, y, z in ((-1.5, 0.5, 3.6), (-1.1, 0.6, 3.85), (-0.3, 0.8, 3.95), (0.35, 0.5, 3.9), (-1.6, 0.4, 3.2)):
        tube("Stalk", [(x, y, z), (x * 0.95, 0.56, z + 0.12 if z > 3.4 else 3.6)], 0.022, bark)
    wall_calendar((0.78, 0.18, 2.66), [22, 30, 38, 46, 55, 64])

    s = add("sloth", loc=(-0.46, 0.04, 0.66))
    sloth_expression(s, "sleepy", look=(0.15, -0.12))
    for side, q in (("L", -1), ("R", 1)):
        s[f"SLOTH_leg_{side}_pivot"].rotation_euler = (R(-84), 0, R(q * 8))
        s[f"SLOTH_knee_{side}_pivot"].rotation_euler = (R(78), 0, 0)
        s[f"SLOTH_foot_{side}_pivot"].rotation_euler = (R(10), 0, 0)
    s["SLOTH_arm_L_pivot"].rotation_euler = (R(-14), R(24), 0)
    s["SLOTH_elbow_L_pivot"].rotation_euler = (R(-20), 0, 0)
    bpy.context.view_layer.update()
    body = s["SLOTH_body_pivot"]
    a, e = s["SLOTH_arm_R_pivot"], s["SLOTH_elbow_R_pivot"]
    inv = body.matrix_world.inverted()
    low, up, rest = Vector((0.22, -0.82, 1.62)), Vector((0.14, -0.84, 2.12)), Vector((0.30, -0.82, 1.52))
    pose = []
    for p_ in (low, up, rest):
        reach(a, e, 0.75, inv @ p_, bend=(0.8, 0.1, -0.6))
        pose.append((tuple(a.rotation_euler), tuple(e.rotation_euler), p_))
    whole, bit = big_leaf("WHOLE", None, 0.92, 0.29), big_leaf("BITTEN", None, 0.92, 0.29, True)
    vis(whole, 1, 14)
    vis(bit, 14)
    tipward = Vector((-0.44, 0.0, 2.44))  # the tip touches the corner of his mouth
    for f, k in ((1, 0), (6, 0), (12, 1), (16, 1), (26, 2), (END, 2)):
        ra, re_, hand = pose[k]
        key(a, f, rot=ra)
        key(e, f, rot=re_)
        d = Vector((tipward.x - hand.x, 0, tipward.z - hand.z))
        if k != 1:
            d = Vector((-0.20 if k == 2 else -0.42, 0, 0.62))
        ang = -math.atan2(d.z, d.x)
        for lf in (whole, bit):
            key(lf, f, (hand.x - 0.02, hand.y - 0.10, hand.z), (0, ang, 0))
    # the bite: one cheek fills, and the jaw goes round very, very slowly
    face_snap(s, 1)
    face_snap(s, 11)
    s["SLOTH_mouth_pivot"].rotation_euler.x = 0.30
    face_snap(s, 13)
    s["SLOTH_mouth_pivot"].rotation_euler.x = 0.0
    face_snap(s, 15)
    cheek, jaw, smile = s["SLOTH_cheek_R_pivot"], s["SLOTH_mouth_pivot"], s["SLOTH_smile_pivot"]
    c0 = cheek.scale.x
    for f in range(16, END + 1, 3):
        t = (f - 16) * math.tau / 34
        k = min(1, (f - 14) / 6)
        key(cheek, f, sc=(c0 + (1.55 - c0) * k + 0.14 * math.sin(t),) * 3)
        key(jaw, f, rot=(0.13 * (1 - math.cos(t)) / 2, 0, 0.0))
        key(smile, f, rot=(0, 0.14 * math.sin(t), 0))
    # the last of that bite, still sticking out
    nib = big_leaf("NIB", None, 0.30, 0.10)
    vis(nib, 14)
    for f in range(14, END + 1, 3):
        t = (f - 16) * math.tau / 34
        key(nib, f, (-0.38 + 0.02 * math.sin(t), -0.66, 2.44 - 0.03 * (1 - math.cos(t)) / 2), (0, R(28 + 16 * math.sin(t)), 0))
    view((1, (-0.10, -8.2, 2.25), (-0.02, 0, 2.02)), (END, (0.0, -7.7, 2.25), (-0.04, 0, 2.05)), lens=50)


# ---------- S4B: once a week ----------
def toilet_roll(name, loc, par=None, s=1.0, rot=(0, 0, 0)):
    """A roll standing on end, a little tipped to show the core, with the loose sheet hanging."""
    r = group(name, loc, par, rot)
    r.scale = (s,) * 3
    white, card, line = M("Tissue", (0.95, 0.95, 0.97), 0.85), M("Core", (0.55, 0.34, 0.14), 0.85), M("Perf", (0.62, 0.66, 0.74), 0.8)
    cyl(name + " roll", (0, 0, 0), 0.30, 0.46, white, r, bev=0.05)
    cyl(name + " core", (0, 0, 0.232), 0.115, 0.012, card, r, bev=0.003)
    cyl(name + " hole", (0, 0, 0.240), 0.082, 0.006, M("Core dark", (0.12, 0.07, 0.03), 0.9), r, bev=0)
    for q in (0.16, 0.235):
        tor(name + " wind", (0, 0, 0.231), q, 0.004, line, r)
    box(name + " sheet", (0.14, -0.298, -0.20), (0.27, 0.022, 0.52), white, r, bev=0.008)
    for z in (-0.20, -0.34):
        for k in range(5):
            box(name + " dot", (0.045 + k * 0.047, -0.312, z), (0.024, 0.004, 0.010), line, r, bev=0)
    return r


def day_card(name, day, loc, fill=(0.98, 0.97, 0.93), ink=INK, head=(0.20, 0.30, 0.52)):
    r = group(name, loc)
    g = group(name + " art", (0, 0, 0), r)
    g.scale = (1.30,) * 3
    plate(name + " shadow", (0.03, 0.08, -0.035), 0.62, 0.68, (0.42, 0.52, 0.66), g, t=0.03, bev=0.06)
    plate(name + " sheet", (0, 0, 0), 0.62, 0.68, fill, g, t=0.08, bev=0.06)
    plate(name + " head", (0, -0.035, 0.24), 0.60, 0.18, head, g, t=0.05, bev=0.025)
    for x in (-0.15, 0.15):
        ball(name + " ring", (x, -0.07, 0.25), 0.033, M("Car chrome", (0.75, 0.77, 0.82), 0.15, coat=1), g, seg=14)
    word(name + " day", day, (0, -0.06, -0.09), 0.235, ink, g, ex=0.012, bev=0.004, emit=0)
    return r


def S4B_week():
    END = 75
    begin(END, studio=True)
    studio_colour(add("studio"), (0.55, 0.70, 0.86), (0.78, 0.87, 0.96))
    spots = [(-0.90, 3.98), (0.0, 3.98), (0.90, 3.98), (-0.90, 3.07), (0.0, 3.07), (0.90, 3.07)]
    red = M("Cal red", RED, 0.3, 0.2, coat=0.6)
    for i, (x, z) in enumerate(spots):
        c = day_card(f"DAY{i}", DAYS[i], (x, 0, z))
        f = 4 + i * 6
        for q in (-1, 1):
            g = group("XBAR", (x, -0.16, z - 0.07))
            box("Cross bar", (0, 0, 0), (0.86, 0.05, 0.085), red, g, (0, R(q * 36), 0), bev=0.032)
            vis(g, f)
            a = f + (0 if q < 0 else 2)
            for d, sc_ in ((0, 1.7), (2, 0.9), (4, 1.0)):
                key(g, a + d, sc=(sc_,) * 3)
        key(c, f + 1, sc=1)
        key(c, f + 3, sc=0.93)
        key(c, f + 6, sc=1)
    plain = day_card("SUNPLAIN", "SUN", (0.0, 0, 2.16))
    vis(plain, 1, 46)
    sun = day_card("SUNBIG", "SUN", (0.30, -0.45, 2.00), (0.16, 0.72, 0.10), (0.01, 0.12, 0.01), (0.03, 0.38, 0.03))
    vis(sun, 46)
    for f, sc_ in ((46, 0.8), (48, 1.35), (52, 1.16), (56, 1.22), (END, 1.22)):
        key(sun, f, sc=(sc_,) * 3)
    icon = toilet_roll("ICON", (1.14, -0.55, 1.92), rot=(R(24), 0, 0))
    vis(icon, 48)
    for f, sc_ in ((48, 0.4), (52, 1.25), (56, 1.0), (END, 1.0)):
        key(icon, f, sc=(sc_,) * 3)
    s = add("sloth", scale=0.86)
    sloth_expression(s, "happy", look=(0.2, 0.2))
    s["SLOTH_arm_R_pivot"].rotation_euler = (R(-20), R(-24), 0)
    s["SLOTH_elbow_R_pivot"].rotation_euler = (R(-104), R(10), 0)
    toilet_roll("ARMROLL", (0.55, -0.50, 1.24), s.root, 0.92, (R(14), R(12), 0))
    s["SLOTH_arm_L_pivot"].rotation_euler = (0, R(14), 0)
    # one unhurried step after another
    for f in range(1, END + 1, 3):
        t = min(1, (f - 1) / 66)
        ph = t * math.tau * 2
        walking = 1 if t < 1 else 0
        key(s.root, f, (-2.25 + 1.45 * t, -0.5, abs(math.sin(ph)) * 0.06 * walking), (0, R(3.0 * math.sin(ph) * walking), 0))
        for side, q in (("L", 1), ("R", -1)):
            k = math.sin(ph) * q * walking
            rx(s[f"SLOTH_leg_{side}_pivot"], f, -24 * max(0, k), 0, 0)
            rx(s[f"SLOTH_knee_{side}_pivot"], f, 30 * max(0, k), 0, 0)
        rx(s["SLOTH_arm_L_pivot"], f, 16 * math.sin(ph) * walking, 14, 0)
    view((1, (0.0, -10.4, 2.2), (0.0, 0, 1.90)), (END, (0.08, -10.0, 2.2), (0.02, 0, 1.90)), lens=50)


# ---------- S4C: a third of him, gone ----------
def bathroom_scale():
    white, rubber = M("Scale white", (0.90, 0.92, 0.95), 0.2, coat=0.8), M("Scale pad", (0.16, 0.19, 0.24), 0.7)
    chrome = M("Car chrome", (0.75, 0.77, 0.82), 0.15, coat=1)
    box("Scale top", (0, -0.10, 0.19), (1.80, 1.25, 0.20), white, bev=0.10)
    box("Scale band", (0, -0.10, 0.10), (1.84, 1.29, 0.07), chrome, bev=0.03)
    for x in (-0.42, 0.42):
        box("Scale pad", (x, -0.14, 0.296), (0.60, 0.86, 0.025), rubber, bev=0.012)
        for k in range(5):
            box("Scale grip", (x, -0.46 + k * 0.16, 0.312), (0.46, 0.03, 0.012), chrome, bev=0.005)
    for x in (-0.74, 0.74):
        for y in (-0.60, 0.40):
            cyl("Scale foot", (x, y, 0.04), 0.11, 0.09, rubber, bev=0.02)
    cyl("Scale dial", (0, -0.70, 0.19), 0.085, 0.06, chrome, rot=(R(90), 0, 0), bev=0.015)
    ball("Scale lens", (0, -0.735, 0.19), (0.06, 0.012, 0.06), M("Car glass", (0.05, 0.13, 0.22), 0.05, coat=1), seg=20)


def S4C_weight():
    END = 75
    GO = 44  # "GAYAB!"
    begin(END, studio=True)
    studio_colour(add("studio"), (0.62, 0.76, 0.88), (0.84, 0.91, 0.97))
    bathroom_scale()
    # the readout
    led = group("BIGLED", (0.0, 0.0, 3.50))
    plate("Led case", (0, 0.06, 0), 1.96, 0.90, (0.20, 0.26, 0.36), led, t=0.14, bev=0.10)
    plate("Led trim", (0, 0.0, 0), 1.80, 0.76, (0.70, 0.75, 0.84), led, t=0.08, bev=0.07)
    plate("Led glass", (0, -0.035, 0), 1.66, 0.62, (0.006, 0.010, 0.016), led, t=0.06)
    for x in (-0.91, 0.91):
        for z in (-0.38, 0.38):
            ball("Led screw", (x, -0.02, z), 0.028, M("Car chrome", (0.75, 0.77, 0.82), 0.15, coat=1), led, seg=10)
    for t_, f0, f1, c, keys in (("6 KG", 1, GO + 2, (1, 0.10, 0.05), ((GO, 0), (GO + 2, -0.16))),
                                ("5 KG", GO + 2, GO + 4, (1, 0.62, 0.05), ((GO + 2, 0.14), (GO + 4, -0.14))),
                                ("4 KG", GO + 4, None, (0.12, 1, 0.25), ((GO + 4, 0.16), (GO + 6, -0.04), (GO + 8, 0)))):
        o = word("Kg " + t_, t_, (0, -0.08, 0), 0.50, c, led, ex=0.012, bev=0.004, emit=1.3)
        vis(o, f0, f1)
        for f, z in keys:
            key(o, f, (0, -0.08, z))
    for f, s_ in ((1, 1), (GO + 3, 1), (GO + 6, 1.14), (GO + 11, 1)):
        key(led, f, sc=s_)

    s = add("sloth", loc=(0, -0.05, 0.31))
    sloth_expression(s, "wide")
    for k, q in enumerate((-1, 1)):
        s[f"SLOTH_brow{k}_pivot"].rotation_euler.y = q * 0.50
        s[f"SLOTH_lid{k}_pivot"].rotation_euler = (-0.75, q * 0.22, 0)
        s[f"SLOTH_gaze{k}"].rotation_euler = (0.25, 0, 0)
    face_snap(s, 1)
    face_snap(s, GO - 1)
    sloth_expression(s, "happy", look=(0, -0.45))
    for k in (0, 1):  # wide open, looking down at his own tummy
        s[f"SLOTH_lid{k}_pivot"].rotation_euler.x = -0.85
    face_snap(s, GO + 1)
    # the belly: enormous, then suddenly not
    body, belly = s["Sloth body"], s["Sloth belly"]
    for o, fat, y in ((body, (1.85, 1.65, 1.0), 0.0), (belly, (1.95, 1.75, 1.12), -0.24)):
        l, b = Vector(o.location), Vector(o.scale)
        for f, k in ((1, 1), (GO - 1, 1), (GO, 1.05), (GO + 4, -0.12), (GO + 7, 0.07), (GO + 10, 0), (END, 0)):
            key(o, f, (l.x, l.y + (y * k if y else 0), l.z), sc=tuple(b[i] * (1 + (fat[i] - 1) * k) for i in range(3)))
    for side, q in (("L", 1), ("R", -1)):
        a, el = s[f"SLOTH_arm_{side}_pivot"], s[f"SLOTH_elbow_{side}_pivot"]
        al = Vector(a.location)
        for f, ry, out in ((1, 34, 0.20), (GO - 1, 34, 0.20), (GO + 4, 8, 0.0), (GO + 8, 18, 0.0), (END, 14, 0.0)):
            key(a, f, (al.x - q * out, al.y, al.z), (0, R(q * ry), 0))
        for f, ry in ((1, -12), (GO - 1, -12), (GO + 5, 0), (END, 0)):
            rx(el, f, 0, q * ry, 0)
    head = s["SLOTH_head_pivot"]
    for f, x, y in ((1, 0, 4), (18, 0, -4), (34, 0, 0), (GO, 0, 0), (GO + 8, 14, 0), (64, 14, 0), (68, -6, 0), (END, -8, 0)):
        rx(head, f, x, y, 0)
    # crouch, then so light he goes straight up
    for f, z, sc_ in ((1, 0.31, 1), (GO, 0.31, 1), (GO + 2, 0.24, 0.95), (GO + 6, 0.50, 1.05), (GO + 10, 0.31, 1), (64, 0.31, 1), (67, 0.22, 0.93), (70, 1.1, 1.08), (73, 3.2, 1.05), (END, 6.2, 1.0)):
        key(s.root, f, (0, -0.05, z), sc=(2 - sc_, 2 - sc_, sc_))

    # what he was, left behind as a flat grey shape
    ghost = group("GHOST", (0, 1.0, 0))
    fill = M("Ghost", (0.42, 0.52, 0.68), 1.0, 0.45)

    def flat(x, z, rx_, rz_, y=0.0):
        cyl("Ghost disc", (x, y, z), 1.0, 0.012, fill, ghost, rot=(R(90), 0, 0), bev=0).scale = (rx_, rz_, 1)

    flat(0, 1.34, 0.98, 0.86)           # belly
    flat(0, 2.40, 0.62, 0.58, 0.004)    # head
    for i, q in enumerate((-1, 1)):
        flat(q * 0.27, 0.56, 0.20, 0.34, 0.008 + i * 0.002)   # legs
    vis(ghost, GO)
    # the arrow and the figure
    green = M("Good green", (0.02, 0.45, 0.05), 0.3, 0.15, coat=0.6)
    arrow = group("ARROW", (-1.22, -0.5, 2.35))
    box("Arrow shaft", (0, 0, 0.30), (0.30, 0.14, 0.72), green, arrow, bev=0.06)
    prism("Arrow head", [(0, 0), (0, 0)] if False else [(-0.31, 0.0), (0.31, 0.0), (0.0, -0.44)], 0.14, green, arrow, 0.04).rotation_euler = (0, 0, R(90))
    vis(arrow, GO + 2)
    for f, z, sc_ in ((GO + 2, 2.75, 0.5), (GO + 6, 2.22, 1.15), (GO + 9, 2.38, 1.0), (58, 2.28, 1.0), (66, 2.35, 1.0)):
        key(arrow, f, (-1.22, -0.5, z), sc=sc_)
    pct = group("PCT33", (1.04, -0.75, 2.45))
    for dx, dz, c, y in ((0.025, -0.028, WHITE, 0.035), (0, 0, (0.02, 0.40, 0.05), -0.03)):
        word("Minus", "-33%", (dx, y, dz), 0.40, c, pct, ex=0.025, bev=0.012, emit=0.2)
    vis(pct, GO + 4)
    pop(pct, GO + 5)
    view((1, (0.0, -11.9, 1.5), (0.0, 0, 0.98)), (GO, (0.0, -11.6, 1.5), (0.0, 0, 0.98)), (END, (0.0, -11.4, 1.5), (0.0, 0, 0.98)), lens=50)


# ---------- S5: the delivery boy ----------
def bag_box(name, loc, par=None, s=1.0):
    r = group(name, loc, par)
    r.scale = (s,) * 3
    teal, yel = M("Cap teal", TEAL, 0.45), M("Cap yellow", YELLOW, 0.4)
    box(name + " body", (0, 0, 0), (0.92, 0.42, 0.72), teal, r, bev=0.08)
    box(name + " lid", (0, 0, 0.39), (0.96, 0.46, 0.14), yel, r, bev=0.05)
    spiral(name + " mark", (0, -0.235, -0.04), 0.23, yel, r, 0.032)
    for q in (-1, 1):
        tube(name + " strap", [(q * 0.30, 0, 0.42), (q * 0.24, 0, 0.66), (q * 0.14, 0, 0.70)], 0.032, M("Strap", INK, 0.5), r)
    return r


def spiral(name, loc, rad, m, par, thick):
    """A snail-shell spiral facing -y."""
    pts = []
    for i in range(46):
        t = i / 45
        a = t * math.tau * 2.4
        q = rad * (0.10 + 0.90 * t)
        pts.append((loc[0] + math.cos(a) * q, loc[1], loc[2] + math.sin(a) * q))
    return tube(name, pts, thick, m, par)


def studio_street(night=False):
    """A plain road with a footpath and a row of toy houses behind."""
    box("Ground", (0, 10, -0.2), (90, 80, 0.2), M("Sand", (0.62, 0.47, 0.30), 0.95), bev=0)
    box("Road", (0, -1.0, -0.09), (60, 6.4, 0.1), M("Road", (0.06, 0.065, 0.08), 0.85), bev=0)
    for i in range(30):
        box("Dash", (-22 + i * 1.5, -2.3, -0.035), (0.8, 0.09, 0.01), M("Dash", (0.9, 0.85, 0.6), 0.8), bev=0)
    for i in range(44):
        box("Kerb", (-22 + i * 1.0, 2.35, 0.0), (0.98, 0.3, 0.2), M("Kerb y", (0.95, 0.7, 0.05), 0.8) if i % 2 else M("Kerb k", (0.03, 0.03, 0.04), 0.8), bev=0.02)
    random.seed(17)
    cols = [(0.90, 0.42, 0.38), (0.30, 0.66, 0.68), (0.95, 0.70, 0.28), (0.60, 0.50, 0.85), (0.45, 0.72, 0.45), (0.95, 0.60, 0.68)]
    x, i = -12.0, 0
    while x < 12:
        w, h = random.uniform(1.6, 2.4), random.uniform(2.0, 3.6)
        m = M(f"House{i % 6}", cols[i % 6], 0.85)
        box("House", (x + w / 2, 8, h / 2), (w - 0.08, 2.0, h), m, bev=0.04)
        box("Roof", (x + w / 2, 8, h + 0.07), (w, 2.1, 0.14), M("Roof", (0.93, 0.9, 0.84), 0.8), bev=0.02)
        for a in (-0.22, 0.22):
            z = 1.35
            while z < h - 0.35:
                box("Win", (x + w / 2 + a * w, 6.98, z), (0.4, 0.05, 0.5), M("Win", (0.08, 0.2, 0.35), 0.15), bev=0)
                z += 1.0
        box("Door", (x + w / 2, 6.98, 0.45), (0.45, 0.05, 0.9), M("Door", (0.35, 0.18, 0.08), 0.6), bev=0)
        x += w
        i += 1


def S5_boy():
    END = 90
    begin(END)
    add("terrace")
    # Guttu holds the kit out
    rig, g = make_guttu((-1.12, 0.35, 0), 0.72, tiffin=False)
    rx(rig, 1, 0, 0, 16)
    w = g["Wing_L_pivot"]
    w.rotation_euler = (R(16), R(96), 0)
    held_cap = cap_shape("HELDCAP", None, (0.36, -0.14, 2.36), 0.95)
    held_bag = bag_box("HELDBAG", (0.36, -0.60, 0.90), None, 0.80)
    s = add("sloth", scale=0.95)
    sloth_expression(s, "sleepy", look=(-0.2, -0.1))
    wear = cap_on(s)
    worn_bag = bag_box("WORNBAG", (0, -0.47, 0.98), s.root, 0.84)
    vis(held_cap, 1, 26)
    vis(held_bag, 1, 26)
    vis(wear, 26)
    vis(worn_bag, 26)
    for f, x, z, a in ((1, 0.62, 3.6, 14), (8, 0.20, 2.4, -12), (16, 0.55, 1.3, 9), (23, 0.36, 0.20, -3), (26, 0.36, -0.14, 0), (28, 0.36, 0.04, 0), (30, 0.36, 0, 0)):
        key(s.root, f, (x, 0, z), (0, R(a), 0))
    for side, q in (("L", 1), ("R", -1)):
        a = s[f"SLOTH_arm_{side}_pivot"]
        for f, x, y in ((1, -10, 62), (16, -8, 48), (26, -4, 16), (30, -4, 12)):
            rx(a, f, x, q * y, 0)
        rx(s[f"SLOTH_leg_{side}_pivot"], 1, -30, 0, 0)
        rx(s[f"SLOTH_leg_{side}_pivot"], 27, 0, 0, 0)
        rx(s[f"SLOTH_knee_{side}_pivot"], 1, 40, 0, 0)
        rx(s[f"SLOTH_knee_{side}_pivot"], 27, 0, 0, 0)
    for f, sc_ in ((25, 1), (27, 0.9), (30, 1.0)):
        key(s.root, f, sc=(0.95 * (2 - sc_), 0.95 * (2 - sc_), 0.95 * sc_))

    # the three fast cuts, on a second sloth already on the scooter, off to one side
    X = 24.0
    ride_root = group("RIDE", (X, 0, 0))
    sco = add("scooter", loc=(0, 0, 0), parent=ride_root)
    r2 = add("sloth")
    ride(r2, sco)
    sloth_expression(r2, "sleepy")
    cap_on(r2)
    bpy.context.view_layer.update()
    # 1: he drops on to the seat
    z0 = r2.root.location.z
    y0 = r2.root.location.y
    x0 = r2.root.location.x
    for f, d in ((1, 0.9), (30, 0.75), (36, -0.07), (39, 0.05), (42, 0), (END, 0)):
        key(r2.root, f, (x0, y0, z0 + d))
    # 2: the helmet strap clicks shut under his chin
    bpy.context.view_layer.update()
    hp = r2["SLOTH_head_pivot"]
    strap = M("Strap", INK, 0.5)
    halves = []
    for q in (-1, 1):
        h = group(f"STRAP{q}", (0, 0, 0), hp)
        tube("Chin strap", [(q * 0.55, -0.20, 0.55), (q * 0.47, -0.47, 0.14), (q * 0.28, -0.60, -0.11), (q * 0.05, -0.645, -0.18)], 0.028, strap, h)
        box("Buckle", (q * 0.05, -0.66, -0.18), (0.095, 0.07, 0.11), M("Buckle", (0.95, 0.12, 0.05) if q > 0 else (0.02, 0.02, 0.03), 0.3), h, bev=0.018)
        vis(h, 45, 60)
        for f, dx, dz in ((45, q * 0.22, -0.06), (49, 0, 0), (50, -q * 0.01, 0.012), (52, 0, 0)):
            key(h, f, (dx, 0, dz))
        halves.append(h)
    for f, x in ((44, 0), (49, -9), (53, 4), (58, 0)):
        rx(hp, f, x, 0, 0)
    # 3: claws twist the throttle
    bpy.context.view_layer.update()
    grip = sco["SCOOTER_grip_R"].matrix_world.to_translation()
    hand = r2["SLOTH_hand_R_pivot"]
    for f, a in ((1, 0), (60, 0), (66, -14), (71, 6), (76, -20), (81, -14), (86, -22), (END, -20)):
        rx(hand, f, a, 0, 0)
    cuff = group("THROTTLE", tuple(grip))
    cyl("Throttle", (0.04, 0, 0), 0.085, 0.34, M("Throttle", YELLOW, 0.4), cuff, rot=(0, R(90), 0), bev=0.03)
    for a in range(6):
        box("Rib", (0.04, math.cos(a * math.tau / 6) * 0.085, math.sin(a * math.tau / 6) * 0.085), (0.32, 0.03, 0.03), M("Strap", INK, 0.5), cuff, (R(a * 60), 0, 0), bev=0.008)
    for f, a in ((60, 0), (66, 70), (71, 20), (76, 100), (81, 80), (86, 120), (END, 110)):
        rx(cuff, f, a, 0, 0)
    # seat from the side, chin, hand
    bpy.context.view_layer.update()
    chin = hp.matrix_world.to_translation() + Vector((0, -0.55, 0.05))
    seat = Vector((X, 0.15, 1.05))
    c1a, c1b = (seat + Vector((-5.2, -3.4, 0.9)), seat + Vector((0, 0, 0.35)))
    c2a, c2b = chin + Vector((0, -3.1, -0.05)), chin + Vector((0, 0, 0.10))
    c3b = grip + Vector((-0.38, 0, 0.42))
    c3a = c3b + Vector((0.85, -4.4, 0.45))
    c, t = view((1, (0.25, -10.2, 2.4), (0.0, 0, 1.70)), (30, (0.15, -9.4, 2.35), (0.0, 0, 1.65)),
                (31, tuple(c1a), tuple(c1b)), (45, tuple(c1a + Vector((0.25, 0.1, 0))), tuple(c1b)),
                (46, tuple(c2a), tuple(c2b)), (60, tuple(c2a + Vector((0, 0.3, 0))), tuple(c2b)),
                (61, tuple(c3a), tuple(c3b)), (END, tuple(c3a + Vector((-0.05, 0.3, -0.03))), tuple(c3b)), lens=46)
    steady(c)
    steady(t)


# ---------- S6: SLOWMATO ----------
def brand_board(loc, s=1.0):
    r = group("BRAND", loc)
    r.scale = (s,) * 3
    teal, yel = M("Cap teal", TEAL, 0.45), M("Cap yellow", YELLOW, 0.4)
    box("Brand rim", (0, 0.06, 0), (3.50, 0.20, 1.24), yel, r, bev=0.12)
    box("Brand face", (0, -0.02, 0), (3.30, 0.18, 1.04), teal, r, bev=0.08)
    word("Brand shadow", "SLOWMATO", (0.03, -0.12, -0.035), 0.55, INK, r, ex=0.03, bev=0.012, emit=0)
    word("Brand", "SLOWMATO", (0, -0.18, 0), 0.55, YELLOW, r, ex=0.07, bev=0.018, emit=0.35)
    # the shell on top
    cyl("Shell disc", (0, 0.05, 1.02), 0.50, 0.14, yel, r, rot=(R(90), 0, 0), bev=0.05)
    spiral("Shell", (0, -0.06, 1.02), 0.40, teal, r, 0.052)
    for q in (-1.5, 1.5):
        cyl("Brand post", (q, 0.14, -1.9), 0.09, 2.8, M("Post", (0.5, 0.55, 0.65), 0.3), r)
    return r


def flame(loc, s, ph, f0, f1, par=None):
    """Curling tongues of fire: red outside, orange, then yellow at the heart."""
    r = group("FLAME", loc, par)
    random.seed(int(ph * 100) + 7)
    cols = ((0.95, 0.04, 0.0), (1, 0.32, 0.0), (1, 0.80, 0.05))
    for k, (h, w, y) in enumerate(((1.20, 0.23, 0.05), (0.90, 0.17, -0.05), (0.55, 0.11, -0.14))):
        m = M(f"Flame{k}", cols[k], 0.6, 1.5)
        for dx, hh, bend in ((0, 1.0, 0.16), (-w * 0.95, 0.62, -0.22), (w * 0.95, 0.70, 0.24)):
            H = h * hh
            o = tube("Tongue", [(dx * 0.5, y, 0.0), (dx, y, H * 0.28), (dx + bend * 0.7, y, H * 0.62), (dx - bend * 0.3, y, H * 0.84), (dx + bend * 0.6, y, H)], 1, m, r)
            for p, q in zip(o.data.splines[0].points, (w * 0.7, w, w * 0.6, w * 0.25, 0.004)):
                p.radius = q
    for f in range(f0, f1 + 1, 2):
        a = math.sin(f * 1.9 + ph)
        b = math.sin(f * 2.7 + ph * 2)
        key(r, f, rot=(0, R(22 + 12 * b), 0), sc=(s * (1 - 0.18 * a) * (1 if (f // 4) % 2 else -1), s, s * (1 + 0.30 * a)))
    return r


def no_mirrors(sco):
    for o in list(sco.parts):
        if o.name.startswith("Scooter mirror"):
            sco.parts.remove(o)
            bpy.data.objects.remove(o)


def S6_slowmato():
    END = 75
    begin(END)
    studio_street()
    board = brand_board((0, 2.6, 4.75), 1.02)
    for f, z, sc_ in ((1, 11.0, 1.02), (2, 9.5, 1.02), (4, 4.55, 1.02), (7, 4.95, 1.02), (10, 4.75, 1.02)):
        key(board, f, (0, 2.6, z))
    rig = group("RIG", (-0.55, -0.3, 0.0), None, (0, 0, R(-76)))
    sco = add("scooter", parent=rig)
    no_mirrors(sco)
    s = add("sloth")
    ride(s, sco)
    sloth_expression(s, "happy")
    cap_on(s)
    shades(s)
    bag_box("SBAG", (0, 0.45, 1.25), s.root, 0.8)
    lift = sco["SCOOTER_lift_pivot"]
    l = tuple(lift.location)
    for f, a in ((1, 0), (7, 0), (8, 3), (14, -40), (18, -30), (20, -34), (32, -37), (44, -32), (56, -37), (END, -34)):
        key(lift, f, (l[0], l[1], l[2] + 0.34 * (1 - math.cos(R(a))) + (0.04 if a < 0 else 0)), rot=(R(a), 0, 0))
    wr = sco["SCOOTER_wheel_rear_pivot"]
    for f in range(1, END + 1, 1):
        rx(wr, f, max(0, f - 7) * 47, 0, 0)
    head = s["SLOTH_head_pivot"]
    for f, x, y in ((1, 0, 0), (8, 6, 0), (16, 12, -6), (24, 17, -4), (40, 13, 3), (56, 17, -4), (END, 14, 0)):
        rx(head, f, x, y, 62)
    # fire behind him, along the road
    random.seed(2)
    for i, (x, y, sz) in enumerate(((1.05, 0.75, 1.30), (1.55, 0.95, 1.05), (0.60, 1.25, 1.00), (1.75, 0.45, 0.80), (-1.35, 1.2, 0.75), (-0.55, 1.6, 0.95), (1.20, -0.25, 0.60))):
        fl = flame((x, y, 0.0), sz, i * 1.3, 8, END)
        vis(fl, 8)
    spark = M("Spark", (1, 0.85, 0.2), 0.4, 3.0)
    for i in range(34):
        f = 8 + i * 2
        if f > END - 4:
            f = 8 + (i * 7) % 58
        o = box(f"Spark{i}", (0, 0, 0), (0.24, 0.025, 0.025), spark, bev=0)
        q = 1 if i % 3 else -1
        a = random.uniform(0.1, 1.2)
        p0 = Vector((0.45, 0.45, 0.12))
        p1 = p0 + Vector((q * math.cos(a) * random.uniform(0.9, 1.9), random.uniform(-1.2, 0.5), math.sin(a) * random.uniform(0.6, 1.6)))
        vis(o, f, min(END, f + 9))
        key(o, f, tuple(p0), (0, -q * a, 0), 1)
        key(o, f + 9, tuple(p1), (0, -q * a, 0), 0.4)
    view((1, (0.1, -8.0, 0.95), (0.0, 0, 2.30)), (8, (0.05, -7.7, 0.9), (0.0, 0, 2.30)), (END, (-0.20, -7.1, 0.85), (0.0, 0, 2.30)), lens=42)


# ---------- S7: the truth ----------
def snail(loc, s=1.0):
    r = group("SNAIL", loc)
    r.scale = (s,) * 3
    skin, shell, line = M("Snail skin", (0.55, 0.72, 0.22), 0.45, coat=0.4), M("Snail shell", (0.80, 0.30, 0.05), 0.35, coat=0.6), M("Snail line", (0.30, 0.09, 0.02), 0.5)
    ball("Snail foot", (-0.05, 0, 0.10), (0.62, 0.20, 0.11), skin, r)
    ball("Snail shellb", (-0.18, 0, 0.48), (0.40, 0.24, 0.40), shell, r)
    spiral("Snail spiral", (-0.18, -0.245, 0.48), 0.29, line, r, 0.035)
    neck = group("SNAILNECK", (0.40, 0, 0.16), r)
    tube("Snail neck", [(-0.08, 0, 0.0), (0.08, 0, 0.12), (0.12, 0, 0.34)], 0.12, skin, neck)
    head = group("SNAILHEAD", (0.12, 0, 0.42), neck)
    ball("Snail head", (0, 0, 0), 0.17, skin, head)
    for y in (-0.08, 0.08):
        tube("Stalk", [(0.0, y, 0.10), (0.07, y * 1.3, 0.28), (0.12, y * 1.5, 0.38)], 0.028, skin, head)
        ball("Seye", (0.13, y * 1.6, 0.42), 0.085, M("Eye white", WHITE, 0.25, 0.3), head, seg=16)
        ball("Spup", (0.19, y * 1.6 - 0.055, 0.43), 0.04, M("Eye black", INK, 0.15), head, seg=10)
    tube("Smouth", [(0.10, -0.14, -0.05), (0.14, -0.12, -0.08), (0.17, -0.08, -0.04)], 0.012, line, head)
    return r, neck, head


def S7_das_minute():
    END = 90
    begin(END)
    studio_street()
    brand_board((-0.55, 2.0, 3.55), 0.66)
    rig, g = make_guttu((-1.55, 0.45, -0.04), 0.66, tiffin=False)
    rx(rig, 1, 0, 0, 12)
    w = g["Wing_L_pivot"]
    w.rotation_euler = (R(14), R(150), 0)
    h = g["Head_pivot"]
    h.rotation_euler = (R(0), 0, R(6))
    srig = group("SRIG", (0.35, -0.15, -0.04), None, (0, 0, R(80)))
    sco = add("scooter", scale=0.86, parent=srig)
    s = add("sloth", scale=0.86)
    ride(s, sco)
    sloth_expression(s, "sleepy")
    cap_on(s)
    shades(s)
    bag_box("SBAG", (0, 0.45, 1.25), s.root, 0.8)
    rx(s["SLOTH_head_pivot"], 1, 0, 0, -62)  # he faces us
    bpy.context.view_layer.update()
    key(srig, 1, (0.35, -0.15, -0.04))
    key(srig, END, (0.45, -0.15, -0.04))
    steady(srig)
    for q in ("front", "rear"):
        p = sco[f"SCOOTER_wheel_{q}_pivot"]
        key(p, 1, rot=(0, 0, 0))
        key(p, END, rot=(R(20), 0, 0))
    # the snail overtakes, then looks back at him
    sn, neck, head = snail((-1.35, -1.75, -0.03), 0.82)
    for f in range(1, END + 1, 3):
        t = min(1, max(0, (f - 10) / 70))
        key(sn, f, (-1.25 + 2.35 * t, -1.75, -0.03), sc=(0.82 * (1 + 0.05 * math.sin(f * 0.6)), 0.82, 0.82))
    for f, a in ((1, 0), (57, 0), (64, 180), (END, 180)):
        rx(head, f, 0, 0, -a)
    for f, sz in ((1, 1), (57, 1), (66, 1.55), (END, 1.55)):
        key(neck, f, sc=(1, 1, sz))
        key(head, f, sc=(sz ** 0.6, sz ** 0.6, sz ** 0.6 / sz ** 0.9))
    view((1, (0.0, -12.5, 2.1), (0.0, 0, 1.45)), (END, (0.0, -12.3, 2.1), (0.0, 0, 1.45)), lens=50)


# ---------- the gali ----------
def gali_set():
    g = add("gali")
    for o in list(g.parts):
        n = base(o.name)
        if n in ("H", "Hc", "door", "win", "sill") and o.matrix_world.translation.y > 5.5:
            g.parts.remove(o)
            bpy.data.objects.remove(o)
        elif n == "Name plate":
            o.location.z = 3.50
            o.location.y = -0.1
        elif n == "Name":
            o.location.z = 3.49
            o.location.y = -0.17
    for x in (-0.95, 0.95):
        cyl("Sign post", (x, 0.02, 3.05), 0.05, 0.5, M("Post", (0.5, 0.55, 0.65), 0.3))
    return g


def order_picture():
    out = HERE / "ui" / "order.png"
    out.parent.mkdir(exist_ok=True)
    im = Image.new("RGB", (710, 1530), (255, 247, 225))
    d = ImageDraw.Draw(im)
    F = lambda n: ImageFont.truetype(FONT, n)
    d.rectangle((0, 0, 710, 250), fill=(0, 140, 140))
    d.text((355, 130), "SLOWMATO", font=F(112), fill=(255, 205, 40), anchor="mm")
    d.polygon([(355, 330), (115, 690), (595, 690)], fill=(225, 135, 35))
    for x, y in ((300, 520), (420, 580), (350, 450), (250, 620), (470, 640)):
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(250, 190, 90))
    d.text((355, 805), "1 SAMOSA", font=F(128), fill=(30, 25, 45), anchor="mm")
    d.rounded_rectangle((30, 920, 680, 1450), 60, fill=(20, 22, 45))
    d.text((355, 1070), "10", font=F(285), fill=(255, 205, 40), anchor="mm")
    d.text((355, 1320), "MIN", font=F(210), fill="white", anchor="mm")
    im.save(out)
    return out


PHONE_AT, PHONE_S = Vector((0.60, -3.05, 1.18)), 0.76


def hand_phone(png):
    p = add("phone", loc=tuple(PHONE_AT), rot=(0, 0, 0), scale=PHONE_S)
    screen(p, png)
    return p.root


def local(pivot, world):
    bpy.context.view_layer.update()
    return pivot.matrix_world.inverted() @ Vector(world)


PX = -0.30  # where every age stands


def boy_at(sc_, name, teen=False):
    b = add("gupta_boy", loc=(PX, -2.6, 0), scale=sc_)
    boy_expression(b, "bored" if teen else "excited", look=(0.35, -0.35))
    b["BOY_moustache_pivot"].scale = (1, 1, 1) if teen else (0.001,) * 3
    return b


def uncle_at(young):
    u = add("gupta_uncle", loc=(PX, -2.55, 0), scale=0.93)
    if young:
        uncle_young(u)
    uncle_expression(u, "reading" if young else "worried", look=(0.4, -0.35))
    return u


def backdrop(name, colour, sun, sun_at):
    r = group(name)
    box(name + " sky", (0, 14, 8), (44, 0.1, 30), M(name + " sky", colour, 1, 0.75), r, bev=0)
    ball(name + " sun", (sun_at[0], 13.6, sun_at[1]), 0.85, M(name + " sun", sun, 0.8, 1.2), r, seg=24)
    return r


def parcels(x):
    """The orders that never left, stacked higher than is sensible."""
    random.seed(33)
    r = group("PILE", (x, 0, 0))
    card = [M(f"Card{i}", c, 0.85) for i, c in enumerate(((0.55, 0.33, 0.13), (0.68, 0.45, 0.20), (0.45, 0.26, 0.10)))]
    tape, label_ = M("Cap teal", TEAL, 0.45), M("Cal cell", WHITE, 0.7)

    def parcel(px, z, w, h, i, a=0.0):
        g = group("Parcel", (px, 0, z + h / 2), r, (0, 0, a))
        box("Parcel box", (0, 0, 0), (w, 0.62, h - 0.012), card[i % 3], g, bev=0.035)
        box("Parcel tape", (-w * 0.22, -0.315, 0), (0.09, 0.015, h - 0.03), tape, g, bev=0.005)
        box("Parcel label", (w * 0.17, -0.318, -0.02), (0.22, 0.012, 0.17), label_, g, bev=0.005)
        for k in range(3):
            box("Parcel line", (w * 0.17, -0.327, 0.025 - k * 0.042), (0.15 - k * 0.025, 0.004, 0.016), M("Strap", INK, 0.5), g, bev=0)

    i, z = 0, 0.0
    for h, n in ((0.52, 2), (0.50, 2), (0.46, 2), (0.50, 2), (0.42, 1), (0.34, 1)):
        for k in range(n):
            w = 0.58 if n == 2 else 0.78 - 0.1 * (z > 2.2)
            parcel((0.30 + k * 0.60 if n == 2 else 0.62) + random.uniform(-0.035, 0.035), z, w, h, i, random.uniform(-0.07, 0.07))
            i += 1
        if z < 1.4:
            parcel(1.48, z, 0.50, h, i + 1, random.uniform(-0.1, 0.1))
        z += h
    return r


def S8_ages():
    END = 150
    begin(END)
    gali_set()
    png = order_picture()
    skies = (("BOY", (0.20, 0.55, 1.0), (1, 0.85, 0.1), (1.9, 6.2), 1, 48), ("TEEN", (1.0, 0.42, 0.08), (1, 0.75, 0.15), (1.0, 5.0), 48, 78),
             ("MID", (0.38, 0.12, 0.55), (1, 0.30, 0.15), (-1.7, 4.3), 78, 102), ("OLD", (0.03, 0.05, 0.16), (0.90, 0.93, 1), (-1.8, 6.4), 126, None))
    for n, c, sun, at, f0, f1 in skies:
        vis(backdrop(n, c, sun, at), 1 if n == "BOY" else f0, f1)
    phone = hand_phone(png)
    vis(phone, 1, 102)
    phone2 = hand_phone(png)
    vis(phone2, 126)
    hold = PHONE_AT + Vector((-0.31, -0.02, -0.50))  # where the right hand grips it
    low = PHONE_AT + Vector((-0.27, -0.06, -0.20))

    def show(m, f0, f1):
        vis(m.root, f0, f1)

    # boy
    b = boy_at(1.0, "boy")
    bp = b["BOY_body_pivot"]
    boy_hands(b, (-0.36, -0.12, 0.02), tuple(local(bp, hold)))
    bpy.context.view_layer.update()
    show(b, 1, 48)
    rt = tuple(b["BOY_elbow_R_pivot"].rotation_euler)
    for f, d in ((1, 0), (12, 0), (14, 0.14), (17, 0), (22, 0.10), (25, 0)):
        key(b["BOY_elbow_R_pivot"], f, rot=(rt[0] + d, rt[1], rt[2]))
    # teenager
    t = boy_at(1.27, "teen", teen=True)
    tp = t["BOY_body_pivot"]
    boy_hands(t, (-0.34, -0.10, 0.02), tuple(local(tp, hold)))
    show(t, 48, 78)
    # middle age
    m = uncle_at(True)
    uncle_hands(m, (-0.55, -0.10, 0.02), tuple(local(m["UNCLE_body_pivot"], hold)))
    show(m, 78, 102)
    # old, with a stick
    o = uncle_at(False)
    op = o["UNCLE_body_pivot"]
    uncle_hands(o, tuple(local(op, (PX - 0.74, -2.95, 1.05))), tuple(local(op, hold)))
    show(o, 126, None)
    rx(o.root, 126, 7, 0, 0)
    wood = M("Stick", (0.30, 0.14, 0.04), 0.5, coat=0.4)
    stick = group("STICK")
    tube("Stick", [(PX - 0.95, -3.05, 0.02), (PX - 0.80, -3.02, 0.65), (PX - 0.74, -3.0, 1.10), (PX - 0.68, -3.0, 1.22), (PX - 0.58, -3.0, 1.15)], 0.055, wood, stick)
    vis(stick, 126)
    rx(o["UNCLE_head_pivot"], 126, 4, 0, 0)

    # quick cut: Guttu, bored, leaning on everything he has not delivered
    X = 40.0
    parcels(X + 0.20)
    box("Nap floor", (X, 2, -0.12), (30, 24, 0.2), M("Nap floor", (0.30, 0.16, 0.34), 0.9), bev=0)
    sky = backdrop("NAP", (0.55, 0.30, 0.65), (1, 0.6, 0.2), (-1.3, 4.6))
    sky.location.x = X
    rig, gt = make_guttu((X - 0.68, -0.15, 0), 0.82, mood="smug", tiffin=False)
    gt["Wing_L_pivot"].rotation_euler = (R(14), R(108), 0)
    rx(gt["Head_pivot"], 1, 4, 9, 0)
    for f, a in ((1, 5), (102, 5), (116, 7), (125, 6)):
        rx(rig, f, 0, a, 0)

    cam = ((0.0, -10.4, 1.9), (0.0, -1.5, 1.05))
    near = ((0.0, -10.0, 1.88), (0.0, -1.5, 1.05))
    nap = ((X - 0.12, -10.4, 2.1), (X - 0.02, 0, 1.40))
    nap2 = ((X - 0.02, -10.0, 2.05), (X - 0.02, 0, 1.40))
    c, t = view((1, *cam), (47, *near), (48, *cam), (77, *near), (78, *cam), (101, *near), (102, *nap), (125, *nap2), (126, *cam), (END, *near), lens=LENS)
    steady(c)
    steady(t)


# ---------- S9: the delivery ----------
def stale_samosa(loc):
    """An open paper bag; in it a samosa with cobwebs and a plant growing out."""
    r = group("BAG", loc)
    kraft = M("Kraft", (0.62, 0.40, 0.18), 0.9)
    box("Bag back", (0, 0.26, 0.10), (0.96, 0.04, 0.74), kraft, r, bev=0.008)
    box("Bag front", (0, -0.26, -0.11), (0.96, 0.04, 0.32), kraft, r, bev=0.008)
    for q in (-1, 1):
        box("Bag side", (q * 0.47, 0, -0.02), (0.04, 0.52, 0.50), kraft, r, bev=0.008)
    box("Bag floor", (0, 0, -0.27), (0.96, 0.52, 0.04), kraft, r, bev=0.008)
    spiral("Bag mark", (0, -0.29, -0.11), 0.11, M("Cap teal", TEAL, 0.45), r, 0.020)
    add("samosa", loc=(0, 0.04, -0.04), scale=0.90, parent=r)
    web = M("Web", (0.92, 0.94, 0.98), 0.6, 0.5)
    hub = Vector((-0.27, -0.35, 0.25))
    ends = [(-0.47, -0.27, 0.47), (-0.47, -0.27, 0.05), (-0.20, -0.30, 0.50), (-0.02, -0.33, 0.40), (-0.05, -0.34, 0.06), (-0.40, -0.29, -0.04)]
    for e in ends:
        tube("Thread", [tuple(hub), e], 0.0065, web, r)
    for k in (0.40, 0.72):
        pts = [tuple(hub + (Vector(e) - hub) * k) for e in (ends[0], ends[2], ends[3], ends[4], ends[5], ends[1], ends[0])]
        for a, b in zip(pts, pts[1:]):
            tube("Ring", [a, b], 0.0055, web, r)
    for a, b in (((0.14, -0.20, 0.30), (0.47, -0.27, 0.46)), ((0.22, -0.25, 0.15), (0.47, -0.28, 0.20)), ((0.10, -0.18, 0.36), (0.45, 0.24, 0.47)), ((0.18, -0.23, 0.20), (0.47, -0.27, 0.46))):
        tube("Thread", [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.02, (a[2] + b[2]) / 2 - 0.05), b], 0.0065, web, r)
    stem, leafm = M("Stem", (0.05, 0.32, 0.03), 0.7), M("Sprout", (0.18, 0.78, 0.05), 0.5, 0.12)
    tube("Stem", [(0.02, -0.06, 0.36), (0.05, -0.08, 0.55), (-0.02, -0.09, 0.68), (0.02, -0.09, 0.79)], 0.026, stem, r)
    for x, z, a in ((-0.13, 0.66, 28), (0.15, 0.76, -30), (-0.06, 0.86, 62), (0.10, 0.56, -12)):
        ball("Sprout leaf", (x, -0.09, z), (0.14, 0.04, 0.07), leafm, r, (0, R(a), 0), seg=18)
    return r


def teeth():
    r = group("TEETH")
    gum, white = M("Gum", (0.85, 0.20, 0.26), 0.35, 0.08, coat=0.6), M("Tooth", (0.97, 0.95, 0.86), 0.2, 0.25, coat=0.8)
    for z0, up in ((0.075, -1), (-0.075, 1)):
        arc = [(math.cos(a) * 0.19, -math.sin(a) * 0.12, z0) for a in [R(q) for q in (0, 30, 60, 90, 120, 150, 180)]]
        tube("Gums", arc, 0.048, gum, r)
        for q in (22, 46, 70, 92, 114, 138, 160):
            a = R(q)
            box("Tooth", (math.cos(a) * 0.19, -math.sin(a) * 0.145, z0 + up * 0.055), (0.052, 0.04, 0.075), white, r, (0, 0, -(a - math.pi / 2)), bev=0.012)
    return r


def S9_rating():
    END = 180
    begin(END)
    CUT = 150
    world = group("GALIWORLD")
    before = set(bpy.data.objects)
    gali_set()
    vis(backdrop("EVE", (0.55, 0.30, 0.45), (1, 0.6, 0.2), (1.9, 5.8)), 1)
    u = add("gupta_uncle", loc=(0.74, -2.5, 0), rot=(0, 0, -8), scale=0.93)
    uncle_expression(u, "relieved", look=(0, 0))
    uncle_face(u, 66, "reading", (-0.55, -0.6))   # the samosa
    uncle_face(u, 88, "worried", (-0.62, 0.05))   # then the sloth
    uncle_face(u, 105, "scream", (-0.45, -0.3))
    uncle_face(u, 122, "worried", (-0.2, -0.7))
    mouth = u["UNCLE_mouth_pivot"]
    for f, sc_ in ((110, (0.9, 1, 1.1)), (118, (0.55, 1, 0.45)), (CUT, (0.55, 1, 0.45))):
        key(mouth, f, sc=sc_)
    op = u["UNCLE_body_pivot"]
    uncle_hands(u, tuple(local(op, (0.00, -2.9, 1.12))), tuple(local(op, (1.45, -2.6, 0.95))))
    uh = u["UNCLE_head_pivot"]
    for f, x, z in ((1, 0, 0), (58, 0, 0), (70, 9, -8), (86, 9, -8), (94, 0, -16), (105, -6, -14), (112, 6, -10), (CUT, 6, -10)):
        rx(uh, f, x, 0, z)

    s = add("sloth", rot=(0, 0, 8))
    sloth_expression(s, "sleepy", look=(0.35, 0))
    cap_on(s)
    # one slow foot first, then the rest of him
    for f, x, z in ((1, -3.9, 0), (28, -2.9, 0), (32, -2.35, 0.0), (40, -1.75, 0.05), (50, -1.15, 0), (62, -0.80, 0), (CUT, -0.80, 0)):
        key(s.root, f, (x, -2.55, z))
    for f, x, y in ((28, 0, 0), (34, -30, -18), (42, 0, 0), (48, -22, -10), (55, 0, 0)):
        rx(s["SLOTH_leg_R_pivot"], f, x, y, 0)
    for f, x, y in ((34, 0, 0), (41, -26, 10), (49, 0, 0)):
        rx(s["SLOTH_leg_L_pivot"], f, x, y, 0)
    # one slow foot, all on its own, before the rest of him
    spare = add("sloth")
    foot = spare["SLOTH_leg_R_pivot"]
    bpy.context.view_layer.update()
    foot.parent = None
    foot.matrix_parent_inverse = Matrix()
    for o in list(spare.parts):
        if o is not foot and o not in foot.children_recursive:
            spare.parts.remove(o)
            bpy.data.objects.remove(o)
    foot.scale = (1.15,) * 3
    for f, x, z, a in ((1, -3.2, 0.9, -70), (10, -2.45, 0.92, -70), (20, -2.02, 0.95, -66), (27, -1.92, 0.80, -40), (31, -1.95, 0.80, -30), (35, -2.3, 0.80, -30)):
        key(foot, f, (x, -2.55, z), (0, R(a), 0))
    vis(foot, 1, 34)
    vis(s.root, 30)
    bag = stale_samosa((0, 0, 0))
    B = Vector((-0.02, -3.05, 1.12))
    for f, p in ((1, (-4.6, -3.0, 0.9)), (30, (-3.0, -3.0, 0.9)), (50, (-0.7, -3.0, 0.95)), (60, tuple(B)), (CUT, tuple(B))):
        key(bag, f, p)
    bpy.context.scene.frame_set(60)
    bpy.context.view_layer.update()
    a, e = s["SLOTH_arm_R_pivot"], s["SLOTH_elbow_R_pivot"]
    body = s["SLOTH_body_pivot"]
    tgt = body.matrix_world.inverted() @ Vector((B.x - 0.36, B.y + 0.12, B.z - 0.30))
    reach(a, e, 0.75, tgt, bend=(1, 0, -0.5))
    good = (tuple(a.rotation_euler), tuple(e.rotation_euler))
    bpy.context.scene.frame_set(1)
    for f, k in ((1, 0), (20, 0), (50, 1), (CUT, 1)):
        key(a, f, rot=good[0] if k else (R(-30), R(-20), 0))
        key(e, f, rot=good[1] if k else (R(-30), 0, 0))
    h = s["SLOTH_head_pivot"]
    for f, x, z in ((1, 0, 0), (50, 0, 0), (64, 6, 12), (96, -4, 16), (132, -4, 14), (135, -4, 0), (CUT, -4, 0)):
        rx(h, f, x, 0, z)

    # the teeth fall out
    t = teeth()
    mx = 0.74 - 0.03
    vis(t, 105)
    for f, p, r_, sc_ in ((105, (mx, -3.0, 2.02), (0, 0, 0), 0.75), (109, (mx - 0.06, -3.3, 1.75), (20, 10, 0), 1.05), (117, (mx - 0.42, -3.7, 0.12), (-6, 40, 8), 1.15),
                          (122, (mx - 0.56, -3.75, 0.55), (30, -15, 0), 1.15), (127, (mx - 0.68, -3.8, 0.11), (0, 8, 0), 1.15), (131, (mx - 0.74, -3.8, 0.24), (8, -8, 0), 1.15), (135, (mx - 0.78, -3.8, 0.11), (0, 0, 0), 1.15)):
        key(t, f, p, [R(x) for x in r_], sc_)
    # the gurgle: cheeks, crossed legs, twitch
    sloth_face = ["SLOTH_lid0_pivot", "SLOTH_lid1_pivot", "SLOTH_brow0_pivot", "SLOTH_brow1_pivot", "SLOTH_cheek_L_pivot", "SLOTH_cheek_R_pivot", "SLOTH_smile_pivot", "SLOTH_press_pivot", "SLOTH_grin_pivot"]

    def snap(f):
        for n in sloth_face:
            o = s[n]
            key(o, f, tuple(o.location), tuple(o.rotation_euler), tuple(o.scale))

    snap(1)
    snap(134)
    sloth_expression(s, "holding")
    for n in ("L", "R"):
        s[f"SLOTH_cheek_{n}_pivot"].scale = (1.6,) * 3
    snap(137)
    for side, q in (("L", 1), ("R", -1)):
        lg = s[f"SLOTH_leg_{side}_pivot"]
        key(lg, 134, rot=(0, 0, 0))
        key(lg, 141, rot=(R(-8 - 12 * q), R(-q * 24), 0))
    for k in (0, 1):  # one glance at us
        g = s[f"SLOTH_gaze{k}"]
        gx, gy, gz = tuple(g.rotation_euler)
        key(g, 137, rot=(gx, gy, gz))
        key(g, 141, rot=(gx, gy, gz - 0.35))
        key(g, CUT, rot=(gx, gy, gz - 0.35))

    # everything so far belongs to the gali: hide it all at the cut
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        if o.parent is None:
            o.parent = world
    vis(world, 1, CUT)

    hroot, hs = hook_set(CUT, END, ref=END)
    hide(hroot, 1, True)
    hide(hroot, CUT, False)
    wide = ((0.0, -12.6, 2.05), (0.0, -1.5, 1.50))
    wide2 = ((0.0, -11.9, 2.0), (0.0, -1.5, 1.48))
    far = ((0.0, -8.0, 0.80), (0.0, 0.0, 0.80))
    c, t = view((1, *wide), (CUT - 1, *wide2), (CUT, *far), (CUT + 9, (0.0, -5.4, 0.80), (0.0, 0.0, 0.80)), (END, *HOOK_A), lens=LENS)
    steady(c)
    steady(t)


SHOTS = [f for n, f in list(globals().items()) if n[0] == "S" and n[1:2].isdigit()]
if __name__ == "__main__":
    for f in SHOTS:
        if len(sys.argv) < 2 or f.__name__.split("_")[0] in sys.argv[1:]:
            f()
            save(HERE, f.__name__)
