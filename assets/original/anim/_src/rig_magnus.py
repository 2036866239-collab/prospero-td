"""Magnus the Red (primarch) - awakening cutscene sprites (v4 redesign).

Art grid 256x256 -> 512x512 RGBA (2x nearest), bottom_centre anchor.
Three coherent states sharing the same rig parts: throne / stand / rage.

Design (codex-accurate Crimson King):
  - crimson-skinned, tall & regal primarch (heroic proportions, NOT stocky)
  - single huge glowing eye at the centre of the brow, set in a golden eye-crown
  - pair of giant golden curved horn-crowns sweeping up from the temples
  - long red mane + majestic red beard with gold rings
  - ornate crimson & gold power armour, long crimson cape, gold eye medallion
  - tall golden staff topped with an eye-shaped crystal
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ANIM_DIR = HERE.parent
WORK_DIR = HERE.parents[3] / "_work" / "magnus_v2"
sys.path.insert(0, str(HERE))

from puppet import *  # noqa: F401,F403  (Canvas, OUT, GOLD, bez helpers, glow etc.)

W = H = 256

# ---------------------------------------------------------------------------
# Palette - Crimson King
# ---------------------------------------------------------------------------
SK = "#c23a2c"        # crimson skin
SK_L = "#e6604a"
SK_LL = "#ff9d7a"
SK_D = "#8f2324"
SK_DD = "#5c1520"

HR = "#a8201f"        # mane / beard
HR_L = "#db3a29"
HR_LL = "#f76a3c"
HR_D = "#761319"
HR_DD = "#470b13"

AR = "#9e1f2c"        # crimson power armour
AR_L = "#d63e3c"
AR_LL = "#f76c55"
AR_D = "#671327"
AR_DD = "#3d0a18"

CP = "#8b1a29"        # cape
CP_L = "#b82c33"
CP_LL = "#e04c41"
CP_D = "#5b1021"
CP_DD = "#370916"

GD = "#e3a73c"        # gold
GD_L = "#ffe68f"
GD_LL = "#fff7cf"
GD_D = "#a36b22"
GD_DD = "#643f10"

ST = "#3c3549"        # throne dark stone
ST_L = "#5b5273"
ST_D = "#2a2438"
ST_DD = "#181422"

CY = "#5fe0ff"
CY_L = "#cdf8ff"
CY_M = "#2fb2e8"
CY_D = "#1a72b8"
CY_DD = "#144a86"
WH = "#ffffff"

WARM = "#ffb14a"


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------
def bez(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        a, b, c, d = mt ** 3, 3 * mt * mt * t, 3 * mt * t * t, t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


def open_spline(pts, steps=8):
    """Catmull-Rom spline through pts (ends clamped)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def _frames(center):
    """Per-point (x, y, nx, ny, tx, ty): left normal n, tangent t."""
    n = len(center)
    fr = []
    for i, (x, y) in enumerate(center):
        if i == 0:
            dx, dy = center[1][0] - x, center[1][1] - y
        elif i == n - 1:
            dx, dy = x - center[i - 1][0], y - center[i - 1][1]
        else:
            dx, dy = center[i + 1][0] - center[i - 1][0], center[i + 1][1] - center[i - 1][1]
        l = math.hypot(dx, dy) or 1e-6
        fr.append((x, y, -dy / l, dx / l, dx / l, dy / l))
    return fr


def _rad(r0, r1, t, pw):
    return r0 + (r1 - r0) * (t ** pw)


def ribbon_outline(center, r0, r1, pw=0.9):
    fr = _frames(center)
    n = len(fr) - 1
    L, R = [], []
    for i, (x, y, nx, ny, tx, ty) in enumerate(fr):
        r = _rad(r0, r1, i / n, pw)
        L.append((x + nx * r, y + ny * r))
        R.append((x - nx * r, y - ny * r))
    return L + R[::-1]


def taper_band(center, r0, r1, k0, k1, side=1, pw=0.9, t0=0.0, t1=1.0):
    """Polygon between k0*radius and k1*radius on `side` (+1 left normal / -1 right) for t in [t0,t1]."""
    fr = _frames(center)
    n = len(fr) - 1
    i0, i1 = int(round(t0 * n)), int(round(t1 * n))
    A, B = [], []
    for i in range(i0, i1 + 1):
        x, y, nx, ny, tx, ty = fr[i]
        r = _rad(r0, r1, i / n, pw)
        A.append((x + side * nx * r * k0, y + side * ny * r * k0))
        B.append((x + side * nx * r * k1, y + side * ny * r * k1))
    return A + B[::-1]


def curved_taper(cv, ctrl, r0, r1, fill, ow=2.4, outline=OUT, hi=None, sh=None, lit=1, pw=0.9, n=24,
                 hi_k=(0.30, 0.82), sh_k=(-0.92, -0.34), hi_t=(0.08, 0.78), sh_t=(0.12, 0.92)):
    """Tapered ribbon along cubit bezier ctrl=(p0,p1,p2,p3). Returns centre polyline."""
    center = bez(ctrl[0], ctrl[1], ctrl[2], ctrl[3], n)
    poly = ribbon_outline(center, r0, r1, pw)
    cv.poly(poly, fill, outline, ow)
    if sh is not None:
        cv.poly(taper_band(center, r0, r1, sh_k[0], sh_k[1], lit, pw, sh_t[0], sh_t[1]), sh, None)
    if hi is not None:
        cv.poly(taper_band(center, r0, r1, hi_k[0], hi_k[1], lit, pw, hi_t[0], hi_t[1]), hi, None)
    return center


def lens_pts(cx, cy, rx, ry, deg=0.0, n=16, bulge=0.9):
    """Almond / eye shape: pointed ends at local (+-rx, 0), rotated by deg."""
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((-math.cos(a) * rx, -(math.sin(a) ** bulge) * ry))
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((math.cos(a) * rx, (math.sin(a) ** bulge) * ry))
    return [(cx + rot(x, y, deg)[0], cy + rot(x, y, deg)[1]) for x, y in pts]


def diamond_pts(cx, cy, rx, ry=None, deg=0.0):
    ry = rx if ry is None else ry
    pts = [(0, -ry), (rx, 0), (0, ry), (-rx, 0)]
    return [(cx + rot(x, y, deg)[0], cy + rot(x, y, deg)[1]) for x, y in pts]


# ---------------------------------------------------------------------------
# Reusable parts: glowing eye, horn, staff, pauldron, cape locks, flames
# ---------------------------------------------------------------------------
def draw_eye(cv, cx, cy, rx=15.5, ry=10.6, deg=0.0, mode="bright", frame=True, ow=2.6,
             glow_r=1.0, rays=False, rim_w=1.0):
    """Magnus' single eye / crystal eye. mode: dim | calm | bright | rage."""
    halo = {"dim": (40, 9.0, 0.55), "calm": (58, 10.5, 0.75), "bright": (84, 12.5, 0.95), "rage": (130, 21.0, 1.5)}[mode]
    cv.glow(cx, cy, max(ry * 1.5, halo[1] * glow_r), BLUE_GLOW, halo[0])
    cv.glow(cx, cy, max(ry * 1.15, halo[1] * 0.66 * glow_r), CYAN, halo[0])

    if rays:
        for k in range(16):
            a = math.radians(k * 22.5 + 11.0)
            dy = math.sin(a) * (ry / rx)
            p0 = (cx + rot(math.cos(a) * rx * 1.16, dy * rx * 1.16, deg)[0],
                  cy + rot(math.cos(a) * rx * 1.16, dy * rx * 1.16, deg)[1])
            rr = rx * (1.78 if k % 2 == 0 else 1.46)
            p1 = (cx + rot(math.cos(a) * rr, dy * rr, deg)[0], cy + rot(math.cos(a) * rr, dy * rr, deg)[1])
            sx, sy = rot(math.cos(a + 1.5708) * 2.0, math.sin(a + 1.5708) * 2.0 * (ry / rx) * 1.6, deg)
            cv.poly([(p0[0] + sx, p0[1] + sy), p1, (p0[0] - sx, p0[1] - sy)], WH, None)

    if frame:
        cv.poly(lens_pts(cx, cy, rx, ry, deg, 18), GD, OUT, ow)
        # lower rim shade
        cv.poly(lens_pts(cx + rot(0.5, 0.9, deg)[0], cy + rot(0.5, 0.9, deg)[1], rx * 0.90, ry * 0.84, deg, 14), GD_D, None)
        cv.poly(lens_pts(cx + rot(0.2, 0.4, deg)[0], cy + rot(0.2, 0.4, deg)[1], rx * 0.86, ry * 0.74, deg, 14), GD, None)
        # upper-left rim glint
        arc = []
        for i in range(10):
            a = math.pi * (0.10 + 0.40 * i / 9)
            x, y = -math.cos(a) * rx * 0.80, -(math.sin(a) ** 0.9) * ry * 0.70
            rx_, ry_ = rot(x, y, deg)
            arc.append((cx + rx_, cy + ry_))
        cv.line(arc, GD_LL, max(1.1, 1.5 * rim_w))
        # inner socket
        cv.poly(lens_pts(cx, cy, rx * 0.80, ry * 0.74, deg, 16), "#150a1a", OUT, ow * 0.55)

    ex, ey = rx * 0.68, ry * 0.60
    if mode == "rage":
        cv.poly(lens_pts(cx, cy, ex * 1.10, ey * 1.14, deg, 16), CY_L, OUT, ow * 0.5)
        cv.poly(lens_pts(cx, cy, ex * 0.98, ey * 1.02, deg, 16), WH, None)
        cv.poly(circle_pts(cx, cy, ex * 0.50, ey * 0.84, deg, 14), CY_L, None)
        cv.poly(circle_pts(cx, cy, ex * 0.30, ey * 0.68, deg, 12), WH, None)
        # horizontal flare wings
        for sgn in (-1, 1):
            p0 = vadd((cx, cy), rot(sgn * ex * 0.7, 0, deg))
            tip = vadd((cx, cy), rot(sgn * rx * 1.34, 0, deg))
            cv.poly([vadd(p0, rot(0, -ey * 0.42, deg)), tip, vadd(p0, rot(0, ey * 0.42, deg))], WH, None)
    elif mode == "bright":
        cv.poly(lens_pts(cx, cy, ex, ey, deg, 16), CY_M, OUT, ow * 0.5)
        cv.poly(lens_pts(cx, cy, ex * 0.82, ey * 0.84, deg, 16), CY, None)
        cv.poly(lens_pts(cx, cy, ex * 0.54, ey * 0.72, deg, 14), CY_L, None)
        cv.poly(circle_pts(cx, cy, ex * 0.15, ey * 0.62, deg, 12), "#0b2342", None)
        cv.poly(circle_pts(cx - 0.3, cy - 0.4, ex * 0.07, ey * 0.38, deg, 10), WH, None)
        g = vadd((cx, cy), rot(-ex * 0.46, -ey * 0.40, deg))
        cv.circle(g[0], g[1], max(1.2, ex * 0.14), WH, None)
    else:  # dim / calm
        cv.poly(lens_pts(cx, cy, ex, ey, deg, 16), CY_D, OUT, ow * 0.5)
        cv.poly(lens_pts(cx, cy, ex * 0.82, ey * 0.84, deg, 16), CY_M, None)
        cv.poly(lens_pts(cx, cy, ex * 0.52, ey * 0.68, deg, 14), CY, None)
        cv.poly(circle_pts(cx, cy, ex * 0.17, ey * 0.58, deg, 12), "#0b2342", None)
        g = vadd((cx, cy), rot(-ex * 0.44, -ey * 0.40, deg))
        cv.circle(g[0], g[1], max(1.1, ex * 0.13), CY_L, None)


def draw_horn(cv, base, c1, c2, tip, r0=7.2, r1=1.0, lit=1, ow=2.7, ribs=5, pw=0.82):
    """Giant golden curved horn with highlight / shade bands and rib rings."""
    center = bez(base, c1, c2, tip, 30)
    poly = ribbon_outline(center, r0, r1, pw)
    cv.poly(poly, GD, OUT, ow)
    cv.poly(taper_band(center, r0, r1, 0.26, 0.94, -lit, pw, 0.02, 0.98), GD_D, None)
    cv.poly(taper_band(center, r0, r1, 0.62, 0.94, -lit, pw, 0.04, 0.95), GD_DD, None)
    cv.poly(taper_band(center, r0, r1, 0.30, 0.88, lit, pw, 0.02, 0.96), GD_L, None)
    cv.poly(taper_band(center, r0, r1, 0.60, 0.88, lit, pw, 0.05, 0.80), GD_LL, None)
    fr = _frames(center)
    n = len(fr) - 1
    for k in range(ribs):
        t = 0.16 + 0.66 * (k / max(1, ribs - 1))
        i = int(round(t * n))
        x, y, nx, ny, tx, ty = fr[i]
        r = _rad(r0, r1, t, pw)
        p1 = (x + nx * r * 0.86, y + ny * r * 0.86)
        p2 = (x - nx * r * 0.86, y - ny * r * 0.86)
        cv.line([p1, (x + tx * r * 0.28, y + ty * r * 0.28), p2], GD_D, max(1.3, r * 0.26))
        cv.line([p1, (x + tx * r * 0.14, y + ty * r * 0.14)], GD_DD, max(1.0, r * 0.16))
    # bright tip
    cv.circle(tip[0], tip[1], max(1.7, r1 + 1.1), GD_LL, None)


def flame_tongue(cv, base, tip, width, bend=0.0, fill=CY, core=CY_L, outline=OUT, ow=2.2, hot=0.62):
    """Curved flame tongue (ribbon) from base to tip; bright core in the root."""
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    L = math.hypot(dx, dy) or 1.0
    c1 = (bx + dx * 0.30 + bend * 0.55, by + dy * 0.30 + bend * 0.10)
    c2 = (bx + dx * 0.72 + bend * 0.95, by + dy * 0.72 - bend * 0.15)
    center = bez(base, c1, c2, tip, 22)
    poly = ribbon_outline(center, width * 0.5, 0.7, 0.95)
    cv.poly(poly, fill, outline, ow)
    if core is not None and hot > 0:
        m = max(4, int(len(center) * hot))
        inner = ribbon_outline(center[:m], width * 0.27, 0.5, 0.95)
        cv.poly(inner, core, None)
    return center


def bolt(cv, pts, width=2.0, color=CY_L, core=WH, seed=0, amp=0.0, ow=0.9, glow=True, glow_w=5.0, glow_a=130):
    """Jagged lightning polyline with glow + outline + white core."""
    path = list(pts) if amp <= 0 else []
    if amp > 0:
        import random
        rnd = random.Random(seed)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / l, dx / l
            steps = max(2, int(l / 14))
            for s in range(steps):
                t = s / steps
                o = (rnd.random() * 2 - 1) * amp * math.sin(math.pi * t) if s else 0.0
                path.append((a[0] + dx * t + nx * o, a[1] + dy * t + ny * o))
        path.append(pts[-1])
    if glow:
        cv.glow_line(path, color, glow_w, glow_a)
    cv.line(path, OUT, width + 2 * ow)
    cv.line(path, color, width)
    cv.line(path, core, max(0.8, width * 0.42))


