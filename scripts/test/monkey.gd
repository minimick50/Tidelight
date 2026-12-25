extends Node
# A clumsy player: clicks buttons and the map and presses keys at random with real input, and reports when the game
# gets stuck. Script errors show in the log.
#   godot --headless --path . -- "--test-monkey=<seed>,<first day>,<seconds>[,pad]"      pad: with nothing but a controller
var main
var rng := RandomNumberGenerator.new()
var trail: Array = []
var stuck := 0.0
var presses := 0

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _buttons(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Button and c.is_visible_in_tree() and not c.disabled:
			out.append(c)
		_buttons(c, out)

func click(at: Vector2, which := MOUSE_BUTTON_LEFT) -> void:
	var m := InputEventMouseMotion.new()
	m.position = at
	m.global_position = at
	get_viewport().push_input(m, true)
	for down in [true, false]:
		var b := InputEventMouseButton.new()
		b.button_index = which
		b.pressed = down
		b.position = at
		b.global_position = at
		get_viewport().push_input(b, true)
		await get_tree().process_frame

func key(k: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.pressed = down
		get_viewport().push_input(e, true)
		await get_tree().process_frame

# one thing with a controller: along the cross and A, a stick, or any other button
func joy(b: JoyButton) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b
		e.pressed = down
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await get_tree().process_frame

func stick(x: JoyAxis, y: JoyAxis, v: Vector2) -> void:
	for q in [[x, v.x], [y, v.y]]:
		var e := InputEventJoypadMotion.new()
		e.axis = q[0]
		e.axis_value = q[1]
		Input.parse_input_event(e)
	Input.flush_buffered_events()

var under := ""                 # what the pointer was on when A was pressed
func with_a_controller(l: Array) -> void:
	var r := rng.randf()
	if r < 0.60:
		var want := ["Light the lamps", "Light them", "Rest", "A new day", "Understood", "Good", "Go ashore", "Explore (1 chart)", "Build", "Light the Lamps", "Rest until Morning", "Boat Trip", "Sail Home", "Sail home", "Resume", "Continue"]
		var there: Array = l.filter(func(q): return q.text in want)
		if rng.randf() < 0.4 and not there.is_empty():
			var b: Button = there[rng.randi() % there.size()]
			await main.pad._go_to([Rect2(), b])
		else:
			for i in rng.randi_range(1, 5):
				var way: JoyButton = [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT][rng.randi() % 4]
				await joy(way)
				await get_tree().process_frame
		await get_tree().process_frame
		var c := get_viewport().gui_get_hovered_control()
		under = c.text if c is Button else ("" if c == null else str(c.name))
		if under in ["Quit", "Quit game", "Quit Game", "Exit"] or (under in ["Quit to title", "New Game", "Save points", "Save Points", "Load"] and rng.randf() < 0.85):
			return
		note("A on [%s]" % under)
		seen_pad[under] = int(seen_pad.get(under, 0)) + 1
		presses += 1
		await joy(JOY_BUTTON_A)
	elif r < 0.75:
		note("left stick")
		stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, Vector2.from_angle(rng.randf() * TAU))
		await _wait(rng.randf_range(0.1, 0.9))
		stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, Vector2.ZERO)
	elif r < 0.82:
		stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y, Vector2.from_angle(rng.randf() * TAU))
		await _wait(rng.randf_range(0.1, 0.5))
		stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y, Vector2.ZERO)
	else:
		var b: JoyButton = [JOY_BUTTON_B, JOY_BUTTON_B, JOY_BUTTON_X, JOY_BUTTON_Y, JOY_BUTTON_START, JOY_BUTTON_BACK, JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_LEFT_STICK][rng.randi() % 9]
		note("button %d" % b)
		await joy(b)
var seen_pad := {}

func note(t: String) -> void:
	trail.append(t)
	if trail.size() > 14:
		trail.pop_front()

func state() -> String:
	var g = main.game
	if g == null or not is_instance_valid(g):
		return "title"
	return "day %d %s busy %s dialog %s paused %s exploring %s pending %s light %d" % [G.state.day, g.dir.phase, g.busy, g.hud.has_dialog(), get_tree().paused, g.hud.exploring, g.pending, G.state.light]

