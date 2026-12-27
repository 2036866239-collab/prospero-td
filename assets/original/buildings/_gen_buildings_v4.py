#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate v4 tower buildings (hand-painted pixel style, same pixel language as enemies).

Outputs (this folder): tower_*_lv1.png / tower_*_max.png / tower_sanctuary.png,
_buildings_manifest.json, _preview_buildings.png
Run:  python _gen_buildings_v4.py [name-filter]
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import _bld_towers as T  # noqa: E402
from _bld_core import OUT, CYAN, GOLD, WARM, RED, hx  # noqa: E402

BG_PREVIEW = (36, 40, 48)

# (key, module fn, human label, display_h, canvas_w, canvas_h)
SPECS = [
    ("rubric_marine", "tower_rubric", "红字炮台 Rubric Bastion", 220),
    ("sorcerer", "tower_sorcerer", "巫师尖塔 Sorcerer Spire", 220),
    ("pyramid_nexus", "tower_nexus", "奥术方尖碑 Arcane Obelisk", 220),
    ("frost_spire", "tower_frost", "霜晶塔 Frost Spire", 220),
    ("flame_brazier", "tower_flame", "烈火灵炬塔 Flame Brazier", 220),
    ("barracks", "tower_barracks", "千子兵营 Thousand Sons Barracks", 220),
]
SANCTUARY = ("sanctuary", "tower_sanctuary", "金字塔圣所 Pyramid Sanctuary", 260)


def export_art(art, path):
    arr = np.zeros((art.H, art.W, 4), np.uint8)
    arr[..., :3] = np.clip(np.rint(art.rgb), 0, 255).astype(np.uint8)
    arr[..., 3] = np.where(art.a, 255, 0)
    im = Image.fromarray(arr, "RGBA").resize((art.W * 2, art.H * 2), Image.Resampling.NEAREST)
    im.save(path)
    return im


def font(size=13, bold=False):
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def validate(path):
    im = Image.open(path)
    assert im.mode == "RGBA", f"{path}: mode {im.mode}"
    a = np.asarray(im)
    alpha = a[..., 3]
    assert set(np.unique(alpha)).issubset({0, 255}), f"{path}: non-binary alpha"
    corners = [alpha[0, 0], alpha[0, -1], alpha[-1, 0], alpha[-1, -1]]
    assert all(c == 0 for c in corners), f"{path}: corner not transparent {corners}"
    # no stray fringe: every opaque pixel should have at least 1 opaque 4-neighbour (no isolated pixels)
    m = alpha > 0
    nb = np.zeros_like(m)
    nb[1:, :] |= m[:-1, :]
    nb[:-1, :] |= m[1:, :]
    nb[:, 1:] |= m[:, :-1]
    nb[:, :-1] |= m[:, 1:]
    iso = int(np.sum(m & ~nb))
    # bottom edge touched, horizontally centred
    ys, xs = np.nonzero(m)
    bottom_touch = int(ys.max()) >= alpha.shape[0] - 2
    cx = (xs.min() + xs.max()) / 2.0
    return dict(size=im.size, opaque=int(m.sum()), isolated=iso, bottom_touch=bottom_touch,
                centre_off=round(cx - alpha.shape[1] / 2.0, 1))


