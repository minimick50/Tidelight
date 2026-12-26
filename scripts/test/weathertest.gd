extends Node
# The weather of the day, through the real game: every day has some, a storm is on its way all day, it stops at dusk or goes on, it is the same on the
# islands but not in their rooms or under water, and home is as it was left when the boat comes back.
#   godot --headless --path . -- --test-weather
var main
var sh
var bad := 0

func ok(what: String, yes: bool, extra := "") -> void:
	if not yes:
		bad += 1
		print("   FAIL ", what, "  ", extra)

func _is(k: String) -> float:
	return float(Weather.told[k])

func _near(a: float, b: float) -> bool:
	return absf(a - b) < 0.02

func run(m) -> void:
	main = m
	var n := {}
	var row := 0
	var most := 0
	for d in range(1, 141):
		var k := Weather.of(d)
		n[k] = int(n.get(k, 0)) + 1
		ok("day %d has a weather there is" % d, Weather.KINDS.has(k) and k != "", k)
		if d < 3 or Game.home_snow(d) > 0.0:
			ok("day %d is left alone" % d, k == "fair", k)
		elif Nights.has(d, "storm"):
			ok("day %d: a storm is coming" % d, k == "rain", k)
		row = row + 1 if k == "rain" else 0
		most = maxi(most, row)
	print("   of 140 days: ", n)
	ok("most days are fair", int(n.fair) > 70, str(n))
	ok("there is some of everything", n.size() == 4 and n.values().min() >= 8, str(n))
	ok("it does not rain for ever", most <= 3, str(most))
	sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	for q in [["fair", 0.0, 0.0], ["grey", 0.0, 0.0], ["mist", 0.25, 0.0], ["rain", 1.0, 1.0]]:
		Weather.force = str(q[0])
		await sh._home(26, true)
		var g: Game = main.game
		ok("%s at home: wet" % q[0], _near(_is("g_wet"), q[1]) and _near(_is("g_rain"), q[2]), "%.2f %.2f" % [_is("g_wet"), _is("g_rain")])
		ok("%s at home: the sky" % q[0], _near(World.grey, Weather.much("grey", q[0])), str(World.grey))
		ok("%s at home: drops" % q[0], g.dir.sky.weather.rain.emitting == (q[2] > 0.0))
		ok("%s at home: mist" % q[0], _near(g.world.fog, Weather.much("mist", q[0])), str(g.world.fog))
		ok("%s: casts" % q[0], G.casts_per_day() == 3 + Catch.casts() + (Weather.CAST if q[0] == "rain" else 0) + (1 if G.has_pet("heron") else 0) + (2 if G.moored("tackleshop") else 0), str(G.casts_per_day()))
		ok("%s: the board says so" % q[0], not Weather.SAYS.has(q[0]) or str(Weather.SAYS[q[0]]) in g.hud.tide_panel.tooltip_text.replace("\n", " "), g.hud.tide_panel.tooltip_text)
	# dusk after a wet day: no storm tonight, so it stops, and the stones are wet for a while yet
	Weather.force = "rain"
	await sh._home(26, true)
	main.game.begin_night()
	await sh._run_for(9.0)
	var w: Weather = main.game.dir.sky.weather
	ok("the rain stops at dusk", _near(_is("g_rain"), 0.0) and not w.rain.emitting)
	ok("the stones are still wet", _is("g_wet") > 0.7, "%.2f" % _is("g_wet"))
	ok("the sky opens", _near(World.grey, 0.0), str(World.grey))
	# and with a storm it does not
	await sh._home(23, true)
	main.game.begin_night()
	await sh._run_for(9.0)
	ok("the storm goes on", _near(_is("g_rain"), 1.0) and main.game.dir.sky.rain.emitting)
	# a trip on a wet day, a room, home again
	await sh._isle("reef", 20)
	var ex = sh._ex()
	ok("rain on the island", ex.weather != null and _near(_is("g_rain"), 1.0) and ex.weather.rain.emitting)
	ex.in_room = true
	ex.weather.inside(true)
	ok("dry indoors", _near(_is("g_wet"), 0.0) and not ex.weather.rain.visible)
	ex.in_room = false
	ex.weather.inside(false)
	ok("wet outside", _near(_is("g_wet"), 1.0) and ex.weather.rain.visible)
	await _home_again(ex)
	ok("rain at home when the boat is back", _near(_is("g_rain"), 1.0) and _near(_is("g_wet"), 1.0) and _near(World.grey, 1.0), "%.2f %.2f %.2f" % [_is("g_rain"), _is("g_wet"), World.grey])
	# snow lies at home before a trip and after it, and on the island there is what belongs there
	Weather.force = ""
	await sh._isle("reef", 82)
	await _home_again(sh._ex())
	ok("the snow at home is still there", _near(_is("g_snow"), Game.home_snow(82)), "%.2f" % _is("g_snow"))
	# nothing falls under water, or where it snows
	Weather.force = "rain"
	for lid in ["town", "winter"]:
		await sh._isle(lid, 100)
		ok("no rain at " + lid, sh._ex().weather == null and _near(_is("g_rain"), 0.0) and _near(World.grey, 0.0))
	Weather.force = ""
	print("WEATHER ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)

func _home_again(ex) -> void:
	ex.end_trip()
	var i := 0
	while sh._ex() != null and i < 4000:
		main.game.hud.close_dialogs()
		await get_tree().process_frame
		i += 1
	await sh._run_for(1.0)
