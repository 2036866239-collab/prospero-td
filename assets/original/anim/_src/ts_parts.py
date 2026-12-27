"""Shared Thousand Sons (defender) parts & palette for the pixel-puppet rigs.

Same pipeline as the Space Wolves enemy rigs (see puppet.py / rig_blood_claw.py):
64x64 art grid, 4x supersampled vector parts, block-averaged to crisp art
pixels, 2x nearest upscale -> 128x128 cell.  Units face RIGHT.
"""
from __future__ import annotations

import math
from puppet import *

# ---------------------------------------------------------------------------
# Thousand Sons palette: crimson power armour + gold trim + ivory cloth + psychic cyan
# ---------------------------------------------------------------------------
TS_RED = "#b3262c"
TS_RED_L = "#e34b3e"
TS_RED_LL = "#ff8266"
TS_RED_D = "#761a20"
TS_RED_DD = "#4a0f15"
TS_RED_DDD = "#2a070c"

TS_GOLD = "#d9a13b"
TS_GOLD_L = "#ffe28c"
TS_GOLD_D = "#99601d"
TS_GOLD_DD = "#5e3710"

IVORY = "#ebe3cb"
IVORY_L = "#fcf7e6"
IVORY_D = "#b2a88b"
IVORY_DD = "#736b57"

TS_STEEL = "#8b98a9"
TS_STEEL_L = "#d8e2ee"
TS_STEEL_D = "#4a5768"
TS_STEEL_DD = "#28323f"

PSI_FIRE = "#3fd0ff"
PSI_FIRE_M = "#86e8ff"
PSI_FIRE_L = "#bdf5ff"
PSI_FIRE_D = "#1a86e6"
PSI_FIRE_DD = "#0d4aa6"

W = H = 64
GY = 63.0
ANKLE_Y = 60.1


def shade_cols(near: bool):
    if near:
        return dict(armor=TS_RED, armor_l=TS_RED_L, armor_d=TS_RED_D, armor_dd=TS_RED_DD,
                    boot=TS_RED_D, boot_l=TS_RED, boot_d=TS_RED_DD,
                    trim=TS_GOLD, trim_l=TS_GOLD_L, trim_d=TS_GOLD_D,
                    glove=TS_RED_D, glove_l=TS_RED, glove_d=TS_RED_DD)
    return dict(armor=TS_RED_D, armor_l=TS_RED, armor_d=TS_RED_DD, armor_dd=TS_RED_DDD,
                boot=TS_RED_DD, boot_l=TS_RED_D, boot_d=TS_RED_DDD,
                trim=TS_GOLD_D, trim_l=TS_GOLD, trim_d=TS_GOLD_DD,
                glove=TS_RED_DD, glove_l=TS_RED_D, glove_d=TS_RED_DDD)


# ---------------------------------------------------------------------------
# Limbs
# ---------------------------------------------------------------------------
def draw_ts_boot(cv: Canvas, ankle, pitch, near: bool):
    c = shade_cols(near)
    pts = [(-2.8, -2.9), (2.1, -3.1), (2.9, -1.4), (4.7, -0.6), (6.2, 0.5), (6.4, 2.1),
           (5.3, 2.8), (-2.8, 2.8), (-3.5, 1.5), (-3.3, -1.2)]
    p = tf(pts, ankle[0], ankle[1], pitch)
    cv.poly(p, c["boot"], OUT, 1.25)
    # top highlight plate
    hl = tf([(-2.2, -2.2), (1.6, -2.3), (2.2, -1.0), (0.6, 0.0), (-2.4, -0.2)], ankle[0], ankle[1], pitch)
    cv.poly(hl, c["boot_l"], None)
    # sole
    sole = tf([(-3.1, 1.8), (5.9, 1.8), (5.2, 2.6), (-2.7, 2.6)], ankle[0], ankle[1], pitch)
    cv.poly(sole, c["boot_d"], None)
    # gold toe cap
    toe = tf([(3.2, -0.9), (6.1, 0.4), (6.3, 1.9), (3.6, 2.0)], ankle[0], ankle[1], pitch)
    cv.poly(toe, c["trim"], OUT, 0.95)
    cv.line(tf([(3.9, 0.2), (5.4, 0.9)], ankle[0], ankle[1], pitch), c["trim_l"], 0.55)
    # gold cuff band
    cv.line(tf([(-2.7, -1.9), (1.9, -2.0)], ankle[0], ankle[1], pitch), c["trim"], 0.85)
    cv.line(tf([(-2.4, -2.3), (1.4, -2.4)], ankle[0], ankle[1], pitch), c["trim_l"], 0.45)


def draw_ts_leg(cv: Canvas, hip, ankle, pitch, near: bool, knee_bend=-1, gem=True):
    c = shade_cols(near)
    knee, ank = ik(hip, ankle, 8.2, 8.5, knee_bend)
    # thigh
    cv.capsule(hip, knee, 3.55, 3.0, c["armor"], OUT, 1.3)
    cv.line([lerp_pt(hip, knee, 0.2), lerp_pt(hip, knee, 0.72)], c["armor_l"], 0.95)
    # shin
    cv.capsule(knee, ank, 2.9, 2.6, c["armor_d"], OUT, 1.25)
    cv.capsule(lerp_pt(knee, ank, 0.28), lerp_pt(knee, ank, 0.72), 1.4, 1.3, c["armor"], None)
    cv.line([lerp_pt(knee, ank, 0.3), lerp_pt(knee, ank, 0.66)], c["armor_l"], 0.55)
    # gold knee cop
    kd = angle_of(hip, knee) - 90
    cv.ellipse(knee[0], knee[1], 3.25, 2.9, c["trim"], OUT, 1.1, deg=kd)
    cv.ellipse(knee[0] - 0.15, knee[1] - 0.1, 2.1, 1.85, c["armor"], OUT, 0.8, deg=kd)
    cv.ellipse(knee[0] - 0.6, knee[1] - 0.7, 1.0, 0.7, c["armor_l"], None, deg=kd)
    if gem and near:
        cv.circle(knee[0] + 0.25, knee[1] + 0.1, 0.82, CYAN, OUT, 0.5)
        cv.circle(knee[0] + 0.05, knee[1] - 0.1, 0.34, CYAN_L, None)
    draw_ts_boot(cv, ank, pitch, near)
    return knee, ank


def draw_ts_arm(cv: Canvas, sh, hand, near: bool, bend=1, l1=6.2, l2=6.2, fist=True):
    c = shade_cols(near)
    el, hd = ik(sh, hand, l1, l2, bend)
    # upper arm
    cv.capsule(sh, el, 3.25, 2.8, c["armor"], OUT, 1.25)
    cv.line([lerp_pt(sh, el, 0.25), lerp_pt(sh, el, 0.8)], c["armor_l"], 0.9)
    # forearm
    cv.capsule(el, hd, 2.85, 3.05, c["armor"], OUT, 1.25)
    cv.line([lerp_pt(el, hd, 0.25), lerp_pt(el, hd, 0.55)], c["armor_l"], 0.85)
    # gold bracer (short cuff near the wrist)
    w1 = lerp_pt(el, hd, 0.66)
    w2 = lerp_pt(el, hd, 0.97)
    cv.capsule(w1, w2, 3.0, 3.12, c["trim"], OUT, 1.02)
    cv.line([lerp_pt(w1, w2, 0.22), lerp_pt(w1, w2, 0.9)], c["trim_l"], 0.62)
    cv.line([lerp_pt(w1, w2, 0.12), lerp_pt(w1, w2, 0.86)], c["trim_d"], 0.42)
    # elbow cop
    cv.circle(el[0], el[1], 2.55, c["trim"] if near else c["armor_d"], OUT, 1.0)
    cv.circle(el[0] - 0.1, el[1] - 0.1, 1.45, c["armor"], OUT, 0.75)
    if fist:
        draw_ts_fist(cv, hd, near=near)
    return el, hd


