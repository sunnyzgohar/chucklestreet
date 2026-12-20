"""Reusable sets. Mr. Bowly's home: his house, the front path, the picket fence + gate, Pidge's lamp, the town behind.

Every episode at home uses the same geography so viewers learn the place:
    door (x 222-338) | step (to x 360) | front path (ice in winter) | snow bank | fence 1235-1600, gate 1332-1428 |
    Pidge's lamp x 1480 | road + bus stop just beyond the gate (behind the fence)
Plates: far (sky + town, parallax), near_back (the road, behind everything), near_front (garden, house, fence...).
Characters walk on BASE. Logical canvas 1600 x 900 (see toon.py).
"""
import math

from PIL import Image

import toon as T
from toon import Pen

BASE = 700
DOOR_X = 282              # standing in the doorway
STEP_X = 400              # top of the step
MAT_X0, MAT_X1 = 236, 336
ICE0, ICE1 = 350, 1305
GATE_X = 1385             # middle of the gateway
GATE0, GATE1 = 1332, 1428
GPOST_X, GPOST_Y = 1437.0, float(BASE - 150)     # top of the right gate post
LAMP_X, PERCH_Y = 1480, 296
BUS_STOP_X = 1380


def paint_far(seed_sun=True):
    """Sky, a pale winter sun and the snowy town behind (painted once)."""
    img = Image.new("RGBA", (T.RW, T.RH), (206, 226, 242, 255))
    p = Pen(img)
    if seed_sun:
        p.ell((1250, 70, 1370, 190), (255, 240, 200), w=0)
    for x0, w, h, c in ((-40, 230, 230, (196, 206, 226)), (230, 180, 280, (186, 198, 222)),
                        (450, 250, 210, (200, 210, 230)), (760, 200, 300, (190, 201, 224)),
                        (1000, 260, 240, (198, 208, 228)), (1300, 340, 270, (188, 199, 223))):
        p.rect((x0, BASE - h, x0 + w, BASE + 40), c, r=6, w=0)
        p.rect((x0 - 6, BASE - h - 14, x0 + w + 6, BASE - h + 10), (246, 249, 253), r=10, w=0)
        for wy in range(BASE - h + 40, BASE - 20, 50):
            for wx in range(x0 + 24, x0 + w - 30, 46):
                p.rect((wx, wy, wx + 20, wy + 26), (236, 226, 190), r=3, w=0)
    return T.paint_background(img)


def paint_road():
    """The road just beyond the fence (buses, snowploughs) - the back plate."""
    img = Image.new("RGBA", (T.RW, T.RH), (0, 0, 0, 0))
    p = Pen(img)
    p.rect((-10, BASE - 44, 1610, BASE - 6), (176, 182, 198), r=0, w=0)
    p.rect((-10, BASE - 50, 1610, BASE - 42), (236, 240, 248), r=0, w=0)          # far kerb, snowy
    return img


HOME_DOOR_TALL = (232, 390, 328, BASE - 4)


