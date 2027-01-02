"""Thousand Sons Legion Praetor / Captain hero (ts_captain) - 80x80 art grid -> 160x160 cell.

Redesigned 2027-01-01 after the official reference "Thousand Sons Legion Praetor
in Cataphractii Terminator Armour" (JoyToy x Warhammer Horus Heresy):
  - golden horned crown-crest helmet with emerald gem, red faceplate, gold mask
  - oversized ivory pauldrons with gold rims (both shoulders)
  - bulky crimson Cataphractii cuirass, gold sunburst chest emblem, gold gorget
  - dark-green hood, green tabard with gold scripture strips, green cloak
  - tall khopesh-glaive polearm; free hand wreathed in teal psychic fire
Poses: idle 8 / walk 10 / attack 8 / hurt 4 / cast 8 / death 9. Faces RIGHT.
"""
from __future__ import annotations

import math

from ts_parts import *
import ts_parts

GRID = 80
FIT = 0.98

GREEN = "#2f6b50"
GREEN_L = "#3f8a63"
GREEN_LL = "#63b184"
GREEN_D = "#1f4a3a"
GREEN_DD = "#123024"
EMERALD = "#2fd67e"
EMERALD_L = "#b4ffd6"
EMERALD_D = "#117a48"


# ---------------------------------------------------------------------------
# helmet: heavy boxy praetor helm - flat gold faceplate (NO beak), gold horns,
#         emerald-crowned crest, green cowl
# ---------------------------------------------------------------------------
def draw_praetor_helmet(cv: Canvas, head_c, tilt=0.0, eye_glow=1.0, gem_glow=1.0, hs=1.0):
    hx, hy = head_c

    def Tp(x, y):
        rx, ry = rot(x * hs, y * hs, tilt)
        return (hx + rx, hy + ry)

    def Tf(pts):
        return tf(pts, hx, hy, tilt, hs, hs)

    # ---- dark-green hood / cowl framing the helmet ----
    hood = [(-11.6, 6.2), (-12.0, -3.4), (-9.6, -9.4), (-4.4, -12.4), (3.6, -12.6), (9.2, -9.6),
            (11.8, -3.2), (12.2, 5.8), (9.0, 9.4), (2.0, 9.8), (-5.4, 9.6), (-9.4, 8.0)]
    cv.blob(Tf(hood), GREEN_D, OUT, 1.35)
    cv.poly(Tf([(-9.2, 0.0), (-9.4, -3.4), (-7.4, -7.8), (-3.0, -10.0), (0.6, -9.2), (-4.2, -5.0), (-7.0, 0.8)]), GREEN, None)
    cv.line(Tf([(-10.0, 5.2), (-4.0, 8.2), (3.0, 8.4)]), GREEN_DD, 0.7)

    # ---- two thick upright golden crown horns ----
    horn_l = [(-7.2, -4.4), (-11.0, -6.4), (-13.0, -10.8), (-12.4, -15.6), (-9.8, -18.6)]
    horn_r = [(5.0, -5.0), (8.8, -6.6), (11.0, -10.8), (11.4, -15.4), (9.6, -18.8)]
    rad = [2.5, 2.15, 1.75, 1.15, 0.45]
    for horn in (horn_l, horn_r):
        pts = [Tp(x, y) for x, y in horn]
        for i in range(len(pts) - 1):
            cv.capsule(pts[i], pts[i + 1], rad[i] * hs, rad[i + 1] * hs, TS_GOLD, OUT, 1.25, n=14)
        hl = [(q[0] - 0.5 * hs, q[1] - 0.6 * hs) for q in pts[:4]]
        for i in range(len(hl) - 1):
            cv.capsule(hl[i], hl[i + 1], rad[i] * 0.34 * hs, rad[i + 1] * 0.32 * hs, TS_GOLD_L, None, n=10)
        for i in (1, 2, 3):
            ang_ = angle_of(pts[i], pts[i + 1])
            cv.line([polar(pts[i], ang_ + 96, rad[i] * 0.7 * hs), polar(pts[i], ang_ - 84, rad[i] * 0.7 * hs)], TS_GOLD_D, 0.65 * hs)
        cv.circle(pts[-1][0], pts[-1][1], 0.6 * hs, TS_GOLD_L, OUT, 0.55)

    # ---- central gold crest plate + emerald gem ----
    crest = [(-4.8, -2.4), (-4.4, -8.4), (-2.6, -13.6), (0.0, -17.8), (2.6, -13.6), (4.4, -8.4),
             (4.8, -2.4), (0.0, -1.8)]
    cv.blob(Tf(crest), TS_GOLD, OUT, 1.3)
    cv.poly(Tf([(-3.4, -4.0), (-3.2, -8.2), (-1.8, -12.6), (-0.4, -15.0), (-0.8, -10.6), (-2.0, -7.8), (-2.4, -4.2)]), TS_GOLD_L, None)
    cv.poly(Tf([(0.8, -10.6), (2.4, -8.0), (3.4, -4.0), (0.6, -3.2)]), TS_GOLD_D, None)
    cv.polyline_outlined(Tf([(0.0, -17.8), (2.6, -13.6), (4.4, -8.4)]), TS_GOLD_L, 1.0, OUT, 0.7)
    cv.circle(*Tp(0.0, -17.8), 1.25 * hs, TS_GOLD_L, OUT, 0.9)
    g = Tp(0.0, -9.6)
    if gem_glow > 0:
        cv.glow(g[0], g[1], 3.4 * gem_glow, EMERALD, int(min(95, 55 * gem_glow)))
    cv.circle(g[0], g[1], 2.0 * hs, TS_GOLD_L, OUT, 0.85)
    cv.circle(g[0], g[1], 1.4 * hs, EMERALD, OUT, 0.6)
    cv.circle(g[0] - 0.35 * hs, g[1] - 0.4 * hs, 0.6 * hs, EMERALD_L, None)

    # ---- broad boxy crimson helm dome (square, not pointed) ----
    dome = [(-8.8, -5.6), (-7.0, -8.0), (6.4, -8.0), (8.6, -5.6), (9.0, 2.4), (7.4, 5.6),
            (-7.4, 5.6), (-9.0, 2.4)]
    cv.blob(Tf(dome), TS_RED, OUT, 1.4)
    cv.poly(Tf([(-7.4, -5.0), (-6.0, -7.0), (3.0, -7.0), (1.2, -5.2), (-6.2, -4.0)]), TS_RED_L, None)
    cv.poly(Tf([(-8.4, 1.0), (-6.6, 4.8), (-3.0, 5.0), (-5.4, 1.0)]), TS_RED_D, None)
    # gold brow band
    cv.capsule(Tp(-8.6, -3.8), Tp(8.6, -3.8), 1.05, 1.05, TS_GOLD, OUT, 0.9)
    cv.line([Tp(-7.4, -4.2), Tp(7.4, -4.2)], TS_GOLD_L, 0.5)

    # ---- dark horizontal visor + two glowing rectangular eye lenses ----
    visor = [(-7.2, -2.6), (7.8, -2.6), (8.0, 0.2), (-7.2, 0.2)]
    cv.blob(Tf(visor), "#130a10", OUT, 0.75)
    if eye_glow > 0:
        cv.glow(*Tp(4.2, -1.2), 5.6 * eye_glow, BLUE_GLOW, int(min(105, 65 * eye_glow)))
        cv.glow(*Tp(-3.2, -1.2), 4.2 * eye_glow, BLUE_GLOW, int(min(85, 50 * eye_glow)))
    for x0, x1 in ((-6.2, -0.6), (1.4, 7.4)):
        cv.poly(Tf([(x0, -1.9), (x1, -1.9), (x1, -0.3), (x0, -0.3)]), CYAN_L, OUT, 0.45)
        cv.poly(Tf([(x0 + 0.4, -1.55), (x1 - 0.4, -1.55), (x1 - 0.4, -0.75), (x0 + 0.4, -0.75)]), WHITE, None)

    # ---- FLAT gold faceplate with horizontal breathing grille (no beak!) ----
    mask = [(-6.4, 0.6), (7.8, 0.6), (8.0, 5.2), (6.2, 6.8), (-4.8, 6.8), (-6.6, 5.0)]
    cv.blob(Tf(mask), TS_GOLD, OUT, 1.25)
    cv.poly(Tf([(-5.4, 1.2), (6.8, 1.2), (6.8, 2.4), (-5.4, 2.4)]), TS_GOLD_L, None)
    cv.poly(Tf([(-5.4, 4.8), (7.0, 4.8), (5.8, 6.2), (-4.4, 6.2)]), TS_GOLD_D, None)
    for yy in (3.0, 4.1, 5.2):
        cv.line(Tf([(-4.6, yy), (6.2, yy)]), TS_GOLD_DD, 0.75)
    # central vertical crimson ridge on the faceplate
    cv.poly(Tf([(-1.0, 0.7), (1.0, 0.7), (1.0, 6.5), (-1.0, 6.5)]), TS_RED_D, OUT, 0.55)
    cv.line(Tf([(-0.45, 1.1), (-0.45, 5.9)]), TS_RED_L, 0.45)


