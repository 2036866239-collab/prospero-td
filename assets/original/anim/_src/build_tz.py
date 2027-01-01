"""Level 2 (V1.1) Tzeentch demon animation strips.

Sprites come from the 即梦 portraits cut out by
F:/ai work/vibe_images/level02/_tools/cutout_tz.py. Each pose is rendered by
transforming the raster sprite on a small art-pixel canvas (2x nearest export),
matching the level-1 cell conventions: bottom-centre anchored, facing right.

Pose language (v2, "feral"): lean via shear around the planted feet, squash on
contact / coil, stretch on launch, sharp wind-up -> lunge in attack (hit frame
stays at index 4), recoil pop + collapse/dissolve in death.

Usage: python -X utf8 build_tz.py
Writes  anim/<id>_<state>.png  and updates anim/_anim_manifest.json (units added/replaced).
Also writes anim/_preview_tz.png.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ANIM_DIR = HERE.parent
CUTOUT_DIR = Path("F:/ai work/vibe_images/level02/cutouts")

# id, cutout name, cell, display_height, fit box (art px w, h), kind, cfg
# cfg: hop/bob 动作幅度, heavy 挤压拉伸倍数, lean 常态前倾(shear px), sc 像素位移倍率, flap 扇翅
UNITS = [
    ("blue_horror", "blue_horror", (128, 128), 116, (44, 46), "ground",
     {"hop": 1.15, "heavy": 1.0, "lean": 3.0, "sc": 1.0}),
    ("pink_horror", "pink_horror", (128, 128), 134, (44, 46), "ground",
     {"hop": 0.8, "heavy": 1.25, "lean": 3.0, "sc": 1.0}),
    ("flamer_of_tzeentch", "flamer", (128, 128), 110, (44, 46), "flyer",
     {"bob": 1.0, "heavy": 0.8, "lean": 1.5, "sc": 1.0}),
    ("screamer", "screamer", (160, 160), 142, (58, 54), "flyer",
     {"bob": 1.0, "heavy": 1.0, "lean": 2.0, "sc": 1.25, "flap": True}),
    ("chaos_spawn", "chaos_spawn", (160, 160), 154, (58, 54), "ground",
     {"hop": 0.55, "heavy": 1.6, "lean": 2.0, "sc": 1.25}),
]

STATES = ["idle", "walk", "attack", "hurt", "death"]
FRAMES = {"idle": 8, "walk": 10, "attack": 8, "hurt": 4, "death": 9}
FPS = {"idle": 8, "walk": 12, "attack": 12, "hurt": 15, "death": 12}


# ----------------------------------------------------------------------------
# sprite base
# ----------------------------------------------------------------------------
def make_base(cut: Image.Image, box: tuple[int, int]) -> Image.Image:
    bw, bh = box
    w, h = cut.size
    scale = min(bw / w, bh / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    art = cut.resize((nw, nh), Image.LANCZOS)
    # slight posterise for a chunkier pixel feel (keeps alpha untouched)
    rgb = art.convert("RGB").quantize(40, dither=Image.NONE).convert("RGB")
    out = Image.merge("RGBA", (*rgb.split(), art.getchannel("A")))
    return out


# ----------------------------------------------------------------------------
# frame renderer
# ----------------------------------------------------------------------------
def pose(rot=0.0, sx=1.0, sy=1.0, dx=0.0, dy_up=0.0, flash=0.0, alpha=1.0, dissolve=0.0, shear=0.0):
    return dict(rot=rot, sx=sx, sy=sy, dx=dx, dy_up=dy_up, flash=flash, alpha=alpha,
                dissolve=dissolve, shear=shear)


def _shift(arr: np.ndarray, dy: int, dx: int) -> np.ndarray:
    H, W = arr.shape[:2]
    res = np.zeros_like(arr)
    ys0, ys1 = max(0, dy), min(H, H + dy)
    xs0, xs1 = max(0, dx), min(W, W + dx)
    res[ys0:ys1, xs0:xs1] = arr[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return res


def clamp_inside(arr: np.ndarray, margin: int = 1) -> tuple[np.ndarray, int, int]:
    """Nudge the opaque bbox inside the cell so rotated / lunging frames never clip.
    Returns (array, dx, dy) where dx/dy is the nudge applied (0 when it already fits)."""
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
        arr = _shift(arr, dy, dx)
    return arr, dx, dy


def render(base: Image.Image, cell_art: int, p: dict, noise: np.ndarray) -> tuple[Image.Image, int, int]:
    W = cell_art
    bw, bh = base.size
    th = math.radians(p["rot"])
    c, s = math.cos(th), math.sin(th)
    ax_in, ay_in = bw / 2.0, float(bh)
    ax_out = W / 2.0 + p["dx"]
    ay_out = W - 3.0 - p["dy_up"]
    k = p["shear"] / max(bh, 1.0)
    S = np.array([[p["sx"], 0.0, 0.0], [0.0, p["sy"], 0.0], [0.0, 0.0, 1.0]])
    Sh = np.array([[1.0, -k, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    R = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    to_out = np.array([[1.0, 0.0, ax_out], [0.0, 1.0, ay_out], [0.0, 0.0, 1.0]])
    to_in = np.array([[1.0, 0.0, -ax_in], [0.0, 1.0, -ay_in], [0.0, 0.0, 1.0]])
    G = np.linalg.inv(to_out @ R @ Sh @ S @ to_in)
    coeffs = (G[0, 0], G[0, 1], G[0, 2], G[1, 0], G[1, 1], G[1, 2])
    img = base.transform((W, W), Image.AFFINE, coeffs, resample=Image.NEAREST)

    arr = np.asarray(img).astype(np.float32)
    rgb = arr[..., :3]
    alpha = arr[..., 3].copy()
    if p["flash"] > 0:
        kf = p["flash"]
        rgb = rgb + (255.0 - rgb) * kf
    if p["alpha"] < 1.0:
        alpha *= p["alpha"]
    if p["dissolve"] > 0:
        # pixels below the noise threshold crumble away
        alpha = np.where(noise < p["dissolve"], 0.0, alpha)
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
    out, cdx, cdy = clamp_inside(out)
    return Image.fromarray(out), cdx, cdy


# ----------------------------------------------------------------------------
# pose tables
# ----------------------------------------------------------------------------
def states_for(kind: str, cfg: dict) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    hop = cfg.get("hop", 1.0)
    bob = cfg.get("bob", 1.0)
    heavy = cfg.get("heavy", 1.0)
    lean = cfg.get("lean", 2.0)
    sc = cfg.get("sc", 1.0)
    flap = bool(cfg.get("flap", False))
    hover = 1.0 * bob      # flyer hover lift (unscaled; multiplied by sc where used)

    # idle ------------------------------------------------------------------
    idle = []
    n = FRAMES["idle"]
    for i in range(n):
        t = 2 * math.pi * i / n
        b = math.sin(t)
        if kind == "ground":
            idle.append(pose(
                rot=1.4 * b, sx=1 - 0.028 * heavy * b, sy=1 + 0.045 * heavy * b,
                dx=0.5 * sc * b, dy_up=0.5 * sc * (1 + b),
                shear=lean * 0.5 + 1.0 * sc * b,
            ))
        elif flap:
            idle.append(pose(
                rot=2.0 * b, sx=1 - 0.05 * math.sin(2 * t), sy=1 + 0.06 * math.sin(2 * t),
                dx=0.8 * sc * b, dy_up=hover * 1.6 * (1 + b) * sc,
                shear=lean * 0.5 + 1.2 * sc * b,
            ))
        else:
            idle.append(pose(
                rot=2.2 * b, sx=1 + 0.05 * math.sin(2 * t + 0.6), sy=1 + 0.05 * math.sin(2 * t),
                dx=1.0 * sc * math.sin(t + 0.5), dy_up=hover * 1.8 * (1 + b) * sc,
                shear=lean * 0.5 + 1.4 * sc * math.sin(t + 0.3),
            ))
    out["idle"] = idle

    # walk ------------------------------------------------------------------
    walk = []
    n = FRAMES["walk"]
    for i in range(n):
        t = 2 * math.pi * i / n
        if kind == "ground":
            h = abs(math.sin(t))
            k = (1 - h) ** 2                      # 1 at ground contact, 0 at apex
            walk.append(pose(
                rot=2.8 * math.sin(t),
                sx=1 + 0.085 * heavy * k - 0.035 * hop * h,
                sy=1 - 0.12 * heavy * k + 0.065 * hop * h,
                dx=(1.0 * math.sin(t) + 1.3 * h) * sc,
                dy_up=4.2 * hop * (h ** 1.2) * sc,
                shear=lean + 1.4 * sc * math.sin(t),
            ))
        elif flap:
            s2 = math.sin(2 * t)
            walk.append(pose(
                rot=4.2 * math.sin(t),
                sx=1 - 0.06 * s2, sy=1 + 0.13 * s2,
                dx=0.9 * sc * math.sin(t),
                dy_up=2.6 * bob * sc * (1 + math.sin(t)),
                shear=lean + 1.6 * sc * math.sin(t),
            ))
        else:
            s2 = math.sin(2 * t)
            walk.append(pose(
                rot=3.2 * math.sin(t),
                sx=1 - 0.055 * s2, sy=1 + 0.08 * s2,
                dx=1.1 * sc * math.sin(t + 0.9),
                dy_up=hover * 2.1 * (1 + math.sin(t)) * sc,
                shear=lean + 1.8 * sc * math.sin(t + 0.4),
            ))
    out["walk"] = walk

    # attack: wind-up -> coil -> lunge (frame index 4 = hit frame) -> recoil ->
    # keys: rot, sx, sy, dx, dy_up, shear
    if kind == "ground":
        keys = [
            (0.0, 1.00, 1.00, 0.0, 0.0, 0.0),
            (-6.5, 0.95, 1.09, -2.5, 0.0, -2.0),
            (-9.5, 0.99, 0.88, -3.2, 0.0, -3.0),
            (4.5, 1.07, 0.93, 2.4, 1.6, 4.0),
            (8.5, 1.05, 0.95, 4.5, 2.3, 6.5),
            (3.0, 1.03, 1.01, 2.4, 1.2, 3.0),
            (-2.0, 0.99, 1.01, 0.8, 0.4, 0.5),
            (0.0, 1.00, 1.00, 0.0, 0.0, 0.0),
        ]
        k_q = heavy
    else:
        keys = [
            (0.0, 1.00, 1.00, 0.0, 0.0, 0.0),
            (-5.5, 0.97, 1.08, -2.0, 1.0, -2.0),
            (-8.0, 1.00, 0.91, -2.6, 0.0, -3.0),
            (4.0, 1.06, 0.95, 2.4, 1.6, 3.5),
            (8.0, 1.08, 0.97, 4.5, 2.4, 6.0),
            (3.0, 1.03, 1.00, 2.4, 1.4, 2.5),
            (-1.5, 0.99, 1.02, 0.8, 0.5, 0.5),
            (0.0, 1.00, 1.00, 0.0, 0.0, 0.0),
        ]
        k_q = 1.0
    attack = []
    for (rot, sx, sy, dx, dy, sh) in keys:
        # exaggerate squash/stretch around 1.0 by heavy, keep px offsets scaled by sc
        sy = 1 + (sy - 1) * k_q
        sx = 1 + (sx - 1) * k_q
        attack.append(pose(
            rot=rot, sx=sx, sy=sy,
            dx=dx * sc, dy_up=(dy + (hover * 0.8 if kind != "ground" else 0.0)) * sc,
            shear=lean * 0.5 + sh * sc,
        ))
    out["attack"] = attack

    # hurt ------------------------------------------------------------------
    out["hurt"] = [
        pose(flash=0.62, dx=-2.5 * sc, rot=-5.0, sy=0.95, sx=1.03, shear=-3.5 * sc),
        pose(flash=0.78, dx=-4.0 * sc, rot=-8.5, sy=0.93, sx=1.05, shear=-5.0 * sc),
        pose(flash=0.35, dx=-1.8 * sc, rot=-3.0, sy=0.98, sx=1.01, shear=-1.5 * sc),
        pose(),
    ]

    # death -----------------------------------------------------------------
    death = []
    n = FRAMES["death"]
    for i in range(n):
        if i == 0:
            death.append(pose(flash=0.78, rot=-3.0, dx=-1.5 * sc, sy=0.95, shear=-2.0 * sc))
            continue
        if i == 1:
            death.append(pose(flash=0.45, rot=-8.0, dx=-2.5 * sc, sy=1.05, sx=0.96,
                              dy_up=(1.5 if kind == "ground" else hover * 2.2) * sc, shear=-3.0 * sc))
            continue
        u = (i - 1) / 6.0                         # 0..1 from frame 1 to frame 8
        fade_a = 1.0 if i < 5 else (0.92, 0.80, 0.62, 0.42)[i - 5]
        fade_d = 0.0 if i < 5 else (0.10, 0.26, 0.46, 0.70)[i - 5]
        if kind == "ground":
            death.append(pose(
                rot=-(10 + 36 * u),
                dx=-(2.5 + 2.5 * u) * sc,
                sy=1 - 0.62 * (u ** 1.15),
                sx=1 + 0.16 * u,
                alpha=fade_a, dissolve=fade_d,
                shear=-3.0 * (1 - u) * sc,
                flash=0.22 if i == 2 else 0.0,
            ))
        else:
            death.append(pose(
                rot=-(12 + 68 * u),
                dx=-(2.2 + 2.2 * u) * sc,
                dy_up=hover * 2.2 * (1 - u) * sc,
                sy=1 - 0.34 * (u ** 1.1),
                sx=1 + 0.08 * u,
                alpha=fade_a, dissolve=fade_d,
                flash=0.22 if i == 2 else 0.0,
            ))
    out["death"] = death
    return out


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------
def build_unit(uid: str, cut_name: str, cell: tuple[int, int], dh: int, box: tuple[int, int], kind: str, cfg: dict):
    cut = Image.open(CUTOUT_DIR / f"{cut_name}.png").convert("RGBA")
    cell_art = cell[0] // 2
    base = make_base(cut, box)
    print(uid, "cutout", cut.size, "-> base", base.size, "cell", cell, "art", cell_art)
    rng = np.random.default_rng(12345 + sum(ord(c) for c in uid))
    noise = rng.random((cell_art, cell_art)).astype(np.float32)

    strips = {}
    nudges = []
    for state, poses in states_for(kind, cfg).items():
        frames = []
        for i, p in enumerate(poses):
            art, cdx, cdy = render(base, cell_art, p, noise)
            if (cdx or cdy) and state != "death":
                nudges.append(f"{state}[{i}]=({cdx},{cdy})")
            frames.append(art.resize((cell[0], cell[1]), Image.NEAREST))
        strip = Image.new("RGBA", (cell[0] * len(frames), cell[1]), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            strip.paste(f, (i * cell[0], 0))
        strip.save(ANIM_DIR / f"{uid}_{state}.png")
        strips[state] = strip
    if nudges:
        print("   nudged (clamped):", " ".join(nudges))
    return strips


def preview(rows: dict[str, tuple[dict, int]]):
    """rows: uid -> (strips, cell_w). Writes _preview_tz.png (like level-1 atlas)."""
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
    rows = {}
    for uid, cut_name, cell, dh, box, kind, cfg in UNITS:
        strips = build_unit(uid, cut_name, cell, dh, box, kind, cfg)
        rows[uid] = (strips, cell[0])

    preview(rows)

    mpath = ANIM_DIR / "_anim_manifest.json"
    man = json.loads(mpath.read_text(encoding="utf-8"))
    units = man.setdefault("units", {})
    for uid, cut_name, cell, dh, box, kind, cfg in UNITS:
        units[uid] = {
            "cell": [cell[0], cell[1]],
            "display_height": dh,
            "frames": dict(FRAMES),
            "fps": dict(FPS),
            "counts": dict(FRAMES),
            "anchor": "bottom_center",
            "facing": "right",
            "files": {s: f"{uid}_{s}.png" for s in STATES},
            "preview_cell_px": cell[0],
        }
    mpath.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("manifest updated")


if __name__ == "__main__":
    main()
