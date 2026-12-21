"""Chuckle Street - MR. BOWLY  S01E05  "New Year, New Bowly"
Goal (first 25 s): New Year's morning. He stretches on his doorstep, a coat button pops off over his belly - and up goes
his resolution, pinned to the front door: GET FIT!
Home: the warm-ups - a toe-touch that locks him bent double; jumping jacks that send his hat to Pidge.
High street: the jog - Pidge hops past him; the bakery's smell takes him by the nose, all the way to its door.
Park (new set): the pull-up bar (Pidge pecks his hand: down he goes, into a snow drift); the skipping rope (it tangles:
a belly slide right across the frozen pond and head first into the snow bank). Home again... on the bus (Pidge
rides on the roof), on legs like jelly.
Living room (new set): a TV workout show (touch your toes: CRACK, again), then the new exercise bike, a Christmas
present with the bow still on - faster, FASTER - the pedals fly off, so does he, onto the sofa. Topper: the box of
chocolates; the poster gets "...NEXT YEAR"; Pidge, at the window, gets a chocolate too - and the last coat button
pings off at the glass. Oh well: TOOT. Happy New Year.
Attention to detail (owner's rule): doors really open and shut, every prop comes from somewhere we saw, nobody
teleports, and what is left somewhere (the popped button, the poster, the bow) stays there.
    python s01e05_new_year.py              full render -> out/s01e05/S01E05_New_Year_New_Bowly.mp4
    python s01e05_new_year.py --beats      beat sheet
    python s01e05_new_year.py --camera     framing check
    python s01e05_new_year.py --stills 9,42.5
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
OUT = ROOT / "out" / "s01e05"
NAME = "S01E05_New_Year_New_Bowly"

BASE = S.BASE
# ---- home
LAMP_X, PERCH_Y = float(S.LAMP_X), float(S.PERCH_Y)
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")
GATE_X = float(S.GATE_X)
STAND_X = HOME_DOOR.cx + 120.0                  # where he stands on his path to warm up (400)
# ---- high street
POLE_X, SIGN_TOP = 1227.0, 330.0                # the bus stop sign (a perch)
BAKERY_DOOR = S.HS["bakery_door"]               # (1350, 362, 1446, BASE - 4)
SNIFF_X = 1395.0                                # his nose against the bakery door's glass
# ---- park
BAR0, BAR1 = S.PARK["bar"]
BAR_Y = float(S.PARK["bar_y"])
BAR_X = (BAR0 + BAR1) / 2.0                     # 520
HANG_Y = BAR_Y + 285.0                          # his feet, hanging from the bar (45 px above the snow)
DRIFT = (BAR_X - 100.0, BAR_X + 100.0)          # the deep snow drift right under the bar
POND0, POND1 = S.PARK["pond"]
BANK_X = float(S.PARK["bank"])
# ---- living room
LIVING_DOOR = S.Door(*S.LIVING["door"], wall=S.WALL)
SEAT_Y = float(S.LIVING["seat_y"])
SOFA0, SOFA1 = S.LIVING["sofa"]
TABLE0, TABLE1 = S.LIVING["table"]
SCREEN = S.LIVING["screen"]
WALL_POSTER = (232.0, 338.0, 352.0, 440.0)      # where he pins the poster in the living room
CX, CY = 1110.0, BASE - 70.0                    # the exercise bike's pedal crank
ON_BIKE = (CX - 52.0, CY + 22.0)                # where his feet anchor sits when he's in the saddle
SNOWY = (247, 249, 253)
CREAM = (255, 250, 242)
RED = (214, 48, 52)
SWEAT = (150, 200, 240)
CHOC = (96, 58, 40)


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ props for this episode
def _poster(p, x, y, fc, t):
    """The resolution, a sheet of paper in his hand."""
    p.rect((x - 24, y - 34, x + 24, y + 28), (252, 250, 240), r=3, w=0)
    for k, wdt in enumerate((30, 36, 22)):
        p.rect((x - wdt / 2, y - 22 + 14 * k, x + wdt / 2, y - 17 + 14 * k), RED if k == 1 else (90, 90, 100), r=2,
               w=0)


def _band(p, x, y, fc, t):
    p.ell((x - 16, y - 8, x + 16, y + 8), (222, 58, 58), w=0)
    p.ell((x - 9, y - 4, x + 9, y + 4), (250, 236, 236), w=0)


def _coil(p, x, y, fc, t):
    """A rolled-up skipping rope with its two wooden handles."""
    p.ell((x - 16, y - 16, x + 16, y + 16), (196, 60, 60), w=0)
    p.ell((x - 9, y - 9, x + 9, y + 9), (236, 220, 200), w=0)
    for dx in (-18, 18):
        p.rect((x + dx - 4, y + 10, x + dx + 4, y + 30), (170, 120, 70), r=3, w=0)


def _remote(p, x, y, fc, t):
    p.rect((x - 9, y - 26, x + 9, y + 20), (40, 40, 48), r=4, w=0)
    p.ell((x - 4, y - 20, x + 4, y - 12), RED, w=0)
    for k in range(3):
        p.rect((x - 5, y - 6 + 8 * k, x + 5, y - 2 + 8 * k), (150, 150, 160), r=1, w=0)


def _choc(p, x, y, fc, t):
    p.ell((x - 10, y - 10, x + 10, y + 10), CHOC, w=0)
    p.ell((x - 5, y - 6, x + 3, y), (150, 100, 70), w=0)          # (a shine)


def _chocbox(p, x, y, fc, t):
    """The Christmas box of chocolates (red, with a gold ribbon)."""
    p.rect((x - 34, y - 16, x + 34, y + 14), (190, 40, 60), r=5, w=0)
    p.rect((x - 4, y - 16, x + 4, y + 14), (250, 200, 60), r=0, w=0)
    p.ell((x - 10, y - 26, x + 10, y - 14), (250, 200, 60), w=0)


def _pen(p, x, y, fc, t):
    p.line([(x - 12 * fc, y + 12), (x + 14 * fc, y - 16)], w=6, fill=(50, 90, 200))
    p.line([(x + 12 * fc, y - 14), (x + 17 * fc, y - 19)], w=3, fill=(30, 30, 40))


def _bow(p, x, y, fc, t):
    """A big red gift bow."""
    p.poly([(x, y), (x - 26, y - 18), (x - 26, y + 14)], (220, 40, 50), w=0)
    p.poly([(x, y), (x + 26, y - 18), (x + 26, y + 14)], (220, 40, 50), w=0)
    p.ell((x - 8, y - 8, x + 8, y + 8), (190, 30, 40), w=0)
    p.line([(x - 4, y + 6), (x - 14, y + 30)], w=5, fill=(220, 40, 50))
    p.line([(x + 4, y + 6), (x + 14, y + 30)], w=5, fill=(220, 40, 50))


def _button(p, x, y, fc, t):
    p.ell((x - 6, y - 6, x + 6, y + 6), R.BOWLY_COLORS["button"], w=0)


def _bowler(p, x, y, fc, t):
    R._hat(p, x, y, R.BOWLY_COLORS)


def _pedal(p, x, y, fc, t):
    p.line([(x - 16, y), (x + 16, y)], w=6, fill=(70, 74, 90))
    p.rect((x + 10, y - 6, x + 26, y + 6), (40, 40, 48), r=2, w=0)


def _blower(p, x, y, fc, t):
    """A party blower (rolled up): its mouthpiece at his lips."""
    p.rect((x - 4 + 6 * fc, y - 6, x + 14 * fc, y + 4), (250, 200, 60), r=2, w=0)
    p.ell((x + 12 * fc - 9, y - 10, x + 12 * fc + 9, y + 8), (66, 130, 200), w=0)


for _name, _fn in (("poster", _poster), ("band", _band), ("coil", _coil), ("remote", _remote), ("choc", _choc),
                   ("chocbox", _chocbox), ("pen", _pen), ("bow", _bow), ("button", _button), ("bowler", _bowler),
                   ("pedal", _pedal), ("blower", _blower)):
    R.PROPS[_name] = _fn

# ------------------------------------------------------------------ cast
ep = Episode("NEW YEAR, NEW BOWLY")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=HOME_DOOR.cx, y=float(BASE), visible=0)
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=LAMP_X, y=PERCH_Y, facing=-1, visible=1)
pidge.face(lid_l=0.95)                          # (asleep on the lamp, until the party blower)
biscuit = ep.actor("biscuit", R.draw_biscuit, R.BISCUIT_DEFAULT, x=1880.0, y=float(BASE), visible=0, length=260.0)
scene_loc = ["home"]

silences, waltzes, galops = [], [], []
beats = {}
marks = dict(loc=[], inserts=[], sprays=[], flyers=[], think=(0, 0), button=None, poster_door=None, pidge_hat=None,
             blow=[], rope_ground=None, choc_board=False, button_picked=None,
             smell=None, sunk=None, hole=None, banked=None, poster_wall=None, edited=None, tv=[(0.0, "off")],
             bow=None, smoke=None, shake=None, pedals_off=None, box_taken=None, window_pidge=None, jitter=[])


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


def sweat(t, s, n=6, seed=3):
    """Drops of sweat flying off his head."""
    hx, hy, _ = head(s)
    spray(t, 0.7, hx, hy - 30, (-160, 160), (-260, -120), n=n, size=6, seed=seed, grav=700.0, col=SWEAT)


def fly(t0, dur, p0, p1, prop, h=-120.0, spin=0.0):
    """Something thrown / falling / flying off: drawn in FRONT of the characters while it's in the air."""
    marks["flyers"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, spin, prop, where(t0)))
    return t0 + dur


def tv(t, mode):
    marks["tv"].append((t, mode))


def tv_at(t):
    m = "off"
    for tt, mm in marks["tv"]:
        if t >= tt:
            m = mm
    return m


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


# ------------------------------------------------------------------ movement helpers
def hold_walk(a, x, speed=110.0, arms=None, rate=12.0):
    a.walk(x, speed=speed, arms=arms or "swing", rate=rate)
    if arms:
        a.set(arms=arms)
    return a


def jog(a, x, speed=165.0, rate=17.0):
    """Jogging: quicker steps, fists pumping (the headband does the rest)."""
    return a.walk(x, speed=speed, arms="jog", rate=rate)


def backpedal(a, to_x, speed=100.0, rate=12.0, **extra):
    x0 = a.st["x"]
    dur = max(0.3, abs(to_x - x0) / speed)
    k = 0
    while k * STEP * 12 / rate < dur:
        a.steps.append(a.t + k * STEP * 12 / rate)
        k += 1
    a.pose(dur, "linear", x=to_x, legs="walk", phase=a.st["phase"] - rate * dur, **extra)
    return a.set(legs="stand", phase=0.0)


def jelly_walk(a, to_x, speed=75.0, rate=7.0, wob=2.6, lean=7.0):
    """Legs like jelly (after the workout): a slow walk with the whole body wobbling side to side."""
    x0 = a.st["x"]
    dur = max(0.3, abs(to_x - x0) / speed)
    fc = 1 if to_x >= x0 else -1
    k = 0
    while k * STEP * 12 / rate < dur:
        a.steps.append(a.t + k * STEP * 12 / rate)
        k += 1

    def fn(st0, u, t):
        w_ = math.sin(2 * math.pi * wob * u * dur)
        return dict(st0, x=x0 + (to_x - x0) * u, legs="walk", arms="down", facing=fc,
                    phase=st0["phase"] + rate * u * dur, lean=lean * w_, sy=1.0 - 0.035 * abs(w_))
    return a._add(dur, fn, lambda st0: dict(st0, x=to_x, legs="stand", arms="down", facing=fc, phase=0.0,
                                             lean=0.0, sy=1.0))


