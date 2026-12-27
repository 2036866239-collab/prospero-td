"""Leman Russ, the Wolf King (leman_russ) - boss unit.
112x112 art grid -> 224x224 cell.
"""
from __future__ import annotations

import math
from puppet import *

FIT_SCALE = 0.92

W = H = 112
GY = 111.0
ANKLE_Y = 107.2

WB = "#e3d0a0"
WB_L = "#fff2cd"
WB_D = "#a88c5a"
WB_DD = "#6f5836"

ROYAL = "#1e4470"
ROYAL_D = "#102846"
ROYAL_L = "#31689a"
ROYAL_LL = "#5b9bcd"


def bcols(near=True):
    if near:
        return dict(armor=ICE, light=ICE_L, dark=ICE_D, ddark=ICE_DD, boot=ICE_D, boot_l=ICE, boot_d=NAVY,
                    trim=GOLD, trim_l=GOLD_L, trim_d=GOLD_D, glove=ICE_D, glove_l=ICE, glove_d=NAVY)
    return dict(armor=ICE_D, light=ICE, dark=ICE_DD, ddark=NAVY, boot=NAVY_L, boot_l=ICE_D, boot_d=NAVY,
                trim=GOLD_D, trim_l=GOLD, trim_d=GOLD_DD, glove=NAVY_L, glove_l=ICE_D, glove_d=NAVY)


def boss_boot(cv, ankle, pitch, near=True):
    c = bcols(near)
    s = 1.32
    pts = [(-3.0, -3.3), (2.5, -3.6), (3.4, -1.8), (5.2, -0.9), (7.0, 0.4), (7.3, 2.4),
           (6.1, 3.4), (-3.0, 3.4), (-3.9, 2.0), (-3.8, -1.3)]
    cv.poly(tf(pts, ankle[0], ankle[1], pitch, s, s), c["boot"], OUT, 1.6)
    # upper plate highlight
    cv.poly(tf([(-2.4, -2.7), (1.8, -2.9), (2.6, -1.4), (0.8, -0.2), (-2.6, -0.4)], ankle[0], ankle[1], pitch, s, s), c["boot_l"], None)
    # dark sole
    cv.poly(tf([(-3.4, 2.1), (6.8, 2.1), (6.0, 3.2), (-2.9, 3.2)], ankle[0], ankle[1], pitch, s, s), c["boot_d"], None)
    # steel toe cap
    cv.poly(tf([(3.8, -1.0), (6.8, 0.3), (7.0, 2.2), (4.1, 2.4)], ankle[0], ankle[1], pitch, s, s), STEEL_L, OUT, 1.15)
    cv.line(tf([(4.5, 0.1), (6.2, 0.7)], ankle[0], ankle[1], pitch, s, s), WHITE, 0.7)
    # gold trim bands + gem
    cv.capsule(tf([(2.4, -2.2)], ankle[0], ankle[1], pitch, s, s)[0], tf([(2.8, 2.6)], ankle[0], ankle[1], pitch, s, s)[0], 1.0, 1.0, c["trim"], OUT, 0.95)
    cv.line(tf([(2.4, -1.7), (2.7, 1.8)], ankle[0], ankle[1], pitch, s, s), c["trim_l"], 0.55)
    gem = tf([(0.7, 0.2)], ankle[0], ankle[1], pitch, s, s)[0]
    cv.circle(gem[0], gem[1], 1.05, CYAN, OUT, 0.6)
    cv.circle(gem[0] - 0.2, gem[1] - 0.25, 0.4, CYAN_L, None)
    # ankle plate line
    cv.line(tf([(-2.0, 0.6), (0.2, 1.5), (2.0, 0.8)], ankle[0], ankle[1], pitch, s, s), c["boot_d"], 0.8)
    # fur cuff
    cuff = tf([(-2.0, -3.8)], ankle[0], ankle[1], pitch, s, s)[0]
    cv.ellipse(cuff[0], cuff[1], 5.0, 2.6, FUR if near else FUR_D, OUT, 1.15, deg=pitch)
    cv.ellipse(cuff[0] - 0.4, cuff[1] - 0.55, 3.0, 1.25, FUR_L if near else FUR, None, deg=pitch)
    # tufts
    for a in (200, 235, 270):
        q = tf([(math.cos(math.radians(a - 90)) * 2.0, math.sin(math.radians(a - 90)) * 0.4 - 2.4)], ankle[0], ankle[1], pitch, s, s)[0]
        fur_tuft(cv, q[0], q[1], 2.6, pitch + a, FUR if near else FUR_D, OUT, 0.9, FUR_D)


def boss_leg(cv, hip, ankle, pitch=0.0, near=True, bend=-1):
    c = bcols(near)
    knee, ank = ik(hip, ankle, 14.6, 15.4, bend)
    # thigh
    cv.capsule(hip, knee, 5.8, 4.9, c["armor"], OUT, 1.55)
    cv.line([lerp_pt(hip, knee, 0.2), lerp_pt(hip, knee, 0.75)], c["light"], 1.25)
    cv.line([lerp_pt(hip, knee, 0.5), lerp_pt(hip, knee, 0.9)], c["dark"], 1.0)
    # gold thigh trim strip
    cv.line([lerp_pt(hip, knee, 0.18), lerp_pt(hip, knee, 0.62)], c["trim"], 1.2)
    # shin
    cv.capsule(knee, ank, 4.6, 4.0, c["armor"], OUT, 1.45)
    cv.capsule(lerp_pt(knee, ank, 0.3), lerp_pt(knee, ank, 0.8), 2.0, 1.9, c["dark"], None)
    cv.line([lerp_pt(knee, ank, 0.28), lerp_pt(knee, ank, 0.76)], c["light"], 1.0)
    # knee pad: big gold-rimmed with glowing gem
    kd = angle_of(hip, knee) - 90
    cv.ellipse(knee[0], knee[1], 5.25, 4.65, c["trim"], OUT, 1.35, deg=kd)
    cv.ellipse(knee[0] - 0.1, knee[1] - 0.1, 3.85, 3.3, c["armor"], OUT, 0.95, deg=kd)
    cv.ellipse(knee[0] - 0.75, knee[1] - 0.85, 1.75, 1.15, c["light"], None, deg=kd)
    cv.circle(knee[0] + 1.2, knee[1] + 0.9, 1.2, CYAN, OUT, 0.65)
    cv.circle(knee[0] + 0.95, knee[1] + 0.6, 0.45, CYAN_L, None)
    # gold lower shin band
    w1, w2 = lerp_pt(knee, ank, 0.66), lerp_pt(knee, ank, 0.80)
    cv.capsule(w1, w2, 4.55, 4.35, c["trim"], OUT, 1.05)
    cv.line([lerp_pt(w1, w2, 0.3), lerp_pt(w1, w2, 0.75)], c["trim_l"], 0.6)
    boss_boot(cv, ank, pitch, near)
    return knee, ank


def boss_arm(cv, sh, hand, near=True, bend=1, l1=12.4, l2=12.4, glove_r=4.3, fist=True):
    c = bcols(near)
    el, hd = ik(sh, hand, l1, l2, bend)
    # upper arm
    cv.capsule(sh, el, 4.55, 3.85, c["armor"], OUT, 1.5)
    cv.line([lerp_pt(sh, el, 0.22), lerp_pt(sh, el, 0.78)], c["light"], 1.15)
    # forearm
    cv.capsule(el, hd, 3.8, 4.05, c["armor"], OUT, 1.45)
    cv.line([lerp_pt(el, hd, 0.22), lerp_pt(el, hd, 0.62)], c["light"], 1.0)
    # gold bracer
    w1, w2 = lerp_pt(el, hd, 0.54), lerp_pt(el, hd, 0.96)
    cv.capsule(w1, w2, 4.45, 4.5, c["trim"], OUT, 1.25)
    cv.line([lerp_pt(w1, w2, 0.25), lerp_pt(w1, w2, 0.68)], c["trim_l"], 0.95)
    cv.line([lerp_pt(w1, w2, 0.45), lerp_pt(w1, w2, 0.95)], c["trim_d"], 0.65)
    # elbow cop
    cv.circle(el[0], el[1], 4.05, c["trim"] if near else c["dark"], OUT, 1.2)
    cv.circle(el[0] - 0.1, el[1] - 0.1, 2.55, c["armor"], OUT, 0.85)
    cv.ellipse(el[0] - 0.6, el[1] - 0.7, 1.2, 0.8, c["light"], None)
    if fist:
        cv.circle(hd[0], hd[1], glove_r, c["glove"], OUT, 1.4)
        cv.ellipse(hd[0] - 0.6, hd[1] - 0.9, glove_r * 0.56, glove_r * 0.36, c["glove_l"], None, deg=-25)
        for k in (-1.2, 0.1, 1.35):
            cv.line([(hd[0] + k, hd[1] + 0.7), (hd[0] + k + 0.45, hd[1] + 2.5)], c["glove_d"], 0.7)
        # knuckle studs
        for k in (-1.0, 0.2, 1.3):
            cv.circle(hd[0] + k, hd[1] + 1.8, 0.55, c["trim"], OUT, 0.45)
    return el, hd


