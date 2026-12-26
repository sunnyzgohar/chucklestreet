"""Chuckle Street - MR. BOWLY  S01E09  "Moving Day"
Boxing Day. A cup of tea on the old sofa - and a spring comes up through the seat: BOING (it never got over the
trampoline in The Lightbulb). The paper: BOXING DAY SALE - SOFAS HALF PRICE - FREE DELIVERY TODAY.
Goal (first 20 s): a new sofa. Out goes the old one (end first: easy - through the living room door, the front door
and the gate, onto the pavement for the bin men; its spring says goodbye). Meanwhile Pidge's chick has its first
flying lesson (plop, into the snow). Then the van: SOFA SALE - and over the fence comes his new sofa: a HUGE corner
sofa (an L).
Up the path: it won't budge (his feet spin in the snow), then it does - he lands face first in it, and it's SO
comfy (Zzz - until Pidge pecks him awake); he tries to lift it (crick: his back); Biscuit carries it like a trolley
(the wrong way first - a whistle - then up to the door, until he sees a pigeon: on Bowly's foot); the tape measure
(the door: small; the sofa: big; the tape: snaps back on his nose; hooked on the door it shuts the door - and yanks
him face first into it). At the door: straight on (BONK), end first (the corner still sticks out: BONK), the
window? (even smaller), up on its end (BONK - and over on top of him); a pivot... and a pivot... PIVOT (round and
round - and him with it); wedged in the doorway (he climbs over it, inside, and pushes: out it pops, into the snow);
the legs off (still no; lesson two: onto Mum's head); butter on the door frame (his hands slip: HE shoots in through
the door, the sofa slides all the way back); a think - and Biscuit, with one of the legs: too tall for the gap under
the fence, so he chews it in two. The saw. Two pieces: the corner, end first - fits; the long part - fits.
Inside: the two halves together; sit - they slide apart (the splits, the floor). Sticky tape from the drawer. It
holds. Tea (stone cold, since this morning - oh well).
Topper: a horn outside - the van again: BUY ONE GET ONE FREE. Over the fence comes another one - THUMP - and the
chick, startled, FLIES (all the way to it). He faints - the tea flies back to the side table - and the tape gives.
Attention to detail (owner's rule): the doors really open and shut, every prop comes from somewhere we saw (the tea
and the paper from the kitchen, the tape measure from his pocket, the screwdriver and the saw from the house, the
sticky tape from the drawer), nobody teleports, and what is left somewhere stays there (the old sofa on the
pavement, the legs in the snow, the fluff, the mug on the side table). The fence is still red from Painting the
Fence (and the lamp post a candy cane, the tin lid still on top of it).
    python s01e09_moving_day.py              full render -> out/s01e09/S01E09_Moving_Day.mp4
    python s01e09_moving_day.py --beats      beat sheet
    python s01e09_moving_day.py --camera     framing check
    python s01e09_moving_day.py --stills 9,42.5 [--sheet]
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
OUT = ROOT / "out" / "s01e09"
NAME = "S01E09_Moving_Day"

BASE = S.BASE
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")           # his front door: x 232-328 (96 wide), 306 tall
LIVING_DOOR = S.Door(*S.LIVING["door"], wall=S.WALL)       # the living room door: x 60-156
LAMP_X, PERCH_Y = float(S.LAMP_X), float(S.PERCH_Y)
GATE_X = float(S.GATE_X)                                   # 1385
FX = 1236.0                                                # Biscuit's way under the fence (E3)
SEAT_Y = float(S.LIVING["seat_y"])                         # 590
SEAT_LOW = SEAT_Y + 52.0                                   # (a sofa with its legs off sits 52 lower)
TABLE_HOME = 1070.0                                        # the side table (the drawer): along by the window today -
TABLE_TOP = float(BASE - 120)                              #  room for the new sofa
WX0, WY0, WX1, WY1 = S.LIVING["window"]
SILL_IN = (WX1 - 60.0, WY1 - 6.0)                          # Pidge, on the living room window sill (outside)
CHICK_IN = (WX1 - 104.0, WY1 - 4.0)
CHICK_LAMP = (LAMP_X + 30.0, PERCH_Y)
OLD_X = 600.0                                              # the old sofa, where it always stood
NEW_LAND = 1120.0                                          # where the new one lands, over the fence
GAP = 112.0                                                # his feet -> the end of a sofa he's pushing (hands on it)
CURB_X = 1470.0                                            # the old sofa, out on the pavement for the bin men
LONG_HOME, CHAISE_HOME = 580.0, 265.0                      # the new sofa's two halves, in the living room (190-820)
SOFA_H = 260.0                                             # back top to the floor (legs 60)
OLD_COL, NEW_COL = (80, 120, 170), (76, 150, 112)
RED = (210, 38, 42)
SNOWY = (247, 249, 253)
WOOD = (140, 98, 62)
DIMS = {"old": (460.0, 0.0, 100.0), "new": (480.0, 150.0, 250.0), "long": (480.0, 0.0, 100.0),
        "chaise": (0.0, 150.0, 100.0)}                     # front: long part, chaise (on the left); end-on width


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ the sofas
def sofa_shape(p, kind, x, y, yaw=0.0, k=1.0, legs=1, spring=0, taped=0, col=None):
    """A sofa ((x, y) = the middle of its bottom), turned by `yaw` (0 front on, 90 end on), k = depth scale.
    'new' is an L: a corner sofa, its chaise on the left."""
    Lf, Cf, Ee = DIMS[kind]
    c, s_ = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
    W = ((Lf + Cf) * c + Ee * s_) * k
    col = col or (OLD_COL if kind == "old" else NEW_COL)
    dark = tuple(int(v * 0.86) for v in col)
    side = tuple(int(v * 0.74) for v in col)
    H = SOFA_H * k
    lift = 0.0 if legs else 52.0 * k
    x0, x1 = x - W / 2, x + W / 2
    yb = y + lift                                                       # (no legs: it sits lower)
    chaise = (Cf * c * k) if kind in ("new", "chaise") else 0.0
    back0 = x0 + (chaise if kind != "chaise" else W)                    # (the chaise has no back)
    body = col if c >= s_ else side
    if kind != "chaise":
        p.rect((back0 + 4 * k, yb - H, x1 - 4 * k, yb - 120 * k), body, r=int(22 * k), w=0)   # back
    p.rect((x0, yb - 128 * k, x1, yb - 60 * k), dark, r=int(14 * k), w=0)                    # seat
    if chaise > 8:
        p.rect((x0, yb - 140 * k, x0 + chaise, yb - 60 * k), body, r=int(14 * k), w=0)       # the chaise
    if c > 0.55 and kind != "chaise":
        for ax in (back0 - 6 * k, x1 - 32 * k):                                              # arms
            p.rect((ax, yb - 168 * k, ax + 38 * k, yb - 60 * k), side, r=int(14 * k), w=0)
        n = 2 if kind in ("old", "long") or Lf < 470 else 3
        for i in range(n):                                                                   # cushions
            cx = back0 + (x1 - back0) * (i + 1) / (n + 1)
            p.rect((cx - 52 * k * c, yb - H + 22 * k, cx + 52 * k * c, yb - 132 * k), (238, 198, 90), r=int(16 * k), w=0)
    if legs:
        for lx in (x0 + 10 * k, x1 - 24 * k) + ((x0 + chaise - 8 * k,) if chaise > 40 else ()):
            p.rect((lx, yb - 60 * k, lx + 14 * k, yb), (90, 64, 46), r=3, w=0)
    if spring:                                                           # (the spring, up through the seat)
        sx = x + 80 * k * c
        pts = [(sx + 10 * k * math.sin(j * 1.6), yb - 128 * k - j * 7 * k) for j in range(9)]
        p.line(pts, w=max(2, int(4 * k)), fill=(150, 150, 160))
    if taped and kind in ("new", "chaise"):                              # (the join, taped up - on the corner half's
        jx = x0 + chaise if kind == "new" else x1                         #  end; taped=2: torn, hanging off it)
        for jy in (136, 110, 84):
            if taped == 1:
                p.rect((jx - 16 * k, yb - jy * k, jx + 16 * k, yb - (jy - 12) * k), (214, 212, 196), r=2, w=0)
            else:
                p.poly([(jx - 14 * k, yb - jy * k), (jx, yb - jy * k), (jx - 4 * k, yb - (jy - 22) * k),
                        (jx - 12 * k, yb - (jy - 18) * k)], (214, 212, 196), w=0)
    return W


def draw_sofa(p, s, face, t, blink=0.0):
    if not s["visible"] or s["loc"] != scene_loc[0]:
        return
    x, y = s["x"], s["y"]
    if abs(s["tilt"]) > 0.01:
        Lf, Cf, Ee = DIMS[s["kind"]]
        c, s_ = abs(math.cos(math.radians(s["yaw"]))), abs(math.sin(math.radians(s["yaw"])))
        W = ((Lf + Cf) * c + Ee * s_) * s["k"]
        px = x + W / 2 * s["pivot"]
        p.rotate(px, y, s["tilt"])
    sofa_shape(p, s["kind"], x, y, s["yaw"], s["k"], s["legs"], s["spring"], s["taped"])
    p.rotate(0, 0, 0)


SOFA = dict(x=0.0, y=float(BASE), yaw=0.0, tilt=0.0, pivot=1, k=1.0, legs=1, spring=0, taped=0, visible=1,
            loc="living", kind="old")


# ------------------------------------------------------------------ small props
def _tape_measure(p, x, y, fc, t):
    p.rect((x - 12, y - 12, x + 12, y + 12), (240, 200, 50), r=4, w=0)
    p.ell((x - 5, y - 5, x + 5, y + 5), (60, 60, 66), w=0)


def _screwdriver(p, x, y, fc, t):
    p.rect((x - 5, y - 4, x + 5, y + 14), (214, 60, 60), r=3, w=0)
    p.line([(x, y - 4), (x + 22 * fc, y - 26)], w=3, fill=(170, 172, 180))


def _saw(p, x, y, fc, t):
    """A handsaw, teeth down, blade out in front."""
    p.rect((x - 10, y - 10, x + 10, y + 10), (150, 100, 60), r=4, w=0)
    a, b = sorted((x + 8 * fc, x + 96 * fc))
    p.poly([(a, y - 8), (b, y - 2 if fc > 0 else y - 8), (b, y + 8 if fc > 0 else y + 2), (a, y + 10)],
           (190, 194, 204), w=0)


def _sticky(p, x, y, fc, t):
    p.ell((x - 12, y - 12, x + 12, y + 12), (220, 220, 210), w=0)
    p.ell((x - 5, y - 5, x + 5, y + 5), (150, 110, 70), w=0)


def _leg(p, x, y, fc, t):
    p.rect((x - 7, y - 30, x + 7, y + 30), (90, 64, 46), r=3, w=0)


def _sofa_fly(kind):
    def draw(p, x, y, fc, t):
        sofa_shape(p, kind, x, y)
    return draw


for _name, _fn in (("tape_measure", _tape_measure), ("screwdriver", _screwdriver), ("saw", _saw),
                   ("sticky", _sticky), ("leg", _leg), ("sofa_new_fly", _sofa_fly("new")),
                   ("sofa_long_fly", _sofa_fly("long"))):
    R.PROPS[_name] = _fn


def draw_chick(p, x, y, t, laugh=False, flap=False, tumble=0.0):
    """Pidge's chick (hatched in Hat Thief), still wearing half of its eggshell like a little bowler.
    flap: stubby wings going like mad (learning to fly); tumble: degrees (falling)."""
    if abs(tumble) > 0.5:
        p.rotate(x, y - 18, tumble)
    bob = -7 * abs(math.sin(t * 14)) if laugh else -2 * abs(math.sin(t * 3))
    by = y - 14 + bob
    if flap:
        a = math.sin(t * 38.0)
        for sd in (-1, 1):
            wx, wy = x + sd * 12, by - 2
            p.poly([(wx, wy - 6), (wx + sd * 17, wy - 10 - 11 * a), (wx + sd * 5, wy + 6)], (250, 200, 60), w=0)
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
    if abs(tumble) > 0.5:
        p.rotate(0, 0, 0)


def _chick_carried(p, x, y, fc, t):
    """Pidge carrying her chick home in her beak, by its eggshell (its little wings still going)."""
    draw_chick(p, x, y + 44, t, flap=True)


def _butter(p, x, y, fc, t):
    p.rect((x - 15, y - 12, x + 15, y + 12), (250, 250, 240), r=4, w=0)
    p.rect((x - 17, y - 16, x + 17, y - 9), (232, 196, 60), r=3, w=0)
    p.rect((x - 10, y - 4, x + 10, y + 4), (250, 214, 80), r=2, w=0)


def _leg_up(p, x, y, fc, t):
    """A sofa leg - a stick! - held across Biscuit's mouth (too tall for the gap under the fence)."""
    p.rect((x - 6, y - 58, x + 6, y + 10), (90, 64, 46), r=3, w=0)


