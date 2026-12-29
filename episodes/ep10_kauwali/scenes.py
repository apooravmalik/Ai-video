"""Shots for "KAUWA-LI". Built from script.md and build_sheet.md.

Frame numbers are SOURCE frames (30 per second), the same ones episode.json uses.
Shots with a voice line are built a little longer than their timing, so they can be stretched without rebuilding.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

WHITE, RED, INK = (0.97, 0.98, 1), (0.80, 0.015, 0.02), (0.015, 0.02, 0.05)
GOLD, YELLOW, CREAM = (1, 0.65, 0.02), (1, 0.74, 0.03), (0.97, 0.93, 0.83)


# ---------- small helpers ----------
def M(name, c, rough=0.6, emit=0, coat=0):
    return bpy.data.materials.get(name) or mat(name, c, rough, emit=emit, coat=coat)


def word(name, text, loc, size, colour, par=None, ex=0.02, bev=0.004, rot=(R(90), 0, 0), emit=0.15):
    return txt(name, text, loc, size, M("W %s %s %s %s" % (*colour, emit), colour, 0.45, emit), par, rot, ex, bev)


def plate(name, loc, w, h, colour, par=None, t=0.08, bev=0.04, emit=0):
    return box(name, loc, (w, t, h), M("P %s %s %s %s" % (*colour, emit), colour, 0.55, emit), par, bev=bev)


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


def local(pivot, world):
    bpy.context.view_layer.update()
    return pivot.matrix_world.inverted() @ Vector(world)


def flat_mesh(name, pts, m, par=None, y=0.0):
    """A flat shape facing the camera, from (x, z) points."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z) for x, z in pts], [], [tuple(range(len(pts)))])
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return fin(o, name, m, par, smooth=False)


def sign(name, loc, w, h, rim, face, par=None):
    g = group(name, loc, par)
    plate(name + " rim", (0, 0.05, 0), w + 0.14, h + 0.14, rim, g)
    plate(name + " face", (0, 0, 0), w, h, face, g, t=0.07)
    return g


def freeze(name, objs, ratio):
    """Join posed parts into one light mesh for the crowd (from ep05)."""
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


# ---------- the crows ----------
def wings(c, left, right=None, frame=None, tips=(None, None)):
    """Wing turns in degrees. right=None mirrors the left one."""
    right = right or (left[0], -left[1], -left[2])
    for side, a, t in (("L", left, tips[0]), ("R", right, tips[1])):
        p = c[f"CROW_wing_{side}_pivot"]
        p.rotation_euler = [R(v) for v in a]
        if frame is not None:
            p.keyframe_insert("rotation_euler", frame=frame)
        if t is not None:
            q = c[f"CROW_wingtip_{side}_pivot"]
            q.rotation_euler = [R(v) for v in t]
            if frame is not None:
                q.keyframe_insert("rotation_euler", frame=frame)


REST = (16, 12, 28)  # the left wing as the library has it
TIP0 = (0, 0, 0)


def crow(loc, rz=0, s=1.0, face="angry", black=False, leader=False, look=(0, 0), tilt=0):
    c = add("crow", loc=loc, rot=(tilt, 0, rz), scale=s)
    if not leader:
        drop_part(c, "CROW_bent_feather")
    crow_expression(c, face, look)
    if black:
        crow_neck(c, True)
    ink(c, black)
    return c


def ink(c, black):
    """Deepen this crow's feathers so it reads black under the bright fill lights."""
    names = ["Crow feathers", "Crow wing", "Crow highlight"] + (["Crow neck"] if black else [])
    done = set()
    for o in c.parts:
        for slot in o.material_slots:
            m = slot.material
            if m and base(m.name) in names and m.name not in done:
                done.add(m.name)
                I = m.node_tree.nodes["Principled BSDF"].inputs
                v = I["Base Color"].default_value
                col = (v[0] * 0.45, v[1] * 0.45, v[2] * 0.45, 1)
                I["Base Color"].default_value, m.diffuse_color = col, col
                I["Roughness"].default_value, I["Coat Weight"].default_value, I["Sheen Weight"].default_value = 0.7, 0, 0
                I["Specular IOR Level"].default_value = 0.18


def crow_face(c, frame, name, look=(0, 0)):
    """Switch a crow's face in one frame. Set the first face with crow_expression() before."""
    parts = [c[n] for n in ("CROW_lid0_pivot", "CROW_lid1_pivot", "CROW_brow0_pivot", "CROW_brow1_pivot", "CROW_gaze0", "CROW_gaze1", "Crow pupil0", "Crow pupil1", "CROW_mouth_pivot")]

    def snap(at):
        for p in parts:
            key(p, at, tuple(p.location), tuple(p.rotation_euler), tuple(p.scale))

    if not parts[0].animation_data:
        snap(1)
    snap(frame - 1)
    crow_expression(c, name, look)
    snap(frame + 1)


def copies(specs, black=False, ratio=0.22):
    """Light one-piece crows. specs: {name: (face, left wing, tip)}. Returns {name: mesh}."""
    out = {}
    for n, (face, w, tip) in specs.items():
        c = crow((0, 0, 0), face=face, black=black)
        wings(c, w, tips=(tip, (tip[0], -tip[1], -tip[2]) if tip else None))
        bpy.context.view_layer.update()
        out[n] = freeze("Copy " + n, c.parts, ratio)
        drop(c.root)
    return out


def put(me, loc, rz=0, s=1.0, par=None):
    g = group("COPY", loc, par, (0, 0, R(rz)))
    g.scale = (s,) * 3
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    o.parent = g
    return g


def bob(o, f0, f1, ph, up=0.06, step=5, tilt=4):
    l, r = tuple(o.location), tuple(o.rotation_euler)
    for f in range(f0, f1 + 1, step):
        a = math.sin(f * 0.55 + ph)
        key(o, f, (l[0], l[1], l[2] + max(0, a) * up), (r[0], r[1] + R(tilt) * math.cos(f * 0.4 + ph), r[2]))


def shades(c):
    """Dark glasses for a crow."""
    g = group("SHADES", (0, 0, 0), c["CROW_head_pivot"])
    black = M("Shade", (0.004, 0.005, 0.012), 0.08, coat=1)
    rim = M("Shade rim", (0.85, 0.6, 0.12), 0.25)
    for q in (-1, 1):
        ball("Lens", (q * 0.168, -0.405, 0.34), (0.152, 0.028, 0.115), black, g, seg=20)
        tor("Lens rim", (q * 0.168, -0.405, 0.34), 0.135, 0.014, rim, g, (R(90), 0, 0), (1.12, 0.85, 1))
        ball("Shine", (q * 0.168 - 0.055, -0.437, 0.375), (0.035, 0.008, 0.014), M("Shine", WHITE, 0.2, 0.8), g, seg=8)
        tube("Arm", [(q * 0.30, -0.40, 0.36), (q * 0.37, -0.24, 0.37), (q * 0.355, 0.0, 0.36)], 0.014, rim, g)
    tube("Bridge", [(-0.04, -0.43, 0.37), (0, -0.445, 0.40), (0.04, -0.43, 0.37)], 0.012, rim, g)
    return g


def samosa(loc, s, bitten=True, par=None, rz=0):
    m = add("samosa", loc=loc, rot=(0, 0, rz), scale=s, parent=par)
    m["SAMOSA_whole_pivot"].scale = (0.001,) * 3 if bitten else (1,) * 3
    m["SAMOSA_bite_pivot"].scale = (1,) * 3 if bitten else (0.001,) * 3
    return m


def sweat(loc, frames, par=None, s=1.0):
    """A drop of sweat that slides down again and again."""
    d = group("SWEAT", loc, par)
    water = M("Sweat", (0.3, 0.72, 1), 0.08, 0.5, coat=1)
    ball("Drop", (0, 0, 0), (0.042 * s, 0.03 * s, 0.047 * s), water, d, seg=16)
    cyl("Drop tip", (0, 0, 0.05 * s), 0.034 * s, 0.065 * s, water, d, bev=0, r2=0.002)
    for f, dz in frames:
        key(d, f, (loc[0], loc[1], loc[2] - dz))
    return d


# ====================================================================================================
# S1: the tug of war, then the memory
# ====================================================================================================
def picture(name, path, w, h, loc, par=None, curl=0.0, emit=0.0, rough=0.85):
    """A PNG on a sheet facing -y. curl bends the lower corners forward."""
    nx, nz = 24, 32
    v, f, uvs = [], [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, t = i / nx, j / nz
            edge = (2 * u - 1) ** 2
            bend = curl * (edge * (1 - t) ** 3 + 0.35 * edge * t ** 4)
            v.append(((u - 0.5) * w, -bend, (t - 0.5) * h))
            uvs.append((u, t))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    layer = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            layer.data[li].uv = uvs[me.loops[li].vertex_index]
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    img = m.node_tree.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(path))
    img.image.pack()
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    m.node_tree.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    if emit:
        m.node_tree.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    me.materials.append(m)
    o.parent, o.location = par, loc
    return o


def brick_wall(name, x0, x1, y, h, depth=0.34, z0=0.0, cap=True, par=None, seed=2):
    """Rounded bricks in staggered rows, with mortar between and a stone coping."""
    g = group(name, (0, 0, 0), par)
    cols = ((0.55, 0.14, 0.06), (0.66, 0.20, 0.08), (0.48, 0.11, 0.05), (0.62, 0.17, 0.07))
    mortar, stone = M("Mortar", (0.66, 0.58, 0.47), 0.95), M("Coping", (0.82, 0.76, 0.66), 0.8)
    box("Mortar bed", ((x0 + x1) / 2, y + 0.02, z0 + h / 2), (x1 - x0 - 0.04, depth - 0.1, h), mortar, g, bev=0.01)
    random.seed(seed)
    rows = max(1, round(h / 0.21))
    rh, bw = h / rows, 0.52
    for r in range(rows):
        x = x0 - (bw / 2 if r % 2 else 0)
        while x < x1 - 0.02:
            a, b = max(x, x0), min(x + bw, x1)
            if b - a > 0.08:
                box("Brick", ((a + b) / 2, y - random.uniform(0, 0.012), z0 + rh * (r + 0.5)), (b - a - 0.028, depth, rh - 0.028), M("Brick%d" % random.randrange(4), cols[random.randrange(4)], 0.85), g, bev=0.022)
            x += bw
    if cap:
        box("Coping", ((x0 + x1) / 2, y, z0 + h + 0.05), (x1 - x0 + 0.1, depth + 0.1, 0.1), stone, g, bev=0.035)
    return g


def crumb(name, p0, f0, vx, vz, r, par, floor=0.05, m=None):
    """A bit of samosa that falls."""
    m = m or M("Crumb", (0.92, 0.50, 0.08), 0.6, 0.12)
    o = ball(name, p0, (r, r * 0.75, r * 0.8), m, par, (vx, vz, 0), seg=8)
    vis(o, f0)
    for k in range(0, 34, 3):
        z = p0[2] + vz * k - 0.0042 * k * k
        key(o, f0 + k, (p0[0] + vx * k, p0[1] - 0.004 * k, max(floor, z)))
        if z < floor:
            break
    return o


def glare(d, look):
    """The driver's fighting face: brows down, eyes narrowed, teeth set."""
    driver_expression(d, "happy", arms=False, look=look)
    for k, s in enumerate((-1, 1)):
        d[f"Driver_lid{k}_pivot"].rotation_euler.x = -0.62
        b = d[f"Driver_brow{k}_pivot"]
        b.location.z, b.rotation_euler.y = 0.372, -s * 0.40
    d["Driver_mouth_pivot"].scale = (1.05, 1, 0.42)


