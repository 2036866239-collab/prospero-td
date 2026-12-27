class_name SpriteFx
extends Sprite2D
## 一次性特效：缩放过渡 + 淡出后自动销毁。由 Fx 工具类创建。

var duration := 0.35
var base_scale := 1.0
var from_scale := 0.6
var to_scale := 1.15
var tint := Color.WHITE

var _t := 0.0

func _ready() -> void:
	z_index = 30
	scale = Vector2.ONE * base_scale * from_scale
	modulate = Color(tint.r, tint.g, tint.b, 1.0)

func _process(delta: float) -> void:
	_t += delta
	var k := clampf(_t / maxf(duration, 0.01), 0.0, 1.0)
	scale = Vector2.ONE * base_scale * lerpf(from_scale, to_scale, k)
	modulate = Color(tint.r, tint.g, tint.b, 1.0 - k)
	if k >= 1.0:
		queue_free()
