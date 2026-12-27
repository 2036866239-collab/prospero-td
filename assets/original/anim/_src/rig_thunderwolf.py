"""Thunderwolf cavalry (thunderwolf) - Space Wolf rider on a giant frost wolf.
80x80 art grid -> 160x160 cell.
"""
from __future__ import annotations

import math
from puppet import *

FIT_SCALE = 0.92

W = H = 80
GY = 79.0
PAW_Y = 75.6

# wolf palette
WF = "#5f6d84"
WF_L = "#96a6bc"
WF_LL = "#d3e0ee"
WF_D = "#3c485e"
WF_DD = "#232c3f"
WF_M = "#7b8ca4"
EYE_Y = "#ffd84a"
EYE_YD = "#c07a10"

# rider colours
R_HAIR = "#c87931"
R_HAIR_L = "#f0a84d"
R_HAIR_D = "#834619"
R_HAIR_DD = "#552b10"
HORN = "#efe6cd"
HORN_L = "#fff8e6"
HORN_D = "#a79a7c"


# ---------------------------------------------------------------------------
# Wolf parts
# ---------------------------------------------------------------------------
def wolf_paw(cv, ankle, pitch, near=True, scale=1.0):
    base = WF if near else WF_D
    light = WF_L if near else WF_M
    dark = WF_D if near else WF_DD
    s = scale
    pts = [(-2.7, -2.8), (2.1, -2.9), (3.6, -1.3), (6.2, 0.0), (6.8, 2.0), (5.4, 3.2),
           (-2.6, 3.2), (-3.5, 1.6), (-3.3, -1.0)]
    cv.poly(tf(pts, ankle[0], ankle[1], pitch, s, s), base, OUT, 1.3)
    # toes
    for tx in (2.2, 3.9, 5.4):
        cv.ellipse(*tf([(tx, 1.0)], ankle[0], ankle[1], pitch, s, s)[0], 1.35 * s, 1.9 * s, light, OUT, 0.8, deg=pitch + 10)
    cv.poly(tf([(-2.2, -2.2), (1.4, -2.3), (2.4, -1.0), (0.4, -0.2), (-2.4, -0.6)], ankle[0], ankle[1], pitch, s, s), light, None)
    # claws
    for tx in (2.7, 4.3, 5.8):
        c0 = tf([(tx, 2.7)], ankle[0], ankle[1], pitch, s, s)[0]
        tip = polar(c0, pitch + 70, 2.5 * s)
        b1 = polar(c0, pitch + 180, 1.0 * s)
        b2 = polar(c0, pitch, 1.0 * s)
        cv.poly([b1, tip, b2], WHITE, OUT, 0.75)
    # fur tuft at back of paw
    t = tf([(-2.8, -0.8)], ankle[0], ankle[1], pitch, s, s)[0]
    fur_tuft(cv, t[0], t[1], 2.8 * s, pitch + 170, base, OUT, 0.9, dark)


def wolf_leg(cv, root, ankle, near=True, front=True, bend=1, splayed=False, scale=1.0):
    base = WF if near else WF_D
    light = WF_L if near else WF_M
    dark = WF_D if near else WF_DD
    if splayed:
        # a limp, stretched-out leg for collapse frames
        mid = lerp_pt(root, ankle, 0.55)
        mid = (mid[0], mid[1] + 1.0)
        cv.capsule(root, mid, 3.9, 2.9, base, OUT, 1.3)
        cv.capsule(mid, ankle, 2.9, 2.4, base, OUT, 1.25)
        cv.line([lerp_pt(root, mid, 0.2), lerp_pt(root, mid, 0.8)], light, 0.9)
        wolf_paw(cv, ankle, -8.0 if front else 8.0, near, scale=0.96)
        return
    l1, l2 = (8.5, 8.7) if front else (8.2, 8.5)
    knee, ank = ik(root, ankle, l1, l2, bend)
    # upper leg
    cv.capsule(root, knee, 4.4, 3.1, base, OUT, 1.35)
    cv.line([lerp_pt(root, knee, 0.2), lerp_pt(root, knee, 0.72)], light, 1.0)
    # lower leg
    cv.capsule(knee, ank, 2.95, 2.4, base, OUT, 1.25)
    cv.line([lerp_pt(knee, ank, 0.25), lerp_pt(knee, ank, 0.7)], light, 0.85)
    # fur cuff at hock/knee
    fur_tuft(cv, knee[0] - 0.2, knee[1] - 0.4, 3.3, angle_of(root, knee) + 100, base, OUT, 0.95, dark)
    fur_tuft(cv, knee[0] + 0.2, knee[1] - 0.2, 2.9, angle_of(root, knee) - 110, base, OUT, 0.95, dark)
    wolf_paw(cv, ank, 0.0, near, scale=0.98)


def wolf_tail(cv, dx, dy, sway=0.0, lift=0.0):
    base = (24.5 + dx, 53.0 + dy)
    p1 = (17.5 + dx + sway * 1.0, 49.0 + dy - lift)
    p2 = (11.0 + dx + sway * 2.2, 42.5 + dy - lift * 1.8)
    p3 = (8.6 + dx + sway * 3.0, 37.0 + dy - lift * 2.6)
    # big bushy tail as two overlapping thick capsules
    cv.capsule(base, p1, 4.8, 5.4, WF_D, OUT, 1.35)
    cv.capsule(p1, p2, 5.4, 4.2, WF, OUT, 1.35)
    cv.capsule(p2, p3, 4.2, 2.6, WF, OUT, 1.35)
    # lighter top streaks
    cv.line([lerp_pt(base, p1, 0.2), lerp_pt(p1, p2, 0.6), lerp_pt(p2, p3, 0.7)], WF_L, 1.4)
    cv.line([lerp_pt(p1, p2, 0.3), lerp_pt(p2, p3, 0.5)], WF_LL, 1.0)
    # fur spikes
    for (p, ang, sz) in [(((base[0] + p1[0]) / 2, (base[1] + p1[1]) / 2), 200, 3.6), (p1, 170, 4.2), (p2, 195, 3.2), (p3, 220, 2.6)]:
        fur_tuft(cv, p[0], p[1], sz, ang + sway * 6, WF_D, OUT, 0.95, WF_DD)
        fur_tuft(cv, p[0] + 0.6, p[1] - 0.8, sz * 0.72, ang + 15 + sway * 6, WF, None)


