class_name UiStyle
extends RefCounted
## 代码构建 UI 时共用的配色、字体和九宫格样式（贴图由 dev/gen_ui.py 生成到 assets/ui/，缺失时回退到 StyleBoxFlat）。

const GOLD := Color(0.98, 0.82, 0.42)
const PARCHMENT := Color(0.98, 0.94, 0.84)
const DIM := Color(0.80, 0.74, 0.62)
const DANGER := Color(1.0, 0.46, 0.38)
const PANEL_BG := Color(0.14, 0.09, 0.055, 0.9)
const PANEL_BORDER := Color(0.86, 0.66, 0.3)
const BTN_BG := Color(0.34, 0.21, 0.11)
const BTN_BG_HOVER := Color(0.46, 0.29, 0.15)
const BTN_BG_PRESSED := Color(0.25, 0.15, 0.08)
const BTN_BG_DISABLED := Color(0.19, 0.17, 0.15)

const TEX_PANEL := "res://assets/ui/panel_metal.png"
const TEX_BTN := "res://assets/ui/btn_metal.png"
const TEX_BTN_HOVER := "res://assets/ui/btn_metal_hover.png"
const TEX_BTN_PRESSED := "res://assets/ui/btn_metal_pressed.png"
const TEX_BAR_BG := "res://assets/ui/bar_bg.png"
const TEX_BAR_FILL := "res://assets/ui/bar_fill.png"

## v3：逻辑屏幕 2560×1440，但全部 UI 仍按 1792×1024 的空间搭建，再整体放大 SCREEN_SCALE 铺满。
const UI_SIZE := Vector2(1792, 1008)   # 16:9，*1.42857 正好 = 2560×1440，旧 1024 会溢出 22px
const SCREEN_SIZE := Vector2(2560, 1440)
const SCREEN_SCALE := 1.4285714

static var _theme: Theme = null
static var _fonts: Dictionary = {}

## 把 1792×1024 的 UI 根 Control 放大到 2560×1440 逻辑屏幕
static func apply_ui_root(root: Control) -> void:
	root.position = Vector2.ZERO
	root.scale = Vector2(SCREEN_SCALE, SCREEN_SCALE)
	root.size = UI_SIZE

static func _font_names() -> PackedStringArray:
	return PackedStringArray([
		"Microsoft YaHei", "Microsoft YaHei UI", "SimHei",
		"Noto Sans CJK SC", "PingFang SC", "sans-serif",
	])

## 标题/大数字用的粗体字（weight 800）
static func title_font() -> Font:
	if not _fonts.has("title"):
		var f := SystemFont.new()
		f.font_names = _font_names()
		f.font_weight = 800
		_fonts["title"] = f
	return _fonts["title"]

static func make_theme() -> Theme:
	if _theme != null:
		return _theme
	var theme := Theme.new()
	var font := SystemFont.new()
	font.font_names = _font_names()
	font.font_weight = 500
	theme.default_font = font
	theme.default_font_size = 22
	_theme = theme
	return theme

# ---------------------------------------------------------------- 面板

static func make_panel(margin := 14) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _panel_box(margin))
	return p

static func _panel_box(margin: int) -> StyleBox:
	if ResourceLoader.exists(TEX_PANEL):
		var sb := StyleBoxTexture.new()
		sb.texture = load(TEX_PANEL)
		sb.set_texture_margin_all(28.0)
		sb.set_content_margin_all(float(margin))
		return sb
	var flat := StyleBoxFlat.new()
	flat.bg_color = PANEL_BG
	flat.border_color = PANEL_BORDER
	flat.set_border_width_all(2)
	flat.set_corner_radius_all(12)
	flat.set_content_margin_all(float(margin))
	return flat

# ---------------------------------------------------------------- 文字

