class_name Hud
extends CanvasLayer
## 顶层 HUD：金币/城门、波次与倒计时、原体觉醒条、速度/暂停、波次横幅、toast 提示、
## 建造栏（缺钱显示"还差 X 金"）、塔详情面板（主按钮升级 / 危险色出售 / 冰封提示）、
## 受击红屏、结算浮层（淡入 + 面板缩放 + 击杀/城门/星级）。
## 只通过 EventBus 收发数据，不持有系统节点引用。

## 屏幕边缘光晕（程序化：四边渐变带，外浓内淡；漏怪红晕 / 波次暗角脉冲）
class EdgeGlow extends Control:
	var glow_color := Color(1.0, 0.1, 0.05, 0.0)
	var _prev_a := 0.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func _process(_dt: float) -> void:
		var a := glow_color.a
		if a > 0.001 or _prev_a > 0.001:
			queue_redraw()
		_prev_a = a

	func _draw() -> void:
		var c := glow_color
		if c.a <= 0.001:
			return
		var w := size.x
		var h := size.y
		var bw := minf(w, h) * 0.15
		var c0 := Color(c.r, c.g, c.b, 0.0)
		draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, bw), Vector2(0, bw)]),
				PackedColorArray([c, c, c0, c0]))
		draw_polygon(PackedVector2Array([Vector2(0, h - bw), Vector2(w, h - bw), Vector2(w, h), Vector2(0, h)]),
				PackedColorArray([c0, c0, c, c]))
		draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(bw, 0), Vector2(bw, h), Vector2(0, h)]),
				PackedColorArray([c, c0, c0, c]))
		draw_polygon(PackedVector2Array([Vector2(w - bw, 0), Vector2(w, 0), Vector2(w, h), Vector2(w - bw, h)]),
				PackedColorArray([c0, c, c, c0]))

## 底部波次时间轴：每波一个圆点（已清=金实心 / 进行中=青脉冲环 / 未到=暗描边；最后一波加红色菱形 Boss 标记）
class WaveTimeline extends Control:
	var total := 0
	var cleared := 0
	var current := -1
	var _t := 0.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		if total <= 0:
			return
		var margin := 16.0
		var cy := size.y * 0.5
		var step := 0.0 if total <= 1 else (size.x - margin * 2.0) / float(total - 1)
		var pts: Array[Vector2] = []
		for i in total:
			pts.append(Vector2(size.x * 0.5 if total <= 1 else margin + step * float(i), cy))
		for i in total - 1:
			var lit := (i + 1) < cleared
			draw_line(pts[i], pts[i + 1], Color(0.98, 0.82, 0.42, 0.8) if lit else Color(0.36, 0.27, 0.18, 0.9), 3.0, true)
		var font := get_theme_font("font", "Label")
		var pulse := 0.5 + 0.5 * sin(_t * 5.0)
		for i in total:
			var p: Vector2 = pts[i]
			var digit_color := UiStyle.DIM
			if i < cleared:
				draw_circle(p, 13.0, UiStyle.GOLD)
				draw_arc(p, 13.0, 0.0, TAU, 32, Color(0.35, 0.25, 0.12, 0.9), 2.0, true)
				digit_color = Color(0.14, 0.08, 0.04)
			elif i == current:
				draw_circle(p, 13.0, Color(0.1, 0.16, 0.2))
				draw_arc(p, 14.0 + 2.0 * pulse, 0.0, TAU, 32, Color(0.42, 0.92, 1.0, 0.75 + 0.25 * pulse), 3.0, true)
				digit_color = Color(0.72, 0.96, 1.0)
			else:
				draw_circle(p, 13.0, Color(0.14, 0.09, 0.055, 0.92))
				draw_arc(p, 13.0, 0.0, TAU, 32, Color(0.5, 0.38, 0.24, 0.9), 2.0, true)
			if i == total - 1:
				var b: Vector2 = p + Vector2(0.0, -22.0)
				draw_colored_polygon(PackedVector2Array([b + Vector2(0, -5), b + Vector2(5, 0), b + Vector2(0, 5), b + Vector2(-5, 0)]), Color(1.0, 0.46, 0.38, 0.95))
			draw_string(font, p + Vector2(-10.0, 4.0), str(i + 1), HORIZONTAL_ALIGNMENT_CENTER, 20.0, 12, digit_color)

## 结局 6 页漫画：胜利后按序章版式先播放，翻完或跳过后再显示结算面板
class EndComic extends Control:
	signal finished
	const PAGES: Array[Dictionary] = [
		{"file": "res://assets/original/comic/ending_01_wolf_king_massacre.png", "caption": "马格努斯不忍兄弟相残。"},
		{"file": "res://assets/original/comic/ending_02_whispers_of_chaos.png", "caption": "邪神在诱惑马格努斯出手反抗。"},
		{"file": "res://assets/original/comic/ending_03_fallen_sons.png", "caption": "马格努斯的子嗣死伤惨重。"},
		{"file": "res://assets/original/comic/ending_04_tears_of_blood.png", "caption": "马格努斯忍无可忍。"},
		{"file": "res://assets/original/comic/ending_05_psychic_wrath.png", "caption": "马格努斯释放出灵能冲击，狼群被狠狠掀翻。"},
		{"file": "res://assets/original/comic/ending_06_charge.png", "caption": "他冲向狼王——兄弟之间，再无回头路。"},
	]
	var _index := 0
	var _tex: TextureRect
	var _caption: Label
	var _indicator: Label
	var _next: Button

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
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

		_tex = TextureRect.new()
		_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		_tex.custom_minimum_size = Vector2(0, 457)
		_tex.size_flags_vertical = Control.SIZE_EXPAND_FILL
		_tex.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
		vb.add_child(_tex)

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
		skip.text = "跳过结局"
		UiStyle.style_button(skip, 12)
		skip.pressed.connect(_finish)
		hb.add_child(skip)

		_next = Button.new()
		_next.text = "下一页"
		UiStyle.style_button(_next, 12, "primary")
		_next.pressed.connect(_next_page)
		hb.add_child(_next)

		visible = false

	func open() -> void:
		_index = 0
		visible = true
		_show_page()
		modulate.a = 0.0
		var tw := create_tween()
		tw.tween_property(self, "modulate:a", 1.0, 0.35)

	func _next_page() -> void:
		if not visible:
			return
		_index += 1
		if _index >= PAGES.size():
			_finish()
			return
		_show_page()

	func _show_page() -> void:
		var entry: Dictionary = PAGES[_index]
		var path := String(entry.get("file", ""))
		_tex.texture = load(path) if ResourceLoader.exists(path) else null
		_caption.text = String(entry.get("caption", ""))
		_indicator.text = "结局  %d / %d" % [_index + 1, PAGES.size()]
		_next.text = "进入结算" if _index == PAGES.size() - 1 else "下一页"

	func _unhandled_input(event: InputEvent) -> void:
		if not visible:
			return
		if event is InputEventKey and event.pressed and not event.echo:
			var key := (event as InputEventKey).keycode
			if key == KEY_SPACE or key == KEY_ENTER:
				_next_page()

	func _finish() -> void:
		if not visible:
			return
		visible = false
		finished.emit()

