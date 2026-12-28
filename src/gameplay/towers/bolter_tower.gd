class_name BolterTower
extends Tower
## 红字战士：高射速单体，从枪口发射追踪灵能爆弹。

func _fire(target: Enemy, st: TowerLevel) -> void:
	var bolt := HomingBolt.new()
	bolt.fx_color = feel_color()
	bolt.setup(st.damage, st.damage_type, st.projectile_speed, target, muzzle_position())
	projectile_parent.add_child(bolt)
