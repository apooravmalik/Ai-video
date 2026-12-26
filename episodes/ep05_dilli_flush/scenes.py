"""Shots for "Poori Dilli ek saath flush kare". Built from script.md and build_sheet.md.

Frame numbers are SOURCE frames (30 per second), the same ones episode.json uses.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *
import models as M

taper = M.taper

WATER = lambda: mat("Water flat", (0.02, 0.36, 0.95), 0.5, coat=0.15)
FOAM = lambda: mat("Foam", (0.90, 0.97, 1), 0.7)


def terrace():
    t = add("terrace")
    for o in t.all("Tank"):  # a black tank behind a head looks like a hat
        if abs(o.matrix_world.translation.x) < 5:
            t.parts.remove(o)
            bpy.data.objects.remove(o)


def tag(text, loc, size, colour, f):
    """A small, crisp sign that pops in."""
    o = txt("Tag " + text, text, loc, size, mat("Tag " + text, colour, 0.4, coat=0.3), None, ex=0.035, bev=0.006)
    key(o, 1, sc=0.001)
    pop_in(o, f)
    return o


# ---------- the neighbours ----------
LOOKS = {  # skin, shirt, trousers, hair, woman?
    "didi": ((0.60, 0.33, 0.20), (0.95, 0.42, 0.05), (0.75, 0.05, 0.25), (0.015, 0.012, 0.012), True),
    "bhai": ((0.42, 0.21, 0.11), (0.10, 0.40, 0.85), (0.10, 0.12, 0.25), (0.02, 0.015, 0.012), False),
    "aunty": ((0.72, 0.43, 0.28), (0.10, 0.55, 0.32), (0.92, 0.75, 0.20), (0.05, 0.03, 0.025), True),
    "chacha": ((0.55, 0.29, 0.16), (0.93, 0.92, 0.88), (0.35, 0.36, 0.40), (0.62, 0.62, 0.64), False),
    "behen": ((0.45, 0.23, 0.13), (0.62, 0.20, 0.75), (0.95, 0.85, 0.75), (0.015, 0.012, 0.012), True),
    "chhotu": ((0.66, 0.38, 0.24), (0.90, 0.12, 0.14), (0.15, 0.25, 0.55), (0.03, 0.02, 0.015), False),
}


def person(kind, parent, loc, turn, face="happy", look=(-0.45, -0.15), s=1.3):
    """A neighbour, made from the driver's rig with other clothes, hair and colours."""
    skin, shirt, legs, hair, woman = LOOKS[kind]
    d = add("driver_v2", loc=loc, rot=(0, 0, turn), scale=s, parent=parent)
    driver_expression(d, face, look=look)
    dark = lambda c, k=0.72: tuple(v * k for v in c)
    tint = {"Skin": skin, "Skin shade": dark(skin), "Khaki": shirt, "Khaki seam": dark(shirt), "Khaki trousers": legs, "Hair": hair}
    made = {}
    for o in d.parts:
        if o.type not in ("MESH", "CURVE"):
            continue
        for i, m in enumerate(o.data.materials):
            n = base(m.name) if m else ""
            if n in tint:
                made.setdefault(n, mat(f"{kind} {n}", tint[n], 0.6))
                o.data.materials[i] = made[n]
    gone = ("Towel", "Pen", "Pocket", "Watch") + (("Moustache", "Sideburn", "Placket", "Button") if woman or kind == "chhotu" else ())
    for o in [o for o in d.parts if base(o.name).startswith(gone) and o.type != "EMPTY"]:
        d.parts.remove(o)
        bpy.data.objects.remove(o)
    h, b = d["DRIVER_head_pivot"], d["DRIVER_root"]
    if woman:
        hm, sm = made["Hair"], made["Khaki"]
        for q in (-1, 1):
            d.parts.append(taper("Long hair", [(q * 0.02, 0.06, 0.50), (q * 0.20, 0.03, 0.42), (q * 0.285, 0.06, 0.12), (q * 0.27, 0.08, -0.10), (q * 0.20, 0.10, -0.20)], [0.06, 0.085, 0.10, 0.085, 0.03], hm, h))
            d.parts.append(ball("Earring", (q * 0.285, -0.03, 0.095), 0.028, mat("Gold", (0.95, 0.65, 0.15), 0.25, 1), h, seg=12))
        d.parts.append(ball("Hair fall", (0, 0.16, 0.05), (0.24, 0.12, 0.30), hm, h, seg=24))
        d.parts.append(ball("Bindi", (0, -0.226, 0.315), (0.022, 0.012, 0.022), mat("Bindi", (0.85, 0.02, 0.05), 0.4), h, seg=12))
        d.parts.append(cyl("Kurta", (0, 0, -0.27), 0.30, 0.36, sm, b, bev=0.02, r2=0.245))
    if woman or kind == "chhotu":  # a plain closed smile instead of the moustache mouth
        for o in [o for o in d.parts if base(o.name) in ("Mouth", "Tongue", "Teeth", "Lip", "Nostril side")]:
            d.parts.remove(o)
            bpy.data.objects.remove(o)
        lips = mat("Lips", (0.72, 0.08, 0.14), 0.4) if woman else mat("Lips boy", dark(skin, 0.45), 0.5)
        d.parts.append(taper("Smile", [(-0.085, -0.195, 0.085), (-0.045, -0.222, 0.060), (0, -0.230, 0.052), (0.045, -0.222, 0.060), (0.085, -0.195, 0.085)], [0.008, 0.017, 0.020, 0.017, 0.008], lips, h))
    return d


# ---------- the building, cut open: a bathroom behind every wall ----------
RW, RH, TS = 2.7, 3.0, 0.88  # room width and height, toilet size
TX, PX, PY = -0.50, 0.20, 0.36  # toilet x; person x, y
PALM_UP, PALM_DOWN = 0.30, 0.13  # height of the palm above the flush button


def palm_at(up):
    return Vector((TX + 0.13, 0.70 * TS - 0.03, 1.60 * TS + 0.05 + up))


def big_button(t):
    """A flush button you can see from across the street: red, on a chrome ring."""
    p = t["TOILET_button_pivot"]
    for o in list(p.children):
        if o in t.parts:
            t.parts.remove(o)
        bpy.data.objects.remove(o)
    t.parts.append(cyl("Button ring", (0, 0, 0.02), 0.20, 0.06, mat("Chrome", (0.80, 0.82, 0.85), 0.2, 1), p, bev=0.012))
    t.parts.append(cyl("Button red", (0, 0, 0.075), 0.145, 0.09, mat("Button red", (0.95, 0.03, 0.05), 0.35, coat=0.5), p, bev=0.02))


def press_hand(d, up, frame=None):
    """Put the person's hand over the flush button, `up` above it."""
    bpy.context.view_layer.update()
    b = d["DRIVER_root"]
    room = b.matrix_world.inverted() @ d.home
    reach(d["DRIVER_arm_L_pivot"], d["Driver_elbow_L_pivot"], 0.225, room @ palm_at(up), frame, (-0.35, -0.5, 1), 1)


def neighbour(kind, home, face="happy", s=1.3):
    """A person beside the toilet of the room whose floor middle is at `home`."""
    d = person(kind, None, Vector(home) + Vector((PX, PY, 0)), -20, face, s=s)
    d.home = Matrix.Translation(Vector(home))
    d["DRIVER_arm_R_pivot"].rotation_euler = (R(8), R(164), 0)
    return d


