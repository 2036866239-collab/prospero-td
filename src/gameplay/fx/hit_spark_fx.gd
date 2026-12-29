class_name HitSparkFx
extends Node2D
## 程序化像素命中火花（不依赖贴图）：方块中心闪光 + N 粒放射方块火星（带短拖尾），按塔/伤害颜色着色。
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
	# 中心方块闪光（2 层硬边方块，无圆无渐隐边）
	var s := maxf(2.0, round(14.0 * (1.0 - k * 0.6) / 2.0) * 2.0)
	draw_rect(Rect2(-s * 0.5, -s * 0.5, s, s), Color(1.0, 1.0, 1.0, 0.55 * a))
	var s2 := maxf(2.0, round(9.0 * (1.0 - k * 0.5) / 2.0) * 2.0)
	draw_rect(Rect2(-s2 * 0.5, -s2 * 0.5, s2, s2), Color(_color.r, _color.g, _color.b, 0.92 * a))
	# 火星：沿方向撒 2×2 方块形成短线拖尾
	for i in _dirs.size():
		var dist: float = _speeds[i] * _duration * (1.0 - (1.0 - k) * (1.0 - k))
		var p: Vector2 = _dirs[i] * dist
		var tail: Vector2 = _dirs[i] * maxf(dist - 14.0 * (1.0 - k), 0.0)
		var sz := maxf(2.0, round(_sizes[i] * 0.6 / 2.0) * 2.0)
		for j in 3:
			var q: Vector2 = tail.lerp(p, float(j + 1) / 3.0)
			q = Vector2(round(q.x / 2.0) * 2.0, round(q.y / 2.0) * 2.0)
			var ca := (0.9 - 0.3 * float(j == 2)) * a
			draw_rect(Rect2(q.x - sz * 0.5, q.y - sz * 0.5, sz, sz), Color(_color.r, _color.g, _color.b, ca))
		var pq := Vector2(round(p.x / 2.0) * 2.0, round(p.y / 2.0) * 2.0)
		draw_rect(Rect2(pq.x - 1.0, pq.y - 1.0, 2.0, 2.0), Color(1.0, 1.0, 1.0, 0.9 * a))
