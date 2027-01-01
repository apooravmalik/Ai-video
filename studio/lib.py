"""What an episode uses: load finished models from library/ and animate them.

from lib import *
begin(90)                                  # a 90-frame shot
add("studio")
g = add("guttu", loc=(0, 0, 0))
expression(g, "shock")
key(g["Head_pivot"], 1, rot=(0, 0, R(20)))
"""

import re, sys
from PIL import Image, ImageDraw, ImageFont
from core import *

KINDS = ("characters", "props", "sets")


def base(name):
    return re.sub(r"\.\d{3}$", "", name)


class Model:
    """A loaded model. model.root moves all of it; model["Part name"] finds one part."""

    def __init__(self, root, parts):
        self.root, self.parts = root, parts

    def __getitem__(self, name):
        for o in self.parts:
            if o.name == name or base(o.name) == name:
                return o
        raise KeyError(f"{name!r} is not in {self.root.name}. Parts: {sorted({base(o.name) for o in self.parts})}")

    def all(self, prefix):
        return [o for o in self.parts if o.name.startswith(prefix)]


def add(name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, parent=None):
    """Load library/<kind>/<name>.blend into the scene. `rot` is in degrees."""
    path = next((LIBRARY / k / f"{name}.blend" for k in KINDS if (LIBRARY / k / f"{name}.blend").exists()), None)
    if not path:
        have = sorted(p.stem for k in KINDS for p in (LIBRARY / k).glob("*.blend"))
        raise FileNotFoundError(f"No model called {name!r}. The library has: {', '.join(have)}")
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == name]
    col = dst.collections[0]
    parts = list(col.objects)
    for o in parts:
        bpy.context.scene.collection.objects.link(o)
    bpy.data.collections.remove(col)
    root = next(o for o in parts if o.parent is None)
    root.location, root.scale = loc, (scale,) * 3 if not hasattr(scale, "__len__") else scale
    root.rotation_euler = [R(a) for a in rot]
    if parent:
        root.parent = parent.root if isinstance(parent, Model) else parent
    bpy.context.view_layer.update()
    return Model(root, parts)


# ---------- Guttu ----------
EXPRESSIONS = {
    "smug": dict(lid=(0.16, -0.06), tilt=0.1, brow=(-0.02, 0.035), pup=0.095, open=0.05, look=(0, 0)),
    "idea": dict(lid=(-0.95, -0.95), tilt=-0.1, brow=(0.04, 0.04), pup=0.12, open=0.34, look=(0.02, 0.05)),
    "shock": dict(lid=(-1.5, -1.5), tilt=0, brow=(0.045, 0.045), pup=0.05, open=0.55, look=(0, 0)),
    "fail": dict(lid=(0.1, 0.3), tilt=-0.25, brow=(-0.03, -0.03), pup=0.085, open=0.12, look=(-0.03, -0.05)),
}


def _feathers(g, wing, pointing):
    sizes = [0.34, 0.24, 0.22, 0.2] if pointing else [0.25, 0.28, 0.26, 0.22]
    for i, L in enumerate(sizes):
        a = (-0.15 if i == 0 else 0.12 + 0.27 * i) if pointing else -0.33 + 0.22 * i
        o = g[f"{wing} feather{i + 1}"]
        o.location = (
            Vector((-0.09 + 0.06 * i, -0.005 * i, 0.6 - (0.05 * i if pointing else 0)))
            + Vector((math.sin(a), 0, math.cos(a))) * L * 0.6
        )
        o.scale, o.rotation_euler = (0.075, 0.06, L * 0.85), (0, a, 0)


def expression(g, name):
    """Set Guttu's face and wings: smug, idea, shock or fail. Call before adding animation keys."""
    e, r = EXPRESSIONS[name], 0.225
    for k, sx in enumerate((-1, 1)):
        c = Vector((sx * 0.225, -0.37, 0.12))
        d = Vector((-sx * 0.10 + e["look"][0] / r, -1, e["look"][1] / r)).normalized()
        q, p = d.to_track_quat("Z", "Y").to_euler(), e["pup"]
        for part, dist, size in (("Iris", 0.905, (p * 1.65, p * 1.65, 0.034)), ("Pupil", 1.0, (p, p, 0.026))):
            o = g[f"{part}{k}"]
            o.location, o.rotation_euler, o.scale = c + d * r * dist, q, size
        g[f"Glint{k}"].location = c + d * r * 1.10 + Vector((-0.035, 0, 0.045))
        g[f"Lid{k}"].rotation_euler = (e["lid"][k], sx * e["tilt"], 0)
        b = g[f"Brow{k}"]
        b.location, b.rotation_euler = c + Vector((sx * 0.02, -0.15, 0.275 + e["brow"][k])), (0, sx * e["tilt"] * 1.6, 0)
    op = e["open"]
    g["Beak_top_pivot"].rotation_euler.x, g["Beak_low_pivot"].rotation_euler.x = -op * 0.25, op
    show = op > 0.1
    g["Mouth"].scale = (0.115, 0.12, 0.03 + op * 0.13) if show else (0.001,) * 3
    g["Tongue"].location, g["Tongue"].rotation_euler.x = (0, -0.62, -0.12 - op * 0.16), op * 0.8
    g["Tongue"].scale = (0.07, 0.12, 0.025) if show else (0.001,) * 3
    g["Wing_R_pivot"].rotation_euler = (R(18), R(-55 if name == "shock" else -152), 0)
    g["Wing_L_pivot"].rotation_euler = (R(14), R(140 if name == "fail" else 38), 0)
    _feathers(g, "Wing_L", name != "shock")
    bpy.context.view_layer.update()


