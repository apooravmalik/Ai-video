"""Shots for Episode 3: Ketchup kabhi dawai thi. Built from script.md and build_sheet.md.

Frame numbers here are SOURCE frames (30 per second), the same ones sfx_cues.json uses.
Run all:  python make.py ep03_ketchup_dawai scenes        One:  python make.py ep03_ketchup_dawai scenes S3
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

RED = (0.7, 0.012, 0.01)
GS, GUTTU_AT = 0.75, (-1.25, -0.6, 0)                  # Guttu's size and place on the terrace
FRIES_AT, FS = (0.7, 0.9, 0), 0.8
TIP = Vector((0.7, 0.9, 2.82))                         # top of the fries, where the ketchup lands


# ---------- helpers ----------
def shot(c, t, f, pos, look):
    key(c, f, pos)
    key(t, f, look)


def sauce():
    return mat("Ketchup", RED, 0.18, coat=0.9)


def shown(objs, f0, f1=None):
    """Visible only from frame f0 (up to f1)."""
    for o in objs:
        hide(o, 1, f0 > 1)
        if f0 > 1:
            hide(o, f0, False)
        if f1:
            hide(o, f1, True)


def aim(o, direction):
    """Point a part's local +z along `direction`."""
    return tuple(Vector((0, 0, 1)).rotation_difference(Vector(direction).normalized()).to_euler())


def rx_card(name, parent, at, w, h, size):
    card = box(name, at, (w, 0.04, h), mat("Card " + name, (0.98, 0.95, 0.85), 0.5), parent, bev=0.015)
    text = txt(name + " text", "Rx", (at[0], at[1] - 0.035, at[2]), size, mat("Ink " + name, (0.01, 0.16, 0.09), 0.5), parent, ex=0.008, bev=0.004)
    return [card, text]


# ---------- S1 ----------
def S1_rx():
    begin(90, studio=True)
    add("studio")
    b = add("ketchup_bottle", scale=2.0)
    body = b["BOTTLE_body_pivot"]

    stuck = empty("RX_stuck", (0, -0.31, 0.56), body)  # under the body pivot, so it squashes with the bottle
    shown(rx_card("Stuck", stuck, (0, 0, 0), 0.46, 0.42, 0.29), 14)
    for f, s in ((14, 1), (28, 1), (31, 1.18), (36, 1)):
        key(stuck, f, sc=s)

    hand = empty("HAND", (5.5, -0.66, 1.12))
    skin, coat, linen = mat("Hand skin", (0.86, 0.5, 0.35), 0.5), mat("Hand coat", (0.02, 0.16, 0.12), 0.7), mat("Hand cuff", (0.95, 0.93, 0.86), 0.7)
    shown(rx_card("Held", hand, (0, 0, 0), 0.92, 0.84, 0.58), 1, 14)
    ball("Palm", (0.66, 0.05, -0.02), (0.27, 0.13, 0.25), skin, hand)
    for z in (0.17, 0.0, -0.17):
        tube("Finger", [(0.66, 0.1, z), (0.42, 0.12, z), (0.22, 0.09, z)], 0.075, skin, hand)
        ball("Finger tip", (0.22, 0.09, z), 0.075, skin, hand)
    tube("Thumb", [(0.68, -0.02, -0.18), (0.55, -0.14, -0.25), (0.36, -0.1, -0.24)], 0.085, skin, hand)
    ball("Thumb tip", (0.36, -0.1, -0.24), 0.085, skin, hand)
    cyl("Cuff", (0.98, 0.05, -0.02), 0.22, 0.18, linen, hand, (0, R(90), 0))
    cyl("Sleeve", (2.4, 0.05, -0.02), 0.27, 2.7, coat, hand, (0, R(90), 0))
    for f, p in ((1, (5.5, -1.2, 1.5)), (8, (4.0, -1.2, 1.55)), (11, (1.3, -1.5, 1.5)), (14, (0, -0.67, 1.12)),
                 (19, (0, -0.67, 1.12)), (22, (0.45, -0.95, 1.15)), (32, (5.5, -1.2, 1.4))):
        key(hand, f, p)

    for f, sq, s in ((13, (1, 1, 1), (2, 2, 2)), (15, (1.12, 0.6, 1), (2.2, 2.1, 1.76)), (19, (0.97, 1.05, 1), (1.93, 1.95, 2.1)), (24, (1, 1, 1), (2, 2, 2))):
        key(body, f, sc=sq)
        key(b.root, f, sc=s)

    c, t = tcam((0, -10.2, 2.3), (0, 0, 1.4), 50)
    shot(c, t, 1, (0, -10.2, 2.3), (0, 0, 1.4))
    shot(c, t, 90, (0, -9.0, 2.15), (0, 0, 1.4))


