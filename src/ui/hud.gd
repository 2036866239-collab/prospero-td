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

const VIEW_SIZE := Vector2(1792, 1008)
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
var _rush_button: Button
var _awake_bar: ProgressBar
var _awake_value_label: Label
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
var _upgrade_button: Button
var _sell_button: Button

var _hint_panel: PanelContainer
var _toast_panel: PanelContainer
var _toast_label: Label
var _toast_tween: Tween
var _flash_rect: ColorRect
var _flash_tween: Tween
var _gold_pulse_tween: Tween
var _edge_glow: EdgeGlow
var _vignette_tween: Tween
var _boss_bar: PanelContainer
var _boss_label: Label
var _boss_tween: Tween

var _overlay: Control
var _overlay_bg: TextureRect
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
var _paused_local := false
var _prep_last_tenths := -1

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
	_build_hint()
	_build_toast()
	_build_build_bar()
	_build_tower_panel()
	_build_flash()
	_build_boss_bar()
	_build_overlay()
	_make_containers_click_through(_root)
	_connect_events()

# ---------------------------------------------------------------- 顶部

func _build_top_left() -> void:
	var panel := UiStyle.make_panel(10)
	_panel_tl = panel
	panel.position = Vector2(16, 16)
	_root.add_child(panel)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 10)
	panel.add_child(hb)

	_gold_icon = _make_icon(ICON_GOLD, 42.0)
	hb.add_child(_gold_icon)
	_gold_label = UiStyle.make_label("0", 28, UiStyle.GOLD)
	_gold_label.custom_minimum_size = Vector2(84, 0)
	hb.add_child(_gold_label)

	var spacer := Control.new()
	spacer.custom_minimum_size = Vector2(14, 0)
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(spacer)

	hb.add_child(_make_icon(ICON_GATE, 42.0))
	_gate_label = UiStyle.make_label("0", 28, UiStyle.PARCHMENT)
	_gate_label.custom_minimum_size = Vector2(66, 0)
	hb.add_child(_gate_label)

	panel.reset_size()

func _build_top_center() -> void:
	var panel := UiStyle.make_panel(10)
	_panel_tc = panel
	panel.custom_minimum_size = Vector2(470, 0)
	_root.add_child(panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 4)
	panel.add_child(vb)

	_wave_label = UiStyle.make_title_label("准备阶段", 28, UiStyle.GOLD, 8)
	_wave_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_wave_label)

	_prep_label = UiStyle.make_label("下一波即将到来", 20, UiStyle.PARCHMENT)
	_prep_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prep_label.visible = false
	vb.add_child(_prep_label)

	_rush_button = Button.new()
	_rush_button.text = "立即开战"
	UiStyle.style_button(_rush_button, 20)
	_rush_button.visible = false
	_rush_button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_rush_button.pressed.connect(func(): EventBus.next_wave_requested.emit())
	vb.add_child(_rush_button)

	# 原体觉醒条
	var awk_hb := HBoxContainer.new()
	awk_hb.alignment = BoxContainer.ALIGNMENT_CENTER
	awk_hb.add_theme_constant_override("separation", 10)
	var awk_title := UiStyle.make_label("原体之怒 · 末波触发", 20, UiStyle.PARCHMENT)
	awk_hb.add_child(awk_title)
	_awake_bar = ProgressBar.new()
	_awake_bar.custom_minimum_size = Vector2(250, 22)
	_awake_bar.show_percentage = false
	_awake_bar.min_value = 0.0
	_awake_bar.max_value = 100.0
	_awake_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_awake_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiStyle.style_progress(_awake_bar)
	awk_hb.add_child(_awake_bar)
	_awake_value_label = UiStyle.make_label("0 / 100", 19, UiStyle.GOLD)
	_awake_value_label.custom_minimum_size = Vector2(80, 0)
	awk_hb.add_child(_awake_value_label)
	vb.add_child(awk_hb)

	panel.reset_size()
	panel.position = Vector2((VIEW_SIZE.x - panel.size.x) * 0.5, 16.0)

