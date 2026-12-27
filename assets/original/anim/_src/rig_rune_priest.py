"""Rune Priest (rune_priest) - hooded Space Wolf psyker with wolf-skull staff and cloak.
64x64 art grid -> 128x128 cell.
"""
from __future__ import annotations

import math
from puppet import *

FIT_SCALE = 0.95

W = H = 64
GY = 63.0
ANKLE_Y = 60.1

P_HAIR = "#c9d2dd"
P_HAIR_L = "#f0f5fb"
P_HAIR_D = "#8b99ad"
P_HAIR_DD = "#5a677c"


def shade_cols(near: bool):
    if near:
        return dict(armor=ICE, armor_l=ICE_L, armor_d=ICE_D, boot=ICE_D, boot_l=ICE, boot_d=NAVY,
                    trim=GOLD, trim_l=GOLD_L, trim_d=GOLD_D, glove=ICE_D, glove_l=ICE, glove_d=NAVY)
    return dict(armor=ICE_D, armor_l=ICE, armor_d=ICE_DD, boot=NAVY_L, boot_l=ICE_D, boot_d=NAVY,
                trim=GOLD_D, trim_l=GOLD, trim_d=GOLD_DD, glove=NAVY_L, glove_l=ICE_D, glove_d=NAVY)


def draw_boot(cv, ankle, pitch, near):
    c = shade_cols(near)
    pts = [(-2.6, -2.8), (2.0, -3.0), (2.7, -1.3), (4.4, -0.5), (5.8, 0.6), (6.0, 2.1),
           (5.0, 2.8), (-2.7, 2.8), (-3.3, 1.5), (-3.1, -1.1)]
    cv.poly(tf(pts, ankle[0], ankle[1], pitch), c["boot"], OUT, 1.2)
    cv.poly(tf([(-2.1, -2.1), (1.5, -2.2), (2.0, -1.0), (0.5, 0.0), (-2.2, -0.2)], ankle[0], ankle[1], pitch), c["boot_l"], None)
    cv.poly(tf([(-2.9, 1.8), (5.5, 1.8), (4.9, 2.6), (-2.5, 2.6)], ankle[0], ankle[1], pitch), c["boot_d"], None)
    cv.poly(tf([(3.2, -0.6), (5.8, 0.4), (5.9, 1.9), (3.7, 2.0)], ankle[0], ankle[1], pitch), c["trim"], OUT, 0.9)
    cv.line(tf([(3.8, 0.2), (5.0, 0.8)], ankle[0], ankle[1], pitch), c["trim_l"], 0.55)
    cuff = tf([(-2.0, -3.0)], ankle[0], ankle[1], pitch)[0]
    cv.ellipse(cuff[0], cuff[1], 3.1, 1.6, c["trim"] if near else c["trim_d"], OUT, 0.85, deg=pitch)


def draw_leg(cv, hip, ankle, pitch, near, bend=-1):
    c = shade_cols(near)
    knee, ank = ik(hip, ankle, 7.7, 8.0, bend)
    cv.capsule(hip, knee, 3.25, 2.65, NAVY_L if near else NAVY, OUT, 1.2)
    cv.capsule(knee, ank, 2.65, 2.35, c["armor_d"], OUT, 1.2)
    cv.capsule(lerp_pt(knee, ank, 0.28), lerp_pt(knee, ank, 0.7), 1.25, 1.15, c["armor"], None)
    cv.ellipse(knee[0], knee[1], 3.0, 2.7, c["trim"], OUT, 1.0, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.15, knee[1] - 0.1, 1.95, 1.75, c["armor"], OUT, 0.75, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.55, knee[1] - 0.65, 0.9, 0.65, c["armor_l"], None)
    draw_boot(cv, ank, pitch, near)
    return knee, ank


def draw_sleeve_arm(cv, sh, hand, near=True, bend=1, l1=6.1, l2=6.1, hand_kind="glove", hand_angle=0.0):
    """Robe-sleeved arm with a flared cuff. hand_kind: glove / open / glove_staff."""
    base = NAVY_L if near else NAVY
    hi = ICE_D if near else NAVY_L
    cuff_c = "#2b5f86" if near else "#1c415f"
    trim = GOLD if near else GOLD_D
    triml = GOLD_L if near else GOLD
    el, hd = ik(sh, hand, l1, l2, bend)
    # upper sleeve
    cv.capsule(sh, el, 3.5, 3.25, base, OUT, 1.3)
    cv.line([lerp_pt(sh, el, 0.22), lerp_pt(sh, el, 0.78)], hi, 0.95)
    # forearm sleeve, flaring toward the wrist
    cv.capsule(el, lerp_pt(el, hd, 0.72), 3.15, 3.6, base, OUT, 1.3)
    cv.line([lerp_pt(el, hd, 0.22), lerp_pt(el, hd, 0.6)], hi, 0.85)
    # elbow fold
    cv.circle(el[0], el[1], 2.65, base, OUT, 1.15)
    cv.ellipse(el[0] - 0.2, el[1] - 0.3, 1.4, 1.0, hi, None, deg=angle_of(sh, el))
    # flared cuff
    w1, w2 = lerp_pt(el, hd, 0.60), lerp_pt(el, hd, 0.94)
    cv.capsule(w1, w2, 3.6, 4.65, cuff_c, OUT, 1.3)
    cv.line([lerp_pt(w1, w2, 0.32), lerp_pt(w1, w2, 0.86)], ICE, 0.85)
    # gold cuff trim band at wrist
    cv.capsule(lerp_pt(w1, w2, 0.70), lerp_pt(w1, w2, 0.98), 4.35, 4.55, trim, OUT, 1.05)
    cv.line([lerp_pt(w1, w2, 0.80), lerp_pt(w1, w2, 0.96)], triml, 0.6)
    # rune stitch on cuff
    c = lerp_pt(w1, w2, 0.44)
    cv.line([polar(c, angle_of(el, hd) + 90, 1.7), polar(c, angle_of(el, hd) - 90, 1.7)], CYAN, 0.75)
    cv.line([polar(c, angle_of(el, hd) + 45, 1.2), polar(c, angle_of(el, hd) - 135, 1.2)], CYAN_L, 0.65)
    return el, hd


def draw_open_hand(cv, hand, angle=0.0, glow=0.0, skin=True):
    # palm
    if glow > 0:
        cv.glow(hand[0], hand[1], 6.5 * glow, BLUE_GLOW, 65)
    col = SKIN if skin else ICE_D
    hi = SKIN_L if skin else ICE
    cv.ellipse(hand[0], hand[1], 2.65, 2.35, col, OUT, 1.1, deg=angle)
    cv.ellipse(hand[0] - 0.4, hand[1] - 0.5, 1.4, 0.9, hi, None, deg=angle)
    # fingers splayed upward / forward
    for i, (a, ln, r) in enumerate([(-42, 3.2, 0.95), (-14, 3.9, 1.0), (14, 3.7, 0.95), (42, 2.9, 0.85)]):
        base = polar(hand, angle + a * 0.55 - 90, 1.4)
        tip = polar(base, angle + a - 90, ln)
        cv.capsule(base, tip, r * 0.95, r * 0.72, col, OUT, 0.85)
    # thumb
    base = polar(hand, angle + 165, 1.4)
    tip = polar(base, angle + 155, 2.6)
    cv.capsule(base, tip, 0.95, 0.72, col, OUT, 0.85)
    # palm rune
    pc = polar(hand, angle - 90, 0.1)
    cv.line([polar(pc, angle, 1.2), polar(pc, angle + 90, 1.3)], CYAN, 0.7)
    cv.line([polar(pc, angle + 180, 1.2), polar(pc, angle + 270, 1.0)], CYAN_L, 0.65)


def draw_glove(cv, hand, angle=0.0, near=True, r=2.65):
    c = shade_cols(near)
    cv.circle(hand[0], hand[1], r, c["glove"], OUT, 1.15)
    cv.ellipse(hand[0] - 0.4, hand[1] - 0.55, r * 0.55, r * 0.35, c["glove_l"], None, deg=-25)
    for k in (-0.7, 0.15, 1.0):
        cv.line([(hand[0] + k, hand[1] + 0.5), (hand[0] + k + 0.25, hand[1] + 1.55)], c["glove_d"], 0.5)


