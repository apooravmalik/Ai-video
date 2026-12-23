"""Episode 1: Kya hazaar kabootar ek auto utha sakte hain?

Each function builds one shot from library models. Frame numbers here are SOURCE frames.
Run all:  python make.py ep01_kabooter scenes        One:  python make.py ep01_kabooter scenes S3
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *
from phone_ui import screen as draw_screen


def S1_hook():
    """Auto hanging in the sky from eleven panicking pigeons."""
    begin(75)
    rig = empty("LIFT_rig", (0, 0, 0))
    car = add("auto", loc=(0, 0, 0.1), rot=(5, -9, -40), parent=rig)
    random.seed(2)
    thread = mat("String", (0.96, 0.93, 0.85), 0.8)
    corners = [Vector(p) for p in [(-0.5, -0.7, 1.95), (0.6, -0.5, 2.0), (-0.5, 0.7, 1.9), (0.6, 0.6, 1.95)]]
    spots = [(-1.35, -0.4, 3.5), (-0.7, -0.9, 3.95), (0, -0.6, 3.55), (0.7, -0.9, 3.9), (1.35, -0.3, 3.45), (-1.0, 0.4, 4.5)]
    spots += [(-0.3, -0.1, 4.6), (0.45, 0.2, 4.45), (1.1, 0.4, 4.55), (-1.5, 0.6, 2.9), (1.55, 0.5, 2.95)]
    for i, p in enumerate(spots):
        pigeon(f"Hook pigeon {i + 1}", p, 0.95, i * 1.7, (10, random.uniform(-15, 15), random.uniform(-35, 35)), rig)
        p = Vector(p)
        c = min(corners, key=lambda v: (v - p).length)
        tube(f"String {i + 1}", [tuple(p - Vector((0, 0, 0.1))), tuple((p + c) / 2 - Vector((0, 0, 0.03))), tuple(c)], 0.012, thread, rig)
    for f, z, a in [(1, -0.15, -4), (18, 0.15, 4), (36, -0.1, -5), (54, 0.2, 5), (75, -0.35, -7)]:
        key(rig, f, (0, 0, z), (0, R(a), 0))
    for f in range(1, 76, 6):
        key(car["DRIVER_head_pivot"], f, rot=(0, R(-5 if f % 12 == 1 else -23), 0))
    for side in "LR":
        arm = car[f"DRIVER_arm_{side}_pivot"]
        b = arm.rotation_euler.copy()
        for f in range(1, 76, 8):
            key(arm, f, rot=(b.x, b.y + (0.35 if f % 16 == 1 else -0.35), b.z))
    add("skyline", loc=(0, 0, -9.5))
    for x, z in [(-5.5, 8), (6, 11), (1, 14)]:
        add("cloud", loc=(x, 30, z))
    c, t = tcam((-0.4, -10.5, 1.2), (0.05, 0, 2.15), 48)
    key(c, 1, (-0.4, -10.5, 1.2))
    key(c, 75, (0.5, -8.8, 1.7))


def S2_expert():
    """Whip-zoom to Guttu's face, then the goggles snap down."""
    begin(60)
    add("terrace")
    g = add("guttu")
    expression(g, "smug")
    goggles_down(g, 43)
    head = g["Head_pivot"]
    key(head, 1, rot=(0, 0, R(-25)))
    key(head, 10, rot=(R(-5), 0, 0))
    key(head, 38, rot=(R(-7), R(4), 0))
    key(head, 43, rot=(R(9), 0, 0))
    key(head, 48, rot=(R(-4), 0, 0))
    c, t = tcam((-0.6, -9, 2.0), (0, 0, 1.7), 50)
    key(c, 1, (-0.6, -9, 2.0))
    key(c, 9, (-0.25, -5.6, 2.35))
    key(c, 60, (-0.1, -5.0, 2.4))
    key(t, 1, (0, 0, 1.7))
    key(t, 9, (0, 0, 2.32))


def S3_fact():
    """Pigeon on a scale takes off with a 35 g weight."""
    begin(165, studio=True)
    add("studio")
    s = add("scale")
    empty_scale = txt("LED empty", "0 g", (0, -1.15, 0.2), 0.3, s["LED"].data.materials[0], ex=0.005, bev=0)
    hide(s["LED"], 1, False)
    hide(s["LED"], 75, True)
    hide(empty_scale, 1, True)
    hide(empty_scale, 75, False)
    rig = empty("PIGEON_rig", (0, 0, 0))
    pigeon("Hero pigeon", (0, 0, 0), 2.7, 0, (0, 0, -14), rig, "high")
    w = add("weight", parent=rig)
    key(w.root, 1, sc=0.001)
    key(w.root, 78, sc=0.001)
    key(w.root, 84, sc=1.12)
    key(w.root, 88, sc=1)
    for f, z in [(1, 0.98), (60, 0.98), (80, 2.6), (100, 2.45), (120, 2.65), (142, 2.5), (165, 2.62)]:
        key(rig, f, (0, 0, z))
    pop_in(label("10%", (0, 1.2, 4.75), 1.35), 84)
    c, t = tcam((0.6, -9.5, 2.4), (0, 0, 1.9), 45)
    key(c, 1, (0.9, -9.0, 2.6))
    key(c, 165, (-0.5, -9.6, 2.3))
    key(t, 1, (0, 0, 1.8))
    key(t, 90, (0, 0, 2.4))


