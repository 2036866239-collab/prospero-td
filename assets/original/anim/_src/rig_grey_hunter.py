"""Grey Hunter (grey_hunter) - ranged Space Wolf with bolter. 64x64 art grid -> 128 cell."""
from __future__ import annotations

import math
from puppet import *

FIT_SCALE = 0.92

W = H = 64
GY = 63.0
ANKLE_Y = 60.1
GUN_SC = 0.90

HUN = "#a85f2b"
HUN_L = "#df9647"
HUN_D = "#6b3816"
HUN_DD = "#47240d"


def shade_cols(near: bool):
    if near:
        return dict(armor=ICE, armor_l=ICE_L, armor_d=ICE_D, armor_dd=ICE_DD,
                    boot=ICE_D, boot_l=ICE, boot_d=NAVY, trim=GOLD, trim_l=GOLD_L, trim_d=GOLD_D,
                    glove=ICE_D, glove_l=ICE, glove_d=NAVY)
    return dict(armor=ICE_D, armor_l=ICE, armor_d=ICE_DD, armor_dd=NAVY,
                boot=NAVY_L, boot_l=ICE_D, boot_d=NAVY, trim=GOLD_D, trim_l=GOLD, trim_d=GOLD_DD,
                glove=NAVY_L, glove_l=ICE_D, glove_d=NAVY)


def draw_boot(cv, ankle, pitch, near):
    c = shade_cols(near)
    pts = [(-2.8, -2.9), (2.1, -3.1), (2.9, -1.4), (4.7, -0.6), (6.2, 0.5), (6.4, 2.1),
           (5.3, 2.8), (-2.8, 2.8), (-3.5, 1.5), (-3.3, -1.2)]
    cv.poly(tf(pts, ankle[0], ankle[1], pitch), c["boot"], OUT, 1.25)
    cv.poly(tf([(-2.2, -2.2), (1.6, -2.3), (2.2, -1.0), (0.6, 0.0), (-2.4, -0.2)], ankle[0], ankle[1], pitch), c["boot_l"], None)
    cv.poly(tf([(-3.1, 1.8), (5.9, 1.8), (5.2, 2.6), (-2.7, 2.6)], ankle[0], ankle[1], pitch), c["boot_d"], None)
    cv.poly(tf([(3.5, -0.7), (6.1, 0.4), (6.3, 1.9), (4.0, 2.0)], ankle[0], ankle[1], pitch), c["trim"], OUT, 0.95)
    cv.line(tf([(4.1, 0.2), (5.4, 0.8)], ankle[0], ankle[1], pitch), c["trim_l"], 0.55)
    cuff = tf([(-2.0, -3.1)], ankle[0], ankle[1], pitch)[0]
    cv.ellipse(cuff[0], cuff[1], 3.4, 1.8, FUR if near else FUR_D, OUT, 0.95, deg=pitch)
    cv.ellipse(cuff[0] - 0.3, cuff[1] - 0.4, 2.0, 0.9, FUR_L if near else FUR, None, deg=pitch)


def draw_leg(cv, hip, ankle, pitch, near, knee_bend=-1):
    c = shade_cols(near)
    knee, ank = ik(hip, ankle, 8.2, 8.5, knee_bend)
    cv.capsule(hip, knee, 3.55, 3.0, c["armor"], OUT, 1.3)
    cv.line([lerp_pt(hip, knee, 0.2), lerp_pt(hip, knee, 0.72)], c["armor_l"], 0.95)
    cv.capsule(knee, ank, 2.9, 2.6, c["armor_d"], OUT, 1.25)
    cv.capsule(lerp_pt(knee, ank, 0.28), lerp_pt(knee, ank, 0.72), 1.4, 1.3, c["armor"], None)
    cv.ellipse(knee[0], knee[1], 3.35, 3.0, c["trim"], OUT, 1.1, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.15, knee[1] - 0.1, 2.25, 2.0, c["armor"], OUT, 0.8, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.6, knee[1] - 0.7, 1.05, 0.75, c["armor_l"], None)
    draw_boot(cv, ank, pitch, near)
    return knee, ank


