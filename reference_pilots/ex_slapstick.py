"""Pilot 1 - SILENT SLAPSTICK: "Mr. Bowly" (no dialogue: works in every country, no voice cost, no AI-voice risk).
Gag: Pip smugly steps over a banana peel, shows off to the camera... and walks into a lamppost.
Comedy beats: anticipation -> smug -> pride -> impact (squash, camera shake, music drops out) -> dizzy -> sheepish.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import comedy_sfx as C
import toon as T
from toon import OL, Pen, Track, Blinker, draw_face, smooth, lerp, star, saccade

OUT = Path("C:/Users/Home/Desktop/Youtube/cartoon_examples")
MODE = sys.argv[1] if len(sys.argv) > 1 else "flat"     # classic | flat | cutout
T.STYLE["mode"] = MODE
OUT.mkdir(parents=True, exist_ok=True)
WORK = Path(__file__).parent / "out"
WORK.mkdir(exist_ok=True)
TOTAL = 15.5
BASE = 700
SKIN = (250, 215, 175)
COAT = (232, 85, 62)        # signature tomato-red coat (reads at thumbnail size)
HAT = (40, 42, 62)
BAND = (255, 200, 60)
BUTTON = (250, 245, 235)
BONK = 8.2

# ---------------------------------------------------------------- background: two planes (parallax)
def background_far():
    """Sky + distant city: moves at ~half the camera speed."""
    img = Image.new("RGBA", (T.RW, T.RH), (186, 226, 247, 255))
    p = Pen(img)
    p.ell((1250, 70, 1390, 210), (255, 228, 120), w=0)
    for x0, w, h, c in ((-60, 210, 300, (204, 212, 236)), (170, 140, 370, (188, 198, 228)),
                        (330, 200, 240, (210, 216, 238)), (560, 150, 330, (194, 203, 231)),
                        (740, 220, 260, (206, 213, 237)), (990, 160, 390, (186, 196, 227)),
                        (1180, 210, 280, (202, 210, 235)), (1420, 220, 340, (192, 201, 230))):
        p.rect((x0, BASE - h, x0 + w, BASE + 40), c, r=8, w=0)
        for wy in range(BASE - h + 30, BASE - 30, 46):
            for wx in range(x0 + 22, x0 + w - 26, 42):
                p.rect((wx, wy, wx + 18, wy + 24), (226, 233, 248), r=3, w=0)
    return img


def background_near():
    """Street plane (transparent above the pavement): moves with the camera, like the character."""
    img = Image.new("RGBA", (T.RW, T.RH), (0, 0, 0, 0))
    p = Pen(img)
    p.rect((0, BASE, 1600, 900), (232, 222, 205), r=0, w=0)
    p.rect((0, BASE, 1600, BASE + 9), (212, 199, 178), r=0, w=0)
    p.rect((0, 800, 1600, 900), (88, 94, 120), r=0, w=0)
    p.rect((0, 800, 1600, 808), (70, 75, 100), r=0, w=0)
    for x in range(40, 1600, 160):
        p.rect((x, 845, x + 80, 857), (255, 214, 92), r=3, w=0)
    pc = (640, BASE - 8)                                 # banana peel (big enough to read at phone size)
    for tip in ((-74, 4), (74, 4), (0, -42)):            # chunky petals that read at phone size
        p.poly([(pc[0] - 24, pc[1] + 2), (pc[0] + 24, pc[1] + 2), (pc[0] + tip[0], pc[1] + tip[1])],
               (242, 186, 36), w=5)
        p.ell((pc[0] + tip[0] * 0.92 - 6, pc[1] + tip[1] * 0.92 - 6, pc[0] + tip[0] * 0.92 + 6,
               pc[1] + tip[1] * 0.92 + 6), (120, 82, 40), w=0)
    p.ell((pc[0] - 28, pc[1] - 20, pc[0] + 28, pc[1] + 10), (250, 205, 50), w=5)
    p.rect((1086, 230, 1114, BASE), (58, 62, 92), r=6)  # lamppost
    p.poly([(1070, BASE), (1130, BASE), (1118, BASE - 30), (1082, BASE - 30)], (48, 52, 80))
    p.rect((1056, 196, 1144, 236), (48, 52, 80), r=8)
    p.ell((1070, 226, 1130, 270), (255, 226, 130))
    return img


FAR = T.paint_background(background_far())
NEAR = background_near()

# ---------------------------------------------------------------- timeline
def pip_x(t):
    if t < 0.3:
        return 120.0
    if t < 3.0:
        k = (t - 0.3) / 2.7
        return 120 + 400 * (1 - (1 - k) ** 2)
    if t < 4.4:
        return 520.0
    if t < 5.6:
        return 520 + 200 * smooth((t - 4.4) / 1.2)
    if t < 6.6:
        return 720.0
    if t < BONK:
        k = (t - 6.6) / (BONK - 6.6)
        return 720 + 292 * k                             # body edge meets the pole exactly at BONK
    return 1012 - 28 * smooth((t - BONK) / 0.25)


def walking(t):
    return 0.3 <= t < 3.0 or 6.6 <= t < BONK


EXPR = Track([
    (0.0, dict(smile=0.3, lx=4, lid_l=0.15, lid_r=0.15)),
    (3.05, dict(lx=2, ly=7, bl=-7, br=-7, smile=0.0, eye=1.1)),                 # notices the peel
    (3.8, dict(lid_l=0.45, lid_r=0.45, smirk=0.7, smile=0.15, bl=-9, br=2, lx=3, ly=4, eye=1.0)),   # smug
    (5.6, dict(lx=0, ly=1, smile=0.8, lid_l=0.32, lid_r=0.32, bl=-3, br=-3, smirk=0.0)),   # proud, to camera
    (6.6, dict(smile=0.6, lid_l=0.38, lid_r=0.38)),
    (BONK, dict(eye=1.3, lid_l=0.0, lid_r=0.0, smile=-0.2, bl=-10, br=-10)),
    (11.0, dict(eye=1.0, lid_l=0.5, lid_r=0.5, smile=0.0, bl=0, br=0, til=0.6, tir=0.6)),   # groggy
    (11.7, dict(smile=0.35, lid_l=0.25, lid_r=0.25, til=0.9, tir=0.9, lx=0, ly=2)),       # embarrassed
    (12.8, dict(smile=0.6, lid_l=0.3, lid_r=0.3, til=0.7, tir=0.7)),                     # sheepish grin
], blend=0.25)
BLINK = Blinker(3, TOTAL)


def hat_offset(t):
    if 5.9 <= t < 6.5:                                   # tips his hat
        return -24 * math.sin(math.pi * (t - 5.9) / 0.6), 0
    if BONK <= t < 11.5:
        up = -190 * smooth((t - BONK) / 0.45)
        if t > 10.9:
            up = -190 * (1 - smooth((t - 10.9) / 0.6))
        return up, 14 * math.sin(t * 6)
    return 0, 0


def draw_pip(p, t):
    x = pip_x(t)
    wob = 7 * math.sin(t * 7) if BONK + 0.2 <= t < 11.3 else 0
    x += wob
    sink = 34 * smooth((t - 8.8) / 1.5) if t < 11.6 else 34 * (1 - smooth((t - 11.6) / 0.8))
    sx = sy = 1.0
    if t >= BONK:                                        # impact squash, damped
        b = math.exp(-(t - BONK) * 11) * math.cos((t - BONK) * 34)
        sx, sy = 1 + 0.16 * b, 1 - 0.16 * b
    if 4.15 <= t < 4.45:                                 # anticipation dip before the big step
        sy *= 1 - 0.06 * math.sin(math.pi * (t - 4.15) / 0.3)
    lift = 70 * math.sin(math.pi * smooth((t - 4.4) / 1.2)) if 4.4 <= t < 5.6 else 0
    rise = 14 * math.sin(math.pi * smooth((t - 4.4) / 1.2)) if 4.4 <= t < 5.6 else 0
    ph = t * 12
    sw = 13 * math.sin(ph) if walking(t) else 0
    bob = -abs(math.sin(ph)) * 7 if walking(t) else 0

    def Q(dx, dy):                                       # local (feet-anchored) -> scene, with squash
        return x + dx * sx, BASE + (dy - rise + bob * (dy < -60) + sink * (dy < -60)) * sy

    shw = 80 * sx                                        # soft ground shadow: grounds him on the street
    p.d.ellipse(p.P(x - shw, BASE - 10, x + shw, BASE + 12), fill=(20, 24, 50, 48))
    if BONK <= t < BONK + 0.35:                          # IMPACT burst where his head meets the pole
        T.burst(p, 1080, 430, 95, (t - BONK) / 0.35)

    # legs + shoes
    for side, swing, lft in ((-1, sw, 0), (1, -sw, lift)):
        lx = 22 * side + swing
        top = Q(lx, -60)
        bot = Q(lx, -lft - 6)
        if sink > 2 and lft == 0:
            bot = Q(lx + side * sink * 0.6, -6)
        p.line([top, bot], w=18)
        p.ell((bot[0] - 14 + side * 4, bot[1] - 9, bot[0] + 20 + side * 4, bot[1] + 9), (40, 40, 48), w=4)
    # arms
    arm_up = 5.85 <= t < 6.55
    shrug = 12.8 <= t < 13.7
    sh_y = -150
    for side in (-1, 1):
        s0 = Q(62 * side, sh_y)
        if arm_up and side == 1:
            e = Q(70, -270)
        elif shrug:
            e = Q(95 * side, -175 - 12 * math.sin(math.pi * (t - 12.8) / 0.9))
        else:
            e = Q(70 * side + (-sw * 0.8 if side == 1 else sw * 0.8), -95)
        p.line([s0, e], w=20)
        p.ell((e[0] - 13, e[1] - 13, e[0] + 13, e[1] + 13), SKIN, w=4)
    # body (coat)
    a, b = Q(-72, -205), Q(72, -45)
    p.ell((a[0], a[1], b[0], b[1]), COAT)
    for by in (-160, -120, -85):
        bx, byy = Q(0, by)
        p.ell((bx - 5, byy - 5, bx + 5, byy + 5), BUTTON, w=2)
    # head
    hx, hy = Q(0, -262)
    r = 62 * (sx + sy) / 2
    p.ell((hx - r, hy - r, hx + r, hy + r), SKIN)
    e = EXPR.at(t)
    dx, dy = saccade(t, 3) if not (BONK <= t < 11.0) else (0, 0)
    e = dict(e, lx=e["lx"] + dx * 0.4, ly=e["ly"] + dy * 0.4)
    spiral = t if BONK + 0.12 <= t < 11.0 else None
    draw_face(p, hx, hy - 6, 1.0, e, (0, "A"), SKIN, blink=BLINK.amount(t) if spiral is None else 0, gap=24,
              mouth_dy=32, mouth_w=0.8, spiral_t=spiral)
    p.poly([(hx - 26, hy + 14), (hx, hy + 8), (hx + 26, hy + 14), (hx + 18, hy + 22), (hx, hy + 17),
            (hx - 18, hy + 22)], (60, 45, 40), w=3)                                   # moustache
    # bowler hat
    up, hxo = hat_offset(t)
    hb = hy - r + 18 + up
    if BONK <= t < BONK + 0.45:                          # 3) speed lines under the hat as it rockets up
        T.speed_lines(p, hx + hxo, hb + 30, n=3, length=55, fill=(255, 255, 255))
    if 10.9 <= t < 11.45:                                # ...and above it as it drops back on
        T.speed_lines(p, hx + hxo, hb - 120, n=3, length=50, fill=(255, 255, 255))
    p.ell((hx - 62 + hxo, hb - 6, hx + 62 + hxo, hb + 12), HAT, w=4)       # brim
    p.ell((hx - 44 + hxo, hb - 52, hx + 44 + hxo, hb + 10), HAT, w=4)      # dome
    p.rect((hx - 44 + hxo, hb - 10, hx + 44 + hxo, hb), BAND, r=2, w=0)    # band
    # dizzy stars
    if BONK + 0.12 <= t < 11.0:
        for k in range(3):
            ang = t * 5 + k * 2 * math.pi / 3
            star(p, hx + 78 * math.cos(ang), hy - 82 + 16 * math.sin(ang), 13)


def cam_x(t):
    # follows Pip a little behind him (smooth), holds still around the impact so the shake reads
    if t >= BONK - 0.3:
        return pip_x(BONK - 0.3) + 60
    return pip_x(max(0.0, t - 0.3)) + 60


def frame(i, t):
    layer = T.new_layer()                                # character over the near (street) plane
    draw_pip(Pen(layer), t)
    near = T.cel_composite(NEAR, layer)
    shake = 0.0
    if BONK <= t < BONK + 0.45:
        shake = 14 * math.exp(-(t - BONK) * 9) * math.sin((t - BONK) * 85)
    out = T.camera_layers(FAR, near, 1.5, cx=cam_x(t), cy=470, dx=shake, dy=shake * 0.5)
    if t > 13.8:
        T.title_card(out, "MR. BOWLY", "The Man Who Never Looks Up", (t - 13.8) / 0.4)
    return out


video = WORK / f"slapstick_video_{MODE}.mp4"
T.render(frame, TOTAL, video)
mx = T.Mixer(TOTAL)
STEP = math.pi / 12                                    # one foot plant every 0.262 s (walk cycle)


def steps(a, b):
    k, out = 0, []
    while a + k * STEP < b:
        out.append(a + k * STEP)
        k += 1
    return out


# funky groove whose eighth notes land exactly on Pip's footsteps (tempo derived from the walk cycle)
bed = C.funky_bed(TOTAL, bpm=60 / (2 * STEP), start=0.3)
SR = C.SR
for a0, a1 in ((BONK - 0.02, BONK + 1.25), (12.45, TOTAL)):      # comedic silences: the impact, the sad trombone
    i, j = int(a0 * SR), min(len(bed), int(a1 * SR))
    bed[i:j] = 0
    k = min(i, int(0.08 * SR))
    bed[i - k:i] *= np.linspace(1, 0, k)
i = int((BONK + 1.25) * SR)
bed[i:i + int(0.6 * SR)] *= np.linspace(0, 1, int(0.6 * SR))      # groove limps back in (he's still dizzy)
mx.add(bed, 0, 0.42)

walk1 = ["C3", "E3", "G3", "A3", "G3", "E3"]                      # mickey-mousing: a bass note on every footstep
for k, st in enumerate(steps(0.3, 3.0)):
    mx.add(C.pizz(C.hz(walk1[k % 6]), 0.4), st, 0.5)
mx.add(C.xylo_run(["E5", "G5"], step=0.14), 3.05, 0.55)          # "huh?" - he spots the peel
mx.add(C.slide_whistle(620, 900, 0.55), 3.85, 0.33)              # sly, smug
mx.add(C.slide_whistle(480, 1350, 0.6), 4.45, 0.45)              # the big careful step: leg goes up...
mx.add(C.slide_whistle(1350, 560, 0.45), 5.1, 0.42)              # ...and down
mx.add(C.boop(), 5.55, 0.5)                                       # foot lands safely
mx.add(C.ta_da(), 5.85, 0.5)                                      # hat tip: ta-da!
mx.sfx("bell-ding.wav", 6.05, 0.22)                               # sparkle
walk2 = ["G3", "B3", "D4", "B3"]
for k, st in enumerate(steps(6.6, BONK)):
    mx.add(C.pizz(C.hz(walk2[k % 4]), 0.35), st, 0.5)
mx.add(C.bonk(), BONK, 1.0)                                       # BONK
mx.sfx("dry-thud.wav", BONK, 0.5)
mx.add(C.cymbal(), BONK + 0.02, 0.4)
mx.add(C.boing(), BONK + 0.2, 0.5)                                # head vibrates
for k in range(5):
    mx.add(C.tweet(2), 8.7 + k * 0.42, 0.3)                       # birds circle his head
mx.add(C.slide_whistle(1100, 260, 1.5), 8.95, 0.32)               # slowly sinks
mx.add(C.boop(700, 220, 0.14), 11.5, 0.6)                         # hat lands back on
mx.add(C.squeak(), 11.95, 0.45)                                   # embarrassed blink
mx.add(C.sad_trombone(), 12.6, 0.62)                              # wah wah wah waaah
g = mx.finish(video, OUT / f"MrBowly_pilot_{MODE}.mp4")
print(f"wrote pilot 1 in {MODE} style (loudness fix {g:+.1f} dB)", flush=True)
