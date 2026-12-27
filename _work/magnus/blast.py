"""Procedural pixel-art psychic blast (1280x720, transparent, additive-friendly): 320x180 grid x4 nearest."""
import os, warnings
warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GW, GH = 320, 180
SCALE = 4

# intensity -> color ramp (deep blue -> cyan -> white-cyan -> white)
RAMP = [(0.00, (10, 30, 120)), (0.10, (20, 78, 196)), (0.24, (32, 128, 236)), (0.40, (58, 186, 250)),
        (0.58, (120, 230, 255)), (0.78, (205, 248, 255)), (0.93, (255, 255, 255))]


def ramp_rgb(E):
    xs = np.array([s[0] for s in RAMP], np.float32)
    cs = np.array([s[1] for s in RAMP], np.float32)
    out = np.zeros(E.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(E, xs, cs[:, c])
    return out


def snap_palette(rgb):
    pal = np.array([s[1] for s in RAMP] + [(150, 240, 255)], np.float32)
    d = ((rgb[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(-1)
    return pal[d.argmin(-1)]


def angle_diff(a, b):
    return np.angle(np.exp(1j * (a - b)))


def build_blast(seed=42):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:GH, 0:GW].astype(np.float32)
    cx, cy = (GW - 1) / 2.0, (GH - 1) / 2.0
    XS = 1.26
    dx = (xx - cx) / XS
    dy = yy - cy
    r = np.sqrt(dx * dx + dy * dy)
    th = np.arctan2(dy, dx * XS)

    # ---------------- core + halo ----------------
    E_core = 1.15 * np.exp(-(r / 13.0) ** 2) + 0.55 * np.exp(-(r / 28.0) ** 2) + 0.11 * np.exp(-(r / 52.0) ** 2)
    E = np.clip(E_core, 0, 1.6)

    # ---------------- flame tongues ----------------
    def spokes_layer(n_sp, r_lo, r_hi, w_lo, w_hi, a_lo, a_hi, pow_ang, pow_frac, gain):
        E_fl = np.zeros_like(E)
        for k in range(n_sp):
            a = 2 * np.pi * (k + rng.uniform(-0.38, 0.38)) / n_sp
            R = rng.uniform(r_lo, r_hi)
            W = rng.uniform(w_lo, w_hi)
            A = rng.uniform(a_lo, a_hi)
            d = angle_diff(th, a)
            rr = r * (1.0 + 0.05 * np.sin(th * 7.0 + a * 3.0))   # slightly wavy tongues
            t = rr / R
            frac = np.clip(1.0 - t, 0, 1)
            width = W * frac ** 0.70 * (1.0 + 0.22 * np.sin(t * 8.0 + a * 4.0)) + 0.016
            ang = np.clip(1.0 - np.abs(d) / width, 0, 1)
            turb = 0.82 + 0.18 * np.sin(t * 9.0 + a * 5.0)
            v = A * gain * ang ** pow_ang * frac ** pow_frac * turb
            v = np.where((t >= 0) & (t <= 1), v, 0)
            hot = np.where((t < 0.70) & (np.abs(d) < width * 0.38), v * 1.5, 0)
            E_fl = np.maximum(E_fl, np.maximum(v, hot))
        return np.clip(E_fl, 0, 1.0)

    # broad inner fire petals hugging the core, then long jagged outer tongues
    E_petals = spokes_layer(15, 30, 44, 0.17, 0.33, 0.75, 0.95, 0.85, 0.55, 1.08)
    E_long = spokes_layer(26, 54, 90, 0.075, 0.17, 0.78, 1.0, 0.95, 0.55, 1.30)
    E = np.maximum(E, np.maximum(E_petals, E_long))

    # ---------------- shock rings (broken arcs) ----------------
    def ring(rr0, thick, on, off, strength, phase):
        wob = 1.0 + 0.018 * np.sin(th * 5.0 + phase) + 0.010 * np.sin(th * 9.0 + phase * 2.0)
        t = (r / wob - rr0) / thick
        ring_m = np.exp(-(t * t))
        m = np.mod(th + phase, on + off) < on
        dash = np.mod(th + phase, on + off) < on * 0.42
        out = np.where(m, ring_m * strength, 0)
        return np.maximum(out, np.where(dash, ring_m * min(1.0, strength + 0.22), 0))

    E_ring = np.maximum.reduce([
        ring(33.0, 2.4, 0.95, 0.42, 0.96, 0.4),
        ring(50.0, 1.9, 0.55, 0.55, 0.78, 1.7),
        ring(67.0, 1.5, 0.34, 0.72, 0.55, 3.1),
        ring(80.0, 1.2, 0.22, 0.85, 0.36, 0.9),
    ])
    E = np.maximum(E, E_ring)

    # ---------------- streaks (radial speed lines) ----------------
    E_st = np.zeros_like(E)
    for k in range(52):
        a = rng.uniform(-np.pi, np.pi)
        r0 = rng.uniform(20, 76)
        L = rng.uniform(5, 17)
        w = rng.uniform(0.65, 1.35)
        pa = dx * np.sin(a) - dy * np.cos(a)
        qa = dx * np.cos(a) + dy * np.sin(a)
        m = (np.abs(pa) < w) & (qa > r0) & (qa < r0 + L)
        v = m * (rng.uniform(0.45, 0.85) * (1.0 - np.clip((qa - r0) / L, 0, 1) * 0.55))
        E_st = np.maximum(E_st, v)
    E = np.maximum(E, E_st)

    # ---------------- crystal shards ----------------
    E_sh = np.zeros_like(E)
    for k in range(50):
        a = rng.uniform(-np.pi, np.pi)
        rr0 = rng.uniform(24, 80)
        L = rng.uniform(4.2, 12.5) * (1.0 - rr0 / 140.0)
        Wd = L * rng.uniform(0.34, 0.5)
        px, py = rr0 * np.cos(a), rr0 * np.sin(a)
        ux, uy = xx - (cx + px * XS), yy - (cy + py)
        ca, sa = np.cos(a), np.sin(a)
        q = (ux * ca + uy * sa)             # along radial
        p = -ux * sa + uy * ca              # tangential
        # slight tilt so shards don't all point exactly radially
        tilt = rng.uniform(-0.35, 0.35)
        q2 = q * np.cos(tilt) + p * np.sin(tilt)
        p2 = -q * np.sin(tilt) + p * np.cos(tilt)
        inside = (np.abs(q2) / L + np.abs(p2) / Wd) <= 1.0
        if not inside.any():
            continue
        facet = np.where(p2 > 0, 0.72, 0.52) + 0.30 * (1.0 - np.abs(q2) / L)
        ridge = np.abs(p2) < max(0.55, Wd * 0.16)
        val = np.where(ridge & inside, 0.98, facet)
        E_sh = np.maximum(E_sh, np.where(inside, val, 0))
        # soft glow around shard (1px halo)
        halo = (np.abs(q2) / (L + 1.6) + np.abs(p2) / (Wd + 1.6)) <= 1.0
        E_sh = np.maximum(E_sh, np.where(halo & ~inside, 0.30, 0))
    E = np.maximum(E, E_sh)

    # ---------------- sparks ----------------
    E_sp = np.zeros_like(E)
    for k in range(200):
        a = rng.uniform(-np.pi, np.pi)
        rr0 = rng.uniform(18, 88) ** 1.0
        px = int(round(cx + XS * rr0 * np.cos(a)))
        py = int(round(cy + rr0 * np.sin(a)))
        if 3 <= px < GW - 3 and 3 <= py < GH - 3:
            v = rng.uniform(0.55, 1.0)
            E_sp[py, px] = max(E_sp[py, px], v)
            if rng.random() < 0.28:
                E_sp[py, px + 1] = max(E_sp[py, px + 1], v * 0.7)
                E_sp[py + 1, px] = max(E_sp[py + 1, px], v * 0.55)
    E = np.maximum(E, E_sp)

    # ---------------- edge window: fully transparent at canvas border ----------------
    m = 14.0
    wx = np.clip(np.minimum(xx, GW - 1 - xx) / m, 0, 1)
    wy = np.clip(np.minimum(yy, GH - 1 - yy) / m, 0, 1)
    win = wx * wy
    win = win * win * (3 - 2 * win)
    E = E * win

    # ---------------- posterize & palette snap ----------------
    E = np.clip(E, 0, 1.0)
    E = np.round(E * 16) / 16.0
    rgb = snap_palette(ramp_rgb(E))
    alpha = np.clip(E * 1.14, 0, 1)
    alpha = np.round(alpha * 16) / 16.0
    alpha = np.where(E <= 0, 0, alpha)
    out = np.zeros((GH, GW, 4), np.uint8)
    out[..., :3] = np.where((alpha > 0)[..., None], rgb, 0).astype(np.uint8)
    out[..., 3] = (alpha * 255).round().astype(np.uint8)
    return out


if __name__ == "__main__":
    g = build_blast()
    up = Image.fromarray(g, "RGBA").resize((GW * SCALE, GH * SCALE), Image.Resampling.NEAREST)
    up.save(os.path.join(HERE, "v1_blast.png"))
    Image.fromarray(g, "RGBA").save(os.path.join(HERE, "grid", "blast.png"))
    # dark preview
    bg = Image.new("RGBA", up.size, (45, 45, 52, 255))
    Image.alpha_composite(bg, up).convert("RGB").save(os.path.join(HERE, "v1_blast_dark.png"))
    # additive preview on dark
    arr_up = np.asarray(up).astype(np.float32)
    a = arr_up[..., 3:4] / 255.0
    dark = np.array([26, 28, 44], np.float32)[None, None, :]
    add = np.clip(dark + arr_up[..., :3] * a, 0, 255).astype(np.uint8)
    Image.fromarray(add, "RGB").save(os.path.join(HERE, "v1_blast_add.png"))
    print("blast alpha coverage %.1f%%" % (100 * (g[..., 3] > 0).mean()),
          "corners", [tuple(g[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1))],
          "center", tuple(g[GH // 2, GW // 2]))
