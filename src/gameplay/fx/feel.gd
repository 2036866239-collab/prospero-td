class_name Feel
extends RefCounted
## 手感反馈配方（HANDOFF_v2 §6）：把「普通命中 / 击杀 / 重击 / 塔开火 / 漏怪 / 波次 / Boss 登场 /
## 鲁斯技能 / 英雄」等事件的顿帧、震屏、闪白、粒子、飘字、音效参数集中在一处；
## 玩法代码只调用语义化方法，后续 W2/W3/W4 接入时改这里即可逐条核对。
## --autotest：HitStop 自动关闭（见 hit_stop.gd）；随机量走固定种子 LCG，两局结果一致。

# ---------------- §6 配方参数（数值集中，便于审查逐条核对） ----------------
const HIT_FLASH_TIME := 0.04            # 敌白闪 0.04s
const SPARK_MIN := 4                    # 命中火花 4~6 粒
const SPARK_MAX := 6
const SPARK_DURATION := 0.18
const SPARK_BURST_SIZE := 40.0

const COIN_MIN := 3                     # 击杀金币 3~5 枚
const COIN_MAX := 5
const COIN_FLY_TIME := 0.35             # 飞向 HUD 0.35s
const COIN_STAGGER := 0.05
const KILL_BURST_SIZE := 88.0
const KILL_BURST_DURATION := 0.28
const KILL_ELITE_SHAKE := 1.6           # 击杀微震 1~2px（仅 Boss/精英）
const KILL_ELITE_SHAKE_TIME := 0.16
const ELITE_IDS := [&"thunderwolf", &"terminator", &"rune_priest", &"leman_russ"]

const HITSTOP_LIGHT_MS := 60.0
const HITSTOP_HEAVY_MS := 80.0
const HITSTOP_METEOR_MS := 90.0
const HITSTOP_ULT_MS := 100.0
const HITSTOP_HERO_DOWN_MS := 120.0

const HEAVY_SHAKE_MIN := 6.0            # 重击震屏 6~14px，0.25~0.4s 衰减
const HEAVY_SHAKE_DEFAULT := 9.0
const HEAVY_SHAKE_MAX := 14.0
const HEAVY_SHAKE_TIME := 0.3
const HEAVY_FLASH_ALPHA := 0.32         # 全屏闪白
const HEAVY_FLASH_TIME := 0.07

const LEAK_SHAKE := 10.0                # 漏怪：10px 0.3s
const LEAK_SHAKE_TIME := 0.3
const LEAK_FLASH_ALPHA := 0.16
const LEAK_FLASH_TIME := 0.2
const LEAK_VIGNETTE_ALPHA := 0.85       # 屏幕边缘红晕 0.2s
const LEAK_VIGNETTE_TIME := 0.24

const WAVE_START_VIGNETTE_ALPHA := 0.5  # 波次开始：屏边暗角脉冲 0.3s
const WAVE_START_VIGNETTE_TIME := 0.3

const BOSS_INTRO_SHAKE := 4.0           # Boss 登场：轻震 0.5s
const BOSS_INTRO_SHAKE_TIME := 0.5

const RUSS_BREATH_SHAKE := 4.0          # 鲁斯冰息 4px / 半血召唤 8px
const RUSS_BREATH_SHAKE_TIME := 0.22
const RUSS_SUMMON_SHAKE := 8.0
const RUSS_SUMMON_SHAKE_TIME := 0.35

const HERO_ULT_SHAKE := 14.0            # 英雄大招：14px 0.4s
const HERO_ULT_SHAKE_TIME := 0.4
const HERO_ULT_FLASH_ALPHA := 0.5
const HERO_ULT_FLASH_TIME := 0.1
const HERO_DOWN_SHAKE := 6.0
const HERO_DOWN_SHAKE_TIME := 0.25

const FX_BURST := "res://assets/original/fx/explosion_arcane.png"
const FX_NOVA := "res://assets/original/fx/nova_ring.png"
const FX_MUZZLE := "res://assets/original/fx/explosion_arcane.png"

const WHITE_FLASH_COLOR := Color(1.0, 0.97, 0.88)
const GOLD_COLOR := Color(1.0, 0.85, 0.35)
const BURN_SPARK_COLOR := Color(1.0, 0.42, 0.14)   # 灼烧 DoT 专属橙红火星