def pant(a, n=3):
    """Out of breath: the coat heaves."""
    for _ in range(n):
        ep.cue(a.t, C.sniff(), 0.18)
        a.pose(0.22, sy=1.04).pose(0.22, sy=0.98)
    return a.pose(0.15, sy=1.0)


def hop(b, dx, dur=0.32, h=-26.0):
    """Pidge on foot: one little hop."""
    s = b.st
    b.set(facing=1 if dx >= 0 else -1)
    return b.arc(dur, s["x"] + dx, s["y"], h)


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


def hand(s, t=0.0):
    fc = 1 if s["facing"] >= 0 else -1
    sw = 13 * math.sin(s["phase"]) if s["legs"] == "walk" else 0
    hx, hy = R._bowly_arm(s["arms"], 1, fc, sw, t, s["arm_phase"])
    x, y, _ = bowly_point(s, hx, hy)
    return x, y


def mouth(s):
    x, y, _ = bowly_point(s, 30, -232)
    return x, y


def pidge_head(s):
    fc = 1 if s["facing"] >= 0 else -1
    return s["x"] + 27 * fc, s["y"] - 59 * s["sy"]


# ================================================================== ACT 1 - HOME: the button, the poster, warm-ups
INTRO, TITLE_END = 3.4, 6.6
loc(0.0, "home")
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
wide(0.0)

OPEN = 7.2
wide(OPEN - 0.8, cut=False, cx=520.0, zoom=1.3, ease_s=0.9)
A.come_out(ep, bowly, HOME_DOOR, t=OPEN)                       # New Year's morning: out of his front door
bowly.face(**A.CONTENT).wait(0.3)
hold_walk(bowly, STAND_X, speed=80)
A.from_pocket(ep, bowly, "blower", arms="sip")                 # a party blower, left over from last night...
TOOT = bowly.t + 0.05                                          # TOOT!
marks["blow"].append((TOOT, TOOT + 0.4))
ep.cue(TOOT, C.honk(), 0.45)
bowly.pose(0.2, sy=1.04).pose(0.25, sy=1.0)
react(TOOT + 0.15, pidge, 1.2, zoom=1.8, back=lambda tt: wide(tt, cut=True, cx=520.0, zoom=1.3))
later(pidge, TOOT + 0.35).face(lid_l=0.0)                       # (Pidge, asleep on the lamp, jumps out of its feathers)
ep.cue(pidge.t, C.squeak(), 0.35)
pidge.arc(0.5, LAMP_X, PERCH_Y, -70).set(facing=-1)
A.into_pocket(ep, bowly)
bowly.face(**F(A.SHEEPISH, lx=6, ly=-4)).wait(0.5)
bowly.face(**F(A.BLISS, smile=0.7))                            # a big, happy, morning stretch...
ep.cue(bowly.t, C.slide_whistle(400, 900, 0.7, vibrato=False), 0.25)
bowly.pose(0.7, "out", arms="up", sy=1.07)
POP = beats["the button pops"] = bowly.t + 0.25
bowly.wait(0.25).set(buttons=2)                                # ...PING: the middle button of his coat pops off
ep.cue(POP, "pop-2.wav", 0.6)
ep.cue(POP, C.boing(0.35, 520), 0.35)
s_pop = bowly.state_at(POP)
bx0, by0, _ = bowly_point(s_pop, 6, -120)
BUTTON_X = STAND_X + 300.0
fly(POP, 0.9, (bx0, by0), (BUTTON_X, BASE - 6), "button", h=-160, spin=540)
marks["button"] = (POP + 0.9, BUTTON_X)                        # (it stays on the path, where it landed)
ep.cue(POP + 0.9, "coin-drop.wav", 0.35)
bowly.pose(0.25, arms="down", sy=1.0).face(**F(A.ALARM, ly=8, lx=2)).wait(0.9)   # ...he looks down. At his belly.
ep.cue(bowly.t - 0.5, C.sad_trombone(), 0.3)
react(bowly.t - 0.9, bowly, 1.6, zoom=1.9, dy=-150.0)
bowly.pose(0.3, sy=0.96).face(**F(A.SHEEPISH, ly=6)).wait(0.6)
bowly.set(idea=1).face(**A.DETERMINED)                          # ...right. That's IT.
ep.cue(bowly.t, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
bowly.wait(0.7).set(idea=0)
A.go_in(ep, bowly, HOME_DOOR, speed=140)                       # back in...
INSIDE = beats["indoors: writing it down"] = bowly.t
wide(INSIDE + 0.1, cx=520.0, zoom=1.3)
for k, snd in enumerate(("paper-rip.wav", "pencil-write.wav", "pencil-write.wav")):
    ep.cue(INSIDE + 0.3 + 0.7 * k, snd, 0.35)                  # (paper... scribble, scribble)
later(pidge, INSIDE + 0.4)
A.pidge_fly(ep, pidge, BUTTON_X + 60.0, float(BASE), 0.9, -70)    # (Pidge hops down to look at the button)
pidge.set(facing=-1)
A.pidge_peck(ep, pidge, 1)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.9, -60)
pidge.set(facing=-1)
A.come_out(ep, bowly, HOME_DOOR, t=max(INSIDE + 1.9, pidge.t - 1.2), prop="poster", arms="hold")
bowly.set(facing=-1).pose(0.25, arms="reach")                  # he pins it to his front door: one, two
for k in range(2):
    ep.cue(bowly.t + 0.08, "stamp-thud.wav", 0.4)
    bowly.pose(0.12, x=bowly.st["x"] - 6).pose(0.12, x=bowly.st["x"] + 6)
PINNED = beats["the resolution: GET FIT!"] = bowly.t
bowly.set(prop="", arms="down")
marks["poster_door"] = (PINNED, None)
marks["inserts"].append((PINNED + 0.3, PINNED + 3.1, "poster"))  # CUT: the poster, close up
ep.cue(PINNED + 0.3, "bell-ding.wav", 0.45)
ep.cue(PINNED + 0.5, C.ta_da(), 0.3)
bowly.wait(2.9)
follow(bowly.t, cut=True, zoom=1.4)
bowly.set(facing=1).face(**A.DETERMINED)
A.from_pocket(ep, bowly, "band", arms="tip")                    # the sweatband, out of his pocket...
bowly.wait(0.2).set(prop="", headband=1)                        # ...on (under the bowler)
ep.cue(bowly.t, C.zip_up(0.2), 0.3)
bowly.pose(0.25, arms="down")
hold_walk(bowly, STAND_X, speed=90)
A.smug_to_camera(ep, bowly, 1.0)

# ---- warm-up 1: the toe touch
TOES = beats["warm-up: touch your toes"] = bowly.t
waltzes.append((TOES, TOES + 6.0))
bowly.face(**F(A.BLISS, smile=0.5))
bowly.pose(1.0, "inout", bend=55.0, arms="pick")               # down... (graceful)
bowly.pose(0.5, "inout", bend=40.0).pose(0.8, "inout", bend=72.0)  # ...a little more...
CRACK = beats["CRACK"] = bowly.t
ep.cue(CRACK, C.clank(), 0.6)
ep.cue(CRACK, C.record_scratch(), 0.35)
silences.append((CRACK, CRACK + 3.0))
bowly.face(**F(A.ALARM, eye=1.3)).wait(0.6)                     # ...and stuck. Bent double.
for k in range(3):                                              # he tries to straighten: nothing doing
    ep.cue(bowly.t, C.creak(0.3), 0.3)
    bowly.pose(0.18, bend=66.0).pose(0.18, bend=72.0)
pidge_laughs(bowly.t, 1.7)
bowly.wait(1.7)
bowly.face(**F(A.ANNOYED, ly=6))
backpedal(bowly, LAMP_X - 40.0 - 120.0, speed=70, bend=72.0)    # shuffling backwards, bent double, towards the lamp
bowly.walk(LAMP_X - 92.0, speed=60, arms="pick", bend=72.0)
BUMP = beats["the lamppost: BOING"] = bowly.t                   # ...his bottom meets the lamppost
ep.cue(BUMP, C.boing(0.45, 300), 0.6)
ep.cue(BUMP, "impact-wood-light.wav", 0.4)
bowly.pose(0.25, "back", bend=-8.0, arms="up", sy=1.08).pose(0.2, bend=0.0, arms="down", sy=1.0)  # ...SPRING!
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.6)                   # oh. That's better.
A.smug_to_camera(ep, bowly, 0.8)

# ---- warm-up 2: jumping jacks (the hat)
hold_walk(bowly, STAND_X + 280.0, speed=110)
JACKS = beats["warm-up: jumping jacks"] = bowly.t
follow(JACKS, cut=False, zoom=1.25)
bowly.face(**A.DETERMINED)
for k in range(3):
    ep.cue(bowly.t, C.boing(0.2, 380 + 60 * k), 0.35)
    bowly.pose(0.16, "out", lift=46, legs="splits", splay=0.55, arms="up")
    if k == 2:                                                  # the third one: the hat keeps going
        HAT_OFF = bowly.t
        s_hat = bowly.state_at(HAT_OFF)
        hx_, hy_, _ = head(s_hat)
        bowly.set(hat="none")
        px_, py_ = pidge_head(pidge.state_at(HAT_OFF + 0.9))
        fly(HAT_OFF, 0.9, (hx_, hy_ - 50), (px_, py_ - 11), "bowler", h=-200, spin=360)
        ep.cue(HAT_OFF, C.slide_whistle(600, 1500, 0.9, vibrato=False), 0.35)
        marks["pidge_hat"] = [HAT_OFF + 0.9, None]
    bowly.pose(0.16, "in", lift=0, legs="stand", splay=0.0, arms="down")
    ep.cue(bowly.t, "dry-thud.wav", 0.25)
bowly.wait(0.2).set(arms="down")
later(pidge, HAT_OFF + 0.9)
ep.cue(HAT_OFF + 0.9, C.boop(500, 300, 0.1), 0.4)
bowly.face(**F(A.ALARM, ly=-8)).wait(0.5)                       # hey...?
react(bowly.t, pidge, 2.4, zoom=1.8)                            # Pidge, in a bowler hat, struts on the lamp
pidge.wait(0.4)
for k in range(3):
    hop(pidge, 18 if k % 2 == 0 else -18, 0.3, -14)
    ep.cue(pidge.t, C.xylo(C.hz("E6" if k % 2 == 0 else "G6"), 0.12), 0.3)
pidge.set(facing=-1)
A.pidge_coo(ep, pidge, 0.8)
bowly.wait(2.4).face(**F(A.ANNOYED, ly=-8, lx=4)).wait(0.6)      # (a look)
FLICK = later(pidge, bowly.t).t                                  # ...fine. Pidge flicks it back
pidge.pose(0.15, "in", peck=0.8).pose(0.12, "out", peck=0.0)
marks["pidge_hat"][1] = FLICK + 0.15
s_back = bowly.state_at(FLICK + 1.0)
hx2, hy2, _ = head(s_back)
px2, py2 = pidge_head(pidge.state_at(FLICK))
fly(FLICK + 0.15, 0.85, (px2, py2 - 11), (hx2, hy2 - 50), "bowler", h=-160, spin=-360)
ep.cue(FLICK + 0.15, C.slide_whistle(1400, 600, 0.85, vibrato=False), 0.3)
later(bowly, FLICK + 1.0).set(hat="on")                         # ...plop. Back on his head.
ep.cue(FLICK + 1.0, C.boop(400, 600, 0.08), 0.4)
bowly.face(**F(A.SMUG)).wait(0.6)
A.tip_hat(ep, bowly)

