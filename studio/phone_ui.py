"""Draw a Kaboot-er app screen for the phone model (710 x 1530 PNG).

screen("ui/ride.png", [("title", "Your ride is\\narriving!"), ("number", "DRIVERS", "10,343"), ("alert", "Surge pricing", "2 kg bajra")], "UDO!")
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
INK, SUN, RED, PINK = (30, 34, 56), (255, 190, 30), (200, 50, 40), (255, 225, 215)
F = lambda s: ImageFont.truetype(str(ROOT / "assets/fonts/Baloo2-ExtraBold.ttf"), s)


def screen(out, blocks, button, app="Kaboot-er"):
    im = Image.new("RGB", (710, 1530), (255, 247, 228))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 710, 330), fill=SUN)
    logo = Image.open(ROOT / "assets/kabooter_logo.png").resize((250, 250))
    im.paste(logo, (5, 60), logo)
    d.text((268, 135), app, font=F(84), fill=INK)
    y = 385
    for kind, *a in blocks:
        if kind == "title":
            for t in a[0].split("\n"):
                d.text((355, y + 45), t, font=F(84), fill=INK, anchor="mm")
                y += 90
            y += 40
        elif kind == "number":
            d.rounded_rectangle((40, y, 670, y + 320), 40, fill=INK)
            d.text((355, y + 80), a[0], font=F(60), fill=SUN, anchor="mm")
            d.text((355, y + 200), a[1], font=F(170), fill="white", anchor="mm")
            y += 360
        elif kind == "alert":
            d.rounded_rectangle((40, y, 670, y + 210), 40, fill=PINK)
            d.text((355, y + 60), a[0], font=F(52), fill=RED, anchor="mm")
            d.text((355, y + 140), a[1], font=F(84), fill=RED, anchor="mm")
            y += 250
        elif kind == "stars":
            for i in range(5):
                x = 95 + i * 130
                pts = [(x + math.sin(q * math.pi / 5) * (27 if q % 2 else 62), y + 75 - math.cos(q * math.pi / 5) * (27 if q % 2 else 62)) for q in range(10)]
                d.polygon(pts, fill=SUN if i < a[0] else (120, 118, 130))
            y += 190
    d.rounded_rectangle((40, 1270, 670, 1430), 80, fill=(40, 170, 100))
    d.text((355, 1352), button, font=F(100 if len(button) < 6 else 90), fill="white", anchor="mm")
    im.save(out)
