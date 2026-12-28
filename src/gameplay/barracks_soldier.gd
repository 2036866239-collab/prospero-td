class_name BarracksSoldier
extends Node2D
## 兵营士兵（千子战士）：守在兵营旁路径的集结点；附近有敌人就上前近战，被打倒数秒后在兵营门口重新站起。
## 动画来自 anim/ts_warrior_{idle,walk,attack,death}.png（AnimatedSprite2D）；敌人侧通过 BarracksSoldier.active 检测阻挡。

const UNIT_ID := "ts_warrior"
const MOVE_SPEED := 78.0
const MELEE_RANGE := 34.0
const BLOCK_RADIUS := 40.0
const RESPAWN_TIME := 5.0
const DEATH_ANIM_TIME := 0.5

static var active: Array[BarracksSoldier] = []

var tower: BarracksTower
var rally := Vector2.ZERO
var spawn_point := Vector2.ZERO
var hp := 100.0
var max_hp := 100.0
var damage := 14.0
var attack_rate := 1.0
var aggro_range := 130.0

var _alive := true
var _respawn_left := 0.0
var _attack_cd := 0.0
var _target: Enemy = null
var _anim: AnimatedSprite2D = null
var _display_h := 100.0
var _flash := 0.0
var _facing := 1.0
var _dead_anim_left := 0.0
var _death_anim_time := DEATH_ANIM_TIME
var _hurt_left := 0.0
var _hurt_cd := 0.0
var _pending_state := ""

func setup(p_tower: BarracksTower, p_rally: Vector2, spawn_offset: Vector2) -> void:
	tower = p_tower
	rally = p_rally
	spawn_point = p_tower.global_position + spawn_offset
	position = spawn_point
	_build_visual()
	refresh_from_tower(true)

func _build_visual() -> void:
	var spec: Dictionary = LevelLoader.unit_anim_spec(UNIT_ID)
	if spec.is_empty():
		return
	var sf := AnimUtil.build_frames(UNIT_ID, spec, ["idle", "walk", "attack", "hurt", "death"])
	if sf == null:
		return
	_display_h = float(spec.get("display_height", 100.0))
	_death_anim_time = maxf(AnimUtil.anim_duration(sf, "death"), 0.3)
	var cell: Array = spec.get("cell", [128, 128])
	var cell_h := float(cell[1])
	_anim = AnimatedSprite2D.new()
	_anim.sprite_frames = sf
	_anim.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_anim.scale = Vector2.ONE * (_display_h / maxf(cell_h, 1.0))
	_anim.position = Vector2(0.0, -_display_h * 0.5)
	var names := sf.get_animation_names()
	_anim.play("idle" if sf.has_animation("idle") else String(names[0]))
	add_child(_anim)

func _ready() -> void:
	active.append(self)
	queue_redraw()

func _exit_tree() -> void:
	active.erase(self)

## 读取兵营当前等级属性；heal_full=true 时回满血
func refresh_from_tower(heal_full := false) -> void:
	if tower == null or not is_instance_valid(tower):
		return
	var st := tower.stats()
	damage = st.damage
	attack_rate = st.attack_rate
	aggro_range = st.attack_range
	max_hp = maxf(st.soldier_hp, 1.0)
	if heal_full:
		hp = max_hp
	else:
		hp = minf(hp, max_hp)

func is_alive_unit() -> bool:
	return _alive

## 集结点变更（兵营所在支路解锁后重新指派）
func set_rally(p: Vector2) -> void:
	rally = p

func _set_anim(state: String) -> void:
	if _anim == null or not _anim.sprite_frames.has_animation(state):
		return
	if _hurt_left > 0.0 and state != "death" and state != "hurt":
		_pending_state = state
		return
	if _anim.animation == state and _anim.is_playing():
		return
	_anim.play(state)

## 受击：有 hurt 播 hurt 后回原状态；缺 hurt 回退 idle（不崩）
func _play_hurt() -> void:
	if _anim == null or not _alive or _hurt_cd > 0.0:
		return
	_hurt_cd = 0.22
	var sf := _anim.sprite_frames
	if sf.has_animation("hurt"):
		_pending_state = "idle"
		_hurt_left = maxf(AnimUtil.anim_duration(sf, "hurt"), 0.08) + 0.02
		_anim.play("hurt")
	elif sf.has_animation("idle"):
		_pending_state = "idle"
		_hurt_left = 0.12
		_anim.play("idle")

func _resume_after_hurt() -> void:
	_hurt_left = 0.0
	var next := _pending_state
	_pending_state = ""
	if next == "" or next == "hurt":
		next = "idle"
	_set_anim(next)