def draw_ts_fist(cv: Canvas, hd, near=True, r=2.95, angle=0.0):
    c = shade_cols(near)
    cv.circle(hd[0], hd[1], r, c["glove"], OUT, 1.2)
    cv.ellipse(hd[0] - 0.45, hd[1] - 0.65, r * 0.52, r * 0.34, c["glove_l"], None, deg=-25 + angle)
    # gold knuckle strip
    cv.line([(hd[0] + 0.3, hd[1] - r * 0.62), (hd[0] + r * 0.62, hd[1] - 0.1)], c["trim"], 0.75)
    for k in (-0.8, 0.2, 1.2):
        cv.line([(hd[0] + k, hd[1] + 0.5), (hd[0] + k + 0.35, hd[1] + 1.9)], c["glove_d"], 0.55)


# ---------------------------------------------------------------------------
# Cape / torso
# ---------------------------------------------------------------------------
def draw_ts_cape(cv: Canvas, pelvis, lean, sway=0.0, lift=0.0, length=14.8,
                 base=TS_RED_D, light=TS_RED, dark=TS_RED_DD, gold=TS_GOLD, gold_l=TS_GOLD_L):
    px, py = pelvis

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    sw, lf = sway, lift
    top_b = T(-8.8, -13.8)
    top_f = T(-0.6, -14.6)
    mid_b = T(-11.4 - sw * 0.45 - lf * 0.6, -4.0 - lf * 0.4)
    hem_b = T(-13.6 - sw * 1.0 - lf * 1.7, length - lf * 1.9)
    hem_m = T(-9.4 - sw * 0.78 - lf * 0.95, length + 2.5 - lf * 1.7)
    hem_f = T(-4.4 - sw * 0.38 - lf * 0.3, length + 0.7 - lf * 0.8)
    front_lo = T(-3.0, 5.0)
    pts = [top_b, top_f, T(-2.2, -1.0), front_lo, hem_f, hem_m, hem_b, mid_b]
    cv.poly(pts, base, OUT, 1.3)
    # inner lighter panel / fold
    fold = [T(-8.4, -11.6), T(-4.2, -9.4), T(-4.0, 1.0), hem_f, hem_m,
            T(-10.0 - sw * 0.72 - lf * 0.8, length + 0.4 - lf * 1.3), mid_b]
    cv.poly(fold, light, None)
    # crease lines
    cv.line([T(-6.8 - sw * 0.4, -8.6), T(-8.4 - sw * 0.62 - lf * 0.4, 2.6), T(-10.0 - sw * 0.84 - lf * 0.9, length - lf * 1.3)], dark, 0.85)
    cv.line([T(-5.2, -6.0), T(-6.2 - sw * 0.3, 4.0), T(-6.8 - sw * 0.5 - lf * 0.4, length + 0.2)], dark, 0.65)
    # gold hem
    hem = [hem_b, hem_m, hem_f]
    cv.polyline_outlined(hem, gold, 1.5, OUT, 0.6)
    cv.line([lerp_pt(hem_b, hem_m, 0.12), lerp_pt(hem_b, hem_m, 0.9)], gold_l, 0.45)
    cv.line([lerp_pt(hem_m, hem_f, 0.1), lerp_pt(hem_m, hem_f, 0.62)], gold_l, 0.4)



def _draw_ts_tabard(cv: Canvas, T, sw):
    tab = [T(-4.0, 1.2), T(4.6, 1.2), T(5.2 + sw * 0.5, 6.8), T(3.0 + sw, 10.6), T(0.6 + sw, 7.8),
           T(-2.0 + sw, 11.4), T(-4.8 + sw * 0.6, 6.6)]
    cv.poly(tab, IVORY, OUT, 1.25)
    cv.poly([T(-2.4, 2.0), T(3.2, 2.0), T(3.6 + sw * 0.5, 6.2), T(2.6 + sw, 9.0), T(0.6 + sw, 6.6),
             T(-1.8 + sw, 9.6), T(-3.2 + sw * 0.5, 5.8)], IVORY_L, None)
    # crimson stripe
    cv.poly([T(-0.6, 2.2), T(1.8, 2.2), T(2.0 + sw * 0.6, 6.4), T(0.6 + sw, 8.2), T(-0.8 + sw * 0.6, 6.2)], TS_RED, None)
    # gold hem zig-zag
    hem = [T(-4.2 + sw * 0.6, 6.0), T(-2.0 + sw, 10.6), T(0.6 + sw, 7.0), T(3.0 + sw, 9.8), T(5.0 + sw * 0.5, 6.2)]
    cv.line(hem, TS_GOLD_D, 1.7)
    cv.line(hem, TS_GOLD, 1.05)
    cv.line([T(-3.0 + sw * 0.5, 5.2), T(-1.6 + sw, 5.6), T(0.0, 5.0)], TS_GOLD_L, 0.55)
    # gold sun-disc emblem on the tabard
    e = T(0.8 + sw * 0.62, 5.2)
    cv.circle(e[0], e[1], 1.9, TS_GOLD, OUT, 0.8)
    cv.circle(e[0], e[1], 1.05, TS_RED_D, None)
    cv.circle(e[0], e[1], 0.48, CYAN_L, None)


