"""Shots for "Ek kagaz ko 42 baar fold karo". Built from script.md and build_sheet.md.

Frame numbers are SOURCE frames (30 per second), the same ones episode.json uses.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *
import models as M

RED, GOLD, BLUE = (0.88, 0.04, 0.12), (1, 0.65, 0.02), (0.02, 0.30, 0.85)


def terrace():
    t = add("terrace")
    for o in t.all("Tank"):
        if abs(o.matrix_world.translation.x) < 5:
            t.parts.remove(o)
            bpy.data.objects.remove(o)


def form(name, w=2.4, par=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """The permit form, facing -y."""
    o = M.panel(name, w, w * 1020 / 720, bpy.data.materials.get("Form") or M.picmat("Form", M.form_picture(), 0.85), par, loc, rot)
    # a blank back, so the writing never shows mirrored
    h = w * 1020 / 720
    b = box(name + " back", (0, 0.008, 0), (w, 0.010, h), paper(), o, bev=0)
    return o


def paper():
    return bpy.data.materials.get("Paper plain") or mat("Paper plain", (0.93, 0.88, 0.76), 0.85)


def slab(name, w, h, t, par=None, loc=(0, 0, 0)):
    """A folded wad: w wide, h tall, t thick, standing up and facing -y. Paper lines on the edges, plain faces."""
    m = bpy.data.materials.get("Paper edge") or M.picmat("Paper edge", M.edge_picture(), 0.85)
    r = empty(name, loc, par)
    o = box(name + " wad", (0, 0, 0), (w, h, t), m, None, bev=0)
    for p in o.data.polygons:
        p.use_smooth = False
    M.box_uv(o, 0.5)
    o.data.materials.append(paper())
    for p in o.data.polygons:
        if abs(p.normal.z) > 0.9:
            p.material_index = 1
    o.parent, o.rotation_euler = r, (R(90), 0, 0)
    return r


def stack(name="STACK", loc=(0, 0, 0), side=1.0, h=1.0, par=None):
    """A tall stack: returns the root, key its scale z for the height."""
    s = add("paper_stack", loc=loc, scale=(side, side, h), parent=par)
    s.root.name = name
    return s.root


def tower(name, loc, side, height, par=None):
    """A very tall stack whose paper lines stay the same size all the way up."""
    m = bpy.data.materials.get("Paper edge") or M.picmat("Paper edge", M.edge_picture(), 0.85)
    r = empty(name, loc, par)
    o = box(name + " body", (0, 0, height / 2), (side, side, height), m, r, bev=0)
    for p in o.data.polygons:
        p.use_smooth = False
    M.box_uv(o, side)
    return r


def big(text, loc, size, colour, f, off=None, face=None):
    if size < 0.75:  # small signs need thin, crisp letters
        o = txt("L " + text, text, loc, size, mat("L " + text, colour, 0.4, coat=0.3), None, ex=0.04, bev=0.006)
    else:
        o = label(text, loc, size, colour, name="L " + text)
        o.data.extrude = 0.07
    key(o, 1, sc=0.001)
    pop_in(o, f)
    if off:
        key(o, off - 4, sc=1)
        key(o, off, sc=0.001)
    return o


# ---------- S1 ----------
def S1_hook():
    END = 110
    begin(END, studio=True)
    studio_colour(add("studio"), (0.03, 0.30, 0.62), (0.45, 0.85, 1))
    hub = empty("HUB", (0, 0, 2.6))
    W, H, T = 3.3, 4.675, 0.02
    f = form("FORM", W, hub, (0, 0, 0))
    shown(f, 1, 16)
    # fold after fold: one half stays, the other swings over like a book. Then the wad grows back to fill the screen.
    fold, w, h, t, z = 1, W, H, T, 1.0
    at = 16
    gaps = [19, 17, 16, 14, 13]
    for k in range(5):
        across = k % 2 == 0  # even folds bring the top down, odd folds close it sideways
        r = empty(f"FOLD{k}", (0, 0, 0), hub)
        a, b = (w, h / 2) if across else (w / 2, h)
        still = slab(f"STILL{k}", a, b, t, r, (0, 0, -h / 4) if across else (-w / 4, 0, 0))
        hinge = empty(f"HINGE{k}", (0, -t / 2, 0), r)
        slab(f"SWING{k}", a, b, t, hinge, (0, t / 2, h / 4) if across else (w / 4, t / 2, 0))
        if k == 0:  # the first fold still shows the form
            for q, par, l in ((0, still, (0, -t / 2 - 0.004, 0)), (1, hinge, (0, -0.004, h / 4))):
                im = M.form_picture()
                im = im.crop((0, 510, 720, 1020)) if q == 0 else im.crop((0, 0, 720, 510))
                M.panel(f"Half{q}", w, h / 2, M.picmat(f"Form half{q}", im, 0.85), par, l)
        n = gaps[k]
        shown(r, at, at + n)
        for u, ang in ((0, 0), (round(n * 0.62), 178), (n, 180)):
            key(hinge, at + u, rot=(R(ang), 0, 0) if across else (0, 0, R(-ang)))
        # the camera "follows": the group slides and grows so the wad stays in the middle
        s0 = z
        z *= 1.36 if k else 1.22
        shift = (0, 0, h / 4 * z) if across else (w / 4 * z, 0, 0)
        key(r, at, (0, 0, 0), sc=s0)
        key(r, at + n, shift, sc=z)
        num = label(str(k + 1), (0, -1.4, 4.95), 1.15, GOLD, name=f"N{k}")
        shown(num, at + round(n * 0.62), at + n + round(gaps[min(k + 1, 4)] * 0.62) if k < 4 else None)
        for u, s in ((0, 0.6), (2, 1.3), (5, 1)):
            key(num, at + round(n * 0.62) + u, sc=s)
        at += n
        w, h, t = (w, h / 2, t * 2) if across else (w / 2, h, t * 2)
    last = slab("LAST", w * z, h * z, t * z, hub)
    shown(last, at)
    for u, a in ((at, 0), (END, 34)):
        key(last, u, rot=(R(a * 0.35), 0, R(a)))
    view((1, (0, -6.4, 2.7), (0, 0, 2.62)), (16, (0, -7.4, 2.7), (0, 0, 2.7)), (END, (0.3, -8.8, 3.1), (0, 0, 2.95)), lens=42)


# ---------- S2 ----------
def driver_with_chai(loc, turn, s, face="tired", look=(-0.4, -0.1)):
    d = add("driver_v2", loc=loc, rot=(0, 0, turn), scale=s)
    driver_expression(d, face, look=look)
    driver_hands(d, (-0.23, -0.36, 0.14), None)
    d["DRIVER_arm_R_pivot"].rotation_euler = (R(8), R(164), 0)
    # the glass sits in his palm and travels with it
    bpy.context.view_layer.update()
    elbow, body = d["Driver_elbow_L_pivot"], d["DRIVER_root"]
    palm = elbow.matrix_world @ Vector((0, 0, 0.245))
    out = (body.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    cup = chai((0, 0, 0), 1.0, elbow)
    world = Matrix.Translation(palm + out * 0.065 * s + Vector((0, 0, 0.03 * s))) @ Matrix.Diagonal((s, s, s, 1))
    cup.matrix_basis = elbow.matrix_world.inverted() @ world
    return d, cup


def S2_jeb():
    END = 125
    begin(END)
    terrace()
    rig, g = make_guttu((-0.18, 0, 0), 0.92)
    g["DABBA_sponsor_slot"].location = (-1.15, 1.1, 0)
    wad = slab("WAD", 0.72, 0.52, 0.16, rig)
    # the wad sits in his right wing (screen left), which pats his front for a pocket, twice. No pocket
    wing = g["Wing_R_pivot"]
    r = tuple(wing.rotation_euler)
    key(wing, 1, rot=(r[0] - R(10), r[1] + R(14), r[2]))
    # the other wing pats his side for a pocket, twice. No pocket
    w2 = g["Wing_L_pivot"]
    r = tuple(w2.rotation_euler)
    P, Q = (r[0] - R(30), r[1] + R(150), r[2]), (r[0] - R(46), r[1] + R(166), r[2])
    for f, q in ((1, r), (40, r), (50, P), (54, Q), (58, P), (62, Q), (68, P), (80, P), (84, Q), (88, P), (100, r), (END, r)):
        key(w2, f, rot=q)
    tip = max((o for o in g.parts if o.name.startswith("Wing_R feather")), key=lambda o: o.location.z)
    for f in range(1, END + 1, 2):
        bpy.context.scene.frame_set(f)
        p = tip.matrix_world.translation
        key(wad, f, (p.x + 0.33, p.y - 0.42, p.z - 0.02), (R(8), R(-6), R(-14)))
    bpy.context.scene.frame_set(1)
    for f, x, z in ((1, 0, 0), (42, 0, 0), (52, 16, 10), (92, 16, 10), (100, 0, 0), (END, 0, 0)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    d, cup = driver_with_chai((1.35, 1.7, 0), -20, 1.25)
    for f, x in ((1, 0), (50, 0), (60, 6), (90, 6), (100, 0)):
        key(d["DRIVER_head_pivot"], f, rot=(R(x), 0, R(-6)))
    view((1, (0.1, -9.6, 2.3), (0.1, 0, 1.75)), (END, (0.1, -8.4, 2.3), (0.08, 0, 1.85)), lens=46)


# ---------- S3 ----------
def S3_double():
    END = 180
    begin(END, studio=True)
    studio_colour(add("studio"), (0.03, 0.34, 0.36), (0.40, 0.95, 0.85))
    # layers on a stand: 1, 2, 4, 8. Each one opens like a book and lands on top
    pl = mat("Stand", (0.95, 0.97, 1), 0.3, coat=0.5)
    cyl("Stand", (0, 0, 0.20), 1.65, 0.40, pl, bev=0.08)
    T, base = 0.17, 0.42
    m = [mat(f"Layer{i}", c, 0.8) for i, c in enumerate(((0.95, 0.91, 0.80), (0.99, 0.80, 0.42), (0.98, 0.58, 0.48), (0.55, 0.78, 0.98)))]
    layers = 0
    times = (78, 104, 132)

    def sheet(par, i, z, c):
        o = box(f"Sheet{i}", (0, 0, z), (2.2, 1.6, T - 0.03), m[c], par, bev=0.03)
        return o

    one = empty("FIRST", (0, 0, 0))
    sheet(one, 0, base + T / 2, 0)
    for f, z, a in ((1, 2.6, 24), (12, 0, 0), (15, 0.12, -3), (18, 0, 0)):
        key(one, f, (0, 0, z), (0, R(a), 0))
    n = 1
    for k, f in enumerate(times):
        hinge = empty(f"TURN{k}", (1.1, 0, base + n * T))
        for i in range(n):
            sheet(hinge, 100 * (k + 1) + i, -T / 2 - i * T, k + 1).location.x = 1.1
        # opened flat beside the pile, then folded over it
        shown(hinge, f - 14)
        key(hinge, f - 14, (1.1, 0, base + n * T), (0, R(10), 0), 0.2)
        key(hinge, f - 9, (1.1, 0, base + n * T), (0, R(0), 0), 1)
        key(hinge, f, (1.1, 0, base + n * T), (0, R(-180), 0), 1)
        n *= 2
    num = [("1", 1), ("2", times[0]), ("4", times[1]), ("8", times[2])]
    for i, (t, f) in enumerate(num):
        o = label(t, (0, -0.4, 3.55), 1.9, GOLD, name="N" + t)
        shown(o, f, num[i + 1][1] if i < 3 else None)
        for u, s in ((0, 0.6), (3, 1.3), (6, 0.95), (9, 1)):
            key(o, f + u, sc=s)
    view((1, (0.5, -9.8, 3.6), (0, 0, 2.75)), (END, (-0.4, -8.9, 3.5), (0, 0, 2.75)), lens=46)


# ---------- S4 ----------
def fist(loc, s):
    """A closed fist, thumb across, facing -y."""
    sk, sk2, cl = mat("Fist skin", (0.60, 0.33, 0.18), 0.5), mat("Fist shade", (0.45, 0.23, 0.12), 0.55), mat("Fist sleeve", (0.72, 0.55, 0.30), 0.8)
    r = empty("FIST", loc)
    r.scale = (s,) * 3
    ball("Fist palm", (0, 0.10, 0.52), (0.44, 0.34, 0.46), sk, r)
    for i in range(4):
        z = 0.84 - i * 0.205
        taper("Fist finger", [(-0.30, -0.02, z), (-0.27, -0.24, z), (-0.05, -0.33, z), (0.16, -0.28, z), (0.22, -0.16, z)], [0.115, 0.118, 0.118, 0.11, 0.08], sk, r)
    taper("Fist thumb", [(0.38, -0.05, 0.42), (0.34, -0.28, 0.62), (0.12, -0.42, 0.74), (-0.06, -0.43, 0.76)], [0.13, 0.125, 0.115, 0.08], sk, r)
    cyl("Fist wrist", (0, 0.10, 0.02), 0.27, 0.34, sk, r, bev=0)
    cyl("Fist sleeve", (0, 0.10, -0.35), 0.40, 0.60, cl, r, bev=0.04, r2=0.36)
    return r


taper = M.taper


def S4_mutthi():
    END = 110
    begin(END, studio=True)
    studio_colour(add("studio"), (0.03, 0.34, 0.36), (0.40, 0.95, 0.85))
    pl = mat("Stand", (0.95, 0.97, 1), 0.3, coat=0.5)
    cyl("Stand", (-0.15, 0, 0.20), 2.3, 0.40, pl, bev=0.08)
    s = stack("S10", (-0.95, 0, 0.40), 1.25, 0.25)
    for f, z in ((1, 0.25), (5, 0.25), (9, 0.55), (13, 0.55), (18, 1.55), (21, 1.30), (24, 1.40), (END, 1.40)):
        key(s, f, sc=(1.25, 1.25, z))
    fi = fist((0.72, 0, 0.75), 1.2)
    for f, z in ((1, -1.6), (20, -1.6), (30, 0.95), (35, 0.68), (END, 0.75)):
        key(fi, f, (0.72, 0, z))
    big("10 FOLD", (0, 0.4, 3.80), 0.76, GOLD, 16)
    big("= 10 CM", (0, 0.4, 3.05), 0.62, (0.98, 0.98, 1), 26)
    # Guttu leans in from the left, sees what he wanted to see, and nods
    rig, g = make_guttu((-3.8, -2.3, -1.2), 0.85, tiffin=False)
    for f, x, a in ((1, -3.8, 0), (62, -3.8, 0), (74, -1.10, 13), (78, -1.18, 10), (END, -1.18, 10)):
        key(rig, f, (x, -2.3, -1.05), (0, R(a), 0))
    for f, x in ((1, 0), (78, 0), (83, 14), (88, -3), (93, 12), (98, 0), (END, 0)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(10)))
    view((1, (0.3, -10.2, 2.9), (-0.05, 0, 2.60)), (END, (-0.1, -9.6, 2.9), (-0.05, 0, 2.60)), lens=46)


# ---------- S5 ----------
def cloud(loc, s):
    c = add("cloud", loc=loc, scale=s)
    return c


def mountain():
    """Toy Everest, 8.85 tall, middle at the origin."""
    rock, snow, dark = mat("Rock", (0.30, 0.36, 0.52), 0.95), mat("Snow", (0.95, 0.97, 1), 0.7), mat("Rock dark", (0.20, 0.25, 0.40), 0.95)
    r = empty("EVEREST", (0, 0, 0))
    rnd = random.Random(8)
    for x, y, h, w in ((0, 0, 8.85, 3.6), (-2.6, 1.0, 5.6, 2.7), (2.5, 1.2, 5.0, 2.6), (-1.2, -1.2, 3.8, 2.2), (1.5, -1.3, 3.2, 2.0)):
        n, lv, v = 11, 7, []
        for k in range(lv):
            t = k / lv
            for i in range(n):
                a = i * math.tau / n + 0.3 * k
                q = w * (1 - t) ** 1.12 * rnd.uniform(0.84, 1.14)
                v.append((x + math.cos(a) * q, y + math.sin(a) * q * 0.8, h * t))
        v.append((x, y, h))
        f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(lv - 1) for i in range(n)]
        f += [((lv - 1) * n + i, (lv - 1) * n + (i + 1) % n, lv * n) for i in range(n)]
        me = bpy.data.meshes.new("Peak")
        me.from_pydata(v, [], f)
        o = bpy.data.objects.new("Peak", me)
        bpy.context.collection.objects.link(o)
        for m in (rock, snow, dark):
            me.materials.append(m)
        for p in me.polygons:
            z = p.center.z / h
            p.material_index = 1 if z > 0.56 + 0.07 * math.sin(p.center.x * 5) and h > 4 else 2 if rnd.random() < 0.35 else 0
        o.parent = r
    return r


def S5_everest():
    END = 105
    begin(END)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 60, 0))
    fin(bpy.context.object, "Ground", mat("Ground", (0.45, 0.62, 0.38), 0.9))
    e = mountain()
    e.location = (1.95, 3.0, 0)
    random.seed(4)
    tr, le = mat("Trunk", (0.35, 0.18, 0.08), 0.9), mat("Leaf", (0.12, 0.45, 0.20), 0.9)
    for i in range(26):
        x, y, s = random.uniform(-6.5, 6.5), random.uniform(-3.5, 0.6), random.uniform(0.16, 0.28)
        if abs(x + 1.35) < 1.0 and y > -2.2:
            continue
        cyl("Trunk", (x, y, s * 0.5), s * 0.2, s, tr, bev=0)
        cyl("Tree", (x, y, s * 2.0), s, s * 2.6, le, bev=0, r2=0.01)
    for l, s in (((-4.6, 9, 10.2), 0.9), ((3.9, 10, 12.4), 1.0), ((-3.2, 8, 14.6), 0.8)):
        c = cloud(l, s)
        key(c.root, 1, l); key(c.root, END, (l[0] + 0.8, l[1], l[2]))
    t = tower("T27", (-1.35, 0, 0), 1.25, 13.42)
    for f, z in ((1, 0.09), (4, 0.075), (8, 0.20), (15, 0.60), (24, 1.035), (29, 0.985), (34, 1.0), (END, 1.0)):
        key(t, f, sc=(1, 1, z))
    rig, g = make_guttu((-1.35, -0.4, 1.0), 0.55, tiffin=False)  # standing on it when it goes
    for f, p, r in ((1, (-1.35, -0.1, 1.20), (0, 0, 0)), (4, (-1.35, -0.1, 1.02), (0, 0, 0)), (9, (-1.5, -0.8, 4.4), (0, -20, 0)), (16, (-1.0, -2.6, 9.4), (0, -150, 0)), (24, (0.9, -4.6, 13.2), (0, -330, 0)), (32, (3.4, -6.0, 14.0), (0, -500, 0)), (END, (9, -7, 12), (0, -700, 0))):
        key(rig, f, p, [R(a) for a in r])
    big("27 FOLD", (0.95, -1.8, 15.35), 1.35, GOLD, 40)
    big("= 13 KM", (0.95, -1.8, 14.0), 1.1, (0.98, 0.98, 1), 50)
    big("EVEREST", (2.1, -1.0, 0.95), 0.80, (0.98, 0.98, 1), 58)
    view((1, (-0.8, -8.5, 1.9), (-0.9, 0, 1.7)), (4, (-0.8, -8.5, 1.9), (-0.9, 0, 1.7)), (24, (0.2, -23.0, 6.6), (0.2, 0, 7.6)), (END, (0.5, -21.8, 6.6), (0.2, 0, 7.75)), lens=40)


# ---------- S6 and S7: space. Real proportions: the Moon is 12 up, 41 folds is 6.87, 42 folds is 13.74 ----------
def space(h41=True):
    add("stars")
    e = add("earth_brake", loc=(0, 0, -2.0), scale=0.667)
    drop_part(e, "EARTH_brake_pivot")
    e["EARTH_spin_pivot"].rotation_euler = (R(-32), 0, 0)
    m = add("moon", loc=(1.75, 0.6, 12.0), scale=0.95)
    t = tower("T41", (0, 0, 0), 0.62, 13.74)
    return e, m, t


def S6_half():
    END = 145
    begin(END)
    e, m, t = space()
    h = 6.87 / 13.74
    for f, z in ((1, 0.30), (14, h * 1.04), (20, h * 0.99), (26, h), (END, h)):
        key(t, f, sc=(1, 1, z))
    key(m.root, 1, rot=(0, 0, 0)); key(m.root, END, rot=(0, 0, R(14)))
    # half-way line
    w = mat("Line", (0.98, 0.98, 1), 1, emit=0.6)
    ln = empty("HALF", (0, -0.2, 6.0))
    for i in range(9):
        box("Dash", (-2.4 + i * 0.6, 0, 0), (0.34, 0.03, 0.06), w, ln, bev=0)
    key(ln, 1, sc=(0.001, 1, 1)); key(ln, 34, sc=(0.001, 1, 1)); key(ln, 44, sc=(1, 1, 1))
    big("AADHA", (-1.55, -0.3, 5.45), 0.55, (0.98, 0.98, 1), 40)
    big("41 FOLD", (-0.15, -0.6, 8.75), 0.92, GOLD, 24)
    big("= 2.2 LAKH KM", (-0.15, -0.6, 7.90), 0.60, (0.98, 0.98, 1), 32)
    view((1, (0, -19.5, 5.6), (0.1, 0, 5.8)), (END, (0, -18.0, 5.6), (0.1, 0, 5.9)), lens=40)


def S7_moon():
    END = 95
    begin(END)
    e, m, t = space()
    h = 6.87 / 13.74
    # one last fold: a copy swings up from beside it and lands on top
    for f, z in ((1, h), (6, h * 0.95), (9, h), (12, 0.8), (15, 1.04), (19, 0.985), (24, 1.0), (END, 1.0)):
        key(t, f, sc=(1, 1, z))
    for f, p, r in ((1, (1.75, 0.6, 12.0), 0), (12, (1.75, 0.6, 12.0), 0), (16, (1.98, 0.6, 12.08), 9), (22, (1.72, 0.6, 11.97), -4), (30, (1.75, 0.6, 12.0), 0), (END, (1.75, 0.6, 12.0), 3)):
        key(m.root, f, p, (0, R(r), 0))
    big("42 FOLD", (-1.75, -0.8, 11.3), 0.68, GOLD, 26)
    big("4.4 LAKH KM", (-1.80, -0.8, 10.6), 0.42, (0.98, 0.98, 1), 34)
    big("Asli record:", (-1.75, -0.8, 9.55), 0.38, (0.35, 0.75, 1), 50)
    big("sirf 12 fold", (-1.75, -0.8, 9.1), 0.38, (0.35, 0.75, 1), 50)
    view((1, (0, -18.0, 5.6), (0.1, 0, 5.9)), (9, (0, -18.0, 5.6), (0.1, 0, 5.9)), (18, (0.1, -17.0, 9.0), (0.3, 0, 10.3)), (END, (0.1, -15.6, 9.2), (0.3, 0, 10.4)), lens=40)


# ---------- S8 ----------
def roof_scene(chai_on=True):
    terrace()
    t = tower("T8", (-1.15, 0.4, 0), 0.95, 22)
    form("FORMEDGE", 0.62, None, (-1.15, -0.09, 0.62))
    rig, g = make_guttu((0.42, -0.55, 0), 0.80)
    g["DABBA_sponsor_slot"].location = (0.98, -0.35, 0)
    return g, rig


def S8_jeb():
    """Narrator: Ab rakho jeb mein. Guttu: Jeb ki galti hai."""
    END = 115
    begin(END)
    g, rig = roof_scene()
    h = g["Head_pivot"]
    for f, x, z in ((1, 0, 0), (6, 0, 0), (16, -30, -26), (34, -32, -26), (44, 18, 6), (58, 18, 6), (68, 0, 0), (END, 0, 0)):
        key(h, f, rot=(R(x), 0, R(z)))
    w = g["Wing_L_pivot"]
    r = tuple(w.rotation_euler)
    P, Q = (r[0] - R(30), r[1] + R(150), r[2]), (r[0] - R(42), r[1] + R(162), r[2])
    for f, q in ((1, r), (40, r), (48, P), (52, Q), (56, P), (60, Q), (70, r), (END, r)):
        key(w, f, rot=q)
    view((1, (0.0, -10.6, 1.6), (0.0, 0, 2.6)), (30, (0.0, -9.6, 1.8), (0.0, 0, 2.3)), (END, (0.1, -8.3, 2.0), (0.10, 0, 1.75)), lens=44)


def S8B_form():
    """Driver: Bhaiya! Wo mera permit ka form tha! Guttu: Toh upar jaake jama kar do."""
    END = 175
    begin(END)
    g, rig = roof_scene()
    rig.location = (1.05, -0.2, 0)
    drop_part(g, "DABBA_sponsor_slot")
    d, cup = driver_with_chai((-0.35, -1.15, 0), 20, 1.18, "tired", (-0.45, -0.3))
    key(d.root, 1, rot=(0, 0, R(-34))); key(d.root, 14, rot=(0, 0, R(-34))); key(d.root, 24, rot=(0, 0, R(8))); key(d.root, 98, rot=(0, 0, R(8))); key(d.root, 112, rot=(0, 0, R(18))); key(d.root, END, rot=(0, 0, R(18)))
    driver_face(d, 14, "shock", (-0.4, -0.2))
    driver_face(d, 26, "panic", (0.35, 0.1))
    driver_face(d, 128, "shock", (-0.35, 0.5))
    dh = d["DRIVER_head_pivot"]
    for f, x, z in ((1, 8, 10), (14, 10, 12), (24, -4, 12), (100, -4, 12), (122, -4, 12), (134, -34, -14), (END, -36, -14)):
        key(dh, f, rot=(R(x), 0, R(z)))
    # the chai drops, then both hands go up
    b = d["DRIVER_root"]
    for f, l, r in ((1, (-0.23, -0.36, 0.14), (0.26, -0.10, -0.12)), (14, (-0.23, -0.36, 0.14), (0.26, -0.10, -0.12)), (22, (-0.42, -0.26, 0.46), (0.44, -0.22, 0.52)), (96, (-0.42, -0.26, 0.46), (0.44, -0.22, 0.52)), (116, (-0.30, -0.16, 0.0), (0.30, -0.16, 0.0)), (END, (-0.30, -0.16, 0.0), (0.30, -0.16, 0.0))):
        driver_hands(d, l, r, f)
    for f in range(28, 92, 5):
        k = 0.06 * (-1) ** f
        driver_hands(d, (-0.42, -0.26, 0.46 + k), (0.44, -0.22, 0.52 - k), f)
    bpy.context.scene.frame_set(14)
    bpy.context.view_layer.update()
    w = cup.matrix_world.copy()
    bpy.context.scene.frame_set(1)
    cup.parent = None
    cup.matrix_world = w
    l, s = cup.location.copy(), cup.scale.x
    a0 = cup.rotation_euler.copy()
    for f, p, a in ((1, tuple(l), 0), (15, tuple(l), 0), (22, (l.x - 0.10, l.y - 0.2, 0.9), 70), (27, (l.x - 0.16, l.y - 0.3, 0.07), 100), (30, (l.x - 0.26, l.y - 0.34, 0.24), 160), (34, (l.x - 0.38, l.y - 0.4, 0.07), 270), (END, (l.x - 0.38, l.y - 0.4, 0.07), 270)):
        key(cup, f, p, (a0.x, a0.y - R(a), a0.z))
    sp = cyl("Spill", (l.x - 0.3, l.y - 0.42, 0.012), 0.42, 0.012, mat("Chai tea", (0.55, 0.24, 0.07), 0.3), bev=0)
    key(sp, 1, sc=0.001); key(sp, 27, sc=0.001); key(sp, 40, sc=(1.0, 0.6, 1))
    # Guttu: one lazy wing, straight up
    gw = g["Wing_L_pivot"]
    r = tuple(gw.rotation_euler)
    for f, a in ((1, 110), (112, 110), (124, -32), (128, -24), (END, -26)):
        key(gw, f, rot=(r[0], r[1] + R(a), r[2]))
    for f, x, z in ((1, 0, -14), (108, 0, -14), (118, -4, -20), (END, -4, -20)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    view((1, (-0.55, -5.6, 1.35), (-0.75, 0, 1.05)), (10, (-0.55, -5.6, 1.35), (-0.75, 0, 1.05)), (24, (-0.1, -8.2, 1.9), (0.05, 0, 1.62)), (112, (0.0, -7.8, 1.9), (0.08, 0, 1.66)), (140, (0.0, -9.0, 1.7), (0.05, 0, 2.05)), (END, (0.0, -9.2, 1.7), (0.05, 0, 2.1)), lens=44)


# ---------- S9 ----------
def climb(d, f0, f1, period, reach_=0.34):
    """Hands and feet going up the paper edges, seen from behind."""
    for i, f in enumerate(range(f0, f1 + 1, max(2, period // 4))):
        k = math.sin(i * math.pi / 2)
        for side, s in (("L", 1), ("R", -1)):
            key(d[f"DRIVER_leg_{side}_pivot"], f, rot=(R(-58 - 26 * k * s), 0, R(6 * -s)))
            key(d[f"Driver_knee_{side}_pivot"], f, rot=(R(84 + 22 * k * s), 0, 0))
        driver_hands(d, (-0.28, -0.46, 0.40 - 0.13 * k), (0.28, -0.46, 0.40 + 0.13 * k), f)


def steps_tower(x, side, height, z0=0):
    """The stack with sheet edges sticking out as steps on its left side."""
    t = tower("TC", (x, 0, z0), side, height)
    m = paper()
    n = int(height / 0.36)
    for i in range(n):
        box("Step", (-side / 2 - 0.10, 0, 0.2 + i * 0.36), (0.40, side * 0.92, 0.055), m, t, bev=0)
    return t


def backpack(d):
    fo = empty("FILE", (0.0, 0.27, 0.16), d["DRIVER_root"])
    box("File", (0, 0, 0), (0.34, 0.05, 0.42), mat("File red", (0.75, 0.13, 0.10), 0.8), fo, bev=0.01)
    box("File sheets", (0, -0.012, 0.03), (0.30, 0.05, 0.42), paper(), fo, bev=0)


def climb_shot(END, period, face, speed, s, name, wob=0):
    d = add("driver_v2", loc=(-0.95, 0, 0), rot=(0, 0, 78), scale=s)
    driver_expression(d, face, look=(0.3, 0.3))
    backpack(d)
    climb(d, 1, END + period, period)
    return d


def S9_run():
    """Fresh: racing up, city far below."""
    END = 36
    begin(END)
    sky = add("skyline", loc=(0, 0, -7))
    key(sky.root, 1, (0, 0, -6.5)); key(sky.root, END, (0, 0, -9.0)); steady(sky.root)
    for i, (x, y, z, k) in enumerate(((-3.8, 9, 5.5, 0.9), (3.4, 11, 8.5, 1), (-2.5, 8, 12, 0.7))):
        c = cloud((x, y, z), k)
        key(c.root, 1, (x, y, z)); key(c.root, END, (x, y, z - 5)); steady(c.root)
    t = steps_tower(0.75, 1.6, 30, -8)
    d = climb_shot(END, 6, "happy", 1, 1.35, "a")
    for f in range(1, END + 1, 3):
        key(d.root, f, (-0.62, 0, -0.4 + f * 0.075 + 0.05 * math.sin(f * 1.0)), (R(-6), 0, R(56)))
    key(t, 1, (0.75, 0, -8)); key(t, END, (0.75, 0, -9.6)); steady(t)
    view((1, (-0.9, -7.6, 0.2), (-0.1, 0, 1.4)), (END, (-0.9, -7.4, 1.2), (-0.1, 0, 3.1)), lens=42)


def sweat(d, f0, f1):
    w = mat("Sweat", (0.45, 0.80, 1), 0.1, coat=1)
    for i in range(6):
        o = ball(f"Sweat{i}", (0, 0, 0), 0.05, w, d["DRIVER_head_pivot"], seg=12)
        q = -1 if i % 2 else 1
        for f in range(f0 + i * 4, f1, 24):
            for u in (0, 5, 11, 16):
                t = u / 16
                key(o, f + u, (q * (0.24 + 0.30 * t), -0.08, 0.42 + 0.45 * t - 0.9 * t * t), sc=0.001 if u in (0, 16) else 0.05)


def S9B_tired():
    """Half-way: space, sweating, slow."""
    END = 40
    begin(END)
    add("stars")
    e = add("earth_brake", loc=(-2.6, 14, -6.5), scale=1.6)
    drop_part(e, "EARTH_brake_pivot")
    e["EARTH_spin_pivot"].rotation_euler = (R(-20), 0, 0)
    t = steps_tower(0.75, 1.6, 30, -10)
    d = climb_shot(END, 16, "tired", 1, 1.35, "b")
    d["Driver_mouth_pivot"].scale = (0.8, 1, 0.8)
    sweat(d, 1, END)
    for f in range(1, END + 1, 4):
        key(d.root, f, (-0.62, 0, 0.2 + 0.030 * f + 0.05 * math.sin(f * 0.8)), (R(-6), R(3 * math.sin(f * 0.4)), R(46)))
    key(t, 1, (0.75, 0, -10)); key(t, END, (0.75, 0, -10.3)); steady(t)
    view((1, (-0.8, -6.6, 2.4), (-0.15, 0, 1.75)), (END, (-0.8, -6.2, 2.6), (-0.15, 0, 2.3)), lens=42)


def S9C_land():
    """He hauls himself over the edge of the Moon and lies there, happy."""
    END = 50
    begin(END)
    add("stars")
    add("moon_ground")
    d = add("driver_v2", scale=1.35)
    driver_expression(d, "happy", look=(0, 0.3))
    d["DRIVER_arm_L_pivot"].rotation_euler = (R(20), R(-66), 0)
    d["DRIVER_arm_R_pivot"].rotation_euler = (R(20), R(66), 0)
    backpack(d)
    for f, p, r in ((1, (-3.0, 0.2, 2.6), (0, 0, 30)), (8, (-0.2, 0.0, 2.4), (-40, 0, 60)), (14, (1.15, -0.6, 0.07), (-82, 0, 76)), (18, (1.2, -0.6, 0.25), (-82, 0, 76)), (22, (1.22, -0.6, 0.07), (-82, 0, 76)), (END, (1.22, -0.6, 0.07), (-82, 0, 76))):
        key(d.root, f, p, [R(a) for a in r])
    for f, z in ((14, 1), (24, 1.05), (32, 0.98), (40, 1.05), (48, 0.98)):
        key(d["DRIVER_root"], f, sc=(1, z, 1))
    dust((0.1, -0.5, -0.2), 14, 10)
    # the counter waits behind him, closed
    c = add("sarkari_counter", loc=(1.35, 6.5, -0.15), scale=0.95)
    view((1, (-0.1, -7.6, 2.0), (-0.1, 0, 1.3)), (12, (-0.1, -7.6, 1.9), (0, 0, 1.2)), (END, (0.1, -7.0, 1.9), (0.1, 0, 1.25)), lens=42)


# ---------- S10 ----------
def counter_scene():
    add("stars")
    add("moon_ground")
    c = add("sarkari_counter", loc=(0.25, 1.2, -0.10), scale=1.05)
    return c


def S10_window():
    """He rings. The shutter goes up. The clerk is Guttu: Photocopy kahan hai?"""
    END = 120
    begin(END)
    c = counter_scene()
    d = add("driver_v2", loc=(-0.95, -1.35, -0.36), rot=(0, 0, 148), scale=1.45)
    driver_expression(d, "happy", look=(0.2, 0.2))
    backpack(d)
    paper_form = form("HISFORM", 0.40, d["DRIVER_root"], (-0.30, -0.42, 0.30), (R(-20), 0, R(12)))
    down = (0.24, -0.12, -0.14)
    for f, l, r in ((1, (-0.28, -0.34, 0.20), down), (4, (-0.28, -0.34, 0.20), down), (10, (-0.28, -0.34, 0.20), (-0.02, -0.50, 0.50)), (13, (-0.28, -0.34, 0.20), (-0.02, -0.52, 0.40)), (16, (-0.28, -0.34, 0.20), (-0.02, -0.50, 0.52)), (26, (-0.28, -0.34, 0.20), down), (END, (-0.28, -0.34, 0.20), down)):
        driver_hands(d, l, r, f)
    b = c["COUNTER_bell_pivot"]
    for f, s in ((1, 1), (12, 1), (13, 0.7), (16, 1.12), (20, 1)):
        key(b, f, sc=(1, 1, s))
    s = c["COUNTER_shutter_pivot"]
    l = tuple(s.location)
    for f, z in ((1, 0), (30, 0), (38, 1.72), (END, 1.72)):  # rolls up behind the sign
        key(s, f, (l[0], l[1], l[2] + z), sc=(1, 1, 1 - 0.72 * z / 1.72))
    rig, g = make_guttu((0.25, 2.15, 0.52), 0.98, tiffin=False)
    for f, x, z in ((1, 14, 0), (66, 14, 0), (74, 2, 14), (END, 2, 14)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    for f, z in ((1, 0), (112, 0)):
        key(d["DRIVER_head_pivot"], f, rot=(R(-10), 0, R(-10)))
    view((1, (0.15, -10.4, 2.6), (0.12, 0, 2.35)), (30, (0.15, -9.8, 2.6), (0.12, 0, 2.40)), (END, (0.2, -8.6, 2.6), (0.18, 0, 2.55)), lens=44)


def S10B_earth():
    """The driver freezes, then turns to look at Earth, tiny and far away. Silence."""
    END = 60
    begin(END)
    add("stars")
    add("moon_ground")
    e = add("earth_brake", loc=(2.35, 30, 9.6), scale=0.62)
    drop_part(e, "EARTH_brake_pivot")
    e["EARTH_spin_pivot"].rotation_euler = (R(-20), 0, 0)
    d = add("driver_v2", loc=(-0.35, 0, -0.20), rot=(0, 0, 6), scale=1.75)
    driver_expression(d, "shock", look=(0, 0))
    form("HISFORM", 0.40, d["DRIVER_root"], (-0.27, -0.40, 0.18), (R(-16), 0, R(-8)))
    driver_hands(d, (-0.28, -0.34, 0.10), (0.24, -0.12, -0.14))
    h = d["DRIVER_head_pivot"]
    for f, x, z in ((1, 0, 0), (16, 0, 0), (38, -10, 118), (END, -10, 118)):
        key(h, f, rot=(R(x), 0, R(z)))
    for f, z in ((1, 6), (18, 6), (40, 46), (END, 46)):
        key(d.root, f, rot=(0, 0, R(z)))
    view((1, (0.15, -7.0, 2.2), (0.15, 0, 2.25)), (END, (0.15, -7.3, 2.1), (0.18, 0, 2.45)), lens=42)


def S10C_kal():
    """Kal aana. Shutter slams, a blank form floats down and becomes the first frame."""
    END = 110
    begin(END)
    c = counter_scene()
    s = c["COUNTER_shutter_pivot"]
    l = tuple(s.location)
    SLAM = 50
    for f, z in ((1, 1.72), (SLAM - 4, 1.72), (SLAM, 0), (SLAM + 2, 0.06), (SLAM + 4, 0), (END, 0)):
        key(s, f, (l[0], l[1], l[2] + z), sc=(1, 1, 1 - 0.72 * z / 1.72))
    rig, g = make_guttu((0.25, 2.15, 0.52), 0.98, tiffin=False)
    for f, x, z in ((1, 2, 0), (30, 2, 0), (40, 14, 0), (END, 14, 0)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    d = add("driver_v2", loc=(-0.95, -1.35, -0.36), rot=(0, 0, 20), scale=1.45)
    driver_expression(d, "tired", look=(0, -0.2))
    d["Driver_mouth_pivot"].scale = (0.8, 1, 0.5)
    driver_hands(d, (-0.28, -0.14, -0.14), (0.26, -0.14, -0.14))
    for f, x in ((1, 0), (SLAM, 0), (SLAM + 2, -12), (SLAM + 8, 14), (END, 20)):
        key(d["DRIVER_head_pivot"], f, rot=(R(x), 0, 0))
    # the form drifts down and fills the screen exactly like S1 frame 1 (1.5 wide at 2.91 from the camera)
    CAM = (0.2, -8.4, 2.6)
    p = form("BLANK", 3.3)
    end = (CAM[0], CAM[1] + 6.7, CAM[2] - 0.0)
    for f, q, a in ((1, (0.6, -3.0, 9), (0, 0, 0)), (58, (0.6, -3.0, 6.2), (30, 20, 10)), (70, (-0.6, -3.6, 4.6), (-25, -22, -14)), (82, (0.75, -4.6, 3.1), (28, 20, 12)), (95, end, (0, 0, 0)), (END, end, (0, 0, 0))):
        key(p, f, q, [R(x) for x in a], 0.55 if f < 90 else 1)
    view((1, CAM, (0.18, 0, 2.55)), (82, CAM, (0.18, 0, 2.55)), (92, CAM, (CAM[0], 0, CAM[2])), (END, CAM, (CAM[0], 0, CAM[2])), lens=44)


SHOTS = [f for n, f in list(globals().items()) if n[0] == "S" and n[1:2].isdigit()]
if __name__ == "__main__":
    for f in SHOTS:
        if len(sys.argv) < 2 or f.__name__.split("_")[0] in sys.argv[1:]:
            f()
            save(HERE, f.__name__)
