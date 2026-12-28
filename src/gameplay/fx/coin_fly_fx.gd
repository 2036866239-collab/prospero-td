class_name CoinFlyFx
extends Node2D
## 击杀金币飞向 HUD（§6 击杀）：每枚金币从击杀点沿抛物线飞向屏幕上的 HUD 金币位，总时长约 0.35s。
## 全部到达后发 EventBus.coin_fly_finished（HUD 金币图标跳一下）。贴图缺失时画程序化金币兜底。

const TEX_PATH := "res://assets/original/ui/icon_gold.png"
const COIN_SIZE := 24.0

var _coins: Array[Dictionary] = []
var _t := 0.0
var _total := 0.35
var _done := false
var _has_tex := false

static func spawn(parent: Node, from: Vector2, to: Vector2, count := 4, total := 0.35, stagger := 0.05) -> CoinFlyFx:
	if parent == null:
		return null
	var fx := CoinFlyFx.new()
	fx._total = maxf(total, 0.1)
	fx.position = Vector2.ZERO
	fx.z_index = 36
	var tex: Texture2D = null
	if ResourceLoader.exists(TEX_PATH):
		tex = load(TEX_PATH) as Texture2D
	fx._has_tex = tex != null
	var c := maxi(count, 1)
	for i in c:
		var delay := minf(float(i) * stagger, fx._total * 0.5)
		var spr: Sprite2D = null
		if tex != null:
			spr = Sprite2D.new()
			spr.texture = tex
			var s := COIN_SIZE / float(maxi(maxi(tex.get_width(), tex.get_height()), 1))
			spr.scale = Vector2(s, s)
			spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			fx.add_child(spr)
		var start := from + Vector2(Feel.rnd_range(-18.0, 18.0), Feel.rnd_range(-12.0, 12.0))
		var end := to + Vector2(Feel.rnd_range(-5.0, 5.0), Feel.rnd_range(-5.0, 5.0))
		fx._coins.append({
			"delay": delay,
			"travel": maxf(fx._total - delay, 0.08),
			"start": start,
			"end": end,
			"arc": Feel.rnd_range(70.0, 130.0) + float(i) * 8.0,
			"sway": Feel.rnd_range(-26.0, 26.0),
			"spin": Feel.rnd_range(0.0, TAU),
			"sprite": spr,
			"base_scale": spr.scale.x if spr != null else 1.0,
		})
	parent.add_child(fx)
	return fx

func _coin_pos(c: Dictionary, k: float) -> Vector2:
	var e := k * k * (3.0 - 2.0 * k)
	var pos: Vector2 = (c["start"] as Vector2).lerp(c["end"] as Vector2, e)
	pos.y -= float(c["arc"]) * 4.0 * e * (1.0 - e)
	pos.x += sin(e * PI) * float(c["sway"])
	return pos

func _process(delta: float) -> void:
	if _done:
		return
	_t += delta
	var all_done := true
	for c in _coins:
		var local_t := _t - float(c["delay"])
		var spr: Sprite2D = c["sprite"]
		if local_t >= float(c["travel"]):
			if spr != null:
				spr.visible = false
			continue
		all_done = false
		var k := clampf(local_t / float(c["travel"]), 0.0, 1.0)
		var pos := _coin_pos(c, k)
		if spr != null:
			spr.position = pos
			var squash := absf(cos(float(c["spin"]) + k * PI * 3.0))
			spr.scale = Vector2(float(c["base_scale"]) * (0.35 + 0.65 * squash), float(c["base_scale"]))
			spr.modulate.a = 1.0 - smoothstep(0.85, 1.0, k) * 0.7
	if not _has_tex:
		queue_redraw()
	if all_done:
		_done = true
		EventBus.coin_fly_finished.emit()
		queue_free()

func _draw() -> void:
	if _has_tex:
		return
	for c in _coins:
		var local_t := _t - float(c["delay"])
		if local_t < 0.0:
			continue
		var k := clampf(local_t / float(c["travel"]), 0.0, 1.0)
		var pos := _coin_pos(c, k)
		var r := 9.0 * (0.6 + 0.4 * absf(cos(float(c["spin"]) + k * PI * 3.0)))
		draw_circle(pos, r + 1.5, Color(0.25, 0.16, 0.04, 0.9))
		draw_circle(pos, r, Color(1.0, 0.82, 0.32, 0.95))
