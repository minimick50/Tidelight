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
	var kinds: Array = Arms.KINDS if arg == "" else (Array(arg.split(",")) if not arg in ["book", "mends", "door"] else [])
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
		_words()
		_pads()
		_mercy()
		await _book()
	if arg == "" or arg == "mends":
		await _mends()
	if arg == "" or arg == "door":
		await _door()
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
	f.speed = 0.3      # at its own speed it may be out of reach again before the second puff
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

func _thunder(_tw: Tower, mw: String) -> void:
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

# things that have been wrong once
func _mends() -> void:
	print("things that have been wrong once")
	var keep := G.state.duplicate(true)
	await _screens()
	await _in_arms()
	await _loudness()
	# buying and selling again never pays, whatever makes it cheaper
	G.state.relics = ["goldpear"]
	G.state.woken = ["goldpear"]
	Folk.book()["finch"] = {"done": 3}
	dir.phase = "day"
	for k in G.TOWERS:
		var n: int = G.TOWERS[k].cost.size()
		var tw := put(k, n - 1)
		var paid := int(G.TOWERS[k].cost[0])
		for l in range(1, n):
			paid += G.raise_cost(k, l)
		if game._refund(tw) > paid:
			ok("%s sells for less than it cost" % k, false, "%d for %d" % [game._refund(tw), paid])
		dir.remove_tower(game.world.pads[PAD])
	ok("selling never pays", Folk.price_k() < 1.0, "prices at %.2f" % (Folk.price_k() * 0.88))
	G.state = keep
	# a wreath on the door is still there when the lighthouse has been raised
	G.state.lighthouse = 2
	G.state.light_max = 30
	G.state.light = 42
	game._raise_lighthouse(3)
	ok("the wreath stays on the door", int(G.state.light) == 52 and int(G.state.light_max) == 40, "%d of %d" % [G.state.light, G.state.light_max])
	# a Ramhead that hits nothing walks on, and not as if it were still running
	await _fresh()
	var r := foe("ramhead", 12.0)
	r.ram_run = 0.5
	r.pup.hold_pose = "charge"
	await secs(1.0)
	ok("a charge comes to an end", r.ram_run <= 0.0 and r.pup.hold_pose == "" and r.ram_cd > 0.0, "%.1f %s" % [r.ram_run, r.pup.hold_pose])
	# a Stormwing netted in its dive goes on from where it is
	put("harpoon")
	var w := foe("stormwing")
	w.dive_cd = 0.0
	ok("it dives", await until(func(): return w.diving > 0.0 and w.diving < Enemy.DIVE * 1.5, 12.0))
	var at := w.position
	w.net(0.6, false)
	await until(func(): return w.held <= 0.0, 4.0)
	await secs(0.1)
	ok("and does not jump when it is netted", Tower.flat_dist(w.position, at) < 1.2 and w.pup.hold_pose != "dive", "%.1f m" % Tower.flat_dist(w.position, at))
	# steam from an ordinary kettle after a Boil
	var c := foe("bellcrab", 14.0)
	c.scald(0.2, 0.0)
	await secs(0.5)
	c.scald(2.0, 0.5)
	ok("a scald is forgotten", is_equal_approx(c.scald_k, 0.5), str(c.scald_k))
	# shut under wax, a Fixing Post does no oiling and a Singing Stone does not sing
	await _fresh()
	var near: Array = []
	var close := INF
	for p in game.world.pads:
		for q in game.world.pads:
			if p != q and Tower.flat_dist(p.pos, q.pos) < close:
				close = Tower.flat_dist(p.pos, q.pos)
				near = [p, q]
	var h := put("harpoon", 0, "", int(near[1].index))
	for k in ["fixer", "sing"]:
		var s := put(k, 2, "", int(near[0].index))
		var on := maxf(h.oiled, h.sung)
		s.seal(20.0)
		dir._sings()
		ok("%s: not from under a seal" % k, on > 0.0 and maxf(h.oiled, h.sung) == 0.0, "%.2f then %.2f" % [on, maxf(h.oiled, h.sung)])
		dir.remove_tower(near[0])
		await secs(0.1)
	# a net makes a diver let go
	var v := foe("raiddiver", 1.0)
	v.prey = h
	v.hold_t = 9.0
	h.grabbed = v
	v.net(2.0, false)
	ok("a netted diver lets go", h.grabbed == null)
	# coming back from the save points is not a second lost night
	dir.phase = "lost"
	G.state.stats.lost = 0
	game.open_saves(true)
	await secs(0.3)
	for b in game.hud.root.get_parent().find_children("*", "Button", true, false):
		if b.text == "Back":
			b.pressed.emit()
			break
	await secs(0.3)
	ok("one lost night is one lost night", int(G.state.stats.lost) == 0 and game.hud.has_dialog(), str(G.state.stats.lost))
	game.hud.close_dialogs()
	# the present that comes after a fourth night of the Long Watch is in that morning's save point, on day 141 as well
	await _fresh()
	G.state.day = 140
	dir.phase = "won"
	game._on_night_won()
	await until(func():
		for b in game.hud.root.get_parent().find_children("*", "Button", true, false):
			if b.is_visible_in_tree() and b.text in ["A new day", "Take this one", "Good"]:
				b.pressed.emit()
				break
		return not G.state.gifts.is_empty() and game.dir.phase == "day" and not game.busy, 60.0)
	var there: Array = G.list_saves().filter(func(q): return int(q.day) == 141)
	var was: Dictionary = G.state.gifts.duplicate()
	G.state.day = 141
	var pick := game._this_morning()
	for q in there:
		ok("the present is in %s" % q.file, G.load_save(q.file) and G.state.gifts.size() == 1 and G.state.gifts.has(was.keys()[0]), str(G.state.gifts))
	ok("the later one is the one that counts", pick == "dawn_141.json", pick)
	game.hud.close_dialogs()
	G.state = keep

