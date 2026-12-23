"""Chuckle Street - MR. BOWLY  S01E07  "The Lightbulb"
Dusk: he comes home past the ladder (frozen to the path since Hat Thief) and the broom on the fence. Tea, the paper,
the sofa - and the light bulb goes PING (goal, first 20 s: change it; the lamp hangs way above his head). He still
wears the tea cosy: Pidge's nest has his bowler (E6). Pidge and the chick watch it all from the window sill.
In the dark: the switch (nothing), the TV for some light (TOUCH YOUR TOES! - no thank you), a candle (a face at the
window: AAH), pitch black (just his eyes... CRASH, the bike), a torch (under his chin; it goes off - he looks right
down it: FLASH, and he staggers back onto the sofa), the drawer of bulbs (a fairy light, a GIANT one... a bulb).
Tries: jumping (and a run-up: still nowhere near); a kitchen stool (tiny) - then the stool ON the sofa (it wobbles out
from under him and the sofa BOINGS him up); so: the sofa as a trampoline - he catches the lampshade and the cord turns
out to be STRETCHY (a yo-yo, a swing; the dead bulb pops out onto his head); an idea (its bulb lights the room - he
grabs for it: POP); the ladder outside (frozen in; whack the ice - the broom bounces back; and the ice is everywhere);
the broom as a bulb-changer (the bulb bounces on the bristles; he twists the whole lamp round, and it unwinds); the
exercise bike (saddle, handlebars, floor);
then the tower: the side table, a cushion, another, the empty chocolate box, the old newspapers... and the torch goes
off at the top. Light! - and the tower goes, the stretchy cord lowers him gently to the floor, and springs back
down onto his head.
Topper: morning. The paper comes through the door (HOW TO CHANGE A LIGHT BULB - page 7), the light goes off, the tea
is cold - and the dead bulb in his pocket lights up.
Attention to detail (owner's rule): doors really open and shut, every prop comes from somewhere we saw (drawer, sofa,
the papers under the TV, the stool from the kitchen, the ladder and the broom where Hat Thief left them), nobody
teleports, and what is left somewhere stays there (the mug, the stool, the broom, the bike, cushions and papers).
    python s01e07_the_lightbulb.py              full render -> out/s01e07/S01E07_The_Lightbulb.mp4
    python s01e07_the_lightbulb.py --beats      beat sheet
    python s01e07_the_lightbulb.py --camera     framing check
    python s01e07_the_lightbulb.py --stills 9,42.5 [--sheet]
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
from toon import Pen                           # noqa: E402

T.STYLE["mode"] = "flat"
OUT = ROOT / "out" / "s01e07"
NAME = "S01E07_The_Lightbulb"

BASE = S.BASE
# ---- the living room
LIVING_DOOR = S.Door(*S.LIVING["door"], wall=S.WALL)     # the inside of his front door (cx 108)
SEAT_Y = float(S.LIVING["seat_y"])                        # 590
SOFA0, SOFA1 = S.LIVING["sofa"]
TABLE0, TABLE1 = S.LIVING["table"]
TABLE_HOME = (TABLE0 + TABLE1) / 2.0                      # 870: the side table, where it stands
TABLE_TOP = float(BASE - 120)                             # its top
WX0, WY0, WX1, WY1 = S.LIVING["window"]                   # the front window (Pidge's sill, outside)
SCREEN = S.LIVING["screen"]
LAMP_CX = 640.0                                           # the ceiling lamp, over the middle of the room
SHADE_TOP = 150.0                                         # where its shade hangs at rest (cord from the ceiling)
SHADE_H = 50.0                                            # ...its rim is at 200
SOCKET_Y = SHADE_TOP + SHADE_H + 8.0                      # 208: the bulb, under the shade
SWITCH = (196.0, 520.0)                                   # the light switch, by the door
PAPERS_X = 1415.0                                         # old newspapers, under the TV stand
CHOCBOX_X = 1252.0                                        # E5's chocolate box (empty), on the floor by the TV
TORCH_REST = (SOFA1 + 16.0, SEAT_Y - 66.0)                # the torch, propped on the sofa arm, shining at the lamp
CUSHION_T, BOX_T, PAPERS_T = 26.0, 10.0, 30.0             # stack layers: a (squashed) cushion, the box, the papers
# Staging: his "arms up" hands are at ear level and the tea cosy pokes ~100 px higher, so every reach-for-the-bulb
# happens with him 85 px to the LEFT of the lamp: his front hand right under the socket, the bulb visible past the cosy.
REACH_X = LAMP_CX - 85.0                                  # 555
TOWER_X = REACH_X                                         # the tower stands here
STOOL_SOFA = REACH_X                                      # ...and the stool on the sofa seat
STOOL_T = 36.0                                            # the kitchen step stool (tiny)
WALL_POSTER = (232.0, 338.0, 352.0, 440.0)                # E5's resolution, still on the wall (...NEXT YEAR)
BIKE_HOME = 1110.0                                        # E5's exercise bike, in the corner by the window
BIKE_LAMP = 525.0                                         # ...dragged under the lamp (its handlebars at REACH_X)
CY_BIKE = float(BASE - 70)
SADDLE_Y = CY_BIKE - 42.0                                 # standing on the saddle
BARS_Y = CY_BIKE - 96.0                                   # standing on the handlebars
SILL_IN = (WX1 - 60.0, WY1 - 6.0)                         # Pidge, on the window sill (outside)
CHICK_IN = (WX1 - 104.0, WY1 - 4.0)                       # ...and the chick beside it
# ---- outside: the garden, where Hat Thief left things
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")
LAMP_X, PERCH_Y = float(S.LAMP_X), float(S.PERCH_Y)
LADDER_DOWN = (1318.0, float(BASE - 6))                   # flat on the path (E6), frozen in
BROOM_X = 1272.0                                          # the broom, leaning on the fence (E6)
ROD_REST = 1140.0                                         # the fishing rod, in the snow (E6)
SILL_OUT = (150.0, 516.0)                                 # the front window's sill, outside (same window)
CHICK_OUT = (108.0, 518.0)
CHICK_LAMP = (LAMP_X + 30.0, PERCH_Y)                     # (at dusk, on the street lamp with Pidge)
SNOWY = (247, 249, 253)
CUSH = (238, 198, 90)
WOOD = (140, 98, 62)
NIGHT = (14, 18, 40)
RED = (214, 48, 52)


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ props for this episode
def _bulb(p, x, y, fc, t, col=(250, 250, 236), lit=False):
    """A light bulb held by its metal screw cap ((x, y) = the cap)."""
    p.rect((x - 7, y - 4, x + 7, y + 10), (170, 172, 180), r=2, w=0)
    for k in range(3):
        p.line([(x - 7, y - 2 + 4 * k), (x + 7, y + 4 * k)], w=2, fill=(130, 132, 140))
    p.ell((x - 15, y - 34, x + 15, y - 2), (255, 236, 120) if lit else col, w=0)
    if lit:
        for k in range(8):
            a = k * math.pi / 4
            p.line([(x + 22 * math.cos(a), y - 18 + 22 * math.sin(a)),
                    (x + 34 * math.cos(a), y - 18 + 34 * math.sin(a))], w=4, fill=(255, 226, 90))


def _bulb_s(p, x, y, s, glass):
    """A bulb of any size (s = 1 is the normal one), held by its screw cap at (x, y)."""
    p.rect((x - 7 * s, y - 4 * s, x + 7 * s, y + 10 * s), (170, 172, 180), r=2, w=0)
    for k in range(3):
        p.line([(x - 7 * s, y + (4 * k - 2) * s), (x + 7 * s, y + 4 * k * s)], w=max(1, round(2 * s)),
               fill=(130, 132, 140))
    p.ell((x - 15 * s, y - 34 * s, x + 15 * s, y - 2 * s), glass, w=0)


def _bulb_tiny(p, x, y, fc, t):
    """Wrong bulb #1: a Christmas fairy light (with its bit of green wire)."""
    p.line([(x, y + 4), (x + 12 * fc, y + 16)], w=2, fill=(40, 130, 60))
    _bulb_s(p, x, y, 0.5, (232, 56, 64))


def _bulb_big(p, x, y, fc, t):
    """Wrong bulb #2: a GIANT one."""
    _bulb_s(p, x, y, 2.5, (250, 250, 236))


def _bulb_dead(p, x, y, fc, t):
    _bulb(p, x, y, fc, t, col=(176, 178, 186))


def _bulb_lit(p, x, y, fc, t):
    _bulb(p, x, y, fc, t, lit=True)


def _candle(p, x, y, fc, t):
    p.rect((x - 6, y - 40, x + 6, y + 6), (250, 246, 230), r=3, w=0)
    fl = 2 * math.sin(t * 23)
    p.ell((x - 6 + fl, y - 62, x + 6 + fl, y - 40), (255, 200, 70), w=0)
    p.ell((x - 3 + fl, y - 54, x + 3 + fl, y - 44), (255, 250, 210), w=0)


def _candle_out(p, x, y, fc, t):
    p.rect((x - 6, y - 40, x + 6, y + 6), (250, 246, 230), r=3, w=0)
    p.line([(x, y - 40), (x + 2, y - 48)], w=2, fill=(40, 40, 44))


def _torch(p, x, y, fc, t):
    """A torch, pointing the way he faces."""
    x0, x1 = (x - 10, x + 26) if fc > 0 else (x - 26, x + 10)
    p.rect((x0, y - 8, x1, y + 8), (60, 64, 80), r=4, w=0)
    hx = x + 30 * fc
    p.rect((hx - 7, y - 12, hx + 7, y + 12), (210, 60, 60), r=3, w=0)


def _torch_back(p, x, y, fc, t):
    """The torch turned round and held up to his eye: he's looking right down it, for the fault."""
    x0, x1 = (x + 8, x + 44) if fc > 0 else (x - 44, x - 8)
    p.rect((x0, y - 8, x1, y + 8), (60, 64, 80), r=4, w=0)
    p.rect((x + 2 * fc - 7, y - 12, x + 2 * fc + 7, y + 12), (210, 60, 60), r=3, w=0)


def _remote(p, x, y, fc, t):
    p.rect((x - 9, y - 26, x + 9, y + 20), (40, 40, 48), r=4, w=0)
    p.ell((x - 4, y - 20, x + 4, y - 12), RED, w=0)
    for k in range(3):
        p.rect((x - 5, y - 6 + 8 * k, x + 5, y - 2 + 8 * k), (150, 150, 160), r=1, w=0)


def _cushion(p, x, y, fc, t):
    """A sofa cushion, carried flat in front of him."""
    p.rect((x - 58, y - 18, x + 58, y + 16), CUSH, r=14, w=0)


def _papers(p, x, y, fc, t):
    """A pile of old newspapers."""
    for k in range(5):
        p.rect((x - 46 + 3 * (k % 2), y - 4 - 6 * k, x + 46 - 3 * (k % 2), y + 2 - 6 * k), (236, 232, 220), r=2, w=0)
        p.line([(x - 36, y - 1 - 6 * k), (x + 30, y - 1 - 6 * k)], w=1, fill=(170, 170, 176))


def _chocbox(p, x, y, fc, t):
    """The Christmas box of chocolates (E5) - empty now."""
    p.rect((x - 34, y - 12, x + 34, y + 12), (190, 40, 60), r=5, w=0)
    p.rect((x - 4, y - 12, x + 4, y + 12), (250, 200, 60), r=0, w=0)
    p.ell((x - 10, y - 22, x + 10, y - 10), (250, 200, 60), w=0)


def _stool(p, x, y, fc, t):
    """A tiny kitchen step stool ((x, y) = the middle of its seat)."""
    p.rect((x - 26, y - 6, x + 26, y + 4), WOOD, r=3, w=0)
    for dx in (-20, 16):
        p.rect((x + dx, y + 4, x + dx + 5, y + 30), (120, 84, 54), r=1, w=0)


def _broom_up(p, x, y, fc, t):
    """His broom (from the garden fence), held up bristles-first."""
    p.line([(x, y + 30), (x, y - 160)], w=8, fill=(150, 110, 70))
    p.poly([(x - 14, y - 152), (x + 14, y - 152), (x + 26, y - 196), (x - 26, y - 196)], (222, 186, 96), w=0)
    p.rect((x - 16, y - 160, x + 16, y - 150), (200, 60, 60), r=2, w=0)


def _broom_bulb(p, x, y, fc, t):
    """...with the new bulb balanced on top of the bristles (bouncing on them, for a moment)."""
    _broom_up(p, x, y, fc, t)
    up = 0.0
    for t0, n, dur in marks["bulb_bounce"]:
        if t0 <= t < t0 + n * dur:
            u = ((t - t0) % dur) / dur
            up = 70.0 * 4 * u * (1 - u)
    _bulb(p, x, y - 196 - up, fc, t)


def _sheet(p, x, y, fc, t):
    p.rect((x - 26, y - 4, x + 26, y + 4), (236, 232, 220), r=2, w=0)


for _name, _fn in (("bulb", _bulb), ("bulb_dead", _bulb_dead), ("bulb_lit", _bulb_lit), ("candle", _candle),
                   ("bulb_tiny", _bulb_tiny), ("bulb_big", _bulb_big), ("torch_back", _torch_back),
                   ("candle_out", _candle_out), ("torch", _torch), ("remote", _remote), ("cushion", _cushion),
                   ("papers", _papers), ("chocbox", _chocbox), ("stool", _stool), ("broom_up", _broom_up),
                   ("broom_bulb", _broom_bulb), ("sheet", _sheet)):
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
ep = Episode("THE LIGHTBULB")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=1780.0, y=float(BASE), visible=1, hat="cosy",
                 tuck="newspaper", facing=-1)
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=LAMP_X, y=PERCH_Y, facing=-1, visible=1)
pidge.face(lid_l=0.6)                                     # (dozing on the street lamp at dusk, the chick beside it)
scene_loc = ["home"]

