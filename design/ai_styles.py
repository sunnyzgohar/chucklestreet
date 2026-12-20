"""AI 2D style board: Mr. Bowly drawn by an open image model in 12 TV-cartoon styles.

Runs ONLY on GitHub (workflow "AI style board", .github/workflows/ai-styles.yml) - never on the owner's PC.
Model: Stable Diffusion XL base 1.0 (Stability AI) with the 4-step SDXL-Lightning UNet (ByteDance). Both are
CreativeML Open RAIL++-M (commercial use of the pictures allowed) and download without an account or token.
GitHub's machines have no GPU, so everything runs in float32 on the CPU: a few minutes per picture.

The styles are the 2D ones from Kling's guide "cartoon styles for AI" (kling.ai/blog/cartoon-styles-for-ai) that
could carry a TV series. Prompts follow its formula: cartoon direction + subject + defining traits + setting.

  python ai_styles.py --list              style keys, one per line
  python ai_styles.py --style classic     draw one style (every seed) into out/ai_styles/
  python ai_styles.py --board DIR         labelled contact sheets of the pictures in DIR (needs Pillow only)
"""
import argparse
import gc
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "ai_styles"
FONT = str(ROOT / "assets" / "fonts" / "Anton-Regular.ttf")

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
LIGHTNING_REPO = "ByteDance/SDXL-Lightning"
LIGHTNING_FILE = "sdxl_lightning_4step_unet.safetensors"
STEPS = 4
W, H = 1344, 768  # an SDXL training size, close to 16:9 like the episodes
SEEDS = (101, 202)

# The same character every time; only the style words change. CLIP reads at most 77 tokens, so the style comes
# first and the whole prompt stays short (the run prints a warning if anything is cut).
SUBJECT = ("chubby middle-aged man with a bushy black moustache, small black bowler hat with a yellow band, "
           "red winter coat with gold buttons, black trousers, full body, facing the viewer, cheerful grin, "
           "snowy town street")

# (key, label on the board, style words). Keep the keys in step with the matrix in .github/workflows/ai-styles.yml.
STYLES = [
    ("classic", "Classic TV cartoon",
     "classic TV cartoon, rounded shapes, bold clean outlines, bright flat cel colours, expressive face"),
    ("rubber_hose", "1930s rubber hose",
     "1930s rubber hose cartoon, bendy noodle arms, pie-cut eyes, white gloves, vintage muted colours, film grain"),
    ("mid_century", "Mid-century modern",
     "1950s mid-century modern cartoon, flat geometric angular shapes, limited colour palette, retro print texture"),
    ("adult_sitcom", "Adult cartoon sitcom",
     "adult animated sitcom style, simple character design, thin even outlines, flat colours, big round eyes"),
    ("saturday_morning", "Saturday morning cartoon",
     "1990s Saturday morning TV cartoon, thick black outlines, strong silhouette, bold saturated colours"),
    ("modern_flat", "Modern flat TV cartoon",
     "modern TV cartoon, simple geometric shapes, thin clean lines, flat bright colours, big expressive eyes"),
    ("anime", "TV anime",
     "TV anime style, clean line art, anime cel shading, expressive anime eyes, detailed anime background"),
    ("chibi", "Chibi",
     "chibi style, huge head, tiny body, big sparkling eyes, cute exaggerated expression, soft cel shading"),
    ("comic_book", "Comic book",
     "American comic book art, heavy black ink, bold shadows, halftone dots, strong contrast"),
    ("newspaper_strip", "Newspaper comic strip",
     "newspaper comic strip, simple pen and ink drawing, light flat colours, clean lines"),
    ("paper_cut", "Paper cut-out",
     "layered paper cut-out art, cut paper shapes, soft drop shadows, paper texture"),
    ("ink_illustration", "Ink and wash illustration",
     "ink cartoon illustration, pen strokes, cross-hatching, sketchy linework, light watercolour wash"),
]
KEYS = [k for k, _, _ in STYLES]