func _process(delta: float) -> void:
	# 兵营被冰封：士兵停手不动、阵亡复活倒计时也暂停（冰封对兵营真实生效）
	var frozen := tower != null and is_instance_valid(tower) and tower.is_frozen()
	if not _alive:
		if _dead_anim_left > 0.0 and not frozen:
			_dead_anim_left -= delta
			if _dead_anim_left <= 0.0:
				visible = false
		if not frozen:
			_respawn_left -= delta
			if _respawn_left <= 0.0:
				_revive()
		return
	if frozen:
		_set_anim("idle")
		return

	if _hurt_cd > 0.0:
		_hurt_cd -= delta
	if _hurt_left > 0.0:
		_hurt_left -= delta
		if _hurt_left <= 0.0:
			_resume_after_hurt()
	if _flash > 0.0:
		_flash -= delta
		if _flash <= 0.0 and _anim != null:
			_anim.self_modulate = Color.WHITE
	if tower == null or not is_instance_valid(tower):
		queue_free()
		return

	_attack_cd = maxf(_attack_cd - delta, 0.0)
	_target = _pick_target()
	if _target != null:
		var d := position.distance_to(_target.global_position)
		if d > MELEE_RANGE:
			var dir := (_target.global_position - position).normalized()
			position += dir * minf(MOVE_SPEED * delta, d - MELEE_RANGE + 0.1)
			_face(dir.x)
			_set_anim("walk")
		else:
			_face(_target.global_position.x - position.x)
			if _attack_cd <= 0.0:
				# 攻击间隔按兵营当前实际攻速（含灰猎手压制 / 符文祭司·鲁斯光环）
				var rate := attack_rate
				if tower != null and is_instance_valid(tower):
					rate = tower.current_attack_rate(tower.stats())
				_attack_cd = 1.0 / maxf(rate, 0.05)
				_set_anim("attack")
				AudioManager.play_fire(&"barracks", _fire_tier())
				_target.apply_damage(damage, Combat.DamageType.PHYSICAL, self)
	else:
		var back := rally - position
		if back.length() > 10.0:
			position += back.normalized() * MOVE_SPEED * 0.8 * delta
			_face(back.x)
			_set_anim("walk")
		else:
			_set_anim("idle")

## 兵营开火音分档：满级（或 W3 已选分支）走 tier2
func _fire_tier() -> int:
	if tower != null and is_instance_valid(tower) and tower.data != null and tower.level >= tower.data.max_level():
		return 2
	return 1

func _face(dx: float) -> void:
	if absf(dx) > 2.0:
		_facing = signf(dx)
		if _anim != null:
			_anim.flip_h = _facing < 0.0

func _pick_target() -> Enemy:
	var best: Enemy = null
	var best_d := aggro_range
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.data.is_flying:
			continue
		var d := position.distance_to(e.global_position)
		if d <= best_d:
			best_d = d
			best = e
	return best

## 被敌人近战攻击
func take_damage(amount: float) -> void:
	if not _alive:
		return
	hp -= amount
	_flash = Feel.HIT_FLASH_TIME
	if _anim != null:
		_anim.self_modulate = Color(2.6, 2.6, 2.6)
	if hp <= 0.0:
		_die()
	else:
		_play_hurt()
	queue_redraw()

func _die() -> void:
	_alive = false
	_hurt_left = 0.0
	_pending_state = ""
	_respawn_left = RESPAWN_TIME
	_dead_anim_left = _death_anim_time
	_set_anim("death")
	if _anim != null:
		_anim.self_modulate = Color.WHITE

func _revive() -> void:
	_alive = true
	visible = true
	position = spawn_point
	hp = max_hp
	_attack_cd = 0.3
	_set_anim("idle")
	queue_redraw()

func dismiss() -> void:
	queue_free()

func _draw() -> void:
	if not _alive:
		return
	# 脚影
	draw_set_transform(Vector2(0.0, -2.0), 0.0, Vector2(1.0, 0.32))
	draw_circle(Vector2.ZERO, _display_h * 0.30, Color(0.0, 0.0, 0.0, 0.28))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# 受伤后显示血条
	if hp < max_hp - 0.5:
		var w := 42.0
		var top := -_display_h - 10.0
		var ratio := clampf(hp / maxf(max_hp, 1.0), 0.0, 1.0)
		draw_rect(Rect2(-w * 0.5 - 1.0, top - 1.0, w + 2.0, 7.0), Color(0.05, 0.03, 0.02, 0.85))
		draw_rect(Rect2(-w * 0.5, top, w * ratio, 5.0), Color(0.35, 0.8, 0.95))