silences, waltzes, galops = [], [], []
beats = {}
marks = dict(loc=[], sprays=[], flyers=[], dark=[(0.0, 0.0, 0.0)], flicker=[], blackout=[], candle=[], torch=[],
             torch_off=[], bulb=[(0.0, "lit")], hold=[], spring=[], spin=[], table=[], table_tip=None, stack=[],
             cushions_sofa=[[0.0, None], [0.0, None]], cushions_floor=[], papers_home=[0.0, None], sheets=[],
             mug=None, paper_sofa=None, broom_lean=[[0.0, None]], broom_in=None, chick=[(0.0, "lamp")],
             chick_laugh=[], sky=None, morning_paper=None, switch=[(0.0, 1)], idea_glow=[], tv=[(0.0, "off")],
             inserts=[], stool=[], bike=[], chocbox=[0.0, None], wobble=[], collapse=None, papers_floor=None,
             dazzle=[], stool_wobble=[], torch_rest=None, bulb_bounce=[])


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
    """Something thrown / falling / flying off: drawn in FRONT of the characters while it's in the air."""
    marks["flyers"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, spin, prop, where(t0)))
    return t0 + dur


def dark(t, level, ramp=0.25):
    """The room's darkness from t (0 = lit .. 1 = pitch black), reached over `ramp` seconds."""
    marks["dark"].append((t, level, ramp))


def bulb(t, state):
    marks["bulb"].append((t, state))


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


# ------------------------------------------------------------------ camera
def follow(t, cut=False, ease_s=0.7, zoom=1.3, cy=450.0, dx=60.0):
    ep.shot(t, "follow", cut=cut, ease=ease_s, actor=bowly, zoom=zoom, cy=cy, dx=dx)


def wide(t, cut=True, cx=800.0, cy=450.0, zoom=1.0, ease_s=0.7):
    ep.shot(t, "hold", cut=cut, ease=ease_s, cx=cx, cy=cy, zoom=zoom)


def react(t, who, dur, zoom=1.9, dy=-70.0, back=None):
    ep.shot(t, "on", cut=True, actor=who, dy=dy, zoom=zoom)
    (back or (lambda tt: follow(tt, cut=True)))(t + dur)


def room_wide(tt, cut=True):
    """The whole room: the door and switch on the left, the lamp on its cord, sofa, window, TV."""
    wide(tt, cut=cut, cx=800.0, cy=450.0, zoom=1.0)


def lamp_shot(tt, cut=True):
    """Closer, on the lamp and whatever is under it (the ceiling stays in)."""
    wide(tt, cut=cut, cx=LAMP_CX + 60.0, cy=330.0, zoom=1.35)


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


def grope(a, to_x, speed=60.0):
    """Feeling his way in the dark: slow steps, arms out in front."""
    return a.walk(to_x, speed=speed, arms="balance", rate=6.0)


def hop_up(a, x, y, dur=0.4, h=-40.0, **extra):
    """Up onto something (a sofa seat, a table): a little jump."""
    ep.cue(a.t, C.boing(0.2, 420), 0.3)
    return a.arc(dur, x, y, h, **extra)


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


def hand(s, t=0.0, side=1):
    fc = 1 if s["facing"] >= 0 else -1
    sw = 13 * math.sin(s["phase"]) if s["legs"] == "walk" else 0
    hx, hy = R._bowly_arm(s["arms"], side, fc, sw, t, s["arm_phase"])
    x, y, _ = bowly_point(s, hx, hy)
    return x, y


def eyes(s):
    """His two eyes (scene coordinates) - for the blackout gag, when they're all there is to see."""
    fc = 1 if s["facing"] >= 0 else -1
    hx, hy, _ = head(s)
    return [(hx - 24 + 4 * fc, hy + 4), (hx + 24 + 4 * fc, hy + 4)]      # (below the tea cosy's rim)


def bang(a, n=2):
    """Bang the torch / the remote on his hand."""
    for _ in range(n):
        ep.cue(a.t + 0.1, "tap.wav", 0.5)
        a.pose(0.12, arms="hold").pose(0.12, arms="reach")
    return a


# ================================================================== ACT 0 - DUSK: home, past the frozen ladder
INTRO, TITLE_END = 3.4, 6.6
loc(0.0, "home")
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
wide(0.0)
OPEN = 7.0
wide(OPEN - 0.4, cut=False, cx=1180.0, cy=440.0, zoom=1.15, ease_s=0.6)
later(bowly, OPEN)
bowly.walk(LADDER_DOWN[0] + 190.0, speed=130)                       # home through the gate, the paper under his arm
HOPL = bowly.t
ep.cue(HOPL, C.boing(0.2, 480), 0.3)
bowly.arc(0.45, LADDER_DOWN[0] - 190.0, float(BASE), -60, arms="balance")   # (hop over the frozen ladder)
bowly.set(arms="down").face(**F(A.DEADPAN, lx=6, ly=6)).wait(0.6)    # (still there. Still frozen.)
follow(bowly.t, cut=False, zoom=1.2, ease_s=0.7)
bowly.walk(HOME_DOOR.cx + 150.0, speed=140)
A.go_in(ep, bowly, HOME_DOOR, speed=140)                            # in for the evening...
later(pidge, bowly.t - 1.0).face(lid_l=0.1)
A.pidge_coo(ep, pidge, 0.6)

# ================================================================== ACT 1 - EVENING: tea, the paper... PING
ROOM = beats["evening: tea and the paper"] = bowly.t + 0.3
loc(ROOM, "living")
room_wide(ROOM)
later(pidge, ROOM).set(visible=0)                                    # (Pidge and the chick stay out on the lamp)
A.come_out(ep, bowly, LIVING_DOOR, t=ROOM + 0.4, prop="mug", arms="hold", tuck="newspaper")   # tea, made
bowly.face(**F(A.CONTENT, smile=0.5)).wait(0.2)
hold_walk(bowly, 742.0, speed=120, arms="hold")
SIT = bowly.t
ep.cue(SIT, C.boing(0.3, 260), 0.35)
bowly.arc(0.45, 742.0, SEAT_Y - 2.0, -30, legs="sit")               # ...and down onto the sofa
bowly.pose(0.15, sy=0.92).pose(0.2, "back", sy=1.0)
bowly.face(**F(A.BLISS, smile=0.8)).pose(0.3, arms="sip")           # a sip of tea... aaah
ep.cue(bowly.t, C.boop(300, 240, 0.25), 0.3)
bowly.wait(0.8)
bowly.pose(0.3, arms="reach")                                       # (the mug goes down on the side table)
marks["mug"] = (bowly.t, None, None, None)
ep.cue(bowly.t, "tick-soft.wav", 0.4)
bowly.set(prop="").pose(0.25, arms="down")
bowly.set(tuck="", prop="newspaper", arms="hold")                   # ...the evening paper...
ep.cue(bowly.t, "paper-shuffle.wav", 0.4)
bowly.face(**F(A.BLISS, smile=0.9, ly=4)).wait(1.4)
ep.cue(bowly.t - 0.8, "page-turn.wav", 0.35)
PING = beats["PING: the bulb goes"] = bowly.t
marks["flicker"].append((PING, PING + 0.9))                         # flick... flick... flicker...
for k in range(4):
    ep.cue(PING + 0.22 * k, C.tick_tock(1, 0.1), 0.2)
POP = PING + 0.9
ep.cue(POP, "pop-2.wav", 0.7)
ep.cue(POP, C.zip_up(0.1), 0.3)
bulb(POP, "dead")
spray(POP, 0.5, LAMP_CX, SOCKET_Y - 16, (-160, 160), (-200, 80), n=12, size=5, seed=3, grav=500.0,
      col=(255, 226, 120))
dark(POP, 0.55, 0.05)                                               # ...PING. Dark.
silences.append((POP, POP + 2.6))
bowly.wait(1.2).face(**F(A.ALARM, eye=1.3, ly=-4)).wait(0.6)
bowly.face(**F(A.ALARM, eye=1.3, ly=-10, lx=-4)).wait(0.6)          # ...up at the lamp
react(bowly.t - 0.4, bowly, 1.6, zoom=1.8, dy=-150.0, back=room_wide)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(1.0)        # (to us: ...right.)
ep.cue(bowly.t - 0.6, C.sad_trombone(), 0.25)

# ---- in the dark: the switch, the TV, a candle (and a face at the window)
UP = bowly.t
bowly.set(prop="")
marks["paper_sofa"] = (UP, 700.0)                                   # (the paper stays on the sofa)
bowly.pose(0.3, "out", legs="stand", y=float(BASE), x=760.0, arms="down")   # up off the sofa
SWT = beats["...the switch"] = bowly.t
grope(bowly, SWITCH[0] + 70.0, speed=120)                           # first things first: the switch
bowly.set(facing=-1).pose(0.2, arms="reach")
for k in range(4):                                                  # click. click. click. CLICK. (nothing: the bulb)
    ep.cue(bowly.t + 0.1, "click-sharp.wav", 0.5)
    marks["switch"].append((bowly.t + 0.1, 0 if k % 2 == 0 else 1))  # (off, on, off, on: left ON)
    bowly.wait(0.4)
bowly.pose(0.2, arms="down").face(**F(A.ANNOYED)).wait(0.5)
TVT = beats["...the TV, for a bit of light"] = bowly.t
bowly.set(facing=1)
A.from_pocket(ep, bowly, "remote", arms="reach")                    # (the remote, from his coat pocket)
ep.cue(bowly.t + 0.1, "click-sharp.wav", 0.5)
bowly.wait(0.5).face(**F(A.ANNOYED)).wait(0.3)                      # click... nothing.
bang(bowly)
ep.cue(bowly.t, "click-sharp.wav", 0.5)
TV_ON = bowly.t
marks["tv"].append((TV_ON, "toes"))                                 # ...the workout show: TOUCH YOUR TOES!
ep.cue(TV_ON, "bell-ding.wav", 0.3)
ep.cue(TV_ON + 0.1, C.xylo_run(["G4", "C5", "E5", "G5"], step=0.12), 0.3)
bowly.face(**F(A.BLISS, smile=0.6, lx=8)).wait(0.5)                 # (light!) ...oh no. Not THAT one.
bowly.face(**F(A.ALARM, eye=1.3, lx=8)).pose(0.25, arms="hips", bend=-6.0).wait(0.6)   # (his back remembers)
react(bowly.t - 0.6, bowly, 1.4, zoom=1.8, dy=-150.0, back=room_wide)
ep.cue(bowly.t + 0.2, C.creak(0.4), 0.3)
bowly.wait(0.8).pose(0.2, bend=0.0, arms="reach")
ep.cue(bowly.t, "click-sharp.wav", 0.55)
marks["tv"].append((bowly.t, "off"))                                # CLICK. The dark is fine, thanks.
A.into_pocket(ep, bowly)
A.deadpan(ep, bowly, 0.8)
grope(bowly, 806.0, speed=110)                                      # (feeling his way to the side table)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # the drawer...
ep.cue(bowly.t, "drag-item.wav", 0.4)
ep.cue(bowly.t + 0.3, "drop-item.wav", 0.3)
bowly.set(prop="candle_out").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")   # ...a candle
STRIKE = beats["a candle"] = bowly.t + 0.2
ep.cue(STRIKE, C.scrape(0.2), 0.5)                                  # (a match: scritch)
bowly.wait(0.3).set(prop="candle")
marks["candle"].append([STRIKE + 0.3, None])
ep.cue(STRIKE + 0.3, C.xylo_run(["C6", "G6"], step=0.1), 0.3)
bowly.face(**F(A.BLISS, smile=0.6)).wait(0.6)
follow(bowly.t, cut=False, zoom=1.3, cy=420.0, dx=120.0)
bowly.face(**F(A.CONTENT, lx=-8)).wait(0.5).face(**F(A.CONTENT, lx=8)).wait(0.4)   # (looking around...)
bowly.walk(930.0, speed=70, arms="hold")                            # ...over to the window
bowly.set(arms="hold", facing=1)
FACE = beats["...a face at the window"] = bowly.t + 0.3
later(pidge, FACE - 1.4).set(visible=1, x=1760.0, y=160.0, facing=-1, fly=1)
chick_at(FACE - 1.4, "ride")                                        # (the chick rides on Pidge's back)
A.pidge_fly(ep, pidge, SILL_IN[0], SILL_IN[1], 1.3, -40)
pidge.set(facing=-1)
chick_at(pidge.t, "window")
pidge.pose(0.15, peck=0.6)                                          # (face pressed to the glass)
ep.cue(FACE, C.boop(1200, 1500, 0.12), 0.5)                         # AAH!
ep.cue(FACE, C.record_scratch(), 0.3)
later(bowly, FACE).face(**F(A.ALARM, eye=1.45)).pose(0.15, "out", lift=40, arms="up", sy=1.08)
react(FACE, pidge, 1.2, zoom=1.8, dy=-40.0, back=lambda tt: follow(tt, cut=True, zoom=1.3, cy=420.0, dx=120.0))
bowly.set(prop="candle_out")                                        # (his gasp blows it out)
marks["candle"][-1][1] = bowly.t
spray(bowly.t, 0.6, 990.0, 430.0, (-20, 20), (-80, -30), n=5, size=6, seed=4, grav=-60.0, col=(160, 160, 170))
bowly.pose(0.2, "in", lift=0, sy=1.0)
BLACK = beats["pitch black: just his eyes"] = bowly.t + 0.2
marks["blackout"].append([BLACK, None])
silences.append((BLACK, BLACK + 3.0))
bowly.face(**F(A.ALARM, eye=1.2)).wait(0.6)
bowly.face(**F(A.ALARM, eye=1.2, lx=-8)).wait(0.5).face(**F(A.ALARM, eye=1.2, lx=8)).wait(0.5)   # (blink. Look.)
later(pidge, BLACK + 0.3).pose(0.15, peck=0.0)
pidge.wait(0.6)
A.pidge_coo(ep, pidge, 0.6)                                         # (coo, in the dark)
bowly.set(prop="")                                                  # (the candle, back on the table)
grope(bowly, 1012.0, speed=55)                                      # ...the wrong way...
CRASH = beats["...CRASH (the bike)"] = bowly.t
ep.cue(CRASH, C.clank(), 0.65)
ep.cue(CRASH + 0.12, C.bonk(), 0.5)
ep.cue(CRASH + 0.3, "dry-thud.wav", 0.5)
ep.shake(CRASH, 8, 0.3)
bowly.pose(0.15, "in", legs="sit", sy=0.88).pose(0.2, "back", sy=1.0)
bowly.set(spiral=1)                                                 # (two dizzy spirals, in the dark)
ep.cue(bowly.t, C.tweet(3), 0.3)
bowly.wait(1.3).set(spiral=0)
A.stand_up(ep, bowly)
grope(bowly, 806.0, speed=70)                                       # (...back to the drawer)

