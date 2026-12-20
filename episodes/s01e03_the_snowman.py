"""Chuckle Street - MR. BOWLY  S01E03  "The Snowman"

Goal (first 20 s): over the fence stands the neighbour's magnificent snowman - with a "1st" rosette. Bowly wants a
BIGGER one. Attempts: the base ball runs away; it rolls right over him; third time lucky; the middle ball gets stuck
on his head; a plank ramp; BISCUIT (the neighbour's very long sausage dog) arrives and helps, sort of; a basketball
shot for the head; the carrot nose stolen (a chase round the snowman), stolen again (Pidge from above), then a
chilli. Every upgrade Bowly makes, the neighbour's snowman gets a better one... so Bowly builds a GIANT. It topples
over the fence onto the neighbour's snowman - which goes PSSSSHT. It was inflatable all along.

    python s01e03_the_snowman.py              full render -> out/S01E03_The_Snowman.mp4
    python s01e03_the_snowman.py --beats      beat sheet
    python s01e03_the_snowman.py --camera     framing check
    python s01e03_the_snowman.py --stills 9,40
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
from director import Episode, ease             # noqa: E402

T.STYLE["mode"] = "flat"
OUT = ROOT / "out" / "s01e03"
NAME = "S01E03_The_Snowman"

BASE, DOOR_X = S.BASE, S.DOOR_X
LAMP_X, PERCH_Y = S.LAMP_X, S.PERCH_Y
MSX = 560.0                        # Bowly's snowman
GX = 780.0                         # the giant
NSX, NSB = 1384.0, BASE - 34.0     # the neighbour's snowman (behind the fence, a little further away)
FX = 1236.0                        # the fence line (Biscuit's hole is at its foot)
RB, RM, RH = 84.0, 62.0, 46.0      # Bowly's snowman: base, middle, head radii
SNOWY = (247, 249, 253)


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ cast + props
ep = Episode("THE SNOWMAN")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=float(DOOR_X), y=float(BASE), visible=0)
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=float(LAMP_X), y=float(PERCH_Y), facing=-1)
biscuit = ep.actor("biscuit", R.draw_biscuit, R.BISCUIT_DEFAULT, x=FX + 40, y=float(BASE), visible=0, length=300.0,
                   facing=-1)
BALL = dict(x=0.0, y=float(BASE), r=16.0, spin=0.0, visible=0)
PROP = dict(x=0.0, y=float(BASE), spin=0.0, visible=0)


def lean_at(t):
    """How far the stacked snowman is leaning (degrees) - Biscuit digs under it."""
    a = 0.0
    for t0, t1, a0, a1 in marks.get("lean", []):
        if t >= t0:
            a = a0 + (a1 - a0) * smooth01((t - t0) / max(0.01, t1 - t0))
    return a


def _ball(p, s, face, t, blink=0.0):
    if not s["visible"]:
        return
    x, y, r = s["x"], s["y"], s["r"]
    a = lean_at(t) if abs(x - MSX) < 2 else 0.0
    if abs(a) > 0.05:
        p.rotate(MSX, BASE, a)
    p.ell((x - r, y - r, x + r, y + r), SNOWY, w=0)
    for k in range(2):                                    # a little texture that turns as it rolls
        a = math.radians(s["spin"] + k * 180)
        cx, cy = x + 0.5 * r * math.cos(a), y + 0.5 * r * math.sin(a)
        p.ell((cx - 0.12 * r, cy - 0.08 * r, cx + 0.12 * r, cy + 0.08 * r), (226, 232, 244), w=0)
    p.rotate(0, 0, 0)


def spun(shape):
    def draw(p, s, face, t, blink=0.0):
        if not s["visible"]:
            return
        p.rotate(s["x"], s["y"], s["spin"])
        shape(p, s, t)
        p.rotate(0, 0, 0)
    return draw


def _plank(p, s, t):
    x, y = s["x"], s["y"]
    p.rect((x - 160, y - 8, x + 160, y + 8), (186, 136, 80), r=3, w=0)


R.PROPS["cone"] = lambda p, x, y, fc, t: (p.poly([(x - 22, y + 20), (x, y - 40), (x + 22, y + 20)], (240, 110, 40), w=0),
                                          p.rect((x - 14, y - 12, x + 14, y - 2), (250, 250, 250), r=2, w=0),
                                          p.rect((x - 30, y + 18, x + 30, y + 26), (40, 40, 48), r=3, w=0))
R.PROPS["stick"] = lambda p, x, y, fc, t: p.line([(x - 30 * fc, y - 4), (x + 40 * fc, y + 6)], w=6, fill=(110, 76, 46))
R.PROPS["pipe"] = lambda p, x, y, fc, t: (p.rect((x - 4, y - 6, x + 30, y + 2), (90, 60, 40), r=3, w=0),
                                          p.rect((x + 22, y - 22, x + 38, y + 2), (90, 60, 40), r=4, w=0))
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")               # the real front door (opens, shuts, hides him)
STICK_X = 1040.0                    # a stick lying in the snow (Biscuit finds it)
BOX_X = 190.0                       # where the snowman kit box goes down (left of the door)
CONE_X = 60.0                       # a traffic cone, standing against his house since the first shot
PLANK_REST = 1000.0                 # where the plank ends up, flat in the snow


def _kitbox(p, x, y, fc, t):
    """A wooden box: carrots, coal, two twigs (what's left in it depends on what he's taken)."""
    _box_draw(p, x, y + 10, t)


def _box_draw(p, x, yb, t):
    taken = [it for tt, it in marks["box_take"] if t >= tt]
    carrots = 4 - taken.count("carrot")
    for k in range(max(0, carrots)):                               # carrot tops sticking up
        cx = x - 18 + 12 * k
        p.poly([(cx - 4, yb - 40), (cx + 4, yb - 40), (cx, yb - 62)], (240, 130, 40), w=0)
        p.poly([(cx - 2, yb - 62), (cx - 8, yb - 74), (cx + 2, yb - 66)], (80, 160, 70), w=0)
    if "twigs" not in taken:
        p.line([(x + 8, yb - 40), (x + 30, yb - 78)], w=4, fill=(110, 76, 46))
        p.line([(x + 14, yb - 40), (x + 40, yb - 70)], w=4, fill=(110, 76, 46))
    if "coal" not in taken:
        for dx in (-14, -2, 10):
            p.ell((x + dx - 6, yb - 46, x + dx + 6, yb - 36), (40, 40, 48), w=0)
    p.rect((x - 30, yb - 42, x + 30, yb), (150, 104, 62), r=4, w=0)
    p.rect((x - 30, yb - 28, x + 30, yb - 24), (120, 82, 48), r=0, w=0)


def _coal(p, x, y, fc, t):
    for dx in (-6, 4):
        p.ell((x + dx - 5, y - 5, x + dx + 5, y + 5), (40, 40, 48), w=0)


def _twigs(p, x, y, fc, t):
    p.line([(x - 6 * fc, y + 8), (x + 40 * fc, y - 34)], w=4, fill=(110, 76, 46))
    p.line([(x, y + 8), (x + 46 * fc, y - 22)], w=4, fill=(110, 76, 46))


def _string_ball(p, x, y, fc, t):
    p.ell((x - 8, y - 8, x + 8, y + 8), (200, 190, 160), w=0)


def _plank_held(p, x, y, fc, t):
    p.rect((x - 150, y - 8, x + 150, y + 8), (186, 136, 80), r=3, w=0)


def _snowhead(p, x, y, fc, t):
    p.ell((x - 34, y - 60, x + 34, y + 8), SNOWY, w=0)


R.PROPS.update(kitbox=_kitbox, coal=_coal, twigs=_twigs, string_ball=_string_ball, plank_held=_plank_held,
               snowhead=_snowhead)


def _stick_g(p, s, t):
    R.PROPS["stick"](p, s["x"], s["y"], 1, t)


def _box_g(p, s, t):
    _box_draw(p, s["x"], s["y"], t)


def _broom_g(p, s, t):
    R.PROPS["broom"](p, s["x"], s["y"], 1, t)


def _shovel_g(p, s, t):
    p.line([(s["x"] - 90, s["y"] - 4), (s["x"] + 60, s["y"] - 4)], w=8, fill=(150, 104, 62))
    p.poly([(s["x"] + 56, s["y"] - 18), (s["x"] + 100, s["y"] - 20), (s["x"] + 100, s["y"] + 2), (s["x"] + 56, s["y"])],
           (204, 60, 52), w=0)


def _cone_g(p, s, t):
    R.PROPS["cone"](p, s["x"], s["y"] - 26, 1, t)


stick_g = ep.actor("stick_ground", spun(_stick_g), PROP, is_prop=True, x=STICK_X, y=BASE - 6.0, visible=1)
box_g = ep.actor("box_ground", spun(_box_g), PROP, is_prop=True, x=BOX_X)
shovel_g = ep.actor("shovel_ground", spun(_shovel_g), PROP, is_prop=True)
cone_g = ep.actor("cone_ground", spun(_cone_g), PROP, is_prop=True, x=CONE_X, visible=1)
ball_b = ep.actor("ball_base", _ball, BALL, is_prop=True)
ball_m = ep.actor("ball_mid", _ball, BALL, is_prop=True)
ball_h = ep.actor("ball_head", _ball, BALL, is_prop=True)
plank = ep.actor("plank", spun(_plank), PROP, is_prop=True)
broom_g = ep.actor("broom_ground", spun(_broom_g), PROP, is_prop=True)   # (lies in FRONT of the base)

silences, waltzes = [], []
beats = {}
marks = dict(door=[], think=(0, 0), sprays=[], heaps=[], carry_ball=[], facesplat=[], ms={}, nose=[], ns={},
             giant=None, sheet=None, label=None, bald=None, box_take=[], flyers=[], sheet_left=None)


def fly(t0, dur, p0, p1, prop, h=-120.0, spin=0.0):
    """Something thrown: drawn in FRONT of the characters while it's in the air."""
    marks["flyers"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, spin, prop))
    return t0 + dur


def hand(s):
    """Bowly's front hand (where a held prop is drawn) - standing, no bend."""
    fc = 1 if s["facing"] >= 0 else -1
    hx, hy = R._bowly_arm(s["arms"], 1, fc, 0, 0.0, s["arm_phase"])
    return s["x"] + hx * s["sx"] * fc, s["y"] + (hy - s["lift"]) * s["sy"]


def hold_walk(a, x, speed=110.0, arms=None, rate=12.0):
    """Walk to x; if his hands are busy (holding something) they stay busy when he stops."""
    a.walk(x, speed=speed, arms=arms or "swing", rate=rate)
    if arms:
        a.set(arms=arms)
    return a


def take(a, item, prop, arms="hold"):
    """From the kit box (left of the door): he walks over, bends, and takes one thing out."""
    hold_walk(a, BOX_X + 103.0, speed=110)
    a.set(facing=-1)
    A.pick_up(ep, a, 0.35)
    marks["box_take"].append((a.t, item))
    ep.cue(a.t, "paper-shuffle.wav", 0.25)
    a.set(prop=prop)
    return a.pose(0.3, "back", bend=0.0, sy=1.0, arms=arms)


def ms(item, t):
    marks["ms"][item] = t


def nose(t, kind):
    marks["nose"].append((t, kind))


def ns(item, t):
    marks["ns"][item] = t


def spray(t, dur, x, y, vx, vy, n=14, size=9, seed=1, grav=900.0):
    marks["sprays"].append((t, dur, x, y, vx, vy, n, size, seed, grav))


def follow(t, cut=False, ease_s=0.7, zoom=1.3, cy=450.0, dx=60.0):
    ep.shot(t, "follow", cut=cut, ease=ease_s, actor=bowly, zoom=zoom, cy=cy, dx=dx)


def react(t, who, dur, zoom=1.9, dy=-70.0, back=None):
    ep.shot(t, "on", cut=True, actor=who, dy=dy, zoom=zoom)
    if back is None:
        follow(t + dur, cut=True)
    else:
        back(t + dur)


def pidge_laughs(t, dur=1.5, dy=-70.0, back=None):
    react(t, pidge, dur, dy=dy, back=back)
    later(pidge, t)
    A.pidge_laugh(ep, pidge, dur)


def pidge_claps(t, dy=-70.0, back=None):
    react(t, pidge, 2.0, dy=dy, back=back)
    later(pidge, t).face(lid_l=0.55)
    A.pidge_clap(ep, pidge, 4)


def ns_shot(t, dur):
    """CUT to the neighbour's snowman (over the fence), then back."""
    ep.shot(t, "hold", cut=True, cx=NSX - 40, cy=NSB - 330.0, zoom=1.7)
    follow(t + dur, cut=True)