# ---------- the clinic (S2, S4) ----------
STAND = (0.05, -1.3)


def clinic_room():
    cl = add("clinic")
    wood = mat("Stand wood", (0.33, 0.14, 0.055), 0.45, coat=0.3)
    cyl("Stand top", (*STAND, 1.0), 0.36, 0.09, wood)
    cyl("Stand leg", (*STAND, 0.5), 0.07, 0.95, wood)
    cyl("Stand foot", (*STAND, 0.04), 0.27, 0.08, wood)
    d = add("doctor", loc=(-0.75, 0, 0), rot=(0, 0, 25))
    p = add("patient", loc=(0.75, 0, 0), rot=(0, 0, -28))
    return cl, d, p


def spoon(d):
    steel, red = mat("Spoon steel", (0.75, 0.76, 0.78), 0.2, 1), sauce()
    h = d["DOCTOR_hold"]
    cyl("Spoon handle", (0, 0, 0.16), 0.028, 0.44, steel, h, bev=0.008)
    ball("Spoon bowl", (0, 0, 0.53), (0.155, 0.06, 0.2), steel, h)
    ball("Spoon ketchup", (0, -0.04, 0.53), (0.125, 0.055, 0.165), red, h)
    ball("Spoon heap", (0.01, -0.07, 0.55), (0.075, 0.05, 0.085), red, h)


def arm_tilt(d, side, angle):
    """The doctor's forearm, tipped forwards and down by `angle` from its raised rest pose."""
    a, e = d[f"DOCTOR_arm_{side}_pivot"], d[f"Doctor_elbow_{side}_pivot"]
    A, E = a.rotation_euler.to_matrix(), e.rotation_euler.to_matrix()
    return tuple((A.inverted() @ Matrix.Rotation(angle, 3, "X") @ A @ E).to_euler("XYZ", e.rotation_euler))


HOLD = {  # part: rotation while he holds his belly (from the patient's docstring)
    "PATIENT_arm_L_pivot": (0.53, 1.13, 1.47), "PATIENT_arm_R_pivot": (0.39, -0.93, -1.47),
    "Patient_elbow_L_pivot": (-1.44, 0, 0), "Patient_elbow_R_pivot": (-1.14, 0, 0),
    "Patient_hand_L_pivot": (-0.6, -0.25, 0), "Patient_hand_R_pivot": (-0.6, 0.25, 0),
    "PATIENT_body_pivot": (0.45, 0, 0), "PATIENT_head_pivot": (-0.2, 0, 0),
    "Patient_lid0_pivot": (-0.2, 0, 0), "Patient_lid1_pivot": (-0.2, 0, 0),
}


def pose(p, f, rots):
    for n, r in rots.items():
        key(p[n], f, rot=r)


def rest_of(p):
    return {n: tuple(p[n].rotation_euler) for n in HOLD}