def draw_flame(cv, cx, cy, size=1.0, phase=0.0, glow=0.8):
    """Cyan rune flame rising from (cx,cy)."""
    if glow > 0:
        cv.glow(cx, cy - 3.0 * size, 7.0 * size, BLUE_GLOW, int(80 * glow))
    s = size
    wob = math.sin(phase)
    wob2 = math.cos(phase * 1.3)
    # outer flame
    outer = [(cx, cy - 1.0 * s), (cx - 3.6 * s + wob * 0.8, cy - 3.2 * s), (cx - 4.0 * s + wob2 * 0.8, cy - 6.3 * s),
             (cx - 2.4 * s + wob * 1.2, cy - 8.8 * s), (cx - 1.2 * s + wob2 * 1.4, cy - 11.2 * s), (cx + 0.6 * s + wob * 1.0, cy - 8.4 * s),
             (cx + 2.8 * s + wob2 * 0.8, cy - 9.6 * s), (cx + 3.8 * s + wob * 0.5, cy - 6.4 * s), (cx + 3.2 * s, cy - 3.2 * s),
             (cx + 1.4 * s, cy - 0.8 * s)]
    cv.blob(outer, CYAN, OUT, 1.2, steps=5)
    # mid flame
    mid = [(cx, cy - 1.4 * s), (cx - 2.2 * s + wob * 0.5, cy - 3.4 * s), (cx - 2.4 * s + wob2 * 0.6, cy - 5.8 * s),
           (cx - 0.8 * s + wob * 0.9, cy - 8.2 * s), (cx + 0.8 * s + wob2 * 0.8, cy - 6.0 * s), (cx + 2.2 * s, cy - 3.4 * s),
           (cx + 0.9 * s, cy - 1.2 * s)]
    cv.blob(mid, CYAN_L, None, steps=5)
    # hot core
    core = [(cx, cy - 1.8 * s), (cx - 1.1 * s, cy - 3.4 * s), (cx - 0.2 * s + wob * 0.5, cy - 5.2 * s),
            (cx + 1.0 * s, cy - 3.4 * s)]
    cv.poly(smooth_closed(core, 5), WHITE, None)
    # rune mote shapes
    for i, (ox, oy, r) in enumerate([(-4.8, -7.6, 1.0), (4.4, -9.2, 0.9), (1.8, -11.8, 1.1), (-1.8, -12.8, 0.8)]):
        px, py = cx + ox * s, cy + oy * s + math.sin(phase + i * 1.7) * 0.8
        spark(cv, px, py, r * s * 0.9, CYAN_L if i % 2 else CYAN, WHITE, deg=phase * 20 + i * 30, outline=OUT)


def draw_staff(cv, bottom, tilt=2.0, length=47.0, glow=1.0, bolt=0.0, seed=1, hand_y=0.48):
    """Rune staff with a wolf-skull top and storm-crackle. bottom = foot of the staff."""
    top = vadd(bottom, rot(0, -length, tilt))
    grip = lerp_pt(bottom, top, hand_y)
    ang = angle_of(bottom, top)

    # glow behind top
    if glow > 0:
        cv.glow(top[0], top[1] - 1.5, 10.5 * glow, BLUE_GLOW, int(85 * glow))

    # ---- shaft ----
    cv.capsule(bottom, top, 1.65, 1.95, WOOD, OUT, 1.25)
    cv.line([polar(lerp_pt(bottom, top, 0.05), tilt + 180, 0.55), polar(lerp_pt(bottom, top, 0.92), tilt + 180, 0.65)], WOOD_L, 0.8)
    # ice-blue wrappings
    for t in (0.22, 0.30, 0.62, 0.70):
        c = lerp_pt(bottom, top, t)
        cv.capsule(polar(c, ang + 90, 2.15), polar(c, ang - 90, 2.15), 0.75, 0.75, ICE_D, OUT, 0.7)
        cv.line([polar(c, ang + 90, 1.4), polar(c, ang - 90, 1.4)], ICE_L, 0.5)
    # glowing runes carved into shaft
    for t in (0.36, 0.50, 0.78, 0.86):
        c = lerp_pt(bottom, top, t)
        if t in (0.50, 0.36):
            continue  # hand region
        cv.line([polar(c, ang + 90, 1.2), polar(c, ang - 90, 1.2)], CYAN, 0.75)
        cv.line([polar(c, ang + 45, 0.9), polar(c, ang - 135, 0.9)], CYAN_L, 0.65)
    # gold bands
    for t in (0.08, 0.58, 0.93):
        c = lerp_pt(bottom, top, t)
        cv.capsule(polar(c, ang + 90, 2.15), polar(c, ang - 90, 2.15), 0.72, 0.72, GOLD, OUT, 0.65)
    # ferrule (ground spike)
    cv.poly([polar(bottom, ang + 90, 1.8), polar(bottom, ang + 180, 3.4), polar(bottom, ang - 90, 1.8), polar(bottom, ang, 1.4)], GOLD, OUT, 0.95)
    cv.poly([polar(bottom, ang + 180, 3.0), polar(bottom, ang + 90, 0.9), polar(bottom, ang, 0.8)], GOLD_L, None)

    # ---- wolf skull head ----
    def S(x, y):
        rx, ry = rot(x, y, tilt)
        return (top[0] + rx, top[1] + ry)

    # frost crystal spikes (halo behind skull)
    for a, ln, w in [(-150, 6.2, 1.9), (-95, 7.0, 2.1), (-35, 6.8, 2.0), (15, 5.6, 1.8), (165, 5.4, 1.7)]:
        tip = polar(top, tilt + a, ln)
        b = polar(top, tilt + a + 90, w)
        c = polar(top, tilt + a - 90, w)
        cv.poly([b, tip, c], FROST_M, OUT, 0.95)
        cv.poly([lerp_pt(b, tip, 0.25), tip, lerp_pt(c, tip, 0.55)], FROST_L, None)

    # skull ears / small horns
    for sgn, pts in [(-1, [(-3.4, -2.4), (-4.8, -7.4), (-1.0, -3.6)]), (1, [(1.4, -3.8), (3.4, -8.0), (4.4, -2.6)])]:
        cv.poly([S(*p) for p in pts], BONE, OUT, 1.1)
        cv.poly([S(*(pts[0][0] * 0.82 if sgn < 0 else pts[0][0] * 0.82, pts[0][1] * 0.75), ) if False else S((pts[0][0] * 0.75 + pts[1][0] * 0.25), (pts[0][1] * 0.75 + pts[1][1] * 0.25))], BONE_D, None)
    # cranium
    skull = [(-3.8, -1.6), (-2.2, -4.0), (0.8, -4.6), (3.4, -3.4), (5.2, -1.2), (5.6, 1.2), (4.0, 2.8),
             (1.4, 3.4), (-1.4, 4.2), (-3.2, 2.6), (-4.2, 0.2)]
    cv.blob([S(*p) for p in skull], BONE, OUT, 1.35)
    # snout / muzzle (right side)
    muzzle = [(3.0, 0.4), (6.8, -0.2), (8.6, 1.2), (8.0, 3.0), (5.6, 3.8), (3.0, 3.2)]
    cv.blob([S(*p) for p in muzzle], BONE, OUT, 1.2)
    cv.blob([S(*(p)) for p in [(4.0, 0.8), (7.4, 0.6), (7.6, 2.0), (5.0, 2.4)]], BONE_D, None)
    # cranium highlight
    cv.blob([S(*p) for p in [(-2.8, -1.8), (0.0, -3.6), (2.6, -2.6), (1.0, -1.4), (-2.0, -0.6)]], WHITE, None)
    # forehead crack / rune
    cv.line([S(0.2, -3.8), S(-0.2, -2.0), S(0.8, -1.0)], GOLD_D, 0.75)
    # eye sockets (glowing)
    for ex, ey, er in [(-1.4, 0.2, 2.0), (3.0, 0.0, 1.75)]:
        e = S(ex, ey)
        if glow > 0:
            cv.glow(e[0], e[1], 3.6 * glow, CYAN, int(95 * glow))
        cv.ellipse(e[0], e[1], er, er * 0.85, OUT, OUT, 0.7, deg=tilt)
        cv.ellipse(e[0] + 0.25, e[1], er * 0.52, er * 0.48, CYAN_L, None, deg=tilt)
        cv.circle(e[0] + 0.35, e[1] - 0.2, er * 0.22, WHITE, None)
    # nose hole
    cv.ellipse(*S(7.4, 1.2), 1.05, 0.85, OUT, OUT, 0.5, deg=tilt)
    # upper fangs + jaw
    for fx, fy, fl in [(4.4, 3.0, 2.8), (6.6, 2.6, 2.3), (8.0, 2.4, 1.8)]:
        p0 = S(fx - 0.62, fy)
        p1 = S(fx + 0.62, fy)
        tip = S(fx + 0.05, fy + fl)
        cv.poly([p0, p1, tip], WHITE, OUT, 0.75)
    jaw = [(0.6, 4.2), (5.0, 4.4), (7.6, 4.4), (7.2, 6.4), (4.2, 6.8), (0.8, 5.8)]
    cv.blob([S(*p) for p in jaw], BONE_D, OUT, 1.1)
    for fx, fy, fl in [(2.6, 4.6, -1.9), (5.4, 4.8, -1.6)]:
        p0 = S(fx - 0.55, fy)
        p1 = S(fx + 0.55, fy)
        tip = S(fx + 0.05, fy + fl)
        cv.poly([p0, p1, tip], WHITE, OUT, 0.7)
    # gold collar under skull
    cv.capsule(polar(top, ang + 90, 3.6), polar(top, ang - 90, 3.6), 0.95, 0.95, GOLD, OUT, 0.85)
    cv.circle(*polar(top, ang + 90, 3.2), 0.85, CYAN_L, OUT, 0.5)

    # ---- storm crackle ----
    if bolt > 0.05:
        b = bolt
        # main arcs from the crown / eyes
        start = S(1.4, -4.0)
        end1 = polar(start, tilt - 62, 5.0 * b + 1.5)
        mid = lerp_pt(start, end1, 0.5)
        lightning(cv, start[0], start[1], end1[0], end1[1], seed=seed, amp=1.6 + 0.8 * b, color=CYAN_L, width=0.95 + 0.12 * b, glow=True, n=3)
        start2 = S(-3.6, -1.0)
        end2 = polar(start2, tilt + 188, 4.6 * b + 1.4)
        lightning(cv, start2[0], start2[1], end2[0], end2[1], seed=seed + 7, amp=1.4 + 0.6 * b, color=CYAN, width=0.85 + 0.1 * b, glow=True, n=3)
        if b > 0.8:
            start3 = S(7.8, 1.8)
            end3 = polar(start3, tilt + 16, 4.4 * b)
            lightning(cv, start3[0], start3[1], end3[0], end3[1], seed=seed + 13, amp=1.8, color=CYAN_L, width=1.0, glow=True, n=3)
        # sparks at crown
        for i in range(2 if b < 1.2 else 4):
            sp = polar(top, tilt - 100 + i * 40, 6.5 + (i % 2) * 2.5)
            spark(cv, sp[0], sp[1], 1.1 + 0.35 * b, CYAN_L, WHITE, deg=seed * 17 + i * 25, outline=OUT)
    return top, grip


