extends Node
# The Keeper's requests: every one on the list must come up some day in some state of the island, and be written without a gap in it.
# The two that are finished by things the other tests do not do (a new kind of fish, a call on somebody) are also carried out.
#   godot --headless --path . -- "--test-asks"
var main
var bad := 0
func ok(yes: bool, what: String) -> void:
	if not yes:
		bad += 1
	print("   ", "ok   " if yes else "FAIL ", what)

func run(m) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	var offered := {}
	var chosen := {}
	var odd := {}
	for part in [[2, 40], [41, 80], [81, 120], [121, 160]]:
		sh._state(part[0], true)
		await sh._begin()
		var r: Requests = main.game.requests
		var rng := RandomNumberGenerator.new()
		rng.seed = 5
		var full: Array = G.state.towers.duplicate()
		for d in range(part[0], part[1] + 1):
			G.state.day = d
			# as somebody might be who plays it slowly, and somebody who has done everything
			for way in 4:
				G.state.brass = [60, 400, 1500, 9000][way]
				G.state.glass = [0, 4, 30, 200][way]
				G.state.casts = 3
				G.state.explored = Levels.known().filter(func(l): return int(Levels.DEFS[l].from_day) <= d - [0, 1, 4, 0][way])
				G.state.pets = [] if way < 2 else G.PETS.keys().slice(0, way * 4)
				G.state.catch = {} if way != 3 else {"sprat": [2, 9]}
				G.state.folk = {} if way != 2 else {"harald": {"met": 90, "done": 1, "n": 0}}
				# and one who has built hardly anything, but has all four of the harbour's buildings
				G.state.towers = full.duplicate() if way < 3 else []
				for pd in main.game.world.pads:
					pd["was"] = pd.get("was", pd.tower)
					pd.tower = pd.was if way < 3 else null
				G.state.harbour = [] if way < 3 else Harbour.YARDS.keys()
				G.state.lighthouse = 4 - way
				G.state.pool = way != 1
				G.state.zones = G.ZONE_REVEAL_DAY.keys().filter(func(z): return int(G.ZONE_REVEAL_DAY[z]) <= d)
				for id in Requests.LIST:
					var o := r._offer(id, d, rng)
					if o.is_empty():
						continue
					offered[id] = int(offered.get(id, 0)) + 1
					var q := {"d": d, "id": id, "n": o.get("n", 1), "what": o.get("what", ""), "pay": o.get("pay", {})}
					for t in [Requests.goal_of(q), Requests.fill(str(Requests.LIST[id].get("says_" + str(q.what), Requests.LIST[id].says)), q)]:
						if "{" in t or "  " in t or t.strip_edges() == "":
							odd[id] = t
				var got := r.choose(d)
				if got.id != "":
					chosen[got.id] = int(chosen.get(got.id, 0)) + 1
	ok(odd.is_empty(), "all of them are written out in full %s" % (str(odd) if not odd.is_empty() else ""))
	var never: Array = Requests.LIST.keys().filter(func(k): return not offered.has(k))
	print("   on the list %d, offered %d, chosen %d; never offered here: %s" % [Requests.LIST.size(), offered.size(), chosen.size(), never])
	ok(offered.has("new_fish") and offered.has("call_on"), "a new kind of fish and a call on somebody are among them")
	# a new kind of fish
	var rq: Requests = main.game.requests
	G.state.day = 130
	G.state.catch = {}
	G.state.request = {"d": 130, "id": "new_fish", "n": 1, "what": "", "have": 0, "pay": {"brass": 45}, "done": false, "paid": false, "lost": false, "past": []}
	rq.new_day()
	var rng2 := RandomNumberGenerator.new()
	Catch.land(rng2, false)
	await get_tree().create_timer(0.5).timeout
	ok(bool(G.state.request.done), "a new fish: done")
	G.state.request = {"d": 130, "id": "call_on", "n": 1, "what": "pym", "have": 0, "pay": {"brass": 40}, "done": false, "paid": false, "lost": false, "past": []}
	rq.new_day()
	print("   \"%s\" / %s" % [Requests.today().says, Requests.today().goal])
	Folk.page(main.game.hud, "pym", func(_l): pass)
	await get_tree().create_timer(0.5).timeout
	ok(bool(G.state.request.done), "a call on Mr Pym: done")
	print("ASKS ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
