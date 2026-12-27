class_name Awakening
extends Node
## 觉醒条（0 → max）：时间自然增长 + 清波 / 漏怪 / 塔被毁；最后一波清空强制拉满。
## 满值后由 GameSession 接管"原体觉醒"结局演出。
## 本节点必须随树暂停（暂停/结算时不再计时）。

var value := 0.0
var max_value := 100.0
var total_waves := 0
var natural_gain := 1.0
var natural_interval := 10.0
var wave_gain: Array[int] = []
var leak_gain := 2.0
var tower_destroyed_gain := 5.0

var _tick := 0.0
var _full := false

func _ready() -> void:
	EventBus.wave_cleared.connect(_on_wave_cleared)
	EventBus.enemy_leaked.connect(_on_enemy_leaked)
	EventBus.tower_destroyed.connect(_on_tower_destroyed)

func setup(level: LevelData) -> void:
	max_value = level.awakening_max
	total_waves = level.waves.size()
	wave_gain = level.awakening_wave_gain
	natural_gain = level.awakening_natural_gain
	natural_interval = level.awakening_natural_interval
	leak_gain = level.awakening_leak_gain
	tower_destroyed_gain = level.awakening_tower_destroyed_gain
	value = 0.0
	_tick = 0.0
	_full = false
	EventBus.awakening_changed.emit(value, max_value)

func _process(delta: float) -> void:
	if _full or natural_gain <= 0.0:
		return
	_tick += delta
	while _tick >= natural_interval:
		_tick -= natural_interval
		add(natural_gain)

func is_full() -> bool:
	return _full

## 平时最多攒到 max-1（99/100）：v3 波次更长，防止自然增长提前把第 8 波 Boss 跳掉；
## 真正的满值由最后一波清空保底触发（_trigger_full）
func add(amount: float) -> void:
	if _full or amount <= 0.0:
		return
	value = minf(value + amount, max_value - 1.0)
	EventBus.awakening_changed.emit(value, max_value)

func _trigger_full() -> void:
	if _full:
		return
	_full = true
	value = max_value
	EventBus.awakening_changed.emit(value, max_value)
	EventBus.awakening_full.emit()

func _on_wave_cleared(index: int) -> void:
	if _full:
		return
	if index >= total_waves - 1:
		_trigger_full()   # 第 8 波清空保底拉满
		return
	if index >= 0 and index < wave_gain.size():
		add(float(wave_gain[index]))

func _on_enemy_leaked(_enemy, _cost: int) -> void:
	add(leak_gain)

func _on_tower_destroyed(_tower) -> void:
	add(tower_destroyed_gain)
