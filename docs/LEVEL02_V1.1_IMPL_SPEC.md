# V1.1 第二关《巫师之星：赤色流亡》代码实施规格（函数级）

> 给执行模型（千问 3.8 Flash）的施工单。**逐条照做，不要自由发挥**。
> 所有路径相对工程根 `F:/vibe-coding`。数据文件（json / 图片 / 动画 / 视频）**已经做好并入库**，你只改 GDScript 和 2 个 tscn。
> 规则：① 第一关的所有行为、坐标、台词、日志格式必须保持原样；② 不要改 `F:/ai work/AGENTS.md`；③ 不要导出 exe；④ 不要动 `dev_shots/` 里已有的文件（`shot_*.png`、`shot_end_round*.png`、`cut_*.png`）。

---

## 0. 已备好的数据文件（只读，不要改）

| 文件 | 内容 |
| --- | --- |
| `assets/original/level02_design.json` | 第二关：5 页序章漫画、8 种敌人（5 新 + 3 复用）、12 波、经济、信标充能（写在 `awakening` 段） |
| `assets/original/level02_map_meta.json` | 第二关地图：背景 `backgrounds/bg_level02_sortiarius.png`、2 条 lane（`west` 第 1 波解锁 / `east` 第 4 波解锁）、13 个塔位、`beacon_anchor` |
| `assets/original/comic/prologue2_0X_*.png`(+`_pixel.png`) | 序章漫画（已导入） |
| `assets/original/anim/<id>_{idle,walk,attack,hurt,death}.png` | 5 个新敌人序列帧（`_anim_manifest.json` 已含 `blue_horror` / `pink_horror` / `flamer_of_tzeentch` / `screamer` / `chaos_spawn`） |
| `assets/original/sprites/enemy_tz_*.png` | 5 个新敌人单帧回退图（已导入） |
| `assets/original/video/level02_intro.ogv` | 第二关开场动画（Godot 4.8 直接 `load()` 得 `VideoStreamTheora`，**没有 `get_length()` 方法，不要调用**） |

`level02_design.json` 里第二关敌人对应的 key：`blue_horror`、`pink_horror`（带 `split_into: "blue_horror"`、`split_count: 2`）、`flamer_of_tzeentch`、`screamer`、`chaos_spawn`、`blood_claw`、`grey_hunter`、`thunderwolf`。
lane 名：`west`（`unlock_wave: 1`）、`east`（`unlock_wave: 4`；第 4 波 `unlock_lane: "east"`）。

---

## 1. `src/data/level_data.gd` —— 加 3 个字段

在文件末尾 `@export var magnus_rage_height: float = 400.0` 这一行**之后**、`func lane_index` **之前**插入：

```gdscript
# --- 关卡能力开关（第一关 true/true；第二关 false/false） ---
@export var has_sanctuary: bool = true
@export var has_magnus: bool = true
@export var beacon_anchor: Vector2 = Vector2(1332, 560)   ## 第二关信标（水晶方尖碑）镜头焦点
```

---

## 2. `src/data/enemy_data.gd` —— 加 3 个字段

在文件末尾 `@export var aura_psychic_only: bool = false` 之后**追加**：

```gdscript
@export var ranged_debuff_label: String = "灰猎手压制"   ## 远程对射减益名（灰猎手/火焰妖共用）
@export var split_target: EnemyData = null              ## 死亡分裂出的敌人（粉惧妖 → 蓝惧妖）
@export var split_count: int = 0                        ## 死亡分裂数量（0 = 不分裂）
```

---

## 3. `src/content/level_loader.gd` —— 核心改动（先把现有代码读完再动手）

### 3.1 常量（文件顶部第 10–17 行附近）

在 `const MAP_FILE := "level01_map_meta_v3.json"` 下一行加：

```gdscript
const DESIGN2_FILE := "level02_design.json"
const MAP2_FILE := "level02_map_meta.json"
const LEVEL01_ID := &"level01_prospero"
const LEVEL02_ID := &"level02_sortiarius"
```

