extends Node
# The morning something new opens, played from the night before, with everything that is new used at once.
#   godot --headless --path . -- "--test-daybreak"          all of it, or a part: =1 chapters 1 and 2, =3, =4, =rows the panels of every day
var main
var bad := 0

func ok(what: String, yes: bool) -> void:
	if not yes:
		bad += 1
	print("   ok   " if yes else "   FAIL ", what)

# is the fourth lighthouse on the Buildings page?
func game_buildings(g) -> Array:
	g.open_buildings()
	var l: Array = g.hud.dialog_layer.find_children("*", "Label", true, false).filter(func(x): return "Keepers' Lamp" in x.text)
	g.hud.close_dialogs()
	return l

func run(m, part := "") -> void:
	main = m
	get_window().size = Vector2i(1600, 900)
	var ck = load("res://scripts/test/clicker.gd").new()
	ck.main = main
	add_child(ck)
	var parts := {"1": [2, 4, 9, 21, 22], "3": [41, 44, 45, 47], "4": [60, 61, 62, 65, 67, 70, 74]}
	var days: Array = parts["1"] + parts["3"] + parts["4"] if part == "" else parts.get(part, [2])
	for d in days:
		G.delete_all_saves()
		var sh = load("res://scripts/test/shooter.gd").new()
		sh.main = main
		add_child(sh)
		sh._state(d, true)
		for k in ["golden", "swell", "engineer", "skerries", "west", "dock", "flats", "prism", "station", "diver", "north", "lh4", "deepway", "wave", "sing"]:
			G.state.unlock_seen.erase(k)
		await sh._begin()
		var g = main.game
		g.dir.phase = "won"
		g._on_night_won()
		var n := 0
		while n < 6000 and (int(G.state.day) == d or g.busy or g.hud.has_dialog()):
			get_parent()._press_dialogs(g)
			await get_tree().process_frame
			n += 1
		ok("day %d begins" % (d + 1), int(G.state.day) == d + 1 and not g.busy)
		for z in G.ZONE_REVEAL_DAY:
			if int(G.ZONE_REVEAL_DAY[z]) == d + 1:
				ok("  %s is open" % g.zone_name(z), G.zone_open(z) and g.world.pads.any(func(p): return int(p.zone) == z and p.node.visible) or z == 4)
		if d + 1 >= 61:
			ok("  Pell is on the dock", g.diver != null and g.diver.visible)
		if d + 1 == 62:
			ok("  the north road is open", g.world.lane_open("north", true) and g.world.lane_open("north", false))
		if d + 1 == 66:
			ok("  the lamp room can go higher", int(G.state.lighthouse) == 4 or not game_buildings(g).is_empty())
		if d + 1 >= 42:
			ok("  Rook is at her bench", g.engineer.visible and g.bench != null and g.engineer.position.distance_to(g.bench.position) < 2.5)
			G.state.brass = 5000
			G.state.glass = 60
			var built := {"built": G.state.built.size(), "woken": G.state.woken.size()}
			for q in [["Rook's Bench", "Build this one", "built"], ["Stones", "Wake", "woken"]]:
				var l: Array = []
				ck._buttons(g.hud.actions, l)
				var b: Array = l.filter(func(x): return x.text.begins_with(q[0]))
				ok("  a button for %s" % q[0], b.size() == 1)
				if b.size() == 1:
					await ck.press(b[0].text)
					await get_tree().create_timer(0.5, true, false, true).timeout
					await ck.press(q[1])
					await get_tree().create_timer(0.5, true, false, true).timeout
					ok("  %s works" % q[1], G.state[q[2]].size() == int(built[q[2]]) + 1)
					g.hud.close_dialogs()
					await get_tree().create_timer(0.2, true, false, true).timeout
		sh.queue_free()
	# the panels on the left never lie over the buttons at the bottom, whatever the day and whatever was there the day before
	var g2 = main.game
	var over: Array = []
	for d in range(1, G.LAST_DAY + 1) if part in ["", "rows"] else []:
		G.state.day = d
		Trader.st().tonight = ["oil", "shutters", "polish", "muffle", "grease"] if d > 60 else ["oil", "shutters", "polish"] if d > 40 else (["oil", "shutters"] if d > 5 else [])
		G.state.request = {}
		g2.requests.new_day()
		g2.hud.refresh_tide()
		g2.hud.refresh_preview()
		g2._update_actions()
		await get_tree().create_timer(0.7, true, false, true).timeout
		var row: Rect2 = g2.hud.actions.get_global_rect()
		for p in [g2.hud.tide_panel, g2.hud.preview, g2.requests.card]:
			if p.visible and p.get_global_rect().intersects(row):
				over.append("day %d %s" % [d, p.get_global_rect()])
	ok("nothing lies over the buttons on any day", over.is_empty())
	for o in over:
		print("        ", o)
	print("DAYBREAK ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
