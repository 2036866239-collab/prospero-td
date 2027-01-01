extends Control
## 序章：5 格漫画 + 旁白（读取 assets/original/level01_design.json 的 comic 数组）。
## 逐页点击"下一页"，最后一页按钮变"进入战斗"；也支持空格/回车翻页。

const ORIGINAL_DIR := "res://assets/original/"

var _comic: Array = []
var _index := 0
var _page_tex: TextureRect
var _caption: Label
var _indicator: Label
var _next_button: Button

func _ready() -> void:
	theme = UiStyle.make_theme()
	UiStyle.apply_ui_root(self)
	AudioManager.play_music(AudioManager.BGM_PATH)
	_comic = LevelLoader.current_comic()

	var bg := ColorRect.new()
	bg.color = Color(0.045, 0.03, 0.02)
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var margin := MarginContainer.new()
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 93)
	margin.add_theme_constant_override("margin_right", 93)
	margin.add_theme_constant_override("margin_top", 26)
	margin.add_theme_constant_override("margin_bottom", 20)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 10)
	margin.add_child(vb)

	_page_tex = TextureRect.new()
	_page_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_page_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_page_tex.custom_minimum_size = Vector2(0, 457)
	_page_tex.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_page_tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(_page_tex)

	var cap_panel := UiStyle.make_panel(10)
	vb.add_child(cap_panel)
	_caption = UiStyle.make_label("", 24, UiStyle.PARCHMENT)
	_caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap_panel.add_child(_caption)

	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 11)
	vb.add_child(hb)

	_indicator = UiStyle.make_label("", 12, UiStyle.DIM)
	_indicator.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_indicator.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(_indicator)

	var skip := Button.new()
	skip.text = "跳过序章"
	UiStyle.style_button(skip, 12)
	skip.pressed.connect(_finish)
	hb.add_child(skip)

	_next_button = Button.new()
	_next_button.text = "下一页"
	UiStyle.style_button(_next_button, 12, "primary")
	_next_button.pressed.connect(_next_page)
	hb.add_child(_next_button)

	_show_page()

func _next_page() -> void:
	_index += 1
	if _index >= _comic.size():
		_finish()
		return
	_show_page()

func _show_page() -> void:
	if _comic.is_empty():
		_finish()
		return
	var entry: Dictionary = _comic[_index]
	var page_path := String(entry.get("file", ""))
	var base := ORIGINAL_DIR + page_path
	var pixel_path := base.replace(".png", "_pixel.png")
	var use_pixel := ResourceLoader.exists(pixel_path)
	_page_tex.texture = LevelLoader.tex(pixel_path if use_pixel else base)
	# 像素风新页用 NEAREST；缺失时回退旧厚涂页保持线性过滤
	_page_tex.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if use_pixel else UiStyle.texture_filter_for(page_path)
	_caption.text = String(entry.get("caption", ""))
	_indicator.text = "序章  %d / %d" % [_index + 1, _comic.size()]
	_next_button.text = "进入战斗" if _index == _comic.size() - 1 else "下一页"

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if key == KEY_SPACE or key == KEY_ENTER:
			_next_page()

func _finish() -> void:
	if LevelLoader.current_level_id() == LevelLoader.LEVEL02_ID:
		get_tree().change_scene_to_file("res://scenes/intro_video.tscn")
	else:
		get_tree().change_scene_to_file("res://scenes/game.tscn")
