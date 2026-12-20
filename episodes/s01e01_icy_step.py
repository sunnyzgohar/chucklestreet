"""Chuckle Street - MR. BOWLY  S01E01  "The Icy Step"

Goal (first 15 s): fetch the morning newspaper from the gate. Obstacle: the front path is pure ice.
Twelve escalating attempts (walk, penguin shuffle -> waltz, safety rope, fishing rod, bribing the pigeon,
tea-tray sledge, pogo stick, cushions, kettle, spiked boots, giant magnet, salt) plus a snowball interlude and a
topper. Silent: every beat is told with acting,
timing and the comedy score. Running gags: everything slides back to the doorstep; every failed gadget stays on
the path; Pidge (the pigeon) always has the last laugh.

    python s01e01_icy_step.py                  full render (4 parallel slices) -> out/S01E01_The_Icy_Step.mp4
    python s01e01_icy_step.py --beats          print the beat sheet (times) and stop
    python s01e01_icy_step.py --stills 9,40    check single frames -> out/stills/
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
from director import Episode, ease             # noqa: E402
from toon import Pen                           # noqa: E402

T.STYLE["mode"] = "flat"
OUT = ROOT / "out" / "s01e01"
NAME = "S01E01_The_Icy_Step"

BASE = 700              # ground line


class BigMaskDoor(S.Door):
    """sets.Door, but the 'he is inside' mask reaches higher and wider (a fishing rod, a pogo stick or a tray held
    up must not poke out above the house). Safe because the plate is the LIVE background of this frame."""

    def draw_front(self, p, t):
        if not self.occupied(t):
            return
        from PIL import Image as _I
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        bx0, by0, bx1, by1 = [int(v) for v in p.P(x0 - 200, y0 - 300, x1 + 260, BASE + 24)]
        ox0, oy0, ox1, oy1 = [int(v) for v in p.P(x0, y0, x1, y1 + 2)]
        bx0, by0 = max(0, bx0), max(0, by0)
        patch = self.plate.crop((bx0, by0, bx1, by1))
        mask = _I.new("L", patch.size, 255)
        _I.Image.paste(mask, 0, (ox0 - bx0, oy0 - by0, ox1 - bx0, oy1 - by0))
        p.img.paste(patch, (bx0, by0), mask)
        p.rect((x0 - 10, y0 - 8, x0, y1), self.frame, r=2, w=0)
        p.rect((x1, y0 - 8, x1 + 10, y1), self.frame, r=2, w=0)
        p.rect((x0 - 10, y0 - 8, x1 + 10, y0), self.frame, r=2, w=0)
        self._panel(p, t, self.amount(t))


HOME_DOOR = BigMaskDoor(*S.HOME_DOOR_TALL, label="1")   # the real front door: opens, shuts, he goes in BEHIND the frame
DOOR_X = 324            # standing on the doorstep, just out of the door (where A.come_out leaves him)
STEP_X = 400            # the top of the step, where the ice begins
MUG_X = DOOR_X - 103    # coffee set down by the wall (where his hand lands when he bends, facing the house)
MAT_X0, MAT_X1 = 236, 336
GATE_X = 1385           # the newspaper, by the gate
PAPER_Y = BASE - 10
GPOST_X, GPOST_Y = 1437.0, float(BASE - 150)    # top of the right gate post (Pidge's lookout)
ICE0, ICE1 = 350, 1305
BANK_X = 1090           # snow bank in the front garden (drawn in front of the path)
LAMP_X, PERCH_Y = 1480, 296
ROD_X = 420             # where he fishes from
ROPE_ANCHOR = (238.0, 600.0)                    # the safety rope is tied to the door frame here...
ROPE_LEN = 880.0                                # ...and goes taut when he is this far away
ROPE_END = 1117.0
MAG_TIP = (600.0, 550.0)                        # the magnet's working end when he holds it out at x=430


def F(face, **kw):
    """A stock face with a few changes, e.g. F(A.SMUG, ly=-1)."""
    return dict(face, **kw)


def later(actor, t):
    """Move an actor's cursor to t, never backwards into what it is already doing."""
    return actor.at(max(actor.t, t))


def idea(a, notes=("C6", "G6")):
    """The lightbulb: a plan!"""
    a.set(idea=1).face(**A.SMUG)
    ep.cue(a.t, "pop-1.wav", 0.4)
    ep.cue(a.t, C.xylo_run(list(notes), step=0.07), 0.3)
    return a.wait(1.0).set(idea=0)


# ------------------------------------------------------------------ props that live in the scene
PAPER_DEFAULT = dict(x=float(GATE_X), y=float(PAPER_Y), spin=0.0, visible=1)
PROP_DEFAULT = dict(x=0.0, y=float(BASE), spin=0.0, visible=0, spikes=0, col=0)
CUSHION_COLS = ((150, 92, 180), (240, 150, 60), (70, 160, 150))


def spun(shape):
    """Prop actor drawing: rotate the shape by state['spin'] about (x, y)."""
    def draw(p, s, face, t, blink=0.0):
        if not s["visible"]:
            return
        p.rotate(s["x"], s["y"], s["spin"])
        shape(p, s, t)
        p.rotate(0, 0, 0)
    return draw


def _paper(p, s, t):
    R.PROPS["newspaper"](p, s["x"], s["y"], 1, t)


def _rod(p, s, t):
    x, y = s["x"], s["y"]
    p.line([(x - 80, y), (x + 80, y)], w=7, fill=(110, 75, 50))
    p.ell((x - 72, y - 10, x - 52, y + 10), (60, 64, 74), w=0)


def _boots(p, s, t):
    x, y = s["x"], s["y"]
    for dx in (-22, 22):
        bx = x + dx + 6
        p.rect((bx - 24, y - 32, bx + 28, y + 4), (120, 70, 45), r=8, w=0)
        if s["spikes"]:                                   # torn out of the ice: spikes showing
            for k in range(4):
                sx_ = bx - 18 + k * 13
                p.poly([(sx_ - 4, y + 4), (sx_ + 4, y + 4), (sx_, y + 16)], (190, 195, 205), w=0)


def _tray(p, s, t):
    R.PROPS["tray"](p, s["x"], s["y"], 1, t)


def _cushion(p, s, t):
    x, y = s["x"], s["y"]
    p.rect((x - 46, y - 18, x + 46, y + 2), CUSHION_COLS[int(s["col"]) % 3], r=9, w=0)


def _snowball(p, s, t):
    R.PROPS["snowball"](p, s["x"], s["y"], 1, t)


def _magnet(p, s, t):
    R.PROPS["magnet"](p, s["x"], s["y"], 1, t)


def _pogo(p, s, t):
    """A pogo stick lying on its side (spin 0 = horizontal: handlebar on the left, spring on the right)."""
    x, y = s["x"], s["y"]
    p.line([(x - 70, y), (x + 50, y)], w=8, fill=(90, 96, 110))
    p.line([(x - 70, y - 26), (x - 70, y + 26)], w=8, fill=(220, 60, 60))
    p.line([(x + 50 + 6 * k, y + (8 if k % 2 else -8)) for k in range(6)], w=4, fill=(200, 205, 215))


def _kettle(p, s, t):
    R.PROPS["kettle_cold"](p, s["x"], s["y"], 1, t)


def _bread(p, s, t):
    R.PROPS["bread"](p, s["x"], s["y"], 1, t)


def _crumb(p, s, t):
    p.ell((s["x"] - 6, s["y"] - 5, s["x"] + 6, s["y"] + 5), (214, 160, 90), w=0)


# ------------------------------------------------------------------ cast
ep = Episode("THE ICY STEP")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=float(DOOR_X), y=float(BASE), visible=0, prop="mug")
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=float(LAMP_X), y=float(PERCH_Y), facing=-1)
paper = ep.actor("paper", spun(_paper), PAPER_DEFAULT, is_prop=True, visible=0)
rod_g = ep.actor("rod", spun(_rod), PROP_DEFAULT, is_prop=True)
boots_g = ep.actor("boots", spun(_boots), PROP_DEFAULT, is_prop=True)
tray = ep.actor("tray", spun(_tray), PROP_DEFAULT, is_prop=True)
cush = [ep.actor(f"cushion{k}", spun(_cushion), PROP_DEFAULT, is_prop=True, col=k) for k in range(3)]
snowball = ep.actor("snowball", spun(_snowball), PROP_DEFAULT, is_prop=True)
magnet_g = ep.actor("magnet", spun(_magnet), PROP_DEFAULT, is_prop=True)
pogo_g = ep.actor("pogo", spun(_pogo), PROP_DEFAULT, is_prop=True)
kettle_g = ep.actor("kettle", spun(_kettle), PROP_DEFAULT, is_prop=True)
crumb = ep.actor("crumb", spun(_crumb), PROP_DEFAULT, is_prop=True)
slice_g = ep.actor("slice", spun(_bread), PROP_DEFAULT, is_prop=True)
silences = []           # the music drops out (impacts, punchlines)
waltz = []
marks = {}              # times/places the scene needs (door, rope, gate, salt, avalanche, magnet...)
beats = {}              # beat sheet (printed with --beats)


def follow(t, cut=False, ease_s=0.7, zoom=1.4, cy=470.0, dx=40.0):
    ep.shot(t, "follow", cut=cut, ease=ease_s, actor=bowly, zoom=zoom, cy=cy, dx=dx)


def react(t, who, dur, zoom=2.4, dy=-70.0, back=None):
    """CUT to a reaction shot (Pidge), then CUT back (to following Bowly unless `back` sets up another shot)."""
    ep.shot(t, "on", cut=True, actor=who, dy=dy, zoom=zoom)
    if back is None:
        follow(t + dur, cut=True)
    else:
        back(t + dur)


def pidge_laughs(t, dur=1.5, dy=-70.0, back=None):
    react(t, pidge, dur, dy=dy, back=back)
    later(pidge, t)
    A.pidge_laugh(ep, pidge, dur)


def trip_in(speed=100.0):
    """Into the house properly: walk to the door, hand to the handle, it opens, he steps in behind the frame,
    it shuts. (Whatever he carries goes in with him.)"""
    A.go_in(ep, bowly, HOME_DOOR, speed=speed)
    return bowly.t


def trip_out(wait, **state):
    """...and out again `wait` s later (rummaging sounds meanwhile): the door opens, out he steps with whatever he
    went in for, and it shuts behind him."""
    st = dict(facing=1, arms="down", prop="", rot=0.0, lift=0.0, bend=0.0, legs="stand")
    st.update(state)
    A.come_out(ep, bowly, HOME_DOOR, t=bowly.t + wait, **st)
    return bowly.t


def burst_in(t):
    """He arrives at the door far too fast: it bursts open, he's gone inside (behind the frame), it swings to."""
    HOME_DOOR.set(t - 0.14, 1.0, 0.12)
    HOME_DOOR.inside.append([t - 0.12, t])
    HOME_DOOR.set(t + 1.1, 0.0, 0.5)
    ep.cue(t + 1.1, C.creak(0.5), 0.3)
    ep.cue(t + 1.6, "stamp-thud.wav", 0.35)


def crash_inside(t, big=1.0):
    for k, snd in enumerate(("impact-soft-1.wav", "impact-soft-3.wav", "coins-clink-sequence.wav")):
        ep.cue(t + 0.05 + k * 0.18, snd, 0.6 * big)
    ep.cue(t + 0.4, C.cymbal(1.2, 3.0), 0.35 * big)
    ep.shake(t, 12 * big, 0.5)