def draw_arm(cv, sh, hand, near, bend=1, l1=6.2, l2=6.2):
    c = shade_cols(near)
    el, hd = ik(sh, hand, l1, l2, bend)
    cv.capsule(sh, el, 3.25, 2.8, c["armor"], OUT, 1.25)
    cv.line([lerp_pt(sh, el, 0.25), lerp_pt(sh, el, 0.8)], c["armor_l"], 0.9)
    cv.capsule(el, hd, 2.85, 3.0, c["armor"], OUT, 1.25)
    cv.line([lerp_pt(el, hd, 0.25), lerp_pt(el, hd, 0.7)], c["armor_l"], 0.85)
    w1 = lerp_pt(el, hd, 0.58)
    w2 = lerp_pt(el, hd, 0.96)
    cv.capsule(w1, w2, 3.1, 2.95, c["trim"], OUT, 1.05)
    cv.line([lerp_pt(w1, w2, 0.25), lerp_pt(w1, w2, 0.65)], c["trim_l"], 0.8)
    cv.circle(el[0], el[1], 2.7, c["trim"] if near else c["armor_d"], OUT, 1.0)
    cv.circle(el[0] - 0.1, el[1] - 0.1, 1.55, c["armor"], OUT, 0.75)
    return el, hd


def glove(cv, p, near=True, r=2.85):
    c = shade_cols(near)
    cv.circle(p[0], p[1], r, c["glove"], OUT, 1.2)
    cv.ellipse(p[0] - 0.45, p[1] - 0.65, r * 0.52, r * 0.34, c["glove_l"], None, deg=-25)
    for k in (-0.8, 0.15, 1.1):
        cv.line([(p[0] + k, p[1] + 0.5), (p[0] + k + 0.3, p[1] + 1.7)], c["glove_d"], 0.55)


