class_name HeroUnit
extends Node2D
## 可独立操控的英雄单位「千子连长·阿里曼」（第一关、第二关共用）。
## 动画来自 anim/ts_captain_{idle,walk,attack,hurt,cast,death}.png；
## 左键点选、右键移动/集火；两种战斗模式：近战（动力锯）/ 远程（法球），按 2 或点 HUD 切换。
## Q 灵能风暴、E 相位跃迁；阵亡 22 秒后在锚点满血复出，不判负。

const UNIT_ID := "ts_captain"
const ANIM_STATES := ["idle", "walk", "attack", "hurt", "cast", "death"]
const MOVE_SPEED := 155.0
const MOVE_ACCEL := 950.0
const MELEE_RANGE := 95.0
const MELEE_DAMAGE := 34.0
const MELEE_CD := 0.7
const RANGED_RANGE := 230.0
const RANGED_DAMAGE := 20.0
const RANGED_CD := 0.95
const MAX_HP := 260.0
const REVIVE_TIME := 22.0
const CONTACT_RANGE := 50.0
const CONTACT_DAMAGE := 14.0
const CONTACT_CD := 1.2
const Q_CD := 12.0
const Q_RADIUS := 170.0
const Q_DAMAGE := 85.0
const E_CD := 15.0
const E_DIST := 340.0
const HERO_BOUNDS := Rect2(50.0, 70.0, 2460.0, 1030.0)   ## 底部留出 HUD 区域（y >= 1120）

var anchor: Vector2
var fx_parent: Node2D
var hp := MAX_HP
var max_hp := MAX_HP
var alive := true
var selected := false
var mode := "melee"            ## "melee" 动力锯 / "ranged" 法球
var q_cd_left := 0.0
var e_cd_left := 0.0

var _anim: AnimatedSprite2D = null
var _display_h := 150.0
var _state := ""
var _facing := 1.0
var _vel := Vector2.ZERO
var _has_move_target := false
var _move_target := Vector2.ZERO
var _forced_target: Enemy = null
var _attack_left := 0.0
var _cast_left := 0.0
var _hurt_left := 0.0
var _contact_left := 0.0
var _revive_left := 0.0


func setup(p_anchor: Vector2, p_fx_parent: Node2D) -> void:
	anchor = p_anchor
	fx_parent = p_fx_parent
	position = anchor
	_build_visual()
	EventBus.hero_spawned.emit(self)
	EventBus.hero_hp_changed.emit(hp, max_hp)
	EventBus.hero_state_changed.emit(true, 0.0)
	EventBus.hero_cd_changed.emit(0.0, Q_CD, 0.0, E_CD)
	EventBus.hero_mode_changed.emit(mode)


func _build_visual() -> void:
	var spec: Dictionary = LevelLoader.unit_anim_spec(UNIT_ID)
	if spec.is_empty():
		return
	var cell: Array = spec.get("cell", [160, 160])
	_display_h = float(spec.get("display_height", 150.0))
	_anim = AnimatedSprite2D.new()
	_anim.sprite_frames = _build_sprite_frames(spec)
	_anim.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_anim.scale = Vector2.ONE * (_display_h / maxf(float(cell[1]), 1.0))
	_anim.position = Vector2(0.0, -_display_h * 0.5)
	_anim.play("idle")
	add_child(_anim)
	_state = "idle"


