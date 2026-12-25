extends Node
# Old Wen's shop, through the real game: every offer bought and its effect measured, prices refused when poor,
# no money made by trading back and forth, the night helps used up by morning, save and load.
#   godot --headless --path . -- "--test-trader"
var main
var bad := 0

func ok(what: String, yes: bool, extra := "") -> void:
	if not yes:
		bad += 1
	print("   ok   " if yes else "   FAIL ", what, "  ", extra)

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func begin(day: int, glass: int, brass: int):
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(day, true)
	G.state.glass = glass
	G.state.brass = brass
	await sh._begin()
	return sh

# visits first to last, counted from 0; "offered some day" needs them all
func run(m, first := 0, last := 99) -> void:
	main = m
	var glass_total := 0
	var seen := {}
	for d in Trader.DAYS.slice(first, last + 1):
		var sh = await begin(d, 0, 0)
		var g = main.game
		var tr: Trader = g.trader
		ok("day %d: she is here" % d, tr.here and tr.visible)
		if d == 9:
			G.state.explored = []
			G.state.charts = 0
		var list := tr.offers()
		ok("day %d: six offers, no doubles" % d, list.size() == 6 and list.all(func(k): return list.count(k) == 1), str(list))
		for k in list:
			ok("  too poor for " + k, not tr.buy(k) and int(G.state.brass) == 0 and int(G.state.glass) == 0)
			seen[k] = true
		sh.queue_free()
	print("offered over the chapter: ", seen.keys())
	for k in Trader.GOODS if first == 0 and last >= 99 else []:
		ok("offered some day: " + k, seen.has(k) or k in ["lights", "bunting"] or (k == "rack" and Trader.st().rack))
	# buy the lot
	for d in Trader.DAYS.slice(first, last + 1):
		var sh = await begin(d, 500, 9000)
		var g = main.game
		var tr: Trader = g.trader
		Trader.st().deco = ["flowers"] if d >= 12 else []
		for k in tr.offers():
			var was := G.state.duplicate(true)
			var hits: Array = g.dir.towers.values().map(func(tw): return tw.dmg_now())
			var cost := tr.cost_of(k)
			var flares0: int = g._flares_tonight()
			ok("day %d buys %s" % [d, k], tr.buy(k), str(cost))
			ok("  paid once", int(G.state.glass) == int(was.glass) - int(cost.get("glass", 0)) + (6 if k == "cullet" else 0) and int(G.state.brass) == int(was.brass) - int(cost.get("brass", 0)))
			if k == "cullet":
				ok("  the next crate costs more", int(tr.cost_of(k).brass) == int(cost.brass) + Trader.CRATE_UP)
			else:
				ok("  not twice", not tr.buy(k))
			ok("  still on the counter", k in tr.offers())
			glass_total += int(cost.get("glass", 0))
			match k:
				"tank": ok("  lamp holds more", int(G.state.light_max) == int(was.light_max) + 2 and int(G.state.light) == int(G.state.light_max))
				"fittings": ok("  every defence hits harder", range(hits.size()).all(func(i): return hits[i] <= 0.0 or absf(g.dir.towers.values()[i].dmg_now() / hits[i] - 1.06) < 0.001) and absf(Trader.dmg_k() - 1.06) < 0.001)
				"rack", "shell": ok("  one more flare", g._flares_tonight() == flares0 + 1 and Trader.flares() >= 1)
				"chart": ok("  chart", int(G.state.charts) == int(was.charts) + 1)
				"bait": ok("  casts", int(G.state.casts) == int(was.casts) + 2)
				"flowers", "bunting", "lights": ok("  it stands on the island", tr.pretty.has(k) and is_instance_valid(tr.pretty[k][0]))
				"rumour":
					var id: String = Trader.st().heard[-1]
					ok("  the rumour is true", not G.state.levels.values().any(func(l): return id in l.done), id)
					g.hud.close_dialogs()
					await _wait(0.2)
		# trading back and forth never pays
		var worth := [int(G.state.glass), int(G.state.brass)]
		tr.swap("sell"); tr.swap("buy"); tr.swap("sell"); tr.swap("buy")
		ok("day %d: swapping both ways loses" % d, int(G.state.glass) == worth[0] - 1 and int(G.state.brass) == worth[1] - 40)
		var l0 := int(G.state.light)
		var reload := {}
		for tw in g.dir.towers.values():
			if tw.kind == "bell":
				reload["bell"] = g.dir.rate_k(tw)
			if tw.kind == "harpoon":
				reload["harpoon"] = tw.dmg_now() / tw.stat("dmg")
		ok("day %d: heads" % d, not Trader.on("heads") or absf(reload.harpoon - (1.265 if G.has_pet("spearcrab") else 1.15) * Trader.dmg_k()) < 0.001)
		ok("day %d: ropes" % d, not Trader.on("rope") or absf(reload.bell - 0.8) < 0.001)
		await sh._start_night()
		ok("day %d: she has sailed" % d, not tr.here)
		ok("day %d: oil" % d, int(G.state.light) == l0 + (4 if Trader.on("oil") else 0), "%d -> %d" % [l0, int(G.state.light)])
		ok("day %d: flares" % d, g.dir.flares == g._flares_tonight(), str(g.dir.flares))
		if Trader.on("proof"):
			for l in g.world.lanterns:
				g.dir.snuff_lantern(l)
			ok("day %d: no lantern goes out" % d, g.dir.dark.is_empty())
		if Trader.on("shutters"):
			var l1 := int(G.state.light)
			for i in 4:
				g.dir._on_leaked(g.dir.spawn("crab"))
			ok("day %d: shutters hold for three" % d, int(G.state.light) == l1 - 1, "%d -> %d" % [l1, int(G.state.light)])
		ok("day %d: the night bar says so" % d, Trader.helps() == "" or "Wen" in g.hud.mods_lbl.text)
		# straight to morning
		g.dir.waves = [[], [], [], []]
		g.dir.spawn_list.clear()
		g.dir.wave = 3
		g.dir.clear_enemies()
		var n := 0
		while int(G.state.day) == d and n < 3000:
			await get_tree().process_frame
			n += 1
		ok("day %d: morning uses the helps up" % d, int(G.state.day) == d + 1 and Trader.st().tonight.is_empty() and Trader.st().bought.is_empty())
		ok("day %d: tanks last" % d, int(G.state.light_max) == G.light_full(), str(G.state.light_max))
		ok("day %d: saved" % d, G.load_save(G.latest_save()) and int(Trader.st().tanks) >= 0 and Trader.st().deco is Array)
		sh.queue_free()
	# and with the real mouse, at both window shapes: click the barge, buy, sell, say goodbye
	for size in [Vector2i(1600, 900), Vector2i(1280, 720)]:
		get_window().size = size
		var sh = await begin(9, 30, 600)
		var g = main.game
		var ck = load("res://scripts/test/clicker.gd").new()
		ck.main = main
		add_child(ck)
		await _wait(11.0)
		await ck.click(g.rig.unproject_position(g.trader.position + Vector3(0.6, 1.4, 0.4)))
		await _wait(0.6)
		ok("clicking the barge opens the shop", g.hud.has_dialog())
		var had := int(G.state.glass)
		ok("click Buy", await ck.press("Buy") and int(G.state.glass) < had)
		await _wait(0.3)
		ok("click Sell", await ck.press("Sell 3 sea glass for 60 brass") and "swap_sell" in Trader.st().bought)
		await _wait(0.3)
		await ck.press("Goodbye, Wen")
		await _wait(0.4)
		ok("goodbye closes it", not g.hud.has_dialog())
		ok("the button opens it too", await ck.press("Old Wen") and g.hud.has_dialog())
		await ck.press("Goodbye, Wen")
		sh.queue_free()
	print("glass spent buying everything on every visit: ", glass_total)
	print("TRADER ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
