class_name Enemy
extends Node2D
## 敌人基类：沿 Path2D 的曲线行进，支持物理/能量减伤、灼烧/减速状态。
## 视觉（v3）：优先使用 assets/original/anim/<id>_{idle,walk,attack,death}.png 序列帧（AnimatedSprite2D，
## 帧信息来自 anim/_anim_manifest.json → EnemyData.anim）；缺动画时回退到单帧立绘 + 程序化起伏。
## 反馈：受击闪白 0.08s、伤害飘字、击杀金币飘字、死亡动画/淡出、脚影。
## 同伴列表用静态数组 Enemy.active 维护。

const SHADOW_COLOR := Color(0.0, 0.0, 0.0, 0.28)
const HIT_FLASH_TIME := Feel.HIT_FLASH_TIME   # 受击白闪 0.04s（§6）
const DEATH_FADE_TIME := 0.22
const FX_EXPLOSION := "res://assets/original/fx/explosion_arcane.png"
const ANIM_DIR := "res://assets/original/anim/"
const ANIM_STATES := ["idle", "walk", "attack", "hurt", "death"]
const HURT_CD := 0.22           # 受击动作最短间隔，避免高攻速下抽搐
const HURT_FALLBACK_TIME := 0.12
const SHOOT_DURATION := 1.35    # 灰猎手站定对射总时长
const SHOOT_HIT_TIME := 0.333   # 对射动作命中帧：attack f4（v2 清单 8 帧 @12fps）
const BURN_TICK := 0.25         # 灼烧固定 tick 间隔（与帧率/倍速解耦；伤害 = burn_dps × 0.25，能量伤害）

## 所有存活的 Enemy 实例（_ready 加入，_exit_tree 移除）。用 is_instance_valid 兜底。
static var active: Array[Enemy] = []

var data: EnemyData
var path: Path2D
var hp: float = 1.0
var max_hp: float = 1.0
var gold_reward: int = 0

var _distance := 0.0
var _path_length := 1.0
var _dead := false
var _sprite: Sprite2D          # 单帧回退立绘（无动画时）
var _anim: AnimatedSprite2D    # 序列帧动画（有 anim 素材时）
var _use_anim := false
var _sprite_base_pos := Vector2.ZERO
var _facing := 1.0
var _death_duration := DEATH_FADE_TIME
var _attack_anim_left := 0.0
var _hurt_left := 0.0          # 受击动作剩余时间（>0 时其它动作切换被暂存）
var _hurt_cd := 0.0
var _pending_state := ""       # 受击结束后要恢复的动作

var _burn_dps := 0.0
var _burn_left := 0.0
var _burn_tick_left := 0.0
var burn_ticks_total := 0     # 灼烧实际 tick 次数（--r1test 校验 ×1/×2 一致）
var _slow_mult := 1.0
var _slow_left := 0.0
var _haste_mult := 1.0
var _pack_boost := 1.0
var _pack_timer := 0.0

var _flash_left := 0.0
var _death_fade := -1.0
var _bob_t := 0.0
var _dmg_accum := 0.0          # 累计未弹出的伤害数字（每 0.32s 合并弹一次，避免高攻速叠屏）
var _dmg_type: Combat.DamageType = Combat.DamageType.PHYSICAL
var _dmg_text_timer := 0.0
var _hp_show_left := 0.0       # 受伤后血条只显示 2 秒

# 兵营士兵阻挡
var _blocked := false
var _charge_hit := false
var _melee_cd := 0.0

# 灰猎手对射
var _shooting := false
var _shoot_left := 0.0
var _shot_fired := false
var _shoot_cd := 0.0
var _shoot_target: Tower = null

