class_name RingBurstFx
extends Node2D
## 程序化脉冲特效（不依赖贴图，颜色可控）：扩散的柔和光环 + 内圈 + 火星/冰晶微粒。
## 用于烈火灵炬塔（橙红）与霜晶塔（冰青），避免给青色贴图染色后发绿。

var _radius := 160.0
var _color := Color(1.0, 0.6, 0.2)
var _duration := 0.32
var _t := 0.0

func setup(pos: Vector2, radius: float, color: Color, duration := 0.32) -> void:
	position = pos
	_radius = radius
	_color = color
	_duration = duration

func _ready() -> void:
	z_index = 28

func _process(delta: float) -> void:
	_t += delta
	if _t >= _duration:
		queue_free()
		return
	queue_redraw()

func _draw() -> void:
	var k := clampf(_t / maxf(_duration, 0.01), 0.0, 1.0)
	var r := _radius * (0.35 + 0.65 * k)
	var a := 1.0 - k
	draw_circle(Vector2.ZERO, r, Color(_color.r, _color.g, _color.b, 0.10 * a))
	draw_arc(Vector2.ZERO, r, 0.0, TAU, 56, Color(_color.r, _color.g, _color.b, 0.75 * a), 5.0 * (1.0 - k * 0.5), true)
	draw_arc(Vector2.ZERO, r * 0.78, 0.0, TAU, 48,
			Color(minf(_color.r + 0.3, 1.0), minf(_color.g + 0.3, 1.0), minf(_color.b + 0.3, 1.0), 0.45 * a), 2.5, true)
	for i in 10:
		var ang := float(i) * 0.6283 + 0.7
		var rr := r * (0.9 + 0.12 * sin(i * 2.3))
		var p := Vector2(cos(ang), sin(ang)) * rr
		draw_circle(p, 3.0 * (1.0 - k * 0.6), Color(1, 1, 1, 0.5 * a))
