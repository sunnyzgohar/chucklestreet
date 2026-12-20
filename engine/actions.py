"""Action library: reusable comedy moves, each with its timing, pose changes, face and sound cues.

Episodes are written by chaining these (and the director's walk/pose/set/arc). Later, the AI episode writer will
compose new gags from exactly these building blocks - so every move added here is a skill the channel keeps.
All functions schedule at the actor's current time cursor and return the actor (chainable style).
"""
import math

import comedy_sfx as C

# ------------------------------------------------------------------ faces
SMUG = dict(lx=0, ly=1, smile=0.75, lid_l=0.32, lid_r=0.32, bl=-3, br=-3, smirk=0.0, til=0, tir=0, eye=1.0)
CONTENT = dict(smile=0.35, lid_l=0.15, lid_r=0.15, bl=0, br=0, smirk=0, til=0, tir=0, eye=1.0)
ALARM = dict(eye=1.3, lid_l=0, lid_r=0, smile=-0.25, bl=-10, br=-10, til=0.4, tir=0.4)
DEADPAN = dict(lx=0, ly=0, lid_l=0.5, lid_r=0.5, smile=0.0, smirk=0.0, bl=0, br=0, til=0, tir=0, eye=1.0)
DETERMINED = dict(lid_l=0.25, lid_r=0.25, smile=-0.1, smirk=0.25, bl=4, br=4, til=-0.8, tir=-0.8, eye=1.0)
BLISS = dict(lid_l=0.95, lid_r=0.95, smile=0.8, bl=-4, br=-4, til=0.3, tir=0.3)
ANNOYED = dict(lid_l=0.35, lid_r=0.35, smile=-0.2, bl=5, br=5, til=-0.9, tir=-0.9, eye=1.0)
SHEEPISH = dict(lx=0, ly=2, smile=0.4, lid_l=0.28, lid_r=0.28, til=0.8, tir=0.8, bl=0, br=0, smirk=0)


def smug_to_camera(ep, a, dur=1.2):
    a.face(**SMUG)
    ep.cue(a.t + 0.1, "bell-ding.wav", 0.22)
    return a.wait(dur)


def tip_hat(ep, a):
    t = a.t
    ep.cue(t + 0.15, C.xylo_run(["G5", "C6"], step=0.09), 0.4)
    a.face(**SMUG)
    a.set(arms="tip").pose(0.25, hat_lift=22).pose(0.3, hat_lift=0).set(arms="down")
    return a.wait(0.2)


def deadpan(ep, a, dur=1.6):
    """Turn to the viewer, flat face, a beat of silence (the funniest 1.5 s in slapstick)."""
    a.face(**DEADPAN)
    return a.wait(dur)


def slip_fall(ep, a, slide_by=110.0, scramble=1.4, shake=True):
    """Feet go, legs scramble, arms windmill, splits, THUD onto his bottom."""
    t = a.t
    ep.cue(t, C.slide_whistle(520, 1250, 0.45), 0.4)
    ep.cue(t + 0.45, C.slide_whistle(1250, 700, 0.35), 0.35)
    ep.cue(t + 0.85, C.slide_whistle(700, 1300, 0.4), 0.35)
    a.face(**ALARM)
    x = a.st["x"]
    a.pose(scramble, "linear", legs="walk", arms="windmill", phase=a.st["phase"] + 44, arm_phase=2.2,
           x=x + slide_by * a.st["facing"])
    ep.cue(a.t, C.squeak(), 0.4)
    a.pose(0.22, "out", legs="splits", splay=1.0, arms="up")
    ep.cue(a.t + 0.08, C.bonk(), 0.8)
    ep.cue(a.t + 0.08, "dry-thud.wav", 0.5)
    if shake:
        ep.shake(a.t + 0.08, 10, 0.35)
    a.pose(0.12, "in", legs="sit", splay=0.0, sy=0.82, arms="down")
    return a.pose(0.25, "back", sy=1.0)


def butt_slide(ep, a, to_x, dur=1.8):
    ep.cue(a.t, C.slide_whistle(1000, 300, dur), 0.3)
    ep.cue(a.t, "whoosh-long-2s.wav", 0.25)
    return a.pose(dur, "out", legs="sit", x=to_x)


def stand_up(ep, a, dur=0.5):
    a.pose(dur * 0.6, "out", legs="kneel", sy=0.95)
    return a.pose(dur * 0.4, "back", legs="stand", sy=1.0, splay=0.0)


def belly_slide(ep, a, to_x, dur=1.6):
    """Flat on his belly, arms forward like Superman, whizzing along the ice."""
    fc = 1 if to_x >= a.st["x"] else -1
    ep.cue(a.t, C.zip_up(0.3), 0.4)
    ep.cue(a.t + 0.1, C.slide_whistle(1400, 500, dur), 0.3)
    a.set(facing=fc).pose(0.2, rot=88 * fc, lift=-75, arms="dive", legs="stand", bend=0.0)   # body rests on the ice
    return a.pose(dur, "inout", x=to_x)


def get_up_from_belly(ep, a):
    a.pose(0.35, "out", rot=0, lift=0, arms="down")
    return a.pose(0.2, "back", sy=1.0)


def skate(ep, a, xs, glide=1.6):
    """Graceful figure skating along a list of x positions (pair with ep.section('waltz', ...))."""
    a.face(**BLISS)
    for x in xs:
        a.pose(glide, "inout", legs="skate", arms="up", x=x, phase=a.st["phase"] + math.pi,
               facing=1 if x >= a.st["x"] else -1)
    return a


