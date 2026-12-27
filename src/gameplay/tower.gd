class_name Tower
extends Node2D
## 塔基类：等级与冷却、索敌、升级、范围圈、点击命中、冰封/解冻、攻速减益。
## 子类只需重写 _fire(target, stats) 实现各自攻击方式。
## 默认索敌：射程内"最靠近终点"（progress 最大）的敌人。
## 攻速修正来源：灰猎手对射（apply_rate_debuff）、符文祭司反灵能光环、鲁斯冰霜光环（读 EnemyData.aura_*）。

const SELL_REFUND_RATE := 0.7
const THAW_CLICKS_NEEDED := 5
const PICK_BASE_RADIUS := 46.0
const PICK_BODY_RADIUS_RATIO := 0.30
const MUZZLE_FX := "res://assets/original/fx/explosion_arcane.png"
const FROZEN_TINT := Color(0.55, 0.8, 1.0, 0.92)

var data: TowerData
var level := 0
var slot: TowerSlot = null
var projectile_parent: Node2D = null   ## 由 BuildSystem 注入
var fx_parent: Node2D = null           ## 由 BuildSystem 注入
var soldier_parent: Node2D = null      ## 兵营士兵的容器（由 BuildSystem 注入）
var level_paths: Array[Path2D] = []    ## 关卡路径（兵营在路径上选集结点用）

var selected := false:
	set(value):
		selected = value
		queue_redraw()

var _cooldown := 0.0
var _sprite: Sprite2D
var _sprite_base_pos := Vector2.ZERO
var _figure: AnimatedSprite2D = null   ## 塔顶站立的千子单位（ts_gunner / ts_sorcerer）
var _figure_attack_left := 0.0
var _sel_t := 0.0

# 攻速减益（灰猎手对射等）：[{mult, left}]
var _rate_debuffs: Array[Dictionary] = []

# 冰封
var _frozen := false
var _frozen_left := 0.0
var _thaw_clicks := 0

func setup(tower_data: TowerData) -> void:
	data = tower_data
	level = 0
	_build_visual()

func _ready() -> void:
	add_to_group("towers")
	z_index = 10
	_build_figure()
	queue_redraw()

## 塔顶站立单位（若 TowerData.figure_anim 指定且素材存在）
func _build_figure() -> void:
	if data.figure_anim == "":
		return
	var spec: Dictionary = LevelLoader.unit_anim_spec(data.figure_anim)
	if spec.is_empty():
		return
	var sf := AnimUtil.build_frames(data.figure_anim, spec, ["idle", "attack"])
	if sf == null:
		return
	_figure = AnimatedSprite2D.new()
	_figure.sprite_frames = sf
	_figure.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var cell: Array = spec.get("cell", [128, 128])
	var fh := float(spec.get("display_height", 96.0)) * data.figure_scale
	_figure.scale = Vector2.ONE * (fh / float(maxi(int(cell[1]), 1)))
	# 脚底落在站立点（figure_offset）上
	_figure.position = data.figure_offset + Vector2(0.0, -fh * 0.5)
	_figure.animation = "idle" if sf.has_animation("idle") else String(sf.get_animation_names()[0])
	_figure.play(_figure.animation)
	add_child(_figure)

func _build_visual() -> void:
	if data.sprite == null:
		queue_redraw()
		return
	_sprite = Sprite2D.new()
	_sprite.texture = data.sprite
	var s := data.display_height / float(maxi(data.sprite.get_height(), 1))
	_sprite.scale = Vector2(s, s)
	# 底边略压过塔位中心，看起来是立在台座上
	_sprite_base_pos = Vector2(0, -data.display_height * 0.5 + 10.0)
	_sprite.position = _sprite_base_pos
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_sprite)

func stats() -> TowerLevel:
	return data.get_level(level)

func muzzle_position() -> Vector2:
	return global_position + data.muzzle_offset

func _process(delta: float) -> void:
	if selected:
		_sel_t += delta
		queue_redraw()
	if _figure != null and _figure_attack_left > 0.0:
		_figure_attack_left -= delta
		if _figure_attack_left <= 0.0 and _figure.animation == "attack":
			_figure.play("idle")

	for i in range(_rate_debuffs.size() - 1, -1, -1):
		_rate_debuffs[i]["left"] -= delta
		if _rate_debuffs[i]["left"] <= 0.0:
			_rate_debuffs.remove_at(i)

	if _frozen:
		_frozen_left -= delta
		if _frozen_left <= 0.0:
			_unfreeze()
		return

	_cooldown = maxf(_cooldown - delta, 0.0)
	if _cooldown > 0.0:
		return
	var target := _acquire_target()
	if target == null:
		return
	var st := stats()
	_cooldown = 1.0 / maxf(current_attack_rate(st), 0.05)
	_fire(target, st)
	_play_fire_feedback()

