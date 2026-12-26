"""Chuckle Street - MR. BOWLY  S01E10  "Bowly's Birthday"  (the season finale)
Two days after Moving Day. He tears the page off his calendar: 28 DECEMBER - MY BIRTHDAY! A party hat (the elastic
snaps on his chin). The post: no cards - one leaflet (SOFA SALE: BUY ONE GET ONE FREE). Pidge turns her back on him;
Biscuit runs straight past his open arms; over his head (he never looks up) the two of them carry bunting and a
balloon away. Nobody remembered.
So: a party for one. Balloons from the drawer - one rockets round the room (PFFFRRRT), one floats to the ceiling (out
of reach), one goes BANG (soot). A cake: the cupcake in his coat pocket (squashed flat, puffed back up), a candle, a
match (out), a match (lit). He sits on his taped-up sofa and plays himself "Happy Birthday". A draught blows the
candle out. Meanwhile, outside: Biscuit carrying a cake on his back, Pidge lifted off her feet by three balloons.
Then: CLICK - the lights go out. Just his eyes. The door opens on the hall light: three shapes slip in. More eyes in
the dark... CLICK: SURPRISE! Bunting, balloons, a banner, blowers, Biscuit's cake. Trick candles (they relight, and
relight - the third puff blows the cream over everybody). Presents: Biscuit's bone (he gives it back). Pidge and the
chick (flying now) fly in with THE BOWLER - from the nest, since Hat Thief. Off comes the tea cosy, on goes the
bowler; the tea cosy goes to the chick. A hug. He tips his bowler to us - and the chick tips its tea cosy back.
Attention to detail (owner's rule): every prop comes from somewhere we saw (the party hat, the cupcake and the
matches from his pockets, the balloons, the candle and the matches from the drawer, the cake on Biscuit's back), the
doors really open and shut, nothing disappears (the limp balloon stays on the floor, the ceiling balloon stays up,
the leaflet goes in his pocket), and Moving Day's sofa is still taped together (with a lot more tape).
    python s01e10_bowlys_birthday.py              full render -> out/s01e10/S01E10_Bowlys_Birthday.mp4
    python s01e10_bowlys_birthday.py --beats      beat sheet
    python s01e10_bowlys_birthday.py --camera     framing check
    python s01e10_bowlys_birthday.py --stills 9,42.5 [--sheet]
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
OUT = ROOT / "out" / "s01e10"
NAME = "S01E10_Bowlys_Birthday"

BASE = S.BASE
HOME_DOOR = S.Door(*S.HOME_DOOR_TALL, label="1")           # his front door: x 232-328
LIVING_DOOR = S.Door(*S.LIVING["door"], wall=S.WALL)       # the living room door: x 60-156
LAMP_X, PERCH_Y = float(S.LAMP_X), float(S.PERCH_Y)
FX = 1236.0                                                # Biscuit's way under the fence
SEAT_Y = float(S.LIVING["seat_y"])
SEAT_LOW = SEAT_Y + 52.0                                   # (the new sofa has had no legs since Moving Day)
TABLE_HOME = 1070.0                                        # the side table (with its drawer), where Moving Day left it
TABLE_TOP = float(BASE - 120)
WX0, WY0, WX1, WY1 = S.LIVING["window"]
SILL_IN = (WX1 - 60.0, WY1 - 6.0)                          # Pidge, on the living room window sill (outside)
CHICK_IN = (WX1 - 104.0, WY1 - 4.0)
CHICK_LAMP = (LAMP_X + 30.0, PERCH_Y)
CHAISE_X, LONG_X, JOIN_X = 245.0, 560.0, 320.0             # Moving Day's corner sofa, taped back together: 170-800
CAL_X, CAL_Y = 470.0, 380.0                                # the calendar on the wall
SHADE = (966.0, 380.0)                                     # the top of the standard lamp's shade (a perch, indoors)
TV_TOP = (1400.0, 376.0)                                   # the top of the TV: Pidge's seat at the party (well clear of
                                                           #  his head - he stands by the lamp, at the cake)
BAKERY_DOOR = S.Door(*S.HS["bakery_door"], color=(126, 72, 58), wall=(236, 172, 182), window=True)   # the high street
PEEL1, PEEL2 = 640.0, 780.0                                # two banana peels on the pavement (The Peel, remember)
CAM_X = 1340.0                                             # the camera, on top of the TV stand (the photo)
GROUP_X = 915.0                                            # where he stands for the photo (Biscuit just left of him)
SWITCH = (190.0, 470.0)                                    # the light switch, by the living room door
MAT_X = (S.MAT_X0 + S.MAT_X1) / 2.0                        # the doormat (286)
GAP = 112.0
NEW_COL = (76, 150, 112)
RED = (210, 38, 42)
WOOD = (140, 98, 62)
SNOWY = (247, 249, 253)
NIGHT = (14, 18, 40)
BALLOON_COLS = [(232, 70, 80), (70, 140, 230), (250, 200, 60), (120, 200, 120), (200, 110, 220)]


def F(face, **kw):
    return dict(face, **kw)


def later(actor, t):
    return actor.at(max(actor.t, t))


def smooth01(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ the sofa (Moving Day's, taped together)
def sofa_piece(p, kind, x):
    """The two halves of the corner sofa, legless (they sit 52 lower): 'chaise' (150 wide, no back) or 'long' (480)."""
    col, k = NEW_COL, 1.0
    dark = tuple(int(v * 0.86) for v in col)
    side = tuple(int(v * 0.74) for v in col)
    yb = BASE + 52.0
    if kind == "chaise":
        x0, x1 = x - 75.0, x + 75.0
        p.rect((x0, yb - 128, x1, yb - 60), dark, r=14, w=0)
        p.rect((x0, yb - 140, x1, yb - 60), col, r=14, w=0)
        return
    x0, x1 = x - 240.0, x + 240.0
    p.rect((x0 + 4, yb - 260, x1 - 4, yb - 120), col, r=22, w=0)                        # back
    p.rect((x0, yb - 128, x1, yb - 60), dark, r=14, w=0)                                # seat
    for ax in (x0 - 6, x1 - 32):                                                        # arms
        p.rect((ax, yb - 168, ax + 38, yb - 60), side, r=14, w=0)
    for i in range(2):                                                                  # cushions
        cx = x0 + 480 * (i + 1) / 3
        p.rect((cx - 52, yb - 238, cx + 52, yb - 132), (238, 198, 90), r=16, w=0)


def tape_join(p):
    """Moving Day's join, taped up - and then a lot more tape."""
    yb = BASE + 52.0
    for k, jy in enumerate((136, 116, 96, 76)):
        p.rect((JOIN_X - 18, yb - jy, JOIN_X + 18, yb - jy + 12), (214, 212, 196), r=2, w=0)
    p.line([(JOIN_X - 30, yb - 140), (JOIN_X + 30, yb - 70)], w=10, fill=(214, 212, 196))
    p.line([(JOIN_X + 30, yb - 140), (JOIN_X - 30, yb - 70)], w=10, fill=(214, 212, 196))


# ------------------------------------------------------------------ small props
def _party_hat(p, x, y, fc, t):
    """A paper party hat (in his hand)."""
    p.poly([(x - 22, y + 10), (x + 22, y + 10), (x + 2, y - 60)], (70, 140, 230), w=0)
    for k in range(3):
        yy = y + 2 - 20 * k
        hw = 20 - 6.5 * k
        p.line([(x - hw, yy), (x + hw, yy)], w=4, fill=(250, 214, 80))
    p.ell((x - 7, y - 70, x + 9, y - 54), (250, 214, 80), w=0)


def _envelope(p, x, y, fc, t):
    p.rect((x - 22, y - 15, x + 22, y + 15), (250, 248, 236), r=2, w=0)
    p.line([(x - 22, y - 15), (x, y + 2), (x + 22, y - 15)], w=2, fill=(200, 196, 180))


def _balloon_flat(p, x, y, fc, t):
    p.ell((x - 6, y - 14, x + 6, y + 6), BALLOON_COLS[0], w=0)


def _cupcake(kind):
    def draw(p, x, y, fc, t):
        flat = kind == "flat"
        p.poly([(x - 18, y - 8), (x + 18, y - 8), (x + 13, y + 12), (x - 13, y + 12)], (230, 120, 150), w=0)
        if flat:
            p.ell((x - 24, y - 16, x + 24, y - 4), (250, 236, 240), w=0)                 # (squashed flat)
        else:
            p.ell((x - 20, y - 34, x + 20, y - 4), (250, 236, 240), w=0)
            p.ell((x - 5, y - 42, x + 5, y - 32), (214, 40, 52), w=0)                    # a cherry
        if kind in ("candle", "lit"):
            p.rect((x + 8, y - 66, x + 13, y - 30), (120, 170, 230), r=1, w=0)
            if kind == "lit":
                flame(p, x + 10.5, y - 70, t)
    return draw


def flame(p, x, y, t, k=1.0):
    w = 1 + 0.15 * math.sin(t * 31)
    p.ell((x - 6 * k * w, y - 16 * k, x + 6 * k * w, y + 2), (255, 190, 60), w=0)
    p.ell((x - 3 * k, y - 9 * k, x + 3 * k, y), (255, 244, 180), w=0)


def _match(lit):
    def draw(p, x, y, fc, t):
        p.line([(x, y), (x + 24 * fc, y - 12)], w=3, fill=(236, 214, 170))
        p.ell((x + 22 * fc - 4, y - 16, x + 22 * fc + 4, y - 8), (200, 60, 50), w=0)
        if lit:
            flame(p, x + 24 * fc, y - 16, t, 0.8)
    return draw


def _matchbox(p, x, y, fc, t):
    p.rect((x - 14, y - 9, x + 14, y + 9), (214, 60, 60), r=2, w=0)
    p.rect((x - 9, y - 4, x + 9, y + 4), (250, 230, 120), r=1, w=0)


def _bone(p, x, y, fc, t):
    p.rect((x - 22, y - 5, x + 22, y + 5), (250, 248, 236), r=3, w=0)
    for dx in (-24, 24):
        for dy in (-6, 6):
            p.ell((x + dx - 7, y + dy - 7, x + dx + 7, y + dy + 7), (250, 248, 236), w=0)


def _present(p, x, y, fc, t):
    p.rect((x - 20, y - 18, x + 20, y + 16), (90, 150, 230), r=3, w=0)
    p.rect((x - 4, y - 18, x + 4, y + 16), (250, 214, 80), r=0, w=0)
    p.ell((x - 12, y - 28, x, y - 16), (250, 214, 80), w=0)
    p.ell((x, y - 28, x + 12, y - 16), (250, 214, 80), w=0)


def _bunting_roll(p, x, y, fc, t):
    p.ell((x - 14, y - 10, x + 14, y + 10), (250, 236, 200), w=0)
    for k, c in enumerate(((214, 48, 52), (70, 140, 230), (250, 200, 60))):
        p.poly([(x - 10 + 8 * k, y + 6), (x - 2 + 8 * k, y + 6), (x - 6 + 8 * k, y + 18)], c, w=0)


def _blower(p, x, y, fc, t):
    p.rect((x - 2, y - 4, x + 12 * fc, y + 4), (250, 200, 60), r=2, w=0)
    p.ell((x + 10 * fc - 8, y - 9, x + 10 * fc + 8, y + 7), (66, 130, 200), w=0)


def _crumbs(p, x, y, fc, t):
    for dx, dy in ((-6, -2), (0, -6), (6, -1), (-2, 3), (5, 4)):
        p.ell((x + dx - 3, y + dy - 3, x + dx + 3, y + dy + 3), (214, 170, 110), w=0)


def _dog_biscuit(p, x, y, fc, t):
    p.rect((x - 12, y - 4, x + 12, y + 4), (200, 150, 90), r=3, w=0)
    for dx in (-12, 12):
        for dy in (-4, 4):
            p.ell((x + dx - 5, y + dy - 5, x + dx + 5, y + dy + 5), (200, 150, 90), w=0)


def _remote(p, x, y, fc, t):
    p.rect((x - 6, y - 18, x + 6, y + 18), (40, 40, 48), r=3, w=0)
    p.ell((x - 3, y - 13, x + 3, y - 7), (214, 48, 52), w=0)


def _candle_bag(p, x, y, fc, t):
    """A little paper bag from the bakery (one birthday candle in it)."""
    p.poly([(x - 14, y - 16), (x + 14, y - 16), (x + 12, y + 14), (x - 12, y + 14)], (226, 200, 160), w=0)
    p.rect((x - 14, y - 20, x + 14, y - 14), (236, 214, 176), r=1, w=0)


def _camera(p, x, y, fc, t):
    p.rect((x - 22, y - 14, x + 22, y + 14), (60, 64, 76), r=4, w=0)
    p.ell((x - 9, y - 9, x + 9, y + 9), (170, 190, 220), w=0)
    p.rect((x + 10, y - 20, x + 20, y - 14), (60, 64, 76), r=1, w=0)


def _card(p, x, y, fc, t):
    p.rect((x - 16, y - 12, x + 16, y + 12), (250, 236, 120), r=2, w=0)
    p.ell((x - 6, y - 6, x + 6, y + 6), (214, 62, 72), w=0)


def _parcel(size):
    def draw(p, x, y, fc, t):
        h = size * 0.8
        p.rect((x - size / 2, y - h / 2 - 6, x + size / 2, y + h / 2 - 6), (238, 232, 214), r=3, w=0)   # (newspaper)
        for k in range(3):
            yy = y - h / 2 + 4 + k * h / 3
            p.line([(x - size / 2 + 4, yy), (x + size / 2 - 4, yy)], w=2, fill=(170, 166, 150))
        p.rect((x - 3, y - h / 2 - 6, x + 3, y + h / 2 - 6), (214, 62, 72), r=1, w=0)
    return draw


def _sweet(p, x, y, fc, t):
    p.ell((x - 9, y - 7, x + 9, y + 7), (214, 62, 72), w=0)
    p.poly([(x - 9, y), (x - 18, y - 7), (x - 18, y + 7)], (250, 214, 80), w=0)
    p.poly([(x + 9, y), (x + 18, y - 7), (x + 18, y + 7)], (250, 214, 80), w=0)


def _cosy_hand(p, x, y, fc, t):
    """His tea cosy, off his head, in his hand."""
    red, white = (214, 62, 72), (250, 240, 230)
    p.ell((x - 34, y - 34, x + 34, y + 18), red, w=0)
    for k in range(2):
        p.line([(x - 28, y - 20 + 12 * k), (x + 28, y - 20 + 12 * k)], w=4, fill=white)
    p.rect((x - 35, y + 8, x + 35, y + 14), white, r=2, w=0)
    p.ell((x - 8, y - 46, x + 8, y - 30), white, w=0)


for _name, _fn in (("party_hat", _party_hat), ("envelope", _envelope), ("balloon_flat", _balloon_flat),
                   ("cupcake_flat", _cupcake("flat")), ("cupcake", _cupcake("plain")),
                   ("cupcake_candle", _cupcake("candle")), ("cupcake_lit", _cupcake("lit")),
                   ("match", _match(False)), ("match_lit", _match(True)), ("matchbox", _matchbox),
                   ("bone", _bone), ("present", _present), ("bunting_roll", _bunting_roll), ("blower", _blower),
                   ("cosy_hand", _cosy_hand), ("crumbs", _crumbs), ("dog_biscuit", _dog_biscuit), ("remote", _remote),
                   ("candle_bag", _candle_bag), ("camera", _camera), ("card", _card), ("parcel3", _parcel(56.0)),
                   ("parcel2", _parcel(40.0)), ("parcel1", _parcel(26.0)), ("parcel0", _parcel(16.0)),
                   ("sweet", _sweet)):
    R.PROPS[_name] = _fn


def draw_chick(p, x, y, t, laugh=False, flap=False, tumble=0.0, cosy=False, tip=0.0):
    """Pidge's chick (hatched in Hat Thief) in half its eggshell - or, at the end, in Bowly's tea cosy (`tip` lifts
    it, the way he tips his bowler)."""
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
    if cosy:                                                             # (the tea cosy: far too big, and perfect)
        top = by - 8 - tip
        red, white = (214, 62, 72), (250, 240, 230)
        p.ell((x - 26, top - 26, x + 26, top + 14), red, w=0)
        for k in range(2):
            yy = top - 16 + 10 * k
            p.line([(x - 22, yy), (x + 22, yy)], w=3, fill=white)
        p.rect((x - 27, top + 4, x + 27, top + 9), white, r=2, w=0)
        p.ell((x - 6, top - 36, x + 6, top - 24), white, w=0)
    else:
        sy_ = by - 11
        p.chord((x - 16, sy_ - 14, x + 16, sy_ + 14), 180, 360, (250, 250, 244), w=2)
        p.line([(x - 16, sy_), (x - 10, sy_ - 5), (x - 4, sy_), (x + 2, sy_ - 5), (x + 8, sy_), (x + 16, sy_ - 4)],
               w=2, fill=(200, 200, 196))
    if abs(tumble) > 0.5:
        p.rotate(0, 0, 0)