def draw_ts_torso(cv: Canvas, pelvis, lean, tab_sway=0.0, sash=True, emblem_glow=1.0, tabard=True):
    px, py = pelvis

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # ---- ivory tabard hanging between the legs ----
    sw = tab_sway
    if tabard:
        _draw_ts_tabard(cv, T, sw)

    # ---- pelvis ----
    cv.blob([T(-6.0, -2.0), T(0.0, -3.0), T(5.8, -2.0), T(6.6, 2.2), T(2.0, 4.0), T(-4.6, 3.6), T(-7.0, 1.0)],
            TS_RED_D, OUT, 1.25)
    cv.blob([T(-4.4, -1.0), T(1.0, -1.8), T(5.0, -0.8), T(4.6, 1.3), T(-0.2, 1.8), T(-4.8, 1.0)], TS_RED, None)

    # ---- torso / cuirass ----
    torso = [T(-8.4, -13.6), T(-2.0, -16.0), T(5.8, -14.8), T(10.0, -10.0), T(9.6, -3.0), T(6.4, 0.8),
             T(-1.0, 1.2), T(-6.8, -0.4), T(-9.4, -5.6), T(-10.0, -10.4)]
    cv.blob(torso, TS_RED, OUT, 1.4)
    # lower torso shadow
    cv.blob([T(-7.4, -3.6), T(-1.0, -1.8), T(7.0, -3.4), T(6.6, 0.6), T(-1.0, 1.0), T(-6.8, -0.4)], TS_RED_D, None)
    # upper-left highlight
    cv.blob([T(-7.2, -12.4), T(-2.0, -14.8), T(3.2, -13.8), T(1.2, -11.2), T(-4.2, -9.8), T(-7.6, -8.2)], TS_RED_L, None)
    cv.blob([T(-6.4, -12.6), T(-2.4, -14.2), T(0.2, -13.6), T(-1.6, -12.0), T(-5.0, -10.6)], TS_RED_LL, None)
    # gold abdominal plate bands
    for yy, wd in ((-3.2, 1.6), (-0.4, 1.5)):
        band = [T(-7.0, yy - 0.4), T(-0.6, yy + 0.7), T(7.0, yy - 0.5)]
        cv.line(band, TS_GOLD_D, wd)
        cv.line([T(-6.4, yy - 0.55), T(-0.6, yy + 0.4), T(6.4, yy - 0.65)], TS_GOLD, wd * 0.62)
        cv.line([T(-5.4, yy - 0.85), T(-0.8, yy + 0.0)], TS_GOLD_L, 0.45)

    # ---- ivory stole / sash across the chest ----
    if sash:
        s1 = T(-5.6, -13.2)
        s2 = T(3.8, -1.6)
        cv.capsule(s1, s2, 1.75, 1.95, IVORY, OUT, 1.05)
        cv.line([lerp_pt(s1, s2, 0.12), lerp_pt(s1, s2, 0.86)], IVORY_L, 1.05)
        cv.line([vadd(lerp_pt(s1, s2, 0.1), (0, 1.15)), vadd(lerp_pt(s1, s2, 0.86), (0, 1.25))], TS_GOLD, 0.6)
        cv.line([vsub(lerp_pt(s1, s2, 0.1), (0, 1.15)), vsub(lerp_pt(s1, s2, 0.86), (0, 1.25))], TS_GOLD, 0.6)
        # little rune stitched on the stole
        for t in (0.32, 0.5, 0.68):
            c = lerp_pt(s1, s2, t)
            cv.line([polar(c, 90, -0.8), polar(c, 20, 0.8)], TS_RED_D, 0.65)
            cv.line([polar(c, 90, -0.8), polar(c, 160, 0.8)], TS_RED_D, 0.65)

    # ---- gold gorget ----
    coll = [T(-6.8, -15.0), T(-0.6, -17.2), T(6.6, -15.2), T(5.8, -12.8), T(-0.6, -14.2), T(-6.0, -12.6)]
    cv.poly(coll, TS_GOLD, OUT, 1.15)
    cv.line([T(-5.2, -14.2), T(-0.6, -15.9), T(5.2, -14.4)], TS_GOLD_L, 0.75)
    cv.line([T(-4.6, -13.2), T(-0.6, -14.7), T(4.8, -13.3)], TS_GOLD_D, 0.55)

    # ---- chest medallion: gold disc with glowing eye ----
    m = T(4.8, -8.6)
    cv.circle(m[0], m[1], 2.6, TS_GOLD, OUT, 1.0)
    cv.circle(m[0] - 0.15, m[1] - 0.15, 2.05, TS_GOLD_L, None)
    cv.circle(m[0], m[1], 1.85, TS_GOLD, None)
    cv.circle(m[0], m[1], 1.45, TS_RED_D, OUT, 0.7)
    # wings
    cv.poly(tf([(-2.9, -0.4), (-6.2, -1.6), (-5.6, 0.2), (-2.9, 0.9)], m[0], m[1], lean), TS_GOLD, OUT, 0.75)
    cv.poly(tf([(2.9, -0.4), (6.2, -1.6), (5.6, 0.2), (2.9, 0.9)], m[0], m[1], lean), TS_GOLD, OUT, 0.75)
    cv.line(tf([(-3.2, -0.5), (-5.4, -1.2)], m[0], m[1], lean), TS_GOLD_L, 0.5)
    cv.line(tf([(3.2, -0.5), (5.4, -1.2)], m[0], m[1], lean), TS_GOLD_L, 0.5)
    # glowing cyan eye
    if emblem_glow > 0:
        cv.glow(m[0], m[1], 3.4 * emblem_glow, BLUE_GLOW, int(min(90, 55 * emblem_glow)))
    cv.ellipse(m[0], m[1], 1.0, 0.72, CYAN_L, OUT, 0.5, deg=lean)
    cv.circle(m[0] + 0.1, m[1], 0.42, CYAN, None)

    # ---- belt ----
    belt = [T(-7.0, -2.4), T(0.0, -3.0), T(7.2, -2.2), T(7.0, 1.4), T(0.2, 2.2), T(-7.2, 1.2)]
    cv.poly(belt, TS_GOLD_D, OUT, 1.15)
    cv.poly([T(-6.4, -1.9), T(0.0, -2.4), T(6.5, -1.7), T(6.4, 0.4), T(0.0, 1.0), T(-6.6, 0.4)], TS_GOLD, None)
    cv.line([T(-5.4, -1.4), T(-1.0, -1.7)], TS_GOLD_L, 0.7)
    # scarab buckle
    b = T(2.6, 0.0)
    cv.circle(b[0], b[1], 2.6, TS_GOLD_L, OUT, 1.1)
    cv.circle(b[0], b[1], 1.65, TS_RED_D, OUT, 0.7)
    cv.circle(b[0], b[1], 0.85, CYAN, OUT, 0.45)
    cv.circle(b[0] - 0.2, b[1] - 0.2, 0.34, WHITE, None)
    # side pouch
    pch = T(-4.8, 2.4)
    cv.ellipse(pch[0], pch[1], 2.1, 2.5, TS_RED_DD, OUT, 1.0, deg=lean)
    cv.circle(pch[0] + 0.1, pch[1] - 0.1, 0.8, TS_GOLD, OUT, 0.55)


def ts_pauldron(cv: Canvas, cx, cy, rx, ry, deg=0.0, near=True, gem=True):
    """Big red shoulder plate with gold rim + cyan gem."""
    base = TS_RED if near else TS_RED_D
    light = TS_RED_L if near else TS_RED
    dark = TS_RED_D if near else TS_RED_DD
    rim = TS_GOLD if near else TS_GOLD_D
    rim_l = TS_GOLD_L if near else TS_GOLD
    pauldron(cv, cx, cy, rx, ry, deg=deg, base=base, light=light, dark=dark, rim=rim, rim_l=rim_l,
             spike=False, rivets=False)
    # gold rim rivets
    for a in (-150, -30, 90):
        x, y = rot(math.cos(math.radians(a)) * rx * 0.9, math.sin(math.radians(a)) * ry * 0.9, deg)
        rivet(cv, cx + x, cy + y, 0.62, rim_l)
    # gold crescent ridge ornaments
    for da in (-38, 38):
        p = polar((cx, cy), -90 + deg + da, ry * 0.58)
        cv.line([polar((cx, cy), -90 + deg + da * 0.5, ry * 0.60), p], rim_l, 0.6)
    # glowing gem
    if gem:
        g = rot(rx * 0.16, ry * 0.02, deg)
        gx, gy = cx + g[0], cy + g[1]
        cv.circle(gx, gy, 1.25, TS_GOLD_L, OUT, 0.6)
        cv.circle(gx, gy, 0.72, CYAN, None)
        cv.circle(gx - 0.15, gy - 0.15, 0.3, WHITE, None)


