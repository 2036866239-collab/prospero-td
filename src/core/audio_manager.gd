extends Node
## 音效 / 音乐播放器（Autoload）。池化 AudioStreamPlayer，资源不存在时静默跳过。
## v2 音频治理：
##  - 按 assets/original/audio_manifest_v2.json 解析 33 个事件（路径/音量/音高/tier1-t2 开火映射/fallback_v1）；
##    未覆盖的 v1 事件（build/upgrade/sell/victory/defeat/freeze/ready/awakening）继续用 assets/audio/ 旧文件。
##  - 同名音效 45ms 内最多触发 1 次（同帧同类 ≤ 1）。
##  - 音效池 24；wave/howl/boom/hero_ult/awakening 等长/重要音效走专用通道，不被短音覆盖。
##  - 击杀同帧只留 kill 主音，金币“叮”在金币飞到 HUD（coin_fly_finished，约 0.35s 后）才响；圣所不叠 hit_energy。
##  - EventBus 连接全部用成员方法（不用 lambda）。
##  - play_music 先停 _cue；cue 用于原体之怒过场曲。

const SFX_DIR := "res://assets/audio/"
const MANIFEST_V2 := "res://assets/original/audio_manifest_v2.json"
const SFX_FILES := {
	"build": "sfx_build.wav",
	"upgrade": "sfx_upgrade.wav",
	"sell": "sfx_sell.wav",
	"kill": "sfx_kill.wav",
	"leak": "sfx_leak.wav",
	"wave": "sfx_wave_horn.wav",
	"victory": "sfx_victory.wav",
	"defeat": "sfx_defeat.wav",
	"freeze": "sfx_freeze.wav",
	"ready": "sfx_ready.wav",
	"beam": "sfx_beam.wav",
	"awakening": "sfx_awakening.wav",
	"fire_bolter": "sfx_fire_bolter.wav",
	"fire_plasma": "sfx_fire_plasma.wav",
	"fire_nova": "sfx_fire_nova.wav",
	"fire_frost": "sfx_fire_frost.wav",
	"fire_flame": "sfx_fire_flame.wav",
	"coin": "sfx_coin.wav",
	"howl": "sfx_wolf_howl.wav",
	"boom": "sfx_boom.wav",
	"wave_clear": "sfx_wave_clear.wav",
	"ice_crack": "sfx_ice_crack.wav",
	"skill_ready": "sfx_skill_ready.wav",
	"skill_cast": "sfx_skill_cast.wav",
	"hero_levelup": "sfx_hero_levelup.wav",
	"hero_die": "sfx_hero_die.wav",
	"hero_ult": "sfx_hero_ult.wav",
	"meteor": "sfx_meteor.wav",
	"reinforce": "sfx_reinforce.wav",
	"melee_hit": "sfx_melee_hit.wav",
	"hit_physical": "sfx_hit_physical.wav",
	"hit_energy": "sfx_hit_energy.wav",
	"hit_frost": "sfx_hit_frost.wav",
}
const SFX_FALLBACK := {
	"coin": "ready",
	"howl": "leak",
	"boom": "wave",
	"wave_clear": "ready",
	"ice_crack": "freeze",
	"skill_ready": "ready",
	"skill_cast": "ready",
	"hero_levelup": "upgrade",
	"hero_die": "defeat",
	"hero_ult": "awakening",
	"meteor": "awakening",
	"reinforce": "build",
	"melee_hit": "kill",
	"hit_physical": "kill",
	"hit_energy": "kill",
	"hit_frost": "freeze",
}
## 清单缺失时各塔开火音的 v1 回退（按 TowerData.id 映射）
const FIRE_SFX := {
	&"rubric_marine": "fire_bolter",
	&"sorcerer": "fire_plasma",
	&"pyramid_nexus": "fire_nova",
	&"frost_spire": "fire_frost",
	&"flame_brazier": "fire_flame",
}
## 长/重要事件：专用通道，不被短音效占用
const PRIORITY_EVENTS := ["wave", "howl", "boom", "awakening", "hero_ult", "meteor", "victory", "defeat", "leak", "skill_cast"]
const BGM_PATH := "res://assets/audio/bgm_prospero_jimeng.mp3"
const CUE_PATH := "res://assets/audio/bgm_awakening_cue.mp3"
const POOL_SIZE := 24
const THROTTLE_MS := 45

var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _dedicated: Dictionary = {}
var _music: AudioStreamPlayer
var _cue: AudioStreamPlayer
var _sfx_cache: Dictionary = {}
var _last_ms: Dictionary = {}
var _debug_counts: Dictionary = {}
var _manifest_loaded := false
var _manifest_base_dir := ""
var _manifest_events: Dictionary = {}
var _manifest_tower_fire: Dictionary = {}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_ensure_buses()
	for i in POOL_SIZE:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_pool.append(p)
	_music = AudioStreamPlayer.new()
	_music.bus = "Music"
	add_child(_music)
	_cue = AudioStreamPlayer.new()
	_cue.bus = "Music"
	add_child(_cue)
	_ensure_manifest()
	_wire_events()