def _leg_half(p, x, y, fc, t):
    p.rect((x - 6, y - 22, x + 6, y + 10), (90, 64, 46), r=3, w=0)
    p.line([(x - 6, y - 22), (x - 2, y - 27), (x + 2, y - 21), (x + 6, y - 26)], w=2, fill=(214, 182, 130))


for _name, _fn in (("chick", _chick_carried), ("butter", _butter), ("leg_up", _leg_up), ("leg_half", _leg_half)):
    R.PROPS[_name] = _fn

BISCUIT_CLIP = FX + 8.0                                    # (under the fence at its first picket: nothing of him - nor
                                                           #  of what he's carrying - shows past it)


def draw_biscuit_clipped(p, s, face, t, blink=0.0):
    if not s["visible"]:
        return
    tmp = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    R.draw_biscuit(T.Pen(tmp), s, face, t, blink)
    cut = min(tmp.width, int(p.P(BISCUIT_CLIP, 0.0)[0]))
    if cut > 0:
        p.img.alpha_composite(tmp.crop((0, 0, cut, tmp.height)), (0, 0))


# ------------------------------------------------------------------ cast
ep = Episode("MOVING DAY")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=LIVING_DOOR.cx, y=float(BASE), visible=0, hat="cosy",
                 facing=1)
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=SILL_IN[0], y=SILL_IN[1], facing=-1, visible=1, robin=1)
biscuit = ep.actor("biscuit", draw_biscuit_clipped, R.BISCUIT_DEFAULT, x=FX + 46.0, y=float(BASE), visible=0,
                   length=240.0, facing=-1)
old = ep.actor("old", draw_sofa, SOFA, is_prop=True, x=OLD_X, kind="old", loc="living")
new = ep.actor("new", draw_sofa, SOFA, is_prop=True, x=NEW_LAND, kind="new", loc="home", visible=0)
long_ = ep.actor("long", draw_sofa, SOFA, is_prop=True, kind="long", loc="home", visible=0)
chaise = ep.actor("chaise", draw_sofa, SOFA, is_prop=True, kind="chaise", loc="home", visible=0)
scene_loc = ["living"]

silences, waltzes, galops = [], [], []
beats = {}
marks = dict(loc=[], sprays=[], flyers=[], inserts=[], chick=[(0.0, "window")], chick_laugh=[], van=[],
             curb=None, zzz=None, tape=[], legs_snow=None, fluff=None, mug_on=[], paper_sofa=None, gone=[],
             saw_snow=None, second=None, chick_moves=[], curb_boing=None, butter_frame=None, leg_taken=None)


def loc(t, w):
    marks["loc"].append((t, w))


def where(t):
    w = "living"
    for tt, ww in marks["loc"]:
        if t >= tt:
            w = ww
    return w


def spray(t, dur, x, y, vx, vy, n=14, size=9, seed=1, grav=900.0, col=SNOWY):
    marks["sprays"].append((t, dur, x, y, vx, vy, n, size, seed, grav, col, where(t)))


def fly(t0, dur, p0, p1, prop, h=-120.0, spin=0.0):
    marks["flyers"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, spin, prop, where(t0)))
    return t0 + dur


def state_at(lst, t, default=None):
    v = default
    for tt, *rest in lst:
        if t >= tt:
            v = rest[0] if len(rest) == 1 else rest
    return v


def chick_at(t, place):
    marks["chick"].append((t, place))


def chick_laughs(t, dur=1.6):
    marks["chick_laugh"].append((t, t + dur))


def chick_move(t0, dur, p0, p1, kind, h=0.0):
    """The chick on the move: kind flap (wings going, on the spot) | fall (tumbling) | fly (a real little flight).
    Afterwards it stays at p1."""
    marks["chick_moves"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, kind))
    chick_at(t0 + dur, (p1[0], p1[1]))
    return t0 + dur


# ------------------------------------------------------------------ camera
def follow(t, cut=False, ease_s=0.7, zoom=1.25, cy=450.0, dx=60.0):
    ep.shot(t, "follow", cut=cut, ease=ease_s, actor=bowly, zoom=zoom, cy=cy, dx=dx)


def wide(t, cut=True, cx=800.0, cy=450.0, zoom=1.0, ease_s=0.7):
    ep.shot(t, "hold", cut=cut, ease=ease_s, cx=cx, cy=cy, zoom=zoom)


def react(t, who, dur, zoom=1.9, dy=-70.0, back=None):
    ep.shot(t, "on", cut=True, actor=who, dy=dy, zoom=zoom)
    (back or (lambda tt: follow(tt, cut=True)))(t + dur)


def room_wide(tt, cut=True):
    wide(tt, cut=cut, cx=800.0, cy=450.0, zoom=1.0)


def door_shot(tt, cut=True, ease_s=0.7):
    """The front of his house: the door, the path (the sofa's battlefield)."""
    wide(tt, cut=cut, cx=560.0, cy=470.0, zoom=1.25, ease_s=ease_s)


def door_tall(tt, cut=False, ease_s=1.0):
    """The door and the path, with room above it (a sofa up on its end is 630 tall)."""
    wide(tt, cut=cut, cx=680.0, cy=430.0, zoom=1.05, ease_s=ease_s)


def push_shot(tt, cut=False, ease_s=1.2):
    """The garden by the fence: where the new sofa landed."""
    wide(tt, cut=cut, cx=930.0, cy=450.0, zoom=1.2, ease_s=ease_s)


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


def trot(b, to_x, speed=170.0):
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
    for qx, qy, deg in reversed(rots):
        a = math.radians(deg)
        ddx, ddy = px - qx, py - qy
        px, py = qx + ddx * math.cos(a) - ddy * math.sin(a), qy + ddx * math.sin(a) + ddy * math.cos(a)
    return px, py, 0.0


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


def heave(a, n=3, note=0.35):
    """Push... push... PUSH (nothing moves)."""
    for k in range(n):
        ep.cue(a.t, C.creak(0.4), note)
        a.face(**F(A.DETERMINED, eye=1.3, smile=-0.5)).pose(0.35, "inout", lean=10.0, sy=0.97)   # (into it)
        a.pose(0.25, "inout", lean=0.0, sy=1.0)
    return a


def bonk(t, amp=10):
    ep.cue(t, C.bonk(), 0.65)
    ep.cue(t + 0.03, "dry-thud.wav", 0.5)
    ep.shake(t, amp, 0.3)


# ================================================================== ACT 0 - the spring
INTRO, TITLE_END = 3.4, 6.6
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
room_wide(0.0)
loc(0.0, "living")
ROOM = 7.0
beats["Boxing Day: tea on the old sofa"] = ROOM
A.come_out(ep, bowly, LIVING_DOOR, t=ROOM, prop="mug", arms="hold", tuck="newspaper")
bowly.face(**F(A.BLISS, smile=0.6)).wait(0.2)
hold_walk(bowly, OLD_X + 60.0, speed=150, arms="hold")
bowly.set(facing=1)
SIT = bowly.t
ep.cue(SIT, C.boing(0.25, 260), 0.3)
bowly.arc(0.4, OLD_X + 60.0, SEAT_Y - 2.0, -30, legs="sit")         # (down onto the sofa...)
bowly.face(**F(A.BLISS, smile=0.8)).pose(0.3, arms="sip")
ep.cue(bowly.t, C.boop(300, 240, 0.25), 0.3)
bowly.wait(0.5).face(**F(A.BLISS, smile=1.0, lid_l=1.0, lid_r=1.0)).wait(0.7)   # (aaah. Bliss.)
SPRING = beats["...BOING: a spring"] = bowly.t + 0.1
later(old, SPRING).set(spring=1)                                    # (up through the seat comes a spring -)
ep.cue(SPRING, C.boing(0.7, 160), 0.7)
ep.cue(SPRING, C.slide_whistle(400, 1300, 0.4, vibrato=False), 0.35)
mx_, my_ = hand(bowly.state_at(SPRING), SPRING)
later(bowly, SPRING).set(prop="").face(**F(A.ALARM, eye=1.4))
bowly.arc(0.75, OLD_X + 90.0, float(BASE), -240, legs="stand", arms="up")   # (- BOING: up he goes, down on his feet)
ep.cue(bowly.t, "dry-thud.wav", 0.4)
bowly.pose(0.2, "out", arms="down")
fly(SPRING, 0.8, (mx_, my_), (TABLE_HOME + 24.0, TABLE_TOP - 4.0), "mug", h=-260, spin=360)
MUG_DOWN = SPRING + 0.8                                             # (the tea goes flying - and lands on the side
ep.cue(MUG_DOWN, "tap.wav", 0.4)                                    #  table. Upright. Not a drop spilt.)
react(SPRING + 0.9, bowly, 1.4, zoom=1.8, dy=-150.0, back=room_wide)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55, ly=6)).wait(1.0)   # (the spring. Thank you, trampoline.)
ep.cue(bowly.t - 0.6, C.sad_trombone(), 0.25)
NEWS = beats["...BOXING DAY SALE"] = bowly.t + 0.2
bowly.set(tuck="", prop="newspaper", arms="hold")                   # (the morning paper:)
ep.cue(NEWS, "paper-shuffle.wav", 0.4)
marks["inserts"].append((NEWS + 0.3, NEWS + 2.8, "sale"))
ep.cue(NEWS + 0.4, "bell-ding.wav", 0.4)
bowly.wait(2.9).face(**F(A.CONTENT, lx=-8, ly=8)).wait(0.6)         # (...a look at the sofa...)
bowly.set(idea=1).face(**F(A.SMUG)).wait(0.7).set(idea=0)          # (...a NEW one.)
ep.cue(bowly.t - 0.6, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
hold_walk(bowly, TABLE_HOME - 95.0, speed=150, arms="hold")         # (the paper, onto the side table - by the tea)
bowly.set(facing=1).pose(0.3, arms="reach")
marks["paper_sofa"] = bowly.t
ep.cue(bowly.t, "paper-shuffle.wav", 0.3)
bowly.set(prop="").pose(0.2, arms="down")

# ================================================================== ACT 1 - the old sofa out (easy)
OUT1 = beats["out goes the old one (end first: easy)"] = bowly.t + 0.2
bowly.walk(OLD_X + 230.0 + GAP, speed=140)                          # (to the end of it...)
bowly.set(facing=-1, arms="push")
later(old, bowly.t)
heave(bowly, 1)
d_ = 1.6
PUSH1 = bowly.t
OLD_DOOR = LIVING_DOOR.cx + 250.0                                   # (its end, just short of the door frame)
later(old, PUSH1).pose(d_, "inout", x=OLD_DOOR)                     # (...a shove: it slides to the door...)
bowly.pose(d_, "inout", x=OLD_DOOR + 230.0 + GAP, legs="walk", phase=bowly.st["phase"] + 16.0, arms="push")
bowly.set(legs="stand", phase=0.0)
ep.cue(PUSH1, C.scrape(d_), 0.4)
PIV1 = bowly.t
OLD_PIV = LIVING_DOOR.cx + 120.0                                    # (end on, just short of the doorway)
old.pose(0.6, "inout", yaw=90.0, x=OLD_PIV)                         # (...a little pivot, end on...)
ep.cue(PIV1, C.squeak(), 0.3)
LIVING_DOOR.set(PIV1, 1.0, 0.4)
ep.cue(PIV1, C.creak(0.4), 0.35)
bowly.walk(OLD_PIV + 50.0 + GAP, speed=200, arms="push")
bowly.set(facing=-1, arms="push")
bowly.pose(0.2, "out", lean=10.0).pose(0.3, lean=0.0, arms="down")   # (...one last shove - and it slides on in)
later(old, bowly.t - 0.3).pose(0.5, "out", x=LIVING_DOOR.cx)
IN1 = old.t                                                         # (he stays back: whoever is in a doorway hides
LIVING_DOOR.inside.append([IN1, IN1 + 0.9])                         #  everything near it)
old.pose(0.6, "inout", k=0.8, y=float(BASE - 16)).set(visible=0)    # (...and through the door it goes. Easy.)
ep.cue(IN1, "whoosh-soft.wav", 0.35)
LIVING_DOOR.set(IN1 + 0.7, 0.0, 0.4)
later(bowly, IN1).face(**F(A.SMUG)).wait(0.6)
A.go_in(ep, bowly, LIVING_DOOR, speed=160)
OUTSIDE = bowly.t + 0.2
loc(OUTSIDE, "home")
garden_wide(OUTSIDE)
later(pidge, OUTSIDE).set(x=LAMP_X, y=PERCH_Y, facing=-1)            # (outside: Pidge and the chick on the lamp)
chick_at(OUTSIDE, "lamp")
HOME_DOOR.set(OUTSIDE + 0.2, 1.0, 0.45)
ep.cue(OUTSIDE + 0.2, C.creak(0.45), 0.4)
HOME_DOOR.inside.append([OUTSIDE + 0.3, OUTSIDE + 0.75])            # (in the doorway: end on, it fits the opening)
later(old, OUTSIDE + 0.3).set(visible=1, loc="home", x=HOME_DOOR.cx, y=float(BASE - 14), k=0.82, yaw=90.0)
old.pose(0.45, "inout", y=float(BASE), k=1.0)                       # (out of the front door, end first...)
old.pose(0.6, "inout", x=HOME_DOOR.cx + 180.0)                      # (...a good shove from inside: out it slides...)
old.pose(0.5, "inout", yaw=0.0, x=HOME_DOOR.cx + 470.0)             # (...and round, onto the path)
ep.cue(OUTSIDE + 0.75, C.scrape(1.1), 0.35)
A.come_out(ep, bowly, HOME_DOOR, t=OUTSIDE + 1.95, facing=1)
follow(bowly.t, cut=False, zoom=1.15, ease_s=1.0)
bowly.walk(HOME_DOOR.cx + 470.0 - 230.0 - GAP, speed=150)
bowly.set(facing=1, arms="push")
GATE1 = later(bowly, old.t).t
d_ = 3.4
later(old, GATE1).pose(d_, "inout", x=GATE_X - 260.0)               # (down the path to the gate...)
bowly.pose(d_, "inout", x=GATE_X - 260.0 - 230.0 - GAP, legs="walk", phase=bowly.st["phase"] + 30.0, arms="push")
bowly.set(legs="stand", phase=0.0)
ep.cue(GATE1, C.scrape(d_), 0.35)
old.pose(0.5, "inout", yaw=90.0, x=GATE_X - 120.0)                  # (...a pivot, end on...)
ep.cue(bowly.t, C.squeak(), 0.3)
bowly.walk(GATE_X - 120.0 - 50.0 - GAP, speed=160, arms="push")
bowly.set(facing=1, arms="push")
CURB = bowly.t
later(old, CURB).pose(0.6, "inout", x=GATE_X).set(visible=0)        # (...into the gateway - and through it, behind
marks["curb"] = (CURB + 0.6, CURB + 1.5)                            #  the fence: onto the pavement, for the bin men)
bowly.pose(0.6, "inout", x=GATE_X - 50.0 - GAP, legs="walk", phase=bowly.st["phase"] + 6.0, arms="push")
bowly.set(legs="stand", phase=0.0)
ep.cue(CURB + 0.3, C.scrape(1.0), 0.35)
bowly.pose(0.3, arms="down").face(**F(A.SMUG)).wait(0.3)
for k in range(2):                                                  # (dusting off his hands: done)
    ep.cue(bowly.t, "tap.wav", 0.3)
    bowly.pose(0.12, arms="hold").pose(0.12, arms="down")
A.smug_to_camera(ep, bowly, 0.6)
FAREWELL = bowly.t + 0.3                                            # (from the pavement, one last BOING: the spring
marks["curb_boing"] = FAREWELL                                      #  says goodbye)
ep.cue(FAREWELL, C.boing(0.5, 180), 0.55)
later(bowly, FAREWELL + 0.25).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5, lx=8)).wait(1.1)
garden_wide(bowly.t + 0.2, cut=False)
bowly.walk(700.0, speed=150)                                        # (back up the path...)
# ---- meanwhile, on the lamp post: the chick's flying lesson
LESSON1 = beats["the chick's flying lesson (plop)"] = bowly.t - 0.6
ep.shot(LESSON1, "hold", cut=True, cx=LAMP_X, cy=440.0, zoom=2.1)
SNOW1 = (LAMP_X + 70.0, float(BASE))
t_ = chick_move(LESSON1 + 0.4, 1.0, CHICK_LAMP, CHICK_LAMP, "flap")        # (flap flap flap flap...)
ep.cue(LESSON1 + 0.4, C.tweet(3), 0.35)
t_ = chick_move(t_ + 0.1, 0.75, CHICK_LAMP, SNOW1, "fall", h=-40.0)      # (...and off. Down. PLOP.)
ep.shot(t_ - 0.3, "hold", cut=True, cx=LAMP_X, cy=560.0, zoom=2.1)
ep.cue(t_ - 0.7, C.slide_whistle(1500, 500, 0.65, vibrato=False), 0.35)
ep.cue(t_, C.poof(), 0.45)
spray(t_, 0.6, SNOW1[0], SNOW1[1] - 6, (-130, 130), (-200, -60), n=10, size=6, seed=41)
later(pidge, t_ + 1.1)                                              # (a moment: one small chick, in a lot of snow)
A.pidge_fly(ep, pidge, SNOW1[0] - 70.0, float(BASE), 0.7, -40)      # (Mum, to the rescue...)
pidge.set(facing=1).wait(0.3).pose(0.15, "in", peck=1.0)
chick_at(pidge.t, "hidden")
pidge.set(carry="chick").pose(0.15, "out", peck=0.0)                # (...by the eggshell...)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.0, -70)                   # (...and home)
pidge.set(carry="", facing=-1)
chick_at(pidge.t, "lamp")
ep.cue(pidge.t, C.coo(2), 0.35)
garden_wide(pidge.t + 0.6)
later(bowly, pidge.t + 0.4)