def draw_cape(cv, pelvis, lean=0.0, sway=0.0, lift=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)
    top_a = T(-12.4, -26.8)
    top_b = T(-1.2, -24.0)
    # big royal-blue cloak streaming to the left rear
    cape = [top_a, top_b, (px - 15.0, py - 8.0), (px - 27.0 + sway * 0.7, py - 7.0 - lift * 0.5),
            (px - 38.0 + sway * 1.4, py + 0.5 - lift * 0.9), (px - 44.5 + sway * 2.0, py + 11.0 - lift * 1.3),
            (px - 42.0 + sway * 2.4, py + 20.5 - lift * 1.1), (px - 35.0 + sway * 2.2, py + 17.2 - lift * 0.9),
            (px - 30.6 + sway * 2.0, py + 24.0 - lift * 0.8), (px - 24.4 + sway * 1.7, py + 19.0 - lift * 0.6),
            (px - 17.4 + sway * 1.2, py + 23.6 - lift * 0.4), (px - 10.0 + sway * 0.7, py + 17.8 - lift * 0.2),
            (px - 6.4, py + 10.0), T(-5.0, -4.0)]
    cv.poly(cape, ROYAL_D, OUT, 1.75)
    # inner lighter lining plane
    inner = [T(-9.8, -23.4), T(-2.8, -22.0), (px - 14.6, py - 8.4), (px - 25.4 + sway * 0.8, py - 6.0 - lift * 0.5),
             (px - 34.0 + sway * 1.4, py + 1.0 - lift * 0.8), (px - 39.4 + sway * 1.8, py + 10.4 - lift * 1.1),
             (px - 38.4 + sway * 2.1, py + 17.0 - lift * 1.0), (px - 33.0 + sway * 2.0, py + 13.6 - lift * 0.8),
             (px - 27.6 + sway * 1.8, py + 18.6 - lift * 0.65), (px - 21.0 + sway * 1.4, py + 12.4 - lift * 0.45),
             (px - 13.0 + sway * 0.9, py + 14.0 - lift * 0.3), (px - 8.4, py + 5.0)]
    cv.poly(inner, ROYAL, None)
    # deep folds
    cv.line([T(-8.6, -21.0), (px - 17.6, py - 6.4), (px - 29.0 + sway * 0.9, py + 1.6 - lift * 0.6)], ROYAL_D, 2.1)
    cv.line([T(-6.4, -17.6), (px - 15.6, py - 2.0), (px - 24.6 + sway * 1.1, py + 8.4 - lift * 0.6)], ROYAL_D, 1.8)
    # bright wind-lit edge
    cv.line([T(-9.4, -23.0), (px - 14.4, py - 7.6), (px - 25.0 + sway * 0.8, py - 5.4 - lift * 0.5),
             (px - 33.6 + sway * 1.3, py + 1.6 - lift * 0.8)], ROYAL_LL, 1.25)
    cv.line([T(-7.2, -18.6), (px - 16.6, py - 3.0), (px - 26.0 + sway * 1.0, py + 7.0 - lift * 0.6)], ROYAL_L, 1.2)
    # gold border along the hem
    hem = [(px - 42.2 + sway * 2.3, py + 20.2 - lift * 1.1), (px - 35.0 + sway * 2.2, py + 17.0 - lift * 0.9),
           (px - 30.6 + sway * 2.0, py + 23.4 - lift * 0.8), (px - 24.4 + sway * 1.7, py + 18.6 - lift * 0.6),
           (px - 17.4 + sway * 1.2, py + 22.8 - lift * 0.4), (px - 10.4 + sway * 0.7, py + 17.4 - lift * 0.2)]
    cv.line(hem, OUT, 3.2)
    cv.line(hem, GOLD, 1.85)
    cv.line([(px - 41.2 + sway * 2.2, py + 19.6 - lift * 1.1), (px - 35.2 + sway * 2.1, py + 16.9 - lift * 0.9),
             (px - 30.8 + sway * 2.0, py + 22.4 - lift * 0.8)], GOLD_L, 0.9)
    # brighter inner hem line
    cv.line([(px - 16.4, py - 8.2), (px - 27.2 + sway * 0.8, py - 6.8 - lift * 0.5), (px - 35.6 + sway * 1.3, py + 0.8 - lift * 0.8)], ICE_D, 1.15)
    # rune embroidery
    for (x, y, ang, sz) in [(-13.4, -2.6, 66, 1.15), (-19.6, 3.4, 58, 1.25), (-25.8, 9.4, 52, 1.15), (-10.4, 4.4, 75, 0.95)]:
        c = (px + x + sway * 0.9, py + y - lift * 0.15)
        cv.line([polar(c, ang + 90, 3.0 * sz), polar(c, ang - 90, 3.0 * sz)], CYAN, 1.35)
        cv.line([polar(c, ang + 40, 2.2 * sz), polar(c, ang - 100, 2.2 * sz)], CYAN_L, 0.95)
        cv.line([polar(c, ang - 40, 2.2 * sz), polar(c, ang + 100, 2.2 * sz)], CYAN_L, 0.95)
    # fur trim at the shoulder line
    for (x, y, s, a) in [(-10.6, -24.6, 4.6, 185), (-7.4, -25.8, 4.8, 220), (-3.6, -25.2, 4.2, 250)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], s, a + lean, FUR_D, OUT, 1.05, FUR_DD)
        fur_tuft(cv, q[0] + 0.5, q[1] - 0.9, s * 0.7, a + 12 + lean, FUR, None)


def draw_greatsword(cv, hand, ang, length=40.0, width=11.0, scale=1.0, glow=1.0):
    """Krakenmaw, the frost greatsword. ang = grip->tip direction."""
    L = length * scale
    Wd = width * scale
    if glow > 0:
        mid = polar(hand, ang, L * 0.6)
        cv.glow(mid[0], mid[1], L * 0.62, BLUE_GLOW, int(65 * glow), ry=Wd * 1.25, deg=ang)
    # grip
    cv.capsule(polar(hand, ang, -8.5 * scale), polar(hand, ang, 3.0 * scale), 2.0 * scale, 2.15 * scale, LEATHER_D, OUT, 1.25)
    for t in (-6.8, -4.6, -2.4):
        c = polar(hand, ang, t * scale)
        cv.capsule(polar(c, ang + 90, 2.35 * scale), polar(c, ang - 90, 2.35 * scale), 0.62 * scale, 0.62 * scale, GOLD, OUT, 0.6)
    # pommel: wolf-fang / gem
    pom = polar(hand, ang, -10.0 * scale)
    cv.circle(pom[0], pom[1], 2.7 * scale, GOLD, OUT, 1.15)
    cv.circle(pom[0], pom[1], 1.35 * scale, CYAN, OUT, 0.65)
    cv.circle(pom[0] - 0.3 * scale, pom[1] - 0.35 * scale, 0.5 * scale, CYAN_L, None)

    def P(x, y):
        rx, ry = rot(x * scale, y * scale, ang)
        return (hand[0] + rx, hand[1] + ry)

    # ornate crossguard: two swept wolf-head wings
    for sgn in (-1, 1):
        wing = [P(1.2, sgn * 2.2), P(-1.8, sgn * 5.6), P(-3.6, sgn * 8.8), P(-0.6, sgn * 9.4),
                P(2.4, sgn * 7.6), P(4.4, sgn * 4.4), P(4.0, sgn * 1.8)]
        cv.poly(wing, GOLD, OUT, 1.25)
        cv.poly([P(1.2, sgn * 2.8), P(0.6, sgn * 5.4), P(-1.4, sgn * 7.8), P(1.2, sgn * 6.6), P(3.0, sgn * 4.0)], GOLD_L, None)
        cv.circle(*P(-1.2, sgn * 8.0), 0.95 * scale, CYAN_L, OUT, 0.55)
    # crossguard centre block + gem
    cv.poly([P(0.2, -5.4), P(4.6, -4.0), P(5.0, 4.0), P(0.2, 5.4), P(-1.6, 2.4), P(-1.6, -2.4)], GOLD, OUT, 1.3)
    cv.poly([P(1.2, -3.6), P(3.8, -2.6), P(3.8, 2.6), P(1.2, 3.6)], GOLD_L, None)
    cg = P(2.0, 0.0)
    cv.circle(cg[0], cg[1], 2.05 * scale, NAVY, OUT, 0.95)
    cv.circle(cg[0], cg[1], 1.15 * scale, CYAN, OUT, 0.55)
    cv.circle(cg[0] - 0.3 * scale, cg[1] - 0.3 * scale, 0.45 * scale, CYAN_L, None)

    # inner jaw-guard arc / ricasso
    cv.poly([P(4.6, -4.6), P(9.0, -5.0), P(9.4, 4.8), P(4.6, 4.6)], GOLD_D, OUT, 1.15)
    cv.line([P(5.6, -3.6), P(5.6, 3.6)], GOLD_L, 0.85)

    # ---- main blade ----
    b0 = 7.6
    body = [(b0, -Wd * 0.46), (b0 + 6.0, -Wd * 0.52), (b0 + 15.0, -Wd * 0.56), (b0 + 23.0, -Wd * 0.50),
            (L * 0.86, -Wd * 0.40), (L, -Wd * 0.02), (L - 2.4, Wd * 0.28), (L - 8.0, Wd * 0.42),
            (b0 + 18.0, Wd * 0.46), (b0 + 6.0, Wd * 0.44), (b0, Wd * 0.42)]
    cv.poly([P(x, y) for x, y in body], FROST_M, OUT, 1.5)
    # bright main bevel
    bevel = [(b0 + 1.2, -Wd * 0.36), (b0 + 6.5, -Wd * 0.42), (b0 + 15.0, -Wd * 0.46), (b0 + 23.0, -Wd * 0.40),
             (L * 0.85, -Wd * 0.30), (L - 1.2, -Wd * 0.04), (L - 10.0, -Wd * 0.04), (b0 + 16.0, -Wd * 0.12), (b0 + 5.0, -Wd * 0.08)]
    cv.poly([P(x, y) for x, y in bevel], FROST_L, None)
    # darker lower facet
    shad = [(b0 + 4.0, Wd * 0.12), (b0 + 16.0, Wd * 0.10), (L - 9.0, Wd * 0.10), (L - 3.4, Wd * 0.26),
            (L - 8.2, Wd * 0.38), (b0 + 18.0, Wd * 0.42), (b0 + 5.0, Wd * 0.40)]
    cv.poly([P(x, y) for x, y in shad], FROST_D, None)
    # edge highlight along the spine / tip
    cv.line([P(b0 + 2.0, -Wd * 0.34), P(b0 + 15.0, -Wd * 0.44), P(b0 + 24.0, -Wd * 0.36), P(L - 2.2, -Wd * 0.08), P(L, Wd * 0.0)], CYAN_L, 1.25)
    cv.line([P(b0 + 4.0, -Wd * 0.28), P(b0 + 22.0, -Wd * 0.30), P(L - 8.0, -Wd * 0.18)], WHITE, 0.8)

    # frost cleaver teeth along lower edge (+y)
    n_teeth = 6
    x_start, x_end = b0 + 5.0, b0 + 22.5
    for i in range(n_teeth):
        t0 = x_start + (x_end - x_start) * i / n_teeth
        t1 = x_start + (x_end - x_start) * (i + 0.55) / n_teeth
        t2 = x_start + (x_end - x_start) * (i + 1.0) / n_teeth
        y0 = Wd * 0.42
        tip_len = Wd * (0.52 if i % 2 == 0 else 0.42)
        tooth = [(t0, y0), (t1, y0 + tip_len), (t2, y0)]
        cv.poly([P(x, y) for x, y in tooth], FROST_L if i % 2 == 0 else FROST, OUT, 1.05)
        cv.line([P(t0 + 1.0, y0 + 0.4), P(t1, y0 + tip_len - 1.0)], CYAN_L, 0.65)
    # icy barbs along the spine
    for i, tx in enumerate([b0 + 7.0, b0 + 14.0, b0 + 21.0]):
        base_y = -Wd * 0.52
        barb = [(tx - 2.0, base_y + 0.5), (tx + 0.8, base_y - 3.2), (tx + 2.8, base_y + 0.3)]
        cv.poly([P(x, y) for x, y in barb], FROST_L, OUT, 1.0)
    # rune line down the fuller
    for i, tx in enumerate([b0 + 8.6, b0 + 13.0, b0 + 17.4, b0 + 21.8]):
        c = P(tx, -Wd * 0.04)
        cv.line([P(tx - 1.2, -Wd * 0.20), P(tx + 0.9, -Wd * 0.02), P(tx - 0.6, Wd * 0.14)], FROST_DD, 1.15)
        cv.line([P(tx - 1.0, -Wd * 0.19), P(tx + 0.6, -Wd * 0.04)], CYAN_L, 0.78)
        cv.line([P(tx - 2.0, -Wd * 0.04), P(tx + 1.6, -Wd * 0.04)], CYAN, 0.78)
    # frost glints
    if glow > 0.3:
        for t, off, r in [(0.45, -0.98, 2.0), (0.72, 0.86, 1.7), (0.9, -0.6, 1.5)]:
            c = P(L * t, Wd * off * 0.5)
            spark(cv, c[0], c[1], r * scale, CYAN_L, WHITE, deg=ang + 15, outline=None)
        c = P(L - 3.0, -Wd * 0.62)
        spark(cv, c[0], c[1], 2.2 * scale, CYAN_L, WHITE, deg=ang, outline=OUT)


