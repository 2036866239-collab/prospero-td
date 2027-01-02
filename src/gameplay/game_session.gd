class_name GameSession
extends Node2D
## 游戏会话根节点（组合根）。
## 职责：从 LevelData（LevelLoader 读 JSON 构建）建图与各系统；输入拾取与分发；
## 全局流程（暂停 / 加速 / 城门归零判负 / 觉醒结局演出 / 胜负收尾）。
## 注意：本节点 process_mode = ALWAYS（觉醒演出在暂停中也要跑震屏/补间），
##       所有玩法子节点显式设为 PAUSABLE，这样 get_tree().paused 只冻结玩法、不冻结 HUD 与演出。

const SLOT_PICK_RADIUS := 62.0
const MAP_CENTER := Vector2(1280, 720)
const ENEMY_PICK_PAD := 18.0
const SPRITE_SITTING := "res://assets/original/sprites/magnus_sitting.png"
const SPRITE_AWAKENED := "res://assets/original/sprites/magnus_awakened.png"
const FX_BLAST_ADD := "res://assets/original/fx/fx_magnus_awakening_blast_additive.png"
const FX_BLAST_ALPHA := "res://assets/original/fx/fx_magnus_awakening_blast_alpha.png"
# v3 像素风演出素材（存在则优先；缺失回退到上面旧立绘/旧冲击图）
const MAGNUS_THRONE := "res://assets/original/anim/magnus_throne.png"
const MAGNUS_STAND := "res://assets/original/anim/magnus_stand.png"
const MAGNUS_RAGE := "res://assets/original/anim/magnus_rage.png"
const MAGNUS_BLAST := "res://assets/original/anim/magnus_blast.png"
# 常态（王座）立绘底边渐隐：底部 24% 平滑透明，融进金字塔台面（只在常态生效，觉醒 stand/rage 立绘不渐隐）
const MAGNUS_FADE_SHADER := """
shader_type canvas_item;
uniform float fade_start = 0.76;
void fragment() {
	COLOR.a *= 1.0 - smoothstep(fade_start, 1.0, UV.y);
}
"""
# BGM/过场曲路径见 AudioManager.BGM_PATH / CUE_PATH

var level: LevelData
var economy: Economy
var awakening: Awakening
var wave_director: WaveDirector
var build_system: BuildSystem
var sanctuary: Sanctuary
var hud: Hud
var hero: HeroUnit

var paths: Array[Path2D] = []
var slots: Array[TowerSlot] = []

var world_root: Node2D
var slots_root: Node2D
var enemies_root: Node2D
var towers_root: Node2D
var projectiles_root: Node2D
var fx_root: Node2D
var soldiers_root: Node2D

var _magnus: Sprite2D
var _magnus_fade_mat: ShaderMaterial = null
var _magnus_base_y := 0.0
var _camera: Camera2D = null
var _cutscene_shot: TextureRect
var _magnus_awake := false
var _magnus_time := 0.0
var _hovered_slot: TowerSlot = null

var _finished := false
var _awakening := false
var _skip_cutscene := false
var _skip_arm_at_ms := 0
var _kills := 0
var _autotest := false
var _waves_cleared := 0
static var _autotest_rounds := 0

const SHAKE_MAX_PX := 18.0        # 分层震屏叠加上限（微震 1~2px ~ 重击 6~14px，叠加 ≤ 18px）
const SHAKE_MAX_LAYERS := 12
# 分层震屏：[{duration, left, strength}]，多层叠加取和并夹上限；用真实时间衰减（顿帧中也能震）
var _shakes: Array[Dictionary] = []
var _shake_clock := 0.0
var _last_real_usec := 0
var _boss_intro_done := false
var _unlocked_lanes: Dictionary = {}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_to_group("game_session")
	Feel.configure_from_args()
	HitStop.reset()
	HitStop.set_blocked(false)
	HitStop.set_speed(1.0)
	_last_real_usec = Time.get_ticks_usec()
	# 命令行 --level2 直接进第二关（自测/调试）；正常流程由主菜单设置 LevelLoader.selected_level
	if "--level2" in OS.get_cmdline_user_args():
		LevelLoader.selected_level = LevelLoader.LEVEL02_ID
	level = LevelLoader.current_level()
	for i in level.lane_names.size():
		var w := level.lane_unlock_wave[i] if i < level.lane_unlock_wave.size() else 1
		_unlocked_lanes[level.lane_names[i]] = w <= 1
	_build_map()
	_camera = Camera2D.new()
	_camera.position = MAP_CENTER
	add_child(_camera)
	_camera.make_current()

	economy = Economy.new()
	economy.name = "Economy"
	add_child(economy)

	awakening = Awakening.new()
	awakening.name = "Awakening"
	awakening.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(awakening)
	awakening.setup(level)

	wave_director = WaveDirector.new()
	wave_director.name = "WaveDirector"
	wave_director.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(wave_director)
	wave_director.setup(level.waves, enemies_root, paths,
			level.first_wave_delay, level.between_wave_delay, level.rush_bonus)

	build_system = BuildSystem.new()
	build_system.name = "BuildSystem"
	add_child(build_system)
	build_system.configure(economy, slots, towers_root, projectiles_root, fx_root, soldiers_root, paths)

	if level.has_sanctuary:
		sanctuary = Sanctuary.new()
		sanctuary.name = "Sanctuary"
		sanctuary.position = level.sanctuary_pos
		sanctuary.fx_parent = fx_root
		sanctuary.configure(level)
		world_root.add_child(sanctuary)

	hud = Hud.new()
	hud.name = "Hud"
	add_child(hud)

	hero = HeroUnit.new()
	hero.name = "Hero"
	world_root.add_child(hero)
	var hero_anchor := Vector2(1660.0, 640.0)
	if LevelLoader.current_level_id() == LevelLoader.LEVEL02_ID:
		hero_anchor = Vector2(level.beacon_anchor.x, level.beacon_anchor.y + 300.0)
	hero.setup(hero_anchor, fx_root)

	economy.setup(level.starting_gold, level.gate_hp)

	# 连接 EventBus（全局单例）必须用成员方法，节点释放时 Godot 自动断开；不要用捕获 self 的 lambda
	EventBus.next_wave_requested.connect(_on_next_wave_requested)
	EventBus.hero_skill_requested.connect(_on_hero_skill_requested)
	EventBus.speed_requested.connect(_on_speed_requested)
	EventBus.victory.connect(_on_victory)
	EventBus.defeat.connect(_on_defeat)
	EventBus.gate_depleted.connect(_on_gate_depleted)
	EventBus.awakening_full.connect(_on_awakening_full)
	EventBus.awakening_trigger_requested.connect(_on_awakening_trigger_requested)
	EventBus.enemy_died.connect(_on_enemy_died_count)
	EventBus.enemy_spawned.connect(_on_enemy_spawned_feedback)
	EventBus.enemy_leaked.connect(_on_enemy_leaked_feedback)
	EventBus.wave_started.connect(_on_wave_started_log)
	EventBus.wave_cleared.connect(_on_wave_cleared_log)
	EventBus.wave_phase_changed.connect(_on_wave_phase_changed)

	AudioManager.play_music(AudioManager.BGM_PATH)

	var cmd_args := OS.get_cmdline_user_args()
	if LevelLoader.current_level_id() == LevelLoader.LEVEL01_ID \
			and not ("--autotest" in cmd_args or "--uitest" in cmd_args or "--cutscene" in cmd_args):
		_start_opening_dialogue()

	if "--autotest" in OS.get_cmdline_user_args():
		_start_autotest()
	elif "--cutscene" in OS.get_cmdline_user_args():
		_cutscene_preview()
	elif "--uitest" in OS.get_cmdline_user_args():
		_uitest()