func _build_top_right() -> void:
	var panel := UiStyle.make_panel(10)
	_panel_tr = panel
	_root.add_child(panel)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 10)
	panel.add_child(hb)

	_speed_button = Button.new()
	_speed_button.text = "速度 ×1"
	UiStyle.style_button(_speed_button, 22)
	_speed_button.pressed.connect(_on_speed_pressed)
	hb.add_child(_speed_button)

	_pause_button = Button.new()
	_pause_button.text = "暂停"
	UiStyle.style_button(_pause_button, 22)
	_pause_button.pressed.connect(_on_pause_pressed)
	hb.add_child(_pause_button)

	panel.reset_size()
	panel.position = Vector2(VIEW_SIZE.x - panel.size.x - 16.0, 16.0)

func _build_banner() -> void:
	_banner = UiStyle.make_title_label("", 46, UiStyle.GOLD, 12)
	_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_banner.position = Vector2(0, 196)
	_banner.size = Vector2(VIEW_SIZE.x, 70)
	_banner.visible = false
	_root.add_child(_banner)

func _build_subtitle() -> void:
	_subtitle = UiStyle.make_title_label("", 40, UiStyle.PARCHMENT, 12)
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.position = Vector2(0, 848)
	_subtitle.size = Vector2(VIEW_SIZE.x, 70)
	_subtitle.visible = false
	_root.add_child(_subtitle)

func _build_hint() -> void:
	var panel := UiStyle.make_panel(8)
	panel.position = Vector2(16, VIEW_SIZE.y - 46)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(panel)
	_hint_panel = panel
	var lbl := UiStyle.make_label("点击符文塔位建造 · 点击塔查看或升级 · 右键 / Esc 取消", 20, UiStyle.PARCHMENT)
	panel.add_child(lbl)
	panel.reset_size()
	panel.position = Vector2(16, VIEW_SIZE.y - panel.size.y - 14.0)

func _build_toast() -> void:
	_toast_panel = UiStyle.make_panel(9)
	_toast_panel.visible = false
	_toast_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_toast_panel)
	_toast_label = UiStyle.make_label("", 21, UiStyle.GOLD)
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
	_boss_bar = UiStyle.make_panel(14)
	_boss_bar.visible = false
	_boss_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_boss_bar)
	_boss_label = UiStyle.make_title_label("", 46, Color(1.0, 0.86, 0.5), 12)
	_boss_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_bar.add_child(_boss_label)

# ---------------------------------------------------------------- 建造栏

func _build_build_bar() -> void:
	_build_bar = UiStyle.make_panel(10)
	_build_bar.visible = false
	_root.add_child(_build_bar)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 10)
	_build_bar.add_child(hb)

	for td in Catalog.towers():
		var card := _make_tower_card(td)
		hb.add_child(card)
		_build_entries.append({"button": card, "cost": td.build_cost(), "cost_label": card.get_meta("cost_label"), "icon": card.get_meta("icon")})

	_build_bar.reset_size()
	# 靠右下角摆，避开地图中下部的塔位
	_build_bar.position = Vector2(VIEW_SIZE.x - _build_bar.size.x - 16.0, VIEW_SIZE.y - _build_bar.size.y - 16.0)

func _make_tower_card(td: TowerData) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(128, 146)
	UiStyle.style_button(b, 17)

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
	icon.custom_minimum_size = Vector2(66, 66)
	icon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(icon)

	var name_l := UiStyle.make_label(td.display_name, 17, UiStyle.PARCHMENT)
	name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(name_l)

	var role_l := UiStyle.make_label(BUILD_ROLES[td.id], 17, UiStyle.PARCHMENT)
	role_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(role_l)

	var cost_l := UiStyle.make_label("%d 金" % td.build_cost(), 17, UiStyle.GOLD)
	cost_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(cost_l)

	b.set_meta("icon", icon)
	b.set_meta("cost_label", cost_l)
	var radius := td.get_level(0).attack_range if td.id != &"barracks" else 0.0
	if td.id == &"barracks":
		b.tooltip_text = "士兵前往附近已开放的路线拦截，没有以塔位为中心的固定射程。"
	b.mouse_entered.connect(_set_build_preview.bind(radius))
	b.mouse_exited.connect(_set_build_preview.bind(0.0))
	b.pressed.connect(func(): EventBus.build_requested.emit(td))
	return b