# ---- a torch (that keeps going off)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # (rummage, rummage)
ep.cue(bowly.t, "coins-clink-sequence.wav", 0.3)
ep.cue(bowly.t + 0.4, "drop-item.wav", 0.3)
bowly.set(prop="torch").pose(0.3, "back", bend=0.0, sy=1.0, arms="reach")   # ...a torch
TORCH = beats["a torch"] = bowly.t + 0.1
ep.cue(TORCH, "click-sharp.wav", 0.6)
marks["blackout"][-1][1] = TORCH
marks["torch"].append([TORCH, None, "hand"])                        # CLICK: a beam
bowly.wait(0.5).face(**F(A.SMUG)).wait(0.4)
SPOOK = beats["...under his chin"] = bowly.t
marks["torch"][-1][1] = SPOOK
marks["torch"].append([SPOOK, None, "up"])                          # (under his chin. Spooky.)
bowly.set(facing=1).pose(0.25, arms="sip").face(**F(A.SMUG, smile=0.9))
ep.cue(SPOOK + 0.4, C.slide_whistle(900, 500, 0.8), 0.3)
react(SPOOK + 0.2, bowly, 1.2, zoom=1.85, dy=-170.0, back=lambda tt: follow(tt, cut=True, zoom=1.3, cy=420.0))
later(pidge, SPOOK + 0.6)
ep.cue(pidge.t, C.squeak(), 0.45)                                   # (...EEK: Pidge jumps out of its feathers)
pidge.set(fly=1).pose(0.15, "out", y=SILL_IN[1] - 40.0).pose(0.2, "in", y=SILL_IN[1]).set(fly=0)
bowly.wait(1.2)
marks["torch"][-1][1] = bowly.t
marks["torch"].append([bowly.t, None, "hand"])
bowly.pose(0.2, arms="reach").face(**F(A.BLISS, smile=0.8)).wait(0.4)
lamp_shot(bowly.t, cut=False)
bowly.set(facing=-1).wait(0.6).set(facing=1)                        # (sweep... the window: Pidge and the chick)
ep.cue(bowly.t, C.xylo(C.hz("E6"), 0.2), 0.3)
bowly.wait(0.6)
FLICK = bowly.t                                                     # (...and off it goes)
marks["torch_off"].append([FLICK, None])
ep.cue(FLICK, C.zip_up(0.1), 0.3)
bowly.face(**F(A.ANNOYED)).wait(0.5)
bang(bowly)                                                         # (bang, bang... nothing)
bowly.wait(0.2)
for k in range(2):                                                  # (shake, shake: rattle)
    ep.cue(bowly.t, C.shaker(1), 0.35)
    bowly.pose(0.12, arms="shake").pose(0.12, arms="reach")
PEEK = beats["...he looks right down it"] = bowly.t
bowly.set(prop="torch_back").pose(0.3, arms="tip")                  # (turns it round, up to his eye...)
bowly.face(**F(A.CONTENT, lid_l=0.75, lx=6)).wait(1.0)              # (...and squints right down it. Hmm.)
FLASH = bowly.t
ep.cue(FLASH, "click-sharp.wav", 0.5)                               # CLICK. It works. Right in his eye.
ep.cue(FLASH + 0.02, C.cymbal(0.9, 4.0), 0.35)
marks["torch_off"][-1][1] = FLASH
marks["dazzle"].append((FLASH, FLASH + 1.0))
react(FLASH, bowly, 1.1, zoom=1.85, dy=-170.0, back=lamp_shot)
bowly.set(spiral=1).face(**F(A.ALARM, eye=1.3))
bowly.pose(0.12, "out", lift=12.0, sy=1.05).pose(0.15, "in", lift=0.0, sy=1.0)
bowly.set(prop="torch").pose(0.2, arms="balance")
ep.cue(bowly.t, C.tweet(3), 0.3)
backpedal(bowly, 742.0, speed=55, rate=7.0, arms="balance")         # (stagger... stagger... back to the sofa)
ep.cue(bowly.t, C.boing(0.4, 240), 0.5)
bowly.arc(0.3, 742.0, SEAT_Y - 2.0, -16, legs="sit")                # ...flop. BOING. (A springy sofa.)
bowly.pose(0.1, sy=0.88).pose(0.2, "back", sy=1.0)
bowly.pose(0.18, "out", lift=26.0).pose(0.18, "in", lift=0.0)
ep.cue(bowly.t, C.boing(0.25, 330), 0.35)
bowly.wait(0.7).set(spiral=0)
bowly.face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(0.6)          # (blink. Blink.)
chick_laughs(bowly.t - 1.2, 1.4)
for k in range(2):                                                  # (a shake of the head: brrr)
    bowly.pose(0.07, sx=0.94).pose(0.07, sx=1.0)
bowly.pose(0.3, "out", legs="stand", y=float(BASE), x=742.0, arms="down")   # up off the sofa
bowly.set(facing=1).pose(0.3, arms="hold")                          # (the torch, propped on the sofa arm, at the lamp)
REST = bowly.t
marks["torch"][-1][1] = REST
marks["torch"].append([REST, None, "rest"])
marks["torch_rest"] = REST
ep.cue(REST, "impact-wood-light.wav", 0.3)
bowly.set(prop="").pose(0.2, arms="down")
bowly.face(**F(A.SMUG, ly=-8)).wait(0.4)                            # (a beam on the lamp. Good.)
bowly.walk(806.0, speed=100)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # ...and in the drawer: the bulbs
ep.cue(bowly.t, "paper-shuffle.wav", 0.35)
A.straighten(ep, bowly)
WRONG = beats["...the wrong bulbs"] = bowly.t
bowly.set(prop="bulb_tiny").pose(0.2, arms="reach")                 # (a bulb! ...a Christmas fairy light)
ep.cue(WRONG + 0.1, C.xylo(C.hz("C7"), 0.25), 0.35)
react(WRONG + 0.1, bowly, 1.6, zoom=1.9, dy=-160.0, back=lamp_shot)
bowly.face(**F(A.CONTENT, lx=8)).wait(0.7)
bowly.face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(0.7)
A.pick_up(ep, bowly, 0.35)                                          # (back it goes. Rummage...)
bowly.set(prop="")
ep.cue(bowly.t, "drop-item.wav", 0.3)
ep.cue(bowly.t + 0.15, "paper-shuffle.wav", 0.35)
bowly.wait(0.35).set(prop="bulb_big")
A.straighten(ep, bowly)
GIANT = bowly.t
bowly.pose(0.25, arms="reach")                                      # (...a GIANT one)
ep.cue(GIANT, C.brass(C.hz("C3"), 0.5), 0.3)
react(GIANT + 0.1, bowly, 1.5, zoom=1.6, dy=-180.0, back=lamp_shot)
bowly.face(**F(A.ALARM, eye=1.25, lx=8)).wait(0.7)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.6)
A.pick_up(ep, bowly, 0.35)                                          # (back it goes - squeeze - rummage...)
bowly.set(prop="")
ep.cue(bowly.t, C.squeak(), 0.35)
ep.cue(bowly.t + 0.2, "paper-shuffle.wav", 0.35)
bowly.wait(0.4)
A.straighten(ep, bowly)
NEWB = beats["a new bulb"] = bowly.t
bowly.set(prop="bulb", arms="reach")
ep.cue(NEWB, "bell-ding.wav", 0.45)
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.7)                       # (he holds it up: the RIGHT one)

# ================================================================== ACT 2 - UP THERE: ways to reach a lamp
room_wide(NEWB + 0.6, cut=False)
bowly.walk(REACH_X, speed=110, arms="reach")                        # under the lamp (his hand under the socket)
bowly.set(arms="reach", facing=1).face(**F(A.CONTENT, ly=-10)).wait(0.6)

# ---- try 1: jumping (the chick copies him)
JUMP = beats["try 1: jumping"] = bowly.t
lamp_shot(JUMP, cut=False)
for k in range(3):                                                  # boing... boing... BOING (nowhere near)
    ep.cue(bowly.t, C.boing(0.25, 340 + 50 * k), 0.4)
    bowly.face(**F(A.DETERMINED, ly=-10)).pose(0.22, "out", lift=45 + 15 * k, arms="up")
    bowly.pose(0.22, "in", lift=0).pose(0.1, arms="reach")
    bowly.wait(0.25)
chick_laughs(JUMP + 0.3, 1.8)                                       # (on the sill: hop, hop, hop)
bowly.face(**F(A.ANNOYED, ly=-10)).wait(0.4)
A.into_pocket(ep, bowly)                                            # (the bulb goes in his pocket, for safety...)
RUNUP = beats["...a run-up"] = bowly.t
room_wide(RUNUP, cut=False)
bowly.face(**F(A.DETERMINED)).wait(0.2)
backpedal(bowly, 300.0, speed=230, rate=16.0)                       # (back... back... right back to the wall)
bowly.face(**F(A.DETERMINED, eye=1.2, ly=-6)).pose(0.25, "out", sy=0.9, arms="up").wait(0.3)   # (crouch...)
ep.cue(bowly.t, C.drumroll(0.6), 0.3)
bowly.wait(0.5).pose(0.12, sy=1.0)
bowly.walk(LAMP_CX - 170.0, speed=420, arms="up", rate=22.0)        # RUN...
LEAP = bowly.t
ep.cue(LEAP, C.slide_whistle(400, 1300, 0.5, vibrato=False), 0.4)
bowly.arc(0.7, 700.0, float(BASE), -60, arms="up")                  # ...and LEAP (right under it: still nowhere near)
LAND = bowly.t
ep.cue(LAND, C.bonk(), 0.6)
ep.cue(LAND + 0.05, "dry-thud.wav", 0.5)
ep.shake(LAND, 8, 0.3)
bowly.face(**F(A.ALARM, eye=0.9)).pose(0.15, "in", legs="sit", sy=0.86, arms="down").pose(0.2, "back", sy=1.0)
bowly.set(stars=1)                                                  # (bump. On the floor.)
ep.cue(bowly.t, C.tweet(2), 0.3)
bowly.wait(0.9).set(stars=0)
pidge_laughs(bowly.t - 0.5, 1.6, back=room_wide)
later(bowly, pidge.t - 0.4)
A.stand_up(ep, bowly)
A.deadpan(ep, bowly, 0.7)

# ---- try 2: a stool (from the kitchen)
STOOLT = beats["try 2: the kitchen stool"] = later(bowly, pidge.t).t
bowly.set(idea=1)
marks["idea_glow"].append((STOOLT, STOOLT + 0.7))
ep.cue(STOOLT, C.xylo_run(["C6", "E6"], step=0.08), 0.3)
bowly.wait(0.7).set(idea=0)
room_wide(bowly.t, cut=False)
A.go_in(ep, bowly, LIVING_DOOR, speed=170)                          # (out to the kitchen...)
INK = bowly.t
ep.cue(INK + 0.5, "drop-item.wav", 0.3)
A.come_out(ep, bowly, LIVING_DOOR, t=INK + 1.3, prop="stool", arms="carry")   # ...back with the step stool
hold_walk(bowly, LAMP_CX - 90.0, speed=150, arms="carry")
bowly.set(facing=1).pose(0.3, arms="pick", bend=30.0)
marks["stool"].append((bowly.t, (LAMP_CX, BASE - STOOL_T + 6.0, 0.0)))   # (down it goes, under the lamp)
ep.cue(bowly.t, "impact-wood-light.wav", 0.4)
bowly.set(prop="").pose(0.25, bend=0.0, arms="down")
hop_up(bowly, LAMP_CX, float(BASE) - STOOL_T, 0.35, -20, arms="balance")
bowly.set(arms="balance").face(**A.SMUG).wait(0.4)
lamp_shot(bowly.t, cut=False)
bowly.face(**F(A.DETERMINED, ly=-10)).pose(0.35, "out", arms="up", sy=1.04).wait(0.6)   # ...reach...
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).pose(0.25, arms="down", sy=1.0).wait(0.9)   # (36 px. Of course.)
react(bowly.t - 0.8, bowly, 1.2, zoom=1.8, dy=-170.0, back=lamp_shot)
ep.cue(bowly.t - 0.6, C.sad_trombone(), 0.25)

