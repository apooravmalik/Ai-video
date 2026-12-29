"""Shots for Episode 4: BILLI-ONAIRE. Built from script.md and build_sheet.md.

Frame numbers are SOURCE frames (30 per second), the same ones episode.json uses.
Run all:  python make.py ep04_billionaire scenes        One:  python make.py ep04_billionaire scenes S3
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

RUPEE = str(ROOT / "assets/fonts/Poppins-Bold.ttf")
HEAD_Z = 1.72


# ---------- helpers ----------
def view(*keys, lens):
    """Camera keys: (frame, camera position, look-at point)."""
    c, t = tcam(keys[0][1], keys[0][2], lens)
    for f, p, l in keys:
        key(c, f, p)
        key(t, f, l)
    return c, t


def drop(o):
    for q in list(o.children_recursive) + [o]:
        bpy.data.objects.remove(q)


def drop_part(model, name):
    o = model[name]
    gone = {o, *o.children_recursive}
    model.parts = [q for q in model.parts if q not in gone]
    drop(o)


def shown(o, f0, f1=None):
    """Visible only from f0 up to f1: the part and everything inside it."""
    for q in [o, *o.children_recursive]:
        if q.type == "EMPTY" and q is not o:
            continue
        hide(q, 1, f0 > 1)
        if f0 > 1:
            hide(q, f0, False)
        if f1:
            hide(q, f1, True)


def steady(curve_owner):
    """Straight-line motion between keys."""
    act = curve_owner.animation_data.action
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"


def terrace():
    t = add("terrace")
    for o in t.all("Tank"):  # a black tank behind her head looks like a hat
        if abs(o.matrix_world.translation.x) < 5:
            t.parts.remove(o)
            bpy.data.objects.remove(o)


def make_billi(loc, turn=0, s=1.0, bling=False, licks=False, gulps=False):
    b = add("billi", loc=loc, rot=(0, 0, turn), scale=s)
    if not bling:
        for n in BLING:
            drop_part(b, f"BILLI_{n}_pivot")
    if not licks:
        drop_part(b, "BILLI_tongue_pivot")
    if not gulps:
        for i in range(3):
            drop_part(b, f"BILLI_lump{i}_pivot")
    return b


def tail(b, frames, a=9, step=16):
    for i, f in enumerate(range(1, frames + step, step)):
        key(b["BILLI_tail_pivot"], f, rot=(0, 0, R(a if i % 2 else -a)))


def head(b, *keys):
    """(frame, nod, tilt, turn[, extra height])"""
    for f, x, y, z, *up in keys:
        key(b["BILLI_head_pivot"], f, (0, -0.08, HEAD_Z + (up[0] if up else 0)), (R(x), R(y), R(z)))


def mouth(b, *keys):
    """(frame, how open 0-1)"""
    for f, v in keys:
        key(b["BILLI_mouth_pivot"], f, sc=(0.7 + 0.3 * v, 1, 0.05 + 0.95 * v))


def swell(b, *keys):
    """(frame, width, height)"""
    for f, w, h in keys:
        key(b["BILLI_body_pivot"], f, sc=(w, 1 + (w - 1) * 0.9, h))


def make_guttu(at, sc, pose="lie"):
    """Guttu in a rig, so the whole bird can slide and squash. Specs always down."""
    rig = empty("GUTTU_rig", at)
    g = add("guttu", scale=sc, parent=rig)
    expression(g, "smug")
    goggles_on(g)
    for o in [o for o in g.parts if o.name.startswith("Label text")]:
        g.parts.remove(o)
        bpy.data.objects.remove(o)
    tif = g["DABBA_sponsor_slot"]
    tif.parent, tif.scale = rig, (sc,) * 3
    tif.location = (-0.35 * sc, 1.35 * sc, 0) if pose == "lie" else (1.0 * sc, 0.5 * sc, 0)
    if pose == "lie":
        a = R(-60)
        g.root.location = Vector((0, 0, 0.8 * sc)) - Vector((math.sin(a) * 1.2 * sc, 0, math.cos(a) * 1.2 * sc))
        g.root.rotation_euler = (0, a, 0)
        g["Head_pivot"].rotation_euler = (0, R(36), 0)
    if pose == "sit":  # leaning back with his feet out, as on a sofa. The rig stands on the seat
        g.root.location = (0, 0, -0.36 * sc)
        g.root.rotation_euler = (R(-12), 0, 0)
        for f, sx in zip(sorted(g.all("Foot"), key=lambda o: o.location.x), (-1, 1)):
            f.location, f.rotation_euler = (sx * 0.36, -1.02, 0.4), (R(-74), 0, sx * R(12))
        tif.location = (-1.25 * sc, 0.2 * sc, 0)
    bpy.context.view_layer.update()
    return rig, g


def wing_dir(g, wing, way):
    """Rotation that points a wing along a direction in the shot."""
    m = g.root.matrix_world.to_3x3().normalized().inverted()
    return tuple(Vector((0, 0, 1)).rotation_difference((m @ Vector(way)).normalized()).to_euler())


def wing_tip(g, wing, way, reach=0.95):
    k = g.root.matrix_world.to_scale().x
    return g[wing].matrix_world.translation + Vector(way).normalized() * reach * k


def chai(loc, s=1.0, par=None):
    r = empty("CHAI", loc, par)
    r.scale = (s,) * 3
    glass, tea = mat("Chai glass", (0.92, 0.95, 0.96), 0.1, coat=1), mat("Chai tea", (0.55, 0.24, 0.07), 0.3)
    cyl("Cup base", (0, 0, -0.045), 0.055, 0.035, glass, r, bev=0.006, r2=0.06)
    cyl("Cup tea", (0, 0, 0.012), 0.062, 0.085, tea, r, bev=0.004, r2=0.07)
    cyl("Cup rim", (0, 0, 0.068), 0.072, 0.028, glass, r, bev=0.006)
    cyl("Cup top", (0, 0, 0.084), 0.062, 0.008, tea, r, bev=0)
    return r


def make_driver(loc, turn, s=1.0, face="tired", look=(-0.4, -0.1)):
    """Standing, his right hand (screen left) round a chai."""
    d = add("driver_v2", loc=loc, rot=(0, 0, turn), scale=s)
    driver_expression(d, face, look=look)
    d["DRIVER_arm_L_pivot"].rotation_euler = (R(28), R(-158), 0)
    d["Driver_elbow_L_pivot"].rotation_euler = (R(105), R(0), 0)
    d["DRIVER_arm_R_pivot"].rotation_euler = (R(8), R(164), 0)
    return d


def face_change(d, f, name, look):
    """Switch the driver's face in one frame."""
    parts = [d[n] for n in ("Driver_lid0_pivot", "Driver_lid1_pivot", "Driver_brow0_pivot", "Driver_brow1_pivot", "Driver_mouth_pivot", "Driver_pupil0", "Driver_pupil1")]
    def snap(at):
        for p in parts:
            key(p, at, tuple(p.location), tuple(p.rotation_euler), tuple(p.scale))
    snap(1)
    snap(f - 1)
    driver_expression(d, name, arms=False, look=look)
    snap(f + 1)


