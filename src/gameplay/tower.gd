class_name Tower
extends Node2D
## 塔基类：等级与冷却、索敌、升级、范围圈、点击命中、冰封/解冻、攻速减益、负面状态表现。
## 子类只需重写 _fire(target, stats) 实现各自攻击方式（由 Feel.fire_frame 在开火帧回调）。
## 默认索敌：射程内"最靠近终点"（progress 最大）的敌人；可切换为最强（当前生命最高）或最近。
## 攻速修正来源：灰猎手对射（apply_rate_debuff）、符文祭司反灵能光环、鲁斯冰霜光环（读 EnemyData.aura_*）。

const SELL_REFUND_RATE := 0.7
const THAW_CLICKS_NEEDED := 5
const PICK_BASE_RADIUS := 46.0
const FROZEN_TINT := Color(0.55, 0.8, 1.0, 0.92)
const REDRAW_INTERVAL := 0.05   # 动画重绘节流（约 20fps）

enum TargetMode { FIRST, STRONGEST, CLOSEST }
const TARGET_MODE_NAMES: Array[String] = ["最前", "最强", "最近"]

static var _used_rect_cache: Dictionary = {}

var data: TowerData
var level := 0
var target_mode: int = TargetMode.FIRST
var slot: TowerSlot = null
var projectile_parent: Node2D = null   ## 由 BuildSystem 注入
var fx_parent: Node2D = null           ## 由 BuildSystem 注入
var soldier_parent: Node2D = null      ## 兵营士兵的容器（由 BuildSystem 注入）
var level_paths: Array[Path2D] = []    ## 关卡路径（兵营在路径上选集结点用）

var selected := false:
	set(value):
		selected = value
		queue_redraw()

var _cooldown := 0.0
var _sprite: Sprite2D
var _sprite_base_pos := Vector2.ZERO
var _figure: AnimatedSprite2D = null   ## 塔顶站立的千子单位（ts_gunner / ts_sorcerer）
var _figure_attack_left := 0.0
var _sel_t := 0.0
var _fx_t := 0.0
var _anim_acc := 0.0

# 不透明内容 bbox（本地坐标，命中判定 / 冰封菱形与徽标定位用）
var _sprite_rect_local := Rect2()
var _figure_rect_local := Rect2()
var _hit_rect_local := Rect2()

# 攻速减益（灰猎手对射等）：[{mult, left, source}]
var _rate_debuffs: Array[Dictionary] = []

# 冰封
var _frozen := false
var _frozen_left := 0.0
var _thaw_clicks := 0

func setup(tower_data: TowerData) -> void:
	data = tower_data
	level = 0
	_build_visual()

func _ready() -> void:
	add_to_group("towers")
	z_index = 10
	_build_figure()
	_update_content_rect()
	queue_redraw()

## 塔顶站立单位（若 TowerData.figure_anim 指定且素材存在）
func _build_figure() -> void:
	if data.figure_anim == "":
		return
	var spec: Dictionary = LevelLoader.unit_anim_spec(data.figure_anim)
	if spec.is_empty():
		return
	var sf := AnimUtil.build_frames(data.figure_anim, spec, ["idle", "attack", "hurt"])
	if sf == null:
		return
	_figure = AnimatedSprite2D.new()
	_figure.sprite_frames = sf
	_figure.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var cell: Array = spec.get("cell", [128, 128])
	var cell_w := float(maxi(int(cell[0]), 1))
	var cell_h := float(maxi(int(cell[1]), 1))
	var spec_h := float(spec.get("display_height", 96.0))
	# Q0 高清像素素材（display_height == cell 高）：运行时 scale = 1，人物 2×2 像素块与塔身对齐；
	# 旧规格（如 128 格 ts_sorcerer）仍按 figure_scale 0.86 缩放
	var q0_full := spec_h >= cell_h - 0.5
	var fh := spec_h if q0_full else spec_h * data.figure_scale
	var fscale := fh / cell_h
	_figure.scale = Vector2.ONE * fscale
	# 脚底落在站立点（figure_offset）上
	_figure.position = data.figure_offset + Vector2(0.0, -fh * 0.5)
	_figure.animation = "idle" if sf.has_animation("idle") else String(sf.get_animation_names()[0])
	_figure.play(_figure.animation)
	add_child(_figure)
	_figure_rect_local = Rect2(data.figure_offset.x - cell_w * fscale * 0.5, data.figure_offset.y - fh,
			cell_w * fscale, fh)