`ENEMY_NAMES` 字典里追加 5 项（放在 `"storm_raven": "风暴渡鸦",` 后面）：

```gdscript
	"blue_horror": "蓝惧妖",
	"pink_horror": "粉惧妖",
	"flamer_of_tzeentch": "火焰妖",
	"screamer": "尖啸者",
	"chaos_spawn": "混沌卵",
```

静态变量区（`static var _level_cache: LevelData = null` 那一组）追加：

```gdscript
static var selected_level: StringName = &"level01_prospero"
static var _level2_cache: LevelData = null
static var _design2_cache: Dictionary = {}
static var _enemies2_cache: Dictionary = {}
```

### 3.2 读设计数据 + 当前关卡 API（放在现有 `comic()` 之后）

```gdscript
static func design2() -> Dictionary:
	if _design2_cache.is_empty():
		_design2_cache = _read_json(DESIGN2_FILE)
	return _design2_cache

static func current_level_id() -> StringName:
	return selected_level

static func current_design() -> Dictionary:
	return design2() if selected_level == LEVEL02_ID else design()

static func current_comic() -> Array:
	return current_design().get("comic", [])

static func current_enemies() -> Dictionary:
	return enemies2() if selected_level == LEVEL02_ID else enemies()

static func current_level() -> LevelData:
	return level02() if selected_level == LEVEL02_ID else level01()
```

现有的 `design()`、`comic()` 保持不动（第一关还在用）。

### 3.3 `enemies()` 重构为共用构建函数

把现有 `static func enemies() -> Dictionary:`（第 154–209 行）**整体替换**为下面 4 个函数（原逻辑逐行保留，只把 `d` 换成参数、缓存换成局部 `out`，并补 5 个新敌人的 `match` 分支和"死亡分裂"第二遍）：

```gdscript
static func enemies() -> Dictionary:
	if _enemies_cache.is_empty():
		_enemies_cache = _build_enemies(design())
	return _enemies_cache

static func enemies2() -> Dictionary:
	if _enemies2_cache.is_empty():
		_enemies2_cache = _build_enemies(design2())
	return _enemies2_cache

static func _build_enemies(d: Dictionary) -> Dictionary:
	var out := {}
	var leak_damage: Dictionary = d.get("economy", {}).get("leak_damage", {})
	var ed: Dictionary = d.get("enemies", {})
	var anims := anim_manifest()
	for key in ed.keys():
		var src: Dictionary = ed[key]
		var e := EnemyData.new()
		e.id = StringName(key)
		e.display_name = String(ENEMY_NAMES.get(key, key))
		var sprite_rel: String = String(src.get("sprite", ""))
		e.sprite = tex(ORIGINAL_DIR + sprite_rel)
		e.max_hp = float(src.get("hp", 50.0))
		e.move_speed = float(src.get("speed", 60.0))
		e.armor = float(src.get("armor", 0.0))
		e.energy_resist = float(src.get("energy_res", 0.0))
		e.gold_reward = int(src.get("reward", 0))
		e.lives_cost = int(leak_damage.get(key, 4))
		e.trait_text = String(src.get("trait", ""))
		e.is_boss = (key == "leman_russ")
		if anims.has(key):
			e.anim = anims[key]
			e.display_height = float(e.anim.get("display_height", 100.0))
		else:
			e.display_height = manifest_height(sprite_rel, 110.0) * ENEMY_HEIGHT_SHRINK
		match key:
			"grey_hunter":
				e.ranged_range = 140.0
				e.melee_damage = 5.0
			"rune_priest":
				e.aura_radius = 180.0
				e.aura_rate_mult = 0.7
				e.aura_psychic_only = true
				e.melee_damage = 8.0
			"thunderwolf":
				e.melee_damage = 12.0
				e.can_be_blocked = false
			"terminator":
				e.melee_damage = 16.0
			"leman_russ":
				e.aura_radius = 220.0
				e.aura_rate_mult = 0.75
				e.enemy_script = RussEnemy
				e.melee_damage = 0.0
				e.can_be_blocked = false
			"storm_raven":
				e.is_flying = true
				e.can_be_blocked = false
				e.melee_damage = 0.0
			"flamer_of_tzeentch":
				e.is_flying = true
				e.can_be_blocked = false
				e.ranged_range = 150.0
				e.melee_damage = 0.0
				e.ranged_debuff_label = "火焰妖灼烧"
			"screamer":
				e.is_flying = true
				e.can_be_blocked = false
				e.melee_damage = 0.0
			"chaos_spawn":
				e.melee_damage = 14.0
			"pink_horror":
				e.melee_damage = 8.0
			"blue_horror":
				e.melee_damage = 5.0
			_:
				e.melee_damage = 7.0
		out[StringName(key)] = e
	# 第二遍：解析死亡分裂目标（要求所有敌人都已建好）
	for key in ed.keys():
		var src2: Dictionary = ed[key]
		var tgt := String(src2.get("split_into", ""))
		if tgt != "" and out.has(StringName(tgt)):
			var e2: EnemyData = out[StringName(key)]
			e2.split_target = out[StringName(tgt)]
			e2.split_count = int(src2.get("split_count", 0))
	return out
```