def wolf_head(cv, cx, cy, tilt=0.0, jaw=12.0, eye_glow=1.0, bark=0.0):
    """Wolf head drawn in local coordinates around (cx,cy), facing right."""
    def T(x, y):
        rx, ry = rot(x, y, tilt)
        return (cx + rx, cy + ry)

    # ---- neck ruff behind head ----
    for x, y, sz, a in [(-9.5, 1.0, 5.2, 190), (-9.0, 4.4, 5.0, 165), (-7.6, 7.2, 4.6, 150), (-5.0, -4.8, 4.6, 235),
                        (-8.0, -2.6, 4.2, 210)]:
        p = T(x, y)
        fur_tuft(cv, p[0], p[1], sz, tilt + a, WF_D, OUT, 1.1, WF_DD)
    # big collar/mane blob connecting head to shoulders
    cv.blob(tf([(-10, -4.8), (-5, -6.6), (0, -4.8), (0.8, 4.6), (-4.2, 7.6), (-9.4, 5.0)], cx, cy, tilt), WF, OUT, 1.35)
    cv.blob(tf([(-8.2, 0.0), (-4.0, -2.0), (-1.6, 1.6), (-3.6, 5.4), (-7.2, 4.0)], cx, cy, tilt), WF_L, None)
    cv.line([T(-7.4, 1.8), T(-5.6, 4.4)], WF_D, 1.0)

    # ---- ears ----
    ear_b = tf([(-5.0, -5.0), (-6.2, -12.0), (-0.6, -6.6)], cx, cy, tilt)
    cv.poly(ear_b, WF, OUT, 1.3)
    cv.poly(tf([(-4.3, -6.0), (-5.2, -10.4), (-1.6, -6.8)], cx, cy, tilt), WF_D, None)
    ear_f = tf([(-0.2, -6.4), (2.6, -13.2), (5.2, -5.4)], cx, cy, tilt)
    cv.poly(ear_f, WF_M, OUT, 1.3)
    cv.poly(tf([(0.8, -6.8), (2.5, -11.4), (3.9, -6.2)], cx, cy, tilt), WF_D, None)
    cv.poly(tf([(-4.6, -5.6), (-5.2, -9.0), (-3.4, -6.8)], cx, cy, tilt), WF_L, None)

    # ---- upper skull ----
    skull = [(-7.0, 0.2), (-6.2, -4.2), (-2.4, -6.4), (2.6, -6.4), (6.8, -4.8), (10.0, -1.8), (12.0, 0.2),
             (11.4, 2.2), (6.0, 2.9), (0.2, 3.6), (-4.8, 3.2)]
    cv.blob(tf(skull, cx, cy, tilt), WF, OUT, 1.45)
    # forehead lighter fur
    cv.blob(tf([(-4.8, -5.2), (-1.2, -6.0), (2.6, -5.2), (4.4, -3.4), (1.2, -2.6), (-3.8, -3.2)], cx, cy, tilt), WF_L, None)
    cv.blob(tf([(-5.6, -1.0), (-2.2, -2.4), (1.0, -0.8), (-0.2, 2.2), (-4.4, 2.6)], cx, cy, tilt), WF_M, None)
    # muzzle lighter patch
    cv.blob(tf([(2.2, -0.8), (6.6, -2.6), (11.4, -1.2), (11.6, 0.8), (7.0, 2.2), (2.6, 2.2)], cx, cy, tilt), WF_L, None)
    cv.blob(tf([(5.8, 0.6), (10.6, 0.2), (10.2, 1.8), (6.4, 2.4)], cx, cy, tilt), WF_LL, None)

    # ---- brow & eye ----
    cv.poly(tf([(1.2, -4.2), (6.8, -4.2), (8.8, -2.6), (4.4, -2.2), (1.8, -2.8)], cx, cy, tilt), WF_DD, None)
    e = T(5.4, -2.1)
    if eye_glow > 0:
        cv.glow(e[0], e[1], 4.2, EYE_Y, 70)
    cv.ellipse(e[0], e[1], 2.25, 1.35, EYE_Y, OUT, 0.9, deg=tilt + 10)
    cv.ellipse(e[0] + 0.25, e[1], 0.62, 1.05, OUT, None, deg=tilt + 10)
    cv.circle(e[0] - 0.45, e[1] - 0.4, 0.38, WHITE, None)

    # ---- nose ----
    n = T(11.8, 0.1)
    cv.ellipse(n[0], n[1], 2.05, 1.45, OUT, OUT, 0.8, deg=tilt + 8)
    cv.ellipse(n[0] - 0.45, n[1] - 0.5, 0.7, 0.38, WF_M, None, deg=tilt + 8)
    # snarl wrinkles above nose
    for wx in (8.0, 9.2):
        cv.line([T(wx, -1.8), T(wx + 0.3, -0.4)], WF_D, 0.75)

    # ---- mouth / lower jaw (opens around hinge) ----
    hinge = (1.6, 2.4)
    jr = rot(hinge[0], hinge[1], tilt)
    hx, hy = cx + jr[0], cy + jr[1]
    jang = tilt + jaw
    # mouth interior fills the gap
    inner = [(0.8, 0.4), (8.8, 0.6), (11.2, 2.8), (9.0, 3.2 + jaw * 0.16), (5.0, 3.0 + jaw * 0.1), (1.6, 2.2)]
    cv.poly(tf(inner, hx, hy, jang - jaw + tilt * 0 + 0.0), MOUTH, OUT, 1.0)
    cv.poly(tf([(1.6, 1.4), (8.6, 1.4), (9.6, 2.6), (6.0, 2.2 + jaw * 0.10), (2.4, 2.0)], hx, hy, tilt + jaw * 0.5), TONGUE, None)
    # lower jaw
    jawpts = [(-0.4, 0.0), (5.8, -0.2), (10.0, 1.6), (9.4, 4.6), (5.2, 5.4), (0.8, 3.6)]
    cv.blob(tf(jawpts, hx, hy, jang), WF, OUT, 1.35)
    cv.blob(tf([(2.8, 2.4), (8.2, 2.0), (8.6, 3.8), (5.2, 4.6), (2.4, 3.6)], hx, hy, jang), WF_L, None)
    # lower fangs
    for fx, fh in [(6.6, -2.0), (8.6, -1.6)]:
        p0 = tf([(fx, 1.0)], hx, hy, jang)[0]
        p1 = tf([(fx + 0.9, 1.0)], hx, hy, jang)[0]
        tip = tf([(fx + 0.45, 1.0 + fh)], hx, hy, jang)[0]
        cv.poly([p0, tip, p1], WHITE, OUT, 0.65)
    # top fangs (upper jaw)
    for fx, fy, fl in [(6.2, 2.0, 2.5), (8.2, 2.0, 2.9), (10.0, 1.6, 1.9)]:
        p0 = T(fx - 0.6, fy)
        p1 = T(fx + 0.6, fy)
        tip = T(fx + 0.05, fy + fl)
        cv.poly([p0, p1, tip], WHITE, OUT, 0.65)
    # lip line
    cv.line([T(3.4, 3.0), T(8.2, 2.9), T(10.8, 1.7)], OUT, 1.05)

    # ---- cheek ruff tufts ----
    for x, y, sz, a in [(-6.0, 2.6, 4.0, 175), (-6.4, 5.2, 3.8, 155), (-2.6, 4.8, 3.4, 140)]:
        p = T(x, y)
        fur_tuft(cv, p[0], p[1], sz, tilt + a, WF_L, OUT, 0.95, WF_M)
    # scar on muzzle
    cv.line([T(2.6, -3.6), T(3.8, -1.2)], WF_DD, 0.8)
    # bark / breath lines when roaring
    if bark > 0:
        for bx_, by_, ln in [(13.5, 2.0, 5.0), (13.0, 4.6, 4.2), (12.4, 7.0, 3.4)]:
            p0 = T(bx_, by_)
            p1 = polar(p0, tilt + by_ * 2, ln * bark)
            cv.line([p0, p1], OUT, 1.25)
            cv.line([p0, p1], CYAN_L if bark > 0.7 else WHITE, 0.55)


