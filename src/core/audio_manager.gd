extends Node
## 音效 / 音乐播放器（Autoload）。池化 AudioStreamPlayer，资源不存在时静默跳过。
## 音频文件由 dev/gen_audio.py 程序化合成（占位品质），后续可直接覆盖同名 wav 替换。

const SFX_DIR := "res://assets/audio/"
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
}
## 各塔开火音效（按 TowerData.id 映射）
const FIRE_SFX := {
	&"rubric_marine": "fire_bolter",
	&"sorcerer": "fire_plasma",
	&"pyramid_nexus": "fire_nova",
	&"frost_spire": "fire_frost",
	&"flame_brazier": "fire_flame",
}
const BGM_PATH := "res://assets/audio/bgm_prospero_jimeng.mp3"
const CUE_PATH := "res://assets/audio/bgm_awakening_cue.mp3"
const POOL_SIZE := 10

var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _music: AudioStreamPlayer
var _cue: AudioStreamPlayer
var _sfx_cache: Dictionary = {}
var _last_ms: Dictionary = {}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in POOL_SIZE:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_pool.append(p)
	_music = AudioStreamPlayer.new()
	_music.bus = "Master"
	add_child(_music)
	_cue = AudioStreamPlayer.new()
	_cue.bus = "Master"
	add_child(_cue)
	_wire_events()

func _wire_events() -> void:
	EventBus.tower_built.connect(func(_tower): play("build"))
	EventBus.tower_upgraded.connect(func(_tower): play("upgrade"))
	EventBus.tower_sold.connect(func(_tower, _refund): play("sell"))
	EventBus.enemy_died.connect(func(_enemy, _reward): play("kill", -4.0))
	EventBus.enemy_leaked.connect(func(_enemy, _cost): play("leak"))
	EventBus.wave_started.connect(func(_index, _total, _title): play("wave"))
	EventBus.victory.connect(func(): play("victory"))
	EventBus.defeat.connect(func(): play("defeat"))
	EventBus.tower_frozen.connect(func(_tower): play("freeze"))
	EventBus.sanctuary_state_changed.connect(func(ready): if ready: play("ready"))
	EventBus.sanctuary_fired.connect(func(_target): play("beam"))
	EventBus.awakening_started.connect(func():
		play("awakening")
		play_cue(CUE_PATH)
	)

func _stream_for(sfx_name: String) -> AudioStream:
	if _sfx_cache.has(sfx_name):
		return _sfx_cache[sfx_name]
	var file_name: String = SFX_FILES.get(sfx_name, "")
	if file_name == "":
		return null
	var path := SFX_DIR + file_name
	if not ResourceLoader.exists(path):
		return null
	var stream: AudioStream = load(path)
	_sfx_cache[sfx_name] = stream
	return stream

func play(sfx_name: String, volume_db: float = 0.0) -> void:
	# 同名音效 45ms 内不重复触发，避免多塔齐射叠成噪音
	var now := Time.get_ticks_msec()
	if now - int(_last_ms.get(sfx_name, -10000)) < 45:
		return
	_last_ms[sfx_name] = now
	var stream := _stream_for(sfx_name)
	if stream == null:
		return
	var player := _pool[_next]
	_next = (_next + 1) % _pool.size()
	player.stream = stream
	player.volume_db = volume_db
	player.play()

## 循环播放 BGM；同一首正在播时不重播（跨场景保持连续）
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

## 塔开火音效（轻柔短促，按塔 id 选择）
func play_fire(tower_id: StringName) -> void:
	var sfx_name: String = FIRE_SFX.get(tower_id, "")
	if sfx_name != "":
		play(sfx_name, -7.0)