# ================================================================== ACT 2 - the van: SOFA SALE (over the fence)
VAN = beats["the van: SOFA SALE"] = bowly.t
ep.cue(VAN, C.honk(), 0.6)                                          # (- BEEP BEEP)
ep.cue(VAN + 0.4, C.honk(), 0.6)
bowly.set(facing=1).face(**F(A.CONTENT, lx=8)).wait(0.4)            # (round he turns: a van)
STOP = VAN + 2.4
marks["van"].append((VAN, STOP, STOP + 3.6, "SOFA SALE"))
garden_wide(VAN + 0.6, cut=False)
THROW = STOP + 1.0
ep.cue(THROW, C.slide_whistle(400, 1200, 0.6, vibrato=False), 0.4)
fly(THROW, 1.1, (GATE_X + 100.0, float(BASE - 420)), (NEW_LAND, float(BASE)), "sofa_new_fly", h=-200, spin=0)
LAND = THROW + 1.1                                                  # (up off the back of the van, over the fence...)
later(new, LAND).set(visible=1, x=NEW_LAND)                         # (...THUMP: a HUGE corner sofa)
bonk(LAND, 12)
spray(LAND, 0.8, NEW_LAND, float(BASE - 10), (-300, 300), (-260, -80), n=16, size=10, seed=5)
later(bowly, LAND - 0.6).face(**F(A.ALARM, eye=1.4, lx=8)).wait(1.0)
react(LAND + 0.4, bowly, 1.5, zoom=1.8, dy=-150.0, back=garden_wide)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.8)
later(bowly, LAND + 2.0).face(**F(A.CONTENT, lx=10, smile=0.4))     # (off goes the van: a polite tip of the
A.tip_hat(ep, bowly)                                                #  tea cosy - thank you)
bowly.wait(0.3)
GOAL = beats["...and in it goes (?)"] = bowly.t
bowly.face(**F(A.CONTENT, lx=-8)).wait(0.6).face(**F(A.CONTENT, lx=8)).wait(0.6)   # (the door... the sofa...)
bowly.face(**F(A.DETERMINED)).wait(0.3)

# ================================================================== ACT 3 - up the path
PULL = beats["pull it, then (his hands slip)"] = bowly.t + 0.1
wide(PULL, cut=False, cx=760.0, cy=470.0, zoom=1.35, ease_s=0.9)
bowly.walk(NEW_LAND - 315.0 - GAP, speed=60)                        # (his hands on its near end...)
bowly.set(facing=1, arms="push")
heave(bowly, 2)                                                     # (...pull... PULL...)
ep.cue(bowly.t, C.slide_whistle(400, 1000, 0.7), 0.3)
bowly.face(**F(A.DETERMINED, eye=1.4, smile=-0.6)).pose(0.7, "linear", legs="walk", lean=-12.0,
                                                          phase=bowly.st["phase"] - 26.0)   # (his feet, going nowhere)
spray(bowly.t - 0.7, 0.7, bowly.st["x"] - 30.0, float(BASE - 4), (-220, -40), (-200, -60), n=10, size=7, seed=9)
SLIPH = bowly.t                                                     # (...his hands slip off it -)
ep.cue(SLIPH, C.boing(0.3, 300), 0.4)
bowly.set(legs="stand", phase=0.0).face(**F(A.ALARM, eye=1.4))
bowly.arc(0.5, bowly.st["x"] - 90.0, float(BASE), -50, legs="sit", arms="up", lean=0.0)
ep.cue(bowly.t, C.thwump(), 0.5)                                    # (- THUMP: onto his bottom, in the snow)
spray(bowly.t, 0.6, bowly.st["x"], float(BASE - 8), (-160, 160), (-200, -60), n=10, size=8, seed=10)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)
A.stand_up(ep, bowly)
PUSH = beats["it won't budge (his feet spin)"] = bowly.t
right_end = NEW_LAND + (DIMS["new"][0] + DIMS["new"][1]) / 2
push_shot(PUSH + 0.3)
bowly.walk(right_end + GAP, speed=230)                              # (round to the far end of it, rolling his sleeves)
bowly.set(facing=-1, arms="push")
heave(bowly, 3)
SPIN = bowly.t                                                      # (harder: his feet spin in the snow)
ep.cue(SPIN, C.slide_whistle(500, 1200, 0.8), 0.35)
bowly.face(**F(A.DETERMINED, eye=1.4, smile=-0.6)).pose(1.0, "linear", legs="walk", lean=14.0,
                                                          phase=bowly.st["phase"] + 40.0)
spray(SPIN, 1.0, bowly.st["x"] + 30.0, float(BASE - 4), (40, 220), (-200, -60), n=12, size=7, seed=8)
GIVE = bowly.t                                                      # (...then it goes - all at once:)
ep.cue(GIVE, C.scrape(0.5), 0.4)
new.pose(0.5, "out", x=NEW_LAND - 160.0)
FACE = GIVE + 0.35
bowly.set(legs="stand", phase=0.0).pose(0.35, "out", rot=-70.0, x=right_end - 160.0 + 40.0, arms="dive", lean=0.0)
ep.cue(FACE, C.thwump(), 0.5)                                        # (face first: FLUMP)
bowly.pose(0.25, "in", rot=-85.0, y=float(BASE - 60), lift=0.0)     # (flat out on the seat)
COMFY = beats["...face first: SO comfy (Zzz)"] = bowly.t
bowly.face(**F(A.BLISS, smile=0.9, lid_l=0.7, lid_r=0.7)).wait(1.3)
marks["zzz"] = (bowly.t, bowly.t + 3.0)
waltzes.append((COMFY + 0.6, COMFY + 4.2))
ep.cue(COMFY + 1.6, C.deflate(0.9), 0.2)                            # (a snore...)
ep.cue(COMFY + 2.9, C.deflate(0.9), 0.2)
bowly.face(**F(A.BLISS, smile=0.7, lid_l=1.0, lid_r=1.0)).wait(3.0)   # (...zzz...)
later(pidge, COMFY + 1.6)
s_ = bowly.state_at(COMFY + 2.0)
hx_, hy_, hr_ = head(s_)
A.pidge_fly(ep, pidge, hx_ + 20.0, hy_ - 40.0, 1.5, -80)            # (Pidge comes down for a look...)
pidge.set(facing=1)
PECK = pidge.t + 0.3
for k in range(3):                                                  # (...peck, peck, PECK)
    ep.cue(PECK + 0.26 * k, "tap.wav", 0.45)