# ---------------------------------------------------------------------------
# pauldron: oversized ivory plate with gold rim + emerald
# ---------------------------------------------------------------------------
def praetor_pauldron(cv: Canvas, cx: float, cy: float, rx: float, ry: float, deg: float = 0.0, near: bool = True):
    """Big layered ivory shoulder plate: gold-trimmed fan plate with sun relief."""
    base = IVORY if near else IVORY_D
    light = IVORY_L if near else IVORY
    dark = IVORY_D if near else IVORY_DD
    rim = TS_GOLD if near else TS_GOLD_D
    rim_l = TS_GOLD_L if near else TS_GOLD

    def P(pts):
        return tf(pts, cx, cy, deg)

    plate = [(-rx * 0.92, ry * 0.30), (-rx * 0.86, -ry * 0.42), (-rx * 0.45, -ry * 0.94), (rx * 0.25, -ry * 1.0),
             (rx * 0.82, -ry * 0.58), (rx * 1.0, ry * 0.02), (rx * 0.86, ry * 0.52), (rx * 0.2, ry * 0.64),
             (-rx * 0.58, ry * 0.62)]
    cv.blob(P(plate), base, OUT, 1.4)
    # top highlight facet
    cv.poly(P([(-rx * 0.78, -ry * 0.3), (-rx * 0.42, -ry * 0.82), (rx * 0.2, -ry * 0.86), (rx * 0.06, -ry * 0.5),
               (-rx * 0.5, -ry * 0.36)]), light, None)
    # lower shade facet
    cv.poly(P([(-rx * 0.5, ry * 0.28), (rx * 0.3, ry * 0.2), (rx * 0.8, ry * 0.36), (rx * 0.2, ry * 0.56),
               (-rx * 0.5, ry * 0.54)]), dark, None)
    # thick gold rim along the lower edge + rivets
    rim_pts = P([(-rx * 0.84, ry * 0.46), (-rx * 0.58, ry * 0.6), (rx * 0.2, ry * 0.62), (rx * 0.84, ry * 0.5)])
    cv.polyline_outlined(rim_pts, rim, 1.35, OUT, 0.75)
    cv.line(P([(-rx * 0.7, ry * 0.44), (-rx * 0.56, ry * 0.52), (rx * 0.16, ry * 0.54)]), rim_l, 0.45)
    for px_ in (-0.62, -0.2, 0.22, 0.62):
        rv = P([(rx * px_, ry * 0.55)])[0]
        rivet(cv, rv[0], rv[1], 0.5, rim_l)
    # gold edge trim on the outer (right) side
    cv.polyline_outlined(P([(rx * 0.86, -ry * 0.5), (rx * 0.99, ry * 0.0), (rx * 0.86, ry * 0.46)]), rim, 1.2, OUT, 0.7)
    # embossed gold sunburst relief
    ec = P([(rx * 0.1, -ry * 0.16)])[0]
    for k in range(8):
        a_ = deg - 90 + k * 45
        ln = ry * (0.52 if k % 2 == 0 else 0.36)
        cv.line([polar(ec, a_, 1.2), polar(ec, a_, ln)], rim, 0.85)
        cv.line([polar(ec, a_, 1.4), polar(ec, a_, ln * 0.82)], rim_l if near else rim, 0.38)
    cv.circle(ec[0], ec[1], 1.55, rim, OUT, 0.65)
    cv.circle(ec[0] - 0.2, ec[1] - 0.2, 0.8, rim_l, None)


# ---------------------------------------------------------------------------
# heavy Cataphractii leg: thick armoured greave + oversized flat boot
# ---------------------------------------------------------------------------
def draw_heavy_leg(cv: Canvas, hip, ankle, near: bool, pitch: float = 0.0, knee_bend: float = 0.0):
    c = shade_cols(near)
    # 膝关节：髋-踝中点沿垂直方向前顶 knee_bend，形成可弯曲的膝盖
    mx, my = (hip[0] + ankle[0]) * 0.5, (hip[1] + ankle[1]) * 0.5
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if nx < 0:
        nx, ny = -nx, -ny
    knee = (mx + nx * knee_bend + 0.4, my + ny * knee_bend)
    cv.capsule(hip, knee, 4.3, 3.9, c["armor"], OUT, 1.35)
    cv.capsule(knee, ankle, 3.9, 3.5, c["armor"], OUT, 1.35)
    # highlight + shadow facets
    cv.line([(hip[0] - 1.4, hip[1] + 1.0), (knee[0] - 1.4, knee[1] - 1.0)], c["armor_l"], 0.9)
    cv.line([(knee[0] + 1.2, knee[1] + 1.0), (ankle[0] + 1.2, ankle[1] - 1.0)], c["armor_d"], 0.8)
    # heavy gold knee plate
    cv.ellipse(knee[0] + 0.9, knee[1], 2.65, 2.35, c["trim"], OUT, 1.0)
    cv.ellipse(knee[0] + 0.5, knee[1] - 0.35, 1.35, 1.15, c["trim_l"], None)
    # broad flat boot
    bx, by = ankle

    def B(x, y):
        rx, ry = rot(x, y, pitch)
        return (bx + rx, by + ry)

    boot = [B(-4.2, -3.0), B(3.0, -3.2), B(5.0, -1.0), B(8.4, 0.2), B(8.6, 3.4), B(-4.4, 3.4)]
    cv.poly(boot, c["boot"], OUT, 1.35)
    cv.poly([B(-3.0, -2.3), B(2.2, -2.4), B(3.4, -0.2), B(-2.8, -0.2)], c["boot_l"], None)
    cv.line([B(-3.4, 1.8), B(7.8, 1.8)], c["trim"], 1.3)
    cv.line([B(-2.2, 1.4), B(6.6, 1.4)], c["trim_l"], 0.45)


# ---------------------------------------------------------------------------
# torso: bulky red cuirass + gold sunburst + green tabard with scripture strips
# ---------------------------------------------------------------------------
def _draw_praetor_tabard(cv: Canvas, T, sw):
    tab = [T(-5.6, 1.0), T(5.8, 1.0), T(6.6 + sw * 0.6, 7.5), T(4.6 + sw * 1.2, 13.0), T(1.8 + sw * 1.4, 16.4),
           T(-0.6 + sw * 1.2, 13.8), T(-3.0 + sw * 1.0, 16.8), T(-5.8 + sw * 0.6, 11.8), T(-6.8 + sw * 0.4, 6.0)]
    cv.poly(tab, GREEN_D, OUT, 1.3)
    inner = [T(-4.0, 2.0), T(4.4, 2.0), T(4.8 + sw * 0.6, 7.2), T(3.4 + sw * 1.0, 11.6), T(1.2 + sw * 1.2, 14.4),
             T(-0.6 + sw * 1.0, 11.8), T(-2.6 + sw * 0.8, 14.6), T(-4.6 + sw * 0.5, 10.4), T(-5.2 + sw * 0.4, 5.8)]
    cv.poly(inner, GREEN, None)
    cv.line([T(-1.2 + sw * 0.3, 4.0), T(-2.4 + sw * 0.8, 9.0), T(-2.8 + sw * 1.0, 13.4)], GREEN_DD, 0.7)
    # gold scripture strips running down the cloth
    for x0, x1 in ((-3.4, -4.0), (2.6, 3.4)):
        a = T(x0, 2.0)
        b = T(x1 + sw * 0.9, 12.6)
        cv.capsule(a, b, 1.35, 1.45, TS_GOLD, OUT, 0.95)
        cv.line([lerp_pt(a, b, 0.08), lerp_pt(a, b, 0.9)], TS_GOLD_L, 0.55)
        for t in (0.22, 0.42, 0.62, 0.8):
            c = lerp_pt(a, b, t)
            cv.line([polar(c, 90, -0.7), polar(c, 20, 0.7)], TS_GOLD_DD, 0.6)
            cv.line([polar(c, 90, -0.7), polar(c, 160, 0.7)], TS_GOLD_DD, 0.6)
    # gold zig-zag hem
    hem = [T(-6.4 + sw * 0.4, 6.6), T(-5.6 + sw * 0.6, 11.6), T(-3.0 + sw * 1.0, 16.2), T(-0.6 + sw * 1.2, 13.4),
           T(1.8 + sw * 1.4, 15.8), T(4.4 + sw * 1.2, 12.4), T(6.4 + sw * 0.6, 7.0)]
    cv.line(hem, TS_GOLD_D, 1.6)
    cv.line(hem, TS_GOLD, 1.0)
    # sun disc seal at the waist of the tabard
    e = T(0.2 + sw * 0.4, 4.4)
    cv.circle(e[0], e[1], 2.0, TS_GOLD, OUT, 0.85)
    cv.circle(e[0], e[1], 1.15, TS_RED_D, None)
    cv.circle(e[0], e[1], 0.55, EMERALD, None)


