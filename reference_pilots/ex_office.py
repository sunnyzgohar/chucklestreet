"""Pilot 2 - THE OFFICE ANIMALS: Mittens (lazy, deadpan cat employee - plain relaxed voice, never breathy) vs Mr. Hoot (stern owl boss).
Acting notes: no fake laughs. The cat opens ONE eye first, yawns silently, sits up slowly; the owl answers with a
slow, deadpan blink and a head tilt. Subtitles on every line + an .srt for YouTube captions.
"""
import math
from pathlib import Path

from PIL import Image

import toon as T
from toon import OL, Pen, Track, Blinker, draw_face, smooth, saccade

OUT = Path("C:/Users/Home/Desktop/Youtube/cartoon_examples")
OUT.mkdir(parents=True, exist_ok=True)
WORK = Path(__file__).parent / "out"
WORK.mkdir(exist_ok=True)
FLOOR = 780
CAT = (240, 165, 95)
CAT_D = (205, 125, 65)
OWL = (125, 92, 70)

# ---------------------------------------------------------------- voices + timing
V = T.Voices()
S = T.Script()
l1 = S.add("owl", "Mittens. The report was due at nine.", 2.6, V.say("Mittens. The report was due at nine.",
                                                                     "bm_george", 0.95))
t = l1.end + 2.1                                         # one eye, two eyes, silent yawn
l2 = S.add("cat", "It's right here. I've been keeping it warm.", t,
           V.say("It's right here. I've been keeping it warm.", "af_sarah", 0.94))
t = l2.end + 1.35                                        # owl's slow deadpan blink
l3 = S.add("owl", "Why is it covered in fur?", t, V.say("Why is it covered in fur?", "bm_george", 0.97))
t = l3.end + 0.5
l4 = S.add("cat", "That's the executive summary.", t, V.say("That's the executive summary.", "af_sarah", 0.96))
TOTAL = l4.end + 2.9
END = l4.end + 0.9

CAT_E = Track([
    (0.0, dict(lid_l=1.0, lid_r=1.0, smile=0.25)),                               # asleep
    (l1.end + 0.25, dict(lid_r=0.35, lx=5, ly=-1)),                              # one eye opens
    (l1.end + 0.85, dict(lid_l=0.5, lid_r=0.45)),                                # then the other, unimpressed
    (l1.end + 1.2, dict(jaw=0.9, lid_l=0.85, lid_r=0.85, smile=0.0)),            # silent yawn
    (l1.end + 1.9, dict(jaw=0.0, lid_l=0.45, lid_r=0.45, smile=0.35)),
    (l2.start + 0.2, dict(smile=0.45, lid_l=0.4, lid_r=0.4, lx=6, ly=-2)),
    (l3.start, dict(lid_l=0.35, lid_r=0.35, smile=0.3)),
    (l4.start, dict(lid_l=0.62, lid_r=0.62, smile=0.75, lx=4)),                   # content happy squint
], blend=0.3)
OWL_E = Track([
    (0.0, dict(lid_l=0.2, lid_r=0.2, lx=-4, ly=4)),
    (l1.start, dict(lid_l=0.32, lid_r=0.32, lx=-6, ly=5)),                        # stern
    (l2.end + 0.25, dict(lid_l=1.0, lid_r=1.0)),                                  # slow blink...
    (l2.end + 0.75, dict(lid_l=0.3, lid_r=0.3)),                                  # ...open, unchanged face
    (l3.start, dict(lid_l=0.12, lid_r=0.12, eye=1.08, lx=-5, ly=2)),              # puzzled
    (l4.end + 0.2, dict(lid_l=0.45, lid_r=0.45, lx=-3, ly=6)),                    # resigned
], blend=0.33)
CAT_B, OWL_B = Blinker(5, TOTAL), Blinker(9, TOTAL)


def owl_x(t):
    if t < 1.0:
        return 1720.0
    k = smooth((t - 1.0) / 1.3)
    return 1720 - (1720 - 1185) * k


def tuft(t):                                             # -1 stern (tips inward) .. +1 raised (surprised)
    if l3.start - 0.2 <= t < l4.start:
        return 1.0
    if l1.start <= t < l2.end + 1.0:
        return -1.0
    return -0.2


