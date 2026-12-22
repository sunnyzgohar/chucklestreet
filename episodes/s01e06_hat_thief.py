"""Chuckle Street - MR. BOWLY  S01E06  "Hat Thief"
Goal (first 20 s): his best bowler - breathed on, polished, held up to the light, put on - and Pidge swoops down and
steals it, right off his head. He wants it BACK. (He asks nicely first. Pidge says no.)
Home: a superhero jump (he ends up dangling off the lamp; Pidge is down on the path); creeping up (Pidge turns round:
FREEZE); the broom (Pidge rides it down like a fireman's pole - onto his head: a pigeon in his hat, on his head); a
trail of bread crumbs to his open front door (and a dive); the fishing rod (he gets it back! ...for two seconds); the
ladder from the side of his house (up, down, up, down - and Pidge pecks its foot). Pidge flies off with the hat.
Park: the hat goes to the top of a big old tree. He shakes the tree (the snow comes down on HIM), throws snowballs
(the third bounces off the bowler, into his face), throws a shoe (it stays up there) and the other one (Biscuit runs
off with it, between his legs - a snowball to fetch gets it back), throws Biscuit's stick (into the tree), tries the
icy trunk, stands on Biscuit (who trots off) - and then the low bough: the pull-up he couldn't do on New Year's Day...
he can now. Up there, in his hat: twigs. A nest. An EGG. He puts it back.
Topper: the bough snaps (down come the shoe - on his head - and the stick - Biscuit's best day ever), a lump of snow
lands on his head (a snow bowler: he tips it - SPLAT), and the egg hatches: a chick, half its shell on its head like a
little bowler... and it tips it to him. Home again: a tea cosy for a hat - and Pidge, out for twigs, has seen it.
Attention to detail (owner's rule): doors really open and shut, every prop comes from somewhere we saw (the ladder
still leans on the side of his house, where he left it in Snow Shovel), nobody teleports, and whatever is left
somewhere stays there (the crumbs until they're eaten, the ladder on the path, a shoe in the tree, the broken bough).
    python s01e06_hat_thief.py              full render -> out/s01e06/S01E06_Hat_Thief.mp4
    python s01e06_hat_thief.py --beats      beat sheet
    python s01e06_hat_thief.py --camera     framing check
    python s01e06_hat_thief.py --stills 9,42.5 [--sheet]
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
OUT = ROOT / "out" / "s01e06"
NAME = "S01E06_Hat_Thief"

BASE = S.BASE
# ---- home
LAMP_X, PERCH_Y = float(S.LAMP_X), float(S.PERCH_Y)       # Pidge's lamp: the top of its cap
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")
STAND_X = 560.0                                           # his spot on the path (the ladder leans on the house)
LADDER_HOME = (436.0, float(BASE - 148), 72.0)            # (x, y, spin): against the corner of his house (E2)
LADDER_LAMP = (1422.0, float(BASE - 147), -72.0)          # against the lamppost: foot in the gateway, top on the post
LADDER_DOWN = (1318.0, float(BASE - 6), 0.0)              # flat on the path, where it fell
CRUMBS = [1300.0, 1160.0, 1020.0, 880.0, 740.0, 600.0]    # the bread trail, from the lamp to his front door
CRUMB = (214, 170, 110)
BROOM_X = 1272.0                                          # his broom, leaning on the fence by the gate
ROD_X = 1230.0                                            # where he stands to fish for his hat
ROD_REST = 1140.0                                         # ...and where the rod ends up, in the snow
# ---- park
TREE_X = 900.0                                            # the big old tree
NEST = (TREE_X, 150.0)                                    # the fork at the top: where the hat ends up (crown down)
BOUGH_Y = float(BASE - 330)                               # 370: the low bough, out to the right (= E5's pull-up bar)
BOUGH_TOP = BOUGH_Y - 11.0                                # standing on it
BOUGH_TIP = TREE_X + 235.0
BREAK_X = TREE_X + 150.0                                  # ...where it snaps
HANG_Y = BOUGH_Y + 285.0                                  # his feet, hanging from it (45 px above the snow)
SHOE_SPOT = (TREE_X + 100.0, 214.0)                       # the first shoe, stuck on the upper right branch
SHOE2_X = 470.0                                           # the second shoe lands under the pull-up bar
STICK_SPOT = (TREE_X - 120.0, 254.0)                      # Biscuit's stick, stuck on the left bough
DOG_X = 1120.0                                            # Biscuit under the low bough (the front of his chest)
SNOWY = (247, 249, 253)
BARK = (112, 84, 62)
COSY = (214, 62, 72)


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def spun(shape):
    def draw(p, s, face, t, blink=0.0):
        if not s["visible"]:
            return
        p.rotate(s["x"], s["y"], s["spin"])
        shape(p, s, t)
        p.rotate(0, 0, 0)
    return draw


# ------------------------------------------------------------------ props for this episode
def _ladder(p, s, t):
    """The ladder (lying flat when spin = 0); (x, y) = its middle."""
    x, y = s["x"], s["y"]
    p.rect((x - 150, y - 12, x + 150, y), (176, 128, 74), r=3, w=0)
    for k in range(9):
        rx = x - 140 + k * 35
        p.rect((rx, y - 12, rx + 6, y), (120, 84, 46), r=1, w=0)


def _ladder_carried(p, x, y, fc, t):
    """The ladder, carried flat under his arm, sticking out both ends."""
    p.rect((x - 150, y - 12, x + 150, y), (176, 128, 74), r=3, w=0)
    for k in range(9):
        rx = x - 140 + k * 35
        p.rect((rx, y - 12, rx + 6, y), (120, 84, 46), r=1, w=0)


def _bowler(p, x, y, fc, t):
    R._hat(p, x, y, R.BOWLY_COLORS)


def _shoe(p, x, y, fc, t):
    p.ell((x - 18, y - 10, x + 18, y + 8), R.BOWLY_COLORS["shoe"], w=0)
    p.rect((x - 18, y + 2, x + 18, y + 8), (24, 24, 30), r=3, w=0)


def _twig(p, x, y, fc, t):
    p.line([(x - 6 * fc, y + 2), (x + 30 * fc, y - 4)], w=4, fill=(120, 88, 60))
    p.line([(x + 14 * fc, y - 1), (x + 24 * fc, y - 14)], w=3, fill=(120, 88, 60))


def _bough(p, x, y, fc, t):
    """The broken end of the low bough."""
    p.rect((x - 45, y - 7, x + 45, y + 6), BARK, r=4, w=0)
    p.line([(x - 45, y - 6), (x - 52, y), (x - 45, y + 5)], w=4, fill=(150, 116, 86))


def _lump(p, x, y, fc, t):
    p.ell((x - 34, y - 22, x + 34, y + 22), SNOWY, w=0)


def _stick(p, x, y, fc, t):
    """A stick from under the little tree (Biscuit's): about as long as he is tall."""
    p.line([(x - 34, y + 4), (x + 34, y - 4)], w=6, fill=(120, 88, 60))
    p.line([(x + 6, y - 1), (x + 16, y - 14)], w=4, fill=(120, 88, 60))


def _broom_up(p, x, y, fc, t):
    """His broom, held up bristles-first (a perch at the top: BROOM_TOP above his hand)."""
    p.line([(x, y + 30), (x, y - 160)], w=8, fill=(150, 110, 70))
    p.poly([(x - 14, y - 152), (x + 14, y - 152), (x + 26, y - 196), (x - 26, y - 196)], (222, 186, 96), w=0)
    p.rect((x - 16, y - 160, x + 16, y - 150), (200, 60, 60), r=2, w=0)


def _rod_flat(p, x, y, fc, t):
    """The fishing rod, lying in the snow."""
    p.line([(x - 120, y), (x + 120, y - 6)], w=7, fill=(110, 75, 50))
    p.ell((x - 92, y - 10, x - 72, y + 10), (60, 64, 74), w=0)


for _name, _fn in (("ladder_carried", _ladder_carried), ("bowler", _bowler), ("shoe", _shoe), ("twig", _twig),
                   ("bough", _bough), ("lump", _lump), ("broom_up", _broom_up), ("rod_flat", _rod_flat),
                   ("stick", _stick)):
    R.PROPS[_name] = _fn
BROOM_TOP = 196.0                                         # the top of the bristles, above his hand

# ------------------------------------------------------------------ cast
ep = Episode("HAT THIEF")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=HOME_DOOR.cx, y=float(BASE), visible=0, hat="none")
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=LAMP_X, y=PERCH_Y, facing=-1, visible=1)
biscuit = ep.actor("biscuit", R.draw_biscuit, R.BISCUIT_DEFAULT, x=-320.0, y=float(BASE), visible=0, length=260.0,
                   facing=1)
PROP = dict(x=0.0, y=float(BASE), spin=0.0, visible=0)
ladder = ep.actor("ladder", spun(_ladder), PROP, is_prop=True, visible=1, x=LADDER_HOME[0], y=LADDER_HOME[1],
                  spin=LADDER_HOME[2])
scene_loc = ["home"]

silences, waltzes, galops = [], [], []
beats = {}
marks = dict(loc=[], inserts=[], sprays=[], flyers=[], twinkle=[], crumbs=[], eyes=None, nest_t=None, twigs=[],
             shakes=[], shaken=None, covered=[], face_snow=[], shoe_tree=None, shoes_ground=[], crack=None,
             bough_ground=None, capfall=None, snowhat=None, hat_lift=[], chick=None, chick_tip=None,
             broom_lean=[[0.0, None]], rod_ground=None, cosy=None, cosy_tip=None, pidge_eye=[], peek=None,
             stick_tree=None, sticks_ground=[])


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


def lamp_wide(tt, cut=True):
    wide(tt, cut=cut, cx=1180.0, cy=420.0, zoom=1.15)


def tree_wide(tt, cut=True):
    wide(tt, cut=cut, cx=TREE_X + 40.0, cy=400.0, zoom=1.12)


# ------------------------------------------------------------------ movement helpers
def hold_walk(a, x, speed=110.0, arms=None, rate=12.0):
    a.walk(x, speed=speed, arms=arms or "swing", rate=rate)
    if arms:
        a.set(arms=arms)
    return a


def jog(a, x, speed=165.0, rate=17.0):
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


def pant(a, n=3):
    for _ in range(n):
        ep.cue(a.t, C.sniff(), 0.18)
        a.pose(0.22, sy=1.04).pose(0.22, sy=0.98)
    return a.pose(0.15, sy=1.0)


def hop(b, dx, dur=0.32, h=-26.0):
    """Pidge on foot: one little hop."""
    s = b.st
    b.set(facing=1 if dx >= 0 else -1)
    return b.arc(dur, s["x"] + dx, s["y"], h)


def climb(a, to_x, to_y, dur, notes=None):
    """Up (or down) a ladder or a trunk: hands over hands, feet step by step (a xylophone note a step)."""
    n = max(2, int(dur / 0.2))
    for k in range(n):
        ep.cue(a.t + dur * k / n, C.xylo(C.hz(notes[k % len(notes)]), 0.12) if notes else "tap.wav",
               0.22 if notes else 0.2)
    a.pose(dur, "linear", x=to_x, y=to_y, legs="walk", arms="climb", phase=a.st["phase"] + 10 * dur,
           arm_phase=a.st["arm_phase"] + 10 * dur)
    return a.set(legs="stand", phase=0.0)


def trot(b, to_x, speed=170.0, rate=16.0):
    x0 = b.st["x"]
    dur = max(0.2, abs(to_x - x0) / speed)
    b.set(facing=1 if to_x > x0 else -1)
    return b.pose(dur, "linear", x=to_x, run=b.st["run"] + dur * rate)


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


def throw(a, target, prop, dur, h=-120.0, spin=0.0, windup=0.3):
    """Wind up (arm back over his shoulder)... and THROW whatever is in his hand at target. Returns the landing time."""
    a.pose(windup, "out", arms="toss")
    t0 = a.t
    s_ = a.state_at(t0)
    hx_, hy_ = hand(s_, t0)
    a.set(prop="").pose(0.12, "out", arms="reach")
    ep.cue(t0, "whoosh-short.wav", 0.4)
    return fly(t0, dur, (hx_, hy_), target, prop, h=h, spin=spin)


def scoop(a):
    """Down to the snow: a snowball, patted into shape."""
    A.pick_up(ep, a)
    ep.cue(a.t, C.crunch(2), 0.3)
    a.set(prop="snowball")
    a.pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
    for k in range(2):
        ep.cue(a.t, "tap.wav", 0.25)
        a.pose(0.1, arms="shake").pose(0.1, arms="hold")
    return a


# ================================================================== ACT 1 - HOME: the hat, the snatch, four tries
INTRO, TITLE_END = 3.4, 6.6
loc(0.0, "home")
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
wide(0.0)

