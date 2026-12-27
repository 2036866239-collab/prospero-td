"""Wolf Guard Terminator (terminator) - heavy armour, wolf shield and thunder hammer.
80x80 art grid -> 160x160 cell.
"""
from __future__ import annotations

import math
from puppet import *

FIT_SCALE = 0.95

W = H = 80
GY = 79.0
ANKLE_Y = 75.2

HORN = "#eee5ca"
HORN_L = "#fff8e4"
HORN_D = "#a29574"
T_HAIR = "#c3742e"
T_HAIR_L = "#eba14a"
T_HAIR_D = "#804417"


def tcols(near=True):
    if near:
        return dict(armor=ICE, light=ICE_L, dark=ICE_D, ddark=ICE_DD, boot=ICE_D, boot_l=ICE, boot_d=NAVY,
                    trim=GOLD, trim_l=GOLD_L, trim_d=GOLD_D, glove=ICE_D, glove_l=ICE, glove_d=NAVY)
    return dict(armor=ICE_D, light=ICE, dark=ICE_DD, ddark=NAVY, boot=NAVY_L, boot_l=ICE_D, boot_d=NAVY,
                trim=GOLD_D, trim_l=GOLD, trim_d=GOLD_DD, glove=NAVY_L, glove_l=ICE_D, glove_d=NAVY)


def term_boot(cv, ankle, pitch, near=True):
    c = tcols(near)
    # huge armoured boot
    pts = [(-3.6, -3.8), (2.6, -4.0), (3.6, -2.0), (6.2, -1.2), (8.4, 0.4), (8.6, 2.8), (7.0, 3.8),
           (-3.6, 3.8), (-4.6, 2.0), (-4.4, -1.4)]
    cv.poly(tf(pts, ankle[0], ankle[1], pitch), c["boot"], OUT, 1.4)
    # upper plate highlight
    cv.poly(tf([(-3.0, -3.0), (2.0, -3.1), (2.8, -1.4), (0.8, -0.2), (-3.0, -0.4)], ankle[0], ankle[1], pitch), c["boot_l"], None)
    # dark sole
    cv.poly(tf([(-4.0, 2.4), (8.0, 2.4), (7.0, 3.5), (-3.6, 3.5)], ankle[0], ankle[1], pitch), c["boot_d"], None)
    # steel toe & gold band
    cv.poly(tf([(4.4, -1.1), (8.2, 0.3), (8.4, 2.5), (4.8, 2.8)], ankle[0], ankle[1], pitch), STEEL, OUT, 1.0)
    cv.line(tf([(5.2, 0.2), (7.4, 1.0)], ankle[0], ankle[1], pitch), STEEL_L, 0.65)
    cv.poly(tf([(2.9, -2.0), (4.6, -1.3), (4.8, 2.6), (3.0, 2.6)], ankle[0], ankle[1], pitch), c["trim"], OUT, 0.9)
    # rivets
    for rx, ry in [(2.2, -1.8), (-2.0, 1.4)]:
        q = tf([(rx, ry)], ankle[0], ankle[1], pitch)[0]
        cv.circle(q[0], q[1], 0.7, c["trim_l"], OUT, 0.5)
    # fur cuff
    cuff = tf([(-2.4, -4.0)], ankle[0], ankle[1], pitch)[0]
    cv.ellipse(cuff[0], cuff[1], 4.4, 2.3, FUR if near else FUR_D, OUT, 1.05, deg=pitch)
    cv.ellipse(cuff[0] - 0.4, cuff[1] - 0.5, 2.6, 1.1, FUR_L if near else FUR, None, deg=pitch)


def term_leg(cv, hip, ankle, pitch, near=True, bend=-1):
    c = tcols(near)
    knee, ank = ik(hip, ankle, 8.3, 8.6, bend)
    # thigh
    cv.capsule(hip, knee, 4.9, 4.1, c["armor"], OUT, 1.4)
    cv.line([lerp_pt(hip, knee, 0.2), lerp_pt(hip, knee, 0.72)], c["light"], 1.05)
    # shin
    cv.capsule(knee, ank, 3.9, 3.5, c["armor"], OUT, 1.35)
    cv.capsule(lerp_pt(knee, ank, 0.3), lerp_pt(knee, ank, 0.75), 1.7, 1.7, c["dark"], None)
    cv.line([lerp_pt(knee, ank, 0.3), lerp_pt(knee, ank, 0.72)], c["light"], 0.9)
    # huge knee cop
    kd = angle_of(hip, knee) - 90
    cv.ellipse(knee[0], knee[1], 4.5, 4.0, c["trim"], OUT, 1.25, deg=kd)
    cv.ellipse(knee[0] - 0.15, knee[1] - 0.1, 3.25, 2.85, c["armor"], OUT, 0.9, deg=kd)
    cv.ellipse(knee[0] - 0.8, knee[1] - 0.9, 1.45, 1.0, c["light"], None, deg=kd)
    cv.circle(knee[0] + 1.3, knee[1] + 1.1, 0.8, c["trim_l"], OUT, 0.55)
    term_boot(cv, ank, pitch, near)
    return knee, ank