def _chick_carried(p, x, y, fc, t):
    draw_chick(p, x, y + 44, t, flap=True)


R.PROPS["chick"] = _chick_carried
BISCUIT_CLIP = FX + 8.0


def draw_biscuit_clipped(p, s, face, t, blink=0.0):
    """Biscuit, who goes under the fence at its first picket: nothing of him shows past it (outdoors)."""
    if not s["visible"]:
        return
    if scene_loc[0] != "home":
        R.draw_biscuit(p, s, face, t, blink)
        return
    tmp = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    R.draw_biscuit(T.Pen(tmp), s, face, t, blink)
    cut = min(tmp.width, int(p.P(BISCUIT_CLIP, 0.0)[0]))
    if cut > 0:
        p.img.alpha_composite(tmp.crop((0, 0, cut, tmp.height)), (0, 0))


# ------------------------------------------------------------------ cast
ep = Episode("BOWLY'S BIRTHDAY")
bowly = ep.actor("bowly", R.draw_bowly, R.BOWLY_DEFAULT, x=LIVING_DOOR.cx, y=float(BASE), visible=0, hat="cosy",
                 facing=1)
pidge = ep.actor("pidge", R.draw_pidge, R.PIDGE_DEFAULT, x=SILL_IN[0], y=SILL_IN[1], facing=-1, visible=1)
biscuit = ep.actor("biscuit", draw_biscuit_clipped, R.BISCUIT_DEFAULT, x=FX + 46.0, y=float(BASE), visible=0,
                   length=240.0, facing=-1)
scene_loc = ["living"]

silences, waltzes, galops = [], [], []
beats = {}
marks = dict(loc=[], sprays=[], flyers=[], inserts=[], chick=[(0.0, "window")], chick_laugh=[], chick_moves=[],
             cal_torn=None, party_hat=[], hat_on_biscuit=None, elastic=None, envelope=None, blow=[], balloon_blow=[],
             rocket=None, limp=None, ceiling=None, pop=None, soot=[], dark=[(0.0, 0.0, 0.0)], eyes_dark=[],
             door_light=[], party=None, confetti=[], cake_back=[], cake_carried=None, cake_table=None,
             candles=[], cream=None, toots=[], bowler_carry=None, chick_cosy=None, chick_tip=[], hall_shapes=[],
             pidge_balloons=[], window_open=None, tv=[(0.0, "off")], crumbs=None, snowcap=None, peel2_gone=None,
             bag_table=None, bag_table_end=None, chick_card=None, tears=None, tears2=None, ceiling_pop=None,
             camera_set=None, flash=[], photo=[], cupcake_seat=None, sad_blow=None, cake_wobble=None,
             tears3=None, bisc_door=None)


def loc(t, w):
    marks["loc"].append((t, w))


def where(t):
    w = "living"
    for tt, ww in sorted(marks["loc"]):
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


def chick_move(t0, dur, p0, p1, kind, h=0.0, where_="home"):
    """The chick on the move: flap (on the spot) | fall | fly. Afterwards it stays at p1 (in that location)."""
    marks["chick_moves"].append((t0, t0 + dur, p0[0], p0[1], p1[0], p1[1], h, kind, where_))
    chick_at(t0 + dur, (p1[0], p1[1], where_))
    return t0 + dur


def chick_laughs(t, dur=1.6):
    marks["chick_laugh"].append((t, t + dur))


def dark(t, level, ramp=0.25):
    """The room's darkness from t (0 = lit .. 1 = pitch black), reached over `ramp` seconds."""
    marks["dark"].append((t, level, ramp))


# ------------------------------------------------------------------ camera
def follow(t, cut=False, ease_s=0.7, zoom=1.25, cy=450.0, dx=60.0):
    ep.shot(t, "follow", cut=cut, ease=ease_s, actor=bowly, zoom=zoom, cy=cy, dx=dx)


def wide(t, cut=True, cx=800.0, cy=450.0, zoom=1.0, ease_s=0.7):
    ep.shot(t, "hold", cut=cut, ease=ease_s, cx=cx, cy=cy, zoom=zoom)


def react(t, who, dur, zoom=1.9, dy=-70.0, back=None):
    ep.shot(t, "on", cut=True, actor=who, dy=dy, zoom=zoom)
    (back or (lambda tt: follow(tt, cut=True)))(t + dur)


def room_wide(tt, cut=True, ease_s=0.7):
    wide(tt, cut=cut, cx=800.0, cy=450.0, zoom=1.0, ease_s=ease_s)


def room_left(tt, cut=False, ease_s=0.9):
    """The sofa end of the room: the door, the calendar, the sofa."""
    wide(tt, cut=cut, cx=560.0, cy=470.0, zoom=1.3, ease_s=ease_s)


def room_right(tt, cut=False, ease_s=0.9):
    """The window end: the side table, the lamp, the window."""
    wide(tt, cut=cut, cx=1000.0, cy=470.0, zoom=1.3, ease_s=ease_s)


def door_shot(tt, cut=True, ease_s=0.7):
    wide(tt, cut=cut, cx=560.0, cy=470.0, zoom=1.25, ease_s=ease_s)


def garden_wide(tt, cut=True):
    wide(tt, cut=cut, cx=800.0, cy=450.0, zoom=1.0)


def pidge_laughs(t, dur=1.8, back=None):
    react(t, pidge, dur, zoom=1.7, dy=-40.0, back=back)
    later(pidge, t)
    A.pidge_laugh(ep, pidge, dur)
    chick_laughs(t, dur)


# ------------------------------------------------------------------ movement / body helpers
def hold_walk(a, x, speed=110.0, arms=None, rate=12.0):
    a.walk(x, speed=speed, arms=arms or "swing", rate=rate)
    if arms:
        a.set(arms=arms)
    return a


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


def mouth(s):
    x, y, _ = bowly_point(s, 30, -232)
    return x, y


def eyes(s):
    """His two eyes (scene coordinates) - all there is to see of him in the dark."""
    fc = 1 if s["facing"] >= 0 else -1
    hx, hy, _ = head(s)
    return [(hx - 24 + 4 * fc, hy + 4), (hx + 24 + 4 * fc, hy + 4)]


def pidge_head(s):
    fc = 1 if s["facing"] >= 0 else -1
    return s["x"] + 30 * fc, s["y"] - 66 * s["sy"]


def bonk(t, amp=10):
    ep.cue(t, C.bonk(), 0.65)
    ep.cue(t + 0.03, "dry-thud.wav", 0.5)
    ep.shake(t, amp, 0.3)


def blow_up(a, t0, n, size, col, note=0.35):
    """Puff... puff... puff: a balloon at his mouth, growing (his cheeks with it). Returns its mark: set [5] to when
    it leaves his mouth (let go, floated off, BANG)."""
    later(a, t0).pose(0.25, arms="sip")
    t = a.t
    entry = [t, None, size, col, n, None]
    marks["balloon_blow"].append(entry)
    for k in range(n):
        ep.cue(a.t + 0.05, C.slide_whistle(180 + 40 * k, 260 + 50 * k, 0.32, vibrato=False), note)
        a.pose(0.3, "out", sx=1.06).pose(0.22, "in", sx=1.0)
    entry[1] = a.t
    return entry


# ================================================================== ACT 0 - the morning: 28 DECEMBER
INTRO, TITLE_END = 3.4, 6.6
ep.cue(0.25, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.08), 0.5)
ep.cue(0.7, C.ta_da(), 0.45)
room_wide(0.0)
loc(0.0, "living")
ROOM = 7.0
beats["the morning (the calendar)"] = ROOM
A.come_out(ep, bowly, LIVING_DOOR, t=ROOM)
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.3)
bowly.walk(WX0 + 40.0, speed=170)                                   # (good morning, world - and Pidge:)
bowly.set(facing=1).face(**F(A.BLISS, smile=1.0, lx=6, ly=-4))
for k in range(2):
    bowly.pose(0.18, arms="up").pose(0.18, arms="reach")
later(pidge, bowly.t - 0.3).set(facing=1)                           # (she turns her back. Odd.)
ep.cue(bowly.t - 0.2, C.coo(1), 0.3)
bowly.pose(0.2, arms="down").face(**F(A.CONTENT, lx=6)).wait(0.6)
bowly.pose(0.2, arms="shrug").pose(0.2, arms="down")
room_left(bowly.t + 0.1)
bowly.walk(CAL_X - 85.0, speed=170)                                 # (to the calendar...)
bowly.set(facing=1).pose(0.3, arms="up")
TEAR = bowly.t
marks["cal_torn"] = TEAR + 0.1                                      # (...rrrip: a new day)
ep.cue(TEAR + 0.1, "paper-rip.wav", 0.55)
fly(TEAR + 0.1, 1.1, (CAL_X, CAL_Y - 10), (CAL_X + 170.0, float(BASE) - 4), "cal_page", h=-40, spin=260)
bowly.pose(0.25, arms="down").face(**F(A.CONTENT, lx=6, ly=-6)).wait(0.3)
CALI = beats["...28 DECEMBER: MY BIRTHDAY!"] = bowly.t
marks["inserts"].append((CALI, CALI + 2.6, "calendar"))
ep.cue(CALI + 0.2, C.xylo_run(["C5", "E5", "G5", "C6"], step=0.09), 0.4)
bowly.wait(2.6).face(**F(A.BLISS, smile=1.0))
for k in range(3):                                                  # (a happy little jig)
    ep.cue(bowly.t, C.boop(500 + 120 * k, 700 + 120 * k, 0.12), 0.35)
    bowly.pose(0.15, "out", lift=30.0, arms="up").pose(0.15, "in", lift=0.0)
bowly.pose(0.2, arms="down")
HATT = beats["...a party hat (the elastic)"] = bowly.t + 0.1
A.from_pocket(ep, bowly, "party_hat", arms="hold")                  # (a party hat, from his pocket...)
bowly.pose(0.3, arms="up")
marks["party_hat"].append([bowly.t, None])                          # (...on it goes, over the tea cosy)
bowly.set(prop="").pose(0.25, arms="hold")                          # (the elastic, under his chin - stretch...)
SNAP = bowly.t + 0.25
marks["elastic"] = (bowly.t, SNAP)
ep.cue(SNAP, "click-sharp.wav", 0.8)
ep.cue(SNAP, C.boing(0.25, 700), 0.4)                               # (...SNAP)
bowly.wait(0.25).face(**F(A.ALARM, eye=1.5, smile=-0.5)).pose(0.08, sy=0.94).pose(0.25, "back", sy=1.0)
bowly.pose(0.2, arms="down").face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)
bowly.face(**F(A.BLISS, smile=0.9)).wait(0.4)

# ================================================================== ACT 1 - nobody remembered
POST = beats["the post: birthday cards? (no)"] = bowly.t + 0.2
follow(POST, cut=False, zoom=1.15, ease_s=0.8)
A.go_in(ep, bowly, LIVING_DOOR, speed=170)
OUT1 = bowly.t + 0.3
loc(OUT1, "home")
garden_wide(OUT1)
later(pidge, OUT1).set(x=LAMP_X, y=PERCH_Y, facing=-1, visible=1)
chick_at(OUT1, "lamp")
marks["envelope"] = (0.0, None)                                     # (on the doormat: one envelope)
A.come_out(ep, bowly, HOME_DOOR, t=OUT1 + 0.4, facing=1)
door_shot(bowly.t)
bowly.face(**F(A.BLISS, smile=0.9, ly=10)).wait(0.6)                # (on the mat... post!)
bowly.walk(MAT_X + 103.0, speed=90)
bowly.set(facing=-1)
A.pick_up(ep, bowly, 0.35)
marks["envelope"] = (0.0, bowly.t)
bowly.set(prop="envelope")
A.straighten(ep, bowly)
bowly.face(**F(A.BLISS, smile=1.0)).wait(0.5)                       # (a card! for him!)
ep.cue(bowly.t, "paper-rip.wav", 0.45)
bowly.pose(0.25, arms="hold")
LETTER = bowly.t + 0.1
marks["inserts"].append((LETTER, LETTER + 2.6, "flyer"))            # (...SOFA SALE: BUY ONE GET ONE FREE)
ep.cue(LETTER + 0.3, "bell-ding.wav", 0.35)
bowly.wait(2.7).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.6)
ep.cue(bowly.t - 0.5, C.sad_trombone(), 0.3)
ep.cue(bowly.t, "paper-crumple.wav", 0.5)
A.into_pocket(ep, bowly)                                            # (crumpled - into his pocket)
# ---- he waits on the doorstep (in case anybody comes)
WAIT = beats["...he waits on the step (it snows)"] = bowly.t + 0.2
bowly.walk(S.STEP_X + 20.0, speed=120)
bowly.set(facing=1)
bowly.arc(0.35, S.STEP_X, float(BASE), -16, legs="sit")             # (down on the step, chin up)
bowly.face(**F(A.CONTENT, smile=0.4, lx=8)).wait(0.6)
SNOW0 = bowly.t
for k in range(4):                                                  # (left... right... nobody. The snow piles up.)
    ep.cue(bowly.t, C.tick_tock(2, 0.45), 0.3)
    bowly.face(**F(A.CONTENT, smile=0.2 - 0.25 * k, lx=(8 if k % 2 == 0 else -8))).wait(1.3)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.7)
SHAKE = bowly.t
marks["snowcap"] = (SNOW0, SHAKE)
ep.cue(SHAKE, C.poof(), 0.45)                                       # (a shake: off it flies)
spray(SHAKE, 0.7, S.STEP_X, float(BASE - 520), (-220, 220), (-220, -60), n=14, size=9, seed=21)
bowly.pose(0.1, sx=0.94).pose(0.1, sx=1.06).pose(0.1, sx=1.0)
bowly.arc(0.35, S.STEP_X + 30.0, float(BASE), -16, legs="stand")
# ---- Pidge: not a word (not even for breadcrumbs)
SNUB1 = beats["...Pidge turns her back (crumbs, even)"] = bowly.t + 0.2
garden_wide(SNUB1, cut=False)
bowly.walk(LAMP_X - 330.0, speed=170)
bowly.set(facing=1).face(**F(A.BLISS, smile=1.0))
for k in range(3):                                                  # (a wave - and a point at his party hat)
    bowly.pose(0.18, arms="up").pose(0.18, arms="reach")
bowly.pose(0.2, arms="tip")
TURN = bowly.t
later(pidge, TURN - 0.2).set(facing=1)                              # (Pidge turns her back on him...)
pidge.wait(0.2).pose(0.14, "in", peck=0.7).pose(0.18, "out", peck=0.0).pose(0.14, "in", peck=0.7)
pidge.pose(0.18, "out", peck=0.0)                                   # (...and preens. Busy.)
ep.cue(TURN, C.coo(1), 0.3)
bowly.wait(0.4).face(**F(A.DEADPAN, lid_l=0.55, lid_r=0.55)).pose(0.25, arms="down").wait(0.8)
A.from_pocket(ep, bowly, "crumbs", arms="hold")                     # (...breadcrumbs. She can never resist.)
bowly.face(**F(A.SMUG)).pose(0.3, arms="reach")
CRUMB = bowly.t
marks["crumbs"] = (CRUMB, LAMP_X - 200.0)
spray(CRUMB, 0.6, LAMP_X - 220.0, float(BASE - 170), (-60, 80), (-120, 20), n=10, size=4, seed=33,
      col=(214, 170, 110))
ep.cue(CRUMB, "paper-shuffle.wav", 0.35)
bowly.set(prop="").pose(0.2, arms="down").wait(1.0)                 # (...nothing. Not a glance.)
bowly.face(**F(A.ALARM, eye=1.5)).wait(0.8)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)
ep.cue(bowly.t - 0.6, C.boop(420, 300, 0.3), 0.3)
# ---- Biscuit: no hug
SNUB2 = beats["...Biscuit runs straight past"] = bowly.t + 0.2
bowly.walk(760.0, speed=150)                                        # (back up the path...)
later(biscuit, SNUB2 + 0.6).set(visible=1, x=FX + 46.0, facing=-1, shown=0.0, run=0.0, carry="bunting_roll",
                                carry2="", wag=0)
