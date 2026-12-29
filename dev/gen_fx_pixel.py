# -*- coding: utf-8 -*-
"""像素化战斗特效贴图（1 像素 = 1 美术像素，硬边 / 无抗锯齿 / 限色 6 色），供 Fx.burst 使用。
产出：
  assets/original/fx/explosion_arcane.png  64×64   像素爆裂星（枪口焰 / 命中 / 击杀 / 重击外圈）
  assets/original/fx/nova_ring.png         96×96   像素冲击环（方尖碑新星 / 重击冲击波）
对比样张：dev/v02_map/qa/fx_pixel_compare.png（旧 vs 新，3× 最近邻放大 + 深色底）
备份：旧贴图在 git 中（HEAD~），无需本地备份。
"""
import math
import os
import random

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FX_DIR = os.path.join(HERE, "..", "assets", "original", "fx")
QA_DIR = os.path.join(HERE, "v02_map", "qa")
os.makedirs(QA_DIR, exist_ok=True)

# 暖白色阶（被 modulate tint 乘色后用于各塔颜色；白 tint 时是白热→橙→暗红的爆炸）
C0 = (255, 255, 255, 255)
C1 = (255, 244, 208, 255)
C2 = (255, 214, 128, 255)
C3 = (250, 160, 72, 255)
C4 = (204, 92, 44, 255)
C5 = (128, 44, 28, 255)


def explosion(size=64):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx = cy = (size - 1) / 2.0
    rng = random.Random(20261229)
    spikes = 7
    phase = 0.35
    R = size * 0.46
    for y in range(size):
        for x in range(size):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            th = math.atan2(dy, dx)
            # 尖刺轮廓：主尖峰 + 二级锯齿
            s1 = abs(math.sin(th * spikes * 0.5 + phase))
            s2 = abs(math.sin(th * 3.0 + 1.1))
            edge = R * (0.38 + 0.50 * (s1 ** 2.2) + 0.12 * (s2 ** 3))
            k = r / max(edge, 1e-6)
            if k <= 1.0:
                if k < 0.30:
                    c = C0
                elif k < 0.50:
                    c = C1
                elif k < 0.70:
                    c = C2
                elif k < 0.86:
                    c = C3
                elif k < 0.95:
                    c = C4
                else:
                    c = C5
                px[x, y] = c
    # 外围迸溅火星（1-2 像素硬方块）
    for _ in range(26):
        ang = rng.uniform(0, math.tau)
        rr = rng.uniform(R * 0.95, R * 1.25)
        sx, sy = int(round(cx + math.cos(ang) * rr)), int(round(cy + math.sin(ang) * rr))
        if 0 <= sx < size and 0 <= sy < size and px[sx, sy][3] == 0:
            px[sx, sy] = C2 if rng.random() < 0.5 else C4
            if rng.random() < 0.4 and sx + 1 < size and px[sx + 1, sy][3] == 0:
                px[sx + 1, sy] = C4
    return img


def nova_ring(size=96):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx = cy = (size - 1) / 2.0
    R = size * 0.42
    ticks = 16
    for y in range(size):
        for x in range(size):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            th = math.atan2(dy, dx)
            # 外圈锯齿厚度
            thick = 2.2 + 1.6 * abs(math.sin(th * ticks * 0.5 + 0.4))
            d = r - R
            if -thick <= d <= thick * 0.55:
                if d < -thick * 0.55:
                    c = C4
                elif d < 0:
                    c = C3
                elif d < thick * 0.25:
                    c = C2
                else:
                    c = C1
                px[x, y] = c
    # 放射尖刺（沿刻度向外 5~7px 的菱形尖角）
    for i in range(ticks):
        ang = math.tau * i / ticks + 0.12
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        base = R + 2.0
        for k in range(7):
            half = max(0, 2 - k // 2)
            if k == 0:
                half = 2
            for w in range(-half, half + 1):
                sx = int(round(cx + ux * (base + k) + vx * w))
                sy = int(round(cy + uy * (base + k) + vy * w))
                if 0 <= sx < size and 0 <= sy < size:
                    px[sx, sy] = C1 if k < 2 else (C2 if k < 4 else C5)
    # 内圈虚线细环（2px 断弧）
    Rin = R * 0.66
    for i in range(96):
        a = math.tau * i / 96.0
        if (i // 8) % 2 == 0:
            sx = int(round(cx + math.cos(a) * Rin))
            sy = int(round(cy + math.sin(a) * Rin))
            if 0 <= sx < size and 0 <= sy < size and px[sx, sy][3] == 0:
                px[sx, sy] = C3
    return img


def checker(w, h, s=8):
    im = Image.new("RGBA", (w, h), (32, 30, 36, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range(0, w, s):
            if (x // s + y // s) % 2 == 0:
                d.rectangle([x, y, x + s - 1, y + s - 1], fill=(42, 40, 48, 255))
    return im


def main():
    exp_new = explosion()
    ring_new = nova_ring()
    exp_new.save(os.path.join(FX_DIR, "explosion_arcane.png"))
    ring_new.save(os.path.join(FX_DIR, "nova_ring.png"))

    # 对比样张：旧（git HEAD）+ 新，3× 放大
    import subprocess
    old_exp = subprocess.run(["git", "show", "HEAD:assets/original/fx/explosion_arcane.png"], cwd=HERE, capture_output=True).stdout
    from io import BytesIO
    old_exp_im = Image.open(BytesIO(old_exp)).convert("RGBA")
    old_ring_im = Image.open(os.path.join(QA_DIR, "old_nova_ring.png")).convert("RGBA") if os.path.exists(os.path.join(QA_DIR, "old_nova_ring.png")) else None

    Z = 3
    cw, ch = 96 * Z, 96 * Z
    sheet = checker(cw * 4, ch)

    def paste(im, idx):
        w, h = im.size
        bg = checker(cw, ch)
        big = im.resize((w * Z, h * Z), Image.Resampling.NEAREST) if w * Z <= cw else im.resize((cw, ch), Image.Resampling.NEAREST)
        bg.alpha_composite(big, ((cw - big.width) // 2, (ch - big.height) // 2))
        sheet.paste(bg, (idx * cw, 0))

    paste(old_exp_im.resize((64, 64), Image.Resampling.LANCZOS), 0)
    paste(exp_new, 1)
    if old_ring_im is not None:
        paste(old_ring_im.resize((96, 96), Image.Resampling.LANCZOS), 2)
    paste(ring_new, 3)
    d = ImageDraw.Draw(sheet)
    labels = ["OLD explosion", "NEW explosion (pixel)", "OLD nova_ring", "NEW nova_ring (pixel)"]
    for i, t in enumerate(labels):
        d.rectangle([i * cw, 0, i * cw + 200, 16], fill=(0, 0, 0))
        d.text((i * cw + 4, 2), t, fill=(255, 255, 255))
    sheet.save(os.path.join(QA_DIR, "fx_pixel_compare.png"))
    print("written", os.path.join(FX_DIR, "explosion_arcane.png"), exp_new.size)
    print("written", os.path.join(FX_DIR, "nova_ring.png"), ring_new.size)
    print("compare ->", os.path.join(QA_DIR, "fx_pixel_compare.png"))


if __name__ == "__main__":
    main()