## 塔色（命中火花 / 开火前摇 / 重击环等按此着色）
const TOWER_COLORS := {
	&"rubric_marine": Color(1.0, 0.78, 0.32),
	&"sorcerer": Color(0.55, 0.92, 1.0),
	&"pyramid_nexus": Color(0.78, 0.66, 1.0),
	&"frost_spire": Color(0.55, 0.88, 1.0),
	&"flame_brazier": Color(1.0, 0.55, 0.2),
	&"barracks": Color(0.95, 0.82, 0.42),
}
## 开火后坐（§6：炮台 4~6px 回弹）
const RECOIL_PX := {
	&"rubric_marine": 5.0,
	&"sorcerer": 3.5,
	&"pyramid_nexus": 2.5,
	&"frost_spire": 2.5,
	&"flame_brazier": 3.0,
}
## 塔顶小人开火帧时间（秒，来自 v2 动画清单）：
## ts_gunner 两连发 开火 f2/f4（0.167 / 0.333s）；ts_sorcerer 释放 f3（0.25s）
const FIGURE_FIRE_DELAYS := {
	&"rubric_marine": [0.167, 0.333],
	&"sorcerer": [0.25],
}

static var deterministic := false
static var _rng_state := 20261227

# ---------------------------------------------------------------- 确定性随机

static func configure_from_args() -> void:
	deterministic = "--autotest" in OS.get_cmdline_user_args()
	_rng_state = 20261227

## LCG（固定种子；--autotest 下两局完全一致）
static func rnd() -> float:
	_rng_state = (_rng_state * 1664525 + 1013904223) & 0x7fffffff
	return float(_rng_state) / float(0x7fffffff)

static func rnd_range(a: float, b: float) -> float:
	return a + (b - a) * rnd()

static func rnd_i(n: int) -> int:
	if n <= 1:
		return 0
	return int(rnd() * float(n)) % n

# ---------------------------------------------------------------- 场景访问

static func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

static func _session() -> Node:
	var t := _tree()
	if t == null:
		return null
	return t.get_first_node_in_group("game_session")

static func fx_root() -> Node2D:
	var t := _tree()
	if t == null:
		return null
	var n := t.get_first_node_in_group("fx_layer")
	return n as Node2D if n is Node2D else null

static func gold_target() -> Vector2:
	var s := _session()
	if s != null and s.has_method("hud_gold_target"):
		return s.hud_gold_target()
	return Vector2(67.0, 67.0)

static func shake(duration: float, strength: float) -> void:
	var s := _session()
	if s != null and s.has_method("shake"):
		s.shake(duration, strength)

static func flash(color: Color, alpha: float, duration: float) -> void:
	EventBus.flash_requested.emit(color, alpha, duration)

static func vignette(color: Color, alpha: float, duration: float) -> void:
	EventBus.vignette_requested.emit(color, alpha, duration)

static func text(t: String, pos: Vector2, color: Color, font_size := 22, rise := 40.0,
		duration := 0.6, parent: Node = null) -> void:
	var p: Node = parent if parent != null else fx_root()
	if p == null:
		return
	FloatingText.spawn(p, t, pos, color, font_size, rise, duration)

# ---------------------------------------------------------------- 着色解析

static func tower_color(tower_id) -> Color:
	return TOWER_COLORS.get(StringName(tower_id), GOLD_COLOR)

## 命中火花颜色：塔 / 投射物（带 fx_color）/ 其它回退金色
static func source_color(source) -> Color:
	if source == null:
		return GOLD_COLOR
	if source is Tower:
		return tower_color((source as Tower).data.id)
	if source is Projectile:
		return (source as Projectile).fx_color
	if source is Enemy:
		return Color(1.0, 0.65, 0.55)
	return GOLD_COLOR

# ---------------------------------------------------------------- §6 事件