func _build_visual() -> void:
	if data.sprite == null:
		queue_redraw()
		return
	_sprite = Sprite2D.new()
	_sprite.texture = data.sprite
	var s := data.display_height / float(maxi(data.sprite.get_height(), 1))
	_sprite.scale = Vector2(s, s)
	# 底边略压过塔位中心，看起来是立在台座上
	_sprite_base_pos = Vector2(0, -data.display_height * 0.5 + 10.0)
	_sprite.position = _sprite_base_pos
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_sprite)
	_update_content_rect()

func stats() -> TowerLevel:
	return data.get_level(level)

func muzzle_position() -> Vector2:
	return global_position + data.muzzle_offset

func _process(delta: float) -> void:
	_fx_t += delta
	if selected:
		_sel_t += delta
	# 重绘节流：仅选中/冰封/被减速/受光环影响时按 ~20fps 重画，不做每帧无条件 queue_redraw
	if selected or _frozen or not _rate_debuffs.is_empty() or _has_aura():
		_anim_acc += delta
		if _anim_acc >= REDRAW_INTERVAL:
			_anim_acc = 0.0
			queue_redraw()
	if _figure != null and _figure_attack_left > 0.0:
		_figure_attack_left -= delta
		if _figure_attack_left <= 0.0 and _figure.animation == "attack":
			_figure.play("idle")

	var had_debuff := not _rate_debuffs.is_empty()
	for i in range(_rate_debuffs.size() - 1, -1, -1):
		_rate_debuffs[i]["left"] -= delta
		if _rate_debuffs[i]["left"] <= 0.0:
			_rate_debuffs.remove_at(i)
	if had_debuff and _rate_debuffs.is_empty():
		queue_redraw()

	if _frozen:
		_frozen_left -= delta
		if _frozen_left <= 0.0:
			_unfreeze()
		return

	var st := stats()
	if _cooldown > 0.0:
		_cooldown = maxf(_cooldown - delta * maxf(current_attack_rate(st), 0.05), 0.0)
		if _cooldown > 0.0:
			return
	var target := _acquire_target()
	if target == null:
		return
	_cooldown = 1.0
	# 先走动作前摇/开火帧，弹道与伤害在开火帧回调里发生（见 Feel.fire_frame）
	Feel.tower_begin_attack(self, target, st)

## 开火帧回调（由 Feel.tower_begin_attack 的补间触发）
func fire_frame_cb(target: Enemy, st: TowerLevel) -> void:
	Feel.fire_frame(self, target, st)

## 当前实际攻速（基础 × 减益 × 光环）。塔处于被冰封时返回 0（不参与 firing）。
func current_attack_rate(st: TowerLevel) -> float:
	var mult := 1.0
	for d in _rate_debuffs:
		mult *= float(d["mult"])
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.data.aura_radius <= 0.0:
			continue
		if e.data.aura_psychic_only and not data.is_psychic:
			continue
		if global_position.distance_to(e.global_position) <= e.data.aura_radius:
			mult *= e.data.aura_rate_mult
	return st.attack_rate * maxf(mult, 0.15)

func apply_rate_debuff(mult: float, duration: float, source := "灰猎手压制") -> void:
	_rate_debuffs.append({"mult": mult, "left": duration, "source": source})
	queue_redraw()

# ---------------------------------------------------------------- 负面状态（供绘制 / 面板）

func _aura_source() -> Enemy:
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.data.aura_radius <= 0.0:
			continue
		if e.data.aura_psychic_only and not data.is_psychic:
			continue
		if global_position.distance_to(e.global_position) <= e.data.aura_radius:
			return e
	return null

func _has_aura() -> bool:
	return _aura_source() != null

func _aura_info() -> String:
	var e := _aura_source()
	if e == null:
		return ""
	var pct := int(round((1.0 - e.data.aura_rate_mult) * 100.0))
	return "攻速 -%d%%：%s光环" % [pct, e.data.display_name]

