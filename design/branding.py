"""Channel branding for Chuckle Street as an UMBRELLA channel (owner, 21 Dec: "since our channel be having more than
just bowly we should change banner, profile and desc"). Runs on GitHub (workflow "Render stills") - never the owner's PC.

  logo_A_sign.png      street-name plate on navy, mustard ring, a smile under it
  logo_B_monogram.png  "CS" monogram on tomato red with a smile
  logo_C_house.png     the street plate under a little roof, on mustard
  00_LOGOS_AS_YOUTUBE_SHOWS_THEM.png   each logo cut to a circle, big and small (how viewers will see it)
  banner_N3A_doodles / N3B_cast_silhouettes / N3C_doodles_and_cast .png   the owner's pick N3 (yellow, badge +
  wordmark), filled: cartoon-icon wallpaper and/or a silhouette cast (no art style - fits every future series)
  (N1 navy sign / N2 red pop / N3 minimal: earlier brand-only options, functions kept)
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


# Owner, 21 Dec (2nd note): "We'll be having different style of animation for new series, so this banner seems still
# bowly related" -> the brand banners carry NO scene art at all: only the Chuckle Street colours, sign, lettering and
# cartoon-genre marks (speech bubbles, bursts, stars) that belong to every series and to no single art style.
W_B, H_B = 2560, 1440


def bubble(d, cx, cy, w, h, text, tail=-1, fill=CREAM, size=70):
    """Comic speech bubble with a little tail (tail=-1 points down-left, +1 down-right)."""
    d.ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=fill, outline=INK, width=8)
    tx = cx + tail * w * 0.22
    d.polygon([(tx - 26, cy + h / 2 - 14), (tx + 26, cy + h / 2 - 14), (tx + tail * 70, cy + h / 2 + 55)],
              fill=fill, outline=INK)
    d.line([(tx - 22, cy + h / 2 - 10), (tx + 22, cy + h / 2 - 10)], fill=fill, width=12)  # hide the seam
    d.text((cx, cy), text, font=font(size), fill=NAVY, anchor="mm")


def burst(d, cx, cy, r, text, fill=MUSTARD, size=80, points=14):
    import math
    pts = []
    for i in range(points * 2):
        rr = r if i % 2 == 0 else r * 0.68
        a = math.pi * i / points
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=INK)
    d.text((cx, cy), text, font=font(size), fill=INK, anchor="mm")


def star(d, cx, cy, r, fill=MUSTARD):
    import math
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(math.pi * i / 5 - math.pi / 2),
            cy + (r if i % 2 == 0 else r * 0.45) * math.sin(math.pi * i / 5 - math.pi / 2)) for i in range(10)]
    d.polygon(pts, fill=fill)


def neutral_sign():
    img = Image.new("RGB", (W_B, H_B), NAVY)
    d = ImageDraw.Draw(img)
    for x in range(-H_B, W_B, 90):  # soft diagonal stripes
        d.line([(x, H_B), (x + H_B, 0)], fill=(48, 50, 72), width=30)
    plate(d, (720, 530, 1840, 800))
    d.text((W_B / 2, 852), "A STREET FULL OF CARTOON STORIES", font=font(58), fill=MUSTARD, anchor="mm")
    d.text((W_B / 2, 908), "NEW EPISODES EVERY WEEK", font=font(40), fill=CREAM, anchor="mm")
    for cx, cy, w, h, t, tail in ((260, 640, 300, 190, "HA!", 1), (560, 820, 240, 150, "?!", 1),
                                  (2300, 640, 300, 190, "WOW!", -1), (2010, 830, 260, 150, "OOPS!", -1)):
        bubble(d, cx, cy, w, h, t, tail)
    for cx, cy, r in ((420, 560, 34), (110, 860, 26), (2150, 540, 34), (2460, 880, 26), (660, 600, 20),
                      (1900, 610, 20)):
        star(d, cx, cy, r)
    return img


def neutral_pop():
    img = Image.new("RGB", (W_B, H_B), TOMATO)
    d = ImageDraw.Draw(img)
    for y in range(0, H_B, 44):  # halftone dots, bigger towards the edges
        for x in range(0, W_B, 44):
            k = abs(x - W_B / 2) / (W_B / 2)
            r = 3 + 11 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 120, 90))
    d.rectangle((640, 820, 1920, 905), fill=MUSTARD, outline=INK, width=8)          # tagline ribbon
    d.text((W_B / 2, 864), "A STREET FULL OF CARTOON STORIES", font=font(56), fill=NAVY, anchor="mm")
    d.text((W_B / 2, 690), "CHUCKLE STREET", font=font(220), fill=CREAM, anchor="mm", stroke_width=14,
           stroke_fill=NAVY)
    burst(d, 330, 700, 190, "POW!", size=86)
    burst(d, 2230, 700, 190, "HA HA!", fill=CREAM, size=70)
    d.text((W_B / 2, 1360), "NEW EPISODES EVERY WEEK", font=font(48), fill=CREAM, anchor="mm")   # (TV only)
    return img


def neutral_minimal():
    img = Image.new("RGB", (W_B, H_B), MUSTARD)
    d = ImageDraw.Draw(img)
    badge = logo_a().resize((330, 330), Image.LANCZOS)
    mask = Image.new("L", (330, 330), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 329, 329), fill=255)
    img.paste(badge, (530, 555), mask)          # badge + words inside the band phones show (x 507-2053)
    d.text((890, 665), "CHUCKLE STREET", font=font(170), fill=NAVY, anchor="lm")
    d.text((896, 795), "A STREET FULL OF CARTOON STORIES", font=font(54), fill=TOMATO, anchor="lm")
    d.text((896, 862), "NEW EPISODES EVERY WEEK", font=font(40), fill=NAVY, anchor="lm")
    # simple genre icons on the far sides: play button, film strip, star
    d.ellipse((150, 600, 350, 800), outline=NAVY, width=14)
    d.polygon([(225, 650), (225, 750), (305, 700)], fill=NAVY)
    d.rounded_rectangle((2180, 610, 2420, 790), radius=18, outline=NAVY, width=14)
    for yy in (630, 760):
        for xx in range(2200, 2410, 45):
            d.rectangle((xx, yy, xx + 22, yy + 16), fill=NAVY)
    star(d, 2050, 900, 40, fill=TOMATO)
    star(d, 470, 560, 30, fill=TOMATO)
    return img


# Owner, 21 Dec (3rd note): "liked the N3 but it's too simple with emptiness, bring me more options like this with
# more fill up characters may be or something" -> N3 + a doodle wallpaper of cartoon icons, and/or a cast lineup of
# SILHOUETTES (no art style, so they fit every future series): the current show's round man in a bowler hat with
# his pigeon, and the coming series as mystery silhouettes with "?" - a detective, a flatmate, a little ghost.
DOODLE = (236, 176, 38)


def doodle_icon(d, kind, x, y, s=1.0):
    c, w = DOODLE, max(4, int(7 * s))
    if kind == 0:
        star(d, x, y, 34 * s, fill=c)
    elif kind == 1:  # speech bubble
        d.ellipse((x - 46 * s, y - 30 * s, x + 46 * s, y + 30 * s), outline=c, width=w)
        d.polygon([(x - 14 * s, y + 24 * s), (x + 4 * s, y + 26 * s), (x - 24 * s, y + 52 * s)], fill=c)
    elif kind == 2:  # magnifying glass
        d.ellipse((x - 28 * s, y - 28 * s, x + 18 * s, y + 18 * s), outline=c, width=w)
        d.line([(x + 14 * s, y + 14 * s), (x + 44 * s, y + 44 * s)], fill=c, width=w + 4)
    elif kind == 3:  # little ghost
        d.chord((x - 30 * s, y - 40 * s, x + 30 * s, y + 20 * s), 180, 360, fill=c)
        d.rectangle((x - 30 * s, y - 10 * s, x + 30 * s, y + 30 * s), fill=c)
        for k in (-20, 0, 20):
            d.ellipse((x + (k - 10) * s, y + 22 * s, x + (k + 10) * s, y + 42 * s), fill=c)
        for k in (-12, 12):
            d.ellipse((x + (k - 6) * s, y - 14 * s, x + (k + 6) * s, y), fill=MUSTARD)
    elif kind == 4:  # film frame
        d.rounded_rectangle((x - 44 * s, y - 30 * s, x + 44 * s, y + 30 * s), radius=8, outline=c, width=w)
        for k in range(-3, 4):
            d.rectangle((x + (k * 12 - 4) * s, y - 26 * s, x + (k * 12 + 4) * s, y - 18 * s), fill=c)
            d.rectangle((x + (k * 12 - 4) * s, y + 18 * s, x + (k * 12 + 4) * s, y + 26 * s), fill=c)
    elif kind == 5:  # old TV
        d.rounded_rectangle((x - 44 * s, y - 30 * s, x + 44 * s, y + 34 * s), radius=10, outline=c, width=w)
        d.line([(x - 16 * s, y - 52 * s), (x, y - 32 * s), (x + 18 * s, y - 54 * s)], fill=c, width=w)
    else:  # music note
        d.ellipse((x - 26 * s, y + 10 * s, x - 2 * s, y + 30 * s), fill=c)
        d.line([(x - 4 * s, y + 20 * s), (x - 4 * s, y - 34 * s), (x + 22 * s, y - 24 * s)], fill=c, width=w)


def doodle_wallpaper(img):
    d = ImageDraw.Draw(img)
    gap = 175
    for j, y in enumerate(range(40, H_B, gap)):
        for i, x in enumerate(range(40 + (j % 2) * gap // 2, W_B, gap)):
            doodle_icon(d, (i * 3 + j * 5) % 7, x + ((i * 37 + j * 11) % 30) - 15, y + ((i * 13 + j * 29) % 30) - 15,
                        0.9 + ((i + j) % 3) * 0.12)


def sil_bowler(d, cx, base, s=1.0, c=NAVY):
    d.rectangle((cx - 34 * s, base - 44 * s, cx - 12 * s, base), fill=c)                 # legs
    d.rectangle((cx + 12 * s, base - 44 * s, cx + 34 * s, base), fill=c)
    d.ellipse((cx - 88 * s, base - 230 * s, cx + 88 * s, base - 34 * s), fill=c)         # round body
    d.ellipse((cx - 108 * s, base - 170 * s, cx - 72 * s, base - 110 * s), fill=c)       # arms
    d.ellipse((cx + 72 * s, base - 170 * s, cx + 108 * s, base - 110 * s), fill=c)
    d.ellipse((cx - 52 * s, base - 318 * s, cx + 52 * s, base - 214 * s), fill=c)        # head
    d.ellipse((cx - 70 * s, base - 316 * s, cx + 70 * s, base - 290 * s), fill=c)        # hat brim
    d.chord((cx - 46 * s, base - 372 * s, cx + 46 * s, base - 270 * s), 180, 360, fill=c)  # crown


def sil_pigeon(d, cx, base, s=1.0, c=NAVY):
    d.ellipse((cx - 50 * s, base - 70 * s, cx + 36 * s, base - 14 * s), fill=c)
    d.ellipse((cx + 14 * s, base - 98 * s, cx + 52 * s, base - 60 * s), fill=c)
    d.polygon([(cx + 50 * s, base - 84 * s), (cx + 70 * s, base - 78 * s), (cx + 50 * s, base - 72 * s)], fill=c)
    d.polygon([(cx - 44 * s, base - 50 * s), (cx - 92 * s, base - 64 * s), (cx - 86 * s, base - 36 * s)], fill=c)
    d.line([(cx - 6 * s, base - 16 * s), (cx - 10 * s, base)], fill=c, width=int(6 * s))
    d.line([(cx + 8 * s, base - 16 * s), (cx + 10 * s, base)], fill=c, width=int(6 * s))


def sil_detective(d, cx, base, s=1.0, c=NAVY):
    d.rectangle((cx - 30 * s, base - 50 * s, cx - 10 * s, base), fill=c)
    d.rectangle((cx + 10 * s, base - 50 * s, cx + 30 * s, base), fill=c)
    d.polygon([(cx - 78 * s, base - 46 * s), (cx + 78 * s, base - 46 * s), (cx + 48 * s, base - 250 * s),
               (cx - 48 * s, base - 250 * s)], fill=c)                                    # trench coat
    d.line([(cx + 40 * s, base - 200 * s), (cx + 118 * s, base - 232 * s)], fill=c, width=int(20 * s))  # arm
    d.ellipse((cx + 112 * s, base - 286 * s, cx + 172 * s, base - 226 * s), outline=c, width=int(11 * s))  # lens
    d.ellipse((cx - 40 * s, base - 326 * s, cx + 40 * s, base - 246 * s), fill=c)        # head
    d.ellipse((cx - 72 * s, base - 330 * s, cx + 72 * s, base - 306 * s), fill=c)        # fedora brim
    d.polygon([(cx - 42 * s, base - 320 * s), (cx + 42 * s, base - 320 * s), (cx + 34 * s, base - 372 * s),
               (cx, base - 360 * s), (cx - 34 * s, base - 372 * s)], fill=c)              # dented crown


def sil_flatmate(d, cx, base, s=1.0, c=NAVY):
    d.rectangle((cx - 28 * s, base - 120 * s, cx - 8 * s, base), fill=c)
    d.rectangle((cx + 8 * s, base - 120 * s, cx + 28 * s, base), fill=c)
    d.rounded_rectangle((cx - 60 * s, base - 270 * s, cx + 60 * s, base - 110 * s), radius=int(34 * s), fill=c)
    d.ellipse((cx - 40 * s, base - 336 * s, cx + 40 * s, base - 256 * s), fill=c)       # head
    d.polygon([(cx - 44 * s, base - 306 * s), (cx - 30 * s, base - 356 * s), (cx - 8 * s, base - 330 * s),
               (cx + 10 * s, base - 362 * s), (cx + 28 * s, base - 330 * s), (cx + 46 * s, base - 352 * s),
               (cx + 44 * s, base - 300 * s)], fill=c)                                    # messy hair
    d.arc((cx - 50 * s, base - 340 * s, cx + 50 * s, base - 250 * s), 180, 360, fill=c, width=int(10 * s))


def sil_ghost(d, cx, base, s=1.0, c=NAVY, bg=MUSTARD):
    d.chord((cx - 62 * s, base - 300 * s, cx + 62 * s, base - 176 * s), 180, 360, fill=c)
    d.rectangle((cx - 62 * s, base - 240 * s, cx + 62 * s, base - 50 * s), fill=c)
    for k in (-42, 0, 42):
        d.ellipse((cx + (k - 21) * s, base - 72 * s, cx + (k + 21) * s, base - 30 * s), fill=c)
    for k in (-22, 22):
        d.ellipse((cx + (k - 12) * s, base - 236 * s, cx + (k + 12) * s, base - 200 * s), fill=bg)


def cast_lineup(img):
    d = ImageDraw.Draw(img)
    base = 928
    sil_bowler(d, 260, base, 1.0)                     # the show that is on now
    sil_pigeon(d, 420, base, 0.9)
    # the coming series: mystery silhouettes, each with a "?" on its chest, under a "MOVING IN SOON" label
    for draw, cx, chest in ((sil_detective, 2110, 150), (sil_flatmate, 2340, 190), (sil_ghost, 2480, 130)):
        draw(d, cx, base, 0.92)
        d.text((cx, base - chest * 0.92), "?", font=font(64), fill=MUSTARD, anchor="mm")
    d.text((2300, 548), "MOVING IN SOON", font=font(44), fill=TOMATO, anchor="mm", stroke_width=4,
           stroke_fill=CREAM)


def n3_variant(doodles, cast):
    img = Image.new("RGB", (W_B, H_B), MUSTARD)
    if doodles:
        doodle_wallpaper(img)
        ImageDraw.Draw(img).rounded_rectangle((500, 535, 2000, 905), radius=60, fill=MUSTARD)  # calm card
    if cast:
        cast_lineup(img)
    d = ImageDraw.Draw(img)
    badge = logo_a().resize((330, 330), Image.LANCZOS)
    mask = Image.new("L", (330, 330), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 329, 329), fill=255)
    img.paste(badge, (530, 555), mask)
    d.text((890, 665), "CHUCKLE STREET", font=font(170), fill=NAVY, anchor="lm")
    d.text((896, 795), "A STREET FULL OF CARTOON STORIES", font=font(54), fill=TOMATO, anchor="lm")
    d.text((896, 862), "NEW EPISODES EVERY WEEK", font=font(40), fill=NAVY, anchor="lm")
    return img


def banner():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in (("banner_N3A_doodles.png", lambda: n3_variant(True, False)),
                       ("banner_N3B_cast_silhouettes.png", lambda: n3_variant(False, True)),
                       ("banner_N3C_doodles_and_cast.png", lambda: n3_variant(True, True))):
        img = make()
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