# ------------------------------------------------------------------ cold open: ident, then the title over the street
INTRO, TITLE_END = 3.4, 6.6
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
ep.shot(0.0, "hold", cx=800, cy=450, zoom=1.0)              # the whole street: house, ice, gate, Pidge
DELIVER = 6.9                                                       # THWAP: the morning paper lands... by the gate
paper.at(DELIVER).set(visible=1, x=1700.0, y=360.0, spin=0.0)
paper.path(0.8, [(float(GATE_X), float(PAPER_Y))], "in", spin=-720.0)
ep.cue(DELIVER, "whoosh-short.wav", 0.45)
ep.cue(DELIVER + 0.8, "paper-handle-2.wav", 0.6)
later(pidge, DELIVER + 0.9).pose(0.12, "out", sy=1.18).pose(0.14, "in", sy=1.0).face(lid_l=0.5)   # Pidge saw that
ep.cue(DELIVER + 1.0, C.coo(2), 0.3)

# ------------------------------------------------------------------ SETUP: a snowy morning... where's the paper?
OPEN = 9.4
ep.shot(OPEN - 0.9, "hold", cx=560, cy=470, zoom=1.5, ease=1.0)   # in to the front door
A.come_out(ep, bowly, HOME_DOOR, t=OPEN - 0.1, prop="mug", arms="down")   # the door opens; out he steps, coffee in hand
bowly.face(**A.CONTENT)
bowly.face(**F(A.BLISS, smile=0.6)).pose(0.7, "inout", sy=1.05)   # a deep breath of winter air...
bowly.wait(0.3).pose(0.4, sy=1.0).face(**F(A.ALARM, eye=1.1, smile=-0.1))   # ...brrr
ep.cue(bowly.t, C.drumroll(0.5), 0.12)
for k in range(4):
    bowly.pose(0.06, x=DOOR_X + 3.0).pose(0.06, x=float(DOOR_X))
bowly.pose(0.4, arms="sip").face(**A.BLISS)                        # hot coffee. Better.
bowly.wait(0.9).pose(0.35, arms="down").face(**A.CONTENT)
bowly.set(facing=-1)
A.pick_up(ep, bowly)                                                # coffee down by the wall...
marks["mug_down"] = bowly.t
bowly.set(prop="")
A.straighten(ep, bowly)
bowly.set(facing=1).face(**F(A.CONTENT, ly=8))                      # ...and now the morning paper,
A.pick_up(ep, bowly, 0.45)                                          # which always lands right here...
for k in range(2):                                                  # pat. pat. Nothing.
    ep.cue(bowly.t + 0.1, "tap.wav", 0.4)
    bowly.pose(0.12, bend=44.0).pose(0.12, bend=50.0)
A.straighten(ep, bowly)
bowly.face(**F(A.CONTENT, til=0.7, tir=0.7, ly=6, smile=0.0)).wait(0.6)          # ...?
ep.cue(bowly.t - 0.3, C.boop(600, 900, 0.1), 0.3)
bowly.face(**F(A.CONTENT, lx=-7, til=0.7, tir=0.7, smile=0.0)).wait(0.5)         # looks left...
bowly.face(**F(A.CONTENT, lx=7, ly=-1, til=0.7, tir=0.7, smile=0.0)).wait(0.4)   # ...right...
SPOT = beats["the paper, spotted"] = bowly.t
ep.shot(SPOT, "hold", cut=True, cx=float(GATE_X), cy=PAPER_Y - 70.0, zoom=2.6)  # CUT: there it is. By the gate.
ep.cue(SPOT, "bell-ding.wav", 0.45)
bowly.wait(1.4)
THINK = bowly.t
ep.shot(THINK, "hold", cut=True, cx=430, cy=420, zoom=1.5)          # CUT back: the perfect morning...
marks["think"] = (THINK + 0.2, THINK + 2.6)
ep.cue(THINK + 0.2, "pop-1.wav", 0.35)
ep.cue(THINK + 0.35, C.xylo_run(["C6", "E6", "G6", "B6", "D7"], step=0.09), 0.25)
bowly.face(**F(A.BLISS, ly=-3)).wait(2.4)                            # (coffee. the paper. bliss.)
ep.cue(bowly.t, "pop-2.wav", 0.35)
bowly.face(**F(A.CONTENT, lx=7)).wait(0.5)
A.smug_to_camera(ep, bowly, 1.2)                                    # "Easy."
ep.shot(bowly.t, "hold", cx=560, cy=470, zoom=1.5, ease=0.6)
bowly.walk(float(STEP_X), speed=110)                                # onto the step

# ------------------------------------------------------------------ ATTEMPT 1: just walk
A1 = beats["attempt 1: just walk"] = bowly.t
follow(A1 - 0.3)
bowly.face(**A.SMUG).wait(0.3)
bowly.walk(560.0, speed=150)
A.slip_fall(ep, bowly, slide_by=120)
silences.append((bowly.t - 0.3, bowly.t + 1.1))
bowly.face(**A.DEADPAN).wait(0.9)                                   # a beat, on his bottom
A.butt_slide(ep, bowly, to_x=430.0, dur=1.8)                        # ...and all the way back down the path
ep.cue(bowly.t, C.boop(), 0.5)
for k in range(2):                                                  # tries to stand. twice.
    A.stand_up(ep, bowly, 0.5)
    bowly.face(**A.CONTENT).wait(0.35)
    ep.cue(bowly.t, C.slide_whistle(950, 380, 0.3), 0.35)
    bowly.face(**A.ALARM).pose(0.18, "in", legs="splits", splay=0.8, arms="up")
    ep.cue(bowly.t, "dry-thud.wav", 0.45)
    ep.cue(bowly.t, C.bonk(), 0.5)
    bowly.pose(0.12, legs="sit", splay=0.0, sy=0.85).pose(0.22, "back", sy=1.0, arms="down").wait(0.35)
bowly.face(**A.DETERMINED)
bowly.set(facing=-1).pose(0.4, arms="reach").pose(0.7, "out", legs="stand", sy=1.0)   # hauls himself up the door frame
bowly.set(facing=1, arms="down")
A.deadpan(ep, bowly, 1.7)
pidge_laughs(bowly.t, 1.4)                                          # CUT: Pidge, laughing on his lamp
bowly.wait(1.4).face(**F(A.ANNOYED, lx=7, ly=-3)).wait(0.9)        # CUT back: a glare at the bird

# ------------------------------------------------------------------ ATTEMPT 2: the penguin shuffle... and the waltz
A2 = beats["attempt 2: penguin shuffle + waltz"] = bowly.t
bowly.face(**A.DETERMINED)
bowly.walk(700.0, speed=48, arms="balance", rate=20)                # tiny, careful penguin steps
later(pidge, A2 + 1.0)
A.pidge_fly(ep, pidge, GATE_X + 10.0, PAPER_Y - 12.0, 1.6, -110)   # meanwhile: Pidge settles on HIS paper
SEE = bowly.t
bowly.face(**F(A.ANNOYED, lx=7))
react(SEE + 0.2, pidge, 1.7, dy=-40)
later(pidge, SEE + 0.3).face(lid_l=0.5)
A.pidge_peck(ep, pidge, 4)
A.pidge_coo(ep, pidge, 0.6)
bowly.wait(1.9).pose(0.3, arms="reach").wait(0.6)                   # "Hey! That's MINE!"
ep.cue(bowly.t, C.slide_whistle(600, 1300, 0.5), 0.35)
bowly.face(**A.ALARM)
for k in range(3):                                                  # his weight shifts... a pirouette
    bowly.pose(0.17, "inout", sx=-1.0, x=bowly.st["x"] + 22).pose(0.17, "inout", sx=1.0, x=bowly.st["x"] + 22)
W0 = bowly.t
ep.shot(W0, "hold", cx=790, cy=450, zoom=1.12, ease=0.9)
A.skate(ep, bowly, [960.0, 600.0, 980.0, 620.0, 940.0, 660.0, 880.0], glide=1.7)  # ...and he's GOOD at this
bowly.pose(0.25, "out", lift=45.0).pose(0.25, "in", lift=0.0)       # a little hop
ep.cue(bowly.t, C.ta_da(), 0.35)
A.bow(ep, bowly)
W1 = bowly.t
waltz.append((W0, W1))
ep.cue(W1, C.record_scratch(), 0.6)                                 # ...he's still moving
silences.append((W1, W1 + 0.9))
bowly.face(**A.ALARM)
ep.shot(W1 + 0.1, "hold", cx=BANK_X - 40.0, cy=470, zoom=1.5, ease=0.5)
bowly.set(facing=1).pose(0.8, "in", x=float(BANK_X), legs="skate", arms="windmill",
                         arm_phase=bowly.st["arm_phase"] + 1.5)
TC = bowly.t                                                         # into the snow bank
ep.cue(TC, "dry-thud.wav", 0.6)
ep.cue(TC, C.cymbal(0.8, 5.0), 0.25)
ep.shake(TC, 8, 0.3)
silences.append((TC, TC + 4.5))
bowly.set(hat="off", hat_x=float(BANK_X), hat_y=394.0, arms="up", legs="stand")
bowly.pose(0.45, "out", sink=95.0, hat_y=190.0)                      # in he goes; the hat keeps going...
bowly.pose(0.75, "in", hat_y=489.0)                                  # ...and comes back down
bowly.set(hat="on")
ep.cue(bowly.t, C.boop(700, 260, 0.12), 0.5)
bowly.face(**A.DEADPAN).wait(1.4)
pidge_laughs(bowly.t, 1.4, dy=-40,
             back=lambda tt: ep.shot(tt, "hold", cut=True, cx=BANK_X - 40.0, cy=470, zoom=1.5))
bowly.wait(1.7)
for k in range(3):                                                   # wriggles out
    ep.cue(bowly.t, C.squeak(), 0.2)
    bowly.pose(0.14, x=BANK_X + 8.0).pose(0.14, x=BANK_X - 8.0)
ep.cue(bowly.t + 0.25, C.zip_up(0.25), 0.3)
bowly.pose(0.5, "back", sink=0.0, x=float(BANK_X), arms="down")
bowly.face(**A.SHEEPISH).wait(0.6)
bowly.face(**F(A.DETERMINED, lx=6)).wait(0.5)                        # one step toward the paper...
ep.cue(bowly.t, C.slide_whistle(900, 1400, 0.25), 0.35)
bowly.face(**A.ALARM).pose(0.25, "in", legs="splits", splay=0.9, arms="up")
ep.cue(bowly.t, C.bonk(), 0.5)
ep.cue(bowly.t, "dry-thud.wav", 0.45)
bowly.pose(0.12, legs="sit", splay=0.0, sy=0.85, arms="down").pose(0.2, "back", sy=1.0)
follow(bowly.t, ease_s=0.5)
A.butt_slide(ep, bowly, to_x=430.0, dur=2.4)                         # ...and all the way home
ep.cue(bowly.t, C.boop(), 0.5)
later(pidge, bowly.t - 2.0)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.5, -120)     # back to the lamp, to watch the next one

# ------------------------------------------------------------------ ATTEMPT 3: the safety rope
A3 = beats["attempt 3: safety rope"] = bowly.t
A.stand_up(ep, bowly, 0.5)
idea(bowly, ("D6", "A6"))
trip_in()
ep.cue(bowly.t + 0.4, "drop-item.wav", 0.35)
ep.cue(bowly.t + 1.0, "paper-shuffle.wav", 0.3)
marks["rope"] = [bowly.t + 1.6, None]                              # (out he comes, a rope round his middle)
trip_out(1.5)
bowly.set(facing=-1).face(**A.SMUG)
bowly.pose(0.3, arms="reach").wait(0.15)                            # ...the other end tied to the door frame
ep.cue(bowly.t, C.squeak(), 0.3)
bowly.pose(0.12, arms="hold").pose(0.12, arms="reach")
ep.cue(bowly.t, C.squeak(), 0.3)
bowly.pose(0.25, arms="down").set(facing=1)
for k in range(2):                                                    # a tug to test it. Solid.
    bowly.pose(0.12, "out", x=DOOR_X + 14.0).pose(0.12, "in", x=float(DOOR_X))
    ep.cue(bowly.t, C.creak(0.15), 0.3)
