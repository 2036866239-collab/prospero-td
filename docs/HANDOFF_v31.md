# 第一关 v3.1 整改规格（2026-12-26 第二轮用户反馈）

用户对 v3 的反馈与拍板：
1. 画风（像素/低清美式卡通）认可；但 BGM 太"糖"、炮塔音效难受 → 音频重做（开发侧自己改）。
2. **塔楼建筑画风违和到无法忍受**：要像人物那样（和 enemies 序列帧同一套像素画风），重新设计每座塔的外观；
   "其他部分防御塔上可以站一个千子法师/枪手，进行攻击"。
3. 新增防御塔 **兵营**：可生成 3 名千子战士与敌人战斗；千子战士同样要有独立动作（idle/walk/attack/death）。
4. **马格努斯形象不符合战锤常见设定**（画风 ok、站起动作 ok）：重设形象；高潮标题"原体觉醒"改为"原体之怒"。
5. 游戏 1 倍速下敌人行走与塔攻击仍太快 → 整体放慢（开发侧改数值）。

---

## A. 千子守方单位动画（负责：千子动画智能体）

参考并**直接复用** `assets/original/anim/_src/puppet.py` 与 `rig_blood_claw.py` 等脚本的像素木偶画法
（4x 超采样矢量分件 → 块平均到 art-pixel 网格 → 2x 最近邻放大导出），保证和现有敌人完全同一画风。
配色换成千子：红金动力甲 + 象牙白/羊皮纸内衬 + 青色灵能；粗黑描边（OUT #0b0e16 系）。
角色一律朝右，脚底中心对齐每格底边，透明底 RGBA。

