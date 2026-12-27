class_name NexusTower
extends Tower
## 金字塔奥术塔：不需要弹道，冷却好了就对射程内所有敌人释放一次灵能新星。

const FX_NOVA := "res://assets/original/fx/nova_ring.png"

func _fire(_target: Enemy, st: TowerLevel) -> void:
	for e in Enemy.active:
		if not is_instance_valid(e) or not e.is_alive():
			continue
		if e.data.is_flying and not st.can_hit_air:
			continue
		if global_position.distance_to(e.global_position) <= st.attack_range:
			e.apply_damage(st.damage, st.damage_type, self)
	Fx.burst(fx_parent, FX_NOVA, global_position, st.attack_range * 2.2, 0.45, 0.25, 1.0)