## 统一生成入口：按 EnemyData.enemy_script 决定实例类，入树并广播 enemy_spawned
static func spawn(enemy_data: EnemyData, enemy_path: Path2D, hp_multiplier: float, parent: Node) -> Enemy:
	if enemy_data == null or enemy_path == null or parent == null:
		return null
	var script: Script = enemy_data.enemy_script if enemy_data.enemy_script != null else Enemy
	var e: Enemy = script.new()
	e.setup(enemy_data, enemy_path, hp_multiplier)
	parent.add_child(e)
	EventBus.enemy_spawned.emit(e)
	return e

func setup(enemy_data: EnemyData, enemy_path: Path2D, hp_multiplier: float = 1.0) -> void:
	data = enemy_data
	path = enemy_path
	max_hp = data.max_hp * hp_multiplier
	hp = max_hp
	gold_reward = data.gold_reward
	_path_length = maxf(path.curve.get_baked_length(), 1.0)
	_distance = 0.0
	_dead = false
	_build_visual()
	position = path.to_global(path.curve.sample_baked(0.0))

func _ready() -> void:
	active.append(self)
	add_to_group("enemies")
	queue_redraw()

func _exit_tree() -> void:
	active.erase(self)

# ---------------------------------------------------------------- 视觉构建

func _build_visual() -> void:
	# 1) 优先序列帧动画
	if not data.anim.is_empty():
		_build_anim_visual()
		if _anim != null:
			_use_anim = true
			return
	# 2) 回退：单帧立绘
	if data.sprite == null:
		return
	_sprite = Sprite2D.new()
	_sprite.texture = data.sprite
	var s := data.display_height / float(maxi(data.sprite.get_height(), 1))
	_sprite.scale = Vector2(s, s)
	_sprite_base_pos = Vector2(0, -data.display_height * 0.5)
	_sprite.position = _sprite_base_pos
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_sprite)

func _build_anim_visual() -> void:
	var sf := AnimUtil.build_frames(String(data.id), data.anim, ANIM_STATES)
	if sf == null:
		return
	var cell: Array = data.anim.get("cell", [128, 128])
	var ch := int(cell[1])
	_anim = AnimatedSprite2D.new()
	_anim.sprite_frames = sf
	_anim.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var s := data.display_height / float(maxi(ch, 1))
	_anim.scale = Vector2(s, s)
	_anim.position = Vector2(0, -data.display_height * 0.5)
	var names := sf.get_animation_names()
	_anim.animation = "walk" if sf.has_animation("walk") else String(names[0])
	_anim.play(_anim.animation)
	add_child(_anim)
	if sf.has_animation("death"):
		_death_duration = maxf(AnimUtil.anim_duration(sf, "death"), 0.25)

func _set_anim(state: String) -> void:
	if _anim == null or not _anim.sprite_frames.has_animation(state):
		return
	# 受击动作播放期间：其它动作切换暂存，播完再恢复（death 例外）
	if _hurt_left > 0.0 and state != "death" and state != "hurt":
		_pending_state = state
		return
	if _anim.animation == state and _anim.is_playing():
		return
	_anim.play(state)

## 受击：有 hurt 帧则播 hurt（播完回原状态）；清单/文件缺 hurt 时回退 idle，不崩
func _play_hurt() -> void:
	if _anim == null or _dead or _hurt_cd > 0.0:
		return
	_hurt_cd = HURT_CD
	var sf := _anim.sprite_frames
	if sf.has_animation("hurt"):
		_pending_state = "walk"
		_hurt_left = maxf(AnimUtil.anim_duration(sf, "hurt"), 0.08) + 0.02
		_anim.play("hurt")
	elif sf.has_animation("idle"):
		_pending_state = "walk"
		_hurt_left = HURT_FALLBACK_TIME
		_anim.play("idle")

func _resume_after_hurt() -> void:
	_hurt_left = 0.0
	var next := _pending_state
	_pending_state = ""
	if _shooting or _blocked or _attack_anim_left > 0.0 or _is_melee_blocking():
		next = "attack"
	if next == "":
		next = "walk"
	_set_anim(next)

func _is_melee_blocking() -> bool:
	# 被兵营士兵贴身近战时保持 attack（避免受击结束后闪一帧 walk）
	if not data.can_be_blocked:
		return false
	return _find_blocking_soldier() != null