# ---------------------------------------------------------------- background
def background():
    img = Image.new("RGBA", (T.RW, T.RH), (226, 216, 196, 255))
    p = Pen(img)
    for x in range(0, 1600, 80):
        p.rect((x, 0, x + 40, FLOOR), (220, 209, 188), r=0, w=0)
    p.rect((0, FLOOR, 1600, 900), (172, 146, 116), r=0, w=0)
    p.line([(0, FLOOR), (1600, FLOOR)], w=6)
    p.rect((1230, 110, 1500, 380), (185, 220, 245))                               # window + skyline
    for x0, h in ((1240, 120), (1290, 180), (1350, 90), (1400, 150), (1450, 110)):
        p.rect((x0, 380 - h, x0 + 45, 380), (150, 170, 200), r=2, w=0)
    p.line([(1365, 110), (1365, 380)], w=6)
    p.line([(1230, 245), (1500, 245)], w=6)
    p.rect((110, 640, 210, FLOOR), (180, 100, 70), r=10)                          # plant
    for lx, ly in ((120, 560), (160, 520), (200, 565), (140, 600), (185, 600)):
        p.ell((lx - 32, ly - 45, lx + 32, ly + 45), (80, 150, 90))
    p.rect((360, 560, 1080, 592), (160, 110, 75), r=6)                            # desk
    p.rect((390, 592, 420, FLOOR), (140, 95, 65), r=4)
    p.rect((1020, 592, 1050, FLOOR), (140, 95, 65), r=4)
    p.rect((800, 400, 1000, 540), (50, 55, 65), r=10)                             # monitor
    for k, h in enumerate((40, 70, 55, 90)):
        p.rect((830 + k * 38, 520 - h, 856 + k * 38, 520), (90, 200, 160), r=2, w=0)
    p.rect((885, 540, 915, 560), (60, 64, 74), r=2)
    p.rect((470, 528, 725, 562), (250, 250, 245), r=4)                            # the report
    for y in (536, 544, 552):
        p.line([(485, y), (705, y)], w=2, fill=(190, 190, 200))
    p.ell((240, 130, 360, 250), (255, 255, 255))                                  # wall clock face
    return img


BG = T.paint_background(background())


def clock(p, t):
    cx, cy = 300, 190
    p.line([(cx, cy), (cx - 30, cy + 8)], w=7)                                    # hour hand ~9:40
    p.line([(cx, cy), (cx - 38, cy - 30)], w=5)                                   # minute hand
    a = -math.pi / 2 + int(t) * math.pi / 30                                      # second hand ticks
    p.line([(cx, cy), (cx + 48 * math.cos(a), cy + 48 * math.sin(a))], w=2, fill=(190, 50, 50))
    p.ell((cx - 6, cy - 6, cx + 6, cy + 6), OL, w=0)


def draw_cat(p, t):
    breathe = 3 * math.sin(t * 2.6)
    rise = 38 * smooth((t - (l2.start - 0.3)) / 0.7)
    swish = math.sin(t * (4.5 if t >= l4.start else 1.6)) * (22 if t >= l4.start else 10)
    tail = [(722, 545), (760, 538 - swish * 0.3), (792, 505 - swish * 0.6), (790, 470 - swish)]
    p.stroke(tail, 18, CAT)
    p.ell((470, 458 - breathe - rise * 0.3, 732, 562), CAT)                       # body loaf
    for sx in (600, 640, 680):
        p.line([(sx, 470 - rise * 0.3), (sx - 10, 500 - rise * 0.3)], w=6, fill=CAT_D)
    pat = 10 * abs(math.sin((t - l2.start) * 9)) if l2.start <= t < l2.start + 1.3 else 0
    p.ell((488, 538, 532, 566), CAT)
    p.ell((548, 538 - pat, 592, 566 - pat), CAT)
    hx, hy = 540, 455 - rise - breathe * 0.4
    for side in (-1, 1):                                                          # ears
        p.poly([(hx + side * 52, hy - 28), (hx + side * 40, hy - 88), (hx + side * 10, hy - 55)], CAT)
        p.poly([(hx + side * 44, hy - 40), (hx + side * 38, hy - 72), (hx + side * 22, hy - 55)], (240, 150, 150),
               w=0)
    p.ell((hx - 64, hy - 60, hx + 64, hy + 58), CAT)
    e = CAT_E.at(t)
    draw_face(p, hx, hy - 8, 0.85, e, S.talk("cat", t), CAT, blink=CAT_B.amount(t) if e["lid_l"] < 0.9 else 0,
              gap=28, brows=False, mouth_dy=36, mouth_w=0.55)
    p.poly([(hx - 7, hy + 12), (hx + 7, hy + 12), (hx, hy + 20)], (235, 120, 130), w=2)
    for side in (-1, 1):
        for k in (-1, 0, 1):
            p.line([(hx + side * 22, hy + 20 + k * 6), (hx + side * 62, hy + 14 + k * 12)], w=2)