def draw_praetor_torso(cv: Canvas, T, tab_sway=0.0, emblem_glow=1.0):
    sw = tab_sway
    _draw_praetor_tabard(cv, T, sw)

    # ---- pelvis ----
    cv.blob([T(-9.0, -2.4), T(0.0, -3.6), T(8.6, -2.4), T(9.6, 2.4), T(3.0, 4.4), T(-6.6, 4.0), T(-10.0, 1.2)],
            TS_RED_D, OUT, 1.35)
    cv.blob([T(-6.8, -1.2), T(1.0, -2.2), T(7.4, -1.0), T(6.8, 1.5), T(-0.2, 2.0), T(-7.2, 1.2)], TS_RED, None)

    # ---- bulky Cataphractii cuirass ----
    torso = [T(-13.2, -14.2), T(-3.0, -17.2), T(8.0, -15.8), T(14.0, -10.4), T(13.6, -2.6), T(9.2, 1.2),
             T(-1.2, 1.8), T(-9.6, -0.2), T(-13.8, -5.6), T(-14.4, -10.2)]
    cv.blob(torso, TS_RED, OUT, 1.45)
    cv.blob([T(-10.8, -3.6), T(-1.2, -2.0), T(10.0, -3.4), T(9.6, 0.8), T(-1.2, 1.2), T(-9.8, -0.2)], TS_RED_D, None)
    cv.blob([T(-10.6, -13.0), T(-3.0, -15.8), T(4.2, -14.8), T(1.8, -11.8), T(-6.0, -10.0), T(-11.0, -8.2)], TS_RED_L, None)
    cv.blob([T(-9.4, -13.4), T(-3.4, -15.2), T(0.2, -14.6), T(-2.2, -12.8), T(-6.8, -11.0)], TS_RED_LL, None)

    # gold abdominal bands
    for yy, wd in ((-3.4, 1.6), (-0.4, 1.5)):
        band = [T(-10.2, yy - 0.4), T(-0.6, yy + 0.8), T(10.2, yy - 0.5)]
        cv.line(band, TS_GOLD_D, wd)
        cv.line([T(-9.6, yy - 0.6), T(-0.6, yy + 0.5), T(9.6, yy - 0.7)], TS_GOLD, wd * 0.62)
        cv.line([T(-8.2, yy - 0.9), T(-0.8, yy - 0.05)], TS_GOLD_L, 0.45)

    # ---- heavy gold gorget ----
    coll = [T(-10.0, -14.8), T(-0.8, -17.8), T(9.8, -15.2), T(8.8, -12.4), T(-0.8, -14.4), T(-9.0, -12.2)]
    cv.poly(coll, TS_GOLD, OUT, 1.2)
    cv.line([T(-7.8, -14.0), T(-0.8, -16.4), T(7.8, -14.2)], TS_GOLD_L, 0.8)
    cv.line([T(-6.8, -12.8), T(-0.8, -15.0), T(7.0, -13.0)], TS_GOLD_D, 0.55)

    # ---- gold sunburst chest emblem with ruby core ----
    m = T(5.2, -9.6)
    for k in range(10):
        a = -90 + k * 36 + lean_deg(T)
        r_in, r_out = 2.7, (5.9 if k % 2 == 0 else 4.6)
        base_l = polar(m, a - 13, r_in)
        base_r = polar(m, a + 13, r_in)
        tip_p = polar(m, a, r_out)
        cv.poly([base_l, tip_p, base_r], TS_GOLD if k % 2 == 0 else TS_GOLD_D, OUT, 0.65)
    cv.circle(m[0], m[1], 2.9, TS_GOLD, OUT, 0.95)
    cv.circle(m[0] - 0.15, m[1] - 0.15, 2.25, TS_GOLD_L, None)
    cv.circle(m[0], m[1], 1.9, TS_GOLD, None)
    cv.circle(m[0], m[1], 1.35, TS_RED_L, OUT, 0.65)
    if emblem_glow > 0:
        cv.glow(m[0], m[1], 3.8 * emblem_glow, BLUE_GLOW, int(min(90, 52 * emblem_glow)))
    cv.circle(m[0] - 0.35, m[1] - 0.4, 0.5, WHITE, None)

    # ---- gold belt with ruby buckle ----
    belt = [T(-9.8, -2.4), T(0.0, -3.2), T(10.0, -2.2), T(9.8, 1.6), T(0.2, 2.4), T(-10.0, 1.4)]
    cv.poly(belt, TS_GOLD_D, OUT, 1.15)
    cv.poly([T(-9.2, -1.9), T(0.0, -2.6), T(9.3, -1.7), T(9.2, 0.5), T(0.0, 1.2), T(-9.4, 0.5)], TS_GOLD, None)
    cv.line([T(-6.0, -1.4), T(-1.2, -1.8)], TS_GOLD_L, 0.7)
    b = T(2.8, 0.0)
    cv.circle(b[0], b[1], 2.8, TS_GOLD_L, OUT, 1.1)
    cv.circle(b[0], b[1], 1.8, TS_GOLD_D, OUT, 0.7)
    cv.circle(b[0], b[1], 1.15, TS_RED_L, OUT, 0.5)
    cv.circle(b[0] - 0.3, b[1] - 0.3, 0.44, WHITE, None)


def lean_deg(T) -> float:
    # helper: recover the lean angle from the closure-free T by probing a unit vector
    ox, oy = T(0.0, 0.0)
    ax, ay = T(0.0, -1.0)
    return math.degrees(math.atan2(ax - ox, -(ay - oy)))


# ---------------------------------------------------------------------------
# khopesh-glaive: long steel pole + big curved hook blade + spear butt
# ---------------------------------------------------------------------------
def draw_praetor_glaive(cv: Canvas, hand, ang, l_top=30.0, l_bot=12.5, blade_len=23.0, glow=0.75):
    top = polar(hand, ang, l_top)
    butt = polar(hand, ang + 180, l_bot)

    # ---- shaft ----
    cv.capsule(butt, top, 1.55, 1.35, TS_STEEL, OUT, 1.25)
    cv.line([polar(butt, ang - 60, 0.35), polar(top, ang + 180 - 60, 0.35)], TS_STEEL_L, 0.65)
    cv.line([polar(butt, ang + 60, 0.35), polar(top, ang + 180 + 60, 0.35)], TS_STEEL_D, 0.5)
    for t in (0.16, 0.40, 0.64, 0.86):
        c = lerp_pt(butt, top, t)
        cv.capsule(polar(c, ang + 90, 1.45), polar(c, ang - 90, 1.45), 0.6, 0.6, TS_GOLD, OUT, 0.55)
        cv.line([polar(polar(c, ang + 90, 1.0), ang - 70, 0.0), polar(polar(c, ang - 90, 0.9), ang - 70, 0.0)], TS_GOLD_L, 0.4)

    # ---- spear butt ----
    btip = polar(butt, ang + 180, 3.6)
    cv.poly([polar(butt, ang + 90, 1.25), btip, polar(butt, ang - 90, 1.25)], TS_STEEL, OUT, 1.0)
    cv.line([polar(butt, ang + 180, 0.6), polar(butt, ang + 180, 2.6)], TS_STEEL_L, 0.5)

    # ---- gold socket under the blade ----
    cv.capsule(polar(top, ang + 180, 3.6), polar(top, ang, 0.6), 1.7, 1.45, TS_GOLD, OUT, 1.05)
    cv.line([polar(polar(top, ang + 180, 2.8), ang + 90, 0.8), polar(top, ang + 90, 0.5)], TS_GOLD_L, 0.5)

    # ---- curved hook blade (khopesh profile, steel with gold spine) ----
    Lb = blade_len
    K = ts_parts._khopesh_local(Lb=Lb, Rc=0.37 * Lb, theta_deg=62.0)
    root = polar(top, ang, 0.6)
    bang = ang + 6.0

    def W(p):
        rx, ry = rot(p[0], p[1], bang)
        return (root[0] + rx, root[1] + ry)

    edge = [W(p) for p in K["edge"]]
    bevel = [W(p) for p in K["bevel"]]
    spine = [W(p) for p in K["spine"]]
    mid = [W(p) for p in K["mid"]]
    us = K["u"]

    if glow > 0.2:
        bp = mid[int(len(mid) * 0.66)]
        cv.glow(bp[0], bp[1], 6.4, BLUE_GLOW, int(min(85, 44 * glow)))

    cv.poly(edge + spine[::-1], TS_STEEL, OUT, 1.35)
    ridge = [lerp_pt(mid[i], spine[i], -0.15) for i in range(len(us))]
    cv.poly(ridge + spine[::-1], TS_STEEL_D, None)
    cv.line(ridge, TS_STEEL_DD, 0.45)
    cv.poly(edge + bevel[::-1], TS_STEEL_L, None)
    gi = [i for i, u in enumerate(us) if 0.34 <= u <= 0.9]
    if len(gi) >= 2:
        cv.line([edge[i] for i in gi], "#f6fbff", 0.62)
    cv.line(bevel, TS_STEEL_DD, 0.5)
    si = [i for i, u in enumerate(us) if u <= 0.36]
    cv.polyline_outlined([spine[i] for i in si], TS_GOLD, 1.35, OUT, 0.7)
    cv.line([spine[i] for i in si[:-1]], TS_GOLD_L, 0.42)
    # psychic rune along the belly
    ri = [i for i, u in enumerate(us) if 0.42 <= u <= 0.93]
    rune = []
    for j, i in enumerate(ri):
        p = lerp_pt(mid[i], edge[i], 0.42)
        off = 0.55 * (1 if j % 2 == 0 else -1) * (1 if 0 < j < len(ri) - 1 else 0.3)
        rx_, ry_ = rot(0, off, bang)
        rune.append((p[0] + rx_, p[1] + ry_))
    if glow > 0.35 and len(rune) > 1:
        cv.glow_line(rune, CYAN, 1.5, int(min(150, 85 * glow)))
    cv.polyline_outlined(rune, CYAN if glow > 0.5 else CYAN_D, 0.85, None, 0.0)
    cv.line(rune, CYAN_L if glow > 0.6 else CYAN, 0.42)
    if glow > 0.5:
        tp = edge[-1]
        spark(cv, tp[0], tp[1], 1.5, CYAN_L if glow > 0.85 else GOLD_L, WHITE, outline=None)