def draw_cape(cv, pelvis, sway=0.0, lift=0.0, lean=0.0):
    px, py = pelvis
    def P(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)
    top_a = P(-5.8, -14.2)
    top_b = P(-0.6, -12.6)
    # big wind-blown cloak silhouette
    cape = [top_a, top_b, (px - 7.0, py - 1.5), (px - 15.5 + sway * 0.8, py + 2.5 - lift * 0.4),
            (px - 21.0 + sway * 1.6, py + 8.5 - lift), (px - 19.2 + sway * 2.0, py + 13.6 - lift),
            (px - 15.0 + sway * 1.8, py + 11.4 - lift * 0.6), (px - 12.4 + sway * 1.6, py + 14.6 - lift * 0.5),
            (px - 8.8 + sway * 1.2, py + 11.0 - lift * 0.3), (px - 5.0 + sway * 0.6, py + 12.4), (px - 1.4, py + 5.8)]
    cv.poly(cape, NAVY, OUT, 1.4)
    # lighter inner fold
    inner = [P(-4.8, -12.2), P(-1.2, -11.0), (px - 7.8, py - 2.0), (px - 15.4 + sway * 1.0, py + 3.6 - lift * 0.5),
             (px - 18.0 + sway * 1.5, py + 9.2 - lift), (px - 15.8 + sway * 1.6, py + 7.6 - lift * 0.7),
             (px - 12.2 + sway * 1.2, py + 10.4 - lift * 0.4), (px - 8.0 + sway * 0.9, py + 7.4 - lift * 0.2), (px - 3.2, py + 3.6)]
    cv.poly(inner, NAVY_L, None)
    # icy-blue fold streak
    cv.line([P(-4.4, -9.4), (px - 9.6 + sway * 0.4, py - 1.4), (px - 15.0 + sway * 0.9, py + 5.4 - lift * 0.5)], ICE_D, 1.5)
    cv.line([P(-3.8, -10.0), (px - 8.8 + sway * 0.4, py - 2.0), (px - 13.8 + sway * 0.8, py + 4.0 - lift * 0.4)], ICE, 0.8)
    # gold border along the hem
    hem = [(px - 20.2 + sway * 1.9, py + 12.2 - lift), (px - 15.0 + sway * 1.9, py + 10.0 - lift * 0.6),
           (px - 12.4 + sway * 1.7, py + 12.9 - lift * 0.5), (px - 9.0 + sway * 1.3, py + 9.6 - lift * 0.3),
           (px - 5.0 + sway * 0.7, py + 11.0)]
    cv.line(hem, OUT, 2.1)
    cv.line(hem, GOLD, 1.15)
    # arcane runes stitched on cloak
    for (x, y, ang) in [(-9.6, 1.8, 70), (-12.6, 5.6, 62), (-6.2, 3.2, 80)]:
        c = (px + x + sway * 0.7, py + y)
        cv.line([polar(c, ang, 2.0), polar(c, ang + 180, 2.0)], CYAN, 0.95)
        cv.line([polar(c, ang + 50, 1.5), polar(c, ang + 180, 1.5)], CYAN_L, 0.75)
        cv.line([polar(c, ang - 50, 1.5), polar(c, ang + 180, 1.5)], CYAN_L, 0.75)


def draw_robe_skirt(cv, pelvis, lean=0.0, sway=0.0, front_sway=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)
    # back-left panel (longer)
    back = [T(-7.4, 0.0), T(-0.6, 0.6), T(-1.2 + sway * 0.3, 9.6), T(-4.6 + sway, 11.2), T(-8.6 + sway * 0.7, 9.2)]
    cv.poly(back, NAVY, OUT, 1.25)
    cv.line([T(-7.6 + sway * 0.6, 8.4), T(-4.6 + sway, 10.2), T(-2.2 + sway * 0.4, 9.0)], GOLD, 1.0)
    # front-left panel (covers near thigh top; split opens forward)
    front = [T(-1.8, 0.4), T(5.0, 0.8), T(6.6 + front_sway * 0.6, 7.8), T(4.2 + front_sway, 10.4),
             T(1.6 + front_sway * 0.7, 8.6), T(-1.6 + front_sway * 0.4, 10.2), T(-3.0, 5.0)]
    cv.poly(front, NAVY_L, OUT, 1.3)
    cv.poly([T(-0.6, 1.4), T(4.0, 1.8), T(5.2 + front_sway * 0.5, 6.8), T(3.6 + front_sway, 8.6), T(0.6 + front_sway * 0.4, 7.4), T(-1.4, 4.6)], ICE_D, None)
    cv.line([T(4.8 + front_sway * 0.5, 7.6), T(4.0 + front_sway, 9.6), T(2.0 + front_sway * 0.8, 8.2)], GOLD, 1.05)
    cv.line([T(2.2, 2.2), T(3.4 + front_sway * 0.3, 5.4), T(5.0 + front_sway * 0.5, 5.0)], CYAN, 0.85)
    # frost rune column
    cv.line([T(1.6, 3.2), T(2.4 + front_sway * 0.3, 6.8)], CYAN_L, 0.8)
    cv.line([T(0.6, 5.4), T(3.2 + front_sway * 0.4, 5.0)], CYAN_L, 0.75)