def draw_torso(cv, pelvis, lean, tab_sway=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # tabard
    sw = tab_sway
    tab = [T(-4.2, 1.0), T(4.5, 1.0), T(5.0 + sw * 0.5, 6.8), T(2.6 + sw, 10.2), T(0.2 + sw, 7.6), T(-2.4 + sw, 10.8), T(-4.8 + sw * 0.6, 6.6)]
    cv.poly(tab, ICE_D, OUT, 1.25)
    cv.poly([T(-2.6, 1.8), T(3.2, 1.8), T(3.5 + sw * 0.5, 6.3), T(2.4 + sw, 8.6), T(0.2 + sw, 6.6), T(-2.0 + sw, 9.0), T(-3.0 + sw * 0.5, 5.8)], ICE, None)
    cv.line([T(0.0, 6.1), T(0.2 + sw, 7.4), T(2.0 + sw, 7.4)], GOLD, 1.0)
    cv.line([T(2.0 + sw, 7.4), T(2.2 + sw, 8.4)], GOLD, 0.85)

    # pelvis
    cv.blob([T(-6.0, -2.0), T(0.0, -3.0), T(5.8, -2.0), T(6.6, 2.2), T(2.0, 4.0), T(-4.6, 3.6), T(-7.0, 1.0)], ICE_D, OUT, 1.25)
    cv.blob([T(-4.4, -1.0), T(1.0, -1.8), T(5.0, -0.8), T(4.6, 1.3), T(-0.2, 1.8), T(-4.8, 1.0)], ICE, None)

    # cuirass
    torso = [T(-8.4, -13.6), T(-2.0, -16.0), T(5.8, -14.8), T(10.0, -10.0), T(9.6, -3.0), T(6.4, 0.8),
             T(-1.0, 1.2), T(-6.8, -0.4), T(-9.4, -5.6), T(-10.0, -10.4)]
    cv.blob(torso, ICE, OUT, 1.4)
    cv.blob([T(-7.4, -3.6), T(-1.0, -1.8), T(7.0, -3.4), T(6.6, 0.6), T(-1.0, 1.0), T(-6.8, -0.4)], ICE_D, None)
    cv.blob([T(-7.2, -12.4), T(-2.0, -14.8), T(3.2, -13.8), T(1.2, -11.2), T(-4.2, -9.8), T(-7.6, -8.2)], ICE_L, None)
    # centre breastplate ridge
    cv.line([T(1.6, -13.6), T(2.8, -9.0), T(2.2, -4.2), T(0.4, -2.2)], GOLD_D, 1.6)
    cv.line([T(2.0, -13.2), T(3.1, -9.0), T(2.6, -4.4)], GOLD, 1.0)

    # leather bandolier across chest with brass shells
    a, b = T(-7.6, -13.4), T(5.6, -2.6)
    cv.capsule(a, b, 1.55, 1.55, LEATHER, OUT, 1.05)
    cv.line([lerp_pt(a, b, 0.12), lerp_pt(a, b, 0.85)], LEATHER_L, 0.55)
    for t in (0.24, 0.40, 0.56, 0.72):
        c = lerp_pt(a, b, t)
        cv.capsule(polar(c, lean + 90, 1.35), polar(c, lean - 90, 1.35), 0.85, 0.85, GOLD, OUT, 0.65)
        cv.circle(*polar(c, lean - 90, 1.2), 0.55, GOLD_L, None)

    # gorget
    coll = [T(-6.8, -15.0), T(-0.6, -17.2), T(6.6, -15.2), T(5.8, -12.8), T(-0.6, -14.2), T(-6.0, -12.6)]
    cv.poly(coll, GOLD, OUT, 1.15)
    cv.line([T(-5.2, -14.2), T(-0.6, -15.9), T(5.2, -14.4)], GOLD_L, 0.75)

    # belt
    belt = [T(-7.0, -2.4), T(0.0, -3.0), T(7.2, -2.2), T(7.0, 1.4), T(0.2, 2.2), T(-7.2, 1.2)]
    cv.poly(belt, GOLD_D, OUT, 1.15)
    cv.poly([T(-6.4, -1.9), T(0.0, -2.4), T(6.5, -1.7), T(6.4, 0.4), T(0.0, 1.0), T(-6.6, 0.4)], GOLD, None)
    cv.line([T(-5.4, -1.4), T(-1.0, -1.7)], GOLD_L, 0.7)
    b_ = T(1.8, 0.2)
    cv.circle(b_[0], b_[1], 2.5, GOLD_L, OUT, 1.1)
    cv.circle(b_[0], b_[1], 1.5, NAVY, OUT, 0.7)
    cv.poly(tf([(-0.8, 0.6), (-0.2, -0.8), (0.2, -0.1), (0.8, -0.8), (0.8, 0.6), (0.0, 1.0)], b_[0], b_[1], lean), CYAN_L, None)

    # ammo pouches on belt (left hip)
    for ox, oy, ang in [(-4.8, 2.6, 6), (-2.8, 3.0, 2)]:
        p = T(ox, oy)
        cv.ellipse(p[0], p[1], 1.9, 2.5, LEATHER, OUT, 0.95, deg=ang + lean)
        cv.line([T(ox - 0.9, oy - 0.6), T(ox + 0.9, oy - 0.6)], LEATHER_L, 0.6)
        cv.circle(*T(ox, oy + 0.4), 0.55, GOLD_L, OUT, 0.5)
    # combat knife hanging at hip
    k1 = T(-6.8, 1.0)
    k2 = T(-8.6, 7.4)
    cv.capsule(k1, k2, 1.2, 0.5, STEEL_L, OUT, 0.85)
    cv.line([k1, k2], STEEL_L, 0.55)
    cv.capsule(polar(k1, 70, 1.8), polar(k1, 70, -1.8), 0.7, 0.7, LEATHER, OUT, 0.6)

    # fur fringe under belt
    for x, y, s, ang in [(-6.6, 2.8, 2.8, 150), (-4.6, 4.2, 3.2, 130), (-2.4, 4.8, 2.8, 110)]:
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], s, ang + lean, FUR, OUT, 0.9, FUR_D)


