"""Thousand Sons sorcerer (ts_sorcerer) - 64x64 art grid -> 128x128 cell.

Tower-standing sorcerer: crimson robe + gold-trimmed power armour, horned
helmet, tall crescent-topped staff with a psychic orb, and a floating psychic
flame hovering over the open far palm.  Faces RIGHT.
Poses: idle 4 (hovering flame, breathing, orb pulse) / attack 4 (gather power
-> raise staff & charge -> thrust forward releasing a comet-like psychic
fireball -> follow-through with a fading fireball & embers).
"""
from __future__ import annotations

import math
from ts_parts import *

FIT_SCALE = 0.90


# ---------------------------------------------------------------------------
# Sorcerer-specific parts
# ---------------------------------------------------------------------------
def draw_sorc_cape(cv: Canvas, pelvis, lean, sway=0.0, lift=0.0, length=15.0,
                   base=TS_RED_D, light=TS_RED, dark=TS_RED_DD, gold=TS_GOLD, gold_l=TS_GOLD_L):
    px, py = pelvis

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    sw, lf = sway, lift
    top_b = T(-8.8, -13.6)
    top_f = T(-0.6, -14.4)
    mid_b = T(-12.0 - sw * 0.45 - lf * 0.6, -3.0 - lf * 0.4)
    hem_b = T(-15.6 - sw * 1.05 - lf * 1.7, length - lf * 1.8)
    hem_m = T(-10.6 - sw * 0.8 - lf * 0.9, length + 2.2 - lf * 1.6)
    hem_f = T(-5.0 - sw * 0.4 - lf * 0.3, length + 0.9 - lf * 0.8)
    pts = [top_b, top_f, T(-2.2, -1.0), T(-2.8, 5.0), hem_f, hem_m, hem_b, mid_b]
    cv.poly(pts, base, OUT, 1.3)
    fold = [T(-8.4, -11.4), T(-4.0, -9.0), T(-3.8, 1.0), hem_f, hem_m,
            T(-11.2 - sw * 0.74 - lf * 0.8, length - lf * 1.2), mid_b]
    cv.poly(fold, light, None)
    cv.line([T(-6.8 - sw * 0.4, -8.6), T(-8.8 - sw * 0.62 - lf * 0.4, 2.6), T(-11.4 - sw * 0.88 - lf * 0.9, length - 1.4 - lf * 1.3)], dark, 0.85)
    cv.line([T(-5.0, -6.0), T(-6.4 - sw * 0.3, 4.0), T(-7.6 - sw * 0.5 - lf * 0.4, length + 0.4)], dark, 0.65)
    hem = [hem_b, hem_m, hem_f]
    cv.polyline_outlined(hem, gold, 1.6, OUT, 0.65)
    cv.line([lerp_pt(hem_b, hem_m, 0.12), lerp_pt(hem_b, hem_m, 0.9)], gold_l, 0.45)
    cv.line([lerp_pt(hem_m, hem_f, 0.1), lerp_pt(hem_m, hem_f, 0.62)], gold_l, 0.4)


