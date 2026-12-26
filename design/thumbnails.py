"""YouTube thumbnails (and contact sheets to choose them) from the finished episodes, plus channel art. GitHub only.

  python thumbnails.py --contact 1   a frame every 4 s of episode 1 on one labelled sheet, plus its beat list
  python thumbnails.py --make        the thumbnails in PICKS (1280x720 JPG) + channel avatar and banner (BRAND)
  python thumbnails.py --badge 1,2   stamp the EPISODE badge on publish/thumbnails/S01E0n.jpg (once; -> out/thumbnails)

Every series thumbnail carries an "EPISODE n" badge (owner, 23 Dec 2026: viewers must see from the thumbnail alone
that it's part of a series, and which episode) - make() adds it to every candidate.

Frames come from the episode code itself, not from the MP4: the episode module is imported (its render only runs
under __main__), its timeline is built, and single frames are drawn - optionally re-framed closer on Bowly.
--make renders at 2560x1440 (TOON_OUT, read by engine/toon.py) so close crops and the banner stay sharp.
"""
import argparse
import gc
import importlib.util
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "thumbnails"
FONT = str(ROOT / "assets" / "fonts" / "Anton-Regular.ttf")
EPISODES = {1: "s01e01_icy_step.py", 2: "s01e02_snow_shovel.py", 3: "s01e03_the_snowman.py",
            4: "s01e04_the_peel.py", 5: "s01e05_new_year.py", 6: "s01e06_hat_thief.py",
            7: "s01e07_the_lightbulb.py", 8: "s01e08_painting_the_fence.py", 9: "s01e09_moving_day.py"}
STEP = 4.0
YELLOW, INK = (255, 214, 64), (30, 24, 32)

# Chosen from the contact sheets (2026-12-21): 3 candidates per episode, the best one is picked by eye afterwards.
# t = seconds; cam = None (camera as aired), (zoom, dx, dy) centred on Bowly (dx/dy in the 1600x900 logical units,
# measured from his feet; negative dx puts him right of centre) or ("abs", cx, cy, zoom); pos = where the words go.
PICKS = {
    1: [dict(t=213.0, cam=(1.8, -150, -185), text="FROZEN!", pos="left"),            # kettle -> ice block
        dict(t=275.5, cam=(1.6, 120, -200), text="12 TRIES!", pos="top-right"),      # magnet catches Pidge
        dict(t=156.5, cam=(1.8, -150, -170), text="OUCH!", pos="left")],             # tea-tray sledge crash
    2: [dict(t=264.0, cam=(1.7, -150, -170), text="LATE!!", pos="left"),             # umbrella off the roof
        dict(t=357.5, cam=(1.5, 150, -220), text="MISSED IT!", pos="top-left"),      # the bus, SPLOSH
        dict(t=224.5, cam=(1.8, -150, -180), text="POOF!", pos="left")],             # vacuum the pigeons
    3: [dict(t=318.0, cam=(1.25, 220, -320), text="BIGGER!", pos="top-left"),        # the giant snowman
        dict(t=30.5, cam=(1.8, -120, -150), text="SQUASHED!", pos="left"),           # it rolls over him
        dict(t=200.0, cam=(1.5, 60, -180), text="MY CARROT!", pos="top-left")],      # the chase with Biscuit
    4: [dict(t=284.5, cam=(2.0, -150, -230), text="SPLAT!", pos="left"),             # cream cake on the doormat
        dict(t=244.0, cam=None, text="THE CAKE!", pos="top-left"),                   # the stand-off with Pidge
        dict(t=118.0, cam=(1.8, -150, -200), text="PARANOID!", pos="left")],         # the peel on his hat
    5: [dict(t=261.8, cam=(1.45, 150, -220), text="DAY 1!", pos="top-left"),        # the smoking exercise bike
        dict(t=263.15, cam=None, text="TWANG!", pos="top-left"),                     # pedals off, so is he
        dict(t=30.8, cam=(1.8, -150, -170), text="CRACK!", pos="left")],             # stuck touching his toes
    6: [dict(t=60.0, cam=(2.0, -150, -300), text="HAT THIEF!", pos="top-left"),     # a pigeon, in his hat, on his head
        dict(t=22.3, cam=None, text="MY HAT!", pos="top-left"),                      # Pidge in the bowler, him below
        dict(t=227.8, cam=(1.45, 60, -230), text="WHOA!", pos="top-left")],          # standing on Biscuit, who trots
    7: [dict(t=272.0, cam=(1.25, 0, -200), text="WHOOPS!", pos="top-left"),         # hanging from the lamp, the tower flies
        dict(t=269.0, cam=(1.25, 60, -300), text="FINALLY!", pos="top-left"),        # LIGHT! on top of the wobbly tower
        dict(t=276.5, cam=(1.8, 0, -230), text="BONK!", pos="top-left")],            # the lampshade springs back onto him
    8: [dict(t=202.0, cam=(1.7, 0, -240), text="WET PAINT!", pos="top-left"),       # red nose, red cheeks, red fence
        dict(t=147.9, cam=(1.3, 130, -240), text="OOPS!", pos="top-left"),          # the hairdryer paints Pidge: a robin
        dict(t=49.0, cam=(1.45, 40, -200), text="CLONK!", pos="top-left")],         # the paint tin on his foot
    9: [dict(t=151.6, cam=("abs", 470, 470, 1.45), text="PIVOT!", pos="top-right"),  # the sofa wedged in his doorway
        dict(t=136.6, cam=("abs", 470, 420, 1.3), text="TIMBER!", pos="top-right"),  # up on its end - and over, on him
        dict(t=189.0, cam=("abs", 560, 520, 1.6), text="BUTTER!", pos="top-right")], # belly first along the buttered sofa
}
BRAND = {"avatar": dict(n=1, t=21.0, cam=(3.2, 0, -280)),        # his face, close
         "banner": dict(n=1, t=14.0, cam=("abs", 800, 450, 1.0))}  # the whole street


