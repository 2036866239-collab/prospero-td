class_name PlasmaTower
extends Tower
## 千子巫师：从掌心灵能火焰处抛射等离子球，落点范围溅射能量伤害。

func _fire(target: Enemy, st: TowerLevel) -> void:
	var orb := SplashOrb.new()
	orb.splash_radius = st.splash_radius
	orb.fx_color = feel_color()
	orb.setup(st.damage, st.damage_type, st.projectile_speed, target, muzzle_position())
	projectile_parent.add_child(orb)