def paint_home(ice=True, bus_stop=False, mat=True, tall_door=False):
    """The front plate: garden, path, house, door frame, lamp, fence, gate posts (+ bus stop sign)."""
    img = Image.new("RGBA", (T.RW, T.RH), (0, 0, 0, 0))
    p = Pen(img)
    p.rect((-10, BASE - 8, 1610, 910), (236, 242, 250), r=0, w=0)                  # snowy garden
    if ice:
        p.rect((ICE0, BASE - 8, ICE1, BASE + 36), (176, 214, 240), r=14, w=0)      # the icy path
        for x in range(ICE0 + 30, ICE1 - 60, 95):
            p.line([(x, BASE + 26), (x + 34, BASE - 2)], w=4, fill=(236, 248, 255))
            p.line([(x + 14, BASE + 26), (x + 30, BASE + 8)], w=3, fill=(236, 248, 255))
    # the house
    p.rect((-30, 300, 395, BASE - 4), (246, 226, 170), r=0, w=0)
    p.poly([(-60, 310), (183, 150), (425, 310)], (178, 84, 70), w=0)
    p.poly([(-60, 310), (183, 150), (425, 310), (405, 322), (183, 172), (-40, 322)], (248, 251, 255), w=0)
    p.rect((285, 170, 330, 260), (160, 80, 66), r=2, w=0)                         # chimney
    p.rect((279, 160, 336, 178), (248, 251, 255), r=6, w=0)
    p.rect((40, 400, 175, 520), (200, 230, 250), r=6, w=0)                        # window + curtains
    p.rect((34, 394, 181, 404), (150, 110, 80), r=2, w=0)
    p.rect((40, 404, 72, 520), (222, 96, 84), r=0, w=0)
    p.rect((143, 404, 175, 520), (222, 96, 84), r=0, w=0)
    p.rect((30, 520, 185, 532), (150, 110, 80), r=2, w=0)
    p.rect((28, 512, 187, 522), (248, 251, 255), r=5, w=0)
    p.rect((222, 380 if tall_door else 462, 338, BASE - 4), (110, 78, 58), r=4, w=0)   # door frame
    if mat:
        p.rect((MAT_X0, BASE - 10, MAT_X1, BASE + 4), (150, 110, 80), r=3, w=0)
    if bus_stop:                                                                   # just beyond the gate
        p.rect((BUS_STOP_X - 6, BASE - 270, BUS_STOP_X + 6, BASE - 30), (90, 96, 112), r=3, w=0)
        p.ell((BUS_STOP_X - 38, BASE - 330, BUS_STOP_X + 38, BASE - 254), (226, 60, 60), w=0)
        p.ell((BUS_STOP_X - 28, BASE - 320, BUS_STOP_X + 28, BASE - 264), (250, 250, 250), w=0)
        p.text((BUS_STOP_X, BASE - 292), "BUS", 22, (40, 44, 70), stroke=0)
        p.rect((BUS_STOP_X - 30, BASE - 238, BUS_STOP_X + 30, BASE - 196), (250, 248, 236), r=4, w=0)
        p.text((BUS_STOP_X, BASE - 217), "8:00", 20, (40, 44, 70), stroke=0)
    # Pidge's lamp, the picket fence and the gate posts
    p.rect((LAMP_X - 12, PERCH_Y + 30, LAMP_X + 12, BASE), (58, 62, 92), r=6, w=0)
    p.ell((LAMP_X - 28, PERCH_Y + 22, LAMP_X + 28, PERCH_Y + 64), (255, 226, 130), w=0)
    p.rect((LAMP_X - 42, PERCH_Y, LAMP_X + 42, PERCH_Y + 32), (48, 52, 80), r=8, w=0)
    for x in range(1235, 1600, 34):
        if 1306 <= x <= 1436:
            continue
        p.poly([(x, BASE), (x + 22, BASE), (x + 22, BASE - 120), (x + 11, BASE - 134), (x, BASE - 120)],
               (252, 252, 248), w=0)
    p.rect((1230, BASE - 96, 1318, BASE - 84), (252, 252, 248), r=2, w=0)
    p.rect((1442, BASE - 96, 1610, BASE - 84), (252, 252, 248), r=2, w=0)
    p.rect((1318, BASE - 150, 1332, BASE), (222, 222, 216), r=3, w=0)
    p.rect((1428, BASE - 150, 1442, BASE), (222, 222, 216), r=3, w=0)
    return img