def draw_torso(cv, pelvis, lean=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # hip / robe waist
    cv.blob([T(-6.4, -1.4), T(-0.4, -2.6), T(5.4, -1.6), T(6.2, 1.8), T(1.0, 3.2), T(-5.2, 2.8), T(-7.0, 0.8)], NAVY_L, OUT, 1.25)
    cv.blob([T(-4.8, -0.6), T(0.6, -1.4), T(4.8, -0.6), T(4.2, 1.0), T(-0.2, 1.5), T(-4.8, 0.8)], ICE_D, None)

    # light cuirass over robes
    torso = [T(-7.6, -13.0), T(-2.0, -15.4), T(5.0, -14.2), T(8.8, -9.6), T(8.2, -3.0), T(5.2, 0.6),
             T(-0.6, 1.0), T(-6.0, -0.2), T(-8.4, -5.2), T(-9.0, -9.8)]
    cv.blob(torso, ICE_D, OUT, 1.4)
    # light plate upper chest
    cv.blob([T(-6.4, -11.8), T(-1.8, -14.0), T(3.6, -13.0), T(6.6, -9.8), T(6.2, -5.2), T(0.8, -4.4), T(-5.2, -5.6), T(-7.6, -8.6)], ICE, OUT, 1.05)
    cv.blob([T(-5.6, -11.2), T(-2.0, -13.0), T(1.6, -12.2), T(0.0, -9.6), T(-4.4, -8.2), T(-6.6, -9.2)], ICE_L, None)
    cv.blob([T(-5.0, -6.2), T(0.2, -4.8), T(5.8, -5.6), T(5.6, -3.2), T(0.0, -2.8), T(-5.4, -4.0)], ICE_D, None)
    # gold collar / shoulder yoke
    coll = [T(-6.2, -14.2), T(-0.6, -16.6), T(6.0, -14.6), T(5.2, -12.2), T(-0.6, -13.8), T(-5.4, -12.0)]
    cv.poly(coll, GOLD, OUT, 1.1)
    cv.line([T(-4.8, -13.4), T(-0.6, -15.2), T(4.6, -13.8)], GOLD_L, 0.7)
    # gold vertical placket with glowing runes
    cv.line([T(1.6, -13.0), T(2.4, -7.0), T(2.0, -2.0)], GOLD_D, 1.7)
    cv.line([T(1.9, -12.8), T(2.7, -7.0), T(2.3, -2.2)], GOLD, 1.05)
    for yy in (-10.4, -7.8, -5.2):
        cv.line([T(0.8, yy), T(3.2, yy + 0.3)], GOLD_L, 0.6)
    # chest rune medallion (glowing)
    m = T(4.6, -8.2)
    cv.glow(m[0], m[1], 4.8, BLUE_GLOW, 70)
    cv.circle(m[0], m[1], 2.7, GOLD, OUT, 1.0)
    cv.circle(m[0], m[1], 1.9, NAVY, OUT, 0.7)
    cv.line([T(4.6, -10.0), T(4.6, -6.6)], CYAN_L, 0.9)
    cv.line([T(3.2, -8.6), T(6.0, -8.0)], CYAN_L, 0.85)
    cv.line([T(3.8, -9.6), T(5.6, -7.0)], CYAN, 0.7)
    cv.circle(m[0], m[1], 0.8, CYAN_L, None)

    # belt with big rune clasp
    belt = [T(-6.8, -2.2), T(0.0, -2.8), T(6.8, -2.0), T(6.6, 1.2), T(0.0, 1.9), T(-7.0, 1.0)]
    cv.poly(belt, LEATHER_D, OUT, 1.15)
    cv.poly([T(-6.2, -1.7), T(0.0, -2.2), T(6.2, -1.5), T(6.0, 0.3), T(0.0, 0.9), T(-6.4, 0.3)], LEATHER, None)
    b = T(1.8, 0.0)
    cv.glow(b[0], b[1], 5.0, BLUE_GLOW, 65)
    cv.circle(b[0], b[1], 2.7, GOLD_L, OUT, 1.1)
    cv.circle(b[0], b[1], 1.75, NAVY, OUT, 0.7)
    cv.line([T(1.8, -1.4), T(1.8, 1.4)], CYAN_L, 0.95)
    cv.line([T(0.6, -0.6), T(3.0, 0.6)], CYAN_L, 0.9)
    cv.line([T(3.0, -0.6), T(0.6, 0.6)], CYAN, 0.8)
    # side pouch + hanging rune charm
    p = T(-5.0, 2.4)
    cv.ellipse(p[0], p[1], 1.9, 2.3, LEATHER, OUT, 0.95, deg=lean)
    cv.line([T(-5.9, 1.6), T(-4.2, 1.2)], LEATHER_L, 0.6)
    cv.capsule(T(-6.2, 2.6), T(-7.0, 6.2), 0.7, 0.6, GOLD, OUT, 0.6)
    q = T(-7.0, 7.0)
    cv.poly([(q[0], q[1] - 1.5), (q[0] + 1.2, q[1]), (q[0], q[1] + 1.5), (q[0] - 1.2, q[1])], CYAN_L, OUT, 0.65)


def draw_mantle(cv, pelvis, lean=0.0, sway=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)
    # trailing left fur locks
    for a, b, r in [((-8.0, -13.0), (-12.4 + sway, -9.6), 3.7), ((-8.6, -10.0), (-13.8 + sway * 1.4, -5.4), 3.8),
                    ((-7.6, -6.6), (-11.8 + sway * 1.8, -1.8), 3.4)]:
        pa, pb_ = T(*a), T(*b)
        cv.capsule(pa, pb_, r, r * 0.52, FUR, OUT, 1.25)
        cv.line([lerp_pt(pa, pb_, 0.2), lerp_pt(pa, pb_, 0.8)], FUR_L, 1.0)
    # main collar roll around shoulders
    roll = [T(-10.2, -10.6), T(-7.8, -14.8), T(-2.2, -16.4), T(4.2, -15.8), T(8.6, -13.2), T(9.6, -9.8),
            T(5.4, -9.4), T(0.2, -11.2), T(-5.0, -11.6), T(-8.8, -8.6)]
    cv.blob(roll, FUR, OUT, 1.4)
    cv.blob([T(-8.2, -11.4), T(-5.8, -14.2), T(-1.6, -15.4), T(1.8, -14.6), T(-1.2, -12.4), T(-5.0, -11.8)], FUR_L, None)
    cv.blob([T(3.2, -14.8), T(7.0, -13.0), T(8.2, -10.4), T(4.6, -10.6), T(2.2, -12.6)], FUR_L, None)
    # tufts
    for x, y, sz, a in [(-8.8, -11.4, 3.2, 195), (-6.2, -14.6, 3.4, 230), (-1.4, -15.8, 3.3, 258),
                        (3.4, -15.4, 3.2, 285), (7.4, -13.4, 3.0, 315)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], sz, a + lean, FUR, OUT, 0.95, FUR_D)
    # dark strokes + pale tips
    cv.line([T(-4.8, -13.4), T(-4.2, -11.2), T(-5.0, -9.8)], FUR_D, 0.8)
    cv.line([T(1.0, -14.4), T(1.2, -12.2), T(0.4, -10.8)], FUR_D, 0.8)
    cv.line([T(-6.8, -14.8), T(-4.4, -15.2)], FUR_LL, 0.7)
    cv.line([T(0.4, -15.4), T(2.8, -14.8)], FUR_LL, 0.7)
    # gold clasp with cyan gem at throat
    c = T(3.8, -9.8)
    cv.circle(c[0], c[1], 2.2, GOLD, OUT, 0.95)
    cv.circle(c[0], c[1], 1.15, CYAN, OUT, 0.55)
    cv.circle(c[0] - 0.25, c[1] - 0.3, 0.42, CYAN_L, None)


