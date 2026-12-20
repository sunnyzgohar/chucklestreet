"""Pilot 3 - GRANDPA'S WILD STORIES: Grandpa tells a fishing story; the thought bubble shows it growing with every
sentence; granddaughter Mia isn't buying it. Acting: Grandpa's eyes dart when he's caught, then a proud-sheepish
smile; Mia raises ONE eyebrow, crosses her arms, rolls her eyes, then can't help a fond smile. Subtitles + .srt.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

import toon as T
from toon import OL, Pen, Track, Blinker, draw_face, smooth, saccade

OUT = Path("C:/Users/Home/Desktop/Youtube/cartoon_examples")
OUT.mkdir(parents=True, exist_ok=True)
WORK = Path(__file__).parent / "out"
WORK.mkdir(exist_ok=True)
FLOOR = 760
G_SKIN, M_SKIN = (240, 200, 170), (215, 160, 120)
PANEL = (470, 60, 1060, 360)

V = T.Voices()
S = T.Script()
g1 = S.add("gpa", "When I was young, I caught a fish this big.", 1.3,
           V.say("When I was young, I caught a fish this big.", "am_santa", 0.92))
g2 = S.add("gpa", "No, no. This big! It pulled my boat across the whole lake!", g1.end + 0.55,
           V.say("No, no. This big! It pulled my boat across the whole lake!", "am_santa", 0.96))
m1 = S.add("mia", "Grandpa, last week it was a goldfish.", g2.end + 0.6,
           V.say("Grandpa, last week it was a goldfish.", "af_bella", 1.0, pitch=1.06))
g3 = S.add("gpa", "It was a very strong goldfish.", m1.end + 1.35,
           V.say("It was a very strong goldfish.", "am_santa", 0.9))
END = g3.end + 1.3
TOTAL = END + 2.0
BIG = g2.start + 0.8                                     # "This big!"

G_E = Track([
    (0.0, dict(smile=0.4, lid_l=0.2, lid_r=0.2, lx=-4)),
    (g1.start, dict(smile=0.6, bl=-6, br=-6, lx=-2, ly=-3)),                      # proud, remembering
    (BIG, dict(eye=1.15, lid_l=0.0, lid_r=0.0, bl=-11, br=-11, smile=0.7)),      # carried away
    (m1.start + 0.4, dict(eye=1.0, smile=0.0, til=0.5, tir=0.5, lx=-6, ly=1, lid_l=0.12, lid_r=0.12, bl=-2,
                          br=-2)),                                                # caught out
    (m1.end + 0.3, dict(lx=6, ly=-1)),                                            # eyes dart away...
    (m1.end + 0.75, dict(lx=-2, ly=2, smile=0.1)),                                # ...and back
    (g3.start, dict(smile=0.55, lid_l=0.35, lid_r=0.35, bl=-4, br=0, smirk=0.3, til=0, tir=0, lx=-5)),
], blend=0.28)
M_E = Track([
    (0.0, dict(smile=0.35, lx=6, ly=-3, lid_l=0.1, lid_r=0.1)),                   # listening
    (BIG + 0.6, dict(bl=-11, br=3, lid_l=0.32, lid_r=0.32, smile=0.0)),           # one eyebrow goes up
    (m1.start, dict(smirk=-0.25, lid_l=0.4, lid_r=0.4)),
    (g3.end + 0.15, dict(ly=-8, lx=2, lid_l=0.25, lid_r=0.25)),                   # eye roll...
    (g3.end + 0.8, dict(ly=-1, lx=6, smile=0.45, smirk=0.0, bl=-3, br=-3, lid_l=0.3, lid_r=0.3)),  # ...fond smile
], blend=0.3)
G_B, M_B = Blinker(11, TOTAL), Blinker(17, TOTAL)


def spread(t):                                           # how far Grandpa's hands are apart (0 = resting)
    if g1.start + 2.0 <= t < BIG:
        return 120 * smooth((t - g1.start - 2.0) / 0.35)
    if BIG <= t < g2.end + 0.3:
        return 120 + 150 * smooth((t - BIG) / 0.3)
    if g2.end + 0.3 <= t < g2.end + 0.9:
        return 270 * (1 - smooth((t - g2.end - 0.3) / 0.6))
    if g3.start + 0.6 <= t < g3.end + 0.2:
        return 40 * smooth((t - g3.start - 0.6) / 0.3)    # tiny goldfish gesture
    return 0.0


def fish_size(t):
    if t < BIG:
        return 1.0
    if t < g3.start + 0.5:
        return 1.0 + 1.1 * smooth((t - BIG) / 0.4)
    return 2.1 - 1.75 * smooth((t - g3.start - 0.5) / 0.4)


def boat_x(t):
    return 560 + 4 * math.sin(t * 3)                    # the boat stays; the SHORE races past (= dragged)


T0, DEC = BIG + 0.5, 0.8


def scroll(t):
    """How far the shoreline has slid by (px): fast while the big fish pulls, stops, then the tiny goldfish
    pulls even faster."""
    t1, t2 = g2.end, g3.start + 1.0
    if t < T0:
        return 0.0
    if t < t1:
        return 260 * (t - T0)
    p1 = 260 * (t1 - T0)
    if t < t1 + DEC:
        d = t - t1
        return p1 + 260 * (d - d * d / (2 * DEC))
    p2 = p1 + 260 * DEC / 2
    if t < t2:
        return p2
    return p2 + 430 * (t - t2)


def moving(t):
    return T0 <= t < g2.end + 0.4 or t >= g3.start + 1.0


# ---------------------------------------------------------------- background
def background():
    img = Image.new("RGBA", (T.RW, T.RH), (240, 220, 185, 255))
    p = Pen(img)
    for x in range(0, 1600, 70):
        p.rect((x, 0, x + 30, FLOOR), (233, 211, 174), r=0, w=0)
    p.rect((0, FLOOR, 1600, 900), (165, 118, 82), r=0, w=0)
    for y in (800, 850):
        p.line([(0, y), (1600, y)], w=2, fill=(140, 98, 66))
    p.line([(0, FLOOR), (1600, FLOOR)], w=6)
    p.ell((230, 765, 1380, 885), (175, 60, 60))
    p.ell((300, 785, 1310, 865), (200, 90, 80), w=0)
    p.rect((80, 110, 320, 380), (190, 225, 245))                                  # window + curtains
    p.rect((60, 100, 115, 420), (200, 80, 80), r=8)
    p.rect((285, 100, 340, 420), (200, 80, 80), r=8)
    p.line([(1515, 270), (1515, FLOOR)], w=8)                                     # floor lamp
    p.poly([(1460, 270), (1570, 270), (1545, 200), (1485, 200)], (245, 210, 120))
    p.rect((1080, 380, 1420, 700), (170, 60, 55), r=60)                           # armchair back
    p.rect((1060, 600, 1440, 730), (155, 52, 48), r=30)                           # seat
    p.rect((1460, 520, 1490, 540), (0, 0, 0, 0), r=0, w=0)
    return img


BG = T.paint_background(background())
ARMS_FRONT = [(1030, 520, 1120, 745), (1380, 520, 1470, 745)]


def thick(p, a, b, w, fill):
    p.stroke([a, b], w, fill)


def draw_grandpa(p, t):
    cx = 1250
    for x0 in (1175, 1265):                                                       # shins + shoes
        p.rect((x0, 690, x0 + 52, 790), (95, 75, 60), r=12)
        p.ell((x0 - 18, 772, x0 + 62, 805), (50, 40, 35))
    p.rect((1165, 625, 1335, 705), (95, 75, 60), r=30)                            # thighs
    p.rect((1160, 470, 1340, 690), (95, 130, 95), r=45)                           # cardigan
    for by in (530, 575, 620):
        p.ell((cx - 6, by - 6, cx + 6, by + 6), (230, 210, 150), w=2)
    sp = spread(t)
    for side in (-1, 1):
        sh = (cx + side * 80, 505)
        if sp > 1:
            hand = (cx + side * (110 + sp), 470 - sp * 0.25)
        else:
            hand = (cx + side * 125, 640)
        thick(p, sh, hand, 40, (95, 130, 95))
        p.ell((hand[0] - 24, hand[1] - 24, hand[0] + 24, hand[1] + 24), G_SKIN)
    for box in ARMS_FRONT:
        p.rect(box, (170, 60, 55), r=30)
    talking = S.speaking("gpa", t)
    nod = 2.5 * math.sin(t * 7) if talking else 1.2 * math.sin(t * 1.7)
    hx, hy = cx, 385 + nod
    p.ell((hx - 88, hy - 88, hx + 88, hy + 88), G_SKIN)
    for side in (-1, 1):
        p.ell((hx + side * 70 - 28, hy - 40, hx + side * 70 + 28, hy + 30), (245, 245, 245))   # side hair
    e = G_E.at(t)
    dx, dy = saccade(t, 11, 1.6)
    e = dict(e, lx=e["lx"] + dx, ly=e["ly"] + dy)
    draw_face(p, hx, hy - 6, 1.05, e, S.talk("gpa", t), G_SKIN, blink=G_B.amount(t), gap=34, mouth_dy=62,
              brow_fill=(245, 245, 245), brow_w=9)
    for side in (-1, 1):                                                          # round glasses
        p.ell((hx + side * 36 - 29, hy - 6 - 29, hx + side * 36 + 29, hy - 6 + 29), None, w=4)
    p.line([(hx - 8, hy - 6), (hx + 8, hy - 6)], w=4)
    p.poly([(hx - 48, hy + 34), (hx - 6, hy + 24), (hx + 6, hy + 24), (hx + 48, hy + 34), (hx + 30, hy + 48),
            (hx, hy + 40), (hx - 30, hy + 48)], (245, 245, 245), w=4)             # moustache
    p.ell((hx - 14, hy + 8, hx + 14, hy + 30), (225, 170, 140), w=3)              # nose


def draw_mia(p, t):
    cx = 430
    p.ell((330, 735, 530, 800), (70, 110, 190))                                   # crossed legs
    p.rect((365, 595, 495, 760), (150, 90, 190), r=40)                            # t-shirt
    crossed = t >= BIG + 0.9
    if crossed:
        p.rect((350, 650, 510, 684), (150, 90, 190), r=16)
        p.rect((350, 675, 510, 709), (150, 90, 190), r=16)
        p.ell((340, 650, 376, 686), M_SKIN, w=4)
        p.ell((484, 675, 520, 711), M_SKIN, w=4)
    else:
        for side in (-1, 1):
            thick(p, (cx + side * 55, 625), (cx + side * 85, 735), 30, (150, 90, 190))
            p.ell((cx + side * 85 - 18, 720, cx + side * 85 + 18, 756), M_SKIN, w=4)
    sway = 6 * math.sin(t * 2.2)
    hx, hy = cx, 520
    p.ell((hx + 40 + sway, 450, hx + 100 + sway, 560), (70, 45, 35))              # ponytail
    p.ell((hx - 72, hy - 72, hx + 72, hy + 72), M_SKIN)
    p.chord((hx - 76, hy - 80, hx + 76, hy + 40), 180, 360, (70, 45, 35), w=5)    # hair
    e = M_E.at(t)
    dx, dy = saccade(t, 17, 1.4)
    e = dict(e, lx=e["lx"] + dx, ly=e["ly"] + dy)
    draw_face(p, hx, hy + 4, 0.85, e, S.talk("mia", t), M_SKIN, blink=M_B.amount(t), gap=30, mouth_dy=50)


def panel(t):
    """The story inside Grandpa's thought bubble, drawn on its own layer and clipped to rounded corners."""
    x0, y0, x1, y1 = PANEL
    img = Image.new("RGBA", (int((x1 - x0) * T.F), int((y1 - y0) * T.F)), (190, 225, 250, 255))
    p = Pen(img, ox=-x0, oy=-y0)
    sc = scroll(t)
    for k in range(-1, 6):                                                        # far shore, slides left
        hx0 = x0 + (k * 170 - sc) % 1020 - 170
        p.ell((hx0, 200, hx0 + 200, 290), (115, 175, 105), w=0)
        p.rect((hx0 + 90, 186, hx0 + 100, 222), (120, 80, 50), r=2, w=0)
        p.ell((hx0 + 72, 160, hx0 + 118, 200), (80, 145, 80), w=0)
    p.rect((x0, 250, x1, y1), (70, 140, 200), r=0, w=0)
    wave = [(x, 250 + 6 * math.sin((x + sc * 1.3) / 28 + t * 4)) for x in range(x0, x1 + 10, 10)]
    p.line(wave, w=4, fill=(40, 100, 160))
    bx = boat_x(t)
    fs = fish_size(t)
    fx = bx + 150 + 45 * fs
    jump = 30 * abs(math.sin(t * 3)) * (1.4 <= fs <= 2.6)
    fy = 262 - jump - 10 * fs
    p.line([(bx + 30, 180), (fx - 50 * fs, fy)], w=2)                             # fishing line
    p.poly([(fx + 52 * fs, fy), (fx + 85 * fs, fy - 28 * fs), (fx + 85 * fs, fy + 28 * fs)],
           (245, 150, 50) if fs > 0.6 else (250, 200, 40), w=4)
    p.ell((fx - 60 * fs, fy - 28 * fs, fx + 60 * fs, fy + 28 * fs), (245, 150, 50) if fs > 0.6 else (250, 200, 40),
          w=4)
    p.ell((fx - 40 * fs - 7, fy - 8 * fs - 7, fx - 40 * fs + 7, fy - 8 * fs + 7), OL, w=0)
    p.rect((bx - 8, 190, bx + 22, 232), (200, 70, 60), r=6)                       # young grandpa
    p.ell((bx - 14, 158, bx + 28, 198), G_SKIN, w=4)
    p.chord((bx - 16, 154, bx + 30, 196), 180, 360, (40, 30, 30), w=3)
    p.line([(bx + 18, 208), (bx + 30, 180)], w=5)                                 # rod
    p.poly([(bx - 70, 228), (bx + 70, 228), (bx + 52, 262), (bx - 52, 262)], (150, 95, 55))   # boat
    if moving(t):                                                                 # wake behind the boat
        for k in range(3):
            p.line([(bx - 80 - k * 25, 240 + k * 7), (bx - 120 - k * 25, 240 + k * 7)], w=3, fill=(240, 250, 255))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), radius=int(40 * T.F), fill=255)
    return img, mask