OPEN = 7.2
wide(OPEN - 0.8, cut=False, cx=700.0, zoom=1.2, ease_s=0.9)
A.come_out(ep, bowly, HOME_DOOR, t=OPEN, prop="bowler", arms="hold")   # out he comes - his best bowler in his hand
bowly.face(**A.CONTENT).wait(0.2)
hold_walk(bowly, STAND_X, speed=90, arms="hold")
POLISH = beats["his best bowler"] = bowly.t
follow(POLISH - 0.2, cut=False, zoom=1.45, cy=430.0, dx=30.0)
bowly.face(**F(A.BLISS, smile=0.7))
bowly.pose(0.3, arms="sip")                                         # up to his lips: a breath on it... (huff)
ep.cue(bowly.t, C.sniff(1), 0.3)
s_ = bowly.state_at(bowly.t)
mx_, my_ = mouth(s_)
spray(bowly.t, 0.6, mx_ + 24, my_, (20, 90), (-60, -10), n=6, size=8, seed=2, grav=-40.0, col=(232, 238, 248))
bowly.wait(0.4)
bowly.pose(0.25, arms="shake")                                      # ...polish, polish, polish (on his sleeve)
for k in range(4):
    ep.cue(bowly.t + 0.22 * k, C.squeak(), 0.16)
bowly.wait(0.9)
bowly.pose(0.35, "out", arms="reach")                               # ...and holds it up to the light
TWINK = bowly.t + 0.1
marks["twinkle"].append((TWINK, TWINK + 0.7))
ep.cue(TWINK, "bell-ding.wav", 0.45)
bowly.wait(0.9)
later(pidge, TWINK - 0.1)                                           # (up on the lamp, Pidge has seen it too)
pidge.pose(0.25, peck=0.35)
ep.cue(pidge.t, C.boop(700, 1000, 0.08), 0.3)
pidge.wait(0.5).pose(0.2, peck=0.0)
bowly.pose(0.3, arms="tip").set(prop="", hat="on")                  # ...on it goes
ep.cue(bowly.t, C.boop(400, 600, 0.08), 0.4)
bowly.pose(0.2, arms="down")
A.smug_to_camera(ep, bowly, 0.8)

# ---- the snatch
WALK = bowly.t
follow(WALK, cut=False, zoom=1.25, ease_s=0.8)
bowly.face(**F(A.CONTENT, smile=0.5))
for k, n in enumerate(("G5", "E5", "G5", "C6", "A5", "G5")):        # (whistling, off for his walk)
    ep.cue(WALK + 0.3 + 0.32 * k, C.xylo(C.hz(n), 0.25), 0.22)
bowly.walk(900.0, speed=120)
SNATCH = beats["the snatch"] = bowly.t
s_sn = bowly.state_at(SNATCH)
hx_, hy_, _ = head(s_sn)
later(pidge, SNATCH - 0.75)
ep.cue(pidge.t, "whoosh-soft.wav", 0.45)
pidge.set(fly=1, facing=-1).arc(0.75, hx_ + 40.0, hy_ - 52.0, -30, ease_kind="in")   # DIVE, at his head...
pidge.set(carry="hat")                                              # ...SNATCH (by the brim)
ep.cue(SNATCH, "pop-2.wav", 0.5)
ep.cue(SNATCH, C.slide_whistle(500, 1400, 0.6, vibrato=False), 0.35)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.9, -80)                   # ...and back up to the lamp with it
pidge.set(facing=-1, carry="", hat=1)                               # ...where it puts it ON
ep.cue(pidge.t, C.boop(500, 300, 0.1), 0.4)
bowly.walk(980.0, speed=120, hat="none")                            # (two more steps... a draught?)
bowly.face(**F(A.CONTENT, lx=-4, ly=-6)).wait(0.3)
bowly.pose(0.25, arms="tip")                                        # a hand to his head: bare
ep.cue(bowly.t, "tap.wav", 0.35)
bowly.face(**F(A.ALARM, eye=1.35)).wait(0.6)
ep.cue(bowly.t - 0.45, C.record_scratch(), 0.3)
react(bowly.t - 0.7, bowly, 1.3, zoom=1.9, dy=-150.0)
bowly.pose(0.2, arms="down").face(**F(A.ALARM, lx=-8)).wait(0.35).face(**F(A.ALARM, lx=8)).wait(0.35)
bowly.face(**F(A.ALARM, ly=-8, lx=8)).wait(0.3)                     # left... right... UP.
SEEN = beats["Pidge, in HIS hat"] = bowly.t
react(SEEN, pidge, 2.4, zoom=1.8, back=lamp_wide)
later(pidge, SEEN + 0.2)
for k in range(3):                                                  # strutting on the lamp, in a bowler hat
    hop(pidge, 16 if k % 2 == 0 else -16, 0.3, -14)
    ep.cue(pidge.t, C.xylo(C.hz("E6" if k % 2 == 0 else "G6"), 0.12), 0.3)
pidge.set(facing=-1)
A.pidge_coo(ep, pidge, 0.8)
bowly.wait(2.4).face(**F(A.SHEEPISH, ly=-8, lx=6))                  # (ahem. May I...?)
bowly.pose(0.3, arms="reach").wait(0.5)                             # (a hand held out, nicely...)
bowly.pose(0.25, arms="tip").wait(0.4).pose(0.25, arms="reach")     # (...that's MY hat. Please?)
ASK = beats["...asking nicely"] = bowly.t
later(pidge, ASK - 0.2)
for k in range(3):                                                  # (no. No. NO.)
    ep.cue(pidge.t, C.boop(700, 500, 0.06), 0.3)
    pidge.set(facing=1).wait(0.12).set(facing=-1).wait(0.12)
pidge.set(facing=1)                                                 # (...and turns its back on him)
A.pidge_coo(ep, pidge, 0.6)
later(bowly, pidge.t - 0.3).pose(0.2, arms="down").face(**F(A.DETERMINED, ly=-8, lx=6))
ep.cue(bowly.t, C.brass(C.hz("C3"), 0.45), 0.3)                     # (dun!)
bowly.wait(0.6)
later(pidge, bowly.t - 0.3).set(facing=-1)

# ---- try 1: the superhero jump
JUMP = beats["try 1: jump for it"] = bowly.t
follow(JUMP, cut=False, zoom=1.2, cy=420.0, dx=80.0)
bowly.walk(LAMP_X - 110.0, speed=140)                               # (into the gateway, under the lamp)
bowly.set(facing=1).face(**F(A.DETERMINED, ly=-8))
lamp_wide(bowly.t, cut=False)
for k in range(2):                                                  # boing... Pidge just lifts off. Boing...
    t_ = bowly.t
    ep.cue(t_, C.boing(0.25, 340 + 50 * k), 0.4)
    bowly.pose(0.24, "out", lift=60, arms="up").pose(0.24, "in", lift=0)
    later(pidge, t_ + 0.05).set(fly=1).pose(0.22, "out", y=PERCH_Y - 70.0).pose(0.22, "in", y=PERCH_Y).set(fly=0)
    bowly.pose(0.15, arms="down").face(**F(A.ANNOYED, ly=-8)).wait(0.4)
bowly.face(**F(A.DETERMINED, eye=1.2, ly=-8))
bowly.pose(0.35, "out", sy=0.84)                                    # ...a DEEP crouch...
LAUNCH = bowly.t
ep.cue(LAUNCH, C.boing(0.5, 220), 0.55)
ep.cue(LAUNCH, C.slide_whistle(400, 1600, 0.55, vibrato=False), 0.35)
bowly.set(sy=1.08, arms="up").arc(0.6, LAMP_X - 52.0, BASE - 115.0, -260, ease_kind="out")   # ...UP he goes
later(pidge, LAUNCH + 0.05)
A.pidge_fly(ep, pidge, LAMP_X - 80.0, float(BASE), 0.6, -20)       # (Pidge simply steps off - down to the path)
pidge.set(facing=1)
ON_LAMP = beats["...hanging off the lamp"] = bowly.t
ep.cue(ON_LAMP, "impact-wood-light.wav", 0.5)
bowly.set(sy=1.0, arms="climb", arm_phase=0.0).face(**A.SMUG).wait(0.5)   # GOT it! (...the lamp, that is)
bowly.face(**F(A.SMUG, ly=8, lx=-4)).wait(0.3)                      # ...where's the bird?
bowly.face(**F(A.ALARM, ly=8, lx=-6)).wait(0.5)                     # ...down THERE. In his hat.
react(bowly.t - 0.3, pidge, 1.5, zoom=1.8, back=lamp_wide)
later(pidge, bowly.t - 0.2)
A.pidge_coo(ep, pidge, 0.6)
bowly.wait(0.7)
WOB = bowly.t                                                       # (legs kicking: no way up, no way down)
ep.cue(WOB, C.slide_whistle(700, 900, 1.2), 0.25)
bowly.pose(1.2, "linear", legs="walk", phase=bowly.st["phase"] + 30).set(legs="stand", phase=0.0)
FALL1 = bowly.t
ep.cue(FALL1, C.slide_whistle(1300, 300, 0.4, vibrato=False), 0.4)
bowly.arc(0.4, LAMP_X - 130.0, float(BASE), -10, ease_kind="in", arms="up")   # ...and down he drops
THUD1 = bowly.t
ep.cue(THUD1, C.bonk(), 0.7)
ep.cue(THUD1, "dry-thud.wav", 0.5)
ep.shake(THUD1, 10, 0.35)
spray(THUD1, 0.7, LAMP_X - 130.0, BASE - 10, (-200, 200), (-300, -100), n=16, size=9, seed=3)
bowly.pose(0.15, "in", legs="sit", sy=0.85, arms="down").pose(0.25, "back", sy=1.0)
bowly.set(stars=1).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.2)
later(pidge, THUD1 + 0.3)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.8, -60)                   # (back up to the lamp...)
pidge.set(facing=-1)
pidge_laughs(pidge.t, 1.8, back=lamp_wide)
later(bowly, pidge.t).set(stars=0)
A.stand_up(ep, bowly)
bowly.face(**F(A.ANNOYED, ly=-8, lx=6)).wait(0.5)

# ---- try 2: creeping up on it (Pidge turns round: FREEZE)
SNEAK = beats["try 2: creeping up"] = bowly.t
bowly.walk(960.0, speed=140)                                        # (back down the path a little)
later(pidge, bowly.t - 0.5).set(facing=1)                           # (Pidge looks out at the road)
wide(bowly.t, cut=False, cx=1150.0, cy=440.0, zoom=1.15, ease_s=0.6)
bowly.set(facing=1).face(**F(A.SMUG, lx=6))
for k in range(3):
    t_ = bowly.t
    for j in range(3):                                              # tip... toe... tip... (pizzicato)
        ep.cue(t_ + 0.35 * j, C.pizz(C.hz(["C4", "E4", "G4"][j]), 0.3), 0.4)
    bowly.walk(bowly.st["x"] + 105.0, speed=105.0, arms="balance", rate=7.0, bend=16.0)
    TURN = bowly.t
    later(pidge, TURN).set(facing=-1)                               # Pidge turns round...
    ep.cue(TURN, C.boop(900, 700, 0.06), 0.35)
    bowly.set(legs="kick", kick=0.6, arms="balance", bend=0.0)      # ...FREEZE (one foot in the air)
    bowly.face(**F(A.CONTENT, lx=-8, ly=-6))                        # (whistling, looking at the sky)
    for j, n in enumerate(("E6", "C6", "D6")):
        ep.cue(TURN + 0.2 + 0.28 * j, C.xylo(C.hz(n), 0.2), 0.25)
    bowly.wait(1.0 + 0.2 * k)
    later(pidge, bowly.t - 0.1).set(facing=1)                       # ...and back to the road
    bowly.set(legs="stand", kick=0.0).face(**F(A.SMUG, lx=6))
LUNGE = beats["...the lunge"] = bowly.t + 0.2
bowly.face(**F(A.DETERMINED, eye=1.2))
ep.cue(LUNGE, C.slide_whistle(500, 1300, 0.4, vibrato=False), 0.35)
bowly.wait(0.2).arc(0.45, LAMP_X - 62.0, float(BASE - 60), -60, arms="up")   # ...LEAP!
later(pidge, LUNGE + 0.2).set(fly=1).pose(0.25, "out", y=PERCH_Y - 90.0).pose(0.3, "in", y=PERCH_Y).set(fly=0)
HUG = bowly.t                                                       # (Pidge pops up; his arms close on...)
ep.cue(HUG, C.bonk(), 0.75)
ep.cue(HUG, C.clank(), 0.4)
ep.shake(HUG, 12, 0.35)
bowly.set(arms="grip").face(**F(A.ALARM, eye=0.8, lid_l=0.5, lid_r=0.5))   # ...the lamppost. Face first.
bowly.wait(0.5)
ep.cue(bowly.t, C.slide_whistle(900, 400, 0.6), 0.3)
bowly.pose(0.6, "in", y=float(BASE))                                # ...and down it he slides
A.dizzy(ep, bowly, 1.4)
later(pidge, HUG + 0.9)
react(pidge.t, pidge, 2.0, zoom=1.8, back=lamp_wide)
A.pidge_clap(ep, pidge, 4)                                          # (a slow round of applause)
later(bowly, pidge.t).pose(0.2, arms="down")

# ---- try 3: the broom (Pidge rides it down... onto his head)
BROOM = beats["try 3: the broom"] = bowly.t + 0.2
bowly.face(**F(A.CONTENT, lx=-8, ly=4)).wait(0.4)                   # (his broom, against the fence)
bowly.set(idea=1).wait(0.5).set(idea=0)
bowly.walk(BROOM_X + 60.0, speed=130)
bowly.set(facing=-1)
A.pick_up(ep, bowly)
marks["broom_lean"][0][1] = bowly.t
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
bowly.set(prop="broom_up", arms="pick").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
bowly.walk(LAMP_X - 100.0, speed=110, arms="hold")
bowly.set(facing=1, arms="hold").face(**F(A.DETERMINED, ly=-8))
bowly.pose(0.3, "out", arms="up")                                   # up it goes - at the bird
for k in range(2):                                                  # poke... poke
    ep.cue(bowly.t + 0.1, "tap.wav", 0.3)
    bowly.pose(0.15, x=bowly.st["x"] + 10.0).pose(0.15, x=bowly.st["x"] - 10.0)