## 外部触发一次性"攻击/施法"动作（如 Boss 冰霜吐息、二阶段咆哮），duration 秒后自动回到行走
func trigger_attack_anim(duration := 0.8) -> void:
	_hurt_left = 0.0
	_pending_state = ""
	_attack_anim_left = maxf(duration, 0.2)
	_set_anim("attack")

## 立即把敌人放到路径上的指定距离处（Boss 召唤的狼骑用）
func place_at_distance(d: float) -> void:
	_distance = clampf(d, 0.0, maxf(_path_length - 1.0, 0.0))
	position = path.to_global(path.curve.sample_baked(_distance))

func is_alive() -> bool:
	return not _dead

## 沿路径的已行进进度（0~1，按本路总长归一化）。用于跨 lane 比较"谁最靠近终点"，避免路程长的路天然优先
func progress() -> float:
	return _distance / maxf(_path_length, 1.0)

# ---------------------------------------------------------------- 每帧

func _process(delta: float) -> void:
	if _dead:
		_update_death(delta)
		return

	if _flash_left > 0.0:
		_flash_left -= delta
		if _flash_left <= 0.0:
			_apply_tint()

	if _hp_show_left > 0.0:
		_hp_show_left -= delta
		if _hp_show_left <= 0.0:
			queue_redraw()
	if _dmg_accum > 0.0:
		_dmg_text_timer -= delta
		if _dmg_text_timer <= 0.0:
			_dmg_text_timer = 0.32
			_spawn_damage_text(_dmg_accum, _dmg_type)
			_dmg_accum = 0.0

	if _hurt_cd > 0.0:
		_hurt_cd -= delta
	if _hurt_left > 0.0:
		_hurt_left -= delta
		if _hurt_left <= 0.0:
			_resume_after_hurt()

	if _attack_anim_left > 0.0:
		_attack_anim_left -= delta
		if _attack_anim_left <= 0.0 and not _shooting:
			_set_anim("walk")

	# 减速
	if _slow_left > 0.0:
		_slow_left -= delta
		if _slow_left <= 0.0:
			_slow_mult = 1.0

	# 灼烧：固定 0.25s tick（与帧率/倍速解耦），能量伤害，橙红火星；不走白闪/命中音/hurt/逐帧刷屏
	if _burn_left > 0.0:
		_burn_left -= delta
		_burn_tick_left -= delta
		while _burn_tick_left <= 0.0:
			_burn_tick_left += BURN_TICK
			if _burn_dps > 0.0:
				_apply_burn_tick(_burn_dps)
			if _dead:
				return
		if _burn_left <= 0.0:
			_burn_dps = 0.0
			_burn_tick_left = 0.0

	# 血爪 · 群狼本能：同屏血爪 >= 8 只时移速 +15%（每 0.25s 统计一次）
	if data.id == &"blood_claw":
		_pack_timer -= delta
		if _pack_timer <= 0.0:
			_pack_timer = 0.25
			var n := 0
			for e in active:
				if is_instance_valid(e) and e.is_alive() and e.data.id == &"blood_claw":
					n += 1
			_pack_boost = 1.15 if n >= 8 else 1.0

	# 兵营士兵阻挡：贴着存活士兵则停下近战；不可阻挡的敌人（狼骑/鲁斯）直接穿过
	if data.can_be_blocked:
		var soldier := _find_blocking_soldier()
		if soldier != null:
			_blocked = true
			_melee_cd -= delta
			if _attack_anim_left <= 0.0:
				_set_anim("attack")
			if _melee_cd <= 0.0:
				_melee_cd = 1.15
				soldier.take_damage(maxf(data.melee_damage, 3.0))
			_update_bob_stop(delta)
			return
	elif data.id == &"thunderwolf" and not _charge_hit:
		var soldier := _find_blocking_soldier()
		if soldier != null:
			_charge_hit = true
			soldier.take_damage(data.melee_damage)
	if _blocked:
		_blocked = false
		_melee_cd = 0.35
		_attack_anim_left = 0.0
		if not _shooting:
			_set_anim("walk")

	# 灰猎手 · 远程对射：进入最近塔射程内停下射击，再继续前进
	if data.ranged_range > 0.0 and _update_ranged(delta):
		_update_bob_stop(delta)
		return

	_distance += data.move_speed * _slow_mult * _haste_mult * _pack_boost * delta
	if _distance >= _path_length:
		_leak()
		return

	var pos: Vector2 = path.to_global(path.curve.sample_baked(_distance))
	var ahead: Vector2 = path.to_global(path.curve.sample_baked(minf(_distance + 3.0, _path_length)))
	var dx := ahead.x - pos.x
	if absf(dx) > 0.01:
		_facing = signf(dx)
		if _sprite != null:
			_sprite.flip_h = _facing < 0.0
		if _anim != null:
			_anim.flip_h = _facing < 0.0
	position = pos
	if _attack_anim_left <= 0.0 and not _shooting:
		_set_anim("walk")
	_update_bob_move(delta)

