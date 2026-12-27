"""Finalize deliverables into assets/original/anim/ (Magnus awakening set only)."""
import sys, os, json, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
import build_sprites as bs
import blast as bl
from preview import make_preview

ANIM = bs.OUT_ANIM
HERE = bs.HERE

paths = {}
for name in ("throne", "stand", "rage"):
    g = bs.build_state(name)
    np.save(os.path.join(HERE, "grid", f"{name}.npy"), g)
    up = bs.upscale(g)
    out = os.path.join(ANIM, f"magnus_{name}.png")
    up.save(out)
    paths[name] = out
    print("wrote", out, up.size, up.mode)

# blast
gb = bl.build_blast()
upb = Image.fromarray(gb, "RGBA").resize((bl.GW * bl.SCALE, bl.GH * bl.SCALE), Image.Resampling.NEAREST)
outb = os.path.join(ANIM, "magnus_blast.png")
upb.save(outb)
print("wrote", outb, upb.size, upb.mode)

# manifest
manifest = {"throne": {"display_height": 300}, "stand": {"display_height": 340}, "rage": {"display_height": 400}}
mp = os.path.join(ANIM, "_magnus_manifest.json")
with open(mp, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)
    f.write("\n")
print("wrote", mp, manifest)

# preview
pp = os.path.join(ANIM, "_preview_magnus.png")
make_preview([paths["throne"], paths["stand"], paths["rage"]], pp, blast_path=outb)
print("wrote", pp)
