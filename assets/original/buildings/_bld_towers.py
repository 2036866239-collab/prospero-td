"""v4 tower definitions (Thousand Sons). Art grid 128x160 (sanctuary 160x160).

Each tower_* function returns dict(art=Art, platform_px=(artx, arty) | None, emit_px=(artx, arty))
coordinates in ART pixels (canvas px = art * 2).
"""
from __future__ import annotations

import math
import random

import numpy as np

from _bld_core import *  # noqa
from _bld_core import (Art, R, R as _R, clamp, lerp, smooth, h2, ramp_at, bevel_lvl, paint_bevel, cyl_lvl, paint_cyl,
                       brick_paint, rivet, crack, glow, glow_px, spark, circle_pts, gold_band, glyph_px, glyph_ring,
                       crystal, ice_shard, flame_shape,
                       OUT, OUT2, OUT3, STONE, STONE_W, GOLD, RED, BRONZE, STEEL, CYAN, ICE, FLAME, WARM, WOOD, IVORY)


# ====================================================================== shared ornaments
def rect_mask(art, x0, y0, x1, y1):
    m = np.zeros((art.H, art.W), bool)
    m[max(0, int(round(y0))):min(art.H, int(round(y1)) + 1), max(0, int(round(x0))):min(art.W, int(round(x1)) + 1)] = True
    return m


def horus_eye(art, cx, cy, rx, ry, span=20.0, blades=3, glow_it=True, seed=0, gold=GOLD, cyan=CYAN, iris=True):
    """Golden winged Eye emblem centred at (cx, cy). Wings spread +-span px when span > 0."""
    if span > 0.5:
        for sgn in (-1, 1):
            for i in range(blades):
                t = i / max(1, blades - 1)
                y0 = cy - ry * 0.15 + (i - (blades - 1) / 2.0) * (ry * 0.80)
                L = span * (1.0 - 0.18 * i)
                p0 = (cx + sgn * rx * 0.70, y0)
                p1 = (cx + sgn * (rx * 0.70 + L * 0.50), y0 - 2.2 + i * 0.5)
                p2 = (cx + sgn * (rx * 0.70 + L), y0 + 0.9 - i * 0.6)
                p3 = (cx + sgn * (rx * 0.70 + L * 0.45), y0 + 2.0 + i * 0.25)
                pts = [p0, p1, p2, p3]
                m = art.m_poly(pts)
                art.ink(m)
                paint_bevel(art, m, gold, base=0.60, top=0.24, left=0.0, bot=0.24, right=0.0, fall=1.6,
                            noise=0.2, seed=seed + i, ink=False)
    # eye almond
    eye_pts = [(cx - rx, cy), (cx - rx * 0.55, cy - ry), (cx, cy - ry * 1.12), (cx + rx * 0.55, cy - ry),
               (cx + rx, cy), (cx + rx * 0.55, cy + ry), (cx, cy + ry * 1.12), (cx - rx * 0.55, cy + ry)]
    m = art.m_poly(eye_pts)
    art.ink(m)
    paint_bevel(art, m, gold, base=0.58, top=0.30, left=0.14, bot=0.30, right=0.14, fall=1.6, ink=False)
    inner = art.m_poly([(cx - rx * 0.80, cy), (cx - rx * 0.44, cy - ry * 0.62), (cx, cy - ry * 0.70),
                        (cx + rx * 0.44, cy - ry * 0.62), (cx + rx * 0.80, cy), (cx + rx * 0.44, cy + ry * 0.62),
                        (cx, cy + ry * 0.70), (cx - rx * 0.44, cy + ry * 0.62)])
    art.set(inner, R(IVORY)[-1])
    if iris:
        ir = max(1.2, min(rx * 0.44, ry * 1.0))
        art.set(art.m_ell(cx, cy, ir, ir * 0.95), R(cyan)[6])
        art.set(art.m_ell(cx, cy, ir, ir * 0.95) & ~art.m_ell(cx, cy, ir * 0.62, ir * 0.62), R(cyan)[3])
        art.set(art.m_ell(cx, cy, max(0.8, ir * 0.40), max(1.0, ir * 0.66)), R(cyan)[0])
        art.px(round(cx - ir * 0.42), round(cy - ir * 0.40), R(cyan)[-1])
    lid = art.m_line([(cx - rx * 0.88, cy - ry * 0.22), (cx - rx * 0.40, cy - ry * 0.98), (cx, cy - ry * 1.06),
                      (cx + rx * 0.40, cy - ry * 0.98), (cx + rx * 0.88, cy - ry * 0.22)], 0.9, cap=False, thr=0.35)
    ys, xs = np.nonzero(lid & art.a)
    art.rgb[ys, xs] = R(OUT)
    if glow_it:
        glow(art, cx, cy, max(10.0, rx * 2.4), R(cyan)[5], 0.34)


def arch_pts(cx, y_spring, hw, h_bot, f=0.0):
    """Arched opening outline: semicircle on top of a rectangle (spring line y_spring)."""
    r = hw + f
    pts = [(cx - r, y_spring + h_bot + f), (cx + r, y_spring + h_bot + f), (cx + r, y_spring)]
    for i in range(1, 16):
        a = math.pi * i / 16
        pts.append((cx + math.cos(a) * r, y_spring - math.sin(a) * r))
    pts += [(cx - r, y_spring)]
    return pts


def platform_deck(art, cx, cy, rx, ry, thick=3.2, top_ramp=IVORY, rim_ramp=GOLD, rune_col=None,
                  maxed=False, seed=5, tiles=True, calmer=True):
    """Round standing deck: golden lip + tiled ivory top face + glowing rune circle. Returns top-face mask."""
    rune_col = R(CYAN)[6] if rune_col is None else rune_col
    hull = [(cx - rx, cy), (cx, cy - ry), (cx + rx, cy), (cx + rx, cy + thick), (cx, cy + thick + ry), (cx - rx, cy + thick)]
    full = art.m_poly(hull)
    art.ink(full)
    top = art.m_ell(cx, cy, rx, ry)
    side = full & ~top
    paint_cyl(art, side, rim_ramp, base=0.36, peak=0.56, peak_at=0.30, width=0.28, floor=0.24, ink=False)
    # dark shadow line right under the lip
    sh = art.rim(side, "b") & side
    art.set(sh, R(rim_ramp)[1])
    # top face: tiled ivory-gold
    lv = bevel_lvl(art, top, base=0.60, top=0.08, left=0.10, bot=0.24, right=0.14, fall=2.0) * (len(top_ramp) - 1)
    art.set(top, ramp_at(top_ramp, lv))
    if tiles:
        ys, xs = np.nonzero(top)
        for y, x in zip(ys, xs):
            if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                art.rgb[y, x] = art.rgb[y, x] * 0.84
    # golden rim ring along the top ellipse
    ring = top & ~art.m_ell(cx, cy + 0.5, rx - 2.2, max(0.6, ry - 1.5))
    if ring.any():
        lv2 = bevel_lvl(art, ring, base=0.60, top=0.24, left=0.0, bot=0.26, right=0.16, fall=1.6) * (len(rim_ramp) - 1)
        art.set(ring, ramp_at(rim_ramp, lv2))
        art.set(art.rim(ring, "t") & ring & (np.arange(art.W)[None, :] < cx + rx * 0.15), R(rim_ramp)[-2])
    # rune circle on the face
    irx, iry = rx - 5.0, max(1.5, ry - 2.9)
    if irx > 4 and iry > 1.2:
        rr = art.m_ring(cx, cy - 0.2, irx, iry, 0.9) & top & ~ring
        art.set(rr, R(CYAN)[3] if calmer else R(CYAN)[5])
        idx = [0, 4, 2, 6, 1, 3, 5] if not maxed else [12, 0, 4, 2, 6, 1, 3, 5, 7]
        glyph_ring(art, cx, cy - 0.5, irx - 2.6, max(0.6, iry - 1.7), idx, rune_col, 1.0, 28, 152)
        # centre standing disc (subtle)
        dc = art.m_ell(cx, cy, 6.0, max(1.3, ry * 0.42)) & top & ~ring
        art.set(dc, R(top_ramp)[2] * 0.55 + R(top_ramp)[4] * 0.45)
        art.set(art.m_ell(cx, cy, 6.0, max(1.3, ry * 0.42)) & ~art.m_ell(cx, cy, 4.6, max(0.8, ry * 0.26)) & top & ~ring, R(CYAN)[4])
        art.set(art.m_ell(cx, cy, 2.0, max(0.6, ry * 0.14)) & top & ~ring, R(CYAN)[5])
    return top


def round_tower(art, cx, y_top, y_bot, rx, ramp=RED, seed=0, ink=True, base=0.46, peak=0.62, floor=0.26,
                right_k=0.14, top_face=True):
    """Cylindrical tower drum (rounded bottom bulge, slightly rounded top). Returns silhouette mask."""
    ry = rx * 0.30
    m = rect_mask(art, cx - rx, y_top, cx + rx, y_bot) | art.m_ell(cx, y_top + ry, rx, ry) | art.m_ell(cx, y_bot, rx, ry * 0.9)
    if ink:
        art.ink(m)
    paint_cyl(art, m, ramp, base=base, peak=peak, peak_at=0.30, width=0.28, floor=floor, right_k=right_k, ink=False)
    if top_face:
        # rim highlight along the top arc
        arc = art.m_arc(cx, y_top + ry, rx - 0.6, ry - 0.4, 200, 340, 1.4) & m
        art.set(arc, R(ramp)[-2])
    return m


def band_in(art, sil, y0, y1, ramp=GOLD, rivets=0, seed=0, ink_lines=True, rivet_big=False):
    """Horizontal metal band clipped to a silhouette (cylindrical shading + ink edges)."""
    Y = np.arange(art.H)[:, None]
    X = np.arange(art.W)[None, :]
    m = sil & (Y >= y0) & (Y <= y1)
    if ink_lines:
        art.set(sil & ((Y == math.floor(y0) - 1) | (Y == math.floor(y1) + 1)), R(OUT))
    if not m.any():
        return m
    n = len(ramp)
    lv = cyl_lvl(art, m, base=0.48, peak=0.58, peak_at=0.30, width=0.28, floor=0.34, right_k=0.12) * (n - 1)
    art.set(m, ramp_at(ramp, lv))
    art.set(art.rim(m, "t") & m, R(ramp)[-2])
    art.set(art.rim(m, "b") & m, R(ramp)[1])
    if rivets:
        bb = art.bbox(m)
        for i in range(rivets):
            rxp = lerp(bb[0] + 3.2, bb[2] - 3.2, i / max(1, rivets - 1)) if rivets > 1 else (bb[0] + bb[2]) / 2
            rivet(art, rxp - (1 if rivet_big else 0), (y0 + y1) / 2.0 - (1 if rivet_big else 0.5), ramp, big=rivet_big)
    return m


def arch_window(art, cx, y_spring, hw, h_bot, kind="warm", frame=GOLD, seed=0, glow_it=True, f=1.8, bars=True):
    """Arched window/door: bevelled frame + glowing interior + dark mullions."""
    ramp = WARM if kind == "warm" else CYAN
    n = len(ramp)
    fm = art.m_poly(arch_pts(cx, y_spring, hw, h_bot, f))
    art.ink(fm)
    paint_bevel(art, fm, frame, base=0.54, top=0.26, left=0.16, bot=0.28, right=0.18, fall=2.0, noise=0.15, seed=seed, ink=False)
    im_ = art.m_poly(arch_pts(cx, y_spring, hw - 0.6, h_bot - 0.6, 0))
    art.ink(im_, color=OUT)
    bb = art.bbox(im_)
    for y in range(bb[1], bb[3] + 1):
        for x in range(bb[0], bb[2] + 1):
            if not im_[y, x]:
                continue
            dx = (x - cx) / max(1.0, hw)
            dy = (y - y_spring) / max(1.0, h_bot)
            if kind == "warm":
                k = 0.25 + 2.9 * smooth(1 - abs(dx) * 1.12) * (0.34 + 0.66 * dy) + (h2(x, y, seed) - 0.5) * 0.7
            else:
                k = 2.4 + 3.4 * smooth(1 - abs(dx) * 1.15) * (0.75 + 0.25 * (1 - dy)) + (h2(x, y, seed) - 0.5) * 0.8
            art.rgb[y, x] = R(ramp)[clamp(int(round(k)), 0, n - 1)]
            art.a[y, x] = True
    if bars:
        bar_col = R(OUT) if kind == "warm" else R(CYAN)[1]
        for (pts, w) in (([(cx, y_spring - hw + 1.0), (cx, y_spring + h_bot - 0.5)], 1.7),
                         ([(cx - hw + 1.0, y_spring + 0.6), (cx + hw - 1.0, y_spring + 0.6)], 1.2)):
            bm = art.m_line(pts, w, cap=False, thr=0.35) & im_
            ys, xs = np.nonzero(bm)
            art.rgb[ys, xs] = bar_col
    if glow_it:
        glow(art, cx, y_spring + h_bot * 0.5, max(hw * 2.2, h_bot * 0.85), R(ramp)[5], 0.13)
    return fm