func _start_opening_dialogue() -> void:
	var dlg := OpeningDialogue.new()
	dlg.name = "OpeningDialogue"
	add_child(dlg)
	get_tree().paused = true
	dlg.finished.connect(_on_opening_dialogue_finished)

func _on_opening_dialogue_finished() -> void:
	get_tree().paused = false

func _exit_tree() -> void:
	HitStop.reset()
	Engine.time_scale = 1.0
	get_tree().paused = false

# ---------------------------------------------------------------- 地图构建

func _build_map() -> void:
	world_root = Node2D.new()
	world_root.name = "World"
	world_root.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(world_root)

	var bg := Sprite2D.new()
	bg.name = "Background"
	bg.texture = level.background
	bg.modulate = Color(0.91, 0.90, 0.88)
	bg.centered = false
	world_root.add_child(bg)

	slots_root = _make_layer("Slots", 2)
	enemies_root = _make_layer("Enemies", 5)
	enemies_root.y_sort_enabled = true
	towers_root = _make_layer("Towers", 10)
	projectiles_root = _make_layer("Projectiles", 20)
	fx_root = _make_layer("Fx", 30)
	fx_root.add_to_group("fx_layer")
	soldiers_root = _make_layer("Soldiers", 7)
	soldiers_root.y_sort_enabled = true

	if level.has_magnus:
		# 马格努斯常规叠层（右上金字塔顶，坐姿呼吸；觉醒时切换立绘并放大）
		_magnus = Sprite2D.new()
		_magnus.name = "MagnusOverlay"
		_magnus.z_index = 16
		var thr_path := MAGNUS_THRONE if ResourceLoader.exists(MAGNUS_THRONE) else SPRITE_SITTING
		var thr_h := level.magnus_throne_height if ResourceLoader.exists(MAGNUS_THRONE) else 260.0
		var fade_sh := Shader.new()
		fade_sh.code = MAGNUS_FADE_SHADER
		_magnus_fade_mat = ShaderMaterial.new()
		_magnus_fade_mat.shader = fade_sh
		_magnus_fade_mat.set_shader_parameter("fade_start", 0.76)
		_apply_magnus_sprite(thr_path, thr_h)
		_magnus.position = level.magnus_anchor
		_magnus_base_y = level.magnus_anchor.y
		world_root.add_child(_magnus)

	# 双 lane：main + north（第 5 波开启），各自一条 Path2D
	for path_index in level.paths.size():
		var path := Path2D.new()
		var lane_name: String = level.lane_names[path_index] if path_index < level.lane_names.size() else str(path_index)
		path.name = "Lane_%s" % lane_name
		var curve := Curve2D.new()
		for p in level.paths[path_index]:
			curve.add_point(p)
		path.curve = curve
		world_root.add_child(path)
		paths.append(path)

	for i in level.tower_slots.size():
		var s := TowerSlot.new()
		s.name = "Slot%d" % (i + 1)
		s.position = level.tower_slots[i]
		slots_root.add_child(s)
		slots.append(s)

func _make_layer(layer_name: String, z: int) -> Node2D:
	var n := Node2D.new()
	n.name = layer_name
	n.z_index = z
	world_root.add_child(n)
	return n

func _apply_magnus_sprite(path: String, display_height: float) -> void:
	if not ResourceLoader.exists(path):
		return
	var tex := load(path) as Texture2D
	if tex == null:
		return
	_magnus.texture = tex
	var s := display_height / float(maxi(tex.get_height(), 1))
	_magnus.scale = Vector2(s, s)
	# bottom-center 锚点：节点位置 = 脚底中心
	_magnus.offset = Vector2(0.0, -tex.get_height() * 0.5)
	_magnus.texture_filter = UiStyle.texture_filter_for(path)
	_magnus.material = _magnus_fade_mat if path == MAGNUS_THRONE else null

# ---------------------------------------------------------------- 每帧：震屏 / 呼吸 / 悬停

func _process(delta: float) -> void:
	# 震屏用真实时间（unscaled）：顿帧 / 暂停中镜头仍能震动；玩法计时仍走受 time_scale 影响的 delta
	var now := Time.get_ticks_usec()
	var real_dt := clampf(float(now - _last_real_usec) / 1000000.0, 0.0, 0.1)
	_last_real_usec = now
	_update_shake(real_dt)
	if _magnus != null and not _magnus_awake and not get_tree().paused:
		_magnus_time += delta
		_magnus.position.y = _magnus_base_y + sin(_magnus_time * 1.3) * 3.0
	_update_hover()