## 面板标红的状态行（冰封 / 攻速减益 / 敌方光环，均注明来源）
func status_lines() -> Array[String]:
	var out: Array[String] = []
	if _frozen:
		out.append("冰封中：连点塔身解冻（%d / %d）" % [_thaw_clicks, THAW_CLICKS_NEEDED])
	for d in _rate_debuffs:
		var pct := int(round((1.0 - float(d["mult"])) * 100.0))
		out.append("攻速 -%d%%：%s" % [pct, String(d.get("source", "灰猎手压制"))])
	var ai := _aura_info()
	if ai != "":
		out.append(ai)
	return out

# ---------------------------------------------------------------- 冰封 / 解冻

func is_frozen() -> bool:
	return _frozen

func thaw_clicks() -> int:
	return _thaw_clicks

func freeze(duration: float) -> void:
	if _frozen:
		_frozen_left = maxf(_frozen_left, duration)
		return
	_frozen = true
	_frozen_left = duration
	_thaw_clicks = 0
	_cooldown = maxf(_cooldown, 0.5)   # 解冻后需要短暂重新瞄准
	if _sprite != null:
		_sprite.modulate = FROZEN_TINT
	if _figure != null:
		_figure.modulate = FROZEN_TINT   # 塔顶小人同步染蓝
	EventBus.tower_frozen.emit(self)
	queue_redraw()

## 玩家点击被冰封的塔：累计 5 次提前解冻
func thaw_click() -> void:
	if not _frozen:
		return
	_thaw_clicks += 1
	if _thaw_clicks >= THAW_CLICKS_NEEDED:
		_unfreeze()
		EventBus.hint_requested.emit("%s 已解冻！" % data.display_name)
	else:
		EventBus.tower_thaw_changed.emit(self)
		queue_redraw()

func _unfreeze() -> void:
	if not _frozen:
		return
	_frozen = false
	_frozen_left = 0.0
	_thaw_clicks = 0
	if _sprite != null:
		_sprite.modulate = Color.WHITE
	if _figure != null:
		_figure.modulate = Color.WHITE
	EventBus.tower_thaw_changed.emit(self)
	queue_redraw()

# ---------------------------------------------------------------- 索敌 / 开火

func cycle_target_mode() -> void:
	target_mode = (target_mode + 1) % TargetMode.size()

func _acquire_target() -> Enemy:
	var st := stats()
	var best: Enemy = null
	var best_progress := -INF
	var best_hp := -INF
	var best_dist := INF
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.data.is_flying and not st.can_hit_air:
			continue
		var dist := global_position.distance_to(e.global_position)
		if dist > st.attack_range:
			continue
		var p: float = e.progress()
		var better := false
		if best == null:
			better = true
		else:
			match target_mode:
				TargetMode.STRONGEST:
					if e.hp > best_hp:
						better = true
					elif is_equal_approx(e.hp, best_hp) and p > best_progress:
						better = true
				TargetMode.CLOSEST:
					if dist < best_dist:
						better = true
					elif is_equal_approx(dist, best_dist) and p > best_progress:
						better = true
				_:
					if p > best_progress:
						better = true
		if better:
			best = e
			best_progress = p
			best_hp = e.hp
			best_dist = dist
	return best

func _fire(_target: Enemy, _st: TowerLevel) -> void:
	pass

## 本塔的反馈主色（命中火花 / 范围环 / 重击等）
func feel_color() -> Color:
	return Feel.tower_color(data.id)

# ---------------------------------------------------------------- 升级 / 出售

func can_upgrade() -> bool:
	return level < data.max_level()

func upgrade_cost() -> int:
	return data.get_level(level + 1).cost if can_upgrade() else 0

func upgrade() -> void:
	if not can_upgrade():
		return
	level += 1
	_on_level_changed()
	queue_redraw()
	EventBus.tower_upgraded.emit(self)

func _on_level_changed() -> void:
	# 升到满级时换 _max 建筑外观（塔楼建筑素材提供时）
	if data.sprite_max != null and level >= data.max_level():
		_swap_sprite(data.sprite_max)