# ---- ...the stool ON the sofa (a soft seat, a wobbly stool) - and the sofa turns out to be springy
STOOL2 = beats["...the stool on the sofa"] = bowly.t
bowly.face(**F(A.CONTENT, lx=-6, ly=4)).wait(0.4)                   # (the sofa seat: higher than any stool...)
ep.cue(bowly.t, "bell-ding.wav", 0.3)
bowly.face(**A.SMUG).wait(0.3)
bowly.arc(0.35, LAMP_CX - 90.0, float(BASE), -20, arms="balance")  # (hop down)
bowly.set(arms="down", facing=1)
A.pick_up(ep, bowly, 0.4)
marks["stool"].append((bowly.t, None))                              # (up it comes...)
bowly.set(prop="stool").pose(0.3, "back", bend=0.0, sy=1.0, arms="carry")
backpedal(bowly, STOOL_SOFA - 88.0, speed=120, arms="carry")        # (a step back...)
bowly.pose(0.3, arms="push")
marks["stool"].append((bowly.t, (STOOL_SOFA, SEAT_Y - 34.0, 0.0)))  # (...and onto the sofa seat)
ep.cue(bowly.t, "impact-soft-1.wav", 0.35)
bowly.set(prop="").pose(0.2, arms="down")
hop_up(bowly, STOOL_SOFA, SEAT_Y - 40.0, 0.45, -60, arms="balance")  # (up onto it)
bowly.set(arms="balance")
WOB = bowly.t
marks["stool_wobble"].append((WOB, WOB + 1.75))
for k in range(2):                                                  # (squish... squish...)
    ep.cue(bowly.t, C.squeak(), 0.3)
    bowly.pose(0.2, "inout", lean=8.0).pose(0.2, "inout", lean=-8.0)
bowly.pose(0.15, lean=0.0).face(**F(A.DETERMINED, ly=-10)).pose(0.35, "out", arms="up", sy=1.04)
bowly.wait(0.4)                                                     # (fingertips... SO close)
TOPPLE = bowly.t
ep.cue(TOPPLE, C.slide_whistle(1100, 300, 0.5, vibrato=False), 0.4)
marks["stool"].append((TOPPLE, None))                               # (the stool shoots out from under him...)
fly(TOPPLE, 0.7, (STOOL_SOFA, SEAT_Y - 34.0), (770.0, SEAT_Y - 36.0), "stool", h=-150, spin=-450)
marks["stool"].append((TOPPLE + 0.7, (770.0, SEAT_Y - 36.0, -90.0)))   # (...onto its side, at the end of the sofa)
ep.cue(TOPPLE + 0.7, "impact-wood-light.wav", 0.4)
bowly.face(**F(A.ALARM, eye=1.4)).pose(0.3, "in", y=SEAT_Y - 2.0, legs="sit", sy=1.0, arms="up")   # ...down he drops
BOUNCE = beats["...BOING (the sofa is springy)"] = bowly.t
ep.cue(BOUNCE, C.boing(0.7, 190), 0.6)
bowly.pose(0.1, sy=0.86).pose(0.38, "out", lift=110.0, sy=1.06)    # BOING: higher than the stool ever got him
bowly.pose(0.38, "in", lift=0.0, sy=1.0)
ep.cue(bowly.t, C.boing(0.3, 320), 0.4)
bowly.pose(0.1, sy=0.92).pose(0.2, "back", sy=1.0, arms="down")
chick_laughs(BOUNCE + 0.2, 1.6)
bowly.face(**F(A.CONTENT, eye=1.2, ly=-8)).wait(0.6)               # (...oh. OH.)

# ---- try 3: the sofa as a trampoline (and the cord is stretchy)
SOFA = beats["try 3: the sofa trampoline"] = bowly.t
bowly.face(**F(A.SMUG)).pose(0.35, "out", legs="stand", arms="reach")   # (up: standing on the seat)
bowly.pose(0.4, "linear", x=LAMP_CX, legs="walk", phase=bowly.st["phase"] + 5.0).set(legs="stand", phase=0.0)
for k in range(2):                                                  # boing... boing...
    ep.cue(bowly.t, C.boing(0.3, 260 + 40 * k), 0.45)
    bowly.pose(0.18, "in", sy=0.9).pose(0.26, "out", lift=40 + 30 * k, sy=1.06, arms="up")
    bowly.pose(0.26, "in", lift=0, sy=1.0)
ep.cue(bowly.t, C.boing(0.5, 220), 0.6)
bowly.pose(0.18, "in", sy=0.86)
GRAB = beats["...he catches the lampshade"] = bowly.t + 0.32
bowly.pose(0.32, "out", lift=103.0, sy=1.06, arms="up")             # BOING - right up to the shade: GOT IT
ep.cue(GRAB, "impact-soft-2.wav", 0.5)
HANG0 = SEAT_Y - 2.0 - 103.0                                        # (his feet, hanging: hands on the rim at 200)
bowly.set(lift=0.0, y=HANG0, sy=1.0).face(**F(A.SMUG))
marks["hold"].append([GRAB, None])
bowly.wait(0.5)
YOYO = beats["...it's stretchy"] = bowly.t
ep.cue(YOYO, C.creak(0.8), 0.4)
chick_laughs(YOYO + 0.4, 3.0)                                       # (the chick bounces along: down, up)
for k in range(3):                                                  # ...the cord stretches: down... and UP (a yo-yo)
    ep.cue(bowly.t, C.slide_whistle(900, 400, 0.55), 0.3)
    bowly.face(**F(A.ALARM, eye=1.2)).pose(0.55, "inout", y=SEAT_Y - 30.0)
    ep.cue(bowly.t, C.slide_whistle(400, 900, 0.45), 0.3)
    bowly.pose(0.45, "out", y=HANG0 + 20 * k)
SWING = beats["...and a swing"] = bowly.t                           # (...and since he's up here anyway: a swing)
RR = bowly.st["y"] - 285.0 - 18.0 + 135.0                           # (ceiling rose -> the middle of him)
ep.cue(SWING, C.creak(0.5), 0.35)
bowly.face(**F(A.BLISS, smile=0.9))
SW_T, SW_P, SW_A = 4.5, 1.5, 24.0
waltzes.append((SWING, SWING + SW_T + 0.4))
for i in range(1, int(SW_T / 0.075) + 1):                           # a pendulum: out over the sofa... and back
    u = i * 0.075
    th = SW_A * min(1.0, u / 1.0) * min(1.0, (SW_T - u) / 1.2) * math.sin(2 * math.pi * u / SW_P)
    r_ = math.radians(th)
    bowly.pose(0.075, "linear", x=LAMP_CX + RR * math.sin(r_), y=168.0 + RR * math.cos(r_), rot=-th)
    if i % 10 == 0:
        ep.cue(bowly.t, "whoosh-soft.wav", 0.25)
bowly.set(x=LAMP_CX, rot=0.0)
chick_laughs(SWING + 0.6, 3.6)
bowly.face(**F(A.ALARM, eye=1.2))
bowly.pose(0.6, "inout", y=SEAT_Y - 2.0)                            # (...down - feet on the sofa again)
LETGO = bowly.t
marks["hold"][-1][1] = LETGO
marks["spring"].append((LETGO, LETGO + 1.6, SEAT_Y - 2.0 - 285.0, "plain"))   # ...lets go: the lamp shoots back up
ep.cue(LETGO, C.boing(0.6, 180), 0.6)
bowly.pose(0.2, arms="down").face(**F(A.CONTENT, ly=-10))
OUT_BULB = LETGO + 0.3                                              # ...and the dead bulb pops out of it
bulb(OUT_BULB, "none")
s_ = bowly.state_at(OUT_BULB + 0.7)
hx_, hy_, hr_ = head(s_)
fly(OUT_BULB, 0.7, (LAMP_CX, SOCKET_Y + 26.0), (hx_, hy_ - hr_ - 46.0), "bulb_dead", h=-80, spin=540)
ep.cue(OUT_BULB + 0.7, C.boing(0.3, 600), 0.5)                      # ...BOING, off the tea cosy...
fly(OUT_BULB + 0.7, 0.5, (hx_, hy_ - hr_ - 46.0), (hx_ + 70.0, hy_ + 40.0), "bulb_dead", h=-90, spin=360)
later(bowly, OUT_BULB + 1.0).pose(0.2, arms="reach")
bowly.set(prop="bulb_dead")                                         # ...and into his hand. (The old one's out!)
ep.cue(bowly.t, "tick-soft.wav", 0.4)
bowly.face(**F(A.SMUG)).wait(0.6)
A.into_pocket(ep, bowly)                                            # (into his pocket it goes)
A.smug_to_camera(ep, bowly, 0.8)

# ---- an idea (and its light bulb lights the room)
IDEA = beats["...an idea (its bulb lights the room)"] = bowly.t
bowly.set(idea=1)
ep.cue(IDEA, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
bowly.wait(0.9).face(**F(A.CONTENT, ly=-12, lx=2)).wait(0.7)        # (...light. From above his head. A BULB.)
react(bowly.t - 0.5, bowly, 1.4, zoom=1.7, dy=-230.0, back=lamp_shot)
bowly.face(**F(A.SMUG, ly=-12)).pose(0.35, arms="up")               # (...he reaches for it, for the lamp...)
POPI = bowly.t + 0.1
ep.cue(POPI, "pop-1.wav", 0.6)
ep.cue(POPI, C.boop(800, 300, 0.15), 0.4)
bowly.wait(0.1).set(idea=0)                                         # ...POP. (Ideas don't work like that.)
marks["idea_glow"].append((IDEA, POPI))
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).pose(0.3, arms="down").wait(0.9)

# ---- try 4: the ladder (in the garden, where Hat Thief left it)
LADDER = beats["try 4: the ladder"] = bowly.t
bowly.set(idea=1).wait(0.6).set(idea=0)                             # (the idea was: THE LADDER)
marks["idea_glow"].append((LADDER, LADDER + 0.6))
ep.cue(LADDER, "bell-ding.wav", 0.4)
hop_up(bowly, LAMP_CX - 100.0, float(BASE), 0.4, -30)
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.6)
A.go_in(ep, bowly, LIVING_DOOR, speed=170)                          # out through the hall...
OUTSIDE = bowly.t + 0.2
loc(OUTSIDE, "home")
wide(OUTSIDE, cx=640.0, cy=440.0, zoom=1.1)
later(pidge, OUTSIDE).set(x=SILL_OUT[0], y=SILL_OUT[1], facing=1)   # (Pidge and the chick, on the same window sill,
chick_at(OUTSIDE, "out")                                            #  seen from the garden)
A.come_out(ep, bowly, HOME_DOOR, t=OUTSIDE + 0.4)
bowly.face(**F(A.DEADPAN, lid_l=0.45, lid_r=0.45))
for k in range(3):                                                  # (brr - night, and a tea cosy)
    ep.cue(bowly.t, C.sniff(1), 0.2)
    bowly.pose(0.08, sx=0.95).pose(0.08, sx=1.0)
follow(bowly.t, cut=False, zoom=1.2, ease_s=0.8)
bowly.walk(LADDER_DOWN[0] - 210.0, speed=150)
bowly.set(facing=1).face(**F(A.CONTENT, ly=6))
A.pick_up(ep, bowly)                                                # grip... HEAVE
for k in range(3):
    ep.cue(bowly.t, C.creak(0.4), 0.4)
    bowly.face(**F(A.DETERMINED, eye=1.3, smile=-0.5)).pose(0.35, "inout", bend=40.0, sy=0.97)
    bowly.pose(0.3, "inout", bend=50.0, sy=1.0)
bowly.face(**F(A.ANNOYED, ly=6)).wait(0.4)                          # (frozen solid, into the ice)
A.straighten(ep, bowly)
bowly.face(**F(A.CONTENT, lx=8, ly=-2)).wait(0.4)                   # (...the broom! On the fence)
BROOM = beats["...the broom: whack the ice"] = bowly.t
ep.cue(BROOM, "bell-ding.wav", 0.4)
bowly.walk(BROOM_X + 70.0, speed=120)
bowly.set(facing=-1)
A.pick_up(ep, bowly)
marks["broom_lean"][0][1] = bowly.t
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
bowly.set(prop="broom_up", arms="hold").pose(0.3, "back", bend=0.0, sy=1.0)
bowly.walk(LADDER_DOWN[0] - 110.0, speed=110, arms="hold")
bowly.set(facing=1, arms="hold")
for k in range(3):                                                  # whack... WHACK... WHACK! (the ice: clang)
    bowly.pose(0.2, "out", arms="toss").pose(0.14, "in", arms="dig", bend=12.0)
    ep.cue(bowly.t, C.clank(), 0.45 + 0.1 * k)
    spray(bowly.t, 0.4, LADDER_DOWN[0] - 20.0, BASE - 6, (-140, 140), (-200, -60), n=8, size=5, seed=30 + k,
          col=(214, 236, 250))
    bowly.pose(0.15, bend=0.0)