pidge.wait(0.3).pose(0.12, "in", peck=1.0).pose(0.14, "out", peck=0.0).pose(0.12, "in", peck=1.0)
pidge.pose(0.14, "out", peck=0.0)
later(bowly, PECK + 0.6).face(**F(A.ALARM, eye=1.4)).pose(0.3, "out", rot=0.0, y=float(BASE), lift=20.0, arms="up")
bowly.pose(0.2, "in", lift=0.0, arms="down")
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.4, -100)
pidge.set(facing=-1)
later(bowly, PECK + 1.6).face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.6)
sofa_mid = NEW_LAND - 160.0
# ---- lift it, then (his back)
LIFTTRY = beats["...lift it, then (his back: crick)"] = bowly.t + 0.2
bowly.walk(sofa_mid + 315.0 - 20.0 + 103.0, speed=120)              # (his hands under its far end...)
bowly.set(facing=-1)
A.pick_up(ep, bowly, 0.4)
UPT = bowly.t
ep.cue(UPT, C.creak(0.7), 0.4)
later(new, UPT).set(pivot=-1).pose(0.7, "inout", tilt=-4.0)         # (...hnnnngh: up it comes - a little)
bowly.face(**F(A.DETERMINED, eye=1.4, smile=-0.7)).pose(0.7, "inout", sy=0.92)
CRICK = bowly.t
ep.cue(CRICK, "click-sharp.wav", 0.8)                               # (crick.)
ep.cue(CRICK + 0.05, C.crunch(2), 0.4)
later(new, CRICK).pose(0.15, "in", tilt=0.0)                        # (down it drops)
bonk(CRICK + 0.15, 5)
bowly.face(**F(A.ALARM, eye=1.5, smile=-0.8)).set(stars=1).pose(0.15, sy=1.0).wait(0.5)
bowly.set(stars=0)
bowly.walk(bowly.st["x"] + 60.0, speed=40, arms="hips", bend=35.0)  # (hobbling, bent double, hands on his back)
bowly.set(facing=-1, arms="hips", bend=35.0).face(**F(A.ANNOYED)).wait(0.5)
ep.cue(bowly.t, C.creak(0.8), 0.35)
bowly.pose(0.8, "inout", bend=0.0).pose(0.2, arms="down")           # (...creeeak: straight again)
# ---- Biscuit, the sofa trolley
BIS = beats["Biscuit: a sofa trolley"] = bowly.t + 0.3
later(biscuit, BIS).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0)
ep.cue(BIS, C.sniff(3), 0.4)
biscuit.wait(0.5)
d_ = (FX + 46.0 - (FX - 260.0)) / 70.0
biscuit.pose(d_, "linear", x=FX - 260.0, shown=306.0, run=biscuit.st["run"] + d_ * 14)
trot(biscuit, sofa_mid - 120.0, speed=150)                          # (...under the sofa...)
LIFT = biscuit.t
later(new, LIFT).pose(0.4, "out", y=float(BASE - 66))               # (...and UP it goes, on his back)
ep.cue(LIFT, C.boing(0.3, 400), 0.4)
later(bowly, LIFT).face(**F(A.BLISS, smile=0.9)).wait(0.6)
TROLLEY = LIFT + 0.6
b0 = biscuit.st["x"]                                                # (facing left: his body spans b0 .. b0+270)
WRONG = 0.9
later(biscuit, TROLLEY).set(facing=1, x=b0 + 270.0)                 # (off he trots - the wrong way: home)
biscuit.pose(WRONG, "linear", x=b0 + 380.0, run=biscuit.st["run"] + WRONG * 16)
later(new, TROLLEY).pose(WRONG, "linear", x=sofa_mid + 110.0)
ep.cue(TROLLEY, C.galop(WRONG), 0.35)
later(bowly, TROLLEY + 0.3).face(**F(A.ALARM, eye=1.4))             # (the arm of it, coming at him: hop back)
bowly.pose(0.35, "out", x=bowly.st["x"] + 50.0, lift=24.0).pose(0.2, "in", lift=0.0)
WHISTLE = TROLLEY + WRONG
ep.cue(WHISTLE - 0.15, C.slide_whistle(1700, 2400, 0.16, vibrato=False), 0.4)   # (fwee-WHEET)
ep.cue(WHISTLE + 0.05, C.slide_whistle(2400, 1600, 0.22, vibrato=False), 0.4)
later(biscuit, WHISTLE).set(facing=-1, x=b0 + 110.0).wait(0.35)     # (...round he comes, sofa and all...)
RIDE_T = biscuit.t
d_ = 4.2
RIDE = sofa_mid + 110.0 - (HOME_DOOR.cx + 400.0)                    # (...and off, right up to the door)
END3 = HOME_DOOR.cx + 400.0 + 315.0                                 # (its right end, when it gets there)
biscuit.pose(d_, "linear", x=b0 + 110.0 - RIDE, run=biscuit.st["run"] + d_ * 15)
later(new, RIDE_T).pose(d_, "linear", x=HOME_DOOR.cx + 400.0)
later(bowly, RIDE_T).walk(END3 + 20.0, speed=max(40.0, abs(bowly.st["x"] - (END3 + 20.0)) / d_), arms="pocket")
bowly.set(facing=-1)                                                # (strolling along behind it, hands in pockets)
door_shot(RIDE_T + 0.4, cut=False, ease_s=2.4)
ep.cue(RIDE_T, C.galop(d_), 0.4)
galops.append((TROLLEY, RIDE_T + d_))
DROP = RIDE_T + d_
later(pidge, DROP - 1.3)
A.pidge_fly(ep, pidge, END3 - 90.0, float(BASE - 326), 1.0, -60)    # (Pidge drops in, onto the back of it -)
pidge.set(facing=-1)
later(biscuit, DROP - 0.2).set(wag=1)                               # (- Biscuit's seen her -)
ep.cue(DROP - 0.2, C.yip(2), 0.45)
later(pidge, DROP + 0.05)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.0, -90)                   # (- off she goes, back to her lamp -)
pidge.set(facing=-1)
later(biscuit, DROP).set(facing=1, x=biscuit.st["x"] + 270.0)       # (round - his body stays where it is -)
trot(biscuit, FX - 20.0, speed=420)                                 # (- and he's off after her: out from under it -)
d2 = 340.0 / 200.0
biscuit.pose(d2, "linear", x=FX + 320.0, shown=0.0, run=biscuit.st["run"] + d2 * 15).set(visible=0)
later(new, DROP + 0.1).pose(0.18, "in", y=float(BASE))              # (- and down comes the sofa:)
bonk(DROP + 0.28, 8)
FOOT = beats["...on his foot"] = DROP + 0.3
later(bowly, FOOT).face(**F(A.ALARM, eye=1.4, smile=-0.6)).pose(0.15, "out", lift=30.0, legs="kick", kick=0.8)
for k in range(3):                                                  # (hop... hop... hop, holding his foot)
    ep.cue(bowly.t, C.boop(700 - 80 * k, 400, 0.12), 0.35)
    bowly.pose(0.22, "inout", lift=34.0, x=bowly.st["x"] + 20.0).pose(0.22, "inout", lift=8.0)
bowly.pose(0.2, lift=0.0, legs="stand", kick=0.0)
pidge_laughs(max(bowly.t - 0.2, pidge.t + 0.1), 1.6, back=door_shot)
later(bowly, pidge.t - 0.4)

# ---- the tape measure
TAPE = beats["the tape measure"] = bowly.t + 0.2
bowly.walk(HOME_DOOR.cx + 110.0, speed=190)
bowly.set(facing=-1).pose(0.22, arms="reach")
HOME_DOOR.set(bowly.t, 1.0, 0.45)                                   # (the front door, open: measure the doorway)
ep.cue(bowly.t, C.creak(0.45), 0.4)
bowly.wait(0.45).pose(0.2, arms="down")
A.from_pocket(ep, bowly, "tape_measure", arms="reach")
t0 = bowly.t
marks["tape"].append((t0, t0 + 1.4, HOME_DOOR.x0, HOME_DOOR.x1, 0.0))   # (the door: THIS wide)
ep.cue(t0, C.zip_up(0.3), 0.3)
bowly.wait(1.3).face(**F(A.CONTENT, lx=-6)).wait(0.3)
bowly.set(facing=1)
t1 = bowly.t
s_end = HOME_DOOR.cx + 400.0 + (DIMS["new"][0] + DIMS["new"][1]) / 2
ep.cue(t1, C.zip_up(0.6), 0.3)
bowly.wait(1.6).face(**F(A.ALARM, eye=1.3, lx=8)).wait(0.4)
SNAP = beats["...it snaps back"] = bowly.t
marks["tape"].append((t1, SNAP + 0.15, HOME_DOOR.cx + 120.0, s_end, 0.0))   # (the sofa: THIS long)
ep.cue(SNAP, C.zip_up(0.2), 0.45)
ep.cue(SNAP + 0.2, C.bonk(), 0.6)                                   # (zzzip - WHACK, on the nose)
bowly.pose(0.15, "out", lean=-12.0).pose(0.25, "back", lean=0.0).set(stars=1)
bowly.wait(1.0).set(stars=0)
# ---- once more, properly: the end hooked on the door
HOOK = beats["...hooked on the door (YANK)"] = bowly.t + 0.2
bowly.wait(0.2).set(facing=-1).face(**F(A.DETERMINED)).pose(0.25, arms="reach")   # (the end of it, on the door...)
t2 = bowly.t
d_ = 2.6
backpedal(bowly, s_end + 40.0, speed=(s_end + 40.0 - bowly.st["x"]) / d_, arms="reach")   # (...and back he goes, past
ep.cue(t2, C.zip_up(d_), 0.3)                                       #  the end of the sofa)
HOME_DOOR.set(t2 + d_ - 0.6, 0.0, 0.35)                             # (the tape pulls the door shut behind it: click)
ep.cue(t2 + d_ - 0.25, "stamp-thud.wav", 0.4)
bowly.face(**F(A.SMUG)).wait(0.9)                                    # (got it.)
YANK = bowly.t + 0.2
ep.cue(YANK, C.zip_up(0.3), 0.5)                                     # (zzzzip - and it takes him with it -)
later(bowly, YANK).face(**F(A.ALARM, eye=1.5))
bowly.arc(0.55, HOME_DOOR.x1 + 60.0, float(BASE), -50, arms="reach")
marks["tape"].append((t2, bowly.t, HOME_DOOR.x1 - 16.0, HOME_DOOR.x1 - 16.0, 0.0))
BONK2 = bowly.t
bonk(BONK2, 12)                                                      # (- BONK: face first into his own front door)
bowly.set(stars=1, legs="sit").pose(0.35, "in", sy=0.9).pose(0.2, sy=1.0)   # (...and down it, onto the step)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.1).set(stars=0)
pidge_laughs(BONK2 + 0.7, 1.6, back=door_shot)
later(bowly, pidge.t - 0.3)
A.stand_up(ep, bowly)
A.into_pocket(ep, bowly)
bowly.pose(0.22, arms="reach")
HOME_DOOR.set(bowly.t, 1.0, 0.45)                                   # (the door: open again)
ep.cue(bowly.t, C.creak(0.45), 0.4)
bowly.wait(0.45).pose(0.2, arms="down")

# ================================================================== ACT 4 - the door
TRY1 = beats["the door: straight on (BONK)"] = bowly.t + 0.2
door_shot(TRY1)
cx_door = HOME_DOOR.cx
bowly.walk(cx_door + 400.0 + 315.0 + GAP, speed=220)
bowly.set(facing=-1, arms="push")
d_ = 1.2
later(new, bowly.t).pose(d_, "in", x=cx_door + 40.0)                # (straight at it...)
bowly.pose(d_, "in", x=cx_door + 40.0 + 315.0 + GAP, legs="walk", phase=bowly.st["phase"] + 14.0, arms="push")
B1 = bowly.t
bonk(B1, 12)                                                         # BONK (the wall, both sides of the door)
new.pose(0.3, "out", x=cx_door + 150.0)
bowly.set(legs="stand", phase=0.0).pose(0.3, "out", x=cx_door + 150.0 + 315.0 + GAP + 40.0, lean=-8.0)
bowly.pose(0.2, lean=0.0).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(1.1)
TRY2 = beats["...end on (BONK: the corner)"] = bowly.t
later(new, TRY2).pose(0.8, "inout", yaw=90.0)                       # (a pivot: end on...)
ep.cue(TRY2, C.squeak(), 0.3)
bowly.walk(cx_door + 150.0 + 125.0 + GAP, speed=200)
bowly.set(facing=-1, arms="push")
later(new, bowly.t).pose(0.8, "in", x=cx_door + 30.0)
bowly.pose(0.8, "in", x=cx_door + 30.0 + 125.0 + GAP, legs="walk", phase=bowly.st["phase"] + 10.0, arms="push")
B2 = bowly.t
bonk(B2, 10)                                                         # BONK (the corner still sticks out)
new.pose(0.3, "out", x=cx_door + 130.0)
bowly.set(legs="stand", phase=0.0).pose(0.3, "out", x=cx_door + 130.0 + 125.0 + GAP + 30.0)
bowly.face(**F(A.ANNOYED)).wait(0.5)
# ---- the window, then? (no)
WIN = beats["...the window? (no.)"] = bowly.t + 0.1
bowly.face(**F(A.CONTENT, lx=-10, ly=-4)).wait(0.4)
ep.shot(WIN + 0.4, "hold", cut=True, cx=150.0, cy=470.0, zoom=2.4)     # (the front window: even smaller)
ep.cue(WIN + 0.6, C.boop(520, 300, 0.3), 0.3)
door_shot(WIN + 1.9)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.9)
ep.cue(bowly.t - 1.1, C.sad_trombone(), 0.25)
# ---- up on its end
TRY3 = beats["...up on its end (BONK - and over)"] = bowly.t
door_tall(TRY3 + 0.2)
X3 = 725.0                                                          # (front on here its left end is at 410: stood up
END_L = X3 - 315.0                                                  #  on that end, it stands right in front of the door)
bowly.walk(cx_door + 130.0 + 125.0 + GAP, speed=120)                # (hold of the end of it again...)
bowly.set(facing=-1, arms="push")
d_ = 1.6
later(new, bowly.t).pose(d_, "inout", yaw=0.0, x=X3)                # (...drag it back out, round, front on...)
ep.cue(bowly.t, C.scrape(d_), 0.35)
backpedal(bowly, X3 + 315.0 + GAP, speed=(X3 + 315.0 + GAP - bowly.st["x"]) / d_, arms="push")
bowly.face(**F(A.DETERMINED)).wait(0.2)
heave(bowly, 1, 0.4)
UP = bowly.t
later(new, UP).set(pivot=-1)
d_ = 2.0
new.pose(d_, "inout", tilt=-90.0)                                   # (...and up on its end: hup... hup... TALL)
ep.cue(UP + 0.2, C.creak(1.6), 0.4)
bowly.set(arms="up").pose(d_, "inout", x=END_L + 95.0, legs="walk", phase=bowly.st["phase"] + 22.0, arms="up")
bowly.set(legs="stand", phase=0.0)
bowly.face(**F(A.SMUG)).wait(0.5)
PUSH3 = bowly.t
d_ = 0.5
later(new, PUSH3).pose(d_, "in", k=0.95, x=END_L + 315.0 * 0.95, y=float(BASE - 8))   # (...and in it goes -)
bowly.face(**F(A.DETERMINED)).pose(d_, "in", x=bowly.st["x"] - 16.0, lean=10.0, arms="up")
B3 = bowly.t
bonk(B3, 12)                                                         # BONK (the top of it: the wall over the door)
new.pose(0.25, "out", k=1.0, x=X3, y=float(BASE))
new.pose(0.35, "inout", tilt=-80.0).pose(0.35, "inout", tilt=-97.0).pose(0.3, "inout", tilt=-86.0)   # (wobble...)
bowly.pose(0.25, "out", x=bowly.st["x"] + 16.0, lean=0.0)
bowly.face(**F(A.ALARM, eye=1.3, ly=-8)).wait(0.75)                 # (...wobble...)
FALL = new.t
ep.cue(FALL, C.slide_whistle(1200, 300, 0.6, vibrato=False), 0.35)
new.pose(0.6, "in", tilt=0.0)                                       # (...and over it comes. On him.)
OVER = new.t
ep.cue(OVER, C.thwump(), 0.7)
ep.shake(OVER, 12, 0.35)
GONE_X = bowly.st["x"]
later(bowly, OVER - 0.25).face(**F(A.ALARM, eye=1.4)).pose(0.25, "in", sy=0.35, arms="up")
bowly.set(visible=0)
marks["gone"].append((OVER, OVER + 1.6, GONE_X))                    # (under it: just his legs)
ep.cue(OVER + 0.9, C.creak(0.6), 0.4)
later(new, OVER + 1.4).pose(0.4, "out", y=float(BASE - 50)).pose(0.3, "in", y=float(BASE))   # (heave... out he crawls)
later(bowly, OVER + 1.6).set(visible=1, sy=0.6, legs="kneel", facing=-1, arms="down")
bowly.pose(0.4, "out", sy=1.0, legs="stand").face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)
# ---- pivot... pivot... PIVOT
PIV = beats["...PIVOT (round and round)"] = bowly.t
bowly.walk(END_L - 40.0, speed=120)                                 # (the near end of it)
bowly.set(facing=1, arms="push")
for k in range(3):                                                  # (pivot... pivot... pivot - after the end of it,
    ep.cue(bowly.t, C.squeak(), 0.3)                                #  and back, and after it again)
    later(new, bowly.t).pose(0.5, "inout", yaw=90.0 * (k + 1))
    step = 190.0 if k % 2 == 0 else -190.0
    bowly.pose(0.5, "inout", x=bowly.st["x"] + step, legs="walk", phase=bowly.st["phase"] + (6.0 if step > 0 else -6.0),
               arms="push")
    bowly.set(legs="stand", phase=0.0).wait(0.25)