A.smug_to_camera(ep, bowly, 1.0)
GO = bowly.t
ep.shot(GO, "hold", cut=True, cx=1000, cy=470, zoom=1.5)             # CUT: a little later, a lot further
bowly.set(x=900.0).face(**F(A.SMUG, lx=4))
bowly.walk(ROPE_END, speed=110, arms="balance", rate=14)            # careful... the rope paying out behind him
TAUT = bowly.t
ep.cue(TAUT, C.boing(0.35, 160), 0.4)
bowly.pose(0.15, "out", x=ROPE_END - 14.0, sy=0.94).pose(0.2, "back", sy=1.0)    # jerked to a stop
bowly.face(**F(A.ALARM, lx=-7)).wait(0.7)                            # looks back along the rope...
bowly.face(**F(A.DETERMINED, lx=7)).wait(0.6)                        # ...then at the paper. So close.
STRAIN = bowly.t
ep.cue(STRAIN, C.slide_whistle(250, 900, 3.0, vibrato=False), 0.3)  # the rope stretches...
ep.cue(STRAIN + 0.5, C.creak(1.0), 0.35)
ep.cue(STRAIN + 1.8, C.creak(1.0), 0.4)
bowly.pose(3.0, "out", x=1282.0, legs="walk", phase=bowly.st["phase"] + 40, arms="reach", bend=15.0)
A.pick_up(ep, bowly, 0.5)                                            # ...reaches... GOT IT!
GOT = bowly.t
paper.at(GOT).set(visible=0)
bowly.set(prop="newspaper").face(**A.BLISS)
ep.cue(GOT, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.07), 0.4)
bowly.wait(0.8)
FLING = bowly.t                                                      # BOING
ep.cue(FLING, C.boing(0.85, 120), 0.6)
ep.cue(FLING, "whoosh-medium-1s.wav", 0.45)
ep.cue(FLING + 0.05, C.slide_whistle(1500, 400, 1.0), 0.35)
ep.shot(FLING, "hold", cx=800, cy=450, zoom=1.0, ease=0.25)          # wide: the whole flight
bowly.set(legs="stand", arms="up", bend=0.0, prop="", sy=1.0).face(**A.ALARM)
paper.at(FLING).set(visible=1, x=1385.0, y=655.0, spin=0.0)
paper.path(0.5, [(1386.0, 492.0)], "out", spin=300.0)                # the paper flips out of his hand...
bowly.arc(1.0, HOME_DOOR.cx, 650.0, -260, ease_kind="linear", rot=-720.0)   # ...head over heels, back to his
IN3 = bowly.t                                                        # own front door - which bursts open
bowly.set(visible=0, rot=0.0, y=float(BASE), x=HOME_DOOR.cx, arms="down")
burst_in(IN3)
crash_inside(IN3)
later(pidge, STRAIN + 0.5)
A.pidge_fly(ep, pidge, GPOST_X, GPOST_Y, 1.2, -60)                   # Pidge, front row on the gate post
pidge.set(facing=-1).face(lid_l=0.5)
later(pidge, FLING + 0.45).pose(0.1, "in", peck=0.6)
CATCH = pidge.t
paper.at(CATCH).set(visible=0)
pidge.set(carry="newspaper").pose(0.12, "out", peck=0.0)            # ...and Pidge catches it
ep.cue(CATCH, "tick-soft.wav", 0.4)
pidge.wait(0.5)
A.pidge_fly(ep, pidge, 1442.0, float(BASE), 0.6, -30)
pidge.set(facing=-1).pose(0.12, "in", peck=1.0)
PUT = pidge.t
pidge.set(carry="").pose(0.15, "out", peck=0.0)                     # puts it back. Exactly where it was.
paper.at(PUT).set(visible=1, x=float(GATE_X), y=float(PAPER_Y), spin=0.0)
ep.cue(PUT, "paper-handle-1.wav", 0.3)
for k in range(2):                                                   # pat, pat
    pidge.pose(0.1, peck=0.5).pose(0.1, peck=0.0)
    ep.cue(pidge.t, "tick-soft.wav", 0.2)
A.pidge_coo(ep, pidge, 0.8)
silences.append((TAUT, PUT))
react(PUT - 0.5, pidge, 2.4, dy=-40, back=lambda tt: ep.shot(tt, "hold", cut=True, cx=560, cy=470, zoom=1.5))
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.3, -110)
later(bowly, PUT + 2.1)
trip_out(0.0)                                                        # out he comes (by the door), rope still on
bowly.face(**A.DEADPAN)
bowly.wait(1.4)
bowly.set(facing=-1).pose(0.3, arms="reach")                         # unties it
ep.cue(bowly.t, C.squeak(), 0.3)
marks["rope"][1] = bowly.t
bowly.pose(0.25, arms="down").set(facing=1)

# ------------------------------------------------------------------ ATTEMPT 4: the fishing rod
A4 = beats["attempt 4: fishing rod"] = bowly.t
follow(A4, ease_s=0.6)
idea(bowly)
t = trip_in(speed=80)                                                # in he goes...
ep.cue(t + 0.3, "paper-shuffle.wav", 0.35)
ep.cue(t + 0.9, "drop-item.wav", 0.35)
ep.cue(t + 1.5, "impact-wood-light.wav", 0.35)
trip_out(2.2, prop="rod", arms="rod")                                 # ...and out with his fishing rod
bowly.face(**A.SMUG)
bowly.walk(float(ROD_X), speed=90, arms="rod").set(arms="rod")
CAST = bowly.t
ep.shot(CAST - 0.3, "hold", cx=900, cy=450, zoom=1.15, ease=0.8)    # wide: the cast
tip = (ROD_X + 88 + 150, BASE - 158 - 120)
bowly.set(line=1, line_x=float(tip[0]), line_y=float(tip[1]))
ep.cue(CAST, "whoosh-medium-1s.wav", 0.35)
ep.cue(CAST + 0.3, C.reel(1.0), 0.4)
bowly.pose(0.22, arms="up").pose(0.2, arms="rod")
bowly.pose(1.0, "out", line_x=float(GATE_X), line_y=float(PAPER_Y - 6))   # a perfect cast...
ep.cue(bowly.t, "tick-soft.wav", 0.4)
bowly.face(**F(A.SMUG, lx=6)).wait(0.7)
REEL = bowly.t
ep.cue(REEL, C.reel(1.6), 0.45)
bowly.face(**A.CONTENT).pose(1.6, "inout", line_x=1240.0)            # reeling it in...
paper.at(REEL).pose(1.6, "inout", x=1240.0)                          # it's working!
later(pidge, REEL + 0.4)
A.pidge_fly(ep, pidge, 1292.0, float(BASE), 1.3, -60)                # Pidge swoops...
pidge.pose(0.15, "in", peck=1.0)
GRAB = pidge.t
pidge.set(carry="newspaper").pose(0.15, "out", peck=0.0)             # ...and takes the paper in its beak
paper.at(GRAB).set(visible=0)
bowly.at(GRAB).set(line=0).face(**A.ALARM)
marks["tug"] = [GRAB, None]
pidge.set(fly=1, facing=1).pose(0.9, "out", x=1390.0, y=520.0)       # up and away with it (line and all)
bowly.wait(0.3).face(**A.DETERMINED)
ep.cue(bowly.t, C.reel(0.8), 0.45)
bowly.pose(0.6, "out", x=ROD_X - 25.0, sy=1.04)                      # tug of war: he leans back and reels
for k in range(2):
    ep.cue(bowly.t, C.squeak(), 0.3)
    bowly.pose(0.2, x=ROD_X - 15.0).pose(0.2, x=ROD_X - 25.0)
YANK = bowly.t
later(pidge, YANK).pose(2.4, "inout", x=1440.0, y=470.0)             # the pigeon wins
ep.cue(YANK, C.slide_whistle(400, 1500, 0.3), 0.4)
ep.cue(YANK, "whoosh-medium-1s.wav", 0.35)
rod_g.at(YANK).set(visible=1, x=ROD_X + 60.0, y=BASE - 200.0, spin=-40.0)   # the rod flies out of his hands
rod_g.path(0.35, [(ROD_X + 40.0, BASE + 8.0)], "in", spin=-4.0)
ep.cue(YANK + 0.35, "drop-item.wav", 0.4)
bowly.set(prop="", sy=1.0).face(**A.ALARM)
follow(YANK, ease_s=0.4)
A.belly_slide(ep, bowly, 1180.0, dur=2.2)                            # dragged down the path, hanging on
STOP = bowly.t
marks["tug"][1] = STOP
pidge.set(carry="")                                                  # Pidge lets go...
paper.at(STOP).set(visible=1, x=1499.0, y=419.0, spin=0.0)
paper.path(0.45, [(float(GATE_X), float(PAPER_Y))], "in", spin=360.0)    # ...the paper drops right back
ep.cue(STOP + 0.45, "paper-handle-1.wav", 0.4)
silences.append((STOP, STOP + 4.2))
bowly.face(**F(A.DETERMINED, lx=6))
for k in range(3):                                                   # an inch short. str-e-e-etch...
    bowly.pose(0.25, x=1186.0).pose(0.25, x=1180.0)
later(pidge, STOP + 0.3)
A.pidge_fly(ep, pidge, 1452.0, float(BASE), 1.0, -60)
pidge.set(facing=-1).face(lid_l=0.5).wait(0.3)
pidge.pose(0.15, "in", peck=1.0)
NUDGE = pidge.t
pidge.pose(0.3, "inout", x=1468.0).pose(0.15, "out", peck=0.0)       # ...and Pidge pulls it one inch away
paper.at(NUDGE).pose(0.3, "inout", x=GATE_X + 16.0)
ep.cue(NUDGE, "paper-shuffle.wav", 0.3)
later(bowly, NUDGE + 0.6).face(**A.DEADPAN).wait(1.5)
ep.cue(bowly.t, C.slide_whistle(1100, 350, 2.2), 0.35)
bowly.pose(2.2, "inout", x=440.0)                                    # ...and slides home, feet first, still reaching
ep.cue(bowly.t, C.bonk(), 0.6)
ep.shake(bowly.t, 8, 0.3)
pidge_laughs(bowly.t, 1.5, dy=-40)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.5, -120)
bowly.wait(1.5)
A.get_up_from_belly(ep, bowly)
A.stand_up(ep, bowly, 0.4)
bowly.face(**A.ANNOYED).wait(0.6)

# ------------------------------------------------------------------ ATTEMPT 5: bribe the pigeon
A5B = beats["attempt 5: bribe the pigeon"] = bowly.t
bowly.face(**F(A.CONTENT, lx=7, ly=-3)).wait(0.6)                    # hmm... that bird can CARRY things...
idea(bowly, ("A5", "E6"))
trip_in()
ep.cue(bowly.t + 0.5, "paper-shuffle.wav", 0.3)
trip_out(1.3, prop="bread")                                           # (a slice of bread from the kitchen)
bowly.face(**A.SHEEPISH)
bowly.walk(430.0, speed=100)
ep.shot(bowly.t, "hold", cx=880, cy=450, zoom=1.15, ease=0.6)
for k in range(2):                                                   # psst! psst!
    ep.cue(bowly.t + 0.15 + k * 0.25, C.boop(1500, 1900, 0.07), 0.25)