RECOIL = bowly.t                                                    # ...and the third one bounces straight back
ep.cue(RECOIL, C.boing(0.4, 300), 0.6)
ep.cue(RECOIL + 0.25, C.bonk(), 0.7)
bowly.pose(0.25, "out", arms="tip").face(**F(A.ALARM, eye=0.9, lid_l=0.5, lid_r=0.5))   # (on his own head)
bowly.set(stars=1).wait(0.6)
SLIP = beats["...and the ice"] = bowly.t
A.slip_fall(ep, bowly, slide_by=-90.0, scramble=1.0)               # (...and the ice is everywhere)
bowly.set(stars=0)
pidge_laughs(bowly.t + 0.2, 1.8, back=lambda tt: follow(tt, cut=True, zoom=1.2))
later(bowly, pidge.t - 0.4)
A.stand_up(ep, bowly)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.8)
bowly.set(arms="hold")
bowly.walk(HOME_DOOR.cx + 160.0, speed=170, arms="hold")            # (in again - with the broom)
bowly.set(arms="hold")
A.go_in(ep, bowly, HOME_DOOR, speed=150)
INSIDE = bowly.t + 0.2
loc(INSIDE, "living")
room_wide(INSIDE)
later(pidge, INSIDE).set(x=SILL_IN[0], y=SILL_IN[1], facing=-1)
chick_at(INSIDE, "window")

# ---- try 5: the broom as a bulb-changer
A.come_out(ep, bowly, LIVING_DOOR, t=INSIDE + 0.3, prop="broom_up", arms="hold")
hold_walk(bowly, LAMP_CX - 85.0, speed=130, arms="hold")          # (his hand right under the socket)
BRM = beats["try 5: the broom as a bulb-changer"] = bowly.t
bowly.set(facing=1)
A.from_pocket(ep, bowly, "broom_bulb", arms="hold")                 # (the new bulb, from his pocket, on the bristles)
bowly.face(**F(A.SMUG, ly=-8)).wait(0.4)
BOUNCEB = beats["...the bulb bounces on the bristles"] = bowly.t   # (boing... boing... BOING - and it stays)
marks["bulb_bounce"].append((BOUNCEB, 3, 0.45))
for k in range(3):
    ep.cue(BOUNCEB + 0.45 * k, C.boing(0.2, 500 + 60 * k), 0.35)
    bowly.face(**F(A.ALARM, eye=1.2, ly=-12)).pose(0.225, "out", sy=0.97).pose(0.225, "in", sy=1.0)
bowly.face(**F(A.SMUG, ly=-8)).wait(0.3)
lamp_shot(bowly.t, cut=False)
bowly.pose(0.9, "inout", arms="up")                                 # up it goes... (wobble... wobble...)
ep.cue(bowly.t - 0.5, C.slide_whistle(500, 800, 0.6), 0.25)
bowly.face(**F(A.DETERMINED, ly=-10)).wait(0.3)
TWIST = bowly.t
for k in range(4):                                                  # ...twist, twist, twist (squeak, squeak)
    ep.cue(bowly.t, C.squeak(), 0.3)
    bowly.pose(0.18, x=bowly.st["x"] + 6.0).pose(0.18, x=bowly.st["x"] - 6.0)
SPIN = beats["...the whole lamp spins"] = bowly.t
marks["spin"].append((TWIST, SPIN + 2.4))                           # (he's turning the whole lamp, not the bulb)
bowly.face(**F(A.ALARM, ly=-10)).wait(0.5)
bowly.set(prop="broom_up").pose(0.4, "in", arms="hold")             # he pulls the broom away... the bulb stays up -
ep.cue(bowly.t, C.slide_whistle(400, 1400, 1.2, vibrato=False), 0.3)   # the lamp UNWINDS...
FLING = bowly.t + 1.0
bowly.wait(1.0)
fly(FLING, 0.8, (LAMP_CX, SOCKET_Y + 10.0), (SOFA0 + 40.0, SEAT_Y - 70.0), "bulb", h=-120, spin=720)   # ...and FLINGS it
ep.cue(FLING, "whoosh-short.wav", 0.5)
bowly.face(**F(A.ALARM, eye=1.4, lx=-8))
DIVE = bowly.t + 0.1
ep.cue(DIVE, C.slide_whistle(600, 1200, 0.4, vibrato=False), 0.35)
marks["broom_in"] = (DIVE, LAMP_CX - 160.0)                         # (the broom dropped where he stood)
ep.cue(DIVE + 0.1, "impact-wood-light.wav", 0.3)
bowly.set(prop="").arc(0.6, SOFA0 + 110.0, SEAT_Y - 30.0, -60, rot=-80.0, arms="dive")   # DIVE...
CAUGHT = beats["...caught!"] = bowly.t
ep.cue(CAUGHT, C.boing(0.4, 300), 0.5)
ep.cue(CAUGHT, "impact-soft-3.wav", 0.4)
bowly.set(prop="bulb", arms="reach")                                # ...onto the sofa - and caught
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.6)
bowly.pose(0.35, "out", rot=0.0, arms="reach", y=float(BASE), x=SOFA0 + 160.0)   # (up off the sofa)
A.smug_to_camera(ep, bowly, 0.7)
later(pidge, bowly.t - 0.5)
A.pidge_clap(ep, pidge, 3)                                          # (a round of applause from the window)
A.into_pocket(ep, bowly)                                            # (the bulb, back in his pocket)

# ---- try 6: the exercise bike (E5's, still in the corner)
BIKE = beats["try 6: the exercise bike"] = later(bowly, pidge.t).t + 0.2
room_wide(BIKE, cut=False)
bowly.face(**F(A.CONTENT, lx=8, ly=4)).wait(0.4)                    # (...the bike. It's TALL.)
bowly.walk(BIKE_HOME - 210.0, speed=140)
bowly.set(facing=1, arms="push")
for k in range(3):                                                  # heave... (it's heavy) ...heave... HEAVE
    ep.cue(bowly.t, C.creak(0.4), 0.35)
    bowly.face(**F(A.DETERMINED, eye=1.3, smile=-0.5)).pose(0.35, "inout", lean=-10.0, sy=0.97)
    bowly.pose(0.25, "inout", lean=0.0, sy=1.0)
DRAG = bowly.t
backpedal(bowly, BIKE_LAMP - 150.0, speed=90, arms="push")          # ...and drags it, backwards, under the lamp
marks["bike"].append((DRAG, BIKE_HOME, BIKE_LAMP, bowly.t - DRAG))
ep.cue(DRAG, C.scrape(bowly.t - DRAG), 0.4)
bowly.set(arms="down").face(**F(A.SMUG)).wait(0.3)
hop_up(bowly, BIKE_LAMP - 52.0, SADDLE_Y, 0.4, -40, arms="balance")   # up onto the saddle...
bowly.set(arms="balance").wait(0.3)
bowly.face(**F(A.DETERMINED, ly=-10)).pose(0.35, "out", arms="up").wait(0.5)   # ...reach... no.
bowly.face(**F(A.ANNOYED, ly=-10)).pose(0.2, arms="balance").wait(0.3)
hop_up(bowly, BIKE_LAMP + 30.0, BARS_Y, 0.35, -30, arms="balance")   # ...onto the HANDLEBARS...
BARS = beats["...on the handlebars"] = bowly.t
for k in range(2):                                                  # (wobble... wobble...)
    ep.cue(bowly.t, C.squeak(), 0.3)
    bowly.pose(0.25, lean=8.0).pose(0.25, lean=-8.0)
bowly.pose(0.15, lean=0.0).face(**F(A.DETERMINED, ly=-10)).pose(0.3, "out", arms="up").wait(0.4)
TIP = bowly.t                                                       # ...the handlebars turn - and over he goes
ep.cue(TIP, C.slide_whistle(1200, 400, 0.6, vibrato=False), 0.4)
bowly.face(**F(A.ALARM, eye=1.4)).arc(0.6, BIKE_LAMP + 190.0, float(BASE), -40, rot=80.0, arms="up")
ep.cue(bowly.t, C.bonk(), 0.6)
ep.cue(bowly.t, "dry-thud.wav", 0.5)
ep.shake(bowly.t, 9, 0.3)
bowly.pose(0.3, "out", rot=90.0)
A.deadpan(ep, bowly, 1.0)                                           # (flat on the floor. A look at us.)
pidge_laughs(bowly.t - 0.6, 1.6, back=room_wide)
later(bowly, pidge.t - 0.4).pose(0.4, "out", rot=0.0)
A.stand_up(ep, bowly)
bowly.set(facing=-1, arms="push")                                  # (...and pulls the bike back into its corner)
BACKB = bowly.t
backpedal(bowly, BIKE_HOME + 150.0, speed=110, arms="push")
marks["bike"].append((BACKB, BIKE_LAMP, BIKE_HOME, bowly.t - BACKB))
ep.cue(BACKB, C.scrape(bowly.t - BACKB), 0.35)
bowly.set(arms="down")

# ---- try 7: the tower
TOWER = beats["try 7: the tower"] = bowly.t + 0.2
bowly.face(**F(A.CONTENT, lx=8, ly=4)).wait(0.4)                    # (...the side table)
bowly.walk(TABLE_HOME - 60.0, speed=120)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # (the mug comes off it first - onto the floor)
MUGDOWN = bowly.t + 0.6
mg = marks["mug"]
marks["mug"] = (mg[0], MUGDOWN, TABLE_HOME + 60.0, None)
ep.cue(MUGDOWN, "tick-soft.wav", 0.4)
bowly.wait(0.6)
bowly.set(arms="push").pose(0.3, "back", bend=0.0, sy=1.0)
DRAG2 = bowly.t
backpedal(bowly, TOWER_X - 60.0, speed=90, arms="push")             # ...and he drags the table under the lamp
marks["table"].append((DRAG2, TABLE_HOME, bowly.t - DRAG2))
ep.cue(DRAG2, C.scrape(bowly.t - DRAG2), 0.4)
bowly.set(arms="down")
STACK_TOP = [TABLE_TOP]


def climb_on(a, top, dur=0.45):
    """Up onto the stack (from the floor), arms out for balance."""
    ep.cue(a.t, C.boing(0.2, 460), 0.3)
    a.arc(dur, TOWER_X, top, -50, arms="balance")
    return a.set(arms="balance")


def climb_off(a, x):
    ep.cue(a.t + 0.35, "dry-thud.wav", 0.3)
    return a.arc(0.4, x, float(BASE), -30, arms="balance").set(arms="down")


def reach_up(a, short):
    """Arms up, tiptoe... and the gap between his fingers and the socket."""
    a.face(**F(A.DETERMINED, ly=-10)).pose(0.35, "out", arms="up", sy=1.04)
    a.wait(0.6)
    if short:
        a.face(**F(A.ANNOYED, ly=-10)).wait(0.4)
    return a.pose(0.25, arms="balance", sy=1.0)


def stack_on(a, prop, kind, thick, sound):
    """Carry it over and put it on top of the stack."""
    a.walk(TOWER_X - 90.0, speed=140, arms="carry")
    a.set(facing=1, arms="carry")
    STACK_TOP.append(STACK_TOP[-1] - thick)
    a.pose(0.3, arms="up")
    marks["stack"].append((a.t, kind))
    ep.cue(a.t, sound, 0.4)
    return a.set(prop="").pose(0.2, arms="down")


lamp_shot(bowly.t, cut=False)
climb_on(bowly, TABLE_TOP)                                          # 1: the table. ...no.
reach_up(bowly, True)
climb_off(bowly, TOWER_X - 120.0)
for i in range(2):                                                  # 2, 3: a cushion... and another
    cx_ = (SOFA0 + 110.0, SOFA1 - 110.0)[i]
    bowly.walk(cx_ - 40.0 if i == 0 else cx_ + 70.0, speed=140)
    bowly.set(facing=1 if i == 0 else -1)
    bowly.pose(0.3, arms="reach")
    marks["cushions_sofa"][i][1] = bowly.t
    ep.cue(bowly.t, "paper-handle-1.wav", 0.3)
    bowly.set(prop="cushion", arms="carry")
    stack_on(bowly, "cushion", "cushion", CUSHION_T, "impact-soft-1.wav")
    climb_on(bowly, STACK_TOP[-1])
    reach_up(bowly, True)
    climb_off(bowly, TOWER_X - 120.0)
CHOC = beats["...the chocolate box (empty)"] = bowly.t
bowly.face(**F(A.CONTENT, lx=8, ly=4)).wait(0.3)                    # (...the chocolate box, by the TV)
room_wide(bowly.t, cut=False)
bowly.walk(CHOCBOX_X - 70.0, speed=150)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)
marks["chocbox"][1] = bowly.t
bowly.set(prop="chocbox", arms="hold").pose(0.3, "back", bend=0.0, sy=1.0)
for k in range(2):                                                  # (shake, shake... empty. Of course.)
    ep.cue(bowly.t, C.shaker(1), 0.35)
    bowly.pose(0.12, arms="shake").pose(0.12, arms="hold")
ep.cue(bowly.t, C.sad_trombone(), 0.3)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.8)
bowly.set(arms="carry")
lamp_shot(bowly.t, cut=False)
stack_on(bowly, "chocbox", "box", BOX_T, "impact-soft-1.wav")
climb_on(bowly, STACK_TOP[-1])
bowly.face(**F(A.DETERMINED, eye=1.3, ly=-10)).pose(0.4, arms="up", sy=1.08)   # (SO close. Fingertips. Tiptoe...)
ep.cue(bowly.t, C.creak(0.5), 0.3)
bowly.wait(0.4)
react(bowly.t - 0.6, bowly, 1.2, zoom=1.9, dy=-200.0, back=lamp_shot)
bowly.wait(0.6).pose(0.12, "out", lift=14.0).pose(0.12, "in", lift=0.0)   # (...a little JUMP. On a tower.)
WOB1 = bowly.t
marks["wobble"].append((WOB1, WOB1 + 1.4))
ep.cue(WOB1, C.creak(0.8), 0.5)
for k in range(2):
    bowly.face(**F(A.ALARM, eye=1.4)).pose(0.25, "inout", lean=12.0, arms="balance").pose(0.25, "inout", lean=-12.0)
