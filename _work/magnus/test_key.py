"""Quick key test: key the three raw gens and dump them on dark gray at 1024 to eyeball key quality."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
from common import chroma_key

RAW = {
    "throne": r"F:\vibe-coding\vibe_images\magnus_throne_raw_1798291358268_7b438e42.png",
    "stand": r"F:\vibe-coding\vibe_images\magnus_stand_raw_1798291404044_c3679c68.png",
    "rage": r"F:\vibe-coding\vibe_images\magnus_rage_raw_1798291438518_271ad3c2.png",
}
OUT = os.path.join(os.path.dirname(__file__), "keycheck")
os.makedirs(OUT, exist_ok=True)

for name, path in RAW.items():
    im = Image.open(path).convert("RGB")
    print(name, im.size)
    rgba = chroma_key(im)
    a = rgba[..., 3]
    print("  alpha stats: transparent %.1f%%, partial %.1f%%, opaque %.1f%%" % (
        100 * (a == 0).mean(), 100 * ((a > 0) & (a < 255)).mean(), 100 * (a == 255).mean()))
    # corner sample
    print("  corners:", [tuple(int(v) for v in rgba[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1))])
    img = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    bg = Image.new("RGBA", im.size, (45, 45, 52, 255))
    comp = Image.alpha_composite(bg, img).convert("RGB")
    comp.save(os.path.join(OUT, f"{name}_keyed.png"))
    img.save(os.path.join(OUT, f"{name}_rgba.png"))