## 普通命中：命中火花（按塔色 4~6 粒）+ 轻量闪光；无顿帧、无震屏（白闪/飘字由 Enemy 负责、命中音由 hit_sound 负责）
static func normal_hit(pos: Vector2, color: Color, count := -1) -> void:
	var parent := fx_root()
	if parent == null:
		return
	var n := count if count > 0 else SPARK_MIN + rnd_i(SPARK_MAX - SPARK_MIN + 1)
	HitSparkFx.spawn(parent, pos, color, n, SPARK_DURATION)
	Fx.burst(parent, FX_BURST, pos, SPARK_BURST_SIZE * (0.85 + 0.2 * rnd()), 0.12, 0.55, 0.95, Color(1.0, 1.0, 1.0))

## 命中音（§6 按塔命中音；v2 清单：hit_physical / hit_energy / hit_frost / melee_hit，45ms 同名节流）
static func hit_sound(source, type: Combat.DamageType) -> void:
	if source is BarracksSoldier:
		return   # 兵营士兵的挥砍音走 fire_barracks_t1/t2，避免同帧双叠
	if source is Sanctuary:
		return   # 圣所光柱自带 fire_sanctuary 音，不叠 hit_energy
	var name := "hit_physical" if type == Combat.DamageType.PHYSICAL else "hit_energy"
	if source is Tower and (source as Tower).data.id == &"frost_spire":
		name = "hit_frost"
	AudioManager.play(name)

## 灼烧 DoT 单 tick 的专属橙红小火星（不触发白闪/音效/hurt，不占命中音）
static func burn_tick_spark(pos: Vector2) -> void:
	var parent := fx_root()
	if parent == null:
		return
	HitSparkFx.spawn(parent, pos, BURN_SPARK_COLOR, 3, 0.13)

## 击杀：残骸/尘爆 + 金币 3~5 枚抛物线飞向 HUD（0.35s）+「+X」金币飘字 + 金币叮；Boss/精英微震 1~2px
static func kill(enemy) -> void:
	if enemy == null or not is_instance_valid(enemy):
		return
	var parent := fx_root()
	var h: float = float(enemy.data.display_height)
	var center: Vector2 = enemy.global_position + Vector2(0.0, -h * 0.42)
	var elite: bool = enemy.data.is_boss or ELITE_IDS.has(enemy.data.id)
	if elite:
		shake(KILL_ELITE_SHAKE_TIME, KILL_ELITE_SHAKE)
	if parent != null:
		Fx.burst(parent, FX_BURST, center, KILL_BURST_SIZE * (0.9 + 0.25 * rnd()), KILL_BURST_DURATION, 0.55, 1.15)
		var n := COIN_MIN + rnd_i(COIN_MAX - COIN_MIN + 1)
		CoinFlyFx.spawn(parent, center, gold_target(), n, COIN_FLY_TIME, COIN_STAGGER)
		if enemy.gold_reward > 0:
			text("+%d" % int(enemy.gold_reward), enemy.global_position + Vector2(0.0, -h * 0.95),
					GOLD_COLOR, 24, 44.0, 0.8, parent)
	# 金币“叮”改到金币飞到 HUD 时由 AudioManager 播（0.35s 后），击杀同帧只留 kill 主音，不叠 3 声

## 重击 / 爆发（新星、光柱、陨星、大招、分支爆炸、炎爆）：顿帧 60~100ms + 震屏 6~14px + 全屏闪白 + 冲击环 + 粒子 + boom
## opts: hitstop(bool, 默认 true；仅玩家触发的重击传 false 可关)、hitstop_ms、shake、shake_time、shake_strength、
##       flash、flash_alpha、flash_time、ring、ring_time、boom_sound、parent
static func heavy_hit(origin: Vector2, radius: float, color: Color, opts: Dictionary = {}) -> void:
	if bool(opts.get("hitstop", true)):
		HitStop.hit(float(opts.get("hitstop_ms", HITSTOP_HEAVY_MS)))
	if bool(opts.get("shake", true)):
		var st: float = clampf(float(opts.get("shake_strength", HEAVY_SHAKE_DEFAULT)), HEAVY_SHAKE_MIN, HEAVY_SHAKE_MAX)
		shake(float(opts.get("shake_time", HEAVY_SHAKE_TIME)), st)
	if bool(opts.get("flash", true)):
		flash(WHITE_FLASH_COLOR, float(opts.get("flash_alpha", HEAVY_FLASH_ALPHA)), float(opts.get("flash_time", HEAVY_FLASH_TIME)))
	var parent: Node = opts.get("parent", fx_root())
	if parent == null:
		return
	if bool(opts.get("ring", true)):
		var ring := RingBurstFx.new()
		ring.setup(origin, radius, color, float(opts.get("ring_time", 0.42)))
		parent.add_child(ring)
	Fx.burst(parent, FX_NOVA, origin, radius * 2.0, 0.32, 0.3, 1.0, color)
	Fx.burst(parent, FX_BURST, origin, radius * 1.05, 0.26, 0.5, 1.15, Color(1.0, 1.0, 1.0))
	if bool(opts.get("boom_sound", true)):
		AudioManager.play("boom", float(opts.get("boom_offset_db", 0.0)))

