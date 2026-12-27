extends Control
## 主菜单：标题画面 + 开始按钮（先进入序章漫画，再到战斗）。

const BANNER := "res://assets/original/backgrounds/banner_title_prospero_pixel.png"

func _ready() -> void:
	theme = UiStyle.make_theme()
	UiStyle.apply_ui_root(self)
	AudioManager.play_music(AudioManager.BGM_PATH)

	var bg := TextureRect.new()
	if ResourceLoader.exists(BANNER):
		bg.texture = load(BANNER)
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.03, 0.02, 0.42)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 18)
	center.add_child(vb)

	var title := UiStyle.make_title_label("普罗斯佩罗之焚", 96, UiStyle.GOLD, 20)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(title)

	var sub := UiStyle.make_title_label("战锤 40K 同人塔防 · 荷鲁斯叛乱", 32, UiStyle.PARCHMENT, 10)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(sub)

	var start := Button.new()
	start.text = "开始游戏"
	UiStyle.style_button(start, 34, "primary")
	start.custom_minimum_size = Vector2(300, 76)
	start.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	start.pressed.connect(func(): get_tree().change_scene_to_file("res://scenes/prologue.tscn"))
	vb.add_child(start)

	var footer := UiStyle.make_label(
			"非官方同人作品（Unofficial fan-made content, not affiliated with Games Workshop）· 仅供学习交流",
			17, UiStyle.DIM)
	footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(footer)
	footer.position = Vector2(0, 1008 - 40)
	footer.size = Vector2(1792, 30)