# ---------- S2 ----------
def S2_clinic():
    begin(120)
    cl, d, p = clinic_room()
    spoon(d)
    e = d["Doctor_elbow_L_pivot"]
    up, low = tuple(e.rotation_euler), arm_tilt(d, "L", R(78))
    for f, r in ((1, low), (10, low), (25, arm_tilt(d, "L", R(-6))), (30, up)):
        key(e, f, rot=r)
    head = d["DOCTOR_head_pivot"]
    for f, r in ((1, (0, 0, R(4))), (10, (0, 0, R(4))), (22, (R(-5), R(-5), R(14))), (60, (R(-5), R(-5), R(14))), (70, (R(9), 0, R(16)))):
        key(head, f, rot=r)
    for k in (0, 1):
        b = d[f"Doctor_brow{k}_pivot"]
        z = b.location.z
        for f, v in ((1, z), (18, z), (25, z + 0.04)):
            key(b, f, (b.location.x, b.location.y, v))

    rest = rest_of(p)
    pose(p, 1, rest)
    pose(p, 55, rest)
    pose(p, 66, HOLD)
    mouth = p["Patient_mouth_pivot"]
    for f, z in ((1, 0.4), (56, 0.4), (64, 0.85), (90, 0.6), (120, 0.6)):
        key(mouth, f, sc=(1, 1, z))
    body = p["PATIENT_body_pivot"]
    for i, f in enumerate(range(66, 93, 2)):  # the growl shakes his belly
        key(body, f, rot=(0.45 + (0.04 if i % 2 else 0), 0, 0), sc=(1.04, 1.05, 1) if i % 2 else (1, 1, 1))

    c, t = tcam((-0.3, -11.4, 2.9), (-0.08, 0, 1.4), 64)
    shot(c, t, 1, (-0.3, -11.4, 2.9), (-0.08, 0, 1.4))
    shot(c, t, 120, (0.2, -10.8, 2.75), (-0.02, 0, 1.38))


# ---------- S3 ----------
def S3_pills():
    begin(90, studio=True)
    add("studio")
    tray, dark, red = mat("Mould steel", (0.62, 0.64, 0.68), 0.25, 1), mat("Mould hole", (0.06, 0.05, 0.05), 0.6), sauce()
    holes, TY = [-0.56, 0.0, 0.56], -0.7
    box("Mould", (0, TY, 0.18), (1.75, 0.75, 0.36), tray, bev=0.06)
    fills = []
    for x, f in zip(holes, (4, 10, 17)):
        cyl("Hole", (x, TY, 0.362), 0.23, 0.012, dark, bev=0)
        o = ball("Fill", (x, TY, 0.375), 0.001, red)
        for fr, s in ((1, (0.001,) * 3), (f, (0.001,) * 3), (f + 5, (0.21, 0.21, 0.075))):
            key(o, fr, sc=s)
        fills.append(o)

    b = add("ketchup_bottle", scale=0.82, rot=(180, 0, 0))
    nozzle_z, L = 1.05, 1.6 * 0.82
    for f, x, z in ((1, holes[0], nozzle_z), (6, holes[0], nozzle_z), (10, holes[1], nozzle_z), (13, holes[1], nozzle_z),
                    (17, holes[2], nozzle_z), (21, holes[2], nozzle_z), (29, 0.0, 6.0)):
        key(b.root, f, (x, TY, z + L))
    body = b["BOTTLE_body_pivot"]
    for f in (1, 7, 14):
        key(body, f, sc=(1.12, 0.6, 1))
        key(body, f + 4, sc=(1, 1, 1))
    stream = cyl("Stream", (0, TY, (nozzle_z + 0.38) / 2), 0.055, nozzle_z - 0.38, red, bev=0)
    for f, x in ((1, holes[0]), (6, holes[0]), (10, holes[1]), (13, holes[1]), (17, holes[2]), (21, holes[2])):
        key(stream, f, (x, TY, (nozzle_z + 0.38) / 2))
    shown([stream], 1, 21)

    JX, JY = 0.0, 0.75
    glass = mat("Jar glass", (0.75, 0.92, 1.0), 0.05, coat=1)
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22
    rim = mat("Jar rim", (0.85, 0.95, 1.0), 0.15, coat=1)
    cyl("Jar", (JX, JY, 0.72), 0.6, 1.4, glass, bev=0.08)
    tor("Jar lip", (JX, JY, 1.43), 0.58, 0.04, rim)
    tor("Jar foot", (JX, JY, 0.05), 0.57, 0.035, rim)

    pill_red = mat("Pill red", (0.82, 0.03, 0.015), 0.25, coat=0.8)
    for i, (x, f, end) in enumerate(zip(holes, (30, 39, 48), ((JX - 0.24, JY - 0.08, 0.18), (JX + 0.24, JY - 0.12, 0.18), (JX + 0.02, JY + 0.02, 0.4)))):
        o = ball(f"Pill{i}", (x, TY, 0.4), (0.23, 0.23, 0.15), pill_red)
        shown([o], f)
        shown([fills[i]], 1, f)
        key(o, f, (x, TY, 0.45))
        key(o, f + 4, ((x + JX) / 2, (TY + JY) / 2 - 0.15, 2.3), (R(160), R(40), 0))
        key(o, f + 8, (end[0], end[1], 2.0), (R(300), R(20), 0))
        key(o, f + 13, end, (R(360), 0, 0))
        key(o, f + 16, (end[0], end[1], end[2] + 0.16), (R(360), R(10), 0))
        key(o, f + 19, end, (R(360), 0, 0))

    c, t = tcam((0, -5.5, 3.7), (0, 0, 0.75), 50)
    shot(c, t, 1, (-0.25, -5.7, 3.8), (-0.04, 0, 0.75))
    shot(c, t, 30, (0, -5.6, 3.75), (0, 0, 0.75))
    shot(c, t, 90, (0.12, -5.3, 3.55), (0.02, 0, 0.75))


