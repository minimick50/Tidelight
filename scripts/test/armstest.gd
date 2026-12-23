extends Node
# Does every one of the later defences do what it says?   --test-arms[=kind,kind…]
# Each stands by itself beside the South Road, something is put on the road for it, and what happens is checked against its
# description: at the first level, and with each of its two masterworks.

var main
var game: Game
var dir: Director
var bad := 0
const PAD := 4                   # beside the road, where it is dry at every tide

func ok(what: String, yes: bool, more := "") -> void:
	if not yes:
		bad += 1
	print("   ", "ok  " if yes else "FAIL", " ", what, "  ", more)

func run(m, arg: String) -> void:
	main = m
	var lab = load("res://scripts/test/lab.gd").new()
	lab.main = main
	add_child(lab)
	await lab.start(113)
	game = lab.game
	dir = game.dir
	G.state.brass = 100000
	var kinds: Array = Arms.KINDS if arg == "" else (Array(arg.split(",")) if arg != "book" else [])
	Engine.time_scale = 3.0
	for k in kinds:
		for mw in ["", G.MASTER[k][0].id, G.MASTER[k][1].id]:
			var was := bad
			print(k, " ", mw)
			await _fresh()
			var tw := put(k, 2 if mw != "" else 0, mw)
			await call("_" + k, tw, mw)
			if bad > was:
				print("^^ ", k, " ", mw)
	if arg == "" or arg == "book":
		await _words()
		_pads()
		_mercy()
		await _book()
	Engine.time_scale = 1.0
	print("ARMS ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)

# ---------- setting the table ----------
func _fresh() -> void:
	dir.end_night()
	dir.clear_enemies()
	for p in game.world.pads:
		if p.tower:
			dir.remove_tower(p)
	await secs(0.2)
	dir.start_night(3)
	dir.mods = ["blackout"]
	dir.waves = [[]]
	dir.wave = 0
	dir.spawn_list = ["crab"]
	dir.spawn_t = 1e9
	dir.low = true
	game.world.set_tide(World.LOW_TIDE)
	dir.tough = 1.0
	G.state.light = 9999

func put(k: String, level := 0, mw := "", pad := PAD) -> Tower:
	var tw := dir.place_tower(game.world.pads[pad], k, level, mw)
	tw.cd = 0.0
	dir._sings()
	return tw

func secs(t: float) -> void:
	await get_tree().create_timer(t, false, true).timeout

# somebody on the South Road, so many metres short of the defence, with health enough to last
func foe(k := "crab", short := 2.0, hp := 1e6, lane := "road") -> Enemy:
	var at := dir.field.nearest_on(lane, game.world.pads[PAD].pos)
	var e := dir.spawn(k, lane if not bool(G.ENEMIES[k].fly) else "", maxf(0.0, at - short) if not bool(G.ENEMIES[k].fly) else -1.0)
	e.lateral = 0.0
	e.hp = hp
	e.maxhp = hp
	if bool(G.ENEMIES[k].fly):
		var p: Vector3 = game.world.pads[PAD].pos
		e.start_flying(p + Vector3(-3.5, 0, 3), p + Vector3(30, 0, -26))
		e.fly_t = 0.06
	return e

func lost(e: Enemy) -> float:
	return e.maxhp - e.hp if is_instance_valid(e) else 1e9

# until something is so, for at most so long
func until(what: Callable, most := 8.0) -> bool:
	var t := 0.0
	while t < most:
		if what.call():
			return true
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	return false

# ---------- one by one ----------
func _sling(tw: Tower, mw: String) -> void:
	var a := foe()
	ok("hits what walks", await until(func(): return lost(a) > 0.0))
	var f := foe("moth")
	tw.set_aims("weak")
	f.hp = 1e5
	ok("hits what flies", await until(func(): return lost(f) > 9e5 + 1.0), str(lost(f)))
	f.hurt(1e9, "beam")
	if mw == "three":
		var b := foe("crab", 1.0)
		var c := foe("crab", 0.0)
		var was := [lost(a), lost(b), lost(c)]
		await secs(2.0)
		ok("three at once", lost(b) > was[1] and lost(c) > was[2] and lost(a) > was[0])

func _kelp(_tw: Tower, mw: String) -> void:
	var a := foe("crab", 3.0)
	ok("weed on the road", await until(func(): return not dir.field.slicks.is_empty()))
	ok("slows it down", await until(func(): return dir.speed_k(a) < 0.75, 4.0), "%.2f" % dir.speed_k(a))
	if not dir.field.slicks.is_empty():
		var s: Dictionary = dir.field.slicks[0]
		ok("lasts", s.t > (12.0 if mw == "strands" else 3.0), "%.1fs" % s.t)
	var f := foe("moth")
	ok("not what flies", dir.speed_k(f) > 0.95)
	if mw == "sting":
		var was := lost(a)
		await secs(1.0)
		ok("it stings", lost(a) > was)

func _kettle(_tw: Tower, mw: String) -> void:
	var a := foe("bellcrab", 1.0)
	var f := foe("moth")
	ok("scalds what is near", await until(func(): return lost(a) > 0.0 and lost(f) > 0.0), "%d %d" % [lost(a), lost(f)])
	ok("softens armour", a.scalded > 0.0 and is_equal_approx(a.scald_k, 0.0 if mw == "boil" else 0.5), str(a.scald_k))

func _crane(tw: Tower, mw: String) -> void:
	var a := foe("crab", 2.0)
	ok("picks it up", await until(func(): return a.hoist > 0.0))
	ok("into the air", await until(func(): return a.pup.alt > 1.5, 2.0), "%.1f" % a.pup.alt)
	ok("and drops it", await until(func(): return a.hoist <= 0.0 and lost(a) > 0.0, 3.0), str(lost(a)))
	var big := foe("saltback", 1.0)
	ok("not the big ones", not big.can_be_lifted())
	var had := int(G.state.brass)
	var n := 20 if mw == "eyes" else 1
	var glass := int(G.state.glass)
	for i in n:
		var c := foe("crab", 0.5, 1.0)
		c.hurt(100.0, "crane")
	ok("more brass", int(G.state.brass) - had >= roundi(5 * (1.0 + G.TOWERS.crane.find[tw.level])) * n, "+%d for %d" % [int(G.state.brass) - had, n])
	if mw == "eyes":
		ok("and glass now and then", int(G.state.glass) == glass + 1)

func _pots(tw: Tower, mw: String) -> void:
	ok("sets them out by itself", await until(func(): return dir.field.pots_of(tw) >= 2, 14.0), str(dir.field.pots_of(tw)))
	if dir.field.pots.is_empty():
		return
	var lane := "road"
	var near := func(q): return Tower.flat_dist(q.pos, dir.world.lane_point(lane, dir.field.nearest_on(lane, q.pos)).pos)
	await until(func(): return dir.field.pots.any(func(q): return near.call(q) < 0.4), 14.0)
	var there: Array = dir.field.pots.filter(func(q): return near.call(q) < 0.4)
	if there.is_empty():
		ok("one of them on the South Road", false)
		return
	var p: Dictionary = there[0]
	var a := foe()
	var b := foe()
	for e in [a, b]:
		e.dist = dir.field.nearest_on(lane, p.pos) - (0.3 if e == a else 1.2)
	ok("catches what treads on one", await until(func(): return a.held > 0.0 or b.held > 0.0, 5.0))
	ok("and hurts it", lost(a) > 0.0 or lost(b) > 0.0)
	if mw == "roomy":
		ok("both of them", a.held > 0.0 and b.held > 0.0)
	elif mw == "lids":
		ok("and those beside it", lost(a) > 0.0 and lost(b) > 0.0)

func _barrel(_tw: Tower, mw: String) -> void:
	var a := foe("crab", 2.0)
	var b := foe("crab", 5.0)
	ok("rolls through both", await until(func(): return lost(a) > 0.0 and lost(b) > 0.0), "%d %d" % [lost(a), lost(b)])
	ok("the second less" if mw != "hoops" else "the second as much", lost(b) < lost(a) if mw != "hoops" else is_equal_approx(lost(a), lost(b)), "%d %d" % [lost(a), lost(b)])
	if mw == "herring":
		ok("herring at the end", await until(func(): return not dir.field.slicks.is_empty(), 5.0))

func _fixer(tw: Tower, mw: String) -> void:
	var o := put("harpoon", 0, "", 2)
	var o2 := o
	ok("oils its neighbours", o.oiled > 0.09, "%.2f" % o.oiled)
	o.ignite(30.0)
	ok("puts a fire out", await until(func(): return o.burning <= 0.0), "%.1f" % o.burning)
	tw.cd = 0.0
	o.stun(30.0)
	ok("frees what is stunned", await until(func(): return o.disabled <= 0.0), "%.1f" % o.disabled)
	tw.cd = 0.0
	o2.seal(30.0)
	ok("and what is sealed", await until(func(): return o2.sealed <= 0.0), "%.1f" % o2.sealed)
	if mw == "oil":
		ok("twice the oil", is_equal_approx(o.oiled, G.TOWERS.fixer.oil[tw.level] * 2.0))

func _rod(tw: Tower, mw: String) -> void:
	var l: Array = []
	for i in 8:
		l.append(foe("crab", 0.5 + i * 0.9))
	await until(func(): return tw.shots >= 1)
	var n: int = l.filter(func(e): return lost(e) > 0.0).size()
	var want: int = int(G.TOWERS.rod.jumps[tw.level]) + 1 + (2 if mw == "mast" else 0)
	ok("jumps from one to the next", n == want, "%d of %d" % [n, want])
	if mw == "jars":
		await until(func(): return tw.shots >= 4, 14.0)
		ok("the fourth stuns", l.any(func(e): return e.stun > 0.0))
	var s := foe("stalker", 1.0)
	s.sunk = true
	ok("finds it under water", tw._can_hit(s))

func _kites(tw: Tower, mw: String) -> void:
	var f := foe("moth")
	var a := foe("crab", 3.0)
	ok("go for what flies", await until(func(): return lost(f) > 0.0), str(lost(f)))
	ok("as many as it says", tw.arms.flock.size() == int(G.TOWERS.kites.kites[tw.level]) + (2 if mw == "string" else 0), str(tw.arms.flock.size()))
	f.hurt(1e9, "beam")
	ok("then for what walks", await until(func(): return lost(a) > 0.0), str(lost(a)))
	if mw == "tails":
		ok("and slow it", a.slow > 0.2, "%.2f" % a.slow)

func _horn(tw: Tower, mw: String) -> void:
	var a := foe("crab", 0.5)
	var f := foe("moth")
	await until(func(): return tw.shots >= 1)
	var was := [a.dist, f.fly_t]
	await secs(1.2)
	ok("it runs back", a.dist < was[0] - 0.8, "%.1f to %.1f" % [was[0], a.dist])
	ok("and so does what flies", f.fly_t < was[1], "%.2f to %.2f" % [was[1], f.fly_t])
	var b := foe("boss", 0.0)
	ok("not the great ones", not b.can_be_scared())
	if mw == "low":
		ok("shaken", a.rattled > 0.0)
	ok("comes on again", await until(func(): return a.scared <= 0.0, 6.0))

func _ice(_tw: Tower, mw: String) -> void:
	var a := foe("crab", 3.0)
	ok("frozen solid", await until(func(): return a.iced > 0.0, 9.0), "chill %.2f" % a.chill)
	var was := a.dist
	await secs(0.6)
	ok("and stays where it is", is_equal_approx(was, a.dist))
	if mw == "black":
		var b := foe("crab", 0.0)
		b.dist = a.dist
		var had := lost(b)
		a.hp = 1.0
		a.hurt(50.0, "harpoon")
		ok("the pieces hurt the others", lost(b) > had + 10.0, str(lost(b)))
	else:
		ok("and thaws", await until(func(): return a.iced <= 0.0 and a.ice_node == null, 9.0))
	var f := foe("moth")
	f.cool(1.0, 2.0, 0.0)
	ok("a flyer comes down", f.low_down())

func _lance(tw: Tower, mw: String) -> void:
	# two in a line with it, one beyond the other
	var p := tw.position
	var a := foe("crab", 2.0)
	var way := (a.position - p).normalized()
	var b := foe("moth")
	b.start_flying(p + way * 9.0, p + way * 9.5)
	b.speed = 0.0
	b.fly_t = 0.3
	await until(func(): return tw.shots >= 1, 12.0)
	ok("goes through both", lost(a) > 0.0 and lost(b) > 0.0, "%d %d" % [lost(a), lost(b)])
	if mw == "after":
		ok("and burns on", dir.field.lines.size() == 1)

func _tin(tw: Tower, mw: String) -> void:
	ok("one comes out", await until(func(): return dir.field.crabs_of(tw).size() >= 1 and dir.field.crabs_of(tw)[0].out >= 1.0, 9.0))
	var a := foe("crab", 4.5)
	ok("stands in its way", await until(func(): return a.fight > 0.0, 9.0))
	var was := a.dist
	await secs(1.0)
	ok("and it does not get by", a.dist - was < 0.25, "%.2f" % (a.dist - was))
	ok("and is hurt", lost(a) > 0.0, str(lost(a)))
	var big := foe("saltback", 3.0)
	ok("the big ones step over", not big.can_be_stopped())
	var c: Dictionary = dir.field.crabs_of(tw)[0]
	c.hp = 1.0
	var had := lost(a)
	ok("it can be broken", await until(func(): return not c in dir.field.crabs, 4.0))
	if mw == "powder" and is_instance_valid(a):
		ok("and goes off", lost(a) > had + 100.0, str(lost(a) - had))
	if dir.field.crabs_of(tw).is_empty():
		ok("the way is clear again", await until(func(): return a.dist > was + 0.4, 6.0))

func _firefly(_tw: Tower, mw: String) -> void:
	var a := foe("bellcrab", 2.0)
	ok("settle on it", await until(func(): return not a.bugs.is_empty(), 6.0))
	var was := lost(a)
	await secs(1.0)
	ok("and burn it", lost(a) > was)
	var l := [foe("crab", 2.0), foe("crab", 2.5), foe("crab", 3.0)]
	a.hp = 1.0
	a.hurt(500.0, "harpoon")
	var want := 2 if mw == "queen" else 1
	await secs(0.9)
	var n: int = l.filter(func(e): return not e.bugs.is_empty()).size()
	ok("and fly on", n >= want, "%d of %d" % [n, want])

func _burnglass(tw: Tower, mw: String) -> void:
	var a := foe("saltback", 3.0)
	await until(func(): return tw.arms.heat > 1.5, 5.0)
	var h1: float = tw.arms.heat
	await secs(1.0)
	ok("hotter and hotter", tw.arms.heat > h1 + (1.0 if mw == "double" else 0.5) and lost(a) > 0.0, "%.1f to %.1f" % [h1, tw.arms.heat])
	await until(func(): return tw.arms.heat >= Arms.HOTTEST - 0.01, 9.0)
	var b := foe("crab", 1.0)
	a.hp = 0.5
	a.hurt(500.0, "harpoon")
	await secs(0.1)
	ok("starts again on the next" if mw != "cool" else "keeps its heat", (tw.arms.heat < 2.0) == (mw != "cool") and tw.arms.on == b, "%.1f" % tw.arms.heat)

func _clock(tw: Tower, mw: String) -> void:
	tw.cd = 1e9
	var l := [foe("crab", 5.5), foe("crab", 5.0), foe("crab", 4.5)]
	var f := foe("moth")
	f.speed = 0.6
	await secs(3.6)
	var was := [l[0].dist, f.fly_t]
	var o := put("harpoon", 0, "", 3)
	o.cd = 50.0
	tw.cd = 0.0
	await until(func(): return tw.shots >= 1, 3.0)
	await secs(0.9)
	ok("back where it was", l[0].dist < was[0] - 1.5, "%.1f to %.1f" % [was[0], l[0].dist])
	ok("and what flies", f.fly_t < was[1], "%.2f to %.2f" % [was[1], f.fly_t])
	if mw == "twelve":
		ok("it takes a tenth", lost(l[0]) > 0.9e5, str(lost(l[0])))
	elif mw == "borrow":
		ok("the others are ready", o.cd < 2.0, "%.1f" % o.cd)

func _thunder(tw: Tower, mw: String) -> void:
	var a := foe("crab", 8.0)
	var b := foe("crab", 8.6)
	ok("hits them both, a long way off", await until(func(): return lost(a) > 0.0 and lost(b) > 0.0, 8.0), "%d %d" % [lost(a), lost(b)])
	ok("there is only one", BuildPanel.taken(game, "thunder"))
	if mw == "grape":
		var was := lost(a) + lost(b)
		await secs(1.0)
		print("      the pieces did %d more" % (lost(a) + lost(b) - was))

# a night that was lost comes back weaker, and it is still so when the game has been closed in between
func _mercy() -> void:
	var keep: Dictionary = G.state.duplicate(true)
	G.state.day = 17
	G.state.tries = {}
	G.save_point("dawn")
	var full := G.night_tough(17)
	var next := G.night_tough(18)
	for i in 7:
		G.note_loss(17)
	ok("the save point can still be read", G.load_save("dawn_017.json"))
	ok("a lost night comes back weaker", is_equal_approx(G.night_tough(17), full * (1.0 - G.MERCY * G.MERCY_MOST)), str(G.night_tough(17)))
	ok("only that night", is_equal_approx(G.night_tough(18), next), str(G.night_tough(18)))
	DirAccess.remove_absolute(G.SAVE_DIR + "dawn_017.json")
	G.state = keep

# where each of them is no use, for the panel at a pad to say so
func _pads() -> void:
	print("pads with nothing in reach")
	for k in G.TOWERS:
		var l: Array = game.world.pads.filter(func(p): return BuildPanel.warning(game, p, k) != "").map(func(p): return int(p.index))
		if not l.is_empty():
			print("   %s: %s" % [k, l])
		if l.size() > game.world.pads.size() / 2:
			ok("%s is of use on most pads" % k, false, str(l))

# no writing on a page of the Journal runs over other writing, or off the paper
func _book() -> void:
	print("the Journal")
	dir.end_night()
	dir.clear_enemies()
	dir.phase = "day"
	game.busy = false
	await secs(1.0)
	for d in [9, 26, 58, 80, 119]:
		G.state.day = d
		G.state.works = {}
		for k in G.TOWERS:
			G.state.works[k] = {"dmg": 1234567, "kills": 4321}
		for k in G.ENEMIES:
			G.state.seen[k] = true
		game.hud.close_dialogs()
		await get_tree().process_frame
		var j := Journal.open(game, "works")
		if j == null:
			ok("day %d: the book opens" % d, false)
			continue
		var n := 0
		for q in j.pages:
			if not str(q.sec.id if q.sec is Dictionary else q.sec) in ["works", "creatures"]:
				continue
			n += 1
			var page := Control.new()
			page.set_meta("boxes", [])
			q.build.call(page)
			var l: Array = page.get_meta("boxes")
			for i in l.size():
				var r: Rect2 = l[i][0]
				if r.end.y > Journal.TEXT.y + 6.0 or r.end.x > Journal.TEXT.x + 8.0 or r.position.x < -8.0:
					ok("day %d off the paper: %s %s" % [d, l[i][1].left(40), r], false)
				for o in range(i + 1, l.size()):
					var both := r.intersection(l[o][0])
					# (a big number has a lot of air under it)
					if both.size.x > 6.0 and both.size.y > (7.0 if not str(l[i][1]).is_valid_int() else 14.0):
						ok("day %d: '%s' runs into '%s' by %s" % [d, l[i][1].left(40), l[o][1].left(40), both.size], false)
			page.free()
		print("   day %d: %d pages" % [d, n])
		j.close()
		await secs(0.4)

# every one of them has everything that is written about it
func _words() -> void:
	print("words and pictures")
	for k in G.TOWERS:
		var i: Dictionary = G.TOWERS[k]
		var n: int = i.cost.size()
		var miss: Array = []
		for q in ["range", "dmg", "rate"]:
			if i[q].size() != n:
				miss.append(q)
		if G.MASTER[k].size() != 2:
			miss.append("masterworks")
		if not G.JOB.has(k) or Armoury.note(k) == "" or not Requests.ONE.has(k) or not Requests.MANY.has(k) or not Nights.SRC_NAMES.has(k) and k not in ["sing", "fixer"]:
			miss.append("words")
		for l in n:
			if not ModelLib.has("%s_%d" % [k, l + 1]) or Art.sprite("%s_%d" % [k, l + 1]) == null:
				miss.append("level %d" % (l + 1))
		if not miss.is_empty():
			ok(k, false, str(miss))
	for e in G.ENEMIES:
		for k in Arms.KINDS:
			if Nights.lesson(e) == null:
				ok("a word about %s" % e, false)
			var v := Armoury.verdict(e, k)
			if v.size() != 3 and not k in ["fixer"]:
				ok("%s against %s" % [k, e], false)
