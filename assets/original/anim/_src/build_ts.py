"""Build the Thousand Sons defender strips, the manifest and the preview sheet.

Outputs (in assets/original/anim/):
  ts_warrior_{idle,walk,attack,death}.png
  ts_sorcerer_{idle,attack}.png
  ts_gunner_{idle,attack}.png
  _ts_manifest.json
  _preview_ts.png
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

import rig_ts_warrior
import rig_ts_sorcerer
import rig_ts_gunner

CELL = (128, 128)
FPS = {"idle": 5, "walk": 10, "attack": 10, "death": 10}
UNITS = [
    # id, display name, module, display_height, states, preview cell px
    ("ts_warrior", "Thousand Sons Warrior / 千子战士", rig_ts_warrior, 100, ["idle", "walk", "attack", "death"], 128),
    ("ts_sorcerer", "Thousand Sons Sorcerer / 千子巫师", rig_ts_sorcerer, 100, ["idle", "attack"], 128),
    ("ts_gunner", "Thousand Sons Gunner / 千子枪手", rig_ts_gunner, 100, ["idle", "attack"], 128),
]
EXPECTED = {
    "ts_warrior": {"idle": 4, "walk": 6, "attack": 4, "death": 5},
    "ts_sorcerer": {"idle": 4, "attack": 4},
    "ts_gunner": {"idle": 4, "attack": 4},
}

PREVIEW_BG = (34, 38, 46)
PANEL_BG = (43, 48, 58)
PANEL_ALT = (38, 43, 52)
GRID = (62, 69, 84)
BASELINE = (104, 114, 132)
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
    manifest = {"units": {}}
    built = []
    for uid, disp, mod, dh, states, prev_cell in UNITS:
        files = {}
        state_imgs = {}
        counts = {}
        for state in states:
            poses = getattr(mod, state + "_poses")()
            strip = mod.render(poses)
            assert strip.mode == "RGBA", (uid, state, strip.mode)
            assert strip.size == (CELL[0] * len(poses), CELL[1]), (uid, state, strip.size, CELL, len(poses))
            assert len(poses) == EXPECTED[uid][state], (uid, state, len(poses), EXPECTED[uid][state])
            path = ANIM_DIR / f"{uid}_{state}.png"
            strip.save(path, optimize=True)
            files[state] = path.name
            state_imgs[state] = strip
            counts[state] = len(poses)
        manifest["units"][uid] = {
            "cell": [CELL[0], CELL[1]],
            "display_height": dh,
            "frames": dict(counts),
            "fps": {s: FPS[s] for s in states},
            "anchor": "bottom_center",
            "facing": "right",
            "files": files,
        }
        built.append((uid, disp, dh, states, prev_cell, state_imgs))
        print(f"built {uid}: cell={CELL}, frames={counts}, display_height={dh}")
    with open(ANIM_DIR / "_ts_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return built, manifest


def validate(built):
    print("\n--- validation ---")
    problems = []
    for uid, disp, dh, states, prev_cell, state_imgs in built:
        cw, ch = CELL
        for state in states:
            strip = state_imgs[state].convert("RGBA")
            n = strip.width // cw
            for i in range(n):
                cell_img = strip.crop((i * cw, 0, (i + 1) * cw, ch))
                alpha = cell_img.getchannel("A")
                bb = alpha.getbbox()
                if bb is None:
                    problems.append(f"{uid}_{state}[{i}] EMPTY")
                    continue
                x0, y0, x1, y1 = bb
                if any(alpha.getpixel(p) != 0 for p in [(0, 0), (cw - 1, 0), (0, ch - 1), (cw - 1, ch - 1)]):
                    problems.append(f"{uid}_{state}[{i}] corner alpha non-zero")
                edge = []
                if x0 <= 0:
                    edge.append("L")
                if x1 >= cw:
                    edge.append("R")
                if y0 <= 0:
                    edge.append("T")
                if y1 >= ch - 1:
                    edge.append("B")
                if y1 < ch - 2:
                    problems.append(f"{uid}_{state}[{i}] bottom gap {ch - y1}px (bbox={bb})")
                if "L" in edge or "R" in edge or "T" in edge:
                    problems.append(f"{uid}_{state}[{i}] touches {''.join(edge)} bbox={bb}")
                # horizontal centre check (bottom-centre anchor)
                cx_off = ((x0 + x1) / 2.0) - cw / 2.0
                print(f"  {uid}_{state}[{i}] bbox={bb} h={y1 - y0} bottom_gap={ch - y1} cx_off={cx_off:+.1f}")
    if problems:
        for p in problems:
            print("WARN", p)
    else:
        print("all cells: transparent corners, bottom-grounded, no side/top clipping")
    return problems


def build_preview(built):
    title_font = font("arialbd.ttf", 22)
    sub_font = font("arial.ttf", 12)
    name_font = font("arialbd.ttf", 17)
    name_cn_font = font("msyhbd.ttc", 15)
    stat_font = font("consola.ttf", 11)
    state_font = font("arialbd.ttf", 12)
    small_font = font("arial.ttf", 10)

    left_col = 196
    state_gap = 16
    top_header = 62
    state_header = 24
    row_bottom_pad = 16
    right_pad = 26

    row_meta = []
    for uid, disp, dh, states, prev_cell, state_imgs in built:
        blocks = []
        x = 0
        for state in states:
            n = state_imgs[state].width // CELL[0]
            blocks.append((state, x, n * prev_cell))
            x += n * prev_cell + state_gap
        row_w = x - state_gap
        row_h = prev_cell
        row_meta.append((uid, disp, dh, states, prev_cell, state_imgs, blocks, row_w, row_h))
    max_row_w = max(m[7] for m in row_meta)
    W = left_col + max_row_w + right_pad
    H = top_header + sum(state_header + m[8] + row_bottom_pad for m in row_meta) + 26

    sheet = Image.new("RGB", (W, H), PREVIEW_BG)
    d = ImageDraw.Draw(sheet)

    d.text((22, 14), "THOUSAND SONS  //  DEFENDER ANIMATION ATLAS", font=title_font, fill=TEXT_MAIN)
    d.text((22, 42), "Horus Heresy fan tower defense  -  chibi 2D cartoon / crisp pixel look  -  all units face RIGHT  -  baseline aligned bottom-centre",
           font=sub_font, fill=TEXT_DIM)
    d.line([(20, top_header - 8), (W - 20, top_header - 8)], fill=GRID, width=1)

    y = top_header
    for ri, (uid, disp, dh, states, prev_cell, state_imgs, blocks, row_w, row_h) in enumerate(row_meta):
        d.rounded_rectangle([14, y - 2, W - 16, y + state_header + row_h + 10], radius=8, fill=PANEL_BG, outline=GRID)
        name_en = disp.split(" / ")[0]
        name_other = disp.split(" / ", 1)[1] if " / " in disp else ""
        nf = name_font
        for sz in (17, 16, 15, 14, 13, 12):
            nf = font("arialbd.ttf", sz)
            if d.textlength(name_en, font=nf) <= left_col - 42:
                break
        d.text((26, y + 12), name_en, font=nf, fill=TEXT_MAIN)
        d.text((26, y + 34), name_other, font=name_cn_font, fill=ACCENT)
        d.text((26, y + 62), f"id: {uid}", font=stat_font, fill=TEXT_DIM)
        d.text((26, y + 78), f"cell: {CELL[0]}x{CELL[1]}  RGBA", font=stat_font, fill=TEXT_DIM)
        cnt = {s: state_imgs[s].width // CELL[0] for s in states}
        d.text((26, y + 94), "frames: " + " / ".join(str(cnt[s]) for s in states), font=stat_font, fill=TEXT_DIM)
        d.text((26, y + 110), "fps: " + " / ".join(str(FPS[s]) for s in states), font=stat_font, fill=TEXT_DIM)
        d.text((26, y + 126), f"display_height: {dh}px", font=stat_font, fill=ACCENT_WARM)

        cell_y = y + state_header
        for state, bx, bw in blocks:
            x0 = left_col + bx
            d.text((x0 + 2, y + 6), f"{state.upper()}  x{state_imgs[state].width // CELL[0]}", font=state_font, fill=STATE_COLORS[state])
            d.text((x0 + bw - 54, y + 8), f"{FPS[state]} fps", font=small_font, fill=TEXT_DIM)
            n = state_imgs[state].width // CELL[0]
            for i in range(n):
                cx = x0 + i * prev_cell
                fill = PANEL_ALT if i % 2 == 0 else (41, 46, 56)
                d.rectangle([cx, cell_y, cx + prev_cell - 1, cell_y + row_h - 1], fill=fill)
                d.rectangle([cx, cell_y, cx + prev_cell - 1, cell_y + row_h - 1], outline=(52, 58, 70), width=1)
                by = cell_y + row_h - 3
                d.line([(cx + 3, by), (cx + prev_cell - 4, by)], fill=BASELINE, width=1)
                d.line([(cx + prev_cell // 2, cell_y + row_h - 8), (cx + prev_cell // 2, cell_y + row_h - 1)], fill=(150, 162, 182), width=1)
                frame = state_imgs[state].crop((i * CELL[0], 0, (i + 1) * CELL[0], CELL[1]))
                if prev_cell != CELL[0]:
                    frame = frame.resize((prev_cell, prev_cell), Image.Resampling.LANCZOS)
                sheet.paste(frame, (cx, cell_y), frame)
                d.text((cx + 3, cell_y + 2), str(i), font=small_font, fill=(112, 122, 140))
            sep_x = x0 + bw + state_gap // 2
            d.line([(sep_x, y + 5), (sep_x, cell_y + row_h + 2)], fill=(68, 76, 92), width=1)
        y += state_header + row_h + row_bottom_pad

    d.text((22, H - 22), "Generated procedurally as articulated pixel puppets (same renderer as the enemy rigs): armour, helmet crest/horns, cloth, weapons and psychic FX are re-posed per frame.",
           font=sub_font, fill=TEXT_DIM)
    out = ANIM_DIR / "_preview_ts.png"
    sheet.save(out, optimize=True)
    print(f"preview saved: {out} ({sheet.size[0]}x{sheet.size[1]})")

    # row crops for close inspection (not deliverables, kept in _src)
    y = top_header
    for uid, disp, dh, states, prev_cell, state_imgs, blocks, row_w, row_h in row_meta:
        top = y - 4
        bot = y + state_header + row_h + 12
        crop = sheet.crop((0, max(0, top - 6), W, min(H, bot + 4)))
        crop.save(HERE / f"_preview_row_{uid}.png")
        y += state_header + row_h + row_bottom_pad


if __name__ == "__main__":
    built, manifest = build_strips()
    validate(built)
    build_preview(built)
    print("done")
