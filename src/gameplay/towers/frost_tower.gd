class_name FrostTower
extends Tower
## 霜晶塔：周期性释放寒霜脉冲，对射程内所有敌人造成少量能量伤害并减速（apply_slow）。

const FX_NOVA := "res://assets/original/fx/nova_ring.png"

func _fire(_target: Enemy, st: TowerLevel) -> void:
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if global_position.distance_to(e.global_position) <= st.attack_range:
			e.apply_damage(st.damage, st.damage_type, self)
			if st.slow_factor < 1.0 and st.slow_duration > 0.0:
				e.apply_slow(st.slow_factor, st.slow_duration)
	if fx_parent != null:
		var ring := RingBurstFx.new()
		ring.setup(global_position, st.attack_range, Color(0.5, 0.85, 1.0), 0.46)
		fx_parent.add_child(ring)
