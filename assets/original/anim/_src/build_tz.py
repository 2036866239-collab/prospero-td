"""Level 2 (V1.1) Tzeentch demon animation strips - cutout-puppet edition (v3).

Instead of warping the whole sprite, every unit is split into articulated parts
cut from its 即梦 cutout (F:/ai work/vibe_images/level02/cutouts/<name>.png):
a full body layer plus limbs/wings/tail that pivot around their joints.
The pose language follows the level-1 puppet rigs: real gait cycles (legs
stepping / arms counter-swinging / wings flapping), weight shift, wind-up ->
lunge attack (hit frame stays at index 4 of 8 @12fps), recoil, collapse.

Usage: python -X utf8 build_tz.py [--only id1,id2]
Writes anim/<id>_<state>.png, updates anim/_anim_manifest.json and _preview_tz.png.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ANIM_DIR = HERE.parent
CUTOUT_DIR = Path("F:/ai work/vibe_images/level02/cutouts")

STATES = ["idle", "walk", "attack", "hurt", "death"]
FRAMES = {"idle": 8, "walk": 10, "attack": 8, "hurt": 4, "death": 9}
FPS = {"idle": 8, "walk": 12, "attack": 12, "hurt": 15, "death": 12}

# ----------------------------------------------------------------------------
# unit configs
#   parts: polygons in cutout pixel coords; pivot = joint (cutout px);
#          disc = radius (cutout px) kept on the body layer around the joint so
#          swinging limbs never open a hole; zorder = back -> front layers
#   "body" is the auto-generated layer (silhouette minus limbs + joint discs)
# ----------------------------------------------------------------------------
UNITS = [
    {
        "id": "blue_horror", "cut": "blue_horror", "cell": (128, 128), "dh": 116, "box": (44, 46),
        "kind": "ground",
        "parts": [
            {"name": "leg_back", "pivot": (640, 1030), "disc": 150, "poly": [
                (510, 1000), (600, 930), (720, 950), (770, 1040), (760, 1120), (700, 1200),
                (650, 1280), (560, 1380), (480, 1500), (350, 1535), (260, 1470), (260, 1200),
                (330, 1160), (400, 1100), (450, 1030)]},
            {"name": "arm_left", "pivot": (560, 470), "disc": 120, "poly": [
                (190, 425), (300, 393), (400, 380), (460, 355), (560, 345), (620, 300),
                (600, 420), (590, 520), (575, 610), (480, 625), (455, 680), (450, 900),
                (445, 1000), (430, 1030), (300, 1120), (100, 1135), (0, 1100), (0, 800),
                (60, 760), (100, 640), (140, 500)]},
            {"name": "leg_front", "pivot": (1080, 1010), "disc": 160, "poly": [
                (870, 1080), (900, 990), (1000, 900), (1130, 880), (1280, 960), (1330, 1090),
                (1320, 1170), (1290, 1260), (1210, 1340), (1150, 1410), (1320, 1480),
                (1320, 1600), (860, 1600), (860, 1420), (890, 1320), (860, 1200)]},
            {"name": "arm_right", "pivot": (1260, 705), "disc": 110, "poly": [
                (1205, 680), (1310, 685), (1400, 675), (1500, 729), (1600, 812), (1700, 866),
                (1800, 900), (1892, 920), (1892, 1210), (1820, 1210), (1750, 1165),
                (1700, 1195), (1620, 1010), (1550, 1110), (1520, 1050), (1540, 950),
                (1500, 890), (1400, 860), (1340, 845), (1300, 810), (1240, 750), (1205, 720)]},
        ],
        "zorder": ["leg_back", "arm_left", "body", "leg_front", "arm_right"],
    },
    {
        "id": "pink_horror", "cut": "pink_horror", "cell": (128, 128), "dh": 134, "box": (44, 46),
        "kind": "ground",
        "parts": [
            {"name": "arm_top", "pivot": (470, 440), "disc": 100, "poly": [
                (30, 150), (200, 90), (420, 60), (560, 90), (580, 160), (500, 200), (470, 300),
                (430, 420), (390, 480), (300, 460), (250, 430), (180, 440), (90, 430), (30, 380),
                (20, 250)]},
            {"name": "leg_back", "pivot": (620, 1230), "disc": 170, "poly": [
                (460, 1250), (520, 1180), (640, 1150), (760, 1180), (820, 1260), (790, 1350),
                (700, 1440), (640, 1520), (600, 1650), (600, 1700), (300, 1700), (300, 1650),
                (350, 1600), (370, 1500), (390, 1400), (420, 1330)]},
            {"name": "leg_front", "pivot": (1080, 1240), "disc": 170, "poly": [
                (860, 1280), (920, 1200), (1050, 1160), (1200, 1180), (1330, 1250), (1360, 1350),
                (1300, 1420), (1240, 1480), (1250, 1560), (1340, 1620), (1340, 1700),
                (1000, 1700), (940, 1620), (930, 1500), (960, 1420), (980, 1350), (900, 1310)]},
            {"name": "arm_left", "pivot": (490, 540), "disc": 140, "poly": [
                (40, 640), (110, 560), (180, 480), (225, 440), (300, 425), (400, 415),
                (500, 420), (600, 470), (600, 540), (580, 620), (540, 720), (530, 800),
                (560, 1000), (550, 1100), (450, 1120), (400, 1150), (350, 1300),
                (250, 1330), (150, 1300), (60, 1250), (40, 1100), (20, 950), (10, 780)]},
            {"name": "arm_right", "pivot": (1340, 760), "disc": 140, "poly": [
                (1250, 700), (1420, 680), (1520, 720), (1600, 800), (1690, 940), (1760, 1070),
                (1830, 1150), (1875, 1250), (1875, 1540), (1700, 1555), (1660, 1560),
                (1620, 1490), (1480, 1430), (1450, 1340), (1485, 1300), (1500, 1210),
                (1550, 1150), (1470, 1100), (1415, 1060), (1400, 1010), (1390, 970),
                (1340, 920), (1315, 870), (1260, 790)]},
        ],
        "zorder": ["arm_top", "leg_back", "body", "arm_left", "leg_front", "arm_right"],
    },
    {
        "id": "flamer_of_tzeentch", "cut": "flamer", "cell": (128, 128), "dh": 110, "box": (44, 46),
        "kind": "flyer", "body_ripple": (1.3, 7.0),
        "parts": [
            {"name": "claw", "pivot": (600, 710), "disc": 120, "poly": [
                (300, 640), (420, 600), (560, 600), (700, 640), (730, 740), (700, 820),
                (560, 830), (480, 850), (420, 960), (400, 1000), (360, 1060), (260, 1120),
                (120, 1130), (0, 1060), (0, 820), (80, 800), (200, 790), (270, 720),
                (290, 650)]},
            {"name": "skull", "pivot": (900, 560), "disc": 140, "poly": [
                (790, 440), (830, 340), (950, 280), (1120, 265), (1290, 295), (1365, 380),
                (1360, 500), (1345, 580), (1355, 650), (1330, 720), (1330, 800), (1310, 870),
                (1280, 940), (1220, 990), (1150, 1010), (1050, 1000), (960, 950), (900, 900),
                (860, 850), (820, 780), (790, 700), (760, 620), (755, 520)]},
            {"name": "jet", "pivot": (1230, 860), "disc": 60, "ripple": (1.1, 5.0), "poly": [
                (1240, 820), (1330, 790), (1440, 780), (1560, 820), (1672, 880), (1672, 1000),
                (1560, 1010), (1440, 1000), (1340, 970), (1270, 920), (1210, 880)]},
        ],
        "zorder": ["claw", "body", "skull", "jet"],
    },
    {
        "id": "screamer", "cut": "screamer", "cell": (160, 160), "dh": 142, "box": (58, 54),
        "kind": "flyer",
        "parts": [
            {"name": "tail", "pivot": (730, 1010), "disc": 130, "poly": [
                (760, 850), (735, 790), (660, 760), (560, 720), (470, 715), (390, 750),
                (330, 785), (285, 850), (262, 910), (268, 985), (298, 1055), (365, 1115),
                (470, 1155), (585, 1165), (695, 1165), (765, 1150), (825, 1115), (845, 1045),
                (805, 975), (765, 925)]},
            {"name": "wing_left", "pivot": (720, 620), "disc": 110, "poly": [
                (0, 0), (240, 0), (420, 60), (560, 120), (660, 150), (780, 250), (800, 420),
                (790, 560), (770, 700), (660, 740), (560, 745), (468, 720), (430, 620),
                (300, 520), (150, 420), (0, 250)]},
            {"name": "wing_right", "pivot": (1270, 610), "disc": 110, "poly": [
                (1880, 20), (1922, 60), (1900, 120), (1800, 200), (1710, 260), (1680, 340),
                (1670, 450), (1600, 540), (1500, 590), (1400, 610), (1300, 630), (1240, 560),
                (1215, 480), (1260, 420), (1300, 340), (1345, 260), (1430, 180), (1560, 110),
                (1700, 50)]},
        ],
        "zorder": ["tail", "wing_left", "wing_right", "body"],
    },
    {
        "id": "chaos_spawn", "cut": "chaos_spawn", "cell": (160, 160), "dh": 154, "box": (58, 54),
        "kind": "ground",
        "parts": [
            {"name": "arm_upper_right", "pivot": (1430, 380), "disc": 110, "poly": [
                (1330, 330), (1380, 260), (1470, 240), (1560, 240), (1650, 225), (1740, 220),
                (1800, 240), (1815, 300), (1800, 380), (1770, 450), (1720, 480), (1660, 470),
                (1630, 430), (1640, 360), (1580, 340), (1500, 370), (1440, 400), (1360, 390)]},
            {"name": "arm_lower_right", "pivot": (1470, 640), "disc": 130, "poly": [
                (1400, 610), (1560, 560), (1700, 540), (1830, 525), (1900, 540), (1965, 650),
                (1965, 760), (1930, 830), (1850, 880), (1760, 890), (1690, 850), (1640, 770),
                (1590, 700), (1480, 690), (1400, 660)]},
            {"name": "leg_left", "pivot": (640, 1200), "disc": 170, "poly": [
                (480, 1250), (520, 1160), (640, 1100), (780, 1120), (840, 1200), (800, 1300),
                (740, 1380), (700, 1450), (640, 1520), (620, 1600), (620, 1660), (340, 1660),
                (340, 1560), (380, 1500), (450, 1400), (430, 1330), (440, 1260)]},
            {"name": "leg_right", "pivot": (1240, 1220), "disc": 170, "poly": [
                (1040, 1250), (1100, 1160), (1250, 1120), (1400, 1140), (1490, 1220),
                (1500, 1320), (1440, 1400), (1380, 1480), (1420, 1560), (1530, 1610),
                (1530, 1700), (1000, 1700), (1000, 1560), (1030, 1500), (1060, 1400),
                (1050, 1320)]},
            {"name": "arm_left", "pivot": (440, 470), "disc": 140, "poly": [
                (250, 420), (420, 350), (560, 360), (650, 450), (630, 570), (560, 660),
                (500, 720), (495, 900), (500, 1080), (470, 1120), (400, 1150), (350, 1290),
                (270, 1360), (170, 1390), (80, 1340), (20, 1280), (0, 1200), (20, 1120),
                (60, 1070), (45, 1000), (50, 920), (35, 860), (40, 760), (65, 650),
                (130, 550), (200, 470)]},
        ],
        "zorder": ["arm_upper_right", "arm_lower_right", "leg_left", "leg_right", "body", "arm_left"],
    },
]


# ----------------------------------------------------------------------------
# mask helpers
# ----------------------------------------------------------------------------
def poly_mask(polys, W, H, bw, bh, ss=4):
    m = Image.new("L", (bw * ss, bh * ss), 0)
    dr = ImageDraw.Draw(m)
    kx, ky = (bw * ss) / W, (bh * ss) / H
    for poly in polys:
        dr.polygon([(x * kx, y * ky) for x, y in poly], fill=255)
    m = m.resize((bw, bh), Image.BOX)
    return np.asarray(m).astype(np.float32) / 255.0


def joint_disc(cx, cy, r, W, H, bw, bh, ss=2):
    m = Image.new("L", (bw * ss, bh * ss), 0)
    dr = ImageDraw.Draw(m)
    kx, ky = (bw * ss) / W, (bh * ss) / H
    dr.ellipse([(cx - r) * kx, (cy - r) * ky, (cx + r) * kx, (cy + r) * ky], fill=255)
    m = m.resize((bw, bh), Image.BOX)
    return np.asarray(m).astype(np.float32) / 255.0


def affine_about(img, angle, pivot, dx=0.0, dy=0.0):
    if abs(angle) < 1e-6 and abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return img
    th = math.radians(angle)
    c, s = math.cos(th), math.sin(th)
    px, py = pivot
    # M = T(px+dx, py+dy) @ R @ T(-px, -py)
    M = np.array([[c, -s, px + dx - c * px + s * py],
                  [s, c, py + dy - s * px - c * py],
                  [0, 0, 1]])
    G = np.linalg.inv(M)
    coeffs = (G[0, 0], G[0, 1], G[0, 2], G[1, 0], G[1, 1], G[1, 2])
    return img.transform(img.size, Image.AFFINE, coeffs, resample=Image.NEAREST)


def root_matrix(rot, sx, sy, dx, dy_up, bw, bh, W):
    th = math.radians(rot)
    c, s = math.cos(th), math.sin(th)
    ax, ay = W / 2.0 + dx, W - 3.0 - dy_up
    A = np.array([[1, 0, ax], [0, 1, ay], [0, 0, 1]])
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    S = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])
    T = np.array([[1, 0, -bw / 2.0], [0, 1, -bh], [0, 0, 1]])
    return A @ R @ S @ T


def ripple_img(img, amp, wavelength, phase):
    """Per-row horizontal sine shift: flames flicker / lick sideways."""
    a = np.asarray(img)
    h, w = a.shape[:2]
    out = np.zeros_like(a)
    for y in range(h):
        dx = int(round(amp * math.sin(2 * math.pi * y / max(wavelength, 1e-3) + phase)))
        if dx == 0:
            out[y] = a[y]
        elif dx > 0:
            out[y, dx:] = a[y, :w - dx]
        else:
            k = -dx
            out[y, :w - k] = a[y, k:]
    return Image.fromarray(out)


# ----------------------------------------------------------------------------
# rig
# ----------------------------------------------------------------------------
class Rig:
    def __init__(self, cfg):
        self.cfg = cfg
        cut = Image.open(CUTOUT_DIR / f"{cfg['cut']}.png").convert("RGBA")
        W, H = cut.size
        self.W, self.H = W, H
        bw, bh = cfg["box"]
        scale = min(bw / W, bh / H)
        nw, nh = max(1, round(W * scale)), max(1, round(H * scale))
        art = cut.resize((nw, nh), Image.LANCZOS)
        rgb = art.convert("RGB").quantize(40, dither=Image.NONE).convert("RGB")
        base = Image.merge("RGBA", (*rgb.split(), art.getchannel("A")))
        self.bw, self.bh = nw, nh
        self.base = np.asarray(base).astype(np.float32)  # HxWx4
        sil = (self.base[..., 3] > 12).astype(np.float32)

        parts = {p["name"]: p for p in cfg["parts"]}
        limb_union = np.zeros((nh, nw), dtype=np.float32)
        discs = np.zeros((nh, nw), dtype=np.float32)
        self.pivots = {}
        self.layer_img = {}
        for name, p in parts.items():
            mk = poly_mask([p["poly"]], W, H, nw, nh)
            limb_union = np.maximum(limb_union, mk)
            discs = np.maximum(discs, joint_disc(*p["pivot"], p["disc"], W, H, nw, nh))
            self.pivots[name] = (p["pivot"][0] * nw / W, p["pivot"][1] * nh / H)
            arr = self.base.copy()
            arr[..., 3] *= mk
            self.layer_img[name] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        body_mask = sil * (1.0 - limb_union * (1.0 - discs))
        arr = self.base.copy()
        arr[..., 3] *= body_mask
        self.layer_img["body"] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        self.zorder = [n for n in cfg["zorder"]]

    def render(self, pose, noise, ripple_phase=0.0):
        W = self.cfg["cell"][0] // 2
        canvas = Image.new("RGBA", (self.bw, self.bh), (0, 0, 0, 0))
        pcfg = {p["name"]: p for p in self.cfg["parts"]}
        for name in self.zorder:
            img = self.layer_img[name]
            pt = pose["parts"].get(name)
            rip = pcfg.get(name, {}).get("ripple")
            if name == "body" and self.cfg.get("body_ripple"):
                rip = self.cfg["body_ripple"]
            if rip:
                img = ripple_img(img, rip[0], rip[1], ripple_phase)
            if pt:
                img = affine_about(img, pt.get("rot", 0.0), self.pivots.get(name, (0, 0)),
                                   pt.get("dx", 0.0), pt.get("dy", 0.0))
            canvas.alpha_composite(img)

        r = pose.get("root", {})
        M = root_matrix(r.get("rot", 0.0), r.get("sx", 1.0), r.get("sy", 1.0),
                        r.get("dx", 0.0), r.get("dy_up", 0.0), self.bw, self.bh, W)
        G = np.linalg.inv(M)
        coeffs = (G[0, 0], G[0, 1], G[0, 2], G[1, 0], G[1, 1], G[1, 2])
        cell = canvas.transform((W, W), Image.AFFINE, coeffs, resample=Image.NEAREST)

        arr = np.asarray(cell).astype(np.float32)
        rgb = arr[..., :3]
        alpha = arr[..., 3].copy()
        flash = pose.get("flash", 0.0)
        if flash > 0:
            rgb = rgb + (255.0 - rgb) * flash
        fade = pose.get("alpha", 1.0)
        if fade < 1.0:
            alpha *= fade
        dis = pose.get("dissolve", 0.0)
        if dis > 0:
            alpha = np.where(noise < dis, 0.0, alpha)
        out = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
        out, cdx, cdy = clamp_inside(out)
        img = Image.fromarray(out).resize(self.cfg["cell"], Image.NEAREST)
        return img, cdx, cdy

    def debug_parts(self, path):
        """Colour-coded part map over dimmed base for mask checking."""
        cols = [(255, 80, 80), (90, 200, 255), (120, 255, 120), (255, 210, 90),
                (230, 120, 255), (255, 150, 60), (120, 255, 220)]
        base = self.base.copy()
        base[..., :3] *= 0.35
        out = base.copy()
        i = 0
        for name in self.zorder:
            if name == "body":
                continue
            m = np.asarray(self.layer_img[name])[..., 3].astype(np.float32) / 255.0
            c = np.array(cols[i % len(cols)], dtype=np.float32)
            for k in range(3):
                out[..., k] = out[..., k] * (1 - 0.55 * m) + c[k] * 0.55 * m
            i += 1
        img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        big = img.resize((self.bw * 6, self.bh * 6), Image.NEAREST)
        big.save(path)


def clamp_inside(arr, margin=1):
    H, W = arr.shape[:2]
    a = arr[..., 3] > 24
    ys, xs = np.nonzero(a)
    if not len(xs):
        return arr, 0, 0
    dy = 0
    dx = 0
    if ys.min() < margin:
        dy = margin - int(ys.min())
    elif ys.max() > H - 1 - margin:
        dy = (H - 1 - margin) - int(ys.max())
    if xs.min() < margin:
        dx = margin - int(xs.min())
    elif xs.max() > W - 1 - margin:
        dx = (W - 1 - margin) - int(xs.max())
    if dx or dy:
        res = np.zeros_like(arr)
        ys0, ys1 = max(0, dy), min(H, H + dy)
        xs0, xs1 = max(0, dx), min(W, W + dx)
        res[ys0:ys1, xs0:xs1] = arr[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
        arr = res
    return arr, dx, dy


# ----------------------------------------------------------------------------
# poses (per unit)
# ----------------------------------------------------------------------------
def _zero_parts(names):
    return {n: {"rot": 0.0, "dx": 0.0, "dy": 0.0} for n in names}


def poses_blue_horror(state, i, n):
    """Gait-driven feral demon: stepping legs, counter-swinging claws."""
    names = ["leg_back", "arm_left", "leg_front", "arm_right"]
    parts = _zero_parts(names)
    root = {"rot": 0.0, "sx": 1.0, "sy": 1.0, "dx": 0.0, "dy_up": 0.0}
    pose = {"root": root, "parts": parts, "flash": 0.0, "alpha": 1.0, "dissolve": 0.0}
    t = 2 * math.pi * i / n
    if state == "idle":
        b = math.sin(t)
        root.update(rot=1.2 * b, sx=1 - 0.015 * b, sy=1 + 0.025 * b, dy_up=0.6 * (1 + b))
        parts["arm_left"]["rot"] = 2.5 * math.sin(t + 0.4)
        parts["arm_right"]["rot"] = 2.5 * math.sin(t + 1.1)
        parts["leg_back"]["rot"] = 1.2 * math.sin(t + 0.7)
        parts["leg_front"]["rot"] = -1.2 * math.sin(t + 0.7)
    elif state == "walk":
        s = math.sin(t)
        ph = 0.5 + 0.5 * math.cos(2 * t)      # 腿并拢 passing 时身体最高，撑开时下沉
        root.update(rot=2.0 + 0.7 * math.sin(t + 0.3), sx=1 + 0.03 * (1 - ph), sy=1 - 0.03 * (1 - ph),
                    dx=0.3 * s, dy_up=2.2 * ph)
        parts["leg_back"]["rot"] = 18.0 * s
        parts["leg_front"]["rot"] = -18.0 * s
        parts["leg_back"]["dy"] = -1.1 * max(0.0, math.cos(t))
        parts["leg_front"]["dy"] = -1.1 * max(0.0, -math.cos(t))
        parts["arm_left"]["rot"] = -12.0 * math.sin(t - 0.35) + 2.0
        parts["arm_right"]["rot"] = 12.0 * math.sin(t - 0.35) - 2.0
    elif state == "attack":
        k = i / max(n - 1, 1)
        root.update(
            rot=[0.0, -3.5, -7.0, 2.0, 8.5, 4.0, 1.0, 0.0][i],
            dx=[0.0, -1.6, -2.8, 1.6, 5.2, 3.0, 1.0, 0.0][i],
            dy_up=[0.0, 0.6, 1.2, 0.4, 1.8, 0.9, 0.2, 0.0][i],
            sy=[1.0, 1.04, 1.09, 0.97, 0.94, 0.99, 1.01, 1.0][i],
        )
        parts["arm_left"]["rot"] = [0.0, -10.0, -18.0, 2.0, 16.0, 10.0, 4.0, 0.0][i]
        parts["arm_right"]["rot"] = [0.0, -8.0, -14.0, 6.0, 18.0, 10.0, 4.0, 0.0][i]
        parts["leg_back"]["rot"] = [0.0, 4.0, 8.0, -2.0, -11.0, -6.0, -2.0, 0.0][i]
        parts["leg_front"]["rot"] = [0.0, -4.0, -7.0, 2.0, 9.0, 5.0, 2.0, 0.0][i]
        _ = k
    elif state == "hurt":
        root.update(
            rot=[-4.0, -8.0, -3.0, 0.0][i], dx=[-2.4, -4.0, -1.8, 0.0][i],
            sy=[0.97, 0.95, 0.99, 1.0][i], dy_up=[0.5, 0.2, 0.6, 0.0][i],
        )
        parts["arm_left"]["rot"] = [-9.0, -15.0, -5.0, 0.0][i]
        parts["arm_right"]["rot"] = [-9.0, -15.0, -5.0, 0.0][i]
        parts["leg_back"]["rot"] = [4.0, 7.0, 2.0, 0.0][i]
        parts["leg_front"]["rot"] = [-4.0, -7.0, -2.0, 0.0][i]
        pose["flash"] = [0.62, 0.78, 0.35, 0.0][i]
    elif state == "death":
        if i == 0:
            root.update(rot=-3.0, dx=-1.5, sy=0.95)
            parts["arm_left"]["rot"] = -8.0
            parts["arm_right"]["rot"] = -6.0
            pose["flash"] = 0.78
        elif i == 1:
            root.update(rot=-8.0, dx=-2.5, sy=1.05, dy_up=1.2)
            parts["arm_left"]["rot"] = -16.0
            parts["arm_right"]["rot"] = -13.0
            parts["leg_back"]["rot"] = 6.0
            parts["leg_front"]["rot"] = -6.0
            pose["flash"] = 0.45
        else:
            u = (i - 1) / 6.0
            root.update(rot=-(10 + 34 * u), dx=-(2.5 + 2.2 * u), dy_up=max(0.0, 1.2 * (1 - 2 * u)),
                        sy=1 - 0.60 * (u ** 1.15), sx=1 + 0.15 * u)
            parts["arm_left"]["rot"] = -(16 + 26 * u)
            parts["arm_right"]["rot"] = -(13 + 30 * u)
            parts["leg_back"]["rot"] = 6 + 20 * u
            parts["leg_front"]["rot"] = -(6 + 22 * u)
            pose["alpha"] = 1.0 if i < 5 else (0.92, 0.80, 0.62, 0.42)[i - 5]
            pose["dissolve"] = 0.0 if i < 5 else (0.10, 0.26, 0.46, 0.70)[i - 5]
            if i == 2:
                pose["flash"] = 0.22
    return pose


def poses_pink_horror(state, i, n):
    """Three-armed brute: stomping gait, all three claws swinging."""
    names = ["arm_top", "leg_back", "leg_front", "arm_left", "arm_right"]
    parts = _zero_parts(names)
    root = {"rot": 0.0, "sx": 1.0, "sy": 1.0, "dx": 0.0, "dy_up": 0.0}
    pose = {"root": root, "parts": parts, "flash": 0.0, "alpha": 1.0, "dissolve": 0.0}
    t = 2 * math.pi * i / n
    if state == "idle":
        b = math.sin(t)
        root.update(rot=1.0 * b, sx=1 - 0.012 * b, sy=1 + 0.02 * b, dy_up=0.5 * (1 + b))
        parts["arm_top"]["rot"] = 3.0 * math.sin(t + 0.5)
        parts["arm_left"]["rot"] = 2.0 * math.sin(t)
        parts["arm_right"]["rot"] = 2.0 * math.sin(t + 1.0)
        parts["leg_back"]["rot"] = 1.0 * math.sin(t + 0.7)
        parts["leg_front"]["rot"] = -1.0 * math.sin(t + 0.7)
    elif state == "walk":
        s = math.sin(t)
        ph = 0.5 + 0.5 * math.cos(2 * t)
        root.update(rot=2.4 + 0.6 * math.sin(t + 0.3), sx=1 + 0.025 * (1 - ph), sy=1 - 0.025 * (1 - ph),
                    dx=0.3 * s, dy_up=2.6 * ph)
        parts["leg_back"]["rot"] = 14.0 * s
        parts["leg_front"]["rot"] = -14.0 * s
        parts["leg_back"]["dy"] = -1.0 * max(0.0, math.cos(t))
        parts["leg_front"]["dy"] = -1.0 * max(0.0, -math.cos(t))
        parts["arm_left"]["rot"] = -11.0 * math.sin(t - 0.3)
        parts["arm_right"]["rot"] = 11.0 * math.sin(t - 0.3)
        parts["arm_top"]["rot"] = 9.0 * math.sin(t - 0.9)
    elif state == "attack":
        root.update(
            rot=[0.0, -3.0, -6.5, 2.0, 8.0, 4.0, 1.0, 0.0][i],
            dx=[0.0, -1.4, -2.6, 1.4, 4.8, 2.8, 1.0, 0.0][i],
            dy_up=[0.0, 0.6, 1.2, 0.4, 1.6, 0.8, 0.2, 0.0][i],
            sy=[1.0, 1.04, 1.08, 0.97, 0.94, 0.99, 1.01, 1.0][i],
        )
        parts["arm_top"]["rot"] = [0.0, -8.0, -16.0, -4.0, 22.0, 12.0, 4.0, 0.0][i]
        parts["arm_left"]["rot"] = [0.0, -8.0, -14.0, 2.0, 16.0, 9.0, 3.0, 0.0][i]
        parts["arm_right"]["rot"] = [0.0, -6.0, -12.0, 4.0, 15.0, 8.0, 3.0, 0.0][i]
        parts["leg_back"]["rot"] = [0.0, 3.0, 7.0, -2.0, -10.0, -5.0, -2.0, 0.0][i]
        parts["leg_front"]["rot"] = [0.0, -3.0, -6.0, 2.0, 8.0, 4.0, 1.0, 0.0][i]
    elif state == "hurt":
        root.update(
            rot=[-3.5, -7.0, -2.5, 0.0][i], dx=[-2.2, -3.6, -1.6, 0.0][i],
            sy=[0.97, 0.95, 0.99, 1.0][i], dy_up=[0.4, 0.2, 0.5, 0.0][i],
        )
        for nm in ("arm_top", "arm_left", "arm_right"):
            parts[nm]["rot"] = [-8.0, -13.0, -4.0, 0.0][i]
        parts["leg_back"]["rot"] = [3.0, 6.0, 2.0, 0.0][i]
        parts["leg_front"]["rot"] = [-3.0, -6.0, -2.0, 0.0][i]
        pose["flash"] = [0.62, 0.78, 0.35, 0.0][i]
    elif state == "death":
        if i == 0:
            root.update(rot=-3.0, dx=-1.5, sy=0.95)
            for nm in ("arm_top", "arm_left", "arm_right"):
                parts[nm]["rot"] = -7.0
            pose["flash"] = 0.78
        elif i == 1:
            root.update(rot=-7.5, dx=-2.4, sy=1.05, dy_up=1.0)
            for nm in ("arm_top", "arm_left", "arm_right"):
                parts[nm]["rot"] = -14.0
            parts["leg_back"]["rot"] = 5.0
            parts["leg_front"]["rot"] = -5.0
            pose["flash"] = 0.45
        else:
            u = (i - 1) / 6.0
            root.update(rot=-(9 + 32 * u), dx=-(2.4 + 2.0 * u), dy_up=max(0.0, 1.0 * (1 - 2 * u)),
                        sy=1 - 0.58 * (u ** 1.15), sx=1 + 0.14 * u)
            parts["arm_top"]["rot"] = -(14 + 30 * u)
            parts["arm_left"]["rot"] = -(14 + 28 * u)
            parts["arm_right"]["rot"] = -(14 + 28 * u)
            parts["leg_back"]["rot"] = 5 + 18 * u
            parts["leg_front"]["rot"] = -(5 + 20 * u)
            pose["alpha"] = 1.0 if i < 5 else (0.92, 0.80, 0.62, 0.42)[i - 5]
            pose["dissolve"] = 0.0 if i < 5 else (0.10, 0.26, 0.46, 0.70)[i - 5]
            if i == 2:
                pose["flash"] = 0.22
    return pose


def poses_flamer(state, i, n):
    """Floating warp-flame: rippling fires, bobbing skull, reaching claw."""
    names = ["claw", "skull", "jet"]
    parts = _zero_parts(names)
    root = {"rot": 0.0, "sx": 1.0, "sy": 1.0, "dx": 0.0, "dy_up": 0.0}
    pose = {"root": root, "parts": parts, "flash": 0.0, "alpha": 1.0, "dissolve": 0.0}
    t = 2 * math.pi * i / n
    if state == "idle":
        b = math.sin(t)
        root.update(rot=1.5 * b, dy_up=1.0 * (1 + b), sy=1 + 0.02 * b)
        parts["skull"]["rot"] = 2.2 * math.sin(t + 0.6)
        parts["claw"]["rot"] = 3.0 * math.sin(t + 1.2)
        parts["jet"]["dx"] = 0.5 * math.sin(t + 0.5)
    elif state == "walk":
        b = math.sin(t)
        root.update(rot=2.4 * math.sin(t + 0.4), dy_up=1.6 + 1.6 * b, dx=0.6 * math.sin(t + 0.9))
        parts["skull"]["rot"] = 3.0 * math.sin(t + 0.3)
        parts["claw"]["rot"] = 7.0 * math.sin(t + 0.8)
        parts["jet"]["dx"] = 0.7 * math.sin(t + 0.2)
    elif state == "attack":
        root.update(
            rot=[0.0, -3.0, -6.0, 1.5, 7.0, 3.5, 1.0, 0.0][i],
            dx=[0.0, -1.4, -2.4, 1.4, 4.6, 2.6, 1.0, 0.0][i],
            dy_up=[0.0, 0.6, 1.4, 0.4, 0.6, 0.6, 0.2, 0.0][i],
            sy=[1.0, 1.04, 1.10, 0.97, 1.02, 0.99, 1.01, 1.0][i],
        )
        parts["skull"]["rot"] = [0.0, -4.0, -8.0, 0.0, 6.0, 3.0, 1.0, 0.0][i]
        parts["claw"]["rot"] = [0.0, -8.0, -16.0, 2.0, 14.0, 8.0, 3.0, 0.0][i]
        parts["jet"]["dx"] = [0.0, -0.8, -1.2, 0.6, 1.6, 1.0, 0.4, 0.0][i]
    elif state == "hurt":
        root.update(
            rot=[-4.0, -8.0, -3.0, 0.0][i], dx=[-2.2, -3.6, -1.6, 0.0][i],
            dy_up=[0.8, 0.4, 0.8, 0.0][i], sy=[0.97, 0.94, 0.99, 1.0][i],
        )
        parts["skull"]["rot"] = [-6.0, -11.0, -4.0, 0.0][i]
        parts["claw"]["rot"] = [-8.0, -14.0, -5.0, 0.0][i]
        pose["flash"] = [0.62, 0.78, 0.35, 0.0][i]
    elif state == "death":
        if i == 0:
            root.update(rot=-3.0, dx=-1.4, sy=0.95)
            parts["skull"]["rot"] = -6.0
            parts["claw"]["rot"] = -8.0
            pose["flash"] = 0.78
        elif i == 1:
            root.update(rot=-7.0, dx=-2.2, sy=1.05, dy_up=1.6)
            parts["skull"]["rot"] = -12.0
            parts["claw"]["rot"] = -16.0
            pose["flash"] = 0.45
        else:
            u = (i - 1) / 6.0
            root.update(rot=-(10 + 46 * u), dx=-(2.0 + 2.0 * u), dy_up=2.0 * (1 - u),
                        sy=1 - 0.42 * (u ** 1.1), sx=1 + 0.10 * u)
            parts["skull"]["rot"] = -(12 + 24 * u)
            parts["claw"]["rot"] = -(16 + 28 * u)
            pose["alpha"] = 1.0 if i < 5 else (0.92, 0.80, 0.62, 0.42)[i - 5]
            pose["dissolve"] = 0.0 if i < 5 else (0.10, 0.26, 0.46, 0.70)[i - 5]
            if i == 2:
                pose["flash"] = 0.22
    return pose


def poses_screamer(state, i, n):
    """Winged manta-beast: real wing flaps, tail whip, swooping attack."""
    names = ["tail", "wing_left", "wing_right"]
    parts = _zero_parts(names)
    root = {"rot": 0.0, "sx": 1.0, "sy": 1.0, "dx": 0.0, "dy_up": 0.0}
    pose = {"root": root, "parts": parts, "flash": 0.0, "alpha": 1.0, "dissolve": 0.0}
    t = 2 * math.pi * i / n
    if state == "idle":
        f = 5.0 + 4.0 * math.sin(t)
        parts["wing_left"]["rot"] = f
        parts["wing_right"]["rot"] = -f
        root.update(rot=1.4 * math.sin(t), dy_up=1.2 + 1.0 * math.sin(t), sy=1 + 0.015 * math.sin(t))
        parts["tail"]["rot"] = 6.0 * math.sin(t + 1.0)
    elif state == "walk":
        f = 10.0 + 15.0 * math.sin(t)
        parts["wing_left"]["rot"] = f
        parts["wing_right"]["rot"] = -f
        root.update(rot=2.4 * math.sin(t + 0.5), dy_up=2.3 + 2.0 * math.sin(t - 0.7),
                    dx=0.8 * math.sin(t))
        parts["tail"]["rot"] = 10.0 * math.sin(t + 1.3)
    elif state == "attack":
        wl = [0.0, 14.0, 22.0, 4.0, -6.0, 0.0, 4.0, 0.0][i]
        parts["wing_left"]["rot"] = 8.0 + wl
        parts["wing_right"]["rot"] = -(8.0 + wl)
        root.update(
            rot=[0.0, -3.5, -7.0, 1.5, 8.0, 4.0, 1.0, 0.0][i],
            dx=[0.0, -1.4, -2.6, 1.4, 5.0, 2.8, 1.0, 0.0][i],
            dy_up=[0.0, 1.2, 2.0, 0.6, 0.2, 0.6, 0.3, 0.0][i],
            sy=[1.0, 1.03, 1.06, 0.97, 0.95, 0.99, 1.01, 1.0][i],
        )
        parts["tail"]["rot"] = [0.0, -6.0, -12.0, 2.0, 12.0, 6.0, 2.0, 0.0][i]
    elif state == "hurt":
        f = 18.0 + 4.0 * i
        parts["wing_left"]["rot"] = f
        parts["wing_right"]["rot"] = -f
        root.update(
            rot=[-4.0, -8.0, -3.0, 0.0][i], dx=[-2.2, -3.6, -1.6, 0.0][i],
            dy_up=[0.6, 0.2, 0.6, 0.0][i], sy=[0.97, 0.94, 0.99, 1.0][i],
        )
        parts["tail"]["rot"] = [-6.0, -10.0, -4.0, 0.0][i]
        pose["flash"] = [0.62, 0.78, 0.35, 0.0][i]
    elif state == "death":
        if i == 0:
            root.update(rot=-3.0, dx=-1.4, sy=0.95)
            parts["wing_left"]["rot"] = 14.0
            parts["wing_right"]["rot"] = -14.0
            pose["flash"] = 0.78
        elif i == 1:
            root.update(rot=-7.0, dx=-2.2, sy=1.05, dy_up=1.4)
            parts["wing_left"]["rot"] = 22.0
            parts["wing_right"]["rot"] = -22.0
            pose["flash"] = 0.45
        else:
            u = (i - 1) / 6.0
            root.update(rot=-(10 + 50 * u), dx=-(2.0 + 2.0 * u), dy_up=1.8 * (1 - u),
                        sy=1 - 0.40 * (u ** 1.1), sx=1 + 0.09 * u)
            parts["wing_left"]["rot"] = 22.0 * (1 - 0.5 * u)
            parts["wing_right"]["rot"] = -22.0 * (1 - 0.5 * u)
            parts["tail"]["rot"] = -10.0 * u
            pose["alpha"] = 1.0 if i < 5 else (0.92, 0.80, 0.62, 0.42)[i - 5]
            pose["dissolve"] = 0.0 if i < 5 else (0.10, 0.26, 0.46, 0.70)[i - 5]
            if i == 2:
                pose["flash"] = 0.22
    return pose


def poses_chaos_spawn(state, i, n):
    """Three-faced hulk: ponderous stomp, huge claw slam."""
    names = ["arm_upper_right", "arm_lower_right", "leg_left", "leg_right", "arm_left"]
    parts = _zero_parts(names)
    root = {"rot": 0.0, "sx": 1.0, "sy": 1.0, "dx": 0.0, "dy_up": 0.0}
    pose = {"root": root, "parts": parts, "flash": 0.0, "alpha": 1.0, "dissolve": 0.0}
    t = 2 * math.pi * i / n
    if state == "idle":
        b = math.sin(t)
        root.update(rot=1.2 * b, sx=1 - 0.014 * b, sy=1 + 0.024 * b, dy_up=0.5 * (1 + b))
        parts["arm_left"]["rot"] = 2.5 * math.sin(t + 0.4)
        parts["arm_lower_right"]["rot"] = 2.5 * math.sin(t + 1.0)
        parts["arm_upper_right"]["rot"] = 2.0 * math.sin(t + 1.5)
        parts["leg_left"]["rot"] = 1.0 * math.sin(t + 0.7)
        parts["leg_right"]["rot"] = -1.0 * math.sin(t + 0.7)
    elif state == "walk":
        s = math.sin(t)
        ph = 0.5 + 0.5 * math.cos(2 * t)
        root.update(rot=2.8 + 0.6 * math.sin(t + 0.3), sx=1 + 0.035 * (1 - ph), sy=1 - 0.035 * (1 - ph),
                    dx=0.3 * s, dy_up=3.0 * ph)
        parts["leg_left"]["rot"] = 11.0 * s
        parts["leg_right"]["rot"] = -11.0 * s
        parts["leg_left"]["dy"] = -0.9 * max(0.0, math.cos(t))
        parts["leg_right"]["dy"] = -0.9 * max(0.0, -math.cos(t))
        parts["arm_left"]["rot"] = -7.0 * math.sin(t - 0.4)
        parts["arm_lower_right"]["rot"] = 7.0 * math.sin(t - 0.4)
        parts["arm_upper_right"]["rot"] = 5.0 * math.sin(t - 0.7)
    elif state == "attack":
        root.update(
            rot=[0.0, -3.0, -6.0, 2.0, 8.0, 4.0, 1.0, 0.0][i],
            dx=[0.0, -1.2, -2.2, 1.4, 4.4, 2.6, 0.8, 0.0][i],
            dy_up=[0.0, 0.5, 1.0, 0.4, 1.4, 0.7, 0.2, 0.0][i],
            sy=[1.0, 1.035, 1.075, 0.975, 0.945, 0.99, 1.01, 1.0][i],
        )
        parts["arm_left"]["rot"] = [0.0, -9.0, -16.0, 2.0, 18.0, 10.0, 4.0, 0.0][i]
        parts["arm_lower_right"]["rot"] = [0.0, -7.0, -12.0, 5.0, 15.0, 8.0, 3.0, 0.0][i]
        parts["arm_upper_right"]["rot"] = [0.0, -6.0, -10.0, 4.0, 12.0, 6.0, 2.0, 0.0][i]
        parts["leg_left"]["rot"] = [0.0, 3.0, 6.0, -2.0, -8.0, -4.0, -1.0, 0.0][i]
        parts["leg_right"]["rot"] = [0.0, -3.0, -6.0, 2.0, 7.0, 4.0, 1.0, 0.0][i]
    elif state == "hurt":
        root.update(
            rot=[-3.0, -6.5, -2.5, 0.0][i], dx=[-2.0, -3.4, -1.5, 0.0][i],
            sy=[0.975, 0.955, 0.99, 1.0][i], dy_up=[0.4, 0.2, 0.5, 0.0][i],
        )
        parts["arm_left"]["rot"] = [-7.0, -12.0, -4.0, 0.0][i]
        parts["arm_lower_right"]["rot"] = [-6.0, -10.0, -3.0, 0.0][i]
        parts["arm_upper_right"]["rot"] = [-5.0, -8.0, -2.0, 0.0][i]
        parts["leg_left"]["rot"] = [3.0, 5.0, 2.0, 0.0][i]
        parts["leg_right"]["rot"] = [-3.0, -5.0, -2.0, 0.0][i]
        pose["flash"] = [0.62, 0.78, 0.35, 0.0][i]
    elif state == "death":
        if i == 0:
            root.update(rot=-3.0, dx=-1.4, sy=0.95)
            parts["arm_left"]["rot"] = -8.0
            parts["arm_lower_right"]["rot"] = -6.0
            pose["flash"] = 0.78
        elif i == 1:
            root.update(rot=-7.0, dx=-2.2, sy=1.05, dy_up=1.0)
            parts["arm_left"]["rot"] = -14.0
            parts["arm_lower_right"]["rot"] = -11.0
            parts["arm_upper_right"]["rot"] = -8.0
            pose["flash"] = 0.45
        else:
            u = (i - 1) / 6.0
            root.update(rot=-(9 + 30 * u), dx=-(2.2 + 2.0 * u), dy_up=max(0.0, 1.0 * (1 - 2 * u)),
                        sy=1 - 0.55 * (u ** 1.15), sx=1 + 0.13 * u)
            parts["arm_left"]["rot"] = -(14 + 24 * u)
            parts["arm_lower_right"]["rot"] = -(11 + 22 * u)
            parts["arm_upper_right"]["rot"] = -(8 + 18 * u)
            parts["leg_left"]["rot"] = 14 * u
            parts["leg_right"]["rot"] = -12 * u
            pose["alpha"] = 1.0 if i < 5 else (0.92, 0.80, 0.62, 0.42)[i - 5]
            pose["dissolve"] = 0.0 if i < 5 else (0.10, 0.26, 0.46, 0.70)[i - 5]
            if i == 2:
                pose["flash"] = 0.22
    return pose


POSE_FUNCS = {
    "blue_horror": poses_blue_horror,
    "pink_horror": poses_pink_horror,
    "flamer_of_tzeentch": poses_flamer,
    "screamer": poses_screamer,
    "chaos_spawn": poses_chaos_spawn,
}


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------
def build_unit(cfg, debug_dir=None):
    rig = Rig(cfg)
    uid = cfg["id"]
    if debug_dir:
        rig.debug_parts(Path(debug_dir) / f"parts_{uid}.png")
    print(uid, "cutout", (rig.W, rig.H), "-> base", (rig.bw, rig.bh), "cell", cfg["cell"])
    rng = np.random.default_rng(12345 + sum(ord(c) for c in uid))
    cell_w = cfg["cell"][0]
    cell_art = cell_w // 2
    noise = rng.random((cell_art, cell_art)).astype(np.float32)
    fn = POSE_FUNCS[uid]

    strips = {}
    nudges = []
    for state in STATES:
        n = FRAMES[state]
        frames = []
        for i in range(n):
            pose = fn(state, i, n)
            img, cdx, cdy = rig.render(pose, noise, ripple_phase=4 * math.pi * i / n)
            if (cdx or cdy) and state != "death":
                nudges.append(f"{state}[{i}]=({cdx},{cdy})")
            frames.append(img)
        strip = Image.new("RGBA", (cfg["cell"][0] * n, cfg["cell"][1]), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            strip.paste(f, (i * cfg["cell"][0], 0))
        strip.save(ANIM_DIR / f"{uid}_{state}.png")
        strips[state] = strip
    if nudges:
        print("   nudged (clamped):", " ".join(nudges))
    return strips


def preview(rows):
    pad = 16
    label_h = 26
    max_w = 0
    for uid, (strips, cw) in rows.items():
        w = sum(st.width for st in strips.values()) + pad * (len(strips) + 1)
        max_w = max(max_w, w + 20)
    sheet_w = max_w
    sheet_h = 20
    for uid, (strips, cw) in rows.items():
        sheet_h += label_h + cw + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (34, 38, 46))
    dr = ImageDraw.Draw(sheet)
    y = 10
    for uid, (strips, cw) in rows.items():
        dr.text((10, y + 4), f"{uid}  cell {cw}", fill=(230, 235, 245))
        y += label_h
        x = pad
        for state, strip in strips.items():
            dr.text((x, y - 14), state, fill=(255, 205, 110))
            bgp = Image.new("RGBA", strip.size, (43, 48, 58, 255))
            bgp.alpha_composite(strip)
            sheet.paste(bgp.convert("RGB"), (x, y))
            x += strip.width + pad
        y += strips[next(iter(strips))].height + pad
    sheet.save(ANIM_DIR / "_preview_tz.png")
    print("preview saved", sheet.size)


def main():
    only = None
    args = sys.argv[1:]
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    rows = {}
    for cfg in UNITS:
        if only and cfg["id"] not in only:
            continue
        strips = build_unit(cfg, debug_dir="F:/tmp")
        rows[cfg["id"]] = (strips, cfg["cell"][0])
    preview(rows)

    mpath = ANIM_DIR / "_anim_manifest.json"
    man = json.loads(mpath.read_text(encoding="utf-8"))
    units = man.setdefault("units", {})
    for cfg in UNITS:
        if only and cfg["id"] not in only:
            continue
        uid = cfg["id"]
        units[uid] = {
            "cell": [cfg["cell"][0], cfg["cell"][1]],
            "display_height": cfg["dh"],
            "frames": dict(FRAMES),
            "fps": dict(FPS),
            "counts": dict(FRAMES),
            "anchor": "bottom_center",
            "facing": "right",
            "files": {s: f"{uid}_{s}.png" for s in STATES},
            "preview_cell_px": cfg["cell"][0],
        }
    mpath.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("manifest updated")


if __name__ == "__main__":
    main()
