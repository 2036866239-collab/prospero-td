# 普罗斯佩罗之焚 · 战锤 40K 同人 2D 塔防

基于 **Godot 4.8**（GDScript）的《王国保卫战》式 2D 塔防同人游戏：荷鲁斯叛乱 · 普罗斯佩罗之焚。
玩家扮演违令守城的千子军团，用防御塔与金字塔圣所顶住太空野狼军团的 8 波进攻，撑到「原体之怒」降临。

> 非官方同人作品（Unofficial fan-made content, not affiliated with Games Workshop）。
> Warhammer 40,000 及相关设定为 Games Workshop 的知识产权；本项目仅供学习交流、不商用。

## 玩法速览

- **5 种可建塔**（各有两档以上升级，建筑外观随等级变化）：
  - 红字炮台（物理单体追踪弹，塔顶千子枪手开火）
  - 巫师尖塔（能量范围溅射，塔顶千子巫师施法）
  - 奥术方尖碑（周期灵能新星，全屏内清群）
  - 霜晶塔（寒霜脉冲：群体减速 + 少额能量伤害）
  - 烈火灵炬塔（灼烧脉冲：范围挂持续伤害）
  - **千子兵营**（固定 3 名千子战士驻守路旁，近战拦截；阵亡 5 秒后复活；狼骑与 Boss 不可阻挡）
- **固定特殊塔「金字塔圣所」**：每 10 秒充能一次，点任意敌人放 350 能量光柱；5 秒未选自动轰击最靠前的敌人。
- **8 波敌人**：血爪（群狼本能）、灰猎手（远程对射减攻速）、雷霆狼骑（不可阻挡快攻）、狼卫终结者（高护甲）、符文祭司（反灵能光环）、风暴渡鸦（飞行）、Boss 黎曼·鲁斯（冰封塔/半血召唤/冰霜光环）。
- **原体之怒**：觉醒条（时间/清波/漏怪累计）在第 8 波清空后拉满，触发双镜头高潮演出并结算。
- 操作：左键点金色塔位建塔，点塔查看升级/出售与下一级预览；右键/Esc 取消选中；兵营被冰封时连点塔身 5 次可提前解冻。

## 运行方式

用 Godot 4.8 打开本目录（`project.godot`），或命令行：

```bash
# 直接运行主场景（主菜单 → 序章漫画 → 游戏）
godot --path .

# 无头自测整局（自动建塔/升级/开波，8 波 + 原体之怒 + 自动重载跑第二局）
godot --headless --path . --fixed-fps 60 --quit-after 140000 res://scenes/game.tscn -- --autotest
# 预期：RESULT=VICTORY … ALL_PASS rounds=2

# 开发用：--cutscene 直达高潮演出并截图；--shots 自动截图到 dev_shots/；--uitest 检查塔位遮挡
```

## 目录结构

```
project.godot            工程配置（逻辑分辨率 2560×1440，GL Compatibility）
scenes/                  main（主菜单）· prologue（序章漫画）· game（对局）
src/
  core/                  event_bus（信号总线）· audio_manager · combat（伤害公式）
  data/                  tower_data / tower_level / enemy_data / wave_* / level_data
  content/               level_loader（运行时读 JSON 建关卡）· catalog（5 种塔定义）
  gameplay/              game_session（组合根）· economy · awakening · wave_director · build_system
                         tower · tower_slot · enemy · russ_enemy · sanctuary · barracks_* · projectiles/ · towers/ · fx/
  ui/                    hud · ui_style · main_menu · prologue
assets/
  original/backgrounds/  像素风地图 v3（2560×1440）、主菜单主视觉、胜利插画
  original/comic/        序章 5 格高清厚涂漫画
  original/sprites/      单帧立绘；original/anim/ 敌人与千子单位序列帧动画 + 马格努斯三态/演出主视觉
  original/buildings/    塔楼建筑（_lv1 / _max）与圣所
  original/level01_design.json · level01_map_meta_v3.json · manifest.json  数据与清单
  audio/                 BGM、过场曲、各塔开火与战斗音效
  ui/                    九宫格面板/按钮/进度条贴图
  cc0/                   CC0 免费素材备用（未直接用于第一关）
dev/                     程序化生成脚本（音效合成、UI 九宫格等）
docs/                    ARCHITECTURE.md（架构说明）· HANDOFF_*.md（迭代交接与规格）
```

更详细的设计与实现说明见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)。

## 素材与致谢

- 游戏内像素风角色/建筑/地图、序章与演出插画等为项目原创（部分由即梦 AI 生成后处理），仅作同人交流使用。
- `assets/cc0/` 内含 Kenney 等 CC0 素材（见各目录 License），备用未直接引用。
- 引擎：[Godot Engine](https://godotengine.org)（MIT）。