def boss_head(cv, hx, hy, tilt=0.0, mouth_open=0.6, eye_glow=1.0, wind=0.0):
    """Bare-headed wolf king with pale mane, braided beard, gold circlet."""
    def T(x, y):
        rx, ry = rot(x, y, tilt)
        return (hx + rx, hy + ry)

    # ---- flowing back hair ----
    hair = [(-12.0, -2.0), (-13.4, -8.0), (-11.4, -14.0), (-6.4, -17.8), (0.4, -18.6), (7.4, -16.8), (11.8, -12.4),
            (13.2, -8.0), (8.0, -9.2), (2.2, -8.0), (-3.2, -5.8), (-6.2, -1.0), (-7.2, 6.6), (-10.8, 8.0), (-13.2, 3.6)]
    cv.blob(tf(hair, hx, hy, tilt), WB, OUT, 1.6)
    # long trailing locks off the back of the head
    locks = [((-9.8, 3.0), (-14.6 + wind * 0.7, 9.6), 4.3, 205), ((-11.2, 0.0), (-17.2 + wind, 4.2), 4.4, 190),
             ((-12.2, -4.2), (-18.6 + wind * 1.2, -3.2), 4.2, 178)]
    for a, b, r, aa in locks:
        pa, pb_ = T(*a), (hx + b[0], hy + b[1] + (a[1]) * 0.4)
        pb_ = T(*b)
        cv.capsule(pa, pb_, r, r * 0.48, WB, OUT, 1.4)
        cv.line([lerp_pt(pa, pb_, 0.2), lerp_pt(pa, pb_, 0.8)], WB_D, 1.25)
        cv.line([lerp_pt(pa, pb_, 0.12), lerp_pt(pa, pb_, 0.62)], WB_L, 0.95)
    # hair mass highlight + dark strands
    cv.blob(tf([(-10.6, -9.0), (-8.2, -14.6), (-3.2, -17.2), (2.0, -17.0), (5.0, -14.2), (0.8, -13.4), (-3.6, -11.2), (-7.2, -6.6), (-9.4, -1.2)], hx, hy, tilt), WB_L, None)
    cv.line([T(-9.2, -7.0), T(-6.2, -11.2), T(-1.8, -12.8), T(3.0, -12.2)], WB_D, 1.25)
    cv.line([T(-8.4, -3.0), T(-6.6, -7.2)], WB_D, 1.05)
    cv.line([T(-11.6, -5.0), T(-14.4, -2.6), T(-15.0, 2.0)], WB_D, 1.35)
    # hair top swept tufts
    for (x, y, s, a) in [(-6.2, -16.8, 4.8, 230), (-1.2, -18.0, 5.0, 262), (4.2, -17.2, 4.6, 294), (9.2, -14.6, 4.2, 322)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], s, a + tilt, WB, OUT, 1.25, WB_D)
        fur_tuft(cv, q[0] - 0.3, q[1] + 0.9, s * 0.66, a + 15 + tilt, WB_L, None)

    # ---- face ----
    face = [(-6.4, -6.0), (0.8, -8.4), (7.2, -7.4), (11.4, -3.2), (12.6, 2.0), (10.8, 6.8), (5.8, 9.4),
            (-1.0, 8.8), (-5.8, 5.2), (-7.4, 0.0)]
    cv.blob(tf(face, hx, hy, tilt), SKIN, OUT, 1.55)
    # cheek / jaw shading
    cv.blob(tf([(-5.8, 0.6), (-2.6, -1.0), (0.8, 1.6), (-0.4, 6.2), (-4.6, 5.8), (-6.8, 2.4)], hx, hy, tilt), SKIN_D, None)
    # bright cheekbone / nose bridge
    cv.blob(tf([(1.8, 0.2), (6.2, -1.0), (10.4, 1.2), (9.0, 5.6), (3.8, 6.4), (0.8, 3.2)], hx, hy, tilt), SKIN_L, None)
    # ear
    e = T(-6.6, 1.0)
    cv.ellipse(e[0], e[1], 2.6, 3.0, SKIN, OUT, 1.2, deg=tilt)
    cv.line([T(-7.2, -0.2), T(-6.4, 1.4), T(-7.2, 2.6)], SKIN_D, 0.85)

    # ---- beard ----
    beard = [(0.8, 4.6), (5.6, 6.2), (10.8, 5.0), (13.6, 6.8), (14.4, 10.8), (12.8, 15.8), (11.2, 21.2),
             (9.4, 26.8), (6.6, 29.6), (4.2, 26.8), (3.0, 21.6), (1.8, 16.2), (-0.8, 12.2), (-2.8, 8.2)]
    cv.blob(tf(beard, hx, hy, tilt), WB, OUT, 1.6)
    # big beard highlights / waves
    cv.blob(tf([(2.4, 8.0), (6.6, 8.2), (10.2, 7.4), (10.8, 11.6), (8.2, 15.2), (6.0, 13.0)], hx, hy, tilt), WB_L, None)
    cv.blob(tf([(5.6, 14.2), (9.2, 12.4), (10.8, 15.2), (9.2, 21.0), (7.4, 23.8), (6.4, 19.4)], hx, hy, tilt), WB_L, None)
    cv.line([T(10.2, 9.6), T(8.8, 15.6), T(7.2, 21.6), T(6.2, 26.0)], WB_D, 1.25)
    cv.line([T(4.4, 11.4), T(4.6, 17.2), T(5.2, 23.2), T(5.8, 27.2)], WB_D, 1.15)
    cv.line([T(1.6, 10.2), T(2.8, 15.2)], WB_D, 0.95)
    cv.line([T(2.6, 25.0), T(4.4, 28.0), T(6.2, 27.0)], WB_DD, 1.0)
    # golden beard rings
    for cxy, r in [((7.6, 22.2), 2.1), ((5.2, 25.4), 1.9)]:
        cc = T(*cxy)
        cv.circle(cc[0], cc[1], r, GOLD, OUT, 1.05)
        cv.circle(cc[0] - 0.35, cc[1] - 0.4, r * 0.4, GOLD_L, None)
    # beard tip braid
    cv.capsule(T(7.6, 27.4), T(8.2, 31.8), 1.95, 1.2, WB_D, OUT, 1.1)
    cv.capsule(T(8.2, 31.0), T(8.4, 33.2), 1.4, 0.7, GOLD, OUT, 0.85)

    # ---- mouth ----
    mo = mouth_open
    if mo > 0.25:
        mh = 2.2 + 2.6 * mo
        mouth = [(4.2, 4.6), (7.6, 4.0), (11.4, 4.6), (12.2, 5.6), (11.0, 5.8 + mh), (8.0, 6.2 + mh * 0.9), (4.8, 5.8 + mh * 0.45)]
        cv.poly(tf(mouth, hx, hy, tilt), MOUTH, OUT, 1.15)
        # tongue
        cv.poly(tf([(5.6, 6.0), (9.6, 6.0), (10.2, 5.6 + mh * 0.8), (7.2, 5.9 + mh * 0.7)], hx, hy, tilt), TONGUE, None)
        # upper teeth
        cv.poly(tf([(4.8, 4.7), (11.6, 4.8), (11.2, 5.8), (5.0, 5.6)], hx, hy, tilt), WHITE, OUT, 0.55)
        for tx in (6.0, 7.4, 8.8, 10.2):
            cv.line([T(tx, 4.9), T(tx, 5.6)], OUT, 0.55)
        # lower fangs
        for fx, fl in [(5.2, -1.7), (10.6, -1.5)]:
            cv.poly([T(fx - 0.7, 5.8 + mh * 0.7), T(fx + 0.7, 5.8 + mh * 0.7), T(fx, 5.8 + mh * 0.7 + fl)], WHITE, OUT, 0.62)
    else:
        cv.line([T(4.8, 5.0), T(8.0, 4.8), T(11.0, 5.4)], OUT, 1.25)
        cv.line([T(6.0, 6.2), T(9.4, 6.2)], SKIN_D, 0.85)

    # ---- moustache ----
    mst = [(13.0, 3.6), (10.0, 3.4), (6.2, 4.6), (2.6, 6.8), (1.0, 9.0), (3.6, 8.4), (6.8, 6.2), (10.2, 5.4), (13.2, 5.2)]
    cv.poly(tf(mst, hx, hy, tilt), WB_L, OUT, 1.25)
    cv.line([T(12.0, 4.0), T(8.0, 4.5), T(4.6, 6.2), T(2.8, 7.8)], WB, 0.95)
    cv.line([T(11.6, 4.4), T(8.2, 5.0), T(5.0, 6.8)], WB_D, 0.8)
    # lower lip beard tuft
    cv.blob(tf([(4.6, 7.0), (7.8, 7.6), (9.4, 9.4), (7.2, 10.4), (5.0, 9.0)], hx, hy, tilt), WB_D, OUT, 1.0)

    # ---- nose ----
    n = T(11.8, 1.6)
    cv.ellipse(n[0], n[1], 3.1, 2.6, SKIN_L, OUT, 1.35, deg=tilt + 8)
    cv.ellipse(n[0] - 0.8, n[1] - 0.8, 1.25, 0.78, SKIN_L, None, deg=tilt + 8)
    cv.line([T(11.0, 3.2), T(12.6, 3.1)], SKIN_DD, 0.8)

    # ---- eyes (glowing wolf-blue) ----
    for ex, ey, rx_, ry_ in [(1.6, -1.6, 2.35, 1.55), (8.0, -1.8, 2.15, 1.55)]:
        e = T(ex, ey)
        if eye_glow > 0:
            cv.glow(e[0], e[1], 5.2 * eye_glow, BLUE_GLOW, int(75 * eye_glow))
        cv.ellipse(e[0], e[1], rx_, ry_, CYAN_L, OUT, 1.0, deg=tilt - 7)
        cv.ellipse(e[0] + 0.35, e[1] + 0.08, rx_ * 0.46, ry_ * 0.82, CYAN, None, deg=tilt - 7)
        cv.ellipse(e[0] + 0.42, e[1] + 0.05, rx_ * 0.2, ry_ * 0.66, INK, None, deg=tilt - 7)
        cv.circle(e[0] - 0.6, e[1] - 0.5, 0.55, WHITE, None)
    # fierce brows
    cv.poly(tf([(-1.6, -5.4), (4.8, -4.2), (5.0, -2.4), (-1.2, -3.4)], hx, hy, tilt), WB_D, OUT, 0.95)
    cv.poly(tf([(5.6, -4.2), (11.6, -5.0), (11.8, -3.2), (5.8, -2.5)], hx, hy, tilt), WB_D, OUT, 0.95)
    cv.line([T(-0.6, -4.6), T(3.8, -3.8)], WB, 0.85)
    cv.line([T(6.6, -3.8), T(10.6, -4.4)], WB, 0.85)

    # ---- top hair over the brow + gold circlet ----
    top = [(-11.6, -5.0), (-10.8, -11.4), (-6.6, -16.2), (-0.4, -18.0), (6.0, -16.6), (11.2, -12.6),
           (13.0, -8.2), (9.8, -8.8), (6.0, -8.0), (2.6, -9.2), (-1.6, -7.6), (-5.4, -6.2), (-8.0, -3.2)]
    cv.blob(tf(top, hx, hy, tilt), WB, OUT, 1.6)
    cv.blob(tf([(-9.6, -7.4), (-8.8, -12.0), (-5.2, -15.6), (-0.8, -16.8), (2.2, -15.4), (-1.6, -13.8), (-5.4, -11.4), (-7.6, -6.8)], hx, hy, tilt), WB_L, None)
    cv.line([T(-6.0, -14.2), T(-0.6, -15.8), T(4.6, -14.6), T(8.8, -11.4)], WB_D, 1.25)
    cv.line([T(-4.8, -9.8), T(-0.6, -11.0), T(2.8, -10.0)], WB, 1.05)
    # front quiff
    cv.poly(tf([(8.6, -12.6), (14.4, -9.8), (10.8, -7.8), (7.0, -9.4)], hx, hy, tilt), WB_L, OUT, 1.2)
    cv.poly(tf([(9.6, -11.6), (13.0, -9.8), (10.2, -8.8)], hx, hy, tilt), WB, None)

    # gold circlet across the brow
    band = tf([(-6.8, -8.4), (-2.4, -9.6), (2.8, -10.2), (7.8, -9.2), (10.4, -7.6), (8.6, -6.6), (4.0, -8.0), (-1.6, -8.0), (-5.8, -6.8)], hx, hy, tilt)
    cv.poly(band, GOLD, OUT, 1.1)
    cv.line([T(-5.0, -8.0), T(-1.8, -8.9), T(2.6, -9.4), T(6.6, -8.6)], GOLD_L, 0.75)
    # crown point + gem
    cv.poly(tf([(1.2, -9.6), (2.8, -13.6), (4.6, -9.4)], hx, hy, tilt), GOLD, OUT, 1.0)
    gm = T(2.9, -9.4)
    cv.circle(gm[0], gm[1], 1.5, CYAN, OUT, 0.75)
    cv.circle(gm[0] - 0.35, gm[1] - 0.35, 0.55, CYAN_L, None)


