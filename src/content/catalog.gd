class_name Catalog
extends RefCounted
## 塔的定义（5 种：红字炮台 / 巫师尖塔 / 奥术方尖碑 / 霜晶塔 / 烈火灵炬塔）。
## 优先使用 assets/original/buildings/ 下的像素风塔楼建筑（_lv1 / _max 两档）；
## 建筑缺失时自动回退到旧角色立绘，保证随时可跑。
## 敌人、波次、关卡数据在 LevelLoader（运行时读 assets/original 下的 JSON）。

const SPRITE_DIR := "res://assets/original/sprites/"

static var _towers_cache: Array[TowerData] = []

static func towers() -> Array[TowerData]:
	if _towers_cache.is_empty():
		_towers_cache.append(_tower_bolter())
		_towers_cache.append(_tower_sorcerer())
		_towers_cache.append(_tower_nexus())
		_towers_cache.append(_tower_frost())
		_towers_cache.append(_tower_flame())
		_towers_cache.append(_tower_barracks())
	return _towers_cache

static func get_tower(id: StringName) -> TowerData:
	for t in towers():
		if t.id == id:
			return t
	return null

static func _make_level(cost: int, damage: float, rate: float, attack_range: float,
		dtype: Combat.DamageType, splash := 0.0, projectile_speed := 600.0) -> TowerLevel:
	var l := TowerLevel.new()
	l.cost = cost
	l.damage = damage
	l.attack_rate = rate
	l.attack_range = attack_range
	l.damage_type = dtype
	l.splash_radius = splash
	l.projectile_speed = projectile_speed
	return l

## 用 buildings/ 的建筑贴图（有则用，且满级用 _max；无则回退旧立绘）
static func _apply_building(d: TowerData, building_base: String, fallback_sprite: String, fallback_height: float) -> void:
	var lv1_file := building_base + "_lv1.png"
	if LevelLoader.has_building(lv1_file):
		d.sprite = LevelLoader.building_tex(lv1_file)
		var max_file := building_base + "_max.png"
		if LevelLoader.has_building(max_file):
			d.sprite_max = LevelLoader.building_tex(max_file)
		# 塔楼略缩小（0.88x），缓解塔位间视觉拥挤
		d.display_height = LevelLoader.building_height(lv1_file, 220.0) * 0.88
		# 发射点：优先用建筑清单的 emit_anchor_px；没有就按顶部中上估算
		var emit = LevelLoader.building_emit_offset(lv1_file, d.display_height)
		if emit is Vector2:
			d.muzzle_offset = emit
		else:
			d.muzzle_offset = Vector2(0.0, -round(d.display_height * 0.80))
		d.muzzle_fx_size = 34.0
	else:
		d.sprite = LevelLoader.tex(SPRITE_DIR + fallback_sprite)
		d.display_height = LevelLoader.manifest_height("sprites/" + fallback_sprite, fallback_height)

## 塔顶站立单位的位置：优先用建筑清单 platform_px；否则按建筑顶部估算。
## 同时把出弹点放在小人身体中部（枪口/法坛位置）。
static func _place_figure(d: TowerData, figure_anim: String, building_lv1: String) -> void:
	d.figure_anim = figure_anim
	var off = LevelLoader.building_platform_offset(building_lv1, d.display_height)
	if off is Vector2:
		d.figure_offset = off
	else:
		d.figure_offset = Vector2(0.0, -round(d.display_height * 0.70))
	var fh := 96.0 * d.figure_scale
	d.muzzle_offset = d.figure_offset + Vector2(0.0, -fh * 0.55)

static func _tower_bolter() -> TowerData:
	var d := TowerData.new()
	d.id = &"rubric_marine"
	d.display_name = "红字炮台"
	d.description = "高射速单体物理火力，擅长点杀灰猎手 / 符文祭司。"
	d.tower_script = BolterTower
	d.is_psychic = false
	d.muzzle_offset = Vector2(-30.0, -116.0)
	d.muzzle_fx_size = 24.0
	_apply_building(d, "tower_rubric_marine", "tower_ts_rubric_marine.png", 160.0)
	_place_figure(d, "ts_gunner", "tower_rubric_marine_lv1.png")
	var levels: Array[TowerLevel] = [
		_make_level(70, 12.0, 1.02, 210.0, Combat.DamageType.PHYSICAL, 0.0, 470.0),
		_make_level(90, 20.0, 1.08, 225.0, Combat.DamageType.PHYSICAL, 0.0, 470.0),
		_make_level(175, 33.0, 1.16, 245.0, Combat.DamageType.PHYSICAL, 0.0, 470.0),
	]
	d.levels = levels
	return d

