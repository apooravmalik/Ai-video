"""Captions, and the final assembly of frames + captions + sound.

In episode.json, *stars* make a word yellow and +plus signs+ make it green.
"""

import json, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from timeline import Episode
from pathlib import Path

FONT = str(Path(__file__).resolve().parent.parent / "assets/fonts/Baloo2-ExtraBold.ttf")
WHITE, YELLOW, GREEN, ORANGE, INK = (255, 255, 255), (255, 208, 40), (125, 255, 115), (255, 150, 40), (18, 19, 31)


# Clear of the buttons and text on both Instagram Reels and YouTube Shorts, on a 1080 x 1920 frame
SAFE = {"left": 65, "right": 888, "top": 288, "bottom": 1248}


def fit_safe(parts, height, size, tilt=0):
    """Shrink and move one caption so that it stays inside SAFE, also while it pops in at 110%."""
    half = min(540 - SAFE["left"], SAFE["right"] - 540) / 1.1
    lean = 0.12 * size if tilt else 0
    while sum(ImageFont.truetype(FONT, size).getlength(t) for t, _ in parts) / 2 + size * 0.11 + lean > half:
        size -= 2
    edge = size * 0.8 + (half * 0.15 if tilt else 0)
    return min(max(height * 1920, SAFE["top"] + edge), SAFE["bottom"] - edge) / 1920, size


def words(s):
    out = []
    for part in re.findall(r"\*[^*]+\*|\+[^+]+\+|[^*+]+", s):
        out.append((part.strip("*"), YELLOW) if part[0] == "*" else (part.strip("+"), GREEN) if part[0] == "+" else (part, WHITE))
    return out


def events(ep):
    """Every caption as (start, end, [(text, colour)], height 0-1, size, tilt, pops in)."""
    E = []
    for k, l in ep.lines.items():
        t, c = ep.line_time(k), l.get("captions", [])
        c = [(a / l.get("speed", 1), text) for a, text in c]  # caption times are written for the clip as recorded
        for (a, text), (b, _) in zip(c, c[1:]):
            if text:
                E.append((t + a, t + b, words(text), l.get("height", 0.74), l.get("size", 116), 0, True))
    for w in ep.d.get("sound_words", []):
        t = ep.time(w["at"])
        E.append(
            (t, t + w.get("seconds", 0.5), [(w["text"], ORANGE)], w.get("height", 0.14), w.get("size", 150), w.get("tilt", -5), w.get("pop", True))
        )
    if ep.d.get("safe_zone"):
        E = [(a, b, p, *fit_safe(p, y, s, r), r, pop) for a, b, p, y, s, r, pop in E]
    return E


def draw(parts, size, width, side=60):
    """One caption picture, shrunk until `side` pixels stay free on each edge."""
    font = ImageFont.truetype(FONT, size)
    while sum(font.getlength(t) for t, _ in parts) > width - 2 * side:
        size -= 4
        font = ImageFont.truetype(FONT, size)
    st = round(size * 0.11)
    im = Image.new("RGBA", (int(sum(font.getlength(t) for t, _ in parts)) + 4 * st + 40, int(size * 1.7) + 4 * st), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for dy, shadow in ((round(size * 0.07), True), (0, False)):
        x = 2 * st + 20
        for t, colour in parts:
            d.text((x, st + dy), t, font=font, fill=INK if shadow else colour, stroke_width=st, stroke_fill=INK)
            x += font.getlength(t)
    return im


class Captions:
    def __init__(self, ep, size=(1080, 1920)):
        self.w, self.h = size
        # "reel_safe": keep words clear of Instagram's right-hand buttons, top bar and bottom text
        safe = ep.d.get("reel_safe", False)
        side = 160 if safe else 60
        self.items = [
            (a, b, draw(p, s, self.w, side), min(max(y, 0.16), 0.68) if safe else y, r, pop) for a, b, p, y, s, r, pop in events(ep)
        ]

    def on(self, im, t):
        for a, b, pic, y, tilt, pop in self.items:
            if a <= t < b:
                u = int((t - a) * 30)
                k = [0.62, 0.95, 1.1, 1.04][u] if u < 4 and pop else 1  # pop in
                q = pic.resize((int(pic.width * k), int(pic.height * k)), Image.LANCZOS)
                if tilt:
                    q = q.rotate(tilt, Image.BICUBIC, expand=True)
                im.paste(q, ((self.w - q.width) // 2, int(self.h * y) - q.height // 2), q)
        return im


# The maker's standard for every episode: one file that suits Instagram Reels and YouTube Shorts.
EXPORT = """-vf scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709
-color_range tv -color_primaries bt709 -color_trc bt709 -colorspace bt709
-c:v libx264 -profile:v high -level:v 4.2 -pix_fmt yuv420p -preset slow -b:v 11M -maxrate 12M -bufsize 12M
-g 60 -keyint_min 60 -sc_threshold 0 -flags +cgop
-c:a aac -b:a 192k -ar 48000 -ac 2""".split()  # -g 60 is a keyframe every 2 seconds at 30 frames a second


def finish(ep, name):
    cap, out = Captions(ep), ep.build / name
    tmp = out.with_name("part_" + name)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(ep.fps), "-i", "-"]
    cmd += ["-i", str(ep.build / "mix.wav"), "-map", "0:v", "-map", "1:a", *EXPORT]
    p = subprocess.Popen(cmd + ["-shortest", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    for i in range(ep.frames):
        im = Image.open(ep.build / f"frames/{i:04d}.jpg").convert("RGB")
        p.stdin.write(cap.on(im, (i + 0.5) / ep.fps).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    tmp.replace(out)
    print("VIDEO", out)


def sheet(ep, folder="check", cols=12):
    """One picture showing the whole episode with captions, for a quick look."""
    files = sorted((ep.build / folder).glob("*.jpg"))
    cap, w = Captions(ep), 150
    im = Image.new("RGB", (cols * w, -(-len(files) // cols) * 267))
    for i, f in enumerate(files):
        p = cap.on(Image.open(f).convert("RGB").resize((1080, 1920)), (int(f.stem) + 0.5) / ep.fps)
        if ep.d.get("safe_zone"):  # shown on the contact sheet only, never in the video
            ImageDraw.Draw(p).rectangle([SAFE[k] for k in ("left", "top", "right", "bottom")], outline=GREEN, width=8)
        im.paste(p.resize((w - 2, 265)), (i % cols * w, i // cols * 267))
    im.save(ep.build / "contact_sheet.jpg", quality=90)
    print("SHEET", ep.build / "contact_sheet.jpg")