def draw_sorc_robe(cv: Canvas, pelvis, lean, sway=0.0, front=0.0, flare=0.0, emblem_glow=1.0):
    px, py = pelvis

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (px + rx, py + ry)

    sw, fr = sway, front
    pts = [T(-7.8, -3.4), T(7.6, -3.4), T(9.8 + fr * 0.4, 6.0), T(13.0 + sw + fr * 0.8 + flare, 17.0),
           T(8.6 + sw * 0.85 + fr * 0.5, 16.0), T(4.6 + sw * 0.7 + fr * 0.4, 17.5), T(0.8 + sw * 0.6, 16.2),
           T(-3.6 + sw * 0.75, 17.5), T(-8.2 + sw * 0.9, 16.3), T(-13.6 + sw + flare, 17.1), T(-10.6 + sw * 0.5, 6.2)]
    cv.poly(pts, TS_RED, OUT, 1.35)
    # back shade
    cv.poly([T(-7.2, -2.6), T(-4.4, -2.6), T(-6.4 + sw * 0.4, 6.4), T(-10.4 + sw * 0.8, 15.8),
             T(-12.8 + sw, 16.4), T(-10.2 + sw * 0.5, 6.4)], TS_RED_D, None)
    # front lighter fold
    cv.poly([T(1.4, -2.6), T(7.2, -2.6), T(9.4 + fr * 0.4, 6.2), T(11.8 + sw * 0.85 + fr * 0.6, 15.4),
             T(8.2 + sw * 0.8 + fr * 0.5, 14.8), T(6.2 + sw * 0.6, 6.2)], TS_RED_L, None)
    # creases
    cv.line([T(-2.0, -1.0), T(-2.8 + sw * 0.5, 7.0), T(-4.6 + sw * 0.8, 15.8)], TS_RED_D, 0.85)
    cv.line([T(6.6 + fr * 0.2, 1.0), T(8.0 + sw * 0.6 + fr * 0.3, 8.0), T(9.8 + sw * 0.85 + fr * 0.5, 15.8)], TS_RED_D, 0.7)
    cv.line([T(-5.4, 0.0), T(-6.8 + sw * 0.4, 8.0), T(-8.6 + sw * 0.7, 15.6)], TS_RED_DD, 0.6)
    # gold hem band
    hem = [T(-13.2 + sw + flare, 16.0), T(-8.2 + sw * 0.9, 15.2), T(-3.6 + sw * 0.75, 16.4), T(0.8 + sw * 0.6, 15.1),
           T(4.6 + sw * 0.7 + fr * 0.4, 16.4), T(8.6 + sw * 0.85 + fr * 0.5, 15.0), T(12.6 + sw + fr * 0.8 + flare, 15.9)]
    cv.polyline_outlined(hem, TS_GOLD, 1.5, OUT, 0.65)
    cv.line(hem[:4], TS_GOLD_L, 0.42)
    cv.line(hem[3:], TS_GOLD_L, 0.42)

    # ivory front apron with gold trim and a sun-disc emblem
    apron = [T(0.4, 0.6), T(5.8, 0.6), T(7.6 + sw * 0.45 + fr * 0.3, 15.2), T(4.6 + sw * 0.65 + fr * 0.3, 16.8),
             T(1.4 + sw * 0.5, 15.2)]
    cv.poly(apron, IVORY, OUT, 1.2)
    cv.poly([T(1.6, 1.2), T(2.4 + sw * 0.45, 14.4), T(4.4 + sw * 0.6 + fr * 0.3, 15.6), T(5.2 + sw * 0.45, 13.6), T(4.6, 1.2)], IVORY_L, None)
    cv.line([T(3.0, 2.0), T(3.4 + sw * 0.45 + fr * 0.2, 14.8)], TS_RED, 0.95)
    cv.polyline_outlined([T(0.6, 1.4), T(1.6 + sw * 0.5, 15.0), T(4.6 + sw * 0.65 + fr * 0.3, 16.4),
                          T(7.4 + sw * 0.45 + fr * 0.3, 15.0), T(5.6, 1.4)], TS_GOLD, 1.15, OUT, 0.55)
    # sun disc emblem
    e = T(3.4 + sw * 0.3 + fr * 0.15, 8.4)
    if emblem_glow > 0:
        cv.glow(e[0], e[1], 4.4 * emblem_glow, BLUE_GLOW, int(min(90, 55 * emblem_glow)))
    cv.circle(e[0], e[1], 2.55, TS_GOLD, OUT, 0.9)
    cv.circle(e[0], e[1], 1.65, TS_RED_D, None)
    cv.circle(e[0], e[1], 0.85, CYAN, OUT, 0.45)
    cv.circle(e[0] - 0.18, e[1] - 0.18, 0.34, WHITE, None)


def _leaf(cv, base, tip, w, col, outline=None, ow=1.0, bend=0.0):
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    l = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / l, dx / l
    mx, my = bx + dx * 0.46 + nx * bend, by + dy * 0.46 + ny * bend
    pts = [(bx + nx * w, by + ny * w), (mx + nx * w * 0.92, my + ny * w * 0.92), (tx, ty),
           (mx - nx * w * 0.92, my - ny * w * 0.92), (bx - nx * w, by - ny * w)]
    cv.blob(pts, col, outline, ow, steps=5)