def idea(a, notes=("C6", "G6")):
    a.set(idea=1).face(**A.SMUG)
    ep.cue(a.t, "pop-1.wav", 0.4)
    ep.cue(a.t, C.xylo_run(list(notes), step=0.07), 0.3)
    return a.wait(1.0).set(idea=0)


RUMMAGE = (("drop-item.wav", "impact-wood-light.wav", "coins-clink-sequence.wav"),
           ("paper-shuffle.wav", "impact-soft-1.wav", "drop-item.wav"),
           ("impact-wood-light.wav", "coin-clink.wav", "impact-soft-3.wav"))


def at_door(a, t, sound="drop-item.wav", show=True, **kv):
    """Into the house - through the real door (it opens, he steps in behind the frame, it shuts) - crashing about
    inside... and out he comes the same way with the next bright idea."""
    later(a, t)
    A.go_in(ep, a, HOME_DOOR, speed=150)
    t_in = a.t
    ep.shot(t_in - 1.0, "hold", cx=480, cy=450, zoom=1.3, ease=0.8)      # (the shot stays on the house)
    sounds = RUMMAGE[int(t_in * 3) % 3]
    for k, snd in enumerate(sounds):
        ep.cue(t_in + 0.3 + 0.5 * k, snd, 0.35)
    ep.cue(t_in + 0.3 + 0.5 * len(sounds), sound, 0.35)
    st = dict(legs="stand", arms="down", prop="", rot=0.0, lift=0.0, bend=0.0, sink=0.0, stars=0)
    st.update(kv)
    A.come_out(ep, a, HOME_DOOR, t=t_in + 0.9 + 0.5 * len(sounds), **st)
    a.face(**A.SMUG)
    hold_walk(a, 380.0, speed=90, arms=st["arms"] if st.get("prop") else None)
    follow(a.t - 0.5, ease_s=0.8)
    if show:
        A.smug_to_camera(ep, a, 0.9)
    return a


def roll(ball, t, dur, x1, r1, ease_kind="linear"):
    """Roll a snowball along the ground to x1, growing to radius r1 (it turns as it goes)."""
    s0 = ball.state_at(t)
    dist = abs(x1 - s0["x"])
    turn = math.degrees(dist / max(10.0, (s0["r"] + r1) / 2)) * (1 if x1 > s0["x"] else -1)
    later(ball, t).pose(dur, ease_kind, x=x1, r=r1, y=BASE - r1, spin=s0["spin"] + turn)
    ep.cue(t, C.scrape(min(dur, 1.6)), 0.25)


def splat_ball(ball, t, x, y, r):
    """A snowball bursting."""
    later(ball, t).set(visible=0)
    ep.cue(t, C.thwump(), 0.7)
    spray(t, 1.0, x, y, (-300, 300), (-420, -80), n=int(10 + r / 6), size=max(8, r / 5), seed=int(t * 11))
    marks["heaps"].append((t, x, r * 0.8))


def biscuit_in(t, to_x=FX - 330.0, speed=55.0):
    """Biscuit squeezes out from under the fence. (He's long. It takes a while.)"""
    later(biscuit, t).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, wag=0, carry="")
    ep.cue(t, C.sniff(3), 0.4)
    biscuit.wait(0.7)
    dur = (FX + 46.0 - to_x) / speed
    biscuit.pose(dur, "linear", x=to_x, shown=FX - to_x, run=biscuit.st["run"] + dur * 14)
    return dur


def biscuit_out(t, speed=180.0):
    """...and back under the fence (quickly, with whatever he's stolen)."""
    later(biscuit, t).set(facing=1, wag=0)
    x0 = biscuit.st["x"]
    biscuit.walk(FX - 20.0, speed=speed, arms="down")
    dur = (FX + 320.0 - (FX - 20.0)) / speed
    biscuit.pose(dur, "linear", x=FX + 320.0, shown=0.0, run=biscuit.st["run"] + dur * 14)
    return biscuit.set(visible=0)


# biscuit.walk() would set legs/arms fields he doesn't have: give him his own trot
def trot(b, to_x, speed=160.0):
    x0 = b.st["x"]
    dur = max(0.2, abs(to_x - x0) / speed)
    b.set(facing=1 if to_x > x0 else -1)
    return b.pose(dur, "linear", x=to_x, run=b.st["run"] + dur * 14)


def biscuit_out2(t, speed=180.0):
    later(biscuit, t).set(wag=0)
    trot(biscuit, FX - 20.0, speed)
    dur = 340.0 / speed
    biscuit.set(facing=1).pose(dur, "linear", x=FX + 320.0, shown=0.0, run=biscuit.st["run"] + dur * 14)
    return biscuit.set(visible=0)


# ------------------------------------------------------------------ cold open: the neighbour's snowman
INTRO, TITLE_END = 3.4, 6.6
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
ep.shot(0.0, "hold", cx=800, cy=450, zoom=1.0)                          # the street - and over the fence, THAT
OPEN = 7.4
ep.shot(OPEN - 0.8, "hold", cx=600, cy=450, zoom=1.3, ease=1.0)
A.come_out(ep, bowly, HOME_DOOR, t=OPEN)                               # out of his front door (it shuts behind him)
bowly.face(**A.CONTENT)
hold_walk(bowly, 420.0, speed=90)
bowly.face(**F(A.BLISS, smile=0.6)).pose(0.6, sy=1.05).wait(0.3).pose(0.4, sy=1.0)   # what a morning...
bowly.face(**F(A.CONTENT, lx=7, ly=-4)).wait(0.7)                                    # ...hm?
SEE = beats["the neighbour's snowman"] = bowly.t
ep.shot(SEE, "hold", cut=True, cx=NSX - 40, cy=NSB - 330.0, zoom=1.7)                 # CUT: next door's
ep.cue(SEE, "stinger-win-brass.wav", 0.45)
bowly.wait(2.2)
JEAL = bowly.t
ep.shot(JEAL, "hold", cut=True, cx=560, cy=420, zoom=1.35)
bowly.face(**F(A.ANNOYED, lx=7, ly=-4)).wait(1.3)                                     # ...jealous
bowly.face(**F(A.DEADPAN, lx=4, ly=5)).wait(0.8)                                      # his own garden: nothing
THINK = bowly.t
marks["think"] = (THINK + 0.2, THINK + 2.8)
ep.cue(THINK + 0.2, "pop-1.wav", 0.35)
ep.cue(THINK + 0.35, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.09), 0.25)
bowly.face(**F(A.BLISS, ly=-3)).wait(2.6)                                             # dream: BIGGER. FIRST PRIZE.
ep.cue(bowly.t, "pop-2.wav", 0.35)
bowly.face(**A.DETERMINED).pose(0.3, arms="hips").wait(0.4)
A.smug_to_camera(ep, bowly, 0.9)

# ------------------------------------------------------------------ ATTEMPT 1: the base ball... gets away
A1 = beats["attempt 1: roll the base"] = bowly.t
follow(A1)
bowly.walk(520.0, speed=110)
A.pick_up(ep, bowly, 0.4)                                               # a handful of snow...
ball_b.at(bowly.t).set(visible=1, x=bowly.st["x"] + 104, y=BASE - 16.0, r=16.0, spin=0.0)
ep.cue(bowly.t, C.scrape(0.3), 0.35)
bowly.pose(0.3, "back", bend=28.0, arms="push").face(**F(A.SMUG, ly=4))
ROLL1 = bowly.t
roll(ball_b, ROLL1, 4.2, 1150.0, 72.0, "in")                            # ...rolling, growing...
bowly.pose(2.4, "linear", x=860.0, legs="walk", phase=bowly.st["phase"] + 30, arms="push")
bowly.face(**F(A.ALARM, lx=6)).pose(0.2, bend=0.0, arms="reach")         # ...faster than him
bowly.walk(1010.0, speed=210, arms="reach")
SPL1 = ROLL1 + 4.2
splat_ball(ball_b, SPL1, 1150.0, BASE - 72.0, 72.0)                     # SPLAT. Into the fence.
ep.shake(SPL1, 8, 0.3)
silences.append((SPL1, SPL1 + 2.2))
later(bowly, SPL1).face(**F(A.ALARM, eye=1.2)).wait(0.4)
bowly.face(**A.DEADPAN).wait(1.6)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 2: ...and right over him
A2 = beats["attempt 2: it rolls over him"] = bowly.t
bowly.set(facing=-1).walk(900.0, speed=110)
A.pick_up(ep, bowly, 0.4)
ball_b.at(bowly.t).set(visible=1, x=bowly.st["x"] - 104, y=BASE - 16.0, r=16.0, spin=0.0)
bowly.pose(0.3, "back", bend=28.0, arms="push").face(**A.DETERMINED)
ROLL2 = bowly.t
roll(ball_b, ROLL2, 3.6, 500.0, 104.0, "out")                          # rolling it home, bigger than ever...
bowly.pose(3.4, "out", x=640.0, legs="walk", phase=bowly.st["phase"] + 40, arms="push")
BOUNCE = ROLL2 + 3.6                                                    # ...BOING off the house wall...
ep.cue(BOUNCE, C.boing(0.5, 90), 0.6)
bowly.set(bend=0.0, arms="down").face(**F(A.ALARM, eye=1.3))
roll(ball_b, BOUNCE, 2.2, 1120.0, 104.0, "in")                          # ...and back it comes
FLAT = BOUNCE + 2.2 * math.sqrt((640.0 - 500.0) / 620.0)                # (the moment it reaches him)
later(bowly, FLAT).pose(0.12, "in", sy=0.12, sx=1.35)                    # SQUASH
ep.cue(FLAT, C.boop(300, 120, 0.25), 0.6)
ep.cue(FLAT, "dry-thud.wav", 0.5)
splat_ball(ball_b, BOUNCE + 2.2, 1120.0, BASE - 104.0, 104.0)           # (and it bursts on the fence)
silences.append((FLAT, FLAT + 4.6))
bowly.wait(0.6)
later(pidge, FLAT + 0.4)
A.pidge_fly(ep, pidge, 560.0, BASE - 14.0, 1.0, -80)                    # Pidge lands on the pancake...
pidge.set(facing=1)
for k in range(3):
    ep.cue(pidge.t + 0.1, C.squeak(), 0.3)
    pidge.pose(0.25, x=pidge.st["x"] + 28.0)                               # ...squeak, squeak, squeak
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.2, -100)
bowly.wait(1.6)
ep.cue(bowly.t, C.boing(0.4, 220), 0.5)
bowly.pose(0.35, "back", sy=1.0, sx=1.0).set(stars=1)                   # pops back up. Mostly.
bowly.face(**F(A.DEADPAN, eye=1.1)).wait(1.6).set(stars=0)
pidge_claps(bowly.t)
bowly.wait(2.0)

# ------------------------------------------------------------------ ATTEMPT 3: third time lucky
A3 = beats["attempt 3: the perfect base"] = bowly.t
bowly.set(facing=-1).walk(360.0, speed=120)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)
ball_b.at(bowly.t).set(visible=1, x=bowly.st["x"] + 104, y=BASE - 16.0, r=16.0, spin=0.0)
bowly.pose(0.3, "back", bend=28.0, arms="push").face(**F(A.DETERMINED, ly=4))
ROLL3 = bowly.t
roll(ball_b, ROLL3, 3.0, MSX, RB, "out")                                 # carefully... carefully...
ep.cue(ROLL3, C.drumroll(3.0), 0.15)
bowly.pose(3.0, "out", x=MSX - RB - 40.0, legs="walk", phase=bowly.st["phase"] + 24, arms="push")
bowly.pose(0.3, "back", bend=0.0, arms="down", legs="stand").face(**A.BLISS)
ep.cue(bowly.t, C.ta_da(), 0.4)                                          # ...PERFECT.
A.tip_hat(ep, bowly)
bowly.wait(0.3)
later(pidge, bowly.t - 0.6)
A.pidge_fly(ep, pidge, MSX - 10.0, BASE - 2 * RB + 2, 1.2, -60)          # Pidge lands on top of it...
pidge.set(facing=-1)
pidge.path(0.7, [(MSX - 60.0, BASE - 2 * RB + 30), (MSX - RB + 4, BASE - RB - 10), (MSX - RB - 20, BASE)], "in")
ep.cue(pidge.t - 0.7, C.slide_whistle(1200, 500, 0.7), 0.35)             # ...wheee, down the side
ep.cue(pidge.t, C.boop(), 0.35)
A.pidge_fly(ep, pidge, MSX + 4.0, BASE - 2 * RB + 2, 0.6, -60)           # ...and back up. Claimed.
pidge.set(facing=1).face(lid_l=0.5)
later(bowly, pidge.t).face(**F(A.ANNOYED, lx=4, ly=-4)).wait(0.5)
bowly.pose(0.2, arms="tip").pose(0.2, arms="down")                         # shoo!
ep.cue(bowly.t - 0.2, "whoosh-short.wav", 0.4)
later(pidge, bowly.t - 0.3)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.3, -100)
bowly.face(**A.SMUG).wait(0.6)