def draw(key):
    """Draw one style for every seed. Peak memory stays near 12 GB (the GitHub runner has 16 GB)."""
    import torch
    from diffusers import AutoencoderKL, EulerDiscreteScheduler, UNet2DConditionModel
    from huggingface_hub import hf_hub_download
    from PIL import Image
    from safetensors import safe_open
    from transformers import CLIPTextModel, CLIPTextModelWithProjection, CLIPTokenizer

    n = KEYS.index(key) + 1
    words = STYLES[n - 1][2]
    prompt = f"{words}, {SUBJECT}"
    torch.set_grad_enabled(False)
    torch.set_num_threads(os.cpu_count() or 4)
    OUT.mkdir(parents=True, exist_ok=True)
    clock = time.time()

    def lap(what):
        print(f"[{time.time() - clock:6.0f} s] {what}", flush=True)

    print(f"style {n} {key}: {prompt}\nthreads: {torch.get_num_threads()}", flush=True)

    # 1. Prompt -> text embeddings (SDXL: penultimate hidden states of both CLIP encoders + pooled projection).
    #    Each encoder is freed before the UNet loads.
    hidden, pooled = [], None
    for sub in ("", "_2"):
        tok = CLIPTokenizer.from_pretrained(BASE, subfolder="tokenizer" + sub)
        cls = CLIPTextModel if sub == "" else CLIPTextModelWithProjection
        enc = cls.from_pretrained(BASE, subfolder="text_encoder" + sub, variant="fp16", torch_dtype=torch.float32)
        count = len(tok(prompt).input_ids)
        if count > tok.model_max_length:
            print(f"WARNING: prompt is {count} tokens; CLIP keeps only the first {tok.model_max_length}")
        ids = tok(prompt, padding="max_length", max_length=tok.model_max_length, truncation=True,
                  return_tensors="pt").input_ids
        res = enc(ids, output_hidden_states=True)
        hidden.append(res.hidden_states[-2])
        if sub == "_2":
            pooled = res.text_embeds
        del enc, res
        gc.collect()
    cond = torch.cat(hidden, dim=-1)
    lap(f"prompt encoded ({count} tokens)")

    # 2. The Lightning UNet, copied tensor by tensor into a float32 SDXL UNet (CPUs have no fast float16).
    unet = UNet2DConditionModel.from_config(UNet2DConditionModel.load_config(BASE, subfolder="unet"))
    params = unet.state_dict()
    path = hf_hub_download(LIGHTNING_REPO, LIGHTNING_FILE)
    with safe_open(path, framework="pt") as f:
        names = set(f.keys())
        if names != set(params):
            sys.exit(f"Lightning weights do not fit the SDXL UNet ({len(names ^ set(params))} names differ)")
        for name in names:
            params[name].copy_(f.get_tensor(name))
    del params
    gc.collect()
    unet.eval()
    lap("UNet ready")

    # Lightning wants Euler with "trailing" timesteps and no classifier-free guidance.
    sched = EulerDiscreteScheduler.from_pretrained(BASE, subfolder="scheduler", timestep_spacing="trailing")
    time_ids = torch.tensor([[H, W, 0, 0, H, W]], dtype=torch.float32)  # original size, crop, target size
    latents = {}
    for seed in SEEDS:
        sched.set_timesteps(STEPS)
        gen = torch.Generator().manual_seed(seed)
        x = torch.randn((1, 4, H // 8, W // 8), generator=gen) * sched.init_noise_sigma
        for t in sched.timesteps:
            eps = unet(sched.scale_model_input(x, t), t, encoder_hidden_states=cond,
                       added_cond_kwargs={"text_embeds": pooled, "time_ids": time_ids}).sample
            x = sched.step(eps, t, x).prev_sample
        latents[seed] = x
        lap(f"seed {seed} denoised")
    del unet
    gc.collect()

    # 3. Latents -> pictures.
    vae = AutoencoderKL.from_pretrained(BASE, subfolder="vae", variant="fp16", torch_dtype=torch.float32)
    for seed, x in latents.items():
        img = vae.decode(x / vae.config.scaling_factor).sample[0]
        arr = ((img.clamp(-1, 1) + 1) * 127.5).round().to(torch.uint8).permute(1, 2, 0).numpy()
        out = OUT / f"{n:02d}_{key}_s{seed}.png"
        Image.fromarray(arr).save(out)
        lap(f"saved {out.name}")


def board(src):
    """One labelled 4 x 3 contact sheet per seed, in the STYLES order."""
    from PIL import Image, ImageDraw, ImageFont

    src = Path(src)
    src.mkdir(parents=True, exist_ok=True)  # still make the sheets (all "not drawn") if every style failed
    cols, rows = 4, 3
    tw, th, gap, bar, top = 460, 263, 12, 44, 76
    bw = cols * tw + (cols + 1) * gap
    bh = top + rows * (th + bar) + (rows + 1) * gap
    big, small = ImageFont.truetype(FONT, 40), ImageFont.truetype(FONT, 28)
    for seed in SEEDS:
        sheet = Image.new("RGB", (bw, bh), (22, 24, 34))
        d = ImageDraw.Draw(sheet)
        d.text((gap, 14), f"MR. BOWLY IN 12 2D STYLES  -  AI samples, seed {seed}  "
                          "(same description, only the style words change)", font=big, fill=(255, 214, 64))
        for i, (key, label, _) in enumerate(STYLES):
            r, c = divmod(i, cols)
            x = gap + c * (tw + gap)
            y = top + gap + r * (th + bar + gap)
            f = src / f"{i + 1:02d}_{key}_s{seed}.png"
            if f.exists():
                sheet.paste(Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
            else:
                d.rectangle([x, y, x + tw - 1, y + th - 1], fill=(60, 60, 70))
                d.text((x + tw // 2, y + th // 2), "not drawn", font=small, fill=(200, 200, 200), anchor="mm")
            d.text((x + 4, y + th + 6), f"{i + 1}  {label.upper()}", font=small, fill=(240, 240, 240))
        out = src / f"00_BOARD_seed{seed}.png"
        sheet.save(out)
        print("board:", out)


def main():
    ap = argparse.ArgumentParser(description="AI 2D style board for Mr. Bowly (GitHub only)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true", help="print the style keys")
    g.add_argument("--style", choices=KEYS, help="draw one style")
    g.add_argument("--board", metavar="DIR", help="make contact sheets from the pictures in DIR")
    a = ap.parse_args()
    if a.list:
        print("\n".join(KEYS))
    elif a.style:
        draw(a.style)
    else:
        board(a.board)


if __name__ == "__main__":
    main()
