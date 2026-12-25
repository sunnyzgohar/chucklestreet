"""Chuckle Street - MR. BOWLY  S01E08  "Painting the Fence"
Christmas week. It snowed overnight (the frozen ladder from Hat Thief and the fishing rod are lumps under it), Pidge
and the chick are on the street lamp, a little Christmas tree twinkles in his window.
Goal (first 20 s): out comes Bowly with a tin of red paint, a brush and a WET PAINT sign under his arm - his white
picket fence is going to be RED for Christmas.
The lid won't come off: fingers; a coin (it pings off - Pidge catches it); a mighty pull - POP: the lid lands on the
street lamp and a splash of paint gives him a red nose (Pidge laughs - and drops the coin). The first picket is
perfect; he steps back to admire it... into the tin, and clomps about with it on his foot (red footprints in the
snow) until he kicks it off. WET PAINT. Pidge lands on a wet picket, hops along the white rail (red footprints) and
onto his tea cosy. Biscuit squeezes out under the fence, sniffs the tin, turns round - his tail goes in - and wags red
stripes all along the unpainted pickets (and between Bowly's legs) and away. Snow sticks to the wet paint: an
umbrella over it (a gust turns it inside out and takes it over the fence, and the sign too); the hairdryer on a long
cord (it dries the paint... and blasts a spray of red onto Pidge's chest: a Christmas-card robin) until the plug
pulls out. Then a speed-paint: every picket, both rails, the gate posts. Done. He steps round the tin (ha), leans on
the gate post (wet - but a red coat hides it), and puts his red hands to his cheeks.
Evening: fairy lights along the red fence (one of them is E7's fairy light). Lovely. Snow falls all night...
Topper: morning - the fence is WHITE again under the snow. Biscuit squeezes out and wags one red stripe onto it.
Attention to detail (owner's rule): the door really opens and shuts, every prop comes out of the house, nobody
teleports, and what is left somewhere stays there (the tin, the sign, the coin, the lid on the lamp, the footprints).
    python s01e08_painting_the_fence.py              full render -> out/s01e08/S01E08_Painting_the_Fence.mp4
    python s01e08_painting_the_fence.py --beats      beat sheet
    python s01e08_painting_the_fence.py --camera     framing check
    python s01e08_painting_the_fence.py --stills 9,42.5 [--sheet]
"""
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))

from PIL import Image, ImageDraw, ImageFont   # noqa: E402

import actions as A                            # noqa: E402
import comedy_sfx as C                         # noqa: E402
import rigs as R                               # noqa: E402
import sets as S                               # noqa: E402
import toon as T                               # noqa: E402
from director import STEP, Episode, ease       # noqa: E402

T.STYLE["mode"] = "flat"
OUT = ROOT / "out" / "s01e08"
NAME = "S01E08_Painting_the_Fence"

BASE = S.BASE
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")
LAMP_X, PERCH_Y = float(S.LAMP_X), float(S.PERCH_Y)
PICKETS = [float(x) for x in S.FENCE_PICKETS]             # left edges: 1235 1269 1303 | 1439 1473 1507 1541 1575
PW = 22.0
P_TOP, P_SH = float(BASE - 134), float(BASE - 120)        # a picket's point, its shoulders
RAIL_Y0, RAIL_Y1 = float(BASE - 96), float(BASE - 84)
POST_TOP = float(BASE - 150)
PAINT_DX = 120.0                                          # he stands this far left of what he paints (brush on it)
TIN_0 = 1060.0                                            # where he puts the paint down first
TIN_B = 1386.0                                            # ...where it lands after the kick (in the gateway)
FX = 1236.0                                               # Biscuit's way under the fence (E3), at the first picket
LADDER_DOWN = (1318.0, float(BASE - 6))                   # frozen to the path since Hat Thief - snowed over now
ROD_REST = 1140.0
CHICK_LAMP = (LAMP_X + 30.0, PERCH_Y)
SIGN_X = 1196.0                                           # the WET PAINT sign, planted in the snow
GATEPOST_L = 1325.0                                       # the middle of the left gate post
GATEPOST_R = 1435.0                                       # the middle of the right gate post (Pidge's grandstand)
RED, RED_WET, WHITE = (210, 38, 42), (236, 96, 92), (252, 252, 248)
SNOWY = (247, 249, 253)
NIGHT = (14, 18, 40)
BULBS = [(240, 60, 60), (70, 200, 90), (250, 210, 60), (80, 140, 250)]
LIGHTS = [(x, RAIL_Y0 - 2.0) for x in range(1236, 1318, 26)] + [(x, RAIL_Y0 - 2.0) for x in range(1448, 1606, 26)]


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ props for this episode
def _tin(p, x, y, fc, t, open_=False):
    """The paint tin ((x, y) = the middle of its bottom)."""
    p.rect((x - 19, y - 42, x + 19, y), (170, 174, 184), r=4, w=0)
    p.rect((x - 19, y - 32, x + 19, y - 14), RED, r=0, w=0)                  # the label
    p.ell((x - 19, y - 48, x + 19, y - 36), RED if open_ else (150, 154, 164), w=0)
    if open_:
        p.ell((x - 12, y - 46, x - 2, y - 41), RED_WET, w=0)                 # (wet shine)


def _tin_open(p, x, y, fc, t):
    _tin(p, x, y, fc, t, True)


def _tin_held(p, x, y, fc, t):
    """Held up in one hand (to read the lid)."""
    _tin(p, x, y + 44, fc, t)


def _tin_upside(p, x, y, fc, t):
    """Turned over (to read the bottom) - drawn upside down without a rotation (the rig may be mid-rotation)."""
    yb = y + 6
    p.rect((x - 19, yb, x + 19, yb + 42), (170, 174, 184), r=4, w=0)
    p.rect((x - 19, yb + 14, x + 19, yb + 32), RED, r=0, w=0)
    p.ell((x - 19, yb - 6, x + 19, yb + 6), (156, 160, 170), w=0)


def _tin_pour(p, x, y, fc, t):
    """Tipped right over, pouring (the last drops)."""
    p.rect((x - 4, y - 50, x + 38, y - 12), (170, 174, 184), r=4, w=0)
    p.rect((x + 10, y - 50, x + 28, y - 12), RED, r=0, w=0)


def _fairy(p, x, y, fc, t):
    """E7's Christmas fairy light (the tiny red one from his drawer)."""
    p.line([(x, y + 4), (x + 10 * fc, y + 14)], w=2, fill=(40, 130, 60))
    p.rect((x - 3, y - 2, x + 3, y + 5), (170, 172, 180), r=1, w=0)
    p.ell((x - 7, y - 17, x + 7, y - 1), (232, 56, 64), w=0)


def _fairy_dead(p, x, y, fc, t):
    """The dud fairy light (grey)."""
    p.rect((x - 3, y - 2, x + 3, y + 5), (170, 172, 180), r=1, w=0)
    p.ell((x - 7, y - 17, x + 7, y - 1), (120, 120, 128), w=0)


def _block(p, x, y, fc, t):
    """The paint, frozen solid in the night: a red cylinder, the tin's shape ((x, y) = its bottom)."""
    p.rect((x - 17, y - 40, x + 17, y), (196, 34, 40), r=4, w=0)
    p.ell((x - 17, y - 46, x + 17, y - 34), (236, 214, 220), w=0)                      # (frost on top)
    p.rect((x - 11, y - 34, x - 6, y - 6), (236, 120, 126), r=2, w=0)                   # (an icy shine)


def _lead(p, x, y, fc, t):
    """A coiled extension lead."""
    pts = [(x + 20 * math.cos(a / 9 * 2 * math.pi), y + 22 + 16 * math.sin(a / 9 * 2 * math.pi)) for a in range(10)]
    p.line(pts, w=4, fill=(40, 40, 46))
    p.rect((x - 8, y + 30, x + 8, y + 44), (236, 236, 240), r=3, w=0)


def _kit(p, x, y, fc, t):
    """Carried by its handle: the tin of red paint, the brush sticking out of the handle."""
    _tin(p, x, y + 56, fc, t)
    p.line([(x - 18, y + 14), (x, y - 2), (x + 18, y + 14)], w=3, fill=(90, 92, 100))   # the handle
    p.line([(x + 8, y + 16), (x + 18, y - 26)], w=6, fill=(150, 110, 70))              # the brush


def _brush(p, x, y, fc, t, wet=True):
    """A paint brush, bristles out in front."""
    p.line([(x - 10 * fc, y + 4), (x + 18 * fc, y - 2)], w=6, fill=(150, 110, 70))
    a, b = sorted((x + 18 * fc, x + 32 * fc))
    p.rect((a, y - 9, b, y + 5), (180, 180, 190), r=2, w=0)                              # the ferrule
    a, b = sorted((x + 30 * fc, x + 46 * fc))
    p.rect((a, y - 10, b, y + 6), RED if wet else (226, 196, 140), r=3, w=0)              # the bristles


def _brush_dry(p, x, y, fc, t):
    _brush(p, x, y, fc, t, wet=False)


def _coin(p, x, y, fc, t):
    p.ell((x - 7, y - 7, x + 7, y + 7), (232, 186, 60), w=0)
    p.ell((x - 4, y - 4, x + 4, y + 4), (250, 220, 120), w=0)


def _lid(p, x, y, fc, t):
    p.ell((x - 19, y - 6, x + 19, y + 6), (150, 154, 164), w=0)
    p.ell((x - 13, y - 3, x + 13, y + 4), RED, w=0)


def _sign(p, x, y, fc, t):
    """WET PAINT, on a stick ((x, y) = where it's held / planted)."""
    p.line([(x, y + 40), (x, y - 48)], w=5, fill=(150, 110, 70))
    p.rect((x - 42, y - 98, x + 42, y - 44), (252, 250, 240), r=4, w=0)
    p.rect((x - 42, y - 98, x + 42, y - 92), RED, r=2, w=0)
    p.text((x, y - 79), "WET", 19, RED, stroke=0)
    p.text((x, y - 58), "PAINT", 19, RED, stroke=0)


def _sign_blank(p, x, y, fc, t):
    """The sign in the air, spinning (no lettering: text can't turn with it)."""
    p.line([(x, y + 40), (x, y - 48)], w=5, fill=(150, 110, 70))
    p.rect((x - 42, y - 98, x + 42, y - 44), (252, 250, 240), r=4, w=0)
    p.rect((x - 42, y - 98, x + 42, y - 92), RED, r=2, w=0)


def _sign_tuck(p, x, y, fc, t):
    """The sign, flat under his arm."""
    p.rect((x - 34, y - 12, x + 34, y + 12), (252, 250, 240), r=3, w=0)
    p.text((x, y), "WET PAINT", 11, RED, stroke=0)


def _lights(p, x, y, fc, t):
    """A coil of Christmas fairy lights."""
    pts = [(x + 26 * math.cos(a / 10 * 2 * math.pi), y + 22 + 18 * math.sin(a / 10 * 2 * math.pi)) for a in range(11)]
    p.line(pts, w=3, fill=(40, 90, 50))
    for k, (bx, by) in enumerate(pts[:10]):
        p.ell((bx - 4, by - 5, bx + 4, by + 5), BULBS[k % 4], w=0)


def _mug(p, x, y, fc, t):
    R.PROPS["mug"](p, x, y, fc, t)


for _name, _fn in (("tin", _tin), ("tin_open", _tin_open), ("kit", _kit), ("brush", _brush),
                   ("brush_dry", _brush_dry), ("coin", _coin), ("lid", _lid), ("sign", _sign),
                   ("sign_tuck", _sign_tuck), ("lights", _lights), ("tin_held", _tin_held),
                   ("tin_upside", _tin_upside), ("tin_pour", _tin_pour), ("fairy", _fairy), ("lead", _lead),
                   ("fairy_dead", _fairy_dead), ("block", _block), ("sign_blank", _sign_blank)):
    R.PROPS[_name] = _fn


def draw_chick(p, x, y, t, laugh=False):
    """Pidge's chick (hatched in Hat Thief), still wearing half of its eggshell like a little bowler."""
    bob = -7 * abs(math.sin(t * 14)) if laugh else -2 * abs(math.sin(t * 3))
    by = y - 14 + bob
    for dx in (-5, 5):
        p.line([(x + dx, y - 3), (x + dx, y)], w=3, fill=(240, 140, 50))
    p.ell((x - 14, by - 14, x + 14, by + 14), (255, 222, 90), w=0)
    if laugh:
        for dx in (-6, 5):
            p.line([(x + dx - 3, by - 2), (x + dx, by - 5), (x + dx + 3, by - 2)], w=2, fill=(20, 20, 26))
        p.poly([(x - 4, by + 2), (x + 6, by + 2), (x + 1, by + 10)], (200, 80, 60), w=0)
    else:
        p.ell((x - 8, by - 6, x - 3, by - 1), (20, 20, 26), w=0)
        p.ell((x + 3, by - 6, x + 8, by - 1), (20, 20, 26), w=0)
        p.poly([(x - 3, by + 2), (x + 4, by + 2), (x, by + 7)], (240, 140, 50), w=0)
    sy_ = by - 11
    p.chord((x - 16, sy_ - 14, x + 16, sy_ + 14), 180, 360, (250, 250, 244), w=2)
    p.line([(x - 16, sy_), (x - 10, sy_ - 5), (x - 4, sy_), (x + 2, sy_ - 5), (x + 8, sy_), (x + 16, sy_ - 4)], w=2,
           fill=(200, 200, 196))


