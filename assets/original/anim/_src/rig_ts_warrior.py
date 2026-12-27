"""Thousand Sons warrior (ts_warrior) - 64x64 art grid -> 128x128 cell.

Crimson/gold power armour, tall pointed red-gold helmet with cyan eye slits,
ivory tabard, short crimson cape and a glowing khopesh.  Faces RIGHT.
Poses: idle 4 / walk 6 / attack 4 (khopesh slash with golden arc) / death 5.
"""
from __future__ import annotations

import math
from ts_parts import *

FIT_SCALE = 0.92


def draw_ts_warrior(cv: Canvas, pose: dict):
    bx = pose.get("bx", 0.0)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    head_tilt = pose.get("head_tilt", 0.0)
    near_dx, near_lift, near_pitch = pose.get("near", (1.4, 0.0, 0.0))
    far_dx, far_lift, far_pitch = pose.get("far", (-1.6, 0.0, 0.0))
    hand = pose.get("hand", (44.3, 42.2))
    far_hand = pose.get("far_hand", (25.5, 43.0))
    sword_ang = pose.get("sword_ang", -58.0)
    cape_sway = pose.get("cape_sway", 0.0)
    cape_lift = pose.get("cape_lift", 0.0)
    tab_sway = pose.get("tab_sway", 0.0)
    head_nod = pose.get("head_nod", 0.0)
    sword_glow = pose.get("sword_glow", 0.65)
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

    pelvis = (31.3 + bx, 46.0 + bob)

    def T(x, y):
        rx, ry = rot(x, y, lean)
        return (pelvis[0] + rx, pelvis[1] + ry)

    # ---------- cape behind everything ----------
    draw_ts_cape(cv, pelvis, lean, cape_sway, cape_lift, length=pose.get("cape_len", 13.6))

    # ---------- far leg ----------
    far_hip = T(-2.2, 0.0)
    far_ankle = (29.0 + far_dx + bx * 0.4, ANKLE_Y - far_lift)
    draw_ts_leg(cv, far_hip, far_ankle, far_pitch, near=False, knee_bend=-1)

    # ---------- torso + tabard ----------
    draw_ts_torso(cv, pelvis, lean, tab_sway, emblem_glow=emblem_glow)

    # ---------- near leg ----------
    near_hip = T(2.2, -0.2)
    near_ankle = (36.0 + near_dx + bx * 0.4, ANKLE_Y - near_lift)
    draw_ts_leg(cv, near_hip, near_ankle, near_pitch, near=True, knee_bend=-1)

    # ---------- head / tall pointed helmet ----------
    hc = T(4.8, -23.0)
    hc = (hc[0] + pose.get("head_dx", 0.0), hc[1] + head_nod)
    draw_ts_helmet(cv, hc, tilt=head_tilt + lean * 0.55, eye_glow=eye_glow, crest_sway=pose.get("crest_sway", 0.0), hs=1.08)

    # ---------- far arm ----------
    far_sh = T(-5.2, -10.4)
    fh = (far_hand[0] + bx, far_hand[1] + bob)
    draw_ts_arm(cv, far_sh, fh, near=False, bend=pose.get("far_bend", 1), fist=True)

    # ---------- khopesh ----------
    hx_, hy_ = hand[0] + bx, hand[1] + bob
    if pose.get("show_sword", True):
        draw_khopesh(cv, (hx_, hy_), sword_ang, length=pose.get("sword_len", 24.6), glow=sword_glow)

    # ---------- near arm + pauldron ----------
    near_sh = T(8.4, -10.8)
    draw_ts_arm(cv, near_sh, (hx_, hy_), near=True, bend=pose.get("near_bend", 1), fist=False)
    ts_pauldron(cv, near_sh[0] + 0.1, near_sh[1] - 0.6, 5.6, 5.1, deg=lean + pose.get("pauldron_deg", -8.0))

    # ---------- screen-space FX ----------
    draw_screen_fx(cv, pose.get("screen_fx"))