def knee_shuffle(ep, a, to_x, speed=60.0):
    """Shuffling along on his knees, one little hop at a time (squeaks)."""
    x0 = a.st["x"]
    n = max(2, int(abs(to_x - x0) / 40))
    fc = 1 if to_x >= x0 else -1
    a.set(legs="kneel", facing=fc)
    for i in range(n):
        ep.cue(a.t, C.squeak(), 0.15)
        a.pose(40 / speed * 0.5, "out", x=x0 + (to_x - x0) * (i + 0.5) / n, lift=8)
        a.pose(40 / speed * 0.5, "in", x=x0 + (to_x - x0) * (i + 1) / n, lift=0)
    return a


def pick_up(ep, a, dur=0.45):
    """Bend at the waist and reach the ground: the front hand ends ~103 px in front of his feet, ~15 px up."""
    return a.pose(dur, "out", arms="pick", bend=50.0, sy=0.96)


def straighten(ep, a, dur=0.35):
    return a.pose(dur, "back", arms="down", sy=1.0, bend=0.0)


def bow(ep, a, dur=0.5, hold=0.35):
    """A proud little bow from the waist."""
    return a.pose(dur, "out", bend=35.0, arms="down").wait(hold).pose(0.35, "back", bend=0.0)


def dizzy(ep, a, dur=2.0):
    a.set(stars=1, spiral=1)
    for k in range(int(dur / 0.45)):
        ep.cue(a.t + k * 0.45, C.tweet(2), 0.25)
    x = a.st["x"]
    for k in range(int(dur / 0.5)):
        a.pose(0.25, "inout", x=x + 6).pose(0.25, "inout", x=x - 6)
    return a.set(stars=0, spiral=0)


# ------------------------------------------------------------------ doors + pockets (attention to detail)
def go_in(ep, a, door, speed=100.0, shut=True, depth=14.0, scale=0.82):
    """Walk up to the door, reach for the handle, open it, step INTO the doorway (behind the frame, a little
    further away) and pull it shut in front of him. Never just vanish."""
    a.walk(door.cx, speed=speed, arms=a.st.get("arms", "down") if a.st.get("prop") else "swing")
    a.pose(0.22, arms="reach" if not a.st.get("prop") else a.st["arms"])
    t = a.t
    door.set(t, 1.0, 0.45)
    ep.cue(t, C.creak(0.45), 0.4)
    a.wait(0.4)
    t_in = a.t
    door.inside.append([t_in, None])
    a.pose(0.45, "inout", sx=scale, sy=scale, y=a.st["y"] - depth)
    if shut:
        tc = a.t
        door.set(tc, 0.0, 0.4)
        ep.cue(tc + 0.36, "stamp-thud.wav", 0.4)
        a.wait(0.42)
    a.set(visible=0)
    door.inside[-1][1] = a.t
    return a.set(sx=1.0, sy=1.0, y=a.st["y"] + depth)


def come_out(ep, a, door, t=None, shut=True, depth=14.0, scale=0.82, **state):
    """From inside the house: the door opens, he steps out of the doorway, and it shuts behind him."""
    t0 = a.t if t is None else max(a.t, t)
    st = dict(visible=1, x=door.cx, y=a.st["y"] - depth, sx=scale, sy=scale, facing=1, legs="stand")
    st.update(state)
    a.at(t0).set(**st)
    door.inside.append([t0, None])
    door.set(t0 + 0.1, 1.0, 0.45)
    ep.cue(t0 + 0.1, C.creak(0.45), 0.4)
    a.wait(0.55).pose(0.45, "inout", sx=1.0, sy=1.0, y=a.st["y"] + depth, x=door.cx + 44 * (1 if st["facing"] > 0 else -1))
    door.inside[-1][1] = a.t
    if shut:
        door.set(a.t + 0.15, 0.0, 0.4)
        ep.cue(a.t + 0.5, "stamp-thud.wav", 0.35)
    return a


def from_pocket(ep, a, prop, arms="hold"):
    """Hand into the coat pocket... and out comes the thing."""
    a.pose(0.22, "inout", arms="pocket")
    ep.cue(a.t, "paper-shuffle.wav", 0.18)
    a.wait(0.12).set(prop=prop)
    return a.pose(0.25, "out", arms=arms)


def into_pocket(ep, a):
    a.pose(0.22, "inout", arms="pocket")
    ep.cue(a.t, "paper-shuffle.wav", 0.18)
    return a.set(prop="").wait(0.1).pose(0.22, arms="down")


# ------------------------------------------------------------------ Pidge
def pidge_fly(ep, b, to_x, to_y, dur=1.4, height=-90.0):
    ep.cue(b.t, "whoosh-soft.wav", 0.3)
    b.set(fly=1, facing=1 if to_x >= b.st["x"] else -1)
    b.arc(dur, to_x, to_y, height, ease_kind="inout")
    return b.set(fly=0)


def pidge_laugh(ep, b, dur=1.2):
    ep.cue(b.t, C.bird_laugh(max(0.6, dur * 0.95)), 0.5)
    b.set(laugh=1).wait(dur)
    return b.set(laugh=0)


def pidge_clap(ep, b, n=4):
    """A slow, sarcastic round of applause (wings), instead of the usual laugh."""
    b.set(fly=1)
    for k in range(n):
        ep.cue(b.t + 0.15 + k * 0.42, "tap.wav", 0.4)
    b.wait(n * 0.42 + 0.2)
    return b.set(fly=0)


def pidge_peck(ep, b, n=3):
    for _ in range(n):
        ep.cue(b.t + 0.12, "tick-soft.wav", 0.25)
        b.pose(0.12, "in", peck=1.0).pose(0.14, "out", peck=0.0)
    return b


def pidge_coo(ep, b, dur=1.0):
    ep.cue(b.t, C.coo(2), 0.35)
    return b.wait(dur)