def goggles_down(g, frame):
    """Snap the goggles from the helmet onto Guttu's eyes at `frame`."""
    p = g["Goggles_pivot"]
    up_loc, up_rot = tuple(p.location), p.rotation_euler.copy()
    key(p, 1, up_loc, up_rot, 1)
    key(p, frame - 5, up_loc, up_rot, 1)
    key(p, frame, (0, 0.05, 0.18), (R(28), 0, 0), 1.36)
    strap = g["Goggle_strap_down"]
    hide(strap, 1, True)
    hide(strap, frame - 1, True)
    hide(strap, frame, False)


def goggles_on(g):
    """Specs already down over Guttu's eyes for the whole shot: the rule for every new episode."""
    p = g["Goggles_pivot"]
    p.location, p.rotation_euler, p.scale = (0, 0.05, 0.18), (R(28), 0, 0), (1.36,) * 3
    hide(g["Goggle_strap_down"], 1, False)


def dabba_open(g, frame):
    """Blow the lid off the tiffin at `frame`."""
    for o in [g["Lid"], g["Knob"]]:
        l = o.location.copy()
        key(o, 1, tuple(l))
        key(o, frame, tuple(l))
        key(o, frame + 8, (l.x - 0.5, l.y - 0.2, l.z + 1.1), (R(70), R(40), 0))
        key(o, frame + 18, (l.x - 1.6, l.y - 0.3, l.z - 0.9), (R(200), R(90), 0))


# ---------- the driver (driver_v2) ----------
DRIVER_EXPRESSIONS = {  # lid: -1.35 wide open, 0.2 half shut. brow: (height, tilt). mouth: scale of the mouth pivot
    "panic": dict(lid=-1.35, brow=(0.03, 0.42), mouth=(1, 1, 1), pupil=0.8, arms=(68, 68), elbow=25),
    "shock": dict(lid=-1.45, brow=(0.05, 0.12), mouth=(0.6, 1, 0.85), pupil=0.55, arms=(78, 78), elbow=118),
    "tired": dict(lid=0.12, brow=(0.004, 0.34), mouth=(0.6, 1, 0.16), pupil=1.0, arms=(168, 168), elbow=0),
    "happy": dict(lid=-0.75, brow=(0.028, 0.1), mouth=(1.12, 1, 0.5), pupil=1.25, arms=(165, 60), elbow=30),
}


def driver_look(d, x=0.0, z=0.0, size=1.0):
    """Turn both of the driver's eyes the same way. x: his left (+, screen right). z: up (+). About -0.5 to 0.5."""
    r = 0.09
    way = Vector((x, -1, z)).normalized()
    for k, s in enumerate((-1, 1)):
        p = d[f"Driver_pupil{k}"]
        p.location = Vector((s * 0.094, -0.178, 0.262)) + way * r * 0.95
        p.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
        p.scale = (0.028 * size, 0.03 * size, 0.008)


def driver_expression(d, name, arms=True, look=None):
    """Set driver_v2's face and arms: panic, shock, tired or happy. Call before adding animation keys.
    arms=False changes only the face. look=(x, z) turns the eyes: see driver_look().

    For a full blink set "close": {"driver": 2.9} beside "blink" in episode.json (2.3 for happy, 1.4 for tired).
    """
    e = DRIVER_EXPRESSIONS[name]
    for k, s in enumerate((-1, 1)):
        side = "LR"[k]
        d[f"Driver_lid{k}_pivot"].rotation_euler.x = e["lid"]
        b = d[f"Driver_brow{k}_pivot"]
        b.location.z, b.rotation_euler.y = 0.378 + e["brow"][0], s * e["brow"][1]
        if not arms:
            continue
        a = e["arms"][k]
        d[f"DRIVER_arm_{side}_pivot"].rotation_euler = (R(8), R(s * a), 0)
        d[f"Driver_elbow_{side}_pivot"].rotation_euler = (0, R(-s * e["elbow"]), 0)
    d["Driver_mouth_pivot"].scale = e["mouth"]
    driver_look(d, *(look or ((0, -0.3) if name == "tired" else (0, 0))), e["pupil"])
    bpy.context.view_layer.update()


SEAT = ((0.12, -0.08, 0.07), (0, 0, 18), 0.88)  # place, turn and size of the driver inside an auto


def seat_driver(auto, name="tired"):
    """Swap the simple driver inside an auto for driver_v2, sitting with his hands forward. Returns the driver."""
    for o in [*auto["DRIVER_root"].children_recursive, auto["DRIVER_root"]]:
        auto.parts.remove(o)
        bpy.data.objects.remove(o)
    d = add("driver_v2", loc=SEAT[0], rot=SEAT[1], scale=SEAT[2], parent=auto)
    driver_expression(d, name, arms=False)
    for s, side in ((-1, "L"), (1, "R")):
        d[f"DRIVER_leg_{side}_pivot"].rotation_euler = (R(-82), 0, R(s * 6))
        d[f"Driver_knee_{side}_pivot"].rotation_euler = (R(80), 0, 0)
        d[f"DRIVER_arm_{side}_pivot"].rotation_euler = (R(118), R(s * 14), 0)
        d[f"Driver_elbow_{side}_pivot"].rotation_euler = (R(-22), 0, 0)
    return d


