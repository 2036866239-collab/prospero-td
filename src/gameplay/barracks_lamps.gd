class_name BarracksLamps
extends Node2D
## 兵营头顶 3 盏存活灯：亮 = 存活，暗 = 阵亡；下一名待补的灯环显示补员进度。

var tower: BarracksTower = null

func _draw() -> void:
	if tower == null or not is_instance_valid(tower):
		return
	var soldiers := tower.soldiers_snapshot()
	if soldiers.is_empty():
		return
	var next_soldier: BarracksSoldier = null
	if tower.next_reinforce_seconds() > 0.0:
		for s in tower.dead_queue_order():
			if s != null and is_instance_valid(s) and not s.is_alive_unit():
				next_soldier = s
				break
	var next_idx := soldiers.find(next_soldier) if next_soldier != null else -1
	for i in mini(soldiers.size(), 3):
		var pos := Vector2((i - 1) * 15.0, 0.0)
		var s := soldiers[i]
		var alive := s != null and is_instance_valid(s) and s.is_alive_unit()
		if alive:
			draw_circle(pos, 4.5, Color(0.45, 0.92, 1.0, 0.95))
		else:
			draw_circle(pos, 4.5, Color(0.12, 0.10, 0.08, 0.88))
			draw_arc(pos, 4.5, 0.0, TAU, 16, Color(0.45, 0.92, 1.0, 0.35), 1.5, true)
		if i == next_idx:
			draw_arc(pos, 7.5, -PI * 0.5, -PI * 0.5 + TAU * tower.reinforce_progress(), 20, Color(1.0, 0.85, 0.4, 0.95), 2.0, true)
