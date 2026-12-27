"""Tiny procedural pixel-puppet renderer for the Space Wolves enemy animations.

Everything is drawn as articulated vector parts on a 4x supersampled canvas in
"art pixel" coordinates, then block-averaged down to an art-pixel grid, with
crisp alpha, and finally nearest-upscaled 2x for the exported cell.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw

S = 4  # supersampling factor per art pixel

# ----------------------------------------------------------------------------
# Palette (Space Wolves: ice blue + grey wolf pelt + silver/white + gold)
# ----------------------------------------------------------------------------
OUT = "#0b0e16"
OUT2 = "#131a26"
INK = "#1b2638"

ICE = "#3f86b4"
ICE_L = "#7cc7ea"
ICE_LL = "#b9ecff"
ICE_D = "#245b82"
ICE_DD = "#163a58"
NAVY = "#12283e"
NAVY_L = "#1e3e5c"
STEEL = "#7b94ab"
STEEL_L = "#c6d9e8"
STEEL_D = "#3f566d"
STEEL_DD = "#253748"

GOLD = "#d9a13b"
GOLD_L = "#ffe28c"
GOLD_D = "#99601d"
GOLD_DD = "#5e3710"

FUR = "#74839a"
FUR_L = "#afbece"
FUR_LL = "#dbe7f2"
FUR_D = "#46556b"
FUR_DD = "#2c384b"

SKIN = "#e8b183"
SKIN_L = "#ffd2a4"
SKIN_D = "#b7774d"
SKIN_DD = "#7e4a31"

HAIR = "#c87931"
HAIR_L = "#f0a84d"
HAIR_D = "#834619"
HAIR_DD = "#552b10"

CYAN = "#66e6ff"
CYAN_L = "#d2fbff"
CYAN_D = "#1a9bc7"
BLUE_GLOW = "#2fb7ff"

RED = "#b63b34"
RED_L = "#ff6a57"
RED_D = "#6d1e22"
MOUTH = "#3d1318"
TONGUE = "#d5585a"
WHITE = "#f4fbff"
BONE = "#e9e3ce"
BONE_D = "#a49f8f"
WOOD = "#7a4a29"
WOOD_D = "#4b2b17"
WOOD_L = "#b57a47"
LEATHER = "#6e4428"
LEATHER_L = "#a66a3c"
LEATHER_D = "#3e2516"

FROST_F = "#bfeaff"
FROST_L = "#e4f8ff"
FROST = FROST_F
FROST_M = "#78c8ee"
FROST_D = "#3f83b8"
FROST_DD = "#27537d"

FIRE = "#ffb02e"
FIRE_L = "#ffe66d"
FIRE_D = "#e2561e"

BG_PREVIEW = (38, 42, 50)


# ----------------------------------------------------------------------------
# Geometry helpers
# ----------------------------------------------------------------------------
def rot(x: float, y: float, deg: float) -> tuple[float, float]:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (x * c - y * s, x * s + y * c)


def tf(points: Sequence[tuple[float, float]], ox: float, oy: float, deg: float = 0,
       sx: float = 1.0, sy: float = 1.0) -> list[tuple[float, float]]:
    out = []
    for x, y in points:
        rx, ry = rot(x * sx, y * sy, deg)
        out.append((ox + rx, oy + ry))
    return out


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_pt(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def vmul(a, k):
    return (a[0] * k, a[1] * k)


def vlen(a):
    return math.hypot(a[0], a[1])


def vnorm(a):
    l = vlen(a) or 1e-6
    return (a[0] / l, a[1] / l)


def vdir(deg: float, length: float = 1.0):
    r = math.radians(deg)
    return (math.cos(r) * length, math.sin(r) * length)


def polar(origin, deg: float, length: float):
    d = vdir(deg, length)
    return (origin[0] + d[0], origin[1] + d[1])


def angle_of(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def hull(points: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in points))
    if len(pts) <= 2:
        return list(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def smooth_closed(pts: Sequence[tuple[float, float]], steps: int = 7) -> list[tuple[float, float]]:
    """Closed Catmull-Rom spline through pts."""
    n = len(pts)
    out = []
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    return out


def circle_pts(cx, cy, rx, ry=None, deg=0.0, n=24):
    ry = rx if ry is None else ry
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rot(math.cos(a) * rx, math.sin(a) * ry, deg)
        pts.append((cx + x, cy + y))
    return pts


def arc_pts(cx, cy, rx, ry, a0, a1, n=18, deg=0.0):
    pts = []
    for i in range(n + 1):
        a = math.radians(lerp(a0, a1, i / n))
        x, y = rot(math.cos(a) * rx, math.sin(a) * ry, deg)
        pts.append((cx + x, cy + y))
    return pts


def ik(root, target, l1, l2, bend=-1):
    """Two-bone IK. Returns (joint, end). bend=-1 bends toward +x when leg hangs down."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy)
    d = max(0.01, min(d, l1 + l2 - 0.01))
    base = math.atan2(dy, dx)
    cos_a = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    cos_a = max(-1.0, min(1.0, cos_a))
    a = base + bend * math.acos(cos_a)
    joint = (root[0] + math.cos(a) * l1, root[1] + math.sin(a) * l1)
    end = (root[0] + math.cos(base) * d, root[1] + math.sin(base) * d)
    return joint, end


def hexrgb(c: str):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


