class_name BarracksTower
extends Tower
## 千子兵营（新增防御塔）：不直接开火；在附近路径上选一个集结点，驻扎 3 名千子战士（BarracksSoldier）
## 自动上前近战拦截敌人。士兵阵亡后进入补员队列，每 12 秒补 1 名（3 名全灭需 36 秒回满）。
## 升级会同步强化 3 名士兵（并回满血）。

const SOLDIER_COUNT := 3
const SPREAD_SPACING := 28.0
const REINFORCE_INTERVAL := 12.0   # 补员间隔：一次只补 1 名
const REINFORCE_GOLD_COST := 30   # 花金币立即补 1 名的价格

var _soldiers: Array[BarracksSoldier] = []
var _dead_queue: Array[BarracksSoldier] = []
var _reinforce_left := 0.0
var _lamps: BarracksLamps = null
var _lamp_acc := 0.0
var _rally := Vector2.ZERO
var _tangent := Vector2.RIGHT

func _ready() -> void:
	super._ready()
	EventBus.lane_unlocked.connect(_on_lane_unlocked)
	if soldier_parent == null:
		return
	_compute_rally()
	for i in SOLDIER_COUNT:
		var s := BarracksSoldier.new()
		var slot_off := _rally + _tangent * ((i - 1) * SPREAD_SPACING)
		var spawn_off := Vector2((i - 1) * 24.0, 8.0 + (i % 2) * 8.0)
		s.setup(self, slot_off, spawn_off)
		soldier_parent.add_child(s)
		_soldiers.append(s)
	_lamps = BarracksLamps.new()
	_lamps.tower = self
	_lamps.position = Vector2(0, -data.display_height - 14.0)
	add_child(_lamps)

## 兵营不主动开火：关掉父类的索敌/攻击
func _acquire_target() -> Enemy:
	return null

func _process(delta: float) -> void:
	super._process(delta)
	if is_frozen():
		return
	if _has_pending_reinforce():
		_reinforce_left -= delta
		if _reinforce_left <= 0.0:
			_reinforce_one()
	_lamp_acc += delta
	if _lamp_acc >= 0.1:
		_lamp_acc = 0.0
		if _lamps != null:
			_lamps.queue_redraw()

func on_soldier_died(s: BarracksSoldier) -> void:
	if s == null or not is_instance_valid(s) or _dead_queue.has(s):
		return
	_dead_queue.append(s)
	if _reinforce_left <= 0.0:
		_reinforce_left = REINFORCE_INTERVAL

func _has_pending_reinforce() -> bool:
	for s in _dead_queue:
		if s != null and is_instance_valid(s) and not s.is_alive_unit():
			return true
	return false

func _reinforce_one() -> void:
	var idx := -1
	for i in _dead_queue.size():
		var s := _dead_queue[i]
		if s != null and is_instance_valid(s) and not s.is_alive_unit():
			idx = i
			break
	if idx >= 0:
		var revived: BarracksSoldier = _dead_queue[idx]
		_dead_queue.remove_at(idx)
		revived.revive()
	var has_more := false
	for i in range(_dead_queue.size() - 1, -1, -1):
		var s := _dead_queue[i]
		if s == null or not is_instance_valid(s) or s.is_alive_unit():
			_dead_queue.remove_at(i)
		else:
			has_more = true
	if has_more:
		_reinforce_left = REINFORCE_INTERVAL
	else:
		_dead_queue.clear()
		_reinforce_left = 0.0

## 是否有阵亡士兵在等补员队列
func has_pending_reinforce() -> bool:
	return _has_pending_reinforce()

## 立即补 1 名（不扣钱，扣钱由 BuildSystem 负责）；复用正常补员逻辑
func instant_reinforce() -> void:
	if not _has_pending_reinforce():
		return
	_reinforce_one()

func alive_soldier_count() -> int:
	var n := 0
	for s in _soldiers:
		if s != null and is_instance_valid(s) and s.is_alive_unit():
			n += 1
	return n

func next_reinforce_seconds() -> float:
	if _has_pending_reinforce():
		return maxf(_reinforce_left, 0.0)
	return 0.0

func reinforce_progress() -> float:
	if _has_pending_reinforce():
		return 1.0 - clampf(_reinforce_left / REINFORCE_INTERVAL, 0.0, 1.0)
	return 0.0

func soldiers_snapshot() -> Array[BarracksSoldier]:
	var out: Array[BarracksSoldier] = []
	for s in _soldiers:
		out.append(s)
	return out

func dead_queue_order() -> Array[BarracksSoldier]:
	var out: Array[BarracksSoldier] = []
	for s in _dead_queue:
		out.append(s)
	return out

func _on_level_changed() -> void:
	super._on_level_changed()
	for s in _soldiers:
		if is_instance_valid(s):
			s.refresh_from_tower(false)

func _on_lane_unlocked(_lane_name: String) -> void:
	var old := _rally
	_compute_rally()
	if _rally != old:
		for i in _soldiers.size():
			var s := _soldiers[i]
			if is_instance_valid(s):
				s.set_rally(_rally + _tangent * ((i - 1) * SPREAD_SPACING))

## 在【已解锁】的 lane 上采样，找离兵营最近的路径点作为集结点（避免士兵跑到还没开的路上）
func _compute_rally() -> void:
	var gs := get_tree().get_first_node_in_group("game_session")
	if _scan_nearest_path(gs, true):
		return
	# 兜底：没有任何可用路线时不把集结点留在 (0,0)，退回全部路径里找最近的
	_scan_nearest_path(gs, false)

func _scan_nearest_path(gs: Node, only_unlocked: bool) -> bool:
	var best_d := INF
	for pi in level_paths.size():
		var path := level_paths[pi]
		if path == null or path.curve == null:
			continue
		if only_unlocked and gs != null and gs.has_method("is_lane_unlocked") and not gs.is_lane_unlocked(pi):
			continue
		var length: float = path.curve.get_baked_length()
		var d := 0.0
		while d <= length:
			var p: Vector2 = path.to_global(path.curve.sample_baked(d))
			var dist := p.distance_to(global_position)
			if dist < best_d:
				best_d = dist
				_rally = p
				var p1: Vector2 = path.to_global(path.curve.sample_baked(clampf(d - 8.0, 0.0, length)))
				var p2: Vector2 = path.to_global(path.curve.sample_baked(clampf(d + 8.0, 0.0, length)))
				var t := p2 - p1
				if t.length() > 0.01:
					_tangent = t.normalized()
			d += 10.0
	return best_d < INF

func _exit_tree() -> void:
	for s in _soldiers:
		if is_instance_valid(s):
			s.dismiss()
