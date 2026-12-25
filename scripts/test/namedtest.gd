extends Node
# The creatures with names: each comes once, last in the last wave, has its bar, drops its glass, and is in the morning report.
#   godot --headless --path . -- "--test-named"
var main
var bad := 0
func ok(what: String, yes: bool, extra := "") -> void:
	if not yes:
		bad += 1
	print("   ok   " if yes else "   FAIL ", what, "  ", extra)

# only the named creatures from one day to another
func run(m, from := 1, to := 99) -> void:
	main = m
	for d in Nights.NAMED:
		if d < from or d > to:
			continue
		var sh = load("res://scripts/test/shooter.gd").new()
		sh.main = main
		add_child(sh)
		sh._state(d, true)
		await sh._begin()
		var g = main.game
		await sh._start_night()
		var dir: Director = g.dir
		Engine.time_scale = 12.0
		var came: Array = []
		dir.named_came.connect(func(e): came.append([e, dir.wave, dir.spawn_list.size()]))
		var n := 0
		var glass := int(G.state.glass)
		var bar := false
		while dir.phase == "night" and n < 40000:
			for e in dir.enemies.duplicate():
				if is_instance_valid(e) and not e.dead and e.title == "" and e.remaining() < 12.0:
					e.hurt(1e9, "tide")
				elif is_instance_valid(e) and e.title != "":
					bar = bar or (g.hud.boss_box.visible and g.hud.boss_lbl.text == e.title)
					if e.remaining() < 18.0 or (e.kind == "squid" and bar):
						e.hide_t = 0.0
						e.hurt(1e9, "tide")
			await get_tree().process_frame
			n += 1
		Engine.time_scale = 1.0
		ok("night %d: %s came once, last of all" % [d, Nights.NAMED[d].name], came.size() == 1 and came[0][1] == dir.waves.size() - 1 and came[0][2] == 0)
		ok("  its bar showed", bar)
		# (a Salvage Crane with sharp eyes finds a piece of its own now and then)
		var own := int(dir.stats.get("dredged", 0))
		ok("  it dropped its glass", int(G.state.glass) == glass + int(Nights.NAMED[d].glass) + own, "%d -> %d, %d of them the crane's" % [glass, int(G.state.glass), own])
		ok("  won, and it is in the report", dir.phase == "won" and dir.stats.has("named"))
		n = 0
		while not g.hud.has_dialog() and n < 3000:
			await get_tree().process_frame
			n += 1
		var words := ""
		for l in g.hud.dialog_layer.find_children("*", "Label", true, false):
			words += l.text + "|"
		ok("  the morning page says so", Nights.NAMED[d].name in words)
		sh.queue_free()
	print("NAMED ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