def draw_wolf(cv, dx, dy, hdx, hdy, head_tilt, jaw, bark, tail_sway, tail_lift,
              paws, splayed=False, far_shine=1.0):
    """paws = dict(fn=(dx,lift,pitch), ff=..., hn=..., hf=...)"""
    # tail
    wolf_tail(cv, dx, dy, tail_sway, tail_lift)

    # far legs first (behind body)
    fh = paws["ff"]
    wolf_leg(cv, (50.0 + dx, 61.0 + dy), (53.5 + fh[0], PAW_Y - fh[1]), near=False, front=True, bend=1,
             splayed=splayed, scale=1.0)
    bh = paws["hf"]
    wolf_leg(cv, (29.5 + dx, 61.5 + dy), (28.5 + bh[0], PAW_Y - bh[1]), near=False, front=False, bend=-1,
             splayed=splayed, scale=1.0)

    # ---------------- big wolf body ----------------
    bx, by = dx, dy
    body = [(21.5 + bx, 55.0 + by), (24.0 + bx, 50.0 + by), (32.0 + bx, 49.0 + by), (42.0 + bx, 50.0 + by),
            (51.0 + bx, 49.5 + by), (57.0 + bx, 53.0 + by), (58.4 + bx, 59.0 + by), (55.0 + bx, 64.0 + by),
            (48.0 + bx, 67.0 + by), (39.0 + bx, 67.8 + by), (30.0 + bx, 66.0 + by), (23.0 + bx, 61.5 + by)]
    cv.blob(body, WF, OUT, 1.5)
    # belly lighter fur
    cv.blob([(25.0 + bx, 60.6 + by), (34.0 + bx, 62.0 + by), (46.0 + bx, 62.0 + by), (55.4 + bx, 60.2 + by),
             (52.6 + bx, 64.6 + by), (46.0 + bx, 66.2 + by), (37.0 + bx, 66.6 + by), (29.5 + bx, 64.6 + by)], WF_L, None)
    cv.blob([(28 + bx, 63.6 + by), (38 + bx, 64.6 + by), (48 + bx, 64.4 + by), (52 + bx, 63.2 + by),
             (47 + bx, 65.4 + by), (37 + bx, 65.8 + by), (31 + bx, 64.8 + by)], WF_LL, None)
    # back darker ridge
    cv.blob([(23.0 + bx, 52.0 + by), (33.0 + bx, 49.8 + by), (44.0 + bx, 50.8 + by), (53.0 + bx, 50.4 + by),
             (50.0 + bx, 53.4 + by), (38.0 + bx, 53.4 + by), (26.0 + bx, 55.0 + by)], WF_D, None)
    # haunch fur shading
    cv.blob([(22.5 + bx, 55.0 + by), (28.0 + bx, 52.4 + by), (34.0 + bx, 56.4 + by), (32.0 + bx, 63.0 + by),
             (25.0 + bx, 61.4 + by)], WF_D, None)
    # shoulder shade
    cv.blob([(47.0 + bx, 52.0 + by), (55.4 + bx, 53.4 + by), (56.6 + bx, 60.0 + by), (51.0 + bx, 62.2 + by),
             (46.4 + bx, 58.0 + by)], WF_D, None)
    # body fur tufts on chest / rump
    for x, y, sz, a in [(56.4, 58.6, 4.2, 15), (55.6, 62.6, 4.0, 40), (22.0, 57.0, 3.6, 185), (47.0, 66.6, 3.2, 90)]:
        fur_tuft(cv, x + bx, y + by, sz, a, WF, OUT, 1.0, WF_D)

    # saddle blanket + girth strap
    blanket = [(29.5 + bx, 49.8 + by), (46.5 + bx, 50.2 + by), (47.4 + bx, 58.0 + by), (44.0 + bx, 61.2 + by),
               (38.0 + bx, 59.8 + by), (31.8 + bx, 58.4 + by), (28.8 + bx, 54.0 + by)]
    cv.poly(blanket, ICE_D, OUT, 1.25)
    cv.poly([(31.0 + bx, 51.2 + by), (45.0 + bx, 51.6 + by), (45.6 + bx, 57.2 + by), (43.0 + bx, 59.2 + by),
             (38.0 + bx, 58.0 + by), (32.8 + bx, 57.0 + by), (30.2 + bx, 53.4 + by)], ICE, None)
    # gold edging
    cv.line([(30.2 + bx, 50.6 + by), (46.0 + bx, 51.0 + by), (46.6 + bx, 57.6 + by), (43.8 + bx, 60.4 + by)], GOLD, 1.35)
    cv.line([(31.0 + bx, 51.4 + by), (45.2 + bx, 51.8 + by)], GOLD_L, 0.65)
    # diamond rune on blanket
    d = (39.0 + bx, 55.6 + by)
    cv.poly([(d[0], d[1] - 2.6), (d[0] + 2.3, d[1]), (d[0], d[1] + 2.6), (d[0] - 2.3, d[1])], GOLD, OUT, 0.8)
    cv.poly([(d[0], d[1] - 1.2), (d[0] + 1.0, d[1]), (d[0], d[1] + 1.2), (d[0] - 1.0, d[1])], CYAN_L, None)
    # girth strap
    cv.capsule((45.6 + bx, 51.0 + by), (45.2 + bx, 66.0 + by), 1.45, 1.4, LEATHER, OUT, 1.0)
    cv.line([(45.2 + bx, 53.0 + by), (44.9 + bx, 64.4 + by)], LEATHER_L, 0.55)
    cv.circle(45.4 + bx, 60.0 + by, 1.6, GOLD, OUT, 0.8)

    # near legs (in front of body side)
    fn = paws["fn"]
    wolf_leg(cv, (55.0 + dx, 61.0 + dy), (57.0 + fn[0], PAW_Y - fn[1]), near=True, front=True, bend=1,
             splayed=splayed, scale=1.0)
    hn = paws["hn"]
    wolf_leg(cv, (32.5 + dx, 61.5 + dy), (31.0 + hn[0], PAW_Y - hn[1]), near=True, front=False, bend=-1,
             splayed=splayed, scale=1.0)

    # neck connecting body to head
    neck = [(49.0 + dx, 51.4 + dy), (55.0 + dx, 46.6 + dy), (61.5 + dx + hdx * 0.4, 44.0 + dy * 0.7 + hdy), (63.0 + dx + hdx * 0.5, 50.0 + dy * 0.8 + hdy),
            (58.0 + dx + hdx * 0.3, 55.5 + dy * 0.9 + hdy * 0.5), (51.0 + dx, 57.4 + dy)]
    cv.blob(neck, WF, OUT, 1.45)
    cv.blob([(52.0 + dx, 52.4 + dy), (56.4 + dx, 48.8 + dy), (60.0 + dx + hdx * 0.4, 48.2 + dy * 0.8 + hdy), (58.4 + dx, 53.0 + dy), (54.0 + dx, 55.2 + dy)], WF_L, None)
    # big neck ruff tufts
    for x, y, sz, a in [(48.8, 52.0, 5.0, 190), (50.0, 56.0, 4.8, 160), (53.6, 47.4, 4.6, 220), (56.0, 45.0, 4.0, 245)]:
        fur_tuft(cv, x + dx, y + dy, sz, a, WF_D, OUT, 1.05, WF_DD)
    cv.line([(51.5 + dx, 53.0 + dy), (56.4 + dx, 50.2 + dy)], WF_D, 1.0)

    # collar
    col_c = (59.3 + dx + hdx * 0.4, 48.0 + dy * 0.78 + hdy)
    cv.line([(55.2 + dx + hdx * 0.2, 44.8 + dy * 0.85 + hdy), (58.8 + dx + hdx * 0.4, 48.8 + dy * 0.8 + hdy),
             (56.4 + dx + hdx * 0.2, 54.2 + dy * 0.85 + hdy)], OUT, 3.0)
    cv.line([(55.2 + dx + hdx * 0.2, 44.8 + dy * 0.85 + hdy), (58.8 + dx + hdx * 0.4, 48.8 + dy * 0.8 + hdy),
             (56.4 + dx + hdx * 0.2, 54.2 + dy * 0.85 + hdy)], GOLD, 1.7)
    cv.circle(col_c[0], col_c[1], 2.25, GOLD, OUT, 0.95)
    cv.circle(col_c[0], col_c[1], 1.0, CYAN, OUT, 0.5)

    # head
    hc = (64.8 + dx + hdx, 47.4 + dy * 0.85 + hdy)
    wolf_head(cv, hc[0], hc[1], tilt=head_tilt, jaw=jaw, eye_glow=1.0, bark=bark)
    return hc