## 确保 "Music" / "SFX" 两条总线存在（都送往 Master；已存在则跳过）
func _ensure_buses() -> void:
	for bus_name in ["Music", "SFX"]:
		if AudioServer.get_bus_index(bus_name) < 0:
			var idx := AudioServer.bus_count
			AudioServer.add_bus(idx)
			AudioServer.set_bus_name(idx, bus_name)
			AudioServer.set_bus_send(idx, "Master")

func set_music_volume(v: float) -> void:
	_set_bus_volume("Music", v)

func set_sfx_volume(v: float) -> void:
	_set_bus_volume("SFX", v)

func _set_bus_volume(bus_name: String, v: float) -> void:
	var idx := AudioServer.get_bus_index(bus_name)
	if idx < 0:
		return
	AudioServer.set_bus_mute(idx, v <= 0.001)
	AudioServer.set_bus_volume_db(idx, linear_to_db(clampf(v, 0.0001, 1.0)))

# ---------------------------------------------------------------- EventBus（成员方法）

func _wire_events() -> void:
	EventBus.tower_built.connect(_on_tower_built)
	EventBus.tower_upgraded.connect(_on_tower_upgraded)
	EventBus.tower_sold.connect(_on_tower_sold)
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.enemy_leaked.connect(_on_enemy_leaked)
	EventBus.wave_started.connect(_on_wave_started)
	EventBus.victory.connect(_on_victory)
	EventBus.defeat.connect(_on_defeat)
	EventBus.tower_frozen.connect(_on_tower_frozen)
	EventBus.sanctuary_state_changed.connect(_on_sanctuary_state_changed)
	EventBus.sanctuary_fired.connect(_on_sanctuary_fired)
	EventBus.awakening_started.connect(_on_awakening_started)
	EventBus.coin_fly_finished.connect(_on_coin_fly_finished)

func _on_tower_built(_tower) -> void:
	play("build")

func _on_tower_upgraded(_tower) -> void:
	play("upgrade")

func _on_tower_sold(_tower, _refund) -> void:
	play("sell")

func _on_enemy_died(_enemy, _reward) -> void:
	play("kill")

func _on_enemy_leaked(_enemy, _cost) -> void:
	play("leak")

func _on_wave_started(_index, _total, _title) -> void:
	play("wave")

func _on_victory() -> void:
	play("victory")

func _on_defeat() -> void:
	play("defeat")

func _on_tower_frozen(_tower) -> void:
	play("freeze")

func _on_sanctuary_state_changed(ready) -> void:
	if ready:
		play("ready")

func _on_sanctuary_fired(_target) -> void:
	play_fire(&"sanctuary", 1)

func _on_awakening_started() -> void:
	play("awakening")
	play_cue(CUE_PATH)

## 击杀金币飞到 HUD 金币位（约 0.35s 后）才响“叮”——与击杀主音错开，不叠声
func _on_coin_fly_finished() -> void:
	play("coin")

# ---------------------------------------------------------------- v2 清单解析

func _ensure_manifest() -> void:
	if _manifest_loaded:
		return
	_manifest_loaded = true
	if not FileAccess.file_exists(MANIFEST_V2):
		return
	var f := FileAccess.open(MANIFEST_V2, FileAccess.READ)
	if f == null:
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	_manifest_base_dir = String(parsed.get("base_dir", ""))
	var ev = parsed.get("events", {})
	if ev is Dictionary:
		_manifest_events = ev
	var tf = parsed.get("tower_fire", {})
	if tf is Dictionary:
		_manifest_tower_fire = tf

func _event_entry(sfx_name: String) -> Dictionary:
	_ensure_manifest()
	if _manifest_events.has(sfx_name):
		var e = _manifest_events[sfx_name]
		if e is Dictionary:
			return e
	return {}

func _event_volume(sfx_name: String) -> float:
	var e := _event_entry(sfx_name)
	return float(e.get("volume_db", 0.0))

func _event_pitch(sfx_name: String) -> float:
	var e := _event_entry(sfx_name)
	var p := float(e.get("pitch", 1.0))
	var jit := float(e.get("pitch_jitter", 0.0))
	if jit > 0.0:
		p += randf_range(-jit, jit)
	return p

func _resolve_stream(sfx_name: String) -> AudioStream:
	if _sfx_cache.has(sfx_name):
		return _sfx_cache[sfx_name]
	# 1) v2 清单：path → base_dir+file → fallback_v1
	var entry := _event_entry(sfx_name)
	if not entry.is_empty():
		var p := String(entry.get("path", ""))
		if (p == "" or not ResourceLoader.exists(p)) and _manifest_base_dir != "":
			p = _manifest_base_dir + String(entry.get("file", ""))
		if p != "" and ResourceLoader.exists(p):
			var s: AudioStream = load(p)
			_sfx_cache[sfx_name] = s
			return s
		var fb: String = String(entry.get("fallback_v1", ""))
		if fb != "" and ResourceLoader.exists(fb):
			var fs: AudioStream = load(fb)
			_sfx_cache[sfx_name] = fs
			return fs
	# 2) v1 表（assets/audio/）→ 3) SFX_FALLBACK 链
	var file_name: String = SFX_FILES.get(sfx_name, "")
	if file_name != "":
		var v1_path := SFX_DIR + file_name
		if ResourceLoader.exists(v1_path):
			var s2: AudioStream = load(v1_path)
			_sfx_cache[sfx_name] = s2
			return s2
	var fb_name: String = SFX_FALLBACK.get(sfx_name, "")
	if fb_name != "" and fb_name != sfx_name:
		var s3 := _resolve_stream(fb_name)
		if s3 != null:
			_sfx_cache[sfx_name] = s3
			return s3
	_sfx_cache[sfx_name] = null
	return null