def S4_problem():
    """The auto drops on a seesaw and fires the pigeon out of the picture."""
    begin(90, studio=True)
    studio_colour(add("studio"), (0.55, 0.10, 0.16), (1, 0.5, 0.4))
    plank = add("seesaw")["SEESAW_pivot"]
    for f, a in [(1, -14), (26, -14), (29, 15), (33, 11), (37, 14)]:
        key(plank, f, rot=(0, R(a), 0))
    p = pigeon("Hero pigeon", (-1.7, 0, 0.62), 2.0, 0, (0, 0, -10), None, "high")
    key(p, 1, (-1.7, 0, 0.62), (0, 0, R(-10)))
    key(p, 26, (-1.7, 0, 0.62), (0, 0, R(-10)))
    key(p, 36, (-1.15, -0.6, 3.7), (R(160), R(40), R(30)))
    key(p, 46, (-0.6, -2.5, 8), (R(500), R(100), R(60)))
    car = add("auto", scale=0.95)
    for f, z in [(1, 9.3), (16, 9.3), (28, 0.48), (32, 0.8), (36, 0.48)]:
        key(car.root, f, (1.0, 0, z), (0, R(14), R(-28)))
    pop_in(label("362 kg!", (0, 1.4, 4.6), 1.0), 36)
    dust((1.2, 0, 0.15), 27)
    c, t = tcam((0, -10.6, 2.4), (0, 0, 2.25), 36)
    key(c, 1, (0, -10.6, 2.4))
    key(c, 90, (0.3, -9.9, 2.3))
    for f, z in [(27, 0), (29, 0.18), (31, -0.12), (33, 0.06), (36, 0)]:  # impact shake
        key(t, f, (0, 0, 2.25 + z))


def S5_answer():
    """The counter spins to 10,343 and Guttu slowly turns to camera."""
    begin(90, studio=True)
    studio_colour(add("studio"), (0.22, 0.12, 0.5), (0.65, 0.5, 1))
    count(add("counter", loc=(0, 1.3, 4.3)), 1000, 10343, 6, 50)
    g = add("guttu")
    expression(g, "shock")
    head = g["Head_pivot"]
    key(head, 1, rot=(R(-14), 0, R(24)))
    key(head, 58, rot=(R(-14), 0, R(24)))
    key(head, 72, rot=(0, 0, 0))
    key(head, 80, rot=(R(4), R(7), 0))
    c, t = tcam((0, -11.8, 2.8), (0, 0, 2.7), 42)
    key(c, 1, (0, -11.8, 2.8))
    key(c, 60, (0, -11.2, 2.8))
    key(c, 72, (-0.1, -10.4, 2.9))


