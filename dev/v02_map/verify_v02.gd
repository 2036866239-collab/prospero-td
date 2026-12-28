extends Node
## v0.2 临时验证：开局前建兵营 → 集结点应在主路路边（不能是 (0,0)），士兵走向集结点。

func _ready() -> void:
	_run.call_deferred()

func _run() -> void:
	await get_tree().process_frame
	var gs: Node = load("res://scenes/game.tscn").instantiate()
	add_child(gs)
	for i in 4:
		await get_tree().process_frame
	print("VERIFY lane_unlocked main=", gs.is_lane_unlocked(0), " north=", gs.is_lane_unlocked(1))
	var slot: TowerSlot = null
	for s in gs.slots:
		if not s.occupied:
			slot = s
			break
	var td: TowerData = Catalog.get_tower(&"barracks")
	var t: Tower = td.tower_script.new()
	t.setup(td)
	t.projectile_parent = gs.projectiles_root
	t.fx_parent = gs.fx_root
	t.soldier_parent = gs.soldiers_root
	t.level_paths = gs.paths
	t.position = slot.position
	t.slot = slot
	gs.towers_root.add_child(t)
	await get_tree().process_frame
	await get_tree().process_frame
	var rally: Vector2 = t.get("_rally")
	var soldiers: Array = t.get("_soldiers")
	print("VERIFY barracks slot_pos=", slot.position, " rally=", rally, " soldiers=", soldiers.size())
	if soldiers.size() > 0:
		var s0 = soldiers[0]
		var p0: Vector2 = s0.position
		await get_tree().create_timer(1.6).timeout
		var p1: Vector2 = s0.position
		print("VERIFY soldier start=", p0, " after1.6s=", p1, " rally=", s0.rally, " dist_to_rally=", snappedf(p1.distance_to(s0.rally), 0.1))
	get_tree().quit()
