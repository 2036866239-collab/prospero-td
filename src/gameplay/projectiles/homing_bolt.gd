class_name HomingBolt
extends Projectile
## 追踪弹：飞向目标身体中心，到达即造成单体伤害。

const TEX_PATH := "res://assets/original/projectiles/bolt_arcane.png"
const DISPLAY_SIZE := 32.0

func _ready() -> void:
	_build_sprite(TEX_PATH, DISPLAY_SIZE)

func _draw() -> void:
	if _sprite == null:
		draw_circle(Vector2.ZERO, 7.0, Color(0.45, 0.85, 1.0))
		draw_circle(Vector2.ZERO, 3.5, Color(1.0, 1.0, 1.0))

func _process(delta: float) -> void:
	if _done:
		return
	if not is_instance_valid(target) or not target.is_alive():
		_done = true
		queue_free()
		return
	var aim: Vector2 = target.global_position + Vector2(0, -target.data.display_height * 0.42)
	var to := aim - global_position
	var step := speed * delta
	if to.length() <= step + 6.0:
		target.apply_damage(damage, damage_type, self)
		_done = true
		queue_free()
		return
	var dir := to.normalized()
	global_position += dir * step
	rotation = dir.angle()