def draw_torso(cv, pelvis, lean=0.0, tab_sway=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # ---- long royal tabard ----
    sw = tab_sway
    tab = [T(-6.6, 1.0), T(7.0, 1.0), T(7.8 + sw * 0.5, 12.2), T(4.4 + sw, 17.6), T(0.6 + sw, 13.8),
           T(-3.6 + sw, 18.6), T(-8.0 + sw * 0.5, 11.8)]
    cv.poly(tab, ROYAL_D, OUT, 1.5)
    cv.poly([T(-4.6, 2.0), T(5.2, 2.0), T(5.8 + sw * 0.5, 11.4), T(3.9 + sw, 15.0), T(0.6 + sw, 12.0),
             T(-3.0 + sw, 16.0), T(-5.8 + sw * 0.5, 10.6)], ROYAL, None)
    # icy-blue center stripe with gold edging
    cv.poly([T(-0.6, 2.4), T(3.6, 2.4), T(4.0 + sw * 0.4, 12.2), T(1.4 + sw, 14.6), T(-0.8 + sw * 0.8, 12.4)], ICE_D, None)
    cv.line([T(3.4, 3.4), T(3.8 + sw * 0.4, 12.0), T(1.6 + sw, 14.0)], GOLD, 1.45)
    cv.line([T(-0.4, 3.4), T(-0.8 + sw * 0.4, 12.2), T(1.2 + sw, 14.0)], GOLD, 1.35)
    # hem gold border
    cv.line([T(-7.4 + sw * 0.5, 11.6), T(-3.6 + sw, 17.2), T(-0.4 + sw * 0.8, 14.0), T(4.2 + sw, 16.4), T(7.2 + sw * 0.5, 12.0)], OUT, 2.6)
    cv.line([T(-7.0 + sw * 0.5, 11.6), T(-3.6 + sw, 16.2), T(-0.4 + sw * 0.8, 13.2), T(4.2 + sw, 15.4), T(6.8 + sw * 0.5, 12.0)], GOLD, 1.45)
    # wolf/rune emblem on tabard
    e = T(1.8 + sw * 0.6, 8.6)
    cv.poly(tf([(-2.6, 1.8), (-2.8, -2.4), (-1.2, -1.2), (0.0, -4.2), (1.4, -1.2), (3.0, -2.6), (2.8, 1.8), (0.2, 4.2)], e[0], e[1], lean), GOLD_L, OUT, 1.0)
    cv.line([e[0], e[1] + 0.2, ], GOLD_D, 0.8) if False else None
    cv.line([(e[0], e[1] - 0.8), (e[0], e[1] + 2.4)], GOLD_D, 1.0)
    cv.circle(e[0] - 1.2, e[1] - 0.6, 0.55, CYAN, None)
    cv.circle(e[0] + 1.2, e[1] - 0.6, 0.55, CYAN, None)
    # side hanging leather straps with gold fangs
    for x0, y0, x1, y1 in [(-6.0, 2.0, -8.8 + sw * 0.5, 9.6), (6.2, 2.0, 8.4 + sw * 0.5, 9.2)]:
        a_, b_ = T(x0, y0), T(x1, y1)
        cv.capsule(a_, b_, 1.25, 0.95, LEATHER, OUT, 1.0)
        cv.capsule(b_, polar(b_, angle_of(a_, b_), 2.4), 1.0, 0.35, BONE, OUT, 0.85)

    # ---- hip block ----
    cv.blob([T(-11.8, -3.0), T(-1.0, -5.0), T(10.8, -3.2), T(12.0, 2.6), T(3.2, 5.4), T(-8.0, 5.0), T(-13.0, 1.2)], ICE_D, OUT, 1.6)
    cv.blob([T(-9.6, -1.8), T(0.4, -3.4), T(9.2, -1.8), T(8.2, 1.4), T(-0.8, 2.2), T(-9.0, 1.2)], ICE, None)
    cv.blob([T(-10.4, 1.4), T(-4.0, 2.6), T(-4.8, 4.6), T(-9.2, 4.2)], ICE_DD, None)

    # ---- massive cuirass ----
    torso = [T(-15.6, -19.6), T(-10.4, -27.6), T(-1.4, -30.0), T(9.6, -28.4), T(16.8, -22.2), T(17.6, -12.0),
             T(15.8, -4.4), T(10.8, 1.6), T(0.8, 3.4), T(-10.4, 1.6), T(-16.4, -5.2), T(-17.4, -12.4)]
    cv.blob(torso, ICE, OUT, 1.75)
    # lower torso shadow
    cv.blob([T(-14.6, -7.2), T(-2.2, -4.4), T(12.6, -6.6), T(10.8, 0.2), T(0.6, 2.2), T(-10.2, 0.6)], ICE_D, None)
    # upper highlights
    cv.blob([T(-14.2, -18.0), T(-8.6, -25.4), T(-1.8, -27.8), T(-3.6, -22.8), T(-9.8, -18.4), T(-14.2, -12.6)], ICE_L, None)
    cv.blob([T(4.0, -27.6), T(12.0, -24.2), T(15.8, -17.4), T(11.4, -17.6), T(6.6, -22.6), T(1.6, -24.6)], ICE_L, None)
    cv.blob([T(-9.2, -22.0), T(-4.4, -25.2), T(-1.0, -24.4), T(-4.0, -20.4), T(-8.0, -17.4), T(-10.6, -19.0)], ICE_LL, None)

    # gold chest trim - V shaped collar plates / pectoral borders
    cv.line([T(-15.0, -15.4), T(-8.0, -17.8), T(-2.2, -14.8)], OUT, 2.5)
    cv.line([T(-15.0, -15.4), T(-8.0, -17.8), T(-2.2, -14.8)], GOLD, 1.65)
    cv.line([T(2.6, -14.8), T(9.4, -19.2), T(15.8, -16.2)], OUT, 2.5)
    cv.line([T(2.6, -14.8), T(9.4, -19.2), T(15.8, -16.2)], GOLD, 1.65)
    # centre breastplate ridge
    cv.line([T(-2.4, -28.2), T(-1.6, -18.4), T(-3.2, -8.2), T(-2.2, -4.4)], GOLD_D, 2.9)
    cv.line([T(-2.0, -28.0), T(-1.2, -18.4), T(-2.8, -8.4), T(-1.8, -4.6)], GOLD, 1.8)
    cv.line([T(-1.4, -27.4), T(-0.6, -18.6), T(-2.1, -9.2)], GOLD_L, 0.85)
    # gold rib trim at lower chest
    cv.line([T(-13.6, -7.4), T(-7.2, -9.6), T(-3.4, -7.4)], OUT, 2.1)
    cv.line([T(-13.6, -7.4), T(-7.2, -9.6), T(-3.4, -7.4)], GOLD, 1.35)
    cv.line([T(10.4, -7.6), T(5.6, -9.8), T(3.0, -7.4)], OUT, 2.1)
    cv.line([T(10.4, -7.6), T(5.6, -9.8), T(3.0, -7.4)], GOLD, 1.35)
    # small rivets
    for rx, ry in [(-12.4, -12.6), (-10.6, -20.4), (10.6, -12.8), (9.4, -21.6)]:
        q = T(rx, ry)
        rivet(cv, q[0], q[1], 0.95, GOLD_L, OUT, 0.65)

    # ---- great wolf emblem medallion on chest ----
    m = T(6.6, -12.4)
    cv.glow(m[0], m[1], 7.2, BLUE_GLOW, 45)
    cv.circle(m[0], m[1], 5.6, GOLD_D, OUT, 1.5)
    cv.circle(m[0], m[1], 4.8, GOLD, OUT, 1.15)
    cv.circle(m[0], m[1], 3.8, NAVY, OUT, 1.0)
    # wolf face emblem
    w = 3.55
    def M(x, y):
        rx, ry = rot(x * w, y * w, lean)
        return (m[0] + rx, m[1] + ry)
    for sgn in (-1, 1):
        cv.poly([M(sgn * 0.5, -0.3), M(sgn * 0.92, -0.98), M(sgn * 0.2, -0.7)], FUR_L, OUT, 0.8)
        cv.poly([M(sgn * 0.54, -0.42), M(sgn * 0.76, -0.82), M(sgn * 0.34, -0.64)], FUR_D, None)
    cv.blob([M(-0.62, -0.34), M(-0.2, -0.7), M(0.26, -0.66), M(0.66, -0.28), M(0.56, 0.3),
             M(0.2, 0.8), M(0.0, 0.42), M(-0.22, 0.8), M(-0.58, 0.32)], FUR_L, OUT, 0.95)
    cv.blob([M(-0.30, -0.25), M(0.02, -0.46), M(0.34, -0.22), M(0.2, 0.2), M(-0.08, 0.16)], FUR, None)
    for sgn in (-1, 1):
        e = M(sgn * 0.26, -0.16)
        cv.ellipse(e[0], e[1], 0.95, 0.65, CYAN_L, OUT, 0.55, deg=lean)
    n = M(0.0, 0.18)
    cv.ellipse(n[0], n[1], 1.2, 0.85, OUT, OUT, 0.55, deg=lean)
    cv.line([M(0, 0.24), M(0, 0.42)], OUT, 0.9)
    cv.line([M(0, 0.42), M(-0.15, 0.52)], OUT, 0.8)
    cv.line([M(0, 0.42), M(0.15, 0.52)], OUT, 0.8)
    # medallion wings / fangs
    for sgn in (-1, 1):
        p = [T(6.6 + sgn * 5.2, -12.4), T(6.6 + sgn * 8.4, -14.6), T(6.6 + sgn * 7.8, -11.0), T(6.6 + sgn * 8.6, -9.2), T(6.6 + sgn * 5.4, -10.8)]
        cv.poly(tf([(p[0][0] - px, p[0][1] - py), (p[1][0] - px, p[1][1] - py), (p[2][0] - px, p[2][1] - py), (p[3][0] - px, p[3][1] - py), (p[4][0] - px, p[4][1] - py)], px, py, 0), GOLD, OUT, 1.15) if False else None
    # simpler gold wing plates flanking the medallion
    for sgn in (-1, 1):
        wp = [T(6.6 + sgn * 4.4, -15.0), T(6.6 + sgn * 9.0, -16.4), T(6.6 + sgn * 8.2, -13.2), T(6.6 + sgn * 10.0, -10.6),
              T(6.6 + sgn * 7.4, -11.4), T(6.6 + sgn * 8.6, -8.8), T(6.6 + sgn * 4.6, -10.0)]
        cv.poly(wp, GOLD, OUT, 1.25)
        cv.poly([T(6.6 + sgn * 5.4, -13.6), T(6.6 + sgn * 8.0, -14.6), T(6.6 + sgn * 7.4, -12.8)], GOLD_L, None)

    # ---- gorget / gold collar with wolf fangs ----
    coll = [T(-11.6, -24.4), T(-2.0, -31.2), T(9.4, -27.2), T(11.4, -21.6), T(0.0, -25.8), T(-10.4, -20.4)]
    cv.poly(coll, GOLD, OUT, 1.5)
    cv.line([T(-9.8, -23.2), T(-1.8, -29.2), T(8.2, -25.8)], GOLD_L, 1.05)
    cv.line([T(-8.4, -22.6), T(-0.4, -27.4), T(7.8, -24.6)], GOLD_D, 0.8)
    # hanging fangs on collar
    for fx, fy, fl in [(-8.4, -21.6, 4.4), (-5.2, -20.6, 3.8), (7.0, -22.4, 4.0), (9.8, -21.6, 3.4)]:
        p0, p1, tip = T(fx - 0.95, fy), T(fx + 0.95, fy), T(fx + 0.1, fy + fl)
        cv.poly([p0, tip, p1], BONE, OUT, 0.95)

    # ---- big belt ----
    belt = [T(-13.6, -4.2), T(-1.0, -5.6), T(13.2, -4.0), T(13.0, 2.2), T(0.2, 3.8), T(-13.8, 2.0)]
    cv.poly(belt, GOLD_D, OUT, 1.55)
    cv.poly([T(-12.4, -3.4), T(-1.0, -4.6), T(12.0, -3.2), T(11.8, 0.8), T(0.2, 2.2), T(-12.6, 0.6)], GOLD, None)
    cv.line([T(-10.6, -2.6), T(-2.6, -3.4)], GOLD_L, 0.95)
    # belt studs
    for sx in (-10.4, -7.4, 7.6, 10.4):
        q = T(sx, -0.8)
        cv.circle(q[0], q[1], 1.05, GOLD_L, OUT, 0.6)
    # huge buckle: wolf skull shield
    b = T(1.8, 0.2)
    cv.glow(b[0], b[1], 8.0, BLUE_GLOW, 55)
    cv.ellipse(b[0], b[1], 6.2, 6.8, GOLD_L, OUT, 1.5, deg=lean)
    cv.ellipse(b[0], b[1], 4.9, 5.5, GOLD, OUT, 1.0, deg=lean)
    # wolf skull
    def B(x, y):
        rx, ry = rot(x * 3.6, y * 3.6, lean)
        return (b[0] + rx, b[1] + ry)
    for sgn in (-1, 1):
        cv.poly([B(sgn * 0.5, -0.55), B(sgn * 0.86, -1.15), B(sgn * 0.26, -0.82)], BONE, OUT, 0.8)
    cv.blob([B(-0.66, -0.42), B(-0.24, -0.78), B(0.24, -0.78), B(0.68, -0.4), B(0.58, 0.22), B(0.26, 0.44),
             B(0.2, 0.92), B(0.0, 1.16), B(-0.2, 0.92), B(-0.26, 0.44), B(-0.6, 0.2)], BONE, OUT, 1.05)
    for sgn in (-1, 1):
        e = B(sgn * 0.28, -0.12)
        cv.ellipse(e[0], e[1], 1.35, 1.0, OUT, OUT, 0.6, deg=lean)
        cv.circle(e[0] + 0.15, e[1], 0.55, CYAN_L, None)
    n = B(0.0, 0.4)
    cv.ellipse(n[0], n[1], 0.95, 0.75, OUT, OUT, 0.55, deg=lean)

    # ---- tassets / side plates hanging from belt ----
    for sgn, tx in [(-1, -9.4), (1, 9.2)]:
        p = T(tx, 2.4)
        plate = tf([(-3.0, 0.0), (3.2, 0.0), (3.6, 5.2), (0.8, 8.0), (-2.6, 5.6)], p[0], p[1], lean + sgn * 8)
        cv.poly(plate, ICE_D, OUT, 1.3)
        cv.poly(tf([(-1.8, 1.0), (1.8, 1.0), (2.2, 4.2), (0.6, 6.0), (-1.4, 4.6)], p[0], p[1], lean + sgn * 8), ICE, None)
        cv.circle(p[0] + sgn * 0.4, p[1] + 3.6, 1.15, CYAN, OUT, 0.65)
        cv.line([p[0] - 2.4, p[1] + 5.6 + 1.0, p[0] + 0.6, p[1] + 7.2, p[0] + 2.6, p[1] + 5.8], GOLD, 1.1) if False else None
        q0 = tf([(-2.6, 5.4)], p[0], p[1], lean + sgn * 8)[0]
        q1 = tf([(0.8, 7.4)], p[0], p[1], lean + sgn * 8)[0]
        q2 = tf([(3.2, 5.2)], p[0], p[1], lean + sgn * 8)[0]
        cv.line([q0, q1, q2], GOLD, 1.25)

    # fur fringe along left hip
    for x, y, s, a in [(-12.6, 2.8, 4.6, 155), (-10.2, 5.4, 5.0, 135), (-7.0, 6.2, 4.4, 115)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], s, a + lean, FUR, OUT, 1.05, FUR_D)


