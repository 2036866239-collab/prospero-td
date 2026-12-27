"""Blood Claw (blood_claw) - 64x64 art grid -> 128x128 cell."""
from __future__ import annotations

import math
from puppet import *

FIT_SCALE = 0.93

W = H = 64
GY = 63.0
ANKLE_Y = 60.1


def shade_cols(near: bool):
    if near:
        return dict(armor=ICE, armor_l=ICE_L, armor_d=ICE_D, armor_dd=ICE_DD,
                    boot=ICE_D, boot_l=ICE, boot_d=NAVY, trim=GOLD, trim_l=GOLD_L, trim_d=GOLD_D,
                    glove=ICE_D, glove_l=ICE, glove_d=NAVY)
    return dict(armor=ICE_D, armor_l=ICE, armor_d=ICE_DD, armor_dd=NAVY,
                boot=NAVY_L, boot_l=ICE_D, boot_d=NAVY, trim=GOLD_D, trim_l=GOLD, trim_d=GOLD_DD,
                glove=NAVY_L, glove_l=ICE_D, glove_d=NAVY)


def draw_boot(cv: Canvas, ankle, pitch, near):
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
    toe = tf([(3.5, -0.7), (6.1, 0.4), (6.3, 1.9), (4.0, 2.0)], ankle[0], ankle[1], pitch)
    cv.poly(toe, c["trim"], OUT, 0.95)
    cv.line(tf([(4.1, 0.2), (5.4, 0.8)], ankle[0], ankle[1], pitch), c["trim_l"], 0.55)
    # fur cuff
    cuff = tf([(-2.0, -3.1)], ankle[0], ankle[1], pitch)[0]
    cv.ellipse(cuff[0], cuff[1], 3.4, 1.8, FUR if near else FUR_D, OUT, 0.95, deg=pitch)
    cv.ellipse(cuff[0] - 0.3, cuff[1] - 0.4, 2.0, 0.9, FUR_L if near else FUR, None, deg=pitch)


def draw_leg(cv: Canvas, hip, ankle, pitch, near, knee_bend=-1):
    c = shade_cols(near)
    knee, ank = ik(hip, ankle, 8.2, 8.5, knee_bend)
    # thigh
    cv.capsule(hip, knee, 3.55, 3.0, c["armor"], OUT, 1.3)
    cv.line([lerp_pt(hip, knee, 0.2), lerp_pt(hip, knee, 0.72)], c["armor_l"], 0.95)
    # shin
    cv.capsule(knee, ank, 2.9, 2.6, c["armor_d"], OUT, 1.25)
    # shin plate highlight
    cv.capsule(lerp_pt(knee, ank, 0.28), lerp_pt(knee, ank, 0.72), 1.4, 1.3, c["armor"], None)
    # knee pad with gold rim
    cv.ellipse(knee[0], knee[1], 3.35, 3.0, c["trim"], OUT, 1.1, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.15, knee[1] - 0.1, 2.25, 2.0, c["armor"], OUT, 0.8, deg=angle_of(hip, knee) - 90)
    cv.ellipse(knee[0] - 0.6, knee[1] - 0.7, 1.05, 0.75, c["armor_l"], None)
    draw_boot(cv, ank, pitch, near)
    return knee, ank


def draw_arm(cv: Canvas, sh, hand, near, bend=1, pauldron_it=True, fist=True):
    c = shade_cols(near)
    el, hd = ik(sh, hand, 6.2, 6.2, bend)
    # upper arm
    cv.capsule(sh, el, 3.25, 2.8, c["armor"], OUT, 1.25)
    cv.line([lerp_pt(sh, el, 0.25), lerp_pt(sh, el, 0.8)], c["armor_l"], 0.9)
    # forearm
    cv.capsule(el, hd, 2.85, 3.05, c["armor"], OUT, 1.25)
    mid = lerp_pt(el, hd, 0.45)
    cv.line([lerp_pt(el, hd, 0.25), lerp_pt(el, hd, 0.7)], c["armor_l"], 0.85)
    # gold bracer
    w1 = lerp_pt(el, hd, 0.58)
    w2 = lerp_pt(el, hd, 0.96)
    cv.capsule(w1, w2, 3.15, 3.25, c["trim"], OUT, 1.05)
    cv.line([lerp_pt(w1, w2, 0.25), lerp_pt(w1, w2, 0.65)], c["trim_l"], 0.8)
    # elbow cop
    cv.circle(el[0], el[1], 2.75, c["trim"] if near else c["armor_d"], OUT, 1.0)
    cv.circle(el[0] - 0.1, el[1] - 0.1, 1.6, c["armor"], OUT, 0.75)
    if fist:
        cv.circle(hd[0], hd[1], 2.95, c["glove"], OUT, 1.2)
        cv.ellipse(hd[0] - 0.45, hd[1] - 0.65, 1.55, 1.0, c["glove_l"], None, deg=-25)
        # knuckle grooves
        for k in (-0.8, 0.2, 1.2):
            cv.line([(hd[0] + k, hd[1] + 0.5), (hd[0] + k + 0.35, hd[1] + 1.9)], c["glove_d"], 0.55)
    return el, hd


