extends Control
## 第二关开场动画：全屏播放 assets/original/video/level02_intro.ogv，播完/跳过 → 进入战斗。
## 无视频或 headless（无显示设备）时直接跳过进战斗。

const VIDEO_PATH := "res://assets/original/video/level02_intro.ogv"

var _player: VideoStreamPlayer = null
var _done := false

func _ready() -> void:
	theme = UiStyle.make_theme()
	UiStyle.apply_ui_root(self)
	AudioManager.play_music(AudioManager.BGM_PATH)

	var bg := ColorRect.new()
	bg.color = Color(0.02, 0.015, 0.03)
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	if not ResourceLoader.exists(VIDEO_PATH) or DisplayServer.get_name() == "headless":
		_finish.call_deferred()
		return

	_player = VideoStreamPlayer.new()
	_player.expand = true
	_player.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_player.stream = load(VIDEO_PATH) as VideoStream
	_player.finished.connect(_finish)
	add_child(_player)
	_player.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var skip := Button.new()
	skip.text = "跳过动画"
	UiStyle.style_button(skip, 12)
	skip.pressed.connect(_finish)
	add_child(skip)
	skip.reset_size()
	skip.position = Vector2(1280.0 - skip.size.x - 24.0, 720.0 - skip.size.y - 20.0)

	_player.play()

func _unhandled_input(event: InputEvent) -> void:
	if _done:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if key == KEY_SPACE or key == KEY_ENTER or key == KEY_ESCAPE:
			_finish()

func _finish() -> void:
	if _done:
		return
	_done = true
	if _player != null:
		_player.stop()
	get_tree().change_scene_to_file("res://scenes/game.tscn")