# ---------- S4 ----------
def S4_nakli():
    begin(120)
    cl, d, p = clinic_room()

    # the pill on the stand: two halves, and nothing inside
    red = mat("Pill red", (0.82, 0.03, 0.015), 0.25, coat=0.8)
    inside = mat("Pill empty", (0.16, 0.035, 0.02), 0.85)
    r, zc = 0.17, 1.045 + 0.145
    pill = empty("PILL", (STAND[0], STAND[1], zc))
    hemi("Pill bowl", (0, 0, 0), (r, r, r * 0.85), red, pill, (R(180), 0, 0), 0.015)
    hemi("Pill hollow", (0, 0, -0.004), (r * 0.97, r * 0.97, r * 0.82), inside, pill, (R(180), 0, 0), 0)
    top = empty("PILL_top", (0, 0, 0), pill)
    hemi("Pill cap", (0, 0, 0), (r, r, r * 0.85), red, top, (0, 0, 0), 0.015)
    hemi("Pill cap inside", (0, 0, -0.002), (r * 0.96, r * 0.96, r * 0.8), inside, top, (0, 0, 0), 0)
    for f, v in ((1, 0), (21, 0), (23, -6), (25, 6), (27, 0)):
        key(pill, f, rot=(0, R(v), 0))
    key(top, 27, (0, 0, 0), (0, 0, 0))
    key(top, 31, (0.16, 0, 0.26), (0, R(75), 0))
    key(top, 36, (0.29, -0.04, -0.01), (0, R(180), 0))
    key(top, 39, (0.3, -0.04, 0.02), (0, R(168), 0))
    key(top, 42, (0.3, -0.04, -0.01), (0, R(180), 0))

    for o in (d.root, p.root):  # the close-up is the pill alone; both are there for the wide shot
        hide(o, 1, True)
        hide(o, 46, False)

    # the patient: watching, frozen at the scratch, then gone
    rest = rest_of(p)
    frozen = dict(rest)
    frozen.update({"PATIENT_arm_L_pivot": (0, R(42), 0), "PATIENT_arm_R_pivot": (0, R(-42), 0),
                   "Patient_elbow_L_pivot": (R(-70), 0, 0), "Patient_elbow_R_pivot": (R(-70), 0, 0),
                   "PATIENT_body_pivot": (R(-5), 0, 0), "PATIENT_head_pivot": (R(-7), 0, 0),
                   "Patient_lid0_pivot": (-1.5, 0, 0), "Patient_lid1_pivot": (-1.5, 0, 0)})
    pose(p, 1, rest)
    pose(p, 29, rest)
    pose(p, 30, frozen)
    pose(p, 75, frozen)
    mouth = p["Patient_mouth_pivot"]
    for f, v in ((1, (1, 1, 0.4)), (29, (1, 1, 0.4)), (30, (1.05, 1, 1.15))):
        key(mouth, f, sc=v)

    # turns through the camera side to face the door, then sprints
    root = p.root
    for f, z in ((1, -28), (75, -28), (78, 45), (82, 166), (102, 166)):
        key(root, f, rot=(0, 0, R(z)))
    path = [(75, (0.75, 0, 0)), (80, (0.75, -0.1, 0.18)), (83, (0.85, 0.25, 0))]
    for i, f in enumerate(range(86, 103, 3)):
        y = 0.25 + (7.3 - 0.25) * ((f - 83) / 19)
        path.append((f, (0.85 + 1.65 * min(1, (y - 0.25) / 4), y, 0.22 if i % 2 == 0 else 0.02)))
    for f, v in path:
        key(root, f, v)
    for i, f in enumerate(range(80, 105, 3)):
        a, b = ("L", "R") if i % 2 == 0 else ("R", "L")
        for n, v in ((f"PATIENT_leg_{a}_pivot", -1.1), (f"Patient_knee_{a}_pivot", 1.3), (f"PATIENT_leg_{b}_pivot", 0.6), (f"Patient_knee_{b}_pivot", 1.2)):
            key(p[n], f, rot=(v, 0, 0))
        key(p["PATIENT_arm_L_pivot"], f, rot=(0.8 if a == "L" else -0.9, 0.35, 0))
        key(p["PATIENT_arm_R_pivot"], f, rot=(0.8 if a == "R" else -0.9, -0.35, 0))
    for side in "LR":
        for n in (f"PATIENT_leg_{side}_pivot", f"Patient_knee_{side}_pivot"):
            key(p[n], 1, rot=(0, 0, 0))
            key(p[n], 75, rot=(0, 0, 0))
        key(p[f"Patient_elbow_{side}_pivot"], 80, rot=(-1.5, 0, 0))
    key(p["PATIENT_body_pivot"], 80, rot=(0.25, 0, 0))
    hide(root, 101, True)  # behind the door

    door = cl["CLINIC_door_pivot"]
    for f, z in ((1, 0), (80, 0), (87, -104), (99, -100), (102, -70), (105, 0), (108, -5), (111, 0)):
        key(door, f, rot=(0, 0, R(z)))

    head = d["DOCTOR_head_pivot"]
    for f, z in ((1, 8), (31, 8), (36, 14), (80, 14), (90, -8), (99, -20)):
        key(head, f, rot=(0, 0, R(z)))
    for k in (0, 1):
        b = d[f"Doctor_brow{k}_pivot"]
        x, y, z = b.location
        for f, v in ((1, z), (104, z), (108, z + 0.05)):
            key(b, f, (x, y, v))

    sx, sy = STAND
    c, t = tcam((sx, -3.8, 2.6), (sx, sy, 1.17), 64)  # one lens for the whole shot: the player has no zoom
    shot(c, t, 1, (sx + 0.1, -4.11, 2.75), (sx + 0.09, sy, 1.19))
    shot(c, t, 45, (sx + 0.13, -3.84, 2.6), (sx + 0.11, sy, 1.17))
    for f, pos, look in ((46, (0.15, -11.4, 3.0), (0.15, 0, 1.4)), (75, (0.2, -11.1, 2.95), (0.2, 0, 1.4)),
                         (100, (0.55, -11.1, 3.0), (0.55, 0.6, 1.45)), (120, (0.45, -11.0, 2.95), (0.45, 0.6, 1.45))):
        key(c, f, pos)
        key(t, f, look)


