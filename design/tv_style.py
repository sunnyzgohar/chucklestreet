"""Design exploration: Mr. Bowly, Pidge and Biscuit with TV-cartoon faces and line styles (full-size stills).

Runs on GitHub ("Render stills" workflow), never on the owner's PC:  python design/tv_style.py -> out/design/tv_cartoon/
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import toon as T          # noqa: E402
import sets as S          # noqa: E402
import rigs as R          # noqa: E402

T.STYLE["mode"] = "flat"
F = T.F
OUT = ROOT / "out" / "design" / "tv_cartoon"
OUT.mkdir(parents=True, exist_ok=True)
INKC = (30, 24, 32)
BASE = S.BASE


def dark(c, k=0.55):
    return tuple(int(v * k) for v in c[:3])


def clamp(v, a, b):
    return max(a, min(b, v))


class Ink:
    """mode: 'black' bold dark outlines | 'color' outlines in a darker shade of each fill | 'none' no outlines."""

    def __init__(self, d, mode="black", lw=4.5, shade=True):
        self.d, self.mode, self.lw, self.shade = d, mode, lw, shade

    def lc(self, fill):
        if self.mode == "black":
            return INKC
        if self.mode == "color":
            return dark(fill, 0.5)
        return None

    def _w(self, k):
        return max(1, int(round(self.lw * k * F)))

    def _box(self, cx, cy, w, h):
        return [(cx - w / 2) * F, (cy - h / 2) * F, (cx + w / 2) * F, (cy + h / 2) * F]

    def ell(self, cx, cy, w, h, fill, k=1.0, line=True):
        lc = self.lc(fill) if line else None
        self.d.ellipse(self._box(cx, cy, w, h), fill=fill, outline=lc, width=self._w(k) if lc else 0)

    def ell_line(self, cx, cy, w, h, col, k=1.0):
        if col:
            self.d.ellipse(self._box(cx, cy, w, h), outline=col, width=self._w(k))

    def poly(self, pts, fill, k=1.0, line=True):
        lc = self.lc(fill) if line else None
        self.d.polygon([(x * F, y * F) for x, y in pts], fill=fill, outline=lc, width=self._w(k) if lc else 0)

    def rrect(self, x0, y0, x1, y1, r, fill, k=1.0, line=True):
        b = [min(x0, x1) * F, min(y0, y1) * F, max(x0, x1) * F, max(y0, y1) * F]
        lc = self.lc(fill) if line else None
        self.d.rounded_rectangle(b, radius=r * F, fill=fill, outline=lc, width=self._w(k) if lc else 0)

    def line(self, pts, w, fill):
        self.d.line([(x * F, y * F) for x, y in pts], fill=fill, width=max(1, int(w * F)), joint="curve")
        r = w * F / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([x * F - r, y * F - r, x * F + r, y * F + r], fill=fill)

    def tube(self, a, b, w, fill, k=1.0):
        lc = self.lc(fill)
        if lc:
            self.line([a, b], w + 2 * self.lw * k, lc)
        self.line([a, b], w, fill)

    def chord(self, cx, cy, w, h, a0, a1, fill):
        self.d.chord(self._box(cx, cy, w, h), a0, a1, fill=fill)

    def arc(self, cx, cy, w, h, a0, a1, lw, col):
        self.d.arc(self._box(cx, cy, w, h), a0, a1, fill=col, width=max(1, int(lw * F)))

    def shaded(self, cx, cy, w, h, fill, shade_col, k=1.0, light=(1, -1)):
        """An ellipse with a crescent of cel shadow on the side away from the light, then its outline."""
        if self.shade:
            self.ell(cx, cy, w, h, shade_col, line=False)
            self.ell(cx + light[0] * w * 0.07, cy + light[1] * h * 0.06, w * 0.88, h * 0.88, fill, line=False)
        else:
            self.ell(cx, cy, w, h, fill, line=False)
        self.ell_line(cx, cy, w, h, self.lc(fill), k)


def eye(ink, cx, cy, w, h, lid=0.15, lx=0.0, ly=0.0, closed=None, skin=(250, 214, 176), iris=None, s=1.0):
    """A TV-cartoon eye: white, a big pupil that looks around, a glint, a real upper lid. closed: 'happy'|'shut'."""
    lcol = ink.lc((255, 255, 255)) or (60, 45, 40)
    if closed:
        a0, a1 = (200, 340) if closed == "happy" else (20, 160)
        ink.arc(cx, cy + (h * 0.12 if closed == "happy" else -h * 0.1), w * 0.95, h * 0.6, a0, a1, 3.2 * s, lcol)
        return
    ink.ell(cx, cy, w, h, (255, 255, 255), line=False)
    px = cx + clamp(lx, -1, 1) * w * 0.2
    py = cy + clamp(ly, -1, 1) * h * 0.18 + h * 0.06
    if iris:
        ink.ell(px, py, w * 0.62, h * 0.6, iris, line=False)
    ink.ell(px, py, w * 0.42, h * 0.42, (24, 20, 28), line=False)
    ink.ell(px + w * 0.11, py - h * 0.11, w * 0.15, h * 0.13, (255, 255, 255), line=False)
    if lid > 0.03:
        t0 = math.degrees(math.asin(clamp(2 * lid - 1, -1, 1)))
        ink.chord(cx, cy, w, h, 180 - t0, 360 + t0, skin)
        yl = cy + (lid - 0.5) * h
        half = (w / 2) * math.sqrt(max(0.0, 1 - ((yl - cy) / (h / 2)) ** 2))
        if half > 1:
            ink.line([(cx - half, yl), (cx + half, yl)], 2.6 * s, lcol)
    ink.ell_line(cx, cy, w, h, ink.lc((255, 255, 255)), 0.7)


def brow(ink, cx, cy, length, tilt, s, col=(66, 48, 40)):
    """A thick brow; tilt>0 = inner (right) end down (cross), <0 = inner end up (worried)."""
    ink.line([(cx - length / 2, cy - tilt * 0.5), (cx + length / 2, cy + tilt * 0.5)], 7 * s, col)


def glove(ink, cx, cy, s, fc, up=False):
    """A white 4-finger cartoon glove with a cuff."""
    g = (252, 252, 248)
    ink.rrect(cx - 14 * s, cy - (22 if not up else -8) * s, cx + 14 * s, cy - (10 if not up else -20) * s, 4 * s, g, k=0.7)
    ink.ell(cx, cy, 30 * s, 28 * s, g, k=0.8)
    oy = 12 if not up else -12
    for i, dx in enumerate((-8, 0, 8)):
        ink.ell(cx + dx * s * fc, cy + oy * s, 10 * s, 14 * s, g, k=0.7)
    ink.ell(cx + 14 * s * fc, cy - 2 * s, 11 * s, 9 * s, g, k=0.7)


def bowly_tv(ink, x, y, fc=1, s=1.0, face=None, arms="down"):
    f = dict(lx=0.6, ly=0.0, lid=0.18, brow=0.0, mouth="smile", blush=True, closed=None, raise_=0.0)
    f.update(face or {})

    def X(dx):
        return x + dx * s * fc

    def Y(dy):
        return y + dy * s

    skin, skin_sh = (250, 214, 176), (228, 178, 142)
    coat, coat_sh = (232, 85, 62), (184, 56, 44)
    hat, hat_hi = (44, 46, 66), (86, 90, 122)
    pants, shoe = (52, 54, 72), (30, 30, 38)
    ink.d.ellipse([(x - 86 * s) * F, (y - 9 * s) * F, (x + 86 * s) * F, (y + 11 * s) * F], fill=(30, 36, 70, 52))
    # back arm (behind the body, hanging at his side)
    shb, wrb = (X(-60), Y(-166)), ((X(-86), Y(-104)) if arms != "up" else (X(-92), Y(-266)))
    if arms == "belly":
        wrb = (X(-14), Y(-116))
    ink.tube(shb, wrb, 22 * s, coat_sh)
    glove(ink, wrb[0], wrb[1], s, -fc, up=(arms == "up"))
    for side in (-1, 1):                                                         # legs + big shoes
        ink.tube((X(18 * side), Y(-64)), (X(20 * side), Y(-16)), 23 * s, pants)
        ink.rrect(X(20 * side - 17), Y(-27), X(20 * side + 33), Y(1), 13 * s, shoe)
        ink.ell(X(20 * side + 15), Y(-19), 15 * s, 6 * s, (104, 106, 126), line=False)
    ink.shaded(X(0), Y(-128), 150 * s, 172 * s, coat, coat_sh)                  # the coat
    ink.poly([(X(-2), Y(-210)), (X(-38), Y(-198)), (X(-12), Y(-170))], coat_sh, k=0.7)   # collar
    ink.poly([(X(6), Y(-210)), (X(40), Y(-196)), (X(16), Y(-168))], coat_sh, k=0.7)
    ink.line([(X(18), Y(-176)), (X(26), Y(-128)), (X(22), Y(-62))], 3 * s, dark(coat, 0.6))  # coat opening
    for by in (-160, -124, -88):
        ink.ell(X(34), Y(by), 13 * s, 13 * s, (250, 244, 232), k=0.6)
    ink.rrect(X(-44), Y(-104), X(-14), Y(-88), 4 * s, coat_sh, k=0.6)          # pocket
    hx, hy = X(6), Y(-270)                                                     # the head
    ink.ell(X(-52), Y(-262), 26 * s, 34 * s, skin, k=0.8)                       # ear (back side)
    ink.ell(X(-52), Y(-262), 12 * s, 18 * s, skin_sh, line=False)
    ink.shaded(hx, hy, 134 * s, 128 * s, skin, skin_sh)
    if f["blush"]:
        ink.ell(X(18), Y(-250), 26 * s, 14 * s, (246, 166, 150), line=False)
    for ex, ew, eh in ((X(14), 30 * s, 38 * s), (X(44), 25 * s, 34 * s)):      # eyes (3/4 view)
        eye(ink, ex, Y(-279 - f["raise_"]), ew, eh, f["lid"], f["lx"] * fc, f["ly"], f["closed"], skin, s=s)
    for i, (ex, ln) in enumerate(((X(14), 34 * s), (X(44), 28 * s))):          # brows (below the hat brim)
        tilt = f["brow"] * (1 if i == 0 else -1) * fc * 13 * s
        brow(ink, ex, Y(-306 - f["raise_"] * 1.6), ln, tilt, s * 1.15)
    mo = f["mouth"]                                                            # mouth (right under the moustache)
    mx, my = X(44), Y(-231)
    if mo in ("open", "grin", "laugh"):
        if mo == "open":                                                       # a gasp
            ink.ell(mx, my + 16 * s, 30 * s, 36 * s, (96, 30, 40))
            ink.ell(mx, my + 26 * s, 18 * s, 12 * s, (226, 96, 108), line=False)
        else:                                                                  # a big grin: teeth + tongue
            w, h = (50 if mo == "grin" else 54) * s, (24 if mo == "grin" else 32) * s
            ink.chord(mx, my, w, h * 2, 0, 180, (96, 30, 40))
            ink.ell(mx, my + h * 0.62, w * 0.52, h * 0.55, (226, 96, 108), line=False)
            ink.chord(mx, my, w * 0.92, h * 0.9, 0, 180, (255, 255, 255))
            ink.arc(mx, my, w, h * 2, 0, 180, ink.lw * 0.7, ink.lc((96, 30, 40)) or (96, 30, 40))
            ink.line([(mx - w / 2, my), (mx + w / 2, my)], ink.lw * 0.7, ink.lc((96, 30, 40)) or (96, 30, 40))
    elif mo == "frown":
        ink.arc(mx, my + 16 * s, 34 * s, 22 * s, 200, 340, 3.6 * s, (70, 40, 36))
    elif mo == "smirk":
        ink.line([(mx - 16 * s * fc, my + 8 * s), (mx + 12 * s * fc, my + 2 * s)], 3.6 * s, (70, 40, 36))
        ink.line([(mx + 12 * s * fc, my + 2 * s), (mx + 19 * s * fc, my - 5 * s)], 3.2 * s, (70, 40, 36))
    else:
        ink.arc(mx, my - 2 * s, 40 * s, 26 * s, 20, 160, 3.6 * s, (70, 40, 36))
    for dx, w in ((30, 36), (58, 32)):                                         # a bushy moustache
        ink.ell(X(dx), Y(-242), w * s, 18 * s, (74, 52, 44), k=0.8)
    ink.ell(X(44), Y(-246), 26 * s, 14 * s, (74, 52, 44), line=False)
    ink.ell(X(54), Y(-264), 34 * s, 30 * s, (242, 174, 146), k=0.9)            # a proper nose
    ink.ell(X(59), Y(-271), 10 * s, 7 * s, (255, 228, 210), line=False)
    ink.rrect(X(-48), Y(-392), X(52), Y(-334), 28 * s, hat)                    # the bowler (sits ON the head)
    ink.rrect(X(-32), Y(-384), X(-20), Y(-356), 5 * s, hat_hi, line=False)
    ink.rrect(X(-48), Y(-352), X(52), Y(-338), 2 * s, (255, 200, 60), k=0.6)
    ink.ell(X(2), Y(-334), 152 * s, 22 * s, hat)
    shf, wrf = (X(62), Y(-166)), (X(88), Y(-104))                              # front arm + glove (at his side)
    if arms == "up":
        wrf = (X(96), Y(-268))
    elif arms == "belly":
        wrf = (X(30), Y(-112))
    elif arms == "point":
        wrf = (X(118), Y(-186))
    ink.tube(shf, wrf, 22 * s, coat)
    glove(ink, wrf[0], wrf[1], s, fc, up=(arms == "up"))


def pidge_tv(ink, x, y, fc=-1, s=1.0, lid=0.45, look=0.4):
    def X(dx):
        return x + dx * s * fc

    def Y(dy):
        return y + dy * s
    body, body_sh, belly = (150, 160, 182), (118, 126, 150), (198, 204, 218)
    wing, tail, neck, head = (120, 130, 154), (94, 102, 126), (104, 156, 132), (132, 142, 166)
    for lx in (-8, 8):                                                         # pink feet
        ink.tube((X(lx), Y(-20)), (X(lx + 2), Y(-3)), 4.5 * s, (232, 120, 130), k=0.5)
        ink.line([(X(lx - 6), Y(-2)), (X(lx + 10), Y(-2))], 4 * s, (232, 120, 130))
    ink.poly([(X(-38), Y(-36)), (X(-80), Y(-28)), (X(-84), Y(-46)), (X(-40), Y(-54))], tail, k=0.8)
    ink.shaded(X(-6), Y(-38), 86 * s, 52 * s, body, body_sh, k=0.9)
    ink.ell(X(6), Y(-28), 48 * s, 26 * s, belly, line=False)
    ink.ell(X(-18), Y(-42), 56 * s, 30 * s, wing, k=0.8)                       # wing + feather tips
    for i in range(3):
        ink.ell(X(-40 - 7 * i), Y(-34 + 4 * i), 16 * s, 12 * s, dark(wing, 0.82), k=0.5)
    ink.tube((X(18), Y(-52)), (X(30), Y(-72)), 20 * s, neck, k=0.8)            # shiny green neck
    ink.ell(X(22), Y(-60), 12 * s, 10 * s, (150, 110, 170), line=False)
    ink.shaded(X(32), Y(-82), 38 * s, 36 * s, head, dark(head, 0.82), k=0.9)
    eye(ink, X(38), Y(-88), 17 * s, 19 * s, lid, look * fc, 0, None, head, iris=(255, 140, 50), s=s * 0.7)
    ink.line([(X(30), Y(-101)), (X(46), Y(-104))], 4 * s, (70, 74, 96))          # a skeptical brow
    ink.poly([(X(48), Y(-86)), (X(68), Y(-80)), (X(48), Y(-74))], (70, 72, 84), k=0.6)   # beak
    ink.ell(X(50), Y(-84), 8 * s, 6 * s, (236, 236, 240), line=False)


def biscuit_tv(ink, x, y, fc=1, s=1.0, wag=0.3):
    def X(dx):
        return x + dx * s * fc

    def Y(dy):
        return y + dy * s
    fur, fur_sh, belly, ear, nose = (176, 104, 56), (136, 74, 36), (224, 168, 116), (120, 64, 30), (32, 26, 26)
    ink.tube((X(-268), Y(-58)), (X(-300), Y(-96 - 10 * wag)), 9 * s, fur, k=0.8)  # tail, up
    for lx in (-238, -214, -36, -12):                                          # stubby legs + paws
        ink.tube((X(lx), Y(-34)), (X(lx), Y(-10)), 13 * s, fur_sh, k=0.8)
        ink.ell(X(lx + 4), Y(-8), 20 * s, 11 * s, fur, k=0.7)
    if ink.shade:
        ink.rrect(X(-272), Y(-72), X(8), Y(-24), 24 * s, fur_sh, line=False)
        ink.rrect(X(-268), Y(-74), X(4), Y(-32), 22 * s, fur, line=False)
    else:
        ink.rrect(X(-272), Y(-72), X(8), Y(-24), 24 * s, fur, line=False)
    lc = ink.lc(fur)
    if lc:
        b = [min(X(-272), X(8)) * F, Y(-72) * F, max(X(-272), X(8)) * F, Y(-24) * F]
        ink.d.rounded_rectangle(b, radius=24 * s * F, outline=lc, width=ink._w(1.0))
    ink.rrect(X(-230), Y(-40), X(-30), Y(-27), 7 * s, belly, line=False)
    ink.ell(X(-2), Y(-62), 18 * s, 10 * s, (214, 48, 52), k=0.6)               # collar + tag
    ink.ell(X(-2), Y(-50), 11 * s, 11 * s, (250, 200, 70), k=0.6)
    ink.shaded(X(18), Y(-86), 66 * s, 60 * s, fur, fur_sh)                      # head
    ink.shaded(X(58), Y(-74), 60 * s, 36 * s, fur, fur_sh, k=0.9)               # long snout
    ink.arc(X(58), Y(-66), 26 * s, 14 * s, 20, 160, 3 * s, (70, 36, 20))         # little smile
    ink.ell(X(86), Y(-82), 17 * s, 14 * s, nose, k=0.6)                         # shiny nose
    ink.ell(X(88), Y(-85), 5 * s, 4 * s, (255, 255, 255), line=False)
    eye(ink, X(30), Y(-96), 20 * s, 24 * s, 0.1, 0.6 * fc, -0.2, None, fur, s=s * 0.8)
    ink.line([(X(20), Y(-113)), (X(40), Y(-116))], 5 * s, (90, 48, 22))
    ink.ell(X(-2), Y(-74), 26 * s, 56 * s, ear, k=0.9)                          # floppy ear


def lineup(ink_mode, shade, path, label):
    far, near = S.paint_far(), S.paint_home(ice=False, tall_door=True)
    layer = Image.new("RGBA", near.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if ink_mode == "now":                                                      # today's characters, same staging
        p = T.Pen(layer)
        R.draw_biscuit(p, dict(R.BISCUIT_DEFAULT, x=620.0, y=float(BASE), facing=1, length=300.0, wag=1), {}, 0.0)
        face = dict(T.NEUTRAL, lx=4.0, smile=0.55, lid_l=0.15, lid_r=0.15)    # the engine's full face set
        R.draw_bowly(p, dict(R.BOWLY_DEFAULT, x=900.0, y=float(BASE), facing=1), face, 0.0)
        R.draw_pidge(p, dict(R.PIDGE_DEFAULT, x=1325.0, y=float(BASE - 150), facing=-1), dict(lid_l=0.45), 0.0)
    else:
        ink = Ink(d, ink_mode, 4.5 if ink_mode == "black" else 3.6, shade)
        biscuit_tv(ink, 620.0, float(BASE), 1, 1.0)
        bowly_tv(ink, 900.0, float(BASE), 1, 1.0, dict(mouth="grin", lx=0.7))
        pidge_tv(ink, 1325.0, float(BASE - 150), -1, 1.0)
    near = near.copy()
    near.alpha_composite(layer)
    img = T.camera_layers(far, near, 1.4, 960.0, 452.0)
    dd = ImageDraw.Draw(img)
    font = ImageFont.truetype(T.TITLE_FONT, 40)
    dd.rectangle((0, 0, 1280, 58), fill=(22, 24, 34))
    dd.text((20, 8), label, font=font, fill=(255, 225, 40))
    img.save(path)
    return img


def expression_sheet(path):
    img = Image.new("RGBA", (T.RW, T.RH), (214, 230, 244, 255))
    layer = Image.new("RGBA", (T.RW, T.RH), (0, 0, 0, 0))          # characters on their own layer (soft shadows)
    d = ImageDraw.Draw(layer)
    ink = Ink(d, "black", 4.5, True)
    faces = [("HAPPY", dict(mouth="grin", lx=0.3), "down"),
             ("SMUG", dict(mouth="smirk", lid=0.5, brow=-0.4, lx=0.9), "belly"),
             ("ANGRY", dict(mouth="frown", lid=0.3, brow=1.0, lx=0.6), "down"),
             ("SHOCKED", dict(mouth="open", lid=0.0, brow=-0.6, raise_=6, lx=0.0, ly=-0.4), "up"),
             ("WORRIED", dict(mouth="frown", lid=0.12, brow=-1.0, lx=-0.6, ly=0.3), "down"),
             ("LAUGHING", dict(mouth="laugh", closed="happy", brow=-0.3), "belly")]
    for i, (name, fc_, arms) in enumerate(faces):
        cx, cy = 280 + (i % 3) * 520, 420 + (i // 3) * 440
        bowly_tv(ink, cx, cy, 1, 1.02, fc_, arms)
    img.alpha_composite(layer)
    out = img.convert("RGB").resize((T.OUT_W, T.OUT_H), Image.LANCZOS)
    dd = ImageDraw.Draw(out)
    font = ImageFont.truetype(T.TITLE_FONT, 30)
    for i, (name, _, _) in enumerate(faces):
        dd.text((24 + (i % 3) * 416, 10 + (i // 3) * 352), name, font=font, fill=(40, 40, 70))
    out.save(path)


if __name__ == "__main__":
    lineup("now", True, OUT / "0_NOW_current_style.png", "NOW: current Mr. Bowly")
    lineup("black", True, OUT / "A_tv_cartoon_bold_lines.png", "A  TV CARTOON: bold lines + cel shading")
    lineup("color", True, OUT / "B_tv_cartoon_soft_lines.png", "B  TV CARTOON: soft coloured lines")
    lineup("none", True, OUT / "C_flat_with_faces.png", "C  FLAT + new faces (no outlines)")
    expression_sheet(OUT / "D_expressions_style_A.png")
    print("saved to", OUT)