# ------------------------------------------------------------------ ATTEMPT 4: the middle ball (on his head)
A4 = beats["attempt 4: the middle ball"] = bowly.t
bowly.walk(240.0 + 120.0, speed=120).set(facing=1)
A.pick_up(ep, bowly, 0.4)
ball_m.at(bowly.t).set(visible=1, x=bowly.st["x"] + 104, y=BASE - 16.0, r=16.0, spin=0.0)
bowly.pose(0.3, "back", bend=28.0, arms="push")
roll(ball_m, bowly.t, 1.2, 420.0, RM)                                     # a nice middle ball...
bowly.wait(1.4).pose(0.3, bend=0.0, arms="down")
bowly.pose(0.4, "out", bend=40.0, arms="pick").face(**F(A.DETERMINED, eye=1.1))   # ...hug... and LIFT
for k in range(3):
    ep.cue(bowly.t, C.squeak(), 0.35)
    bowly.pose(0.2, sy=1.06).pose(0.2, sy=0.96)
LIFT = bowly.t
ball_m.at(LIFT).set(visible=0)
marks["carry_ball"].append((LIFT, None, "above"))
bowly.pose(0.4, "out", bend=0.0, sy=1.0, arms="up").face(**F(A.ALARM, eye=1.2))
ep.cue(bowly.t, C.slide_whistle(400, 900, 0.4), 0.3)
for k in range(3):                                                        # wobble... wobble...
    bowly.pose(0.3, "inout", x=bowly.st["x"] + (26 if k % 2 == 0 else -26)).pose(0.2, "inout")
DROPB = bowly.t
marks["carry_ball"][-1] = (LIFT, DROPB, "above")
marks["carry_ball"].append((DROPB, None, "stuck"))                        # PLOP. Onto his head.
ep.cue(DROPB, C.thwump(), 0.7)
silences.append((DROPB, DROPB + 7.0))
bowly.set(arms="down")
n0 = len(bowly.steps)
bowly.walk(330.0, speed=70, arms="balance")                             # he wanders, blind... into the door frame
ep.cue(bowly.t, C.bonk(), 0.6)
bowly.pose(0.15, x=bowly.st["x"] + 12.0).wait(0.3)
bowly.walk(MSX - RB - 60.0, speed=70, arms="balance")                   # ...then the other way: into the base. BONK.
for st in bowly.steps[n0:]:
    ep.cue(st, C.boop(400, 380, 0.05), 0.15)
BONK = bowly.t
ep.cue(BONK, C.bonk(), 0.8)
ep.shake(BONK, 8, 0.3)
marks["carry_ball"][-1] = (DROPB, BONK, "stuck")
ball_m.at(BONK).set(visible=1, x=bowly.st["x"] - 40.0, y=BASE - RM, r=RM)
roll(ball_m, BONK + 0.1, 0.8, bowly.st["x"] - 160.0, RM, "out")
bowly.pose(0.15, "in", legs="sit", arms="up").face(**F(A.ALARM, eye=1.2))
ep.cue(bowly.t, "dry-thud.wav", 0.45)
bowly.set(arms="down").face(**A.DEADPAN).wait(1.6)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 5: a plank (a ramp)
A5 = beats["attempt 5: the plank ramp"] = bowly.t
A.stand_up(ep, bowly, 0.5)
idea(bowly, ("D6", "A6"))
at_door(bowly, bowly.t + 0.3, sound="impact-wood-light.wav", show=False, prop="plank_held", arms="carry")
hold_walk(bowly, MSX - 168.0 - 90.0, speed=90, arms="carry")            # (carried out of the house, to the base)
bowly.set(facing=1)
hx_, hy_ = hand(bowly.st)
bowly.set(prop="").pose(0.4, arms="push")
plank.at(bowly.t - 0.4).set(visible=1, x=hx_, y=hy_, spin=0.0)
plank.pose(0.4, "inout", x=MSX - 168.0, y=BASE - 84.0, spin=-31.0)      # ...propped up against the top of the base
ep.cue(bowly.t, "impact-wood-light.wav", 0.4)
bowly.pose(0.3, arms="down")
A.smug_to_camera(ep, bowly, 0.9)
bowly.walk(ball_m.st["x"] - 100.0, speed=100)                             # gets behind the middle ball...
bowly.set(facing=1).pose(0.3, bend=28.0, arms="push").face(**F(A.DETERMINED, eye=1.1))
UP0 = bowly.t
later(ball_m, UP0).path(0.9, [(MSX - 330.0, BASE - RM), (MSX - 230.0, BASE - 70.0 - RM)], "inout",
                        spin=ball_m.st["spin"] + 160.0)                  # ...up the plank, halfway...
ep.cue(UP0, C.slide_whistle(300, 520, 0.9, vibrato=False), 0.3)
bowly.pose(0.9, "inout", x=MSX - 300.0, legs="walk", phase=bowly.st["phase"] + 10)
SLIPP = UP0 + 0.9
plank.at(SLIPP).pose(0.3, "in", spin=-4.0, x=MSX - 190.0, y=BASE - 10.0)    # ...and the plank SLIPS
ep.cue(SLIPP, "impact-wood-light.wav", 0.5)
ep.cue(SLIPP + 0.1, C.slide_whistle(900, 300, 0.5), 0.35)
ball_m.path(0.5, [(MSX - 300.0 + 70.0, BASE - RM)], "in", spin=ball_m.st["spin"] - 160.0)   # ...back down, onto him
bowly.face(**F(A.ALARM, eye=1.3)).wait(0.4)
bowly.pose(0.15, "in", legs="sit", bend=0.0, arms="up", x=bowly.st["x"] - 30.0)
ep.cue(bowly.t, C.bonk(), 0.6)
ep.cue(bowly.t, "dry-thud.wav", 0.45)
bowly.set(arms="down").face(**A.DEADPAN).wait(1.3)
A.stand_up(ep, bowly, 0.5)
plank.at(bowly.t).pose(0.4, "inout", x=MSX - 168.0, y=BASE - 84.0, spin=-31.0)   # puts it back. Firmly.
ep.cue(bowly.t + 0.4, "stamp-thud.wav", 0.4)
bowly.wait(0.6).set(facing=1).pose(0.3, bend=28.0, arms="push").face(**F(A.DETERMINED, eye=1.2))
UP = bowly.t
later(ball_m, UP).path(1.6, [(MSX - 330.0, BASE - RM), (MSX - 30.0, BASE - 168.0 - RM + 10)], "inout",
                       spin=ball_m.st["spin"] + 360.0)                    # ...up the plank...
ep.cue(UP, C.slide_whistle(300, 700, 1.6, vibrato=False), 0.3)
bowly.pose(1.6, "inout", x=MSX - 330.0 - 70.0, legs="walk", phase=bowly.st["phase"] + 18)
bowly.pose(0.2, bend=0.0, arms="up").face(**F(A.BLISS))                    # ...ta-...
OVER = ball_m.t
ball_m.path(1.2, [(MSX + 40.0, BASE - 2 * RB - RM + 6), (MSX + 200.0, BASE - RM)], "in",
            spin=ball_m.st["spin"] + 300.0)                               # ...over the top, down the far side...
roll(ball_m, OVER + 1.2, 1.6, 1150.0, RM, "out")                          # ...and away to the fence
ep.cue(OVER + 0.2, C.slide_whistle(1200, 400, 1.0), 0.35)
ep.cue(OVER + 2.8, C.thwump(), 0.4)
later(bowly, OVER + 0.2).face(**F(A.ALARM, eye=1.2, lx=6)).wait(1.6)
bowly.face(**A.DEADPAN).wait(1.4)
hold_walk(bowly, MSX - 168.0 - 100.0, speed=110).set(facing=1)          # (enough of the plank: he takes it down...)
bowly.pose(0.35, "out", arms="reach", bend=20.0)
plank.at(bowly.t).set(visible=0)
bowly.set(prop="plank_held").pose(0.3, "back", arms="carry", bend=0.0)
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
hold_walk(bowly, PLANK_REST - 100.0, speed=110, arms="carry")           # ...carries it off...
A.pick_up(ep, bowly, 0.35)
bowly.set(prop="")
plank.at(bowly.t).set(visible=1, x=PLANK_REST, y=BASE - 6.0, spin=0.0)   # ...and drops it in the snow. (It stays.)
ep.cue(bowly.t, "impact-wood-light.wav", 0.45)
A.straighten(ep, bowly)
hold_walk(bowly, MSX - RB - 70.0, speed=110).set(facing=1)              # (back to his snowman, glum)
bowly.face(**A.DEADPAN).wait(0.6)

# ------------------------------------------------------------------ ATTEMPT 6: Biscuit
A6 = beats["attempt 6: Biscuit arrives"] = bowly.t
ep.shot(A6 + 0.2, "hold", cx=1000, cy=470, zoom=1.35, ease=0.8)
ENT = A6 + 0.8                                                            # the ball rolled against the fence -
later(biscuit, ENT).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, wag=0, carry="")   # right at his hole
ep.cue(ENT, C.sniff(3), 0.4)
biscuit.pose(0.6, "out", x=FX + 24.0, shown=40.0)                         # a nose pokes out... sniffs the snowball...
biscuit.set(sniff=1.0).wait(0.6)
biscuit.pose(0.25, "in", x=FX + 8.0, shown=56.0, sniff=0.0)               # ...and NUDGES it
NUDGE = biscuit.t - 0.1
roll(ball_m, NUDGE, 1.4, MSX + RB + RM - 6.0, RM, "linear")               # it rolls back... into the base...
HOP = NUDGE + 1.4
later(ball_m, HOP).arc(0.5, MSX, BASE - 2 * RB - RM + 8, -90, spin=ball_m.st["spin"] - 90)   # ...and HOPS on top!
ep.cue(HOP, C.boing(0.35, 330), 0.5)
ep.cue(HOP + 0.5, C.thwump(), 0.4)
ep.cue(HOP + 0.6, C.ta_da(), 0.35)
ep.shot(HOP - 0.3, "hold", cx=760, cy=450, zoom=1.25, ease=0.6)
later(bowly, HOP + 0.4).face(**F(A.ALARM, eye=1.2)).wait(0.7)
bowly.face(**A.SMUG).wait(0.4)
A.smug_to_camera(ep, bowly, 1.0)                                          # (taking ALL the credit)
COMING = biscuit.t + 0.2                                                  # ...then the dog keeps coming out: a head...
dur_in = (FX + 8.0 - (FX - 330.0)) / 50.0
later(biscuit, COMING).pose(dur_in, "linear", x=FX - 330.0, shown=330.0, run=biscuit.st["run"] + dur_in * 14)
ep.cue(COMING + 0.3, C.brass(C.hz("C2"), dur_in, vib_end=0.6, bright=0.6), 0.4)   # (...a body... it keeps coming)
silences.append((COMING, COMING + dur_in + 1.2))
ep.shot(COMING, "hold", cx=900, cy=470, zoom=1.3, ease=0.8)
later(bowly, COMING + 0.6).face(**F(A.CONTENT, lx=6)).wait(1.6)
bowly.face(**F(A.ALARM, lx=6, eye=1.1)).wait(1.8)                         # ...and body... and body...
bowly.face(**F(A.DEADPAN, lx=6)).wait(max(0.5, COMING + dur_in - bowly.t))
biscuit.set(wag=1)
ep.cue(biscuit.t, C.yip(2), 0.5)                                          # yip yip!
biscuit.wait(1.0)
trot(biscuit, MSX + RB + 20.0, 140.0)
biscuit.set(facing=-1, wag=0, sniff=1.0)                                  # ...then he starts DIGGING. Under it.
DIGB = biscuit.t
for k in range(6):
    spray(DIGB + 0.25 * k, 0.8, MSX + RB + 50.0, BASE - 10, (60, 260), (-260, -80), n=5, size=8, seed=500 + k)
    ep.cue(DIGB + 0.25 * k, C.scrape(0.15), 0.35)