## 按当前模式选帧：近战只拿刀（idle/walk/attack），远程只拿法球（idle_ranged/walk_ranged/cast）
func _build_sprite_frames(spec: Dictionary) -> SpriteFrames:
	var cell: Array = spec.get("cell", [160, 160])
	var cw := int(cell[0])
	var ch := int(cell[1])
	var fps_map: Dictionary = spec.get("fps", {})
	var suffix: Dictionary
	if mode == "melee":
		suffix = {"idle": "idle", "walk": "walk", "attack": "attack", "cast": "cast", "hurt": "hurt", "death": "death"}
	else:
		suffix = {"idle": "idle_ranged", "walk": "walk_ranged", "attack": "cast", "cast": "cast", "hurt": "hurt", "death": "death"}
	var sf := SpriteFrames.new()
	if sf.has_animation("default"):
		sf.remove_animation("default")
	for state in ANIM_STATES:
		var path := "res://assets/original/anim/%s_%s.png" % [UNIT_ID, suffix[state]]
		if not ResourceLoader.exists(path):
			continue
		var tex := load(path) as Texture2D
		if tex == null:
			continue
		var count := maxi(int(round(float(tex.get_width()) / float(maxi(cw, 1)))), 1)
		sf.add_animation(state)
		sf.set_animation_speed(state, float(fps_map.get(state, 10.0)))
		sf.set_animation_loop(state, state == "idle" or state == "walk")
		for i in count:
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(i * cw, 0, cw, ch)
			sf.add_frame(state, at)
	return sf


func _refresh_anim() -> void:
	if _anim == null:
		return
	_anim.sprite_frames = _build_sprite_frames(LevelLoader.unit_anim_spec(UNIT_ID))
	var st := _state if _anim.sprite_frames.has_animation(_state) else "idle"
	_anim.play(st)
	_state = st


func _draw() -> void:
	if selected and alive:
		# 攻击范围圈（近战橙 / 远程青）
		var r := _attack_range()
		var rc := Color(1.0, 0.62, 0.28) if mode == "melee" else Color(0.35, 0.85, 1.0)
		draw_circle(Vector2.ZERO, r, Color(rc.r, rc.g, rc.b, 0.06))
		var segs := 48
		for k in range(segs):
			if k % 2 == 0:
				var a0 := TAU * float(k) / float(segs)
				var a1 := TAU * float(k + 1) / float(segs)
				draw_arc(Vector2.ZERO, r, a0, a1, 4, Color(rc.r, rc.g, rc.b, 0.55), 1.6, true)
		# 脚底选中圈
		draw_circle(Vector2(0.0, -2.0), 48.0, Color(0.35, 0.9, 1.0, 0.22))
		draw_arc(Vector2(0.0, -2.0), 41.0, 0.0, TAU, 40, Color(0.35, 0.9, 1.0, 0.9), 2.0, true)
		draw_arc(Vector2(0.0, -2.0), 41.0, 0.0, TAU, 40, Color(1.0, 0.85, 0.42, 0.75), 1.4, true)
	if not alive:
		return
	var bw := 84.0
	var bh := 8.0
	var top := -_display_h - 24.0
	draw_rect(Rect2(-bw * 0.5 - 1.0, top - 1.0, bw + 2.0, bh + 2.0), Color(0.08, 0.08, 0.11, 0.9))
	draw_rect(Rect2(-bw * 0.5, top, bw, bh), Color(0.28, 0.08, 0.1))
	var ratio := clampf(hp / maxf(max_hp, 1.0), 0.0, 1.0)
	draw_rect(Rect2(-bw * 0.5, top, bw * ratio, bh), Color(0.35, 0.82, 0.45) if ratio > 0.35 else Color(0.92, 0.35, 0.3))


## 点选命中框：覆盖整个立绘（脚底到头顶），不再只命中脚底
func hit_test(world: Vector2) -> bool:
	if not alive:
		return false
	var local := world - global_position
	return absf(local.x) <= 48.0 and local.y >= -_display_h - 12.0 and local.y <= 14.0


func _clamp_hero_pos(p: Vector2) -> Vector2:
	return Vector2(
		clampf(p.x, HERO_BOUNDS.position.x, HERO_BOUNDS.end.x),
		clampf(p.y, HERO_BOUNDS.position.y, HERO_BOUNDS.end.y),
	)


func set_selected(v: bool) -> void:
	if selected == v:
		return
	selected = v
	queue_redraw()
	EventBus.hero_selected.emit(selected)


func set_mode(m: String) -> void:
	if m != "melee" and m != "ranged":
		return
	if mode == m:
		return
	mode = m
	_refresh_anim()
	queue_redraw()
	EventBus.hero_mode_changed.emit(mode)


