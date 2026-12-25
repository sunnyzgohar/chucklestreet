"""Character rigs for Chuckle Street. A rig = a draw(pen, state, face, t) function + a default state.

State fields are plain numbers/strings so the director can tween them. Every pose is built from "local" coordinates
anchored at the character's feet; facing (+1 right / -1 left) mirrors them, sx/sy squash-and-stretch them, rot spins
the whole character about its middle (tumbles, belly slides).
"""
import math

import toon as T
from toon import draw_face, smooth, star

# ------------------------------------------------------------------ MR. BOWLY
BOWLY_COLORS = dict(skin=(250, 215, 175), coat=(232, 85, 62), hat=(40, 42, 62), band=(255, 200, 60),
                    button=(250, 245, 235), shoe=(40, 40, 48), legs=(40, 40, 48), stache=(60, 45, 40))

BOWLY_DEFAULT = dict(
    x=400.0, y=700.0, facing=1, sx=1.0, sy=1.0, rot=0.0, sink=0.0, lift=0.0,
    legs="stand", phase=0.0, splay=0.0,          # stand | walk | splits | sit | skate | kneel
    arms="down", arm_phase=0.0,                  # down | swing | up | windmill | hips | reach | hold | shake | shrug | tip
    hat="on", hat_x=0.0, hat_y=0.0, hat_lift=0.0,  # hat off -> drawn at (hat_x, hat_y) in the scene
    spiral=0, stars=0, shadow=1, prop="", visible=1,
    boots=0, line=0, line_x=0.0, line_y=0.0,       # spiked ice boots; fishing line end (scene coords)
    idea=0,                                       # cartoon lightbulb over his head
    socks=0,                                      # popped out of his shoes/boots: white socks
    bend=0.0,                                     # bend forward at the waist, degrees (pick things up, bow)
    tuck="",                                      # prop tucked under his arm (newspaper)
    lean=0.0,                                     # lean the whole body from the ankles, degrees (boots hold him)
    mittens=0,                                    # big blue knitted mittens instead of bare hands
    rackets=0,                                    # tennis rackets strapped on as snowshoes
    skis=0,                                       # a pair of skis
    soot=0.0,                                     # coal dust on his face and coat (0..1)
    kick=0.0,                                     # legs="kick": front leg swung from the hip, radians (+ forward)
    headband=0,                                   # red sweatband round his forehead, under the bowler (E5)
    rope=0,                                       # skipping rope between his hands; its loop angle = arm_phase (E5)
    buttons=3,                                    # coat buttons; 2 = the middle one has popped off, 1 = the lower too (E5)
)                                                 # (legs="pedal": seated, feet round a crank at local (52, -22))


def _bowly_arm(arms, side, facing, sw, t, arm_phase):
    """Hand position (local coords) for one arm. side -1 = back arm, +1 = front arm (local, before facing: draw_bowly
    passes screen side * facing). Facing left is an exact mirror of facing right."""
    fs = side                                  # +1 = the arm on the facing side = "front" arm (holds the prop)
    if arms == "up":
        return 85 * side, -285 + 8 * math.sin(t * 9 + side)
    if arms == "windmill":
        a = arm_phase * 14 + (0 if side > 0 else math.pi)
        return 62 * side + 55 * math.cos(a), -175 + 55 * math.sin(a)
    if arms == "hips":
        return 78 * side, -118
    if arms == "reach":
        return (120, -180) if fs > 0 else (68 * side, -100)
    if arms in ("hold", "shake"):
        jig = 9 * math.sin(t * 30) if arms == "shake" else 0
        return (78, -150 + jig) if fs > 0 else (70 * side, -110)
    if arms == "shrug":
        return 95 * side, -180
    if arms == "pick":                         # reaching down (pair with bend=50: the hand ends ~15 px above ground)
        return (100, -110) if fs > 0 else (60 * side, -100)
    if arms == "dig":                          # shovel / broom / vacuum hose down at the ground in front
        return (70, -110) if fs > 0 else (-18, -168)
    if arms == "toss":                         # shovel swung up over his shoulder
        return (30, -238) if fs > 0 else (-10, -196)
    if arms == "sweep":                        # a broom, low
        return (95, -72) if fs > 0 else (38, -128)
    if arms == "watch":                        # checking his wristwatch, in front of his face
        return (44, -226) if fs > 0 else (70 * side, -100)
    if arms == "push":                         # shoving something in front of him with both hands
        return (104, -176) if fs > 0 else (88, -160)
    if arms == "pocket":                       # hand in his coat pocket (taking something out / putting it away)
        return (34, -108) if fs > 0 else (70 * side, -98)
    if arms == "carry":                        # both hands out in front, carrying a plate (a cake...)
        return (88, -152) if fs > 0 else (64, -148)
    if arms == "grip":                         # both hands on a bar in front of his tummy (pogo stick)
        return 24 * side, -100
    if arms == "dive":                         # arms past both sides of the head (= Superman, in a belly slide)
        return 80 * side, -310
    if arms == "rod":                          # both hands forward on a fishing rod
        return (88, -158) if fs > 0 else (70, -140)
    if arms == "sip":                          # cup at his mouth
        return (52, -228) if fs > 0 else (70 * side, -100)
    if arms == "balance":                      # arms straight out sideways (tightrope / ice shuffle)
        return 120 * side, -175 + 10 * math.sin(t * 7 + side)
    if arms == "tip":
        return (72, -275) if side > 0 else (70 * side, -100)
    if arms == "jog":                          # elbows bent, fists pumping with his steps
        return 46 * side + (-sw * 1.4 if side > 0 else sw * 1.4), -150 - 0.5 * sw * side
    if arms == "skip":                         # hands low at his sides, turning a skipping rope
        return 80 * side + 10 * math.cos(arm_phase), -122 + 10 * math.sin(arm_phase)
    if arms == "bars":                         # both hands on an exercise bike's handlebars, out in front
        return (62, -112) if fs > 0 else (54, -106)
    if arms == "climb":                        # hugging a tree trunk in front of him, hands going up in turns
        k = math.sin(arm_phase)
        return (58, -262 - 30 * k) if fs > 0 else (46, -228 + 30 * k)
    if arms == "swing":
        return 70 * side + (-sw * 0.8 if side > 0 else sw * 0.8), -95
    return 70 * side, -98                      # down