def freeze(name, objs, ratio):
    """Join posed parts into one light mesh for the crowd."""
    objs = [o for o in objs if o.type in ("MESH", "CURVE")]
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    mats = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        ids = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            ids.append(mats.index(m))
        for p in me.polygons:
            p.material_index = ids[p.material_index] if ids else 0
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    tmp = bpy.data.objects.new(name, out)
    bpy.context.collection.objects.link(tmp)
    k = tmp.modifiers.new("d", "DECIMATE")
    k.ratio = ratio
    bpy.context.view_layer.update()
    low = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    for p in low.polygons:
        p.use_smooth = True
    return low


def room_mesh(c, i):
    tile = M.picmat(f"Room tile {i}", M.tile_picture(c, tuple(min(255, int(v * 0.5 + 135)) for v in c), 96, 3), 0.6)
    white, floor = mat("Room white", (0.93, 0.92, 0.88), 0.8), mat(f"Room floor", (0.80, 0.74, 0.62), 0.7)
    def flat(o):
        for p in o.data.polygons:
            p.use_smooth = False
        return M.box_uv(o, 0.45)
    ps = [flat(box("w", (0, 1.15, RH / 2), (RW, 0.1, RH), tile, bev=0)), flat(box("l", (-RW / 2 + 0.03, 0.2, RH / 2), (0.06, 1.9, RH), tile, bev=0)), flat(box("rr", (RW / 2 - 0.03, 0.2, RH / 2), (0.06, 1.9, RH), tile, bev=0)),
          flat(box("f", (0, 0.2, -0.06), (RW, 1.9, 0.20), floor, bev=0)), flat(box("e", (0, -0.80, -0.06), (RW + 0.02, 0.10, 0.26), white, bev=0)), flat(box("p", (-RW / 2, -0.80, RH / 2), (0.16, 0.10, RH), white, bev=0)), flat(box("p2", (RW / 2, -0.80, RH / 2), (0.16, 0.10, RH), white, bev=0))]
    me = freeze(f"Room{i}", ps, 1.0)
    for o in ps:
        bpy.data.objects.remove(o)
    for p in me.polygons:
        p.use_smooth = False
    return me


def put(me, loc, par=None):
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    o.location, o.parent = loc, par
    return o


def building(rows, cells, hero=(0, 3), hero_kind="didi"):
    """Bathrooms at every (column) in `cells`, `rows` floors. Returns crowd groups: bodies, arms, and the hero's full rig."""
    cols = ((120, 205, 200), (250, 190, 90), (245, 150, 160), (150, 190, 245), (170, 215, 140), (205, 170, 235))
    rooms = [room_mesh(c, i) for i, c in enumerate(cols)]
    t = add("toilet", loc=(TX, 0, 0), scale=TS)
    bpy.context.view_layer.update()
    drop_part(t, "TOILET_lid_pivot")
    big_button(t)
    loo = freeze("Loo", t.parts, 0.16)
    drop(t.root)
    crowd = []
    for kind in LOOKS:
        d = neighbour(kind, (0, 0, 0), s=1.3 if kind != "chhotu" else 1.18)
        press_hand(d, PALM_UP)
        bpy.context.view_layer.update()
        arm = [d["DRIVER_arm_L_pivot"], *d["DRIVER_arm_L_pivot"].children_recursive]
        crowd.append((freeze(kind, [o for o in [d.root, *d.root.children_recursive] if o not in arm], 0.10), freeze(kind + " arm", arm, 0.22)))
        drop(d.root)
    bodies = [empty(f"BODIES{i}", (0, 0, 0)) for i in range(4)]
    arms = [empty(f"ARMS{i}", (0, 0, 0)) for i in range(4)]
    random.seed(11)
    for r in range(rows):
        for c, x in cells:
            at = Vector((x, 0, r * RH))
            put(rooms[(c * 2 + r * 3) % 6], at)
            if (c, r) == hero:
                continue
            put(loo, at)
            k = (c + 2 * r + 60) % 6
            g = random.randrange(4)
            put(crowd[k][0], at, bodies[g])
            put(crowd[k][1], at, arms[g])
    home = Vector((dict(cells)[hero[0]], 0, hero[1] * RH))
    t = add("toilet", loc=home + Vector((TX, 0, 0)), scale=TS)
    drop_part(t, "TOILET_lid_pivot")
    big_button(t)
    h = neighbour(hero_kind, home)
    return bodies, arms, h, t