def slit(art, cx, y0, y1, w=2.4, ramp=CYAN, glow_it=True, frame=None):
    """Narrow glowing rune slit window."""
    m = rect_mask(art, cx - w / 2.0, y0, cx + w / 2.0, y1)
    m |= art.m_ell(cx, y0, w / 2.0, w / 2.0)
    m |= art.m_ell(cx, y1, w / 2.0, w / 2.0)
    if frame is not None:
        fm = art.dilate(m, 1) & ~m
        art.set(fm, frame)
    art.set(art.dilate(m, 1) & ~m, R(OUT))
    n = len(ramp)
    for y in range(int(y0) - 1, int(y1) + 2):
        for x in range(int(cx - w / 2.0 - 2), int(cx + w / 2.0 + 3)):
            xi, yi = x, y
            if 0 <= xi < art.W and 0 <= yi < art.H and m[yi, xi]:
                t = (yi - y0) / max(1.0, y1 - y0)
                dx = abs(xi - cx) / max(0.8, w / 2.0)
                k = (n - 3) + 2.2 * (1 - dx) + (h2(xi, yi, 3) - 0.5) - 0.8 * abs(t - 0.5)
                art.rgb[yi, xi] = R(ramp)[clamp(int(round(k)), 0, n - 1)]
                art.a[yi, xi] = True
    if glow_it:
        glow(art, cx, (y0 + y1) / 2.0, max(6.0, (y1 - y0) * 0.75), R(ramp)[5], 0.24)
    return m


def cannon(art, cx, y_top, y_base, w, maxed=False, seed=0, glow_col=None, barrel_ramp=STEEL):
    """Vertical storm-bolter cannon: muzzle ring on top, ribbed barrel, gold collars, cyan coils."""
    glow_col = R(CYAN)[5] if glow_col is None else glow_col
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    # ---- barrel shaft
    mb = rect_mask(art, x0, y_top + 7, x1, y_base)
    paint_cyl(art, mb, barrel_ramp, base=0.44, peak=0.60, peak_at=0.30, width=0.26, floor=0.24, right_k=0.10)
    # vertical specular line
    hl = art.m_line([(lerp(x0, x1, 0.30), y_top + 8), (lerp(x0, x1, 0.30), y_base - 2)], 0.9, cap=False, thr=0.35) & mb
    ys, xs = np.nonzero(hl)
    art.rgb[ys, xs] = R(barrel_ramp)[-2]
    # dark right edge line
    hl2 = art.m_line([(x1 - 0.9, y_top + 8), (x1 - 0.9, y_base - 1)], 0.8, cap=False, thr=0.35) & mb
    ys, xs = np.nonzero(hl2)
    art.rgb[ys, xs] = R(barrel_ramp)[0]
    # ---- cyan energy coils (glowing rings, slightly wider than the barrel)
    coil_ys = [y_top + 16, y_top + 23, y_top + 34] if maxed else [y_top + 17, y_top + 27]
    for i, cyy in enumerate(coil_ys):
        mc = art.m_poly([(x0 - 1.2, cyy), (x1 + 1.2, cyy), (x1 + 1.2, cyy + 3), (x0 - 1.2, cyy + 3)])
        art.ink(mc)
        paint_cyl(art, mc, CYAN, base=0.52, peak=0.58, peak_at=0.30, width=0.30, floor=0.46, ink=False)
        art.set(art.rim(mc, "t") & mc, R(CYAN)[-2])
        glow(art, cx, cyy + 1.5, 11.0, glow_col, 0.40)
    # ---- gold collar ring just above turret
    gy = y_base - 9
    gold_band(art, x0 - 1.8, gy, x1 + 1.8, gy + 3.4, GOLD, rivets=0)
    # ---- muzzle block
    mx0, mx1 = x0 - (3.6 if maxed else 2.6), x1 + (3.6 if maxed else 2.6)
    mt = y_top
    mm = art.m_poly([(mx0, mt + 9.5), (mx1, mt + 9.5), (mx1 - 0.8, mt + 2.0), (mx0 + 0.8, mt + 2.0)])
    art.ink(mm)
    if maxed:
        paint_cyl(art, mm, barrel_ramp, base=0.50, peak=0.62, peak_at=0.30, width=0.28, floor=0.26, ink=False)
        # gold side rings on muzzle brake
        gold_band(art, mx0 - 1.0, mt + 6.2, mx1 + 1.0, mt + 8.6, GOLD, rivets=0)
        # vent slots
        for vx in (mx0 + 1.8, mx1 - 2.6):
            vs = rect_mask(art, vx, mt + 2.6, vx + 1.2, mt + 5.4)
            art.set(vs, R(OUT))
    else:
        paint_cyl(art, mm, GOLD, base=0.50, peak=0.62, peak_at=0.30, width=0.28, floor=0.30, ink=False)
    # muzzle mouth ellipse (rim + bore)
    mrim = art.m_ell(cx, mt + 2.2, (mx1 - mx0) / 2.0 - 0.4, 2.5)
    art.ink(mrim, color=OUT)
    paint_bevel(art, mrim, GOLD, base=0.62, top=0.26, left=0.10, bot=0.26, right=0.12, fall=1.4, ink=False)
    mbore = art.m_ell(cx, mt + 2.6, (mx1 - mx0) / 2.0 - 2.6, 1.45)
    art.set(mbore, R(OUT))
    # faint psychic glint deep in the bore
    gl = art.m_ell(cx, mt + 3.1, max(0.8, (mx1 - mx0) / 2.0 - 4.2), 0.6) & mbore
    art.set(gl, R(CYAN)[4])
    glow(art, cx, mt + 3.5, 7.0 if not maxed else 9.5, glow_col, 0.30)


def banner(art, x0, x1, y0, y1, kind="red", emblem=True, seed=0, swallow=True, cyan=CYAN):
    """Hanging cloth banner with folds, gold top rod and emblem."""
    ramp = RED if kind == "red" else CYAN
    pts = [(x0, y0), (x1, y0), (x1, y1 - (5 if swallow else 0))]
    if swallow:
        midx = (x0 + x1) / 2.0
        pts += [(midx, y1 - 9), (x0, y1 - 5)]
    else:
        pts += [(x0, y1)]
    m = art.m_poly(pts)
    art.ink(m)
    n = len(ramp)
    bb = art.bbox(m)
    for y in range(bb[1], bb[3] + 1):
        for x in range(bb[0], bb[2] + 1):
            if not m[y, x]:
                continue
            t = (x - bb[0]) / max(1, bb[2] - bb[0])
            fold = 0.5 + 0.5 * math.sin(t * math.pi * 2.4 + seed)
            k = (n - 4) + 1.2 * fold - 1.8 * abs(t - 0.35) * 1.4
            k -= 0.02 * (y - bb[1])
            if x == bb[0] + 1 or x == bb[2] - 1:
                k = n - 2 if x == bb[0] + 1 else n - 5
            art.rgb[y, x] = R(ramp)[clamp(int(round(k)), 0, n - 1)]
            art.a[y, x] = True
    # gold top rod
    gold_band(art, x0 - 1.5, y0 - 2.5, x1 + 1.5, y0 + 0.8, GOLD, rivets=0)
    # bottom gold hem
    hem = art.m_line([(bb[0] + 1, bb[3] - 2.0), (bb[2] - 1, bb[3] - 2.0)], 0.9, cap=False, thr=0.35) & m
    ys, xs = np.nonzero(hem)
    art.rgb[ys, xs] = R(GOLD)[6]
    if emblem:
        ecx = (x0 + x1) / 2.0
        ecy = y0 + (y1 - y0) * 0.42
        if kind == "red":
            horus_eye(art, ecx, ecy, 4.6, 2.4, span=0.0, glow_it=True, seed=seed)
        else:
            horus_eye(art, ecx, ecy, 4.8, 2.5, span=0.0, glow_it=False, seed=seed)


def flag(art, px, top_y, length=26.0, h=13.0, kind="cyan", wave=2.0, seed=0, emblem=True, pole_bottom=None,
         swallow=True):
    """Pole + waving flag to the right of the pole. Returns pole top point."""
    pole_bottom = top_y + 46 if pole_bottom is None else pole_bottom
    # pole
    mp = art.m_line([(px, top_y), (px, pole_bottom)], 1.6, cap=True)
    art.ink(mp)
    paint_cyl(art, mp, STEEL, base=0.46, peak=0.56, peak_at=0.30, width=0.30, floor=0.30, ink=False)
    # gold finial ball
    mf = art.m_ell(px, top_y - 1.4, 2.1, 2.1)
    art.ink(mf)
    paint_bevel(art, mf, GOLD, base=0.58, top=0.30, left=0.22, bot=0.26, right=0.20, fall=1.4, ink=False)
    ramp = CYAN if kind == "cyan" else RED
    n = len(ramp)
    # wavy cloth polygon
    top_pts, bot_pts = [], []
    seg = 12
    for i in range(seg + 1):
        t = i / seg
        yy_t = top_y + 1.0 + wave * math.sin(t * 4.6 + seed) * t
        yy_b = top_y + 1.0 + h + wave * 1.35 * math.sin(t * 4.6 + 0.7 + seed) * t
        xx = px + 1.0 + t * length
        if swallow and i == seg:
            top_pts.append((xx, yy_t))
            bot_pts.append((xx, yy_b))
            continue
        top_pts.append((xx, yy_t))
        bot_pts.append((xx, yy_b))
    pts = top_pts + bot_pts[::-1]
    if swallow:
        mid = (px + 1.0 + length * 0.82, top_y + 1.0 + h * 0.5 + wave * 0.5)
        # notch: build explicit outline
        pts = top_pts + [mid, bot_pts[-1]] + bot_pts[-2::-1]
    m = art.m_poly(pts)
    art.ink(m)
    bb = art.bbox(m)
    for y in range(bb[1], bb[3] + 1):
        for x in range(bb[0], bb[2] + 1):
            if not m[y, x]:
                continue
            t = (x - bb[0]) / max(1, (bb[2] - bb[0]))
            wv = math.sin(t * 4.6 + (y - top_y) * 0.16 + seed)
            k = (n - 4) + 1.5 * wv - 1.0 * abs(y - (top_y + h * 0.45)) / h
            art.rgb[y, x] = R(ramp)[clamp(int(round(k)), 0, n - 1)]
            art.a[y, x] = True
    # gold hoist band near pole & border line
    hoist = m & (np.arange(art.W)[None, :] <= px + 3.0) & (np.arange(art.W)[None, :] >= px + 1.0)
    art.set(hoist, ramp_at(GOLD, bevel_lvl(art, hoist, base=0.56, top=0.24, left=0, bot=0.24, right=0.0, fall=1.4) * (len(GOLD) - 1)))
    if emblem:
        ex = px + 1.0 + length * 0.42
        ey = top_y + 1.0 + h * 0.5
        # gold eye with cyan iris on cyan flag; invert colours subtly
        horus_eye(art, ex, ey, 4.2, 2.2, span=0.0, glow_it=False, seed=seed)