def _hand(p, hd, s, c):
    if s.get("mittens"):                       # big blue knitted mittens
        p.ell((hd[0] - 20, hd[1] - 19, hd[0] + 20, hd[1] + 19), (66, 112, 198), w=4)
        p.rect((hd[0] - 16, hd[1] + 8, hd[0] + 16, hd[1] + 18), (240, 240, 236), r=4, w=0)
    else:
        p.ell((hd[0] - 13, hd[1] - 13, hd[0] + 13, hd[1] + 13), c["skin"], w=4)


def draw_bowly(p, s, face, t, blink=0.0):
    if not s["visible"]:
        return
    c = BOWLY_COLORS
    x, y, fc = s["x"], s["y"], (1 if s["facing"] >= 0 else -1)
    sx, sy = s["sx"], s["sy"]
    legs = s["legs"]
    walking = legs == "walk"
    ph = s["phase"]
    sw = 13 * math.sin(ph) if walking else 0
    bob = -abs(math.sin(ph)) * 7 if walking else 0
    low = s["sink"]
    if legs == "splits":
        low += 55 * s["splay"]
    elif legs == "sit":
        low += 52
    elif legs == "kneel":
        low += 28
    lift = s["lift"]

    def Q(dx, dy):                             # local (feet-anchored, facing right) -> scene
        body = dy <= -45                       # body + hips move together when he sits/sinks/bobs
        return x + dx * sx * fc, y + (dy - lift + (bob + low) * body) * sy

    # soft ground shadow (stays on the ground, shrinks when he is in the air)
    if s["shadow"]:
        h = max(0.0, lift)
        w = 80 * max(0.4, 1 - h / 300) * max(abs(sx), 0.6)
        p.d.ellipse(p.P(x - w, y - 10, x + w, y + 12), fill=(20, 24, 50, int(48 * max(0.3, 1 - h / 300))))

    p.rotate(0, 0, 0)
    if abs(s.get("lean", 0.0)) >= 0.5:         # pivot at the feet (the impossible spiked-boots lean)
        p.push_rotate(x, y, s["lean"] * fc)
    if abs(s["rot"]) >= 0.01:                  # tumble / belly slide about his middle
        p.push_rotate(x, y - 150 * sy - lift, s["rot"])
    # ---- legs
    for side in (-1, 1):
        if legs == "splits":
            top, foot = Q(20 * side, -60), Q((40 + 85 * s["splay"]) * side, -4)
        elif legs == "sit":
            top, foot = Q(20 * side, -60), Q(70 + 12 * side, -8)          # legs flat on the ground
        elif legs == "kneel":
            top, foot = Q(20 * side, -60), Q(20 * side - 30, -6)
        elif legs == "skate":
            back = side * math.sin(ph) > 0
            top = Q(20 * side, -60)
            foot = Q(-70 + 10 * side, -40) if back else Q(18 * side, -4)
        elif legs == "pedal":                  # sitting on a saddle: feet go round a crank in front of his hips
            top = Q(20 * side, -60)
            a_ = ph + (0.0 if side > 0 else math.pi)
            foot = Q(52 + 30 * math.cos(a_), -22 + 30 * math.sin(a_))
        elif legs == "kick":                   # standing on the back leg; the front one swings from the hip
            top = Q(20 * side, -60)            # (kick < 0 wound back, ~0.6 a raised foot mid-step, 1.3 a big kick)
            a = s.get("kick", 0.0)
            foot = Q(20 + 54 * math.sin(a), -60 + 54 * math.cos(a)) if side > 0 else Q(-22, -6)
        else:
            swing = sw * side * -1
            top = Q(22 * side + swing, -60)
            foot = Q(22 * side + swing, -6)
        p.line([top, foot], w=18, fill=c["legs"])
        if s.get("skis"):                      # long blue skis, tips curling up at the front
            sx0, sy0 = foot[0], foot[1] + 9
            p.line([(sx0 - 96 * fc, sy0), (sx0 + 104 * fc, sy0)], w=8, fill=(56, 118, 200))
            p.line([(sx0 + 100 * fc, sy0), (sx0 + 124 * fc, sy0 - 14)], w=8, fill=(56, 118, 200))
        if s.get("rackets"):                   # tennis rackets as snowshoes
            rx, ry = foot[0] + 14 * fc, foot[1] + 6
            p.line([(rx - 44 * fc, ry + 2), (rx - 78 * fc, ry + 6)], w=6, fill=(150, 60, 50))      # handle
            p.ell((rx - 46, ry - 12, rx + 46, ry + 14), (210, 60, 56), w=0)
            p.ell((rx - 39, ry - 7, rx + 39, ry + 9), (244, 244, 240), w=0)
            for k in (-20, 0, 20):
                p.line([(rx + k, ry - 6), (rx + k, ry + 8)], w=2, fill=(190, 190, 200))
        if s["boots"]:                         # big spiked ice boots
            p.rect((foot[0] - 24 + 6 * fc, foot[1] - 26, foot[0] + 28 + 6 * fc, foot[1] + 10), (120, 70, 45), r=8,
                   w=4)
            for k in range(4):
                sx_ = foot[0] - 18 + 6 * fc + k * 13
                p.poly([(sx_ - 4, foot[1] + 10), (sx_ + 4, foot[1] + 10), (sx_, foot[1] + 22)], (190, 195, 205), w=2)
        else:                                  # socks: 1 = both shoes off; 2 = only the front one; 3 = only the back
            sock = s["socks"] == 1 or s["socks"] == (2 if side > 0 else 3)
            p.ell((foot[0] - 15 + 5 * fc, foot[1] - 9, foot[0] + 19 + 5 * fc, foot[1] + 9),
                  (245, 245, 240) if sock else c["shoe"], w=4)
    bend = s.get("bend", 0.0)
    if abs(bend) >= 0.5:                       # upper body pivots at the hips
        hip = Q(0, -60)
        p.push_rotate(hip[0], hip[1], bend * fc)
    # ---- back arm, body, front arm (so the front arm overlaps the coat)
    arms = s["arms"]
    hands = {}
    for side in (-fc, fc):
        hx, hy = _bowly_arm(arms, side * fc, fc, sw, t, s["arm_phase"])
        hands[side] = (Q(62 * side * fc, -150), Q(hx, hy))
    rope_front = None
    if s.get("rope"):                          # skipping rope: a loop from hand to hand, over his head (phase 0)
        th = s["arm_phase"]                    # or under his feet (phase pi); behind him on the way down
        hb, hf = hands[-fc][1], hands[fc][1]
        apex = Q(8, -150 - 185 * math.cos(th))
        mid = ((hb[0] + hf[0]) / 2, (hb[1] + hf[1]) / 2)
        ctrl = (2 * apex[0] - mid[0], 2 * apex[1] - mid[1])
        rope_pts = [((1 - u) ** 2 * hb[0] + 2 * (1 - u) * u * ctrl[0] + u * u * hf[0],
                     (1 - u) ** 2 * hb[1] + 2 * (1 - u) * u * ctrl[1] + u * u * hf[1])
                    for u in [i / 16 for i in range(17)]]
        if math.sin(th) < 0:
            p.line(rope_pts, w=5, fill=(196, 60, 60))
        else:
            rope_front = rope_pts
    sh, hd = hands[-fc]
    p.line([sh, hd], w=20, fill=c["legs"])
    _hand(p, hd, s, c)
    a, b = Q(-72, -205), Q(72, -45)
    p.ell((min(a[0], b[0]), a[1], max(a[0], b[0]), b[1]), c["coat"])
    nb = s.get("buttons", 3)                      # 3 = all on; 2 = the middle one gone; 1 = only the top one left
    for by in ((-160, -120, -85) if nb >= 3 else (-160, -85) if nb == 2 else (-160,) if nb == 1 else ()):
        bx, byy = Q(6, by)
        p.ell((bx - 5, byy - 5, bx + 5, byy + 5), c["button"], w=2)
    # ---- head
    hx, hy = Q(0, -262)
    r = 62 * (abs(sx) + sy) / 2                # abs: a pirouette squeezes sx through 0 to -1
    p.ell((hx - r, hy - r, hx + r, hy + r), c["skin"])
    e = dict(face)
    e["lx"] = e.get("lx", 0) * fc
    draw_face(p, hx, hy - 6, 1.0, e, (0, "A"), c["skin"], blink=0 if s["spiral"] else blink, gap=24,
              mouth_dy=32, mouth_w=0.8, spiral_t=t if s["spiral"] else None)
    p.poly([(hx - 26, hy + 14), (hx, hy + 8), (hx + 26, hy + 14), (hx + 18, hy + 22), (hx, hy + 17),
            (hx - 18, hy + 22)], c["stache"], w=3)
    if s.get("soot", 0) > 0.05:                # coal dust: smudges on his face and coat
        k = s["soot"]
        for dx, dy, rr in ((-30, 10, 14), (24, 22, 11), (-6, -26, 9), (34, -14, 8)):
            p.ell((hx + dx - rr * k, hy + dy - rr * k * 0.8, hx + dx + rr * k, hy + dy + rr * k * 0.8),
                  (70, 66, 72), w=0)
        for dx, dy, rr in ((-30, -150, 20), (26, -100, 16), (-10, -70, 14)):
            cx_, cy_ = Q(dx, dy)
            p.ell((cx_ - rr * k, cy_ - rr * k * 0.8, cx_ + rr * k, cy_ + rr * k * 0.8), (96, 60, 52), w=0)
    if s.get("headband"):                      # red sweatband (wraps round: its ends just past the head's edge)
        p.line([(hx - r * 0.96, hy - 30), (hx + r * 0.96, hy - 30)], w=16, fill=(222, 58, 58))
        p.line([(hx - r * 0.92, hy - 30), (hx + r * 0.92, hy - 30)], w=3, fill=(250, 236, 236))
    if s["hat"] == "on":
        hb = hy - r + 18 - s["hat_lift"]
        _hat(p, hx, hb, c)
    elif s["hat"] == "cosy":                   # a knitted tea cosy (E6's ending: Pidge's nest has his bowler)
        _cosy(p, hx, hy - r * 0.72 - s["hat_lift"])
    # ---- newspaper (etc.) tucked under the arm: between the coat and the front arm
    if s.get("tuck"):
        tx, ty = Q(26, -132)
        PROPS[s["tuck"]](p, tx, ty, fc, t)
    # ---- front arm + prop in hand
    sh, hd = hands[fc]
    p.line([sh, hd], w=20, fill=c["legs"])
    if s["prop"] == "rod":                     # fishing rod: pole forward-up, line to (line_x, line_y)
        tip = (hd[0] + 150 * fc, hd[1] - 120)
        p.line([hd, tip], w=7, fill=(110, 75, 50))
        p.ell((hd[0] - 10 + 14 * fc, hd[1] - 10, hd[0] + 10 + 14 * fc, hd[1] + 10), (60, 64, 74), w=2)   # reel
        if s["line"]:
            tip = p._r(*tip)                   # line hangs in the scene: drawn unrotated from the real tip
            saved = p.rotations_off()
            mid = ((tip[0] + s["line_x"]) / 2, max(tip[1], s["line_y"]) + 40)
            pts = [(tip[0] + (s["line_x"] - tip[0]) * k + 0, (1 - k) ** 2 * tip[1] + 2 * (1 - k) * k * mid[1]
                    + k * k * s["line_y"]) for k in [i / 12 for i in range(13)]]
            p.line(pts, w=3, fill=(70, 70, 92))
            p.rotations_on(saved)
    elif s["prop"]:
        PROPS[s["prop"]](p, hd[0], hd[1], fc, t)
    _hand(p, hd, s, c)
    if rope_front:
        p.line(rope_front, w=5, fill=(196, 60, 60))
    if s["arms"] == "watch":                   # the wristwatch he keeps checking
        wx, wy = hd[0] - 12 * fc, hd[1] + 14
        p.ell((wx - 12, wy - 12, wx + 12, wy + 12), (60, 50, 40), w=0)
        p.ell((wx - 8, wy - 8, wx + 8, wy + 8), (250, 248, 236), w=0)
    if s["idea"]:                              # cartoon lightbulb: the "I've got a plan!" moment
        bx_, by_ = hx + 20, hy - 150
        for k in range(8):
            ang = k * math.pi / 4
            p.line([(bx_ + 34 * math.cos(ang), by_ + 34 * math.sin(ang)),
                    (bx_ + 48 * math.cos(ang), by_ + 48 * math.sin(ang))], w=5, fill=(255, 214, 64))
        p.ell((bx_ - 22, by_ - 26, bx_ + 22, by_ + 18), (255, 226, 90), w=0)
        p.rect((bx_ - 11, by_ + 14, bx_ + 11, by_ + 30), (150, 156, 170), r=3, w=0)
    if s["stars"]:
        for k in range(3):
            ang = t * 5 + k * 2 * math.pi / 3
            star(p, hx + 78 * math.cos(ang), hy - 82 + 16 * math.sin(ang), 13)
    p.rotate(0, 0, 0)
    if s["hat"] == "off":                       # a flying / dropped hat lives in the scene, not on the head
        _hat(p, s["hat_x"], s["hat_y"], c)