# ---------- S5 ----------
def S5_fail():
    begin(90, studio=True)
    studio_colour(add("studio"), (0.33, 0.012, 0.03), (0.9, 0.3, 0.22))
    add("ketchup_bottle", scale=2.0)
    ink, paper = mat("Fail ink", (0.55, 0.0, 0.0), 0.5), mat("Fail paper", (1, 0.96, 0.88), 0.55)

    def fail(name, parent, y):
        objs = [box(name + " paper", (0, y, 0), (1.85, 0.04, 0.92), paper, parent, bev=0.015)]
        for z in (-0.37, 0.37):
            objs.append(box(name + " bar", (0, y - 0.03, z), (1.68, 0.02, 0.07), ink, parent, bev=0.008))
        for x in (-0.81, 0.81):
            objs.append(box(name + " bar", (x, y - 0.03, 0), (0.07, 0.02, 0.8), ink, parent, bev=0.008))
        objs.append(txt(name + " word", "FAIL", (0, y - 0.04, 0), 0.68, ink, parent, ex=0.012, bev=0.012))
        return objs

    mark = empty("MARK", (0, -0.72, 1.2), rot=(0, R(-10), 0))
    shown(fail("Mark", mark, 0), 15)
    stamp = empty("STAMP", (0, -0.95, 6), rot=(0, R(-10), 0))
    wood, rubber = mat("Stamp wood", (0.35, 0.16, 0.06), 0.4, coat=0.4), mat("Stamp rubber", (0.04, 0.03, 0.03), 0.7)
    box("Stamp rubber", (0, 0.03, 0), (2.05, 0.16, 1.08), rubber, stamp, bev=0.03)
    box("Stamp block", (0, -0.1, 0), (2.0, 0.14, 1.02), wood, stamp, bev=0.05)
    cyl("Stamp neck", (0, -0.05, 0.75), 0.17, 0.5, wood, stamp)
    ball("Stamp knob", (0, -0.05, 1.15), 0.32, wood, stamp)
    for f, z, y in ((1, 6.5, -1.6), (9, 5.4, -1.6), (15, 1.2, -0.82), (21, 1.2, -0.82), (25, 1.5, -1.5), (36, 6.8, -1.6)):
        key(stamp, f, (0, y, z))

    c, t = tcam((0, -10.0, 2.2), (0, 0, 1.45), 50)
    shot(c, t, 1, (0, -10.0, 2.2), (0, 0, 1.45))
    shot(c, t, 90, (0, -9.2, 2.1), (0, 0, 1.4))