bowly.pose(0.25, arms="shake").wait(0.6).pose(0.2, arms="hold")      # waves the bread...
bowly.pose(0.3, arms="reach").wait(0.5).pose(0.25, arms="hold")      # ...points at the paper
later(pidge, bowly.t - 1.0).face(lid_l=0.0)                          # Pidge: ...food?
pidge.pose(0.12, "out", sy=1.15).pose(0.12, "in", sy=1.0)
A.pidge_fly(ep, pidge, GATE_X + 16.0, PAPER_Y - 12.0, 1.3, -80)     # lands on the paper...
PICK = pidge.t + 0.3
paper.at(PICK).set(visible=0)
ep.cue(PICK, "paper-handle-2.wav", 0.35)
ep.shot(PICK + 0.2, "hold", cx=620, cy=480, zoom=1.6, ease=1.2)
pidge.wait(0.3).set(fly=1, facing=-1).pose(1.6, "inout", x=650.0, y=520.0)   # ...and brings it. It's BRINGING it!
HOVER = pidge.t
bowly.face(at=PICK + 0.4, **F(A.BLISS, lx=6))
later(bowly, HOVER).face(**F(A.SMUG, lx=6)).pose(0.3, arms="reach", bend=12.0)   # reaches...
later(pidge, HOVER + 0.1).pose(0.3, "out", x=700.0)                  # ...Pidge backs off. Payment first.
bowly.pose(0.3, arms="hold", bend=0.0).face(**F(A.ANNOYED, lx=6))
px = 700.0
for k in range(2):                                                   # a crumb... and another... and it wants more
    tk = bowly.t + 0.1
    bowly.wait(0.1).pose(0.15, arms="up").pose(0.15, arms="hold")
    crumb.at(tk + 0.15).set(visible=1, x=515.0, y=415.0).arc(0.4, px - 53.0, 465.0, -50)
    crumb.set(visible=0)
    later(pidge, tk + 0.5).pose(0.08, peck=0.5).pose(0.1, peck=0.0)
    ep.cue(tk + 0.55, "tick-soft.wav", 0.35)
    ep.cue(tk + 0.75, C.coo(1), 0.3)
    bowly.wait(0.5).face(**F(A.SMUG, lx=6)).pose(0.3, arms="reach", bend=12.0)
    px += 35.0
    later(pidge, bowly.t - 0.2).pose(0.25, "out", x=px)
    bowly.pose(0.3, arms="hold", bend=0.0).face(**F(A.ANNOYED, lx=6))
ep.cue(bowly.t, C.boop(300, 200, 0.15), 0.3)                         # (a sigh)
bowly.face(**A.DEADPAN).wait(0.6)
bowly.pose(0.2, arms="up").pose(0.15, arms="reach")                  # FINE. Have the whole slice.
SL = bowly.t
bowly.set(prop="")
slice_g.at(SL).set(visible=1, x=550.0, y=520.0, spin=0.0).arc(0.5, px, 526.0, -80, spin=360.0)
CATCH2 = SL + 0.5
slice_g.at(CATCH2).set(visible=0)
marks["feet"] = [(PICK, CATCH2, "newspaper")]                       # Pidge lets go of the paper to take the bread
paper.at(CATCH2).set(visible=1, x=px, y=528.0, spin=0.0)
paper.path(0.4, [(px - 20.0, float(PAPER_Y))], "in", spin=180.0)    # the paper drops onto the ice...
paper.pose(2.6, "out", x=GATE_X + 16.0, spin=360.0)                  # ...and slides all the way back to the gate
ep.cue(CATCH2 + 0.4, "paper-handle-1.wav", 0.35)
ep.cue(CATCH2 + 0.45, C.slide_whistle(700, 1100, 2.4, vibrato=False), 0.25)
ep.shot(CATCH2 + 0.4, "hold", cx=900, cy=450, zoom=1.0, ease=0.8)
later(pidge, CATCH2 + 0.3)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.6, -100)     # breakfast, to go
for k in range(3):
    pidge.pose(0.12, "in", peck=1.0).pose(0.12, "out", peck=0.0)
    ep.cue(pidge.t, "tick-soft.wav", 0.2)
marks["feet"].append((CATCH2, pidge.t, "bread"))
later(bowly, CATCH2 + 0.4).face(**F(A.DEADPAN, lx=7)).wait(2.6)     # watches it slide... all the way back
silences.append((CATCH2 + 0.3, bowly.t + 1.8))
bowly.face(**A.DEADPAN).wait(1.8)                                    # ...then us

# ------------------------------------------------------------------ ATTEMPT 6: the tea-tray sledge
A5 = beats["attempt 6: tea-tray sledge"] = bowly.t
follow(A5, ease_s=0.6)
idea(bowly, ("E6", "C7"))
trip_in()
ep.cue(bowly.t + 0.5, "coins-clink-sequence.wav", 0.35)             # (the tea things, swept off the tray)
trip_out(1.6, prop="tray")
bowly.face(**A.SMUG)
bowly.walk(430.0, speed=100)
bowly.set(prop="")
tray.at(bowly.t).set(visible=1, x=430.0, y=BASE + 6.0, spin=0.0)
ep.cue(bowly.t, "impact-soft-2.wav", 0.2)
bowly.pose(0.3, "out", legs="sit")                                   # sits on it...
bowly.face(**A.SMUG).wait(0.3)
A.smug_to_camera(ep, bowly, 0.9)
bowly.face(**A.DETERMINED)
for k in range(2):                                                   # ...it won't budge. Rock. Rock.
    ep.cue(bowly.t, C.squeak(), 0.25)
    bowly.pose(0.2, x=437.0).pose(0.2, x=430.0)
bowly.face(**F(A.DEADPAN, lx=6)).wait(0.4)
ep.cue(bowly.t, C.boop(600, 700, 0.06), 0.3)                         # one finger. A tiny push...
bowly.pose(0.15, arms="reach").pose(0.15, arms="down")
ZOOM = bowly.t
ep.shot(ZOOM - 0.3, "hold", cx=950, cy=450, zoom=1.15, ease=0.5)
ep.cue(ZOOM, C.zip_up(0.3), 0.4)
ep.cue(ZOOM + 0.1, C.slide_whistle(500, 1600, 1.4), 0.35)
ep.cue(ZOOM + 0.1, "whoosh-long-2s.wav", 0.3)
bowly.face(**A.BLISS).pose(1.4, "in", x=1296.0, arms="up")           # ...and WHEEEE
tray.at(ZOOM).pose(1.4, "in", x=1296.0)
bowly.face(at=ZOOM + 0.95, **A.ALARM)                                 # ...the gate!
later(pidge, ZOOM - 0.2)
A.pidge_fly(ep, pidge, GPOST_X, GPOST_Y, 0.8, -40)                   # Pidge sees him coming...
marks["gate"] = (pidge.t + 0.05, 0.25)                               # ...and swings the gate shut
ep.cue(pidge.t + 0.05, C.creak(0.3), 0.45)
pidge.set(facing=-1)
SMACK = bowly.t
ep.cue(SMACK, C.bonk(), 0.8)
ep.cue(SMACK, "impact-wood-light.wav", 0.8)
ep.cue(SMACK, "dry-thud.wav", 0.5)
ep.shake(SMACK, 14, 0.5)
marks["rattle"] = SMACK
ep.shot(SMACK + 0.05, "hold", cut=True, cx=1250, cy=520, zoom=2.0)
bowly.set(sx=0.5).face(**A.DEADPAN)                                  # flat as a pancake
bowly.wait(0.5).pose(0.3, "back", sx=1.0, arms="down")
bowly.set(stars=1)
RIDE = bowly.t
ep.cue(RIDE, C.slide_whistle(700, 280, 6.0, vibrato=False), 0.16)
for k in range(13):
    ep.cue(RIDE + k * 0.45, C.tweet(2), 0.16)
bowly.pose(6.0, "inout", x=440.0)                                    # ...and the tray takes him home. Slowly.
tray.at(RIDE).pose(6.0, "inout", x=440.0)
bowly.set(stars=0)
ep.cue(bowly.t, C.boop(), 0.5)
silences.append((SMACK, bowly.t + 0.5))
follow(RIDE + 0.3, cut=True)
pidge_laughs(RIDE + 2.2, 1.5, dy=-60)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.2, -80)
A.stand_up(ep, bowly, 0.5)
tray.at(bowly.t).set(visible=0)
bowly.set(prop="tray").face(**A.DEADPAN).wait(0.9)                   # picks up the tray. Says nothing.

# ------------------------------------------------------------------ ATTEMPT 7: the pogo stick
A7P = beats["attempt 7: pogo stick"] = bowly.t
follow(A7P, ease_s=0.6)
idea(bowly, ("C6", "C7"))
trip_in()                                                             # (the tray goes back in with him)
ep.cue(bowly.t + 0.5, "drop-item.wav", 0.35)
ep.cue(bowly.t + 1.1, C.boing(0.4, 300), 0.3)
marks["pogo"] = [bowly.t + 1.6, None]                               # out he BOUNCES, on a pogo stick
trip_out(1.6, arms="grip", lift=34.0)
bowly.face(**A.SMUG)
hop_x = float(DOOR_X)
for k in range(7):                                                   # boing... boing... it WORKS!
    ep.cue(bowly.t, C.boing(0.35, 150 + 25 * k), 0.4)
    hop_x += 100.0
    bowly.pose(0.21, "out", x=hop_x - 50.0, lift=129.0).pose(0.21, "in", x=hop_x, lift=34.0)
    if k == 2:
        bowly.face(**A.BLISS)
SLIPP = bowly.t
ep.cue(SLIPP, C.slide_whistle(900, 1500, 0.3), 0.4)
marks["pogo"][1] = SLIPP
pogo_g.at(SLIPP).set(visible=1, x=hop_x + 10.0, y=BASE - 50.0, spin=90.0)
pogo_g.arc(0.9, 1250.0, BASE + 6.0, -160, spin=540.0)                # the pogo stick goes one way...
ep.cue(SLIPP + 0.9, C.clank(), 0.4)
bowly.face(**A.ALARM).arc(0.75, BANK_X + 5.0, float(BASE), -200, rot=180.0, lift=-20.0, arms="up")   # ...he, the other
STUCK = bowly.t                                                      # head first into the snow bank
ep.cue(STUCK, "dry-thud.wav", 0.6)
ep.cue(STUCK, C.cymbal(0.6, 6.0), 0.2)
ep.shake(STUCK, 8, 0.3)
ep.shot(STUCK - 0.3, "hold", cx=float(BANK_X), cy=470, zoom=1.6, ease=0.4)
bowly.set(legs="walk").pose(1.4, "linear", phase=bowly.st["phase"] + 36)    # legs kicking in the air
for k in range(3):
    ep.cue(STUCK + 0.2 + k * 0.45, C.squeak(), 0.25)
pidge_laughs(bowly.t, 1.5, back=lambda tt: ep.shot(tt, "hold", cut=True, cx=float(BANK_X), cy=470, zoom=1.6))
bowly.wait(1.5)
ep.cue(bowly.t, C.zip_up(0.3), 0.35)
bowly.pose(0.45, "out", rot=360.0, lift=0.0, legs="sit", arms="down")      # pops out, flips over, lands sitting
bowly.set(rot=0.0)
bowly.face(**A.DEADPAN).wait(0.6)
silences.append((SLIPP, bowly.t))
follow(bowly.t, ease_s=0.5)
A.butt_slide(ep, bowly, to_x=440.0, dur=2.4)                         # ...and home
ep.cue(bowly.t, C.boop(), 0.5)
A.stand_up(ep, bowly, 0.5)

# ------------------------------------------------------------------ ATTEMPT 8: cushions as stepping stones
A6 = beats["attempt 8: cushion stepping stones"] = bowly.t
idea(bowly, ("G6", "D7"))
trip_in()
ep.cue(bowly.t + 0.5, "drop-item.wav", 0.35)
trip_out(1.5, prop="cushions3")                                       # (the sofa cushions)
bowly.face(**A.SMUG)
bowly.walk(440.0, speed=100)
for k, cx in enumerate((600.0, 780.0, 960.0)):                        # a neat row of stepping stones
    bowly.pose(0.18, arms="up").pose(0.15, arms="reach")
    t = bowly.t
    bowly.set(prop=("cushions2", "cushions1", "")[k])
    cush[k].at(t).set(visible=1, x=560.0, y=520.0, spin=0.0).arc(0.45, cx, BASE + 4.0, -90, spin=360.0)
    ep.cue(t, "whoosh-short.wav", 0.3)
    ep.cue(t + 0.45, "impact-soft-2.wav", 0.25)
    bowly.pose(0.2, arms="down").wait(0.15)
