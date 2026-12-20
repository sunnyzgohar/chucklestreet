"""Chuckle Street - MR. BOWLY  S01E04  "The Peel"

Goal (first 20 s): a poster on the lamppost by his gate - GRAND CAKE SALE, TODAY ONLY, THE BAKERY, HIGH STREET.
Bowly wants that cake. Pidge, eating a banana pinched from the greengrocer's, has plans for the peel: every time Bowly
gets past it, Pidge picks it up and puts it in his way again.
  Out:  his wallet (back through the front door); a smug prance + a lamppost; an open cellar hatch (and the "!" board
        he moves to guard it); a kick that comes back down; a standing long jump onto a delivery trolley and into a
        bin; a magnifying glass (and a peel on his hat); BACK IN 5 MIN (a peel fished back out of the bin); a door
        that doesn't push.
  Home: (with a towering cream cake) a cherry raid and a sneeze; Pidge's revenge - a crate of bananas = a minefield;
        the road (a car, a lorry); the trolley again; Pidge stalking him up his own path; a frozen lock; Biscuit...
        and one last peel, on his own doormat.

Attention to detail (owner's rule): doors really open and shut, everything in a hand or a beak comes from somewhere we
saw, nobody teleports, and whatever is left behind stays where it was left.

    python s01e04_the_peel.py              full render -> out/S01E04_The_Peel.mp4
    python s01e04_the_peel.py --beats      beat sheet
    python s01e04_the_peel.py --camera     framing check
    python s01e04_the_peel.py --stills 9,42.5
"""
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))

from PIL import ImageDraw, ImageFont          # noqa: E402

import actions as A                            # noqa: E402
import comedy_sfx as C                         # noqa: E402
import rigs as R                               # noqa: E402
import sets as S                               # noqa: E402
import toon as T                               # noqa: E402
from director import STEP, Episode, ease       # noqa: E402

T.STYLE["mode"] = "flat"
OUT = ROOT / "out"
NAME = "S01E04_The_Peel"

BASE = S.BASE
# ---- home
LAMP_X, PERCH_Y = float(S.LAMP_X), float(S.PERCH_Y)
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")
LOCK_X = 432.0                                  # where he stands to reach his own lock
MAT_X = (S.MAT_X0 + S.MAT_X1) / 2.0             # the middle of his doormat (286)
FX = 1236.0                                     # Biscuit's way in, under the fence
HEAP = (LAMP_X - 60.0, LAMP_X + 80.0)           # a snow heap against the fence, at the foot of the lamp
PEEL0 = 1150.0                                  # peel #1, on his garden path
# ---- the high street, left to right
SIGN_X = 30.0                                   # a yellow "!" board (where the newsagent left it)
HATCH = (220.0, 320.0)                          # the newsagent's cellar hatch - open (a delivery going down)
HCX = (HATCH[0] + HATCH[1]) / 2.0
BOARD_X = 352.0                                 # ...where Bowly stands the board, to guard the hatch
SLAMP = float(S.HS["lamp"])                     # the street lamp (362)
PEEL2 = 520.0
DOLLY0, DOLLY_STOP, DOLLY_END = 700.0, 984.0, 352.0   # the trolley: parked / stopped by the bin / front wheels in the hatch
BIN_X, BIN_TOP = 1080.0, BASE - 106.0           # a big street bin at the kerb (people walking by pass behind it)
POLE_X = 1227.0                                 # the bus stop
SIGN_TOP = 330.0                                # top of the round bus stop sign (a perch)
FASCIA = (1500.0, 248.0)                        # top of the bakery's sign board (a perch)
WAIT_X = 1250.0                                 # where he waits for the bakery to open
PEELD = 1305.0                                  # ...and where the peel turns up again, by its door
SHOP_DOOR = S.Door(*S.HS["bakery_door"], color=(150, 80, 96), wall=(236, 172, 182), window=True)
CRATE_X = S.HS["stand"][0] + 94.0               # the first banana crate on the greengrocer's stand (854)
FIELD = [740.0, 610.0, 480.0, 452.0, 428.0, 404.0, 380.0]   # where Pidge's peels land: 2 gaps, then a solid row
SNOWY = (247, 249, 253)
CREAM = (255, 250, 242)
PINK = (250, 214, 226)
YELLOW = (250, 200, 40)


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ extra props for this episode
def _fishbones(p, x, y, fc, t):
    col = (236, 236, 228)
    p.line([(x - 24 * fc, y), (x + 22 * fc, y)], w=3, fill=col)
    for k in range(4):
        xx = x - 12 * fc + 10 * k * fc
        p.line([(xx, y - 9), (xx, y + 9)], w=2, fill=col)
    p.poly([(x + 20 * fc, y), (x + 34 * fc, y - 10), (x + 34 * fc, y + 10)], col, w=0)
    hx = x - 32 * fc
    p.ell((hx - 10, y - 9, hx + 10, y + 9), col, w=0)
    p.ell((hx - 2 * fc - 3, y - 4, hx - 2 * fc + 3, y + 2), (60, 60, 70), w=0)


def _cream_dab(p, x, y, fc, t):
    p.ell((x + 4 * fc - 9, y - 22, x + 4 * fc + 9, y - 6), CREAM, w=0)


def _snowpile(p, x, y, fc, t):
    p.ell((x - 44, y - 56, x + 44, y + 8), SNOWY, w=0)


def _wallet(p, x, y, fc, t):
    p.rect((x - 21, y - 15, x + 21, y + 13), (112, 70, 44), r=5, w=0)
    p.rect((x - 21, y - 4, x + 21, y + 1), (88, 54, 34), r=0, w=0)
    p.ell((x + 13 * fc - 3, y - 5, x + 13 * fc + 3, y + 1), (230, 190, 70), w=0)


def _board(p, x, y, fc, t):
    """The newsagent's yellow "!" board (an A-frame), held by its top."""
    p.poly([(x - 22, y + 72), (x, y - 2), (x + 22, y + 72)], YELLOW, w=0)
    p.text((x, y + 46), "!", 26, (40, 40, 48), stroke=0)


def _cherry(p, x, y, fc, t):
    p.ell((x - 8, y - 8, x + 8, y + 8), (214, 40, 52), w=0)
    p.line([(x + 1, y - 6), (x + 7, y - 18)], w=2, fill=(70, 120, 50))


R.PROPS["banana"] = lambda p, x, y, fc, t: S.banana(p, x + 10 * fc, y - 14, fc, 0.8, 30 * fc)
R.PROPS["fishbones"] = _fishbones
R.PROPS["cream"] = _cream_dab
R.PROPS["snowpile"] = _snowpile
R.PROPS["wallet"] = _wallet
def _tumble(p, x, y, fc, t):
    """A rolling clump of snow and twigs - the winter tumbleweed of a garden stand-off."""
    p.ell((x - 24, y - 24, x + 24, y + 24), (232, 238, 248), w=0)
    p.chord((x - 24, y - 24, x + 24, y + 24), 20, 160, (190, 204, 226), w=0)
    for dx, dy in ((-10, -6), (6, 6), (10, -12), (-4, 12), (-14, 8)):
        p.line([(x + dx - 5, y + dy), (x + dx + 5, y + dy - 4)], w=3, fill=(118, 94, 66))


R.PROPS["board"] = _board
R.PROPS["cherry"] = _cherry
R.PROPS["tumble"] = _tumble

# ------------------------------------------------------------------ cast + props
ep = Episode("THE PEEL")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=HOME_DOOR.cx, y=float(BASE), visible=0)
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=1720.0, y=170.0, facing=-1, visible=1)
biscuit = ep.actor("biscuit", R.draw_biscuit, R.BISCUIT_DEFAULT, x=FX + 46.0, y=float(BASE), visible=0,
                   length=300.0)
PROP = dict(x=0.0, y=float(BASE), spin=0.0, visible=0, loc="")
scene_loc = ["home"]


def spun(shape):
    def draw(p, s, face, t, blink=0.0):
        if not s["visible"] or s["loc"] != scene_loc[0]:
            return
        p.rotate(s["x"], s["y"], s["spin"])
        shape(p, s, t)
        p.rotate(0, 0, 0)
    return draw


def _peel(p, s, t):
    R.PROPS["peel"](p, s["x"], s["y"], 1, t)


def _dolly(p, s, t):
    """The greengrocer's flat delivery trolley: a plank on four little wheels."""
    x, y = s["x"], s["y"]
    for wx in (x - 42, x - 20, x + 20, x + 42):
        p.ell((wx - 8, y - 14, wx + 8, y + 2), (40, 40, 48), w=0)
    p.rect((x - 56, y - 18, x + 56, y - 6), (150, 104, 62), r=3, w=0)


def _paper_down(p, s, t):
    R.PROPS["newspaper"](p, s["x"], s["y"] - 17, 1, t)


peel = ep.actor("peel", spun(_peel), PROP, is_prop=True)
dolly = ep.actor("dolly", spun(_dolly), PROP, is_prop=True, x=DOLLY0, visible=1, loc="street")
paper = ep.actor("paper", spun(_paper_down), PROP, is_prop=True, x=HOME_DOOR.cx + 44.0 + 103.0, visible=1,
                 loc="home")                                   # the morning paper, delivered to his path

silences, waltzes, galops = [], [], []
beats = {}
marks = dict(loc=[], think=(0, 0), insert=(0, 0), sprays=[], flyers=[], hat=[], holes=[], bin_legs=None,
             bin_hits=[], baker=(0, 0), heap=None, field=[], storm=None, dazed=None, cream=None, blobs=[],
             pidge_in_snow=None, cars=[], board=[(0.0, SIGN_X)], pidge_bin=None, pidge_fish=None, inside=None,
             plate=None, cherry_nose=None, mound=None, cake_peel=None)


def loc(t, w):
    marks["loc"].append((t, w))


def where(t):
    w = "home"
    for tt, ww in marks["loc"]:
        if t >= tt:
            w = ww
    return w


def spray(t, dur, x, y, vx, vy, n=14, size=9, seed=1, grav=900.0, col=SNOWY):
    marks["sprays"].append((t, dur, x, y, vx, vy, n, size, seed, grav, col, where(t)))


def fly(t0, dur, p0, p1, prop, h=-120.0, spin=0.0):
    """Something thrown / falling / sliding off: drawn in FRONT of the characters while it's in the air."""
    marks["flyers"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, spin, prop, where(t0)))
    return t0 + dur


# ------------------------------------------------------------------ camera
def follow(t, cut=False, ease_s=0.7, zoom=1.3, cy=450.0, dx=60.0):
    ep.shot(t, "follow", cut=cut, ease=ease_s, actor=bowly, zoom=zoom, cy=cy, dx=dx)


def wide(t, cut=True, cx=800.0, cy=450.0, zoom=1.0, ease_s=0.7):
    ep.shot(t, "hold", cut=cut, ease=ease_s, cx=cx, cy=cy, zoom=zoom)


def react(t, who, dur, zoom=1.9, dy=-70.0, back=None):
    ep.shot(t, "on", cut=True, actor=who, dy=dy, zoom=zoom)
    (back or (lambda tt: follow(tt, cut=True)))(t + dur)


def pidge_laughs(t, dur=1.8, back=None):
    react(t, pidge, dur, back=back)
    later(pidge, t)
    A.pidge_laugh(ep, pidge, dur)


# ------------------------------------------------------------------ Bowly helpers
def hold_walk(a, x, speed=110.0, arms=None, rate=12.0):
    """Walk to x. If his hands are busy (arms='carry' with the cake...) they stay busy when he stops."""
    a.walk(x, speed=speed, arms=arms or "swing", rate=rate)
    if arms:
        a.set(arms=arms)
    return a


def backpedal(a, to_x, speed=100.0, rate=12.0, **extra):
    """Walk backwards: he keeps facing the way he faces (eyes on something), his feet go the other way."""
    x0 = a.st["x"]
    dur = max(0.3, abs(to_x - x0) / speed)
    k = 0
    while k * STEP * 12 / rate < dur:
        a.steps.append(a.t + k * STEP * 12 / rate)
        k += 1
    a.pose(dur, "linear", x=to_x, legs="walk", phase=a.st["phase"] - rate * dur, **extra)
    return a.set(legs="stand", phase=0.0)


def wobble(a, n=2, amp=6.0, step=0.22):
    """The tall cake leans... and he leans with it."""
    for k in range(n):
        ep.cue(a.t, C.boing(0.25, 260 + 40 * k), 0.15)
        a.pose(step, lean=-amp).pose(step, lean=amp)
    return a.pose(step, lean=0.0)


def bowly_point(s, dx, dy, oy=0.0):
    """Where a point on Bowly (local: facing right, feet at 0,0) is in the scene - following his facing, squash,
    walk bob, sitting / kneeling, waist bend, tumble and lean exactly as rigs.draw_bowly draws him.
    oy: extra scene pixels before the rotations (things sitting on his hat). Returns x, y, angle."""
    x, y, fc = s["x"], s["y"], (1 if s["facing"] >= 0 else -1)
    sx, sy, legs, lift = s["sx"], s["sy"], s["legs"], s["lift"]
    low = s["sink"] + {"splits": 55 * s["splay"], "sit": 52.0, "kneel": 28.0}.get(legs, 0.0)
    bob = -abs(math.sin(s["phase"])) * 7 if legs == "walk" else 0.0

    def Q(a, b):
        return x + a * sx * fc, y + (b - lift + (bob + low) * (b <= -45)) * sy
    px, py = Q(dx, dy)
    py += oy
    rots, ang = [], 0.0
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
        ang += deg
    return px, py, ang


def head(s):
    r = 62 * (abs(s["sx"]) + s["sy"]) / 2
    x, y, _ = bowly_point(s, 0, -262)
    return x, y, r


def hat_top(s):
    """The crown of his bowler (where a fish skeleton, a banana peel, a pile of snow or a cake would sit)."""
    r = 62 * (abs(s["sx"]) + s["sy"]) / 2
    return bowly_point(s, 0, -262, oy=-(r - 18 + 52 + s["hat_lift"]))


def mouth(s):
    x, y, _ = bowly_point(s, 30, -232)
    return x, y


def hand(s, t=0.0):
    """His front hand - where whatever he holds is drawn."""
    fc = 1 if s["facing"] >= 0 else -1
    sw = 13 * math.sin(s["phase"]) if s["legs"] == "walk" else 0
    hx, hy = R._bowly_arm(s["arms"], 1, fc, sw, t, s["arm_phase"])
    x, y, _ = bowly_point(s, hx, hy)
    return x, y