# ---------- the terrace (S6 to S8) ----------
def terrace_scene():
    add("terrace")
    fr = add("fries_pile", loc=FRIES_AT, scale=FS)
    g = add("guttu", loc=GUTTU_AT, rot=(0, 0, 14), scale=GS)
    expression(g, "smug")
    goggles_on(g)
    for o in [o for o in g.parts if o.name.startswith("Label text")]:  # placeholder lettering on the tiffin
        g.parts.remove(o)
        bpy.data.objects.remove(o)
    tiffin = g["DABBA_sponsor_slot"]
    tiffin.parent = None
    tiffin.location, tiffin.scale = (-1.75, 0.8, 0), (GS,) * 3
    bpy.context.view_layer.update()
    return fr, g


def wing_to(g, direction):
    """Wing_L rotation that points it along a world direction."""
    local = g.root.rotation_euler.to_matrix().inverted() @ Vector(direction)
    return aim(g["Wing_L_pivot"], local)


GRIP_DIR, NOZZLE_DIR, BS = (0.75, -0.45, 0.5), Vector((0.45, 0.42, 0.79)).normalized(), 0.6


def grip_point(g):
    """Where the wing tip holds the bottle (the middle of its body)."""
    pivot = g.root.matrix_world @ g["Wing_L_pivot"].location
    return pivot + Vector(GRIP_DIR).normalized() * 0.9 * GS


def bottle_pose(at, way):
    way = Vector(way).normalized()
    return tuple(at - way * 0.6 * BS), aim(None, way)


def squirt(at, f0, step, f_end=None):
    """An arc of ketchup from the held bottle's nozzle to the top of the fries, growing from frame f0."""
    start = at + NOZZLE_DIR * (1.0 * BS)
    mid = (start + TIP) / 2 + Vector((0, 0, 2.1))
    pts = [start.lerp(mid, i / 30).lerp(mid.lerp(TIP, i / 30), i / 30) for i in range(31)]
    m = sauce()
    for i in range(0, 30, 3):
        k = i // 3
        parts = [tube(f"Squirt{k}", pts[i : i + 4], 0.065, m), ball(f"Squirt end{k}", tuple(pts[i + 3]), 0.068, m, seg=16)]
        shown(parts, f0 + int(k * step), f_end + k if f_end else None)


def empty_bottle():
    e = add("ketchup_bottle", loc=(-2.2, -1.05, 0.2), rot=(0, 90, 24), scale=BS)
    e["BOTTLE_body_pivot"].scale = (1.05, 0.65, 1)