func toggle_mode() -> void:
	set_mode("ranged" if mode == "melee" else "melee")


func _attack_range() -> float:
	return MELEE_RANGE if mode == "melee" else RANGED_RANGE


func _play(state: String) -> void:
	if _anim == null or _state == state or not _anim.sprite_frames.has_animation(state):
		return
	_anim.play(state)
	_state = state


func set_move_target(pos: Vector2) -> void:
	if not alive:
		return
	_move_target = _clamp_hero_pos(pos)
	_has_move_target = true
	_forced_target = null


func attack_target(e: Enemy) -> void:
	if not alive or e == null or not is_instance_valid(e) or not e.is_alive():
		return
	_forced_target = e
	_has_move_target = false


func cast_q(at: Vector2) -> bool:
	if not alive or q_cd_left > 0.0:
		return false
	q_cd_left = Q_CD
	_cast_left = 0.5
	_play("cast")
	var center := _clamp_hero_pos(at)
	_face(center.x - global_position.x)
	Feel.hero_ult(center, Q_RADIUS, true)
	for e in Enemy.active:
		if is_instance_valid(e) and e.is_alive() and e.global_position.distance_to(center) <= Q_RADIUS:
			e.apply_damage(Q_DAMAGE, Combat.DamageType.ENERGY, self)
	EventBus.hero_cd_changed.emit(q_cd_left, Q_CD, e_cd_left, E_CD)
	return true


func cast_e(at: Vector2) -> bool:
	if not alive or e_cd_left > 0.0:
		return false
	e_cd_left = E_CD
	_cast_left = 0.42
	_play("cast")
	var start := global_position
	var delta_pos := at - start
	if delta_pos.length() > E_DIST:
		delta_pos = delta_pos.normalized() * E_DIST
	var dest := _clamp_hero_pos(start + delta_pos)
	_face(dest.x - start.x)
	if fx_parent != null:
		var ring_a := RingBurstFx.new()
		ring_a.setup(start, 70.0, Color(0.4, 0.9, 1.0), 0.35)
		fx_parent.add_child(ring_a)
		var ring_b := RingBurstFx.new()
		ring_b.setup(dest, 90.0, Color(0.85, 0.6, 1.0), 0.42)
		fx_parent.add_child(ring_b)
	position = dest
	_vel = Vector2.ZERO
	_has_move_target = false
	_forced_target = null
	EventBus.hero_cd_changed.emit(q_cd_left, Q_CD, e_cd_left, E_CD)
	return true


func _face(dx: float) -> void:
	if absf(dx) < 1.0:
		return
	_facing = 1.0 if dx > 0.0 else -1.0
	if _anim != null:
		_anim.flip_h = _facing < 0.0


func take_damage(amount: float) -> void:
	if not alive:
		return
	hp = maxf(0.0, hp - amount)
	EventBus.hero_hp_changed.emit(hp, max_hp)
	if hp <= 0.0:
		_die()
	else:
		_hurt_left = 0.24
		_play("hurt")


func _die() -> void:
	alive = false
	_has_move_target = false
	_forced_target = null
	_vel = Vector2.ZERO
	_revive_left = REVIVE_TIME
	_play("death")
	if _anim != null:
		_anim.modulate = Color(0.55, 0.55, 0.58)
	set_selected(false)
	Feel.hero_downed(global_position, int(REVIVE_TIME))
	EventBus.hero_state_changed.emit(false, REVIVE_TIME)
	queue_redraw()


func _revive() -> void:
	position = anchor
	hp = max_hp
	alive = true
	_attack_left = 0.0
	_cast_left = 0.0
	_hurt_left = 0.0
	_contact_left = CONTACT_CD
	_vel = Vector2.ZERO
	if _anim != null:
		_anim.modulate = Color.WHITE
	_play("idle")
	if fx_parent != null:
		var ring := RingBurstFx.new()
		ring.setup(global_position, 110.0, Color(0.35, 0.9, 1.0), 0.5)
		fx_parent.add_child(ring)
	EventBus.hero_hp_changed.emit(hp, max_hp)
	EventBus.hero_state_changed.emit(true, 0.0)
	queue_redraw()


