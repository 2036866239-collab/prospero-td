class_name TowerSlot
extends Node2D
## 可建塔的空位。占据状态由 BuildSystem 在建造/出售时维护；本节点只负责空位的提示。
## v2 背景整改后底图不再烘焙金色圆盘：空位提示完全由代码画（只给未占用塔位画）——
##   常态：柔光 + 旋转断续金符文环 + 反向灵能青细环 + 四向菱形刻度（呼吸脉动；不画实心黄圈、不压路径）；
##   悬停 / 选中：叠加更亮的金环脉冲；
##   已占用：不画任何东西（建塔后提示自动隐藏）。

const GOLD := Color(1.0, 0.86, 0.42)
const CYAN := Color(0.42, 0.92, 1.0)
const DARK := Color(0.10, 0.06, 0.03)

var occupied := false
var selected := false
var hovered := false
var combat_dim := false   # 战斗进行中（波次 ACTIVE）：空位圈降到 30% 透明度
var tower: Tower = null
var preview_range := 0.0:
	set(value):
		preview_range = value
		queue_redraw()

var _t := 0.0

func _ready() -> void:
	z_index = 2

func _process(delta: float) -> void:
	var active := selected or hovered
	var target_a := 1.0 if (not combat_dim or active) else 0.3
	if not is_equal_approx(modulate.a, target_a):
		modulate.a = move_toward(modulate.a, target_a, delta * 2.5)
	if occupied:
		return
	_t += delta
	queue_redraw()

func _draw() -> void:
	if occupied:
		return
	var active := selected or hovered
	if selected and preview_range > 0.0:
		draw_circle(Vector2.ZERO, preview_range, Color(GOLD, 0.07), true, -1.0, true)
		draw_arc(Vector2.ZERO, preview_range, 0.0, TAU, 96, Color(DARK, 0.6), 5.0, true)
		for i in 36:
			var a := TAU * float(i) / 36.0
			draw_arc(Vector2.ZERO, preview_range, a, a + TAU * 0.65 / 36.0, 4, GOLD, 3.0, true)
	var pulse := 0.5 + 0.5 * sin(_t * (4.6 if active else 1.9))
	var bright := 1.0 if active else 0.88
	# 1) 地面柔光（多层衰减，非实心圆）
	var glow_r := 54.0 + (3.0 if active else 1.5) * pulse
	draw_circle(Vector2.ZERO, glow_r, Color(GOLD.r, GOLD.g, GOLD.b, (0.10 if active else 0.05) + 0.05 * pulse * bright))
	draw_circle(Vector2.ZERO, glow_r * 0.70, Color(GOLD.r, GOLD.g, GOLD.b, (0.055 if active else 0.028) + 0.025 * pulse * bright))
	# 2) 外圈金色符文环：旋转断续弧 + 暗描边打底（在亮泥地上也清晰可读）
	var rot := _t * 0.26
	var seg := 12
	var r_out := 48.0 + 1.8 * pulse * bright
	for i in seg:
		if i % 3 == 2:
			continue
		var a0 := rot + TAU * float(i) / float(seg)
		var a1 := a0 + TAU / float(seg) * 0.62
		draw_arc(Vector2.ZERO, r_out, a0, a1, 6, Color(DARK.r, DARK.g, DARK.b, 0.50 * bright), 6.2, true)
		draw_arc(Vector2.ZERO, r_out, a0, a1, 6, Color(GOLD.r, GOLD.g, GOLD.b, 0.68 * bright + 0.22 * pulse), 3.2, true)
	# 3) 内圈灵能青细环：反向旋转
	var rot2 := -_t * 0.40
	var seg2 := 8
	for i in seg2:
		var b0 := rot2 + TAU * float(i) / float(seg2)
		var b1 := b0 + TAU / float(seg2) * 0.42
		draw_arc(Vector2.ZERO, 35.0, b0, b1, 5, Color(DARK.r, DARK.g, DARK.b, 0.28 * bright), 4.4, true)
		draw_arc(Vector2.ZERO, 35.0, b0, b1, 5, Color(CYAN.r, CYAN.g, CYAN.b, (0.58 if active else 0.42) + 0.22 * pulse), 2.4, true)
	# 4) 四向菱形刻度（暗边 + 青芯，像占位符文）
	for k in 4:
		var ang := -PI * 0.5 + float(k) * PI * 0.5
		var c := Vector2(cos(ang), sin(ang)) * r_out
		var s := 6.0 if active else 4.6
		draw_colored_polygon(PackedVector2Array([
			c + Vector2(0, -s - 1.4), c + Vector2(s * 0.72 + 1.2, 0), c + Vector2(0, s + 1.4), c + Vector2(-s * 0.72 - 1.2, 0)
		]), Color(DARK.r, DARK.g, DARK.b, 0.62))
		draw_colored_polygon(PackedVector2Array([
			c + Vector2(0, -s), c + Vector2(s * 0.70, 0), c + Vector2(0, s), c + Vector2(-s * 0.70, 0)
		]), Color(CYAN.r, CYAN.g, CYAN.b, 0.88 * (0.7 + 0.3 * pulse)))
	# 5) 悬停/选中：更亮的金色外环脉冲（沿用选中态视觉语言）
	if active:
		draw_arc(Vector2.ZERO, 54.0 + 3.0 * pulse, 0.0, TAU, 48, Color(1.0, 0.9, 0.5, 0.95), 4.5, true)
		draw_arc(Vector2.ZERO, 61.0 + 4.0 * pulse, 0.0, TAU, 48, Color(1.0, 0.86, 0.38, 0.32 + 0.22 * pulse), 2.0, true)
