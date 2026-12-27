# -*- coding: utf-8 -*-
"""程序化生成 UI 九宫格贴图（PIL 绘制）到 assets/ui/。
- panel_metal.png   96x96  面板九宫格（边距 26）
- btn_metal.png / btn_metal_hover.png / btn_metal_pressed.png  48x48 按钮九宫格（边距 14）
- bar_bg.png / bar_fill.png  256x24 进度条（觉醒条）底/填充
- bar_charge_bg.png / bar_charge_fill.png  (小尺寸也可以用同两张)
运行： python dev/gen_ui.py
"""
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
os.makedirs(OUT, exist_ok=True)


def vgrad(w, h, top, bottom):
    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        k = y / max(h - 1, 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(4))
        for x in range(w):
            px[x, y] = c
    return img


def rrect_mask(w, h, radius):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return m


def panel_metal():
    w = h = 96
    img = vgrad(w, h, (46, 30, 18, 242), (26, 16, 10, 242))
    d = ImageDraw.Draw(img)
    # 外描边 + 金色边框（带高光）
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=12, outline=(16, 10, 6, 255), width=3)
    d.rounded_rectangle([3, 3, w - 4, h - 4], radius=10, outline=(206, 158, 74, 255), width=3)
    d.rounded_rectangle([4, 4, w - 5, h - 5], radius=9, outline=(120, 84, 36, 200), width=1)
    # 内侧暗凹线
    d.rounded_rectangle([9, 9, w - 10, h - 10], radius=8, outline=(14, 9, 5, 190), width=2)
    # 四角铆钉
    for cx, cy in [(14, 14), (w - 15, 14), (14, h - 15), (w - 15, h - 15)]:
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(168, 126, 58, 255), outline=(30, 18, 8, 255))
        d.ellipse([cx - 2, cy - 2, cx + 1, cy + 1], fill=(248, 214, 128, 255))
    # 顶部细高光
    d.line([(16, 7), (w - 16, 7)], fill=(255, 220, 140, 90), width=1)
    img.putalpha(Image.composite(img.getchannel("A"), Image.new("L", (w, h), 0), rrect_mask(w, h, 12)))
    img.save(os.path.join(OUT, "panel_metal.png"))


def btn(name, top, mid, bot, border):
    w = h = 48
    img = vgrad(w, h, top, bot)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=9, outline=(14, 9, 5, 255), width=2)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=8, outline=border, width=2)
    # 上半高光
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hl)
    dh.rounded_rectangle([5, 4, w - 6, h // 2 - 1], radius=5, fill=(255, 236, 190, 52))
    img.alpha_composite(hl)
    d.line([(8, 5), (w - 9, 5)], fill=(255, 230, 170, 110), width=1)
    mask = rrect_mask(w, h, 9)
    img.putalpha(Image.composite(img.getchannel("A"), Image.new("L", (w, h), 0), mask))
    img.save(os.path.join(OUT, name))


def bar():
    w, h = 256, 24
    bg = vgrad(w, h, (18, 11, 7, 255), (34, 22, 13, 255))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, outline=(12, 8, 5, 255), width=2)
    d.rounded_rectangle([2, 2, w - 3, h - 3], radius=6, outline=(120, 84, 36, 200), width=2)
    bg.putalpha(Image.composite(bg.getchannel("A"), Image.new("L", (w, h), 0), rrect_mask(w, h, 8)))
    bg.save(os.path.join(OUT, "bar_bg.png"))

    fill = vgrad(w, h, (255, 206, 96, 255), (196, 112, 32, 255))
    d2 = ImageDraw.Draw(fill)
    d2.line([(10, 6), (w - 10, 6)], fill=(255, 244, 200, 180), width=3)
    fill.putalpha(Image.composite(fill.getchannel("A"), Image.new("L", (w, h), 0), rrect_mask(w, h, 8)))
    fill.save(os.path.join(OUT, "bar_fill.png"))


def main():
    panel_metal()
    btn("btn_metal.png", (118, 82, 42, 255), (96, 64, 32, 255), (62, 40, 20, 255), (214, 166, 84, 255))
    btn("btn_metal_hover.png", (168, 122, 62, 255), (138, 96, 46, 255), (92, 60, 28, 255), (255, 220, 130, 255))
    btn("btn_metal_pressed.png", (72, 48, 24, 255), (58, 38, 20, 255), (38, 24, 12, 255), (168, 126, 58, 255))
    bar()
    print("UI 贴图已生成到 assets/ui/：", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