def term_arm(cv, sh, hand, near=True, bend=1, l1=11.2, l2=11.2, glove_r=4.1, fist=True, pauldron_on=True):
    c = tcols(near)
    el, hd = ik(sh, hand, l1, l2, bend)
    cv.capsule(sh, el, 4.7, 4.1, c["armor"], OUT, 1.4)
    cv.line([lerp_pt(sh, el, 0.22), lerp_pt(sh, el, 0.78)], c["light"], 1.1)
    cv.capsule(el, hd, 4.0, 4.1, c["armor"], OUT, 1.35)
    cv.line([lerp_pt(el, hd, 0.22), lerp_pt(el, hd, 0.62)], c["light"], 1.0)
    # gold bracer
    w1, w2 = lerp_pt(el, hd, 0.56), lerp_pt(el, hd, 0.96)
    cv.capsule(w1, w2, 4.3, 4.25, c["trim"], OUT, 1.15)
    cv.line([lerp_pt(w1, w2, 0.25), lerp_pt(w1, w2, 0.65)], c["trim_l"], 0.9)
    # elbow cop
    cv.circle(el[0], el[1], 3.9, c["trim"] if near else c["dark"], OUT, 1.15)
    cv.circle(el[0] - 0.1, el[1] - 0.1, 2.4, c["armor"], OUT, 0.85)
    if fist:
        cv.circle(hd[0], hd[1], glove_r, c["glove"], OUT, 1.3)
        cv.ellipse(hd[0] - 0.6, hd[1] - 0.9, glove_r * 0.55, glove_r * 0.36, c["glove_l"], None, deg=-25)
        for k in (-1.1, 0.1, 1.3):
            cv.line([(hd[0] + k, hd[1] + 0.7), (hd[0] + k + 0.4, hd[1] + 2.4)], c["glove_d"], 0.65)
    return el, hd


def term_torso(cv, pelvis, lean, tab_sway=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # tabard / wolf-tail loincloth
    sw = tab_sway
    tab = [T(-5.4, 0.6), T(5.6, 0.6), T(6.2 + sw * 0.4, 8.6), T(3.4 + sw, 12.6), T(0.4 + sw, 9.8),
           T(-2.8 + sw, 13.4), T(-6.6 + sw * 0.4, 8.4)]
    cv.poly(tab, NAVY_L, OUT, 1.35)
    cv.poly([T(-3.6, 1.6), T(4.0, 1.6), T(4.4 + sw * 0.4, 8.0), T(3.0 + sw, 10.6), T(0.4 + sw, 8.4),
             T(-2.4 + sw, 11.2), T(-4.6 + sw * 0.4, 7.4)], ICE_D, None)
    # gold / cyan rune on tabard
    c = T(0.2 + sw * 0.6, 7.4)
    cv.line([T(0.2 + sw * 0.6, 4.6), T(0.2 + sw * 0.6, 9.8)], GOLD, 1.2)
    cv.line([T(-2.0 + sw * 0.4, 6.4), T(2.4 + sw * 0.8, 6.4)], GOLD, 1.1)
    cv.line([T(-1.8 + sw * 0.4, 8.6), T(2.2 + sw * 0.8, 8.6)], CYAN, 0.95)
    # gold edge
    cv.line([T(-4.8 + sw * 0.4, 8.6), T(-2.6 + sw, 11.6), T(-1.2 + sw, 9.2)], GOLD_L, 0.7)

    # pelvis block
    cv.blob([T(-10.4, -2.6), T(-1.0, -4.4), T(9.4, -2.8), T(10.6, 2.2), T(3.0, 4.6), T(-7.0, 4.2), T(-11.4, 1.0)], ICE_D, OUT, 1.4)
    cv.blob([T(-8.4, -1.4), T(0.4, -2.8), T(8.0, -1.4), T(7.2, 1.2), T(-0.6, 2.0), T(-8.0, 1.0)], ICE, None)
    # fur pelt between legs / around hips
    for x, y, sz, a in [(-10.2, 2.4, 3.8, 155), (-8.2, 4.6, 4.2, 135), (-5.6, 5.4, 3.6, 115),
                        (8.8, 3.2, 3.6, 35), (6.4, 5.0, 3.4, 55)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], sz, a + lean, FUR, OUT, 1.0, FUR_D)

    # massive cuirass
    torso = [T(-13.6, -16.4), T(-8.0, -21.6), T(2.0, -23.0), T(11.0, -20.4), T(15.0, -13.6), T(14.2, -4.4),
             T(10.0, 1.0), T(0.4, 2.6), T(-9.6, 1.0), T(-14.4, -5.6), T(-15.2, -11.6)]
    cv.blob(torso, ICE, OUT, 1.55)
    # lower torso shadow
    cv.blob([T(-12.6, -6.0), T(-2.0, -3.6), T(11.0, -5.6), T(9.4, 0.2), T(0.2, 1.6), T(-9.6, 0.2)], ICE_D, None)
    # upper-left highlight
    cv.blob([T(-12.4, -15.0), T(-7.0, -20.0), T(-0.6, -21.4), T(-2.2, -17.4), T(-8.2, -14.6), T(-12.4, -11.0)], ICE_L, None)
    cv.blob([T(4.0, -21.6), T(10.6, -19.4), T(13.4, -14.0), T(10.0, -14.0), T(6.4, -18.0), T(2.0, -19.8)], ICE_L, None)
    # chest armour groove / eagle-wing plate seams
    cv.line([T(-2.6, -21.6), T(-2.0, -13.0), T(-3.4, -5.4)], GOLD_D, 2.0)
    cv.line([T(-2.2, -21.2), T(-1.6, -13.0), T(-3.0, -5.6)], GOLD, 1.25)
    cv.line([T(-12.6, -11.8), T(-6.4, -13.4), T(-3.2, -11.4)], OUT, 1.25)
    cv.line([T(-12.6, -11.8), T(-6.4, -13.4), T(-3.2, -11.4)], GOLD, 0.8)
    cv.line([T(8.2, -14.8), T(4.4, -13.4), T(2.0, -11.4)], OUT, 1.25)
    cv.line([T(8.2, -14.8), T(4.4, -13.4), T(2.0, -11.4)], GOLD, 0.8)

    # gorget
    coll = [T(-10.4, -19.2), T(-2.0, -24.6), T(8.6, -21.4), T(9.8, -17.0), T(0.0, -20.4), T(-9.6, -15.8)]
    cv.poly(coll, GOLD, OUT, 1.3)
    cv.line([T(-8.8, -18.2), T(-1.6, -22.8), T(7.4, -20.0)], GOLD_L, 0.9)

    # chest emblem: round wolf medallion
    m = T(5.4, -9.0)
    cv.circle(m[0], m[1], 4.2, GOLD, OUT, 1.25)
    cv.circle(m[0], m[1], 3.1, NAVY, OUT, 0.85)
    # little wolf skull
    wpts = [(-1.9, 0.9), (-1.4, -1.6), (-0.5, -0.4), (0.4, -1.8), (1.5, -0.8), (0.9, 0.8), (0.0, 1.7)]
    cv.poly(tf(wpts, m[0], m[1], lean), FUR_L, OUT, 0.7)
    cv.circle(m[0] - 0.5, m[1] - 0.2, 0.35, CYAN_L, None)
    cv.circle(m[0] + 0.6, m[1] - 0.2, 0.35, CYAN_L, None)
    cv.poly(tf([(-0.4, 0.6), (0.0, 1.3), (0.4, 0.6)], m[0], m[1], lean), OUT, None)

    # belt
    belt = [T(-12.0, -3.2), T(-1.0, -4.4), T(11.6, -3.0), T(11.4, 1.8), T(0.2, 3.0), T(-12.2, 1.6)]
    cv.poly(belt, GOLD_D, OUT, 1.3)
    cv.poly([T(-11.0, -2.5), T(-1.0, -3.6), T(10.6, -2.3), T(10.4, 0.5), T(0.2, 1.6), T(-11.2, 0.4)], GOLD, None)
    cv.line([T(-9.6, -1.9), T(-2.4, -2.6)], GOLD_L, 0.8)
    # belt buckle medallion
    b = T(1.8, 0.0)
    cv.circle(b[0], b[1], 4.0, GOLD_L, OUT, 1.25)
    cv.circle(b[0], b[1], 2.7, NAVY, OUT, 0.8)
    cv.poly(tf([(-1.4, 1.0), (-0.5, -1.5), (0.3, -0.2), (1.4, -1.5), (1.4, 1.0), (0.0, 1.8)], b[0], b[1], lean), CYAN_L, None)
    # side rune plates
    for x, y in [(-8.2, -0.4), (8.0, -0.4)]:
        q = T(x, y)
        cv.ellipse(q[0], q[1], 1.6, 2.0, GOLD_L, OUT, 0.7, deg=lean)
        cv.line([T(x - 0.6, y + 0.6), T(x + 0.6, y - 0.6)], GOLD_DD, 0.55)