ON_BROOM = bowly.t
s_b = bowly.state_at(ON_BROOM)
bx_, by_ = hand(s_b, ON_BROOM)
later(pidge, ON_BROOM)
pidge.set(facing=-1).arc(0.4, bx_ + 4.0, by_ - BROOM_TOP, -30)     # Pidge steps ONTO the bristles...
ep.cue(pidge.t, C.boop(600, 800, 0.06), 0.3)
later(bowly, ON_BROOM).face(**F(A.ALARM, ly=-8)).wait(0.9)
ep.cue(pidge.t + 0.3, C.slide_whistle(1200, 500, 0.6, vibrato=False), 0.35)
pidge.wait(0.3).pose(0.6, "in", y=by_ - 40.0)                       # ...slides down the handle (a fireman's pole)...
s_h = bowly.state_at(pidge.t + 0.4)
hx_, hy_, hr_ = head(s_h)
pidge.arc(0.4, hx_, hy_ - hr_ + 6.0, -40).set(facing=1)            # ...and hops onto his head
SIT = beats["...a pigeon on his head"] = pidge.t
ep.cue(SIT, C.boop(500, 380, 0.08), 0.35)
later(bowly, SIT).pose(0.3, arms="hold")
bowly.face(**F(A.CONTENT, ly=-12)).wait(0.7)                        # (...?)
react(SIT + 0.2, bowly, 2.8, zoom=1.85, dy=-190.0, back=lamp_wide)  # (close: his hat back on his head. Sort of.)
bowly.face(**F(A.SMUG)).wait(0.9)
later(pidge, bowly.t)
A.pidge_peck(ep, pidge, 3)                                          # tok tok tok
later(bowly, pidge.t - 0.35).face(**F(A.ALARM, eye=1.35))
ep.cue(bowly.t, C.yip(2, 1000.0), 0.4)                              # OW
bowly.pose(0.2, arms="tip")
later(pidge, bowly.t)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.7, -60)
pidge.set(facing=-1)
bowly.pose(0.25, arms="hold").face(**F(A.ANNOYED, ly=-8)).wait(0.5)
bowly.walk(BROOM_X + 60.0, speed=140, arms="hold")                  # (the broom goes back where it was)
bowly.set(facing=-1)
A.pick_up(ep, bowly)
marks["broom_lean"].append([bowly.t, None])
bowly.set(prop="")
A.straighten(ep, bowly)

# ---- try 4: a trail of bread crumbs, to his open front door
BREAD = beats["try 4: a trail of crumbs"] = bowly.t
bowly.set(idea=1).face(**A.DETERMINED)
ep.cue(bowly.t, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
bowly.wait(0.7).set(idea=0)
follow(bowly.t, cut=False, zoom=1.2, ease_s=0.7)
jog(bowly, HOME_DOOR.cx + 100.0, speed=260, rate=22)               # (back to his front door, quick)
A.go_in(ep, bowly, HOME_DOOR, speed=150)                            # in (the bread bin)...
IN1 = bowly.t
wide(IN1 + 0.1, cx=700.0, zoom=1.15)
ep.cue(IN1 + 0.4, "drop-item.wav", 0.3)
A.come_out(ep, bowly, HOME_DOOR, t=IN1 + 1.2, prop="bread", arms="hold")   # ...and out, with a slice of bread
follow(bowly.t, cut=False, zoom=1.2, ease_s=0.6)
dropped = {}
for i, cx_ in enumerate(reversed(CRUMBS)):                          # from his door to the lamp, crumbling as he goes
    bowly.walk(cx_ - 70.0, speed=150, arms="hold")
    bowly.set(arms="hold")
    bowly.pose(0.15, arms="shake")
    ep.cue(bowly.t, C.crunch(2), 0.25)
    dropped[cx_] = [bowly.t + 0.2, cx_, None]
    spray(bowly.t, 0.3, cx_, BASE - 110, (-30, 30), (0, 60), n=5, size=4, seed=40 + i, grav=1500.0, col=CRUMB)
    bowly.pose(0.15, arms="hold")
marks["crumbs"] = [dropped[c] for c in CRUMBS]                      # (in the order Pidge will eat them)
bowly.set(prop="")                                                  # (the last of the slice)
bowly.face(**F(A.SMUG, ly=-8, lx=6)).wait(0.6)                      # (a look up at the bird: dinner's served)
jog(bowly, HOME_DOOR.cx + 90.0, speed=260, rate=22)                # ...and back to the house, quick
A.go_in(ep, bowly, HOME_DOOR, speed=150, shut=False)                # ...to wait inside, the door wide open
HIDE = beats["the trap"] = bowly.t
marks["eyes"] = [HIDE + 0.4, None]                                  # (two eyes, in the dark hallway)
wide(HIDE, cut=False, cx=830.0, zoom=1.08, ease_s=0.8)
later(pidge, HIDE + 0.6)
A.pidge_fly(ep, pidge, CRUMBS[0] + 60.0, float(BASE), 1.0, -60)     # Pidge (in his hat) comes down for crumb 1
pidge.set(facing=-1)
for i in range(len(CRUMBS) - 1):
    if i:
        hop(pidge, -70.0, 0.3, -22)
        hop(pidge, -70.0, 0.3, -22)
        pidge.set(facing=-1)
    A.pidge_peck(ep, pidge, 1)
    marks["crumbs"][i][2] = pidge.t - 0.14                          # (gone)
hop(pidge, -70.0, 0.3, -22)                                         # ...and on to the last one, by the door
LAST = pidge.t
hop(pidge, -70.0, 0.3, -22)
AMB = beats["the ambush"] = LAST + 0.05
marks["eyes"][1] = AMB
later(bowly, AMB).set(visible=1, x=HOME_DOOR.cx + 20.0, y=float(BASE), facing=1, sx=1.0, sy=1.0)
bowly.face(**F(A.DETERMINED, eye=1.3))
ep.cue(AMB, C.slide_whistle(400, 1100, 0.35, vibrato=False), 0.35)
A.belly_slide(ep, bowly, HOME_DOOR.cx + 130.0, dur=0.4)            # DIVE!
FLAT = bowly.t
ep.cue(FLAT, C.thwump(), 0.6)
spray(FLAT, 0.6, HOME_DOOR.cx + 220.0, BASE - 20, (-160, 160), (-260, -80), n=12, size=8, seed=5)
later(pidge, AMB + 0.25)
ep.cue(pidge.t, C.squeak(), 0.3)
pidge.set(fly=1).arc(0.45, CRUMBS[-1] + 70.0, BASE - 190.0, -30)    # (Pidge pops straight up...)
s_ly = bowly.state_at(FLAT + 0.1)
BACK = bowly_point(s_ly, -66.0, -132.0)
pidge.arc(0.4, BACK[0], BACK[1], -40).set(fly=0, facing=1)          # ...and lands on his back
ep.cue(pidge.t, C.boop(500, 380, 0.08), 0.35)
later(bowly, FLAT).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6, ly=4)).wait(1.0)
A.pidge_coo(ep, pidge, 0.6)
pidge.arc(0.4, CRUMBS[-1] + 60.0, float(BASE), -40).set(facing=-1)  # ...hops down, in front of his nose...
A.pidge_peck(ep, pidge, 1)                                          # ...and has the last crumb
marks["crumbs"][-1][2] = pidge.t - 0.14
later(bowly, pidge.t).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5, ly=2, lx=0)).wait(1.0)   # (a look at us)
later(pidge, bowly.t - 0.6)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.1, -60)                   # (Pidge: back to the lamp)
pidge.set(facing=-1)
A.get_up_from_belly(ep, bowly)
bowly.walk(HOME_DOOR.cx + 70.0, speed=120)                          # (he shuts his front door)
bowly.set(facing=-1).pose(0.2, arms="reach")
HOME_DOOR.set(bowly.t, 0.0, 0.4)
ep.cue(bowly.t + 0.36, "stamp-thud.wav", 0.4)
bowly.wait(0.4).pose(0.2, arms="down")

# ---- try 5: the fishing rod (he gets it back! ...for two seconds)
ROD = beats["try 5: the fishing rod"] = bowly.t + 0.2
bowly.face(**F(A.CONTENT, lx=-4, ly=-4)).wait(0.2)
bowly.set(idea=1).wait(0.5).set(idea=0)
A.go_in(ep, bowly, HOME_DOOR, speed=150)                            # (in again...)
IN2 = bowly.t
ep.cue(IN2 + 0.4, "drop-item.wav", 0.3)
ep.cue(IN2 + 0.8, "impact-wood-light.wav", 0.3)
A.come_out(ep, bowly, HOME_DOOR, t=IN2 + 1.4, prop="rod", arms="rod")   # ...out, with his fishing rod
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.7)
bowly.walk(ROD_X, speed=160, arms="rod")
bowly.set(facing=1, arms="rod").face(**F(A.DETERMINED, ly=-8, lx=4))
lamp_wide(bowly.t, cut=False)
CAST = bowly.t + 0.3
s_r = bowly.state_at(CAST)
rx_, ry_ = hand(s_r, CAST)
TIP_R = (rx_ + 150.0, ry_ - 120.0)                                  # (the rod's tip, as the rig draws it)
pidge_now = pidge.state_at(CAST)
phx, phy = pidge_now["x"] - 27.0, pidge_now["y"] - 59.0             # Pidge's head (facing left)
HOOK = (phx + 52.0, phy - 12.0)                                     # ...the brim of the hat on it
ep.cue(CAST, "whoosh-short.wav", 0.4)
ep.cue(CAST, C.reel(0.5), 0.3)
bowly.wait(0.3).set(line=1, line_x=TIP_R[0], line_y=TIP_R[1] + 40.0)
bowly.pose(0.5, "out", line_x=HOOK[0], line_y=HOOK[1])              # CAST... and the hook catches the brim
HOOKED = beats["...hooked"] = bowly.t
ep.cue(HOOKED, "tick-soft.wav", 0.5)
bowly.face(**F(A.SMUG, ly=-8)).wait(0.4)
later(pidge, HOOKED + 0.3)
for k in range(2):                                                  # (Pidge holds on - a tug of war)
    ep.cue(pidge.t, C.squeak(), 0.25)
    pidge.pose(0.2, x=LAMP_X - 10.0, peck=0.4).pose(0.2, x=LAMP_X, peck=0.0)
for k in range(2):
    ep.cue(bowly.t, C.reel(0.3), 0.35)
    bowly.pose(0.2, lean=-14.0).pose(0.2, lean=-6.0)
YANK = later(bowly, pidge.t).t
bowly.face(**F(A.DETERMINED, eye=1.3)).pose(0.15, lean=-16.0)      # ...YANK!
later(pidge, YANK).set(hat=0)                                       # (off it comes)
ep.cue(YANK, "pop-2.wav", 0.5)
ep.cue(YANK, C.slide_whistle(1400, 500, 0.8, vibrato=False), 0.35)
s_y = bowly.state_at(bowly.t)
hx_, hy_, hr_ = head(s_y)
ONHEAD = (hx_, hy_ - hr_ + 18.0)                                    # (where a hat sits on his head)
fly(bowly.t, 0.8, (phx, phy - 11.0), ONHEAD, "bowler", h=0.0, spin=360)   # ...down the line it whizzes...
bowly.pose(0.8, "linear", line_x=ONHEAD[0] + 30.0, line_y=ONHEAD[1] - 40.0)
ON = beats["...his hat, back on his head!"] = bowly.t
bowly.set(hat="on", line=0, prop="")                                # ...PLOP. On his head. HIS HAT.
fly(ON, 0.4, (rx_, ry_), (ROD_REST, BASE - 8.0), "rod_flat", h=-40, spin=20)   # (the rod goes down in the snow)
marks["rod_ground"] = (ON + 0.4, ROD_REST)
ep.cue(ON, C.boop(400, 600, 0.08), 0.45)
ep.cue(ON + 0.1, C.ta_da(), 0.35)
bowly.pose(0.3, lean=0.0, arms="down").face(**F(A.BLISS, smile=1.0)).wait(0.7)
react(ON + 0.3, bowly, 1.5, zoom=1.8, dy=-150.0, back=lamp_wide)
A.smug_to_camera(ep, bowly, 0.8)
TIPR = bowly.t                                                      # ...he tips it to us...
ep.cue(TIPR + 0.15, C.xylo_run(["G5", "C6"], step=0.09), 0.4)
bowly.set(arms="tip").face(**A.SMUG).pose(0.25, hat_lift=22.0)
RESNATCH = beats["...and gone again"] = bowly.t + 0.15
s_t = bowly.state_at(RESNATCH)
hx_, hy_, hr_ = head(s_t)
later(pidge, RESNATCH - 0.6)
ep.cue(pidge.t, "whoosh-soft.wav", 0.45)
pidge.set(fly=1, facing=-1).arc(0.6, hx_ + 40.0, hy_ - hr_ - 46.0, -30, ease_kind="in")   # ...SWOOP
pidge.set(carry="hat")
bowly.wait(0.15).set(hat="none", hat_lift=0.0)
ep.cue(RESNATCH, "pop-2.wav", 0.5)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.9, -80)
pidge.set(facing=-1, carry="", hat=1)
ep.cue(pidge.t, C.boop(500, 300, 0.1), 0.4)
bowly.wait(1.0)                                                     # (...his hand, still tipping. Nothing.)
silences.append((RESNATCH, RESNATCH + 2.6))
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).wait(1.3)
bowly.pose(0.25, arms="down")