# ----------------------------------------------------------------------------
# Canvas
# ----------------------------------------------------------------------------
class Canvas:
    def __init__(self, w: int, h: int, scale: int = S):
        self.w, self.h, self.scale = w, h, scale
        self.hi = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.hi, "RGBA")
        # current transform: world = rot((local - pivot) * tscale, tang) + (tx, ty)
        self._base = (0.0, 0.0, 0.0, 0.0, 0.0, 1.0)
        self._cur = self._base

    def set_base_transform(self, tx: float = 0.0, ty: float = 0.0, ang: float = 0.0,
                           pvx: float = 0.0, pvy: float = 0.0, tscale: float = 1.0):
        """Fit transform for the whole cell (also restored by reset_transform)."""
        self._base = (tx, ty, ang, pvx, pvy, tscale)
        self._cur = self._base

    def set_transform(self, tx: float = 0.0, ty: float = 0.0, ang: float = 0.0,
                      pvx: float = 0.0, pvy: float = 0.0, tscale: float = 1.0):
        """Rigid/scaled transform applied to every subsequently drawn primitive."""
        self._cur = (tx, ty, ang, pvx, pvy, tscale)

    def reset_transform(self):
        self._cur = self._base

    # -- coordinate scaling ------------------------------------------------
    def _tp(self, x, y):
        tx, ty, ang, pvx, pvy, tsc = self._cur
        x = (x - pvx) * tsc
        y = (y - pvy) * tsc
        if ang:
            x, y = rot(x, y, ang)
        return (x + tx, y + ty)

    def _p(self, pts):
        s = self.scale
        tx, ty, ang, pvx, pvy, tsc = self._cur
        out = []
        for x, y in pts:
            x = (x - pvx) * tsc
            y = (y - pvy) * tsc
            if ang:
                x, y = rot(x, y, ang)
            out.append(((x + tx) * s, (y + ty) * s))
        return out

    def _w(self, w):
        return max(1, int(round(w * self.scale * self._cur[5])))

    # -- filled / outlined shapes -----------------------------------------
    def poly(self, pts, fill, outline=OUT, ow=1.15, close=True):
        spts = self._p(pts)
        if len(spts) < 3:
            return
        self.d.polygon(spts, fill=fill)
        if outline is not None:
            w = self._w(ow)
            edge = spts + [spts[0]] if close else spts
            self.d.line(edge, fill=outline, width=w, joint="curve")
            r = w / 2.0
            for x, y in spts:
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=outline)

    def blob(self, pts, fill, outline=OUT, ow=1.15, steps=7):
        self.poly(smooth_closed(pts, steps), fill, outline, ow)

    def ellipse(self, cx, cy, rx, ry=None, fill=ICE, outline=OUT, ow=1.15, deg=0.0, n=26):
        self.poly(circle_pts(cx, cy, rx, ry, deg, n), fill, outline, ow)

    def circle(self, cx, cy, r, fill=ICE, outline=OUT, ow=1.15):
        self.ellipse(cx, cy, r, r, fill, outline, ow)

    def capsule(self, p1, p2, r1, r2=None, fill=ICE, outline=OUT, ow=1.15, n=14):
        r2 = r1 if r2 is None else r2
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((p1[0] + math.cos(a) * r1, p1[1] + math.sin(a) * r1))
            pts.append((p2[0] + math.cos(a) * r2, p2[1] + math.sin(a) * r2))
        self.poly(hull(pts), fill, outline, ow)

    def line(self, pts, fill=OUT, width=1.0, cap=True):
        spts = self._p(pts)
        w = self._w(width)
        self.d.line(spts, fill=fill, width=w, joint="curve")
        if cap:
            r = w / 2.0
            for x, y in (spts[0], spts[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def polyline_outlined(self, pts, fill, width, outline=OUT, ow=1.0):
        self.line(pts, outline, width + 2 * ow)
        self.line(pts, fill, width)

    # -- alpha glow layer --------------------------------------------------
    def glow(self, cx, cy, r, color=CYAN, alpha=80, ry=None, deg=0.0):
        """Soft-ish additive halo drawn on an alpha-composited overlay."""
        s = self.scale
        layer = Image.new("RGBA", self.hi.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer, "RGBA")
        r_ = r if ry is None else ry
        # 3 concentric rings -> soft pixel halo after downsampling
        cxx, cyy = self._tp(cx, cy)
        tsc = self._cur[5]
        gdeg = deg + self._cur[2]
        for k, a in ((1.0, alpha * 0.35), (0.72, alpha * 0.55), (0.45, alpha)):
            pts = [(x * s, y * s) for x, y in circle_pts(cxx, cyy, r * k * tsc, r_ * k * tsc, gdeg, 28)]
            rgb = hexrgb(color) if isinstance(color, str) else color
            ld.polygon(pts, fill=(rgb[0], rgb[1], rgb[2], int(a)))
        self.hi = Image.alpha_composite(self.hi, layer)
        self.d = ImageDraw.Draw(self.hi, "RGBA")

    def glow_line(self, pts, color=CYAN, width=3.0, alpha=110):
        s = self.scale
        layer = Image.new("RGBA", self.hi.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer, "RGBA")
        rgb = hexrgb(color) if isinstance(color, str) else color
        sp = [(x * s, y * s) for x, y in self._p(pts)]
        for k, a in ((2.2, alpha * 0.3), (1.4, alpha * 0.6), (0.65, alpha)):
            w = max(1, int(round(width * k * s)))
            ld.line(sp, fill=(rgb[0], rgb[1], rgb[2], int(a)), width=w, joint="curve")
        self.hi = Image.alpha_composite(self.hi, layer)
        self.d = ImageDraw.Draw(self.hi, "RGBA")

    # -- output ------------------------------------------------------------
    def finish(self) -> Image.Image:
        """Block-average to art pixels with crisp alpha, then 2x nearest."""
        arr = np.asarray(self.hi).astype(np.float32)
        H, W, sc = self.h, self.w, self.scale
        a = arr[..., 3:4] / 255.0
        pm = arr[..., :3] * a
        pm_b = pm.reshape(H, sc, W, sc, 3).mean(axis=(1, 3))
        a_b = a.reshape(H, sc, W, sc, 1).mean(axis=(1, 3))
        rgb = pm_b / np.maximum(a_b, 1e-6)
        mask = a_b[..., 0] > 0.42
        out = np.zeros((H, W, 4), dtype=np.uint8)
        out[mask, :3] = np.clip(rgb[mask], 0, 255).astype(np.uint8)
        out[mask, 3] = 255
        art = Image.fromarray(out, "RGBA")
        return art.resize((W * 2, H * 2), Image.Resampling.NEAREST)


# ----------------------------------------------------------------------------
# Reusable art helpers
# ----------------------------------------------------------------------------
def rivet(cv: Canvas, x, y, r=0.75, fill=GOLD_L, outline=OUT, ow=0.6):
    cv.circle(x, y, r, fill, outline, ow)


def gold_trim_band(cv: Canvas, p1, p2, w=2.0, fill=GOLD, hi=GOLD_L, dk=GOLD_D, outline=OUT, ow=1.0):
    """A rounded gold trim strip between two points."""
    cv.capsule(p1, p2, w / 2.0, w / 2.0, fill, outline, ow)
    # inner highlight
    cv.line([lerp_pt(p1, p2, 0.15), lerp_pt(p1, p2, 0.55)], hi, max(0.45, w * 0.22))
    cv.line([lerp_pt(p1, p2, 0.65), lerp_pt(p1, p2, 0.9)], dk, max(0.4, w * 0.16))


def fur_tuft(cv: Canvas, x, y, size, ang, fill=FUR, outline=OUT, ow=1.0, shade=None):
    """A small pointed fur lock."""
    pts = [(0, -size * 0.5), (size * 0.55, 0.0), (0, size * 0.5), (-size * 0.35, 0.0)]
    pts = tf(pts, x, y, ang)
    cv.poly(pts, fill, outline, ow)
    if shade:
        cv.poly(tf([(0.2, -size * 0.22), (size * 0.38, 0), (0.2, size * 0.22)], x, y, ang), shade, None)


def wolf_pelt(cv: Canvas, ox, oy, scale=1.0, facing=1, sway=0.0, head_bob=0.0,
              palette=None, draw_head=True, mane=True):
    """Big grey wolf-head shoulder pelt. Origin = neck/shoulder anchor.
    facing=1 means wolf head looks right (same direction as unit)."""
    p = palette or {}
    base = p.get("fur", FUR)
    light = p.get("fur_l", FUR_L)
    llight = p.get("fur_ll", FUR_LL)
    dark = p.get("fur_d", FUR_D)
    ddark = p.get("fur_dd", FUR_DD)
    s = scale

    if mane:
        # flowing mane locks behind the head / down the back
        locks = [
            ((-7, -3), (-11.4 + sway * 2.4, 3), 5.5, 200),
            ((-9, 2), (-12.6 + sway * 3.0, 9), 5.0, 195),
            ((-7, 7), (-10.4 + sway * 3.6, 15), 5.0, 185),
            ((-3, 11), (-6 + sway * 4, 19), 4.6, 175),
            ((2, 12), (1 + sway * 3.4, 20), 4.2, 165),
            ((6, 8), (7 + sway * 2.6, 16), 4.2, 155),
        ]
        for (x0, y0), (x1, y1), r, ang in locks:
            cv.capsule((ox + x0 * s, oy + y0 * s), (ox + x1 * s, oy + y1 * s), r * s, r * 0.45 * s,
                       base, OUT, 1.15)
        # lighter inner locks (no outline)
        for (x0, y0), (x1, y1), r, ang in locks[:4]:
            cv.capsule((ox + (x0 + 1.0) * s, oy + (y0 + 0.5) * s),
                       (ox + (x1 + 0.5) * s, oy + (y1 - 1.5) * s), r * 0.36 * s, r * 0.22 * s,
                       light, None)
        # big back hump of fur
        cv.blob(tf([(-5, -6), (2, -8), (6, -3), (5, 7), (0, 12), (-6, 8), (-9, 1)], ox, oy, 0, s, s),
                base, OUT, 1.15)
        # jagged fur rim along the top-back
        for i, (x, y, r, a) in enumerate([(-4, -6, 3.4, 215), (0, -8, 3.6, 250), (4, -7, 3.2, 290)]):
            fur_tuft(cv, ox + x * s, oy + y * s, r * s, a, base, OUT, 1.0, dark)
        cv.blob(tf([(-4, -3), (1, -5), (4, 0), (2, 7), (-3, 7), (-6, 1)], ox, oy, 0, s, s),
                light, None)
        cv.line(tf([(-4, 1), (-2, 5), (0, 8)], ox, oy, 0, s, s), dark, 0.85 * s)

    if not draw_head:
        return

    hx = ox + 3.2 * s
    hy = oy - 3.0 * s + head_bob * s
    # ears
    cv.poly(tf([(-4.5, -6.5), (-1.5, -11.5), (0.5, -6.5)], hx, hy, 0, s, s), base, OUT, 1.15)
    cv.poly(tf([(-3.3, -7.0), (-1.7, -10.0), (-0.5, -7.0)], hx, hy, 0, s, s), dark, None)
    cv.poly(tf([(0.5, -7.0), (3.6, -11.0), (5.2, -5.8)], hx, hy, 0, s, s), base, OUT, 1.15)
    cv.poly(tf([(1.8, -7.2), (3.5, -9.8), (4.3, -6.5)], hx, hy, 0, s, s), dark, None)

    # skull / upper head (points slightly down-right: snout)
    skull = tf([(-5.5, -5.5), (-1, -7.2), (4, -5.8), (7.6, -2.4), (8.2, 0.6), (4.5, 2.2),
                (0, 3.2), (-5.2, 2.0), (-7.2, -1.6)], hx, hy, 8, s, s)
    cv.blob(skull, base, OUT, 1.25)
    # cheek / muzzle light patch
    muzzle = tf([(1.0, 0.2), (5.2, -1.8), (8.4, -0.6), (8.2, 1.6), (4.6, 2.6), (1.8, 3.0)], hx, hy, 8, s, s)
    cv.blob(muzzle, light, None)
    cv.blob(tf([(-5.4, -1.0), (-1.4, -3.4), (2.2, -1.4), (1.2, 1.6), (-3.4, 2.2)], hx, hy, 8, s, s),
            light, None)
    # forehead shading
    cv.blob(tf([(-4.8, -5.2), (-0.6, -6.6), (2.6, -5.4), (1.4, -3.8), (-3.2, -3.4)], hx, hy, 8, s, s),
            llight, None)
    # brow ridge
    cv.poly(tf([(0.8, -3.4), (4.2, -3.2), (5.2, -1.6), (1.6, -1.8)], hx, hy, 8, s, s), dark, None)
    # glowing eye
    eye = tf([(2.2, -1.9)], hx, hy, 8, s, s)[0]
    cv.ellipse(eye[0], eye[1], 1.25 * s, 0.95 * s, CYAN_L, OUT, 0.55, deg=8)
    cv.circle(eye[0] + 0.25 * s, eye[1], 0.5 * s, CYAN, None)
    # nose
    nose = tf([(7.6, -1.7)], hx, hy, 8, s, s)[0]
    cv.ellipse(nose[0], nose[1], 1.6 * s, 1.15 * s, OUT, OUT, 0.5, deg=14)
    cv.ellipse(nose[0] - 0.25 * s, nose[1] - 0.35 * s, 0.45 * s, 0.3 * s, STEEL_L, None, deg=14)
    # lower jaw (open, snarling)
    jaw = tf([(0.6, 2.2), (5.0, 1.4), (8.0, 3.4), (7.2, 5.8), (3.4, 6.2), (-0.4, 4.4)], hx, hy, 8, s, s)
    cv.blob(jaw, base, OUT, 1.2)
    cv.blob(tf([(2.2, 3.2), (5.4, 2.6), (7.0, 3.8), (6.2, 5.0), (3.0, 5.0)], hx, hy, 8, s, s),
            dark, None)
    # red mouth interior
    cv.poly(tf([(1.2, 2.3), (5.8, 1.8), (7.2, 3.4), (4.2, 3.8), (1.0, 3.6)], hx, hy, 8, s, s), MOUTH, OUT, 0.55)
    cv.poly(tf([(2.6, 3.0), (5.4, 2.6), (6.2, 3.4), (4.0, 3.7)], hx, hy, 8, s, s), TONGUE, None)
    # fangs
    for fx, fy, fh, fw in [(4.8, 1.9, 2.0, 0.9), (6.4, 2.0, 1.6, 0.75), (3.4, 3.7, -1.5, 0.75)]:
        p = tf([(fx - fw * 0.5, fy), (fx + fw * 0.5, fy), (fx + 0.1, fy + fh)], hx, hy, 8, s, s)
        cv.poly(p, WHITE, OUT, 0.5)
    # fur strokes on cheek
    cv.line(tf([(-5.5, 1.2), (-2.6, 2.6), (-0.8, 4.2)], hx, hy, 8, s, s), dark, 0.9 * s)
    cv.line(tf([(-3.8, 3.4), (-1.6, 5.6)], hx, hy, 8, s, s), dark, 0.8 * s)
    # gold collar strap under the pelt head
    cv.line(tf([(-5.5, 5.2), (-0.5, 7.2), (4.2, 6.4)], ox, oy, 0, s, s), OUT, 2.6 * s)
    cv.line(tf([(-5.5, 5.2), (-0.5, 7.2), (4.2, 6.4)], ox, oy, 0, s, s), GOLD, 1.4 * s)


def pauldron(cv: Canvas, cx, cy, rx, ry, deg=0.0, base=ICE, light=ICE_L, dark=ICE_D,
             rim=GOLD, rim_l=GOLD_L, spike=False, rivets=True, ow=1.25):
    """Big rounded shoulder plate with gold rim and highlight."""
    cv.ellipse(cx, cy, rx, ry, rim, OUT, ow, deg)
    cv.ellipse(cx, cy, rx * 0.82, ry * 0.80, base, OUT, 0.95, deg)
    # lower shading crescent
    cv.ellipse(cx + 0.5, cy + ry * 0.22, rx * 0.64, ry * 0.46, dark, None, deg, n=18)
    cv.ellipse(cx - rx * 0.12, cy - ry * 0.18, rx * 0.56, ry * 0.44, base, None, deg, n=18)
    cv.ellipse(cx - rx * 0.22, cy - ry * 0.30, rx * 0.34, ry * 0.22, light, None, deg, n=16)
    if spike:
        top = tf([(0, -ry * 1.0)], cx, cy, deg)[0]
        dirv = rot(0, -1, deg)
        side = rot(0.28, 0, deg)
        p = [(top[0] - side[0] * rx, top[1] - side[1] * rx),
             (top[0] + dirv[0] * 5.2 + side[0] * rx * 0.55, top[1] + dirv[1] * 5.2 + side[1] * rx * 0.55),
             (top[0] + side[0] * rx, top[1] + side[1] * rx)]
        cv.poly(p, STEEL_L, OUT, 1.0)
        cv.poly([lerp_pt(p[0], p[1], 0.65), lerp_pt(p[1], p[2], 0.5), lerp_pt(p[0], p[2], 0.6)], STEEL_D, None)
    if rivets:
        for a in (-150, -30, 90):
            rp = polar((cx, cy), a + deg, 0.0)
            rx_ = rx * 0.9
            ry_ = ry * 0.88
            x, y = rot(math.cos(math.radians(a)) * rx_, math.sin(math.radians(a)) * ry_, deg)
            rivet(cv, cx + x, cy + y, 0.65, GOLD_L)


def eye_glow(cv: Canvas, x, y, rx=1.3, ry=0.8, deg=0.0, glow=True, color=CYAN_L, core=CYAN):
    if glow:
        cv.glow(x, y, max(rx, ry) * 3.6, BLUE_GLOW, 55, deg=deg)
    cv.ellipse(x, y, rx, ry, color, OUT, 0.6, deg)
    cv.ellipse(x + 0.15, y, rx * 0.55, ry * 0.6, core, None, deg)


def slash_arc(cv: Canvas, cx, cy, rx, ry, a0, a1, width=3.2, deg=0.0, color=CYAN_L, core=WHITE, alpha=200):
    """Crescent slash trail (drawn as tapered polygons + glow)."""
    pts = arc_pts(cx, cy, rx, ry, a0, a1, 16, deg)
    # outer & inner edges tapered at both ends
    n = len(pts)
    outer, inner = [], []
    for i, p in enumerate(pts):
        t = i / (n - 1)
        w = width * math.sin(math.pi * t) ** 0.7
        # radial direction
        d = vnorm(vsub(p, (cx, cy)))
        outer.append(vadd(p, vmul(d, w * 0.5)))
        inner.append(vsub(p, vmul(d, w * 0.5)))
    cv.glow(polar((cx, cy), deg + (a0 + a1) / 2, 0)[0], cy, rx * 0.9, color, 55, ry=ry * 0.9, deg=deg)
    cv.poly(outer + inner[::-1], color, OUT, 0.95)
    # bright core streak
    mid = arc_pts(cx, cy, rx - 0.2, ry - 0.2, a0 + (a1 - a0) * 0.08, a1 - (a1 - a0) * 0.08, 14, deg)
    cv.line(mid, core, max(0.7, width * 0.28))


def spark(cv: Canvas, x, y, r, color=FIRE_L, core=WHITE, deg=0.0, outline=OUT):
    """4-point cartoon spark."""
    pts = []
    for i in range(8):
        a = math.radians(deg + i * 45)
        rr = r if i % 2 == 0 else r * 0.34
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    cv.poly(pts, color, outline, 0.7)
    cv.circle(x, y, r * 0.24, core, None)


def puff(cv: Canvas, x, y, r, color=FUR_LL, outline=OUT, ow=0.8):
    cv.circle(x, y, r, color, outline, ow)


def lightning(cv: Canvas, x0, y0, x1, y1, seed=0, amp=4.0, color=CYAN_L, width=1.25, glow=True, n=4):
    """Jagged lightning bolt."""
    import random
    rnd = random.Random(seed)
    pts = [(x0, y0)]
    dx, dy = x1 - x0, y1 - y0
    nx, ny = -dy, dx
    l = math.hypot(nx, ny) or 1.0
    nx, ny = nx / l, ny / l
    for i in range(1, n):
        t = i / n
        off = (rnd.random() * 2 - 1) * amp * math.sin(math.pi * t)
        pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    pts.append((x1, y1))
    if glow:
        cv.glow_line(pts, color, width * 2.2, 120)
    cv.polyline_outlined(pts, color, width, OUT, 0.55)
    # bright core
    cv.line(pts, WHITE, max(0.5, width * 0.35))


def wisp(cv: Canvas, pts, color=CYAN, outline=OUT, width=1.2, alpha=170):
    """A curling spirit wisp (death dissolve / magic)."""
    sp = smooth_closed(pts, 5) if False else pts
    cv.glow_line(pts, color, width * 2.0, alpha)
    cv.polyline_outlined(pts, color, width, outline, 0.6)
    cv.line(pts, CYAN_L, max(0.45, width * 0.35))


def draw_chainsword(cv: Canvas, hand, ang, length=25.0, width=6.2, glow=0.8, scale=1.0, trail=0.0):
    """Frost chainsword. ang = direction from grip to tip (deg, -90 up, 0 right)."""
    L = length * scale
    Wd = width * scale
    # glow behind blade
    if glow > 0:
        mid = polar(hand, ang, L * 0.62)
        cv.glow(mid[0], mid[1], L * 0.55, CYAN, int(45 * glow), ry=Wd * 1.7, deg=ang)
    # grip
    cv.capsule(polar(hand, ang, -4.0 * scale), polar(hand, ang, 3.0 * scale), 1.55 * scale, 1.55 * scale, LEATHER, OUT, 1.05)
    cv.line([polar(hand, ang, -2.6 * scale), polar(hand, ang, 1.0 * scale)], LEATHER_L, 0.7 * scale)
    # crossguard (perpendicular)
    pa = ang + 90
    g1 = polar(hand, pa, Wd * 0.95)
    g2 = polar(hand, pa, -Wd * 0.95)
    cv.capsule(g1, g2, 1.5 * scale, 1.5 * scale, GOLD, OUT, 1.1)
    cv.line([polar(g1, ang + 180, 0.4), polar(g2, ang + 180, 0.4)], GOLD_L, 0.55 * scale)
    cv.circle(hand[0], hand[1], 1.5 * scale, GOLD_L, OUT, 0.9)

    # blade shape in local coords: x = along blade from guard, y = perpendicular (+ down side gets teeth)
    b0 = 3.0 * scale
    # main spine/body polygon (local x along, y across)
    body = [(b0, -Wd * 0.50), (L * 0.55, -Wd * 0.52), (L * 0.83, -Wd * 0.34),
            (L, Wd * 0.06), (L * 0.80, Wd * 0.34), (L * 0.42, Wd * 0.44), (b0, Wd * 0.44)]
    pts = [vadd(hand, rot(x, y, ang)) for x, y in body]
    cv.poly(pts, FROST_M, OUT, 1.2)
    # inner lighter blade face
    inner = [(b0 + 1.0, -Wd * 0.34), (L * 0.52, -Wd * 0.36), (L * 0.80, -Wd * 0.20),
             (L * 0.92, Wd * 0.02), (L * 0.62, Wd * 0.08), (b0 + 2.0, Wd * 0.12)]
    cv.poly([vadd(hand, rot(x, y, ang)) for x, y in inner], FROST, None)
    # shadow along lower edge
    sh = [(b0, Wd * 0.22), (L * 0.55, Wd * 0.22), (L * 0.78, Wd * 0.14), (L * 0.70, Wd * 0.34),
          (L * 0.42, Wd * 0.42), (b0, Wd * 0.42)]
    cv.poly([vadd(hand, rot(x, y, ang)) for x, y in sh], FROST_D, None)
    # serration teeth along +y edge
    n_teeth = 8
    for i in range(n_teeth):
        t0 = b0 + (L * 0.86 - b0) * i / n_teeth
        t1 = b0 + (L * 0.86 - b0) * (i + 0.58) / n_teeth
        t2 = b0 + (L * 0.86 - b0) * (i + 1) / n_teeth
        y0 = Wd * 0.44
        tooth = [(t0, y0), (t1, y0 + Wd * 0.36), (t2, y0)]
        cv.poly([vadd(hand, rot(x, y, ang)) for x, y in tooth], FROST_L if i % 2 == 0 else FROST, OUT, 0.85)
    # glowing edge highlight
    hl = vadd(hand, rot(L * 0.95, Wd * 0.02, ang))
    cv.line([vadd(hand, rot(b0 + 1.0, -Wd * 0.36, ang)), vadd(hand, rot(L * 0.78, -Wd * 0.25, ang)), hl], CYAN_L, max(0.6, 0.7 * scale))
    # rune notches on blade
    for t in (0.28, 0.47, 0.66):
        c = vadd(hand, rot(L * t, -Wd * 0.06, ang))
        for da in (-40, 40):
            p = polar(c, ang + da, 1.3 * scale)
            cv.line([c, p], FROST_DD, 0.65 * scale)
    # icy shard glints
    if glow > 0.3:
        for t, up in ((0.5, 1), (0.75, 0)):
            c = vadd(hand, rot(L * t, -Wd * (0.9 if up else 0.8), ang))
            spark(cv, c[0], c[1], 1.5 * scale, CYAN_L, WHITE, deg=ang, outline=None)


def draw_axe(cv: Canvas, hand, ang, length=22.0, head=7.5, scale=1.0, glow=0.5, double=True):
    """Frost battle-axe; ang = shaft direction from hand to head."""
    L = length * scale
    tip = polar(hand, ang, L)
    butt = polar(hand, ang, -L * 0.35)
    if glow > 0:
        cv.glow(tip[0], tip[1], head * 2.0 * scale, CYAN, int(55 * glow))
    # shaft
    cv.capsule(butt, tip, 1.3 * scale, 1.2 * scale, WOOD, OUT, 1.05)
    cv.line([polar(butt, ang + 180, 1.5 * scale), polar(tip, ang + 180, 2.0 * scale)], WOOD_L, 0.55 * scale)
    # gold bands
    for t in (0.16, 0.40, 0.72):
        c = polar(hand, ang, L * t)
        cv.capsule(polar(c, ang + 90, 1.7 * scale), polar(c, ang - 90, 1.7 * scale), 0.65 * scale, 0.65 * scale, GOLD, OUT, 0.6)
    # pommel
    cv.circle(butt[0], butt[1], 1.8 * scale, GOLD, OUT, 0.95)

    # axe head at tip: crescent blades on +/-90 sides
    h = head * scale
    sides = (1, -1) if double else (1,)
    for sgn in sides:
        # local: along = ang axis, out = perpendicular*side
        def P(a, o):
            return vadd(tip, vadd(vmul(vdir(ang), a), vmul(vdir(ang + 90 * sgn), o)))
        blade = [P(-h * 0.42, 0.8 * scale), P(-h * 0.55, h * 0.95), P(-h * 0.05, h * 1.42),
                 P(h * 0.52, h * 1.18), P(h * 0.72, h * 0.35), P(h * 0.38, 0.8 * scale)]
        cv.poly(blade, FROST_M, OUT, 1.2)
        # bright cutting edge
        edge = [P(-h * 0.42, h * 0.82), P(-h * 0.02, h * 1.28), P(h * 0.48, h * 1.06), P(h * 0.64, h * 0.42)]
        cv.poly(edge, FROST_L, None)
        cv.line([P(-h * 0.40, h * 0.80), P(-h * 0.02, h * 1.26), P(h * 0.48, h * 1.04)], CYAN_L, max(0.55, 0.65 * scale))
        # dark inner facet
        inner = [P(-h * 0.22, h * 0.30), P(-h * 0.34, h * 0.80), P(-h * 0.02, h * 1.02), P(h * 0.28, h * 0.82), P(h * 0.32, h * 0.3)]
        cv.poly(inner, FROST_D, None)
    # center ornament
    cv.circle(tip[0], tip[1], 1.9 * scale, GOLD, OUT, 0.95)
    cv.circle(tip[0], tip[1], 0.9 * scale, CYAN, None)
    if glow > 0.3:
        spark(cv, tip[0] + 1, tip[1] - h * 1.15, 1.5 * scale, CYAN_L, WHITE, outline=None)


def draw_hammer(cv: Canvas, hand, ang, length=22.0, scale=1.0, glow=0.7):
    """Wolf Guard thunder hammer; ang = shaft direction from grip to head."""
    L = length * scale
    head_c = polar(hand, ang, L)
    butt = polar(hand, ang, -L * 0.32)
    if glow > 0:
        cv.glow(head_c[0], head_c[1], 9.5 * scale, BLUE_GLOW, int(65 * glow))
    # shaft
    cv.capsule(butt, head_c, 1.45 * scale, 1.55 * scale, STEEL_D, OUT, 1.15)
    cv.line([polar(butt, ang + 180, 1.1 * scale), polar(head_c, ang + 180, 1.1 * scale)], STEEL, 0.6 * scale)
    cv.capsule(polar(butt, ang + 90, 2.0 * scale), polar(butt, ang - 90, 2.0 * scale), 0.8 * scale, 0.8 * scale, GOLD, OUT, 0.7)
    cv.circle(butt[0], butt[1], 1.9 * scale, GOLD, OUT, 0.95)

    # hammer head block, perpendicular to shaft
    u = vdir(ang)           # along shaft
    v = vdir(ang + 90)      # across
    W = 7.6 * scale         # half-length across
    D = 4.6 * scale         # half-depth along shaft
    def HP(a, b):
        return (head_c[0] + u[0] * a + v[0] * b, head_c[1] + u[1] * a + v[1] * b)
    block = [HP(-D, -W), HP(D * 0.55, -W), HP(D, -W * 0.7), HP(D, W * 0.7), HP(D * 0.55, W), HP(-D, W), HP(-D * 0.7, W * 0.6), HP(-D * 0.7, -W * 0.6)]
    cv.poly(block, STEEL_D, OUT, 1.25)
    # gold end caps
    for sgn in (-1, 1):
        cap = [HP(-D * 0.55, sgn * W * 0.94), HP(D * 0.4, sgn * W * 0.94), HP(D * 0.55, sgn * W * 0.72), HP(-D * 0.45, sgn * W * 0.72)]
        cv.poly(cap, GOLD, OUT, 1.0)
        cv.line([HP(-D * 0.35, sgn * W * 0.86), HP(D * 0.28, sgn * W * 0.86)], GOLD_L, 0.65 * scale)
        # rune inlay
        c = HP(0, sgn * W * 0.40)
        cv.line([polar(c, ang, -1.6 * scale), polar(c, ang, 1.6 * scale)], CYAN, 0.95 * scale)
    # core face plate + wolf/rune emblem
    face = [HP(-D * 0.72, -W * 0.42), HP(D * 0.72, -W * 0.42), HP(D * 0.72, W * 0.42), HP(-D * 0.72, W * 0.42)]
    cv.poly(face, STEEL, OUT, 0.95)
    c = HP(D * 0.0, 0)
    cv.circle(c[0], c[1], 2.1 * scale, NAVY, OUT, 0.85)
    # glowing rune on face
    p1 = HP(-1.1 * scale, -1.1 * scale)
    p2 = HP(-1.1 * scale, 1.1 * scale)
    p3 = HP(0.0, 0.1 * scale)
    p4 = HP(1.2 * scale, -1.1 * scale)
    p5 = HP(1.2 * scale, 1.1 * scale)
    cv.line([p1, p3, p2], CYAN, 0.9 * scale)
    cv.line([p4, p3, p5], CYAN, 0.9 * scale)
    if glow > 0.3:
        spark(cv, c[0], c[1], 1.4 * scale, CYAN_L, WHITE, outline=None)


def draw_gun(cv: Canvas, hand, ang, scale=1.0, recoil=0.0, flash=0.0, seed=1):
    """Space Wolves bolter. ang=barrel direction (0 = right)."""
    sc = scale
    def P(x, y):
        rx, ry = rot(x * sc, y * sc, ang)
        return (hand[0] + rx, hand[1] + ry)

    # stock (behind hand)
    stock = [P(-9.0, -1.7), P(-3.5, -2.3), P(-3.0, 2.0), P(-8.0, 3.0), P(-9.8, 0.8)]
    cv.poly(stock, WOOD_D, OUT, 1.1)
    cv.poly([P(-8.3, -1.0), P(-4.0, -1.4), P(-4.0, -0.2), P(-8.2, 0.2)], WOOD, None)
    # magazine
    mag = [P(0.6, 1.8), P(4.6, 1.8), P(5.4, 6.0), P(2.2, 6.5), P(1.2, 3.4)]
    cv.poly(mag, STEEL_D, OUT, 1.1)
    cv.poly([P(2.0, 2.6), P(3.9, 2.6), P(4.4, 5.2), P(3.2, 5.4)], STEEL, None)
    # main receiver
    body = [P(-4.0, -3.2), P(8.0, -3.2), P(10.0, -2.0), P(10.0, 2.0), P(7.5, 2.8), P(-3.0, 2.6)]
    cv.poly(body, STEEL_D, OUT, 1.25)
    cv.poly([P(-2.4, -2.4), P(7.6, -2.4), P(8.4, -1.2), P(-2.0, -1.0)], STEEL, None)
    cv.poly([P(-2.4, 0.4), P(8.0, 0.4), P(7.0, 1.7), P(-2.0, 1.7)], STEEL_DD, None)
    # gold casing + wolf emblem
    gold_band = [P(-1.2, -3.4), P(3.4, -3.4), P(3.8, 2.8), P(-0.8, 2.8)]
    cv.poly(gold_band, GOLD, OUT, 1.0)
    cv.line([P(-0.6, -2.4), P(3.0, -2.4)], GOLD_L, 0.65 * sc)
    # wolf-head emblem on receiver
    cv.poly([P(0.5, -1.8), P(2.4, -2.0), P(2.8, -0.1), P(1.6, 1.1), P(0.2, 0.3)], GOLD_L, OUT, 0.6)
    cv.line([P(1.2, -0.8), P(1.5, 0.2)], GOLD_DD, 0.55 * sc)
    # fore-grip / under-barrel
    fg = [P(9.0, 1.4), P(16.0, 1.2), P(16.6, 2.6), P(14.5, 5.1), P(11.0, 5.0), P(9.2, 3.2)]
    cv.poly(fg, STEEL_D, OUT, 1.1)
    cv.line([P(11.0, 3.7), P(14.2, 3.7)], STEEL, 0.65 * sc)
    # barrel & muzzle brake
    barrel = [P(9.2, -2.6), P(19.0, -2.6), P(19.5, -1.6), P(19.5, 1.2), P(9.2, 1.2)]
    cv.poly(barrel, STEEL, OUT, 1.15)
    cv.line([P(10.5, -1.8), P(18.2, -1.8)], STEEL_L, 0.65 * sc)
    muzzle = [P(18.0, -3.4), P(22.4, -3.4), P(23.0, -2.2), P(23.0, 1.8), P(18.0, 1.8)]
    cv.poly(muzzle, STEEL_D, OUT, 1.2)
    for mx in (19.6, 21.0):
        cv.line([P(mx, -2.6), P(mx, 1.0)], OUT, 0.75 * sc)
    # top sight / scope rail
    sight = [P(2.0, -5.4), P(8.8, -5.4), P(9.5, -4.4), P(9.0, -3.0), P(2.2, -3.0)]
    cv.poly(sight, NAVY, OUT, 1.0)
    cv.line([P(3.8, -4.9), P(7.2, -4.9)], CYAN, 0.8 * sc)
    # trigger guard
    cv.line([P(2.2, 2.8), P(2.6, 4.0), P(4.6, 4.0), P(5.2, 2.8)], OUT, 1.0 * sc)
    # hand cover / glove will be drawn over by caller
    if flash > 0:
        m = P(23.4, -0.6)
        da = ang
        # starburst muzzle flash
        layers = [(11.5, FIRE_D, 0.0), (9.2, FIRE, 0.0), (5.6, FIRE_L, 0.0), (3.4, WHITE, 0.0)]
        import random
        rnd = random.Random(seed)
        for ri, (rr, col, _) in enumerate(layers):
            pts = []
            n = 12
            for i in range(n):
                a = da + i * 360 / n + rnd.uniform(-6, 6)
                r = rr * sc * (1.0 if i % 2 == 0 else 0.42) * (0.8 + rnd.random() * 0.35)
                pts.append(polar(m, a, r))
            cv.poly(pts, col, OUT if ri == 0 else None, 1.0)
        cv.glow(m[0], m[1], 15 * sc, FIRE, 90)
        spark(cv, m[0], m[1], 2.2 * sc, WHITE, WHITE, outline=None)
        # smoke puffs
        for i in range(3):
            t = i + 1
            sp = polar(m, da - 100 - i * 25 + rnd.uniform(-10, 10), (5 + t * 4.2) * sc)
            puff(cv, sp[0], sp[1], (2.7 - i * 0.45) * sc, FUR_LL if i < 2 else STEEL_L, OUT, 0.8)
        # flying brass
        bp = polar(P(4.0, -3.6), da - 80, 3.5 * sc + recoil * 3)
        cv.poly([(bp[0] - 1, bp[1] - 0.5), (bp[0] + 1, bp[1] - 0.7), (bp[0] + 1.1, bp[1] + 0.5), (bp[0] - 0.9, bp[1] + 0.6)], GOLD_L, OUT, 0.55)


def draw_round_shield(cv: Canvas, cx, cy, r, deg=0.0, base=ICE_D, rim=GOLD, wolf=True, emblem=CYAN):
    """Large Wolf Guard round/oval shield with wolf head emblem."""
    cv.ellipse(cx, cy, r, r * 1.08, STEEL_DD, OUT, 1.3, deg)
    cv.ellipse(cx, cy, r * 0.90, r * 0.98, rim, OUT, 1.05, deg)
    cv.ellipse(cx, cy, r * 0.76, r * 0.84, base, OUT, 1.0, deg)
    cv.ellipse(cx - r * 0.08, cy - r * 0.10, r * 0.60, r * 0.66, ICE, None, deg)
    if wolf:
        # stylized wolf face
        w = r * 0.56
        def T(x, y):
            rx, ry = rot(x * w, y * w, deg)
            return (cx + rx, cy + ry * 1.05)
        # ears
        for sgn in (-1, 1):
            cv.poly([T(sgn * 0.55, -0.3), T(sgn * 0.92, -0.98), T(sgn * 0.22, -0.72)], FUR_L, OUT, 0.75)
            cv.poly([T(sgn * 0.58, -0.44), T(sgn * 0.78, -0.82), T(sgn * 0.38, -0.66)], FUR_D, None)
        cv.blob([T(-0.62, -0.35), T(-0.2, -0.70), T(0.25, -0.66), T(0.66, -0.28), T(0.56, 0.30),
                 T(0.20, 0.80), T(0.0, 0.42), T(-0.22, 0.80), T(-0.58, 0.32)], FUR_L, OUT, 0.85)
        cv.blob([T(-0.30, -0.25), T(0.02, -0.46), T(0.34, -0.22), T(0.20, 0.20), T(-0.08, 0.16)], FUR, None)
        # eyes
        for sgn in (-1, 1):
            e = T(sgn * 0.25, -0.18)
            cv.ellipse(e[0], e[1], r * 0.08, r * 0.055, CYAN_L, OUT, 0.5, deg=deg)
        # nose
        n = T(0.0, 0.16)
        cv.ellipse(n[0], n[1], r * 0.10, r * 0.075, OUT, OUT, 0.5, deg=deg)
        cv.line([T(0, 0.22), T(0, 0.40)], OUT, 0.85)
        cv.line([T(0, 0.40), T(-0.14, 0.50)], OUT, 0.75)
        cv.line([T(0, 0.40), T(0.14, 0.50)], OUT, 0.75)
    # rivets
    for a in (-135, -45, 45, 135):
        p = polar((cx, cy), a + deg, r * 0.84)
        p2 = ((cx + rot(math.cos(math.radians(a)) * r * 0.84, math.sin(math.radians(a)) * r * 0.90, deg)[0],
               cy + rot(math.cos(math.radians(a)) * r * 0.84, math.sin(math.radians(a)) * r * 0.90, deg)[1]))
        rivet(cv, p2[0], p2[1], max(0.6, r * 0.065), GOLD_L)


def blood_stain(cv: Canvas, x, y, r, color=RED_D, n=5, seed=1, alpha=None):
    import random
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0, r * 0.7)
        cv.circle(x + math.cos(a) * d, y + math.sin(a) * d * 0.6, r * rnd.uniform(0.3, 0.6), color, None)