def board_at(t):
    x = None
    for tt, xx in marks["board"]:
        if t >= tt:
            x = xx
    return x


# ------------------------------------------------------------------ Pidge + the peel
def place_peel(x, where_, dur=1.0, h=-80.0):
    """Pidge lands beside the spot, bends down and leaves the peel there - right where we can see it."""
    A.pidge_fly(ep, pidge, x + 72.0, float(BASE), dur, h)
    pidge.set(facing=-1).pose(0.14, "in", peck=1.0)
    t = pidge.t
    pidge.set(carry="")
    peel.at(max(peel.t, t)).set(visible=1, x=x, y=BASE - 4.0, spin=0.0, loc=where_)
    ep.cue(t, "paper-handle-2.wav", 0.25)
    pidge.pose(0.16, "out", peck=0.0)
    return t


def pick_peel(x, dur=1.0, h=-80.0):
    """Pidge lands beside the peel and picks it up in its beak."""
    A.pidge_fly(ep, pidge, x + 72.0, float(BASE), dur, h)
    pidge.set(facing=-1).pose(0.14, "in", peck=1.0)
    t = pidge.t
    peel.at(max(peel.t, t)).set(visible=0)
    pidge.set(carry="peel")
    ep.cue(t, C.boop(700, 1000, 0.06), 0.3)
    pidge.pose(0.16, "out", peck=0.0)
    return t


def pidge_path(pts, dur, land=True):
    """A flight along waypoints (over people's heads, round things)."""
    pidge.set(fly=1, facing=1 if pts[-1][0] >= pidge.st["x"] else -1)
    ep.cue(pidge.t, "whoosh-soft.wav", 0.3)
    pidge.path(dur, pts, "inout")
    return pidge.set(fly=0) if land else pidge


def pidge_hops(to_x, hop=44.0, dur=0.22):
    """Pidge on foot: hop, hop, hop."""
    x = pidge.st["x"]
    fc = 1 if to_x >= x else -1
    pidge.set(facing=fc)
    while abs(to_x - x) > 1:
        x = x + fc * min(hop, abs(to_x - x))
        ep.cue(pidge.t, "tick-soft.wav", 0.12)
        pidge.arc(dur, x, float(BASE), -16)
    return pidge


def ride_hat(t0, dur, ease_kind="inout", dx=8.0):
    """Pidge, perched on Bowly's hat, goes wherever the hat goes (pose Bowly first)."""
    x, y, _ = hat_top(bowly.state_at(t0 + dur))
    later(pidge, t0).pose(dur, ease_kind, x=x + dx, y=y)


# ================================================================== ACT 1 - HOME: the poster, the wallet, peel #1
INTRO, TITLE_END = 3.4, 6.6
loc(0.0, "home")
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
wide(0.0)
later(pidge, 4.4).set(carry="banana", fly=1)                  # Pidge, with a banana (pinched from the greengrocer's)
ep.cue(4.4, "whoosh-soft.wav", 0.3)
pidge.arc(1.6, LAMP_X, PERCH_Y, -60).set(fly=0, facing=-1)
for _ in range(4):                                             # ...munch, munch, munch
    pidge.wait(0.22).pose(0.1, "in", peck=0.6).pose(0.12, "out", peck=0.0)
    ep.cue(pidge.t - 0.1, C.crunch(1), 0.25)
pidge.set(carry="peel").face(lid_l=0.5)                       # (all that's left of it: the peel)

OPEN = 7.4
wide(OPEN - 0.8, cut=False, cx=560.0, zoom=1.3, ease_s=0.9)
A.come_out(ep, bowly, HOME_DOOR, t=OPEN)                       # out of his front door (it opens, it shuts behind him)
bowly.face(**F(A.CONTENT, ly=8)).wait(0.5)                     # (the morning paper, on his path)
A.pick_up(ep, bowly)
paper.at(bowly.t).set(visible=0)
bowly.set(tuck="newspaper")                                    # (under his arm)
ep.cue(bowly.t, "paper-handle-1.wav", 0.3)
A.straighten(ep, bowly)
hold_walk(bowly, 400.0, speed=90)
bowly.face(**F(A.BLISS, smile=0.6)).pose(0.6, sy=1.05).wait(0.3).pose(0.4, sy=1.0)   # a deep breath of winter
bowly.face(**F(A.CONTENT, lx=7, ly=-3)).wait(0.7)              # ...hello - what's that on the lamppost?
POSTER = beats["the poster: GRAND CAKE SALE"] = bowly.t
marks["insert"] = (POSTER, POSTER + 2.6)                       # CUT: the poster, close up
ep.cue(POSTER, "bell-ding.wav", 0.45)
bowly.wait(2.6)
THINK = bowly.t
marks["think"] = (THINK + 0.15, THINK + 2.9)
follow(THINK, cut=True, cy=400.0)
ep.cue(THINK + 0.15, "pop-1.wav", 0.35)
ep.cue(THINK + 0.3, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.09), 0.25)
bowly.face(**F(A.BLISS, ly=-3)).wait(2.8)                      # (that cake...)
ep.cue(bowly.t, "pop-2.wav", 0.35)
bowly.face(**A.SMUG).wait(0.4)
for _ in range(2):                                             # pats his coat pockets (money for the cake...)
    ep.cue(bowly.t + 0.1, "paper-shuffle.wav", 0.2)
    bowly.pose(0.2, arms="pocket").pose(0.2, arms="down")
bowly.face(**F(A.ALARM, eye=1.3)).wait(0.8)                    # ...his WALLET!
ep.cue(bowly.t - 0.7, C.xylo(C.hz("C5"), 0.3), 0.35)
A.go_in(ep, bowly, HOME_DOOR, speed=170)                       # back inside (through the door - it shuts)
INSIDE = beats["back in for his wallet"] = bowly.t
wide(INSIDE + 0.1)
for k, snd in enumerate(("drop-item.wav", "impact-wood-light.wav", "paper-shuffle.wav", "coin-drop.wav")):
    ep.cue(INSIDE + 0.4 + 0.55 * k, snd, 0.3)                  # (rummage, rummage)
later(pidge, INSIDE + 0.2)
place_peel(PEEL0, "home", dur=1.1, h=-40)                      # (and while he's in: Pidge hops down with the peel)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.0, -60)
pidge.set(facing=-1)
A.come_out(ep, bowly, HOME_DOOR, t=max(INSIDE + 2.8, pidge.t + 0.2), prop="wallet", arms="hold",
           tuck="")                                            # (wallet in hand; the paper left indoors)
ep.cue(bowly.t, C.xylo_run(["G5", "C6"], step=0.09), 0.3)
bowly.face(**A.SMUG).wait(0.8)                                 # (got it)
A.into_pocket(ep, bowly)
follow(bowly.t, cut=False, ease_s=0.9)
hold_walk(bowly, LOCK_X, speed=90)
bowly.set(facing=-1)                                           # ...and NOW he locks up
A.from_pocket(ep, bowly, "key", arms="reach")
ep.cue(bowly.t + 0.05, "click-sharp.wav", 0.5)
bowly.wait(0.4)
A.into_pocket(ep, bowly)
bowly.set(facing=1).face(**A.DETERMINED)
hold_walk(bowly, PEEL0 - 150.0, speed=115)                     # off to the bakery!
STEP1 = beats["peel #1: the smug prance"] = bowly.t
ep.cue(STEP1, C.xylo(C.hz("G6"), 0.5), 0.4)                   # ding: a banana peel
bowly.face(**F(A.SMUG, ly=6, lx=4)).wait(1.1)                  # (oh, please.)
bowly.face(**F(A.SMUG, ly=2)).pose(0.2, legs="kick", kick=0.9)
ep.cue(bowly.t, C.slide_whistle(500, 1000, 0.5, vibrato=False), 0.3)
bowly.arc(0.6, PEEL0 + 110.0, float(BASE), -70)                # a smug little ballet leap over it
bowly.pose(0.15, kick=0.0).set(legs="stand")
ep.cue(bowly.t - 0.1, C.boop(), 0.4)
A.smug_to_camera(ep, bowly, 1.1)
bowly.set(facing=-1).face(**F(A.SMUG, lx=-3, ly=5)).wait(0.5)  # one last smug look back at it...
BONK_X = LAMP_X - 12 - 62                                      # (where the back of his head meets the post)
backpedal(bowly, BONK_X, speed=100)                            # ...strolling backwards, out through the gate...
BONK1 = beats["BONK: the lamppost"] = bowly.t
ep.cue(BONK1, C.bonk(), 0.9)
ep.cue(BONK1, "impact-wood-light.wav", 0.5)
ep.shake(BONK1, 10, 0.35)
silences.append((BONK1 - 0.2, BONK1 + 4.0))
bowly.set(stars=1).face(**F(A.ALARM, eye=1.3)).pose(0.25, "out", x=BONK_X - 36.0, sy=0.92).pose(0.2, "back", sy=1.0)
A.dizzy(ep, bowly, 1.6)
bowly.face(**A.DEADPAN).wait(0.9)
pidge_laughs(bowly.t, 1.8)                                     # (right above him, on the lamp)
bowly.wait(1.8)
bowly.face(**F(A.ANNOYED, lx=4, ly=-8)).wait(0.7)              # (a look up at the bird)
hold_walk(bowly, 1760.0, speed=110)                            # off he goes, rubbing his head...
later(pidge, bowly.t - 2.6)
pick_peel(PEEL0, dur=0.9, h=-60)                               # ...and Pidge picks the peel back up
A.pidge_fly(ep, pidge, 1800.0, 150.0, 1.2, -60)                # ...and follows him
pidge.set(visible=0)

# ================================================================== ACT 2 - THE HIGH STREET
STREET = beats["the high street"] = max(bowly.t, pidge.t) + 0.3
loc(STREET, "street")
wide(STREET)
bowly.at(STREET).set(x=-90.0, facing=1, legs="stand", arms="down", stars=0, spiral=0)
ep.cue(STREET + 0.2, C.xylo_run(["C5", "E5", "G5", "E5", "C5"], step=0.12), 0.2)
hold_walk(bowly.wait(0.4), SIGN_X + 50.0, speed=95)            # in he strolls...
bowly.face(**F(A.CONTENT, lx=-4, ly=6)).wait(0.7)              # (a yellow board: "!")
hold_walk(bowly, HATCH[0] - 62.0, speed=85)
bowly.face(**F(A.ALARM, ly=8)).wait(0.7)                       # an open cellar hatch, right in his way.
bowly.face(**F(A.SMUG, ly=6)).wait(0.7)                        # He's not falling down THAT.
bowly.arc(0.6, HATCH[1] + 60.0, float(BASE), -100)             # hop
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
follow(bowly.t - 0.3, ease_s=0.9, zoom=1.35)
A.smug_to_camera(ep, bowly, 1.0)
later(pidge, STREET + 1.0).set(visible=1, x=-80.0, y=210.0, facing=1, carry="peel")
A.pidge_fly(ep, pidge, SLAMP, 236.0, 1.8, -60)                 # Pidge follows him in, peel and all
pidge.set(facing=-1)
later(pidge, bowly.t - 0.4)
place_peel(PEEL2, "street", dur=0.9, h=-60)                    # ...and down it goes, right in front of him
A.pidge_fly(ep, pidge, SLAMP, 236.0, 0.9, -60)
pidge.set(facing=1)
later(bowly, pidge.t - 0.6)
ep.cue(bowly.t, C.xylo(C.hz("G6"), 0.5), 0.4)
bowly.face(**F(A.SMUG, ly=6, lx=4)).wait(1.0)                  # ding. Another one.
bowly.face(**F(A.DETERMINED)).wait(0.5)                        # A proper run-up, then...
backpedal(bowly, HATCH[1] + 10.0, speed=110)                   # ...backing up...
FALL = beats["down the cellar hatch"] = bowly.t
marks["holes"].append([FALL, None])
bowly.face(**F(A.ALARM, eye=1.4))
ep.cue(FALL, C.slide_whistle(1200, 300, 0.6), 0.45)
silences.append((FALL - 0.1, FALL + 6.4))
bowly.set(hat="off", hat_x=HCX + 20.0, hat_y=BASE - 306.0)
bowly.pose(0.5, "in", y=BASE + 400.0, x=HCX, arms="up")        # ...DOWN he goes. (His hat: a moment later.)
bowly.wait(0.15).pose(0.35, "in", hat_y=BASE + 90.0, hat_x=HCX)
ep.cue(FALL + 0.6, C.thwump(), 0.6)
ep.cue(FALL + 0.65, "impact-soft-2.wav", 0.5)
ep.cue(FALL + 1.0, "dry-thud.wav", 0.3)
spray(FALL + 0.7, 1.3, HCX, BASE - 10, (-90, 90), (-320, -170), n=18, size=14, seed=4, grav=110, col=(70, 68, 76))
bowly.wait(1.7)
CLIMB = bowly.t
bowly.set(y=BASE + 320.0, x=HCX, soot=1.0, hat="on", arms="up", facing=1).face(**A.DEADPAN)
ep.cue(CLIMB, C.squeak(), 0.3)
bowly.pose(0.9, "out", y=BASE + 150.0)                         # up the cellar steps... head and shoulders...
ep.cue(bowly.t, C.squeak(), 0.25)
bowly.wait(0.7)
bowly.arc(0.45, HATCH[1] + 80.0, float(BASE), -60, arms="down")   # ...and out. Covered in coal dust.
marks["holes"][-1][1] = bowly.t
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
bowly.wait(0.8)
ep.cue(bowly.t, C.hiss(0.4), 0.3)                              # (a cough)
spray(bowly.t, 0.9, bowly.st["x"] + 30, BASE - 250, (-60, 60), (-140, -40), n=8, size=10, seed=5, grav=60,
      col=(90, 86, 92))
bowly.pose(0.15, sy=0.95).pose(0.2, sy=1.0).wait(0.6)
for k in range(3):                                             # pat, pat, pat
    ep.cue(bowly.t + 0.1, "tap.wav", 0.35)
    spray(bowly.t + 0.1, 0.7, bowly.st["x"] - 20 + 20 * k, BASE - 150, (-60, 60), (-80, -20), n=5, size=9,
          seed=10 + k, grav=40, col=(110, 106, 112))
    bowly.pose(0.15, arms="pocket").pose(0.15, arms="down")
