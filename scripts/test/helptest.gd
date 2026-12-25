extends Node
# The things that are there to help somebody along:   --test-helps
# the Keeper's advice (on many mornings, in good shape and in bad), calling the next wave, the speed a night begins at, Esc on every
# kind of page, the size of the writing and How to Play.

var main
var bad := 0

func ok(what: String, yes: bool, more := "") -> void:
	if not yes:
		bad += 1
	print("   ", "ok  " if yes else "FAIL", " ", what, "  ", more)

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k as Key
		e.pressed = down
		Input.parse_input_event(e)
	Input.flush_buffered_events()
	await _wait(0.15)

func run(m, only := "") -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	var heard := {}
	for d in [] if only in ["keys", "pages"] else [1, 2, 4, 7, 13, 20, 24, 33, 40, 46, 56, 63, 70, 84, 90, 100, 116, 120, 130]:
		for poor in [true, false]:
			sh._state(d, true)
			await sh._begin()
			var g: Game = main.game
			G.state.brass = 15 if poor else 900
			if poor:
				for p in g.world.pads:
					if p.tower and not int(p.index) in [2, 4]:
						g.dir.remove_tower(p)
			var l := Advice.list(g)
			ok("day %d, %s: %d pieces" % [d, "badly off" if poor else "well off", l.size()], l.size() in [1, 2, 3] and l.all(func(q): return not "%" in q.says and q.says.length() > 20))
			for q in l:
				if not heard.has(q.says):
					heard[q.says] = true
					print("      %3d  %s%s" % [q.w, q.says, "   [%s]" % q.go if q.has("go") else ""])
			for i in l.size():
				if l[i].has("go"):
					l[i].do.call()
					await _wait(0.05)
					g.hud.close_dialogs()
					g.select_pad(-1)
	if only in ["", "pages"]:
		await _pages(sh)
		await _night(sh)
	if only in ["", "keys"]:
		await _keys(sh)
		await _pad(sh)
		await _first(sh)
	print("HELPS ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
	get_tree().quit()

# Esc leaves every page that has a harmless way out, and asks for nothing
func _pages(sh) -> void:
	sh._state(70, true)
	await sh._begin()
	var g: Game = main.game
	for f in ["open_boat", "open_buildings", "open_pets", "open_bench", "open_stones"]:
		g.call(f)
		await _wait(0.1)
		ok(f + " opens", g.hud.has_dialog())
		await _key(KEY_ESCAPE)
		ok("Esc closes it", not g.hud.has_dialog() and not get_tree().paused)
	await _key(KEY_H)
	ok("H asks the Keeper", g.hud.has_dialog())
	await _key(KEY_ESCAPE)
	ok("Esc closes it", not g.hud.has_dialog())
	await _key(KEY_ESCAPE)
	ok("Esc opens the menu, and time stands still", g.hud.has_dialog() and get_tree().paused)
	await _key(KEY_ESCAPE)
	ok("Esc again: on it goes", not g.hud.has_dialog() and not get_tree().paused)
	for f in ["open_settings", "open_howto"]:
		get_tree().paused = true
		main.call(f)
		await _wait(0.1)
		ok(f + " opens", main.ui_layer.get_child_count() > 0)
		await _key(KEY_ESCAPE)
		ok("Esc closes it, and time goes on", main._way_out() == null and not get_tree().paused)
	var was: Rect2 = get_viewport().get_visible_rect()
	G.settings.text = "larger"
	main.apply_size()
	await _wait(0.1)
	var room: Rect2 = get_viewport().get_visible_rect()
	ok("the writing is bigger", room.size.x < was.size.x * 0.8, str(room.size))
	for sec in Journal.sections():
		var j := Journal.open(g, sec.id)
		await _wait(0.4)
		var book := j.stage.get_global_transform() * Rect2(Vector2.ZERO, Journal.BOOK)
		for r in j.ribbons:
			book = book.merge(r.get_global_rect())
		ok("the Journal fits: " + sec.id, room.grow(1.0).encloses(book), str(book))
		j.free()
	Paint.open(g)
	await _wait(0.2)
	var shelf: Control = g.hud.dialog_layer.find_children("*", "PanelContainer", true, false)[0]
	ok("the paint fits", room.encloses(shelf.get_global_rect()), str(shelf.get_global_rect()))
	await _key(KEY_ESCAPE)
	for t in [["12 Feats", "The Keeper has been counting.  +138 sea glass, and a new colour: Midnight and Brass"], ["The Light That Does Not Flicker", "A long, long line of small writing under it that nobody could possibly need, and then some more"]]:
		g.hud.show_banner(t[0], t[1])
		var l: Label = g.hud.banner_sub
		ok("a long line under a banner fits", l.get_theme_font("font").get_string_size(t[1], HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x < room.size.x - 550.0)
	G.settings.text = "normal"
	main.apply_size()

# every key can be another one, and everything that names it says so
func _keys(sh) -> void:
	Keys.start_over()
	sh._state(12, true)
	await sh._begin()
	var g: Game = main.game
	main.open_keys()
	await _wait(0.1)
	ok("a button for each", main.key_btns.size() == Keys.ACTIONS.size())
	main.key_btns.advice.pressed.emit()
	await _key(KEY_K)
	ok("K asks the Keeper now", Keys.key("advice") == KEY_K and main.key_btns.advice.text == "K")
	main.key_btns.flare.pressed.emit()
	await _key(KEY_F11)
	ok("F11 stays what it is", Keys.key("flare") == KEY_F and main.asking == "flare")
	await _key(KEY_SPACE)
	ok("two that change places", Keys.key("flare") == KEY_SPACE and Keys.key("speed") == KEY_F, "%s %s" % [Keys.called("flare"), Keys.called("speed")])
	main.key_btns.map.pressed.emit()
	await _key(KEY_ESCAPE)
	ok("Esc leaves it as it was, and the page open", Keys.key("map") == KEY_M and main.asking == "" and main._way_out() != null)
	await _key(KEY_ESCAPE)
	ok("Esc again closes the page", main._way_out() == null)
	await _key(KEY_H)
	ok("H does nothing any more", not g.hud.has_dialog())
	await _key(KEY_K)
	ok("K does", g.hud.has_dialog())
	await _key(KEY_ESCAPE)
	Engine.time_scale = 4.0
	await g.begin_night()
	Engine.time_scale = 1.0
	ok("the button says so too", g.hud.flare_btn.text.begins_with("Flare (Space)"), g.hud.flare_btn.text)
	await _key(KEY_SPACE)
	ok("Space aims the flare", g.flare_aim)
	await _key(KEY_SPACE)
	await _key(KEY_F)
	ok("F makes time go faster", g.speed == 2)
	Engine.time_scale = 1.0
	# kept, and read back
	G.save_settings()
	G.settings.keys = {}
	G.load_settings()
	ok("and it is all still so tomorrow", Keys.key("advice") == KEY_K and Keys.key("speed") == KEY_F)
	Keys.start_over()
	G.save_settings()
	ok("as they were at first", Keys.key("advice") == KEY_H)

func _stick(axis: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = axis as JoyAxis
	e.axis_value = v
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func _btn(b: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b as JoyButton
		e.pressed = down
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await _wait(0.08)

func _over() -> Control:
	return get_viewport().gui_get_hovered_control()

# a controller does everything that a mouse and keys do
func _pad(sh) -> void:
	sh._state(12, true)
	await sh._begin()
	var g: Game = main.game
	var was: Vector3 = g.rig.target_goal
	_stick(JOY_AXIS_RIGHT_X, 1.0)
	await _wait(0.4)
	_stick(JOY_AXIS_RIGHT_X, 0.0)
	ok("the right stick moves the view", g.rig.target_goal.x > was.x + 1.0)
	var far := g.rig.dist_target
	_stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _wait(0.3)
	_stick(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	ok("RT goes closer", g.rig.dist_target < far * 0.9)
	if DisplayServer.get_name() != "headless":
		var there := get_viewport().get_mouse_position()
		_stick(JOY_AXIS_LEFT_X, -1.0)
		await _wait(0.6)
		_stick(JOY_AXIS_LEFT_X, 0.0)
		await _wait(0.1)
		ok("the left stick moves the pointer", get_viewport().get_mouse_position().x < there.x - 100.0 and absf(get_viewport().get_mouse_position().y - there.y) < 4.0, "%s %s" % [there, get_viewport().get_mouse_position()])
	was = g.rig.target_goal
	await _wait(0.2)
	ok("and it stays where it is let go", g.rig.target_goal.distance_to(was) < 0.01)
	await _btn(JOY_BUTTON_X)
	ok("X asks the Keeper", g.hud.has_dialog())
	await _btn(JOY_BUTTON_B)
	ok("B closes the page", not g.hud.has_dialog())
	await _btn(JOY_BUTTON_B)
	ok("and does nothing when there is none", not g.hud.has_dialog())
	await _btn(JOY_BUTTON_START)
	ok("Start is the menu", get_tree().paused)
	await _btn(JOY_BUTTON_B)
	ok("B: on it goes", not get_tree().paused)
	# the cross: along the row at the bottom, up to a pad, and on a page from one button to the next
	var row: Array = []
	g.look_home()
	g.rig.snap()
	await main.pad._go_to([Rect2(), g.hud.main_btn])
	await _wait(0.1)
	for i in 12:
		await _btn(JOY_BUTTON_DPAD_LEFT)
	for i in 12:
		if _over() is Button and not _over() in row:
			row.append(_over())
		await _btn(JOY_BUTTON_DPAD_RIGHT)
	ok("the cross goes along the row of buttons", row.size() >= 5 and g.hud.main_btn in row, str(row.map(func(q): return q.text)))
	g.hovered = -1
	for i in 6:
		await _btn(JOY_BUTTON_DPAD_UP)
		if g.hovered >= 0:
			break
	ok("and up from there to a place to build", g.hovered >= 0, str(g.hovered))
	await _btn(JOY_BUTTON_A)
	ok("which A chooses", g.selected == g.hovered)
	await _btn(JOY_BUTTON_B)
	g.open_menu()
	await _wait(0.2)
	var names: Array = []
	for i in 12:
		await _btn(JOY_BUTTON_DPAD_UP)
	for i in 14:
		if _over() is Button and not _over().text in names:
			names.append(_over().text)
		await _btn(JOY_BUTTON_DPAD_DOWN)
	var there: Array = main.pad._things().map(func(q): return q[1].text)
	ok("on a page it gets to every button, and to nothing behind the page", names.size() == there.size() and there.size() >= 4, "%s of %s" % [names, there])
	await _btn(JOY_BUTTON_B)
	# a click with A, on whatever the pointer is over
	g.open_buildings()
	await _wait(0.3)
	var close: Button = main._way_out()
	var m := InputEventMouseMotion.new()
	m.position = get_viewport().get_final_transform() * (close.get_global_transform() * (close.size * 0.5))
	m.global_position = m.position
	if DisplayServer.get_name() == "headless":
		Input.parse_input_event(m)
		Input.flush_buffered_events()
	else:
		get_viewport().warp_mouse(close.get_global_transform() * (close.size * 0.5))
		await _wait(0.4)
	await _wait(0.1)
	await _btn(JOY_BUTTON_A)
	ok("A clicks", not g.hud.has_dialog())
	Engine.time_scale = 4.0
	await g.begin_night()
	Engine.time_scale = 1.0
	await _btn(JOY_BUTTON_X)
	ok("X at night: a flare", g.flare_aim)
	await _btn(JOY_BUTTON_B)
	ok("B: never mind", not g.flare_aim)
	await _btn(JOY_BUTTON_Y)
	ok("Y: faster", g.speed == 2)
	Engine.time_scale = 1.0
	# ashore
	sh._state(12, true)
	await sh._begin()
	g = main.game
	Engine.time_scale = 6.0
	g._boat_trip("reef", false)
	var ex: Expedition = null
	while ex == null:
		for c in g.get_children():
			if c is Expedition and c.live and not c.busy:
				ex = c
		await get_tree().process_frame
	Engine.time_scale = 1.0
	await _wait(1.0)
	var from: Vector3 = ex.girl.position
	var best := 0.0
	for v in [-1.0, 1.0]:
		_stick(JOY_AXIS_LEFT_Y, v)
		await _wait(0.5)
		best = maxf(best, ex.girl.position.distance_to(from))
	_stick(JOY_AXIS_LEFT_Y, 0.0)
	ok("ashore the left stick walks", best > 0.8, "%.1f m" % best)
	await _wait(0.1)
	from = ex.girl.position
	await _wait(0.3)
	ok("and she stands still when it is let go", ex.girl.position.distance_to(from) < 0.02)
	await _btn(JOY_BUTTON_Y)
	ok("Y: the map", g.hud.has_dialog() or main.ui_layer.get_child_count() > 0 or not g.find_children("*", "Journal", true, false).is_empty())
	await _btn(JOY_BUTTON_B)
	await _wait(1.0)
	# left from an island: the home island goes too (this one is always "ok" in the game players have: only a debug Godot counts)
	main.show_title()
	await _wait(1.5)
	ok("nothing is left behind when the game is left from an island", Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, str(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)))

# the first two days lead somebody by the hand, and let go of it
func _first(_sh) -> void:
	G.start_new()
	main.start_game()
	await _wait(2.0)
	var g: Game = main.game
	while g.hud.has_dialog() or g.busy:
		_sh._clear_pages()
		await _wait(0.1)
	await _wait(0.2)
	ok("the arrow stands over a place to build", g.steps.arrow.visible and "arrow" in g.hud.hint.text, g.hud.hint.text)
	var i := Advice._best_pad(g, "road")
	g.select_pad(i)
	await _wait(0.1)
	ok("and then it says to pick one", "Build" in g.hud.hint.text)
	g.order_build(i, "harpoon")
	g.select_pad(-1)
	await _wait(0.1)
	ok("and then another place", g.steps.arrow.visible and "one more" in g.hud.hint.text and Advice._best_pad(g, "road") != i)
	g.order_build(Advice._best_pad(g, "road"), "harpoon")
	g.select_pad(-1)
	Engine.time_scale = 8.0
	while not g.pending.is_empty():
		await _wait(0.1)
	Engine.time_scale = 1.0
	await _wait(0.2)
	ok("and then the lamps", "lamps" in g.hud.hint.text and not g.steps.arrow.visible, g.hud.hint.text)
	Engine.time_scale = 4.0
	await g.begin_night()
	Engine.time_scale = 1.0
	await _wait(0.3)
	ok("at night it says where they come from", "beach" in g.hud.hint.text)
	_sh._state(3, true)
	await _sh._begin()
	ok("on the third day it is over", main.game.steps == null)

func _night(sh) -> void:
	sh._state(12, true)
	await sh._begin()
	var g: Game = main.game
	Engine.time_scale = 4.0
	await g.begin_night()
	Engine.time_scale = 1.0
	ok("nothing to call before the first wave", not g.dir.can_call())
	while g.dir.wave < 0 or not g.dir.spawn_list.is_empty():
		Engine.time_scale = 12.0
		await get_tree().physics_frame
	Engine.time_scale = 1.0
	var had := int(G.state.brass)
	var w := g.dir.wave
	await _wait(0.4)
	ok("the button is there: " + g.hud.next_btn.text, g.hud.next_btn.visible)
	had = int(G.state.brass)
	await _key(KEY_N)
	ok("N brings the next wave", g.dir.wave == w + 1 and int(G.state.brass) >= had + Director.call_pay(12), "%d -> %d" % [had, int(G.state.brass)])
	await _key(KEY_N)
	ok("and only the one", g.dir.wave == w + 1)
	await _wait(0.3)
	ok("the button has gone", not g.hud.next_btn.visible)
	await _key(KEY_SPACE)
	ok("Space: twice as fast", g.speed == 2 and Engine.time_scale == 2.0)
	g._on_night_won()
	ok("by day time goes as it should", Engine.time_scale == 1.0)
	sh._state(13, true)
	var likes := g.likes
	await sh._begin()
	main.game.likes = likes
	await main.game.begin_night()
	ok("the next night begins as fast as the last was left", Engine.time_scale == 2.0 and main.game.hud.speed_btn.text == "Speed x2")
	Engine.time_scale = 1.0