def draw_head(cv, hx, hy, tilt=0.0, eye_glow=1.0, mouth_open=0.0, wind=0.0):
    def T(x, y):
        rx, ry = rot(x, y, tilt)
        return (hx + rx, hy + ry)

    # ---- hood outer cowl ----
    hood = [(-10.2, -4.4), (-8.6, -10.6), (-4.2, -15.4), (1.6, -16.4), (6.4, -13.8), (9.8, -9.0), (10.8, -4.0),
            (8.4, -2.0), (5.2, -5.4), (0.0, -7.0), (-4.0, -5.2), (-5.6, 0.6), (-6.6, 5.6), (-9.6, 4.2), (-11.0, 0.2)]
    cv.blob(tf(hood, hx, hy, tilt), NAVY_L, OUT, 1.45)
    # hood highlight plane
    hl = [(-8.0, -6.0), (-6.4, -10.6), (-2.8, -14.2), (1.2, -15.0), (4.4, -13.0), (1.6, -11.4), (-1.6, -10.0), (-4.8, -6.4), (-6.2, -0.6)]
    cv.blob(tf(hl, hx, hy, tilt), ICE_D, None)
    cv.blob(tf([(-5.4, -11.8), (-1.8, -14.6), (1.0, -14.8), (-1.0, -12.6), (-4.2, -10.2)], hx, hy, tilt), ICE, None)
    # cowl seam lines
    cv.line([T(-7.8, -8.4), T(-5.2, -9.6), T(-4.6, -4.0), T(-5.8, 2.4)], OUT, 1.05)
    cv.line([T(-7.0, -8.2), T(-4.4, -9.0)], ICE_L, 0.65)
    cv.blob(tf([(-10.0, 1.2), (-6.2, 1.6), (-5.0, 5.4), (-7.0, 7.4), (-9.8, 5.2)], hx, hy, tilt), NAVY, OUT, 1.2)
    cv.line([T(-8.4, 2.4), T(-7.2, 5.6)], GOLD, 0.8)
    # hood tip trailing at the back
    tip = [(hx - 9.2 * 1.0, hy - 3.4), (hx - 13.2 + wind, hy - 1.0), (hx - 10.2, hy + 2.2)]
    tip2 = tf([(-9.2, -3.4), (-13.0, -0.6), (-9.6, 2.6)], hx, hy, tilt)
    # (drawn separately so wind sway works in screen space)
    cv.poly([T(-9.4, -4.0), (hx - 13.6 + wind, hy - 0.8 + math.sin(math.radians(tilt)) * 2), T(-9.8, 2.6)], NAVY_L, OUT, 1.25)
    cv.poly([T(-9.2, -2.6), (hx - 12.0 + wind, hy - 0.4), T(-8.8, 0.8)], ICE_D, None)

    # ---- inner hood shadow ----
    opening = [(-0.6, -7.4), (4.2, -8.4), (8.8, -5.8), (10.4, -1.6), (9.6, 2.8), (6.2, 6.0), (1.2, 6.2), (-2.6, 3.0), (-2.2, -2.6)]
    cv.blob(tf(opening, hx, hy, tilt), INK, OUT, 1.3)
    # trim around the hood opening
    trim = [(-1.2, -8.2), (4.2, -9.4), (9.4, -6.6), (11.2, -2.0), (10.4, 3.0)]
    cv.line(tf(trim, hx, hy, tilt), OUT, 2.4)
    cv.line(tf(trim, hx, hy, tilt), ICE, 1.15)
    cv.line(tf([(-0.4, -8.4), (4.2, -9.4), (8.8, -7.0)], hx, hy, tilt), ICE_LL, 0.55)

    # ---- face ----
    face = [(0.4, -3.8), (4.6, -5.2), (8.4, -3.2), (10.0, 0.2), (9.4, 2.8), (6.6, 4.6), (2.6, 5.2), (-0.6, 2.4), (-1.4, -0.6)]
    cv.blob(tf(face, hx, hy, tilt), SKIN, OUT, 1.25)
    cv.blob(tf([(0.6, -2.8), (3.8, -4.0), (6.4, -2.8), (5.4, -0.8), (1.6, -0.4), (-0.4, 0.2)], hx, hy, tilt), SKIN_D, None)
    cv.blob(tf([(4.4, 0.4), (8.6, -0.8), (9.6, 1.2), (8.0, 3.4), (4.4, 3.8), (2.0, 2.0)], hx, hy, tilt), SKIN_L, None)

    # ---- glowing eyes ----
    for ex, ey, rx_, ry_ in [(2.6, -0.6, 1.75, 1.2), (6.9, -0.6, 1.65, 1.2)]:
        e = T(ex, ey)
        if eye_glow > 0:
            cv.glow(e[0], e[1], 4.2 * eye_glow, BLUE_GLOW, int(85 * eye_glow))
        cv.ellipse(e[0], e[1], rx_, ry_, CYAN_L, OUT, 0.8, deg=tilt - 6)
        cv.ellipse(e[0] + 0.25, e[1] + 0.05, rx_ * 0.5, ry_ * 0.72, CYAN, None, deg=tilt - 6)
        cv.circle(e[0] - 0.35, e[1] - 0.35, 0.35, WHITE, None)
    # bushy silver brows
    cv.poly(tf([(0.2, -2.8), (4.2, -2.9), (4.4, -1.9), (0.4, -1.8)], hx, hy, tilt), P_HAIR, OUT, 0.75)
    cv.poly(tf([(5.0, -2.9), (9.2, -2.6), (9.0, -1.6), (5.0, -1.8)], hx, hy, tilt), P_HAIR, OUT, 0.75)
    cv.line([T(1.4, -2.4), T(3.4, -2.5)], P_HAIR_D, 0.6)

    # ---- nose ----
    n = T(9.0, 1.1)
    cv.ellipse(n[0], n[1], 2.0, 1.65, SKIN_L, OUT, 1.1, deg=tilt + 8)
    cv.ellipse(n[0] - 0.5, n[1] - 0.5, 0.8, 0.5, SKIN_L, None, deg=tilt + 8)

    # ---- long silver beard ----
    beard = [(1.4, 2.2), (4.8, 4.4), (8.8, 3.2), (10.2, 6.0), (9.4, 10.6), (8.0, 14.6), (6.4, 18.8), (4.2, 21.2),
             (2.6, 18.4), (2.4, 14.0), (0.8, 9.6), (-1.6, 5.8)]
    cv.blob(tf(beard, hx, hy, tilt), P_HAIR, OUT, 1.35)
    # shadow strands
    cv.blob(tf([(2.0, 5.8), (4.6, 6.2), (6.6, 9.8), (5.8, 14.0), (4.2, 17.8), (3.0, 14.2), (1.6, 9.4)], hx, hy, tilt), P_HAIR_D, None)
    cv.blob(tf([(6.0, 6.4), (8.8, 5.6), (8.8, 10.4), (7.4, 14.2), (6.2, 16.6), (6.2, 11.4)], hx, hy, tilt), P_HAIR_L, None)
    cv.line([T(5.2, 7.0), T(4.8, 12.6), T(4.4, 17.8)], P_HAIR_DD, 0.8)
    cv.line([T(7.4, 7.2), T(6.8, 12.2), T(6.2, 16.8)], P_HAIR_DD, 0.75)
    cv.line([T(3.4, 9.0), T(3.4, 13.2)], P_HAIR_L, 0.7)
    # braid rings
    for cxy, r in [((5.4, 15.8), 1.55), ((3.6, 18.0), 1.35)]:
        cc = T(*cxy)
        cv.circle(cc[0], cc[1], r, GOLD, OUT, 0.9)
        cv.circle(cc[0] - 0.25, cc[1] - 0.25, r * 0.4, GOLD_L, None)

    # ---- mouth (in shadow under moustache) ----
    if mouth_open > 0.25:
        m = [(4.0, 3.4), (6.6, 3.2), (8.4, 3.6), (8.0, 5.2), (5.8, 5.8), (4.0, 4.8)]
        cv.poly(tf(m, hx, hy, tilt), MOUTH, OUT, 0.9)
        cv.poly(tf([(4.6, 3.6), (8.0, 3.7), (7.8, 4.4), (4.8, 4.4)], hx, hy, tilt), WHITE, None)
    else:
        cv.line([T(4.4, 3.8), T(6.2, 3.8), T(8.0, 4.1)], OUT, 0.9)

    # ---- moustache ----
    mst1 = [(8.8, 2.8), (6.2, 2.8), (3.6, 4.0), (1.8, 6.0), (3.4, 5.2), (5.8, 4.2), (8.6, 4.0)]
    cv.poly(tf(mst1, hx, hy, tilt), P_HAIR_L, OUT, 1.0)
    cv.line([T(8.0, 3.1), T(5.0, 3.6), T(2.8, 5.2)], P_HAIR_L, 0.6)
    cv.poly(tf([(4.0, 5.2), (6.2, 5.6), (7.4, 7.0), (5.8, 7.4), (4.2, 6.6)], hx, hy, tilt), P_HAIR_D, OUT, 0.85)

    # hood forehead rune clasp (gold + cyan gem)
    r = T(3.6, -12.8)
    cv.circle(r[0], r[1], 1.7, GOLD, OUT, 0.85)
    cv.circle(r[0], r[1], 0.85, CYAN, OUT, 0.5)
    cv.circle(r[0] - 0.2, r[1] - 0.2, 0.3, CYAN_L, None)


