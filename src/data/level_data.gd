class_name LevelData
extends Resource
## 关卡配置。坐标全部使用逻辑分辨率 1792x1024 的像素坐标。
## 第一关的数据由 LevelLoader 从 JSON 构建。

@export var id: StringName
@export var display_name: String
@export var background: Texture2D
@export var paths: Array[PackedVector2Array] = []   ## 每条 lane 的折线（首点=出生点，末点=城门）
@export var lane_names: Array[String] = []          ## 与 paths 一一对应，如 ["main", "north"]
@export var lane_unlock_wave: Array[int] = []        ## 与 lane_names 一一对应：第几波解锁（1 = 开局可用）
@export var tower_slots: PackedVector2Array
@export var waves: Array[WaveData] = []

# --- 经济 ---
@export var starting_gold: int = 220
@export var gate_hp: int = 100
@export var first_wave_delay: float = 12.0
@export var between_wave_delay: float = 8.0
@export var rush_bonus: int = 15
@export var wave_clear_gold: Array[int] = []

# --- 觉醒条 ---
@export var awakening_max: float = 100.0
@export var awakening_wave_gain: Array[int] = []    ## 第 1..N 波清波加成（最后一波清空强制拉满）
@export var awakening_natural_gain: float = 1.0     ## 每 natural_interval 秒自然增长
@export var awakening_natural_interval: float = 10.0
@export var awakening_leak_gain: float = 2.0
@export var awakening_tower_destroyed_gain: float = 5.0

# --- 固定特殊塔位：金字塔圣所 ---
@export var sanctuary_pos: Vector2 = Vector2(910, 360)
@export var sanctuary_radius: float = 95.0
@export var sanctuary_charge_time: float = 10.0
@export var sanctuary_damage: float = 350.0
@export var sanctuary_auto_delay: float = 5.0

# --- 马格努斯叠层 / 演出（v3：锚点来自 meta_v3 的 magnus_anchor；高度来自 anim/_magnus_manifest.json） ---
@export var magnus_anchor: Vector2 = Vector2(1960, 470)
@export var magnus_throne_height: float = 300.0
@export var magnus_stand_height: float = 340.0
@export var magnus_rage_height: float = 400.0

# --- 关卡能力开关（第一关 true/true；第二关 false/false） ---
@export var has_sanctuary: bool = true
@export var has_magnus: bool = true
@export var beacon_anchor: Vector2 = Vector2(1332, 560)   ## 第二关信标（水晶方尖碑）镜头焦点

func lane_index(lane_name: String) -> int:
	return lane_names.find(lane_name)