bowly.face(**A.SMUG).wait(0.4)
bowly.face(**A.DETERMINED)
ep.cue(bowly.t, C.boing(0.3, 220), 0.3)
bowly.arc(0.45, 600.0, float(BASE - 14), -90)                       # hop
L1 = bowly.t
ep.cue(L1, "impact-soft-2.wav", 0.25)
bowly.face(**A.ALARM).pose(0.6, "out", x=690.0, arms="windmill", arm_phase=bowly.st["arm_phase"] + 0.8)
cush[0].at(L1).pose(0.6, "out", x=690.0)                             # ...it slides!
ep.cue(L1, C.slide_whistle(600, 900, 0.5), 0.3)
ep.cue(bowly.t, C.boing(0.3, 240), 0.3)
bowly.arc(0.35, 780.0, float(BASE - 14), -70, arms="up")             # hop!
L2 = bowly.t
bowly.pose(0.45, "out", x=850.0)                                     # that one slides too...
cush[1].at(L2).pose(0.45, "out", x=850.0)
bowly.set(legs="splits", splay=0.15).pose(0.2, x=905.0)              # ...a foot out to the third one
SPL = bowly.t
ep.shot(SPL - 0.1, "hold", cx=905, cy=520, zoom=1.8, ease=0.4)
ep.cue(SPL, C.slide_whistle(700, 2400, 1.3, vibrato=False), 0.35)   # the long, rising, painful whistle
ep.cue(SPL + 0.4, C.squeak(), 0.4)
bowly.face(**F(A.ALARM, eye=1.5, smile=-0.6)).pose(1.3, "in", splay=1.2)
cush[1].at(SPL).pose(1.3, "in", x=905.0 - (40 + 85 * 1.2))           # the cushions part...
cush[2].at(SPL).pose(1.3, "in", x=905.0 + (40 + 85 * 1.2))
DROP = bowly.t
ep.cue(DROP, C.bonk(), 0.7)
ep.cue(DROP, "dry-thud.wav", 0.5)
ep.shake(DROP, 9, 0.3)
silences.append((SPL, DROP + 1.6))
bowly.set(legs="sit", splay=0.0, y=float(BASE)).pose(0.15, sy=0.85).pose(0.25, "back", sy=1.0)   # ...right between them
cush[1].at(DROP).pose(0.8, "out", x=620.0)
cush[2].at(DROP).pose(0.8, "out", x=1180.0)
bowly.face(**F(A.DEADPAN, eye=1.2)).wait(1.4)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)
A.butt_slide(ep, bowly, to_x=440.0, dur=2.0)                         # ...and home again
ep.cue(bowly.t, C.boop(), 0.5)

# ------------------------------------------------------------------ ATTEMPT 9: a kettle of hot water
A9K = beats["attempt 9: kettle of hot water"] = bowly.t
A.stand_up(ep, bowly, 0.5)
idea(bowly, ("F6", "C7"))
trip_in()
ep.cue(bowly.t + 0.4, C.hiss(0.9), 0.15)                             # (the kettle, boiling)
trip_out(1.6, prop="kettle", arms="hold")
bowly.face(**A.SMUG)
bowly.walk(430.0, speed=90, arms="hold").set(arms="hold")
ep.shot(bowly.t, "hold", cx=600, cy=470, zoom=1.6, ease=0.5)
bowly.pose(0.35, arms="reach", bend=8.0)                             # pours it over the ice...
POUR = bowly.t
marks["pour"] = (POUR, POUR + 1.6)
ep.cue(POUR, C.hiss(2.8), 0.45)
marks["steam"] = (POUR + 0.3, POUR + 3.8)
bowly.face(**F(A.SMUG, ly=4)).wait(1.1)
bowly.face(**A.ALARM).wait(0.6)                                       # ...that's a LOT of steam...
FREEZE = POUR + 2.1
marks["block"] = [FREEZE, None]
ep.cue(FREEZE, C.xylo(C.hz("C7"), 0.8), 0.35)                        # (ting) - so cold the steam freezes
ep.cue(FREEZE + 0.05, C.cymbal(0.5, 9.0), 0.2)
later(bowly, FREEZE).set(prop="kettle_cold")
later(bowly, POUR + 3.5).face(**F(A.ALARM, lx=-5)).wait(0.5)         # frozen solid. Only his eyes move.
bowly.face(**F(A.ALARM, lx=5)).wait(0.5)
bowly.face(**F(A.ALARM, lx=0, ly=5)).wait(0.7)
SLIDEK = bowly.t
ep.cue(SLIDEK, C.slide_whistle(350, 1100, 2.4, vibrato=False), 0.3)
ep.cue(SLIDEK, "slide-1.wav", 0.3)
follow(SLIDEK, ease_s=0.4)
bowly.pose(2.4, "in", x=1258.0)                                      # the block sets off. Faster. Faster...
SHATTER = beats["ice block shatters"] = bowly.t
marks["block"][1] = SHATTER
ep.cue(SHATTER, "impact-wood-light.wav", 0.7)
ep.cue(SHATTER, "coins-clink-sequence.wav", 0.55)
ep.cue(SHATTER, C.cymbal(0.8, 4.0), 0.35)
ep.shake(SHATTER, 12, 0.4)
ep.shot(SHATTER + 0.05, "hold", cut=True, cx=1180, cy=480, zoom=1.7)
bowly.set(prop="")
kettle_g.at(SHATTER).set(visible=1, x=1378.0, y=520.0, spin=0.0)
kettle_g.path(0.4, [(1335.0, BASE - 44.0)], "in", spin=15.0)
ep.cue(SHATTER + 0.4, C.clank(), 0.35)
bowly.wait(0.6)                                                      # free... but frozen stiff
ep.cue(bowly.t, C.slide_whistle(900, 300, 0.7), 0.35)
bowly.pose(0.7, "in", rot=-88.0, lift=-75.0)                         # timberrr
ep.cue(bowly.t, "dry-thud.wav", 0.5)
ep.shake(bowly.t, 6, 0.25)
silences.append((POUR + 2.0, bowly.t + 0.4))
follow(bowly.t, ease_s=0.5)
ep.cue(bowly.t + 0.2, C.slide_whistle(800, 350, 2.4, vibrato=False), 0.25)
bowly.pose(2.6, "inout", x=440.0)                                    # ...and slides home, stiff as a plank
ep.cue(bowly.t, C.bonk(), 0.6)
bowly.pose(0.4, "out", rot=0.0, lift=0.0, arms="down", bend=0.0)    # thaws out
ep.cue(bowly.t, C.drumroll(0.9), 0.15)                               # brrrrr
for k in range(7):
    bowly.pose(0.06, x=443.0).pose(0.06, x=437.0)
bowly.face(**F(A.DEADPAN, eye=1.1))
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ ATTEMPT 10: spiked ice boots
A7 = beats["attempt 10: spiked boots"] = bowly.t
A.stand_up(ep, bowly, 0.5)
idea(bowly, ("E6", "B6"))
trip_in()
ep.cue(bowly.t + 0.5, "drop-item.wav", 0.4)
ep.cue(bowly.t + 1.2, C.clank(), 0.4)
trip_out(1.8, boots=1)                                                # (spiked ice boots on)
bowly.face(**A.SMUG)
follow(bowly.t, ease_s=0.5)
n0 = len(bowly.steps)
bowly.walk(700.0, speed=85, rate=9)                                  # CLANK. CLANK. CLANK.
for st in bowly.steps[n0:]:
    ep.cue(st, C.clank(), 0.4)
bowly.face(**F(A.SMUG, ly=-1)).wait(0.4)                             # grip!
ep.cue(bowly.t, C.slide_whistle(400, 900, 0.8, vibrato=False), 0.3)
bowly.pose(0.8, "inout", lean=42.0)                                  # so much grip he can do THIS
bowly.face(**F(A.SMUG, lx=-3, ly=2)).wait(1.1)
ep.cue(bowly.t - 0.9, "bell-ding.wav", 0.25)
bowly.pose(0.6, "inout", lean=0.0)
ep.cue(bowly.t, C.squeak(), 0.3)
bowly.face(**F(A.DETERMINED, lx=6)).wait(0.2)                        # next step... stuck
for k in range(3):                                                   # the spikes won't come out
    ep.cue(bowly.t, C.squeak(), 0.35)
    bowly.pose(0.22, "out", sy=1.08).pose(0.22, "in", sy=0.95)
bowly.pose(0.5, "in", sy=0.85)                                       # one... big... pull
POP = bowly.t
ep.cue(POP, "pop-2.wav", 0.6)
ep.cue(POP, C.slide_whistle(500, 1400, 0.35), 0.4)
bowly.set(boots=0, socks=1, sy=1.0).face(**A.ALARM)
boots_g.at(POP).set(visible=1, x=700.0, y=float(BASE), spin=0.0)     # the boots stay. He doesn't.
bowly.arc(0.55, 640.0, float(BASE), -120)
ep.cue(bowly.t, C.squeak(), 0.4)
for k in range(2):                                                   # socks on ice: no chance
    bowly.pose(0.2, arms="windmill", arm_phase=bowly.st["arm_phase"] + 0.6, x=646.0).pose(0.2, x=634.0)
bowly.pose(0.2, "in", legs="splits", splay=1.0, arms="up")
ep.cue(bowly.t, C.bonk(), 0.6)
ep.cue(bowly.t, "dry-thud.wav", 0.5)
ep.shake(bowly.t, 8, 0.3)
bowly.pose(0.12, legs="sit", splay=0.0, sy=0.85, arms="down").pose(0.2, "back", sy=1.0)
bowly.face(**A.SHEEPISH).wait(0.6)
A.knee_shuffle(ep, bowly, 440.0, speed=110)                          # home on his knees
A.stand_up(ep, bowly, 0.5)
bowly.set(facing=1)
A.deadpan(ep, bowly, 1.6)
pidge_laughs(bowly.t, 1.5)
bowly.wait(1.5)

# ------------------------------------------------------------------ INTERLUDE: a snowball for Pidge
SB = beats["interlude: snowball, roof avalanche"] = bowly.t
bowly.face(**F(A.ANNOYED, lx=7, ly=-3)).wait(0.6)                    # that bird...
bowly.pose(0.4, x=392.0)                                             # (a step back, under the eaves)
A.pick_up(ep, bowly, 0.4)                                            # scoops up some snow
bowly.set(prop="snowball")
A.straighten(ep, bowly, 0.3)
for k in range(2):                                                   # pat, pat
    ep.cue(bowly.t + 0.1, "tap.wav", 0.3)
    bowly.pose(0.12, arms="hold").pose(0.12, arms="down")
ep.shot(bowly.t, "hold", cx=800, cy=450, zoom=1.0, ease=0.4)
bowly.face(**F(A.DETERMINED, lx=7, ly=-3)).pose(0.35, "out", arms="up", bend=-12.0)   # wind-up...
THROW = bowly.t
bowly.pose(0.18, "in", arms="reach", bend=12.0)
bowly.set(prop="")
snowball.at(THROW + 0.18).set(visible=1, x=512.0, y=520.0)
snowball.arc(1.0, float(LAMP_X + 8), float(PERCH_Y - 40), -160)      # ...straight at Pidge...
snowball.arc(0.5, 1760.0, 160.0, -20)                                # ...who ducks. It sails on.
ep.cue(THROW + 0.18, "whoosh-medium-1s.wav", 0.4)
later(pidge, THROW + 0.95).pose(0.15, "out", sy=0.55).wait(0.25).pose(0.2, "back", sy=1.0)
ep.cue(THROW + 2.1, C.honk(), 0.3)                                   # (somewhere down the street: a car)
bowly.wait(0.8).pose(0.3, bend=0.0, arms="down").face(**F(A.DEADPAN, lx=7, ly=-3))
later(pidge, THROW + 2.0).face(lid_l=0.5).wait(0.6)                  # Pidge looks at him. Then at his roof.
ep.shot(THROW + 2.2, "hold", cx=430, cy=420, zoom=1.3, ease=0.8)
A.pidge_fly(ep, pidge, 307.0, 160.0, 1.6, -120)                      # up onto his chimney...
for k in range(2):                                                   # stomp. stomp.
    pidge.pose(0.1, "in", sy=0.8).pose(0.1, "out", sy=1.0)
    ep.cue(pidge.t, "stamp-thud.wav", 0.3)