class Door:
    """A door in a facade, seen from the front, that really opens and shuts.

    set(t, target, dur) schedules a swing (0 = shut, 1 = wide open). While someone stands IN the doorway
    (inside windows), the frame and the door are drawn in FRONT of them - so stepping into the house means
    disappearing behind the frame and having the door close in front of you, never vanishing in thin air."""

    def __init__(self, x0, y0, x1, y1, color=(52, 66, 110), frame=(110, 78, 58), wall=(246, 226, 170), label=None,
                 knob=(255, 200, 60), window=False):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.cx = (x0 + x1) / 2
        self.color, self.frame, self.wall, self.label, self.knob, self.window = color, frame, wall, label, knob, window
        self.events, self.inside = [], []
        self.sign = []                                         # (t, text) hanging sign in the door's window
        self.plate = None                                      # the static set it is part of (see draw_front)

    def set(self, t, target, dur=0.45):
        self.events.append((t, target, dur))

    def amount(self, t):
        a = 0.0
        for t0, target, dur in sorted(self.events):
            if t0 > t:
                break
            k = min(1.0, (t - t0) / max(0.01, dur))
            a = a + (target - a) * (k * k * (3 - 2 * k))
        return a

    def occupied(self, t):
        return any(t0 <= t < (t1 if t1 is not None else 1e9) for t0, t1 in self.inside)

    def _panel(self, p, t, k):
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        w = (x1 - x0) * (1 - 0.82 * k)                         # swinging open: the panel narrows to its hinge
        p.rect((x0, y0, x0 + w, y1), self.color, r=3, w=0)
        if k < 0.5:
            if self.window:
                p.rect((x0 + 14 * (1 - k), y0 + 14, x0 + w - 14 * (1 - k), y0 + 84), (196, 222, 240), r=4, w=0)
            if self.label:
                p.text((x0 + w * 0.5, y0 + 46), self.label, 34, (255, 214, 92), stroke=0)
            kx = x0 + w - 16 * (1 - k)
            p.ell((kx - 6, y0 + 116 - 6, kx + 6, y0 + 116 + 6), self.knob, w=0)
            txt = None
            for ts, tx in self.sign:
                if t >= ts:
                    txt = tx
            if txt:
                sx = x0 + w * 0.5
                p.rect((sx - 34, y0 + 92, sx + 34, y0 + 118), (250, 248, 236), r=3, w=0)
                p.text((sx, y0 + 105), txt, 13, (190, 40, 40), stroke=0)

    def draw_back(self, p, t):
        k = self.amount(t)
        p.rect((self.x0, self.y0, self.x1, self.y1), (44, 38, 54), r=2, w=0)    # the dark hallway
        if not self.occupied(t):
            self._panel(p, t, k)

    def draw_front(self, p, t):
        if not self.occupied(t):
            return
        k = self.amount(t)
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        if self.plate is not None:                     # whoever is in the doorway is INSIDE: everything of them
            from PIL import Image as _I                # outside the opening (a hat, a hand, a cake) is hidden
            bx0, by0, bx1, by1 = [int(v) for v in p.P(x0 - 170, y0 - 80, x1 + 170, BASE + 24)]
            ox0, oy0, ox1, oy1 = [int(v) for v in p.P(x0, y0, x1, y1 + 2)]
            patch = self.plate.crop((bx0, by0, bx1, by1))
            mask = _I.new("L", patch.size, 255)
            _I.Image.paste(mask, 0, (ox0 - bx0, oy0 - by0, ox1 - bx0, oy1 - by0))
            p.img.paste(patch, (bx0, by0), mask)
        else:
            p.rect((x0 - 40, y0 - 30, x0 - 10, y1), self.wall, r=0, w=0)
            p.rect((x1 + 10, y0 - 30, x1 + 40, y1), self.wall, r=0, w=0)
            p.rect((x0 - 10, y0 - 30, x1 + 10, y0), self.wall, r=0, w=0)
        p.rect((x0 - 10, y0 - 8, x0, y1), self.frame, r=2, w=0)
        p.rect((x1, y0 - 8, x1 + 10, y1), self.frame, r=2, w=0)
        p.rect((x0 - 10, y0 - 8, x1 + 10, y0), self.frame, r=2, w=0)
        self._panel(p, t, k)


def draw_door(p, open_):
    if open_:
        p.rect((232, 470, 328, BASE - 4), (52, 46, 62), r=2, w=0)
        p.rect((232, 470, 250, BASE - 4), (52, 66, 110), r=2, w=0)
    else:
        p.rect((232, 470, 328, BASE - 4), (52, 66, 110), r=3, w=0)
        p.ell((306, 586, 318, 598), (255, 200, 60), w=0)
        p.text((280, 515), "1", 34, (255, 214, 92), stroke=0)


def draw_smoke(p, t):
    for k in range(4):
        u = (t * 0.35 + k * 0.25) % 1.0
        r = 14 + 26 * u
        p.ell((305 - r + 30 * u, 150 - 120 * u - r, 305 + r + 30 * u, 150 - 120 * u + r), (235, 238, 244), w=0)


class Snowfall:
    """Screen-space snowflakes (drawn on the output frame). heavy=1 blizzard, 0 gentle; wind pushes sideways."""

    def __init__(self, n=140, seed=5):
        import random
        rnd = random.Random(seed)
        self.flakes = [(rnd.uniform(0, T.OUT_W), rnd.uniform(0, T.OUT_H), rnd.uniform(25, 60), rnd.uniform(1.5, 4.0),
                        rnd.uniform(0, 6.28)) for _ in range(n)]

    def draw(self, d, t, storm_until=0.0, drift=0.0):
        """Blizzard until storm_until (easing off over its last 2 s), then gentle snow. Positions are integrated
        over time, so flakes never jump when the weather changes. drift: extra sideways push (a gust)."""
        s = storm_until
        heavy = min(1.0, max(0.0, (s - t) / 2.0)) if s > 0 else 0.0
        if s <= 0:
            F = 0.0
        elif t <= s - 2:
            F = t
        elif t <= s:
            F = (s - 2) + (4 - (s - t) ** 2) / 4
        else:
            F = (s - 2) + 1.0
        n = int(len(self.flakes) * (0.6 + 0.4 * heavy))
        for x0, y0, sp, r, ph in self.flakes[:n]:
            y = (y0 + sp * t + 2.5 * sp * F) % (T.OUT_H + 20) - 10
            x = (x0 + 10 * math.sin(t * 0.8 + ph) - drift - 140 * F) % (T.OUT_W + 20) - 10
            rr = r * (1 + 0.5 * heavy)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255))