# ---------------------------------------------------------------------------
# chainsword (千子配色：钢刃 + 金护手 + 红握柄 + 灵能符文)
# ---------------------------------------------------------------------------
def draw_ts_chainsword(cv: Canvas, hand, ang, length=34.0, glow=0.8, scale=1.0):
    """真正的动力锯：细长钢刃 + 环绕链轨与明显锯齿 + 机匣排气口。"""
    L = length * scale
    Wd = 6.6 * scale
    if glow > 0:
        mid = polar(hand, ang, L * 0.6)
        cv.glow(mid[0], mid[1], L * 0.5, CYAN, int(38 * glow), ry=Wd * 1.7, deg=ang)

    def P(x, y):
        return vadd(hand, rot(x, y, ang))

    # grip (red) + gold pommel
    cv.capsule(polar(hand, ang, -4.6 * scale), polar(hand, ang, 2.4 * scale), 1.6 * scale, 1.6 * scale, TS_RED_D, OUT, 1.05)
    cv.line([polar(hand, ang, -3.4 * scale), polar(hand, ang, 0.6 * scale)], TS_RED, 0.6 * scale)
    cv.circle(*polar(hand, ang, -4.6 * scale), 1.6 * scale, TS_GOLD, OUT, 0.9)
    # gold crossguard
    pa = ang + 90
    g1 = polar(hand, pa, Wd * 1.0)
    g2 = polar(hand, pa, -Wd * 1.0)
    cv.capsule(g1, g2, 1.6 * scale, 1.6 * scale, TS_GOLD, OUT, 1.1)
    cv.line([polar(g1, ang + 180, 0.4), polar(g2, ang + 180, 0.4)], TS_GOLD_L, 0.5 * scale)
    cv.circle(hand[0], hand[1], 1.5 * scale, TS_GOLD_L, OUT, 0.85)

    b0 = 2.4 * scale
    # engine housing / motor block at the blade root (with exhaust vents)
    housing = [(b0 - 0.5, -Wd * 0.62), (b0 + 4.6 * scale, -Wd * 0.66), (b0 + 5.4 * scale, -Wd * 0.2),
               (b0 + 5.4 * scale, Wd * 0.5), (b0 + 4.4 * scale, Wd * 0.72), (b0 - 0.5, Wd * 0.66)]
    cv.poly([P(x, y) for x, y in housing], TS_RED_D, OUT, 1.15)
    cv.poly([P(x, y) for x, y in [(b0 + 0.2, -Wd * 0.5), (b0 + 4.2 * scale, -Wd * 0.52), (b0 + 4.6 * scale, -Wd * 0.2), (b0 + 0.4, -Wd * 0.16)]], TS_RED, None)
    for vx in (1.4, 2.6, 3.8):
        cv.line([P(b0 + vx * scale, -Wd * 0.42), P(b0 + vx * scale, Wd * 0.42)], TS_GOLD_D, 0.6 * scale)
    cv.circle(*P(b0 + 4.7 * scale, Wd * 0.1), 0.9 * scale, CYAN, OUT, 0.5)

    # wide steel blade body
    body = [(b0 + 4.0 * scale, -Wd * 0.5), (L * 0.6, -Wd * 0.5), (L * 0.86, -Wd * 0.3),
            (L, Wd * 0.02), (L * 0.84, Wd * 0.3), (L * 0.5, Wd * 0.42), (b0 + 4.0 * scale, Wd * 0.42)]
    cv.poly([P(x, y) for x, y in body], TS_STEEL, OUT, 1.2)
    cv.poly([P(x, y) for x, y in [(b0 + 4.6 * scale, -Wd * 0.32), (L * 0.58, -Wd * 0.34), (L * 0.82, -Wd * 0.16),
                                   (L * 0.9, Wd * 0.0), (L * 0.6, Wd * 0.06), (b0 + 5.0 * scale, Wd * 0.1)]], TS_STEEL_L, None)
    # central fuller groove
    cv.line([P(b0 + 5.0 * scale, -Wd * 0.04), P(L * 0.82, -Wd * 0.02)], TS_STEEL_D, 0.8 * scale)

    # chain track band along the cutting (+y) edge
    track = [(b0 + 4.0 * scale, Wd * 0.42), (L * 0.5, Wd * 0.42), (L * 0.84, Wd * 0.3), (L, Wd * 0.02),
             (L * 0.96, Wd * 0.2), (L * 0.82, Wd * 0.5), (L * 0.5, Wd * 0.62), (b0 + 4.0 * scale, Wd * 0.62)]
    cv.poly([P(x, y) for x, y in track], "#465264", OUT, 0.9)
    cv.line([P(b0 + 4.4 * scale, Wd * 0.5), P(L * 0.82, Wd * 0.4)], TS_STEEL_L, 0.5 * scale)
    # prominent chain teeth around the track (fewer, bigger, clearer spacing)
    n = 7
    for i in range(n):
        t0 = b0 + 4.2 * scale + (L * 0.9 - b0 - 4.2 * scale) * i / n
        t1 = b0 + 4.2 * scale + (L * 0.9 - b0 - 4.2 * scale) * (i + 0.5) / n
        t2 = b0 + 4.2 * scale + (L * 0.9 - b0 - 4.2 * scale) * (i + 1) / n
        yb = Wd * 0.6
        tooth = [(t0, yb), (t1, yb + Wd * 0.62), (t2, yb)]
        cv.poly([P(x, y) for x, y in tooth], TS_STEEL_L if i % 2 == 0 else TS_STEEL, OUT, 0.85)
    # teeth along the spine (-y) near the tip
    for i in range(3):
        t0 = L * 0.6 + (L * 0.3) * i / 3
        t1 = L * 0.6 + (L * 0.3) * (i + 0.5) / 3
        t2 = L * 0.6 + (L * 0.3) * (i + 1) / 3
        tooth = [(t0, -Wd * 0.46), (t1, -Wd * 0.78), (t2, -Wd * 0.4)]
        cv.poly([P(x, y) for x, y in tooth], TS_STEEL, OUT, 0.7)
    # psychic rune glow along the fuller
    cv.line([P(b0 + 5.2 * scale, -Wd * 0.04), P(L * 0.8, -Wd * 0.02)], CYAN_D, 0.5 * scale)
    if glow > 0.4:
        spark(cv, *P(L * 0.98, Wd * 0.05), 1.4 * scale, CYAN_L, WHITE, deg=ang, outline=None)


