extends Node
# Playing with nothing but a controller, as on a Steam Deck:   --test-deck
# what its buttons do at home, at night and ashore, that the cross gets to everything that can be clicked, what the writing calls the buttons,
# and what the game does the first time it finds itself on a Deck.
# --test-deck=real: with a controller that is plugged in (tools/windows/pad.sh). The game writes down what it wants pressed, and waits for it.

var main
var bad := 0

func ok(what: String, yes: bool, more := "") -> void:
	if not yes:
		bad += 1
	print("   ", "ok  " if yes else "FAIL", " ", what, "  ", more)

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _send(e: InputEvent) -> void:
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func _stick(axis: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = axis as JoyAxis
	e.axis_value = v
	_send(e)

func _btn(b: int, how_long := 0.06) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b as JoyButton
		e.pressed = down
		_send(e)
		await _wait(how_long)

# until the pointer has gone where it wants to go: a slow computer takes longer over that
func _settled() -> void:
	await _wait(0.1)
	for i in 200:
		if main.pad.todo == "":
			break
		await _wait(0.03)
	await _wait(0.12)

func _over() -> Control:
	return get_viewport().gui_get_hovered_control()

func _says(c: Control) -> String:
	return "-" if c == null else (c.text if c is Button else c.get_class())

func run(m, how := "") -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	if how == "real":
		await _real(sh)
		print("DECK FINISHED, bad=%d" % bad)
		return
	_words()
	await _home(sh)
	await _pages(sh)
	await _night(sh)
	await _ashore(sh)
	await _first_time()
	print("DECK FINISHED, bad=%d" % bad)

# ---------- a real one ----------
func _real(sh) -> void:
	for i in 100:
		if not Input.get_connected_joypads().is_empty():
			break
		await _wait(0.2)
	var all := Input.get_connected_joypads()
	ok("the controller is found", not all.is_empty(), str(all.map(func(d): return "%s %s" % [Input.get_joy_name(d), Input.get_joy_guid(d)])))
	sh._state(12, true)
	await sh._begin()
	var g: Game = main.game
	var was := {"x": 0.0, "view": Vector3.ZERO, "far": 0.0}
	for q in [["start", "the menu button opens the menu", func(): return get_tree().paused and g.hud.has_dialog()],
			["dpad_down", "the D-pad goes down it", func(): return Pad.on and _says(_over()) not in ["Resume", "-"]],
			["b", "B closes it", func(): return not get_tree().paused and not g.hud.has_dialog()],
			["right 1.2", "the left stick moves the pointer", func(): return Pad.spot.x > was.x + 80.0],
			["view_right 1.2", "the right stick the view", func(): return g.rig.target_goal.x > was.view.x + 1.0],
			["rt 1.2", "the right trigger goes closer", func(): return g.rig.dist_target < was.far * 0.97],
			["r3", "R3 goes home", func(): return g.rig.target_goal.distance_to(was.view) < 30.0 and g.rig.dist_target > was.far],
			["x", "X asks the Keeper", func(): return g.hud.has_dialog()],
			["b", "B: thank you", func(): return not g.hud.has_dialog()],
			["rb", "RB goes to a place to build", func(): return main.pad.hold >= 0],
			["a", "A opens its panel", func(): return g.selected >= 0],
			["b", "and B closes it", func(): return g.selected < 0],
			["y", "Y is the page before the night", func(): return g.hud.has_dialog()],
			["b", "not yet", func(): return not g.hud.has_dialog()]]:
		await _settled()
		was = {"x": Pad.spot.x, "view": g.rig.target_goal, "far": g.rig.dist_target}
		if q[0] == "right 1.2":
			main.pad._put(Vector2(300, 400))
			was.x = 300.0
		var f := FileAccess.open(OS.get_environment("PAD_ASKS"), FileAccess.READ_WRITE if FileAccess.file_exists(OS.get_environment("PAD_ASKS")) else FileAccess.WRITE)
		f.seek_end()
		f.store_line(q[0])
		f.close()
		var t0 := Time.get_ticks_msec()
		while not q[2].call() and Time.get_ticks_msec() - t0 < 20000:
			await get_tree().process_frame
		ok(q[1], q[2].call(), "after %d ms" % (Time.get_ticks_msec() - t0))
		await _wait(0.5)
	ok("the writing names a Deck's buttons", Pad.kind == "deck" and Keys.called("wave") == "R1", "%s %s" % [Pad.kind, Keys.called("wave")])
	Pad.rumble(0.7, 0.7, 0.4)
	await _wait(1.0)

# ---------- what the buttons are called ----------
func _words() -> void:
	for q in [["Xbox 360 Controller", "xbox"], ["Steam Virtual Gamepad", "xbox"], ["PS5 Controller", "sony"], ["DualSense Wireless Controller", "sony"], ["Nintendo Switch Pro Controller", "nintendo"], ["", "xbox"]]:
		ok("%s is one of the %s kind" % [q[0] if q[0] != "" else "a controller without a name", q[1]], Pad.kind_of(q[0]) == q[1])
	var was := "Click the dark lantern, then click where it should go. Click to change it. If one goes dark, click it. Click click. Click!"
	Pad.last = false
	ok("with a mouse the writing is as it was", Keys.word(was) == was and Keys.called("flare") == "F" and Keys.say("{flare}, {move}") == "F, W A S D")
	Pad.last = true
	Pad.kind = "xbox"
	ok("with a controller it is A that is pressed", Keys.word(was) == "Press A on the dark lantern, then press A where it should go. Press A to change it. If one goes dark, press A on it. Click click. Click!", Keys.word(was))
	ok("and the keys are its buttons", Keys.called("flare") == "X" and Keys.called("wave") == "RB" and Keys.called("journal") == "View" and Keys.on_board("flare") == "F")
	Pad.kind = "deck"
	ok("which have names of their own on a Deck", Keys.called("wave") == "R1" and Pad.tell("{lt} {menu}") == "L2 Menu")
	Pad.kind = "nintendo"
	ok("and on a Switch controller", Keys.called("use") == "B" and Keys.word("Click a key") == "Press B on a key")
	ok("nothing is left of the mouse in", not Keys.say("Red. Click where it should land.  {flare}: another kind.  Right-click: never mind.").to_lower().contains("click"), Keys.say("Red. Click where it should land.  {flare}: another kind.  Right-click: never mind."))
	for a in Keys.ACTIONS:
		if not a in Keys.GROUPS["Moving about"]:
			ok("there is a button for: " + Keys.ACTIONS[a][0], Pad.DOES.has(a) and Pad.NAMES.values().all(func(n): return n.has(Pad.DOES[a])))
	Pad.last = false
	Pad.kind = "xbox"

# ---------- by day ----------
func _home(sh) -> void:
	sh._state(12, true)
	await sh._begin()
	var g: Game = main.game
	var was: Vector3 = g.rig.target_goal
	_stick(JOY_AXIS_RIGHT_X, 1.0)
	await _wait(0.4)
	_stick(JOY_AXIS_RIGHT_X, 0.0)
	ok("the right stick moves the view", g.rig.target_goal.x > was.x + 1.0)
	ok("and the writing has changed to a controller's", Pad.last and Pad.on)
	var far := g.rig.dist_target
	_stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _wait(0.3)
	_stick(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	ok("RT goes closer", g.rig.dist_target < far * 0.9)
	await _btn(JOY_BUTTON_RIGHT_STICK)
	ok("R3 looks home", absf(g.rig.dist_target - far) < 1.0)
	g.rig.snap()
	await _wait(0.1)
	var there := Pad.spot
	_stick(JOY_AXIS_LEFT_X, -1.0)
	await _wait(0.3)
	_stick(JOY_AXIS_LEFT_X, 0.0)
	await _wait(0.1)
	ok("the left stick moves the pointer", Pad.spot.x < there.x - 60.0 and absf(Pad.spot.y - there.y) < 40.0, "%s %s" % [there, Pad.spot])
	await _btn(JOY_BUTTON_X)
	ok("X asks the Keeper", g.hud.has_dialog())
	await _btn(JOY_BUTTON_B)
	ok("B closes the page", not g.hud.has_dialog())
	await _btn(JOY_BUTTON_B)
	ok("and does nothing when there is none", not g.hud.has_dialog())
	await _btn(JOY_BUTTON_START)
	ok("the menu button is the menu", get_tree().paused)
	await _settled()
	ok("with the pointer on Resume", _says(_over()) == "Resume", _says(_over()))
	await _btn(JOY_BUTTON_A)
	ok("and A goes on", not get_tree().paused and not g.hud.has_dialog())
	# let go near something, and the pointer goes to it
	g.look_home()
	g.rig.snap()
	await _wait(0.2)
	var p: Dictionary = g.world.pads.filter(func(q): return q.tower == null and G.zone_open(int(q.zone)) and get_viewport().get_visible_rect().grow(-200.0).has_point(g.rig.unproject_position(q.pos)))[0]
	var r: Rect2 = Rect2(g.rig.unproject_position(p.pos), Vector2.ZERO)
	main.pad._put(r.position + Vector2(0, -20))
	main.pad._slid = true
	await _wait(0.1)
	await _btn(JOY_BUTTON_A)
	await _settled()
	ok("A on a place to build opens its panel", g.selected == int(p.index) and g.hud.ctx.visible, str(g.selected))
	ok("with the pointer on the defence that was picked last", _over() is Button and _over().get_meta("kind", "") == BuildPanel.last, _says(_over()))
	await _btn(JOY_BUTTON_DPAD_RIGHT)
	var other: String = _over().get_meta("kind", "") if _over() else ""
	ok("right of it is another, and that is picked by going there", other != "" and other != "harpoon" and (not G.tower_unlocked(other) or BuildPanel.last == other), other)
	await _btn(JOY_BUTTON_DPAD_LEFT)
	ok("the panel fits on the screen", get_viewport().get_visible_rect().encloses(g.hud.ctx.get_global_rect()), str(g.hud.ctx.get_global_rect()))
	await _btn(JOY_BUTTON_A)
	await _settled()
	ok("A again builds it", g.pending.has(int(p.index)) and g.selected < 0)
	ok("and the pointer is back at the place", Pad.spot.distance_to(g.rig.unproject_position(p.pos)) < 6.0 and g.hovered == int(p.index), "%s %s" % [Pad.spot, g.rig.unproject_position(p.pos)])
	# from place to place
	var seen: Array = []
	var good := true
	var open: Array = g.world.pads.filter(func(q): return G.zone_open(int(q.zone)))
	for i in open.size():
		await _btn(JOY_BUTTON_RIGHT_SHOULDER, 0.02)
		if not main.pad.hold in seen:
			seen.append(main.pad.hold)
		if i % 5 == 0:
			await _wait(0.6)
			good = good and g.hovered == main.pad.hold
	ok("RB goes to every place to build", seen.size() == open.size(), "%d of %d" % [seen.size(), open.size()])
	ok("the view goes along, and the pointer stays on it", good)
	# the cross gets everywhere: from the big button, step by step
	for q in [[1, "the first morning"], [12, "day 12"], [48, "day 48"], [94, "day 94"], [122, "day 122"]]:
		if int(q[0]) != 12:
			sh._state(int(q[0]), true)
			if int(q[0]) >= 94:
				G.state.harbour = Harbour.YARDS.keys()
			await sh._begin()
			g = main.game
		g.look_home()
		g.rig.snap()
		await _wait(0.1)
		var t0 := Time.get_ticks_usec()
		for i in 10:
			main.pad._look()
		if int(q[0]) == 122:
			print("      looking round takes %d microseconds" % ((Time.get_ticks_usec() - t0) / 10))
		var all: Array = main.pad._seen.duplicate()
		var got := _reach(g.hud.main_btn.get_global_transform() * (g.hud.main_btn.size * 0.5))
		var not_got := all.filter(func(x): return not got.any(func(y): return is_same(x, y)) and not got.any(func(y): return (y[0] as Rect2).has_point((x[0] as Rect2).get_center())))
		ok("the cross gets to everything on %s: %d buttons, %d on the map" % [q[1], all.filter(func(x): return x[1] != null).size(), all.filter(func(x): return x[1] == null).size()], not_got.is_empty(), str(not_got.map(func(x): return "%s %s" % [x[0], _says(x[1])])))
	await _pull(g)
	await _btn(JOY_BUTTON_Y)
	await _settled()
	ok("Y: the page before the night, with the pointer on its lamp", g.hud.has_dialog() and _says(_over()) in ["Light the lamps", "Rest", "Light them"], _says(_over()))
	await _btn(JOY_BUTTON_B)
	await _wait(0.2)
	ok("and B is not yet", not g.hud.has_dialog() and g.dir.phase == "day")

# a finger, or the left button of a mouse, pulls the island along
func _pull(g: Game) -> void:
	g.look_home()
	g.rig.snap()
	g.select_pad(-1)
	var was: Vector3 = g.rig.target_goal
	var p: Dictionary = g.world.pads.filter(func(q): return G.zone_open(int(q.zone)) and get_viewport().get_visible_rect().grow(-250.0).has_point(g.rig.unproject_position(q.pos)))[0]
	var at := g.rig.unproject_position(p.pos)
	var b := InputEventMouseButton.new()
	b.button_index = MOUSE_BUTTON_LEFT
	b.button_mask = MOUSE_BUTTON_MASK_LEFT
	b.pressed = true
	b.position = get_viewport().get_final_transform() * at
	_send(b)
	await _wait(0.05)
	ok("pressing on a place to build opens it", g.selected == int(p.index))
	for i in 6:
		var m := InputEventMouseMotion.new()
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		m.relative = Vector2(20, 0) * get_viewport().get_final_transform().get_scale()
		m.position = get_viewport().get_final_transform() * (at + Vector2(20 * (i + 1), 0))
		_send(m)
		await _wait(0.02)
	ok("pulling from there moves the view instead", g.rig.target_goal.x < was.x - 1.0 and g.selected < 0, "%.1f m" % (g.rig.target_goal.x - was.x))
	g.rig.snap()
	var now := g.rig.unproject_position(p.pos)
	var hand := at + Vector2(100, 0)
	ok("and the place stays under the finger", now.distance_to(hand) < 16.0, "%s %s" % [now, hand])
	b = b.duplicate()
	b.pressed = false
	b.button_mask = 0
	_send(b)
	was = g.rig.target_goal
	var m2 := InputEventMouseMotion.new()
	m2.relative = Vector2(40, 0)
	m2.position = b.position
	_send(m2)
	await _wait(0.05)
	ok("and letting go ends it", g.rig.target_goal.distance_to(was) < 0.01)
	var far := g.rig.dist_target
	for i in 2:
		var f := InputEventScreenTouch.new()
		f.index = i
		f.pressed = true
		f.position = Vector2(500 + 100 * i, 400)
		g.rig._unhandled_input(f)
	for i in 5:
		var d := InputEventScreenDrag.new()
		d.index = 1
		d.position = Vector2(600 + 25 * (i + 1), 400)
		g.rig._unhandled_input(d)
	ok("two fingers moving apart bring it closer", g.rig.dist_target < far * 0.6, "%.0f %.0f" % [far, g.rig.dist_target])
	g.rig.fingers.clear()

# everything that the cross gets to from there, however often it is pressed
func _reach(from: Vector2) -> Array:
	var got: Array = []
	var todo: Array = [from]
	while not todo.is_empty():
		var p: Vector2 = todo.pop_back()
		for w in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			var q: Array = main.pad._next(p, w)
			if not q.is_empty() and not got.any(func(x): return is_same(x, q)):
				got.append(q)
				todo.append((q[0] as Rect2).get_center())
	return got

# ---------- pages ----------
func _pages(sh) -> void:
	sh._state(48, true)
	await sh._begin()
	var g: Game = main.game
	var was_music: float = G.settings.music
	for q in [["the menu", g.open_menu], ["Settings", main.open_settings], ["Keys and controller", main.open_keys], ["How to Play", main.open_howto], ["Pets", g.open_pets], ["Buildings", g.open_buildings], ["the boat", g.open_boat], ["Rook's bench", g.open_bench], ["the stones", g.open_stones], ["Save points", g.open_saves.bind(false)]]:
		q[1].call()
		await _settled()
		main.pad._look()
		var all: Array = main.pad._seen.duplicate()
		ok("%s: the pointer is on a button" % q[0], _over() is Button or _over() is Slider, "%s at %s, meant %s %s" % [_says(_over()), Pad.spot, _says(main.pad.pinned), main.pad.pinned.get_global_rect() if main.pad.pinned else ""])
		var got := _reach(Pad.spot)
		var lost := all.filter(func(x): return not got.any(func(y): return is_same(x, y)) and not (x[0] as Rect2).has_point(Pad.spot))
		ok("and the cross gets to all %d" % all.size(), lost.is_empty(), str(lost.map(func(x): return _says(x[1]))))
		if q[0] == "Settings":
			var bars := all.filter(func(x): return x[1] is Slider)
			main.pad._go_to(bars[0])
			await _btn(JOY_BUTTON_DPAD_LEFT)
			ok("left on a bar turns it down", float(G.settings.music) < was_music - 0.05, str(G.settings.music))
			await _btn(JOY_BUTTON_DPAD_RIGHT)
			G.settings.music = was_music
			var list: Array = all.filter(func(x): return x[1] is OptionButton and x[1].get_item_text(0) == "Gentle")
			main.pad._go_to(list[0])
			var before: String = G.settings.nights
			await _btn(JOY_BUTTON_A)
			ok("A on a list takes the next one in it", G.settings.nights != before and get_viewport().get_embedded_subwindows().is_empty(), str(G.settings.nights))
			await _btn(JOY_BUTTON_DPAD_LEFT)
			ok("and left the one before", G.settings.nights == before)
		await _btn(JOY_BUTTON_B)
		await _wait(0.1)
		ok("B closes it", not g.hud.has_dialog() and main.ui_layer.get_child_count() == 0)
		g.hud.close_dialogs()
		for c in main.ui_layer.get_children():
			c.queue_free()
		get_tree().paused = false
		await _wait(0.05)
	await _btn(JOY_BUTTON_BACK)
	await _wait(0.6)
	var j: Array = g.find_children("*", "Journal", true, false)
	ok("the view button opens the Journal", not j.is_empty())
	if not j.is_empty():
		var page: int = j[0].spread
		await _btn(JOY_BUTTON_RIGHT_SHOULDER)
		await _wait(0.8)
		ok("RB turns the page", j[0].spread != page)
		await _btn(JOY_BUTTON_B)
		await _wait(1.0)
		ok("B closes the book", g.find_children("*", "Journal", true, false).is_empty())
	# the mouse gets it back
	var e := InputEventMouseMotion.new()
	e.relative = Vector2(30, 0)
	e.position = Vector2(400, 300)
	_send(e)
	await _wait(0.05)
	ok("a mouse that moves has the pointer again", not Pad.on)
	var c := InputEventMouseButton.new()
	c.button_index = MOUSE_BUTTON_RIGHT
	c.pressed = true
	_send(c)
	c = c.duplicate()
	c.pressed = false
	_send(c)
	ok("and when it clicks the writing speaks of keys again", not Pad.last and Keys.called("flare") == "F")

# ---------- at night ----------
func _night(sh) -> void:
	sh._state(30, true)
	G.state.lighthouse = 4
	G.state.light = 30
	await sh._begin()
	var g: Game = main.game
	Engine.time_scale = 4.0
	await g.begin_night()
	while g.dir.enemies.size() < 3:
		await _wait(0.05)
	Engine.time_scale = 0.2
	var t0 := Time.get_ticks_msec()
	await _btn(JOY_BUTTON_X)
	await _wait(0.1)
	ok("X at night: a flare", g.flare_aim)
	var first: Enemy = null
	for q in g.dir.enemies:
		if is_instance_valid(q) and not q.dead and get_viewport().get_visible_rect().grow(-40.0).has_point(g.rig.unproject_position(q.position)) and (first == null or q.remaining() < first.remaining()):
			first = q
	ok("and the pointer is on the one that has come furthest", first != null and Pad.spot.distance_to(g.rig.unproject_position(first.position)) < 40.0, "%d ms" % (Time.get_ticks_msec() - t0))
	ok("the line above the buttons says so in a controller's words", not g.hud.hint.text.to_lower().contains("click") and g.hud.hint.text.contains("B: never mind"), g.hud.hint.text)
	await _btn(JOY_BUTTON_B)
	ok("B: never mind", not g.flare_aim)
	await _btn(JOY_BUTTON_X)
	var had: int = g.dir.flares
	await _btn(JOY_BUTTON_A)
	ok("X and A: it is on its way", g.dir.flares == had - 1 and not g.flare_aim)
	ok("the button names X", g.hud.flare_btn.text.contains("(X)"), g.hud.flare_btn.text)
	Engine.time_scale = 1.0
	await _btn(JOY_BUTTON_Y)
	ok("Y: faster", g.speed == 2)
	await _btn(JOY_BUTTON_Y)
	await _btn(JOY_BUTTON_LEFT_SHOULDER)
	ok("LB holds the beam", g.dir.holding)
	await _btn(JOY_BUTTON_LEFT_SHOULDER)
	# a lantern that went out
	g.dir.snuff_lantern(g.world.lanterns.filter(func(l): return int(l.zone) != 0 and l.get("on", true) and G.zone_open(int(l.zone)))[0])
	await _wait(0.3)
	main.pad._look()
	var dark: Array = g.dir.dark
	if not dark.is_empty():
		g.rig.focus(dark[0].pos)
		g.rig.snap()
		main.pad._look()
		var at := g.rig.unproject_position(dark[0].pos + Vector3(0, 0.8, 0))
		ok("the cross stops at a dark lantern", main.pad._seen.any(func(q): return q[1] == null and (q[0] as Rect2).has_point(at)))
		main.pad._go_to([Rect2(at, Vector2.ZERO), null])
		await _btn(JOY_BUTTON_A)
		ok("and A sends the girl", not g.relight_queue.is_empty() or g.relighting)
	# the controller goes, and the game waits
	main.pad._plugged(0, false)
	ok("the controller has gone: the game waits", get_tree().paused and g.hud.has_dialog())
	await _btn(JOY_BUTTON_B)
	Engine.time_scale = 1.0
	g.dir.phase = "day"

# ---------- ashore ----------
func _ashore(sh) -> void:
	sh._state(14, true)
	await sh._begin()
	var g: Game = main.game
	Engine.time_scale = 6.0
	g._boat_trip("garden", false)
	var ex: Expedition = null
	while ex == null:
		for c in g.get_children():
			if c is Expedition and c.live and not c.busy:
				ex = c
		await get_tree().process_frame
	Engine.time_scale = 1.0
	await _wait(0.6)
	await _btn(JOY_BUTTON_DPAD_DOWN)
	ok("the line at the bottom names its buttons", ex.ui.kl.text.contains("X or RT") and not ex.ui.kl.text.to_lower().contains("click"), ex.ui.kl.text)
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
	_stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _wait(0.2)
	var up := Pad.lantern
	_stick(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	await _wait(0.1)
	ok("RT holds up the lantern, for as long as it is held", up and not Pad.lantern)
	for i in 4:
		await _btn(JOY_BUTTON_DPAD_DOWN)
	for i in 4:
		if _says(_over()) == "Sail Home":
			break
		await _btn(JOY_BUTTON_DPAD_RIGHT)
	ok("the cross gets to Sail Home", _says(_over()) == "Sail Home", _says(_over()))
	await _btn(JOY_BUTTON_A)
	await _wait(0.4)
	ok("and A asks whether she should", g.hud.has_dialog())
	await _btn(JOY_BUTTON_B)
	await _wait(0.2)
	ok("B: no, she stays", not g.hud.has_dialog() and not ex.ended)
	await _btn(JOY_BUTTON_Y)
	await _wait(0.3)
	ok("Y: the map", g.hud.has_dialog())
	await _btn(JOY_BUTTON_B)
	await _wait(1.0)
	# left from an island: the home island goes too (this one is always "ok" in the game players have: only a debug Godot counts)
	main.show_title()
	await _wait(1.5)
	await _settled()
	ok("on the title the pointer is on a button", _over() is Button, _says(_over()))
	ok("nothing is left behind when the game is left from an island", Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, str(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)))

# ---------- the first time on a Deck ----------
func _first_time() -> void:
	var kept: Dictionary = G.settings.duplicate(true)
	Pad._deck = 1
	G.settings.erase("deck")
	G.settings.erase("graphics")
	G.settings.erase("graphics_auto")
	G.settings.text = "normal"
	G.settings.fullscreen = false
	main._meet_the_deck()
	ok("the first time on a Deck: the whole screen, large writing", bool(G.settings.fullscreen) and str(G.settings.text) == "larger" and int(G.settings.graphics_auto) == 1)
	G.settings.text = "normal"
	main._meet_the_deck()
	ok("and after that it is as it was left", str(G.settings.text) == "normal")
	ok("its buttons have their names from the start", Pad.kind_of("Microsoft X-Box 360 pad 0") == "deck")
	var c := InputEventMouseButton.new()
	c.button_index = MOUSE_BUTTON_RIGHT
	_send(c)
	ok("also when the trackpad is used", Pad.last)
	# Steam can make a keyboard of it: then the writing names keys, until a button of a controller comes after all
	main.pad.heard = false
	var k := InputEventKey.new()
	k.keycode = KEY_F9
	k.pressed = true
	_send(k)
	ok("unless Steam sends keys: then it names those", not Pad.last and Keys.called("flare") == "F")
	await _btn(JOY_BUTTON_LEFT_STICK)
	ok("and a real button brings its names back", Pad.last and Keys.called("flare") == "X")
	Pad._deck = 0
	G.settings = kept
	G.save_settings()