def draw_torso(cv: Canvas, pelvis, lean, tab_sway=0.0):
    px, py = pelvis
    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # ---- tabard / loincloth behind near leg ----
    sw = tab_sway
    tab = [T(-4.2, 1.0), T(4.5, 1.0), T(5.0 + sw * 0.5, 6.8), T(2.6 + sw, 10.2), T(0.2 + sw, 7.6), T(-2.4 + sw, 10.8), T(-4.8 + sw * 0.6, 6.6)]
    cv.poly(tab, ICE_D, OUT, 1.25)
    cv.poly([T(-2.6, 1.8), T(3.2, 1.8), T(3.5 + sw * 0.5, 6.3), T(2.4 + sw, 8.6), T(0.2 + sw, 6.6), T(-2.0 + sw, 9.0), T(-3.0 + sw * 0.5, 5.8)], ICE, None)
    cv.line([T(0.0, 6.1), T(0.2 + sw, 7.4), T(2.0 + sw, 7.4)], GOLD, 1.0)
    cv.line([T(2.0 + sw, 7.4), T(2.2 + sw, 8.4)], GOLD, 0.85)
    cv.line([T(-3.0 + sw * 0.5, 5.8), T(-1.8 + sw, 6.4), T(-0.2, 6.0)], GOLD_L, 0.55)

    # ---- pelvis ----
    cv.blob([T(-6.0, -2.0), T(0.0, -3.0), T(5.8, -2.0), T(6.6, 2.2), T(2.0, 4.0), T(-4.6, 3.6), T(-7.0, 1.0)], ICE_D, OUT, 1.25)
    cv.blob([T(-4.4, -1.0), T(1.0, -1.8), T(5.0, -0.8), T(4.6, 1.3), T(-0.2, 1.8), T(-4.8, 1.0)], ICE, None)

    # ---- torso / cuirass ----
    torso = [T(-8.4, -13.6), T(-2.0, -16.0), T(5.8, -14.8), T(10.0, -10.0), T(9.6, -3.0), T(6.4, 0.8),
             T(-1.0, 1.2), T(-6.8, -0.4), T(-9.4, -5.6), T(-10.0, -10.4)]
    cv.blob(torso, ICE, OUT, 1.4)
    # lower torso shadow
    cv.blob([T(-7.4, -3.6), T(-1.0, -1.8), T(7.0, -3.4), T(6.6, 0.6), T(-1.0, 1.0), T(-6.8, -0.4)], ICE_D, None)
    # upper-left highlight
    cv.blob([T(-7.2, -12.4), T(-2.0, -14.8), T(3.2, -13.8), T(1.2, -11.2), T(-4.2, -9.8), T(-7.6, -8.2)], ICE_L, None)
    # breastplate centre ridge / gold trim
    cv.line([T(1.6, -13.6), T(2.8, -9.0), T(2.2, -4.2), T(0.4, -2.2)], GOLD_D, 1.7)
    cv.line([T(2.0, -13.2), T(3.1, -9.0), T(2.6, -4.4)], GOLD, 1.1)
    # gorget / gold collar
    coll = [T(-6.8, -15.0), T(-0.6, -17.2), T(6.6, -15.2), T(5.8, -12.8), T(-0.6, -14.2), T(-6.0, -12.6)]
    cv.poly(coll, GOLD, OUT, 1.15)
    cv.line([T(-5.2, -14.2), T(-0.6, -15.9), T(5.2, -14.4)], GOLD_L, 0.75)
    # chest wolf emblem medallion
    m = T(4.4, -8.0)
    cv.circle(m[0], m[1], 2.35, GOLD, OUT, 0.95)
    cv.circle(m[0], m[1], 1.45, NAVY, OUT, 0.65)
    cv.poly(tf([(-0.8, 0.5), (-0.3, -0.9), (0.2, -0.2), (0.9, -0.9), (0.8, 0.4), (0.0, 0.9)], m[0], m[1], lean), GOLD_L, None)

    # ---- belt ----
    belt = [T(-7.0, -2.4), T(0.0, -3.0), T(7.2, -2.2), T(7.0, 1.4), T(0.2, 2.2), T(-7.2, 1.2)]
    cv.poly(belt, GOLD_D, OUT, 1.15)
    cv.poly([T(-6.4, -1.9), T(0.0, -2.4), T(6.5, -1.7), T(6.4, 0.4), T(0.0, 1.0), T(-6.6, 0.4)], GOLD, None)
    cv.line([T(-5.4, -1.4), T(-1.0, -1.7)], GOLD_L, 0.7)
    # buckle
    b = T(2.6, 0.2)
    cv.circle(b[0], b[1], 2.55, GOLD_L, OUT, 1.1)
    cv.circle(b[0], b[1], 1.55, NAVY, OUT, 0.7)
    cv.poly(tf([(-0.8, 0.6), (-0.2, -0.8), (0.2, -0.1), (0.8, -0.8), (0.8, 0.6), (0.0, 1.0)], b[0], b[1], lean), CYAN_L, None)
    # side pouches / leather straps
    pch = T(-4.6, 2.4)
    cv.ellipse(pch[0], pch[1], 2.2, 2.6, LEATHER, OUT, 1.0, deg=lean)
    cv.line([T(-5.4, 1.6), T(-3.7, 1.2)], LEATHER_L, 0.65)
    # fur fringe under belt (left)
    for i, (x, y, s, a) in enumerate([(-6.8, 2.6, 3.0, 150), (-4.6, 4.0, 3.4, 130), (-2.2, 4.6, 3.0, 110)]):
        q = T(x, y)
        fur_tuft(cv, q[0], q[1], s, a + lean, FUR, OUT, 0.9, FUR_D)