const VIEW_SIZE := Vector2(1280, 720)
const ICON_GOLD := "res://assets/original/ui/icon_gold.png"
const ICON_GATE := "res://assets/original/ui/icon_lives.png"
const ICON_RUSH := "res://assets/original/ui/icon_rush.png"
const BUILD_ROLES := {
	&"rubric_marine": "单体",
	&"sorcerer": "溅射",
	&"pyramid_nexus": "范围伤害",
	&"frost_spire": "范围减速",
	&"flame_brazier": "范围灼烧",
	&"barracks": "地面阻挡",
}

var _root: Control

var _panel_tl: PanelContainer
var _panel_tc: PanelContainer
var _panel_tr: PanelContainer
var _gold_icon: TextureRect
var _gold_label: Label
var _gate_label: Label
var _wave_label: Label
var _prep_label: Label
var _preview_label: Label
var _teach_label: Label
var _rush_button: Button
var _awake_bar: ProgressBar
var _awake_value_label: Label
var _awaken_button: Button
var _speed_button: Button
var _pause_button: Button
var _subtitle: Label
var _banner: Label
var _banner_queue: Array[Dictionary] = []
var _banner_playing := false

var _build_bar: PanelContainer
var _build_entries: Array[Dictionary] = []   # {button, cost, cost_label, icon}
var _tower_panel: PanelContainer
var _tower_name_label: Label
var _tower_stats_label: Label
var _tower_desc_label: Label
var _tower_next_label: Label
var _target_button: Button
var _reinforce_button: Button
var _upgrade_button: Button
var _sell_button: Button

var _timeline_panel: PanelContainer
var _timeline: WaveTimeline
var _timeline_status: Label

var _hero_panel: PanelContainer
var _hero_portrait: TextureRect
var _hero_hp_bar: ProgressBar
var _hero_status_label: Label
var _hero_q_button: Button
var _hero_e_button: Button
var _hero_mode_button: Button
var _hero_q_cd_label: Label
var _hero_e_cd_label: Label

var _hint_panel: PanelContainer
var _toast_panel: PanelContainer
var _toast_label: Label
var _toast_tween: Tween
var _toast_queue: Array[Dictionary] = []   # 排队中的 toast：{text, duration}
var _seen_enemy_ids: Dictionary = {}       # 已弹过特性 toast 的敌人 id
var _next_preview_text := ""
var _next_teach_text := ""
var _skip_hint: Label
var _flash_rect: ColorRect
var _flash_tween: Tween
var _gold_pulse_tween: Tween
var _edge_glow: EdgeGlow
var _vignette_tween: Tween
var _boss_bar: PanelContainer
var _boss_label: Label
var _boss_tween: Tween

var _overlay: Control
var _end_comic: EndComic
var _overlay_panel: PanelContainer
var _overlay_title: Label
var _overlay_sub: Label
var _overlay_stats: Label

var _selected_slot: TowerSlot
var _selected_tower: Tower = null
var _current_gold := 0
var _gate_value := 0
var _gate_max := 100
var _kills := 0
var _waves_cleared_count := 0
var _total_waves := 0
var _paused_local := false
var _prep_last_tenths := -1
var _tower_panel_refresh_acc := 0.0

func _process(delta: float) -> void:
	if _tower_panel == null or not _tower_panel.visible:
		return
	if not (_selected_tower is BarracksTower) or not is_instance_valid(_selected_tower):
		return
	_tower_panel_refresh_acc += delta
	if _tower_panel_refresh_acc >= 0.25:
		_tower_panel_refresh_acc = 0.0
		_refresh_tower_panel()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 10
	_root = Control.new()
	_root.theme = UiStyle.make_theme()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	UiStyle.apply_ui_root(_root)

	_build_top_left()
	_build_top_center()
	_build_top_right()
	_build_banner()
	_build_subtitle()
	_build_skip_hint()
	_build_hint()
	_build_toast()
	_build_build_bar()
	_build_timeline()
	_build_hero_panel()
	_build_tower_panel()
	_build_flash()
	_build_boss_bar()
	_build_overlay()
	_build_end_comic()
	_make_containers_click_through(_root)
	_connect_events()

# ---------------------------------------------------------------- 顶部

func _is_level2() -> bool:
	return LevelLoader.current_level_id() == LevelLoader.LEVEL02_ID

func _build_top_left() -> void:
	var panel := UiStyle.make_panel(7)
	_panel_tl = panel
	panel.position = Vector2(11, 11)
	_root.add_child(panel)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 7)
	panel.add_child(hb)

	_gold_icon = _make_icon(ICON_GOLD, 30.0)
	hb.add_child(_gold_icon)
	_gold_label = UiStyle.make_label("0", 24, UiStyle.GOLD)
	_gold_label.custom_minimum_size = Vector2(60, 0)
	hb.add_child(_gold_label)

	var spacer := Control.new()
	spacer.custom_minimum_size = Vector2(10, 0)
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(spacer)

	hb.add_child(_make_icon(ICON_GATE, 30.0))
	_gate_label = UiStyle.make_label("0", 24, UiStyle.PARCHMENT)
	_gate_label.custom_minimum_size = Vector2(47, 0)
	hb.add_child(_gate_label)

	panel.reset_size()

func _build_top_center() -> void:
	var panel := UiStyle.make_panel(7)
	_panel_tc = panel
	panel.custom_minimum_size = Vector2(420, 0)
	_root.add_child(panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 3)
	panel.add_child(vb)

	_wave_label = UiStyle.make_title_label("准备阶段", 24, UiStyle.GOLD, 3)
	_wave_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_wave_label)

	_prep_label = UiStyle.make_label("下一波即将到来", 12, UiStyle.PARCHMENT)
	_prep_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prep_label.visible = false
	vb.add_child(_prep_label)

	_preview_label = UiStyle.make_label("", 12, UiStyle.PARCHMENT)
	_preview_label.visible = false
	_preview_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_preview_label.custom_minimum_size.x = 400
	_preview_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_preview_label)

	_teach_label = UiStyle.make_label("", 12, UiStyle.GOLD)
	_teach_label.visible = false
	_teach_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_teach_label.custom_minimum_size.x = 400
	_teach_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_teach_label)

	_rush_button = Button.new()
	_rush_button.text = "立即开战"
	UiStyle.style_button(_rush_button, 12)
	_rush_button.visible = false
	_rush_button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_rush_button.pressed.connect(func(): EventBus.next_wave_requested.emit())
	vb.add_child(_rush_button)

	# 原体觉醒条
	var awk_hb := HBoxContainer.new()
	awk_hb.alignment = BoxContainer.ALIGNMENT_CENTER
	awk_hb.add_theme_constant_override("separation", 7)
	var awk_title := UiStyle.make_label("信标充能 · 末波点亮" if _is_level2() else "原体之怒 · 末波触发", 12, UiStyle.PARCHMENT)
	awk_hb.add_child(awk_title)
	_awake_bar = ProgressBar.new()
	_awake_bar.custom_minimum_size = Vector2(179, 16)
	_awake_bar.show_percentage = false
	_awake_bar.min_value = 0.0
	_awake_bar.max_value = 100.0
	_awake_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_awake_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiStyle.style_progress(_awake_bar)
	awk_hb.add_child(_awake_bar)
	_awake_value_label = UiStyle.make_label("0 / 100", 12, UiStyle.GOLD)
	_awake_value_label.custom_minimum_size = Vector2(57, 0)
	awk_hb.add_child(_awake_value_label)
	vb.add_child(awk_hb)

	_awaken_button = Button.new()
	_awaken_button.text = "原体之怒 就绪 · 点击发动"
	UiStyle.style_button(_awaken_button, 12, "primary")
	_awaken_button.visible = false
	_awaken_button.pressed.connect(_on_awaken_pressed)
	vb.add_child(_awaken_button)

	panel.reset_size()
	panel.position = Vector2((VIEW_SIZE.x - panel.size.x) * 0.5, 11)

