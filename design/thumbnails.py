"""YouTube thumbnails (and contact sheets to choose them) from the finished episodes, plus channel art. GitHub only.

  python thumbnails.py --contact 1   a frame every 4 s of episode 1 on one labelled sheet, plus its beat list
  python thumbnails.py --make        the thumbnails in PICKS (1280x720 JPG) + channel avatar and banner (BRAND)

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
            4: "s01e04_the_peel.py"}
STEP = 4.0
YELLOW, INK = (255, 214, 64), (30, 24, 32)

# Chosen from the contact sheets. t = seconds; cam = None (camera as aired) or (zoom, dx, dy) centred on Bowly,
# dx/dy in the 1600x900 logical units, measured from his feet; pos = where the words go.
PICKS = {}
BRAND = {}  # "avatar": dict(n, t, cam) - his face; "banner": dict(n, t, cam) - a wide street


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
    zoom, dx, dy = cam
    s = next(a for a in ep.actors if a.name == "bowly").state_at(t)
    ep.shot_at = lambda _t: (s["x"] + dx, s["y"] + dy, zoom)  # instance attribute hides the method for one frame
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


def words(img, text, pos="top-left", scale=1.0):
    """Big thumbnail words: yellow, thick dark outline, drop shadow. `text` may hold line breaks (\\n)."""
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
    else:  # "center"
        y0 = (h - lh * len(lines)) / 2
    for i, s in enumerate(lines):
        tw = d.textlength(s, font=font)
        x = margin if pos.endswith("left") else (w - margin - tw if pos.endswith("right") else (w - tw) / 2)
        y = y0 + i * lh
        sh, st = max(4, size // 18), max(6, size // 14)
        d.text((x + sh, y + sh), s, font=font, fill=INK, stroke_width=st, stroke_fill=INK)
        d.text((x, y), s, font=font, fill=YELLOW, stroke_width=st, stroke_fill=INK)


def make():
    os.environ["TOON_OUT"] = "2560x1440"  # before the engine is first imported (inside load)
    from PIL import Image, ImageEnhance

    if not PICKS:
        raise SystemExit("PICKS is empty - choose the moments from the contact sheets first")
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = sorted(set(PICKS) | {b["n"] for b in BRAND.values()})
    for n in wanted:
        mod, scene = load(n)
        if n in PICKS:
            p = PICKS[n]
            img = frame(mod, scene, p["t"], p.get("cam")).resize((1280, 720), Image.LANCZOS)
            img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.15)).enhance(1.06)
            words(img, p["text"], p.get("pos", "top-left"))
            img.save(OUT / f"S01E{n:02d}_thumbnail.jpg", quality=92)
            print("thumbnail:", OUT / f"S01E{n:02d}_thumbnail.jpg", flush=True)
        for kind, b in BRAND.items():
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
                words(img, "CHUCKLE STREET", "center", scale=0.62)
                img.save(OUT / "channel_banner_2560x1440.jpg", quality=90)
            print(kind, "done", flush=True)
        del mod, scene
        gc.collect()


def main():
    ap = argparse.ArgumentParser(description="Thumbnails and channel art from the episodes (GitHub only)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--contact", type=int, choices=sorted(EPISODES), help="contact sheet + beat list of one episode")
    g.add_argument("--make", action="store_true", help="thumbnails from PICKS + avatar and banner from BRAND")
    a = ap.parse_args()
    if a.contact:
        contact(a.contact)
    else:
        make()


if __name__ == "__main__":
    main()
