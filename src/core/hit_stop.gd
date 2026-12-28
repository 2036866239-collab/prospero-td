extends Node
## 顿帧管理器（Autoload「HitStop」，HANDOFF_v2 §6 / §8）。
## 用 Engine.time_scale 在短时间内把世界时间压到近乎冻结（默认 60~100ms），再用真实时间恢复。
##  - 计时基于 Time.get_ticks_usec()（真实时间），不受 time_scale 自身影响。
##  - 多层叠加取最大、不累加；与倍速共存：effective = base_scale × factor（由 set_speed 维护 base）。
##  - --autotest 下自动关闭；暂停 / 觉醒演出 / 结算期间由 set_blocked(true) 禁用并立即恢复。
##  - 不冻结 GameSession / HUD（它们 PROCESS_MODE_ALWAYS），所以震屏、闪白、HUD 计时不受影响。

const DEFAULT_FACTOR := 0.05   ## 视觉上等同定帧；避免 time_scale=0 的零增量边界
const MIN_BASE_SCALE := 0.25
const MAX_BASE_SCALE := 4.0

var base_scale := 1.0
var _factor := DEFAULT_FACTOR
var _remaining_usec := 0
var _active := false
var _blocked := false
var _disabled := false
var _last_usec := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_disabled = "--autotest" in OS.get_cmdline_user_args()
	_last_usec = Time.get_ticks_usec()
	set_process(true)

func is_disabled() -> bool:
	return _disabled

func is_active() -> bool:
	return _active

func is_blocked() -> bool:
	return _blocked

## 维护倍速（速度 ×1/×2 按钮）；顿帧期间只更新 base，等顿帧结束后恢复生效
func set_speed(mult: float) -> void:
	base_scale = clampf(mult, MIN_BASE_SCALE, MAX_BASE_SCALE)
	if not _active:
		Engine.time_scale = base_scale

## 请求一次顿帧。duration_ms：毫秒；factor：顿帧期间相对 base_scale 的时间倍率（0~1）
func hit(duration_ms := 80.0, factor := DEFAULT_FACTOR) -> void:
	if _disabled or _blocked or duration_ms <= 0.0:
		return
	var tree := get_tree()
	if tree != null and tree.paused:
		return
	var want := int(duration_ms * 1000.0)
	var f := clampf(factor, 0.0, 1.0)
	if _active:
		if want > _remaining_usec:
			_remaining_usec = want
		_factor = minf(_factor, f)
	else:
		_remaining_usec = want
		_factor = f
		_active = true
	_apply()

func cancel() -> void:
	if not _active:
		return
	_active = false
	_remaining_usec = 0
	Engine.time_scale = base_scale

func set_blocked(blocked: bool) -> void:
	_blocked = blocked
	if blocked:
		cancel()
	if not _active:
		Engine.time_scale = base_scale

## 场景重载 / 退出时复位（不清除 _disabled，--autotest 仍保持关闭）
func reset() -> void:
	_active = false
	_remaining_usec = 0
	_blocked = false
	base_scale = 1.0
	Engine.time_scale = 1.0
	_last_usec = Time.get_ticks_usec()

func _apply() -> void:
	Engine.time_scale = maxf(base_scale * _factor, 0.0001)

func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var elapsed := now - _last_usec
	_last_usec = now
	if not _active:
		return
	var tree := get_tree()
	if _blocked or _disabled or (tree != null and tree.paused):
		cancel()
		return
	_remaining_usec -= elapsed
	if _remaining_usec <= 0:
		_active = false
		_remaining_usec = 0
		Engine.time_scale = base_scale
	else:
		_apply()

func _exit_tree() -> void:
	_active = false
	Engine.time_scale = base_scale