ep.cue(SNUB2 + 0.6, C.sniff(2), 0.4)
d_ = 1.3
biscuit.pose(d_, "linear", x=FX - 260.0, shown=306.0, run=biscuit.st["run"] + d_ * 14)
later(bowly, biscuit.t - 1.2).set(facing=1).face(**F(A.BLISS, smile=1.0))   # (Biscuit! a birthday hug - and a treat:)
A.from_pocket(ep, bowly, "dog_biscuit", arms="hold")
bowly.pose(0.35, "out", legs="kneel", arms="balance")
ep.cue(bowly.t, C.xylo_run(["C6", "E6"], step=0.1), 0.3)
later(biscuit, bowly.t)
trot(biscuit, 938.0, speed=430)                                     # (...past his outstretched hand -)
SNATCH = biscuit.t
biscuit.set(carry2="dog_biscuit")                                   # (- snap: the treat, without stopping -)
trot(biscuit, -420.0, speed=430)                                    # (- and gone. In a hurry.)
later(bowly, SNATCH).set(prop="")
ep.cue(SNATCH, "tap.wav", 0.5)
ep.cue(SNATCH + 0.05, "whoosh-soft.wav", 0.45)
biscuit.set(visible=0, carry="", carry2="")
later(bowly, biscuit.t - 2.2).set(facing=-1)                        # (round he turns, arms still out)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.2)
ep.cue(bowly.t - 0.6, C.sad_trombone(), 0.25)
# ---- over his head (he never looks up): Pidge and the chick, off with a balloon and a blower
SECRET = beats["...over his head (he never looks up)"] = bowly.t + 0.1
bowly.set(facing=1).pose(0.3, legs="stand", arms="down").face(**F(A.DEADPAN, lid_l=0.7, lid_r=0.7, ly=10))
later(pidge, SECRET).set(carry="blower")
A.pidge_fly(ep, pidge, -260.0, 200.0, 2.4, -20)                     # (right over his head, the other way)
chick_move(SECRET + 0.25, 2.4, CHICK_LAMP, (-240.0, 220.0), "fly", h=-30.0)
ep.cue(SECRET + 0.6, C.tweet(2), 0.25)
marks["pidge_balloons"].append((SECRET, SECRET + 2.4, 1))           # (one red balloon on a string, for now)
bowly.wait(1.4).face(**F(A.DEADPAN, lid_l=0.75, lid_r=0.75, ly=12)).wait(1.2)   # (...a sigh. At his feet.)
ep.cue(bowly.t - 0.8, C.deflate(0.9), 0.25)
bowly.face(**F(A.CONTENT, ly=-12)).wait(0.6)                        # (he looks up: nothing there)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)
pidge.set(carry="", visible=0)

# ================================================================== ACT 2 - a party for one
BACKIN = beats["a party for one"] = bowly.t + 0.2
follow(BACKIN, cut=False, zoom=1.15, ease_s=0.8)
A.go_in(ep, bowly, HOME_DOOR, speed=170)
IN2 = bowly.t + 0.3
loc(IN2, "living")
room_wide(IN2)
chick_at(IN2, "hidden")
A.come_out(ep, bowly, LIVING_DOOR, t=IN2 + 0.3, facing=1)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.6)
bowly.set(idea=1).face(**F(A.SMUG)).wait(0.7).set(idea=0)          # (...then he'll have a party. For one.)
ep.cue(bowly.t - 0.6, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
room_right(bowly.t + 0.2)
bowly.walk(TABLE_HOME - 95.0, speed=170)
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # (the drawer: a bag of balloons)
ep.cue(bowly.t, "drag-item.wav", 0.4)
bowly.set(prop="balloon_flat").pose(0.3, "back", bend=0.0, sy=1.0, arms="hold")
# ---- balloon one: PFFFRRRT
BAL1 = beats["...balloon one (PFFFRRRT)"] = bowly.t + 0.2
bowly.set(prop="")
b1 = blow_up(bowly, BAL1, 4, 120.0, BALLOON_COLS[0])
LET = b1[1] + 0.3
bowly.wait(0.3).face(**F(A.SMUG)).pose(0.2, arms="hold")            # (...and now, to tie it -)
b1[5] = LET + 0.1
ep.cue(LET + 0.1, C.deflate(2.2), 0.6)                              # (- it slips: PFFFFRRRRT)
mx_, my_ = mouth(bowly.state_at(LET + 0.1))
marks["rocket"] = (LET + 0.1, LET + 2.3, mx_ + 50.0, my_)
bowly.face(**F(A.ALARM, eye=1.4))
for k in range(4):                                                  # (his head, following it round the room)
    bowly.face(**F(A.ALARM, eye=1.4, lx=(-10 if k % 2 else 10), ly=(-8 if k < 2 else 6))).wait(0.5)
RK_HIT = LET + 2.0
ep.cue(RK_HIT, "tap.wav", 0.6)                                      # (...it smacks him on the nose)
later(bowly, RK_HIT).pose(0.1, lean=-6.0).pose(0.2, lean=0.0)
marks["limp"] = (LET + 2.3, bowly.st["x"] + 70.0)                   # (and drops, limp, at his feet)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)
# ---- balloon two: up it goes (and stays there)
BAL2 = beats["...balloon two (the ceiling)"] = bowly.t + 0.2
b2 = blow_up(bowly, BAL2, 3, 110.0, BALLOON_COLS[1])
bowly.pose(0.25, arms="hold").pose(0.25, arms="sip")                 # (a knot: done!)
ep.cue(bowly.t, "pop-1.wav", 0.3)
TIED = bowly.t
bowly.face(**F(A.SMUG)).pose(0.25, arms="up")
b2[5] = TIED + 0.3
marks["ceiling"] = (TIED + 0.3, bowly.st["x"] + 40.0)               # (...let go - and up it floats)
ep.cue(TIED + 0.3, C.slide_whistle(600, 1400, 1.0, vibrato=False), 0.3)
bowly.wait(0.5).face(**F(A.ALARM, ly=-14)).wait(0.6)
for k in range(2):                                                  # (a jump for the string: no)
    ep.cue(bowly.t, C.boing(0.2, 400 + 80 * k), 0.35)
    bowly.pose(0.25, "out", lift=70.0, arms="up").pose(0.25, "in", lift=0.0)
bowly.pose(0.2, arms="down").face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6, ly=-8)).wait(0.9)
# ---- balloon three: BANG
BAL3 = beats["...balloon three (BANG)"] = bowly.t + 0.3
b3 = blow_up(bowly, BAL3, 6, 190.0, BALLOON_COLS[2], note=0.4)       # (bigger... BIGGER...)
POP = b3[1] + 0.1
b3[5] = POP
marks["pop"] = POP
ep.cue(POP, "pop-2.wav", 1.0)
ep.cue(POP + 0.02, C.bonk(), 0.6)
ep.shake(POP, 16, 0.4)
soot = [POP, 1e9]
marks["soot"].append(soot)                                          # (BANG: a black face - till he wipes it)
later(bowly, POP).set(stars=1).face(**F(A.ALARM, eye=1.6)).pose(0.12, "out", lean=-14.0).pose(0.3, "back", lean=0.0)
react(POP + 0.2, bowly, 1.6, zoom=1.9, dy=-150.0, back=lambda tt: room_right(tt, cut=True))
bowly.wait(0.8).set(stars=0).face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)
ep.cue(bowly.t - 0.6, C.sad_trombone(), 0.3)
WIPE = bowly.t                                                      # (a wipe of the face with his sleeve)
bowly.pose(0.2, arms="sip").pose(0.2, arms="down").pose(0.2, arms="sip").pose(0.2, arms="down")
soot[1] = WIPE + 0.8
ep.cue(WIPE, "paper-shuffle.wav", 0.3)
# ---- party games: musical chairs (for one)
GAMES = beats["...musical chairs (for one)"] = bowly.t + 0.3
bowly.set(facing=1)
A.pick_up(ep, bowly, 0.4)                                           # (the TV remote, from the drawer)
ep.cue(bowly.t, "drag-item.wav", 0.3)
bowly.set(prop="remote").pose(0.3, "back", bend=0.0, sy=1.0, arms="reach")
TVON = bowly.t
marks["tv"].append((TVON, "music"))
ep.cue(TVON, "click-soft.wav", 0.5)
room_wide(TVON + 0.2, cut=False)
GALOP0 = TVON + 0.2
bowly.pose(0.2, arms="hold")
for x_ in (560.0, 860.0, 480.0):                                    # (round and round the chairs: well, past the sofa)
    bowly.walk(x_, speed=260, arms="swing", rate=18)
STOPM = bowly.t
galops.append((GALOP0, STOPM))
bowly.set(facing=1).pose(0.15, arms="reach")
marks["tv"].append((STOPM + 0.1, "off"))                            # (he stops the music himself...)
ep.cue(STOPM + 0.1, "click-soft.wav", 0.5)
silences.append((STOPM, STOPM + 2.6))
bowly.set(facing=-1)
bowly.arc(0.45, JOIN_X + 90.0, SEAT_LOW - 2.0, -60, legs="sit", arms="up")   # (...and DIVES for a seat -)
ep.cue(bowly.t, C.boing(0.25, 300), 0.4)
bowly.face(**F(A.BLISS, smile=1.0)).wait(0.2)
for k in range(2):                                                  # (- I WIN!)
    bowly.pose(0.15, "out", lift=10.0, arms="up").pose(0.15, "in", lift=0.0)
ep.cue(bowly.t - 0.3, C.ta_da(), 0.35)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).pose(0.2, arms="down").wait(1.3)   # (...against nobody.)
A.into_pocket(ep, bowly)                                            # (the remote: in his pocket)
# ---- pass the parcel (for one)
PARCEL = beats["...pass the parcel (for one)"] = bowly.t + 0.2
wide(PARCEL, cut=True, cx=JOIN_X + 90.0, cy=470.0, zoom=1.7)        # (close: the parcel has to read)
A.from_pocket(ep, bowly, "parcel3", arms="carry")                   # (a parcel - he wrapped it himself, last night)
for nxt in ("parcel2", "parcel1", "parcel0", "sweet"):
    PT = bowly.t
    galops.append((PT, PT + 1.8))
    for k in range(3):                                              # (pass... pass... pass - one hand, the other)
        ep.cue(bowly.t, "tap.wav", 0.25)
        bowly.set(facing=-1).wait(0.3).set(facing=1).wait(0.3)
    silences.append((bowly.t, bowly.t + 0.9))
    ep.cue(bowly.t, "paper-rip.wav", 0.45)                          # (the music stops: off comes a layer)
    px_, py_ = hand(bowly.state_at(bowly.t), bowly.t)
    spray(bowly.t + 0.1, 0.9, px_, py_ - 10.0, (-160, 160), (-260, -80), n=8, size=8, seed=41 + len(marks["sprays"]),
          grav=520.0, col=(238, 232, 214))                          # (bits of newspaper, everywhere)
    bowly.pose(0.2, arms="hold").set(prop=nxt).pose(0.2, arms="carry").wait(0.35)
bowly.face(**F(A.BLISS, smile=0.9)).wait(0.4)                       # (...a sweet. For the winner.)
bowly.pose(0.25, arms="sip").set(prop="")
ep.cue(bowly.t, C.boop(300, 240, 0.25), 0.3)
bowly.pose(0.2, arms="down").face(**F(A.BLISS, smile=1.0, lid_l=0.9, lid_r=0.9)).wait(0.6)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.0)          # (...it's not the same, on your own.)
ep.cue(bowly.t - 0.6, C.deflate(0.8), 0.25)
# ---- a cake! (the bakery)
BAKE = beats["a cake! (the bakery)"] = bowly.t + 0.2
bowly.set(idea=1).face(**F(A.SMUG)).wait(0.6).set(idea=0)
ep.cue(BAKE + 0.1, C.xylo_run(["C6", "E6", "G6"], step=0.08), 0.35)
bowly.arc(0.4, JOIN_X + 60.0, float(BASE), -20, legs="stand", arms="down")   # (up off the sofa)
follow(bowly.t, cut=False, zoom=1.15, ease_s=0.8)
A.go_in(ep, bowly, LIVING_DOOR, speed=180)
STREET = beats["...the high street (a banana peel)"] = bowly.t + 0.3
loc(STREET, "street")
later(bowly, STREET).set(visible=1, x=300.0, y=float(BASE), facing=1, sx=1.0, sy=1.0, legs="stand", arms="down")
follow(STREET, cut=True, zoom=1.25, cy=450.0, dx=80.0)
bowly.walk(PEEL1 - 75.0, speed=170)                                 # (down the high street, party hat and all...)
bowly.face(**F(A.SMUG, ly=10)).wait(0.7)                            # (...a banana peel. Oh no you don't.)
ep.cue(bowly.t - 0.5, C.xylo_run(["E6", "G6"], step=0.1), 0.3)
bowly.arc(0.5, PEEL1 + 75.0, float(BASE), -70, arms="up")           # (a big careful step, right over it)
bowly.pose(0.2, arms="down")
A.smug_to_camera(ep, bowly, 0.7)
bowly.walk(PEEL2 - 4.0, speed=150)                                  # (...on he goes -)
SLIP = beats["...not that one: THAT one"] = bowly.t
fly(SLIP + 0.1, 0.8, (PEEL2, float(BASE - 6)), (PEEL2 + 240.0, float(BASE - 6)), "peel", h=-160, spin=540)
marks["peel2_gone"] = SLIP + 0.1
A.slip_fall(ep, bowly, slide_by=110.0, scramble=1.0)                # (- the OTHER one)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(1.1)
ep.cue(bowly.t - 0.6, C.sad_trombone(), 0.25)
A.stand_up(ep, bowly)
# ---- the bakery: SOLD OUT (and, right behind him, the last big cake goes out of the door)
SOLD = beats["...the bakery: SOLD OUT"] = bowly.t + 0.2
bowly.walk(1300.0, speed=160)
bowly.set(facing=-1).face(**F(A.BLISS, smile=0.8)).pose(0.4, "out", lean=10.0)   # (nose to the window -)
WIN2 = bowly.t
bowly.wait(0.5).face(**F(A.ALARM, eye=1.4)).wait(1.2)               # (- SOLD OUT. Not a crumb.)
ep.cue(WIN2 + 0.5, C.sad_trombone(), 0.3)
OUTB = WIN2 + 0.9
BAKERY_DOOR.set(OUTB, 1.0, 0.4)
ep.cue(OUTB, "bell-ding.wav", 0.5)                                  # (ding: behind his back, the bakery door -)
BAKERY_DOOR.inside.append([OUTB + 0.3, OUTB + 0.8])
marks["bisc_door"] = (OUTB + 0.3, OUTB + 0.8)                       # (only Biscuit in the doorway: Bowly stays in front)
later(biscuit, OUTB + 0.3).set(visible=1, x=BAKERY_DOOR.cx, y=float(BASE - 14), facing=1, shown=999.0, run=0.0,
                               carry="", carry2="", wag=0, sx=0.82, sy=0.82)
cakeb = [OUTB + 0.3, None]
marks["cake_back"].append(cakeb)                                    # (- the last big cake, on Biscuit's back -)
biscuit.pose(0.45, "inout", y=float(BASE), sx=1.0, sy=1.0, x=BAKERY_DOOR.cx + 40.0)
biscuit.pose(2.4, "linear", x=1900.0, run=biscuit.st["run"] + 2.4 * 9)   # (- tiptoeing off, right behind him)
biscuit.set(visible=0)
cakeb[1] = biscuit.t
later(pidge, OUTB + 0.9).set(visible=1, x=BAKERY_DOOR.cx, y=float(BASE - 140), facing=1, fly=1, carry="")
marks["pidge_balloons"].append((OUTB + 0.9, OUTB + 3.2, 2))
A.pidge_fly(ep, pidge, 1850.0, 240.0, 2.2, -20)                     # (- and Pidge, with two balloons)
pidge.set(visible=0, fly=0)
BAKERY_DOOR.set(OUTB + 1.6, 0.0, 0.4)
ep.cue(OUTB + 1.6, "bell-ding.wav", 0.35)
ep.cue(OUTB + 0.4, C.pizz(196, 0.3), 0.35)
ep.cue(OUTB + 1.0, C.pizz(220, 0.3), 0.35)
ep.cue(OUTB + 1.6, C.pizz(247, 0.3), 0.35)
later(bowly, OUTB + 2.2).pose(0.2, lean=0.0).set(facing=1).face(**F(A.CONTENT, lx=10)).wait(0.9)   # (...hm? Nobody.)
bowly.face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.5)
A.go_in(ep, bowly, BAKERY_DOOR, speed=140)                          # (in he goes anyway...)
INB = bowly.t
ep.cue(INB + 0.5, "bell-ding.wav", 0.3)
A.come_out(ep, bowly, BAKERY_DOOR, t=INB + 1.6, prop="candle_bag", arms="hold", facing=-1)
bowly.face(**F(A.DEADPAN, lid_l=0.7, lid_r=0.7)).wait(0.9)          # (...one candle. That's all they had left.)
bowly.walk(bowly.st["x"] - 260.0, speed=120, arms="hold")           # (home, slowly)
# ---- meanwhile: Biscuit, with the cake on his back, tiptoes up the garden path
CUT1 = beats["...meanwhile: the cake, up his garden path"] = bowly.t + 0.2
loc(CUT1, "home")
wide(CUT1, cut=True, cx=760.0, cy=480.0, zoom=1.35)
later(bowly, CUT1).set(visible=0)
later(biscuit, CUT1).set(visible=1, x=1200.0, facing=-1, shown=999.0, run=0.0, carry="", carry2="", wag=1, sx=1.0,
                         sy=1.0, y=float(BASE))