## 追加一层震屏（duration 秒，strength 逻辑像素）。多层叠加（如重击 + 漏怪）取振幅之和，夹在 ≤ 18px。
func shake(duration: float, strength: float) -> void:
	if duration <= 0.0 or strength <= 0.0:
		return
	_shakes.append({
		"duration": duration,
		"left": duration,
		"strength": minf(strength, SHAKE_MAX_PX),
	})
	if _shakes.size() > SHAKE_MAX_LAYERS:
		_shakes.pop_front()

func _update_shake(dt: float) -> void:
	if _shakes.is_empty():
		_apply_shake_offset(Vector2.ZERO)
		return
	_shake_clock += dt
	var amp_sum := 0.0
	for i in range(_shakes.size() - 1, -1, -1):
		var s: Dictionary = _shakes[i]
		s["left"] = float(s["left"]) - dt
		if float(s["left"]) <= 0.0:
			_shakes.remove_at(i)
			continue
		var k: float = float(s["left"]) / maxf(float(s["duration"]), 0.01)
		amp_sum += float(s["strength"]) * k * k   # 二次缓出，衰减平滑
	var amp := minf(amp_sum, SHAKE_MAX_PX)
	if amp <= 0.05:
		_apply_shake_offset(Vector2.ZERO)
		return
	# 双频正弦平滑摆动（避免逐帧纯随机抖动）
	var ox := sin(_shake_clock * 61.0) * 0.6 + sin(_shake_clock * 127.0 + 1.7) * 0.4
	var oy := sin(_shake_clock * 53.0 + 0.9) * 0.6 + sin(_shake_clock * 113.0 + 2.3) * 0.4
	_apply_shake_offset(Vector2(ox, oy) * amp)

func _apply_shake_offset(offset: Vector2) -> void:
	_camera.offset = -offset
	if is_instance_valid(_cutscene_shot):
		_cutscene_shot.position = offset

func _update_hover() -> void:
	var target: TowerSlot = null
	if not (get_tree().paused or _finished or _awakening):
		target = _pick_slot(get_global_mouse_position())
	if target != _hovered_slot:
		if _hovered_slot != null and is_instance_valid(_hovered_slot):
			_hovered_slot.hovered = false
		_hovered_slot = target
		if _hovered_slot != null:
			_hovered_slot.hovered = true

# ---------------------------------------------------------------- 输入拾取