# ---- warm-up 3: running on the spot (Pidge copies him, up on the lamp)
SPOT = beats["running on the spot"] = bowly.t
wide(SPOT, cut=False, cx=1050.0, zoom=1.15, ease_s=0.6)         # (both in shot: him on his path, Pidge on the lamp)
bowly.face(**A.DETERMINED)
bowly.set(legs="walk", arms="jog")
for k in range(12):
    ep.cue(bowly.t + 0.13, "tap.wav", 0.25)
    bowly.pose(0.26, "linear", phase=bowly.st["phase"] + math.pi)
bowly.set(legs="stand", arms="down", phase=0.0)
later(pidge, SPOT + 0.8)
for k in range(8):                                             # (Pidge, on the lamp: hop, hop, hop... copying him)
    hop(pidge, -0.01, 0.3, -16)                                # (on the spot, still facing him)
    ep.cue(pidge.t, C.boop(800, 1000, 0.04), 0.15)
pidge.set(facing=-1)
bowly.face(**F(A.ANNOYED, ly=-8, lx=4)).wait(0.4)               # (a look)
later(pidge, bowly.t - 0.2)
A.pidge_coo(ep, pidge, 0.6)
bowly.wait(0.7)

# ---- off for a run
RUN = beats["off for a run"] = bowly.t
galops.append((RUN, RUN + 9.0))
bowly.face(**A.DETERMINED)
follow(RUN, cut=False, zoom=1.2, ease_s=0.8)
jog(bowly, 1720.0, speed=170)                                   # out through the gate and away down the road
later(pidge, bowly.t - 2.2)
A.pidge_fly(ep, pidge, 1800.0, 160.0, 1.4, -60)                 # (and Pidge, of course, comes too)
pidge.set(visible=0)
LEAVE_HOME = bowly.t

# ================================================================== ACT 2 - THE HIGH STREET: the jog, the bakery
STREET = beats["the high street"] = LEAVE_HOME + 0.2
loc(STREET, "street")
wide(STREET, cx=800.0, zoom=1.0)
later(bowly, STREET).set(x=-120.0, facing=1)
later(pidge, STREET + 0.3).set(visible=1, x=-80.0, y=140.0)
A.pidge_fly(ep, pidge, POLE_X, SIGN_TOP, 2.0, -50)              # Pidge overtakes him in the air, lands on the bus stop
pidge.set(facing=-1)
jog(bowly, 230.0, speed=140, rate=15)                           # he comes jogging along, puffing...
marks["choc_board"] = True
TEMPT = beats["temptation #1: chocolates, half price"] = bowly.t   # ...past the newsagent's board
follow(TEMPT - 0.6, cut=False, zoom=1.45, cy=440.0, dx=60.0)
ep.cue(TEMPT, C.xylo_run(["E6", "G6", "C7"], step=0.1), 0.3)
bowly.face(**F(A.BLISS, smile=0.8, lx=6, ly=2)).wait(1.1)      # CHOCOLATES. HALF PRICE.
bowly.pose(0.35, arms="reach").wait(0.3)                        # (a hand reaches out, all by itself...)
bowly.face(**A.DETERMINED).pose(0.2, arms="down")               # ...NO.
for k in range(3):                                              # (shaking it off)
    bowly.pose(0.1, sx=0.93).pose(0.1, sx=1.0)
A.smug_to_camera(ep, bowly, 0.7)
follow(bowly.t, cut=False, zoom=1.25)
jog(bowly, 420.0, speed=140, rate=15)
bowly.face(**F(A.CONTENT, lx=-8, ly=2)).wait(0.3)               # ...(one more look?)
backpedal(bowly, 240.0, speed=150, rate=15, arms="jog")         # ...jogging BACKWARDS, back to the board
bowly.set(arms="down").face(**F(A.BLISS, smile=0.9, lx=6, ly=2)).wait(0.8)    # ...ahh. Half price.
ep.cue(bowly.t - 0.7, C.xylo_run(["E6", "G6", "C7"], step=0.1), 0.25)
bowly.face(**A.DETERMINED)
for k in range(2):                                              # NO. (a firm shake of the head)
    bowly.pose(0.1, sx=0.93).pose(0.1, sx=1.0)
jog(bowly, 420.0, speed=150, rate=16)
s_ = bowly.state_at(bowly.t)
sweat(bowly.t, s_, seed=4)
jog(bowly, 760.0, speed=130, rate=15)
OVERTAKE = beats["Pidge, on foot, overtakes him"] = later(pidge, bowly.t - 1.4).t
pidge.arc(0.8, 640.0, float(BASE), -60).set(facing=1)           # ...Pidge hops down onto the pavement...
for k in range(9):                                              # ...and HOPS past him, easily
    hop(pidge, 70.0, 0.3, -22)
    ep.cue(pidge.t, C.boop(800, 1000, 0.04), 0.15)
later(bowly, OVERTAKE + 1.0).face(**F(A.ANNOYED, lx=6))
jog(bowly, 1060.0, speed=230, rate=22)                          # he speeds up... (he can't let THAT happen)
ep.cue(bowly.t - 1.2, C.slide_whistle(500, 1200, 1.0), 0.25)
s_ = bowly.state_at(bowly.t)
sweat(bowly.t, s_, n=9, seed=5)
later(pidge, bowly.t - 0.6)
A.pidge_fly(ep, pidge, POLE_X, SIGN_TOP, 0.9, -40)              # (Pidge, bored, back up to the sign)
pidge.set(facing=-1)
bowly.pose(0.3, "out", x=1110.0, arms="down").set(legs="stand")
pant(bowly, 3)
bowly.face(**F(A.SMUG, lx=-4)).wait(0.5)                        # (ha. Beat that, bird.)

# ---- the bakery's smell
SMELL = beats["the smell from the bakery"] = bowly.t
marks["smell"] = (SMELL, None)
ep.cue(SMELL, C.xylo_run(["G5", "B5", "D6", "G6"], step=0.12), 0.3)
ep.cue(SMELL + 0.6, C.sniff(), 0.4)
waltzes.append((SMELL, SMELL + 7.5))
bowly.face(**F(A.CONTENT, lx=8, ly=-2)).wait(0.6)               # ...sniff... what's that?
bowly.face(**F(A.BLISS, smile=0.9)).pose(0.4, sy=1.05)          # ...oh.
bowly.walk(SNIFF_X - 40.0, speed=45, arms="down", rate=6)       # the smell leads him by the nose, slowly, dreamily...
bowly.pose(0.4, "out", lean=10.0, sx=0.94)                      # ...nose to the glass of the bakery door
ep.cue(bowly.t, C.squeak(), 0.4)
SQUISH = beats["nose to the bakery door"] = bowly.t
follow(SQUISH - 0.4, cut=True, zoom=1.7, cy=420.0, dx=0.0)
bowly.wait(1.2)
pidge_laughs(bowly.t, 1.5, back=lambda tt: follow(tt, cut=True, zoom=1.7, cy=420.0, dx=0.0))
bowly.wait(1.5)
THINK = bowly.t                                                 # ...and then he remembers: the poster
marks["think"] = (THINK + 0.1, THINK + 2.5)
ep.cue(THINK + 0.1, "pop-1.wav", 0.35)
bowly.face(**F(A.ALARM, ly=-6)).wait(2.4)
ep.cue(bowly.t, "pop-2.wav", 0.35)
bowly.face(**A.DETERMINED)
TUG = beats["the tug of war"] = bowly.t
for k in range(3):                                              # he pulls away... the smell pulls him back
    ep.cue(bowly.t, C.boing(0.22, 260 + 40 * k), 0.3)
    bowly.pose(0.3, "out", lean=-14.0, sx=1.0).pose(0.25, "in", lean=6.0)
bowly.pose(0.2, "out", lean=-18.0)
SNAP = bowly.t
ep.cue(SNAP, C.boing(0.4, 200), 0.6)                            # ...SNAP: free!
marks["smell"] = (SMELL, SNAP)
bowly.pose(0.2, "back", lean=0.0)
follow(SNAP + 0.2, cut=True, zoom=1.25)
galops.append((SNAP, SNAP + 6.0))
jog(bowly, 1760.0, speed=230, rate=22)                          # ...and away, as fast as he can
later(pidge, bowly.t - 1.4)
A.pidge_fly(ep, pidge, 1800.0, 120.0, 1.2, -60)
pidge.set(visible=0)
LEAVE_STREET = bowly.t

# ================================================================== ACT 3 - THE PARK: the pull-up bar, the rope
PARK_T = beats["Chuckle Park"] = LEAVE_STREET + 0.2
loc(PARK_T, "park")
wide(PARK_T, cx=760.0, zoom=1.0)
later(bowly, PARK_T).set(x=-120.0, facing=1)
jog(bowly, 260.0, speed=110, rate=13)                           # in he jogs... slower now
bowly.pose(0.3, "out", bend=28.0, arms="hips")                  # hands on hips, bent, puffing
s_ = bowly.state_at(bowly.t)
sweat(bowly.t, s_, n=8, seed=6)
pant(bowly, 4)
bowly.pose(0.3, bend=0.0, arms="down")
BENCH_BACK = ((S.PARK["bench"][0] + S.PARK["bench"][1]) / 2.0 + 40.0, float(BASE - 150))
later(pidge, PARK_T + 2.0).set(visible=1, x=1700.0, y=120.0)
A.pidge_fly(ep, pidge, BENCH_BACK[0], BENCH_BACK[1], 2.4, -40)  # (Pidge drops in, on the back of the bench)
pidge.set(facing=1)

# ---- the bench (frozen to the ground)
LIFT = beats["lifting the bench"] = bowly.t
bowly.face(**A.SMUG).set(facing=-1)
backpedal(bowly, 360.0, speed=80)                               # (a step back, to the end of the bench)
A.pick_up(ep, bowly)                                            # he grips the bench...
bowly.face(**F(A.DETERMINED, eye=1.3, smile=-0.5))
for k in range(3):                                              # ...and HEAVES. Nothing. (frozen solid)
    ep.cue(bowly.t, C.creak(0.4), 0.35)
    bowly.pose(0.35, "inout", bend=40.0, sy=0.97).pose(0.3, "inout", bend=50.0, sy=1.0)
later(pidge, bowly.t - 0.4)
A.pidge_peck(ep, pidge, 2)                                      # (Pidge, sitting on it, has a little snack)
bowly.face(**F(A.ANNOYED, ly=-6, lx=-4)).wait(0.6)
A.straighten(ep, bowly)
bowly.set(facing=1)
A.deadpan(ep, bowly, 0.9)

# ---- sit-ups
SITUPS = beats["sit-ups"] = bowly.t
follow(SITUPS, cut=False, zoom=1.4, cy=470.0, dx=40.0)
bowly.face(**A.DETERMINED)
bowly.pose(0.4, "out", legs="sit")                              # down he sits, on the path...
bowly.pose(0.5, "inout", bend=-82.0, arms="up")                 # ...and lies back, hands behind his head
for k in range(2):                                              # sit-up! ...sit-up (slower)
    ep.cue(bowly.t, C.boing(0.25, 300 + 50 * k), 0.3)
    bowly.pose(0.5 + 0.3 * k, "out", bend=-8.0).pose(0.45, "in", bend=-82.0)
    ep.cue(bowly.t, "dry-thud.wav", 0.2)
lying = bowly.state_at(bowly.t)
TUM = bowly_point(lying, 40, -150)                              # the top of his tummy, lying down
later(pidge, bowly.t - 0.2)
pidge.arc(0.6, TUM[0], TUM[1], -60).set(facing=-1)              # ...Pidge hops onto his tummy
ep.cue(pidge.t, C.boop(500, 380, 0.08), 0.35)
later(bowly, pidge.t + 0.2).face(**F(A.DETERMINED, eye=1.25, smile=-0.4))
for k in range(2):                                              # the third sit-up: nothing doing
    ep.cue(bowly.t, C.creak(0.4), 0.3)
    bowly.pose(0.4, bend=-72.0).pose(0.3, bend=-82.0)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6))
