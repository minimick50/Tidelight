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
	for d in [1, 2, 4, 7, 13, 20, 24, 33, 40, 46, 56, 63, 70, 82, 90, 101, 112, 120, 130]:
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
	if only == "":
		await _pages(sh)
		await _night(sh)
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
	ok("the writing is bigger", get_viewport().get_visible_rect().size.x < was.size.x * 0.8, str(get_viewport().get_visible_rect().size))
	G.settings.text = "normal"
	main.apply_size()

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