func _unhandled_input(event: InputEvent) -> void:
	# 原体之怒演出可跳过（前 1 秒不可跳，防误触）；必须放在暂停/演出提前 return 之前
	if _awakening and not _finished and not _skip_cutscene and Time.get_ticks_msec() >= _skip_arm_at_ms:
		var skip_pressed := false
		if event is InputEventMouseButton and event.pressed:
			skip_pressed = (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT
		elif event is InputEventKey and event.pressed and not event.echo:
			var key := (event as InputEventKey).keycode
			skip_pressed = key == KEY_SPACE or key == KEY_ENTER
		if skip_pressed:
			_skip_cutscene = true
			return
	if _finished or _awakening or get_tree().paused:
		return
	if event is InputEventMouseButton and event.pressed:
		var mb := event as InputEventMouseButton
		var world := get_canvas_transform().affine_inverse() * mb.position
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if hero != null and hero.hit_test(world):
				EventBus.deselect_requested.emit()
				hero.set_selected(true)
				return
			_handle_left_click(world)
		elif mb.button_index == MOUSE_BUTTON_RIGHT:
			EventBus.deselect_requested.emit()
			if sanctuary != null:
				sanctuary.cancel_preview()
			if hero != null and hero.alive and hero.selected:
				var e := _pick_enemy(world)
				if e != null:
					hero.attack_target(e)
				else:
					hero.set_move_target(world)
	elif event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if key == KEY_ESCAPE:
			EventBus.deselect_requested.emit()
			if sanctuary != null:
				sanctuary.cancel_preview()
			if hero != null:
				hero.set_selected(false)
		elif hero != null and hero.alive:
			if key == KEY_Q:
				hero.cast_q(get_global_mouse_position())
			elif key == KEY_E:
				hero.cast_e(get_global_mouse_position())
			elif key == KEY_1:
				EventBus.deselect_requested.emit()
				hero.set_selected(true)
			elif key == KEY_2:
				hero.toggle_mode()

func _on_hero_skill_requested(skill: String) -> void:
	if hero == null or not hero.alive:
		return
	if skill == "q":
		hero.cast_q(get_global_mouse_position())
	elif skill == "e":
		hero.cast_e(get_global_mouse_position())
	elif skill == "mode":
		hero.toggle_mode()

func _handle_left_click(pos: Vector2) -> void:
	# 1) 圣所就绪时，点敌人选定目标，再点一次确认释放光柱
	if sanctuary != null and sanctuary.is_ready():
		var enemy := _pick_enemy(pos)
		if enemy != null and sanctuary.request_fire_at(enemy):
			return
	# 2) 空塔位 vs 塔：点击点离空塔位中心更近就优先选塔位（修复塔体命中圈抢占相邻空位点击）
	var slot := _pick_slot(pos)
	var tower := _pick_tower(pos)
	if slot != null and (tower == null or pos.distance_to(slot.global_position) <= pos.distance_to(tower.global_position)):
		EventBus.slot_clicked.emit(slot)
		return
	if tower != null:
		EventBus.tower_clicked.emit(tower)
		return
	# 3) 点圣所本体：给出状态提示
	if sanctuary != null and sanctuary.hit_test(pos):
		if sanctuary.is_ready():
			EventBus.hint_requested.emit("圣所已就绪：点敌人选定目标，再点一次释放光柱")
		else:
			EventBus.hint_requested.emit("圣所充能中……")
		return
	if sanctuary != null:
		sanctuary.cancel_preview()
	if hero != null:
		hero.set_selected(false)
	EventBus.ground_clicked.emit()

func _pick_enemy(pos: Vector2) -> Enemy:
	var best: Enemy = null
	var best_d := INF
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		var c: Vector2 = e.global_position + Vector2(0, -e.data.display_height * 0.45)
		var r: float = e.data.display_height * 0.5 + ENEMY_PICK_PAD
		var d := c.distance_to(pos)
		if d <= r and d < best_d:
			best_d = d
			best = e
	return best

func _pick_tower(point: Vector2) -> Tower:
	for i in range(towers_root.get_child_count() - 1, -1, -1):
		var t = towers_root.get_child(i)
		if t is Tower and t.hit_test(point):
			return t
	return null

func _pick_slot(point: Vector2) -> TowerSlot:
	var best: TowerSlot = null
	var best_d := SLOT_PICK_RADIUS
	for s in slots:
		if s.occupied:
			continue
		var d := s.global_position.distance_to(point)
		if d < best_d:
			best_d = d
			best = s
	return best

# ---------------------------------------------------------------- 流程 / 日志

func _on_next_wave_requested() -> void:
	if _finished or _awakening or get_tree().paused:
		return
	var bonus := wave_director.request_start_now()
	if bonus > 0:
		economy.add_gold(bonus)
		EventBus.hint_requested.emit("提前开战奖励 +%d 金" % bonus)

func _on_speed_requested(multiplier: float) -> void:
	# 倍速交给 HitStop 维护 base_scale（顿帧期间只改 base，结束后恢复生效）
	HitStop.set_speed(clampf(multiplier, 0.25, 4.0))

func _on_enemy_died_count(_enemy, _reward: int) -> void:
	_kills += 1

## 漏怪反馈：震屏 10px 0.3s + 城门红闪 + 边缘红晕 + 尘土 +「城门 -X」（每漏一次走 Feel.leak 一次）
func _on_enemy_leaked_feedback(_enemy, cost: int) -> void:
	Feel.leak(_gate_position(), cost)

func _gate_position() -> Vector2:
	if level != null and level.paths.size() > 0:
		var pts: PackedVector2Array = level.paths[0]
		if pts.size() > 0:
			return pts[pts.size() - 1]
	return Vector2(1840, 556)

## Boss 登场名条（第 8 波黎曼·鲁斯生成时触发一次）
func _on_enemy_spawned_feedback(enemy) -> void:
	if _boss_intro_done or enemy == null or not is_instance_valid(enemy):
		return
	if enemy.data != null and enemy.data.is_boss:
		_boss_intro_done = true
		Feel.boss_intro(enemy)

## HUD 金币图标中心（世界坐标 == 屏幕逻辑坐标，无镜头时）；击杀金币飞向这里
func hud_gold_target() -> Vector2:
	if hud != null and is_instance_valid(hud) and hud.has_method("gold_icon_center"):
		return hud.gold_icon_center()
	return Vector2(67.0, 67.0)

## 某条 lane（按 paths 下标）当前是否已解锁（兵营选集结点用）
func is_lane_unlocked(path_index: int) -> bool:
	if path_index < 0 or path_index >= level.lane_names.size():
		return true
	var w := level.lane_unlock_wave[path_index] if path_index < level.lane_unlock_wave.size() else 1
	# 开局前 wave_index() 为 -1：按「下一波 = 第 1 波」算，保证 unlock_wave=1 的主路开局即可用
	# （否则兵营找不到任何已解锁路线，集结点会留在 (0,0)，士兵径直走向地图边缘）
	return w <= maxi(wave_director.wave_index() + 1, 1)

func _on_wave_started_log(index: int, total: int, title: String) -> void:
	Feel.wave_start(index, title)   # 屏边暗角脉冲 0.3s（横幅/号角由 HUD/AudioManager 订阅 wave_started）
	print("[wave] 第 %d/%d 波「%s」开始 (gold=%d gate=%d kill=%d awakening=%.0f)" % [
		index + 1, total, title, economy.gold, economy.gate_hp, _kills, awakening.value])

func _on_wave_phase_changed(in_wave: bool) -> void:
	for s in slots:
		if is_instance_valid(s):
			s.combat_dim = in_wave

func _on_wave_cleared_log(index: int) -> void:
	_waves_cleared += 1
	# 清波奖励金币
	if index >= 0 and index < level.wave_clear_gold.size():
		var bonus: int = level.wave_clear_gold[index]
		if bonus > 0:
			economy.add_gold(bonus)
			EventBus.hint_requested.emit("波次清除奖励 +%d 金" % bonus)
			Feel.wave_clear(bonus)   # 奖励金币飘字/光点 +「波次奖励 +X」+ 清脆提示音
	print("[wave] 第 %d 波清除 (gold=%d gate=%d kill=%d towers=%d awakening=%.0f)" % [
		index + 1, economy.gold, economy.gate_hp, _kills,
		get_tree().get_nodes_in_group("towers").size(), awakening.value])

func _on_gate_depleted() -> void:
	# 延后一帧判断：让本次漏怪的觉醒加成先生效（"城门归零且觉醒条未满"才判负）
	_check_gate_depleted.call_deferred()

func _check_gate_depleted() -> void:
	if _finished or _awakening:
		return
	if awakening.is_full() or awakening.value >= awakening.max_value:
		_start_awakening()
		return
	EventBus.defeat.emit()

# ---------------------------------------------------------------- 觉醒结局

func _on_awakening_full() -> void:
	_start_awakening()

func _on_awakening_trigger_requested() -> void:
	if _finished or _awakening:
		return
	_start_awakening()

func _start_awakening() -> void:
	if _finished or _awakening:
		return
	_awakening = true
	_skip_cutscene = false
	_skip_arm_at_ms = Time.get_ticks_msec() + 1000
	HitStop.set_blocked(true)
	HitStop.set_speed(1.0)
	Engine.time_scale = 1.0
	get_tree().paused = true
	EventBus.awakening_started.emit()
	if level.has_magnus:
		print("[awakening] 原体之怒触发（第 %d 波, kills=%d, gate=%d）" % [wave_director.wave_index() + 1, _kills, economy.gate_hp])
	else:
		print("[awakening] 信标点亮（第 %d 波, kills=%d, gate=%d）" % [wave_director.wave_index() + 1, _kills, economy.gate_hp])
	# 清场：所有敌人（含正在死亡淡出的残骸）、飞行中的弹道、飘字与特效全部立即移除
	for e in Enemy.active.duplicate():
		if is_instance_valid(e):
			e.queue_free()
	for c in projectiles_root.get_children():
		c.queue_free()
	for c in fx_root.get_children():
		c.queue_free()
	# 兵营士兵也隐藏，避免定格在画面里
	for s in BarracksSoldier.active.duplicate():
		if is_instance_valid(s):
			s.visible = false
	if level.has_magnus:
		await _play_awakening_sequence()
	else:
		await _play_beacon_ending_sequence()
	EventBus.victory.emit()

## 演出可中断等待：按真实帧时间累计，_skip_cutscene 置位时立即返回（GameSession 为 ALWAYS，暂停中照跑）
func _cutscene_wait(seconds: float) -> void:
	var left := seconds
	while left > 0.0 and not _skip_cutscene:
		await get_tree().process_frame
		left -= get_process_delta_time()

func _kill_tweens(tweens: Array) -> void:
	for tw in tweens:
		if tw != null and tw is Tween and (tw as Tween).is_valid():
			(tw as Tween).kill()

## 原体觉醒高潮演出（v3）：镜头推近马格努斯 → 暗场 → 王座→起身→暴怒三态切换 + 字幕台词
## → 冲击波 → 字幕结语 → 镜头拉回 → 交给 HUD 结算。全程树处于 paused（GameSession 自身 ALWAYS，所以补间/计时照跑）。
const KEYART_CLOSE := "res://assets/original/anim/magnus_rage_closeup.png"
const KEYART_FULL := "res://assets/original/anim/magnus_rage_awakened.png"

## 原体之怒高潮演出（v3.3）：撤掉 AI 视频，改为两张即梦像素主视觉的"双镜头静帧演出"：
## 镜头一（特写，缓慢推近）→ 闪光 → 镜头二（全身立于金金字塔、光焰双翼），配台词字幕、闪电闪白与震屏。
## 图片缺失或 headless 时回退到像素三态演出。
func _play_awakening_sequence() -> void:
	var use_art := ResourceLoader.exists(KEYART_CLOSE) and ResourceLoader.exists(KEYART_FULL) and DisplayServer.get_name() != "headless"
	if not use_art:
		await _play_awakening_sequence_fallback()
		return
	_magnus_awake = true
	shake(1.4, 8.0)

	var layer := CanvasLayer.new()
	layer.layer = 8
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(layer)
	var shot := TextureRect.new()
	shot.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shot.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	shot.position = Vector2.ZERO
	shot.size = Vector2(2560, 1440)
	shot.pivot_offset = Vector2(1280, 720)
	shot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shot.modulate.a = 0.0
	layer.add_child(shot)
	_cutscene_shot = shot
	# 闪白层（闪电/冲击）
	var flash := ColorRect.new()
	flash.color = Color(0.75, 0.95, 1.0, 0.0)
	flash.size = Vector2(2560, 1440)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(flash)

	# ---------- 镜头一：特写（缓慢推近），压迫感 ----------
	shot.texture = load(KEYART_CLOSE) as Texture2D
	shot.scale = Vector2(1.0, 1.0)
	var tw_a := create_tween()
	tw_a.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_a.set_parallel(true)
	tw_a.tween_property(shot, "modulate:a", 1.0, 0.35)
	tw_a.tween_property(shot, "scale", Vector2(1.07, 1.07), 2.6).set_trans(Tween.TRANS_SINE)
	await _cutscene_wait(0.45)
	if _skip_cutscene:
		_kill_tweens([tw_a])
		_cutscene_shot = null
		layer.queue_free()
		return
	EventBus.cutscene_line.emit("马格努斯：「……我看见了火。」")
	await _cutscene_wait(2.25)
	if _skip_cutscene:
		_kill_tweens([tw_a])
		_cutscene_shot = null
		layer.queue_free()
		return

	# ---------- 转场：青色闪白 + 震屏，切到镜头二 ----------
	flash.color.a = 0.85
	shake(0.45, 16.0)
	await _cutscene_wait(0.12)
	if _skip_cutscene:
		_kill_tweens([tw_a])
		_cutscene_shot = null
		layer.queue_free()
		return
	shot.texture = load(KEYART_FULL) as Texture2D
	shot.scale = Vector2(1.09, 1.09)
	var tw_f := create_tween()
	tw_f.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_f.tween_property(flash, "color:a", 0.0, 0.5)
	var tw_b := create_tween()
	tw_b.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_b.tween_property(shot, "scale", Vector2(1.0, 1.0), 3.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	EventBus.cutscene_line.emit("马格努斯：「这一次，没有人能再让我沉默！」")
	# 中段两道细闪电闪白 + 轻震
	await _cutscene_wait(0.9)
	if _skip_cutscene:
		_kill_tweens([tw_a, tw_f, tw_b])
		_cutscene_shot = null
		layer.queue_free()
		return
	flash.color.a = 0.28
	var tw_l1 := create_tween()
	tw_l1.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_l1.tween_property(flash, "color:a", 0.0, 0.22)
	shake(0.18, 7.0)
	await _cutscene_wait(1.25)
	if _skip_cutscene:
		_kill_tweens([tw_a, tw_f, tw_b, tw_l1])
		_cutscene_shot = null
		layer.queue_free()
		return
	flash.color.a = 0.22
	var tw_l2 := create_tween()
	tw_l2.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_l2.tween_property(flash, "color:a", 0.0, 0.2)
	shake(0.15, 6.0)
	await _cutscene_wait(0.75)
	if _skip_cutscene:
		_kill_tweens([tw_a, tw_f, tw_b, tw_l1, tw_l2])
		_cutscene_shot = null
		layer.queue_free()
		return

	# ---------- 收尾：结语字幕 → 渐暗交给结算 ----------
	EventBus.cutscene_line.emit("普罗斯佩罗仍在燃烧。但千子逃过了灭亡。")
	await _cutscene_wait(1.7)
	if _skip_cutscene:
		_kill_tweens([tw_a, tw_f, tw_b, tw_l1, tw_l2])
		_cutscene_shot = null
		layer.queue_free()
		return
	var tw_end := create_tween()
	tw_end.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_end.set_parallel(true)
	tw_end.tween_property(shot, "modulate:a", 0.0, 0.45)
	await _cutscene_wait(0.5)
	_kill_tweens([tw_a, tw_f, tw_b, tw_l1, tw_l2, tw_end])
	_cutscene_shot = null
	layer.queue_free()

func _play_awakening_sequence_fallback() -> void:
	_magnus_awake = true
	# --- 镜头：从全景推到马格努斯 ---
	# 推镜目标：1.8 倍；镜头中心必须夹在世界 2560×1440 内，否则世界边缘外会露出黑边
	var zoom_target := 1.8
	var half := Vector2(1280.0 / zoom_target, 720.0 / zoom_target)
	var focus := _magnus.position + Vector2(-140.0, -100.0)
	focus.x = clampf(focus.x, half.x, 2560.0 - half.x)
	focus.y = clampf(focus.y, half.y, 1440.0 - half.y)
	var tw_cam := create_tween()
	tw_cam.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_cam.set_parallel(true)
	tw_cam.tween_property(_camera, "position", focus, 1.0).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw_cam.tween_property(_camera, "zoom", Vector2(zoom_target, zoom_target), 1.0).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)

	# --- 暗场遮罩（世界层之上、HUD 之下） ---
	var dim_layer := CanvasLayer.new()
	dim_layer.layer = 7
	add_child(dim_layer)
	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.01, 0.03, 0.0)
	dim.size = Vector2(2560, 1440)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim_layer.add_child(dim)
	var tw_dim := create_tween()
	tw_dim.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_dim.tween_property(dim, "color:a", 0.42, 0.9)
	shake(1.6, 9.0)
	var blast_layer: CanvasLayer = null
	var tweens: Array[Tween] = [tw_cam, tw_dim]

	# 阶段 1：王座上的马格努斯开口
	await _cutscene_wait(1.05)
	if _skip_cutscene:
		_cleanup_fallback_cutscene(dim_layer, blast_layer, tweens)
		return
	EventBus.cutscene_line.emit("马格努斯：「……我看见了火。」")
	await _cutscene_wait(1.4)
	if _skip_cutscene:
		_cleanup_fallback_cutscene(dim_layer, blast_layer, tweens)
		return

	# 阶段 2：起身
	var stand_path := MAGNUS_STAND if ResourceLoader.exists(MAGNUS_STAND) else SPRITE_AWAKENED
	var stand_h := level.magnus_stand_height if ResourceLoader.exists(MAGNUS_STAND) else 390.0
	_apply_magnus_sprite(stand_path, stand_h)
	shake(0.35, 9.0)
	EventBus.cutscene_line.emit("马格努斯：「尼凯亚的禁令……我打破了它。」")
	await _cutscene_wait(1.45)
	if _skip_cutscene:
		_cleanup_fallback_cutscene(dim_layer, blast_layer, tweens)
		return

	# 阶段 3：暴怒 + 冲击波
	var rage_path := MAGNUS_RAGE if ResourceLoader.exists(MAGNUS_RAGE) else SPRITE_AWAKENED
	var rage_h := level.magnus_rage_height if ResourceLoader.exists(MAGNUS_RAGE) else 390.0
	_apply_magnus_sprite(rage_path, rage_h)
	shake(0.8, 20.0)
	EventBus.cutscene_line.emit("马格努斯：「这一次，没有人能再让我沉默！」")

	blast_layer = CanvasLayer.new()
	blast_layer.layer = 8
	add_child(blast_layer)
	var blast_node: Sprite2D = null
	if ResourceLoader.exists(MAGNUS_BLAST):
		blast_node = _make_blast_sprite(MAGNUS_BLAST, true, Vector2(2.0, 2.0))   # 1280x720 → 全屏 2560x1440
		blast_layer.add_child(blast_node)
	else:
		# 回退旧全屏冲击图（1792x1024 → 放大到 2560x1440）
		var add_sprite := _make_blast_sprite(FX_BLAST_ADD, true, Vector2(1.4286, 1.4286))
		var alpha_sprite := _make_blast_sprite(FX_BLAST_ALPHA, false, Vector2(1.4286, 1.4286))
		blast_layer.add_child(add_sprite)
		blast_layer.add_child(alpha_sprite)
		blast_node = add_sprite
		var tw_a := create_tween()
		tw_a.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
		tw_a.set_parallel(true)
		tw_a.tween_property(add_sprite, "modulate:a", 1.0, 0.25)
		tw_a.tween_property(alpha_sprite, "modulate:a", 1.0, 0.45)
		tweens.append(tw_a)
	if blast_node != null:
		var tw_b := create_tween()
		tw_b.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
		tw_b.tween_property(blast_node, "modulate:a", 1.0, 0.3)
		tweens.append(tw_b)
	await _cutscene_wait(1.25)
	if _skip_cutscene:
		_cleanup_fallback_cutscene(dim_layer, blast_layer, tweens)
		return

	# 阶段 4：结语字幕
	EventBus.cutscene_line.emit("普罗斯佩罗仍在燃烧。但千子逃过了灭亡。")
	await _cutscene_wait(1.5)
	if _skip_cutscene:
		_cleanup_fallback_cutscene(dim_layer, blast_layer, tweens)
		return

	# --- 收尾：镜头拉回、遮罩与特效淡出 ---
	var tw_end := create_tween()
	tw_end.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_end.set_parallel(true)
	tw_end.tween_property(_camera, "zoom", Vector2.ONE, 0.8).set_trans(Tween.TRANS_CUBIC)
	tw_end.tween_property(_camera, "position", MAP_CENTER, 0.8).set_trans(Tween.TRANS_CUBIC)
	tw_end.tween_property(dim, "color:a", 0.0, 0.8)
	tweens.append(tw_end)
	if blast_node != null:
		var tw_fade := create_tween()
		tw_fade.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
		tw_fade.tween_property(blast_node, "modulate:a", 0.0, 0.9)
		tweens.append(tw_fade)
	await _cutscene_wait(0.85)
	if _skip_cutscene:
		_cleanup_fallback_cutscene(dim_layer, blast_layer, tweens)
		return
	dim_layer.queue_free()
	blast_layer.queue_free()

