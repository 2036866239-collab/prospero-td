"""Shared helpers for Magnus awakening sprite processing (chroma key -> pixel art)."""
import numpy as np
from PIL import Image

T_LO = 22.0   # green excess <= T_LO  -> fully opaque
T_HI = 85.0   # green excess >= T_HI  -> fully transparent


def chroma_key(im_rgb, t_lo=T_LO, t_hi=T_HI, keep_cyan=True):
    """Key out pure-green (#00FF00) screen from an RGB PIL image. Returns RGBA float arrays."""
    arr = np.asarray(im_rgb.convert("RGB")).astype(np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    excess = g - np.maximum(r, b)
    alpha = np.clip((t_hi - excess) / (t_hi - t_lo), 0.0, 1.0)
    if keep_cyan:
        # bright cyan / white-cyan glow edges (B high) are energy FX, keep them opaque
        glow = (b > 185) & (g > 170) & (r < 215)
        alpha = np.where(glow, np.maximum(alpha, 1.0), alpha)
    # despill: never let green exceed the stronger of red/blue on kept pixels
    g2 = np.where(excess > 0, np.minimum(g, np.maximum(r, b) + 2.0), g)
    arr[..., 1] = g2
    rgba = np.dstack([arr, alpha * 255.0])
    return np.clip(rgba, 0, 255)


def to_pil(rgba_float):
    return Image.fromarray(rgba_float.astype(np.uint8), "RGBA")


def downsample_box(rgba_float, out_size):
    """Premultiplied-alpha area downsample to (w,h). Returns float RGBA with straight alpha."""
    a = rgba_float[..., 3:4] / 255.0
    pm = np.concatenate([rgba_float[..., :3] * a, rgba_float[..., 3:4]], axis=-1)
    chans = []
    for i in range(4):
        im = Image.fromarray(pm[..., i].astype(np.float32), "F").resize(out_size, Image.Resampling.BOX)
        chans.append(np.asarray(im))
    out = np.dstack(chans)
    ao = np.clip(out[..., 3:4], 0, 255)
    rgb = np.where(ao > 0.5, out[..., :3] / np.maximum(ao / 255.0, 1e-4), 0)
    rgba = np.concatenate([np.clip(rgb, 0, 255), ao], axis=-1)
    return rgba


def quantize_rgba(rgba_float, alpha_thresh=110.0, n_colors=56, extra_palette=((12, 10, 14), (255, 255, 255))):
    """Binary alpha + median-cut palette quantization (no dithering). rgba_float: (h,w,4) straight alpha."""
    h, w = rgba_float.shape[:2]
    alpha = rgba_float[..., 3]
    mask = alpha >= alpha_thresh
    rgb = rgba_float[..., :3]
    pix = rgb[mask]
    if len(pix) == 0:
        return np.zeros((h, w, 4), np.uint8)
    # build a PIL image of opaque pixels only for palette computation
    tmp = Image.fromarray(np.clip(pix, 0, 255).astype(np.uint8).reshape(-1, 1, 3), "RGB")
    q = tmp.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[: n_colors * 3], np.uint8).reshape(-1, 3)
    if extra_palette is not None:
        pal = np.vstack([pal, np.array(extra_palette, np.uint8)])
    # assign each opaque pixel to nearest palette entry
    p = np.clip(pix, 0, 255).astype(np.float32)
    d = ((p[:, None, :] - pal[None, :, :].astype(np.float32)) ** 2).sum(-1)
    idx = d.argmin(1)
    out = np.zeros((h, w, 4), np.uint8)
    out[mask, :3] = pal[idx]
    out[mask, 3] = 255
    return out


def trim_bbox(alpha, pad=0):
    ys, xs = np.where(alpha > 0)
    if len(xs) == 0:
        return None
    x0, x1 = xs.min(), xs.max() + 1
    y0, y1 = ys.min(), ys.max() + 1
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
    x1 = min(alpha.shape[1], x1 + pad); y1 = min(alpha.shape[0], y1 + pad)
    return x0, y0, x1, y1


def add_ellipse_shadow(img_u8, cx, cy, rx, ry, alpha=120, color=(10, 8, 12), hard=True, inner=0.62):
    """Dark pixel-style elliptical ground shadow, composited UNDER existing content (alpha-over)."""
    h, w = img_u8.shape[:2]
    out = img_u8.astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    if hard:
        inside = d <= 1.0
        core = d <= inner ** 2
        sh_a = np.where(core, alpha, np.where(inside, alpha * 0.62, 0.0)).astype(np.float32)
    else:
        sh_a = np.clip((1.0 - d) * 2.2, 0, 1) * alpha
    # shadow as an RGBA layer, then composite existing content over it
    src_a = out[..., 3:4] / 255.0
    dst_a = (sh_a / 255.0)[..., None]
    out_rgb = out[..., :3] * src_a + np.array(color, np.float32)[None, None, :] * dst_a * (1 - src_a)
    out_a = src_a + dst_a * (1 - src_a)
    rgb = np.where(out_a > 1e-4, out_rgb / np.maximum(out_a, 1e-4), 0)
    res = np.clip(np.dstack([rgb, out_a * 255.0]), 0, 255).astype(np.uint8)
    return res


def place_bottom_center(src_rgba, canvas_w, canvas_h, bottom_y, cx=None, trim=True):
    """Take low-res RGBA (h,w,4) with binary alpha, trim to bbox, place bottom-center on canvas."""
    a = src_rgba[..., 3]
    if trim:
        bb = trim_bbox(a)
        x0, y0, x1, y1 = bb
        crop = src_rgba[y0:y1, x0:x1]
    else:
        crop = src_rgba
    ch, cw = crop.shape[:2]
    if ch > canvas_h:
        # scale down by integer-ish factor would lose crispness; caller should avoid
        raise ValueError(f"content height {ch} exceeds canvas {canvas_h}")
    if cx is None:
        cx = canvas_w // 2
    px = int(round(cx - cw / 2.0))
    px = max(0, min(canvas_w - cw, px))
    py = canvas_h - bottom_y - ch
    py = max(0, py)
    canvas = np.zeros((canvas_h, canvas_w, 4), np.uint8)
    canvas[py:py + ch, px:px + cw] = crop
    return canvas, (px, py, cw, ch)
