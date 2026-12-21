"""Channel branding for Chuckle Street as an UMBRELLA channel (owner, 21 Dec: "since our channel be having more than
just bowly we should change banner, profile and desc"). Runs on GitHub (workflow "Render stills") - never the owner's PC.

  logo_A_sign.png      street-name plate on navy, mustard ring, a smile under it
  logo_B_monogram.png  "CS" monogram on tomato red with a smile
  logo_C_house.png     the street plate under a little roof, on mustard
  00_LOGOS_AS_YOUTUBE_SHOWS_THEM.png   each logo cut to a circle, big and small (how viewers will see it)
  banner_1_high_street.png / banner_2_home_street.png / banner_3_houses.png   general banners, no characters
  (+ *_GUIDE.png: the parts computers and phones actually show)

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


# Owner, 21 Dec: "banner should not be Bowly only, it should be general as we'll be having more series".
# YouTube shows the whole 2560x1440 banner only on TVs; computers show the middle 2560x423 band and phones the
# middle 1546x423 (y 508-931), so the words and the best part of each picture sit in that band.
BAND = (508, 931)


def banner_words(img):
    import thumbnails as TH

    TH.words(img, "CHUCKLE STREET", "center", scale=0.60, dy=-80)
    TH.words(img, "A STREET FULL OF CARTOON STORIES", "center", scale=0.22, dy=72, colour=(255, 255, 255))
    TH.words(img, "NEW EPISODES EVERY WEEK", "center", scale=0.15, dy=146, colour=MUSTARD)


def empty_street(n, t):
    """A real frame of an episode's set with every character and prop left out: just the street."""
    import thumbnails as TH

    mod, scene = TH.load(n)
    ep = mod.ep
    actors, props = ep.actors, ep.props
    ep.actors, ep.props = [], []
    try:
        return TH.frame(mod, scene, t, ("abs", 800, 450, 1.0))  # 2560x1440
    finally:
        ep.actors, ep.props = actors, props


def houses_graphic():
    """A row of little houses at dusk, each a different colour with a numbered door - each house is a show."""
    w, h = 2560, 1440
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):  # dusk sky: navy at the top to a warm violet at the horizon
        k = y / h
        d.line([(0, y), (w, y)], fill=(int(40 + 70 * k), int(42 + 30 * k), int(62 + 50 * k)))
    d.ellipse((2150, 120, 2330, 300), fill=(255, 236, 170))                       # moon
    d.rectangle((0, 1000, w, h), fill=(236, 240, 248))                             # snowy ground
    colours = [TOMATO, MUSTARD, (90, 170, 160), (235, 150, 170), (120, 140, 210), (250, 244, 230), TOMATO,
               (150, 200, 110), MUSTARD]
    x, i = -40, 0
    while x < w:
        hw = 240 + (i * 37) % 90                     # house width
        top = 600 + (i * 53) % 120                   # wall top (inside the band so phones see roofs and doors)
        c = colours[i % len(colours)]
        d.rectangle((x, top, x + hw, 1000), fill=c, outline=INK, width=6)
        d.polygon([(x - 18, top), (x + hw / 2, top - 120), (x + hw + 18, top)], fill=(70, 60, 80), outline=INK)
        dx = x + hw / 2 - 40
        d.rectangle((dx, 860, dx + 80, 1000), fill=NAVY, outline=INK, width=5)        # door
        d.text((dx + 40, 900), str(i + 1), font=font(44), fill=MUSTARD, anchor="mm")
        for wx in (x + 30, x + hw - 90):                                                 # lit windows
            d.rectangle((wx, top + 50, wx + 60, top + 120), fill=(255, 226, 130), outline=INK, width=4)
        x += hw + 26
        i += 1
    return img


def banner():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in (("banner_1_high_street.png", lambda: empty_street(4, 150.0)),
                       ("banner_2_home_street.png", lambda: empty_street(1, 14.0)),
                       ("banner_3_houses.png", houses_graphic)):
        img = make()
        banner_words(img)
        img.save(OUT / name)  # PNG: the "Render stills" workflow returns *.png
        guide = img.copy()
        g = ImageDraw.Draw(guide)
        for x0, x1, label in ((0, 2560, "computers see this band"), (507, 2053, "phones see this")):
            g.rectangle((x0 + 4, BAND[0], x1 - 4, BAND[1]), outline=(255, 0, 0), width=6)
            g.text((x0 + 20, BAND[0] + 10), label, font=font(40), fill=(255, 0, 0))
        guide.resize((1280, 720), Image.LANCZOS).save(OUT / name.replace(".png", "_GUIDE.png"))
        print(name, "done", flush=True)


if __name__ == "__main__":
    logos()
    banner()