bowly.pose(0.4, soot=0.5)
pidge_laughs(bowly.t, 1.8)
bowly.wait(1.8)

# ---- that hatch is a menace: shut it? (no.) Then guard it with the board.
GUARD = beats["guarding the hatch"] = bowly.t
bowly.set(facing=-1).face(**F(A.ANNOYED, ly=8)).wait(0.8)      # he glares at the hatch...
bowly.pose(0.4, "out", arms="pick", bend=42.0).face(**F(A.DETERMINED, lid_l=0.8, lid_r=0.8))   # ...heaves at its door
ep.cue(bowly.t, C.creak(0.9), 0.35)
for _ in range(3):
    bowly.pose(0.2, sy=0.95).pose(0.2, sy=1.0)
bowly.pose(0.35, "back", arms="down", bend=0.0).face(**A.DEADPAN).wait(1.0)   # (steel. heavy. no.)
bowly.face(**F(A.CONTENT, lx=-6, ly=4)).wait(0.6)              # ...the yellow board! Over there.
bowly.set(idea=1).face(**A.SMUG)
ep.cue(bowly.t, "pop-1.wav", 0.4)
bowly.wait(0.9).set(idea=0)
bowly.arc(0.6, HATCH[0] - 70.0, float(BASE), -100)             # hop back over the hatch...
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
hold_walk(bowly, SIGN_X + 100.0, speed=90)
A.pick_up(ep, bowly)                                           # ...picks up the board...
TAKE = bowly.t
marks["board"].append((TAKE, None))
bowly.set(prop="board")
ep.cue(TAKE, "impact-wood-light.wav", 0.25)
bowly.pose(0.35, "back", bend=0.0, sy=1.0, arms="hold")
bowly.set(facing=1)
hold_walk(bowly, HATCH[0] - 70.0, speed=90, arms="hold")
bowly.arc(0.6, BOARD_X + 120.0, float(BASE), -100, arms="hold")   # ...over the hatch again, board and all...
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
bowly.set(facing=-1)
A.pick_up(ep, bowly)                                           # ...and stands it right in front of it.
PUT = bowly.t
marks["board"].append((PUT, BOARD_X))
bowly.set(prop="")
ep.cue(PUT, "impact-wood-light.wav", 0.35)
bowly.pose(0.35, "back", bend=0.0, sy=1.0, arms="down")
for _ in range(2):                                             # dusts off his hands
    ep.cue(bowly.t + 0.08, "tap.wav", 0.3)
    bowly.pose(0.12, arms="hold").pose(0.12, arms="down")
A.smug_to_camera(ep, bowly, 1.1)                               # (safety first.)
bowly.set(facing=1)

# ---- peel #2, take 2: kick it away
KICK = beats["peel #2: the kick"] = bowly.t
bowly.face(**F(A.ANNOYED, ly=6))
hold_walk(bowly, PEEL2 - 72.0, speed=70)                       # right. That peel is LEAVING.
bowly.wait(0.4)
bowly.pose(0.35, "out", legs="kick", kick=-0.8, arms="balance")    # wind up...
ep.cue(bowly.t - 0.3, C.slide_whistle(300, 600, 0.3, vibrato=False), 0.25)
bowly.pose(0.1, "in", kick=1.35)                               # ...and BOOT it
KT = bowly.t
peel.at(max(peel.t, KT)).set(visible=0)
fly(KT, 0.7, (PEEL2, BASE - 6.0), (PEEL2 + 30.0, -260.0), "peel", h=-40.0, spin=540.0)   # up, up and away
ep.cue(KT, "impact-soft-1.wav", 0.5)
ep.cue(KT + 0.05, C.slide_whistle(600, 1800, 0.7), 0.35)
bowly.wait(0.25).pose(0.25, kick=0.0, arms="down").set(legs="stand")
bowly.face(**F(A.SMUG, ly=-6)).wait(0.9)                       # (watches it go)
for _ in range(2):                                             # dusts off his hands
    ep.cue(bowly.t + 0.08, "tap.wav", 0.3)
    bowly.pose(0.12, arms="hold").pose(0.12, arms="down")
A.smug_to_camera(ep, bowly, 1.2)
bowly.face(**F(A.SMUG, lx=4))
bowly.pose(0.3, "out", legs="kick", kick=0.6, x=PEEL2 - 50.0)  # ...on he goes - one foot up...
FREEZE = beats["...and down it comes"] = bowly.t + 0.05
fly(FREEZE - 0.8, 0.8, (PEEL2 + 10.0, -260.0), (PEEL2, BASE - 6.0), "peel", h=0.0, spin=-420.0)
ep.cue(FREEZE - 0.8, C.slide_whistle(1600, 500, 0.8), 0.35)
peel.at(max(peel.t, FREEZE)).set(visible=1, x=PEEL2, y=BASE - 4.0, spin=0.0, loc="street")
ep.cue(FREEZE, "paper-handle-2.wav", 0.35)
silences.append((FREEZE - 0.2, FREEZE + 3.8))
bowly.wait(0.05).face(**F(A.ALARM, eye=1.3, ly=8)).set(arms="balance")   # ...right under his foot. FREEZE.
ep.cue(FREEZE + 0.3, C.tick_tock(4, 0.45), 0.35)
for _ in range(4):                                             # wobbling, on one leg
    bowly.pose(0.22, lean=-4.0).pose(0.23, lean=4.0)
bowly.pose(0.2, lean=0.0)
bowly.pose(0.9, "inout", kick=0.0, x=bowly.st["x"] - 10.0).set(legs="stand", arms="down")   # slowly... back
bowly.face(**F(A.BLISS)).wait(0.6)                             # phew
ep.cue(bowly.t - 0.5, C.boop(600, 300, 0.25), 0.3)
bowly.face(**F(A.ANNOYED, ly=-8, lx=-2)).wait(1.2)             # ...a long look up at Pidge
later(pidge, bowly.t - 1.0).face(lid_l=0.1)
A.pidge_coo(ep, pidge, 1.0)                                    # (who, me?)

# ---- take 3: no run-up - a standing long jump
JUMP = beats["peel #2: the standing long jump"] = bowly.t
bowly.face(**F(A.CONTENT, lx=-6, ly=6))
backpedal(bowly, BOARD_X + 74.0, speed=60)                     # a careful step back...
ep.cue(bowly.t, "tap.wav", 0.4)                                # (tok - the board. Right behind him.)
bowly.face(**F(A.ALARM, lx=-7, ly=8)).wait(0.6)
ep.cue(bowly.t - 0.5, C.xylo(C.hz("C5"), 0.3), 0.3)
bowly.face(**F(A.SMUG, lx=-5, ly=6)).wait(0.7)                 # (...and behind it, the hatch. Safety first.)
A.smug_to_camera(ep, bowly, 0.8)
for k in range(3):                                             # swing... swing... swing...
    ep.cue(bowly.t, C.boing(0.35, 200 + 60 * k), 0.3)
    bowly.pose(0.25, "inout", arms="up", bend=-8.0).pose(0.25, "inout", arms="down", bend=25.0, sy=0.94)
bowly.face(**F(A.DETERMINED))
bowly.arc(0.85, DOLLY0, BASE - 18.0, -230, arms="up", bend=0.0, sy=1.0)   # ...JUMP!
ep.cue(bowly.t, "impact-wood-light.wav", 0.5)                  # ...cleared it! ...onto the greengrocer's trolley
bowly.face(**F(A.BLISS)).set(arms="hips").wait(0.6)
ROLL = beats["the trolley"] = bowly.t
ep.cue(ROLL, C.slide_whistle(400, 1300, 1.6), 0.35)
ep.cue(ROLL, C.reel(1.6), 0.3)
bowly.face(**F(A.ALARM, eye=1.2)).pose(1.6, "in", x=DOLLY_STOP, arms="windmill",
                                         arm_phase=bowly.st["arm_phase"] + 4.0)
dolly.at(ROLL).pose(1.6, "in", x=DOLLY_STOP)
later(pidge, ROLL + 0.2)
A.pidge_fly(ep, pidge, 900.0, 312.0, 1.3, -80)                 # (Pidge follows, for a better view)
pidge.set(facing=-1)
CRASH = beats["into the bin"] = bowly.t
ep.cue(CRASH, C.clank(), 0.7)
ep.cue(CRASH, "impact-wood-light.wav", 0.5)
bowly.arc(0.35, BIN_X - 38.0, BIN_TOP + 45.0, -130, rot=160.0, arms="dive")   # ...head first...
INBIN = bowly.t
bowly.set(visible=0, rot=0.0)
marks["bin_legs"] = (INBIN, INBIN + 2.8)
marks["bin_hits"].append(INBIN)
ep.cue(INBIN, C.bonk(), 0.8)
ep.cue(INBIN, "dry-thud.wav", 0.6)
ep.cue(INBIN + 0.1, "coins-clink-sequence.wav", 0.35)
ep.shake(INBIN, 10, 0.4)
silences.append((CRASH, INBIN + 5.4))
for k in range(6):
    ep.cue(INBIN + 0.5 + 0.38 * k, C.squeak(), 0.25)
POP = INBIN + 2.8
bowly.at(POP).set(visible=1, x=BIN_X, y=BASE + 20.0, legs="stand", arms="up", facing=1).face(**F(A.ALARM))
ep.cue(POP, "pop-2.wav", 0.5)
marks["hat"].append([POP, None, "fish"])                       # (a fish skeleton on his hat)
bowly.arc(0.35, 960.0, BASE - 140.0, -60).set(legs="sit")      # POP - out backwards...
bowly.arc(0.35, 850.0, float(BASE), -10)                       # ...and down on his bottom
ep.cue(bowly.t, "dry-thud.wav", 0.5)
bowly.set(arms="down").face(**A.DEADPAN).wait(2.2)
pidge_laughs(bowly.t - 1.8, 1.8)
A.stand_up(ep, bowly, 0.5)
bowly.face(**F(A.DEADPAN, ly=-8)).wait(0.8)                    # (something on his hat...)
bowly.pose(0.3, arms="tip")
FISH_OFF = bowly.t
marks["hat"][-1][1] = FISH_OFF
bowly.set(prop="fishbones").pose(0.35, arms="hold").face(**F(A.DEADPAN, lx=6, ly=2))
ep.cue(FISH_OFF, C.boop(400, 250, 0.2), 0.3)
bowly.wait(1.2)                                                # a long look at it...
bowly.pose(0.2, "out", arms="reach")                           # ...and back in the bin it goes
FLICK = bowly.t
bowly.set(prop="")
fly(FLICK, 0.6, hand(bowly.st), (BIN_X, BIN_TOP + 4.0), "fishbones", h=-120, spin=360)
ep.cue(FLICK + 0.6, "coin-drop.wav", 0.35)
marks["bin_hits"].append(FLICK + 0.6)
bowly.pose(0.3, arms="down")
later(pidge, FISH_OFF - 0.5)
pick_peel(PEEL2, dur=1.2, h=-80)                               # meanwhile, Pidge collects the peel...
A.pidge_fly(ep, pidge, 690.0, 312.0, 0.9, -50)                 # ...and waits on the cafe's awning
pidge.set(facing=1)

# ---- paranoid: the magnifying glass (and a peel on his hat)
MAG = beats["paranoid: the magnifying glass"] = bowly.t + 0.3
bowly.wait(0.3).face(**F(A.DETERMINED, eye=1.1))
A.from_pocket(ep, bowly, "magnifier", arms="pick")
bowly.pose(0.35, bend=38.0).face(**F(A.DETERMINED, ly=8))
ep.cue(bowly.t, C.drumroll(0.4), 0.12)
hold_walk(bowly, 900.0, speed=50, arms="pick", rate=8)         # step... by careful... step...
bowly.arc(0.6, 1062.0, float(BASE), -60)                       # (over the trolley)
hold_walk(bowly, 1150.0, speed=50, arms="pick", rate=8)
bowly.pose(0.35, bend=0.0, arms="sip").face(**F(A.DETERMINED, eye=1.2, lx=-6))   # the glass to his eye: left...
LOOK = bowly.t
bowly.wait(1.0).face(**F(A.DETERMINED, eye=1.2, lx=6)).wait(1.0)                 # ...right...
later(pidge, LOOK - 0.9)
hx_, hy_, _ = hat_top(bowly.st)
pidge.set(fly=1, facing=1)                                     # ...while, overhead, a quiet little pass...
ep.cue(pidge.t, "whoosh-soft.wav", 0.2)
pidge.arc(0.9, hx_ - 59.0, hy_ - 60.0 + 51.0, -40)
DROP = pidge.t
pidge.set(carry="")
fly(DROP, 0.25, (hx_, hy_ - 60.0), (hx_, hy_), "peel", h=0.0)  # ...and the peel lands on his hat
marks["hat"].append([DROP + 0.25, None, "peel"])
ep.cue(DROP + 0.25, "paper-handle-1.wav", 0.15)
pidge.arc(0.6, POLE_X, SIGN_TOP, -40).set(fly=0, facing=-1)    # (to the bus stop sign, to watch)
later(bowly, DROP + 0.4).pose(0.35, bend=38.0, arms="pick").face(**F(A.DETERMINED, ly=8))
hold_walk(bowly, WAIT_X, speed=50, arms="pick", rate=8)        # (on he searches: nothing, nothing, nothing)
bowly.pose(0.35, bend=0.0).face(**F(A.SMUG))                   # Not a single peel on the whole street.
A.into_pocket(ep, bowly)
A.smug_to_camera(ep, bowly, 1.0)
bowly.set(arms="tip").pose(0.25, hat_lift=22.0)                # he tips his hat to us...
SLIDE = beats["the peel on his hat"] = bowly.t
marks["hat"][-1][1] = SLIDE
hx_, hy_, _ = hat_top(bowly.st)
PEEL3 = bowly.st["x"] + 103.0
fly(SLIDE, 0.45, (hx_ + 20.0, hy_), (PEEL3, BASE - 6.0), "peel", h=-30, spin=200)   # ...and it slides off the brim
peel.at(max(peel.t, SLIDE + 0.45)).set(visible=1, x=PEEL3, y=BASE - 4.0, spin=0.0, loc="street")
ep.cue(SLIDE + 0.45, "paper-handle-2.wav", 0.35)
bowly.pose(0.3, hat_lift=0.0).set(arms="down")
bowly.face(**F(A.ALARM, ly=8, eye=1.3)).wait(1.0)              # ...!
silences.append((SLIDE, SLIDE + 3.4))
bowly.face(**F(A.DEADPAN)).wait(1.3)                           # (to us.)
A.pick_up(ep, bowly)                                           # two fingers...
peel.at(max(peel.t, bowly.t)).set(visible=0)
bowly.set(prop="peel")
bowly.pose(0.35, "back", bend=0.0, sy=1.0, arms="hold").face(**F(A.ANNOYED, lx=6, ly=2)).wait(0.9)   # arm's length
bowly.pose(0.25, "out", arms="tip")                            # ...and over his shoulder - without even looking
TOSS = bowly.t
bowly.set(prop="")
fly(TOSS, 1.1, hand(bowly.st), (BIN_X, BIN_TOP + 6.0), "peel", h=-260, spin=-900)
ep.cue(TOSS, "whoosh-short.wav", 0.35)
ep.cue(TOSS + 1.1, "coin-drop.wav", 0.4)
ep.cue(TOSS + 1.2, "stinger-win-brass.wav", 0.4)
marks["bin_hits"].append(TOSS + 1.1)
bowly.pose(0.3, arms="down")
bowly.face(**A.SMUG).wait(1.1)                                 # swish. Nothing but bin.
A.smug_to_camera(ep, bowly, 1.2)