def draw_fur_mantle(cv, pelvis, lean=0.0, sway=0.0):
    """Grey fur collar over both shoulders, under the wolf pelt."""
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)
    # right shoulder fur roll
    rolls = [((7.0, -26.2), (17.0, -24.8), 5.0), ((11.2, -23.6), (17.8, -18.8), 4.6), ((2.4, -25.0), (11.0, -25.8), 4.8)]
    for a, b, r in rolls:
        pa, pb_ = T(*a), T(*b)
        cv.capsule(pa, pb_, r, r * 0.62, FUR, OUT, 1.4)
        cv.line([lerp_pt(pa, pb_, 0.2), lerp_pt(pa, pb_, 0.78)], FUR_L, 1.15)
    # tufts on top and shoulder right edge
    for x, y, s, a in [(8.4, -26.8, 4.4, 290), (13.2, -25.6, 4.6, 305), (16.2, -21.8, 4.4, 330), (14.4, -18.4, 4.0, 20)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], s, a + lean, FUR, OUT, 1.1, FUR_D)
        fur_tuft(cv, q[0] + 0.4, q[1] + 0.8, s * 0.65, a + 12 + lean, FUR_L, None)
    # dark fur strokes
    cv.line([T(8.6, -23.0), T(11.6, -23.8), T(13.2, -21.6)], FUR_D, 1.1)
    cv.line([T(12.8, -19.8), T(15.0, -19.0)], FUR_D, 0.95)