AVAL = beats["the avalanche"] = pidge.t
marks["aval"] = AVAL
ep.cue(AVAL, "whoosh-short.wav", 0.4)
ep.cue(AVAL + 0.75, "dry-thud.wav", 0.7)
ep.cue(AVAL + 0.75, C.cymbal(0.6, 6.0), 0.25)
later(bowly, AVAL + 0.35).face(**F(A.ALARM, ly=-8))                  # looks up...
OUTS = AVAL + 0.75 + 1.8                                             # ...buried. Then out he pops.
marks["pile"] = (AVAL + 0.75, OUTS, OUTS + 2.0)
silences.append((AVAL + 0.6, OUTS + 2.0))
later(bowly, OUTS).face(**A.DEADPAN)
ep.cue(OUTS, C.boop(400, 900, 0.12), 0.4)
bowly.pose(0.25, "back", hat_lift=12.0).wait(1.75)
pidge_laughs(OUTS + 0.4, 1.4, dy=-50, back=lambda tt: ep.shot(tt, "hold", cut=True, cx=430, cy=470, zoom=1.5))
bowly.pose(0.6, arms="shake", hat_lift=0.0)                          # brushes himself off
ep.cue(OUTS + 2.0, C.shaker(3), 0.35)
bowly.pose(0.1, arms="down")
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.6, -140)

# ------------------------------------------------------------------ ATTEMPT 11: the giant magnet
A8 = beats["attempt 11: giant magnet"] = bowly.t
follow(A8, ease_s=0.6)
idea(bowly, ("C6", "F6"))
trip_in()
ep.cue(bowly.t + 0.6, C.clank(), 0.4)
trip_out(1.6, socks=0, prop="magnet", arms="hold")                    # (shoes back on; a giant magnet)
bowly.face(**A.SMUG)
bowly.walk(430.0, speed=90, arms="hold").set(arms="hold")
ON = bowly.t
ep.shot(ON, "hold", cx=820, cy=450, zoom=1.15, ease=0.7)
marks["magnet"] = [ON + 0.3, None]
ep.cue(ON + 0.3, C.hum(9.0), 0.35)                                    # VMMMMMMM
bowly.face(**F(A.SMUG, lx=6)).wait(1.4)                              # the paper... does nothing. (It's paper.)
bowly.face(**F(A.ANNOYED, lx=6)).pose(0.5, arms="shake").pose(0.1, arms="hold")
bowly.face(**F(A.CONTENT, lx=2, ly=3)).wait(0.5)                     # looks at the magnet. Hm.
M1 = bowly.t
rod_g.at(M1).path(0.3, [(MAG_TIP[0] + 26, MAG_TIP[1] - 10)], "in", spin=70.0)   # CLINK: the rod leaps up
ep.cue(M1 + 0.3, "coin-clink.wav", 0.6)
ep.cue(M1 + 0.3, C.clank(), 0.4)
bowly.face(at=M1 + 0.3, **F(A.ALARM, lx=6))
pogo_g.at(M1 + 0.4).path(0.45, [(MAG_TIP[0] + 40, MAG_TIP[1] + 10)], "in", spin=630.0)    # CLANK: the pogo stick
ep.cue(M1 + 0.85, C.clank(), 0.5)
kettle_g.at(M1 + 0.8).path(0.45, [(MAG_TIP[0] + 52, MAG_TIP[1] - 46)], "in", spin=-20.0)  # CLONK: the kettle
ep.cue(M1 + 1.25, "impact-wood-light.wav", 0.5)
ep.cue(M1 + 1.25, "coin-clink.wav", 0.4)
bowly.wait(0.3).pose(0.15, "out", x=422.0).pose(0.2, x=430.0)
later(bowly, M1 + 0.85).pose(0.12, "out", x=424.0).pose(0.15, x=430.0)
later(bowly, M1 + 1.25).pose(0.12, "out", x=424.0).pose(0.15, x=430.0)
M2 = bowly.t + 0.5
boots_g.at(M2).pose(0.12, x=704.0).pose(0.12, x=696.0).pose(0.12, x=704.0).pose(0.12, x=700.0)
ep.cue(M2, C.squeak(), 0.3)
boots_g.set(spikes=1)
BT = boots_g.t
ep.cue(BT, "pop-2.wav", 0.5)
boots_g.path(0.45, [(MAG_TIP[0] + 34, MAG_TIP[1] + 46)], "in", spin=-200.0)   # the boots rip free... CLANG
ep.cue(BT + 0.45, C.clank(), 0.6)
ep.cue(BT + 0.45, "impact-wood-light.wav", 0.4)
later(bowly, BT + 0.45).pose(0.15, "out", x=418.0).pose(0.2, x=430.0)
M3 = BT + 1.3
later(pidge, M3 - 0.4).face(lid_l=0.0)                               # ...and Pidge has a metal ring on its leg
pidge.set(fly=1, facing=1)
ep.cue(M3, C.slide_whistle(1600, 500, 1.4), 0.35)
pidge.pose(1.4, "in", x=MAG_TIP[0] + 48.0, y=MAG_TIP[1] - 30.0)      # pulled in, backwards, flapping like mad
WHAM = beats["magnet catches Pidge"] = pidge.t
ep.cue(WHAM, C.bonk(), 0.7)
ep.cue(WHAM, "dry-thud.wav", 0.4)
ep.shake(WHAM, 9, 0.3)
pidge.set(fly=0, sx=0.8).pose(0.25, "back", sx=1.0)
marks["pidge_stars"] = (WHAM, WHAM + 1.6)
ep.shot(WHAM + 0.05, "hold", cut=True, cx=540, cy=480, zoom=1.8)
bowly.face(at=WHAM, **F(A.ALARM, lx=6))
later(bowly, WHAM + 0.7).face(**F(A.SHEEPISH, lx=6))                 # eye to eye. An awkward smile.
later(pidge, WHAM + 1.0).set(facing=-1).face(lid_l=0.55)             # Pidge turns round. Not amused.
DROPM = WHAM + 2.2
silences.append((WHAM, DROPM + 3.6))
later(bowly, DROPM).set(prop="", arms="down")                        # he lets go of the lot
marks["magnet"][1] = DROPM
magnet_g.at(DROPM).set(visible=1, x=508.0, y=550.0, spin=0.0).path(0.35, [(520.0, BASE - 44.0)], "in")
rod_g.at(DROPM).path(0.4, [(600.0, BASE + 8.0)], "in", spin=-6.0)
boots_g.at(DROPM).path(0.35, [(650.0, float(BASE))], "in", spin=0.0)
pogo_g.at(DROPM).path(0.4, [(700.0, BASE + 6.0)], "in", spin=720.0)
kettle_g.at(DROPM).path(0.38, [(585.0, BASE - 44.0)], "in", spin=0.0)
ep.cue(DROPM + 0.35, "coins-clink-sequence.wav", 0.5)
ep.cue(DROPM + 0.4, C.clank(), 0.5)
ep.cue(DROPM + 0.4, "impact-soft-3.wav", 0.4)
later(pidge, DROPM).set(fly=1).pose(0.5, "out", x=520.0, y=440.0)   # beak to nose
ep.cue(DROPM + 0.6, C.coo(2), 0.45)
pidge.wait(1.4)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.5, -120)     # this means war
bowly.wait(0.5)
ep.cue(bowly.t + 0.6, C.boop(300, 180, 0.2), 0.4)                    # gulp
bowly.face(**A.SHEEPISH).wait(1.6)

# ------------------------------------------------------------------ ATTEMPT 12: the salt plan
A9 = beats["attempt 12: salt"] = bowly.t
follow(A9, ease_s=0.6)
idea(bowly, ("C6", "E6", "G6"))
trip_in()
ep.cue(bowly.t + 0.6, "paper-handle-1.wav", 0.35)
trip_out(1.6, prop="saltbag", arms="shake")
bowly.face(**A.SMUG)
ep.cue(bowly.t, C.ta_da(), 0.35)
S0 = bowly.t
n0 = len(bowly.steps)
bowly.walk(1300.0, speed=80, arms="shake")                           # salt, step, salt, step...
S1 = bowly.t
for st in bowly.steps[n0:][::2]:
    ep.cue(st, C.shaker(2), 0.3)
marks["salt"] = (S0, S1)
EAT0 = S0 + (1000 - DOOR_X) / 80                                     # Pidge snacks on the salt behind him
later(pidge, EAT0 - 1.5)
A.pidge_fly(ep, pidge, 835.0, float(BASE), 1.5, -140)
marks["eat"] = (pidge.t, pidge.t + 1.3)
A.pidge_peck(ep, pidge, 5)
pidge.face(lid_l=0.5)
ep.cue(pidge.t, C.coo(2), 0.3)
A.pidge_fly(ep, pidge, float(LAMP_X), float(PERCH_Y), 1.6, -150)
bowly.set(prop="", arms="down")
marks["sack"] = bowly.t
A.tip_hat(ep, bowly)                                                 # and THAT is how it's done
A.pick_up(ep, bowly, 0.5)
GUST = beats["the gust"] = bowly.t
ep.cue(GUST - 0.4, C.coo(1), 0.4)
later(pidge, GUST - 0.3).set(fly=1).wait(1.3).set(fly=0)            # Pidge flaps. HARD.
ep.cue(GUST, "whoosh-long-2s.wav", 0.6)
ep.cue(GUST + 0.2, "send-whoosh-up.wav", 0.4)
marks["gust"] = GUST
paper.at(GUST).path(2.6, [(1250.0, 420.0), (950.0, 560.0), (700.0, 430.0), (DOOR_X + 103.0, float(PAPER_Y))],
                    "inout", spin=1080.0)                            # ...the paper flies all the way home
ep.shot(GUST + 0.2, "hold", cx=800, cy=450, zoom=1.0, ease=0.6)
bowly.face(**F(A.ALARM, lx=-7)).wait(2.6)                            # watches it go... all the way home
A.straighten(ep, bowly, 0.5)
CLOSE = bowly.t
ep.shot(CLOSE, "on", cut=True, actor=bowly, dy=-190, zoom=2.0)      # CUT: close on Bowly
bowly.face(**A.DEADPAN).wait(1.9)                                    # the long, flat look
silences.append((GUST + 0.8, bowly.t))
bowly.face(**A.DETERMINED)
follow(bowly.t, ease_s=0.35)
bowly.walk(880.0, speed=260, rate=20)                                # runs back along his salt...
bowly.face(**A.ALARM)                                                 # ...onto the bit Pidge ate
ep.cue(bowly.t, C.zip_up(0.3), 0.4)
ep.cue(bowly.t + 0.1, C.slide_whistle(1400, 500, 1.3), 0.3)
bowly.set(facing=-1).pose(0.2, rot=-88.0, lift=-75.0, arms="dive", legs="stand")
bowly.pose(1.3, "linear", x=HOME_DOOR.cx)                            # ...and straight in through his own front door
CRASH = beats["crash indoors"] = bowly.t
bowly.set(visible=0)
burst_in(CRASH)                                                      # (it bursts open - and swings to behind him)
crash_inside(CRASH)
silences.append((CRASH, CRASH + 2.2))
ep.shot(CRASH + 0.3, "hold", cx=560, cy=470, zoom=1.5, ease=0.6)