def mote(cv, x, y, r, color=CY, core=CY_L, outline=None, kind="diamond"):
    if kind == "diamond":
        cv.poly(diamond_pts(x, y, r * 0.7, r), color, outline, 1.5)
        cv.poly(diamond_pts(x - r * 0.12, y - r * 0.15, r * 0.28, r * 0.42), core, None)
    elif kind == "dot":
        cv.circle(x, y, r, color, outline, 1.5)
        cv.circle(x - r * 0.28, y - r * 0.28, r * 0.42, core, None)
    else:
        spark(cv, x, y, r, color, core, deg=0.0, outline=outline)


def add_ground_shadow(img: Image.Image, cx, cy, rx, ry, alpha=150.0):
    """Soft elliptical contact shadow at art-pixel resolution (kept semi-transparent)."""
    art = img.width // 2
    yy, xx = np.mgrid[0:art, 0:art].astype(np.float32) + 0.5
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    a = np.clip((1.0 - d) * 3.2, 0.0, 1.0) * alpha
    a = np.round(a / 255.0 * 6) / 6.0 * 255.0  # quantise like old sheets
    a = np.repeat(np.repeat(a, 2, axis=0), 2, axis=1)
    arr = np.asarray(img).astype(np.uint8).copy()
    empty = arr[..., 3] == 0
    sh_rgb = np.array([10, 8, 14], dtype=np.uint8)
    out = arr.copy()
    m = empty & (a > 20)
    out[m, 0], out[m, 1], out[m, 2] = sh_rgb
    out[m, 3] = np.clip(a[m], 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


# ---------------------------------------------------------------------------
# STAFF (vertical, local helper)
# ---------------------------------------------------------------------------
def draw_staff(cv, butt, ang=-90.0, head_len=204.0, s=1.0, mode="bright", power=1.0, rays=True, ow=2.8):
    """Long golden staff; butt at `butt`, shaft direction `ang`; eye-crystal head at butt + u*head_len."""
    u = vdir(ang)
    n = (-u[1], u[0])  # across shaft (for ang=-90: n = (1, 0) -> right)

    def U(d, a=0.0):
        return (butt[0] + u[0] * d + n[0] * a, butt[1] + u[1] * d + n[1] * a)

    head = U(head_len)
    neck = U(head_len - 26.0 * s)

    # glow behind crystal
    hr = {"dim": 26, "calm": 30, "bright": 38, "rage": 50}[mode] * s * power
    cv.glow(head[0], head[1], hr, BLUE_GLOW, 125 if mode == "rage" else 95)
    cv.glow(head[0], head[1], hr * 0.62, CYAN, 115)

    # halo arcs around crystal (stand / rage)
    if mode in ("bright", "rage"):
        for rr, col, w in ((30.0, CY_L, 1.6), (36.0, CY, 1.2)):
            for a0, a1 in (((-155, -115), (-65, -25), (25, 65), (115, 155)) if mode == "bright"
                           else ((-160, -125), (-55, -20), (20, 55), (125, 160), (-10, 10), (170, 190))):
                pts = arc_pts(head[0], head[1], rr * s, rr * s, a0, a1, 10)
                cv.line(pts, col, w * s, cap=False)

    # ---- shaft ----
    cv.capsule(U(-1.5), neck, 4.0 * s, 3.5 * s, GD_D, OUT, ow)
    cv.line([U(4.0, -1.6 * s), U(head_len - 32.0 * s, -1.6 * s)], GD, 1.7 * s)
    cv.line([U(4.0, -2.2 * s), U(head_len - 32.0 * s, -2.2 * s)], GD_L, 0.9 * s)
    cv.line([U(4.0, 1.9 * s), U(head_len - 32.0 * s, 1.9 * s)], GD_DD, 1.4 * s)

    # grip wrap (crimson leather)
    g0, g1 = 0.44, 0.58
    c1, c2 = U(head_len * g0), U(head_len * g1)
    cv.capsule(c1, c2, 4.7 * s, 4.7 * s, CP_L, OUT, 2.2)
    for k in range(5):
        t = 0.12 + 0.19 * k
        p = lerp_pt(c1, c2, t)
        cv.line([(p[0] - 3.4 * s, p[1] - 1.6 * s), (p[0] + 3.4 * s, p[1] + 1.6 * s)], CP_D, 1.3 * s)

    # gold rings
    for t in (0.13, 0.32, 0.69, 0.84):
        c = U(head_len * t)
        cv.capsule((c[0] - n[0] * 5.2 * s, c[1] - n[1] * 5.2 * s), (c[0] + n[0] * 5.2 * s, c[1] + n[1] * 5.2 * s),
                   2.3 * s, 2.3 * s, GD, OUT, 2.0)
        cv.line([(c[0] - n[0] * 4.2 * s - u[0] * 0.6, c[1] - n[1] * 4.2 * s - u[1] * 0.6),
                 (c[0] + n[0] * 1.0 * s - u[0] * 0.6, c[1] + n[1] * 1.0 * s - u[1] * 0.6)], GD_L, 1.2 * s)
        cv.circle(c[0] + n[0] * 0.2, c[1] + n[1] * 0.2, 1.25 * s, CY, OUT, 1.0)

    # butt cap
    cv.circle(butt[0], butt[1], 5.2 * s, GD, OUT, ow * 0.85)
    cv.circle(butt[0] - 1.4 * s, butt[1] - 1.4 * s, 1.8 * s, GD_L, None)
    cv.circle(butt[0], butt[1] + 0.2, 2.0 * s, GD_D, None)

    # ---- collar under head ----
    for d, r in ((26.0, 6.0), (31.5, 4.6)):
        c = U(head_len - d * s)
        cv.ellipse(c[0], c[1], r * s, r * s * 0.72, GD, OUT, 2.2, deg=ang + 90)
        cv.ellipse(c[0] - 0.8 * s, c[1] - 0.8 * s, r * s * 0.5, r * s * 0.32, GD_L, None, deg=ang + 90)
    cg = U(head_len - 28.8 * s)
    cv.circle(cg[0], cg[1], 2.5 * s, CY, OUT, 1.4)
    cv.circle(cg[0] - 0.6 * s, cg[1] - 0.6 * s, 0.9 * s, CY_L, None)

    # ---- finials (crown of the crystal) ----
    top = U(head_len)
    # top spike
    cv.poly([U(head_len + 22 * s, -6.2 * s), U(head_len + 39 * s, 0), U(head_len + 22 * s, 6.2 * s)], GD, OUT, 2.6)
    cv.poly([U(head_len + 24 * s, -2.6 * s), U(head_len + 35.5 * s, 0), U(head_len + 24 * s, 2.2 * s)], GD_L, None)
    # side prongs (curling out and up)
    for sgn in (-1, 1):
        ctrl = [U(head_len + 4 * s, sgn * 10.5 * s), U(head_len + 12 * s, sgn * 18 * s),
                U(head_len + 20 * s, sgn * 20 * s), U(head_len + 27 * s, sgn * 15 * s)]
        curved_taper(cv, ctrl, 4.6 * s, 1.0, GD, ow=2.4, hi=GD_L, sh=GD_D, lit=-sgn, pw=0.85)
        ctrl2 = [U(head_len - 14 * s, sgn * 9.0 * s), U(head_len - 12 * s, sgn * 16 * s),
                 U(head_len - 6 * s, sgn * 19 * s), U(head_len + 1 * s, sgn * 17.5 * s)]
        curved_taper(cv, ctrl2, 3.6 * s, 0.9, GD, ow=2.2, hi=GD_L, sh=GD_D, lit=-sgn, pw=0.85)

    # ---- crystal eye frame ----
    draw_eye(cv, head[0], head[1], rx=21.5 * s, ry=13.6 * s, deg=ang, mode=mode, frame=True, ow=ow,
             glow_r=1.0 if mode != "rage" else 1.25, rays=rays)

    if mode == "rage":
        # fire flickering around the crystal
        for sgn, bend, ln in ((-1, -6, 20), (1, 7, 18), (-1, -9, 14), (1, 8, 16)):
            b = U(head_len + 16 * s, sgn * 7 * s)
            t = U(head_len + 16 * s + ln * s, sgn * (11 + ln * 0.4) * s)
            flame_tongue(cv, b, t, 8.5 * s, bend=bend, fill=CY, core=CY_L, ow=2.2, hot=0.55)
        cv.glow(head[0], head[1], 34 * s, WH, 90)
        spark(cv, head[0], head[1], 7.0 * s, WH, WH, outline=None)


# ---------------------------------------------------------------------------
# CAPE / HAIR locks
# ---------------------------------------------------------------------------
def draw_cape_stand(cv):
    main = [(96, 100), (80, 120), (70, 150), (66, 186), (66, 218), (72, 238), (84, 243),
            (104, 239), (128, 243), (152, 239), (178, 244), (206, 241), (228, 245), (240, 236),
            (236, 214), (225, 184), (211, 154), (195, 128), (178, 110), (160, 100), (128, 104)]
    cv.poly(smooth_closed(main, 5), CP, OUT, 3.0)
    # inner lining shadow near body
    cv.blob([(104, 108), (100, 150), (104, 196), (116, 232), (140, 236), (150, 200), (146, 160), (138, 122)], CP_D, None, steps=5)

    # flowing fold locks (painted back-to-front: far right first)
    locks = [
        ([(174, 112), (202, 148), (226, 192), (245, 236)], 15.0, 1.2, CP, CP_L, CP_D, -1),
        ([(160, 116), (186, 158), (208, 202), (224, 249)], 14.0, 1.2, CP_L, CP_LL, CP, -1),
        ([(146, 120), (168, 164), (186, 208), (200, 250)], 13.5, 1.2, CP, CP_L, CP_D, -1),
        ([(128, 124), (142, 168), (156, 212), (170, 250)], 13.0, 1.2, CP, CP_L, CP_D, -1),
        ([(108, 122), (113, 166), (121, 208), (132, 250)], 12.0, 1.1, CP_L, CP_LL, CP, -1),
        ([(92, 112), (84, 150), (82, 194), (90, 247)], 11.0, 1.0, CP, CP_L, CP_D, -1),
    ]
    for ctrl, r0, r1, fill, hi, sh, lit in locks:
        curved_taper(cv, ctrl, r0, r1, fill, ow=2.6, hi=hi, sh=sh, lit=lit, pw=0.9,
                     hi_k=(0.18, 0.86), sh_k=(-0.86, -0.20), hi_t=(0.14, 0.86), sh_t=(0.10, 0.92))
        # crease line
        center = bez(*ctrl, 20)
        cv.line(center[:14], CP_DD, 1.3)

    # gold border trim along the billowing outer right edge
    trim = [(176, 106), (196, 128), (214, 156), (230, 190), (241, 222), (242, 236)]
    cv.polyline_outlined(open_spline(trim, 6), GD, 2.6, OUT, 1.4)
    cv.line(open_spline([(p[0] - 0.4, p[1] - 0.9) for p in trim], 6), GD_L, 1.0)

    # shoulder clasps
    for (x, y, d) in ((98, 103, 10), (160, 103, -10)):
        cv.ellipse(x, y, 6.2, 5.0, GD, OUT, 2.2, deg=d)
        cv.ellipse(x - 0.8, y - 0.8, 3.4, 2.6, GD_L, None, deg=d)
        cv.circle(x, y, 1.8, CY, OUT, 1.2)


def draw_hair_back_stand(cv):
    # crown hair behind the skull
    cv.blob([(114, 46), (126, 40), (140, 44), (149, 56), (148, 72), (138, 64), (128, 54), (118, 62), (110, 74), (107, 58)],
            HR, OUT, 2.8, steps=6)
    # left short tufts
    curved_taper(cv, [(112, 52), (98, 56), (88, 70), (82, 92)], 8.0, 1.4, HR, ow=2.6, hi=HR_L, sh=HR_D, lit=1, pw=0.9)
    curved_taper(cv, [(112, 62), (100, 72), (92, 88), (92, 108)], 8.0, 1.2, HR, ow=2.6, hi=HR_L, sh=HR_D, lit=1, pw=0.9)
    # right long mane flowing behind the shoulder
    curved_taper(cv, [(142, 46), (162, 50), (178, 70), (186, 100)], 9.0, 1.4, HR, ow=2.6, hi=HR_L, sh=HR_D, lit=-1, pw=0.9)
    curved_taper(cv, [(146, 54), (168, 64), (186, 92), (196, 136)], 11.0, 2.0, HR, ow=2.8, hi=HR_L, sh=HR_D, lit=-1, pw=0.9)
    curved_taper(cv, [(142, 64), (158, 80), (170, 108), (174, 142)], 10.0, 1.5, HR_L, ow=2.6, hi=HR_LL, sh=HR, lit=-1, pw=0.9)
    curved_taper(cv, [(150, 66), (170, 90), (180, 120), (184, 152)], 7.0, 1.2, HR, ow=2.4, hi=HR_L, sh=HR_D, lit=-1, pw=0.9)


def draw_hair_front_stand(cv):
    # locks falling in front of the pauldrons
    curved_taper(cv, [(150, 62), (166, 74), (178, 94), (182, 118)], 8.0, 1.3, HR, ow=2.6, hi=HR_L, sh=HR_D, lit=-1, pw=0.9)
    curved_taper(cv, [(154, 70), (170, 88), (178, 108), (176, 132)], 6.5, 1.2, HR_L, ow=2.4, hi=HR_LL, sh=HR, lit=-1, pw=0.9)
    curved_taper(cv, [(106, 62), (94, 76), (88, 94), (88, 112)], 7.5, 1.2, HR, ow=2.6, hi=HR_L, sh=HR_D, lit=1, pw=0.9)


# ---------------------------------------------------------------------------
# HEAD
# ---------------------------------------------------------------------------
def draw_head(cv, hx, hy, s=1.0, eye_mode="bright", mouth="closed", horn_scale=1.0, horn_lift=0.0,
              eye_rays=False, eye_glow_r=1.0, horn_tips_extra=0.0, brow=1.0, ow_head=2.8):
    """(hx, hy) = centre of the single eye. Local units: skull ~35 wide x 43 tall."""
    def P(x, y):
        return (hx + x * s, hy + y * s)

    def PP(pts):
        return [P(x, y) for x, y in pts]

    # ---- skull / face ----
    skull = [(-16.5, -8), (-13.5, -15.5), (-5.5, -18.6), (5.5, -18.6), (13.5, -15.5), (16.5, -8),
             (17.8, -1), (16.8, 6.6), (14.0, 13.0), (10.0, 18.8), (4.4, 23.0), (0, 24.2),
             (-4.4, 23.0), (-10.0, 18.8), (-14.0, 13.0), (-16.8, 6.6), (-17.8, -1)]
    cv.blob(PP(skull), SK, OUT, ow_head, steps=6)
    # right-side shade
    cv.blob(PP([(4, -16.8), (14.5, -10.5), (16.8, 0), (14.8, 11.5), (9.8, 19.5), (3.4, 23.0), (7.2, 11.5), (8.6, 0), (6.2, -9.5)]), SK_D, None, steps=6)
    cv.blob(PP([(10.8, 4.2), (16.0, 2.2), (14.0, 12.4), (9.6, 18.8), (7.6, 13.4)]), SK_DD, None, steps=5)
    # left highlights
    cv.blob(PP([(-15.0, -5.4), (-9.0, -11.0), (-3.4, -7.6), (-5.2, 1.8), (-11.8, 7.6), (-15.2, 2.0)]), SK_L, None, steps=6)
    cv.blob(PP([(-14.0, 9.4), (-9.8, 12.6), (-5.0, 17.8), (-7.8, 19.8), (-12.8, 16.2)]), SK_L, None, steps=6)
    cv.blob(PP([(-13.2, -4.2), (-9.0, -8.0), (-6.6, -3.8), (-9.8, -1.4)]), SK_LL, None, steps=5)
    # cheek creases
    cv.line(PP([(12.0, 7.6), (11.0, 14.2), (7.2, 19.8)]), SK_DD, 1.7 * s)
    cv.line(PP([(-12.0, 7.6), (-11.0, 14.2), (-7.2, 19.2)]), SK_D, 1.5 * s)

    # ---- nose ----
    cv.poly(PP([(-3.4, 16.4), (-2.1, 9.6), (0, 7.9), (2.1, 9.6), (3.4, 16.4), (1.7, 18.0), (-1.7, 18.0)]), SK_L, None)
    cv.poly(PP([(1.1, 9.6), (3.1, 15.6), (1.7, 17.8), (0.5, 17.2)]), SK, None)
    cv.line(PP([(-3.5, 17.1), (0, 18.7), (3.5, 17.1)]), SK_DD, 1.9 * s)
    cv.line(PP([(-0.2, 8.8), (-0.5, 13.8)]), SK_D, 1.3 * s)
    cv.ellipse(*P(-2.4, 17.0), 1.1 * s, 0.82 * s, OUT, None)
    cv.ellipse(*P(2.4, 17.0), 1.1 * s, 0.82 * s, OUT, None)
    cv.circle(*P(-0.6, 12.2), 1.25 * s, SK_LL, None)

    # ---- mouth ----
    if mouth == "roar":
        cv.blob(PP([(-6.4, 20.6), (0, 19.6), (6.4, 20.6), (5.6, 26.6), (0, 29.4), (-5.6, 26.6)]), "#3a0d16", OUT, 2.2, steps=5)
        # dark throat
        cv.blob(PP([(-3.2, 24.2), (0, 23.4), (3.2, 24.2), (2.2, 27.0), (0, 28.0), (-2.2, 27.0)]), "#190508", None, steps=5)
        # tongue
        cv.blob(PP([(-2.9, 26.9), (0, 25.4), (2.9, 26.9), (0, 28.6)]), "#c4464e", None, steps=5)
        cv.line(PP([(0, 25.8), (0, 28.0)]), "#8e2a36", 1.0 * s)
        # upper teeth with two fangs
        cv.poly(PP([(-4.6, 21.1), (4.6, 21.1), (4.3, 22.7), (2.8, 22.7), (2.2, 24.3), (1.4, 22.7),
                    (-1.4, 22.7), (-2.2, 24.3), (-2.8, 22.7), (-4.3, 22.7)]), WH, OUT, 1.0)
        cv.line(PP([(0, 21.4), (0, 22.5)]), "#a9bccd", 0.9 * s)
    else:
        cv.blob(PP([(-5.1, 20.3), (0, 20.9), (5.1, 20.3), (4.2, 22.4), (0, 23.0), (-4.2, 22.4)]), HR_D, OUT, 2.0, steps=5)
        cv.line(PP([(-4.0, 21.3), (0, 22.0), (4.0, 21.3)]), OUT, 2.0 * s)
        cv.line(PP([(-2.6, 22.7), (0, 23.1), (2.6, 22.7)]), SK_DD, 1.1 * s)

    # ---- moustache ----
    for sgn in (-1, 1):
        if mouth == "roar":
            # swept up and out so the roaring mouth stays open below it
            ctrl = [P(sgn * 2.4, 17.4), P(sgn * 6.4, 13.8), P(sgn * 11.6, 14.4), P(sgn * 16.4, 19.4)]
            r_m = 2.7
        else:
            ctrl = [P(sgn * 0.6, 18.3), P(sgn * 5.2, 17.0), P(sgn * 10.6, 18.4), P(sgn * 14.6, 23.4)]
            r_m = 3.0
        curved_taper(cv, ctrl, r_m * s, 0.65, HR, ow=2.1, hi=HR_L, sh=HR_D, lit=-sgn, pw=0.85, n=18,
                     hi_k=(0.36, 0.9), sh_k=(-0.9, -0.36), hi_t=(0.06, 0.72), sh_t=(0.15, 0.9))

    # ---- beard ----
    if mouth == "roar":
        beard = [(-14.2, 10.0), (-17.2, 19.0), (-17.6, 28.0), (-14.2, 36.0), (-9.6, 42.0), (-7.2, 45.6), (-5.0, 41.0),
                 (-2.2, 45.6), (0.5, 48.0), (3.2, 44.8), (5.4, 40.2), (8.2, 45.2), (10.5, 40.0), (14.2, 34.0),
                 (17.0, 26.0), (16.6, 18.0), (13.8, 10.5), (11.0, 18.0), (7.0, 24.6), (0, 27.6), (-7.0, 24.6), (-11.0, 18.0)]
    else:
        beard = [(-14.2, 10.0), (-17.2, 19.0), (-17.4, 27.2), (-13.8, 35.0), (-9.6, 41.0), (-7.2, 45.0), (-5.0, 40.4),
                 (-2.2, 44.4), (0.5, 47.0), (3.2, 43.8), (5.4, 39.6), (8.2, 44.2), (10.5, 39.2), (14.2, 33.6),
                 (17.0, 25.4), (16.4, 17.4), (13.8, 10.0), (11.0, 16.8), (6.0, 21.2), (0, 23.2), (-6.0, 21.2), (-11.0, 16.8)]
    cv.blob(PP(beard), HR, OUT, ow_head, steps=5)
    # right-side shade
    cv.blob(PP([(3.8, 24.6), (11.0, 18.4), (15.2, 12.0), (16.6, 22.0), (14.8, 33.0), (9.4, 41.0), (5.6, 36.4), (3.2, 30.0)]), HR_D, None, steps=5)
    # left lit lock
    cv.blob(PP([(-12.0, 17.6), (-9.2, 23.6), (-10.6, 33.0), (-7.8, 38.8), (-5.6, 34.0), (-6.0, 26.0), (-7.8, 19.6)]), HR_L, None, steps=5)
    cv.blob(PP([(-10.8, 22.4), (-8.8, 24.6), (-9.8, 32.4), (-8.0, 36.2), (-6.8, 31.6), (-7.4, 25.2)]), HR_LL, None, steps=5)
    # strands
    cv.line(PP([(-4.0, 25.6), (-5.4, 33.0), (-3.4, 41.0)]), HR_D, 1.9 * s)
    cv.line(PP([(4.2, 26.0), (5.6, 33.0), (3.8, 40.0)]), HR_DD, 1.9 * s)
    cv.line(PP([(0.2, 26.0), (0.4, 34.0), (0.6, 42.0)]), HR_D, 1.5 * s)
    cv.line(PP([(-9.8, 27.0), (-11.6, 33.6), (-10.2, 39.2)]), HR_LL, 1.3 * s)
    cv.line(PP([(8.8, 27.4), (10.6, 33.6), (9.2, 38.4)]), HR, 1.4 * s)
    # gold beard rings on side locks
    for sgn in (-1, 1):
        a = P(sgn * 10.8, 33.4)
        b = P(sgn * 15.0, 31.8)
        cv.capsule(a, b, 2.2 * s, 2.2 * s, GD, OUT, 1.7)
        cv.line([P(sgn * 10.8, 32.6), P(sgn * 14.6, 31.2)], GD_L, 1.0 * s)

    # ---- brows (stern, tucked under the circlet) ----
    for sgn in (-1, 1):
        b0 = P(sgn * 17.2, -5.2 - 0.8 * brow)
        b1 = P(sgn * 8.6, -10.6 - 0.6 * brow)
        cv.capsule(b0, b1, 2.2 * s, 1.7 * s, HR, OUT, 1.8)
        cv.line([lerp_pt(b0, b1, 0.14), lerp_pt(b0, b1, 0.66)], HR_L, 0.9 * s)

    # ---- golden circlet + crown peaks ----
    for sgn in (-1, 1):
        cv.poly(PP([(sgn * 6.4, -13.4), (sgn * 9.4, -23.6), (sgn * 12.8, -11.4)]), GD, OUT, 2.2)
        cv.line([P(sgn * 8.4, -15.0), P(sgn * 9.4, -21.0)], GD_L, 1.2 * s)
        cv.line([P(sgn * 11.0, -13.8), P(sgn * 10.0, -19.2)], GD_D, 1.2 * s)
    cv.poly(PP([(-5.0, -14.4), (0, -28.6), (5.0, -14.4)]), GD, OUT, 2.4)
    cv.poly(PP([(-2.3, -15.4), (-0.3, -24.6), (0.2, -15.4)]), GD_L, None)
    cv.poly(PP([(2.5, -15.2), (0.6, -22.6), (0.1, -15.2)]), GD_D, None)
    band_c = open_spline([P(-18.4, -7.0), P(-10.0, -13.2), P(0, -15.6), P(10.0, -13.2), P(18.4, -7.0)], 8)
    cv.poly(ribbon_outline(band_c, 2.7 * s, 2.7 * s, 1.0), GD, OUT, 2.2)
    cv.poly(taper_band(band_c, 2.7 * s, 2.7 * s, 0.30, 0.92, 1, 1.0, 0.06, 0.94), GD_L, None)
    cv.poly(taper_band(band_c, 2.7 * s, 2.7 * s, -0.95, -0.42, 1, 1.0, 0.08, 0.92), GD_D, None)
    cv.poly(diamond_pts(*P(0, -14.8), 3.4 * s, 4.0 * s), GD_L, OUT, 1.9)
    cv.poly(diamond_pts(*P(0, -14.8), 1.8 * s, 2.4 * s), CY, OUT, 1.2)
    cv.circle(*P(-0.6, -15.5), 0.75 * s, WH, None)

    # ---- single eye ----
    draw_eye(cv, hx, hy, rx=13.2 * s, ry=9.1 * s, mode=eye_mode, frame=True, ow=ow_head,
             glow_r=eye_glow_r, rays=eye_rays, rim_w=0.9)
    # cyan light spill under the eye
    if eye_mode in ("bright", "rage"):
        cv.line(PP([(-6.6, 10.4), (0, 11.5), (6.6, 10.4)]), CY_L, 1.5 * s)

    # ---- horns ----
    hs = horn_scale
    lift = horn_lift
    for sgn in (-1, 1):
        sx, sy = P(sgn * 17.4, -8.0)
        cv.ellipse(sx, sy, 6.3 * s, 5.5 * s, GD, OUT, 2.4, deg=sgn * -10)
        cv.ellipse(sx, sy + 0.4, 4.2 * s, 3.5 * s, GD_D, OUT, 1.5, deg=sgn * -10)
        cv.ellipse(sx - sgn * 0.8, sy - 0.8, 2.2 * s, 1.7 * s, GD_L, None, deg=sgn * -10)
        cv.circle(sx, sy + 0.2, 1.4 * s, CY, OUT, 1.0)
        base = P(sgn * 15.8, -8.2)
        c1 = P(sgn * (15.8 + 18.5 * hs), -8.2 + 5.2 * hs)
        c2 = P(sgn * (15.8 + 36.0 * hs), -8.2 - 6.5 * hs - lift * 0.35)
        tip = P(sgn * (15.8 + 30.5 * hs + horn_tips_extra), -8.2 - (35.5 * hs) - lift)
        draw_horn(cv, base, c1, c2, tip, r0=7.6 * s * (hs ** 0.55), r1=0.9, lit=-sgn, ow=ow_head, ribs=5)


def draw_neck(cv, cx, y0, y1, w=9.0):
    cv.capsule((cx, y0), (cx, y1), w, w + 1.0, SK_D, OUT, 2.8)
    cv.line([(cx - 4.0, y0 + 2), (cx - 4.0, y1 - 3)], SK, 2.2)
    cv.line([(cx + 4.0, y0 + 3), (cx + 4.0, y1 - 3)], SK_DD, 2.2)


# ---------------------------------------------------------------------------
# ARMOUR PARTS
# ---------------------------------------------------------------------------
def draw_pauldron(cv, cx, cy, rx, ry, deg=0.0, flip=-1, gem_mode="calm", spike=1.0, ow=3.0):
    """Big crimson & gold shoulder plate with a curved gold wing-blade and eye gem."""
    # gold wing-blade rising outward behind the dome
    bx = cx + flip * rx * 0.42
    by = cy - ry * 0.72
    ctrl = [(bx, by), (bx + flip * 7.0 * spike, by - 9.0 * spike), (bx + flip * 15.0 * spike, by - 12.0 * spike),
            (bx + flip * 21.0 * spike, by - 22.0 * spike)]
    curved_taper(cv, ctrl, 4.6 * spike, 0.9, GD, ow=2.5, hi=GD_L, sh=GD_D, lit=-flip, pw=0.8)

    # dome: gold rim -> crimson plate
    cv.ellipse(cx, cy, rx, ry, GD, OUT, ow, deg)
    cv.ellipse(cx - 1.0, cy - 1.2, rx * 0.86, ry * 0.84, GD_L, None, deg)
    cv.ellipse(cx + 1.0, cy + 1.4, rx * 0.84, ry * 0.82, GD_D, None, deg)
    cv.ellipse(cx + 0.5, cy + 0.8, rx * 0.78, ry * 0.76, AR, OUT, 2.2, deg)
    # lower shade crescent
    cv.ellipse(cx + rx * 0.06, cy + ry * 0.32, rx * 0.62, ry * 0.40, AR_D, None, deg, n=18)
    cv.ellipse(cx + rx * 0.10, cy + ry * 0.44, rx * 0.46, ry * 0.20, AR_DD, None, deg, n=16)
    # base tone upper-left
    cv.ellipse(cx - rx * 0.10, cy - ry * 0.10, rx * 0.66, ry * 0.52, AR, None, deg, n=18)
    # highlights
    cv.ellipse(cx - rx * 0.22, cy - ry * 0.32, rx * 0.38, ry * 0.22, AR_L, None, deg, n=16)
    cv.ellipse(cx - rx * 0.28, cy - ry * 0.40, rx * 0.20, ry * 0.10, AR_LL, None, deg, n=12)
    # gold trim band across the lower third
    tb = []
    for i in range(13):
        a = math.radians(24 + 132 * i / 12)
        x, y = rot(math.cos(a) * rx * 0.74, math.sin(a) * ry * 0.72, deg)
        tb.append((cx + x, cy + y))
    cv.polyline_outlined(tb, GD, 2.4, OUT, 1.2)
    cv.line(tb[1:7], GD_L, 1.0)
    # rivets along the upper rim
    for a in (-142, -92, -42):
        x, y = rot(math.cos(math.radians(a)) * rx * 0.86, math.sin(math.radians(a)) * ry * 0.84, deg)
        rivet(cv, cx + x, cy + y, 1.5, GD_LL, OUT, 1.0)
    # eye gem at inner-upper quadrant (toward the neck, away from hair)
    gx = cx - flip * rx * 0.26
    gy = cy - ry * 0.22
    cv.poly(diamond_pts(gx, gy, 6.0, 7.2, deg), GD, OUT, 2.1)
    cv.poly(diamond_pts(gx, gy, 3.8, 5.0, deg), "#1a0c1c", OUT, 1.3)
    cv.poly(diamond_pts(gx - 0.3, gy - 0.4, 2.4, 3.4, deg), CY, None)
    cv.poly(diamond_pts(gx - 0.8, gy - 1.2, 1.0, 1.6, deg), CY_L, None)
    if gem_mode in ("bright", "rage"):
        cv.glow(gx, gy, 10, BLUE_GLOW, 70)


def draw_tabard(cv, cx=128.0, y0=158.0, y1=216.0, w0=9.0, w1=8.0, tip=12.0, eye=True, ow=2.6):
    left0, right0 = cx - w0 - 3.0, cx + w0 + 3.0
    pts = [(left0, y0), (right0, y0), (cx + w1 + 3.0, y1 - tip), (cx, y1), (cx - w1 - 3.0, y1 - tip)]
    cv.poly(pts, CP_L, OUT, ow)
    # cloth shade folds
    cv.poly([(cx + 1.0, y0), (right0 - 3.0, y0), (cx + w1, y1 - tip - 1), (cx + 3.0, y1 - tip - 4)], CP, None)
    cv.line([(cx - 4.0, y0 + 4), (cx - 5.2, y1 - tip - 4)], CP_D, 1.8)
    cv.line([(cx + 4.2, y0 + 4), (cx + 5.4, y1 - tip - 4)], CP_DD, 1.6)
    # gold trim along both edges + tip chevron
    for sgn in (-1, 1):
        cv.polyline_outlined([(cx + sgn * (w0 + 1.2), y0 + 1.5), (cx + sgn * (w1 + 1.2), y1 - tip - 1)], GD, 2.4, OUT, 1.3)
        cv.polyline_outlined([(cx + sgn * (w1 + 1.2), y1 - tip - 1), (cx, y1 - 3.0)], GD, 2.4, OUT, 1.3)
    if eye:
        ey = y0 + (y1 - tip - y0) * 0.52
        cv.poly(diamond_pts(cx, ey, 5.0, 6.6), GD, OUT, 1.8)
        cv.poly(lens_pts(cx, ey, 3.4, 2.2), CY, OUT, 1.2)
        cv.circle(cx, ey, 0.9, WH, None)


def draw_knee(cv, kx, ky, s=1.0, crest=True, gem="calm"):
    cv.ellipse(kx, ky, 9.8 * s, 8.8 * s, GD, OUT, 2.7)
    cv.ellipse(kx, ky + 0.4, 7.0 * s, 6.1 * s, AR, OUT, 1.9)
    cv.ellipse(kx - 1.8 * s, ky - 1.7 * s, 3.4 * s, 2.5 * s, AR_L, None)
    if crest:
        cv.poly([(kx, ky - 15.5 * s), (kx + 7.6 * s, ky - 4.5 * s), (kx, ky + 1.5 * s), (kx - 7.6 * s, ky - 4.5 * s)], GD, OUT, 2.4)
        cv.poly([(kx - 1.2 * s, ky - 12.4 * s), (kx + 3.2 * s, ky - 5.4 * s), (kx, ky - 2.8 * s), (kx - 3.6 * s, ky - 5.6 * s)], GD_L, None)
        cv.line([(kx + 4.4 * s, ky - 4.4 * s), (kx + 0.4 * s, ky - 1.0 * s)], GD_D, 1.6 * s)
    cv.circle(kx, ky + 0.6, 2.6 * s, CY, OUT, 1.5)
    cv.circle(kx - 0.7, ky - 0.2, 1.0 * s, CY_L, None)


def draw_leg_stand(cv, side, hip_y=167.0, knee_y=203.0, ankle_y=235.0, spread=1.0, boot_dx=0.0, ow=2.8):
    cx = 128.0
    hip = (cx + side * 12.5, hip_y)
    knee = (cx + side * 16.5 * spread, knee_y)
    ankle = (cx + side * 16.0 * spread + boot_dx, ankle_y)

    def frame(a, b):
        d = vnorm(vsub(b, a))
        return d, (-d[1], d[0])  # normal +1 = left side of travel (downwards -> canvas-left)

    # ---- thigh ----
    cv.capsule(hip, knee, 10.8, 8.8, AR, OUT, ow)
    d, n = frame(hip, knee)
    cv.line([vadd(lerp_pt(hip, knee, 0.10), vmul(n, 4.4)), vadd(lerp_pt(hip, knee, 0.62), vmul(n, 4.0))], AR_L, 3.2)
    cv.line([vadd(lerp_pt(hip, knee, 0.22), vmul(n, 3.2)), vadd(lerp_pt(hip, knee, 0.46), vmul(n, 3.0))], AR_LL, 1.3)
    cv.line([vadd(lerp_pt(hip, knee, 0.18), vmul(n, -5.6)), vadd(lerp_pt(hip, knee, 0.86), vmul(n, -4.6))], AR_D, 3.6)
    cv.line([vadd(lerp_pt(hip, knee, 0.36), vmul(n, -7.2)), vadd(lerp_pt(hip, knee, 0.82), vmul(n, -6.2))], AR_DD, 1.8)
    # gold trim band around mid-thigh
    t = 0.62
    c = lerp_pt(hip, knee, t)
    cv.capsule(vadd(c, vmul(n, 8.2)), vadd(c, vmul(n, -8.2)), 1.9, 1.9, GD, OUT, 1.7)
    cv.line([vadd(c, vmul(n, 7.0)), vadd(c, vmul(n, 0.5))], GD_L, 1.0)

    # ---- shin ----
    k2 = lerp_pt(knee, ankle, 0.12)
    a2 = lerp_pt(knee, ankle, 0.95)
    cv.capsule(k2, a2, 8.6, 7.4, AR, OUT, ow)
    d, n = frame(k2, a2)
    cv.line([vadd(lerp_pt(k2, a2, 0.08), vmul(n, 3.4)), vadd(lerp_pt(k2, a2, 0.78), vmul(n, 3.0))], AR_L, 2.8)
    cv.line([vadd(lerp_pt(k2, a2, 0.22), vmul(n, 2.4)), vadd(lerp_pt(k2, a2, 0.52), vmul(n, 2.2))], AR_LL, 1.2)
    cv.line([vadd(lerp_pt(k2, a2, 0.10), vmul(n, -4.6)), vadd(lerp_pt(k2, a2, 0.86), vmul(n, -4.0))], AR_D, 3.2)
    # gold greave ridge
    g1 = vadd(lerp_pt(k2, a2, 0.04), vmul(n, 0.6))
    g2 = vadd(lerp_pt(k2, a2, 0.84), vmul(n, 0.4))
    cv.capsule(g1, g2, 2.3, 2.0, GD, OUT, 1.9)
    cv.line([vadd(g1, vmul(n, 0.8)), vadd(g2, vmul(n, 0.7))], GD_L, 1.1)

    # ---- knee cop ----
    draw_knee(cv, knee[0], knee[1])

    # ---- boot / sabaton ----
    ax, ay = ankle
    out = side  # outward direction = side
    # ankle gold cuff
    cv.ellipse(ax, ay - 0.5, 9.4, 4.2, GD, OUT, 2.4)
    cv.ellipse(ax - 0.6, ay - 1.6, 4.6, 1.6, GD_L, None)

    # main foot mass (toe points outward)
    def F(dx, dy):
        return (ax + side * dx, ay + dy)

    if side < 0:
        body_pts = [F(-8.5, 1.5), F(7.5, 1.5), F(11.5, 8.0), F(11.0, 17.0), F(-23.0, 17.0), F(-29.0, 14.0),
                    F(-26.0, 10.0), F(-17.0, 7.0), F(-10.5, 5.0)]
    else:
        body_pts = [F(8.5, 1.5), F(-7.5, 1.5), F(-11.5, 8.0), F(-11.0, 17.0), F(23.0, 17.0), F(29.0, 14.0),
                    F(26.0, 10.0), F(17.0, 7.0), F(10.5, 5.0)]
    cv.poly(body_pts, AR_D, OUT, ow)
    # instep highlight
    cv.blob([F(3.0, 3.0), F(-6.5, 4.0), F(-9.5, 8.5), F(-3.5, 10.5), F(4.5, 8.5)], AR, None, steps=5)
    cv.line([F(1.5, 4.6), F(-6.0, 5.6)], AR_L, 1.8)
    # sole
    cv.poly([F(-24.0, 15.4), F(11.6, 15.4), F(11.0, 17.6), F(-23.6, 17.6)], OUT, None)
    # gold toe cap (pointed, slightly upturned)
    cap = [F(-14.0, 6.6), F(-22.0, 8.6), F(-30.0, 12.6), F(-28.0, 15.8), F(-16.0, 15.8), F(-12.6, 11.0)]
    cv.poly(cap, GD, OUT, 2.4)
    cv.poly([F(-15.6, 8.2), F(-22.5, 9.8), F(-27.4, 12.2), F(-24.4, 12.6), F(-16.6, 11.0)], GD_L, None)
    cv.line([F(-19.0, 14.6), F(-26.0, 13.4)], GD_D, 1.8)
    # gold heel spur
    cv.poly([F(11.2, 8.5), F(15.5, 13.0), F(11.6, 15.0), F(9.5, 11.5)], GD, OUT, 2.0)
    # gold rivet stud
    rivet(cv, *F(4.0, 10.5), 1.4, GD_LL, OUT, 1.0)


def draw_torso_stand(cv, eye_mode="calm"):
    cx = 128.0

    # ---- pelvis block ----
    cv.blob([(110, 150), (146, 150), (152, 160), (150, 172), (138, 180), (128, 182), (118, 180), (106, 172), (104, 160)],
            AR_D, OUT, 2.8, steps=6)
    cv.blob([(108, 156), (120, 152), (118, 170), (109, 170)], AR, None, steps=5)

    # ---- codpiece ----
    cv.poly([(118, 157), (138, 157), (137, 172), (128, 181), (119, 172)], AR, OUT, 2.5)
    cv.poly([(121, 159), (127.5, 159), (127.5, 172), (122, 169)], AR_L, None)
    cv.line([(128, 158), (128, 179)], GD, 2.2)
    cv.line([(128.8, 158), (128.8, 177)], GD_D, 1.2)
    cv.poly(diamond_pts(128, 166.5, 4.2, 5.2), GD, OUT, 1.8)
    cv.circle(128, 166.5, 2.0, CY, OUT, 1.2)
    cv.circle(127.3, 165.8, 0.8, CY_L, None)

    # ---- tassets (hip plates) ----
    for sgn in (-1, 1):
        def M(x, y):
            return (cx + sgn * (cx - x), y)
        pts = [M(106, 151), M(95, 155), M(90, 168), M(93, 180), M(104, 184), M(112, 177), M(112, 160)]
        cv.poly(pts, AR, OUT, 2.7)
        # shade
        cv.poly([M(106, 158), M(112, 160), M(112, 177), M(104, 183), M(106, 172)], AR_D, None)
        # highlight
        cv.poly([M(104, 156), M(96, 159), M(93, 168), M(99, 167), M(104, 162)], AR_L, None)
        # gold rim along lower edge
        cv.polyline_outlined([M(95, 155), M(90, 168), M(93, 180), M(104, 184), M(112, 177)], GD, 2.6, OUT, 1.4)
        cv.line([M(95.6, 158), M(92.2, 168), M(94.6, 177.6)], GD_L, 1.1)
        rivet(cv, *M(101, 166), 1.5, CY, OUT, 1.1)

    # ---- chest plate ----
    chest = [(106, 98), (128, 94), (150, 98), (158, 110), (159, 123), (152, 137), (143, 149), (128, 151),
             (113, 149), (104, 137), (97, 123), (98, 110)]
    cv.blob(chest, AR, OUT, 3.0, steps=6)
    # right side shade
    cv.blob([(133, 98), (154, 107), (158, 122), (150, 138), (140, 148), (134, 148), (141, 128), (140, 110)], AR_D, None, steps=6)
    cv.blob([(146, 112), (157, 118), (153, 133), (144, 143), (146, 128)], AR_DD, None, steps=5)
    # left lit pec
    cv.blob([(102, 108), (114, 100), (124, 104), (121, 118), (107, 124), (99, 120)], AR_L, None, steps=6)
    cv.blob([(104, 108), (113, 103), (118, 106), (112, 113), (104, 114)], AR_LL, None, steps=5)
    cv.line([(101, 126), (108, 132), (114, 136)], AR_DD, 1.8)
    # gold side trims
    for sgn in (-1, 1):
        def M(x, y):
            return (cx + sgn * (cx - x), y)
        c = open_spline([M(106, 99), M(98, 110), M(97, 123), M(104, 137), M(113, 149)], 6)
        cv.poly(ribbon_outline(c, 2.4, 2.2, 1.0), GD if sgn < 0 else GD_D, OUT, 1.9)
        if sgn < 0:
            cv.line([(104.8, 102), (99.2, 110.5), (98.4, 122), (103.4, 133)], GD_L, 1.1)
    # gold V-collar
    for sgn in (-1, 1):
        cv.polyline_outlined([(cx + sgn * 15.0, 99.0), (cx + sgn * 7.5, 107.5), (cx, 111.0)], GD, 3.0, OUT, 1.6)
    cv.line([(cx - 13.0, 100.6), (cx - 7.2, 107.6)], GD_L, 1.1)

    # abdominal lames (3 gold bands over dark crimson)
    for k, (y, w) in enumerate(((133.5, 13.0), (139.5, 14.5), (145.5, 15.0))):
        pts = [(cx - w, y + 1.0), (cx, y + 3.2), (cx + w, y + 1.0)]
        c = open_spline(pts, 6)
        cv.poly(ribbon_outline(c, 2.2, 2.2, 1.0), GD, OUT, 1.8)
        cv.line([(cx - w + 2.0, y + 1.4), (cx, y + 3.0)], GD_L, 1.0)
        cv.line([(cx + 1.0, y + 2.6), (cx + w - 1.5, y + 1.2)], GD_D, 1.2)

    # ---- gorget ring ----
    cv.ellipse(cx, 98.0, 15.5, 6.2, GD, OUT, 2.6)
    cv.ellipse(cx, 98.6, 11.2, 3.8, AR_D, OUT, 1.8)
    cv.line([(cx - 12.0, 96.2), (cx - 2.0, 94.4)], GD_L, 1.4)

    # ---- chest eye medallion ----
    cv.circle(cx, 121.5, 12.4, GD, OUT, 2.7)
    cv.circle(cx + 0.6, cy_ := 122.0, 10.4, GD_D, None)
    cv.circle(cx, 121.6, 9.6, GD, None)
    cv.line([(cx - 8.4, 116.4), (cx - 2.0, 112.6)], GD_LL, 1.4)
    cv.circle(cx, 121.5, 8.2, "#22091a", OUT, 1.8)
    # small radiating gold studs around medallion
    for a in (-150, -30, 30, 150, 90, -90):
        p = polar((cx, 121.5), a, 14.6)
        cv.circle(p[0], p[1], 1.3, GD_L, OUT, 0.9)
    draw_eye(cv, cx, 121.5, rx=8.6, ry=6.0, mode=eye_mode, frame=False, ow=1.7, glow_r=0.55)

    # ---- belt ----
    cv.blob([(110, 147.5), (146, 147.5), (147.5, 155.5), (144, 160.0), (112, 160.0), (108.5, 155.5)], GD, OUT, 2.7, steps=5)
    cv.line([(111, 149.6), (145, 149.6)], GD_L, 1.5)
    cv.line([(111.5, 158.2), (144.5, 158.2)], GD_D, 1.6)
    # buckle
    cv.poly(diamond_pts(cx, 154.0, 8.0, 7.2), GD_L, OUT, 2.2)
    cv.poly(diamond_pts(cx, 154.0, 5.2, 4.8), "#22091a", OUT, 1.4)
    cv.poly(lens_pts(cx, 154.0, 3.6, 2.4), CY, OUT, 1.1)
    cv.circle(cx, 154.0, 0.9, WH, None)
    # side belt studs
    for sgn in (-1, 1):
        rivet(cv, cx + sgn * 12.0, 154.0, 1.6, GD_DD, OUT, 1.1)


def draw_fist(cv, hx, hy, s=1.0, flip=1, ow=2.8, gem=False):
    """Armoured gauntlet fist. flip=+1 knuckles face viewer-right."""
    def P(x, y):
        return (hx + flip * x * s, hy + y * s)
    body = [P(-8.5, -5.5), P(-1.0, -8.8), P(7.5, -6.0), P(10.2, 0.0), P(8.4, 6.6), P(1.0, 9.4), P(-7.4, 7.6), P(-10.2, 1.0)]
    cv.blob(body, AR_D, OUT, ow, steps=6)
    # lit side
    cv.blob([P(-7.6, -3.6), P(-1.2, -6.6), P(1.6, -3.0), P(-3.0, 1.2), P(-8.0, 1.4)], AR, None, steps=5)
    # knuckle plate
    cv.blob([P(1.6, -8.0), P(8.2, -5.0), P(10.6, 0.6), P(8.2, 5.6), P(3.0, 3.0), P(1.2, -2.6)], GD, OUT, 2.1, steps=5)
    cv.line([P(3.2, -5.6), P(8.2, -3.2)], GD_L, 1.2)
    cv.line([P(4.4, 0.6), P(8.8, 2.4)], GD_D, 1.3)
    # finger folds
    for k in range(3):
        yy = 0.2 + k * 3.2
        cv.line([P(-6.8, yy), P(1.4, yy + 1.4)], OUT, 1.9)
    cv.line([P(-6.0, 7.2), P(0.4, 8.4)], AR_DD, 1.8)
    if gem:
        cv.circle(*P(4.2, -1.0), 2.2 * s, CY, OUT, 1.3)
        cv.circle(P(3.6, -1.7)[0], P(3.6, -1.7)[1], 0.8 * s, CY_L, None)


# ---------------------------------------------------------------------------
# STAND pose
# ---------------------------------------------------------------------------
def draw_stand(cv):
    draw_cape_stand(cv)
    draw_hair_back_stand(cv)

    # legs
    draw_leg_stand(cv, -1)
    draw_leg_stand(cv, +1)

    # torso
    draw_torso_stand(cv, eye_mode="calm")
    draw_tabard(cv, cx=128.0, y0=159.0, y1=217.0)

    # ---- his left arm (viewer-right): hanging, fist crackling with psychic fire ----
    sh_r = (164.0, 115.0)
    el_r = (179.0, 148.0)
    wr_r = (175.5, 175.0)
    cv.capsule(sh_r, el_r, 9.4, 8.2, AR, OUT, 2.8)
    cv.line([(sh_r[0] - 4.6, sh_r[1] + 6.0), (el_r[0] - 4.6, el_r[1] - 3.0)], AR_L, 3.0)
    cv.line([(sh_r[0] + 5.4, sh_r[1] + 7.0), (el_r[0] + 5.4, el_r[1] - 2.0)], AR_D, 3.4)
    # elbow cop
    cv.ellipse(el_r[0], el_r[1], 8.6, 7.8, GD, OUT, 2.5)
    cv.ellipse(el_r[0] + 0.4, el_r[1] + 0.6, 5.6, 5.0, AR, OUT, 1.8)
    cv.circle(el_r[0], el_r[1] + 0.5, 2.0, CY, OUT, 1.3)
    cv.circle(el_r[0] - 0.6, el_r[1] - 0.2, 0.8, CY_L, None)
    # forearm
    cv.capsule(el_r, wr_r, 8.2, 7.4, AR, OUT, 2.8)
    cv.line([(el_r[0] - 4.2, el_r[1] + 5.0), (wr_r[0] - 3.4, wr_r[1] - 6.0)], AR_L, 2.6)
    cv.line([(el_r[0] + 5.0, el_r[1] + 5.0), (wr_r[0] + 4.0, wr_r[1] - 6.0)], AR_D, 3.0)
    # vambrace gold ridge + cuff
    cv.capsule((el_r[0] + 0.4, el_r[1] + 8.0), (wr_r[0] + 0.4, wr_r[1] - 5.0), 2.2, 2.0, GD, OUT, 1.9)
    cv.capsule((wr_r[0] - 8.2, wr_r[1] + 1.2), (wr_r[0] + 8.2, wr_r[1] + 1.2), 3.0, 3.0, GD, OUT, 2.2)
    cv.line([(wr_r[0] - 6.4, wr_r[1] - 0.2), (wr_r[0] + 1.0, wr_r[1] - 0.2)], GD_L, 1.2)
    # fist
    draw_fist(cv, 174.5, 184.0, s=1.05, flip=1, gem=True)

    # ---- his right arm (viewer-left): gripping the staff ----
    sh_l = (92.0, 116.0)
    el_l = (68.0, 140.0)
    wr_l = (60.0, 156.0)
    cv.capsule(sh_l, el_l, 9.6, 8.4, AR, OUT, 2.8)
    cv.line([(sh_l[0] - 1.0, sh_l[1] - 8.0), (el_l[0] - 0.6, el_l[1] - 7.0)], AR_L, 3.0)
    cv.line([(sh_l[0] + 2.0, sh_l[1] + 8.4), (el_l[0] + 3.0, el_l[1] + 7.6)], AR_D, 3.4)
    # elbow cop
    cv.ellipse(el_l[0], el_l[1], 8.8, 8.0, GD, OUT, 2.5, deg=-30)
    cv.ellipse(el_l[0] + 0.5, el_l[1] + 0.5, 5.8, 5.2, AR, OUT, 1.8, deg=-30)
    cv.circle(el_l[0], el_l[1] + 0.4, 2.1, CY, OUT, 1.3)
    cv.circle(el_l[0] - 0.6, el_l[1] - 0.4, 0.8, CY_L, None)
    # forearm
    cv.capsule(el_l, wr_l, 8.2, 7.4, AR, OUT, 2.8)
    cv.line([(el_l[0] - 5.2, el_l[1] + 3.0), (wr_l[0] - 4.8, wr_l[1] - 4.0)], AR_L, 2.6)
    cv.line([(el_l[0] + 4.2, el_l[1] + 6.0), (wr_l[0] + 4.4, wr_l[1] - 2.0)], AR_D, 3.0)
    cv.capsule((el_l[0] - 2.0, el_l[1] + 8.0), (wr_l[0] - 2.0, wr_l[1] - 5.0), 2.2, 2.0, GD, OUT, 1.9)
    cv.capsule((wr_l[0] - 8.0, wr_l[1] + 2.0), (wr_l[0] + 8.0, wr_l[1] + 2.0), 3.0, 3.0, GD, OUT, 2.2)
    cv.line([(wr_l[0] - 6.0, wr_l[1] + 0.8), (wr_l[0] + 1.0, wr_l[1] + 0.8)], GD_L, 1.2)

    # staff (in front of forearm, behind the grip hand)
    draw_staff(cv, butt=(57.0, 251.5), ang=-90.0, head_len=204.5, s=1.0, mode="bright", power=1.0, rays=True)
    draw_fist(cv, 59.0, 161.5, s=1.06, flip=-1, gem=False)

    # ---- pauldrons ----
    draw_pauldron(cv, 86.5, 110.0, 25.5, 21.5, deg=-9.0, flip=-1, gem_mode="calm")
    draw_pauldron(cv, 169.5, 110.0, 25.5, 21.5, deg=9.0, flip=1, gem_mode="calm")

    # ---- neck + head ----
    draw_neck(cv, 128.0, 86.0, 100.0)
    draw_head(cv, 128.0, 66.0, s=1.0, eye_mode="bright", mouth="closed", horn_scale=1.0)
    draw_hair_front_stand(cv)
    # beard tips overlap the gorget again for depth
    # (beard already drawn by head; redraw its lower tips over the gorget)
    curved_taper(cv, [(118.0, 102.0), (117.0, 108.0), (118.0, 114.0), (120.0, 119.0)], 4.4, 0.8, HR, ow=2.2, hi=HR_L, sh=HR_D, lit=1, pw=0.9)
    curved_taper(cv, [(125.0, 104.0), (125.0, 110.0), (126.4, 116.0), (128.0, 121.0)], 4.6, 0.8, HR, ow=2.2, hi=HR_L, sh=HR_D, lit=1, pw=0.9)
    curved_taper(cv, [(132.0, 104.0), (132.8, 109.0), (132.4, 114.0), (131.8, 118.0)], 4.2, 0.8, HR_L, ow=2.2, hi=HR_LL, sh=HR, lit=-1, pw=0.9)

    # ---- FX: fist flame + rising motes ----
    fhx, fhy = 176.0, 176.0
    cv.glow(fhx, fhy, 17.0, BLUE_GLOW, 85)
    cv.glow(fhx, fhy, 10.0, CYAN, 95)
    flame_tongue(cv, (175.0, 178.0), (163.0, 158.0), 9.5, bend=-4.5, fill=CY, core=CY_L, ow=2.2, hot=0.6)
    flame_tongue(cv, (178.0, 178.0), (181.0, 155.0), 10.0, bend=4.0, fill=CY_L, core=WH, ow=2.2, hot=0.6)
    flame_tongue(cv, (180.0, 180.0), (192.0, 164.0), 7.5, bend=4.5, fill=CY_M, core=CY, ow=2.0, hot=0.55)
    spark(cv, 170.0, 165.0, 3.2, CY_L, WH)
    spark(cv, 186.0, 150.0, 2.6, CY_L, WH)

    motes = [
        (176.0, 138.0, 2.6, CY_L, WH, "diamond"),
        (188.0, 132.0, 2.0, CY, CY_L, "dot"),
        (163.0, 129.0, 2.0, CY_L, WH, "diamond"),
        (198.0, 118.0, 1.8, CY, CY_L, "dot"),
        (150.0, 152.0, 1.8, CY, CY_L, "dot"),
        (40.0, 110.0, 2.2, CY_L, WH, "diamond"),
        (34.0, 78.0, 1.8, CY, CY_L, "dot"),
        (72.0, 42.0, 2.4, CY_L, WH, "diamond"),
        (86.0, 28.0, 1.8, CY, CY_L, "dot"),
        (36.0, 146.0, 1.8, CY, CY_L, "dot"),
        (70.0, 190.0, 2.0, CY_L, WH, "diamond"),
        (214.0, 232.0, 2.0, CY, CY_L, "dot"),
        (238.0, 160.0, 1.8, CY_L, WH, "dot"),
    ]
    for x, y, r, c, core, kind in motes:
        cv.glow(x, y, r * 3.4, BLUE_GLOW, 70)
        mote(cv, x, y, r, c, core, None, kind)
    # two small rising wisps near the staff head
    for pts, w in (([(44.0, 30.0), (39.0, 22.0), (45.0, 15.0), (41.0, 8.0)], 2.2), ([(86.0, 70.0), (92.0, 61.0), (87.0, 52.0)], 1.8)):
        cv.glow_line(pts, CYAN, w * 2.0, 120)
        cv.polyline_outlined(pts, CY, w, OUT, 0.8)
        cv.line(pts, CY_L, max(0.6, w * 0.35))


# ---------------------------------------------------------------------------
# Shared helpers for the throne / rage states
# ---------------------------------------------------------------------------
ST_LL = "#7a7099"


def _tfit(cv, tsc=1.0, tx=0.0, ty=0.0, ang=0.0, pv=(128.0, 66.0)):
    """Canvas transform mapping rig-local stand coords (eye at pv) -> world."""
    cv.set_transform(tx=tx, ty=ty, ang=ang, pvx=pv[0], pvy=pv[1], tscale=tsc)


def glow_path(cv, pts, color=CYAN, r=5.0, alpha=90, step=5.0):
    """Soft glow along a polyline (Canvas.glow_line in puppet.py is mis-scaled)."""
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(l / step))
        for i in range(n):
            out.append(lerp_pt(a, b, i / n))
    out.append(pts[-1])
    for p in out:
        cv.glow(p[0], p[1], r, color, alpha)