# ---------------------------------------------------------------------------
# Rider parts
# ---------------------------------------------------------------------------
def rider_boot(cv, ankle, pitch, near=True, scale=0.9):
    s = scale
    base, light, dark, trim, triml = (ICE_D, ICE, NAVY, GOLD, GOLD_L) if near else (NAVY_L, ICE_D, NAVY, GOLD_D, GOLD)
    pts = [(-2.7, -2.8), (2.1, -3.0), (2.9, -1.3), (4.7, -0.5), (6.2, 0.6), (6.4, 2.1),
           (5.3, 2.8), (-2.8, 2.8), (-3.5, 1.5), (-3.3, -1.2)]
    cv.poly(tf(pts, ankle[0], ankle[1], pitch, s, s), base, OUT, 1.2)
    cv.poly(tf([(-2.2, -2.1), (1.6, -2.2), (2.2, -1.0), (0.6, 0.0), (-2.4, -0.2)], ankle[0], ankle[1], pitch, s, s), light, None)
    cv.poly(tf([(3.5, -0.7), (6.1, 0.4), (6.3, 1.9), (4.0, 2.0)], ankle[0], ankle[1], pitch, s, s), trim, OUT, 0.9)
    cuff = tf([(-2.0, -3.0)], ankle[0], ankle[1], pitch, s, s)[0]
    cv.ellipse(cuff[0], cuff[1], 3.2 * s, 1.7 * s, FUR if near else FUR_D, OUT, 0.9, deg=pitch)


def rider_leg(cv, hip, ankle, near=True, pitch=-8.0, bend=-1):
    base, light, dark, trim = (ICE_D, ICE, NAVY, GOLD) if near else (NAVY_L, ICE_D, NAVY, GOLD_D)
    knee, ank = ik(hip, ankle, 6.2, 6.4, bend)
    cv.capsule(hip, knee, 3.35, 2.8, base, OUT, 1.25)
    cv.line([lerp_pt(hip, knee, 0.2), lerp_pt(hip, knee, 0.75)], light, 0.85)
    cv.capsule(knee, ank, 2.65, 2.45, base, OUT, 1.2)
    cv.ellipse(knee[0], knee[1], 3.05, 2.8, trim, OUT, 1.05, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.1, knee[1] - 0.1, 2.0, 1.8, base, OUT, 0.75, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.5, knee[1] - 0.6, 0.95, 0.6, light, None)
    rider_boot(cv, ank, pitch, near, scale=0.9)


def rider_arm(cv, sh, hand, near=True, bend=1, l1=6.0, l2=6.0, glove_r=2.7, fist=True):
    base, light, dark, trim, triml, gl, gl_l, gl_d = (ICE, ICE_L, ICE_D, GOLD, GOLD_L, ICE_D, ICE, NAVY) if near else \
        (ICE_D, ICE, ICE_DD, GOLD_D, GOLD, NAVY_L, ICE_D, NAVY)
    el, hd = ik(sh, hand, l1, l2, bend)
    cv.capsule(sh, el, 3.1, 2.7, base, OUT, 1.25)
    cv.line([lerp_pt(sh, el, 0.25), lerp_pt(sh, el, 0.8)], light, 0.85)
    cv.capsule(el, hd, 2.7, 2.85, base, OUT, 1.25)
    cv.line([lerp_pt(el, hd, 0.25), lerp_pt(el, hd, 0.65)], light, 0.8)
    w1, w2 = lerp_pt(el, hd, 0.58), lerp_pt(el, hd, 0.95)
    cv.capsule(w1, w2, 2.95, 2.9, trim, OUT, 1.0)
    cv.line([lerp_pt(w1, w2, 0.25), lerp_pt(w1, w2, 0.65)], triml, 0.75)
    cv.circle(el[0], el[1], 2.55, trim if near else dark, OUT, 0.95)
    cv.circle(el[0] - 0.1, el[1] - 0.1, 1.45, base, OUT, 0.7)
    if fist:
        cv.circle(hd[0], hd[1], glove_r, gl, OUT, 1.15)
        cv.ellipse(hd[0] - 0.4, hd[1] - 0.6, glove_r * 0.52, glove_r * 0.34, gl_l, None, deg=-25)
        for k in (-0.7, 0.15, 1.0):
            cv.line([(hd[0] + k, hd[1] + 0.5), (hd[0] + k + 0.25, hd[1] + 1.6)], gl_d, 0.5)
    return el, hd


def rider_head(cv, hx, hy, tilt=0.0, mouth_open=0.0):
    def T(x, y):
        rx, ry = rot(x, y, tilt)
        return (hx + rx, hy + ry)

    # ---- horns (behind helmet dome) ----
    # back/left horn
    cv.capsule(T(-5.0, -5.2), T(-8.6, -9.0), 2.5, 2.1, HORN_D, OUT, 1.2)
    cv.capsule(T(-8.6, -9.0), T(-9.6, -13.2), 2.1, 1.0, HORN, OUT, 1.15)
    cv.line([T(-6.2, -6.4), T(-8.8, -9.6), T(-9.4, -12.2)], HORN_L, 0.7)
    # front/right horn
    cv.capsule(T(4.6, -5.4), T(8.4, -8.6), 2.6, 2.2, HORN_D, OUT, 1.2)
    cv.capsule(T(8.4, -8.6), T(9.4, -13.0), 2.2, 1.0, HORN, OUT, 1.15)
    cv.line([T(5.8, -6.4), T(8.4, -9.2), T(9.2, -12.0)], HORN_L, 0.75)
    # gold horn bases
    cv.circle(*T(-5.0, -5.2), 2.55, GOLD, OUT, 0.95)
    cv.circle(*T(4.8, -5.3), 2.6, GOLD, OUT, 0.95)

    # ---- helmet dome ----
    dome = [(-7.6, -2.6), (-7.0, -6.6), (-3.0, -9.2), (2.4, -9.2), (6.4, -7.0), (8.0, -3.2), (6.0, -3.6),
            (1.0, -4.6), (-4.0, -4.0)]
    cv.blob(tf(dome, hx, hy, tilt), ICE, OUT, 1.35)
    cv.blob(tf([(-5.8, -5.8), (-2.6, -8.0), (1.4, -8.0), (3.8, -6.8), (1.0, -6.0), (-3.2, -5.6)], hx, hy, tilt), ICE_L, None)
    cv.blob(tf([(2.2, -8.0), (5.6, -6.8), (7.0, -4.0), (4.2, -4.6)], hx, hy, tilt), ICE_D, None)
    # gold brow rim
    rim = [(-7.4, -3.0), (-3.6, -4.4), (1.2, -4.8), (6.4, -3.6), (7.8, -2.2), (3.0, -2.8), (-2.4, -2.6), (-6.6, -1.6)]
    cv.poly(tf(rim, hx, hy, tilt), GOLD, OUT, 1.05)
    cv.line([T(-5.6, -3.2), T(-1.4, -3.9), T(3.2, -3.6)], GOLD_L, 0.7)
    # nose guard
    cv.capsule(T(5.6, -3.4), T(7.2, 1.8), 1.25, 0.9, GOLD, OUT, 0.9)
    cv.line([T(5.8, -2.6), T(6.9, 1.0)], GOLD_L, 0.5)
    # cheek guards
    cv.poly(tf([(-7.2, -1.8), (-4.6, -1.8), (-4.8, 3.0), (-6.8, 2.0)], hx, hy, tilt), ICE_D, OUT, 1.0)
    cv.poly(tf([(5.8, -2.0), (7.8, -1.6), (7.2, 2.2), (5.8, 1.4)], hx, hy, tilt), ICE_D, OUT, 0.95)

    # ---- face ----
    face = [(-4.2, -2.0), (0.0, -2.8), (4.8, -2.2), (7.0, 0.6), (7.0, 3.2), (4.6, 5.2), (0.4, 5.8), (-3.8, 4.2), (-5.0, 1.0)]
    cv.blob(tf(face, hx, hy, tilt), SKIN, OUT, 1.25)
    cv.blob(tf([(-3.6, 1.2), (-0.8, 0.4), (1.6, 2.2), (0.2, 4.6), (-3.2, 4.0), (-4.4, 2.0)], hx, hy, tilt), SKIN_D, None)
    # eyes
    for ex in (1.4, 5.0):
        e = T(ex, -0.4)
        cv.ellipse(e[0], e[1], 1.45, 1.15, WHITE, OUT, 0.8, deg=tilt)
        cv.circle(e[0] + 0.4, e[1], 0.8, INK, None)
        cv.circle(e[0] + 0.15, e[1] - 0.35, 0.35, CYAN_L, None)
    # angry brows
    cv.line([T(-0.2, -1.9), T(2.4, -1.3)], R_HAIR_D, 0.95)
    cv.line([T(4.0, -1.3), T(6.4, -1.8)], R_HAIR_D, 0.95)
    # nose
    n = T(5.4, 1.2)
    cv.ellipse(n[0], n[1], 1.9, 1.6, SKIN_L, OUT, 1.0, deg=tilt + 8)

    # ---- beard ----
    beard = [(-3.0, 3.2), (0.4, 4.4), (4.6, 4.6), (7.2, 4.0), (8.2, 6.6), (6.8, 10.4), (4.4, 13.4), (1.8, 12.4),
             (0.2, 9.6), (-2.2, 7.4), (-3.8, 5.2)]
    cv.blob(tf(beard, hx, hy, tilt), R_HAIR, OUT, 1.3)
    cv.blob(tf([(0.8, 6.0), (4.4, 5.8), (6.6, 6.8), (4.8, 9.8), (3.4, 10.8), (2.0, 8.6)], hx, hy, tilt), R_HAIR_L, None)
    cv.line([T(4.6, 7.2), T(4.2, 11.0)], R_HAIR_D, 0.8)
    cv.line([T(1.8, 8.4), T(2.8, 11.2)], R_HAIR_D, 0.75)
    # braid rings
    for cxy, r in [((5.4, 10.2), 1.4), ((2.8, 11.2), 1.25)]:
        cc = T(*cxy)
        cv.circle(cc[0], cc[1], r, GOLD, OUT, 0.8)
        cv.circle(cc[0] - 0.25, cc[1] - 0.25, r * 0.4, GOLD_L, None)

    # mouth
    if mouth_open > 0.25:
        m = [(2.2, 3.5), (4.4, 3.2), (6.6, 3.5), (6.4, 5.0), (4.4, 5.5), (2.6, 4.8)]
        cv.poly(tf(m, hx, hy, tilt), MOUTH, OUT, 0.9)
        cv.poly(tf([(2.8, 3.7), (6.2, 3.7), (6.0, 4.4), (3.0, 4.4)], hx, hy, tilt), WHITE, None)
    else:
        cv.line([T(2.6, 3.9), T(4.4, 3.8), T(6.2, 4.1)], OUT, 0.9)
    # moustache
    mst = [(7.2, 2.9), (5.2, 2.8), (2.4, 3.8), (0.8, 5.6), (2.4, 5.0), (4.6, 4.0), (7.0, 3.9)]
    cv.poly(tf(mst, hx, hy, tilt), R_HAIR_L, OUT, 0.95)
    cv.line([T(6.6, 3.2), T(3.8, 3.6), T(2.0, 4.8)], R_HAIR_L, 0.55)
    # lower lip tuft
    cv.blob(tf([(2.4, 5.2), (4.6, 5.6), (6.0, 6.8), (4.4, 7.2), (2.8, 6.4)], hx, hy, tilt), R_HAIR_D, OUT, 0.8)
    # top of hair under rim (small fringe)
    cv.poly(tf([(-4.6, -2.4), (-2.8, -2.8), (-3.2, 0.2), (-4.8, 0.2)], hx, hy, tilt), R_HAIR, None)