# ---------------------------------------------------------------- 视觉小动作（仅单帧回退时用）

func _update_bob_move(delta: float) -> void:
	if _sprite == null or data.is_boss:
		return
	_bob_t += delta * (4.0 + data.move_speed * 0.05)
	_sprite.position = _sprite_base_pos + Vector2(0.0, -absf(sin(_bob_t)) * 3.5)

func _update_bob_stop(delta: float) -> void:
	if _sprite == null:
		return
	_bob_t += delta * 2.0
	_sprite.position = _sprite_base_pos + Vector2(0.0, sin(_bob_t * 6.0) * 1.2)

func _apply_tint() -> void:
	var node: CanvasItem = _anim if _anim != null else _sprite
	if node == null:
		return
	if _flash_left > 0.0:
		node.self_modulate = Color(3.2, 3.2, 3.2)
	else:
		node.self_modulate = Color.WHITE

func _find_blocking_soldier() -> BarracksSoldier:
	for s in BarracksSoldier.active:
		if not is_instance_valid(s) or not s.is_alive_unit():
			continue
		if s.global_position.distance_to(global_position) <= BarracksSoldier.BLOCK_RADIUS:
			return s
	return null

# ---------------------------------------------------------------- 灰猎手对射

## 返回 true 表示正在站定射击（本帧不前进）
func _update_ranged(delta: float) -> bool:
	_shoot_cd = maxf(_shoot_cd - delta, 0.0)
	if _shooting:
		_shoot_left -= delta
		if not _shot_fired and _shoot_left <= SHOOT_DURATION - SHOOT_HIT_TIME:
			_shot_fired = true
			_fire_debuff_shot()
		if _shoot_left <= 0.0:
			_shooting = false
			_shoot_cd = 2.6
			_shoot_target = null
			if _attack_anim_left <= 0.0:
				_set_anim("walk")
		return true
	if _shoot_cd > 0.0:
		return false
	var t := _nearest_tower(data.ranged_range)
	if t == null:
		return false
	_shooting = true
	_shoot_left = SHOOT_DURATION
	_shot_fired = false
	_shoot_target = t
	_set_anim("attack")
	return true

func _nearest_tower(max_range: float) -> Tower:
	var best: Tower = null
	var best_d := max_range
	for t in get_tree().get_nodes_in_group("towers"):
		if not is_instance_valid(t):
			continue
		var d := global_position.distance_to(t.global_position)
		if d <= best_d:
			best_d = d
			best = t
	return best