def zap(cv, pts, width=2.4, color=CY_L, core=WH, amp=3.2, seed=0, glow_r=6.0, glow_a=115, ow=1.0):
    """Jagged lightning bolt: glow + dark outline + coloured body + white core."""
    import random
    rnd = random.Random(seed)
    path = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / l, dx / l
        steps = max(2, int(l / 12))
        for s in range(steps):
            t = s / steps
            o = (rnd.random() * 2 - 1) * amp * math.sin(math.pi * t) if s else 0.0
            path.append((a[0] + dx * t + nx * o, a[1] + dy * t + ny * o))
    path.append(pts[-1])
    glow_path(cv, path, color, glow_r, glow_a, step=4.0)
    cv.line(path, OUT, width + 2.0 * ow)
    cv.line(path, color, width)
    cv.line(path, core, max(0.9, width * 0.42))
    return path


def lock_edge(ctrl, r0, r1, k=0.9, side=1, pw=0.9, n=18, t0=0.05, t1=0.9):
    """Edge polyline (at k*radius on `side`) of a curved_taper lock, for gold trim."""
    center = bez(*ctrl, n)
    fr = _frames(center)
    m = len(fr) - 1
    i0, i1 = int(round(t0 * m)), int(round(t1 * m))
    out = []
    for i in range(i0, i1 + 1):
        x, y, nx, ny, tx, ty = fr[i]
        r = _rad(r0, r1, i / m, pw)
        out.append((x + side * nx * r * k, y + side * ny * r * k))
    return out