func _build_top_right() -> void:
	var panel := UiStyle.make_panel(7)
	_panel_tr = panel
	_root.add_child(panel)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 7)
	panel.add_child(hb)

	_speed_button = Button.new()
	_speed_button.text = "速度 ×1"
	UiStyle.style_button(_speed_button, 12)
	_speed_button.pressed.connect(_on_speed_pressed)
	hb.add_child(_speed_button)

	_pause_button = Button.new()
	_pause_button.text = "暂停"
	UiStyle.style_button(_pause_button, 12)
	_pause_button.pressed.connect(_on_pause_pressed)
	hb.add_child(_pause_button)

	panel.reset_size()
	panel.position = Vector2(VIEW_SIZE.x - panel.size.x - 11, 11)

func _build_banner() -> void:
	_banner = UiStyle.make_title_label("", 36, UiStyle.GOLD, 4)
	_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_banner.position = Vector2(0, 140)
	_banner.size = Vector2(VIEW_SIZE.x, 50)
	_banner.visible = false
	_root.add_child(_banner)

func _build_subtitle() -> void:
	_subtitle = UiStyle.make_title_label("", 36, UiStyle.PARCHMENT, 4)
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.position = Vector2(0, 606)
	_subtitle.size = Vector2(VIEW_SIZE.x, 50)
	_subtitle.visible = false
	_root.add_child(_subtitle)

func _build_skip_hint() -> void:
	_skip_hint = UiStyle.make_title_label("点击 / 空格 跳过", 12, UiStyle.DIM, 2)
	_skip_hint.position = Vector2(VIEW_SIZE.x - 150, VIEW_SIZE.y - 44)
	_skip_hint.visible = false
	_root.add_child(_skip_hint)

func _build_hint() -> void:
	var panel := UiStyle.make_panel(6)
	panel.position = Vector2(11, VIEW_SIZE.y - 33)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(panel)
	_hint_panel = panel
	var lbl := UiStyle.make_label("点击符文塔位建造 · 点击塔查看或升级 · 右键 / Esc 取消", 12, UiStyle.PARCHMENT)
	panel.add_child(lbl)
	panel.reset_size()
	panel.position = Vector2(11, VIEW_SIZE.y - panel.size.y - 10)

func _build_toast() -> void:
	_toast_panel = UiStyle.make_panel(6)
	_toast_panel.visible = false
	_toast_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_toast_panel)
	_toast_label = UiStyle.make_label("", 12, UiStyle.GOLD)
	_toast_panel.add_child(_toast_label)

func _build_flash() -> void:
	_flash_rect = ColorRect.new()
	_flash_rect.color = Color(0.95, 0.1, 0.05, 0.0)
	_flash_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_flash_rect)
	_flash_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_edge_glow = EdgeGlow.new()
	_root.add_child(_edge_glow)
	_edge_glow.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_edge_glow.mouse_filter = Control.MOUSE_FILTER_IGNORE

func _build_boss_bar() -> void:
	_boss_bar = UiStyle.make_panel(10)
	_boss_bar.visible = false
	_boss_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_boss_bar)
	_boss_label = UiStyle.make_title_label("", 36, Color(1.0, 0.86, 0.5), 4)
	_boss_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_bar.add_child(_boss_label)

# ---------------------------------------------------------------- 建造栏

func _build_build_bar() -> void:
	_build_bar = UiStyle.make_panel(7)
	_root.add_child(_build_bar)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 7)
	_build_bar.add_child(hb)

	for td in Catalog.towers():
		var card := _make_tower_card(td)
		hb.add_child(card)
		_build_entries.append({"button": card, "cost": td.build_cost(), "cost_label": card.get_meta("cost_label"), "icon": card.get_meta("icon")})

	_build_bar.reset_size()
	# 靠右下角摆，避开地图中下部的塔位
	_build_bar.position = Vector2(VIEW_SIZE.x - _build_bar.size.x - 11, VIEW_SIZE.y - _build_bar.size.y - 11)

func _build_timeline() -> void:
	_timeline_panel = UiStyle.make_panel(7)
	_root.add_child(_timeline_panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 2)
	_timeline_panel.add_child(vb)
	var hb := HBoxContainer.new()
	vb.add_child(hb)
	hb.add_child(UiStyle.make_label("波次时间轴", 12, UiStyle.GOLD))
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(spacer)
	_timeline_status = UiStyle.make_label("准备阶段", 12, UiStyle.PARCHMENT)
	hb.add_child(_timeline_status)
	_timeline = WaveTimeline.new()
	_timeline.custom_minimum_size = Vector2(636, 44)
	vb.add_child(_timeline)
	_timeline_panel.reset_size()
	_timeline_panel.position = Vector2(11, VIEW_SIZE.y - _build_bar.size.y - 11)
	# 波次进度已由顶部中央面板显示，底部时间轴重复且遮挡视野 → 隐藏（保留对象供波次状态逻辑）
	_timeline_panel.visible = false

