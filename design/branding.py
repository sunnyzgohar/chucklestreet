"""Channel branding for Chuckle Street as an UMBRELLA channel (owner, 21 Dec: "since our channel be having more than
just bowly we should change banner, profile and desc"). Runs on GitHub (workflow "Render stills") - never the owner's PC.

  logo_A_sign.png      street-name plate on navy, mustard ring, a smile under it
  logo_B_monogram.png  "CS" monogram on tomato red with a smile
  logo_C_house.png     the street plate under a little roof, on mustard
  00_LOGOS_AS_YOUTUBE_SHOWS_THEM.png   each logo cut to a circle, big and small (how viewers will see it)
  banner_umbrella_2560x1440.png        the street, "CHUCKLE STREET - a street full of cartoon stories"

The logos are drawn shapes + type (a logo should be clean and flat); the banner is a real frame of the street from
Episode 1, drawn by the episode engine at 2560x1440.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("TOON_OUT", "2560x1440")  # before the engine is imported (thumbnails.load imports it)
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

OUT = ROOT / "out" / "branding"
FONT = str(ROOT / "assets" / "fonts" / "Anton-Regular.ttf")
TOMATO, NAVY, MUSTARD, CREAM, INK = (232, 85, 62), (40, 42, 62), (255, 200, 60), (250, 244, 230), (30, 24, 32)
S = 800


def font(px):
    return ImageFont.truetype(FONT, px)


def plate(d, box, top="CHUCKLE", bottom="STREET"):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=38, fill=CREAM, outline=INK, width=12)
    w, h = x1 - x0, y1 - y0
    d.text(((x0 + x1) / 2, y0 + h * 0.33), top, font=font(int(h * 0.42)), fill=NAVY, anchor="mm")
    d.text(((x0 + x1) / 2, y0 + h * 0.74), bottom, font=font(int(h * 0.34)), fill=TOMATO, anchor="mm")


def smile(d, cx, cy, r, colour, width):
    d.arc((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), start=18, end=162, fill=colour, width=width)


def logo_a():
    img = Image.new("RGB", (S, S), NAVY)
    d = ImageDraw.Draw(img)
    d.ellipse((22, 22, S - 22, S - 22), outline=MUSTARD, width=26)
    plate(d, (115, 235, 685, 545))
    smile(d, 400, 585, 120, MUSTARD, 20)
    return img


def logo_b():
    img = Image.new("RGB", (S, S), TOMATO)
    d = ImageDraw.Draw(img)
    d.ellipse((22, 22, S - 22, S - 22), outline=MUSTARD, width=26)
    d.text((400, 360), "CS", font=font(390), fill=CREAM, anchor="mm", stroke_width=16, stroke_fill=NAVY)
    smile(d, 400, 600, 150, NAVY, 24)
    return img


def logo_c():
    img = Image.new("RGB", (S, S), MUSTARD)
    d = ImageDraw.Draw(img)
    d.ellipse((22, 22, S - 22, S - 22), outline=NAVY, width=26)
    d.polygon([(400, 150), (660, 330), (140, 330)], fill=TOMATO, outline=INK)          # a little roof
    d.rectangle((560, 190, 610, 290), fill=TOMATO, outline=INK, width=6)               # chimney
    plate(d, (150, 330, 650, 600))
    smile(d, 400, 640, 100, NAVY, 18)
    return img


def as_circle(img, size):
    small = img.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    bg = Image.new("RGB", (size, size), (255, 255, 255))
    bg.paste(small, (0, 0), mask)
    return bg


def logos():
    OUT.mkdir(parents=True, exist_ok=True)
    made = [("A", "logo_A_sign.png", logo_a()), ("B", "logo_B_monogram.png", logo_b()),
            ("C", "logo_C_house.png", logo_c())]
    sheet = Image.new("RGB", (3 * 520, 660), (245, 245, 245))
    d = ImageDraw.Draw(sheet)
    for i, (label, name, img) in enumerate(made):
        img.save(OUT / name)
        sheet.paste(as_circle(img, 400), (i * 520 + 60, 40))
        sheet.paste(as_circle(img, 88), (i * 520 + 60, 470))      # about the size next to a video title
        sheet.paste(as_circle(img, 40), (i * 520 + 170, 494))     # the size in comments
        d.text((i * 520 + 300, 520), f"LOGO {label}", font=font(48), fill=INK, anchor="lm")
    sheet.save(OUT / "00_LOGOS_AS_YOUTUBE_SHOWS_THEM.png")
    print("logos done", flush=True)


def banner():
    import thumbnails as TH

    mod, scene = TH.load(1)
    img = TH.frame(mod, scene, 14.0, ("abs", 800, 450, 1.0))  # the whole street, Episode 1, 2560x1440
    TH.words(img, "CHUCKLE STREET", "center", scale=0.62, dy=-95)
    TH.words(img, "A STREET FULL OF CARTOON STORIES", "center", scale=0.24, dy=60, colour=(255, 255, 255))
    TH.words(img, "NOW SHOWING: MR. BOWLY   |   NEW SERIES MOVING IN SOON", "center", scale=0.17, dy=140,
             colour=MUSTARD)
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / "banner_umbrella_2560x1440.png")  # PNG: the "Render stills" workflow returns *.png
    print("banner done", flush=True)


if __name__ == "__main__":
    logos()
    banner()