## 第二关结局演出：镜头推近中央祭坛的水晶方尖碑（信标），紫光 + 震屏 + 两句字幕 → 镜头拉回。
## 此时树处于 paused（GameSession 自身 ALWAYS，补间/计时照跑）；可被 _skip_cutscene 跳过。
func _play_beacon_ending_sequence() -> void:
	shake(1.2, 8.0)
	EventBus.flash_requested.emit(Color(0.72, 0.5, 1.0), 0.55, 0.5)
	var zoom_target := 1.25
	var half := Vector2(1280.0 / zoom_target, 720.0 / zoom_target)
	var focus := level.beacon_anchor
	focus.x = clampf(focus.x, half.x, 2560.0 - half.x)
	focus.y = clampf(focus.y, half.y, 1440.0 - half.y)
	var tw_cam := create_tween()
	tw_cam.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_cam.set_parallel(true)
	tw_cam.tween_property(_camera, "position", focus, 0.9).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw_cam.tween_property(_camera, "zoom", Vector2(zoom_target, zoom_target), 0.9).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	EventBus.cutscene_line.emit("信标亮起，紫光照亮了巫师之星的荒原。")
	await _cutscene_wait(1.7)
	if _skip_cutscene:
		_kill_tweens([tw_cam])
		_restore_camera()
		return
	shake(0.6, 6.0)
	EventBus.flash_requested.emit(Color(0.85, 0.7, 1.0), 0.4, 0.45)
	EventBus.cutscene_line.emit("信标亮起，千子在这颗星球扎下了根。")
	await _cutscene_wait(1.6)
	if _skip_cutscene:
		_kill_tweens([tw_cam])
		_restore_camera()
		return
	var tw_back := create_tween()
	tw_back.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw_back.set_parallel(true)
	tw_back.tween_property(_camera, "zoom", Vector2.ONE, 0.7).set_trans(Tween.TRANS_CUBIC)
	tw_back.tween_property(_camera, "position", MAP_CENTER, 0.7).set_trans(Tween.TRANS_CUBIC)
	await _cutscene_wait(0.75)
	if _skip_cutscene:
		_kill_tweens([tw_back])
		_restore_camera()
		return
	_restore_camera()

