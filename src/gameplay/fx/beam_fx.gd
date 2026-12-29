class_name BeamFx
extends Node2D
## 一次性像素光柱：沿 from→to 铺 4px 网格方块（外层色 / 中层色 / 白芯三层），逐渐收束淡出；命中点像素星爆。
## 无抗锯齿、无柔光，圣所光柱用（颜色 = 圣所主水晶的青蓝）。

const BLOCK := 4.0
const STEP := 6.0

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

func _snap(v: Vector2) -> Vector2:
	return Vector2(round(v.x / BLOCK) * BLOCK, round(v.y / BLOCK) * BLOCK)

func _snapf(v: float) -> float:
	return round(v / BLOCK) * BLOCK

func _draw() -> void:
	var k := clampf(_t / maxf(_duration, 0.01), 0.0, 1.0)
	var steps := 4.0
	var ks := ceilf(k * steps) / steps
	var w := _snapf(_width * (1.0 - ks * 0.75))
	var wm := _snapf(_width * 0.55 * (1.0 - ks * 0.75))
	var wc := maxf(2.0, _snapf(_width * 0.25 * (1.0 - ks * 0.75)))
	var a := 1.0 - k * k
	var c := _color
	var outer := Color(c.r, c.g, c.b, 0.45 * a)
	var mid := Color(c.r, c.g, c.b, 0.88 * a)
	var core := Color(1.0, 0.99, 0.92, a)

	var dir := _to - _from
	var length := dir.length()
	if length < 1.0:
		return
	var u := dir / length
	var n := int(length / STEP)
	for i in n + 1:
		var p := _from + u * minf(float(i) * STEP, length)
		var q := _snap(p)
		draw_rect(Rect2(q.x - w * 0.5, q.y - w * 0.5, w, w), outer)
		draw_rect(Rect2(q.x - wm * 0.5, q.y - wm * 0.5, wm, wm), mid)
		draw_rect(Rect2(q.x - wc * 0.5, q.y - wc * 0.5, wc, wc), core)

	# 命中点像素星爆（方块十字 + 中心亮核）
	var qe := _snap(_to)
	var rr := maxf(BLOCK, _snapf(24.0 * (1.0 - ks * 0.6)))
	draw_rect(Rect2(qe.x - rr * 0.5, qe.y - rr * 0.5, rr, rr), Color(1.0, 0.97, 0.78, 0.65 * a))
	var r2 := maxf(BLOCK, rr * 0.5)
	draw_rect(Rect2(qe.x - r2 * 0.5, qe.y - r2 * 0.5, r2, r2), Color(1.0, 1.0, 0.96, a))
	for d in 4:
		var dv: Vector2 = [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)][d]
		var p2 := qe + dv * rr * 1.15
		draw_rect(Rect2(p2.x - BLOCK * 0.5, p2.y - BLOCK * 0.5, BLOCK, BLOCK), Color(c.r, c.g, c.b, 0.85 * a))