biscuit.wait(1.5).set(sniff=0.0)
marks["lean"] = [(DIGB + 0.6, DIGB + 1.8, 0.0, 14.0)]                    # ...and the snowman starts to lean
ep.cue(DIGB + 0.8, C.creak(1.0), 0.45)
later(bowly, DIGB + 1.0).face(**F(A.ALARM, eye=1.3)).walk(MSX + RB + 120.0, speed=260, arms="push")
bowly.set(facing=-1, arms="push").face(**F(A.DETERMINED, eye=1.1))        # holds it up...
marks["lean"].append((bowly.t, bowly.t + 0.3, 14.0, 6.0))
silences.append((DIGB + 1.0, DIGB + 2.4))
trot(biscuit, STICK_X - 64.0, 160.0)                                      # ...Biscuit finds the stick in the snow...
biscuit.set(facing=1).pose(0.2, sniff=1.0)
stick_g.at(biscuit.t).set(visible=0)
biscuit.set(carry="stick", wag=1).pose(0.2, sniff=0.0)                    # ...picks it up. Play?
ep.cue(biscuit.t, C.yip(1), 0.4)
trot(biscuit, bowly.st["x"] + 70.0, 160.0)
biscuit.set(facing=-1).wait(0.5)
ep.cue(biscuit.t, C.yip(2), 0.45)
for k in range(2):                                                         # fetch, while holding up a snowman
    later(bowly, biscuit.t).face(**F(A.ANNOYED, lx=5, ly=5)).wait(0.4)
    bowly.set(facing=1).pose(0.2, arms="reach")                           # he lets go with one hand...
    marks["lean"].append((bowly.t - 0.2, bowly.t + 0.6, 6.0, 16.0))       # (the snowman leans again!)
    later(biscuit, bowly.t).set(carry="")
    bowly.set(prop="stick").pose(0.2, arms="up")                          # ...takes it... THROWS
    THR = bowly.t
    bowly.set(prop="")
    land_x = 1150.0
    fly(THR, 0.7, hand(bowly.st), (land_x, BASE - 6.0), "stick", h=-220, spin=720)
    stick_g.at(max(stick_g.t, THR + 0.7)).set(visible=1, x=land_x, y=BASE - 6.0, spin=0.0)
    ep.cue(THR, "whoosh-short.wav", 0.4)
    ep.cue(THR + 0.2, C.creak(0.6), 0.4)
    bowly.set(facing=-1).face(**F(A.ALARM, eye=1.3)).pose(0.25, arms="push")   # ...and spins back: CATCH it
    marks["lean"].append((bowly.t, bowly.t + 0.3, 16.0, 6.0))
    trot(biscuit, land_x - 64.0, 300.0)
    biscuit.set(facing=1).pose(0.15, sniff=1.0)
    stick_g.at(max(stick_g.t, biscuit.t)).set(visible=0)
    biscuit.set(carry="stick").pose(0.15, sniff=0.0)
    trot(biscuit, bowly.st["x"] + 70.0, 300.0)
    biscuit.set(facing=-1).wait(0.3)
    ep.cue(biscuit.t, C.yip(1), 0.45)
later(bowly, biscuit.t).face(**F(A.DEADPAN, lx=5, ly=5)).wait(1.2)       # (he could do this all day)
bowly.set(facing=1).pose(0.2, arms="reach")                               # ...one more time - but THIS time
marks["lean"].append((bowly.t - 0.2, bowly.t + 0.4, 6.0, 12.0))
later(biscuit, bowly.t).set(carry="")
bowly.set(prop="stick").set(facing=-1).face(**F(A.SMUG))
A.pick_up(ep, bowly, 0.35)                                                # ...he wedges the stick under the snowman
BRACE = bowly.t
bowly.set(prop="")
stick_g.at(max(stick_g.t, BRACE)).set(visible=1, x=MSX + RB + 16.0, y=BASE - 26.0, spin=-55.0)
ep.cue(BRACE, "impact-wood-light.wav", 0.45)
marks["lean"].append((BRACE, BRACE + 0.4, 12.0, 0.0))                     # (it holds)
A.straighten(ep, bowly)
bowly.face(**A.SMUG).wait(0.6)
later(biscuit, BRACE).set(wag=0).wait(0.6)                               # (no stick. no game.)
ep.cue(biscuit.t, C.boop(500, 300, 0.3), 0.35)
biscuit_out2(biscuit.t + 0.3, 200.0)
follow(bowly.t, ease_s=0.6)

# ------------------------------------------------------------------ ATTEMPT 7: the head - a basketball shot
A7 = beats["attempt 7: basketball"] = bowly.t
bowly.walk(MSX - 230.0, speed=110).set(facing=1)
A.pick_up(ep, bowly, 0.4)                                                  # scoops up snow...
ep.cue(bowly.t, C.scrape(0.3), 0.3)
bowly.set(prop="snowhead").pose(0.35, "back", bend=0.0, sy=1.0, arms="hold")
for k in range(2):                                                         # ...pat, pat: a head
    ep.cue(bowly.t + 0.1, "tap.wav", 0.3)
    bowly.pose(0.12, sy=0.97).pose(0.12, sy=1.0)
SHOTS = []
for k, (land_x, land_y, h) in enumerate(((MSX + 360.0, BASE - RH, -260),
                                         (MSX - 60.0, BASE - 2 * RB - RM - 10, -200),
                                         (MSX, BASE - 2 * RB - 2 * RM - RH + 10, -230))):
    bowly.face(**F(A.DETERMINED, ly=-6)).pose(0.3, "out", arms="hold", sy=0.94)
    bowly.pose(0.2, "in", arms="up", sy=1.04)                               # ...SHOOT
    T0 = bowly.t
    SHOTS.append(T0)
    bowly.set(prop="")
    ball_h.at(max(ball_h.t, T0)).set(visible=1, x=bowly.st["x"] + 85, y=BASE - 300.0, r=RH, spin=0.0)
    ep.cue(T0, "whoosh-short.wav", 0.35)
    if k == 0:                                                              # 1: over the top, into the garden
        ball_h.arc(1.1, land_x, land_y, h, spin=360.0)
        ep.cue(T0 + 1.1, C.thwump(), 0.4)
        bowly.pose(0.2, sy=1.0).face(**F(A.ALARM, lx=7)).wait(1.0)
        bowly.face(**A.DEADPAN).wait(0.8)
        roll(ball_h, T0 + 1.6, 1.8, bowly.st["x"] + 104.0, RH, "out")       # (it rolls back. eventually)
        bowly.wait(max(0.0, T0 + 3.5 - bowly.t))
        A.pick_up(ep, bowly, 0.4)                                           # (picks it up from his feet)
        ball_h.at(max(ball_h.t, bowly.t)).set(visible=0)
        bowly.set(prop="snowhead").pose(0.35, "back", bend=0.0, sy=1.0, arms="hold")
    elif k == 1:                                                            # 2: off the middle ball... into his FACE
        ball_h.arc(0.6, land_x, land_y, h, spin=200.0)
        ball_h.arc(0.45, bowly.st["x"] + 10, BASE - 262.0, -40)
        BACK = ball_h.t
        ball_h.set(visible=0)
        marks["facesplat"].append((BACK, BACK + 2.4))
        ep.cue(BACK, C.thwump(), 0.8)
        later(bowly, BACK).pose(0.12, "in", sy=0.9).pose(0.2, "back", sy=1.0, arms="down")
        bowly.face(**A.DEADPAN).wait(1.8)
        ep.cue(bowly.t, C.shaker(2), 0.3)
        bowly.pose(0.25, arms="watch").pose(0.25, arms="down")             # wipes his face
        spray(bowly.t - 0.3, 0.6, bowly.st["x"] + 30, BASE - 262.0, (-160, 160), (-200, -60), n=8, size=8, seed=7)
        A.pick_up(ep, bowly, 0.4)                                           # (a fresh one, from the snow)
        ep.cue(bowly.t, C.scrape(0.3), 0.3)
        bowly.set(prop="snowhead").pose(0.35, "back", bend=0.0, sy=1.0, arms="hold")
    else:                                                                   # 3: SWISH
        ball_h.arc(1.1, land_x, land_y, h, spin=360.0)
        ep.cue(T0 + 1.1, C.thwump(), 0.4)
        ep.cue(T0 + 1.15, "stinger-win-brass.wav", 0.45)
        bowly.pose(0.2, sy=1.0).face(**F(A.BLISS)).pose(0.3, arms="up").wait(1.2)
        bowly.pose(0.3, arms="down")
SWISH = SHOTS[2]
LOOK = beats["...is it watching him?"] = bowly.t + 0.4
bowly.wait(0.4).face(**F(A.SMUG, lx=7, ly=-4)).wait(0.6)                  # a smug glance over the fence...
ns("look", (LOOK + 0.8, LOOK + 3.4))
ep.cue(LOOK + 0.8, C.motor(0.6, 140.0, rough=0.0), 0.25)                 # (a tiny servo whirr)
ep.shot(LOOK + 0.6, "hold", cut=True, cx=NSX - 40, cy=NSB - 330.0, zoom=1.7)
ep.shot(LOOK + 2.0, "hold", cut=True, cx=760, cy=430, zoom=1.3)
later(bowly, LOOK + 2.0).face(**F(A.ALARM, eye=1.3, lx=7, ly=-4)).wait(0.6)
bowly.pose(0.25, arms="watch").pose(0.25, arms="down")                    # rubs his eyes...
ep.cue(LOOK + 3.4, C.motor(0.5, 140.0, rough=0.0), 0.25)
bowly.face(**F(A.CONTENT, lx=7, ly=-4)).wait(1.0)                         # ...it's looking straight ahead again
bowly.face(**F(A.DEADPAN)).wait(1.0)

# ------------------------------------------------------------------ ATTEMPT 8: a face, and a carrot nose
A8 = beats["attempt 8: the carrot nose"] = bowly.t
FACEX = MSX - RH - 120.0
idea(bowly, ("C6", "E6"))                                                  # a face! He has just the thing...
at_door(bowly, bowly.t + 0.2, sound="drop-item.wav", show=False, prop="kitbox", arms="carry")   # (a box from indoors)
hold_walk(bowly, BOX_X + 103.0, speed=90, arms="carry").set(facing=-1)
A.pick_up(ep, bowly, 0.35)                                                 # ...set down by the door: carrots, coal,
BOXDOWN = bowly.t                                                          # twigs. (It stays there all episode.)
bowly.set(prop="")
box_g.at(BOXDOWN).set(visible=1, x=BOX_X, y=float(BASE))
ep.cue(BOXDOWN, "impact-wood-light.wav", 0.4)
marks["box_take"].append((BOXDOWN + 0.6, "coal"))                          # (a handful of coal...)
bowly.wait(0.5).set(prop="coal").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
ep.cue(bowly.t, "paper-shuffle.wav", 0.2)
hold_walk(bowly, FACEX, speed=90, arms="hold").set(facing=1)
bowly.pose(0.3, "out", sy=1.08, arms="reach")                          # on tiptoe: coal eyes...
for k, item in enumerate(("eye_l", "eye_r")):
    ep.cue(bowly.t + 0.1, "tap.wav", 0.35)
    ms(item, bowly.t + 0.1)
    bowly.pose(0.15, x=FACEX + 6).pose(0.15, x=FACEX)
for k in range(5):                                                        # ...a smile...
    ep.cue(bowly.t + 0.05, "tick-soft.wav", 0.3)
    ms(f"smile{k}", bowly.t + 0.05)
    bowly.wait(0.16)
bowly.set(prop="").pose(0.3, sy=1.0, arms="down").face(**A.SMUG)
take(bowly, "carrot", "carrot", arms="shrug")                            # ...and from the box: THE CARROT
ep.cue(bowly.t, C.ta_da(), 0.35)
hold_walk(bowly, FACEX, speed=100, arms="shrug").set(facing=1)
bowly.wait(0.4).pose(0.3, "out", sy=1.08, arms="reach")
NOSE1 = bowly.t
bowly.set(prop="")
nose(NOSE1, "carrot")
ep.cue(NOSE1, C.boop(700, 900, 0.08), 0.4)
bowly.pose(0.3, sy=1.0, arms="down").wait(0.3)
bowly.set(facing=-1).walk(FACEX - 90.0, speed=60).set(facing=1).face(**F(A.BLISS)).wait(1.0)   # admires it...
biscuit_in(bowly.t - 1.6, to_x=FX - 330.0, speed=140.0)                   # (guess who's back)
LEAP = biscuit.t + 0.5
later(biscuit, LEAP - 0.4).set(wag=1).wait(0.4).set(wag=0)
NOSE_PT = (MSX + RH + 14.0, BASE - 2 * RB - 2 * RM - RH + 6)
biscuit.arc(0.7, NOSE_PT[0] + 40.0, BASE - 0.0, -360, ease_kind="linear")   # LEAP...
CHOMP = LEAP + 0.35
nose(CHOMP, None)
later(biscuit, CHOMP).set(carry="carrot")
ep.cue(CHOMP, C.boop(900, 400, 0.08), 0.5)                                # CHOMP
ep.cue(CHOMP, "pop-2.wav", 0.4)
later(bowly, CHOMP + 0.1).face(**F(A.ALARM, eye=1.3)).wait(0.6)
biscuit_out2(biscuit.t + 0.1, 220.0)
ep.cue(biscuit.t + 0.4, C.crunch(5), 0.4)                                 # (crunch, crunch - next door)
bowly.face(**A.DEADPAN).wait(1.8)