def draw_head(cv: Canvas, head_c, tilt):
    hx, hy = head_c
    def Tp(x, y):
        rx, ry = rot(x, y, tilt)
        return (hx + rx, hy + ry)

    # ---- back hair and braid ----
    backhair = [(-8.6, -2.0), (-7.6, -7.2), (-2.6, -10.0), (3.2, -9.8), (7.0, -7.2), (8.2, -4.8),
                (3.0, -5.8), (-2.2, -4.8), (-5.4, -1.2), (-5.8, 5.2), (-9.0, 3.6), (-9.6, 0.2)]
    cv.blob(tf(backhair, hx, hy, tilt), HAIR, OUT, 1.3)
    # back braid
    cv.capsule(Tp(-7.6, 1.0), Tp(-9.0, 9.6), 2.15, 1.4, HAIR, OUT, 1.15)
    cv.line([Tp(-8.0, 2.0), Tp(-9.0, 8.2)], HAIR_L, 0.8)
    for yy in (5.4, 8.6):
        c1 = Tp(-8.6, yy)
        cv.capsule(polar(c1, tilt + 90, 1.9), polar(c1, tilt - 90, 1.9), 0.7, 0.7, GOLD, OUT, 0.7)

    # ---- face ----
    face = [(-4.4, -5.2), (0.8, -6.6), (5.4, -5.2), (8.2, -1.6), (8.6, 2.2), (6.0, 4.6),
            (1.0, 5.8), (-4.2, 4.6), (-6.2, 0.4)]
    cv.blob(tf(face, hx, hy, tilt), SKIN, OUT, 1.3)
    # cheek shade
    cv.blob(tf([(-4.6, 0.4), (-2.2, -0.8), (0.0, 1.4), (-0.4, 4.2), (-3.6, 4.2), (-5.4, 1.6)], hx, hy, tilt), SKIN_D, None)
    cv.blob(tf([(1.0, 0.2), (4.6, -0.6), (7.8, 1.0), (6.6, 3.8), (2.2, 4.4), (0.2, 2.2)], hx, hy, tilt), SKIN_L, None)
    # ear
    e = Tp(-5.6, 0.5)
    cv.ellipse(e[0], e[1], 2.1, 2.5, SKIN, OUT, 1.05, deg=tilt)
    cv.line([Tp(-6.0, -0.4), Tp(-5.3, 1.0), Tp(-6.0, 1.8)], SKIN_D, 0.75)

    # ---- beard base (below mouth) ----
    beard = [(1.0, 3.8), (5.2, 4.4), (8.8, 4.0), (9.8, 6.2), (8.4, 9.6), (6.2, 13.2), (3.2, 12.8),
             (1.2, 10.2), (-1.6, 8.0), (-2.6, 5.2)]
    cv.blob(tf(beard, hx, hy, tilt), HAIR, OUT, 1.3)
    # beard highlights / locks
    cv.blob(tf([(2.0, 5.6), (5.2, 5.4), (7.6, 6.6), (5.8, 9.8), (4.0, 11.0), (2.6, 8.4)], hx, hy, tilt), HAIR_L, None)
    cv.line([Tp(5.4, 6.8), Tp(5.2, 10.8)], HAIR_D, 0.8)
    cv.line([Tp(2.6, 8.2), Tp(3.4, 11.6)], HAIR_D, 0.75)
    cv.line([Tp(7.4, 7.4), Tp(6.4, 11.2)], HAIR_D, 0.7)
    # braid rings in beard
    for cxy, r in [((6.6, 10.2), 1.5), ((3.8, 11.0), 1.35)]:
        cc = Tp(*cxy)
        cv.circle(cc[0], cc[1], r, GOLD, OUT, 0.85)
        cv.circle(cc[0] - 0.25, cc[1] - 0.25, r * 0.4, GOLD_L, None)
    # little braid tip under main beard
    cv.capsule(Tp(5.2, 11.6), Tp(5.8, 13.4), 1.45, 0.8, HAIR_D, OUT, 0.9)

    # ---- open roaring mouth ----
    mouth = [(3.8, 3.4), (6.4, 2.8), (8.8, 3.2), (8.6, 4.9), (6.4, 5.6), (4.2, 4.8)]
    cv.poly(tf(mouth, hx, hy, tilt), MOUTH, OUT, 0.95)
    cv.poly(tf([(4.8, 4.0), (7.4, 3.8), (7.8, 4.8), (5.4, 5.0)], hx, hy, tilt), TONGUE, None)
    cv.poly(tf([(4.4, 3.5), (6.0, 3.2), (6.0, 4.0), (4.8, 4.2)], hx, hy, tilt), WHITE, None)
    cv.poly(tf([(7.0, 3.1), (8.5, 3.4), (8.2, 4.0), (7.2, 3.9)], hx, hy, tilt), WHITE, None)

    # ---- moustache ----
    m1 = [(8.8, 2.6), (6.4, 2.6), (3.8, 3.8), (2.2, 5.8), (3.8, 5.0), (6.2, 3.7), (8.8, 3.6)]
    cv.poly(tf(m1, hx, hy, tilt), HAIR_L, OUT, 1.0)
    cv.line([Tp(8.0, 2.9), Tp(5.0, 3.3), Tp(3.2, 4.8)], HAIR_L, 0.6)
    # small lower lip beard tuft
    cv.blob(tf([(4.0, 5.2), (6.4, 5.6), (7.8, 6.8), (6.2, 7.4), (4.4, 6.6)], hx, hy, tilt), HAIR_D, OUT, 0.85)

    # ---- nose ----
    n = Tp(8.0, 0.9)
    cv.ellipse(n[0], n[1], 2.25, 1.9, SKIN_L, OUT, 1.15, deg=tilt + 8)
    cv.ellipse(n[0] - 0.55, n[1] - 0.55, 0.9, 0.55, SKIN_L, None, deg=tilt + 8)

    # ---- eye & angry brow ----
    eye = Tp(4.4, -1.35)
    cv.ellipse(eye[0], eye[1], 2.15, 1.7, WHITE, OUT, 0.95, deg=tilt - 8)
    cv.circle(eye[0] + 0.55, eye[1] + 0.1, 1.05, INK, None)
    cv.circle(eye[0] + 0.25, eye[1] - 0.35, 0.42, WHITE, None)
    # brow (angled down toward nose)
    cv.poly(tf([(1.8, -4.2), (7.2, -2.9), (7.4, -1.9), (2.2, -2.9)], hx, hy, tilt), HAIR_D, OUT, 0.7)
    cv.line([Tp(2.4, -3.9), Tp(6.4, -2.9)], HAIR, 0.65)

    # ---- top hair / swept locks ----
    top = [(-8.0, -4.6), (-5.6, -9.2), (-0.8, -11.0), (4.4, -10.4), (8.2, -7.8), (9.0, -5.8),
           (6.0, -6.2), (3.2, -5.0), (0.0, -5.8), (-3.4, -4.8), (-6.0, -2.8)]
    cv.blob(tf(top, hx, hy, tilt), HAIR, OUT, 1.3)
    cv.poly(tf([(-6.2, -6.4), (-3.6, -9.6), (-0.2, -10.4), (1.2, -8.8), (-2.0, -7.8), (-4.8, -5.4)], hx, hy, tilt), HAIR_L, None)
    cv.line([Tp(-2.6, -8.8), Tp(2.6, -8.4), Tp(6.2, -7.0)], HAIR_D, 0.8)
    cv.line([Tp(-5.4, -5.6), Tp(-1.6, -6.8), Tp(1.6, -6.0)], HAIR, 0.8)
    # hair tuft at front
    cv.poly(tf([(6.8, -8.4), (10.4, -6.2), (7.8, -5.4)], hx, hy, tilt), HAIR_L, OUT, 0.8)


