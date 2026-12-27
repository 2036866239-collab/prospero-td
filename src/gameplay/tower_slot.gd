class_name TowerSlot
extends Node2D
## 可建塔的空位。占据状态由 BuildSystem 在建造/出售时维护；本节点只负责空位的呼吸光提示。
## 常态：极淡的呼吸光（不抢背景）；鼠标悬停 / 选中：明亮呼吸光环（无十字）。

var occupied := false
var selected := false
var hovered := false
var tower: Tower = null

var _t := 0.0

func _ready() -> void:
	z_index = 2

func _process(delta: float) -> void:
	if occupied:
		return
	_t += delta
	queue_redraw()

func _draw() -> void:
	if occupied:
		return
	if selected or hovered:
		var pulse := 0.5 + 0.5 * sin(_t * 5.0)
		draw_circle(Vector2.ZERO, 52.0 + 2.0 * pulse, Color(1.0, 0.86, 0.38, 0.16 + 0.10 * pulse))
		draw_arc(Vector2.ZERO, 50.0 + 3.0 * pulse, 0.0, TAU, 48, Color(1.0, 0.9, 0.5, 0.95), 4.5, true)
	else:
		var breathe := 0.5 + 0.5 * sin(_t * 1.6)
		draw_circle(Vector2.ZERO, 44.0, Color(1.0, 0.85, 0.4, 0.05 + 0.06 * breathe))