# ---- the bakery: BACK IN 5 MIN
SHOP_DOOR.sign = [(0.0, "BACK 5 MIN")]
BAK = beats["the bakery: BACK IN 5 MIN"] = bowly.t
bowly.face(**F(A.CONTENT, lx=6, ly=-3)).wait(1.0)              # reads the sign on the door...
bowly.face(**F(A.DEADPAN, lx=6, ly=-3)).wait(1.2)              # ...back in five minutes.
for _ in range(4):                                             # taps his foot
    ep.cue(bowly.t + 0.1, "tap.wav", 0.3)
    bowly.pose(0.18, legs="kick", kick=0.25).pose(0.18, kick=0.0)
bowly.set(legs="stand")
ep.cue(bowly.t, C.xylo_run(["E5", "G5", "E5", "C5", "D5", "E5"], step=0.24), 0.2)   # whistles
bowly.face(**F(A.CONTENT, lx=-5, ly=-6)).wait(1.0).face(**F(A.CONTENT, lx=5, ly=-6)).wait(0.9)
bowly.pose(0.3, arms="watch").face(**F(A.ANNOYED, lx=3, ly=4)).wait(1.0).pose(0.3, arms="down")   # his watch
SNOWPILE = beats["...and waits (it snows)"] = bowly.t          # ...and waits. Eyes shut. Time passes. It snows.
marks["hat"].append([SNOWPILE, None, "snow"])
ep.cue(SNOWPILE, C.tick_tock(16, 0.45), 0.35)
bowly.face(**F(A.DEADPAN, lid_l=0.93, lid_r=0.93, smile=-0.2))
for _ in range(15):                                            # (shivering)
    bowly.pose(0.25, x=WAIT_X + 2.0).pose(0.25, x=WAIT_X - 2.0)
bowly.pose(0.1, x=WAIT_X)
later(pidge, SNOWPILE + 0.6)                                   # ...meanwhile, Pidge: down to the bin...
A.pidge_fly(ep, pidge, BIN_X + 40.0, BIN_TOP - 8.0, 1.0, -50)
pidge.set(facing=-1)
for _ in range(2):                                             # ...rummage, rummage...
    ep.cue(pidge.t + 0.1, "paper-shuffle.wav", 0.2)
    pidge.pose(0.2, "in", peck=1.0).pose(0.2, "out", peck=0.0)
ep.cue(pidge.t, "coins-clink-sequence.wav", 0.15)
pidge.pose(0.2, "in", peck=1.0).set(carry="peel").pose(0.25, "out", peck=0.0)   # ...the peel, back out of the bin
place_peel(PEELD, "street", dur=1.0, h=-60)                    # ...and on the pavement, right by the bakery door
A.pidge_fly(ep, pidge, FASCIA[0], FASCIA[1], 1.0, -40)         # (then up on the bakery's sign, to watch)
pidge.set(facing=-1)
OPEN_SHOP = max(bowly.t, pidge.t) + 0.3
marks["baker"] = (OPEN_SHOP - 0.9, OPEN_SHOP + 0.7)            # (the baker, in the door's window...)
SHOP_DOOR.sign.append((OPEN_SHOP, "OPEN"))                     # ...flips the sign: OPEN
ep.cue(OPEN_SHOP - 0.7, C.boop(500, 700, 0.1), 0.2)
ep.cue(OPEN_SHOP, "bell-ding.wav", 0.5)
later(bowly, OPEN_SHOP).face(**F(A.BLISS)).pose(0.25, "out", sy=1.08).pose(0.25, "back", sy=1.0)   # OPEN!
HEAPT = bowly.t
marks["hat"][-1][1] = HEAPT                                    # (the snow slides off his hat, behind him)
hx_, hy_, _ = hat_top(bowly.st)
fly(HEAPT, 0.4, (hx_, hy_), (bowly.st["x"] - 70.0, BASE - 2.0), "snowpile", h=-30)
marks["heap"] = (HEAPT + 0.4, bowly.st["x"] - 70.0)
ep.cue(HEAPT + 0.4, C.thwump(), 0.35)
bowly.face(**F(A.DETERMINED)).pose(0.3, "out", legs="kick", kick=0.6, x=WAIT_X + 10.0)   # one eager stride...
RUSH = beats["the peel by the bakery door"] = bowly.t
bowly.face(**F(A.ALARM, eye=1.35, ly=8)).set(arms="balance")   # ...FREEZE. (That peel. Again.)
ep.cue(RUSH, C.xylo(C.hz("G6"), 0.4), 0.4)
silences.append((RUSH - 0.1, RUSH + 3.2))
for _ in range(3):
    bowly.pose(0.22, lean=-4.0).pose(0.23, lean=4.0)
bowly.pose(0.2, lean=0.0).pose(0.6, kick=0.0).set(legs="stand", arms="down")
bowly.face(**F(A.ANNOYED, lx=6, ly=-9)).wait(1.2)              # (up at the bakery's sign: Pidge)
later(pidge, bowly.t - 1.0).set(fly=1).wait(0.6).set(fly=0)    # (Pidge gives a little wave of the wing)
ep.cue(pidge.t - 0.5, C.coo(1), 0.3)
bowly.face(**F(A.SMUG, ly=6)).arc(0.6, SHOP_DOOR.cx - 30.0, float(BASE), -60)   # hop
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
bowly.pose(0.15, "in", sx=0.92, sy=0.92, y=BASE - 8.0)         # ...straight into the door. It doesn't push.
DOORBONK = bowly.t
ep.cue(DOORBONK, C.bonk(), 0.8)
ep.cue(DOORBONK, "impact-wood-light.wav", 0.4)
ep.shake(DOORBONK, 8, 0.3)
bowly.set(stars=1).pose(0.25, "back", sx=1.0, sy=1.0, y=float(BASE)).face(**F(A.ALARM, eye=1.2))
bowly.wait(0.9).set(stars=0).face(**A.DEADPAN).wait(1.1)       # (...to us)
pidge_laughs(bowly.t - 0.7, 1.5, back=lambda tt: follow(tt, cut=True))
bowly.face(**A.SHEEPISH)
A.go_in(ep, bowly, SHOP_DOOR, speed=80)                        # it PULLS. (The shop bell: ting-a-ling.)
T_SHOP = [e for e in SHOP_DOOR.events if e[1] == 1.0][-1][0]
ep.cue(T_SHOP + 0.05, "bell-ding.wav", 0.35)
ep.cue(T_SHOP + 0.2, "bell-ding.wav", 0.28)
INSHOP = beats["inside the bakery (through the window)"] = bowly.t
marks["inside"] = INSHOP                                       # (we watch him through the shop window)
ep.cue(INSHOP + 1.4, C.xylo_run(["C6", "E6", "G6"], step=0.12), 0.2)
ep.cue(INSHOP + 3.2, "cash-register-cha-ching.wav", 0.5)
ep.cue(INSHOP + 3.8, "coins-handful-1.wav", 0.3)
ep.cue(INSHOP + 5.7, "bell-ding.wav", 0.35)
later(pidge, INSHOP + 1.0)
A.pidge_fly(ep, pidge, POLE_X, SIGN_TOP, 1.0, -40)             # (Pidge moves to the bus stop sign)
pidge.set(facing=-1)
A.come_out(ep, bowly, SHOP_DOOR, t=INSHOP + 5.6, prop="cake", arms="carry", facing=-1)   # ...out: THE CAKE
CAKE = beats["THE CAKE"] = bowly.t
ep.cue(CAKE, "stinger-win-brass.wav", 0.5)
bowly.face(**F(A.BLISS)).wait(1.4)
A.smug_to_camera(ep, bowly, 1.1)
bowly.face(**F(A.ALARM, ly=8, eye=1.2)).wait(0.8)              # (the peel - still by the door)
bowly.face(**F(A.SMUG, ly=6)).wait(0.6)
bowly.arc(0.7, 1180.0, float(BASE), -60, arms="carry")         # a careful hop over it, cake and all
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
wobble(bowly, 2)

# ================================================================== ACT 3 - HOMEWARD, WITH THE CAKE
RAID = beats["Pidge vs. the cherry"] = bowly.t + 0.2
later(pidge, RAID).face(lid_l=0.55)                            # (Pidge, on the bus stop sign, has seen the cherry)
pidge.wait(0.9)
bx = bowly.st["x"]
t0 = pidge.t
ep.cue(t0, C.slide_whistle(1400, 800, 0.5), 0.3)
pidge_path([(bx + 10.0, 230.0), (bx - 90.0, 400.0), (bx - 160.0, 380.0), (BIN_X + 30.0, BIN_TOP - 8.0)], 1.6)
later(bowly, t0 + 0.4).set(facing=1).face(**F(A.ALARM, eye=1.2, ly=-6))   # a dive at the cake - he turns away
ep.cue(t0 + 0.4, "whoosh-short.wav", 0.3)                      # just in time (Pidge ends up on the bin, behind him)
bowly.pose(0.15, sx=0.92).pose(0.15, sx=1.0)
pidge.set(facing=1)
bowly.face(**F(A.SMUG, ly=-4)).wait(1.4)                       # (ha.)
SNEAK = beats["the sneeze"] = max(bowly.t, pidge.t) + 0.5      # Pidge: quietly, from behind... onto his HAT
hx_, hy_, _ = hat_top(bowly.st)
later(pidge, SNEAK)
pidge.set(fly=1, facing=1)
pidge.arc(0.9, hx_ - 8.0, hy_, -60).set(fly=0, facing=1)
ep.cue(pidge.t, "tick-soft.wav", 0.15)
later(bowly, SNEAK).face(**A.CONTENT).wait(1.3)                # (feels nothing)
pidge.wait(0.3).pose(0.5, "out", peck=0.6)                     # ...leans... stretches... for the cherry...
bowly.face(**F(A.CONTENT, lid_l=0.5, lid_r=0.5, smile=-0.1))   # ...his nose twitches...
for k, lean in enumerate((-5.0, -9.0, -13.0)):                 # ah... ah... AH...
    t0 = bowly.t
    ep.cue(t0, C.boop(300 + 90 * k, 520 + 90 * k, 0.35), 0.4)
    bowly.pose(0.45, "out", lean=lean).face(**F(A.CONTENT, lid_l=0.7 + 0.1 * k, lid_r=0.7 + 0.1 * k,
                                                 smile=-0.3))
    ride_hat(t0, 0.45, "out", dx=-8.0)
    bowly.wait(0.35)
    pidge.wait(max(0.0, bowly.t - pidge.t))
CHOO = bowly.t
bowly.pose(0.08, "in", lean=16.0).face(**F(A.ALARM, lid_l=0.9, lid_r=0.9, smile=0.0))   # ...CHOO!
ep.cue(CHOO, C.hiss(0.3), 0.6)
ep.cue(CHOO, "impact-soft-1.wav", 0.5)
mx_, my_ = mouth(bowly.state_at(CHOO + 0.08))
spray(CHOO + 0.05, 0.6, mx_, my_, (220, 420), (-60, 40), n=12, size=7, seed=33, grav=200.0)
silences.append((CHOO - 1.8, CHOO + 3.8))
later(pidge, CHOO + 0.08).set(fly=1, peck=0.0)                 # ...and Pidge is launched off his hat...
ep.cue(CHOO + 0.08, C.slide_whistle(900, 1500, 0.4), 0.35)
pidge.arc(0.45, SHOP_DOOR.x0 - 24.0, 420.0, -50)               # ...SPLAT. Flat against the bakery door.
SPLATP = pidge.t
pidge.set(fly=0, sx=0.45)
ep.cue(SPLATP, "impact-soft-2.wav", 0.6)
ep.cue(SPLATP, C.bonk(), 0.4)
ep.shot(SPLATP + 0.05, "hold", cut=True, cx=SHOP_DOOR.x0 - 30.0, cy=470.0, zoom=2.0)   # (close on the door)
pidge.wait(0.5)
ep.cue(pidge.t, C.slide_whistle(900, 300, 0.9), 0.3)
pidge.pose(0.9, "in", y=float(BASE))                           # ...and slides down it.
pidge.set(sx=1.0, sy=0.8)
DAZE = pidge.t
marks["dazed"] = (DAZE, DAZE + 2.0)
ep.cue(DAZE, C.tweet(3), 0.3)
follow(DAZE + 0.9, cut=True)
bowly.pose(0.4, "back", lean=0.0).face(**A.CONTENT)
later(bowly, DAZE + 1.0).wait(0.3)                             # (sniff.)
ep.cue(bowly.t - 0.2, C.boop(400, 300, 0.12), 0.3)
bowly.face(**F(A.BLISS, smile=0.5)).wait(1.4)                  # (bless me. He never noticed a thing.)
pidge.wait(1.9).set(sy=1.0).face(lid_l=0.6)                    # Pidge, back on its feet - and NOT pleased
ep.cue(pidge.t, C.coo(2), 0.35)
pidge.wait(0.6)
pidge_path([(1250.0, 300.0), (1000.0, 300.0), (CRATE_X + 72.0, BASE - 112.0)], 1.4)   # REVENGE: the banana crate
pidge.set(facing=-1)
STORM = beats["Pidge's revenge: a crate of bananas"] = pidge.t + 0.3
pidge.wait(0.3)
marks["storm"] = (STORM, STORM + 0.3 * len(FIELD))
ep.cue(STORM, C.crunch(10), 0.4)
ep.cue(STORM + 0.1, C.slide_whistle(600, 1600, 2.2, vibrato=True), 0.25)
for k, fx in enumerate(FIELD):                                 # peel! peel! peel! peel!
    tk = STORM + 0.3 * k
    pidge.pose(0.12, "in", peck=1.0).pose(0.18, "out", peck=0.0)
    rot = (-30, 15, -10, 25, -20, 10, -5)[k % 7]
    fly(tk + 0.12, 0.5, (CRATE_X, BASE - 130.0), (fx, BASE - 6.0), "peel", h=-140, spin=360 + rot)
    marks["field"].append([tk + 0.62, fx, rot, None])
    ep.cue(tk + 0.62, "paper-handle-2.wav", 0.15)