## 当前实际攻速（基础 × 减益 × 光环）。塔处于被冰封时返回 0（不参与 firing）。
func current_attack_rate(st: TowerLevel) -> float:
	var mult := 1.0
	for d in _rate_debuffs:
		mult *= float(d["mult"])
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.data.aura_radius <= 0.0:
			continue
		if e.data.aura_psychic_only and not data.is_psychic:
			continue
		if global_position.distance_to(e.global_position) <= e.data.aura_radius:
			mult *= e.data.aura_rate_mult
	return st.attack_rate * maxf(mult, 0.15)

func apply_rate_debuff(mult: float, duration: float) -> void:
	_rate_debuffs.append({"mult": mult, "left": duration})

# ---------------------------------------------------------------- 冰封 / 解冻

func is_frozen() -> bool:
	return _frozen

func thaw_clicks() -> int:
	return _thaw_clicks

func freeze(duration: float) -> void:
	if _frozen:
		_frozen_left = maxf(_frozen_left, duration)
		return
	_frozen = true
	_frozen_left = duration
	_thaw_clicks = 0
	_cooldown = maxf(_cooldown, 0.5)   # 解冻后需要短暂重新瞄准
	if _sprite != null:
		_sprite.modulate = FROZEN_TINT
	EventBus.tower_frozen.emit(self)
	queue_redraw()

## 玩家点击被冰封的塔：累计 5 次提前解冻
func thaw_click() -> void:
	if not _frozen:
		return
	_thaw_clicks += 1
	if _thaw_clicks >= THAW_CLICKS_NEEDED:
		_unfreeze()
		EventBus.hint_requested.emit("%s 已解冻！" % data.display_name)
	else:
		EventBus.tower_thaw_changed.emit(self)
		queue_redraw()

func _unfreeze() -> void:
	if not _frozen:
		return
	_frozen = false
	_frozen_left = 0.0
	_thaw_clicks = 0
	if _sprite != null:
		_sprite.modulate = Color.WHITE
	EventBus.tower_thaw_changed.emit(self)
	queue_redraw()

# ---------------------------------------------------------------- 索敌 / 开火

func _acquire_target() -> Enemy:
	var st := stats()
	var best: Enemy = null
	var best_progress := -INF
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.data.is_flying and not st.can_hit_air:
			continue
		if global_position.distance_to(e.global_position) > st.attack_range:
			continue
		var p: float = e.progress()
		if p > best_progress:
			best_progress = p
			best = e
	return best

func _fire(_target: Enemy, _st: TowerLevel) -> void:
	pass

## 开火反馈：开火音效 + 塔顶小人攻击动作 + 枪口焰 + 0.09s 后坐
func _play_fire_feedback() -> void:
	AudioManager.play_fire(data.id)
	if _figure != null and _figure.sprite_frames.has_animation("attack"):
		_figure.play("attack")
		_figure_attack_left = 0.3
	if fx_parent != null:
		Fx.burst(fx_parent, MUZZLE_FX, muzzle_position(), data.muzzle_fx_size, 0.13, 0.75, 1.25)
	if _sprite == null:
		return
	var kick := Vector2(-4.5, 1.5) if data.muzzle_offset.x <= 0.0 else Vector2(4.5, 1.5)
	var tw := create_tween()
	tw.tween_property(_sprite, "position", _sprite_base_pos + kick, 0.045)
	tw.tween_property(_sprite, "position", _sprite_base_pos, 0.08)

# ---------------------------------------------------------------- 升级 / 出售

func can_upgrade() -> bool:
	return level < data.max_level()

func upgrade_cost() -> int:
	return data.get_level(level + 1).cost if can_upgrade() else 0

func upgrade() -> void:
	if not can_upgrade():
		return
	level += 1
	_on_level_changed()
	queue_redraw()
	EventBus.tower_upgraded.emit(self)

func _on_level_changed() -> void:
	# 升到满级时换 _max 建筑外观（塔楼建筑素材提供时）
	if data.sprite_max != null and level >= data.max_level():
		_swap_sprite(data.sprite_max)