# ---------- the billi ----------
BLING = ("chain", "shades", "hat", "teeth")


def billi_bling(b, frames=None):
    """Show her chain, shades, hat and gold teeth. frames: when each one pops in, such as (4, 8, 12, 16); None: from the start."""
    for i, n in enumerate(BLING):
        p = b[f"BILLI_{n}_pivot"]
        if frames is None:
            p.scale = (1, 1, 1)
            continue
        f = frames[i]
        for at, s in ((1, 0.001), (f - 1, 0.001), (f, 0.7), (f + 1, 1.3), (f + 3, 0.94), (f + 5, 1)):
            if at >= 1:
                key(p, at, sc=s)


# ---------- Gupta uncle ----------
UNCLE_EXPRESSIONS = {  # lid: -1.5 wide open, 0.2 half shut. brow: (height, tilt). mouth: scale of the mouth pivot
    "reading": dict(lid=-0.35, brow=(0, 0.05), mouth=(0.7, 1, 0.14), pupil=1.0, look=(0, -0.5)),
    "worried": dict(lid=-1.0, brow=(0.03, 0.34), mouth=(0.65, 1, 0.35), pupil=0.8, look=(0, 0)),
    "relieved": dict(lid=-0.25, brow=(0.02, 0.06), mouth=(1.1, 1, 0.22), pupil=1.1, look=(0, -0.1)),
    "scream": dict(lid=-1.5, brow=(0.075, 0.30), mouth=(1.25, 1, 1.45), pupil=0.5, look=(0, 0)),
}


def uncle_expression(u, name, look=None):
    """Set Gupta uncle's face: reading, worried, relieved or scream."""
    e = UNCLE_EXPRESSIONS[name]
    x, z = look or e["look"]
    way = Vector((x, -1, z)).normalized()
    for k, s in enumerate((-1, 1)):
        u[f"UNCLE_lid{k}_pivot"].rotation_euler.x = e["lid"]
        b = u[f"UNCLE_brow{k}_pivot"]
        b.location.z, b.rotation_euler.y = 0.655 + e["brow"][0], s * e["brow"][1]
        p = u[f"Uncle_pupil{k}"]
        p.location = Vector((s * 0.15, -0.30, 0.45)) + way * 0.135 * 0.965
        p.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
        p.scale = (0.042 * e["pupil"], 0.042 * e["pupil"], 0.008)
    u["UNCLE_mouth_pivot"].scale = e["mouth"]
    bpy.context.view_layer.update()


def uncle_face(u, frame, name, look=None):
    """Switch uncle's face in one frame. Set the first face with uncle_expression() before the first call."""
    parts = [u[n] for n in ("UNCLE_lid0_pivot", "UNCLE_lid1_pivot", "UNCLE_brow0_pivot", "UNCLE_brow1_pivot", "UNCLE_mouth_pivot", "Uncle_pupil0", "Uncle_pupil1")]

    def snap(at):
        for p in parts:
            key(p, at, tuple(p.location), tuple(p.rotation_euler), tuple(p.scale))

    if not parts[0].animation_data:
        snap(1)
    snap(frame - 1)
    uncle_expression(u, name, look)
    snap(frame + 1)


def uncle_young(u):
    """Turn this one copy of Gupta uncle into himself at 40: black moustache and brows, black hair round the sides, a thin comb-over. Call once after add(). Returns u."""
    black = None
    for o in u.parts:
        for q in o.material_slots:
            if q.material and base(q.material.name) == "Unc hair":
                if black is None:
                    black = q.material.copy()
                    black.name = "Unc young hair"
                    rgb = (0.022, 0.016, 0.014, 1)
                    black.diffuse_color = rgb
                    I = black.node_tree.nodes["Principled BSDF"].inputs
                    I["Base Color"].default_value, I["Roughness"].default_value = rgb, 0.45
                if o.data.users > 1:
                    o.data = o.data.copy()
                o.data.materials[q.slot_index] = black
    # strands from the screen-left side, over the bald top, down to the other side
    h = u["UNCLE_head_pivot"]
    for i in range(6):
        y, pts = -0.17 + 0.062 * i, []
        for k in range(9):
            a = math.radians(158 - 128 * k / 8)
            yy = y + 0.05 * math.sin(k / 8 * math.pi) - 0.03 * k / 8
            w = math.sqrt(max(0, 1 - (yy / 0.385) ** 2))
            pts.append((0.418 * w * math.cos(a), yy, 0.40 + 0.438 * w * math.sin(a)))
        o = tube("Uncle comb-over", pts, 1, black, h)
        for p, r in zip(o.data.splines[0].points, (0.026, 0.027, 0.026, 0.025, 0.023, 0.021, 0.018, 0.013, 0.004)):
            p.radius = r
        u.parts.append(o)
    bpy.context.view_layer.update()
    return u