func _restore_camera() -> void:
	if _camera != null:
		_camera.zoom = Vector2.ONE
		_camera.position = MAP_CENTER

## 跳过演出时的清理：停掉补间、镜头立即复位、释放暗场/冲击波层
func _cleanup_fallback_cutscene(dim_layer: CanvasLayer, blast_layer: CanvasLayer, tweens: Array[Tween]) -> void:
	_kill_tweens(tweens)
	if _camera != null:
		_camera.zoom = Vector2.ONE
		_camera.position = MAP_CENTER
	if dim_layer != null and is_instance_valid(dim_layer):
		dim_layer.queue_free()
	if blast_layer != null and is_instance_valid(blast_layer):
		blast_layer.queue_free()
	_cutscene_shot = null

func _make_blast_sprite(path: String, additive: bool, p_scale := Vector2.ONE) -> Sprite2D:
	var s := Sprite2D.new()
	if ResourceLoader.exists(path):
		s.texture = load(path)
	s.centered = false
	s.position = Vector2.ZERO
	s.scale = p_scale
	s.modulate.a = 0.0
	if path.contains("/anim/"):
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if additive:
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		s.material = mat
	return s

func _on_victory() -> void:
	if _finished:
		return
	_finished = true
	HitStop.set_blocked(true)
	HitStop.set_speed(1.0)
	Engine.time_scale = 1.0
	get_tree().paused = true
	if level.has_magnus:
		print("[GameSession] 胜利：原体之怒，击杀 %d，城门耐久 %d/%d" % [_kills, economy.gate_hp, level.gate_hp])
	else:
		print("[GameSession] 胜利：信标亮起，击杀 %d，信标耐久 %d/%d" % [_kills, economy.gate_hp, level.gate_hp])
	if _autotest:
		_autotest_finish(true)

