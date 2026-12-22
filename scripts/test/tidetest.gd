extends Node
# What the tide brings, through the real game: every morning's things are on dry ground (or afloat by the dock),
# clear of pads, inside the open map and reachable; the girl fetches them with real clicks; letters all arrive.
#   godot --headless --path . -- "--test-tide"
var main
var bad := 0

func ok(what: String, yes: bool, extra := "") -> void:
	if not yes:
		bad += 1
	if not yes or extra != "":
		print("   ok   " if yes else "   FAIL ", what, "  ", extra)

# ten days at a time: from = 1, 11, 21 or 31
func run(m, from := 1) -> void:
	main = m
	var got := {}
	var due := func(x: int) -> int: return Flotsam.LETTER_DAYS.filter(func(y): return y < x).size()
	var letters: Array = Flotsam.LETTERS.keys().slice(0, due.call(from))
	for d in range(from, from + 10):
		var sh = load("res://scripts/test/shooter.gd").new()
		sh.main = main
		add_child(sh)
		sh._state(d, true)
		G.state.journal = letters.duplicate()
		if d % 5 == 4:
			G.state.charts = 0
			G.state.explored = []
		await sh._begin()
		var g = main.game
		var fl: Flotsam = g.flotsam
		var w: World = g.world
		ok("day %d brings something" % d, d == 1 or fl.lying.size() >= 2, str(fl.lying.map(func(x): return x.kind)))
		# every open spot, not only today's
		for s in fl.open_spots():
			var y: float = w.ground_y(s.p.x, s.p.y)
			var at := Vector3(s.p.x, y, s.p.y)
			var name := "day %d spot %s" % [d, s.p]
			if s.has("from"):
				ok(name + " floats", y < w.tide_target - 0.15, "ground %.2f tide %.2f" % [y, w.tide_target] if y >= w.tide_target - 0.15 else "")
			else:
				ok(name + " is dry", y > w.tide_target + 0.05, "%.2f" % y if y <= w.tide_target + 0.05 else "")
				var road: Vector3 = g.road_pts[g._nearest_road(at)]
				for i in 9:
					var q := road.lerp(at, i / 8.0)
					var gy: float = maxf(w.ground_y(q.x, q.z), q.y if Vector2(q.x - road.x, q.z - road.z).length() < 1.5 else -9.0)
					ok(name + " way is dry", gy > w.tide_target - 0.05, "at %s %.2f" % [q, gy] if gy <= w.tide_target - 0.05 else "")
			for p in w.pads:
				if Vector2(p.pos.x - s.p.x, p.pos.z - s.p.y).length() < 1.75:
					ok(name + " clear of pads", false, str(p.index))
			ok(name + " not under cloud", not w.clouded(s.p.x, s.p.y))
		# wild creatures keep off the pads, or a click meant for the pad would gather them instead
		for c in g.wild:
			for p in w.pads:
				var gap := Vector2(p.pos.x - c.pos.x, p.pos.z - c.pos.z).length()
				ok("day %d %s off pad %d" % [d, c.kind, p.index], gap > 1.8, "%.1f m" % gap if gap <= 1.8 else "")
			ok("day %d %s on dry ground" % [d, c.kind], c.pos.y > w.tide_target, str(c.pos) if c.pos.y <= w.tide_target else "")
			for x in fl.lying:
				var gap := Vector2(x.node.position.x - c.pos.x, x.node.position.z - c.pos.z).length()
				ok("day %d %s clear of the %s" % [d, c.kind, x.kind], gap > 1.1, "%.1f m" % gap if gap <= 1.1 else "")
		if fl.lying.is_empty():
			continue
		# click them all, near and far, with the real mouse
		Engine.time_scale = 6.0
		var ck = load("res://scripts/test/clicker.gd").new()
		ck.main = main
		add_child(ck)
		var before := G.state.duplicate(true)
		for x in fl.lying.duplicate():
			g.rig.focus(x.node.position, 40.0)
			g.rig.snap()
			await get_tree().process_frame
			await get_tree().process_frame
			got[x.kind] = int(got.get(x.kind, 0)) + 1
			await ck.click(g.rig.unproject_position(x.node.position + Vector3(0, 0.3, 0)))
			ok("day %d click %s" % [d, x.kind], x in fl.errands or not x in fl.lying)
			var guard := 0
			while x in fl.lying and guard < 6000:
				await get_tree().process_frame
				guard += 1
			ok("day %d fetched %s" % [d, x.kind], not x in fl.lying, "" if guard < 6000 else "never got there")
			await get_tree().process_frame
			if x.letter != "":
				ok("letter opens", g.hud.has_dialog())
				letters.append(x.letter)
				await ck.press("Good")
				await get_tree().process_frame
		var pay := 0
		for k in ["brass", "glass", "charts", "casts", "light"]:
			pay += int(G.state[k]) - int(before[k])
		ok("day %d paid" % d, pay > 0 or fl.lying.is_empty())
		Engine.time_scale = 1.0
		ck.queue_free()
		sh.queue_free()
	print("things found over the chapter: ", got, "  letters ", letters.size(), " of ", Flotsam.LETTERS.size())
	ok("every letter came", letters.size() == due.call(from + 10), "%d of %d" % [letters.size(), due.call(from + 10)])
	print("TIDE from day %d " % from, "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