### 3.4 `level01()` 重构为共用 `_build_level()` + 新增 `level02()`

把现有 `static func level01() -> LevelData:`（第 213–300 行）**整体替换**为：

```gdscript
static func level01() -> LevelData:
	if _level_cache != null:
		return _level_cache
	_level_cache = _build_level(design(), _read_json(MAP_FILE), LEVEL01_ID, "第一关 · 普罗斯佩罗之焚", enemies())
	return _level_cache

static func level02() -> LevelData:
	if _level2_cache != null:
		return _level2_cache
	_level2_cache = _build_level(design2(), _read_json(MAP2_FILE), LEVEL02_ID, "第二关 · 巫师之星：赤色流亡", enemies2())
	return _level2_cache

static func _build_level(d: Dictionary, meta: Dictionary, level_id: StringName, default_name: String, enemy_map: Dictionary) -> LevelData:
	if meta.is_empty():
		push_error("LevelLoader: 缺少地图元数据（%s）" % default_name)
	var l := LevelData.new()
	l.id = level_id
	l.display_name = String(meta.get("level", default_name))
	l.background = tex(ORIGINAL_DIR + String(meta.get("background", "")))

	# lanes：按 meta 中的 key 顺序 → paths 下标
	var lanes: Dictionary = meta.get("lanes", {})
	var lane_index := {}
	for lane_name in lanes.keys():
		lane_index[lane_name] = l.paths.size()
		l.lane_names.append(String(lane_name))
		l.lane_unlock_wave.append(int(lanes[lane_name].get("unlock_wave", 1)))
		var pts := PackedVector2Array()
		for p in lanes[lane_name].get("waypoints", []):
			pts.append(Vector2(float(p[0]), float(p[1])))
		l.paths.append(pts)

	# 常规塔位
	var slots := PackedVector2Array()
	for s in meta.get("tower_spots", []):
		slots.append(Vector2(float(s["pos"][0]), float(s["pos"][1])))
	l.tower_slots = slots

	# 固定特殊塔位：金字塔圣所（只有带 special_slots 的关卡才有）
	var special: Array = meta.get("special_slots", [])
	if special.size() > 0:
		l.sanctuary_pos = Vector2(float(special[0]["pos"][0]), float(special[0]["pos"][1]))
		l.sanctuary_radius = float(special[0].get("radius", 120.0))
	var special_design: Array = d.get("special_slots", [])
	if special_design.size() > 0:
		var ability: Dictionary = special_design[0].get("ability", {})
		l.sanctuary_charge_time = float(ability.get("charge_time", 10.0))
		l.sanctuary_damage = float(ability.get("damage", 350.0))
	l.has_sanctuary = special.size() > 0 and special_design.size() > 0
	l.has_magnus = (level_id == LEVEL01_ID)
	if meta.has("beacon_anchor"):
		l.beacon_anchor = Vector2(float(meta["beacon_anchor"][0]), float(meta["beacon_anchor"][1]))

	# 经济
	var eco: Dictionary = d.get("economy", {})
	l.starting_gold = int(eco.get("starting_gold", 250))
	l.gate_hp = int(eco.get("gate_hp", 100))
	l.wave_clear_gold = _to_int_array(eco.get("wave_clear_gold", []))

	# 觉醒条 / 信标充能（同一套数据）
	var awk: Dictionary = d.get("awakening", {})
	var gain: Dictionary = awk.get("gain", {})
	l.awakening_max = float(awk.get("max", 100.0))
	l.awakening_wave_gain = _to_int_array(gain.get("on_wave_clear", []))
	l.awakening_natural_gain = float(gain.get("natural_per_10s_in_combat", 1.0))
	l.awakening_leak_gain = float(gain.get("on_enemy_leak", 2.0))
	l.awakening_tower_destroyed_gain = float(gain.get("on_tower_destroyed", 5.0))

	# 马格努斯落位/显示高度（只有第一关使用）
	if meta.has("magnus_anchor"):
		l.magnus_anchor = Vector2(float(meta["magnus_anchor"][0]), float(meta["magnus_anchor"][1]))
	var mm := magnus_manifest()
	l.magnus_throne_height = float(mm.get("throne", {}).get("display_height", 300.0))
	l.magnus_stand_height = float(mm.get("stand", {}).get("display_height", 340.0))
	l.magnus_rage_height = float(mm.get("rage", {}).get("display_height", 400.0))

	# 波次（每组带 lane → path_index）
	var waves: Array[WaveData] = []
	for wsrc in d.get("waves", []):
		var w := WaveData.new()
		w.display_name = String(wsrc.get("name", ""))
		w.unlock_lane = String(wsrc.get("unlock_lane", ""))
		w.teach = String(wsrc.get("teach", ""))
		for gsrc in wsrc.get("groups", []):
			var g := WaveGroup.new()
			g.enemy = enemy_map.get(StringName(String(gsrc.get("enemy", ""))))
			g.count = int(gsrc.get("count", 1))
			g.interval = float(gsrc.get("interval", 0.8))
			g.delay = float(gsrc.get("delay", 0.0))
			var lane_name := String(gsrc.get("lane", "main"))
			g.path_index = int(lane_index.get(lane_name, 0))
			w.groups.append(g)
		waves.append(w)
	l.waves = waves
	return l
```