for k in range(3):                                              # he just breathes... and Pidge rides it
    ep.cue(bowly.t, C.sniff(1), 0.2)
    bowly.pose(0.3, sy=1.05).pose(0.3, sy=1.0)
    later(pidge, bowly.t - 0.6).pose(0.3, y=TUM[1] - 8.0).pose(0.3, y=TUM[1])
pidge.set(facing=1)
A.pidge_coo(ep, pidge, 0.6)
later(pidge, bowly.t + 0.3)
A.pidge_fly(ep, pidge, float(BAR1), BAR_Y - 22.0, 1.4, -60)     # (off to the bar's snowy top, by its post)
pidge.set(facing=-1)
later(bowly, pidge.t - 1.0).pose(0.45, "out", bend=0.0, arms="down")   # he sits up (bird gone)
A.stand_up(ep, bowly)
bowly.face(**F(A.CONTENT, lx=6, ly=-6)).wait(0.6)               # ...a pull-up bar. Easy.
follow(bowly.t, cut=False, zoom=1.3, cy=400.0)
hold_walk(bowly, BAR_X, speed=90)
bowly.face(**F(A.DETERMINED, ly=-8)).wait(0.4)
for k in range(2):                                              # boing... just short. Boing... just short.
    ep.cue(bowly.t, C.boing(0.25, 340 + 40 * k), 0.35)
    bowly.pose(0.22, "out", lift=30, arms="up").pose(0.22, "in", lift=0)
    bowly.face(**F(A.ANNOYED, ly=-8)).wait(0.35).pose(0.15, arms="down")
bowly.face(**F(A.DETERMINED, ly=-8)).wait(0.2)
ep.cue(bowly.t, C.boing(0.3, 420), 0.4)
bowly.arc(0.35, BAR_X, HANG_Y, -30, arms="up")                  # up he jumps... and hangs (feet off the snow)
HANG = beats["the pull-up bar"] = bowly.t
ep.cue(HANG, "impact-soft-2.wav", 0.4)
bowly.set(shadow=1)
for k in range(3):                                              # heave... (he rises a little) ...and sinks back
    ep.cue(bowly.t, C.creak(0.5), 0.3)
    bowly.face(**F(A.DETERMINED, eye=1.25, smile=-0.4)).pose(0.6, "inout", y=HANG_Y - 10 - 8 * k, sy=0.97)
    bowly.pose(0.4, "inout", y=HANG_Y, sy=1.0)
bowly.face(**F(A.ALARM, eye=1.2))                               # legs running in the air (nothing doing)
ep.cue(bowly.t, C.slide_whistle(400, 700, 1.0), 0.25)
bowly.pose(1.2, "linear", legs="walk", phase=bowly.st["phase"] + 40).set(legs="stand", phase=0.0)
later(pidge, bowly.t)
pidge.arc(0.9, BAR_X - 120.0, BAR_Y - 22.0, -40).set(facing=1)  # Pidge hops along the bar, to his BACK hand...
PECK = beats["peck"] = pidge.t
A.pidge_peck(ep, pidge, 2)
later(bowly, PECK + 0.2).face(**F(A.ALARM, eye=1.35))
ep.cue(PECK + 0.3, C.yip(), 0.4)
bowly.pose(0.15, arms="tip", x=BAR_X + 13.0, y=HANG_Y + 10.0)    # ...OW: that hand off; he hangs by the front one
for k in range(2):
    bowly.pose(0.3, "inout", rot=10.0).pose(0.3, "inout", rot=-10.0)
later(pidge, bowly.t - 0.3)
pidge.arc(0.6, BAR_X + 120.0, BAR_Y - 22.0, -40).set(facing=-1)  # ...over to the other hand
A.pidge_peck(ep, pidge, 1)
DROP = beats["into the snow drift"] = later(bowly, pidge.t).t    # ...and the other hand: DOWN he goes
ep.cue(DROP, C.slide_whistle(1200, 400, 0.4, vibrato=False), 0.35)
bowly.pose(0.1, rot=0.0, arms="up", x=BAR_X).pose(0.35, "in", y=BASE + 120.0)   # straight into the drift
SPLOOF = bowly.t
marks["sunk"] = [SPLOOF - 0.05, None]
ep.cue(SPLOOF, C.thwump(), 0.7)
ep.cue(SPLOOF, C.poof(), 0.4)
ep.shake(SPLOOF, 8, 0.3)
spray(SPLOOF, 0.9, BAR_X, BASE - 40, (-260, 260), (-420, -160), n=22, size=11, seed=7)
silences.append((SPLOOF - 0.3, SPLOOF + 3.6))
bowly.set(stars=1).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.6)   # waist deep (and dizzy)
pidge_laughs(bowly.t - 0.8, 1.8)
bowly.wait(1.4).set(stars=0)
for k in range(3):                                              # he wriggles out of the snow
    ep.cue(bowly.t, C.crunch(1), 0.3)
    bowly.pose(0.25, "out", y=bowly.st["y"] - 40.0, rot=8.0 * (1 if k % 2 == 0 else -1))
bowly.pose(0.25, "out", y=float(BASE), rot=0.0, arms="down")
marks["sunk"][1] = bowly.t
marks["hole"] = bowly.t                                          # (the hole he left stays in the drift)
bowly.walk(BAR_X + 200.0, speed=90).face(**F(A.ANNOYED, ly=-6, lx=-4)).wait(0.6)   # out, and a glare at the bird
spray(bowly.t, 0.6, bowly.st["x"], BASE - 150, (-120, 120), (-160, -60), n=10, size=7, seed=8)   # (shakes off snow)
ep.cue(bowly.t, "paper-shuffle.wav", 0.2)
bowly.pose(0.15, sx=1.04).pose(0.15, sx=0.96).pose(0.15, sx=1.0)

# ---- the skipping rope
ROPE = beats["the skipping rope"] = bowly.t
bowly.face(**A.SMUG)
A.from_pocket(ep, bowly, "coil", arms="skip")                   # a skipping rope, from his coat pocket
bowly.set(prop="", rope=1, arm_phase=0.0)
ep.cue(bowly.t, C.zip_up(0.25), 0.3)
follow(bowly.t, cut=False, zoom=1.35, cy=430.0)
for k in range(4):                                              # one... two... three... four (lovely)
    ep.cue(bowly.t, C.xylo(C.hz(["C5", "E5", "G5", "C6"][k]), 0.2), 0.35)
    bowly.pose(0.32, "linear", arm_phase=bowly.st["arm_phase"] + math.pi)
    ep.cue(bowly.t, "whoosh-short.wav", 0.15)
    bowly.pose(0.16, "out", lift=34).pose(0.16, "in", lift=0, arm_phase=bowly.st["arm_phase"] + math.pi)
    ep.cue(bowly.t, "tap.wav", 0.25)
A.smug_to_camera(ep, bowly, 0.7)
FAST = beats["faster"] = bowly.t
galops.append((FAST, FAST + 4.0))
for k in range(7):                                              # faster... FASTER... (skipping along, to the pond)
    d_ = 0.22 - 0.015 * k
    x_ = bowly.st["x"]
    bowly.pose(d_, "linear", arm_phase=bowly.st["arm_phase"] + math.pi)
    bowly.pose(d_ / 2, "out", lift=30, x=x_ + 20.0)
    bowly.pose(d_ / 2, "in", lift=0, x=x_ + 40.0, arm_phase=bowly.st["arm_phase"] + math.pi)
    ep.cue(bowly.t, "tap.wav", 0.2)
TANGLE = beats["tangled"] = bowly.t                              # ...the rope catches his feet
bowly.pose(0.12, arm_phase=bowly.st["arm_phase"] + math.pi * 0.9)
ep.cue(TANGLE, C.record_scratch(), 0.4)
bowly.face(**F(A.ALARM, eye=1.35)).wait(0.35)
ROPE_X = bowly.st["x"] + 30.0
bowly.set(rope=0)                                               # (the rope drops, right there on the path)
marks["rope_ground"] = [bowly.t, ROPE_X, None]
bowly.pose(0.35, "in", rot=60.0, x=bowly.st["x"] + 40.0)          # ...over he goes...
A.belly_slide(ep, bowly, BANK_X - 40.0, dur=2.6)                 # ...a belly slide down to the pond and right across it
BANKED = beats["head first into the snow bank"] = bowly.t
marks["banked"] = [BANKED - 0.05, None]
ep.cue(BANKED, C.thwump(), 0.7)
ep.shake(BANKED, 10, 0.3)
spray(BANKED, 0.9, BANK_X + 30, BASE - 60, (-60, 240), (-380, -150), n=22, size=11, seed=9)
silences.append((BANKED - 0.2, BANKED + 4.0))
follow(BANKED - 1.2, cut=False, zoom=1.2, cy=460.0, dx=-80.0)
bowly.pose(1.0, "linear", legs="walk", phase=bowly.st["phase"] + 26).set(legs="stand")   # (legs kicking)
pidge_laughs(bowly.t, 1.8, back=lambda tt: follow(tt, cut=True, zoom=1.2, cy=460.0, dx=-80.0))
later(pidge, BANKED - 1.6)
A.pidge_fly(ep, pidge, BANK_X - 180.0, float(BASE), 1.2, -50)   # (Pidge has flown over to watch)
pidge.set(facing=1)
bowly.wait(1.9)
ep.cue(bowly.t, C.crunch(2), 0.4)
A.get_up_from_belly(ep, bowly)                                  # out he pulls himself (backwards, snowy)
marks["banked"][1] = bowly.t
bowly.set(facing=-1).face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(1.2)
A.deadpan(ep, bowly, 1.2)

# ---- Biscuit, and the rope: at last he runs FAST
DOG = beats["Biscuit runs off with the rope"] = bowly.t + 0.3
later(biscuit, DOG).set(visible=1, x=1880.0, facing=-1, wag=1, run=0.0, sniff=0.0)
ep.cue(DOG, C.yip(2), 0.45)
wide(DOG, cx=900.0, zoom=1.0)
d_ = (1880.0 - (ROPE_X + 70.0)) / 420.0
biscuit.pose(d_, "linear", x=ROPE_X + 70.0, run=biscuit.st["run"] + d_ * 16)   # the neighbour's dog bounds in...
biscuit.pose(0.18, sniff=1.0)
GRAB = biscuit.t
marks["rope_ground"][2] = GRAB                                  # ...and picks up the rope
biscuit.set(carry="coil").pose(0.18, sniff=0.0)
ep.cue(GRAB, C.boop(700, 900, 0.08), 0.35)
later(bowly, GRAB - 0.3).face(**F(A.ALARM, eye=1.3, lx=-6)).wait(0.7)   # HEY! That's my rope!
bowly.face(**A.DETERMINED)
CHASE = beats["the chase"] = max(bowly.t, biscuit.t) + 0.1
galops.append((CHASE, CHASE + 14.0))
later(biscuit, CHASE)
d1 = (ROPE_X + 70.0 + 320.0) / 430.0
biscuit.pose(d1, "linear", x=-320.0, run=biscuit.st["run"] + d1 * 18)   # off it goes...
later(bowly, CHASE + 0.4)
bowly.walk(-260.0, speed=340, arms="jog", rate=26)                       # ...and Bowly after it. FAST.
sweat(CHASE + 1.2, bowly.state_at(CHASE + 1.2), n=8, seed=12)
LAP = beats["round the pond, and round again"] = max(bowly.t, biscuit.t) + 1.0
later(biscuit, LAP).set(x=1880.0)
d2 = (1880.0 + 320.0) / 430.0
biscuit.pose(d2, "linear", x=-320.0, run=biscuit.st["run"] + d2 * 18)   # (all the way round the pond...)
later(bowly, LAP + 0.8).set(x=1880.0)
bowly.walk(820.0, speed=340, arms="jog", rate=26)
FLOP = beats["he can't run any more"] = bowly.t
ep.cue(FLOP, "dry-thud.wav", 0.5)
bowly.pose(0.25, "out", legs="sit").pose(0.4, "out", bend=-82.0, arms="up")   # flat on his back. Done.
silences.append((FLOP, FLOP + 2.5))
pidge_laughs(FLOP + 0.5, 1.6, back=lambda tt: wide(tt, cx=820.0, zoom=1.3))
pant(bowly, 4)
later(biscuit, FLOP + 1.2).set(x=-320.0, facing=1)             # Biscuit trots back...
DROP_X = 820.0 - 150.0
d3 = (DROP_X + 320.0) / 380.0
biscuit.pose(d3, "linear", x=DROP_X, run=biscuit.st["run"] + d3 * 16)
biscuit.pose(0.2, sniff=1.0).set(carry="")                      # ...drops the rope beside him...
DROPPED = biscuit.t
marks["rope_ground2"] = [DROPPED, DROP_X + 70.0, None]
ep.cue(DROPPED, "drop-item.wav", 0.35)
biscuit.pose(0.2, sniff=0.0)
for k in range(2):                                              # ...and gives him a lick
    ep.cue(biscuit.t, C.boop(700, 900, 0.08), 0.3)
    biscuit.pose(0.15, sniff=0.8).pose(0.15, sniff=0.0)