def draw_sorc_staff(cv: Canvas, bottom, tilt=1.5, length=41.5, glow=1.0, orb_scale=1.0, flame_size=0.82, flame_phase=0.0):
    """Crescent-topped staff with a psychic orb.  Returns (top, grip_pt, orb_centre)."""
    bx, by = bottom
    up = tilt - 90.0
    top = polar(bottom, up, length)
    C = (top[0] + math.sin(math.radians(tilt)) * 2.2, top[1] - 3.4)

    # glow behind the head
    if glow > 0:
        cv.glow(C[0], C[1], 12.0 * orb_scale, BLUE_GLOW, int(min(120, 74 * glow)))

    # shaft (dark crimson lacquer with gold bands)
    shaft_a = bottom
    shaft_b = polar(bottom, up, length - 1.6)
    cv.capsule(shaft_a, shaft_b, 1.55, 1.3, TS_RED_D, OUT, 1.1)
    left = up - 90.0
    hl_a = polar(polar(bottom, left, 0.62), up, 4.0)
    hl_b = polar(polar(bottom, left, 0.62), up, length - 6.0)
    cv.line([hl_a, hl_b], TS_RED, 0.55)
    for t in (0.07, 0.27, 0.5, 0.72, 0.93):
        c = polar(bottom, up, length * t)
        cv.capsule(polar(c, up + 90, 1.85), polar(c, up - 90, 1.85), 0.62, 0.62, TS_GOLD, OUT, 0.7)
        cv.line([polar(c, up + 90, 1.5), polar(c, left, 0.8)], TS_GOLD_L, 0.45)
    # ferrule
    cv.capsule(polar(bottom, up, -1.8), polar(bottom, up, 2.4), 1.75, 1.6, TS_GOLD, OUT, 1.0)
    cv.circle(*polar(bottom, up, 2.6), 0.7, TS_GOLD_L, None)

    # collar under the cradle
    col_c = polar(C, 90, 5.4)
    cv.capsule(polar(col_c, 0, 2.4), polar(col_c, 180, 2.4), 1.15, 1.15, TS_GOLD, OUT, 0.95)
    cv.line([polar(col_c, 0, 1.8), polar(col_c, 180, 1.8)], TS_GOLD_L, 0.5)

    # crescent cradle opening upward
    cradle = arc_pts(C[0], C[1], 5.7, 5.7, 166, 14, 16)
    cv.polyline_outlined(cradle, TS_GOLD, 1.55, OUT, 0.75)
    cv.line(arc_pts(C[0], C[1], 5.05, 5.05, 148, 96, 6), TS_GOLD_L, 0.5)
    cv.line(arc_pts(C[0], C[1], 5.05, 5.05, 84, 48, 5), TS_GOLD_D, 0.5)
    cv.circle(cradle[0][0], cradle[0][1], 1.3, TS_GOLD_L, OUT, 0.85)
    cv.circle(cradle[-1][0], cradle[-1][1], 1.3, TS_GOLD_L, OUT, 0.85)
    cv.circle(cradle[0][0] - 0.3, cradle[0][1] - 0.3, 0.45, "#fff8dc", None)
    cv.circle(cradle[-1][0] - 0.3, cradle[-1][1] - 0.3, 0.45, "#fff8dc", None)

    # psychic orb nested in the cradle
    r = 2.65 * orb_scale
    cv.circle(C[0], C[1], r, PSI_FIRE_D, OUT, 0.95)
    cv.circle(C[0], C[1], r * 0.82, PSI_FIRE, None)
    cv.circle(C[0] - r * 0.10, C[1] - r * 0.10, r * 0.56, PSI_FIRE_M, None)
    cv.circle(C[0] - r * 0.16, C[1] - r * 0.18, r * 0.34, PSI_FIRE_L, None)
    cv.circle(C[0] - r * 0.2, C[1] - r * 0.22, r * 0.16, WHITE, None)

    # flame tongues rising from the orb
    if flame_size > 0:
        fs = flame_size
        for off, hh, ww, col, ol in ((-1.5, 4.9, 1.35, PSI_FIRE_D, OUT), (1.5, 5.2, 1.35, PSI_FIRE_D, OUT),
                                     (0.0, 6.6, 1.75, PSI_FIRE, OUT)):
            bx_ = C[0] + off
            by_ = C[1] - r * 0.55
            tipx = bx_ + 0.55 + 0.45 * math.sin(flame_phase + off * 0.7)
            tipy = by_ - hh * fs * (1.0 + 0.08 * math.sin(flame_phase * 1.7 + off))
            _leaf(cv, (bx_, by_), (tipx, tipy), ww * (0.55 + 0.45 * fs), col, ol, 1.0)
        _leaf(cv, (C[0] + 0.1, C[1] - r * 0.45), (C[0] + 0.5 + 0.3 * math.sin(flame_phase), C[1] - r * 0.5 - 4.6 * fs), 1.1 * fs, PSI_FIRE_M, None)
        _leaf(cv, (C[0] + 0.1, C[1] - r * 0.35), (C[0] + 0.4, C[1] - r * 0.4 - 3.0 * fs), 0.68 * fs, PSI_FIRE_L, None)
        # motes
        for k, (mx, my, mr) in enumerate([(C[0] + 4.2, C[1] - 8.6 * fs, 1.05), (C[0] - 3.6, C[1] - 9.8 * fs, 0.85)]):
            spark(cv, mx + 0.4 * math.sin(flame_phase + k), my, mr, PSI_FIRE_L, WHITE, outline=None)

    grip = polar(bottom, up, length * 0.48)
    return top, grip, C