# ---- try 6: the ladder (against the side of his house since Snow Shovel)
LADDER = beats["try 6: the ladder"] = bowly.t + 0.2
bowly.face(**F(A.CONTENT, lx=8, ly=2)).wait(0.3)
bowly.set(idea=1).wait(0.5).set(idea=0)
bowly.walk(LADDER_HOME[0] + 80.0, speed=120)
bowly.set(facing=-1)
A.pick_up(ep, bowly)
ep.cue(bowly.t, "impact-wood-light.wav", 0.35)
ladder.at(bowly.t).set(visible=0)
bowly.set(prop="ladder_carried", arms="carry").pose(0.3, "back", bend=0.0, sy=1.0)
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.8)
bowly.walk(LADDER_LAMP[0] - 90.0, speed=175, arms="carry")         # ...over to the lamppost
bowly.set(arms="carry", facing=1)
bowly.pose(0.35, arms="up")                                         # ...and up against the post it goes
bowly.set(prop="")
ladder.at(bowly.t).set(visible=1, x=LADDER_LAMP[0], y=LADDER_LAMP[1], spin=LADDER_LAMP[2])
ep.cue(bowly.t, "impact-wood-light.wav", 0.5)
bowly.pose(0.25, arms="down")
wide(bowly.t, cut=False, cx=1250.0, cy=420.0, zoom=1.12, ease_s=0.6)


def lad_x(y):
    """His feet on the ladder at height y (it leans from the gateway up to the post; he's on its near side)."""
    return 1376.0 + 92.0 * (696.0 - y) / 286.0 - 26.0


TOP_Y = 470.0
bowly.walk(lad_x(BASE), speed=80)
bowly.set(facing=1).face(**F(A.DETERMINED, ly=-8))
UP_NOTES, DOWN_NOTES = ["C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6"], ["C6", "B5", "A5", "G5", "F5", "E5", "D5", "C5"]
for i, d in enumerate((1.6, 1.2, 0.9, 0.7, 0.5)):                   # up... (Pidge drops down) down... (Pidge goes up)
    up = i % 2 == 0
    y1 = TOP_Y if up else float(BASE)
    climb(bowly, lad_x(y1), y1, d, UP_NOTES if up else DOWN_NOTES)
    there = bowly.t
    later(pidge, there - 0.25)
    if up:
        A.pidge_fly(ep, pidge, 1250.0, float(BASE), 0.5, -40)       # ...just as he gets there, off it goes
        pidge.set(facing=1)
        bowly.pose(0.2, arms="reach").face(**F(A.ALARM, ly=8, lx=-4)).wait(0.25)
    else:
        A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.45, -40)
        pidge.set(facing=-1)
        bowly.pose(0.15, arms="reach").face(**F(A.ANNOYED, ly=-8, lx=4)).wait(0.2)
    bowly.set(arms="climb")
bowly.face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55))                  # (at the top. Again. Puffed.)
pant(bowly, 2)
later(pidge, bowly.t - 0.6)
for k in range(2):
    hop(pidge, 33.0, 0.3, -18)                                      # (Pidge, down on the path, to the ladder's foot)
pidge.set(facing=1)
A.pidge_peck(ep, pidge, 2)                                          # ...peck. Peck.
SLIDE = beats["...the ladder goes"] = pidge.t
ep.cue(SLIDE, C.scrape(0.5), 0.5)
ladder.at(SLIDE).pose(0.55, "in", x=LADDER_DOWN[0], y=LADDER_DOWN[1], spin=0.0)   # its foot slides out...
ep.cue(SLIDE + 0.55, C.clank(), 0.6)
ep.cue(SLIDE + 0.55, "impact-wood-light.wav", 0.6)
ep.shake(SLIDE + 0.55, 10, 0.3)
spray(SLIDE + 0.55, 0.6, LADDER_DOWN[0], BASE - 8, (-220, 220), (-200, -60), n=14, size=7, seed=8)
pidge.set(fly=1).arc(0.4, 1120.0, float(BASE), -50).set(fly=0, facing=1)   # (Pidge hops clear)
later(bowly, SLIDE).set(arms="grip", x=LAMP_X - 60.0).face(**F(A.ALARM, eye=1.35))   # ...he grabs the post
bowly.wait(1.2)
ep.cue(bowly.t, C.slide_whistle(1000, 300, 1.3), 0.3)
ep.cue(bowly.t, C.squeak(), 0.25)
bowly.pose(1.3, "in", y=float(BASE))                                # ...and slides all the way down it
ep.cue(bowly.t, "dry-thud.wav", 0.4)
bowly.pose(0.2, arms="down")
A.deadpan(ep, bowly, 1.2)
later(pidge, bowly.t - 1.0)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 0.8, -60)
pidge.set(facing=-1)
pidge_laughs(pidge.t, 1.8, back=lamp_wide)

# ---- Pidge has had enough fun: off it goes, with the hat
GONE = beats["off it flies, with his hat"] = pidge.t + 0.3
later(pidge, GONE).set(hat=0, carry="hat")
A.pidge_fly(ep, pidge, 1760.0, 100.0, 1.6, -40)                     # (over the rooftops...)
pidge.set(visible=0, carry="")
later(bowly, GONE + 0.2).face(**F(A.ALARM, ly=-8, lx=6)).wait(0.6)
bowly.face(**A.DETERMINED)
CHASE = bowly.t
galops.append((CHASE, CHASE + 9.0))
follow(CHASE, cut=False, zoom=1.2, ease_s=0.6)
jog(bowly, 1760.0, speed=220, rate=20)                              # after it! (over the ladder, out of the gate)
LEAVE = bowly.t

# ================================================================== ACT 2 - CHUCKLE PARK: the big old tree
PARK_T = beats["Chuckle Park: the big tree"] = LEAVE + 0.2
loc(PARK_T, "park")
ladder.at(max(ladder.t, PARK_T)).set(visible=0)                     # (it stays at home, flat on his path)
tree_wide(PARK_T)
later(pidge, PARK_T).set(visible=1, x=-100.0, y=100.0, carry="hat", hat=0)
A.pidge_fly(ep, pidge, NEST[0] - 4.0, NEST[1] + 2.0, 2.0, -50)      # across the park, to the top of the big tree
NESTED = pidge.t
pidge.set(carry="", facing=1)                                       # ...the hat goes in the fork, crown down...
marks["nest_t"] = NESTED
ep.cue(NESTED, C.boop(400, 300, 0.1), 0.4)
pidge.pose(0.3, y=NEST[1] + 6.0)                                    # ...and in it sits
later(bowly, PARK_T + 0.9).set(x=-120.0, y=float(BASE), facing=1)
jog(bowly, TREE_X - 170.0, speed=210, rate=20)
bowly.pose(0.3, "out", bend=26.0, arms="hips")
pant(bowly, 3)
bowly.pose(0.3, bend=0.0, arms="down")
bowly.face(**F(A.CONTENT, lx=-8)).wait(0.5).face(**F(A.CONTENT, lx=8)).wait(0.5)   # (where's it gone...?)
bowly.set(facing=-1).wait(0.5).set(facing=1).face(**F(A.ANNOYED, lx=4)).wait(0.4)   # (behind him? no...)
later(pidge, bowly.t - 0.2)
A.pidge_coo(ep, pidge, 0.6)                                         # (coo. From up above.)
bowly.face(**F(A.ALARM, ly=-6)).wait(0.3)
LOOK = bowly.t
bowly.face(**F(A.CONTENT, ly=-8, lx=4))
ep.shot(LOOK, "move", cut=True, cx=TREE_X - 80.0, cy=560.0, zoom=1.5, to=(TREE_X - 20.0, 300.0, 1.5), dur=2.2)
ep.cue(LOOK, C.slide_whistle(400, 1200, 2.0, vibrato=False), 0.2)  # (up... up... the trunk...)
later(pidge, LOOK + 1.6)
A.pidge_coo(ep, pidge, 0.8)
bowly.wait(2.6)
tree_wide(bowly.t)
bowly.face(**F(A.ANNOYED, ly=-8, lx=4)).wait(0.5)

# ---- shaking the tree (the snow comes down on HIM)
SHAKE = beats["shaking the tree"] = bowly.t
bowly.walk(TREE_X + 62.0, speed=120)
bowly.set(facing=-1).pose(0.25, arms="climb")                       # arms round the trunk...
bowly.face(**F(A.DETERMINED, eye=1.2))
S0 = bowly.t
for k in range(6):                                                  # ...and SHAKE
    ep.cue(bowly.t, C.creak(0.2), 0.25)
    bowly.pose(0.08, x=TREE_X + 56.0).pose(0.08, x=TREE_X + 66.0)
marks["shakes"].append((S0, bowly.t))
later(pidge, S0)
for k in range(4):                                                  # (Pidge rides it out)
    pidge.pose(0.12, x=NEST[0] - 10.0).pose(0.12, x=NEST[0] + 2.0)
DUMP = bowly.t + 0.1
marks["shaken"] = DUMP
spray(DUMP, 0.8, TREE_X + 120.0, BOUGH_Y - 16, (-90, 90), (0, 140), n=26, size=14, seed=21, grav=1400.0)
spray(DUMP, 0.8, TREE_X + 70.0, 240.0, (-60, 60), (0, 120), n=16, size=12, seed=22, grav=1400.0)
ep.cue(DUMP + 0.35, C.thwump(), 0.7)
ep.cue(DUMP + 0.35, C.poof(), 0.4)
marks["covered"].append([DUMP + 0.35, None])                        # a heap of snow - with him inside it
bowly.wait(0.35).set(arms="down")
silences.append((DUMP + 0.35, DUMP + 2.8))
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.8)          # (two eyes blink in the heap)
pidge_laughs(DUMP + 1.2, 1.6, back=tree_wide)
for k in range(3):                                                  # he shakes himself out of it
    ep.cue(bowly.t, C.crunch(2), 0.3)
    bowly.pose(0.12, sx=0.9).pose(0.12, sx=1.0)
marks["covered"][-1][1] = bowly.t
spray(bowly.t, 0.8, TREE_X + 62.0, BASE - 160, (-280, 280), (-360, -60), n=24, size=12, seed=23)
bowly.face(**F(A.ANNOYED, ly=-8)).wait(0.5)

# ---- snowballs
BALLS = beats["snowballs"] = bowly.t
bowly.walk(TREE_X + 180.0, speed=110)
bowly.set(facing=-1)
scoop(bowly).face(**F(A.DETERMINED, ly=-8))                         # 1: ...short. SPLAT on the trunk.
land = throw(bowly, (TREE_X + 14.0, 330.0), "snowball", 0.45, h=-70)
ep.cue(land, C.poof(), 0.45)
spray(land, 0.5, TREE_X + 14.0, 330.0, (-120, 120), (-160, 60), n=10, size=7, seed=24)
bowly.wait(0.4).pose(0.2, arms="down").face(**F(A.ANNOYED, ly=-8)).wait(0.3)
scoop(bowly).face(**F(A.DETERMINED, eye=1.2, ly=-8))                # 2: harder... right over the top
land = throw(bowly, (-140.0, 60.0), "snowball", 1.0, h=-240, windup=0.4)
ep.cue(land + 0.6, C.clank(), 0.35)                                 # (...somewhere, a dustbin lid)
bowly.wait(0.5).face(**F(A.CONTENT, lx=-8, ly=-8)).wait(0.6).face(**F(A.SHEEPISH, lx=-6)).wait(0.6)
bowly.pose(0.2, arms="down")
scoop(bowly).face(**F(A.DETERMINED, ly=-8))                         # 3: BULLSEYE...
land = throw(bowly, (NEST[0] + 16.0, NEST[1] + 36.0), "snowball", 0.55, h=-60)
later(pidge, land - 0.35).pose(0.15, y=NEST[1] + 26.0)              # (Pidge ducks into the hat)
ep.cue(land, C.boing(0.4, 500), 0.55)                               # ...BOING off the bowler (they're hard)...
s_ = bowly.state_at(land + 0.45)
hx_, hy_, _ = head(s_)
back_at = fly(land, 0.45, (NEST[0] + 16.0, NEST[1] + 36.0), (hx_, hy_), "snowball", h=-40)
ep.cue(back_at, C.poof(), 0.5)                                      # ...and straight back, into his face
ep.cue(back_at, "impact-soft-2.wav", 0.5)
marks["face_snow"].append([back_at, None])
later(pidge, land + 0.2).pose(0.2, y=NEST[1] + 6.0)
later(bowly, back_at).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(1.0)
pidge_laughs(back_at + 0.6, 1.6, back=lambda tt: follow(tt, cut=True, zoom=1.35, cy=450.0, dx=-40.0))
for k in range(3):                                                  # (wipe, wipe)
    bowly.pose(0.15, arms="sip").pose(0.15, arms="down")