# ------------------------------------------------------------------ ATTEMPT 8b: a carrot on a string
A8B = beats["attempt 8b: a carrot on a string"] = bowly.t
idea(bowly, ("F6", "C7"))
A.from_pocket(ep, bowly, "string_ball", arms="hold")                      # a ball of string from his pocket...
bowly.face(**A.SMUG).wait(0.5)
A.into_pocket(ep, bowly)                                                  # (back it goes - the end tied to his finger)
take(bowly, "carrot", "carrot", arms="shrug")                            # ...another carrot from the box...
hold_walk(bowly, FACEX, speed=100, arms="shrug").set(facing=1)
bowly.pose(0.3, "out", sy=1.08, arms="reach")
STR0 = bowly.t                                                            # (a carrot... on a STRING)
bowly.set(prop="")
nose(STR0, "carrot")
bowly.pose(0.3, sy=1.0, arms="down")
bowly.set(facing=-1).walk(MSX - 240.0, speed=100).set(facing=1)          # backs off, holding the other end
bowly.pose(0.3, arms="hold").face(**F(A.SMUG, lx=6, ly=-2))
biscuit_in(bowly.t + 0.3, to_x=FX - 330.0, speed=170.0)
biscuit.wait(0.3)
biscuit.arc(0.3, NOSE_PT[0] + 44.0, BASE - 300.0, -30)                 # ...the leap... CHOMP...
YANK = beats["YANK"] = biscuit.t
nose(YANK, None)
biscuit.set(carry="carrot")
ep.cue(YANK, C.boop(900, 400, 0.08), 0.5)
later(bowly, YANK).pose(0.15, "in", arms="up").face(**F(A.SMUG, eye=1.1))   # ...YANK!
ep.cue(YANK + 0.05, C.zip_up(0.3), 0.45)
biscuit.arc(0.6, bowly.st["x"] + 40.0, BASE - 90.0, -150)              # ...and the dog comes WITH it
LANDD = biscuit.t
marks["string"] = (STR0, YANK, LANDD)
ep.cue(LANDD, "dry-thud.wav", 0.55)
ep.cue(LANDD, C.boop(500, 260, 0.12), 0.5)
later(bowly, LANDD).pose(0.15, "in", legs="sit", arms="down").face(**F(A.ALARM, eye=1.3))
biscuit.pose(0.15, "in", y=float(BASE - 60.0)).set(wag=1)               # on his chest. Wagging.
silences.append((LANDD, LANDD + 3.2))
for k in range(3):                                                        # slurp. slurp. slurp.
    ep.cue(LANDD + 0.5 + 0.45 * k, C.sniff(1), 0.5)
    biscuit.pose(0.2, x=biscuit.st["x"] - 8.0).pose(0.2, x=biscuit.st["x"] + 8.0)
bowly.face(**F(A.DEADPAN, eye=1.0)).wait(1.6)
biscuit.pose(0.2, y=float(BASE)).set(wag=0)
biscuit_out2(biscuit.t + 0.1, 220.0)
bowly.wait(1.0)
A.stand_up(ep, bowly, 0.5)

# ------------------------------------------------------------------ ATTEMPT 9: carrot two - round and round
A9 = beats["attempt 9: round and round"] = bowly.t
take(bowly, "carrot", "carrot", arms="shrug")                            # (he has a spare - from the box)
hold_walk(bowly, FACEX, speed=100, arms="shrug").set(facing=1)
bowly.face(**F(A.SMUG)).wait(0.4)
bowly.pose(0.3, "out", sy=1.08, arms="reach")
bowly.set(prop="")
nose(bowly.t, "carrot")
bowly.pose(0.3, sy=1.0, arms="down").face(**F(A.DETERMINED, lx=7))     # ...and THIS time, he's watching
biscuit_in(bowly.t + 0.2, to_x=FX - 330.0, speed=160.0)
LEAP2 = biscuit.t + 0.2
biscuit.wait(0.2).arc(0.7, NOSE_PT[0] - 40.0, BASE, -360)
CHOMP2 = LEAP2 + 0.35
nose(CHOMP2, None)
later(biscuit, CHOMP2).set(carry="carrot")
ep.cue(CHOMP2, C.boop(900, 400, 0.08), 0.5)
later(bowly, CHOMP2).face(**F(A.ANNOYED, eye=1.3)).wait(0.4)
CHASE = beats["the chase"] = bowly.t
ep.shot(CHASE, "hold", cx=MSX, cy=450, zoom=1.2, ease=0.5)
waltzes.append((CHASE, CHASE + 12.4))                                     # (round and round, in 3/4)
lap = [(MSX + 260.0, True), (MSX - 260.0, False)] * 4                     # in front: visible; behind: hidden
later(biscuit, CHASE)
for k, (tx, front) in enumerate(lap):
    t0 = biscuit.t
    dur = abs(tx - biscuit.st["x"]) / 300.0
    trot(biscuit, tx, 300.0)
    if not front:                                                           # (behind the snowman: out of sight)
        marks.setdefault("hide_b", []).append((t0 + dur * 0.32, t0 + dur * 0.68))
for k, (tx, front) in enumerate(lap):
    if k == 0:
        bowly.at(CHASE + 0.5)
    t0 = bowly.t
    dur = abs(tx - bowly.st["x"]) / 260.0
    bowly.walk(tx, speed=260.0, arms="reach", rate=20)
    if not front:
        marks.setdefault("hide_w", []).append((t0 + dur * 0.3, t0 + dur * 0.7))
bowly.set(stars=1).face(**F(A.ALARM, eye=1.2))                            # dizzy
A.dizzy(ep, bowly, 1.6)
bowly.pose(0.2, "in", legs="sit")
ep.cue(bowly.t, "dry-thud.wav", 0.45)
bowly.set(stars=0).face(**A.DEADPAN)
later(biscuit, bowly.t - 1.0).set(facing=-1, wag=1).wait(1.6)             # Biscuit sits, carrot in mouth, wagging
biscuit_out2(biscuit.t, 220.0)
bowly.wait(1.4)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 10: carrot three - on guard (and from above)
A10 = beats["attempt 10: on guard"] = bowly.t
A.stand_up(ep, bowly, 0.5)
take(bowly, "carrot", "carrot", arms="shrug")                            # the LAST carrot in the box
hold_walk(bowly, FACEX, speed=100, arms="shrug").set(facing=1)
bowly.pose(0.3, "out", sy=1.08, arms="reach")
bowly.set(prop="")
nose(bowly.t, "carrot")
bowly.pose(0.3, sy=1.0, arms="down")
idea(bowly, ("E6", "B6"))                                                  # ...and this time: armed
at_door(bowly, bowly.t + 0.3, sound="drop-item.wav", prop="broom", arms="sweep", show=False)
hold_walk(bowly, FACEX, speed=110, arms="sweep").set(facing=1)
bowly.face(**F(A.DETERMINED, lx=7))
GUARD = bowly.t
follow(GUARD, ease_s=0.5, zoom=1.15)
for k in range(2):                                                         # whack-a-dog
    tk = GUARD + 0.6 + 2.0 * k
    biscuit.at(tk).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, carry="", wag=0)
    biscuit.pose(0.3, "out", x=FX - 30.0, shown=76.0)                        # (pokes his head out...)
    ep.cue(tk + 0.3, C.yip(1), 0.4)
    hold_walk(later(bowly, tk + 0.4), FX - 260.0, speed=400, arms="sweep").pose(0.15, x=FX - 250.0)
    ep.cue(bowly.t, "whoosh-short.wav", 0.4)                                # SWISH (the broom)
    biscuit.wait(0.4).pose(0.2, "in", x=FX + 46.0, shown=0.0).set(visible=0)   # (...and in again)
    hold_walk(bowly, FACEX, speed=300, arms="sweep").set(facing=1)
later(pidge, GUARD + 1.4)
A.pidge_fly(ep, pidge, MSX + 10.0, BASE - 2 * RB - 2 * RM - 2 * RH + 2, 1.3, -80)   # meanwhile, ON TOP...
pidge.set(facing=1)
for k, bite in enumerate(("carrot_half", "carrot_stub")):
    pidge.wait(0.3).pose(0.12, "in", peck=1.0).pose(0.12, "out", peck=0.0)
    nose(pidge.t - 0.12, bite)
    ep.cue(pidge.t - 0.12, C.crunch(2), 0.4)
    pidge.wait(0.5)
pidge.face(lid_l=0.5)
later(bowly, pidge.t + 0.2).face(**F(A.CONTENT, lx=-3, ly=-8)).wait(0.4)   # ...hm? (looks up)
bowly.face(**F(A.ANNOYED, ly=-8, eye=1.2)).wait(0.6)
later(biscuit, bowly.t - 0.2).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, carry="")
biscuit.pose(0.5, "linear", x=MSX + RH + 70.0, shown=300.0, run=biscuit.st["run"] + 7)   # ...and from BEHIND
STEAL3 = biscuit.t
nose(STEAL3, None)
biscuit.set(carry="carrot_stub")
ep.cue(STEAL3, C.boop(900, 400, 0.08), 0.5)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.4, -100)
biscuit_out2(STEAL3 + 0.2, 240.0)
later(bowly, STEAL3 + 0.2).set(facing=1).face(**F(A.ALARM, eye=1.3)).wait(0.6)
bowly.face(**A.DEADPAN).wait(1.8)

# ------------------------------------------------------------------ ATTEMPT 11: a chilli
A11 = beats["attempt 11: a chilli"] = bowly.t
A.pick_up(ep, bowly, 0.35)                                                 # (the broom goes down in the snow -
broom_g.at(bowly.t).set(visible=1, x=bowly.st["x"] + 100.0, y=BASE - 10.0, spin=-47.0)   # and stays there)
bowly.set(prop="")
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
A.straighten(ep, bowly)
idea(bowly, ("C6", "F6", "C7"))
A.from_pocket(ep, bowly, "chilli", arms="shrug")                          # ...a chilli. From his pocket.
bowly.face(**A.SMUG).wait(0.3)
A.smug_to_camera(ep, bowly, 1.0)                                           # (he knows exactly what he's doing)
bowly.set(arms="reach").pose(0.3, "out", sy=1.08)
bowly.set(prop="")
nose(bowly.t, "chilli")
bowly.pose(0.3, sy=1.0, arms="down")
bowly.set(facing=-1).walk(FACEX - 120.0, speed=90).set(facing=1).face(**F(A.SMUG, lx=7))
biscuit_in(bowly.t + 0.2, to_x=FX - 330.0, speed=200.0)
biscuit.wait(0.2).arc(0.7, NOSE_PT[0] + 30.0, BASE, -360)
CHOMP4 = biscuit.t - 0.35
nose(CHOMP4, None)
later(biscuit, CHOMP4).set(carry="chilli")
ep.cue(CHOMP4, C.boop(900, 400, 0.08), 0.5)
biscuit.wait(0.6).set(carry="")
ep.cue(biscuit.t, C.crunch(2), 0.45)
HOT = beats["HOT"] = biscuit.t + 0.5
later(biscuit, HOT).set(hot=1).wait(0.5)
ep.cue(HOT, C.slide_whistle(700, 2200, 0.6), 0.45)                          # ...it's HOT
ep.cue(HOT + 0.3, C.yip(4, f0=1300), 0.55)
for k in range(3):                                                         # yip-yip-yip, round in circles
    trot(biscuit, biscuit.st["x"] + 140.0, 500.0)
    trot(biscuit, biscuit.st["x"] - 140.0, 500.0)
trot(biscuit, 1100.0, 400.0)
biscuit.set(facing=1).pose(0.3, "in", sniff=1.0, sx=0.9)                   # ...face first into the snow. hissss
ep.cue(biscuit.t, C.hiss(1.2), 0.4)
spray(biscuit.t, 0.8, biscuit.st["x"] + 40, BASE - 20, (-200, 200), (-300, -80), n=12, size=9, seed=19)
biscuit.wait(1.6).set(hot=0, sniff=0.0, sx=1.0)
biscuit_out2(biscuit.t, 160.0)
silences.append((HOT, HOT + 4.0))
later(bowly, HOT + 0.4).face(**F(A.SMUG, lx=6)).wait(2.6)
A.smug_to_camera(ep, bowly, 1.2)                                           # justice.
nose(bowly.t, "coal")                                                       # (a lump of coal will do)
ep.cue(bowly.t, "tap.wav", 0.35)