_note = {}


def note(name):
    """One made-up banknote, printed on both sides."""
    if "me" not in _note or _note["me"].name not in bpy.data.meshes:
        me = bpy.data.meshes.new("Note sheet")
        nx = 8
        vs = [(-0.3 + 0.6 * i / nx, y, 0.07 * math.sin(math.pi * 2 * i / nx)) for i in range(nx + 1) for y in (-0.15, 0.15)]
        fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(nx)]
        me.from_pydata(vs, [], fs)
        me.materials.append(mat("Note paper", (0.13, 0.58, 0.33), 0.7))
        _note["me"], _note["ink"] = me, mat("Note ink", (0.93, 0.98, 0.84), 0.6)
    r = empty(name, (0, 0, 0))
    o = bpy.data.objects.new("Note sheet", _note["me"])
    bpy.context.collection.objects.link(o)
    o.parent = r
    so = o.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.012
    for q, z in ((0, 0.02), (180, -0.02)):
        t = txt("Rupee", "₹", (0, 0, z), 0.24, _note["ink"], r, (R(q), 0, 0), 0.004, 0)
        t.data.font = bpy.data.fonts.load(RUPEE, check_existing=True)
        t.data.resolution_u = 2
    return r


# ---------- S1 ----------
def S1_hook():
    begin(90)
    terrace()
    bowl = add("rasgulla_bowl", loc=(-0.78, -0.75, 0))
    b = make_billi((0.86, -0.12, 0), -52, 1.0)
    key(b.root, 1, (1.02, 0.02, 0)); key(b.root, 45, (0.82, -0.14, 0)); key(b.root, 90, (0.82, -0.14, 0))
    head(b, (1, 0, 0, 0), (14, 4, 0, 6), (45, 13, 0, 0), (52, 11, 3, 0), (66, 11, -7, 0), (90, 12, -8, 0))
    for f, s in ((1, 1), (45, 1), (48, 0.985), (54, 1.01), (60, 1)):
        key(bowl["RASGULLA_pivot"], f, sc=(1, 1, s))
    tail(b, 90)
    view((1, (0.02, -8.3, 1.9), (0.0, 0, 1.02)), (90, (0.02, -7.1, 1.75), (0.0, 0, 1.06)), lens=48)


