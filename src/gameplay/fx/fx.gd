class_name Fx
extends RefCounted
## 特效工厂。贴图不存在时静默跳过（不会因为缺素材崩溃）。

static func burst(parent: Node, texture_path: String, pos: Vector2, display_size: float,
		duration := 0.35, from_scale := 0.6, to_scale := 1.15, tint := Color.WHITE) -> void:
	if parent == null or not ResourceLoader.exists(texture_path):
		return
	var tex := load(texture_path) as Texture2D
	if tex == null:
		return
	var fx := SpriteFx.new()
	fx.texture = tex
	fx.base_scale = display_size / float(maxi(maxi(tex.get_width(), tex.get_height()), 1))
	fx.duration = duration
	fx.from_scale = from_scale
	fx.to_scale = to_scale
	fx.tint = tint
	fx.position = pos
	parent.add_child(fx)