# ------------------------------------------------------------------ ATTEMPT 12: the arms race
A12 = beats["attempt 12: keeping up with next door"] = bowly.t
bowly.walk(FACEX - 160.0, speed=80).set(facing=1).face(**F(A.BLISS, lx=4)).wait(1.0)   # ...not bad. NOT BAD.
UP1 = bowly.t
ns("shades", UP1 - 0.2)                                                    # next door: SUNGLASSES
ep.cue(UP1 + 0.3, "stinger-sax-short.wav", 0.5)
bowly.face(**F(A.CONTENT, lx=7, ly=-4)).wait(0.3)
ns_shot(UP1 + 0.2, 1.8)
bowly.wait(1.8).face(**F(A.ANNOYED, lx=7, ly=-4)).wait(0.8)
at_door(bowly, bowly.t + 0.2, sound="paper-shuffle.wav", prop="scarf", arms="hold", show=False)
hold_walk(bowly, FACEX, speed=110, arms="hold").set(facing=1)
bowly.pose(0.3, "out", sy=1.08, arms="reach")
ms("scarf", bowly.t)                                                        # a scarf for his snowman
bowly.set(prop="").pose(0.3, sy=1.0, arms="down").face(**A.SMUG).wait(0.6)
UP2 = bowly.t
ns("tophat", UP2 - 0.2)                                                     # next door: a TOP HAT
ep.cue(UP2 + 0.3, "stinger-fanfare-short.wav", 0.45)
ns_shot(UP2 + 0.2, 1.8)
bowly.wait(1.8).face(**F(A.ANNOYED, eye=1.2, lx=7, ly=-4)).wait(0.6)
bowly.face(**F(A.DETERMINED)).pose(0.3, arms="tip")                         # ...right. HIS HAT. The sacrifice.
HATOFF = bowly.t
hat_top = BASE - 2 * RB - 2 * RM - 2 * RH + 16
bowly.set(hat="off", hat_x=bowly.st["x"] + 40.0, hat_y=BASE - 330.0, arms="down")
bowly.pose(0.6, "inout", hat_x=MSX, hat_y=hat_top)                           # onto the snowman
ep.cue(HATOFF, C.slide_whistle(500, 900, 0.5), 0.3)
ep.cue(HATOFF + 0.6, C.boop(600, 400, 0.1), 0.4)
marks["bald"] = HATOFF
bowly.face(**F(A.BLISS)).wait(0.8)                                           # (bald, proud)
UP3 = bowly.t
ns("wave", UP3 - 0.2)                                                       # next door: it WAVES at him
ep.cue(UP3 + 0.3, "bell-ding.wav", 0.4)
ns_shot(UP3 + 0.2, 2.2)
bowly.wait(2.2).face(**F(A.ANNOYED, eye=1.2, lx=7, ly=-4)).wait(0.5)
take(bowly, "twigs", "twigs", arms="hold")                                  # two twigs from the box:
hold_walk(bowly, FACEX, speed=110, arms="hold").set(facing=1)
bowly.pose(0.3, arms="reach")                                                # stick arms for his
bowly.set(prop="")
ms("arms", bowly.t)
ep.cue(bowly.t, "impact-wood-light.wav", 0.35)
bowly.pose(0.3, arms="down").face(**A.SMUG).wait(0.5)
A.from_pocket(ep, bowly, "pipe", arms="shrug")                          # a PIPE, from his pocket. Distinguished.
bowly.face(**A.SMUG).wait(0.5)
bowly.pose(0.3, "out", sy=1.08, arms="reach")
ms("pipe", bowly.t)
bowly.set(prop="").pose(0.3, sy=1.0, arms="down").face(**A.SMUG).wait(0.6)
UP35 = bowly.t
ns("lights", UP35 - 0.2)                                                  # next door: FAIRY LIGHTS
ep.cue(UP35 + 0.3, "success-chime.wav", 0.5)
ns_shot(UP35 + 0.2, 2.0)
bowly.wait(2.0).face(**F(A.ANNOYED, eye=1.2, lx=7, ly=-4)).wait(0.6)
UP4 = bowly.t
ns("fourth", UP4 - 0.9)                                                      # next door: a FOURTH ball. TALLER.
ep.cue(UP4 + 0.3, "send-whoosh-up.wav", 0.5)
ep.cue(UP4 + 1.0, "stinger-win-brass.wav", 0.5)
ep.shot(UP4 + 0.2, "hold", cut=True, cx=NSX - 80, cy=400.0, zoom=1.1)    # (wide: it's TALL now)
follow(UP4 + 2.6, cut=True)
bowly.wait(2.4).face(**F(A.ANNOYED, eye=1.3, lx=7, ly=-4, smile=-0.5)).wait(0.6)
ep.cue(bowly.t, C.hiss(1.0), 0.4)                                            # (steam)
spray(bowly.t, 1.2, bowly.st["x"], BASE - 330.0, (-60, 60), (-200, -120), n=8, size=10, seed=23, grav=-80)
bowly.wait(1.4)

# ------------------------------------------------------------------ ATTEMPT 12b: a fourth ball of his own
A12B = beats["attempt 12b: his own fourth ball"] = bowly.t
bowly.face(**F(A.DETERMINED, eye=1.2))
bowly.walk(MSX - 260.0, speed=120).set(facing=1)
A.pick_up(ep, bowly, 0.35)
ep.cue(bowly.t, C.scrape(0.3), 0.3)
A.straighten(ep, bowly)
bowly.pose(0.3, arms="up").face(**F(A.DETERMINED, eye=1.2, ly=-6))       # a small fourth ball, held up high...
marks["carry_ball"].append((bowly.t - 0.3, None, "small"))
bowly.walk(MSX - RH - 70.0, speed=80, arms="up").set(arms="up")
bowly.pose(0.4, "out", sy=1.1)                                         # ...on tiptoe... ON TOP
TOP4 = bowly.t
marks["carry_ball"][-1] = (marks["carry_ball"][-1][0], TOP4, "small")
marks["fourth_mine"] = TOP4
ep.cue(TOP4, C.boop(600, 800, 0.1), 0.4)
bowly.pose(0.3, sy=1.0, arms="down").face(**F(A.BLISS)).wait(0.5)
marks["lean"].append((TOP4 + 0.9, TOP4 + 1.3, 0.0, 9.0))                 # ...wobble...
marks["lean"].append((TOP4 + 1.3, TOP4 + 1.7, 9.0, -9.0))
marks["lean"].append((TOP4 + 1.7, TOP4 + 2.0, -9.0, 4.0))
ep.cue(TOP4 + 0.9, C.creak(1.1), 0.5)
later(bowly, TOP4 + 1.2).face(**F(A.ALARM, eye=1.3, ly=-8)).wait(0.8)
COLLAPSE = beats["...COLLAPSE"] = TOP4 + 2.1
for bb in (ball_b, ball_m, ball_h, stick_g):
    later(bb, COLLAPSE).set(visible=0)                                    # (all of it - and the stick - under the heap)
marks["fourth_mine_end"] = COLLAPSE
marks["collapse"] = (COLLAPSE, COLLAPSE + 3.6)
ep.cue(COLLAPSE, C.thwump(), 1.0)
ep.cue(COLLAPSE + 0.15, "dry-thud.wav", 0.6)
ep.shake(COLLAPSE, 14, 0.5)
spray(COLLAPSE, 1.2, MSX, BASE - 200, (-400, 400), (-500, -120), n=30, size=14, seed=88)
silences.append((COLLAPSE, COLLAPSE + 4.2))
hb_ = BASE - 262.0 - 62 + 18                                              # (his hat comes home. plop)
later(bowly, COLLAPSE).pose(0.5, "in", hat_x=bowly.st["x"], hat_y=hb_).set(hat="on")
ep.cue(COLLAPSE + 0.5, C.boop(500, 300, 0.1), 0.45)
marks["bald_end"] = COLLAPSE + 0.5
bowly.face(**A.DEADPAN).wait(2.4)                                          # (under it all, his head, and his hat)
ep.cue(bowly.t, C.shaker(3), 0.35)
bowly.pose(0.12, x=bowly.st["x"] + 6).pose(0.12, x=bowly.st["x"] - 6).pose(0.12, x=bowly.st["x"])
pidge_laughs(bowly.t + 0.4, 1.5)
bowly.wait(1.9)

# ------------------------------------------------------------------ ATTEMPT 13: a GIANT
A13 = beats["attempt 13: a giant"] = bowly.t
idea(bowly, ("C6", "E6", "G6", "C7"))
at_door(bowly, bowly.t + 0.3, sound="impact-wood-light.wav", show=False, prop="shovel", arms="hold")   # (the shovel)
hold_walk(bowly, GX - 330.0, speed=110, arms="hold").set(facing=1)
G0 = bowly.t + 0.2                                                           # the pile... (dig, toss, dig, toss)
ep.shot(G0, "hold", cut=True, cx=800, cy=450, zoom=1.0)
for k in range(10):
    spray(G0 + 0.3 * k, 1.0, GX - 250.0, BASE - 60, (220, 420), (-520, -300), n=10, size=13, seed=60 + k, grav=600)
G1 = G0 + 3.6                                                                # ...the shaping...
G2 = G1 + 2.8                                                                # ...DONE.
marks["giant"] = dict(pile0=G0 + 0.3, pile1=G0 + 3.4, shape=G1, done=G2, tilt=None, fall=None)
later(bowly, G0)
k = 0
while bowly.t < G2 - 0.7:                                                    # shovelling, the whole time
    ep.cue(bowly.t + 0.2, C.scrape(0.3), 0.4)
    bowly.pose(0.3, arms="dig", prop="shovel_dig_snow", x=GX - 330.0 + (8 if k % 2 else 0))
    bowly.pose(0.3, arms="toss", prop="shovel_toss")
    k += 1
bowly.pose(0.3, arms="hold", prop="shovel")
A.pick_up(ep, bowly, 0.3)                                                    # the shovel goes down in the snow
shovel_g.at(max(shovel_g.t, bowly.t)).set(visible=1, x=bowly.st["x"] + 90.0, y=BASE - 4.0, spin=0.0)
bowly.set(prop="")
ep.cue(bowly.t, "impact-wood-light.wav", 0.35)
A.straighten(ep, bowly, 0.3)
later(bowly, G2).face(**F(A.BLISS))
ep.cue(G2, "stinger-win-brass.wav", 0.6)
ep.cue(G2 + 0.6, C.ta_da(), 0.45)
bowly.wait(0.6).pose(0.3, arms="up").wait(1.4).pose(0.3, arms="down")        # BEHOLD.
bowly.face(**F(A.CONTENT, lx=6, ly=-8)).wait(0.7)                        # ...it needs a nose.
bowly.face(**F(A.CONTENT, lx=-7, ly=4)).wait(0.6)                         # ...the traffic cone by the house!
hold_walk(bowly, CONE_X + 103.0, speed=150).set(facing=-1)
A.pick_up(ep, bowly, 0.35)
cone_g.at(bowly.t).set(visible=0)
bowly.set(prop="cone").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
ep.cue(bowly.t, "impact-wood-light.wav", 0.3)
hold_walk(bowly, GX - 280.0, speed=150, arms="hold").set(facing=1)
bowly.face(**F(A.DETERMINED, ly=-8)).wait(0.5)
bowly.pose(0.3, "out", arms="hold", sy=0.94).pose(0.2, "in", arms="up", sy=1.04)   # ...SHOOT
CONE = bowly.t
bowly.set(prop="")
marks["giant"]["cone"] = CONE + 1.0
marks["cone_flight"] = (CONE, CONE + 1.0, bowly.st["x"] + 85.0, BASE - 300.0)
ep.cue(CONE, "whoosh-medium-1s.wav", 0.4)
ep.cue(CONE + 1.0, C.boop(500, 900, 0.1), 0.5)
ep.cue(CONE + 1.1, "stinger-win-brass.wav", 0.5)
bowly.pose(0.2, sy=1.0).face(**F(A.BLISS)).wait(1.6)
bowly.face(**F(A.SMUG, lx=7, ly=-6)).wait(1.0)                              # (and next door's looks tiny)
A.smug_to_camera(ep, bowly, 1.2)

