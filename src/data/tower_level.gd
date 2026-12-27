class_name TowerLevel
extends Resource
## 塔的单个等级的属性。TowerData.levels[0] 即建造完成时的初始等级。

@export var cost: int = 0                 ## 第 1 级 = 建造花费；后续等级 = 升级花费
@export var damage: float = 10.0
@export var attack_rate: float = 1.0      ## 每秒攻击次数
@export var attack_range: float = 180.0   ## 像素（逻辑分辨率 1792x1024）
@export var damage_type: Combat.DamageType = Combat.DamageType.PHYSICAL
@export var splash_radius: float = 0.0    ## 0 表示单体
@export var can_hit_air: bool = true
@export var projectile_speed: float = 600.0
@export var description: String = ""
@export var slow_factor: float = 1.0       ## <1 表示减速（霜晶塔）
@export var slow_duration: float = 0.0     ## 减速持续秒数
@export var burn_dps: float = 0.0          ## 灼烧每秒伤害（烈火塔）
@export var burn_duration: float = 0.0
@export var soldier_hp: float = 0.0       ## >0 表示兵营类塔：士兵的最大生命
