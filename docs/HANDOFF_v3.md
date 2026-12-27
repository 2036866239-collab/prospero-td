# 第一关 v3 整改规格（2026-12-26，用户拍板：全选效果最好方案）

依据用户对 v2 的批评：人物/动作像静态图片、塔是人站台座、圣所/高潮演出穿帮、北支路无塔位、
地图太小、进度太快、敌人太脆、选择太少。本文件是**唯一规格**，多智能体按此并行产出，开发侧按此接代码。

## 0. 总方向

- **美术**：像素 / 低清 2D 美式卡通（《王国保卫战》式粗黑描边、Q 版比例、高饱和、块面干净）。
  做法：小画布设计（角色 96–128px 网格级，建筑 128–160px 级）→ 导出时可整数倍 nearest 放大。
  配色沿用：千子守方 = 金红 + 青色灵能；太空野狼 = 冰蓝 + 灰狼皮 + 银白。
  透明底 RGBA，无白边/洋红残边；**朝向默认向右**（左行由代码 flip）。
- **坐标**：逻辑分辨率升级为 **2560×1440**（全屏展示，16:9，窗口默认 1344×768）。
  所有 `display_height` / 坐标 / 像素尺寸均以 2560×1440 逻辑像素为准。
  单位相对地图要显小：普通敌人显示高度约 90–120，Boss 约 200；塔楼约 220；圣所约 260。
- **动作**：每个敌人有独立的状态序列帧（待机/移动/攻击/死亡），**必须是真的肢体动作帧**
  （腿摆、臂摆、身体起伏、武器挥动/枪口后坐、死亡倒地等），禁止用整图平移/缩放/旋转冒充。
- **不改共享文件**：各智能体只写自己负责的目录；**不要改** `manifest.json`、`level01_design.json`、
  `src/`、`scenes/`、`project.godot`。各自的清单写在各自目录里。

## 1. 地图背景 + meta v3（负责：地图智能体）

交付：
- `assets/original/backgrounds/bg_level01_prospero_siege_v3.png` —— **2560×1440**，像素/低清美式卡通俯视战场。
  主题沿用：右上金红千子城市 Tizca（金字塔、城门、大火），左下雪原海岸 + 维京长船/空降舱，中间土路通城门。
  要求：
  - 左下主路入口（main lane），左上另有一条北侧支路（north lane），第 5 波才开启，两条路在地图中部汇流后共用去城门的路。
  - 地图明显更大更开阔：路线拉长、两条路拉开距离、中间留出可建塔的空地。
  - 塔位：背景上画出 **12–14 个**金色圆台（常规塔位），分布覆盖主路两侧、北支路两侧与共享路段；
    路线旁空地要留够，圆台半径约 55–60 逻辑像素。
  - 圣所位：中上方画一个较大的金色圆台（约 (1300, 400) 附近，半径 ~120）。
  - 右上大金字塔顶留一块空平台，供"马格努斯叠层"落位（meta 里给出锚点）。
  - **底部 320px 是 HUD 带**：塔位/圣所/关键圆台一律放在 y ≤ 1120 的区域（路线可以从左下角进入）。
  - 像素感：建议先在 1280×720 画好再最近邻放大 2 倍，或直接用块面平涂+粗描边。
- `assets/original/level01_map_meta_v3.json`：
  ```json
  {
    "level": "...", "background": "backgrounds/bg_level01_prospero_siege_v3.png", "size": [2560, 1440],
    "goal_gate": [x, y],
    "lanes": {
      "main":  { "name": "...", "entry": [x, y], "unlock_wave": 1, "waypoints": [[x,y], ...] },
      "north": { "name": "...", "entry": [x, y], "unlock_wave": 5, "merge_at": [x, y], "waypoints": [[x,y], ...] }
    },
    "tower_spots": [ { "id": 1, "pos": [x, y], "note": "覆盖 main/north/共享" }, ... 12~14 个 ],
    "special_slots": [ { "id": "sanctuary", "name": "金字塔圣所", "pos": [x, y], "radius": 120, "fixed": true, "sellable": false, "destroyable": false } ],
    "magnus_anchor": [x, y]
  }
  ```
  约束：北支路旁至少 4 个塔位；任意两个塔位间距 ≥ 170 逻辑像素；塔位离任意 lane 折线 ≥ 70 逻辑像素（别压路面）；
  圣所离路面也要有距离。
- 自检：用 Python 把 lane 折线、塔位圆、圣所圆、magnus_anchor 叠加到背景上存一张
  `assets/original/backgrounds/_v3_overlay_check.png` 人工核对；汇报里给出塔位数量/各 lane 覆盖。

## 2. 塔楼建筑（负责：建筑智能体）