def draw_rune_priest(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (1.2, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (-1.3, 0.0, 0.0))
    cape_sway = pose.get("cape_sway", 0.0)
    cape_lift = pose.get("cape_lift", 0.0)
    skirt_sway = pose.get("skirt_sway", 0.0)
    skirt_front = pose.get("skirt_front", 0.0)
    mantle_sway = pose.get("mantle_sway", 0.0)
    staff_bottom = pose.get("staff_bottom", (45.0, 62.3))
    staff_tilt = pose.get("staff_tilt", 2.0)
    staff_glow = pose.get("staff_glow", 0.9)
    staff_bolt = pose.get("staff_bolt", 0.35)
    staff_seed = pose.get("staff_seed", 1)
    show_staff = pose.get("show_staff", True)
    free_hand = pose.get("free_hand", (22.8, 38.4))
    free_bend = pose.get("free_bend", 1)
    flame_size = pose.get("flame_size", 1.0)
    flame_phase = pose.get("flame_phase", 0.0)
    flame_glow = pose.get("flame_glow", 0.8)
    eye_glow = pose.get("eye_glow", 1.0)
    mouth_open = pose.get("mouth_open", 0.0)
    lean_amt = pose.get("lean", 0.0)

    fit_s = pose.get("fit_scale", FIT_SCALE)
    fit_ox = pose.get("fit_ox", 0.0)
    fit_oy = pose.get("fit_oy", 0.0)
    cv.set_base_transform(W / 2.0 + fit_ox, H - 1.0 + fit_oy, 0.0, W / 2.0, H - 1.0, fit_s)

    gt = pose.get("gt")
    if gt:
        if len(gt) >= 5:
            tx_, ty_, ang_, pvx_, pvy_ = gt[:5]
            cv.set_transform(tx_, ty_, ang_, pvx_, pvy_, fit_s)
        else:
            cv.set_transform(*gt)

    # behind effects
    if pose.get("slash"):
        for sl in pose["slash"]:
            slash_arc(cv, sl["cx"], sl["cy"], sl["rx"], sl["ry"], sl["a0"], sl["a1"],
                      width=sl.get("w", 4.0), deg=sl.get("deg", 0.0), color=sl.get("color", CYAN_L), core=sl.get("core", WHITE))
    if pose.get("back_glow"):
        g = pose["back_glow"]
        cv.glow(g[0], g[1], g[2], BLUE_GLOW, 80)

    pelvis = (31.0 + bx, 46.5 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # cloak behind everything
    draw_cape(cv, pelvis, cape_sway, cape_lift, lean * 0.35)

    # legs
    draw_leg(cv, T(-2.2, 0.0), (29.0 + far_dx + bx * 0.4, ANKLE_Y - far_lift), far_pitch, near=False)
    draw_leg(cv, T(2.0, -0.1), (33.6 + near_dx + bx * 0.4, ANKLE_Y - near_lift), near_pitch, near=True)

    # robe skirt over thighs
    draw_robe_skirt(cv, pelvis, lean, skirt_sway, skirt_front)

    # torso and belt
    draw_torso(cv, pelvis, lean)

    # fur mantle
    draw_mantle(cv, pelvis, lean, mantle_sway)

    # head / hood
    hc = T(4.0, -22.4)
    hc = (hc[0] + pose.get("head_dx", 0.0), hc[1] + head_nod)
    draw_head(cv, hc[0], hc[1], tilt=head_tilt + lean * 0.55, eye_glow=eye_glow, mouth_open=mouth_open,
              wind=pose.get("hood_wind", 0.0))

    # ----- staff (drawn before staff arm so the glove sits on the grip) -----
    sb = (staff_bottom[0] + bx, staff_bottom[1])
    grip_pt = None
    staff_top = None
    if show_staff:
        staff_top, grip_pt = draw_staff(cv, sb, tilt=staff_tilt, length=47.0, glow=staff_glow, bolt=staff_bolt, seed=staff_seed)
        # extra cast bolt toward target
        if pose.get("cast_bolt"):
            cb = pose["cast_bolt"]
            p0 = (staff_top[0] + cb.get("ox", 5.2), staff_top[1] + cb.get("oy", 1.8))
            p1 = cb["target"]
            lightning(cv, p0[0], p0[1], p1[0], p1[1], seed=cb.get("seed", 21), amp=cb.get("amp", 3.0),
                      color=cb.get("color", CYAN_L), width=cb.get("width", 1.5), glow=True, n=cb.get("n", 5))
            cv.circle(p1[0], p1[1], 2.2, CYAN_L, OUT, 0.9)
            cv.circle(p1[0], p1[1], 1.1, WHITE, None)

    # ----- staff arm (near arm, right side) -----
    near_sh = T(7.8, -11.0)
    if grip_pt is not None:
        gh = grip_pt
        draw_sleeve_arm(cv, near_sh, gh, near=True, bend=pose.get("near_bend", 1), l1=6.2, l2=6.2)
        draw_glove(cv, gh, angle=staff_tilt, near=True, r=2.9)
        # small rounded shoulder guard with fur edge
        pauldron(cv, near_sh[0] + 0.2, near_sh[1] - 0.4, 4.9, 4.4, deg=lean + pose.get("pauldron_deg", -8.0),
                 base=ICE_D, light=ICE, dark=NAVY, spike=False, rivets=False)
        cv.circle(near_sh[0] + 0.3, near_sh[1] - 0.5, 1.35, CYAN, OUT, 0.65)
        rivet(cv, near_sh[0] + 1.4, near_sh[1] - 3.6, 0.65, GOLD_L)

    # ----- free arm (left) + rune flame -----
    far_sh = T(-5.8, -9.8)
    fh = (free_hand[0] + bx, free_hand[1] + bob)
    draw_sleeve_arm(cv, far_sh, fh, near=False, bend=free_bend, l1=6.0, l2=6.0)
    draw_open_hand(cv, fh, angle=pose.get("hand_angle", 0.0), glow=flame_glow, skin=True)
    # flame sits just above the open palm
    fc = (fh[0] + pose.get("flame_dx", 0.4), fh[1] - 2.8)
    draw_flame(cv, fc[0], fc[1], size=flame_size, phase=flame_phase, glow=flame_glow)

    # rune circle halo around flame when casting
    if pose.get("rune_ring"):
        rr = pose["rune_ring"]
        cx_, cy_, r_ = rr
        cx_ += bx
        cy_ += bob
        for k in range(8):
            a = k * 45 + pose.get("ring_phase", 0.0)
            p = polar((cx_, cy_), a, r_)
            spark(cv, p[0], p[1], 1.2, CYAN_L, WHITE, deg=a, outline=OUT)
        ring = arc_pts(cx_, cy_, r_, r_ * 0.82, 0, 360, 26)
        cv.glow_line(ring, CYAN, 1.2, 120)
        cv.line(ring, CYAN_L, 0.85)
        cv.line(ring, WHITE, 0.4)

    # dropped staff for death frames
    if pose.get("dropped_staff"):
        ds = pose["dropped_staff"]
        cv.reset_transform()
        draw_staff(cv, ds["bottom"], tilt=ds.get("tilt", 90.0), length=ds.get("length", 42.0),
                   glow=ds.get("glow", 0.35), bolt=ds.get("bolt", 0.0), seed=ds.get("seed", 3))

    # screen-space effects
    if pose.get("screen_fx"):
        cv.reset_transform()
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
            bob=bob[i], lean=[0.0, -0.8, -1.5, -0.5][i],
            near=(1.2, 0.0, 0.0), far=(-1.3, 0.0, 0.0),
            cape_sway=[0.0, 0.8, 1.5, 0.5][i], cape_lift=[0.0, 0.2, 0.5, 0.1][i],
            skirt_sway=[0.0, 0.35, 0.7, 0.25][i], skirt_front=[0.0, 0.25, 0.5, 0.15][i],
            mantle_sway=[0.0, 0.3, 0.6, 0.2][i],
            staff_bottom=(45.0, 62.3), staff_tilt=2.0 + [0, 0.9, 1.8, 0.6][i],
            staff_glow=[0.9, 1.0, 1.15, 0.95][i], staff_bolt=[0.35, 0.5, 0.7, 0.4][i], staff_seed=i + 1,
            free_hand=(22.8 + [0, 0.2, 0.4, 0.15][i], 38.4 - 0.5 * (-bob[i] / 0.45 if bob[i] < 0 else 0)),
            flame_size=[1.0, 1.08, 1.18, 1.04][i], flame_phase=i * 1.4, flame_glow=[0.8, 0.9, 1.0, 0.85][i],
            head_tilt=[0.0, -1.2, -2.2, -0.8][i], head_nod=[0.0, 0.25, 0.0, 0.25][i],
            eye_glow=[1.0, 1.12, 1.25, 1.05][i], mouth_open=0.0, hood_wind=[0.0, 0.8, 1.5, 0.5][i],
        ))
    return poses


