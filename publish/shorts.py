"""Cut vertical Shorts (1080x1920) from the finished episode videos - GitHub only (workflow "Make Shorts").

Layout: the gag as a sharp square in the centre, the same shot blurred and darkened behind it, a short hook line in
big letters at the top (above the square, clear of YouTube's buttons), the episode's own sound (already -14 LUFS) with
a soft fade at both ends.

The square FOLLOWS the action like a camera operator would (2026-12-22). The episode script is imported (its render
only runs under __main__), so for every frame of the Short we know where the aired camera was and where Bowly - or
whoever the Short follows - stood (his body, not his feet: bent double, his head is far in front of them). The square
pans to keep him in it, holds still while he stays near its middle (a dead zone), never lets him get near its edge,
jumps only where the episode itself cuts, frames what the episode's camera aimed at in its reaction close-ups (Pidge
in the stolen hat, Bowly's head in the corner) or when he isn't in the shot, stays on the door when he goes indoors,
sits in the middle for full-frame close-ups (a wristwatch, a poster), and is smoothed with a centred window, so a pan starts
before he reaches the edge and nothing lags at the end. A Short with "cx" in its plan keeps a fixed square instead
(0 = left edge of the 16:9 frame .. 1 = right edge). First batch reviewed 2026-12-22: these rules come from its strips.

  python shorts.py --videos DIR [--only ID,ID]   -> out/shorts/<id>.mp4, <id>_strip.png (8 frames of the finished
                                                    Short, to check the framing) and 00_SHORTS_SHEET.png
"""
import argparse
import importlib.util
import math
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

FPS = 24                             # the episodes' frame rate
HALF = 9 / 16 / 2                    # half the square's width, as a share of the aired 16:9 frame's width
DEAD = 0.05                          # the subject may stray this far (frame widths) from the square's centre unpanned
LIM = 0.4 * HALF                     # ...and never further than this (Bowly bent double is 330 logical px wide)
EASE = 0.3                           # seconds: the smoothing window either side of a frame
_MODS = {}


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
    return found[0] if found else None


# ------------------------------------------------------------------ following the action
def episode_module(ep):
    """The episode's script, imported: its timeline (actors, camera shots, marks) without rendering anything."""
    if ep not in _MODS:
        e = next(e for e in season1.EPISODES if e["ep"] == ep)
        script = ROOT / "episodes" / e["artifact"][1].removesuffix("-video")
        spec = importlib.util.spec_from_file_location(f"episode{ep}", script)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.ep.prepare(mod.TOTAL)
        _MODS[ep] = mod
    return _MODS[ep]


def inserts(mod):
    """Full-frame close-ups drawn over the picture (E2's wristwatch, E4/E5's poster): (t0, t1) each."""
    m = getattr(mod, "marks", {})
    spans = [(v[0], v[1]) for key in ("watch", "inserts") for v in m.get(key) or []]
    if m.get("insert"):
        spans.append((m["insert"][0], m["insert"][1]))
    return spans


def aired_view(ep, t):
    """Left edge and width (logical 1600-wide units) of what the episode's camera showed at time t, and where in
    that picture it was aiming (a close-up of Pidge on the lamp is pushed against the set's edge: Pidge, the aim, is
    then near the picture's side, not in its middle)."""
    cx, _cy, z = ep.shot_at(t) if ep.shots else ep.cam_at(t)
    cw = 1600.0 / max(z, 1.0)
    x0 = min(max(cx - cw / 2, 0.0), 1600.0 - cw)
    kind = None                                            # the shot type ("on" = a reaction close-up)
    for s in ep.shots:
        if s[0] <= t:
            kind = s[1]
    return x0, cw, min(max((cx - x0) / cw, 0.0), 1.0), kind


def cuts(ep, t0, t1):
    if ep.shots:
        return [s[0] for s in ep.shots if t0 < s[0] < t1 and s[2] == 0.0]
    keys = sorted(ep.cam, key=lambda k: k[0])
    return [b[0] for a, b in zip(keys, keys[1:]) if t0 < b[0] < t1 and b[0] - a[0] < 0.05]


def smooth(v, m):
    """Centred moving average, m frames either side; the window shrinks evenly near the ends, so there is no lag
    anywhere (a forward-backward filter lags at the end of a shot - the subject walked out of the square)."""
    pre = [0.0]
    for x in v:
        pre.append(pre[-1] + x)
    out = []
    for i in range(len(v)):
        r = min(m, i, len(v) - 1 - i)
        out.append((pre[i + r + 1] - pre[i - r]) / (2 * r + 1))
    return out