交付到 `assets/original/buildings/`：
- 5 种可建塔，每种 2 个等级外观（`_lv1.png` 初始、`_max.png` 升满），加固定圣所 1 张：
  | 文件前缀 | 塔 | 外形要点（独立建筑，不要画人物站台座） |
  |---|---|---|
  | `tower_rubric_marine_` | 红字炮台（物理单体） | 黑石+青铜炮台堡垒，顶部双联爆弹炮口，红金配色青符文 |
  | `tower_sorcerer_` | 千子巫师尖塔（能量溅射） | 细高红金尖塔，顶端施法台悬浮青色灵能球，可带小旗/符环 |
  | `tower_pyramid_nexus_` | 奥术方尖碑（能量新星） | 金色方尖碑/小金字塔，顶部悬浮旋转水晶 |
  | `tower_frost_spire_` | 霜晶塔（减速） | 青白冰晶簇与冰环塔，悬浮冰棱（青白蓝，与野狼冰蓝区分） |
  | `tower_flame_brazier_` | 烈火灵炬塔（灼烧） | 金红火盆/灵能火炬塔，顶部青金火焰 |
  | `tower_sanctuary.png` | 金字塔圣所（固定） | 更大的金色阶梯金字塔+大悬浮水晶，比普通塔更雄伟 |
- 规格：`tower_*` 画布 **256×320**（圣所 **320×320**），透明底，建筑底部贴画布底边、水平居中（bottom_center 锚点）；
  `_max` 版要比 `_lv1` 更华丽（金边/尖刺/更大水晶/发光符文/旗），一眼能看出升级了。
  顶部要有明显的"发射/水晶/炮口"位置（开发侧按顶部偏上放枪口焰与光柱）。
- `assets/original/buildings/_buildings_manifest.json`：每个文件一条 {path, size[pixel], suggested_display_height(逻辑px，2560×1440 下，普通塔约 220、圣所约 260)}。
- 自检：`assets/original/buildings/_preview_buildings.png` 深灰底拼图；Pillow 校验 RGBA、四角透明、无杂边。

## 3. 敌人部门序列帧动画（负责：角色动画智能体 —— 本轮最关键）

交付到 `assets/original/anim/`，6 个单位：
`blood_claw`（血爪）、`grey_hunter`（灰猎手，持枪远程）、`thunderwolf`（雷霆狼骑：人骑巨狼）、
`terminator`（狼卫终结者：重甲持锤盾）、`rune_priest`（符文祭司：法杖披风）、`leman_russ`（黎曼·鲁斯 Boss）。
每个单位 4 条横向帧带（从左到右排列，透明底，像素/低清美式卡通，角色朝右，脚踩每格底部中心）：
- `anim/<id>_idle.png`（2–4 帧，站定呼吸/小幅晃动，循环）
- `anim/<id>_walk.png`（6 帧，完整行走循环：双腿交替迈步、手臂/肩甲/武器随动、身体上下起伏，首尾可衔接循环）
- `anim/<id>_attack.png`（4 帧：攻击动作，灰猎手=举枪射击后坐、Boss=咆哮/挥击、其余=挥砍/冲锋姿态）
- `anim/<id>_death.png`（5 帧：受击→倒地/消散，最后一帧可贴地）
格尺寸（manifest 为准）：普通 4 人 `128×128`；thunderwolf 与 terminator `160×160`；leman_russ `224×224`。
- 方法自由（程序化像素木偶逐帧绘制 / 图像生成后修整 / 混合都行），**硬指标**：
  帧与帧之间角色设计、配色、体型完全一致；动作是真实肢体变化而非整图位移；轮廓粗黑描边、块面干净。
  请渲染预览图 `anim/_preview_enemies.png`（深灰底，每行一个单位 × 4 状态）并用 Read 自查，至少迭代到动作可读、不穿帮。
- `anim/_anim_manifest.json`：
  ```json
  { "units": { "<id>": { "cell": [w,h], "display_height": 100, "frames": {"idle":2,"walk":6,"attack":4,"death":5},
      "fps": {"idle":5,"walk":10,"attack":10,"death":10}, "counts": {...同 frames} } } }
  ```
  `display_height`：普通 90–115；thunderwolf/terminator 约 110–130；leman_russ 约 200。
- 尺寸参考（逻辑 px @2560×1440，可微调，写进 manifest）：血爪 ~95、灰猎手 ~100、狼骑 ~115、终结者 ~120、符文祭司 ~110、鲁斯 ~200。

## 4. 马格努斯觉醒演出素材（负责：演出美术智能体）

交付到 `assets/original/anim/`（**不要动**其他 anim 文件）：
- `magnus_throne.png`（512×512，bottom_center 贴底：马格努斯坐在**金色王座/塔台**上，王座要有独立轮廓与底座，不能和城市融成一片）
- `magnus_stand.png`（512×512：起身，眼睛与法杖发亮）
- `magnus_rage.png`（512×512：暴怒，双臂张开、灵能火焰/闪电环绕、气场饱满）
- `magnus_blast.png`（1280×720 可选但强烈建议：像素风自中心向外爆发的灵能冲击波，透明底，便于加色混合）
- `anim/_magnus_manifest.json`：{ "throne": {"display_height": 300}, "stand": {"display_height": 340}, "rage": {"display_height": 400} }（逻辑 px）
- `anim/_preview_magnus.png` 预览拼图。风格同上（像素/低清美式卡通，千子红金+青灵能），三张要同一角色同一视角连贯。