func _on_defeat() -> void:
	if _finished or _awakening:
		return
	_finished = true
	HitStop.set_blocked(true)
	HitStop.set_speed(1.0)
	Engine.time_scale = 1.0
	get_tree().paused = true
	if level.has_magnus:
		print("[GameSession] 失败：城门耐久归零，击杀 %d" % _kills)
	else:
		print("[GameSession] 失败：信标耐久归零，击杀 %d" % _kills)
	if _autotest:
		_autotest_finish(false)

# ---------------------------------------------------------------- 无头自测（-- --autotest）

func _start_autotest() -> void:
	GameSettings.difficulty = GameSettings.Difficulty.NORMAL
	_autotest = true
	print("[autotest] 第 %d 局启动：自动建塔 + 自动升级 + 自动开波" % (_autotest_rounds + 1))
	EventBus.enemy_leaked.connect(_on_autotest_leak)
	if "--shots" in OS.get_cmdline_user_args():
		_autotest_shots()
	await get_tree().process_frame
	await get_tree().process_frame
	var towers := Catalog.towers()
	var init_picks := [0, 1, 3]
	for i in mini(init_picks.size(), slots.size()):
		EventBus.slot_clicked.emit(slots[i])
		EventBus.build_requested.emit(towers[init_picks[i]])
		await get_tree().process_frame
	EventBus.deselect_requested.emit()
	_autotest_loop()

func _on_autotest_leak(e, cost: int) -> void:
	print("[leak] %s (-%d gate)" % [e.data.display_name, cost])

func _autotest_loop() -> void:
	var towers := Catalog.towers()
	while not _finished:
		await get_tree().create_timer(0.4).timeout
		if _finished:
			break
		var occupied := 0
		for s in slots:
			if s.occupied:
				occupied += 1
		var acted := false
		# 1) 先把前 6 个塔位按轮转塔种建满（红字→巫师→霜晶→方尖碑→烈火）
		if occupied < 6:
			acted = _autotest_try_build(towers)
		# 2) 然后有钱就升级已有塔
		if not acted:
			for t in get_tree().get_nodes_in_group("towers"):
				if is_instance_valid(t) and t.can_upgrade() and economy.can_afford(t.upgrade_cost()):
					EventBus.tower_clicked.emit(t)
					EventBus.upgrade_requested.emit()
					acted = true
					break
		# 3) 钱花不出去（升级不动）且攒到 150+ 时补新塔（最多铺到全部塔位）
		if not acted and occupied >= 6 and (economy.gold >= 150 or _autotest_all_maxed()):
			acted = _autotest_try_build(towers)
		# 立即开下一波（加速测试）
		EventBus.next_wave_requested.emit()