marks["face_snow"][-1][1] = bowly.t
bowly.face(**F(A.ANNOYED, ly=-8)).wait(0.4)

# ---- (meanwhile, Pidge fetches a twig)
TW1 = beats["(Pidge: a twig)"] = later(pidge, bowly.t - 0.2).t
A.pidge_fly(ep, pidge, 1760.0, 80.0, 1.2, -40)
pidge.set(visible=0).wait(0.9).set(visible=1, carry="twig")
A.pidge_fly(ep, pidge, NEST[0] - 4.0, NEST[1] + 2.0, 1.2, -40)
pidge.set(carry="", facing=1)
marks["twigs"].append(pidge.t)
ep.cue(pidge.t, "tick-soft.wav", 0.4)
pidge.pose(0.3, y=NEST[1] + 6.0)

# ---- a shoe... and the other shoe (and Biscuit)
SHOES = beats["a shoe"] = bowly.t
tree_wide(SHOES, cut=False)
bowly.face(**F(A.CONTENT, ly=8)).wait(0.3)                          # (a look at his feet...)
bowly.set(idea=1).wait(0.5).set(idea=0)
A.pick_up(ep, bowly)                                                # ...off comes a shoe
ep.cue(bowly.t, "pop-1.wav", 0.4)
bowly.set(socks=2, prop="shoe").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
bowly.face(**F(A.DETERMINED, ly=-8))
land = throw(bowly, SHOE_SPOT, "shoe", 0.7, h=-120, spin=540)
marks["shoe_tree"] = [land, None]                                   # ...and up there it stays
ep.cue(land, "impact-wood-light.wav", 0.45)
bowly.wait(0.6).face(**F(A.ALARM, ly=-8, lx=-4)).wait(0.7)
bowly.pose(0.2, arms="down").face(**F(A.DETERMINED, eye=1.2, ly=-8))
A.pick_up(ep, bowly)                                                # ...the other shoe, then
ep.cue(bowly.t, "pop-1.wav", 0.4)
bowly.set(socks=1, prop="shoe").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
land = throw(bowly, (SHOE2_X, BASE - 10.0), "shoe", 1.2, h=-460, spin=-900, windup=0.45)   # ...over EVERYTHING
marks["shoes_ground"].append([land, SHOE2_X, None])
ep.cue(land, "dry-thud.wav", 0.35)
spray(land, 0.4, SHOE2_X, BASE - 10, (-80, 80), (-120, -40), n=6, size=6, seed=25)
bowly.wait(0.3).face(**F(A.ALARM, lx=-8)).wait(0.5)
BISC = beats["Biscuit"] = land + 0.6
later(biscuit, BISC).set(visible=1, x=-300.0, facing=1, wag=1)
trot(biscuit, SHOE2_X - 26.0, speed=260)                            # (the neighbour's dog, out for a run)
biscuit.pose(0.2, sniff=1.0).set(carry="shoe").pose(0.2, sniff=0.0)   # ...sniff... MINE.
GRAB = biscuit.t
marks["shoes_ground"][-1][2] = GRAB - 0.2
ep.cue(GRAB - 0.2, C.yip(1, 700.0), 0.35)
follow(GRAB - 0.6, cut=False, zoom=1.25, cy=450.0, dx=-120.0)
later(bowly, BISC + 0.6).face(**F(A.ALARM, eye=1.3, lx=-8))
bowly.set(facing=-1)
COLD = bowly.t                                                      # (in his socks, in the snow: ow, ow, ow)
for k in range(5):
    ep.cue(COLD + 0.45 * k, C.yip(1, 1100.0 - 40 * k), 0.22)
bowly.walk(SHOE2_X + 170.0, speed=180, arms="balance", rate=22)
bowly.set(arms="reach").face(**F(A.CONTENT, smile=0.4))             # good boy... give...
bowly.wait(0.3)
DASH = beats["...between his legs"] = later(biscuit, bowly.t).t
ep.cue(DASH, C.slide_whistle(600, 1300, 0.5, vibrato=False), 0.3)
trot(biscuit, 1350.0, speed=420, rate=24)                           # ZOOM - right between his legs
later(bowly, DASH + 0.4)
ep.cue(bowly.t, "paper-rip.wav", 0.5)                               # (RRRIP)
bowly.face(**F(A.ALARM, eye=1.35)).pose(0.18, "out", legs="splits", splay=0.9, arms="up")
bowly.wait(0.7).face(**F(A.SHEEPISH, ly=6)).wait(0.6)
bowly.pose(0.3, "back", legs="stand", splay=0.0, arms="down")
biscuit.set(facing=-1)                                              # (at the far end, tail going: come ON then!)
biscuit.pose(0.25, sniff=0.5).pose(0.25, sniff=0.0)
ep.cue(biscuit.t, C.yip(1, 900.0), 0.3)
bowly.set(facing=1)
for k in range(4):
    ep.cue(bowly.t + 0.4 * k, C.yip(1, 1080.0 - 30 * k), 0.2)
bowly.walk(1060.0, speed=170, arms="balance", rate=22)              # (ow, ow, ow - after him)
BACK2 = later(biscuit, bowly.t - 0.8).t
trot(biscuit, SHOE2_X - 26.0, speed=420, rate=24)                   # ...and ZOOM, back the other way
biscuit.set(facing=1, wag=0)
later(bowly, BACK2 + 0.3)
for k in range(2):                                                  # (which way did he go?)
    bowly.set(facing=-1).wait(0.2).set(facing=1).wait(0.2)
bowly.set(facing=-1)
for k in range(5):
    ep.cue(bowly.t + 0.45 * k, C.yip(1, 1100.0 - 40 * k), 0.22)
bowly.walk(SHOE2_X + 170.0, speed=180, arms="balance", rate=22)
bowly.set(arms="reach").face(**F(A.CONTENT, smile=0.2))             # ...give. GIVE.
later(biscuit, bowly.t).set(facing=1)
ep.cue(bowly.t + 0.1, C.motor(0.6, 70.0, 1.8), 0.25)                # grrrrr.
biscuit.pose(0.3, sniff=0.6).pose(0.3, sniff=0.0)
bowly.wait(0.3).face(**F(A.ALARM, eye=1.2)).pose(0.2, arms="up")    # (hands up: fine, fine)
backpedal(bowly, SHOE2_X + 240.0, speed=140)
bowly.pose(0.2, arms="down").face(**F(A.CONTENT, lx=-6)).wait(0.3)
bowly.set(idea=1).wait(0.5).set(idea=0)
scoop(bowly)                                                        # ...a snowball. Want it? WANT IT?
bowly.pose(0.3, arms="reach").face(**F(A.SMUG, lx=-6))
later(biscuit, bowly.t).set(wag=1)
for k in range(2):
    ep.cue(biscuit.t, C.yip(1, 900.0), 0.3)
    biscuit.pose(0.15, lift=14.0).pose(0.15, lift=0.0)
bowly.set(facing=1, arms="hold")
land = throw(bowly, (1340.0, BASE - 10.0), "snowball", 0.9, h=-260, windup=0.35)   # ...FETCH!
spray(land, 0.5, 1340.0, BASE - 10, (-160, 160), (-220, -60), n=12, size=8, seed=26)
ep.cue(land, C.poof(), 0.4)
later(biscuit, land - 0.7).set(carry="")                            # (drops the shoe...)
marks["shoes_ground"].append([biscuit.t, biscuit.st["x"] + 30.0, None])
ep.cue(biscuit.t, "dry-thud.wav", 0.3)
trot(biscuit, 1300.0, speed=320)                                    # ...and off after the snowball
biscuit.pose(0.25, sniff=1.0)
for k in range(2):                                                  # (...where did it go?)
    biscuit.set(facing=-1).wait(0.35).set(facing=1).wait(0.35)
biscuit.pose(0.2, sniff=0.0)
later(bowly, land + 0.2).set(facing=-1)
bowly.walk(marks["shoes_ground"][-1][1] + 60.0, speed=170, arms="balance", rate=20)   # (ow, ow) the shoe!
A.pick_up(ep, bowly)
marks["shoes_ground"][-1][2] = bowly.t
ep.cue(bowly.t, "pop-1.wav", 0.4)
bowly.set(socks=2)                                                  # ...back on (one sock still showing)
A.straighten(ep, bowly)
A.smug_to_camera(ep, bowly, 0.8)
later(biscuit, bowly.t - 1.2)
trot(biscuit, 1690.0, speed=280)                                    # (Biscuit: off to the little tree...)
biscuit.pose(0.2, sniff=1.0).set(carry="stick").pose(0.2, sniff=0.0)   # ...a stick!
STICK = beats["...a stick"] = biscuit.t
trot(biscuit, bowly.st["x"] + 130.0, speed=300)                     # ...back to Bowly with it
biscuit.set(facing=-1).pose(0.2, sniff=0.8).set(carry="")           # ...drops it at his feet
marks["sticks_ground"].append([biscuit.t, bowly.st["x"] + 94.0, None])
ep.cue(biscuit.t, "impact-wood-light.wav", 0.3)
biscuit.pose(0.2, sniff=0.0).set(wag=1)
for k in range(2):                                                  # (throw it! throw it!)
    ep.cue(biscuit.t, C.yip(1, 950.0), 0.3)
    biscuit.pose(0.15, lift=14.0).pose(0.15, lift=0.0)
later(bowly, biscuit.t).set(facing=1).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(0.5)   # (...fine)
A.pick_up(ep, bowly)
marks["sticks_ground"][-1][2] = bowly.t
bowly.set(prop="stick").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
land = throw(bowly, STICK_SPOT, "stick", 0.7, h=-160, spin=720, windup=0.3)   # ...FETCH! (up it goes...)
marks["stick_tree"] = [land, None]                                  # ...and stays. In the tree.
ep.cue(land, "impact-wood-light.wav", 0.45)
later(biscuit, land - 0.5).set(facing=1)
biscuit.wait(0.6)
ep.cue(biscuit.t, C.yip(1, 520.0), 0.3)                             # (...whimper)
trot(biscuit, TREE_X - 190.0, speed=160)                            # (Biscuit: under the tree, looking up)
biscuit.pose(0.3, sniff=0.0, wag=0)
later(bowly, land + 0.3).face(**F(A.SHEEPISH, ly=-6, lx=6)).pose(0.25, arms="shrug").wait(0.7)
bowly.pose(0.2, arms="down")

# ---- the icy trunk
CLIMB = beats["climbing the icy trunk"] = bowly.t + 0.2
follow(CLIMB, cut=False, zoom=1.25, cy=430.0, dx=40.0)
bowly.walk(TREE_X - 64.0, speed=120)
bowly.set(facing=1).face(**F(A.DETERMINED, ly=-8))
for k in range(3):
    climb(bowly, TREE_X - 64.0, BASE - 90.0 - 45.0 * k, 0.9 + 0.3 * k, UP_NOTES)   # up... a bit further each time
    bowly.face(**F(A.SMUG, lx=4)).wait(0.35)
    ep.cue(bowly.t, C.slide_whistle(900, 300, 0.45 + 0.1 * k), 0.35)
    ep.cue(bowly.t, C.squeak(), 0.25)
    bowly.face(**F(A.ALARM, eye=1.3)).pose(0.45 + 0.1 * k, "in", y=float(BASE))   # ...ZZZIP. (it's ice)
    if k < 2:
        bowly.face(**F(A.ANNOYED, ly=-8)).wait(0.35)
ep.cue(bowly.t, "dry-thud.wav", 0.4)
bowly.pose(0.15, "in", legs="sit", sy=0.88, arms="down").pose(0.25, "back", sy=1.0)   # (...the third time, he sits)
later(biscuit, bowly.t + 0.2)
biscuit.pose(0.3, sniff=0.5).pose(0.3, sniff=0.0)                   # (Biscuit thinks it's a game)
A.deadpan(ep, bowly, 1.0)

# ---- (meanwhile, twig number two)
later(pidge, CLIMB + 1.5)
A.pidge_fly(ep, pidge, 1760.0, 70.0, 1.2, -40)
pidge.set(visible=0).wait(0.9).set(visible=1, carry="twig")
A.pidge_fly(ep, pidge, NEST[0] - 4.0, NEST[1] + 2.0, 1.2, -40)
pidge.set(carry="", facing=1)
marks["twigs"].append(pidge.t)
ep.cue(pidge.t, "tick-soft.wav", 0.4)
pidge.pose(0.3, y=NEST[1] + 6.0)

# ---- Biscuit: a step up
STEP_UP = beats["Biscuit: a step up"] = max(bowly.t, pidge.t) + 0.2
later(bowly, STEP_UP)
A.stand_up(ep, bowly)
bowly.face(**F(A.CONTENT, lx=8, ly=-8)).wait(0.5)                   # (that bough... too high)
bowly.face(**F(A.CONTENT, lx=-8, ly=4)).wait(0.3)                   # (...BISCUIT)
for k, n in enumerate(("G6", "E6")):                                # (a whistle: here, boy!)
    ep.cue(bowly.t + 0.15 * k, C.xylo(C.hz(n), 0.2), 0.35)