SPINNING = bowly.t                                                  # (...PIVOT: round and round, and him with it)
ep.cue(SPINNING, C.slide_whistle(600, 1600, 1.6), 0.4)
later(new, SPINNING).pose(1.6, "inout", yaw=1080.0)
for k in range(6):
    bowly.set(facing=1 if k % 2 == 0 else -1).pose(0.27, "inout", x=bowly.st["x"] + (30.0 if k % 2 == 0 else -30.0))
later(new, new.t).set(yaw=0.0)                                      # (1080 = front on again: no jump)
bowly.set(spiral=1, stars=1, facing=-1).face(**F(A.CONTENT)).pose(0.4, rot=10.0).pose(0.4, rot=-10.0)
bowly.pose(0.4, rot=8.0, x=bowly.st["x"] + 14.0).pose(0.4, rot=-8.0, x=bowly.st["x"] - 14.0).pose(0.3, rot=0.0)
bowly.set(stars=0)
ep.cue(bowly.t - 1.0, C.tweet(3), 0.3)
bowly.wait(0.6).set(spiral=0)
# ---- wedged in the doorway
WEDGE = beats["...wedged in the doorway"] = bowly.t
W60 = (DIMS["new"][0] + DIMS["new"][1]) * 0.5 + DIMS["new"][2] * math.sin(math.radians(60.0))   # (532 wide, at 60)
later(new, WEDGE).set(pivot=1).pose(0.6, "inout", yaw=60.0, tilt=24.0)   # (at an angle, the near end up...)
bowly.walk(X3 + W60 / 2 + GAP, speed=170)                           # (...round to the other end...)
bowly.set(facing=-1, arms="push")
X_STUCK = cx_door + 180.0
d_ = 1.0
later(new, bowly.t).pose(d_, "in", x=X_STUCK)                       # (...and in, end first -)
bowly.pose(d_, "in", x=X_STUCK + W60 / 2 + GAP, legs="walk", phase=bowly.st["phase"] + 12.0, arms="push")
STUCK = bowly.t
ep.cue(STUCK, C.creak(0.8), 0.5)                                    # (...creak: stuck. Half in, half out.)
bowly.set(legs="stand", phase=0.0)
heave(bowly, 2)
bowly.face(**F(A.DETERMINED)).wait(0.3)
CLIMB = bowly.t
bowly.arc(0.8, cx_door + 40.0, float(BASE - 230), -320, arms="up")   # (up and over the top of it...)
bowly.set(visible=0)                                                # (...and in through the gap, head first)
ep.cue(bowly.t, "dry-thud.wav", 0.4)
INSIDE_PUSH = bowly.t + 0.8
for k in range(3):                                                  # (from inside: thump... thump... THUMP)
    ep.cue(INSIDE_PUSH + 0.5 * k, "dry-thud.wav", 0.35 + 0.1 * k)
    later(new, INSIDE_PUSH + 0.5 * k).pose(0.1, x=X_STUCK + 12.0).pose(0.15, x=X_STUCK)
POPOUT = INSIDE_PUSH + 1.7
ep.cue(POPOUT, "pop-2.wav", 0.7)
ep.cue(POPOUT + 0.05, C.slide_whistle(1400, 400, 0.8, vibrato=False), 0.35)
later(new, POPOUT).pose(0.9, "out", x=cx_door + 540.0, yaw=0.0, tilt=0.0)   # (POP - out it shoots, into the snow)
later(bowly, POPOUT + 0.05).set(visible=1, x=cx_door, y=float(BASE), facing=1, sx=1.0, sy=1.0, rot=0.0)
bowly.arc(0.8, cx_door + 170.0, float(BASE), -120, rot=360.0, arms="up")   # (- and him with it)
bowly.set(rot=0.0, legs="sit")
ep.cue(bowly.t, C.thwump(), 0.5)
spray(bowly.t, 0.7, cx_door + 170.0, float(BASE - 10), (-200, 200), (-240, -80), n=12, size=9, seed=11)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)
pidge_laughs(bowly.t - 0.5, 1.6, back=door_shot)

# ================================================================== ACT 5 - the legs, butter, the saw
LEGS = beats["the legs off (still no)"] = later(bowly, pidge.t - 0.4).t
A.stand_up(ep, bowly)
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.8)
bowly.walk(cx_door + 150.0, speed=150)
A.go_in(ep, bowly, HOME_DOOR, speed=150)
INL = bowly.t
# ---- meanwhile, on the lamp post: lesson two
LESSON2 = beats["...flying lesson two (onto Mum's head)"] = INL + 0.3
ep.shot(LESSON2, "hold", cut=True, cx=LAMP_X, cy=430.0, zoom=1.8)
t_ = chick_move(LESSON2 + 0.3, 0.9, CHICK_LAMP, CHICK_LAMP, "flap")         # (flap flap flap...)
ep.cue(LESSON2 + 0.3, C.tweet(4), 0.35)
HOVER = (CHICK_LAMP[0], CHICK_LAMP[1] - 30.0)
t_ = chick_move(t_, 0.6, CHICK_LAMP, HOVER, "flap")                         # (...it's UP! a little...)
MUM_HEAD = (LAMP_X - 30.0, PERCH_Y - 80.0)                                  # (Pidge faces left: the top of her head)
t_ = chick_move(t_ + 0.1, 0.45, HOVER, MUM_HEAD, "fall", h=-20.0)           # (...and down: on Mum's head)
ep.cue(t_, "tap.wav", 0.5)
ep.cue(t_ + 0.05, C.boop(320, 200, 0.2), 0.3)
later(pidge, t_).set(sy=0.88).pose(0.25, "out", sy=1.0)
ep.cue(t_ + 0.7, C.coo(1), 0.3)
t_ = chick_move(t_ + 1.2, 0.45, MUM_HEAD, CHICK_LAMP, "fly", h=-24.0)      # (...hop: back to its spot)
INL_OUT = t_ + 0.3
A.come_out(ep, bowly, HOME_DOOR, t=INL_OUT, prop="screwdriver", arms="hold")
door_shot(INL_OUT)
sofa_x = cx_door + 540.0                                            # (where it landed: well clear of the doorway)
bowly.walk(sofa_x - 315.0 + 17.0 - 103.0, speed=150, arms="hold")  # (his hand on its near leg, bending down)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)
for k in range(3):                                                  # (squeak, squeak - a leg, and another...)
    ep.cue(bowly.t + 0.1, C.squeak(), 0.35)
    bowly.pose(0.18, sx=0.97).pose(0.18, sx=1.0)
OFFL = bowly.t
later(new, OFFL).set(legs=0)
marks["legs_snow"] = (OFFL, bowly.st["x"])                          # (three legs, in the snow at his feet)
ep.cue(OFFL, "drop-item.wav", 0.4)
ep.cue(OFFL + 0.05, "dry-thud.wav", 0.35)                           # (...clonk: down it drops)
A.straighten(ep, bowly)
bowly.set(facing=-1).pose(0.25, arms="reach").face(**F(A.CONTENT, lid_l=0.9, lid_r=0.2, lx=-8)).wait(0.8)   # (thumb
bowly.set(facing=1).face(**F(A.CONTENT, lid_l=0.2, lid_r=0.9, lx=8)).wait(0.8)   # up: the doorway... the sofa...)
bowly.pose(0.2, arms="down").face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(1.2)   # (a little lower. Exactly as wide.)
ep.cue(bowly.t - 0.7, C.sad_trombone(), 0.25)
# ---- butter (it'll slide in)
BUTTER = beats["...butter (it'll slide in)"] = bowly.t + 0.2
bowly.set(idea=1).face(**F(A.SMUG)).wait(0.7).set(idea=0)
ep.cue(BUTTER + 0.1, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.8)
bowly.walk(cx_door + 150.0, speed=150, arms="hold")
A.go_in(ep, bowly, HOME_DOOR, speed=150)
INB = bowly.t
ep.cue(INB + 0.4, "drop-item.wav", 0.3)                             # (the screwdriver, down inside...)
A.come_out(ep, bowly, HOME_DOOR, t=INB + 1.3, prop="butter", arms="hold", shut=False)   # (...out: the butter)
door_tall(bowly.t, cut=True)
bowly.set(facing=-1)
for k in range(4):                                                  # (smear, smear: all round the door frame)
    ep.cue(bowly.t, "slide-2.wav", 0.3)
    bowly.pose(0.2, arms="reach").pose(0.2, arms="hold")