func _autotest_all_maxed() -> bool:
	for t in get_tree().get_nodes_in_group("towers"):
		if t.can_upgrade():
			return false
	return true

func _autotest_try_build(towers: Array[TowerData]) -> bool:
	var occupied := 0
	for s in slots:
		if s.occupied:
			occupied += 1
	# 轮转顺序：红字→巫师→霜晶→方尖碑→烈火→兵营
	var order := [0, 1, 3, 2, 4, 5]
	var want: TowerData = towers[order[occupied % order.size()]]
	if not economy.can_afford(want.build_cost()):
		return false
	for s in slots:
		if s.occupied:
			continue
		EventBus.slot_clicked.emit(s)
		EventBus.build_requested.emit(want)
		return true
	return false

## 开发用：窗口模式下定时保存 viewport 截图到 dev_shots/（配合 --shots 参数）
func _autotest_shots() -> void:
	var dir := ProjectSettings.globalize_path("res://dev_shots")
	DirAccess.make_dir_recursive_absolute(dir)
	var idx := 0
	while not _finished and idx < 150:
		await get_tree().create_timer(3.0).timeout
		if _finished:
			break
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var path := dir.path_join("shot_%02d.png" % idx)
		img.save_png(path)
		print("[shot] %s (%dx%d)" % [path, img.get_width(), img.get_height()])
		idx += 1

## 自测第一次胜利后自动重载场景再跑一局，验证重启/重试路径（EventBus 连接不泄漏、全局状态被清理）
func _autotest_finish(won: bool) -> void:
	if won and _waves_cleared != level.waves.size():
		push_error("自测预计清除 %d 波，实际清除 %d 波。" % [level.waves.size(), _waves_cleared])
		get_tree().quit(1)
		return
	print("[autotest] RESULT=%s kills=%d gold=%d gate=%d" % ["VICTORY" if won else "DEFEAT", _kills, economy.gold, economy.gate_hp])
	if "--shots" in OS.get_cmdline_user_args():
		# 等结算浮层淡入完成，截一张结局图
		await get_tree().create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		var dir := ProjectSettings.globalize_path("res://dev_shots")
		DirAccess.make_dir_recursive_absolute(dir)
		var img := get_viewport().get_texture().get_image()
		img.save_png(dir.path_join("shot_end_round%d.png" % (_autotest_rounds + 1)))
		print("[shot] end overlay saved")
	if won and _autotest_rounds < 1:
		_autotest_rounds += 1
		print("[autotest] 重载场景再跑一局……")
		get_tree().paused = false
		HitStop.reset()
		Engine.time_scale = 1.0
		get_tree().reload_current_scene()
		return
	if won:
		print("[autotest] ALL_PASS rounds=%d" % (_autotest_rounds + 1))
	get_tree().quit(0 if won else 1)


## 开发用：--cutscene 直接从开局跳进"原体之怒"高潮演出（配合 --shots 按时截图验证视频演出）
func _cutscene_preview() -> void:
	await get_tree().create_timer(1.2).timeout
	if "--shots" in OS.get_cmdline_user_args():
		_cutscene_preview_shots()
	_start_awakening()

func _cutscene_preview_shots() -> void:
	var dir := ProjectSettings.globalize_path("res://dev_shots")
	DirAccess.make_dir_recursive_absolute(dir)
	var times := [2.2, 4.0, 5.6, 7.2, 8.6, 9.8]
	var last := 0.0
	var idx := 0
	for t in times:
		await get_tree().create_timer(maxf(t - last, 0.05)).timeout
		last = t
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(dir.path_join("cut_%02d.png" % idx))
		print("[cutshot] %d" % idx)
		idx += 1
	get_tree().quit(0)


## 开发用：--uitest 检查每个塔位是否被 HUD 控件挡住点击
func _uitest() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var towers := Catalog.towers()
	# 状态1：无选中
	var blocked := await _uitest_report("none")
	# 状态2：选中一个空塔位（建造栏打开）
	var empty_slot: TowerSlot = null
	var built_slot: TowerSlot = slots[0]
	EventBus.slot_clicked.emit(built_slot)
	EventBus.build_requested.emit(towers[0])
	await get_tree().process_frame
	EventBus.deselect_requested.emit()
	await get_tree().process_frame
	for sl in slots:
		if not sl.occupied:
			empty_slot = sl
			break
	EventBus.slot_clicked.emit(empty_slot)
	await get_tree().process_frame
	await get_tree().process_frame
	blocked += await _uitest_report("build_bar")
	# 状态3：选中一座塔（塔面板打开）
	EventBus.tower_clicked.emit(built_slot.tower)
	await get_tree().process_frame
	await get_tree().process_frame
	blocked += await _uitest_report("tower_panel")
	get_tree().quit(0 if blocked == 0 else 1)

func _uitest_report(state: String) -> int:
	await get_tree().process_frame
	var controls: Array[Control] = []
	_collect_controls(hud._root, controls)
	var blocked := 0
	for i in slots.size():
		var p := slots[i].get_global_transform_with_canvas().origin
		var blocker := ""
		for c in controls:
			if not c.is_visible_in_tree():
				continue
			if c.mouse_filter == Control.MOUSE_FILTER_IGNORE:
				continue
			var local := c.get_global_transform_with_canvas().affine_inverse() * p
			if Rect2(Vector2.ZERO, c.size).has_point(local):
				blocker = "%s '%s' rect=%s" % [c.get_class(), c.name, str(c.get_global_rect())]
				blocked += 1
				break
		print("[uitest][%s] slot %d pos=%s -> %s" % [state, i + 1, str(p), ("BLOCKED by " + blocker) if blocker != "" else "free"])
	return blocked

func _collect_controls(n: Node, out: Array[Control]) -> void:
	if n is Control:
		out.append(n)
	for c in n.get_children():
		_collect_controls(c, out)