func _swap_sprite(tex: Texture2D) -> void:
	if _sprite == null or tex == null:
		return
	_sprite.texture = tex
	var s := data.display_height / float(maxi(tex.get_height(), 1))
	_sprite.scale = Vector2(s, s)
	_update_content_rect()

func total_invested() -> int:
	var total := data.build_cost()
	for i in range(1, level + 1):
		total += data.get_level(i).cost
	return total

func sell_value() -> int:
	return int(round(total_invested() * SELL_REFUND_RATE))

# ---------------------------------------------------------------- 内容 bbox / 输入命中

static func _used_rect_for(tex: Texture2D) -> Rect2:
	var key := tex.resource_path
	if key != "" and _used_rect_cache.has(key):
		return _used_rect_cache[key]
	var out := Rect2()
	var img := tex.get_image()
	if img != null:
		if img.is_compressed():
			img.decompress()
		var u := img.get_used_rect()
		out = Rect2(u.position, u.size)
	if key != "":
		_used_rect_cache[key] = out
	return out

## 计算塔体不透明内容 bbox（本地坐标）并入塔顶小人范围；用于点击判定与冰封/徽标定位
func _update_content_rect() -> void:
	var r := Rect2(Vector2(-data.display_height * 0.35, -data.display_height * 0.9),
			Vector2(data.display_height * 0.7, data.display_height * 0.92))
	if _sprite != null and _sprite.texture != null:
		var used := _used_rect_for(_sprite.texture)
		if used.size.x > 1.0 and used.size.y > 1.0:
			var tex := _sprite.texture
			var sc := _sprite.scale.x
			var half := Vector2(tex.get_width(), tex.get_height()) * 0.5
			var origin := _sprite_base_pos - half + Vector2(used.position) * sc
			r = Rect2(origin, Vector2(used.size) * sc)
	_sprite_rect_local = r
	_hit_rect_local = r.grow(4.0)
	if _figure != null and _figure_rect_local.size.x > 0.0:
		_hit_rect_local = _hit_rect_local.merge(_figure_rect_local.grow(4.0))

func content_top_local() -> float:
	if _sprite_rect_local.size.y > 1.0:
		return _sprite_rect_local.position.y
	return -data.display_height * 0.8

## 点击命中：基座圆 或 不透明内容 bbox（含塔顶小人；点高处枪手头也命中该塔）
func hit_test(point: Vector2) -> bool:
	if global_position.distance_to(point) <= PICK_BASE_RADIUS:
		return true
	return _hit_rect_local.has_point(point - global_position)

# ---------------------------------------------------------------- 绘制

