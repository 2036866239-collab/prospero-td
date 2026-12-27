class_name WaveGroup
extends Resource
## 一个波次里的一组同类敌人。

@export var enemy: EnemyData
@export var count: int = 1
@export var interval: float = 0.8    ## 同组相邻两只的生成间隔（秒）
@export var delay: float = 0.0       ## 本组在波次开始后的延迟（秒）
@export var hp_multiplier: float = 1.0
@export var path_index: int = 0      ## 走关卡的第几条路径（LevelData.paths 的下标）