`_to_int_array` 保持不动。

---

## 4. `src/gameplay/enemy.gd` —— 远程减益名 + 死亡分裂

### 4.1 `_fire_debuff_shot()`（第 393–400 行）

把第 396 行

```gdscript
	_shoot_target.apply_rate_debuff(0.75, 3.0, "灰猎手压制")
```

改成

```gdscript
	_shoot_target.apply_rate_debuff(0.75, 3.0, data.ranged_debuff_label)
```

其余（FX、飘字 `"-25% 攻速"`）不动。

### 4.2 `_die()`（第 484–500 行）

在 `Feel.kill(self)` 这一行**之后**、`if _use_anim:` **之前**插入一行：

```gdscript
	_spawn_splits()
```

并在 `_die()` 函数之后（`_update_death()` 之前）新增：

```gdscript
## 死亡分裂（粉惧妖 → 蓝惧妖）：在死亡位置前后裂出 split_count 只，血量倍率沿用父体
func _spawn_splits() -> void:
	if data.split_target == null or data.split_count <= 0 or path == null:
		return
	var parent := get_parent()
	if parent == null:
		return
	var hp_mult := max_hp / maxf(data.max_hp, 1.0)
	for i in data.split_count:
		var e := Enemy.spawn(data.split_target, path, hp_mult, parent)
		if e != null:
			var off := (float(i) - float(data.split_count - 1) * 0.5) * 26.0
			e.place_at_distance(clampf(_distance + off, 0.0, maxf(_path_length - 1.0, 0.0)))
```

