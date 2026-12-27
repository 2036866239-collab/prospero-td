"""Build Magnus awakening sprites: raw gen -> chroma key -> 128 grid pixel art -> 512x512 bottom_center."""
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
from common import chroma_key, downsample_box, quantize_rgba, place_bottom_center, add_ellipse_shadow

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ANIM = r"F:\vibe-coding\assets\original\anim"
os.makedirs(OUT_ANIM, exist_ok=True)

GRID = 128
SCALE = 4  # 128 -> 512

RAW = {
    "throne": r"F:\vibe-coding\vibe_images\magnus_throne_raw_1798291358268_7b438e42.png",
    "stand": r"F:\vibe-coding\vibe_images\magnus_stand_raw_1798291404044_c3679c68.png",
    "rage": r"F:\vibe-coding\vibe_images\magnus_rage_raw_1798291438518_271ad3c2.png",
}

# per-state grid layout: bottom = rows kept empty below content; shadow = (cx, cy, rx, ry, alpha) in 128-grid coords
LAYOUT = {
    "throne": {"bottom": 7, "shadow": (62.0, 123.5, 58.0, 4.1, 185)},
    "stand":  {"bottom": 5, "shadow": (67.0, 123.4, 41.0, 3.8, 145)},
    "rage":   {"bottom": 5, "shadow": (64.0, 123.4, 46.0, 3.8, 145)},
}

CYAN_STOPS = [(0.10, (28, 104, 214)), (0.28, (44, 166, 244)), (0.52, (104, 222, 255)),
              (0.78, (200, 247, 255)), (0.93, (255, 255, 255))]