# ---------- Gupta uncle as a boy ----------
BOY_EXPRESSIONS = {  # lid: -1.5 wide open, 0.2 half shut. brow: (height, tilt; + is worried). mouth: scale of the mouth pivot
    "excited": dict(lid=-1.1, brow=(0.02, 0.06), mouth=(1.12, 1, 1.05), pupil=1.15, look=(0, 0)),
    "bored": dict(lid=-0.12, brow=(-0.03, -0.04), mouth=(0.6, 1, 0.12), pupil=1.0, look=(0.12, -0.12)),
    "shock": dict(lid=-1.5, brow=(0.06, 0.28), mouth=(0.8, 1, 1.25), pupil=0.55, look=(0, 0)),
}


def boy_expression(b, name, look=None):
    """Set young Gupta's face: excited, bored or shock. look=(x, z): + is screen right and up.

    For a full blink set "close": {"boy": 2.45} for excited, 1.5 for bored and 2.95 for shock.
    """
    e = BOY_EXPRESSIONS[name]
    x, z = look or e["look"]
    way, K = Vector((x, -1, z)).normalized(), 0.80
    for k, s in enumerate((-1, 1)):
        b[f"BOY_lid{k}_pivot"].rotation_euler.x = e["lid"]
        w = b[f"BOY_brow{k}_pivot"]
        w.location.z, w.rotation_euler.y = K * (0.645 + e["brow"][0]), s * e["brow"][1]
        p = b[f"Boy_pupil{k}"]
        p.location = b[f"BOY_lid{k}_pivot"].location + way * 0.145 * K * 0.965
        p.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
        p.scale = (0.045 * e["pupil"], 0.045 * e["pupil"], 0.007)
    b["BOY_mouth_pivot"].scale = e["mouth"]
    bpy.context.view_layer.update()


def boy_hands(b, left, right, frame=None):
    """Hands of young Gupta, in the space of BOY_body_pivot. left is screen left."""
    for side, t in (("L", left), ("R", right)):
        if t:
            reach(b[f"BOY_arm_{side}_pivot"], b[f"BOY_elbow_{side}_pivot"], 0.2436, t, frame, (-1 if side == "L" else 1, 0.2, -0.9))


# ---------- the sloth ----------
SLOTH_EXPRESSIONS = {  # lid: (turn, droop). brow: (height, tilt; + is worried). jaw: (turn, width). line: which closed mouth shows
    "sleepy": dict(lid=(0.05, 0.14), brow=(0, 0.1), jaw=(0, 1), line="smile", cheek=0.2, pupil=1.0, look=(0, -0.16)),
    "holding": dict(lid=(-1.25, 0), brow=(0.05, 0.42), jaw=(0, 1), line="press", cheek=1.0, pupil=0.7, look=(0, 0)),
    "wide": dict(lid=(-1.4, 0), brow=(0.065, 0.12), jaw=(0.36, 0.6), line="press", cheek=0.2, pupil=0.75, look=(0, 0)),
    "happy": dict(lid=(-0.25, 0.2), brow=(0.03, 0.05), jaw=(0, 1), line="grin", cheek=0.6, pupil=1.15, look=(0, -0.05)),
}


def sloth_expression(s, name, look=(0, 0)):
    """Set the sloth's face: sleepy, holding, wide or happy. look=(x, z) turns both eyes: + is screen right and up, about -0.5 to 0.5.

    For a full blink set "close": {"sloth": 1.35} for sleepy, 1.65 for happy, 2.65 for holding and 2.8 for wide.
    """
    e = SLOTH_EXPRESSIONS[name]
    x, z = look[0] + e["look"][0], look[1] + e["look"][1]
    for k, q in enumerate((-1, 1)):
        s[f"SLOTH_lid{k}_pivot"].rotation_euler = (e["lid"][0], q * e["lid"][1], 0)
        b = s[f"SLOTH_brow{k}_pivot"]
        b.location.z, b.rotation_euler.y = 0.635 + e["brow"][0], q * e["brow"][1]
        s[f"SLOTH_gaze{k}"].rotation_euler = (-math.atan(z), 0, math.atan(x))
        s[f"Sloth pupil{k}"].scale = (0.05 * e["pupil"], 0.05 * e["pupil"], 0.0085)
        s[f"SLOTH_cheek_{'LR'[k]}_pivot"].scale = (e["cheek"],) * 3
    j = s["SLOTH_mouth_pivot"]
    j.rotation_euler.x, j.scale = e["jaw"][0], (e["jaw"][1], 1, 1)
    for n in ("smile", "grin", "press"):
        s[f"SLOTH_{n}_pivot"].scale = (1 if n == e["line"] else 0.001,) * 3
    bpy.context.view_layer.update()