def build_preview(entries, out_path):
    cell_w, cell_h = 300, 344
    pad = 18
    cols = 7
    rows = 2
    header = 54
    label_h = 40
    W = pad * 2 + cols * cell_w + (cols - 1) * 10
    H = header + rows * (cell_h + label_h) + pad
    im = Image.new("RGB", (W, H), BG_PREVIEW)
    d = ImageDraw.Draw(im)
    f_title = font(17, True)
    f_small = font(11)
    f_lab = font(12, True)
    d.text((pad, 10), "v4 tower buildings - hand-painted pixel pass (256x320 / sanctuary 320x320, RGBA)", font=f_title, fill=(236, 240, 248))
    d.text((pad, 32), "row 1: lv1   |   row 2: max   |   cyan + = platform_px (standing unit)   |   amber + = emit_anchor_px", font=f_small, fill=(150, 160, 178))

    def paste_tile(entry, col, row):
        x0 = pad + col * (cell_w + 10)
        y0 = header + row * (cell_h + label_h)
        # tile bg
        d.rounded_rectangle([x0, y0, x0 + cell_w - 1, y0 + cell_h - 1], radius=6, fill=(43, 48, 58), outline=(62, 69, 84))
        img = entry["image"]
        sc = min(1.0, (cell_w - 14) / img.width, (cell_h - 14) / img.height)
        if sc < 1.0:
            shown = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.Resampling.LANCZOS)
        else:
            shown = img
        ox = x0 + (cell_w - shown.width) // 2
        oy = y0 + cell_h - 6 - shown.height
        im.paste(shown, (ox, oy), shown)
        k = shown.width / img.width
        for key, colr in (("platform_px", (90, 230, 235)), ("emit_anchor_px", (255, 180, 70))):
            if entry.get(key):
                px_, py_ = entry[key]
                mx, my = ox + px_ * k, oy + py_ * k
                d.line([mx - 6, my, mx + 6, my], fill=colr, width=1)
                d.line([mx, my - 6, mx, my + 6], fill=colr, width=1)
                d.ellipse([mx - 2, my - 2, mx + 2, my + 2], outline=colr)
        # label
        ly = y0 + cell_h + 4
        d.text((x0 + 4, ly), entry["file"], font=f_lab, fill=(232, 236, 244))
        sub = f"{entry['size'][0]}x{entry['size'][1]}  h={entry['suggested_display_height']}  emit={entry['emit_anchor_px']}"
        if entry.get("platform_px"):
            sub += f"  plat={entry['platform_px']}"
        d.text((x0 + 4, ly + 16), sub, font=f_small, fill=(148, 158, 176))

    idx = 0
    # row 1: lv1 & sanctuary; row 2: max & note
    for i, e in enumerate(entries):
        file = e["file"]
        if file.endswith("_lv1.png"):
            col = i // 2 if False else None
    colmap = {}
    c = 0
    for e in entries:
        if e["file"].endswith("_lv1.png"):
            colmap[e["file"].rsplit("_lv1", 1)[0]] = c
            c += 1
    colmap["tower_sanctuary.png"] = c
    for e in entries:
        f = e["file"]
        if f.endswith("_lv1.png"):
            paste_tile(e, colmap[f.rsplit("_lv1", 1)[0]], 0)
        elif f.endswith("_max.png"):
            paste_tile(e, colmap[f.rsplit("_max", 1)[0]], 1)
        else:
            paste_tile(e, colmap.get(f, 6), 0)
    im.save(out_path)


def main():
    filt = sys.argv[1] if len(sys.argv) > 1 else None
    manifest = {
        "note": ("v4 tower buildings: hand-painted pixel style (2x nearest from 128x160 art grid; sanctuary 160x160). "
                 "bottom_center anchor (building bottom touches canvas bottom, horizontally centred). "
                 "emit_anchor_px = muzzle / altar / crystal-top point in canvas pixels for muzzle flash & beam origins. "
                 "platform_px = centre of the standing deck in canvas pixels for ts_gunner / ts_sorcerer (sprite bottom-centre)."),
        "buildings": [],
    }
    entries = []
    report = []
    for key, fn_name, label, dh in SPECS + [SANCTUARY]:
        fn = getattr(T, fn_name, None)
        if fn is None:
            continue
        levels = [("lv1", dh)] if key == "sanctuary" else [("lv1", dh), ("max", dh)]
        for lv, disp in levels:
            if key == "sanctuary":
                fname = f"tower_{key}.png"
            else:
                fname = f"tower_{key}_{lv}.png"
            if filt and filt not in fname:
                continue
            res = fn(lv) if key != "sanctuary" else fn()
            art = res["art"]
            path = os.path.join(HERE, fname)
            img = export_art(art, path)
            v = validate(path)
            report.append((fname, v))
            ent = {
                "path": f"buildings/{fname}",
                "file": fname,
                "size": [art.W * 2, art.H * 2],
                "suggested_display_height": disp,
                "emit_anchor_px": [int(round(res["emit_px"][0] * 2)), int(round(res["emit_px"][1] * 2))],
            }
            if res.get("platform_px") is not None:
                ent["platform_px"] = [int(round(res["platform_px"][0] * 2)), int(round(res["platform_px"][1] * 2))]
            ent["image"] = img
            entries.append(ent)

    if not filt:
        # order: for each tower lv1 then max, sanctuary last
        order = {f"tower_{k}": i for i, (k, *_r) in enumerate(SPECS)}
        entries.sort(key=lambda e: (order.get(e["file"].rsplit("_", 1)[0], 99), 0 if e["file"].endswith("_lv1.png") else (1 if e["file"].endswith("_max.png") else 2)))
        # manifest in original spec order: lv1, max per tower, sanctuary last
        for e in entries:
            manifest["buildings"].append({k: v for k, v in e.items() if k != "image"})
        with open(os.path.join(HERE, "_buildings_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        build_preview(entries, os.path.join(HERE, "_preview_buildings.png"))
    for fname, v in report:
        print(f"{fname:32s} {v}")


if __name__ == "__main__":
    main()
