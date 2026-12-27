# 普罗斯佩罗之焚 TD · 架构说明

荷鲁斯叛乱题材 2D 塔防（类似《王国保卫战》）。第一关 v2 已实现：双入口（主路 + 第 5 波开启的北侧空降）、6 个常规塔位 + 固定金字塔圣所、8 波、觉醒条与"原体觉醒"结局、序章 5 格漫画。

## 1. 技术栈

| 项 | 选择 | 说明 |
|---|---|---|
| 引擎 | Godot 4.8（GL Compatibility） | 工程根目录 = `F:\vibe-coding` |
| 语言 | GDScript 4（静态类型 + class_name） | 语法接近 Python |
| 逻辑分辨率 | 1792×1024，`canvas_items/keep` 拉伸 | 与背景图 1:1 |
| 数据 | `assets/original/level01_design.json` + `level01_map_meta_v2.json` + `manifest.json` | 运行时由 `LevelLoader` 解析（单一数据源；旧 v1 文件保留作回退） |
| 美术 | 手绘卡通 PNG；显示尺寸按 manifest `recommended_display_height_px` 缩放（不写死） | `assets/original/` |
| 音频 | `assets/audio/`（由 `dev/gen_audio.py` 合成占位：12 个 SFX + 40s 循环 BGM） | `AudioManager` 池化播放 |
| UI 贴图 | `assets/ui/` 九宫格（`dev/gen_ui.py` 生成：金属面板/按钮/进度条），缺失回退纯色 | `UiStyle` |
| 无头自测 | `--headless --fixed-fps 60 ... -- --autotest` | 8 波全程 + 觉醒结局 + 自动重载跑第二局 |

`tools/`、`assets/cc0/`、`assets/original/raw/`、`dev_shots/` 用 `.gdignore` 排除。

## 2. 目录

```
F:\vibe-coding\
├─ project.godot
├─ scenes\  main.tscn(主菜单) · prologue.tscn(序章漫画) · game.tscn(会话根)
├─ src\
│   ├─ core\      event_bus.gd(信号总线) · audio_manager.gd · combat.gd(伤害公式)
│   ├─ data\      tower_data/tower_level · enemy_data · wave_group/wave_data · level_data
│   ├─ content\   level_loader.gd(读 JSON 建关卡/敌人) · catalog.gd(3 种塔)
│   ├─ gameplay\  game_session.gd(组合根) · economy · awakening · wave_director · build_system
│   │             tower · tower_slot · enemy · russ_enemy(Boss 鲁斯) · sanctuary(金字塔圣所) · projectile
│   │             towers\ (Bolter/Plasma/Nexus) · projectiles\ (HomingBolt/SplashOrb)
│   │             fx\ (sprite_fx · beam_fx 光柱 · floating_text 飘字 · fx.burst 工厂)
│   └─ ui\        hud.gd · ui_style.gd · main_menu.gd · prologue.gd
├─ assets\  original\ ... · audio\ ... · ui\ ...
├─ dev\     gen_audio.py · gen_ui.py
└─ docs\ARCHITECTURE.md · HANDOFF_level01_v1.md
```

## 3. 通信与生命周期

- **EventBus（Autoload）**：状态信号（`gold_changed`/`gate_changed`/`enemy_died`/`wave_started(index,total,title)`/`lane_unlocked`/`awakening_changed`/`selection_changed`…）与玩家意图（`*_requested`）。连接 EventBus 必须用**成员方法**（节点释放自动断开），不要用捕获 self 的 lambda。
- **GameSession** 是唯一组合根，`process_mode = ALWAYS`（要在暂停中跑觉醒演出/震屏），玩法子节点显式 `PAUSABLE`（`world_root`、`awakening`、`wave_director`）；HUD 为 `ALWAYS`。
- **暂停**：`get_tree().paused`。暂停时：BuildSystem 所有意图入口、`next_wave_requested`、输入拾取全部直接 return；HUD 同步置灰按钮。
- **坐标**：所有图层容器在世界原点、无镜头；`Enemy.active` 静态数组维护存活敌人列表（避免每帧新建 group 数组）。
- **y 排序**：`enemies_root.y_sort_enabled = true`，敌人 z_index 不单独设置。

## 4. 核心规则