marks["cake_back"].append([CUT1, CUT1 + 4.8])
biscuit.pose(4.8, "linear", x=340.0, run=biscuit.st["run"] + 4.8 * 9)    # (tiptoe... very carefully... still going
for k, f_ in enumerate((196, 220, 247, 262)):                              #  as we cut away - never just vanishing)
    ep.cue(CUT1 + 0.2 + 1.0 * k, C.pizz(f_, 0.3), 0.35)
biscuit.set(visible=0)
# ---- back home: a cake of his own (the cupcake in his pocket)
CAKE1 = beats["...the cupcake in his pocket (squashed)"] = CUT1 + 4.8
loc(CAKE1, "living")
room_left(CAKE1, cut=True)                                          # (the door end: in he comes...)
room_right(CAKE1 + 2.2, cut=False, ease_s=2.0)                      # (...and over to the side table)
later(bowly, CAKE1).set(visible=1)
A.come_out(ep, bowly, LIVING_DOOR, t=CAKE1 + 0.2, prop="candle_bag", arms="hold", facing=1)
bowly.walk(TABLE_HOME - 95.0, speed=170, arms="hold")
bowly.set(facing=1).pose(0.3, arms="reach")                         # (the bag, on the side table)
marks["bag_table"] = bowly.t
bowly.set(prop="").pose(0.2, arms="down")
A.from_pocket(ep, bowly, "cupcake_flat", arms="carry")              # (...and from his pocket: a cupcake.)
bowly.face(**F(A.CONTENT, ly=10)).wait(0.7)                         # (...squashed flat)
for k in range(3):                                                  # (pat... pat... PAT - and it puffs back up)
    ep.cue(bowly.t + 0.1, C.squeak(), 0.35)
    bowly.pose(0.18, arms="hold").pose(0.18, arms="carry")
ep.cue(bowly.t, C.boing(0.25, 500), 0.4)
bowly.set(prop="cupcake").face(**F(A.SMUG)).wait(0.6)
CANDLE = beats["...the candle, a match (out), a match"] = bowly.t + 0.2
bowly.pose(0.3, arms="reach")                                       # (the candle, out of the bag...)
marks["bag_table_end"] = bowly.t
ep.cue(bowly.t, "paper-shuffle.wav", 0.35)
bowly.set(prop="cupcake_candle").pose(0.3, arms="carry")
A.from_pocket(ep, bowly, "matchbox", arms="hold")                   # (...matches, from his pocket)
ep.cue(bowly.t, C.zip_up(0.12), 0.5)                                # (strike: a match...)
bowly.set(prop="match_lit").wait(0.6)
ep.cue(bowly.t, C.deflate(0.3), 0.3)
bowly.set(prop="match").face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.7)   # (...out.)
ep.cue(bowly.t, C.zip_up(0.12), 0.5)
bowly.set(prop="match_lit").face(**F(A.CONTENT)).wait(0.4)          # (another: lit -)
bowly.pose(0.2, arms="carry").set(prop="cupcake_lit").face(**F(A.BLISS, smile=0.8)).wait(0.7)   # (- and the candle)
ep.cue(bowly.t - 0.4, "bell-ding.wav", 0.3)
# ---- happy birthday to me
SONG = beats["...happy birthday to me (alone)"] = bowly.t + 0.2
room_left(SONG, cut=False, ease_s=1.2)
bowly.walk(JOIN_X + 10.0, speed=140, arms="carry")
bowly.set(facing=1, arms="carry")
bowly.arc(0.5, JOIN_X, SEAT_LOW - 2.0, -24, legs="sit", arms="carry")   # (onto the join: it holds. Just.)
ep.cue(bowly.t, C.creak(0.6), 0.35)
wide(bowly.t + 0.3, cut=False, cx=JOIN_X + 90.0, cy=470.0, zoom=1.75, ease_s=2.5)   # (a slow push in: just him)
notes = ["G4", "G4", "A4", "G4", "C5", "B4"]
ep.cue(bowly.t + 0.4, C.xylo_run(notes, step=0.55), 0.32)           # (happy... birthday... to... me...)
waltzes.append((bowly.t + 0.2, bowly.t + 4.6))
bowly.face(**F(A.BLISS, smile=0.4, lid_l=0.6, lid_r=0.6)).wait(3.8)
ep.cue(bowly.t, C.boop(300, 280, 0.6), 0.2)
bowly.face(**F(A.CONTENT, smile=0.3)).pose(0.3, "out", sx=1.05).wait(0.2)   # (a deep breath, a wish -)
DRAFT = bowly.t
ep.cue(DRAFT, "whoosh-soft.wav", 0.4)                               # (- a draught: out it goes. Before he blows.)
bowly.set(prop="cupcake_candle").pose(0.2, sx=1.0)
hx_, hy_ = hand(bowly.state_at(DRAFT), DRAFT)
spray(DRAFT, 0.8, hx_ + 10.0, hy_ - 70.0, (-40, 40), (-160, -60), n=6, size=5, seed=3, grav=-60.0,
      col=(190, 190, 200))
bowly.face(**F(A.DEADPAN, lid_l=0.7, lid_r=0.7)).wait(1.8)
ep.cue(bowly.t - 1.2, C.sad_trombone(), 0.25)
bowly.pose(0.3, arms="reach")                                       # (the cupcake down on the seat beside him...)
cup_seat = [bowly.t, None]
marks["cupcake_seat"] = cup_seat
bowly.set(prop="")
A.from_pocket(ep, bowly, "blower", arms="sip")                      # (...and a party blower. One last try:)
SADB = bowly.t
marks["sad_blow"] = (SADB, SADB + 1.4)                              # (pfweee... it unrolls half way, and droops)
ep.cue(SADB, C.slide_whistle(520, 300, 1.1, vibrato=True), 0.3)
bowly.wait(1.5)
A.into_pocket(ep, bowly)
bowly.face(**F(A.DEADPAN, lid_l=0.75, lid_r=0.75)).wait(1.0)
silences.append((DRAFT, bowly.t + 0.4))
# ---- meanwhile: Pidge and three balloons
CUT2 = beats["...meanwhile: Pidge and three balloons"] = bowly.t + 0.2
loc(CUT2, "home")
wide(CUT2, cut=True, cx=760.0, cy=460.0, zoom=1.35)
later(bowly, CUT2).set(visible=0)
later(pidge, CUT2).set(visible=1, x=560.0, y=float(BASE), facing=1, fly=0, carry="")
marks["pidge_balloons"].append((CUT2, CUT2 + 5.0, 3))
pidge.wait(0.6).set(fly=1).pose(1.2, "out", y=float(BASE - 220))     # (three balloons: up she goes...)
ep.cue(CUT2 + 0.7, C.slide_whistle(500, 1300, 1.2, vibrato=False), 0.35)
chick_at(CUT2, (520.0, float(BASE), "home"))
chick_move(CUT2 + 1.9, 0.8, (520.0, float(BASE)), (560.0, float(BASE - 150)), "fly", h=-30.0)   # (- the chick
ep.cue(CUT2 + 2.0, C.tweet(3), 0.3)                                                             #  to the rescue -)
pidge.wait(0.5).pose(1.0, "in", y=float(BASE - 40)).set(fly=0)      # (- and down, on her feet. Phew.)
chick_move(CUT2 + 2.7, 1.0, (560.0, float(BASE - 150)), (600.0, float(BASE)), "fly", h=-10.0)
pidge.wait(0.8)

# ================================================================== ACT 3 - SURPRISE
LIGHTS = beats["CLICK: the lights go out"] = CUT2 + 5.2
loc(LIGHTS, "living")
room_wide(LIGHTS)
later(bowly, LIGHTS).set(visible=1)
later(pidge, LIGHTS).set(visible=0, fly=0)
chick_at(LIGHTS, "hidden")
bowly.wait(0.4)
OFF = bowly.t
ep.cue(OFF, "click-sharp.wav", 0.7)
dark(OFF, 0.96, 0.05)
marks["eyes_dark"].append([OFF, None])
bowly.face(**F(A.ALARM, eye=1.3)).wait(0.6)
for k in range(2):                                                  # (his eyes: left... right...)
    bowly.face(**F(A.ALARM, eye=1.3, lx=(-12 if k == 0 else 12))).wait(0.6)
ep.cue(bowly.t - 0.8, C.boop(300, 200, 0.4), 0.3)
bowly.arc(0.35, JOIN_X - 20.0, float(BASE), -20, legs="stand")     # (up - feeling his way to the light switch -)
bowly.walk(SWITCH[0] + 105.0, speed=80)
bowly.set(facing=-1).pose(0.25, arms="reach")
for k in range(3):                                                  # (click. click. CLICK. Nothing.)
    ep.cue(bowly.t + 0.05, "click-sharp.wav", 0.5)
    bowly.pose(0.15, arms="hold").pose(0.15, arms="reach")
bowly.pose(0.2, arms="down").face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.7)
bowly.walk(JOIN_X + 10.0, speed=90)                                 # (back to the sofa, in the dark. Sit.)
bowly.set(facing=1).arc(0.35, JOIN_X, SEAT_LOW - 2.0, -20, legs="sit")
bowly.face(**F(A.ALARM, eye=1.3)).wait(0.4)
# ---- the door opens on the hall light: three shapes slip in
SNEAK = beats["...the door: three shapes slip in"] = bowly.t + 0.2
LIVING_DOOR.set(SNEAK, 1.0, 0.45)
ep.cue(SNEAK, C.creak(0.6), 0.4)
marks["door_light"].append((SNEAK + 0.1, SNEAK + 2.8))
later(biscuit, SNEAK + 0.5).set(visible=1, x=LIVING_DOOR.cx, y=float(BASE), facing=1, shown=999.0, run=0.0,
                                carry="", wag=0, sx=1.0, sy=1.0)
cake_in = [SNEAK + 0.5, None]
marks["cake_back"].append(cake_in)                                  # (the cake, still on his back)
biscuit.pose(2.0, "linear", x=760.0, run=biscuit.st["run"] + 2.0 * 8)  # (tiptoe...)
later(pidge, SNEAK + 0.8).set(visible=1, x=LIVING_DOOR.cx, y=float(BASE), facing=1, fly=0, carry="blower")
A.pidge_fly(ep, pidge, 620.0, float(BASE + 52 - 260), 1.3, -60)     # (onto the back of the sofa)
pidge.set(facing=1)
chick_move(SNEAK + 1.1, 1.3, (LIVING_DOOR.cx, float(BASE)), (CHAISE_X, float(BASE + 52 - 140)), "fly", h=-50.0,
           where_="living")
ep.cue(SNEAK + 0.6, C.pizz(196, 0.3), 0.3)
ep.cue(SNEAK + 1.2, C.pizz(220, 0.3), 0.3)
ep.cue(SNEAK + 1.8, C.pizz(196, 0.3), 0.3)
LIVING_DOOR.set(SNEAK + 2.6, 0.0, 0.4)
ep.cue(SNEAK + 2.95, "stamp-thud.wav", 0.3)
ep.cue(SNEAK + 3.4, "dry-thud.wav", 0.6)                            # (bump: somebody walked into the sofa...)
wide(SNEAK + 3.2, cut=True, cx=520.0, cy=480.0, zoom=1.6)           # (closer, in the dark: the eyes have to read)
ep.cue(SNEAK + 3.45, C.boop(220, 160, 0.2), 0.3)
ep.cue(SNEAK + 3.9, C.hiss(0.6), 0.35)                              # (...SHHH!)
later(bowly, SNEAK + 3.5).face(**F(A.ALARM, eye=1.5, lx=10)).wait(0.9)
EYES = beats["...more eyes in the dark"] = SNEAK + 4.9
marks["eyes_dark"].append([EYES, None, "others"])
ep.cue(EYES, C.boop(700, 900, 0.15), 0.3)
ep.cue(EYES + 0.5, C.boop(800, 1000, 0.15), 0.3)
ep.cue(EYES + 1.0, C.boop(1000, 1300, 0.12), 0.3)
later(bowly, EYES + 0.4).face(**F(A.ALARM, eye=1.6, lx=10)).wait(0.6)
bowly.face(**F(A.ALARM, eye=1.7, lx=-10)).wait(0.6).face(**F(A.ALARM, eye=1.8)).wait(0.5)
ep.cue(bowly.t - 0.3, C.zip_up(0.3), 0.3)
# ---- CLICK: SURPRISE!
ON = beats["CLICK: SURPRISE!"] = bowly.t + 0.1
room_wide(ON, cut=True)                                             # (lights: the whole room, all at once)
ep.cue(ON, "click-sharp.wav", 0.7)
dark(ON, 0.0, 0.05)
marks["eyes_dark"][0][1] = ON
marks["eyes_dark"][1][1] = ON
marks["party"] = ON                                                 # (bunting, balloons, a banner - all at once)
ep.cue(ON + 0.05, C.ta_da(), 0.6)
ep.cue(ON + 0.1, C.cymbal(), 0.4)
for k, (cx_, cy_) in enumerate(((300.0, 300.0), (700.0, 260.0), (1100.0, 300.0))):   # (confetti)
    spray(ON + 0.05, 2.2, cx_, cy_, (-260, 260), (-300, -60), n=22, size=7, seed=70 + k, grav=380.0,
          col=BALLOON_COLS[k + 1])