def draw_owl(p, t):
    ox = owl_x(t)
    walking = 1.0 <= t < 2.3
    bob = -abs(math.sin(t * 9)) * 8 if walking else 0
    tilt = 10 * smooth((t - l3.start + 0.2) / 0.4) if l3.start - 0.2 <= t < l4.start + 0.4 else 0
    for side in (-1, 1):                                                          # feet
        lift = 10 * max(0, math.sin(t * 9 * side)) if walking else 0
        p.ell((ox + side * 40 - 22, FLOOR - 14 - lift, ox + side * 40 + 22, FLOOR + 4 - lift), (240, 160, 60), w=4)
    p.ell((ox - 115, 390 + bob, ox + 115, FLOOR - 4), OWL)                         # body
    p.ell((ox - 75, 520 + bob, ox + 75, FLOOR - 20), (225, 205, 170), w=4)         # belly
    for cy in (580, 625, 670, 715):
        for cxo in (-30, 0, 30):
            p.line([(ox + cxo - 9, cy + bob), (ox + cxo, cy + 8 + bob), (ox + cxo + 9, cy + bob)], w=3,
                   fill=(170, 140, 110))
    wing_up = l1.start + 0.6 <= t < l1.end - 0.2                                  # points at the clock
    p.ell((ox + 88, 520 + bob, ox + 140, 700 + bob), (105, 76, 58))
    if wing_up:                                    # left wing points up-left, toward the clock on the far wall
        p.poly([(ox - 95, 540 + bob), (ox - 125, 520 + bob), (ox - 260, 420), (ox - 238, 398)], (105, 76, 58))
    else:
        p.ell((ox - 140, 520 + bob, ox - 88, 700 + bob), (105, 76, 58))
    p.poly([(ox - 14, 548 + bob), (ox + 14, 548 + bob), (ox + 8, 600 + bob), (ox, 640 + bob), (ox - 8, 600 + bob)],
           (200, 50, 55), w=4)                                                    # tie
    fy = 470 + bob
    tu = tuft(t)
    for side in (-1, 1):                                                          # ear tufts
        tip = (ox + side * (92 - 20 * (tu < 0) * abs(tu) - 6 * tu), fy - 118 - 18 * max(0, tu) + tilt * side * 0.6)
        p.poly([(ox + side * 98, fy - 60), tip, (ox + side * 55, fy - 72)], OWL)
    p.ell((ox - 112, fy - 70 + tilt * 0.3, ox + 112, fy + 66 + tilt * 0.3), (235, 220, 195))   # face disk
    e = OWL_E.at(t)
    dx, dy = saccade(t, 9, 1.5)
    e = dict(e, lx=e["lx"] + dx, ly=e["ly"] + dy)
    draw_face(p, ox + tilt * 0.4, fy + tilt * 0.3, 1.35, e, (0, "A"), (235, 220, 195), blink=OWL_B.amount(t),
              iris=(250, 195, 60), gap=36, brows=False, beak=True)
    lvl, _ = S.talk("owl", t)
    op = lvl * 5
    p.poly([(ox - 16, fy + 30), (ox + 16, fy + 30), (ox, fy + 58)], (240, 160, 60), w=4)
    if op:
        p.poly([(ox - 12, fy + 50 + op), (ox + 12, fy + 50 + op), (ox, fy + 64 + op)], (225, 140, 50), w=3)


def frame(i, t):
    img = BG.copy()
    clock(Pen(img), t)
    layer = T.new_layer()
    p = Pen(layer)
    draw_cat(p, t)
    draw_owl(p, t)
    img = T.cel_composite(img, layer)
    zoom = 1.0 + 0.18 * smooth((t - l3.start + 0.1) / 0.5) if t >= l3.start - 0.1 else 1.0   # slow push-in
    out = T.camera(img, zoom, cx=860, cy=470)
    sub = S.subtitle(t)
    if sub:
        T.draw_subtitle(out, sub)
    if t > END:
        T.title_card(out, "THE OFFICE ANIMALS", "Episode test", (t - END) / 0.4)
    return out


video = WORK / "office_video.mp4"
T.render(frame, TOTAL, video)
mx = T.Mixer(TOTAL)
for ln in S.lines:
    mx.line(ln)
for s in range(int(TOTAL)):
    mx.sfx("clock-tick.wav", s, 0.12)
for k in range(5):
    mx.sfx("tick-soft.wav", 1.05 + k * 0.33, 0.25)
mx.music("music-lofi-lobby.mp3", gain=0.15, duck=0.6)
g = mx.finish(video, OUT / "pilot2_the_office_animals.mp4")
S.write_srt(OUT / "youtube_captions" / "pilot2_the_office_animals.srt")
print(f"wrote pilot 2 (loudness fix {g:+.1f} dB)", flush=True)