func _build_hero_panel() -> void:
	_hero_panel = UiStyle.make_panel(7)
	_root.add_child(_hero_panel)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 8)
	_hero_panel.add_child(hb)

	_hero_portrait = TextureRect.new()
	_hero_portrait.texture = load("res://assets/original/ui/hero_portrait.png")
	_hero_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_hero_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_hero_portrait.custom_minimum_size = Vector2(66, 66)
	_hero_portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(_hero_portrait)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 3)
	hb.add_child(vb)

	_hero_status_label = UiStyle.make_label("千子连长 · 阿里曼", 13, UiStyle.GOLD)
	vb.add_child(_hero_status_label)

	_hero_hp_bar = ProgressBar.new()
	_hero_hp_bar.max_value = 260.0
	_hero_hp_bar.value = 260.0
	_hero_hp_bar.show_percentage = false
	_hero_hp_bar.custom_minimum_size = Vector2(164, 12)
	vb.add_child(_hero_hp_bar)

	var skills := HBoxContainer.new()
	skills.add_theme_constant_override("separation", 6)
	vb.add_child(skills)

	_hero_q_button = _make_hero_skill_button("Q", "res://assets/original/ui/hero_skill_q.png", "灵能风暴（12s）：鼠标处范围爆发 85 伤害")
	skills.add_child(_hero_q_button)
	_hero_q_cd_label = _hero_q_button.get_meta("cd_label")
	_hero_q_button.pressed.connect(func(): EventBus.hero_skill_requested.emit("q"))

	_hero_e_button = _make_hero_skill_button("E", "res://assets/original/ui/hero_skill_e.png", "相位跃迁（15s）：向鼠标瞬移最多 340 像素")
	skills.add_child(_hero_e_button)
	_hero_e_cd_label = _hero_e_button.get_meta("cd_label")
	_hero_e_button.pressed.connect(func(): EventBus.hero_skill_requested.emit("e"))

	_hero_mode_button = Button.new()
	_hero_mode_button.custom_minimum_size = Vector2(64, 34)
	UiStyle.style_button(_hero_mode_button, 12)
	_hero_mode_button.text = "近战"
	_hero_mode_button.tooltip_text = "切换战斗模式（快捷键 2）：近战动力锯 / 远程法球"
	_hero_mode_button.pressed.connect(func(): EventBus.hero_skill_requested.emit("mode"))
	skills.add_child(_hero_mode_button)

	var tip := UiStyle.make_label("左键选中 · 右键移动/集火 · Q/E 技能 · 2 切换模式", 11, UiStyle.PARCHMENT)
	vb.add_child(tip)

	_hero_panel.reset_size()
	# 贴底部 HUD 带左下角，与右侧建造栏底边对齐，不再堆叠遮挡地图
	_hero_panel.position = Vector2(11, VIEW_SIZE.y - _hero_panel.size.y - 11)

func _make_hero_skill_button(key: String, icon_path: String, tooltip: String) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(54, 34)
	UiStyle.style_button(b, 11)
	b.tooltip_text = tooltip
	var wrapper := Control.new()
	wrapper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(wrapper)
	wrapper.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var icon := TextureRect.new()
	icon.texture = load(icon_path)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.custom_minimum_size = Vector2(28, 28)
	icon.position = Vector2(3, 3)
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wrapper.add_child(icon)
	var cd := UiStyle.make_label(key, 14, UiStyle.GOLD)
	cd.position = Vector2(33, 7)
	cd.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wrapper.add_child(cd)
	b.set_meta("cd_label", cd)
	return b

func _make_tower_card(td: TowerData) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(91, 104)
	UiStyle.style_button(b, 12)

	var vb := VBoxContainer.new()
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 1)
	b.add_child(vb)
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var icon := TextureRect.new()
	icon.texture = td.sprite
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.custom_minimum_size = Vector2(47, 47)
	icon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(icon)

	var name_l := UiStyle.make_label(td.display_name, 12, UiStyle.PARCHMENT)
	name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(name_l)

	var role_l := UiStyle.make_label(BUILD_ROLES[td.id], 12, UiStyle.PARCHMENT)
	role_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(role_l)

	var cost_l := UiStyle.make_label("%d 金" % td.build_cost(), 12, UiStyle.GOLD)
	cost_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(cost_l)

	b.set_meta("icon", icon)
	b.set_meta("cost_label", cost_l)
	var radius := td.get_level(0).attack_range if td.id != &"barracks" else 0.0
	if td.id == &"barracks":
		b.tooltip_text = "士兵前往附近已开放的路线拦截，没有以塔位为中心的固定射程。"
	b.mouse_entered.connect(_set_build_preview.bind(radius))
	b.mouse_exited.connect(_set_build_preview.bind(0.0))
	b.pressed.connect(_on_build_card_pressed.bind(td))
	return b

func _on_build_card_pressed(td: TowerData) -> void:
	if _ui_locked():
		return
	if _selected_slot == null or not is_instance_valid(_selected_slot) or _selected_slot.occupied:
		_show_toast("先点击地面上的空塔位，再点这里建造")
		return
	EventBus.build_requested.emit(td)

func _set_build_preview(radius: float) -> void:
	if is_instance_valid(_selected_slot):
		_selected_slot.preview_range = radius if _build_bar.visible and not _ui_locked() else 0.0

# ---------------------------------------------------------------- 塔面板

func _build_tower_panel() -> void:
	_tower_panel = UiStyle.make_panel(9)
	_tower_panel.visible = false
	_root.add_child(_tower_panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 4)
	_tower_panel.add_child(vb)

	_tower_name_label = UiStyle.make_title_label("塔", 24, UiStyle.GOLD, 2)
	vb.add_child(_tower_name_label)

	_tower_stats_label = UiStyle.make_label("", 12, UiStyle.PARCHMENT)
	vb.add_child(_tower_stats_label)

	_tower_desc_label = UiStyle.make_label("", 12, UiStyle.PARCHMENT)
	_tower_desc_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tower_desc_label.custom_minimum_size = Vector2(243, 0)
	vb.add_child(_tower_desc_label)

	_tower_next_label = UiStyle.make_label("", 12, Color(0.68, 0.9, 1.0))
	_tower_next_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tower_next_label.custom_minimum_size = Vector2(243, 0)
	vb.add_child(_tower_next_label)

	_target_button = Button.new()
	_target_button.text = "索敌：最前"
	UiStyle.style_button(_target_button, 12)
	_target_button.pressed.connect(_on_target_mode_pressed)
	vb.add_child(_target_button)

	_reinforce_button = Button.new()
	_reinforce_button.text = "立即补员"
	UiStyle.style_button(_reinforce_button, 12)
	_reinforce_button.visible = false
	_reinforce_button.pressed.connect(_on_reinforce_pressed)
	vb.add_child(_reinforce_button)

	_upgrade_button = Button.new()
	_upgrade_button.text = "升级"
	UiStyle.style_button(_upgrade_button, 12, "primary")
	_upgrade_button.pressed.connect(func(): EventBus.upgrade_requested.emit())
	vb.add_child(_upgrade_button)

	_sell_button = Button.new()
	_sell_button.text = "出售"
	UiStyle.style_button(_sell_button, 12, "danger")
	_sell_button.pressed.connect(func(): EventBus.sell_requested.emit())
	vb.add_child(_sell_button)

	_tower_panel.reset_size()
	_tower_panel.position = Vector2(VIEW_SIZE.x - _tower_panel.size.x - 11, 161)

# ---------------------------------------------------------------- 结算浮层