marks["toots"].append((ON + 0.1, ON + 0.9))                         # (Pidge's blower: TOOT)
later(pidge, ON).set(fly=1).wait(0.9).set(fly=0)
later(biscuit, ON).set(wag=1)
ep.cue(ON + 0.2, C.yip(2), 0.5)
later(bowly, ON).face(**F(A.ALARM, eye=1.8, smile=-0.3))
bowly.pose(0.3, "out", lift=90.0, arms="up").pose(0.3, "in", lift=0.0)   # (he jumps - and the party hat flies off)
marks["party_hat"][0][1] = ON + 0.15
fly(ON + 0.15, 0.9, (JOIN_X, SEAT_LOW - 330.0), (760.0 + 40.0, float(BASE - 92)), "party_hat", h=-160, spin=420)
marks["hat_on_biscuit"] = ON + 1.05                                 # (...onto Biscuit's head)
bowly.set(legs="sit").face(**F(A.BLISS, smile=1.0, eye=1.2)).wait(1.4)   # (...they REMEMBERED.)
waltzes.append((ON + 1.2, ON + 4.0))
react(ON + 1.4, bowly, 2.4, zoom=1.8, dy=-140.0, back=lambda tt: room_wide(tt, cut=True))
ep.cue(ON + 1.5, C.xylo_run(["C6", "E6", "G6", "C7"], step=0.07), 0.35)
marks["tears"] = (bowly.t - 0.4, bowly.t + 4.2)                     # (happy tears)
bowly.pose(0.3, arms="hold").face(**F(A.BLISS, smile=1.0, lid_l=0.85, lid_r=0.85)).wait(1.4)   # (hand on heart)
bowly.face(**F(A.BLISS, smile=1.0, lx=-10, ly=-8)).wait(0.8)        # (...the bunting... the banner...)
bowly.face(**F(A.BLISS, smile=1.0, lx=10, ly=-8)).wait(0.8)          # (...the balloons...)
bowly.pose(0.2, arms="down").wait(0.3)
# ---- Pidge: the balloon on the ceiling (POP)
CPOP = beats["...Pidge pops the ceiling balloon"] = bowly.t + 0.2
later(pidge, CPOP)
A.pidge_fly(ep, pidge, marks["ceiling"][1] + 30.0, 150.0, 0.8, -40)   # (up to it...)
pidge.set(facing=-1, fly=1).pose(0.12, "in", peck=1.0)                # (...peck -)
POP2 = pidge.t
marks["ceiling_pop"] = POP2
ep.cue(POP2, "pop-2.wav", 0.9)
ep.shake(POP2, 10, 0.3)
pidge.pose(0.14, "out", peck=0.0).set(fly=0)
A.pidge_fly(ep, pidge, 620.0, float(BASE + 52 - 260), 0.8, -20)      # (...and back down to the sofa)
pidge.set(facing=1)
later(bowly, POP2).face(**F(A.ALARM, eye=1.6)).pose(0.15, "out", lift=40.0).pose(0.2, "in", lift=0.0)   # (- BANG:
later(biscuit, POP2).pose(0.15, lift=30.0).pose(0.25, lift=0.0)                                          #  all jump)
later(bowly, POP2 + 0.6).face(**F(A.BLISS, smile=1.0)).wait(0.8)
# ---- the cake (off Biscuit's back, onto the side table)
CAKE2 = beats["the cake (on Biscuit's back)"] = bowly.t + 0.3
bowly.arc(0.4, JOIN_X + 40.0, float(BASE), -20, legs="stand", arms="down")
bowly.walk(760.0 - 120.0 - 100.0, speed=150)                        # (the cake sits at 640: hands on its plate)
bowly.set(facing=1).pose(0.3, arms="carry", bend=20.0)
cake_in[1] = bowly.t
marks["cake_carried"] = [bowly.t, None]                             # (lifted off his back...)
bowly.pose(0.3, bend=0.0, arms="carry")
marks["cake_wobble"] = (bowly.t, bowly.t + 1.3)                     # (...it wobbles - wobbles - whoa - phew)
ep.cue(bowly.t, C.boing(0.6, 140), 0.35)
bowly.face(**F(A.ALARM, eye=1.4)).pose(0.3, lean=-8.0).pose(0.3, lean=8.0).pose(0.3, lean=-4.0).pose(0.3, lean=0.0)
bowly.face(**F(A.BLISS, smile=0.8)).wait(0.3)
hold_walk(bowly, TABLE_HOME - 110.0, speed=110, arms="carry")       # (...carefully...)
bowly.set(facing=1, arms="carry").pose(0.3, bend=20.0)
marks["cake_carried"][1] = bowly.t
marks["cake_table"] = bowly.t                                       # (...onto the side table)
ep.cue(bowly.t, "tap.wav", 0.4)
bowly.pose(0.3, bend=0.0, arms="down")
later(biscuit, CAKE2 + 1.0).set(wag=1)
trot(biscuit, TABLE_HOME - 280.0, speed=120)
later(pidge, CAKE2 + 1.4)
A.pidge_fly(ep, pidge, TV_TOP[0], TV_TOP[1], 1.3, -60)              # (Pidge: up on top of the TV)
pidge.set(facing=-1)
chick_move(CAKE2 + 1.6, 1.4, (CHAISE_X, float(BASE + 52 - 140)), (TV_TOP[0] + 40.0, TV_TOP[1]), "fly",
           h=-60.0, where_="living")
room_right(bowly.t, cut=False, ease_s=1.0)
# ---- and they sing to him: Happy Birthday (the whole song, this time - and not on his own)
SING = beats["...they sing him Happy Birthday"] = max(bowly.t, pidge.t) + 0.3
song = ["G5", "G5", "A5", "G5", "C6", "B5", "G5", "G5", "A5", "G5", "D6", "C6"]
ep.cue(SING, C.xylo_run(song, step=0.34), 0.45)
waltzes.append((SING, SING + 4.6))
for k in range(len(song)):                                          # (Pidge's beak, keeping time; Biscuit, howling along)
    later(pidge, SING + 0.34 * k).pose(0.12, "in", peck=0.4).pose(0.14, "out", peck=0.0)
    if k % 3 == 2:
        ep.cue(SING + 0.34 * k, C.yip(1), 0.3)
later(biscuit, SING).set(wag=1)
chick_laughs(SING, 4.2)                                             # (the chick, bobbing along, beaming)
later(bowly, SING).set(facing=1).face(**F(A.BLISS, smile=1.0, lid_l=0.85, lid_r=0.85)).wait(0.6)
marks["tears3"] = (SING + 1.0, SING + 4.6)
bowly.pose(0.3, arms="hold").wait(3.2).pose(0.3, arms="down")        # (a hand on his heart, again)
# ---- the candles (and Biscuit, behind his back, at the cream)
CANDLES = beats["...the candles (and a lick of the cream)"] = bowly.t + 0.2
bowly.set(facing=-1)
A.from_pocket(ep, bowly, "matchbox", arms="hold")                   # (his back turned: matches...)
later(biscuit, CANDLES)
trot(biscuit, TABLE_HOME - 58.0, speed=150)                         # (...Biscuit tiptoes up to the cake -)
biscuit.set(facing=1)
LICK = biscuit.t
for k in range(2):                                                  # (- a jump, a lick; a jump, a lick)
    ep.cue(LICK + 0.18 + 0.36 * k, C.boop(600, 900, 0.1), 0.3)
    biscuit.pose(0.18, "out", lift=45.0).pose(0.18, "in", lift=0.0)
later(bowly, LICK + 0.5).set(facing=1).face(**F(A.ALARM, eye=1.4)).wait(0.4)   # (- caught)
for k in range(3):                                                  # (a wag of the finger...)
    bowly.pose(0.1, arms="reach").pose(0.1, arms="hold")
later(biscuit, bowly.t - 0.4)
trot(biscuit, TABLE_HOME - 300.0, speed=200)                        # (...and back he goes, wagging)
biscuit.set(wag=1)
bowly.face(**F(A.BLISS, smile=1.0)).wait(0.6)                       # (...oh, it's his birthday. Who cares.)
ep.cue(bowly.t, C.zip_up(0.12), 0.5)
bowly.set(prop="match_lit").pose(0.3, arms="reach", bend=15.0)
marks["candles"].append((bowly.t, "lit"))
ep.cue(bowly.t, "bell-ding.wav", 0.3)
bowly.pose(0.2, bend=0.0, arms="down").set(prop="")
bowly.face(**F(A.BLISS, smile=0.8, lid_l=1.0, lid_r=1.0)).wait(0.9)   # (eyes shut: a wish...)
for k in range(3):
    BLOW = bowly.t
    strength = (1.0, 1.4, 2.2)[k]
    bowly.face(**F(A.DETERMINED, smile=-0.2)).pose(0.25, "out", sx=1.0 + 0.04 * strength, bend=12.0)
    ep.cue(bowly.t, C.deflate(0.35 + 0.15 * k), 0.4 + 0.1 * k)       # (fffff...)
    bowly.pose(0.3, "in", sx=1.0, bend=6.0 + 4.0 * k)
    marks["candles"].append((bowly.t, "out"))
    if k < 2:
        bowly.face(**F(A.SMUG)).wait(0.5)
        marks["candles"].append((bowly.t, "lit"))                   # (...fwip: they're back)
        ep.cue(bowly.t, C.zip_up(0.15), 0.4)
        bowly.face(**F(A.ALARM, eye=1.4)).wait(0.6).pose(0.2, bend=0.0)
    else:
        SPLAT = bowly.t                                             # (...the third puff: the cream goes everywhere)
        marks["cream"] = SPLAT
        ep.cue(SPLAT, C.thwump(), 0.6)
        spray(SPLAT, 0.8, TABLE_HOME, float(TABLE_TOP - 60), (-420, 420), (-380, -100), n=26, size=10, seed=88,
              grav=700.0, col=(255, 250, 240))
        bowly.pose(0.2, bend=0.0).face(**F(A.DEADPAN, lid_l=0.5, lid_r=0.5)).wait(1.0)
        bowly.pose(0.25, arms="sip")                                # (a fingerful of the cream off his nose...)
        ep.cue(bowly.t, C.boop(300, 240, 0.25), 0.3)
        bowly.face(**F(A.BLISS, smile=1.0, lid_l=1.0, lid_r=1.0)).wait(0.8).pose(0.2, arms="down")   # (...mm.)
LAUGH = beats["...everybody laughs (him too)"] = bowly.t
pidge_laughs(LAUGH - 0.2, 1.6, back=lambda tt: room_right(tt, cut=True))
later(biscuit, LAUGH).set(wag=1)
ep.cue(LAUGH + 0.3, C.yip(3), 0.4)
later(bowly, LAUGH + 1.5).face(**F(A.BLISS, smile=1.0, lid_l=0.8, lid_r=0.8))
for k in range(4):                                                  # (and him: a real laugh)
    bowly.pose(0.12, "out", sy=1.04, lift=6.0).pose(0.12, "in", sy=1.0, lift=0.0)
ep.cue(LAUGH + 1.5, C.bird_laugh(1.0), 0.15)
# ---- musical chairs: everybody, this time
MCH = beats["...musical chairs (everybody, this time)"] = bowly.t + 0.3
A.from_pocket(ep, bowly, "remote", arms="reach")                    # (the remote - music!)
G1 = bowly.t
marks["tv"].append((G1, "music"))
ep.cue(G1, "click-soft.wav", 0.45)
room_wide(G1, cut=False, ease_s=0.8)
bowly.pose(0.2, arms="hold")
later(pidge, G1)
A.pidge_fly(ep, pidge, 900.0, float(BASE), 0.9, -40)                # (everybody down on the floor -)
pidge.set(facing=-1)
chick_move(G1 + 0.1, 0.9, (TV_TOP[0] + 40.0, TV_TOP[1]), (950.0, float(BASE)), "fly", h=-40.0, where_="living")
for k in range(4):                                                  # (a wiggle to the music, first)
    bowly.pose(0.2, "inout", lean=8.0, sy=0.97).pose(0.2, "inout", lean=-8.0, sy=1.0)
bowly.pose(0.15, lean=0.0)
MARCH = bowly.t
later(biscuit, MARCH + 0.3)
bowly.walk(430.0, speed=150, arms="hold")                           # (- round they go: him, Biscuit, Pidge, the chick)
trot(biscuit, 300.0, speed=150)
cx_ = 950.0
later(pidge, MARCH + 0.2)
for k in range(5):                                                  # (Pidge and the chick hop along behind)
    pidge.arc(0.6, pidge.st["x"] - 70.0, float(BASE), -30)
    chick_move(MARCH + 0.4 + 0.6 * k, 0.6, (cx_, float(BASE)), (cx_ - 60.0, float(BASE)), "fly", h=-24.0,
               where_="living")
    cx_ -= 60.0
STOP2 = max(bowly.t, biscuit.t, pidge.t)
galops.append((G1 + 0.2, STOP2))
later(bowly, STOP2).set(facing=1).pose(0.15, arms="reach")          # (click: the music stops -)
marks["tv"].append((STOP2 + 0.1, "off"))
ep.cue(STOP2 + 0.1, "click-soft.wav", 0.5)
silences.append((STOP2, STOP2 + 3.0))
later(biscuit, STOP2 + 0.15)
biscuit.arc(0.35, 290.0, float(BASE + 52 - 140), -40)               # (- Biscuit: the corner seat -)
later(pidge, STOP2 + 0.2)
A.pidge_fly(ep, pidge, 560.0, float(BASE + 52 - 128), 0.4, -40)     # (- Pidge: the long seat -)
chick_move(STOP2 + 0.25, 0.4, (cx_, float(BASE)), (782.0, float(BASE + 52 - 168)), "fly", h=-40.0, where_="living")
later(bowly, STOP2 + 0.25).set(facing=-1)
bowly.arc(0.4, 340.0, SEAT_LOW - 40.0, -60, legs="sit", arms="up")  # (- and Bowly dives for the join -)
ep.cue(bowly.t, C.boing(0.3, 260), 0.5)                             # (- BOING: Biscuit got there first -)
bowly.arc(0.7, 890.0, float(BASE), -200, legs="sit", arms="up")     # (- right across the room, onto the floor -
                                                                    #  clear of the sofa and everybody on it)
ep.cue(bowly.t, C.thwump(), 0.5)
bowly.pose(0.2, arms="down").face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.8)
LAUGH2 = beats["...he lost! (they all laugh - him too)"] = bowly.t
later(pidge, LAUGH2)
A.pidge_laugh(ep, pidge, 1.6)
chick_laughs(LAUGH2, 1.6)
later(biscuit, LAUGH2).set(wag=1)
ep.cue(LAUGH2 + 0.2, C.yip(3), 0.4)
later(bowly, LAUGH2 + 0.3).face(**F(A.BLISS, smile=1.0, lid_l=0.8, lid_r=0.8))
for k in range(5):                                                  # (and him: laughing, on the floor)
    bowly.pose(0.12, "out", sy=1.04, lift=6.0).pose(0.12, "in", sy=1.0, lift=0.0)
ep.cue(LAUGH2 + 0.4, C.bird_laugh(1.2), 0.15)
A.into_pocket(ep, bowly)                                            # (the remote, away)
A.stand_up(ep, bowly)
# ---- presents: Biscuit's
PRES = beats["presents: Biscuit's (a bone)"] = bowly.t + 0.2
bowly.walk(900.0, speed=160)                                        # (over by the lamp...)
bowly.set(facing=-1)
later(biscuit, PRES).set(facing=1, x=biscuit.st["x"] + 270.0)       # (Biscuit: round, on the seat -)
biscuit.arc(0.35, biscuit.st["x"] + 60.0, float(BASE), -30)         # (- down off the sofa -)
biscuit.pose(0.3, sniff=1.0).set(carry="present").pose(0.3, sniff=0.0)   # (- from under it: a present)
ep.cue(biscuit.t - 0.3, "drag-item.wav", 0.35)
trot(biscuit, 900.0 - 103.0 - 58.0, speed=160)
ep.cue(biscuit.t, C.yip(1), 0.4)
later(bowly, biscuit.t + 0.2)
A.pick_up(ep, bowly, 0.4)
later(biscuit, bowly.t).set(carry="")
bowly.set(prop="present").pose(0.3, "back", bend=0.0, sy=1.0, arms="carry").wait(0.3)
ep.cue(bowly.t, "paper-rip.wav", 0.5)
bowly.set(prop="bone").pose(0.25, arms="hold").face(**F(A.CONTENT, lx=-6)).wait(1.0)   # (...a bone. Thank you?)
bowly.face(**F(A.BLISS, smile=0.8)).pose(0.4, arms="reach", bend=20.0)   # (...he gives it back)
bowly.set(prop="").pose(0.3, bend=0.0, arms="down")
later(biscuit, bowly.t - 0.3).set(carry="bone", wag=1)
ep.cue(bowly.t, C.yip(2), 0.45)
biscuit.pose(0.3, lift=12.0).pose(0.3, lift=0.0).pose(0.3, lift=12.0).pose(0.3, lift=0.0)   # (happy dog)
# ---- the chick's: a card (it drew it)
CARD = beats["...the chick's: a card (a drawing)"] = bowly.t + 0.2
marks["chick_card"] = [CARD, None]
chick_move(CARD, 1.0, (782.0, float(BASE + 52 - 168)), (840.0, 420.0), "fly", h=-40.0, where_="living")
ep.cue(CARD + 0.2, C.tweet(2), 0.35)
later(bowly, CARD + 0.8).face(**F(A.CONTENT, lx=-6, ly=-6)).pose(0.3, arms="reach")
marks["chick_card"][1] = bowly.t
bowly.set(prop="card").pose(0.25, arms="hold")
ep.cue(bowly.t, "paper-shuffle.wav", 0.4)
DRAW = bowly.t + 0.1
marks["inserts"].append((DRAW, DRAW + 2.8, "drawing"))
bowly.wait(2.9).face(**F(A.BLISS, smile=1.0, lid_l=0.85, lid_r=0.85))
marks["tears2"] = (bowly.t, bowly.t + 2.4)
bowly.wait(1.2)
A.into_pocket(ep, bowly)                                            # (into his pocket. Next to his heart.)
chick_move(bowly.t, 0.8, (840.0, 420.0), (560.0, float(BASE + 52 - 260)), "fly", h=-30.0, where_="living")
# ---- the chick shows off: it can FLY now (Moving Day)
LOOPS = beats["...the chick shows off (it can FLY)"] = bowly.t + 1.0
pts_ = [(560.0, float(BASE + 52 - 260)), (900.0, 200.0), (1200.0, 340.0), (760.0, 160.0),
        (560.0, float(BASE + 52 - 260))]
for k in range(4):                                                  # (round the room: up, over, round, home)
    chick_move(LOOPS + 0.9 * k, 0.9, pts_[k], pts_[k + 1], "fly", h=-80.0, where_="living")