def S1_hook():
    END, CUT = 140, 55
    begin(END)
    street()
    a = group("SHOTA")
    # the driver, left, both hands on it
    at = Vector((-0.86, -1.02, 0.0))
    d = add("driver_v2", loc=tuple(at), rot=(0, 0, 62), scale=1.3, parent=a)
    glare(d, (0.12, -0.12))
    bpy.context.view_layer.update()
    chest = d["DRIVER_root"]
    sam_at = Vector((-0.02, -1.20, 1.46))
    driver_hands(d, tuple(local(chest, (-0.33, -1.36, 1.55))), tuple(local(chest, (-0.28, -1.06, 1.66))))
    sm = samosa(tuple(sam_at), 0.78, bitten=False, par=a)
    brick_wall("LOWWALL", 0.52, 2.6, -0.72, 0.42, par=a)
    crow_at = Vector((1.04, -0.74, 0.52))
    lead = crow(tuple(crow_at), rz=-63, s=1.2, face="angry", leader=True, look=(-0.05, 0.02))
    lead.root.parent = a
    wings(lead, (6, 34, 20), tips=((0, 10, 0), (0, -10, 0)))
    head = lead["CROW_head_pivot"]
    head.rotation_euler = (R(6), 0, 0)
    bpy.context.view_layer.update()
    # the tug: everything they both hold slides left and right together
    for f in range(1, CUT + 8, 7):
        k = (f - 1) // 7
        dx = 0.0 if k == 0 else (0.085 if k % 2 else -0.085)
        key(d.root, f, (at.x + dx, at.y, at.z), (0, R(-dx * 45), R(62)))
        key(sm.root, f, (sam_at.x + dx, sam_at.y, sam_at.z), (0, R(dx * 80), 0))
        key(lead.root, f, (crow_at.x + dx, crow_at.y, crow_at.z), (0, R(dx * 45), R(-63)))
    # the crunch: a corner of it breaks off, and crumbs keep falling
    chunk = group("CHUNK", (0, 0, 0), a)
    c = samosa((0, 0, 0), 0.20, bitten=False, par=chunk)
    for f, p, r in ((10, (0.02, -1.30, 1.84), (0, 0, 0)), (16, (0.10, -1.5, 2.12), (30, 60, 20)), (24, (0.18, -1.65, 1.55), (100, 150, 40)), (34, (0.24, -1.75, 0.08), (180, 250, 90))):
        key(chunk, f, p, [R(v) for v in r])
    vis(chunk, 10)
    random.seed(19)
    for i in range(34):
        f0 = 10 if i < 14 else 14 + (i - 14) * 2
        p0 = (random.uniform(-0.2, 0.2), -1.38 + random.uniform(-0.1, 0.05), random.uniform(1.48, 1.75))
        crumb(f"CRUMB{i}", p0, min(f0, CUT - 2), random.uniform(-0.028, 0.028), random.uniform(0.01, 0.065) if i < 14 else random.uniform(-0.01, 0.01), random.uniform(0.018, 0.038), a)
    vis(a, 1, CUT)

    # ---- the leader remembers
    b = group("SHOTB")
    brick_wall("WALLB", -2.6, 2.6, -0.9, 0.55, depth=0.5, par=b, seed=5)
    bird = crow((0.0, -0.98, 0.65), rz=-38, s=1.7, face="angry", leader=True, look=(0.0, 0.0))
    bird.root.parent = b
    wings(bird, REST)
    h = bird["CROW_head_pivot"]
    for f, x, z in ((CUT, 4, -46), (62, 4, -46), (98, 2, 36), (108, 9, 38), (END, 9, 38)):
        rx(h, f, x, 0, z)
    for f, z in ((CUT, -38), (64, -38), (100, -16), (END, -16)):
        key(bird.root, f, rot=(0, 0, R(z)))
    # the eyes narrow as he places the face
    bpy.context.view_layer.update()
    for k, q in enumerate((-1, 1)):
        lid = bird[f"CROW_lid{k}_pivot"]
        x0, y0, z0 = lid.rotation_euler
        for f, extra in ((CUT, 0), (84, 0), (98, 0.20), (END, 0.20)):
            key(lid, f, rot=(x0 + extra, y0, z0))
    # the thought bubble
    bub = group("BUBBLE", (0.0, -0.9, 4.12), b)
    white = M("Bubble white", (0.98, 0.98, 1.0), 0.6, 0.32)
    W, H = 2.02, 1.22
    box("Bubble core", (0, 0.10, 0), (W, 0.16, H), white, bub, bev=0.07)
    for i in range(9):
        x = -W / 2 + W * i / 8
        for z in (-H / 2, H / 2):
            ball("Puff", (x, 0.17, z), (0.22, 0.12, 0.20 + 0.03 * (i % 2)), white, bub, seg=20)
    for i in range(1, 5):
        z = -H / 2 + H * i / 5
        for x in (-W / 2, W / 2):
            ball("Puff side", (x, 0.17, z), (0.19, 0.12, 0.21), white, bub, seg=20)
    for k, (x, z, r) in enumerate(((0.80, -0.84, 0.13), (0.84, -1.10, 0.085), (0.80, -1.30, 0.055))):
        dot = group(f"DOT{k}", (x, 0.05, z), bub)
        ball("Dot", (0, 0, 0), r, white, dot, seg=16)
        pop(dot, CUT + 2 + (2 - k) * 2)
    # his face, pinned in it
    wood = M("Photo edge", (0.24, 0.10, 0.03), 0.4, coat=0.4)
    box("Photo frame", (-0.34, -0.02, 0), (1.13, 0.05, 0.89), wood, bub, bev=0.025)
    picture("Face photo", HERE / "ui" / "driver_photo.png", 1.04, 0.80, (-0.34, -0.052, 0), bub, emit=0.22)
    # the calendar
    cal = group("THOUGHTCAL", (0.62, -0.04, 0), bub)
    plate("Cal card", (0, 0, -0.03), 0.64, 0.80, (0.99, 0.97, 0.90), cal, t=0.07, bev=0.03, emit=0.2)
    plate("Cal head", (0, -0.03, 0.30), 0.68, 0.22, (0.78, 0.03, 0.03), cal, t=0.06, bev=0.025, emit=0.15)
    for x in (-0.18, 0.18):
        tor("Cal ring", (x, -0.02, 0.42), 0.055, 0.014, M("Strap", INK, 0.3), cal, (0, R(90), 0))
    years = ("2023", "2024", "2025", "2026")
    ats = (CUT, 81, 88, 95)
    for i, (y, f) in enumerate(zip(years, ats)):
        o = word("Y" + y, y, (0, -0.055, -0.13), 0.255, INK if i < 3 else RED, cal, ex=0.008, bev=0.002, emit=0)
        vis(o, f if i else 1, ats[i + 1] if i < 3 else None)
    for i, f in enumerate(ats[1:]):
        hinge = group(f"FLIP{i}", (0, -0.085, 0.18), cal)
        plate("Flip page", (0, 0, -0.29), 0.58, 0.56, (0.94, 0.92, 0.85), hinge, t=0.012, bev=0.004, emit=0.1)
        word("Flip year", years[i], (0, -0.012, -0.31), 0.255, INK, hinge, ex=0.004, bev=0.001, emit=0)
        vis(hinge, f, f + 6)
        for df, ang in ((0, 0), (3, -62), (6, -118)):
            key(hinge, f + df, rot=(R(ang), 0, 0))
    for f, s in ((CUT, 0.2), (CUT + 6, 0.86), (CUT + 10, 0.82), (101, 0.82), (105, 0.86), (110, 0.82)):
        key(bub, f, sc=s)
    vis(b, CUT)
    view((1, (0.12, -8.0, 2.1), (0.12, -1.1, 1.42)), (CUT - 1, (0.11, -7.3, 2.05), (0.12, -1.1, 1.46)), (CUT, (0.1, -9.1, 3.15), (0.0, -0.95, 2.88)), (126, (0.0, -8.55, 3.1), (0.0, -0.95, 2.86)), (END, (0.0, -8.5, 3.1), (0.0, -0.95, 2.86)), lens=50)


# ====================================================================================================
# S2: the tiffin, three times
# ====================================================================================================
def tiffin_food(tif, side=-1):
    """Turn Guttu's tiffin into a two-tin one whose lid swings away. side: the hinge is on screen left (-1) or right (+1).

    Returns the lid's hinge and the food. The tins stand from z 0.05 to 0.50 in the tiffin's own space."""
    for o in list(tif.children):
        if base(o.name) in ("Handle", "Clip", "Label", "Label text", "Dabba2") or o.name == "Ring.002":
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    hinge = group("HINGE", (side * 0.31, 0, 0.51), tif)
    for o in [o for o in tif.children if base(o.name) in ("Lid", "Knob")]:
        z = o.location.z - 0.25
        o.parent = hinge
        o.matrix_parent_inverse = Matrix()
        o.location = (-side * 0.31, 0, z - 0.51)
    steel = M("Tiffin rim", (0.78, 0.81, 0.86), 0.22, coat=0.3)
    tor("Hinge pin", (side * 0.31, 0, 0.50), 0.028, 0.016, steel, tif, (R(90), 0, 0))
    food = group("FOOD", (0, 0, 0.505), tif)
    tor("Tiffin lip", (0, 0, 0.005), 0.29, 0.022, steel, food)
    cyl("Tin floor", (0, 0, 0.0), 0.28, 0.012, M("Tin inside", (0.45, 0.48, 0.54), 0.35), food, bev=0)

    def bowl(x, y, colour, name, rough=0.35, coat=0.4):
        tor(name + " bowl", (x, y, 0.045), 0.108, 0.014, steel, food)
        cyl(name + " side", (x, y, 0.025), 0.10, 0.04, steel, food, bev=0, r2=0.11)
        cyl(name, (x, y, 0.043), 0.100, 0.012, M(name, colour, rough, 0.10, coat=coat), food, bev=0.004)

    random.seed(11)
    # rice, at the back on the left
    rice = M("Rice", (0.97, 0.95, 0.85), 0.7, 0.16)
    bowl(-0.12, 0.10, (0.93, 0.90, 0.80), "Rice bed", 0.7, 0)
    for i in range(90):
        a, r = random.uniform(0, math.tau), math.sqrt(random.random()) * 0.085
        ball("Grain", (-0.12 + math.cos(a) * r, 0.10 + math.sin(a) * r, 0.052 + (0.085 - r) * 0.65), (0.021, 0.010, 0.010), rice, food, (0, 0, random.uniform(0, 3)), seg=8)
    # dal with its tadka
    bowl(0.13, 0.09, (0.98, 0.55, 0.01), "Dal", 0.15, 1)
    for i in range(14):
        a, r = random.uniform(0, math.tau), math.sqrt(random.random()) * 0.075
        ball("Tadka", (0.13 + math.cos(a) * r, 0.09 + math.sin(a) * r, 0.05), (0.010, 0.010, 0.004), M("Tadka %d" % (i % 2), ((0.55, 0.02, 0.01), (0.04, 0.25, 0.02))[i % 2], 0.4), food, seg=8)
    for a in (-0.7, 0.3, 1.5):
        ball("Dhaniya", (0.13 + math.cos(a) * 0.02, 0.09 + math.sin(a) * 0.02, 0.054), (0.026, 0.013, 0.004), M("Dhaniya", (0.05, 0.36, 0.03), 0.6), food, (0, 0, a), seg=8)
    # paneer and peas in red gravy
    bowl(0.12, -0.13, (0.55, 0.07, 0.01), "Sabzi", 0.25, 0.6)
    for x, y, a in ((0.09, -0.11, 0.3), (0.155, -0.14, -0.5), (0.11, -0.17, 0.9), (0.16, -0.09, 0.2)):
        box("Paneer", (x, y, 0.062), (0.050, 0.050, 0.034), M("Paneer", (0.99, 0.86, 0.55), 0.6, 0.12), food, (0.1, 0.15, a), bev=0.008)
    for i in range(9):
        a, r = random.uniform(0, math.tau), random.uniform(0.02, 0.08)
        ball("Pea", (0.12 + math.cos(a) * r, -0.13 + math.sin(a) * r, 0.058), 0.014, M("Pea", (0.10, 0.45, 0.02), 0.35), food, seg=8)
    # rotis, folded, front left
    roti, spot = M("Roti", (0.90, 0.62, 0.28), 0.75, 0.10), M("Roti spot", (0.30, 0.11, 0.02), 0.8)
    for k, (dx, dy, a) in enumerate(((0.0, 0.0, 0.2), (0.012, -0.014, -0.35), (-0.008, -0.022, 0.8))):
        x, y, z = -0.12 + dx, -0.12 + dy, 0.022 + k * 0.024
        cyl("Roti", (x, y, z), 0.135, 0.019, roti, food, (0.04 * k, -0.05 * k, a), bev=0.008)
    for i in range(12):
        a, r = random.uniform(0, math.tau), math.sqrt(random.random()) * 0.10
        ball("Roti mark", (-0.128 + math.cos(a) * r, -0.142 + math.sin(a) * r, 0.086), (random.uniform(0.012, 0.024), 0.012, 0.004), spot, food, (0, 0, a), seg=8)
    return hinge, food


def star(name, loc, r, par=None):
    pts = [(math.sin(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.3), math.cos(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.3)) for i in range(8)]
    g = group(name, loc, par)
    flat_mesh(name + " shape", pts, M("Sparkle", (1, 0.86, 0.12), 0.4, 1.6), g)
    return g