# ---------------------------------------------------------------------------
# Helmet (tall pointed red-gold crest + gold face mask + cyan eye slits)
# ---------------------------------------------------------------------------
def draw_ts_helmet(cv: Canvas, head_c, tilt=0.0, eye_glow=1.0, crest_sway=0.0, crest_col=TS_RED, hs=1.0, horns=False):
    hx, hy = head_c

    def Tp(x, y):
        rx, ry = rot(x * hs, y * hs, tilt)
        return (hx + rx, hy + ry)

    def Tf(pts):
        return tf(pts, hx, hy, tilt, hs, hs)

    sw = crest_sway
    if horns:
        # ---- big curved gold horns rising from the temples ----
        horn_l = [(-6.4, -4.4), (-10.8, -6.2), (-13.4, -10.4), (-12.2, -15.2), (-8.8, -18.0)]
        horn_r = [(4.4, -5.0), (8.6, -6.2), (11.0, -10.0), (11.4, -14.6), (9.4, -18.4)]
        rad = [2.45, 2.1, 1.65, 1.12, 0.42]
        for horn, sgn in ((horn_l, -1), (horn_r, 1)):
            pts = []
            for i, (x, y) in enumerate(horn):
                k = (i / (len(horn) - 1)) ** 2
                pts.append(Tp(x + sgn * sw * 0.7 * k, y + 0.15 * sw * k))
            for i in range(len(pts) - 1):
                cv.capsule(pts[i], pts[i + 1], rad[i] * hs, rad[i + 1] * hs, TS_GOLD, OUT, 1.25, n=14)
            # upper-left highlight
            hl = [(p[0] - 0.55 * hs, p[1] - 0.62 * hs) for p in pts[:4]]
            for i in range(len(hl) - 1):
                cv.capsule(hl[i], hl[i + 1], rad[i] * 0.36 * hs, rad[i + 1] * 0.34 * hs, TS_GOLD_L, None, n=10)
            # ridge grooves
            for i in (1, 2, 3):
                ang_ = angle_of(pts[i], pts[i + 1])
                cv.line([polar(pts[i], ang_ + 96, rad[i] * 0.74 * hs), polar(pts[i], ang_ - 84, rad[i] * 0.74 * hs)], TS_GOLD_D, 0.7 * hs)
            cv.circle(pts[-1][0], pts[-1][1], 0.62 * hs, TS_GOLD_L, OUT, 0.55)
        # shorter central crest tucked between the horns
        crest = [(-5.6, -2.6), (-5.4, -7.0), (-3.8, -11.0), (-1.8 - sw * 0.4, -15.8), (-0.2 - sw * 0.3, -16.7),
                 (1.2, -12.0), (2.4, -8.2), (3.2, -4.8), (-1.2, -2.4)]
        ridge = [(-4.6, -5.2), (-4.6, -8.0), (-3.2, -11.2), (-1.8, -14.4), (-1.2, -11.8), (-2.8, -8.6), (-3.0, -5.2)]
        ridge2 = [(-3.9, -6.8), (-3.7, -9.0), (-2.8, -11.2), (-2.2, -12.6), (-2.0, -10.2), (-2.8, -7.6)]
        rshadow = [(0.2, -11.4), (1.0, -8.0), (1.8, -5.0), (-0.2, -3.6), (-0.8, -8.0)]
        rim = [(-0.4 - sw * 0.3, -16.3), (0.8, -12.2), (2.0, -8.4), (2.9, -4.9)]
        rim_hl = [(0.0 - sw * 0.25, -15.3), (0.8, -12.0), (1.9, -8.8)]
        tip_xy = (-1.0 - sw * 0.45, -16.6)
        tip_r = 1.4
        band_a, band_b = (-5.2, -7.0), (1.6, -7.5)
        band_hl = ((-4.5, -7.35), (0.7, -7.75))
        gem_xy, gem_r = (0.8, -10.2), (1.15, 1.55)
        rim_w = 1.4
    else:
        # ---- tall pointed crest rising from the top of the dome ----
        crest = [(-6.8, -2.6), (-6.6, -7.4), (-4.8, -12.2), (-2.8 - sw * 0.5, -17.2), (-1.0 - sw * 0.35, -18.4),
                 (0.4, -13.4), (1.6, -9.2), (2.6, -4.6), (-2.0, -2.4)]
        ridge = [(-5.6, -5.2), (-5.6, -8.2), (-4.0, -12.0), (-2.4, -15.6), (-1.9, -12.6), (-3.4, -8.8), (-3.6, -5.2)]
        ridge2 = [(-4.8, -6.8), (-4.6, -9.2), (-3.5, -11.8), (-2.9, -13.4), (-2.7, -10.6), (-3.5, -7.6)]
        rshadow = [(0.2, -12.6), (1.2, -8.8), (2.0, -5.0), (-0.2, -3.6), (-0.9, -8.6)]
        rim = [(-1.1 - sw * 0.35, -18.0), (0.3, -13.4), (1.5, -9.2), (2.5, -4.8)]
        rim_hl = [(-0.5 - sw * 0.3, -16.8), (0.4, -13.0), (1.3, -9.6)]
        tip_xy = (-1.9 - sw * 0.5, -18.3)
        tip_r = 1.55
        band_a, band_b = (-6.4, -7.3), (1.5, -7.8)
        band_hl = ((-5.6, -7.65), (0.6, -8.05))
        gem_xy, gem_r = (0.9, -10.8), (1.25, 1.7)
        rim_w = 1.45
    cv.blob(Tf(crest), crest_col, OUT, 1.35)
    # back-lit ridge
    cv.poly(Tf(ridge), TS_RED_L, None)
    cv.poly(Tf(ridge2), TS_RED_LL, None)
    # front shadow facet
    cv.poly(Tf(rshadow), TS_RED_D, None)
    # gold leading rim of the crest
    cv.polyline_outlined(Tf(rim), TS_GOLD, rim_w, OUT, 0.75)
    cv.line(Tf(rim_hl), TS_GOLD_L, 0.55)
    # gold finial at the tip
    tip = Tp(*tip_xy)
    cv.circle(tip[0], tip[1], tip_r, TS_GOLD_L, OUT, 0.95)
    cv.circle(tip[0] - 0.35, tip[1] - 0.35, 0.6, "#fff8dc", None)
    # gold band across the crest base
    cv.capsule(Tp(*band_a), Tp(*band_b), 1.15, 1.15, TS_GOLD, OUT, 0.95)
    cv.line([Tp(*band_hl[0]), Tp(*band_hl[1])], TS_GOLD_L, 0.5)
    # cyan gem nested at the crest front
    g = Tp(*gem_xy)
    if eye_glow > 0:
        cv.glow(g[0], g[1], 3.4 * eye_glow, BLUE_GLOW, int(min(95, 58 * eye_glow)))
    cv.ellipse(g[0], g[1], gem_r[0], gem_r[1], CYAN, OUT, 0.7, deg=tilt)
    cv.ellipse(g[0] - 0.12, g[1] - 0.32, 0.42, 0.74, CYAN_L, None, deg=tilt)

    # ---- helmet dome ----
    dome = [(-8.4, 0.4), (-8.4, -3.6), (-6.6, -7.0), (-2.6, -8.8), (2.4, -8.8), (6.4, -6.9), (8.8, -3.4),
            (9.6, 0.4), (9.0, 3.0), (5.0, 3.6), (0.0, 3.6), (-5.0, 3.2), (-8.2, 2.6)]
    cv.blob(tf(dome, hx, hy, tilt), crest_col, OUT, 1.35)
    # top-left highlight
    cv.blob(tf([(-6.8, -1.6), (-6.6, -4.0), (-4.8, -6.2), (-1.6, -7.4), (-0.6, -5.8), (-3.2, -5.0), (-5.2, -2.8), (-5.6, -1.0)],
               hx, hy, tilt), TS_RED_L, None)
    ex, ey = Tp(-4.6, -5.4)
    cv.ellipse(ex, ey, 1.35, 0.62, TS_RED_LL, None, deg=tilt - 28)
    # lower far cheek shade
    cv.blob(Tf([(-8.4, 0.8), (-4.6, 1.0), (-3.2, 3.2), (-6.6, 3.0), (-8.8, 2.0)]), TS_RED_D, None)

    # ---- gold brow band ----
    cv.capsule(Tp(-8.3, -4.0), Tp(9.1, -4.2), 1.05, 1.05, TS_GOLD, OUT, 0.9)
    cv.line([Tp(-7.4, -4.35), Tp(8.2, -4.55)], TS_GOLD_L, 0.5)
    cv.line([Tp(-6.6, -3.3), Tp(7.4, -3.5)], TS_GOLD_D, 0.45)

    # ---- dark visor recess with glowing cyan eye slits ----
    slot = [(-4.2, -2.5), (1.6, -3.0), (7.8, -3.25), (10.0, -2.2), (9.9, -0.1), (5.0, 0.5), (-0.4, 0.1), (-4.0, -0.7)]
    cv.blob(Tf(slot), "#150a10", OUT, 0.7)
    if eye_glow > 0:
        cv.glow(*Tp(6.2, -1.6), 6.0 * eye_glow, BLUE_GLOW, int(min(110, 68 * eye_glow)))
        cv.glow(*Tp(-1.6, -1.5), 3.0 * eye_glow, BLUE_GLOW, int(min(80, 50 * eye_glow)))
    # far eye slit
    cv.poly(Tf([(-2.9, -1.95), (-0.3, -2.45), (0.0, -1.15), (-2.4, -0.9)]), CYAN_L, OUT, 0.45)
    cv.poly(Tf([(-2.2, -1.8), (-0.6, -2.12), (-0.5, -1.5), (-1.95, -1.28)]), WHITE, None)
    # near eye slit (bigger, angry slant)
    cv.poly(Tf([(2.8, -1.95), (9.2, -2.9), (9.6, -1.3), (3.7, -0.45)]), CYAN_L, OUT, 0.5)
    cv.poly(Tf([(4.0, -1.78), (8.9, -2.52), (9.15, -1.65), (4.6, -0.9)]), WHITE, None)
    cv.poly(Tf([(3.4, -0.95), (9.2, -1.75), (9.35, -1.42), (3.9, -0.62)]), CYAN, None)

    # ---- gold face mask with breathing grille ----
    mask = [(0.2, 1.2), (4.6, 0.2), (9.4, 0.5), (10.0, 2.3), (9.1, 5.4), (6.4, 7.0), (3.2, 6.5), (0.6, 4.4)]
    cv.blob(Tf(mask), TS_GOLD, OUT, 1.25)
    cv.poly(Tf([(2.6, 0.9), (5.2, 0.55), (8.8, 0.85), (8.2, 2.4), (3.4, 2.4)]), TS_GOLD_L, None)
    cv.poly(Tf([(2.8, 3.9), (9.0, 3.5), (8.2, 5.3), (6.0, 6.3), (3.6, 5.8)]), TS_GOLD_D, None)
    # grille slits
    for gx in (4.9, 6.3, 7.6):
        cv.line(Tf([(gx, 2.9), (gx + 0.25, 5.7)]), TS_GOLD_DD, 0.85)
    # red nose-ridge stripe up the mask
    cv.poly(Tf([(0.5, 1.3), (2.6, 0.55), (3.2, 1.7), (1.9, 4.6), (0.8, 4.4)]), TS_RED_D, OUT, 0.6)
    cv.line(Tf([(1.1, 1.6), (2.4, 1.0)]), TS_RED, 0.45)
    # cheek vent
    cv.circle(*Tp(8.95, 2.8), 0.5, TS_GOLD_DD, None)


