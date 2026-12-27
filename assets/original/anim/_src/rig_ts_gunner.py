"""Thousand Sons gunner (ts_gunner) - 64x64 art grid -> 128x128 cell.

Tower-standing rubric marine in crimson/gold armour with the tall pointed
helmet, holding a crimson-cased bolter.  Faces RIGHT.
Poses: idle 4 (at-ready across the chest) / attack 4 (shoulder + aim -> fire,
muzzle flash & recoil kick -> recoil peak with smoke & brass -> settle).
"""
from __future__ import annotations

import math
from ts_parts import *

FIT_SCALE = 0.92
GUN_SC = 0.88


def draw_ts_gunner(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (1.5, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (-1.6, 0.0, 0.0))
    gun_hand = pose.get("gun_hand", (37.0, 41.6))
    g_ang = pose.get("gun_ang", 6.0)
    g_sc = pose.get("gun_scale", GUN_SC)
    recoil = pose.get("gun_recoil", 0.0)
    flash = pose.get("gun_flash", 0.0)
    cape_sway = pose.get("cape_sway", 0.0)
    cape_lift = pose.get("cape_lift", 0.0)
    tab_sway = pose.get("tab_sway", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    eye_glow = pose.get("eye_glow", 1.0)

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
        cv.glow(g[0], g[1], g[2], g[3] if len(g) > 3 else BLUE_GLOW, g[4] if len(g) > 4 else 70)

    pelvis = (31.3 + bx, 46.0 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # cape behind
    draw_ts_cape(cv, pelvis, lean, cape_sway, cape_lift, length=pose.get("cape_len", 12.8))

    # far leg
    draw_ts_leg(cv, T(-2.2, 0.0), (29.0 + far_dx + bx * 0.4, ANKLE_Y - far_lift), far_pitch, near=False, knee_bend=-1)
    # torso + tabard
    draw_ts_torso(cv, pelvis, lean, tab_sway, emblem_glow=eye_glow)
    # near leg
    draw_ts_leg(cv, T(2.2, -0.2), (36.0 + near_dx + bx * 0.4, ANKLE_Y - near_lift), near_pitch, near=True, knee_bend=-1)

    # head / tall pointed helmet
    hc = T(4.8, -23.0)
    hc = (hc[0] + pose.get("head_dx", 0.0), hc[1] + head_nod)
    draw_ts_helmet(cv, hc, tilt=head_tilt + lean * 0.55, eye_glow=eye_glow, crest_sway=pose.get("crest_sway", 0.0), hs=1.08)

    # ---- bolter geometry ----
    g0 = (gun_hand[0] + bx, gun_hand[1] + bob)
    rdir = vdir(g_ang)
    ghand_eff = (g0[0] - rdir[0] * recoil, g0[1] - rdir[1] * recoil)
    grip_pt = vadd(ghand_eff, rot(0.8 * g_sc, 2.4 * g_sc, g_ang))
    fore_pt = vadd(ghand_eff, rot(13.0 * g_sc, 4.1 * g_sc, g_ang))

    two_hand = pose.get("two_hand", True)
    far_sh = T(3.0, -10.4)
    if two_hand:
        # far arm (support) reaching to the fore-grip, drawn before the gun
        draw_ts_arm(cv, far_sh, fore_pt, near=False, bend=pose.get("far_bend", 1), l1=8.8, l2=8.6, fist=False)
    else:
        # free far hand resting on the hip, drawn before the gun
        far_hand = pose.get("far_hand", (29.6, 44.2))
        draw_ts_arm(cv, far_sh, (far_hand[0] + bx, far_hand[1] + bob), near=False, bend=pose.get("far_bend", 1), l1=6.2, l2=6.2, fist=True)

    # gun (+ muzzle flash)
    draw_bolter(cv, ghand_eff, g_ang, scale=g_sc, recoil=recoil, flash=flash, seed=pose.get("flash_seed", 1))
    if two_hand:
        # far glove on the fore-grip
        draw_ts_fist(cv, fore_pt, near=False, r=2.55, angle=g_ang)

    # near arm to the trigger grip (glove drawn by the arm), then the big pauldron
    near_sh = T(8.4, -10.8)
    draw_ts_arm(cv, near_sh, grip_pt, near=True, bend=pose.get("near_bend", -1), fist=True)
    ts_pauldron(cv, near_sh[0] + 0.1, near_sh[1] - 0.6, 5.6, 5.1, deg=lean + pose.get("pauldron_deg", -8.0))

    # screen-space FX
    draw_screen_fx(cv, pose.get("screen_fx"))


# ---------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------
def idle_poses():
    poses = []
    bob = [0.0, -0.45, -0.95, -0.35]
    for i in range(4):
        poses.append(dict(
            bob=bob[i], lean=[0.0, -0.9, -1.7, -0.6][i],
            near=(1.5, 0.0, 0.0), far=(-1.6, 0.0, 0.0),
            two_hand=False, far_hand=(29.8 + 0.15 * [0.0, 1.0, 2.0, 0.7][i], 44.2 - 0.4 * [0.0, 1.0, 2.0, 0.7][i]),
            gun_hand=(37.0 + [0.0, 0.1, 0.22, 0.08][i], 41.6 + 0.6 * bob[i]),
            gun_ang=6.0 + [0.0, 1.2, 2.2, 0.8][i], gun_scale=0.95,
            cape_sway=[0.0, 0.5, 1.05, 0.35][i], cape_lift=[0.0, 0.15, 0.35, 0.1][i],
            tab_sway=[0.0, 0.4, 0.8, 0.25][i],
            head_tilt=[0.0, -1.2, -2.2, -0.8][i], head_nod=[0.0, 0.22, 0.0, 0.22][i],
            crest_sway=[0.0, 0.22, 0.45, 0.15][i],
            eye_glow=[1.0, 1.1, 1.22, 1.04][i],
        ))
    return poses


def attack_poses():
    poses = []
    # f0: shoulder the bolter, lean in, aim down the sight
    poses.append(dict(
        bx=-0.4, bob=0.9, lean=5.5,
        near=(2.4, 0.0, 0.0), far=(-2.6, 0.0, 0.0),
        gun_hand=(34.2, 40.2), gun_ang=-4.0, gun_recoil=0.0, gun_flash=0.0, gun_scale=GUN_SC,
        cape_sway=-1.0, cape_lift=0.5, tab_sway=-1.0,
        head_tilt=-2.5, head_nod=0.5, crest_sway=-0.3, eye_glow=1.3,
        screen_fx=[("spark", 40.8, 35.8, 1.6, CYAN_L, 0)],
    ))
    # f1: FIRE! full muzzle flash, bolter kicks back
    poses.append(dict(
        bx=-0.7, bob=0.8, lean=1.5,
        near=(1.6, 0.0, 0.0), far=(-3.0, 0.0, 0.0),
        gun_hand=(33.8, 39.4), gun_ang=-8.0, gun_recoil=1.6, gun_flash=1.0, gun_scale=GUN_SC, flash_seed=3,
        cape_sway=-1.3, cape_lift=0.8, tab_sway=-1.2,
        head_tilt=2.5, head_nod=0.2, crest_sway=0.5, eye_glow=1.4,
        screen_fx=[("spark", 57.2, 29.6, 2.0, FIRE_L, 15), ("spark", 58.6, 43.4, 1.5, FIRE, 30),
                   ("shell", 44.8, 31.8, 20)],
    ))
    # f2: recoil peak - barrel climbs, smoke & casing fly
    poses.append(dict(
        bx=-2.2, bob=0.5, lean=-7.5, fit_ox=2.4,
        near=(-0.4, 1.0, 0.0), far=(-3.8, 0.0, 0.0),
        gun_hand=(35.0, 37.8), gun_ang=-22.0, gun_recoil=3.2, gun_flash=0.4, gun_scale=GUN_SC, flash_seed=5,
        cape_sway=-1.7, cape_lift=1.2, tab_sway=-1.5,
        head_tilt=7.0, head_nod=-0.4, crest_sway=0.9, eye_glow=1.25,
        screen_fx=[("puff", 52.6, 23.0, 3.0, IVORY_D), ("puff", 56.8, 18.6, 2.2, IVORY), ("puff", 48.4, 18.0, 1.8, TS_STEEL_L),
                   ("shell", 50.4, 28.0, 45), ("spark", 60.0, 21.0, 1.5, FIRE_L, 20)],
    ))
    # f3: settle back on target, thin smoke curling from the muzzle
    poses.append(dict(
        bx=-0.3, bob=1.0, lean=4.5,
        near=(1.8, 0.0, 0.0), far=(-2.2, 0.0, 0.0),
        gun_hand=(35.0, 40.6), gun_ang=-4.0, gun_recoil=0.4, gun_flash=0.0, gun_scale=GUN_SC,
        cape_sway=-0.9, cape_lift=0.4, tab_sway=-0.8,
        head_tilt=-2.0, head_nod=0.42, crest_sway=-0.2, eye_glow=1.15,
        screen_fx=[("puff", 58.6, 36.6, 2.0, IVORY_D), ("puff", 60.6, 32.8, 1.4, TS_STEEL_L)],
    ))
    return poses


def render(poses):
    return render_strip(poses, draw_ts_gunner)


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
    sheet.save("_debug_ts_gunner.png")
    print("saved", sheet.size)