def draw_pelt(cv, pelvis, lean=0.0, sway=0.0, bob=0.0, head_bob=0.0, wind=0.0):
    """Great wolf-pelt mantle and wolf head over the left shoulder."""
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)
    anchor = T(-25.8, -37.0)
    ax, ay = anchor
    s = 1.32
    # extra long mane locks trailing behind/down (hero pelt)
    locks = [((-9.6, -3.0), (-16.2 + sway * 1.3, 4.8), 6.0), ((-11.2, 3.4), (-18.2 + sway * 1.6, 13.4), 5.8),
             ((-9.6, 10.4), (-15.2 + sway * 1.8, 21.4), 5.6), ((-5.2, 16.4), (-9.4 + sway * 1.8, 28.6), 5.0),
             ((0.4, 18.8), (-1.8 + sway * 1.6, 31.0), 4.6), ((6.2, 15.0), (7.8 + sway * 1.3, 26.2), 4.4)]
    for a, b, r in locks:
        pa = (ax + a[0] * s, ay + a[1] * s + bob)
        pb_ = (ax + b[0] * s, ay + b[1] * s + bob)
        cv.capsule(pa, pb_, r, r * 0.46, FUR, OUT, 1.6)
        cv.line([lerp_pt(pa, pb_, 0.16), lerp_pt(pa, pb_, 0.82)], FUR_D, 1.45)
        cv.line([lerp_pt(pa, pb_, 0.12), lerp_pt(pa, pb_, 0.64)], FUR_L, 1.45)
        cv.line([lerp_pt(pa, pb_, 0.3), lerp_pt(pa, pb_, 0.72)], FUR_LL, 0.9)
    wolf_pelt(cv, ax, ay + bob, scale=s, facing=1, sway=sway * 1.5, head_bob=head_bob, mane=True)
    # shoulder fur drape connecting pelt to chest
    for a, b, r in [((-8.6, 10.0), (-2.8, 19.0), 4.8), ((-3.0, 14.0), (3.4, 23.0), 4.6), ((2.4, 14.6), (8.6, 21.6), 4.2)]:
        pa = (ax + a[0] * s, ay + a[1] * s + bob)
        pb_ = (ax + b[0] * s, ay + b[1] * s + bob)
        cv.capsule(pa, pb_, r, r * 0.5, FUR, OUT, 1.5)
        cv.line([lerp_pt(pa, pb_, 0.2), lerp_pt(pa, pb_, 0.8)], FUR_L, 1.2)
    # gold pauldron-like pelt clasp with cyan gem at wolf neck
    cc = (ax + 10.2 * s, ay + 11.8 * s + bob)
    cv.circle(cc[0], cc[1], 3.4, GOLD, OUT, 1.2)
    cv.circle(cc[0], cc[1], 1.9, NAVY, OUT, 0.75)
    cv.circle(cc[0], cc[1], 1.05, CYAN_L, None)
    # icy glints on wolf head
    e = (ax + 10.0 * s, ay + 3.6 * s + bob)
    spark(cv, e[0] + 3.0, e[1] - 4.2, 1.7, CYAN_L, WHITE, deg=15, outline=None)


