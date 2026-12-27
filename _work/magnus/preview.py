"""Compose the dark-gray preview sheet for the Magnus awakening sprites."""
import os
from PIL import Image, ImageDraw, ImageFont

BG = (45, 45, 52, 255)


def _font(size):
    for p in (r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\arial.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def make_preview(state_paths, out_path, blast_path=None, labels=("magnus_throne", "magnus_stand", "magnus_rage")):
    pad = 16
    cell = 512
    top_h = 34
    cols = 3
    row1_h = top_h + cell
    blast_w, blast_h = 640, 360
    row2_h = 0
    if blast_path and os.path.exists(blast_path):
        row2_h = top_h + blast_h
    W = pad + cols * (cell + pad)
    H = pad + row1_h + (pad + row2_h if row2_h else 0) + pad
    sheet = Image.new("RGBA", (W, H), BG)
    dr = ImageDraw.Draw(sheet)
    f = _font(20)
    # subtle cell frames so the transparent bounds are visible
    for i, p in enumerate(state_paths):
        x = pad + i * (cell + pad)
        y = pad + top_h
        dr.rectangle([x - 1, y - 1, x + cell, y + cell], outline=(70, 70, 80, 255))
        # guide: bottom-center anchor tick
        dr.line([x + cell // 2 - 10, y + cell, x + cell // 2 + 10, y + cell], fill=(255, 90, 90, 255), width=2)
        im = Image.open(p).convert("RGBA").resize((cell, cell), Image.Resampling.NEAREST)
        sheet.alpha_composite(im, (x, y))
        dr.text((x + 4, pad + 4), f"{labels[i]}  512x512", fill=(225, 225, 230, 255), font=f)
    if row2_h:
        y = pad + row1_h + pad + top_h
        x = (W - blast_w) // 2
        dr.rectangle([x - 1, y - 1, x + blast_w, y + blast_h], outline=(70, 70, 80, 255))
        b = Image.open(blast_path).convert("RGBA").resize((blast_w, blast_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(b, (x, y))
        dr.text((x + 4, y - top_h + 4), "magnus_blast  1280x720 (shown 640x360, 2x pixel grid, on gray)", fill=(225, 225, 230, 255), font=f)
    sheet.convert("RGB").save(out_path)
    return out_path