ep.cue(LOOPS, C.slide_whistle(800, 1600, 1.8), 0.3)
ep.cue(LOOPS + 1.8, C.slide_whistle(1600, 900, 1.8), 0.3)
ep.cue(LOOPS + 3.7, C.coo(2), 0.4)                                  # (Mum: proud)
room_wide(LOOPS, cut=False, ease_s=0.6)
later(bowly, LOOPS).face(**F(A.BLISS, smile=1.0, lx=8, ly=-8)).wait(1.2)
bowly.face(**F(A.BLISS, smile=1.0, lx=-8, ly=-10)).wait(1.2).face(**F(A.BLISS, smile=1.0, ly=-4)).wait(1.4)
for k in range(3):                                                  # (applause)
    ep.cue(bowly.t + 0.05, "tap.wav", 0.35)
    bowly.pose(0.12, arms="hold").pose(0.12, arms="carry")
# ---- Pidge's: THE BOWLER
HAT = beats["...Pidge's: THE BOWLER (from the nest)"] = bowly.t + 0.4
later(pidge, HAT).set(fly=0)
A.pidge_fly(ep, pidge, WX1 - 70.0, float(WY1 - 4), 0.9, -40)       # (to the window...)
pidge.set(facing=1).pose(0.12, "in", peck=1.0).pose(0.14, "out", peck=0.0)   # (...the latch...)
marks["window_open"] = pidge.t
ep.cue(pidge.t, C.creak(0.4), 0.4)
A.pidge_fly(ep, pidge, WX1 - 60.0, float(WY0 + 120), 0.5, -20)      # (...and out)
pidge.set(visible=0)
OUTW = pidge.t
chick_move(HAT + 0.4, 1.2, (560.0, float(BASE + 52 - 260)), (WX1 - 80.0, float(WY0 + 130)), "fly", h=-40.0,
           where_="living")
chick_at(HAT + 1.6, "hidden")
later(bowly, HAT + 0.4).set(facing=1).face(**F(A.CONTENT, lx=10, ly=-6)).wait(1.8)   # (...where did they go?)
BACK = max(OUTW, HAT + 1.6) + 1.4
BX = bowly.st["x"]
later(pidge, BACK).set(visible=1, x=WX1 - 60.0, y=float(WY0 + 120), facing=-1, fly=1)
A.pidge_fly(ep, pidge, BX, 280.0, 1.6, -30)                         # (- and back, the two of them, carrying it -)
chick_move(BACK, 1.6, (WX1 - 20.0, float(WY0 + 172)), (BX + 46.0, 332.0), "fly", h=-30.0, where_="living")
ep.cue(BACK, "whoosh-soft.wav", 0.4)
later(bowly, BACK + 0.4).face(**F(A.ALARM, eye=1.5, ly=-10)).wait(0.5)
bowly.pose(0.3, arms="tip").set(hat="none", prop="cosy_hand").pose(0.3, arms="carry")   # (the tea cosy: off)
PUT = later(pidge, max(pidge.t, bowly.t)).t
pidge.set(fly=1).pose(0.4, "inout", y=342.0).set(fly=0)             # (- down it goes, onto his head -)
chick_move(PUT, 0.4, (BX + 46.0, 332.0), (BX + 46.0, 394.0), "fly", where_="living")
ON_HEAD = PUT + 0.4
marks["bowler_carry"] = (BACK, ON_HEAD)
later(bowly, ON_HEAD).set(hat="on")                                 # (- on. Home at last.)
ep.cue(ON_HEAD, C.ta_da(), 0.45)
ep.cue(ON_HEAD + 0.2, C.xylo_run(["C5", "E5", "G5", "C6", "E6"], step=0.08), 0.45)
bowly.face(**F(A.BLISS, smile=1.0, lid_l=0.9, lid_r=0.9)).wait(1.2)
bowly.pose(0.3, arms="tip").pose(0.2, hat_lift=5.0).pose(0.2, hat_lift=0.0)   # (a wiggle: just so)
bowly.pose(0.3, arms="carry").wait(0.8)
react(ON_HEAD + 0.3, bowly, 2.8, zoom=2.0, dy=-170.0, back=lambda tt: room_right(tt, cut=True))
waltzes.append((ON_HEAD, ON_HEAD + 6.0))
A.pidge_fly(ep, pidge, TV_TOP[0], TV_TOP[1], 1.1, -50)              # (Pidge: back on the TV; the chick: the lamp shade)
pidge.set(fly=0, facing=-1)
chick_move(ON_HEAD + 0.1, 0.9, (BX + 46.0, 394.0), (SHADE[0] + 22.0, SHADE[1]), "fly", h=-30.0, where_="living")
# ---- the tea cosy, to the chick
COSY = beats["...the tea cosy goes to the chick"] = bowly.t + 0.2
bowly.walk(SHADE[0] + 22.0 - 110.0, speed=100, arms="carry")        # (to the lamp: a step to the side of it)
bowly.set(facing=1, arms="carry")
bowly.pose(0.35, arms="up")                                         # (up to the lamp shade...)
marks["chick_cosy"] = bowly.t                                       # (...on it goes: a perfect fit. Sort of.)
bowly.set(prop="").pose(0.3, arms="down")
ep.cue(marks["chick_cosy"], C.tweet(3), 0.4)
ep.cue(marks["chick_cosy"] + 0.3, C.coo(2), 0.35)
marks["chick_tip"].append((marks["chick_cosy"] + 0.6, marks["chick_cosy"] + 1.2))   # (a peek out from under it)
chick_laughs(marks["chick_cosy"] + 1.3, 1.0)
bowly.face(**F(A.BLISS, smile=1.0)).wait(2.2)
# ---- a hug
HUG = beats["...a hug"] = bowly.t + 0.2
later(biscuit, HUG).set(carry="")
trot(biscuit, bowly.st["x"] - 60.0, speed=160)
biscuit.set(wag=1)
later(bowly, biscuit.t - 0.4).set(facing=-1).pose(0.4, legs="kneel", arms="balance")
bowly.pose(0.4, arms="carry")                                       # (arms round him)
ep.cue(bowly.t, C.boop(400, 500, 0.4), 0.3)
later(pidge, bowly.t - 0.2)
A.pidge_fly(ep, pidge, bowly.st["x"] - 6.0, float(BASE - 330), 1.0, -40)   # (Pidge: onto his bowler)
pidge.set(facing=1)
bowly.face(**F(A.BLISS, smile=1.0, lid_l=1.0, lid_r=1.0)).wait(2.6)
waltzes.append((HUG, bowly.t + 1.0))
# ---- a photo (on a timer)
PHOTO = beats["the photo (on a timer)"] = bowly.t + 0.2
bowly.pose(0.4, legs="stand", arms="down")
later(pidge, PHOTO)
A.pidge_fly(ep, pidge, TV_TOP[0], TV_TOP[1], 1.0, -50)              # (Pidge: back on the TV, to watch)
pidge.set(facing=-1)
A.from_pocket(ep, bowly, "camera", arms="hold")                     # (a camera, from his pocket...)
room_right(bowly.t, cut=False, ease_s=1.0)
bowly.walk(CAM_X - 100.0, speed=180, arms="hold")
bowly.set(facing=1).pose(0.3, arms="reach")                         # (...on the TV stand...)
marks["camera_set"] = bowly.t
bowly.set(prop="").pose(0.15, arms="hold").pose(0.15, arms="reach")   # (...click: the timer -)
ep.cue(bowly.t, "click-soft.wav", 0.5)
ep.cue(bowly.t + 0.1, C.tick_tock(2, 0.2), 0.35)
RUN = bowly.t
later(biscuit, RUN + 0.2).set(wag=1)
BISC_X = biscuit.st["x"]
bowly.walk(1090.0, speed=320, arms="swing", rate=20)                # (- and back, quick - not quick enough:)
SNAP1 = bowly.t
bowly.set(legs="walk", phase=1.6, arms="swing", lean=12.0).face(**F(A.ALARM, eye=1.5))   # (FLASH: him, mid-dash;
marks["flash"].append(SNAP1)                                        #  Pidge still on the TV, nobody ready)
ep.cue(SNAP1, "click-sharp.wav", 0.8)
marks["photo"].append((SNAP1 + 0.15, SNAP1 + 1.8))
silences.append((SNAP1, SNAP1 + 1.8))
bowly.wait(1.8)
bowly.set(legs="stand", lean=0.0, arms="down").face(**F(A.DEADPAN, lid_l=0.6, lid_r=0.6)).wait(0.9)   # (...hm.)
ep.cue(bowly.t - 0.7, C.sad_trombone(), 0.25)
bowly.walk(CAM_X - 100.0, speed=200)                                # (back to the camera. Again. LONGER, this time -)
bowly.set(facing=1).pose(0.2, arms="reach").pose(0.15, arms="hold").pose(0.15, arms="reach")
ep.cue(bowly.t, "click-soft.wav", 0.5)
ep.cue(bowly.t + 0.1, C.tick_tock(6, 0.3), 0.35)
RUN2 = bowly.t
bowly.walk(GROUP_X, speed=360, arms="swing", rate=22)               # (- and RUN -)
bowly.set(facing=1)
later(pidge, RUN2 + 0.1)
A.pidge_fly(ep, pidge, GROUP_X - 4.0, float(BASE - 358), 1.0, -40)  # (- Pidge on his bowler -)
pidge.set(facing=1)
chick_move(RUN2 + 0.3, 0.8, (SHADE[0] + 22.0, SHADE[1]), (BISC_X + 22.0, float(BASE - 98)), "fly", h=-30.0,
           where_="living")                                         # (- the chick on Biscuit's head)
SNAP_T = max(bowly.t, RUN2 + 1.6) + 0.5
later(bowly, SNAP_T - 0.5).face(**F(A.BLISS, smile=1.0)).pose(0.3, arms="balance")   # (everybody: SMILE -)
marks["flash"].append(SNAP_T)
ep.cue(SNAP_T, "click-sharp.wav", 0.8)
ep.cue(SNAP_T + 0.05, C.cymbal(1.0), 0.3)
marks["photo"].append((SNAP_T + 0.15, SNAP_T + 3.6))                 # (the photo: 28 December - all of them)
silences.append((SNAP_T, SNAP_T + 3.6))
bowly.wait(3.6)
later(biscuit, SNAP_T + 3.0)
later(pidge, SNAP_T + 3.0)
# ---- the tip of the hat - and the tip of the cosy
TIP = beats["the tip of the hat (and the cosy)"] = bowly.t + 0.2
bowly.pose(0.3, arms="down")
ep.shot(TIP, "hold", cut=True, cx=GROUP_X - 40.0, cy=470.0, zoom=1.7)
later(pidge, TIP + 0.2)
A.pidge_fly(ep, pidge, GROUP_X + 110.0, float(BASE - 300), 0.6, -30)   # (off his bowler - it's needed)
pidge.set(facing=-1, fly=1)
later(bowly, TIP + 0.9)
A.tip_hat(ep, bowly)                                                # (to us: the bowler, back where it belongs)
CTIP = bowly.t + 0.3
marks["chick_tip"].append((CTIP, CTIP + 0.7))                        # (...and the chick tips its tea cosy back)
ep.cue(CTIP + 0.1, C.xylo_run(["G6", "C7"], step=0.09), 0.4)
later(bowly, CTIP + 0.9).face(**F(A.BLISS, smile=1.0, lx=-8)).wait(0.6)
for k in range(4):
    bowly.pose(0.12, "out", sy=1.04, lift=6.0).pose(0.12, "in", sy=1.0, lift=0.0)