func _build_overlay() -> void:
	_overlay = Control.new()
	_overlay.visible = false
	_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	_root.add_child(_overlay)
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var dim := ColorRect.new()
	dim.color = Color(0.03, 0.02, 0.02, 0.66)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_overlay.add_child(dim)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_overlay_panel = UiStyle.make_panel(24)
	center.add_child(_overlay_panel)
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 11)
	_overlay_panel.add_child(vb)

	_overlay_title = UiStyle.make_title_label("胜利！", 48, UiStyle.GOLD, 5)
	_overlay_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_overlay_title)

	_overlay_sub = UiStyle.make_label("", 24, UiStyle.PARCHMENT)
	_overlay_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_overlay_sub)

	_overlay_stats = UiStyle.make_label("", 12, UiStyle.GOLD)
	_overlay_stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_overlay_stats)

	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 13)
	vb.add_child(hb)

	var retry := Button.new()
	retry.text = "重新开始"
	UiStyle.style_button(retry, 24, "primary")
	retry.pressed.connect(_on_retry_pressed)
	hb.add_child(retry)

	var menu := Button.new()
	menu.text = "返回主菜单"
	UiStyle.style_button(menu, 24)
	menu.pressed.connect(_on_menu_pressed)
	hb.add_child(menu)

func _build_end_comic() -> void:
	_end_comic = EndComic.new()
	_root.add_child(_end_comic)
	_end_comic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_end_comic.finished.connect(_on_end_comic_finished)

func _make_icon(path: String, size_px: float) -> TextureRect:
	var tr := TextureRect.new()
	if ResourceLoader.exists(path):
		tr.texture = load(path)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(size_px, size_px)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return tr

# ---------------------------------------------------------------- 事件

func _connect_events() -> void:
	EventBus.gold_changed.connect(_on_gold_changed)
	EventBus.gate_changed.connect(_on_gate_changed)
	EventBus.wave_started.connect(_on_wave_started)
	EventBus.wave_prep_tick.connect(_on_wave_prep_tick)
	EventBus.wave_preview_ready.connect(_on_wave_preview)
	EventBus.wave_plan_ready.connect(_on_wave_plan_ready)
	EventBus.enemy_spawned.connect(_on_enemy_spawned)
	EventBus.lane_unlocked.connect(_on_lane_unlocked)
	EventBus.awakening_changed.connect(_on_awakening_changed)
	EventBus.awakening_ready.connect(_on_awakening_ready)
	EventBus.awakening_started.connect(_on_awakening_started)
	EventBus.wave_cleared.connect(_on_wave_cleared_hud)
	EventBus.cutscene_line.connect(_on_cutscene_line)
	EventBus.selection_changed.connect(_on_selection_changed)
	EventBus.tower_upgraded.connect(_on_tower_changed)
	EventBus.tower_frozen.connect(_on_tower_changed)
	EventBus.tower_thaw_changed.connect(_on_tower_changed)
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.hint_requested.connect(_on_hint_requested)
	EventBus.flash_requested.connect(_on_flash_requested)
	EventBus.vignette_requested.connect(_on_vignette_requested)
	EventBus.boss_intro_requested.connect(_on_boss_intro_requested)
	EventBus.coin_fly_finished.connect(_on_coin_fly_finished)
	EventBus.victory.connect(_on_victory)
	EventBus.defeat.connect(_on_defeat)
	EventBus.hero_hp_changed.connect(_on_hero_hp_changed)
	EventBus.hero_state_changed.connect(_on_hero_state_changed)
	EventBus.hero_cd_changed.connect(_on_hero_cd_changed)
	EventBus.hero_selected.connect(_on_hero_selected)
	EventBus.hero_mode_changed.connect(_on_hero_mode_changed)