bowly.pose(0.3, lean=0.0, sy=1.0).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(0.5)   # (...don't do that again)
climb_off(bowly, TOWER_X - 120.0)
PAPERS = beats["...the old newspapers"] = bowly.t
bowly.face(**F(A.CONTENT, lx=8, ly=4)).wait(0.4)                    # (...the papers under the TV)
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.8)
bowly.walk(PAPERS_X - 110.0, speed=150)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.45)
marks["papers_home"][1] = bowly.t
ep.cue(bowly.t, "paper-shuffle.wav", 0.45)
bowly.set(prop="papers", arms="carry").pose(0.3, "back", bend=0.0, sy=1.0)
lamp_shot(bowly.t + 2.0, cut=False)
stack_on(bowly, "papers", "papers", PAPERS_T, "paper-handle-2.wav")
TOP = beats["...at the top"] = bowly.t
climb_on(bowly, STACK_TOP[-1], 0.5)
WOBS = bowly.t
for k in range(3):                                                  # (wobble... wobble...)
    ep.cue(bowly.t, C.creak(0.3), 0.3)
    bowly.pose(0.3, "inout", lean=6.0).pose(0.3, "inout", lean=-6.0)
bowly.pose(0.2, lean=0.0)
marks["wobble"].append((WOBS, bowly.t))
bowly.face(**F(A.SMUG, ly=-10)).pose(0.35, arms="up")              # ...he can reach. He CAN REACH.
A.from_pocket(ep, bowly, "bulb", arms="up")                         # (the new bulb, from his pocket)
OFF2 = beats["...the torch goes off"] = bowly.t + 0.3               # (and the torch picks NOW to go off)
marks["torch_off"].append((OFF2, OFF2 + 2.6))
ep.cue(OFF2, C.zip_up(0.1), 0.35)
marks["blackout"].append([OFF2, OFF2 + 2.6])
silences.append((OFF2, OFF2 + 2.6))
bowly.wait(0.5).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)   # (just his eyes. Blink.)
later(pidge, OFF2 + 1.3)
for k in range(3):                                                  # (Pidge taps on the glass...)
    ep.cue(pidge.t + 0.12, "tap.wav", 0.4)
    pidge.pose(0.12, "in", peck=1.0).pose(0.14, "out", peck=0.0)
ep.cue(OFF2 + 2.6, "click-sharp.wav", 0.35)                         # ...and back it comes. (Thank you, Pidge.)
later(bowly, OFF2 + 2.6).face(**F(A.CONTENT, ly=-10)).wait(0.4)
SCREW = beats["...screwing it in"] = bowly.t
for k in range(4):                                                  # twist... twist... (squeak)
    ep.cue(bowly.t, C.squeak(), 0.35)
    bowly.pose(0.2, sx=0.96).pose(0.2, sx=1.0)
bowly.set(prop="")
bulb(bowly.t, "new")
LIGHT = beats["LIGHT!"] = bowly.t + 0.4
bulb(LIGHT, "on")
dark(LIGHT, 0.0, 0.15)
marks["torch"][-1][1] = LIGHT
ep.cue(LIGHT, "bell-ding.wav", 0.6)
ep.cue(LIGHT + 0.05, C.ta_da(), 0.45)
bowly.wait(0.4).face(**F(A.BLISS, smile=1.0)).pose(0.3, arms="up", sy=1.06)   # LIGHT!
later(pidge, LIGHT + 0.3)
A.pidge_clap(ep, pidge, 4)
chick_laughs(LIGHT + 0.3, 1.6)
bowly.wait(0.6)
A.smug_to_camera(ep, bowly, 0.7)

# ---- ...and down comes the tower (the stretchy cord again)
FALL = beats["...and down comes the tower"] = bowly.t + 0.2
ep.cue(FALL, C.creak(0.6), 0.45)
marks["wobble"].append((FALL, FALL + 1.0))
for k in range(2):
    bowly.pose(0.25, "inout", lean=10.0, arms="balance").pose(0.25, "inout", lean=-10.0)
bowly.face(**F(A.ALARM, eye=1.4)).pose(0.15, lean=0.0, arms="up")  # ...he leaps for the lampshade - and his
GO = bowly.t                                                        #    push sends the tower flying
marks["collapse"] = GO
ep.cue(GO, C.clank(), 0.5)
ep.cue(GO + 0.1, "impact-wood-light.wav", 0.6)
ep.cue(GO + 0.35, "paper-crumple.wav", 0.4)
ep.shake(GO + 0.3, 10, 0.35)
marks["table_tip"] = GO + 0.1
stk = STACK_TOP                                                     # [table, cushion, cushion, box, papers] tops
fly(GO, 0.6, (TOWER_X + 10.0, stk[4] + 15.0), (TOWER_X + 260.0, BASE - 10.0), "papers", h=-60, spin=200)
fly(GO + 0.05, 0.6, (TOWER_X, stk[3] + 6.0), (TOWER_X - 250.0, BASE - 14.0), "chocbox", h=-80, spin=-260)
marks["chocbox_floor"] = (GO + 0.65, TOWER_X - 250.0)
for k, (dx, h) in enumerate(((-150, -90), (170, -70))):             # (cushions this way and that)
    fly(GO + 0.05 * k, 0.55, (TOWER_X, stk[1 + k] + 13.0), (TOWER_X + dx, BASE - 16.0), "cushion", h=h,
        spin=90 * (k * 2 - 1))
    marks["cushions_floor"].append((GO + 0.6, TOWER_X + dx))
for k in range(5):                                                  # (sheets of newspaper, everywhere)
    sx_ = TOWER_X + 120 + 70 * k
    fly(GO + 0.1 + 0.05 * k, 0.8 + 0.1 * k, (TOWER_X + 20.0, stk[4] + 12.0), (sx_, BASE - 6.0), "sheet",
        h=-90 - 20 * k, spin=150 * (k % 2 * 2 - 1))
    marks["sheets"].append((GO + 0.9 + 0.1 * k, sx_))
marks["papers_floor"] = (GO + 0.6, TOWER_X + 260.0)
bowly.arc(0.3, LAMP_CX, SHADE_TOP + SHADE_H + 285.0, -30, arms="up")   # (...catches the shade: hangs from the lamp)
marks["hold"].append([bowly.t, None])
LOWER = beats["...lowered gently to the floor"] = GO + 1.2
bowly.wait(0.9)
ep.cue(LOWER, C.creak(1.2), 0.4)
ep.cue(LOWER, C.slide_whistle(1000, 400, 2.4), 0.3)
bowly.face(**F(A.ALARM, eye=1.2, ly=8)).pose(2.4, "inout", y=float(BASE))   # ...the cord stretches, all the way down
LANDED = bowly.t
bowly.face(**F(A.CONTENT, lx=4)).wait(0.5)
REL = LANDED + 0.4
marks["hold"][-1][1] = REL
marks["spring"].append((REL, REL + 2.4, float(BASE) - 285.0, "bonk"))   # ...lets go: BOING up - and back DOWN
ep.cue(REL, C.boing(0.7, 160), 0.6)
bowly.wait(0.4).pose(0.25, arms="down").face(**F(A.BLISS, smile=0.8))
BONK2 = REL + 0.68
ep.cue(BONK2, C.bonk(), 0.65)                                       # ...BONK. On the tea cosy.
later(bowly, BONK2).pose(0.12, sy=0.92).pose(0.2, "back", sy=1.0).set(stars=1)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.1).set(stars=0)
cush_x = marks["cushions_floor"][0][1]
bowly.walk(cush_x + 30.0, speed=90)
bowly.set(facing=1)
bowly.pose(0.4, "out", legs="sit", y=float(BASE) - 10.0, arms="down")   # ...and flops down on a cushion. Done.
ep.cue(bowly.t, "impact-soft-3.wav", 0.4)
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.6)
A.deadpan(ep, bowly, 0.9)

# ================================================================== ACT 3 - TOPPER: morning
DAWN = beats["...it's morning"] = bowly.t + 0.4
marks["sky"] = DAWN
for k in range(3):
    ep.cue(DAWN + 1.2 + 0.7 * k, C.tweet(2), 0.3)
bowly.wait(1.5).face(**F(A.CONTENT, lx=8, ly=-4)).wait(0.6)         # (...the window. It's light.)
bowly.face(**F(A.ALARM, lx=8, ly=-4)).wait(0.5)
react(bowly.t - 0.5, bowly, 1.4, zoom=1.8, dy=-150.0, back=room_wide)
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.9)        # (it's MORNING.)
MAIL = beats["...the morning paper"] = bowly.t + 0.2
marks["morning_paper"] = (MAIL, None)
ep.cue(MAIL, "drop-item.wav", 0.5)                                  # (THUMP: the paper, through the door)
ep.cue(MAIL + 0.05, "paper-handle-1.wav", 0.4)
bowly.wait(0.5).face(**F(A.CONTENT, lx=-8)).wait(0.4)
A.stand_up(ep, bowly)
bowly.walk(LIVING_DOOR.cx + 110.0, speed=120)                       # (to the door...)
bowly.set(facing=-1)
A.pick_up(ep, bowly, 0.4)
marks["morning_paper"] = (MAIL, bowly.t)
bowly.set(prop="newspaper", arms="hold").pose(0.3, "back", bend=0.0, sy=1.0)
HEAD = beats["...HOW TO CHANGE A LIGHT BULB"] = bowly.t + 0.3       # (the headline. Close up.)
marks["inserts"].append((HEAD, HEAD + 2.6, "paper"))
ep.cue(HEAD + 0.1, "bell-ding.wav", 0.4)
silences.append((HEAD, HEAD + 4.4))
bowly.wait(2.9).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)   # (...a look at us.)
bowly.set(prop="", tuck="newspaper")
bowly.walk(SWITCH[0] + 70.0, speed=90)
bowly.set(facing=-1).pose(0.2, arms="reach")
CLICK = beats["...light off"] = bowly.t
ep.cue(CLICK, "click-sharp.wav", 0.55)
marks["switch"].append((CLICK, 0))
bulb(CLICK, "new")                                                  # (the bulb goes off. It's daytime anyway.)
bowly.pose(0.2, arms="down")
A.smug_to_camera(ep, bowly, 0.8)
bowly.walk(TABLE_HOME + 20.0, speed=120)                            # (his tea - on the floor by the sofa)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)
mg = marks["mug"]
marks["mug"] = (mg[0], mg[1], mg[2], bowly.t)
bowly.set(prop="mug").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
bowly.face(**F(A.BLISS, smile=0.7)).pose(0.3, arms="sip")          # a sip...
COLD = beats["...cold tea"] = bowly.t + 0.3
ep.cue(COLD, C.boop(500, 200, 0.2), 0.4)
bowly.wait(0.3).face(**F(A.ANNOYED, eye=1.2, smile=-0.6)).wait(0.7)   # ...COLD.
bowly.pose(0.3, arms="hold").face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.8)
bowly.set(prop="")                                                  # (the mug, back on the floor)
marks["mug2"] = (bowly.t, bowly.st["x"] + 70.0)
GLOW = beats["...the old bulb"] = bowly.t + 0.2                     # (...something in his pocket. Warm.)
bowly.face(**F(A.CONTENT, ly=6)).wait(0.3)
A.from_pocket(ep, bowly, "bulb_dead", arms="reach")                 # (the old, dead bulb...)
bowly.face(**F(A.CONTENT, lx=8, ly=-2)).wait(0.5)
LIT = bowly.t
bowly.set(prop="bulb_lit")                                          # ...PING. It lights up. In his hand.
ep.cue(LIT, "bell-ding.wav", 0.55)
ep.cue(LIT + 0.1, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.06), 0.35)
react(LIT + 0.1, bowly, 2.2, zoom=1.8, dy=-160.0, back=room_wide)
bowly.wait(0.5).face(**F(A.ALARM, eye=1.4, lx=8)).wait(0.8)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.2)          # (to us.)
later(pidge, bowly.t - 1.0)
A.pidge_laugh(ep, pidge, 1.6)
chick_laughs(pidge.t - 1.6, 1.6)
END = beats["end card"] = max(bowly.t, pidge.t) + 0.4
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


# ------------------------------------------------------------------ the lamp, the light, the dark
def dark_level(t):
    """How dark it is (0 lit .. 1 black): dusk / night outside, the room's state, the flicker, the blackouts."""
    if where(t) == "home":
        return 0.3 if t < ROOM else 0.55
    lvl = 0.0
    for tt, level, ramp in sorted(marks["dark"]):
        if t < tt:
            break
        k = 1.0 if ramp <= 0 else min(1.0, (t - tt) / ramp)
        lvl = lvl + (level - lvl) * k
    for t0, t1 in marks["flicker"]:
        if t0 <= t < t1:
            lvl = 0.5 if int((t - t0) / 0.11) % 2 else 0.05
    for t0, t1 in marks["blackout"]:
        if t0 <= t < (t1 if t1 is not None else 1e9):
            lvl = 0.95
    return lvl