def ride(sloth, scooter):
    """Seat the sloth on the scooter: feet on the board, claws round the grips. Call once, after add() and before any keys.

    He hangs from SCOOTER_lift_pivot, so wheelies carry him along. His hands do not follow SCOOTER_handle_pivot: call ride() again after steering.
    """
    lift, seat = scooter["SCOOTER_lift_pivot"], scooter["SCOOTER_seat"]
    r = sloth.root
    r.parent, r.matrix_parent_inverse = lift, Matrix()
    bpy.context.view_layer.update()
    m = lift.matrix_world.inverted() @ seat.matrix_world
    r.location, r.rotation_euler, r.scale = m.to_translation(), m.to_euler(), (1, 1, 1)
    body = sloth["SLOTH_body_pivot"]
    for side, s in (("L", -1), ("R", 1)):
        sloth[f"SLOTH_leg_{side}_pivot"].rotation_euler = (R(-80), 0, 0)
        sloth[f"SLOTH_knee_{side}_pivot"].rotation_euler = (R(72), 0, 0)
        sloth[f"SLOTH_foot_{side}_pivot"].rotation_euler = (R(8), 0, 0)
        sloth[f"SLOTH_hand_{side}_pivot"].rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    turn, crook = Matrix.Rotation(math.pi, 3, "Z"), Vector((0, 0.075, -0.75))  # the crook of the claws, from the elbow
    for side, s in (("L", -1), ("R", 1)):
        a, e = sloth[f"SLOTH_arm_{side}_pivot"], sloth[f"SLOTH_elbow_{side}_pivot"]
        grip = body.matrix_world.inverted() @ scooter[f"SCOOTER_grip_{side}"].matrix_world.to_translation()
        aim = grip.copy()
        for _ in range(8):
            reach(a, e, 0.75, aim, bend=(s * 0.35, 0, -1))
            # reach() leaves the claws curling up: turn both bones half round their own length
            A, B = a.rotation_euler.to_matrix() @ turn, turn @ e.rotation_euler.to_matrix() @ turn
            a.rotation_euler, e.rotation_euler = A.to_euler("XYZ"), B.to_euler("XYZ")
            aim += grip - (a.location + A @ (e.location + B @ crook))
    bpy.context.view_layer.update()


# ---------- the crow ----------
CROW_EXPRESSIONS = {  # lid: (turn, tilt; - cuts down to the beak, + is sad). brow: (height, tilt, extra height on the right one)
    "cool": dict(lid=(-0.02, -0.06), brow=(-0.005, -0.10, 0.035), jaw=0.0, pupil=1.0, look=(0, -0.06)),
    "angry": dict(lid=(-0.12, -0.42), brow=(-0.045, -0.42, 0), jaw=0.10, pupil=0.8, look=(0, -0.04)),
    "scream": dict(lid=(-1.4, 0), brow=(0.055, 0.08, 0), jaw=0.72, pupil=0.6, look=(0, 0)),
    "sad": dict(lid=(-0.35, 0.34), brow=(0.03, 0.42, 0), jaw=0.0, pupil=1.3, look=(0, -0.10)),
}


def crow_expression(c, name, look=(0, 0)):
    """Set the crow's face: cool, angry, scream or sad. look=(x, z) turns both eyes: + is screen right and up, about -0.5 to 0.5.

    For a full blink set "close": {"crow": 1.5} for cool, 1.6 for angry, 2.9 for scream and 1.85 for sad.
    """
    e = CROW_EXPRESSIONS[name]
    x, z = look[0] + e["look"][0], look[1] + e["look"][1]
    for k, q in enumerate((-1, 1)):
        c[f"CROW_lid{k}_pivot"].rotation_euler = (e["lid"][0], q * e["lid"][1], 0)
        b = c[f"CROW_brow{k}_pivot"]
        b.location.z, b.rotation_euler.y = 0.485 + e["brow"][0] + k * e["brow"][2], q * e["brow"][1]
        c[f"CROW_gaze{k}"].rotation_euler = (-math.atan(z), 0, math.atan(x))
        c[f"Crow pupil{k}"].scale = (0.042 * e["pupil"], 0.042 * e["pupil"], 0.0085)
    c["CROW_mouth_pivot"].rotation_euler.x = e["jaw"]
    bpy.context.view_layer.update()


def crow_neck(c, black=True):
    """Recolour the neck and chest of this one crow: black (American crow) or ash grey (Delhi crow, the library colour)."""
    o = c["Crow collar"]
    if o.data.users > 1:
        o.data = o.data.copy()
    m = o.data.materials[0].copy()
    m.name = "Crow neck"
    rgb = (0.016, 0.024, 0.065, 1) if black else (0.36, 0.37, 0.41, 1)
    m.diffuse_color = rgb
    I = m.node_tree.nodes["Principled BSDF"].inputs
    I["Base Color"].default_value, I["Roughness"].default_value, I["Coat Weight"].default_value = rgb, 0.34 if black else 0.6, 0.5 if black else 0
    o.data.materials[0] = m


def reach(shoulder, elbow, hand, target, frame=None, bend=(0, 0, -1), down=-1):
    """Two-bone arm: put the hand at `target`, given in the space of the shoulder's parent. down: -1 if the arm hangs along its own -z, 1 for +z.
    `hand` is the distance from elbow to palm. `bend` is the way the elbow points."""
    s, t = shoulder.location.copy(), Vector(target)
    a, b = abs(elbow.location.z), hand
    d = t - s
    L = max(min(d.length, (a + b) * 0.999), abs(a - b) * 1.01)
    n = d.normalized()
    side = Vector(bend) - n * Vector(bend).dot(n)
    side.normalize()
    x = (a * a - b * b + L * L) / (2 * L)
    e = s + n * x + side * math.sqrt(max(0, a * a - x * x))
    end = s + n * L
    ax = (e - s).cross(end - e).normalized()

    def frame_of(v):
        z = v.normalized() * down
        y = z.cross(ax).normalized()
        return Matrix((ax, y, z)).transposed()

    A, B = frame_of(e - s), frame_of(end - e)
    ra = A.to_euler("XYZ", shoulder.rotation_euler)
    rb = (A.transposed() @ B).to_euler("XYZ", elbow.rotation_euler)
    shoulder.rotation_euler, elbow.rotation_euler = ra, rb
    if frame is not None:
        shoulder.keyframe_insert("rotation_euler", frame=frame)
        elbow.keyframe_insert("rotation_euler", frame=frame)