later(biscuit, bowly.t + 0.3)
trot(biscuit, DOG_X, speed=220)                                     # (under the bough he trots)
biscuit.set(facing=1, wag=1)
bowly.walk(DOG_X - 130.0, speed=120)
bowly.set(facing=1)
ep.cue(bowly.t, C.boing(0.25, 380), 0.35)
bowly.arc(0.35, DOG_X - 130.0, float(BASE - 66), -40)               # ...up onto his back
bowly.set(arms="balance").face(**A.SMUG).wait(0.5)
bowly.pose(0.3, arms="up").face(**F(A.DETERMINED, ly=-8)).wait(0.3)   # ...reach... nearly...
later(biscuit, bowly.t)
biscuit.pose(0.25, sniff=1.0).pose(0.25, sniff=0.0)                 # (sniff - something, over there)
ep.cue(biscuit.t, C.yip(1, 800.0), 0.3)
RIDE = beats["...Biscuit trots off"] = biscuit.t
trot(biscuit, DOG_X + 260.0, speed=150, rate=12)                    # ...and off he trots. With Bowly on board.
HALT = biscuit.t
later(bowly, RIDE).face(**F(A.ALARM, eye=1.3)).set(arms="windmill")
ep.cue(RIDE, C.slide_whistle(700, 900, HALT - RIDE), 0.25)
bowly.pose(HALT - RIDE, "linear", x=DOG_X + 130.0, arm_phase=bowly.st["arm_phase"] + 6.0)   # (surfing)
ep.cue(HALT, C.record_scratch(), 0.3)                               # ...Biscuit stops. Bowly doesn't.
bowly.arc(0.45, DOG_X + 330.0, float(BASE), -60, arms="up")
ep.cue(bowly.t, "dry-thud.wav", 0.5)
ep.cue(bowly.t, C.bonk(), 0.5)
spray(bowly.t, 0.6, DOG_X + 330.0, BASE - 10, (-180, 180), (-260, -80), n=14, size=9, seed=29)
bowly.pose(0.15, "in", legs="sit", sy=0.85, arms="down").pose(0.25, "back", sy=1.0)
ep.cue(bowly.t, C.slide_whistle(600, 300, 0.7), 0.25)
bowly.pose(0.7, "out", x=DOG_X + 420.0)                             # (...on the frozen pond, still going)
A.deadpan(ep, bowly, 1.1)
later(biscuit, bowly.t - 1.0)
trot(biscuit, TREE_X - 260.0, speed=200)                            # (Biscuit wanders back to watch)
biscuit.set(facing=1, wag=1)

# ---- the low bough: the pull-up he couldn't do on New Year's Day
PULL = beats["the pull-up (he can do one now)"] = bowly.t + 0.2
later(bowly, PULL)
A.stand_up(ep, bowly)
bowly.face(**F(A.CONTENT, lx=-8, ly=-8)).wait(0.5)                  # ...that bough. Like the bar, on New Year's Day.
bowly.walk(TREE_X + 120.0, speed=140)
bowly.set(facing=-1).face(**F(A.DETERMINED, ly=-8))
wide(bowly.t, cut=False, cx=TREE_X + 80.0, cy=380.0, zoom=1.3, ease_s=0.6)
for k in range(2):                                                  # boing... just short. Boing...
    ep.cue(bowly.t, C.boing(0.25, 340 + 40 * k), 0.35)
    bowly.pose(0.22, "out", lift=30, arms="up").pose(0.22, "in", lift=0)
    bowly.face(**F(A.ANNOYED, ly=-8)).wait(0.3).pose(0.15, arms="down")
bowly.face(**F(A.DETERMINED, ly=-8)).wait(0.2)
ep.cue(bowly.t, C.boing(0.3, 420), 0.4)
bowly.arc(0.35, TREE_X + 120.0, HANG_Y, -30, arms="up")             # ...and hangs (feet off the snow)
HANG = bowly.t
ep.cue(HANG, "impact-soft-2.wav", 0.4)
for k in range(2):                                                  # heave... (nothing, like last time)... heave...
    ep.cue(bowly.t, C.creak(0.5), 0.3)
    bowly.face(**F(A.DETERMINED, eye=1.25, smile=-0.4)).pose(0.6, "inout", y=HANG_Y - 12 - 8 * k, sy=0.97)
    bowly.pose(0.4, "inout", y=HANG_Y, sy=1.0)
later(biscuit, bowly.t - 0.6)
for k in range(2):                                                  # (Biscuit: come ON!)
    ep.cue(biscuit.t, C.yip(1, 900.0), 0.3)
    biscuit.pose(0.15, lift=14.0).pose(0.15, lift=0.0)
UP = beats["...UP!"] = bowly.t + 0.1
ep.cue(UP, C.creak(0.7), 0.3)
bowly.face(**F(A.DETERMINED, eye=1.3, smile=-0.5)).pose(0.9, "out", y=BOUGH_Y + 176.0, arms="push", sy=0.98)
ep.cue(bowly.t, C.xylo_run(["C5", "E5", "G5", "C6", "E6"], step=0.07), 0.4)
ep.cue(bowly.t + 0.3, C.ta_da(), 0.45)
bowly.face(**F(A.BLISS, smile=0.9)).wait(0.7)                       # (HE DID ONE!)
wide(bowly.t - 0.4, cut=False, cx=TREE_X + 60.0, cy=300.0, zoom=1.3, ease_s=0.9)   # (up with him)
bowly.pose(0.5, "out", y=BOUGH_TOP, legs="kneel")                   # ...and up onto the bough
bowly.pose(0.3, legs="stand", arms="balance", sy=1.0)
bowly.pose(0.3, arms="up").face(**F(A.BLISS, smile=1.0))            # (arms up: THE CHAMPION)
ep.cue(bowly.t, C.cymbal(0.9), 0.2)
later(biscuit, bowly.t)
for k in range(2):                                                  # (Biscuit cheers)
    ep.cue(biscuit.t, C.yip(1, 950.0), 0.3)
    biscuit.pose(0.15, lift=14.0).pose(0.15, lift=0.0)
bowly.wait(0.4).face(**F(A.ALARM, eye=1.3))
ep.cue(bowly.t, C.slide_whistle(700, 900, 0.8), 0.25)
for k in range(2):                                                  # (whoa... whoa...)
    bowly.pose(0.22, lean=9.0, arms="balance").pose(0.22, lean=-9.0)
bowly.pose(0.2, lean=0.0)
A.smug_to_camera(ep, bowly, 0.9)

# ---- face to face. And in the hat: a nest. An EGG.
bowly.face(**F(A.DETERMINED, lx=-6))
bowly.pose(0.6, "inout", x=TREE_X + 100.0, arms="balance")          # (along the bough, to the trunk)
TOP = beats["face to face"] = bowly.t
wide(TOP, cut=False, cx=TREE_X + 40.0, cy=230.0, zoom=1.5, ease_s=0.7)
later(pidge, TOP).set(facing=1)
A.pidge_coo(ep, pidge, 0.6)                                         # (a glare, from the hat)
bowly.face(**F(A.SMUG, lx=-6)).wait(0.4)
later(pidge, bowly.t)
ep.cue(pidge.t, C.squeak(), 0.3)
pidge.set(fly=1).arc(0.4, NEST[0] - 50.0, 124.0, -30).set(fly=0, facing=1)   # (Pidge hops out, onto the fork)
bowly.pose(0.3, arms="reach")                                       # ...he lifts the brim...
LIFT = bowly.t
marks["hat_lift"].append((LIFT, LIFT + 4.4))
ep.cue(LIFT, C.creak(0.3), 0.25)
bowly.face(**F(A.CONTENT, ly=6, lx=-6)).wait(0.5)
EGG = beats["...an egg"] = bowly.t
marks["inserts"].append((EGG, EGG + 2.8, "nest"))                   # CUT: inside his hat
ep.cue(EGG + 0.1, C.xylo_run(["E6", "G6", "B6", "E7"], step=0.12), 0.3)
silences.append((EGG, EGG + 6.2))
bowly.wait(2.8)
bowly.face(**F(A.ALARM, eye=1.3, ly=6, lx=-6)).wait(0.6)            # an EGG.
react(bowly.t, pidge, 1.8, zoom=2.0, dy=-50.0, back=lambda tt: wide(tt, cut=True, cx=TREE_X + 40.0, cy=230.0,
                                                                        zoom=1.5))
later(pidge, bowly.t + 0.2)
ep.cue(pidge.t, C.coo(1), 0.3)                                      # (big eyes. A small, worried coo)
pidge.wait(1.4)
bowly.wait(1.8).face(**F(A.SHEEPISH, lx=-6, ly=4)).wait(0.6)
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.6)                       # ...aww.
ep.cue(bowly.t - 0.3, C.xylo_run(["C6", "E6", "G6"], step=0.14), 0.25)
bowly.pose(0.4, arms="balance")                                     # (he lets go of the brim: it's theirs)
later(pidge, bowly.t + 0.2)
pidge.set(fly=1).arc(0.4, NEST[0] - 4.0, NEST[1] + 6.0, -30).set(fly=0, facing=1)   # (Pidge hops back in)
A.pidge_coo(ep, pidge, 0.6)
bowly.pose(0.3, arms="reach").wait(0.1)                             # (a pat on the head)
for k in range(2):
    ep.cue(bowly.t, "tap.wav", 0.25)
    bowly.pose(0.12, arms="tip").pose(0.12, arms="reach")
bowly.pose(0.2, arms="balance")
A.tip_hat(ep, bowly)                                                # (no hat to tip. He tips it anyway)

# ---- the bough snaps
STEPB = bowly.t
backpedal(bowly, TREE_X + 175.0, speed=70, arms="balance")          # (back along the bough, carefully...)
tree_wide(STEPB, cut=False)
CRACK = beats["CRACK"] = bowly.t + 0.4
ep.cue(CRACK - 0.3, C.creak(0.4), 0.4)
ep.cue(CRACK, "impact-wood-light.wav", 0.7)
ep.cue(CRACK, C.snare(0.2), 0.5)
marks["crack"] = CRACK
bowly.wait(0.4).face(**F(A.ALARM, eye=1.35, ly=6))
land = fly(CRACK, 0.5, ((BREAK_X + BOUGH_TIP) / 2.0, BOUGH_Y), (BOUGH_TIP + 10.0, BASE - 8.0), "bough", h=-20,
           spin=12)
marks["bough_ground"] = (land, BOUGH_TIP + 10.0)
ep.cue(CRACK, C.slide_whistle(1200, 400, 0.5, vibrato=False), 0.35)
bowly.arc(0.5, TREE_X + 190.0, float(BASE), -20, ease_kind="in", arms="up")
THUD2 = bowly.t
ep.cue(THUD2, C.bonk(), 0.6)
ep.cue(THUD2, "dry-thud.wav", 0.5)
ep.shake(THUD2, 10, 0.35)
spray(THUD2, 0.7, TREE_X + 190.0, BASE - 10, (-220, 220), (-320, -100), n=18, size=10, seed=27)
bowly.pose(0.15, "in", legs="sit", sy=0.85, arms="down").pose(0.25, "back", sy=1.0)
marks["shakes"].append((CRACK, CRACK + 0.4))                       # (the whole tree shakes)
s_ = bowly.state_at(THUD2 + 0.6)
hx_, hy_, hr_ = head(s_)
SHOEFALL = THUD2 + 0.2                                              # ...and down comes the first shoe...
marks["shoe_tree"][1] = SHOEFALL
fly(SHOEFALL, 0.55, SHOE_SPOT, (hx_, hy_ - hr_), "shoe", h=-30, spin=360)
ep.cue(SHOEFALL + 0.55, C.bonk(), 0.6)                              # ...BONK, on his head
bowly.wait(0.6).set(stars=1).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)
fly(SHOEFALL + 0.55, 0.35, (hx_, hy_ - hr_), (hx_ + 50.0, BASE - 10.0), "shoe", h=-50, spin=200)
marks["shoes_ground"].append([SHOEFALL + 0.9, hx_ + 50.0, None])
marks["stick_tree"][1] = CRACK + 0.1                                # (...and Biscuit's stick comes down too)
fly(CRACK + 0.1, 0.6, STICK_SPOT, (STICK_SPOT[0] + 20.0, BASE - 8.0), "stick", h=-30, spin=400)
marks["sticks_ground"].append([CRACK + 0.7, STICK_SPOT[0] + 20.0, None])
later(biscuit, CRACK + 0.8)
trot(biscuit, STICK_SPOT[0] - 10.0, speed=240)
biscuit.pose(0.2, sniff=1.0).set(carry="stick", wag=1).pose(0.2, sniff=0.0)   # (his stick! Best day ever)
marks["sticks_ground"][-1][2] = biscuit.t - 0.2
ep.cue(biscuit.t, C.yip(2, 1000.0), 0.35)
bowly.set(stars=0)
A.pick_up(ep, bowly)                                                # (his shoe. Back on.)
marks["shoes_ground"][-1][2] = bowly.t
ep.cue(bowly.t, "pop-1.wav", 0.4)
bowly.set(socks=0)
bowly.pose(0.3, "back", bend=0.0, sy=1.0, arms="down")
bowly.face(**F(A.CONTENT, smile=0.4)).wait(0.4)
CAP = bowly.t                                                       # ...and the snow off the top of the tree:
marks["capfall"] = CAP
s_ = bowly.state_at(CAP + 0.6)
hx_, hy_, hr_ = head(s_)
fly(CAP, 0.6, (NEST[0], NEST[1] - 70.0), (hx_, hy_ - hr_ - 10.0), "lump", h=-20)
ep.cue(CAP + 0.6, C.thwump(), 0.55)
SNOWHAT = beats["a snow bowler"] = CAP + 0.6
marks["snowhat"] = [SNOWHAT, None, None]                            # ...PLOP. Right on his head. Like a hat.
bowly.wait(0.9).face(**F(A.ALARM, ly=-8)).wait(0.4)
bowly.pose(0.25, arms="tip").wait(0.3)                              # (he feels it... a HAT!)
bowly.face(**F(A.BLISS, smile=0.9)).pose(0.2, arms="down").wait(0.4)
A.smug_to_camera(ep, bowly, 0.7)
TIP = bowly.t                                                       # ...he tips it to us...
ep.cue(TIP + 0.15, C.xylo_run(["G5", "C6"], step=0.09), 0.4)
bowly.set(arms="tip").face(**A.SMUG).wait(0.5)
marks["snowhat"][1] = TIP + 0.1
SPLAT = TIP + 0.55                                                  # ...and it slides off. SPLAT.
marks["snowhat"][2] = SPLAT
ep.cue(SPLAT, "impact-soft-2.wav", 0.5)
ep.cue(SPLAT, C.poof(), 0.35)
spray(SPLAT, 0.6, hx_ + 20.0, hy_ + 10.0, (-160, 160), (-160, 40), n=16, size=10, seed=28)
bowly.set(arms="down")
A.deadpan(ep, bowly, 1.4)
pidge_laughs(bowly.t - 0.8, 1.8, back=tree_wide)