func _set_build_preview(radius: float) -> void:
	if is_instance_valid(_selected_slot):
		_selected_slot.preview_range = radius if _build_bar.visible and not _ui_locked() else 0.0

# ---------------------------------------------------------------- 塔面板

func _build_tower_panel() -> void:
	_tower_panel = UiStyle.make_panel(12)
	_tower_panel.visible = false
	_root.add_child(_tower_panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	_tower_panel.add_child(vb)

	_tower_name_label = UiStyle.make_title_label("塔", 24, UiStyle.GOLD, 6)
	vb.add_child(_tower_name_label)

	_tower_stats_label = UiStyle.make_label("", 18, UiStyle.PARCHMENT)
	vb.add_child(_tower_stats_label)

	_tower_desc_label = UiStyle.make_label("", 18, UiStyle.PARCHMENT)
	_tower_desc_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tower_desc_label.custom_minimum_size = Vector2(340, 0)
	vb.add_child(_tower_desc_label)

	_tower_next_label = UiStyle.make_label("", 17, Color(0.68, 0.9, 1.0))
	_tower_next_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tower_next_label.custom_minimum_size = Vector2(340, 0)
	vb.add_child(_tower_next_label)

	_upgrade_button = Button.new()
	_upgrade_button.text = "升级"
	UiStyle.style_button(_upgrade_button, 20, "primary")
	_upgrade_button.pressed.connect(func(): EventBus.upgrade_requested.emit())
	vb.add_child(_upgrade_button)

	_sell_button = Button.new()
	_sell_button.text = "出售"
	UiStyle.style_button(_sell_button, 19, "danger")
	_sell_button.pressed.connect(func(): EventBus.sell_requested.emit())
	vb.add_child(_sell_button)

	_tower_panel.reset_size()
	_tower_panel.position = Vector2(VIEW_SIZE.x - _tower_panel.size.x - 16.0, 226.0)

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

	# 胜利结局插画（即梦生成；仅胜利时显示）
	_overlay_bg = TextureRect.new()
	var vic_path := "res://assets/original/backgrounds/bg_victory_prospero_pixel.png"
	if ResourceLoader.exists(vic_path):
		_overlay_bg.texture = load(vic_path)
	_overlay_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_overlay_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_overlay_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay_bg.modulate = Color(1, 1, 1, 0.0)
	_overlay.add_child(_overlay_bg)
	_overlay_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_overlay_panel = UiStyle.make_panel(34)
	center.add_child(_overlay_panel)
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 16)
	_overlay_panel.add_child(vb)

	_overlay_title = UiStyle.make_title_label("胜利！", 62, UiStyle.GOLD, 14)
	_overlay_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_overlay_title)

	_overlay_sub = UiStyle.make_label("", 26, UiStyle.PARCHMENT)
	_overlay_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_overlay_sub)

	_overlay_stats = UiStyle.make_label("", 22, UiStyle.GOLD)
	_overlay_stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_overlay_stats)

	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 18)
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
	EventBus.lane_unlocked.connect(_on_lane_unlocked)
	EventBus.awakening_changed.connect(_on_awakening_changed)
	EventBus.awakening_started.connect(_on_awakening_started)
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