def S2_tiffin():
    END = 200
    begin(END)
    add("terrace")
    GX, GY = 0.80, 0.30
    rig, g = make_guttu((GX, GY, 0), 1.0, mood="smug")
    tif = g["DABBA_sponsor_slot"]
    S, TOP = 1.62, 0.22
    at = Vector((-0.82, -0.34, TOP - 0.05 * S))
    tif.parent = None
    tif.location, tif.scale = tuple(at), (S,) * 3
    stool = group("STOOL", (at.x, at.y, 0))
    wood, dark = M("Stool", (0.55, 0.22, 0.06), 0.45, coat=0.4), M("Stool dark", (0.34, 0.12, 0.03), 0.5, coat=0.3)
    cyl("Stool top", (0, 0, TOP - 0.04), 0.58, 0.08, wood, stool, bev=0.025)
    tor("Stool edge", (0, 0, TOP - 0.04), 0.578, 0.018, dark, stool)
    for x in (-0.34, 0.34):
        for y in (-0.28, 0.28):
            cyl("Stool leg", (x, y, (TOP - 0.08) / 2), 0.055, TOP - 0.08, dark, stool, bev=0.012)
    bpy.context.view_layer.update()
    hinge, food = tiffin_food(tif, -1)

    head, wl, wr = g["Head_pivot"], g["Wing_L_pivot"], g["Wing_R_pivot"]  # wr is the wing on the screen's left
    top, low = g["Beak_top_pivot"], g["Beak_low_pivot"]
    h0 = tuple(head.rotation_euler)

    def pose(f, hx, hz, hy, l, r, beak, z, sz):
        key(head, f, rot=(h0[0] + R(hx), h0[1] + R(hy), h0[2] + R(hz)))
        key(wl, f, rot=[R(v) for v in l])
        key(wr, f, rot=[R(v) for v in r])
        key(top, f, rot=(R(-beak * 0.4), 0, 0))
        key(low, f, rot=(R(beak), 0, 0))
        key(rig, f, (GX, GY, z), sc=(1, 1, sz))

    def calm(f):  # looking down at the shut box
        pose(f, 8, -18, 0, (14, 140, 0), (16, -162, 0), 3, 0, 1)

    def delight(f):  # exactly the same every single time
        pose(f - 4, 14, -24, 0, (14, 140, 0), (26, -138, 0), 3, 0, 0.95)
        pose(f + 4, 10, -30, -6, (10, 56, 0), (20, -98, 0), 32, 0.16, 1.04)
        pose(f + 10, 16, -30, -6, (10, 72, 0), (20, -110, 0), 28, 0.0, 0.98)
        pose(f + 15, 13, -30, -6, (10, 62, 0), (20, -104, 0), 28, 0.0, 1.0)

    calm(1)
    for f in (20, 80, 140):
        calm(f - 7)
        delight(f)
    for f in (50, 110):
        pose(f - 5, 13, -30, -6, (10, 62, 0), (20, -104, 0), 28, 0, 1)
        calm(f + 3)
    pose(END, 12, -30, -6, (10, 62, 0), (20, -104, 0), 28, 0, 1)

    vis(food, 19, 51)
    for f0, f1 in ((79, 111), (139, None)):
        hide(food, f0, False)
        if f1:
            hide(food, f1, True)
    rx(hinge, 1, 0, 0, 0)
    for a, b in ((20, 50), (80, 110), (140, None)):
        for f, y in ((a - 3, 0), (a + 3, -112), (a + 6, -100), (a + 9, -106)):
            key(hinge, f, rot=(0, R(y), 0))
        if b:
            for f, y in ((b - 5, -106), (b, 0), (b + 2, -5), (b + 4, 0)):
                key(hinge, f, rot=(0, R(y), 0))
    # the same three little sparkles over the food each time
    bpy.context.view_layer.update()
    c = tif.matrix_world @ Vector((0, 0, 0.56))
    for k, (dx, dz, r) in enumerate(((-0.30, 0.30, 0.085), (0.33, 0.26, 0.07), (0.06, 0.46, 0.06))):
        sp = star(f"SPARK{k}", (c.x + dx, c.y - 0.25, c.z + dz), r)
        key(sp, 1, sc=0.001)
        for f in (20, 80, 140):
            if f > 20:
                key(sp, f - 1, sc=0.001)
            key(sp, f + 4 + k * 2, sc=1.3)
            key(sp, f + 10 + k * 2, sc=0.85)
            key(sp, f + 18, sc=1.0)
            key(sp, f + 27, sc=0.001)
    view((1, (-0.35, -9.9, 5.2), (0.22, 0, 1.0)), (168, (0.10, -9.4, 4.9), (0.22, 0, 1.0)), (END, (0.15, -9.35, 4.85), (0.22, 0, 1.0)), lens=55)


# ====================================================================================================
# the studio: S3, S4, S4B
# ====================================================================================================
def fact_studio():
    studio_colour(add("studio"), (0.025, 0.10, 0.12), (0.10, 0.55, 0.50))


def doctor_coat(d):
    for o in d.parts:
        for slot in o.material_slots:
            m = slot.material
            if m and base(m.name) in ("Doc coat", "Doc lapel"):
                c = (0.90, 0.93, 0.97) if base(m.name) == "Doc coat" else (0.66, 0.72, 0.82)
                I = m.node_tree.nodes["Principled BSDF"].inputs
                I["Base Color"].default_value, m.diffuse_color = (*c, 1), (*c, 1)


def mask_shape(name, par=None, loc=(0, 0, 0), s=1.0):
    """The silly rubber face: huge red nose, crossed eyes, orange tuft. Centre at (0, 0, 0), faces -y."""
    r = group(name, loc, par)
    r.scale = (s,) * 3
    rubber = M("Rubber", (1.0, 0.55, 0.38), 0.32, 0.05, coat=0.5)
    red = M("Mask nose", (0.92, 0.04, 0.03), 0.2, 0.1, coat=1)
    orange = M("Tuft", (1.0, 0.27, 0.0), 0.5, 0.2)
    white = M("Mask eye", WHITE, 0.2, 0.25)
    black = M("Mask black", INK, 0.2)
    ball("Face", (0, 0, 0), (0.50, 0.17, 0.56), rubber, r)
    for q in (-1, 1):
        ball("Ear", (q * 0.54, 0.04, 0.02), (0.14, 0.06, 0.19), rubber, r, seg=20)
        ball("Eye", (q * 0.175, -0.165, 0.13), (0.15, 0.06, 0.17), white, r, seg=20)
        ball("Pup", (q * 0.075, -0.228, 0.10), (0.055, 0.02, 0.06), black, r, seg=12)
        tube("Brow", [(q * 0.33, -0.16, 0.36), (q * 0.19, -0.19, 0.42), (q * 0.06, -0.20, 0.30)], 0.035, orange, r)
    ball("Nose", (0, -0.27, -0.06), (0.17, 0.16, 0.16), red, r)
    ball("Nose shine", (-0.06, -0.42, -0.0), 0.035, M("Shine", WHITE, 0.2, 0.8), r, seg=10)
    tube("Grin", [(-0.29, -0.14, -0.20), (-0.14, -0.175, -0.36), (0.10, -0.175, -0.33), (0.30, -0.135, -0.19)], 0.042, M("Mask lip", (0.45, 0.02, 0.05), 0.4), r)
    for x, z in ((-0.07, -0.375), (0.09, -0.36)):
        box("Buck tooth", (x, -0.205, z), (0.09, 0.04, 0.11), white, r, bev=0.015)
    for i, (x, h, a) in enumerate(((-0.16, 0.24, -35), (-0.02, 0.36, -8), (0.12, 0.29, 22), (0.23, 0.20, 46))):
        o = tube("Hair", [(x * 0.5, 0, 0.50), (x, -0.02, 0.50 + h * 0.6), (x + math.sin(R(a)) * h * 0.6, -0.03, 0.50 + h)], 1, orange, r)
        for p, q in zip(o.data.splines[0].points, (0.085, 0.06, 0.006)):
            p.radius = q
    return r


def scientist(loc, s, rz=0):
    """The doctor in a white coat, with the mask over his face."""
    d = add("doctor", loc=loc, rot=(0, 0, rz), scale=s)
    doctor_coat(d)
    mask_shape("MASK", d["DOCTOR_head_pivot"], (0, -0.49, 0.42), 0.92)
    return d


def doctor_reach(d, side, world, frame=None, bend=None):
    body = d["DOCTOR_body_pivot"]
    reach(d[f"DOCTOR_arm_{side}_pivot"], d[f"Doctor_elbow_{side}_pivot"], 0.42, tuple(local(body, world)), frame, bend or ((-1 if side == "L" else 1), 0.3, -0.6), 1)


def S3_mask():
    END = 170
    begin(END, studio=True)
    fact_studio()
    st = sign("STAMP", (-0.55, -0.3, 4.80), 1.95, 0.56, RED, CREAM)
    word("Asli", "ASLI FACT", (0, -0.07, 0), 0.36, RED, st, ex=0.02, emit=0.1)
    vis(st, 3, 118)
    for f, s, a in ((3, 3.0, -28), (6, 0.90, -11), (8, 1.08, -9), (11, 1.0, -10)):
        key(st, f, rot=(0, R(a), 0), sc=s)
    uni = sign("UNI", (0.0, 0.2, 4.02), 3.35, 0.90, GOLD, (0.02, 0.035, 0.10))
    word("Year", "2006", (0, -0.07, 0.17), 0.52, GOLD, uni, emit=0.45)
    word("Uni", "UNIVERSITY OF WASHINGTON", (0, -0.07, -0.25), 0.225, WHITE, uni, ex=0.012, bev=0.002, emit=0.55)
    vis(uni, 17)
    pop(uni, 18)
    caught = sign("CAUGHT", (0.45, -0.5, 4.76), 1.90, 0.54, RED, CREAM)
    word("Pakde", "PAKDE: 7", (0, -0.07, 0), 0.38, INK, caught, emit=0)
    vis(caught, 121)
    for f, s in ((120, 0.001), (125, 1.22), (129, 1.0), (END, 1.0)):
        key(caught, f, sc=s)

    # ---- the scientist, bare faced, the mask in his hand
    S, X = 1.08, -1.36
    d = add("doctor", loc=(X, 0.0, 0), rot=(0, 0, 0), scale=S)
    doctor_coat(d)
    hp = d["DOCTOR_head_pivot"]
    bpy.context.view_layer.update()
    on = hp.matrix_world @ Vector((0, -0.49, 0.42))
    free = mask_shape("HANDMASK", None, (0, 0, 0), 0.92 * S)
    worn = mask_shape("WORNMASK", hp, (0, -0.49, 0.42), 0.92)
    tube("Elastic", [(-0.54, 0.06, 0.04), (-0.46, 0.04, -0.55), (0, 0.03, -0.80), (0.46, 0.04, -0.55), (0.54, 0.06, 0.04)], 0.016, M("Strap", INK, 0.5), free)
    vis(free, 1, 104)
    vis(worn, 104)
    low = Vector((X - 0.80, -0.45, 1.42))  # out at his side, so it is clearly a mask in a hand
    path = ((1, low, -14), (82, low, -14), (89, Vector((X - 0.42, -0.86, 1.80)), -8), (94, Vector((X, -0.82, 2.06)), 0), (98, Vector((X, -0.80, 2.12)), 0), (104, on, 0))
    body = d["DOCTOR_body_pivot"]
    for f, p, a in path:
        key(free, f, tuple(p), (0, R(a), R(-38 if f <= 82 else 0)), 0.72 if f <= 82 else 0.92 if f < 94 else 1.0)
        doctor_reach(d, "L", (p.x - 0.36, p.y + 0.10, p.z - 0.10), f, (-1, 0.3, -0.7))
    doctor_reach(d, "L", (X - 0.68, -0.25, 1.25), 116, (-1, 0.3, -0.7))
    for f, x in ((1, 0), (84, 0), (92, 5), (98, 5), (104, 0), (108, 0), (END, 0)):
        rx(hp, f, x, 0, 0)
    for f, z in ((112, 0), (122, 16), (END, 16)):
        key(hp, f, rot=(0, 0, R(z)))
    # ---- the net in his other hand
    hand = Vector((X + 0.62, -0.46, 1.72))
    doctor_reach(d, "R", hand, None, (1, 0.3, -0.7))
    pole = group("NETPOLE", tuple(hand))
    wood = M("Net wood", (0.55, 0.30, 0.08), 0.45, coat=0.3)
    string = M("Net string", (0.95, 0.96, 0.9), 0.6, 0.3)
    tube("Handle", [(-0.18, 0, 0), (0.45, 0, 0), (0.92, 0, 0)], 0.032, wood, pole)
    for x in (-0.16, 0.02):
        tor("Grip band", (x, 0, 0), 0.034, 0.012, M("Strap", INK, 0.5), pole, (0, R(90), 0))
    hoop = group("HOOP", (1.22, 0, 0), pole)
    tor("Hoop", (0, 0, 0), 0.31, 0.028, M("Net metal", (0.75, 0.78, 0.84), 0.25, coat=0.4), hoop, (R(90), 0, 0))
    for i in range(12):
        a = i * math.tau / 12
        tube("Net line", [(math.cos(a) * 0.31 * k, 0.55 * (1 - k * k), math.sin(a) * 0.31 * k - 0.18 * (1 - k)) for k in (1, 0.8, 0.55, 0.25, 0.0)], 0.0055, string, hoop)
    for k in (0.8, 0.55, 0.28):
        tube("Net ring", [(math.cos(i * math.tau / 24) * 0.31 * k, 0.55 * (1 - k * k), math.sin(i * math.tau / 24) * 0.31 * k - 0.18 * (1 - k)) for i in range(25)], 0.005, string, hoop)
    for f, a in ((1, 84), (100, 84), (106, 108), (108, 105), (113, -2), (115, 10), (118, 84), (123, 92), (END, 92)):
        rx(pole, f, 0, -a, 0)

    # ---- the cage, with all seven in it
    cage = group("CAGE", (0.72, -0.2, 0))
    iron = M("Cage iron", (0.80, 0.82, 0.88), 0.25, coat=0.5)
    trim = M("Cage gold", (0.95, 0.60, 0.08), 0.3, 0.05, coat=0.4)
    W, F, B = 1.22, -0.60, 0.48
    box("Cage tray", (0, (F + B) / 2, 0.05), (2 * W + 0.12, B - F + 0.12, 0.10), trim, cage, bev=0.035)
    top = 2.12
    for i in range(10):
        x = -W + i * 2 * W / 9
        for y in (F, B):
            if y == F and i % 9 not in (0,) and i % 1 == 0:
                pass
            tube("Bar", [(x, y, 0.08), (x, y, 1.1), (x, y, top)], 0.011, iron, cage)
    for y in (F + (B - F) / 3, F + 2 * (B - F) / 3):
        for x in (-W, W):
            tube("Side bar", [(x, y, 0.08), (x, y, 1.1), (x, y, top)], 0.011, iron, cage)
    for y in (F, B):
        tube("Top rail", [(-W, y, top), (0, y, top), (W, y, top)], 0.035, trim, cage)
        for x in (-W, W):
            tube("Corner", [(x, y, 0.08), (x, y, 1.1), (x, y, top)], 0.035, trim, cage)
    for x in (-W, -W / 2, 0, W / 2, W):
        tube("Roof bar", [(x, F, top), (x * 0.92, F * 0.6, top + 0.20), (x * 0.90, (F + B) / 2, top + 0.27), (x * 0.92, B * 0.7, top + 0.20), (x, B, top)], 0.013, iron, cage)
    tor("Cage handle", (0, (F + B) / 2, top + 0.38), 0.13, 0.032, trim, cage, (R(90), 0, 0))
    tube("Perch", [(-W, 0.10, 1.10), (0, 0.10, 1.10), (W, 0.10, 1.10)], 0.035, wood, cage)
    looks = ((0.15, 0), (-0.1, 0.05), (0.1, -0.05), (-0.15, 0), (0.1, 0), (0, 0.05), (-0.1, 0))
    seats = [(-0.84, -0.08, 0.09), (-0.28, -0.12, 0.09), (0.28, -0.12, 0.09), (0.84, -0.08, 0.09), (-0.56, 0.10, 1.13), (0.0, 0.10, 1.13), (0.56, 0.10, 1.13)]
    for i, p in enumerate(seats):
        c = crow(p, rz=(-x_ if (x_ := p[0] * 10) else 0), s=0.60, face="angry" if i != 5 else "sad", black=True, look=looks[i])
        wings(c, REST)
        c.root.parent = cage
        h = c["CROW_head_pivot"]
        for f, x, z in ((1, 0, 0), (120, 0, 0), (130 + i * 2, 8 if i % 2 else -6, (10 - i * 3)), (END, 8 if i % 2 else -6, (10 - i * 3))):
            rx(h, f, x, 0, z)
    # it lands with its own stand, so all seven sit above the captions
    TABLE = 0.74
    box("Stand top", (0, (F + B) / 2, -0.05), (2 * W + 0.18, B - F + 0.18, 0.09), wood, cage, bev=0.03)
    for x in (-W + 0.12, W - 0.12):
        for y in (F + 0.12, B - 0.12):
            cyl("Stand leg", (x, y, -(TABLE + 0.09) / 2), 0.065, TABLE - 0.09, wood, cage, bev=0.015)
    for y in (F + 0.12, B - 0.12):
        box("Stand rail", (0, y, -TABLE * 0.62), (2 * W - 0.24, 0.06, 0.07), wood, cage, bev=0.015)
    for f, z, s in ((1, 6.0, 1.0), (110, 6.0, 1.0), (118, 0.0, 0.90), (121, 0.09, 1.04), (124, 0.0, 1.0), (END, 0.0, 1.0)):
        key(cage, f, (0.72, -0.2, TABLE + z), sc=(1, 1, s))
    vis(cage, 111)
    view((1, (-0.7, -11.6, 2.75), (-0.42, 0, 2.36)), (104, (-0.6, -10.9, 2.7), (-0.40, 0, 2.34)), (116, (0.05, -12.3, 2.6), (0.0, 0, 2.12)), (156, (0.1, -11.7, 2.68), (0.02, 0, 2.28)), (END, (0.1, -11.65, 2.68), (0.02, 0, 2.28)), lens=50)