# ---- the egg hatches
HATCH = beats["the egg hatches"] = max(bowly.t, pidge.t) + 0.4
for k, dt in enumerate((0.0, 0.5, 0.9)):
    ep.cue(HATCH + dt, "tick-soft.wav" if k < 2 else "pop-2.wav", 0.45)
marks["chick"] = HATCH + 0.9
later(pidge, HATCH + 0.9)
ep.cue(pidge.t, C.squeak(), 0.3)
pidge.pose(0.2, y=NEST[1] - 6.0, peck=0.3).pose(0.3, y=NEST[1] + 6.0, peck=0.0)   # (Pidge: !)
react(HATCH + 0.5, pidge, 3.4, zoom=2.1, dy=-40.0, back=lambda tt: follow(tt, cut=True, zoom=1.3, cy=430.0))
ep.cue(HATCH + 1.1, C.tweet(2), 0.35)
CHICK_TIP = HATCH + 2.3
marks["chick_tip"] = CHICK_TIP                                      # ...the chick tips its little shell
ep.cue(CHICK_TIP, C.xylo_run(["G6", "C7"], step=0.09), 0.4)
later(bowly, HATCH + 3.9).face(**F(A.ALARM, eye=1.3, ly=-8, lx=-4)).wait(0.6)
bowly.face(**F(A.BLISS, smile=1.0)).wait(0.5)
A.tip_hat(ep, bowly)                                                # ...and he tips his (bare) head back
A.smug_to_camera(ep, bowly, 1.0)
later(biscuit, bowly.t - 1.0)
for k in range(2):
    ep.cue(biscuit.t, C.yip(1, 900.0), 0.3)
    biscuit.pose(0.15, lift=14.0).pose(0.15, lift=0.0)

# ================================================================== ACT 3 - HOME AGAIN: a new hat (of sorts)
HOME2 = beats["home: a new hat"] = max(bowly.t, pidge.t, biscuit.t) + 0.4
loc(HOME2, "home")
later(biscuit, HOME2).set(visible=0)                                # (Biscuit and the birds stay in the park)
later(pidge, HOME2).set(visible=0)
ladder.at(max(ladder.t, HOME2)).set(visible=1)                      # (the ladder: still flat on his path)
follow(HOME2, cut=True, zoom=1.2, cy=450.0, dx=-60.0)
later(bowly, HOME2).set(x=float(S.GATE_X), y=float(BASE), facing=-1, legs="stand", sx=1.0, sy=1.0, stars=0,
                        arms="down", rot=0.0, lift=0.0, bend=0.0, lean=0.0)
bowly.face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5))
for k in range(3):                                                  # (brrr. A cold head)
    ep.cue(bowly.t, C.sniff(1), 0.2)
    bowly.pose(0.08, sx=0.95).pose(0.08, sx=1.0)