def ramp_intensity(I):
    """Map intensity field [0,1] -> RGB float using CYAN_STOPS."""
    I = np.clip(I, 0, 1)
    xs = np.array([s[0] for s in CYAN_STOPS], np.float32)
    cs = np.array([s[1] for s in CYAN_STOPS], np.float32)
    out = np.zeros(I.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(I, xs, cs[:, c])
    return out


def _tongue_mask(xx, yy, cx, cy, xs, ang, r0, L, W, bend, seed):
    """Jagged flame tongue pointing outward from (cx,cy) along angle `ang`."""
    ca, sa = np.cos(ang), np.sin(ang)
    ux = (xx - cx) / xs
    uy = yy - cy
    q = ux * ca + uy * sa
    p = -ux * sa + uy * ca
    t = (q - r0) / L
    p = p - bend * np.sin(np.clip(t, 0, 1) * 4.6 + seed) * np.clip(t, 0, 1)
    w = W * (1.0 - np.clip(t, 0, 1)) ** 0.72 * (0.72 + 0.28 * np.sin(np.clip(t, 0, 1) * 8.0 + seed * 1.7))
    inside = (t >= 0) & (t <= 1) & (np.abs(p) <= w)
    core = inside & (np.abs(p) <= w * 0.45) & (t <= 0.72)
    return inside, core


def rage_aura(size=128, cx=63.5, cy=65.0, seed=11):
    """Discrete pixel-art psychic corona behind the rage sprite: flame tongues, ring arcs, rays, sparks."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    xs = 1.07
    dx = (xx - cx) / xs
    dy = yy - cy
    r = np.sqrt(dx * dx + dy * dy)
    th = np.arctan2(dy, dx * xs)
    rng = np.random.default_rng(seed)

    I = np.zeros((size, size), np.float32)

    # --- 1. jagged flame tongues radiating outward (skip the bottom so feet/shadow stay clean)
    tongues = []
    n = 16
    for k in range(n):
        a = -np.pi + (k + rng.uniform(-0.28, 0.28)) * (2 * np.pi / n)
        # skip straight-down sector
        if np.sin(a) > 0.72:
            continue
        r0 = rng.uniform(47, 55) + (5 if np.sin(a) < -0.3 else 0)
        L = rng.uniform(11, 21) + (6 if np.sin(a) < -0.35 else 0)
        W = rng.uniform(4.2, 6.8)
        tongues.append((a, r0, L, W, rng.uniform(-2.2, 2.2), rng.uniform(0, 6.28)))
    for (a, r0, L, W, bend, sd) in tongues:
        inside, core = _tongue_mask(xx, yy, cx, cy, xs, a, r0, L, W, bend, sd)
        I = np.where(inside, np.maximum(I, 0.46), I)
        I = np.where(core, np.maximum(I, 0.66), I)
        # tip ember
        tipx = int(round(cx + xs * (r0 + L + 1) * np.cos(a))); tipy = int(round(cy + (r0 + L + 1) * np.sin(a)))
        if 2 <= tipx < size - 2 and 2 <= tipy < size - 2:
            I[tipy, tipx] = max(I[tipy, tipx], 0.85)

    # --- 2. broken shock ring arcs
    for (rx_, ry_, thick_, seg_on, seg_off, strength) in ((51.0, 44.0, 1.6, 1.15, 0.60, 0.66),
                                                           (57.5, 50.0, 1.25, 0.55, 0.90, 0.48)):
        ring_r = np.sqrt((dx / rx_) ** 2 + (dy / ry_) ** 2)
        t = (ring_r - 1.0) * ry_ / thick_
        ring = np.exp(-(t * t))
        seg = (np.mod(th + 0.8, seg_on + seg_off) < seg_on).astype(np.float32)
        seg = np.convolve(seg[0, :], [1], mode="same")  # placeholder no-op
        I = np.maximum(I, ring * seg * strength)
        # bright leading edge dashes on the ring
        dash = (np.mod(th + 0.8, seg_on + seg_off) < seg_on * 0.45).astype(np.float32)
        I = np.maximum(I, ring * dash * min(0.92, strength + 0.18))

    # --- 3. short radial ray ticks outside the ring
    for k in range(20):
        a = rng.uniform(-np.pi, np.pi)
        if np.sin(a) > 0.78:
            continue
        r0 = rng.uniform(50, 60)
        L = rng.uniform(6, 15)
        w = rng.uniform(0.75, 1.35)
        pa = dx * np.sin(a) - dy * np.cos(a)
        qa = dx * np.cos(a) + dy * np.sin(a)
        m = (np.abs(pa) < w) & (qa > r0) & (qa < r0 + L)
        I = np.maximum(I, m * rng.uniform(0.55, 0.82))

    # --- 4. sparks: pixel dots + a few 4-point stars
    for _ in range(36):
        a = rng.uniform(-np.pi, np.pi)
        if np.sin(a) > 0.82:
            continue
        rr = rng.uniform(48, 68)
        px = int(round(cx + xs * rr * np.cos(a)))
        py = int(round(cy + rr * np.sin(a)))
        if 2 <= px < size - 2 and 2 <= py < size - 5:
            I[py, px] = 1.0
            if rng.random() < 0.4:
                I[py, px + 1] = max(I[py, px + 1], 0.78)
                I[py - 1, px] = max(I[py - 1, px], 0.78)
    for _ in range(6):
        a = rng.uniform(-np.pi, np.pi)
        if np.sin(a) > 0.6:
            continue
        rr = rng.uniform(52, 66)
        px = int(round(cx + xs * rr * np.cos(a)))
        py = int(round(cy + rr * np.sin(a)))
        if 4 <= px < size - 4 and 5 <= py < size - 8:
            for d, v in ((1, 0.85), (2, 0.62), (3, 0.4)):
                for (dy_, dx_) in ((0, d), (0, -d), (d, 0), (-d, 0)):
                    I[py + dy_, px + dx_] = max(I[py + dy_, px + dx_], v)
            I[py, px] = 1.0

    I *= np.clip((119.0 - yy) / 5.0, 0.0, 1.0)
    I[:1, :] = 0; I[-1:, :] = 0; I[:, :1] = 0; I[:, -1:] = 0

    rgb = ramp_intensity(I)
    a = np.clip(I * 1.35, 0, 1)
    a = np.round(a * 6) / 6.0
    return np.dstack([rgb, a * 255.0]).astype(np.float32)


def quantize_aura(layer):
    """Snap aura colors to the cyan ramp steps (keeps it pixel-art clean)."""
    a = layer[..., 3] / 255.0
    rgb = layer[..., :3]
    d = ((rgb[:, :, None, :] - np.array([s[1] for s in CYAN_STOPS], np.float32)[None, None, :, :]) ** 2).sum(-1)
    idx = d.argmin(-1)
    pal = np.array([s[1] for s in CYAN_STOPS], np.uint8)
    out = np.zeros(layer.shape, np.float32)
    out[..., :3] = pal[idx]
    out[..., 3] = a * 255.0
    return out


def composite_over(top, bottom):
    """Straight-alpha 'top over bottom' for float RGBA layers. Returns uint8."""
    ta = top[..., 3:4] / 255.0
    ba = bottom[..., 3:4] / 255.0
    oa = ta + ba * (1 - ta)
    rgb = (top[..., :3] * ta + bottom[..., :3] * ba * (1 - ta)) / np.maximum(oa, 1e-4)
    out = np.concatenate([rgb, oa * 255.0], axis=-1)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)



def darken_outline(px, thresh=100.0, color=(16, 12, 18)):
    """Push already-dark silhouette border pixels to a uniform near-black cartoon outline."""
    opaque = px[..., 3] > 0
    pad = np.pad(opaque, 1, mode="constant", constant_values=False)
    nb = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    edge = opaque & ~nb
    rgb = px[..., :3].astype(np.float32)
    lum = 0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]
    m = edge & (lum < thresh)
    out = px.copy()
    out[m, 0], out[m, 1], out[m, 2] = color
    return out, int(m.sum())


def build_state(name, extra_palette=((12, 10, 14), (255, 255, 255), (120, 245, 255))):
    im = Image.open(RAW[name]).convert("RGB")
    rgba = chroma_key(im)
    low = downsample_box(rgba, (GRID, GRID))
    px = quantize_rgba(low, alpha_thresh=110.0, n_colors=64, extra_palette=extra_palette)
    px, n_out = darken_outline(px)
    px = px.astype(np.float32)
    lay = LAYOUT[name]
    canvas, bbox = place_bottom_center(px.astype(np.uint8), GRID, GRID, bottom_y=lay["bottom"])
    canvas = canvas.astype(np.float32)
    if name == "rage":
        aura = quantize_aura(rage_aura(GRID))
        canvas = composite_over(canvas, aura).astype(np.float32)
    if lay.get("shadow"):
        cx, cy, rx, ry, sa = lay["shadow"]
        canvas = add_ellipse_shadow(canvas.astype(np.uint8), cx, cy, rx, ry, alpha=sa, hard=True, inner=0.6).astype(np.float32)
    print(name, "bbox(px,py,cw,ch)=", bbox, "opaque%%=%.1f" % (100 * (canvas[..., 3] > 0).mean()))
    return canvas.astype(np.uint8)


def upscale(grid_rgba, scale=SCALE):
    im = Image.fromarray(grid_rgba, "RGBA")
    return im.resize((grid_rgba.shape[1] * scale, grid_rgba.shape[0] * scale), Image.Resampling.NEAREST)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "grid"), exist_ok=True)
    for name in ("throne", "stand", "rage"):
        g = build_state(name)
        np.save(os.path.join(HERE, "grid", f"{name}.npy"), g)
        Image.fromarray(g, "RGBA").save(os.path.join(HERE, "grid", f"{name}.png"))
        upscale(g).save(os.path.join(HERE, "v2_" + name + ".png"))
    from preview import make_preview
    make_preview([os.path.join(HERE, f"v2_{n}.png") for n in ("throne", "stand", "rage")],
                 os.path.join(HERE, "v2_preview.png"))