def _limb(cv, a, b, r1, r2, ow=2.8):
    """Armoured limb segment (crimson plate, lit from upper-left)."""
    cv.capsule(a, b, r1, r2, AR, OUT, ow)
    d = vnorm(vsub(b, a))
    n = (-d[1], d[0])
    if n[1] > 0 or (abs(n[1]) < 1e-6 and n[0] > 0):
        n = (-n[0], -n[1])
    r = (r1 + r2) * 0.5
    cv.line([vadd(lerp_pt(a, b, 0.14), vmul(n, r * 0.42)), vadd(lerp_pt(a, b, 0.68), vmul(n, r * 0.38))], AR_L, r * 0.36)
    cv.line([vadd(lerp_pt(a, b, 0.28), vmul(n, r * 0.32)), vadd(lerp_pt(a, b, 0.50), vmul(n, r * 0.30))], AR_LL, r * 0.15)
    cv.line([vadd(lerp_pt(a, b, 0.16), vmul(n, -r * 0.58)), vadd(lerp_pt(a, b, 0.88), vmul(n, -r * 0.50))], AR_D, r * 0.40)
    cv.line([vadd(lerp_pt(a, b, 0.34), vmul(n, -r * 0.74)), vadd(lerp_pt(a, b, 0.84), vmul(n, -r * 0.64))], AR_DD, r * 0.18)