func _swap_sprite(tex: Texture2D) -> void:
	if _sprite == null or tex == null:
		return
	_sprite.texture = tex
	var s := data.display_height / float(maxi(tex.get_height(), 1))
	_sprite.scale = Vector2(s, s)

func total_invested() -> int:
	var total := data.build_cost()
	for i in range(1, level + 1):
		total += data.get_level(i).cost
	return total

func sell_value() -> int:
	return int(round(total_invested() * SELL_REFUND_RATE))

# ---------------------------------------------------------------- 输入命中

func hit_test(point: Vector2) -> bool:
	if global_position.distance_to(point) <= PICK_BASE_RADIUS:
		return true
	var body_center := global_position + Vector2(0, -data.display_height * 0.45)
	return body_center.distance_to(point) <= data.display_height * PICK_BODY_RADIUS_RATIO

# ---------------------------------------------------------------- 绘制

func _draw() -> void:
	# 脚影
	draw_set_transform(Vector2(0.0, 2.0), 0.0, Vector2(1.0, 0.30))
	draw_circle(Vector2.ZERO, 60.0, Color(0.0, 0.0, 0.0, 0.25))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

	if _sprite == null:
		draw_circle(Vector2(0, -data.display_height * 0.4), 30.0, Color(0.3, 0.5, 0.8))

	if selected:
		var st := stats()
		var r := st.attack_range
		# 柔光范围：多层极淡填充（中心→边缘衰减）+ 细外圈 + 缓慢旋转的虚线圈，替代突兀的实心黄圆
		draw_circle(Vector2.ZERO, r, Color(1.0, 0.86, 0.45, 0.040))
		draw_circle(Vector2.ZERO, r * 0.72, Color(1.0, 0.86, 0.45, 0.028))
		draw_circle(Vector2.ZERO, r * 0.45, Color(1.0, 0.86, 0.45, 0.022))
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 96, Color(1.0, 0.9, 0.55, 0.28), 2.0, true)
		var seg := 42
		var rot := _sel_t * 0.35
		for i in seg:
			if i % 3 == 2:
				continue
			var a0 := rot + TAU * float(i) / float(seg)
			var a1 := a0 + TAU / float(seg) * 0.62
			draw_arc(Vector2.ZERO, r, a0, a1, 4, Color(1.0, 0.88, 0.5, 0.78), 2.6, true)
		# 选中底座光环
		draw_arc(Vector2.ZERO, 58.0, 0.0, TAU, 48, Color(1.0, 0.88, 0.4, 0.9), 3.5, true)

	if _frozen:
		# 冰封：寒雾 + 底部冰凌刺 + 顶部雪晶 + 解冻进度冰晶（连点 5 次），不再用蓝色方框
		var h := data.display_height
		var w := h * 0.62
		draw_circle(Vector2(0, -h * 0.45), h * 0.42, Color(0.62, 0.86, 1.0, 0.16))
		for i in 5:
			var bx := -w * 0.5 + w * float(i) / 4.0
			var tip := Vector2(bx + (6.0 if i % 2 == 0 else -4.0), -h * (0.30 + 0.08 * (i % 2)))
			draw_colored_polygon(PackedVector2Array([Vector2(bx - 9.0, -4.0), Vector2(bx + 9.0, -4.0), tip]), Color(0.72, 0.9, 1.0, 0.85))
			draw_polyline(PackedVector2Array([Vector2(bx - 9.0, -4.0), tip, Vector2(bx + 9.0, -4.0)]), Color(0.95, 0.99, 1.0, 0.95), 2.0, true)
		var top := Vector2(0.0, -h * 1.02)
		for d in 4:
			var a := float(d) * PI * 0.25
			var dv := Vector2(cos(a), sin(a)) * 13.0
			draw_line(top - dv, top + dv, Color(0.9, 0.98, 1.0, 0.9), 2.2, true)
		for i in THAW_CLICKS_NEEDED:
			var cx := -36.0 + i * 18.0
			var cy := -h * 1.16
			var col := Color(0.96, 0.99, 1.0) if i < _thaw_clicks else Color(0.2, 0.34, 0.45, 0.85)
			draw_colored_polygon(PackedVector2Array([Vector2(cx, cy - 7.0), Vector2(cx + 6.0, cy), Vector2(cx, cy + 7.0), Vector2(cx - 6.0, cy)]), col)