---

## 5. `src/gameplay/russ_enemy.gd` —— 1 行

第 47 行 `LevelLoader.enemies().get(&"thunderwolf")` 改为 `LevelLoader.current_enemies().get(&"thunderwolf")`。

---

## 6. `src/gameplay/game_session.gd` —— 第二关开关 + 信标结局演出 + 自测波数

### 6.1 `_ready()`（第 77 行起）

第 85 行 `level = LevelLoader.level01()` 替换为：

```gdscript
	# 命令行 --level2 直接进第二关（自测/调试）；正常流程由主菜单设置 LevelLoader.selected_level
	if "--level2" in OS.get_cmdline_user_args():
		LevelLoader.selected_level = LevelLoader.LEVEL02_ID
	level = LevelLoader.current_level()
```

第 117–122 行的圣所创建整段缩进进 `if`：

```gdscript
	if level.has_sanctuary:
		sanctuary = Sanctuary.new()
		sanctuary.name = "Sanctuary"
		sanctuary.position = level.sanctuary_pos
		sanctuary.fx_parent = fx_root
		sanctuary.configure(level)
		world_root.add_child(sanctuary)
```

（其它用到 `sanctuary` 的地方已经都有 `!= null` 判断，不用改。）

### 6.2 `_build_map()`（第 184–198 行）

把"马格努斯常规叠层"整段（从注释 `# 马格努斯常规叠层…` 到 `world_root.add_child(_magnus)`）缩进进：

```gdscript
	if level.has_magnus:
		_magnus = Sprite2D.new()
		...（原样，全部再缩进一层）
		world_root.add_child(_magnus)
```

第二关 `_magnus` 保持 `null`（`_process` 第 248 行已有 `_magnus != null` 判断）。

### 6.3 `_start_awakening()`（第 489–514 行）

- 第 500 行 `print("[awakening] 原体之怒触发（…）")` 替换为：

```gdscript
	if level.has_magnus:
		print("[awakening] 原体之怒触发（第 %d 波, kills=%d, gate=%d）" % [wave_director.wave_index() + 1, _kills, economy.gate_hp])
	else:
		print("[awakening] 信标点亮（第 %d 波, kills=%d, gate=%d）" % [wave_director.wave_index() + 1, _kills, economy.gate_hp])
```

- 第 513 行 `await _play_awakening_sequence()` 替换为：

```gdscript
	if level.has_magnus:
		await _play_awakening_sequence()
	else:
		await _play_beacon_ending_sequence()
```

### 6.4 新增 `_play_beacon_ending_sequence()` 与 `_restore_camera()`

放在 `_cleanup_fallback_cutscene()`（第 770 行）**之前**：

```gdscript
## 第二关结局演出：镜头推近中央祭坛的水晶方尖碑（信标），紫光 + 震屏 + 两句字幕 → 镜头拉回。
## 此时树处于 paused（GameSession 自身 ALWAYS，补间/计时照跑）；可被 _skip_cutscene 跳过。
func _play_beacon_ending_sequence() -> void:
	shake(1.2, 8.0)
	EventBus.flash_requested.emit(Color(0.72, 0.5, 1.0), 0.55, 0.5)
	var zoom_target := 1.25
	var half := Vector2(1280.0 / zoom_target, 720.0 / zoom_target)
	var focus := level.beacon_anchor
	focus.x = clampf(focus.x, half.x, 2560.0 - half.x)
	focus.y = clampf(focus.y, half.y, 1440.0 - half.y)
	var tw_cam := create_tween()
	tw_cam.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_cam.set_parallel(true)
	tw_cam.tween_property(_camera, "position", focus, 0.9).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw_cam.tween_property(_camera, "zoom", Vector2(zoom_target, zoom_target), 0.9).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	EventBus.cutscene_line.emit("信标亮起，紫光照亮了巫师之星的荒原。")
	await _cutscene_wait(1.7)
	if _skip_cutscene:
		_kill_tweens([tw_cam])
		_restore_camera()
		return
	shake(0.6, 6.0)
	EventBus.flash_requested.emit(Color(0.85, 0.7, 1.0), 0.4, 0.45)
	EventBus.cutscene_line.emit("信标亮起，千子在这颗星球扎下了根。")
	await _cutscene_wait(1.6)
	if _skip_cutscene:
		_kill_tweens([tw_cam])
		_restore_camera()
		return
	var tw_back := create_tween()
	tw_back.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_back.set_parallel(true)
	tw_back.tween_property(_camera, "zoom", Vector2.ONE, 0.7).set_trans(Tween.TRANS_CUBIC)
	tw_back.tween_property(_camera, "position", MAP_CENTER, 0.7).set_trans(Tween.TRANS_CUBIC)
	await _cutscene_wait(0.75)
	if _skip_cutscene:
		_kill_tweens([tw_back])
		_restore_camera()
		return
	_restore_camera()

func _restore_camera() -> void:
	if _camera != null:
		_camera.zoom = Vector2.ONE
		_camera.position = MAP_CENTER
```

