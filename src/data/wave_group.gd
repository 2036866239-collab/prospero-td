class_name WaveGroup
extends Resource
## 一个波次里的一组同类敌人。

@export var enemy: EnemyData
@export var count: int = 1
@export var interval: float = 0.8    ## 同组相邻两只的生成间隔（秒）
@export var delay: float = 0.0       ## 本组在波次开始后的延迟（秒）
@export var hp_multiplier: float = 1.0
@export var path_index: int = 0      ## 走关卡的第几条路径（LevelData.paths 的下标）
@export var path_indices: PackedInt32Array = PackedInt32Array()  ## 非空时每只敌人随机从中选一条路径（覆盖 path_index）


func pick_path_index() -> int:
	if path_indices.is_empty():
		return path_index
	return path_indices[randi() % path_indices.size()]


## 把 count 只敌人尽量平均分到 path_indices 的每条路上，返回已打乱顺序的路径下标队列（path_indices 为空或 count<=0 时返回空队列）。
func build_lane_plan(count: int) -> PackedInt32Array:
	var plan := PackedInt32Array()
	var n := path_indices.size()
	if n == 0 or count <= 0:
		return plan
	var order: Array[int] = []
	for i in n:
		order.append(i)
	order.shuffle()
	var base := int(floor(float(count) / float(n)))
	var extra := count - base * n
	for k in n:
		var times := base + (1 if k < extra else 0)
		var pi := path_indices[order[k]]
		for _j in times:
			plan.append(pi)
	var bag: Array[int] = []
	for pi in plan:
		bag.append(pi)
	bag.shuffle()
	return PackedInt32Array(bag)