later(bowly, DROPPED + 0.4).face(**F(A.BLISS, smile=0.9))
for k in range(3):                                              # (he giggles)
    ep.cue(bowly.t + 0.25 * k, C.boop(600 - 40 * k, 760 - 40 * k, 0.1), 0.3)
bowly.pose(0.25, sy=1.04).pose(0.25, sy=1.0).wait(0.3)
later(biscuit, bowly.t)
d4 = (1900.0 - DROP_X) / 420.0
biscuit.set(facing=1).pose(d4, "linear", x=1900.0, run=biscuit.st["run"] + d4 * 16)   # (off home, wagging)
biscuit.set(visible=0)
bowly.pose(0.45, "out", bend=0.0, arms="down")                  # he sits up...
bowly.pose(0.3, arms="pick")                                    # ...picks up his rope...
marks["rope_ground2"][2] = bowly.t
bowly.set(prop="coil").pose(0.25, arms="hold")
A.into_pocket(ep, bowly)                                        # ...pockets it
A.stand_up(ep, bowly)
bowly.set(facing=-1).face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(0.6)
ep.cue(bowly.t, C.sad_trombone(), 0.3)
TRUDGE = bowly.t
bowly.walk(-140.0, speed=110, arms="down", rate=9)               # ...and off, trudging (home is a long way)
later(pidge, TRUDGE + 1.0)
A.pidge_fly(ep, pidge, -160.0, 160.0, 2.4, -60)
pidge.set(visible=0)
follow(TRUDGE, cut=False, zoom=1.15, ease_s=1.0)
LEAVE_PARK = bowly.t

# ================================================================== ACT 4 - HOME AGAIN: by bus (!), the poster comes in
BACK = beats["home again (on the bus!)"] = LEAVE_PARK + 0.2
loc(BACK, "home")
wide(BACK, cx=1100.0, zoom=1.15)
BUS0 = BACK + 0.3                                                # the bus, along the road behind his fence...
BUS_STOP, DOORS = BUS0 + 2.0, BUS0 + 2.6
BUS_L0, BUS_L1 = 1700.0, GATE_X - 140.0                          # (the bus's front end: coming in -> at his gate)
ep.cue(BUS0, C.diesel(3.0), 0.4)
ep.cue(BUS_STOP, C.air_brake(), 0.5)
ep.cue(DOORS, C.air_brake(), 0.35)
later(pidge, BUS0).set(visible=1, fly=0, x=BUS_L0 + 300.0, y=float(BASE - 460), facing=-1)
pidge.pose(BUS_STOP - BUS0, "out", x=BUS_L1 + 300.0)            # (Pidge, riding on the roof)
pidge.wait(0.4)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.7, -40)                # ...hops off, onto the lamp
pidge.set(facing=-1)
later(bowly, DOORS + 0.3).set(visible=1, x=GATE_X, y=float(BASE - 48), sx=0.9, sy=0.9, facing=-1, legs="stand",
                              arms="down")
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.4)       # ...and off steps Mr. Bowly. He took the BUS.
bowly.pose(0.5, "inout", x=GATE_X - 50.0, y=float(BASE), sx=1.0, sy=1.0)
ep.cue(bowly.t, "dry-thud.wav", 0.25)
SHUT = bowly.t + 0.3
ep.cue(SHUT, C.air_brake(), 0.45)                                # pssht
GO = SHUT + 0.6
ep.cue(GO, C.diesel(2.6, 42.0), 0.4)
marks["bus"] = (BUS0, BUS_STOP, DOORS, SHUT, GO, BUS_L0, BUS_L1)
later(bowly, GO + 0.2)
ep.cue(bowly.t, C.boing(0.5, 140), 0.25)                          # ...on legs like jelly
follow(bowly.t, cut=False, zoom=1.2, ease_s=0.8)
JELLY = beats["jelly legs"] = bowly.t
jelly_walk(bowly, BUTTON_X + 100.0)                              # up his path...
pidge_laughs(JELLY + 2.6, 1.6, back=lambda tt: follow(tt, cut=True, zoom=1.2))
bowly.face(**F(A.CONTENT, ly=8, lx=-4)).wait(0.5)               # ...his button! (from this morning)
A.pick_up(ep, bowly)
marks["button_picked"] = bowly.t
ep.cue(bowly.t, "coin-clink.wav", 0.35)
bowly.set(prop="button")
A.straighten(ep, bowly)
A.into_pocket(ep, bowly)
jelly_walk(bowly, HOME_DOOR.cx + 70.0)
bowly.face(**F(A.SHEEPISH, lx=-4, ly=-8)).wait(0.7)             # ...GET FIT! (and the little muscly Bowly on it)
ep.cue(bowly.t, C.sad_trombone(), 0.2)
bowly.pose(0.45, sy=0.95).pose(0.45, sy=1.0)                    # ...a long sigh
bowly.face(**F(A.DEADPAN, ly=-4)).wait(0.3)
bowly.pose(0.25, arms="reach")                                   # ...takes the poster off the door
TAKE = bowly.t
ep.cue(TAKE, "paper-rip.wav", 0.3)
marks["poster_door"] = (PINNED, TAKE)
bowly.set(prop="poster").pose(0.2, arms="hold")
A.go_in(ep, bowly, HOME_DOOR, speed=80)                          # ...and goes in with it (the door shuts)
INDOORS = bowly.t

# ================================================================== ACT 5 - THE LIVING ROOM: the bike, the sofa
ROOM = beats["the living room"] = INDOORS + 0.3
later(pidge, ROOM).set(visible=0)                                # (Pidge stays outside, on the lamp)


def room_wide(tt, cut=True):
    """The living room's main shot: poster (left wall), sofa, chocolates, window and TV all in frame."""
    wide(tt, cut=cut, cx=880.0, zoom=1.1)



loc(ROOM, "living")
wide(ROOM, cx=760.0, zoom=1.05)
marks["bow"] = [0.0, None]
A.come_out(ep, bowly, LIVING_DOOR, t=ROOM + 0.3, prop="poster", arms="hold")   # (the inside of the same front door)
bowly.face(**F(A.DEADPAN, lx=4)).wait(0.4)
hold_walk(bowly, WALL_POSTER[2] + 60.0, speed=90, arms="hold")
bowly.set(facing=-1).pose(0.3, arms="tip")                      # he pins the poster up on the wall
ep.cue(bowly.t, "stamp-thud.wav", 0.4)
ep.cue(bowly.t + 0.25, "stamp-thud.wav", 0.4)
bowly.wait(0.4).set(prop="")
marks["poster_wall"] = bowly.t
bowly.pose(0.25, arms="down").set(facing=1)
hold_walk(bowly, 700.0, speed=100)                               # into the middle of the room
A.from_pocket(ep, bowly, "remote", arms="reach")                 # the TV remote (his coat pocket again)
ep.cue(bowly.t, "click-sharp.wav", 0.5)
TV_ON = beats["TV: the workout show"] = bowly.t
tv(TV_ON, "workout")
ep.cue(TV_ON + 0.1, C.xylo_run(["G4", "C5", "E5", "G5"], step=0.12), 0.3)
A.into_pocket(ep, bowly)
AERO = beats["TV aerobics"] = bowly.t                            # he copies the instructor: windmills!
waltzes.append((AERO, AERO + 5.0))
bowly.face(**F(A.BLISS, smile=0.6))
bowly.pose(2.0, "linear", arms="windmill", arm_phase=bowly.st["arm_phase"] + 1.6)
TOES2 = beats["TV: touch your toes (again)"] = bowly.t          # ...and now: TOUCH YOUR TOES! (uh-oh. This morning...)
tv(TOES2, "toes")
ep.cue(TOES2, "bell-ding.wav", 0.3)
bowly.set(arms="down").face(**F(A.ALARM, lx=8, ly=-4)).wait(0.3)
react(bowly.t, bowly, 1.4, zoom=1.8, dy=-150.0, back=lambda tt: wide(tt, cx=760.0, zoom=1.05))
bowly.wait(0.8)
A.deadpan(ep, bowly, 1.0)                                       # (to us: ...here we go)
bowly.face(**F(A.DETERMINED, eye=1.1))
bowly.pose(0.9, "inout", bend=55.0, arms="pick")                # ...carefully... carefully...
bowly.pose(0.7, "inout", bend=72.0)
CRACK2 = beats["CRACK (again)"] = bowly.t
ep.cue(CRACK2, C.clank(), 0.6)
ep.cue(CRACK2, C.record_scratch(), 0.35)
silences.append((CRACK2, CRACK2 + 3.2))
bowly.face(**F(A.ALARM, eye=1.3)).wait(0.7)                     # ...stuck. AGAIN.
for k in range(2):
    ep.cue(bowly.t, C.creak(0.3), 0.3)
    bowly.pose(0.18, bend=66.0).pose(0.18, bend=72.0)
bowly.face(**F(A.ANNOYED, ly=6)).wait(0.5)
for k in range(3):                                              # ...a wiggle of the bottom...
    bowly.pose(0.12, sx=0.95).pose(0.12, sx=1.0)
ep.cue(bowly.t, C.clank(), 0.5)                                 # ...CRACK! - and up he springs
ep.cue(bowly.t, C.boing(0.4, 340), 0.45)
bowly.pose(0.25, "back", bend=-8.0, arms="up", sy=1.08).pose(0.2, bend=0.0, arms="down", sy=1.0)
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.7)                   # oh. That's better.
tv(bowly.t, "faster")                                            # (the instructor speeds up... so does he)
ep.cue(bowly.t, C.slide_whistle(500, 1300, 1.2), 0.3)
bowly.set(arms="windmill")
bowly.face(**F(A.DETERMINED)).pose(1.4, "linear", arm_phase=bowly.st["arm_phase"] + 3.2)
for k in range(5):                                               # ...and spins himself round and round
    bowly.set(facing=-bowly.st["facing"]).wait(0.14)
    ep.cue(bowly.t, "whoosh-short.wav", 0.15)
