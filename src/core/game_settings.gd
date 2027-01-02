extends Node
## 全局设置（Autoload）：难度、音乐/音效音量、全屏切换；持久化到 user://settings.cfg。
## 难度影响敌人血量倍率与漏怪对城门的伤害倍率；音量通过 AudioManager 的 Music/SFX 总线生效。

enum Difficulty { EASY, NORMAL, HARD }
const DIFFICULTY_NAMES := ["简单", "普通", "困难"]
const ENEMY_HP_MULT := [1.0, 1.15, 1.35]
const LEAK_DAMAGE_MULT := [0.85, 1.0, 1.25]
const SETTINGS_PATH := "user://settings.cfg"
const SECTION := "settings"

var difficulty: int = Difficulty.NORMAL
var music_volume: float = 1.0
var sfx_volume: float = 1.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_load()
	_apply_audio()

func enemy_hp_mult() -> float:
	return float(ENEMY_HP_MULT[clampi(difficulty, 0, ENEMY_HP_MULT.size() - 1)])

func leak_damage_mult() -> float:
	return float(LEAK_DAMAGE_MULT[clampi(difficulty, 0, LEAK_DAMAGE_MULT.size() - 1)])

func difficulty_name() -> String:
	return String(DIFFICULTY_NAMES[clampi(difficulty, 0, DIFFICULTY_NAMES.size() - 1)])

func set_difficulty(d: int) -> void:
	difficulty = clampi(d, Difficulty.EASY, Difficulty.HARD)
	_save()

func set_music_volume(v: float) -> void:
	music_volume = clampf(v, 0.0, 1.0)
	_apply_audio()
	_save()

func set_sfx_volume(v: float) -> void:
	sfx_volume = clampf(v, 0.0, 1.0)
	_apply_audio()
	_save()

func _apply_audio() -> void:
	AudioManager.set_music_volume(music_volume)
	AudioManager.set_sfx_volume(sfx_volume)

func toggle_fullscreen() -> void:
	var mode := DisplayServer.window_get_mode()
	if mode == DisplayServer.WINDOW_MODE_FULLSCREEN or mode == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if (event as InputEventKey).keycode == KEY_F11:
			toggle_fullscreen()
			get_viewport().set_input_as_handled()

func _load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SETTINGS_PATH) != OK:
		return
	difficulty = clampi(int(cfg.get_value(SECTION, "difficulty", difficulty)), Difficulty.EASY, Difficulty.HARD)
	music_volume = clampf(float(cfg.get_value(SECTION, "music_volume", music_volume)), 0.0, 1.0)
	sfx_volume = clampf(float(cfg.get_value(SECTION, "sfx_volume", sfx_volume)), 0.0, 1.0)

func _save() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value(SECTION, "difficulty", difficulty)
	cfg.set_value(SECTION, "music_volume", music_volume)
	cfg.set_value(SECTION, "sfx_volume", sfx_volume)
	cfg.save(SETTINGS_PATH)