def lamp_shade(t):
    """(x, y of the shade's top) - hanging at rest, held (it follows his hands, the cord stretching), springing back
    after he lets go (and once, coming right back down on his head)."""
    x, y = LAMP_CX, SHADE_TOP
    for t0, t1 in marks["hold"]:
        if t0 <= t < (t1 if t1 is not None else 1e9):
            hx, hy, _ = bowly_point(bowly.state_at(t), 0, -285)             # (between his hands, swinging or not)
            return hx, min(hy - SHADE_H, 420.0)
    for t0, t1, y_rel, kind in marks["spring"]:
        if t0 <= t < t1:
            u = t - t0
            y_from = y_rel - SHADE_H
            if kind == "bonk" and u < 0.68:                 # up... and DOWN onto his head (the rim at his cosy)
                top_hit = float(BASE) - 330.0 - SHADE_H
                if u < 0.34:
                    y = y_from + (SHADE_TOP - 60.0 - y_from) * ease(u / 0.34, "out")
                else:
                    y = SHADE_TOP - 60.0 + (top_hit - SHADE_TOP + 60.0) * ease((u - 0.34) / 0.34, "in")
            else:
                if kind == "bonk":
                    u, y_from = u - 0.68, float(BASE) - 330.0 - SHADE_H
                y = SHADE_TOP + (y_from - SHADE_TOP) * math.exp(-6 * u) * math.cos(11 * u)
                x = LAMP_CX + 14 * math.exp(-2.5 * u) * math.sin(7 * u)
    return x, y


def spin_amount(t):
    for t0, t1 in marks["spin"]:
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            return math.sin(u * math.pi) * (6 + 18 * u)              # (it winds up, then unwinds faster)
    return 0.0


def far_with_window(base, kind):
    """The living room's back wall with the window at night (dark, a moon) or at dawn (pink and gold)."""
    img = base.copy()
    p = Pen(img)
    mx, my = (WX0 + WX1) / 2, (WY0 + WY1) / 2
    panes = [(WX0, WY0, mx - 5, my - 5), (mx + 5, WY0, WX1, my - 5), (WX0, my + 5, mx - 5, WY1),
             (mx + 5, my + 5, WX1, WY1)]
    for k, (x0, y0, x1, y1) in enumerate(panes):
        if kind == "night":
            p.rect((x0, y0, x1, y1), (28, 34, 70), r=2, w=0)
            if k >= 2:
                p.rect((x0, y1 - 40, x1, y1), (120, 130, 160), r=0, w=0)   # (snow, by moonlight)
        else:
            p.rect((x0, y0, x1, y1), (250, 170, 150) if k < 2 else (255, 214, 150), r=2, w=0)
            if k >= 2:
                p.rect((x0, y1 - 40, x1, y1), (250, 236, 226), r=0, w=0)
    if kind == "night":
        p.ell((WX0 + 30, WY0 + 22, WX0 + 66, WY0 + 58), (240, 240, 220), w=0)          # the moon
        for sx_, sy_ in ((WX0 + 100, WY0 + 30), (WX1 - 40, WY0 + 60), (WX1 - 90, WY0 + 26)):
            p.ell((sx_ - 2, sy_ - 2, sx_ + 2, sy_ + 2), (250, 250, 230), w=0)
    else:
        p.ell((WX0 + 40, my + 30, WX0 + 120, my + 110), (255, 236, 160), w=0)            # the sun, coming up
    return img