# one of the great ones at the door: four blows for a full lamp, not all of it at a touch, and it can still be stopped there
func _door() -> void:
	print("the great ones at the door")
	var keep := G.state.duplicate(true)
	for k in Enemy.BOSSES:
		if k in Enemy.AFLOAT or G.ENEMIES[k].get("ship", false):
			continue
		await _fresh()
		G.state.day = 60
		G.state.light = G.light_full()
		var b := near_door(k)
		var came := await until(func(): return not is_instance_valid(b) or b.at_door, 14.0)
		if not came:
			print("   %s does not come to the door by itself" % k)
			continue
		if not ok2("%s gets there" % k, is_instance_valid(b)):
			continue
		G.state.light = 1000
		var blow := ceili(G.light_full() / 4.0)
		var falls: Array = []
		var on := func(d): if d == blow: falls.append(d)
		dir.leaked.connect(on)
		await until(func(): return falls.size() >= 2, 12.0)
		ok("%s: two blows, half of the lamp" % k, falls.size() == 2 and dir.phase == "night", "%s of %d" % [falls, G.light_full()])
		b.hurt(1e12, "harpoon")
		await secs(0.4)
		ok("   and it can be stopped there", not is_instance_valid(b) or b.dead)
		dir.leaked.disconnect(on)
	# those that stay in the water are blamed for what they do from there, and the Keeper says where they can be reached
	for k in Advice.SHORE:
		await _fresh()
		ok("%s: nothing reaches it, and that is said" % k, Advice.few_on_shore(game, k) == 0 and not Advice._shore(game, k).is_empty())
		for w in Ways.POSTS[k].size():
			for i in Advice.ENOUGH:
				var at := Advice.shore_pad(game, k, w)
				ok("   a place for it", at >= 0)
				if at >= 0:
					put(Advice.SHORE[k].want[0], 2, "", at)
		ok("   and with enough of them there, no longer", Advice.few_on_shore(game, k) == -1 and Advice._shore(game, k).is_empty(), str(Advice.on_shore(game, k)))
		var w2 := dir.spawn(k)
		w2.hp = 1e9
		w2.maxhp = 1e9
		w2.dist = maxf(w2.dist, w2.anchor_d - 0.5)
		G.state.light = 1000
		ok("   it is blamed", await until(func(): return int(dir.stats.get("through", {}).get(k, 0)) > 0, 60.0), str(dir.stats.get("through", {})))
	await _fresh()
	G.state.day = 60
	G.state.light = G.light_full()
	near_door("boss")
	ok("after the fourth the light is out", await until(func(): return dir.phase == "lost", 24.0) and int(G.state.light) == 0, "%d left" % G.state.light)
	await secs(1.0)
	game.hud.close_dialogs()
	G.state = keep

func near_door(k: String) -> Enemy:
	var e := dir.spawn(k)
	e.hp = 1e9
	e.maxhp = 1e9
	e.dist = maxf(e.dist, e.lane_len() - 1.0)
	return e