def uncle_hands(u, left, right, frame=None):
    """Hands of Gupta uncle, in the space of UNCLE_body_pivot. left is screen left."""
    for side, t in (("L", left), ("R", right)):
        if t:
            reach(u[f"UNCLE_arm_{side}_pivot"], u[f"UNCLE_elbow_{side}_pivot"], 0.42, t, frame, (-1 if side == "L" else 1, 0.2, -0.9))


# ---------- staging helpers ----------
def view(*keys, lens):
    """Camera keys: (frame, camera position, look-at point). Two keys one frame apart make a hard cut."""
    c, t = tcam(keys[0][1], keys[0][2], lens)
    for f, p, l in keys:
        key(c, f, p)
        key(t, f, l)
    return c, t


def drop(o):
    """Remove an object and everything inside it."""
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


def steady(o, mode="LINEAR"):
    """Straight-line motion between keys."""
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = mode


def make_guttu(at, sc, pose="stand", mood="smug", tiffin=True):
    """Guttu in a rig, so the whole bird can move and squash. Specs always down. pose: stand, lie (on his side) or sit (feet dangling in front, seat at z = 0)."""
    rig = empty("GUTTU_rig", at)
    g = add("guttu", scale=sc, parent=rig)
    expression(g, mood)
    goggles_on(g)
    for o in [o for o in g.parts if o.name.startswith("Label text")]:
        g.parts.remove(o)
        bpy.data.objects.remove(o)
    tif = g["DABBA_sponsor_slot"]
    tif.parent, tif.scale = rig, (sc,) * 3
    tif.location = (-0.35 * sc, 1.35 * sc, 0) if pose == "lie" else (1.0 * sc, 0.5 * sc, 0)
    if not tiffin:
        drop_part(g, "DABBA_sponsor_slot")
    if pose == "lie":
        a = R(-60)
        g.root.location = Vector((0, 0, 0.8 * sc)) - Vector((math.sin(a) * 1.2 * sc, 0, math.cos(a) * 1.2 * sc))
        g.root.rotation_euler = (0, a, 0)
        g["Head_pivot"].rotation_euler = (0, R(36), 0)
    if pose == "sit":
        g.root.location = (0, 0, -0.42 * sc)
        for o in g.all("Foot"):
            s = 1 if o.location.x > 0 else -1
            o.location, o.rotation_euler = (s * 0.34, -0.86, 0.02), (R(-14), 0, R(s * 12))
    return rig, g


def chai(loc, s=1.0, par=None):
    r = empty("CHAI", loc, par)
    r.scale = (s,) * 3
    glass, tea = mat("Chai glass", (0.92, 0.95, 0.96), 0.1, coat=1), mat("Chai tea", (0.55, 0.24, 0.07), 0.3)
    cyl("Cup base", (0, 0, -0.045), 0.055, 0.035, glass, r, bev=0.006, r2=0.06)
    cyl("Cup tea", (0, 0, 0.012), 0.062, 0.085, tea, r, bev=0.004, r2=0.07)
    cyl("Cup rim", (0, 0, 0.068), 0.072, 0.028, glass, r, bev=0.006)
    cyl("Cup top", (0, 0, 0.084), 0.062, 0.008, tea, r, bev=0)
    return r


def driver_face(d, frame, name, look=(0, 0)):
    """Switch the driver's face in one frame. Set the first face with driver_expression() before the first call."""
    parts = [d[n] for n in ("Driver_lid0_pivot", "Driver_lid1_pivot", "Driver_brow0_pivot", "Driver_brow1_pivot", "Driver_mouth_pivot", "Driver_pupil0", "Driver_pupil1")]

    def snap(at):
        for p in parts:
            key(p, at, tuple(p.location), tuple(p.rotation_euler), tuple(p.scale))

    if not parts[0].animation_data:
        snap(1)
    snap(frame - 1)
    driver_expression(d, name, arms=False, look=look)
    snap(frame + 1)


def driver_hands(d, left, right, frame=None):
    """The driver's hands, in the space of DRIVER_root (his chest). left is screen left."""
    for side, t in (("L", left), ("R", right)):
        if t:
            reach(d[f"DRIVER_arm_{side}_pivot"], d[f"Driver_elbow_{side}_pivot"], 0.225, t, frame, (-1 if side == "L" else 1, 0.2, -0.8), 1)


# ---------- small pigeons ----------
_birds = {}