STRAY = STORM + 0.3 * len(FIELD)                               # ...and one more, a long one...
pidge.pose(0.12, "in", peck=1.0).pose(0.18, "out", peck=0.0)
pidge.face(lid_l=0.5).wait(0.6)
A.pidge_fly(ep, pidge, SLAMP, 236.0, 1.4, -80)                 # ...and off to the street lamp, to watch
pidge.set(facing=1)
later(bowly, STORM - 0.2).face(**F(A.ALARM, eye=1.2, lx=-6))   # (...what's that bird up to?)
CAKE_TOP = hand(bowly.st)
CAKE_TOP = (CAKE_TOP[0], CAKE_TOP[1] - 128.0)
fly(STRAY + 0.12, 0.6, (CRATE_X, BASE - 130.0), CAKE_TOP, "peel", h=-220, spin=380)   # ...right onto his cake.
LANDS = STRAY + 0.72
marks["cake_peel"] = [LANDS, None]
ep.cue(LANDS, "paper-handle-1.wav", 0.35)
bowly.wait(max(0.0, LANDS - bowly.t)).face(**F(A.ALARM, eye=1.3, ly=-4, lx=-5)).wait(1.0)   # ...!
bowly.face(**A.DEADPAN).wait(0.9)                              # (hands full.)
bowly.face(**F(A.DETERMINED, lx=-5, ly=-4)).pose(0.3, sy=1.06)  # a deep breath... and BLOW
PUFF = bowly.t
mx_, my_ = mouth(bowly.st)
spray(PUFF, 0.6, mx_ - 6, my_ - 6, (-320, -200), (-200, -110), n=9, size=9, seed=61, grav=-40.0)
ep.cue(PUFF, C.hiss(0.35), 0.45)
marks["cake_peel"][1] = PUFF + 0.1
fly(PUFF + 0.1, 0.8, CAKE_TOP, (1262.0, BASE - 6.0), "peel", h=-260, spin=-640)   # (up, over his head, gone)
marks["field"].append([PUFF + 0.9, 1262.0, 12, None])
ep.cue(PUFF + 0.9, "paper-handle-2.wav", 0.25)
bowly.pose(0.3, sy=1.0).face(**A.SMUG).wait(0.8)
hold_walk(bowly, 1100.0, speed=50, arms="carry")               # (homeward: past the bin...)
wobble(bowly, 2, 7.0)                                          # (careful... careful...)
bowly.arc(0.6, 880.0, float(BASE), -45, arms="carry")          # (...a careful hop over the trolley...)
bowly.face(**F(A.CONTENT))
hold_walk(bowly, 820.0, speed=50, arms="carry")
MINES = beats["the minefield"] = bowly.t
wide(MINES - 0.3, cut=False, cx=650.0, cy=478.0, zoom=1.22, ease_s=0.8)
bowly.face(**F(A.ALARM, eye=1.25, ly=8)).wait(1.4)             # ...a MINEFIELD.
bowly.face(**F(A.DEADPAN, ly=8)).wait(1.0)
bowly.face(**F(A.DETERMINED, ly=8)).wait(0.5)
TIP = bowly.t
for gx in (675.0, 545.0):                                      # tippy-toe, gap to gap, in 3/4 time
    bowly.arc(0.5, gx, float(BASE), -34, arms="carry")
    ep.cue(bowly.t, C.pizz(C.hz("E4"), 0.3), 0.3)
    wobble(bowly, 1, 5.0, 0.25)
bowly.pose(0.3, "out", legs="kick", kick=0.6).face(**F(A.DETERMINED, ly=8, lx=-4))   # ...and the next gap is...
DEAD = beats["dead end"] = bowly.t
bowly.face(**F(A.ALARM, eye=1.3, ly=8, lx=-5)).wait(1.5)       # ...there isn't one.
ep.cue(DEAD, C.xylo_run(["C5", "B4", "A4", "G4"], step=0.18), 0.3)
bowly.pose(0.3, kick=0.0).set(legs="stand").face(**F(A.DEADPAN)).wait(1.1)
for gx in (675.0, 820.0):                                      # tippy-toe back out
    bowly.arc(0.45, gx, float(BASE), -30, arms="carry")
    ep.cue(bowly.t, C.pizz(C.hz("C4"), 0.3), 0.3)
    bowly.wait(0.35)
waltzes.append((TIP - 0.2, bowly.t + 0.2))
bowly.face(**F(A.CONTENT, lx=-2, ly=10)).wait(0.9)             # ...round it, then. By the road.
ROAD = beats["round by the road"] = bowly.t
road_silence = []
for kind, honk, dur in (("car", C.honk(), 0.8), ("lorry", C.brass(98.0, 0.9), 1.0), ("plough", C.brass(147.0, 0.3), 1.4)):
    bowly.arc(0.45, 790.0, BASE + 104.0, -30, arms="carry", sx=1.1, sy=1.1)   # (down off the kerb...)
    ep.cue(bowly.t, "tap.wav", 0.3)
    hold_walk(bowly, 735.0, speed=60, arms="carry")
    HONK = bowly.t + 0.2
    ep.cue(HONK, honk, 0.8)                                    # HONK!  (car, lorry... then a snowplough: BEEP BEEP)
    ep.cue(HONK + 0.35, honk, 0.7)
    bowly.wait(0.2).face(**F(A.ALARM, eye=1.5, lx=8))
    bowly.arc(0.4, 800.0, float(BASE), -70, arms="carry", sx=1.0, sy=1.0)   # back up on the pavement - just in time
    CAR = bowly.t + 0.1
    marks["cars"].append((CAR, dur, kind))                     # VROOM
    ep.cue(CAR, C.motor(dur + 0.2, {"car": 60.0, "lorry": 40.0, "plough": 34.0}[kind]), 0.6)
    ep.cue(CAR, "whoosh-medium-1s.wav", 0.5)
    road_silence.append((HONK - 0.2, CAR + 3.0))
    if kind != "plough":
        for j in range(4 if kind == "car" else 6):             # (the wind of it spins him round)
            bowly.set(facing=1 if j % 2 == 0 else -1).wait(0.12)
        bowly.set(facing=-1)
        wobble(bowly, 2, 8.0, 0.2)
        bowly.face(**F(A.DEADPAN)).wait(1.2 if kind == "car" else 1.6)   # (...no.)
        continue
    bowly.pose(0.2, arms="up").face(**F(A.ALARM, eye=1.4, lx=8))   # (the cake - UP, out of the way...)
    WAVE = CAR + dur * (2000.0 - 950.0) / 2600.0               # ...as the plough's wave of snow hits the pavement
    later(bowly, WAVE).face(**F(A.DEADPAN, ly=-2))
    marks["mound"] = [WAVE, 800.0, None]
    spray(WAVE - 0.1, 0.7, 860.0, BASE - 60.0, (-260, 60), (-420, -140), n=22, size=15, seed=71, grav=900.0)
    ep.cue(WAVE, C.thwump(), 0.8)
    ep.cue(WAVE + 0.05, "impact-soft-3.wav", 0.5)
    BURIED = beats["...buried (by a snowplough)"] = WAVE
    bowly.wait(1.6)                                            # (buried up to the chin. Cake held high. Blink.)
    for _ in range(3):                                         # (wriggle, wriggle...)
        ep.cue(bowly.t, C.squeak(), 0.25)
        bowly.pose(0.15, x=804.0).pose(0.15, x=796.0)
    marks["mound"][2] = bowly.t
    bowly.arc(0.5, 880.0, float(BASE), -120, arms="up")        # ...and out
    ep.cue(bowly.t, "impact-soft-2.wav", 0.3)
    spray(bowly.t, 0.6, 880.0, BASE - 180, (-120, 120), (-160, -40), n=10, size=10, seed=72, grav=500.0)
    bowly.pose(0.3, arms="carry").face(**F(A.DEADPAN)).wait(1.4)   # (shakes off the snow. ...no.)
silences.extend(road_silence)
bowly.set(facing=1).face(**F(A.CONTENT, lx=6, ly=4)).wait(0.8)  # ...looks back...
bowly.set(idea=1).face(**A.SMUG)                               # the TROLLEY.
ep.cue(bowly.t, "pop-1.wav", 0.4)
ep.cue(bowly.t, C.xylo_run(["C6", "G6"], step=0.07), 0.3)
bowly.wait(1.0).set(idea=0)
bowly.arc(0.5, DOLLY_STOP + 6.0, BASE - 18.0, -50, arms="carry")   # hops on...
ep.cue(bowly.t, "impact-wood-light.wav", 0.4)
bowly.set(facing=-1).face(**F(A.DETERMINED)).wait(0.4)
for _ in range(2):                                             # ...a push, a push...
    ep.cue(bowly.t + 0.1, C.scrape(0.25), 0.3)
    bowly.pose(0.2, legs="kick", kick=-0.6).pose(0.2, kick=0.0)
bowly.set(legs="stand")
RIDE = beats["the trolley ride"] = bowly.t
RIDE_DUR = 2.6
wide(RIDE - 0.8, cut=False, ease_s=0.7)                        # (wide: the trolley, the board, the hatch)
follow(RIDE + RIDE_DUR + 2.2, ease_s=0.9, dx=80.0)
dolly.at(max(dolly.t, RIDE)).pose(RIDE_DUR, "in", x=DOLLY_END)
bowly.face(**F(A.BLISS)).pose(RIDE_DUR, "in", x=DOLLY_END + 6.0)
bowly.face(at=RIDE + RIDE_DUR - 0.7, **F(A.ALARM, eye=1.4))    # (...the board! the hatch!)
galops.append((RIDE - 0.2, RIDE + RIDE_DUR + 2.4))
ep.cue(RIDE, C.reel(RIDE_DUR), 0.35)
for fx in FIELD:                                               # squish - squish - squish (over the peels)
    k = math.sqrt(max(0.0, (DOLLY_STOP - fx) / (DOLLY_STOP - DOLLY_END)))
    ep.cue(RIDE + RIDE_DUR * k, C.squeak(), 0.2)
SMASH = RIDE + RIDE_DUR * math.sqrt((DOLLY_STOP - (BOARD_X + 22 + 56)) / (DOLLY_STOP - DOLLY_END))
marks["board"].append((SMASH, None))                           # the trolley knocks his board flying - down the cellar
fly(SMASH, 0.55, (BOARD_X, BASE - 74.0), (HCX, BASE + 10.0), "board", h=-160, spin=-300)
ep.cue(SMASH, "impact-wood-light.wav", 0.6)
ep.cue(SMASH + 0.9, "dry-thud.wav", 0.35)
CLANG = beats["CLANG: the hatch"] = RIDE + RIDE_DUR
dolly.pose(0.12, "in", spin=-12.0, y=BASE + 8.0)               # (its front wheels drop into the hole - and it stays)
ep.cue(CLANG, C.clank(), 0.8)
ep.cue(CLANG, "impact-wood-light.wav", 0.5)
ep.shake(CLANG, 9, 0.35)
bowly.set(prop="", arms="up")                                  # he goes over the hatch - and so does the cake
fly(CLANG, 1.25, (DOLLY_END + 6.0 - 88.0, BASE - 18.0 - 152.0), (150.0 - 88.0, BASE - 152.0), "cake", h=-380)
bowly.arc(0.9, 150.0, float(BASE), -230, rot=-360.0)
ep.cue(bowly.t, "impact-wood-light.wav", 0.4)
bowly.set(rot=0.0).pose(0.1, arms="carry").face(**F(A.ALARM, ly=-8))
later(bowly, CLANG + 1.25).set(prop="cake").face(**F(A.BLISS))   # ...and lands in his hands. Not a crumb lost.
ep.cue(bowly.t, C.ta_da(), 0.45)
A.bow(ep, bowly, 0.5, 0.5)
DANCE = bowly.t                                                # (a little victory dance)
ep.cue(DANCE, C.xylo_run(["C5", "E5", "G5", "E5", "C5", "G4", "C5"], step=0.16), 0.3)
for k in range(3):
    bowly.set(facing=1 if k % 2 == 0 else -1).arc(0.32, 150.0 + (14 if k % 2 == 0 else -14), float(BASE), -26,
                                                  arms="carry")
bowly.set(facing=1).face(**F(A.DEADPAN, lx=6, ly=-8)).wait(0.9)   # ...the bird is watching. Ahem.
ep.cue(bowly.t - 0.7, C.boop(260, 200, 0.18), 0.3)
later(pidge, bowly.t - 0.8)
A.pidge_clap(ep, pidge, 4)                                     # (a slow round of applause from the lamp)
ep.cue(pidge.t - 1.6, C.coo(1), 0.25)
pick_peel(FIELD[0], dur=1.3, h=-90)                            # ...then Pidge picks up one of its peels...
marks["field"][0][3] = pidge.t - 0.16
later(bowly, pidge.t - 1.6).face(**F(A.CONTENT, lx=5, ly=7)).wait(1.1)   # (the trolley, nose-down in the cellar...)
bowly.face(**A.SMUG).wait(0.6)                                 # (...ah well.)
bowly.set(facing=-1).face(**A.SMUG)
hold_walk(bowly, -120.0, speed=75, arms="carry")               # ...and they head home
later(pidge, bowly.t - 1.4)
A.pidge_fly(ep, pidge, -140.0, 160.0, 1.4, -60)
pidge.set(visible=0)