# ---------------------------------------------------------------------------
# main draw
# ---------------------------------------------------------------------------
def draw_ts_captain(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    head_dx = pose.get("head_dx", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (1.6, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (-1.8, 0.0, 0.0))
    near_knee = pose.get("near_knee", 0.8)
    far_knee = pose.get("far_knee", 0.8)
    hand = pose.get("hand", (48.5, 46.5))
    far_hand = pose.get("far_hand", (18.0, 40.0))
    glaive_ang = pose.get("glaive_ang", -87.0)
    glaive_len = pose.get("glaive_len", 30.0)
    glaive_glow = pose.get("glaive_glow", 0.75)
    show_glaive = pose.get("show_glaive", True)
    psi_size = pose.get("psi_size", 0.0)
    psi_phase = pose.get("psi_phase", 0.0)
    cape_sway = pose.get("cape_sway", 0.0)
    cape_lift = pose.get("cape_lift", 0.0)
    tab_sway = pose.get("tab_sway", 0.0)
    eye_glow = pose.get("eye_glow", 1.0)
    gem_glow = pose.get("gem_glow", eye_glow)
    emblem_glow = pose.get("emblem_glow", eye_glow)

    fit_s = pose.get("fit_scale", FIT)
    fit_ox = pose.get("fit_ox", 0.0)
    fit_oy = pose.get("fit_oy", 0.0)
    cv.set_base_transform(GRID / 2.0 + fit_ox, GRID - 1.0 + fit_oy, 0.0, W / 2.0, H - 1.0, fit_s)

    gt = pose.get("gt")
    if gt:
        if len(gt) == 5:
            tx_, ty_, ang_, pvx_, pvy_ = gt
            cv.set_transform(tx_, ty_, ang_, pvx_, pvy_, fit_s)
        else:
            cv.set_transform(*gt)

    # ---------- permanent rune aura / levitation shadow on the ground ----------
    # 接地阴影（始终绘制，压住悬浮感）
    cv.ellipse(31.5, 63.0, 13.5, 4.2, (10, 8, 15, 120), None)
    aura = pose.get("aura", 0.0)
    if aura > 0.0:
        cv.ellipse(31.5, 62.8, 15.0, 5.0, None, CYAN, 0.8 * aura)
        cv.ellipse(31.5, 62.8, 11.0, 3.6, None, TS_GOLD_L, 0.6 * aura)
    if pose.get("float_shadow", 0.0) > 0.0:
        cv.ellipse(31.5, 63.0, 13.0 * pose["float_shadow"], 4.2 * pose["float_shadow"], "#0a0610", None)

    # ---------- behind-character slash trail / glow ----------
    if pose.get("slash"):
        for sl in pose["slash"]:
            slash_arc(cv, sl["cx"], sl["cy"], sl["rx"], sl["ry"], sl["a0"], sl["a1"],
                      width=sl.get("w", 3.6), deg=sl.get("deg", 0.0),
                      color=sl.get("color", FIRE_L), core=sl.get("core", WHITE),
                      alpha=sl.get("alpha", 200))
    if pose.get("back_glow"):
        g = pose["back_glow"]
        cv.glow(g[0], g[1], g[2], g[3] if len(g) > 3 else BLUE_GLOW, g[4] if len(g) > 4 else 70)

    pelvis = (31.5 + bx, 43.5 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # ---------- green cloak behind everything ----------
    draw_ts_cape(cv, pelvis, lean, cape_sway, cape_lift, length=pose.get("cape_len", 16.2),
                 base=GREEN_D, light=GREEN, dark=GREEN_DD, gold=TS_GOLD, gold_l=TS_GOLD_L)

    # ---------- far leg ----------
    far_hip = T(-2.6, 0.0)
    far_ankle = (28.6 + far_dx + bx * 0.4, ANKLE_Y - far_lift)
    draw_heavy_leg(cv, far_hip, far_ankle, near=False, pitch=far_pitch, knee_bend=far_knee)

    # ---------- torso + tabard ----------
    draw_praetor_torso(cv, T, tab_sway, emblem_glow=emblem_glow)

    # ---------- near leg ----------
    near_hip = T(2.6, -0.2)
    near_ankle = (36.6 + near_dx + bx * 0.4, ANKLE_Y - near_lift)
    draw_heavy_leg(cv, near_hip, near_ankle, near=True, pitch=near_pitch, knee_bend=near_knee)

    # ---------- head: hood + golden horned crown helmet ----------
    hc = T(2.6, -25.5)
    hc = (hc[0] + head_dx, hc[1] + head_nod)
    draw_praetor_helmet(cv, hc, tilt=head_tilt + lean * 0.55, eye_glow=eye_glow, gem_glow=gem_glow, hs=0.82)

    hide_orb = pose.get("hide_orb", False)      # 近战：无法球
    hide_sword = pose.get("hide_sword", False)  # 远程：不拿刀
    two_handed = pose.get("two_handed", False)  # 近战：双手握刀
    hx_, hy_ = hand[0] + bx, hand[1] + bob

    # ---------- far arm ----------
    far_sh = T(-8.8, -12.4)
    if two_handed:
        fh = (hx_ - 3.2, hy_ - 1.2)             # 副手也握刀柄
    else:
        fh = (far_hand[0] + bx - 8.6, far_hand[1] + bob - 4.0)
    draw_ts_arm(cv, far_sh, fh, near=False, bend=pose.get("far_bend", 1), fist=True, l1=6.6, l2=6.6)
    praetor_pauldron(cv, far_sh[0] - 2.2, far_sh[1] - 1.0, 7.8, 5.8, deg=lean + 14.0, near=False)
    if not hide_orb and psi_size > 0.05:
        psi_flame(cv, fh[0] - 1.2, fh[1] - 4.2, size=psi_size, phase=psi_phase, glow=0.85, sway=cape_sway * 0.4)

    # ---------- chainsword in the near hand ----------
    if show_glaive and not hide_sword:
        draw_ts_chainsword(cv, (hx_, hy_), glaive_ang, length=glaive_len * 1.1, glow=glaive_glow)

    # ---------- near arm + huge ivory pauldron ----------
    near_sh = T(12.0, -12.6)
    if hide_sword:
        nh = (fh[0] + 2.4, fh[1] + 1.4)         # 远程：主手也凑向法球吟唱
    else:
        nh = (hx_, hy_)
    draw_ts_arm(cv, near_sh, nh, near=True, bend=pose.get("near_bend", 1), fist=False, l1=6.6, l2=6.6)
    praetor_pauldron(cv, near_sh[0] + 2.4, near_sh[1] - 1.6, 9.2, 6.6, deg=lean + pose.get("pauldron_deg", -16.0), near=True)

    # ---------- brace shield (hurt) ----------
    sh = pose.get("shield", 0.0)
    if sh > 0.0:
        arc = arc_pts(43.5, 38.0, 14.0, 20.0, -76, 76, 18)
        cv.glow_line(arc, CYAN, 4.0 * sh, int(120 * sh))
        cv.polyline_outlined(arc, CYAN_L, 1.8 * sh, CYAN, 0.8)
        cv.line(arc_pts(43.5, 38.0, 11.0, 16.0, -60, 60, 14), TS_GOLD_L, 0.8 * sh)

    # ---------- screen-space FX ----------
    draw_screen_fx(cv, pose.get("screen_fx"))


# ---------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------
def idle_poses():
    """Commanding guard stance: glaive planted, warp fire burning in the off hand."""
    n = 8
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        b = math.sin(t)
        pulse = 0.5 - 0.5 * math.cos(t)
        out.append(dict(
            bob=-0.3 * pulse, lean=0.0 + 0.3 * b,
            near=(1.0, 0.0, 0.0), far=(-1.2, 0.0, 0.0),
            hand=(43.0 + 0.2 * b, 49.0 - 0.2 * pulse),
            far_hand=(18.0 + 0.25 * b, 40.0 - 0.4 * pulse), far_bend=1,
            glaive_ang=30.0 + 1.2 * b, glaive_glow=0.82 + 0.14 * pulse, glaive_len=26.0,
            psi_size=0.86 + 0.14 * pulse, psi_phase=t * 2.0,
            cape_sway=[0.0, 0.3, 0.6, 0.35, 0.0, -0.25, -0.5, -0.25][i],
            cape_lift=[0.05, 0.12, 0.25, 0.12, 0.05, 0.08, 0.16, 0.08][i],
            tab_sway=[0.0, 0.18, 0.35, 0.18, 0.0, -0.15, -0.3, -0.15][i],
            head_tilt=[-3.0, -3.5, -4.0, -3.5, -3.0, -3.4, -3.8, -3.4][i],
            head_nod=[0.0, 0.12, 0.0, 0.12, 0.0, 0.1, 0.0, 0.1][i],
            eye_glow=[1.05, 1.12, 1.22, 1.12, 1.05, 1.1, 1.18, 1.1][i],
            gem_glow=[1.05, 1.15, 1.28, 1.15, 1.05, 1.12, 1.22, 1.1][i],
            emblem_glow=[1.0, 1.08, 1.18, 1.08, 1.0, 1.06, 1.14, 1.05][i],
            aura=0.4 + 0.15 * pulse,
        ))
    for d in out:
        d["hide_orb"] = True            # 近战待机：只拿刀
    return out


def idle_ranged_poses():
    out = idle_poses()
    for d in out:
        d["hide_orb"] = False
        d["hide_sword"] = True          # 远程待机：只拿法球
    return out


def _gait_leg(p, stride=5.2):
    """单腿步态相位 p∈[0,1)：支撑期脚贴地后移、摆动期提膝前迈。
    返回 (踝前后偏移, 抬脚高度, 膝前顶量, 脚掌俯仰)。"""
    if p < 0.55:
        u = p / 0.55
        dx = stride * (1.0 - 2.0 * u)                 # 脚跟着地(+stride) → 蹬离(-stride)
        lift = 0.0
        knee = 1.0 + 2.6 * math.exp(-((u - 0.06) / 0.13) ** 2)  # 落脚瞬间屈膝缓冲
        pitch = -7.0 * (1.0 - u)                       # 跟着地 → 放平
        return dx, lift, knee, pitch
    u = (p - 0.55) / 0.45
    sm = u * u * (3.0 - 2.0 * u)
    dx = -stride + 2.0 * stride * sm                   # 前迈（平滑）
    lift = 3.8 * math.sin(math.pi * u)                 # 摆动中期抬脚最高
    knee = 1.0 + 4.8 * math.sin(math.pi * u)           # 摆动中期屈膝最大
    pitch = -12.0 * math.sin(math.pi * u)              # 摆动时脚尖下垂
    return dx, lift, knee, pitch


def walk_poses():
    """重甲英雄步态 v3：落脚一帧脆沉+保持、慢起；脚掌俯仰/屈膝；上半身大幅滞后随动。"""
    n = 12
    bob_map = [2.9, 2.1, 0.5, -0.6]      # 落脚脆沉并保持 → 支撑中期慢起
    out = []
    for i in range(n):
        t = i / float(n)
        ndx, nlift, nknee, npitch = _gait_leg(t, stride=7.2)
        fdx, flift, fknee, fpitch = _gait_leg((t + 0.5) % 1.0, stride=7.2)
        dc = min(i % 6, 6 - (i % 6))      # 距最近落脚帧 0..3
        bob = bob_map[dc]
        swing = math.sin(2 * math.pi * t)
        weapon_lag = math.sin(2 * math.pi * t - 0.7)
        cape_lag = math.sin(2 * math.pi * t - 1.1)
        out.append(dict(
            bob=bob, lean=1.2 + 0.4 * math.sin(2 * math.pi * t + 0.4),
            near=(ndx, nlift, npitch), far=(fdx, flift, fpitch),
            near_knee=nknee, far_knee=fknee,
            hand=(43.0 - 1.2 * weapon_lag, 49.0 + 0.6 * bob),
            far_hand=(18.0 - 3.2 * swing, 40.0 - 1.4 * swing), far_bend=1,
            glaive_ang=30.0 + 2.5 * weapon_lag, glaive_glow=0.84, glaive_len=26.0,
            psi_size=0.82 + 0.06 * math.sin(4 * math.pi * t), psi_phase=t * 4 * math.pi,
            cape_sway=-3.6 * cape_lag, cape_lift=0.5 + 0.5 * abs(cape_lag), cape_len=16.4,
            tab_sway=-2.0 * weapon_lag,
            head_tilt=-2.5 + 0.6 * math.sin(2 * math.pi * t - 0.4), head_nod=0.5 * max(0.0, math.cos(4 * math.pi * t)),
            eye_glow=1.1, gem_glow=1.12, emblem_glow=1.05,
            aura=0.0,
        ))
    for d in out:
        d["hide_orb"] = True            # 近战行走：只拿刀
    return out


def walk_ranged_poses():
    out = walk_poses()
    for d in out:
        d["hide_orb"] = False
        d["hide_sword"] = True          # 远程行走：只拿法球
    return out


def attack_poses():
    """Full-body torque + wide horizontal glaive sweep + warp wave (impact f4)."""
    defs = [
        # f0: coil back, glaive drawn across the body, cape flares
        dict(bx=-1.4, bob=0.8, lean=-8.5, fit_scale=0.86, fit_ox=1.0,
             near=(-3.0, 0.0, 0.0), far=(-4.0, 0.0, 6.0),
             hand=(31.0, 30.5), far_hand=(17.0, 35.0),
             glaive_ang=-138.0, glaive_glow=1.02, glaive_len=25.0, psi_size=1.0, psi_phase=0.4,
             cape_sway=-2.4, cape_lift=1.4, tab_sway=-1.8, head_tilt=4.5, head_nod=-0.5,
             eye_glow=1.28, gem_glow=1.3, emblem_glow=1.25, aura=0.8,
             slash=[dict(cx=40.0, cy=34.0, rx=21.0, ry=22.0, a0=-178, a1=-142, w=2.4, color=PSI_FIRE_L, core=WHITE)]),
        # f1: deeper wind-up, weight on back foot
        dict(bx=-1.9, bob=1.2, lean=-11.0, fit_scale=0.86, fit_ox=1.2,
             near=(-4.0, 0.0, 0.0), far=(-4.8, 0.0, 8.0),
             hand=(27.5, 28.0), far_hand=(14.5, 32.5),
             glaive_ang=-152.0, glaive_glow=1.1, glaive_len=24.0, psi_size=1.15, psi_phase=0.8,
             cape_sway=-3.0, cape_lift=1.8, tab_sway=-2.2, head_tilt=6.0, head_nod=-0.6,
             eye_glow=1.35, gem_glow=1.4, emblem_glow=1.32, aura=0.9),
        # f2: torso drives around, blade begins wide horizontal arc
        dict(bx=0.2, bob=0.0, lean=2.0, fit_scale=0.86,
             near=(2.0, 0.0, -4.0), far=(-4.2, 0.4, 10.0),
             hand=(38.0, 26.0), far_hand=(16.0, 33.0),
             glaive_ang=-82.0, glaive_glow=1.2, glaive_len=25.0, psi_size=1.3, psi_phase=1.2,
             cape_sway=1.0, cape_lift=1.5, tab_sway=1.4, head_tilt=-2.0, head_nod=0.1,
             eye_glow=1.42, gem_glow=1.5, emblem_glow=1.42, aura=0.85,
             slash=[dict(cx=42.0, cy=36.0, rx=24.0, ry=26.0, a0=-160, a1=-78, w=6.0, color=PSI_FIRE_L, core=WHITE)]),
        # f3: sweeping cleave across the front
        dict(bx=1.6, bob=0.4, lean=8.0, fit_scale=0.86,
             near=(5.0, 0.0, -6.0), far=(-5.0, 0.4, 14.0),
             hand=(49.0, 31.0), far_hand=(18.0, 34.5),
             glaive_ang=-12.0, glaive_glow=1.3, glaive_len=21.0, psi_size=1.35, psi_phase=1.6,
             cape_sway=2.8, cape_lift=1.9, tab_sway=2.5, head_tilt=-5.5, head_nod=0.4,
             eye_glow=1.48, gem_glow=1.55, emblem_glow=1.5, aura=0.8,
             slash=[dict(cx=43.0, cy=37.0, rx=24.0, ry=27.0, a0=-100, a1=14, w=7.0, color=PSI_FIRE_L, core=WHITE),
                    dict(cx=43.0, cy=37.0, rx=19.0, ry=21.0, a0=-90, a1=10, w=2.4, color=WHITE, core=WHITE, alpha=220)]),
        # f4: IMPACT - full extension, warp wave + ring + sparks
        dict(bx=2.4, bob=0.9, lean=12.0, fit_scale=0.86,
             near=(6.0, 0.0, 0.0), far=(-5.4, 0.3, 17.0),
             hand=(51.5, 36.5), far_hand=(20.0, 36.0),
             glaive_ang=38.0, glaive_glow=1.4, glaive_len=25.0, psi_size=1.25, psi_phase=2.0,
             cape_sway=3.4, cape_lift=2.2, tab_sway=3.2, head_tilt=-8.0, head_nod=0.7,
             eye_glow=1.55, gem_glow=1.6, emblem_glow=1.58, aura=0.9,
             slash=[dict(cx=43.0, cy=37.5, rx=23.0, ry=25.0, a0=-30, a1=52, w=6.2, color=PSI_FIRE_L, core=WHITE)],
             screen_fx=[("ring", 57.0, 48.0, 7.0, PSI_FIRE_L, 2.0, 170, 18),
                        ("spark", 61.0, 45.0, 2.4, PSI_FIRE_L, 12), ("spark", 55.0, 56.0, 1.9, PSI_FIRE_L, 28),
                        ("spark", 62.0, 38.0, 1.6, CYAN_L, 18), ("spark", 51.0, 52.0, 1.5, PSI_FIRE, 20)]),
        # f5: heavy follow-through low, blade dragging forward
        dict(bx=1.8, bob=0.8, lean=9.0, fit_scale=0.86,
             near=(4.4, 0.0, 0.0), far=(-4.4, 0.2, 11.0),
             hand=(47.0, 41.5), far_hand=(19.0, 36.8),
             glaive_ang=62.0, glaive_glow=1.05, glaive_len=25.0, psi_size=1.0, psi_phase=2.5,
             cape_sway=2.2, cape_lift=1.3, tab_sway=2.0, head_tilt=-4.5, head_nod=0.5,
             eye_glow=1.32, gem_glow=1.36, emblem_glow=1.3, aura=0.75,
             slash=[dict(cx=43.0, cy=38.0, rx=20.0, ry=22.0, a0=24, a1=66, w=2.2, color=PSI_FIRE, core=PSI_FIRE_L)],
             screen_fx=[("spark", 56.0, 52.0, 1.6, PSI_FIRE_L, 20)]),
        # f6: recover, raise the glaive back to vertical
        dict(bx=0.6, bob=0.4, lean=3.5, fit_scale=0.86,
             near=(2.6, 0.0, 0.0), far=(-3.2, 0.0, 4.0),
             hand=(46.5, 41.0), far_hand=(19.5, 36.4),
             glaive_ang=6.0, glaive_glow=0.92, glaive_len=26.0, psi_size=0.9, psi_phase=3.0,
             cape_sway=1.1, cape_lift=0.6, tab_sway=1.0, head_tilt=-1.8, head_nod=0.2,
             eye_glow=1.18, gem_glow=1.2, emblem_glow=1.15, aura=0.65),
        # f7: settle into guard
        dict(bx=0.0, bob=0.0, lean=0.6, fit_scale=0.86,
             near=(1.0, 0.0, 0.0), far=(-1.2, 0.0, 0.0),
             hand=(43.0, 49.0), far_hand=(18.0, 40.0),
             glaive_ang=30.0, glaive_glow=0.85, glaive_len=26.0, psi_size=0.86, psi_phase=3.4,
             cape_sway=0.3, cape_lift=0.15, tab_sway=0.2, head_tilt=-0.5, head_nod=0.1,
             eye_glow=1.08, gem_glow=1.1, emblem_glow=1.05, aura=0.6),
    ]
    for d in defs:                       # 近战：双手握刀、无法球
        d["hide_orb"] = True
        d["two_handed"] = True
    return defs


def hurt_poses():
    """Unflinching praetor: plants the glaive and raises a psychic ward, no stagger."""
    defs = [
        dict(bx=-0.4, bob=0.2, lean=-3.5, fit_ox=0.6,
             near=(0.8, 0.0, 0.0), far=(-2.5, 0.0, 0.0),
             hand=(48.0, 41.5), far_hand=(20.5, 36.0),
             glaive_ang=-90.0, glaive_glow=1.1, glaive_len=30.5, psi_size=0.9, psi_phase=0.4,
             cape_sway=-0.8, cape_lift=0.8, tab_sway=-0.5, head_tilt=4.5, head_nod=-0.2,
             eye_glow=1.3, gem_glow=1.4, emblem_glow=1.4, aura=1.0, shield=0.85,
             screen_fx=[("hit", 51.0, 34.0, 5.0), ("spark", 54.0, 27.0, 1.8, CYAN_L, 15)]),
        dict(bx=-0.6, bob=0.3, lean=-4.8, fit_ox=0.8,
             near=(0.4, 0.0, 0.0), far=(-3.0, 0.0, 0.0),
             hand=(48.0, 42.0), far_hand=(20.8, 36.0),
             glaive_ang=-90.0, glaive_glow=1.2, glaive_len=30.5, psi_size=0.95, psi_phase=0.8,
             cape_sway=-1.2, cape_lift=1.0, tab_sway=-0.7, head_tilt=6.0, head_nod=0.6,
             eye_glow=1.4, gem_glow=1.5, emblem_glow=1.5, aura=1.0, shield=1.0,
             screen_fx=[("hit", 48.0, 30.0, 2.6)]),
        dict(bx=-0.2, bob=0.2, lean=-2.0,
             near=(1.0, 0.0, 0.0), far=(-2.4, 0.0, 0.0),
             hand=(48.0, 41.0), far_hand=(20.0, 36.2),
             glaive_ang=-89.0, glaive_glow=1.05, glaive_len=30.5, psi_size=0.9, psi_phase=1.2,
             cape_sway=-0.4, cape_lift=0.4, tab_sway=-0.2, head_tilt=2.0, head_nod=0.3,
             eye_glow=1.2, gem_glow=1.25, emblem_glow=1.22, aura=0.85, shield=0.45),
        dict(bob=0.0, lean=0.6,
             near=(1.0, 0.0, 0.0), far=(-1.2, 0.0, 0.0),
             hand=(43.0, 49.0), far_hand=(18.0, 40.0),
             glaive_ang=-89.5, glaive_glow=0.85, glaive_len=31.0, psi_size=0.86, psi_phase=1.6,
             cape_sway=0.1, cape_lift=0.15, tab_sway=0.1, head_tilt=0.0, head_nod=0.0,
             eye_glow=1.08, gem_glow=1.1, emblem_glow=1.05, aura=0.6),
    ]
    return defs


def cast_poses():
    """远程攻击（独立于近战）：双手聚球吟唱 → 举球过顶蓄能 → 向前轰出灵能弹。脚基本接地。"""
    defs = [
        # f0: 收球于胸前，双手合拢
        dict(bob=0.2, lean=-1.5,
             near=(1.4, 0.0, 0.0), far=(-1.8, 0.0, 0.0),
             hand=(40.0, 40.0), far_hand=(20.0, 37.0),
             glaive_ang=50.0, glaive_glow=0.9, glaive_len=31.0, psi_size=1.0, psi_phase=0.3,
             cape_sway=-0.6, cape_lift=0.4, tab_sway=-0.3, head_tilt=-2.0, head_nod=-0.1,
             eye_glow=1.25, gem_glow=1.3, emblem_glow=1.3, aura=0.8),
        # f1: 举球至肩高，吟唱蓄能
        dict(bob=-0.6, lean=-3.0,
             near=(1.0, 0.4, -2.0), far=(-1.6, 0.4, -2.0),
             hand=(38.0, 36.0), far_hand=(18.0, 30.0),
             glaive_ang=50.0, glaive_glow=1.05, glaive_len=31.0, psi_size=1.3, psi_phase=0.7,
             cape_sway=-1.2, cape_lift=0.9, tab_sway=-0.7, head_tilt=-3.5, head_nod=-0.2,
             eye_glow=1.4, gem_glow=1.5, emblem_glow=1.45, aura=0.95,
             screen_fx=[("spark", 16.0, 26.0, 1.6, PSI_FIRE_L, 20), ("spark", 22.0, 33.0, 1.3, CYAN_L, 35)]),
        # f2: 球过顶，蓄能峰值
        dict(bob=-1.4, lean=-4.5,
             near=(0.6, 0.8, -4.0), far=(-1.2, 0.8, -4.0),
             hand=(36.0, 30.0), far_hand=(20.0, 22.0),
             glaive_ang=50.0, glaive_glow=1.2, glaive_len=31.0, psi_size=1.6, psi_phase=1.1,
             cape_sway=-1.8, cape_lift=1.5, tab_sway=-1.1, head_tilt=-5.0, head_nod=-0.3,
             eye_glow=1.55, gem_glow=1.7, emblem_glow=1.6, aura=1.0, back_glow=(22.0, 20.0, 9.0, PSI_FIRE, 90),
             screen_fx=[("spark", 18.0, 17.0, 2.0, PSI_FIRE_L, 15), ("spark", 26.0, 24.0, 1.6, PSI_FIRE_L, 30),
                        ("spark", 14.0, 25.0, 1.4, CYAN_L, 25)]),
        # f3: 向前轰出！灵能弹离手
        dict(bob=0.4, lean=5.0,
             near=(2.4, 0.0, -3.0), far=(-1.0, 0.4, 4.0),
             hand=(44.0, 33.0), far_hand=(40.0, 30.0),
             glaive_ang=50.0, glaive_glow=1.3, glaive_len=31.0, psi_size=1.7, psi_phase=1.5,
             cape_sway=2.0, cape_lift=1.6, tab_sway=1.6, head_tilt=-3.0, head_nod=0.3,
             eye_glow=1.6, gem_glow=1.7, emblem_glow=1.65, aura=1.0, back_glow=(42.0, 30.0, 9.0, PSI_FIRE, 100),
             screen_fx=[("streak", [(42.0, 30.0), (54.0, 29.0), (66.0, 28.0)], PSI_FIRE_L, 2.4),
                        ("ring", 44.0, 30.0, 6.0, PSI_FIRE_L, 2.0, 170, 12),
                        ("spark", 50.0, 27.0, 2.2, PSI_FIRE_L, 12), ("spark", 58.0, 30.0, 1.8, CYAN_L, 20)]),
        # f4: 弹道远去，后坐回收
        dict(bob=0.6, lean=3.5,
             near=(2.0, 0.0, -2.0), far=(-1.4, 0.2, 2.0),
             hand=(42.0, 36.0), far_hand=(34.0, 33.0),
             glaive_ang=50.0, glaive_glow=1.1, glaive_len=31.0, psi_size=1.2, psi_phase=1.9,
             cape_sway=1.5, cape_lift=1.1, tab_sway=1.2, head_tilt=-2.0, head_nod=0.2,
             eye_glow=1.4, gem_glow=1.45, emblem_glow=1.4, aura=0.9,
             screen_fx=[("streak", [(54.0, 28.0), (62.0, 27.0), (69.0, 26.0)], PSI_FIRE, 1.8),
                        ("spark", 64.0, 27.0, 1.5, PSI_FIRE_L, 20)]),
        # f5: 收势
        dict(bob=0.3, lean=1.0,
             near=(1.6, 0.0, 0.0), far=(-1.6, 0.0, 0.0),
             hand=(42.0, 40.0), far_hand=(26.0, 37.0),
             glaive_ang=50.0, glaive_glow=0.95, glaive_len=31.0, psi_size=0.95, psi_phase=2.3,
             cape_sway=0.7, cape_lift=0.5, tab_sway=0.5, head_tilt=-1.0, head_nod=0.1,
             eye_glow=1.2, gem_glow=1.25, emblem_glow=1.2, aura=0.75),
        # f6: 回防
        dict(bob=0.1, lean=0.0,
             near=(1.4, 0.0, 0.0), far=(-1.4, 0.0, 0.0),
             hand=(44.0, 43.0), far_hand=(20.0, 39.0),
             glaive_ang=50.0, glaive_glow=0.88, glaive_len=31.0, psi_size=0.88, psi_phase=2.7,
             cape_sway=0.3, cape_lift=0.2, tab_sway=0.2, head_tilt=-0.5, head_nod=0.0,
             eye_glow=1.1, gem_glow=1.15, emblem_glow=1.1, aura=0.65),
        # f7: 待机
        dict(bob=0.0, lean=0.0,
             near=(1.0, 0.0, 0.0), far=(-1.2, 0.0, 0.0),
             hand=(43.0, 49.0), far_hand=(18.0, 40.0),
             glaive_ang=30.0, glaive_glow=0.85, glaive_len=26.0, psi_size=0.86, psi_phase=3.1,
             cape_sway=0.1, cape_lift=0.1, tab_sway=0.1, head_tilt=-0.3, head_nod=0.0,
             eye_glow=1.08, gem_glow=1.1, emblem_glow=1.05, aura=0.6),
    ]
    for d in defs:                       # 远程：不拿刀、双手吟唱法球
        d["hide_sword"] = True
    return defs


def death_poses():
    """Falls to one knee, props himself on the glaive, then dissolves into warp motes."""
    defs = [
        # f0: struck, shield flares but he does not stagger back
        dict(bob=0.6, lean=-5.0, fit_ox=0.8,
             near=(0.0, 0.0, 0.0), far=(-3.0, 0.0, 0.0),
             hand=(48.0, 41.5), far_hand=(20.0, 36.0),
             glaive_ang=-90.0, glaive_glow=1.15, glaive_len=30.5, psi_size=0.6, psi_phase=0.3,
             cape_sway=-1.0, cape_lift=1.0, tab_sway=-0.6, head_tilt=6.0, head_nod=-0.3,
             eye_glow=1.0, gem_glow=0.9, emblem_glow=0.95, aura=0.8, shield=0.8,
             screen_fx=[("hit", 51.0, 34.0, 5.0), ("spark", 55.0, 26.0, 1.7, PSI_FIRE_L, 15)]),
        # f1: right knee hits the ground, both hands on the glaive
        dict(bob=5.2, lean=-6.0, fit_ox=1.0,
             near=(3.0, 0.0, -12.0), far=(-5.5, 0.0, 6.0),
             hand=(48.5, 44.0), far_hand=(44.5, 42.0),
             glaive_ang=-90.0, glaive_glow=0.95, glaive_len=30.5, psi_size=0.3, psi_phase=0.7,
             cape_sway=-1.4, cape_lift=0.6, tab_sway=-1.0, head_tilt=12.0, head_nod=1.4,
             eye_glow=0.7, gem_glow=0.55, emblem_glow=0.6, aura=0.6),
        # f2: kneeling, head droops, crown dims
        dict(bob=5.8, lean=-7.5, fit_ox=1.0,
             near=(3.4, 0.0, -14.0), far=(-5.8, 0.0, 8.0),
             hand=(48.5, 44.2), far_hand=(45.0, 42.5),
             glaive_ang=-90.0, glaive_glow=0.8, glaive_len=30.5, psi_size=0.15, psi_phase=1.0,
             cape_sway=-1.0, cape_lift=0.3, tab_sway=-0.8, head_tilt=16.0, head_nod=2.2,
             eye_glow=0.4, gem_glow=0.25, emblem_glow=0.3, aura=0.4),
        # f3: kneeling, soul fire escaping
        dict(bob=5.6, lean=-8.0, fit_ox=1.0,
             near=(3.2, 0.0, -14.0), far=(-5.6, 0.0, 8.0),
             hand=(48.5, 44.2), far_hand=(45.0, 42.5),
             glaive_ang=-90.0, glaive_glow=0.6, glaive_len=30.5, psi_size=0.0,
             cape_sway=-0.6, cape_lift=0.2, tab_sway=-0.5, head_tilt=18.0, head_nod=2.4,
             eye_glow=0.22, gem_glow=0.12, emblem_glow=0.16, aura=0.3,
             screen_fx=[("wisp", [(40, 33), (38, 27), (42, 21), (39, 15)], CYAN, 1.7, 165),
                        ("spark", 36.0, 15.0, 1.6, CYAN_L, 20)]),
        # f4-f8: dissolves into cyan motes while still kneeling on the glaive
    ]
    wisps = [
        [("wisp", [(40, 33), (38, 27), (42, 21), (39, 15), (44, 9)], CYAN, 1.8, 160),
         ("wisp", [(47, 36), (49, 30), (46, 24), (50, 18)], CYAN_L, 1.2, 140),
         ("spark", 37.0, 12.0, 1.8, CYAN_L, 20), ("spark", 50.0, 16.0, 1.4, CYAN, 15),
         ("spark", 52.0, 46.0, 1.3, PSI_FIRE_L, 25)],
        [("wisp", [(42, 31), (40, 25), (45, 19), (42, 12), (47, 6)], CYAN, 1.7, 130),
         ("wisp", [(50, 34), (52, 28), (49, 22), (53, 16)], CYAN_L, 1.1, 110),
         ("spark", 40.0, 9.0, 1.6, CYAN_L, 20), ("spark", 52.0, 14.0, 1.3, CYAN, 15)],
        [("wisp", [(44, 30), (42, 23), (47, 17), (44, 10), (49, 4)], CYAN, 1.5, 100),
         ("wisp", [(53, 32), (55, 26), (52, 20), (56, 14)], CYAN_L, 1.0, 85),
         ("spark", 42.0, 7.0, 1.4, CYAN_L, 15)],
        [("wisp", [(46, 29), (44, 22), (49, 15), (46, 8)], CYAN, 1.3, 70),
         ("spark", 45.0, 5.0, 1.3, CYAN_L, 15), ("spark", 55.0, 12.0, 1.1, CYAN, 12)],
        [("wisp", [(48, 28), (46, 20), (51, 13)], CYAN, 1.1, 40),
         ("spark", 47.0, 4.0, 1.1, CYAN_L, 10)],
    ]
    for k in range(5):
        defs.append(dict(
            bob=5.4 + 0.15 * k, lean=-8.0, fit_ox=1.0,
            near=(3.0, 0.0, -14.0), far=(-5.4, 0.0, 8.0),
            hand=(48.5, 44.2), far_hand=(45.0, 42.5),
            glaive_ang=-90.0, glaive_glow=0.45 - 0.08 * k, glaive_len=30.5, psi_size=0.0,
            cape_sway=-0.3, cape_lift=0.1, tab_sway=-0.2,
            head_tilt=19.0, head_nod=2.5, eye_glow=0.05, gem_glow=0.0, emblem_glow=0.0,
            aura=0.1, screen_fx=wisps[k],
        ))
    return defs


def render(poses):
    from ts_parts import render_strip as _rs
    return _rs(poses, draw_ts_captain, w=GRID, h=GRID)


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    strips = {
        "idle": render(idle_poses()),
        "walk": render(walk_poses()),
        "attack": render(attack_poses()),
        "hurt": render(hurt_poses()),
        "cast": render(cast_poses()),
        "death": render(death_poses()),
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
    sheet.save("F:/tmp/_debug_ts_captain.png")
    print("saved", sheet.size)