# ------------------------------------------------------------------ FINALE: timber... and PSSSSSHT
TILT = beats["timber..."] = bowly.t + 0.6
FALL = TILT + 2.4
marks["giant"]["tilt"], marks["giant"]["fall"] = TILT, FALL
ep.cue(TILT, C.creak(1.2), 0.5)
ep.cue(TILT + 1.2, C.creak(1.2), 0.55)
later(bowly, TILT + 0.3).face(**F(A.CONTENT, ly=-8)).wait(1.0)
bowly.face(**F(A.ALARM, ly=-8, eye=1.3)).wait(1.1)
ep.cue(FALL, C.slide_whistle(1300, 300, 1.2), 0.5)
LANDG = FALL + 1.2
ep.cue(LANDG, C.thwump(), 1.0)
ep.cue(LANDG, "dry-thud.wav", 0.7)
ep.shake(LANDG, 16, 0.6)
spray(LANDG, 1.6, NSX - 60.0, BASE - 160.0, (-500, 500), (-700, -200), n=40, size=16, seed=77, grav=700)
PSST = beats["PSSSSHT"] = LANDG + 0.5
ns("deflate", PSST)
ep.cue(PSST, C.air_brake(), 0.6)
ep.cue(PSST + 0.2, C.deflate(2.8), 0.6)
silences.append((FALL, PSST + 6.0))
BUMP = PSST + 1.5                                                         # (it clips Pidge on the way past)
later(pidge, BUMP).set(fly=1).arc(0.5, LAMP_X + 60.0, PERCH_Y + 60.0, -60, sx=-1.0)
pidge.arc(0.6, float(LAMP_X), float(PERCH_Y), -80, sx=1.0).set(fly=0)
ep.cue(BUMP, C.boop(900, 300, 0.2), 0.45)
spray(BUMP, 0.9, float(LAMP_X), PERCH_Y - 40.0, (-160, 160), (-160, 40), n=8, size=6, seed=33, grav=200)
SHEET = PSST + 3.0
marks["sheet"] = SHEET
ep.cue(SHEET, C.boop(500, 300, 0.12), 0.5)
later(bowly, LANDG).face(**F(A.ALARM, eye=1.4)).wait(PSST - LANDG + 0.4)
bowly.face(**F(A.ALARM, eye=1.2, ly=-8, lx=4)).wait(2.6)                     # (watching it zoom about the sky)
bowly.face(**A.DEADPAN).wait(1.4)                                             # ...on his head. Plastic.
ep.shot(SHEET + 0.4, "hold", cx=GX - 260.0, cy=430, zoom=1.5, ease=0.6)
bowly.pose(0.4, arms="up").pose(0.3, arms="hold")                             # he pulls it off... reads the label
LABEL = bowly.t
marks["label"] = (LABEL, LABEL + 3.2)
ep.cue(LABEL, "paper-handle-1.wav", 0.4)
bowly.face(**F(A.CONTENT, ly=6)).wait(1.6)
bowly.face(**F(A.DEADPAN, ly=0)).wait(1.6)                                   # INFLATABLE. All along.

# ------------------------------------------------------------------ TOPPER
TOPPER = beats["topper"] = bowly.t
biscuit.at(TOPPER).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, carry="carrot", carry2="carrot",
                       carry3="carrot_stub", wag=1, hot=0, run=0.0)
d_ = (FX + 46.0 - (GX - 520.0)) / 90.0                                       # Biscuit, out from under the fence,
biscuit.pose(d_, "linear", x=GX - 520.0, shown=FX - (GX - 520.0), run=d_ * 14)   # trots by. Three carrots.
ep.cue(TOPPER + 0.3, C.yip(1), 0.4)
ep.shot(TOPPER, "hold", cx=GX - 200.0, cy=450, zoom=1.25, ease=0.6)
later(bowly, TOPPER + 1.2).face(**F(A.DEADPAN, lx=6, ly=6)).wait(2.4)
bowly.face(**A.DEADPAN).wait(0.6)
bowly.pose(0.3, arms="reach").pose(0.2, arms="down")                      # he drops the plastic...
marks["dropped_sheet"] = (bowly.t, bowly.st["x"] + 110.0)
ep.cue(bowly.t, "paper-handle-2.wav", 0.4)
later(biscuit, bowly.t + 0.4).set(facing=1)
trot(biscuit, bowly.st["x"] + 130.0, 140.0)                               # ...Biscuit walks under it...
GHOST = biscuit.t
marks["ghost"] = GHOST
biscuit.wait(0.4)
trot(biscuit, FX - 30.0, 110.0)                                           # ...and off he goes. A ghost.
ep.cue(GHOST + 0.2, C.slide_whistle(600, 900, 1.2, vibrato=True), 0.3)    # (wooooo)
marks["sheet_left"] = biscuit.t                                           # (under the fence - the sheet snags, stays)
d_ = 350.0 / 110.0
biscuit.pose(d_, "linear", x=FX + 320.0, shown=0.0, run=biscuit.st["run"] + d_ * 14)
biscuit.set(visible=0)
later(pidge, GHOST + 0.8)
A.pidge_laugh(ep, pidge, 2.2)
ep.cue(pidge.t - 1.8, C.sad_trombone(), 0.6)
END = beats["end card"] = pidge.t + 0.3
TOTAL = END + 5.0
ep.cue(END, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.45)
ep.cue(END + 0.45, C.ta_da(), 0.4)

# ------------------------------------------------------------------ score
cuts = []
for a, b in sorted(silences + waltzes):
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


