class_name LevelLoader
extends RefCounted
## 运行时读取 assets/original 下的 JSON 构建关卡与敌人数据（单一数据源）。
##  - level01_design.json      ：敌人数值 / 8 波 / 经济 / 觉醒条 / 圣所能力 / 序章漫画
##  - level01_map_meta_v3.json ：v3 大地图 2560×1440：背景 / 双 lane 路径点 / 12+ 塔位 / 圣所 / 马格努斯锚点
##  - anim/_anim_manifest.json ：敌人序列帧动画（格尺寸/帧数/帧率/显示高度）
##  - anim/_magnus_manifest.json、buildings/_buildings_manifest.json：马格努斯演出与塔楼建筑的显示高度
## 缺少 v3 资源时自动回退到旧单帧立绘（manifest.json 推荐高度），保证工程随时可跑。

const ORIGINAL_DIR := "res://assets/original/"
const DESIGN_FILE := "level01_design.json"
const MAP_FILE := "level01_map_meta_v3.json"
const DESIGN2_FILE := "level02_design.json"
const MAP2_FILE := "level02_map_meta.json"
const LEVEL01_ID := &"level01_prospero"
const LEVEL02_ID := &"level02_sortiarius"
const MANIFEST_FILE := "manifest.json"
const ANIM_MANIFEST := "anim/_anim_manifest.json"
const MAGNUS_MANIFEST := "anim/_magnus_manifest.json"
const BUILDINGS_MANIFEST := "buildings/_buildings_manifest.json"
const TS_MANIFEST := "anim/_ts_manifest.json"

## 回退路径（无序列帧动画时）：按 manifest 推荐高度再略微缩小
const ENEMY_HEIGHT_SHRINK := 0.92

const ENEMY_NAMES := {
	"blood_claw": "血爪",
	"grey_hunter": "灰猎手",
	"thunderwolf": "雷霆狼骑",
	"terminator": "狼卫终结者",
	"rune_priest": "符文祭司",
	"leman_russ": "黎曼·鲁斯",
	"storm_raven": "风暴渡鸦",
	"blue_horror": "蓝惧妖",
	"pink_horror": "粉惧妖",
	"flamer_of_tzeentch": "火焰妖",
	"screamer": "尖啸者",
	"chaos_spawn": "混沌卵",
}

static var _level_cache: LevelData = null
static var _design_cache: Dictionary = {}
static var _enemies_cache: Dictionary = {}
static var _manifest_cache: Dictionary = {}
static var _anim_manifest_cache: Dictionary = {}
static var _magnus_manifest_cache: Dictionary = {}
static var _buildings_manifest_cache: Dictionary = {}
static var _ts_manifest_cache: Dictionary = {}
static var selected_level: StringName = &"level01_prospero"
static var _level2_cache: LevelData = null
static var _design2_cache: Dictionary = {}
static var _enemies2_cache: Dictionary = {}

# ---------------------------------------------------------------- JSON 读取

static func _read_json(file_name: String) -> Dictionary:
	var path := ORIGINAL_DIR + file_name
	if not FileAccess.file_exists(path):
		return {}
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("LevelLoader: 无法读取 %s" % path)
		return {}
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("LevelLoader: JSON 解析失败 %s" % path)
		return {}
	return parsed

static func design() -> Dictionary:
	if _design_cache.is_empty():
		_design_cache = _read_json(DESIGN_FILE)
	return _design_cache

static func comic() -> Array:
	return design().get("comic", [])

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

static func anim_manifest() -> Dictionary:
	if _anim_manifest_cache.is_empty():
		var m := _read_json(ANIM_MANIFEST)
		_anim_manifest_cache = m.get("units", {})
	return _anim_manifest_cache

static func magnus_manifest() -> Dictionary:
	if _magnus_manifest_cache.is_empty():
		_magnus_manifest_cache = _read_json(MAGNUS_MANIFEST)
	return _magnus_manifest_cache