- 伤害（`combat.gd`）：物理 = max(伤害−护甲, min)，能量 = max(伤害×(1−能量抗性), min)，真实 = 原样；DoT 传 `min_damage=0`。
- **塔**（`Catalog.towers()`）：红字战士（物理单体追踪弹）/ 千子巫师（能量溅射，is_psychic）/ 金字塔奥术塔（能量新星，is_psychic）。每级 `TowerLevel`：cost/damage/attack_rate/attack_range/damage_type/splash_radius/can_hit_air/projectile_speed。`TowerData` 另有 `is_psychic / muzzle_offset / muzzle_fx_size`。
  - 攻速修正：`Tower.current_attack_rate()` = 基础 × 灰猎手对射击减益（`apply_rate_debuff`）× 敌人光环（`EnemyData.aura_radius/aura_rate_mult/aura_psychic_only`：符文祭司 180px 灵能塔 −30%；鲁斯 220px 全体 −25%）。
  - 冰封：`freeze(3s)` 停止开火，连点塔身 5 次（`thaw_click()`）提前解冻。
  - 开火反馈：枪口焰（出弹点 `muzzle_position()`）+ 0.09s 后坐；脚影；出售返还 70%。
- **敌人**（`LevelLoader.enemies()` 读 design.json 数值 + manifest 高度 ×0.92）：
  - 血爪：群狼本能（同屏 ≥8 血爪移速 +15%）
  - 灰猎手：进入最近塔 140px 停下对射（使该塔 3s 攻速 −25%）再继续前进
  - 雷霆狼骑：高速冲锋；终结者：高物甲；符文祭司：反灵能光环
  - 黎曼·鲁斯（`RussEnemy`）：冰霜吐息每 12s 随机冰封 1 塔 3s；hp≤50% 召唤 thunderwolf×2 且移速 +20%
  - 受击闪白 0.08s、伤害飘字、击杀金币飘字、0.22s 死亡淡出、脚影、行走起伏；血条 56×8（Boss 72×10）
- **波次**（`WaveDirector`）：`WaveData{display_name, unlock_lane, groups[]}`，`WaveGroup{lane→path_index, enemy, count, interval, delay}`；准备/间隔倒计时 + 立即开战奖励；清场判定只统计本波存活敌人（含召唤物，经 `enemy_spawned` 收集）；清波发放 `wave_clear_gold`。
- **经济**（`Economy`）：gold 与 gate_hp（起始 220 / 100）；漏怪按 `leak_damage` 扣城门；城门归零发 `gate_depleted`（延迟一帧判断：若觉醒条已满则走觉醒而非失败）。
- **觉醒条**（`Awakening`）：自然 +1/10s；清波 +[6,7,8,9,10,11,12,14]；漏怪 +2；塔被毁 +5；最后一波清空强制拉满；满 100 → `awakening_full`。
- **原体觉醒结局**（`GameSession._start_awakening`）：时停 → 清场（`despawn_silently`，无金币）→ 马格努斯 sitting→awakened 放大 + 全屏冲击特效（加色/普通两图层）+ 震屏 → `victory`（HUD 结算："普罗斯佩罗仍在燃烧。但千子逃过了灭亡。"+ 击杀/城门/星级）。
- **金字塔圣所**（`Sanctuary`）：固定特殊塔，开局预置在 `sanctuary_pos`（不可拆/卖/改/升）；每 10s 充能；就绪后点任意敌人 → 350 能量光柱（`BeamFx` + nova_ring + 爆炸）；5s 未选自动打 progress 最大的敌人；充能/倒计时环画在顶部水晶周围。
- **关卡数据**（`LevelLoader.level01()`）：v2 地图 `bg_level01_prospero_siege_v2.png`；lanes `main`(21 点)/`north`(29 点, 第 5 波开启, 600,805 汇流)；6 塔位；序章漫画 5 格（`LevelLoader.comic()`，`prologue.gd` 播放）。

## 5. 交互

- 拾取优先级（`GameSession._handle_left_click`）：圣所就绪时点击敌人 → 光柱；否则若点击点离空塔位中心 ≤ 距塔体更近 → 选塔位（修复塔体命中圈抢占相邻空位）；否则选塔；点圣所本体 → 状态提示；点空地 → 取消选中。
- 空塔位常态只有极淡呼吸光；hover/选中时显示明亮呼吸光环（无十字）。
- HUD：金币/城门、波次+准备倒计时+立即开战、觉醒条、速度×1/×2、暂停、波次横幅（队列，1.2s）、新入口横幅、toast 提示、建造栏（缺钱显示"还差 X 金"且图标变暗）、塔面板（升级=金色主按钮，出售=危险色；买不起升级显示"还差 X 金"；冰封显示连点进度）、受击红屏、结算浮层淡入+面板缩放+星级。
- 流程：主菜单 → 序章漫画（可跳过）→ 游戏。

## 6. 开发命令