func _fire_debuff_shot() -> void:
	if not is_instance_valid(_shoot_target):
		return
	_shoot_target.apply_rate_debuff(0.75, 3.0, data.ranged_debuff_label)
	var fx_root := get_tree().get_first_node_in_group("fx_layer")
	if fx_root != null:
		Fx.burst(fx_root, FX_EXPLOSION, _shoot_target.global_position + Vector2(0, -60.0), 70.0, 0.2, 0.6, 1.1)
		FloatingText.spawn(fx_root, "-25% 攻速", _shoot_target.global_position + Vector2(0, -130.0), Color(0.65, 0.92, 1.0), 20, 34.0, 0.8)

# ---------------------------------------------------------------- 伤害 / 状态

func apply_damage(amount: float, type: Combat.DamageType, source, min_damage := 1.0) -> void:
	if _dead:
		return
	var dealt := Combat.resolve(amount, type, data.armor, data.energy_resist, min_damage)
	hp -= dealt
	if dealt >= 0.5:
		_flash_left = HIT_FLASH_TIME
		_apply_tint()
		_dmg_accum += dealt
		_dmg_type = type
		if _dmg_text_timer <= 0.0:
			_dmg_text_timer = 0.32
		_hp_show_left = 2.0
		# 命中火花（按塔/伤害颜色 4~6 粒，§6）；致命一击不再叠命中音（同帧只留击杀主音）
		Feel.normal_hit(global_position + Vector2(0.0, -data.display_height * (0.42 + Feel.rnd_range(-0.12, 0.12))),
				Feel.source_color(source))
		if hp > 0.0:
			Feel.hit_sound(source, type)
	queue_redraw()
	if hp <= 0.0:
		_die()
	else:
		_play_hurt()

func _spawn_damage_text(dealt: float, type: Combat.DamageType) -> void:
	var fx_root := get_tree().get_first_node_in_group("fx_layer")
	if fx_root == null:
		return
	var color := Color(1.0, 0.92, 0.6)
	match type:
		Combat.DamageType.ENERGY:
			color = Color(0.55, 0.95, 1.0)
		Combat.DamageType.TRUE:
			color = Color(1.0, 0.62, 0.3)
	if dealt < 0.5:
		return
	var pos := global_position + Vector2(Feel.rnd_range(-14.0, 14.0), -data.display_height * 0.86)
	FloatingText.spawn(fx_root, str(int(round(dealt))), pos, color, 19, 34.0, 0.5)

## 灼烧（固定 0.25s tick 的能量持续伤害），取较高值刷新；新挂上时从完整 0.25s 开始计
func apply_burn(dps: float, duration: float) -> void:
	if _burn_left > 0.0 and dps < _burn_dps:
		return
	if _burn_left <= 0.0:
		_burn_tick_left = BURN_TICK
	if dps > _burn_dps:
		_burn_left = duration
	else:
		_burn_left = maxf(_burn_left, duration)
	_burn_dps = dps

## 单次灼烧 tick：能量伤害（Food 抗性/反灵能等按 EnemyData 结算）；只出橙红小火星 + 走 0.32s 合并伤害飘字
func _apply_burn_tick(dps: float) -> void:
	if _dead:
		return
	burn_ticks_total += 1
	var dealt := Combat.resolve(dps * BURN_TICK, Combat.DamageType.ENERGY, data.armor, data.energy_resist, 0.0)
	if dealt <= 0.0:
		return
	hp -= dealt
	_dmg_accum += dealt
	_dmg_type = Combat.DamageType.ENERGY
	if _dmg_text_timer <= 0.0:
		_dmg_text_timer = 0.32
	_hp_show_left = 2.0
	Feel.burn_tick_spark(global_position + Vector2(Feel.rnd_range(-10.0, 10.0),
			-data.display_height * (0.40 + Feel.rnd_range(-0.16, 0.16))))
	queue_redraw()
	if hp <= 0.0:
		_die()

## 减速（移动速度乘 factor，0~1）。较弱的效果不会延长已有更强效果的时长。
func apply_slow(factor: float, duration: float) -> void:
	var f := clampf(factor, 0.1, 1.0)
	if _slow_left <= 0.0 or f < _slow_mult - 0.001:
		_slow_mult = f
		_slow_left = duration
	elif is_equal_approx(f, _slow_mult):
		_slow_left = maxf(_slow_left, duration)