def S6_kabooter():
    """Grain, the flock spells KABOOT-ER, the phone pops up, the auto flies off."""
    begin(135)
    sky = add("terrace")
    for o in sky.all("Cloud"):  # keep the sky clear behind the letters
        bpy.data.objects.remove(o)
    g = add("guttu", loc=(-0.75, 0.2, 0), rot=(0, 0, 8), scale=0.72)
    expression(g, "idea")
    dabba_open(g, 8)
    random.seed(5)
    bajra = mat("Bajra", (0.95, 0.72, 0.25), 0.7)
    for i in range(70):
        a = Vector((-1.6, 0, 0.75))
        b = a + Vector((random.uniform(-0.7, 1.6), random.uniform(-1.6, 0.4), random.uniform(1.5, 3.3)))
        o, f = ball(f"Grain{i}", tuple(a), 0.028, bajra, seg=8), 9 + random.randint(0, 5)
        key(o, f, tuple(a), sc=0.001)
        key(o, f + 1, sc=0.028)
        key(o, f + 10, tuple(b))
        key(o, f + 24, (b.x + (b.x - a.x) * 0.5, b.y, 0.03))
    flock_text(["KABOOT", "-ER"])
    car = add("auto")
    for f, z, a in [(1, 0, 0), (78, 0, 0), (86, 0.5, 8), (92, 0.35, -6), (100, 1.3, 6), (112, 2.6, -8), (135, 13, 10)]:
        key(car.root, f, (1.15, 1.3, z), (0, R(a), R(-38)))
    lift = empty("LIFT_flock", (0, 0, 2.1), car.root)
    random.seed(3)
    for i in range(16):
        at = (random.uniform(-0.7, 0.7), random.uniform(-0.9, 1.1), random.uniform(-0.3, 0.5))
        pigeon(f"Lift pigeon {i + 1}", at, 0.75, i * 1.3, (0, 0, random.uniform(-40, 40)), lift)
    key(lift, 1, (7, 3, 9))
    key(lift, 68, (7, 3, 9))
    key(lift, 82, (0, 0, 2.1))
    c, t = tcam((0, -8.6, 1.25), (0, 0, 2.75), 36)
    key(c, 1, (0, -7.2, 1.3))
    key(c, 26, (0, -7.2, 1.3))
    key(c, 42, (0, -8.6, 1.25))
    for f, p in [(1, (-0.3, 0, 1.75)), (26, (-0.3, 0, 1.75)), (42, (0, 0, 4.95)), (72, (0, 0, 4.95)), (82, (0, 0, 2.75)), (112, (0, 0, 2.75)), (135, (0, 0, 4.6))]:
        key(t, f, p)
    draw_screen(HERE / "ui/ride.png", [("title", "Your ride is\narriving!"), ("number", "DRIVERS", "10,343"), ("alert", "Surge pricing", "2 kg bajra")], "UDO!")
    ph = add("phone", parent=c, scale=0.82)  # parented to the camera: x right, y up, -z away
    screen(ph, HERE / "ui/ride.png")
    key(ph.root, 1, (0.75, -4, -5), (R(-90), 0, 0))
    key(ph.root, 76, (0.75, -4, -5), (R(-90), 0, 0))
    key(ph.root, 84, (-0.8, -1.42, -5), (R(-90), 0, R(8)))
    key(ph.root, 112, (-0.8, -1.42, -5))
    key(ph.root, 122, (-0.72, -4.2, -5))


def S7_loop():
    """Stuck on a mobile tower. Splat on the kadhai, splat on one star, punchline."""
    begin(105)
    add("tower")
    tip = empty("AUTO_balance", (0.5, 0.15, 0.1))
    add("auto", loc=(0, 0, 0.05), rot=(0, 0, -50), parent=tip)
    for f, a in [(1, 10), (18, -6), (36, 7), (54, -5), (75, 5), (105, -3)]:
        key(tip, f, rot=(0, R(a), 0))
    g = add("guttu", loc=(-1.05, -0.45, 0.11), rot=(0, 0, 8), scale=0.55)
    expression(g, "smug")
    s1 = add("splat", loc=(0.2, -0.36, 0.24), rot=(52, 14, 0), parent=g["Kadhai_pivot"])
    s1.root.name = "SPLAT_kadhai"
    for f, z in [(1, 0.001), (20, 0.001), (22, 1.05), (25, 0.8)]:
        key(s1.root, f, sc=z)
    add("skyline", loc=(0, 0, -13.5))
    for x, z in [(-5.5, 6), (6, 9.5), (0, 12)]:
        add("cloud", loc=(x, 30, z))
    c, t = tcam((-0.3, -10.5, 1.6), (-0.1, 0, 1.0), 45)
    key(c, 1, (0.6, -12.5, 2.8))
    key(c, 28, (-0.2, -9.6, 1.5))
    key(c, 105, (-0.3, -8.9, 1.4))
    key(t, 1, (0, 0, 0.8))
    key(t, 28, (-0.1, 0, 1.0))
    draw_screen(HERE / "ui/rate.png", [("title", "Rate your ride"), ("stars", 0), ("alert", "Drop location:", "Mobile tower")], "SUBMIT")
    ph = add("phone", parent=c)
    screen(ph, HERE / "ui/rate.png")
    key(ph.root, 1, (0.55, -4, -5), (R(-90), 0, R(-6)))
    key(ph.root, 32, (0.55, -4, -5))
    key(ph.root, 40, (0.62, -1.0, -5))
    s2 = add("splat", loc=(-0.268, -0.055, 0.16), rot=(90, 0, 0), parent=ph)
    s2.root.name = "SPLAT_one_star"
    for f, z in [(1, 0.001), (54, 0.001), (56, 0.42), (59, 0.32)]:
        key(s2.root, f, sc=z)


SHOTS = [S1_hook, S2_expert, S3_fact, S4_problem, S5_answer, S6_kabooter, S7_loop]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)