def draw_open_palm(cv: Canvas, hand, angle=0.0, near=False, glow=0.0):
    """Open gauntlet palm facing up-forward; `angle` rotates the fingers."""
    c = shade_cols(near)

    def P(x, y):
        rx, ry = rot(x, y, angle)
        return (hand[0] + rx, hand[1] + ry)

    # fingers spreading up-forward
    for (x0, y0), (x1, y1), r0, r1 in (((0.8, -1.6), (3.5, -4.0), 1.05, 0.7), ((1.4, -0.6), (4.7, -1.9), 1.1, 0.7),
                                        ((1.4, 0.6), (4.6, 0.9), 1.05, 0.68), ((0.4, 1.6), (3.0, 3.6), 0.95, 0.64)):
        cv.capsule(P(x0, y0), P(x1, y1), r0, r1, c["glove"], OUT, 1.05, n=12)
        cv.line([P(x0 + 0.3, y0 - 0.25), P(x1 - 0.4, y1 - 0.25)], c["glove_l"], 0.5)
    # thumb
    cv.capsule(P(-0.6, -1.6), P(0.9, -3.7), 1.0, 0.7, c["glove"], OUT, 1.05, n=12)
    # palm
    cv.ellipse(hand[0], hand[1], 2.95, 2.8, c["glove"], OUT, 1.2, deg=angle)
    hl = P(-0.55, -0.65)
    cv.ellipse(hl[0], hl[1], 1.65, 1.2, c["glove_l"], None, deg=angle)
    # gold palm plate with a glowing rune
    pc = P(0.55, 0.25)
    cv.circle(pc[0], pc[1], 1.6, c["trim"], OUT, 0.78)
    if glow > 0.2:
        cv.circle(pc[0], pc[1], 0.86, CYAN, None)
        cv.circle(pc[0] - 0.16, pc[1] - 0.16, 0.36, CYAN_L, None)
    else:
        cv.circle(pc[0], pc[1], 0.8, c["trim_d"], None)