marks["butter_frame"] = bowly.t
A.into_pocket(ep, bowly)                                            # (the tub: in his pocket)
bowly.face(**F(A.SMUG)).wait(0.3)
bowly.walk(sofa_x + 315.0 + GAP, speed=220)
bowly.set(facing=-1, arms="push")
d_ = 1.6
later(new, bowly.t).pose(d_, "in", x=cx_door + 40.0)                # (...and in it goes -)
bowly.pose(d_, "in", x=cx_door + 40.0 + 315.0 + GAP, legs="walk", phase=bowly.st["phase"] + 18.0, arms="push")
bowly.set(legs="stand", phase=0.0)
SQUELCH = bowly.t
ep.cue(SQUELCH, "slide-1.wav", 0.5)                                 # (- squelch: in it slides... a little...)
later(new, SQUELCH).pose(0.5, "out", k=0.95, y=float(BASE - 6))
bowly.pose(0.5, "out", x=bowly.st["x"] - 16.0, arms="push")
bowly.face(**F(A.SMUG)).wait(0.3)
heave(bowly, 1)
SLIP = beats["...his hands slip (HE goes in)"] = bowly.t            # (...his hands slip on the butter -)
ep.cue(SLIP, C.slide_whistle(500, 1500, 0.9), 0.4)
bowly.face(**F(A.ALARM, eye=1.5)).pose(0.25, "out", rot=-88.0, lift=-75.0, arms="dive", y=float(BASE - 76))
bowly.pose(0.75, "in", x=cx_door + 20.0)                            # (- along it he goes, belly first -)
bowly.pose(0.25, "in", sx=0.8, sy=0.8, y=float(BASE - 92)).set(visible=0)   # (- and in at the door. HE fits.)
CRASH = bowly.t + 0.5
ep.cue(CRASH, C.clank(), 0.6)
ep.cue(CRASH + 0.15, "dry-thud.wav", 0.6)
ep.cue(CRASH + 0.4, C.clank(), 0.4)
ep.cue(CRASH + 0.75, "tap.wav", 0.3)
ep.shake(CRASH, 10, 0.45)
later(new, CRASH + 0.6).pose(0.4, "out", k=1.0, y=float(BASE))     # (the sofa, all buttered: out it slides...)
new.pose(1.2, "out", x=sofa_x)                                      # (...and all the way back down the path)
ep.cue(CRASH + 1.0, C.slide_whistle(900, 400, 1.0, vibrato=False), 0.35)
later(bowly, CRASH + 2.6).set(sx=1.0, sy=1.0, rot=0.0, lift=0.0, y=float(BASE), arms="down", legs="stand")
A.come_out(ep, bowly, HOME_DOOR, t=bowly.t, facing=1, stars=1)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.6)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6, lx=10)).wait(1.1).set(stars=0)   # (...and there it is. Where it was.)
ep.cue(bowly.t - 0.8, C.sad_trombone(), 0.25)
pidge_laughs(bowly.t - 0.4, 1.6, back=lambda tt: door_tall(tt, cut=True))
later(bowly, pidge.t - 0.3)
# ---- a sit and a think - and Biscuit: a stick! (too tall for the gap under the fence: he chews it in two)
THINK = beats["...a think (Biscuit: a stick, in two)"] = bowly.t + 0.2
garden_wide(THINK, cut=False)
bowly.walk(sofa_x - 120.0, speed=150)                               # (on his sofa, out in the snow, to think)
bowly.set(facing=1)
ep.cue(bowly.t, C.boing(0.25, 260), 0.3)
bowly.arc(0.4, sofa_x - 130.0, SEAT_LOW - 2.0, -30, legs="sit")
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6, ly=6)).wait(0.5)
STK = bowly.t
LEG3 = marks["legs_snow"][1] + 50.0                                 # (the third leg, lying in the snow)
later(biscuit, STK).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, carry="", carry2="", wag=0, lift=0.0)
ep.cue(STK, C.sniff(3), 0.4)
d_ = 1.8
biscuit.pose(d_, "linear", x=FX - 260.0, shown=306.0, run=biscuit.st["run"] + d_ * 14)
wide(STK + 1.0, cut=False, cx=960.0, cy=500.0, zoom=1.45, ease_s=1.4)   # (closer: the dog, the stick, the fence)
trot(biscuit, LEG3 + 60.0, speed=240)                               # (...a stick!)
biscuit.pose(0.25, sniff=1.0).set(carry="leg_up", wag=1).pose(0.2, sniff=0.0)
marks["leg_taken"] = biscuit.t - 0.2
ep.cue(biscuit.t, C.yip(1), 0.4)
later(bowly, STK + 1.0).face(**F(A.CONTENT, lx=10, ly=4)).wait(0.2)  # (Bowly watches him)
biscuit.set(facing=1, x=biscuit.st["x"] + 270.0)                    # (round he goes - his body stays put)
trot(biscuit, FX - 70.0, speed=260)                                 # (home with it - under the fence -)
BONKB = biscuit.t
bonk(BONKB, 6)                                                       # (- BONK: too tall for the gap)
biscuit.pose(0.25, "out", x=biscuit.st["x"] - 24.0).set(wag=0).wait(0.5)   # (...a look at it...)
CHOMP = biscuit.t
ep.cue(CHOMP, C.crunch(4), 0.55)                                    # (...chomp chomp chomp: in two)
biscuit.pose(0.2, lift=-6.0).pose(0.2, lift=0.0).pose(0.2, lift=-6.0).pose(0.2, lift=0.0)
biscuit.set(carry="leg_half", carry2="leg_half", wag=1).wait(0.4)   # (two little ones: easy)
d2 = 1.7
biscuit.pose(d2, "linear", x=FX + 320.0, shown=0.0, run=biscuit.st["run"] + d2 * 15).set(visible=0, carry="",
                                                                                          carry2="")
IDEA = biscuit.t - 0.8
later(bowly, IDEA).set(idea=1).face(**F(A.SMUG)).wait(0.8).set(idea=0)   # (...in TWO.)
ep.cue(IDEA, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.07), 0.4)
bowly.arc(0.35, bowly.st["x"] - 40.0, float(BASE), -24, legs="stand")   # (up and off the sofa)
SAW = beats["...the saw"] = bowly.t + 0.2
follow(SAW, cut=False, zoom=1.15, ease_s=0.8)
bowly.walk(cx_door + 150.0, speed=150)
A.go_in(ep, bowly, HOME_DOOR, speed=150)
INS = bowly.t
ep.cue(INS + 0.5, "drag-item.wav", 0.3)
A.come_out(ep, bowly, HOME_DOOR, t=INS + 1.2, prop="saw", arms="hold", shut=False)   # (door left open: it's coming in)
door_shot(bowly.t)
cut_x = sofa_x - (DIMS["new"][0] + DIMS["new"][1]) / 2 + DIMS["new"][1]   # (where the corner joins the long part)
bowly.walk(cut_x - 70.0, speed=150, arms="hold")
bowly.set(facing=1)
SAWING = bowly.t
marks["fluff"] = (SAWING + 0.5, cut_x)
for k in range(9):                                                  # (zzt-zzt-zzt-zzt... RRRIP)
    if k == 4:                                                      # (...a breather: phew...)
        bowly.pose(0.2, bend=0.0).face(**F(A.DEADPAN, lid_l=0.7, lid_r=0.7)).wait(0.3)
        ep.cue(bowly.t, C.deflate(0.7), 0.3)
        bowly.wait(0.8).face(**F(A.DETERMINED))
    ep.cue(bowly.t, C.scrape(0.18), 0.4)
    bowly.pose(0.16, "inout", arms="push", bend=18.0).pose(0.16, "inout", arms="hold", bend=10.0)
    spray(bowly.t, 0.5, cut_x, float(BASE - 100), (-120, 120), (-220, -60), n=5, size=6, seed=60 + k,
          col=(250, 250, 246))
RIP = beats["...two pieces"] = bowly.t
ep.cue(RIP, "paper-crumple.wav", 0.5)
later(new, RIP).set(visible=0)
later(long_, RIP).set(visible=1, loc="home", x=cut_x + DIMS["long"][0] / 2, legs=0)
later(chaise, RIP).set(visible=1, loc="home", x=cut_x - DIMS["chaise"][1] / 2, legs=0)
long_.pose(0.4, "out", x=cut_x + DIMS["long"][0] / 2 + 30.0)        # (the two halves come apart)
bowly.pose(0.2, bend=0.0).face(**F(A.SMUG)).wait(0.5)
# ---- the corner, end first: it fits; then the long part
IN_C = beats["...end first: it FITS"] = bowly.t
bowly.pose(0.25, arms="pick", bend=30.0)                            # (the saw, down in the snow)
marks["saw_snow"] = (bowly.t, bowly.st["x"] + 70.0)
ep.cue(bowly.t, "drop-item.wav", 0.3)
bowly.set(prop="").pose(0.25, arms="down", bend=0.0)
bowly.walk(cut_x - 75.0 + 50.0 + GAP, speed=140)
bowly.set(facing=-1, arms="push")
later(chaise, bowly.t).pose(0.6, "inout", yaw=90.0)
ep.cue(bowly.t + 0.4, C.squeak(), 0.3)
d_ = 2.0
LET_GO = cx_door + 130.0                                            # (a last shove from here - he stays well back:
chaise.pose(d_, "inout", x=LET_GO)                                  #  whoever's in a doorway hides all round it)
bowly.wait(0.6).pose(d_, "inout", x=LET_GO + 50.0 + GAP, legs="walk", phase=bowly.st["phase"] + 20.0, arms="push")
bowly.set(legs="stand", phase=0.0).pose(0.2, "out", lean=8.0).pose(0.3, lean=0.0, arms="down")
later(chaise, bowly.t - 0.3).pose(0.5, "out", x=cx_door)            # (...it slides on, into the doorway...)
FIT1 = chaise.t
HOME_DOOR.inside.append([FIT1, FIT1 + 1.0])
chaise.pose(0.6, "inout", k=0.82, y=float(BASE - 14)).set(visible=0)
ep.cue(FIT1 + 0.3, "whoosh-soft.wav", 0.4)
ep.cue(FIT1 + 0.6, C.ta_da(), 0.4)
later(bowly, FIT1).face(**F(A.BLISS, smile=1.0)).wait(0.5)
for k in range(2):                                                  # (a little jig)
    bowly.pose(0.16, "out", lift=24.0).pose(0.16, "in", lift=0.0)
ep.cue(FIT1 + 0.55, C.xylo_run(["C6", "E6"], step=0.12), 0.3)
A.smug_to_camera(ep, bowly, 0.5)
IN_L = bowly.t
lx_ = long_.st["x"]
bowly.walk(lx_ + 50.0 + GAP, speed=170)
bowly.set(facing=-1, arms="push")
later(long_, bowly.t).pose(0.6, "inout", yaw=90.0)
ep.cue(bowly.t, C.squeak(), 0.3)
d_ = 2.4
long_.pose(d_, "inout", x=LET_GO)
bowly.wait(0.6).pose(d_, "inout", x=LET_GO + 50.0 + GAP, legs="walk", phase=bowly.st["phase"] + 24.0, arms="push")
bowly.set(legs="stand", phase=0.0).pose(0.2, "out", lean=8.0).pose(0.3, lean=0.0, arms="down")
later(long_, bowly.t - 0.3).pose(0.5, "out", x=cx_door)             # (...and in it slides)
FIT2 = long_.t
HOME_DOOR.inside.append([FIT2, FIT2 + 1.0])
long_.pose(0.6, "inout", k=0.82, y=float(BASE - 14)).set(visible=0)
ep.cue(FIT2 + 0.3, "whoosh-soft.wav", 0.4)
later(bowly, FIT2).face(**F(A.SMUG)).wait(0.6)
A.smug_to_camera(ep, bowly, 0.6)                                    # (told you.)
A.go_in(ep, bowly, HOME_DOOR, speed=150)

# ================================================================== ACT 6 - inside: together, apart, taped
ROOM2 = beats["inside: the two halves together"] = bowly.t + 0.4
loc(ROOM2, "living")
room_wide(ROOM2)
later(pidge, ROOM2).set(x=SILL_IN[0], y=SILL_IN[1], facing=-1)
chick_at(ROOM2, "window")
LONG_END = DIMS["long"][0] / 2                                      # (240: the long half's middle to its end)
later(chaise, ROOM2).set(visible=1, loc="living", x=CHAISE_HOME, k=1.0, y=float(BASE), yaw=0.0)   # (both halves in -
later(long_, ROOM2).set(visible=1, loc="living", x=LONG_HOME + 60.0, k=1.0, y=float(BASE), yaw=0.0)  # nearly there)
later(bowly, ROOM2).set(visible=1, x=LONG_HOME + 60.0 + LONG_END + GAP, y=float(BASE), sx=1.0, sy=1.0, facing=-1,
                        arms="push", prop="", legs="stand")