def _hat(p, cx, base, c):
    p.ell((cx - 62, base - 6, cx + 62, base + 12), c["hat"], w=4)
    p.ell((cx - 44, base - 52, cx + 44, base + 10), c["hat"], w=4)
    p.rect((cx - 44, base - 10, cx + 44, base), c["band"], r=2, w=0)


def _cosy(p, hx, top):
    """The tea cosy he wears as a hat: red with white knitted stripes, a rolled rim and a pom-pom."""
    red, white = (214, 62, 72), (250, 240, 230)
    p.ell((hx - 66, top - 62, hx + 66, top + 40), red, w=0)
    p.rect((hx - 66, top - 10, hx + 66, top + 16), red, r=0, w=0)
    for k in range(3):
        yy = top - 42 + 20 * k
        p.line([(hx - 58 + 6 * abs(k - 1), yy), (hx + 58 - 6 * abs(k - 1), yy)], w=6, fill=white)
    p.rect((hx - 68, top + 10, hx + 68, top + 20), white, r=4, w=0)
    p.ell((hx - 14, top - 84, hx + 14, top - 56), white, w=0)


# ------------------------------------------------------------------ PIDGE (pigeon nemesis)
PIDGE_COLORS = dict(body=(150, 160, 178), belly=(196, 202, 214), wing=(120, 130, 150), neck=(118, 150, 132),
                    head=(132, 140, 160), beak=(70, 72, 84), cere=(235, 235, 240), leg=(232, 120, 128),
                    tail=(96, 104, 122))