def draw_arm(cv, sh, el, wr, s=1.0, deg_el=0.0, ow=2.8, cuff=True):
    """Upper arm + gold elbow cop + forearm + vambrace ridge + gold wrist cuff."""
    _limb(cv, sh, el, 9.4 * s, 8.4 * s, ow)
    cv.ellipse(el[0], el[1], 8.7 * s, 7.9 * s, GD, OUT, ow - 0.3, deg_el)
    cv.ellipse(el[0] + 0.4, el[1] + 0.5, 5.7 * s, 5.1 * s, AR, OUT, 1.8, deg_el)
    cv.circle(el[0], el[1] + 0.4, 2.0 * s, CY, OUT, 1.3)
    cv.circle(el[0] - 0.6, el[1] - 0.3, 0.8 * s, CY_L, None)
    _limb(cv, el, wr, 8.3 * s, 7.5 * s, ow)
    d = vnorm(vsub(wr, el))
    n = (-d[1], d[0])
    if n[1] > 0 or (abs(n[1]) < 1e-6 and n[0] > 0):
        n = (-n[0], -n[1])
    p1 = vadd(lerp_pt(el, wr, 0.20), vmul(n, 1.0 * s))
    p2 = vadd(lerp_pt(el, wr, 0.86), vmul(n, 1.0 * s))
    cv.capsule(p1, p2, 2.2 * s, 2.0 * s, GD, OUT, 1.9)
    cv.line([vadd(p1, vmul(n, 0.7)), vadd(p2, vmul(n, 0.6))], GD_L, 1.0 * s)
    if cuff:
        cc = lerp_pt(el, wr, 0.97)
        cv.capsule(vsub(cc, vmul(n, 8.0 * s)), vadd(cc, vmul(n, 8.0 * s)), 3.0 * s, 3.0 * s, GD, OUT, 2.2)
        cv.line([vsub(cc, vmul(n, 6.2 * s)), vadd(cc, vmul(n, 1.2 * s))], GD_L, 1.2 * s)