# ------------------------------------------------------------------ cast
ep = Episode("PAINTING THE FENCE")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=HOME_DOOR.cx, y=float(BASE), visible=0, hat="cosy",
                 facing=1)
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=LAMP_X, y=PERCH_Y, facing=-1, visible=1)
biscuit = ep.actor("biscuit", R.draw_biscuit, R.BISCUIT_DEFAULT, x=FX + 46.0, y=float(BASE), visible=0,
                   length=240.0, facing=-1)

silences, waltzes, galops = [], [], []
beats = {}
marks = dict(sprays=[], flyers=[], coats=[], stripes=[], prints=[], speck=None, tin=[], tin_foot=None, sign=[],
             lid_lamp=None, coin_ground=None, nose=None, cheeks=None, cosy_prints=None, clean=None, cords=[],
             brush_ground=None, swirl=None, ring=None, drips=[], drip_dot=None, smear=None, lights_dud=None,
             frozen=None, tin_feet=[], joint=None, block_x=None, mug_step=None, mug_end=None, post_paint=None,
             tangle=None,
             lights_hang=None, lights_on=None, dark=[(0.0, 0.0, 0.0)], snow=[(0.0, 0.3, 0.0)], gusts=[], card=[],
             chick=[(0.0, "lamp")], chick_laugh=[], cover=None, umbrella=None, inserts=[])


def spray(t, dur, x, y, vx, vy, n=14, size=9, seed=1, grav=900.0, col=SNOWY):
    marks["sprays"].append((t, dur, x, y, vx, vy, n, size, seed, grav, col))


def fly(t0, dur, p0, p1, prop, h=-120.0, spin=0.0):
    """Something thrown / falling / flying off: drawn in FRONT of the characters while it's in the air."""
    marks["flyers"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, spin, prop))
    return t0 + dur


def ramp_at(lst, t):
    """A level that eases between (time, level, ramp seconds) keys (darkness, snowfall)."""
    lvl = 0.0
    for tt, level, ramp in sorted(lst):
        if t < tt:
            break
        k = 1.0 if ramp <= 0 else smooth01((t - tt) / ramp)
        lvl = lvl + (level - lvl) * k
    return lvl


def state_at(lst, t, default=None):
    v = default
    for tt, *rest in lst:
        if t >= tt:
            v = rest[0] if len(rest) == 1 else rest
    return v


def chick_laughs(t, dur=1.6):
    marks["chick_laugh"].append((t, t + dur))


# ------------------------------------------------------------------ camera
def follow(t, cut=False, ease_s=0.7, zoom=1.3, cy=450.0, dx=60.0):
    ep.shot(t, "follow", cut=cut, ease=ease_s, actor=bowly, zoom=zoom, cy=cy, dx=dx)


def wide(t, cut=True, cx=800.0, cy=450.0, zoom=1.0, ease_s=0.7):
    ep.shot(t, "hold", cut=cut, ease=ease_s, cx=cx, cy=cy, zoom=zoom)


def react(t, who, dur, zoom=1.9, dy=-70.0, back=None):
    ep.shot(t, "on", cut=True, actor=who, dy=dy, zoom=zoom)
    (back or (lambda tt: follow(tt, cut=True)))(t + dur)


def fence_shot(tt, cut=True):
    """The fence and the gate, the street lamp (Pidge) over it."""
    wide(tt, cut=cut, cx=1300.0, cy=470.0, zoom=1.3)


def garden_wide(tt, cut=True):
    wide(tt, cut=cut, cx=800.0, cy=450.0, zoom=1.0)


def pidge_laughs(t, dur=1.8, back=None):
    react(t, pidge, dur, zoom=1.7, dy=-40.0, back=back)
    later(pidge, t)
    A.pidge_laugh(ep, pidge, dur)
    chick_laughs(t, dur)


# ------------------------------------------------------------------ movement helpers
def hold_walk(a, x, speed=110.0, arms=None, rate=12.0):
    a.walk(x, speed=speed, arms=arms or "swing", rate=rate)
    if arms:
        a.set(arms=arms)
    return a


def backpedal(a, to_x, speed=100.0, rate=12.0, **extra):
    x0 = a.st["x"]
    dur = max(0.3, abs(to_x - x0) / speed)
    k = 0
    while k * STEP * 12 / rate < dur:
        a.steps.append(a.t + k * STEP * 12 / rate)
        k += 1
    a.pose(dur, "linear", x=to_x, legs="walk", phase=a.st["phase"] - rate * dur, **extra)
    return a.set(legs="stand", phase=0.0)


def hop(b, dx, dur=0.3, h=-24.0, dy=0.0):
    """Pidge on foot: one little hop."""
    s = b.st
    b.set(facing=1 if dx >= 0 else -1)
    return b.arc(dur, s["x"] + dx, s["y"] + dy, h)


def trot(b, to_x, speed=170.0):
    """Biscuit's own trot (walk() would give him legs/arms fields he doesn't have)."""
    x0 = b.st["x"]
    dur = max(0.2, abs(to_x - x0) / speed)
    b.set(facing=1 if to_x > x0 else -1)
    return b.pose(dur, "linear", x=to_x, run=b.st["run"] + dur * 15)


def bowly_point(s, dx, dy, oy=0.0):
    """Where a point on Bowly (local: facing right, feet at 0,0) is in the scene (as rigs.draw_bowly draws him)."""
    x, y, fc = s["x"], s["y"], (1 if s["facing"] >= 0 else -1)
    sx, sy, legs, lift = s["sx"], s["sy"], s["legs"], s["lift"]
    low = s["sink"] + {"splits": 55 * s["splay"], "sit": 52.0, "kneel": 28.0}.get(legs, 0.0)
    bob = -abs(math.sin(s["phase"])) * 7 if legs == "walk" else 0.0

    def Q(a, b):
        return x + a * sx * fc, y + (b - lift + (bob + low) * (b <= -45)) * sy
    px, py = Q(dx, dy)
    py += oy
    rots = []
    if abs(s.get("lean", 0.0)) >= 0.5:
        rots.append((x, y, s["lean"] * fc))
    if abs(s["rot"]) >= 0.01:
        rots.append((x, y - 150 * sy - lift, s["rot"]))
    if abs(s.get("bend", 0.0)) >= 0.5:
        hx, hy = Q(0, -60)
        rots.append((hx, hy, s["bend"] * fc))
    ang = 0.0
    for qx, qy, deg in reversed(rots):
        a = math.radians(deg)
        ddx, ddy = px - qx, py - qy
        px, py = qx + ddx * math.cos(a) - ddy * math.sin(a), qy + ddx * math.sin(a) + ddy * math.cos(a)
        ang += deg
    return px, py, ang


def head(s):
    r = 62 * (abs(s["sx"]) + s["sy"]) / 2
    x, y, _ = bowly_point(s, 0, -262)
    return x, y, r


def hand(s, t=0.0, side=1):
    fc = 1 if s["facing"] >= 0 else -1
    sw = 13 * math.sin(s["phase"]) if s["legs"] == "walk" else 0
    hx, hy = R._bowly_arm(s["arms"], side, fc, sw, t, s["arm_phase"])
    x, y, _ = bowly_point(s, hx, hy)
    return x, y


def dip(a):
    """Down to the tin in front of him: the brush in, wiped on the rim."""
    a.pose(0.3, "out", arms="pick", bend=42.0, sy=0.97)
    ep.cue(a.t, C.boop(300, 180, 0.12), 0.25)
    a.wait(0.15)
    return a.pose(0.25, "back", bend=0.0, sy=1.0, arms="hold")


def paint(a, key, dur=2.2, strokes=3, to_x=None):
    """Brush strokes: whatever `key` is goes red (pickets and posts from the top down, rails left to right).
    to_x: walk along while painting (a rail)."""
    t0 = a.t
    marks["coats"].append((t0, t0 + dur, key))
    step = dur / strokes
    x0 = a.st["x"]
    for k in range(strokes):
        ep.cue(a.t, C.scrape(0.22), 0.32)
        extra = {} if to_x is None else dict(x=x0 + (to_x - x0) * (k + 1) / strokes)
        a.pose(step * 0.5, "inout", arms="hold").pose(step * 0.5, "inout", arms="sweep", **extra)
    return a.pose(0.12, arms="hold")


def picket_mid(i):
    return PICKETS[i] + PW / 2


# ================================================================== ACT 0 - the paint
INTRO, TITLE_END = 3.4, 6.6
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
garden_wide(0.0)
OPEN = 7.0
beats["Christmas week: the red paint"] = OPEN
A.come_out(ep, bowly, HOME_DOOR, t=OPEN, prop="kit", arms="hold", tuck="sign_tuck")
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.3)
follow(bowly.t, cut=False, zoom=1.15, ease_s=1.2)
for k in range(4):                                                  # (a little tune, down the path)
    ep.cue(bowly.t + 0.6 * k, C.xylo(C.hz(["E5", "G5", "A5", "G5"][k]), 0.25), 0.25)
hold_walk(bowly, TIN_0 - 100.0, speed=140, arms="hold")
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # (the paint, down in the snow)
marks["tin"].append((bowly.t, (TIN_0, "shut")))
ep.cue(bowly.t, "drop-item.wav", 0.35)
bowly.set(prop="brush_dry").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")   # (and the brush out of its handle)
fence_shot(bowly.t, cut=False)
GOAL = beats["the white fence: it's going to be RED"] = bowly.t
bowly.face(**F(A.CONTENT, lx=8, ly=-2)).wait(0.7)                   # (the fence: white. Plain.)
bowly.pose(0.3, arms="reach").face(**F(A.SMUG, lx=8)).wait(0.9)     # (brush up: an artist, sizing up his canvas)
ep.cue(bowly.t - 0.5, "bell-ding.wav", 0.35)

# ================================================================== ACT 1 - the lid
LID = beats["the lid won't come off"] = bowly.t + 0.1
bowly.pose(0.25, arms="hold")
A.pick_up(ep, bowly, 0.4)                                           # (the brush, down in the snow by the tin...)
bowly.set(prop="")
marks["brush_ground"] = [bowly.t, None]
ep.cue(bowly.t, "tick-soft.wav", 0.3)
marks["tin"].append((bowly.t + 0.2, None))                          # (...and the tin, up)
bowly.wait(0.2).set(prop="tin_held").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
bowly.face(**F(A.CONTENT, lx=8, ly=8)).wait(0.3)
READ1 = beats["...OPEN OTHER END"] = bowly.t
marks["inserts"].append((READ1, READ1 + 2.0, "lid"))                # the lid says: OPEN OTHER END
ep.cue(READ1 + 0.1, "bell-ding.wav", 0.3)
silences.append((READ1, READ1 + 5.6))
bowly.wait(2.0)
bowly.set(prop="tin_upside").pose(0.25, arms="reach")               # (so he turns it over...)
ep.cue(bowly.t, "whoosh-short.wav", 0.3)
READ2 = bowly.t + 0.2
marks["inserts"].append((READ2, READ2 + 2.0, "bottom"))             # ...and the bottom says: OPEN OTHER END
bowly.wait(2.2)
bowly.set(prop="tin_held").face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.9)   # (to us.)
ep.cue(bowly.t - 0.6, C.sad_trombone(), 0.25)
A.pick_up(ep, bowly, 0.4)                                           # (down it goes. Fingers under the lid...)
bowly.set(prop="")
marks["tin"].append((bowly.t, (TIN_0, "shut")))
for k in range(2):                                                  # pull... PULL. (Nothing.)
    ep.cue(bowly.t, C.creak(0.45), 0.35)
    bowly.face(**F(A.DETERMINED, eye=1.3, smile=-0.5)).pose(0.35, "inout", bend=30.0, sy=0.95)
    bowly.pose(0.3, "inout", bend=48.0, sy=0.97)