PIDGE_DEFAULT = dict(x=1500.0, y=230.0, facing=-1, flap=0.0, fly=0, peck=0.0, laugh=0, carry="", shadow=0,
                     visible=1, sx=1.0, sy=1.0, hat=0,    # hat=1: wearing Bowly's bowler (E6 "Hat Thief")
                     robin=0)                             # robin=1: a red breast (painted, E8) - a Christmas-card robin


def draw_pidge(p, s, face, t, blink=0.0):
    if not s["visible"]:
        return
    c = PIDGE_COLORS
    x, y, fc = s["x"], s["y"], (1 if s["facing"] >= 0 else -1)
    k = 0.9
    laugh = s["laugh"]
    lb = abs(math.sin(t * 14)) if laugh else 0.0         # laughing rhythm (~4.5 'heh's a second)
    bob = -8 * lb
    peck = s["peck"]
    if laugh:                                             # rocks back with laughter
        p.rotate(x, y, -fc * (12 + 8 * lb))

    def Q(dx, dy):
        return x + dx * k * fc * s["sx"], y + (dy + bob) * k * s["sy"]

    if s["fly"]:                               # wings beat: flap 0..1 drives the angle
        a = math.sin(t * 22) if s["fly"] else 0
        for side in (1, -1):
            tip = Q(-10 + 15 * side, -60 - 55 * a)
            p.poly([Q(-20, -34), Q(18, -34), tip], c["wing"], w=0)
    else:
        for lx_ in (-8, 8):                    # legs (perched / walking)
            p.line([Q(lx_, -20), Q(lx_ + 2, 0)], w=4, fill=c["leg"])
    p.poly([Q(-40, -34), Q(-72, -26), Q(-68, -42)], c["tail"], w=0)
    p.ell((Q(-46, -58)[0] if fc > 0 else Q(34, -58)[0], Q(0, -58)[1],
           Q(34, -12)[0] if fc > 0 else Q(-46, -12)[0], Q(0, -12)[1]), c["body"], w=0)
    bl, br = Q(-20, -36), Q(22, -14)
    p.ell((min(bl[0], br[0]), bl[1], max(bl[0], br[0]), br[1]), (226, 92, 58) if s.get("robin") else c["belly"], w=0)
    if not s["fly"]:
        wl, wr = Q(-36, -50), Q(10, -26)
        p.ell((min(wl[0], wr[0]), wl[1], max(wl[0], wr[0]), wr[1]), c["wing"], w=0)
    hx, hy = Q(22, -76) if laugh else Q(30 + 14 * peck, -66 + 34 * peck)   # laughing: head thrown back
    nk = Q(22, -50)
    p.line([nk, (hx, hy + 6)], w=16, fill=c["neck"])
    p.ell((hx - 17, hy - 17, hx + 17, hy + 17), c["head"], w=0)
    tip = (hx + 26 * fc, hy + 4)
    if laugh:                                             # beak wide open
        op = 4 + 6 * lb
        p.poly([(hx + 10 * fc, hy - 2), (hx + 25 * fc, hy - 10 - op), (hx + 21 * fc, hy + 8 + op),
                (hx + 10 * fc, hy + 6)], (150, 40, 50), w=0)
        p.poly([(hx + 10 * fc, hy - 4), (hx + 27 * fc, hy - 12 - op), (hx + 13 * fc, hy + 1)], c["beak"], w=0)
        p.poly([(hx + 10 * fc, hy + 4), (hx + 23 * fc, hy + 10 + op), (hx + 12 * fc, hy + 9)], c["beak"], w=0)
    else:
        p.poly([(hx + 12 * fc, hy - 3), tip, (hx + 12 * fc, hy + 7)], c["beak"], w=0)
    p.ell((hx + 8 * fc - 4, hy - 7, hx + 8 * fc + 4, hy - 1), c["cere"], w=0)
    e = dict(face)
    lid = max(e.get("lid_l", 0.1), blink)
    ex, ey = hx + 3 * fc, hy - 4
    if laugh:                                             # eyes squeezed shut: ^
        p.line([(ex - 7, ey + 2), (ex, ey - 5), (ex + 7, ey + 2)], w=3, fill=T.INK)
    else:
        p.ell((ex - 6, ey - 6, ex + 6, ey + 6), (255, 140, 60), w=0)      # orange pigeon eye
        p.ell((ex - 3 + 1.5 * fc, ey - 3, ex + 3 + 1.5 * fc, ey + 3), T.INK, w=0)
        if lid > 0.4:
            p.chord((ex - 7, ey - 7, ex + 7, ey + 7), 180, 360, c["head"], w=0)
    if s.get("hat"):                                      # his bowler, sitting on Pidge's head (laughs and pecks too)
        _hat(p, hx, hy - 11, BOWLY_COLORS)
    if s["carry"]:
        PROPS[s["carry"]](p, tip[0] + 6 * fc, tip[1] + 4, fc, t)
    if laugh:
        p.rotate(0, 0, 0)


