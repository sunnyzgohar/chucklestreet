"""Shared AI drawing helpers for the design/ scripts. GitHub only - never run on the owner's PC.

Model: SDXL base 1.0 text encoders + VAE (Stability AI) and an SDXL-Lightning UNet (ByteDance), both CreativeML
Open RAIL++-M (commercial use allowed), downloaded without an account. Everything runs in float32 on the CPU
(GitHub's runners have no GPU, and CPUs have no fast float16). Peak memory stays near 12 GB of the runner's 16 GB
because the text encoders, the UNet and the VAE are never in memory at the same time: encode every prompt first,
then denoise every picture, then decode them all.

Long prompts: CLIP reads 77 tokens at a time, so a prompt is cut at commas into chunks of up to 75 tokens, each
chunk is encoded on its own and the chunks are joined (the usual SDXL long-prompt method). The pooled embedding
comes from the first chunk, so the most important words go first.
"""
import gc
import os
import time

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
LIGHTNING_REPO = "ByteDance/SDXL-Lightning"

_START = time.time()


def lap(what):
    print(f"[{time.time() - _START:6.0f} s] {what}", flush=True)


def _torch():
    import torch
    torch.set_grad_enabled(False)
    torch.set_num_threads(os.cpu_count() or 4)
    return torch


def _chunks(tok, text):
    """Token ids of `text`, cut at commas into chunks of at most 75 tokens."""
    chunks, cur = [], []
    for phrase in (p.strip() for p in text.split(",")):
        if not phrase:
            continue
        ids = tok(phrase + ",", add_special_tokens=False).input_ids[:75]
        if cur and len(cur) + len(ids) > 75:
            chunks.append(cur)
            cur = []
        cur = cur + ids
    if cur:
        chunks.append(cur)
    return chunks or [[]]


def encode(prompts):
    """One (cond, pooled) pair per prompt: penultimate layer of both SDXL CLIP encoders, joined feature-wise."""
    torch = _torch()
    from transformers import CLIPTextModel, CLIPTextModelWithProjection, CLIPTokenizer

    toks = [CLIPTokenizer.from_pretrained(BASE, subfolder=s) for s in ("tokenizer", "tokenizer_2")]
    # Both tokenizers share one BPE vocabulary, so one chunking serves both encoders (only the pad token differs).
    chunked = [_chunks(toks[0], text) for text in prompts]
    for text, chunks in zip(prompts, chunked):
        print(f"{sum(len(c) for c in chunks)} tokens in {len(chunks)} chunk(s): {text}", flush=True)

    hidden = [[] for _ in prompts]
    pooled = [None for _ in prompts]
    for tok, sub, cls in ((toks[0], "text_encoder", CLIPTextModel),
                          (toks[1], "text_encoder_2", CLIPTextModelWithProjection)):
        enc = cls.from_pretrained(BASE, subfolder=sub, variant="fp16", torch_dtype=torch.float32)
        for i, chunks in enumerate(chunked):
            parts = []
            for ids in chunks:
                row = [tok.bos_token_id] + ids + [tok.eos_token_id]
                row += [tok.pad_token_id] * (77 - len(row))
                out = enc(torch.tensor([row]), output_hidden_states=True)
                parts.append(out.hidden_states[-2])
                if sub == "text_encoder_2" and pooled[i] is None:
                    pooled[i] = out.text_embeds
            hidden[i].append(torch.cat(parts, dim=1))
        del enc
        gc.collect()
    return [(torch.cat(h, dim=-1), p) for h, p in zip(hidden, pooled)]


def load_unet(steps):
    """SDXL UNet in float32 with the SDXL-Lightning weights for `steps` (2, 4 or 8), copied tensor by tensor."""
    _torch()
    from diffusers import UNet2DConditionModel
    from huggingface_hub import hf_hub_download
    from safetensors import safe_open

    unet = UNet2DConditionModel.from_config(UNet2DConditionModel.load_config(BASE, subfolder="unet"))
    params = unet.state_dict()
    path = hf_hub_download(LIGHTNING_REPO, f"sdxl_lightning_{steps}step_unet.safetensors")
    with safe_open(path, framework="pt") as f:
        names = set(f.keys())
        if names != set(params):
            raise SystemExit(f"Lightning weights do not fit the SDXL UNet ({len(names ^ set(params))} names differ)")
        for name in names:
            params[name].copy_(f.get_tensor(name))
    del params
    gc.collect()
    return unet.eval()


def denoise(unet, cond, pooled, seed, width, height, steps):
    """Latents for one picture. Lightning wants Euler, "trailing" timesteps and no classifier-free guidance."""
    torch = _torch()
    from diffusers import EulerDiscreteScheduler

    sched = EulerDiscreteScheduler.from_pretrained(BASE, subfolder="scheduler", timestep_spacing="trailing")
    sched.set_timesteps(steps)
    gen = torch.Generator().manual_seed(seed)
    x = torch.randn((1, 4, height // 8, width // 8), generator=gen) * sched.init_noise_sigma
    time_ids = torch.tensor([[height, width, 0, 0, height, width]], dtype=torch.float32)  # size, crop, target
    for t in sched.timesteps:
        eps = unet(sched.scale_model_input(x, t), t, encoder_hidden_states=cond,
                   added_cond_kwargs={"text_embeds": pooled, "time_ids": time_ids}).sample
        x = sched.step(eps, t, x).prev_sample
    return x


def decode_all(latents):
    """Latents -> PIL pictures. Call after the UNet has been deleted."""
    torch = _torch()
    from diffusers import AutoencoderKL
    from PIL import Image

    vae = AutoencoderKL.from_pretrained(BASE, subfolder="vae", variant="fp16", torch_dtype=torch.float32)
    pictures = []
    for x in latents:
        img = vae.decode(x / vae.config.scaling_factor).sample[0]
        arr = ((img.clamp(-1, 1) + 1) * 127.5).round().to(torch.uint8).permute(1, 2, 0).numpy()
        pictures.append(Image.fromarray(arr))
    del vae
    gc.collect()
    return pictures
