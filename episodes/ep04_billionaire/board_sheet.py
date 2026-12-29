"""Lay the storyboard stills out as one JPG, in the style of docs/ep01_storyboard.jpg."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import math
H = Path(__file__).resolve().parent
FT = str(H.parents[1] / "assets/fonts/Baloo2-ExtraBold.ttf"); RS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(FT, s)
INK, RED, GREY, BG = (27, 31, 59), (200, 58, 44), (110, 100, 90), (252, 240, 220)
W, HH, G, TOP, TXT = 480, 853, 20, 150, 250
Y, Wh, Gr, Or = (255, 205, 50), (255, 255, 255), (110, 240, 110), (255, 150, 40)
P = [("1", "1 Hook", "0-3s", "Narrator: Billi ko rasgulla meetha lagega?", "Sound: none", [("rasgulla ", Y), ("meetha", Wh)], .72, 44, 0),
 ("2", "2 Expert", "3-5.5s", "Guttu: Bilkul. Main... expert hoon.", "Sound: none", [("Main... ", Wh), ("expert", Y)], .72, 44, 0),
 ("3A", "3A Broken gene", "5.5-9s", "Narrator: Nahi! Uska meetha pakadne wala gene hi toota hua hai.", "Sound: gene snap", [("gene ", Y), ("hi toota", Wh)], .84, 44, 0),
 ("3B", "3B Lick", "9-12s", "Narrator: Uske liye ye bas geela paneer hai.", "Sound: lick", [("geela ", Wh), ("paneer", Y)], .86, 44, 0),
 ("4", "4 Cash", "12-15s", "Narrator: Toh agar billi sau crore kha jaaye, toh wo ban jaayegi...", "Sound: gulps", [("ban ", Wh), ("jaayegi...", Y)], .82, 44, 0),
 ("5", "5 Bling pops", "15-15.6s", "(no line) Tiny silence, then 4 pops, a camera flash on each", "Sound: 4 rising pops, shutter clicks", None, 0, 0, 0),
 ("6", "6 The shout", "15.6-17.2s", "Narrator, full shout: BILLI-ONAIREEEEE!", "Sound: bass hit, shutter clicks", [("BILLI-ONAIREEEEE!", Or)], .84, 58, -4),
 ("7", "7 Cash burst", "17.2-18.5s", "(no line) Flashes keep going. Cut to black mid-burst", "Sound: cash register, shutter, thud, stop", [("CHING-CHING-CHING", Or), None, ("CHING-CHING!", Or)], .83, 56, -4)]
MUS = {"info": ("MUSIC: informational", (42, 120, 190)), "dip": ("MUSIC: silence", (90, 90, 100)), "pop": ("MUSIC: ROCK-POP DROP", (225, 50, 120))}
sheet = Image.new("RGB", (4 * W + 5 * G, TOP + 2 * (HH + TXT)), BG); d = ImageDraw.Draw(sheet)
d.text((G, 28), "EPISODE 4: BILLI-ONAIRE", font=F(72), fill=INK)
d.text((sheet.width - G, 66), "about 18.5 sec  |  9:16  |  rough models", font=F(34), fill=RED, anchor="ra")
FLASH = {"5": [(.10, .36, 1.0), (.90, .40, .7), (.33, .43, .45)], "6": [(.08, .30, .8), (.90, .27, 1.1), (.38, .44, .5)],
         "7": [(.09, .40, .8), (.30, .43, .45), (.90, .60, .9)]}      # x, y, size: bursts on the rooftops, never over a face
def flashes(im, spots):
    glow = Image.new("RGB", im.size); q = ImageDraw.Draw(glow); core = Image.new("RGB", im.size); k = ImageDraw.Draw(core)
    for fx, fy, s in spots:
        x, y = fx * W, fy * HH
        q.ellipse([x - 62 * s, y - 62 * s, x + 62 * s, y + 62 * s], fill=(190, 215, 255))
        for n in range(8):
            a = math.pi * n / 4 + .1; L = (120 if n % 2 == 0 else 62) * s; w = 7 * s
            k.polygon([(x + math.cos(a) * L, y + math.sin(a) * L), (x - math.sin(a) * w, y + math.cos(a) * w), (x + math.sin(a) * w, y - math.cos(a) * w)], fill=(255, 255, 255))
        k.ellipse([x - 20 * s, y - 20 * s, x + 20 * s, y + 20 * s], fill=(255, 255, 255))
    for l in (glow.filter(ImageFilter.GaussianBlur(26)), core.filter(ImageFilter.GaussianBlur(1.3))):
        im = ImageChops.screen(im, l)
    return im
def wrap(t, f, w):
    out = [""]
    for x in t.split():
        if d.textlength(out[-1] + " " + x, font=f) > w: out.append(x)
        else: out[-1] = (out[-1] + " " + x).strip()
    return out
for i, (k, name, tm, line, snd, cap, h, size, ang) in enumerate(P):
    x, y = G + (i % 4) * (W + G), TOP + (i // 4) * (HH + TXT)
    im = Image.open(H / f"build/board/{k}.png").convert("RGB").resize((W, HH))
    if k in FLASH: im = flashes(im, FLASH[k])
    if cap:
        rows, cur = [], []
        for c in cap:
            if c is None: rows.append(cur); cur = []
            else: cur.append(c)
        rows.append(cur)
        lay = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
        f = F(size)
        while max(sum(q.textlength(t, font=f) for t, _ in r) for r in rows) > W - 36: size -= 1; f = F(size)
        for n, r in enumerate(rows):
            cx = (W - sum(q.textlength(t, font=f) for t, _ in r)) / 2
            for t, c in r:
                q.text((cx, HH * h + n * size), t, font=f, fill=c, stroke_width=6, stroke_fill=(20, 18, 30), anchor="lm"); cx += q.textlength(t, font=f)
        for n, r in enumerate(rows):
            cx = (W - sum(q.textlength(t, font=f) for t, _ in r)) / 2
            for t, c in r: q.text((cx, HH * h + n * size), t, font=f, fill=c, anchor="lm"); cx += q.textlength(t, font=f)
        lay = lay.rotate(ang and -ang, resample=Image.BICUBIC, center=(W / 2, HH * h))
        im.paste(lay, (0, 0), lay)
    sheet.paste(im, (x, y)); ty = y + HH + 8
    d.text((x, ty), name, font=F(34), fill=INK); d.text((x + W, ty + 6), tm, font=F(27), fill=RED, anchor="ra"); ty += 48
    for l in wrap(line, F(25), W): d.text((x, ty), l, font=F(25), fill=INK); ty += 31
    d.text((x, ty + 2), snd, font=F(23), fill=GREY); ty += 36
    t, c = MUS["info" if i < 5 else "dip" if i == 5 else "pop"]
    d.rounded_rectangle((x, ty, x + d.textlength(t, font=F(22)) + 24, ty + 34), 17, fill=c); d.text((x + 12, ty + 17), t, font=F(22), fill=(255, 255, 255), anchor="lm")
sheet.save(H / "ep04_storyboard.jpg", quality=92)