func _die() -> void:
	if _dead:
		return
	_dead = true
	_hurt_left = 0.0
	_pending_state = ""
	EventBus.enemy_died.emit(self, gold_reward)
	Feel.kill(self)   # 残骸 + 金币飞 HUD（0.35s）+「+X」飘字 + 金币音 + 精英微震
	_spawn_splits()
	if _use_anim:
		_set_anim("death")
		_death_fade = _death_duration + 0.05
	else:
		_death_fade = DEATH_FADE_TIME
	if _sprite != null:
		_sprite.self_modulate = Color.WHITE
	if _anim != null:
		_anim.self_modulate = Color.WHITE

## 死亡分裂（粉惧妖 → 蓝惧妖）：在死亡位置前后裂出 split_count 只，血量倍率沿用父体
func _spawn_splits() -> void:
	if data.split_target == null or data.split_count <= 0 or path == null:
		return
	var parent := get_parent()
	if parent == null:
		return
	var hp_mult := max_hp / maxf(data.max_hp, 1.0)
	for i in data.split_count:
		var e := Enemy.spawn(data.split_target, path, hp_mult, parent)
		if e != null:
			var off := (float(i) - float(data.split_count - 1) * 0.5) * 26.0
			e.place_at_distance(clampf(_distance + off, 0.0, maxf(_path_length - 1.0, 0.0)))

func _update_death(delta: float) -> void:
	if _death_fade < 0.0:
		return
	_death_fade -= delta
	var fade_window := 0.15 if _use_anim else DEATH_FADE_TIME
	modulate.a = clampf(_death_fade / fade_window, 0.0, 1.0)
	if not _use_anim:
		scale = Vector2.ONE * (0.86 + 0.14 * clampf(_death_fade / DEATH_FADE_TIME, 0.0, 1.0))
	if _death_fade <= 0.0:
		_death_fade = -1.0
		queue_free()

func _leak() -> void:
	if _dead:
		return
	_dead = true
	var cost := maxi(1, int(round(float(data.lives_cost) * GameSettings.leak_damage_mult())))
	EventBus.enemy_leaked.emit(self, cost)
	queue_free()

## 静默移除（原体之怒清场用：不给金币、不计入击杀）
func despawn_silently() -> void:
	if _dead:
		return
	_dead = true
	queue_free()

func _draw() -> void:
	# 脚影（飞行单位影子更小更低）
	if data.is_flying:
		draw_set_transform(Vector2(0.0, 10.0), 0.0, Vector2(0.78, 0.22))
		draw_circle(Vector2.ZERO, data.display_height * 0.30, Color(0.0, 0.0, 0.0, 0.24))
	else:
		draw_set_transform(Vector2(0.0, -2.0), 0.0, Vector2(1.0, 0.32))
		draw_circle(Vector2.ZERO, data.display_height * 0.30, SHADOW_COLOR)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# 贴图缺失时的占位身体
	if _sprite == null and _anim == null:
		draw_circle(Vector2(0, -data.display_height * 0.4), 26.0, Color(0.85, 0.25, 0.2))
	# 血条：Boss 常显；普通敌人只在近期受伤（2s）内显示，减少叠屏
	if data.is_boss or (_hp_show_left > 0.0 and hp < max_hp):
		var w := 72.0 if data.is_boss else 50.0
		var bh := 9.0 if data.is_boss else 7.0
		var top := -data.display_height - 12.0
		var ratio := clampf(hp / maxf(max_hp, 1.0), 0.0, 1.0)
		draw_rect(Rect2(-w * 0.5 - 1.5, top - 1.5, w + 3.0, bh + 3.0), Color(0.05, 0.03, 0.02, 0.85))
		draw_rect(Rect2(-w * 0.5, top, w * ratio, bh), Color(0.95, 0.75, 0.2) if data.is_boss else Color(0.85, 0.22, 0.18))