def walk_poses():
    near_dx = [5.8, 3.2, -0.8, -5.8, -3.2, 2.4]
    near_lift = [0.0, 0.0, 0.0, 0.0, 3.6, 3.0]
    near_pitch = [0.0, 0.0, 0.0, 0.0, -12.0, -14.0]
    far_dx = [-5.8, -3.2, 2.4, 5.8, 3.2, -0.8]
    far_lift = [0.0, 3.2, 3.8, 0.0, 0.0, 0.0]
    far_pitch = [0.0, -12.0, -14.0, 0.0, 0.0, 0.0]
    bob = [0.2, 1.1, -0.9, 0.2, 1.1, -0.9]
    lean = [4.0, 5.0, 3.0, 4.0, 5.0, 3.0]
    poses = []
    for i in range(6):
        ph = i / 6 * math.tau
        sw = math.cos(ph)  # cape trailing oscillation
        # staff taps: tilts gently and the ferrule lifts on passing frames
        lift_staff = [0.0, 0.0, 0.9, 0.0, 0.0, 0.9][i]
        poses.append(dict(
            bob=bob[i], lean=lean[i],
            near=(near_dx[i], near_lift[i], near_pitch[i]),
            far=(far_dx[i], far_lift[i], far_pitch[i]),
            cape_sway=[2.4, 1.4, 0.0, -2.4, -1.4, 0.0][i], cape_lift=[0.6, 0.2, 0.0, 0.6, 0.2, 0.0][i],
            skirt_sway=[-1.8, -1.0, 0.0, 1.8, 1.0, 0.0][i], skirt_front=[-2.6, -1.4, 0.0, 2.6, 1.4, 0.0][i],
            mantle_sway=[-1.2, -0.6, 0.0, 1.2, 0.6, 0.0][i],
            staff_bottom=(45.0 + [0.6, 0.3, -0.2, -0.6, -0.3, 0.2][i], 62.3 - lift_staff),
            staff_tilt=2.0 + [3.5, 1.8, -1.5, -3.5, -1.8, 1.5][i],
            staff_glow=0.95, staff_bolt=[0.35, 0.3, 0.45, 0.35, 0.3, 0.45][i], staff_seed=i + 11,
            free_hand=(22.8 + [1.2, 0.6, -0.4, -1.4, -0.7, 0.3][i], 38.3 + [0.7, 0.3, -0.4, -0.8, -0.3, 0.3][i]),
            flame_size=1.02 + 0.08 * sw, flame_phase=i * 1.1 + 0.5, flame_glow=0.85,
            head_tilt=[-2.0, -1.0, -2.6, -2.0, -1.0, -2.6][i], head_nod=[0.2, 0.55, 0.0, 0.2, 0.55, 0.0][i],
            eye_glow=1.05, mouth_open=0.0, hood_wind=[2.2, 1.4, 0.2, -1.6, -1.0, 0.0][i],
        ))
    return poses


def attack_poses():
    poses = []
    # f0: gather power - free hand lifts high, staff rises, rune circle forms
    poses.append(dict(
        bx=-1.2, bob=0.2, lean=-6.0,
        near=(-1.6, 0.0, 0.0), far=(-3.0, 0.0, 4.0),
        cape_sway=-1.6, cape_lift=0.8, skirt_sway=-1.2, skirt_front=-1.2, mantle_sway=-1.0,
        staff_bottom=(43.6, 62.2), staff_tilt=-6.0,
        staff_glow=1.3, staff_bolt=1.0, staff_seed=31,
        free_hand=(22.6, 32.2), free_bend=1, hand_angle=-12.0,
        flame_size=1.35, flame_phase=0.4, flame_glow=1.1, rune_ring=(22.6, 25.8, 10.2), ring_phase=0.0,
        head_tilt=4.0, head_nod=-0.5, eye_glow=1.35, mouth_open=0.5, hood_wind=-1.2,
        back_glow=(26.0, 30.0, 13.0),
    ))
    # f1: staff swings forward, storm builds at the skull, body rises
    poses.append(dict(
        bx=0.4, bob=-1.0, lean=4.0,
        near=(3.0, 0.0, -5.0), far=(-2.8, 0.6, 8.0),
        cape_sway=1.8, cape_lift=1.4, skirt_sway=1.4, skirt_front=1.6, mantle_sway=1.2,
        staff_bottom=(42.8, 61.2), staff_tilt=7.0,
        staff_glow=1.45, staff_bolt=1.6, staff_seed=37,
        free_hand=(25.0, 30.6), free_bend=1, hand_angle=8.0,
        flame_size=1.55, flame_phase=1.6, flame_glow=1.2, rune_ring=(25.4, 24.6, 11.4), ring_phase=22.0,
        head_tilt=-3.0, head_nod=0.4, eye_glow=1.45, mouth_open=0.8, hood_wind=1.6,
        back_glow=(34.0, 28.0, 15.0),
        slash=[dict(cx=34.0, cy=32.0, rx=24.0, ry=24.0, a0=-140, a1=-70, w=2.8, color=CYAN, core=CYAN_L)],
    ))
    # f2: cast! staff thrusts forward, lightning leaps from the wolf skull, rune burst
    poses.append(dict(
        bx=2.0, bob=0.6, lean=11.0,
        near=(4.8, 0.0, 0.0), far=(-3.6, 0.4, 10.0),
        cape_sway=3.4, cape_lift=2.0, skirt_sway=2.6, skirt_front=3.0, mantle_sway=2.0,
        staff_bottom=(37.8, 62.0), staff_tilt=12.0,
        staff_glow=1.5, staff_bolt=1.0, staff_seed=41,
        cast_bolt=dict(ox=4.8, oy=0.6, target=(61.0, 27.4), seed=43, amp=3.2, color=CYAN_L, width=1.55, n=5),
        free_hand=(28.2, 34.8), free_bend=1, hand_angle=18.0,
        flame_size=1.85, flame_phase=2.8, flame_glow=1.25, rune_ring=(29.2, 30.6, 8.0), ring_phase=44.0,
        head_tilt=-6.0, head_nod=0.9, eye_glow=1.5, mouth_open=1.0, hood_wind=2.8,
        back_glow=(38.0, 26.0, 17.0),
        slash=[dict(cx=35.0, cy=31.0, rx=25.0, ry=25.0, a0=-112, a1=-28, w=4.6, color=CYAN_L, core=WHITE)],
        screen_fx=[("spark", 57.8, 35.0, 2.0, CYAN_L, 15), ("spark", 55.2, 19.6, 1.6, CYAN, 30),
                   ("spark", 56.8, 46.0, 1.5, CYAN_L, 25), ("spark", 49.0, 12.5, 1.2, WHITE, 10)],
    ))
    # f3: follow-through, embers settle, staff recovers
    poses.append(dict(
        bx=0.8, bob=0.6, lean=4.0,
        near=(2.2, 0.0, 0.0), far=(-2.2, 0.0, 2.0),
        cape_sway=1.6, cape_lift=0.8, skirt_sway=1.2, skirt_front=1.2, mantle_sway=0.8,
        staff_bottom=(43.8, 62.0), staff_tilt=5.0,
        staff_glow=1.1, staff_bolt=0.9, staff_seed=47,
        free_hand=(25.0, 36.6), free_bend=1, hand_angle=6.0,
        flame_size=1.25, flame_phase=4.0, flame_glow=0.95, rune_ring=(25.4, 31.2, 6.2), ring_phase=60.0,
        head_tilt=-1.0, head_nod=0.4, eye_glow=1.2, mouth_open=0.3, hood_wind=1.2,
        slash=[dict(cx=35.0, cy=31.0, rx=24.0, ry=22.0, a0=-40, a1=10, w=2.2, color=CYAN, core=CYAN_L)],
        screen_fx=[("spark", 56.0, 31.0, 1.5, CYAN_L, 20), ("spark", 59.5, 22.5, 1.3, CYAN, 15)],
    ))
    return poses