def draw_head(cv, head_c, tilt, open_mouth=0.0):
    hx, hy = head_c
    def Tp(x, y):
        rx, ry = rot(x, y, tilt)
        return (hx + rx, hy + ry)

    # swept-back hair mass
    hair = [(-8.8, -1.6), (-8.4, -6.4), (-5.6, -9.8), (-1.2, -11.2), (3.8, -10.2), (8.0, -7.6), (9.4, -5.2),
            (5.6, -6.0), (2.2, -5.0), (-1.6, -4.4), (-4.8, -1.2), (-5.6, 2.8), (-8.8, 1.8)]
    cv.blob(tf(hair, hx, hy, tilt), HUN, OUT, 1.3)
    # wind-swept top tufts
    cv.poly(tf([(-6.4, -7.6), (-10.8, -8.8), (-7.8, -4.6)], hx, hy, tilt), HUN, OUT, 1.0)
    cv.poly(tf([(-4.6, -9.6), (-6.8, -12.6), (-2.0, -10.8)], hx, hy, tilt), HUN, OUT, 1.0)
    cv.poly(tf([(-5.6, -8.2), (-8.6, -8.7), (-6.6, -5.8)], hx, hy, tilt), HUN_D, None)
    # hair highlights
    cv.poly(tf([(-6.4, -7.6), (-2.2, -10.2), (1.6, -9.6), (-0.6, -8.2), (-4.2, -7.4), (-6.0, -4.4)], hx, hy, tilt), HUN_L, None)
    cv.line([Tp(-2.8, -8.8), Tp(2.2, -8.4), Tp(6.0, -7.0)], HUN_D, 0.8)
    # sideburn
    cv.blob(tf([(-5.8, -2.0), (-3.6, -1.4), (-3.6, 3.6), (-5.8, 4.4), (-6.6, 0.8)], hx, hy, tilt), HUN, OUT, 0.95)

    # face
    face = [(-4.4, -5.2), (0.8, -6.6), (5.4, -5.2), (8.2, -1.6), (8.6, 2.2), (6.0, 4.6),
            (1.0, 5.8), (-4.2, 4.6), (-6.2, 0.4)]
    cv.blob(tf(face, hx, hy, tilt), SKIN, OUT, 1.3)
    cv.blob(tf([(-4.6, 0.4), (-2.2, -0.8), (0.0, 1.4), (-0.4, 4.2), (-3.6, 4.2), (-5.4, 1.6)], hx, hy, tilt), SKIN_D, None)
    cv.blob(tf([(1.0, 0.2), (4.6, -0.6), (7.8, 1.0), (6.6, 3.8), (2.2, 4.4), (0.2, 2.2)], hx, hy, tilt), SKIN_L, None)
    # ear
    e = Tp(-5.6, 0.5)
    cv.ellipse(e[0], e[1], 2.1, 2.5, SKIN, OUT, 1.05, deg=tilt)
    cv.line([Tp(-6.0, -0.4), Tp(-5.3, 1.0), Tp(-6.0, 1.8)], SKIN_D, 0.75)

    # beard (shorter, neat)
    beard = [(0.6, 4.0), (4.8, 4.5), (8.7, 4.0), (9.2, 6.2), (7.8, 9.2), (5.6, 11.6), (3.2, 10.6),
             (1.4, 8.4), (-1.4, 6.4), (-2.4, 4.8)]
    cv.blob(tf(beard, hx, hy, tilt), HUN, OUT, 1.3)
    cv.blob(tf([(2.2, 5.8), (5.2, 5.5), (7.2, 6.6), (5.4, 9.0), (4.0, 9.6), (2.8, 7.8)], hx, hy, tilt), HUN_L, None)
    cv.line([Tp(5.2, 6.8), Tp(4.8, 9.8)], HUN_D, 0.8)
    cv.line([Tp(2.6, 7.8), Tp(3.2, 9.9)], HUN_D, 0.75)
    # single small gold beard ring
    cc = Tp(5.8, 9.2)
    cv.capsule(polar(cc, tilt + 90, 1.6), polar(cc, tilt - 90, 1.6), 0.7, 0.7, GOLD, OUT, 0.7)

    # mouth: determined line, or open gritted teeth when firing
    if open_mouth > 0.25:
        mouth = [(4.0, 3.3), (6.6, 2.9), (8.6, 3.3), (8.4, 5.0), (6.2, 5.7), (4.2, 4.8)]
        cv.poly(tf(mouth, hx, hy, tilt), MOUTH, OUT, 0.95)
        cv.poly(tf([(4.6, 3.5), (8.2, 3.5), (8.0, 4.4), (4.8, 4.4)], hx, hy, tilt), WHITE, None)
        cv.line([Tp(5.8, 3.5), Tp(5.8, 4.4)], OUT, 0.55)
        cv.line([Tp(7.0, 3.5), Tp(7.0, 4.4)], OUT, 0.55)
    else:
        cv.line([Tp(4.4, 3.6), Tp(6.4, 3.5), Tp(8.0, 3.9)], OUT, 0.95)
        cv.line([Tp(5.4, 4.5), Tp(7.2, 4.5)], SKIN_D, 0.6)
    # moustache
    m1 = [(8.8, 2.6), (6.4, 2.6), (3.8, 3.7), (2.4, 5.4), (4.0, 4.8), (6.2, 3.7), (8.8, 3.6)]
    cv.poly(tf(m1, hx, hy, tilt), HUN_L, OUT, 1.0)
    cv.line([Tp(8.0, 2.9), Tp(5.0, 3.3), Tp(3.4, 4.5)], HUN_L, 0.6)

    # nose
    n = Tp(8.0, 0.9)
    cv.ellipse(n[0], n[1], 2.25, 1.9, SKIN_L, OUT, 1.15, deg=tilt + 8)
    cv.ellipse(n[0] - 0.55, n[1] - 0.55, 0.9, 0.55, SKIN_L, None, deg=tilt + 8)

    # eye (squinting, focused) and brow
    eye = Tp(4.5, -1.25)
    cv.ellipse(eye[0], eye[1], 2.0, 1.45, WHITE, OUT, 0.95, deg=tilt - 6)
    cv.circle(eye[0] + 0.6, eye[1] + 0.05, 1.0, INK, None)
    cv.circle(eye[0] + 0.3, eye[1] - 0.35, 0.4, CYAN_L, None)
    cv.poly(tf([(1.8, -4.1), (7.3, -2.9), (7.5, -1.9), (2.2, -2.8)], hx, hy, tilt), HUN_D, OUT, 0.7)
    cv.line([Tp(2.5, -3.8), Tp(6.4, -2.9)], HUN, 0.65)
    # scar across left cheek
    cv.line([Tp(0.6, -2.6), Tp(1.8, 0.4), Tp(2.6, 1.8)], SKIN_DD, 0.7)

    # top hair front tuft
    cv.poly(tf([(6.4, -8.0), (9.6, -6.4), (7.4, -5.2)], hx, hy, tilt), HUN_L, OUT, 0.8)