# ---------- S6 ----------
def S6_fries():
    begin(120)
    fr, g = terrace_scene()
    at = grip_point(g)
    b = add("ketchup_bottle", scale=BS)
    up, rot_up = bottle_pose(at, (0.1, -0.05, 1))
    pour, rot_pour = bottle_pose(at, NOZZLE_DIR)
    for f, loc, rot in ((1, up, rot_up), (20, up, rot_up), (28, pour, rot_pour), (100, pour, rot_pour), (112, up, rot_up)):
        key(b.root, f, loc, rot)
    body = b["BOTTLE_body_pivot"]
    key(body, 27, sc=(1, 1, 1))
    for i, f in enumerate(range(30, 101, 7)):
        key(body, f, sc=(1.12, 0.6, 1) if i % 2 == 0 else (1.08, 0.72, 1))
    key(body, 104, sc=(1.08, 0.65, 1))
    w = g["Wing_L_pivot"]
    key(w, 1, rot=wing_to(g, GRIP_DIR))
    squirt(at, 29, 1, 101)

    k = fr["FRIES_ketchup_pivot"]
    for f, s in ((1, (0, 0, 0)), (38, (0.001, 0.001, 0.001)), (52, (0.8, 0.8, 0.25)), (76, (1, 1, 0.6)), (104, (1, 1, 1))):
        key(k, f, sc=s if s[0] else (0.001,) * 3)

    head = g["Head_pivot"]
    for f, v in ((1, (0, 0, R(-6))), (14, (0, 0, R(-6))), (28, (R(-8), 0, R(22))), (100, (R(-6), 0, R(22))), (116, (0, 0, R(0)))):
        key(head, f, rot=v)

    c, t = tcam((0.3, -13.4, 4.5), (0.15, 0, 1.95), 57)
    shot(c, t, 1, (0.4, -13.8, 4.6), (0.05, 0, 1.95))
    shot(c, t, 120, (-0.2, -12.9, 4.3), (0.0, 0, 1.9))


# ---------- S7 ----------
def S7_one_fry():
    begin(90)
    fr, g = terrace_scene()
    empty_bottle()
    g["Wing_L_pivot"].rotation_euler = wing_to(g, (0.75, -0.45, -0.35))  # the other wing hangs still
    w = g["Wing_R_pivot"]
    eat_dir = Vector((0.1, -0.74, 0.44)).normalized()        # in Guttu's own directions
    eat = aim(w, eat_dir)
    low = aim(w, (-0.75, -0.6, 0.05))
    for f, v in ((1, low), (11, low), (27, eat), (44, eat), (60, aim(w, (-0.35, -0.85, 0.05)))):
        key(w, f, rot=v)

    # a single big fry from the wing tip to the beak, set up in the eating pose
    gold = mat("One fry", (1.0, 0.68, 0.12), 0.34, coat=0.45)
    tip = w.location + eat_dir * 0.85
    beak = Vector((0.02, -0.86, 2.2))
    q = Vector((0, 0, 1)).rotation_difference(eat_dir)
    way = beak - tip
    L = way.length + 0.2
    for name, length, f0, f1 in (("Fry whole", L, 1, 30), ("Fry bitten", L * 0.62, 30, None)):
        d = way.normalized()
        o = box(name, (0, 0, 0), (0.19, 0.19, length), gold, w, bev=0.045)
        o.location = q.inverted() @ (tip + d * (length / 2 - 0.15) - w.location)
        o.rotation_euler = (q.inverted() @ d.to_track_quat("Z", "Y")).to_euler()
        shown([o], f0, f1)

    head = g["Head_pivot"]
    for f, v in ((1, (0, 0, R(4))), (18, (0, 0, R(4))), (26, (R(-8), 0, R(0))), (30, (R(9), 0, 0)), (38, (0, 0, 0)), (60, (0, R(5), R(-6)))):
        key(head, f, rot=v)
    bt = g["Beak_top_pivot"]
    x = bt.rotation_euler.x
    for f, a in ((1, x), (23, x), (27, x - R(22)), (30, x + R(2)), (34, x - R(9)), (37, x)):
        key(bt, f, rot=(a, 0, 0))
    lo = g["Beak_low_pivot"]
    x = lo.rotation_euler.x
    for f, a in ((1, x), (23, x), (27, x + R(26)), (30, x), (34, x + R(10)), (37, x)):
        key(lo, f, rot=(a, 0, 0))
    mouth = g.root.matrix_world @ beak
    for i, (dx, dz) in enumerate(((-0.45, -0.1), (0.35, 0.15), (-0.2, -0.45), (0.45, -0.3), (-0.4, 0.25))):
        o = box(f"Crumb{i}", tuple(mouth), (0.06, 0.06, 0.06), gold, bev=0.015)
        shown([o], 30, 41)
        key(o, 30, tuple(mouth), (0, 0, 0))
        key(o, 40, (mouth.x + dx, mouth.y - 0.2, mouth.z + dz - 0.35), (R(90 + 40 * i), R(60), 0))

    look = (-1.3, -0.6, 1.1)
    c, t = tcam((-0.5, -10.8, 3.0), (-0.85, -0.3, 1.6), 50)
    shot(c, t, 1, (-0.5, -10.8, 3.0), (-0.8, -0.3, 1.6))
    shot(c, t, 90, (-1.15, -7.3, 2.0), look)