# ------------------------------------------------------------------ scene
class Scene:
    def __init__(self):
        self.far = S.paint_far()
        self.near_back = S.paint_road()
        self.near_front = S.paint_home(ice=False, tall_door=True)
        HOME_DOOR.plate = self.near_front
        self.snow = S.Snowfall(90, seed=7)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)

    # ---- next door's snowman (behind the fence)
    def neighbour(self, p, t):
        nsm = marks["ns"]
        d0 = nsm.get("deflate")
        x, y0 = NSX, NSB
        k4 = smooth01((t - nsm.get("fourth", 1e9)) / 0.7)
        sc = 1.0
        if d0 is not None and t >= d0:                                       # PSSSSSHT: zooming about the sky
            u = t - d0
            if u > 3.0:
                return
            pts = [(NSX, NSB - 250), (NSX - 220, 260), (LAMP_X, PERCH_Y - 40), (NSX - 420, 180), (GX - 280.0, 300)]
            k = min(1.0, u / 3.0) * (len(pts) - 1)
            i = min(int(k), len(pts) - 2)
            f = k - i
            cx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f
            cy = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
            sc = max(0.12, 1 - 0.8 * u / 3.0)
            p.rotate(cx, cy, u * 520)
            for dy, r in ((60, 90), (-60, 66), (-150, 50)):
                p.ell((cx - r * sc, cy + dy * sc - r * sc, cx + r * sc, cy + dy * sc + r * sc), SNOWY, w=0)
            p.rotate(0, 0, 0)
            return
        balls = [(96.0, 0.0)]
        if k4 > 0:
            balls = [(110.0 * k4, 0.0)] + balls
        y = y0
        centers = []
        for r, _ in balls + [(74.0, 0), (58.0, 0)]:
            if r <= 0:
                continue
            centers.append((y - r, r))
            y -= 2 * r - 6
        for cy, r in centers:
            p.ell((x - r, cy - r, x + r, cy + r), SNOWY, w=0)
        hy, hr = centers[-1]
        my, mr = centers[-2]
        lk = nsm.get("look")
        ox = 0.0
        if lk and lk[0] <= t < lk[1]:                                        # ...its head turns. To watch him.
            ox = -22 * smooth01((t - lk[0]) / 0.4) * (1 - smooth01((t - lk[1] + 0.4) / 0.4))
        x0 = x
        x = x0 + ox
        for ex in (-20, 20):                                                 # coal eyes
            p.ell((x + ex - 6, hy - 14 - 6, x + ex + 6, hy - 14 + 6), (40, 40, 48), w=0)
        p.poly([(x + 4, hy - 4), (x + 52, hy + 2), (x + 4, hy + 8)], (240, 130, 40), w=0)   # carrot
        for k in range(5):
            a = math.radians(200 + k * 35)
            p.ell((x + 24 * math.cos(a) - 4, hy + 22 + 10 * math.sin(a) - 4, x + 24 * math.cos(a) + 4,
                   hy + 22 + 10 * math.sin(a) + 4), (40, 40, 48), w=0)
        x = x0
        p.ell((x - 22, my - 30, x + 22, my + 14), (214, 48, 52), w=0)        # the "1st" rosette
        p.text((x, my - 8), "1st", 22, (255, 230, 120), stroke=0)
        if t >= nsm.get("lights", 1e9):                                      # fairy lights, blinking
            for k in range(14):
                a = k * 2 * math.pi / 14
                on = (int(t * 4) + k) % 3 != 0
                col = ((255, 80, 80), (255, 220, 80), (90, 200, 120), (90, 160, 255))[k % 4]
                lx_, ly_ = x + (mr + 2) * math.cos(a), my + (mr + 2) * math.sin(a)
                p.ell((lx_ - 6, ly_ - 6, lx_ + 6, ly_ + 6), col if on else (200, 204, 214), w=0)
        x = x0 + ox
        if t >= nsm.get("shades", 1e9):                                      # sunglasses
            p.rect((x - 40, hy - 26, x - 4, hy - 4), (30, 30, 36), r=6, w=0)
            p.rect((x + 4, hy - 26, x + 40, hy - 4), (30, 30, 36), r=6, w=0)
            p.line([(x - 4, hy - 18), (x + 4, hy - 18)], w=4, fill=(30, 30, 36))
        if t >= nsm.get("tophat", 1e9):                                      # a top hat
            top = hy - hr + 6
            p.rect((x - 62, top - 10, x + 62, top + 4), (30, 30, 36), r=3, w=0)
            p.rect((x - 40, top - 96, x + 40, top - 6), (30, 30, 36), r=4, w=0)
            p.rect((x - 40, top - 26, x + 40, top - 14), (214, 48, 52), r=0, w=0)
        x = x0
        for side in (-1, 1):                                                  # stick arms (one of them waves)
            sx0 = x + side * (mr - 8)
            waving = side > 0 and t >= nsm.get("wave", 1e9)
            ang = math.radians(-40 + (25 * math.sin((t - nsm.get("wave", 0)) * 6) if waving else 0))
            ex_, ey_ = sx0 + side * 110 * math.cos(ang), my + 110 * math.sin(ang)
            p.line([(sx0, my), (ex_, ey_)], w=6, fill=(110, 76, 46))

    def draw_mid(self, p, t):
        self.neighbour(p, t)

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        S.draw_smoke(p, t)
        HOME_DOOR.draw_back(p, t)
        for t0, x, r in marks["heaps"]:                                       # burst snowballs, in heaps
            if t >= t0:
                p.ell((x - r, BASE - r * 0.5, x + r, BASE + r * 0.3), (240, 244, 251), w=0)
        g = marks["giant"]
        if g and t >= g["pile0"]:
            self.giant(p, t, g)

    def giant(self, p, t, g):
        if t < g["shape"]:                                                     # a mountain of snow, growing
            k = smooth01((t - g["pile0"]) / (g["pile1"] - g["pile0"]))
            r = 30 + 250 * k
            p.ell((GX - r * 1.2, BASE - r * 1.4, GX + r * 1.2, BASE + r * 0.2), SNOWY, w=0)
            return
        if t < g["done"]:                                                      # rough shapes
            p.ell((GX - 140, BASE - 270, GX + 140, BASE + 10), SNOWY, w=0)
            p.ell((GX - 106, BASE - 460, GX + 106, BASE - 240), SNOWY, w=0)
            p.ell((GX - 74, BASE - 590, GX + 74, BASE - 445), SNOWY, w=0)
            return
        ang = 0.0
        if g["tilt"] and t >= g["tilt"]:
            ang = 6 * smooth01((t - g["tilt"]) / (g["fall"] - g["tilt"])) * (1 + 0.2 * math.sin((t - g["tilt"]) * 9))
        if g["fall"] and t >= g["fall"]:
            ang = 6 + 84 * min(1.0, ((t - g["fall"]) / 1.2) ** 2)
        if g["fall"] and t >= g["fall"] + 1.2:
            p.ell((GX + 160, BASE - 120, GX + 700, BASE + 10), SNOWY, w=0)     # (a long heap where it fell)
            return
        Z = 0.82                                                                # (scaled to fit the frame)

        def gx(v):
            return GX + (v - GX) * Z

        def gy(v):
            return BASE - (BASE - v) * Z

        p.rotate(GX, BASE, ang)
        p.ell((gx(GX - 170), gy(BASE - 340), gx(GX + 170), gy(BASE)), SNOWY, w=0)
        p.ell((gx(GX - 128), gy(BASE - 590), gx(GX + 128), gy(BASE - 334)), SNOWY, w=0)
        p.ell((gx(GX - 92), gy(BASE - 774), gx(GX + 92), gy(BASE - 590)), SNOWY, w=0)
        for ex in (-34, 34):
            p.ell((gx(GX + ex - 13), gy(BASE - 712 - 13), gx(GX + ex + 13), gy(BASE - 712 + 13)), (40, 40, 48), w=0)
        if t >= g.get("cone", 1e9):                                            # a traffic cone for a nose
            p.poly([(gx(GX - 18), gy(BASE - 690)), (gx(GX + 18), gy(BASE - 690)), (gx(GX + 120), gy(BASE - 664)),
                    (gx(GX - 18), gy(BASE - 660))], (240, 110, 40), w=0)
        p.rotate(0, 0, 0)

    # ---- in front of the characters
    def draw_front(self, p, t):
        HOME_DOOR.draw_front(p, t)                                             # (whoever's in the doorway is inside)
        bs = bowly.state_at(t)
        for t0, t1, x0, y0, x1, y1, hh, spin, prop in marks["flyers"]:          # things in the air
            if t0 <= t < t1:
                k = (t - t0) / (t1 - t0)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + hh * 4 * k * (1 - k)
                p.rotate(x, y, spin * k)
                R.PROPS[prop](p, x, y, 1, t)
                p.rotate(0, 0, 0)
        hb = ball_h.state_at(t)
        if hb["visible"] and t >= SWISH + 1.0:                                 # the snowman's face and finery
            x, y, r = hb["x"], hb["y"], hb["r"]
            m = marks["ms"]
            for item, ex in (("eye_l", -16), ("eye_r", 16)):
                if t >= m.get(item, 1e9):
                    p.ell((x + ex - 6, y - 12 - 6, x + ex + 6, y - 12 + 6), (40, 40, 48), w=0)
            for k in range(5):
                if t >= m.get(f"smile{k}", 1e9):
                    a = math.radians(200 + k * 35)
                    cx, cy = x + 20 * math.cos(a), y + 16 + 9 * math.sin(a) * -1
                    p.ell((cx - 4, cy - 4, cx + 4, cy + 4), (40, 40, 48), w=0)
            kind = None
            for tt, kk in marks["nose"]:
                if t >= tt:
                    kind = kk
            if kind in ("carrot", "carrot_half", "carrot_stub"):
                L = {"carrot": 46, "carrot_half": 26, "carrot_stub": 10}[kind]
                p.poly([(x + 6, y - 6), (x + 6 + L, y + 1), (x + 6, y + 7)], (240, 130, 40), w=0)
            elif kind == "chilli":
                R.PROPS["chilli"](p, x + 8, y + 1, 1, t)
            elif kind == "coal":
                p.ell((x - 2, y - 6, x + 12, y + 6), (40, 40, 48), w=0)
            mb = ball_m.state_at(t)
            if t >= m.get("scarf", 1e9):
                p.rect((x - r + 4, y + r - 14, x + r - 4, y + r + 6), (214, 48, 52), r=8, w=0)
                p.rect((x + r - 30, y + r - 6, x + r - 10, y + r + 50), (214, 48, 52), r=6, w=0)
            if t >= m.get("pipe", 1e9):
                R.PROPS["pipe"](p, x + 8, y + 22, 1, t)
            if t >= m.get("arms", 1e9):
                for side in (-1, 1):
                    sx0 = mb["x"] + side * (mb["r"] - 8)
                    p.line([(sx0, mb["y"]), (sx0 + side * 100, mb["y"] - 60)], w=6, fill=(110, 76, 46))
        st_ = marks.get("string")                                              # the string (carrot trap)
        if st_ and st_[0] <= t < st_[2]:
            fc_ = 1 if bs["facing"] >= 0 else -1
            hx, hy = (bs["x"] + 78 * fc_, bs["y"] - 150) if bs["arms"] == "hold" else (bs["x"] + 85, bs["y"] - 280)
            if t < st_[1]:
                ex_, ey_ = MSX + RH + 30.0, BASE - 2 * RB - 2 * RM - RH + 7
            else:
                b_ = biscuit.state_at(t)
                ex_, ey_ = b_["x"] - 60.0, b_["y"] - 62.0
            p.line([(hx, hy), ((hx + ex_) / 2, max(hy, ey_) + 30), (ex_, ey_)], w=2, fill=(90, 90, 100))
        for t0, t1, mode in marks["carry_ball"]:                               # the middle ball, carried / stuck
            if t0 <= t < (t1 or 1e9):
                if mode == "small":
                    rr = 30.0
                    cx, cy = bs["x"] + 4, bs["y"] - bs["lift"] - 300 - rr + 14
                    p.ell((cx - rr, cy - rr, cx + rr, cy + rr), SNOWY, w=0)
                    continue
                if mode == "above":
                    cx, cy = bs["x"] + 4, bs["y"] - bs["lift"] - 300 - RM + 20
                else:
                    cx, cy = bs["x"], bs["y"] - 250
                p.ell((cx - RM * 1.12, cy - RM * 1.12, cx + RM * 1.12, cy + RM * 1.12), SNOWY, w=0)
        f4, f4e = marks.get("fourth_mine"), marks.get("fourth_mine_end")
        if f4 and f4 <= t < f4e:                                               # his fourth ball, on top (wobbling)
            a = lean_at(t)
            p.rotate(MSX, BASE, a)
            cy4 = BASE - 2 * RB - 2 * RM - 2 * RH + 20 - 26
            p.ell((MSX - 30, cy4 - 30, MSX + 30, cy4 + 30), SNOWY, w=0)
            p.rotate(0, 0, 0)
        cl = marks.get("collapse")
        if cl and t >= cl[0]:                                                  # ...all of it, in a heap. on him.
            k = smooth01((t - cl[0]) / 0.25)
            top = BASE - 250 * k if t < cl[1] else BASE - 120
            p.ell((MSX - 150, top, MSX + 150, BASE + 30), SNOWY, w=0)
            if t < cl[1]:
                p.ell((MSX - 90, top - 30, MSX + 60, top + 70), (251, 253, 255), w=0)
        for t0, t1 in marks["facesplat"]:                                      # snowball, in the face
            if t0 <= t < t1:
                fx, fy = bs["x"] + 4, bs["y"] - 262
                p.ell((fx - 50, fy - 40, fx + 50, fy + 40), SNOWY, w=0)
                for ex in (-18, 18):
                    p.ell((fx + ex - 5, fy - 10 - 5, fx + ex + 5, fy - 10 + 5), (40, 40, 48), w=0)
        ds = marks.get("dropped_sheet")                                         # the sheet, dropped... then a ghost
        if ds and t >= ds[0]:
            gh = marks.get("ghost")
            sl = marks.get("sheet_left")
            if sl and t >= sl:                                                 # left behind, at the hole
                p.poly([(FX - 150, BASE), (FX - 120, BASE - 34), (FX - 40, BASE - 46), (FX - 6, BASE)],
                       (236, 240, 248), w=0)
            elif gh and t >= gh:
                b_ = biscuit.state_at(t)
                if b_["visible"]:
                    gx_, gy_ = b_["x"], BASE
                    p.poly([(gx_ - 150, gy_), (gx_ - 120, gy_ - 120), (gx_ + 40, gy_ - 150), (gx_ + 90, gy_ - 100),
                            (gx_ + 100, gy_), (gx_ + 60, gy_ - 20), (gx_ + 20, gy_), (gx_ - 30, gy_ - 20),
                            (gx_ - 80, gy_), (gx_ - 120, gy_ - 20)], (236, 240, 248), w=0)
                    for ex in (40, 66):
                        p.ell((gx_ + ex - 6, gy_ - 110, gx_ + ex + 6, gy_ - 96), (40, 40, 48), w=0)
            else:
                p.poly([(ds[1] - 90, BASE), (ds[1] - 60, BASE - 40), (ds[1] + 60, BASE - 36), (ds[1] + 90, BASE)],
                       (236, 240, 248), w=0)
        sh = marks["sheet"]                                                    # a deflated plastic snowman
        dsh = marks.get("dropped_sheet")
        if sh and t >= sh and bs["visible"] and not (dsh and t >= dsh[0]):
            lab = marks["label"]
            if lab and t >= lab[0]:
                hx, hy = bs["x"] + 90, bs["y"] - 160
                p.rect((hx - 70, hy - 110, hx + 70, hy + 40), (236, 240, 248), r=10, w=0)
                p.text((hx, hy - 60), "INFLATABLE", 15, (214, 48, 52), stroke=0)
                p.text((hx, hy - 34), "SNOWMAN", 15, (214, 48, 52), stroke=0)
                p.text((hx, hy - 6), "PRIZE KIT", 12, (90, 96, 110), stroke=0)
            else:
                hx, hy = bs["x"], bs["y"] - 330
                p.poly([(hx - 90, hy + 50), (hx - 60, hy - 30), (hx, hy - 50), (hx + 60, hy - 30), (hx + 90, hy + 50),
                        (hx + 30, hy + 20), (hx, hy + 40), (hx - 30, hy + 20)], (236, 240, 248), w=0)
        cf = marks.get("cone_flight")                                          # the cone, flying up to its face
        if cf and cf[0] <= t < cf[1]:
            k = (t - cf[0]) / (cf[1] - cf[0])
            x_ = cf[2] + (GX + 33 - cf[2]) * k
            y_ = cf[3] + (BASE - 676 * 0.82 - cf[3]) * k - 260 * 4 * k * (1 - k)
            p.rotate(x_, y_, 540 * k + 90)
            R.PROPS["cone"](p, x_, y_, 1, t)
            p.rotate(0, 0, 0)
        th0, th1 = marks["think"]                                              # dream: HIS is bigger. First prize.
        if th0 <= t < th1:
            hx, hy = bs["x"], bs["y"] - 262
            k = t - th0
            if k > 0:
                p.ell((hx + 37, hy - 79, hx + 55, hy - 61), (255, 255, 255), w=0)
            if k > 0.12:
                p.ell((hx + 57, hy - 117, hx + 83, hy - 91), (255, 255, 255), w=0)
            if k > 0.24:
                g = 0.6 + 0.4 * smooth01((k - 0.24) / 0.2)
                cx, cy = hx + 180, hy - 200
                for dx, dy, rx, ry in ((0, 0, 140, 90), (-90, -24, 70, 60), (92, -26, 72, 62), (-44, -64, 72, 54),
                                       (50, -66, 72, 56), (-84, 36, 60, 48), (86, 38, 62, 48)):
                    p.ell((cx + (dx - rx) * g, cy + (dy - ry) * g, cx + (dx + rx) * g, cy + (dy + ry) * g),
                          (255, 255, 255), w=0)
                if g > 0.99:                                                    # HIS: huge, first prize. Theirs: tiny.
                    for bx, by, rr in ((cx - 40, cy + 58, 40), (cx - 40, cy - 2, 30), (cx - 40, cy - 50, 22),
                                       (cx + 78, cy + 74, 20), (cx + 78, cy + 44, 14), (cx + 78, cy + 22, 10)):
                        p.ell((bx - rr, by - rr, bx + rr, by + rr), (176, 196, 228), w=0)
                    p.rect((cx - 62, cy - 86, cx - 18, cy - 70), (40, 42, 62), r=6, w=0)    # a bowler, of course
                    p.ell((cx - 54, cy - 104, cx - 26, cy - 78), (40, 42, 62), w=0)
                    p.ell((cx - 58, cy - 18, cx - 22, cy + 18), (214, 48, 52), w=0)        # the rosette
                    p.text((cx - 40, cy), "1st", 16, (255, 230, 120), stroke=0)
        for t0, dur, x, y, vx, vy, n, size, seed, grav in marks["sprays"]:    # bursts of snow
            if t0 <= t < t0 + dur:
                k = t - t0
                rnd = random.Random(seed)
                fade = 1 - (k / dur) ** 2
                for i in range(n):
                    vx_, vy_ = rnd.uniform(*vx), rnd.uniform(*vy)
                    px, py = x + vx_ * k, y + vy_ * k + grav * k * k
                    r = size * rnd.uniform(0.6, 1.2) * fade
                    if r > 1 and py < BASE + 30:
                        p.ell((px - r, py - r, px + r, py + r), (250, 252, 255), w=0)
        # hide whoever is running "behind" the snowman
        for key, who in (("hide_b", biscuit), ("hide_w", bowly)):
            for t0, t1 in marks.get(key, []):
                if t0 <= t < t1:
                    for cy, r in ((BASE - RB, RB), (BASE - 2 * RB - RM + 6, RM), (BASE - 2 * RB - 2 * RM - RH + 10, RH)):
                        p.ell((MSX - r, cy - r, MSX + r, cy + r), SNOWY, w=0)

    # ---- on the output frame
    def overlay(self, out, t):
        d = ImageDraw.Draw(out)
        self.snow.draw(d, t)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "The Snowman", (t - INTRO) / 0.5)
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