func ok2(what: String, yes: bool) -> bool:
	ok(what, yes)
	return yes

# on a screen of any speed something that walks keeps walking, and is somewhere else in every picture
func _screens() -> void:
	var was := [Engine.max_fps, Engine.time_scale]
	Engine.time_scale = 1.0
	for fps in [30, 60, 75, 144]:
		Engine.max_fps = fps
		var by := Node3D.new()
		add_child(by)
		var p := Puppet.new()
		by.add_child(p)
		p.setup(null, "crab", 1.2)
		var on := func(): by.position.x += 1.5 / 60.0
		get_tree().physics_frame.connect(on)
		await get_tree().create_timer(0.4).timeout
		var n := [0, 0, 0]
		var a := p.cur_anim
		var x := p.model.global_position.x
		var from := Time.get_ticks_msec()
		while Time.get_ticks_msec() - from < 900:
			await get_tree().process_frame
			n[0] += 1
			n[1] += int(p.cur_anim != a)
			n[2] += int(absf(p.model.global_position.x - x) < 1e-5)
			a = p.cur_anim
			x = p.model.global_position.x
		get_tree().physics_frame.disconnect(on)
		by.free()
		ok("walks smoothly at %d pictures a second" % fps, a.begins_with("walk") and n[1] == 0 and n[2] <= 2, "%d pictures, %d changes, still in %d" % n)
	Engine.max_fps = was[0]
	Engine.time_scale = was[1]

# what somebody carries is exactly where they are, however fast they go: it does not trail behind or swing about
func _in_arms() -> void:
	Engine.time_scale = 1.0
	var by := Node3D.new()
	add_child(by)
	var p := Puppet.new()
	by.add_child(p)
	p.setup(null, "pup_34", 0.7)
	p.carried(true)
	var worst := 0.0
	for i in 40:
		by.position.x += 0.4
		await get_tree().process_frame
		worst = maxf(worst, absf(p.seen().x - by.position.x))
	ok("what is carried stays in the arms", worst < 0.001, "off by %.3f" % worst)
	by.free()
	Engine.time_scale = 3.0

# the tunes change over, and the sliders are moved, in any order: in the end there is one tune, as loud as it was set, and the rain with it
func _loudness() -> void:
	Engine.time_scale = 1.0
	var had := [Audio.current, Audio.music_vol, Audio.sfx_vol]
	Audio.set_volumes(0.7, 0.8)
	Audio.play_music("day")
	await secs(0.3)
	Audio.play_music("title")
	Audio.ambient("rain", true, 0.5)
	await secs(0.5)
	Audio.set_volumes(0.2, 0.3)
	await secs(0.4)
	Audio.play_music("day")
	await secs(2.6)
	var on: Array = [Audio.music_a, Audio.music_b].filter(func(q): return q.playing)
	ok("one tune, as loud as it was set", on.size() == 1 and on[0] == Audio.up and absf(on[0].volume_db - Audio._level()) < 0.5, "%d playing, %.1f dB" % [on.size(), on[0].volume_db if on.size() > 0 else 0.0])
	ok("the rain follows the slider", absf(Audio.amb.rain.volume_db - linear_to_db(0.5 * 0.3)) < 0.5, "%.1f dB" % Audio.amb.rain.volume_db)
	Audio.ambient("rain", false)
	await secs(2.3)
	Audio.set_volumes(0.2, 1.0)
	await secs(0.2)
	ok("and stays off when it is off", not Audio.amb.rain.playing)
	# a sound that belongs somewhere on the map is heard on that side, and one that belongs nowhere in the middle
	var heard := []
	for x in [-22.0, 22.0, INF]:
		var c := get_viewport().get_camera_3d()
		var before: Array = Audio.pool.filter(func(q): return q.playing)
		if x != INF:
			Audio.at(Vector3(c.global_position.x + x, 1.0, 10.0))
		Audio.sfx(["chip", "clink", "drip"][heard.size()])
		for q in Audio.pool:
			if q.playing and not q in before:
				heard.append(int(str(q.bus).trim_prefix("Side")))
	ok("left is left, right is right", heard.size() == 3 and heard[0] < 3 and heard[1] > 3 and heard[2] == 3, str(heard))
	Audio.set_volumes(had[1], had[2])
	Audio.play_music(had[0])
	Engine.time_scale = 3.0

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
