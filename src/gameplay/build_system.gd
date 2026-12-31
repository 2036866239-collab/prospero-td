class_name BuildSystem
extends Node
## 建造 / 升级 / 出售 与选中状态管理。
## 只响应 EventBus 上的意图信号（build_requested / upgrade_requested / sell_requested）；
## 暂停（get_tree().paused）时所有意图一律忽略——系统层兜底，HUD 层另外置灰按钮。
## 被冰封的塔被点击时累计解冻点击（5 次提前解冻）。

var economy: Economy
var slots: Array[TowerSlot] = []
var towers_root: Node2D
var projectiles_root: Node2D
var fx_root: Node2D
var soldiers_root: Node2D
var paths: Array[Path2D] = []

var selected_slot: TowerSlot = null
var selected_tower: Tower = null

func configure(p_economy: Economy, p_slots: Array[TowerSlot], p_towers_root: Node2D,
		p_projectiles_root: Node2D, p_fx_root: Node2D, p_soldiers_root: Node2D = null,
		p_paths: Array[Path2D] = []) -> void:
	economy = p_economy
	slots = p_slots
	towers_root = p_towers_root
	projectiles_root = p_projectiles_root
	fx_root = p_fx_root
	soldiers_root = p_soldiers_root
	paths = p_paths

func _ready() -> void:
	EventBus.slot_clicked.connect(_on_slot_clicked)
	EventBus.tower_clicked.connect(_on_tower_clicked)
	EventBus.ground_clicked.connect(_on_ground_clicked)
	EventBus.deselect_requested.connect(clear_selection)
	EventBus.build_requested.connect(_on_build_requested)
	EventBus.upgrade_requested.connect(_on_upgrade_requested)
	EventBus.sell_requested.connect(_on_sell_requested)
	EventBus.reinforce_requested.connect(_on_reinforce_requested)

func clear_selection() -> void:
	_clear_internal()
	EventBus.selection_changed.emit("", null)

func _clear_internal() -> void:
	if selected_slot != null and is_instance_valid(selected_slot):
		selected_slot.selected = false
		selected_slot.queue_redraw()
	if selected_tower != null and is_instance_valid(selected_tower):
		selected_tower.selected = false
	selected_slot = null
	selected_tower = null

func _on_slot_clicked(slot) -> void:
	if get_tree().paused:
		return
	if slot == null or not is_instance_valid(slot) or slot.occupied:
		return
	_clear_internal()
	selected_slot = slot
	slot.selected = true
	slot.queue_redraw()
	EventBus.selection_changed.emit("slot", slot)

func _on_tower_clicked(tower) -> void:
	if get_tree().paused:
		return
	if tower == null or not is_instance_valid(tower):
		return
	# 被冰封的塔：每次点击都计入解冻连点（依然正常选中显示面板）
	if tower.is_frozen():
		tower.thaw_click()
	_select_tower_internal(tower)

func _on_ground_clicked() -> void:
	clear_selection()

func _select_tower_internal(tower: Tower) -> void:
	_clear_internal()
	selected_tower = tower
	tower.selected = true
	EventBus.selection_changed.emit("tower", tower)

func _on_build_requested(tower_data) -> void:
	if get_tree().paused:
		return
	if tower_data == null:
		return
	if selected_slot == null or not is_instance_valid(selected_slot) or selected_slot.occupied:
		return
	if economy == null or not economy.spend(tower_data.build_cost()):
		return
	var tower: Tower = tower_data.tower_script.new()
	tower.setup(tower_data)
	tower.projectile_parent = projectiles_root
	tower.fx_parent = fx_root
	tower.soldier_parent = soldiers_root
	tower.level_paths = paths
	tower.position = selected_slot.position
	tower.slot = selected_slot
	towers_root.add_child(tower)

	selected_slot.occupied = true
	selected_slot.tower = tower
	selected_slot.selected = false
	selected_slot.queue_redraw()
	EventBus.tower_built.emit(tower)
	_select_tower_internal(tower)

func _on_upgrade_requested() -> void:
	if get_tree().paused:
		return
	if selected_tower == null or not is_instance_valid(selected_tower):
		return
	if not selected_tower.can_upgrade():
		return
	if economy == null or not economy.spend(selected_tower.upgrade_cost()):
		return
	selected_tower.upgrade()

func _on_sell_requested() -> void:
	if get_tree().paused:
		return
	if selected_tower == null or not is_instance_valid(selected_tower):
		return
	var tower := selected_tower
	var refund := tower.sell_value()
	if tower.slot != null and is_instance_valid(tower.slot):
		tower.slot.occupied = false
		tower.slot.tower = null
		tower.slot.selected = false
		tower.slot.queue_redraw()
	economy.add_gold(refund)
	EventBus.tower_sold.emit(tower, refund)
	selected_tower = null
	EventBus.selection_changed.emit("", null)
	tower.queue_free()

func _on_reinforce_requested() -> void:
	if get_tree().paused:
		return
	if selected_tower == null or not is_instance_valid(selected_tower):
		return
	if not (selected_tower is BarracksTower):
		return
	var barracks := selected_tower as BarracksTower
	if not barracks.has_pending_reinforce():
		return
	if economy == null or not economy.spend(BarracksTower.REINFORCE_GOLD_COST):
		return
	barracks.instant_reinforce()
