class_name BarracksTower
extends Tower
## 千子兵营（新增防御塔）：不直接开火；在附近路径上选一个集结点，驻扎 3 名千子战士（BarracksSoldier）
## 自动上前近战拦截敌人。士兵阵亡 5 秒后在兵营门口重新站起。升级会同步强化 3 名士兵（并回满血）。

const SOLDIER_COUNT := 3
const SPREAD_SPACING := 28.0

var _soldiers: Array[BarracksSoldier] = []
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

## 兵营不主动开火：关掉父类的索敌/攻击
func _acquire_target() -> Enemy:
	return null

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
