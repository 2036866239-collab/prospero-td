class_name WaveDirector
extends Node
## 波次调度：按 WaveData 的时间表生成敌人（每组带 lane → path_index）；管理准备/间隔倒计时、
## 提前开战奖励、入口解锁广播、清场判定（只统计本波存活的敌人，含 Boss 召唤物）。
## 状态机：IDLE → PREP → ACTIVE → BETWEEN → ACTIVE ... → DONE

enum State { IDLE, PREP, ACTIVE, BETWEEN, DONE }

const RUSH_GOLD_PER_SECOND := 2.0   ## 立即开战奖励：每剩余 1 秒倒计时折合 2 金，上限为 rush_bonus

var waves: Array[WaveData] = []
var enemy_parent: Node2D
var paths: Array[Path2D] = []
var first_delay := 12.0
var between_delay := 8.0
var rush_bonus := 15

var state: State = State.IDLE

var _wave_index := -1
var _preview_emitted_for := -1             # 已广播预告的下一波下标（防重发）
var _plan_emitted := false                 # 波次总数只广播一次
var _spawn_queue: Array[Dictionary] = []   # {t: float, group: WaveGroup}，按 t 升序
var _spawn_elapsed := 0.0
var _countdown := 0.0
var _tracked: Array[Enemy] = []            # 本波出现的所有敌人（含 Boss 召唤物，通过 enemy_spawned 收集）

func _ready() -> void:
	EventBus.enemy_spawned.connect(_on_enemy_spawned)

func _on_enemy_spawned(enemy) -> void:
	if enemy is Enemy and not _tracked.has(enemy) and state == State.ACTIVE:
		_tracked.append(enemy)

func setup(p_waves: Array[WaveData], p_enemy_parent: Node2D, p_paths: Array[Path2D],
		p_first_delay: float, p_between_delay: float, p_rush_bonus: int) -> void:
	waves = p_waves
	enemy_parent = p_enemy_parent
	paths = p_paths
	first_delay = p_first_delay
	between_delay = p_between_delay
	rush_bonus = p_rush_bonus
	_wave_index = -1
	_preview_emitted_for = -1
	_plan_emitted = false
	_spawn_queue.clear()
	_tracked.clear()
	_countdown = first_delay
	if waves.is_empty():
		state = State.DONE
		push_error("关卡没有可用的波次配置。")
		EventBus.defeat.emit.call_deferred()
	else:
		state = State.PREP

func wave_index() -> int:
	return _wave_index

func total_waves() -> int:
	return waves.size()

## 当前倒计时对应的立即开战奖励：随剩余时间衰减，rush_bonus 为上限
func _current_rush_bonus() -> int:
	return mini(rush_bonus, maxi(0, int(ceil(maxf(_countdown, 0.0) * RUSH_GOLD_PER_SECOND))))

## 玩家请求立即开战。成功则返回奖励金币，否则返回 0。
func request_start_now() -> int:
	if state == State.PREP or state == State.BETWEEN:
		var bonus := _current_rush_bonus()
		start_next_wave()
		return bonus
	return 0

func start_next_wave() -> void:
	if state != State.PREP and state != State.BETWEEN:
		return
	if _wave_index >= waves.size() - 1:
		return
	_wave_index += 1
	var w: WaveData = waves[_wave_index]
	_spawn_queue.clear()
	_tracked.clear()
	for g in w.groups:
		if g.enemy == null or g.count <= 0:
			continue
		var lane_plan := g.build_lane_plan(g.count)
		for i in g.count:
			var entry := {"t": g.delay + i * g.interval, "group": g}
			if i < lane_plan.size():
				entry["path_index"] = lane_plan[i]
			_spawn_queue.append(entry)
	_spawn_queue.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["t"]) < float(b["t"]))
	_spawn_elapsed = 0.0
	state = State.ACTIVE
	EventBus.wave_started.emit(_wave_index, waves.size(), w.display_name)
	EventBus.wave_phase_changed.emit(true)
	if w.unlock_lane != "":
		EventBus.lane_unlocked.emit(w.unlock_lane)

func _process(delta: float) -> void:
	match state:
		State.PREP, State.BETWEEN:
			_countdown -= delta
			var next_i := _wave_index + 1
			if next_i != _preview_emitted_for and next_i >= 0 and next_i < waves.size():
				_preview_emitted_for = next_i
				EventBus.wave_preview_ready.emit(next_i, waves[next_i].preview_text(), waves[next_i].teach)
			if not _plan_emitted and not waves.is_empty():
				_plan_emitted = true
				EventBus.wave_plan_ready.emit(waves.size())
			EventBus.wave_prep_tick.emit(maxf(_countdown, 0.0), _current_rush_bonus())
			if _countdown <= 0.0:
				start_next_wave()
		State.ACTIVE:
			_spawn_elapsed += delta
			while not _spawn_queue.is_empty() and float(_spawn_queue[0]["t"]) <= _spawn_elapsed:
				var entry: Dictionary = _spawn_queue.pop_front()
				_spawn_enemy(entry)
			if _spawn_queue.is_empty() and _count_alive() == 0:
				_complete_wave()

func _spawn_enemy(entry: Dictionary) -> void:
	var g: WaveGroup = entry["group"]
	if enemy_parent == null or paths.is_empty() or g.enemy == null:
		return
	var path_index := clampi(int(entry.get("path_index", g.pick_path_index())), 0, paths.size() - 1)
	Enemy.spawn(g.enemy, paths[path_index], g.hp_multiplier * GameSettings.enemy_hp_mult(), enemy_parent)

func _count_alive() -> int:
	var n := 0
	for e in _tracked:
		if is_instance_valid(e) and e.is_alive():
			n += 1
	return n

func _complete_wave() -> void:
	_tracked.clear()
	EventBus.wave_cleared.emit(_wave_index)
	EventBus.wave_phase_changed.emit(false)
	if _wave_index >= waves.size() - 1:
		state = State.DONE
		# 最后一波的胜利不由这里发出：第 8 波清空会让觉醒条拉满，由 GameSession 在原体觉醒演出结束后发 victory，
		# 否则结算浮层会抢在演出刚开始时盖上来
	else:
		state = State.BETWEEN
		_countdown = between_delay