## 让所有容器（PanelContainer/BoxContainer 等）不拦截鼠标：只有按钮与结算遮罩拦截，
## 这样面板下面的塔位也能点（避免"死塔位"）。
func _make_containers_click_through(n: Node) -> void:
	if n is Container:
		(n as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in n.get_children():
		_make_containers_click_through(c)

## 隐藏所有对局内 HUD（高潮演出 / 结算时用，只留字幕与结算浮层）
func _set_gameplay_hud_visible(show_hud: bool) -> void:
	for p in [_panel_tl, _panel_tc, _panel_tr, _hint_panel]:
		if p != null:
			p.visible = show_hud
	if not show_hud:
		_set_build_preview(0.0)
		_build_bar.visible = false
		_tower_panel.visible = false
		_toast_panel.visible = false
		_rush_button.visible = false
		_prep_label.visible = false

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
	_boss_bar.position = Vector2((VIEW_SIZE.x - _boss_bar.size.x) * 0.5, 296.0)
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

func _on_wave_started(index: int, total: int, title: String) -> void:
	_wave_label.text = "第 %d / %d 波" % [index + 1, total]
	_prep_label.visible = false
	_rush_button.visible = false
	_prep_last_tenths = -1
	var text := ("第 %d 波 · %s" % [index + 1, title]) if title != "" else ("第 %d 波" % (index + 1))
	_show_banner(text)

func _on_lane_unlocked(lane_name: String) -> void:
	var text := "北侧空降！新入口开启" if lane_name == "north" else "新入口开启！"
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
	_rush_button.text = "立即开战 (+%d 金)" % rush_bonus
	_rush_button.disabled = _ui_locked()

func _on_awakening_changed(value: float, max_value: float) -> void:
	_awake_bar.max_value = max_value
	_awake_bar.value = value
	_awake_value_label.text = "%d / %d" % [int(round(value)), int(round(max_value))]

func _on_awakening_started() -> void:
	_speed_button.disabled = true
	_pause_button.disabled = true
	_rush_button.visible = false
	_prep_label.visible = false
	_set_gameplay_hud_visible(false)
	_show_banner("原体之怒！", UiStyle.GOLD)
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
			_build_bar.visible = true
			_refresh_affordability()
		"tower":
			_selected_tower = target
			_build_bar.visible = false
			_refresh_tower_panel()
			_tower_panel.visible = true
		_:
			_selected_tower = null
			_build_bar.visible = false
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
	if st.soldier_hp > 0.0:
		lines.append("驻守 3 名千子战士 · 士兵生命 %d" % int(st.soldier_hp))
	if t.is_frozen():
		lines.append("【冰封】连点塔身 5 次解冻（%d / 5）" % t.thaw_clicks())
	_tower_stats_label.text = "\n".join(lines)
	_tower_desc_label.text = t.data.description

	var locked := _ui_locked()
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

func _show_toast(text: String, duration := 2.4) -> void:
	if _overlay.visible:
		return
	_toast_label.text = text
	_toast_panel.reset_size()
	_toast_panel.position = Vector2((VIEW_SIZE.x - _toast_panel.size.x) * 0.5, VIEW_SIZE.y - 170.0)
	_toast_panel.visible = true
	_toast_panel.modulate.a = 1.0
	if _toast_tween != null and _toast_tween.is_valid():
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_interval(duration)
	_toast_tween.tween_property(_toast_panel, "modulate:a", 0.0, 0.35)
	_toast_tween.tween_callback(func(): _toast_panel.visible = false)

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
	var n := 3 if ratio >= 0.8 else (2 if ratio >= 0.5 else 1)
	return "★".repeat(n) + "☆".repeat(3 - n)

func _show_end(victory: bool) -> void:
	_subtitle.visible = false
	_set_gameplay_hud_visible(false)
	_banner.visible = false
	_speed_button.disabled = true
	_pause_button.disabled = true
	if victory:
		_overlay_title.text = "原体之怒！"
		_overlay_sub.text = "普罗斯佩罗仍在燃烧。但千子逃过了灭亡。"
	else:
		_overlay_title.text = "城门失守……"
		_overlay_sub.text = "守军全灭，千子的城市陷落。"
	_overlay_stats.text = "击杀 %d · 城门耐久 %d / %d · %s" % [_kills, _gate_value, _gate_max, _stars_text()]
	if _overlay_bg != null:
		_overlay_bg.visible = victory
		_overlay_bg.modulate.a = 0.72 if victory else 0.0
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
