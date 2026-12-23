"""Reads episode.json. Every tool uses this for timing, so they always agree.

Two clocks:
  source frame  = the frame inside a scene .blend file (animation, hits, sound effects)
  output frame  = the frame in the finished video (blinks, lengths)
A shot's "timing" list joins them: [[output, source], ...]. That is how a shot is stretched to fit a voice
clip without touching Blender.
"""
import json
from pathlib import Path


class Episode:
    def __init__(self, folder):
        self.dir = Path(folder)
        self.d = json.loads((self.dir / "episode.json").read_text(encoding="utf8"))
        self.fps = self.d.get("fps", 30)
        self.shots = {s["id"]: s for s in self.d["shots"]}
        self.length = {k: s["timing"][-1][0] for k, s in self.shots.items()}
        self.start, t = {}, 0
        for k in self.shots:
            self.start[k] = t / self.fps
            t += self.length[k]
        self.frames, self.seconds = t, t / self.fps
        self.lines = self.d["lines"]
        self.build = self.dir / "build"
        self.build.mkdir(exist_ok=True)

    def out(self, shot, source):
        """Source frame to output frame within a shot."""
        p = self.shots[shot]["timing"]
        for (o0, s0), (o1, s1) in zip(p, p[1:]):
            if source <= s1:
                return o0 + (o1 - o0) * (source - s0) / (s1 - s0) if s1 > s0 else o0
        return p[-1][0]

    def line_time(self, k):
        l = self.lines[k]
        return self.start[l["shot"]] + l["at"] / self.fps

    def time(self, spec):
        """[shot, source frame] or [line, seconds into the line]; a third number adds seconds."""
        who, x, *plus = spec
        t = self.start[who] + self.out(who, x) / self.fps if who in self.shots else self.line_time(who) + x
        return t + (plus[0] if plus else 0)
