class_name Projectile
extends Node2D
## 投射物基类。构造函数式 setup 在入树前完成初始化。
## 子类在 _process 里推进并处理命中；splash_radius 由发射方写入。

var target: Enemy = null
var damage := 0.0
var damage_type: Combat.DamageType = Combat.DamageType.PHYSICAL
var speed := 600.0
var splash_radius := 0.0
var fx_color := Color(1.0, 0.85, 0.45)   ## 命中火花/溅射着色（由发射塔按 Feel.tower_color 写入）

var _done := false
var _sprite: Sprite2D

func setup(p_damage: float, p_type: Combat.DamageType, p_speed: float, p_target, p_spawn: Vector2) -> void:
	damage = p_damage
	damage_type = p_type
	speed = p_speed
	target = p_target
	position = p_spawn

## 子类共用的贴图构建：把贴图缩放到 display_size 高度并居中
func _build_sprite(texture_path: String, display_size: float) -> void:
	z_index = 20
	if not ResourceLoader.exists(texture_path):
		queue_redraw()
		return
	var tex := load(texture_path) as Texture2D
	if tex == null:
		queue_redraw()
		return
	_sprite = Sprite2D.new()
	_sprite.texture = tex
	var s := display_size / float(maxi(maxi(tex.get_width(), tex.get_height()), 1))
	_sprite.scale = Vector2(s, s)
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_sprite)