A.straighten(ep, bowly)
bowly.face(**F(A.ANNOYED)).wait(0.4)
A.from_pocket(ep, bowly, "coin", arms="reach")                      # (a coin, from his pocket: a lever)
COIN0 = beats["...a coin"] = bowly.t
A.pick_up(ep, bowly, 0.35)
ep.cue(bowly.t, C.creak(0.3), 0.3)
bowly.wait(0.3)
PING = bowly.t
ep.cue(PING, C.boop(1400, 2200, 0.08), 0.45)                        # PING - the coin flies off...
bowly.set(prop="")
BEAK = (LAMP_X - 30.0, PERCH_Y - 58.0)
fly(PING, 0.9, (TIN_0 + 4.0, BASE - 50.0), BEAK, "coin", h=-180, spin=900)
later(pidge, PING + 0.75).pose(0.12, "out", peck=0.5).set(carry="coin").pose(0.15, "in", peck=0.0)   # ...Pidge's
ep.cue(PING + 0.9, "tick-soft.wav", 0.4)                                                            # (caught)
A.straighten(ep, bowly)
bowly.face(**F(A.ALARM, lx=8, ly=-12)).wait(0.6)
react(PING + 1.1, pidge, 1.3, zoom=1.8, dy=-40.0, back=fence_shot)
A.deadpan(ep, bowly, 0.7)
PULL = beats["...a mighty pull: POP"] = bowly.t
A.pick_up(ep, bowly, 0.4)
for k in range(3):                                                  # (both hands, feet planted: HEAVE)
    ep.cue(bowly.t, C.creak(0.4), 0.35 + 0.08 * k)
    bowly.face(**F(A.DETERMINED, eye=1.4, smile=-0.6)).pose(0.3, "inout", bend=26.0, sy=0.94, lean=-4.0)
    bowly.pose(0.25, "inout", bend=46.0, sy=0.98, lean=0.0)
POPT = bowly.t + 0.05
ep.cue(POPT, "pop-2.wav", 0.8)
ep.cue(POPT + 0.05, C.slide_whistle(600, 1700, 0.6, vibrato=False), 0.35)
marks["tin"].append((POPT, (TIN_0, "open")))
bowly.pose(0.14, "out", bend=-12.0, lift=12.0, arms="up").pose(0.22, "in", bend=0.0, lift=0.0)   # (he flies back)
fly(POPT, 1.1, (TIN_0, BASE - 48.0), (LAMP_X - 26.0, PERCH_Y - 4.0), "lid", h=-260, spin=1080)   # the lid: UP...
marks["lid_lamp"] = POPT + 1.1                                                                      # ...CLANG, onto
ep.cue(POPT + 1.1, C.clank(), 0.55)                                                                 # the lamp
spray(POPT, 0.7, TIN_0, BASE - 50.0, (-70, 70), (-560, -320), n=12, size=6, seed=7, col=RED)
NOSE = marks["nose"] = POPT + 0.5                                   # ...and down comes the paint: SPLAT, his nose
ep.cue(NOSE, C.boop(500, 260, 0.12), 0.45)
bowly.face(**F(A.ALARM, eye=1.2)).wait(0.9)
react(POPT + 0.7, bowly, 2.6, zoom=2.0, dy=-170.0, back=fence_shot)
bowly.face(**F(A.CONTENT, eye=1.15, lx=4, ly=8)).wait(0.8)         # (cross-eyed: down at his nose. It's RED.)
bowly.face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(0.9)         # (to us.)
LAUGH1 = bowly.t - 0.2
pidge_laughs(LAUGH1, 1.8, back=fence_shot)                          # ...Pidge laughs - and the coin drops out
s_ = pidge.state_at(LAUGH1)
later(pidge, LAUGH1).set(carry="")
fly(LAUGH1 + 0.05, 0.7, BEAK, (LAMP_X - 40.0, BASE - 4.0), "coin", h=-30, spin=540)
marks["coin_ground"] = LAUGH1 + 0.75
ep.cue(LAUGH1 + 0.75, "tick-soft.wav", 0.3)

# ================================================================== ACT 2 - the first picket (and the tin)
P0 = beats["the first picket"] = later(bowly, pidge.t - 0.8).t
A.pick_up(ep, bowly, 0.35)                                          # (the brush, up out of the snow...)
marks["brush_ground"][1] = bowly.t
bowly.set(prop="brush_dry").wait(0.15)
ep.cue(bowly.t, C.boop(300, 180, 0.12), 0.3)                        # (...and IN)
bowly.set(prop="brush")
STIR = beats["...a stir (a whirlpool)"] = bowly.t
marks["swirl"] = (STIR, STIR + 3.4)
for k in range(7):                                                  # stir... stir... faster... FASTER
    d_ = max(0.14, 0.4 - 0.05 * k)
    ep.cue(bowly.t, C.boop(260 + 30 * k, 200 + 30 * k, 0.08), 0.2)
    bowly.pose(d_ / 2, "inout", x=bowly.st["x"] + 4.0, sx=0.97).pose(d_ / 2, "inout", x=bowly.st["x"] - 4.0, sx=1.0)
ep.cue(bowly.t, C.slide_whistle(500, 1400, 0.6), 0.3)
react(bowly.t - 0.3, bowly, 1.6, zoom=1.8, dy=-90.0, back=fence_shot)
bowly.set(spiral=1).face(**F(A.CONTENT)).wait(1.1)                 # (...round and round. Hypnotised.)
marks["ring"] = bowly.t - 0.6                                       # (it slops over: a red ring in the snow)
bowly.set(spiral=0)
for k in range(2):                                                  # (a shake of the head: brrr)
    bowly.pose(0.07, sx=0.94).pose(0.07, sx=1.0)
bowly.pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
hold_walk(bowly, picket_mid(0) - PAINT_DX, speed=90, arms="hold")
bowly.set(facing=1, arms="hold").face(**F(A.DETERMINED, ly=4))
paint(bowly, ("p", 0), dur=3.0, strokes=4)
bowly.face(**F(A.BLISS, smile=0.9)).wait(0.6)                       # (perfect.)
ep.cue(bowly.t - 0.3, C.xylo_run(["C6", "E6"], step=0.08), 0.3)
DRIP = beats["...a drip (kicked under the snow)"] = bowly.t
marks["drips"].append((DRIP, 1.6, 0))                               # (a drip runs down it...)
bowly.face(**F(A.CONTENT, lx=8, ly=-2)).wait(0.5).face(**F(A.CONTENT, lx=8, ly=8)).wait(1.1)   # (...eyes follow it)
ep.cue(DRIP + 1.6, C.boop(700, 300, 0.08), 0.35)                    # (plip. Into the snow.)
marks["drip_dot"] = [DRIP + 1.6, None]
bowly.face(**F(A.ALARM, lx=8, ly=8)).wait(0.3)
bowly.pose(0.25, legs="kick", kick=0.9).pose(0.15, kick=-0.2)       # (a kick of snow over it...)
ep.cue(bowly.t - 0.2, C.crunch(2), 0.35)
spray(bowly.t - 0.25, 0.6, picket_mid(0) - 30.0, BASE - 6.0, (40, 200), (-260, -80), n=10, size=8, seed=15)
marks["drip_dot"][1] = bowly.t + 0.2
bowly.pose(0.2, legs="stand", kick=0.0)
for k in range(3):                                                  # (...and a whistle. Nothing to see here.)
    ep.cue(bowly.t + 0.25 * k, C.xylo(C.hz(["G6", "E6", "C6"][k]), 0.2), 0.25)
bowly.face(**F(A.SMUG, lx=-8, ly=-6)).wait(0.9)
bowly.pose(0.3, arms="reach").face(**F(A.SMUG, lx=8))               # (an artist's thumb, at arm's length...)
backpedal(bowly, TIN_0 + 16.0, speed=60)                            # back... back... admiring...
CLONK = beats["...into the tin"] = bowly.t
ep.cue(CLONK, C.clank(), 0.6)
ep.cue(CLONK + 0.1, C.boop(240, 150, 0.16), 0.45)
marks["tin"].append((CLONK, None))
marks["tin_feet"].append([CLONK, None, -14.0])                      # (the back foot)
bowly.pose(0.12, "in", sy=0.94).pose(0.2, "back", sy=1.0).face(**F(A.ALARM, eye=1.3, ly=10)).wait(0.7)
react(CLONK + 0.3, bowly, 1.2, zoom=1.6, dy=-110.0, back=fence_shot)
CLOMP = beats["...clomp, clomp (red footprints)"] = bowly.t
for k in range(4):                                                  # clomp... clomp... (red prints in the snow)
    x_ = bowly.st["x"] + 26.0
    ep.cue(bowly.t + 0.18, C.clank(), 0.25)
    bowly.face(**F(A.ANNOYED, ly=8)).pose(0.2, "out", lift=12.0, x=x_ - 13.0, legs="walk",
                                           phase=bowly.st["phase"] + 2.5)
    bowly.pose(0.2, "in", lift=0.0, x=x_).set(legs="stand", phase=0.0)
    marks["prints"].append((bowly.t, x_ - 14.0, float(BASE + 6), "boot"))
for k in range(3):                                                  # (shake it, shake it - hopping on one foot)
    ep.cue(bowly.t, C.shaker(1), 0.3)
    bowly.pose(0.14, "out", lift=14.0, lean=-7.0).pose(0.14, "in", lift=0.0, lean=7.0)
bowly.pose(0.1, lean=0.0)
KICK = beats["...kicked off"] = bowly.t
marks["tin_feet"][-1][1] = KICK
s_ = bowly.state_at(KICK)
fx_, fy_, _ = bowly_point(s_, -14, -14)
fly(KICK, 0.95, (fx_, fy_ + 14.0), (TIN_B, float(BASE)), "tin_open", h=-170, spin=360)
ep.cue(KICK, "whoosh-short.wav", 0.4)
marks["tin"].append((KICK + 0.95, (TIN_B, "open")))
ep.cue(KICK + 0.95, C.clank(), 0.5)
spray(KICK + 0.95, 0.5, TIN_B, BASE - 46.0, (-60, 60), (-200, -80), n=6, size=5, seed=9, col=RED)
bowly.face(**F(A.ALARM, eye=1.2, lx=8)).wait(1.0)                   # (...it lands. Upright. Still half full.)
bowly.face(**F(A.SMUG, lx=8)).wait(0.5)

# ---- WET PAINT
SIGN = beats["WET PAINT"] = bowly.t
hold_walk(bowly, SIGN_X - 96.0, speed=110, arms="hold")
bowly.set(facing=1)
s_ = bowly.state_at(bowly.t)
tx_, ty_, _ = bowly_point(s_, 26, -132)
bowly.set(tuck="").pose(0.3, "out", bend=26.0, arms="pick")
fly(bowly.t - 0.3, 0.3, (tx_, ty_), (SIGN_X, float(BASE - 30)), "sign", h=-20)
marks["sign"].append((bowly.t, (SIGN_X, float(BASE - 30), "back")))   # (...back to front: a blank board)
ep.cue(bowly.t, "impact-wood-light.wav", 0.4)
bowly.pose(0.3, "back", bend=0.0, arms="hold")
A.smug_to_camera(ep, bowly, 0.6)
bowly.face(**F(A.CONTENT, lx=8, ly=6)).pose(0.4, rot=10.0).wait(0.5)    # (a look at it... blank. Hm.)
bowly.pose(0.3, rot=0.0).pose(0.3, "out", bend=26.0, arms="pick")
FLIPS = bowly.t
ep.cue(FLIPS, "whoosh-short.wav", 0.3)
marks["sign"].append((FLIPS, (SIGN_X, float(BASE - 30), 0.0)))      # (...turned round: WET PAINT)
bowly.pose(0.3, "back", bend=0.0, arms="hold")
A.smug_to_camera(ep, bowly, 0.6)

# ---- pickets two and three
P12 = beats["two more"] = bowly.t
hold_walk(bowly, TIN_B - 100.0, speed=120, arms="hold")             # (to the tin, in the gateway)
bowly.set(facing=1)
dip(bowly)
for i in (1, 2):
    hold_walk(bowly, picket_mid(i) - PAINT_DX, speed=120, arms="hold")
    bowly.set(facing=1, arms="hold")
    paint(bowly, ("p", i), dur=2.1, strokes=3)
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.5)

# ================================================================== ACT 3 - Pidge's footprints
PID = beats["Pidge on the wet paint"] = bowly.t
later(pidge, PID)
A.pidge_fly(ep, pidge, picket_mid(1), P_TOP, 1.1, -70)              # down onto a wet picket (its point)
pidge.set(facing=1)
ep.cue(pidge.t, C.boop(700, 500, 0.08), 0.3)
pidge.wait(0.3)
hop(pidge, 34.0)                                                    # (to the next one: also wet)
pidge.wait(0.2)
pidge.set(facing=-1).arc(0.35, 1300.0, RAIL_Y0, -30)                # ...and down onto the WHITE rail
marks["prints"].append((pidge.t, 1300.0, RAIL_Y0, "bird"))
ep.cue(pidge.t, "tap.wav", 0.3)
for k in range(3):                                                  # (hop, hop, hop: red footprints)
    hop(pidge, -20.0)
    marks["prints"].append((pidge.t, pidge.st["x"], RAIL_Y0, "bird"))
    ep.cue(pidge.t, "tap.wav", 0.25)
chick_laughs(PID + 1.5, 2.0)
SEEP = pidge.t
later(bowly, SEEP - 1.0).face(**F(A.ALARM, lx=8, ly=6)).wait(0.6)
react(SEEP - 0.6, bowly, 1.1, zoom=1.8, dy=-150.0, back=fence_shot)
SHOO = beats["...shoo! (onto his tea cosy)"] = bowly.t
for k in range(2):                                                  # (shoo! with the brush)
    ep.cue(bowly.t, "whoosh-short.wav", 0.3)
    bowly.face(**F(A.ANNOYED, lx=6)).pose(0.15, arms="shake").pose(0.15, arms="hold")
