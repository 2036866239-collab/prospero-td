class_name FloatingText
extends Node2D
## 飘字（伤害数字 / 金币 / 提示）：上浮 + 淡出后自动销毁。
## 用 SystemFont（粗体）绘制，支持中文。

static var _font_cache: Dictionary = {}

var _text := ""
var _color := Color.WHITE
var _font_size := 22
var _rise := 40.0
var _duration := 0.6
var _t := 0.0
var _font: Font
var _text_w := 0.0

static func _font_for(size: int) -> Font:
	if _font_cache.has(size):
		return _font_cache[size]
	var f := SystemFont.new()
	f.font_names = PackedStringArray([
		"Microsoft YaHei", "Microsoft YaHei UI", "SimHei",
		"Noto Sans CJK SC", "PingFang SC", "sans-serif",
	])
	f.font_weight = 700
	_font_cache[size] = f
	return f

static func spawn(parent: Node, text: String, pos: Vector2, color := Color.WHITE,
		font_size := 22, rise := 40.0, duration := 0.6) -> void:
	if parent == null:
		return
	var ft := FloatingText.new()
	ft._text = text
	ft._color = color
	ft._font_size = font_size
	ft._rise = rise
	ft._duration = duration
	ft._font = _font_for(font_size)
	ft._text_w = ft._font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	ft.position = pos
	ft.z_index = 34
	parent.add_child(ft)

func _process(delta: float) -> void:
	_t += delta
	if _t >= _duration:
		queue_free()
		return
	position.y -= _rise * delta / maxf(_duration, 0.01)
	queue_redraw()

func _draw() -> void:
	var k := clampf(_t / maxf(_duration, 0.01), 0.0, 1.0)
	var a := 1.0 - k * k
	var pop := 0.72 + 0.28 * minf(_t / 0.1, 1.0)   # 冒出来时略微放大
	var p := Vector2(-_text_w * 0.5, 0.0) * pop
	var fs := int(round(_font_size * pop))
	draw_string(_font, p + Vector2(2, 2), _text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0.0, 0.0, 0.0, 0.85 * a))
	draw_string(_font, p, _text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(_color.r, _color.g, _color.b, a))
