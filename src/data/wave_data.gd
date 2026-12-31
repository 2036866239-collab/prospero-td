class_name WaveData
extends Resource
## 一个波次：由若干 WaveGroup 组成。

@export var display_name: String = ""     ## 波次名，如 "长船靠岸"（HUD 横幅用）
@export var unlock_lane: String = ""      ## 非空表示本波开启新的入口（如 "north"）
@export var teach: String = ""            ## 波次教学提示（HUD 下一波预告面板用）
@export var groups: Array[WaveGroup] = []

func total_count() -> int:
	var n := 0
	for g in groups:
		n += g.count
	return n

## 下一波敌人预览：按 display_name 聚合计数，保持首次出现顺序
func preview_text() -> String:
	var order: Array[String] = []
	var counts: Dictionary = {}
	for g in groups:
		if g.enemy == null or g.count <= 0:
			continue
		var enemy_name := g.enemy.display_name
		if not counts.has(enemy_name):
			order.append(enemy_name)
			counts[enemy_name] = 0
		counts[enemy_name] = int(counts[enemy_name]) + g.count
	var parts: Array[String] = []
	for enemy_name in order:
		parts.append("%s×%d" % [enemy_name, int(counts[enemy_name])])
	return "  ".join(parts)
