# -*- coding: utf-8 -*-
"""v0.6 背景重制（第 3 项）：AI 伪像素底 → 1280×720 网格 + ≤96 色 + 补像素细节。
流程（不覆盖游戏内背景，先出预览与对比样张）：
  1) 2560×1440 源图面积平均降到 1280×720 逻辑网格
  2) 轻微锐化恢复边缘
  3) 按 meta 路径重绘道路：石板缝 + 行错缝 + 轻微明暗带 + 路缘碎石/雪粒过渡
  4) 端头遮挡：北路入口 [462,418] → 岩洞洞口；城门终点 [1840,556] → 城门拱洞 + 石框
  5) 中位切分量化 ≤96 色（不抖动，无模糊过渡）
  6) ×2 最近邻导出 2560×1440
输出：dev/v02_map/qa/bg_remaster_*.png（写死在 QA，不动 assets）
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"F:\vibe-coding")
SRC = ROOT / "assets" / "original" / "backgrounds" / "bg_level01_prospero_siege_v3.png"
META = json.loads((ROOT / "assets" / "original" / "level01_map_meta_v3.json").read_text(encoding="utf-8"))
QA = ROOT / "dev" / "v02_map" / "qa"
LW, LH = 1280, 720          # 逻辑网格（1 逻辑像素 = 导出 2×2）
SCALE = 2
COLORS = 96
ROAD_W = 44                 # 道路逻辑宽度（原视觉 96px@2560 → 48 逻辑，留 2px 给边缘过渡）
RNG = random.Random(20261229)


def h2(x: int, y: int) -> float:
    """确定性哈希 0..1"""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def road_mask() -> np.ndarray:
    m = Image.new("L", (LW, LH), 0)
    d = ImageDraw.Draw(m)
    for lane in META["lanes"].values():
        pts = [(x / 2.0, y / 2.0) for x, y in lane["waypoints"]]
        d.line(pts, fill=255, width=ROAD_W, joint="curve")
        r = ROAD_W // 2
        for px, py in pts:   # 圆头（与原盘一致，端头稍后用洞口盖住）
            d.ellipse([px - r, py - r, px + r, py + r], fill=255)
    return np.asarray(m) > 127


def draw_caps(img: Image.Image) -> None:
    """端头遮挡：黑描边 + 洞口/拱门石框，画在 1280×720 逻辑网格上（硬边像素）。"""
    d = ImageDraw.Draw(img)

    # ---------- 北入口 [462,418] → 逻辑 (231,209)：岩洞洞口（路从洞里钻出）----------
    cx, cy = 229, 207
    W2, H2 = 46, 38
    # 洞内深色（两级暗），略不规则：主椭圆 + 左上暗压
    d.ellipse([cx - W2 // 2, cy - H2 // 2, cx + W2 // 2, cy + H2 // 2], fill=(28, 19, 16), outline=(10, 11, 16))
    d.ellipse([cx - W2 // 2 + 5, cy - H2 // 2 + 5, cx + W2 // 2 - 4, cy + H2 // 2 - 3], fill=(14, 10, 10))
    # 岩框（只在左/上/下三面砌石，右侧留口给路）：不规则岩块 + 顶部岩檐
    rx, ry = W2 // 2 + 4, H2 // 2 + 4
    for i in range(0, 360, 5):
        if i < 38 or i > 322:
            continue   # 右侧路口不砌石
        a = math.radians(i)
        px = cx + math.cos(a) * rx + (h2(i, 3) - 0.5) * 2.0
        py = cy + math.sin(a) * ry + (h2(i, 7) - 0.5) * 2.0
        s = 4 + int(h2(int(px), int(py)) * 4.0)
        top = py < cy - 2
        r = h2(int(px) + 11, int(py) + 5)
        if top:
            c = (150, 110, 82) if r > 0.35 else (182, 142, 106)
        else:
            c = (94, 64, 46) if r > 0.35 else (70, 46, 34)
        d.rectangle([px - s // 2, py - s // 2, px + s // 2, py + s // 2], fill=c, outline=(34, 22, 16))
    # 顶部岩檐（搭在洞顶的一排宽石块，压住洞口上沿）
    for k in range(-3, 4):
        bx = cx + k * 8 - 4
        by = cy - ry - 3 + abs(k) * 1
        c = (166, 126, 92) if k < 0 else (134, 96, 70)
        d.rectangle([bx, by, bx + 9, by + 6], fill=c, outline=(34, 22, 16))
        d.line([bx + 1, by + 1, bx + 8, by + 1], fill=(204, 162, 120))
    # 洞口底部碎石
    for k in range(6):
        bx = cx - 26 + k * 10 + RNG.randint(-2, 2)
        by = cy + H2 // 2 + RNG.randint(-2, 2)
        d.rectangle([bx, by, bx + 5, by + 4], fill=(96, 68, 48), outline=(40, 28, 22))

    # ---------- 城门终点 [1840,556] → 逻辑 (920,278)：城门拱洞（路塞进门里）----------
    gx, gy = 920, 274
    GW, GH = 40, 46
    x0, x1 = gx - GW // 2, gx + GW // 2
    y0, y1 = gy - GH // 2, gy + GH // 2
    # 门洞：上方半圆拱 + 下方矩形，深色内腔
    d.rectangle([x0, y0 + GW // 2 - 2, x1, y1], fill=(24, 16, 14))
    d.ellipse([x0, y0 - 2, x1, y0 + GW - 2], fill=(24, 16, 14))
    # 内腔渐变两阶（底部更黑）
    d.rectangle([x0 + 5, y1 - 12, x1 - 5, y1], fill=(12, 9, 9))
    # 石框：金褐砖石门套（外描边 + 亮面 + 暗面 + 砖缝）
    o = 4
    fx0, fy0, fx1, fy1 = x0 - o, y0 - o, x1 + o, y1
    # 外描边（左右柱 + 拱顶）
    d.rectangle([fx0 - 1, fy0 + GW // 2 - 2, fx0, fy1], fill=(10, 11, 16))
    d.rectangle([fx1, fy0 + GW // 2 - 2, fx1 + 1, fy1], fill=(10, 11, 16))
    d.arc([fx0 - 1, fy0 - 1, fx1 + 1, fy0 + GW + 1], 180, 360, fill=(10, 11, 16), width=2)
    # 门套石面
    d.rectangle([fx0, fy0 + GW // 2 - 2, fx0 + o - 1, fy1], fill=(176, 124, 46))
    d.rectangle([fx1 - o + 1, fy0 + GW // 2 - 2, fx1, fy1], fill=(126, 82, 30))
    d.arc([fx0, fy0, fx1, fy0 + GW], 180, 360, fill=(196, 144, 60), width=o)
    d.arc([fx0 + 1, fy0 + 1, fx1 - 1, fy0 + GW - 1], 180, 360, fill=(222, 170, 80), width=1)
    # 柱身砖缝（每 7px 一道暗线）
    for yy in range(fy0 + GW // 2, fy1, 7):
        d.line([fx0, yy, fx0 + o - 1, yy], fill=(118, 80, 30))
        d.line([fx1 - o + 1, yy, fx1, yy], fill=(92, 60, 24))
    # 门楣横梁
    d.rectangle([fx0 - 2, fy0 - o, fx1 + 2, fy0 - 1], fill=(206, 152, 64), outline=(10, 11, 16))
    d.line([fx0 - 1, fy0 - o + 1, fx1 + 1, fy0 - o + 1], fill=(255, 222, 130))
    # 门槛石阶（两阶横条，接路面）
    d.rectangle([x0 - 2, y1 - 2, x1 + 2, y1 + 3], fill=(150, 104, 44), outline=(32, 20, 12))
    d.line([x0 - 1, y1 - 1, x1 + 1, y1 - 1], fill=(214, 166, 82))


def main() -> None:
    src = Image.open(SRC).convert("RGB")
    assert src.size == (LW * SCALE, LH * SCALE), src.size
    # 1) 面积平均降到逻辑网格
    small = src.resize((LW, LH), Image.Resampling.BOX)
    # 2) 轻微锐化（恢复边缘，不去噪过度）
    small = small.filter(ImageFilter.UnsharpMask(radius=1.0, percent=70, threshold=3))
    # 3) 道路纹理（在 numpy 上做，确定性）
    arr = np.asarray(small).astype(np.float32)
    mask = road_mask()
    ys, xs = np.where(mask)
    lum = arr[ys, xs].mean(axis=1)
    seam = (((xs + (ys // 11 % 2) * 7) % 14) == 0) | ((ys % 11) == 0)
    # 亮金箭头（亮黄像素）不吃石板缝
    arrow = (arr[ys, xs, 0] > 215) & (arr[ys, xs, 1] > 170) & (arr[ys, xs, 2] < 140)
    seam &= ~arrow
    arr[ys[seam], xs[seam]] *= 0.87
    band = ((ys // 11) % 2) == 0
    band &= ~arrow
    arr[ys[band], xs[band]] *= 0.965
    # 路缘过渡：路外 1~3px 撒石子/雪粒（靠近冰面一侧偏亮，其余偏暗）
    from scipy import ndimage as ndi  # type: ignore
    dil = ndi.binary_dilation(mask, iterations=3)
    edge = dil & ~mask
    ey, ex = np.where(edge)
    for x, y in zip(ex.tolist(), ey.tolist()):
        r = max(abs(x - 0), 0)
        hh = h2(x, y)
        if hh < 0.34:
            base = arr[y, x]
            icy = base[2] > base[0] * 0.62  # 冰蓝底
            if icy:
                c = np.array([210, 224, 238], dtype=np.float32) if hh < 0.17 else np.array([150, 170, 190], dtype=np.float32)
            else:
                c = np.array([96, 68, 46], dtype=np.float32) if hh < 0.17 else np.array([132, 96, 66], dtype=np.float32)
            arr[y, x] = c
    img = Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), "RGB")
    # 4) 端头遮挡
    draw_caps(img)
    # 5) 量化 ≤96 色（不抖动）
    q = img.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    # 6) ×2 导出
    big = q.resize((LW * SCALE, LH * SCALE), Image.Resampling.NEAREST)
    QA.mkdir(parents=True, exist_ok=True)
    q.save(QA / "bg_remaster_1280.png")
    big.save(QA / "bg_remaster_2560.png")
    # 对比样张（同区域：原 2560 裁切 vs 重制 2560 裁切，各缩小展示）
    boxes = {
        "road_slots": (560, 760, 1560, 1100),
        "entry_north": (260, 280, 720, 580),
        "gate_end": (1620, 420, 2080, 700),
        "city": (1500, 100, 2300, 560),
        "left_pods": (0, 780, 560, 1160),
    }
    for name, box in boxes.items():
        a = src.crop(box)
        b = big.crop(box)
        w, h = a.size
        sheet = Image.new("RGB", (w, h * 2 + 8), (18, 18, 18))
        sheet.paste(a, (0, 0))
        sheet.paste(b, (0, h + 8))
        sheet.save(QA / f"bg_remaster_cmp_{name}.png")

    # 统计
    a2 = np.asarray(big).astype(int)
    b2 = a2.reshape(LH, 2, LW, 2, 3)
    blk = (b2 == b2[:, 0:1, :, 0:1]).all(axis=(1, 3, 4)).mean()
    cols = len(np.unique(a2.reshape(-1, 3), axis=0))
    print("remaster preview written; 2560 uniq colors =", cols, "2x2block =", round(float(blk), 3))


if __name__ == "__main__":
    main()
