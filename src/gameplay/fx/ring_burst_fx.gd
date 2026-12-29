class_name RingBurstFx
extends Node2D
## 像素风脉冲特效（不依赖贴图，颜色可控）：硬边方块环 + 内圈虚线环 + 方块微粒，无抗锯齿 / 无柔光。
## 用于烈火灵炬塔（橙红）与霜晶塔（冰青），以及重击 / 新星 / 波次等冲击环。

const BLOCK := 4.0          # 像素方块边长（美术像素 2px 的 2 倍块）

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

func _snap(v: float) -> float:
	return round(v / BLOCK) * BLOCK

func _ring(r: float, color: Color, block: float, gap_px: float) -> void:
	if r <= 0.0:
		return
	var n := maxi(12, int(TAU * r / gap_px))
	for i in n:
		var ang := TAU * float(i) / float(n)
		var p := Vector2(_snap(cos(ang) * r), _snap(sin(ang) * r))
		draw_rect(Rect2(p.x - block * 0.5, p.y - block * 0.5, block, block), color)

func _draw() -> void:
	var k := clampf(_t / maxf(_duration, 0.01), 0.0, 1.0)
	# 半径 4 档离散跳变（像素定格感）
	var steps := 4.0
	var ks := ceilf(k * steps) / steps
	var r := _snap(_radius * (0.35 + 0.65 * ks))
	var a := 1.0 - k
	var c := Color(_color.r, _color.g, _color.b, 1.0)
	# 外圈：粗方块环
	_ring(r, Color(c.r, c.g, c.b, 0.88 * a), BLOCK, 6.0)
	# 内圈：更亮的细小块环（虚线感靠更大间距）
	var light := Color(minf(c.r + 0.35, 1.0), minf(c.g + 0.35, 1.0), minf(c.b + 0.35, 1.0), 0.55 * a)
	_ring(_snap(r * 0.78), light, 2.0, 11.0)
	# 10 颗放射方块微粒
	for i in 10:
		var ang := float(i) * 0.6283 + 0.7
		var rr := _snap(r * (0.9 + 0.12 * sin(float(i) * 2.3) + 0.18 * k))
		var p := Vector2(_snap(cos(ang) * rr), _snap(sin(ang) * rr))
		draw_rect(Rect2(p.x - 2.0, p.y - 2.0, 4.0, 4.0), Color(1.0, 1.0, 1.0, 0.7 * a))