func _find_nearest_enemy(range_px: float) -> Enemy:
	var best: Enemy = null
	var best_d := range_px
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		var d := e.global_position.distance_to(global_position)
		if d <= best_d:
			best_d = d
			best = e
	return best


func _process(delta: float) -> void:
	var cd_changed := q_cd_left > 0.0 or e_cd_left > 0.0
	q_cd_left = maxf(0.0, q_cd_left - delta)
	e_cd_left = maxf(0.0, e_cd_left - delta)
	if cd_changed or q_cd_left > 0.0 or e_cd_left > 0.0:
		EventBus.hero_cd_changed.emit(q_cd_left, Q_CD, e_cd_left, E_CD)

	if not alive:
		_revive_left -= delta
		if _revive_left <= 0.0:
			_revive()
		else:
			EventBus.hero_state_changed.emit(false, _revive_left)
		return

	_attack_left = maxf(0.0, _attack_left - delta)
	_cast_left = maxf(0.0, _cast_left - delta)
	_hurt_left = maxf(0.0, _hurt_left - delta)
	_contact_left = maxf(0.0, _contact_left - delta)

	# 贴身敌人会对英雄造成伤害
	if _contact_left <= 0.0:
		var melee := _find_nearest_enemy(CONTACT_RANGE)
		if melee != null:
			take_damage(CONTACT_DAMAGE)
			_contact_left = CONTACT_CD
			if not alive:
				return

	# 移动（带加减速的平滑手感）
	var moving := false
	var desired := Vector2.ZERO
	if _has_move_target and _cast_left <= 0.0:
		var to_target := _move_target - global_position
		var dist := to_target.length()
		if dist > 4.0:
			var speed := MOVE_SPEED
			if dist < 60.0:
				speed = MOVE_SPEED * (dist / 60.0)
			desired = to_target.normalized() * speed
		else:
			_has_move_target = false
	_vel = _vel.move_toward(desired, MOVE_ACCEL * delta)
	if _vel.length() > 2.0:
		position += _vel * delta
		_face(_vel.x)
		moving = true

	# 自动攻击 / 集火（按当前模式）
	var range_px := _attack_range()
	if _cast_left <= 0.0 and _hurt_left <= 0.0 and _attack_left <= 0.0:
		var target: Enemy = null
		if _forced_target != null and is_instance_valid(_forced_target) and _forced_target.is_alive() \
				and _forced_target.global_position.distance_to(global_position) <= range_px * 1.4:
			target = _forced_target
		else:
			_forced_target = null
			target = _find_nearest_enemy(range_px)
		if target != null:
			_face(target.global_position.x - global_position.x)
			if mode == "melee":
				_attack_left = MELEE_CD
				_play("attack")
				target.apply_damage(MELEE_DAMAGE, Combat.DamageType.PHYSICAL, self)
				Feel.hero_basic_hit(target.global_position + Vector2(0.0, -40.0), Color(1.0, 0.8, 0.45))
			else:
				_attack_left = RANGED_CD
				_play("cast")
				target.apply_damage(RANGED_DAMAGE, Combat.DamageType.ENERGY, self)
				Feel.hero_basic_hit(target.global_position + Vector2(0.0, -46.0), Color(0.42, 0.88, 1.0))
				if fx_parent != null:
					var orb := RingBurstFx.new()
					orb.setup(target.global_position + Vector2(0.0, -40.0), 34.0, Color(0.4, 0.9, 1.0), 0.28)
					fx_parent.add_child(orb)

	# 动作状态
	var atk_cd := MELEE_CD if mode == "melee" else RANGED_CD
	var atk_anim := "attack" if mode == "melee" else "cast"
	if _hurt_left > 0.0:
		_play("hurt")
	elif _cast_left > 0.0:
		_play("cast")
	elif _attack_left > atk_cd - 0.30:
		_play(atk_anim)
	elif moving:
		_play("walk")
	else:
		_play("idle")
