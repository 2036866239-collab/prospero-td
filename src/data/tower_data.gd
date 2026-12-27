class_name TowerData
extends Resource
## 一种塔的静态定义。运行时 Tower 实例持有它，并按当前 level 读取属性。

@export var id: StringName
@export var display_name: String
@export var description: String
@export var tower_script: Script          ## Tower 子类脚本，决定攻击行为
@export var sprite: Texture2D             ## 立绘（也用作建造栏图标）
@export var sprite_max: Texture2D         ## 满级外观（塔楼建筑 _max；可空）
@export var display_height: float = 150.0
@export var levels: Array[TowerLevel] = []
@export var is_psychic: bool = false      ## 灵能塔：会被符文祭司的反灵能光环减速
@export var muzzle_offset: Vector2 = Vector2(0, -110)   ## 出弹点（相对塔位原点，逻辑像素）
@export var muzzle_fx_size: float = 26.0
@export var figure_anim: String = ""       ## 塔顶站立单位（anim/_ts_manifest.json 的 id，如 ts_gunner / ts_sorcerer）
@export var figure_offset: Vector2 = Vector2.ZERO   ## 站立点（相对塔位中心，逻辑像素）
@export var figure_scale: float = 0.86

func get_level(index: int) -> TowerLevel:
	return levels[clampi(index, 0, levels.size() - 1)]

func max_level() -> int:
	return levels.size() - 1

func build_cost() -> int:
	return levels[0].cost if levels.size() > 0 else 0