### 6.5 `_on_victory()` / `_on_defeat()` 日志（第 797–819 行）

`_on_victory()` 里的 print 改为：

```gdscript
	if level.has_magnus:
		print("[GameSession] 胜利：原体之怒，击杀 %d，城门耐久 %d/%d" % [_kills, economy.gate_hp, level.gate_hp])
	else:
		print("[GameSession] 胜利：信标亮起，击杀 %d，信标耐久 %d/%d" % [_kills, economy.gate_hp, level.gate_hp])
```

`_on_defeat()` 里的 print 改为：

```gdscript
	if level.has_magnus:
		print("[GameSession] 失败：城门耐久归零，击杀 %d" % _kills)
	else:
		print("[GameSession] 失败：信标耐久归零，击杀 %d" % _kills)
```

### 6.6 `_autotest_finish()`（第 913–917 行）

```gdscript
	if won and _waves_cleared != level.waves.size():
		push_error("自测预计清除 %d 波，实际清除 %d 波。" % [level.waves.size(), _waves_cleared])
		get_tree().quit(1)
		return
```

其余不动（`RESULT=` / `ALL_PASS rounds=` 两行格式保持原样）。

---

## 7. `src/ui/hud.gd` —— 只换第二关文案，布局/颜色/字体/按钮一律不动

### 7.1 新增小工具函数（放在 `_build_top_left()` 之前）

```gdscript
func _is_level2() -> bool:
	return LevelLoader.current_level_id() == LevelLoader.LEVEL02_ID
```

### 7.2 `_build_top_center()` 第 403 行

```gdscript
	var awk_title := UiStyle.make_label("信标充能 · 末波点亮" if _is_level2() else "原体之怒 · 末波触发", 12, UiStyle.PARCHMENT)
```

（`_awaken_button` 文本保持不动；第二关充能条攒不满，按钮不会出现。）

### 7.3 `_on_lane_unlocked()`（第 893–895 行）整体替换

```gdscript
func _on_lane_unlocked(lane_name: String) -> void:
	var text := "新入口开启！"
	if lane_name == "north":
		text = "北侧空降！新入口开启"
	elif lane_name == "east":
		text = "东侧裂隙！新入口开启"
	_show_banner(text, UiStyle.DANGER)
```

### 7.4 `_on_awakening_ready()`（第 942 行）

函数第一行加：

```gdscript
	if _is_level2():
		return
```

### 7.5 `_on_awakening_started()` 第 960 行

```gdscript
	_show_banner("信标亮起！" if _is_level2() else "原体之怒！", UiStyle.GOLD)
```

### 7.6 `_show_end()`（第 1163–1183 行）整体替换为