## 让所有容器（PanelContainer/BoxContainer 等）不拦截鼠标：只有按钮与结算遮罩拦截，
## 这样面板下面的塔位也能点（避免"死塔位"）。
func _make_containers_click_through(n: Node) -> void:
	if n is Container:
		(n as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in n.get_children():
		_make_containers_click_through(c)

## 隐藏所有对局内 HUD（高潮演出 / 结算时用，只留字幕与结算浮层）
func _set_gameplay_hud_visible(show_hud: bool) -> void:
	for p in [_panel_tl, _panel_tc, _panel_tr, _hint_panel, _timeline_panel, _hero_panel]:
		if p != null:
			p.visible = show_hud
	if not show_hud:
		_set_build_preview(0.0)
		_build_bar.visible = false
		_tower_panel.visible = false
		_toast_panel.visible = false
		_toast_queue.clear()
		_rush_button.visible = false
		_prep_label.visible = false
		_preview_label.visible = false
		_teach_label.visible = false
		_awaken_button.visible = false

func _ui_locked() -> bool:
	return _paused_local or _overlay.visible or get_tree().paused

func _on_gold_changed(gold: int) -> void:
	_current_gold = gold
	_gold_label.text = str(gold)
	_refresh_affordability()

func _on_gate_changed(gate_hp: int) -> void:
	_gate_value = gate_hp
	_gate_max = maxi(_gate_max, gate_hp)
	_gate_label.text = str(gate_hp)

func _on_enemy_died(_enemy, _reward: int) -> void:
	_kills += 1

## HUD 金币图标中心（视口逻辑坐标 2560×1440；无镜头时 == 世界坐标）——击杀金币飞向这里
func gold_icon_center() -> Vector2:
	if _gold_icon == null:
		return Vector2(67.0, 67.0)
	return _gold_icon.get_global_rect().get_center()

## 全屏闪色（Feel → EventBus.flash_requested：漏怪红闪 / 重击白闪）
func _on_flash_requested(color: Color, alpha: float, duration: float) -> void:
	if _flash_tween != null and _flash_tween.is_valid():
		_flash_tween.kill()
	_flash_rect.color = Color(color.r, color.g, color.b, alpha)
	_flash_tween = create_tween()
	_flash_tween.tween_property(_flash_rect, "color:a", 0.0, maxf(duration, 0.02))

## 屏幕边缘光晕（漏怪红晕 / 波次暗角脉冲）
func _on_vignette_requested(color: Color, alpha: float, duration: float) -> void:
	if _vignette_tween != null and _vignette_tween.is_valid():
		_vignette_tween.kill()
	_edge_glow.glow_color = Color(color.r, color.g, color.b, alpha)
	_vignette_tween = create_tween()
	_vignette_tween.tween_property(_edge_glow, "glow_color:a", 0.0, maxf(duration, 0.05))

func _on_boss_intro_requested(title: String) -> void:
	if _overlay.visible:
		return
	_boss_label.text = title
	_boss_bar.reset_size()
	_boss_bar.position = Vector2((VIEW_SIZE.x - _boss_bar.size.x) * 0.5, 211)
	_boss_bar.visible = true
	_boss_bar.modulate.a = 0.0
	if _boss_tween != null and _boss_tween.is_valid():
		_boss_tween.kill()
	_boss_tween = create_tween()
	_boss_tween.tween_property(_boss_bar, "modulate:a", 1.0, 0.18)
	_boss_tween.tween_interval(1.8)
	_boss_tween.tween_property(_boss_bar, "modulate:a", 0.0, 0.3)
	_boss_tween.tween_callback(_hide_boss_bar)

func _hide_boss_bar() -> void:
	_boss_bar.visible = false

## 击杀金币飞到金币位：图标与数字弹一下
func _on_coin_fly_finished() -> void:
	if _gold_icon == null or _gold_label == null:
		return
	if _gold_pulse_tween != null and _gold_pulse_tween.is_valid():
		_gold_pulse_tween.kill()
	_gold_icon.pivot_offset = _gold_icon.size * 0.5
	_gold_label.pivot_offset = _gold_label.size * 0.5
	_gold_icon.scale = Vector2(1.28, 1.28)
	_gold_label.scale = Vector2(1.12, 1.12)
	_gold_pulse_tween = create_tween()
	_gold_pulse_tween.set_parallel(true)
	_gold_pulse_tween.tween_property(_gold_icon, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_gold_pulse_tween.tween_property(_gold_label, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _on_wave_plan_ready(total: int) -> void:
	_timeline.total = maxi(_timeline.total, total)
	_refresh_timeline_status()

func _refresh_timeline_status() -> void:
	if _timeline.total <= 0:
		_timeline_status.text = "准备阶段"
	elif _timeline.current >= 0:
		_timeline_status.text = "第 %d / %d 波进行中" % [_timeline.current + 1, _timeline.total]
	else:
		_timeline_status.text = "准备阶段 · 已清 %d / %d 波" % [_timeline.cleared, _timeline.total]

func _on_wave_started(index: int, total: int, title: String) -> void:
	_total_waves = total
	_timeline.total = maxi(_timeline.total, total)
	_timeline.current = index
	_refresh_timeline_status()
	_wave_label.text = "第 %d / %d 波" % [index + 1, total]
	_prep_label.visible = false
	_preview_label.visible = false
	_teach_label.visible = false
	_rush_button.visible = false
	_prep_last_tenths = -1
	var text := ("第 %d 波 · %s" % [index + 1, title]) if title != "" else ("第 %d 波" % (index + 1))
	_show_banner(text)

func _on_wave_cleared_hud(index: int) -> void:
	_waves_cleared_count = maxi(_waves_cleared_count, index + 1)
	_timeline.cleared = _waves_cleared_count
	_timeline.current = -1
	_refresh_timeline_status()

func _on_lane_unlocked(lane_name: String) -> void:
	var text := "新入口开启！"
	if lane_name == "north":
		text = "北侧空降！新入口开启"
	elif lane_name == "east":
		text = "东侧裂隙！新入口开启"
	_show_banner(text, UiStyle.DANGER)

func _on_wave_prep_tick(seconds_left: float, rush_bonus: int) -> void:
	if _overlay.visible:
		return
	var tenths := int(round(seconds_left * 10.0))
	if tenths == _prep_last_tenths:
		return
	_prep_last_tenths = tenths
	_prep_label.visible = true
	_rush_button.visible = true
	_prep_label.text = "下一波 %0.1f 秒后到达" % seconds_left
	_rush_button.text = ("立即开战 (+%d 金)" % rush_bonus) if rush_bonus > 0 else "立即开战"
	_rush_button.disabled = _ui_locked()
	_refresh_preview_labels()

func _on_wave_preview(_index: int, preview: String, teach: String) -> void:
	_next_preview_text = preview
	_next_teach_text = teach
	if _prep_label.visible:
		_refresh_preview_labels()

func _refresh_preview_labels() -> void:
	_preview_label.text = "下一波：%s" % _next_preview_text
	_preview_label.visible = _next_preview_text != ""
	_teach_label.text = "提示：%s" % _next_teach_text
	_teach_label.visible = _next_teach_text != ""

## 敌人首次出现时弹特性 toast（Boss 已有登场条，跳过）
func _on_enemy_spawned(enemy) -> void:
	if enemy == null or not is_instance_valid(enemy) or enemy.data == null:
		return
	var data: EnemyData = enemy.data
	if data.is_boss:
		return
	if _seen_enemy_ids.has(data.id):
		return
	_seen_enemy_ids[data.id] = true
	if data.trait_text == "":
		return
	_show_toast("%s：%s" % [data.display_name, data.trait_text], 4.5, true)

func _on_awakening_changed(value: float, max_value: float) -> void:
	_awake_bar.max_value = max_value
	_awake_bar.value = value
	_awake_value_label.text = "%d / %d" % [int(round(value)), int(round(max_value))]

func _on_awakening_ready() -> void:
	if _is_level2():
		return
	_awaken_button.visible = true
	_awaken_button.disabled = _ui_locked()
	_show_toast("觉醒已满：可点击「发动原体之怒」提前收尾，但没打完 8 波只能拿 2 星", 4.5, true)

func _on_awaken_pressed() -> void:
	EventBus.awakening_trigger_requested.emit()

func _on_awakening_started() -> void:
	_speed_button.disabled = true
	_pause_button.disabled = true
	_rush_button.visible = false
	_awaken_button.visible = false
	_prep_label.visible = false
	_preview_label.visible = false
	_teach_label.visible = false
	_set_gameplay_hud_visible(false)
	_skip_hint.visible = true
	_show_banner("信标亮起！" if _is_level2() else "原体之怒！", UiStyle.GOLD)
	_refresh_affordability()

func _on_cutscene_line(text: String) -> void:
	_subtitle.text = text
	_subtitle.visible = true
	_subtitle.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(_subtitle, "modulate:a", 1.0, 0.22)

func _on_selection_changed(kind: String, target) -> void:
	_set_build_preview(0.0)
	_selected_slot = target as TowerSlot
	match kind:
		"slot":
			_selected_tower = null
			_tower_panel.visible = false
			_refresh_affordability()
		"tower":
			_selected_tower = target
			_refresh_tower_panel()
			_tower_panel.visible = true
		_:
			_selected_tower = null
			_tower_panel.visible = false

func _on_tower_changed(tower) -> void:
	if tower == _selected_tower:
		_refresh_tower_panel()

func _on_hint_requested(text: String) -> void:
	_show_toast(text)

func _refresh_affordability() -> void:
	var locked := _ui_locked()
	for entry in _build_entries:
		var cost: int = entry["cost"]
		var btn: Button = entry["button"]
		var cost_label: Label = entry["cost_label"]
		var icon: TextureRect = entry["icon"]
		var afford := _current_gold >= cost
		btn.disabled = (not afford) or locked
		if afford:
			cost_label.text = "%d 金" % cost
			cost_label.add_theme_color_override("font_color", UiStyle.GOLD)
			icon.modulate = Color.WHITE
		else:
			cost_label.text = "还差 %d 金" % (cost - _current_gold)
			cost_label.add_theme_color_override("font_color", UiStyle.DANGER)
			icon.modulate = Color(0.45, 0.42, 0.40)
	if _awaken_button.visible:
		_awaken_button.disabled = locked
	if _selected_tower != null and is_instance_valid(_selected_tower):
		_refresh_tower_panel()

func _refresh_tower_panel() -> void:
	var t := _selected_tower
	if t == null or not is_instance_valid(t):
		return
	var st := t.stats()
	_tower_name_label.text = "%s  Lv.%d / %d" % [t.data.display_name, t.level + 1, t.data.max_level() + 1]

	var lines: Array[String] = []
	lines.append("伤害 %s（%s伤害）" % [_fmt_num(st.damage), Combat.type_name(st.damage_type)])
	lines.append("攻速 %.2f 次/秒" % t.current_attack_rate(st))
	var range_line := "射程 %d" % int(st.attack_range)
	if st.splash_radius > 0.0:
		range_line += " · 溅射 %d" % int(st.splash_radius)
	lines.append(range_line)
	lines.append("可对空" if st.can_hit_air else "仅对地")
	if st.slow_factor < 1.0 and st.slow_duration > 0.0:
		lines.append("减速 %d%% · %.1f 秒" % [int(round((1.0 - st.slow_factor) * 100.0)), st.slow_duration])
	if st.burn_dps > 0.0 and st.burn_duration > 0.0:
		lines.append("灼烧 %s/秒 · %.1f 秒" % [_fmt_num(st.burn_dps), st.burn_duration])
	if st.soldier_hp > 0.0 and t is BarracksTower:
		lines.append("驻守千子战士 %d/3 · 士兵生命 %d" % [(t as BarracksTower).alive_soldier_count(), int(st.soldier_hp)])
		if (t as BarracksTower).next_reinforce_seconds() > 0.0:
			lines.append("下一名补员：%.1f 秒" % (t as BarracksTower).next_reinforce_seconds())
	if t.is_frozen():
		lines.append("【冰封】连点塔身 5 次解冻（%d / 5）" % t.thaw_clicks())
	_tower_stats_label.text = "\n".join(lines)
	_tower_desc_label.text = t.data.description

	var locked := _ui_locked()
	_target_button.visible = not (t is BarracksTower)
	_target_button.text = "索敌：%s（点击切换）" % Tower.TARGET_MODE_NAMES[clampi(t.target_mode, 0, Tower.TARGET_MODE_NAMES.size() - 1)]
	_target_button.disabled = locked
	if t is BarracksTower and (t as BarracksTower).has_pending_reinforce():
		var rcost := BarracksTower.REINFORCE_GOLD_COST
		_reinforce_button.visible = true
		if _current_gold >= rcost:
			_reinforce_button.text = "立即补员 1 名（%d 金）" % rcost
			_reinforce_button.disabled = locked
		else:
			_reinforce_button.text = "立即补员 1 名 · 还差 %d 金" % (rcost - _current_gold)
			_reinforce_button.disabled = true
	else:
		_reinforce_button.visible = false
	if t.can_upgrade():
		var cost := t.upgrade_cost()
		# 下一级提升预览（只列出变化的属性）
		var ns := t.data.get_level(t.level + 1)
		var changes: Array[String] = []
		if not is_equal_approx(ns.damage, st.damage):
			changes.append("伤害 %s→%s" % [_fmt_num(st.damage), _fmt_num(ns.damage)])
		if not is_equal_approx(ns.attack_rate, st.attack_rate):
			changes.append("攻速 %.2f→%.2f" % [st.attack_rate, ns.attack_rate])
		if not is_equal_approx(ns.attack_range, st.attack_range):
			changes.append("射程 %d→%d" % [int(st.attack_range), int(ns.attack_range)])
		if ns.splash_radius > 0.0 and not is_equal_approx(ns.splash_radius, st.splash_radius):
			changes.append("溅射 %d→%d" % [int(st.splash_radius), int(ns.splash_radius)])
		if ns.slow_duration > 0.0 and (not is_equal_approx(ns.slow_factor, st.slow_factor) or not is_equal_approx(ns.slow_duration, st.slow_duration)):
			changes.append("减速 %d%%/%.1fs→%d%%/%.1fs" % [int(round((1.0 - st.slow_factor) * 100.0)), st.slow_duration, int(round((1.0 - ns.slow_factor) * 100.0)), ns.slow_duration])
		if ns.burn_dps > 0.0 and (not is_equal_approx(ns.burn_dps, st.burn_dps) or not is_equal_approx(ns.burn_duration, st.burn_duration)):
			changes.append("灼烧 %s/秒→%s/秒" % [_fmt_num(st.burn_dps), _fmt_num(ns.burn_dps)])
		if ns.soldier_hp > 0.0 and not is_equal_approx(ns.soldier_hp, st.soldier_hp):
			changes.append("士兵生命 %d→%d" % [int(st.soldier_hp), int(ns.soldier_hp)])
		_tower_next_label.text = "下一级提升：" + ("，".join(changes) if not changes.is_empty() else "属性增强")
		if _current_gold >= cost:
			_upgrade_button.text = "升级到 Lv.%d（%d 金）" % [t.level + 2, cost]
			_upgrade_button.disabled = locked
		else:
			_upgrade_button.text = "升级到 Lv.%d · 还差 %d 金" % [t.level + 2, cost - _current_gold]
			_upgrade_button.disabled = true
	else:
		_tower_next_label.text = "已达最高等级"
		_upgrade_button.text = "已满级"
		_upgrade_button.disabled = true
	_sell_button.text = "出售（+%d 金）" % t.sell_value()
	_sell_button.disabled = locked

# ---------------------------------------------------------------- 横幅 / toast / 红屏

func _show_banner(text: String, color := UiStyle.GOLD) -> void:
	_banner_queue.append({"text": text, "color": color})
	if not _banner_playing:
		_play_banner_queue()

func _play_banner_queue() -> void:
	_banner_playing = true
	while not _banner_queue.is_empty():
		var item: Dictionary = _banner_queue.pop_front()
		_banner.text = String(item["text"])
		_banner.add_theme_color_override("font_color", item["color"])
		_banner.visible = true
		_banner.modulate.a = 0.0
		var tw_in := create_tween().set_ignore_time_scale(true)
		tw_in.tween_property(_banner, "modulate:a", 1.0, 0.18)
		await get_tree().create_timer(1.05, true, false, true).timeout
		var tw_out := create_tween().set_ignore_time_scale(true)
		tw_out.tween_property(_banner, "modulate:a", 0.0, 0.25)
		await tw_out.finished
		_banner.visible = false
	_banner_playing = false

func _show_toast(text: String, duration := 2.4, queue_if_busy := false) -> void:
	if _overlay.visible:
		return
	if queue_if_busy and _toast_panel.visible:
		_toast_queue.append({"text": text, "duration": duration})
		return
	_toast_label.text = text
	_toast_panel.reset_size()
	var band_top := VIEW_SIZE.y - _build_bar.size.y - 11
	_toast_panel.position = Vector2((VIEW_SIZE.x - _toast_panel.size.x) * 0.5, band_top - _toast_panel.size.y - 8)
	_toast_panel.visible = true
	_toast_panel.modulate.a = 1.0
	if _toast_tween != null and _toast_tween.is_valid():
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_interval(duration)
	_toast_tween.tween_property(_toast_panel, "modulate:a", 0.0, 0.35)
	_toast_tween.tween_callback(_on_toast_finished)

func _on_toast_finished() -> void:
	_toast_panel.visible = false
	if not _toast_queue.is_empty():
		var item: Dictionary = _toast_queue.pop_front()
		_show_toast(String(item["text"]), float(item["duration"]))

func _flash_damage_red() -> void:
	if _flash_tween != null and _flash_tween.is_valid():
		_flash_tween.kill()
	_flash_rect.color = Color(0.95, 0.1, 0.05, 0.26)
	_flash_tween = create_tween()
	_flash_tween.tween_property(_flash_rect, "color:a", 0.0, 0.32)

# ---------------------------------------------------------------- 结算

func _on_victory() -> void:
	_show_end(true)

func _on_defeat() -> void:
	_show_end(false)

func _stars_text() -> String:
	var ratio := float(_gate_value) / float(maxi(_gate_max, 1))
	if _gate_value >= _gate_max and _total_waves > 0 and _waves_cleared_count >= _total_waves:
		return "★★★"
	if ratio >= 0.7:
		return "★★☆"
	return "★☆☆"

func _show_end(victory: bool) -> void:
	_subtitle.visible = false
	_skip_hint.visible = false
	_set_gameplay_hud_visible(false)
	_banner.visible = false
	_speed_button.disabled = true
	_pause_button.disabled = true
	var lv2 := _is_level2()
	if victory:
		if lv2:
			_overlay_title.text = "信标亮起！"
			_overlay_sub.text = "信标亮起，千子在巫师之星扎下根。只是回家的路，已永远消失。"
		else:
			_overlay_title.text = "原体之怒！"
			_overlay_sub.text = "普罗斯佩罗仍在燃烧。但千子逃过了灭亡。"
	else:
		if lv2:
			_overlay_title.text = "信标熄灭……"
			_overlay_sub.text = "信标熄灭，流亡者被困在陌生的星辰之间。"
		else:
			_overlay_title.text = "城门失守……"
			_overlay_sub.text = "守军全灭，千子的城市陷落。"
	var early_text := ""
	if victory and _total_waves > 0 and _waves_cleared_count < _total_waves:
		early_text = "（提前发动，仅清 %d / %d 波）" % [_waves_cleared_count, _total_waves]
	var hp_word := "信标耐久" if lv2 else "城门耐久"
	_overlay_stats.text = "击杀 %d · %s %d / %d · %s · 难度：%s%s" % [_kills, hp_word, _gate_value, _gate_max, _stars_text(), GameSettings.difficulty_name(), early_text]
	if victory and not lv2:
		_end_comic.open()
	else:
		_reveal_end_panel()

func _on_end_comic_finished() -> void:
	_reveal_end_panel()

func _reveal_end_panel() -> void:
	_overlay.visible = true
	_overlay.modulate.a = 0.0
	_overlay_panel.scale = Vector2(0.86, 0.86)
	await get_tree().process_frame
	_overlay_panel.pivot_offset = _overlay_panel.size * 0.5
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(_overlay, "modulate:a", 1.0, 0.35)
	tw.tween_property(_overlay_panel, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

# ---------------------------------------------------------------- 按钮

func _on_reinforce_pressed() -> void:
	EventBus.reinforce_requested.emit()

func _on_target_mode_pressed() -> void:
	if _selected_tower == null or not is_instance_valid(_selected_tower):
		return
	_selected_tower.cycle_target_mode()
	_refresh_tower_panel()

func _on_speed_pressed() -> void:
	if _overlay.visible:
		return
	# 顿帧期间 Engine.time_scale 会被压低：倍速档位读 HitStop.base_scale，避免判断错
	var next := 1.0 if HitStop.base_scale > 1.5 else 2.0
	_speed_button.text = "速度 ×%d" % int(next)
	EventBus.speed_requested.emit(next)

func _on_pause_pressed() -> void:
	if _overlay.visible:
		return
	var will_pause := not get_tree().paused
	get_tree().paused = will_pause
	_paused_local = will_pause
	_set_build_preview(0.0)
	_pause_button.text = "继续" if will_pause else "暂停"
	_refresh_affordability()
	_rush_button.disabled = _ui_locked()
	# 暂停时若当前选中着塔/塔位，面板按钮也要同步置灰
	if _selected_tower != null and is_instance_valid(_selected_tower):
		_refresh_tower_panel()

func _on_retry_pressed() -> void:
	AudioManager.stop_cue()
	get_tree().paused = false
	HitStop.reset()
	Engine.time_scale = 1.0
	get_tree().reload_current_scene()

func _on_menu_pressed() -> void:
	AudioManager.stop_cue()
	get_tree().paused = false
	HitStop.reset()
	Engine.time_scale = 1.0
	get_tree().change_scene_to_file("res://scenes/main.tscn")

func _fmt_num(v: float) -> String:
	if is_equal_approx(v, round(v)):
		return str(int(round(v)))
	return "%.1f" % v

# ---------------------------------------------------------------- 英雄面板

func _on_hero_hp_changed(hp: float, max_hp: float) -> void:
	if _hero_hp_bar == null:
		return
	_hero_hp_bar.max_value = maxf(max_hp, 1.0)
	_hero_hp_bar.value = clampf(hp, 0.0, max_hp)

func _on_hero_state_changed(alive: bool, revive_left: float) -> void:
	if _hero_status_label == null:
		return
	_hero_status_label.text = "千子连长 · 阿里曼" if alive else "阵亡 · %ds 后复出" % int(ceil(revive_left))
	_hero_q_button.disabled = not alive
	_hero_e_button.disabled = not alive
	_hero_mode_button.disabled = not alive
	_hero_portrait.modulate = Color.WHITE if alive else Color(0.45, 0.45, 0.48)

func _on_hero_cd_changed(q_left: float, q_max: float, e_left: float, e_max: float) -> void:
	if _hero_q_cd_label == null:
		return
	_hero_q_cd_label.text = "Q" if q_left <= 0.0 else "%d" % int(ceil(q_left))
	_hero_e_cd_label.text = "E" if e_left <= 0.0 else "%d" % int(ceil(e_left))
	var alive := _hero_status_label.text.begins_with("千子")
	_hero_q_button.disabled = (not alive) or q_left > 0.0
	_hero_e_button.disabled = (not alive) or e_left > 0.0

func _on_hero_selected(selected: bool) -> void:
	if _hero_portrait == null:
		return
	_hero_portrait.modulate = Color(1.15, 1.15, 1.15) if selected else Color.WHITE

func _on_hero_mode_changed(mode: String) -> void:
	if _hero_mode_button == null:
		return
	_hero_mode_button.text = "近战" if mode == "melee" else "远程"