bowly.set(arms="down", spiral=1, stars=1, facing=1)
ep.cue(bowly.t, C.tweet(3), 0.3)
tv(bowly.t, "workout")
for k in range(3):                                               # dizzy, he staggers across the room...
    bowly.walk(bowly.st["x"] + 70.0 * (1 if k != 1 else -0.5), speed=70, arms="down", rate=8)
bowly.walk(CX - 150.0, speed=70, arms="down", rate=8)
BUMPED = bowly.t                                                 # ...into something
ep.cue(BUMPED, "impact-soft-1.wav", 0.5)
bowly.set(spiral=0, stars=0).pose(0.15, sx=0.94).pose(0.15, sx=1.0)
bowly.face(**F(A.CONTENT, lx=8, ly=2)).wait(0.6)                 # ...and then he sees it
SEE = beats["the bike"] = bowly.t
ep.cue(SEE, "bell-ding.wav", 0.45)
ep.cue(SEE + 0.2, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.07), 0.3)
react(SEE, bowly, 1.6, zoom=1.8, dy=-150.0, back=lambda tt: wide(tt, cx=900.0, zoom=1.2))
bowly.face(**F(A.BLISS, smile=0.9)).wait(1.6)                    # his Christmas present: an exercise bike!
bowly.pose(0.3, arms="reach")                                    # off comes the bow...
BOW_OFF = bowly.t
ep.cue(BOW_OFF, "paper-crumple.wav", 0.35)
marks["bow"][1] = BOW_OFF
bowly.set(prop="bow").pose(0.25, arms="hold")
bowly.set(facing=-1)
THROW = bowly.t
fly(THROW, 0.6, hand(bowly.state_at(THROW)), (CX - 330.0, BASE - 8), "bow", h=-80, spin=200)   # ...over his shoulder
bowly.set(prop="").pose(0.2, arms="down")
marks["bow_floor"] = (THROW + 0.6, CX - 330.0)                  # (and there it stays, on the floor)
bowly.set(facing=1)
ep.cue(bowly.t, C.boing(0.3, 420), 0.35)
bowly.arc(0.4, ON_BIKE[0], ON_BIKE[1], -40, legs="pedal", arms="bars")   # up into the saddle
ep.cue(bowly.t, "impact-soft-1.wav", 0.35)
PEDAL = beats["pedalling"] = bowly.t
follow(PEDAL, cut=False, zoom=1.35, cy=430.0, dx=40.0)
galops.append((PEDAL, PEDAL + 18.0))
bowly.face(**A.DETERMINED)
speeds = [(3.0, 6.0), (3.0, 11.0), (2.5, 17.0), (2.5, 22.0), (2.5, 28.0), (2.0, 36.0)]   # (duration, rad/s)
tv(PEDAL + 2.8, "faster")
for k, (d_, w_) in enumerate(speeds):
    if k == 3:                                                   # the TV: STAND UP! ...he stands on the pedals
        tv(bowly.t, "stand")
        bowly.pose(0.3, sink=-26.0)                              # (body up, feet still on the pedals)
    bowly.pose(d_, "linear", phase=bowly.st["phase"] + w_ * d_)
    if k >= 2:
        s_ = bowly.state_at(bowly.t)
        sweat(bowly.t - 0.5, s_, n=8, seed=10 + k)
    ep.cue(bowly.t - d_ + 0.2, C.motor(d_ * 0.9, 60 + 25 * k), 0.12 + 0.03 * k)
    if k == 4:
        marks["smoke"] = [bowly.t, None]                         # the flywheel starts to smoke
        marks["shake"] = [bowly.t, None]
        tv(bowly.t, "faster")
        bowly.face(**F(A.ALARM, eye=1.25))
TWANG = beats["TWANG: the pedals"] = bowly.t
ep.cue(TWANG, C.boing(0.6, 160), 0.7)
ep.cue(TWANG, C.clank(), 0.5)
marks["pedals_off"] = TWANG
marks["smoke"][1] = TWANG + 3.0
marks["shake"][1] = TWANG
fly(TWANG, 1.2, (CX, CY), (CX + 260.0, BASE - 8.0), "pedal", h=-260, spin=720)
fly(TWANG, 1.0, (CX, CY), (CX - 120.0, BASE - 8.0), "pedal", h=-200, spin=-540)
SOFA_X = 620.0
bowly.face(**F(A.ALARM, eye=1.4))
ep.cue(TWANG + 0.05, C.slide_whistle(1400, 500, 1.0, vibrato=False), 0.4)
bowly.arc(1.0, SOFA_X, SEAT_Y - 2.0, -220, legs="sit", arms="up", rot=-360.0, sink=0.0)   # ...and so does he...
bowly.set(rot=0.0)
LAND = beats["onto the sofa"] = bowly.t
ep.cue(LAND, C.boing(0.5, 240), 0.6)
ep.cue(LAND, "impact-soft-3.wav", 0.4)
spray(LAND, 0.7, SOFA_X, SEAT_Y - 60, (-200, 200), (-300, -120), n=10, size=8, seed=11, col=(238, 198, 90))
bowly.pose(0.15, sy=0.85, arms="down").pose(0.25, "back", sy=1.0)   # ...BOING, onto the sofa
wide(LAND - 0.6, cx=820.0, zoom=1.1)
silences.append((LAND, LAND + 3.0))
A.dizzy(ep, bowly, 1.5)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)

# ---- topper: the chocolates
AD = beats["TV: the chocolate advert"] = bowly.t
tv(AD, "ad")
ep.cue(AD, C.xylo_run(["E5", "G5", "C6", "E6"], step=0.1), 0.35)
room_wide(AD)                                                    # (the temptation triangle: poster, chocs, TV)
bowly.face(**F(A.CONTENT, lx=8, ly=-2)).wait(1.0)               # ...chocolates...
bowly.face(**F(A.CONTENT, lx=8, ly=4)).wait(0.6)                # ...THOSE chocolates, on the side table
bowly.face(**F(A.ANNOYED, lx=-8, ly=-4)).wait(0.8)              # ...the poster: GET FIT! ...
bowly.face(**F(A.CONTENT, lx=8, ly=4)).wait(0.6)                # ...the chocolates...
A.deadpan(ep, bowly, 1.4)                                       # (to us: well?)
bowly.pose(0.5, "inout", x=SOFA1 - 40.0)                        # he scoots along the sofa...
bowly.pose(0.3, arms="pick")                                    # ...and takes the box off the side table
marks["box_taken"] = bowly.t
ep.cue(bowly.t, "paper-shuffle.wav", 0.3)
bowly.set(prop="chocbox").pose(0.3, arms="hold")
bowly.face(**F(A.BLISS, smile=0.9)).wait(0.3)
for k in range(2):                                              # one... and another
    bowly.set(prop="choc").pose(0.3, arms="sip")
    ep.cue(bowly.t, C.crunch(1), 0.4)
    bowly.wait(0.5).set(prop="chocbox").pose(0.3, arms="hold")
CHOMP = beats["chocolates"] = bowly.t
bowly.face(**F(A.BLISS, smile=1.0)).wait(0.8)
# ...one last thing: the poster
bowly.set(prop="", legs="stand").pose(0.35, "out", y=float(BASE), arms="down")   # up off the sofa (box left on it)
BOX_SOFA_X = SOFA1 - 110.0
marks["box_on_sofa"] = (bowly.t, BOX_SOFA_X)
bowly.walk(WALL_POSTER[2] + 60.0, speed=110)
bowly.set(facing=-1)
A.from_pocket(ep, bowly, "pen", arms="tip")
EDIT = beats["...NEXT YEAR"] = bowly.t
for k in range(3):
    ep.cue(EDIT + 0.1 + 0.35 * k, "pencil-write.wav", 0.4)
    bowly.pose(0.18, x=bowly.st["x"] - 5).pose(0.17, x=bowly.st["x"] + 5)
marks["edited"] = bowly.t
marks["inserts"].append((bowly.t + 0.2, bowly.t + 3.0, "edited"))  # CUT: the poster, close up - edited
ep.cue(bowly.t + 0.2, "bell-ding.wav", 0.45)
ep.cue(bowly.t + 0.5, C.rimshot(), 0.4)
bowly.wait(2.9)
A.into_pocket(ep, bowly)
A.smug_to_camera(ep, bowly, 0.8)
bowly.set(facing=1).walk(BOX_SOFA_X - 100.0, speed=110)          # back to the sofa, and the box
TAP = beats["Pidge, at the window"] = bowly.t
wx0, wy0, wx1, wy1 = S.LIVING["window"]
later(pidge, TAP - 1.6).set(visible=1, x=1700.0, y=160.0)
A.pidge_fly(ep, pidge, wx1 - 55.0, wy1 - 6.0, 1.5, -40)         # (Pidge lands on the window sill, outside -
                                                                 #  the right-hand pane, clear of the standard lamp)
pidge.set(facing=-1)
A.pidge_peck(ep, pidge, 3)                                       # tap tap tap
ep.cue(pidge.t - 0.2, "tap.wav", 0.4)
bowly.face(**F(A.CONTENT, lx=6, ly=-8)).wait(0.6)
bowly.pose(0.3, arms="pick").set(prop="choc").pose(0.3, arms="tip")    # one from the box... held up: cheers!
ep.cue(bowly.t, C.xylo_run(["G5", "C6", "E6"], step=0.09), 0.35)
A.pidge_coo(ep, pidge, 0.8)
bowly.face(**F(A.BLISS, smile=1.0)).wait(0.8)
pidge.set(laugh=1).wait(0.6).set(laugh=0)
bowly.pose(0.3, arms="sip")
ep.cue(bowly.t, C.crunch(1), 0.4)
bowly.wait(0.5).set(prop="")