```bash
# 导入资源
F:/vibe-coding/tools/Godot/Godot_v4.8-stable_win64_console.exe --headless --path F:/vibe-coding --import

# 无头自测（8 波 + 觉醒结局 + 自动重载第二局）
F:/vibe-coding/tools/Godot/Godot_v4.8-stable_win64_console.exe --headless --path F:/vibe-coding ^
  --fixed-fps 60 --quit-after 60000 res://scenes/game.tscn -- --autotest
# 预期结尾：RESULT=VICTORY … ALL_PASS rounds=2

# 窗口跑 + 自动截图到 dev_shots/（含结算图 shot_end_round*.png）
F:/vibe-coding/tools/Godot/Godot_v4.8-stable_win64_console.exe --path F:/vibe-coding ^
  res://scenes/game.tscn -- --autotest --shots

# 重新生成占位音频 / UI 九宫格
python dev/gen_audio.py
python dev/gen_ui.py
```

## 7. 已知取舍 / 后续

- 占位音频为程序化合成的 WAV（先用起来），正式版可覆盖同名文件。
- 塔的升级为线性等级（`levels[]`），尚未做分支升级；`tower_destroyed` 仅为预留事件（当前没有塔会被摧毁）。
- 存档 / 多关卡切换 / 选关未做；`GameSession` 仍直接取 `LevelLoader.level01()`。
- 血爪/狼骑的"兵营阻挡"相关特性未做（没有兵营系统）；鲁斯的 `hp<=50%` 二阶段为一次性触发。
- 像素化画风样张（`assets/original/_style_pixel_test/`）尚未批量替换，当前沿用现有立绘（显示高度走 manifest，换图无需改代码）。
- 马格努斯叠层位置（1350,300 / 385）来自 design 建议值，可能需要按最终背景微调。

---

## 8. v3 整改（2026-12-26，用户要求"全选效果最好"）

规格见 `docs/HANDOFF_v3.md`。要点：

- **视口**：逻辑分辨率 2560×1440；HUD/主菜单/序章仍在 1792×1024 的 UI 空间搭建，根 Control 经 `UiStyle.apply_ui_root()` 放大 1.4286 铺满。
- **地图**：`level01_map_meta_v3.json`（2560×1440 像素风背景 `bg_level01_prospero_siege_v3.png`）：main 27 点 / north 29 点（第 5 波开启，汇流 (1420,762) → 城门 (1840,556)）；14 个常规塔位（main 6 / north 7 / 共享 4）；圣所 (1268,424) r=120；马格努斯锚点 (2164,300)；底部 320px 为 HUD 带。
- **塔**：5 种 + 固定圣所，全部用 `buildings/` 塔楼建筑（`_lv1` / 满级 `_max`，`_buildings_manifest.json` 提供 `suggested_display_height` 与 `emit_anchor_px` 出弹点）：
  红字炮台（物理单体）/ 巫师尖塔（能量溅射）/ 奥术方尖碑（能量新星）/ 霜晶塔（减速脉冲 `TowerLevel.slow_*`）/ 烈火灵炬塔（灼烧脉冲 `TowerLevel.burn_*`）。
- **敌人动画**：`anim/<id>_{idle,walk,attack,death}.png` 横向帧带 + `anim/_anim_manifest.json`（cell/display_height/frames/fps）；`Enemy` 用 `AnimatedSprite2D` + `AtlasTexture` 播放；灰猎手对射播 attack、鲁斯施法与半血咆哮播 attack、击杀播 death；无动画资源时回退单帧立绘 + 程序化起伏。
- **马格努斯演出**：`anim/magnus_{throne,stand,rage,blast}.png`（`_magnus_manifest.json` 高度）；`GameSession._play_awakening_sequence` = 暗场 + `Camera2D` 推镜 1.8×（镜头中心夹在世界内）+ 王座→起身→暴怒三态 + 三句字幕（`EventBus.cutscene_line` → HUD `_subtitle`）+ 冲击波（加色）+ 震屏 + 镜头拉回；随后 `victory`。
- **觉醒条**：平时最多 99/100（避免长节奏下提前跳过 Boss 波），最后一波清空保底拉满并触发演出（`victory` 只在演出结束后由 GameSession 发出）。
- **节奏/数值**：`level01_design.json` 重排 8 波（分批错峰、生成长度约 15–26 秒，加行军）；敌人血量：血爪 60 / 灰猎手 120 / 狼骑 130 / 终结者 420 / 符文祭司 260 / 鲁斯 2000；起始金币 300。
- **自测**：`--autotest` 两局 `ALL_PASS`（12 塔全铺、击杀 174、城门 100）；`--fixed-fps 60 --shots` 可加速开窗跑完整局并截图（含 `shot_end_round*.png`）。

---

## 9. v3.1 整改（2026-12-26 第二轮用户反馈）