def draw_grey_hunter(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (1.2, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (-1.4, 0.0, 0.0))
    ghand = pose.get("gun_hand", (37.4, 39.6))
    g_ang = pose.get("gun_ang", -4.0)
    g_sc = pose.get("gun_scale", GUN_SC)
    recoil = pose.get("gun_recoil", 0.0)
    flash = pose.get("gun_flash", 0.0)
    tab_sway = pose.get("tab_sway", 0.0)
    pelt_sway = pose.get("pelt_sway", 0.0)
    pelt_bob = pose.get("pelt_bob", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    open_mouth = pose.get("open_mouth", 0.0)

    fit_s = pose.get("fit_scale", FIT_SCALE)
    fit_ox = pose.get("fit_ox", 0.0)
    fit_oy = pose.get("fit_oy", 0.0)
    cv.set_base_transform(W / 2.0 + fit_ox, H - 1.0 + fit_oy, 0.0, W / 2.0, H - 1.0, fit_s)

    gt = pose.get("gt")
    if gt:
        if len(gt) == 5:
            tx_, ty_, ang_, pvx_, pvy_ = gt
            cv.set_transform(tx_, ty_, ang_, pvx_, pvy_, fit_s)
        else:
            cv.set_transform(*gt)

    if pose.get("back_glow"):
        g = pose["back_glow"]
        cv.glow(g[0], g[1], g[2], g[3] if len(g) > 3 else BLUE_GLOW, 70)

    pelvis = (30.6 + bx, 46.0 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # far leg
    draw_leg(cv, T(-2.2, 0.0), (29.8 + far_dx + bx * 0.4, ANKLE_Y - far_lift), far_pitch, near=False)
    # torso
    draw_torso(cv, pelvis, lean, tab_sway)
    # near leg
    draw_leg(cv, T(2.2, -0.2), (34.4 + near_dx + bx * 0.4, ANKLE_Y - near_lift), near_pitch, near=True)

    # wolf pelt
    pelt_anchor = T(-13.5, -20.3)
    wolf_pelt(cv, pelt_anchor[0], pelt_anchor[1] + pelt_bob, scale=0.93, facing=1, sway=pelt_sway,
              head_bob=pose.get("wolf_head_bob", 0.0))

    # head
    head_c = T(4.8, -22.6)
    head_c = (head_c[0] + pose.get("head_dx", 0.0), head_c[1] + head_nod)
    draw_head(cv, head_c, head_tilt + lean * 0.55, open_mouth)

    # gun geometry
    g0 = (ghand[0] + bx, ghand[1] + bob)
    rdir = vdir(g_ang)
    ghand_eff = (g0[0] - rdir[0] * recoil, g0[1] - rdir[1] * recoil)
    grip_pt = vadd(ghand_eff, rot(0.8 * g_sc, 2.4 * g_sc, g_ang))
    fore_pt = vadd(ghand_eff, rot(13.0 * g_sc, 4.1 * g_sc, g_ang))

    # far arm (support arm) from front of torso to fore-grip, drawn before gun
    far_sh = T(3.0, -10.5)
    draw_arm(cv, far_sh, fore_pt, near=False, bend=pose.get("far_bend", 1), l1=8.8, l2=8.6)

    # gun
    draw_gun(cv, ghand_eff, g_ang, scale=g_sc, recoil=recoil, flash=flash, seed=pose.get("flash_seed", 1))

    # far glove on the fore-grip
    glove(cv, fore_pt, near=False, r=2.55)

    # near arm to trigger grip, then near glove, then pauldron
    near_sh = T(8.2, -10.8)
    draw_arm(cv, near_sh, grip_pt, near=True, bend=pose.get("near_bend", -1))
    glove(cv, grip_pt, near=True, r=2.8)
    pauldron(cv, near_sh[0] + 0.1, near_sh[1] - 0.6, 5.55, 5.05, deg=lean + pose.get("pauldron_deg", -8.0),
             base=ICE, light=ICE_L, dark=ICE_D, spike=True)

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
            elif kind == "shell":
                _, x, y, deg = fx
                pts = [(x - 1.6, y - 0.8), (x + 1.4, y - 1.0), (x + 1.6, y + 0.7), (x - 1.4, y + 0.9)]
                cv.poly(pts, GOLD_L, OUT, 0.55)
                cv.line([(x - 1.2, y), (x + 1.2, y - 0.1)], GOLD, 0.5)
            elif kind == "muzzle_glow":
                _, x, y, r = fx
                cv.glow(x, y, r, FIRE, 90)


# ---------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------
def idle_poses():
    poses = []
    bob = [0.0, -0.5, -1.1, -0.4]
    lift_sh = [0.0, 0.3, 0.75, 0.2]
    for i in range(4):
        poses.append(dict(
            bob=bob[i], lean=[0.0, -1.0, -1.8, -0.6][i],
            near=(1.2, 0.0, 0.0), far=(-1.4, 0.0, 0.0),
            gun_hand=(36.6 + [0, 0.1, 0.25, 0.1][i], 39.6 - 0.8 * lift_sh[i]),
            gun_ang=-4.0 + [0, 0.8, 1.6, 0.5][i],
            tab_sway=[0.0, 0.4, 0.9, 0.3][i], pelt_sway=[0.0, 0.3, 0.6, 0.2][i],
            head_tilt=[0.0, -1.2, -2.2, -0.8][i], head_nod=[0.0, 0.25, 0.0, 0.25][i],
            wolf_head_bob=[0.0, -0.2, -0.45, -0.1][i],
        ))
    return poses


def walk_poses():
    near_dx = [6.6, 3.6, -1.0, -6.6, -3.6, 2.6]
    near_lift = [0.0, 0.0, 0.0, 0.0, 3.7, 3.1]
    near_pitch = [0.0, 0.0, 0.0, 0.0, -12.0, -14.0]
    far_dx = [-6.6, -3.6, 2.6, 6.6, 3.6, -1.0]
    far_lift = [0.0, 3.3, 3.9, 0.0, 0.0, 0.0]
    far_pitch = [0.0, -12.0, -14.0, 0.0, 0.0, 0.0]
    bob = [0.2, 1.15, -1.0, 0.2, 1.15, -1.0]
    lean = [4.2, 5.0, 3.0, 4.2, 5.0, 3.0]
    gun_sway = [-0.9, -0.4, 0.5, 0.9, 0.4, -0.3]  # hand/gun counter-sway
    poses = []
    for i in range(6):
        s = gun_sway[i]
        poses.append(dict(
            bob=bob[i], lean=lean[i],
            near=(near_dx[i], near_lift[i], near_pitch[i]),
            far=(far_dx[i], far_lift[i], far_pitch[i]),
            gun_hand=(36.6 + 0.9 * s, 39.7 - 0.9 * s - 0.25 * bob[i]),
            gun_ang=-4.0 + 1.8 * s + [0, 1.5, -2.0, 0, 1.5, -2.0][i],
            tab_sway=[-1.7, -1.1, 0.0, 1.7, 1.1, 0.0][i],
            pelt_sway=[-1.1, -0.8, -0.2, 1.6, 1.0, 0.2][i],
            head_tilt=[-2.0, -1.0, -2.6, -2.0, -1.0, -2.6][i],
            head_nod=[0.2, 0.55, 0.0, 0.2, 0.55, 0.0][i],
            wolf_head_bob=[0.3, 0.55, 0.0, 0.3, 0.55, 0.0][i],
        ))
    return poses


def attack_poses():
    poses = []
    # f0: shoulder the bolter, lean in, aim
    poses.append(dict(
        bx=-0.4, bob=0.9, lean=5.5,
        near=(2.4, 0.0, 0.0), far=(-2.6, 0.0, 0.0),
        gun_hand=(33.0, 38.4), gun_ang=-8.0, gun_recoil=0.0, gun_flash=0.0, gun_scale=0.86,
        tab_sway=-1.0, pelt_sway=-0.8, head_tilt=-2.5, head_nod=0.5, open_mouth=0.0,
    ))
    # f1: FIRE! muzzle flash, bolt kicks back
    poses.append(dict(
        bx=-0.6, bob=0.8, lean=1.0,
        near=(1.6, 0.0, 0.0), far=(-3.0, 0.0, 0.0),
        gun_hand=(32.2, 36.6), gun_ang=-12.0, gun_recoil=1.6, gun_flash=1.0, gun_scale=0.86, flash_seed=3,
        tab_sway=-1.2, pelt_sway=-0.6, head_tilt=2.5, head_nod=0.2, open_mouth=1.0,
        screen_fx=[("spark", 58.5, 24.0, 2.1, FIRE_L, 15), ("spark", 59.0, 39.5, 1.6, FIRE, 30),
                   ("shell", 43.0, 27.5, 20)],
    ))
    # f2: recoil peak, barrel climbs, smoke and casing
    poses.append(dict(
        bx=-2.0, bob=0.5, lean=-7.0, fit_ox=2.4,
        near=(-0.6, 1.0, 0.0), far=(-3.8, 0.0, 0.0),
        gun_hand=(32.6, 35.0), gun_ang=-25.0, gun_recoil=3.0, gun_flash=0.35, gun_scale=0.86, flash_seed=5,
        tab_sway=-1.4, pelt_sway=-0.8, head_tilt=7.0, head_nod=-0.4, open_mouth=0.7,
        screen_fx=[("puff", 51.0, 16.5, 3.0, FUR_LL), ("puff", 55.0, 12.5, 2.2, FUR_L),
                   ("puff", 46.5, 12.0, 1.8, STEEL_L), ("shell", 49.0, 22.0, 45),
                   ("spark", 59.0, 15.0, 1.5, FIRE_L, 20)],
    ))
    # f3: settle back on target, thin smoke curling from muzzle
    poses.append(dict(
        bx=-0.3, bob=1.1, lean=4.5,
        near=(1.8, 0.0, 0.0), far=(-2.2, 0.0, 0.0),
        gun_hand=(32.8, 38.8), gun_ang=-6.0, gun_recoil=0.4, gun_flash=0.0, gun_scale=0.86,
        tab_sway=-0.8, pelt_sway=-0.5, head_tilt=-2.0, head_nod=0.45, open_mouth=0.0,
        screen_fx=[("puff", 57.0, 26.5, 2.0, STEEL_L), ("puff", 60.0, 22.5, 1.4, FUR_L)],
    ))
    return poses


def death_poses():
    poses = []
    # f0: hit, torso knocked back, gun muzzle kicked skyward
    poses.append(dict(
        bx=-1.0, bob=0.4, lean=-10.5, fit_ox=2.8,
        near=(0.5, 1.2, 0.0), far=(-3.2, 0.0, 0.0),
        gun_hand=(35.4, 33.4), gun_ang=-30.0, gun_recoil=0.0, gun_scale=0.86,
        tab_sway=-1.4, pelt_sway=-0.6, head_tilt=11.0, head_nod=-0.5, open_mouth=0.6,
        screen_fx=[("hit", 48.0, 32.0, 5.0), ("spark", 55.0, 24.0, 1.8, FIRE_L, 15)],
    ))
    # f1: knees buckle, gun arm sags
    poses.append(dict(
        bx=-1.6, bob=5.2, lean=-14.0, fit_ox=3.9,
        near=(-0.2, 0.0, 0.0), far=(-5.2, 0.0, 0.0),
        gun_hand=(34.2, 41.8), gun_ang=32.0, gun_recoil=0.0, gun_scale=0.84,
        tab_sway=-1.2, pelt_sway=0.0, head_tilt=14.0, head_nod=1.6, open_mouth=0.2,
        screen_fx=[("hit", 45.0, 27.0, 2.6), ("spark", 52.0, 21.5, 1.4, FIRE_L, 30)],
    ))
    # f2: toppling backwards
    poses.append(dict(
        gt=(32.0, 48.0, -34.0, 29.4, 47.2), autofit=True,
        bx=-1.2, bob=1.2, lean=-15.0,
        near=(4.4, 4.2, -16.0), far=(-5.4, 2.6, -18.0),
        gun_hand=(34.4, 38.6), gun_ang=12.0, gun_recoil=0.0, gun_scale=0.84,
        tab_sway=-2.4, pelt_sway=-2.0, head_tilt=15.0, head_nod=0.4, open_mouth=0.4,
    ))
    # f3: lands on his back, bolter across chest
    poses.append(dict(
        gt=(32.0, 46.0, -84.0, 29.6, 46.2), autofit=True,
        bx=-1.0, bob=0.0, lean=-4.0,
        near=(5.2, 2.6, -14.0), far=(-2.0, 0.0, -10.0),
        gun_hand=(25.4, 42.2), gun_ang=78.0, gun_recoil=0.0, gun_scale=0.84,
        tab_sway=-1.6, pelt_sway=-2.6, head_tilt=19.0, head_nod=0.0,
        screen_fx=[("spark", 10.0, 27.0, 1.6, CYAN_L, 15)],
    ))
    # f4: settled, spirit wisps rising
    poses.append(dict(
        gt=(32.0, 46.0, -88.0, 29.6, 46.4), autofit=True,
        bx=-1.0, bob=0.4, lean=-2.0,
        near=(4.2, 1.0, -8.0), far=(-2.0, 0.0, -6.0),
        gun_hand=(26.4, 43.2), gun_ang=83.0, gun_recoil=0.0, gun_scale=0.84,
        tab_sway=-0.4, pelt_sway=-3.2, head_tilt=23.0, head_nod=0.3,
        screen_fx=[
            ("wisp", [(36, 37), (34, 31), (38, 25), (35, 19), (40, 13)], CYAN, 1.8, 175),
            ("wisp", [(43, 40), (45, 34), (42, 28), (46, 22)], CYAN_L, 1.2, 150),
            ("spark", 33.0, 16.0, 1.8, CYAN_L, 20),
            ("spark", 44.5, 20.0, 1.4, CYAN, 15),
            ("spark", 48.5, 47.0, 1.3, CYAN_L, 25),
        ],
    ))
    return poses


def render_strip(poses):
    strip = Image.new("RGBA", (W * 2 * len(poses), H * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(W, H)
        draw_grey_hunter(cv, p)
        cell = cv.finish()
        if pose_autofit(p):
            bb = cell.getbbox()
            if bb:
                crop = cell.crop(bb)
                nc = Image.new("RGBA", cell.size, (0, 0, 0, 0))
                nc.paste(crop, ((cell.width - crop.width) // 2, cell.height - crop.height), crop)
                cell = nc
        strip.paste(cell, (i * W * 2, 0), cell)
    return strip


def pose_autofit(p):
    return bool(p.get("autofit"))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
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
    sheet.save("_debug_grey_hunter.png")
    print("saved", sheet.size)