def pigeon(name="Pigeon", loc=(0, 0, 0), scale=1.0, phase=0.0, rot=(0, 0, 0), parent=None, detail="mid"):
    """A flapping background bird. detail: high (close-up), mid, low (hundreds of them)."""
    if detail not in _birds:
        m = add("pigeon")
        for d in ("high", "mid", "low"):
            _birds[d] = m[f"Pigeon_{d}"].data.copy()
            _birds[d].use_fake_user = True
        for o in m.parts:
            bpy.data.objects.remove(o)
    src = _birds[detail]
    o = bpy.data.objects.new(name, src.copy())
    bpy.context.collection.objects.link(o)
    keys = o.data.shape_keys
    if keys.animation_data:
        keys.animation_data_clear()
    d = keys.key_blocks["Wings down"].driver_add("value").driver
    d.type, d.expression = "SCRIPTED", f"0.5+0.5*sin(frame*1.15+{phase:.2f})"
    o.location, o.scale, o.rotation_euler = loc, (scale,) * 3, [R(a) for a in rot]
    if parent:
        o.parent = parent.root if isinstance(parent, Model) else parent
    return o


def flock_text(lines, width=8.3, top=14.1, y=7.5, form=(24, 46), step=0.13, size=0.27, seed=8):
    """A cloud of pigeons that forms words in the sky between two frames."""
    pts, font, z = [], ImageFont.truetype(FONT, 200), top
    pics = []
    for t in lines:
        b = font.getbbox(t)
        im = Image.new("L", (b[2] - b[0], b[3] - b[1]))
        ImageDraw.Draw(im).text((-b[0], -b[1]), t, font=font, fill=255)
        pics.append(im)
    k = width / max(i.width for i in pics)
    for im in pics:
        for a in range(int(im.width * k / step) + 1):
            for c in range(int(im.height * k / step) + 1):
                if im.getpixel((min(im.width - 1, int(a * step / k)), min(im.height - 1, int(c * step / k)))) > 120:
                    pts.append(
                        (a * step - im.width * k / 2 + random.uniform(-0.02, 0.02), y + random.uniform(-0.15, 0.15), z - c * step)
                    )
        z -= im.height * k + 0.35
    random.seed(seed)
    cloud = [(random.uniform(-6, 6), random.uniform(y + 1.5, y + 10.5), random.uniform(9, 17)) for _ in pts]
    dark = {"P body": (0.05, 0.08, 0.2), "P wing": (0.07, 0.11, 0.26), "P neck": (0.02, 0.1, 0.14), "P head": (0.03, 0.05, 0.14)}
    dark = {n: mat(n + " swarm", c, 0.9) for n, c in dark.items()}
    root = empty("SWARM_root", (0, 0, 0))
    for q in range(4):
        idx = range(q, len(pts), 4)
        me = bpy.data.meshes.new(f"Swarm{q}")
        me.from_pydata([cloud[i] for i in idx], [], [])
        o = bpy.data.objects.new(f"SWARM_letters{q}", me)
        bpy.context.collection.objects.link(o)
        o.parent = root
        o.shape_key_add(name="Cloud")
        s = o.shape_key_add(name="Letters")
        for j, i in enumerate(idx):
            s.data[j].co = pts[i]
        o.instance_type = "VERTS"
        bird = pigeon(f"Swarm bird{q}", (0, 0, 0), size, q * 1.6, (8, 0, -20 + 13 * q), o, "low")
        for i, m in enumerate(bird.data.materials):
            if base(m.name) in dark:
                bird.data.materials[i] = dark[base(m.name)]
        for f, v in [(1, 0), (form[0] + q * 2, 0), (form[1] + q * 2, 1)]:
            s.value = v
            s.keyframe_insert("value", frame=f)
    return root


# ---------- props ----------
def set_text(model, part, text):
    model[part].data.body = text


def screen(phone, image):
    """Put a PNG (710 x 1530) on the phone."""
    m = phone["PHONE_screen"].data.materials[0]
    node = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")
    node.image = bpy.data.images.load(str(image))
    node.image.pack()


def count(counter, start, end, f0, f1):
    """Spin the five wheels from one number to another; each wheel stops 3 frames after the last."""
    for i, (a, b) in enumerate(zip(f"{start:05d}", f"{end:05d}")):
        p, turn = counter[f"WHEEL{i + 1}_pivot"], [1, 1, 2, 3, 4][i]
        at = lambda v, t: (math.tau / 10 * int(v) + math.tau * t, 0, 0)
        key(p, 1, rot=at(a, 0))
        key(p, f0, rot=at(a, 0))
        key(p, f1 + i * 3, rot=at(b, turn))