later(pidge, SHOO + 0.4)
s_ = bowly.state_at(SHOO + 1.2)
hx_, hy_, hr_ = head(s_)
A.pidge_fly(ep, pidge, hx_ + 4.0, hy_ - hr_ - 38.0, 0.75, -60)       # ...up - and onto his head
pidge.set(facing=-1)
marks["cosy_prints"] = pidge.t
ep.cue(pidge.t, "tap.wav", 0.35)
later(bowly, pidge.t).face(**F(A.DEADPAN, ly=-14, lid_l=0.4, lid_r=0.4)).wait(1.2)   # (eyes up. Really.)
A.pidge_coo(ep, pidge, 0.9)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.1, -90)                   # ...and home to the lamp
pidge.set(facing=-1)
later(bowly, pidge.t - 0.6).face(**F(A.DEADPAN, lx=-6, lid_l=0.55, lid_r=0.55)).wait(0.6)
RAIL0 = beats["the rail (covers the footprints)"] = bowly.t
hold_walk(bowly, 1236.0 - PAINT_DX, speed=110, arms="hold")
bowly.set(facing=1)
paint(bowly, ("r", 0), dur=2.4, strokes=4, to_x=1306.0 - PAINT_DX)
A.smug_to_camera(ep, bowly, 0.6)

# ================================================================== ACT 4 - Biscuit's tail
BIS = beats["Biscuit"] = bowly.t + 0.3
fence_shot(BIS)
later(biscuit, BIS).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, wag=0)
ep.cue(BIS, C.sniff(3), 0.4)
biscuit.wait(0.6)
d_ = (FX + 46.0 - (FX - 150.0)) / 60.0                              # (squeezing out from under the fence...)
biscuit.pose(d_, "linear", x=FX - 150.0, shown=196.0, run=biscuit.st["run"] + d_ * 14)
biscuit.pose(0.9, "linear", shown=240.0)                            # (...he's long)
later(bowly, biscuit.t - 1.5).face(**F(A.CONTENT, lx=-6, ly=8)).wait(0.6)
biscuit.set(facing=1)
trot(biscuit, TIN_B - 46.0, speed=150)                              # (to the tin: sniff... sniff...)
biscuit.pose(0.3, sniff=1.0).wait(0.3)
ep.cue(biscuit.t, C.sniff(2), 0.35)
biscuit.pose(0.3, sniff=0.0)
TAIL = beats["...his tail goes in"] = biscuit.t + 0.2
biscuit.wait(0.2).set(facing=-1, wag=1, redtail=1)                  # (he turns round: SPLOSH - the tail's in)
ep.cue(TAIL, C.boop(300, 160, 0.18), 0.5)
spray(TAIL, 0.5, TIN_B, BASE - 50.0, (-90, 90), (-260, -120), n=8, size=6, seed=12, col=RED)
biscuit.wait(0.4)
x_start = biscuit.st["x"]
SPEEDB = 120.0
for i in range(7, 2, -1):                                           # ...and wags red stripes along the pickets
    tx = picket_mid(i) - 270.0                                      # (his chest, when his tail reaches picket i)
    ts = TAIL + 0.6 + (x_start - tx) / SPEEDB
    marks["stripes"].append((ts, i, float(BASE - 66 - 14 * math.sin(i * 1.7))))
    marks["stripes"].append((ts + 0.12, i, float(BASE - 92 + 10 * math.sin(i * 2.3))))
trot(biscuit, x_start - 400.0, speed=SPEEDB)                        # (left, wagging: between Bowly's legs...)
LEGS = biscuit.t - 1.2
later(bowly, LEGS).face(**F(A.ALARM, eye=1.3, ly=10)).pose(0.15, "out", lift=24.0).pose(0.25, "in", lift=0.0)
ep.cue(LEGS, C.slide_whistle(500, 1300, 0.4, vibrato=False), 0.35)
biscuit.set(facing=1).wait(0.3)                                     # (...he turns: wag, wag - want to play?)
later(bowly, biscuit.t - 0.3).set(facing=1).face(**F(A.CONTENT, lx=8)).wait(0.5)
STRIPES = beats["...candy-cane stripes"] = bowly.t
react(STRIPES, bowly, 1.6, zoom=1.7, dy=-150.0, back=fence_shot)
bowly.face(**F(A.CONTENT, lx=8, ly=2, smile=0.3)).pose(0.4, rot=-8.0).wait(0.6)   # (head on one side: festive...?)
bowly.pose(0.3, rot=0.0).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(0.7)    # (...no. RED.)
ep.cue(bowly.t - 0.4, C.sad_trombone(), 0.25)
CHASE = beats["...the chase (and the tin again)"] = bowly.t
bowly.set(facing=-1).face(**F(A.ANNOYED, lx=-8))
bowly.walk(1050.0, speed=240, arms="jog", rate=18.0)                # (he goes for the dog -)
later(biscuit, CHASE + 0.3)
ep.cue(biscuit.t, C.yip(2), 0.4)
trot(biscuit, 1520.0, speed=300)                                    # (- who shoots off the other way, past him)
galops.append((CHASE, CHASE + 5.0))
bowly.set(facing=1).face(**F(A.DETERMINED))
bowly.walk(TIN_B - 14.0, speed=260, arms="jog", rate=18.0)         # (after him -)
CLONK2 = beats["...CLONK (the tin, again)"] = bowly.t
ep.cue(CLONK2, C.clank(), 0.6)
marks["tin"].append((CLONK2, None))
marks["tin_feet"].append([CLONK2, None, 14.0])                      # (the front foot, this time)
bowly.pose(0.12, "in", sy=0.94).pose(0.2, "back", sy=1.0).face(**F(A.DEADPAN, ly=10, lid_l=0.5, lid_r=0.5))
bowly.wait(0.7)
for k in range(2):                                                  # (shake... - he knows how this goes)
    ep.cue(bowly.t, C.shaker(1), 0.3)
    bowly.pose(0.13, "out", lift=14.0, lean=-6.0).pose(0.13, "in", lift=0.0, lean=6.0)
bowly.pose(0.1, lean=0.0)
KICK2 = bowly.t
marks["tin_feet"][-1][1] = KICK2
s_ = bowly.state_at(KICK2)
fx_, fy_, _ = bowly_point(s_, 14, -14)
fly(KICK2, 0.8, (fx_, fy_ + 14.0), (TIN_B, float(BASE)), "tin_open", h=-150, spin=-360)
marks["tin"].append((KICK2 + 0.8, (TIN_B, "open")))                 # (...and up, and down: upright, again)
ep.cue(KICK2 + 0.8, C.clank(), 0.45)
later(biscuit, KICK2 - 0.6).set(facing=-1, wag=1)
trot(biscuit, FX - 20.0, speed=240)                                 # (Biscuit, back past them both...)
biscuit.set(facing=1, wag=0)
d_ = 340.0 / 180.0
biscuit.pose(d_, "linear", x=FX + 320.0, shown=0.0, run=biscuit.st["run"] + d_ * 15)   # ...and under the fence
biscuit.set(visible=0)
later(bowly, KICK2 + 1.0).face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.9)

# ================================================================== ACT 5 - snow on the wet paint
SNOWT = beats["snow on the wet paint"] = bowly.t + 0.2
marks["snow"].append((SNOWT, 1.0, 2.5))
marks["speck"] = [SNOWT + 1.5, None]
later(bowly, SNOWT + 1.5).face(**F(A.ALARM, eye=1.3, lx=-8)).wait(0.8)
react(SNOWT + 1.6, bowly, 1.0, zoom=1.8, dy=-150.0, back=fence_shot)
SMEAR = beats["...wiped off (a pink smear)"] = bowly.t
hold_walk(bowly, picket_mid(1) - 112.0, speed=170)
bowly.set(facing=1).pose(0.25, arms="reach")
ep.cue(bowly.t, C.scrape(0.4), 0.35)
bowly.pose(0.45, "inout", arms="sweep", x=bowly.st["x"] + 8.0)      # (a wipe with his hand...)
marks["smear"] = [bowly.t - 0.25, None, 1]
bowly.pose(0.2, arms="down").face(**F(A.ALARM, eye=1.3, lx=8)).wait(0.6)   # (...pink. Streaky pink.)
react(bowly.t - 0.4, bowly, 1.2, zoom=1.8, dy=-150.0, back=fence_shot)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.7)
for k in range(3):                                                  # (blow the snowflakes away, then: phoo... phoo...)
    ep.cue(bowly.t, C.hiss(0.3), 0.25)
    mx_, my_, _ = bowly_point(bowly.state_at(bowly.t), 34, -232)
    spray(bowly.t, 0.6, mx_, my_, (60, 160), (-30, 30), n=6, size=7, seed=40 + k, grav=-40.0, col=(236, 240, 248))
    bowly.face(**F(A.DETERMINED, smile=-0.4)).pose(0.2, "out", sy=1.03).pose(0.3, "in", sy=1.0)
bowly.face(**F(A.ANNOYED, ly=-10)).wait(0.6)                        # (...and more of it comes down. Of course.)
UMB = beats["...the umbrella"] = bowly.t
follow(UMB, cut=False, zoom=1.15, ease_s=0.8)
hold_walk(bowly, HOME_DOOR.cx + 150.0, speed=180, arms="hold")     # (in for the umbrella - the brush too)
A.go_in(ep, bowly, HOME_DOOR, speed=170)
IN1 = bowly.t
ep.cue(IN1 + 0.4, "drop-item.wav", 0.3)
A.come_out(ep, bowly, HOME_DOOR, t=IN1 + 1.2, prop="umbrella", arms="up")
hold_walk(bowly, 1150.0, speed=180, arms="up")
fence_shot(bowly.t)
bowly.set(facing=1)
ep.cue(bowly.t, "whoosh-soft.wav", 0.3)
bowly.pose(0.35, "out", arms="pick", bend=30.0)                     # (planted, open, over the painted pickets)
marks["umbrella"] = [bowly.t, None, 1250.0]
bowly.set(prop="").pose(0.3, "back", bend=0.0, arms="down")
A.smug_to_camera(ep, bowly, 0.7)
GUST = beats["...a gust (the umbrella - and the sign)"] = bowly.t + 0.2
marks["gusts"].append((GUST, 1.8, 0.35))
ep.cue(GUST, C.hiss(1.4), 0.45)
ep.cue(GUST + 0.4, C.slide_whistle(400, 1500, 0.7, vibrato=False), 0.35)
FLIP = GUST + 0.5
marks["umbrella"][1] = FLIP                                         # (inside out - and away, over the fence)
fly(FLIP, 1.4, (1250.0, BASE - 10.0), (1700.0, 180.0), "umbrella_flip", h=-140, spin=200)
fly(GUST + 0.8, 1.2, (SIGN_X, float(BASE - 30)), (LAMP_X - 70.0, float(BASE - 6)), "sign_blank", h=-180,
    spin=-450)
marks["sign"].append((GUST + 0.8, None))
marks["sign"].append((GUST + 2.0, (LAMP_X - 70.0, float(BASE - 6), -90.0)))   # (...flat in the snow by the lamp)
ep.cue(GUST + 2.0, "impact-wood-light.wav", 0.3)
later(bowly, GUST).face(**F(A.ALARM, eye=1.4, lx=8, ly=-6)).pose(0.3, lean=-8.0, arms="up").wait(1.2)
bowly.pose(0.3, lean=0.0, arms="down").face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.9)
pidge_laughs(bowly.t - 0.5, 1.6, back=fence_shot)

# ---- the hairdryer (on a long cord): it dries the paint... and paints Pidge
DRY = beats["the hairdryer"] = later(bowly, pidge.t - 0.4).t
follow(DRY, cut=False, zoom=1.15, ease_s=0.8)
hold_walk(bowly, HOME_DOOR.cx + 150.0, speed=180)
A.go_in(ep, bowly, HOME_DOOR, speed=170)
IN2 = bowly.t
ep.cue(IN2 + 0.4, "drop-item.wav", 0.3)
A.come_out(ep, bowly, HOME_DOOR, t=IN2 + 1.3, prop="hairdryer", arms="hold")
marks["cords"].append([bowly.t - 0.5, None, "hand"])                # (the cord trails back to the house)
hold_walk(bowly, 820.0, speed=170, arms="hold")
SHORT = beats["...the cord's too short"] = bowly.t
ep.cue(SHORT, C.boing(0.3, 500), 0.5)                               # (TWANG: as far as it goes)
bowly.pose(0.12, "in", lean=-10.0, x=bowly.st["x"] - 18.0).pose(0.25, "back", lean=0.0)
bowly.face(**F(A.CONTENT, lx=-8, ly=8)).wait(0.6)                   # (a look back along it... to the house)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.7)
hold_walk(bowly, HOME_DOOR.cx + 150.0, speed=190, arms="hold")
A.go_in(ep, bowly, HOME_DOOR, speed=170)
marks["cords"][-1][1] = bowly.t
IN2b = bowly.t
ep.cue(IN2b + 0.4, "drop-item.wav", 0.3)
A.come_out(ep, bowly, HOME_DOOR, t=IN2b + 1.2, prop="hairdryer", arms="hold")
marks["joint"] = (bowly.t - 0.5, 800.0)                             # (+ an extension lead: two leads, joined)
marks["cords"].append([bowly.t - 0.5, None, "hand"])
hold_walk(bowly, picket_mid(0) - 118.0, speed=170, arms="hold")
fence_shot(bowly.t)
bowly.set(facing=1)
BLOW = bowly.t
ep.cue(BLOW, C.hum(2.6, 120.0), 0.35)
for k in range(3):                                                  # (whirr: along the wet pickets - the snow melts)
    bowly.pose(0.5, "inout", x=bowly.st["x"] + 20.0, arms="hold").pose(0.3, arms="reach")
