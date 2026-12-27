class_name Economy
extends Node
## 金币与城门耐久。订阅 EventBus 上的击杀/漏怪事件；变化时用信号广播。
## 城门耐久归零时发 gate_depleted（由 GameSession 判断是失败还是已满足觉醒结局）。

var gold: int = 0
var gate_hp: int = 0
var _depleted := false

func _ready() -> void:
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.enemy_leaked.connect(_on_enemy_leaked)

func setup(starting_gold: int, starting_gate_hp: int) -> void:
	gold = starting_gold
	gate_hp = starting_gate_hp
	_depleted = false
	EventBus.gold_changed.emit(gold)
	EventBus.gate_changed.emit(gate_hp)

func add_gold(amount: int) -> void:
	if amount <= 0:
		return
	gold += amount
	EventBus.gold_changed.emit(gold)

func can_afford(cost: int) -> bool:
	return gold >= cost

func spend(cost: int) -> bool:
	if not can_afford(cost):
		return false
	gold -= cost
	EventBus.gold_changed.emit(gold)
	return true

func damage_gate(amount: int) -> void:
	if _depleted or amount <= 0:
		return
	gate_hp = maxi(gate_hp - amount, 0)
	EventBus.gate_changed.emit(gate_hp)
	if gate_hp <= 0:
		_depleted = true
		EventBus.gate_depleted.emit()

func _on_enemy_died(_enemy, reward: int) -> void:
	add_gold(reward)

func _on_enemy_leaked(_enemy, lives_cost: int) -> void:
	damage_gate(lives_cost)
