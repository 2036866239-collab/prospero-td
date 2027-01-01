class_name EnemyData
extends Resource
## 一种敌人的静态定义。数值来自 assets/original/level01_design.json，显示高度来自 manifest.json。

@export var id: StringName
@export var display_name: String
@export var sprite: Texture2D
@export var display_height: float = 110.0
@export var max_hp: float = 60.0
@export var move_speed: float = 85.0      ## 像素/秒
@export var armor: float = 0.0            ## 物理伤害固定减免
@export var energy_resist: float = 0.0    ## 能量伤害减免比例（0~0.95）
@export var gold_reward: int = 8
@export var lives_cost: int = 4           ## 漏怪时对城门造成的伤害
@export var is_flying: bool = false
@export var is_boss: bool = false
@export var enemy_script: Script = null   ## 特殊行为子类脚本；null = 默认 Enemy
@export var trait_text: String = ""
@export var anim: Dictionary = {}          ## 序列帧动画信息（LevelLoader 从 anim/_anim_manifest.json 读入；空=用单帧 sprite）
@export var melee_damage: float = 6.0      ## 贴近兵营士兵时的近战伤害（每 1.15s 一次）
@export var can_be_blocked: bool = true    ## 是否会被兵营士兵挡住（狼骑/鲁斯为 false，直接穿过）

# --- 行为参数（0 / 1.0 表示未启用） ---
@export var ranged_range: float = 0.0      ## >0：灰猎手型——进入最近塔该距离内停下"对射"（使塔攻速 -25%，持续 3 秒）
@export var aura_radius: float = 0.0       ## >0：光环半径（影响范围内塔的攻速）
@export var aura_rate_mult: float = 1.0    ## 光环攻速倍率（0.75 = -25%，0.7 = -30%）
@export var aura_psychic_only: bool = false ## 光环只影响灵能塔（data.is_psychic）
@export var ranged_debuff_label: String = "灰猎手压制"   ## 远程对射减益名（灰猎手/火焰妖共用）
@export var split_target: EnemyData = null              ## 死亡分裂出的敌人（粉惧妖 → 蓝惧妖）
@export var split_count: int = 0                        ## 死亡分裂数量（0 = 不分裂）