def tremble(bodies, arms, f0, f1):
    """Everyone waits: small excited bounces, hands hovering."""
    for i in range(4):
        for f in range(f0, f1, 4):
            k = (f // 4 + i) % 4
            key(bodies[i], f, (0, 0, 0.018 * (0, 1, 0, 1)[k]))
            key(arms[i], f, (0.012 * (0, 1, 0, -1)[k], 0, 0.035 * (0, 1, 0, 1)[k]))


# ---------- S1 ----------
CELLS = [(c, c * RW + (0.9 if c > 2 else -0.9 if c < -2 else 0)) for c in range(-5, 6)]


def S1_hook():
    """One person about to flush. Then the camera pulls back: the whole building is about to flush."""
    END = 105
    begin(END)
    ROWS = 8
    bodies, arms, h, t = building(ROWS, CELLS)
    tremble(bodies, arms, 1, END + 4)
    for f in range(1, 60, 4):
        press_hand(h, PALM_UP - 0.06 + 0.05 * math.sin(f * 0.9), f)
    for f, x, z in ((1, 0, 0), (20, 6, -6), (34, 0, 8), (60, 4, -4)):
        key(h["DRIVER_head_pivot"], f, rot=(R(x), 0, R(z)))
    # roofs, with Guttu already on his throne
    cap, tank = mat("Cap", (0.95, 0.93, 0.88), 0.8), mat("Tank", (0.03, 0.03, 0.04), 0.5)
    for x, w in ((0, 5), (4 * RW + 0.9, 3), (-4 * RW - 0.9, 3)):
        box("Roof slab", (x, 0.2, ROWS * RH + 0.05), (w * RW + 0.3, 2.3, 0.3), cap, bev=0.03)
        cyl("Roof tank", (x + w * RW * 0.32, 0.6, ROWS * RH + 0.75), 0.55, 1.1, tank, bev=0.08)
    add("toilet", loc=(-0.6, 0, ROWS * RH + 0.2), scale=1.1)
    make_guttu((-0.6, -0.1, ROWS * RH + 1.06), 0.64, "sit", tiffin=False)
    M.city(-1, 14, 16, 5)
    r = 3 * RH
    view((1, (0.15, -4.3, r + 1.75), (-0.12, 0, r + 1.32)), (26, (0.15, -4.6, r + 1.75), (-0.12, 0, r + 1.32)), (90, (0, -34, 15.5), (0, 0, 13.6)), (END, (0, -35, 15.5), (0, 0, 13.6)), lens=42)


# ---------- S2 ----------
def S2_expert():
    begin(120)
    terrace()
    add("toilet", loc=(0, 0, 0), scale=1.35)
    rig, g = make_guttu((0, -0.12, 1.06), 0.78, "sit")
    tif = g["DABBA_sponsor_slot"]
    tif.location = (1.28, -0.35, -1.06)
    w = g["Wing_L_pivot"]
    r = tuple(w.rotation_euler)
    for f, a in ((1, 0), (14, 0), (22, 116), (27, 104), (34, 112), (48, 108), (60, 0), (120, 0)):
        key(w, f, rot=(r[0], r[1] + R(a), r[2]))
    for f, x, z in ((1, 0, 0), (14, 0, 0), (22, 7, 8), (48, 7, 8), (60, 0, 0), (74, -5, -6), (120, -5, -6)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    view((1, (-0.5, -9.2, 2.5), (0.12, 0, 2.05)), (120, (-0.1, -7.7, 2.5), (0.10, 0, 2.25)), lens=46)


# ---------- S3 ----------
PRESS = 118


def S3_flush():
    """Three, two, one: every hand comes down on its flush button at once."""
    END = 165
    begin(END)
    bodies, arms, h, t = building(6, [(c, c * RW) for c in range(-3, 4)], (0, 2), "didi")
    tremble(bodies, arms, 1, PRESS - 12)
    for i in range(4):
        a, b = arms[i], bodies[i]
        for f, z in ((PRESS - 10, 0.02), (PRESS - 4, 0.12), (PRESS, PALM_DOWN - PALM_UP), (PRESS + 24, PALM_DOWN - PALM_UP), (PRESS + 34 + 2 * i, 0.03), (END, 0.03)):
            key(a, f, (0, 0, z))
        for f, z in ((PRESS - 10, 0), (PRESS - 4, 0.05), (PRESS, -0.02), (PRESS + 6, 0), (END, 0)):
            key(b, f, (0, 0, z))
    for f in range(1, PRESS - 10, 5):
        press_hand(h, PALM_UP - 0.05 + 0.04 * math.sin(f), f)
    for f, u in ((PRESS - 4, PALM_UP + 0.08), (PRESS - 2, PALM_UP - 0.05), (PRESS, PALM_DOWN), (PRESS + 24, PALM_DOWN), (PRESS + 36, PALM_UP), (END, PALM_UP)):
        press_hand(h, u, f)
    # the flush itself: a splash jumps out of every bowl
    w, fo = WATER(), FOAM()
    e = empty("tmp", (0, 0, 0))
    rnd = random.Random(3)
    ps = []
    for i in range(12):
        a, r = i * math.tau / 12, rnd.uniform(0.15, 0.42)
        ps.append(ball("s", (TX + math.cos(a) * r, -0.05 + math.sin(a) * r * 0.8, 0.62 + rnd.uniform(0.0, 0.34)), rnd.uniform(0.07, 0.14), w if i % 3 else fo, seg=12))
    ps.append(ball("m", (TX, -0.05, 0.62), (0.34, 0.40, 0.16), w, seg=20))
    me = freeze("Splash", ps, 1.0)
    for o in ps:
        bpy.data.objects.remove(o)
    drop(e)
    for r in range(6):
        g = empty(f"SPLASH{r}", (0, 0, r * RH + 0.55))
        for c in range(-3, 4):
            put(me, (c * RW, 0, -0.55), g)
        for f, z, k in ((1, 0, 0.001), (PRESS + 2, 0, 0.001), (PRESS + 6, 0.10, 1.15), (PRESS + 10, 0.02, 0.8), (PRESS + 15, 0.08, 1.05), (PRESS + 20, 0.0, 0.75), (PRESS + 28, -0.2, 0.001)):
            key(g, f, (0, 0, r * RH + 0.55 + z), sc=(1, 1, k))
        shown(g, PRESS + 2, PRESS + 27)
    y = -1.4
    for n, f0, f1 in (("3", 74, 88), ("2", 89, 103), ("1", 104, PRESS)):
        o = label(n, (0, y, 2.5 * RH + 0.1), 3.0, (0.92, 0.06, 0.10), name="N" + n)
        o.data.extrude = 0.2
        for f, q in ((f0, 0.001), (f0 + 3, 1.25), (f0 + 6, 1.0), (f1 - 1, 0.94)):
            key(o, f, sc=q)
        shown(o, f0, f1)
    z = 2 * RH + 1.4
    view((1, (0, -12.6, z + 0.5), (0, 0, z)), (PRESS - 6, (0, -11.0, z + 0.4), (0, 0, z)), (PRESS, (0, -8.6, z + 0.3), (0, 0, z)), (PRESS + 5, (0, -9.0, z + 0.3), (0, 0, z)), (END, (0, -9.2, z + 0.3), (0, 0, z)), lens=42)


# ---------- S4 ----------
def bucket_mesh():
    red, w = mat("Bucket red", (0.88, 0.10, 0.10), 0.35, coat=0.4), WATER()
    ps = [cyl("b", (0, 0, 0.36), 0.30, 0.72, red, bev=0, r2=0.42), tor("r", (0, 0, 0.72), 0.42, 0.035, red), cyl("w", (0, 0, 0.70), 0.39, 0.05, w, bev=0)]
    return M.fuse("Bucket", ps, empty("BUCKET_e", (0, 0, 0))).data


def S4_buckets():
    begin(150, studio=True)
    studio_colour(add("studio"), (0.02, 0.26, 0.55), (0.40, 0.80, 1))
    red, w = mat("Bucket red one", (0.88, 0.10, 0.10), 0.35, coat=0.4), WATER()
    flushers = empty("FLUSHERS", (0, 0, 0))
    home = Vector((-0.35, 0.2, 0))
    t = add("toilet", loc=home + Vector((TX, 0, 0)), scale=TS)
    drop_part(t, "TOILET_lid_pivot")
    big_button(t)
    d = neighbour("didi", home)
    for f, u in ((1, PALM_UP), (3, PALM_UP + 0.05), (7, PALM_DOWN), (30, PALM_DOWN), (40, PALM_UP), (66, PALM_UP)):
        press_hand(d, u, f)
    for f, x, z in ((1, 6, -8), (12, 6, -8), (24, 0, 22), (66, 0, 22)):
        key(d["DRIVER_head_pivot"], f, rot=(R(x), 0, R(z)))
    for o in (t.root, d.root):
        o.parent = flushers
    # a clear pipe takes that one flush to a bucket
    first = empty("FIRST", (0.98, -0.75, 0))
    pipe = mat("Pipe steel", (0.60, 0.64, 0.70), 0.35, 0.5)
    tube("Out pipe", [(TX - 0.35, -0.02, 0.25), (TX - 0.30, -0.75, 0.22), (0.0, -0.95, 0.20), (0.42, -0.85, 0.35), (0.50, -0.78, 1.05), (0.62, -0.76, 1.28), (0.86, -0.75, 1.28), (0.96, -0.75, 1.10)], 0.085, pipe, flushers)
    cyl("Bucket one", (0, 0, 0.36), 0.30, 0.72, red, first, bev=0.01, r2=0.42)
    tor("Bucket rim", (0, 0, 0.72), 0.42, 0.035, red, first)
    top = cyl("Fill", (0, 0, 0.70), 0.39, 0.05, w, first, bev=0)
    for f, z, s_ in ((1, 0.20, 0.72), (12, 0.20, 0.72), (34, 0.72, 1.0)):
        key(top, f, (0, 0, z), sc=(s_, s_, 1))
    jet = cyl("Stream", (0.98, -0.75, 0.75), 0.06, 0.75, w, bev=0.02)
    shown(jet, 10, 34)
    for f in range(10, 34, 3):
        key(jet, f, sc=(1 + 0.18 * (f % 2), 1, 1))
    key(flushers, 1, (0, 0, 0), sc=1); key(flushers, 70, (0, 0, 0), sc=1); key(flushers, 76, (-0.2, 0, 0), sc=0.001)
    key(first, 1, (0.98, -0.75, 0)); key(first, 70, (0.98, -0.75, 0)); key(first, 80, (0, -0.6, 0))
    n6 = tag("1 FLUSH = 6 LITRE", (0, -0.4, 2.95), 0.36, (1, 0.72, 0.05), 30)
    key(n6, 72, sc=1); key(n6, 77, sc=0.001)
    # one bucket becomes a mountain
    me = bucket_mesh()
    for o in [o for o in bpy.data.objects if o.name.startswith(("Bucket",)) and o.data == me]:
        bpy.data.objects.remove(o)
    rows, n = [], 0
    for lvl in range(9):
        r = empty(f"ROW{lvl}", (0, 0.4, lvl * 0.74))
        half = 9 - lvl
        for d in range(4):
            for i in range(half):
                o = bpy.data.objects.new("B", me)
                bpy.context.collection.objects.link(o)
                o.parent, o.location = r, ((i - (half - 1) / 2) * 0.90, d * 0.85, 0)
        f = 74 + lvl * 4
        key(r, 1, sc=0.001); key(r, f, sc=0.001); key(r, f + 4, sc=1.12); key(r, f + 7, sc=1)
    big = label("12 CRORE", (0, -1.2, 8.75), 1.25)
    lit = label("LITRE", (0, -1.2, 7.65), 1.0, (0.25, 0.75, 1))
    pop_in(big, 112); pop_in(lit, 117)
    key(big, 1, sc=0.001); key(lit, 1, sc=0.001)
    view((1, (0.3, -8.0, 2.4), (0, 0, 1.75)), (66, (0.1, -7.4, 2.3), (0, 0, 1.75)), (106, (-0.4, -18.6, 6.0), (0, 0, 5.75)), (150, (0.3, -18.0, 5.9), (0, 0, 5.8)), lens=46)


# ---------- S5 ----------
def S5_pools():
    begin(110, studio=True)
    studio_colour(add("studio"), (0.42, 0.16, 0.60), (0.85, 0.62, 1))
    rim, w = mat("Pool rim", (0.95, 0.97, 1), 0.3, coat=0.5), WATER()
    side, lane = mat("Pool side", (0.12, 0.66, 0.86), 0.35), mat("Pool lane", (1, 0.75, 0.1), 0.5)
    H, N = 0.36, 48
    ps = [box("s", (0, 0, H / 2 - 0.02), (3.0, 1.9, H - 0.06), side, bev=0), box("w", (0, 0, H - 0.05), (2.8, 1.7, 0.05), w, bev=0)]
    for y in (-0.92, 0.92):
        ps.append(box("r", (0, y, H - 0.05), (3.1, 0.13, 0.10), rim, bev=0))
    for x in (-1.48, 1.48):
        ps.append(box("r", (x, 0, H - 0.05), (0.13, 1.9, 0.10), rim, bev=0))
    ps += [box("l", (0, y, H - 0.02), (2.7, 0.035, 0.02), lane, bev=0) for y in (-0.42, 0, 0.42)]
    me = M.fuse("Pool", ps, empty("POOL_e", (0, 0, 0))).data
    bpy.data.objects.remove(next(o for o in bpy.data.objects if o.data == me))
    random.seed(2)
    t, land = 6.0, []
    gap = 11.0
    for i in range(N):
        land.append(round(t))
        t += gap
        gap = max(0.86, gap * 0.80)
    for i, f in enumerate(land):
        o = bpy.data.objects.new(f"POOL{i}", me)
        bpy.context.collection.objects.link(o)
        z, a = i * H, R(random.uniform(-2.2, 2.2))
        fall = 6
        shown(o, max(1, f - fall))
        key(o, max(1, f - fall), (0, 0, z + 4.2), (0, 0, a)); key(o, f, (0, 0, z), (0, 0, a))
        if i < 8:
            key(o, f + 2, (0, 0, z), (0, 0, a), (1.05, 1.05, 0.86)); key(o, f + 5, (0, 0, z), (0, 0, a), (1, 1, 1))
        steady(o)
    end, top = land[-1], N * H
    print("  pools land at", land)
    ring = empty("RING", (0, 0, 0))
    M_r, M_w = mat("Ring red", (0.95, 0.12, 0.14), 0.3, coat=0.6), mat("Ring white", (0.97, 0.97, 0.97), 0.3, coat=0.6)
    tor("Ring", (0, 0, 0), 0.52, 0.17, M_r, ring)
    for k in range(4):
        ball("Ring band", (math.cos(k * math.pi / 2 + 0.78) * 0.52, math.sin(k * math.pi / 2 + 0.78) * 0.52, 0), (0.18, 0.18, 0.185), M_w, ring)
    rig, g = make_guttu((0, 0, 0), 0.60, "sit", tiffin=False)
    rig.parent = ring
    rig.location = (0, 0, 0.0)
    shown(ring, end - 3)
    for f, z, r in ((end - 3, 5.5, 0), (end + 4, 0.02, 0), (end + 8, 0.18, 4), (end + 13, 0.06, -3), (end + 24, 0.14, 3), (end + 38, 0.08, -3), (110, 0.12, 2)):
        key(ring, max(1, min(f, 110)), (0, 0, top + z), (0, R(r), R(r * 2)))
    n1, n2 = label("~50 OLYMPIC", (0, -1.5, top - 1.05), 0.66, (0.88, 0.04, 0.12)), label("POOLS", (0, -1.5, top - 1.72), 0.80, (0.88, 0.04, 0.12))
    for o, f in ((n1, end + 5), (n2, end + 9)):
        key(o, 1, sc=0.001); pop_in(o, f)
    mid = land[8]
    view((1, (-0.4, -8.2, 6.6), (0, 0, 0.9)), (land[2], (-0.4, -8.8, 7.0), (0, 0, 1.1)), (mid, (-0.3, -9.8, 9.2), (0, 0, 2.7)), (end, (0, -9.6, top + 5.6), (0, 0, top - 0.55)), (110, (0.2, -8.8, top + 5.0), (0, 0, top - 0.25)), lens=46)


# ---------- S6 ----------
def droplet(name, s, mood, par=None):
    """A drop of water with a face."""
    w = WATER()
    wh, bk = mat("Eye white", (0.95, 0.95, 0.93), 0.15, coat=1), mat("Pupil", (0.004, 0.004, 0.006), 0.1, coat=1)
    r = empty(name, (0, 0, 0), par)
    b = empty(name + "_b", (0, 0, 0), r)
    b.scale = (s,) * 3
    ball("Drop", (0, 0, 0), (0.5, 0.42, 0.5), w, b, seg=24)
    M.turned("Drop tip", [(0.22, 0.44, 0.37, 0), (0.42, 0.33, 0.28, 0), (0.62, 0.17, 0.15, 0), (0.80, 0.05, 0.05, 0), (0.86, 0.01, 0.01, 0)], w, b, 20)
    for q in (-1, 1):
        ball("De", (q * 0.17, -0.36, 0.12), 0.13, wh, b, seg=16)
        ball("Dp", (q * 0.15, -0.475, 0.12), (0.06, 0.03, 0.06), bk, b, seg=12)
        if mood == "push":
            tube("Db", [(q * 0.06, -0.48, 0.24), (q * 0.17, -0.47, 0.31), (q * 0.29, -0.42, 0.35)], 0.028, bk, b)
    if mood == "push":
        ball("Dm", (0, -0.42, -0.14), (0.12, 0.05, 0.09), bk, b, seg=14)
    else:
        tube("Dm", [(-0.13, -0.43, -0.08), (0, -0.46, -0.17), (0.13, -0.43, -0.08)], 0.026, bk, b)
    return r


def S6_pipes():
    END = 200
    begin(END)
    # the lane on top, and a slice through the ground under it
    earth, stone = mat("Earth cut", (0.42, 0.22, 0.11), 0.95), mat("Earth stone", (0.30, 0.15, 0.08), 0.95)
    road, iron = mat("Gali road", (0.36, 0.33, 0.31), 0.95), mat("Manhole iron", (0.16, 0.17, 0.20), 0.45, 0.6)
    pipe, inner = mat("Pipe steel", (0.60, 0.64, 0.70), 0.35, 0.5), mat("Pipe inside", (0.13, 0.15, 0.20), 0.8)
    rust = mat("Pipe thin", (0.80, 0.36, 0.14), 0.45, coat=0.3)
    w = WATER()
    SX = 7.0  # the manhole shaft
    box("Ground cut", (3, 2.0, -3.0), (44, 1.6, 12.0), earth, bev=0)
    box("Road top", (3, 5.8, 3.12), (44, 8.0, 0.24), road, bev=0)
    for x0, x1 in ((-19, SX - 1.15), (SX + 1.15, 25)):
        box("Road front", ((x0 + x1) / 2, 0.9, 3.12), (x1 - x0, 1.8, 0.24), road, bev=0)
    random.seed(3)
    for i in range(70):
        x, z = random.uniform(-12, 18), random.uniform(-8, 2.6)
        ball("Stone", (x, 1.2, z), (random.uniform(0.1, 0.32), 0.06, random.uniform(0.08, 0.22)), stone, seg=12)
    cols = [(0.98, 0.45, 0.42), (0.25, 0.72, 0.72), (1, 0.72, 0.2), (0.62, 0.5, 0.9), (0.4, 0.75, 0.45)]
    win = mat("Window", (0.08, 0.2, 0.35), 0.15)
    for i in range(11):
        x, h = -9 + i * 2.45, random.uniform(3.2, 5.2)
        box("H", (x, 6, 3.2 + h / 2), (2.3, 2, h), mat(f"Hc{i}", cols[i % 5], 0.85), bev=0.03)
        for a in (-0.5, 0.5):
            for z in (4.3, 5.7):
                box("win", (x + a, 4.97, z), (0.5, 0.06, 0.6), win, bev=0)
    # big pipe: a wide channel, cut open towards us
    ZB = -2.6
    box("Big inside", (0, 1.16, ZB), (30, 0.1, 3.0), inner, bev=0)
    for z in (ZB + 1.58, ZB - 1.58):
        box("Big wall", (0, 0.72, z), (30, 1.1, 0.26), pipe, bev=0.08)
    for x in (-5.4, -1.8, 1.8):
        for z in (ZB + 1.58, ZB - 1.58):
            box("Big ring", (x, 0.70, z), (0.34, 1.25, 0.42), pipe, bev=0.06)
    box("Big water", (0, 0.86, ZB - 0.80), (30, 0.5, 1.35), w, bev=0.03)
    for i in range(6):  # happy drops gliding on it
        d = droplet(f"HAPPY{i}", 0.95, "ok")
        x0 = 9.5 - i * 2.35
        for f in range(1, 97, 8):
            key(d, f, (x0 - f * 0.085, 0.55, ZB - 0.02 + 0.09 * math.sin(f * 0.16 + i * 1.7)), (0, R(5 * math.sin(f * 0.16 + i)), 0))
    # shaft under the manhole, and the thin pipe out of its foot
    ZT = -0.55
    box("Shaft inside", (SX, 1.16, 1.15), (2.3, 0.1, 3.9), inner, bev=0)
    for q in (-1, 1):
        box("Shaft wall", (SX + q * 1.24, 0.72, 1.15 + (0.35 if q < 0 else 0)), (0.2, 1.1, 3.9 - (0.7 if q < 0 else 0)), pipe, bev=0.05)
    box("Shaft floor", (SX, 0.72, -0.9), (2.7, 1.1, 0.2), pipe, bev=0.05)
    lid = empty("LID_pivot", (SX, 0.75, 3.30))
    cyl("Lid", (0, 0, 0), 1.02, 0.14, iron, lid, bev=0.02)
    tor("Lid ring", (SX, 0.75, 3.22), 1.12, 0.07, iron)
    for f in range(1, END + 1, 3):
        k = max(0, (f - 128) / 72)
        a = (0, 1, -1, 1, 0, -1)[(f // 3) % 6]
        key(lid, f, (SX, 0.75, 3.30 + 0.16 * k * abs(a)), (R(5 * k * a), R(9 * k * a), 0))
    # thin pipe: sausage links that swell one after another
    for i in range(8):
        x = SX - 1.65 - i * 0.62
        p = empty(f"LINK{i}", (x, 0.72, ZT))
        cyl("Link", (0, 0, 0), 0.24, 0.60, rust, p, (0, R(90), 0), bev=0.05)
        tor("Clamp", (0.31, 0, 0), 0.25, 0.05, iron, p, (0, R(90), 0))
        for f in range(1, END + 1, 5):
            k = max(0, min(1, (f - 100 - i * 3) / 55))
            s = 1 + k * (1.15 + 0.45 * math.sin(f * 0.42 - i * 0.9)) * (1 - i * 0.06)
            key(p, f, sc=(1, s, s))
    tube("Thin down", [(SX - 6.2, 0.72, ZT), (SX - 6.9, 0.72, ZT), (SX - 7.2, 0.72, ZT - 0.4), (SX - 7.2, 0.72, ZB + 1.5)], 0.24, rust)
    # one drop at a time gets out: plip, plip
    for i in range(3):
        o = ball(f"Drip{i}", (SX - 7.2, 0.6, 0), 0.13, w, seg=12)
        for f in range(1, END, 30):
            f0 = f + i * 10
            key(o, f0, (SX - 7.2, 0.5, ZB + 1.3)); key(o, f0 + 9, (SX - 7.2, 0.5, ZB))
            key(o, f0 + 10, (SX - 7.2, 1.4, ZB))
            key(o, f0 + 29, (SX - 7.2, 1.4, ZB + 1.3))
    # water climbs behind them
    lv = box("Shaft water", (0, 0, 1.6), (2.2, 0.06, 3.2), mat("Water deep", (0.02, 0.22, 0.70), 0.6), empty("LEVEL", (SX, 1.06, -0.80)), bev=0).parent
    for f, z in ((1, 0.22), (74, 0.24), (110, 0.45), (150, 0.78), (185, 1.12), (END, 1.2)):
        key(lv, f, sc=(1, 1, z))
    tag("BADI PIPE", (-0.7, -0.3, ZB + 2.05), 0.50, (1, 1, 1), 8)
    tag("PATLI PIPE", (SX - 2.15, -0.3, ZT + 1.02), 0.36, (1, 0.85, 0.2), 98)
    # the crowd: 26 drops all pushing for one small gate, and the pile climbing
    pile = [(-0.62, 0), (0.05, 0.02), (0.70, 0.0), (-0.36, 0.50), (0.36, 0.52), (-0.72, 0.92), (0.0, 1.0), (0.72, 0.96), (-0.36, 1.45), (0.38, 1.47), (-0.70, 1.9), (0.02, 1.95), (0.72, 1.9), (-0.36, 2.4), (0.36, 2.42), (-0.7, 2.86), (0.02, 2.9), (0.7, 2.86), (-0.34, 3.3), (0.36, 3.32)]
    for i, (dx, dz) in enumerate(pile):
        d = droplet(f"CROWD{i}", 0.92, "push")
        tx, tz, y = SX + dx, -0.42 + dz, 0.42 + 0.22 * (i % 2)
        f_in = 74 + i * 5 if i > 5 else 1
        ph = i * 1.3
        for f in range(1, END + 1, 4):
            if f < f_in:
                key(d, f, (tx, y, 6.0), sc=0.001)
                continue
            u = min(1, (f - f_in) / 9) if i > 5 else 1
            wob = 0.05 + 0.05 * min(1, max(0, (f - 100) / 60))
            squeeze = 0.10 * math.sin(f * 0.55 + ph)
            key(d, f, (tx + wob * math.sin(f * 0.7 + ph) - 0.05, y, tz + (1 - u) * (3.4 - dz) + wob * math.cos(f * 0.6 + ph)), (0, R(14 * math.sin(f * 0.5 + ph)), 0), (1 + squeeze, 1, 1 - squeeze))
    view((1, (-0.6, -10.6, -1.9), (-0.8, 0.6, -2.2)), (72, (0.2, -10.2, -1.9), (0.0, 0.6, -2.15)), (100, (5.7, -10.6, 1.4), (5.75, 0.6, 1.0)), (END, (6.05, -10.0, 2.5), (6.1, 0.6, 1.55)), lens=46)


# ---------- S7 ----------
def newspaper(par=None):
    """Open newspaper, invented front page. Middle fold at the origin, faces -y (the reader is behind it)."""
    im = Image.new("RGB", (512, 700), (232, 228, 214))
    d = ImageDraw.Draw(im)
    M.words_on(im, "GALI TIMES", (20, 15, 492, 105), (20, 20, 25), 92)
    d.line((20, 112, 492, 112), fill=(20, 20, 25), width=5)
    M.words_on(im, "PAANI AAYEGA?", (20, 125, 492, 215), (170, 20, 25), 78)
    d.rectangle((25, 235, 250, 420), fill=(120, 150, 185))
    d.ellipse((100, 270, 180, 390), fill=(60, 110, 190))
    for i in range(15):
        y = 245 + i * 29
        d.line((270 if y < 425 else 25, y, 487 - (i * 37) % 60, y), fill=(120, 118, 112), width=8)
    front = M.picmat("News front", im, 0.9)
    im2 = Image.new("RGB", (512, 700), (232, 228, 214))
    d = ImageDraw.Draw(im2)
    M.words_on(im2, "FLUSH SPECIAL", (20, 18, 492, 100), (20, 20, 25), 70)
    for i in range(18):
        for x in (25, 270):
            y = 125 + i * 30
            d.line((x, y, x + 215 - (i * 53 + x) % 50, y), fill=(130, 128, 120), width=8)
    d.rectangle((270, 330, 487, 520), fill=(205, 175, 90))
    back = M.picmat("News back", im2, 0.9)
    r = empty("NEWS", (0, 0, 0), par)
    for q, m in ((-1, back), (1, front)):
        h = empty(f"NEWS_page{'LR'[q > 0]}", (0, 0, 0), r, (0, 0, R(q * 9)))
        o = M.panel("Page", 0.72, 1.0, m, h, (q * 0.36, 0, 0))
        s = o.modifiers.new("t", "SOLIDIFY")
        s.thickness = 0.012
    return r


def S7_gas():
    END = 185
    begin(END)
    add("bathroom")
    t = add("toilet", loc=(-0.35, 0.35, 0))
    drop_part(t, "TOILET_lid_pivot")
    seat = empty("UNCLE_seat", (-0.35, 0.35, 0.0))
    u = add("gupta_uncle", parent=seat)
    uncle_expression(u, "reading")
    body = u["UNCLE_body_pivot"]
    news = newspaper(body)
    # he reads, hears it, lowers the paper, asks up at the window, then relaxes and reads again
    UP, DOWN = (0, -0.92, 0.96), (0, -0.80, 0.24)
    steps = ((1, UP, -8), (18, UP, -8), (34, DOWN, 28), (138, DOWN, 28), (152, UP, -8), (END, UP, -8))
    for f, p, a in steps:
        key(news, f, p, (R(a), 0, 0))
    for f in sorted({*range(18, 35, 2), *range(138, 153, 2), 1, END}):
        bpy.context.scene.frame_set(f)
        q = news.matrix_local
        uncle_hands(u, q @ Vector((-0.66, 0.06, -0.18)), q @ Vector((0.66, 0.06, -0.18)), f)
    bpy.context.scene.frame_set(1)
    h = u["UNCLE_head_pivot"]
    for f, x, z in ((1, 8, 0), (14, 8, 0), (34, 4, 0), (44, 10, 0), (54, -14, -20), (134, -16, -22), (142, 0, 0), (152, 8, 0), (END, 8, 0)):
        key(h, f, rot=(R(x), 0, R(-z * 0.5)))
    uncle_face(u, 26, "worried", (0, -0.35))
    uncle_face(u, 52, "worried", (0.35, 0.3))
    uncle_face(u, 126, "relieved", (0.2, 0.15))
    uncle_face(u, 146, "reading")
    # the toilet gurgles. It stops dead after "Gas hogi", for one second
    for o, k in ((t.root, 1), (seat, 1.25)):
        l = tuple(o.location)
        for f in range(1, END + 1, 2):
            a = 0 if f > 128 else (0.25 + 0.75 * min(1, f / 60)) * k * (1 if (f // 14) % 3 else 0.3)
            s = (0, 1, -1, 1, 0, -1, 1)[(f // 2) % 7]
            key(o, f, (l[0] + 0.022 * a * s, l[1], l[2] + 0.018 * a * abs(s)), (0, R(1.7 * a * s), R(30)))
    w = WATER()
    for i in range(9):  # bubbles and splashes round the seat
        a, r_ = i * 2.1, 0.5
        o = ball(f"Bub{i}", (0, 0, 0), 0.065, w, seg=12)
        for f0 in range(4 + i * 5, 118, 46):
            for uu in (0, 4, 8, 12):
                tt = uu / 12
                key(o, f0 + uu, (-0.35 + math.cos(a) * (r_ + 0.4 * tt), 0.25 - abs(math.sin(a)) * (r_ + 0.3 * tt), 0.72 + 1.5 * tt - 1.9 * tt * tt), sc=0.065 * (1 if 0 < uu < 12 else 0.01))
    rig, g = make_guttu((0.98, 1.22, 3.36), 0.45, tiffin=False)
    for f, x, z in ((1, 0, 0), (92, 0, 0), (100, 0, -14), (120, 0, -14), (130, 0, 0), (END, 0, 0)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    view((1, (0.10, -8.6, 2.6), (0.12, 0.6, 2.05)), (54, (0.10, -8.3, 2.7), (0.12, 0.6, 2.30)), (134, (0.10, -7.9, 2.75), (0.15, 0.6, 2.42)), (END, (-0.05, -6.7, 2.4), (-0.05, 0.6, 2.15)), lens=42)


# ---------- S8 ----------
def column(name, par, r0, h, seg=9, seed=1):
    """A fountain: a tapered jet with white streaks, and a crown that spills over in arcs. Base at z = 0, top at z = h."""
    rnd = random.Random(seed)
    w, fo, li = WATER(), FOAM(), mat("Water light", (0.20, 0.62, 1), 0.5)
    c = empty(name, (0, 0, 0), par)
    M.turned("Jet", [(0, r0 * 1.0, r0 * 1.0, 0), (h * 0.12, r0 * 0.72, r0 * 0.72, 0), (h * 0.5, r0 * 0.55, r0 * 0.55, 0), (h * 0.85, r0 * 0.62, r0 * 0.62, 0), (h, r0 * 0.95, r0 * 0.95, 0)], w, c, 28)
    for i in range(9):  # streaks run up the jet
        a, z0, L = rnd.uniform(math.pi, math.tau), rnd.uniform(0.05, 0.6) * h, rnd.uniform(0.15, 0.35) * h
        k = r0 * 0.66
        taper("Streak", [(math.cos(a) * k, math.sin(a) * k, z0), (math.cos(a) * k * 0.98, math.sin(a) * k * 0.98, z0 + L / 2), (math.cos(a) * k, math.sin(a) * k, z0 + L)], [0.01, 0.055 * r0 / 0.5, 0.01], fo if i % 2 else li, c)
    crown = empty(name + "_crown", (0, 0, h), par)
    n = 11
    for i in range(n):  # water spilling over the top
        a = i * math.tau / n + 0.2
        out, down = r0 * rnd.uniform(2.0, 2.9), r0 * rnd.uniform(1.0, 2.4)
        pts = [(0, 0, -0.1 * r0), (0.40 * out, 0.0, 0.55 * r0), (0.75 * out, 0, 0.35 * r0), (out, 0, -down * 0.4), (out * 1.08, 0, -down)]
        taper("Spill", [(x * math.cos(a), x * math.sin(a), z) for x, _, z in pts], [r0 * 0.42, r0 * 0.34, r0 * 0.27, r0 * 0.17, r0 * 0.02], w if i % 3 else li, crown)
        ball("Spill drop", (out * 1.1 * math.cos(a), out * 1.1 * math.sin(a), -down - r0 * rnd.uniform(0.2, 0.7)), r0 * 0.13, w, crown, seg=12)
    for i in range(10):
        a = i * math.tau / 10
        ball("Crown foam", (math.cos(a) * r0 * 0.75, math.sin(a) * r0 * 0.75, r0 * 0.38), r0 * rnd.uniform(0.26, 0.38), fo, crown, seg=14)
    return c, crown


def puddle(x, y, r0, f0):
    """White water spreading round the foot of a fountain."""
    p = empty("PUDDLE", (x, y, 0))
    cyl("Puddle", (0, 0, 0.02), r0 * 2.6, 0.03, WATER(), p, bev=0)
    for i in range(12):
        a = i * math.tau / 12
        ball("Puddle foam", (math.cos(a) * r0 * 2.4, math.sin(a) * r0 * 2.4, 0.04), (r0 * 0.5, r0 * 0.5, r0 * 0.22), FOAM(), p, seg=12)
    for f, k in ((1, 0.001), (f0, 0.001), (f0 + 14, 1), (f0 + 60, 1.25)):
        key(p, f, sc=(k, k, 1))


def spray(n, src, f0, power, seed=1, size=0.10, end=95):
    rnd, w = random.Random(seed), WATER()
    for i in range(n):
        a, v = rnd.uniform(0, math.tau), rnd.uniform(0.4, 1) * power
        o = ball(f"Spray{seed}_{i}", (0, 0, 0), 1, w, seg=10)
        t0, s = f0 + rnd.randrange(0, 9), size * rnd.uniform(0.6, 1.5)
        shown(o, t0)
        for f in range(t0, min(end, t0 + 45), 4):
            t = (f - t0) / 30
            key(o, f, (src[0] + math.cos(a) * v * 0.45 * t, src[1] + math.sin(a) * v * 0.30 * t, max(0.03, src[2] + v * 1.5 * t - 5.5 * t * t)), sc=s)


def S8_boom():
    END = 95
    begin(END)
    s = add("gali")
    # the roof goes first
    top = s["GALI_roof_pivot"]
    for f, p, r in ((1, (0, 1.5, 2.95), (0, 0, 0)), (4, (0, 1.5, 2.95), (0, 0, 0)), (12, (1.3, 1.4, 6.4), (30, 80, 20)), (24, (3.2, 1.0, 9.6), (90, 220, 60)), (42, (6.5, 0, 9.0), (160, 420, 90)), (END, (12, -2, 0), (300, 700, 90))):
        key(top, f, p, [R(a) for a in r])
    base = empty("BIG", (0, 1.5, 0))
    c, crown = column("BIGCOL", base, 0.72, 5.6, 15, 4)
    path = [(1, 0.1), (4, 0.1), (9, 3.4), (16, 5.3), (24, 5.9), (34, 5.5), (46, 5.9), (60, 5.5), (76, 5.8), (END, 5.6)]
    for f, z in path:
        key(c, f, sc=(1, 1, z / 5.6)); key(crown, f, (0, 0, z))
    ride = empty("RIDE", (0, 1.5, 1.0))
    t = add("toilet", loc=(0, 0, 0), parent=ride)
    drop_part(t, "TOILET_lid_pivot")
    u = add("gupta_uncle", parent=ride)
    uncle_expression(u, "scream")
    news = newspaper(u["UNCLE_body_pivot"])
    news.location, news.rotation_euler = (0.98, -0.30, 1.42), (R(-10), R(24), R(-8))
    news.scale = (0.9,) * 3
    for f in range(1, END + 1, 4):
        k = math.sin(f * 0.8)
        uncle_hands(u, (-0.86, -0.25, 1.34 + 0.20 * k), (0.84, -0.30, 1.34 - 0.14 * k), f)
        key(news, f, (0.86, -0.38, 1.44 - 0.14 * k), (R(-10), R(24 + 9 * k), R(-8)))
        key(u["UNCLE_head_pivot"], f, rot=(R(-8 + 3 * k), R(6 * k), 0))
    for f, z in path:
        key(ride, f, (0.04 * math.sin(f), 1.5, z - 0.05), (0, R(5 * math.sin(f * 0.3)), R(24 + 4 * math.sin(f * 0.2))))
    spray(34, (0, 1.2, 3.0), 4, 6.5, 2, 0.13, END)
    # one manhole after another
    for i in range(5):
        l = s[f"GALI_lid{i}_pivot"]
        x, y, z = l.location
        f0 = 16 + i * 7
        q = 1 if x > 0 else -1
        for f, p, r in ((1, (x, y, z), 0), (f0, (x, y, z), 0), (f0 + 7, (x + 0.2 * q, y, 3.4), 200), (f0 + 14, (x + 0.6 * q, y, 4.3), 420), (f0 + 26, (x + 1.5 * q, y - 0.4, 2.2), 760), (f0 + 34, (x + 2.2 * q, y - 0.8, 0.05), 900)):
            key(l, f, p, (R(r), R(r * 0.3), 0))
        b = empty(f"SMALL{i}", (x, y, 0))
        puddle(x, y, 0.30, f0)
        c2, cr2 = column(f"SCOL{i}", b, 0.26, 2.6, 7, 20 + i)
        for f, h in ((1, 0.001), (f0, 0.001), (f0 + 6, 2.9), (f0 + 12, 2.2), (f0 + 22, 2.6), (f0 + 34, 2.3), (f0 + 48, 2.6)):
            key(c2, f, sc=(1, 1, max(0.001, h / 2.6))); key(cr2, f, (0, 0, h - 0.02), sc=1 if h > 0.1 else 0.001)
    # Guttu watches from the next roof. Not a drop on him
    rig, g = make_guttu((2.05, 1.0, 4.52), 0.62, tiffin=False)
    for f, x, z in ((1, 0, 0), (14, 0, 0), (26, -10, -26), (60, -10, -26), (74, 0, 0), (END, 0, 0)):
        key(g["Head_pivot"], f, rot=(R(x), 0, R(z)))
    view((1, (0, -14.0, 1.9), (0.1, 0.8, 2.6)), (4, (0, -14.0, 1.9), (0.1, 0.8, 2.6)), (17, (0.1, -15.0, 2.4), (0.15, 0.8, 4.4)), (END, (0.2, -13.6, 2.4), (0.15, 0.8, 4.6)), lens=40)


# ---------- S9 ----------
def S9_surf():
    END = 150
    begin(END)
    sky = add("skyline", loc=(0, 0, -4.8))
    for f, x in ((1, 2.6), (END, -2.6)):
        key(sky.root, f, (x, 0, -4.8))
    steady(sky.root)
    w, fo = WATER(), FOAM()
    # a big curling wave, always rolling to the left
    ctl = [(-12, -1.0), (-7, -0.9), (-4.5, -0.65), (-2.8, -0.35), (-1.4, 0.0), (-0.2, 0.5), (0.75, 1.3), (1.35, 2.35), (1.55, 3.4), (1.30, 4.2), (0.75, 4.55), (0.35, 4.35), (0.45, 4.85), (1.2, 5.2), (2.3, 5.0), (3.4, 4.2), (4.8, 2.6), (7, 0.8), (12, 0)]
    prof = []
    for i in range(1, len(ctl) - 2):  # smooth curve through the points
        p0, p1, p2, p3 = [Vector(q) for q in ctl[i - 1 : i + 3]]
        for j in range(6):
            t = j / 6
            prof.append(tuple(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t**3)))
    n, ys = len(prof), (-1.5, 0.0, 1.5, 3.0)
    me = bpy.data.meshes.new("Wave")
    v = [(x + 0.18 * j, y, z - 0.10 * j) for j, y in enumerate(ys) for x, z in prof]
    f_ = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)]
    k0 = len(v)
    v += [(x, ys[0], z) for x, z in prof] + [(prof[-1][0], ys[0], -7), (prof[0][0], ys[0], -7)]
    f_.append(tuple(reversed(range(k0, len(v)))))
    me.from_pydata(v, [], f_)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[max(bm.faces, key=lambda q: len(q.verts))])
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Wave", me)
    bpy.context.collection.objects.link(o)
    roll = empty("WAVE", (0, 0, 0))
    fin(o, "Wave", w, roll)
    for p in me.polygons:
        if all(q >= k0 for q in p.vertices):
            p.use_smooth = False
    w2 = mat("Water light", (0.16, 0.62, 1), 0.15, coat=0.6)
    for k in range(5):  # lighter streaks that follow the curl
        pts = [(x + 0.10 * (k + 1) * 0, ys[0] - 0.015, z - 0.42 * (k + 1)) for x, z in prof if x < 1.0 and z < 1.5 and x > -8]
        tube("Streak", pts[::3], 0.05, w2, roll)
    random.seed(5)
    foam = empty("FOAMS", (0, 0, 0), roll)
    for i in range(46):
        t = i / 45
        x = 0.35 + 2.6 * t
        z = 4.45 + 0.85 * math.sin(math.pi * min(1, t * 1.05)) - 0.1 * t
        ball("Foam", (x + random.uniform(-0.15, 0.15), random.uniform(-1.6, 1.4), z + random.uniform(-0.12, 0.16)), random.uniform(0.20, 0.42), fo, foam, seg=16)
    for i in range(16):  # the lip
        ball("Foam lip", (0.45 + random.uniform(-0.1, 0.2), -1.55 + i * 0.3, 4.42 + random.uniform(-0.12, 0.12)), random.uniform(0.24, 0.38), fo, foam, seg=16)
    for f, z, a in ((1, 0, 0), (38, 0.22, 1.2), (76, -0.05, -0.8), (112, 0.20, 1.0), (END, 0, 0)):
        key(roll, f, (0, 0, z - 1.4), (0, R(a), 0))
    # ripples race along the face of the wave
    for i in range(12):
        r = ball(f"Ripple{i}", (0, 0, 0), 1, fo, seg=14)
        y = -1.72 - 0.05 * (i % 2)
        for f in range(1, END + 6, 6):
            u = ((f / 58) + i / 12) % 1
            key(r, f, (5.4 - 9.2 * u, y, -2.35 + 0.55 * math.sin(i * 2.3) + 0.10 * math.sin(f * 0.2 + i)), sc=(0.40 * math.sin(math.pi * u) + 0.001, 0.05, 0.055))
    # Guttu surfs on the whole toilet, sitting, in no hurry
    seat = empty("SURF", (0, 0, 0))
    t = add("toilet", loc=(0, 0, 0), rot=(0, 0, -34), scale=1.08, parent=seat)
    rig, g = make_guttu((0, 0, 0), 0.76, "sit", tiffin=False)
    rig.parent = seat
    rig.location, rig.rotation_euler = (0.0, -0.05, 0.86), (0, 0, R(-20))
    for i in range(11):  # spray thrown up on the side he turns away from
        ball("Surf foam", (0.10 + 0.10 * i, -0.45 + 0.25 * math.sin(i * 2.1), 0.05 + 0.055 * i), 0.24 - 0.012 * i, fo, seat, seg=14)
        ball("Surf foam low", (-0.45 + 0.09 * i, -0.42, 0.02), 0.17, fo, seat, seg=12)
    for f, z, a in ((1, -0.92, 9), (24, -0.70, 2), (50, -0.92, 8), (76, -0.72, 1), (102, -0.90, 6), (126, -0.76, 3), (END, -0.82, 5)):
        key(seat, f, (-0.40, -0.75, z), (0, R(a), 0))
    head = g["Head_pivot"]
    for f, x, z in ((1, 0, -14), (24, 0, -14), (36, 0, 18), (108, 0, 18), (118, 0, 34), (END, 0, 34)):
        key(head, f, rot=(R(x), 0, R(z)))
    # one wing drops back onto the flush, for the loop
    wing = g["Wing_L_pivot"]
    r = tuple(wing.rotation_euler)
    for f, k in ((1, 0), (108, 0), (124, 0.86), (134, 0.80), (140, 1.0), (END, 1.0)):
        key(wing, f, rot=(r[0] + (R(-88) - r[0]) * k, r[1] + (R(16) - r[1]) * k, r[2]))
    b = t["TOILET_button_pivot"]
    l = tuple(b.location)
    key(b, 1, l); key(b, 138, l); key(b, 141, (l[0], l[1], l[2] - 0.03))
    # uncle goes past behind, still on his toilet
    ride = empty("RIDE", (0, 0, 0))
    ride.scale = (0.78,) * 3
    t = add("toilet", parent=ride)
    drop_part(t, "TOILET_lid_pivot")
    u = add("gupta_uncle", parent=ride)
    uncle_expression(u, "scream")
    news = newspaper(u["UNCLE_body_pivot"])
    news.location, news.rotation_euler = (0.86, -0.38, 1.44), (R(-10), R(24), R(-8))
    uncle_hands(u, (-0.86, -0.25, 1.40), (0.84, -0.30, 1.34))
    for f in range(1, END + 1, 5):
        k = (f - 1) / 100
        key(ride, f, (-3.2 + 6.0 * k, 3.6, 4.9 + 1.0 * math.sin(math.pi * min(1, k)) - 1.0 * k), (R(8), R(300 * k), R(38)))
    steady(ride)
    view((1, (-0.3, -11.6, 2.4), (-0.15, 0, 1.85)), (90, (-0.2, -10.4, 2.2), (-0.10, 0, 1.6)), (142, (-0.1, -8.6, 2.1), (-0.15, 0, 1.3)), (END, (-0.1, -8.5, 2.1), (-0.15, 0, 1.3)), lens=42)


SHOTS = [f for n, f in list(globals().items()) if n[0] == "S" and n[1:2].isdigit()]
if __name__ == "__main__":
    for f in SHOTS:
        if len(sys.argv) < 2 or f.__name__.split("_")[0] in sys.argv[1:]:
            f()
            save(HERE, f.__name__)