marks["speck"][1] = bowly.t
later(pidge, BLOW).wait(0.4)
A.pidge_fly(ep, pidge, GATEPOST_R, POST_TOP, 1.0, -60)              # (Pidge comes down to watch, on the gate post)
pidge.set(facing=-1)
BOOST = beats["...BOOST (a robin!)"] = later(bowly, pidge.t + 0.4).t
bowly.face(**F(A.SMUG)).pose(0.2, arms="reach")
ep.cue(BOOST, C.hum(1.6, 180.0), 0.45)
ep.cue(BOOST + 0.2, "whoosh-short.wav", 0.4)
spray(BOOST + 0.2, 0.7, picket_mid(2) + 10.0, P_SH + 20.0, (260, 520), (-160, -40), n=14, size=5, seed=21,
      grav=200.0, col=RED)
ROBIN = BOOST + 0.6
later(pidge, ROBIN).set(robin=1)                                    # (red paint, all down his front)
pidge.face(lid_l=0.0).pose(0.15, "out", sy=1.12).pose(0.25, "in", sy=1.0)
bowly.wait(0.6).face(**F(A.ALARM, eye=1.3, lx=8)).wait(0.6)
CARD = beats["...a Christmas card"] = bowly.t
bowly.face(**F(A.BLISS, smile=0.9, lx=8)).pose(0.3, arms="watch")  # (fingers framing it: a Christmas card)
marks["card"].append((CARD + 0.3, CARD + 3.3))
marks["inserts"].append((CARD + 0.3, CARD + 3.3, "card"))           # (for the Shorts: a centred square, all the card)
react(CARD + 0.3, pidge, 3.0, zoom=2.1, dy=-40.0, back=fence_shot)
ep.cue(CARD + 0.35, C.xylo_run(["G5", "C6", "E6", "G6", "C7"], step=0.09), 0.4)
waltzes.append((CARD + 0.3, CARD + 3.5))
later(pidge, CARD + 0.6).pose(0.3, "out", sy=1.1).wait(1.4).pose(0.3, "in", sy=1.0)   # (Pidge puffs up, poses)
bowly.wait(3.0)
YANK = beats["...the plug pulls out"] = bowly.t
bowly.pose(0.25, arms="hold")
hold_walk(bowly, bowly.st["x"] + 120.0, speed=120, arms="hold")     # (a step closer for a better look -)
TAUT = bowly.t
marks["cords"][-1][1] = TAUT                                        # (- the cord goes TAUT... and out of the wall)
ep.cue(TAUT, C.boing(0.2, 700), 0.4)
ep.cue(TAUT + 0.1, C.boop(400, 80, 0.3), 0.4)                       # (whirrr... rrr... r.)
silences.append((TAUT, TAUT + 2.0))
bowly.pose(0.12, "in", lean=-6.0).pose(0.2, "back", lean=0.0).face(**F(A.ANNOYED)).wait(0.6)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.8)
later(pidge, bowly.t - 0.6)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.0, -70)                   # (back up to the lamp: a robin, now)
pidge.set(facing=-1)
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.8)
hold_walk(bowly, HOME_DOOR.cx + 150.0, speed=190, arms="hold")      # (the hairdryer, back inside)
A.go_in(ep, bowly, HOME_DOOR, speed=170)
IN3 = bowly.t
A.come_out(ep, bowly, HOME_DOOR, t=IN3 + 0.9, prop="brush", arms="hold")

# ================================================================== ACT 6 - the speed-paint
SPEED = beats["the speed-paint"] = bowly.t + 0.2
hold_walk(bowly, TIN_B - 100.0, speed=240, arms="hold")
fence_shot(bowly.t)
bowly.set(facing=1)
GAL0 = bowly.t
dip(bowly)
for key in (("p", 1), ("q", 0), ("q", 1)):                          # (the smeared one again, the gate posts...)
    xm = 1325.0 if key == ("q", 0) else 1435.0 if key == ("q", 1) else picket_mid(key[1])
    bowly.walk(xm - PAINT_DX, speed=340, arms="hold", rate=20.0)
    bowly.set(facing=1, arms="hold")
    paint(bowly, key, dur=0.9, strokes=2)
    if key == ("p", 1):
        marks["smear"][1] = bowly.t
bowly.walk(1442.0 - PAINT_DX, speed=340, arms="hold", rate=20.0)    # (...the other rail...)
bowly.set(facing=1)
paint(bowly, ("r", 1), dur=1.6, strokes=4, to_x=1600.0 - PAINT_DX)
for i in range(3, 7):                                               # (...the pickets...)
    bowly.walk(picket_mid(i) - PAINT_DX, speed=340, arms="hold", rate=20.0)
    bowly.set(facing=1, arms="hold")
    paint(bowly, ("p", i), dur=0.9, strokes=2)
LAMPP = beats["...and the lamp post (a candy cane)"] = bowly.t      # (carried away: Pidge's lamp post too)
bowly.walk(1335.0, speed=340, arms="hold", rate=20.0)               # (from the gateway, just short of the tin)
bowly.set(facing=1)
marks["post_paint"] = [bowly.t, bowly.t + 2.6]
for k in range(4):                                                  # (red stripes, round and round, up and up)
    ep.cue(bowly.t, C.scrape(0.25), 0.32)
    bowly.pose(0.32, "inout", arms="sweep", lift=0.0).pose(0.33, "inout", arms="reach", lift=6.0 * k)
bowly.pose(0.2, lift=0.0, arms="hold")
later(pidge, LAMPP + 1.6).face(lid_l=0.0).pose(0.2, "out", sy=1.1).pose(0.2, "in", sy=1.0)   # (Pidge: ...HEY)
bowly.face(**F(A.SMUG, ly=-8)).wait(0.6)                            # (a candy-cane lamp post. Festive.)
ep.cue(bowly.t - 0.4, C.xylo_run(["E6", "G6"], step=0.08), 0.3)
EMPTY = beats["...out of paint (the last drops)"] = bowly.t
bowly.walk(TIN_B - 100.0, speed=340, arms="hold", rate=20.0)        # (back to the tin for more -)
bowly.set(facing=1, tuck="brush", prop="")
A.pick_up(ep, bowly, 0.3)
ep.cue(bowly.t, C.clank(), 0.4)                                     # (- a hollow clonk. Empty.)
bowly.face(**F(A.ALARM, ly=10)).wait(0.5)
marks["tin"].append((bowly.t, None))
bowly.set(prop="tin_held").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
bowly.walk(picket_mid(7) - 120.0, speed=260, arms="hold", rate=18.0)
bowly.set(facing=1, prop="tin_pour").pose(0.3, arms="reach")        # (tipped right up over the last picket...)
POUR = bowly.t
for k in range(3):                                                  # drip... drip... drip.
    ep.cue(POUR + 0.35 * k, C.boop(700 - 90 * k, 600 - 90 * k, 0.08), 0.35)
spray(POUR, 1.1, picket_mid(7), P_TOP - 24.0, (-8, 8), (40, 120), n=6, size=5, seed=31, grav=600.0, col=RED)
marks["coats"].append((POUR + 0.1, POUR + 1.2, ("p", 7)))           # (...exactly enough. EXACTLY.)
bowly.wait(1.3)
bowly.set(prop="tin_held").pose(0.3, arms="hold").face(**F(A.SMUG)).wait(0.4)
bowly.walk(TIN_B - 100.0, speed=260, arms="hold", rate=18.0)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.3)                                           # (the empty tin, back down)
marks["tin"].append((bowly.t, (TIN_B, "open")))
bowly.set(prop="brush", tuck="").pose(0.25, "back", bend=0.0, sy=1.0, arms="hold")
galops.append((GAL0, bowly.t + 0.2))
DONE = beats["...done: a RED fence"] = bowly.t
bowly.face(**F(A.BLISS, smile=0.9)).pose(0.3, arms="down").wait(0.4)
ep.cue(DONE, C.ta_da(), 0.4)
for k in range(2):                                                  # (phew - a wipe of the brow)
    bowly.pose(0.2, arms="tip").pose(0.2, arms="down")

# ---- admiring it: round the tin (ha), against the gate post (wet), red hands
ADM = beats["...admiring it (careful...)"] = bowly.t
bowly.face(**F(A.SMUG, lx=8))
backpedal(bowly, TIN_B + 52.0, speed=60)                            # (back... back... to admire it -)
bowly.face(**F(A.CONTENT, ly=12, lx=-4)).wait(0.6)                  # (- and a look down: the TIN. Not this time.)
ep.cue(bowly.t - 0.2, "bell-ding.wav", 0.35)
bowly.pose(0.25, arms="reach").face(**F(A.SMUG, lx=-4)).wait(0.4)   # (a wag of the finger at it)
bowly.arc(0.45, TIN_B - 40.0, float(BASE), -50, arms="balance")     # (and a little hop backwards, right over it)
bowly.set(arms="down").face(**F(A.SMUG)).wait(0.3)
A.smug_to_camera(ep, bowly, 0.5)
backpedal(bowly, GATEPOST_L + 26.0, speed=60)                       # (...and leans back, against the gate post)
LEAN = beats["...the gate post (wet)"] = bowly.t
bowly.pose(0.25, lean=-5.0).face(**F(A.BLISS, smile=0.8)).wait(0.5)
ep.cue(bowly.t, C.boop(300, 200, 0.2), 0.45)                        # (squelch.)
bowly.face(**F(A.ALARM, eye=1.4)).wait(0.3)
react(bowly.t, bowly, 1.2, zoom=1.8, dy=-150.0, back=fence_shot)
bowly.pose(0.2, "out", lean=0.0, x=bowly.st["x"] + 40.0, lift=16.0).pose(0.2, "in", lift=0.0)
bowly.set(facing=-1).pose(0.3, rot=0.0).face(**F(A.CONTENT, lx=8, ly=8)).wait(0.6)   # (a look at his back...)
bowly.set(facing=1).face(**F(A.BLISS, smile=0.8)).wait(0.6)        # (...a red coat. Nothing shows. PHEW.)
CHEEKS = beats["...red hands, red cheeks"] = bowly.t
bowly.pose(0.3, arms="watch").face(**F(A.BLISS, smile=0.9, lid_l=0.6, lid_r=0.6))   # (hands to his cheeks: relief)
marks["cheeks"] = bowly.t
ep.cue(bowly.t, C.boop(280, 200, 0.15), 0.35)
bowly.wait(0.5).pose(0.3, arms="hold").face(**F(A.CONTENT, lx=4, ly=8)).wait(0.5)    # (...his hands. Red.)
bowly.face(**F(A.ALARM, eye=1.3)).wait(0.5)
react(bowly.t - 0.3, bowly, 1.6, zoom=2.0, dy=-170.0, back=fence_shot)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.9)
pidge_laughs(bowly.t - 0.3, 1.6, back=fence_shot)

# ---- the sign, back where it belongs (and a robin on it)
SIGN2 = beats["...the sign, back (a robin on it)"] = later(bowly, pidge.t).t + 0.2
hold_walk(bowly, LAMP_X - 70.0 - 100.0, speed=150)                  # (to the sign, flat in the snow by the lamp)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.35)
marks["sign"].append((bowly.t, None))
bowly.set(prop="sign").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
hold_walk(bowly, SIGN_X - 96.0, speed=150, arms="hold")
bowly.set(facing=1).pose(0.3, "out", bend=26.0, arms="pick")
marks["sign"].append((bowly.t, (SIGN_X, float(BASE - 30), 0.0)))
ep.cue(bowly.t, "impact-wood-light.wav", 0.4)
bowly.set(prop="").pose(0.3, "back", bend=0.0, arms="down")
later(pidge, bowly.t - 0.6)
A.pidge_fly(ep, pidge, SIGN_X, float(BASE - 30 - 98), 1.0, -60)     # (...and down onto it: a robin on a sign)
pidge.set(facing=-1)
later(bowly, pidge.t).face(**F(A.BLISS, smile=0.8, lx=8, ly=-4)).wait(1.2)
ep.cue(bowly.t - 1.0, C.xylo_run(["G5", "C6", "E6"], step=0.09), 0.3)
later(pidge, bowly.t - 0.2)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.0, -80)
pidge.set(facing=-1)