- **音频**：`dev/gen_audio.py` 重做——BGM 换为即梦 SeedMusic 生成的 60s 阴暗史诗曲（`assets/audio/bgm_prospero_jimeng.mp3`，`AudioManager.BGM_PATH`）；高潮演出用即梦 30s 过场曲 `bgm_awakening_cue.mp3`（`EventBus.awakening_started` → `AudioManager.play_cue`）；程序化 SFX 全部柔化，新增 5 个塔开火音效（`fire_bolter/plasma/nova/frost/flame`，`AudioManager.play_fire` 45ms 节流）。
- **塔楼重绘**：`buildings/` 13 张建筑按角色同画风重绘（手绘像素、砖石金饰符文），新增 `tower_barracks_lv1/_max`；manifest 增加 `platform_px`（塔顶站人点）与 `emit_anchor_px`。
- **塔顶小人**：`TowerData.figure_anim / figure_offset / figure_scale`；`Tower._build_figure()` 用 `anim/ts_gunner|ts_sorcerer`（idle/attack）站在平台上，开火时播 attack。
- **兵营塔**：`BarracksTower`（`tower_barracks`，110/130）＋ `BarracksSoldier`（`anim/ts_warrior`，3 名）；士兵自动到最近路径集结点，附近敌人上前近战；敌人被士兵贴身时停下近战（`EnemyData.melee_damage / can_be_blocked`；狼骑与鲁斯不可阻挡）；士兵阵亡 5s 后复活；升级同步强化并回血；`soldiers_root` 层 y 排序。
- **马格努斯**：即梦/像素重设为"红甲+金角头冠+额头独眼+长法杖"的常见形象（`anim/magnus_throne/stand/rage.png`，王座坐姿/起身举杖/原体之怒光焰双翼）；文本"原体觉醒"→"原体之怒"。
- **节奏**：移速约 ×0.7（血爪 60 … 鲁斯 26），塔攻速约 ×0.72，弹道减速（470/330）；鲁斯血量 1700；首局自测 0 漏怪。
- **即梦 CLI**：画布 https://jimeng.jianying.com/ai-tool/ai-canvas/f29a75fb-88a6-4330-926e-6a656eb05049 ；花 15 积分（BGM 6 + 过场曲 6 + 主视觉 3）；主菜单背景换 `banner_title_prospero_pixel.png`。

---

## 10. v3.3 评审整改（2026-12-27）

- **索敌归一化**：`Enemy.progress()` 改为 `距离/本路总长(0~1)`，塔与圣所跨 lane 索敌公平（不再偏 north）。
- **觉醒清场**：`_start_awakening` 强制 queue_free 全部敌人（含死亡淡出残骸）、清空弹道/飘字/特效、隐藏兵营士兵。
- **HUD 隐藏**：`_set_gameplay_hud_visible(false)` 在 `awakening_started` 与 `_show_end` 隐藏顶栏三块面板/建造栏/塔面板/提示条；结算不再有塔面板常驻。
- **塔位遮挡**：HUD 容器全部点击穿透（只有按钮与结算遮罩拦截）+ 塔面板紧凑化（字号/间距/边距缩小），`--uitest` 验证 14 塔位在无选中/建造栏/塔面板三种状态下全部可点。
- **UI 高度**：`UI_SIZE` 改 1792×1008（×1.42857=2560×1440，修正旧 1024 溢出 22px）。
- **音频**：`play_music` 先停 `_cue`；重开/回菜单调用 `AudioManager.stop_cue()`，修复过场曲与 BGM 叠播。
- **马格努斯演出**：撤掉即梦视频（移至 `dev/unused_video/` 并加 `.gdignore`），改双镜头即梦像素主视觉（特写 1.0→1.07、全身 1.09→1.0，头部不再裁切）；4 张即梦图裁掉角标水印（备份 `dev/watermarked_orig/`）。
- **兵营集结点**：只在已解锁 lane 上选址；`EventBus.lane_unlocked` 时自动重算并改派 3 名士兵（slot4/5 不再提前跑去 north）。
- **战斗降噪**：伤害飘字每 0.32s 合并弹一次；血条仅 Boss 常显、普通敌受伤后 2 秒内显示（50×7）。
- **特效修正**：新增 `RingBurstFx` 程序化脉冲环（烈火=橙红、霜晶=冰青）；冰封改为寒雾+冰凌刺+雪晶+进度冰晶（去掉蓝框）。
- **风暴渡鸦**：`ENEMY_NAMES` 补 `风暴渡鸦`，单帧立绘 `enemy_sw_storm_raven.png` 并从 idle 首帧导出。
