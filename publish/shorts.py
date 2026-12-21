"""Cut vertical Shorts (1080x1920) from the finished episode videos - GitHub only (workflow "Make Shorts").

Layout: the gag as a sharp square (the middle of the aired 16:9 frame, moved with cx) in the centre, the same shot
blurred and darkened behind it, a short hook line in big letters at the top (above the square, clear of YouTube's
buttons), the episode's own sound (already -14 LUFS) with a soft fade at both ends.

  python shorts.py --videos DIR [--only ID,ID]     -> out/shorts/<id>.mp4 + out/shorts/00_SHORTS_SHEET.png
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import shorts_plan as PLAN  # noqa: E402
import season1  # noqa: E402

OUT = ROOT / "out" / "shorts"
FONT = str(ROOT / "assets" / "fonts" / "Anton-Regular.ttf")
W, H, SQ = 1080, 1920, 1080          # canvas and the square's side
SQ_Y = (H - SQ) // 2                 # 420: the square sits in the middle
YELLOW, INK = (255, 214, 64), (30, 24, 32)


def overlay(short, path):
    """Transparent 1080x1920 PNG: small series label + the hook, both above the square."""
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    label = f"MR. BOWLY  |  EPISODE {short['ep']}"
    small = ImageFont.truetype(FONT, 46)
    d.text((W / 2, 96), label, font=small, fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    lines = short["hook"].split("\n")
    size = 104
    while True:
        font = ImageFont.truetype(FONT, size)
        lh = size * 1.05
        if max(d.textlength(s, font=font) for s in lines) <= W - 90 and lh * len(lines) <= SQ_Y - 170 or size < 50:
            break
        size -= 4
    top = 150 + ((SQ_Y - 170) - lh * len(lines)) / 2
    for i, s in enumerate(lines):
        y = top + i * lh + lh / 2
        d.text((W / 2 + 5, y + 6), s, font=font, fill=INK, anchor="mm", stroke_width=9, stroke_fill=INK)
        d.text((W / 2, y), s, font=font, fill=YELLOW, anchor="mm", stroke_width=9, stroke_fill=INK)
    img.save(path)


def episode_file(videos, ep):
    name = next(e["file"] for e in season1.EPISODES if e["ep"] == ep)
    found = sorted(Path(videos).rglob(name))
    if not found:
        raise SystemExit(f"{name} not found under {videos}")
    return found[0]


def cut(short, videos):
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"{short['id']}_overlay.png"
    overlay(short, png)
    s, e, cx = short["start"], short["end"], short["cx"]
    dur = e - s
    graph = (
        f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS,split=2[a][b];"
        f"[a]scale=-2:{H},crop={W}:{H}:(iw-{W})*{cx}:0,boxblur=30:2,eq=brightness=-0.12:saturation=0.85[bg];"
        f"[b]crop=ih:ih:(iw-ih)*{cx}:0,scale={SQ}:{SQ}:flags=lanczos[fg];"
        f"[bg][fg]overlay=0:{SQ_Y}[v1];"
        f"[v1][1:v]overlay=0:0:shortest=1,format=yuv420p[v];"
        f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.15,afade=t=out:st={max(0.0, dur - 0.5):.2f}:d=0.5[aout]"
    )
    out = OUT / f"{short['id']}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(episode_file(videos, short["ep"])),
           "-loop", "1", "-i", str(png), "-filter_complex", graph, "-map", "[v]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "24", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", "-t", f"{dur:.2f}", str(out)]
    subprocess.run(cmd, check=True)
    png.unlink()
    print(f"{out.name}: {dur:.1f} s", flush=True)
    return out


def sheet(made):
    """Review sheet: the middle frame of every Short, side by side."""
    from PIL import Image, ImageDraw, ImageFont

    tw, th = 270, 480
    img = Image.new("RGB", (tw * len(made), th + 40), (22, 24, 34))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, 24)
    for i, (short, path) in enumerate(made):
        mid = (short["end"] - short["start"]) / 2
        png = OUT / f"_{short['id']}_mid.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{mid:.2f}", "-i", str(path),
                        "-frames:v", "1", str(png)], check=True)
        img.paste(Image.open(png).convert("RGB").resize((tw, th), Image.LANCZOS), (i * tw, 0))
        d.text((i * tw + 6, th + 8), short["id"], font=font, fill=(240, 240, 240))
        png.unlink()
    img.save(OUT / "00_SHORTS_SHEET.png")


def main():
    ap = argparse.ArgumentParser(description="Cut vertical Shorts from the episodes (GitHub only)")
    ap.add_argument("--videos", required=True, help="folder with the downloaded episode videos")
    ap.add_argument("--only", default="", help="comma-separated Short ids (default: all)")
    a = ap.parse_args()
    want = {x for x in a.only.split(",") if x}
    made = [(s, cut(s, a.videos)) for s in PLAN.SHORTS if not want or s["id"] in want]
    sheet(made)


if __name__ == "__main__":
    main()