def term_fur_mantle(cv, pelvis, lean, sway=0.0, sway2=0.0):
    """Huge grey wolf-pelt mantle across the shoulders and down the back."""
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # back trailing locks (behind left shoulder)
    locks = [((-13.0, -18.0), (-21.0 + sway, -14.0), 5.2), ((-14.0, -13.0), (-23.0 + sway * 1.6, -7.0), 5.4),
             ((-13.6, -8.0), (-21.0 + sway * 2.0, -0.6), 4.8), ((-11.0, -4.0), (-16.0 + sway * 2.2, 3.0), 3.8)]
    for a, b, r in locks:
        pa, pb_ = T(*a), T(*b)
        cv.capsule(pa, pb_, r, r * 0.5, FUR, OUT, 1.3)
        cv.line([lerp_pt(pa, pb_, 0.2), lerp_pt(pa, pb_, 0.82)], FUR_L, 1.25)
        cv.line([lerp_pt(pa, pb_, 0.55), lerp_pt(pa, pb_, 0.92)], FUR_D, 0.8)
    # top shoulder fur roll
    roll = [T(-17.4, -15.6), T(-13.0, -22.0), T(-4.0, -25.2), T(6.0, -24.6), T(14.0, -21.4), T(17.8, -15.4),
            T(13.0, -13.6), T(4.0, -15.6), T(-5.0, -16.0), T(-13.0, -13.4)]
    cv.blob(roll, FUR, OUT, 1.55)
    cv.blob([T(-14.0, -16.4), T(-10.0, -21.2), T(-2.0, -23.6), T(4.4, -22.8), T(1.0, -19.0), T(-6.0, -18.0), T(-12.0, -14.6)], FUR_L, None)
    cv.blob([T(4.4, -23.8), T(11.4, -21.8), T(15.0, -17.0), T(10.0, -17.4), T(4.6, -19.6)], FUR_M if False else FUR_L, None)
    # dark fur strokes / tufts along top
    for x, y, sz, a in [(-15.6, -16.2, 4.6, 188), (-12.0, -21.6, 4.8, 228), (-6.2, -24.2, 4.8, 258),
                        (0.6, -24.2, 4.6, 282), (7.4, -23.4, 4.4, 305), (13.4, -20.0, 4.2, 330)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], sz, a + lean, FUR, OUT, 1.05, FUR_D)
    # dark stripes
    cv.line([T(-9.0, -21.0), T(-7.0, -17.8), T(-8.0, -15.6)], FUR_D, 1.0)
    cv.line([T(-1.0, -23.0), T(0.4, -19.6), T(-0.4, -16.6)], FUR_D, 1.0)
    cv.line([T(8.0, -22.4), T(8.4, -19.2), T(7.0, -16.4)], FUR_D, 1.0)
    # white tips
    cv.line([T(-11.6, -22.8), T(-8.2, -23.8)], FUR_LL, 0.85)
    cv.line([T(-1.0, -24.0), T(3.0, -23.8)], FUR_LL, 0.85)
    cv.line([T(8.0, -22.8), T(11.4, -21.6)], FUR_LL, 0.8)

    # small wolf head pelt clasp on the back/left shoulder
    hx, hy = T(-16.8, -18.8)
    sw = sway2
    # ears
    cv.poly(tf([(-3.8, -3.8), (-4.8 + sw * 0.5, -9.0), (-0.6, -5.2)], hx, hy, -12 + lean), FUR, OUT, 1.1)
    cv.poly(tf([(-0.4, -5.4), (2.0 + sw * 0.6, -10.2), (4.2, -4.8)], hx, hy, -12 + lean), FUR_L, OUT, 1.1)
    cv.poly(tf([(-3.2, -4.4), (-4.0, -7.4), (-1.6, -5.2)], hx, hy, -12 + lean), FUR_D, None)
    cv.poly(tf([(0.6, -5.4), (2.0, -8.6), (3.2, -4.8)], hx, hy, -12 + lean), FUR_D, None)
    # head
    skull = tf([(-5.0, -2.6), (-1.6, -5.0), (2.6, -4.2), (6.2, -1.4), (7.6, 0.8), (4.8, 2.6), (0.4, 3.4), (-4.2, 2.0), (-6.0, -0.4)], hx, hy, -12 + lean)
    cv.blob(skull, FUR, OUT, 1.25)
    cv.blob(tf([(1.0, 0.2), (5.0, -0.8), (7.4, 0.8), (4.4, 2.2), (0.8, 2.6)], hx, hy, -12 + lean), FUR_L, None)
    cv.blob(tf([(-3.8, -2.6), (-0.8, -4.0), (1.8, -2.8), (0.4, -1.2), (-3.0, -1.2)], hx, hy, -12 + lean), FUR_LL, None)
    # open mouth + eye
    cv.poly(tf([(1.4, 2.0), (5.8, 1.2), (6.8, 2.4), (4.0, 3.0), (1.4, 3.0)], hx, hy, -12 + lean), MOUTH, OUT, 0.7)
    cv.poly(tf([(4.0, 1.4), (5.0, 1.2), (4.8, 2.6), (4.1, 2.6)], hx, hy, -12 + lean), WHITE, None)
    cv.poly(tf([(3.0, 2.8), (3.6, 2.8), (3.4, 1.7)], hx, hy, -12 + lean), WHITE, None)
    e = tf([(2.4, -1.6)], hx, hy, -12 + lean)[0]
    cv.ellipse(e[0], e[1], 1.15, 0.85, CYAN_L, OUT, 0.55, deg=lean - 12)
    cv.circle(e[0] + 0.2, e[1], 0.42, CYAN, None)
    n = tf([(7.0, -0.2)], hx, hy, -12 + lean)[0]
    cv.ellipse(n[0], n[1], 1.35, 0.95, OUT, OUT, 0.5, deg=lean - 12)
    # gold collar under pelt head
    cv.line([tf([(-4.0, 3.0)], hx, hy, -12 + lean)[0], tf([(0.0, 4.6)], hx, hy, -12 + lean)[0], tf([(4.2, 3.6)], hx, hy, -12 + lean)[0]], GOLD, 1.5)


