"""Storm Raven (storm_raven) - Fenrisian storm raven / mech-raven summoned by the Space Wolves.

64x64 art grid -> 128x128 cell (same pixel-puppet pipeline as the other enemy rigs).
Deep blue-black wings with ice-blue lightning veins, silver-white armoured chest and
head, gold trim / wolf medallion.  Faces RIGHT.  Flying unit: body centred in the cell,
content never enters the bottom 8 cell px (art rows 60..63 stay empty).

Poses: idle 4 (hover beat) / walk 6 (forward flight flap) / attack 4 (dive + electric burst)
       / death 5 (shot down, tumbling, crash).
"""
from __future__ import annotations

import math

from puppet import *

W = H = 64

# --- palette: deep blue-black wings + ice-blue lightning + silver-white armour ---
RAV_INK = "#101725"
RAV_BLACK = "#0c111a"
RAV_NAVY = "#15273c"
RAV_NAVY_L = "#21486a"
RAV_BLUE = "#2c6494"
RAV_BLUE_L = "#4f9bd0"
RAV_ICE = "#7cc7ea"
RAV_ICE_L = "#b9ecff"
RAV_ICE_D = "#245b82"

SIL_HI = WHITE          # f4fbff
SIL_L = STEEL_L         # c6d9e8
SIL_M = STEEL           # 7b94ab
SIL_D = STEEL_D         # 3f566d
SIL_DD = STEEL_DD       # 253748
SMOKE = FUR_L           # afbece

_WING_L = 15.0
# spread-wing hand fan: (base_t along arm, direction offset from wing axis, length, half width, primary, alt)
_WING_FEATHERS = [
    (0.10, -56.0, 0.66, 2.35, False, True),
    (0.24, -38.0, 0.78, 2.30, False, False),
    (0.40, -20.0, 0.88, 2.20, True, True),
    (0.56, -2.0, 0.95, 2.05, True, False),
    (0.72, 14.0, 0.97, 1.90, True, True),
    (0.88, 30.0, 0.80, 1.80, True, False),
]


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------
def _dir(deg):
    r = math.radians(deg)
    return (math.cos(r), math.sin(r))


def _polar_pt(origin, deg, length):
    d = _dir(deg)
    return (origin[0] + d[0] * length, origin[1] + d[1] * length)


def _offs(p, dx, dy):
    return (p[0] + dx, p[1] + dy)


def _leaf_pts(a, d, p, length, hw):
    """Leaf/feather outline: base a, direction d (unit), perpendicular p (unit)."""
    return [vadd(a, vmul(p, -hw)),
            vadd(a, vadd(vmul(d, length * 0.40), vmul(p, -hw * 0.96))),
            vadd(a, vadd(vmul(d, length * 0.78), vmul(p, -hw * 0.68))),
            vadd(a, vmul(d, length)),
            vadd(a, vadd(vmul(d, length * 0.78), vmul(p, hw * 0.68))),
            vadd(a, vadd(vmul(d, length * 0.40), vmul(p, hw * 0.96))),
            vadd(a, vmul(p, hw))]


def _tuft_local(cv, Pfn, x, y, ang, size, fill, edge=None, ow=1.05):
    """Small pointed feather tuft in a local frame mapped by Pfn."""
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(a, b):
        return Pfn(x + a * c - b * sn, y + a * sn + b * c)

    pts = [P(0, 0), P(size * 0.32, -size * 0.30), P(size * 0.80, -size * 0.22), P(size, 0),
           P(size * 0.80, size * 0.22), P(size * 0.32, size * 0.30)]
    cv.blob(pts, fill, OUT, ow)
    if edge:
        cv.line([P(size * 0.22, 0), P(size * 0.82, 0)], edge, 0.55)


# ---------------------------------------------------------------------------
# wing: wide hand-fan of feathers + bright leading-edge arm
# ---------------------------------------------------------------------------
def _arm_center_ang(A, t):
    return A + 23.0 + 9.0 * t


def _arm_radius(t, L):
    return (0.10 + 0.62 * t) * L


def draw_wing(cv, S, A, s=1.0, near=True, fan=1.0, glow=0.7, length=_WING_L):
    """Spread wing rooted at S.  A = wing axis (deg: 0 level back, + raised, - down)."""
    L = length * s

    if near:
        c_arm, c_arm_hi, c_arm_lo = RAV_BLUE, RAV_BLUE_L, RAV_NAVY_L
        f_a, f_b = RAV_NAVY_L, RAV_NAVY
        f_tip = RAV_BLUE
        c_vein, c_vein_hi = CYAN, RAV_ICE_L
        ow = 1.18
    else:
        c_arm, c_arm_hi, c_arm_lo = RAV_NAVY_L, RAV_BLUE, RAV_NAVY
        f_a, f_b = RAV_NAVY, RAV_INK
        f_tip = RAV_NAVY_L
        c_vein, c_vein_hi = CYAN_D, RAV_BLUE_L
        ow = 1.10

    # ---- feather blades (inner / trailing -> outer / leading) ----
    for k, (bt, doff, lnf, hw, primary, alt) in enumerate(_WING_FEATHERS):
        ang = A + doff * fan
        r0 = _arm_radius(bt, L)
        a = _polar_pt(S, _arm_center_ang(A, bt), r0)
        d = _dir(ang)
        p = (-d[1], d[0])
        ln = lnf * L
        w = hw * s
        fill = f_a if alt else f_b
        cv.blob(_leaf_pts(a, d, p, ln, w), fill, OUT, ow, steps=6)
        # ice-blue tip band (distal part)
        ta = vadd(a, vmul(d, ln * 0.58))
        tp = [vadd(ta, vmul(p, -w * 0.66)), vadd(a, vadd(vmul(d, ln * 0.84), vmul(p, -w * 0.50))),
              vadd(a, vmul(d, ln * 0.95)), vadd(a, vadd(vmul(d, ln * 0.84), vmul(p, w * 0.50))),
              vadd(ta, vmul(p, w * 0.66))]
        cv.blob(tp, f_tip if primary else (RAV_BLUE if alt else RAV_NAVY_L), None, steps=5)
        # icy tip cap on the outer primaries
        if primary and k >= 3:
            cv.line([vadd(a, vmul(d, ln * 0.80)), vadd(a, vmul(d, ln * 0.925))], RAV_ICE, 0.74 * s)
        # shaft
        cv.line([vadd(a, vmul(d, ln * 0.22)), vadd(a, vmul(d, ln * 0.78))],
                RAV_NAVY_L if alt else RAV_NAVY, 0.7 * s)
        # lightning vein on the two longest primaries
        if k in (3, 4):
            v0 = vadd(a, vmul(d, ln * 0.34))
            v1 = vadd(a, vmul(d, ln * 0.78))
            if glow > 0.6:
                cv.glow_line([v0, v1], c_vein, 1.25, int(min(110, 62 * glow)))
            cv.line([v0, v1], c_vein, 0.8 * s)
            cv.line([vadd(a, vmul(d, ln * 0.48)), vadd(a, vmul(d, ln * 0.70))], c_vein_hi, 0.4 * s)

    # ---- leading-edge arm ----
    n = 5
    outer, inner, mids = [], [], []
    for i in range(n + 1):
        t = i / n
        ang = _arm_center_ang(A, t)
        r = _arm_radius(t, L) + (0.04 * L if i == n else 0.0)
        half = (3.45 - 1.55 * t) * s
        c = _polar_pt(S, ang, r)
        perp = _dir(ang + 90)
        outer.append(vadd(c, vmul(perp, -half)))
        inner.append(vadd(c, vmul(perp, half)))
        mids.append((c, t, ang))
    cv.poly(outer + [vadd(mids[-1][0], vmul(_dir(_arm_center_ang(A, 1.0)), 1.2 * s))] + inner[::-1],
            c_arm, OUT, ow)
    # bright leading highlight (two thirds of the arm) + dark trailing shade
    hi_o = [vadd(vadd(mids[i][0], vmul(_dir(mids[i][2] + 90), -(3.05 - 1.5 * mids[i][1]) * s)), (0, 0)) for i in range(n + 1)]
    cv.line(hi_o[1:], c_arm_hi, 1.15 * s)
    lo_i = [vadd(mids[i][0], vmul(_dir(mids[i][2] + 90), (3.2 - 1.5 * mids[i][1]) * s)) for i in range(n + 1)]
    cv.line(lo_i[1:], c_arm_lo, 1.15 * s)
    cv.line([outer[1], outer[2], outer[3]], RAV_ICE_L, 0.55 * s)

    # single clean lightning vein zigzagging down the arm
    vein = []
    for i in range(7):
        t = i / 6.0
        ang = _arm_center_ang(A, t)
        r = _arm_radius(t, L) + 0.03 * L
        off = (1.3 if i % 2 == 0 else -1.25) * s * (1.0 - 0.3 * t)
        vein.append(vadd(_polar_pt(S, ang, r), vmul(_dir(ang + 90), off)))
    if glow > 0.45:
        cv.glow_line(vein, c_vein, 1.4, int(min(120, 64 * glow)))
    cv.line(vein, OUT, 1.65 * s)
    cv.line(vein, c_vein, 0.82 * s)
    cv.line(vein, c_vein_hi, 0.36 * s)

    # silver wrist claw at the arm tip
    wr = mids[-1][0]
    wang = mids[-1][2]
    cb = _polar_pt(wr, wang + 38, 1.6 * s)
    c1 = _polar_pt(cb, wang + 128, 1.35 * s)
    c2 = _polar_pt(cb, wang - 52, 1.35 * s)
    ct = _polar_pt(wr, wang + 46, 5.2 * s)
    cv.poly([c1, ct, c2], SIL_L, OUT, 0.92)
    cv.line([mid(c1, ct, 0.35), mid(c2, ct, 0.35)], SIL_HI, 0.45 * s)

    # shoulder cap hides the feather roots
    cv.circle(S[0], S[1], 3.1 * s, c_arm, OUT, ow)
    cv.circle(S[0] - 0.9 * s, S[1] - 0.9 * s, 1.35 * s, c_arm_hi, None)