def draw_rider(cv, rp, collar_pt):
    """rp: pelvis-local keys: pelvis=(x,y), lean, head_tilt, head_nod, hand, axe_ang, far_hand, mouth_open,
       cape_sway, tab_sway, axe_glow, show_axe, splayed? """
    px, py = rp["pelvis"]
    lean = rp.get("lean", 0.0)
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # ---- legs over the wolf flank ----
    # far leg
    rf_ank = (rp.get("far_foot", (41.2, 57.0))[0], rp.get("far_foot", (41.2, 57.0))[1])
    rider_leg(cv, T(-1.6, 0.6), rf_ank, near=False, pitch=-10.0, bend=-1)
    # near leg
    rn_ank = (rp.get("near_foot", (46.8, 56.6))[0], rp.get("near_foot", (46.8, 56.6))[1])
    rider_leg(cv, T(1.8, 0.4), rn_ank, near=True, pitch=-8.0, bend=-1)
    # stirrup strap
    cv.line([(px + 4.8, py + 4.0), rn_ank], LEATHER, 1.4)
    cv.line([(px + 4.8, py + 4.0), rn_ank], LEATHER_L, 0.5)

    # ---- fur cloak trailing off the back ----
    sw = rp.get("cape_sway", 0.0)
    for (x0, y0), (x1, y1), r in [((-4.6, -9.4), (-10.4 + sw, -4.2), 4.2), ((-6.0, -5.8), (-12.4 + sw * 1.4, -0.4), 4.0),
                                   ((-5.4, -1.8), (-11.0 + sw * 1.6, 4.2), 3.6)]:
        a, b = T(x0, y0), (px + x1, py + y1)
        cv.capsule(a, b, r, r * 0.55, FUR, OUT, 1.2)
        cv.line([lerp_pt(a, b, 0.2), lerp_pt(a, b, 0.8)], FUR_L, 1.0)
    # back wolf-head pelt hint
    pb = T(-5.6, -9.8)
    cv.blob(tf([(-3.0, -2.4), (1.2, -3.4), (3.6, -0.4), (2.4, 3.6), (-1.6, 4.8), (-4.2, 1.6)], pb[0], pb[1], lean), FUR_L, OUT, 1.15)
    cv.poly(tf([(-3.4, -1.6), (-5.4, -5.2), (-1.4, -2.6)], pb[0], pb[1], lean), FUR_L, OUT, 0.95)
    cv.poly(tf([(0.6, -2.4), (2.6, -5.8), (3.4, -1.8)], pb[0], pb[1], lean), FUR_L, OUT, 0.95)
    cv.ellipse(*tf([(1.6, 0.4)], pb[0], pb[1], lean)[0], 0.9, 0.7, CYAN_L, OUT, 0.5)

    # ---- torso ----
    torso = [T(-6.0, -10.6), T(-1.0, -12.4), T(4.8, -11.2), T(7.2, -7.0), T(6.4, -1.0), T(2.4, 1.6),
             T(-3.6, 1.2), T(-6.6, -2.0), T(-7.2, -7.0)]
    cv.blob(torso, ICE, OUT, 1.4)
    cv.blob([T(-5.6, -2.4), T(0.6, -1.0), T(6.4, -2.0), T(6.0, 0.8), T(2.0, 1.2), T(-3.4, 0.8)], ICE_D, None)
    cv.blob([T(-5.2, -9.8), T(-1.2, -11.4), T(2.2, -10.4), T(0.6, -8.2), T(-3.4, -7.2), T(-5.8, -6.0)], ICE_L, None)
    # gold collar & centre trim
    coll = [T(-5.0, -11.6), T(-0.4, -13.4), T(5.0, -11.8), T(4.2, -9.8), T(-0.6, -11.0), T(-4.4, -9.6)]
    cv.poly(coll, GOLD, OUT, 1.05)
    cv.line([T(-4.0, -10.9), T(-0.6, -12.2), T(3.8, -11.0)], GOLD_L, 0.65)
    cv.line([T(1.6, -10.0), T(2.4, -5.6), T(1.8, -1.6)], GOLD_D, 1.4)
    cv.line([T(1.9, -9.8), T(2.6, -5.6)], GOLD, 0.9)
    # chest medallion
    m = T(3.9, -5.6)
    cv.circle(m[0], m[1], 2.1, GOLD, OUT, 0.9)
    cv.circle(m[0], m[1], 1.25, NAVY, OUT, 0.6)
    cv.poly(tf([(-0.7, 0.5), (-0.2, -0.8), (0.2, -0.1), (0.8, -0.8), (0.7, 0.5), (0.0, 0.9)], m[0], m[1], lean), CYAN_L, None)
    # belt
    belt = [T(-5.8, -1.8), T(0.2, -2.2), T(6.2, -1.6), T(6.0, 1.2), T(0.0, 1.8), T(-6.2, 1.0)]
    cv.poly(belt, GOLD_D, OUT, 1.05)
    cv.poly([T(-5.2, -1.4), T(0.2, -1.8), T(5.6, -1.2), T(5.4, 0.5), T(0.0, 0.9), T(-5.6, 0.4)], GOLD, None)
    b = T(2.0, 0.0)
    cv.circle(b[0], b[1], 2.0, GOLD_L, OUT, 0.95)
    cv.circle(b[0], b[1], 1.15, NAVY, OUT, 0.6)
    # tabard front blue cloth
    sw2 = rp.get("tab_sway", 0.0)
    tab = [T(-2.6, 1.4), T(3.6, 1.4), T(4.4 + sw2 * 0.4, 7.4), T(2.4 + sw2, 9.6), T(0.4 + sw2, 7.6), T(-1.8 + sw2, 10.2), T(-3.4 + sw2 * 0.4, 7.0)]
    cv.poly(tab, ICE_D, OUT, 1.15)
    cv.line([T(0.2 + sw2 * 0.4, 3.0), T(0.4 + sw2 * 0.7, 7.8), T(2.2 + sw2, 7.6)], GOLD, 0.95)

    # ---- head ----
    hc = T(2.2, -19.8)
    hc = (hc[0] + rp.get("head_dx", 0.0), hc[1] + rp.get("head_nod", 0.0))
    # neck fur ruff
    nf = T(0.8, -12.6)
    for x, y, sz, a in [(-4.4, 0.2, 3.6, 170), (-2.0, 2.0, 3.8, 150), (2.8, 1.6, 3.6, 30), (4.8, -0.6, 3.2, 10)]:
        q = tf([(x, y)], nf[0], nf[1], lean)[0]
        fur_tuft(cv, q[0], q[1], sz, lean + a, FUR, OUT, 0.95, FUR_D)
    rider_head(cv, hc[0], hc[1], tilt=rp.get("head_tilt", 0.0) + lean * 0.5, mouth_open=rp.get("mouth_open", 0.0))

    # ---- far arm (reins) ----
    far_sh = T(-2.4, -8.6)
    fh = rp["far_hand"]
    # reins from far hand to collar
    for off in (-1.2, 1.2):
        mid = lerp_pt(fh, collar_pt, 0.5)
        mid = (mid[0], mid[1] + 2.4 + off)
        cv.line([fh, mid, collar_pt], OUT, 2.0)
        cv.line([fh, mid, collar_pt], LEATHER_L, 0.9)
    rider_arm(cv, far_sh, fh, near=False, bend=rp.get("far_bend", 1), l1=7.4, l2=7.2)

    # ---- axe ----
    hand = rp["hand"]
    if rp.get("show_axe", True):
        draw_axe(cv, hand, rp["axe_ang"], length=21.0, head=7.0, scale=1.0, glow=rp.get("axe_glow", 0.7), double=True)

    # ---- near arm ----
    near_sh = T(4.8, -9.2)
    rider_arm(cv, near_sh, hand, near=True, bend=rp.get("near_bend", 1), l1=6.1, l2=6.1)
    # pauldron
    pauldron(cv, near_sh[0] + 0.2, near_sh[1] - 0.3, 5.15, 4.75, deg=lean + rp.get("pauldron_deg", -10.0),
             base=ICE, light=ICE_L, dark=ICE_D, spike=False)