static func make_label(text: String, font_size := 22, color := PARCHMENT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

## 标题字：800 字重 + 粗描边（深色）
static func make_title_label(text: String, font_size := 48, color := GOLD, outline_size := 10) -> Label:
	var l := make_label(text, font_size, color)
	l.add_theme_font_override("font", title_font())
	l.add_theme_color_override("font_outline_color", Color(0.07, 0.035, 0.02))
	l.add_theme_constant_override("outline_size", outline_size)
	return l

# ---------------------------------------------------------------- 按钮

## variant: "default" | "primary"（升级等主操作，金色）| "danger"（出售，红棕）
static func style_button(b: Button, font_size := 22, variant := "default") -> void:
	b.add_theme_stylebox_override("normal", _btn_box(TEX_BTN, variant, 0))
	b.add_theme_stylebox_override("hover", _btn_box(TEX_BTN_HOVER, variant, 1))
	b.add_theme_stylebox_override("pressed", _btn_box(TEX_BTN_PRESSED, variant, 2))
	b.add_theme_stylebox_override("disabled", _btn_box(TEX_BTN, variant, 3))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.add_theme_font_size_override("font_size", font_size)
	var base_color := PARCHMENT
	if variant == "primary":
		base_color = Color(1.0, 0.93, 0.72)
	b.add_theme_color_override("font_color", base_color)
	b.add_theme_color_override("font_hover_color", Color.WHITE)
	b.add_theme_color_override("font_pressed_color", GOLD)
	b.add_theme_color_override("font_disabled_color", Color(0.58, 0.53, 0.47))

static func _btn_box(tex_path: String, variant: String, state: int) -> StyleBox:
	if ResourceLoader.exists(tex_path):
		var sb := StyleBoxTexture.new()
		sb.texture = load(tex_path)
		sb.set_texture_margin_all(15.0)
		sb.set_content_margin_all(8.0)
		sb.content_margin_left = 18.0
		sb.content_margin_right = 18.0
		var tint := Color.WHITE
		match variant:
			"primary": tint = Color(1.32, 1.1, 0.68)
			"danger": tint = Color(1.18, 0.58, 0.48)
		if state == 3:   # disabled
			tint = Color(0.55, 0.52, 0.48)
		elif state == 1 and variant == "default":
			tint = Color(1.18, 1.12, 1.0)
		elif state == 2:
			tint = tint * 0.8
		sb.modulate_color = tint
		return sb
	# 回退：纯色
	var flat := StyleBoxFlat.new()
	var bg := BTN_BG
	if state == 1:
		bg = BTN_BG_HOVER
	elif state == 2:
		bg = BTN_BG_PRESSED
	elif state == 3:
		bg = BTN_BG_DISABLED
	elif variant == "danger":
		bg = Color(0.42, 0.16, 0.12)
	elif variant == "primary":
		bg = Color(0.5, 0.34, 0.12)
	flat.bg_color = bg
	flat.border_color = GOLD if variant == "primary" else PANEL_BORDER
	flat.set_border_width_all(2)
	flat.set_corner_radius_all(10)
	flat.set_content_margin_all(8.0)
	flat.content_margin_left = 18.0
	flat.content_margin_right = 18.0
	return flat

# ---------------------------------------------------------------- 进度条

static func style_progress(bar: ProgressBar) -> void:
	if ResourceLoader.exists(TEX_BAR_BG) and ResourceLoader.exists(TEX_BAR_FILL):
		var bg := StyleBoxTexture.new()
		bg.texture = load(TEX_BAR_BG)
		bg.set_texture_margin_all(10.0)
		bg.set_content_margin_all(0.0)
		var fill := StyleBoxTexture.new()
		fill.texture = load(TEX_BAR_FILL)
		fill.set_texture_margin_all(10.0)
		fill.set_content_margin_all(0.0)
		bar.add_theme_stylebox_override("background", bg)
		bar.add_theme_stylebox_override("fill", fill)
	else:
		var bgf := StyleBoxFlat.new()
		bar.add_theme_stylebox_override("background", bgf)
		var fillf := StyleBoxFlat.new()
		fillf.bg_color = GOLD
		bar.add_theme_stylebox_override("fill", fillf)