# ---------------------------------------------------------------------------
# Khopesh (curved sickle-sword)
# ---------------------------------------------------------------------------
def _prof(u, table):
    for (u0, v0), (u1, v1) in zip(table, table[1:]):
        if u <= u1:
            t = (u - u0) / max(1e-6, u1 - u0)
            return v0 + (v1 - v0) * max(0.0, min(1.0, t))
    return table[-1][1]


def _khopesh_local(Lb=19.4, Rc=8.3, theta_deg=74.0):
    """Curved khopesh blade in local coords (x = initial blade dir, +y = hook side/concave).

    Returns dict with lists: edge (outer cutting edge, -normal), bevel_in, spine (+normal), mid, and u list.
    """
    th = math.radians(theta_deg)
    arc_len = Rc * th
    Ls = max(1.0, Lb - arc_len)
    n1, n2 = 5, 10
    centers, tangs = [], []
    for i in range(n1 + 1):
        centers.append((Ls * i / n1, 0.0))
        tangs.append((1.0, 0.0))
    for i in range(1, n2 + 1):
        a = -math.pi / 2 + th * i / n2
        centers.append((Ls + Rc * math.cos(a), Rc + Rc * math.sin(a)))
        tangs.append((-math.sin(a), math.cos(a)))
    lens = [0.0]
    for i in range(1, len(centers)):
        lens.append(lens[-1] + math.hypot(centers[i][0] - centers[i - 1][0], centers[i][1] - centers[i - 1][1]))
    tot = lens[-1]
    w_spine = [(0.0, 1.5), (0.34, 1.9), (0.62, 2.25), (0.84, 2.05), (0.95, 1.2), (1.0, 0.0)]
    w_edge = [(0.0, 2.6), (0.25, 3.3), (0.50, 4.1), (0.72, 4.15), (0.90, 2.95), (0.97, 1.45), (1.0, 0.0)]
    out = dict(edge=[], bevel=[], spine=[], mid=[], u=[])
    for c, t, ln in zip(centers, tangs, lens):
        u = ln / tot
        nx, ny = -t[1], t[0]          # +normal = toward the concave (hook) side
        ws = _prof(u, w_spine)
        we = _prof(u, w_edge)
        bevel_w = min(1.25, we * 0.52)
        out["u"].append(u)
        out["mid"].append(c)
        out["spine"].append((c[0] + nx * ws, c[1] + ny * ws))
        out["edge"].append((c[0] - nx * we, c[1] - ny * we))
        out["bevel"].append((c[0] - nx * max(0.0, we - bevel_w), c[1] - ny * max(0.0, we - bevel_w)))
    return out