# ------------------------------------------------------------------ the HIGH STREET (a short walk from home)
HS = dict(news=(0, 360), cafe=(360, 720), grocer=(720, 1060), bakery=(1060, 1600), hatch=(120, 220),
          lamp=362, bin=690, stand=(760, 1010), bakery_door=(1350, 362, 1446, BASE - 4))


def paint_town_far():
    """Taller town buildings, a church spire, a pale winter sky."""
    img = Image.new("RGBA", (T.RW, T.RH), (210, 226, 240, 255))
    p = Pen(img)
    p.ell((180, 80, 290, 190), (255, 242, 206), w=0)
    p.poly([(1180, 120), (1205, 40), (1230, 120)], (176, 186, 210), w=0)                # church spire
    p.rect((1170, 120, 1240, 420), (176, 186, 210), r=2, w=0)
    for x0, w, h, c in ((-40, 260, 430, (186, 196, 220)), (200, 220, 360, (196, 204, 226)),
                        (400, 280, 470, (182, 192, 218)), (660, 240, 390, (194, 202, 226)),
                        (880, 260, 450, (186, 196, 222)), (1260, 360, 410, (192, 200, 224))):
        p.rect((x0, BASE - h, x0 + w, BASE), c, r=4, w=0)
        for wy in range(BASE - h + 34, BASE - 40, 46):
            for wx in range(x0 + 20, x0 + w - 26, 40):
                p.rect((wx, wy, wx + 18, wy + 24), (226, 222, 200), r=2, w=0)
    return T.paint_background(img)


def banana(p, x, y, fc=1, scale=1.0, tilt=0.0):
    """One banana: a slim tapered crescent with brown tips. (x, y) = the middle of its arc; tilt in degrees."""
    n, R = 12, 26 * scale
    cx, cy = x, y + R
    tr = math.radians(tilt)
    outer, inner = [], []
    for k in range(n + 1):
        a = math.radians(205 + 130 * k / n) + tr
        th = 9 * scale * math.sin(math.pi * k / n) + 1.2 * scale
        outer.append((cx + (R + th / 2) * math.cos(a) * fc, cy + (R + th / 2) * math.sin(a)))
        inner.append((cx + (R - th / 2) * math.cos(a) * fc, cy + (R - th / 2) * math.sin(a)))
    p.poly(outer + inner[::-1], (250, 214, 60), w=0)
    for e in (outer[0], outer[-1]):
        p.ell((e[0] - 2.5 * scale, e[1] - 2.5 * scale, e[0] + 2.5 * scale, e[1] + 2.5 * scale), (110, 84, 40), w=0)


