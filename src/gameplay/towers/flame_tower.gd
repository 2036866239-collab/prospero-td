class_name FlameTower
extends Tower
## 烈火灵炬塔：短程高频灼烧脉冲，对射程内所有敌人造成少量直接伤害并挂灼烧（apply_burn 持续真实伤害）。

const FX_FIRE := "res://assets/original/fx/explosion_arcane.png"

func _fire(_target: Enemy, st: TowerLevel) -> void:
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if global_position.distance_to(e.global_position) <= st.attack_range:
			e.apply_damage(st.damage, st.damage_type, self)
			if st.burn_dps > 0.0 and st.burn_duration > 0.0:
				e.apply_burn(st.burn_dps, st.burn_duration)
	if fx_parent != null:
		var ring := RingBurstFx.new()
		ring.setup(global_position, st.attack_range, Color(1.0, 0.52, 0.16), 0.32)
		fx_parent.add_child(ring)