def draw_khopesh(cv: Canvas, hand, ang, length=22.0, glow=0.65, scale=1.0):
    """Thousand Sons khopesh. ang = initial blade direction from the grip (deg, -90 up, 0 right)."""
    sc = scale
    Lb = (length - 2.6) * sc
    K = _khopesh_local(Lb=Lb, Rc=0.37 * Lb, theta_deg=64.0)

    def W(p):
        rx, ry = rot(p[0], p[1], ang)
        return (hand[0] + rx, hand[1] + ry)

    edge = [W(p) for p in K["edge"]]
    bevel = [W(p) for p in K["bevel"]]
    spine = [W(p) for p in K["spine"]]
    mid = [W(p) for p in K["mid"]]
    us = K["u"]

    # glow under the belly of the blade
    if glow > 0:
        bp = mid[int(len(mid) * 0.68)]
        cv.glow(bp[0], bp[1], 7.0 * sc, BLUE_GLOW, int(min(90, 42 * glow)))

    # ---- hilt ----
    p_butt = polar(hand, ang, -5.8 * sc)
    p_top = polar(hand, ang, 2.6 * sc)
    cv.capsule(p_butt, p_top, 1.5 * sc, 1.45 * sc, TS_RED_D, OUT, 1.05)
    cv.line([polar(hand, ang, -4.6 * sc), polar(hand, ang, 1.2 * sc)], TS_RED_L, 0.55 * sc)
    for t in (-4.0, -1.5, 0.8):
        c = polar(hand, ang, t * sc)
        cv.capsule(polar(c, ang + 90, 1.55 * sc), polar(c, ang - 90, 1.55 * sc), 0.5 * sc, 0.5 * sc, TS_GOLD, OUT, 0.55)
    cv.circle(p_butt[0], p_butt[1], 1.8 * sc, TS_GOLD, OUT, 0.95)
    cv.circle(p_butt[0] - 0.3 * sc, p_butt[1] - 0.3 * sc, 0.62 * sc, TS_GOLD_L, None)
    cv.circle(p_butt[0] + 0.15 * sc, p_butt[1] + 0.15 * sc, 0.5 * sc, CYAN, None)

    # ---- gold quillon guard ----
    g0 = polar(hand, ang, 2.6 * sc)
    q_a = polar(g0, ang - 90, 3.4 * sc)      # toward the cutting edge side
    q_b = polar(g0, ang + 90, 3.2 * sc)      # toward the spine side
    cv.capsule(q_a, q_b, 1.3 * sc, 1.3 * sc, TS_GOLD, OUT, 1.05)
    cv.line([polar(g0, ang - 90, 3.0 * sc), polar(g0, ang + 90, 2.8 * sc)], TS_GOLD_L, 0.5 * sc)
    cv.capsule(q_a, polar(q_a, ang - 12, 1.9 * sc), 1.05 * sc, 0.5 * sc, TS_GOLD, OUT, 0.9)
    cv.capsule(q_b, polar(q_b, ang + 14, 1.7 * sc), 1.0 * sc, 0.5 * sc, TS_GOLD, OUT, 0.9)

    # ---- blade ----
    blade = edge + spine[::-1]
    cv.poly(blade, TS_STEEL, OUT, 1.3)
    # dark lower facet between the ridge line and the spine
    ridge = [lerp_pt(mid[i], spine[i], -0.15) for i in range(len(us))]
    cv.poly(ridge + spine[::-1], TS_STEEL_D, None)
    cv.line(ridge, TS_STEEL_DD, 0.45 * sc)
    # bright bevel along the cutting edge
    cv.poly(edge + bevel[::-1], TS_STEEL_L, None)
    # white-hot edge glint on the belly
    gi = [i for i, u in enumerate(us) if 0.34 <= u <= 0.88]
    if len(gi) >= 2:
        cv.line([edge[i] for i in gi], "#f6fbff", 0.6 * sc)
    # dark separation line between steel body and bevel
    cv.line(bevel, TS_STEEL_DD, 0.5 * sc)
    # gold spine reinforcement along the straight part
    si = [i for i, u in enumerate(us) if u <= 0.40]
    cv.polyline_outlined([spine[i] for i in si], TS_GOLD, 1.35 * sc, OUT, 0.7)
    cv.line([spine[i] for i in si[:-1]], TS_GOLD_L, 0.42 * sc)
    # gold collar where the curve begins
    ci = min(range(len(us)), key=lambda i: abs(us[i] - 0.40))
    cv.capsule(spine[ci], edge[ci], 1.1 * sc, 1.1 * sc, TS_GOLD, OUT, 0.95)
    col_g = lerp_pt(spine[ci], edge[ci], 0.45)
    cv.circle(col_g[0], col_g[1], 0.78 * sc, CYAN, OUT, 0.5)
    cv.circle(col_g[0] - 0.15 * sc, col_g[1] - 0.15 * sc, 0.32 * sc, WHITE, None)

    # ---- psychic rune line along the blade belly ----
    ri = [i for i, u in enumerate(us) if 0.44 <= u <= 0.93]
    rune = []
    for j, i in enumerate(ri):
        p = lerp_pt(mid[i], edge[i], 0.42)
        # subtle zig-zag glyph
        off = 0.55 * sc * (1 if j % 2 == 0 else -1) * (1 if 0 < j < len(ri) - 1 else 0.3)
        rx_, ry_ = rot(0, off, ang)
        rune.append((p[0] + rx_, p[1] + ry_))
    if glow > 0.35 and len(rune) > 1:
        cv.glow_line(rune, CYAN, 1.5 * sc, int(min(150, 85 * glow)))
    cv.polyline_outlined(rune, CYAN if glow > 0.5 else CYAN_D, 0.85 * sc, None, 0.0)
    cv.line(rune, CYAN_L if glow > 0.6 else CYAN, 0.42 * sc)

    # tip glint
    if glow > 0.5:
        tp = edge[-1]
        spark(cv, tp[0], tp[1], 1.5 * sc, CYAN_L if glow > 0.85 else GOLD_L, WHITE, outline=None)


