class_name Minigame
extends Control
# Timing game used for fishing and catching: stop the needle inside the glowing band.
# Three tries; two hits wins.

signal finished(success: bool)

var speed := 1.0
var band := 0.16
var pos := 0.0
var dirn := 1.0
var center := 0.5
var hits := 0
var tries := 0
var rounds := 3
var need := 2
var running := true
var flash := 0.0
var flash_col := Color.WHITE
var msg := ""
var pause_t := 0.0
var hits_list: Array = []

func setup(spd: float, band_w: float) -> void:
	speed = spd
	band = band_w
	custom_minimum_size = Vector2(560, 120)
	_new_round()

func _new_round() -> void:
	center = randf_range(0.2, 0.8)
	pos = randf()
	dirn = 1.0 if randf() < 0.5 else -1.0

func _process(delta: float) -> void:
	flash = maxf(0.0, flash - delta * 2.0)
	if pause_t > 0.0:
		pause_t -= delta
		if pause_t <= 0.0:
			if tries >= rounds or hits >= need or (rounds - tries) + hits < need:
				running = false
				finished.emit(hits >= need)
			else:
				_new_round()
		queue_redraw()
		return
	if not running:
		return
	pos += dirn * speed * delta
	if pos > 1.0:
		pos = 1.0
		dirn = -1.0
	elif pos < 0.0:
		pos = 0.0
		dirn = 1.0
	queue_redraw()

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_stop()
		accept_event()

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_SPACE:
		_stop()
		get_viewport().set_input_as_handled()

func _stop() -> void:
	if not running or pause_t > 0.0:
		return
	tries += 1
	if absf(pos - center) <= band * 0.5:
		hits += 1
		hits_list.append(true)
		flash_col = Color(0.5, 1.0, 0.8)
		msg = "Hit!"
		Pad.rumble(0.6, 0.15, 0.10)
		Audio.sfx("hit_good")
	else:
		hits_list.append(false)
		flash_col = Color(1.0, 0.45, 0.35)
		msg = "Missed"
		Pad.rumble(0.1, 0.6, 0.22)
		Audio.sfx("miss")
	flash = 1.0
	pause_t = 0.7

func _draw() -> void:
	var w := size.x
	var r := Rect2(20, 36, w - 40, 34)
	draw_rect(r.grow(4), Color(0.35, 0.22, 0.08), true)
	draw_rect(r.grow(2), Color(0.85, 0.65, 0.3), true)
	draw_rect(r, Color(0.06, 0.16, 0.2), true)
	var bx := r.position.x + (center - band * 0.5) * r.size.x
	draw_rect(Rect2(bx, r.position.y, band * r.size.x, r.size.y), Color(0.3, 0.9, 0.85, 0.55 + 0.3 * sin(Time.get_ticks_msec() * 0.008)), true)
	draw_rect(Rect2(bx, r.position.y, 2, r.size.y), Color(0.8, 1.0, 1.0), true)
	draw_rect(Rect2(bx + band * r.size.x - 2, r.position.y, 2, r.size.y), Color(0.8, 1.0, 1.0), true)
	var nx := r.position.x + pos * r.size.x
	draw_rect(Rect2(nx - 3, r.position.y - 10, 6, r.size.y + 20), Color(1.0, 0.85, 0.4), true)
	draw_circle(Vector2(nx, r.position.y - 12), 7, Color(1.0, 0.85, 0.4))
	if flash > 0.0:
		draw_rect(r, Color(flash_col.r, flash_col.g, flash_col.b, flash * 0.35), true)
	var f := UI.font("AlegreyaSans-Bold")
	for i in rounds:
		var c := Color(0.3, 0.25, 0.2)
		if i < tries:
			c = Color(0.35, 0.85, 0.6) if i < hits_list.size() and hits_list[i] else Color(0.85, 0.35, 0.3)
		draw_circle(Vector2(w * 0.5 + (i - 1) * 30, 96), 10, Color(0.2, 0.12, 0.05))
		draw_circle(Vector2(w * 0.5 + (i - 1) * 30, 96), 8, c)
	if msg != "" and pause_t > 0.0:
		draw_string(f, Vector2(0, 24), msg, HORIZONTAL_ALIGNMENT_CENTER, w, 24, flash_col.darkened(0.3))