# ---------------------------------------------------------------------------
# Whole unit
# ---------------------------------------------------------------------------
def draw_thunderwolf(cv: Canvas, pose: dict):
    fit_s = pose.get("fit_scale", FIT_SCALE)
    fit_ox = pose.get("fit_ox", 0.0)
    fit_oy = pose.get("fit_oy", 0.0)
    cv.set_base_transform(W / 2.0 + fit_ox, H - 1.0 + fit_oy, 0.0, W / 2.0, H - 1.0, fit_s)
    bx = pose.get("bx", 0.0)
    dy = pose.get("body_dy", 0.0)
    bob = pose.get("bob", 0.0)
    dy_all = dy + bob
    hdx = pose.get("head_dx", 0.0)
    hdy = pose.get("head_dy", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    jaw = pose.get("jaw", 14.0)
    bark = pose.get("bark", 0.0)
    tail_sway = pose.get("tail_sway", 0.0)
    tail_lift = pose.get("tail_lift", 0.0)
    splayed = pose.get("splayed", False)

    paw_defaults = {
        "fn": (0.0, 0.0, 0.0), "ff": (0.0, 0.0, 0.0),
        "hn": (0.0, 0.0, 0.0), "hf": (0.0, 0.0, 0.0),
    }
    paws = dict(paw_defaults)
    paws.update(pose.get("paws", {}))

    # slash trails behind everything
    if pose.get("slash"):
        for sl in pose["slash"]:
            slash_arc(cv, sl["cx"], sl["cy"], sl["rx"], sl["ry"], sl["a0"], sl["a1"],
                      width=sl.get("w", 4.2), deg=sl.get("deg", 0.0),
                      color=sl.get("color", CYAN_L), core=sl.get("core", WHITE))

    # whole-unit root shift bx: wolf body/head/rider shift, planted paws stay near ground center
    dx = bx
    # During fall/death the whole unit shifts vertically via dy + bob (legs absorb it)
    hc = draw_wolf(cv, dx, dy_all, hdx, hdy, head_tilt, jaw, bark, tail_sway, tail_lift, paws, splayed=splayed)

    # rider
    rp = pose.get("rider", {})
    pelvis = (38.4 + bx + rp.get("dx", 0.0), 46.4 + dy_all + rp.get("dy", 0.0))
    rpd = dict(rp)
    rpd["pelvis"] = pelvis
    # default feet follow pelvis; explicit pose can override
    rpd.setdefault("near_foot", (46.8 + bx + rp.get("dx", 0.0), 56.8 + dy_all + rp.get("foot_dy", 0.0)))
    rpd.setdefault("far_foot", (41.0 + bx + rp.get("dx", 0.0), 57.2 + dy_all + rp.get("foot_dy", 0.0)))
    if "hand" not in rpd:
        rpd["hand"] = (50.2 + bx, 35.4 + dy_all)
    if "axe_ang" not in rpd:
        rpd["axe_ang"] = -48.0
    if "far_hand" not in rpd:
        rpd["far_hand"] = (51.6 + bx, 42.2 + dy_all)
    collar_pt = (59.4 + bx + hdx * 0.4, 48.0 + dy_all * 0.8 + hdy)
    draw_rider(cv, rpd, collar_pt)

    # dropped axe etc.
    if pose.get("dropped_axe"):
        da = pose["dropped_axe"]
        draw_axe(cv, da["hand"], da["ang"], length=da.get("len", 18.0), head=da.get("head", 6.6), scale=0.9, glow=0.15, double=True)

    if pose.get("screen_fx"):
        for fx in pose["screen_fx"]:
            kind = fx[0]
            if kind == "spark":
                _, x, y, r, col, deg = fx
                spark(cv, x, y, r, col, WHITE, deg=deg)
            elif kind == "hit":
                _, x, y, r = fx
                cv.glow(x, y, r * 1.9, FIRE_L, 85)
                pts = [polar((x, y), k * 36 + 8, r if k % 2 == 0 else r * 0.42) for k in range(10)]
                cv.poly(pts, FIRE_L, OUT, 0.9)
                cv.poly([polar((x, y), k * 36 + 8, r * (0.62 if k % 2 == 0 else 0.22)) for k in range(10)], WHITE, None)
            elif kind == "puff":
                _, x, y, r, col = fx
                puff(cv, x, y, r, col, OUT, 0.8)
            elif kind == "wisp":
                _, pts, col, width, alpha = fx
                cv.glow_line(pts, col, width * 2.2, alpha)
                cv.polyline_outlined(pts, col, width, OUT, 0.55)
                cv.line(pts, CYAN_L, max(0.45, width * 0.35))


# ---------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------
def idle_poses():
    poses = []
    bob = [0.0, -0.45, -0.9, -0.35]
    for i in range(4):
        poses.append(dict(
            bob=bob[i],
            head_dy=[0.0, -0.3, -0.5, -0.2][i], head_tilt=[0.0, -2.0, -3.2, -1.2][i],
            jaw=[14.0, 18.0, 22.0, 16.0][i],
            tail_sway=[0.0, 0.8, 1.4, 0.5][i], tail_lift=[0.0, 0.4, 0.8, 0.2][i],
            paws={"fn": (0, 0, 0), "ff": (0, 0, 0), "hn": (0, 0, 0), "hf": (0, 0, 0)},
            rider=dict(
                lean=[2.0, 1.2, 0.6, 1.6][i],
                head_tilt=[0.0, -1.5, -2.5, -1.0][i], head_nod=[0.0, 0.3, 0.0, 0.25][i],
                hand=(50.2, 35.4 + bob[i] * 0.8 + [0, -0.5, -1.0, -0.3][i]), axe_ang=-48.0 + [0, 1.5, 3.0, 1.0][i],
                far_hand=(51.6, 42.2 + bob[i] * 0.8), mouth_open=[0.0, 0.0, 0.2, 0.0][i],
                cape_sway=[0.0, 0.5, 1.0, 0.3][i], tab_sway=[0.0, 0.5, 0.9, 0.3][i], axe_glow=[0.7, 0.8, 0.95, 0.75][i],
            ),
        ))
    return poses


def walk_poses():
    # 6-frame trot: diagonal pairs (front-near + hind-far) vs (front-far + hind-near)
    a_dx = [6.0, 3.0, -2.0, -6.0, -2.6, 2.8]
    a_lift = [0.0, 0.0, 0.0, 0.0, 3.8, 4.2]
    b_dx = [-6.0, -2.6, 2.8, 6.0, 3.0, -2.0]
    b_lift = [0.0, 3.8, 4.2, 0.0, 0.0, 0.0]
    bob = [0.5, -1.0, -0.7, 0.5, -1.0, -0.7]
    poses = []
    for i in range(6):
        s = math.sin((i + 0.6) / 6 * math.tau)  # rider swing
        c = math.cos((i + 0.6) / 6 * math.tau)
        poses.append(dict(
            bob=bob[i],
            head_dx=[0.8, 0.2, -0.4, -0.8, -0.2, 0.4][i] * 1.0,
            head_dy=[-0.3, -0.7, 0.1, -0.3, -0.7, 0.1][i],
            head_tilt=[-2.0, -4.5, -2.0, 0.5, -1.5, -1.0][i],
            jaw=[14.0, 16.0, 19.0, 14.0, 16.0, 19.0][i],
            tail_sway=[1.2, 0.6, -0.6, -1.2, -0.6, 0.6][i], tail_lift=[0.8, 0.4, 0.0, 0.8, 0.4, 0.0][i],
            paws={
                "fn": (a_dx[i], a_lift[i], 0.0),
                "hf": (a_dx[i] * 0.9, a_lift[i] * 0.9, 0.0),
                "ff": (b_dx[i], b_lift[i], 0.0),
                "hn": (b_dx[i] * 0.9, b_lift[i] * 0.9, 0.0),
            },
            rider=dict(
                lean=[5.5, 6.5, 4.5, 5.5, 6.5, 4.5][i],
                head_tilt=[-2.0, -1.0, -2.5, -2.0, -1.0, -2.5][i], head_nod=[0.3, 0.7, 0.0, 0.3, 0.7, 0.0][i],
                hand=(50.0 - 0.8 * s, 35.6 + 1.3 * s + bob[i] * 0.6), axe_ang=-48.0 + 7.0 * c,
                far_hand=(51.8, 42.2 + bob[i] * 0.6 + 0.5 * s),
                cape_sway=[1.8, 1.0, 0.0, -1.8, -1.0, 0.0][i], tab_sway=[1.6, 0.9, 0.0, -1.6, -0.9, 0.0][i],
                mouth_open=0.0, axe_glow=0.7,
            ),
        ))
    return poses


def attack_poses():
    poses = []
    # f0: wind up - wolf crouches and coils, rider hauls axe back overhead
    poses.append(dict(
        bx=-1.6, bob=1.0, body_dy=0.4,
        head_dx=-1.0, head_dy=1.2, head_tilt=8.0, jaw=20.0,
        tail_sway=-1.2, tail_lift=1.8,
        paws={"fn": (3.0, 0.0, 0.0), "ff": (-2.5, 0.0, 0.0), "hn": (-3.0, 0.0, 0.0), "hf": (2.0, 0.0, 0.0)},
        rider=dict(
            lean=-9.0, head_tilt=5.0, head_nod=-0.4, hand=(41.5, 29.0), axe_ang=-126.0,
            far_hand=(49.6, 39.8), mouth_open=0.4, cape_sway=-1.6, tab_sway=-1.0, near_bend=1,
        ),
        slash=[dict(cx=42.0, cy=36.0, rx=27.0, ry=26.0, a0=-168, a1=-130, w=2.8, color=CYAN, core=CYAN_L)],
    ))
    # f1: rider swings overhead, wolf lunges forward, jaws gape
    poses.append(dict(
        bx=1.8, bob=-0.8, body_dy=-0.2,
        head_dx=1.2, head_dy=-1.0, head_tilt=-6.0, jaw=28.0,
        tail_sway=1.8, tail_lift=2.4,
        paws={"fn": (7.0, 2.4, 0.0), "ff": (3.5, 0.0, 0.0), "hn": (-3.0, 0.0, 0.0), "hf": (-3.5, 0.0, 0.0)},
        rider=dict(
            lean=9.0, head_tilt=-4.0, head_nod=0.4, hand=(51.0, 26.4), axe_ang=-32.0,
            far_hand=(53.0, 40.4), mouth_open=1.0, cape_sway=2.0, tab_sway=1.6, near_bend=1,
        ),
        slash=[dict(cx=44.0, cy=37.0, rx=28.0, ry=27.0, a0=-128, a1=-52, w=4.4, color=CYAN_L, core=WHITE)],
    ))
    # f2: axe cleaves down, wolf at full stretch, big slash arc
    poses.append(dict(
        bx=1.4, bob=1.2, body_dy=0.5, fit_ox=-0.6,
        head_dx=0.3, head_dy=1.2, head_tilt=4.0, jaw=30.0, bark=0.0,
        tail_sway=2.6, tail_lift=1.2,
        paws={"fn": (7.5, 0.0, 0.0), "ff": (5.0, 0.0, -6.0), "hn": (-7.2, 0.0, 8.0), "hf": (-8.4, 0.0, 8.0)},
        rider=dict(
            lean=19.0, head_tilt=-5.0, head_nod=1.0, hand=(58.2, 41.0), axe_ang=50.0,
            far_hand=(55.0, 40.8), mouth_open=1.0, cape_sway=2.8, tab_sway=2.2, near_bend=1,
        ),
        slash=[dict(cx=43.0, cy=38.0, rx=27.5, ry=28.0, a0=-92, a1=38, w=5.2, color=CYAN_L, core=WHITE)],
        screen_fx=[("spark", 76.0, 65.5, 3.0, CYAN_L, 12), ("spark", 70.0, 72.0, 2.0, CYAN_L, 25),
                   ("spark", 77.0, 55.0, 2.0, CYAN, 15), ("spark", 65.5, 73.5, 1.6, WHITE, 30)],
    ))
    # f3: follow-through, wolf settles, rider recovers
    poses.append(dict(
        bx=1.0, bob=0.5, body_dy=0.2,
        head_dx=0.4, head_dy=0.4, head_tilt=0.0, jaw=18.0,
        tail_sway=0.8, tail_lift=0.6,
        paws={"fn": (2.6, 0.0, 0.0), "ff": (3.2, 0.0, 0.0), "hn": (-2.6, 0.0, 0.0), "hf": (-3.2, 0.0, 0.0)},
        rider=dict(
            lean=8.0, head_tilt=-2.0, head_nod=0.5, hand=(56.0, 39.6), axe_ang=14.0,
            far_hand=(53.0, 41.6), mouth_open=0.2, cape_sway=1.0, tab_sway=0.8, near_bend=1,
        ),
        slash=[dict(cx=43.0, cy=38.0, rx=26.0, ry=26.0, a0=-15, a1=44, w=2.4, color=CYAN, core=CYAN_L)],
    ))
    return poses


def death_poses():
    poses = []
    # f0: hit - wolf rears head back, rider thrown backwards, axe flung up
    poses.append(dict(
        bx=-1.8, bob=0.5, body_dy=-0.4,
        head_dx=-2.2, head_dy=-1.6, head_tilt=-22.0, jaw=28.0,
        tail_sway=-1.8, tail_lift=2.2,
        paws={"fn": (2.0, 1.6, 0.0), "ff": (-2.0, 0.0, 0.0), "hn": (-2.6, 0.0, 0.0), "hf": (2.0, 0.0, 0.0)},
        rider=dict(
            lean=-15.0, head_tilt=12.0, head_nod=-0.6, hand=(45.0, 29.0), axe_ang=-86.0,
            far_hand=(41.0, 38.0), mouth_open=1.0, cape_sway=-2.4, tab_sway=-1.6, near_bend=1,
        ),
        screen_fx=[("hit", 53.0, 38.0, 6.0), ("spark", 63.0, 27.0, 2.0, FIRE_L, 15), ("spark", 62.0, 48.0, 1.8, CYAN_L, 25)],
    ))
    # f1: wolf stumbles, legs buckle, rider slumps forward
    poses.append(dict(
        bx=-2.6, bob=1.5, body_dy=3.4,
        head_dx=-1.2, head_dy=2.2, head_tilt=10.0, jaw=24.0,
        tail_sway=-1.0, tail_lift=-1.0,
        paws={"fn": (5.0, 0.0, 0.0), "ff": (-1.0, 0.0, 0.0), "hn": (-5.0, 0.0, 0.0), "hf": (4.0, 0.0, 0.0)},
        rider=dict(
            lean=4.0, head_tilt=8.0, head_nod=1.0, hand=(51.0, 40.0), axe_ang=-44.0,
            far_hand=(47.0, 44.0), mouth_open=0.6, cape_sway=-1.2, tab_sway=-0.8, near_bend=1,
        ),
        screen_fx=[("hit", 50.0, 34.0, 3.0), ("spark", 60.0, 26.0, 1.5, FIRE_L, 30)],
    ))
    # f2: legs splay, belly drops, rider thrown forward onto the neck
    poses.append(dict(
        bx=-1.6, bob=1.0, body_dy=6.2, splayed=True,
        head_dx=0.4, head_dy=4.2, head_tilt=20.0, jaw=20.0,
        tail_sway=-0.4, tail_lift=-2.2,
        paws={"fn": (9.0, 0.0, 0.0), "ff": (-3.0, 0.0, 12.0), "hn": (-9.0, 0.0, 0.0), "hf": (5.0, 0.0, -8.0)},
        rider=dict(
            lean=24.0, head_tilt=12.0, head_nod=1.6, hand=(55.0, 45.0), axe_ang=8.0,
            far_hand=(49.0, 47.0), mouth_open=0.5, cape_sway=1.0, tab_sway=0.8, near_bend=1,
            foot_dy=-1.0,
        ),
        screen_fx=[("spark", 24.0, 70.0, 1.7, CYAN_L, 15)],
    ))
    # f3: collapsed on the ground, rider draped over the wolf's back
    poses.append(dict(
        bx=-1.0, bob=0.8, body_dy=9.6, splayed=True,
        head_dx=1.0, head_dy=7.4, head_tilt=26.0, jaw=16.0,
        tail_sway=0.4, tail_lift=-3.4,
        paws={"fn": (12.0, 0.0, 0.0), "ff": (-4.0, 0.0, 16.0), "hn": (-12.0, 0.0, 0.0), "hf": (7.0, 0.0, -12.0)},
        rider=dict(
            lean=44.0, head_tilt=20.0, head_nod=2.2, hand=(56.0, 51.0), axe_ang=58.0, show_axe=False,
            far_hand=(49.0, 53.0), mouth_open=0.3, cape_sway=0.4, tab_sway=0.4, near_bend=1,
            foot_dy=-2.6,
        ),
        dropped_axe=dict(hand=(12.0, 72.2), ang=4.0, len=18.0, head=6.6),
        screen_fx=[("spark", 20.0, 67.0, 1.7, CYAN_L, 15)],
    ))
    # f4: settled, frost spirits leaving the fallen rider
    poses.append(dict(
        bx=-1.0, bob=0.6, body_dy=10.4, splayed=True,
        head_dx=1.2, head_dy=8.2, head_tilt=28.0, jaw=12.0,
        tail_sway=0.8, tail_lift=-3.8,
        paws={"fn": (12.4, 0.0, 0.0), "ff": (-4.4, 0.0, 18.0), "hn": (-12.4, 0.0, 0.0), "hf": (7.2, 0.0, -14.0)},
        rider=dict(
            lean=48.0, head_tilt=24.0, head_nod=2.6, hand=(56.5, 53.0), axe_ang=64.0, show_axe=False,
            far_hand=(49.5, 55.0), mouth_open=0.2, cape_sway=0.0, tab_sway=0.2, near_bend=1,
            foot_dy=-3.0,
        ),
        dropped_axe=dict(hand=(12.0, 73.0), ang=3.0, len=18.0, head=6.6),
        screen_fx=[
            ("wisp", [(40, 40), (38, 33), (43, 27), (40, 21), (46, 15)], CYAN, 1.9, 175),
            ("wisp", [(50, 43), (52, 36), (49, 30), (53, 23)], CYAN_L, 1.3, 150),
            ("spark", 38.0, 18.0, 1.9, CYAN_L, 20),
            ("spark", 52.0, 22.0, 1.5, CYAN, 15),
            ("spark", 30.0, 62.0, 1.5, CYAN_L, 25),
        ],
    ))
    return poses


def render_strip(poses):
    strip = Image.new("RGBA", (W * 2 * len(poses), H * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(W, H)
        draw_thunderwolf(cv, p)
        strip.paste(cv.finish(), (i * W * 2, 0))
    return strip


if __name__ == "__main__":
    from PIL import ImageDraw
    strips = {
        "idle": render_strip(idle_poses()),
        "walk": render_strip(walk_poses()),
        "attack": render_strip(attack_poses()),
        "death": render_strip(death_poses()),
    }
    scale = 2
    wmax = max(s.width for s in strips.values()) * scale
    htot = sum(s.height * scale + 24 for s in strips.values()) + 20
    sheet = Image.new("RGB", (wmax + 20, htot), BG_PREVIEW)
    d = ImageDraw.Draw(sheet)
    y = 10
    for k, s in strips.items():
        d.text((10, y), k, fill=(255, 255, 255))
        y += 14
        big = s.resize((s.width * scale, s.height * scale), Image.Resampling.NEAREST)
        sheet.paste(big, (10, y), big)
        y += big.height + 10
    sheet.save("_debug_thunderwolf.png")
    print("saved", sheet.size)
