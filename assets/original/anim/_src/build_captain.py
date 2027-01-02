"""Build the redesigned Thousand Sons Captain / Praetor hero strips.

Outputs ts_captain_{idle,walk,attack,hurt,cast,death}.png (160x160 cell) and
updates the ts_captain entry in assets/original/anim/_ts_manifest.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import rig_ts_captain as cap

HERE = Path(__file__).resolve().parent
ANIM_DIR = HERE.parent

STATES = {
    "idle": (8, 6),
    "walk": (12, 9),
    "idle_ranged": (8, 6),
    "walk_ranged": (12, 9),
    "attack": (8, 10),
    "hurt": (4, 15),
    "cast": (8, 10),
    "death": (9, 10),
}
DISPLAY_HEIGHT = 150


def main() -> None:
    files = {}
    counts = {}
    fps = {}
    for state, (n, f) in STATES.items():
        poses = getattr(cap, state + "_poses")()
        assert len(poses) == n, (state, len(poses), n)
        strip = cap.render(poses)
        assert strip.size == (160 * n, 160), (state, strip.size)
        path = ANIM_DIR / f"ts_captain_{state}.png"
        strip.save(path, optimize=True)
        files[state] = path.name
        counts[state] = n
        fps[state] = f
        print("built", path.name, strip.size)

    mpath = ANIM_DIR / "_ts_manifest.json"
    man = json.loads(mpath.read_text(encoding="utf-8"))
    man["units"]["ts_captain"] = {
        "cell": [160, 160],
        "display_height": DISPLAY_HEIGHT,
        "frames": counts,
        "fps": fps,
        "anchor": "bottom_center",
        "facing": "right",
        "files": files,
    }
    mpath.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("manifest ts_captain updated")


if __name__ == "__main__":
    main()
