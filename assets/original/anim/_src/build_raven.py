"""Build the storm_raven strips, append the manifest entry and build the preview sheet.

Outputs (in assets/original/anim/):
  storm_raven_{idle,walk,attack,death}.png
  _preview_raven.png
and appends "storm_raven" to _anim_manifest.json (existing units untouched).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ANIM_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import rig_storm_raven

CELL = (128, 128)
FPS = {"idle": 8, "walk": 12, "attack": 12, "death": 10}
EXPECTED = {"idle": 4, "walk": 6, "attack": 4, "death": 5}
STATES = ["idle", "walk", "attack", "death"]
BOTTOM_GAP_MIN = 8

PREVIEW_BG = (46, 50, 58)
PANEL_BG = (54, 59, 69)
PANEL_ALT = (48, 52, 62)
GRID = (72, 79, 94)
TEXT_MAIN = (238, 242, 250)
TEXT_DIM = (152, 164, 184)
ACCENT = (102, 214, 255)
ACCENT_WARM = (255, 205, 110)
STATE_COLORS = {"idle": (124, 200, 234), "walk": (138, 222, 174), "attack": (255, 190, 104), "death": (226, 136, 150)}


def font(name: str, size: int):
    for fn in [name, "arialbd.ttf", "arial.ttf"]:
        try:
            return ImageFont.truetype(os.path.join("C:/Windows/Fonts", fn), size)
        except Exception:
            continue
    return ImageFont.load_default()


def build_strips():
    state_imgs = {}
    for state in STATES:
        poses = getattr(rig_storm_raven, state + "_poses")()
        strip = rig_storm_raven.render(poses)
        assert strip.mode == "RGBA", (state, strip.mode)
        assert strip.size == (CELL[0] * len(poses), CELL[1]), (state, strip.size, len(poses))
        assert len(poses) == EXPECTED[state], (state, len(poses))
        state_imgs[state] = strip
        print(f"rendered storm_raven_{state}: frames={len(poses)}")
    return state_imgs


def validate(state_imgs):
    print("\n--- validation ---")
    cw, ch = CELL
    problems = []
    for state in STATES:
        strip = state_imgs[state].convert("RGBA")
        n = strip.width // cw
        for i in range(n):
            cell_img = strip.crop((i * cw, 0, (i + 1) * cw, ch))
            alpha = cell_img.getchannel("A")
            bb = alpha.getbbox()
            if bb is None:
                problems.append(f"{state}[{i}] EMPTY")
                continue
            x0, y0, x1, y1 = bb
            if any(alpha.getpixel(p) != 0 for p in [(0, 0), (cw - 1, 0), (0, ch - 1), (cw - 1, ch - 1)]):
                problems.append(f"{state}[{i}] corner alpha non-zero")
            bottom_gap = ch - y1
            if bottom_gap < BOTTOM_GAP_MIN:
                problems.append(f"{state}[{i}] bottom gap {bottom_gap}px < {BOTTOM_GAP_MIN} (bbox={bb})")
            if x0 <= 0 or x1 >= cw or y0 <= 0:
                problems.append(f"{state}[{i}] touches cell edge bbox={bb}")
            print(f"  {state}[{i}] bbox={bb} w={x1 - x0} h={y1 - y0} bottom_gap={bottom_gap} cx_off={(x0 + x1) / 2 - cw / 2:+.1f}")
    if problems:
        for p in problems:
            print("WARN", p)
    else:
        print("all cells OK: transparent edges, bottom gap >= 8px")
    return problems


def save_outputs(state_imgs):
    for state in STATES:
        path = ANIM_DIR / f"storm_raven_{state}.png"
        state_imgs[state].save(path, optimize=True)
        print("saved", path.name, state_imgs[state].size)


def update_manifest():
    mpath = ANIM_DIR / "_anim_manifest.json"
    with open(mpath, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    entry = {
        "cell": [CELL[0], CELL[1]],
        "display_height": 105,
        "frames": {"idle": 4, "walk": 6, "attack": 4, "death": 5},
        "fps": {"idle": 8, "walk": 12, "attack": 12, "death": 10},
    }
    prev = manifest["units"].get("storm_raven")
    manifest["units"]["storm_raven"] = entry
    if prev != entry:
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("manifest updated (_anim_manifest.json -> units.storm_raven)")
    else:
        print("manifest already up to date")


def build_preview(state_imgs, preview_cell=128):
    title_font = font("arialbd.ttf", 20)
    sub_font = font("arial.ttf", 11)
    name_font = font("arialbd.ttf", 17)
    name_cn_font = font("msyhbd.ttc", 14)
    stat_font = font("consola.ttf", 11)
    state_font = font("arialbd.ttf", 12)
    small_font = font("arial.ttf", 10)

    left_col = 188
    state_gap = 14
    top_header = 56
    state_header = 24
    right_pad = 22

    blocks = []
    x = 0
    for state in STATES:
        n = state_imgs[state].width // CELL[0]
        blocks.append((state, x, n * preview_cell))
        x += n * preview_cell + state_gap
    max_row_w = x - state_gap
    W = left_col + max_row_w + right_pad
    H = top_header + state_header + preview_cell + 26

    sheet = Image.new("RGB", (W, H), PREVIEW_BG)
    d = ImageDraw.Draw(sheet)
    d.text((20, 12), "STORM RAVEN  //  FLYING ENEMY ANIMATION ATLAS", font=title_font, fill=TEXT_MAIN)
    d.text((20, 38), "Horus Heresy fan tower defense  -  chibi 2D cartoon / crisp pixel look  -  faces RIGHT  -  flying unit: body centred, bottom 8px kept clear",
           font=sub_font, fill=TEXT_DIM)
    d.line([(18, top_header - 8), (W - 18, top_header - 8)], fill=GRID, width=1)

    y = top_header
    d.rounded_rectangle([12, y - 2, W - 14, y + state_header + preview_cell + 10], radius=8, fill=PANEL_BG, outline=GRID)
    d.text((24, y + 12), "Storm Raven", font=name_font, fill=TEXT_MAIN)
    d.text((24, y + 34), "风暴渡鸦", font=name_cn_font, fill=ACCENT)
    d.text((24, y + 62), "id: storm_raven", font=stat_font, fill=TEXT_DIM)
    d.text((24, y + 78), "cell: 128x128  RGBA", font=stat_font, fill=TEXT_DIM)
    cnt = {s: state_imgs[s].width // CELL[0] for s in STATES}
    d.text((24, y + 94), "frames: " + " / ".join(str(cnt[s]) for s in STATES), font=stat_font, fill=TEXT_DIM)
    d.text((24, y + 110), "fps: " + " / ".join(str(FPS[s]) for s in STATES), font=stat_font, fill=TEXT_DIM)
    d.text((24, y + 126), "display_height: 105px", font=stat_font, fill=ACCENT_WARM)
    d.text((24, y + 142), "anchor: centre / fly", font=stat_font, fill=TEXT_DIM)

    cell_y = y + state_header
    for state, bx, bw in blocks:
        x0 = left_col + bx
        d.text((x0 + 2, y + 6), f"{state.upper()}  x{cnt[state]}", font=state_font, fill=STATE_COLORS[state])
        d.text((x0 + bw - 54, y + 8), f"{FPS[state]} fps", font=small_font, fill=TEXT_DIM)
        n = cnt[state]
        for i in range(n):
            cx = x0 + i * preview_cell
            fill = PANEL_ALT if i % 2 == 0 else (51, 56, 66)
            d.rectangle([cx, cell_y, cx + preview_cell - 1, cell_y + preview_cell - 1], fill=fill)
            d.rectangle([cx, cell_y, cx + preview_cell - 1, cell_y + preview_cell - 1], outline=(64, 70, 84), width=1)
            # bottom 8px keep-clear guide
            d.line([(cx + 3, cell_y + preview_cell - 8), (cx + preview_cell - 4, cell_y + preview_cell - 8)], fill=(96, 106, 124), width=1)
            frame = state_imgs[state].crop((i * CELL[0], 0, (i + 1) * CELL[0], CELL[1]))
            if preview_cell != CELL[0]:
                frame = frame.resize((preview_cell, preview_cell), Image.Resampling.LANCZOS)
            sheet.paste(frame, (cx, cell_y), frame)
            d.text((cx + 3, cell_y + 2), str(i), font=small_font, fill=(122, 132, 150))
        sep_x = x0 + bw + state_gap // 2
        d.line([(sep_x, y + 5), (sep_x, cell_y + preview_cell + 2)], fill=(78, 86, 102), width=1)

    d.text((20, H - 20), "Procedural articulated pixel puppet (same puppet.py renderer as the other rigs): wings, tail, armour, head and lightning FX re-posed per frame.",
           font=sub_font, fill=TEXT_DIM)
    out = ANIM_DIR / "_preview_raven.png"
    sheet.save(out, optimize=True)
    print(f"preview saved: {out} ({sheet.size[0]}x{sheet.size[1]})")


if __name__ == "__main__":
    state_imgs = build_strips()
    problems = validate(state_imgs)
    if "--no-save" not in sys.argv:
        save_outputs(state_imgs)
        if "--no-manifest" not in sys.argv:
            update_manifest()
        build_preview(state_imgs)
    if problems:
        print(f"{len(problems)} problem(s) found")