# ------------------------------------------------------------------ TOPPER
TOP = beats["topper"] = CRASH + 2.2
bowly.at(TOP).set(y=float(BASE), rot=0.0, lift=0.0, sx=1.0, sy=1.0, bend=0.0)
A.come_out(ep, bowly, HOME_DOOR, t=TOP, facing=1, arms="down", prop="", legs="stand")   # out again, by the door
bowly.face(**A.SHEEPISH)
A.dizzy(ep, bowly, 1.8)
bowly.face(**F(A.CONTENT, lx=4, ly=8)).wait(0.9)                     # looks down... there it is, at his feet
ep.cue(bowly.t, C.xylo_run(["C5", "E5", "G5"], step=0.08), 0.3)
A.pick_up(ep, bowly, 0.45)
paper.at(bowly.t).set(visible=0)
bowly.set(prop="newspaper")
A.straighten(ep, bowly)
A.tip_hat(ep, bowly)                                                 # victory!
bowly.set(prop="", tuck="newspaper")
bowly.face(**F(A.CONTENT, lx=-4, ly=8)).set(facing=-1)              # and now: coffee
A.pick_up(ep, bowly, 0.45)
marks["mug_up"] = bowly.t
bowly.set(prop="mug_frozen")
A.straighten(ep, bowly)
bowly.set(facing=1)
bowly.pose(0.4, arms="sip").face(**A.BLISS).wait(0.8)               # at last...
bowly.face(**F(A.DEADPAN, ly=6))                                     # ...frozen solid
bowly.pose(0.3, arms="hold")
for k in range(2):
    ep.cue(bowly.t + 0.12, "coin-clink.wav", 0.6)                    # tink. tink.
    bowly.pose(0.14, arms="sip").pose(0.14, arms="hold")
A.deadpan(ep, bowly, 1.4)
bowly.pose(0.4, arms="shrug").pose(0.3, arms="down")
bowly.pose(0.3, arms="hold")                                         # (frozen mug in hand, paper under his arm)
A.go_in(ep, bowly, HOME_DOOR, speed=60)                              # in he goes - door open, in, shut
IN = bowly.t
silences.append((IN, IN + 8.0))
ep.cue(IN + 2.0, C.slide_whistle(1200, 300, 0.6), 0.4)              # ...one last slip, indoors
ep.cue(IN + 2.6, C.bonk(), 0.8)
ep.cue(IN + 2.7, "impact-soft-2.wav", 0.6)
ep.cue(IN + 2.8, "coins-clink-sequence.wav", 0.45)
ep.shake(IN + 2.6, 10, 0.4)
ep.cue(IN + 3.3, C.sad_trombone(), 0.6)
ep.shot(IN + 3.4, "hold", cx=800, cy=450, zoom=1.0, ease=1.6)       # pull back: the whole street, and the junk
later(pidge, IN + 3.6)
A.pidge_laugh(ep, pidge, 2.2)
END = beats["end card"] = IN + 6.2
TOTAL = END + 5.0
ep.cue(END, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.45)
ep.cue(END + 0.45, C.ta_da(), 0.4)

# ------------------------------------------------------------------ score: funky groove, a waltz, silence on the big beats
cuts = []
for a, b in sorted(silences + waltz):
    if cuts and a - cuts[-1][1] < 1.5:                               # never restart the groove for a moment
        cuts[-1] = (cuts[-1][0], max(cuts[-1][1], b))
    else:
        cuts.append((a, b))
t0 = INTRO
for a, b in cuts:
    ep.section("funk", t0, a)
    t0 = max(t0, b)
ep.section("funk", t0, TOTAL - 0.3)
for a, b in waltz:
    ep.section("waltz", a, b)


# ------------------------------------------------------------------ scene
def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