# ---------------------------------------------------------------------------
# THRONE STATE  (seated on the golden throne atop the stone dais)
# ---------------------------------------------------------------------------
def _gem(cv, x, y, r=3.4, ry=None, glow=True, halo=10.0, a=70):
    ry = r * 1.25 if ry is None else ry
    if glow:
        cv.glow(x, y, halo, BLUE_GLOW, a)
    cv.poly(diamond_pts(x, y, r, ry), GD_L, OUT, 1.8)
    cv.poly(diamond_pts(x, y, r * 0.62, ry * 0.64), CY, None)
    cv.circle(x - r * 0.18, y - ry * 0.22, max(0.7, r * 0.24), WH, None)


def draw_dais(cv):
    # ---- lowest slab (wide, dark) ----
    cv.poly([(6, 246), (250, 246), (246, 252), (10, 252)], ST_DD, OUT, 3.0)
    cv.line([(12, 247.4), (246, 247.4)], ST_D, 1.8)
    for x in (44, 80, 116, 140, 176, 212):
        cv.line([(x, 248.4), (x, 251.2)], "#120f1a", 1.6)
    # ---- platform front face ----
    cv.poly([(28, 242), (228, 242), (232, 247), (24, 247)], ST_D, OUT, 2.8)
    cv.line([(32, 243.4), (225, 243.4)], ST, 2.0)
    for x in (60, 96, 132, 164, 200):
        cv.line([(x, 244.2), (x, 246.2)], ST_DD, 1.5)
    cv.line([(32, 246.0), (226, 246.0)], GD_D, 1.8)
    cv.line([(38, 244.8), (124, 244.8)], GD, 1.0)
    for x in (46, 212):
        cv.line([(x - 3.6, 243.6), (x, 245.0), (x + 3.6, 243.6)], CY, 1.4)
    # ---- platform top surface (throne stands & boots rest here) ----
    cv.poly([(44, 228), (212, 228), (228, 242), (28, 242)], ST_L, OUT, 2.8)
    cv.poly([(42, 233), (214, 233), (222, 241), (34, 241)], "#6c6289", None)
    cv.poly([(48, 229.4), (208, 229.4), (214, 232.6), (42, 232.6)], ST, None)
    for (x0, x1) in ((70, 58), (98, 90), (128, 128), (158, 166), (186, 198)):
        cv.line([(x0, 229.8), (x1, 241.2)], ST, 1.5)
    cv.line([(31, 241.0), (225, 241.0)], GD, 2.0)
    cv.line([(38, 239.8), (130, 239.8)], GD_L, 1.0)
    cv.line([(45.4, 229.2), (29.8, 241.6)], ST_LL, 1.6)
    cv.line([(211, 229.2), (226.4, 241.6)], ST_D, 1.8)


def _spire(cv, bl, br, tip):
    mid = lerp_pt(bl, br, 0.5)
    cv.poly([bl, tip, br], GD, OUT, 2.8)
    cv.poly([mid, tip, br], GD_D, None)
    cv.poly([lerp_pt(bl, mid, 0.55), tip, mid], GD_L, None)
    cv.line([lerp_pt(bl, tip, 0.12), lerp_pt(bl, tip, 0.74)], GD_LL, 1.3)
    cv.capsule(bl, br, 2.4, 2.4, GD_D, OUT, 2.4)
    cv.line([lerp_pt(bl, br, 0.10), lerp_pt(bl, br, 0.54)], GD, 1.4)
    cv.circle(mid[0], mid[1] + 0.6, 2.3, GD_L, OUT, 1.4)
    cv.circle(mid[0], mid[1] + 0.6, 1.1, CY, None)


def draw_throne_body(cv):
    # ---- crown of golden spires behind the backrest ----
    for bl, br, tip in (((117, 52), (139, 52), (128, 4)),
                        ((92, 56), (108, 64), (74, 14)),
                        ((66, 70), (82, 82), (44, 34))):
        _spire(cv, bl, br, tip)
        _spire(cv, (256 - br[0], br[1]), (256 - bl[0], bl[1]), (256 - tip[0], tip[1]))

    # ---- tall golden backrest frame ----
    frame = [(54, 232), (54, 112), (48, 102), (48, 82), (60, 62), (86, 46), (128, 36),
             (170, 46), (196, 62), (208, 82), (208, 102), (202, 112), (202, 232)]
    cv.blob(frame, GD_D, OUT, 3.2, steps=4)
    bevel = [(62, 232), (62, 114), (56, 104), (56, 86), (66, 69), (90, 54), (128, 45),
             (166, 54), (190, 69), (200, 86), (200, 104), (194, 114), (194, 232)]
    cv.blob(bevel, GD, None, steps=4)
    cv.line(open_spline([(58.6, 226), (58.6, 113), (52.6, 102), (52.6, 83), (64.4, 64.6), (88.6, 49.6), (128, 40.4)], 8), GD_L, 2.0)
    cv.line(open_spline([(53.8, 100), (53.8, 84), (65.4, 66.2), (89.6, 51.6), (128, 42.4)], 8), GD_LL, 1.0)
    cv.line(open_spline([(197.4, 226), (197.4, 103), (197.0, 83), (185.6, 64.6), (167.4, 49.6), (128, 40.0)], 8), GD_DD, 2.2)
    cv.line(open_spline([(189.6, 226), (189.6, 115), (196.0, 103), (196.0, 85), (184.8, 66.4), (166.6, 52.0)], 8), GD_D, 2.0)
    # fluting on the side columns
    for x, col in ((65.0, GD_L), (69.0, GD_DD)):
        cv.line([(x, 118), (x, 226)], col, 1.4)
    for x, col in ((187.0, GD_DD), (191.0, GD)):
        cv.line([(x, 118), (x, 226)], col, 1.4)

    # ---- crimson velvet inner panel ----
    panel = [(67, 230), (67, 116), (61, 105), (63, 91), (73, 77), (96, 64), (128, 57),
             (160, 64), (183, 77), (193, 91), (195, 105), (189, 116), (189, 230)]
    cv.blob(panel, CP_D, OUT, 2.6, steps=4)
    cv.blob([(71, 118), (71, 92), (80, 79), (96, 69), (112, 64), (112, 100), (88, 102), (78, 112)], CP, None, steps=5)
    cv.blob([(80, 92), (88, 82), (100, 74), (108, 70), (108, 86), (92, 90)], CP_L, None, steps=5)
    cv.blob([(160, 68), (182, 80), (191, 92), (186, 108), (184, 224), (166, 224), (168, 120), (156, 86)], CP_DD, None, steps=5)
    pipe = open_spline([(61.6, 105), (63.6, 91.4), (73.6, 77.6), (96, 64.6), (128, 57.6),
                        (160, 64.6), (182.4, 77.6), (192.4, 91.4), (194.4, 105)], 8)
    cv.line(pipe, GD_D, 2.6)
    cv.line(pipe, GD, 1.3)
    for i, (x0, x1, x2) in enumerate(((74, 78, 74), (84, 88, 82), (170, 168, 172), (182, 180, 184))):
        cv.line(open_spline([(x0, 112), (x1, 150), (x2, 190), (x1 - 1, 224)], 6), CP_DD if i > 1 else CP_D, 1.8)

    # gem studs on the columns + corner bosses
    for y in (124, 154, 184, 212):
        _gem(cv, 57.6, y, 2.9, 3.6, glow=False)
        _gem(cv, 198.4, y, 2.9, 3.6, glow=False)
    for x in (52.0, 204.0):
        cv.ellipse(x, 88.0, 6.8, 6.8, GD, OUT, 2.6)
        cv.ellipse(x - 0.5, 87.0, 4.4, 4.4, GD_D, OUT, 1.4)
        _gem(cv, x, 88.0, 3.2, 4.2, glow=False)

    # ---- sun-eye emblem set in the apex spire ----
    cv.glow(128, 30, 21, BLUE_GLOW, 75)
    for ang_deg, length in ((0, 14.0), (180, 14.0), (-45, 13.2), (-135, 13.2), (45, 12.2), (135, 12.2)):
        a = math.radians(ang_deg)
        d = (math.cos(a), math.sin(a))
        p = (-d[1], d[0])
        b0 = (128.0 + d[0] * 8.6, 30.0 + d[1] * 8.6)
        tip = (128.0 + d[0] * length, 30.0 + d[1] * length)
        cv.poly([(b0[0] + p[0] * 2.4, b0[1] + p[1] * 2.4), tip, (b0[0] - p[0] * 2.4, b0[1] - p[1] * 2.4)], GD, OUT, 1.9)
        cv.poly([b0, lerp_pt((128.0, 30.0), tip, 0.82), (b0[0] - p[0] * 0.9, b0[1] - p[1] * 0.9)], GD_L, None)
    cv.circle(128, 30, 9.8, GD, OUT, 2.6)
    cv.circle(128, 30.5, 7.2, GD_D, None)
    cv.circle(128, 30, 6.6, "#1a0c1c", OUT, 1.6)
    cv.poly(lens_pts(128, 30, 5.4, 3.5), CY, OUT, 1.3)
    cv.poly(lens_pts(128, 30, 3.5, 2.1), CY_L, None)
    cv.circle(128, 30, 1.4, "#0b2342", None)
    cv.circle(126.8, 28.9, 0.85, WH, None)

    # ---- seat cushion ----
    cv.blob([(66, 182), (74, 178), (182, 178), (190, 182), (190, 188), (184, 193), (72, 193), (66, 188)],
            CP_L, OUT, 2.8, steps=5)
    cv.line([(74, 180.2), (182, 180.2)], "#f2795f", 1.4)
    cv.blob([(100, 184), (156, 184), (160, 192), (96, 192)], CP, None, steps=5)
    # ---- seat front rail ----
    cv.poly([(62, 189), (194, 189), (194, 201), (62, 201)], GD_D, OUT, 3.0)
    cv.line([(65, 190.8), (191, 190.8)], GD_L, 2.2)
    cv.line([(65, 194.0), (191, 194.0)], GD, 1.2)
    cv.line([(66, 199.2), (190, 199.2)], GD_DD, 2.0)
    for x in (68.6, 187.4):
        cv.poly(diamond_pts(x, 195.4, 5.2, 5.8), GD, OUT, 2.0)
        cv.poly(diamond_pts(x, 195.4, 2.9, 3.5), "#1a0c1c", OUT, 1.2)
        cv.poly(diamond_pts(x - 0.2, 195.2, 1.7, 2.1), CY, None)
        cv.circle(x - 0.6, 194.4, 0.7, CY_L, None)

    # ---- plinth (gold pedestal under the seat) ----
    cv.poly([(68, 201), (188, 201), (190, 227), (66, 227)], GD_D, OUT, 3.0)
    cv.poly([(70, 203), (84, 203), (84, 225), (69, 225)], GD, None)
    cv.poly([(172, 203), (186, 203), (187, 225), (172, 225)], GD_D, None)
    cv.line([(72.4, 205), (72.0, 223)], GD_L, 1.8)
    cv.line([(78.4, 205), (78.0, 223)], GD_DD, 1.6)
    cv.line([(175.6, 205), (175.6, 223)], GD, 1.4)
    cv.line([(182.4, 205), (182.8, 223)], GD_DD, 1.8)
    cv.poly([(89, 204), (167, 204), (167, 224), (89, 224)], "#2a1622", OUT, 2.2)
    cv.line([(91.4, 205.8), (164.6, 205.8)], GD_D, 1.6)
    cv.line([(91.4, 222.2), (164.6, 222.2)], GD_DD, 1.6)
    # glowing eye sigil in the recess (seen between the shins)
    cv.glow(128, 214, 19, BLUE_GLOW, 80)
    cv.poly(lens_pts(128, 214, 11.5, 7.0), GD, OUT, 2.2)
    cv.poly(lens_pts(128, 214, 8.8, 5.0), "#1a0c1c", OUT, 1.2)
    cv.poly(lens_pts(128, 214, 6.8, 3.8), CY_D, None)
    cv.poly(lens_pts(128, 214, 5.4, 3.0), CY, None)
    cv.circle(128, 214, 2.1, "#0b2342", None)
    cv.circle(126.4, 212.8, 1.1, CY_L, None)
    # base molding resting on the platform
    cv.blob([(63, 225), (193, 225), (195, 229.5), (192, 232.6), (64, 232.6), (61, 229.5)], GD, OUT, 2.8, steps=4)
    cv.line([(66, 226.4), (190, 226.4)], GD_L, 1.8)
    cv.line([(66, 230.8), (190, 230.8)], GD_DD, 1.6)


