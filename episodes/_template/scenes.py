"""Shots for this episode, built from script.md and build_sheet.md.

The two shots below are placeholders that prove the setup works. Replace them.
Frame numbers here are SOURCE frames (30 per second). Models: library/README.md. How to animate: PLAYBOOK.md.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *


def S1_character():
    """Placeholder: a character on a set, camera pushing in."""
    begin(75)
    add("terrace")
    g = add("guttu")
    expression(g, "smug")
    c, t = tcam((-0.6, -9, 2.0), (0, 0, 1.8), 50)
    key(c, 1, (-0.6, -9, 2.0))
    key(c, 75, (-0.2, -7, 2.2))


def S2_studio():
    """Placeholder: an object in the grid studio."""
    begin(75, studio=True)
    add("studio")
    add("scale")
    c, t = tcam((0.8, -9.2, 2.6), (0, 0, 1.6), 45)
    key(c, 1, (0.8, -9.2, 2.6))
    key(c, 75, (-0.5, -8.8, 2.4))


SHOTS = [S1_character, S2_studio]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)