def frame(i, t):
    layer = T.new_layer()
    lp = Pen(layer)
    draw_mia(lp, t)
    draw_grandpa(lp, t)
    img = T.cel_composite(BG, layer)
    p = Pen(img)
    if t >= g1.start + 0.4:                                                       # thought bubble pops in
        k = smooth((t - g1.start - 0.4) / 0.25)
        for cx, cy, r in ((1130, 300, 16), (1095, 335, 11)):
            p.ell((cx - r * k, cy - r * k, cx + r * k, cy + r * k), (255, 255, 255), w=4)
        pimg, mask = panel(t)
        if k < 0.999:
            sz = (max(1, int(pimg.size[0] * k)), max(1, int(pimg.size[1] * k)))
            pimg, mask = pimg.resize(sz), mask.resize(sz)
        cxp = ((PANEL[0] + PANEL[2]) / 2) * T.F
        cyp = ((PANEL[1] + PANEL[3]) / 2) * T.F
        img.paste(pimg, (int(cxp - pimg.size[0] / 2), int(cyp - pimg.size[1] / 2)), mask)
        d = ImageDraw.Draw(img)
        w = int(6 * T.F)
        d.rounded_rectangle((cxp - pimg.size[0] / 2, cyp - pimg.size[1] / 2, cxp + pimg.size[0] / 2,
                             cyp + pimg.size[1] / 2), radius=int(40 * T.F * k), outline=OL, width=w)
    out = T.camera(img, 1.0)
    sub = S.subtitle(t)
    if sub:
        T.draw_subtitle(out, sub)
    if t > END:
        T.title_card(out, "GRANDPA'S WILD STORIES", "Episode test", (t - END) / 0.4)
    return out


video = WORK / "grandpa_video.mp4"
T.render(frame, TOTAL, video)
mx = T.Mixer(TOTAL)
for ln in S.lines:
    mx.line(ln)
mx.sfx("pop-1.wav", g1.start + 0.4, 0.45)
mx.sfx("whoosh-medium-1s.wav", BIG + 0.5, 0.35)
mx.sfx("whoosh-short.wav", g3.start + 1.0, 0.35)
mx.music("music-cozy-acoustic.mp3", gain=0.15, duck=0.6, silence=[(m1.end + 0.1, g3.start)])
g = mx.finish(video, OUT / "pilot3_grandpas_wild_stories.mp4")
S.write_srt(OUT / "youtube_captions" / "pilot3_grandpas_wild_stories.srt")
print(f"wrote pilot 3 (loudness fix {g:+.1f} dB)", flush=True)