# ------------------------------------------------------------------ the scene (the garden + the living room)
class Scene:
    def __init__(self):
        day = S.paint_living_far()
        self.far_day, self.far_night, self.far_dawn = day, far_with_window(day, "night"), far_with_window(day, "dawn")
        self.living_near = S.paint_living_room(table=False, cushions=False)
        self.home_far = S.paint_far(seed_sun=False)
        Pen(self.home_far).ell((1260, 80, 1330, 150), (240, 240, 220), w=0)             # (a moon, outside)
        self.home_near = S.paint_home(ice=False, tall_door=True)
        LIVING_DOOR.plate, HOME_DOOR.plate = self.living_near, self.home_near
        self.snow = S.Snowfall(50, seed=17)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.font_head = ImageFont.truetype(T.TITLE_FONT, 64)
        self.font_mast = ImageFont.truetype(T.TITLE_FONT, 44)
        self._blend = {}
        self.set_time(0.0)

    def set_time(self, t):
        w = where(t)
        scene_loc[0] = w
        if w == "home":
            self.far, self.near = self.home_far, self.home_near
            return
        self.near = self.living_near
        d = marks["sky"]
        if d is None or t < d:
            self.far = self.far_night
        elif t < d + 2.5:
            k = round(smooth01((t - d) / 2.5), 2)
            self.far = self._blend.setdefault(("nd", k), Image.blend(self.far_night, self.far_dawn, k))
        elif t < d + 5.0:
            k = round(smooth01((t - d - 2.5) / 2.5), 2)
            self.far = self._blend.setdefault(("dd", k), Image.blend(self.far_dawn, self.far_day, k))
        else:
            self.far = self.far_day
        if len(self._blend) > 120:
            self._blend.clear()

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        if scene_loc[0] == "home":
            self.garden(p, t)
            return
        LIVING_DOOR.draw_back(p, t)
        self.wall_poster(p)
        on = state_at(marks["switch"], t, 1)                                         # the light switch
        p.rect((SWITCH[0] - 14, SWITCH[1] - 20, SWITCH[0] + 14, SWITCH[1] + 20), (250, 248, 240), r=3, w=0)
        p.rect((SWITCH[0] - 4, SWITCH[1] - (12 if on else -2), SWITCH[0] + 4, SWITCH[1] + (2 if on else 12)),
               (150, 150, 160), r=2, w=0)
        mp = marks["morning_paper"]
        if mp and t >= mp[0] and (mp[1] is None or t < mp[1]):                       # the morning paper, on the mat
            R.PROPS["newspaper"](p, LIVING_DOOR.cx + 40.0, BASE - 14.0, 1, t)
        self.screen(p, t)
        self.bike(p, t)
        self.lamp(p, t)
        self.furniture(p, t)

    def wall_poster(self, p):
        x0, y0, x1, y1 = WALL_POSTER
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        p.rect((x - 34, y - 44, x + 34, y + 44), (252, 250, 240), r=3, w=0)
        p.text((x, y - 28), "MY NEW YEAR", 9, (90, 90, 100), stroke=0)
        p.text((x, y - 6), "GET FIT!", 15, RED, stroke=0)
        p.ell((x - 10, y + 8, x + 10, y + 28), (250, 214, 176), w=0)
        p.text((x, y + 40), "...NEXT YEAR", 10, (50, 90, 200), stroke=0)

    def screen(self, p, t):
        x0, y0, x1, y1 = SCREEN
        if state_at(marks["tv"], t, "off") == "off":
            p.rect((x0, y0, x1, y1), (26, 30, 36), r=4, w=0)
            return
        p.rect((x0, y0, x1, y1), (120, 200, 230), r=4, w=0)                          # the workout show (again)
        p.rect((x0, y1 - 30, x1, y1), (230, 120, 160), r=0, w=0)
        cx, base, col = (x0 + x1) / 2, y1 - 30, (60, 50, 70)
        k = abs(math.sin(t * 4.0))
        hip, sh = (cx - 12, base - 50), (cx + 16, base - 30 + 4 * k)
        for sd in (-1, 1):
            p.line([hip, (cx - 12 + sd * 8, base)], w=6, fill=col)
        p.line([hip, sh], w=8, fill=col)
        p.ell((sh[0] - 2, sh[1] - 2, sh[0] + 20, sh[1] + 20), col, w=0)
        p.line([sh, (cx - 2, base - 2)], w=6, fill=col)
        p.text((cx, y0 + 18), "TOUCH YOUR TOES!", 15, (255, 255, 255), stroke=0)

    def bike_x(self, t):
        x = BIKE_HOME
        for t0, x0, x1, dur in marks["bike"]:
            if t >= t0:
                x = x0 + (x1 - x0) * smooth01((t - t0) / max(dur, 0.01))
        return x

    def bike(self, p, t):
        """E5's exercise bike: in the corner by the window, until he drags it under the lamp."""
        x, y = self.bike_x(t), CY_BIKE
        dark_, metal = (60, 64, 80), (150, 156, 170)
        p.rect((x - 130, BASE - 20, x + 150, BASE - 8), dark_, r=6, w=0)
        p.line([(x - 52, BASE - 14), (x - 52, y - 36)], w=12, fill=dark_)
        p.ell((x - 86, y - 50, x - 18, y - 30), (40, 40, 48), w=0)
        p.line([(x + 110, BASE - 14), (x + 62, y - 88)], w=12, fill=dark_)
        p.line([(x - 6, y - 90), (x + 66, y - 94)], w=9, fill=metal)
        fx, fy = x + 110, BASE - 76
        p.ell((fx - 50, fy - 50, fx + 50, fy + 50), (200, 60, 60), w=0)
        p.ell((fx - 40, fy - 40, fx + 40, fy + 40), (90, 94, 110), w=0)
        p.line([(x, y), (fx, fy)], w=4, fill=(40, 40, 48))
        p.ell((x - 9, y - 9, x + 9, y + 9), dark_, w=0)

    def lamp(self, p, t):
        """The ceiling lamp on its (stretchy) cord: shade, bulb (lit / dead / none / new / on), turning round when
        he twists it with the broom."""
        p.rect((-10, -10, 1610, 18), (226, 214, 196), r=0, w=0)                       # (the ceiling)
        x, y = lamp_shade(t)
        sp = spin_amount(t)
        if sp:                                                                         # (a twisted cord)
            pts = [(LAMP_CX + 6 * math.sin(k * 1.3 + sp), 18 + (y - 18) * k / 12) for k in range(13)]
            p.line(pts, w=4, fill=(60, 60, 70))
        else:
            p.line([(LAMP_CX, 18), (x, y)], w=4, fill=(60, 60, 70))
        p.ell((LAMP_CX - 14, 10, LAMP_CX + 14, 24), (200, 196, 186), w=0)
        tilt = math.degrees(math.atan2(x - LAMP_CX, max(1.0, y - 18.0)))               # (swinging: the shade tilts)
        if abs(tilt) > 0.5:
            p.rotate(x, y, -tilt)
        wf = max(0.15, abs(math.cos(sp))) if sp else 1.0                               # (turning: the shade narrows)
        p.poly([(x - 26 * wf, y), (x + 26 * wf, y), (x + 58 * wf, y + SHADE_H), (x - 58 * wf, y + SHADE_H)],
               (196, 70, 64), w=0)
        p.rect((x - 58 * wf, y + SHADE_H - 6, x + 58 * wf, y + SHADE_H), (160, 52, 48), r=2, w=0)
        st = state_at(marks["bulb"], t, "lit")
        by = y + SHADE_H + 8 + 26                                                      # (the bulb's cap, under it)
        if st in ("lit", "on"):
            _bulb_lit(p, x, by - 26, 1, t)
        elif st in ("dead", "new"):
            p.rect((x - 7, by - 34, x + 7, by - 22), (170, 172, 180), r=2, w=0)
            p.ell((x - 15, by - 26, x + 15, by + 6), (176, 178, 186) if st == "dead" else (250, 250, 236), w=0)
        else:
            p.rect((x - 9, y + SHADE_H - 2, x + 9, y + SHADE_H + 10), (90, 90, 100), r=2, w=0)   # (empty socket)
        if abs(tilt) > 0.5:
            p.rotate(0, 0, 0)

    def table_x(self, t):
        x = TABLE_HOME
        for t0, x0, dur in marks["table"]:
            if t >= t0:
                x = x0 + (TOWER_X - x0) * smooth01((t - t0) / max(dur, 0.01))
        return x

    def table_draw(self, p, x):
        p.rect((x - 40, BASE - 120, x + 40, BASE - 106), WOOD, r=4, w=0)
        p.rect((x - 6, BASE - 106, x + 6, BASE), (120, 84, 54), r=2, w=0)
        p.rect((x - 30, BASE - 106, x + 30, BASE - 92), (130, 90, 58), r=3, w=0)       # (the drawer)
        p.ell((x - 4, BASE - 103, x + 4, BASE - 95), (220, 190, 120), w=0)

    def furniture(self, p, t):
        """The side table (dragged under the lamp, tipped over at the end), the mug, the stool, the cushions (on
        the sofa, on the stack, on the floor), the chocolate box, the old papers, the broom."""
        for i, (t0, t1) in enumerate(marks["cushions_sofa"]):                          # cushions on the sofa
            if t1 is None or t < t1:
                cx = (SOFA0 + 110, SOFA1 - 110)[i]
                p.rect((cx - 60, SEAT_Y - 120, cx + 60, SEAT_Y - 40), CUSH, r=20, w=0)
        ps = marks["paper_sofa"]
        if ps and t >= ps[0]:
            R.PROPS["newspaper"](p, ps[1], SEAT_Y - 14.0, 1, t)
        ph = marks["papers_home"]
        if ph[1] is None or t < ph[1]:                                                 # the papers, under the TV
            _papers(p, PAPERS_X, BASE - 10.0, 1, t)
        cb = marks["chocbox"]
        if cb[1] is None or t < cb[1]:                                                 # the chocolate box, by the TV
            _chocbox(p, CHOCBOX_X, BASE - 14.0, 1, t)
        cf_ = marks.get("chocbox_floor")
        if cf_ and t >= cf_[0]:
            _chocbox(p, cf_[1], BASE - 14.0, 1, t)
        st = state_at(marks["stool"], t, None)                                         # the stool: under the lamp,
        if st is not None:                                                             # on the sofa (wobbling with
            sx_, sy_, rot_ = st                                                        # him), on its side
            wob = 0.0
            for w0, w1 in marks["stool_wobble"]:
                if w0 <= t < w1:
                    wob = bowly.state_at(t)["lean"]
            if abs(rot_) > 0.01:
                p.rotate(sx_, sy_, rot_)
            elif abs(wob) > 0.01:
                p.rotate(sx_, sy_ + 30.0, wob)
            _stool(p, sx_, sy_, 1, t)
            p.rotate(0, 0, 0)
        tr = marks["torch_rest"]
        if tr is not None and t >= tr:                                                 # the torch, propped on the
            p.rotate(TORCH_REST[0], TORCH_REST[1], 58.0)                               # sofa arm (aimed at the lamp)
            _torch(p, TORCH_REST[0], TORCH_REST[1], -1, t)
            p.rotate(0, 0, 0)
        tx = self.table_x(t)
        if marks["table_tip"] is not None and t >= marks["table_tip"]:                 # (on its side, after the fall)
            k = smooth01((t - marks["table_tip"]) / 0.4)
            p.rotate(tx + 40, BASE, -85 * k)
            self.table_draw(p, tx)
            p.rotate(0, 0, 0)
        else:
            self.table_draw(p, tx)
        mg = marks["mug"]                                                              # the mug: on the table, then
        if mg is not None and t >= mg[0]:                                              # on the floor, then in hand
            if mg[1] is None or t < mg[1]:
                R.PROPS["mug"](p, tx - 6.0, TABLE_TOP - 4.0, 1, t)
            elif mg[3] is None or t < mg[3]:
                R.PROPS["mug"](p, mg[2], BASE - 6.0, 1, t)
        m2 = marks.get("mug2")
        if m2 and t >= m2[0]:                                                          # (...and down again, cold)
            R.PROPS["mug"](p, m2[1], BASE - 6.0, 1, t)
        cf = marks["collapse"]
        top = TABLE_TOP
        for ts, kind in marks["stack"]:                                                # the stack on the table
            if t >= ts and (cf is None or t < cf):
                wob = 0.0
                for w0, w1 in marks["wobble"]:
                    if w0 <= t < w1:
                        wob = 4 * math.sin((t - w0) * 18)
                if kind == "cushion":
                    p.rect((TOWER_X - 58 + wob, top - CUSHION_T, TOWER_X + 58 + wob, top), CUSH, r=12, w=0)
                    top -= CUSHION_T
                elif kind == "box":                                                    # (the flat chocolate box)
                    bx = TOWER_X + wob * 1.2
                    p.rect((bx - 34, top - BOX_T, bx + 34, top), (190, 40, 60), r=3, w=0)
                    p.rect((bx - 4, top - BOX_T, bx + 4, top), (250, 200, 60), r=0, w=0)
                    top -= BOX_T
                else:
                    _papers(p, TOWER_X + wob * 1.5, top - 2.0, 1, t)
                    top -= PAPERS_T
        for tl, x in marks["cushions_floor"]:
            if t >= tl:
                p.rect((x - 58, BASE - 34, x + 58, BASE), CUSH, r=14, w=0)
        pf = marks["papers_floor"]
        if pf and t >= pf[0]:
            _papers(p, pf[1], BASE - 6.0, 1, t)
        for tl, x in marks["sheets"]:
            if t >= tl:
                _sheet(p, x, BASE - 4.0, 1, t)
        bi = marks["broom_in"]
        if bi and t >= bi[0]:                                                          # the broom, on the floor
            p.line([(bi[1] - 100, BASE - 8), (bi[1] + 90, BASE - 8)], w=8, fill=(150, 110, 70))
            p.poly([(bi[1] + 90, BASE - 16), (bi[1] + 130, BASE - 22), (bi[1] + 130, BASE), (bi[1] + 90, BASE - 2)],
                   (222, 186, 96), w=0)

    def garden(self, p, t):
        """Outside: the ladder frozen to the path (Hat Thief left it there), the broom on the fence, the rod in the
        snow; at night the front window is dark."""
        S.draw_smoke(p, t)
        HOME_DOOR.draw_back(p, t)
        if t >= ROOM:
            p.rect((40, 404, 175, 520), (34, 40, 74), r=6, w=0)                        # (the front window, dark)
        p.rect((LADDER_DOWN[0] - 175, BASE - 14, LADDER_DOWN[0] + 175, BASE + 10), (176, 214, 240), r=10, w=0)   # ice
        lx, ly = LADDER_DOWN
        p.rect((lx - 150, ly - 12, lx + 150, ly), (176, 128, 74), r=3, w=0)            # the ladder, flat
        for k in range(9):
            rx = lx - 140 + k * 35
            p.rect((rx, ly - 12, rx + 6, ly), (120, 84, 46), r=1, w=0)
        for k in range(6):                                                              # (frost on it)
            p.line([(lx - 130 + 50 * k, ly - 12), (lx - 110 + 50 * k, ly - 2)], w=3, fill=(236, 248, 255))
        if marks["broom_lean"][0][1] is None or t < marks["broom_lean"][0][1]:
            p.line([(BROOM_X + 22, BASE - 46), (BROOM_X - 22, BASE - 230)], w=8, fill=(150, 110, 70))
            p.poly([(BROOM_X + 8, BASE - 50), (BROOM_X + 36, BASE - 42), (BROOM_X + 44, BASE), (BROOM_X + 2, BASE)],
                   (222, 186, 96), w=0)
        p.line([(ROD_REST - 120, BASE - 8), (ROD_REST + 120, BASE - 14)], w=7, fill=(110, 75, 50))   # the rod

    # ---- in front of the characters
    def draw_front(self, p, t):
        w = scene_loc[0]
        place = state_at(marks["chick"], t, "hidden")
        laughing = any(t0 <= t < t1 for t0, t1 in marks["chick_laugh"])
        if w == "home":
            HOME_DOOR.draw_front(p, t)
            if place == "out":
                draw_chick(p, CHICK_OUT[0], CHICK_OUT[1], t, laughing)
            elif place == "lamp":
                draw_chick(p, CHICK_LAMP[0], CHICK_LAMP[1], t, laughing)
        else:
            LIVING_DOOR.draw_front(p, t)
            if place == "window":
                draw_chick(p, CHICK_IN[0], CHICK_IN[1], t, laughing)
        if place == "ride":                                                            # on Pidge's back, flying in
            ps = pidge.state_at(t)
            if ps["visible"]:
                draw_chick(p, ps["x"] - 6 * (1 if ps["facing"] >= 0 else -1), ps["y"] - 46, t)
        for t0, t1, x0, y0, x1, y1, hh, spin, prop, wh in marks["flyers"]:              # things in the air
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

    # ---- on the output frame: the dark (with the light that gets through it), snow outside, cards
    def to_screen(self, t, x, y):
        cx, cy, z = ep.shot_at(t)
        cw, ch = 1600.0 / z, 900.0 / z
        x0 = min(max(cx - cw / 2, 0.0), 1600.0 - cw)
        y0 = min(max(cy - ch / 2, 0.0), 900.0 - ch)
        return (x - x0) * z * T.OUT_W / 1600.0, (y - y0) * z * T.OUT_H / 900.0, z * T.OUT_W / 1600.0

    def darkness(self, out, t):
        a = dark_level(t)
        if a <= 0.01:
            return
        W, H = out.size
        mask = Image.new("L", (W, H), int(255 * a))
        md = ImageDraw.Draw(mask)
        bs = bowly.state_at(t)
        if any(t0 <= t < (t1 if t1 is not None else 1e9) for t0, t1 in marks["blackout"]):   # just his eyes
            if bs["visible"]:
                for ex, ey in eyes(bs):
                    sx, sy, sc = self.to_screen(t, ex, ey)
                    r = 10 * sc
                    md.ellipse((sx - r, sy - r * 1.2, sx + r, sy + r * 1.2), fill=0)
        else:
            for t0, t1 in marks["candle"]:                                             # the candle's glow
                if t0 <= t < (t1 if t1 is not None else 1e9):
                    hx_, hy_ = hand(bs, t)
                    sx, sy, sc = self.to_screen(t, hx_, hy_ - 50)
                    for r, v in ((150, int(255 * a * 0.6)), (100, int(255 * a * 0.3)), (60, 0)):
                        md.ellipse((sx - r * sc, sy - r * sc, sx + r * sc, sy + r * sc), fill=v)
            if where(t) == "living" and state_at(marks["tv"], t, "off") != "off":       # the TV's glow
                x0, y0, x1, y1 = SCREEN
                a0 = self.to_screen(t, x0 - 120, y0 - 100)
                a1 = self.to_screen(t, x1 + 120, BASE + 40)
                md.ellipse((a0[0], a0[1], a1[0], a1[1]), fill=int(255 * a * 0.3))
            off = any(t0 <= t < t1 for t0, t1 in marks["torch_off"]) or where(t) != "living"
            for t0, t1, how in marks["torch"]:                                         # the torch's beam (indoors)
                if off or not (t0 <= t < (t1 if t1 is not None else 1e9)):
                    continue
                hx_, hy_ = hand(bs, t)
                fc = 1 if bs["facing"] >= 0 else -1
                if how == "hand":
                    src, aim, half = (hx_ + 30 * fc, hy_), (hx_ + 900 * fc, hy_ - 220), 230.0
                elif how == "up":                                                      # (under his chin)
                    src, aim, half = (hx_, hy_), (hx_, hy_ - 300), 70.0
                else:                                                                  # (from its lens, on the arm)
                    src = (TORCH_REST[0] - 16.0, TORCH_REST[1] - 26.0)
                    aim, half = (LAMP_CX - 40.0, SOCKET_Y - 30.0), 230.0
                (ax, ay), (bx, by) = src, aim
                L = math.hypot(bx - ax, by - ay)
                nx, ny = -(by - ay) / L, (bx - ax) / L
                poly = [(ax + nx * 10, ay + ny * 10), (ax - nx * 10, ay - ny * 10),
                        (bx - nx * half, by - ny * half), (bx + nx * half, by + ny * half)]
                md.polygon([self.to_screen(t, px, py)[:2] for px, py in poly], fill=int(255 * a * 0.2))
            if where(t) == "home":                                                     # the street lamp
                sx, sy, sc = self.to_screen(t, LAMP_X, PERCH_Y + 45)
                for r, v in ((220, int(255 * a * 0.6)), (130, int(255 * a * 0.25))):
                    md.ellipse((sx - r * sc, sy - r * sc, sx + r * sc, sy + r * sc), fill=v)
            for t0, t1 in marks["idea_glow"]:                                          # (his light-bulb idea glows)
                if t0 <= t < t1 and bs["visible"]:
                    hx_, hy_, _ = head(bs)
                    sx, sy, sc = self.to_screen(t, hx_ + 20, hy_ - 150)
                    for r, v in ((340, int(255 * a * 0.55)), (200, int(255 * a * 0.2))):
                        md.ellipse((sx - r * sc, sy - r * sc, sx + r * sc, sy + r * sc), fill=v)
        out.paste(Image.composite(Image.new("RGB", (W, H), NIGHT), out, mask))

    def headline(self, d):
        """Close-up: the morning paper's front page."""
        W, H = T.OUT_W, T.OUT_H
        s = W / 1280.0
        d.rectangle((0, 0, W, H), fill=(60, 66, 90))
        d.rectangle((W / 2 - 420 * s, 30 * s, W / 2 + 420 * s, H - 30 * s), fill=(246, 244, 236))
        d.text((W / 2, 86 * s), "THE DAILY CHUCKLE", font=self.font_mast, fill=(34, 34, 44), anchor="mm")
        d.line([(W / 2 - 380 * s, 124 * s), (W / 2 + 380 * s, 124 * s)], fill=(34, 34, 44), width=int(4 * s))
        d.text((W / 2, 200 * s), "HOW TO CHANGE", font=self.font_head, fill=(190, 40, 40), anchor="mm")
        d.text((W / 2, 272 * s), "A LIGHT BULB", font=self.font_head, fill=(190, 40, 40), anchor="mm")
        d.text((W / 2, 336 * s), "It's easy! (page 7)", font=self.font_mid, fill=(60, 60, 70), anchor="mm")
        bx, by = W / 2 - 220 * s, 520 * s                                              # (a little drawing: a hand,
        d.ellipse((bx - 50 * s, by - 120 * s, bx + 50 * s, by - 20 * s), fill=(250, 236, 140))   # a bulb)
        d.rectangle((bx - 22 * s, by - 24 * s, bx + 22 * s, by + 10 * s), fill=(170, 172, 180))
        for k in range(5):
            y_ = 430 * s + k * 34 * s
            d.line([(W / 2 - 80 * s, y_), (W / 2 + 380 * s, y_)], fill=(170, 170, 176), width=int(6 * s))

    def overlay(self, out, t):
        self.darkness(out, t)
        for t0, t1 in marks["dazzle"]:                                                 # (the torch, right in his eye)
            if t0 <= t < t1:
                k = (t - t0) / (t1 - t0)
                out.paste(Image.blend(out, Image.new("RGB", out.size, (255, 250, 226)), 0.95 * (1 - k) ** 2))
        d = ImageDraw.Draw(out)
        if scene_loc[0] == "home":
            self.snow.draw(d, t)
        for i0, i1, kind in marks["inserts"]:
            if i0 <= t < i1:
                self.headline(d)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "The Lightbulb", (t - INTRO) / 0.5)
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