# ================================================================== ACT 4 - HOME AGAIN
HOME2 = beats["home again"] = max(bowly.t, pidge.t) + 0.3
loc(HOME2, "home")
follow(HOME2, cut=True, dx=-60.0)
bowly.at(HOME2).set(x=1720.0, y=float(BASE), facing=-1, arms="carry", legs="stand", prop="cake")
hold_walk(bowly, 1580.0, speed=60, arms="carry")
bowly.face(**F(A.CONTENT, lx=-5, ly=-7)).wait(0.8)             # the lamppost. (He remembers.)
bowly.face(**F(A.SMUG, lx=-5, ly=-7)).wait(0.9)                # (not this time.)
ep.cue(bowly.t - 0.7, C.xylo_run(["G5", "C6"], step=0.09), 0.3)
hold_walk(bowly, 1250.0, speed=60, arms="carry")
later(pidge, bowly.t - 2.2).set(visible=1, x=1700.0, y=160.0, facing=-1, carry="peel", fly=1)
ep.cue(pidge.t, "whoosh-soft.wav", 0.25)
pidge.arc(1.4, LAMP_X, PERCH_Y, -40).set(fly=0, facing=-1)     # (Pidge lands on the lamp behind him)
STARE = beats["the stand-off"] = bowly.t + 0.3
ep.cue(STARE, C.xylo(C.hz("E6"), 0.5), 0.3)                    # (a feeling...)
bowly.wait(0.3).face(**F(A.CONTENT, lx=4)).wait(0.7)
bowly.set(facing=1).face(**F(A.ANNOYED, lid_l=0.6, lid_r=0.6, lx=4, ly=-6))   # he turns. Pidge. With a peel.
T0 = bowly.t + 0.2
silences.append((STARE, T0 + 6.0))
ep.shot(T0, "on", cut=True, actor=bowly, dy=-262.0, zoom=2.1)              # his eyes...
ep.cue(T0 + 0.2, C.slide_whistle(900, 1250, 0.7), 0.3)
later(pidge, T0 + 1.2).face(lid_l=0.6)
ep.shot(T0 + 1.2, "on", cut=True, actor=pidge, dy=-60.0, zoom=2.1)         # ...its eyes...
ep.cue(T0 + 1.4, C.slide_whistle(1250, 900, 0.7), 0.3)
ep.shot(T0 + 2.4, "on", cut=True, actor=bowly, dy=-262.0, zoom=2.4)        # ...his eyes.
wide(T0 + 3.2)
TUMBLE = T0 + 3.4                                              # (a snowball rolls by, like tumbleweed)
fly(TUMBLE, 2.2, (1700.0, BASE - 24.0), (-100.0, BASE - 24.0), "tumble", h=-22, spin=-1100)
ep.cue(TUMBLE, C.hiss(2.0), 0.25)
bowly.wait(5.6)
STALK = beats["Pidge stalks him up the path"] = bowly.t
follow(STALK + 0.6, ease_s=0.9, zoom=1.2, dx=110.0)            # (him, and the bird behind him)
later(pidge, STALK + 0.8)
pidge_path([(LAMP_X - 60.0, 420.0), (1380.0, float(BASE))], 0.9)   # (Pidge hops down onto the path...)
for k, (bx_to, px_to) in enumerate(((1050.0, 1200.0), (850.0, 1040.0), (650.0, 960.0))):
    bowly.set(facing=-1).face(**F(A.SMUG))                     # he walks on...
    t_go = bowly.t
    hold_walk(bowly, bx_to, speed=85, arms="carry")
    later(pidge, t_go + 0.4)
    pidge_hops(px_to)                                          # ...and so does Pidge, hop hop hop, peel in beak
    TURN = max(bowly.t, pidge.t) + 0.1
    later(bowly, TURN).set(facing=1).face(**F(A.ANNOYED, lid_l=0.55, lid_r=0.55, lx=5))   # he whips round...
    ep.cue(TURN, "whoosh-short.wav", 0.3)
    ep.cue(TURN, C.xylo(C.hz(("E6", "G6", "C7")[k]), 0.3), 0.3)
    later(pidge, TURN).set(facing=1).face(lid_l=0.1)          # ...Pidge, frozen, looking the other way
    if k == 2:
        pidge.pose(0.15, "in", peck=1.0)                       # (...just pecking at the snow. Innocently.)
        ep.cue(pidge.t, C.coo(1), 0.3)
    else:
        ep.cue(TURN + 0.3, C.coo(1), 0.25)
    bowly.wait(1.4)
    pidge.wait(max(0.0, bowly.t - pidge.t)).set(facing=-1).pose(0.1, peck=0.0)
backpedal(bowly, 520.0, speed=110, arms="carry")               # ...the last bit backwards, eyes on the bird
bowly.set(arms="carry")
DOORSTEP = beats["the front door: a cake on his head"] = bowly.t
follow(DOORSTEP, ease_s=0.9, zoom=1.35, dx=60.0)
bowly.set(facing=-1)
hold_walk(bowly, LOCK_X, speed=80, arms="carry")               # (hands full...)
bowly.face(**F(A.CONTENT, ly=-8)).pose(0.4, arms="up")         # ...so the cake goes on his HEAD
CAKE_ON_HEAD = bowly.t
bowly.set(prop="")
marks["hat"].append([CAKE_ON_HEAD, None, "cake"])
ep.cue(CAKE_ON_HEAD, "impact-soft-3.wav", 0.2)
bowly.pose(0.3, arms="down")
wobble(bowly, 2, 5.0, 0.2)
A.from_pocket(ep, bowly, "key", arms="reach")                  # the key...
LOCK = bowly.t
for _ in range(4):                                             # ...won't turn. Frozen.
    ep.cue(bowly.t + 0.05, "click-soft.wav", 0.4)
    bowly.pose(0.1, x=LOCK_X + 3.0).pose(0.1, x=LOCK_X - 3.0)
bowly.pose(0.1, x=LOCK_X).face(**F(A.ANNOYED)).wait(0.7)
bowly.pose(0.35, bend=22.0).face(**F(A.CONTENT, smile=-0.3, lid_l=0.4, lid_r=0.4))   # a warm breath on the lock...
for k in range(2):
    mx_, my_ = mouth(bowly.st)
    ep.cue(bowly.t, C.hiss(0.5), 0.3)
    spray(bowly.t, 0.9, mx_ - 10.0, my_, (-180, -90), (-30, 20), n=9, size=11, seed=40 + k, grav=-20.0)
    bowly.wait(0.7)
bowly.pose(0.3, bend=0.0).wait(0.2)
ep.cue(bowly.t + 0.05, "click-sharp.wav", 0.5)                 # ...click.
bowly.face(**A.SMUG).wait(0.5)
A.into_pocket(ep, bowly)
bowly.pose(0.25, arms="push")                                  # a push... (frozen shut, too)
ep.cue(bowly.t, "impact-wood-light.wav", 0.35)
bowly.pose(0.12, x=LOCK_X - 5.0).pose(0.15, x=LOCK_X).face(**F(A.ANNOYED)).wait(0.6)
bowly.pose(0.3, x=392.0, arms="down")                          # (a step closer...)
bowly.pose(0.25, "out", legs="kick", kick=-0.6, arms="balance")
bowly.pose(0.1, "in", kick=1.2)                                # ...and a kick at the bottom of it
DOOR_OPEN = bowly.t
ep.cue(DOOR_OPEN, C.bonk(), 0.6)
ep.cue(DOOR_OPEN + 0.05, C.creak(0.4), 0.4)
HOME_DOOR.set(DOOR_OPEN, 1.0, 0.35)                            # ...and the door: open
bowly.pose(0.25, kick=0.0).set(legs="stand", arms="down")
wobble(bowly, 2, 7.0, 0.2)                                     # (the cake! on his head!)
bowly.pose(0.3, x=LOCK_X).face(**A.BLISS).wait(0.4)
BIS = LOCK - 1.0                                               # meanwhile: sniff, sniff - Biscuit, from under the fence
later(biscuit, BIS).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, wag=0, sniff=0.0)
ep.cue(BIS, C.sniff(3), 0.4)
biscuit.wait(0.5)
B_AT = LOCK_X + 175.0
dur = (FX + 46.0 - B_AT) / 160.0
biscuit.pose(dur, "linear", x=B_AT, shown=FX - B_AT, run=biscuit.st["run"] + dur * 14)
biscuit.set(sniff=-0.6, wag=1)                                 # (nose up: cake!)
ep.cue(biscuit.t, C.sniff(4), 0.5)
later(biscuit, max(biscuit.t, DOOR_OPEN + 0.3))
for _ in range(2):                                             # (hop! hop! - he wants it)
    ep.cue(biscuit.t, C.yip(1), 0.45)
    biscuit.arc(0.4, biscuit.st["x"], float(BASE), -70)
SEE = beats["Biscuit"] = max(bowly.t, biscuit.t) + 0.1
later(bowly, SEE).set(facing=1).face(**F(A.ALARM, eye=1.3, ly=6))   # he turns round: BISCUIT.
ep.cue(SEE, C.xylo(C.hz("C5"), 0.3), 0.35)
wobble(bowly, 1, 7.0, 0.2)
bowly.pose(0.3, arms="up")                                     # the cake: off his head, up high, out of reach
GRAB2 = bowly.t
marks["hat"][-1][1] = GRAB2
bowly.set(prop="cake").face(**F(A.SMUG, ly=6))
later(biscuit, GRAB2 + 0.2).set(sniff=0.0)
for _ in range(2):                                             # (begging: a little spin...)
    ep.cue(biscuit.t, C.yip(1), 0.4)
    for fc_ in (1, -1):
        biscuit.set(facing=fc_).arc(0.18, biscuit.st["x"], float(BASE), -14)
ep.cue(biscuit.t, C.boop(500, 300, 0.3), 0.35)                 # (...a little whine)
for _ in range(3):                                             # no. no. no.
    bowly.face(**F(A.SMUG, lx=-5, ly=6)).wait(0.3).face(**F(A.SMUG, lx=5, ly=6)).wait(0.3)
later(pidge, GRAB2 + 0.5)                                      # ...and behind his back:
MATT = beats["behind his back: the doormat"] = pidge.t
wide(MATT + 0.2, cut=False, cx=760.0, zoom=1.12, ease_s=0.7)   # (wider: the bird's flight, behind his back)
pidge_path([(700.0, 260.0), (420.0, 190.0), (MAT_X + 72.0, float(BASE))], 1.8)
pidge.set(facing=-1).pose(0.14, "in", peck=1.0)
pidge.set(carry="")
peel.at(max(peel.t, pidge.t)).set(visible=1, x=MAT_X, y=BASE - 4.0, spin=0.0, loc="home")
ep.cue(pidge.t, C.pizz(C.hz("C3"), 0.6), 0.45)                 # (dun.)
ep.cue(pidge.t + 0.4, C.pizz(C.hz("G2"), 0.8), 0.45)           # (dunnn.)
pidge.pose(0.16, "out", peck=0.0)
pidge_path([(420.0, 190.0), (1000.0, 160.0), (LAMP_X, PERCH_Y)], 2.0)
pidge.set(facing=-1)
later(biscuit, bowly.t).set(wag=0)
biscuit.pose(0.5, sy=0.85, sniff=0.5)                          # (Biscuit gives up and flops down, sulking)
later(bowly, pidge.t - 0.8).pose(0.35, arms="carry").face(**F(A.BLISS))   # victory.
A.smug_to_camera(ep, bowly, 1.1)
bowly.set(facing=-1)
hold_walk(bowly, MAT_X + 22.0, speed=60, arms="carry")         # ...home, at last...
SLIP = beats["the doormat"] = bowly.t
ep.cue(SLIP, C.slide_whistle(600, 1500, 0.35), 0.5)
peel.at(max(peel.t, SLIP)).set(visible=0)
fly(SLIP, 0.5, (MAT_X, BASE - 6.0), (MAT_X + 160.0, BASE - 6.0), "peel", h=-24, spin=720)   # (zip)
peel.at(SLIP + 0.5).set(visible=1, x=MAT_X + 160.0, y=BASE - 4.0, loc="home")
X_SIT = MAT_X + 44.0
FALL_DUR = 1.9
fly(SLIP, FALL_DUR, hand(bowly.st), (X_SIT, BASE - 210.0 - 80.0), "cake", h=-420, spin=540)   # the cake: UP...
bowly.set(prop="").face(**F(A.ALARM, eye=1.4))
bowly.pose(0.35, "linear", legs="walk", arms="windmill", phase=bowly.st["phase"] + 12,
           arm_phase=bowly.st["arm_phase"] + 2.0)
bowly.pose(0.22, "in", legs="sit", x=X_SIT, arms="up")         # ...and HE goes DOWN
LANDB = bowly.t
ep.cue(LANDB, C.bonk(), 0.8)
ep.cue(LANDB, "dry-thud.wav", 0.5)
ep.shake(LANDB, 10, 0.35)
bowly.pose(0.2, arms="down").face(**F(A.ALARM, ly=-8, eye=1.3))   # ...looking up at it...
SPLAT = beats["SPLAT"] = SLIP + FALL_DUR
later(bowly, SPLAT - 0.4).face(**F(A.ALARM, ly=-8, eye=1.5))
marks["cream"] = [SPLAT, None]
marks["plate"] = SPLAT
marks["cherry_nose"] = [SPLAT, None]
ep.cue(SPLAT, C.thwump(), 0.9)
ep.cue(SPLAT, "impact-soft-1.wav", 0.5)
ep.shake(SPLAT, 8, 0.3)
spray(SPLAT, 0.6, X_SIT, BASE - 230, (-260, 260), (-220, -60), n=12, size=12, seed=21, grav=900, col=CREAM)
for bx_, r_ in ((X_SIT + 110.0, 15.0), (X_SIT + 175.0, 11.0), (X_SIT + 240.0, 13.0)):
    marks["blobs"].append([bx_, r_, SPLAT + 0.5, None])
