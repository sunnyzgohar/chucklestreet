"""Round 2 of the AI look: Mr. Bowly with his look LOCKED, in the owner's two picks (1 classic TV cartoon, 8 chibi).

Owner, 2026-12-21: "1 and 8 is good.. but for 1, make sure the character features are correctly defined as currently
the face looks a bit distorted". Round 1 (ai_styles.py) drew him small in a wide street shot, so his face got about
100 pixels and the 4-step model smeared it. Here faces are drawn BIG, with the 8-step model:
  design         3 full-body front views (seeds 101/202/303), portrait 896x1152, plain background
  faces1/faces2  6 head-and-shoulders expressions at 1024x1024 that all share seed 101, so the face keeps its shape
                 while only the expression words change
Runs ONLY on GitHub (workflow "AI model sheets", .github/workflows/ai-sheets.yml). Model code: ai_draw.py.

  python ai_sheets.py --list                 job keys (style-part), one per line
  python ai_sheets.py --job classic-faces1   draw one job into out/ai_sheets/
  python ai_sheets.py --sheets DIR           one labelled model sheet per style (needs Pillow only)
"""
import argparse
import gc
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "ai_sheets"
FONT = str(ROOT / "assets" / "fonts" / "Anton-Regular.ttf")
STEPS = 8

# Mr. Bowly's locked look. Round 1 drifted (thin, bearded, yellow coat), so plump and clean-shaven come early and the
# coat is "bright red" next to its gold buttons. The head version leaves out the legs so close-ups stay close.
HEAD = ("short plump man in his fifties, round friendly face, clean-shaven chin, bushy black moustache, "
        "thick black eyebrows, rosy cheeks, small black bowler hat with a thin mustard band, "
        "bright red double-breasted winter coat with gold buttons")
BODY = HEAD + ", round belly, black trousers, shiny black shoes"

STYLES = {  # key: (label, style words)
    "classic": ("1  CLASSIC TV CARTOON",
                "classic TV cartoon character, clean bold black outlines, flat bright cel colours, "
                "simple well-drawn symmetrical face, clear big eyes with black pupils, smooth rounded shapes"),
    "chibi": ("8  CHIBI",
              "chibi cartoon character, huge round head, tiny body, big shiny eyes, soft cel shading, "
              "clean outlines, cute proportions"),
}
DESIGN = "one character, full body, front view, standing straight, arms relaxed at the sides, plain white background"
DESIGN_SIZE, DESIGN_SEEDS = (896, 1152), (101, 202, 303)
FACE = "head and shoulders close-up, facing the viewer, plain white background"
FACE_SIZE, FACE_SEED = (1024, 1024), 101
EXPRESSIONS = [
    ("happy", "big happy smile, bright eyes"),
    ("smug", "smug half smile, one eyebrow raised, eyelids half closed"),
    ("angry", "angry frown, eyebrows pulled down into a V shape, clenched teeth"),
    ("shocked", "shocked, mouth wide open, eyes wide, eyebrows raised high"),
    ("worried", "worried, eyebrows tilted up in the middle, nervous wobbly mouth"),
    ("laughing", "laughing hard, eyes squeezed shut, mouth wide open, head tilted back"),
]
PARTS = ("design", "faces1", "faces2")
JOBS = [f"{style}-{part}" for style in STYLES for part in PARTS]  # keep in step with .github/workflows/ai-sheets.yml


def plan(job):
    """[(file name, prompt, seed, (width, height))] for one job."""
    style, part = job.split("-")
    words = STYLES[style][1]
    if part == "design":
        return [(f"{style}_design_s{seed}.png", f"{words}, {DESIGN}, {BODY}", seed, DESIGN_SIZE)
                for seed in DESIGN_SEEDS]
    first = 0 if part == "faces1" else 3
    return [(f"{style}_face{first + i + 1}_{name}.png", f"{words}, {FACE}, {expr}, {HEAD}", FACE_SEED, FACE_SIZE)
            for i, (name, expr) in enumerate(EXPRESSIONS[first:first + 3])]


def draw(job):
    import ai_draw as A

    items = plan(job)
    conds = A.encode([prompt for _, prompt, _, _ in items])
    A.lap("prompts encoded")
    unet = A.load_unet(STEPS)
    A.lap(f"{STEPS}-step UNet ready")
    latents = []
    for (name, _, seed, (w, h)), (cond, pooled) in zip(items, conds):
        latents.append(A.denoise(unet, cond, pooled, seed, w, h, STEPS))
        A.lap(f"{name} denoised")
    del unet
    gc.collect()
    OUT.mkdir(parents=True, exist_ok=True)
    for (name, *_), picture in zip(items, A.decode_all(latents)):
        picture.save(OUT / name)
        A.lap(f"saved {name}")


def sheets(src):
    """Per style: the 3 body designs on the left, the 6 expressions (3 x 2) on the right."""
    from PIL import Image, ImageDraw, ImageFont

    src = Path(src)
    src.mkdir(parents=True, exist_ok=True)  # still make the sheets (tiles "not drawn") if every job failed
    big, small = ImageFont.truetype(FONT, 40), ImageFont.truetype(FONT, 26)
    gap, top, bar = 14, 76, 38
    dw, dh = 300, 386  # 896 x 1152 scaled
    fw = fh = 300
    x_faces = gap + 3 * (dw + gap) + gap
    width = x_faces + 3 * (fw + gap)
    height = top + max(dh + bar, 2 * (fh + bar) + gap) + gap

    def tile(sheet, d, name, caption, x, y, w, h):
        f = src / name
        if f.exists():
            sheet.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
        else:
            d.rectangle([x, y, x + w - 1, y + h - 1], fill=(60, 60, 70))
            d.text((x + w // 2, y + h // 2), "not drawn", font=small, fill=(200, 200, 200), anchor="mm")
        d.text((x + 4, y + h + 5), caption, font=small, fill=(240, 240, 240))

    for style, (label, _) in STYLES.items():
        sheet = Image.new("RGB", (width, height), (22, 24, 34))
        d = ImageDraw.Draw(sheet)
        d.text((gap, 14), f"MR. BOWLY  -  {label}  -  round 2: locked look, 3 body designs + 6 expressions",
               font=big, fill=(255, 214, 64))
        for i, seed in enumerate(DESIGN_SEEDS):
            tile(sheet, d, f"{style}_design_s{seed}.png", f"BODY  seed {seed}", gap + i * (dw + gap), top, dw, dh)
        for i, (name, _) in enumerate(EXPRESSIONS):
            r, c = divmod(i, 3)
            tile(sheet, d, f"{style}_face{i + 1}_{name}.png", name.upper(),
                 x_faces + c * (fw + gap), top + r * (fh + bar + gap), fw, fh)
        out = src / f"00_SHEET_{style}.png"
        sheet.save(out)
        print("sheet:", out)


def main():
    ap = argparse.ArgumentParser(description="Round 2 AI model sheets for Mr. Bowly (GitHub only)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true", help="print the job keys")
    g.add_argument("--job", choices=JOBS, help="draw one job")
    g.add_argument("--sheets", metavar="DIR", help="make the model sheets from the pictures in DIR")
    a = ap.parse_args()
    if a.list:
        print("\n".join(JOBS))
    elif a.job:
        draw(a.job)
    else:
        sheets(a.sheets)


if __name__ == "__main__":
    main()