func _draw() -> void:
	# 脚影
	draw_set_transform(Vector2(0.0, 2.0), 0.0, Vector2(1.0, 0.30))
	draw_circle(Vector2.ZERO, 60.0, Color(0.0, 0.0, 0.0, 0.25))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

	if _sprite == null:
		draw_circle(Vector2(0, -data.display_height * 0.4), 30.0, Color(0.3, 0.5, 0.8))

	if selected:
		var st := stats()
		var r := st.attack_range
		# 柔光范围：多层极淡填充（中心→边缘衰减）+ 细外圈 + 缓慢旋转的虚线圈，替代突兀的实心黄圆
		draw_circle(Vector2.ZERO, r, Color(1.0, 0.86, 0.45, 0.040))
		draw_circle(Vector2.ZERO, r * 0.72, Color(1.0, 0.86, 0.45, 0.028))
		draw_circle(Vector2.ZERO, r * 0.45, Color(1.0, 0.86, 0.45, 0.022))
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 96, Color(1.0, 0.9, 0.55, 0.28), 2.0, true)
		var seg := 42
		var rot := _sel_t * 0.35
		for i in seg:
			if i % 3 == 2:
				continue
			var a0 := rot + TAU * float(i) / float(seg)
			var a1 := a0 + TAU / float(seg) * 0.62
			draw_arc(Vector2.ZERO, r, a0, a1, 4, Color(1.0, 0.88, 0.5, 0.78), 2.6, true)
		# 选中底座光环
		draw_arc(Vector2.ZERO, 58.0, 0.0, TAU, 48, Color(1.0, 0.88, 0.4, 0.9), 3.5, true)

	var top_base := content_top_local()

	if _frozen:
		# 冰封：寒雾 + 底部冰凌刺 + 可见塔顶雪晶 + 解冻进度 5 菱形（按可见塔顶定位并夹在屏幕内）
		var h := data.display_height
		var w := h * 0.62
		draw_circle(Vector2(0, top_base + h * 0.30), h * 0.42, Color(0.62, 0.86, 1.0, 0.16))
		for i in 5:
			var bx := -w * 0.5 + w * float(i) / 4.0
			var tip := Vector2(bx + (6.0 if i % 2 == 0 else -4.0), -h * (0.30 + 0.08 * (i % 2)))
			draw_colored_polygon(PackedVector2Array([Vector2(bx - 9.0, -4.0), Vector2(bx + 9.0, -4.0), tip]), Color(0.72, 0.9, 1.0, 0.85))
			draw_polyline(PackedVector2Array([Vector2(bx - 9.0, -4.0), tip, Vector2(bx + 9.0, -4.0)]), Color(0.95, 0.99, 1.0, 0.95), 2.0, true)
		var top_y := minf(top_base - 8.0, -60.0)
		top_y = maxf(top_y, 92.0 - global_position.y)
		var top := Vector2(0.0, top_y)
		for d in 4:
			var a := float(d) * PI * 0.25
			var dv := Vector2(cos(a), sin(a)) * 13.0
			draw_line(top - dv, top + dv, Color(0.9, 0.98, 1.0, 0.9), 2.2, true)
		var dia_y := maxf(top_y - 26.0, 74.0 - global_position.y)
		for i in THAW_CLICKS_NEEDED:
			var cx := -36.0 + i * 18.0
			var col := Color(0.96, 0.99, 1.0) if i < _thaw_clicks else Color(0.2, 0.34, 0.45, 0.85)
			draw_colored_polygon(PackedVector2Array([Vector2(cx, dia_y - 7.0), Vector2(cx + 6.0, dia_y), Vector2(cx, dia_y + 7.0), Vector2(cx - 6.0, dia_y)]), col)

	# 持续负面状态表现：攻速减益（灰猎手压制：橙红）/ 敌方光环（紫）→ 底座脉冲光环 + 顶部小徽标
	var pulse := 0.5 + 0.5 * sin(_fx_t * 4.2)
	var badge_y := maxf(top_base - 22.0, 88.0 - global_position.y)
	if not _rate_debuffs.is_empty():
		draw_arc(Vector2.ZERO, 56.0 + 2.5 * pulse, 0.0, TAU, 40, Color(1.0, 0.36, 0.24, 0.30 + 0.30 * pulse), 3.2, true)
		_draw_status_badge(Vector2(36.0, badge_y), Color(1.0, 0.42, 0.28), false, pulse)
	if _has_aura():
		draw_arc(Vector2.ZERO, 62.0 + 2.5 * pulse, 0.0, TAU, 40, Color(0.72, 0.48, 1.0, 0.26 + 0.26 * pulse), 2.6, true)
		_draw_status_badge(Vector2(-36.0, badge_y), Color(0.74, 0.52, 1.0), true, pulse)

func _draw_status_badge(pos: Vector2, col: Color, is_aura: bool, pulse: float) -> void:
	draw_circle(pos, 13.5, Color(0.06, 0.04, 0.03, 0.82))
	draw_arc(pos, 12.5, 0.0, TAU, 20, Color(col.r, col.g, col.b, 0.72 + 0.28 * pulse), 2.2, true)
	if is_aura:
		draw_colored_polygon(PackedVector2Array([
			pos + Vector2(0, -6.5), pos + Vector2(5.5, 0), pos + Vector2(0, 6.5), pos + Vector2(-5.5, 0)
		]), Color(col.r, col.g, col.b, 0.95))
	else:
		draw_line(pos + Vector2(0, -6.5), pos + Vector2(0, 3.5), col, 2.4, true)
		draw_polyline(PackedVector2Array([pos + Vector2(-4.8, -1.6), pos + Vector2(0, 4.6), pos + Vector2(4.8, -1.6)]), col, 2.4, true)
