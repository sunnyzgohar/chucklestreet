"""Chuckle Street - MR. BOWLY  S01E02  "Snow Shovel"

Goal (first 25 s): catch the 8:00 bus at the stop just beyond his gate. Obstacle: an overnight blizzard - his door
opens onto a wall of snow and the garden is waist-deep. Ticking clock: his wristwatch (close-ups 7:52 -> 7:59).
Fifteen attempts: shovel (Pidge kicks it all back), the shovel's revenge, straight up, Pidge steals the shovel,
the neighbour's snow, mittens, a snapped handle, a broom, a runaway snow-blower, a vacuum cleaner (and Pidge's
chorus line), a ladder bridge, tennis-racket snowshoes, skis (the waltz is back), tunnelling, a briefcase dig.
Finale: the bus doors shut, its slush turns him into a snowman. Topper: his watch says SAT. No work today.

    python s01e02_snow_shovel.py              full render -> out/S01E02_Snow_Shovel.mp4
    python s01e02_snow_shovel.py --beats      beat sheet
    python s01e02_snow_shovel.py --stills 9,40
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
OUT = ROOT / "out"
NAME = "S01E02_Snow_Shovel"

BASE, DOOR_X, GATE_X = S.BASE, S.DOOR_X, S.GATE_X
LAMP_X, PERCH_Y = S.LAMP_X, S.PERCH_Y
SNOW0, SNOW1 = 360.0, 1330.0          # the deep snow: from the doorstep to the gate
DEEP = 130.0                          # waist-deep
TOP = BASE - DEEP                     # the snow surface
SNOWMAN_X = 1380.0
FENCE_X = 1226.0                      # where the fence starts (crash point)


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ cast + props
ep = Episode("SNOW SHOVEL")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=float(DOOR_X), y=float(BASE), visible=0, prop="briefcase")
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=float(LAMP_X), y=float(PERCH_Y), facing=-1)
flock = [ep.actor(f"pigeon{k}", R.draw_pidge, R.PIDGE_DEFAULT, x=1700.0 + 60 * k, y=200.0, visible=0, facing=-1)
         for k in range(4)]
PROP = dict(x=0.0, y=float(BASE), spin=0.0, visible=0, sz=1.0)


def spun(shape):
    def draw(p, s, face, t, blink=0.0):
        if not s["visible"]:
            return
        p.rotate(s["x"], s["y"], s["spin"])
        shape(p, s, t)
        p.rotate(0, 0, 0)
    return draw


def _shovel_ground(p, s, t):
    """A shovel on the ground; pivot (x, y) = the blade. spin 0 = lying flat with the handle to the left;
    spin 96 = handle swung right up and over (the rake gag); spin 90 = leaning upright."""
    x, y = s["x"], s["y"]
    p.line([(x, y), (x - 280, y)], w=8, fill=(150, 104, 62))
    p.poly([(x - 6, y - 14), (x + 44, y - 18), (x + 48, y + 14), (x - 6, y + 12)], (204, 60, 52), w=0)


def _case(p, s, t):
    R.PROPS["briefcase"](p, s["x"], s["y"], 1, t)


def _canister(p, s, t):
    x, y, k = s["x"], s["y"], s["sz"]
    r = 34 * k
    p.ell((x - r * 1.25, y - 2 * r, x + r * 1.25, y), (90, 150, 200), w=0)
    p.rect((x - 10, y - 2 * r - 10, x + 10, y - 2 * r + 4), (60, 64, 74), r=3, w=0)
    for dx in (-r * 0.8, r * 0.8):
        p.ell((x + dx - 8, y - 10, x + dx + 8, y + 6), (40, 40, 48), w=0)


def _ladder(p, s, t):
    """A ladder lying flat (on the snow); (x, y) = its middle."""
    x, y = s["x"], s["y"]
    p.rect((x - 150, y - 12, x + 150, y), (176, 128, 74), r=3, w=0)
    for k in range(9):
        rx = x - 140 + k * 35
        p.rect((rx, y - 12, rx + 6, y), (120, 84, 46), r=1, w=0)


def _fan(p, s, t):
    """A big electric fan on a stand, facing right; its blades spin while marks['fan'] is on."""
    x, y = s["x"], s["y"]
    p.rect((x - 34, y - 12, x + 34, y), (70, 74, 86), r=4, w=0)
    p.rect((x - 5, y - 130, x + 5, y - 10), (90, 96, 110), r=2, w=0)
    p.ell((x - 64, y - 214, x + 64, y - 86), (226, 230, 238), w=0)
    on = marks["fan"][0] <= t < marks["fan"][1]
    a0 = (t * 25.0) if on else 0.3
    for k in range(3):
        ang = a0 + k * 2 * math.pi / 3
        bx, by = x + 34 * math.cos(ang), y - 150 + 34 * math.sin(ang)
        p.ell((bx - 22, by - 22, bx + 22, by + 22), (90, 150, 210), w=0)
    p.ell((x - 12, y - 162, x + 12, y - 138), (60, 64, 74), w=0)


shovel_g = ep.actor("shovel", spun(_shovel_ground), PROP, is_prop=True, x=212.0, y=float(BASE - 2), spin=96.0,
                    visible=1)
case_g = ep.actor("case", spun(_case), PROP, is_prop=True)
canister = ep.actor("canister", spun(_canister), PROP, is_prop=True)
ladder = ep.actor("ladder", spun(_ladder), PROP, is_prop=True)
fan = ep.actor("fan", spun(_fan), PROP, is_prop=True)

silences, galops, waltzes = [], [], []
beats = {}
marks = dict(door=[], wall=None, dig=[], sprays=[], lumps=[], caps=[], floured=[], watch=[], think=(0, 0),
             blade=None, blower=(0, 0), hose=(0, 0), tunnel=None, bus=None, snowman=None, arm=(0, 0),
             white_pigeons=(0, 0), pidge_buried=(0, 0), snowhands=(0, 0), shovel_fall=None, fan=(0, 0))
last = {"toss": 0.0}


# ------------------------------------------------------------------ helpers
def dig(t, x0, x1, level=0.0, dur=0.2):
    """Change the snow depth over [x0, x1] to `level` (0 = cleared, 1 = waist-deep) starting at t."""
    marks["dig"].append((t, dur, x0, x1, level))


def spray(t, dur, x, y, vx, vy, n=14, size=9, seed=1, grav=900.0):
    marks["sprays"].append((t, dur, x, y, vx, vy, n, size, seed, grav))


def lump(t, dur, x0, y0, x1, y1, h=-160.0, size=30):
    marks["lumps"].append((t, dur, x0, y0, x1, y1, h, size))


def follow(t, cut=False, ease_s=0.7, zoom=1.25, cy=450.0, dx=60.0):          # wider than E1: he is waist-deep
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


def idea(a, notes=("C6", "G6")):
    a.set(idea=1).face(**A.SMUG)
    ep.cue(a.t, "pop-1.wav", 0.4)
    ep.cue(a.t, C.xylo_run(list(notes), step=0.07), 0.3)
    return a.wait(1.0).set(idea=0)


RUMMAGE = (("drop-item.wav", "impact-wood-light.wav", "coins-clink-sequence.wav"),
           ("paper-shuffle.wav", "impact-soft-1.wav", "drop-item.wav"),
           ("impact-wood-light.wav", "coin-clink.wav", "impact-soft-3.wav"))


def at_door(a, t, sound="drop-item.wav", **kv):
    """CUT: a moment later - crashing about inside the house... and out he comes with the next bright idea,
    showing it off to us first."""
    a.at(t).set(visible=0)
    ep.shot(t, "hold", cut=True, cx=600, cy=450, zoom=1.25)
    sounds = RUMMAGE[int(t * 3) % 3]
    for k, snd in enumerate(sounds):
        ep.cue(t + 0.3 + 0.5 * k, snd, 0.35)
    ep.cue(t + 0.3 + 0.5 * len(sounds), sound, 0.35)
    st = dict(visible=1, x=float(DOOR_X), y=float(BASE), facing=1, legs="stand", arms="down", prop="", rot=0.0,
              lift=0.0, sx=1.0, sy=1.0, bend=0.0, sink=0.0, lean=0.0, mittens=0, rackets=0, skis=0, stars=0)
    st.update(kv)
    a.wait(0.9 + 0.5 * len(sounds)).set(**st).face(**A.SMUG)
    a.walk(340.0, speed=90, arms=st.get("arms", "down")).set(arms=st.get("arms", "down"))
    return A.smug_to_camera(ep, a, 0.9)


def watch(t, minute, second=0, dur=1.8, push=False):
    marks["watch"].append((t, t + dur, minute, second, push))
    ep.cue(t, C.tick_tock(int(dur / 0.5) + 1), 0.5)


def check_watch(a, minute, second=0, dur=1.8, push=False):
    a.pose(0.3, arms="watch").face(**F(A.CONTENT, ly=5, lx=4))
    watch(a.t, minute, second, dur, push)
    return a.wait(dur).pose(0.25, arms="down")


def crunch_walk(a, to_x, speed=70.0, arms="balance"):
    n0 = len(a.steps)
    a.walk(to_x, speed=speed, arms=arms, rate=9)
    for st in a.steps[n0:]:
        ep.cue(st, C.scrape(0.18), 0.25)
    return a


def shovel_cycle(a, face_x, toss_back=True, step=True):
    """One shovelful: dig in, scoop, toss over the shoulder, step into the gap. Returns the new dig face."""
    t = a.t
    fc = 1 if a.st["facing"] >= 0 else -1
    ep.cue(t + 0.05, C.scrape(), 0.45)
    a.set(arms="dig", prop="shovel_dig").wait(0.18).set(prop="shovel_dig_snow")
    if fc > 0:
        dig(t + 0.12, face_x - 4, face_x + 34, 0.0, 0.16)
    else:
        dig(t + 0.12, face_x - 34, face_x + 4, 0.0, 0.16)
    a.pose(0.18, "out", arms="toss", prop="shovel_toss_snow")
    tt = a.t
    last["toss"] = tt
    a.set(prop="shovel_toss")
    if toss_back:
        bx, by = a.st["x"] - 40 * fc, BASE - 300
        spray(tt, 0.9, bx, by, (-260 * fc, -120 * fc), (-260, -60), n=10, size=11, seed=int(tt * 10))
        ep.cue(tt + 0.55, C.thwump(), 0.18)
    a.pose(0.16, arms="dig", prop="shovel_dig")
    if step:
        a.pose(0.16, x=a.st["x"] + 34.0 * fc)
    return face_x + 34 * fc


def pidge_kick(b, n, x0, x1, gain=0.25):
    """Pidge (standing on the snow behind him) kicks snow back into his trench like a chicken scratching."""
    t0 = b.t
    for k in range(n):
        b.pose(0.1, "in", peck=0.7, sy=0.92).pose(0.12, "out", peck=0.0, sy=1.0)
        tk = b.t
        fc = 1 if b.st["facing"] >= 0 else -1
        spray(tk - 0.12, 0.7, b.st["x"] - 18 * fc, TOP - 4, (-240 * fc, -60 * fc), (-200, -60), n=7, size=8,
              seed=int(tk * 13))
        ep.cue(tk - 0.1, C.scrape(0.12), gain)
    dig(t0 + 0.2, x0, x1, 0.9, max(0.3, b.t - t0))
    ep.cue(b.t, C.thwump(), 0.2)
    return b


def floomp(a, t=None):
    t = a.t if t is None else t
    ep.cue(t, C.thwump(), 0.7)
    spray(t, 0.9, a.st["x"], TOP, (-220, 220), (-280, -80), n=14, size=10, seed=int(t * 7))


# ------------------------------------------------------------------ cold open: the blizzard, then the wall of snow
INTRO, TITLE_END = 3.4, 6.6
STORM_END = 8.0
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
ep.shot(0.0, "hold", cx=800, cy=450, zoom=1.0)
ep.cue(INTRO, "whoosh-long-2s.wav", 0.25)
ep.cue(INTRO + 1.8, "whoosh-long-2s.wav", 0.2)
OPEN = 9.0
marks["door"].append((OPEN, True))
ep.shot(OPEN - 1.0, "hold", cx=540, cy=460, zoom=1.45, ease=1.0)
ep.cue(OPEN - 0.6, "bell-ding.wav", 0.15)                             # (an alarm clock, somewhere inside)
ep.cue(OPEN, C.creak(), 0.5)
POKE, PEEK0, PEEK1, PUNCH, SHOVE = OPEN + 1.4, OPEN + 1.9, OPEN + 3.4, OPEN + 3.9, OPEN + 4.6
marks["wall"] = (OPEN, POKE, PEEK0, PEEK1, PUNCH, SHOVE)
ep.cue(POKE, C.boop(900, 1300, 0.06), 0.4)
ep.cue(PEEK0 + 0.9, C.boop(500, 600, 0.05), 0.2)
ep.cue(PUNCH, C.thwump(), 0.35)
ep.cue(SHOVE, C.zip_up(0.3), 0.3)
ep.cue(SHOVE + 0.45, C.thwump(), 0.6)
ep.cue(SHOVE + 0.45, "dry-thud.wav", 0.4)
spray(SHOVE + 0.45, 0.8, 440.0, BASE - 20, (-150, 250), (-260, -80), n=16, size=10, seed=2)
bowly.at(SHOVE).set(visible=1, arms="push").face(**F(A.DETERMINED, lx=4))
bowly.wait(0.6).pose(0.25, arms="down").face(**A.CONTENT)
bowly.walk(330.0, speed=90)
bowly.set(prop="")
case_g.at(bowly.t).set(visible=1, x=252.0, y=float(BASE - 40))
check_watch(bowly, 52)                                                # 7:52
bowly.face(**F(A.CONTENT, lx=7, ly=-2)).wait(0.4)
SIGN = beats["the bus stop, 8:00"] = bowly.t
ep.shot(SIGN, "hold", cut=True, cx=float(S.BUS_STOP_X), cy=BASE - 250.0, zoom=2.2)
ep.cue(SIGN, "bell-ding.wav", 0.45)
bowly.wait(1.6)
THINK = bowly.t
ep.shot(THINK, "hold", cut=True, cx=540, cy=400, zoom=1.3)
marks["think"] = (THINK + 0.2, THINK + 2.4)
ep.cue(THINK + 0.2, "pop-1.wav", 0.35)
ep.cue(THINK + 0.35, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.09), 0.25)
bowly.face(**F(A.BLISS, ly=-3)).wait(2.4)                             # the 8:00 bus. Warm. Dry. Lovely.
ep.cue(bowly.t, "pop-2.wav", 0.35)
bowly.face(**F(A.CONTENT, lx=7, ly=4)).wait(0.6)
bowly.face(**F(A.DEADPAN, lx=7, ly=4)).wait(0.6)                     # ...between here and there: THAT
bowly.pose(0.3, x=372.0).face(**F(A.ALARM, eye=1.2))                  # one foot in... FREEZING
ep.cue(bowly.t, C.slide_whistle(600, 1500, 0.25), 0.35)
bowly.arc(0.35, 320.0, float(BASE), -60)
ep.cue(bowly.t, C.drumroll(0.6), 0.15)
for k in range(5):
    bowly.pose(0.06, x=323.0).pose(0.06, x=317.0)
bowly.face(**A.DEADPAN).wait(0.5)
bowly.set(facing=-1).pose(0.3, arms="reach")
shovel_g.at(bowly.t).set(visible=0)
bowly.set(prop="shovel", arms="hold", facing=1).face(**A.DETERMINED)
ep.cue(bowly.t, "drop-item.wav", 0.25)
A.smug_to_camera(ep, bowly, 0.9)

# ------------------------------------------------------------------ ATTEMPT 1: the shovel (and Pidge)
A1 = beats["attempt 1: shovel"] = bowly.t
follow(A1, ease_s=0.6)
bowly.walk(350.0, speed=80, arms="hold").set(arms="hold")
face = SNOW0
for k in range(4):
    face = shovel_cycle(bowly, face)
bowly.set(arms="down", prop="shovel")                                 # step onto the cleared path...
bowly.face(**F(A.ALARM, ly=4)).pose(0.6, "linear", legs="walk", arms="windmill", phase=bowly.st["phase"] + 20,
                                     arm_phase=bowly.st["arm_phase"] + 1.2)    # ...ICE. Again.
ep.cue(bowly.t - 0.6, C.slide_whistle(700, 1300, 0.5), 0.35)
bowly.pose(0.2, legs="stand", arms="balance").wait(0.4)
bowly.face(**F(A.DEADPAN, ly=6)).wait(0.6)
bowly.face(**A.DEADPAN).wait(1.1)                                     # (not again.)
bowly.pose(0.2, arms="hold")
for k in range(3):
    face = shovel_cycle(bowly, face)
later(pidge, bowly.t - 2.0)
A.pidge_fly(ep, pidge, 470.0, TOP, 1.2, -80)                          # Pidge lands on the snow behind him...
pidge.set(facing=1)
ep.cue(bowly.t + 0.2, C.xylo_run(["C6", "E6", "G6", "E6"], step=0.12), 0.25)   # (he whistles while he works)
face = shovel_cycle(bowly, face, toss_back=False)                     # ...and gets a whole shovelful
TP = last["toss"]
lump(TP, 0.45, bowly.st["x"] - 40, BASE - 300, 470.0, TOP - 30, h=-60, size=34)
marks["pidge_buried"] = (TP + 0.45, TP + 2.1)
ep.cue(TP + 0.45, C.thwump(), 0.6)
spray(TP + 2.1, 0.7, 470.0, TOP - 30, (-160, 160), (-220, -60), n=12, size=9, seed=5)
later(pidge, TP + 2.1).pose(0.08, sx=0.8).pose(0.08, sx=1.2).pose(0.08, sx=1.0).face(lid_l=0.6)
ep.cue(TP + 2.2, C.coo(2), 0.35)                                      # (Pidge, not amused)
pidge.wait(0.8)
for k in range(2):
    face = shovel_cycle(bowly, face)
later(pidge, bowly.t - 1.0).set(facing=1)
pidge_kick(pidge, 4, 380.0, 470.0)                                    # ...revenge: it all goes back in
later(bowly, pidge.t + 0.1).face(**F(A.CONTENT, lx=-6))
bowly.set(facing=-1).face(**F(A.ANNOYED, lx=0))                       # turns round...
pidge.face(lid_l=0.0).wait(0.1).set(facing=-1)                        # ...Pidge: innocent. Just looking at clouds.
ep.cue(pidge.t, C.tweet(2), 0.3)
bowly.wait(1.3).set(facing=1).face(**A.DETERMINED)
for k in range(2):
    face = shovel_cycle(bowly, face)
later(pidge, bowly.t - 1.3).set(facing=1)
pidge_kick(pidge, 3, 470.0, 560.0)
later(bowly, pidge.t + 0.05).set(facing=-1).face(**F(A.ANNOYED, lx=-3))
pidge.set(facing=-1).face(lid_l=0.0)
ep.cue(pidge.t, C.tweet(2), 0.3)
bowly.wait(1.0).set(facing=1).face(**A.DETERMINED)
face = shovel_cycle(bowly, face)
later(pidge, bowly.t - 0.2).set(facing=1)
pidge_kick(pidge, 2, 560.0, 620.0)
CAUGHT = beats["caught you!"] = bowly.t + 0.1
later(bowly, CAUGHT).set(facing=-1).face(**F(A.ANNOYED, eye=1.2))
silences.append((CAUGHT, CAUGHT + 0.8))
bowly.wait(0.5).pose(0.15, arms="toss").pose(0.2, "in", arms="dig")   # SWING...
ep.cue(bowly.t, "whoosh-short.wav", 0.4)
later(pidge, CAUGHT + 0.55).set(fly=1).pose(0.4, "out", y=TOP - 130.0).set(fly=0)   # ...Pidge hops up. Missed.
ep.cue(bowly.t, C.slide_whistle(700, 1500, 0.5), 0.35)
for k in range(2):                                                     # ...the swing spins him round
    bowly.pose(0.14, sx=-1.0).pose(0.14, sx=1.0)
bowly.face(**A.ALARM).pose(0.15, "in", legs="sit", arms="up")         # ...and down he sits
ep.cue(bowly.t, C.bonk(), 0.6)
ep.cue(bowly.t, "dry-thud.wav", 0.45)
bowly.set(prop="", arms="down", facing=1)
XB = bowly.st["x"] - 40.0                                             # the shovel lands just behind him
shovel_g.at(bowly.t).set(visible=1, x=XB, y=float(BASE - 4), spin=0.0)
ep.cue(bowly.t + 0.1, "drop-item.wav", 0.3)
pidge.wait(0.3)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.4, -100)
bowly.face(**A.DEADPAN).wait(1.0)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 2: the shovel's revenge (twice)
A2 = beats["attempt 2: stepping on the shovel"] = bowly.t
A.stand_up(ep, bowly, 0.5)
bowly.set(facing=-1).face(**F(A.CONTENT, ly=6, lx=4)).wait(0.6)      # where's the shovel...
bowly.walk(XB + 34.0, speed=50)                                        # ...one step - onto the blade
WHACK = beats["WHACK"] = bowly.t
shovel_g.at(WHACK).pose(0.13, "in", spin=96.0)
ep.cue(WHACK + 0.13, C.bonk(), 0.9)
ep.cue(WHACK + 0.13, "impact-wood-light.wav", 0.6)
ep.shake(WHACK + 0.13, 10, 0.35)
bowly.wait(0.13).set(stars=1).face(**F(A.ALARM, eye=1.3)).pose(0.2, "out", x=bowly.st["x"] + 30.0, sy=0.92)
shovel_g.pose(0.35, "in", spin=0.0)
ep.cue(shovel_g.t, "drop-item.wav", 0.25)
bowly.pose(0.2, "back", sy=1.0).face(**F(A.DEADPAN, eye=1.1)).wait(1.3)
bowly.set(stars=0).face(**F(A.ANNOYED, ly=7, eye=1.1)).wait(0.6)     # glares at it...
bowly.walk(XB + 34.0, speed=40)
ep.cue(bowly.t, "stamp-thud.wav", 0.5)                                # ...and STAMPS on it. Who's the boss.
bowly.pose(0.1, sy=0.9).face(**F(A.SMUG, ly=6))
WHACK2 = bowly.t
shovel_g.at(WHACK2).pose(0.13, "in", spin=96.0)
ep.cue(WHACK2 + 0.13, C.bonk(), 1.0)
ep.cue(WHACK2 + 0.13, "impact-wood-light.wav", 0.7)
ep.shake(WHACK2 + 0.13, 12, 0.4)
silences.append((WHACK, WHACK2 + 3.4))
bowly.wait(0.13).set(stars=1).face(**F(A.ALARM, eye=1.4)).pose(0.2, "out", x=bowly.st["x"] + 26.0, sy=1.0)
bowly.pose(0.25, "in", legs="sit", arms="up")
ep.cue(bowly.t, "dry-thud.wav", 0.5)
shovel_g.at(WHACK2 + 0.13).pose(0.35, "in", spin=0.0)
A.dizzy(ep, bowly.set(arms="down"), 1.8)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 3: straight up
A3 = beats["attempt 3: straight up"] = bowly.t
A.stand_up(ep, bowly, 0.5)
bowly.walk(XB + 30.0, speed=60).set(facing=-1).pose(0.4, arms="pick", bend=50.0)   # picks it up - CAREFULLY
shovel_g.at(bowly.t).set(visible=0)
bowly.set(prop="shovel_dig").pose(0.3, "back", bend=0.0, arms="dig").set(facing=1).face(**A.DETERMINED)
bowly.walk(face - 10.0, speed=80, arms="dig").set(arms="dig")
face = shovel_cycle(bowly, face)
bowly.set(arms="dig", prop="shovel_dig_snow")
ep.cue(bowly.t, C.scrape(), 0.45)
dig(bowly.t, face - 4, face + 34, 0.0, 0.16)
face += 34
bowly.pose(0.2, "out", arms="up", prop="shovel_toss_snow")            # a big one - UP it goes...
UP = bowly.t
bowly.set(prop="shovel_toss")
lump(UP, 1.1, bowly.st["x"] + 10, BASE - 380.0, bowly.st["x"] + 4, BASE - 340.0, h=-260, size=34)
ep.cue(UP, C.slide_whistle(600, 1500, 0.5), 0.3)
ep.cue(UP + 0.6, C.slide_whistle(1500, 500, 0.5), 0.3)
bowly.face(**F(A.CONTENT, ly=-8)).wait(0.6)
bowly.face(**F(A.ALARM, ly=-8))
LAND = UP + 1.1
ep.cue(LAND, C.thwump(), 0.7)
marks["caps"].append((LAND, LAND + 4.0))
later(bowly, LAND).pose(0.12, "in", sy=0.88).pose(0.2, "back", sy=1.0, arms="down")
bowly.face(**A.DEADPAN).wait(1.8)                                     # ...SPLAT. On his hat.
pidge_claps(bowly.t)
bowly.wait(2.0)

# ------------------------------------------------------------------ ATTEMPT 4: Pidge steals the shovel
A4 = beats["attempt 4: Pidge steals the shovel"] = bowly.t
bowly.set(prop="").pose(0.3, arms="tip")                               # puts it down to wipe his hat...
shovel_g.at(bowly.t - 0.3).set(visible=1, x=bowly.st["x"] + 96.0, y=float(BASE - 4), spin=0.0)
ep.cue(bowly.t, C.shaker(2), 0.3)
spray(bowly.t, 0.6, bowly.st["x"], BASE - 350, (-120, 120), (-160, -40), n=9, size=9, seed=21)
bowly.pose(0.3, arms="down").face(**A.CONTENT)
SWOOP = bowly.t - 0.4
later(pidge, SWOOP - 1.2)
A.pidge_fly(ep, pidge, bowly.st["x"] + 150.0, float(BASE - 4), 1.2, -60)   # ...SWOOP
pidge.set(facing=-1, carry="shovel").face(lid_l=0.5)
shovel_g.at(pidge.t).set(visible=0)
ep.cue(pidge.t, C.boop(700, 1200, 0.1), 0.35)
STOLEN = pidge.t
pidge.set(fly=1, facing=1).pose(0.9, "inout", x=840.0, y=TOP).set(fly=0, facing=-1)   # lands up ahead. Waits.
bowly.at(max(bowly.t, STOLEN)).face(**F(A.ALARM, lx=7)).wait(0.6)
bowly.face(**F(A.ANNOYED, lx=7))
follow(bowly.t, ease_s=0.5)
crunch_walk(bowly, 800.0, speed=110, arms="reach")                     # wading after it...
later(pidge, bowly.t - 0.2)
A.pidge_fly(ep, pidge, 980.0, TOP, 0.6, -70)                          # ...hop
pidge.set(facing=-1, carry="shovel")
crunch_walk(bowly, 950.0, speed=110, arms="reach")
later(pidge, bowly.t - 0.2)
A.pidge_fly(ep, pidge, 1110.0, TOP, 0.6, -70)                         # ...hop
pidge.set(facing=-1, carry="shovel")
crunch_walk(bowly, 1085.0, speed=110, arms="reach")
bowly.face(**F(A.DETERMINED, lx=4)).pose(0.25, arms="reach").wait(0.2)
later(pidge, bowly.t - 0.1)
A.pidge_fly(ep, pidge, 960.0, TOP, 0.6, -70)                          # ...hop - BACK the other way
pidge.set(facing=1, carry="shovel")
bowly.set(facing=-1).face(**F(A.ANNOYED, eye=1.2)).wait(0.4)
crunch_walk(bowly, 995.0, speed=110, arms="reach")
bowly.face(**F(A.DETERMINED, lx=-4)).pose(0.25, arms="up")            # GOT YOU...
later(pidge, bowly.t - 0.3).set(fly=1).pose(0.4, "out", y=TOP - 280.0, x=1000.0)   # ...straight up. And drops it.
DROPS = pidge.t
pidge.set(carry="")
marks["shovel_fall"] = (DROPS, 1000.0, TOP - 330.0)
ep.cue(DROPS, C.slide_whistle(1400, 500, 0.4), 0.3)
ep.cue(DROPS + 0.4, C.bonk(), 0.9)
ep.cue(DROPS + 0.4, "impact-wood-light.wav", 0.6)
ep.shake(DROPS + 0.4, 10, 0.35)
silences.append((DROPS + 0.4, DROPS + 3.0))
bowly.at(max(bowly.t, DROPS + 0.4)).set(stars=1).face(**F(A.ALARM, eye=1.3)).pose(0.2, "in", sy=0.86)
bowly.pose(0.25, "back", sy=1.0, arms="down")
shovel_g.at(DROPS + 0.55).set(visible=1, x=1060.0, y=TOP + 2.0, spin=-12.0)   # (it lands on the snow)
pidge.set(fly=0)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.0, -60)
bowly.face(**F(A.DEADPAN, eye=1.1)).wait(1.6).set(stars=0)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 5: the neighbour
A5 = beats["attempt 5: the neighbour's snow"] = bowly.t
bowly.pose(0.3, arms="reach")
shovel_g.at(bowly.t).set(visible=0)
bowly.set(prop="shovel_dig", arms="dig").face(**A.DETERMINED)         # right. Dig from HERE then.
face5 = bowly.st["x"] + 10.0
for k in range(2):
    face5 = shovel_cycle(bowly, face5)
L1 = bowly.t + 0.2                                                    # FLUMP - over the fence, onto his head
lump(L1, 1.1, 1700.0, 380.0, bowly.st["x"] + 6, BASE - 330.0, h=-150, size=40)
ep.cue(L1 + 1.1, C.thwump(), 0.8)
marks["caps"].append((L1 + 1.1, L1 + 4.0))
bowly.wait(1.1).pose(0.12, "in", sy=0.88).pose(0.2, "back", sy=1.0)
bowly.face(**F(A.ALARM, eye=1.2)).wait(0.5)
bowly.face(**F(A.ANNOYED, lx=7, ly=-3)).wait(1.0)                     # ...from next door?
bowly.set(arms="dig", prop="shovel_dig_snow").wait(0.2)               # RIGHT. Have it back.
bowly.pose(0.2, "out", arms="up", prop="shovel_toss_snow")
BACK1 = bowly.t
bowly.set(prop="shovel_toss")
lump(BACK1, 1.0, bowly.st["x"] + 10, BASE - 380.0, 1720.0, 380.0, h=-180, size=36)
ep.cue(BACK1, "whoosh-medium-1s.wav", 0.35)
ep.cue(BACK1 + 1.1, C.boop(260, 180, 0.18), 0.35)                    # (oof)
bowly.face(**F(A.SMUG, lx=7)).wait(1.3)
L2 = bowly.t                                                          # another one comes back - bigger
lump(L2, 1.0, 1700.0, 360.0, bowly.st["x"] - 30, TOP + 10, h=-170, size=50)
ep.cue(L2 + 1.0, C.thwump(), 0.8)
dig(L2 + 1.0, bowly.st["x"] - 80, bowly.st["x"] + 20, 1.0, 0.15)
bowly.wait(1.0).face(**F(A.ALARM, eye=1.2)).wait(0.4)
bowly.face(**F(A.ANNOYED, eye=1.2, lx=7))
bowly.set(arms="dig", prop="shovel_dig_snow").wait(0.15)
bowly.pose(0.2, "out", arms="up", prop="shovel_toss_snow")            # ...and back it goes. BIGGER.
BACK2 = bowly.t
bowly.set(prop="shovel_toss")
lump(BACK2, 1.0, bowly.st["x"] + 10, BASE - 380.0, 1720.0, 380.0, h=-180, size=50)
ep.cue(BACK2, "whoosh-medium-1s.wav", 0.4)
ep.cue(BACK2 + 1.1, C.boop(220, 150, 0.25), 0.4)                     # (OOF)
bowly.face(**F(A.SMUG, lx=7)).wait(1.4)                               # ha.
BLAST = beats["the neighbour's blower"] = bowly.t + 0.2               # ...then: the neighbour's SNOW-BLOWER
ep.cue(BLAST - 0.3, C.motor(2.8, 52.0), 0.4)
for k in range(7):
    spray(BLAST + k * 0.3, 1.4, 1640.0, 420.0, (-560, -300), (-180, -40), n=12, size=12, seed=30 + k, grav=420)
dig(BLAST + 0.8, 980.0, 1250.0, 1.0, 1.6)
later(bowly, BLAST + 0.3).face(**F(A.ALARM, lx=7, eye=1.3)).pose(0.5, arms="up")
marks["caps"].append((BLAST + 1.4, BLAST + 5.6))
marks["floured"].append((BLAST + 1.6, BLAST + 5.6))
silences.append((BLAST + 2.2, BLAST + 5.0))
bowly.wait(1.4).pose(0.3, arms="down").face(**A.DEADPAN).wait(1.8)  # snowed under. By the neighbour.
ep.cue(bowly.t, C.shaker(3), 0.35)
bowly.pose(0.12, x=bowly.st["x"] + 5).pose(0.12, x=bowly.st["x"] - 5).pose(0.12, x=bowly.st["x"])
check_watch(bowly.set(prop=""), 54)                                   # 7:54

# ------------------------------------------------------------------ ATTEMPT 6: mittens
A6 = beats["attempt 6: frozen fingers, mittens"] = bowly.t
bowly.pose(0.3, arms="watch").face(**F(A.ALARM, ly=4))                # his fingers... frozen
ep.cue(bowly.t, C.hiss(0.5), 0.25)
ep.cue(bowly.t + 0.6, C.hiss(0.5), 0.25)
bowly.wait(1.2).set(mittens=1).pose(0.3, arms="shrug").face(**A.SMUG)   # MITTENS. Toasty.
ep.cue(bowly.t, C.boop(500, 900, 0.1), 0.35)
bowly.wait(0.8)
for k in range(3):                                                    # ...but he can't grip a thing
    bowly.set(prop="shovel", arms="hold").wait(0.4)
    bowly.set(prop="")
    ep.cue(bowly.t, "drop-item.wav", 0.35)
    shovel_g.at(bowly.t).set(visible=1, x=bowly.st["x"] + 110.0, y=TOP + 2.0, spin=50.0).pose(0.25, "in", spin=-8.0)
    bowly.face(**F(A.ANNOYED, ly=5)).wait(0.45)
    shovel_g.at(bowly.t).set(visible=0)
bowly.face(**A.DETERMINED).pose(0.3, arms="dig")                      # fine - with his HANDS then
ep.cue(bowly.t, C.scrape(0.3), 0.4)
bowly.wait(0.4).pose(0.35, "out", arms="shrug")
marks["snowhands"] = (bowly.t - 0.2, bowly.t + 2.6)                   # ...two giant snowballs for hands
bowly.face(**F(A.CONTENT, ly=-2, lx=-4)).wait(0.7).face(**F(A.CONTENT, ly=-2, lx=4)).wait(0.7)
bowly.face(**A.DEADPAN).wait(0.9)
ep.cue(bowly.t, C.poof(), 0.5)                                        # clap. poof.
bowly.pose(0.15, arms="push")
spray(bowly.t, 0.8, bowly.st["x"] + 100, BASE - 170, (-220, 220), (-300, -60), n=16, size=10, seed=41)
bowly.pose(0.25, arms="down").set(mittens=0).wait(0.6)

# ------------------------------------------------------------------ ATTEMPT 6b: the hairdryer
A6B = beats["attempt 6b: hairdryer"] = bowly.t
idea(bowly, ("F6", "A6"))
at_door(bowly, bowly.t + 0.3, sound=C.boop(500, 800, 0.1), prop="hairdryer", arms="hold")
marks["cord"] = (bowly.t, None)
DRY = bowly.t
ep.cue(DRY, C.vacuum(3.4, 0.3), 0.3)                                  # whirrrr
bowly.face(**F(A.SMUG, ly=4))
for k in range(8):                                                     # hot air: the snow melts... a little
    spray(DRY + 0.4 * k, 1.2, 420.0, TOP + 30, (-40, 60), (-120, -60), n=4, size=12, seed=300 + k, grav=-60)
dig(DRY + 0.3, 362.0, 450.0, 0.0, 3.0)
bowly.pose(3.0, "linear", x=470.0)                                     # ...and on he goes, melting a path...
TAUT2 = bowly.t
bowly.pose(0.15, "out", x=462.0).face(**F(A.ALARM, lx=-6))             # ...the cord's run out
ep.cue(TAUT2, C.boing(0.3, 160), 0.35)
bowly.wait(0.3).face(**A.DETERMINED).pose(0.3, "in", x=500.0)          # a good TUG...
PLUG = bowly.t
ep.cue(PLUG, "pop-1.wav", 0.6)                                        # ...pop: the plug, inside
marks["cord"] = (marks["cord"][0], PLUG + 0.5)
bowly.set(prop="").face(**F(A.ALARM, eye=1.2))
lump(PLUG + 0.1, 0.45, bowly.st["x"] + 70, BASE - 150, float(DOOR_X), BASE - 120.0, h=-60, size=14)   # ZIP - gone
ep.cue(PLUG + 0.1, C.zip_up(0.3), 0.45)
ep.cue(PLUG + 0.6, "impact-soft-2.wav", 0.4)
ep.cue(PLUG + 0.9, C.xylo(C.hz("C7"), 0.6), 0.3)                     # ...and the puddle freezes. Tink.
bowly.wait(1.0).face(**F(A.DEADPAN, ly=6)).wait(0.6)
bowly.face(**F(A.ALARM, ly=6)).pose(0.4, "linear", legs="walk", arms="windmill", phase=bowly.st["phase"] + 14)
ep.cue(bowly.t - 0.4, C.slide_whistle(800, 1300, 0.35), 0.35)
bowly.pose(0.15, "in", legs="sit", arms="up")
ep.cue(bowly.t, C.bonk(), 0.6)
ep.cue(bowly.t, "dry-thud.wav", 0.45)
bowly.set(arms="down").face(**A.DEADPAN).wait(1.6)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)
A.stand_up(ep, bowly, 0.5)

# ------------------------------------------------------------------ ATTEMPT 7: stuck... SNAP
A7 = beats["attempt 7: stuck... SNAP"] = bowly.t
at_door(bowly, bowly.t + 0.2, sound="impact-wood-light.wav", prop="shovel", arms="hold")   # the spare shovel
bowly.walk(450.0, speed=80, arms="hold").set(arms="hold")
bowly.pose(0.3, arms="reach")
bowly.set(prop="shovel_dig", arms="dig").face(**A.DETERMINED)         # jams it in...
ep.cue(bowly.t, C.clank(), 0.5)                                       # ...CLANK: ice under the snow
bowly.wait(0.4).face(**F(A.DETERMINED, eye=1.1))
for k in range(3):
    ep.cue(bowly.t, C.squeak(), 0.35)
    bowly.pose(0.22, "out", sy=1.08, x=bowly.st["x"] - 6).pose(0.22, "in", sy=0.96, x=bowly.st["x"] + 6)
bowly.pose(0.4, "in", sy=0.88)
SNAP = bowly.t
ep.cue(SNAP, "pop-2.wav", 0.7)
ep.cue(SNAP, "impact-wood-light.wav", 0.6)
marks["blade"] = (SNAP, bowly.st["x"] + 150.0)
bowly.set(prop="", sy=1.0, arms="up").face(**F(A.ALARM, eye=1.3))
bowly.arc(0.45, bowly.st["x"] - 70.0, float(BASE), -70, legs="sit")
ep.cue(bowly.t, C.bonk(), 0.6)
floomp(bowly)
bowly.set(arms="down").face(**A.DEADPAN).wait(1.2)                    # (just a stick now)
bowly.pose(0.25, arms="up").face(**F(A.ANNOYED, lx=7))
TOSS = bowly.t
lump(TOSS, 1.0, bowly.st["x"] + 20, BASE - 380.0, 1720.0, 400.0, h=-160, size=12)   # he flings the stick away...
ep.cue(TOSS, "whoosh-short.wav", 0.35)
ep.cue(TOSS + 1.05, "impact-wood-light.wav", 0.3)
ep.cue(TOSS + 1.15, C.boop(240, 160, 0.3), 0.45)                     # ...over the fence. OW!
bowly.pose(0.25, arms="down").face(**F(A.SHEEPISH, lx=7)).wait(1.6)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 8: a broom
A8 = beats["attempt 8: a broom"] = bowly.t
idea(bowly, ("D6", "A6"))
at_door(bowly, bowly.t + 0.3, prop="broom", arms="sweep")
bowly.set(arms="sweep").face(**A.DETERMINED)
SWEEP = bowly.t
ep.cue(SWEEP, C.drumroll(2.2), 0.25)
for k in range(9):                                                     # sweep-sweep-sweep-sweep
    bowly.pose(0.12, x=350.0).pose(0.12, x=338.0)
    spray(SWEEP + k * 0.24, 1.6, 460.0, TOP - 10, (-120, 160), (-420, -260), n=6, size=8, seed=50 + k, grav=380)
bowly.face(**F(A.SMUG, ly=-6)).wait(0.8)                               # ...a lovely cloud of snow...
bowly.face(**F(A.CONTENT, ly=-8)).wait(1.0)                            # ...which comes down...
bowly.face(**F(A.DEADPAN, ly=4)).wait(0.6)                             # ...exactly where it was.
lump(bowly.t, 0.7, bowly.st["x"] + 60, BASE - 600.0, bowly.st["x"] + 4, BASE - 340.0, h=-20, size=36)
ep.cue(bowly.t + 0.7, C.thwump(), 0.6)                                 # (and some of it on him)
marks["caps"].append((bowly.t + 0.7, bowly.t + 4.0))
bowly.wait(0.7).pose(0.12, "in", sy=0.9).pose(0.2, "back", sy=1.0)
bowly.face(**A.DEADPAN).wait(1.8)

# ------------------------------------------------------------------ ATTEMPT 9: the snow-blower
A9 = beats["attempt 9: snow-blower"] = bowly.t
idea(bowly, ("C6", "E6", "G6"))
at_door(bowly, bowly.t + 0.3, sound=C.clank(), arms="grip")
BL0 = bowly.t
marks["blower"] = (BL0, None)
ep.shot(BL0, "hold", cx=660, cy=450, zoom=1.25, ease=0.6)
bowly.wait(0.5)
for k in range(2):                                                    # pull... cough. pull... cough.
    ep.cue(bowly.t, C.pull_cord(), 0.5)
    bowly.pose(0.15, arms="tip").pose(0.25, arms="grip").face(**F(A.ANNOYED, ly=4)).wait(0.6)
ep.cue(bowly.t, C.pull_cord(start=True), 0.6)                         # ...VROOOM
bowly.pose(0.15, arms="tip").pose(0.2, arms="grip").face(**F(A.ALARM, eye=1.2))
RUN = bowly.t
ep.cue(RUN, C.motor(3.4), 0.45)
follow(RUN, ease_s=0.4)
bowly.face(**F(A.BLISS)).pose(2.6, "in", x=1120.0, legs="walk", phase=bowly.st["phase"] + 60, lean=14.0)
for k in range(14):                                                   # it eats the snow - PROGRESS...
    xk = 380 + k * 55
    tk = RUN + 2.6 * math.sqrt((k + 1) / 14.0) - 0.15
    dig(tk, xk - 20, xk + 60, 0.0, 0.15)
    dig(tk + 0.7, xk - 20, xk + 40, 1.0, 0.5)                         # ...out of the chute, BACKWARDS, right back in
    spray(tk, 1.3, bowly.state_at(tk)["x"] + 40, BASE - 160, (-520, -300), (-420, -260), n=8, size=10,
          seed=70 + k, grav=520)
END_RUN = bowly.t
ep.cue(END_RUN, C.sputter(1.2), 0.5)
marks["blower"] = (BL0, END_RUN + 1.3)
bowly.pose(0.4, lean=0.0, legs="stand").face(**F(A.BLISS)).wait(0.6)
bowly.set(facing=-1).face(**F(A.CONTENT, lx=-4)).wait(0.4)            # looks back at his lovely path...
bowly.face(**F(A.DEADPAN, lx=0)).wait(1.8)                            # ...which isn't there.
silences.append((END_RUN + 0.8, bowly.t + 0.5))
pidge_claps(bowly.t)
bowly.wait(2.0)
watch(bowly.t, 56)                                                    # 7:56
bowly.wait(1.8)

# ------------------------------------------------------------------ ATTEMPT 9b: a big fan (the neighbour strikes back)
A9B = beats["attempt 9b: a big fan"] = bowly.t
idea(bowly, ("D6", "G6"))
at_door(bowly, bowly.t + 0.3, sound="impact-wood-light.wav")
fan.at(bowly.t).set(visible=1, x=372.0, y=float(BASE), spin=0.0)
ep.cue(bowly.t, "impact-soft-2.wav", 0.35)
bowly.walk(300.0, speed=60).set(facing=1).pose(0.2, arms="reach").pose(0.2, arms="down")
FAN = bowly.t
ep.cue(FAN, "click-sharp.wav", 0.5)
ep.cue(FAN + 0.1, C.motor(3.6, 92.0, rough=0.2), 0.3)                 # whirrrrr
marks["fan"] = (FAN, FAN + 3.6)
for k in range(14):                                                    # the snow just blows away...
    spray(FAN + 0.25 * k, 1.4, 440.0 + 45 * k, TOP + 6, (380, 720), (-260, -60), n=6, size=10, seed=400 + k, grav=380)
dig(FAN + 0.3, 362.0, 1040.0, 0.15, 3.0)
bowly.face(**F(A.BLISS)).pose(0.3, arms="hips").wait(2.6)              # ...over the fence. Next door.
NB = beats["the neighbour strikes back"] = FAN + 3.4
ep.cue(NB, C.motor(3.0, 52.0), 0.45)                                   # ...VROOOM (next door)
for k in range(8):
    spray(NB + 0.3 + k * 0.25, 1.5, 1640.0, 400.0, (-760, -480), (-200, -40), n=13, size=13, seed=430 + k, grav=380)
dig(NB + 0.8, 362.0, 1250.0, 1.0, 1.8)
later(bowly, NB + 0.4).face(**F(A.ALARM, eye=1.3, lx=7)).pose(0.4, arms="up")
fan.at(NB + 1.4).pose(0.3, "in", spin=-80.0, y=float(BASE - 30))       # the fan goes over
marks["floured"].append((NB + 1.6, NB + 6.0))
silences.append((NB + 2.4, NB + 5.6))
bowly.wait(1.6).pose(0.3, arms="down").face(**A.DEADPAN).wait(1.8)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 10: the vacuum cleaner (and the flock)
A10 = beats["attempt 10: vacuum cleaner"] = bowly.t
at_door(bowly, bowly.t, prop="hose", arms="dig")
canister.at(bowly.t).set(visible=1, x=250.0, y=float(BASE), sz=1.0)
marks["hose"] = (bowly.t, None)
VAC = bowly.t + 0.3
ep.cue(VAC, C.vacuum(4.2), 0.4)
follow(VAC, ease_s=0.5)
bowly.wait(0.3).face(**F(A.BLISS)).pose(4.0, "linear", x=620.0)       # it WORKS! sssshhhlllp
for k in range(10):
    xk = 370 + k * 32
    dig(VAC + 0.4 * k, xk, xk + 40, 0.0, 0.3)
    spray(VAC + 0.4 * k, 0.4, xk + 140, TOP + 20, (-330, -260), (40, 90), n=5, size=7, seed=200 + k, grav=0)
canister.at(VAC).pose(4.0, "linear", sz=1.5)
FLOCK = beats["Pidge brings friends"] = bowly.t
ep.cue(FLOCK, C.tweet(3), 0.4)                                        # Pidge whistles...
later(pidge, FLOCK).face(lid_l=0.5)
for k, b in enumerate(flock):                                         # ...and the gang arrives
    b.at(FLOCK + 0.5 + 0.25 * k).set(visible=1, x=1680.0 + 40 * k, y=260.0, facing=-1)
    A.pidge_fly(ep, b, 400.0 + 62 * k, TOP, 1.4, -60)
    b.set(facing=1)
GAL0 = FLOCK + 2.9
galops.append((GAL0, GAL0 + 8.0))
for b in flock:                                                       # a chorus line: kick! kick! kick!
    later(b, GAL0 + 0.2)
    for r in range(5):
        b.pose(0.19, "in", peck=0.7, sy=0.85).pose(0.19, "out", peck=0.0, sy=1.0).wait(0.4)
        spray(b.t - 0.5, 0.8, b.st["x"] - 18, TOP - 4, (-220, -80), (-200, -60), n=5, size=8, seed=int(b.t * 7))
    b.pose(0.3, sy=0.7).pose(0.3, sy=1.0)                             # ...and a bow
dig(GAL0 + 0.5, 370.0, 640.0, 1.0, 6.2)
later(bowly, FLOCK + 0.6).face(**F(A.ALARM, lx=-6)).wait(0.6)
bowly.set(facing=-1).face(**F(A.ANNOYED, lx=0)).wait(6.0)
bowly.face(**F(A.SMUG, lx=0)).wait(0.7)                               # ...oh, you want to play?
SUCK = beats["vacuum the pigeons"] = bowly.t
ep.cue(SUCK, C.vacuum(3.0, 0.9), 0.5)
for k, b in enumerate(flock):                                         # thwip. thwip. thwip. thwip.
    later(b, SUCK + 0.3 + 0.45 * k).set(fly=1).pose(0.35, "in", x=bowly.st["x"] - 80.0, y=BASE - 30.0, sx=0.4)
    b.set(visible=0)
    ep.cue(b.t, C.boop(900, 1700, 0.08), 0.35)
canister.at(SUCK).pose(2.4, "in", sz=2.4)
BANG = beats["POOF"] = SUCK + 2.6
ep.cue(BANG, C.poof(), 0.9)
ep.shake(BANG, 12, 0.5)
canister.at(BANG).set(visible=0)
spray(BANG, 1.6, 250.0, BASE - 90, (-520, 520), (-760, -160), n=40, size=13, seed=88, grav=700)
dig(BANG + 0.3, 370.0, 700.0, 1.0, 0.6)
marks["hose"] = (marks["hose"][0], BANG)
marks["floured"].append((BANG + 0.1, BANG + 4.2))
marks["white_pigeons"] = (BANG, BANG + 3.0)
silences.append((BANG - 0.3, BANG + 3.4))
for k, b in enumerate(flock):                                         # pigeons everywhere, white with snow
    b.at(BANG).set(visible=1, fly=1, x=250.0, y=BASE - 60.0, sx=1.0, facing=1 if k % 2 else -1)
    b.arc(1.6, [-200.0, 1800.0, -300.0, 1900.0][k], [120.0, 160.0, 220.0, 90.0][k], -300)
    b.set(visible=0)
later(bowly, BANG).set(prop="", arms="up").face(**F(A.ALARM, eye=1.2))
bowly.wait(0.6).pose(0.3, arms="down").face(**A.DEADPAN).wait(2.0)    # white as a snowman
ep.cue(bowly.t, C.shaker(3), 0.35)
bowly.pose(0.12, x=bowly.st["x"] + 5).pose(0.12, x=bowly.st["x"] - 5).pose(0.12, x=bowly.st["x"])
pidge_laughs(bowly.t + 0.2, 1.5)
bowly.wait(1.7)

# ------------------------------------------------------------------ ATTEMPT 11: a ladder bridge
A11 = beats["attempt 11: ladder bridge"] = bowly.t
idea(bowly, ("E6", "C7"))
at_door(bowly, bowly.t + 0.3, sound="impact-wood-light.wav")
LAD = bowly.t
ladder.at(LAD).set(visible=1, x=522.0, y=TOP - 2.0, spin=0.0)
ep.cue(LAD, "impact-wood-light.wav", 0.4)
bowly.pose(0.3, "out", x=380.0, y=TOP - 14.0, legs="kneel", bend=40.0, arms="pick")   # up onto it, on all fours
bowly.face(**A.SMUG)
for k in range(7):                                                    # crawl, crawl...
    ep.cue(bowly.t, C.squeak(), 0.18)
    bowly.pose(0.4, "inout", x=bowly.st["x"] + 38.0)
TIP = bowly.t
ladder.at(TIP).pose(0.5, "in", spin=16.0)                             # ...the far end sinks...
ep.cue(TIP, C.creak(0.5), 0.5)
bowly.face(**F(A.ALARM, eye=1.2)).pose(0.5, "in", y=TOP + 26.0, x=bowly.st["x"] + 10.0)
ep.cue(bowly.t, C.slide_whistle(1100, 400, 0.5), 0.35)
bowly.pose(0.4, "in", x=bowly.st["x"] + 70.0, y=float(BASE), bend=0.0, legs="stand", arms="up")   # ...and off he slides
floomp(bowly)
silences.append((TIP, bowly.t + 2.2))
bowly.set(arms="down").face(**A.DEADPAN).wait(1.8)                    # waist-deep. Again.
pidge_claps(bowly.t)
bowly.wait(2.0)

# ------------------------------------------------------------------ ATTEMPT 11b: by umbrella, from the roof
A11B = beats["attempt 11b: umbrella off the roof"] = bowly.t
bowly.face(**F(A.CONTENT, lx=-6, ly=-6)).wait(0.6)                     # looks up at his roof...
idea(bowly, ("C6", "F6", "A6"))
ROOF = bowly.t + 0.3                                                   # CUT: up his ladder, umbrella open
ep.shot(ROOF, "hold", cut=True, cx=620, cy=400, zoom=1.2)
ladder.at(ROOF).set(visible=1, x=372.0, y=BASE - 150.0, spin=-72.0)
bowly.at(ROOF).set(visible=1, x=352.0, y=440.0, facing=1, legs="stand", arms="hold", prop="umbrella", rot=0.0,
                   lift=0.0, bend=0.0, sx=1.0, sy=1.0).face(**F(A.BLISS))
ep.cue(ROOF + 0.3, C.xylo_run(["C6", "E6", "G6", "C7", "E7"], step=0.08), 0.3)
bowly.wait(1.2).face(**F(A.SMUG)).wait(0.6)                            # (practically perfect in every way)
FLOAT = bowly.t
ep.shot(FLOAT, "hold", cx=700, cy=430, zoom=1.1, ease=0.8)
ep.cue(FLOAT, C.slide_whistle(900, 600, 2.4, vibrato=True), 0.25)
bowly.face(**F(A.BLISS)).arc(1.9, 700.0, BASE - 170.0, -70, ease_kind="out")   # floating gently down...
later(pidge, FLOAT + 1.0).set(fly=1).wait(1.0).set(fly=0)             # ...Pidge flaps. Hard.
ep.cue(FLOAT + 1.1, "whoosh-long-2s.wav", 0.5)
FLIP = bowly.t
bowly.set(prop="umbrella_flip").face(**F(A.ALARM, eye=1.3))            # inside out!
ep.cue(FLIP, C.boing(0.3, 260), 0.4)
bowly.wait(0.2)
ep.cue(bowly.t, C.slide_whistle(1300, 300, 0.4), 0.4)
bowly.pose(0.4, "in", y=float(BASE))                                   # ...down like a stone
floomp(bowly)
silences.append((FLIP, bowly.t + 2.0))
bowly.set(arms="down").face(**A.DEADPAN).wait(1.8)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 12: tennis-racket snowshoes
A12 = beats["attempt 12: racket snowshoes"] = bowly.t
idea(bowly, ("A5", "E6"))
at_door(bowly, bowly.t + 0.3, sound=C.boing(0.25, 400), rackets=1)
bowly.pose(0.4, "out", x=410.0, y=TOP + 6.0)                          # steps UP, onto the snow...
ep.cue(bowly.t, C.boop(600, 900, 0.08), 0.3)
follow(bowly.t, ease_s=0.5)
n0 = len(bowly.steps)
bowly.walk(860.0, speed=120, rate=11)                                 # ...and walks on top of it!
for st in bowly.steps[n0:]:
    ep.cue(st, C.scrape(0.1), 0.3)
bowly.face(**F(A.SMUG, lx=-3, ly=2)).wait(0.4)                         # a little dance, while we're up here
for k in range(4):
    ep.cue(bowly.t, C.boop(700 + 100 * k, 900 + 100 * k, 0.06), 0.3)
    bowly.pose(0.15, "out", lift=18.0).pose(0.15, "in", lift=0.0)
bowly.pose(0.3, arms="up", sy=0.94).wait(0.2)
later(pidge, bowly.t - 1.4)
A.pidge_fly(ep, pidge, 860.0, TOP + 6.0 - 352.0, 1.4, -60)            # ...Pidge lands on his hat. The extra weight...
pidge.set(facing=-1)
PING = bowly.t + 0.3
ep.cue(PING, C.pizz(C.hz("E6"), 0.4), 0.6)                            # ping
ep.cue(PING + 0.15, C.pizz(C.hz("C6"), 0.4), 0.6)                     # ping
bowly.wait(0.3).face(**F(A.ALARM, ly=-8)).wait(0.5)
ep.cue(bowly.t, C.slide_whistle(1200, 400, 0.3), 0.4)
pidge.at(bowly.t).set(fly=1)
bowly.pose(0.25, "in", y=float(BASE), arms="up")                      # FLOOMP
pidge.pose(0.25, "in", y=float(BASE) - 352.0).wait(0.3).set(fly=0)
floomp(bowly)
silences.append((PING, bowly.t + 2.2))
bowly.set(rackets=0, arms="down").face(**A.DEADPAN).wait(0.8)
A.pidge_laugh(ep, pidge, 1.2)                                         # (laughing on his hat)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.4, -100)
bowly.wait(1.2)

# ------------------------------------------------------------------ ATTEMPT 13: skis (the waltz is back)
A13 = beats["attempt 13: skis"] = bowly.t
idea(bowly, ("G5", "D6"))
at_door(bowly, bowly.t + 0.3, sound="impact-wood-light.wav", skis=1)
bowly.pose(0.4, "out", x=400.0, y=TOP + 6.0, legs="skate", arms="up").face(**A.BLISS)
SKI0 = bowly.t
ep.shot(SKI0, "hold", cx=780, cy=450, zoom=1.12, ease=0.8)
A.skate(ep, bowly, [760.0, 520.0, 900.0, 700.0, 1000.0], glide=1.6)  # ...graceful. Majestic. Fast.
SKI1 = bowly.t
waltzes.append((SKI0, SKI1))
ep.cue(SKI1, C.record_scratch(), 0.6)                                  # ...too fast
bowly.face(**F(A.ALARM, eye=1.3)).set(facing=1).pose(0.6, "in", x=FENCE_X - 74.0, arms="windmill",
                                                    arm_phase=bowly.st["arm_phase"] + 1.5)
CRASHF = bowly.t                                                       # into the fence
ep.cue(CRASHF, C.bonk(), 0.9)
ep.cue(CRASHF, "impact-wood-light.wav", 0.7)
ep.shake(CRASHF, 12, 0.4)
silences.append((SKI1, CRASHF + 1.0))
bowly.set(sx=0.55).wait(0.4).pose(0.25, "back", sx=1.0)
ep.cue(bowly.t, C.slide_whistle(1300, 300, 2.6, vibrato=False), 0.35)
follow(bowly.t, ease_s=0.4)
bowly.face(**F(A.ALARM, eye=1.1)).pose(2.2, "out", x=430.0, legs="stand", arms="balance")   # ...all the way back
ep.cue(bowly.t, C.boing(0.4, 180), 0.5)                                # ...BOING off the house...
bowly.pose(1.8, "inout", x=1020.0, arms="windmill", arm_phase=bowly.st["arm_phase"] + 2.0)  # ...to the fence...
ep.cue(bowly.t, C.boing(0.4, 150), 0.5)                                # ...BOING...
bowly.pose(1.9, "out", x=372.0, arms="balance")                        # ...and back home
bowly.pose(0.25, "in", x=330.0, y=float(BASE), legs="sit", arms="up")  # ...off the edge, onto his own doorstep
ep.cue(bowly.t, C.bonk(), 0.6)
ep.cue(bowly.t, "dry-thud.wav", 0.4)
bowly.set(arms="down").face(**A.DEADPAN).wait(1.4)
pidge_claps(bowly.t)
bowly.wait(2.0)
check_watch(bowly, 58)                                                 # 7:58

# ------------------------------------------------------------------ ATTEMPT 14: tunnelling
A14 = beats["attempt 14: tunnel"] = bowly.t
A.stand_up(ep, bowly.set(skis=0), 0.5)
bowly.face(**F(A.DETERMINED, lx=7)).wait(0.6)
bowly.walk(355.0, speed=80)
bowly.pose(0.3, "out", bend=60.0, arms="dive")                        # dives in, head first
TUN0 = bowly.t
bowly.set(visible=0, bend=0.0, arms="down")
ep.cue(TUN0, C.thwump(), 0.5)
xs = [400.0, 980.0, 1120.0, 1040.0, 900.0, 760.0, 600.0, 460.0]
marks["tunnel"] = (TUN0, xs, 6.0)
ep.cue(TUN0 + 0.2, C.scrape(1.6), 0.3)
ep.cue(TUN0 + 2.0, C.scrape(1.6), 0.3)
ep.cue(TUN0 + 3.8, C.scrape(1.6), 0.3)
ep.cue(TUN0 + 2.6, C.clank(), 0.5)                                    # (CLANK - the buried blade)
ep.cue(TUN0 + 2.7, C.boop(320, 220, 0.2), 0.4)                       # (ow)
ep.shot(TUN0, "hold", cx=800, cy=470, zoom=1.15, ease=0.6)
POPUP = TUN0 + 6.0
bowly.at(POPUP).set(visible=1, x=460.0, y=float(BASE), facing=1).face(**F(A.SMUG, lx=7))
ep.cue(POPUP, C.boop(400, 1000, 0.15), 0.4)
spray(POPUP, 0.8, 460.0, TOP, (-200, 200), (-300, -100), n=12, size=10, seed=111)
marks["caps"].append((POPUP, POPUP + 5.0))
follow(POPUP + 0.2, ease_s=0.6)
bowly.wait(0.8).face(**F(A.CONTENT, lx=-6)).wait(0.5)                 # ...out at the gate! ...isn't he?
bowly.face(**F(A.DEADPAN, lx=-6)).wait(0.7)                           # ...his own front door. Again.
bowly.face(**A.DEADPAN).wait(1.4)
pidge_claps(bowly.t)
bowly.wait(2.0)
check_watch(bowly, 59)                                                 # 7:59!

# ------------------------------------------------------------------ ATTEMPT 15: the briefcase
A15 = beats["attempt 15: dig, Bowly, DIG"] = bowly.t
bowly.face(**F(A.ALARM, eye=1.4)).wait(0.3)
crunch_walk(bowly, 300.0, speed=180, arms="swing")
case_g.at(bowly.t).set(visible=0)
bowly.set(prop="briefcase", facing=1)
DIG0 = bowly.t
ep.cue(DIG0, C.drumroll(3.2), 0.35)
ep.cue(DIG0, C.slide_whistle(400, 1400, 3.2), 0.25)
follow(DIG0, ease_s=0.3, zoom=1.15)
bowly.face(**F(A.DETERMINED, eye=1.2)).pose(3.2, "linear", x=1318.0, legs="walk", phase=bowly.st["phase"] + 90,
                                            arms="windmill", arm_phase=bowly.st["arm_phase"] + 8)
for k in range(17):                                                   # a blur of flying snow
    xk = 360 + k * 58
    dig(DIG0 + 0.188 * k, xk - 10, xk + 70, 0.0, 0.2)
    spray(DIG0 + 0.188 * k, 1.0, xk + 40, BASE - 110, (-420, 120), (-520, -220), n=9, size=11, seed=120 + k)
GATE = beats["through the gate!"] = bowly.t
marks["blade"] = (marks["blade"][0], marks["blade"][1], DIG0 + 0.188 * max(0.0, (marks["blade"][1] - 360) / 58))
bowly.pose(0.3, legs="stand", arms="down").face(**F(A.BLISS)).wait(0.3)
ep.cue(GATE, C.ta_da(), 0.45)
bowly.walk(SNOWMAN_X, speed=90)                                        # through the gate, onto the pavement

# ------------------------------------------------------------------ FINALE: the 8:00 bus
BUS0 = beats["the bus"] = bowly.t - 0.6
ep.shot(BUS0, "hold", cx=1140, cy=430, zoom=1.2, ease=0.8)
ep.cue(BUS0, C.diesel(9.0), 0.4)
BUS_STOP, DOORS, SHUT = BUS0 + 1.8, BUS0 + 2.4, BUS0 + 4.6
ep.cue(BUS_STOP, C.air_brake(), 0.5)
ep.cue(DOORS, C.air_brake(), 0.35)
bowly.set(facing=1).face(**F(A.BLISS, lx=4)).wait(0.6)
bowly.pose(0.3, arms="tip").pose(0.3, arms="down")                    # tips his hat to the driver...
bowly.face(**A.SMUG).wait(0.4)
bowly.pose(0.25, arms="tip").pose(0.25, arms="down")                  # ...straightens it. Perfect.
bowly.wait(0.3).pose(0.4, x=SNOWMAN_X + 18.0)                          # ...steps up...
ep.cue(SHUT, C.air_brake(), 0.5)                                      # ...pssht. Doors shut.
later(bowly, SHUT).face(**F(A.ALARM, eye=1.2)).wait(0.7)
ep.cue(bowly.t, "tap.wav", 0.5)                                       # knock knock
ep.cue(bowly.t + 0.3, "tap.wav", 0.5)
bowly.pose(0.15, arms="reach").pose(0.15, arms="down").face(**F(A.SHEEPISH)).wait(0.4)
REOPEN = bowly.t
ep.cue(REOPEN, C.air_brake(), 0.4)                                    # pssht - open again! (oh, thank you)
bowly.face(**F(A.BLISS)).wait(0.8)
SHUT2 = bowly.t
ep.cue(SHUT2, C.air_brake(), 0.5)                                     # ...pssht. Shut. Again.
bowly.face(**F(A.DEADPAN, eye=1.1)).wait(0.9)
GO = bowly.t
marks["bus"] = (BUS0, BUS_STOP, [(DOORS, SHUT), (REOPEN, SHUT2)], GO)
ep.cue(GO, C.diesel(2.2, 42.0), 0.45)
SPLASH = beats["SPLOSH"] = GO + 0.5
for k in range(5):
    spray(SPLASH + 0.06 * k, 1.0, 1460.0 - 30 * k, BASE - 40, (-300, 160), (-900, -520), n=18, size=14,
          seed=140 + k, grav=1500)
ep.cue(SPLASH + 0.4, C.thwump(), 0.9)
ep.cue(SPLASH + 0.4, "dry-thud.wav", 0.5)
SNOWMAN = SPLASH + 0.45
marks["snowman"] = SNOWMAN
bowly.at(SNOWMAN).set(visible=0)
silences.append((SNOWMAN, SNOWMAN + 9.5))
ep.shot(SNOWMAN + 0.9, "hold", cx=SNOWMAN_X - 100.0, cy=460, zoom=1.45, ease=0.8)

# ------------------------------------------------------------------ TOPPER: what day is it?
ARM0 = SNOWMAN + 2.8
marks["arm"] = (ARM0, ARM0 + 4.0)
ep.cue(ARM0, C.thwump(), 0.25)
watch(ARM0 + 0.6, 0, 2, dur=3.6, push=True)                           # 8:00 ...SAT.
ep.cue(ARM0 + 2.2, "bell-ding.wav", 0.5)
ep.cue(ARM0 + 4.0, C.sad_trombone(), 0.6)
later(pidge, ARM0 + 3.8)
A.pidge_fly(ep, pidge, SNOWMAN_X, BASE - 352.0, 1.4, -90)              # Pidge, on top of the snowman's hat
pidge.set(facing=-1)
A.pidge_laugh(ep, pidge, 2.0)
END = beats["end card"] = pidge.t + 0.3
TOTAL = END + 5.0
ep.cue(END, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.45)
ep.cue(END + 0.45, C.ta_da(), 0.4)

# ------------------------------------------------------------------ score
cuts = []
for a, b in sorted(silences + galops + waltzes):
    if cuts and a - cuts[-1][1] < 1.5:
        cuts[-1] = (cuts[-1][0], max(cuts[-1][1], b))
    else:
        cuts.append((a, b))
t0 = INTRO
for a, b in cuts:
    ep.section("funk", t0, a)
    t0 = max(t0, b)
ep.section("funk", t0, TOTAL - 0.3)
for a, b in galops:
    ep.section("galop", a, b)
for a, b in waltzes:
    ep.section("waltz", a, b)


# ------------------------------------------------------------------ scene
class Scene:
    def __init__(self):
        self.far = S.paint_far()
        self.near_back = S.paint_road()
        self.near_front = S.paint_home(ice=True, bus_stop=True)
        self.snow = S.Snowfall(160, seed=5)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.events = sorted(marks["dig"], key=lambda e: e[0])
        rg = random.Random(12)
        self.glints = [(rg.uniform(SNOW0 + 20, SNOW1 - 20), rg.uniform(TOP + 18, BASE - 40)) for _ in range(22)]

    # ---- the snow
    def depth(self, x, t):
        if x < SNOW0 or x > SNOW1:
            return 0.0
        d = 1.0
        for t0, dur, x0, x1, level in self.events:
            if t0 > t:
                break
            if x0 <= x <= x1:
                d += (level - d) * smooth01((t - t0) / dur)
        return d

    def surface(self, t):
        xs = [SNOW0 + i * 10 for i in range(int((SNOW1 - SNOW0) / 10) + 1)]
        return [(x, BASE - DEEP * self.depth(x, t)) for x in xs]

    # ---- behind the characters
    def draw_mid(self, p, t):
        bus = marks["bus"]
        if bus is None:
            return
        b0, stop, open_windows, go = bus
        if t < b0:
            return
        if t < stop:
            L = 1700 - (1700 - 1300) * ease((t - b0) / (stop - b0), "out")
        elif t < go:
            L = 1300.0
        else:
            L = 1300 - 1900 * ((t - go) / 2.6) ** 2
        if L < -700:
            return
        top, bot = BASE - 320, BASE - 40
        p.rect((L, top, L + 640, bot), (214, 58, 48), r=22, w=0)
        p.rect((L + 8, top + 40, L + 70, bot - 90), (170, 214, 236), r=8, w=0)
        for k in range(6):
            p.rect((L + 160 + k * 76, top + 46, L + 224 + k * 76, top + 118), (170, 214, 236), r=6, w=0)
        p.rect((L + 20, top + 6, L + 150, top + 34), (30, 30, 36), r=4, w=0)
        p.text((L + 85, top + 20), "8:00 TOWN", 15, (255, 170, 40), stroke=0)
        if any(a <= t < b for a, b in open_windows):
            p.rect((L + 82, top + 50, L + 146, bot - 8), (40, 40, 52), r=4, w=0)
        else:
            p.rect((L + 82, top + 50, L + 113, bot - 8), (150, 196, 220), r=4, w=0)
            p.rect((L + 115, top + 50, L + 146, bot - 8), (150, 196, 220), r=4, w=0)
        for wx in (L + 110, L + 520):
            p.ell((wx - 36, bot - 36, wx + 36, bot + 36), (38, 38, 44), w=0)
            p.ell((wx - 14, bot - 14, wx + 14, bot + 14), (150, 150, 160), w=0)

    def draw_dynamic(self, p, t):
        S.draw_smoke(p, t)
        opened = False
        for tt, op in marks["door"]:
            if t >= tt:
                opened = op
        S.draw_door(p, opened)
        w = marks["wall"]                                                          # the wall of snow in the door
        if w and w[0] <= t < w[5] + 0.45:
            OPEN_, POKE_, PK0, PK1, PUNCH_, SHOVE_ = w
            if t < SHOVE_:
                p.rect((232, 470, 328, BASE - 4), (244, 248, 253), r=2, w=0)
                if t >= POKE_:
                    p.ell((292, 572, 310, 590), (40, 34, 50), w=0)
                if PK0 <= t < PK1:
                    lx = 3 * math.sin((t - PK0) * 4)
                    if 0.85 <= t - PK0 < 1.0:
                        p.line([(294, 581), (308, 581)], w=3, fill=(30, 30, 36))
                    else:
                        p.ell((294, 574, 308, 588), (255, 255, 255), w=0)
                        p.ell((298 + lx, 578, 304 + lx, 584), (30, 30, 36), w=0)
                if t >= PUNCH_:
                    p.ell((262, 540, 304, 586), (40, 34, 50), w=0)
            else:
                k = smooth01((t - SHOVE_) / 0.45)
                p.rotate(328, BASE - 4, 90 * k)
                p.rect((232, 470, 328, BASE - 4), (244, 248, 253), r=2, w=0)
                p.rotate(0, 0, 0)
        p.poly([(SNOW0, BASE + 2), (SNOW0, TOP + 8), (SNOW0 + 20, TOP), (SNOW1 - 10, TOP), (SNOW1, TOP + 10),
                (SNOW1, BASE + 2)], (222, 232, 246), w=0)                          # the snow behind his path
        bl = marks["blade"]                                                        # the broken blade, stuck
        if bl and bl[0] <= t < (bl[2] if len(bl) > 2 else 1e9):
            x = bl[1]
            p.poly([(x - 6, BASE - 70), (x + 44, BASE - 74), (x + 48, BASE - 40), (x - 6, BASE - 42)],
                   (204, 60, 52), w=0)
            p.line([(x + 20, BASE - 72), (x + 10, BASE - 120)], w=8, fill=(150, 104, 62))
        c0, c1 = marks.get("cord", (0, 0))                                         # the hairdryer's flex
        if c0 <= t < (c1 or 1e9):
            bs = bowly.state_at(t)
            fc = 1 if bs["facing"] >= 0 else -1
            hx, hy = bs["x"] + 78 * fc, bs["y"] - 150 + 30
            if bs["prop"] == "hairdryer":
                p.line([(304, 640), ((304 + hx) / 2, BASE - 10), (hx, hy)], w=4, fill=(60, 60, 70))
        h0, h1 = marks["hose"]                                                     # the vacuum hose
        if h0 <= t < (h1 or 1e9):
            bs, cs = bowly.state_at(t), canister.state_at(t)
            if bs["visible"] and cs["visible"]:
                fc = 1 if bs["facing"] >= 0 else -1
                hx, hy = bs["x"] + 70 * fc, BASE - 110
                cx, cy = cs["x"] + 20, BASE - 40 * cs["sz"]
                p.line([(cx, cy), ((cx + hx) / 2, BASE - 20), (hx, hy)], w=8, fill=(110, 116, 130))

    # ---- in front of the characters
    def draw_front(self, p, t):
        pts = self.surface(t)                                                      # waist-deep snow, his trench
        p.poly([(SNOW0, BASE + 40)] + pts + [(SNOW1, BASE + 40)], (244, 248, 253), w=0)
        low = [(x, max(y, BASE - 34.0)) for x, y in pts]                           # blue-grey shade at its foot
        p.poly([(SNOW0, BASE + 40)] + low + [(SNOW1, BASE + 40)], (228, 236, 248), w=0)
        p.line(pts, w=4, fill=(255, 255, 255))
        for gx, gy in self.glints:                                                 # a few sparkles
            if BASE - DEEP * self.depth(gx, t) < gy - 6:
                p.line([(gx - 7, gy), (gx + 7, gy)], w=2, fill=(255, 255, 255))
                p.line([(gx, gy - 7), (gx, gy + 7)], w=2, fill=(255, 255, 255))
        tun = marks["tunnel"]
        if tun and tun[0] <= t < tun[0] + tun[2]:                                  # a lump, burrowing along
            t0, xs, dur = tun
            k = (t - t0) / dur * (len(xs) - 1)
            i = min(int(k), len(xs) - 2)
            x = xs[i] + (xs[i + 1] - xs[i]) * smooth01(k - i)
            p.ell((x - 62, TOP - 38, x + 62, TOP + 22), (250, 252, 255), w=0)
        bl = marks["blower"]                                                       # the snow-blower
        if bl[0] <= t < (bl[1] or 1e9):
            bs = bowly.state_at(t)
            fc = 1 if bs["facing"] >= 0 else -1
            x = bs["x"] + 96 * fc
            p.line([(bs["x"] + 24 * fc, BASE - 100), (x - 10 * fc, BASE - 64)], w=6, fill=(60, 64, 74))
            p.rect((x - 46, BASE - 74, x + 46, BASE - 8), (220, 58, 50), r=10, w=0)
            p.ell((x + 30 * fc - 26, BASE - 66, x + 30 * fc + 26, BASE - 14), (40, 40, 48), w=0)
            p.line([(x - 6 * fc, BASE - 72), (x - 26 * fc, BASE - 120), (x - 54 * fc, BASE - 130)], w=12,
                   fill=(200, 50, 44))
            p.ell((x - 32, BASE - 14, x - 12, BASE + 6), (30, 30, 36), w=0)
            p.ell((x + 12, BASE - 14, x + 32, BASE + 6), (30, 30, 36), w=0)
        sh0, sh1 = marks["snowhands"]                                              # snowball hands
        if sh0 <= t < sh1:
            bs = bowly.state_at(t)
            for side in (-1, 1):
                hx, hy = bs["x"] + 95 * side, bs["y"] - 180
                p.ell((hx - 30, hy - 30, hx + 30, hy + 30), (250, 252, 255), w=0)
        pb0, pb1 = marks["pidge_buried"]                                           # Pidge, under a shovelful
        if pb0 <= t < pb1:
            ps = pidge.state_at(t)
            p.ell((ps["x"] - 52, ps["y"] - 70, ps["x"] + 52, ps["y"] + 8), (250, 252, 255), w=0)
        sf = marks["shovel_fall"]                                                  # the shovel, dropped from on high
        if sf and sf[0] <= t < sf[0] + 0.55:
            k = min(1.0, (t - sf[0]) / 0.4)
            y = sf[2] + (BASE - 360 - sf[2]) * k * k
            p.rotate(sf[1], y, 200 * k)
            R.PROPS["shovel"](p, sf[1], y, 1, t)
            p.rotate(0, 0, 0)
        for t0, t1 in marks["caps"]:                                               # snow on his hat
            if t0 <= t < t1:
                bs = bowly.state_at(t)
                if bs["visible"]:
                    hy = bs["y"] - bs["lift"] - 262 - 62 + 18 - 52 - bs["hat_lift"]
                    p.ell((bs["x"] - 42, hy - 18, bs["x"] + 42, hy + 12), (251, 253, 255), w=0)
        for t0, t1 in marks["floured"]:                                            # covered head to toe
            if t0 <= t < t1:
                bs = bowly.state_at(t)
                x, y = bs["x"], bs["y"]
                for dx, dy, r in ((0, -130, 70), (-30, -200, 40), (34, -96, 36), (0, -262, 58), (-40, -300, 30),
                                  (40, -330, 26), (0, -360, 40)):
                    p.ell((x + dx - r, y + dy - r, x + dx + r, y + dy + r), (247, 249, 253), w=0)
                eyes = 1 - bowly.blinker.amount(t)
                for ex in (-20, 20):
                    p.ell((x + ex - 6, y - 270 - 6 * eyes, x + ex + 6, y - 270 + 6 * eyes), (30, 30, 36), w=0)
        sm = marks["snowman"]                                                      # Mr. Bowly, the snowman
        if sm is not None and t >= sm:
            x = SNOWMAN_X
            for x0, y0, x1, y1 in ((x - 80, BASE - 156, x + 80, BASE + 6), (x - 64, BASE - 266, x + 64, BASE - 136),
                                   (x - 50, BASE - 356, x + 50, BASE - 258)):
                p.ell((x0, y0, x1, y1), (247, 249, 253), w=0)
            R._hat(p, x, BASE - 346, R.BOWLY_COLORS)
            open_ = 1 - bowly.blinker.amount(t)
            for ex in (-18, 18):
                p.ell((x + ex - 7, BASE - 316 - 7 * open_, x + ex + 7, BASE - 316 + 7 * open_), (30, 30, 36), w=0)
            p.poly([(x - 24, BASE - 292), (x, BASE - 298), (x + 24, BASE - 292), (x + 16, BASE - 284),
                    (x, BASE - 289), (x - 16, BASE - 284)], R.BOWLY_COLORS["stache"], w=0)
            a0, a1 = marks["arm"]
            if a0 <= t < a1:                                                       # an arm pokes out: the watch
                k = smooth01((t - a0) / 0.4) * (1 - smooth01((t - a1 + 0.4) / 0.4))
                hx, hy = x + 60 + 40 * k, BASE - 200 - 90 * k
                p.line([(x + 50, BASE - 196), (hx, hy)], w=18, fill=R.BOWLY_COLORS["legs"])
                p.ell((hx - 13, hy - 13, hx + 13, hy + 13), R.BOWLY_COLORS["skin"], w=0)
        th0, th1 = marks["think"]                                                  # dream: the 8:00 bus
        if th0 <= t < th1:
            bs = bowly.state_at(t)
            hx, hy = bs["x"], bs["y"] - 262
            k = t - th0
            if k > 0:
                p.ell((hx + 37, hy - 79, hx + 55, hy - 61), (255, 255, 255), w=0)
            if k > 0.12:
                p.ell((hx + 57, hy - 117, hx + 83, hy - 91), (255, 255, 255), w=0)
            if k > 0.24:
                g = 0.6 + 0.4 * smooth01((k - 0.24) / 0.2)
                cx, cy = hx + 170, hy - 190
                for dx, dy, rx, ry in ((0, 0, 128, 76), (-86, -20, 64, 52), (86, -24, 66, 54), (-40, -56, 66, 46),
                                       (46, -58, 66, 48), (-76, 30, 56, 42), (78, 32, 58, 42)):
                    p.ell((cx + (dx - rx) * g, cy + (dy - ry) * g, cx + (dx + rx) * g, cy + (dy + ry) * g),
                          (255, 255, 255), w=0)
                if g > 0.99:
                    p.rect((cx - 84, cy - 30, cx + 74, cy + 30), (214, 58, 48), r=10, w=0)
                    for kk in range(4):
                        p.rect((cx - 70 + kk * 34, cy - 20, cx - 46 + kk * 34, cy - 2), (170, 214, 236), r=3, w=0)
                    for wx in (cx - 54, cx + 46):
                        p.ell((wx - 13, cy + 18, wx + 13, cy + 44), (38, 38, 44), w=0)
                    p.text((cx + 62, cy - 48), "8:00", 18, (40, 44, 70), stroke=0)
        for t0, dur, x0, y0, x1, y1, h, size in marks["lumps"]:                   # flying lumps of snow
            if t0 <= t < t0 + dur:
                k = (t - t0) / dur
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + h * 4 * k * (1 - k)
                p.ell((x - size, y - size * 0.8, x + size, y + size * 0.8), (250, 252, 255), w=0)
        for t0, dur, x, y, vx, vy, n, size, seed, grav in marks["sprays"]:        # bursts of snow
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
        wp0, wp1 = marks["white_pigeons"]
        if wp0 <= t < wp1:                                                         # (the pigeons, floured)
            for b in flock:
                s_ = b.state_at(t)
                if s_["visible"]:
                    p.ell((s_["x"] - 30, s_["y"] - 60, s_["x"] + 30, s_["y"] - 10), (248, 250, 254), w=0)

    # ---- on the output frame
    def overlay(self, out, t):
        d = ImageDraw.Draw(out)
        self.snow.draw(d, t, storm_until=STORM_END)
        for t0, t1, minute, second, push in marks["watch"]:
            if t0 <= t < t1:
                self.draw_watch(d, t, t0, t1, minute, second, push)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "Snow Shovel", (t - INTRO) / 0.5)
        if t >= END:
            T.title_card(out, "MR. BOWLY", "See you on Chuckle Street!", (t - END) / 0.5)

    def draw_watch(self, d, t, t0, t1, minute, second, push):
        """Full-frame close-up of his wristwatch (on his red coat sleeve)."""
        W, H = T.OUT_W, T.OUT_H
        z, fx, fy = 1.0, W / 2, H / 2
        if push:
            k = smooth01((t - t0 - 0.8) / 1.0)
            z = 1 + 1.6 * k
            fx = W / 2 + 175 * k

        def P(x, y):
            return (x - fx) * z + W / 2, (y - fy) * z + H / 2

        def circ(cx, cy, r, fill):
            a, b = P(cx - r, cy - r), P(cx + r, cy + r)
            d.ellipse((a[0], a[1], b[0], b[1]), fill=fill)

        d.rectangle((0, 0, W, H), fill=(232, 85, 62))
        d.rectangle((0, int(P(0, 60)[1]), W, int(P(0, 120)[1])), fill=(206, 70, 52))
        a, b = P(-200, H / 2 - 110), P(W + 200, H / 2 + 110)
        d.rectangle((a[0], a[1], b[0], b[1]), fill=(250, 215, 175))
        a, b = P(W / 2 - 130, -50), P(W / 2 + 130, H + 50)
        d.rectangle((a[0], a[1], b[0], b[1]), fill=(84, 58, 40))
        circ(W / 2, H / 2, 240, (214, 176, 80))
        circ(W / 2, H / 2, 218, (252, 250, 242))
        for k in range(12):
            ang = math.radians(k * 30)
            r0, r1 = (176, 206) if k % 3 else (160, 206)
            a = P(W / 2 + r0 * math.sin(ang), H / 2 - r0 * math.cos(ang))
            b = P(W / 2 + r1 * math.sin(ang), H / 2 - r1 * math.cos(ang))
            d.line((a, b), fill=(40, 40, 48), width=max(2, int((8 if k % 3 == 0 else 4) * z)))
        a, b = P(W / 2 + 120, H / 2 - 24), P(W / 2 + 196, H / 2 + 24)
        d.rectangle((a[0], a[1], b[0], b[1]), fill=(255, 255, 255), outline=(40, 40, 48), width=max(2, int(3 * z)))
        fnt = ImageFont.truetype(T.TITLE_FONT, max(10, int(30 * z)))
        d.text(P(W / 2 + 158, H / 2), "SAT", font=fnt, fill=(200, 40, 40), anchor="mm")
        sec = second + (t - t0)
        mins = minute + sec / 60
        for ang, L, wdt, col in ((math.radians((7 + mins / 60) * 30), 110, 14, (40, 40, 48)),
                                 (math.radians(mins * 6), 175, 10, (40, 40, 48)),
                                 (math.radians(int(sec) * 6), 190, 4, (210, 40, 40))):
            a = P(W / 2, H / 2)
            b = P(W / 2 + L * math.sin(ang), H / 2 - L * math.cos(ang))
            d.line((a, b), fill=col, width=max(2, int(wdt * z)))
        circ(W / 2, H / 2, 12, (40, 40, 48))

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