def draw_cape_throne(cv):
    # ---- left drape: over the armrest, behind the post, pooled on the platform ----
    cv.blob([(88, 124), (70, 136), (58, 158), (50, 184), (44, 210), (42, 230), (48, 240), (60, 240),
             (66, 228), (68, 208), (74, 184), (84, 160), (96, 138)], CP, OUT, 3.0, steps=5)
    cv.blob([(70, 160), (62, 186), (58, 212), (60, 232), (66, 232), (70, 208), (78, 182), (86, 158)], CP_D, None, steps=5)
    for ctrl, r0, r1, fill, hi, sh in (
            ([(88, 128), (66, 150), (52, 180), (46, 220)], 8.0, 2.2, CP_L, CP_LL, CP),
            ([(94, 136), (78, 162), (68, 192), (62, 228)], 7.0, 2.0, CP, CP_L, CP_D)):
        curved_taper(cv, ctrl, r0, r1, fill, ow=2.6, hi=hi, sh=sh, lit=1, pw=0.9,
                     hi_k=(0.18, 0.84), sh_k=(-0.86, -0.22), hi_t=(0.14, 0.86), sh_t=(0.10, 0.92))
    curved_taper(cv, [(44, 222), (52, 234), (64, 239), (76, 232)], 5.0, 2.0, CP_L, ow=2.4, hi=CP_LL, sh=CP, lit=1, pw=0.9)
    cv.polyline_outlined(open_spline([(90, 124), (72, 136), (59, 158), (51, 184), (45, 210)], 6), GD, 2.2, OUT, 1.3)

    # ---- right drape (bigger, pooling over the platform edge) ----
    cv.blob([(170, 124), (190, 132), (206, 152), (216, 176), (224, 202), (227, 224), (223, 238), (212, 243),
             (200, 242), (190, 234), (186, 214), (182, 190), (176, 162), (166, 138)], CP, OUT, 3.0, steps=5)
    cv.blob([(176, 150), (190, 178), (198, 208), (204, 236), (212, 236), (216, 216), (208, 184), (196, 156), (184, 142)],
            CP_D, None, steps=5)
    for ctrl, r0, r1, fill, hi, sh, lit in (
            ([(176, 128), (200, 154), (214, 190), (221, 228)], 10.0, 3.0, CP_L, CP_LL, CP, -1),
            ([(170, 136), (190, 166), (202, 202), (208, 236)], 9.0, 2.6, CP, CP_L, CP_D, -1),
            ([(164, 144), (180, 172), (190, 206), (196, 238)], 7.5, 2.2, CP_L, CP_LL, CP, -1)):
        curved_taper(cv, ctrl, r0, r1, fill, ow=2.6, hi=hi, sh=sh, lit=lit, pw=0.9,
                     hi_k=(0.18, 0.84), sh_k=(-0.86, -0.22), hi_t=(0.14, 0.86), sh_t=(0.10, 0.92))
    curved_taper(cv, [(225, 225), (217, 239), (201, 242), (188, 236)], 6.0, 2.2, CP_L, ow=2.4, hi=CP_LL, sh=CP, lit=-1, pw=0.9)
    trim = [(172, 122), (191, 130), (207, 150), (216, 174), (223, 200), (226, 222), (224, 236)]
    cv.polyline_outlined(open_spline(trim, 6), GD, 2.6, OUT, 1.5)
    cv.line(open_spline([(p[0] - 0.4, p[1] - 0.9) for p in trim], 6), GD_L, 1.0)


def draw_throne_arms(cv):
    for sgn in (-1, 1):
        def M(x, y):
            return (128.0 + sgn * (128.0 - x), y)
        # armrest slab
        slab = [M(56, 151), M(99, 151), M(105, 154), M(105, 159), M(100, 163), M(58, 163), M(52, 160), M(51, 155)]
        cv.blob(slab, GD_D, OUT, 3.0, steps=4)
        cv.line([M(57, 153.2), M(99, 153.2)], GD_L, 2.2)
        cv.line([M(56, 156.8), M(101, 156.8)], GD, 1.5)
        cv.line([M(58, 161.0), M(100, 161.0)], GD_DD, 1.8)
        # scroll finial
        sc = M(54, 157)
        cv.circle(sc[0], sc[1], 8.2, GD, OUT, 2.8)
        cv.circle(sc[0], sc[1], 6.8, GD_L, None)
        cv.circle(sc[0] + sgn * 0.4, sc[1] + 0.6, 5.2, GD_D, OUT, 1.6)
        _gem(cv, sc[0], sc[1], 3.2, 4.2, glow=True, halo=10.0, a=70)
        # support post
        cv.poly([M(58, 163), M(72, 163), M(73, 225), M(57, 225)], GD_D, OUT, 3.0)
        cv.poly([M(60, 165), M(65.5, 165), M(65, 223), M(59.5, 223)], GD, None)
        cv.line([M(61.4, 166), M(61.0, 222)], GD_L, 1.8)
        cv.line([M(68.6, 166), M(68.8, 222)], GD_DD, 1.8)
        # post base bulge
        cv.blob([M(55, 219), M(75, 219), M(77, 224), M(75, 228.6), M(55, 228.6), M(53, 224)], GD, OUT, 2.6, steps=4)
        cv.line([M(57, 221), M(73, 221)], GD_L, 1.4)
        cv.line([M(57, 226.8), M(73, 226.8)], GD_DD, 1.4)


def draw_throne(cv):
    draw_dais(cv)
    draw_throne_body(cv)
    draw_cape_throne(cv)
    draw_throne_arms(cv)

    # ---- hair behind the head / shoulders (bowed, under the seat transform) ----
    _tfit(cv, tsc=0.82, tx=128.0, ty=90.0, ang=3.0)
    draw_hair_back_stand(cv)
    cv.reset_transform()

    # ---- legs: seated (thighs pushed out over the seat edge, shins dropped) ----
    draw_leg_stand(cv, -1, hip_y=177.0, knee_y=187.0, ankle_y=221.0, spread=1.7)
    draw_leg_stand(cv, +1, hip_y=177.0, knee_y=187.0, ankle_y=221.0, spread=1.7)
    # tabard hanging between the knees, over the seat rail
    draw_tabard(cv, cx=128.0, y0=168.0, y1=204.0, w0=9.4, w1=8.8, tip=11.0)

    # ---- torso (smaller, sunk into the seat) ----
    _tfit(cv, tsc=0.84, tx=128.0, ty=90.0)
    draw_torso_stand(cv, eye_mode="calm")
    cv.reset_transform()

    # ---- arms resting along the armrests ----
    draw_arm(cv, (98.0, 140.0), (74.0, 151.0), (49.0, 154.0), s=0.9, deg_el=-25.0)
    draw_arm(cv, (158.0, 140.0), (182.0, 151.0), (188.0, 165.5), s=0.9, deg_el=25.0)

    # ---- staff planted beside the throne, held loosely ----
    draw_staff(cv, butt=(36.0, 242.0), ang=-90.0, head_len=166.0, s=0.84, mode="calm", power=0.9, rays=False)
    draw_fist(cv, 36.8, 157.0, s=0.95, flip=-1, gem=False)

    # ---- pauldrons ----
    draw_pauldron(cv, 93.1, 127.0, 21.4, 18.1, deg=-9.0, flip=-1, gem_mode="calm", ow=2.8)
    draw_pauldron(cv, 162.9, 127.0, 21.4, 18.1, deg=9.0, flip=1, gem_mode="calm", ow=2.8)

    # ---- neck + head (slightly bowed, contemplative) ----
    _tfit(cv, tsc=0.82, tx=128.0, ty=90.0, ang=3.0)
    draw_neck(cv, 128.0, 87.0, 101.0, w=8.8)
    draw_head(cv, 128.0, 66.0, s=1.0, eye_mode="calm", mouth="closed", horn_scale=1.0,
              eye_glow_r=0.8, brow=1.2)
    draw_hair_front_stand(cv)
    curved_taper(cv, [(118.0, 102.0), (117.0, 108.0), (118.0, 114.0), (120.0, 119.0)], 4.4, 0.8, HR, ow=2.2, hi=HR_L, sh=HR_D, lit=1, pw=0.9)
    curved_taper(cv, [(125.0, 104.0), (125.0, 110.0), (126.4, 116.0), (128.0, 121.0)], 4.6, 0.8, HR, ow=2.2, hi=HR_L, sh=HR_D, lit=1, pw=0.9)
    curved_taper(cv, [(132.0, 104.0), (132.8, 109.0), (132.4, 114.0), (131.8, 118.0)], 4.2, 0.8, HR_L, ow=2.2, hi=HR_LL, sh=HR, lit=-1, pw=0.9)
    cv.reset_transform()

    # ---- left hand hanging over the armrest front, embers dripping ----
    draw_fist(cv, 189.0, 172.5, s=0.95, flip=1, gem=True)
    cv.glow(191.0, 187.0, 13.0, BLUE_GLOW, 70)
    cv.glow(191.0, 185.0, 8.0, CYAN, 80)
    flame_tongue(cv, (191.0, 180.0), (194.5, 197.0), 6.5, bend=2.6, fill=CY, core=CY_L, ow=2.0, hot=0.55)
    flame_tongue(cv, (187.5, 181.0), (186.0, 194.0), 5.5, bend=-2.0, fill=CY_M, core=CY, ow=1.9, hot=0.5)
    spark(cv, 197.0, 190.0, 2.0, CY_L, WH)

    # ---- FX: calm rising motes around the staff head & throne ----
    motes = [
        (60.0, 58.0, 2.0, CY_L, WH, "diamond"),
        (22.0, 96.0, 1.7, CY, CY_L, "dot"),
        (84.0, 90.0, 1.5, CY, CY_L, "dot"),
        (56.0, 34.0, 1.9, CY_L, WH, "diamond"),
        (16.0, 140.0, 1.6, CY, CY_L, "dot"),
        (218.0, 110.0, 1.7, CY_L, WH, "diamond"),
        (236.0, 148.0, 1.5, CY, CY_L, "dot"),
        (226.0, 74.0, 1.5, CY, CY_L, "dot"),
        (104.0, 22.0, 1.6, CY, CY_L, "dot"),
    ]
    for x, y, r, c, core, kind in motes:
        cv.glow(x, y, r * 3.2, BLUE_GLOW, 65)
        mote(cv, x, y, r, c, core, None, kind)


# ---------------------------------------------------------------------------
# RAGE STATE  (WRATH OF THE PRIMARCH - psychic fire wings)
# ---------------------------------------------------------------------------
def _pel(cx, cy, rx, ry, deg):
    a = math.radians(deg)
    return (cx + math.cos(a) * rx, cy + math.sin(a) * ry)


def draw_rage_ring(cv):
    """Crackling ring of energy + licking flames encircling the primarch."""
    cx, cy, rx, ry = 128.0, 140.0, 107.0, 103.0
    for c in (0, 45, 90, 135, 180, 225, 270, 315):
        a0, a1 = c - 18, c + 18
        pts = arc_pts(cx, cy, rx, ry, a0, a1, 14)
        glow_path(cv, pts, CYAN, 5.5, 65, step=7.0)
        cv.line(pts, CY_DD, 3.8, cap=False)
        cv.line(pts, CY, 2.2, cap=False)
        cv.line(pts, CY_L, 0.9, cap=False)
        b = _pel(cx, cy, rx, ry, a1)
        t = _pel(cx, cy, rx + 10, ry + 10, a1 + 9)
        sign = 1.0 if math.cos(math.radians(a1)) >= 0 else -1.0
        flame_tongue(cv, b, t, 8.5, bend=sign * 2.0, fill=CY, core=CY_L, ow=2.0, hot=0.58)


def draw_wing(cv, side):
    """One wing of psychic fire (side=-1 viewer-left, +1 viewer-right)."""
    def X(x):
        return x if side < 0 else 256.0 - x
    def P(x, y):
        return (X(x), y)

    # soft fire glow behind the wing
    cv.glow(X(62.0), 72.0, 56.0, BLUE_GLOW, 78)
    cv.glow(X(74.0), 116.0, 44.0, CYAN, 52)
    cv.glow(X(32.0), 56.0, 34.0, CYAN, 46)

    # dark-cyan backing silhouette so the wing reads as a solid blazing shape
    backing = [
        ((118, 132), (68, 190), 15.0, 0.0),
        ((112, 126), (40, 174), 18.0, -2.5),
        ((104, 112), (18, 150), 21.0, -4.5),
        ((92, 92), (5, 114), 23.0, -5.5),
        ((74, 66), (4, 82), 24.0, -6.0),
        ((56, 44), (5, 50), 23.0, -5.5),
        ((42, 32), (9, 8), 21.0, -5.0),
    ]
    for base, tip, w, bend in backing:
        flame_tongue(cv, P(*base), P(*tip), w, bend=bend * (-side), fill=CY_D, core=CY_DD, ow=2.6, hot=0.6)

    # feather blades (root-first so the upper feathers overlap)
    feathers = [
        ((118, 130), (70, 186), 10.0, 0.0, CY_M, CY),
        ((114, 124), (46, 168), 13.0, -2.5, CY, CY_L),
        ((106, 110), (24, 144), 16.0, -4.5, CY_M, CY),
        ((94, 90), (10, 110), 18.0, -5.5, CY, CY_L),
        ((76, 64), (6, 78), 19.0, -6.0, CY_M, CY),
        ((58, 42), (5, 46), 18.0, -5.5, CY, CY_L),
        ((44, 30), (8, 12), 17.0, -5.0, CY_L, WH),
    ]
    for base, tip, w, bend, fill, core in feathers:
        flame_tongue(cv, P(*base), P(*tip), w, bend=bend * (-side), fill=fill, core=core, ow=2.5, hot=0.52)

    # wing-arm bone on top
    bone = [(118, 128), (96, 80), (62, 44), (28, 16)]
    curved_taper(cv, [P(*p) for p in bone], 11.5, 2.8, CY_M, ow=2.9, hi=CY_L, sh=CY_D, lit=-1, pw=0.9, n=24,
                 hi_k=(0.20, 0.84), sh_k=(-0.90, -0.28), hi_t=(0.04, 0.86), sh_t=(0.06, 0.94))
    bc = bez(*[P(*p) for p in bone], 24)
    cv.line(bc[3:22], CY_L, 3.2)
    cv.line(bc[5:19], WH, 1.8)
    glow_path(cv, bc[2::3], WH, 5.0, 55, step=2.0)

    # short hot blades near the root for depth
    for base, tip, w, bend in (((108, 122), (72, 130), 9.0, 2.0),
                               ((104, 110), (66, 102), 9.0, 3.0),
                               ((96, 92), (62, 72), 9.5, 4.0)):
        flame_tongue(cv, P(*base), P(*tip), w, bend=bend * (-side), fill=CY_L, core=WH, ow=2.2, hot=0.6)

    # lightning veins running through the feathers
    zap(cv, [P(100, 96), P(60, 100), P(22, 96)], width=2.2, amp=3.0, seed=11 + (side > 0))
    zap(cv, [P(84, 70), P(52, 64), P(18, 52)], width=2.0, amp=2.6, seed=23 + (side > 0))
    zap(cv, [P(78, 64), P(70, 100), P(44, 140)], width=2.0, amp=3.0, seed=31 + (side > 0))


