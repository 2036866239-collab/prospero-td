class_name Sanctuary
extends Node2D
## 金字塔圣所：固定特殊塔（开局已存在，不可拆 / 不可卖 / 不可改建 / 不可升级）。
## 每 charge_time 秒充能一次；就绪后第一次点敌人选中目标，再点一次确认释放光柱；
## 若 auto_delay 秒内未释放，自动轰击已选目标（或当前进度最靠前的敌人），然后重新充能。

const SPRITE_PATH := "res://assets/original/sprites/tower_ts_pyramid_nexus.png"
const SPRITE_REL := "sprites/tower_ts_pyramid_nexus.png"
const BEAM_COLOR := Color(0.45, 0.92, 1.0)   # 与圣所主水晶的青蓝统一（原金色）

var charge_time := 10.0
var damage := 350.0
var auto_delay := 5.0
var radius := 95.0
var fx_parent: Node2D = null

var charged := false
var preview_enemy: Enemy = null
var _charge_left := 0.0
var _select_left := 0.0
var _pulse := 0.0
var _sprite: Sprite2D
var _crystal_top := Vector2(0, -125.0)
var _ring_base := 45.0

func configure(level: LevelData) -> void:
	charge_time = level.sanctuary_charge_time
	damage = level.sanctuary_damage
	auto_delay = level.sanctuary_auto_delay
	radius = level.sanctuary_radius
	_charge_left = charge_time
	_select_left = 0.0
	charged = false

func _ready() -> void:
	z_index = 10
	_sprite = Sprite2D.new()
	var tex: Texture2D = LevelLoader.building_tex("tower_sanctuary.png")
	var h := LevelLoader.building_height("tower_sanctuary.png", 260.0)
	if tex == null:
		tex = LevelLoader.tex("res://assets/original/" + SPRITE_REL)
		h = LevelLoader.manifest_height(SPRITE_REL, 170.0)
	if tex != null:
		_sprite.texture = tex
		_sprite.scale = Vector2.ONE * (h / float(maxi(tex.get_height(), 1)))
		_sprite.position = Vector2(0, -h * 0.5 + 10.0)
		_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_crystal_top = Vector2(0, -h * 0.72)
	add_child(_sprite)
	_ring_base = radius * 0.38

func _process(delta: float) -> void:
	if charged:
		_pulse += delta
		if preview_enemy != null and (not is_instance_valid(preview_enemy) or not preview_enemy.is_alive()):
			preview_enemy = null
		if _select_left > 0.0:
			_select_left -= delta
			if _select_left <= 0.0:
				_auto_fire()
		queue_redraw()
		return
	_charge_left = maxf(_charge_left - delta, 0.0)
	if _charge_left <= 0.0:
		_become_ready()
	queue_redraw()

func is_ready() -> bool:
	return charged

func hit_test(point: Vector2) -> bool:
	return global_position.distance_to(point) <= radius

## 玩家点击某个敌人：第一次选中预览，再点同一目标确认释放（返回 true 表示本次点击已被圣所消费）
func request_fire_at(enemy) -> bool:
	if not charged or enemy == null or not is_instance_valid(enemy) or not enemy.is_alive():
		return false
	if preview_enemy == enemy:
		_do_fire(enemy)
		return true
	preview_enemy = enemy
	EventBus.hint_requested.emit("已选中目标：再点一次确认释放光柱（右键 / Esc 取消）")
	queue_redraw()
	return true

func cancel_preview() -> void:
	preview_enemy = null
	queue_redraw()

func _become_ready() -> void:
	charged = true
	_select_left = auto_delay
	EventBus.sanctuary_state_changed.emit(true)
	EventBus.hint_requested.emit("圣所就绪：点敌人选定目标，再点一次释放光柱（%.0f 秒后自动释放）" % auto_delay)

func _auto_fire() -> void:
	var best: Enemy = null
	if preview_enemy != null and is_instance_valid(preview_enemy) and preview_enemy.is_alive():
		best = preview_enemy
	else:
		var best_p := -INF
		for e in Enemy.active:
			if not is_instance_valid(e) or not e.is_alive():
				continue
			if e.progress() > best_p:
				best_p = e.progress()
				best = e
	if best == null:
		_select_left = 1.0   # 场上没敌人：保持就绪，1 秒后再找
		return
	_do_fire(best)

func _do_fire(enemy: Enemy) -> void:
	preview_enemy = null
	charged = false
	_select_left = 0.0
	_charge_left = charge_time
	enemy.apply_damage(damage, Combat.DamageType.ENERGY, self)
	_spawn_beam(enemy)
	EventBus.sanctuary_fired.emit(enemy)
	EventBus.sanctuary_state_changed.emit(false)

func _spawn_beam(enemy: Enemy) -> void:
	var parent: Node = fx_parent if fx_parent != null else get_parent()
	if parent == null:
		return
	var from := global_position + _crystal_top
	var to: Vector2 = enemy.global_position + Vector2(0, -enemy.data.display_height * 0.45)
	var beam := BeamFx.new()
	beam.setup(from, to, BEAM_COLOR, 0.32, 26.0)
	parent.add_child(beam)
	Feel.heavy_hit(to, 85.0, BEAM_COLOR, {"hitstop_ms": 60.0, "shake_strength": 6.0, "flash_alpha": 0.12, "boom_sound": false, "parent": parent})

func _draw() -> void:
	# 脚影
	draw_set_transform(Vector2(0.0, 2.0), 0.0, Vector2(1.0, 0.30))
	draw_circle(Vector2.ZERO, 78.0, Color(0.0, 0.0, 0.0, 0.22))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

	var top := _crystal_top
	if not charged:
		# 充能进度环（围绕顶部水晶）
		var prog := 1.0 - clampf(_charge_left / maxf(charge_time, 0.01), 0.0, 1.0)
		draw_arc(top, _ring_base, -PI * 0.5, -PI * 0.5 + TAU, 44, Color(0.1, 0.08, 0.05, 0.55), 8.0, true)
		if prog > 0.01:
			draw_arc(top, _ring_base, -PI * 0.5, -PI * 0.5 + TAU * prog, 44, Color(1.0, 0.85, 0.4, 0.95), 6.0, true)
	else:
		# 就绪：呼吸光晕 + 选择窗口倒计时弧
		var p := 0.5 + 0.5 * sin(_pulse * 5.0)
		draw_circle(top, _ring_base * 0.7 + 10.0 * p, Color(1.0, 0.9, 0.5, 0.18 + 0.12 * p))
		draw_arc(top, _ring_base + 6.0 * p, 0.0, TAU, 44, Color(1.0, 0.9, 0.5, 0.9), 5.0, true)
		if auto_delay > 0.01:
			var k := clampf(_select_left / auto_delay, 0.0, 1.0)
			draw_arc(top, _ring_base * 1.25, -PI * 0.5, -PI * 0.5 + TAU * k, 44, Color(0.6, 0.95, 1.0, 0.95), 5.0, true)
		if preview_enemy != null and is_instance_valid(preview_enemy) and preview_enemy.is_alive():
			var lock_pos := preview_enemy.global_position - global_position + Vector2(0, -preview_enemy.data.display_height * 0.45)
			var lock_r := preview_enemy.data.display_height * 0.55 + 4.0 * (0.5 + 0.5 * sin(_pulse * 5.0))
			draw_arc(lock_pos, lock_r, 0.0, TAU, 36, Color(0.45, 0.92, 1.0, 0.9), 3.0, true)