# ------------------------------------------------------------------ BISCUIT (the neighbour's sausage dog)
BISCUIT_COLORS = dict(body=(168, 98, 52), belly=(214, 158, 108), leg=(126, 70, 36), ear=(118, 62, 30),
                      collar=(214, 48, 52), tag=(250, 200, 70))
BISCUIT_DEFAULT = dict(x=0.0, y=700.0, facing=-1, length=210.0, shown=9999.0, run=0.0, wag=0, lift=0.0, carry="",
                       visible=1, sniff=0.0, hot=0, sx=1.0, sy=1.0, carry2="", carry3="",
                       redtail=0)                         # redtail=1: dipped in red paint (E8)


def draw_biscuit(p, s, face, t, blink=0.0):
    """A very long, very low dachshund. (x, y) = the front of his chest on the ground; length = chest to tail.
    shown < length: only that much of him has come out (from under the fence) - the rest is still coming."""
    if not s["visible"]:
        return
    c = BISCUIT_COLORS
    x, y, fc = s["x"], s["y"], (1 if s["facing"] >= 0 else -1)
    L = s["length"]
    vis = min(L, s["shown"])
    lift, run = s["lift"], s["run"]
    bob = -abs(math.sin(run)) * 3 if run else 0.0

    def Q(dx, dy):
        return x + dx * fc * s["sx"], y + (dy - lift + bob) * s["sy"]

    def box(x0, y0, x1, y1):
        a, b = Q(x0, y0), Q(x1, y1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    full = vis >= L - 1
    if full:                                                          # tail (wags when he's happy)
        ang = 0.5 * math.sin(t * 18) if s["wag"] else 0.15
        tx, ty = Q(-L - 30 * math.cos(ang), -64 - 30 * math.sin(ang + 0.6))
        root = Q(-L + 6, -54)
        p.line([root, (tx, ty)], w=7, fill=c["body"])
        if s.get("redtail"):                                          # (the end half: dipped in red paint)
            mid = ((root[0] + tx) / 2, (root[1] + ty) / 2)
            p.line([mid, (tx, ty)], w=8, fill=(214, 40, 44))
    legs = [-16, -36] + ([-L + 30, -L + 10] if full else [])
    for k, lx in enumerate(legs):                                     # four little legs, scurrying
        sw = 6 * math.sin(run * 1.0 + k * 1.7) if run else 0.0
        p.rect(box(lx - 6 + sw, -30, lx + 6 + sw, 0), c["leg"], r=4, w=0)
    p.rect(box(-vis, -66, 0, -22), c["body"], r=22, w=0)              # the long, long body
    if vis > 40:
        p.rect(box(-vis + 18, -36, -10, -22), c["belly"], r=8, w=0)
    hy = -74 + 18 * s["sniff"]
    p.ell(box(-12, hy - 24, 44, hy + 22), c["body"], w=0)            # head
    sn = (44, hy + 8)
    p.ell(box(sn[0] - 26, sn[1] - 13, sn[0] + 22, sn[1] + 13), c["body"], w=0)   # long snout
    nx, ny = Q(sn[0] + 20, sn[1] - 3)
    p.ell((nx - 6, ny - 6, nx + 6, ny + 6), (34, 26, 24), w=0)       # nose
    ex, ey = Q(22, hy - 6)
    if s["hot"]:                                                      # chilli! eyes streaming, steam from his ears
        p.line([(ex - 6, ey - 2), (ex, ey + 3), (ex + 6, ey - 2)], w=3, fill=(30, 24, 24))
        for k in range(3):
            u = (t * 2.2 + k / 3) % 1.0
            sx_, sy_ = Q(0 - 6 * k, hy - 30 - 40 * u)
            p.ell((sx_ - 7 - 6 * u, sy_ - 7 - 6 * u, sx_ + 7 + 6 * u, sy_ + 7 + 6 * u), (246, 246, 250), w=0)
    elif s["wag"]:
        p.line([(ex - 6, ey + 1), (ex, ey - 4), (ex + 6, ey + 1)], w=3, fill=(30, 24, 24))   # happy squint
    else:
        p.ell((ex - 5, ey - 5, ex + 5, ey + 5), (30, 24, 24), w=0)
        p.ell((ex - 1 + 1.5 * fc, ey - 3, ex + 2 + 1.5 * fc, ey), (255, 255, 255), w=0)
    flap = 4 * math.sin(run * 1.0) if run else 0.0
    p.ell(box(-8 + flap, hy - 10, 12 + flap, hy + 30), c["ear"], w=0)  # floppy ear
    p.line([Q(-4, hy + 12), Q(6, -40)], w=8, fill=c["collar"])       # red collar + tag
    gx, gy = Q(8, -36)
    p.ell((gx - 5, gy - 5, gx + 5, gy + 5), c["tag"], w=0)
    mx, my = Q(sn[0] + 14, sn[1] + 8)
    for i, k in enumerate(("carry", "carry2", "carry3")):             # whatever he's run off with
        if s.get(k):
            PROPS[s[k]](p, mx - 10 * i * fc, my + 2 * i, fc, t)


# ------------------------------------------------------------------ hand / beak props
def _newspaper(p, x, y, fc, t):
    """A folded morning paper, big enough to read NEWS on it."""
    p.rect((x - 46, y - 17, x + 46, y + 17), (246, 244, 236), r=4, w=3)
    p.text((x - 18, y - 4), "NEWS", 16, (34, 34, 44), stroke=0)
    for yy in (-9, -2, 5):
        p.line([(x + 12, y + yy), (x + 38, y + yy)], w=3, fill=(160, 160, 170))
    p.line([(x - 38, y + 10), (x + 38, y + 10)], w=3, fill=(160, 160, 170))


def _mug(p, x, y, fc, t):
    p.rect((x - 16, y - 34, x + 16, y + 6), (250, 250, 245), r=6, w=3)
    p.ell((x + 12 * fc - 8, y - 26, x + 12 * fc + 10, y - 6), None, w=4)
    for k in range(2):                          # steam
        yy = y - 44 - 10 * ((t * 1.5 + k * 0.5) % 1.0)
        p.line([(x - 6 + 12 * k, yy), (x - 2 + 12 * k, yy - 10)], w=3, fill=(255, 255, 255))


def _mug_frozen(p, x, y, fc, t):
    """The same mug after a long morning outside: no steam, a disc of ice on top, a small icicle."""
    p.rect((x - 16, y - 34, x + 16, y + 6), (250, 250, 245), r=6, w=3)
    p.ell((x + 12 * fc - 8, y - 26, x + 12 * fc + 10, y - 6), None, w=4)
    p.ell((x - 15, y - 40, x + 15, y - 28), (200, 232, 250), w=0)
    p.poly([(x - 12 * fc - 3, y - 32), (x - 12 * fc + 3, y - 32), (x - 12 * fc, y - 18)], (200, 232, 250), w=0)


def _saltbag(p, x, y, fc, t):
    p.rect((x - 30, y - 62, x + 30, y + 14), (226, 206, 168), r=14, w=3)
    p.rect((x - 22, y - 36, x + 22, y - 12), (70, 120, 200), r=4, w=0)
    p.text((x, y - 24), "SALT", 13, (255, 255, 255), stroke=0)


def _hat_prop(p, x, y, fc, t):
    _hat(p, x, y + 10, BOWLY_COLORS)


def _tray(p, x, y, fc, t):
    """A big silver tea tray (held flat; later a sledge)."""
    p.rect((x - 70, y - 10, x + 70, y + 9), (118, 126, 148), r=8, w=3)
    p.rect((x - 60, y - 7, x + 60, y + 3), (220, 226, 238), r=5, w=0)


def _snowball(p, x, y, fc, t):
    p.ell((x - 15, y - 15, x + 15, y + 15), (250, 252, 255), w=3)


def _magnet(p, x, y, fc, t):
    """A giant red horseshoe magnet held in front of him, prongs pointing forward."""
    red, tip = (222, 52, 52), (212, 216, 226)
    p.rect((x - 16 * fc - 14, y - 44, x - 16 * fc + 14, y + 44), red, r=14, w=3)          # the bend
    for yy in (-44, 18):                                                                   # the two prongs
        a, b = sorted((x - 16 * fc, x + 82 * fc))
        p.rect((a, y + yy, b, y + yy + 26), red, r=4, w=3)
        a, b = sorted((x + 62 * fc, x + 88 * fc))
        p.rect((a, y + yy, b, y + yy + 26), tip, r=3, w=3)


def _bread(p, x, y, fc, t):
    p.rect((x - 18, y - 20, x + 18, y + 16), (214, 160, 90), r=10, w=3)        # crust
    p.rect((x - 13, y - 15, x + 13, y + 11), (248, 222, 170), r=7, w=0)


def _kettle(p, x, y, fc, t, steam=True):
    """A steaming kettle of hot water, held by its handle (steam=False: gone cold / frozen)."""
    p.line([(x + 22 * fc, y + 4), (x + 50 * fc, y - 16)], w=10, fill=(120, 140, 172))   # spout
    p.rect((x - 28, y - 4, x + 28, y + 44), (150, 170, 200), r=20, w=3)                 # body
    p.line([(x - 16, y - 2), (x - 10, y - 16), (x + 10, y - 16), (x + 16, y - 2)], w=6, fill=(60, 64, 74))
    for k in range(2 if steam else 0):                                                  # steam from the spout
        u = (t * 1.4 + k * 0.5) % 1.0
        p.ell((x + 50 * fc - 6 + 10 * u * fc, y - 26 - 30 * u - 6, x + 50 * fc + 6 + 10 * u * fc,
               y - 26 - 30 * u + 6), (245, 247, 250), w=0)


def _shovel(kind):
    """Snow shovel in the front hand. kind: carry (upright) | dig (blade on the ground in front) | toss (swung up
    over his shoulder); add '_snow' for a load of snow on the blade."""
    snow = kind.endswith("_snow")
    kind = kind.replace("_snow", "")

    def draw(p, x, y, fc, t):
        wood, blade = (150, 104, 62), (204, 60, 52)
        if kind == "carry":
            p.line([(x, y - 70), (x, y + 112)], w=8, fill=wood)
            p.poly([(x - 22, y + 110), (x + 22, y + 110), (x + 26, y + 150), (x - 26, y + 150)], blade, w=0)
            bx, by = x, y + 130
        elif kind == "dig":
            p.line([(x - 85 * fc, y - 75), (x + 66 * fc, y + 80)], w=8, fill=wood)
            p.poly([(x + 52 * fc, y + 70), (x + 104 * fc, y + 88), (x + 96 * fc, y + 112), (x + 44 * fc, y + 96)],
                   blade, w=0)
            bx, by = x + 76 * fc, y + 84
        else:
            p.line([(x + 40 * fc, y + 46), (x - 62 * fc, y - 46)], w=8, fill=wood)
            p.poly([(x - 56 * fc, y - 40), (x - 96 * fc, y - 80), (x - 76 * fc, y - 98), (x - 38 * fc, y - 58)],
                   blade, w=0)
            bx, by = x - 72 * fc, y - 76
        if snow:
            p.ell((bx - 30, by - 22, bx + 30, by + 8), (250, 252, 255), w=0)
    return draw


def _briefcase(p, x, y, fc, t):
    p.rect((x - 8, y - 4, x + 8, y + 6), (90, 56, 36), r=3, w=0)                           # handle
    p.rect((x - 30, y + 4, x + 30, y + 42), (124, 78, 50), r=6, w=3)
    p.rect((x - 4, y + 14, x + 4, y + 22), (230, 190, 80), r=2, w=0)                         # clasp


def _broom(p, x, y, fc, t):
    p.line([(x - 60 * fc, y - 70), (x + 58 * fc, y + 58)], w=7, fill=(150, 104, 62))
    p.poly([(x + 48 * fc, y + 46), (x + 70 * fc, y + 50), (x + 92 * fc, y + 74), (x + 52 * fc, y + 74)],
           (214, 172, 84), w=0)


def _hose(p, x, y, fc, t):
    """Vacuum-cleaner wand and nozzle (the hose to the canister is drawn by the scene)."""
    p.line([(x, y), (x + 72 * fc, y + 96)], w=9, fill=(160, 164, 176))
    p.rect((x + 50 * fc - 18, y + 96, x + 50 * fc + 46, y + 108) if fc > 0 else
           (x - 50 - 46, y + 96, x - 50 + 18, y + 108), (60, 64, 74), r=4, w=0)


def _umbrella(flipped=False):
    """A big red-and-white umbrella held up high (flipped=True: blown inside out)."""
    def draw(p, x, y, fc, t):
        p.line([(x, y + 10), (x, y - 120)], w=5, fill=(60, 50, 44))
        if flipped:
            p.poly([(x, y - 120), (x - 96, y - 230), (x - 40, y - 190), (x, y - 240), (x + 40, y - 190),
                    (x + 96, y - 230)], (222, 64, 56), w=0)
        else:
            p.chord((x - 110, y - 200, x + 110, y - 40), 180, 360, (222, 64, 56), w=0)
            p.poly([(x - 36, y - 120), (x, y - 196), (x + 36, y - 120)], (250, 248, 240), w=0)
        p.line([(x, y + 10), (x - 10 * fc, y + 22)], w=5, fill=(60, 50, 44))
    return draw


def _hairdryer(p, x, y, fc, t):
    """A pink hairdryer pointing the way he faces."""
    p.rect((x - 10, y - 4, x + 12, y + 34), (226, 96, 160), r=5, w=0)                      # handle
    a, b = sorted((x - 26 * fc, x + 36 * fc))
    p.rect((a, y - 26, b, y + 2), (240, 120, 180), r=12, w=0)                              # body
    n0, n1 = sorted((x + 36 * fc, x + 58 * fc))
    p.rect((n0, y - 22, n1, y - 2), (90, 90, 100), r=4, w=0)                               # nozzle


def _carrot(p, x, y, fc, t):
    """A carrot (a snowman's nose), held by its leafy end."""
    p.poly([(x - 4 * fc, y - 8), (x + 46 * fc, y), (x - 4 * fc, y + 8)], (240, 130, 40), w=0)
    p.poly([(x - 4 * fc, y - 2), (x - 18 * fc, y - 14), (x - 12 * fc, y)], (80, 160, 70), w=0)
    p.poly([(x - 4 * fc, y + 2), (x - 18 * fc, y + 12), (x - 12 * fc, y)], (80, 160, 70), w=0)


def _carrot_part(length):
    """A carrot with bites taken out of it (pecked by a pigeon)."""
    def draw(p, x, y, fc, t):
        p.poly([(x - 4 * fc, y - 8), (x + length * fc, y - 2), (x + length * fc, y + 2), (x - 4 * fc, y + 8)],
               (240, 130, 40), w=0)
        p.poly([(x - 4 * fc, y - 2), (x - 18 * fc, y - 14), (x - 12 * fc, y)], (80, 160, 70), w=0)
    return draw


def _chilli(p, x, y, fc, t):
    """A red chilli pepper (a very bad thing to steal)."""
    p.poly([(x - 2 * fc, y - 7), (x + 26 * fc, y - 6), (x + 44 * fc, y + 6), (x + 22 * fc, y + 4),
            (x - 2 * fc, y + 6)], (210, 30, 36), w=0)
    a, b = sorted((x - 10 * fc, x - 2 * fc))
    p.rect((a, y - 4, b, y + 4), (70, 150, 60), r=2, w=0)


def _scarf(p, x, y, fc, t):
    """A striped scarf, dangling from his hand."""
    for k in range(6):
        p.rect((x - 11, y + 4 + k * 15, x + 11, y + 19 + k * 15), (214, 48, 52) if k % 2 else (250, 246, 236),
               r=3, w=0)


def _peel(p, x, y, fc, t):
    """A banana peel (carried in a beak, or lying about): three floppy yellow flaps."""
    for a in (-60, 0, 60):
        ang = math.radians(90 + a)
        tx, ty = x + 26 * math.cos(ang) * fc, y + 18 * math.sin(ang)
        p.poly([(x - 6, y - 4), (tx - 6 * math.sin(ang), ty), (tx + 6 * math.sin(ang), ty + 2), (x + 6, y - 4)],
               (250, 214, 60), w=0)
        p.ell((tx - 3, ty - 2, tx + 3, ty + 4), (110, 84, 40), w=0)
    p.ell((x - 9, y - 10, x + 9, y + 4), (238, 196, 52), w=0)
    p.rect((x - 3, y - 18, x + 3, y - 8), (110, 84, 40), r=2, w=0)


def _cake(p, x, y, fc, t):
    """A tall cream cake on a plate, held out in front with both hands."""
    p.ell((x - 62, y - 6, x + 62, y + 8), (250, 250, 250), w=0)                         # the plate
    for (hw, y0, y1, col) in ((50, -44, -2, (250, 214, 226)), (37, -80, -44, (255, 240, 214)),
                              (25, -108, -80, (250, 214, 226))):
        p.rect((x - hw, y + y0, x + hw, y + y1), col, r=6, w=0)
        p.rect((x - hw, y + y0 - 4, x + hw, y + y0 + 6), (255, 252, 246), r=5, w=0)      # cream
    p.ell((x - 8, y - 126, x + 8, y - 110), (214, 40, 52), w=0)                          # the cherry
    p.line([(x + 1, y - 124), (x + 7, y - 136)], w=2, fill=(70, 120, 50))


def _key(p, x, y, fc, t):
    p.ell((x - 8, y - 8, x + 8, y + 8), (230, 190, 70), w=0)
    p.ell((x - 3, y - 3, x + 3, y + 3), (246, 226, 170), w=0)
    p.rect((x + 6 * fc - (0 if fc > 0 else 22), y - 2, x + 6 * fc + (22 if fc > 0 else 0), y + 3), (230, 190, 70),
           r=1, w=0)


def _magnifier(p, x, y, fc, t):
    p.line([(x, y), (x + 26 * fc, y - 26)], w=7, fill=(90, 60, 40))
    p.ell((x + 26 * fc - 20, y - 46 - 20 + 20, x + 26 * fc + 20, y - 46 + 20 + 20), (60, 64, 74), w=0)
    p.ell((x + 26 * fc - 15, y - 41 - 15 + 15, x + 26 * fc + 15, y - 41 + 15 + 15), (200, 228, 246), w=0)


def _cushions(n):
    def draw(p, x, y, fc, t):
        for k in range(n):                                                                 # a stack, held flat
            c = ((150, 92, 180), (240, 150, 60), (70, 160, 150))[k % 3]
            p.rect((x - 40, y - 16 - 16 * k, x + 40, y - 16 * k), c, r=8, w=3)
    return draw


PROPS = {"newspaper": _newspaper, "mug": _mug, "mug_frozen": _mug_frozen, "saltbag": _saltbag, "hat": _hat_prop,
         "tray": _tray, "snowball": _snowball, "magnet": _magnet, "bread": _bread, "kettle": _kettle,
         "shovel": _shovel("carry"), "shovel_dig": _shovel("dig"), "shovel_dig_snow": _shovel("dig_snow"),
         "shovel_toss": _shovel("toss"), "shovel_toss_snow": _shovel("toss_snow"),
         "briefcase": _briefcase, "broom": _broom, "hose": _hose,
         "umbrella": _umbrella(), "umbrella_flip": _umbrella(True), "hairdryer": _hairdryer,
         "carrot": _carrot, "chilli": _chilli, "scarf": _scarf,
         "carrot_half": _carrot_part(24), "carrot_stub": _carrot_part(8),
         "peel": _peel, "cake": _cake, "key": _key, "magnifier": _magnifier,
         "kettle_cold": lambda p, x, y, fc, t: _kettle(p, x, y, fc, t, steam=False),
         "cushions3": _cushions(3), "cushions2": _cushions(2), "cushions1": _cushions(1)}