static func _building_entry(file_name: String) -> Dictionary:
	if _buildings_manifest_cache.is_empty():
		var m := _read_json(BUILDINGS_MANIFEST)
		var list: Array = m.get("assets", m.get("files", m.get("buildings", [])))
		for a in list:
			var p := String(a.get("path", ""))
			_buildings_manifest_cache[p.get_file()] = a
		# 兼容 {"entries": {...}} 或直接以文件名为键的写法
		if m.has("entries") and m["entries"] is Dictionary:
			for k in m["entries"].keys():
				_buildings_manifest_cache[String(k).get_file()] = m["entries"][k]
	return _buildings_manifest_cache.get(file_name, {})

static func building_height(file_name: String, fallback: float) -> float:
	var e := _building_entry(file_name)
	var h = e.get("suggested_display_height", e.get("display_height", null))
	return float(h) if h != null else fallback

## 用建筑清单里的 emit_anchor_px（画布像素坐标）换算出发射点偏移（相对塔位中心，逻辑 px）
static func building_emit_offset(file_name: String, display_height: float) -> Variant:
	var e := _building_entry(file_name)
	if not e.has("emit_anchor_px") or not e.has("size"):
		return null
	var anchor: Array = e["emit_anchor_px"]
	var sz: Array = e["size"]
	var scale := display_height / float(maxi(int(sz[1]), 1))
	return Vector2((float(anchor[0]) - float(sz[0]) * 0.5) * scale, (float(anchor[1]) - float(sz[1])) * scale)

## 塔楼顶部站人平台的偏移（相对塔位中心，逻辑 px）；无 platform_px 时返回 null
static func building_platform_offset(file_name: String, display_height: float) -> Variant:
	var e := _building_entry(file_name)
	if not e.has("platform_px") or not e.has("size"):
		return null
	var p: Array = e["platform_px"]
	var sz: Array = e["size"]
	var scale := display_height / float(maxi(int(sz[1]), 1))
	return Vector2((float(p[0]) - float(sz[0]) * 0.5) * scale, (float(p[1]) - float(sz[1])) * scale)

## 千子守方单位（ts_warrior / ts_sorcerer / ts_gunner）的动画清单
static func ts_manifest() -> Dictionary:
	if _ts_manifest_cache.is_empty():
		_ts_manifest_cache = _read_json(TS_MANIFEST).get("units", {})
	return _ts_manifest_cache

## 任意单位的动画规格：先查千子单位清单，再查敌人清单
static func unit_anim_spec(unit_id: String) -> Dictionary:
	var ts := ts_manifest()
	if ts.has(unit_id):
		return ts[unit_id]
	return anim_manifest().get(unit_id, {})

static func has_building(file_name: String) -> bool:
	return ResourceLoader.exists(ORIGINAL_DIR + "buildings/" + file_name)

static func building_tex(file_name: String) -> Texture2D:
	var path := ORIGINAL_DIR + "buildings/" + file_name
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	return null

## manifest 里某张图（相对 assets/original/ 的路径）的建议显示高度（旧资源回退用）
static func manifest_height(path_from_original: String, fallback: float) -> float:
	if _manifest_cache.is_empty():
		var m := _read_json(MANIFEST_FILE)
		for a in m.get("assets", []):
			_manifest_cache[String(a.get("path", ""))] = a
	var entry: Dictionary = _manifest_cache.get(path_from_original, {})
	var h = entry.get("recommended_display_height_px", null)
	return float(h) if h != null else fallback

static func tex(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	push_warning("LevelLoader: 缺少贴图 %s" % path)
	return null

# ---------------------------------------------------------------- 敌人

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

# ---------------------------------------------------------------- 第一关（v3）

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
			for ln in gsrc.get("lanes", []):
				var idx := int(lane_index.get(String(ln), -1))
				if idx >= 0:
					g.path_indices.append(idx)
			w.groups.append(g)
		waves.append(w)
	l.waves = waves
	return l

static func _to_int_array(arr: Array) -> Array[int]:
	var out: Array[int] = []
	for v in arr:
		out.append(int(v))
	return out
