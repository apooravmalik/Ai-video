"""New episode. Four short shots that already work: change them, copy them, add more.

Frame numbers here are SOURCE frames (30 per second). Models: library/README.md. Commands: PLAYBOOK.md.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *


def S1_hook():
    """The strangest picture of the episode, in the first second."""
    begin(75)
    add("skyline", loc=(0, 0, -9.5))
    add("cloud", loc=(-4, 30, 11))
    car = add("auto", loc=(0, 0, 1), rot=(0, 0, -40))
    for f, z, a in [(1, 1.0, -6), (25, 1.4, 6), (50, 1.0, -6), (75, 1.4, 6)]:
        key(car.root, f, (0, 0, z), (0, R(a), R(-40)))
    c, t = tcam((-0.4, -9.5, 1.6), (0, 0, 2.0), 48)
    key(c, 1, (-0.4, -9.5, 1.6))
    key(c, 75, (0.4, -8.0, 1.9))


def S2_expert():
    """Guttu claims to be an expert."""
    begin(60)
    add("terrace")
    g = add("guttu")
    expression(g, "smug")
    goggles_down(g, 43)
    c, t = tcam((-0.6, -9, 2.0), (0, 0, 1.7), 50)
    key(c, 1, (-0.6, -9, 2.0))
    key(c, 9, (-0.25, -5.6, 2.35))
    key(c, 60, (-0.1, -5.0, 2.4))
    key(t, 1, (0, 0, 1.7))
    key(t, 9, (0, 0, 2.32))


def S3_fact():
    """The one true fact, with one big number."""
    begin(90, studio=True)
    add("studio")
    set_text(add("scale"), "LED", "350 g")
    pigeon("Hero", (0, 0, 0.98), 2.7, detail="high")
    pop_in(label("10%", (0, 1.2, 4.2), 1.35), 40)
    c, t = tcam((0.8, -9.2, 2.6), (0, 0, 2.2), 45)
    key(c, 1, (0.8, -9.2, 2.6))
    key(c, 90, (-0.5, -8.8, 2.4))


def S4_punchline():
    """It goes wrong. The last line should lead back into the first."""
    begin(75)
    add("terrace")
    g = add("guttu")
    expression(g, "fail")
    s = add("splat", loc=(0.2, -0.36, 0.24), rot=(52, 14, 0), parent=g["Kadhai_pivot"])
    for f, z in [(1, 0.001), (12, 0.001), (14, 1.05), (17, 0.8)]:
        key(s.root, f, sc=z)
    c, t = tcam((-0.3, -6.5, 2.2), (0, 0, 2.1), 50)
    key(c, 1, (-0.3, -6.5, 2.2))
    key(c, 75, (-0.1, -5.6, 2.3))


SHOTS = [S1_hook, S2_expert, S3_fact, S4_punchline]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)