def S4_hungama():
    END = 130
    begin(END, studio=True)
    fact_studio()
    # calendar on the wall behind, and pages flying off it
    cal = group("CAL", (0, 0.9, 3.55))
    plate("Cal body", (0, 0.08, 0), 2.1, 1.55, CREAM, cal)
    plate("Cal top", (0, 0.0, 0.64), 2.16, 0.36, RED, cal)
    word("Cal head", "CALENDAR", (0, -0.08, 0.64), 0.22, WHITE, cal, emit=0.4)
    years = ("2006", "2007", "2008", "2009")
    for i, y in enumerate(years):
        o = word("Year " + y, y, (0, -0.02, -0.15), 0.72, INK, cal, emit=0)
        vis(o, 1 if i == 0 else 8 + i * 10, 8 + (i + 1) * 10 if i < 3 else None)
    vis(cal, 1, 53)
    for i in range(11):
        a = 2 + i * 4
        pg = group(f"PAGE{i}", (0, 0.6, 3.4))
        plate("Page", (0, 0, 0), 0.9, 0.62, (0.98, 0.96, 0.90), pg, t=0.02, bev=0.004)
        plate("Page top", (0, -0.015, 0.24), 0.9, 0.14, RED, pg, t=0.012, bev=0.002)
        q = -1 if i % 2 else 1
        vis(pg, a, min(END, a + 17))
        key(pg, a, (0, 0.6, 3.4), (0, 0, 0))
        key(pg, a + 8, (q * 1.0, -0.6, 4.3 + 0.2 * (i % 3)), (R(40), R(q * 50), R(q * 30)))
        key(pg, a + 17, (q * 3.4, -1.2, 3.0 + 0.5 * (i % 3)), (R(110), R(q * 150), R(q * 80)))

    d = scientist((2.8, 0.0, 0), 0.82, rz=-28)
    legs = [d["DOCTOR_leg_L_pivot"], d["DOCTOR_leg_R_pivot"]]
    bpy.context.view_layer.update()
    for side in ("L", "R"):
        doctor_reach(d, side, (2.8 + (-0.32 if side == "L" else 0.22), -0.62, 1.42), bend=((-1 if side == "L" else 1), 0.2, -1))
    # tiptoes: up and down, one leg at a time, and stop dead at 40
    n = 0
    for f in range(1, 41, 5):
        x = 2.8 - 2.75 * (f - 1) / 39
        up = n % 2
        key(d.root, f, (x, 0, 0.16 if up else 0.0), (0, R(4 if (n // 2) % 2 else -4), R(-28)))
        rx(legs[0], f, -40 if n % 4 == 1 else 0, 0, 0)
        rx(legs[1], f, -40 if n % 4 == 3 else 0, 0, 0)
        n += 1
    key(d.root, 41, (0.0, 0, 0.14), (0, R(4), R(-28)))
    for i, l in enumerate(legs):
        rx(l, 41, -38 if i else 0, 0, 0)
        rx(l, 51, -38 if i else 0, 0, 0)
        rx(l, 56, -6, 0, 0)
    for f, x, z, rz in ((51, 0.0, 0.14, -28), (55, 0.0, 0.55, 0), (59, 0.0, -0.12, 0), (63, 0.0, -0.05, 0), (END, 0.0, -0.05, 0)):
        key(d.root, f, (x, 0, z), (0, 0, R(rz)))
    hp = d["DOCTOR_head_pivot"]
    for f, z in ((1, 0), (39, 0), (43, -26), (47, -26), (50, 24), (53, 0)):
        rx(hp, f, 0, 0, z)
    for f in range(54, END + 1, 3):
        rx(hp, f, 3, 7 * math.sin(f * 1.4), 12 * math.sin(f * 0.7))
    for side, q in (("L", -1), ("R", 1)):
        doctor_reach(d, side, (q * 0.28, -0.6, 1.42), 51, (q, 0.2, -1))
        doctor_reach(d, side, (q * 0.85, -0.3, 2.75), 57, (q, 0, -0.3))

    # the two counts, in front of everything but the nearest crows
    pk = sign("PAKDE", (0.0, -3.0, 4.14), 2.0, 0.56, RED, CREAM)
    word("Pk", "PAKDE: 7", (0, -0.07, 0), 0.37, INK, pk, emit=0)
    vis(pk, 56)
    pop(pk, 57)
    ch = sign("CHILLA", (0.0, -3.0, 3.12), 2.34, 1.02, GOLD, (0.02, 0.035, 0.10))
    word("Chl", "CHILLAAYE:", (0, -0.07, 0.27), 0.29, WHITE, ch, emit=0.55)
    vals = (0, 4, 9, 15, 22, 28, 34, 39, 43, 45, 46, 47)
    ats = (1, 63, 66, 68, 71, 74, 76, 79, 81, 84, 87, 90)
    for i, (v, f) in enumerate(zip(vals, ats)):
        o = word(f"Ch{i}", f"{v} / 53", (0, -0.07, -0.18), 0.52, GOLD, ch, emit=0.6)
        vis(o, f, ats[i + 1] if i + 1 < len(ats) else None)
    vis(ch, 58)
    pop(ch, 59)
    for f, s in ((88, 1.0), (91, 1.16), (96, 1.0)):
        key(ch, f, sc=s)

    # HUNGAMA: black crows from every side. Camera is at y = -12
    lite = copies({"up": ("scream", (20, 95, 20), (0, 0, 0)), "out": ("scream", (-30, 55, 40), (-20, 0, 0))}, black=True, ratio=0.2)
    near = [  # final place, turn, size, from
        ((-1.12, -6.2, 0.30), 24, 1.05, (-3.5, -6.2, -1.0)),
        ((1.14, -6.0, 0.40), -26, 1.0, (3.6, -6.0, -0.6)),
        ((0.02, -5.6, -0.22), 4, 0.95, (0.0, -5.6, -2.8)),
        ((-1.55, -4.0, 1.75), 34, 0.95, (-4.5, -4.0, 2.0)),
        ((1.58, -4.2, 1.55), -34, 0.95, (4.5, -4.2, 1.8)),
        ((-1.18, -4.6, 3.55), 22, 0.80, (-3.6, -4.6, 5.6)),
        ((1.22, -4.4, 3.45), -20, 0.82, (3.6, -4.4, 5.8)),
        ((-1.05, -1.6, 0.15), 30, 1.0, (-4.0, -1.6, 0.6)),
        ((1.08, -1.4, 0.10), -32, 1.0, (4.0, -1.4, 0.6)),
    ]
    for i, (p, rz, s, fr) in enumerate(near):
        fr = tuple(a * 0.4 + b * 0.6 for a, b in zip(fr, p))  # already bursting in on the first frame
        c = crow(fr, rz=rz, s=s, face="scream", black=True, look=(0, 0))
        vis(c.root, 52)
        f0 = 52 + (i % 3)
        key(c.root, 51, fr)
        key(c.root, f0 + 3, (p[0] * 0.92, p[1], p[2] + 0.12))
        key(c.root, f0 + 9, p)
        for f in range(f0 + 12, END + 1, 4):
            a = 1 if (f // 4 + i) % 2 else -1
            key(c.root, f, (p[0] + 0.03 * a, p[1], p[2] + 0.07 * a), (R(0), R(5 * a), R(rz)))
        for f in range(52, END + 1, 5):
            a = (f // 5 + i) % 2
            wings(c, (-20, 80, 40) if a else (-55, 25, 55), frame=f, tips=((0, 0, 0), (0, 0, 0)) if a else ((-30, 0, 0), (-30, 0, 0)))
        h = c["CROW_head_pivot"]
        for f in range(52, END + 1, 4):
            rx(h, f, -8 + 10 * math.sin(f * 0.9 + i), 7 * math.sin(f * 1.3 + i), -rz * 0.4)
    random.seed(6)
    spots = [(x, z) for x in (-2.6, -1.75, 1.75, 2.6) for z in (0.0, 1.3, 2.6)] + [(-1.5, 4.5), (-0.5, 5.2), (0.6, 5.0), (1.6, 4.6), (-2.5, 4.0), (2.5, 3.9)]
    for i, (x, z) in enumerate(spots):
        y = 1.0 if z > 3.9 else random.uniform(-0.6, 0.6)
        x, z = x + random.uniform(-0.15, 0.15), z + random.uniform(-0.15, 0.2)
        o = put(lite["up" if i % 2 else "out"], (x, y, z), rz=-x * 14, s=0.78)
        vis(o, 52 + i % 3)
        key(o, 51, (x * 1.45, y, z * 1.2 - 0.3))
        key(o, 60 + i % 4, (x, y, z))
        for f in range(64 + i % 4, END + 1, 4):
            a = 1 if (f // 4 + i) % 2 else -1
            key(o, f, (x, y, z + 0.1 * a), (0, R(8 * a), R(-x * 14)))
    view((1, (-0.35, -12.4, 2.65), (-0.05, 0, 2.2)), (40, (-0.05, -12.0, 2.62), (0, 0, 2.2)), (51, (0.0, -12.0, 2.6), (0, 0, 2.2)),
         (55, (0.0, -11.45, 2.6), (0, 0, 2.2)), (62, (0.0, -12.0, 2.6), (0, 0, 2.2)), (END, (0.2, -11.6, 2.55), (0, 0, 2.2)), lens=50)


def mask_screen():
    """The group chat on the phone: a made-up app, the mask's photo in it."""
    from PIL import Image, ImageDraw, ImageFont

    out = HERE / "ui" / "parivaar.png"
    out.parent.mkdir(exist_ok=True)
    im = Image.new("RGB", (710, 1530), (245, 235, 205))
    d = ImageDraw.Draw(im)
    F = lambda n: ImageFont.truetype(FONT, n)
    d.rectangle((0, 0, 710, 230), fill=(52, 26, 92))
    d.ellipse((24, 62, 144, 182), fill=(250, 190, 40))
    d.ellipse((50, 90, 118, 158), fill=(20, 20, 40))
    d.polygon([(104, 112), (142, 126), (104, 140)], fill=(90, 90, 100))
    d.ellipse((84, 106, 98, 120), fill="white")
    d.text((430, 102), "KAUWA PARIVAAR", font=F(58), fill="white", anchor="mm")
    d.text((430, 176), "53 members", font=F(42), fill=(255, 205, 60), anchor="mm")
    # the photo of the mask
    d.rounded_rectangle((130, 262, 580, 690), 34, fill="white", outline=(52, 26, 92), width=8)
    d.rounded_rectangle((152, 284, 558, 668), 22, fill=(120, 190, 225))
    for x in (207, 503):
        d.ellipse((x - 42, 420, x + 42, 530), fill=(245, 140, 100))
    d.ellipse((205, 320, 505, 660), fill=(250, 165, 120))
    for x0, x1, y in ((290, 255, 270), (355, 350, 250), (400, 462, 288), (320, 300, 262)):
        d.line((x0, 345, x1, y + 45), fill=(240, 90, 10), width=26)
    for x, p in ((295, 325), (415, 385)):
        d.ellipse((x - 48, 385, x + 48, 495), fill="white")
        d.ellipse((p - 17, 430, p + 17, 468), fill=(10, 10, 20))
    d.line((250, 375, 300, 360, 345, 400), fill=(240, 90, 10), width=18)
    d.line((460, 375, 410, 360, 365, 400), fill=(240, 90, 10), width=18)
    d.ellipse((303, 458, 407, 556), fill=(225, 25, 20))
    d.ellipse((323, 472, 348, 494), fill=(255, 200, 200))
    d.arc((265, 480, 445, 615), 20, 160, fill=(110, 10, 30), width=20)
    d.rectangle((328, 605, 352, 642), fill="white")
    d.rectangle((362, 605, 386, 642), fill="white")
    im.save(out)
    return out


def S4B_sikha_diya():
    END = 135
    begin(END, studio=True)
    fact_studio()
    nums = group("NUMS", (0, 0, 0))
    for x, n, lab, c, rim in ((-0.80, "7", "PAKDE", WHITE, RED), (0.72, "47", "CHILLAAYE", GOLD, GOLD)):
        g = group("N" + n, (x, 0, 2.75), nums)
        word("Num" + n, n, (0, 0, 0), 1.55 if n == "47" else 1.75, c, g, ex=0.09, bev=0.025, emit=0.35)
        lb = sign("L" + n, (0, 0.05, -1.05), 1.22, 0.40, rim, (0.02, 0.035, 0.10), g)
        word("Lab" + n, lab, (0, -0.07, 0), 0.22 if n == "47" else 0.27, WHITE, lb, emit=0.55)
    for f, s in ((1, 0.8), (5, 1.06), (8, 1.0), (30, 1.04)):
        key(nums, f, sc=s)
    vis(nums, 1, 31)
    # the phone
    s, pz = 2.3, 2.45
    ph = group("PHONEG", (0, 0, pz))
    p = add("phone", scale=s, parent=ph)
    screen(p, mask_screen())
    vis(ph, 31)
    for f, z, sc_ in ((31, pz - 2.2, 0.7), (36, pz + 0.12, 1.03), (40, pz, 1.0)):
        key(ph, f, (0, 0, z), sc=sc_)
    py = lambda v: 0.76 * s - v / 1530 * 1.52 * s
    bubbles = (("KAAW!", -1, 784), ("PAKDO ISKO", 1, 896), ("CHEHRA YAAD RAKHNA", -1, 1008), ("KAAW KAAW!!", 1, 1120), ("PAKDO ISKO", -1, 1232))
    for i, (t, q, v) in enumerate(bubbles):
        w = {"KAAW!": 0.74, "PAKDO ISKO": 1.12, "CHEHRA YAAD RAKHNA": 1.52, "KAAW KAAW!!": 1.18}[t]
        g = group(f"BUB{i}", (q * (0.76 - w / 2), -0.13, py(v)), ph)
        col = (1, 1, 1) if q < 0 else (0.55, 0.95, 0.35)
        plate("Bub rim", (0, 0.015, 0), w + 0.05, 0.245, (0.22, 0.12, 0.35), g, t=0.03, bev=0.02)
        plate("Bub", (0, -0.005, 0), w, 0.20, col, g, t=0.03, bev=0.03, emit=0.3)
        word("Bub text", t, (0, -0.035, 0), 0.128 if len(t) > 12 else 0.15, INK, g, ex=0.004, bev=0.001, emit=0)
        f = 36 + round(i * 5.7)
        vis(g, f)
        pop(g, f)
    view((1, (-0.2, -10.6, 2.45), (0, 0, 2.2)), (30, (0.0, -10.2, 2.45), (0, 0, 2.2)), (31, (0.0, -10.2, 2.4), (0, 0, 2.15)), (66, (0.05, -8.45, 2.25), (0, 0, 2.08)), (END, (0.12, -8.15, 2.2), (0, 0, 2.06)), lens=50)


# ====================================================================================================
# Delhi street
# ====================================================================================================
def street(night=False):
    """The library street, brought forward so that the house front is at y = 3.1."""
    g = add("delhi_street", loc=(0, 9, 0))
    if night:
        done = set()
        for o in g.parts:
            for slot in o.material_slots:
                m = slot.material
                if m and m.name not in done:
                    done.add(m.name)
                    I = m.node_tree.nodes["Principled BSDF"].inputs
                    c = I["Base Color"].default_value
                    nc = (c[0] * 0.10, c[1] * 0.11, c[2] * 0.24, 1)
                    I["Base Color"].default_value, m.diffuse_color = nc, nc
                    I["Roughness"].default_value = 0.95
    return g


def bare_auto(loc, rz, s):
    a = add("auto", loc=loc, rot=(0, 0, rz), scale=s)
    for o in [*a["DRIVER_root"].children_recursive, a["DRIVER_root"]]:
        a.parts.remove(o)
        bpy.data.objects.remove(o)
    return a


def towel_stick(name):
    """His towel, held by one end: one wavy cloth. Turn it about y to swing it."""
    g = group(name)
    teal, white = M("Towel teal", (0.0, 0.55, 0.55), 0.85, 0.05), M("Towel stripe", WHITE, 0.85)
    n = 16
    v, f = [], []
    for i in range(n + 1):
        t = i / n
        w = 0.055 + 0.17 * min(1, t * 1.6)
        x, z = 0.07 * math.sin(t * 5.0) * t, 0.03 - 0.95 * t
        v += [(x - w / 2, 0.035 * math.sin(t * 9), z), (x, -0.035 * math.sin(t * 9 + 1), z), (x + w / 2, 0.035 * math.sin(t * 9 + 2), z)]
    for i in range(n):
        for j in range(2):
            f.append((i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(name + " cloth", me)
    bpy.context.collection.objects.link(o)
    fin(o, name + " cloth", teal, g)
    me.materials.append(white)
    for k, q in enumerate(me.polygons):
        if k // 2 in (12, 14):
            q.material_index = 1
    mod = o.modifiers.new("t", "SOLIDIFY")
    mod.thickness, mod.offset = 0.03, 0
    return g


def S5_samosa():
    END, CUT = 100, 44
    begin(END)
    street()
    a = group("SHOTA")
    auto = bare_auto((-1.15, -1.0, 0), 90, 1.55)
    auto.root.parent = a
    seat_top = 0.78 * 1.55
    tray = group("TRAY", (-0.82, -1.62, seat_top), a)
    cyl("Plate", (0, 0, 0.02), 0.36, 0.04, M("Steel", (0.8, 0.82, 0.88), 0.2), tray, bev=0.01)
    box("Seat board", (-0.35, 0.12, -0.05), (1.45, 0.80, 0.12), M("Seat red", (0.55, 0.03, 0.03), 0.4, coat=0.3), tray, bev=0.04)
    samosa((0.0, 0, 0.04), 0.72, par=tray)
    lead = crow((-1.55, -1.70, seat_top + 0.02), rz=68, s=0.92, face="angry", leader=True, look=(0.2, -0.2))
    lead.root.parent = a
    d = add("driver_v2", loc=(0.92, -2.05, 0), rot=(0, 0, -18), scale=1.3, parent=a)
    driver_expression(d, "panic", look=(-0.45, -0.05))
    drop_towel(d)
    bpy.context.view_layer.update()
    chest = d["DRIVER_root"]
    # the towel swings from his screen-left hand, well short of the bird
    tw = towel_stick("SWING")
    tw.parent = a
    hands = ((1, (0.38, -2.30, 2.05), 148), (9, (0.60, -2.25, 2.55), 168), (13, (0.55, -2.45, 2.15), 110), (16, (0.38, -2.60, 1.68), 52), (20, (0.62, -2.40, 2.40), 150), (24, (0.40, -2.55, 1.70), 55),
             (30, (0.50, -2.35, 2.05), 110), (38, (0.45, -2.30, 2.0), 40), (END, (0.45, -2.30, 2.0), 30))
    for f, p, ang in hands:
        driver_hands(d, tuple(local(chest, p)), None, f)
    driver_hands(d, None, tuple(local(chest, (1.55, -2.25, 1.55))), 1)
    for f, x, y in ((1, 0, 0), (11, -10, 8), (16, 14, -10), (20, -8, 6), (24, 12, -8), (30, 0, -6), (CUT, -6, 0), (END, -6, 0)):
        key(d.root, f, rot=(R(x * 0.4), R(y * 0.6), R(-18)))
    for f, p, ang in hands:
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        el = d["Driver_elbow_L_pivot"]
        key(tw, f, tuple(el.matrix_world @ Vector((0, 0, 0.225))), (0, R(ang), 0))
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    # the crow: beak in the samosa, then up and away, looking back
    h = lead["CROW_head_pivot"]
    for f, x, z in ((1, 30, 8), (4, 40, 8), (7, 28, 8), (10, 40, 8), (12, 30, 8), (15, -8, -30), (18, -6, -30), (25, 0, -92), (END, 4, -82)):
        rx(h, f, x, 0, z)
    r0 = Vector((-1.55, -1.70, seat_top + 0.02))
    for f, p, ang in ((1, r0, (0, 0, 68)), (17, r0, (0, 0, 68)), (20, r0 + Vector((0.0, -0.15, -0.06)), (10, 0, 62)), (26, Vector((-1.45, -2.5, 2.35)), (0, 14, 45)),
                      (34, Vector((-1.25, -2.8, 3.35)), (0, 18, 30)), (43, Vector((-0.95, -3.0, 3.95)), (0, 8, 28)), (END, Vector((-0.9, -3.0, 4.1)), (0, 8, 28))):
        key(lead.root, f, tuple(p), [R(v) for v in ang])
    wings(lead, REST, frame=16, tips=(TIP0, TIP0))
    for f in range(20, END + 1, 5):
        up = (f // 5) % 2
        wings(lead, (0, 130, 0) if up else (0, 62, 0), frame=f, tips=(TIP0, TIP0))
    crow_face(lead, 15, "scream", (0, 0))
    crow_face(lead, 24, "angry", (-0.2, 0))
    driver_face(d, 24, "panic", (-0.3, 0.3))
    driver_face(d, 36, "shock", (0, 0))
    vis(a, 1, CUT)

    # ---- the poster goes up
    b = group("SHOTB")
    brick_wall("POSTERWALL", -3.4, 3.4, -2.6, 5.8, depth=0.3, cap=False, par=b, seed=9)
    box("Foot path", (0, -3.4, 0.08), (7, 1.6, 0.16), M("Footpath", (0.30, 0.27, 0.24), 0.9), b, bev=0.04)
    FY = -2.77  # face of the bricks
    post = group("POSTER", (-0.42, FY - 0.05, 2.28), b)
    PW, PH = 1.56, 2.09
    picture("Poster", HERE / "ui" / "wanted.png", PW, PH, (0, 0, 0), post, curl=0.10, emit=0.18)
    iron = M("Nail", (0.55, 0.57, 0.62), 0.2, coat=0.6)
    for i, x in enumerate((-PW / 2 + 0.09, PW / 2 - 0.09)):
        nail = group(f"NAIL{i}", (x, -0.07, PH / 2 - 0.07), post)
        cyl("Nail shaft", (0, 0.05, 0), 0.016, 0.10, iron, nail, rot=(R(90), 0, 0), bev=0.003)
        ball("Nail head", (0, -0.005, 0), (0.052, 0.024, 0.052), iron, nail, seg=16)
        vis(nail, 54 + i * 3)
        for f, y in ((53 + i * 3, -0.25), (56 + i * 3, -0.05), (58 + i * 3, -0.07)):
            key(nail, f, (x, y, PH / 2 - 0.07))
    for f, x, y, z, s, ang in ((CUT, 0.20, -0.65, 2.05, 0.62, 16), (48, -0.15, -0.55, 2.35, 0.8, 10), (52, -0.42, -0.05, 2.28, 1.0, -2), (54, -0.42, -0.05, 2.28, 1.05, 0), (58, -0.42, -0.05, 2.28, 1.0, 0)):
        key(post, f, (x, FY + y, z), (0, R(ang), 0), s)
    ledge = group("LEDGE", (0.93, FY - 0.28, 1.12), b)
    box("Ledge stone", (0, 0, -0.08), (0.95, 0.62, 0.16), M("Coping", (0.82, 0.76, 0.66), 0.8), ledge, bev=0.04)
    for x in (-0.3, 0.3):
        box("Bracket", (x, 0.14, -0.26), (0.14, 0.30, 0.22), M("Coping", (0.82, 0.76, 0.66), 0.8), ledge, bev=0.035)
    who = crow((0.98, FY - 0.36, 1.12), rz=-52, s=1.0, face="angry", leader=True, look=(0, 0))
    who.root.parent = b
    # the slap: wing back, then flat on the edge of the paper, then down again
    for f, l in ((CUT, (-20, 40, 30)), (48, (-40, 100, 20)), (52, (-52, 62, -10)), (57, (-52, 62, -10)), (64, REST), (END, REST)):
        wings(who, l, (REST[0], -REST[1], -REST[2]), frame=f)
    for f, z in ((CUT, -52), (56, -52), (68, -6), (END, -6)):
        key(who.root, f, rot=(0, 0, R(z)))
    wh = who["CROW_head_pivot"]
    for f, x, z in ((CUT, 0, -10), (56, 0, -10), (64, -4, 6), (70, 10, 3), (END, 10, 3)):
        rx(wh, f, x, 0, z)
    vis(b, CUT)
    cam0 = ((0.0, -12.6, 3.0), (-0.20, -1.5, 1.85))
    cam1 = ((0.1, -12.1, 2.95), (-0.18, -1.5, 1.85))
    c, t = view((1, *cam0), (CUT - 1, *cam1), (CUT, (0.0, FY - 8.3, 1.95), (0.02, FY, 1.75)), (92, (0.0, FY - 7.75, 1.92), (0.02, FY, 1.73)), (END, (0.0, FY - 7.7, 1.92), (0.02, FY, 1.73)), lens=50)


def drop_towel(d):
    for o in [o for o in d.parts if base(o.name).startswith("Towel")]:
        d.parts.remove(o)
        bpy.data.objects.remove(o)


def shadow_shape(name):
    """A flying crow's shadow: a soft dark see-through shape."""
    m = bpy.data.materials.get("Shadow")
    if not m:
        m = mat("Shadow", (0.0, 0.0, 0.01), 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.58
        m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
        m.blend_method = "BLEND"
    g = group(name)
    half = [(0, 0.78), (0.11, 0.70), (0.16, 0.50), (0.13, 0.34), (0.55, 0.50), (1.05, 0.66), (1.60, 0.62), (2.05, 0.40), (1.62, 0.38), (1.90, 0.18), (1.45, 0.20), (1.62, -0.02), (1.12, 0.06), (1.18, -0.14), (0.70, -0.04), (0.20, -0.20),
            (0.18, -0.42), (0.38, -0.80), (0.13, -0.70), (0, -0.86)]
    pts = half + [(-x, z) for x, z in reversed(half[1:-1])]
    flat_mesh(name + " shape", pts, m, g)
    return g


def S6_three_years():
    END = 135
    begin(END)
    street()
    door_x = 1.75
    d = add("driver_v2", loc=(door_x, 2.45, 0.12), scale=1.15)
    driver_expression(d, "happy", look=(0, 0.1))
    bpy.context.view_layer.update()
    chest = d["DRIVER_root"]

    def arms(f, l, r):
        base_ = Vector((door_x, 2.45, 0.12))
        driver_hands(d, tuple(local(chest, base_ + Vector(l))), tuple(local(chest, base_ + Vector(r))), f)

    down_l, down_r = (-0.52, -0.1, 0.86), (0.52, -0.1, 0.86)
    arms(1, down_l, down_r)
    arms(24, down_l, down_r)
    arms(31, (-0.66, -0.15, 2.28), (0.66, -0.15, 2.28))
    arms(44, (-0.72, -0.15, 2.36), (0.72, -0.15, 2.36))
    arms(52, down_l, down_r)
    arms(END, down_l, down_r)
    # he steps out of the door
    for f, y, z in ((18, 3.0, 0.12), (21, 2.75, 0.22), (24, 2.45, 0.12), (END, 2.45, 0.12)):
        key(d.root, f, (door_x, y, z))
    for f, x in ((24, 0), (33, -7), (44, -7), (50, 0)):
        rx(d.root, f, x, 0, 0)
    h = d["DRIVER_head_pivot"]
    for f, x, z in ((1, 0, 0), (26, -10, 8), (42, -12, -8), (50, 0, 0), (56, -16, 0), (66, -6, -26), (74, -8, 26), (81, -16, 0), (END, -16, 0)):
        rx(h, f, x, 0, z)
    driver_face(d, 52, "tired", (0, 0.4))
    driver_face(d, 66, "shock", (-0.5, 0.3))
    driver_face(d, 74, "shock", (0.5, 0.3))
    driver_face(d, 82, "panic", (0, 0.2))
    # two shadows slide over him
    for i, (f0, q) in enumerate(((48, -1), (64, 1))):
        sh = shadow_shape(f"SHADOW{i}")
        sh.scale = (0.72,) * 3
        vis(sh, f0, f0 + 16)
        for f, x, z in ((f0, q * 3.8, 4.6), (f0 + 8, 0.1 * q, 1.75), (f0 + 17, -q * 3.4, 0.4)):
            key(sh, f, (door_x + x, 1.55 - i * 0.05, z), (0, R(q * 16), 0))
    # the wall, the wire, the auto, the tank
    wall = group("WALL", (-3.3, 1.7, 0))
    box("Boundary", (0, 0, 0.55), (2.3, 0.34, 1.1), M("Wall brick", (0.62, 0.20, 0.10), 0.9), wall, bev=0.03)
    box("Boundary cap", (0, 0, 1.15), (2.42, 0.44, 0.10), M("Wall cap", (0.93, 0.90, 0.84), 0.8), wall, bev=0.02)
    for z in (0.3, 0.58, 0.86):
        box("Mortar", (0, -0.175, z), (2.3, 0.012, 0.025), M("Wall cap", (0.93, 0.90, 0.84), 0.8), wall, bev=0)
    auto = bare_auto((3.6, 0.2, 0), -62, 1.05)
    wire = M("Wire", (0.012, 0.012, 0.016), 0.4)
    wz = 4.0
    tube("Wire", [(-9, 2.3, wz + 0.30), (-3, 2.3, wz + 0.02), (0, 2.3, wz), (3, 2.3, wz + 0.02), (9, 2.3, wz + 0.30)], 0.028, wire)
    for x in (-4.6, 4.6):
        cyl("Pole", (x, 2.35, 2.7), 0.08, 5.4, M("Pole", (0.25, 0.22, 0.2), 0.8), bev=0.01)
    perches = [  # place, turn he starts with, size
        ((-1.75, 2.28, wz - 0.02), 70, 0.80), ((-0.60, 2.28, wz - 0.02), -55, 0.82), ((0.65, 2.28, wz - 0.02), 60, 0.78), ((1.85, 2.28, wz - 0.01), -70, 0.80),
        ((-3.85, 1.7, 1.2), 75, 0.92), ((-2.75, 1.7, 1.2), -40, 0.92),
        ((3.30, 0.25, 1.95), 70, 0.80),
        ((-1.95, 8.9, 7.80), -60, 1.25),
        ((-2.45, 3.2, 6.2), 60, 1.0), ((0.55, 3.2, 6.2), -65, 1.0), ((2.05, 3.2, 6.2), 55, 1.0),
    ]
    random.seed(12)
    for i, (p, rz, s) in enumerate(perches):
        leader = i == 4
        c = crow(p, rz=rz, s=s, face="cool" if i % 3 else "angry", leader=leader)
        toward = math.degrees(math.atan2(door_x - p[0], -(2.45 - p[1])))
        toward = math.degrees(math.atan2(door_x - p[0], 4.0 + max(0, p[1] - 2.3)))
        hh = c["CROW_head_pivot"]
        start_z = random.uniform(-15, 15)
        end_z = toward - rz
        end_z = max(-80, min(80, end_z))
        for f, x, z in ((1, 0, start_z), (79, 0, start_z), (83, 16, end_z * 1.08), (87, 14, end_z), (END, 14, end_z)):
            rx(hh, f, x, 0, z)
        for f, a in ((1, rz), (80, rz), (88, rz * 0.45 + toward * 0.55)):
            key(c.root, f, rot=(0, 0, R(a)))
        crow_face(c, 82, "angry", (0, -0.25))
        # they arrive one by one, after the shadows
        if p[2] > 1.3:
            vis(c.root, 56 + (i * 3) % 17)
        else:
            vis(c.root, 58 + i)
    # the card
    X = 60.0
    card = group("CARD", (X, 0, 30))
    plate("Card back", (0, 0.2, 0), 12, 20, (0.012, 0.012, 0.02), card, t=0.1, bev=0)
    for dz in (1.0, -0.9):
        plate("Card line", (0, 0, dz), 2.3, 0.06, GOLD, card, emit=0.8)
    word("Card a", "3 SAAL", (0, -0.1, 0.42), 0.72, CREAM, card, emit=0.55)
    word("Card b", "BAAD", (0, -0.1, -0.35), 0.72, GOLD, card, emit=0.55)
    vis(card, 1, 19)
    close = ((door_x - 0.35, -6.6, 2.35), (door_x, 2.45, 1.45))
    close2 = ((door_x - 0.25, -6.3, 2.30), (door_x, 2.45, 1.45))
    wide = ((0.45, -21.0, 4.0), (0.0, 2.4, 2.45))
    wide2 = ((0.25, -21.8, 4.1), (0.0, 2.4, 2.45))
    c, t = view((1, (X, -8.6, 29.85), (X, 0, 29.85)), (17, (X, -8.1, 29.85), (X, 0, 29.85)), (18, *close), (52, *close2), (78, *wide), (105, *wide2), (END, (0.2, -22.0, 4.1), (0.0, 2.4, 2.45)), lens=50)


# ====================================================================================================
# the night: S7 to S10
# ====================================================================================================
def glow_mat(name, c, alpha, emit):
    m = bpy.data.materials.get(name)
    if not m:
        m = mat(name, c, 1, emit=emit)
        I = m.node_tree.nodes["Principled BSDF"].inputs
        I["Alpha"].default_value = alpha
        I["Specular IOR Level"].default_value = 0
        m.blend_method = "BLEND"
    return m


def cone(name, top, bottom, r0, r1, m):
    """An open cone of light from top to bottom."""
    n = 28
    v = [(top[0] + r0 * math.cos(i * math.tau / n), top[1] + r0 * math.sin(i * math.tau / n), top[2]) for i in range(n)]
    v += [(bottom[0] + r1 * math.cos(i * math.tau / n), bottom[1] + r1 * math.sin(i * math.tau / n), bottom[2]) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return fin(o, name, m)


BEAMS = (((1.0, 0.10, 0.45), -2.6, -1.3), ((1.0, 0.72, 0.05), 0.4, 0.0), ((0.05, 0.70, 1.0), 2.7, 1.4))


def stage(at=(1, 1, 1), backdrop=True):
    """The night street with a low qawwali stage in it. `at`: the frames the three spotlights come on."""
    street(night=True)
    if backdrop:
        drape = group("DRAPE", (0, 1.75, 0))
        a, b = M("Drape a", (0.36, 0.012, 0.13), 0.7, 0.16), M("Drape b", (0.19, 0.008, 0.19), 0.7, 0.14)
        for i in range(-11, 12):
            cyl("Fold", (i * 0.29, 0.10 * (i % 2), 1.65), 0.17, 3.3, a if i % 2 else b, drape, bev=0.02)
        tube("Rail", [(-3.3, -0.1, 3.34), (0, -0.14, 3.34), (3.3, -0.1, 3.34)], 0.06, M("Rail", (0.85, 0.55, 0.05), 0.25), drape)
        cols = ((1, 0.8, 0.1), (1, 0.15, 0.1), (0.1, 0.9, 0.3), (0.15, 0.6, 1))
        for i in range(-11, 12):
            x = i * 0.28
            ball("Bulb", (x, -0.16, 3.22 - 0.16 * abs(math.sin(i * 0.8))), 0.055, M(f"Bulb{i % 4}", cols[i % 4], 0.3, 2.5), drape, seg=10)
    # the dari, and a low platform for the back row
    mat_ = group("DARI", (0, -0.1, 0))
    cols = ((0.62, 0.02, 0.03), (0.95, 0.60, 0.03), (0.02, 0.28, 0.34), (0.95, 0.90, 0.75))
    for i in range(14):
        box("Stripe", (0, -1.6 + i * 0.23, 0.02), (6.0, 0.23, 0.05), M(f"Dari{i % 4}", cols[i % 4], 0.9, 0.03), mat_, bev=0)
    box("Riser", (0, 1.0, 0.30), (5.4, 0.85, 0.56), M("Riser", (0.30, 0.02, 0.06), 0.8), mat_, bev=0.04)
    box("Riser trim", (0, 0.565, 0.52), (5.42, 0.03, 0.09), M("Rail", (0.85, 0.55, 0.05), 0.25), mat_, bev=0.005)
    for i, ((c, top, floor), f) in enumerate(zip(BEAMS, at)):
        beam = cone(f"BEAM{i}", (top * 1.2, 1.5, 7.6), (floor * 1.15, 1.52, 0.06), 0.10, 0.55, glow_mat(f"Beam{i}", c, 0.075, 1.1))
        pool = flat_mesh(f"POOL{i}", [(0, 0)] * 0 or [(math.cos(k * math.tau / 30) * 0.95, math.sin(k * math.tau / 30) * 0.5) for k in range(30)], glow_mat(f"Pool{i}", c, 0.34, 1.0))
        for v in pool.data.vertices:
            v.co = (v.co.x, v.co.z, 0)
        pool.location = (floor * 1.1, -0.45, 0.065 + i * 0.002)
        lamp = group(f"LAMP{i}", (top * 1.05, 1.5, 5.9))
        cyl("Can", (0, 0, 0), 0.16, 0.30, M("Can", (0.02, 0.02, 0.03), 0.3), lamp, rot=(0, R(-top * 9), 0))
        ball("Lens glow", (0, 0, -0.17), (0.13, 0.13, 0.05), M(f"Lens{i}", c, 0.3, 4), lamp, seg=14)
        for o in (beam, pool, lamp):
            vis(o, f)


def harmonium(loc, s=1.0, f1=75):
    """A small reed organ: wooden body, pleated bellows behind, keys on top facing the camera. Returns the bellows."""
    r = group("HARMONIUM", loc)
    r.scale = (s,) * 3
    wood, dark = M("Harm wood", (0.42, 0.12, 0.025), 0.3, coat=0.7), M("Harm dark", (0.16, 0.035, 0.01), 0.35, coat=0.5)
    brass = M("Rail", (0.85, 0.55, 0.05), 0.25)
    box("Harm body", (0, 0, 0.22), (1.30, 0.55, 0.36), wood, r, bev=0.04)
    box("Harm base", (0, 0, 0.04), (1.40, 0.62, 0.08), dark, r, bev=0.02)
    for x in (-0.36, 0.36):
        box("Harm panel", (x, -0.285, 0.23), (0.52, 0.02, 0.23), dark, r, bev=0.008)
        for k in range(5):
            box("Harm fret", (x - 0.18 + k * 0.09, -0.30, 0.23), (0.028, 0.012, 0.18), brass, r, bev=0.004)
    box("Key bed", (0, -0.08, 0.42), (1.18, 0.34, 0.05), dark, r, (R(10), 0, 0), bev=0.008)
    for k in range(15):
        box("White key", (-0.53 + k * 0.0757, -0.10, 0.455), (0.064, 0.30, 0.035), M("Key white", (0.95, 0.93, 0.85), 0.25), r, (R(10), 0, 0), bev=0.006)
        if k % 7 not in (2, 6) and k < 14:
            box("Black key", (-0.492 + k * 0.0757, -0.045, 0.49), (0.038, 0.18, 0.04), M("Key black", (0.01, 0.01, 0.012), 0.2), r, (R(10), 0, 0), bev=0.006)
    for x in (-0.57, 0.57):
        ball("Knob", (x, -0.31, 0.37), 0.033, brass, r, seg=10)
    bel = group("BELLOWS", (0, 0.24, 0.42), r)
    for k in range(4):
        box("Pleat", (0, 0.02 + (k % 2) * 0.03, 0.035 + k * 0.05), (1.14, 0.09 + (k % 2) * 0.05, 0.05), M("Bellow", (0.02, 0.10, 0.20), 0.6) if k % 2 == 0 else M("Bellow b", (0.60, 0.04, 0.04), 0.6), bel, bev=0.012)
    box("Bellow top", (0, 0.03, 0.24), (1.20, 0.16, 0.045), wood, bel, bev=0.012)
    return bel


def tabla(loc, s=1.0):
    r = group("TABLA", loc)
    r.scale = (s,) * 3
    for x, rad, h, col in ((-0.27, 0.23, 0.38, (0.75, 0.55, 0.12)), (0.27, 0.19, 0.46, (0.45, 0.14, 0.03))):
        cyl("Drum", (x, 0, h / 2), rad * 0.85, h, M("Drum %s" % x, col, 0.3, coat=0.5), r, bev=0.05, r2=rad)
        cyl("Head", (x, 0, h + 0.015), rad, 0.035, M("Skin", (0.93, 0.85, 0.68), 0.6), r, bev=0.008)
        cyl("Spot", (x, 0, h + 0.036), rad * 0.45, 0.008, M("Skin spot", (0.02, 0.015, 0.012), 0.5), r, bev=0)
        tor("Ring", (x, 0, h - 0.02), rad * 1.0, 0.018, M("Strap", INK, 0.5), r)
        tor("Cushion", (x, 0, 0.03), rad * 0.95, 0.055, M("Cushion", (0.02, 0.25, 0.30), 0.8), r)
    return r


def leader_crow(loc, rz=0, s=1.0, face="angry", look=(0, 0)):
    return crow(loc, rz=rz, s=s, face=face, leader=True, look=look)


def S7_kauwali():
    END = 90
    begin(END)
    stage(at=(2, 6, 10))
    harmonium((0.0, -1.38, 0.05), 0.98)
    tabla((1.50, -0.90, 0.05), 0.92)
    cyl("Gaddi", (0, -0.42, 0.14), 0.62, 0.24, M("Gaddi", (0.02, 0.30, 0.36), 0.85), bev=0.09)
    lead = leader_crow((0.0, -0.55, 0.26), rz=0, s=1.18, face="angry", look=(0, -0.1))
    wings(lead, (-55, 10, -5), (-55, -10, 5), frame=1, tips=((-20, 0, 0), (-20, 0, 0)))
    wings(lead, (-55, 10, -5), (-55, -10, 5), frame=9, tips=((-20, 0, 0), (-20, 0, 0)))
    wings(lead, (16, 45, 40), (-70, -40, -15), frame=12, tips=(TIP0, (-30, 0, 0)))
    wings(lead, (10, 62, 45), (-118, 0, 78), frame=16, tips=(TIP0, TIP0))
    wings(lead, (14, 56, 42), (-112, 0, 70), frame=20, tips=(TIP0, TIP0))
    for f in range(30, END + 1, 9):
        a = 1 if (f // 9) % 2 else -1
        wings(lead, (14, 56 + 5 * a, 42), (-112 + 5 * a, 0, 70), frame=f, tips=(TIP0, TIP0))
    for f, z in ((1, 0), (10, 0), (15, -18), (END, -14)):
        rx(lead.root, f, 0, 0, z)
    crow_face(lead, 13, "scream", (0.1, 0))
    h = lead["CROW_head_pivot"]
    for f, x, y in ((1, 8, 0), (10, 8, 0), (15, -16, -8), (26, -10, 6), (36, -18, -9), (48, -10, 8), (58, -18, -9), (70, -10, 6), (END, -14, 0)):
        rx(h, f, x, y, 8)
    # the party, two rows
    party = [  # place, turn, size, glasses
        ((-1.25, -0.50, 0.03), 16, 0.92, True), ((1.22, -0.30, 0.03), -18, 0.90, False),
        ((-2.30, -0.15, 0.03), 24, 0.92, False), ((2.35, -0.05, 0.03), -24, 0.92, True),
        ((-1.72, 0.90, 0.58), 14, 0.88, False), ((-0.62, 0.95, 0.60), 6, 0.90, True), ((0.60, 0.95, 0.60), -6, 0.90, False), ((1.72, 0.90, 0.58), -14, 0.88, True),
    ]
    for i, (p, rz, s, glasses) in enumerate(party):
        c = crow((p[0], p[1], p[2] - 0.08), rz=rz, s=s, face="cool" if glasses else "angry")
        if glasses:
            shades(c)
        wings(c, (-62, 8, 20), frame=1, tips=(TIP0, TIP0))
        for f in range(4, END, 12):
            wings(c, (-62, 0, 34), frame=f + (i % 2) * 2, tips=((0, 30, 0), (0, -30, 0)))
            wings(c, (-62, 0, 6), (-62, 0, -6), frame=f + 7 + (i % 2) * 2, tips=((0, -42, 0), (0, 42, 0)))
        hh = c["CROW_head_pivot"]
        for f in range(1, END + 1, 11):
            rx(hh, f, -4, 11 * math.sin(f * 0.14 + i), -rz * 0.4)
        bob(c.root, 1, END, i * 1.9, up=0.06, step=6)
    for i, x in enumerate((-3.0, -2.85, 2.9, 3.1)):
        o = put(copies({"c": ("angry", (-50, 20, 20), (0, 0, 0))}, ratio=0.2)["c"], (x, 0.9 if i % 2 else 0.4, 0.55 if i % 2 else 0.0), rz=-x * 7, s=0.85)
        bob(o, 1, END, i, up=0.08, step=6)
    sg = group("BIGSIGN", (0, -0.6, 3.92))
    plate("Big rim", (0, 0.07, 0), 3.14, 0.90, GOLD, sg, bev=0.14)
    plate("Big face", (0, 0.02, 0), 2.94, 0.70, (0.03, 0.005, 0.09), sg, t=0.09, bev=0.10)
    word("Kauwali shadow", "KAUWA-LI", (0.025, -0.06, -0.025), 0.56, (0.75, 0.02, 0.25), sg, ex=0.02, bev=0.012, emit=0.5)
    word("Kauwali", "KAUWA-LI", (0, -0.12, 0), 0.56, (1, 0.82, 0.05), sg, ex=0.05, bev=0.014, emit=1.0)
    for i in range(14):
        x = -1.44 + i * 0.2215
        for z in (-0.40, 0.40):
            ball("Marquee bulb", (x, -0.03, z), 0.043, M("Marquee", (1, 0.95, 0.7), 0.3, 3.0), sg, seg=10)
    vis(sg, 3)
    for f, s in ((3, 1.7), (7, 0.94), (10, 1.04), (13, 1.0), (30, 1.0), (34, 1.06), (38, 1.0), (54, 1.06), (58, 1.0)):
        key(sg, f, sc=s)
    view((1, (-0.3, -12.4, 2.4), (0, 0, 1.45)), (13, (-0.1, -11.4, 2.3), (0, 0, 1.45)), (36, (0.05, -10.9, 2.2), (0.02, 0, 1.42)), (37, (0.15, -7.4, 1.95), (0.02, 0, 1.02)), (END, (0.3, -6.3, 1.85), (0.02, 0, 1.02)), lens=50)


def S8_claps():
    END = 75
    begin(END)
    stage(backdrop=True)
    d = add("driver_v2", loc=(0, 0.3, 0.04), scale=1.15)
    driver_expression(d, "panic", look=(-0.4, 0))
    bpy.context.view_layer.update()
    chest = d["DRIVER_root"]
    # his fists under his chin
    driver_hands(d, tuple(local(chest, (-0.17, -0.12, 1.30))), tuple(local(chest, (0.17, -0.12, 1.30))))
    driver_face(d, 26, "panic", (0.45, 0.05))
    driver_face(d, 51, "shock", (0, -0.1))
    h = d["DRIVER_head_pivot"]
    for f, x, z in ((1, 0, -10), (4, -8, -10), (22, -4, -4), (28, -10, 16), (47, -6, 8), (54, -12, 0), (END, -12, 0)):
        rx(h, f, x, 0, z)
    for f in range(1, END + 1, 3):
        key(d.root, f, (0.012 * (1 if f % 2 else -1), 0.3, 0.04))
    bpy.context.view_layer.update()
    for k, (dx, f0) in enumerate(((-0.26, 4), (0.27, 24), (0.23, 48), (-0.22, 56))):
        o = sweat((dx, 0.0, 2.06), ((f0, 0), (min(END, f0 + 22), 0.36)), s=1.1)
        vis(o, f0)
    for side, q in (("L", -1), ("R", 1)):
        cyl("Stool", (q * 1.2, -0.2, 0.22), 0.5, 0.40, M("Gaddi", (0.02, 0.30, 0.36), 0.85), bev=0.09)
    xs = (1.62, 1.36, 1.18, 1.04)
    near = [(q, leader) for q, leader in ((-1, False), (1, True))]
    for i, (q, leader) in enumerate(near):
        c = crow((q * xs[0], -0.25, 0.40), rz=-q * 40, s=0.98, face="scream" if leader else "angry", leader=leader, look=(-q * 0.15, 0))
        bpy.context.view_layer.update()
        body = c["CROW_body_pivot"]
        # open, then clap on the beat; closer and lower each time
        beats = (1, 26, 51)
        for n, b in enumerate(beats):
            x0 = xs[n]
            x1 = xs[n + 1]
            key(c.root, max(1, b - 8), (q * x0, -0.25, 0.40))
            key(c.root, b + 2, (q * x1, -0.25, 0.40))
            rx(body, max(1, b - 8), 4 + n * 4, 0, 0)
            rx(body, b + 1, 14 + n * 6, 0, 0)
            if b > 8:
                wings(c, (-55, 62, 12), (-55, -62, -12), frame=b - 8, tips=((0, 10, 0), (0, -10, 0)))
            wings(c, (-62, 0, 6), (-62, 0, -6), frame=b, tips=((0, -42, 0), (0, 42, 0)))
            wings(c, (-62, 0, 6), (-62, 0, -6), frame=b + 6, tips=((0, -42, 0), (0, 42, 0)))
        wings(c, (-55, 62, 12), (-55, -62, -12), frame=END, tips=((0, 10, 0), (0, -10, 0)))
        rx(c["CROW_head_pivot"], 1, -6, q * 8, q * 6)
        crow_face(c, 51, "scream", (-q * 0.2, 0))
    # the rows behind lean in with them
    lite = copies({"open": ("angry", (-55, 55, 15), (0, 0, 0)), "clap": ("scream", (-62, 0, 6), (0, -40, 0))}, ratio=0.22)
    for i, (x, y, z) in enumerate(((-2.7, 0.3, 0.0), (2.7, 0.3, 0.0), (-1.75, 0.95, 0.58), (-0.72, 1.0, 0.60), (0.72, 1.0, 0.60), (1.75, 0.95, 0.58), (-2.8, 0.9, 0.58), (2.8, 0.9, 0.58))):
        for pose, on in (("open", ((1, False), (26 - 3, True), (26, False), (51 - 3, True), (51, False))), ("clap", ((1, True), (8, False), (26, True), (33, False), (51, True), (58, False)))):
            o = put(lite[pose], (x, y, z), rz=-x * 16, s=0.9)
            if pose == "open":
                hide(o, 1, True)
                for f, v in ((8, False), (26, True), (33, False), (51, True), (58, False)):
                    hide(o, f, v)
            else:
                for f, v in ((1, False), (8, True), (26, False), (33, True), (51, False), (58, True)):
                    hide(o, f, v)
            for n, b in enumerate((1, 26, 51)):
                k = 0.93 - 0.07 * (n + 1)
                key(o, max(1, b - 6), (x * (0.93 - 0.07 * n), y, z), (R(4), 0, R(-x * 16)))
                key(o, b + 2, (x * k, y, z), (R(14), 0, R(-x * 16)))
    t = 1.08
    view((1, (0, -10.6, 1.9), (0, 0.3, 1.20)), (25, (0, -10.2, 1.88), (0, 0.3, 1.20)), (26, (0, -8.2, 1.82), (0, 0.3, 1.14)), (50, (0, -7.9, 1.8), (0, 0.3, 1.14)),
         (51, (0, -6.2, 1.74), (0, 0.3, 1.20)), (END, (0, -5.8, 1.72), (0, 0.3, 1.22)), lens=50)


def S9_aap_kaun():
    END = 125
    begin(END)
    stage(backdrop=True)
    # Guttu, front row, having a lovely time, his tiffin shut by his feet
    gx, gy = 0.50, -0.45
    rig, g = make_guttu((gx, gy, 0.07), 0.70, mood="smug")
    tif = g["DABBA_sponsor_slot"]
    tif.location, tif.scale = (0.90 - gx, -1.35 - gy, 0.0), (0.52,) * 3
    head, wr, wl = g["Head_pivot"], g["Wing_R_pivot"], g["Wing_L_pivot"]
    h0 = tuple(head.rotation_euler)
    for f in (1, END):
        key(wr, f, rot=(R(10), R(-146), 0))
        key(wl, f, rot=(R(10), R(146), 0))
    # he sways to the music, then slowly turns: aap kaun?
    for f, hy, hz in ((1, 8, 8), (11, -8, -4), (21, 8, 8), (31, -8, -4), (41, 8, 6), (50, 0, 0), (60, 0, 0), (68, -6, -48), (END, -6, -48)):
        key(head, f, rot=(h0[0], h0[1] + R(hy), h0[2] + R(hz)))
    for f, a in ((1, 3), (11, -3), (21, 3), (31, -3), (41, 3), (50, 0), (END, 0)):
        key(rig, f, (gx, gy, 0.07), (0, R(a), 0))

    # the driver, standing apart, hands joined, begging
    ds = 1.14
    dx, dy = -1.20, -0.55
    d = add("driver_v2", loc=(dx, dy, 0.07), rot=(0, 0, 44), scale=ds)
    driver_expression(d, "panic", look=(0.35, 0.05))
    d.root.rotation_euler = (R(9), 0, R(44))
    for f in (1, END):
        driver_hands(d, (-0.045, -0.31, 0.30), (0.045, -0.31, 0.30), f)
    for f in range(1, END + 1, 3):
        a = 1 if (f // 3) % 2 else -1
        key(d.root, f, (dx + 0.014 * a, dy, 0.07), (R(9 + (4 if 4 < f < 46 else 0)), R(1.2 * a), R(44)))
    dh = d["DRIVER_head_pivot"]
    for f, x, z in ((1, 4, -6), (6, -6, 4), (24, -10, -6), (32, -4, 8), (58, -6, 4), (68, 0, 4), (END, 0, 4)):
        rx(dh, f, x, 0, z)
    driver_face(d, 70, "shock", (0.3, 0.0))
    sweat((dx - 0.38, dy - 0.40, 2.02), ((2, 0), (40, 0.40), (41, 0), (90, 0.40)), s=1.2)
    # the party goes on behind them
    lite = copies({"clap": ("cool", (-62, 0, 14), (0, -40, 0)), "open": ("angry", (-58, 0, 34), (0, 30, 0))}, ratio=0.22)
    for i, (x, y, z) in enumerate(((-2.1, 0.0, 0.0), (2.2, -0.1, 0.0), (-1.75, 0.95, 0.58), (-0.70, 1.0, 0.60), (0.45, 1.0, 0.60), (1.55, 0.95, 0.58), (-2.7, 0.9, 0.58), (2.6, 0.9, 0.58))):
        o = put(lite["clap" if i % 2 else "open"], (x, y, z), rz=-x * 10, s=0.92)
        bob(o, 1, END, i * 1.7, up=0.08, step=6, tilt=7)
    lead = leader_crow((1.85, 0.2, 0.05), rz=-30, s=1.0, face="angry", look=(-0.3, 0))
    wings(lead, (-55, 12, -5), frame=1, tips=((-20, 0, 0), (-20, 0, 0)))
    view((1, (-0.40, -8.6, 2.2), (-0.20, -0.4, 0.95)), (48, (-0.30, -8.2, 2.1), (-0.20, -0.4, 0.95)), (66, (-0.18, -7.7, 2.05), (-0.18, -0.4, 1.0)), (END, (-0.10, -7.4, 2.0), (-0.18, -0.4, 1.0)), lens=50)


def photo_frame():
    """An old faded framed photo of the samosa, with a marigold garland. About 1.5 wide, centre at (0, 0, 0)."""
    r = group("PHOTOG")
    wood = M("Old frame", (0.20, 0.09, 0.025), 0.35, coat=0.6)
    gilt = M("Old gilt", (0.55, 0.37, 0.08), 0.35)
    box("Frame", (0, 0.04, 0), (1.46, 0.09, 1.44), wood, r, bev=0.035)
    box("Gilt", (0, -0.008, 0), (1.30, 0.02, 1.28), gilt, r, bev=0.008)
    paper = M("Old paper", (0.78, 0.63, 0.40), 0.9, 0.12)
    box("Paper", (0, -0.024, 0), (1.22, 0.02, 1.20), paper, r, bev=0)
    box("Snap", (0, -0.038, 0.20), (0.95, 0.012, 0.74), M("Old snap", (0.42, 0.28, 0.13), 0.9, 0.1), r, bev=0)
    random.seed(7)
    stain = M("Stain", (0.55, 0.38, 0.18), 0.9, 0.08)
    for i in range(10):
        ball("Fox spot", (random.uniform(-0.55, 0.55), -0.036, random.choice((-1, 1)) * random.uniform(0.40, 0.56)), (0.018, 0.004, 0.014), stain, r, seg=8)
    # the picture the crow's eye took in S5, now old and faded
    me = bpy.data.meshes.new("Driver photo")
    w2, h2 = 0.445, 0.341
    me.from_pydata([(-w2, 0, -h2), (w2, 0, -h2), (w2, 0, h2), (-w2, 0, h2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[k].uv = c
    snap = bpy.data.objects.new("Driver photo", me)
    bpy.context.collection.objects.link(snap)
    snap.parent, snap.location = r, (0, -0.052, 0.20)
    m = bpy.data.materials.new("Driver photo")
    m.use_nodes = True
    img = m.node_tree.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(HERE / "ui" / "driver_photo.png"))
    img.image.pack()
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.9
    m.node_tree.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.append(m)
    for name, text, z in (("Never", "Kabhi nahi", -0.285), ("Never 2", "bhoolenge", -0.465)):
        word(name, text, (0, -0.075, z), 0.19, (0.10, 0.03, 0.005), r, ex=0.006, bev=0.002, emit=0)
    # the garland
    orange, yellow = M("Genda", (1.0, 0.30, 0.0), 0.7, 0.18), M("Genda y", (1.0, 0.66, 0.0), 0.7, 0.18)
    path = [(-0.72, 0.70), (-0.82, 0.32), (-0.82, -0.12), (-0.72, -0.50), (-0.42, -0.74), (0, -0.82), (0.42, -0.74), (0.72, -0.50), (0.82, -0.12), (0.82, 0.32), (0.72, 0.70)]
    k = 0
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 0.095))
        for i in range(n):
            t = i / n
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            m = orange if k % 3 else yellow
            c = group("Flower", (x, -0.085, z), r)
            ball("Bloom", (0, 0, 0), (0.062, 0.05, 0.062), m, c, seg=10)
            for q in range(6):
                a = q * math.tau / 6 + k
                ball("Petal", (math.cos(a) * 0.04, -0.015, math.sin(a) * 0.04), 0.028, m, c, seg=8)
            k += 1
    return r


def S10_photo():
    END = 105
    begin(END)
    stage(backdrop=True)
    lite = copies({"sad": ("sad", REST, (0, 0, 0))}, ratio=0.22)
    for i, (x, y, z, s) in enumerate(((-1.75, 0.95, 0.58, 0.9), (-0.85, 1.1, 0.60, 0.9), (0.95, 1.1, 0.60, 0.9), (1.75, 0.95, 0.58, 0.9), (-2.3, 0.1, 0.0, 0.92), (2.3, 0.1, 0.0, 0.92))):
        put(lite["sad"], (x, y, z), rz=-x * 15, s=s)
    S = 1.25
    lead = leader_crow((0.0, 1.35, 0.33), s=S, face="sad", look=(0, -0.1))
    # he walks up, one heavy hop at a time
    for f, y, z, a in ((1, 1.35, 0.33, -6), (6, 0.95, 0.58, 0), (9, 0.75, 0.33, 6), (15, 0.35, 0.58, 0), (18, 0.18, 0.33, -5), (21, 0.05, 0.44, 0), (24, 0.0, 0.33, 0), (END, 0.0, 0.33, 0)):
        key(lead.root, f, (0, y, z), (0, R(a), 0))
    photo = photo_frame()
    photo.scale = (1,) * 3
    held = (0.0, -0.98, 0.74)
    for f, p, sc_, a in ((44, (0.55, -0.05, 1.1), 0.14, 60), (48, (0.55, -0.55, 0.8), 0.6, 24), (52, held, 0.80, -3), (56, held, 0.75, 0), (80, (0.0, -0.98, 0.76), 0.75, 0), (END, held, 0.75, 0)):
        key(photo, f, p, (0, R(a), 0), sc_)
    vis(photo, 44)
    # wings: under the feathers, then out with the photo
    L, Rr = REST, (REST[0], -REST[1], -REST[2])
    wings(lead, L, Rr, frame=26, tips=(TIP0, TIP0))
    wings(lead, (16, 40, 34), (-20, 18, -48), frame=33, tips=(TIP0, (-75, 0, 0)))
    wings(lead, (16, 40, 34), (-10, 22, -55), frame=43, tips=(TIP0, (-88, 0, 0)))
    body = lead["CROW_body_pivot"]

    def wing_to(side, world, f, bend):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        tgt = tuple(body.matrix_world.inverted() @ Vector(world))
        reach(lead[f"CROW_wing_{side}_pivot"], lead[f"CROW_wingtip_{side}_pivot"], 0.42, tgt, f, bend)

    grip_l, grip_r = (-0.62, -0.62, 0.86), (0.62, -0.62, 0.86)
    for f in (52, 62, 84, END):
        wing_to("L", grip_l, f, (-1, 0.2, -0.3))
        wing_to("R", grip_r, f, (1, 0.2, -0.3))
    # one tear, one wipe
    for f, tgt in ((68, (0.50, -0.56, 1.66)), (72, (0.30, -0.62, 1.86)), (77, (0.56, -0.60, 1.82))):
        wing_to("R", tgt, f, (1, -0.2, -0.6))
    bpy.context.scene.frame_set(1)
    water = M("Tear", (0.35, 0.75, 1), 0.06, 0.8, coat=1)
    tear = group("TEAR", (0.27, -0.33, 0.27), lead["CROW_head_pivot"])
    ball("Tear drop", (0, 0, 0), (0.05, 0.035, 0.065), water, tear, seg=16)
    cyl("Tear tip", (0, 0, 0.065), 0.04, 0.075, water, tear, bev=0, r2=0.002)
    for f, z, s in ((60, 0.27, 0.2), (65, 0.25, 1.1), (72, 0.16, 1.1), (76, 0.15, 0.001)):
        key(tear, f, (0.27, -0.36, z), sc=s)
    vis(tear, 60, 77)
    h = lead["CROW_head_pivot"]
    for f, x, y in ((1, 0, 0), (26, 6, 0), (36, 12, 14), (52, 18, 0), (62, 21, -4), (72, 12, -10), (80, 20, 0), (85, 20, 0), (89, -8, 0), (END, -6, 0)):
        rx(h, f, x, y, 0)
    crow_face(lead, 86, "angry", (0.0, 0.02))
    cyl("Gaddi", (0, 0.0, 0.18), 0.85, 0.30, M("Gaddi", (0.02, 0.30, 0.36), 0.85), bev=0.05)
    hold = ((0.0, -6.3, 1.62), (0.0, 0, 0.80))
    close = ((0.0, -5.08, 1.50), (0.0, -0.7, 0.90))
    view((1, (-0.2, -8.2, 1.95), (0.0, 0, 0.80)), (26, (-0.05, -7.2, 1.75), (0.0, 0, 0.80)), (52, (0.0, -6.5, 1.65), (0.0, 0, 0.80)), (87, *hold),
         (92, *close), (END, (0.0, -5.0, 1.50), (0.0, -0.7, 0.90)), lens=50)


SHOTS = [f for n, f in list(globals().items()) if n[0] == "S" and n[1:2].isdigit()]
if __name__ == "__main__":
    for f in SHOTS:
        if len(sys.argv) < 2 or f.__name__.split("_")[0] in sys.argv[1:]:
            f()
            save(HERE, f.__name__)