silences.append((SLIP - 0.3, SPLAT + 5.0))
react(SPLAT + 0.2, bowly, 3.0, zoom=2.0, dy=-210.0, back=lambda tt: wide(tt, cx=850.0, zoom=1.1))
bowly.face(**A.DEADPAN).wait(3.0)                              # ...
later(biscuit, SPLAT + 1.4).set(sy=1.0, wag=1, sniff=0.0)      # Biscuit perks up - cream!
ep.cue(biscuit.t, C.yip(1), 0.4)
for b in sorted(marks["blobs"], key=lambda b: -b[0]):
    to = b[0] + 64.0
    d_ = max(0.25, abs(biscuit.st["x"] - to) / 180.0)
    biscuit.set(facing=-1).pose(d_, "linear", x=to, run=biscuit.st["run"] + d_ * 14)
    biscuit.pose(0.15, sniff=1.0)
    for _ in range(2):
        ep.cue(biscuit.t + 0.05, C.sniff(1), 0.45)
        biscuit.pose(0.15, sniff=0.6).pose(0.15, sniff=1.0)
    b[3] = biscuit.t
    biscuit.pose(0.15, sniff=0.0)
bowly.pose(0.3, arms="tip")                                    # a fingerful of cream...
bowly.set(prop="cream").pose(0.3, arms="sip")                  # ...tastes it...
ep.cue(bowly.t, C.boop(300, 700, 0.18), 0.3)
bowly.wait(0.4).set(prop="").face(**F(A.BLISS)).wait(1.5)      # ...mmm. Actually: delicious.
bowly.pose(0.3, arms="down")
later(pidge, SPLAT + 3.3)
A.pidge_laugh(ep, pidge, 2.6)                                  # Pidge laughs... and laughs...
TOPPLE = beats["topper: Pidge topples"] = pidge.t
pidge.set(laugh=1)
ep.cue(TOPPLE, C.slide_whistle(1000, 400, 0.6), 0.4)
pidge.arc(0.6, LAMP_X + 20.0, BASE - 10.0, -40)                # ...right off the lamp. Into the snow.
pidge.set(visible=0, laugh=0)
marks["pidge_in_snow"] = pidge.t
ep.cue(pidge.t, C.thwump(), 0.6)
ep.cue(pidge.t + 0.5, C.coo(1), 0.25)
later(bowly, pidge.t + 0.3).face(**F(A.BLISS, smile=0.9)).wait(1.8)    # (now THAT's funny.)
ep.cue(bowly.t - 1.6, C.xylo_run(["C5", "E5", "G5"], step=0.15), 0.25)
TAG = beats["tag: the last sneeze"] = bowly.t                  # ...ah... ah...
bowly.face(**F(A.CONTENT, lid_l=0.6, lid_r=0.6, smile=-0.2))
for k, lean in enumerate((-5.0, -9.0)):
    ep.cue(bowly.t, C.boop(320 + 90 * k, 540 + 90 * k, 0.35), 0.4)
    bowly.pose(0.4, "out", lean=lean).wait(0.3)
CHOO2 = bowly.t
bowly.pose(0.08, "in", lean=14.0)                              # ...CHOO! (the cream goes flying)
ep.cue(CHOO2, C.hiss(0.3), 0.6)
ep.cue(CHOO2, "impact-soft-2.wav", 0.4)
marks["cream"][1] = CHOO2 + 0.05
hx_, hy_, _ = head(bowly.state_at(CHOO2 + 0.08))
spray(CHOO2 + 0.05, 0.7, hx_ - 20, hy_, (-480, -160), (-160, 60), n=16, size=13, seed=51, grav=700.0, col=CREAM)
marks["cherry_nose"][1] = CHOO2 + 0.05                         # ...and the cherry pops up off his nose...
mx_, my_ = mouth(bowly.state_at(CHOO2 + 0.6))
fly(CHOO2 + 0.05, 1.0, (hx_, hy_ + 10), (mx_ - 6, my_ - 8), "cherry", h=-180, spin=360)
bowly.pose(0.4, "back", lean=0.0).face(**F(A.CONTENT, smile=0.2, ly=-8)).wait(0.6)
GULP = CHOO2 + 1.05
ep.cue(GULP, C.boop(500, 220, 0.16), 0.45)                     # ...gulp.
later(bowly, GULP + 0.1).face(**F(A.BLISS, smile=1.0)).wait(0.6)
LICK = beats["...and a lick from Biscuit"] = max(bowly.t, biscuit.t) + 0.1
later(biscuit, LICK).set(wag=1, sniff=0.0, sy=1.0)             # Biscuit comes round the front of him...
d_ = abs(biscuit.st["x"] - (X_SIT - 70.0)) / 200.0
biscuit.set(facing=-1).pose(d_, "linear", x=X_SIT - 150.0, run=biscuit.st["run"] + d_ * 14)
biscuit.set(facing=1).pose(0.3, "linear", x=X_SIT - 70.0, run=biscuit.st["run"] + 4)
for _ in range(2):                                             # ...and hops up to lick his (clean) face
    ep.cue(biscuit.t + 0.2, C.sniff(1), 0.5)
    biscuit.arc(0.45, X_SIT - 70.0, float(BASE), -128)
    ep.cue(biscuit.t - 0.25, C.boop(700, 900, 0.08), 0.3)
later(bowly, LICK + d_ + 0.3).face(**F(A.BLISS, smile=1.0, lx=-2))
for k in range(4):                                             # (he giggles)
    ep.cue(bowly.t + 0.25 * k, C.boop(600 - 40 * k, 760 - 40 * k, 0.1), 0.3)
bowly.pose(0.25, sy=1.04).pose(0.25, sy=1.0).pose(0.25, sy=1.04).pose(0.25, sy=1.0).wait(0.6)
END = beats["end card"] = max(bowly.t, biscuit.t) + 0.3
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


# ------------------------------------------------------------------ the scene (two locations)
def draw_car(p, x, y, kind="car"):
    """A little red car, a big blue lorry or a yellow snowplough, seen from the side, going left."""
    if kind == "plough":
        p.rect((x - 40, y - 150, x + 60, y - 30), (240, 186, 40), r=12, w=0)           # cab
        p.rect((x - 26, y - 136, x + 30, y - 96), (196, 222, 240), r=6, w=0)
        p.rect((x + 60, y - 100, x + 250, y - 30), (230, 170, 30), r=8, w=0)           # body
        p.rect((x + 30, y - 170, x + 50, y - 150), (240, 120, 40), r=4, w=0)           # warning light
        p.poly([(x - 150, y - 4), (x - 120, y - 96), (x - 50, y - 70), (x - 64, y - 4)], (230, 110, 40), w=0)
        p.line([(x - 64, y - 50), (x - 40, y - 50)], w=8, fill=(90, 90, 100))
        for k in range(5):                                                     # snow, flying off the blade
            p.ell((x - 190 - 26 * k, y - 120 - 20 * k, x - 150 - 26 * k, y - 84 - 20 * k), SNOWY, w=0)
        wheels = (x + 10, x + 200)
    elif kind == "lorry":
        p.rect((x - 230, y - 200, x + 90, y - 30), (70, 110, 180), r=10, w=0)         # the box
        p.rect((x - 300, y - 140, x - 226, y - 30), (60, 90, 150), r=14, w=0)          # the cab
        p.rect((x - 290, y - 128, x - 250, y - 92), (196, 222, 240), r=6, w=0)
        wheels = (x - 250, x - 60, x + 40)
    else:
        p.rect((x - 130, y - 76, x + 130, y - 16), (214, 52, 52), r=18, w=0)
        p.rect((x - 70, y - 124, x + 64, y - 70), (214, 52, 52), r=20, w=0)
        p.rect((x - 58, y - 114, x - 6, y - 78), (196, 222, 240), r=6, w=0)
        p.rect((x + 4, y - 114, x + 52, y - 78), (196, 222, 240), r=6, w=0)
        p.ell((x - 136, y - 64, x - 116, y - 46), (255, 236, 160), w=0)
        wheels = (x - 80, x + 82)
    for wx in wheels:
        p.ell((wx - 26, y - 42, wx + 26, y + 10), (40, 40, 48), w=0)
        p.ell((wx - 10, y - 26, wx + 10, y - 6), (170, 170, 180), w=0)
    for k in range(3):                                                     # speed lines
        p.line([(x + 150 + 30 * k, y - 100 + 30 * k), (x + 260 + 40 * k, y - 100 + 30 * k)], w=5,
               fill=(255, 255, 255))