# ---------------------------------------------------------------------------
# Bolter (crimson-cased Tsons pattern) + muzzle flash
# ---------------------------------------------------------------------------
def draw_bolter(cv: Canvas, hand, ang, scale=1.0, recoil=0.0, flash=0.0, seed=1):
    """Thousand Sons bolter. ang = barrel direction (0 = right)."""
    sc = scale

    def P(x, y):
        rx, ry = rot(x * sc, y * sc, ang)
        return (hand[0] + rx, hand[1] + ry)

    # stock
    stock = [P(-9.0, -1.7), P(-3.5, -2.3), P(-3.0, 2.0), P(-8.0, 3.0), P(-9.8, 0.8)]
    cv.poly(stock, TS_RED_DD, OUT, 1.1)
    cv.poly([P(-8.3, -1.0), P(-4.0, -1.4), P(-4.0, -0.2), P(-8.2, 0.2)], TS_RED_D, None)
    # sickle magazine
    mag = [P(0.6, 1.8), P(4.6, 1.8), P(6.0, 6.0), P(2.8, 6.9), P(1.2, 3.4)]
    cv.poly(mag, TS_STEEL_D, OUT, 1.1)
    cv.poly([P(2.0, 2.6), P(3.9, 2.6), P(4.7, 5.4), P(3.5, 5.7)], TS_STEEL, None)
    cv.line([P(1.6, 4.2), P(2.6, 4.0)], TS_GOLD, 0.6 * sc)
    # main receiver (crimson casing)
    body = [P(-4.0, -3.2), P(8.0, -3.2), P(10.0, -2.0), P(10.0, 2.0), P(7.5, 2.8), P(-3.0, 2.6)]
    cv.poly(body, TS_RED, OUT, 1.25)
    cv.poly([P(-2.6, -2.5), P(7.4, -2.5), P(8.4, -1.2), P(-2.0, -1.0)], TS_RED_L, None)
    cv.line([P(-2.0, -2.3), P(6.6, -2.3)], TS_RED_LL, 0.5 * sc)
    cv.poly([P(-2.4, 0.6), P(8.0, 0.6), P(7.0, 1.8), P(-2.0, 1.8)], TS_RED_D, None)
    # gold casing band + scarab eye emblem
    gold_band = [P(-1.2, -3.5), P(3.6, -3.5), P(4.0, 3.0), P(-0.8, 3.0)]
    cv.poly(gold_band, TS_GOLD, OUT, 1.0)
    cv.line([P(-0.6, -2.5), P(3.2, -2.5)], TS_GOLD_L, 0.65 * sc)
    cv.line([P(-0.4, 2.2), P(3.4, 2.2)], TS_GOLD_D, 0.55 * sc)
    cv.poly([P(0.1, -0.3), P(1.4, -1.5), P(2.9, -0.3), P(1.4, 1.1)], TS_RED_D, OUT, 0.55)
    gx_, gy_ = P(1.4, -0.25)
    cv.circle(gx_, gy_, 0.55 * sc, CYAN, None)
    cv.circle(gx_ - 0.12 * sc, gy_ - 0.12 * sc, 0.22 * sc, WHITE, None)
    # under-barrel shroud / fore-grip
    fg = [P(9.0, 1.4), P(16.0, 1.2), P(16.6, 2.6), P(14.5, 5.1), P(11.0, 5.0), P(9.2, 3.2)]
    cv.poly(fg, TS_RED_D, OUT, 1.1)
    cv.line([P(11.0, 3.7), P(14.2, 3.7)], TS_RED, 0.65 * sc)
    cv.line([P(11.2, 4.5), P(14.0, 4.5)], TS_RED_DD, 0.5 * sc)
    # barrel & muzzle brake
    barrel = [P(9.2, -2.6), P(19.0, -2.6), P(19.5, -1.6), P(19.5, 1.2), P(9.2, 1.2)]
    cv.poly(barrel, TS_STEEL, OUT, 1.15)
    cv.line([P(10.5, -1.8), P(18.2, -1.8)], TS_STEEL_L, 0.65 * sc)
    cv.capsule(P(12.4, -2.7), P(12.4, 1.35), 0.8 * sc, 0.8 * sc, TS_GOLD, OUT, 0.7)
    muzzle = [P(18.0, -3.4), P(22.4, -3.4), P(23.0, -2.2), P(23.0, 1.8), P(18.0, 1.8)]
    cv.poly(muzzle, TS_STEEL_D, OUT, 1.2)
    cv.poly([P(18.4, -3.0), P(22.2, -3.0), P(22.6, -2.2), P(18.4, -2.2)], TS_STEEL, None)
    for mx in (19.6, 21.0):
        cv.line([P(mx, -2.6), P(mx, 1.0)], OUT, 0.75 * sc)
    cv.line([P(18.6, -2.7), P(22.2, -2.7)], TS_STEEL_L, 0.45 * sc)
    # top sight rail
    sight = [P(3.2, -5.6), P(8.8, -5.6), P(9.6, -4.5), P(9.0, -3.0), P(3.4, -3.0)]
    cv.poly(sight, TS_STEEL_DD, OUT, 1.0)
    cv.line([P(4.6, -4.9), P(7.6, -4.9)], CYAN, 0.85 * sc)
    sx_, sy_ = P(8.1, -4.6)
    cv.circle(sx_, sy_, 0.55 * sc, CYAN_L, None)
    # trigger guard
    cv.line([P(2.2, 2.8), P(2.6, 4.0), P(4.6, 4.0), P(5.2, 2.8)], OUT, 1.0 * sc)

    if flash > 0:
        import random
        rnd = random.Random(seed)
        m = P(23.4, -0.6)
        da = ang
        fr = 0.42 + 0.58 * min(1.0, flash)
        layers = [(13.0 * fr, FIRE_D, OUT), (10.4 * fr, FIRE, None), (6.6 * fr, FIRE_L, None), (3.8 * fr, WHITE, None)]
        for ri, (rr, col, ol) in enumerate(layers):
            pts = []
            n = 12
            for i in range(n):
                a = da + i * 360 / n + rnd.uniform(-6, 6)
                r = rr * sc * (1.0 if i % 2 == 0 else 0.42) * (0.8 + rnd.random() * 0.35)
                pts.append(polar(m, a, r))
            cv.poly(pts, col, ol, 1.0)
        cv.glow(m[0], m[1], 16 * sc * fr, FIRE, int(95 * min(1.0, flash + 0.2)))
        spark(cv, m[0] + 1.0, m[1], 2.4 * sc * fr, WHITE, WHITE, outline=None)
        # cyan pressure ring at the brake
        ringp = polar(m, da, 2.2 * sc)
        for k in range(6):
            p0 = polar(ringp, da + k * 60 + 15, 3.0 * sc * fr)
            cv.line([polar(ringp, da + k * 60 + 15, 1.4 * sc * fr), p0], CYAN_L, 0.6 * sc)
        # smoke puffs
        for i in range(3):
            t = i + 1
            sp = polar(m, da - 100 - i * 25 + rnd.uniform(-10, 10), (5.5 + t * 4.4) * sc * fr)
            puff(cv, sp[0], sp[1], (2.8 - i * 0.45) * sc * (0.7 + 0.3 * fr), IVORY_D if i < 2 else TS_STEEL_L, OUT, 0.8)
        # flying brass
        bp = polar(P(4.0, -3.6), da - 80, 3.5 * sc + recoil * 3)
        cv.poly([(bp[0] - 1, bp[1] - 0.5), (bp[0] + 1, bp[1] - 0.7), (bp[0] + 1.1, bp[1] + 0.5), (bp[0] - 0.9, bp[1] + 0.6)],
                TS_GOLD_L, OUT, 0.55)


# ---------------------------------------------------------------------------
# Psychic fire
# ---------------------------------------------------------------------------
def psi_flame(cv: Canvas, cx, cy, size=1.0, phase=0.0, glow=0.8, sway=0.0):
    """Layered blue-cyan psychic flame, (cx, cy) = base centre."""
    s = size
    if glow > 0:
        cv.glow(cx, cy - 4.6 * s, 10.0 * s, BLUE_GLOW, int(min(120, 78 * glow)))

    def tongue(ox, h, w, col, outline=OUT, ow=1.0, lean=0.0):
        by = cy
        tip = (cx + ox + lean + sway + math.sin(phase) * w * 0.3, by - h)
        pts = [
            (cx + ox - w, by),
            (cx + ox - w * 1.08 + lean * 0.2, by - h * 0.40),
            (cx + ox - w * 0.62 + lean * 0.62, by - h * 0.76),
            tip,
            (cx + ox + w * 0.66 + lean * 0.6, by - h * 0.66),
            (cx + ox + w * 1.02 + lean * 0.18, by - h * 0.32),
            (cx + ox + w, by),
        ]
        cv.blob(pts, col, outline, ow)

    # outer blue tongues
    tongue(-1.05 * s, 7.4 * s, 2.25 * s, PSI_FIRE_D, OUT, 1.0, lean=-1.6 * s)
    tongue(1.15 * s, 8.0 * s, 2.3 * s, PSI_FIRE_D, OUT, 1.0, lean=1.9 * s)
    tongue(0.0, 12.6 * s, 3.5 * s, PSI_FIRE, OUT, 1.15, lean=0.7 * s)
    # mid light tongue
    tongue(0.1 * s, 9.4 * s, 2.35 * s, PSI_FIRE_M, None, lean=0.5 * s)
    tongue(0.2 * s, 6.8 * s, 1.55 * s, PSI_FIRE_L, None, lean=0.3 * s)
    # white-hot core
    cv.ellipse(cx + 0.2 * s, cy - 2.8 * s, 1.75 * s, 2.7 * s, WHITE, None)
    # detached motes
    import random
    rnd = random.Random(int(phase * 97) + 5)
    for k in range(2):
        a = -70 - k * 34 + rnd.uniform(-14, 14)
        d = (8.4 + k * 2.6) * s
        mp = polar((cx, cy), a + math.degrees(sway * 0.2), d)
        spark(cv, mp[0], mp[1], (1.25 - k * 0.25) * s, PSI_FIRE_L if k == 0 else PSI_FIRE, WHITE, outline=None)