```gdscript
func _show_end(victory: bool) -> void:
	_subtitle.visible = false
	_skip_hint.visible = false
	_set_gameplay_hud_visible(false)
	_banner.visible = false
	_speed_button.disabled = true
	_pause_button.disabled = true
	var lv2 := _is_level2()
	if victory:
		if lv2:
			_overlay_title.text = "信标亮起！"
			_overlay_sub.text = "信标亮起，千子在巫师之星扎下根。只是回家的路，已永远消失。"
		else:
			_overlay_title.text = "原体之怒！"
			_overlay_sub.text = "普罗斯佩罗仍在燃烧。但千子逃过了灭亡。"
	else:
		if lv2:
			_overlay_title.text = "信标熄灭……"
			_overlay_sub.text = "信标熄灭，流亡者被困在陌生的星辰之间。"
		else:
			_overlay_title.text = "城门失守……"
			_overlay_sub.text = "守军全灭，千子的城市陷落。"
	var early_text := ""
	if victory and _total_waves > 0 and _waves_cleared_count < _total_waves:
		early_text = "（提前发动，仅清 %d / %d 波）" % [_waves_cleared_count, _total_waves]
	var hp_word := "信标耐久" if lv2 else "城门耐久"
	_overlay_stats.text = "击杀 %d · %s %d / %d · %s · 难度：%s%s" % [_kills, hp_word, _gate_value, _gate_max, _stars_text(), GameSettings.difficulty_name(), early_text]
	if victory and not lv2:
		_end_comic.open()
	else:
		_reveal_end_panel()
```

其余 HUD 代码（位置、面板、按钮、时间轴、建塔栏、EndComic）**一律不改**。

---

## 8. `src/ui/main_menu.gd` —— 两个关卡按钮（同一套样式）

把第 46–52 行的 `start` 按钮块整体替换为：

```gdscript
	var start := Button.new()
	start.text = "第一关 · 普罗斯佩罗之焚"
	UiStyle.style_button(start, 24, "primary")
	start.custom_minimum_size = Vector2(340, 54)
	start.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	start.pressed.connect(_on_level_pressed.bind(LevelLoader.LEVEL01_ID))
	vb.add_child(start)

	var start2 := Button.new()
	start2.text = "第二关 · 巫师之星：赤色流亡"
	UiStyle.style_button(start2, 24, "primary")
	start2.custom_minimum_size = Vector2(340, 54)
	start2.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	start2.pressed.connect(_on_level_pressed.bind(LevelLoader.LEVEL02_ID))
	vb.add_child(start2)
```

在 `_add_volume_row()` 之前新增：

```gdscript
func _on_level_pressed(level_id: StringName) -> void:
	LevelLoader.selected_level = level_id
	get_tree().change_scene_to_file("res://scenes/prologue.tscn")
```

---

## 9. `src/ui/prologue.gd` —— 2 处

- 第 5 行注释可不动。第 18 行改为：

```gdscript
	_comic = LevelLoader.current_comic()
```

- `_finish()`（第 106–107 行）整体替换为：

```gdscript
func _finish() -> void:
	if LevelLoader.current_level_id() == LevelLoader.LEVEL02_ID:
		get_tree().change_scene_to_file("res://scenes/intro_video.tscn")
	else:
		get_tree().change_scene_to_file("res://scenes/game.tscn")
```

---

## 10. 新建 `src/ui/intro_video.gd`

