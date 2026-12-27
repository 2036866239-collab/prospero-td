# -*- coding: utf-8 -*-
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from jm import run, data, PID

PROMPTS = {
 "A": "俯视视角像素风塔防关卡地图，复古低清2D美式卡通画风、粗黑描边、高饱和：画面正中央是一座宏伟的红金色千子金字塔城池（中央大金字塔+四座城门+城墙），从正东、正西、正南、正北四个方向各有一条土路穿过雪原/冻土通向城池的四个城门；四周地形有雪原、冰面、岩石与零星火光；正上方留出给UI的空间；底部留出一片开阔冻土空地；画面清晰锐利、不要任何文字字母水印",
 "B": "俯视视角像素风塔防关卡地图，复古低清2D美式卡通画风、粗黑描边、高饱和、块面干净：画面正中央是一座方正的城墙围起的红金色千子城池（八角形城墙、四座拱形城门分别位于正东正西正南正北四面的城墙正中，城内有高耸的金色阶梯金字塔和密集的红色尖塔，塔顶泛着青色灵能光芒）；四条土黄色泥土道路分别从画面左边缘、右边缘、上边缘、下边缘蜿蜒伸向四座城门，每条路都带S形弯道；城池四周是白雪冻原、蓝色冰面、岩石和几处燃烧的火光；画面清晰锐利、不要任何文字、字母、数字、水印",
 "C": "俯视视角的2D卡通像素游戏关卡地图，王国保卫战式手绘像素风、粗黑描边、高饱和、颜色块面干净：地图正中央一座宏伟的红金金字塔城市，四道镶金城墙各开一座城门朝向东南西北；从地图上、下、左、右四条边各有一条黄土大路蜿蜒通向对应城门（S形弯路）；城市周围是雪原、冻土、冰河、岩石堆、燃烧的火焰与废墟；画面锐利清晰、无文字无水印",
}

out = {}
for k in sys.argv[1:]:
    r = run(["node", "create", "image", "--project-id", PID, "--mode", "t2i", "--model", "seedream_5.0_lite",
             "--ratio", "16:9", "--resolution", "2K", "--count", "1", "--title", f"地图v5底图{k}", "--prompt", PROMPTS[k],
             "--non-interactive"])
    d = data(r)
    nid = d.get("nodeId") or d.get("node", {}).get("nodeId") or (d.get("node", {}) or {}).get("id")
    print(k, json.dumps(d, ensure_ascii=False)[:500])
    out[k] = nid
json.dump(out, open(os.path.join(os.path.dirname(__file__), "nodes.json"), "w"))
print("NODES", out)