# ---------- S8 ----------
def S8_double_dose():
    begin(60)
    fr, g = terrace_scene()
    empty_bottle()
    heap = fr["FRIES_heap_pivot"]
    for i, f in enumerate(range(1, 30, 2)):
        a = R(2.6) * (1 if i % 2 else -1)
        key(heap, f, rot=(a * 0.5, a, 0), sc=(1, 1, 1.035 if i % 2 else 0.975))
    key(heap, 31, rot=(0, 0, 0), sc=(1, 1, 1))

    at = grip_point(g)
    b = add("ketchup_bottle", scale=BS)
    stand = Vector((-0.3, -1.35, 0))
    pour, rot_pour = bottle_pose(at, NOZZLE_DIR)
    for f, loc, rot in ((1, tuple(stand), (0, 0, 0)), (30, tuple(stand), (0, 0, 0)), (37, tuple(stand.lerp(Vector(pour), 0.55) + Vector((0, 0, 0.35))), (0, R(8), 0)),
                        (43, pour, rot_pour)):
        key(b.root, f, loc, rot)
    body = b["BOTTLE_body_pivot"]
    for f, s in ((1, (1, 1, 1)), (43, (1, 1, 1)), (46, (1.12, 0.6, 1))):
        key(body, f, sc=s)
    w = g["Wing_L_pivot"]
    low, high = wing_to(g, (0.7, -0.55, -0.45)), wing_to(g, GRIP_DIR)
    for f, v in ((1, wing_to(g, (0.8, -0.1, 0.2))), (22, wing_to(g, (0.8, -0.1, 0.2))), (30, low), (43, high)):
        key(w, f, rot=v)
    squirt(at, 45, 1.2)

    head = g["Head_pivot"]
    for f, v in ((1, (0, 0, 0)), (28, (0, 0, 0)), (36, (R(7), 0, R(16))), (46, (R(-4), 0, R(8)))):
        key(head, f, rot=v)

    pos, look = Vector((-0.25, -12.8, 4.2)), Vector((-0.12, 0, 1.75))
    c, t = tcam(tuple(pos), tuple(look), 54)
    shot(c, t, 1, tuple(pos), tuple(look))
    end = pos.lerp(look, 0.03)
    shot(c, t, 60, tuple(end), tuple(look))
    # cut to black at source frame 58 (blend frame 59), mid-squeeze
    way = (look - end).normalized()
    black = box("Black", tuple(end + way * 0.6), (3, 0.01, 3), mat("Black", (0, 0, 0), 1, metal=1), bev=0)
    black.rotation_euler = way.to_track_quat("Y", "Z").to_euler()
    shown([black], 59)


SHOTS = [S1_rx, S2_clinic, S3_pills, S4_nakli, S5_fail, S6_fries, S7_one_fry, S8_double_dose]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)
