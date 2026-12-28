class_name SplashOrb
extends Projectile
## 溅射弹：飞向目标当前位置的落点，命中后对 splash_radius 内所有敌人造成伤害并播爆炸特效。

const TEX_PATH := "res://assets/original/projectiles/plasma_orb.png"
const FX_TEX := "res://assets/original/fx/explosion_arcane.png"
const DISPLAY_SIZE := 44.0

var _impact := Vector2.ZERO
var _has_impact := false

func _ready() -> void:
	_build_sprite(TEX_PATH, DISPLAY_SIZE)
	if is_instance_valid(target):
		_impact = target.global_position
		_has_impact = true

func _draw() -> void:
	if _sprite == null:
		draw_circle(Vector2.ZERO, 16.0, Color(0.35, 0.9, 0.95))
		draw_circle(Vector2.ZERO, 8.0, Color(1.0, 1.0, 1.0))

func _process(delta: float) -> void:
	if _done:
		return
	if is_instance_valid(target) and target.is_alive():
		_impact = target.global_position
	if not _has_impact:
		_done = true
		queue_free()
		return
	var to := _impact - global_position
	var step := speed * delta
	if to.length() <= step + 4.0:
		global_position = _impact
		_explode()
		return
	var dir := to.normalized()
	global_position += dir * step
	rotation = dir.angle()

func _explode() -> void:
	_done = true
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.global_position.distance_to(global_position) <= splash_radius:
			e.apply_damage(damage, damage_type, self)
	# 审查建议：星爆缩到约 0.6 倍、时长 0.2s
	Fx.burst(get_parent(), FX_TEX, global_position, splash_radius * 1.35, 0.2, 0.7, 1.1, fx_color)
	queue_free()