# ---- the last button
bowly.face(**F(A.BLISS, smile=1.0)).pose(0.4, "out", arms="hips", sy=1.06)    # a big, happy, full sigh...
POP2 = beats["PING: the last button"] = bowly.t
bowly.set(buttons=1)                                             # ...PING: the lower button goes too
ep.cue(POP2, "pop-2.wav", 0.6)
ep.cue(POP2, C.boing(0.35, 560), 0.35)
b2x, b2y, _ = bowly_point(bowly.state_at(POP2), 6, -85)
GLASS = (wx1 - 110.0, wy1 - 85.0)                                # ...across the room, at the window (just by Pidge,
fly(POP2, 0.55, (b2x, b2y), GLASS, "button", h=-90, spin=540)    # above the standard lamp)
ep.cue(POP2 + 0.55, "tap.wav", 0.6)                              # TINK, on the glass
ep.cue(POP2 + 0.55, C.xylo(C.hz("C7"), 0.25), 0.3)
spray(POP2 + 0.55, 0.35, GLASS[0], GLASS[1], (-140, 140), (-140, 40), n=6, size=4, seed=21, col=(255, 255, 255))
B2_X = 940.0                                                     # (between the side table and the lamp)
fly(POP2 + 0.55, 0.55, GLASS, (B2_X, BASE - 6), "button", h=-30, spin=-300)
marks["button2"] = (POP2 + 1.1, B2_X)                            # (and there it stays, on the floor under the window)
ep.cue(POP2 + 1.1, "coin-drop.wav", 0.35)
later(pidge, POP2 + 0.55)
ep.cue(pidge.t, C.squeak(), 0.35)
pidge.arc(0.45, pidge.st["x"], pidge.st["y"], -50).set(facing=-1)   # (Pidge, outside, jumps out of its feathers)
bowly.wait(1.2)                                                  # (him: eyes shut, mid-sigh - he never saw it go)
bowly.pose(0.25, arms="down", sy=1.0).face(**F(A.ALARM, ly=8, lx=2)).wait(0.9)   # ...he looks down. At his belly.
ep.cue(bowly.t - 0.5, C.sad_trombone(), 0.3)
react(bowly.t - 0.9, bowly, 1.6, zoom=1.9, dy=-150.0, back=room_wide)
bowly.pose(0.3, sy=0.96).face(**F(A.SHEEPISH, ly=6)).wait(0.6)
bowly.face(**F(A.SHEEPISH, lx=-8, ly=-4)).wait(1.0)             # ...the poster: GET FIT! ...NEXT YEAR.
A.deadpan(ep, bowly, 1.2)                                       # (to us)
bowly.pose(0.25, arms="shrug").wait(0.5).pose(0.25, arms="down")    # ...oh well.
A.from_pocket(ep, bowly, "blower", arms="sip")                  # the party blower (from this morning)...
TOOT2 = beats["TOOT: Happy New Year!"] = bowly.t
marks["blow"].append((TOOT2 + 0.05, TOOT2 + 0.45))
ep.cue(TOOT2 + 0.05, C.honk(), 0.45)
bowly.face(**F(A.BLISS, smile=1.0)).pose(0.2, sy=1.04).pose(0.25, sy=1.0)
pidge_laughs(bowly.t, 1.8, back=room_wide)
bowly.wait(1.8)
A.into_pocket(ep, bowly)
SHOW = beats["the workout show is back"] = bowly.t + 0.2         # ...the advert's over: FIT IN 2027!
tv(SHOW, "workout")
ep.cue(SHOW, C.xylo_run(["G4", "C5", "E5", "G5"], step=0.12), 0.3)
room_wide(SHOW, cut=False)
bowly.wait(0.4).face(**F(A.ALARM, lx=8, ly=-4)).wait(0.7)        # (a look at the TV...)
A.from_pocket(ep, bowly, "remote", arms="reach")                 # ...the remote (his coat pocket)...
ep.cue(bowly.t, "click-sharp.wav", 0.5)
tv(bowly.t, "off")                                               # ...CLICK.
A.into_pocket(ep, bowly)
A.smug_to_camera(ep, bowly, 1.0)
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