chick_laughs(CTIP + 0.9, 1.4)
pidge.set(fly=0)
END = beats["end card"] = bowly.t + 0.6
TOTAL = END + 8.0
ep.cue(END, C.xylo_run(["C5", "E5", "G5", "C6", "E6", "G6", "C7"], step=0.08), 0.45)
ep.cue(END + 0.6, C.ta_da(), 0.45)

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
        lp = T.Pen(self.living_near)                                         # what never moves goes on the plate (so
        self.wall_poster(lp)                                                 #  a doorway's patch never hides it):
        lp.rect((SWITCH[0] - 9, SWITCH[1] - 14, SWITCH[0] + 9, SWITCH[1] + 14), (246, 242, 232), r=2, w=0)
        lp.rect((SWITCH[0] - 3, SWITCH[1] - 7, SWITCH[0] + 3, SWITCH[1] + 3), (200, 196, 186), r=1, w=0)
        sofa_piece(lp, "long", LONG_X)                                       # the poster, the switch, the sofa
        sofa_piece(lp, "chaise", CHAISE_X)
        tape_join(lp)
        self.home_far = S.paint_far(seed_sun=True)
        self.home_near = S.paint_home(ice=False, tall_door=True, fence=False)
        self.home_road = S.paint_road()
        self.street_far, self.street_near = S.paint_town_far(), S.paint_high_street()
        sp = T.Pen(self.street_near)                                         # (the bakery window: empty - SOLD OUT)
        sp.rect((1090, 380, 1320, 612), (204, 228, 244), r=6, w=0)
        sp.rect((1120, 430, 1290, 500), (214, 40, 48), r=6, w=0)
        sp.text((1205, 465), "SOLD OUT", 30, (255, 255, 255), stroke=0)
        for cx in (1150, 1260):                                              # (two empty cake stands)
            sp.rect((cx - 40, 600, cx + 40, 610), (250, 250, 250), r=3, w=0)
        LIVING_DOOR.plate, HOME_DOOR.plate = self.living_near, self.home_near
        BAKERY_DOOR.plate = self.street_near
        self.snow = S.Snowfall(40, seed=29)
        self.font_big = ImageFont.truetype(T.TITLE_FONT, 92)
        self.font_mid = ImageFont.truetype(T.TITLE_FONT, 40)
        self.font_ad = ImageFont.truetype(T.TITLE_FONT, int(58 * T.OUT_W / 1280))
        self.font_ad2 = ImageFont.truetype(T.TITLE_FONT, int(34 * T.OUT_W / 1280))
        self.font_cal = ImageFont.truetype(T.TITLE_FONT, int(150 * T.OUT_W / 1280))
        self.set_time(0.0)

    def set_time(self, t):
        w = where(t)
        scene_loc[0] = w
        if w == "home":
            self.far, self.near = self.home_far, self.home_near
            self.near_back, self.near_front = self.home_road, self.home_near
        elif w == "street":
            self.far, self.near = self.street_far, self.street_near
            self.__dict__.pop("near_back", None)
        else:
            self.far, self.near = self.living_far, self.living_near
            self.__dict__.pop("near_back", None)

    def draw_mid(self, p, t):
        return

    # ---- behind the characters
    def draw_dynamic(self, p, t):
        if scene_loc[0] == "home":
            S.draw_smoke(p, t)
            HOME_DOOR.draw_back(p, t)
            self.garden(p, t)
            return
        if scene_loc[0] == "street":
            BAKERY_DOOR.draw_back(p, t)
            return
        LIVING_DOOR.draw_back(p, t)
        self.calendar(p, t)
        x0, y0, x1, y1 = S.LIVING["screen"]
        p.rect((x0, y0, x1, y1), (26, 30, 36), r=4, w=0)
        if state_at(marks["tv"], t, "off") == "music":                       # (the TV: dancing music notes)
            p.rect((x0, y0, x1, y1), (60, 40, 110), r=4, w=0)
            for k in range(5):
                nx = x0 + 24 + 36 * k
                ny = (y0 + y1) / 2 + 22 * math.sin(t * 6 + k * 1.3)
                p.ell((nx - 9, ny - 6, nx + 7, ny + 6), (250, 214, 80), w=0)
                p.line([(nx + 6, ny), (nx + 6, ny - 34)], w=3, fill=(250, 214, 80))
        bt = marks["bag_table"]
        if bt is not None and bt <= t < (marks["bag_table_end"] or 1e9):     # (the bakery bag, on the side table)
            R.PROPS["candle_bag"](p, TABLE_HOME + 26.0, TABLE_TOP - 16.0, 1, t)
        cs = marks["camera_set"]
        if cs is not None and t >= cs:                                       # (the camera, on the TV stand)
            R.PROPS["camera"](p, CAM_X, float(BASE - 150 - 14), -1, t)
        wo = marks["window_open"]
        if wo is not None and t >= wo:                                       # (the window's right half, swung open)
            mx = (WX0 + WX1) / 2
            p.rect((mx + 5, WY0, WX1, WY1), (236, 242, 250), r=2, w=0)
            p.rect((mx + 5, WY1 - 70, WX1, WY1), (247, 249, 253), r=0, w=0)
            p.poly([(WX1, WY0 - 6), (WX1 + 38, WY0 + 20), (WX1 + 38, WY1 - 20), (WX1, WY1 + 6)], (150, 110, 80),
                   w=0)
            p.poly([(WX1 + 6, WY0 + 6), (WX1 + 30, WY0 + 26), (WX1 + 30, WY1 - 26), (WX1 + 6, WY1 - 6)],
                   (206, 226, 242), w=0)
        x = TABLE_HOME                                                       # the side table (with its drawer)
        p.rect((x - 40, BASE - 120, x + 40, BASE - 106), WOOD, r=4, w=0)
        p.rect((x - 6, BASE - 106, x + 6, BASE), (120, 84, 54), r=2, w=0)
        p.rect((x - 30, BASE - 106, x + 30, BASE - 92), (130, 90, 58), r=3, w=0)
        p.ell((x - 4, BASE - 103, x + 4, BASE - 95), (220, 190, 120), w=0)
        cs_ = marks["cupcake_seat"]
        if cs_ and cs_[0] <= t < (cs_[1] if cs_[1] is not None else 1e9):    # (his cupcake, on the seat beside him -
            R.PROPS["cupcake_candle"](p, JOIN_X + 84.0, SEAT_LOW - 30.0, 1, t)   #  behind whoever is in front of it)
        party = marks["party"] is not None and t >= marks["party"]
        if party:
            self.decorations(p, t)
            for bx, by, col in ((210.0, BASE - 260.0, 1), (LONG_X + 250.0, BASE - 250.0, 3)):   # (the chaise end - not
                self.balloon(p, bx, by - 120, 44, BALLOON_COLS[col], t, string_to=(bx, by + 40))   #  behind his head)
        ct = marks["cake_table"]
        if ct is not None and t >= ct:                                       # the cake, on the side table
            self.cake(p, TABLE_HOME, TABLE_TOP - 2.0, t)

    def wall_poster(self, p):
        x, y = 292.0, 389.0
        p.rect((x - 34, y - 44, x + 34, y + 44), (252, 250, 240), r=3, w=0)
        p.text((x, y - 28), "MY NEW YEAR", 9, (90, 90, 100), stroke=0)
        p.text((x, y - 6), "GET FIT!", 15, RED, stroke=0)
        p.ell((x - 10, y + 8, x + 10, y + 28), (250, 214, 176), w=0)
        p.text((x, y + 40), "...NEXT YEAR", 10, (50, 90, 200), stroke=0)

    def calendar(self, p, t):
        x, y = CAL_X, CAL_Y
        p.rect((x - 40, y - 50, x + 40, y + 50), (252, 250, 244), r=3, w=0)
        p.rect((x - 40, y - 50, x + 40, y - 28), (200, 44, 48), r=3, w=0)
        p.text((x, y - 39), "DEC", 13, (255, 255, 255), stroke=0)
        torn = marks["cal_torn"] is not None and t >= marks["cal_torn"]
        p.text((x, y + 6), "28" if torn else "27", 36, (40, 40, 48), stroke=0)
        if torn:
            p.ell((x - 30, y - 22, x + 30, y + 32), (214, 40, 52), w=3)
            p.text((x, y + 40), "MY BIRTHDAY!", 9, (214, 40, 52), stroke=0)

    def balloon(self, p, x, y, r, col, t, string_to=None, squash=1.0):
        wob = 3 * math.sin(t * 2.1 + x * 0.01)
        if string_to:
            p.line([(x + wob, y + r * 1.15), string_to], w=2, fill=(90, 90, 100))
        p.ell((x - r + wob, y - r * 1.15 * squash, x + r + wob, y + r * 1.15), col, w=0)
        p.ell((x - r * 0.45 + wob, y - r * 0.7, x - r * 0.15 + wob, y - r * 0.25), (255, 255, 255), w=0)
        p.poly([(x - 5 + wob, y + r * 1.15 + 6), (x + 5 + wob, y + r * 1.15 + 6), (x + wob, y + r * 1.15 - 2)], col,
               w=0)

    def cake(self, p, x, y, t):
        """Biscuit and Pidge's cake: three tiers, cream - and three candles (trick ones)."""
        cream = marks["cream"] is not None and t >= marks["cream"]
        p.ell((x - 62, y - 6, x + 62, y + 8), (250, 250, 250), w=0)
        for hw, y0, y1, col in ((50, -44, -2, (250, 214, 226)), (37, -80, -44, (255, 240, 214)),
                                (25, -108, -80, (250, 214, 226))):
            p.rect((x - hw, y + y0, x + hw, y + y1), col, r=6, w=0)
            if not cream:
                p.rect((x - hw, y + y0 - 4, x + hw, y + y0 + 6), (255, 252, 246), r=5, w=0)
        for k, dx in enumerate((-12, 0, 12)):                                # (dog biscuits and birdseed on top)
            p.rect((x + dx - 2, y - 140, x + dx + 3, y - 108), (120, 170, 230), r=1, w=0)
            state = state_at(marks["candles"], t, "none")
            if state == "lit":
                flame(p, x + dx + 0.5, y - 144, t + k, 0.8)
            elif state == "out":
                p.line([(x + dx, y - 146), (x + dx + 4, y - 170)], w=2, fill=(170, 170, 180))   # (a wisp of smoke)

    def decorations(self, p, t):
        """The party: bunting across the wall, a banner, balloons by the lamp."""
        pts = [(170.0, 330.0), (460.0, 380.0), (760.0, 330.0), (1150.0, 380.0), (1290.0, 330.0)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            p.line([(ax, ay), ((ax + bx) / 2, max(ay, by) + 26), (bx, by)], w=3, fill=(120, 110, 100))
            n = int(abs(bx - ax) // 46)
            for k in range(n):
                u = (k + 0.5) / n
                fx = ax + (bx - ax) * u
                fy = ay + (by - ay) * u + 26 * math.sin(math.pi * u)
                p.poly([(fx - 14, fy), (fx + 14, fy), (fx, fy + 30)], BALLOON_COLS[k % len(BALLOON_COLS)], w=0)
        p.rect((560.0, 232.0, 900.0, 282.0), (250, 214, 80), r=6, w=0)        # the banner
        p.text((730.0, 258.0), "HAPPY BIRTHDAY!", 30, (200, 44, 48), stroke=0)
        for k, (bx, col) in enumerate(((930.0, 0), (990.0, 1), (1240.0, 4))):  # (balloons by the lamp and the TV)
            self.balloon(p, bx, 300.0 + 30 * (k % 2), 40, BALLOON_COLS[col], t, string_to=(bx + 20, 470.0))

    def garden(self, p, t):
        """The red fence (Painting the Fence), the candy-cane lamp post, the tin lid on top; the old sofa on the
        pavement has gone (the bin men came)."""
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

    def ground(self, p, t):
        en = marks["envelope"]
        if en is not None and en[0] <= t < (en[1] if en[1] is not None else 1e9):   # (the post: one envelope)
            R.PROPS["envelope"](p, MAT_X, float(BASE - 8), 1, t)
        cr = marks["crumbs"]
        if cr is not None and t >= cr[0] + 0.6:                              # (the crumbs Pidge never touched)
            rnd = random.Random(12)
            for _ in range(9):
                fx = cr[1] + rnd.uniform(-50, 50)
                p.ell((fx - 3, BASE - 4, fx + 3, BASE + 2), (214, 170, 110), w=0)

    def street_ground(self, p, t):
        """The high street pavement: two banana peels (the second one goes flying)."""
        R.PROPS["peel"](p, PEEL1, float(BASE - 4), 1, t)
        if marks["peel2_gone"] is None or t < marks["peel2_gone"]:
            R.PROPS["peel"](p, PEEL2, float(BASE - 4), -1, t)

    def party_hat(self, p, t, bs):
        """His paper party hat (over the tea cosy) - its elastic, and the snow that piles up on it as he waits."""
        hx, hy, hr = head(bs)
        door = {"home": HOME_DOOR, "street": BAKERY_DOOR}.get(scene_loc[0], LIVING_DOOR)
        if door.occupied(t) and abs(bs["x"] - door.cx) < 30.0:
            return                          # (in a doorway: the frame hides it, with the rest of him above the opening)
        for t0, t1 in marks["party_hat"]:
            if bs["visible"] and t0 <= t < (t1 if t1 is not None else 1e9):
                base = hy - 112.0
                p.poly([(hx - 26, base), (hx + 26, base), (hx + 4, base - 84)], (70, 140, 230), w=0)
                for k in range(3):
                    yy = base - 8 - 24 * k
                    hw = 22 - 7 * k
                    p.line([(hx + 1.5 * k - hw, yy), (hx + 1.5 * k + hw, yy)], w=5, fill=(250, 214, 80))
                p.ell((hx - 5, base - 96, hx + 13, base - 78), (250, 214, 80), w=0)
                el = marks["elastic"]
                if el and el[0] <= t < el[1]:                                # (the elastic, stretched under his chin)
                    p.line([(hx - 20, base), (hx, hy + hr + 30), (hx + 20, base)], w=2, fill=(240, 240, 240))
                sc = marks["snowcap"]
                if sc and sc[0] <= t < sc[1]:                                # (snow, piling up on it)
                    k = (t - sc[0]) / (sc[1] - sc[0])
                    r = 6 + 34 * k
                    p.ell((hx + 4 - r, base - 96 - r * 0.9, hx + 4 + r, base - 86 + r * 0.3), (250, 252, 255), w=0)
                    p.ell((hx - 30 * k - 16, base - 8 - 10 * k, hx + 30 * k + 20, base + 6), (250, 252, 255), w=0)

    def chick(self, p, t, w):
        laughing = any(t0 <= t < t1 for t0, t1 in marks["chick_laugh"])
        cosy = marks["chick_cosy"] is not None and t >= marks["chick_cosy"]
        tip = 0.0
        for t0, t1 in marks["chick_tip"]:
            if t0 <= t < t1:
                tip = 22.0 * math.sin(math.pi * (t - t0) / (t1 - t0))
        for t0, t1, x0, y0, x1, y1, h, kind, wh in marks["chick_moves"]:
            if t0 <= t < t1:
                if wh != w:
                    return
                k = (t - t0) / (t1 - t0)
                if kind == "fall":
                    k = k * k
                elif kind == "fly":
                    k = smooth01(k)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + h * 4 * k * (1 - k)
                draw_chick(p, x, y, t, flap=kind != "fall", tumble=(720.0 * k if kind == "fall" else 0.0), cosy=cosy)
                cd = marks["chick_card"]
                if cd and cd[0] <= t < (cd[1] if cd[1] is not None else 1e9):   # (its card, in its beak)
                    R.PROPS["card"](p, x + 4, y - 2, 1, t)
                return
        place = state_at(sorted(marks["chick"], key=lambda e: e[0]), t, "hidden")
        if place == "lamp" and w == "home":
            draw_chick(p, CHICK_LAMP[0], CHICK_LAMP[1], t, laughing)
        elif place == "window" and w == "living":
            draw_chick(p, CHICK_IN[0], CHICK_IN[1], t, laughing)
        elif isinstance(place, tuple) and place[2] == w:
            draw_chick(p, place[0], place[1], t, laughing, cosy=cosy, tip=tip)
            cd = marks["chick_card"]
            if cd and cd[0] <= t < (cd[1] if cd[1] is not None else 1e9):   # (its card, in its beak)
                R.PROPS["card"](p, place[0] + 4, place[1] - 2, 1, t)

    # ---- in front of the characters
    def draw_front(self, p, t):
        w = scene_loc[0]
        bs = bowly.state_at(t)
        bsc = biscuit.state_at(t)
        for t0, t1 in marks["cake_back"]:                                   # (the cake, on Biscuit's back - before the
            if t0 <= t < (t1 if t1 is not None else 1e9) and bsc["visible"]:  #  door: in a doorway it is hidden with him)
                fc = 1 if bsc["facing"] >= 0 else -1
                R.PROPS["cake"](p, bsc["x"] - 120 * fc * bsc["sx"], bsc["y"] - 66 * bsc["sy"], fc, t)
        if w == "home":
            HOME_DOOR.draw_front(p, t)
            self.ground(p, t)
        elif w == "street":
            BAKERY_DOOR.draw_front(p, t)
            bd = marks["bisc_door"]
            if bd and bd[0] <= t < bd[1]:            # (only Biscuit is in the doorway: Bowly, out on the pavement by the
                bowly.draw(p, t)                     #  window, stays in front of it all - not patched out with him)
            self.street_ground(p, t)
        else:
            LIVING_DOOR.draw_front(p, t)
            self.living_front(p, t, bs)
        self.party_hat(p, t, bs)
        self.chick(p, t, w)
        ps = pidge.state_at(t)
        for t0, t1, n in marks["pidge_balloons"]:                           # (Pidge's balloons, on strings)
            if t0 <= t < t1 and ps["visible"]:
                hx, hy = pidge_head(ps)
                for k in range(n):
                    bx = hx - 30 + 30 * k
                    self.balloon(p, bx, hy - 150 - 20 * (k % 2), 30, BALLOON_COLS[k], t, string_to=(hx, hy + 6))
        for t0, t1, x0, y0, x1, y1, hh, spin, prop, wh in marks["flyers"]:   # things in the air
            if t0 <= t < t1 and wh == w:
                k = (t - t0) / (t1 - t0)
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k + hh * 4 * k * (1 - k)
                if prop == "cal_page":
                    p.rotate(x, y, spin * k)
                    p.rect((x - 36, y - 30, x + 36, y + 30), (252, 250, 244), r=2, w=0)
                    p.text((x, y), "27", 26, (40, 40, 48), stroke=0)
                    p.rotate(0, 0, 0)
                else:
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

    def living_front(self, p, t, bs):
        """His party hat (and its elastic), the balloons (being blown, rocketing, on the ceiling, limp, BANG), soot,
        the cake on Biscuit's back / in his hands, the bowler on its way, the cream."""
        hx, hy, hr = head(bs)
        hb = marks["hat_on_biscuit"]
        if hb is not None and t >= hb:                                       # (the party hat, now Biscuit's)
            b = biscuit.state_at(t)
            if b["visible"]:
                fc = 1 if b["facing"] >= 0 else -1
                bx, by = b["x"] + 16 * fc, b["y"] - 98
                p.poly([(bx - 20, by + 6), (bx + 20, by + 6), (bx + 3, by - 58)], (70, 140, 230), w=0)
                p.ell((bx - 3, by - 68, bx + 11, by - 54), (250, 214, 80), w=0)
        for b0, b1, size, col, n, gone in marks["balloon_blow"]:            # (a balloon at his mouth, growing)
            if b0 <= t < (gone if gone is not None else 1e9) and bs["visible"]:
                fc = 1 if bs["facing"] >= 0 else -1
                mx, my = mouth(bs)
                k = 1.0 if b1 is None or t >= b1 else smooth01((t - b0) / max(0.01, b1 - b0))
                r = 8 + (size / 2 - 8) * k
                p.ell((mx + 6 * fc - (0 if fc > 0 else 2 * r), my - r, mx + 6 * fc + (2 * r if fc > 0 else 0), my + r),
                      col, w=0)
                p.ell((mx + (6 + r * 0.5) * fc - 6, my - r * 0.6, mx + (6 + r * 0.5) * fc + 4, my - r * 0.3),
                      (255, 255, 255), w=0)
        rk = marks["rocket"]
        if rk and rk[0] <= t < rk[1]:                                        # (PFFFRRRT: round the room)
            k = (t - rk[0]) / (rk[1] - rk[0])
            path = [(rk[2], rk[3]), (1250.0, 160.0), (1420.0, 380.0), (1000.0, 100.0), (640.0, 320.0),
                    (900.0, 220.0), (bs["x"] + 50.0, hy + 10.0)]
            seg = min(len(path) - 2, int(k * (len(path) - 1)))
            u = k * (len(path) - 1) - seg
            (ax, ay), (bx, by) = path[seg], path[seg + 1]
            x, y = ax + (bx - ax) * u, ay + (by - ay) * u
            r = 60 * (1 - 0.75 * k)
            p.rotate(x, y, k * 1440)
            p.ell((x - r, y - r * 1.2, x + r, y + r * 1.2), BALLOON_COLS[0], w=0)
            p.rotate(0, 0, 0)
        lm = marks["limp"]
        if lm and t >= lm[0]:                                                # (and there it lies)
            p.ell((lm[1] - 14, BASE - 10, lm[1] + 14, BASE + 2), BALLOON_COLS[0], w=0)
        ce = marks["ceiling"]
        cp = marks["ceiling_pop"]
        if ce and t >= ce[0] and (cp is None or t < cp):                     # (up it floats - and stays)
            k = smooth01((t - ce[0]) / 1.4)
            x, y = ce[1], (BASE - 330.0) + (60.0 - (BASE - 330.0)) * k
            p.line([(x, y + 60), (x + 10 * math.sin(t * 2), y + 260)], w=2, fill=(90, 90, 100))
            self.balloon(p, x, y, 52, BALLOON_COLS[1], t)
        if cp is not None and cp <= t < cp + 0.3:                            # (- until Pidge's beak: POP)
            k = (t - cp) / 0.3
            for a in range(8):
                ang = a * math.pi / 4
                p.line([(ce[1] + (30 + 50 * k) * math.cos(ang), 60 + (30 + 50 * k) * math.sin(ang)),
                        (ce[1] + (60 + 90 * k) * math.cos(ang), 60 + (60 + 90 * k) * math.sin(ang))], w=5,
                       fill=(250, 214, 80))
        sb = marks["sad_blow"]
        if sb and sb[0] <= t < sb[1] and bs["visible"]:                      # (pfweee: half out - and a droop)
            fc = 1 if bs["facing"] >= 0 else -1
            mx, my = mouth(bs)
            e = math.sin(math.pi * min(1.0, (t - sb[0]) / (sb[1] - sb[0]) * 1.6))
            ln = 14 + 34 * e
            p.line([(mx + 16 * fc, my), (mx + (16 + ln * 0.6) * fc, my + 4), (mx + (16 + ln) * fc, my + 30 * e)],
                   w=9, fill=(66, 130, 200))
        for tm in (marks["tears"], marks["tears2"], marks["tears3"]):        # (happy tears)
            if tm and tm[0] <= t < tm[1] and bs["visible"]:
                for ex, ey in eyes(bs):
                    k = ((t - tm[0]) * 1.3) % 1.0
                    ty = ey + 18 + 40 * k
                    p.ell((ex - 4, ty - 6, ex + 4, ty + 6), (130, 190, 250), w=0)
        po = marks["pop"]
        if po and po <= t < po + 0.35:                                       # (BANG)
            mx, my = mouth(bs)
            k = (t - po) / 0.35
            for a in range(10):
                ang = a * math.pi / 5
                r0, r1 = 40 + 80 * k, 80 + 140 * k
                p.line([(mx + r0 * math.cos(ang), my + r0 * math.sin(ang)),
                        (mx + r1 * math.cos(ang), my + r1 * math.sin(ang))], w=6, fill=(250, 214, 80))
        for s0, s1 in marks["soot"]:                                         # (soot on his face)
            if s0 <= t < s1 and bs["visible"]:
                rnd = random.Random(5)
                for _ in range(16):
                    ox, oy = rnd.uniform(-48, 48), rnd.uniform(-30, 46)
                    rr = rnd.uniform(6, 13)
                    p.ell((hx + ox - rr, hy + oy - rr, hx + ox + rr, hy + oy + rr), (50, 46, 52), w=0)
        cc = marks["cake_carried"]
        if cc and cc[0] <= t < (cc[1] if cc[1] is not None else 1e9) and bs["visible"]:   # (in his hands)
            hx2, hy2 = hand(bs, t)
            cw_ = marks["cake_wobble"]
            wob = 0.0
            if cw_ and cw_[0] <= t < cw_[1]:                                 # (wobble... wobble...)
                u = (t - cw_[0]) / (cw_[1] - cw_[0])
                wob = 14.0 * (1 - u) * math.sin(u * 18)
            cx2 = hx2 - 10 * (1 if bs["facing"] >= 0 else -1)
            if abs(wob) > 0.5:
                p.rotate(cx2, hy2 + 6, wob)
            R.PROPS["cake"](p, cx2, hy2 + 6, 1, t)
            if abs(wob) > 0.5:
                p.rotate(0, 0, 0)
        bc = marks["bowler_carry"]
        if bc and bc[0] <= t < bc[1]:                                        # (the bowler, in Pidge's feet - the chick
            ps = pidge.state_at(t)                                           #  holding the other side of the brim)
            R._hat(p, ps["x"], ps["y"] + 52, R.BOWLY_COLORS)
        cr = marks["cream"]
        if cr is not None and cr <= t < cr + 9.0:                            # (cream: on his face, Pidge, Biscuit)
            rnd = random.Random(9)
            for _ in range(7):
                ox, oy = rnd.uniform(-46, 46), rnd.uniform(-20, 40)
                rr = rnd.uniform(7, 12)
                p.ell((hx + ox - rr, hy + oy - rr, hx + ox + rr, hy + oy + rr), (255, 252, 244), w=0)
        for t0, t1 in marks["toots"]:                                        # (Pidge's blower: TOOT)
            if t0 <= t < t1:
                ps = pidge.state_at(t)
                if ps["visible"]:
                    fc = 1 if ps["facing"] >= 0 else -1
                    px_, py_ = pidge_head(ps)
                    e = math.sin(math.pi * (t - t0) / (t1 - t0))
                    ln = 20 + 60 * e
                    p.line([(px_ + 30 * fc, py_ + 4), (px_ + (30 + ln) * fc, py_)], w=9, fill=(66, 130, 200))

    # ---- on the output frame: snow outside, the darkness, inserts, titles
    def to_screen(self, t, x, y):
        cx, cy, z = ep.shot_at(t)
        cw, ch = 1600.0 / z, 900.0 / z
        x0 = min(max(cx - cw / 2, 0.0), 1600.0 - cw)
        y0 = min(max(cy - ch / 2, 0.0), 900.0 - ch)
        return (x - x0) * z * T.OUT_W / 1600.0, (y - y0) * z * T.OUT_H / 900.0, z * T.OUT_W / 1600.0

    def dark_level(self, t):
        if where(t) != "living":
            return 0.0
        lvl = 0.0
        for tt, level, ramp in sorted(marks["dark"]):
            if t < tt:
                break
            k = 1.0 if ramp <= 0 else min(1.0, (t - tt) / ramp)
            lvl = lvl + (level - lvl) * k
        return lvl

    def darkness(self, out, t):
        a = self.dark_level(t)
        if a <= 0.01:
            return
        W, H = out.size
        mask = Image.new("L", (W, H), int(255 * a))
        md = ImageDraw.Draw(mask)
        for t0, t1, *who in marks["eyes_dark"]:
            if not (t0 <= t < (t1 if t1 is not None else 1e9)):
                continue
            pts = []
            if not who:
                bs = bowly.state_at(t)
                if bs["visible"]:
                    pts += [(ex, ey, 10.0) for ex, ey in eyes(bs)]
            else:
                b = biscuit.state_at(t)
                if b["visible"]:
                    fc = 1 if b["facing"] >= 0 else -1
                    pts.append((b["x"] + 22 * fc, b["y"] - 80, 8.0))
                ps = pidge.state_at(t)
                if ps["visible"]:
                    phx, phy = pidge_head(ps)
                    pts.append((phx, phy - 4, 7.0))
                place = state_at(sorted(marks["chick"], key=lambda e: e[0]), t, "hidden")
                if isinstance(place, tuple) and place[2] == "living":
                    pts += [(place[0] - 5, place[1] - 18, 4.0), (place[0] + 5, place[1] - 18, 4.0)]
            for ex, ey, rr in pts:
                sx, sy, sc = self.to_screen(t, ex, ey)
                r = rr * sc
                md.ellipse((sx - r, sy - r * 1.2, sx + r, sy + r * 1.2), fill=0)
        for t0, t1 in marks["door_light"]:                                     # (the hall light, through the door)
            if t0 <= t < t1:
                k = min(1.0, (t - t0) / 0.4, (t1 - t) / 0.4)
                x0, y0, x1, y1 = S.LIVING["door"]
                a0 = self.to_screen(t, x0, y0)
                a1 = self.to_screen(t, x1, y1)
                md.rectangle((a0[0], a0[1], a1[0], a1[1]), fill=int(255 * a * (1 - 0.8 * k)))
                f0 = self.to_screen(t, x1, BASE)
                f1 = self.to_screen(t, x1 + 520, BASE + 60)
                md.polygon([(a0[0], f0[1]), (a1[0], f0[1]), (f1[0], f1[1]), (a0[0] + (f1[0] - a1[0]) * 0.4, f1[1])],
                           fill=int(255 * a * (1 - 0.45 * k)))
        out.paste(Image.composite(Image.new("RGB", (W, H), NIGHT), out, mask))

    def calendar_insert(self, d):
        W, H = T.OUT_W, T.OUT_H
        s = W / 1280.0
        d.rectangle((0, 0, W, H), fill=(60, 66, 90))
        d.rectangle((W / 2 - 300 * s, 30 * s, W / 2 + 300 * s, H - 30 * s), fill=(252, 250, 244))
        d.rectangle((W / 2 - 300 * s, 30 * s, W / 2 + 300 * s, 140 * s), fill=(200, 44, 48))
        d.text((W / 2, 86 * s), "DECEMBER", font=self.font_ad, fill=(255, 255, 255), anchor="mm")
        d.ellipse((W / 2 - 170 * s, 170 * s, W / 2 + 170 * s, 480 * s), outline=(214, 40, 52), width=int(10 * s))
        d.text((W / 2, 330 * s), "28", font=self.font_cal, fill=(40, 40, 48), anchor="mm")
        d.text((W / 2, 560 * s), "MY BIRTHDAY!", font=self.font_ad, fill=(214, 40, 52), anchor="mm")
        bx, by = W / 2 + 230 * s, 590 * s                                    # (a little doodle: a cake, a candle)
        d.rectangle((bx - 40 * s, by - 30 * s, bx + 40 * s, by + 20 * s), fill=(250, 214, 226))
        d.rectangle((bx - 4 * s, by - 70 * s, bx + 4 * s, by - 30 * s), fill=(120, 170, 230))
        d.ellipse((bx - 8 * s, by - 92 * s, bx + 8 * s, by - 68 * s), fill=(255, 190, 60))

    def flyer_insert(self, d):
        W, H = T.OUT_W, T.OUT_H
        s = W / 1280.0
        d.rectangle((0, 0, W, H), fill=(60, 66, 90))
        d.rectangle((W / 2 - 380 * s, 40 * s, W / 2 + 380 * s, H - 40 * s), fill=(246, 244, 236))
        d.rectangle((W / 2 - 340 * s, 70 * s, W / 2 + 340 * s, 180 * s), fill=(200, 40, 44))
        d.text((W / 2, 125 * s), "SOFA SALE!", font=self.font_ad, fill=(255, 255, 255), anchor="mm")
        d.text((W / 2, 250 * s), "BUY ONE", font=self.font_ad, fill=(200, 40, 44), anchor="mm")
        d.text((W / 2, 330 * s), "GET ONE FREE!", font=self.font_ad, fill=(200, 40, 44), anchor="mm")
        bx, by = W / 2, 560 * s
        for k in (-1, 1):
            cx = bx + k * 150 * s
            d.rounded_rectangle((cx - 120 * s, by - 70 * s, cx + 120 * s, by - 20 * s), radius=int(12 * s),
                                fill=NEW_COL)
            d.rounded_rectangle((cx - 130 * s, by - 34 * s, cx + 130 * s, by + 8 * s), radius=int(10 * s),
                                fill=tuple(int(v * 0.86) for v in NEW_COL))

    def drawing_insert(self, d):
        """The chick's card: a crayon drawing of the four of them (and a cake)."""
        W, H = T.OUT_W, T.OUT_H
        s = W / 1280.0
        d.rectangle((0, 0, W, H), fill=(60, 66, 90))
        d.rectangle((W / 2 - 380 * s, 40 * s, W / 2 + 380 * s, H - 40 * s), fill=(250, 238, 140))
        d.text((W / 2, 110 * s), "HAPPY BIRTHDAY", font=self.font_ad, fill=(214, 62, 72), anchor="mm")
        gy = 520 * s                                                         # (wobbly crayon figures on the grass)
        d.line([(W / 2 - 340 * s, gy), (W / 2 + 340 * s, gy)], fill=(90, 170, 90), width=int(8 * s))
        bx = W / 2 - 140 * s                                                 # (him: a round red coat, a black hat)
        d.ellipse((bx - 70 * s, gy - 190 * s, bx + 70 * s, gy - 30 * s), outline=(220, 60, 60), width=int(8 * s))
        d.ellipse((bx - 45 * s, gy - 290 * s, bx + 45 * s, gy - 200 * s), outline=(230, 170, 130), width=int(7 * s))
        d.rectangle((bx - 40 * s, gy - 330 * s, bx + 40 * s, gy - 290 * s), outline=(40, 40, 60), width=int(7 * s))
        d.line([(bx - 60 * s, gy - 292 * s), (bx + 60 * s, gy - 292 * s)], fill=(40, 40, 60), width=int(7 * s))
        for dx in (-30, 30):
            d.line([(bx + dx * s, gy - 30 * s), (bx + dx * s, gy)], fill=(40, 40, 60), width=int(7 * s))
        dx0 = W / 2 + 40 * s                                                 # (Biscuit: long and brown)
        d.rectangle((dx0, gy - 70 * s, dx0 + 220 * s, gy - 30 * s), outline=(150, 90, 50), width=int(8 * s))
        d.ellipse((dx0 + 200 * s, gy - 110 * s, dx0 + 260 * s, gy - 60 * s), outline=(150, 90, 50), width=int(7 * s))
        for lx in (dx0 + 20 * s, dx0 + 190 * s):
            d.line([(lx, gy - 30 * s), (lx, gy)], fill=(150, 90, 50), width=int(7 * s))
        px_, py_ = W / 2 + 120 * s, gy - 260 * s                             # (Pidge, up in the sky)
        d.ellipse((px_ - 50 * s, py_ - 30 * s, px_ + 50 * s, py_ + 30 * s), outline=(130, 140, 160), width=int(7 * s))
        d.line([(px_ - 40 * s, py_), (px_, py_ - 50 * s), (px_ + 40 * s, py_)], fill=(130, 140, 160), width=int(6 * s))
        cx_, cy_ = W / 2 + 260 * s, gy - 300 * s                             # (and the chick: big as anyone)
        d.ellipse((cx_ - 40 * s, cy_ - 40 * s, cx_ + 40 * s, cy_ + 40 * s), outline=(240, 190, 40), width=int(8 * s))
        d.ellipse((cx_ - 8 * s, cy_ - 12 * s, cx_ + 2 * s, cy_ - 2 * s), fill=(40, 40, 60))
        kx = W / 2 - 300 * s                                                 # (a cake with a candle)
        d.rectangle((kx - 40 * s, gy - 70 * s, kx + 40 * s, gy - 10 * s), outline=(230, 130, 160), width=int(7 * s))
        d.line([(kx, gy - 70 * s), (kx, gy - 110 * s)], fill=(90, 140, 230), width=int(6 * s))
        d.ellipse((kx - 9 * s, gy - 132 * s, kx + 9 * s, gy - 110 * s), fill=(255, 190, 60))

    def photo(self, out, t):
        """The photo on the timer: a white flash, then the picture, framed, with the date."""
        for fl in marks["flash"]:
            if fl <= t < fl + 0.35:
                k = (t - fl) / 0.35
                out.paste(Image.blend(out, Image.new("RGB", out.size, (255, 255, 255)), 0.95 * (1 - k)))
        if any(p0 <= t < p1 for p0, p1 in marks["photo"]):
            W, H = out.size
            d = ImageDraw.Draw(out)
            b = int(26 * W / 1280)
            d.rectangle((0, 0, W, b), fill=(252, 252, 248))
            d.rectangle((0, H - 3 * b, W, H), fill=(252, 252, 248))
            d.rectangle((0, 0, b, H), fill=(252, 252, 248))
            d.rectangle((W - b, 0, W, H), fill=(252, 252, 248))
            d.text((W - 4 * b, H - 1.5 * b), "28 DEC", font=self.font_ad2, fill=(200, 120, 60), anchor="mm")

    def overlay(self, out, t):
        self.darkness(out, t)
        self.photo(out, t)
        d = ImageDraw.Draw(out)
        if scene_loc[0] in ("home", "street"):
            self.snow.draw(d, t)
        for i0, i1, kind in marks["inserts"]:
            if i0 <= t < i1:
                {"calendar": self.calendar_insert, "flyer": self.flyer_insert,
                 "drawing": self.drawing_insert}[kind](d)
        if t < INTRO:
            self.ident(d, t)
        elif t < TITLE_END:
            T.title_card(out, "MR. BOWLY", "Bowly's Birthday", (t - INTRO) / 0.5)
        if t >= END:
            T.title_card(out, "MR. BOWLY", "The End of Season 1", (t - END) / 0.5)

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