class Scene:
    def __init__(self):
        self.far = T.paint_background(self.make_far())
        self.near = self.make_near()
        rnd = random.Random(5)
        self.flakes = [(rnd.uniform(0, T.OUT_W), rnd.uniform(0, T.OUT_H), rnd.uniform(25, 60), rnd.uniform(1.5, 4.0),
                        rnd.uniform(0, 6.28)) for _ in range(120)]
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        rs = random.Random(3)
        self.salt = [(380 + i * 7 + rs.uniform(-3, 3), rs.uniform(-3, 4)) for i in range(int((1370 - 380) / 7))]

    # ---- painted once
    def make_far(self):
        img = Image.new("RGBA", (T.RW, T.RH), (206, 226, 242, 255))
        p = Pen(img)
        p.ell((1250, 70, 1370, 190), (255, 240, 200), w=0)                        # pale winter sun
        for x0, w, h, c in ((-40, 230, 230, (196, 206, 226)), (230, 180, 280, (186, 198, 222)),
                            (450, 250, 210, (200, 210, 230)), (760, 200, 300, (190, 201, 224)),
                            (1000, 260, 240, (198, 208, 228)), (1300, 340, 270, (188, 199, 223))):
            p.rect((x0, BASE - h, x0 + w, BASE + 40), c, r=6, w=0)
            p.rect((x0 - 6, BASE - h - 14, x0 + w + 6, BASE - h + 10), (246, 249, 253), r=10, w=0)   # roof snow
            for wy in range(BASE - h + 40, BASE - 20, 50):
                for wx in range(x0 + 24, x0 + w - 30, 46):
                    p.rect((wx, wy, wx + 20, wy + 26), (236, 226, 190), r=3, w=0)
        return img

    def make_near(self):
        img = Image.new("RGBA", (T.RW, T.RH), (0, 0, 0, 0))
        p = Pen(img)
        p.rect((-10, BASE - 8, 1610, 910), (236, 242, 250), r=0, w=0)            # snowy garden
        p.rect((ICE0, BASE - 8, ICE1, BASE + 36), (176, 214, 240), r=14, w=0)    # THE icy path
        for x in range(ICE0 + 30, ICE1 - 60, 95):                                 # glints
            p.line([(x, BASE + 26), (x + 34, BASE - 2)], w=4, fill=(236, 248, 255))
            p.line([(x + 14, BASE + 26), (x + 30, BASE + 8)], w=3, fill=(236, 248, 255))
        # the house
        p.rect((-30, 300, 395, BASE - 4), (246, 226, 170), r=0, w=0)
        p.poly([(-60, 310), (183, 150), (425, 310)], (178, 84, 70), w=0)
        p.poly([(-60, 310), (183, 150), (425, 310), (405, 322), (183, 172), (-40, 322)], (248, 251, 255), w=0)
        p.rect((285, 170, 330, 260), (160, 80, 66), r=2, w=0)                     # chimney
        p.rect((279, 160, 336, 178), (248, 251, 255), r=6, w=0)
        p.rect((40, 400, 175, 520), (200, 230, 250), r=6, w=0)                    # window + curtains
        p.rect((34, 394, 181, 404), (150, 110, 80), r=2, w=0)
        p.rect((40, 404, 72, 520), (222, 96, 84), r=0, w=0)
        p.rect((143, 404, 175, 520), (222, 96, 84), r=0, w=0)
        p.rect((30, 520, 185, 532), (150, 110, 80), r=2, w=0)
        p.rect((28, 512, 187, 522), (248, 251, 255), r=5, w=0)                    # snow on the sill
        p.rect((222, 380, 338, BASE - 4), (110, 78, 58), r=4, w=0)                # door frame (tall: he fits)
        p.rect((MAT_X0, BASE - 10, MAT_X1, BASE + 4), (150, 110, 80), r=3, w=0)   # doormat
        # garden lamp (Pidge's perch), then the picket fence + gate posts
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
        p.rect((1318, BASE - 150, 1332, BASE), (222, 222, 216), r=3, w=0)         # gate posts
        p.rect((1428, BASE - 150, 1442, BASE), (222, 222, 216), r=3, w=0)
        return img

    # ---- helpers
    @staticmethod
    def bowly_hand(bs):
        """Where Bowly holds the fishing line: the rod tip, or his fists in a dive."""
        fc = 1 if bs["facing"] >= 0 else -1
        if bs["prop"] == "rod":
            hx, hy = bs["x"] + 88 * fc * bs["sx"], bs["y"] + (-158 - bs["lift"]) * bs["sy"]
            return hx + 150 * fc, hy - 120
        lx, ly = bs["x"], bs["y"] + (-310 - bs["lift"]) * bs["sy"]
        px, py = bs["x"], bs["y"] - 150 * bs["sy"] - bs["lift"]
        a = math.radians(bs["rot"])
        dx, dy = lx - px, ly - py
        return px + dx * math.cos(a) - dy * math.sin(a), py + dx * math.sin(a) + dy * math.cos(a)

    @staticmethod
    def pidge_paper(ps):
        """Where the newspaper hangs from Pidge's beak."""
        fc = 1 if ps["facing"] >= 0 else -1
        hx = ps["x"] + (30 + 14 * ps["peck"]) * 0.9 * fc * ps["sx"]
        hy = ps["y"] + (-66 + 34 * ps["peck"]) * 0.9 * ps["sy"]
        return hx + 26 * fc + 6 * fc, hy + 8

    @staticmethod
    def gate_closed(t):
        g0, dur = marks["gate"]
        return smooth01((t - g0) / dur)

    @staticmethod
    def cornice(t):
        """The big lump of snow on the right of his roof: (cx, cy, angle) or None once it has landed."""
        a = marks["aval"]
        if t < a:
            return 372.0, 262.0, 33.5
        k = t - a
        if k < 0.35:                                                                # slides down the roof...
            u = (k / 0.35) ** 2
            return 372 + 58 * u, 262 + 38 * u, 33.5
        if k < 0.75:                                                                # ...and drops
            u = ((k - 0.35) / 0.4) ** 2
            return 430 - 38 * u, 300 + 60 * u, 33.5 * (1 - u)
        return None

    @staticmethod
    def pile_top(t):
        """Top of the snow pile covering Bowly (None = no pile)."""
        p0, p1, p2 = marks["pile"]
        if t < p0:
            return None
        if t < p1:
            return 392.0
        if t < p1 + 0.25:
            return 392 + 168 * smooth01((t - p1) / 0.25)
        if t < p2:
            return 560.0
        if t < p2 + 0.6:
            return 560 + 170 * smooth01((t - p2) / 0.6)
        return None

    # ---- every frame, behind the characters
    def draw_dynamic(self, p, t):
        HOME_DOOR.plate = p.img                    # live plate: the doorway patch keeps the mug, junk etc. on show
        HOME_DOOR.draw_back(p, t)                                                   # the front door
        for k in range(4):                                                          # chimney smoke
            u = (t * 0.35 + k * 0.25) % 1.0
            r = 14 + 26 * u
            p.ell((305 - r + 30 * u, 150 - 120 * u - r, 305 + r + 30 * u, 150 - 120 * u + r), (235, 238, 244), w=0)
        c = self.cornice(t)                                                         # snow on the roof (at rest)
        if c and t < marks["aval"]:
            p.rotate(c[0], c[1], c[2])
            p.ell((c[0] - 76, c[1] - 24, c[0] + 76, c[1] + 22), (250, 252, 255), w=0)
            p.rotate(0, 0, 0)
        g = self.gate_closed(t)                                                     # the gate (Pidge shuts it)
        if g > 0.01:
            r = marks["rattle"]
            wob = 5 * math.sin((t - r) * 60) * math.exp(-(t - r) * 5) if t >= r else 0.0
            x0 = 1428 - 96 * g + wob
            for k in range(3):
                px0 = x0 + (6 + 30 * k) * g
                p.poly([(px0, BASE), (px0 + 22 * g, BASE), (px0 + 22 * g, BASE - 116), (px0 + 11 * g, BASE - 130),
                        (px0, BASE - 116)], (246, 244, 236), w=0)
            p.rect((x0, BASE - 96, 1428, BASE - 84), (246, 244, 236), r=2, w=0)
            p.rect((x0, BASE - 40, 1428, BASE - 28), (246, 244, 236), r=2, w=0)
        s0, s1 = marks["salt"]                                                      # the salt line...
        if t >= s0:
            upto = bowly.state_at(min(t, s1))["x"] + 70
            e0, e1 = marks["eat"]
            gap = 0.0 if t < e0 else min(1.0, (t - e0) / (e1 - e0))                 # ...and the bite Pidge took
            for x, dy in self.salt:
                if x > upto:
                    break
                if 800 <= x <= 800 + 70 * gap:
                    continue
                p.ell((x - 4, BASE + 3 + dy, x + 4, BASE + 11 + dy), (255, 255, 255), w=0)
        if t >= marks["sack"]:                                                      # salt sack by the gate
            p.rect((1236, BASE - 74, 1296, BASE + 2), (226, 206, 168), r=14, w=0)
            p.rect((1244, BASE - 48, 1288, BASE - 24), (70, 120, 200), r=4, w=0)
        if marks["mug_down"] <= t < marks["mug_up"]:                                # the coffee, cooling...
            kind = "mug" if t - marks["mug_down"] < 25 else "mug_frozen"
            R.PROPS[kind](p, MUG_X, BASE - 9, -1, t)
        r0, r1 = marks["rope"]                                                      # the safety rope
        if r0 <= t < r1:
            bs = bowly.state_at(t)
            if bs["visible"]:
                wx, wy = bs["x"], bs["y"] - 150 * bs["sy"] - bs["lift"]
                ax, ay = ROPE_ANCHOR
                d = math.hypot(wx - ax, wy - ay)
                sag = min(150.0, 0.55 * max(0.0, ROPE_LEN - d))
                mx, my = (ax + wx) / 2, (ay + wy) / 2 + sag
                pts = []
                for i in range(17):
                    k = i / 16
                    x = (1 - k) ** 2 * ax + 2 * (1 - k) * k * mx + k * k * wx
                    y = (1 - k) ** 2 * ay + 2 * (1 - k) * k * my + k * k * wy
                    pts.append((x, min(y, BASE + 18)))
                w = 5 if d <= ROPE_LEN else max(2, 5 - (d - ROPE_LEN) / 40)
                p.line(pts, w=w, fill=(205, 170, 110))
        g0, g1 = marks["tug"]                                                       # the fishing line, taut
        if g0 <= t < g1:
            hx, hy = self.bowly_hand(bowly.state_at(t))
            px_, py_ = self.pidge_paper(pidge.state_at(t))
            p.line([(hx, hy), (px_, py_)], w=3, fill=(70, 70, 92))
        b0, b1 = marks["block"]                                                     # ice block (the back of it)
        if b0 <= t < b1:
            bx = bowly.state_at(t)["x"]
            p.rect((bx - 105, BASE - 400, bx + 105, BASE + 8), (196, 228, 246), r=16, w=0)

    # ---- every frame, in front of the characters
    def draw_front_extras(self, p, t):
        t0, t1 = marks["think"]                                                     # thought bubble: the dream
        if t0 <= t < t1:
            bs = bowly.state_at(t)
            hx, hy = bs["x"], bs["y"] - 262
            k = t - t0
            if k > 0.0:
                p.ell((hx + 37, hy - 79, hx + 55, hy - 61), (255, 255, 255), w=0)
            if k > 0.12:
                p.ell((hx + 57, hy - 117, hx + 83, hy - 91), (255, 255, 255), w=0)
            if k > 0.24:
                g = 0.6 + 0.4 * smooth01((k - 0.24) / 0.2)
                cx, cy = hx + 160, hy - 190
                for dx, dy, rx, ry in ((0, 0, 118, 72), (-80, -20, 60, 50), (80, -24, 62, 52), (-40, -52, 62, 44),
                                       (44, -56, 64, 46), (-70, 30, 52, 40), (72, 32, 54, 40)):
                    p.ell((cx + (dx - rx) * g, cy + (dy - ry) * g, cx + (dx + rx) * g, cy + (dy + ry) * g),
                          (255, 255, 255), w=0)
                if g > 0.99:
                    R.PROPS["newspaper"](p, cx - 40, cy + 2, 1, t)                  # the paper...
                    mx, my = cx + 56, cy + 18                                        # ...and a hot coffee
                    p.rect((mx - 17, my - 34, mx + 17, my + 6), (222, 84, 70), r=6, w=0)
                    p.ell((mx + 11, my - 26, mx + 29, my - 6), (222, 84, 70), w=0)
                    p.ell((mx + 16, my - 21, mx + 24, my - 11), (255, 255, 255), w=0)
                    for k in range(2):
                        u = (t * 1.5 + k * 0.5) % 1.0
                        p.ell((mx - 8 + 12 * k - 5, my - 46 - 14 * u - 5, mx - 8 + 12 * k + 5, my - 46 - 14 * u + 5),
                              (200, 206, 220), w=0)
        for f0, f1, what in marks["feet"]:                                          # Pidge carrying things in its feet
            if f0 <= t < f1:
                ps = pidge.state_at(t)
                R.PROPS[what](p, ps["x"], ps["y"] + 10, 1, t)
        q0, q1 = marks["pogo"]                                                      # the pogo stick, being ridden
        if q0 <= t < q1:
            bs = bowly.state_at(t)
            fc = 1 if bs["facing"] >= 0 else -1
            x, feet = bs["x"] + 6 * fc, bs["y"] - bs["lift"]
            p.line([(x, feet - 100), (x, feet + 20)], w=8, fill=(90, 96, 110))
            p.line([(x - 28, feet - 100), (x + 28, feet - 100)], w=8, fill=(220, 60, 60))
            p.line([(x - 24, feet - 4), (x + 24, feet - 4)], w=7, fill=(90, 96, 110))
            p.line([(x + (7 if k % 2 else -7), feet + 20 + k * 3.5) for k in range(5)], w=4, fill=(200, 205, 215))
        u0, u1 = marks["pour"]                                                      # hot water onto the ice
        if u0 <= t < u1:
            bs = bowly.state_at(t)
            fc = 1 if bs["facing"] >= 0 else -1
            sx_, sy_ = bs["x"] + 185 * fc, bs["y"] - 178
            pts = []
            for i in range(12):
                k = i / 11
                pts.append((sx_ + 30 * fc * math.sqrt(k) + 3 * math.sin(t * 30 + i), sy_ + (BASE - 2 - sy_) * k * k))
            p.line(pts, w=7, fill=(200, 230, 255))
        s0, s1 = marks["steam"]                                                     # ...a LOT of steam
        if s0 <= t < s1:
            g = smooth01((t - s0) / 1.4)
            g2 = smooth01((t - s0 - 2.3) / max(0.1, s1 - s0 - 2.3))
            cx, cy = 470.0, 520.0
            for i, (dx, dy) in enumerate(((-120, 80), (-60, -120), (40, -150), (130, -60), (150, 60), (60, 130),
                                          (-40, 110), (0, 0), (-130, -40), (20, -40))):
                r = (40 + 110 * g) * (1 - g2)
                if r < 2:
                    continue
                px_, py_ = cx + dx * g, cy + dy * g - 140 * g2
                p.ell((px_ - r, py_ - r, px_ + r, py_ + r), (246, 248, 252) if i % 2 else (232, 238, 246), w=0)
        b0, b1 = marks["block"]                                                     # ice block (the front of it)
        if b0 <= t < b1:
            bx = bowly.state_at(t)["x"]
            x0, x1, y0, y1 = bx - 105, bx + 105, BASE - 400, BASE + 8
            p.line([(x0, y0 + 16), (x0, y1), (x1, y1), (x1, y0 + 16)], w=6, fill=(235, 246, 255))
            p.line([(x0 + 16, y0), (x1 - 16, y0)], w=6, fill=(235, 246, 255))
            for gx, gy, L in ((-70, 40, 70), (-40, 70, 40), (50, 210, 60), (70, 240, 30)):
                p.line([(bx + gx, y0 + gy), (bx + gx + L * 0.6, y0 + gy - L * 0.6)], w=5, fill=(250, 253, 255))
        if marks["block"][1] <= t < marks["block"][1] + 0.9:                        # ...shattering
            k = t - marks["block"][1]
            rnd = random.Random(9)
            bx = bowly.state_at(marks["block"][1])["x"]
            for i in range(12):
                x0_, y0_ = bx + rnd.uniform(-100, 100), rnd.uniform(BASE - 380, BASE - 20)
                vx, vy = rnd.uniform(-420, 420), rnd.uniform(-520, -120)
                x_, y_ = x0_ + vx * k, min(BASE + 10, y0_ + vy * k + 900 * k * k)
                s_ = rnd.uniform(10, 22)
                p.poly([(x_, y_ - s_), (x_ + s_ * 0.8, y_ + s_ * 0.6), (x_ - s_ * 0.7, y_ + s_ * 0.5)],
                       (210, 236, 250), w=0)

    # ---- every frame, in front of the characters
    def draw_front(self, p, t):
        p.ell((BANK_X - 132, BASE - 10, BANK_X + 132, BASE + 62), (206, 220, 240), w=0)   # snow bank (low:
        p.ell((BANK_X - 125, BASE - 62, BANK_X + 125, BASE + 50), (246, 249, 254), w=0)   # hides feet, not
        p.ell((BANK_X - 78, BASE - 84, BANK_X + 46, BASE - 30), (251, 253, 255), w=0)     # people walking by)
        a = marks["aval"]
        c = self.cornice(t)
        if c and t >= a:                                                            # the avalanche, falling
            p.rotate(c[0], c[1], c[2])
            p.ell((c[0] - 76, c[1] - 24, c[0] + 76, c[1] + 22), (250, 252, 255), w=0)
            p.rotate(0, 0, 0)
        top = self.pile_top(t)
        if top is not None:                                                         # ...and Bowly under it
            bx = 392.0
            p.ell((bx - 130, top, bx + 130, BASE + 34), (244, 248, 253), w=0)
            p.ell((bx - 70, top - 18, bx + 60, top + 60), (251, 253, 255), w=0)
        p0, p1, p2 = marks["pile"]
        if p1 <= t < p2 + 0.3:                                                      # a snow cap on his hat
            bs = bowly.state_at(t)
            hx, hy = bs["x"], bs["y"] - 262 - 62 + 18 - bs["hat_lift"] - 50
            p.ell((hx - 40, hy - 16, hx + 40, hy + 10), (251, 253, 255), w=0)
        m0, m1 = marks["magnet"]                                                    # magnetic waves
        if m0 <= t < (m1 or m0):
            for k in range(3):
                rr = 30 + ((t * 90 + k * 40) % 120)
                arc = [(MAG_TIP[0] + 10 + rr * math.cos(a_), MAG_TIP[1] + rr * math.sin(a_))
                       for a_ in [(-0.6 + 1.2 * i / 10) for i in range(11)]]
                p.line(arc, w=3, fill=(255, 120, 120))
        s0, s1 = marks["pidge_stars"]
        if s0 <= t < s1:                                                            # Pidge, seeing stars
            ps = pidge.state_at(t)
            fc = 1 if ps["facing"] >= 0 else -1
            hx, hy = ps["x"] + 27 * fc, ps["y"] - 59
            for k in range(3):
                ang = t * 6 + k * 2 * math.pi / 3
                T.star(p, hx + 34 * math.cos(ang), hy - 30 + 8 * math.sin(ang), 9)
        self.draw_front_extras(p, t)
        HOME_DOOR.draw_front(p, t)                 # whoever is in the doorway is INSIDE: frame + door in front

    def overlay(self, out, t):
        d = ImageDraw.Draw(out)
        g = marks["gust"]
        blow = 520 * min(max(t - g, 0.0), 2.6)                                      # the gust drives the snow
        for x0, y0, sp, r, ph in self.flakes:
            y = (y0 + sp * t) % (T.OUT_H + 20) - 10
            x = (x0 + 10 * math.sin(t * 0.8 + ph) - blow) % (T.OUT_W + 20) - 10
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "The Icy Step", (t - INTRO) / 0.5)
        if t >= END:
            T.title_card(out, "MR. BOWLY", "See you on Chuckle Street!", (t - END) / 0.5)

    def ident(self, d, t):
        W, H = T.OUT_W, T.OUT_H
        d.rectangle((0, 0, W, H), fill=(255, 205, 70))
        for k in range(12):                                                         # soft sunburst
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