func run(m, arg: String) -> void:
	main = m
	var a := arg.split(",")
	rng.seed = int(a[0])
	seed(int(a[0]))
	get_window().size = Vector2i(1600, 900)
	G.start_new()
	G.state.day = int(a[1])
	G.state.brass = 700
	G.state.glass = 12
	G.state.charts = 3
	for z in G.ZONE_REVEAL_DAY:
		if int(G.ZONE_REVEAL_DAY[z]) < int(a[1]):
			G.state.zones.append(z)
	G.save_point("dawn")
	await main.start_game()
	var t_end := Time.get_ticks_msec() + int(a[2]) * 1000
	var seen := {}
	var last_state := ""
	var last_change := Time.get_ticks_msec()
	while Time.get_ticks_msec() < t_end:
		for c in main.ui_layer.get_children():
			if c is Cutscene and not c.finished and rng.randf() < 0.3:
				await key(KEY_SPACE)
		var l: Array = []
		_buttons(main, l)
		var r := rng.randf()
		if a.size() > 3:
			await with_a_controller(l)
		elif r < 0.55 and not l.is_empty():
			var b: Button = l[rng.randi() % l.size()]
			if rng.randf() < 0.15:
				var pics: Array = l.filter(func(q): return q.has_meta("kind"))
				if not pics.is_empty():
					b = pics[rng.randi() % pics.size()]
			if rng.randf() < 0.45:
				for want in ["Light the lamps", "Light them", "Rest", "A new day", "Understood", "Good", "Go ashore", "Explore (1 chart)", "Visit", "Try again from this morning", "Resume", "Build", "Light the Lamps", "Rest until Morning", "Face the Deep", "Face the Queen", "Bring It Down", "Keep the light", "Take this one", "Build this one", "Wake", "Continue"] if rng.randf() < 0.6 else ["Go ashore", "Explore (1 chart)", "Visit", "Boat Trip", "Good", "Sail Home", "Sail home"]:
					var hit: Array = l.filter(func(q): return q.text == want)
					if not hit.is_empty():
						b = hit[rng.randi() % hit.size()]
						break
			# further down a page that scrolls: anybody would scroll to it first
			var up := b.get_parent()
			while up and not up is ScrollContainer:
				up = up.get_parent()
			if up:
				(up as ScrollContainer).ensure_control_visible(b)
				await get_tree().process_frame
				await get_tree().process_frame
				if not is_instance_valid(b):
					continue
			var at: Vector2 = b.get_global_transform() * (b.size * 0.5)
			if b.text in ["Quit", "Quit game", "Quit Game", "Exit"] or (b.text in ["Quit to title", "Full restart", "Full Restart", "Restart", "New Game", "Save points", "Save Points", "Load"] and rng.randf() < 0.85) or b is OptionButton or b is CheckButton:
				continue
			if not get_viewport().get_visible_rect().has_point(at):
				print("OFF SCREEN: '", b.text, "' ", at, " | ", state())
			note("[%s]" % b.text)
			seen[b.text] = int(seen.get(b.text, 0)) + 1
			presses += 1
			var fired := [false]
			var top := false
			var g0 = main.game
			if g0 and is_instance_valid(g0) and g0.hud and g0.hud.has_dialog() and main.ui_layer.get_child_count() == 0:
				top = g0.hud.dialog_layer.get_child(-1).is_ancestor_of(b)
			b.pressed.connect(func(): fired[0] = true, CONNECT_ONE_SHOT)
			await click(at)
			# (the Journal's page corners have no words: a click there while a page turns is answered by the book itself)
			if top and not fired[0] and main.fade.color.a < 0.05 and is_instance_valid(b) and b.text != "":
				print("DEAD BUTTON: '", b.text if is_instance_valid(b) else "?", "' | ", state(), " after ", " > ".join(trail))
		elif r < 0.72 and main.game != null:
			var at := Vector2(rng.randf_range(300, 1400), rng.randf_range(90, 790))
			note("map")
			await click(at, MOUSE_BUTTON_RIGHT if rng.randf() < 0.08 else MOUSE_BUTTON_LEFT)
		else:
			var ks := [KEY_ESCAPE, KEY_SPACE, KEY_F, KEY_J, KEY_E, KEY_E, KEY_Q, KEY_W, KEY_H, KEY_N, KEY_B, KEY_C, KEY_M]
			var k: Key = ks[rng.randi() % ks.size()]
			note(OS.get_keycode_string(k))
			await key(k)
		if main.game and is_instance_valid(main.game) and main.game.dir and main.game.dir.phase == "night":
			Engine.time_scale = 6.0
		else:
			Engine.time_scale = 1.5
		await _wait(rng.randf_range(0.02, 0.3))
		var st := state()
		var g = main.game
		if st != last_state:
			last_state = st
			last_change = Time.get_ticks_msec()
		elif g and is_instance_valid(g) and get_tree().paused and not g.hud.has_dialog() and main.ui_layer.get_child_count() == 0 and Time.get_ticks_msec() - last_change > 1500:
			print("STUCK PAUSED: ", st, " after ", " > ".join(trail))
			last_change = Time.get_ticks_msec() + 60000
		elif g and is_instance_valid(g) and Time.get_ticks_msec() - last_change > 15000:
			if (g.busy or get_tree().paused) and not g.hud.has_dialog() and main.ui_layer.get_child_count() == 0 and not g.hud.exploring:
				print("STUCK: ", st, " after ", " > ".join(trail))
				last_change = Time.get_ticks_msec()
	seen.merge(seen_pad)
	print("pressed: ", seen)
	print("END seed ", a[0], ": ", state(), " | presses ", presses, " | different buttons ", seen.size(), " | nights lost/won ", G.state.stats.get("lost", 0), "/", G.state.get("nights_won", 0))