def paint_high_street():
    """Front plate: pavement + road, and the shop fronts: newsagent, cafe, greengrocer, bakery."""
    img = Image.new("RGBA", (T.RW, T.RH), (0, 0, 0, 0))
    p = Pen(img)
    # shop fronts
    for (x0, x1), body, fascia, sign, signcol in (
            (HS["news"], (60, 118, 92), (36, 80, 60), "NEWS", (250, 236, 180)),
            (HS["cafe"], (240, 226, 196), (120, 70, 50), "CAFE", (250, 236, 200)),
            (HS["grocer"], (78, 118, 176), (44, 74, 120), "FRUIT & VEG", (250, 240, 200)),
            (HS["bakery"], (236, 172, 182), (126, 72, 58), "BAKERY", (255, 232, 196))):
        p.rect((x0, 190, x1, BASE - 8), body, r=0, w=0)
        p.rect((x0 + 14, 248, x1 - 14, 304), fascia, r=6, w=0)
        p.text(((x0 + x1) / 2, 276), sign, 38, signcol, stroke=0)
        p.rect((x0, 178, x1, 194), (236, 240, 248), r=4, w=0)                          # snow on the roofline
    # windows + doors
    p.rect((40, 380, 220, 606), (196, 222, 240), r=6, w=0)                              # newsagent window
    for k, c in enumerate(((220, 80, 80), (80, 150, 220), (240, 200, 70), (120, 190, 110))):
        p.rect((58 + 40 * k, 470, 88 + 40 * k, 560), c, r=2, w=0)                       # magazines
    p.rect((250, 430, 330, BASE - 8), (40, 62, 48), r=3, w=0)
    for k in range(8):                                                                  # cafe awning stripes
        p.poly([(380 + 42 * k, 312), (422 + 42 * k, 312), (422 + 42 * k, 356), (380 + 42 * k, 356)],
               (214, 48, 52) if k % 2 == 0 else (250, 246, 236), w=0)
    p.rect((390, 390, 690, 608), (196, 222, 240), r=6, w=0)                             # cafe window
    p.ell((506, 450, 574, 520), (250, 246, 236), w=0)                                   # a cup decal
    p.rect((560, 470, 584, 500), (250, 246, 236), r=8, w=0)
    p.rect((750, 312, 1030, 350), (90, 150, 90), r=6, w=0)                              # grocer's awning
    p.rect((760, 380, 1020, 560), (196, 222, 240), r=6, w=0)
    p.rect((1090, 380, 1320, 612), (204, 228, 244), r=6, w=0)                           # bakery window: cakes
    for k, (cx, h, col) in enumerate(((1140, 90, (250, 220, 230)), (1210, 120, (255, 236, 210)),
                                      (1280, 80, (236, 200, 160)))):
        p.rect((cx - 36, 600 - h, cx + 36, 600), col, r=10, w=0)
        p.ell((cx - 9, 600 - h - 16, cx + 9, 600 - h + 2), (214, 48, 52), w=0)
        p.rect((cx - 48, 600, cx + 48, 610), (250, 250, 250), r=3, w=0)
    bx0, by0, bx1, by1 = HS["bakery_door"]
    p.rect((bx0 - 10, by0 - 8, bx1 + 10, by1), (126, 72, 58), r=4, w=0)                # bakery door frame
    p.ell(((bx0 + bx1) / 2 - 12, by0 - 36, (bx0 + bx1) / 2 + 12, by0 - 12), (226, 186, 70), w=0)   # its bell
    # pavement, kerb, road
    p.rect((-10, BASE - 8, 1610, BASE + 34), (206, 208, 216), r=0, w=0)
    for x in range(0, 1600, 80):
        p.line([(x, BASE - 6), (x - 16, BASE + 32)], w=2, fill=(188, 190, 200))
    p.rect((-10, BASE + 34, 1610, BASE + 46), (150, 152, 162), r=0, w=0)
    p.rect((-10, BASE + 46, 1610, 910), (100, 104, 116), r=0, w=0)
    for x in range(20, 1600, 160):
        p.rect((x, 838, x + 80, 846), (236, 236, 236), r=2, w=0)
    # bus stop pole (in front of the bakery window)
    p.rect((1222, 372, 1232, BASE), (110, 116, 130), r=3, w=0)
    p.ell((1200, 330, 1254, 384), (214, 48, 52), w=0)
    p.ell((1208, 338, 1246, 376), (250, 250, 250), w=0)
    p.text((1227, 357), "BUS", 14, (40, 44, 70), stroke=0)
    # lamppost (in front of the cafe)
    lx = HS["lamp"]
    p.rect((lx - 9, 260, lx + 9, BASE), (52, 56, 70), r=4, w=0)
    p.rect((lx - 26, 236, lx + 26, 266), (52, 56, 70), r=6, w=0)
    p.ell((lx - 16, 260, lx + 16, 290), (255, 226, 130), w=0)
    # greengrocer's fruit stand (bananas!)
    s0, s1 = HS["stand"]
    p.rect((s0, BASE - 92, s1, BASE - 8), (150, 104, 62), r=4, w=0)
    p.rect((s0 + 10, BASE - 8, s0 + 22, BASE + 4), (110, 76, 46), r=2, w=0)
    p.rect((s1 - 22, BASE - 8, s1 - 10, BASE + 4), (110, 76, 46), r=2, w=0)
    for k, (x, kind) in enumerate(((s0 + 32, "apple"), (s0 + 94, "banana"), (s0 + 156, "orange"),
                                   (s0 + 218, "banana"))):
        p.rect((x - 29, BASE - 112, x + 29, BASE - 92), (126, 86, 50), r=3, w=0)       # a crate
        if kind == "banana":                                                            # curved yellow bunches
            for j, tl in enumerate((-18, 0, 18)):
                banana(p, x - 8 + 8 * j, BASE - 126, 1, 0.9, tl)
        else:
            col = (214, 48, 52) if kind == "apple" else (244, 150, 40)
            for j in range(3):
                for i in range(2):
                    cx = x - 18 + 15 * j + 7 * i
                    cy = BASE - 120 - 13 * i
                    p.ell((cx - 9, cy - 9, cx + 9, cy + 9), col, w=0)
    return img