def visual_x(name, s):
    """Where a character's body is, not just his feet: bent double, leaning or diving, Bowly's head and coat are
    far in front of his feet; Biscuit's (x, y) is the front of his chest and the rest of him trails behind."""
    fc = 1 if s.get("facing", 1) >= 0 else -1
    if name == "bowly":
        head = (s["x"] + fc * (202 * math.sin(math.radians(s.get("bend", 0.0)))
                               + 262 * math.sin(math.radians(s.get("lean", 0.0))))
                + 112 * math.sin(math.radians(s.get("rot", 0.0))))
        return (s["x"] + head) / 2
    if name == "biscuit":
        return s["x"] - fc * min(s.get("length", 210.0), s.get("shown", 9999.0)) / 2
    return s["x"]


def follow_track(short):
    """Where the square sits (0 = left edge .. 1 = right edge of the aired frame) on every frame of the Short."""
    mod = episode_module(short["ep"])
    ep = mod.ep
    names = short.get("follow", "bowly")
    names = [names] if isinstance(names, (str, int, float)) else list(names)
    who = {a.name: a for a in ep.actors + ep.props}
    spans = inserts(mod)
    i0 = math.ceil(short["start"] * FPS - 1e-6)           # the first episode frame the trim keeps
    n = int(round((short["end"] - short["start"]) * FPS))
    times = [(i0 + j) / FPS for j in range(n)]

    raw = []                                               # the subject's place across the aired frame, per frame
    for t in times:
        if any(a <= t < b for a, b in spans):
            raw.append("insert")
            continue
        x0, cw, aim, kind = aired_view(ep, t)
        if kind == "on":                   # a reaction close-up: the episode chose who to look at - so do we
            raw.append(aim)                # (Pidge in the stolen hat, with Bowly's head just in the corner)
            continue
        pts, gone = [], False
        for f in names:
            if isinstance(f, (int, float)):                # a fixed spot in the set (the neighbour's snowman)
                pts.append((f - x0) / cw)
                continue
            s = who[f].state_at(t)
            pts.append((visual_x(f, s) - x0) / cw if s.get("visible", 1) else None)
            gone = gone or (f == names[0] and not s.get("visible", 1))
        seen = [p for p in pts if p is not None and -0.02 <= p <= 1.02]
        if not seen:                       # indoors: stay on the door he went through; out of the shot: frame
            raw.append(("hold", aim) if gone else aim)     # what the episode's camera was aiming at
        elif max(seen) - min(seen) <= 2 * HALF * 0.8:
            raw.append((max(seen) + min(seen)) / 2)        # everyone fits: frame them together
        else:
            raw.append(pts[0] if pts[0] is not None and -0.02 <= pts[0] <= 1.02 else seen[0])

    bounds = {0, n}
    for tc in cuts(ep, times[0], times[-1] + 1 / FPS) + [x for a, b in spans for x in (a, b)]:
        j = math.ceil((tc - times[0]) * FPS - 1e-6)
        if 0 < j < n:
            bounds.add(j)
    k = [0.5] * n
    bounds = sorted(bounds)
    m = round(EASE * FPS)
    for a, b in zip(bounds, bounds[1:]):
        seg = raw[a:b]
        known = [v for v in seg if isinstance(v, float)]
        last, want = (known[0] if known else None), []
        for v in seg:
            if v == "insert":
                want.append(0.5)
                continue
            if isinstance(v, tuple):                       # ("hold", aim): he's indoors - keep the last place
                v = last if last is not None else v[1]
            last = v
            want.append(min(max(v, HALF), 1 - HALF))
        c, cs = want[0], []
        for v in want:                                     # the dead zone: pan only when he nears the edge
            c = v - DEAD if v > c + DEAD else v + DEAD if v < c - DEAD else c
            cs.append(c)
        cs = smooth(smooth(cs, m), m)
        cs = [min(max(c, v - LIM), v + LIM) for c, v in zip(cs, want)]   # never let him slip out of the square
        for j, c in enumerate(smooth(cs, 2)):
            k[a + j] = 0.5 if raw[a + j] == "insert" else (min(max(c, HALF), 1 - HALF) - HALF) / (1 - 2 * HALF)
    return k


