class_name SpriteFx
extends Sprite2D
## 一次性像素特效：硬边贴图 + 3 档阶梯放大（定格帧感）+ 淡出后自动销毁。由 Fx 工具类创建。

var duration := 0.35
var base_scale := 1.0
var from_scale := 0.6
var to_scale := 1.15
var tint := Color.WHITE

var _t := 0.0

func _ready() -> void:
	z_index = 30
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	scale = Vector2.ONE * base_scale * from_scale
	modulate = Color(tint.r, tint.g, tint.b, 1.0)

func _process(delta: float) -> void:
	_t += delta
	var k := clampf(_t / maxf(duration, 0.01), 0.0, 1.0)
	# 像素定格感：放大分 3 档跳变，透明度连续淡出
	var step := ceili(k * 3.0) / 3.0
	scale = Vector2.ONE * base_scale * lerpf(from_scale, to_scale, step)
	modulate = Color(tint.r, tint.g, tint.b, 1.0 - k)
	if k >= 1.0:
		queue_free()