bowly.face(**F(A.DETERMINED)).wait(0.4)
d_ = 0.8
later(long_, bowly.t).pose(d_, "inout", x=LONG_HOME)                # (shove: right up against the corner half)
bowly.pose(d_, "inout", x=LONG_HOME + LONG_END + GAP, legs="walk", phase=bowly.st["phase"] + 8.0, arms="push")
bowly.set(legs="stand", phase=0.0)
ep.cue(bowly.t, "impact-soft-1.wav", 0.4)
bowly.pose(0.2, arms="down").face(**F(A.BLISS, smile=0.8)).wait(0.4)
A.smug_to_camera(ep, bowly, 0.5)
SITN = beats["...sit (they slide apart)"] = bowly.t
join = LONG_HOME - LONG_END                                         # (340: where the halves meet)
bowly.walk(join + 10.0, speed=150)
bowly.set(facing=1)
ep.cue(bowly.t, C.boing(0.25, 280), 0.3)
bowly.arc(0.4, join, SEAT_LOW - 2.0, -30, legs="sit")               # (down, right on the join...)
bowly.face(**F(A.BLISS, smile=0.9)).wait(1.2)                       # (aaah: his new sofa)
APART = bowly.t
ep.cue(APART, C.slide_whistle(900, 300, 0.7), 0.4)
later(chaise, APART).pose(0.8, "inout", x=CHAISE_HOME - 20.0)       # (...the corner half, back against the wall...)
later(long_, APART).pose(0.8, "inout", x=LONG_HOME + 60.0)          # (...the long half, off across the floor...)
bowly.face(**F(A.ALARM, eye=1.3)).set(legs="splits").pose(0.8, "inout", splay=1.0, x=join + 20.0)   # (...the splits...)
ep.cue(APART + 0.5, C.slide_whistle(700, 1500, 0.3, vibrato=False), 0.3)
bowly.wait(0.2).pose(0.3, "in", y=float(BASE) - 6.0).set(legs="sit", splay=0.0)   # (...and down he goes)
ep.cue(bowly.t, "dry-thud.wav", 0.5)
ep.shake(bowly.t, 8, 0.3)
react(bowly.t - 0.2, bowly, 1.4, zoom=1.8, dy=-120.0, back=room_wide)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)
TAPE2 = beats["...sticky tape (from the drawer)"] = bowly.t + 0.2
A.stand_up(ep, bowly)
bowly.walk(TABLE_HOME - 95.0, speed=170)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # (the drawer: the sticky tape)
ep.cue(bowly.t, "drag-item.wav", 0.4)
bowly.set(prop="sticky").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
LONG2 = LONG_HOME - 20.0                                            # (together again, against the corner half: 560)
bowly.walk(LONG_HOME + 60.0 + LONG_END + GAP, speed=150, arms="hold")   # (round to the end of the long half...)
bowly.set(facing=-1, arms="push")
d_ = 0.9
later(long_, bowly.t).pose(d_, "inout", x=LONG2)                    # (...shove: together again)
bowly.pose(d_, "inout", x=LONG2 + LONG_END + GAP, legs="walk", phase=bowly.st["phase"] + 9.0, arms="push")
bowly.set(legs="stand", phase=0.0)
ep.cue(bowly.t, "impact-soft-1.wav", 0.4)
join2 = LONG2 - LONG_END                                            # (320)
bowly.walk(join2 + 70.0, speed=170, arms="hold")
bowly.set(facing=-1, arms="hold")
for k in range(4):                                                  # (rrrrip... round and round the join)
    ep.cue(bowly.t, C.zip_up(0.3), 0.4)
    bowly.pose(0.25, "inout", arms="pick", bend=30.0).pose(0.25, "inout", arms="hold", bend=10.0)
TAPED = bowly.t
later(chaise, TAPED).set(taped=1)
bowly.pose(0.2, bend=0.0)
A.into_pocket(ep, bowly)                                            # (the tape: in his pocket)
bowly.face(**F(A.SMUG)).wait(0.4)
ep.cue(bowly.t, "bell-ding.wav", 0.3)
SIT2 = beats["...it holds (tea, at last)"] = bowly.t + 0.2
bowly.walk(TABLE_HOME - 95.0, speed=170)                            # (his tea - on the side table since this morning)
bowly.set(facing=1).pose(0.3, arms="reach")
TEA = bowly.t
marks["mug_on"].append((MUG_DOWN, TEA))
ep.cue(TEA, "tap.wav", 0.3)
bowly.set(prop="mug").pose(0.25, arms="hold")
hold_walk(bowly, join2 + 10.0, speed=130, arms="hold")
bowly.set(facing=1)
bowly.arc(0.6, join2, SEAT_LOW - 2.0, -20, legs="sit")              # (onto the join: very, very carefully...)
ep.cue(bowly.t, C.creak(0.6), 0.35)
bowly.face(**F(A.ALARM, eye=1.2)).wait(0.7).face(**F(A.BLISS, smile=0.9)).wait(0.6)   # (...it holds.)
ep.cue(bowly.t, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
bowly.pose(0.3, arms="sip").wait(0.5)                               # (and at last: his tea...)
COLD = bowly.t
ep.cue(COLD, C.boop(300, 240, 0.25), 0.3)
bowly.face(**F(A.ANNOYED, smile=-0.6, eye=1.2)).wait(0.3)           # (...stone cold. Since this morning.)
for k in range(3):                                                  # (a shiver)
    bowly.pose(0.08, sx=1.04).pose(0.08, sx=0.97)
bowly.pose(0.1, sx=1.0).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(0.7)   # (...a look at us...)
bowly.face(**F(A.CONTENT, smile=0.5)).wait(0.3)                     # (...oh, well.)
bowly.pose(0.2, arms="hold").pose(0.3, arms="sip").wait(0.6)
ep.cue(bowly.t - 0.4, C.boop(300, 240, 0.25), 0.3)
bowly.face(**F(A.BLISS, smile=1.0, lid_l=0.6, lid_r=0.6)).pose(0.3, arms="hold").wait(1.2)
waltzes.append((SIT2 + 1.0, bowly.t + 0.2))

# ================================================================== TOPPER: BUY ONE GET ONE FREE
HORN = beats["...a horn outside"] = bowly.t + 0.2
ep.cue(HORN, C.honk(), 0.6)
ep.cue(HORN + 0.4, C.honk(), 0.6)
later(bowly, HORN).face(**F(A.ALARM, eye=1.3, lx=8)).wait(1.0)
VAN2 = HORN + 1.2
loc(VAN2, "home")
garden_wide(VAN2)
later(bowly, VAN2).set(visible=0)                                   # (he's indoors: not drawn out here)
later(pidge, VAN2).set(x=LAMP_X, y=PERCH_Y, facing=-1)
chick_at(VAN2, "lamp")
marks["van"].append((VAN2 - 2.0, VAN2, VAN2 + 4.0, "BUY ONE GET ONE FREE!"))
THROW2 = VAN2 + 1.0
ep.cue(THROW2, C.slide_whistle(400, 1200, 0.6, vibrato=False), 0.4)
fly(THROW2, 1.1, (GATE_X + 100.0, float(BASE - 420)), (NEW_LAND, float(BASE)), "sofa_new_fly", h=-200)
FREE = beats["...BUY ONE GET ONE FREE"] = THROW2 + 1.1
marks["second"] = FREE
bonk(FREE, 12)
FLEW = beats["...the THUMP - and the chick FLIES"] = FREE + 0.15
ep.shot(FREE + 0.45, "hold", cut=True, cx=1360.0, cy=420.0, zoom=1.7)
t_ = chick_move(FLEW, 0.4, CHICK_LAMP, CHICK_LAMP, "flap")         # (startled: flap flap -)
ep.cue(FLEW, C.tweet(4), 0.4)
SOFA_BACK = (NEW_LAND + 140.0, float(BASE - 262))
t_ = chick_move(t_, 1.1, CHICK_LAMP, SOFA_BACK, "fly", h=-70.0)    # (- and it FLIES. All the way to the new sofa.)
ep.cue(t_, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.06), 0.35)
later(pidge, t_ + 0.1).set(fly=1)                                   # (Mum: a proud flap, a proud coo)
ep.cue(t_ + 0.2, C.coo(2), 0.4)
pidge.wait(0.7).set(fly=0)
INSIDE3 = t_ + 1.3
loc(INSIDE3, "living")
room_wide(INSIDE3)
later(pidge, INSIDE3).set(x=SILL_IN[0], y=SILL_IN[1], facing=-1)
chick_at(INSIDE3, "window")
later(bowly, INSIDE3).set(visible=1).face(**F(A.DEADPAN, lid_l=0.7, lid_r=0.7)).wait(1.6)   # (he heard it land.)
FAINT = beats["...he faints (the tape gives)"] = bowly.t
ep.cue(FAINT, C.slide_whistle(900, 200, 0.8), 0.4)
mx_, my_ = hand(bowly.state_at(FAINT), FAINT)
bowly.face(**F(A.DEADPAN, lid_l=1.0, lid_r=1.0)).set(prop="").pose(0.6, "in", rot=-60.0, arms="up")   # (out like a light)
fly(FAINT, 1.0, (mx_, my_), (TABLE_HOME + 24.0, TABLE_TOP - 4.0), "mug", h=-240, spin=360)   # (- the tea: up, over...
MUG_BACK = FAINT + 1.0                                              # ...and down on the side table. Upright. Again.)
marks["mug_on"].append((MUG_BACK, 1e9))
ep.cue(MUG_BACK, "tap.wav", 0.4)
ep.cue(MUG_BACK + 0.15, "bell-ding.wav", 0.3)
GIVES = bowly.t
ep.cue(GIVES, "paper-crumple.wav", 0.5)                             # (- and the tape gives)
later(chaise, GIVES).set(taped=2)
later(long_, GIVES).pose(0.5, "out", x=LONG2 + 80.0)
bowly.pose(0.4, "in", x=join2 + 40.0, y=float(BASE) - 6.0, rot=-80.0)
bonk(bowly.t, 8)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6, lx=4, ly=-6)).wait(1.4)   # (on the floor. Between the two. Again.)
pidge_laughs(max(bowly.t - 0.6, MUG_BACK + 0.4), 1.8, back=room_wide)
# ---- and the free one? Biscuit's.
TAG = beats["...and the free one? (Biscuit's)"] = max(bowly.t, pidge.t) + 0.4
loc(TAG, "home")
later(bowly, TAG).set(visible=0)                                    # (he's still on his living room floor)
ep.shot(TAG, "hold", cut=True, cx=1080.0, cy=460.0, zoom=1.45)
later(pidge, TAG).set(x=LAMP_X, y=PERCH_Y, facing=-1, laugh=0, fly=0)
chick_at(TAG, "lamp")
later(biscuit, TAG + 0.3).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, carry="", carry2="", wag=0,
                              lift=0.0)
ep.cue(TAG + 0.3, C.sniff(3), 0.4)
d_ = 1.6
biscuit.pose(d_, "linear", x=FX - 260.0, shown=306.0, run=biscuit.st["run"] + d_ * 14)   # (out from under the fence -
trot(biscuit, 1010.0, speed=200)                                    #  a sniff along it...)
biscuit.pose(0.3, sniff=1.0).pose(0.3, sniff=0.0)
HOP = biscuit.t
biscuit.arc(0.45, 990.0, float(BASE - 128), -70)                    # (...hop: up onto it)
ep.cue(HOP, C.boing(0.3, 420), 0.4)
biscuit.set(wag=1)
ep.cue(HOP + 0.55, C.yip(2), 0.4)                                   # (yip yip: his.)
later(pidge, HOP + 0.5)
A.pidge_fly(ep, pidge, 1200.0, float(BASE - 260), 1.0, -50)         # (Pidge and the chick come and sit on it too)
pidge.set(facing=-1)
chick_move(HOP + 0.7, 1.0, CHICK_LAMP, (1162.0, float(BASE - 262)), "fly", h=-40.0)
ep.cue(HOP + 1.8, C.coo(2), 0.35)
END = beats["end card"] = HOP + 4.4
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