def draw_leman_russ(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (2.5, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (-2.8, 0.0, 0.0))
    hand = pose.get("hand", (84.0, 73.5))
    sword_ang = pose.get("sword_ang", 58.0)
    sword_glow = pose.get("sword_glow", 1.0)
    far_hand = pose.get("far_hand", (35.5, 71.5))
    far_bend = pose.get("far_bend", 1)
    show_sword = pose.get("show_sword", True)
    cape_sway = pose.get("cape_sway", 0.0)
    cape_lift = pose.get("cape_lift", 0.0)
    tab_sway = pose.get("tab_sway", 0.0)
    pelt_sway = pose.get("pelt_sway", 0.0)
    pelt_bob = pose.get("pelt_bob", 0.0)
    wolf_bob = pose.get("wolf_bob", 0.0)
    mantle_sway = pose.get("mantle_sway", 0.0)
    mouth_open = pose.get("mouth_open", 0.6)
    eye_glow = pose.get("eye_glow", 1.0)
    wind = pose.get("wind", 0.0)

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

    # ----- behind effects -----
    if pose.get("slash"):
        for sl in pose["slash"]:
            slash_arc(cv, sl["cx"], sl["cy"], sl["rx"], sl["ry"], sl["a0"], sl["a1"],
                      width=sl.get("w", 6.0), deg=sl.get("deg", 0.0), color=sl.get("color", CYAN_L), core=sl.get("core", WHITE))
    if pose.get("back_glow"):
        g = pose["back_glow"]
        cv.glow(g[0], g[1], g[2], BLUE_GLOW, 75)

    pelvis = (57.0 + bx, 79.5 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # royal cape first
    draw_cape(cv, pelvis, lean * 0.35, cape_sway, cape_lift)

    # legs
    boss_leg(cv, T(-4.8, 1.2), (49.8 + far_dx + bx * 0.4, ANKLE_Y - far_lift), far_pitch, near=False)
    boss_leg(cv, T(4.6, 0.4), (62.8 + near_dx + bx * 0.4, ANKLE_Y - near_lift), near_pitch, near=True)

    # torso + belt + tabard
    draw_torso(cv, pelvis, lean, tab_sway)

    # fur mantle (right shoulder)
    draw_fur_mantle(cv, pelvis, lean, mantle_sway)

    # wolf pelt over the back / left shoulder
    draw_pelt(cv, pelvis, lean, pelt_sway, pelt_bob, wolf_bob, wind)

    # head
    hc = T(4.8, -43.8)
    hc = (hc[0] + pose.get("head_dx", 0.0), hc[1] + head_nod)
    boss_head(cv, hc[0], hc[1], tilt=head_tilt + lean * 0.45, mouth_open=mouth_open, eye_glow=eye_glow, wind=wind)

    # far arm (free fist, darker)
    far_sh = T(-12.0, -23.6)
    fh = (far_hand[0], far_hand[1])
    boss_arm(cv, far_sh, fh, near=False, bend=far_bend, l1=11.8, l2=11.8, glove_r=4.2, fist=True)

    # greatsword
    if show_sword:
        draw_greatsword(cv, hand, sword_ang, length=pose.get("sword_len", 40.0), width=pose.get("sword_w", 11.0),
                        scale=1.0, glow=sword_glow)

    # near arm + pauldron + fist
    near_sh = T(13.0, -24.6)
    boss_arm(cv, near_sh, hand, near=True, bend=pose.get("near_bend", 1), l1=12.4, l2=12.4, glove_r=4.3, fist=False)
    # pauldron: huge, layered, with spike and gem
    pauldron(cv, near_sh[0] + 0.6, near_sh[1] - 1.4, 10.6, 9.6, deg=lean + pose.get("pauldron_deg", -10.0),
             base=ICE, light=ICE_L, dark=ICE_D, spike=True, rivets=True, ow=1.5)
    # extra gold inner ring on pauldron
    cv.ellipse(near_sh[0] + 0.2, near_sh[1] - 1.0, 7.9, 7.1, None, GOLD_D, 1.0, deg=lean - 10, n=22)
    cv.ellipse(near_sh[0] + 0.2, near_sh[1] - 1.0, 7.7, 6.9, None, GOLD, 0.55, deg=lean - 10, n=22)
    # gem + rivets
    g_ = (near_sh[0] + 0.6, near_sh[1] - 1.6)
    cv.circle(g_[0], g_[1], 2.3, GOLD, OUT, 0.95)
    cv.circle(g_[0], g_[1], 1.35, CYAN, OUT, 0.65)
    cv.circle(g_[0] - 0.35, g_[1] - 0.35, 0.5, CYAN_L, None)
    for a in (-140, -40, 70):
        q = polar((near_sh[0] + 0.5, near_sh[1] - 1.3), a + lean - 10, 8.1)
        rivet(cv, q[0], q[1], 0.95, GOLD_L, OUT, 0.6)
    # fur tufts peeking under pauldron rim
    for a, s, aa in [(60, 4.7, 55), (95, 4.5, 85), (128, 4.2, 125)]:
        q = polar((near_sh[0] + 0.5, near_sh[1] - 0.8), a + lean, 9.0)
        fur_tuft(cv, q[0], q[1], s, aa + lean, FUR, OUT, 1.0, FUR_D)

    # fist over sword grip
    cv.circle(hand[0], hand[1], 4.5, ICE_D, OUT, 1.4)
    cv.ellipse(hand[0] - 0.6, hand[1] - 0.9, 2.6, 1.6, ICE, None, deg=-25)
    for k in (-1.2, 0.1, 1.35):
        cv.line([(hand[0] + k, hand[1] + 0.7), (hand[0] + k + 0.45, hand[1] + 2.6)], NAVY, 0.7)
        cv.circle(hand[0] + k, hand[1] + 1.9, 0.6, GOLD, OUT, 0.45)

    # dropped greatsword (death)
    if pose.get("dropped_sword"):
        ds = pose["dropped_sword"]
        cv.reset_transform()
        draw_greatsword(cv, ds["hand"], ds["ang"], length=ds.get("len", 38.0), width=ds.get("w", 10.0),
                        scale=1.0, glow=ds.get("glow", 0.25))

    # ground shock ring (drawn under sparks)
    if pose.get("shock"):
        cv.reset_transform()
        for sh in pose["shock"]:
            pts = arc_pts(sh["x"], sh["y"], sh["rx"], sh["ry"], sh.get("a0", 140), sh.get("a1", 400), 26)
            cv.glow_line(pts, CYAN, sh["w"] * 2.0, 125)
            cv.polyline_outlined(pts, CYAN_L, sh["w"], OUT, 1.0)
            cv.line(pts, WHITE, max(0.7, sh["w"] * 0.36))
            # crack spikes
            for a in range(int(sh.get("a0", 140)), int(sh.get("a1", 400)), 52):
                p0 = polar((sh["x"], sh["y"]), a, sh["rx"] * 1.0)
                p1 = polar((sh["x"], sh["y"]), a + 5, sh["rx"] * 1.26)
                cv.polyline_outlined([p0, p1], CYAN, 1.8, OUT, 0.85)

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
            elif kind == "shock":
                _, x, y, rx_, ry_, w_ = fx
                pts = arc_pts(x, y, rx_, ry_, 150, 395, 26)
                cv.glow_line(pts, CYAN, w_ * 2.0, 120)
                cv.polyline_outlined(pts, CYAN_L, w_, OUT, 1.0)
                cv.line(pts, WHITE, max(0.7, w_ * 0.36))
            elif kind == "roar":
                # shock arcs radiating from the mouth
                _, x, y, r, n_ = fx
                for k in range(n_):
                    a = -34 + k * 22
                    p0 = polar((x, y), a, r * 0.42)
                    p1 = polar((x, y), a + 6, r * 0.72)
                    p2 = polar((x, y), a - 3, r)
                    cv.polyline_outlined([p0, p1, p2], WHITE if k % 2 else CYAN_L, 1.6, OUT, 0.8)


# ---------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------
def idle_poses():
    poses = []
    bob = [0.0, -0.9, -1.9, -0.7]
    for i in range(4):
        poses.append(dict(
            bob=bob[i], lean=[0.0, -1.2, -2.4, -0.9][i],
            near=(2.5, 0.0, 0.0), far=(-2.8, 0.0, 0.0),
            hand=(84.0 + [0, 0.3, 0.6, 0.2][i], 73.5 - 0.8 * (-bob[i] / 1.9) * 1.5 - bob[i] * 0.2),
            sword_ang=58.0 + [0, 0.8, 1.6, 0.5][i], sword_glow=[1.0, 1.08, 1.18, 1.03][i],
            far_hand=(35.5 + [0, 0.3, 0.6, 0.2][i], 71.5 + bob[i] * 0.6),
            cape_sway=[0.0, 1.4, 2.6, 0.8][i], cape_lift=[0.0, 0.4, 0.8, 0.2][i],
            tab_sway=[0.0, 0.6, 1.2, 0.4][i], pelt_sway=[0.0, 0.5, 1.0, 0.3][i],
            pelt_bob=[0.0, -0.2, -0.5, -0.1][i], wolf_bob=[0.0, -0.25, -0.55, -0.15][i],
            mantle_sway=[0.0, 0.4, 0.8, 0.25][i],
            head_tilt=[0.0, -1.4, -2.6, -0.9][i], head_nod=[0.0, 0.35, 0.0, 0.3][i],
            mouth_open=[0.55, 0.7, 0.9, 0.6][i], eye_glow=[1.0, 1.1, 1.22, 1.04][i],
            wind=[0.0, 1.0, 1.8, 0.6][i],
        ))
    return poses


def walk_poses():
    near_dx = [10.0, 5.4, -1.4, -10.0, -5.4, 4.0]
    near_lift = [0.0, 0.0, 0.0, 0.0, 5.6, 4.8]
    near_pitch = [0.0, 0.0, 0.0, 0.0, -12.0, -14.0]
    far_dx = [-10.0, -5.4, 4.0, 10.0, 5.4, -1.4]
    far_lift = [0.0, 5.2, 5.8, 0.0, 0.0, 0.0]
    far_pitch = [0.0, -12.0, -14.0, 0.0, 0.0, 0.0]
    bob = [0.6, 2.3, -1.7, 0.6, 2.3, -1.7]
    lean = [5.5, 7.0, 4.0, 5.5, 7.0, 4.0]
    bx = [1.0, 0.6, -0.4, -1.0, -0.6, 0.4]
    arm_s = [-1.0, -0.5, 0.5, 1.0, 0.5, -0.5]  # + sword arm forward
    poses = []
    for i in range(6):
        s = arm_s[i]
        poses.append(dict(
            bx=bx[i], bob=bob[i], lean=lean[i],
            near=(near_dx[i], near_lift[i], near_pitch[i]),
            far=(far_dx[i], far_lift[i], far_pitch[i]),
            hand=(81.6 + 1.6 * s, 72.8 - 1.8 * s - 0.45 * bob[i]),
            sword_ang=53.0 + 3.6 * s + [0, 1.4, -1.8, 0, 1.4, -1.8][i],
            sword_glow=1.0,
            far_hand=(35.8 - 2.6 * s, 70.8 + 2.4 * s + 0.4 * bob[i]),
            far_bend=1,
            cape_sway=[-3.8, -2.3, -0.2, 3.8, 2.3, 0.2][i], cape_lift=[1.4, 0.7, 0.1, 1.4, 0.7, 0.1][i],
            tab_sway=[-3.0, -1.8, -0.2, 3.0, 1.8, 0.2][i], pelt_sway=[-2.2, -1.2, -0.2, 2.2, 1.2, 0.2][i],
            pelt_bob=[0.3, 0.5, 0.0, 0.3, 0.5, 0.0][i], wolf_bob=[0.3, 0.6, 0.0, 0.3, 0.6, 0.0][i],
            mantle_sway=[-1.6, -0.9, 0.0, 1.6, 0.9, 0.0][i],
            head_tilt=[-2.0, -1.0, -2.8, -2.0, -1.0, -2.8][i], head_nod=[0.3, 0.8, 0.0, 0.3, 0.8, 0.0][i],
            mouth_open=[0.55, 0.65, 0.8, 0.55, 0.65, 0.8][i], eye_glow=1.05,
            wind=[3.0, 1.8, 0.0, -2.2, -1.3, 0.0][i],
        ))
    return poses


def attack_poses():
    poses = []
    # f0: inhale, coil back, greatsword drawn up behind the shoulder
    poses.append(dict(
        bx=-2.0, bob=2.4, lean=-10.0, fit_ox=1.8,
        near=(-3.4, 0.0, 0.0), far=(-6.2, 0.0, 5.0),
        hand=(69.0, 49.5), sword_ang=-128.0, sword_glow=1.15,
        far_hand=(39.0, 68.0), far_bend=1,
        cape_sway=-2.6, cape_lift=2.0, tab_sway=-2.0, pelt_sway=0.4, mantle_sway=-1.1,
        pelt_bob=-0.4, wolf_bob=-0.3,
        head_tilt=5.0, head_nod=-0.6, mouth_open=0.75, eye_glow=1.25, wind=-3.0,
        slash=[dict(cx=60.0, cy=64.0, rx=41.0, ry=42.0, a0=-172, a1=-128, w=3.4, color=CYAN, core=CYAN_L)],
    ))
    # f1: ROAR + overhead sweep, body surges, huge arc
    poses.append(dict(
        bx=1.6, bob=-2.0, lean=7.0,
        near=(7.0, 0.0, -5.0), far=(-8.0, 1.0, 12.0),
        hand=(72.0, 38.0), sword_ang=-43.0, sword_glow=1.3,
        far_hand=(30.0, 57.0), far_bend=1,
        cape_sway=4.4, cape_lift=5.0, tab_sway=3.2, pelt_sway=2.8, mantle_sway=2.0,
        pelt_bob=0.5, wolf_bob=0.4,
        head_tilt=-7.0, head_nod=0.3, mouth_open=1.0, eye_glow=1.45, wind=3.6,
        back_glow=(58.0, 46.0, 26.0),
        slash=[dict(cx=64.0, cy=61.0, rx=41.0, ry=45.0, a0=-126, a1=-26, w=6.2, color=CYAN_L, core=WHITE)],
        screen_fx=[("roar", 77.5, 38.0, 17.0, 5), ("spark", 104.0, 12.0, 3.2, CYAN_L, 15),
                   ("spark", 92.0, 6.0, 2.1, WHITE, 10), ("spark", 98.0, 28.0, 2.0, CYAN, 25)],
    ))
    # f2: full horizontal cleave, roaring shockwave, ground cracks
    poses.append(dict(
        bx=3.2, bob=2.0, lean=15.0,
        near=(9.2, 0.0, 0.0), far=(-9.2, 0.6, 14.0),
        hand=(66.0, 63.5), sword_ang=30.0, sword_glow=1.35,
        far_hand=(31.0, 70.0), far_bend=1,
        cape_sway=7.0, cape_lift=6.0, tab_sway=4.2, pelt_sway=3.6, mantle_sway=2.6,
        pelt_bob=0.6, wolf_bob=0.5,
        head_tilt=-8.0, head_nod=0.9, mouth_open=1.0, eye_glow=1.5, wind=4.6,
        back_glow=(64.0, 66.0, 27.0),
        slash=[dict(cx=63.0, cy=65.0, rx=43.0, ry=46.0, a0=-86, a1=40, w=7.0, color=CYAN_L, core=WHITE)],
        shock=[dict(x=97.0, y=98.0, rx=13.0, ry=12.0, w=3.4, a0=140, a1=400)],
        screen_fx=[("roar", 80.0, 43.0, 14.0, 4), ("spark", 106.0, 78.0, 3.0, CYAN_L, 15),
                   ("spark", 101.0, 94.0, 2.2, CYAN_L, 25), ("spark", 107.0, 60.0, 2.0, CYAN, 20),
                   ("spark", 88.0, 102.0, 2.2, WHITE, 30)],
    ))
    # f3: follow-through, sword swings low, recover
    poses.append(dict(
        bx=1.4, bob=1.4, lean=7.0,
        near=(4.6, 0.0, 0.0), far=(-4.6, 0.0, 4.0),
        hand=(76.0, 72.0), sword_ang=58.0, sword_glow=1.05,
        far_hand=(34.0, 72.0), far_bend=1,
        cape_sway=4.6, cape_lift=3.0, tab_sway=2.6, pelt_sway=2.2, mantle_sway=1.6,
        pelt_bob=0.3, wolf_bob=0.2,
        head_tilt=-3.0, head_nod=0.5, mouth_open=0.75, eye_glow=1.25, wind=2.6,
        slash=[dict(cx=64.0, cy=66.0, rx=41.0, ry=44.0, a0=-22, a1=44, w=3.4, color=CYAN, core=CYAN_L)],
        screen_fx=[("spark", 103.0, 94.0, 1.8, CYAN_L, 20), ("spark", 106.0, 84.0, 1.5, CYAN, 15)],
    ))
    return poses


def death_poses():
    poses = []
    # f0: hit - reels back, sword arm thrown wide, pelt and cape blown
    poses.append(dict(
        bx=-1.0, bob=0.6, lean=-12.0, fit_ox=1.6,
        near=(1.0, 1.8, 0.0), far=(-4.6, 0.0, 0.0),
        hand=(75.0, 59.0), sword_ang=-34.0, sword_glow=0.85,
        far_hand=(30.0, 64.0), far_bend=1,
        cape_sway=-3.2, cape_lift=3.0, tab_sway=-2.4, pelt_sway=0.8, mantle_sway=-1.3,
        pelt_bob=-0.5, wolf_bob=-0.4,
        head_tilt=12.0, head_nod=-0.8, mouth_open=0.95, eye_glow=1.05, wind=-4.0,
        screen_fx=[("hit", 74.0, 57.0, 7.0), ("spark", 88.0, 46.0, 2.6, FIRE_L, 15), ("spark", 92.0, 70.0, 2.4, CYAN_L, 25)],
    ))
    # f1: forced to one knee, sword point dragging, head bowed
    poses.append(dict(
        bx=-1.7, bob=8.2, lean=-15.0, fit_ox=2.0,
        near=(-1.0, 0.0, 0.0), far=(-7.4, 0.0, 0.0),
        hand=(66.0, 76.0), sword_ang=48.0, sword_len=36.0, sword_glow=0.55,
        far_hand=(38.0, 82.0), far_bend=1,
        cape_sway=-1.5, cape_lift=1.0, tab_sway=-1.4, pelt_sway=0.4, mantle_sway=-0.7,
        pelt_bob=0.4, wolf_bob=0.4,
        head_tilt=14.0, head_nod=1.6, mouth_open=0.6, eye_glow=0.8, wind=-2.0,
        screen_fx=[("hit", 64.0, 48.0, 3.4), ("puff", 38.0, 104.5, 3.2, STEEL_L), ("puff", 32.5, 102.5, 2.4, FUR_L),
                   ("puff", 44.5, 103.0, 2.2, FUR)],
    ))
    # f2: toppling backwards (rigid fall transform, limbs flailing)
    poses.append(dict(
        gt=(56.0, 82.0, -30.0, 54.0, 88.0), autofit=True,
        bx=-1.6, bob=2.8, lean=-14.0,
        near=(7.4, 6.8, -14.0), far=(-8.6, 4.2, -16.0),
        hand=(70.0, 58.0), sword_ang=-18.0, sword_glow=0.5, show_sword=False,
        far_hand=(34.0, 58.0), far_bend=1,
        cape_sway=2.0, cape_lift=3.0, tab_sway=-2.0, pelt_sway=-2.6, mantle_sway=-1.6,
        pelt_bob=0.2, wolf_bob=0.2,
        head_tilt=14.0, head_nod=0.5, mouth_open=0.8, eye_glow=0.6, wind=1.0,
        dropped_sword=dict(hand=(76.0, 94.0), ang=-12.0, len=34.0, w=9.6, glow=0.35),
    ))
    # f3: hits the ground on his back / pelt
    poses.append(dict(
        gt=(56.0, 84.0, -84.0, 55.0, 81.0), autofit=True,
        bx=-1.0, bob=0.0, lean=-4.0,
        near=(8.0, 4.4, -14.0), far=(-3.4, 0.0, -10.0),
        hand=(50.0, 78.0), sword_ang=82.0, show_sword=False,
        far_hand=(39.0, 69.0), far_bend=1,
        cape_sway=-2.0, cape_lift=0.2, tab_sway=-1.4, pelt_sway=-3.2, mantle_sway=-1.2,
        pelt_bob=0.0, wolf_bob=0.0,
        head_tilt=19.0, head_nod=0.0, mouth_open=0.5, eye_glow=0.4, wind=-1.0,
        dropped_sword=dict(hand=(76.0, 105.2), ang=5.0, len=30.0, w=8.6, glow=0.28),
        screen_fx=[("spark", 18.0, 64.0, 2.2, CYAN_L, 15)],
    ))
    # f4: settled, wolf-spirit wisps and snow motes rising
    poses.append(dict(
        gt=(56.0, 84.0, -88.0, 55.0, 81.4), autofit=True,
        bx=-1.0, bob=0.5, lean=-2.0,
        near=(6.4, 1.8, -8.0), far=(-3.4, 0.0, -6.0),
        hand=(51.0, 79.4), sword_ang=86.0, show_sword=False,
        far_hand=(40.0, 71.0), far_bend=1,
        cape_sway=-2.6, cape_lift=0.1, tab_sway=-0.5, pelt_sway=-4.0, mantle_sway=-1.4,
        pelt_bob=0.0, wolf_bob=0.0,
        head_tilt=23.0, head_nod=0.3, mouth_open=0.3, eye_glow=0.2, wind=-0.6,
        dropped_sword=dict(hand=(75.0, 106.2), ang=6.0, len=29.5, w=8.6, glow=0.2),
        screen_fx=[
            ("wisp", [(56, 70), (53, 60), (61, 50), (56, 39), (66, 28)], CYAN, 2.8, 180),
            ("wisp", [(70, 74), (74, 64), (68, 54), (76, 43)], CYAN_L, 2.0, 155),
            ("wisp", [(42, 76), (39, 68), (45, 59)], CYAN, 1.8, 140),
            ("spark", 53.0, 24.0, 2.8, CYAN_L, 20),
            ("spark", 73.0, 38.0, 2.4, CYAN, 15),
            ("spark", 81.0, 96.0, 2.0, CYAN_L, 25),
        ],
    ))
    return poses


def render_strip(poses):
    strip = Image.new("RGBA", (W * 2 * len(poses), H * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(W, H)
        draw_leman_russ(cv, p)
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
    sheet.save("_debug_leman_russ.png")
    print("saved", sheet.size)