def load(n):
    path = ROOT / "episodes" / EPISODES[n]
    spec = importlib.util.spec_from_file_location(f"episode{n}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ep.prepare(mod.TOTAL)
    return mod, mod.Scene()


def frame(mod, scene, t, cam=None):
    ep = mod.ep
    if cam is None:
        return ep.frame(scene, t)
    if cam[0] == "abs":
        view = (cam[1], cam[2], cam[3])
    else:
        zoom, dx, dy = cam
        s = next(a for a in ep.actors if a.name == "bowly").state_at(t)
        view = (s["x"] + dx, s["y"] + dy, zoom)
    ep.shot_at = lambda _t: view  # an instance attribute hides the method for this one frame
    try:
        return ep.frame(scene, t)
    finally:
        del ep.shot_at


def contact(n):
    from PIL import Image, ImageDraw, ImageFont

    OUT.mkdir(parents=True, exist_ok=True)
    mod, scene = load(n)
    beats = sorted(mod.beats.items(), key=lambda kv: kv[1])
    lines = [f"{v:7.1f}s  {k}" for k, v in beats] + [f"{mod.TOTAL:7.1f}s  total"]
    (OUT / f"S01E{n:02d}_beats.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), flush=True)

    times = [round(STEP * k, 1) for k in range(1, int(mod.TOTAL // STEP))]
    cols, tw, th, bar, top = 10, 256, 144, 24, 56
    sheet = Image.new("RGB", (cols * tw, top + math.ceil(len(times) / cols) * (th + bar)), (22, 24, 34))
    d = ImageDraw.Draw(sheet)
    big, small = ImageFont.truetype(FONT, 36), ImageFont.truetype(FONT, 18)
    d.text((8, 8), f"S01E{n:02d}  {mod.NAME}  -  a frame every {STEP:g} s (camera as aired)", font=big, fill=YELLOW)
    for i, t in enumerate(times):
        r, c = divmod(i, cols)
        x, y = c * tw, top + r * (th + bar)
        sheet.paste(frame(mod, scene, t).resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 2), f"{t:.0f} s", font=small, fill=(240, 240, 240))
    sheet.save(OUT / f"S01E{n:02d}_contact.png")
    print("contact sheet:", OUT / f"S01E{n:02d}_contact.png", flush=True)


def words(img, text, pos="top-left", scale=1.0, dy=0, colour=YELLOW):
    """Big thumbnail words: thick dark outline, drop shadow. `text` may hold line breaks (\\n); dy shifts them down."""
    from PIL import ImageDraw, ImageFont

    d = ImageDraw.Draw(img)
    w, h = img.size
    lines = text.split("\n")
    size = int(150 * scale * w / 1280)
    font = ImageFont.truetype(FONT, size)
    while max(d.textlength(s, font=font) for s in lines) > w * 0.62 and size > 40:
        size -= 4
        font = ImageFont.truetype(FONT, size)
    margin, lh = int(34 * w / 1280), size * 1.04
    if pos.startswith("top"):
        y0 = margin
    elif pos.startswith("bottom"):
        y0 = h - margin - lh * len(lines)
    else:  # "left", "right", "center": middle of the height
        y0 = (h - lh * len(lines)) / 2
    y0 += dy
    for i, s in enumerate(lines):
        tw = d.textlength(s, font=font)
        x = margin if pos.endswith("left") else (w - margin - tw if pos.endswith("right") else (w - tw) / 2)
        y = y0 + i * lh
        sh, st = max(4, size // 18), max(6, size // 14)
        d.text((x + sh, y + sh), s, font=font, fill=INK, stroke_width=st, stroke_fill=INK)
        d.text((x, y), s, font=font, fill=colour, stroke_width=st, stroke_fill=INK)


def badge(img, n):
    """The series badge: EPISODE n, bottom-LEFT (YouTube puts the video's length on the bottom-right), a red label
    with a thick dark edge, the number big and yellow so it still reads on a phone's small thumbnails."""
    from PIL import ImageDraw, ImageFont

    d = ImageDraw.Draw(img)
    w, h = img.size
    s = w / 1280
    big, small = ImageFont.truetype(FONT, int(96 * s)), ImageFont.truetype(FONT, int(54 * s))
    word, num = "EPISODE", str(n)
    wb, nb = d.textbbox((0, 0), word, font=small), d.textbbox((0, 0), num, font=big)
    gap, pad_x, pad_y, margin = 16 * s, 24 * s, 14 * s, 26 * s
    inner_w = (wb[2] - wb[0]) + gap + (nb[2] - nb[0])
    inner_h = nb[3] - nb[1]
    x0, y1 = margin, h - margin
    x1, y0 = x0 + inner_w + 2 * pad_x, y1 - inner_h - 2 * pad_y
    sh = 7 * s
    d.rounded_rectangle((x0 + sh, y0 + sh, x1 + sh, y1 + sh), radius=int(16 * s), fill=INK)       # drop shadow
    d.rounded_rectangle((x0, y0, x1, y1), radius=int(16 * s), fill=(226, 56, 52), outline=INK, width=max(3, int(5 * s)))
    bottom = y0 + pad_y + inner_h                                                                  # shared baseline
    d.text((x0 + pad_x - wb[0], bottom - wb[3]), word, font=small, fill=(255, 255, 255))
    d.text((x1 - pad_x - nb[2], y0 + pad_y - nb[1]), num, font=big, fill=YELLOW,
           stroke_width=max(2, int(3 * s)), stroke_fill=INK)


def stamp(episodes):
    """Add the badge to the thumbnails already chosen (publish/thumbnails/S01E0n.jpg) -> out/thumbnails/S01E0n.jpg.
    Run once per thumbnail (the output replaces the file in publish/thumbnails/)."""
    from PIL import Image

    OUT.mkdir(parents=True, exist_ok=True)
    for n in sorted(episodes):
        src = ROOT / "publish" / "thumbnails" / f"S01E{n:02d}.jpg"
        img = Image.open(src).convert("RGB")
        badge(img, n)
        img.save(OUT / src.name, quality=92)
        print("badge:", OUT / src.name, flush=True)


def make(only=None):
    """only = episode numbers: just their candidates (no channel art). None = everything."""
    os.environ["TOON_OUT"] = "2560x1440"  # before the engine is first imported (inside load)
    from PIL import Image, ImageEnhance

    if not PICKS:
        raise SystemExit("PICKS is empty - choose the moments from the contact sheets first")
    OUT.mkdir(parents=True, exist_ok=True)
    made = {}  # (episode, letter) -> picture, for the review sheet
    brand = {} if only else BRAND
    wanted = sorted(only) if only else sorted(set(PICKS) | {b["n"] for b in BRAND.values()})
    for n in wanted:
        mod, scene = load(n)
        for letter, p in zip("ABC", PICKS.get(n, [])):
            try:  # one bad candidate must not cost the others
                img = frame(mod, scene, p["t"], p.get("cam")).resize((1280, 720), Image.LANCZOS)
                img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.15)).enhance(1.06)
                words(img, p["text"], p.get("pos", "top-left"))
                badge(img, n)
                name = OUT / f"S01E{n:02d}_thumb_{letter}.jpg"
                img.save(name, quality=92)
                made[(n, letter)] = img
                print("thumbnail:", name, flush=True)
            except Exception as e:  # noqa: BLE001 - report and carry on
                print(f"S01E{n:02d} {letter} FAILED: {e!r}", flush=True)
        for kind, b in brand.items():
            if b["n"] != n:
                continue
            img = frame(mod, scene, b["t"], b.get("cam"))  # 2560x1440
            if kind == "avatar":  # centre square -> 800 x 800 (YouTube shows it as a circle)
                side = img.height
                left = (img.width - side) // 2
                img.crop((left, 0, left + side, side)).resize((800, 800), Image.LANCZOS).save(
                    OUT / "channel_avatar_800.png")
            else:  # 2560 x 1440; only the middle 1546 x 423 shows on every device, so the words go there
                img = ImageEnhance.Color(img).enhance(1.1)
                words(img, "CHUCKLE STREET", "center", scale=0.62, dy=-60)
                words(img, "MR. BOWLY  |  NEW EPISODE EVERY SATURDAY", "center", scale=0.2, dy=95,
                      colour=(255, 255, 255))
                img.save(OUT / "channel_banner_2560x1440.jpg", quality=90)
            print(kind, "done", flush=True)
        del mod, scene
        gc.collect()

    # review sheet: one row per episode, candidates A B C
    from PIL import ImageDraw, ImageFont
    tw, th, bar, top = 640, 360, 40, 60
    rows = [n for n in sorted(PICKS) if n in wanted]
    sheet = Image.new("RGB", (3 * tw, top + len(rows) * (th + bar)), (22, 24, 34))
    d = ImageDraw.Draw(sheet)
    big, small = ImageFont.truetype(FONT, 40), ImageFont.truetype(FONT, 28)
    d.text((10, 8), "THUMBNAIL CANDIDATES  -  pick one per episode", font=big, fill=YELLOW)
    for r, n in enumerate(rows):
        for c, letter in enumerate("ABC"):
            x, y = c * tw, top + r * (th + bar)
            if (n, letter) in made:
                sheet.paste(made[(n, letter)].resize((tw, th), Image.LANCZOS), (x, y))
            d.text((x + 8, y + th + 4), f"EP {n}  {letter}", font=small, fill=(240, 240, 240))
    sheet.save(OUT / "00_THUMB_CANDIDATES.png")
    print("review sheet done", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Thumbnails and channel art from the episodes (GitHub only)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--contact", type=int, choices=sorted(EPISODES), help="contact sheet + beat list of one episode")
    g.add_argument("--make", action="store_true", help="thumbnails from PICKS + avatar and banner from BRAND")
    g.add_argument("--badge", default="", help="comma list: stamp the EPISODE badge on the chosen thumbnails (once)")
    ap.add_argument("--only", default="", help="with --make: comma list of episodes (e.g. 5) - no channel art")
    a = ap.parse_args()
    if a.contact:
        contact(a.contact)
    elif a.badge:
        stamp({int(x) for x in a.badge.split(",") if x.strip()})
    else:
        make({int(x) for x in a.only.split(",") if x.strip()} or None)


if __name__ == "__main__":
    main()