# ================================================================== ACT 7 - evening: fairy lights
EVE = beats["evening: fairy lights"] = later(bowly, pidge.t - 0.6).t + 0.3
marks["dark"].append((EVE, 0.62, 3.0))
follow(EVE, cut=False, zoom=1.15, ease_s=1.0)
hold_walk(bowly, HOME_DOOR.cx + 150.0, speed=150)
A.go_in(ep, bowly, HOME_DOOR, speed=150)
IN4 = bowly.t
marks["clean"] = IN4 + 0.5                                          # (a wash: the red nose and cheeks come off)
A.come_out(ep, bowly, HOME_DOOR, t=IN4 + 1.8, prop="lights", arms="hold")
marks["cords"].append([bowly.t - 0.4, None, "fence"])               # (plugged in inside; the lead comes out with him)
hold_walk(bowly, 1236.0 - 110.0, speed=150, arms="hold")
fence_shot(bowly.t, cut=False)
bowly.set(facing=1)
HANG0 = bowly.t
bowly.walk(1330.0, speed=95, arms="hold", rate=10.0)                # (along the fence, hanging them on the rails...)
TANGLE = beats["...tangled up in them"] = bowly.t
marks["tangle"] = [TANGLE, None]
ep.cue(TANGLE, C.slide_whistle(500, 900, 0.8), 0.3)
for k in range(3):                                                  # (...round and round: he's wound himself up in
    bowly.pose(0.22, "inout", sx=-1.0).pose(0.22, "inout", sx=1.0)  #  them - a Christmas tree with a tea cosy on)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(1.0)
react(bowly.t - 0.9, bowly, 1.2, zoom=1.7, dy=-140.0, back=fence_shot)
ep.cue(bowly.t, C.slide_whistle(900, 500, 0.8), 0.3)
for k in range(3):                                                  # (...and the other way round: unwound)
    bowly.pose(0.2, "inout", sx=-1.0).pose(0.2, "inout", sx=1.0)
marks["tangle"][1] = bowly.t
bowly.walk(1600.0 - 110.0, speed=110, arms="hold", rate=10.0)
marks["lights_hang"] = (HANG0, bowly.t)
bowly.set(prop="", facing=-1)
bowly.walk(1290.0, speed=150)
bowly.set(facing=-1)
A.pick_up(ep, bowly, 0.35)                                          # (the switch on the lead)
CLICK1 = beats["...switched on (nothing: a dud)"] = bowly.t + 0.1
ep.cue(CLICK1, "click-sharp.wav", 0.55)
A.straighten(ep, bowly)
bowly.set(facing=1).face(**F(A.CONTENT, lx=8)).wait(0.7)
bowly.face(**F(A.ANNOYED, lx=8)).wait(0.5)                          # (...nothing. One dud: the whole string's off.)
ep.cue(bowly.t - 0.3, C.sad_trombone(), 0.2)
DUD = 8
marks["lights_dud"] = [CLICK1, None]
hold_walk(bowly, LIGHTS[DUD][0] - 112.0, speed=110)
bowly.set(facing=1).pose(0.3, arms="reach").face(**F(A.CONTENT, lx=8, ly=2)).wait(0.5)   # (along the string: THIS one)
ep.cue(bowly.t, C.squeak(), 0.3)
bowly.set(prop="fairy_dead").pose(0.2, arms="hold")                 # (out it comes - grey. Dead.)
A.into_pocket(ep, bowly)
A.from_pocket(ep, bowly, "fairy", arms="reach")                     # (...and from his pocket: E7's fairy light)
FIX = beats["...the fairy light from the drawer"] = bowly.t
react(FIX - 0.2, bowly, 1.6, zoom=2.1, dy=-170.0, back=fence_shot)
ep.cue(FIX, "bell-ding.wav", 0.45)
bowly.face(**F(A.SMUG, lx=8)).wait(0.7)
ep.cue(bowly.t, C.squeak(), 0.3)                                    # (screwed in)
bowly.set(prop="").pose(0.2, arms="down")
marks["lights_dud"][1] = bowly.t
ON = beats["...lights ON"] = bowly.t + 0.15
marks["lights_on"] = ON
ep.cue(ON, C.xylo_run(["C6", "E6", "G6", "C7", "E7"], step=0.07), 0.45)
bowly.face(**F(A.BLISS, smile=1.0, lx=8)).wait(0.8)
waltzes.append((ON, ON + 9.0))
wide(ON + 0.6, cut=False, cx=1180.0, cy=440.0, zoom=1.2, ease_s=3.0)
bowly.pose(0.4, arms="hips").wait(2.2)                              # (lovely.)
later(pidge, ON + 1.4).pose(0.3, "out", sy=1.08).pose(0.3, "in", sy=1.0)
chick_laughs(ON + 1.8, 1.2)
bowly.face(**F(A.BLISS, smile=0.8, lid_l=0.6, lid_r=0.6)).wait(1.6)
NIGHTT = beats["...and it snows all night"] = bowly.t + 0.2
follow(NIGHTT, cut=False, zoom=1.15, ease_s=1.0)
hold_walk(bowly, HOME_DOOR.cx + 150.0, speed=120)
A.go_in(ep, bowly, HOME_DOOR, speed=120)
SLEEP = bowly.t + 0.3
garden_wide(SLEEP)
marks["snow"].append((SLEEP, 1.0, 0.5))
marks["dark"].append((SLEEP + 0.5, 0.92, 2.0))                      # (night - deep night...)
marks["cover"] = SLEEP + 2.6                                        # (...under the snow, everything goes white)
marks["dark"].append((SLEEP + 4.0, 0.0, 2.5))                       # (...and dawn)
marks["snow"].append((SLEEP + 4.0, 0.3, 2.0))
for k in range(3):
    ep.cue(SLEEP + 5.0 + 0.6 * k, C.tweet(2), 0.3)

# ================================================================== ACT 8 - TOPPER: morning
MORN = beats["...morning"] = SLEEP + 6.0
A.come_out(ep, bowly, HOME_DOOR, t=MORN, prop="mug", arms="hold")
bowly.face(**F(A.BLISS, smile=0.7)).pose(0.3, arms="sip").wait(0.6)  # (a sip of tea on the step...)
ep.cue(bowly.t, C.boop(300, 240, 0.25), 0.3)
bowly.pose(0.3, arms="hold").face(**F(A.CONTENT, lx=8)).wait(0.6)
WHITE_T = beats["...the fence: WHITE again"] = bowly.t
react(WHITE_T, bowly, 2.2, zoom=1.8, dy=-160.0, back=garden_wide)
bowly.face(**F(A.ALARM, eye=1.4, lx=8)).wait(0.8)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.2)         # (to us.)
silences.append((WHITE_T, WHITE_T + 2.4))
FROZ = beats["...the paint: frozen solid"] = bowly.t + 0.2
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.35)                                          # (the tea, down on the step)
marks["mug_step"] = bowly.t
bowly.set(prop="").pose(0.25, "back", bend=0.0, sy=1.0, arms="down")
follow(bowly.t, cut=False, zoom=1.15, ease_s=1.0)
hold_walk(bowly, TIN_B - 100.0, speed=150)
fence_shot(bowly.t)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # (the lump in the snow: the tin. Dig.)
for k in range(2):
    ep.cue(bowly.t, C.crunch(2), 0.35)
    bowly.pose(0.18, "inout", sy=0.95).pose(0.18, "inout", sy=0.97)
marks["tin"].append((bowly.t, None))
bowly.set(prop="tin_held").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
bowly.set(prop="tin_pour").pose(0.3, arms="reach")                  # (tip it up...)
BLOCK = bowly.t + 0.4
hx_, hy_ = hand(bowly.state_at(BLOCK), BLOCK)
fly(BLOCK, 0.45, (hx_ + 30.0, hy_ - 4.0), (hx_ + 30.0, float(BASE)), "block", h=-10)   # ...THUNK: in one piece
marks["block_x"] = hx_ + 30.0
marks["frozen"] = BLOCK + 0.45
ep.cue(BLOCK + 0.45, "dry-thud.wav", 0.55)
bowly.wait(0.9).set(prop="tin_held").pose(0.25, arms="hold")
A.pick_up(ep, bowly, 0.3)
for k in range(2):                                                  # (tock. tock.)
    ep.cue(bowly.t + 0.1, "tap.wav", 0.45)
    bowly.pose(0.12, "in", sy=0.96).pose(0.12, "out", sy=0.97)
A.straighten(ep, bowly)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)
A.pick_up(ep, bowly, 0.3)                                           # (the empty tin, down by its paint)
marks["tin"].append((bowly.t, (TIN_B, "open")))
bowly.set(prop="").pose(0.25, "back", bend=0.0, sy=1.0, arms="down")
TEA = beats["...his tea: frozen too"] = bowly.t
follow(TEA, cut=False, zoom=1.2, ease_s=1.0)
hold_walk(bowly, HOME_DOOR.cx + 44.0, speed=170)                    # (back to the step, for his tea...)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.35)
marks["mug_end"] = bowly.t
bowly.set(prop="mug").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
bowly.pose(0.3, arms="sip").face(**F(A.BLISS, smile=0.6)).wait(0.4)
ep.cue(bowly.t, "tap.wav", 0.4)                                     # (tock. Nothing comes.)
bowly.set(prop="mug_frozen").pose(0.3, arms="reach").face(**F(A.CONTENT, lx=8, ly=-2)).wait(0.7)   # (upside down:
react(bowly.t - 0.6, bowly, 1.5, zoom=1.9, dy=-160.0, back=garden_wide)                          #  it stays in)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)
BIS2 = beats["...Biscuit: candy-cane stripes"] = bowly.t + 0.2
fence_shot(BIS2)
later(biscuit, BIS2).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, wag=1, redtail=1)
ep.cue(BIS2, C.sniff(2), 0.35)
XA, XB, SPD2 = FX + 46.0, FX - 300.0, 90.0
d_ = (XA - XB) / SPD2
biscuit.pose(d_, "linear", x=XB, shown=XA - XB, run=biscuit.st["run"] + d_ * 14)   # (out he comes, still red-tailed...)
for i in (2, 1, 0):                                                 # (...and his wagging tail: stripes on the snow-
    ts = BIS2 + (XA - (picket_mid(i) - 270.0)) / SPD2               #  white pickets. A candy-cane fence.)
    marks["stripes"].append((ts, i, float(BASE - 66 - 12 * math.sin(i * 1.9))))
    marks["stripes"].append((ts + 0.14, i, float(BASE - 92 + 8 * math.sin(i * 2.7))))
    ep.cue(ts, C.boop(500 + 60 * i, 700 + 60 * i, 0.08), 0.3)
biscuit.wait(1.6)
CANE = beats["...a candy-cane fence (he likes it)"] = biscuit.t - 1.0
react(CANE, bowly, 2.6, zoom=1.9, dy=-160.0, back=garden_wide)
later(bowly, CANE).face(**F(A.CONTENT, lx=8)).wait(0.6)            # (from the step: ...stripes.)
bowly.pose(0.4, rot=-8.0).face(**F(A.CONTENT, lx=8, smile=0.4)).wait(0.6)   # (head on one side...)
bowly.pose(0.3, rot=0.0).face(**F(A.BLISS, smile=1.0)).wait(0.6)   # (...festive. He likes it.)
ep.cue(CANE + 1.4, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.08), 0.35)
A.tip_hat(ep, bowly)                                                # (and a tip of the tea cosy, to Biscuit)
later(biscuit, bowly.t - 0.4).pose(0.15, "out", lift=10.0).pose(0.15, "in", lift=0.0)   # (wag-wag-hop)
bowly.wait(0.5)
later(pidge, CANE + 2.4)
A.pidge_laugh(ep, pidge, 1.6)
chick_laughs(CANE + 2.4, 1.6)
END = beats["end card"] = max(biscuit.t, pidge.t, bowly.t) + 0.3
TOTAL = END + 6.0
ep.cue(END, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.45)
ep.cue(END + 0.45, C.ta_da(), 0.4)

# ------------------------------------------------------------------ score
cuts = []
for a, b in sorted(silences + waltzes + galops):
    if cuts and a - cuts[-1][1] < 1.5:
        cuts[-1] = (cuts[-1][0], max(cuts[-1][1], b))
    else:
        cuts.append((a, b))
t0 = INTRO
for a, b in cuts:
    ep.section("funk", t0, a)
    t0 = max(t0, b)
ep.section("funk", t0, TOTAL - 0.3)
for a, b in waltzes:
    ep.section("waltz", a, b)
for a, b in galops:
    ep.section("galop", a, b)


