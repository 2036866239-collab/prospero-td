class_name WaveData
extends Resource
## 一个波次：由若干 WaveGroup 组成。

@export var display_name: String = ""     ## 波次名，如 "长船靠岸"（HUD 横幅用）
@export var unlock_lane: String = ""      ## 非空表示本波开启新的入口（如 "north"）
@export var groups: Array[WaveGroup] = []

func total_count() -> int:
	var n := 0
	for g in groups:
		n += g.count
	return n

func preview_text() -> String:
	var parts: Array[String] = []
	for g in groups:
		if g.enemy == null:
			continue
		parts.append("%s×%d" % [g.enemy.display_name, g.count])
	return "  ".join(parts)