# ====================================================================== 1. RUBRIC MARINE BASTION
def tower_rubric(lv):
    mx = (lv == "max")
    art = Art(128, 160)
    cx = 64
    sd = 201 if mx else 200

    # ---------------- stepped black-stone plinth
    m = art.m_poly([(4, 151), (124, 151), (124, 160), (4, 160)])
    brick_paint(art, m, STONE_W, bw=13, bh=4, base=0.58, seed=sd + 1, jit=0.36, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE_W)[-2])
    art.set(art.rim(m, "b") & m, R(STONE_W)[0])

    m = art.m_poly([(12, 145), (116, 145), (116, 152), (12, 152)])
    brick_paint(art, m, STONE, bw=12, bh=4, base=0.56, seed=sd + 2, jit=0.32, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE)[-2])
    art.set(art.rim(m, "b") & m, R(STONE)[0])

    gold_band(art, 18, 141.5, 110, 147, GOLD, rivets=8 if mx else 7)

    # ---------------- keep (black-stone masonry, battered walls)
    top_y = 96
    kx0b, kx1b = (18, 110) if not mx else (16, 112)
    kx0t, kx1t = (26, 102) if not mx else (24, 104)
    m = art.m_poly([(kx0b, 147), (kx1b, 147), (kx1t, top_y), (kx0t, top_y)])
    brick_paint(art, m, STONE, bw=10, bh=5, base=0.54, seed=sd + 3, jit=0.48, hl=0.85, chip=0.08,
                col_grad=0.26, row_grad=0.12)
    art.set(art.rim(m, "l") & m, R(STONE)[5])
    art.set(art.rim(m, "r") & m, R(STONE)[1])
    crack(art, [(33, 128), (37, 131), (35, 136), (39, 140)], R(STONE)[0] * 0.55, R(STONE)[5])
    crack(art, [(95, 110), (92, 115), (95, 119)], R(STONE)[0] * 0.55, R(STONE)[5])
    crack(art, [(96, 132), (93, 137)], R(STONE)[0] * 0.55, R(STONE)[5])

    # ---------------- red lacquered panel with winged eye
    px0, px1, py0, py1 = (37, 91, 99, 121) if not mx else (33, 95, 98, 121)
    fm = rect_mask(art, px0, py0, px1, py1)
    art.ink(fm)
    paint_bevel(art, fm, GOLD, base=0.52, top=0.26, left=0.16, bot=0.28, right=0.18, fall=2.2, noise=0.15, seed=sd + 5, ink=False)
    in0 = rect_mask(art, px0 + 2.6, py0 + 2.6, px1 - 2.6, py1 - 2.6)
    art.ink(in0, color=OUT)
    paint_bevel(art, in0, RED, base=0.46, top=0.22, left=0.14, bot=0.26, right=0.16, fall=2.4, vgrad=0.05,
                noise=0.22, seed=sd + 6, ink=False)
    for rx_, ry_ in ((px0 + 1.4, py0 + 1.4), (px1 - 3.4, py0 + 1.4), (px0 + 1.4, py1 - 3.4), (px1 - 3.4, py1 - 3.4)):
        rivet(art, rx_, ry_, GOLD, big=True)
    ecy = (py0 + py1) / 2.0 + 0.5
    horus_eye(art, cx, ecy, 6.0 if not mx else 6.8, 3.2 if not mx else 3.6, span=13 if not mx else 17,
              blades=3, glow_it=True, seed=sd)
    glyph_px(art, px0 + 5.0, py0 + 4.5, 2, R(CYAN)[6])
    glyph_px(art, px1 - 9.8, py0 + 4.5, 2, R(CYAN)[6])
    glyph_px(art, px0 + 5.0, py1 - 11.2, 4, R(CYAN)[6])
    glyph_px(art, px1 - 9.8, py1 - 11.2, 4, R(CYAN)[6])

    # ---------------- arched gate (gold frame, warm interior, portcullis)
    gw = 8.0 if not mx else 9.0
    spring = 135.5
    hbot = 11.5
    fm = art.m_poly(arch_pts(cx, spring, gw, hbot, 3.2))
    art.ink(fm)
    paint_bevel(art, fm, GOLD, base=0.52, top=0.26, left=0.16, bot=0.28, right=0.18, fall=2.2, noise=0.18, seed=sd + 7, ink=False)
    dm = art.m_poly(arch_pts(cx, spring, gw - 0.4, hbot - 0.4, 0))
    art.ink(dm, color=OUT)
    bb = art.bbox(dm)
    for y in range(bb[1], bb[3] + 1):
        for x in range(bb[0], bb[2] + 1):
            if not dm[y, x]:
                continue
            t = (y - bb[1]) / max(1, bb[3] - bb[1])
            k = 0.6 + 3.8 * t + (h2(x // 3, y // 2, sd) - 0.5) * 1.2
            art.rgb[y, x] = R(WARM)[clamp(int(round(k)), 0, len(WARM) - 1)]
    # portcullis: dark iron bars + cross bars
    for bx in [cx - gw + 2.4, cx - 0.6, cx + gw - 2.4]:
        bar = art.m_line([(bx, spring + hbot - 0.5), (bx, spring - math.sqrt(max(0.0, (gw - 2.2) ** 2 - (bx - cx) ** 2)))], 1.25, cap=False, thr=0.4) & dm
        ys, xs = np.nonzero(bar)
        art.rgb[ys, xs] = R(BRONZE)[0]
        art.rgb[ys.min(), xs[ys == ys.min()]] = R(BRONZE)[3]
    for by in (spring + 2.5, spring + 7.2):
        bar = art.m_line([(cx - gw, by), (cx + gw, by)], 1.15, cap=False, thr=0.4) & dm
        ys, xs = np.nonzero(bar)
        art.rgb[ys, xs] = R(BRONZE)[1]
    glow(art, cx, spring + hbot - 4, 12.0, R(WARM)[5], 0.24)
    # keystone cyan gem
    ky = spring - gw - 3.2 + 1.2
    km = art.m_ell(cx, ky, 2.3, 2.6)
    art.ink(km)
    art.set(km, R(CYAN)[5])
    art.set(art.m_ell(cx - 0.3, ky - 0.5, 1.0, 1.1) & km, R(CYAN)[-1])
    glow(art, cx, ky, 6.0, R(CYAN)[5], 0.26)
    # tiny gold rosettes on frame haunches
    for sgn in (-1, 1):
        rivet(art, cx + sgn * (gw + 1.9) - 1, spring + 4.0, GOLD, big=True)

    # ---------------- gold corner pilasters
    for sgn in (-1, 1):
        if sgn < 0:
            pts = [(kx0b, 146), (kx0b + 7.5, 146), (kx0t + 6.5, top_y + 1), (kx0t - 1.5, top_y + 1)]
        else:
            pts = [(kx1b - 7.5, 146), (kx1b, 146), (kx1t + 1.5, top_y + 1), (kx1t - 6.5, top_y + 1)]
        pm = art.m_poly(pts)
        art.ink(pm)
        n = len(GOLD)
        bb = art.bbox(pm)
        for y in range(bb[1], bb[3] + 1):
            for x in range(bb[0], bb[2] + 1):
                if not pm[y, x]:
                    continue
                row = np.nonzero(pm[y])[0]
                t = (x - row[0]) / max(1, row[-1] - row[0])
                if sgn < 0:
                    k = n - 2 - 6.0 * t + (h2(x // 2, y // 4, sd) - 0.5) * 1.0
                else:
                    k = n - 2 - 6.5 * t + (h2(x // 2, y // 4, sd) - 0.5) * 1.0
                art.rgb[y, x] = R(GOLD)[clamp(int(round(k)), 0, n - 1)]
                art.a[y, x] = True
        for ry_ in range(top_y + 8, 142, 10):
            row = np.nonzero(pm[ry_])[0]
            if len(row):
                rivet(art, (row[0] + row[-1]) / 2.0 - 1, ry_ - 0.5, GOLD, big=True)

    # ---------------- corbelled parapet gallery (machicolation)
    gy0, gy1 = 80.0, 97.0
    sil = art.m_poly([(kx0t + 3, gy1), (kx1t - 3, gy1), (kx1t + 12, gy0), (kx0t - 12, gy0)])
    art.ink(sil)
    paint_bevel(art, sil, STONE, base=0.48, top=0.22, left=0.14, bot=0.26, right=0.18, fall=2.4, noise=0.25, seed=sd + 8, ink=False)
    # red frieze with glowing runes
    fr = sil & (np.arange(art.H)[:, None] >= gy0 + 3.3) & (np.arange(art.H)[:, None] <= gy1 - 4.3)
    art.set(sil & ((np.arange(art.H)[:, None] == int(gy0 + 2.3)) | (np.arange(art.H)[:, None] == int(gy1 - 3.3))), R(OUT))
    if fr.any():
        lv = cyl_lvl(art, fr, base=0.46, peak=0.58, peak_at=0.30, width=0.30, floor=0.30, right_k=0.14) * (len(RED) - 1)
        art.set(fr, ramp_at(RED, lv))
        art.set(art.rim(fr, "t") & fr, R(RED)[-2])
        art.set(art.rim(fr, "b") & fr, R(RED)[1])
    gy_r = int(gy0 + 4.6)
    ngl = 10 if mx else 9
    for i in range(ngl):
        gxp = round(lerp(18.5, 104.5, i / (ngl - 1)))
        glyph_px(art, gxp, gy_r, (i * 5 + 1) % len(GLYPHS), R(CYAN)[6] if i % 2 == 0 else R(CYAN)[5])
    gold_band(art, 14.5, gy0 - 0.5, 113.5, gy0 + 2.8, GOLD, rivets=9 if mx else 8)
    gold_band(art, 28.5, gy1 - 4.4, 99.5, gy1 + 0.6, GOLD, rivets=0)
    # corbel brackets below the gallery
    for bx in (33, 47, 64, 81, 95):
        bm = art.m_poly([(bx - 2.6, gy1 + 0.6), (bx + 2.6, gy1 + 0.6), (bx + 1.6, gy1 + 5.2), (bx - 1.6, gy1 + 5.2)])
        art.ink(bm)
        paint_bevel(art, bm, GOLD, base=0.50, top=0.22, left=0.18, bot=0.26, right=0.16, fall=1.6, ink=False)

    # ---------------- gun drums + cannons on the tower shoulders
    drum_rx = 15.0 if not mx else 16.5
    drum_top, drum_bot = 56.0, 100.0
    cxl, cxr = 23.5, 104.5
    if mx:
        cxl, cxr = 22.5, 105.5
    mz_top = 11.0 if not mx else 4.0
    bw_ = 12.5 if not mx else 15.5
    # golden wings behind the drums (max only)
    if mx:
        for sgn in (-1, 1):
            wx = 14.0 if sgn < 0 else 114.0
            for i in range(3):
                p0 = (wx, 63 + i * 2.0)
                p1 = (wx - sgn * (5.0 + i * 1.0), 57 + i * 4.2)
                p2 = (wx - sgn * (11.6 + i * 1.6), 40 + i * 5.8)
                p3 = (wx - sgn * (3.4 + i * 1.0), 59 + i * 4.2)
                wm = art.m_poly([p0, p1, p2, p3])
                art.ink(wm)
                paint_bevel(art, wm, GOLD, base=0.58, top=0.0, left=0.22 if sgn > 0 else 0.0, bot=0.26,
                            right=0.0 if sgn > 0 else 0.22, fall=2.0, noise=0.2, seed=sd + 40 + i, ink=False)
    for sgn, dcx in ((-1, cxl), (1, cxr)):
        sil_d = round_tower(art, dcx, drum_top, drum_bot, drum_rx, RED, seed=sd + 10 + sgn, top_face=False)
        # top dome cap (red) + rim
        arc = art.m_arc(dcx, drum_top + drum_rx * 0.30, drum_rx - 0.5, drum_rx * 0.30 - 0.3, 195, 345, 1.5) & sil_d
        art.set(arc, R(RED)[-2])
        # gold bands
        band_in(art, sil_d, drum_top + 4.5, drum_top + 9.0, GOLD, rivets=4, seed=sd)
        band_in(art, sil_d, drum_bot - 8.5, drum_bot - 2.8, GOLD, rivets=5, seed=sd, rivet_big=True)
        # decorative dark-red band with cyan rune + warm slit window
        mid = sil_d & (np.arange(art.H)[:, None] >= drum_top + 12.0) & (np.arange(art.H)[:, None] <= drum_top + 26.0)
        if mid.any():
            lv = cyl_lvl(art, mid, base=0.34, peak=0.46, peak_at=0.30, width=0.30, floor=0.24, right_k=0.14) * (len(RED) - 1)
            art.set(mid, ramp_at(RED, lv))
        arch_window(art, dcx, drum_top + 19.5, 3.0, 5.2, kind="warm", frame=GOLD, seed=sd + 20 + sgn, f=1.5)
        glyph_px(art, round(dcx - 2.5), round(drum_top + 28.5), 1 if sgn < 0 else 5, R(CYAN)[7])
        # embrasure ring on the drum top where the barrel emerges
        em = art.m_ell(dcx, drum_top + 3.2, bw_ / 2.0 + 3.2, 2.6)
        art.ink(em)
        paint_bevel(art, em, GOLD, base=0.52, top=0.28, left=0.12, bot=0.28, right=0.14, fall=1.4, ink=False)
        emi = art.m_ell(dcx, drum_top + 3.0, bw_ / 2.0 + 0.6, 1.5)
        art.set(emi, R(OUT))
        # cannon
        cannon(art, dcx, mz_top, drum_top + 4.0, bw_, maxed=mx, seed=1 if sgn < 0 else 2)
        # small gold finial stud on the outer shoulder
        if not mx:
            fs = art.m_poly([(dcx + sgn * (drum_rx - 3.2), drum_top + 3.0), (dcx + sgn * (drum_rx + 0.8), drum_top + 3.6),
                             (dcx + sgn * (drum_rx + 1.6), drum_top - 4.0), (dcx + sgn * (drum_rx - 2.4), drum_top - 0.6)])
            art.ink(fs)
            paint_bevel(art, fs, GOLD, base=0.56, top=0.0, left=0.20, bot=0.26, right=0.0, fall=1.6, ink=False)

    # ---------------- rear parapet: merlons + central gable crest (behind the deck)
    g_apex = 50.0 if not mx else 44.0
    gm = art.m_poly([(51, 76), (77, 76), (72, 63), (64, g_apex), (56, 63)])
    art.ink(gm)
    paint_bevel(art, gm, RED, base=0.46, top=0.24, left=0.18, bot=0.24, right=0.20, fall=2.4, noise=0.2, seed=sd + 12, ink=False)
    # gold roof trims on the gable
    for sgn in (-1, 1):
        tm = art.m_poly([(64 + sgn * 7.6, 65.5), (64 + sgn * 8.6, 63.4), (64 + sgn * 1.0, g_apex - 0.4), (64, g_apex - 2.2)])
        art.ink(tm)
        paint_bevel(art, tm, GOLD, base=0.58, top=0.22, left=0.0, bot=0.24, right=0.0, fall=1.6, ink=False)
    # apex finial
    fn = art.m_poly([(62.0, g_apex - 0.8), (66.0, g_apex - 0.8), (64, g_apex - 8.5)])
    art.ink(fn)
    paint_bevel(art, fn, GOLD, base=0.58, top=0.12, left=0.20, bot=0.26, right=0.0, fall=1.4, ink=False)
    horus_eye(art, 64, 64.5, 4.2, 2.2, span=0.0, glow_it=True, seed=sd + 13)
    for (mx0, mx1) in ((44, 55), (73, 84)):
        mm = art.m_poly([(mx0, 77), (mx1, 77), (mx1, 63), (mx0, 63)])
        art.ink(mm)
        paint_bevel(art, mm, RED, base=0.46, top=0.24, left=0.16, bot=0.26, right=0.18, fall=2.0, noise=0.2, seed=sd + 14 + mx0, ink=False)
        gold_band(art, mx0 - 0.8, 60.4, mx1 + 0.8, 64.2, GOLD, rivets=0)
        if mx:
            sm = art.m_poly([(mx0 + 1.4, 59.6), (mx1 - 1.4, 59.6), ((mx0 + mx1) / 2, 52.5)])
            art.ink(sm)
            paint_bevel(art, sm, GOLD, base=0.56, top=0.10, left=0.20, bot=0.26, right=0.0, fall=1.4, ink=False)

    # ---------------- circular standing deck
    deck_cy = 77.0 if not mx else 76.5
    deck_rx = 19.5 if not mx else 21.5
    platform_deck(art, cx, deck_cy, deck_rx, 5.6, thick=3.2, maxed=mx, seed=sd)

    # ---------------- max extras: side banners
    if mx:
        banner(art, 2, 14, 101, 141, kind="red", seed=3)
        banner(art, 114, 126, 101, 141, kind="red", seed=5)

    # ---------------- sparkles
    spark(art, 64, g_apex - 12.5, 2.0, R(CYAN)[7], R(CYAN)[-1])
    return dict(art=art, platform_px=(cx, deck_cy), emit_px=(cx, mz_top + 1.0))


# ====================================================================== 2. SORCERER SPIRE
def mini_spire(art, cx, y_base, y_tip, w=8.0, seed=0):
    """Small gold-capped red spire with a cyan crystal tip (flanks the casting deck)."""
    bm = art.m_poly([(cx - w / 2 - 0.6, y_base), (cx + w / 2 + 0.6, y_base), (cx + w / 2 - 1.2, y_base - 5.5), (cx - w / 2 + 1.2, y_base - 5.5)])
    art.ink(bm)
    paint_bevel(art, bm, GOLD, base=0.52, top=0.24, left=0.20, bot=0.26, right=0.20, fall=1.8, noise=0.15, seed=seed, ink=False)
    sm = art.m_poly([(cx - w / 2 + 1.0, y_base - 5.0), (cx + w / 2 - 1.0, y_base - 5.0), (cx + 1.8, y_tip + 7.0), (cx - 1.8, y_tip + 7.0)])
    art.ink(sm)
    paint_cyl(art, sm, RED, base=0.46, peak=0.60, peak_at=0.32, width=0.30, floor=0.26, right_k=0.10, ink=False)
    gy = (y_base - 5.0 + y_tip + 7.0) / 2.0
    rm = rect_mask(art, cx - w / 2 + 0.6, gy - 1.8, cx + w / 2 - 0.6, gy + 1.8)
    art.ink(rm)
    paint_bevel(art, rm, GOLD, base=0.52, top=0.24, left=0.18, bot=0.26, right=0.18, fall=1.6, ink=False)
    cm = art.m_poly([(cx - w / 2 + 0.8, y_tip + 8.2), (cx + w / 2 - 0.8, y_tip + 8.2), (cx, y_tip + 0.6)])
    art.ink(cm)
    paint_bevel(art, cm, GOLD, base=0.56, top=0.18, left=0.20, bot=0.24, right=0.0, fall=1.6, ink=False)
    crystal(art, cx, y_tip - 2.6, 2.7, 4.4, ramp=CYAN, ink=True, streak=False)
    glow(art, cx, y_tip - 2.6, 9.5, R(CYAN)[5], 0.28)


def dot_ring(art, cx, cy, rx, ry, n, col, r=0.85, a0=8.0, a1=172.0):
    """Dotted rune ring (small square dots along an ellipse arc)."""
    for i in range(n):
        a = math.radians(lerp(a0, a1, i / max(1, n - 1)))
        px_, py_ = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        m_ = art.m_poly(circle_pts(px_, py_, r, r, 0, 4) if False else [(px_ - r, py_ - r), (px_ + r, py_ - r), (px_ + r, py_ + r), (px_ - r, py_ + r)])
        art.set(m_, col)


def tower_sorcerer(lv):
    mx = (lv == "max")
    art = Art(128, 160)
    cx = 64
    sd = 301 if mx else 300

    # ---------------- stepped octagonal plinth
    m = art.m_poly([(6, 160), (122, 160), (115, 150), (13, 150)])
    brick_paint(art, m, STONE_W, bw=14, bh=5, base=0.60, seed=sd + 1, jit=0.36, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE_W)[-2])
    art.set(art.rim(m, "b") & m, R(STONE_W)[0])
    for i, gx in enumerate((14, 23, 92, 101, 109)):
        glyph_px(art, gx, 152, (i * 5 + 2) % len(GLYPHS), R(CYAN)[5])
    m = art.m_poly([(17, 151), (111, 151), (103, 141), (25, 141)])
    brick_paint(art, m, STONE, bw=12, bh=5, base=0.60, seed=sd + 2, jit=0.34, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE)[-2])
    art.set(art.rim(m, "b") & m, R(STONE)[0])

    # ---------------- upper shaft (red cylinder with rune slits)
    u_rx = 16.5 if not mx else 18.0
    us = round_tower(art, cx, 86, 120, u_rx, RED, seed=sd + 10, base=0.46, peak=0.62)
    band_in(art, us, 110.5, 115.5, GOLD, rivets=4)
    slit(art, cx - 7.6, 101, 110, w=2.2)
    slit(art, cx, 99, 110, w=2.3)
    slit(art, cx + 7.6, 101, 110, w=2.2)

    # ---------------- lower drum (red cylinder with portal)
    l_rx = 26.0 if not mx else 28.5
    ld = round_tower(art, cx, 114, 145, l_rx, RED, seed=sd + 11, base=0.46, peak=0.62)
    band_in(art, ld, 114.4, 119.4, GOLD, rivets=6)
    arch_window(art, cx, 131.5, 6.0, 9.5, kind="cyan", frame=GOLD, seed=sd + 12, f=2.2, bars=True)
    slit(art, cx - 14.5, 124, 135, w=2.2)
    slit(art, cx + 14.5, 124, 135, w=2.2)
    glyph_px(art, round(cx - 21.5), 135, 2, R(CYAN)[6])
    glyph_px(art, round(cx + 16.5), 135, 6, R(CYAN)[6])
    # gold base ring across the drum foot
    gold_band(art, 21.5, 143.4, 106.5, 149.0, GOLD, rivets=8 if mx else 7)

    # ---------------- flared golden cornice under the platform
    deck_cy = 74.0
    deck_rx = 21.0 if not mx else 26.0
    top_hw = deck_rx - 1.5
    bot_hw = u_rx + 1.4
    gy_top, gy_bot = 80.0, 94.0
    pts = [(cx - top_hw, gy_top), (cx + top_hw, gy_top), (cx + top_hw - 1.5, gy_top + 5.5), (cx + bot_hw, gy_bot),
           (cx - bot_hw, gy_bot), (cx - top_hw + 1.5, gy_top + 5.5)]
    cm = art.m_poly(pts)
    art.ink(cm)
    paint_cyl(art, cm, GOLD, base=0.46, peak=0.60, peak_at=0.30, width=0.30, floor=0.28, right_k=0.14, ink=False)
    Yg = np.arange(art.H)[:, None]
    for yy, kk in ((gy_top + 2.6, 3), (gy_bot - 4.3, 5), (gy_bot - 1.2, 0)):
        art.set(cm & (np.abs(Yg - yy) < 0.6), R(GOLD)[kk])
    # corbel brackets hanging below the cornice
    for tx in np.linspace(cx - bot_hw + 2.5, cx + bot_hw - 2.5, 5):
        bm = art.m_poly([(tx - 2.3, gy_bot - 0.6), (tx + 2.3, gy_bot - 0.6), (tx + 1.5, gy_bot + 5.0), (tx - 1.5, gy_bot + 5.0)])
        art.ink(bm)
        paint_bevel(art, bm, GOLD, base=0.50, top=0.22, left=0.18, bot=0.26, right=0.18, fall=1.6, ink=False)

    # ---------------- side spires
    spire_tip = 40.0 if not mx else 28.0
    mini_spire(art, cx - deck_rx + 2.4, deck_cy + 3.0, spire_tip, w=9.0, seed=1)
    mini_spire(art, cx + deck_rx - 2.4, deck_cy + 3.0, spire_tip, w=9.0, seed=2)

    # ---------------- platform deck
    platform_deck(art, cx, deck_cy, deck_rx, 6.2, thick=3.2, maxed=mx, seed=sd)

    # ---------------- rune ring(s) hovering around the deck
    glow(art, cx, deck_cy + 2, deck_rx + 8, R(CYAN)[5], 0.12, ry=14)
    dot_ring(art, cx, deck_cy - 0.6, deck_rx + 2.6, 7.6, 8, R(CYAN)[6], 0.65, 200, 340)
    if mx:
        dot_ring(art, cx, deck_cy + 1.4, deck_rx + 3.8, 8.6, 11, R(CYAN)[5], 0.75, 16, 164)
        dot_ring(art, cx, deck_cy + 1.0, deck_rx + 8.2, 11.0, 13, R(CYAN)[4], 0.8, 14, 166)
        # slim golden crescent horns rising behind the deck
        for sgn in (-1, 1):
            pts_h = [(cx + sgn * (deck_rx + 4.6), 84.0), (cx + sgn * (deck_rx + 8.2), 84.0),
                     (cx + sgn * (deck_rx + 9.2), 62.0), (cx + sgn * (deck_rx + 7.0), 42.0),
                     (cx + sgn * (deck_rx + 1.6), 22.0), (cx + sgn * (deck_rx + 2.4), 40.0),
                     (cx + sgn * (deck_rx + 4.4), 60.0)]
            hm = art.m_poly(pts_h)
            art.ink(hm)
            paint_bevel(art, hm, GOLD, base=0.56, top=0.0, left=0.26 if sgn > 0 else 0.0, bot=0.24,
                        right=0.0 if sgn > 0 else 0.26, fall=2.6, noise=0.2, seed=sd + 50 + sgn, ink=False)
            # gold collar at the horn foot
            col_ = art.m_poly([(cx + sgn * (deck_rx + 3.6), 84.0), (cx + sgn * (deck_rx + 10.2), 84.0),
                               (cx + sgn * (deck_rx + 9.6), 79.4), (cx + sgn * (deck_rx + 4.4), 79.4)])
            art.ink(col_)
            paint_bevel(art, col_, GOLD, base=0.58, top=0.26, left=0.20, bot=0.26, right=0.20, fall=1.6, ink=False)
        # floating mini crystals
        for sgn in (-1, 1):
            crystal(art, cx + sgn * (deck_rx + 6.0), 44, 2.5, 4.2, ramp=CYAN, ink=True, streak=False)
            glow(art, cx + sgn * (deck_rx + 6.0), 44, 7.5, R(CYAN)[5], 0.26)
        # glowing gems floating over the rear rim
        for gx in (cx - 10.0, cx, cx + 10.0):
            gem = art.m_poly([(gx, 57.0), (gx + 2.0, 59.6), (gx, 62.2), (gx - 2.0, 59.6)])
            art.ink(gem)
            art.set(gem, R(CYAN)[6])
            art.set(art.m_poly([(gx, 58.2), (gx + 0.9, 59.6), (gx, 61.0), (gx - 0.9, 59.6)]) & gem, R(CYAN)[-1])
    # sparkles near the spire tips
    spark(art, cx - deck_rx + 2.4, spire_tip - 10.2, 1.8, R(CYAN)[7], R(CYAN)[-1])
    spark(art, cx + deck_rx - 2.4, spire_tip - 10.2, 1.8, R(CYAN)[7], R(CYAN)[-1])
    return dict(art=art, platform_px=(cx, deck_cy), emit_px=(cx, deck_cy - 3.0))


# ====================================================================== 3. ARCANE OBELISK (pyramid nexus)
def tower_nexus(lv):
    mx = (lv == "max")
    art = Art(128, 160)
    cx = 64
    sd = 401 if mx else 400
    Yc = np.arange(art.H)[:, None]

    # ---------------- stepped black-stone dais
    m = art.m_poly([(8, 160), (120, 160), (114, 149), (14, 149)])
    brick_paint(art, m, STONE_W, bw=13, bh=4, base=0.58, seed=sd + 1, jit=0.36, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE_W)[-2])
    art.set(art.rim(m, "b") & m, R(STONE_W)[0])
    for i, gx in enumerate((15, 23, 31, 39, 81, 89, 97, 105)):
        glyph_px(art, gx, 152, (i * 3 + 1) % len(GLYPHS), R(CYAN)[5])

    # corner braziers on the lower step
    def brazier(x, y_base, w=6.0, flame_h=13.0, seed=0, stem_h=8.0):
        # stem
        sm = rect_mask(art, x - w * 0.42, y_base - stem_h, x + w * 0.42, y_base)
        art.ink(sm)
        paint_bevel(art, sm, GOLD, base=0.48, top=0.22, left=0.20, bot=0.24, right=0.20, fall=1.6, ink=False)
        # cup
        cm_ = art.m_poly([(x - w, y_base - stem_h - 4.6), (x + w, y_base - stem_h - 4.6), (x + w * 0.55, y_base - stem_h + 1.2), (x - w * 0.55, y_base - stem_h + 1.2)])
        art.ink(cm_)
        paint_bevel(art, cm_, GOLD, base=0.52, top=0.24, left=0.18, bot=0.26, right=0.18, fall=1.6, ink=False)
        rim = rect_mask(art, x - w - 0.6, y_base - stem_h - 6.0, x + w + 0.6, y_base - stem_h - 3.6)
        art.ink(rim)
        paint_bevel(art, rim, GOLD, base=0.58, top=0.26, left=0.16, bot=0.26, right=0.18, fall=1.4, ink=False)
        fy = y_base - stem_h - 5.0
        fm = flame_shape(art, x, fy, fy - flame_h, w * 0.72, ramp=CYAN, seed=seed, wobble=0.2)
        glow(art, x, fy - flame_h * 0.4, flame_h * 1.15, R(CYAN)[5], 0.28)

    brazier(12.0, 149.5, w=5.2, flame_h=11.0, seed=1)
    brazier(116.0, 149.5, w=5.2, flame_h=11.0, seed=2)

    m = art.m_poly([(20, 150), (108, 150), (101, 140), (27, 140)])
    brick_paint(art, m, STONE, bw=12, bh=5, base=0.60, seed=sd + 2, jit=0.34, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE)[-2])
    art.set(art.rim(m, "b") & m, R(STONE)[0])
    crack(art, [(34, 143), (37, 146), (35, 149)], R(STONE)[0] * 0.55, R(STONE)[5])
    gold_band(art, 25, 135.5, 103, 141.2, GOLD, rivets=7 if mx else 6)

    # ---------------- golden wing buttresses (max)
    if mx:
        for sgn in (-1, 1):
            def MX(x):
                return cx + sgn * (cx - x)
            big = art.m_poly([(MX(45), 142), (MX(35), 141), (MX(21), 130), (MX(11), 112), (MX(5), 86), (MX(12), 100),
                              (MX(23), 116), (MX(38), 128)])
            art.ink(big)
            paint_bevel(art, big, GOLD, base=0.58, top=0.0, left=0.24 if sgn > 0 else 0.0, bot=0.26,
                        right=0.0 if sgn > 0 else 0.24, fall=2.4, noise=0.25, seed=sd + 30 + sgn, ink=False)
            small = art.m_poly([(MX(44), 142), (MX(37), 141), (MX(29), 128), (MX(27), 116), (MX(33), 124), (MX(42), 133)])
            art.ink(small)
            paint_bevel(art, small, GOLD, base=0.56, top=0.0, left=0.22 if sgn > 0 else 0.0, bot=0.26,
                        right=0.0 if sgn > 0 else 0.22, fall=1.8, noise=0.2, seed=sd + 34 + sgn, ink=False)

    # ---------------- small golden fins flanking the obelisk base
    if not mx:
        for sgn in (-1, 1):
            fx_ = cx + sgn * 20.0
            fin = art.m_poly([(fx_, 140), (fx_ + sgn * 6.5, 139.4), (fx_ + sgn * 10.5, 129), (fx_ + sgn * 8.2, 121.5), (fx_ + sgn * 3.6, 129.5)])
            art.ink(fin)
            paint_bevel(art, fin, GOLD, base=0.56, top=0.0, left=0.22 if sgn > 0 else 0.0, bot=0.24,
                        right=0.0 if sgn > 0 else 0.22, fall=1.8, noise=0.2, seed=sd + 36 + sgn, ink=False)

    # ---------------- obelisk (3 golden facets)
    ob_bot = 140.0
    ob_top = 62.0 if not mx else 54.0
    hwb = 23.0 if not mx else 25.0
    hwt = 11.0 if not mx else 11.5
    sil = art.m_poly([(cx - hwb, ob_bot), (cx + hwb, ob_bot), (cx + hwt, ob_top), (cx - hwt, ob_top)])
    art.ink(sil)
    nG = len(GOLD)
    for y in range(int(ob_top), int(ob_bot) + 1):
        t = (y - ob_top) / (ob_bot - ob_top)
        xl = cx - lerp(hwt, hwb, t)
        xr = cx + lerp(hwt, hwb, t)
        f1 = lerp(xl, xr, 0.30)
        f2 = lerp(xl, xr, 0.70)
        for x in range(int(math.floor(xl)) - 1, int(math.ceil(xr)) + 2):
            if x < 0 or x >= art.W or not sil[y, x]:
                continue
            if x < f1:
                u = (x - xl) / max(1.0, f1 - xl)
                k = 8.1 - 2.0 * u + (h2(x // 2, y // 3, sd) - 0.5) * 0.8 - 0.5 * t
                if abs(x - f1) < 0.9:
                    k = 9.2
            elif x < f2:
                u = (x - f1) / max(1.0, f2 - f1)
                k = 6.6 - 1.5 * u + (h2(x // 2, y // 3, sd + 1) - 0.5) * 0.8 - 0.4 * t
                if abs(x - f2) < 0.9:
                    k = 3.4
            else:
                u = (x - f2) / max(1.0, xr - f2)
                k = 4.6 - 1.7 * u + (h2(x // 2, y // 3, sd + 2) - 0.5) * 0.8 - 0.4 * t
                if abs(x - xl) < 0.9:
                    k = 9.0
            art.rgb[y, x] = R(GOLD)[clamp(int(round(k)), 0, nG - 1)]
            art.a[y, x] = True
    # horizontal inlaid bands
    band_rows = [(ob_bot - 9.5, ob_bot - 3.2), (ob_bot - 55.0, ob_bot - 50.0), (ob_top + 3.2, ob_top + 8.2)]
    for (b0, b1) in band_rows:
        bm = sil & (Yc >= b0) & (Yc <= b1)
        if not bm.any():
            continue
        art.set(sil & ((Yc == int(b0) - 1) | (Yc == int(b1) + 1)), R(OUT))
        for y in range(int(b0), int(b1) + 1):
            for x in range(art.W):
                if not bm[y, x]:
                    continue
                k = 7.2 - 2.6 * ((x - (cx - hwb)) / (2 * hwb)) - 0.8 * (y - b0) / max(1.0, b1 - b0)
                if y == int(b0):
                    k = 8.8
                art.rgb[y, x] = R(GOLD)[clamp(int(round(k)), 0, nG - 1)]
                art.a[y, x] = True
    # pyramidion cap
    cap_base = ob_top
    apex_y = ob_top - 17.0 if not mx else ob_top - 16.0
    hw_cap = hwt + 1.6
    csil = art.m_poly([(cx - hw_cap, cap_base + 1.0), (cx + hw_cap, cap_base + 1.0), (cx, apex_y)])
    art.ink(csil)
    for y in range(int(apex_y), int(cap_base) + 2):
        t = (y - apex_y) / max(1.0, cap_base + 1.0 - apex_y)
        xl = cx - hw_cap * t
        xr = cx + hw_cap * t
        for x in range(int(xl) - 1, int(xr) + 2):
            if x < 0 or x >= art.W or not csil[y, x]:
                continue
            u = (x - xl) / max(1.0, xr - xl)
            if u < 0.30:
                k = 8.4 - 1.2 * u
            elif u < 0.70:
                k = 6.6 - 1.0 * u
            else:
                k = 4.4 - 1.6 * (u - 0.7)
            if abs(x - (xl + (xr - xl) * 0.30)) < 0.9:
                k = 9.2
            if abs(x - (xl + (xr - xl) * 0.70)) < 0.9:
                k = 3.2
            art.rgb[y, x] = R(GOLD)[clamp(int(round(k)), 0, nG - 1)]
            art.a[y, x] = True
    # cyan gem in the capstone
    gm = art.m_poly([(cx, cap_base - 7.0), (cx + 3.0, cap_base - 3.4), (cx, cap_base + 0.4), (cx - 3.0, cap_base - 3.4)])
    art.ink(gm)
    art.set(gm, R(CYAN)[5])
    art.set(art.m_poly([(cx, cap_base - 6.0), (cx + 1.4, cap_base - 3.4), (cx, cap_base - 1.2), (cx - 1.6, cap_base - 3.4)]) & gm, R(CYAN)[-1])
    glow(art, cx, cap_base - 3.4, 8.0, R(CYAN)[5], 0.32)

    # rune columns carved on the front facet
    rune_ys = [ob_top + 13, ob_top + 21, ob_top + 29, ob_bot - 44, ob_bot - 36, ob_bot - 28, ob_bot - 20, ob_bot - 12]
    for i, ry_ in enumerate(rune_ys):
        if not (ob_top + 10 < ry_ < ob_bot - 11):
            continue
        if ob_bot - 53 < ry_ < ob_bot - 48:
            continue
        glyph_px(art, round(cx - 2.5), round(ry_), (i * 5 + 3) % len(GLYPHS), R(CYAN)[7])
        glow(art, cx, ry_ + 3.5, 5.6, R(CYAN)[5], 0.26)

    # ---------------- floating crystal + orbit ring
    ccy = 26.0 if not mx else 21.0
    chw = 9.5 if not mx else 11.5
    chh = 15.5 if not mx else 18.0
    glow(art, cx, ccy + 4, chw + 16, R(CYAN)[5], 0.18, ry=chh + 10)
    # orbit ring (back arc + front arc) dotted
    if mx:
        dot_ring(art, cx, ccy + 4.0, chw + 11.5, 4.2, 13, R(CYAN)[5], 0.8, 8, 172)
        dot_ring(art, cx, ccy + 2.0, chw + 10.0, 3.8, 10, R(CYAN)[7], 0.7, 192, 348)
    dot_ring(art, cx, ccy + 5.0, chw + 6.5, 3.4, 10, R(CYAN)[6], 0.75, 12, 168)
    crystal(art, cx, ccy, chw, chh, ramp=CYAN, ink=True, streak=True)
    # floating shards
    for (sx, sy, r_) in ((cx - chw - 5.5, ccy + 6.0, 2.2), (cx + chw + 5.5, ccy + 4.0, 2.0)):
        sh = art.m_poly([(sx, sy - r_ * 1.6), (sx + r_, sy), (sx, sy + r_ * 1.6), (sx - r_, sy)])
        art.ink(sh)
        art.set(sh, R(CYAN)[6])
        art.set(art.m_poly([(sx, sy - r_ * 1.4), (sx, sy + r_ * 1.4), (sx - r_ * 0.8, sy)]) & sh, R(CYAN)[-1])
    if mx:
        # little psychic arcs to the capstone
        for sgn, s2 in ((-1, 1), (1, 2)):
            arc = art.m_line([(cx + sgn * 9, ccy + chh - 3), (cx + sgn * 13, ccy + chh + 2), (cx + sgn * 9, ccy + chh + 5),
                              (cx + sgn * 12, ccy + chh + 10)], 1.1, cap=True)
            ys_, xs_ = np.nonzero(arc)
            art.rgb[ys_, xs_] = R(CYAN)[7]
            art.a[ys_, xs_] = True
    spark(art, cx - chw - 0.5, ccy - chh + 3.5, 1.9, R(CYAN)[7], R(CYAN)[-1])
    spark(art, cx + chw - 1.0, ccy + 4.0, 1.5, R(CYAN)[7], R(CYAN)[-1])
    return dict(art=art, platform_px=None, emit_px=(cx, ccy))


# ====================================================================== 4. FROST SPIRE
def tower_frost(lv):
    mx = (lv == "max")
    art = Art(128, 160)
    cx = 64
    sd = 501 if mx else 500

    # ---------------- frost-bitten black-stone plinth (peeks out at the sides)
    m = art.m_poly([(14, 160), (114, 160), (108, 149), (101, 140), (27, 140), (20, 149)])
    brick_paint(art, m, STONE, bw=12, bh=5, base=0.54, seed=sd + 1, jit=0.36, hl=0.9, chip=0.05, col_grad=0.2)
    art.set(art.rim(m, "t") & m, R(ICE)[6])
    art.set(art.rim(m, "b") & m, R(STONE)[0])
    for i, gx in enumerate((22, 30, 91, 99)):
        glyph_px(art, gx, 152, (i * 4 + 1) % len(GLYPHS), R(CYAN)[5])

    # ---------------- snow mound base
    mound_pts = [(3, 160), (7, 155), (18, 149), (34, 144), (52, 141), (64, 140), (76, 141), (94, 144), (110, 149), (121, 155), (125, 160)]
    mm = art.m_poly(mound_pts)
    art.ink(mm)
    paint_bevel(art, mm, ICE, base=0.64, top=0.22, left=0.10, bot=0.22, right=0.14, fall=3.4, ink=False)
    # soft blue shadow pockets & sparkle snow pixels
    for k in range(130):
        x = int(4 + h2(k, 1, sd) * 120)
        y = int(143 + h2(k, 2, sd) * 16)
        if 0 <= y < art.H and 0 <= x < art.W and mm[y, x]:
            art.rgb[y, x] = R(ICE)[-1] if h2(k, 3, sd) > 0.5 else R(ICE)[4]
    ys, xs = np.nonzero(art.rim(mm, "t") & mm)
    for y, x in zip(ys, xs):
        if h2(x, y, sd) > 0.2:
            art.rgb[y, x] = R(ICE)[-1]
    art.set(art.rim(mm, "b") & mm, R(ICE)[2])

    # ---------------- rune circle inlaid on the snow (front arc, under the shards)
    rrx, rry, rcy = (52.0 if mx else 49.0), 5.2, 155.6
    glow(art, cx, 154.0, rrx + 6, R(CYAN)[5], 0.16, ry=11)
    ring_n = 28 if mx else 22
    for i in range(ring_n):
        a = math.radians(lerp(16, 164, i / (ring_n - 1)))
        px_, py_ = cx + math.cos(a) * rrx, rcy + math.sin(a) * rry
        r_ = 0.9
        dm = art.m_poly([(px_ - r_, py_ - r_), (px_ + r_, py_ - r_), (px_ + r_, py_ + r_), (px_ - r_, py_ + r_)])
        art.set(dm, R(CYAN)[6] if i % 2 == 0 else R(CYAN)[4])
    n_gem = 6
    for k in range(n_gem):
        a = math.radians(lerp(24, 156, k / (n_gem - 1)))
        gx, gy = cx + math.cos(a) * rrx, rcy + math.sin(a) * rry
        dm = art.m_poly([(gx, gy - 2.6), (gx + 2.3, gy), (gx, gy + 2.6), (gx - 2.3, gy)])
        art.ink(dm)
        art.set(dm, R(GOLD)[-1])
        art.set(art.m_poly([(gx, gy - 1.5), (gx + 1.3, gy), (gx, gy + 1.5), (gx - 1.3, gy)]) & dm, R(CYAN)[-1])

    # ---------------- crystal shards (back to front)
    def shard(x0, x1, yb, xa, ya, seed=0):
        r_ = ice_shard(art, x0, x1, yb, xa, ya, ramp=ICE, ink=True, seed=seed)
        ys_, xs_ = np.nonzero(art.rim(r_, "l") & r_)
        for y, x in zip(ys_, xs_):
            if ya + 4 < y < yb - 2:
                art.rgb[y, x] = R(ICE)[-1]
        ys_, xs_ = np.nonzero(art.rim(r_, "r") & r_)
        for y, x in zip(ys_, xs_):
            if ya + 4 < y < yb - 2:
                art.rgb[y, x] = R(ICE)[1]
        return r_

    if not mx:
        shard(9, 27, 146, 18, 88, 1)
        shard(101, 121, 146, 111, 82, 2)
        shard(23, 45, 146, 35, 52, 3)
        shard(83, 107, 146, 93, 42, 4)
        shard(47, 81, 147, 64, 12, 5)
        shard(37, 53, 153, 46, 110, 6)
        shard(73, 91, 153, 82, 102, 7)
    else:
        shard(5, 25, 146, 15, 80, 1)
        shard(103, 125, 146, 114, 72, 2)
        shard(19, 43, 146, 32, 42, 3)
        shard(85, 111, 146, 95, 34, 4)
        shard(37, 51, 146, 44, 68, 8)
        shard(79, 93, 146, 86, 62, 9)
        shard(43, 83, 147, 65, 5, 5)
        shard(31, 49, 153, 42, 102, 6)
        shard(77, 97, 153, 86, 94, 7)
        shard(55, 71, 154, 63, 120, 10)
    # small snow clumps at the shard feet (front)
    for (dx, dy, rx_, ry_) in (((27, 152.5, 9, 2.4), (101, 152.5, 9, 2.4)) if not mx else ((26, 152.5, 10, 2.6), (102, 152.5, 10, 2.6))):
        dm = art.m_ell(dx, dy, rx_, ry_)
        art.ink(dm)
        paint_bevel(art, dm, ICE, base=0.74, top=0.24, left=0.0, bot=0.22, right=0.0, fall=2.0, ink=False)
        art.set(art.rim(dm, "t") & dm, R(ICE)[-1])

    # ---------------- floating crown ring + ice motes (max)
    if mx:
        dot_ring(art, cx, 24.0, 27.0, 5.5, 15, R(CYAN)[5], 0.85, 8, 172)
        dot_ring(art, cx, 22.5, 25.0, 5.0, 11, R(CYAN)[7], 0.7, 192, 348)
        for (sx, sy) in ((30.0, 30.0), (98.0, 28.0), (26.0, 56.0), (103.0, 52.0)):
            sh = art.m_poly([(sx, sy - 3.6), (sx + 2.2, sy), (sx, sy + 3.6), (sx - 2.2, sy)])
            art.ink(sh)
            art.set(sh, R(ICE)[7])
            art.set(art.m_poly([(sx, sy - 3.0), (sx, sy + 3.0), (sx - 1.8, sy)]) & sh, R(ICE)[-1])
            glow(art, sx, sy, 8.0, R(CYAN)[5], 0.26)
    # sparkles
    apex = 5.0 if mx else 12.0
    spark(art, cx - 13, apex + 8.0, 2.0, R(CYAN)[-1], R(ICE)[-1])
    spark(art, cx + 12, apex + 20.0, 1.7, R(CYAN)[7], R(ICE)[-1])
    spark(art, 30 if mx else 34, 58 if mx else 60, 1.5, R(CYAN)[7], R(ICE)[-1])
    spark(art, 100 if mx else 94, 50 if mx else 50, 1.6, R(CYAN)[7], R(ICE)[-1])
    spark(art, 19, 98, 1.3, R(CYAN)[6], R(ICE)[-1])
    spark(art, 108, 94, 1.3, R(CYAN)[6], R(ICE)[-1])
    return dict(art=art, platform_px=None, emit_px=(cx, apex + 2.0))


# ====================================================================== 5. FLAME BRAZIER TOWER
def tower_flame(lv):
    mx = (lv == "max")
    art = Art(128, 160)
    cx = 64
    sd = 601 if mx else 600
    Yc = np.arange(art.H)[:, None]

    # ---------------- stone plinth
    m = art.m_poly([(10, 160), (118, 160), (112, 150), (16, 150)])
    brick_paint(art, m, STONE_W, bw=13, bh=5, base=0.60, seed=sd + 1, jit=0.36, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE_W)[-2])
    art.set(art.rim(m, "b") & m, R(STONE_W)[0])
    for i, gx in enumerate((17, 26, 93, 102)):
        glyph_px(art, gx, 152, (i * 4 + 2) % len(GLYPHS), R(CYAN)[5])
    m = art.m_poly([(21, 151), (107, 151), (100, 141), (28, 141)])
    brick_paint(art, m, STONE, bw=12, bh=5, base=0.60, seed=sd + 2, jit=0.34, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE)[-2])
    art.set(art.rim(m, "b") & m, R(STONE)[0])

    # ---------------- rune column (black-stone masonry + gold / red bands)
    col = round_tower(art, cx, 110, 146, 17.5 if not mx else 19.0, STONE, base=0.46, peak=0.60, floor=0.28, seed=sd + 3)
    brick_paint(art, col, STONE, bw=9, bh=4, base=0.54, seed=sd + 4, jit=0.42, hl=0.85, chip=0.05, ink=False, x0=44, y0=111)
    art.set(art.rim(col, "l") & col, R(STONE)[6])
    art.set(art.rim(col, "r") & col, R(STONE)[1])
    band_in(art, col, 111.0, 116.2, GOLD, rivets=5)
    band_in(art, col, 134.0, 140.0, GOLD, rivets=6, rivet_big=True)
    rb = col & (Yc >= 119.5) & (Yc <= 131.5)
    if rb.any():
        art.set(col & ((Yc == 118) | (Yc == 132)), R(OUT))
        lv_ = cyl_lvl(art, rb, base=0.46, peak=0.58, peak_at=0.30, width=0.30, floor=0.30, right_k=0.14) * (len(RED) - 1)
        art.set(rb, ramp_at(RED, lv_))
        art.set(art.rim(rb, "t") & rb, R(RED)[-2])
        art.set(art.rim(rb, "b") & rb, R(RED)[1])
    glyph_px(art, round(cx - 2.5), 122, 4, R(CYAN)[7])
    glyph_px(art, round(cx - 11.0), 122, 2, R(CYAN)[6])
    glyph_px(art, round(cx + 6.0), 122, 6, R(CYAN)[6])
    glow(art, cx, 125, 14.0, R(CYAN)[5], 0.20)
    # gold base ring across the column foot
    gold_band(art, 23.0, 143.0, 105.0, 148.6, GOLD, rivets=8 if mx else 7)

    # ---------------- bowl
    bowl_rx = 39.0 if not mx else 43.0
    rim_y = 82.0
    # banners (max) behind the bowl sides
    if mx:
        banner(art, 5, 17, 88, 124, kind="red", seed=3)
        banner(art, 111, 123, 88, 124, kind="red", seed=5)
    # golden halo ring behind the flame (max)
    if mx:
        halo = art.m_ring(cx, 46.0, 38.0, 11.0, 2.6)
        art.ink(halo)
        for y in range(30, 62):
            for x in range(20, 108):
                if not halo[y, x]:
                    continue
                t = (y - 34.0) / 24.0
                k = 8.2 - 5.4 * t + (h2(x // 2, y // 2, sd) - 0.5) * 0.8
                art.rgb[y, x] = R(GOLD)[clamp(int(round(k)), 0, len(GOLD) - 1)]
                art.a[y, x] = True
    # back finials rising from the rim
    for sgn in (-1, 1):
        fx = cx + sgn * (bowl_rx - 8)
        fm = art.m_poly([(fx - 3.4, rim_y + 3), (fx + 3.4, rim_y + 3), (fx + 1.8, rim_y - 13), (fx, rim_y - 20), (fx - 1.8, rim_y - 13)])
        art.ink(fm)
        paint_bevel(art, fm, GOLD, base=0.56, top=0.0, left=0.22, bot=0.24, right=0.0, fall=1.6, noise=0.2, seed=sgn, ink=False)
    # golden wings on the bowl sides (max)
    if mx:
        for sgn in (-1, 1):
            bx_ = cx + sgn * (bowl_rx - 2.0)
            for i in range(3):
                p0 = (bx_, 90 + i * 1.0)
                p1 = (bx_ + sgn * (10 + i * 2), 86 + i * 4)
                p2 = (bx_ + sgn * (17 + i * 3), 74 + i * 7.5)
                p3 = (bx_ + sgn * (6 + i * 2), 88 + i * 5)
                wm = art.m_poly([p0, p1, p2, p3])
                art.ink(wm)
                paint_bevel(art, wm, GOLD, base=0.58, top=0.0, left=0.24 if sgn < 0 else 0.0, bot=0.26,
                            right=0.0 if sgn < 0 else 0.24, fall=2.0, noise=0.2, seed=sd + 40 + i, ink=False)

    # bowl body
    pts = [(cx - bowl_rx, rim_y), (cx + bowl_rx, rim_y), (cx + bowl_rx - 2.5, rim_y + 10), (cx + bowl_rx - 14, rim_y + 21),
           (cx + 11, rim_y + 30), (cx + 8.5, rim_y + 35), (cx - 8.5, rim_y + 35), (cx - 11, rim_y + 30),
           (cx - bowl_rx + 14, rim_y + 21), (cx - bowl_rx + 2.5, rim_y + 10)]
    bm = art.m_poly(pts)
    art.ink(bm)
    paint_cyl(art, bm, GOLD, base=0.44, peak=0.62, peak_at=0.30, width=0.28, floor=0.26, right_k=0.14, ink=False)
    # red enamel band with cyan gems
    rb2 = bm & (Yc >= rim_y + 8.0) & (Yc <= rim_y + 17.0)
    if rb2.any():
        art.set(bm & ((Yc == int(rim_y + 7)) | (Yc == int(rim_y + 18))), R(OUT))
        lv_ = cyl_lvl(art, rb2, base=0.46, peak=0.60, peak_at=0.30, width=0.28, floor=0.28, right_k=0.14) * (len(RED) - 1)
        art.set(rb2, ramp_at(RED, lv_))
        art.set(art.rim(rb2, "t") & rb2, R(RED)[-2])
        art.set(art.rim(rb2, "b") & rb2, R(RED)[1])
        for gx in (cx - 26, cx - 13, cx, cx + 13, cx + 26):
            gem = art.m_poly([(gx, rim_y + 10.6), (gx + 2.6, rim_y + 12.5), (gx, rim_y + 14.4), (gx - 2.6, rim_y + 12.5)])
            art.set(gem & bm, R(CYAN)[6])
            art.set(art.m_poly([(gx - 0.2, rim_y + 11.4), (gx + 1.2, rim_y + 12.5), (gx - 0.2, rim_y + 13.6)]) & bm, R(CYAN)[-1])
        glow(art, cx, rim_y + 12.5, 22.0, R(CYAN)[5], 0.14)
    # vertical flutes
    for fx in np.linspace(cx - bowl_rx + 8, cx + bowl_rx - 8, 9):
        fl = art.m_line([(fx, rim_y + 18.5), (fx + (cx - fx) * 0.05, rim_y + 33.0)], 0.8, cap=False, thr=0.35) & bm
        ys_, xs_ = np.nonzero(fl & (Yc > rim_y + 18))
        art.rgb[ys_, xs_] = R(GOLD)[2]
    # golden rim ring
    ring = art.m_ring(cx, rim_y, bowl_rx + 1.6, 9.2, 3.4)
    art.ink(ring)
    paint_bevel(art, ring, GOLD, base=0.62, top=0.24, left=0.12, bot=0.28, right=0.16, fall=2.0, ink=False)
    # glowing opening
    op = art.m_ell(cx, rim_y + 0.6, bowl_rx - 2.6, 6.2)
    art.ink(op, color=OUT)
    ys_, xs_ = np.nonzero(op)
    for y, x in zip(ys_, xs_):
        t = (y - (rim_y - 5.6)) / 11.6
        k = 0.6 + 4.4 * t + (h2(x // 2, y, sd) - 0.5) * 0.8
        art.rgb[y, x] = R(FLAME)[clamp(int(round(k)), 0, len(FLAME) - 1)]

    # ---------------- the psychic flame (golden outer + cyan core)
    f_base = rim_y + 1.5
    f_top = 8.0 if not mx else 2.0
    f_hw = 25.0 if not mx else 29.0
    fm = flame_shape(art, cx, f_base, f_top, f_hw, ramp=FLAME, seed=3, wobble=0.17)
    rimf = (art.rim(fm, "l") | art.rim(fm, "r")) & fm
    ys_, xs_ = np.nonzero(rimf)
    for y, x in zip(ys_, xs_):
        if y < f_base - 6:
            art.rgb[y, x] = R(FLAME)[2]
    glow(art, cx, f_base - 30, 40.0, R(FLAME)[5], 0.12)
    c_top = 44.0 if not mx else 38.0
    cm_ = flame_shape(art, cx, f_base - 1.0, c_top, 11.5 if not mx else 13.5, ramp=CYAN, seed=7, wobble=0.20)
    rimc = (art.rim(cm_, "l") | art.rim(cm_, "r")) & cm_
    ys_, xs_ = np.nonzero(rimc)
    for y, x in zip(ys_, xs_):
        if y < f_base - 8:
            art.rgb[y, x] = R(CYAN)[2]
    glow(art, cx, (f_base + c_top) / 2.0, 22.0, R(CYAN)[5], 0.20)

    # ---------------- embers & sparks
    emb = [(cx - 26, 36, 1.8, CYAN), (cx + 24, 30, 1.6, FLAME), (cx - 13, 20, 1.5, FLAME), (cx + 12, 12, 1.5, CYAN),
           (cx + 31, 52, 1.4, CYAN), (cx - 32, 56, 1.4, FLAME)]
    if mx:
        emb += [(cx - 20, 10, 1.4, CYAN), (cx + 20, 5, 1.3, FLAME), (cx - 36, 76, 1.3, CYAN), (cx + 37, 70, 1.3, CYAN)]
    for (ex, ey, er, ramp) in emb:
        em = art.m_poly([(ex, ey - er * 1.4), (ex + er, ey), (ex, ey + er * 1.4), (ex - er, ey)])
        art.ink(em)
        art.set(em, R(ramp)[-2])
        art.set(art.m_poly([(ex, ey - er * 0.9), (ex + er * 0.6, ey), (ex, ey + er * 0.9), (ex - er * 0.6, ey)]) & em, R(ramp)[-1])
    spark(art, cx - 16, 56, 1.8, R(CYAN)[7], R(CYAN)[-1])
    spark(art, cx + 18, 46, 1.6, R(FLAME)[7], R(FLAME)[-1])
    return dict(art=art, platform_px=None, emit_px=(cx, (f_base + c_top) / 2.0 - 4.0))


# ====================================================================== 6. THOUSAND SONS BARRACKS
def cone_roof(art, cx, y_eave, y_apex, hw, ramp=RED, seed=0, tiles=False):
    pts = [(cx - hw, y_eave), (cx + hw, y_eave), (cx + 2.0, y_apex + 2.5), (cx, y_apex), (cx - 2.0, y_apex + 2.5)]
    m = art.m_poly(pts)
    art.ink(m)
    paint_cyl(art, m, ramp, base=0.48, peak=0.62, peak_at=0.32, width=0.26, floor=0.26, right_k=0.10, ink=False)
    bb = art.bbox(m)
    if tiles:
        for y in range(bb[1] + 4, bb[3], 5):
            for x in range(bb[0], bb[2] + 1):
                if m[y, x]:
                    art.rgb[y, x] = art.rgb[y, x] * 0.72
                if y + 1 < art.H and m[y + 1, x] and h2(x // 2, y, seed) > 0.35:
                    art.rgb[y + 1, x] = np.minimum(np.array([255, 255, 255], np.float32), art.rgb[y + 1, x] * 1.18)
    else:
        # shingle ribs converging to the apex
        for fx in (cx - hw * 0.55, cx - hw * 0.2, cx + hw * 0.2, cx + hw * 0.55):
            rb = art.m_line([(fx, y_eave - 1), (cx + (fx - cx) * 0.12, y_apex + 4)], 0.8, cap=False, thr=0.35) & m
            ys_, xs_ = np.nonzero(rb)
            art.rgb[ys_, xs_] = art.rgb[ys_, xs_] * 0.72
    # gold eave band with upturned tips
    gold_band(art, cx - hw - 1.6, y_eave - 4.6, cx + hw + 1.6, y_eave + 1.0, GOLD, rivets=5 if hw > 15 else 3)
    for sgn in (-1, 1):
        tip = art.m_poly([(cx + sgn * (hw + 0.5), y_eave - 4.8), (cx + sgn * (hw + 3.4), y_eave - 8.4), (cx + sgn * (hw + 1.6), y_eave - 3.0)])
        art.ink(tip)
        paint_bevel(art, tip, GOLD, base=0.56, top=0.22, left=0.16, bot=0.24, right=0.16, fall=1.4, ink=False)
    # apex finial
    fb = art.m_ell(cx, y_apex - 1.2, 2.3, 2.3)
    art.ink(fb)
    paint_bevel(art, fb, GOLD, base=0.58, top=0.28, left=0.22, bot=0.26, right=0.20, fall=1.4, ink=False)
    return m


def tower_barracks(lv):
    mx = (lv == "max")
    art = Art(128, 160)
    cx = 64
    sd = 801 if mx else 800
    Yc = np.arange(art.H)[:, None]

    # ---------------- foundation slab
    m = art.m_poly([(4, 152), (124, 152), (124, 160), (4, 160)])
    brick_paint(art, m, STONE_W, bw=13, bh=4, base=0.58, seed=sd + 1, jit=0.36, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE_W)[-2])
    art.set(art.rim(m, "b") & m, R(STONE_W)[0])

    # ---------------- curtain wall
    wsil = rect_mask(art, 30, 102, 98, 153)
    art.ink(wsil)
    paint_bevel(art, wsil, RED, base=0.46, top=0.22, left=0.14, bot=0.26, right=0.16, fall=2.4, noise=0.24, seed=sd + 2, ink=False)
    # stone base course
    sb = rect_mask(art, 30, 139, 98, 153)
    brick_paint(art, sb, STONE, bw=11, bh=5, base=0.50, seed=sd + 3, jit=0.34, hl=0.9, chip=0.06, ink=False, x0=26, y0=141)
    art.set(art.rim(sb, "t") & sb, R(GOLD)[6])
    art.set(art.rim(sb, "t") & sb & (Yc == 139), R(OUT))
    gold_band(art, 29.4, 100.4, 98.6, 104.6, GOLD, rivets=8, seed=sd)
    gold_band(art, 29.6, 135.4, 98.4, 139.4, GOLD, rivets=9, seed=sd + 1)
    # merlons on the curtain
    for (mx0, mx1) in ((32, 42), (44, 54), (74, 84), (86, 96)):
        mm = art.m_poly([(mx0, 103), (mx1, 103), (mx1, 92), (mx0, 92)])
        art.ink(mm)
        paint_bevel(art, mm, RED, base=0.46, top=0.24, left=0.16, bot=0.26, right=0.18, fall=2.0, noise=0.2, seed=sd + 4 + mx0, ink=False)
        gold_band(art, mx0 - 0.8, 89.4, mx1 + 0.8, 93.2, GOLD, rivets=0)
    # cyan banners hanging on the curtain wall
    banner(art, 34.6, 45.4, 104.6, 132.0, kind="cyan", seed=2, swallow=True)
    banner(art, 82.6, 93.4, 104.6, 132.0, kind="cyan", seed=4, swallow=True)

    # ---------------- gatehouse
    gsil = art.m_poly([(48, 154), (80, 154), (80, 74), (48, 74)])
    art.ink(gsil)
    paint_bevel(art, gsil, RED, base=0.46, top=0.22, left=0.14, bot=0.26, right=0.16, fall=2.4, noise=0.24, seed=sd + 10, ink=False)
    # stone base course on the gatehouse (sides of the gate)
    gsb = gsil & (Yc >= 138)
    brick_paint(art, gsb, STONE, bw=10, bh=5, base=0.50, seed=sd + 11, jit=0.34, hl=0.9, chip=0.05, ink=False, x0=44, y0=140)
    art.set(gsil & (Yc == 138), R(OUT))
    art.set(gsil & (Yc == 139), R(GOLD)[6])
    # gold corner pilasters on the gatehouse
    for (px0, px1) in ((47.6, 52.4), (75.6, 80.4)):
        pm = rect_mask(art, px0, 76, px1, 152)
        art.ink(pm)
        paint_bevel(art, pm, GOLD, base=0.52, top=0.24, left=0.22, bot=0.26, right=0.22, fall=1.8, noise=0.15, seed=sd + 12, ink=False)
        for ry_ in range(84, 148, 11):
            rivet(art, (px0 + px1) / 2.0 - 1.0, ry_, GOLD, big=True)
    # top gold band + merlons of the gatehouse
    gold_band(art, 47.4, 74.4, 80.6, 79.0, GOLD, rivets=5, seed=sd + 2)
    for (mx0, mx1) in ((49.2, 56.6), (59.4, 68.6), (71.4, 78.8)):
        mm = art.m_poly([(mx0, 77), (mx1, 77), (mx1, 66), (mx0, 66)])
        art.ink(mm)
        paint_bevel(art, mm, RED, base=0.46, top=0.24, left=0.16, bot=0.26, right=0.18, fall=2.0, noise=0.2, seed=sd + 13 + mx0, ink=False)
        gold_band(art, mx0 - 0.8, 63.4, mx1 + 0.8, 67.2, GOLD, rivets=0)
        if mx:
            sm = art.poly if False else art.m_poly([(mx0 + 1.6, 62.6), (mx1 - 1.6, 62.6), ((mx0 + mx1) / 2, 56.0)])
            art.ink(sm)
            paint_bevel(art, sm, GOLD, base=0.56, top=0.10, left=0.20, bot=0.26, right=0.0, fall=1.4, ink=False)
    # Horus-eye plaque above the gate
    plq = rect_mask(art, 52.6, 83.4, 75.4, 102.6)
    art.ink(plq)
    paint_bevel(art, plq, GOLD, base=0.54, top=0.26, left=0.16, bot=0.28, right=0.18, fall=2.0, noise=0.15, seed=sd + 14, ink=False)
    pli = rect_mask(art, 55.0, 85.8, 73.0, 100.2)
    art.ink(pli, color=OUT)
    paint_bevel(art, pli, RED, base=0.44, top=0.20, left=0.14, bot=0.24, right=0.16, fall=2.2, noise=0.2, seed=sd + 15, ink=False)
    horus_eye(art, 64, 93.0, 5.2, 2.8, span=7.6, blades=2, glow_it=True, seed=sd)
    # gate (warm glowing interior + portcullis)
    arch_window(art, 64, 131.0, 9.0, 17.5, kind="warm", frame=GOLD, seed=sd + 16, f=2.8, bars=True)
    glow(art, 64, 142, 15.0, R(WARM)[5], 0.14)
    # warm arched windows flanking the gate
    arch_window(art, 56.6, 110.6, 1.9, 6.0, kind="warm", frame=GOLD, seed=sd + 17, f=1.2, bars=False)
    arch_window(art, 71.4, 110.6, 1.9, 6.0, kind="warm", frame=GOLD, seed=sd + 18, f=1.2, bars=False)

    # ---------------- twin towers
    t_rx = 13.5 if not mx else 15.0
    txl, txr = (20.0, 108.0) if not mx else (19.0, 109.0)
    t_top, t_bot = 68.0, 153.0
    roof_apex = 36.0 if not mx else 26.0
    for ti, dcx in enumerate((txl, txr)):
        sil = round_tower(art, dcx, t_top, t_bot, t_rx, RED, seed=sd + 20 + ti, base=0.48, peak=0.62, floor=0.26)
        # stone base course
        tsb = sil & (Yc >= 137)
        brick_paint(art, tsb, STONE, bw=9, bh=4, base=0.50, seed=sd + 22 + ti, jit=0.34, hl=0.9, chip=0.05, ink=False, x0=dcx - 16, y0=139)
        art.set(sil & (Yc == 136), R(OUT))
        art.set(sil & (Yc == 137), R(GOLD)[6])
        band_in(art, sil, 132.0, 137.4, GOLD, rivets=5, seed=sd + 1)
        band_in(art, sil, 69.6, 75.4, GOLD, rivets=4, seed=sd + 2)
        # cyan rune ring + warm arched windows
        arch_window(art, dcx, 88.0, 2.8, 9.0, kind="warm", frame=GOLD, seed=sd + 24 + ti, f=1.5)
        arch_window(art, dcx, 110.0, 2.8, 9.0, kind="warm", frame=GOLD, seed=sd + 26 + ti, f=1.5)
        glyph_px(art, round(dcx - 2.5), 122, 1 if ti == 0 else 5, R(CYAN)[6])
        # roof
        roof_ramp = GOLD if mx else RED
        cone_roof(art, dcx, 66.6, roof_apex, t_rx + 3.6 if not mx else t_rx + 3.0, ramp=roof_ramp, seed=sd + 30 + ti, tiles=mx)
        # flag on the roof apex
        flag(art, dcx, (roof_apex - 3.0) if not mx else (roof_apex - 3.0), length=19.0 if not mx else 25.0, h=9.5 if not mx else 12.0,
             kind="cyan", wave=1.6, seed=sd + 40 + ti, emblem=True, pole_bottom=roof_apex + 2.0)

    # ---------------- cheval de frise in front of the gate (max)
    if mx:
        beam = art.m_poly([(33, 152.0), (95, 152.0), (95, 155.6), (33, 155.6)])
        art.ink(beam)
        paint_bevel(art, beam, WOOD, base=0.56, top=0.24, left=0.10, bot=0.26, right=0.12, fall=1.6, noise=0.2, seed=sd + 50, ink=False)
        for ex in (33.6, 91.4):
            cap = rect_mask(art, ex, 151.6, ex + 3.8, 156.0)
            art.ink(cap)
            paint_bevel(art, cap, GOLD, base=0.54, top=0.24, left=0.18, bot=0.26, right=0.18, fall=1.4, ink=False)
        for sx in (40.5, 52.0, 64.0, 76.0, 87.5):
            for sgn in (-1, 1):
                l0 = (sx - sgn * 6.6, 159.6)
                l1 = (sx + sgn * 6.6, 144.6)
                st = art.m_line([l0, l1], 2.2, cap=True)
                art.ink(st)
                paint_cyl(art, st, WOOD, base=0.52, peak=0.56, peak_at=0.30, width=0.30, floor=0.34, ink=False)
                # steel tip
                tip = art.m_poly([(sx + sgn * 6.6 + sgn * 3.4, 144.6 - 3.4), (sx + sgn * 6.6 - sgn * 1.9, 144.6 - 1.9 + 0.2),
                                  (sx + sgn * 6.6 + sgn * 1.9, 144.6 + 1.9 + 0.2)]) if False else None
                tp = art.m_line([l1, (sx + sgn * 9.0, 141.8)], 1.8, cap=True)
                art.ink(tp)
                paint_cyl(art, tp, STEEL, base=0.62, peak=0.60, peak_at=0.30, width=0.30, floor=0.40, ink=False)

    # ---------------- sparkles
    spark(art, 64, 52.0 if mx else 60.0, 1.9, R(CYAN)[7], R(CYAN)[-1])
    return dict(art=art, platform_px=None, emit_px=(cx, 93.0))


# ====================================================================== 7. PYRAMID SANCTUARY (160x160)
def tower_sanctuary():
    art = Art(160, 160)
    cx = 80
    sd = 900
    Yc = np.arange(art.H)[:, None]
    nG = len(GOLD)

    # ---------------- ground slab
    m = art.m_poly([(4, 153), (156, 153), (156, 160), (4, 160)])
    brick_paint(art, m, STONE_W, bw=14, bh=4, base=0.50, seed=sd + 1, jit=0.36, hl=0.9, chip=0.06)
    art.set(art.rim(m, "t") & m, R(STONE_W)[-2])
    art.set(art.rim(m, "b") & m, R(STONE_W)[0])

    # ---------------- ziggurat tiers
    tiers = [
        (147.0, 154.0, 62.0, 70.0),
        (133.0, 147.0, 53.0, 61.0),
        (119.0, 133.0, 44.0, 52.0),
        (105.0, 119.0, 35.0, 43.0),
        (92.0, 105.0, 26.0, 34.0),
    ]
    for ti, (yt, yb, hwt, hwb) in enumerate(tiers):
        sil = art.m_poly([(cx - hwb, yb), (cx + hwb, yb), (cx + hwt, yt), (cx - hwt, yt)])
        art.ink(sil)
        y_ledge = yt + 3.6
        for y in range(int(yt), int(yb) + 1):
            t = (y - yt) / max(1.0, yb - yt)
            xl = cx - lerp(hwt, hwb, t)
            xr = cx + lerp(hwt, hwb, t)
            for x in range(int(xl) - 1, int(xr) + 2):
                if x < 0 or x >= art.W or not sil[y, x]:
                    continue
                tx = (x - xl) / max(1.0, xr - xl)
                if y < int(round(y_ledge)):
                    # bright top ledge
                    k = 9.0 - 1.4 * tx - 0.5 * (y - yt)
                    if y == int(yt):
                        k = 9.6
                elif y >= yb - 1:
                    art.rgb[y, x] = R(OUT)
                    art.a[y, x] = True
                    continue
                else:
                    ty = (y - y_ledge) / max(1.0, yb - 1.5 - y_ledge)
                    k = 7.0 - 2.9 * tx + 0.9 * math.exp(-(y - y_ledge) / 1.8) - 1.3 * smooth((ty - 0.55) / 0.45)
                    k += (h2(x // 2, y // 2, sd + ti) - 0.5) * 0.7
                    if tx < 0.05:
                        k = 8.6
                    elif tx > 0.95:
                        k = 3.0
                # black-stone quoins at the tier ends
                if x < xl + 4.6 or x > xr - 4.6:
                    kk = 5.2 - 1.6 * (0.5 if x > xr - 4.6 else 0.0) - 0.6 * (y % 4 == 0) + (h2(x // 2, y // 4, sd + 5) - 0.5) * 1.6
                    if y % 4 == 0:
                        art.rgb[y, x] = R(STONE)[1]
                    else:
                        art.rgb[y, x] = R(STONE)[clamp(int(round(kk)), 1, 7)]
                    art.a[y, x] = True
                    continue
                art.rgb[y, x] = R(GOLD)[clamp(int(round(k)), 0, nG - 1)]
                art.a[y, x] = True
        # ink line under the ledge
        art.set(sil & (Yc == int(round(y_ledge))), R(GOLD)[2])
        # carved runes on the riser (outside the staircase lane)
        for off in (-(hwt - 11), -(hwt - 23), (hwt - 23), (hwt - 11)):
            gx = cx + off - 2.5
            if 66 < gx + 2.5 < 94:
                continue
            glyph_px(art, round(gx), round(y_ledge + 2.2), (ti * 4 + int(off)) % len(GLYPHS), R(CYAN)[7])
        # rivets along the ledge
        for rx_ in np.linspace(cx - hwt + 8, cx + hwt - 8, 7):
            if 64 < rx_ < 96:
                continue
            rivet(art, rx_ - 1, y_ledge - 2.4, GOLD, big=False)

    # ---------------- grand central staircase
    st = art.m_poly([(66, 154), (94, 154), (87, 92), (73, 92)])
    art.ink(st)
    step_h = 4.2
    y_ = 153.4
    while y_ > 92.0:
        y_top = y_ - step_h
        for yy in range(int(max(92, y_top)), int(y_) + 1):
            if yy < 0 or yy >= art.H:
                continue
            for x in range(64, 96):
                if not st[yy, x]:
                    continue
                if yy > y_ - 1.5:
                    art.rgb[yy, x] = R(OUT)
                elif yy > y_ - 2.6:
                    art.rgb[yy, x] = R(GOLD)[7]
                elif yy > y_ - 3.3:
                    art.rgb[yy, x] = R(GOLD)[8]
                else:
                    tx = (x - 66) / 28.0
                    k = 6.2 - 2.4 * tx + (h2(x // 2, yy // 2, sd + 7) - 0.5) * 0.6
                    art.rgb[yy, x] = R(GOLD)[clamp(int(round(k)), 0, nG - 1)]
                art.a[yy, x] = True
        y_ -= step_h
    # balustrades along the staircase
    for sgn in (-1, 1):
        if sgn < 0:
            pts = [(61.0, 154), (67.2, 154), (74.0, 92), (69.0, 92)]
        else:
            pts = [(99.0, 154), (92.8, 154), (86.0, 92), (91.0, 92)]
        rail = art.m_poly(pts)
        art.ink(rail)
        paint_cyl(art, rail, GOLD, base=0.52, peak=0.60, peak_at=0.30, width=0.30, floor=0.32, right_k=0.12, ink=False)
        art.set(art.rim(rail, "t") & rail, R(GOLD)[-1])
        n_r = 9
        for k in range(n_r):
            t = (k + 0.5) / n_r
            gy = lerp(150.0, 96.0, t)
            gx = lerp(64.2 if sgn < 0 else 95.8, 71.6 if sgn < 0 else 88.4, t)
            dm = art.m_poly([(gx, gy - 2.2), (gx + 1.8, gy), (gx, gy + 2.2), (gx - 1.8, gy)])
            art.set(dm, R(CYAN)[6])
            art.set(art.m_poly([(gx, gy - 1.1), (gx + 0.9, gy), (gx, gy + 1.1), (gx - 0.9, gy)]), R(CYAN)[-1])

    # ---------------- small braziers on the tier ledges
    def brazier(x, y_base, w=5.5, flame_h=11.0, seed=0, stem_h=6.0):
        sm = rect_mask(art, x - w * 0.45, y_base - stem_h, x + w * 0.45, y_base)
        art.ink(sm)
        paint_bevel(art, sm, GOLD, base=0.48, top=0.22, left=0.20, bot=0.24, right=0.20, fall=1.6, ink=False)
        cm_ = art.m_poly([(x - w, y_base - stem_h - 4.4), (x + w, y_base - stem_h - 4.4), (x + w * 0.55, y_base - stem_h + 1.2), (x - w * 0.55, y_base - stem_h + 1.2)])
        art.ink(cm_)
        paint_bevel(art, cm_, GOLD, base=0.52, top=0.24, left=0.18, bot=0.26, right=0.18, fall=1.6, ink=False)
        rim = rect_mask(art, x - w - 0.6, y_base - stem_h - 5.8, x + w + 0.6, y_base - stem_h - 3.4)
        art.ink(rim)
        paint_bevel(art, rim, GOLD, base=0.58, top=0.26, left=0.16, bot=0.26, right=0.18, fall=1.4, ink=False)
        fy = y_base - stem_h - 5.0
        flame_shape(art, x, fy, fy - flame_h, w * 0.72, ramp=CYAN, seed=seed, wobble=0.2)
        glow(art, x, fy - flame_h * 0.4, flame_h * 1.15, R(CYAN)[5], 0.26)

    brazier(41.0, 123.0, w=4.6, flame_h=10.0, seed=3, stem_h=5.0)
    brazier(119.0, 123.0, w=4.6, flame_h=10.0, seed=4, stem_h=5.0)

    # ---------------- top shrine
    # stepped golden cap
    cap1 = art.m_poly([(60, 92), (100, 92), (98, 86), (62, 86)])
    art.ink(cap1)
    paint_bevel(art, cap1, GOLD, base=0.56, top=0.26, left=0.14, bot=0.28, right=0.16, fall=2.2, ink=False)
    # shrine body
    body = art.m_poly([(63, 87), (97, 87), (97, 75), (63, 75)])
    art.ink(body)
    paint_bevel(art, body, RED, base=0.46, top=0.22, left=0.14, bot=0.26, right=0.16, fall=2.2, noise=0.22, seed=sd + 11, ink=False)
    for (px0, px1) in ((62.6, 67.6), (92.4, 97.4)):
        pm = rect_mask(art, px0, 75, px1, 88)
        art.ink(pm)
        paint_bevel(art, pm, GOLD, base=0.52, top=0.24, left=0.22, bot=0.26, right=0.22, fall=1.8, ink=False)
    arch_window(art, cx, 82.4, 3.6, 4.6, kind="cyan", frame=GOLD, seed=sd + 12, f=1.5, bars=True)
    # upper golden tiers
    cap2 = art.m_poly([(61, 76), (99, 76), (95, 70), (65, 70)])
    art.ink(cap2)
    paint_bevel(art, cap2, GOLD, base=0.56, top=0.26, left=0.14, bot=0.28, right=0.16, fall=2.0, noise=0.15, seed=sd + 13, ink=False)
    cap3 = art.m_poly([(67, 71), (93, 71), (89, 66), (71, 66)])
    art.ink(cap3)
    paint_bevel(art, cap3, GOLD, base=0.58, top=0.28, left=0.14, bot=0.28, right=0.16, fall=2.0, noise=0.15, seed=sd + 14, ink=False)
    horus_eye(art, cx, 68.5, 4.4, 2.2, span=0.0, glow_it=True, seed=sd + 15)
    # golden horns bracketing the shrine
    for sgn in (-1, 1):
        hx_ = cx + sgn * 16.0
        hm = art.m_poly([(hx_, 86), (hx_ + sgn * 6.0, 86), (hx_ + sgn * 11.0, 72), (hx_ + sgn * 13.0, 58), (hx_ + sgn * 6.5, 68), (hx_ + sgn * 1.0, 76)])
        art.ink(hm)
        paint_bevel(art, hm, GOLD, base=0.56, top=0.0, left=0.24 if sgn > 0 else 0.0, bot=0.24,
                    right=0.0 if sgn > 0 else 0.24, fall=2.0, noise=0.2, seed=sd + 16 + sgn, ink=False)

    # ---------------- big flanking obelisk-braziers
    brazier(14.0, 155.0, w=7.0, flame_h=20.0, seed=1, stem_h=20.0)
    brazier(146.0, 155.0, w=7.0, flame_h=20.0, seed=2, stem_h=20.0)
    # stone plinth blocks under the great braziers (in front)
    for bx_ in (14.0, 146.0):
        bp = art.m_poly([(bx_ - 10.0, 160), (bx_ + 10.0, 160), (bx_ + 8.2, 153.4), (bx_ - 8.2, 153.4)])
        art.ink(bp)
        brick_paint(art, bp, STONE, bw=7, bh=4, base=0.52, seed=sd + 20 + int(bx_), jit=0.3, hl=0.85, chip=0.05, ink=False, x0=bx_ - 8, y0=154)
        art.set(art.rim(bp, "t") & bp, R(GOLD)[6])

    # ---------------- halo ring
    glow(art, cx, 34, 48.0, R(CYAN)[5], 0.14, ry=22)
    halo = art.m_ring(cx, 34.0, 42.0, 9.5, 2.7)
    art.ink(halo)
    for y in range(20, 48):
        for x in range(32, 130):
            if not halo[y, x]:
                continue
            t = (y - 24.5) / 19.0
            k = 8.4 - 5.6 * t + (h2(x // 2, y // 2, sd) - 0.5) * 0.8
            art.rgb[y, x] = R(GOLD)[clamp(int(round(k)), 0, nG - 1)]
            art.a[y, x] = True
    for ang_deg in (24, 156, 204, 336):
        a = math.radians(ang_deg)
        gx, gy = cx + math.cos(a) * 42.0, 34.0 + math.sin(a) * 9.5
        dm = art.m_poly([(gx, gy - 2.8), (gx + 2.4, gy), (gx, gy + 2.8), (gx - 2.4, gy)])
        art.ink(dm)
        art.set(dm, R(CYAN)[5])
        art.set(art.m_poly([(gx, gy - 1.6), (gx + 1.2, gy), (gx, gy + 1.6), (gx - 1.2, gy)]) & dm, R(CYAN)[-1])

    # ---------------- floating great crystal
    crystal(art, cx, 30.0, 16.5, 24.0, ramp=CYAN, ink=True, streak=True)
    glow(art, cx, 30.0, 30.0, R(CYAN)[5], 0.16, ry=32)
    # floating rock shards beneath / beside the crystal
    for (sx, sy, r_) in ((cx - 24.0, 48.0, 2.8), (cx + 24.0, 46.0, 2.6), (cx - 8.0, 58.0, 2.0), (cx + 9.0, 57.0, 1.8)):
        sh = art.m_poly([(sx, sy - r_ * 1.7), (sx + r_, sy), (sx, sy + r_ * 1.4), (sx - r_, sy)])
        art.ink(sh)
        paint_bevel(art, sh, GOLD, base=0.56, top=0.22, left=0.16, bot=0.24, right=0.16, fall=1.4, ink=False)
    # sparkles
    spark(art, cx - 16, 16, 2.2, R(CYAN)[7], R(CYAN)[-1])
    spark(art, cx + 18, 40, 2.0, R(CYAN)[7], R(CYAN)[-1])
    spark(art, cx - 34, 44, 1.6, R(CYAN)[6], R(CYAN)[-1])
    spark(art, cx + 36, 24, 1.6, R(CYAN)[6], R(CYAN)[-1])
    spark(art, 42, 88, 1.5, R(CYAN)[6], R(CYAN)[-1])
    spark(art, 120, 84, 1.5, R(CYAN)[6], R(CYAN)[-1])
    return dict(art=art, platform_px=None, emit_px=(cx, 30.0))