def term_head(cv, hx, hy, tilt=0.0, eye_glow=1.0, mouth_open=0.0):
    def T(x, y):
        rx, ry = rot(x, y, tilt)
        return (hx + rx, hy + ry)

    # ---- horns ----
    # left/back horn
    cv.capsule(T(-6.4, -5.0), T(-11.2, -8.0), 2.7, 2.4, HORN_D, OUT, 1.25)
    cv.capsule(T(-11.2, -8.0), T(-12.6, -13.4), 2.4, 1.35, HORN, OUT, 1.2)
    cv.capsule(T(-12.6, -13.4), T(-10.4, -17.8), 1.35, 0.55, HORN_L, OUT, 1.05)
    cv.line([T(-8.0, -6.6), T(-11.0, -9.2), T(-11.8, -13.6)], HORN_L, 0.75)
    # right/front horn
    cv.capsule(T(6.2, -5.2), T(11.0, -8.2), 2.8, 2.4, HORN_D, OUT, 1.25)
    cv.capsule(T(11.0, -8.2), T(12.6, -13.2), 2.4, 1.4, HORN, OUT, 1.2)
    cv.capsule(T(12.6, -13.2), T(11.0, -18.0), 1.4, 0.55, HORN_L, OUT, 1.05)
    cv.line([T(7.8, -6.8), T(10.8, -9.4), T(11.8, -13.4)], HORN_L, 0.8)
    # gold horn sockets
    cv.circle(*T(-6.4, -5.0), 2.8, GOLD, OUT, 1.1)
    cv.circle(*T(6.2, -5.2), 2.9, GOLD, OUT, 1.1)
    cv.circle(*T(-6.4, -5.0), 1.2, GOLD_L, None)

    # ---- helmet dome ----
    dome = [(-8.4, -2.6), (-7.8, -7.6), (-3.4, -11.2), (2.4, -11.4), (7.0, -8.4), (8.6, -3.2), (6.6, -3.4),
            (1.0, -4.4), (-4.6, -3.8)]
    cv.blob(tf(dome, hx, hy, tilt), ICE, OUT, 1.45)
    cv.blob(tf([(-6.6, -6.4), (-3.0, -9.6), (1.4, -9.8), (4.4, -8.2), (1.0, -7.0), (-3.6, -6.4)], hx, hy, tilt), ICE_L, None)
    cv.blob(tf([(2.6, -10.2), (6.0, -8.2), (7.6, -4.4), (4.4, -4.6), (2.0, -7.4)], hx, hy, tilt), ICE_D, None)
    # gold brow band
    rim = [(-8.2, -3.2), (-4.0, -4.8), (1.2, -5.0), (6.8, -3.8), (8.6, -1.8), (3.0, -2.8), (-2.6, -2.8), (-7.2, -1.8)]
    cv.poly(tf(rim, hx, hy, tilt), GOLD, OUT, 1.15)
    cv.line([T(-6.2, -3.4), T(-1.6, -4.2), T(3.4, -3.8)], GOLD_L, 0.8)
    # gold crest ridge
    cv.capsule(T(-0.6, -11.2), T(0.2, -5.6), 1.35, 1.1, GOLD, OUT, 0.95)

    # ---- dark visor / face plate ----
    visor = [(-6.2, -3.0), (-1.8, -3.8), (3.6, -3.4), (7.0, -2.2), (7.8, 1.2), (6.0, 4.8), (1.4, 5.6),
             (-4.2, 4.8), (-6.8, 1.4)]
    cv.blob(tf(visor, hx, hy, tilt), NAVY, OUT, 1.3)
    cv.blob(tf([(-4.8, -1.8), (-0.8, -2.4), (2.6, -2.0), (1.6, 0.2), (-2.2, 0.4), (-5.2, 0.0)], hx, hy, tilt), STEEL_DD, None)

    # ---- glowing eye slits ----
    for side, pts in [(-1, [(-4.6, -0.7), (-1.2, -0.3), (-1.4, 1.0), (-4.4, 0.7)]),
                      (1, [(1.2, -0.2), (5.4, -0.9), (5.4, 0.5), (1.6, 1.0)])]:
        poly = tf(pts, hx, hy, tilt)
        if eye_glow > 0:
            c = tf([(sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4)], hx, hy, tilt)[0]
            cv.glow(c[0], c[1], 4.5 * eye_glow, BLUE_GLOW, int(70 * eye_glow))
        cv.poly(poly, CYAN_L, OUT, 0.85)
        core = tf([[ (p[0]*0.6, p[1]*0.55 - 0.1) for p in pts[:2] ] + [ (p[0]*0.6, p[1]*0.55 + 0.1) for p in pts[2:][::-1] ]], hx, hy, tilt) if False else None
        # bright inner streak
        cv.line([tf([(pts[0][0] * 0.65, pts[0][1] * 0.5)], hx, hy, tilt)[0], tf([(pts[1][0] * 0.65, pts[1][1] * 0.5)], hx, hy, tilt)[0]], WHITE, 0.65)

    # ---- snarling muzzle grille ----
    grille = tf([(-1.0, 1.6), (4.6, 1.2), (6.8, 2.4), (6.2, 4.6), (2.2, 5.4), (-0.6, 4.2)], hx, hy, tilt)
    cv.poly(grille, STEEL_D, OUT, 1.05)
    cv.line([T(0.2, 2.2), T(0.4, 4.2)], OUT, 0.85)
    cv.line([T(1.8, 2.0), T(2.0, 4.6)], OUT, 0.85)
    cv.line([T(3.4, 1.8), T(3.6, 4.6)], OUT, 0.85)
    cv.line([T(4.9, 1.8), T(5.0, 4.2)], OUT, 0.85)
    if mouth_open > 0.25:
        cv.poly(tf([(0.0, 4.0), (5.6, 3.8), (6.0, 5.4), (2.0, 6.2), (-0.4, 5.2)], hx, hy, tilt), MOUTH, OUT, 0.95)
        cv.poly(tf([(0.4, 4.2), (2.4, 4.0), (2.2, 4.9), (0.6, 5.0)], hx, hy, tilt), WHITE, None)
        cv.poly(tf([(3.6, 3.9), (5.4, 4.0), (5.2, 4.9), (3.8, 4.8)], hx, hy, tilt), WHITE, None)
    else:
        cv.line([T(0.8, 4.8), T(3.0, 5.0), T(5.4, 4.4)], OUT, 1.0)
    # tusk-like fangs on grille
    for fx, fy, fl in [(0.0, 3.0, 2.0), (6.0, 2.8, 1.7)]:
        p0 = T(fx - 0.65, fy)
        p1 = T(fx + 0.65, fy)
        tip = T(fx + 0.05, fy + fl)
        cv.poly([p0, p1, tip], WHITE, OUT, 0.65)

    # cheek guards
    cv.poly(tf([(-7.8, -2.0), (-5.2, -2.2), (-4.6, 3.4), (-7.0, 2.2)], hx, hy, tilt), GOLD, OUT, 1.05)
    cv.poly(tf([(-7.0, -1.2), (-5.8, -1.2), (-5.4, 2.2), (-6.6, 1.6)], hx, hy, tilt), GOLD_L, None)
    cv.poly(tf([(6.6, -1.8), (8.2, -1.2), (7.6, 2.8), (6.2, 3.8), (5.8, 2.4)], hx, hy, tilt), ICE_D, OUT, 1.05)
    cv.poly(tf([(6.8, -0.8), (7.6, -0.6), (7.2, 2.0), (6.6, 2.6)], hx, hy, tilt), ICE, None)
    # rivets on forehead plate
    for rx, ry in [(-4.6, -6.2), (4.6, -6.0)]:
        q = T(rx, ry)
        cv.circle(q[0], q[1], 0.7, GOLD_L, OUT, 0.5)

    # ---- braided beard hanging from the grille ----
    b0, b1, b2 = T(2.6, 5.8), T(2.8, 10.2), T(2.4, 13.8)
    cv.capsule(b0, b1, 2.25, 1.85, T_HAIR, OUT, 1.15)
    cv.capsule(b1, b2, 1.8, 1.05, T_HAIR, OUT, 1.1)
    cv.line([T(2.0, 7.0), T(2.2, 10.4)], T_HAIR_L, 0.8)
    cv.line([T(2.2, 11.0), T(2.0, 13.2)], T_HAIR_L, 0.65)
    for cxy in [(2.8, 9.0), (2.6, 12.2)]:
        cc = T(*cxy)
        cv.capsule(polar(cc, tilt + 90, 2.0), polar(cc, tilt - 90, 2.0), 0.72, 0.72, GOLD, OUT, 0.7)
    # moustache tufts either side of grille
    cv.poly(tf([(-3.2, 3.6), (-0.8, 4.8), (-2.2, 6.6), (-4.8, 5.8), (-5.2, 4.6)], hx, hy, tilt), T_HAIR, OUT, 0.95)
    cv.poly(tf([(5.6, 3.2), (7.8, 3.4), (8.2, 5.6), (6.4, 6.6), (5.2, 5.0)], hx, hy, tilt), T_HAIR_L, OUT, 0.95)


