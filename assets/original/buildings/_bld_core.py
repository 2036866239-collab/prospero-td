"""Core toolkit for v4 tower buildings ("hand-painted pixel" look, same language as anim/_src/puppet.py).

Art grid: 128x160 (sanctuary 160x160). Every art pixel is exported as a 2x2 px block
(256x320 / 320x320), i.e. exactly the same pixel density as the enemy sprite cells.

Pipeline: vector rasterisation at S=4 supersampling -> majority to art-pixel masks ->
per-material shaders (bricks / bevel / cylinder / gold trims) written straight into the
art-pixel canvas -> ink outlines drawn *outside* each shape -> emissive glow + glyphs -> 2x export.
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw

S = 4


def hx(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def clamp(x, a, b):
    return a if x < a else (b if x > b else x)


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ palette
OUT = hx("0b0e16")
OUT2 = hx("161b2b")
OUT3 = hx("242b42")

# black-violet stone (obsidian / basalt masonry)
STONE = [hx(c) for c in ("12101c", "1a1829", "232139", "2f2e4b", "3d3d62", "4f507f", "676998", "8588b6", "a9add4")]
# warm brown-black stone (bases / plinths)
STONE_W = [hx(c) for c in ("17121c", "231c2a", "31283b", "42374e", "574a63", "73637f", "9886a3", "c0aec8")]
GOLD = [hx(c) for c in ("291606", "41240a", "5f370f", "7f4c14", "a1641b", "c27f26", "de9f36", "f3c152", "fcdf7c", "fff1b2")]
RED = [hx(c) for c in ("28050a", "400911", "5a0e16", "77151a", "951e1f", "b32a25", "d23b2c", "ec563c", "ff7a54", "ff9d7a")]
BRONZE = [hx(c) for c in ("28150c", "402415", "5d351d", "7c4926", "9e6134", "bd7d47")]
STEEL = [hx(c) for c in ("0d0f19", "171a29", "23283d", "333a55", "475071", "616e98", "8593be", "b4c0e1")]
CYAN = [hx(c) for c in ("07303f", "0b4a5e", "0f6b81", "1390a3", "1cb8c2", "3ddbdb", "77eee8", "b2f8f2", "e0fefc", "f8ffff")]
ICE = [hx(c) for c in ("0e2d55", "164878", "1f639b", "2b80b9", "3da0d6", "5ebeea", "8bd7f6", "b6e8fb", "ddf6fe", "f7feff")]
FLAME = [hx(c) for c in ("6a130e", "9b2111", "c83917", "ee5b1d", "ff8425", "ffaa31", "ffcc51", "ffe779", "fff5ba")]
WARM = [hx(c) for c in ("5a290b", "8c4411", "bf681b", "e58e29", "ffb245", "ffd36c", "ffefac", "fffadc")]
WOOD = [hx(c) for c in ("22120b", "371f13", "4e2d1a", "683e24", "85532f", "a46c3e")]
IVORY = [hx(c) for c in ("463621", "685233", "8d7246", "b29460", "d0b47e", "ead4a4", "fdf0cb", "fffae4")]

_BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0 - 0.5


def h2(a, b, seed=0):
    """Deterministic 0..1 hash."""
    v = (int(a) * 73856093) ^ (int(b) * 19349663) ^ (int(seed) * 83492791)
    v = (v ^ (v >> 13)) * 1274126177
    v &= 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF) / 65535.0


def R(ramp):
    return np.array(ramp, dtype=np.float32)


class Art:
    """Art-pixel canvas (W x H) holding RGB + binary alpha."""

    def __init__(self, w, h):
        self.W, self.H = w, h
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), bool)

    # ---------------------------------------------------------- rasterisation
    def _ras(self, fn, thr=0.5):
        img = Image.new("L", (self.W * S, self.H * S), 0)
        d = ImageDraw.Draw(img)
        fn(d)
        arr = np.asarray(img, dtype=np.float32).reshape(self.H, S, self.W, S)
        return arr.mean(axis=(1, 3)) >= 255.0 * thr

    def m_poly(self, pts, thr=0.5):
        return self._ras(lambda d: d.polygon([(x * S, y * S) for x, y in pts], fill=255), thr)

    def m_ell(self, cx, cy, rx, ry=None, rot=0.0, n=48):
        ry = rx if ry is None else ry
        pts = []
        r = math.radians(rot)
        c, s = math.cos(r), math.sin(r)
        for i in range(n):
            ang = 2 * math.pi * i / n
            x, y = math.cos(ang) * rx, math.sin(ang) * ry
            pts.append((cx + x * c - y * s, cy + x * s + y * c))
        return self.m_poly(pts)

    def m_line(self, pts, w=1.0, cap=True, thr=0.4):
        w_hi = max(1, int(round(w * S)))

        def fn(d):
            sp = [(x * S, y * S) for x, y in pts]
            d.line(sp, fill=255, width=w_hi, joint="curve")
            if cap:
                r = w_hi / 2.0
                for x, y in (sp[0], sp[-1]):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=255)

        return self._ras(fn, thr)

    def m_ring(self, cx, cy, rx, ry, th, rot=0.0, n=48):
        outer = self.m_ell(cx, cy, rx, ry, rot, n)
        inner = self.m_ell(cx, cy, max(0.3, rx - th), max(0.3, ry - th * ry / rx), rot, n)
        return outer & ~inner

    def m_arc(self, cx, cy, rx, ry, a0, a1, th, rot=0.0, n=40):
        """Annular sector between angles a0..a1 (deg, 0 = right, 90 = down)."""
        pts_o, pts_i = [], []
        for i in range(n + 1):
            a = math.radians(lerp(a0, a1, i / n) + rot)
            pts_o.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry))
            pts_i.append((cx + math.cos(a) * max(0.2, rx - th), cy + math.sin(a) * max(0.2, ry - th * ry / rx)))
        return self.m_poly(pts_o + pts_i[::-1])

    # ---------------------------------------------------------- pixel ops
    def dilate(self, m, n=1, diag=False):
        out = m.copy()
        for _ in range(n):
            o = out.copy()
            o[1:, :] |= out[:-1, :]
            o[:-1, :] |= out[1:, :]
            o[:, 1:] |= out[:, :-1]
            o[:, :-1] |= out[:, 1:]
            if diag:
                o[1:, 1:] |= out[:-1, :-1]
                o[1:, :-1] |= out[:-1, 1:]
                o[:-1, 1:] |= out[1:, :-1]
                o[:-1, :-1] |= out[1:, 1:]
            out = o
        return out

    def ink(self, mask, n=1, diag=False, color=None):
        """Crisp outline OUTSIDE mask (call before filling the interior)."""
        ring = self.dilate(mask, n, diag) & ~mask
        self.set(ring, OUT if color is None else color)

    def set(self, mask, color):
        if isinstance(color, str):
            color = hx(color)
        if isinstance(color, np.ndarray) and color.ndim == 3:
            self.rgb[mask] = color[mask]
        else:
            self.rgb[mask] = np.array(color, np.float32) if not isinstance(color, np.ndarray) else color
        self.a[mask] = True

    def px(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < self.W and 0 <= y < self.H:
            if isinstance(color, str):
                color = hx(color)
            self.rgb[y, x] = np.array(color, np.float32)
            self.a[y, x] = True

    def px_op(self, x, y, color, alpha=1.0):
        x, y = int(x), int(y)
        if 0 <= x < self.W and 0 <= y < self.H and self.a[y, x]:
            if isinstance(color, str):
                color = hx(color)
            self.rgb[y, x] = self.rgb[y, x] * (1 - alpha) + np.array(color, np.float32) * alpha

    def erase(self, mask):
        self.a[mask] = False
        self.rgb[mask] = 0

    # ---------------------------------------------------------- geometry helpers
    def dist(self, mask, side):
        H, W = self.H, self.W
        dm = np.zeros((H, W), np.int32)
        if side == "t":
            for y in range(H):
                cur = mask[y]
                if y == 0:
                    dm[y] = 0
                else:
                    dm[y] = np.where(cur & mask[y - 1], dm[y - 1] + 1, 0)
        elif side == "b":
            for y in range(H - 1, -1, -1):
                cur = mask[y]
                if y == H - 1:
                    dm[y] = 0
                else:
                    dm[y] = np.where(cur & mask[y + 1], dm[y + 1] + 1, 0)
        elif side == "l":
            for x in range(W):
                col = mask[:, x]
                if x == 0:
                    dm[:, x] = 0
                else:
                    dm[:, x] = np.where(col & mask[:, x - 1], dm[:, x - 1] + 1, 0)
        else:
            for x in range(W - 1, -1, -1):
                col = mask[:, x]
                if x == W - 1:
                    dm[:, x] = 0
                else:
                    dm[:, x] = np.where(col & mask[:, x + 1], dm[:, x + 1] + 1, 0)
        return dm

    def rim(self, mask, sides):
        out = np.zeros_like(mask)
        H, W = self.H, self.W
        if "t" in sides:
            prev = np.zeros(W, bool)
            for y in range(H):
                out[y] |= mask[y] & ~prev
                prev = mask[y]
        if "b" in sides:
            nxt = np.zeros(W, bool)
            for y in range(H - 1, -1, -1):
                out[y] |= mask[y] & ~nxt
                nxt = mask[y]
        if "l" in sides:
            prev = np.zeros(H, bool)
            for x in range(W):
                out[:, x] |= mask[:, x] & ~prev
                prev = mask[:, x]
        if "r" in sides:
            nxt = np.zeros(H, bool)
            for x in range(W - 1, -1, -1):
                out[:, x] |= mask[:, x] & ~nxt
                nxt = mask[:, x]
        return out & mask

    def bbox(self, mask):
        ys, xs = np.where(mask)
        if len(ys) == 0:
            return None
        return xs.min(), ys.min(), xs.max(), ys.max()


# ------------------------------------------------------------------ shading helpers
def ramp_at(ramp, lvl, art=None, dither=0.0):
    """lvl: float array in ramp-index units. Optional ordered dither."""
    n = len(ramp)
    if dither and art is not None:
        yy = np.arange(art.H)[:, None] % 4
        xx = np.arange(art.W)[None, :] % 4
        lvl = lvl + _BAYER[yy, xx] * dither
    idx = np.clip(np.rint(lvl).astype(np.int32), 0, n - 1)
    return R(ramp)[idx]


def bevel_lvl(art, mask, base=0.5, top=0.26, left=0.14, bot=0.26, right=0.16, fall=2.6, vgrad=0.0, toplight=True):
    t = art.dist(mask, "t")
    b = art.dist(mask, "b")
    l = art.dist(mask, "l")
    r = art.dist(mask, "r")
    v = base + top * np.exp(-t / fall) + left * np.exp(-l / fall) - bot * np.exp(-b / (fall * 0.85)) - right * np.exp(-r / fall)
    if vgrad:
        bb = art.bbox(mask)
        yy = np.arange(art.H, dtype=np.float32)[:, None]
        v = v + vgrad * (0.5 - (yy - bb[1]) / max(1, bb[3] - bb[1]))
    return np.clip(v, 0.0, 1.0)


def paint_bevel(art, mask, ramp, base=0.5, top=0.26, left=0.14, bot=0.26, right=0.16, fall=2.6,
                vgrad=0.0, dither=0.0, noise=0.0, seed=0, ink=True):
    if ink:
        art.ink(mask)
    lvl = bevel_lvl(art, mask, base, top, left, bot, right, fall, vgrad)
    n = len(ramp)
    lv = lvl * (n - 1)
    if noise:
        ys, xs = np.nonzero(mask)
        for y, x in zip(ys, xs):
            lv[y, x] += (h2(x, y, seed) - 0.5) * 2 * noise
    art.set(mask, ramp_at(ramp, lv, art, dither))


def cyl_lvl(art, mask, base=0.42, peak=0.62, peak_at=0.30, width=0.30, floor=0.30, right_k=0.22):
    """Horizontal cylindrical shading within mask (per-row min/max x). Returns 0..1 brightness."""
    H, W = art.H, art.W
    lvl = np.zeros((H, W), np.float32)
    m = mask
    for y in range(H):
        row = m[y]
        if not row.any():
            continue
        xs = np.nonzero(row)[0]
        x0, x1 = xs[0], xs[-1]
        span = max(1, x1 - x0)
        x = np.arange(W, dtype=np.float32)
        t = (x - x0) / span
        v = floor + peak * np.exp(-((t - peak_at) / width) ** 2)
        # ambient bounce near right edge
        v = v + 0.08 * np.exp(-((t - 0.86) / 0.10) ** 2)
        v = v - right_k * smooth((t - 0.68) / 0.32) * 0.5
        lvl[y] = np.where(row, v, 0)
    return np.clip(lvl * (1.0 + base - 0.42) , 0, 1)


def paint_cyl(art, mask, ramp, base=0.42, peak=0.62, peak_at=0.30, width=0.30, floor=0.30,
              right_k=0.22, dither=0.0, ink=True, vgrad=0.0):
    if ink:
        art.ink(mask)
    lvl = cyl_lvl(art, mask, base, peak, peak_at, width, floor, right_k)
    if vgrad:
        bb = art.bbox(mask)
        yy = np.arange(art.H, dtype=np.float32)[:, None]
        lvl = lvl + vgrad * (0.5 - (yy - bb[1]) / max(1, bb[3] - bb[1]))
    n = len(ramp)
    art.set(mask, ramp_at(ramp, np.clip(lvl, 0, 1) * (n - 1), art, dither))


def brick_paint(art, mask, ramp, bw=12, bh=6, base=0.40, seed=1, jit=0.55, top_hi=0.75, bot_lo=0.6,
                col_grad=0.22, row_grad=0.12, mortar_dark=0.0, chip=0.05, x0=None, y0=None,
                stagger=True, ink=True, hl=1.0, hi_col=None, lo_col=None):
    """Brick masonry inside mask. Per-brick tone jitter + brick top/left highlight + bottom/right shadow + mortar."""
    H, W = art.H, art.W
    n = len(ramp)
    Rr = R(ramp)
    bb = art.bbox(mask)
    if bb is None:
        return
    if x0 is None:
        x0 = bb[0]
    if y0 is None:
        y0 = bb[1]
    if ink:
        art.ink(mask)
    mortar = tuple(Rr[1] * 0.82) if mortar_dark == 0.0 else (0, 0, 0)
    hi_col = Rr[-1] if hi_col is None else np.array(hi_col, np.float32)
    lo_col = Rr[0] if lo_col is None else np.array(lo_col, np.float32)
    span_x = max(1, bb[2] - bb[0] - 1)
    span_y = max(1, bb[3] - bb[1] - 1)
    for y in range(bb[1], bb[3] + 1):
        for x in range(bb[0], bb[2] + 1):
            if not mask[y, x]:
                continue
            ry = (y - y0) // bh
            ly = (y - y0 - ry * bh)
            off = (bw // 2) if (stagger and (ry & 1)) else 0
            bx = (x - x0 + off) // bw
            lx = (x - x0 + off - bx * bw)
            b = h2(bx, ry * 13 + 5, seed)
            tone = base * (n - 1) + (b - 0.5) * 2 * jit
            tone -= col_grad * (n - 1) * ((x - bb[0]) / span_x - 0.5)
            tone -= row_grad * (n - 1) * ((y - bb[1]) / span_y - 0.5)
            art.a[y, x] = True
            if ly == 0 or lx == 0:
                art.rgb[y, x] = mortar
                continue
            if ly == 1:
                tone += top_hi * hl
            elif ly == bh - 1:
                tone -= bot_lo * hl
            if lx == 1:
                if ly <= max(2, bh // 2):
                    tone += top_hi * 0.4 * hl
            elif lx == bw - 1:
                tone -= bot_lo * 0.55 * hl
            idx = int(round(tone))
            if idx >= n:
                art.rgb[y, x] = hi_col
            elif idx <= 0:
                art.rgb[y, x] = lo_col if idx <= 0 and h2(x, y, seed + 3) < 0.5 else Rr[clamp(idx, 0, n - 1)]
            else:
                art.rgb[y, x] = Rr[idx]
    if chip > 0:
        for y in range(bb[1], bb[3] + 1):
            for x in range(bb[0], bb[2] + 1):
                if mask[y, x] and h2(x, y, seed + 7) < chip:
                    art.rgb[y, x] = hi_col * 0.85 + art.rgb[y, x] * 0.15


def rivet(art, x, y, ramp=GOLD, big=False):
    """Tiny gold rivet (2x2 or 3x3 dome)."""
    n = len(ramp)
    x, y = int(round(x)), int(round(y))
    if big:
        for (dx, dy, k) in ((0, 0, n - 1), (1, 0, n - 2), (0, 1, n - 3), (1, 1, n - 5), (2, 0, n - 4), (2, 1, n - 6), (0, 2, n - 6), (1, 2, n - 7), (2, 2, n - 8)):
            if 0 <= x + dx < art.W and 0 <= y + dy < art.H and art.a[y + dy, x + dx]:
                art.rgb[y + dy, x + dx] = R(ramp)[clamp(k, 0, n - 1)]
    else:
        for (dx, dy, k) in ((0, 0, n - 1), (1, 0, n - 3), (0, 1, n - 4), (1, 1, n - 7)):
            if 0 <= x + dx < art.W and 0 <= y + dy < art.H and art.a[y + dy, x + dx]:
                art.rgb[y + dy, x + dx] = R(ramp)[clamp(k, 0, n - 1)]


def crack(art, pts, dark=None, hi=None):
    """Carved crack: 1px dark polyline, optional light pixel right-below."""
    dark = tuple(R(STONE)[0] * 0.7) if dark is None else dark
    hi = None if hi is None else hi
    m = art.m_line(pts, 0.7, cap=False, thr=0.3)
    m &= art.a
    ys, xs = np.nonzero(m)
    art.rgb[ys, xs] = np.array(dark, np.float32)
    if hi is not None:
        for y, x in zip(ys, xs):
            if y + 1 < art.H and x + 1 < art.W and art.a[y + 1, x + 1] and not m[y + 1, x + 1]:
                art.rgb[y + 1, x + 1] = np.array(hi, np.float32)


def glow(art, cx, cy, r, color=None, strength=0.5, power=2.0, ink_only=True, step=0.22, ry=None):
    """Tint already-painted pixels with a soft halo (quantised + bayer dithered so it reads as pixel art)."""
    color = R(CYAN)[6] if color is None else np.array(color, np.float32)
    ry = r if ry is None else ry
    x0, x1 = max(0, int(cx - r - 1)), min(art.W - 1, int(cx + r + 1))
    y0, y1 = max(0, int(cy - ry - 1)), min(art.H - 1, int(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not art.a[y, x]:
                continue
            d = math.hypot((x - cx) / r, (y - cy) / ry)
            if d >= 1.0:
                continue
            al = strength * (1.0 - d * d) ** (0.5 * power)
            al = round(al / step) * step
            if al > 0.02:
                art.rgb[y, x] = art.rgb[y, x] * (1 - al) + color * al


def glow_px(art, cx, cy, r, color=None, alpha=0.85, seed=0, n=None):
    """Sparse glowing dots on transparent background (sparkles / motes)."""
    color = R(CYAN)[6] if color is None else np.array(color, np.float32)
    rnd = random.Random(seed)
    n = int(r * 2.2) if n is None else n
    for _ in range(n):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0.35, 1.0) * r
        x, y = int(round(cx + math.cos(a) * d)), int(round(cy + math.sin(a) * d))
        if 0 <= x < art.W and 0 <= y < art.H and not art.a[y, x]:
            art.rgb[y, x] = color
            art.a[y, x] = True


def spark(art, x, y, r=2.5, color=None, core=None, rot=0.0, ink=False):
    """4-point cartoon star spark (crisp pixel cross + diagonals)."""
    color = R(CYAN)[7] if color is None else np.array(color, np.float32)
    core = R(CYAN)[-1] if core is None else np.array(core, np.float32)
    pts = []
    for i in range(8):
        a = math.radians(rot + i * 45)
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    m = art.m_poly(pts)
    if ink:
        art.ink(m)
        m = art.m_poly(pts)
    art.set(m, color)
    mc = art.m_poly(circle_pts(x, y, max(0.45, r * 0.30)))
    art.set(mc, core)


def circle_pts(cx, cy, rx, ry=None, rot=0.0, n=24):
    ry = rx if ry is None else ry
    pts = []
    r = math.radians(rot)
    c, s = math.cos(r), math.sin(r)
    for i in range(n):
        ang = 2 * math.pi * i / n
        x, y = math.cos(ang) * rx, math.sin(ang) * ry
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def gold_band(art, x0, y0, x1, y1, ramp=GOLD, ink=True, rivets=0, sheen=0.35, dither=0.0, seed=1):
    """Horizontal metal trim bar with strong top highlight, mid sheen and dark underside."""
    m = np.zeros((art.H, art.W), bool)
    m[max(0, int(y0)):int(y1) + 1, max(0, int(x0)):int(x1) + 1] = True
    m &= np.ones_like(m)
    if ink:
        art.ink(m)
    n = len(ramp)
    hgt = max(1, y1 - y0)
    for y in range(int(y0), int(y1) + 1):
        if y < 0 or y >= art.H:
            continue
        t = (y - y0) / hgt  # 0 top .. 1 bottom
        for x in range(int(x0), int(x1) + 1):
            if not (0 <= x < art.W) or not m[y, x]:
                continue
            if t < 0.12:
                k = n - 2 if h2(x // 3, y, seed) > 0.25 else n - 1
            elif t < 0.42:
                k = n - 3 if h2(x // 4, y, seed + 1) > 0.5 + sheen * 0.3 else n - 4
            elif t < 0.75:
                k = n - 5 if h2(x // 5, y, seed + 2) > 0.45 else n - 4
            else:
                k = n - 7 if h2(x // 3, y, seed + 3) > 0.4 else n - 6
            art.rgb[y, x] = R(ramp)[clamp(k, 0, n - 1)]
            art.a[y, x] = True
    if rivets:
        for i in range(rivets):
            rx = lerp(x0 + 3, x1 - 3, i / max(1, rivets - 1)) if rivets > 1 else (x0 + x1) / 2
            rivet(art, rx, (y0 + y1) / 2 - 0.5, ramp, big=(y1 - y0) >= 6)


# ------------------------------------------------------------------ glyphs (5 wide x 7 tall runes)
GLYPHS = [
    ["..#..", ".#.#.", "#...#", "#.#.#", "#...#", ".#.#.", "..#.."],  # eye-diamond
    [".###.", "#...#", "..#..", ".#.#.", "..#..", "#...#", ".###."],  # xor
    ["#...#", "##.##", "#.#.#", "#.#.#", "#.#.#", "##.##", "#...#"],  # pillar
    ["..#..", "..#..", ".###.", "##.##", ".###.", "..#..", "..#.."],  # ankh-like
    ["#....", "##...", "#.#..", "#..#.", "#.#..", "##...", "#...."],  # flame rune
    [".#.#.", "#####", ".###.", "..#..", ".###.", "#####", ".#.#."],  # sun
    ["#...#", ".#.#.", "..#..", ".#.#.", "..#..", ".#.#.", "#...#"],  # wings
    ["#####", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#####"],  # box
    ["..#..", ".#.#.", "#.#.#", "..#..", "..#..", "..#..", ".###."],  # arrow up
    ["#.#.#", "#.#.#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],  # trident
    [".###.", "#...#", "#.#.#", "#.#.#", "#.#.#", "#...#", ".###."],  # circle
    ["#.#.#", "#####", "#.#.#", "..#..", ".###.", "..#..", "..#.."],  # star
]


def glyph_px(art, x, y, idx, color=None, alpha=1.0, scale=1):
    """Paint a rune at art pixel (x,y) top-left. alpha=1 sets pixel (glow on transparent ok)."""
    color = R(CYAN)[7] if color is None else color
    g = GLYPHS[idx % len(GLYPHS)]
    for j, row in enumerate(g):
        for i, ch in enumerate(row):
            if ch != "#":
                continue
            for sy in range(scale):
                for sx in range(scale):
                    px_, py_ = int(x + i * scale + sx), int(y + j * scale + sy)
                    if not (0 <= px_ < art.W and 0 <= py_ < art.H):
                        continue
                    if alpha >= 1.0:
                        art.px(px_, py_, color)
                    else:
                        art.px_op(px_, py_, color, alpha)


def glyph_ring(art, cx, cy, rx, ry, idxs, color=None, alpha=1.0, a0=0, a1=360, size=1):
    """Place runes along an ellipse (dotted rune ring)."""
    color = R(CYAN)[7] if color is None else color
    n = len(idxs)
    for k, gi in enumerate(idxs):
        ang = math.radians(lerp(a0, a1, (k + 0.5) / n))
        gx = cx + math.cos(ang) * rx
        gy = cy + math.sin(ang) * ry
        w, h = 5 * size, 7 * size
        glyph_px(art, round(gx - w / 2), round(gy - h / 2), gi, color, alpha, size)


def crystal(art, cx, cy, hw, hh, ramp=ICE, ink=True, glow_r=None, glow_col=None, streak=True, rot=0.0):
    """Faceted psychic crystal (diamond cut, upper-left lit)."""
    n = len(ramp)
    Rr = R(ramp)
    # main silhouette: elongated hex crystal
    top = (cx, cy - hh)
    bot = (cx, cy + hh)
    ul = (cx - hw * 0.80, cy - hh * 0.30)
    ll = (cx - hw, cy + hh * 0.22)
    ur = (cx + hw * 0.80, cy - hh * 0.30)
    lr = (cx + hw, cy + hh * 0.22)
    outline = [top, ur, lr, bot, ll, ul]
    m_all = art.m_poly(outline)
    if glow_r:
        glow(art, cx, cy, glow_r[0], glow_col, glow_r[1], ry=glow_r[2] if len(glow_r) > 2 else None)
    art.ink(m_all)

    def fac(pts, l0, l1, seed=0, axis="v"):
        fm = art.m_poly(pts) & m_all
        bb = art.bbox(fm)
        if bb is None:
            return
        ys, xs = np.nonzero(fm)
        for y, x in zip(ys, xs):
            if axis == "v":
                t = (y - bb[1]) / max(1, bb[3] - bb[1])
            else:
                t = (x - bb[0]) / max(1, bb[2] - bb[0])
            k = lerp(l0, l1, t) + (h2(x, y, seed) - 0.5) * 0.6
            art.rgb[y, x] = Rr[clamp(int(round(k)), 0, n - 1)]
            art.a[y, x] = True

    # upper-left facet (bright), lower-left (mid), upper-right (mid-dark), lower-right (dark)
    fac([top, ul, (cx, cy - hh * 0.05)], n - 2, n - 4, 1)
    fac([top, (cx, cy - hh * 0.05), ur], n - 3, n - 5, 2)
    fac([ul, ll, (cx, cy + hh * 0.34), (cx, cy - hh * 0.05)], n - 3, n - 5, 3)
    fac([ur, (cx, cy - hh * 0.05), (cx, cy + hh * 0.34), lr], n - 5, n - 7, 4)
    fac([(cx, cy - hh * 0.05), (cx, cy + hh * 0.34), bot], n - 6, n - 8, 5)
    fac([ll, (cx, cy + hh * 0.34), bot], n - 4, n - 6, 6)
    fac([lr, bot, (cx, cy + hh * 0.34)], n - 7, n - 9, 7)
    # inner vertical ridge + bright edges
    ridge = art.m_line([(cx, cy - hh * 0.55), (cx, cy + hh * 0.55)], 0.8, cap=False, thr=0.3) & m_all
    ys, xs = np.nonzero(ridge)
    art.rgb[ys, xs] = Rr[clamp(n - 2, 0, n - 1)]
    art.a[ys, xs] = True
    if streak:
        s1 = art.m_line([(cx - hw * 0.42, cy - hh * 0.42), (cx - hw * 0.62, cy + hh * 0.08)], 0.9, cap=False, thr=0.3) & m_all
        ys, xs = np.nonzero(s1)
        art.rgb[ys, xs] = Rr[n - 1]
        art.a[ys, xs] = True
        s2 = art.m_line([(cx - hw * 0.20, cy - hh * 0.62), (cx - hw * 0.36, cy - hh * 0.25)], 0.7, cap=False, thr=0.3) & m_all
        ys, xs = np.nonzero(s2)
        art.rgb[ys, xs] = Rr[n - 1]
        art.a[ys, xs] = True
    # crisp edge glints
    m_tl = art.m_line([top, ul], 0.8, cap=False, thr=0.3) & m_all
    ys, xs = np.nonzero(m_tl)
    art.rgb[ys, xs] = Rr[n - 2]
    art.a[ys, xs] = True
    return m_all


def crystal_spire(art, x0, x1, yb, xa, ramp=ICE, lean=0.0, ink=True, facet_hi=True):
    """Tall ice shard: base spanning x0..x1 at row yb, apex (xa, at top), faceted lit-left."""
    n = len(ramp)
    Rr = R(ramp)
    xm = (x0 + x1) / 2.0
    apex = (xa, 0)
    # find apex y externally: caller passes yb and actual apex via attribute trick: use lean as (xa, ya)
    return None


def ice_shard(art, x0, x1, yb, xa, ya, ramp=ICE, ink=True, seed=0, spread=0.0):
    """Tapered crystal shard with 3 vertical facets (left lit, mid, right dark) + streak highlight."""
    n = len(ramp)
    Rr = R(ramp)
    # shoulder points give the shard a slight 'cut gem' break
    xs_ = [x0, x1]
    pts = [(x0, yb), (xa - (xa - x0) * 0.10, ya + (yb - ya) * 0.28), (xa, ya),
           (xa + (x1 - xa) * 0.10, ya + (yb - ya) * 0.28), (x1, yb)]
    m = art.m_poly(pts)
    if ink:
        art.ink(m)
    bb = art.bbox(m)
    if bb is None:
        return m
    xl, xr = bb[0], bb[2]
    for y in range(bb[1], bb[3] + 1):
        row = np.nonzero(m[y])[0]
        if len(row) == 0:
            continue
        a, b = row[0], row[-1]
        w = max(1, b - a)
        for x in range(a, b + 1):
            t = (x - a) / w
            if t < 0.22:
                k = n - 2
            elif t < 0.50:
                k = n - 4 + (0.0 if h2(x, y, seed) > 0.2 else 0.4)
            elif t < 0.78:
                k = n - 6
            else:
                k = n - 8
            # darken slightly towards base
            k -= 0.012 * (y - bb[1])
            if t < 0.10:
                k = n - 1
            art.rgb[y, x] = Rr[clamp(int(round(k)), 0, n - 1)]
            art.a[y, x] = True
    # bright streak down the lit facet
    sx = lerp(x0, xa, 0.35)
    streak = art.m_line([(sx, ya + (yb - ya) * 0.22), (sx + 1.2, ya + (yb - ya) * 0.72)], 1.0, cap=False, thr=0.35) & m
    ys, xs = np.nonzero(streak)
    art.rgb[ys, xs] = Rr[n - 1]
    art.a[ys, xs] = True
    # ridge line between mid & dark facet
    rx = lerp(xa, xr, 0.45)
    ridge = art.m_line([(xa, ya + 2), (rx, yb)], 0.7, cap=False, thr=0.3) & m
    ys, xs = np.nonzero(ridge)
    art.rgb[ys, xs] = Rr[clamp(n - 3, 0, n - 1)]
    art.a[ys, xs] = True
    return m


def flame_shape(art, cx, base_y, top_y, half_w, ramp=FLAME, seed=0, sway=0.0, ink=False, layers=None,
                wobble=0.16, ink_col=None):
    """Layered cartoon flame from base_y up to top_y (bulging base, licking tongues, tapering tip).
    layers = list of (scale, ramp_index_bottom, ramp_index_top) from outer to inner."""
    n = len(ramp)
    Rr = R(ramp)
    if layers is None:
        layers = [(1.00, n - 3.9, n - 6.6), (0.82, n - 2.7, n - 5.0), (0.62, n - 1.2, n - 2.8)]
    H = base_y - top_y
    shapes = []
    for li, (sc, kb, kt) in enumerate(layers):
        right, left = [], []
        nseg = 18
        for i in range(nseg + 1):
            t = i / nseg
            y = base_y - H * t * sc
            prof = ((1.0 - t ** 1.45) ** 0.70) * (0.84 + 0.16 * math.sin(t * 6.6 + seed * 1.7 + li * 0.8))
            w = half_w * sc * prof
            wob = half_w * wobble * math.sin(t * 5.2 + seed + li * 1.3) * t + sway * t * t * 3.4
            right.append((cx + w + wob, y))
            left.append((cx - w + wob, y))
        pts = right + left[::-1]
        shapes.append((pts, kb, kt))
    m_outer = art.m_poly(shapes[0][0])
    if ink:
        art.ink(m_outer, color=ink_col)
        m_outer = art.m_poly(shapes[0][0])
    for li, (pts, kb, kt) in enumerate(shapes):
        m = art.m_poly(pts)
        if li > 0:
            m &= m_outer
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            t = clamp((base_y - y) / max(1.0, H), 0.0, 1.0)
            kk = lerp(kb, kt, t ** 0.9) + (h2(x // 2, y // 2, seed + li) - 0.5) * 0.9
            art.rgb[y, x] = Rr[clamp(int(round(kk)), 0, n - 1)]
            art.a[y, x] = True
    return m_outer


def ellipse_shadow(art, cx, cy, rx, ry, color=None, alpha=0.35):
    """Soft dark ellipse ground contact shadow (only on transparent bg -> painted as solid dark ring? skipped)."""
    return