def draw_hair_rage_back(cv):
    locks = [
        ([(128, 44), (129, 28), (128, 16), (136, 6)], 7.0, 1.1, HR_L, HR_LL, HR, -1),
        ([(123, 46), (115, 30), (104, 18), (92, 10)], 7.8, 1.2, HR, HR_L, HR_D, 1),
        ([(133, 46), (141, 30), (152, 18), (164, 10)], 7.8, 1.2, HR, HR_L, HR_D, -1),
        ([(118, 52), (100, 40), (84, 32), (60, 32)], 7.0, 1.2, HR_L, HR_LL, HR, 1),
        ([(138, 52), (154, 40), (172, 32), (196, 30)], 7.0, 1.2, HR_L, HR_LL, HR, -1),
    ]
    for ctrl, r0, r1, fill, hi, sh, lit in locks:
        curved_taper(cv, ctrl, r0, r1, fill, ow=2.6, hi=hi, sh=sh, lit=lit, pw=0.9,
                     hi_k=(0.18, 0.86), sh_k=(-0.86, -0.20), hi_t=(0.10, 0.86), sh_t=(0.10, 0.92))
        cv.line(bez(*ctrl, 20)[:13], HR_DD, 1.3)


def draw_hair_rage_front(cv):
    locks = [
        ([(113, 104), (98, 100), (84, 104), (68, 116)], 5.0, 1.0, HR, HR_L, HR_D, 1),
        ([(143, 104), (158, 100), (172, 106), (188, 120)], 5.0, 1.0, HR_L, HR_LL, HR, -1),
        ([(140, 56), (152, 48), (166, 46), (180, 52)], 4.6, 1.0, HR, HR_L, HR_D, -1),
        ([(116, 56), (104, 48), (90, 46), (76, 52)], 4.6, 1.0, HR, HR_L, HR_D, 1),
    ]
    for ctrl, r0, r1, fill, hi, sh, lit in locks:
        curved_taper(cv, ctrl, r0, r1, fill, ow=2.5, hi=hi, sh=sh, lit=lit, pw=0.9,
                     hi_k=(0.18, 0.86), sh_k=(-0.86, -0.20), hi_t=(0.10, 0.86), sh_t=(0.10, 0.92))
        cv.line(bez(*ctrl, 20)[:10], HR_DD, 1.2)


def draw_cape_rage(cv):
    # mass behind the torso (kept narrow so the wings read)
    cv.blob([(104, 108), (114, 98), (128, 94), (142, 98), (152, 108), (160, 130), (156, 162), (146, 190),
             (138, 204), (128, 206), (118, 204), (110, 190), (100, 162), (96, 130)], CP, OUT, 3.0, steps=5)
    cv.blob([(128, 100), (140, 104), (152, 130), (150, 164), (138, 196), (128, 202), (118, 196), (106, 164), (104, 130)],
            CP_D, None, steps=5)

    locks = [
        # billows out to the side, then curls down (S-curve)
        ([(98, 134), (72, 126), (44, 140), (20, 170)], 12.5, 1.8, CP, CP_L, CP_D),
        ([(100, 146), (80, 168), (50, 190), (28, 224)], 12.0, 1.8, CP_L, CP_LL, CP),
        ([(106, 156), (90, 184), (72, 214), (58, 244)], 10.5, 1.6, CP, CP_L, CP_D),
    ]
    for sgn in (-1, 1):
        for k, (ctrl, r0, r1, fill, hi, sh) in enumerate(locks):
            c = ctrl if sgn < 0 else [(256.0 - x, y) for x, y in ctrl]
            lit = 1 if sgn < 0 else -1
            curved_taper(cv, c, r0, r1, fill, ow=2.7, hi=hi, sh=sh, lit=lit, pw=0.9,
                         hi_k=(0.18, 0.86), sh_k=(-0.86, -0.20), hi_t=(0.12, 0.86), sh_t=(0.10, 0.92))
            cv.line(bez(*c, 20)[:13], CP_DD, 1.4)
            if k == 0:
                trim = lock_edge(c, r0, r1, k=0.90, side=(1 if sgn < 0 else -1), pw=0.9, n=18, t0=0.12, t1=0.86)
                cv.polyline_outlined(trim, GD, 2.6, OUT, 1.5)
                cv.line([(p[0] - 0.3, p[1] - 0.9) for p in trim], GD_L, 1.0)


def draw_rage_fx(cv):
    # ---- blazing burst around the outstretched left fist (viewer-right) ----
    hx, hy = 221.0, 107.0
    cv.glow(hx, hy, 30.0, BLUE_GLOW, 105)
    cv.glow(hx, hy, 17.0, CYAN, 115)
    for base, tip, w, bend, fill, core in (
            ((222, 108), (246, 82), 11.5, -5.0, CY_L, WH),
            ((225, 108), (249, 101), 10.5, -4.0, CY, CY_L),
            ((224, 112), (245, 126), 9.5, 4.0, CY_M, CY),
            ((219, 110), (236, 136), 9.0, 4.5, CY, CY_L),
            ((218, 104), (232, 80), 9.0, -4.5, CY, CY_L),
            ((214, 116), (218, 136), 7.0, 3.0, CY_M, CY)):
        flame_tongue(cv, base, tip, w, bend=bend, fill=fill, core=core, ow=2.2, hot=0.55)
    spark(cv, 223.0, 106.0, 6.5, WH, WH, outline=None)
    spark(cv, 236.0, 92.0, 3.6, CY_L, WH)

    # ---- crackle around the staff hand (viewer-left) ----
    cv.glow(46.0, 113.0, 20.0, BLUE_GLOW, 85)
    for base, tip, w, bend, fill, core in (
            ((46, 107), (32, 89), 8.0, -3.0, CY, CY_L),
            ((43, 115), (25, 113), 8.0, -3.0, CY_M, CY),
            ((46, 122), (31, 134), 7.0, -2.5, CY, CY_L)):
        flame_tongue(cv, base, tip, w, bend=bend, fill=fill, core=core, ow=2.1, hot=0.55)

    # ---- sparks, crystal shards, motes ----
    for x, y, r in ((40, 28, 4.0), (216, 28, 4.0), (128, 14, 3.0), (84, 196, 2.8), (172, 196, 2.8)):
        cv.glow(x, y, r * 2.6, BLUE_GLOW, 72)
        spark(cv, x, y, r, CY_L, WH)

    shards = [
        (26, 22, 4.2, 1.9, 28), (230, 24, 4.2, 1.9, -28), (46, 74, 3.4, 1.5, 40), (210, 74, 3.4, 1.5, -40),
        (30, 170, 3.6, 1.6, -30), (226, 170, 3.6, 1.6, 30), (96, 14, 3.2, 1.4, 12), (160, 14, 3.2, 1.4, -12),
        (44, 212, 2.8, 1.2, 20), (212, 212, 2.8, 1.2, -20), (14, 104, 3.2, 1.4, 70), (242, 104, 3.2, 1.4, -70),
    ]
    for x, y, l, w, deg in shards:
        cv.glow(x, y, l * 2.4, CYAN, 80)
        cv.poly(diamond_pts(x, y, w, l, deg), CY_L, OUT, 1.5)
        cv.poly(diamond_pts(x - 0.3, y - 0.5, w * 0.45, l * 0.5, deg), WH, None)

    motes = [(36, 54, 2.3, "diamond"), (220, 54, 2.3, "diamond"), (10, 200, 2.0, "dot"), (246, 200, 2.0, "dot"),
             (128, 26, 2.0, "diamond"), (110, 238, 2.0, "dot"), (146, 238, 2.0, "dot")]
    for x, y, r, kind in motes:
        cv.glow(x, y, r * 3.0, BLUE_GLOW, 70)
        mote(cv, x, y, r, CY_L if kind == "diamond" else CY, WH if kind == "diamond" else CY_L, None, kind)


def draw_rage(cv):
    # ---- aura: ground burst + full-canvas halo (behind everything) ----
    cv.glow(128, 246, 66, CYAN, 60, ry=9)
    cv.glow(128, 132, 122, BLUE_GLOW, 58, ry=118)
    cv.glow(128, 132, 96, CYAN, 44, ry=96)

    # ---- psychic wings, energy ring and outer lightning (all behind the body) ----
    draw_wing(cv, -1)
    draw_wing(cv, +1)
    draw_rage_ring(cv)
    for pts, w, amp, seed in (
            ([(104, 150), (62, 192), (28, 238)], 2.6, 3.8, 101),
            ([(152, 150), (194, 192), (228, 238)], 2.6, 3.8, 102),
            ([(94, 126), (56, 114), (16, 120)], 2.2, 3.0, 111),
            ([(162, 126), (200, 114), (240, 120)], 2.2, 3.0, 112)):
        zap(cv, pts, width=w, amp=amp, seed=seed, color=CY, core=CY_L)

    # ---- wild hair flying up behind the crown ----
    draw_hair_rage_back(cv)

    # ---- billowing crimson cape ----
    draw_cape_rage(cv)

    # ---- legs: wide planted stance ----
    draw_leg_stand(cv, -1, hip_y=179.0, knee_y=206.0, ankle_y=234.0, spread=1.72, ow=3.0)
    draw_leg_stand(cv, +1, hip_y=179.0, knee_y=206.0, ankle_y=234.0, spread=1.72, ow=3.0)
    draw_tabard(cv, cx=128.0, y0=163.0, y1=226.0, w0=9.6, w1=9.2, tip=13.0)

    # ---- torso (enlarged) ----
    _tfit(cv, tsc=1.06, tx=128.0, ty=72.0)
    draw_torso_stand(cv, eye_mode="bright")
    cv.reset_transform()

    # ---- arms: his right raised with the staff, his left flung wide ----
    draw_arm(cv, (90.0, 132.0), (61.0, 138.0), (52.0, 118.0), s=1.04, deg_el=-25.0)
    draw_arm(cv, (170.0, 134.0), (200.0, 131.0), (214.0, 116.0), s=1.04, deg_el=25.0)

    # ---- pauldrons ----
    draw_pauldron(cv, 82.0, 119.0, 26.0, 21.6, deg=-10.0, flip=-1, gem_mode="rage", spike=1.05, ow=3.0)
    draw_pauldron(cv, 174.0, 119.0, 26.0, 21.6, deg=10.0, flip=1, gem_mode="rage", spike=1.05, ow=3.0)

    # ---- staff thrust skyward + both fists ----
    draw_staff(cv, butt=(61.5, 180.5), ang=-100.0, head_len=136.0, s=0.86, mode="rage", power=0.85, rays=False)
    draw_fist(cv, 49.4, 112.5, s=1.05, flip=-1, gem=False)
    draw_fist(cv, 221.0, 107.5, s=1.08, flip=1, gem=True)

    # ---- neck + roaring head with blazing white eye ----
    _tfit(cv, tsc=1.06, tx=128.0, ty=72.0)
    draw_neck(cv, 128.0, 86.0, 100.0, w=9.0)
    draw_head(cv, 128.0, 66.0, s=1.0, eye_mode="rage", mouth="roar", horn_scale=1.10, horn_lift=2.5,
              horn_tips_extra=2.0, eye_rays=True, eye_glow_r=0.95, brow=1.25, ow_head=2.9)
    cv.reset_transform()

    # ---- wild front locks whipping across the beard ----
    draw_hair_rage_front(cv)

    # ---- FX ----
    draw_rage_fx(cv)


# ---------------------------------------------------------------------------
# Render + build
# ---------------------------------------------------------------------------
def render_state(name):
    cv = Canvas(W, H)
    if name == "stand":
        draw_stand(cv)
    elif name == "throne":
        draw_throne(cv)
    elif name == "rage":
        draw_rage(cv)
    else:
        raise ValueError(name)
    img = cv.finish()
    return img


def build(only=None):
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    for name, shadow in (("throne", (128.0, 251.5, 114.0, 5.2, 150.0)),
                         ("stand", (128.0, 250.6, 72.0, 6.0, 150.0)),
                         ("rage", (128.0, 250.6, 86.0, 6.6, 150.0))):
        if only and name not in only:
            continue
        img = render_state(name)
        img = add_ground_shadow(img, *shadow)
        path = ANIM_DIR / f"magnus_{name}.png"
        img.save(path, optimize=True)
        # debug crops
        img.save(WORK_DIR / f"{name}_full.png")
        crop = img.crop((96, 12, 416, 300))  # head + torso (screen px)
        crop = crop.resize((crop.width * 2, crop.height * 2), Image.Resampling.NEAREST)
        crop.save(WORK_DIR / f"{name}_head.png")
        arr = np.asarray(img)
        ys, xs = np.where(arr[..., 3] > 0)
        print(f"saved {path.name}: bbox=({xs.min()},{ys.min()})-({xs.max()},{ys.max()})")
    if only:
        return
    build_manifest()
    build_preview()


def build_manifest():
    manifest = {
        "throne": {"display_height": 300},
        "stand": {"display_height": 340},
        "rage": {"display_height": 400},
    }
    with open(ANIM_DIR / "_magnus_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("manifest written")


def _font(candidates, size):
    for fn in candidates:
        try:
            return ImageFont.truetype(str(Path("C:/Windows/Fonts") / fn), size)
        except Exception:
            continue
    return ImageFont.load_default()


def build_preview():
    bg = (45, 45, 52, 255)
    panel = (38, 38, 46, 255)
    pad = 18
    cell = 512  # shown 1:1 on the dark sheet
    top_h = 36
    cols = 3
    items = [("throne", "magnus_throne  512x512  (seated on the golden throne)"),
             ("stand", "magnus_stand  512x512  (risen, eye & crystal bright)"),
             ("rage", "magnus_rage  512x512  (WRATH - psychic fire wings)")]
    Wp = pad + cols * (cell + pad)
    row_h = top_h + cell + 8
    blast_w, blast_h = 656, 369
    has_blast = (ANIM_DIR / "magnus_blast.png").exists()
    Hp = pad + row_h + (pad + top_h + blast_h + 6 if has_blast else 0) + pad
    sheet = Image.new("RGBA", (Wp, Hp), bg)
    dr = ImageDraw.Draw(sheet)
    f_title = _font(["consolab.ttf", "consola.ttf", "arialbd.ttf"], 17)
    f_small = _font(["consola.ttf", "arial.ttf"], 14)
    for i, (name, label) in enumerate(items):
        x = pad + i * (cell + pad)
        y = pad + top_h
        dr.rectangle([x - 1, y - 1, x + cell, y + cell], outline=(74, 74, 88, 255))
        # anchor tick (bottom centre)
        dr.line([x + cell // 2 - 12, y + cell, x + cell // 2 + 12, y + cell], fill=(255, 90, 90, 255), width=2)
        im = Image.open(ANIM_DIR / f"magnus_{name}.png").convert("RGBA")
        im = im.resize((cell, cell), Image.Resampling.NEAREST)
        sheet.alpha_composite(im, (x, y))
        dr.text((x + 4, pad + 6), label, fill=(228, 230, 238, 255), font=f_title)
    if has_blast:
        y = pad + row_h + pad + top_h
        x = (Wp - blast_w) // 2
        dr.rectangle([x - 1, y - 1, x + blast_w, y + blast_h], outline=(74, 74, 88, 255))
        b = Image.open(ANIM_DIR / "magnus_blast.png").convert("RGBA").resize((blast_w, blast_h), Image.Resampling.BILINEAR)
        sheet.alpha_composite(b, (x, y))
        dr.text((x + 4, y - top_h + 6), "magnus_blast  1280x720 (shown 656x369)", fill=(228, 230, 238, 255), font=f_title)
    out = ANIM_DIR / "_preview_magnus.png"
    sheet.convert("RGB").save(out, optimize=True)
    print("preview saved", out, sheet.size)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    build(only=set(args) if args else None)