## 塔开始一次攻击（由 Tower._process 在冷却就绪并锁定目标后调用）：
## ① 塔顶小人按目标左右 flip_h 并播放 attack 动作；② 按清单开火帧回调 fire_frame——
## 弹道生成/伤害结算/开火音/枪口焰/后坐全部在开火帧那一刻发生（先动作后开火，因果一致）；
## 炮台 ts_gunner 两连发 f2/f4（0.167/0.333s）：f2 真正开火，f4 只补第二枪口焰（不重复伤害）；
## 巫师 ts_sorcerer 释放 f3（0.25s）；其余塔即时（0s）。
static func tower_begin_attack(tower, target: Enemy, st: TowerLevel) -> void:
	if tower == null or not is_instance_valid(tower) or tower.data == null:
		return
	var id: StringName = tower.data.id
	var fig: AnimatedSprite2D = tower.get("_figure")
	if fig != null and target != null and is_instance_valid(target):
		fig.flip_h = target.global_position.x < tower.global_position.x
	if fig != null and fig.sprite_frames != null and fig.sprite_frames.has_animation("attack"):
		fig.play("attack")
		# 攻击动作时长按清单 frames.attack / fps.attack（ts_gunner/ts_sorcerer = 0.667s）
		tower.set("_figure_attack_left", maxf(AnimUtil.anim_duration(fig.sprite_frames, "attack"), 0.1))
	var delays: Array = [0.0]
	if fig != null and FIGURE_FIRE_DELAYS.has(id):
		delays = FIGURE_FIRE_DELAYS[id]
	if delays.size() == 1 and float(delays[0]) <= 0.001:
		fire_frame(tower, target, st, true, true)
		return
	var tw: Tween = tower.create_tween()
	var prev := 0.0
	for i in delays.size():
		var d: float = float(delays[i])
		if d > prev + 0.001:
			tw.tween_interval(d - prev)
		prev = d
		tw.tween_callback(tower.fire_frame_cb.bind(target, st, i == 0, i == 0))

## 开火帧回调：do_fire=true 时才生成弹道并结算伤害（目标已死/消失则重新索敌；无目标则取消并退冷却）；
## 无论是否开火都播该帧的视觉脉冲（枪口焰/光点/蓄力环；first 带后坐）。
static func fire_frame(tower, target, st: TowerLevel, first: bool, do_fire: bool) -> void:
	if tower == null or not is_instance_valid(tower) or tower.data == null:
		return
	if tower.is_frozen():
		return
	var id: StringName = tower.data.id
	if do_fire:
		var tgt = target
		if tgt == null or not is_instance_valid(tgt) or not tgt.is_alive():
			tgt = tower._acquire_target()
		if tgt == null:
			tower.set("_cooldown", minf(float(tower.get("_cooldown")), 0.15))   # 取消开火并退冷却
			return
		if tower.global_position.distance_to(tgt.global_position) > st.attack_range + 1.0:
			tgt = tower._acquire_target()
			if tgt == null:
				tower.set("_cooldown", minf(float(tower.get("_cooldown")), 0.15))
				return
		var fig: AnimatedSprite2D = tower.get("_figure")
		if fig != null:
			fig.flip_h = tgt.global_position.x < tower.global_position.x
		tower._fire(tgt, st)
		# 开火音分档：tier2 = 满级或已选分支（W3 branch_id）
		var bid = tower.get("branch_id")
		var has_branch: bool = bid != null and String(bid) != ""
		var tier := 2 if (tower.level >= tower.data.max_level() or has_branch) else 1
		AudioManager.play_fire(id, tier)
	fire_frame_fx(tower, first)