# ---------------------------------------------------------------------------
# Main draw
# ---------------------------------------------------------------------------
def draw_ts_sorcerer(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    cape_sway = pose.get("cape_sway", 0.0)
    cape_lift = pose.get("cape_lift", 0.0)
    robe_sway = pose.get("robe_sway", 0.0)
    robe_front = pose.get("robe_front", 0.0)
    robe_flare = pose.get("robe_flare", 0.0)
    staff_bottom = pose.get("staff_bottom", (50.8, 62.8))
    staff_tilt = pose.get("staff_tilt", 1.5)
    staff_glow = pose.get("staff_glow", 1.0)
    orb_scale = pose.get("orb_scale", 1.0)
    staff_flame = pose.get("staff_flame", 0.82)
    staff_phase = pose.get("staff_phase", 0.0)
    far_hand = pose.get("far_hand", (19.6, 38.8))
    palm_angle = pose.get("palm_angle", -8.0)
    flame_size = pose.get("flame_size", 0.92)
    flame_phase = pose.get("flame_phase", 0.0)
    flame_glow = pose.get("flame_glow", 0.9)
    flame_dx = pose.get("flame_dx", 0.0)
    flame_dy = pose.get("flame_dy", 0.0)
    eye_glow = pose.get("eye_glow", 1.0)
    emblem_glow = pose.get("emblem_glow", eye_glow)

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

    # behind-character FX
    if pose.get("slash"):
        for sl in pose["slash"]:
            slash_arc(cv, sl["cx"], sl["cy"], sl["rx"], sl["ry"], sl["a0"], sl["a1"],
                      width=sl.get("w", 3.4), deg=sl.get("deg", 0.0),
                      color=sl.get("color", PSI_FIRE), core=sl.get("core", WHITE))
    if pose.get("back_glow"):
        g = pose["back_glow"]
        cv.glow(g[0], g[1], g[2], g[3] if len(g) > 3 else BLUE_GLOW, g[4] if len(g) > 4 else 80)

    pelvis = (31.0 + bx, 45.8 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # cape behind everything
    draw_sorc_cape(cv, pelvis, lean, cape_sway, cape_lift)

    # boots peeking under the hem, then the long robe
    draw_ts_boot(cv, (30.2 + bx * 0.6, 60.5), 0.0, False)
    draw_ts_boot(cv, (37.2 + bx * 0.6, 60.5), 0.0, True)
    draw_sorc_robe(cv, pelvis, lean, robe_sway, robe_front, robe_flare, emblem_glow=emblem_glow)

    # torso (cuirass, stole, medallion, belt) - no tabard, robe replaces it
    draw_ts_torso(cv, pelvis, lean, 0.0, sash=True, emblem_glow=emblem_glow, tabard=False)

    # head - horned helmet
    hc = T(4.8, -23.0)
    hc = (hc[0] + pose.get("head_dx", 0.0), hc[1] + head_nod)
    draw_ts_helmet(cv, hc, tilt=head_tilt + lean * 0.55, eye_glow=eye_glow, crest_sway=pose.get("crest_sway", 0.0), hs=1.08, horns=True)

    # staff (shaft + crescent head + orb + flames)
    sb = (staff_bottom[0] + bx, staff_bottom[1])
    top, grip, C = draw_sorc_staff(cv, sb, tilt=staff_tilt, length=pose.get("staff_len", 41.5), glow=staff_glow,
                                   orb_scale=orb_scale, flame_size=staff_flame, flame_phase=staff_phase)

    # near arm (staff arm) + gauntlet + pauldron
    near_sh = T(8.2, -11.0)
    draw_ts_arm(cv, near_sh, grip, near=True, bend=pose.get("near_bend", 1), l1=7.5, l2=7.5, fist=False)
    draw_ts_fist(cv, grip, near=True, r=2.85)
    ts_pauldron(cv, near_sh[0] + 0.1, near_sh[1] - 0.6, 5.5, 5.0, deg=lean + pose.get("pauldron_deg", -8.0), gem=True)

    # far arm + open palm + hovering psychic flame
    far_sh = T(-5.8, -9.8)
    fh = (far_hand[0] + bx, far_hand[1] + bob)
    draw_ts_arm(cv, far_sh, fh, near=False, bend=pose.get("far_bend", 1), l1=6.2, l2=6.2, fist=False)
    draw_open_palm(cv, fh, angle=palm_angle, near=False, glow=flame_glow)
    if flame_size > 0:
        fp = vadd(fh, rot(1.2, -2.7, palm_angle))
        psi_flame(cv, fp[0] + flame_dx, fp[1] + flame_dy, size=flame_size, phase=flame_phase, glow=flame_glow)

    # launched psychic fireballs (rig space)
    for ob in pose.get("orbs", []):
        psi_orb(cv, ob["x"] + bx, ob["y"], ob["r"], trail=ob.get("trail", 0.0), flick=ob.get("flick", 0.0), glow=ob.get("glow", 1.0))

    # screen-space FX (rune rings, sparks, motes)
    draw_screen_fx(cv, pose.get("screen_fx"))


# ---------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------
def idle_poses():
    poses = []
    bob = [0.0, -0.45, -0.95, -0.35]
    lift = [0.0, 0.3, 0.7, 0.2]
    for i in range(4):
        poses.append(dict(
            bob=bob[i], lean=[0.0, -0.8, -1.5, -0.5][i],
            cape_sway=[0.0, 0.5, 1.05, 0.35][i], cape_lift=[0.0, 0.15, 0.38, 0.1][i],
            robe_sway=[0.0, 0.3, 0.62, 0.2][i], robe_front=[0.0, 0.22, 0.45, 0.15][i],
            staff_bottom=(50.8 + [0.0, 0.08, 0.16, 0.04][i], 62.8),
            staff_tilt=1.5 + [0.0, 0.9, 1.8, 0.6][i],
            staff_glow=[0.95, 1.05, 1.18, 1.0][i], orb_scale=[1.0, 1.05, 1.12, 1.02][i],
            staff_flame=[0.8, 0.86, 0.94, 0.82][i], staff_phase=i * 1.5 + 0.4,
            far_hand=(19.6 + [0.0, 0.15, 0.32, 0.1][i], 38.8 - 0.6 * lift[i]),
            palm_angle=-8.0 + [0.0, 0.8, 1.6, 0.5][i],
            flame_size=[0.9, 0.97, 1.06, 0.94][i], flame_phase=i * 1.5, flame_glow=[0.85, 0.95, 1.05, 0.9][i],
            flame_dy=-0.4 * lift[i],
            head_tilt=[0.0, -1.1, -2.0, -0.7][i], head_nod=[0.0, 0.22, 0.0, 0.22][i],
            crest_sway=[0.0, 0.2, 0.4, 0.14][i],
            eye_glow=[1.0, 1.1, 1.22, 1.04][i],
        ))
    return poses


def attack_poses():
    poses = []
    # f0: gather power - palm lifts high, flame & rune ring swell, staff draws back
    poses.append(dict(
        bx=-1.0, bob=0.2, lean=-5.5,
        cape_sway=-1.6, cape_lift=0.9, robe_sway=-1.0, robe_front=-1.0, robe_flare=0.4,
        staff_bottom=(48.8, 61.4), staff_tilt=-5.0, staff_glow=1.3, orb_scale=1.12, staff_flame=0.95, staff_phase=0.6,
        far_hand=(19.4, 33.2), palm_angle=-14.0, flame_size=1.14, flame_phase=0.5, flame_glow=1.15,
        head_tilt=3.5, head_nod=-0.4, crest_sway=-0.4, eye_glow=1.35, emblem_glow=1.3,
        back_glow=(25.0, 29.0, 14.0),
        screen_fx=[("ring", 21.2, 28.8, 9.0, PSI_FIRE, 1.2, 110, 0.0),
                   ("spark", 30.6, 16.6, 1.5, PSI_FIRE_L, 15)],
    ))
    # f1: raise staff & charge - staff swings up-forward, flame grows, energy arc builds
    poses.append(dict(
        bx=0.4, bob=-1.0, lean=3.0,
        cape_sway=1.6, cape_lift=1.3, robe_sway=1.2, robe_front=1.4, robe_flare=0.2,
        staff_bottom=(48.4, 59.6), staff_tilt=9.0, staff_glow=1.5, orb_scale=1.28, staff_flame=1.0, staff_phase=1.5,
        far_hand=(25.4, 30.6), palm_angle=4.0, flame_size=1.3, flame_phase=1.7, flame_glow=1.2,
        head_tilt=-3.0, head_nod=0.3, crest_sway=0.6, eye_glow=1.45, emblem_glow=1.4,
        back_glow=(32.0, 27.0, 16.0),
        slash=[dict(cx=36.0, cy=30.5, rx=25.0, ry=25.0, a0=-150, a1=-62, w=3.2, color=PSI_FIRE, core=WHITE)],
        screen_fx=[("ring", 26.6, 26.8, 10.4, PSI_FIRE, 1.35, 120, 22.0),
                   ("spark", 40.6, 13.6, 1.6, PSI_FIRE_L, 10), ("spark", 36.6, 12.4, 1.2, WHITE, 20)],
    ))
    # f2: release! both hands thrust forward, a comet fireball leaps toward the enemy
    poses.append(dict(
        bx=1.8, bob=0.5, lean=10.0,
        cape_sway=3.2, cape_lift=1.9, robe_sway=2.4, robe_front=2.8, robe_flare=0.3,
        staff_bottom=(42.2, 62.4), staff_tilt=15.0, staff_glow=1.35, orb_scale=1.05, staff_flame=0.86, staff_phase=2.6,
        far_hand=(34.8, 34.2), palm_angle=16.0, flame_size=0.0, flame_glow=0.15,
        head_tilt=-6.0, head_nod=0.8, crest_sway=1.0, eye_glow=1.5, emblem_glow=1.45,
        back_glow=(38.0, 29.0, 17.0),
        orbs=[dict(x=50.4, y=35.2, r=5.3, trail=1.0, flick=0.3, glow=1.2)],
        screen_fx=[("ring", 38.2, 35.6, 6.8, PSI_FIRE, 1.3, 110, 44.0),
                   ("spark", 58.2, 25.6, 1.9, PSI_FIRE_L, 15), ("spark", 58.6, 45.0, 1.6, PSI_FIRE, 30),
                   ("spark", 53.2, 22.2, 1.3, WHITE, 10), ("spark", 55.6, 47.4, 1.4, PSI_FIRE_L, 25)],
    ))
    # f3: follow-through - arms stay extended, the fireball flies on & breaks into embers
    poses.append(dict(
        bx=0.8, bob=0.6, lean=4.5,
        cape_sway=1.5, cape_lift=0.8, robe_sway=1.1, robe_front=1.1, robe_flare=0.1,
        staff_bottom=(45.8, 62.6), staff_tilt=6.0, staff_glow=1.1, orb_scale=0.92, staff_flame=0.8, staff_phase=4.0,
        far_hand=(31.0, 36.2), palm_angle=8.0, flame_size=0.52, flame_phase=4.0, flame_glow=0.7,
        head_tilt=-1.5, head_nod=0.4, crest_sway=0.3, eye_glow=1.2, emblem_glow=1.15,
        orbs=[dict(x=55.0, y=34.6, r=3.3, trail=0.86, flick=0.7, glow=0.9)],
        screen_fx=[("ring", 33.6, 35.2, 5.0, PSI_FIRE, 1.1, 90, 60.0),
                   ("spark", 59.2, 28.2, 1.6, PSI_FIRE_L, 20), ("spark", 60.0, 40.8, 1.3, PSI_FIRE, 15),
                   ("spark", 56.2, 24.6, 1.2, WHITE, 10), ("spark", 50.0, 44.8, 1.2, PSI_FIRE_L, 25)],
    ))
    return poses


def render(poses):
    return render_strip(poses, draw_ts_sorcerer)


if __name__ == "__main__":
    from PIL import ImageDraw
    strips = {
        "idle": render(idle_poses()),
        "attack": render(attack_poses()),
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
    sheet.save("_debug_ts_sorcerer.png")
    print("saved", sheet.size)
