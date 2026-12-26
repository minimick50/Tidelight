extends Node
# Dark lanterns and the three kinds of flare:   --test-dares
# Does each do what it says, is it paid for once, is it gone in the morning, and what does the page before the night say about it?

var main
var g: Game
var dir: Director
var bad := 0

func ok(what: String, yes: bool, more := "") -> void:
	if not yes:
		bad += 1
	print("   ", "ok  " if yes else "FAIL", " ", what, "  ", more)

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func run(m) -> void:
	main = m
	var lab = load("res://scripts/test/lab.gd").new()
	lab.main = main
	add_child(lab)
	await lab.start(50)
	g = lab.game
	dir = g.dir
	_offers()
	await _each()
	await _flares()
	await _box()
	_word()
	await _whole()
	print("DARES ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)

func _offers() -> void:
	print("what is offered")
	var seen := {}
	G.state.named = range(1, 121).map(func(d): return str(Nights.named(d).get("name", "")))
	for d in range(1, 141):
		var l := Dares.offers(d)
		if (d < Dares.FROM or G.is_calm(d) or G.is_boss(d)) != l.is_empty():
			ok("day %d" % d, false, str(l))
		elif not l.is_empty():
			if l.size() != 2 or l[0] == l[1] or l != Dares.offers(d) or l.any(func(k): return k in Nights.mods(d)):
				ok("day %d" % d, false, str(l))
			for k in l:
				seen[k] = int(seen.get(k, 0)) + 1
	ok("every one of them comes up", seen.size() == Dares.LIST.size(), str(seen))
	var one := Dares.pays(60, ["quick"])
	var two := Dares.pays(60, ["quick", "thick"])
	ok("two pay more than one and one", int(two.brass) > int(one.brass) + int(Dares.pays(60, ["thick"]).brass), "%s %s" % [one, two])

func _night(with: Array, d := 50) -> void:
	dir.end_night()
	dir.clear_enemies()
	G.state.day = d
	G.state.light = 40
	G.state.light_max = 40
	dir.dares = with
	seed(5)
	dir.start_night(d)

func _each() -> void:
	print("what each does")
	await _night([])
	var tough := dir.tough
	var n: int = dir.waves.reduce(func(a, w): return a + w.size(), 0)
	var e := dir.spawn("crab", "road", 20.0)
	var k := dir.speed_k(e)
	ok("(an ordinary night has flares)", dir.flares > 0, str(dir.flares))
	await _night(["thick"])
	ok("thick", absf(dir.tough / tough - 1.25) < 0.001)
	await _night(["many"])
	var more: int = dir.waves.reduce(func(a, w): return a + w.size(), 0)
	ok("many", more > n * 1.08 and more < n * 1.4, "%d, then %d" % [n, more])
	await _night(["quick"])
	e = dir.spawn("crab", "road", 20.0)
	ok("quick", absf(dir.speed_k(e) / k - 1.17) < 0.01)
	await _night(["noflare"])
	ok("noflare", dir.flares == 0 and not dir.fire_flare(Vector3.ZERO))
	await _night(["candle"])
	ok("candle", int(G.state.light) == 20)
	for q in ["fog", "ironshell", "blackout"]:
		await _night([q])
		ok(q, dir.has_mod(q))
	await _night(["close"])
	dir.wave = 0
	dir.spawn_list = []
	dir.gap_t = 0.01
	await get_tree().physics_frame
	await get_tree().physics_frame
	ok("close", dir.gap_t < 1.0, "%.1f" % dir.gap_t)
	await _night(["friend"])
	dir.wave = dir.waves.size() - 2
	dir._next_wave()
	ok("friend", dir.spawn_list.has("friend") and not Dares.friend(50).is_empty(), str(Dares.friend(50).get("name", "")))
	var who := dir.spawn_named(Dares.friend(50))
	ok("  and it has its name, and its present", who.title == str(Dares.friend(50).name) and who.gift == int(Dares.friend(50).glass))
	dir.stats.erase("named")
	for gone in [who, dir.spawn_named(Nights.named(50))]:
		gone.dead = true
		gone.died.emit(gone)
		gone.queue_free()
	ok("  two of them on one night are both in the report", str(dir.stats.named.name).contains(" and "), str(dir.stats.named))
	await _night(["hands"])
	g.select_pad(4)
	await _wait(0.2)
	ok("hands: no pad has anything for sale", g.hud.ctx_box.find_children("*", "Button", true, false).filter(func(b): return not b.is_queued_for_deletion()).is_empty())
	g.select_pad(-1)

func _flares() -> void:
	print("flares")
	ok("one kind, two, three", Director.flare_kinds(5).size() == 1 and Director.flare_kinds(20).size() == 2 and Director.flare_kinds(50).size() == 3)
	await _night([])
	dir.waves = [[]]
	dir.wave = 0
	dir.spawn_list = ["crab"]
	dir.spawn_t = 1e9
	dir.flares = 9
	var a := dir.spawn("crab", "road", 30.0)
	a.maxhp = 1e6
	a.hp = 1e6
	var at := a.position
	await _wait(0.1)
	var was := a.hp
	a.hurt(100.0, "harpoon")
	var plain := was - a.hp
	dir._flare_land(at, "star")
	was = a.hp
	a.hurt(100.0, "harpoon")
	ok("star shell: twice as hard", absf((was - a.hp) / plain - Director.STARLIT) < 0.01, "%.0f, then %.0f" % [plain, was - a.hp])
	var s := dir.spawn("stalker", "road", 3.0)
	s.position = at
	s.dist = 30.0
	s.sunk = true
	s.shown = 0.0
	await _wait(0.5)
	ok("star shell: it shows what is hiding", s.shown > 0.0)
	dir.flare_zones.clear()
	k_ok("moon flare: a crab all but stops", dir.speed_k(a), at, a, 0.1)
	var b := dir.spawn("moth", "road")
	b.position = at
	k_ok("moon flare: a moth too", dir.speed_k(b), at, b, 0.1)
	await _wait(0.1)
	dir._flare_land(b.position, "moon")
	await _wait(1.2)
	ok("moon flare: and it comes down to look", b.low_down() and b.pup.alt < 1.6, "%.1f" % b.pup.alt)
	dir.flare_zones.clear()
	var boss := dir.spawn("boss", "road", 30.0)
	k_ok("moon flare: a great one only slows", dir.speed_k(boss), boss.position, boss, 0.55)
	dir.flare_zones.clear()
	was = a.hp
	dir._flare_land(a.position, "moon")
	ok("moon flare: hurts nobody", a.hp == was)
	dir._flare_land(a.position, "red")
	ok("red flare: does", a.hp < was)
	# with the keys: F goes round the kinds, and a click fires the one that is showing
	g.busy = false
	dir.phase = "night"
	g.flare_kind = "red"
	for want in ["red", "star", "moon", "red", "star"]:
		g.toggle_flare()
		if g.flare_kind != want or not g.flare_aim or g.aim_ring == null:
			ok("goes round: " + want, false, g.flare_kind)
	ok("the hint says which", g.hud.hint.text.begins_with("Star shell"), g.hud.hint.text)
	var had := dir.flares
	dir.fire_flare(at, g.flare_kind)
	g._flare_off()
	ok("one less in the box", dir.flares == had - 1 and not g.flare_aim and g.aim_ring == null)
	await _wait(2.0)
	ok("it burns where it came down", dir.flare_zones.any(func(z): return z.kind == "star"))

func k_ok(what: String, before: float, at: Vector3, e: Enemy, most: float) -> void:
	dir._flare_land(at, "moon")
	var now := dir.speed_k(e)
	ok(what, now < before * most, "%.2f, then %.2f" % [before, now])
	dir.flare_zones.clear()

func _box() -> void:
	print("the glass box")
	G.state.ally = true
	await _night([])
	var had := dir.flares
	var light := int(G.state.light)
	var calls := dir.ally_left
	var e := dir.spawn("crab", "road", 20.0)
	e.maxhp = 1e6
	e.hp = 1e6
	var k := dir.speed_k(e)
	e.hurt(100.0, "harpoon")
	var plain := 1e6 - e.hp
	dir.box = GlassBox.LIST.keys()
	await _night([])
	ok("one more flare, more Light, one more call", dir.flares == had + 1 and int(G.state.light) == light + 8 and dir.ally_left == calls + 1, "%d %d %d" % [dir.flares, int(G.state.light), dir.ally_left])
	e = dir.spawn("crab", "road", 20.0)
	e.maxhp = 1e6
	e.hp = 1e6
	e.hurt(100.0, "harpoon")
	ok("slower, and hit harder", absf(dir.speed_k(e) / k - GlassBox.SLOW) < 0.01 and absf((1e6 - e.hp) / plain - GlassBox.HOT) < 0.01)
	dir.snuff_lantern(g.world.lanterns[0])
	ok("lanterns stay lit", dir.dark.is_empty())
	await _night(["noflare"])
	ok("no flare out of an empty box", dir.flares == 0)
	dir.box = []
	ok("dearer as it goes on", GlassBox.price("hot", 100) > GlassBox.price("hot", 30) * 1.5, "%d, then %d" % [GlassBox.price("hot", 30), GlassBox.price("hot", 100)])

func _word() -> void:
	print("word gets about")
	G.state.word = 0
	G.heard(2, 0, INF)
	ok("not in the first days", int(G.state.word) == 0 and G.word_k(3) == 1.0)
	var plain := Director.budget(4)
	G.heard(3, 0, 40.0)
	ok("a little at first, and a few more of them", G.word(4) == 3 and absf(G.word_k(4) - 1.15) < 0.001 and absf(Director.budget(4) / plain - 1.18) < 0.001, G.word_says(4))
	for i in 6:
		G.heard(9, 0, 40.0)
	ok("further by day 10", int(G.state.word) == 12 and G.word_most(10) == 12 and G.word_most(4) == 4 and G.word_most(20) == 12 and G.word_most(36) == G.WORD_MOST, str(G.state.word))
	ok("on the first great night no more of them, but it is ready for us", absf(G.word_k(20) - 1.84) < 0.001 and G.word_many(20) == 1.0 and G.word_many(21) == 1.0 and G.word_many(19) > 1.5)
	G.heard(9, 0, 1.0)
	ok("no further once they get to the door", int(G.state.word) == 12)
	G.state.word = 2
	G.heard(9, 0, 1.0)
	G.heard(9, 0, 5.0)
	ok("and only a little when they come close", int(G.state.word) == 3)
	G.heard(9, int(G.light_full() * 0.4), 0.0)
	ok("back again when it hurts, for a beginner too", int(G.state.word) == 1)
	G.state.word = 0
	G.heard(70, 0, 0.0)
	G.heard(80, 0, 0.0)
	ok("three steps up, and none for one of the great ones", int(G.state.word) == 3, str(G.state.word))
	for i in 20:
		G.heard(70, 0, 0.0)
	ok("up, and no further than it should", int(G.state.word) == G.WORD_MOST and absf(G.word_k(71) - 2.0) < 0.001 and absf(G.word_k(80) - 1.75) < 0.001, "%d %.2f" % [int(G.state.word), G.word_k(71)])
	G.heard(71, int(G.light_full() * 0.4), 0.0)
	ok("and down when it hurts", int(G.state.word) == G.WORD_MOST - 2)
	G.note_loss(71)
	ok("and further when a night is lost", int(G.state.word) == G.WORD_MOST - 2 - G.WORD_LOST)
	var kept := int(G.state.word)
	var hard := G.word_k(88)
	G.note_loss(88)
	ok("one of the great ones that has won is let off, and only he", G.word_k(88) < hard - 0.15 and int(G.state.word) == kept and G.word(89) == kept, "%.2f, then %.2f" % [hard, G.word_k(88)])
	ok("nothing done to him, nothing off", G.wound(88) == 1.0)
	G.note_loss(88, 0.5)
	ok("what was done to him counts", absf(G.wound(88) - 0.625) < 0.001, "%.3f" % G.wound(88))
	G.note_loss(88, 0.5)
	ok("and adds up", absf(G.wound(88) - 0.390625) < 0.001, "%.3f" % G.wound(88))
	G.state.great = 0
	G.heard(88, 0, 0.0)
	ok("he won three times: the next of them is weaker", int(G.state.great) == -6 and G.great_k(92) < G.word_k(92))
	G.state.erase("tries")
	G.state.great = 0
	G.heard(92, 0, 0.0)
	G.heard(96, int(G.light_full() * 0.2), 0.0)
	ok("two that did next to nothing: the next is tougher", int(G.state.great) == 4 and G.great_k(100) > G.word_k(100))
	G.state.great = 0
	G.settings.nights = "gentle"
	ok("never on Gentle", G.word_k(71) == 1.0)
	G.settings.nights = "normal"
	G.heard(130, 0, 0.0)
	ok("nor any more in the Long Watch", int(G.state.word) == G.WORD_MOST - 2 - G.WORD_LOST)
	G.state.word = 0
	G.state.erase("tries")

# from the page before the night to the morning after
func _whole() -> void:
	print("a whole night")
	dir.end_night()
	dir.clear_enemies()
	dir.dares = []
	dir.night_won.connect(g._on_night_won)
	dir.phase = "day"
	G.state.day = 50
	G.state.light = 40
	g.busy = false
	var d := 52
	while Dares.offers(d).is_empty():
		d += 1
	G.state.day = d
	g._briefing()
	await _wait(0.3)
	var cards: Array = g.hud.dialog_layer.find_children("*", "Button", true, false).filter(func(b): return b.has_meta("dare"))
	ok("two on the page", cards.size() == 2, str(Dares.offers(d)))
	cards[0].pressed.emit()
	cards[1].pressed.emit()
	cards[1].pressed.emit()
	ok("one is chosen, the other taken back", g.hung == [Dares.offers(d)[0]], str(g.hung))
	G.state.glass = 100
	G.state.word = 5
	var glass_btn: Array = g.hud.dialog_layer.find_children("*", "Button", true, false).filter(func(b): return b.text.begins_with("Glass box"))
	glass_btn[0].pressed.emit()
	await _wait(0.2)
	var takes: Array = g.hud.dialog_layer.get_child(-1).find_children("*", "Button", true, false).filter(func(b): return b.text == "Take it" and not b.disabled)
	takes[0].pressed.emit()
	takes[1].pressed.emit()
	takes[1].pressed.emit()
	ok("one thing out of the box, another put back", g.taken.size() == 1 and "1 taken" in glass_btn[0].text, glass_btn[0].text)
	g.hud.close_dialogs()
	await _wait(0.2)
	Engine.time_scale = 6.0
	await g.begin_night()
	ok("it hangs by the door", g.world.has_node("dark_0") and not g.world.has_node("dark_1") and dir.dared(Dares.offers(d)[0]))
	ok("paid for when the lamps are lit", int(G.state.glass) == 100 - GlassBox.sum(dir.box, d) and dir.box.size() == 1 and g.taken.is_empty(), str(int(G.state.glass)))
	var pay := Dares.pays(d, g.hung)
	var glass := int(G.state.glass)
	dir.waves = [[]]
	dir.wave = 0
	dir.spawn_list = []
	dir.clear_enemies()
	var t0 := Time.get_ticks_msec()
	while not g.hud.has_dialog() and Time.get_ticks_msec() - t0 < 20000:
		await get_tree().process_frame
	Engine.time_scale = 1.0
	ok("paid for in the morning", int(G.state.glass) >= glass + int(pay.glass) and int(G.state.dares) == 1, "%d and %d more" % [glass, int(G.state.glass) - glass])
	ok("and the lantern is gone", g.hung.is_empty() and dir.dares.is_empty() and not g.world.has_node("dark_0"))
	g.hud.close_dialogs()