bowly.walk(HOME_DOOR.cx + 160.0, speed=230, rate=18)
A.go_in(ep, bowly, HOME_DOOR, speed=150)
IN3 = bowly.t
wide(IN3, cut=False, cx=760.0, zoom=1.12, ease_s=0.6)
ep.cue(IN3 + 0.5, "drop-item.wav", 0.3)
ep.cue(IN3 + 1.0, "paper-shuffle.wav", 0.3)
COSY_ON = IN3 + 1.6
marks["cosy"] = [COSY_ON, None]
A.come_out(ep, bowly, HOME_DOOR, t=COSY_ON)                         # ...and out he comes: in a TEA COSY
bowly.walk(STAND_X, speed=90)
bowly.face(**F(A.BLISS, smile=0.9)).wait(0.6)                       # (warm. Very warm.)
A.smug_to_camera(ep, bowly, 0.8)
CT = bowly.t
marks["cosy_tip"] = CT + 0.1
ep.cue(CT + 0.15, C.xylo_run(["G5", "C6"], step=0.09), 0.4)
bowly.set(arms="tip").wait(0.6).set(arms="down")                    # (a tip of the tea cosy)
later(pidge, CT + 0.4).set(visible=1, x=1760.0, y=90.0, carry="twig", hat=0, facing=-1, fly=1)
A.pidge_fly(ep, pidge, LAMP_X, PERCH_Y, 1.4, -40)                   # (Pidge, out for twigs, drops in on the lamp)
pidge.set(facing=-1)
EYE = beats["...Pidge has seen it"] = pidge.t + 0.4
marks["pidge_eye"].append((EYE, EYE + 0.6))                         # (a glint in its eye)
ep.cue(EYE, "bell-ding.wav", 0.45)
pidge.wait(0.4).pose(0.25, peck=0.35).wait(0.7)
react(EYE - 0.2, pidge, 1.3, zoom=1.9, back=lambda tt: wide(tt, cut=True, cx=900.0, zoom=1.05))
later(bowly, EYE + 0.3).face(**F(A.ALARM, eye=1.35, lx=8, ly=-4)).wait(1.0)
bowly.pose(0.2, arms="dive")                                        # (both hands on it. NO.)
ep.cue(bowly.t, C.zip_up(0.2), 0.3)
backpedal(bowly, HOME_DOOR.cx + 30.0, speed=260, rate=20)          # ...and backwards into the house, fast
INTO = bowly.t
HOME_DOOR.set(INTO, 1.0, 0.25)
ep.cue(INTO, C.creak(0.3), 0.35)
HOME_DOOR.inside.append([INTO + 0.2, None])
bowly.wait(0.2).pose(0.3, "inout", x=HOME_DOOR.cx, sx=0.82, sy=0.82, y=float(BASE - 14))
SLAM = beats["SLAM"] = bowly.t + 0.05
HOME_DOOR.set(SLAM, 0.0, 0.2)
ep.cue(SLAM + 0.18, "stamp-thud.wav", 0.75)
ep.cue(SLAM + 0.18, C.bonk(), 0.3)
ep.shake(SLAM + 0.18, 8, 0.3)
bowly.wait(0.3).set(visible=0)
HOME_DOOR.inside[-1][1] = bowly.t
bowly.set(sx=1.0, sy=1.0, y=float(BASE))
PEEK = SLAM + 1.6                                                   # (the door opens a crack: two eyes. Still there?)
HOME_DOOR.set(PEEK, 0.22, 0.3)
ep.cue(PEEK, C.creak(0.3), 0.35)
marks["peek"] = (PEEK + 0.3, PEEK + 1.9)
later(pidge, SLAM + 0.5).pose(0.2, peck=0.0).wait(0.6)
later(pidge, PEEK + 0.5)
A.pidge_coo(ep, pidge, 0.6)                                         # (still there.)
HOME_DOOR.set(PEEK + 1.9, 0.0, 0.15)                                # ...SLAM
ep.cue(PEEK + 2.03, "stamp-thud.wav", 0.6)
later(pidge, PEEK + 2.3)
A.pidge_coo(ep, pidge, 0.9)                                         # (...oh well)
A.pidge_fly(ep, pidge, -120.0, 80.0, 1.6, -40)                      # (back to the nest, with its twig)
pidge.set(visible=0)
END = beats["end card"] = max(bowly.t, pidge.t, biscuit.t) + 0.4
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
class Scene:
    def __init__(self):
        self.home_far, self.home_near = S.paint_far(), S.paint_home(ice=False, tall_door=True)
        self.park_far, self.park_near = S.paint_park_far(), S.paint_park(near_trees=((1700, 1.15),))
        HOME_DOOR.plate = self.home_near
        self.snow = S.Snowfall(70, seed=11)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.set_time(0.0)

    def set_time(self, t):
        w = where(t)
        scene_loc[0] = w
        self.far, self.near = {"home": (self.home_far, self.home_near), "park": (self.park_far, self.park_near)}[w]

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        if scene_loc[0] == "home":
            S.draw_smoke(p, t)
            HOME_DOOR.draw_back(p, t)
            ey = marks["eyes"]
            if ey and ey[0] <= t < (ey[1] if ey[1] is not None else 1e9):    # two eyes in the dark hallway
                blink = (t - ey[0]) % 2.3 < 0.12
                for dx in (-13, 13):
                    ex, ey_ = HOME_DOOR.cx + dx, 520.0
                    if blink:
                        p.line([(ex - 8, ey_), (ex + 8, ey_)], w=3, fill=(240, 240, 240))
                    else:
                        p.ell((ex - 8, ey_ - 10, ex + 8, ey_ + 10), (250, 250, 250), w=0)
                        p.ell((ex - 1, ey_ - 4, ex + 7, ey_ + 4), (20, 20, 26), w=0)
            pk = marks["peek"]
            if pk and pk[0] <= t < pk[1]:                                   # two eyes in the crack of the door
                for ex in (HOME_DOOR.x1 - 13, HOME_DOOR.x1 - 4):
                    p.ell((ex - 4, 514, ex + 4, 526), (250, 250, 250), w=0)
                    p.ell((ex - 1, 518, ex + 3, 522), (20, 20, 26), w=0)
            for t_drop, x, t_eaten in marks["crumbs"]:                      # the bread trail
                if t >= t_drop and (t_eaten is None or t < t_eaten):
                    for dx, dy in ((-7, 0), (3, -3), (8, 1)):
                        p.ell((x + dx - 4, BASE - 6 + dy - 3, x + dx + 4, BASE - 6 + dy + 3), CRUMB, w=0)
            for t0, t1 in marks["broom_lean"]:                              # his broom, against the fence
                if t0 <= t < (t1 if t1 is not None else 1e9):
                    p.line([(BROOM_X + 22, BASE - 46), (BROOM_X - 22, BASE - 230)], w=8, fill=(150, 110, 70))
                    p.poly([(BROOM_X + 8, BASE - 50), (BROOM_X + 36, BASE - 42), (BROOM_X + 44, BASE),
                            (BROOM_X + 2, BASE)], (222, 186, 96), w=0)
                    p.rect((BROOM_X + 6, BASE - 56, BROOM_X + 36, BASE - 46), (200, 60, 60), r=2, w=0)
            rg = marks["rod_ground"]
            if rg and t >= rg[0]:                                           # the rod, where it fell
                _rod_flat(p, rg[1], BASE - 8, 1, t)
        else:
            self.big_tree(p, t)
            for t_land, x, t_pick in marks["shoes_ground"]:                 # a shoe, lying in the snow
                if t >= t_land and (t_pick is None or t < t_pick):
                    _shoe(p, x, BASE - 10, 1, t)
            bg = marks["bough_ground"]
            if bg and t >= bg[0]:
                _bough(p, bg[1], BASE - 8, 1, t)
            for t_land, x, t_pick in marks["sticks_ground"]:                # a stick, lying in the snow
                if t >= t_land and (t_pick is None or t < t_pick):
                    _stick(p, x, BASE - 8, 1, t)

    def big_tree(self, p, t):
        """The big old tree: trunk, a fork at the top (the nest), the low bough out to the right (it snaps at
        BREAK_X), a bough to the left, a branch up to the right (a shoe gets stuck on it). It sways when shaken."""
        x = TREE_X
        sw = 0.0
        for t0, t1 in marks["shakes"]:
            if t0 <= t < t1 + 0.7:
                fade = 1.0 if t < t1 else max(0.0, 1 - (t - t1) / 0.7)
                sw = 7.0 * math.sin((t - t0) * 40) * fade
        p.poly([(x - 34, BASE + 4), (x - 14 + sw * 0.5, 214), (x + 14 + sw * 0.5, 214), (x + 34, BASE + 4)], BARK,
               w=0)
        p.poly([(x - 34, BASE + 4), (x - 60, BASE + 8), (x - 20, BASE - 30)], BARK, w=0)            # roots
        p.poly([(x + 34, BASE + 4), (x + 62, BASE + 8), (x + 20, BASE - 30)], BARK, w=0)
        p.line([(x - 6 + sw * 0.5, 218), (x - 58 + sw, 90)], w=13, fill=BARK)                       # the fork
        p.line([(x + 6 + sw * 0.5, 218), (x + 62 + sw, 96)], w=13, fill=BARK)
        p.line([(x - 40 + sw, 140), (x - 92 + sw, 112)], w=6, fill=BARK)
        p.line([(x - 8 + sw * 0.3, 300), (x - 222 + sw * 0.6, 236)], w=15, fill=BARK)                # left bough
        p.line([(x - 140 + sw * 0.4, 262), (x - 190 + sw * 0.6, 190)], w=7, fill=BARK)
        p.line([(x + 8 + sw * 0.4, 262), (x + 152 + sw * 0.6, 196)], w=10, fill=BARK)                # upper right
        p.line([(x + 98 + sw * 0.5, 222), (x + 132 + sw * 0.6, 160)], w=6, fill=BARK)
        cr = marks["crack"]
        tip = BOUGH_TIP if cr is None or t < cr else BREAK_X
        p.poly([(x + 10, BOUGH_Y - 12), (tip, BOUGH_Y - 7 - 4 * (tip - x) / 235.0), (tip, BOUGH_Y + 5),
                (x + 10, BOUGH_Y + 14)], BARK, w=0)                                                  # the low bough
        if tip == BREAK_X:                                                                           # (snapped)
            p.poly([(tip, BOUGH_Y - 9), (tip + 10, BOUGH_Y - 3), (tip + 3, BOUGH_Y + 1), (tip + 9, BOUGH_Y + 5),
                    (tip, BOUGH_Y + 5)], (150, 116, 86), w=0)
        sh = marks["shaken"]
        if sh is None or t < sh:                                                                     # snow on it
            p.ell((x + 20, BOUGH_Y - 26, BOUGH_TIP + 6, BOUGH_Y - 6), SNOWY, w=0)
            p.ell((x - 226, 220, x - 10, 290), SNOWY, w=0)
            p.ell((x + 20, 196, x + 156, 246), SNOWY, w=0)
        cf = marks["capfall"]
        if cf is None or t < cf:                                                                     # on the top
            p.ell((x - 74 + sw, 70, x - 40 + sw, 92), SNOWY, w=0)
            p.ell((x + 44 + sw, 76, x + 80 + sw, 98), SNOWY, w=0)
            p.ell((x - 30 + sw, 52, x + 30 + sw, 80), SNOWY, w=0)
        sk = marks["stick_tree"]
        if sk and sk[0] <= t < (sk[1] if sk[1] is not None else 1e9):                               # the stuck stick
            _stick(p, STICK_SPOT[0] + sw * 0.4, STICK_SPOT[1], 1, t)
        st = marks["shoe_tree"]
        if st and st[0] <= t < (st[1] if st[1] is not None else 1e9):                               # the stuck shoe
            p.rotate(SHOE_SPOT[0], SHOE_SPOT[1], -20)
            _shoe(p, SHOE_SPOT[0] + sw * 0.6, SHOE_SPOT[1], 1, t)
            p.rotate(0, 0, 0)

    # ---- in front of the characters
    def draw_front(self, p, t):
        bs = bowly.state_at(t)
        w = scene_loc[0]
        if w == "home":
            cz = marks["cosy"]
            if cz and t >= cz[0] and bs["visible"]:                         # the tea cosy (before the door frame,
                hx_, hy_, r = head(bs)                                      # which hides it in the doorway)
                ct = marks["cosy_tip"]
                lift = 20 * math.sin(math.pi * (t - ct) / 0.6) if ct is not None and ct <= t < ct + 0.6 else 0.0
                top = hy_ - r * 0.72 - lift
                p.ell((hx_ - 66, top - 62, hx_ + 66, top + 40), COSY, w=0)
                p.rect((hx_ - 66, top - 10, hx_ + 66, top + 16), COSY, r=0, w=0)
                for k in range(3):                                          # (knitted stripes)
                    yy = top - 42 + 20 * k
                    p.line([(hx_ - 58 + 6 * abs(k - 1), yy), (hx_ + 58 - 6 * abs(k - 1), yy)], w=6,
                           fill=(250, 240, 230))
                p.rect((hx_ - 68, top + 10, hx_ + 68, top + 20), (250, 240, 230), r=4, w=0)
                p.ell((hx_ - 14, top - 84, hx_ + 14, top - 56), (250, 240, 230), w=0)   # pom-pom
            HOME_DOOR.draw_front(p, t)
            for t0, t1 in marks["pidge_eye"]:                               # a glint in Pidge's eye
                if t0 <= t < t1:
                    ps = pidge.state_at(t)
                    fc_ = 1 if ps["facing"] >= 0 else -1
                    ex_, ey_ = ps["x"] + (27 + 3) * fc_, ps["y"] - 63.0
                    k = math.sin(math.pi * (t - t0) / (t1 - t0))
                    r1, r2 = 18 * k, 4 * k
                    p.poly([(ex_, ey_ - r1), (ex_ + r2, ey_), (ex_, ey_ + r1), (ex_ - r2, ey_)], (255, 255, 240), w=0)
                    p.poly([(ex_ - r1, ey_), (ex_, ey_ - r2), (ex_ + r1, ey_), (ex_, ey_ + r2)], (255, 255, 240), w=0)
            for t0, t1 in marks["twinkle"]:                                 # the polished bowler: TING
                if t0 <= t < t1:
                    hx_, hy_ = hand(bs, t)
                    k = math.sin(math.pi * (t - t0) / (t1 - t0))
                    cx_, cy_ = hx_ + 30, hy_ - 40
                    r1, r2 = 26 * k, 5 * k
                    p.poly([(cx_, cy_ - r1), (cx_ + r2, cy_), (cx_, cy_ + r1), (cx_ - r2, cy_)], (255, 255, 240), w=0)
                    p.poly([(cx_ - r1, cy_), (cx_, cy_ - r2), (cx_ + r1, cy_), (cx_, cy_ + r2)], (255, 255, 240), w=0)
        else:
            self.nest(p, t)
            for t0, t1 in marks["covered"]:                                 # a heap of snow, eyes blinking in it
                if t0 <= t < (t1 if t1 is not None else 1e9):
                    hx_, hy_, _ = head(bs)
                    x = bs["x"]
                    p.ell((x - 100, hy_ - 90, x + 100, BASE + 24), SNOWY, w=0)
                    p.ell((x - 130, BASE - 120, x + 130, BASE + 30), (238, 243, 250), w=0)
                    if (t - t0) % 1.7 > 0.12:
                        for dx in (-16, 16):
                            p.ell((hx_ + dx - 7, hy_ - 9, hx_ + dx + 7, hy_ + 9), (250, 250, 250), w=0)
                            p.ell((hx_ + dx - 3, hy_ - 4, hx_ + dx + 3, hy_ + 4), (20, 20, 26), w=0)
            for t0, t1 in marks["face_snow"]:                               # snowball in the face
                if t0 <= t < (t1 if t1 is not None else 1e9):
                    hx_, hy_, r = head(bs)
                    p.ell((hx_ - r * 0.8, hy_ - r * 0.6, hx_ + r * 0.8, hy_ + r * 0.75), SNOWY, w=0)
                    for dx in (-30, 4, 28):
                        p.ell((hx_ + dx - 7, hy_ + r * 0.6, hx_ + dx + 7, hy_ + r * 0.95), SNOWY, w=0)
            sh = marks["snowhat"]
            if sh and sh[0] <= t < (sh[2] if sh[2] is not None else 1e9):  # the snow bowler (tipped: up it goes)
                hx_, hy_, r = head(bs)
                lift = 24 * smooth01((t - sh[1]) / 0.25) if sh[1] is not None and t >= sh[1] else 0.0
                base = hy_ - r + 18 - lift
                p.ell((hx_ - 58, base - 6, hx_ + 58, base + 12), SNOWY, w=0)
                p.ell((hx_ - 40, base - 50, hx_ + 40, base + 10), SNOWY, w=0)
        for t0, t1, x0, y0, x1, y1, hh, spin, prop, wh in marks["flyers"]:     # things in the air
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

    def nest(self, p, t):
        """His bowler, crown down in the fork - a nest: twigs sticking out, Pidge sitting in it (the brim is drawn
        in front of her), later a chick wearing half its shell. When he lifts the brim, the hat rises a little."""
        nt = marks["nest_t"]
        if nt is None or t < nt:
            return
        cx, cy = NEST
        for t0, t1 in marks["hat_lift"]:
            if t0 <= t < t1:
                cy -= 22 * smooth01((t - t0) / 0.3) * smooth01((t1 - t) / 0.3)
        hat, band = R.BOWLY_COLORS["hat"], R.BOWLY_COLORS["band"]
        p.ell((cx - 44, cy - 6, cx + 44, cy + 56), hat, w=4)                          # the crown, hanging down
        p.rect((cx - 44, cy, cx + 44, cy + 10), band, r=2, w=0)
        n = 2 + sum(1 for tw in marks["twigs"] if t >= tw)
        for k in range(n):                                                            # twigs poking out
            a = -0.9 + 1.8 * k / max(1, n - 1)
            p.line([(cx + 30 * a, cy - 2), (cx + 70 * a, cy - 22 - 8 * (k % 2))], w=4, fill=(120, 88, 60))
        ch = marks["chick"]
        if ch is not None and t >= ch:                                                # the chick + its shell cap
            up = 16 * smooth01((t - ch) / 0.35)
            bx, by = cx + 30, cy - 4 - up
            p.ell((bx - 13, by - 13, bx + 13, by + 13), (255, 222, 90), w=0)
            p.ell((bx - 7, by - 5, bx - 2, by), (20, 20, 26), w=0)
            p.ell((bx + 3, by - 5, bx + 8, by), (20, 20, 26), w=0)
            p.poly([(bx - 3, by + 2), (bx + 4, by + 2), (bx, by + 7)], (240, 140, 50), w=0)
            ct = marks["chick_tip"]
            tip = 0.0
            if ct is not None and ct <= t < ct + 0.8:
                tip = 12 * math.sin(math.pi * (t - ct) / 0.8)
            sy_ = by - 10 - tip
            p.chord((bx - 15, sy_ - 14, bx + 15, sy_ + 14), 180, 360, (250, 250, 244), w=2)   # half a shell
            p.line([(bx - 15, sy_), (bx - 9, sy_ - 5), (bx - 3, sy_), (bx + 3, sy_ - 5), (bx + 9, sy_),
                    (bx + 15, sy_ - 4)], w=2, fill=(200, 200, 196))
        p.ell((cx - 62, cy - 12, cx + 62, cy + 6), hat, w=4)                          # the brim (in front of her)

    # ---- on the output frame
    def overlay(self, out, t):
        d = ImageDraw.Draw(out)
        self.snow.draw(d, t)                                   # (a gentle snow, all day long)
        for i0, i1, kind in marks["inserts"]:
            if i0 <= t < i1:
                self.nest_closeup(d, t - i0)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "Hat Thief", (t - INTRO) / 0.5)
        if t >= END:
            T.title_card(out, "MR. BOWLY", "See you on Chuckle Street!", (t - END) / 0.5)

    def nest_closeup(self, d, k):
        """Close-up, looking down into his hat: a nest of twigs, and in it a pale blue egg."""
        W, H = T.OUT_W, T.OUT_H
        s = W / 1280.0
        cx, cy = W / 2, H / 2 + 20 * s
        d.rectangle((0, 0, W, H), fill=(206, 226, 242))
        for bx, by, br in ((-420, -260, 140), (430, -250, 120), (-470, 260, 150), (470, 250, 130)):   # (branches)
            d.line([(cx + bx * s, cy + by * s), (cx + bx * 0.4 * s, cy + by * 0.4 * s)], fill=BARK,
                   width=int(br * 0.22 * s))
        d.ellipse((cx - 430 * s, cy - 255 * s, cx + 430 * s, cy + 255 * s), fill=(40, 42, 62))      # the brim
        d.ellipse((cx - 300 * s, cy - 178 * s, cx + 300 * s, cy + 178 * s), fill=(26, 28, 42))      # inside the crown
        rnd = random.Random(5)
        for _ in range(46):                                                                         # twigs
            a = rnd.uniform(0, 2 * math.pi)
            r0, r1 = rnd.uniform(120, 190), rnd.uniform(200, 290)
            d.line([(cx + r0 * math.cos(a) * s, cy + r0 * 0.6 * math.sin(a) * s),
                    (cx + r1 * math.cos(a + 0.5) * s, cy + r1 * 0.6 * math.sin(a + 0.5) * s)],
                   fill=(132, 98, 66) if rnd.random() < 0.5 else (106, 78, 52), width=int(9 * s))
        wob = 3 * math.sin(k * 9) * s if k > 1.2 else 0.0                                          # (it wobbles!)
        d.ellipse((cx - 70 * s + wob, cy - 92 * s, cx + 70 * s + wob, cy + 82 * s), fill=(214, 234, 240))
        rnd = random.Random(9)
        for _ in range(12):
            ex, ey = rnd.uniform(-45, 45), rnd.uniform(-60, 55)
            d.ellipse((cx + (ex - 5) * s + wob, cy + (ey - 4) * s, cx + (ex + 5) * s + wob, cy + (ey + 4) * s),
                      fill=(150, 180, 190))
        d.ellipse((cx - 40 * s + wob, cy - 70 * s, cx - 14 * s + wob, cy - 30 * s), fill=(240, 250, 252))   # shine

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