# ---------- Ana the anaconda ----------
def _path(pts, n=400):
    """Even samples along a smooth curve through pts (head first)."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1 : i + 3]
        for k in range(24):
            t = k / 24
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    out.append(P[-2])
    d = [0]
    for a, b in zip(out, out[1:]):
        d.append(d[-1] + (b - a).length)
    res, j = [], 0
    for i in range(n + 1):
        s = d[-1] * i / n
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        k = (s - d[j]) / max(1e-9, d[j + 1] - d[j])
        res.append(out[j].lerp(out[j + 1], min(1, k)))
    return res, d[-1]


def slither(a, frame, pts, look=None, lumps=(), up=None, head=True, fat=1.0):
    """Lay Ana's body along the points, head first. frame=None only poses her, a number also sets keys.

    look: direction her face points (default: along the body). lumps: [(place 0-1 from head to tail, size, width)] for swallowed things.
    up: her "up" at the tail, default z. head=False leaves the head alone.
    """
    S, L = _path(pts)
    links = sorted((o for o in a.parts if re.match(r"ANACONDA_link\d+_pivot", o.name)), key=lambda o: int(re.search(r"\d+", o.name)[0]))
    n = len(links)
    stretch = L / (n * 0.18)
    k0 = 400 * 0.36 / L   # the neck starts a little behind the head, so it never shows in her open mouth
    u = Vector(up or (0, 0, 1))
    for i in reversed(range(n)):
        k = int(k0 + (400 - k0) * i / (n - 1))
        t = (S[max(0, k - 5)] - S[min(400, k + 5)]).normalized()   # towards the head
        u = (u - t * u.dot(t)).normalized()
        q = Matrix((u.cross(t) * -1, t, u)).transposed().to_euler()
        g = fat * (1 + sum(z * math.exp(-(((i / (n - 1)) - c) / w) ** 2) for c, z, w in lumps))
        o = links[i]
        sc = (g, max(1.0, stretch), g)
        if frame is None:
            o.location, o.rotation_euler, o.scale = S[k], q, sc
        else:
            key(o, frame, tuple(S[k]), tuple(q), sc)
    if head:
        t = Vector(look).normalized() if look else (S[0] - S[8]).normalized()
        q = Matrix.Identity(3)
        z = Vector((0, 0, 1)) if abs(t.z) < 0.97 else Vector((0, 1, 0))
        x = (t * -1).cross(z).normalized()
        q = Matrix((x, t * -1, x.cross(t * -1))).transposed().to_euler()
        h = a["ANACONDA_head_pivot"]
        if frame is None:
            h.location, h.rotation_euler = S[0], q
        else:
            key(h, frame, tuple(S[0]), tuple(q))


def slide(a, keys, looks=None, lumps=None, up=None, step=1, wave=0.0, fat=None):
    """Move Ana through several poses: keys = [(frame, points)], all with the same number of points. Eases between them.

    looks = [(frame, direction)]. lumps = function(frame) -> lumps list. wave: size of a small breathing ripple.
    """
    def ease(t):
        return t * t * (3 - 2 * t)

    def between(ks, f):
        if f <= ks[0][0]:
            return ks[0][1]
        for (f0, a0), (f1, a1) in zip(ks, ks[1:]):
            if f <= f1:
                t = ease((f - f0) / (f1 - f0))
                if isinstance(a0[0], (int, float)):
                    return tuple(x + (y - x) * t for x, y in zip(a0, a1))
                return [tuple(x + (y - x) * t for x, y in zip(p, q)) for p, q in zip(a0, a1)]
        return ks[-1][1]

    last = bpy.context.scene.frame_end
    for f in [*range(1, last, step), last]:
        p = between(keys, f)
        if wave:
            p = [(x, y, z + wave * math.sin(f * 0.16 - i * 0.9) * (1 if z > 0.6 else 0)) for i, (x, y, z) in enumerate(p)]
        slither(a, f, p, between(looks, f) if looks else None, lumps(f) if lumps else (), up, fat=fat(f) if fat else 1.0)


def ana_face(a, *keys):
    """Ana's brows: (frame, mood). Moods: calm, bored, angry, shock."""
    M_ = {"calm": (0.50, 0), "bored": (0.40, 0.02), "angry": (0.43, -0.42), "shock": (0.62, 0.2)}
    for k, s in enumerate((-1, 1)):
        b = a[f"ANACONDA_brow{k}_pivot"]
        x, y, _ = b.location
        for f, mood in keys:
            z, t = M_[mood]
            key(b, f, (x, y, z), (0, s * t * -1, 0))


def ana_eyes(a, *keys):
    """Turn both eyes: (frame, x, z), + is screen right and up when she faces us."""
    for k in (0, 1):
        for f, x, z in keys:
            key(a[f"ANACONDA_gaze{k}"], f, rot=(-math.atan(z), 0, math.atan(x)))


def studio_colour(studio, wall, lines):
    """Recolour the grid studio, e.g. wall=(0.55, 0.10, 0.16), lines=(1, 0.5, 0.4)."""
    m = studio["Studio floor"].data.materials[0]
    node = next(n for n in m.node_tree.nodes if n.type == "TEX_BRICK")
    for slot in ("Color1", "Color2"):
        node.inputs[slot].default_value = (*wall, 1)
    node.inputs["Mortar"].default_value = (*lines, 1)


def dust(loc, frame, n=9):
    """A ring of cartoon dust puffs."""
    m, (x, y, z) = mat("Dust", (0.95, 0.85, 0.8), 1), loc
    for i in range(n):
        a = i * math.tau / n
        d = ball(f"Dust{i}", loc, 0.01, m, seg=20)
        key(d, frame, loc, sc=0.001)
        key(d, frame + 7, (x + math.cos(a) * 1.3, y + math.sin(a) * 1.1 - 0.2, z + 0.07), sc=0.3)
        key(d, frame + 23, (x + math.cos(a) * 1.7, y + math.sin(a) * 1.4 - 0.2, z + 0.25), sc=0.001)


# ---------- shot start and end ----------
def begin(frames, studio=False):
    """Start an empty shot with the standard lights. Pass studio=True for grid-studio shots."""
    reset()
    _birds.clear()
    start(frames)
    light(studio)


def save(folder, name):
    """Save scenes/<name>.blend with everything packed inside."""
    out = Path(folder) / "scenes"
    out.mkdir(exist_ok=True)
    setup(1080, 1920, 64)
    bpy.context.scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{name}.blend"), compress=True)
    print("SAVED", name)