def draw_terminator(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (0.0, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (0.0, 0.0, 0.0))
    hand = pose.get("hand", (55.8, 48.2))
    hammer_ang = pose.get("hammer_ang", -66.0)
    shield = pose.get("shield", (25.8, 54.5))
    shield_deg = pose.get("shield_deg", -4.0)
    tab_sway = pose.get("tab_sway", 0.0)
    fur_sway = pose.get("fur_sway", 0.0)
    fur_sway2 = pose.get("fur_sway2", 0.0)
    eye_glow = pose.get("eye_glow", 1.0)
    mouth_open = pose.get("mouth_open", 0.0)
    hammer_glow = pose.get("hammer_glow", 0.7)
    show_hammer = pose.get("show_hammer", True)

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

    # ---- behind effects ----
    if pose.get("slash"):
        for sl in pose["slash"]:
            slash_arc(cv, sl["cx"], sl["cy"], sl["rx"], sl["ry"], sl["a0"], sl["a1"],
                      width=sl.get("w", 4.8), deg=sl.get("deg", 0.0), color=sl.get("color", CYAN_L), core=sl.get("core", WHITE))
    if pose.get("back_glow"):
        g = pose["back_glow"]
        cv.glow(g[0], g[1], g[2], BLUE_GLOW, 65)

    pelvis = (41.0 + bx, 60.0 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # far leg then near leg (behind torso)
    term_leg(cv, T(-5.6, 0.2), (34.2 + far_dx + bx * 0.5, ANKLE_Y - far_lift), far_pitch, near=False)
    term_leg(cv, T(5.0, 0.0), (46.4 + near_dx + bx * 0.5, ANKLE_Y - near_lift), near_pitch, near=True)

    # torso
    term_torso(cv, pelvis, lean, tab_sway)

    # fur mantle (after torso, before head & pauldrons)
    term_fur_mantle(cv, pelvis, lean, fur_sway, fur_sway2)

    # head
    hc = T(2.0, -30.8)
    hc = (hc[0] + pose.get("head_dx", 0.0), hc[1] + head_nod)
    term_head(cv, hc[0], hc[1], tilt=head_tilt + lean * 0.4, eye_glow=eye_glow, mouth_open=mouth_open)

    # ---------------- shield arm (left side of image) ----------------
    sh_sc = (shield[0] + bx, shield[1] + bob)
    left_sh = T(-12.2, -16.6)
    grip_pt = (sh_sc[0] + 2.2, sh_sc[1] + 1.0)
    term_arm(cv, left_sh, grip_pt, near=True, bend=pose.get("shield_bend", -1), l1=10.6, l2=10.4, fist=False)
    # big pauldron (left)
    pauldron(cv, left_sh[0] - 0.6, left_sh[1] - 1.4, 8.2, 7.4, deg=lean + pose.get("pauldron_l_deg", 12.0),
             base=ICE, light=ICE_L, dark=ICE_D, spike=True)
    # giant wolf shield
    draw_round_shield(cv, sh_sc[0], sh_sc[1], 11.6, deg=shield_deg, base=ICE_D, rim=GOLD, wolf=True)
    # shield boss / gold reinforcement ring
    cv.circle(sh_sc[0], sh_sc[1], 1.8, GOLD_L, OUT, 0.8)
    # hand hidden behind shield: small glove peeking left edge
    cv.circle(sh_sc[0] - 9.6, sh_sc[1] + 2.0, 2.0, ICE_D, OUT, 0.9)

    # ---------------- hammer arm (right side) ----------------
    hd_ = (hand[0] + bx, hand[1] + bob)
    if show_hammer:
        draw_hammer(cv, hd_, hammer_ang, length=20.0, scale=1.12, glow=hammer_glow)
    right_sh = T(12.8, -16.8)
    term_arm(cv, right_sh, hd_, near=True, bend=pose.get("hammer_bend", 1), l1=11.2, l2=11.2, fist=True)
    # big right pauldron on top
    pauldron(cv, right_sh[0] + 0.4, right_sh[1] - 1.2, 8.6, 7.8, deg=lean + pose.get("pauldron_r_deg", -10.0),
             base=ICE, light=ICE_L, dark=ICE_D, spike=True)
    # extra gold trim strip below pauldron
    cv.circle(right_sh[0] + 2.6, right_sh[1] - 7.2, 1.0, GOLD_L, OUT, 0.6)
    cv.circle(right_sh[0] - 6.0, right_sh[1] + 4.4, 0.95, GOLD_L, OUT, 0.6)

    # ---- dropped hammer ----
    if pose.get("dropped_hammer"):
        dh = pose["dropped_hammer"]
        cv.reset_transform()
        draw_hammer(cv, dh["hand"], dh["ang"], length=dh.get("len", 18.0), scale=1.0, glow=0.2)

    # ---- screen fx ----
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
            elif kind == "impact":
                _, x, y, r = fx
                cv.glow(x, y, r * 2.0, BLUE_GLOW, 100)
                # starburst
                for k in range(12):
                    a = k * 30 + 12
                    r1 = r * (1.0 if k % 2 == 0 else 0.5)
                    p0 = polar((x, y), a - 7, r * 0.2)
                    p1 = polar((x, y), a, r1)
                    p2 = polar((x, y), a + 7, r * 0.2)
                    cv.poly([p0, p1, p2], CYAN_L, OUT, 0.75)
                cv.circle(x, y, r * 0.42, WHITE, OUT, 0.9)
                cv.circle(x, y, r * 0.24, CYAN_L, None)
                # ground cracks
                for a, ln in [(-155, 8), (-120, 6), (-60, 7), (-25, 9), (20, 6), (160, 6)]:
                    p0 = polar((x, y + 2), a, r * 0.55)
                    p1 = polar((x, y + 2), a, r * 0.55 + ln)
                    cv.polyline_outlined([p0, p1], CYAN, 1.4, OUT, 0.75)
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
    bob = [0.0, -0.5, -1.0, -0.4]
    for i in range(4):
        poses.append(dict(
            bob=bob[i], lean=[0.0, -0.8, -1.4, -0.5][i],
            near=(0.0, 0.0, 0.0), far=(0.0, 0.0, 0.0),
            hand=(55.8, 48.2 + [0, -0.5, -1.0, -0.3][i]), hammer_ang=-66.0 + [0, 1.0, 2.0, 0.7][i],
            shield=(25.8 + [0, 0.25, 0.5, 0.2][i], 54.5 + [0, -0.2, -0.4, -0.15][i]), shield_deg=-4.0 + [0, -0.8, -1.6, -0.5][i],
            tab_sway=[0.0, 0.4, 0.8, 0.25][i], fur_sway=[0.0, 0.4, 0.8, 0.25][i], fur_sway2=[0.0, 0.3, 0.6, 0.2][i],
            head_tilt=[0.0, -1.0, -1.8, -0.6][i], head_nod=[0.0, 0.25, 0.0, 0.25][i],
            eye_glow=[1.0, 1.15, 1.3, 1.05][i], mouth_open=0.0, hammer_glow=[0.7, 0.8, 0.9, 0.75][i],
        ))
    return poses


def walk_poses():
    near_dx = [5.6, 3.0, -0.8, -5.6, -3.0, 2.2]
    near_lift = [0.0, 0.0, 0.0, 0.0, 3.0, 2.6]
    near_pitch = [0.0, 0.0, 0.0, 0.0, -10.0, -12.0]
    far_dx = [-5.6, -3.0, 2.2, 5.6, 3.0, -0.8]
    far_lift = [0.0, 2.8, 3.2, 0.0, 0.0, 0.0]
    far_pitch = [0.0, -10.0, -12.0, 0.0, 0.0, 0.0]
    bob = [0.3, 1.5, -0.8, 0.3, 1.5, -0.8]
    lean = [3.0, 4.6, 2.0, 3.0, 4.6, 2.0]
    bx = [0.8, 0.5, -0.3, -0.8, -0.5, 0.3]
    sw = [-1.0, -0.5, 0.5, 1.0, 0.5, -0.5]  # hammer arm swing (forward positive)
    poses = []
    for i in range(6):
        s = sw[i]
        poses.append(dict(
            bx=bx[i], bob=bob[i], lean=lean[i],
            near=(near_dx[i], near_lift[i], near_pitch[i]),
            far=(far_dx[i], far_lift[i], far_pitch[i]),
            hand=(55.6 - 0.9 * s, 48.2 + 1.4 * s - 0.4 * bob[i]), hammer_ang=-66.0 + 6.0 * s + [0, 2.5, -3.0, 0, 2.5, -3.0][i],
            shield=(25.6 + 1.1 * s, 54.5 + 0.4 * bob[i]), shield_deg=-4.0 + 3.5 * s,
            tab_sway=[-1.4, -0.9, 0.0, 1.4, 0.9, 0.0][i], fur_sway=[-1.4, -0.8, -0.1, 1.4, 0.8, 0.1][i],
            fur_sway2=[-1.0, -0.6, 0.0, 1.0, 0.6, 0.0][i],
            head_tilt=[-1.6, -0.8, -2.4, -1.6, -8, -2.4][i] if False else [-1.6, -0.8, -2.4, -1.6, -0.8, -2.4][i],
            head_nod=[0.2, 0.7, 0.0, 0.2, 0.7, 0.0][i],
            eye_glow=1.1, hammer_glow=0.75,
        ))
    return poses


def attack_poses():
    poses = []
    # f0: wind up behind the head, shield braced, knees load
    poses.append(dict(
        bx=-1.8, bob=1.3, lean=-8.0,
        near=(-2.6, 0.0, 0.0), far=(-4.4, 0.0, 6.0),
        hand=(46.4, 34.8), hammer_ang=-124.0,
        shield=(23.2, 54.5), shield_deg=-11.0,
        tab_sway=-1.8, fur_sway=-1.6, fur_sway2=-1.0,
        head_tilt=4.0, head_nod=-0.4, eye_glow=1.3, mouth_open=0.4, hammer_glow=1.1,
        slash=[dict(cx=44.0, cy=43.0, rx=27.0, ry=28.0, a0=-165, a1=-130, w=2.8, color=CYAN, core=CYAN_L)],
    ))
    # f1: hammer overhead, body rises and drives forward, shield forward
    poses.append(dict(
        bx=1.2, bob=-1.2, lean=7.0,
        near=(4.2, 0.0, -5.0), far=(-4.0, 0.8, 10.0),
        hand=(54.6, 31.8), hammer_ang=-58.0,
        shield=(27.6, 53.0), shield_deg=-9.0,
        tab_sway=2.0, fur_sway=1.8, fur_sway2=1.0,
        head_tilt=-4.0, head_nod=0.4, eye_glow=1.35, mouth_open=0.8, hammer_glow=1.2,
        slash=[dict(cx=46.0, cy=42.0, rx=26.5, ry=29.0, a0=-122, a1=-48, w=4.4, color=CYAN_L, core=WHITE)],
    ))
    # f2: thunder hammer slams the ground, impact burst
    poses.append(dict(
        bx=2.4, bob=1.4, lean=15.0,
        near=(5.2, 0.0, 0.0), far=(-4.6, 0.6, 12.0),
        hand=(49.8, 50.6), hammer_ang=40.0,
        shield=(29.0, 54.0), shield_deg=-6.0,
        tab_sway=2.6, fur_sway=2.2, fur_sway2=1.4,
        head_tilt=-6.0, head_nod=1.0, eye_glow=1.4, mouth_open=0.9, hammer_glow=1.3,
        slash=[dict(cx=46.0, cy=45.0, rx=25.0, ry=28.0, a0=-86, a1=40, w=5.2, color=CYAN_L, core=WHITE)],
        screen_fx=[("impact", 67.2, 71.2, 8.0), ("spark", 58.0, 75.0, 1.9, CYAN_L, 20),
                   ("spark", 72.6, 62.8, 1.8, CYAN_L, 15), ("spark", 53.0, 68.4, 1.6, CYAN, 30)],
    ))
    # f3: follow-through, dragging hammer back up
    poses.append(dict(
        bx=0.8, bob=0.8, lean=6.0,
        near=(2.4, 0.0, 0.0), far=(-2.6, 0.0, 3.0),
        hand=(51.0, 48.8), hammer_ang=-38.0,
        shield=(27.2, 54.6), shield_deg=-6.0,
        tab_sway=1.0, fur_sway=1.0, fur_sway2=0.6,
        head_tilt=-2.0, head_nod=0.4, eye_glow=1.2, mouth_open=0.2, hammer_glow=0.9,
        slash=[dict(cx=46.0, cy=46.0, rx=24.0, ry=26.0, a0=-5, a1=42, w=2.4, color=CYAN, core=CYAN_L)],
    ))
    return poses


def death_poses():
    poses = []
    # f0: hit, shield and hammer jolted, head snaps back
    poses.append(dict(
        bx=-1.8, bob=0.5, lean=-11.0,
        near=(0.4, 1.0, 0.0), far=(-3.2, 0.0, 0.0),
        hand=(58.0, 43.0), hammer_ang=-48.0,
        shield=(23.2, 52.0), shield_deg=8.0,
        tab_sway=-2.0, fur_sway=-1.6, fur_sway2=-1.0,
        head_tilt=12.0, head_nod=-0.5, eye_glow=1.0, mouth_open=0.8,
        screen_fx=[("hit", 55.0, 40.0, 5.6), ("spark", 66.0, 33.0, 2.0, FIRE_L, 15), ("spark", 68.0, 50.0, 1.8, CYAN_L, 25)],
    ))
    # f1: drops to a knee, shield hits the dirt, hammer sags
    poses.append(dict(
        bx=-2.2, bob=6.8, lean=-16.0,
        near=(-1.0, 0.0, 0.0), far=(-6.0, 0.0, 0.0),
        hand=(50.0, 52.6), hammer_ang=22.0,
        shield=(21.8, 61.2), shield_deg=-14.0,
        tab_sway=-1.6, fur_sway=-1.0, fur_sway2=-0.6,
        head_tilt=13.0, head_nod=1.2, eye_glow=0.8, mouth_open=0.5,
        screen_fx=[("hit", 46.0, 43.0, 3.0), ("puff", 16.0, 74.0, 2.6, STEEL_L), ("puff", 12.0, 72.0, 1.8, FUR_L)],
    ))
    # f2: topples backwards
    poses.append(dict(
        gt=(40.0, 58.0, -34.0, 38.8, 66.8), autofit=True,
        bx=-1.4, bob=3.0, lean=-14.0,
        near=(4.6, 4.0, -14.0), far=(-5.4, 2.4, -16.0),
        hand=(54.0, 45.0), hammer_ang=-8.0,
        shield=(22.6, 54.6), shield_deg=10.0,
        tab_sway=-2.0, fur_sway=-2.0, fur_sway2=-1.2,
        head_tilt=14.0, head_nod=0.4, eye_glow=0.65, mouth_open=0.6,
    ))
    # f3: hits the ground, shield and hammer across the body
    poses.append(dict(
        gt=(40.0, 58.0, -84.0, 39.6, 60.0), autofit=True,
        bx=-1.0, bob=0.0, lean=-4.0,
        near=(5.6, 2.8, -12.0), far=(-2.0, 0.0, -8.0),
        hand=(34.4, 51.6), hammer_ang=78.0,
        shield=(26.0, 52.0), shield_deg=72.0,
        tab_sway=-1.4, fur_sway=-2.4, fur_sway2=-1.6,
        head_tilt=19.0, head_nod=0.0, eye_glow=0.45, mouth_open=0.4,
        screen_fx=[("spark", 11.0, 36.0, 1.7, CYAN_L, 15)],
    ))
    # f4: settled, spirit wisps rising from the armour
    poses.append(dict(
        gt=(40.0, 58.0, -88.0, 39.6, 60.4), autofit=True,
        bx=-1.0, bob=0.4, lean=-2.0,
        near=(4.4, 1.0, -7.0), far=(-2.0, 0.0, -5.0),
        hand=(35.4, 52.8), hammer_ang=83.0,
        shield=(26.4, 52.8), shield_deg=78.0,
        tab_sway=-0.4, fur_sway=-3.0, fur_sway2=-2.0,
        head_tilt=23.0, head_nod=0.3, eye_glow=0.25, mouth_open=0.2,
        screen_fx=[
            ("wisp", [(40, 36), (38, 30), (42, 24), (39, 18), (45, 12)], CYAN, 1.9, 175),
            ("wisp", [(48, 39), (50, 33), (47, 27), (51, 21)], CYAN_L, 1.3, 150),
            ("spark", 37.0, 15.0, 1.9, CYAN_L, 20),
            ("spark", 50.0, 20.0, 1.5, CYAN, 15),
            ("spark", 53.0, 50.0, 1.5, CYAN_L, 25),
        ],
    ))
    return poses


def render_strip(poses):
    strip = Image.new("RGBA", (W * 2 * len(poses), H * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(W, H)
        draw_terminator(cv, p)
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
    sheet.save("_debug_terminator.png")
    print("saved", sheet.size)