def draw_blood_claw(cv: Canvas, pose: dict):
    """pose keys: bx,bob,lean,head_tilt,near=(dx,lift,pitch),far=(dx,lift,pitch),
    hand=(x,y),far_hand=(x,y),far_bend,sword_ang,tab_sway,pelt_sway,pelt_bob, head_nod,
    sword_glow, slash, motion_lines, show_sword
    """
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (1.4, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (-1.6, 0.0, 0.0))
    hand = pose.get("hand", (45.2, 39.8))
    far_hand = pose.get("far_hand", (25.5, 43.0))
    far_bend = pose.get("far_bend", 1)
    sword_ang = pose.get("sword_ang", -62.0)
    tab_sway = pose.get("tab_sway", 0.0)
    pelt_sway = pose.get("pelt_sway", 0.0)
    pelt_bob = pose.get("pelt_bob", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    sword_glow = pose.get("sword_glow", 0.8)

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

    pelvis = (31.3 + bx, 46.0 + bob)
    px, py = pelvis

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    # ---------- behind-character slash trail ----------
    if pose.get("slash"):
        for sl in pose["slash"]:
            slash_arc(cv, sl["cx"], sl["cy"], sl["rx"], sl["ry"], sl["a0"], sl["a1"],
                      width=sl.get("w", 3.6), deg=sl.get("deg", 0.0),
                      color=sl.get("color", CYAN_L), core=sl.get("core", WHITE))
    if pose.get("back_glow"):
        g = pose["back_glow"]
        cv.glow(g[0], g[1], g[2], g[3] if len(g) > 3 else BLUE_GLOW, 70)

    # ---------- far leg ----------
    far_hip = T(-2.2, 0.0)
    far_ankle = (30.4 + far_dx + bx * 0.4, ANKLE_Y - far_lift)
    draw_leg(cv, far_hip, far_ankle, far_pitch, near=False, knee_bend=-1)

    # ---------- torso (includes tabard) ----------
    draw_torso(cv, pelvis, lean, tab_sway)

    # ---------- near leg ----------
    near_hip = T(2.2, -0.2)
    near_ankle = (35.0 + near_dx + bx * 0.4, ANKLE_Y - near_lift)
    draw_leg(cv, near_hip, near_ankle, near_pitch, near=True, knee_bend=-1)

    # ---------- wolf pelt on back / shoulder ----------
    pelt_anchor = T(-13.7, -20.5)
    wolf_pelt(cv, pelt_anchor[0], pelt_anchor[1] + pelt_bob, scale=0.93, facing=1, sway=pelt_sway,
              head_bob=pose.get("wolf_head_bob", 0.0))

    # ---------- head ----------
    head_c = T(4.8, -22.6)
    head_c = (head_c[0] + pose.get("head_dx", 0.0), head_c[1] + head_nod)
    draw_head(cv, head_c, head_tilt + lean * 0.55)

    # ---------- far arm (free hand, darker) ----------
    far_sh = T(-5.2, -10.4)
    fh = (far_hand[0] + bx, far_hand[1] + bob)
    draw_arm(cv, far_sh, fh, near=False, bend=far_bend, fist=True)

    # ---------- chainsword ----------
    hx_, hy_ = hand[0] + bx, hand[1] + bob
    sw_ang = sword_ang
    if pose.get("show_sword", True):
        draw_chainsword(cv, (hx_, hy_), sw_ang, length=23.5, width=6.4, glow=sword_glow, scale=1.0)

    # ---------- near arm ----------
    near_sh = T(8.4, -10.8)
    draw_arm(cv, near_sh, (hx_, hy_), near=True, bend=pose.get("near_bend", 1), fist=False)
    # big pauldron on top
    sh_screen = near_sh
    pauldron(cv, sh_screen[0] + 0.1, sh_screen[1] - 0.6, 5.55, 5.05, deg=lean + pose.get("pauldron_deg", -8.0),
             base=ICE, light=ICE_L, dark=ICE_D, spike=True)
    # gold rim ornaments
    rivet(cv, sh_screen[0] + 1.6, sh_screen[1] - 4.6, 0.75, GOLD_L)
    rivet(cv, sh_screen[0] - 3.6, sh_screen[1] + 2.8, 0.7, GOLD_L)

    # ---------- optional screen-space FX (after resetting rig transform) ----------
    if pose.get("screen_fx"):
        cv.reset_transform()
        for fx in pose["screen_fx"]:
            kind = fx[0]
            if kind == "spark":
                _, x, y, r, col, deg = fx
                spark(cv, x, y, r, col, WHITE, deg=deg)
            elif kind == "wisp":
                _, pts, col, width, alpha = fx
                cv.glow_line(pts, col, width * 2.2, alpha)
                cv.polyline_outlined(pts, col, width, OUT, 0.55)
                cv.line(pts, CYAN_L, max(0.45, width * 0.35))
            elif kind == "hit":
                _, x, y, r = fx
                cv.glow(x, y, r * 1.9, FIRE_L, 85)
                pts = []
                for k in range(10):
                    a = k * 36 + 8
                    rr = r if k % 2 == 0 else r * 0.42
                    pts.append(polar((x, y), a, rr))
                cv.poly(pts, FIRE_L, OUT, 0.9)
                cv.poly([polar((x, y), k * 36 + 8, r * (0.62 if k % 2 == 0 else 0.22)) for k in range(10)], WHITE, None)


def riposte_sparks(cv, pts):
    for x, y, r, col, deg in pts:
        spark(cv, x, y, r, col, WHITE, deg)


# ---------------------------------------------------------------------------
# Pose builders
# ---------------------------------------------------------------------------
def idle_poses():
    poses = []
    # 4-frame breathing loop: neutral, inhale, peak, exhale
    bob = [0.0, -0.5, -1.1, -0.4]
    lift_sh = [0.0, 0.35, 0.8, 0.25]
    for i in range(4):
        poses.append(dict(
            bob=bob[i], lean=[0.0, -1.2, -2.2, -0.8][i],
            near=(1.5, 0.0, 0.0), far=(-1.6, 0.0, 0.0),
            hand=(45.4, 39.8 - lift_sh[i] * 1.2), far_hand=(25.8 + 0.2 * (i == 2), 43.2 - 0.5 * lift_sh[i]),
            far_bend=1, sword_ang=-62 + [0, 1.4, 2.8, 1.0][i],
            tab_sway=[0.0, 0.5, 1.0, 0.3][i], pelt_sway=[0.0, 0.3, 0.7, 0.2][i],
            head_tilt=[0, -1.5, -2.5, -1][i], head_nod=[0, 0.3, 0.0, 0.3][i],
            sword_glow=[0.8, 0.9, 1.0, 0.85][i],
            wolf_head_bob=[0, -0.2, -0.5, -0.1][i],
        ))
    return poses


def walk_poses():
    # 6-frame walk: contact, down, passing, contact(opposite), down, passing
    near_dx = [7.0, 3.8, -1.0, -7.0, -3.8, 2.8]
    near_lift = [0.0, 0.0, 0.0, 0.0, 3.8, 3.2]
    near_pitch = [0.0, 0.0, 0.0, 0.0, -12.0, -14.0]
    far_dx = [-7.0, -3.8, 2.8, 7.0, 3.8, -1.0]
    far_lift = [0.0, 3.4, 4.0, 0.0, 0.0, 0.0]
    far_pitch = [0.0, -12.0, -14.0, 0.0, 0.0, 0.0]
    bob = [0.2, 1.2, -1.0, 0.2, 1.2, -1.0]
    lean = [4.5, 5.5, 3.2, 4.5, 5.5, 3.2]
    # + = sword arm forward / up, - = back
    arm_sw = [-3.2, -1.6, 0.8, 3.4, 1.8, -0.6]
    poses = []
    for i in range(6):
        s = arm_sw[i]
        poses.append(dict(
            bob=bob[i], lean=lean[i],
            near=(near_dx[i], near_lift[i], near_pitch[i]),
            far=(far_dx[i], far_lift[i], far_pitch[i]),
            hand=(45.2 + 0.42 * s, 39.8 - 1.45 * s - 0.3 * bob[i]),
            far_hand=(27.6 - 1.0 * s, 43.0 - 1.2 * s),
            far_bend=1,
            sword_ang=-62 + 4.2 * s + [0, 3, -4, 0, 3, -4][i],
            tab_sway=[1.8, 1.2, 0.0, -1.8, -1.2, 0.0][i] * -1,
            pelt_sway=[1.3, 1.0, 0.2, -1.3, -1.0, -0.2][i] * -1,
            head_tilt=[-2.0, -1.0, -2.8, -2.0, -1.0, -2.8][i],
            head_nod=[0.2, 0.6, 0.0, 0.2, 0.6, 0.0][i],
            sword_glow=0.85,
            wolf_head_bob=[0.3, 0.6, 0.0, 0.3, 0.6, 0.0][i],
        ))
    return poses


def attack_poses():
    poses = []
    # f0: coil back, sword lifted behind/over shoulder
    poses.append(dict(
        bx=-1.1, bob=0.9, lean=-7.0, fit_ox=1.4,
        near=(-2.4, 0.0, 0.0), far=(-4.0, 0.0, 8.0),
        hand=(33.6, 29.8), far_hand=(28.8, 41.0), far_bend=1,
        sword_ang=-134.0, show_sword=True, sword_glow=1.0,
        tab_sway=-1.2, pelt_sway=-0.7, head_tilt=4.0, head_nod=-0.6,
        slash=[dict(cx=40.0, cy=34.0, rx=20.0, ry=21.0, a0=-165, a1=-128, w=2.2, color=CYAN, core=CYAN_L)],
    ))
    # f1: swing overhead forward, blade leading, body drives forward
    poses.append(dict(
        bx=1.2, bob=-0.9, lean=7.5,
        near=(5.0, 0.0, -6.0), far=(-4.2, 0.8, 14.0),
        hand=(40.6, 26.0), far_hand=(24.4, 45.2), far_bend=1,
        sword_ang=-38.0, show_sword=True, sword_glow=1.1,
        tab_sway=2.6, pelt_sway=2.0, head_tilt=-4.0, head_nod=0.4,
        slash=[dict(cx=42.0, cy=35.0, rx=19.5, ry=24.0, a0=-126, a1=-54, w=3.6, color=CYAN_L, core=WHITE)],
    ))
    # f2: cleave down-forward, deep lunge
    poses.append(dict(
        bx=2.6, bob=1.3, lean=13.0,
        near=(6.2, 0.0, 0.0), far=(-5.0, 0.6, 16.0),
        hand=(45.6, 39.0), far_hand=(23.2, 46.0), far_bend=1,
        sword_ang=48.0, show_sword=True, sword_glow=1.2,
        tab_sway=3.2, pelt_sway=2.6, head_tilt=-8.0, head_nod=1.0,
        slash=[dict(cx=42.0, cy=35.0, rx=19.5, ry=24.0, a0=-88, a1=40, w=4.4, color=CYAN_L, core=WHITE)],
        front_sparks=[(60.5, 53.5, 2.6, CYAN_L, 10), (56.0, 58.5, 1.8, CYAN_L, 30), (62.0, 45.5, 1.7, CYAN, 15)],
    ))
    # f3: follow-through / recover, blade low forward
    poses.append(dict(
        bx=0.8, bob=0.6, lean=5.0,
        near=(3.0, 0.0, 0.0), far=(-3.0, 0.0, 4.0),
        hand=(42.0, 42.0), far_hand=(25.2, 44.0), far_bend=1,
        sword_ang=18.0, show_sword=True, sword_glow=0.8,
        tab_sway=1.2, pelt_sway=1.0, head_tilt=-2.0, head_nod=0.4,
        slash=[dict(cx=42.0, cy=36.0, rx=19.0, ry=22.0, a0=-10, a1=46, w=2.2, color=CYAN, core=CYAN_L)],
    ))
    return poses


def death_poses():
    poses = []
    # f0: hit from the front, body snaps back, arm/weapon thrown up
    poses.append(dict(
        bx=-0.7, bob=0.4, lean=-11.5, fit_ox=2.2,
        near=(0.6, 1.2, 0.0), far=(-3.2, 0.0, 0.0),
        hand=(46.2, 31.8), far_hand=(21.8, 38.6), far_bend=1,
        sword_ang=-48.0, sword_glow=0.9,
        tab_sway=-1.4, pelt_sway=-0.8, head_tilt=12.0, head_nod=-0.5,
        screen_fx=[("hit", 51.0, 33.2, 5.2), ("spark", 57.5, 25.0, 1.8, FIRE_L, 15), ("spark", 57.0, 42.0, 1.5, CYAN_L, 25)],
    ))
    # f1: knees buckle, sword arm drops, body sags backwards
    poses.append(dict(
        bx=-1.4, bob=5.2, lean=-14.5, fit_ox=2.9,
        near=(-0.2, 0.0, 0.0), far=(-5.2, 0.0, 0.0),
        hand=(38.4, 42.6), far_hand=(22.4, 48.8), far_bend=1,
        sword_ang=-102.0, sword_glow=0.6,
        tab_sway=-1.2, pelt_sway=0.0, head_tilt=14.0, head_nod=1.6,
        screen_fx=[("hit", 47.5, 27.5, 2.8), ("spark", 54.5, 22.0, 1.4, FIRE_L, 30)],
    ))
    # f2: toppling backwards (rigid fall transform + flailing limbs)
    poses.append(dict(
        gt=(32.0, 48.0, -34.0, 30.1, 47.2), autofit=True,
        bx=-1.2, bob=1.2, lean=-15.0,
        near=(4.4, 4.2, -16.0), far=(-5.4, 2.6, -18.0),
        hand=(48.6, 31.8), far_hand=(20.6, 35.8), far_bend=1,
        sword_ang=-46.0, sword_glow=0.7,
        tab_sway=-2.4, pelt_sway=-2.0, head_tilt=15.0, head_nod=0.4,
    ))
    # f3: hits the ground on his back/pelt
    poses.append(dict(
        gt=(32.0, 46.0, -84.0, 30.3, 46.2), autofit=True,
        bx=-1.0, bob=0.0, lean=-4.0,
        near=(5.2, 2.6, -14.0), far=(-2.0, 0.0, -10.0),
        hand=(30.2, 40.4), far_hand=(23.6, 35.4), far_bend=1,
        sword_ang=76.0, sword_glow=0.45,
        tab_sway=-1.6, pelt_sway=-2.6, head_tilt=19.0, head_nod=0.0,
        screen_fx=[("spark", 10.0, 28.0, 1.7, CYAN_L, 15)],
    ))
    # f4: settled on the ground, frost spirit wisps rising
    poses.append(dict(
        gt=(32.0, 46.0, -88.0, 30.3, 46.4), autofit=True,
        bx=-1.0, bob=0.4, lean=-2.0,
        near=(4.2, 1.0, -8.0), far=(-2.0, 0.0, -6.0),
        hand=(31.4, 42.0), far_hand=(25.0, 38.2), far_bend=1,
        sword_ang=82.0, sword_glow=0.25,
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


def render_strip(poses, name=None):
    strip = Image.new("RGBA", (W * 2 * len(poses), H * 2), (0, 0, 0, 0))
    for i, p in enumerate(poses):
        cv = Canvas(W, H)
        draw_blood_claw(cv, p)
        if p.get("front_sparks"):
            cv.reset_transform()
            riposte_sparks(cv, p["front_sparks"])
        cell = cv.finish()
        if p.get("autofit"):
            bb = cell.getbbox()
            if bb:
                crop = cell.crop(bb)
                nc = Image.new("RGBA", cell.size, (0, 0, 0, 0))
                nx = (cell.width - crop.width) // 2
                ny = cell.height - crop.height
                nc.paste(crop, (nx, ny), crop)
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
    # debug sheet at 2x exported size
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
    sheet.save("_debug_blood_claw.png")
    print("saved", sheet.size)