static func _tower_sorcerer() -> TowerData:
	var d := TowerData.new()
	d.id = &"sorcerer"
	d.display_name = "巫师尖塔"
	d.description = "灵能等离子炮：能量伤害 + 范围溅射，克制重甲。"
	d.tower_script = PlasmaTower
	d.is_psychic = true
	d.muzzle_offset = Vector2(-34.0, -98.0)
	d.muzzle_fx_size = 34.0
	_apply_building(d, "tower_sorcerer", "tower_ts_sorcerer.png", 165.0)
	_place_figure(d, "ts_sorcerer", "tower_sorcerer_lv1.png")
	var levels: Array[TowerLevel] = [
		_make_level(100, 30.0, 0.46, 260.0, Combat.DamageType.ENERGY, 76.0, 330.0),
		_make_level(175, 48.0, 0.50, 280.0, Combat.DamageType.ENERGY, 86.0, 330.0),
	]
	d.levels = levels
	return d

static func _tower_nexus() -> TowerData:
	var d := TowerData.new()
	d.id = &"pyramid_nexus"
	d.display_name = "奥术方尖碑"
	d.description = "周期释放灵能新星，对射程内所有敌人造成能量伤害。"
	d.tower_script = NexusTower
	d.is_psychic = true
	d.muzzle_offset = Vector2(0.0, -132.0)
	d.muzzle_fx_size = 30.0
	_apply_building(d, "tower_pyramid_nexus", "tower_ts_pyramid_nexus.png", 170.0)
	var levels: Array[TowerLevel] = [
		_make_level(120, 20.0, 0.50, 190.0, Combat.DamageType.ENERGY),
		_make_level(185, 33.0, 0.53, 210.0, Combat.DamageType.ENERGY),
	]
	d.levels = levels
	return d

static func _tower_frost() -> TowerData:
	var d := TowerData.new()
	d.id = &"frost_spire"
	d.display_name = "霜晶塔"
	d.description = "寒霜脉冲：范围减速 + 少量能量伤害，拖住快攻与重甲。"
	d.tower_script = FrostTower
	d.is_psychic = true
	d.muzzle_offset = Vector2(0.0, -132.0)
	d.muzzle_fx_size = 30.0
	_apply_building(d, "tower_frost_spire", "tower_ts_pyramid_nexus.png", 170.0)
	var l1 := _make_level(90, 6.0, 0.38, 195.0, Combat.DamageType.ENERGY)
	l1.slow_factor = 0.6
	l1.slow_duration = 2.2
	var l2 := _make_level(140, 10.0, 0.40, 215.0, Combat.DamageType.ENERGY)
	l2.slow_factor = 0.5
	l2.slow_duration = 2.5
	var levels: Array[TowerLevel] = [l1, l2]
	d.levels = levels
	return d

static func _tower_flame() -> TowerData:
	var d := TowerData.new()
	d.id = &"flame_brazier"
	d.display_name = "烈火灵炬塔"
	d.description = "短程高频灼烧：范围挂点燃，克制成群小怪。"
	d.tower_script = FlameTower
	d.is_psychic = true
	d.muzzle_offset = Vector2(-34.0, -98.0)
	d.muzzle_fx_size = 34.0
	_apply_building(d, "tower_flame_brazier", "tower_ts_sorcerer.png", 165.0)
	var l1 := _make_level(95, 8.0, 0.74, 160.0, Combat.DamageType.ENERGY)
	l1.burn_dps = 12.0
	l1.burn_duration = 2.5
	var l2 := _make_level(150, 12.0, 0.78, 175.0, Combat.DamageType.ENERGY)
	l2.burn_dps = 20.0
	l2.burn_duration = 2.5
	var levels: Array[TowerLevel] = [l1, l2]
	d.levels = levels
	return d


static func _tower_barracks() -> TowerData:
	var d := TowerData.new()
	d.id = &"barracks"
	d.display_name = "千子兵营"
	d.description = "驻扎 3 名千子战士：就近拦截敌人近战；阵亡后每 12 秒补员 1 名，也可花 30 金立即补员 1 名。狼骑与鲁斯无法被阻挡。"
	d.tower_script = BarracksTower
	d.is_psychic = false
	d.muzzle_offset = Vector2(0.0, -150.0)
	d.muzzle_fx_size = 24.0
	_apply_building(d, "tower_barracks", "tower_ts_rubric_marine.png", 160.0)
	var l1 := _make_level(110, 14.0, 0.95, 130.0, Combat.DamageType.PHYSICAL)
	l1.can_hit_air = false
	l1.soldier_hp = 110.0
	var l2 := _make_level(160, 22.0, 1.05, 140.0, Combat.DamageType.PHYSICAL)
	l2.can_hit_air = false
	l2.soldier_hp = 170.0
	var levels: Array[TowerLevel] = [l1, l2]
	d.levels = levels
	return d