# ------------------------------------------------------------------ the scene (the living room, the garden)
class Scene:
    def __init__(self):
        self.living_far = S.paint_living_far()
        self.living_near = S.paint_living_room(table=False, cushions=False, sofa=False)
        self.home_far = S.paint_far(seed_sun=True)
        self.home_near = S.paint_home(ice=False, tall_door=True, fence=False)
        self.home_road = S.paint_road()
        LIVING_DOOR.plate, HOME_DOOR.plate = self.living_near, self.home_near
        self.snow = S.Snowfall(40, seed=23)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.font_ad = ImageFont.truetype(T.TITLE_FONT, int(58 * T.OUT_W / 1280))
        self.font_ad2 = ImageFont.truetype(T.TITLE_FONT, int(34 * T.OUT_W / 1280))
        self.set_time(0.0)

    def set_time(self, t):
        w = where(t)
        scene_loc[0] = w
        if w == "home":
            self.far, self.near = self.home_far, self.home_near
            self.near_back, self.near_front = self.home_road, self.home_near
        else:
            self.far, self.near = self.living_far, self.living_near
            self.__dict__.pop("near_back", None)

    # ---- the road behind the fence: the van, the old sofa on the pavement
    def draw_mid(self, p, t):
        if scene_loc[0] != "home":
            return
        cb = marks["curb"]
        if cb is not None and t >= cb[0]:                                    # (the old sofa: through the gateway, behind
            k = smooth01((t - cb[0]) / (cb[1] - cb[0]))                      #  the fence, out onto the pavement)
            fb = marks["curb_boing"]
            hop = 34.0 * math.sin(math.pi * (t - fb) / 0.45) if fb is not None and fb <= t < fb + 0.45 else 0.0
            sofa_shape(p, "old", GATE_X + (CURB_X - GATE_X) * k, float(BASE) - 44.0 * k - hop, 90.0 * (1 - k),
                       1.0 - 0.14 * k, 1, 1, 0)
        for t0, stop, go, words in marks["van"]:
            if t < t0:
                continue
            l0, l1 = 1700.0, 1000.0                                          # (it stops with its sign in view)
            if t < stop:
                L = l0 - (l0 - l1) * ease((t - t0) / max(0.01, stop - t0), "out")
            elif t < go:
                L = l1
            else:
                L = l1 - 2200.0 * ((t - go) / 2.6) ** 2
            if L < -900:
                continue
            top, bot = BASE - 380, BASE - 40
            p.rect((L, top, L + 560, bot), (250, 250, 246), r=18, w=0)                     # a white van
            p.rect((L, top + 40, L + 120, bot - 120), (170, 214, 236), r=10, w=0)          # (cab window, front left)
            p.rect((L + 150, top + 60, L + 540, top + 170), (214, 58, 48), r=8, w=0)       # the sign on its side
            p.text((L + 345, top + 115), words if len(words) < 12 else "BUY 1 GET 1", 30 if len(words) < 12 else 26,
                   (255, 255, 255), stroke=0)
            if len(words) >= 12:
                p.text((L + 345, top + 150), "FREE!", 22, (255, 230, 120), stroke=0)
            for wx in (L + 110, L + 440):
                p.ell((wx - 40, bot - 40, wx + 40, bot + 40), (38, 38, 44), w=0)
                p.ell((wx - 15, bot - 15, wx + 15, bot + 15), (150, 150, 160), w=0)

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        if scene_loc[0] == "home":
            S.draw_smoke(p, t)
            HOME_DOOR.draw_back(p, t)
            self.garden(p, t)
            return
        LIVING_DOOR.draw_back(p, t)
        self.wall_poster(p)
        x0, y0, x1, y1 = S.LIVING["screen"]
        p.rect((x0, y0, x1, y1), (26, 30, 36), r=4, w=0)
        x = TABLE_HOME                                                       # the side table (with its drawer)
        p.rect((x - 40, BASE - 120, x + 40, BASE - 106), WOOD, r=4, w=0)
        p.rect((x - 6, BASE - 106, x + 6, BASE), (120, 84, 54), r=2, w=0)
        p.rect((x - 30, BASE - 106, x + 30, BASE - 92), (130, 90, 58), r=3, w=0)
        p.ell((x - 4, BASE - 103, x + 4, BASE - 95), (220, 190, 120), w=0)
        ps = marks["paper_sofa"]
        if ps and t >= ps:                                                   # (the paper, on the side table)
            R.PROPS["newspaper"](p, TABLE_HOME - 16.0, TABLE_TOP - 6.0, 1, t)
        if any(t0 <= t < t1 for t0, t1 in marks["mug_on"]):                  # (his tea, on the side table)
            R.PROPS["mug"](p, TABLE_HOME + 24.0, TABLE_TOP - 4.0, 1, t)

    def wall_poster(self, p):
        x0, y0, x1, y1 = (232.0, 338.0, 352.0, 440.0)
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        p.rect((x - 34, y - 44, x + 34, y + 44), (252, 250, 240), r=3, w=0)
        p.text((x, y - 28), "MY NEW YEAR", 9, (90, 90, 100), stroke=0)
        p.text((x, y - 6), "GET FIT!", 15, RED, stroke=0)
        p.ell((x - 10, y + 8, x + 10, y + 28), (250, 214, 176), w=0)
        p.text((x, y + 40), "...NEXT YEAR", 10, (50, 90, 200), stroke=0)

    def garden(self, p, t):
        """The red fence (Painting the Fence), the candy-cane lamp post, the tin lid on top of it; legs in the snow,
        fluff, the second sofa."""
        for x0 in S.FENCE_PICKETS:
            p.poly([(x0, BASE), (x0 + 22, BASE), (x0 + 22, BASE - 120), (x0 + 11, BASE - 134), (x0, BASE - 120)],
                   RED, w=0)
        for r0, r1 in S.FENCE_RAILS:
            p.rect((r0, BASE - 96, r1, BASE - 84), RED, r=2, w=0)
        for q0, q1 in S.FENCE_POSTS:
            p.rect((q0, BASE - 150, q1, BASE), RED, r=3, w=0)
        y = BASE - 6.0
        while y > BASE - 230.0:
            p.poly([(LAMP_X - 12, y), (LAMP_X + 12, y - 14), (LAMP_X + 12, y - 28), (LAMP_X - 12, y - 14)], RED, w=0)
            y -= 44.0
        p.ell((LAMP_X - 45, PERCH_Y - 10, LAMP_X - 7, PERCH_Y + 2), (150, 154, 164), w=0)   # (E8's tin lid)
        sc = marks["second"]
        if sc and t >= sc:                                                   # (...and the second one)
            sofa_shape(p, "new", NEW_LAND, float(BASE))

    def ground(self, p, t):
        """What's been left lying about by the door (drawn after the doorway, so nobody stepping in or out of it
        hides it): the legs in the snow, sawdust and stuffing, the saw, butter on the door frame."""
        ls = marks["legs_snow"]
        if ls and t >= ls[0]:                                                # (the sofa's legs, in the snow at his feet -
            taken = marks["leg_taken"]                                       #  until Biscuit takes one)
            for k in range(3 if taken is None or t < taken else 2):
                lx = ls[1] - 50 + 50 * k                                     # (lying in the snow)
                p.rect((lx - 26, BASE - 12 + 4 * k, lx + 26, BASE + 1 + 4 * k), (90, 64, 46), r=4, w=0)
        fl = marks["fluff"]
        if fl and t >= fl[0]:                                                # (sawdust and stuffing)
            rnd = random.Random(3)
            for _ in range(10):
                fx = fl[1] + rnd.uniform(-60, 60)
                p.ell((fx - 6, BASE - 6, fx + 6, BASE + 4), (250, 250, 246), w=0)
        sw = marks["saw_snow"]
        if sw and t >= sw[0]:                                                # (the saw, where he put it down)
            sx = sw[1]
            p.rect((sx - 50, BASE - 10, sx + 40, BASE - 2), (190, 194, 204), r=2, w=0)
            p.rect((sx + 34, BASE - 16, sx + 58, BASE), (150, 100, 60), r=4, w=0)
        bf = marks["butter_frame"]
        if bf and t >= bf:                                                   # (butter, all round the door frame)
            for x0, y0, y1 in ((HOME_DOOR.x0 - 9, 470, 560), (HOME_DOOR.x1 + 2, 450, 600), (HOME_DOOR.x0 - 9, 600, 650)):
                p.rect((x0, y0, x0 + 7, y1), (250, 222, 110), r=3, w=0)

    def chick(self, p, t, w):
        """Pidge's chick: on the lamp / on the living room window sill / wherever its flying lessons left it."""
        laughing = any(t0 <= t < t1 for t0, t1 in marks["chick_laugh"])
        for t0, t1, x0, y0, x1, y1, h, kind in marks["chick_moves"]:
            if t0 <= t < t1:
                if w != "home":
                    return
                k = (t - t0) / (t1 - t0)
                if kind == "fall":
                    k = k * k
                elif kind == "fly":
                    k = smooth01(k)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + h * 4 * k * (1 - k)
                draw_chick(p, x, y, t, flap=kind != "fall", tumble=(720.0 * k if kind == "fall" else 0.0))
                return
        place = state_at(sorted(marks["chick"], key=lambda e: e[0]), t, "hidden")
        if place == "lamp" and w == "home":
            draw_chick(p, CHICK_LAMP[0], CHICK_LAMP[1], t, laughing)
        elif place == "window" and w == "living":
            draw_chick(p, CHICK_IN[0], CHICK_IN[1], t, laughing)
        elif isinstance(place, tuple) and w == "home":
            draw_chick(p, place[0], place[1], t, laughing)

    # ---- in front of the characters
    def draw_front(self, p, t):
        w = scene_loc[0]
        if w == "home":
            HOME_DOOR.draw_front(p, t)
            self.ground(p, t)
        else:
            LIVING_DOOR.draw_front(p, t)
        self.chick(p, t, w)
        for g0, g1, gx in marks["gone"]:                                     # (under the sofa: just his legs)
            if g0 <= t < g1 and w == "home":
                kick = 6 * math.sin((t - g0) * 18) if t - g0 > 0.5 else 0.0  # (...wiggling)
                for j, dx in enumerate((-24, 4)):
                    lx = gx + dx + (kick if j else -kick)
                    p.rect((lx, BASE - 34, lx + 16, BASE), (40, 40, 48), r=6, w=0)
                    p.ell((lx - 4, BASE - 12, lx + 28, BASE + 4), (40, 40, 48), w=0)
        zz = marks["zzz"]
        if zz and zz[0] <= t < zz[1]:                                        # (zzz)
            s = bowly.state_at(t)
            hx, hy, hr = head(s)
            for k in range(3):
                u = ((t - zz[0]) * 0.8 + k / 3) % 1.0
                p.text((hx - 40 - 30 * u, hy - 80 - 90 * u), "z", int(20 + 16 * u), (60, 70, 110), stroke=0)
        for t0, t1, xa, xb, y in marks["tape"]:                              # (the tape measure, out - and back in)
            if t0 <= t < t1:
                k = smooth01((t - t0) / 0.5) * (1.0 - smooth01((t - (t1 - 0.15)) / 0.15))
                s = bowly.state_at(t)
                hx, hy = hand(s, t)
                tx = hx + (xb - hx if abs(xb - hx) > abs(xa - hx) else xa - hx) * k
                p.line([(hx, hy), (tx, hy)], w=6, fill=(240, 200, 50))
                for j in range(int(abs(tx - hx) // 30)):
                    mx = hx + math.copysign(30 * (j + 1), tx - hx)
                    p.line([(mx, hy - 3), (mx, hy + 3)], w=2, fill=(40, 40, 46))
        for t0, t1, x0, y0, x1, y1, hh, spin, prop, wh in marks["flyers"]:   # things in the air
            if t0 <= t < t1 and wh == w:
                k = (t - t0) / (t1 - t0)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + hh * 4 * k * (1 - k)
                p.rotate(x, y, spin * k)
                R.PROPS[prop](p, x, y, 1, t)
                p.rotate(0, 0, 0)
        for t0, dur, x, y, vx, vy, n, size, seed, grav, col, wh in marks["sprays"]:
            if t0 <= t < t0 + dur and wh == w:
                k = t - t0
                rnd = random.Random(seed)
                fade = 1 - (k / dur) ** 2
                for _ in range(n):
                    vx_, vy_ = rnd.uniform(*vx), rnd.uniform(*vy)
                    px, py = x + vx_ * k, y + vy_ * k + grav * k * k
                    rr = size * rnd.uniform(0.6, 1.2) * fade
                    if rr > 1:
                        p.ell((px - rr, py - rr, px + rr, py + rr), col, w=0)

    # ---- on the output frame: snow outside, the sale ad, cards
    def sale_insert(self, d):
        """Close-up: the morning paper's ad."""
        W, H = T.OUT_W, T.OUT_H
        s = W / 1280.0
        d.rectangle((0, 0, W, H), fill=(60, 66, 90))
        d.rectangle((W / 2 - 420 * s, 30 * s, W / 2 + 420 * s, H - 30 * s), fill=(246, 244, 236))
        d.rectangle((W / 2 - 380 * s, 60 * s, W / 2 + 380 * s, 170 * s), fill=(200, 40, 44))
        d.text((W / 2, 115 * s), "BOXING DAY SALE", font=self.font_ad, fill=(255, 255, 255), anchor="mm")
        d.text((W / 2, 225 * s), "SOFAS - HALF PRICE!", font=self.font_ad, fill=(200, 40, 44), anchor="mm")
        d.text((W / 2, 290 * s), "FREE DELIVERY TODAY", font=self.font_ad2, fill=(60, 60, 70), anchor="mm")
        bx, by = W / 2, 560 * s                                              # (a picture: a big corner sofa)
        d.rounded_rectangle((bx - 250 * s, by - 150 * s, bx + 250 * s, by - 60 * s), radius=int(18 * s),
                            fill=NEW_COL)
        d.rounded_rectangle((bx - 270 * s, by - 80 * s, bx + 270 * s, by - 20 * s), radius=int(14 * s),
                            fill=tuple(int(v * 0.86) for v in NEW_COL))
        d.rounded_rectangle((bx - 270 * s, by - 100 * s, bx - 130 * s, by - 20 * s), radius=int(14 * s),
                            fill=NEW_COL)
        for k in range(3):                                                   # (its cushions, its legs)
            cx = bx - 60 * s + 105 * s * k
            d.rounded_rectangle((cx - 42 * s, by - 140 * s, cx + 42 * s, by - 86 * s), radius=int(12 * s),
                                fill=(238, 198, 90))
        for lx in (bx - 262 * s, bx - 140 * s, bx + 250 * s):
            d.rectangle((lx, by - 20 * s, lx + 12 * s, by + 8 * s), fill=(90, 64, 46))
        d.text((W / 2, by + 60 * s), "BIG. COMFY. HALF PRICE.", font=self.font_ad2, fill=(60, 60, 70), anchor="mm")

    def overlay(self, out, t):
        d = ImageDraw.Draw(out)
        if scene_loc[0] == "home":
            self.snow.draw(d, t)
        for i0, i1, kind in marks["inserts"]:
            if i0 <= t < i1 and kind == "sale":
                self.sale_insert(d)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "Moving Day", (t - INTRO) / 0.5)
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
