class_name BeamFx
extends Node2D
## 一次性光柱特效：从 from 到 to 画带辉光的光束，逐渐收束淡出。圣所光柱用。

var _from := Vector2.ZERO
var _to := Vector2.ZERO
var _color := Color(1.0, 0.85, 0.4)
var _duration := 0.3
var _width := 26.0
var _t := 0.0

func setup(from: Vector2, to: Vector2, color: Color, duration := 0.3, width := 26.0) -> void:
	_from = from
	_to = to
	_color = color
	_duration = duration
	_width = width
	position = Vector2.ZERO

func _ready() -> void:
	z_index = 32

func _process(delta: float) -> void:
	_t += delta
	if _t >= _duration:
		queue_free()
		return
	queue_redraw()

func _draw() -> void:
	var k := clampf(_t / maxf(_duration, 0.01), 0.0, 1.0)
	var w := _width * (1.0 - k * 0.75)
	var a := 1.0 - k * k
	draw_line(_from, _to, Color(_color.r, _color.g, _color.b, 0.20 * a), w * 1.9, true)
	draw_line(_from, _to, Color(_color.r, _color.g, _color.b, 0.65 * a), w * 0.9, true)
	draw_line(_from, _to, Color(1.0, 0.98, 0.85, a), w * 0.36, true)
	draw_circle(_to, 20.0 * (1.0 - k * 0.55), Color(1.0, 0.95, 0.7, 0.6 * a))