## 单个开火帧的视觉脉冲：枪口焰（炮台两连发各一次）/ 巫师光点 / 新星·霜·火蓄力环；first=true 时带后坐回弹
static func fire_frame_fx(tower, first: bool) -> void:
	if tower == null or not is_instance_valid(tower) or tower.data == null:
		return
	var id: StringName = tower.data.id
	var fx_parent: Node2D = tower.fx_parent
	if fx_parent != null:
		Fx.burst(fx_parent, FX_MUZZLE, tower.muzzle_position(), tower.data.muzzle_fx_size, 0.13, 0.75, 1.25)
		if id == &"sorcerer":
			HitSparkFx.spawn(fx_parent, tower.muzzle_position(), tower_color(id), 3, 0.12)
		elif id == &"pyramid_nexus" or id == &"frost_spire" or id == &"flame_brazier":
			var ring := RingBurstFx.new()
			var top: Vector2 = tower.global_position + Vector2(0.0, -tower.data.display_height * 0.86)
			ring.setup(top, 46.0, tower_color(id), 0.24)
			fx_parent.add_child(ring)
	if not first:
		return
	var sprite: Sprite2D = tower.get("_sprite")
	if sprite == null:
		return
	var kick_px: float = float(RECOIL_PX.get(id, 3.0))
	var dir := -1.0 if tower.data.muzzle_offset.x <= 0.0 else 1.0
	var base_pos: Vector2 = tower.get("_sprite_base_pos")
	var kick := Vector2(kick_px * dir, kick_px * 0.3)
	var tw: Tween = tower.create_tween()
	tw.tween_property(sprite, "position", base_pos + kick, 0.045)
	tw.tween_property(sprite, "position", base_pos, 0.08)

## 漏怪：震屏 10px 0.3s + 城门红闪 + 屏幕边缘红晕 + 城门尘土 +「城门 -X」飘字（每漏一次只触发一次）
static func leak(gate_pos: Vector2, cost: int) -> void:
	shake(LEAK_SHAKE_TIME, LEAK_SHAKE)
	flash(Color(1.0, 0.12, 0.08), LEAK_FLASH_ALPHA, LEAK_FLASH_TIME)
	vignette(Color(1.0, 0.08, 0.05), LEAK_VIGNETTE_ALPHA, LEAK_VIGNETTE_TIME)
	var parent := fx_root()
	if parent != null:
		Fx.burst(parent, FX_BURST, gate_pos + Vector2(0.0, -60.0), 130.0, 0.34, 0.55, 1.2, Color(0.8, 0.66, 0.48))
		text("城门 -%d" % cost, gate_pos + Vector2(0.0, -110.0), Color(1.0, 0.42, 0.34), 26, 48.0, 0.9, parent)

## 波次开始：屏边暗角脉冲 0.3s（横幅 + 号角由 HUD / AudioManager 订阅 wave_started 处理）
static func wave_start(_index: int, _title: String) -> void:
	vignette(Color(0.02, 0.01, 0.03), WAVE_START_VIGNETTE_ALPHA, WAVE_START_VIGNETTE_TIME)

## 波次清空：奖励金币飘字/光点 +「波次奖励 +X」+ 清脆提示音
static func wave_clear(bonus: int) -> void:
	if bonus <= 0:
		return
	var parent := fx_root()
	var target := gold_target()
	if parent != null:
		# 锚点放在左上 HUD 面板正下方（面板在更高 CanvasLayer 会盖住其后的世界层飘字）
		var anchor := Vector2(target.x + 150.0, target.y + 150.0)
		text("波次奖励 +%d" % bonus, anchor + Vector2(70.0, 0.0), GOLD_COLOR, 26, 46.0, 1.1, parent)
		HitSparkFx.spawn(parent, anchor, GOLD_COLOR, 6, 0.3)
	AudioManager.play("wave_clear")

