class_name AnimUtil
extends RefCounted
## 从 anim/<id>_<state>.png 横向帧带构建 SpriteFrames（敌人 / 千子单位 / 塔上小人的共用工具）。
## 帧信息来自 anim/_anim_manifest.json 或 anim/_ts_manifest.json：{cell:[w,h], display_height, frames:{state:n}, fps:{state:f}}
## 缺某个动作的清单条目或图文件时：自动跳过该动作（只建存在的动作），帧数按图宽/cell 宽推算、帧率用动作默认值，不崩。

const ANIM_DIR := "res://assets/original/anim/"
const DEFAULT_FPS := {"idle": 8.0, "walk": 12.0, "attack": 12.0, "hurt": 15.0, "death": 12.0, "cast": 12.0}

static func build_frames(unit_id: String, spec: Dictionary, states: Array) -> SpriteFrames:
	var cell: Array = spec.get("cell", [128, 128])
	var cw := int(cell[0])
	var ch := int(cell[1])
	var frames: Dictionary = spec.get("frames", {})
	var fps_map: Dictionary = spec.get("fps", {})
	var sf := SpriteFrames.new()
	if sf.has_animation("default"):
		sf.remove_animation("default")
	var any := false
	for state in states:
		var tex_path := "%s%s_%s.png" % [ANIM_DIR, unit_id, state]
		if not ResourceLoader.exists(tex_path):
			continue
		var tex := load(tex_path) as Texture2D
		if tex == null:
			continue
		var count := int(frames.get(state, maxi(int(round(float(tex.get_width()) / float(maxi(cw, 1)))), 1)))
		sf.add_animation(state)
		sf.set_animation_speed(state, float(fps_map.get(state, DEFAULT_FPS.get(state, 10.0))))
		sf.set_animation_loop(state, state == "idle" or state == "walk")
		for i in count:
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(i * cw, 0, cw, ch)
			sf.add_frame(state, at)
		any = true
	return sf if any else null

## 某动作播放一次所需时间（秒）；无该动作返回 0
static func anim_duration(sf: SpriteFrames, state: String) -> float:
	if sf == null or not sf.has_animation(state):
		return 0.0
	return float(sf.get_frame_count(state)) / maxf(sf.get_animation_speed(state), 1.0)
