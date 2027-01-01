extends Control
## 主菜单：标题画面 + 开始按钮（先进入序章漫画，再到战斗）+ 难度 / 音量 / 全屏设置。

const BANNER := "res://assets/original/backgrounds/banner_title_prospero_pixel.png"

var _difficulty_buttons: Array[Button] = []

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
	vb.add_theme_constant_override("separation", 13)
	center.add_child(vb)

	var title := UiStyle.make_title_label("普罗斯佩罗之焚", 48, UiStyle.GOLD, 7)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(title)

	var sub := UiStyle.make_title_label("战锤 40K 同人塔防 · 荷鲁斯叛乱", 24, UiStyle.PARCHMENT, 4)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(sub)

	var start := Button.new()
	start.text = "第一关 · 普罗斯佩罗之焚"
	UiStyle.style_button(start, 24, "primary")
	start.custom_minimum_size = Vector2(340, 54)
	start.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	start.pressed.connect(_on_level_pressed.bind(LevelLoader.LEVEL01_ID))
	vb.add_child(start)

	var start2 := Button.new()
	start2.text = "第二关 · 巫师之星：赤色流亡"
	UiStyle.style_button(start2, 24, "primary")
	start2.custom_minimum_size = Vector2(340, 54)
	start2.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	start2.pressed.connect(_on_level_pressed.bind(LevelLoader.LEVEL02_ID))
	vb.add_child(start2)

	# 难度选择
	var diff_row := HBoxContainer.new()
	diff_row.alignment = BoxContainer.ALIGNMENT_CENTER
	diff_row.add_theme_constant_override("separation", 7)
	vb.add_child(diff_row)
	var diff_label := UiStyle.make_label("难度", 12, UiStyle.PARCHMENT)
	diff_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	diff_row.add_child(diff_label)
	_difficulty_buttons.clear()
	for i in GameSettings.DIFFICULTY_NAMES.size():
		var b := Button.new()
		b.text = String(GameSettings.DIFFICULTY_NAMES[i])
		b.pressed.connect(_on_difficulty_pressed.bind(i))
		diff_row.add_child(b)
		_difficulty_buttons.append(b)
	_refresh_difficulty_buttons()

	# 音乐 / 音效音量
	_add_volume_row(vb, "音乐", GameSettings.music_volume, _on_music_volume_changed)
	_add_volume_row(vb, "音效", GameSettings.sfx_volume, _on_sfx_volume_changed)

	var fullscreen := Button.new()
	fullscreen.text = "全屏 / 窗口 (F11)"
	UiStyle.style_button(fullscreen, 12)
	fullscreen.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	fullscreen.pressed.connect(func(): GameSettings.toggle_fullscreen())
	vb.add_child(fullscreen)

	var footer := UiStyle.make_label(
			"非官方同人作品（Unofficial fan-made content, not affiliated with Games Workshop）· 仅供学习交流",
			12, UiStyle.DIM)
	footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(footer)
	footer.position = Vector2(0, 720 - 29)
	footer.size = Vector2(1280, 21)

func _on_level_pressed(level_id: StringName) -> void:
	LevelLoader.selected_level = level_id
	get_tree().change_scene_to_file("res://scenes/prologue.tscn")

func _add_volume_row(vb: VBoxContainer, title: String, initial: float, handler: Callable) -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 7)
	vb.add_child(row)
	var lbl := UiStyle.make_label(title, 12, UiStyle.PARCHMENT)
	lbl.custom_minimum_size = Vector2(38, 0)
	lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(lbl)
	var slider := HSlider.new()
	slider.min_value = 0.0
	slider.max_value = 100.0
	slider.step = 5.0
	slider.value = round(initial * 100.0)
	slider.custom_minimum_size = Vector2(160, 0)
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	slider.value_changed.connect(handler)
	row.add_child(slider)

func _on_difficulty_pressed(i: int) -> void:
	GameSettings.set_difficulty(i)
	_refresh_difficulty_buttons()

func _refresh_difficulty_buttons() -> void:
	for i in _difficulty_buttons.size():
		var variant := "primary" if i == GameSettings.difficulty else "default"
		UiStyle.style_button(_difficulty_buttons[i], 12, variant)

func _on_music_volume_changed(v: float) -> void:
	GameSettings.set_music_volume(v / 100.0)

func _on_sfx_volume_changed(v: float) -> void:
	GameSettings.set_sfx_volume(v / 100.0)