def death_poses():
    poses = []
    # f0: hit - hurled back, hood blown, flame gutters, staff jolted
    poses.append(dict(
        bx=-1.8, bob=0.3, lean=-12.0,
        near=(0.4, 1.2, 0.0), far=(-3.2, 0.0, 0.0),
        cape_sway=-3.0, cape_lift=1.6, skirt_sway=-2.2, skirt_front=-2.4, mantle_sway=-1.6,
        staff_bottom=(45.0, 62.2), staff_tilt=-9.0, staff_glow=0.7, staff_bolt=0.6, staff_seed=51,
        free_hand=(20.4, 34.2), free_bend=1, hand_angle=-22.0,
        flame_size=0.7, flame_phase=0.4, flame_glow=0.5,
        head_tilt=13.0, head_nod=-0.6, eye_glow=0.9, mouth_open=0.8, hood_wind=-3.4,
        screen_fx=[("hit", 45.0, 35.5, 5.4), ("spark", 53.5, 27.5, 1.8, FIRE_L, 15), ("spark", 54.0, 44.0, 1.6, CYAN_L, 25)],
    ))
    # f1: knees give way, staff slips, flame dies to smoke
    poses.append(dict(
        bx=-2.8, bob=5.6, lean=-18.0,
        near=(-0.2, 0.0, 0.0), far=(-5.2, 0.0, 0.0),
        cape_sway=-2.2, cape_lift=0.6, skirt_sway=-1.6, skirt_front=-1.8, mantle_sway=-1.0,
        staff_bottom=(45.4, 62.2), staff_tilt=-15.0, staff_glow=0.45, staff_bolt=0.25, staff_seed=53,
        free_hand=(21.8, 42.0), free_bend=1, hand_angle=-34.0,
        flame_size=0.45, flame_phase=1.8, flame_glow=0.3,
        head_tilt=15.0, head_nod=1.4, eye_glow=0.6, mouth_open=0.4, hood_wind=-2.0,
        screen_fx=[("hit", 42.0, 28.0, 2.8), ("puff", 52.0, 22.0, 2.0, STEEL_L), ("puff", 55.0, 18.5, 1.4, FUR_L)],
    ))
    # f2: topples backwards, staff falls at his side
    poses.append(dict(
        gt=(32.0, 47.0, -34.0, 29.4, 48.0), autofit=True,
        bx=-1.4, bob=1.4, lean=-15.0,
        near=(4.4, 4.2, -16.0), far=(-5.4, 2.6, -18.0),
        cape_sway=-1.0, cape_lift=1.0, skirt_sway=-1.2, skirt_front=-1.4, mantle_sway=-0.8,
        staff_bottom=(45.0, 62.2), staff_tilt=-12.0, show_staff=False,
        free_hand=(20.4, 35.8), free_bend=1, hand_angle=-30.0,
        flame_size=0.3, flame_phase=2.6, flame_glow=0.2,
        head_tilt=15.0, head_nod=0.4, eye_glow=0.45, mouth_open=0.5, hood_wind=-1.2,
        dropped_staff=dict(bottom=(56.0, 59.0), tilt=-68.0, length=40.0, glow=0.3, bolt=0.15, seed=55),
    ))
    # f3: hits the ground, cloak spread out
    poses.append(dict(
        gt=(32.0, 46.0, -84.0, 29.6, 47.0), autofit=True,
        bx=-1.0, bob=0.0, lean=-4.0,
        near=(5.2, 2.6, -14.0), far=(-2.0, 0.0, -10.0),
        cape_sway=-0.4, cape_lift=0.2, skirt_sway=-0.8, skirt_front=-0.8, mantle_sway=-0.6,
        show_staff=False, staff_bottom=(45.0, 62.2),
        free_hand=(22.8, 38.4), free_bend=1, hand_angle=20.0,
        flame_size=0.0, flame_phase=3.0, flame_glow=0.0,
        head_tilt=19.0, head_nod=0.0, eye_glow=0.25, mouth_open=0.2, hood_wind=-0.4,
        dropped_staff=dict(bottom=(52.0, 56.8), tilt=-93.0, length=40.0, glow=0.25, bolt=0.0, seed=57),
        screen_fx=[("spark", 10.0, 28.0, 1.6, CYAN_L, 15)],
    ))
    # f4: settled, spirit wisps and rune motes rise
    poses.append(dict(
        gt=(32.0, 46.0, -88.0, 29.6, 47.4), autofit=True,
        bx=-1.0, bob=0.4, lean=-2.0,
        near=(4.2, 1.0, -8.0), far=(-2.0, 0.0, -6.0),
        cape_sway=-0.2, cape_lift=0.1, skirt_sway=-0.4, skirt_front=-0.4, mantle_sway=-0.4,
        show_staff=False, staff_bottom=(45.0, 62.2),
        free_hand=(23.2, 39.0), free_bend=1, hand_angle=24.0,
        flame_size=0.0, flame_phase=4.0, flame_glow=0.0,
        head_tilt=23.0, head_nod=0.3, eye_glow=0.15, mouth_open=0.1, hood_wind=0.0,
        dropped_staff=dict(bottom=(52.5, 57.4), tilt=-94.0, length=40.0, glow=0.2, bolt=0.0, seed=59),
        screen_fx=[
            ("wisp", [(35, 38), (33, 32), (38, 26), (34, 20), (40, 13)], CYAN, 1.8, 175),
            ("wisp", [(43, 40), (45, 34), (42, 28), (46, 22)], CYAN_L, 1.2, 150),
            ("spark", 33.0, 16.0, 1.8, CYAN_L, 20),
            ("spark", 44.5, 20.0, 1.4, CYAN, 15),
            ("spark", 49.0, 47.0, 1.3, CYAN_L, 25),
        ],
    ))
    return poses


def render_strip(poses):
    strip = Image.new("RGBA", (W * 2 * len(poses), H * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(W, H)
        draw_rune_priest(cv, p)
        cell = cv.finish()
        if p.get("autofit"):
            bb = cell.getbbox()
            if bb:
                crop = cell.crop(bb)
                nc = Image.new("RGBA", cell.size, (0, 0, 0, 0))
                nc.paste(crop, ((cell.width - crop.width) // 2, cell.height - crop.height), crop)
                cell = nc
        strip.paste(cell, (i * W * 2, 0), cell)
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
    sheet.save("_debug_rune_priest.png")
    print("saved", sheet.size)