# ---------- S2 ----------
def S2_expert():
    begin(80)
    terrace()
    rig, g = make_guttu((-0.55, -0.6, 0), 0.86, "stand")
    rig.rotation_euler = (0, 0, R(8))
    add("rasgulla_bowl", loc=(1.02, -0.1, 0), scale=0.72)
    b = make_billi((1.50, 2.6, 0), -18, 0.95)
    head(b, (1, 6, 0, 0), (40, 6, 0, 0), (50, 2, 0, -18), (80, 2, 0, -18))
    tail(b, 80)
    # hand on hip; the other wing goes up like a professor's finger on "Main..."
    bpy.context.view_layer.update()
    g["Wing_R_pivot"].rotation_euler = (R(14), R(-158), 0)
    w, low, up = g["Wing_L_pivot"], wing_dir(g, "Wing_L_pivot", (0.75, -0.45, -0.35)), wing_dir(g, "Wing_L_pivot", (0.45, -0.25, 1.0))
    peak = wing_dir(g, "Wing_L_pivot", (0.36, -0.25, 1.08))
    for f, v in ((1, low), (22, low), (30, peak), (35, up), (80, up)):
        key(w, f, rot=v)
    for f, x, z in ((1, 0, 0), (22, 0, 0), (30, -6, 6), (44, -6, 6), (52, -9, 10), (80, -9, 10)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    view((1, (0.05, -9.4, 2.0), (0.05, 0, 1.22)), (80, (0.05, -8.6, 1.95), (0.05, 0, 1.28)), lens=46)


# ---------- S3 ----------
def S3_gene():
    begin(110, studio=True)
    studio_colour(add("studio"), (0.03, 0.30, 0.62), (0.45, 0.85, 1))
    a, c = mat("Strand red", (1, 0.30, 0.30), 0.3, coat=0.6), mat("Strand gold", (1, 0.68, 0.08), 0.3, coat=0.6)
    ru, br = mat("Rung", (0.95, 0.96, 1), 0.35), mat("Rung broken", (0.72, 0.03, 0.06), 0.35, coat=0.5)
    H, n = 4.4, 60
    spin = empty("DNA_pivot", (0, 0, 0.55))
    P = lambda i, s: Vector((math.cos(i * 0.16) * 0.95 * s, math.sin(i * 0.16) * 0.95 * s, H * i / n))
    for s, m in ((1, a), (-1, c)):
        tube("Strand", [P(i, s) for i in range(n + 1)], 0.13, m, spin)
        for i in (0, n):
            ball("Strand end", P(i, s), 0.135, m, spin, seg=24)
    BAD, SNAP = 32, 55
    # she stops turning with the weak rung facing us
    stop = -BAD * 0.16
    for f, z in ((1, stop - 4.4), (46, stop - 0.12), (52, stop), (110, stop + 0.30)):
        key(spin, f, rot=(0, 0, z))
    for i in range(2, n, 5):
        p, q = P(i, 1), P(i, -1)
        if i != BAD:
            tube("Rung", [p, p.lerp(q, 0.5), q], 0.075, ru, spin)
            continue
        whole = empty("WHOLE_rung", (0, 0, 0), spin)
        tube("Rung", [p, p.lerp(q, 0.5), q], 0.075, ru, whole)
        shown(whole, 1, SNAP)
        for k, (u, way) in enumerate(((p, q - p), (q, p - q))):
            h = empty(f"STUB{k}", u, spin)
            d = way * 0.33
            tube("Stub", [(0, 0, 0), tuple(d * 0.5), tuple(d)], 0.085, br, h)
            ball("Stub end", tuple(d), 0.10, br, h, seg=16)
            shown(h, SNAP)
            ax = 1 if way.x > 0 else -1
            for f, v in ((SNAP, 0), (SNAP + 3, 34), (SNAP + 7, 14), (SNAP + 11, 24), (SNAP + 15, 20)):
                key(h, f, rot=(0, R(ax * v), 0))
    zc = 0.55 + H * BAD / n
    bit = empty("BIT", (0, -0.2, zc))
    tube("Bit", [(-0.24, 0, 0), (0, 0, 0), (0.24, 0, 0)], 0.085, br, bit)
    shown(bit, SNAP)
    for f, p, r in ((SNAP, (0, -0.3, zc), 0), (SNAP + 6, (0.12, -1.3, zc + 0.65), 150), (SNAP + 20, (0.4, -2.0, 0.09), 520), (SNAP + 24, (0.47, -2.1, 0.30), 600), (SNAP + 28, (0.52, -2.2, 0.09), 720)):
        key(bit, f, p, (0, R(r), 0))
    random.seed(3)
    for k in range(12):
        an, v = random.uniform(0, math.tau), random.uniform(0.7, 1.5)
        o = ball(f"Chip{k}", (0, 0, 0), 0.05, br, seg=10)
        shown(o, SNAP, SNAP + 18)
        for u in (0, 5, 10, 18):
            t = u / 18
            key(o, SNAP + u, (math.cos(an) * v * t, -0.4 - t, zc + math.sin(an) * v * t + 1.3 * t - 3.0 * t * t), sc=random.uniform(0.03, 0.06))
    c_, t_ = view((1, (0.3, -11.6, 3.0), (0, 0, 2.35)), (48, (0, -10.4, 3.0), (0, 0, 2.5)), (56, (0, -9.2, 3.0), (0, 0, 3.0)), (110, (-0.15, -8.7, 3.0), (0, 0, 2.98)), lens=50)


def S3B_lick():
    begin(80, studio=True)
    studio_colour(add("studio"), (0.36, 0.14, 0.62), (0.80, 0.62, 1))
    bowl = add("rasgulla_bowl", loc=(-0.66, -0.80, 0), scale=0.95)
    b = make_billi((0.60, -0.12, 0), -50, 1.05, licks=True)
    t = b["BILLI_tongue_pivot"]
    for f, sc, x in ((1, (0.001,) * 3, 10), (8, (0.001,) * 3, 10), (11, (1, 1.35, 1), 22), (19, (1.1, 1.45, 1), -20), (23, (1, 1.0, 1), 0), (30, (1, 0.9, 1), 14), (80, (1, 0.9, 1), 14)):
        key(t, f, rot=(R(x), 0, 0), sc=sc)
    head(b, (1, 8, 0, 0), (8, 14, 0, 0), (11, 18, 0, 0), (19, -4, 0, 0), (26, 2, 0, 0), (38, 2, 0, 0), (48, 0, 0, 46), (80, 0, 0, 48))
    for f, s in ((1, (1, 1, 1)), (10, (1, 1, 1)), (13, (1.03, 1.03, 0.95)), (18, (0.98, 0.98, 1.04)), (24, (1.01, 1.01, 0.99)), (30, (1, 1, 1))):
        key(bowl["RASGULLA_pivot"], f, sc=s)
    tail(b, 80, 7, 20)
    view((1, (0, -9.0, 2.0), (0, 0, 1.18)), (80, (0.05, -7.6, 1.9), (0.1, 0, 1.26)), lens=48)


# ---------- S4 ----------
GX, GS = (-1.2, -1.15, 0), 0.47
BP, BS = (0.18, 0.1, 0), 1.0
DP = (1.5, 0.45, 0)


def S4_cash():
    begin(100)
    terrace()
    rig, g = make_guttu(GX, GS)
    for i, o in enumerate(g.all("Foot")):  # one lazy push
        if o.location.x > 0 or i == 1:
            l, r = tuple(o.location), tuple(o.rotation_euler)
            for f, dz in ((1, 0.12), (4, 0.16), (12, -0.42), (22, -0.3), (34, 0)):
                key(o, f, (l[0], l[1], l[2] + dz), r)
            break
    cash = add("cash_pile", scale=0.92)
    for f, x in ((1, -0.62), (4, -0.62), (13, 0.0), (16, 0.04), (100, 0.04)):
        key(cash.root, f, (x, -1.45, 0))
    b = make_billi(BP, -4, BS, gulps=True)
    # ten bundles jump into her mouth, faster and faster
    eat = [20, 29, 37, 44, 50, 56, 62, 67, 72, 77]
    into = Vector((0.16, -0.62, 1.42))
    for k, f in enumerate(eat):
        p = cash[f"CASH_b{k}_pivot"]
        l, r = p.location.copy(), p.rotation_euler.copy()
        end = (into - Vector((0.04, -1.45, 0))) / 0.92
        mid = (l + end) / 2 + Vector((0.25 * (-1) ** k, -0.35, 0.55))
        key(p, 1, tuple(l), tuple(r), 1)
        key(p, f - 5, tuple(l), tuple(r), 1)
        key(p, f - 2, tuple(mid), (R(-70), R(40 * (-1) ** k), r.z), 1)
        key(p, f + 1, tuple(end), (R(-100), 0, 0), (0.8, 0.8, 0.8))
        key(p, f + 2, tuple(end), (R(-100), 0, 0), 0.001)
    chew = [(1, 0), (12, 0)]
    for f in eat:
        chew += [(f - 3, 0.9), (f, 1.0), (f + 2, 0.12)]
    chew += [(82, 0), (100, 0)]
    ks = {}
    for f, v in chew:
        ks[f] = v
    mouth(b, *sorted(ks.items()))
    nod = {1: (4, 0, 0), 12: (12, 0, -4)}
    for i, f in enumerate(eat):
        nod[f - 2] = (14, 0, 0)
        nod[f + 2] = (-3, 4 * (-1) ** i, 0)
    nod[86] = (0, 0, 0); nod[100] = (0, 0, 0)
    grow = lambda f: 1 + 0.13 * max(0, min(1, (f - 20) / 60))
    head(b, *[(f, *v, 1.5 * (grow(f) - 1) * 0.5) for f, v in sorted(nod.items())])
    swell(b, (1, 1, 1), (20, 1, 1), *[(f + 6, grow(f + 6), 1 + (grow(f + 6) - 1) * 0.5) for f in eat], (100, 1.13, 1.065))
    # lumps slide down her throat
    for k in range(3):
        p = b[f"BILLI_lump{k}_pivot"]
        key(p, 1, (0, -0.24, 1.50), sc=0.001)
        for f in eat[k::3]:
            key(p, f + 1, (0, -0.22, 1.50), sc=0.001)
            key(p, f + 4, (0, -0.27, 1.32), sc=1)
            key(p, f + 9, (0, -0.33, 1.0), sc=(1.12, 1.1, 1))
            key(p, f + 14, (0, -0.33, 0.68), sc=0.75)
            key(p, f + 16, (0, -0.2, 0.6), sc=0.001)
    tail(b, 100, 12, 10)
    d = make_driver(DP, -24, 1.0, "tired", (-0.45, -0.25))
    cup = chai((0, 0, 0), 1.5)
    hold_cup(d, cup)
    face_change(d, 44, "shock", (-0.45, 0.0))
    for f, x, z in ((1, 0, 0), (42, 0, 0), (46, -9, 0), (52, -5, 0), (100, -5, 0)):
        key(d["DRIVER_head_pivot"], f, rot=(R(x), 0, R(z)))
    key_label("₹100 CRORE", (0.08, 0.5, 3.72), 0.60, (1, 0.62, 0.02), 26)
    key_label("= 1 BILLION", (0.08, 0.5, 3.12), 0.56, (0.16, 0.80, 0.32), 46)
    view((1, (0.05, -11.2, 2.3), (0.08, 0, 1.62)), (100, (0.05, -10.4, 2.2), (0.08, 0, 1.66)), lens=46)


def key_label(text, loc, size, colour, f):
    r = empty("LABEL " + text[-7:], loc)
    m = mat("Num " + text, colour, 0.35, coat=0.4)
    if text[0] == "₹":
        t = txt("Num", text[1:], (0.22, 0, 0), size, m, r, ex=0.09, bev=0.025)
        bpy.context.view_layer.update()
        s = txt("Num rupee", "₹", (0.22 - t.dimensions.x / 2 - size * 0.36, 0, size * 0.02), size * 1.2, m, r, ex=0.09, bev=0.02)
        s.data.font = bpy.data.fonts.load(RUPEE, check_existing=True)
    else:
        txt("Num", text, (0, 0, 0), size, m, r, ex=0.09, bev=0.025)
    key(r, 1, sc=0.001)
    pop_in(r, f)


def hold_cup(d, cup):
    """Put the glass in his screen-left hand, upright."""
    bpy.context.view_layer.update()
    e = d["Driver_elbow_L_pivot"]
    kids = [o for o in e.children_recursive if o.type == "MESH"]
    far = max(kids, key=lambda o: (o.matrix_world.translation - e.matrix_world.translation).length)
    cup.location = far.matrix_world.translation + Vector((0.0, -0.10, 0.04))


# ---------- S5 ----------
def S5_bling():
    begin(24)
    terrace()
    make_guttu((-0.84, -1.5, 0), 0.46)
    b = make_billi((0.32, 0, 0), -4, 1.08, bling=True)
    billi_bling(b, (4, 8, 12, 16))
    swell(b, (1, 1.13, 1.065), (4, 1.13, 1.065), (5, 1.17, 1.03), (7, 1.12, 1.08), (8, 1.13, 1.065), (9, 1.17, 1.03), (11, 1.12, 1.08), (12, 1.13, 1.065), (13, 1.19, 1.01), (16, 1.13, 1.065), (17, 1.17, 1.03), (20, 1.13, 1.065))
    head(b, (1, 0, 0, 0, 0.05), (4, 0, 0, 0, 0.05), (5, 5, 0, 0, 0.0), (8, 0, 0, 0, 0.06), (9, -5, 0, 0, 0.05), (12, 0, 0, 0, 0.05), (13, 6, 0, 0, -0.03), (16, 0, 0, 0, 0.05), (18, -4, -5, 0, 0.06), (24, -4, -5, 0, 0.06))
    mouth(b, (1, 0), (14, 0), (17, 0.34), (24, 0.30))
    d = make_driver((1.66, 0.75, 0), -24, 0.95, "shock", (-0.45, 0.1))
    cup = chai((0, 0, 0), 1.4)
    hold_cup(d, cup)
    view((1, (0, -9.6, 1.9), (0.02, 0, 1.45)), (24, (0, -9.0, 1.85), (0.02, 0, 1.47)), lens=46)


# ---------- S6 ----------
def S6_shout():
    begin(50)
    terrace()
    b = make_billi((0.50, 0.2, 0), -3, 1.12, bling=True)
    billi_bling(b)
    H = lambda h: 1.5 * (h - 1)
    sw = ((1, 1.13, 1.06), (5, 1.75, 1.26), (8, 2.08, 1.40), (12, 1.86, 1.30), (16, 1.96, 1.34), (50, 2.10, 1.42))
    swell(b, *sw)
    key(b["BILLI_tail_pivot"], 1, (0.12, 0.48, 0.16)); key(b["BILLI_tail_pivot"], 8, (0.75, 0.85, 0.16)); 
    head(b, (1, 0, 0, 0, H(1.06)), (5, -10, 0, 0, H(1.26)), (8, -17, 0, 0, H(1.40)), (12, -13, 3, 0, H(1.30)), (16, -15, -3, 0, H(1.34)), (24, -15, 3, 0, H(1.36)), (32, -16, -3, 0, H(1.38)), (40, -17, 3, 0, H(1.40)), (50, -18, 0, 0, H(1.42)))
    mouth(b, (1, 0.3), (4, 1.0), (8, 1.25), (14, 1.05), (22, 1.2), (30, 1.08), (38, 1.22), (46, 1.1), (50, 1.15))
    rig, g = make_guttu((-0.55, -1.5, 0), 0.58, "stand")
    for f, x, sc, tilt in ((1, -0.55, (1, 1, 1), 0), (4, -0.62, (0.95, 1, 1.02), -2), (8, -0.93, (0.50, 1.02, 1.17), -7), (12, -0.86, (0.62, 1.02, 1.10), -4), (16, -0.87, (0.57, 1.02, 1.12), -5), (50, -0.80, (0.54, 1.02, 1.13), -5)):
        key(rig, f, (x, -1.5, 0), (0, R(tilt), 0), sc)
    view((1, (0.0, -8.9, 0.6), (0, 0, 1.55)), (8, (0.02, -7.5, 0.45), (0.02, 0, 1.74)), (50, (0.02, -6.9, 0.4), (0.02, 0, 1.80)), lens=40)


# ---------- S7 ----------
def S7_burst():
    END = 40
    begin(47)
    terrace()
    b = make_billi((-0.78, 1.4, 0), 42, 1.05, bling=True)
    billi_bling(b)
    beats = range(1, END, 3)
    swell(b, *[(f + j, 1.62 + v, 1.22 - v * 0.6) for f in beats for j, v in ((0, 0.07), (2, -0.02))])
    head(b, *[(f + j, x, 0, 0, 0.33 + u) for f in beats for j, x, u in ((0, -13, 0.03), (2, -4, 0))])
    mouth(b, *[(f + j, v) for f in beats for j, v in ((0, 1.25), (2, 0.8))])
    key(b["BILLI_tail_pivot"], 1, (-0.5, 0.75, 0.16))

    src, way = Vector((-0.16, 0.62, 2.02)), Vector((0.8, -0.32, 0.36))
    random.seed(11)
    for i in range(120):
        r = note(f"NOTE{i}")
        s, f0 = 0.72, 1 + i * 0.32
        v = way * random.uniform(4.6, 7.2) + Vector((random.gauss(0, 0.8), random.gauss(-0.5, 0.9), random.gauss(0.2, 0.75)))
        if i % 5 == 0:  # some whizz low, right over Guttu
            v = Vector((random.uniform(0.6, 2.4), random.uniform(-5.6, -3.8), random.uniform(0.1, 1.0)))
        spin, off = [random.uniform(-14, 14) for _ in range(3)], [random.uniform(0, 6) for _ in range(3)]
        start_f = max(1, round(f0))
        shown(r, start_f)
        for f in range(start_f, 48, 2):
            t = (f - f0) / 30
            t = max(0, t)
            drag = (1 - math.exp(-1.3 * t)) / 1.3
            p = src + v * drag * 1.5 + Vector((0, 0, -1.6 * t * t))
            p.z = max(p.z, 0.03)
            key(r, f, tuple(p), [o + q * t for o, q in zip(off, spin)], s * min(1, 0.25 + t * 7))
        steady(r)

    d = add("driver_v2", loc=(1.15, 0.35, 0), scale=0.95)
    driver_expression(d, "panic")
    for f, p, r in ((1, (1.12, 0.35, 0), (0, 0, -20)), (4, (1.18, 0.35, 0.05), (0, 14, -14)), (9, (1.45, 0.25, 1.55), (-10, 60, 0)), (16, (1.5, 0.1, 3.0), (-20, 190, 10)), (25, (2.1, -0.1, 4.2), (-10, 330, 10)), (34, (3.6, -0.3, 4.4), (0, 470, 0)), (47, (6, -0.5, 3), (0, 600, 0))):
        key(d.root, f, p, [R(a) for a in r])
    for side, s in (("L", 1), ("R", -1)):
        for f in range(4, 48, 4):
            k = s if (f // 4) % 2 else -s
            key(d[f"DRIVER_leg_{side}_pivot"], f, rot=(R(-12 + 42 * k), 0, 0))
            key(d[f"Driver_knee_{side}_pivot"], f, rot=(R(60), 0, 0))

    # leaning back on a stack of cash, one unhurried sip
    for i, (x, y, z, a) in enumerate(((-0.27, 0.12, 0, 4), (0.27, 0.12, 0, -5), (-0.26, -0.16, 0, -3), (0.27, -0.16, 0, 6), (-0.25, 0.0, 1, 5), (0.26, 0.0, 1, -4), (0.0, 0.0, 2, 2))):
        c = add("cash_pile", loc=(0.22 + x, -3.0 + y, 0), rot=(0, 0, a))
        for k in range(1, 10):
            drop_part(c, f"CASH_b{k}_pivot")
        c["CASH_b0_pivot"].location = (0, 0, 0.075 + 0.15 * z)
    rig, g = make_guttu((0.22, -3.0, 0.42), 0.58, "sit")
    g["Wing_R_pivot"].rotation_euler = (R(8), R(-116), 0)
    cup = chai((0, 0, 0), 2.0)
    w, hold, sip = "Wing_L_pivot", (0.80, -0.62, 0.05), (-0.50, -0.80, 0.56)
    for f, way, tip in ((1, hold, 0), (9, hold, 0), (17, sip, -26), (29, sip, -32), (37, hold, 0), (47, hold, 0)):
        key(g[w], f, rot=wing_dir(g, w, way))
        key(cup, f, tuple(wing_tip(g, w, way) + Vector((0, -0.05, 0.03))), (R(tip), 0, 0))
    for f, x in ((1, 0), (9, 0), (17, -8), (29, -12), (37, 0), (47, 0)):
        key(g["Head_pivot"], f, rot=(R(x), 0, 0))

    c, t = view((1, (0.1, -11.8, 2.3), (0.1, 0, 1.75)), (3, (0.1, -11.6, 2.3), (0.1, 0, 1.78)), (47, (0.1, -10.9, 2.2), (0.1, 0, 1.82)), lens=46)
    # cut to black in the middle of the burst
    black = mat("Blackout", (0, 0, 0), 1)
    black.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    o = box("Blackout", (0.1, -10.0, 2.1), (4, 0.02, 6), black, bev=0)
    shown(o, END)


SHOTS = [f for n, f in list(globals().items()) if n[0] == "S" and n[1:2].isdigit()]
if __name__ == "__main__":
    for f in SHOTS:
        if len(sys.argv) < 2 or f.__name__.split("_")[0] in sys.argv[1:]:
            f()
            save(HERE, f.__name__)
