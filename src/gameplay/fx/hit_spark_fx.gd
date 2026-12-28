class_name HitSparkFx
extends Node2D
## 程序化命中火花（不依赖贴图）：中心闪光 + N 粒放射火星，按塔/伤害颜色着色。
## 由 Feel.normal_hit / 开火前摇等调用；颜色来自 Feel.tower_color / Projectile.fx_color。

var _color := Color(1.0, 0.85, 0.4)
var _count := 5
var _duration := 0.18
var _t := 0.0
var _dirs: PackedVector2Array = PackedVector2Array()
var _speeds: PackedFloat32Array = PackedFloat32Array()
var _sizes: PackedFloat32Array = PackedFloat32Array()

static func spawn(parent: Node, pos: Vector2, color: Color, count := 5, duration := 0.18) -> HitSparkFx:
	if parent == null:
		return null
	var fx := HitSparkFx.new()
	fx._color = color
	fx._count = maxi(count, 1)
	fx._duration = maxf(duration, 0.05)
	fx.position = pos
	fx.z_index = 33
	fx._init_particles()
	parent.add_child(fx)
	return fx

func _init_particles() -> void:
	var base := Feel.rnd() * TAU
	for i in _count:
		var ang := base + TAU * float(i) / float(_count) + Feel.rnd_range(-0.35, 0.35)
		_dirs.append(Vector2(cos(ang), sin(ang)))
		_speeds.append(Feel.rnd_range(70.0, 150.0))
		_sizes.append(Feel.rnd_range(2.2, 4.2))

func _process(delta: float) -> void:
	_t += delta
	if _t >= _duration:
		queue_free()
		return
	queue_redraw()

func _draw() -> void:
	var k := clampf(_t / maxf(_duration, 0.01), 0.0, 1.0)
	var a := 1.0 - k
	# 中心闪光
	draw_circle(Vector2.ZERO, 16.0 * (1.0 - k * 0.7), Color(1.0, 1.0, 1.0, 0.5 * a))
	draw_circle(Vector2.ZERO, 10.0 * (1.0 - k * 0.5), Color(_color.r, _color.g, _color.b, 0.85 * a))
	# 火星拖尾
	for i in _dirs.size():
		var dist: float = _speeds[i] * _duration * (1.0 - (1.0 - k) * (1.0 - k))
		var p: Vector2 = _dirs[i] * dist
		var tail: Vector2 = _dirs[i] * maxf(dist - 14.0 * (1.0 - k), 0.0)
		draw_line(tail, p, Color(_color.r, _color.g, _color.b, 0.9 * a), _sizes[i] * (0.5 + 0.5 * a), true)
		draw_circle(p, _sizes[i] * 0.55 * (0.4 + 0.6 * a), Color(1.0, 1.0, 1.0, 0.9 * a))
