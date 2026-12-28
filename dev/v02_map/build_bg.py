# -*- coding: utf-8 -*-
"""v0.2 地图背景生成：
  base = 备份中已去 15 圆盘 + 去维京长船的干净底图（bg_v3_clean.png）
  1) 去掉横穿屏幕的黄线带（y 1112..1125 整行，按每列上下纹理线性衔接）
  2) 贴入用户选定的「v4 立绘重启素材」一套（厚涂写实风）：
     左下：落地空降仓 pod + 空降/炮艇 dropship
     右侧荒地：坠毁空降仓 pod_crashed + 战旗残骸 banner + 炮艇 dropship
     落地物带柔和地面阴影
输出：assets/original/backgrounds/bg_level01_prospero_siege_v3.png（2560x1440）
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "assets" / "original" / "backgrounds" / "bg_level01_prospero_siege_v3.png"
CLEAN = Path(r"F:\vibe-coding-backup-20261228\assets\original\backgrounds\_work\inpaint\bg_v3_clean.png")
QA = HERE / "qa"
QA.mkdir(exist_ok=True)
W, H = 2560, 1440

# 黄线带行范围（实测：1112..1115 暗、1116..1119 金、1120..1123 暗、1124..1125 棕）
BAND_Y0, BAND_Y1 = 1112, 1125

# 用户选定的 v4 立绘重启素材（厚涂写实风）
PODS = [
    # (sprite, anchor, x, y, scale, shadow_w, shadow_h)
    ("dropship.png", "center", 108, 880, 0.30, 0, 0),
    ("pod.png", "bottom_center", 290, 1104, 0.455, 300, 46),
    ("pod_crashed.png", "bottom_center", 2015, 1108, 0.55, 255, 36),
    ("banner.png", "bottom_center", 2440, 1020, 0.55, 235, 32),
]


def remove_band(img: Image.Image) -> Image.Image:
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    top = a[BAND_Y0 - 3:BAND_Y0].mean(axis=0)
    bottom = a[BAND_Y1 + 1:BAND_Y1 + 4].mean(axis=0)
    n = BAND_Y1 - BAND_Y0 + 1
    for i, y in enumerate(range(BAND_Y0, BAND_Y1 + 1)):
        t = (i + 1) / (n + 1)
        a[y] = top * (1.0 - t) + bottom * t
    return Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8))


def add_shadow(canvas: Image.Image, x: float, y: float, sw: float, sh: float) -> None:
    if sw <= 0:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([x - sw / 2, y - sh / 2, x + sw / 2, y + sh / 2], fill=(0, 0, 0, 110))
    layer = layer.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(layer)


def place(canvas: Image.Image, name: str, anchor: str, x: float, y: float, scale: float, sw: float = 0, sh: float = 0) -> None:
    sp = Image.open(HERE / "sprites" / name).convert("RGBA")
    w = max(1, int(round(sp.width * scale)))
    h = max(1, int(round(sp.height * scale)))
    sp = sp.resize((w, h), Image.Resampling.LANCZOS)
    if anchor == "bottom_center":
        left, top = int(round(x - w / 2.0)), int(round(y - h))
        add_shadow(canvas, x, y - sh * 0.22, sw, sh)
    elif anchor == "center":
        left, top = int(round(x - w / 2.0)), int(round(y - h / 2.0))
    else:
        raise ValueError(anchor)
    assert left >= 0 and top >= 0 and left + w <= W and top + h <= H, (name, left, top, w, h)
    canvas.alpha_composite(sp, (left, top))


def main() -> None:
    if OUT.exists():
        raw_dir = ROOT / "assets" / "original" / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        bk = raw_dir / "bg_level01_prospero_siege_v3_v1orig.png"
        if not bk.exists():
            shutil.copy2(OUT, bk)
    base = Image.open(CLEAN).convert("RGB")
    assert base.size == (W, H)
    img = remove_band(base).convert("RGBA")
    if os.environ.get("V02_PLACE", "1") == "1":
        for item in PODS:
            place(img, *item)
    img = img.convert("RGB")
    img.save(OUT)
    print("written", OUT, img.size)

    img.resize((1280, 720), Image.Resampling.LANCZOS).save(QA / "v02_full.png")
    img.crop((0, 620, 800, 1180)).save(QA / "v02_left_1x.png")
    img.crop((1760, 560, 2560, 1180)).save(QA / "v02_right_1x.png")


if __name__ == "__main__":
    main()
