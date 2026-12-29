# -*- coding: utf-8 -*-
"""像素风 UI 九宫格贴图（1280×720 逻辑画布，游戏内 ×2 显示，1 逻辑像素 = 2×2 物理像素）。
替代旧版带渐变/圆角/柔边的 gen_ui.py 贴图，观感统一为硬边像素：石板底 + 金属饰边 + 粗黑描边。
产出（assets/ui/）：
  panel_metal.png  48×48   面板九宫格（边距 10）：黑描边 + 金边（上左亮/下右暗）+ 暗缝 + 石板芯 + 四角铆钉
  btn_metal.png / _hover.png / _pressed.png  48×48 按钮九宫格（边距 10）
  bar_bg.png / bar_fill.png  24×12 进度条（边距 4）
运行： python dev/gen_ui_pixel.py
"""
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
os.makedirs(OUT, exist_ok=True)

OUTLINE = (10, 11, 16)
INNER_GAP = (12, 14, 22)
SLATE_D = (22, 26, 38)
SLATE_M = (32, 38, 54)
SLATE_L = (56, 66, 90)
SLATE_LL = (86, 98, 122)
GOLD = (242, 193, 78)
GOLD_HI = (255, 233, 160)
GOLD_LO = (169, 120, 42)
GOLD_DK = (92, 63, 20)
GOLD_DD = (58, 38, 14)


def px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (c[0], c[1], c[2], 255))


def rect(img, x, y, w, h, c):
    if w <= 0 or h <= 0:
        return
    ImageDraw.Draw(img).rectangle([x, y, x + w - 1, y + h - 1], fill=(c[0], c[1], c[2], 255))


def shade(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c[:3])


def panel():
    w = h = 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # 1) 黑描边
    rect(img, 0, 0, w, h, OUTLINE)
    # 2) 金属饰边（上左亮 / 下右暗）
    rect(img, 1, 1, w - 2, h - 2, GOLD)
    rect(img, 1, 1, w - 2, 1, GOLD_HI)
    rect(img, 1, 1, 1, h - 2, GOLD_HI)
    rect(img, 1, h - 2, w - 2, 1, GOLD_LO)
    rect(img, w - 2, 1, 1, h - 2, GOLD_LO)
    # 3) 暗缝
    rect(img, 2, 2, w - 4, h - 4, INNER_GAP)
    # 4) 石板芯 + 内倒角
    rect(img, 3, 3, w - 6, h - 6, SLATE_D)
    rect(img, 3, 3, w - 6, 1, SLATE_M)
    rect(img, 3, 3, 1, h - 6, SLATE_M)
    rect(img, 3, h - 4, w - 6, 1, (14, 17, 26))
    rect(img, w - 4, 3, 1, h - 6, (14, 17, 26))
    # 5) 四角铆钉（2×2，落在 10×10 角区里，拉伸时不被拉扯）
    for rx, ry in ((2, 2), (w - 4, 2), (2, h - 4), (w - 4, h - 4)):
        px(img, rx, ry, GOLD_HI)
        px(img, rx + 1, ry, GOLD)
        px(img, rx, ry + 1, GOLD)
        px(img, rx + 1, ry + 1, GOLD_DK)
    img.save(os.path.join(OUT, "panel_metal.png"))


def button(name, face, hi, lo, lip, pressed=False):
    w = h = 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rect(img, 0, 0, w, h, OUTLINE)
    if pressed:
        # 下沉 1px：上左暗、下右亮（陷入感）
        rect(img, 1, 2, w - 2, h - 3, face)
        rect(img, 1, 2, w - 2, 1, lip)
        rect(img, 1, 2, 1, h - 3, lip)
        rect(img, 1, h - 2, w - 2, 1, lo)
        rect(img, w - 2, 2, 1, h - 3, lo)
        rect(img, 1, h - 1, w - 2, 1, shade(lip, 0.7))
    else:
        rect(img, 1, 1, w - 2, h - 4, face)      # 面
        rect(img, 1, 1, w - 2, 1, hi)             # 上亮
        rect(img, 1, 1, 1, h - 4, hi)             # 左亮
        rect(img, 1, h - 4, w - 2, 1, lo)         # 下暗
        rect(img, w - 2, 1, 1, h - 4, lo)         # 右暗
        rect(img, 1, h - 3, w - 2, 2, lip)        # 2px 3D 底沿
        rect(img, 1, h - 1, w - 2, 1, shade(lip, 0.7))
    img.save(os.path.join(OUT, name))


def bars():
    w, h = 24, 12
    bg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rect(bg, 0, 0, w, h, OUTLINE)
    rect(bg, 1, 1, w - 2, h - 2, (34, 22, 13))
    rect(bg, 1, 1, w - 2, 1, (120, 84, 36))
    rect(bg, 1, h - 2, w - 2, 1, (18, 11, 7))
    bg.save(os.path.join(OUT, "bar_bg.png"))

    fill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rect(fill, 0, 0, w, h, GOLD_HI)
    rect(fill, 0, 2, w, h - 4, GOLD)
    rect(fill, 0, h - 2, w, 2, GOLD_LO)
    fill.save(os.path.join(OUT, "bar_fill.png"))


def main():
    panel()
    # 中性基色偏暖棕（ui_style 的 primary / danger / disabled tint 继续生效）
    button("btn_metal.png", (104, 76, 40), (198, 160, 88), (58, 40, 20), (40, 26, 14))
    button("btn_metal_hover.png", (132, 98, 52), (255, 214, 120), (74, 50, 24), (48, 30, 15))
    button("btn_metal_pressed.png", (70, 50, 26), (150, 110, 56), (150, 110, 56), (34, 22, 12), pressed=True)
    bars()
    print("pixel UI 贴图已生成：", sorted(f for f in os.listdir(OUT) if f.endswith(".png")))


if __name__ == "__main__":
    main()