# ------------------------------------------------------------------ the paint, the snow, the dark
def coat(key, t):
    """How much of a picket / rail / post is red at t (0..1)."""
    c = 0.0
    for t0, t1, k in marks["coats"]:
        if k == key and t >= t0:
            c = max(c, smooth01((t - t0) / max(0.01, t1 - t0)))
    return c


def gust_drift(t):
    return sum(dx * smooth01((t - t0) / dur) for t0, dur, dx in marks["gusts"] if t >= t0)


class Snow:
    """Screen-space snow: how much of it falls (marks 'snow') and the gusts come from the timeline, so a flake never
    jumps when the weather changes."""

    def __init__(self, n=160, seed=11):
        rnd = random.Random(seed)
        self.f = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0.05, 0.11), rnd.uniform(1.6, 4.2),
                   rnd.uniform(0, 6.28)) for _ in range(n)]

    def draw(self, d, t):
        W, H = T.OUT_W, T.OUT_H
        n = int(len(self.f) * max(0.0, min(1.0, ramp_at(marks["snow"], t))))
        s, gd = W / 1280.0, gust_drift(t)
        for x0, y0, sp, r, ph in self.f[:n]:
            y = ((y0 + sp * t) % 1.0) * H
            x = ((x0 + 0.012 * math.sin(t * 1.3 + ph) + gd) % 1.0) * W
            rr = r * s
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(250, 252, 255))