交付到 `F:\vibe-coding\assets\original\anim\`（只写新文件 + `anim/_ts_manifest.json` + `anim/_preview_ts.png`，不要覆盖已有 enemies/magnus 文件）：
1. `ts_warrior_{idle,walk,attack,death}.png` —— 千子战士（兵营士兵）：红字战士风格：高尖红金头盔+青色眼缝、红金动力甲、
   弯刀（砍击）+ 可选星形盾/爆弹手枪；idle 4 帧、walk 6 帧、attack 4 帧（挥刀砍击带弧光）、death 5 帧。cell 128×128。
2. `ts_sorcerer_{idle,attack}.png` —— 站塔施法巫师（站塔上）：长袍/动力甲巫师长，头顶弯角，手持法杖或双手施法；
   idle 4 帧、attack 4 帧（举杖/双手前推放灵能火焰/光弹）。cell 128×128。
3. `ts_gunner_{idle,attack}.png` —— 站塔枪手（站塔上）：红字战士举爆弹枪；idle 4 帧、attack 4 帧（举枪瞄准→开火后坐+枪口焰）。cell 128×128。
4. `anim/_ts_manifest.json`：
   ```json
   { "units": {
       "ts_warrior": { "cell": [128,128], "display_height": 100, "frames": {"idle":4,"walk":6,"attack":4,"death":5}, "fps": {"idle":5,"walk":10,"attack":10,"death":10} },
       "ts_sorcerer": { "cell": [128,128], "display_height": 100, "frames": {"idle":4,"attack":4}, "fps": {"idle":5,"attack":10} },
       "ts_gunner": { "cell": [128,128], "display_height": 100, "frames": {"idle":4,"attack":4}, "fps": {"idle":5,"attack":10} }
   } }
   ```
5. `_preview_ts.png` 深灰底拼图，Read 自查并迭代（动作可读、脚底对齐、无杂边）。

## B. 塔楼建筑重绘 + 兵营建筑（负责：塔楼重绘本智能体）

**核心诉求**：现建筑是几何大色块、和角色画风割裂。要像角色那样有"手绘像素"的质感：
砖石砌块、明暗分层、高光/阴影像素、粗黑描边、金饰/符文细节、青灵能发光点缀——请先 Read：
- `assets/original/anim/_preview_enemies.png`（角色标杆画风）
- `assets/original/buildings/_preview_buildings.png`（当前被否掉的建筑）
- `assets/original/anim/_src/puppet.py`（可复用的 Canvas/poly/line/画法）

交付到 `F:\vibe-coding\assets\original\buildings\`（覆盖旧建筑图 + 新增兵营，同时更新 `_buildings_manifest.json` 与 `_preview_buildings.png`）：
| 文件 | 塔 | 设计（要像画出来的建筑，不要纯几何色块） |
|---|---|---|
| `tower_rubric_marine_lv1/_max` | 红字炮台（物理单体） | 黑石+红金堡垒/炮楼，顶部有垛口炮台与**可站枪手的平台**（约顶部中央，平台宽 60–80px），`_max` 加金翼旗/更大炮口 |
| `tower_sorcerer_lv1/_max` | 巫师尖塔（能量溅射） | 红金巫师塔楼，顶部**圆形法坛平台**（站 ts_sorcerer），四周符环/小尖塔，`_max` 平台更大更华丽 |
| `tower_pyramid_nexus_lv1/_max` | 奥术方尖碑（新星） | 金色方尖碑 + 悬浮水晶，无站人平台 |
| `tower_frost_spire_lv1/_max` | 霜晶塔（减速） | 青白冰晶塔（冰面高光、冰柱簇、环形符阵），无站人平台 |
| `tower_flame_brazier_lv1/_max` | 烈火灵炬塔（灼烧） | 金红灵能火盆/祭坛塔（青金火焰+火星），无站人平台 |
| `tower_barracks_lv1/_max` | **千子兵营（新增）** | 红金军营要塞：营门 + 双小塔 + 青色千子旗/荷鲁斯之眼徽记 + 暖色门窗，`_max` 加金顶/更大旗帜/拒马 |
| `tower_sanctuary.png` | 金字塔圣所 | 重绘：金色阶梯金字塔 + 大悬浮水晶（要更精致，同人物画风） |

规格：普通塔画布 **256×320**、圣所 **320×320**，透明底，底边贴画布底、水平居中（bottom_center 锚点）；
`tower_rubric_marine_*` 与 `tower_sorcerer_*` 须在 `_buildings_manifest.json` 里给出 `platform_px: [x,y]`（画布像素，塔顶小人站立点中心）；
所有条目保留 `path / size / suggested_display_height`（普通塔 220、圣所 260、兵营 220）与 `emit_anchor_px`（发射点：炮口/法坛/水晶顶部）。
`_preview_buildings.png` 重出深灰底拼图（7 座 × 两等级 + 圣所），Read 自查。

## C. 马格努斯形象重设（负责：马格努斯智能体）

现版被否原因：形象像"红胡子矮人王"，不符合战锤 40K 原体马格努斯常见形象。重设（画风仍是像素/低清美式卡通，用 `anim/_src/puppet.py` 或同水准画法，保持 512×512、bottom_center 锚点、三态连贯）：
- **常见设定要点**：深红/赤红皮肤（或红发红须但**高瘦威严、非矮壮**）、**独眼**（额心/头冠中央一只大眼或发光独眼）、头顶一对**巨大金色弯角头冠**、
  华丽红金动力甲 + 长披风、手持长法杖（顶端眼形/水晶）；身形比一般单位高大挺拔、有原体威压。
- `magnus_throne.png`：坐在金字王座/石台上（可单手扶杖、独眼凝视），独立王座轮廓清晰。
- `magnus_stand.png`：起身，法杖顿地，独眼与杖顶水晶炽亮，灵能光点上升。
- `magnus_rage.png`：「原体之怒」——力量全开：独眼炽白、红发/披风狂舞、灵能火焰与闪电环绕，可加**光焰双翼/巨大化**轮廓撑满画布，气势远比 stand 狂暴。
- `magnus_blast.png`（保留重出或沿用现版均可）、`_magnus_manifest.json`（三态 display_height）、`_preview_magnus.png` 重出。
- 只覆盖 `anim/magnus_throne.png / magnus_stand.png / magnus_rage.png`（及可选的 magnus_blast）与 `_magnus_manifest.json`、`_preview_magnus.png`，不动其他文件。