def psi_wisp(cv: Canvas, pts, color=CYAN, width=1.6, alpha=170):
    cv.glow_line(pts, color, width * 2.2, alpha)
    cv.polyline_outlined(pts, color, width, OUT, 0.55)
    cv.line(pts, CYAN_L, max(0.45, width * 0.35))


def flame_leaf(cv: Canvas, base, tip, w, col, outline=None, ow=1.0, bend=0.0, steps=5):
    """Tapered leaf-shaped flame tongue from base to tip."""
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    l = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / l, dx / l
    mx, my = bx + dx * 0.46 + nx * bend, by + dy * 0.46 + ny * bend
    pts = [(bx + nx * w, by + ny * w), (mx + nx * w * 0.92, my + ny * w * 0.92), (tx, ty),
           (mx - nx * w * 0.92, my - ny * w * 0.92), (bx - nx * w, by - ny * w)]
    cv.blob(pts, col, outline, ow, steps)


def psi_orb(cv: Canvas, cx, cy, r, trail=0.0, flick=0.0, glow=1.0, ang=180.0, outline=OUT):
    """Comet-like psychic fireball moving toward (ang + 180); trail streams toward `ang`."""
    if glow > 0:
        cv.glow(cx, cy, r * 2.9, BLUE_GLOW, int(min(125, 82 * glow)))
    if trail > 0:
        for off, ln, wd, col, ol in ((28, 2.5, 0.62, PSI_FIRE_D, outline), (-26, 2.2, 0.56, PSI_FIRE_D, outline),
                                     (4, 3.3, 0.72, PSI_FIRE, None), (-9, 2.5, 0.5, PSI_FIRE_M, None)):
            d = vdir(ang + off + flick * 10 * (1 if off > 0 else -1))
            base = (cx + d[0] * r * 0.5, cy + d[1] * r * 0.5)
            tip = (cx + d[0] * r * ln * trail, cy + d[1] * r * ln * trail + flick * r * 0.16)
            flame_leaf(cv, base, tip, r * wd, col, ol, 1.0, bend=(2.6 if off > 0 else -2.6) * r * 0.14)
    fx, fy = vdir(ang + 180)
    # leading flame horn
    tip = (cx + fx * r * 1.85, cy + fy * r * 1.85)
    cv.blob([(cx + fx * r * 0.1, cy - r * 0.62), (tip[0] - fx * r * 0.4, tip[1] - r * 0.1), tip,
             (cx + fx * r * 0.45, cy + r * 0.68), (cx - fx * r * 0.4, cy + r * 0.2)], PSI_FIRE, outline, 1.0)
    # layered body
    cv.ellipse(cx, cy, r * 1.1, r, PSI_FIRE_D, outline, 1.05)
    cv.ellipse(cx + fx * r * 0.06, cy + fy * r * 0.06, r * 0.94, r * 0.82, PSI_FIRE, None)
    cv.ellipse(cx + fx * r * 0.18, cy + fy * r * 0.18, r * 0.68, r * 0.58, PSI_FIRE_M, None)
    cv.ellipse(cx + fx * r * 0.28, cy + fy * r * 0.28, r * 0.42, r * 0.38, PSI_FIRE_L, None)
    cv.ellipse(cx + fx * r * 0.36, cy + fy * r * 0.36, r * 0.22, r * 0.2, WHITE, None)
    flame_leaf(cv, (cx + fx * r * 0.62, cy + fy * r * 0.62), (cx + fx * r * 1.25, cy + fy * r * 1.25),
               r * 0.24, PSI_FIRE_L, None)


def psi_mote(cv: Canvas, x, y, r, ang=0.0, col=PSI_FIRE_L):
    """Small glowing ember / spark."""
    cv.glow(x, y, r * 2.2, BLUE_GLOW, 70)
    spark(cv, x, y, r, col, WHITE, deg=ang, outline=OUT)


def draw_screen_fx(cv: Canvas, fxs):
    """Screen-space FX, evaluated in art-grid coordinates (base fit transform)."""
    if not fxs:
        return
    cv.reset_transform()
    for fx in fxs:
        kind = fx[0]
        if kind == "spark":
            _, x, y, r, col, deg = fx
            spark(cv, x, y, r, col, WHITE, deg=deg, outline=OUT)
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
            psi_wisp(cv, pts, col, width, alpha)
        elif kind == "shell":
            _, x, y, deg = fx
            pts = [(x - 1.6, y - 0.9), (x + 1.4, y - 1.1), (x + 1.7, y + 0.7), (x - 1.4, y + 0.9)]
            cv.poly(tf(pts, x, y, deg), TS_GOLD_L, OUT, 0.55)
            cv.line([(x - 1.2, y), (x + 1.2, y - 0.1)], TS_GOLD, 0.5)
        elif kind == "glow":
            _, x, y, r, col, alpha = fx
            cv.glow(x, y, r, col, alpha)
        elif kind == "ring":
            _, x, y, r, col, width, alpha, ph = fx
            ringp = arc_pts(x, y, r, r * 0.86, 0, 360, 26)
            cv.glow_line(ringp, col, width * 1.8, alpha)
            cv.line(ringp, col, width)
            cv.line(arc_pts(x, y, r * 0.96, r * 0.82, 0, 360, 26), WHITE, max(0.4, width * 0.4))
            for k in range(8):
                a = k * 45 + ph
                p = polar((x, y), a, r)
                spark(cv, p[0], p[1], 1.25, PSI_FIRE_L, WHITE, deg=a, outline=OUT)
        elif kind == "streak":
            _, pts, col, width = fx
            cv.glow_line(pts, col, width * 2.2, 130)
            cv.polyline_outlined(pts, col, width, OUT, 0.55)
            cv.line(pts, WHITE, max(0.4, width * 0.36))


def render_strip(poses, draw_fn, w=W, h=H):
    strip = Image.new("RGBA", (w * 2 * len(poses), h * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(w, h)
        draw_fn(cv, p)
        cell = cv.finish()
        if p.get("autofit"):
            bb = cell.getbbox()
            if bb:
                crop = cell.crop(bb)
                nc = Image.new("RGBA", cell.size, (0, 0, 0, 0))
                nc.paste(crop, ((cell.width - crop.width) // 2, cell.height - crop.height), crop)
                cell = nc
        strip.paste(cell, (i * w * 2, 0), cell)
    return strip