# ---------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------
def idle_poses():
    poses = []
    bob = [0.0, -0.45, -0.95, -0.35]
    lift_sh = [0.0, 0.3, 0.7, 0.2]
    for i in range(4):
        poses.append(dict(
            bob=bob[i], lean=[0.0, -1.0, -1.9, -0.7][i],
            near=(1.5, 0.0, 0.0), far=(-1.6, 0.0, 0.0),
            hand=(44.3, 42.2 - lift_sh[i] * 1.1), far_hand=(29.8 + 0.2 * (i == 2), 44.2 - 0.5 * lift_sh[i]),
            far_bend=1, sword_ang=-58.0 + [0.0, 1.8, 3.4, 1.1][i],
            cape_sway=[0.0, 0.55, 1.15, 0.4][i], cape_lift=[0.0, 0.15, 0.4, 0.1][i],
            tab_sway=[0.0, 0.45, 0.9, 0.3][i],
            head_tilt=[0.0, -1.2, -2.2, -0.8][i], head_nod=[0.0, 0.25, 0.0, 0.25][i],
            crest_sway=[0.0, 0.25, 0.5, 0.18][i],
            sword_glow=[0.62, 0.7, 0.8, 0.66][i],
            eye_glow=[1.0, 1.1, 1.22, 1.04][i],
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
    arm_sw = [-3.2, -1.6, 0.8, 3.4, 1.8, -0.6]     # + = sword arm forward / up
    poses = []
    for i in range(6):
        s = arm_sw[i]
        poses.append(dict(
            bob=bob[i], lean=lean[i],
            near=(near_dx[i], near_lift[i], near_pitch[i]),
            far=(far_dx[i], far_lift[i], far_pitch[i]),
            hand=(43.6 + 0.42 * s, 41.4 - 1.4 * s - 0.3 * bob[i]),
            far_hand=(29.6 - 1.1 * s, 44.2 - 1.3 * s),
            far_bend=1,
            sword_ang=-58.0 + 4.8 * s + [0, 3, -4, 0, 3, -4][i],
            cape_sway=[-2.2, -1.5, -0.2, 2.0, 1.4, 0.3][i], cape_lift=[0.9, 0.5, 0.1, 0.6, 0.3, 0.0][i],
            cape_len=15.4,
            tab_sway=[-1.8, -1.2, 0.0, 1.8, 1.2, 0.0][i],
            head_tilt=[-2.0, -1.0, -2.8, -2.0, -1.0, -2.8][i],
            head_nod=[0.2, 0.6, 0.0, 0.2, 0.6, 0.0][i],
            crest_sway=[-0.5, -0.3, 0.0, 0.5, 0.3, 0.0][i],
            sword_glow=0.68,
            eye_glow=1.05,
        ))
    return poses


def attack_poses():
    poses = []
    # f0: coil back - khopesh raised high behind the shoulder, weight on back foot
    poses.append(dict(
        bx=-1.1, bob=0.9, lean=-7.0, fit_ox=1.4,
        near=(-2.4, 0.0, 0.0), far=(-4.0, 0.0, 8.0),
        hand=(32.2, 28.8), far_hand=(28.8, 41.0), far_bend=1,
        sword_ang=-144.0, show_sword=True, sword_glow=0.95, sword_len=24.6,
        cape_sway=-1.4, cape_lift=0.8, tab_sway=-1.2,
        head_tilt=4.0, head_nod=-0.6, crest_sway=-0.6, eye_glow=1.25,
        slash=[dict(cx=39.0, cy=33.0, rx=21.0, ry=22.0, a0=-178, a1=-140, w=2.4, color=FIRE, core=FIRE_L)],
    ))
    # f1: overhead swing - blade leading, body drives forward, golden arc builds
    poses.append(dict(
        bx=1.2, bob=-0.9, lean=7.5,
        near=(5.0, 0.0, -6.0), far=(-4.2, 0.8, 14.0),
        hand=(39.6, 24.2), far_hand=(24.4, 45.2), far_bend=1,
        sword_ang=-46.0, show_sword=True, sword_glow=1.1, sword_len=24.6,
        cape_sway=2.4, cape_lift=1.3, tab_sway=2.6,
        head_tilt=-4.0, head_nod=0.4, crest_sway=0.9, eye_glow=1.35,
        slash=[dict(cx=41.0, cy=35.5, rx=21.5, ry=26.0, a0=-132, a1=-46, w=4.2, color=FIRE_L, core=WHITE)],
    ))
    # f2: cleave down-forward, deep lunge, big arc + impact sparks
    poses.append(dict(
        bx=2.6, bob=1.3, lean=13.0,
        near=(6.2, 0.0, 0.0), far=(-5.0, 0.6, 16.0),
        hand=(45.6, 38.4), far_hand=(23.2, 46.0), far_bend=1,
        sword_ang=40.0, show_sword=True, sword_glow=1.2, sword_len=24.6,
        cape_sway=3.0, cape_lift=1.9, tab_sway=3.2,
        head_tilt=-8.0, head_nod=1.0, crest_sway=1.2, eye_glow=1.4,
        slash=[dict(cx=41.5, cy=35.5, rx=20.5, ry=24.5, a0=-84, a1=44, w=4.8, color=FIRE_L, core=WHITE)],
        screen_fx=[("spark", 59.5, 52.0, 2.6, FIRE_L, 10), ("spark", 55.0, 57.5, 1.8, FIRE_L, 30),
                   ("spark", 61.5, 44.0, 1.7, FIRE, 15), ("spark", 52.5, 50.5, 1.4, CYAN_L, 20)],
    ))
    # f3: follow-through / recover, blade low forward, arc fading
    poses.append(dict(
        bx=0.8, bob=0.6, lean=5.0,
        near=(3.0, 0.0, 0.0), far=(-3.0, 0.0, 4.0),
        hand=(41.0, 41.8), far_hand=(25.2, 44.0), far_bend=1,
        sword_ang=20.0, show_sword=True, sword_glow=0.85, sword_len=22.8,
        cape_sway=1.3, cape_lift=0.7, tab_sway=1.2,
        head_tilt=-2.0, head_nod=0.4, crest_sway=0.5, eye_glow=1.15,
        slash=[dict(cx=41.5, cy=36.5, rx=19.5, ry=22.5, a0=-6, a1=50, w=2.4, color=FIRE, core=FIRE_L)],
        screen_fx=[("spark", 58.0, 48.5, 1.5, FIRE_L, 20), ("spark", 61.0, 41.0, 1.2, FIRE, 15)],
    ))
    return poses


def death_poses():
    poses = []
    # f0: hit from the front - body snaps back, sword arm thrown up
    poses.append(dict(
        bx=-0.7, bob=0.4, lean=-11.5, fit_ox=2.2,
        near=(0.6, 1.2, 0.0), far=(-3.2, 0.0, 0.0),
        hand=(46.4, 31.8), far_hand=(21.8, 38.6), far_bend=1,
        sword_ang=-48.0, sword_glow=0.9,
        cape_sway=-1.6, cape_lift=1.2, tab_sway=-1.4,
        head_tilt=12.0, head_nod=-0.5, crest_sway=-0.9, eye_glow=0.9,
        screen_fx=[("hit", 51.0, 33.2, 5.2), ("spark", 57.5, 25.0, 1.8, FIRE_L, 15), ("spark", 57.0, 42.0, 1.5, CYAN_L, 25)],
    ))
    # f1: knees buckle, sword arm drops, body sags backwards
    poses.append(dict(
        bx=-1.4, bob=5.2, lean=-14.5, fit_ox=2.9,
        near=(-0.2, 0.0, 0.0), far=(-5.2, 0.0, 0.0),
        hand=(38.6, 42.8), far_hand=(22.4, 48.8), far_bend=1,
        sword_ang=-104.0, sword_glow=0.6,
        cape_sway=-1.0, cape_lift=0.4, tab_sway=-1.2,
        head_tilt=14.0, head_nod=1.6, crest_sway=-0.5, eye_glow=0.65,
        screen_fx=[("hit", 47.5, 27.5, 2.8), ("spark", 54.5, 22.0, 1.4, FIRE_L, 30)],
    ))
    # f2: toppling backwards (rigid fall transform)
    poses.append(dict(
        gt=(32.0, 48.0, -34.0, 30.1, 47.2), autofit=True,
        bx=-1.2, bob=1.2, lean=-15.0,
        near=(4.4, 4.2, -16.0), far=(-5.4, 2.6, -18.0),
        hand=(48.6, 31.8), far_hand=(20.6, 35.8), far_bend=1,
        sword_ang=-46.0, sword_glow=0.7,
        cape_sway=-2.2, cape_lift=0.6, tab_sway=-2.0,
        head_tilt=15.0, head_nod=0.4, crest_sway=-0.8, eye_glow=0.45,
    ))
    # f3: hits the ground on his back
    poses.append(dict(
        gt=(32.0, 46.0, -84.0, 30.3, 46.2), autofit=True,
        bx=-1.0, bob=0.0, lean=-4.0,
        near=(5.2, 2.6, -14.0), far=(-2.0, 0.0, -10.0),
        hand=(30.2, 40.4), far_hand=(23.6, 35.4), far_bend=1,
        sword_ang=76.0, sword_glow=0.45,
        cape_sway=-1.4, cape_lift=0.2, tab_sway=-1.4,
        head_tilt=19.0, head_nod=0.0, eye_glow=0.25,
        screen_fx=[("spark", 10.0, 28.0, 1.7, FIRE_L, 15)],
    ))
    # f4: settled on the ground, psychic wisps rising
    poses.append(dict(
        gt=(32.0, 46.0, -88.0, 30.3, 46.4), autofit=True,
        bx=-1.0, bob=0.4, lean=-2.0,
        near=(4.2, 1.0, -8.0), far=(-2.0, 0.0, -6.0),
        hand=(31.4, 42.0), far_hand=(25.0, 38.2), far_bend=1,
        sword_ang=82.0, sword_glow=0.25,
        cape_sway=-0.4, cape_lift=0.1, tab_sway=-0.4,
        head_tilt=23.0, head_nod=0.3, eye_glow=0.1,
        screen_fx=[
            ("wisp", [(36, 37), (34, 31), (38, 25), (35, 19), (40, 13)], CYAN, 1.8, 175),
            ("wisp", [(43, 40), (45, 34), (42, 28), (46, 22)], CYAN_L, 1.2, 150),
            ("spark", 33.0, 16.0, 1.8, CYAN_L, 20),
            ("spark", 44.5, 20.0, 1.4, CYAN, 15),
            ("spark", 48.5, 47.0, 1.3, FIRE_L, 25),
        ],
    ))
    return poses


def render(poses):
    return render_strip(poses, draw_ts_warrior)


def render_strip_poses(poses):
    return render(poses)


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
    sheet.save("_debug_ts_warrior.png")
    print("saved", sheet.size)
