class_name OpeningDialogue
extends CanvasLayer
## 第一关开场剧情对话：千子连长·阿里曼鼓舞守军。
## 一次显示一句，点击对话框（或按空格/回车）进入下一句；结束后发出 finished。

signal finished

const VIEW_SIZE := Vector2(1280, 720)
const PORTRAIT := "res://assets/original/ui/hero_portrait.png"
const SPEAKER := "千子连长 · 阿里曼"

const LINES: Array[String] = [
	"原体大人……已经无心守城了。",
	"他不愿再看兄弟相残。那颗心，早就跟着普罗斯佩罗一起碎了。",
	"大人不忍举起的手，不该由我们来勉强。",
	"可城还在烧，百姓还在等。这一仗，由我们来打。",
	"弟兄们，握紧武器——不为胜负，只为守住身后的家。",
	"千子，随我守城，一步不退！",
]

var _index := 0
var _text_label: Label
var _hint_label: Label
var _panel: PanelContainer


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS

	var root := Control.new()
	root.theme = UiStyle.make_theme()
	UiStyle.apply_ui_root(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(root)

	# 半透明压暗层，屏蔽底层 HUD 的鼠标点击
	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.03, 0.05, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.gui_input.connect(_on_click)
	root.add_child(dim)

	_panel = UiStyle.make_panel(14)
	_panel.custom_minimum_size = Vector2(1040, 168)
	_panel.position = Vector2((VIEW_SIZE.x - 1040.0) * 0.5, 414.0)
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.gui_input.connect(_on_click)
	root.add_child(_panel)

	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 14)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(hb)

	var portrait := TextureRect.new()
	portrait.texture = load(PORTRAIT)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	portrait.custom_minimum_size = Vector2(112, 112)
	portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(portrait)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(vb)

	var name_l := UiStyle.make_label(SPEAKER, 20, UiStyle.GOLD)
	name_l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(name_l)

	_text_label = UiStyle.make_label("", 20, UiStyle.PARCHMENT)
	_text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text_label.custom_minimum_size = Vector2(840, 88)
	_text_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(_text_label)

	_hint_label = UiStyle.make_label("点击对话框继续 ▸", 12, UiStyle.GOLD)
	_hint_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hint_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(_hint_label)

	_show_line()


func _show_line() -> void:
	_text_label.text = LINES[_index]
	_hint_label.text = ("点击对话框继续  %d/%d  ▸" % [_index + 1, LINES.size()]) \
		if _index < LINES.size() - 1 else ("点击对话框进入战斗  %d/%d  ▸" % [_index + 1, LINES.size()])


func _advance() -> void:
	_index += 1
	if _index >= LINES.size():
		finished.emit()
		queue_free()
		return
	_show_line()


func _on_click(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).pressed \
			and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		_advance()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if key == KEY_SPACE or key == KEY_ENTER:
			_advance()