class Scene:
    def __init__(self):
        self.home_far, self.home_near = S.paint_far(), S.paint_home(ice=False, tall_door=True)
        self.street_far, self.street_near = S.paint_town_far(), S.paint_high_street()
        HOME_DOOR.plate, SHOP_DOOR.plate = self.home_near, self.street_near
        self.snow = S.Snowfall(70, seed=9)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.font_post = ImageFont.truetype(T.TITLE_FONT, 70)
        self.set_time(0.0)

    def set_time(self, t):
        w = where(t)
        scene_loc[0] = w
        if w == "home":
            self.far, self.near = self.home_far, self.home_near
        else:
            self.far, self.near = self.street_far, self.street_near

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        if scene_loc[0] == "home":
            S.draw_smoke(p, t)
            HOME_DOOR.draw_back(p, t)
            x = LAMP_X                                                       # the poster on the lamppost
            p.rect((x - 26, 466, x + 26, 540), (250, 248, 236), r=3, w=0)
            p.text((x, 481), "CAKE", 15, (214, 48, 52), stroke=0)
            p.text((x, 497), "SALE!", 15, (214, 48, 52), stroke=0)
            p.rect((x - 12, 512, x + 12, 532), PINK, r=4, w=0)
            p.ell((x - 4, 504, x + 4, 512), (214, 40, 52), w=0)
            p.ell((HEAP[0], BASE - 40, HEAP[1], BASE + 14), SNOWY, w=0)      # snow heaped against the fence
            for bx_, r_, t_on, t_off in marks["blobs"]:                      # splashes of cream
                if t >= t_on and (t_off is None or t < t_off):
                    p.ell((bx_ - r_, BASE - 4 - r_ * 0.5, bx_ + r_, BASE + 2), CREAM, w=0)
            return
        SHOP_DOOR.draw_back(p, t)
        self.shop_window(p, t)
        b0, b1 = marks["baker"]                                              # the baker, in the door's window
        if b0 <= t < b1 and SHOP_DOOR.amount(t) < 0.05 and not SHOP_DOOR.occupied(t):
            cx, y0 = SHOP_DOOR.cx, SHOP_DOOR.y0
            p.ell((cx - 15, y0 + 52, cx + 15, y0 + 82), (232, 196, 170), w=0)
            for dx in (-11, 0, 11):
                p.ell((cx + dx - 11, y0 + 20, cx + dx + 11, y0 + 42), (255, 255, 255), w=0)
            p.rect((cx - 14, y0 + 36, cx + 14, y0 + 52), (255, 255, 255), r=3, w=0)
        x0, x1 = HATCH                                                       # the cellar hatch: its steel door
        p.rect((x0 - 6, BASE - 106, x1 + 6, BASE - 6), (140, 146, 160), r=4, w=0)   # stands open (hinged at the
        p.rect((x0, BASE - 100, x1, BASE - 12), (178, 184, 198), r=3, w=0)          # back of the hole)
        for k in range(7):                                                   # (diamond plate)
            xx = x0 + 8 + 13 * k
            for yy in (BASE - 88, BASE - 58, BASE - 28):
                p.line([(xx, yy), (xx + 8, yy + 9)], w=2, fill=(146, 152, 166))
        p.rect((x0 - 4, BASE - 8, x1 + 4, BASE + 28), (24, 22, 28), r=4, w=0)       # ...and the hole itself,
        for lx in (x0 + 30, x1 - 36):                                       # with a ladder going down
            p.rect((lx, BASE - 4, lx + 6, BASE + 28), (96, 74, 52), r=0, w=0)
        for yy in (BASE + 4, BASE + 17):
            p.rect((x0 + 30, yy, x1 - 30, yy + 4), (96, 74, 52), r=0, w=0)
        bxb = board_at(t)                                                    # the yellow "!" board
        if bxb is not None:
            _board(p, bxb, BASE - 74, 1, t)
        st = marks["storm"]                                                  # the banana crate, being emptied
        if st and t >= st[0]:
            p.rect((CRATE_X - 36, 561, CRATE_X + 36, 589), (78, 118, 176), r=0, w=0)
            p.rect((CRATE_X - 29, BASE - 112, CRATE_X + 29, BASE - 92), (126, 86, 50), r=3, w=0)
            k = (t - st[0]) / max(0.01, st[1] - st[0])
            left = 3 if k < 0.35 else 2 if k < 0.65 else 1 if k < 0.95 else 0
            for j, tl in list(enumerate((-18, 0, 18)))[:left]:
                S.banana(p, CRATE_X - 8 + 8 * j, BASE - 126, 1, 0.9, tl)
        for t_on, fx, rot, gone in marks["field"]:                           # Pidge's peels
            if t >= t_on and (gone is None or t < gone):
                p.rotate(fx, BASE - 4, rot)
                R.PROPS["peel"](p, fx, BASE - 4, 1, t)
                p.rotate(0, 0, 0)
        h = marks["heap"]                                                    # the snow off his hat
        if h and t >= h[0]:
            p.ell((h[1] - 34, BASE - 24, h[1] + 34, BASE + 6), SNOWY, w=0)

    def shop_window(self, p, t):
        """While he's in the bakery we see him through its window: in, to the counter, the BIG cake, out."""
        t0 = marks["inside"]
        if t0 is None or not (t0 <= t < t0 + 5.6):
            return
        k = t - t0
        if k < 1.0:
            x = 1290 - 90 * smooth01(k)
        elif k < 4.4:
            x = 1200.0
        else:
            x = 1200 + 90 * smooth01((k - 4.4) / 1.0)
        ghost, baker = (118, 136, 166), (146, 162, 188)                      # (figures further inside: smaller,
        p.ell((x - 30, 452, x + 30, 524), ghost, w=0)                        # darker - behind the glass)
        p.ell((x - 20, 420, x + 20, 460), ghost, w=0)                        # head
        p.ell((x - 28, 413, x + 28, 422), ghost, w=0)                        # bowler brim
        p.ell((x - 18, 392, x + 18, 418), ghost, w=0)                        # bowler
        if 1.6 <= k < 4.4:                                                   # the baker, behind the counter
            bx = 1126
            p.ell((bx - 16, 428, bx + 16, 460), baker, w=0)
            for dx in (-9, 0, 9):
                p.ell((bx + dx - 9, 404, bx + dx + 9, 424), (236, 240, 246), w=0)
            p.ell((bx - 26, 456, bx + 26, 524), baker, w=0)
        if 1.8 <= k < 3.0:                                                   # he points: THAT one
            p.line([(x - 20, 470), (x - 54, 446 + 6 * math.sin(k * 9))], w=8, fill=ghost)
        if k >= 3.6:                                                         # ...and there it is, in his arms
            cx = x - 40
            p.rect((cx - 20, 436, cx + 20, 478), (204, 180, 196), r=6, w=0)
            p.rect((cx - 13, 416, cx + 13, 438), (204, 180, 196), r=5, w=0)
            p.ell((cx - 4, 406, cx + 4, 416), (190, 110, 120), w=0)
        for cx_, h_, col in ((1140, 90, (250, 220, 230)), (1210, 120, (255, 236, 210)), (1280, 80, (236, 200, 160))):
            p.rect((cx_ - 36, 600 - h_, cx_ + 36, 600), col, r=10, w=0)     # the window display and the bus stop
            p.ell((cx_ - 9, 600 - h_ - 16, cx_ + 9, 600 - h_ + 2), (214, 48, 52), w=0)   # pole are IN FRONT of
            p.rect((cx_ - 48, 600, cx_ + 48, 610), (250, 250, 250), r=3, w=0)          # anyone inside
        p.rect((1222, 380, 1232, 612), (110, 116, 130), r=3, w=0)

    # ---- in front of the characters
    def draw_front(self, p, t):
        bs = bowly.state_at(t)
        if scene_loc[0] == "home":
            HOME_DOOR.draw_front(p, t)
            ps = marks["pidge_in_snow"]
            if ps and t >= ps:                                               # Pidge, in the snow heap, tail up
                p.ell((HEAP[0], BASE - 40, HEAP[1], BASE + 14), SNOWY, w=0)
                tx, wig = LAMP_X + 14, 5 * math.sin(t * 9)
                p.poly([(tx - 10, BASE - 34), (tx + 18 + wig, BASE - 78), (tx + 28 + wig, BASE - 66),
                        (tx + 8, BASE - 30)], R.PIDGE_COLORS["tail"], w=0)
            self.splat(p, t, bs)
        else:
            SHOP_DOOR.draw_front(p, t)
            if any(a <= t < (b if b is not None else 1e9) for a, b in marks["holes"]):   # down the hole: the
                bx0, by0, bx1, by1 = [int(v) for v in p.P(HATCH[0] - 80, BASE + 28, HATCH[1] + 80, 900)]   # pavement
                p.img.paste(self.street_near.crop((bx0, by0, bx1, by1)), (bx0, by0))             # is in front
            self.bin(p, t)
            mo = marks["mound"]                                              # a snowplough's worth of snow
            if mo and t >= mo[0]:
                hgt = 240 * smooth01((t - mo[0]) / 0.18)
                if mo[2] is not None and t >= mo[2]:
                    hgt = 240 - 120 * smooth01((t - mo[2]) / 0.4)          # (he climbs out; it slumps - and stays)
                x = mo[1]
                p.ell((x - 130, BASE + 26 - hgt, x + 130, BASE + 40), SNOWY, w=0)
                p.ell((x - 170, BASE + 26 - hgt * 0.45, x - 40, BASE + 40), SNOWY, w=0)
                p.ell((x + 30, BASE + 26 - hgt * 0.55, x + 170, BASE + 40), SNOWY, w=0)
            for c0, cd, kind in marks["cars"]:                               # VROOM - along the road
                if c0 <= t < c0 + cd:
                    draw_car(p, 2000 - 2600 * (t - c0) / cd, BASE + 128, kind)
        cp = marks["cake_peel"]                                              # a peel, landed on top of his cake
        if cp and cp[0] <= t < (cp[1] if cp[1] is not None else 1e9) and bs["prop"] == "cake":
            hx2, hy2 = hand(bs, t)
            R.PROPS["peel"](p, hx2, hy2 - 128, 1, t)
        if bs["visible"] and bs["hat"] == "on":                              # on his hat: fish/peel/snow/cake
            for t0, t1, kind in marks["hat"]:
                if t0 <= t < (t1 if t1 is not None else 1e9):
                    x, y, a = hat_top(bs)
                    p.rotate(x, y, a)
                    if kind == "fish":
                        R.PROPS["fishbones"](p, x, y - 7, 1, t)
                    elif kind == "peel":
                        R.PROPS["peel"](p, x, y - 2, 1, t)
                    elif kind == "cake":
                        R.PROPS["cake"](p, x, y - 2, 1, t)
                    else:
                        hgt = 6 + 58 * min(1.0, (t - t0) / 5.0)
                        p.ell((x - 46, y - hgt, x + 46, y + 8), SNOWY, w=0)
                    p.rotate(0, 0, 0)
        pf = marks["pidge_fish"]                                             # the fish skeleton, on Pidge's head
        if pf and pf[0] <= t < pf[1]:
            s = pidge.state_at(t)
            fc = 1 if s["facing"] >= 0 else -1
            R.PROPS["fishbones"](p, s["x"] + 27 * fc, s["y"] * 1.0 - 80 * s["sy"], fc, t)
        for t0, t1, x0, y0, x1, y1, hh, spin, prop, wh in marks["flyers"]:     # things in the air
            if t0 <= t < t1 and wh == scene_loc[0]:
                k = (t - t0) / (t1 - t0)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + hh * 4 * k * (1 - k)
                p.rotate(x, y, spin * k)
                R.PROPS[prop](p, x, y, 1, t)
                p.rotate(0, 0, 0)
        dz = marks["dazed"]
        if dz and dz[0] <= t < dz[1]:                                        # stars round a dizzy pigeon
            s = pidge.state_at(t)
            for k in range(3):
                a = t * 5 + k * 2 * math.pi / 3
                T.star(p, s["x"] + 34 * math.cos(a), s["y"] - 70 + 9 * math.sin(a), 9)
        self.bubble(p, t, bs)
        for t0, dur, x, y, vx, vy, n, size, seed, grav, col, wh in marks["sprays"]:   # dust, snow, cream, breath
            if t0 <= t < t0 + dur and wh == scene_loc[0]:
                k = t - t0
                rnd = random.Random(seed)
                fade = 1 - (k / dur) ** 2
                for _ in range(n):
                    vx_, vy_ = rnd.uniform(*vx), rnd.uniform(*vy)
                    px, py = x + vx_ * k, y + vy_ * k + grav * k * k
                    rr = size * rnd.uniform(0.6, 1.2) * fade
                    if rr > 1:
                        p.ell((px - rr, py - rr, px + rr, py + rr), col, w=0)

    def bin(self, p, t):
        """The street bin at the kerb: in front of anyone walking by. Wobbles when things go in."""
        ang = sum(8 * math.exp(-(t - h) * 4) * math.sin((t - h) * 22) for h in marks["bin_hits"] if t >= h)
        p.rotate(BIN_X, BASE + 24, ang)
        bl = marks["bin_legs"]
        if bl and bl[0] <= t < bl[1]:                                        # two legs out of the bin, kicking
            k = t - bl[0]
            for side in (-1, 1):
                kick = 12 * math.sin(k * 15 + side * 1.3)
                lx = BIN_X + 15 * side
                top = (lx + kick + 6 * side, BIN_TOP - 98)
                p.line([(lx, BIN_TOP + 20), top], w=18, fill=R.BOWLY_COLORS["legs"])
                p.ell((top[0] - 17, top[1] - 12, top[0] + 17, top[1] + 10), R.BOWLY_COLORS["shoe"], w=0)
        pb = marks["pidge_bin"]
        if pb and pb[0] <= t < pb[1]:                                        # a pigeon, bottom-up in the bin:
            k = t - pb[0]
            wig = 10 * math.sin(k * 16)
            p.ell((BIN_X - 34, BIN_TOP - 12, BIN_X + 34, BIN_TOP + 22), R.PIDGE_COLORS["body"], w=0)
            p.poly([(BIN_X - 18, BIN_TOP - 2), (BIN_X - 30 + wig, BIN_TOP - 64), (BIN_X + 30 + wig, BIN_TOP - 64),
                    (BIN_X + 18, BIN_TOP - 2)], R.PIDGE_COLORS["tail"], w=0)                # tail fan up...
            for lx, ph in ((-16, 0.0), (14, 1.7)):                           # ...little pink legs kicking
                kk = 9 * math.sin(k * 18 + ph)
                p.line([(BIN_X + lx, BIN_TOP - 4), (BIN_X + lx + kk, BIN_TOP - 40)], w=5, fill=R.PIDGE_COLORS["leg"])
                p.line([(BIN_X + lx + kk - 6, BIN_TOP - 44), (BIN_X + lx + kk + 6, BIN_TOP - 40)], w=4,
                       fill=R.PIDGE_COLORS["leg"])
        p.rect((BIN_X - 40, BIN_TOP, BIN_X + 40, BASE + 24), (64, 96, 76), r=8, w=0)
        p.rect((BIN_X - 46, BIN_TOP - 10, BIN_X + 46, BIN_TOP + 8), (46, 72, 58), r=5, w=0)
        for k in (-20, 0, 20):
            p.line([(BIN_X + k, BIN_TOP + 22), (BIN_X + k, BASE + 10)], w=3, fill=(52, 82, 64))
        p.rotate(0, 0, 0)

    def splat(self, p, t, bs):
        """SPLAT: a face full of cream, a plate for a hat, a cherry on his nose."""
        if not bs["visible"] or marks["plate"] is None or t < marks["plate"]:
            return
        hx, hy, r = head(bs)
        c0, c1 = marks["cream"]
        if c0 <= t < (c1 if c1 is not None else 1e9):
            p.ell((hx - r * 1.08, hy - r * 0.95, hx + r * 1.08, hy + r * 1.0), CREAM, w=0)
            for dx, dl in ((-40, 34), (-8, 46), (30, 30)):                  # drips
                p.rect((hx + dx - 8, hy + 30, hx + dx + 8, hy + 30 + dl), CREAM, r=8, w=0)
            p.ell((hx - 46, hy + 8, hx - 14, hy + 34), PINK, w=0)
            p.ell((hx + 12, hy + 14, hx + 44, hy + 40), PINK, w=0)
            op = 1 - bowly.blinker.amount(t)
            for ex in (-22, 22):                                             # his eyes, blinking out of it
                p.ell((hx + ex - 8, hy - 16 - 7 * op, hx + ex + 8, hy - 16 + 7 * op), (40, 40, 48), w=0)
        n0, n1 = marks["cherry_nose"]
        if n0 <= t < (n1 if n1 is not None else 1e9):
            _cherry(p, hx, hy + 11, 1, t)                                    # the cherry, on his nose
        tx_, ty_, ang = hat_top(bs)                                          # the plate, on his hat
        p.rotate(tx_, ty_, ang)
        p.ell((tx_ - 62, ty_ - 14, tx_ + 62, ty_ + 4), (250, 250, 250), w=0)
        p.rotate(0, 0, 0)

    def bubble(self, p, t, bs):
        th0, th1 = marks["think"]                                            # the dream: THAT cake
        if not (th0 <= t < th1 and scene_loc[0] == "home"):
            return
        hx, hy, _ = head(bs)
        k = t - th0
        if k > 0:
            p.ell((hx + 37, hy - 79, hx + 55, hy - 61), (255, 255, 255), w=0)
        if k > 0.12:
            p.ell((hx + 57, hy - 117, hx + 83, hy - 91), (255, 255, 255), w=0)
        if k > 0.24:
            g = 0.6 + 0.4 * smooth01((k - 0.24) / 0.2)
            cx, cy = hx + 180, hy - 200
            for dx, dy, rx, ry in ((0, 0, 130, 84), (-88, -22, 66, 56), (90, -24, 68, 58), (-42, -60, 68, 50),
                                   (48, -62, 68, 52), (-80, 34, 58, 44), (82, 36, 60, 44)):
                p.ell((cx + (dx - rx) * g, cy + (dy - ry) * g, cx + (dx + rx) * g, cy + (dy + ry) * g),
                      (255, 255, 255), w=0)
            if g > 0.99:
                R.PROPS["cake"](p, cx, cy + 56, 1, t)

    # ---- on the output frame
    def overlay(self, out, t):
        d = ImageDraw.Draw(out)
        self.snow.draw(d, t)                                   # (a gentle snow, all day long)
        i0, i1 = marks["insert"]
        if i0 <= t < i1:
            self.poster(d)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "The Peel", (t - INTRO) / 0.5)
        if t >= END:
            T.title_card(out, "MR. BOWLY", "See you on Chuckle Street!", (t - END) / 0.5)

    def poster(self, d):
        """Close-up: the poster on the lamppost."""
        W, H = T.OUT_W, T.OUT_H
        d.rectangle((0, 0, W, H), fill=(206, 226, 242))
        d.rectangle((W / 2 - 40, 0, W / 2 + 40, H), fill=(58, 62, 92))                        # the lamppost
        d.rectangle((W / 2 - 300, 40, W / 2 + 300, H - 40), fill=(250, 248, 236))
        d.text((W / 2, 128), "GRAND CAKE SALE", font=self.font_post, fill=(214, 48, 52), anchor="mm")
        d.text((W / 2, 205), "TODAY ONLY!", font=self.font_mid, fill=(60, 60, 70), anchor="mm")
        for (hw, y0, y1, col) in ((130, 480, 580, PINK), (96, 404, 480, (255, 240, 214)), (64, 344, 404, PINK)):
            d.rounded_rectangle((W / 2 - hw, y0, W / 2 + hw, y1), radius=14, fill=col)
            d.rounded_rectangle((W / 2 - hw, y0 - 8, W / 2 + hw, y0 + 12), radius=10, fill=(255, 252, 246))
        d.ellipse((W / 2 - 160, 572, W / 2 + 160, 596), fill=(255, 255, 255))
        d.ellipse((W / 2 - 18, 304, W / 2 + 18, 340), fill=(214, 40, 52))
        d.text((W / 2, 640), "THE BAKERY  -  HIGH STREET", font=self.font_mid, fill=(126, 72, 58), anchor="mm")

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