# ------------------------------------------------------------------ cutting
def cut(short, video):
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"_{short['id']}_overlay.png"
    cmds = OUT / f"_{short['id']}_cmds.txt"
    overlay(short, png)
    s, e = short["start"], short["end"]
    dur = e - s
    k = [float(short["cx"])] if "cx" in short else follow_track(short)
    lines, last = [], None
    for j, v in enumerate(k):
        if last is None or abs(v - last) > 0.0004:
            lines.append(f"{j / FPS:.4f} crop@bg x (iw-ow)*{v:.4f}, crop@sq x (iw-ow)*{v:.4f};")
            last = v
    cmds.write_text("\n".join(lines) + "\n", encoding="utf-8")
    graph = (
        f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS,sendcmd=f={cmds.as_posix()},split=2[a][b];"
        f"[a]scale=-2:{H},crop@bg=w={W}:h={H}:x=(iw-ow)*{k[0]:.4f}:y=0,boxblur=30:2,"
        f"eq=brightness=-0.12:saturation=0.85[bg];"
        f"[b]crop@sq=w=ih:h=ih:x=(iw-ow)*{k[0]:.4f}:y=0,scale={SQ}:{SQ}:flags=lanczos[fg];"
        f"[bg][fg]overlay=0:{SQ_Y}[v1];"
        f"[v1][1:v]overlay=0:0:shortest=1,format=yuv420p[v];"
        f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.15,afade=t=out:st={max(0.0, dur - 0.5):.2f}:d=0.5[aout]"
    )
    out = OUT / f"{short['id']}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
           "-loop", "1", "-i", str(png), "-filter_complex", graph, "-map", "[v]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "24", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", "-t", f"{dur:.2f}", str(out)]
    subprocess.run(cmd, check=True)
    png.unlink()
    cmds.unlink()
    travel = sum(abs(b - a) for a, b in zip(k, k[1:]))
    print(f"{out.name}: {dur:.1f} s, square {min(k):.2f}..{max(k):.2f} (travel {travel:.2f})", flush=True)
    return out


# ------------------------------------------------------------------ review images
def grab(path, t, size):
    from PIL import Image
    png = OUT / f"_grab_{path.stem}.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1",
                    str(png)], check=True)
    img = Image.open(png).convert("RGB").resize(size, Image.LANCZOS)
    png.unlink()
    return img


def strip(short, path, n=8):
    """8 frames of the finished Short side by side, each labelled with its time in the episode."""
    from PIL import Image, ImageDraw, ImageFont

    tw, th = 270, 480
    dur = short["end"] - short["start"]
    img = Image.new("RGB", (tw * n, th + 44), (22, 24, 34))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, 26)
    for i in range(n):
        t = (i + 0.5) * dur / n
        img.paste(grab(path, t, (tw, th)), (i * tw, 0))
        d.text((i * tw + 8, th + 6), f"{short['start'] + t:.1f} s", font=font, fill=(240, 240, 240))
    img.save(OUT / f"{short['id']}_strip.png")


def sheet(made):
    """Review sheet: the middle frame of every Short, side by side."""
    from PIL import Image, ImageDraw, ImageFont

    tw, th = 270, 480
    img = Image.new("RGB", (tw * len(made), th + 40), (22, 24, 34))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, 24)
    for i, (short, path) in enumerate(made):
        img.paste(grab(path, (short["end"] - short["start"]) / 2, (tw, th)), (i * tw, 0))
        d.text((i * tw + 6, th + 8), short["id"], font=font, fill=(240, 240, 240))
    img.save(OUT / "00_SHORTS_SHEET.png")


def main():
    ap = argparse.ArgumentParser(description="Cut vertical Shorts from the episodes (GitHub only)")
    ap.add_argument("--videos", required=True, help="folder with the downloaded episode videos")
    ap.add_argument("--only", default="", help="comma-separated Short ids (default: all)")
    a = ap.parse_args()
    want = {x for x in a.only.split(",") if x}
    unknown = want - {s["id"] for s in PLAN.SHORTS}
    if unknown:
        raise SystemExit(f"unknown Short ids: {', '.join(sorted(unknown))}")
    made, missing = [], []
    for s in PLAN.SHORTS:
        if want and s["id"] not in want:
            continue
        video = episode_file(a.videos, s["ep"])
        if video is None:                    # (its render artifact has expired: an earlier batch still has it)
            missing.append(s["id"])
            continue
        path = cut(s, video)
        strip(s, path)
        made.append((s, path))
    if missing:
        print(f"skipped (episode video not downloaded): {', '.join(missing)}", flush=True)
    if not made:
        raise SystemExit("no Shorts made")
    sheet(made)


if __name__ == "__main__":
    main()