```gdscript
extends Control
## 第二关开场动画：全屏播放 assets/original/video/level02_intro.ogv，播完/跳过 → 进入战斗。
## 无视频或 headless（无显示设备）时直接跳过进战斗。

const VIDEO_PATH := "res://assets/original/video/level02_intro.ogv"

var _player: VideoStreamPlayer = null
var _done := false

func _ready() -> void:
	theme = UiStyle.make_theme()
	UiStyle.apply_ui_root(self)
	AudioManager.play_music(AudioManager.BGM_PATH)

	var bg := ColorRect.new()
	bg.color = Color(0.02, 0.015, 0.03)
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	if not ResourceLoader.exists(VIDEO_PATH) or DisplayServer.get_name() == "headless":
		_finish.call_deferred()
		return

	_player = VideoStreamPlayer.new()
	_player.expand = true
	_player.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_player.stream = load(VIDEO_PATH) as VideoStream
	_player.finished.connect(_finish)
	add_child(_player)
	_player.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var skip := Button.new()
	skip.text = "跳过动画"
	UiStyle.style_button(skip, 12)
	skip.pressed.connect(_finish)
	add_child(skip)
	skip.reset_size()
	skip.position = Vector2(1280.0 - skip.size.x - 24.0, 720.0 - skip.size.y - 20.0)

	_player.play()

func _unhandled_input(event: InputEvent) -> void:
	if _done:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if key == KEY_SPACE or key == KEY_ENTER or key == KEY_ESCAPE:
			_finish()

func _finish() -> void:
	if _done:
		return
	_done = true
	if _player != null:
		_player.stop()
	get_tree().change_scene_to_file("res://scenes/game.tscn")
```

---

## 11. 新建 `scenes/intro_video.tscn`

```
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://src/ui/intro_video.gd" id="1_intro"]

[node name="IntroVideo" type="Control"]
script = ExtResource("1_intro")
```

---

## 12. 验收（全部在 `F:/vibe-coding` 下用 Git Bash 执行；Godot 路径固定）

Godot：`"/f/vibe-coding/tools/Godot/Godot_v4.8-stable_win64_console.exe"`

1. **导入**（新增 tscn/gd 后先跑一次）：
   `... --headless --path "F:/vibe-coding" --import`
   要求：退出码 0，输出里没有 `SCRIPT ERROR` / `Parse Error`。
2. **启动冒烟**：
   `... --headless --path "F:/vibe-coding" --quit-after 120 res://scenes/main.tscn`
   要求：无 `SCRIPT ERROR`、无 `ERROR:`（`--quit-after` 正常退出）。
3. **开场动画冒烟**（headless 应自动跳过并进 game.tscn）：
   `... --headless --path "F:/vibe-coding" --quit-after 120 res://scenes/intro_video.tscn`
   要求：无脚本错误，日志里出现 `[wave]` 或正常退出。
4. **第一关回归（必须完全一致，不能带 `--level2`）**：
   `... --headless --path "F:/vibe-coding" --fixed-fps 60 --quit-after 140000 res://scenes/game.tscn -- --autotest`
   要求输出包含：`[autotest] RESULT=VICTORY kills=190 gold=21 gate=51` 和 `[autotest] ALL_PASS rounds=2`，退出码 0，无 `SCRIPT ERROR`、无 `push_error`。
5. **第二关自测**：
   `... --headless --path "F:/vibe-coding" --fixed-fps 60 --quit-after 260000 res://scenes/game.tscn -- --autotest --level2`
   要求：跑完 12 波（日志有 `[wave] 第 12/12 波`），最后打印 `[autotest] RESULT=VICTORY ...` 或 `[autotest] RESULT=DEFEAT ...`，**没有 `SCRIPT ERROR`、没有 `push_error`（特别是"自测预计清除 N 波"那条不能出现）**。胜负数值由高级模型复核后调平衡，你只需保证流程跑通。
6. **第二关 uitest**：
   `... --headless --path "F:/vibe-coding" --quit-after 600 res://scenes/game.tscn -- --uitest --level2`
   要求：退出码 0（所有塔位 `free`），无脚本错误。
7. 完成后把你改动/新建的文件列表 + 上述命令的关键输出贴在总结里。

## 13. 禁止事项

- 不要改 `assets/original/*.json`、不要改任何图片/视频资源。
- 不要改第一关相关数值、路径、台词、EndComic 6 页、圣所逻辑（`sanctuary.gd`）、`russ_enemy.gd` 除第 47 行外的任何东西。
- 不要动 `F:/ai work/AGENTS.md`、`F:/ai work/` 下任何文件。
- 不要导出 exe，不要运行带 `--shots` 的窗口命令（会覆盖 `dev_shots/` 已有截图）。