def mid(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ---------------------------------------------------------------------------
# tail
# ---------------------------------------------------------------------------
def draw_tail(cv, B, ang_center, s, fan=1.0, glow=0.6):
    """Fanned tail feathers; ang_center is the WORLD direction of the middle feather (180 = left)."""
    specs = [(-1.0, 0.66, 0.88, RAV_NAVY, False),
             (-0.5, 0.85, 1.00, RAV_NAVY_L, False),
             (0.0, 1.00, 1.14, RAV_NAVY_L, True),
             (0.5, 0.87, 1.04, RAV_NAVY_L, False),
             (1.0, 0.70, 0.92, RAV_NAVY, False)]
    for off, lnf, hwf, col, mid_ in specs:
        ang = ang_center + off * 15.0 * fan
        ln = 14.6 * s * lnf
        hw = 2.3 * s * hwf
        d = _dir(ang)
        p = (-d[1], d[0])
        cv.blob(_leaf_pts(B, d, p, ln, hw), col, OUT, 1.18, steps=6)
        # ice tip band
        ta = vadd(B, vmul(d, ln * 0.58))
        tp = [vadd(ta, vmul(p, -hw * 0.62)), vadd(B, vadd(vmul(d, ln * 0.85), vmul(p, -hw * 0.46))),
              vadd(B, vmul(d, ln * 0.965)), vadd(B, vadd(vmul(d, ln * 0.85), vmul(p, hw * 0.46))),
              vadd(ta, vmul(p, hw * 0.62))]
        cv.blob(tp, RAV_BLUE if mid_ else RAV_NAVY_L, None, steps=5)
        cv.line([vadd(B, vmul(d, ln * 0.20)), vadd(B, vmul(d, ln * 0.82))], RAV_NAVY if mid_ else RAV_NAVY_L, 0.72 * s)
        if mid_:
            cv.line([vadd(B, vmul(d, ln * 0.32)), vadd(B, vmul(d, ln * 0.66))], CYAN, 0.68 * s)
            cv.line([vadd(B, vmul(d, ln * 0.78)), vadd(B, vmul(d, ln * 0.90))], RAV_ICE, 0.62 * s)
            if glow > 0.75:
                tp2 = vadd(B, vmul(d, ln * 0.93))
                spark(cv, tp2[0], tp2[1], 1.2, RAV_ICE_L, WHITE, deg=ang, outline=None)


# ---------------------------------------------------------------------------
# body + armour
# ---------------------------------------------------------------------------
def draw_body(cv, T, s, vein_glow=0.6):
    body = [(-10.6, -0.6), (-9.6, -4.6), (-5.8, -6.8), (-0.4, -7.2), (4.4, -6.0), (8.2, -3.8),
            (10.2, -0.2), (9.6, 3.8), (6.6, 7.0), (2.0, 8.8), (-3.4, 8.6), (-7.8, 6.4), (-10.4, 3.0)]
    cv.blob([T(x, y) for x, y in body], RAV_NAVY, OUT, 1.3)
    # dark upper back
    back = [(-9.8, -0.8), (-8.8, -4.4), (-5.4, -6.4), (-0.8, -6.8), (2.4, -5.6), (-1.2, -4.0),
            (-5.4, -3.0), (-8.2, 0.6)]
    cv.blob([T(x, y) for x, y in back], RAV_INK, None)
    # blue flank sheen
    flank = [(-8.8, 3.4), (-5.0, 1.8), (0.2, 1.8), (1.4, 4.0), (-1.6, 6.4), (-5.6, 6.4), (-9.0, 5.0)]
    cv.blob([T(x, y) for x, y in flank], RAV_NAVY_L, None)
    cv.blob([T(x, y) for x, y in [(-7.4, 3.8), (-4.4, 2.8), (-1.8, 3.1), (-2.8, 4.9), (-5.6, 5.4)]], RAV_BLUE, None)
    # feather texture strokes
    for a, b, c in [((-8.4, 1.0), (-6.4, 2.7), (-5.8, 5.2)), ((-5.4, 0.5), (-3.6, 2.2), (-3.2, 4.4)),
                    ((-2.2, 1.8), (-0.6, 3.3), (-0.4, 5.6))]:
        cv.line([T(*a), T(*b), T(*c)], RAV_INK, 0.95)
    # belly rim light + spine glint
    cv.line([T(-7.8, 5.9), T(-4.2, 7.3), T(-0.8, 7.5)], RAV_BLUE, 0.9)
    cv.line([T(-9.4, -0.4), T(-8.6, -3.4), T(-5.8, -5.6)], RAV_NAVY_L, 0.85)
    # lightning tattoo on the flank
    if vein_glow > 0.65:
        cv.line([T(-6.2, 4.6), T(-5.2, 3.5), T(-4.4, 5.0), T(-3.2, 3.9)], CYAN, 0.68 * s)


def draw_chest(cv, T, s, med_glow=0.5):
    """Angular silver-white breastplate with gold trim and the wolf medallion."""
    base = [(2.4, -5.4), (6.4, -6.4), (9.2, -4.8), (10.8, -1.4), (10.8, 2.8), (9.4, 6.2),
            (6.4, 9.4), (3.4, 8.6), (1.4, 5.2), (0.8, 1.2), (1.2, -2.4)]
    cv.blob([T(x, y) for x, y in base], SIL_M, OUT, 1.28)
    # bright face plate (upper)
    up = [(3.0, -4.4), (6.2, -5.4), (8.8, -4.0), (10.0, -1.0), (9.8, 1.6), (6.6, 2.2), (3.4, 1.4), (2.2, -1.6)]
    cv.blob([T(x, y) for x, y in up], SIL_L, None)
    # crisp highlight wedge (upper-left)
    cv.poly([T(x, y) for x, y in [(3.4, -3.8), (6.0, -4.6), (7.4, -3.9), (4.6, -2.6), (3.6, -2.4)]], SIL_HI, None)
    # plate seam lines
    cv.line([T(2.8, -1.2), T(5.6, -1.5), T(8.2, -0.8)], SIL_M, 0.62)
    cv.line([T(3.4, 1.8), T(6.4, 2.2), T(9.4, 1.6)], SIL_D, 0.95)
    # lower belly plate
    lo = [(2.2, 3.4), (6.0, 3.4), (9.6, 2.6), (9.0, 6.0), (6.0, 8.6), (3.4, 8.0), (1.8, 5.4)]
    cv.blob([T(x, y) for x, y in lo], SIL_L, OUT, 0.88)
    cv.blob([T(x, y) for x, y in [(3.2, 6.0), (5.8, 6.8), (8.2, 5.4), (7.6, 6.8), (6.4, 7.8)]], SIL_M, None)
    # gold trim: collar strap + back edge
    trim = [T(1.2, 1.2), T(1.2, -2.4), T(2.4, -5.4), T(6.4, -6.4), T(9.2, -4.8)]
    cv.line(trim, OUT, 2.6)
    cv.line(trim, GOLD, 1.45)
    cv.line([T(2.2, -5.0), T(6.2, -5.9), T(8.8, -4.5)], GOLD_L, 0.58)
    # gold bottom rim (V point)
    brim = [T(2.6, 8.0), T(6.2, 9.8), T(9.6, 6.4)]
    cv.line(brim, OUT, 2.4)
    cv.line(brim, GOLD, 1.3)
    cv.line([T(6.6, 9.4), T(9.0, 7.2)], GOLD_L, 0.5)
    # rivets
    for rx_, ry_ in [(2.6, -2.2), (9.6, -1.8), (9.0, 0.6)]:
        p = T(rx_, ry_)
        rivet(cv, p[0], p[1], 0.6 * s, GOLD_L, OUT, 0.45)
    # darker front rim for volume
    cv.blob([T(x, y) for x, y in [(8.8, -2.4), (10.0, 0.4), (9.6, 4.2), (8.2, 6.8), (7.6, 5.0), (8.6, 1.6), (8.0, -1.4)]], SIL_M, None)
    # wolf medallion
    m = T(5.8, 0.2)
    if med_glow > 0.05:
        cv.glow(m[0], m[1], 4.9 * s, BLUE_GLOW, int(min(110, 64 * med_glow)))
    cv.circle(m[0], m[1], 2.05 * s, GOLD, OUT, 0.9)
    cv.circle(m[0], m[1], 1.28 * s, NAVY, OUT, 0.48)
    gcol = CYAN_L if med_glow > 0.3 else CYAN
    cv.poly(tf([(-0.86, -0.1), (-0.66, -0.86), (-0.22, -0.42), (0.22, -0.42), (0.66, -0.86), (0.86, -0.1),
                (0.52, 0.58), (0.0, 0.92), (-0.52, 0.58)], m[0], m[1], 0, s, s), gcol, None)
    if med_glow > 0.95:
        spark(cv, m[0] + 1.7 * s, m[1] - 1.8 * s, 1.3, CYAN_L, WHITE, outline=None)


def draw_talon(cv, T, hip, ang, s, near=True):
    """Tucked leg + gold claws. ang: local leg swing (0 = straight down, + = forward)."""
    foot = (hip[0] + math.sin(math.radians(ang)) * 3.4, hip[1] + math.cos(math.radians(ang)) * 3.4)
    col = RAV_NAVY_L if near else RAV_NAVY
    cv.capsule(T(*hip), T(*foot), 1.42 * s, 1.12 * s, col, OUT, 1.05)
    cv.line([T(*lerp_pt(hip, foot, 0.2)), T(*lerp_pt(hip, foot, 0.75))], RAV_BLUE, 0.6 * s)
    base_ang = ang * 0.55
    for da in (-30.0, 2.0, 32.0):
        a = math.radians(base_ang + da)
        toe = (foot[0] + math.sin(a) * 2.4, foot[1] + math.cos(a) * 2.4)
        cv.capsule(T(*foot), T(*toe), 0.95 * s, 0.82 * s, SIL_D, OUT, 0.9)
        ex = foot[0] + math.sin(a + 0.5) * 4.3
        ey = foot[1] + math.cos(a + 0.5) * 4.3
        cv.poly([T(toe[0] - 0.82, toe[1]), T(toe[0] + 0.82, toe[1]), T(ex, ey)], GOLD_L, OUT, 0.62)
        cv.line([T(*foot), T(*toe)], SIL_M, 0.4 * s)


# ---------------------------------------------------------------------------
# gold gorget between body and head
# ---------------------------------------------------------------------------
def draw_gorget(cv, T, s):
    cv.capsule(T(8.0, -6.4), T(9.8, -5.2), 2.9 * s, 2.5 * s, GOLD, OUT, 1.15)
    cv.line([T(7.6, -7.4), T(9.8, -6.4)], GOLD_L, 0.85 * s)
    cv.line([T(7.4, -5.2), T(9.4, -4.0)], GOLD_D, 0.8 * s)


# ---------------------------------------------------------------------------
# head: silver armoured raven head with hooked dark beak
# ---------------------------------------------------------------------------
def draw_head(cv, hc, ang, hs, beak=0.0, eye="glow", eye_glow=1.0):
    hx, hy = hc

    def Hp(x, y):
        rx_, ry_ = rot(x * hs, y * hs, ang)
        return (hx + rx_, hy + ry_)

    def Hpts(pts):
        return [Hp(x, y) for x, y in pts]

    hinge = (4.6, 1.6)

    def J(x, y):
        rx_, ry_ = rot(x, y, beak)
        return Hp(hinge[0] + rx_, hinge[1] + ry_)

    # dark crest feather sweeping back from under the fin
    _tuft_local(cv, Hp, -3.8, -2.8, 197, 5.8, RAV_NAVY_L, RAV_BLUE, ow=1.1)

    # swept-back silver helm fin
    fin = [(-0.4, -4.4), (-2.8, -7.2), (-8.8, -8.2), (-7.4, -5.4), (-4.0, -3.8)]
    cv.blob(Hpts(fin), SIL_M, OUT, 1.2)
    cv.blob(Hpts([(-1.6, -5.0), (-3.6, -6.9), (-7.2, -7.6), (-6.4, -6.2), (-4.0, -5.2)]), SIL_L, None)
    cv.line(Hpts([(-1.2, -4.8), (-3.2, -7.0), (-8.0, -7.9)]), SIL_HI, 0.62)
    fp = Hp(-5.4, -5.8)
    rivet(cv, fp[0], fp[1], 0.55 * hs, GOLD_L, OUT, 0.42)

    # skull (slightly pointed toward the beak)
    skull = [(-5.0, -0.8), (-4.2, -4.2), (-1.2, -5.5), (2.2, -5.2), (4.8, -3.4), (5.8, -0.6),
             (5.0, 2.4), (2.4, 4.0), (-1.2, 4.0), (-4.0, 2.4)]
    cv.blob(Hpts(skull), SIL_L, OUT, 1.3)
    # crown highlight, cheek & jaw shading
    cv.blob(Hpts([(-3.4, -3.4), (-0.8, -4.7), (1.8, -4.3), (0.6, -3.0), (-2.0, -2.7)]), SIL_HI, None)
    cv.blob(Hpts([(-4.6, 0.4), (-3.0, 1.0), (-1.6, 3.4), (-3.6, 2.8)]), SIL_M, None)
    cv.blob(Hpts([(1.6, 3.9), (4.4, 2.6), (5.4, 0.8), (3.8, 1.9), (1.2, 2.4)]), SIL_M, None)

    # thin gold circlet along the back of the crown
    band = Hpts([(-4.4, -1.8), (-3.8, -3.8), (-1.4, -4.8)])
    cv.line(band, OUT, 2.05)
    cv.line(band, GOLD, 1.15)
    cv.line(Hpts([(-4.0, -3.0), (-2.8, -4.0)]), GOLD_L, 0.5)

    # mouth interior (when open)
    if beak > 3.0:
        mouth = [Hp(5.0, 0.2), Hp(9.0, 1.2), J(5.6, 0.0), J(2.6, -0.3), Hp(3.6, 1.0)]
        cv.poly(mouth, MOUTH, OUT, 0.85)
        cv.poly([Hp(5.4, 0.8), Hp(8.0, 1.4), J(4.8, 0.7), J(3.2, 0.4)], TONGUE, None)
        gp = Hp(6.2, 0.8)
        cv.glow(gp[0], gp[1], 4.4 * hs, BLUE_GLOW, 100)
        cv.line([Hp(4.6, 0.6), Hp(5.8, 1.2), Hp(7.0, 0.7), Hp(8.2, 1.2)], CYAN_L, 0.85 * hs)
        # lower mandible (only visible when open)
        lm = [J(-0.6, -0.6), J(2.8, -0.2), J(5.2, 0.4), J(5.8, 1.4), J(4.8, 2.3), J(2.4, 2.0), J(-0.6, 1.1)]
        cv.blob(lm, SIL_DD, OUT, 1.15)
        cv.line([J(0.4, 0.3), J(2.8, 0.6), J(4.6, 1.1)], SIL_D, 0.7 * hs)
        cv.line([J(3.8, 1.5), J(5.2, 1.4)], RAV_ICE, 0.58 * hs)

    # upper beak: chunky, hooked
    ub = [(3.8, -2.6), (6.4, -2.5), (9.0, -1.4), (10.8, 0.6), (11.0, 2.8), (9.8, 4.4),
          (8.6, 2.4), (7.2, 1.5), (5.6, 1.5), (4.0, 1.1)]
    cv.blob(Hpts(ub), SIL_D, OUT, 1.22)
    cv.blob(Hpts([(4.6, -2.0), (6.6, -2.0), (8.6, -1.1), (8.0, -0.4), (6.2, -0.9), (4.8, -1.0)]), SIL_M, None)
    cv.line(Hpts([(4.9, -1.7), (6.8, -1.5), (8.8, -0.5)]), SIL_L, 0.52 * hs)
    cv.line(Hpts([(8.0, 0.2), (9.6, 1.6), (10.0, 3.4)]), RAV_ICE_L, 0.8 * hs)
    n = Hp(6.4, -1.0)
    cv.circle(n[0], n[1], 0.56 * hs, OUT, None)
    # thin closed-mouth line
    if beak <= 3.0:
        cv.line(Hpts([(4.6, 1.4), (7.4, 1.7), (9.0, 2.6)]), OUT, 0.75 * hs)

    # brow plate (angry, angled down toward the beak)
    brow = [(-0.6, -3.2), (5.0, -2.7), (6.2, -1.1), (2.6, -1.5), (-0.2, -1.6)]
    cv.poly(Hpts(brow), SIL_D, OUT, 0.78)
    cv.line(Hpts([(0.4, -2.8), (4.4, -2.5)]), SIL_M, 0.55 * hs)

    # eye
    ep = Hp(2.2, -0.4)
    if eye == "glow":
        if eye_glow > 0.2:
            cv.glow(ep[0], ep[1], 4.9 * hs * min(1.55, 0.62 + 0.42 * eye_glow), BLUE_GLOW,
                    int(min(122, 62 * eye_glow)))
        cv.ellipse(ep[0], ep[1], 1.68 * hs, 1.26 * hs, CYAN_L, OUT, 0.76, deg=ang)
        cv.ellipse(ep[0] + 0.28 * hs, ep[1], 0.7 * hs, 1.0 * hs, CYAN, None, deg=ang)
        cv.circle(ep[0] - 0.38 * hs, ep[1] - 0.38 * hs, 0.4 * hs, WHITE, None)
    elif eye == "dim":
        cv.ellipse(ep[0], ep[1], 1.55 * hs, 1.15 * hs, CYAN_D, OUT, 0.76, deg=ang)
        cv.circle(ep[0] + 0.25 * hs, ep[1] + 0.1 * hs, 0.46 * hs, NAVY, None)
    elif eye == "x":
        for da in (-1, 1):
            seg = [Hp(2.2 - 1.55 * da, -0.4 - 1.5), Hp(2.2 + 1.55 * da, -0.4 + 1.5)]
            cv.line(seg, OUT, 1.6 * hs)
            cv.line(seg, CYAN_D, 0.7 * hs)
    elif eye == "shut":
        cv.line([Hp(0.8, -0.5), Hp(2.2, 0.2), Hp(3.6, -0.5)], OUT, 1.05 * hs)


# ---------------------------------------------------------------------------
# FX
# ---------------------------------------------------------------------------
def _bolt(cv, pts, col=CYAN_L, w=1.15, alpha=165, core=WHITE):
    cv.glow_line(pts, col, w * 2.3, alpha)
    cv.line(pts, OUT, w + 0.85)
    cv.line(pts, col, w)
    cv.line(pts, core, max(0.45, w * 0.38))


def _burst(cv, x, y, r, col=CYAN_L, rot0=8.0, n=10):
    cv.glow(x, y, r * 1.85, col, 85)
    outer = [polar((x, y), rot0 + k * 360.0 / n, r if k % 2 == 0 else r * 0.42) for k in range(n)]
    cv.poly(outer, col, OUT, 0.9)
    inner = [polar((x, y), rot0 + k * 360.0 / n, r * (0.62 if k % 2 == 0 else 0.22)) for k in range(n)]
    cv.poly(inner, WHITE, None)


def _feather_bit(cv, x, y, ang, size, col=RAV_NAVY_L, tip=RAV_ICE_D):
    def P(a, b):
        rx_, ry_ = rot(a * size, b * size, ang)
        return (x + rx_, y + ry_)

    pts = [P(0, 0), P(0.35, -0.34), P(0.8, -0.26), P(1.0, 0), P(0.8, 0.26), P(0.35, 0.34)]
    cv.blob(pts, col, OUT, 0.82)
    cv.blob([P(0.52, -0.20), P(0.84, -0.15), P(0.96, 0), P(0.84, 0.15), P(0.52, 0.20)], tip, None)
    cv.line([P(0.12, 0), P(0.86, 0)], RAV_ICE_L, 0.5)


def _fx(cv, fx):
    kind = fx[0]
    if kind == "spark":
        _, x, y, r, col, deg = fx
        spark(cv, x, y, r, col, WHITE, deg=deg, outline=OUT)
    elif kind == "glow":
        _, x, y, r, col, alpha = fx
        cv.glow(x, y, r, col, alpha)
    elif kind == "bolt":
        _, pts, col, w, alpha = fx
        _bolt(cv, pts, col, w, alpha)
    elif kind == "feather":
        _, x, y, ang, size, col, tip = fx
        _feather_bit(cv, x, y, ang, size, col, tip)
    elif kind == "burst":
        _, x, y, r, col = fx
        _burst(cv, x, y, r, col)
    elif kind == "puff":
        _, x, y, r, col = fx
        puff(cv, x, y, r, col, OUT, 0.8)
    elif kind == "streak":
        _, p0, p1, col, w = fx
        cv.line([p0, p1], col, w)
    elif kind == "wisp":
        _, pts, col, w, alpha = fx
        cv.glow_line(pts, col, w * 2.1, alpha)
        cv.line(pts, OUT, w + 1.0)
        cv.line(pts, col, w)
        cv.line(pts, CYAN_L, max(0.4, w * 0.35))


# ---------------------------------------------------------------------------
# pose-space helpers (used by pose builders to anchor FX)
# ---------------------------------------------------------------------------
HEAD_L = (11.6, -7.2)


def body_pt(pose, lx, ly):
    sc = pose.get("scale", 1.0)
    tilt = pose.get("tilt", 0.0)
    rx_, ry_ = rot(lx * sc, ly * sc, tilt)
    return (pose.get("cx", 32.0) + rx_, pose.get("cy", 31.0) + ry_)


def head_pt(pose, lx, ly):
    sc = pose.get("scale", 1.0)
    tilt = pose.get("tilt", 0.0)
    hx, hy = body_pt(pose, HEAD_L[0] + pose.get("head_dx", 0.0), HEAD_L[1] + pose.get("head_dy", 0.0))
    hs = pose.get("hs", 0.95) * sc
    rx_, ry_ = rot(lx * hs, ly * hs, tilt + pose.get("head_tilt", 0.0))
    return (hx + rx_, hy + ry_)


def beak_tip(pose):
    return head_pt(pose, 10.4, 2.8)


def tail_tip(pose):
    """Approximate tip of the middle tail feather in art coords."""
    sc = pose.get("scale", 1.0)
    B = body_pt(pose, -8.8, 0.8)
    return _polar_pt(B, pose.get("tail_ang", 184.0), 13.2 * sc)


# ---------------------------------------------------------------------------
# main draw
# ---------------------------------------------------------------------------
def draw_storm_raven(cv, pose):
    cx = pose.get("cx", 32.0)
    cy = pose.get("cy", 31.0)
    tilt = pose.get("tilt", 0.0)
    sc = pose.get("scale", 1.0)
    wing_n = pose.get("wing_near", 12.0)
    wing_f = pose.get("wing_far", wing_n - 9.0)
    fan_n = pose.get("fan_near", 1.0)
    fan_f = pose.get("fan_far", fan_n * 0.96)
    tail_ang = pose.get("tail_ang", 184.0)
    tail_fan = pose.get("tail_fan", 1.0)
    head_dx = pose.get("head_dx", 0.0)
    head_dy = pose.get("head_dy", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    beak = pose.get("beak", 0.0)
    eye = pose.get("eye", "glow")
    eye_glow = pose.get("eye_glow", 1.0)
    vein_glow = pose.get("vein_glow", 0.6)
    wing_glow = pose.get("wing_glow", vein_glow)
    med_glow = pose.get("med_glow", 0.45)
    talon = pose.get("talon", 0.0)
    talon_n = pose.get("talon_near", talon + 8.0)
    hs = pose.get("hs", 0.95) * sc

    def T(lx, ly):
        rx_, ry_ = rot(lx * sc, ly * sc, tilt)
        return (cx + rx_, cy + ry_)

    # ---------- behind-unit FX (trails / speed lines) ----------
    for fx in pose.get("back_fx", []):
        _fx(cv, fx)

    # ---------- far wing ----------
    draw_wing(cv, T(-0.4, -6.4), 180.0 + wing_f + tilt, sc * 0.93, near=False, fan=fan_f, glow=wing_glow * 0.7, length=14.6)

    # ---------- tail ----------
    draw_tail(cv, T(-8.8, 0.8), tail_ang, sc, fan=tail_fan, glow=vein_glow)

    # ---------- body ----------
    draw_body(cv, T, sc, vein_glow)

    # ---------- talons ----------
    draw_talon(cv, T, (-0.2, 8.4), talon, sc, near=False)
    draw_talon(cv, T, (3.6, 8.2), talon_n, sc, near=True)

    # ---------- silver chest armour + wolf medallion ----------
    draw_chest(cv, T, sc, med_glow)

    # ---------- back / neck feather ruff (subtle) ----------
    for (x, y, a, sz, col, ed) in [(-7.4, -5.6, 211, 4.0, RAV_NAVY_L, RAV_BLUE),
                                   (5.0, -6.4, 202, 4.2, RAV_NAVY_L, RAV_ICE_D)]:
        _tuft_local(cv, T, x, y, a, sz, col, ed, ow=1.02)

    # ---------- gold gorget ----------
    draw_gorget(cv, T, sc)

    # ---------- near wing ----------
    draw_wing(cv, T(1.6, -6.2), 180.0 + wing_n + tilt, sc, near=True, fan=fan_n, glow=wing_glow, length=_WING_L)

    # ---------- head ----------
    hc = T(HEAD_L[0] + head_dx, HEAD_L[1] + head_dy)
    draw_head(cv, hc, tilt + head_tilt, hs, beak=beak, eye=eye, eye_glow=eye_glow)

    # ---------- screen-space FX ----------
    for fx in pose.get("fx", []):
        _fx(cv, fx)


# ---------------------------------------------------------------------------
# pose builders
# ---------------------------------------------------------------------------
def idle_poses():
    wn = [58.0, 14.0, -40.0, -2.0]
    wf = [48.0, 2.0, -50.0, -14.0]
    cxv = [32.0, 32.3, 32.1, 31.8]
    cyv = [32.0, 31.2, 30.4, 31.3]
    tiltv = [3.0, 0.0, -3.0, 0.0]
    tailv = [180.0, 187.0, 194.0, 187.0]
    tfv = [0.92, 1.0, 1.07, 1.0]
    htilt = [-2.0, 0.0, 3.0, 1.0]
    vein = [0.55, 0.78, 0.92, 0.62]
    poses = []
    for i in range(4):
        p = dict(cx=cxv[i], cy=cyv[i], tilt=tiltv[i], wing_near=wn[i], wing_far=wf[i],
                 fan_near=[0.98, 1.0, 1.03, 1.0][i], fan_far=[0.9, 0.94, 0.98, 0.94][i],
                 tail_ang=tailv[i], tail_fan=tfv[i], head_tilt=htilt[i], beak=[0.0, 0.0, 4.0, 0.0][i],
                 talon=[-8.0, -2.0, 6.0, 0.0][i], talon_near=[0.0, 4.0, 12.0, 6.0][i],
                 eye_glow=[1.0, 1.02, 1.1, 1.02][i], vein_glow=vein[i], wing_glow=vein[i],
                 med_glow=[0.5, 0.62, 0.78, 0.56][i])
        tt = tail_tip(p)
        fx = []
        if i == 0:
            fx.append(("spark", tt[0] + 1.0, tt[1] + 0.6, 1.15, RAV_ICE_L, 15))
        elif i == 1:
            fx.append(("spark", tt[0] - 0.6, tt[1] - 1.2, 1.35, CYAN_L, 20))
            fx.append(("glow", tt[0] + 0.5, tt[1], 3.2, CYAN, 46))
        elif i == 2:
            fx.append(("spark", tt[0] + 0.8, tt[1] - 0.4, 1.45, CYAN_L, 10))
            a = body_pt(p, 0.6, -8.8)
            b = body_pt(p, -2.0, -11.8)
            c = body_pt(p, -4.8, -9.0)
            fx.append(("bolt", [a, b, c], CYAN, 0.85, 120))
        else:
            fx.append(("spark", tt[0] - 0.4, tt[1] + 0.8, 1.1, CYAN, 25))
        p["fx"] = fx
        poses.append(p)
    return poses


def walk_poses():
    wn = [74.0, 40.0, -4.0, -54.0, -30.0, 24.0]
    wf = [60.0, 24.0, -20.0, -64.0, -44.0, 10.0]
    cxv = [31.4, 31.8, 32.3, 32.7, 32.3, 31.7]
    cyv = [31.9, 31.0, 30.2, 29.6, 30.2, 31.2]
    tiltv = [6.0, 3.0, -1.0, -4.0, -1.0, 3.5]
    fn = [0.9, 0.96, 1.02, 1.05, 1.0, 0.94]
    ff = [0.84, 0.9, 0.97, 1.0, 0.94, 0.88]
    tailv = [172.0, 180.0, 190.0, 198.0, 190.0, 180.0]
    tfv = [0.9, 1.0, 1.08, 1.1, 1.02, 0.94]
    htilt = [-3.0, -1.0, 2.0, 3.0, 1.0, -2.0]
    beakv = [7.0, 0.0, 0.0, 9.0, 3.0, 0.0]
    wglow = [0.7, 0.86, 0.96, 1.02, 0.9, 0.76]
    talv = [-20.0, -15.0, -8.0, -6.0, -10.0, -17.0]
    poses = []
    for i in range(6):
        p = dict(cx=cxv[i], cy=cyv[i], tilt=tiltv[i], wing_near=wn[i], wing_far=wf[i],
                 fan_near=fn[i], fan_far=ff[i], tail_ang=tailv[i], tail_fan=tfv[i],
                 head_tilt=htilt[i], head_dy=[0.2, 0.0, -0.2, -0.3, 0.0, 0.2][i],
                 beak=beakv[i], talon=talv[i], talon_near=talv[i] + 8.0,
                 eye_glow=[1.04, 1.0, 1.05, 1.12, 1.05, 1.0][i],
                 vein_glow=wglow[i], wing_glow=wglow[i], med_glow=[0.55, 0.72, 0.88, 1.0, 0.82, 0.62][i])
        # --- behind-unit electric tail trail + air streaks ---
        back = []
        tt = tail_tip(p)
        wob = [0.0, 0.9, -0.8, 0.5, -0.6, 0.8][i]
        trail1 = [(tt[0] + 1.5, tt[1] + 0.6), (tt[0] - 2.8, tt[1] - 1.2 + wob), (tt[0] - 6.2, tt[1] + 1.0 - wob * 0.6),
                  (tt[0] - 9.4, tt[1] - 0.6 + wob * 0.5)]
        trail1 = [(max(3.2, x), y) for x, y in trail1]
        back.append(("wisp", trail1, CYAN if i % 2 == 0 else CYAN_L, 1.2 if i in (2, 3, 4) else 0.92, 150))
        if i in (0, 2, 4):
            tt2 = _offs(tt, -1.0, -4.4)
            trail2 = [(tt2[0], tt2[1]), (max(3.6, tt2[0] - 3.4), tt2[1] - 1.6), (max(3.2, tt2[0] - 6.6), tt2[1] + 0.6)]
            back.append(("wisp", trail2, RAV_ICE_L, 0.8, 120))
        # air streaks (scroll leftwards through the cycle)
        for k in range(3):
            sx = 3.8 + ((i * 1.45 + k * 2.7) % 6.4)
            sy = [10.5, 21.5, 46.0][k] + ((i * 1.3 + k * 0.8) % 2.4)
            col = [RAV_ICE_L, CYAN_L, RAV_ICE][k]
            back.append(("streak", (sx, sy), (sx + 4.8, sy + 0.5), col, 0.85 if k == 1 else 0.7))
        p["back_fx"] = back
        fx = []
        if i in (1, 2, 3):
            fx.append(("spark", tt[0] - 4.4, tt[1] + 1.8 - wob, 1.0, CYAN_L, 20))
        if i == 3:
            fx.append(("glow", tt[0] - 2.0, tt[1] + 0.5, 3.4, CYAN, 55))
        p["fx"] = fx
        poses.append(p)
    return poses


def attack_poses():
    poses = []

    # f0: rears up, wings high, beak opens for the screech
    p = dict(cx=30.2, cy=31.0, tilt=-13.0, wing_near=64.0, wing_far=48.0, fan_near=0.86, fan_far=0.88,
             tail_ang=168.0, tail_fan=1.08, head_tilt=-9.0, beak=20.0, eye_glow=1.3,
             vein_glow=0.85, wing_glow=0.9, med_glow=0.85, talon=34.0, talon_near=42.0)
    bt = beak_tip(p)
    p["fx"] = [("glow", bt[0] + 1.2, bt[1] - 1.0, 5.6, CYAN, 72),
               ("spark", bt[0] + 4.4, bt[1] - 3.8, 1.5, CYAN_L, 20),
               ("spark", bt[0] + 2.4, bt[1] + 4.8, 1.2, BLUE_GLOW, 40),
               ("bolt", [(bt[0] + 0.8, bt[1] - 0.8), (bt[0] + 3.0, bt[1] - 2.4), (bt[0] + 5.0, bt[1] - 1.0)],
                CYAN_L, 0.95, 135)]
    poses.append(p)

    # f1: snaps forward, wing sweeps ahead, first bolt spat out
    p = dict(cx=33.0, cy=31.4, tilt=12.0, wing_near=16.0, wing_far=-2.0, fan_near=1.0, fan_far=0.98,
             tail_ang=192.0, tail_fan=1.06, head_tilt=6.0, beak=27.0, eye_glow=1.4,
             vein_glow=1.0, wing_glow=1.0, med_glow=1.0, talon=46.0, talon_near=52.0)
    bt = beak_tip(p)
    tt = tail_tip(p)
    p["back_fx"] = [("wisp", [(tt[0] + 1.0, tt[1]), (tt[0] - 3.2, tt[1] - 1.4),
                              (max(3.6, tt[0] - 6.6), tt[1] + 0.8)], CYAN, 1.05, 150)]
    p["fx"] = [("glow", bt[0] + 1.4, bt[1], 6.0, CYAN, 88),
               ("bolt", [bt, (bt[0] + 2.4, bt[1] - 2.0), (bt[0] + 4.4, bt[1] + 0.6), (61.4, 31.8)], CYAN_L, 1.3, 175),
               ("bolt", [bt, (bt[0] + 2.0, bt[1] + 2.4), (bt[0] + 4.6, bt[1] + 3.4), (61.0, 38.6)], CYAN, 1.0, 140),
               ("spark", 59.6, 26.8, 1.6, CYAN_L, 15), ("spark", 59.2, 42.6, 1.3, CYAN_L, 30),
               ("spark", bt[0] + 3.8, bt[1] - 5.6, 1.3, RAV_ICE_L, 25)]
    poses.append(p)

    # f2: peak lunge + electric burst
    p = dict(cx=33.2, cy=32.4, tilt=17.0, wing_near=-28.0, wing_far=-40.0, fan_near=1.06, fan_far=1.0,
             tail_ang=201.0, tail_fan=1.12, head_tilt=8.0, beak=31.0, eye_glow=1.5,
             vein_glow=1.15, wing_glow=1.1, med_glow=1.25, talon=54.0, talon_near=60.0)
    bt = beak_tip(p)
    tt = tail_tip(p)
    p["back_fx"] = [("wisp", [(tt[0] + 1.0, tt[1]), (tt[0] - 3.6, tt[1] - 1.6), (max(4.0, tt[0] - 7.2), tt[1] + 0.8)],
                     CYAN_L, 1.25, 160),
                    ("streak", (8.6, 20.4), (14.2, 19.8), RAV_ICE_L, 0.85),
                    ("streak", (6.6, 40.0), (12.6, 39.6), CYAN_L, 0.8)]
    mg = body_pt(p, 5.8, 0.2)
    p["fx"] = [("glow", mg[0], mg[1], 6.2, BLUE_GLOW, 95),
               ("glow", bt[0] + 1.2, bt[1] + 1.0, 6.6, CYAN, 96),
               ("burst", 58.4, 44.6, 3.3, CYAN_L),
               ("bolt", [(bt[0] + 0.8, bt[1] + 0.2), (bt[0] + 2.8, bt[1] + 0.8), (bt[0] + 4.0, bt[1] + 3.4),
                         (61.4, 43.2)], CYAN_L, 1.3, 180),
               ("bolt", [(bt[0] + 0.8, bt[1] - 0.6), (bt[0] + 3.0, bt[1] - 2.6), (bt[0] + 4.8, bt[1] - 2.2),
                         (61.8, 35.2)], CYAN_L, 1.15, 170),
               ("bolt", [(bt[0] - 0.2, bt[1] + 3.4), (bt[0] + 1.2, bt[1] + 6.2), (bt[0] + 0.2, bt[1] + 8.8)],
                CYAN, 0.95, 145),
               ("spark", 60.2, 30.6, 1.7, CYAN_L, 10), ("spark", 61.4, 39.4, 1.4, WHITE, 20),
               ("spark", 57.6, 50.4, 1.4, CYAN_L, 35), ("spark", 51.4, 21.4, 1.3, RAV_ICE_L, 25),
               ("spark", 47.4, 50.2, 1.2, BLUE_GLOW, 15)]
    poses.append(p)

    # f3: follow-through, wings rising, arcs fading
    p = dict(cx=32.6, cy=31.2, tilt=5.0, wing_near=48.0, wing_far=32.0, fan_near=0.96, fan_far=0.92,
             tail_ang=186.0, tail_fan=1.04, head_tilt=2.0, beak=10.0, eye_glow=1.15,
             vein_glow=0.8, wing_glow=0.76, med_glow=0.72, talon=28.0, talon_near=34.0)
    bt = beak_tip(p)
    tt = tail_tip(p)
    p["back_fx"] = [("wisp", [(tt[0] + 1.0, tt[1]), (tt[0] - 3.0, tt[1] - 1.0), (max(4.0, tt[0] - 6.0), tt[1] + 0.6)],
                     CYAN, 0.9, 120)]
    p["fx"] = [("glow", bt[0] + 1.0, bt[1] + 1.0, 4.4, CYAN, 52),
               ("bolt", [(bt[0] + 0.6, bt[1] - 0.6), (bt[0] + 2.6, bt[1] - 2.0), (bt[0] + 4.2, bt[1] + 0.4),
                         (bt[0] + 5.8, bt[1] + 2.6)], CYAN, 0.9, 120),
               ("spark", 59.4, 33.6, 1.3, CYAN_L, 20), ("spark", 57.8, 44.2, 1.2, CYAN, 35)]
    poses.append(p)
    return poses


def death_poses():
    poses = []

    # f0: struck head-on - body snaps back, wings flung open, hit burst
    p = dict(cx=30.2, cy=29.2, tilt=-20.0, wing_near=52.0, wing_far=34.0, fan_near=0.94, fan_far=1.12,
             tail_ang=172.0, tail_fan=1.0, head_tilt=-10.0, beak=24.0, eye_glow=1.1,
             vein_glow=0.55, wing_glow=0.55, med_glow=0.5, talon=30.0, talon_near=38.0)
    p["fx"] = [("burst", 49.0, 20.6, 4.8, FIRE_L),
               ("spark", 56.6, 17.4, 1.7, FIRE_L, 15), ("spark", 52.4, 30.2, 1.4, CYAN_L, 30),
               ("spark", 43.6, 10.6, 1.3, FIRE, 20), ("spark", 55.4, 24.6, 1.2, FIRE_L, 40),
               ("feather", 57.6, 28.6, -20, 4.6, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 52.6, 35.6, 28, 4.0, RAV_NAVY, RAV_BLUE)]
    poses.append(p)

    # f1: knocked into a backward tumble
    p = dict(cx=30.6, cy=31.4, tilt=-66.0, wing_near=40.0, wing_far=-30.0, fan_near=0.92, fan_far=1.06,
             tail_ang=116.0, tail_fan=1.05, head_tilt=-6.0, beak=18.0, eye="dim", eye_glow=0.4,
             vein_glow=0.48, wing_glow=0.42, med_glow=0.35, talon=24.0, talon_near=32.0)
    p["fx"] = [("bolt", [(40.0, 12.6), (43.2, 15.4), (41.4, 18.6), (45.0, 20.2)], CYAN, 0.95, 135),
               ("puff", 55.4, 18.2, 2.4, SMOKE), ("puff", 50.8, 42.8, 1.9, SIL_L),
               ("feather", 49.0, 14.0, 35, 4.4, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 53.2, 24.6, -15, 3.8, RAV_NAVY, RAV_BLUE),
               ("feather", 44.6, 50.4, 70, 4.2, RAV_NAVY_L, RAV_ICE_D),
               ("spark", 57.6, 28.4, 1.4, CYAN_L, 15), ("spark", 38.6, 10.2, 1.3, FIRE_L, 25),
               ("spark", 55.0, 49.6, 1.3, FIRE, 10)]
    poses.append(p)

    # f2: rolled over, falling fast
    p = dict(cx=32.2, cy=32.0, tilt=-158.0, wing_near=30.0, wing_far=52.0, fan_near=0.9, fan_far=1.04,
             tail_ang=20.0, tail_fan=1.0, head_tilt=0.0, beak=12.0, eye="x", eye_glow=0.0,
             vein_glow=0.38, wing_glow=0.34, med_glow=0.2, talon=26.0, talon_near=34.0)
    p["fx"] = [("bolt", [(30.0, 16.4), (33.6, 20.2), (31.0, 23.8), (35.2, 26.4)], CYAN_L, 1.0, 150),
               ("puff", 48.2, 14.2, 2.5, SMOKE), ("puff", 12.6, 29.2, 2.0, SIL_L),
               ("feather", 10.2, 20.6, 30, 4.0, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 54.4, 22.6, -40, 4.4, RAV_NAVY, RAV_BLUE),
               ("feather", 56.6, 32.2, 60, 3.8, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 46.0, 53.6, 10, 4.0, RAV_NAVY, RAV_BLUE),
               ("spark", 58.4, 17.4, 1.5, CYAN_L, 20), ("spark", 38.6, 10.4, 1.4, FIRE_L, 15),
               ("spark", 8.6, 38.6, 1.3, CYAN, 30), ("spark", 55.6, 51.6, 1.3, FIRE, 25)]
    poses.append(p)

    # f3: inverted plunge toward the ground
    p = dict(cx=32.4, cy=36.4, tilt=-205.0, wing_near=-14.0, wing_far=12.0, fan_near=0.85, fan_far=0.95,
             tail_ang=340.0, tail_fan=0.95, head_tilt=4.0, beak=15.0, eye="x", eye_glow=0.0,
             vein_glow=0.3, wing_glow=0.28, med_glow=0.15, talon=40.0, talon_near=48.0)
    p["back_fx"] = [("streak", (15.0, 4.4), (15.6, 11.6), RAV_ICE_L, 0.85),
                    ("streak", (22.6, 2.2), (22.8, 8.4), CYAN_L, 0.8),
                    ("streak", (49.6, 4.2), (49.2, 11.4), RAV_ICE_L, 0.85),
                    ("streak", (42.6, 13.2), (42.4, 18.6), RAV_ICE_L, 0.75)]
    p["fx"] = [("feather", 9.6, 19.4, 60, 4.0, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 55.4, 17.8, 100, 4.4, RAV_NAVY, RAV_BLUE),
               ("feather", 58.0, 44.4, 140, 4.0, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 8.2, 41.8, 80, 3.8, RAV_NAVY, RAV_BLUE),
               ("puff", 52.0, 51.8, 2.0, SMOKE),
               ("spark", 10.6, 9.6, 1.5, CYAN_L, 20), ("spark", 56.4, 7.8, 1.4, FIRE_L, 15),
               ("spark", 60.0, 26.0, 1.4, CYAN, 30), ("spark", 6.4, 52.0, 1.3, FIRE, 20)]
    poses.append(p)

    # f4: crashed on the ground - feathers, dying sparks and rising wisps
    p = dict(cx=32.0, cy=46.0, tilt=-78.0, scale=0.94, wing_near=80.0, wing_far=64.0, fan_near=0.9, fan_far=1.05,
             tail_ang=205.0, tail_fan=1.02, head_tilt=8.0, beak=16.0, eye="x", eye_glow=0.0,
             vein_glow=0.3, wing_glow=0.28, med_glow=0.1, talon=30.0, talon_near=40.0)
    p["fx"] = [("wisp", [(30.0, 27.8), (33.4, 22.4), (29.6, 17.0), (33.0, 11.0), (29.8, 5.6)], CYAN, 1.45, 155),
               ("wisp", [(38.0, 26.0), (40.8, 21.0), (37.6, 16.0), (41.0, 10.6)], CYAN_L, 1.0, 135),
               ("feather", 48.6, 44.3, 12, 4.6, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 53.6, 51.4, -24, 4.0, RAV_NAVY, RAV_BLUE),
               ("feather", 20.6, 43.0, 150, 4.2, RAV_NAVY_L, RAV_ICE_D),
               ("feather", 42.6, 28.4, 55, 3.8, RAV_NAVY, RAV_BLUE),
               ("spark", 27.0, 7.8, 1.8, CYAN_L, 20), ("spark", 40.0, 16.0, 1.4, CYAN, 15),
               ("spark", 50.6, 39.8, 1.3, FIRE_L, 25), ("spark", 18.6, 50.0, 1.2, FIRE, 35),
               ("bolt", [(25.2, 41.8), (22.2, 38.8), (24.0, 35.8), (21.0, 33.6)], CYAN, 0.85, 120)]
    poses.append(p)
    return poses


def render(poses):
    strip = Image.new("RGBA", (W * 2 * len(poses), H * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(W, H)
        draw_storm_raven(cv, p)
        cell = cv.finish()
        strip.paste(cell, (i * W * 2, 0), cell)
    return strip


if __name__ == "__main__":
    from PIL import ImageDraw
    strips = {
        "idle": render(idle_poses()),
        "walk": render(walk_poses()),
        "attack": render(attack_poses()),
        "death": render(death_poses()),
    }
    scale = 3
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
    sheet.save("_debug_storm_raven.png")
    print("saved", sheet.size)