# ------------------------------------------------------------------ the scene (four locations)
class Scene:
    def __init__(self):
        self.home_far, self.home_near = S.paint_far(), S.paint_home(ice=False, tall_door=True)
        self.street_far, self.street_near = S.paint_town_far(), S.paint_high_street()
        self.park_far, self.park_near = S.paint_park_far(), S.paint_park()
        self.living_far, self.living_near = S.paint_living_far(), S.paint_living_room()
        self.home_road = S.paint_road()                  # his road, behind the fence (the bus home comes along it)
        HOME_DOOR.plate, LIVING_DOOR.plate = self.home_near, self.living_near
        self.snow = S.Snowfall(70, seed=11)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.font_post = ImageFont.truetype(T.TITLE_FONT, 74)
        self.font_hand = ImageFont.truetype(T.TITLE_FONT, 56)
        self.set_time(0.0)

    def set_time(self, t):
        w = where(t)
        scene_loc[0] = w
        self.far, self.near = {"home": (self.home_far, self.home_near), "street": (self.street_far, self.street_near),
                               "park": (self.park_far, self.park_near),
                               "living": (self.living_far, self.living_near)}[w]
        if w == "home":                                  # home: road (+ the bus) behind, garden/house/fence in front
            self.near_back, self.near_front = self.home_road, self.home_near
        else:
            self.__dict__.pop("near_back", None)

    def draw_mid(self, p, t):
        """The bus home, on the road just beyond his fence (between the two home plates)."""
        bus = marks.get("bus")
        if not bus or scene_loc[0] != "home":
            return
        b0, stop, doors, shut, go, l0, l1 = bus
        if t < b0:
            return
        if t < stop:
            L = l0 - (l0 - l1) * ease((t - b0) / (stop - b0), "out")
        elif t < go:
            L = l1
        else:
            L = l1 - 2100.0 * ((t - go) / 2.8) ** 2
        if L < -800:
            return
        top, bot = BASE - 460, BASE - 40
        glass = (170, 214, 236)
        p.rect((L, top, L + 760, bot), (214, 58, 48), r=26, w=0)                       # a big red bus
        p.rect((L, bot - 72, L + 760, bot - 54), (250, 250, 250), r=0, w=0)            # (white stripe)
        p.rect((L + 8, top + 56, L + 88, bot - 150), glass, r=10, w=0)                 # windscreen (front = left)
        for k in range(5):
            p.rect((L + 210 + k * 104, top + 66, L + 296 + k * 104, top + 196), glass, r=8, w=0)
        p.rect((L + 20, top + 10, L + 200, top + 44), (30, 30, 36), r=4, w=0)
        p.text((L + 110, top + 27), "12 TOWN", 18, (255, 170, 40), stroke=0)
        if doors <= t < shut:
            p.rect((L + 100, top + 50, L + 180, bot - 8), (40, 40, 52), r=4, w=0)      # doors open
        else:
            p.rect((L + 100, top + 50, L + 138, bot - 8), (150, 196, 220), r=4, w=0)
            p.rect((L + 142, top + 50, L + 180, bot - 8), (150, 196, 220), r=4, w=0)
        for wx in (L + 250, L + 640):
            p.ell((wx - 44, bot - 44, wx + 44, bot + 44), (38, 38, 44), w=0)
            p.ell((wx - 17, bot - 17, wx + 17, bot + 17), (150, 150, 160), w=0)

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        w = scene_loc[0]
        if w == "home":
            S.draw_smoke(p, t)
            HOME_DOOR.draw_back(p, t)
            self.bunting(p)
            pd = marks["poster_door"]
            if pd and pd[0] <= t < (pd[1] if pd[1] is not None else 1e9) and HOME_DOOR.amount(t) < 0.05 \
                    and not HOME_DOOR.occupied(t):
                self.small_poster(p, HOME_DOOR.cx, 470.0)
            bt = marks["button"]
            bp = marks["button_picked"]
            if bt and t >= bt[0] and (bp is None or t < bp):                  # the popped button, on his path
                _button(p, bt[1], BASE - 6, 1, t)
        elif w == "street":
            self.bakery_window(p, t)
            if marks["choc_board"]:                                          # the newsagent's A-board
                bx_ = 320.0
                p.poly([(bx_ - 40, BASE), (bx_ - 26, BASE - 120), (bx_ + 26, BASE - 120), (bx_ + 40, BASE)],
                       (250, 248, 236), w=0)
                p.text((bx_, BASE - 96), "CHOCS", 15, (150, 60, 40), stroke=0)
                p.text((bx_, BASE - 76), "1/2", 20, RED, stroke=0)
                p.text((bx_, BASE - 54), "PRICE!", 15, (150, 60, 40), stroke=0)
                _chocbox(p, bx_, BASE - 26, 1, t)
            sm = marks["smell"]
            if sm and sm[0] <= t < (sm[1] if sm[1] is not None else 1e9):
                self.smell(p, t)
        elif w == "park":
            if marks["hole"] and t >= marks["hole"]:
                p.ell((BAR_X - 34, BASE - 34, BAR_X + 34, BASE - 6), (206, 220, 238), w=0)   # the hole he left
            for key in ("rope_ground", "rope_ground2"):                     # the rope, wherever it was dropped
                rg = marks.get(key)
                if rg and rg[0] <= t < (rg[2] if rg[2] is not None else 1e9):
                    _coil(p, rg[1], BASE - 18, 1, t)
        else:
            LIVING_DOOR.draw_back(p, t)
            self.wall_poster(p, t)
            self.screen(p, t)
            bt = marks["box_taken"]
            if bt is None or t < bt:                                         # the box of chocolates, on the table
                _chocbox(p, (TABLE0 + TABLE1) / 2.0, BASE - 136, 1, t)
            bs = marks.get("box_on_sofa")
            if bs and t >= bs[0]:
                _chocbox(p, bs[1], SEAT_Y - 20, 1, t)
            bf = marks.get("bow_floor")
            if bf and t >= bf[0]:
                _bow(p, bf[1], BASE - 14, 1, t)
            b2 = marks.get("button2")
            if b2 and t >= b2[0]:                                            # the last button, under the window
                _button(p, b2[1], BASE - 6, 1, t)
            self.bike(p, t)

    def bunting(self, p):
        """New Year's bunting over the front door (left up from last night)."""
        x0, x1, y = 200.0, 380.0, 366.0
        cols = [(222, 58, 58), (250, 200, 60), (66, 130, 200), (90, 170, 110)]
        pts = [(x0 + (x1 - x0) * k / 8, y + 18 * math.sin(math.pi * k / 8)) for k in range(9)]
        p.line(pts, w=3, fill=(90, 80, 70))
        for k in range(8):
            (ax, ay), (bx, by) = pts[k], pts[k + 1]
            p.poly([(ax, ay), (bx, by), ((ax + bx) / 2, (ay + by) / 2 + 24)], cols[k % 4], w=0)
        p.text((290, 344), "HAPPY NEW YEAR!", 16, (190, 40, 50), stroke=0)

    def small_poster(self, p, x, y):
        p.rect((x - 34, y - 44, x + 34, y + 44), (252, 250, 240), r=3, w=0)
        p.text((x, y - 28), "MY NEW YEAR", 9, (90, 90, 100), stroke=0)
        p.text((x, y - 6), "GET FIT!", 15, RED, stroke=0)
        p.ell((x - 10, y + 8, x + 10, y + 28), (250, 214, 176), w=0)              # a tiny muscly Bowly
        p.line([(x - 26, y + 22), (x - 10, y + 18)], w=6, fill=(220, 90, 70))
        p.line([(x + 26, y + 22), (x + 10, y + 18)], w=6, fill=(220, 90, 70))

    def wall_poster(self, p, t):
        if marks["poster_wall"] is None or t < marks["poster_wall"]:
            return
        x0, y0, x1, y1 = WALL_POSTER
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.small_poster(p, cx, cy)
        if marks["edited"] is not None and t >= marks["edited"]:
            p.text((cx, cy + 40), "...NEXT YEAR", 10, (50, 90, 200), stroke=0)

    def screen(self, p, t):
        x0, y0, x1, y1 = SCREEN
        m = tv_at(t)
        if m == "off":
            p.rect((x0, y0, x1, y1), (26, 30, 36), r=4, w=0)
            return
        if m == "ad":                                                        # the chocolate advert
            p.rect((x0, y0, x1, y1), (120, 60, 40), r=4, w=0)
            _chocbox(p, (x0 + x1) / 2, (y0 + y1) / 2 + 20, 1, t)
            p.text(((x0 + x1) / 2, y0 + 26), "CHOCO DELUXE", 18, (255, 226, 130), stroke=0)
            return
        p.rect((x0, y0, x1, y1), (120, 200, 230), r=4, w=0)                   # the workout show
        p.rect((x0, y1 - 30, x1, y1), (230, 120, 160), r=0, w=0)
        if m == "toes":                                                      # ...touch your toes! (bobbing)
            cx, base, col = (x0 + x1) / 2, y1 - 30, (60, 50, 70)
            k = abs(math.sin(t * 4.0))
            hip, sh = (cx - 12, base - 50), (cx + 16, base - 30 + 4 * k)
            for sd in (-1, 1):
                p.line([hip, (cx - 12 + sd * 8, base)], w=6, fill=col)               # straight legs
            p.line([hip, sh], w=8, fill=col)                                     # folded over
            p.ell((sh[0] - 2, sh[1] - 2, sh[0] + 20, sh[1] + 20), col, w=0)       # head, down by the knees
            p.line([sh, (cx - 2, base - 2)], w=6, fill=col)                      # hands on the toes
            p.text((cx, y0 + 18), "TOUCH YOUR TOES!", 15, (255, 255, 255), stroke=0)
            return
        k = 0.0
        speed = 6.0 if m == "workout" else 10.0 if m == "stand" else 14.0
        k = abs(math.sin(t * speed))                                          # the instructor's jumping jacks
        cx, base = (x0 + x1) / 2, y1 - 30
        col = (60, 50, 70)
        p.ell((cx - 12, base - 104 - 8 * k, cx + 12, base - 80 - 8 * k), col, w=0)
        p.line([(cx, base - 80 - 8 * k), (cx, base - 40 - 8 * k)], w=8, fill=col)
        for sd in (-1, 1):
            p.line([(cx, base - 74 - 8 * k), (cx + sd * (26 + 10 * k), base - 96 + 50 * (1 - k))], w=6, fill=col)
            p.line([(cx, base - 40 - 8 * k), (cx + sd * (10 + 22 * k), base)], w=6, fill=col)
        label = {"workout": "FIT IN 2027!", "faster": "FASTER!!", "stand": "STAND UP!!"}.get(m, "")
        p.text((cx, y0 + 18), label, 18, (255, 255, 255), stroke=0)

    def bike(self, p, t):
        """The exercise bike: base, saddle post, handlebars, the big flywheel - turning with his pedalling."""
        bs = bowly.state_at(t)
        on = bs["legs"] == "pedal"
        ph = bs["phase"] if on else 0.0
        sh = marks["shake"]
        jx = 3 * math.sin(t * 60) if sh and sh[0] <= t < (sh[1] if sh[1] is not None else 1e9) else 0.0
        x, y = CX + jx, CY
        dark, metal = (60, 64, 80), (150, 156, 170)
        p.rect((x - 130, BASE - 20, x + 150, BASE - 8), dark, r=6, w=0)            # base
        p.line([(x - 52, BASE - 14), (x - 52, y - 36)], w=12, fill=dark)          # seat post
        p.ell((x - 86, y - 50, x - 18, y - 30), (40, 40, 48), w=0)                # saddle
        p.line([(x + 110, BASE - 14), (x + 62, y - 88)], w=12, fill=dark)         # front post
        p.line([(x - 6, y - 90), (x + 66, y - 94)], w=9, fill=metal)              # handlebars
        bw = marks["bow"]
        if bw and bw[1] is not None and t < bw[1]:
            _bow(p, x + 30, y - 104, 1, t)                                         # (the Christmas bow)
        fx, fy = x + 110, BASE - 76                                               # flywheel
        p.ell((fx - 50, fy - 50, fx + 50, fy + 50), (200, 60, 60), w=0)
        p.ell((fx - 40, fy - 40, fx + 40, fy + 40), (90, 94, 110), w=0)
        for k in range(4):
            a = ph * 3 + k * math.pi / 2
            p.line([(fx, fy), (fx + 38 * math.cos(a), fy + 38 * math.sin(a))], w=4, fill=metal)
        p.line([(x, y), (fx, fy)], w=4, fill=(40, 40, 48))                         # the chain guard
        sm = marks["smoke"]
        if sm and sm[0] <= t < sm[1]:
            for k in range(4):
                u = (t * 0.9 + k * 0.25) % 1.0
                r = 10 + 20 * u
                p.ell((fx - r + 30 * u, fy - 40 - 90 * u - r, fx + r + 30 * u, fy - 40 - 90 * u + r), (200, 200, 206),
                      w=0)
        po = marks["pedals_off"]
        if po is None or t < po:                                                   # crank + pedals
            for sd in (0.0, math.pi):
                a = ph + sd
                ex, ey = x + 30 * math.cos(a), y + 30 * math.sin(a)
                p.line([(x, y), (ex, ey)], w=6, fill=metal)
                p.rect((ex - 12, ey - 4, ex + 12, ey + 4), (40, 40, 48), r=2, w=0)
        p.ell((x - 9, y - 9, x + 9, y + 9), dark, w=0)

    def bakery_window(self, p, t):
        """Cakes in the bakery window (the reason for the smell)."""
        for cx_, h_, col in ((1140, 90, (250, 220, 230)), (1210, 120, (255, 236, 210)), (1280, 80, (236, 200, 160))):
            p.rect((cx_ - 36, 600 - h_, cx_ + 36, 600), col, r=10, w=0)
            p.ell((cx_ - 9, 600 - h_ - 16, cx_ + 9, 600 - h_ + 2), RED, w=0)
            p.rect((cx_ - 48, 600, cx_ + 48, 610), (250, 250, 250), r=3, w=0)

    def smell(self, p, t):
        """The smell: a wavy ribbon from the bakery door to his nose (it's what pulls him along)."""
        bs = bowly.state_at(t)
        hx, hy, _ = head(bs)
        nx, ny = hx + 50, hy + 4
        sx0, sy0 = BAKERY_DOOR[0] + 30, BAKERY_DOOR[1] + 120
        for j in range(2):
            pts = []
            for k in range(25):
                u = k / 24
                x = sx0 + (nx - sx0) * u
                y = sy0 + (ny - sy0) * u + 16 * math.sin(u * 9 + t * 4 + j * 2) * (1 - u * 0.6) - 30 * j
                pts.append((x, y))
            p.line(pts, w=6, fill=(255, 236, 200))

    # ---- in front of the characters
    def draw_front(self, p, t):
        bs = bowly.state_at(t)
        w = scene_loc[0]
        for b0, b1 in marks["blow"]:                                         # the blower's paper tongue: TOOT
            if b0 <= t < b1:
                fc = 1 if bs["facing"] >= 0 else -1
                e = math.sin(math.pi * (t - b0) / (b1 - b0))
                mx, my = mouth(bs)
                ln = 30 + 70 * e
                p.line([(mx + 16 * fc, my), (mx + (16 + ln) * fc, my - 6 * e)], w=12, fill=(66, 130, 200))
                p.ell((mx + (16 + ln) * fc - 10, my - 6 * e - 10, mx + (16 + ln) * fc + 10, my - 6 * e + 10),
                      (66, 130, 200), w=0)
        if w == "home":
            HOME_DOOR.draw_front(p, t)
            ph = marks["pidge_hat"]
            if ph and ph[0] <= t < (ph[1] if ph[1] is not None else 1e9):    # Pidge, in a bowler hat
                hx, hy = pidge_head(pidge.state_at(t))
                R._hat(p, hx, hy - 11, R.BOWLY_COLORS)
        elif w == "park":
            sk = marks["sunk"]
            if sk and sk[0] <= t < (sk[1] if sk[1] is not None else 1e9):    # the drift, in front of him
                p.ell((DRIFT[0] - 40, BASE - 70, DRIFT[1] + 40, BASE + 160), SNOWY, w=0)
                p.ell((DRIFT[0] - 60, BASE - 20, DRIFT[1] + 60, BASE + 200), (236, 242, 250), w=0)
            bk = marks["banked"]
            if bk and bk[0] <= t < (bk[1] if bk[1] is not None else 1e9):    # head first in the snow bank
                p.ell((BANK_X - 70, BASE - 150, BANK_X + 170, BASE + 30), SNOWY, w=0)
        elif w == "living":
            LIVING_DOOR.draw_front(p, t)
        for t0, t1, x0, y0, x1, y1, hh, spin, prop, wh in marks["flyers"]:     # things in the air
            if t0 <= t < t1 and wh == w:
                k = (t - t0) / (t1 - t0)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + hh * 4 * k * (1 - k)
                p.rotate(x, y, spin * k)
                R.PROPS[prop](p, x, y, 1, t)
                p.rotate(0, 0, 0)
        self.bubble(p, t, bs)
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

    def bubble(self, p, t, bs):
        """The thought that saves him at the bakery door: the poster."""
        th0, th1 = marks["think"]
        if not (th0 <= t < th1 and scene_loc[0] == "street"):
            return
        hx, hy, _ = head(bs)
        k = t - th0
        if k > 0:
            p.ell((hx - 55, hy - 79, hx - 37, hy - 61), (255, 255, 255), w=0)
        if k > 0.12:
            p.ell((hx - 83, hy - 117, hx - 57, hy - 91), (255, 255, 255), w=0)
        if k > 0.24:
            g = 0.6 + 0.4 * smooth01((k - 0.24) / 0.2)
            cx, cy = hx - 190, hy - 172                    # (low enough to stay in the close shot at the door)
            for dx, dy, rx, ry in ((0, 0, 120, 80), (-80, -22, 62, 52), (84, -24, 64, 54), (-40, -58, 64, 48),
                                   (44, -60, 64, 50), (-76, 32, 54, 42), (78, 34, 56, 42)):
                p.ell((cx + (dx - rx) * g, cy + (dy - ry) * g, cx + (dx + rx) * g, cy + (dy + ry) * g),
                      (255, 255, 255), w=0)
            if g > 0.99:
                self.small_poster(p, cx, cy)

    # ---- on the output frame
    def overlay(self, out, t):
        d = ImageDraw.Draw(out)
        if scene_loc[0] != "living":
            self.snow.draw(d, t)                               # (a gentle snow outdoors, all day long)
        for i0, i1, kind in marks["inserts"]:
            if i0 <= t < i1:
                self.poster(d, kind == "edited")
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "New Year, New Bowly", (t - INTRO) / 0.5)
        if t >= END:
            T.title_card(out, "MR. BOWLY", "See you on Chuckle Street!", (t - END) / 0.5)

    def poster(self, d, edited):
        """Close-up: the resolution."""
        W, H = T.OUT_W, T.OUT_H
        d.rectangle((0, 0, W, H), fill=(52, 66, 110) if not edited else S.WALL)
        d.rectangle((W / 2 - 300, 30, W / 2 + 300, H - 30), fill=(252, 250, 240))
        d.text((W / 2, 96), "MY NEW YEAR'S RESOLUTION:", font=self.font_mid, fill=(80, 80, 92), anchor="mm")
        d.text((W / 2, 190), "GET FIT!", font=self.font_post, fill=RED, anchor="mm")
        cx, cy = W / 2 - 110, 430                                              # a muscly Bowly (his drawing)
        d.ellipse((cx - 60, cy - 20, cx + 60, cy + 130), fill=(232, 85, 62))
        d.ellipse((cx - 40, cy - 100, cx + 40, cy - 20), fill=(250, 214, 176))
        d.ellipse((cx - 44, cy - 112, cx + 44, cy - 96), fill=(40, 42, 62))
        d.rectangle((cx - 26, cy - 140, cx + 26, cy - 104), fill=(40, 42, 62))
        for sd in (-1, 1):
            d.line([(cx + sd * 56, cy + 20), (cx + sd * 110, cy - 30)], fill=(40, 42, 62), width=18)
            d.ellipse((cx + sd * 110 - 26, cy - 62, cx + sd * 110 + 26, cy - 14), fill=(232, 85, 62))
        kx, ky = W / 2 + 140, 440                                              # a cake... crossed out
        d.rounded_rectangle((kx - 70, ky - 40, kx + 70, ky + 50), radius=14, fill=(250, 214, 226))
        d.ellipse((kx - 14, ky - 70, kx + 14, ky - 42), fill=RED)
        d.line([(kx - 100, ky - 90), (kx + 100, ky + 80)], fill=RED, width=14)
        d.line([(kx + 100, ky - 90), (kx - 100, ky + 80)], fill=RED, width=14)
        if edited:                                                             # ...his pen: NEXT YEAR
            d.text((W / 2 + 40, 262), "...NEXT YEAR", font=self.font_hand, fill=(50, 90, 200), anchor="mm")
            d.line([(W / 2 - 200, 300), (W / 2 + 260, 296)], fill=(50, 90, 200), width=6)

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