## Boss 登场（第 8 波）：轻震 0.5s + 名条横幅 1.8s + 狼嚎 + 低音
static func boss_intro(enemy) -> void:
	shake(BOSS_INTRO_SHAKE_TIME, BOSS_INTRO_SHAKE)
	AudioManager.play("howl")
	AudioManager.play("boom", -6.0)
	var title := "黎曼·鲁斯 · 狼王"
	if enemy != null and enemy.data != null and String(enemy.data.display_name) != "":
		title = "%s · 狼王" % enemy.data.display_name
	EventBus.boss_intro_requested.emit(title)

## 鲁斯技能：冰息 4px（霜雾/冰裂音） / 半血召唤 8px（红光 + 狼嚎）
static func russ_skill(kind: String, pos: Vector2) -> void:
	match kind:
		"breath":
			shake(RUSS_BREATH_SHAKE_TIME, RUSS_BREATH_SHAKE)
			AudioManager.play("ice_crack")
		"summon":
			shake(RUSS_SUMMON_SHAKE_TIME, RUSS_SUMMON_SHAKE)
			AudioManager.play("howl", -2.0)
			var parent := fx_root()
			if parent != null:
				var ring := RingBurstFx.new()
				ring.setup(pos + Vector2(0.0, -90.0), 220.0, Color(1.0, 0.3, 0.25), 0.4)
				parent.add_child(ring)

## 英雄普攻命中（弧光/伤害数字/白闪由英雄与 Enemy 负责；这里补命中火花与近战命中音）
static func hero_basic_hit(pos: Vector2, color := Color(1.0, 0.88, 0.55)) -> void:
	normal_hit(pos, color)
	AudioManager.play("melee_hit")

## 英雄大招「千子之怒」：100ms 顿帧 + 14px 0.4s 震屏 + 全屏闪白 0.1s + 灵能爆发环 + boom
static func hero_ult(origin: Vector2, radius: float, allow_hitstop := true) -> void:
	if allow_hitstop:
		HitStop.hit(HITSTOP_ULT_MS)
	shake(HERO_ULT_SHAKE_TIME, HERO_ULT_SHAKE)
	flash(WHITE_FLASH_COLOR, HERO_ULT_FLASH_ALPHA, HERO_ULT_FLASH_TIME)
	var parent := fx_root()
	if parent != null:
		var ring := RingBurstFx.new()
		ring.setup(origin, radius, Color(0.85, 0.55, 1.0), 0.5)
		parent.add_child(ring)
		Fx.burst(parent, FX_NOVA, origin, radius * 2.0, 0.4, 0.3, 1.0, Color(0.85, 0.6, 1.0))
		Fx.burst(parent, FX_BURST, origin, radius * 1.2, 0.32, 0.5, 1.2, Color(1.0, 1.0, 1.0))
	AudioManager.play("hero_ult")
	AudioManager.play("boom", -2.0)

## 英雄升级：金色光环 0.6s + 粒子上升 +「千子连长 Lv.N」+ 升级提示音
static func hero_levelup(pos: Vector2, level: int) -> void:
	var parent := fx_root()
	if parent != null:
		var ring := RingBurstFx.new()
		ring.setup(pos, 120.0, Color(1.0, 0.85, 0.4), 0.6)
		parent.add_child(ring)
		HitSparkFx.spawn(parent, pos + Vector2(0.0, -80.0), Color(1.0, 0.88, 0.45), 6, 0.45)
		text("千子连长 Lv.%d" % level, pos + Vector2(0.0, -120.0), Color(1.0, 0.88, 0.45), 26, 46.0, 1.0, parent)
	AudioManager.play("hero_levelup")

## 英雄阵亡：120ms 慢放感顿帧 + 6px 震屏 +「阵亡 · 15s 后复出」+ 低沉音（不暂停游戏；灰化由英雄负责）
static func hero_downed(pos: Vector2, revive_seconds := 15) -> void:
	HitStop.hit(HITSTOP_HERO_DOWN_MS, 0.15)
	shake(HERO_DOWN_SHAKE_TIME, HERO_DOWN_SHAKE)
	AudioManager.play("hero_die")
	var parent := fx_root()
	if parent != null:
		text("阵亡 · %ds 后复出" % revive_seconds, pos + Vector2(0.0, -120.0), Color(0.85, 0.82, 0.78), 24, 42.0, 1.4, parent)