# ------------------------------------------------------------------ the scene
class Scene:
    def __init__(self):
        self.far = S.paint_far(seed_sun=True)
        self.near = S.paint_home(ice=False, tall_door=True, fence=False)
        HOME_DOOR.plate = self.near
        self.snow = Snow(160, seed=11)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.font_card = ImageFont.truetype(T.TITLE_FONT, int(66 * T.OUT_W / 1280))
        self.font_lid = ImageFont.truetype(T.TITLE_FONT, int(84 * T.OUT_W / 1280))

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        S.draw_smoke(p, t)
        HOME_DOOR.draw_back(p, t)
        self.window_tree(p, t)
        self.under_snow(p)
        self.prints(p, t)
        self.cord(p, t)
        self.fence(p, t)
        self.ground_props(p, t)

    def window_tree(self, p, t):
        """A little Christmas tree in his window (its lights twinkle)."""
        cx, by = 108.0, 512.0
        p.poly([(cx - 34, by), (cx + 34, by), (cx, by - 92)], (46, 120, 70), w=0)
        p.rect((cx - 6, by, cx + 6, by + 8), (120, 84, 54), r=1, w=0)
        for k, (dx, dy) in enumerate(((-16, -20), (14, -34), (-6, -52), (8, -10), (-20, -6), (2, -70))):
            on = (int(t * 2.0) + k) % 3 != 0
            col = BULBS[k % 4] if on else (90, 90, 96)
            p.ell((cx + dx - 4, by + dy - 4, cx + dx + 4, by + dy + 4), col, w=0)
        star_ = [(cx + 9 * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45),
                  by - 96 + 9 * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45))
                 for a in range(10)]
        p.poly(star_, (255, 214, 64), w=0)

    def under_snow(self, p):
        """The ladder frozen to the path (Hat Thief) and the fishing rod - snowed over in the night."""
        lx, ly = LADDER_DOWN
        p.rect((lx - 158, ly - 22, lx + 158, ly + 4), SNOWY, r=12, w=0)
        for k in range(9):                                          # (a rung or two still shows)
            if k % 3 == 1:
                rx = lx - 140 + k * 35
                p.rect((rx, ly - 14, rx + 6, ly - 6), (176, 128, 74), r=1, w=0)
        p.rect((ROD_REST - 124, BASE - 20, ROD_REST + 124, BASE - 6), SNOWY, r=8, w=0)

    def prints(self, p, t):
        """Red footprints: his (the tin on his foot) in the snow, Pidge's on the rail (drawn with the fence)."""
        if marks["cover"] is not None and t >= marks["cover"]:
            return
        for tt, x, y, kind in marks["prints"]:
            if kind == "boot" and t >= tt:
                p.ell((x - 15, y - 5, x + 15, y + 5), RED, w=0)

    def cord(self, p, t):
        """The extension lead: from the house to his hand (the hairdryer) or along to the fence (the lights)."""
        dx0, dy0 = HOME_DOOR.cx + 50.0, float(BASE - 40)
        for t0, t1, kind in marks["cords"]:
            if t < t0 or (t1 is not None and t >= t1 and kind == "hand"):
                continue
            if kind == "hand":
                hx_, hy_ = hand(bowly.state_at(t), t)
                pts = [(dx0, dy0), (dx0 + 30, BASE + 2), (hx_ - 40, BASE + 2), (hx_, hy_ + 30)]
                j = marks["joint"]
                if j and t0 >= j[0] and hx_ > j[1] + 50:                # (where the two leads are joined)
                    p.rect((j[1] - 12, BASE - 6, j[1] + 12, BASE + 8), (236, 236, 240), r=3, w=0)
            else:
                if marks["cover"] is not None and t >= marks["cover"]:
                    continue
                pts = [(dx0, dy0), (dx0 + 30, BASE + 2), (1226.0, BASE + 2), (1236.0, RAIL_Y0)]
            p.line(pts, w=4, fill=(40, 40, 46))
            if kind == "fence":                                      # (the switch on the lead)
                p.rect((1206, BASE - 12, 1230, BASE + 4), (236, 236, 240), r=3, w=0)
                p.rect((1214, BASE - 9, 1222, BASE - 1), (200, 50, 50), r=2, w=0)

    def fence(self, p, t):
        """The picket fence: white -> red (coats), Biscuit's red stripes, Pidge's footprints, snow specks on the wet
        paint, fairy lights - and, overnight, snow over the lot."""
        covered = marks["cover"] is not None and t >= marks["cover"]
        sp0, sp1 = marks["speck"] if marks["speck"] else (None, None)
        specks = sp0 is not None and t >= sp0 and (sp1 is None or t < sp1)
        for i, x0 in enumerate(PICKETS):                            # the pickets
            p.poly([(x0, BASE), (x0 + PW, BASE), (x0 + PW, P_SH), (x0 + PW / 2, P_TOP), (x0, P_SH)], WHITE, w=0)
            for ts, j, y in marks["stripes"]:                       # (Biscuit's tail - even on the snowed-over
                if j == i and t >= ts and (not covered or ts >= marks["cover"]):          # fence, the next day)
                    p.rect((x0, y - 6, x0 + PW, y + 5), RED, r=2, w=0)
            if covered:
                continue
            c = coat(("p", i), t)
            if c > 0:
                cy = P_TOP + c * (BASE - P_TOP)
                if cy <= P_SH:
                    k = (cy - P_TOP) / (P_SH - P_TOP)
                    p.poly([(x0 + PW / 2 - PW / 2 * k, cy), (x0 + PW / 2 + PW / 2 * k, cy), (x0 + PW / 2, P_TOP)],
                           RED, w=0)
                else:
                    p.poly([(x0, cy), (x0 + PW, cy), (x0 + PW, P_SH), (x0 + PW / 2, P_TOP), (x0, P_SH)], RED, w=0)
                    p.rect((x0 + 4, P_SH + 4, x0 + 7, cy - 4), RED_WET, r=1, w=0)        # (wet shine)
                if specks and c > 0.9:
                    rnd = random.Random(i * 7 + 3)
                    for _ in range(6):
                        sx_, sy_ = x0 + rnd.uniform(3, PW - 3), rnd.uniform(P_SH + 4, BASE - 6)
                        p.ell((sx_ - 3, sy_ - 3, sx_ + 3, sy_ + 3), (250, 236, 236), w=0)
            for t0, dur, j in marks["drips"]:                       # (a drip, running down)
                if j == i and t0 <= t < t0 + dur:
                    k = (t - t0) / dur
                    y = P_SH + 12 + k * (BASE - P_SH - 18)
                    p.line([(x0 + 16, P_SH + 12), (x0 + 16, y)], w=2, fill=RED_WET)
                    p.ell((x0 + 12, y - 6, x0 + 20, y + 6), RED_WET, w=0)
            sm = marks["smear"]                                     # (wiped with a hand: streaky pink)
            if sm and sm[2] == i and t >= sm[0] and (sm[1] is None or t < sm[1]):
                p.poly([(x0, P_SH + 12), (x0 + PW, P_SH + 30), (x0 + PW, P_SH + 74), (x0, P_SH + 56)],
                       (240, 160, 172), w=0)
        for j, (r0, r1) in enumerate(S.FENCE_RAILS):                # the rails
            p.rect((r0, RAIL_Y0, r1, RAIL_Y1), WHITE, r=2, w=0)
            if covered:
                continue
            for tt, x, y, kind in marks["prints"]:                 # (Pidge's red feet)
                if kind == "bird" and t >= tt and r0 <= x <= r1:
                    for dx in (-5, 5):
                        p.line([(x + dx, y + 2), (x + dx - 4, y + 9)], w=2, fill=RED)
                        p.line([(x + dx, y + 2), (x + dx + 4, y + 9)], w=2, fill=RED)
            c = coat(("r", j), t)
            if c > 0:
                p.rect((r0, RAIL_Y0, r0 + (r1 - r0) * c, RAIL_Y1), RED, r=2, w=0)
        for j, (q0, q1) in enumerate(S.FENCE_POSTS):                # the gate posts
            p.rect((q0, POST_TOP, q1, BASE), (222, 222, 216), r=3, w=0)
            c = coat(("q", j), t)
            if c > 0 and not covered:
                p.rect((q0, POST_TOP, q1, POST_TOP + (BASE - POST_TOP) * c), RED, r=3, w=0)
        self.lights(p, t, covered)
        if covered:                                                 # (overnight: snow caps, a drift along the foot)
            for x0 in PICKETS:
                p.ell((x0 - 4, P_TOP - 10, x0 + PW + 4, P_TOP + 12), SNOWY, w=0)
            for r0, r1 in S.FENCE_RAILS:
                p.rect((r0 - 4, RAIL_Y0 - 12, r1 + 4, RAIL_Y0 + 2), SNOWY, r=6, w=0)
            for q0, q1 in S.FENCE_POSTS:
                p.ell((q0 - 6, POST_TOP - 12, q1 + 6, POST_TOP + 8), SNOWY, w=0)
            p.rect((1200, BASE - 40, 1610, BASE + 6), SNOWY, r=20, w=0)

    def lights(self, p, t, covered):
        h = marks["lights_hang"]
        if h is None or t < h[0] or covered:
            return
        k = smooth01((t - h[0]) / max(0.01, h[1] - h[0]))
        on = marks["lights_on"] is not None and t >= marks["lights_on"]
        n = int(len(LIGHTS) * k + 0.999)
        pts = LIGHTS[:n]
        if len(pts) > 1:
            p.line([(x, y + 4 * math.sin(x * 0.2)) for x, y in pts], w=2, fill=(40, 80, 46))
        dud = marks["lights_dud"]
        for i, (x, y) in enumerate(pts):
            col = BULBS[i % 4]
            if dud and i == DUD and t >= dud[0]:                     # (the dud - then E7's red fairy light)
                col = (232, 56, 64) if (dud[1] is not None and t >= dud[1]) else (120, 120, 128)
            if on and (int(t * 3) + i) % 5 == 0:                     # (a gentle twinkle)
                col = tuple(min(255, c_ + 40) for c_ in col)
            elif not on:
                col = tuple(int(c_ * 0.55) for c_ in col)
            yy = y + 4 * math.sin(x * 0.2)
            p.ell((x - 5, yy - 2, x + 5, yy + 10), col, w=0)

    def ground_props(self, p, t):
        """The tin, the sign, the coin, the lid on the lamp, the umbrella stuck in the snow."""
        covered = marks["cover"] is not None and t >= marks["cover"]
        st = state_at(marks["tin"], t, None)
        if st is not None:
            x, kind = st
            if covered:
                p.ell((x - 26, BASE - 54, x + 26, BASE + 4), SNOWY, w=0)
            else:
                _tin(p, x, float(BASE), 1, t, open_=(kind == "open"))
                sw = marks["swirl"]
                if sw and sw[0] <= t < sw[1] and kind == "open":             # (the stir: a whirlpool in it)
                    for k in range(3):
                        a0 = t * 9.0 + k * 2.1
                        pts = [(x + (3 + 4.0 * j) * math.cos(a0 + j * 0.7),
                                BASE - 42 + (1 + 1.4 * j) * math.sin(a0 + j * 0.7)) for j in range(5)]
                        p.line(pts, w=2, fill=(140, 18, 24))
        if marks["ring"] is not None and t >= marks["ring"] and not covered:   # (slopped over: a red ring)
            rnd = random.Random(5)
            for k in range(9):
                a = k / 9 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
                rx, ry = TIN_0 + 40 * math.cos(a), BASE + 4 + 8 * math.sin(a)
                p.ell((rx - 5, ry - 3, rx + 5, ry + 3), RED, w=0)
        dd = marks["drip_dot"]
        if dd and t >= dd[0] and (dd[1] is None or t < dd[1]):              # (the drip, in the snow)
            x = picket_mid(0) + 6.0
            p.ell((x - 7, BASE + 1, x + 7, BASE + 8), RED, w=0)
        if marks["frozen"] is not None and t >= marks["frozen"]:            # (the frozen paint, in one piece)
            _block(p, marks["block_x"], float(BASE), 1, t)
        if marks["mug_step"] is not None and t >= marks["mug_step"] and (marks["mug_end"] is None
                                                                         or t < marks["mug_end"]):
            R.PROPS["mug"](p, HOME_DOOR.cx + 144.0, float(BASE - 8), 1, t)   # (his tea, on the step)
        pp = marks["post_paint"]
        if pp and t >= pp[0]:                                               # (the candy-cane lamp post)
            k = smooth01((t - pp[0]) / (pp[1] - pp[0]))
            top = BASE - 230.0 * k
            y = BASE - 6.0
            while y > top:
                p.poly([(LAMP_X - 12, y), (LAMP_X + 12, y - 14), (LAMP_X + 12, y - 28), (LAMP_X - 12, y - 14)],
                       RED, w=0)
                y -= 44.0
        sg = state_at(marks["sign"], t, None)
        if sg is not None:
            x, y, rot = sg
            if rot == "back":                                        # (planted back to front: plain wood)
                p.line([(x, y + 40), (x, y - 48)], w=5, fill=(150, 110, 70))
                p.rect((x - 42, y - 98, x + 42, y - 44), (186, 146, 104), r=4, w=0)
            elif rot:                                               # (blown flat into the snow: seen edge-on)
                if covered:
                    p.rect((x - 54, BASE - 14, x + 54, BASE + 2), SNOWY, r=8, w=0)
                else:
                    p.rect((x - 46, BASE - 9, x + 46, BASE - 2), (240, 236, 224), r=2, w=0)
                    p.line([(x + 40, BASE - 5), (x + 88, BASE - 5)], w=5, fill=(150, 110, 70))
            else:
                _sign(p, x, y, 1, t)
        if marks["coin_ground"] is not None and t >= marks["coin_ground"] and not covered:
            _coin(p, LAMP_X - 40.0, float(BASE - 4), 1, t)
        bg = marks["brush_ground"]
        if bg and t >= bg[0] and (bg[1] is None or t < bg[1]):    # (the brush, laid in the snow by the tin)
            p.rotate(TIN_0 - 44.0, float(BASE - 6), -80.0)
            _brush(p, TIN_0 - 44.0, float(BASE - 6), 1, t, wet=False)
            p.rotate(0, 0, 0)
        if marks["lid_lamp"] is not None and t >= marks["lid_lamp"]:
            _lid(p, LAMP_X - 26.0, PERCH_Y - 4.0, 1, t)
        um = marks["umbrella"]
        if um and t >= um[0] and (um[1] is None or t < um[1]):
            R.PROPS["umbrella"](p, um[2], float(BASE - 10), 1, t)

    # ---- in front of the characters
    def draw_front(self, p, t):
        HOME_DOOR.draw_front(p, t)
        place = state_at(marks["chick"], t, "hidden")
        laughing = any(t0 <= t < t1 for t0, t1 in marks["chick_laugh"])
        if place == "lamp":
            draw_chick(p, CHICK_LAMP[0], CHICK_LAMP[1], t, laughing)
        self.paint_on_bowly(p, t)
        for t0, t1, x0, y0, x1, y1, hh, spin, prop in marks["flyers"]:   # things in the air
            if t0 <= t < t1:
                k = (t - t0) / (t1 - t0)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + hh * 4 * k * (1 - k)
                p.rotate(x, y, spin * k)
                R.PROPS[prop](p, x, y, 1, t)
                p.rotate(0, 0, 0)
        for t0, dur, x, y, vx, vy, n, size, seed, grav, col in marks["sprays"]:
            if t0 <= t < t0 + dur:
                k = t - t0
                rnd = random.Random(seed)
                fade = 1 - (k / dur) ** 2
                for _ in range(n):
                    vx_, vy_ = rnd.uniform(*vx), rnd.uniform(*vy)
                    px, py = x + vx_ * k, y + vy_ * k + grav * k * k
                    rr = size * rnd.uniform(0.6, 1.2) * fade
                    if rr > 1:
                        p.ell((px - rr, py - rr, px + rr, py + rr), col, w=0)

    def paint_on_bowly(self, p, t):
        """His red nose, red cheeks, Pidge's footprints on his tea cosy, the tin on his foot."""
        s = bowly.state_at(t)
        if not s["visible"] or s["sy"] < 0.95:                      # (not while he's in the doorway)
            return
        clean = marks["clean"]
        fresh = clean is None or t < clean
        hx, hy, hr = head(s)
        fc = 1 if s["facing"] >= 0 else -1
        if marks["nose"] is not None and t >= marks["nose"] and fresh:
            nx, ny, _ = bowly_point(s, 8, -258)
            p.ell((nx - 10, ny - 9, nx + 10, ny + 9), RED, w=0)
            p.ell((nx - 5 + 2 * fc, ny - 6, nx + 1 + 2 * fc, ny - 2), RED_WET, w=0)
        if marks["cheeks"] is not None and t >= marks["cheeks"] and fresh:
            for side in (-1, 1):
                cx_, cy_, _ = bowly_point(s, 36 * side, -244)
                p.ell((cx_ - 11, cy_ - 8, cx_ + 11, cy_ + 8), (220, 70, 66), w=0)
        if marks["cosy_prints"] is not None and t >= marks["cosy_prints"] and fresh:
            top = hy - hr * 0.72 - s["hat_lift"]
            for dx, dy in ((-18, -40), (-4, -50), (12, -44), (26, -30)):
                x_, y_ = hx + dx * fc, top + dy
                p.line([(x_, y_), (x_ - 4, y_ + 6)], w=2, fill=RED)
                p.line([(x_, y_), (x_ + 4, y_ + 6)], w=2, fill=RED)
        tg = marks["tangle"]
        if tg and t >= tg[0] and (tg[1] is None or t < tg[1]):      # (wound up in the fairy lights)
            pts = []
            for k in range(9):
                side = 1 if k % 2 == 0 else -1
                x_, y_, _ = bowly_point(s, 54 * side, -60 - 22 * k)
                pts.append((x_, y_))
            p.line(pts, w=3, fill=(40, 90, 50))
            for k, (x_, y_) in enumerate(pts):
                p.ell((x_ - 5, y_ - 6, x_ + 5, y_ + 6), BULBS[k % 4], w=0)
        for t0, t1, foot in marks["tin_feet"]:                      # (the tin, on a foot)
            if t >= t0 and (t1 is None or t < t1):
                fx_, fy_, _ = bowly_point(s, foot, -4)
                _tin(p, fx_, fy_ + 6.0, 1, t, open_=True)

    # ---- on the output frame: the dark (with its lights), the snow, the card, the titles
    def to_screen(self, t, x, y):
        cx, cy, z = ep.shot_at(t)
        cw, ch = 1600.0 / z, 900.0 / z
        x0 = min(max(cx - cw / 2, 0.0), 1600.0 - cw)
        y0 = min(max(cy - ch / 2, 0.0), 900.0 - ch)
        return (x - x0) * z * T.OUT_W / 1600.0, (y - y0) * z * T.OUT_H / 900.0, z * T.OUT_W / 1600.0

    def darkness(self, out, t):
        a = ramp_at(marks["dark"], t)
        if a <= 0.01:
            return
        W, H = out.size
        mask = Image.new("L", (W, H), int(255 * a))
        md = ImageDraw.Draw(mask)

        def glow(x, y, rings):
            sx, sy, sc = self.to_screen(t, x, y)
            for r, v in rings:
                md.ellipse((sx - r * sc, sy - r * sc, sx + r * sc, sy + r * sc), fill=int(255 * a * v))
        glow(LAMP_X, PERCH_Y + 45, ((230, 0.6), (140, 0.25)))           # the street lamp
        glow(108.0, 460.0, ((110, 0.55), (70, 0.2)))                     # his window (the tree)
        covered = marks["cover"] is not None and t >= marks["cover"]
        if marks["lights_on"] is not None and t >= marks["lights_on"] and not covered:
            for x, y in LIGHTS:
                glow(x, y + 4, ((46, 0.55), (22, 0.15)))
        out.paste(Image.composite(Image.new("RGB", (W, H), NIGHT), out, mask))

    def card(self, out, t):
        """A Christmas card: a white border round the shot, and the words."""
        for t0, t1 in marks["card"]:
            if t0 <= t < t1:
                k = smooth01((t - t0) / 0.35) * (1 - smooth01((t - t1 + 0.35) / 0.35))
                d = ImageDraw.Draw(out)
                W, H = out.size
                b = int(40 * k * W / 1280)
                if b < 2:
                    return
                d.rectangle((0, 0, W, b), fill=(252, 250, 242))
                d.rectangle((0, H - b * 3, W, H), fill=(252, 250, 242))
                d.rectangle((0, 0, b, H), fill=(252, 250, 242))
                d.rectangle((W - b, 0, W, H), fill=(252, 250, 242))
                d.rectangle((b, b, W - b, H - b * 3), outline=(200, 40, 44), width=max(2, b // 8))
                if k > 0.7:
                    d.text((W / 2, H - b * 1.5), "MERRY CHRISTMAS!", font=self.font_card, fill=(200, 40, 44),
                           anchor="mm")

    def lid_insert(self, d, kind):
        """Close-up: the tin's lid (or its bottom) - OPEN OTHER END."""
        W, H = T.OUT_W, T.OUT_H
        s = W / 1280.0
        d.rectangle((0, 0, W, H), fill=(60, 66, 90))
        cx, cy, r = W / 2, H / 2, 290 * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(150, 154, 164))
        d.ellipse((cx - r * 0.88, cy - r * 0.88, cx + r * 0.88, cy + r * 0.88),
                  fill=(178, 182, 192) if kind == "lid" else (140, 144, 154))
        d.text((cx, cy - 70 * s), "OPEN", font=self.font_lid, fill=(40, 40, 48), anchor="mm")
        d.text((cx, cy + 20 * s), "OTHER END", font=self.font_lid, fill=(40, 40, 48), anchor="mm")
        ay = cy + 140 * s
        if kind == "lid":
            d.polygon([(cx - 34 * s, ay - 24 * s), (cx + 34 * s, ay - 24 * s), (cx, ay + 34 * s)], fill=(200, 40, 44))
        else:
            d.polygon([(cx - 34 * s, ay + 24 * s), (cx + 34 * s, ay + 24 * s), (cx, ay - 34 * s)], fill=(200, 40, 44))

    def overlay(self, out, t):
        self.darkness(out, t)
        d = ImageDraw.Draw(out)
        self.snow.draw(d, t)
        self.card(out, t)
        for i0, i1, kind in marks["inserts"]:
            if i0 <= t < i1 and kind in ("lid", "bottom"):
                self.lid_insert(d, kind)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "Painting the Fence", (t - INTRO) / 0.5)
        if t >= END:
            T.title_card(out, "MR. BOWLY", "See you on Chuckle Street!", (t - END) / 0.5)

    def ident(self, d, t):
        W, H = T.OUT_W, T.OUT_H
        d.rectangle((0, 0, W, H), fill=(255, 205, 70))
        for k in range(12):
            a0 = k * math.pi / 6 + t * 0.25
            d.polygon([(W / 2, H + 40), (W / 2 + 1600 * math.cos(a0), H + 40 - 1600 * math.sin(a0)),
                       (W / 2 + 1600 * math.cos(a0 + 0.26), H + 40 - 1600 * math.sin(a0 + 0.26))],
                      fill=(255, 214, 96))
        drop = -420 * (1 - ease(t / 0.7, "back"))
        d.rectangle((W / 2 - 11, 380 + drop, W / 2 + 11, 600), fill=(80, 86, 100))
        d.rounded_rectangle((W / 2 - 380, 230 + drop, W / 2 + 380, 400 + drop), radius=26, fill=(46, 130, 92))
        d.rounded_rectangle((W / 2 - 364, 246 + drop, W / 2 + 364, 384 + drop), radius=18, outline=(255, 255, 255),
                            width=6)
        d.text((W / 2, 315 + drop), "CHUCKLE STREET", font=self.font_big, fill=(255, 255, 255), anchor="mm")
        d.rectangle((0, 600, W, H), fill=(120, 170, 90))
        if t > 0.9:
            d.text((W / 2, 655), "a street full of stories", font=self.font_mid, fill=(255, 255, 255), anchor="mm")


if __name__ == "__main__":
    if "--beats" in sys.argv:
        for k, v in sorted(beats.items(), key=lambda kv: kv[1]):
            print(f"{v:7.1f}s  {k}")
        print(f"{TOTAL:7.1f}s  total ({TOTAL / 60:.2f} min)")
        sys.exit(0)
    ep.main(Scene, NAME, OUT, length=TOTAL)