# ---------------------------------------------------------------- 播放

func _dedicated_player(sfx_name: String) -> AudioStreamPlayer:
	if _dedicated.has(sfx_name):
		return _dedicated[sfx_name]
	var p := AudioStreamPlayer.new()
	p.bus = "SFX"
	add_child(p)
	_dedicated[sfx_name] = p
	return p

## 优先借用空闲池位；池满才轮转覆盖（配合 POOL_SIZE=24 基本不会截断）
func _borrow_pool_player() -> AudioStreamPlayer:
	for i in _pool.size():
		var idx := (_next + i) % _pool.size()
		if not _pool[idx].playing:
			_next = (idx + 1) % _pool.size()
			return _pool[idx]
	var p := _pool[_next]
	_next = (_next + 1) % _pool.size()
	return p

## 播放音效事件。volume_offset_db 叠加在清单建议音量之上（默认 0 = 用清单建议值 / v1 0 dB）
func play(sfx_name: String, volume_offset_db: float = 0.0) -> void:
	# 同名音效 45ms 内不重复触发：同帧同类 ≤ 1，避免多塔齐射叠成噪音
	var now := Time.get_ticks_msec()
	if now - int(_last_ms.get(sfx_name, -10000)) < THROTTLE_MS:
		return
	_last_ms[sfx_name] = now
	var stream := _resolve_stream(sfx_name)
	if stream == null:
		return
	_debug_counts[sfx_name] = int(_debug_counts.get(sfx_name, 0)) + 1
	var player: AudioStreamPlayer
	if PRIORITY_EVENTS.has(sfx_name):
		player = _dedicated_player(sfx_name)
	else:
		player = _borrow_pool_player()
	player.stream = stream
	player.volume_db = _event_volume(sfx_name) + volume_offset_db
	player.pitch_scale = _event_pitch(sfx_name)
	player.play()

## 某事件当前是否在播（--r1test 校验长音效不被短音覆盖）
func is_event_playing(sfx_name: String) -> bool:
	if _dedicated.has(sfx_name):
		return (_dedicated[sfx_name] as AudioStreamPlayer).playing
	var stream := _resolve_stream(sfx_name)
	for p in _pool:
		if p.playing and p.stream == stream:
			return true
	return false

func debug_reset_counts() -> void:
	_debug_counts.clear()

func debug_count(sfx_name: String) -> int:
	return int(_debug_counts.get(sfx_name, 0))

## 循环播放 BGM；同一首正在播时不重播（跨场景保持连续）；先停 _cue
func play_music(path: String, volume_db: float = -9.0) -> void:
	if not ResourceLoader.exists(path):
		return
	if _music.playing and _music.stream != null and _music.stream.resource_path == path:
		return
	if _cue.playing:
		_cue.stop()
	var stream: AudioStream = load(path)
	if stream is AudioStreamWAV:
		var wav := stream as AudioStreamWAV
		wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
		wav.loop_begin = 0
		wav.loop_end = int(wav.get_length() * wav.mix_rate)
	elif stream is AudioStreamMP3:
		(stream as AudioStreamMP3).loop = true
	_music.stream = stream
	_music.volume_db = volume_db
	_music.play()

func stop_music() -> void:
	_music.stop()

## 演出过场曲：停掉循环 BGM，单独播一条不循环的 short cue（如"原体之怒"高潮段）
func play_cue(path: String, volume_db: float = -3.0) -> void:
	if not ResourceLoader.exists(path):
		return
	_music.stop()
	var stream: AudioStream = load(path)
	if stream is AudioStreamMP3:
		(stream as AudioStreamMP3).loop = false
	_cue.stream = stream
	_cue.volume_db = volume_db
	_cue.play()

func stop_cue() -> void:
	_cue.stop()

## 塔开火音效：优先按清单 tower_fire[id][tier1|tier2] 选择；缺清单回退 v1 开火音
## tier2 = 满级或已选分支（由调用方判定传入）
func play_fire(tower_id: StringName, tier := 1) -> void:
	_ensure_manifest()
	var key := "tier%d" % (2 if tier >= 2 else 1)
	var ev := ""
	if _manifest_tower_fire.has(String(tower_id)):
		var m = _manifest_tower_fire[String(tower_id)]
		if m is Dictionary:
			ev = String(m.get(key, ""))
	if ev != "":
		play(ev)
		return
	if tower_id == &"sanctuary":
		play("beam")
		return
	var v1_name: String = FIRE_SFX.get(tower_id, "")
	if v1_name != "":
		play(v1_name)
