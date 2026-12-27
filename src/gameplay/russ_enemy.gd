class_name RussEnemy
extends Enemy
## 黎曼·鲁斯（Boss）的两个主动技能：
##  - 冰霜吐息：每 12 秒随机冰封 1 座已建塔 3 秒（不能开火）；玩家连点该塔 5 次可提前解冻。
##  - 狼王狂怒：hp <= 50% 时在当前位置召唤 thunderwolf ×2，自身移速 +20%。
## 冰霜光环（220px 内塔攻速 -25%）是数据驱动的被动，由塔侧读取 EnemyData.aura_* 字段实现。

const FROST_BITE_INTERVAL := 12.0
const FROST_BITE_FREEZE := 3.0
const PHASE2_HP_RATIO := 0.5
const PHASE2_SPEED_MULT := 1.2
const PHASE2_SUMMON_COUNT := 2
const FX_NOVA := "res://assets/original/fx/nova_ring.png"

var _frost_timer := FROST_BITE_INTERVAL
var _phase2_done := false

func _process(delta: float) -> void:
	super._process(delta)
	if _dead:
		return
	_frost_timer -= delta
	if _frost_timer <= 0.0:
		_frost_timer = FROST_BITE_INTERVAL
		_cast_frost_bite()
	if not _phase2_done and hp <= max_hp * PHASE2_HP_RATIO:
		_phase2_done = true
		_enter_phase2()

func _cast_frost_bite() -> void:
	trigger_attack_anim(1.0)
	var candidates: Array[Tower] = []
	for t in get_tree().get_nodes_in_group("towers"):
		if is_instance_valid(t) and not t.is_frozen():
			candidates.append(t)
	if candidates.is_empty():
		return
	var target: Tower = candidates[randi() % candidates.size()]
	target.freeze(FROST_BITE_FREEZE)
	EventBus.hint_requested.emit("冰霜吐息！%s 被冰封——连点塔身 5 次可提前解冻" % target.data.display_name)

func _enter_phase2() -> void:
	trigger_attack_anim(1.2)
	_haste_mult = PHASE2_SPEED_MULT
	EventBus.hint_requested.emit("狼王狂怒！鲁斯召唤了雷霆狼骑")
	var thunder: EnemyData = LevelLoader.enemies().get(&"thunderwolf")
	if thunder != null and path != null and get_parent() != null:
		for i in PHASE2_SUMMON_COUNT:
			var summoned := Enemy.spawn(thunder, path, 1.0, get_parent())
			if summoned != null:
				summoned.place_at_distance(_distance - 30.0 - i * 55.0)
	var fx_root := get_tree().get_first_node_in_group("fx_layer")
	if fx_root != null:
		Fx.burst(fx_root, FX_NOVA, global_position + Vector2(0, -data.display_height * 0.5), 240.0, 0.4, 0.4, 1.1)
		FloatingText.spawn(fx_root, "狼王狂怒！", global_position + Vector2(0, -data.display_height - 34.0),
				Color(1.0, 0.55, 0.4), 26, 46.0, 1.1)
