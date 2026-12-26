extends "res://scripts/test/lab.gd"
# How everything moves:  --test-walk=<day[,day…]>[,FORT]      TL_SAVE=<a saved game> for the fort. Without FORT nothing stops anybody.
# Start it with tools/dev/walk.sh: it needs --fixed-fps 60 (steps as in the game, only without waiting for the clock).
# Watches every creature through whole nights, step by step, and says which kinds ever: jump from one place to another, spin or shake on the
# spot, walk with their back to where they are going, stand still for no reason, hang over the ground or sink into it, or walk about inside
# one another. With DAY at the end it is the days that are watched instead: the Keeper, the girl, the seal and the pets on their rounds
# (scripts/game/day_life.gd), three minutes of each, called away by something else every so often. What is allowed to (a mole under the ground, a frog, a bird at the end of its dive) is listed in MAY.

const MAY := {"jump": ["drillmole", "jestercrab"], "still": ["brig", "flagship", "lionship", "liondeck", "steamer", "whale", "serpent", "squid", "kelpwife", "rowboat", "raiddiver"], "back": ["squid", "brig", "flagship"]}
const LONG := 9.0               # seconds of standing still before it counts

var seen := {}                  # creature -> what is known about it
var secs := 0.0
var watching := false
var found := {}                 # "what|kind" -> {n, worst, at}

func run(m, arg: String) -> void:
	main = m
	process_physics_priority = 1000
	var days := arg.split(",")
	if days[-1] == "DAY":
		days.remove_at(days.size() - 1)
		await _days(days)
		return
	var fort := days[-1] == "FORT"
	if fort:
		days.remove_at(days.size() - 1)
	await start(int(days[0]))
	var had = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TL_SAVE"))) if fort else null
	for d in days:
		await _walk(int(d), had.towers if had else [])
	_say()

# ---------- by day ----------
func _bad(what: String, who: String, much: float, at: String) -> void:
	var f: Dictionary = found.get_or_add("%s|%s" % [what, who], {"n": 0, "worst": 0.0, "at": at})
	f.n += 1
	if much > f.worst:
		f.worst = much
		f.at = at

func _days(days: Array) -> void:
	var save := OS.get_environment("TL_SAVE")
	await start(int(days[0]))
	var had: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(save))
	for k in had:
		G.state[k] = had[k]
	for d in days:
		seed(int(d))
		G.state.day = int(d)
		G.state.pets = G.PETS.keys()
		G.state.station = true
		G.state.pool = true
		G.state.brass = 9999
		game._refresh_buildings()
		game.busy = false
		game.hud.close_dialogs()
		game.dir.phase = "day"
		var was := {}
		var did := {}
		var far := {}
		var stood := {}
		var called := 0
		var next_call := 35.0
		for i in 60 * 180:
			await get_tree().physics_frame
			var now := i / 60.0
			var who := {"keeper": game.keeper, "girl": game.girl, "seal": game.seal}
			for b in game.pet_nodes:
				who[str(b.get_meta("pet"))] = b
			for q in [["navigator", game.navigator], ["pell", game.diver], ["pim", game.pim]]:
				if q[1] and q[1].visible:
					who[q[0]] = q[1]
			for k in who:
				var n: Node3D = who[k]
				var p: Vector3 = n.position
				if was.has(k):
					var step: float = p.distance_to(was[k])
					far[k] = float(far.get(k, 0.0)) + step
					stood[k] = float(stood.get(k, 0.0)) + float(step < 0.001)
					if step > 0.25:
						_bad("jump", k, step, "day %s, second %d at %s" % [d, now, p])
				was[k] = p
				if p.x > 10.0:
					did[k + " on the dock"] = true
				if p.z > 8.0:
					did[k + " on the road"] = true
				# the ground is where the road says it is
				var r: Vector3 = game.road_pts[game._nearest_road(p)]
				if absf(p.y - r.y) > 0.8 and Vector2(p.x - r.x, p.z - r.z).length() < 1.0:
					_bad("off the ground", k, absf(p.y - r.y), "day %s, second %d at %s" % [d, now, p])
			if now > next_call:
				# something the player wants, whatever they are in the middle of
				next_call = now + 35.0
				called += 1
				var free: Array = game.world.pads.filter(func(q): return q.tower == null and G.zone_open(int(q.zone)) and int(q.zone) != 8 and not game.pending.has(int(q.index)))
				if not free.is_empty():
					var t0 := now
					var pad: Dictionary = free[0]
					game.order_build(int(pad.index), "harpoon")
					var n := 0
					while pad.tower == null and n < 60 * 25:
						await get_tree().physics_frame
						n += 1
					if pad.tower == null:
						_bad("not built", "keeper", n / 60.0, "day %s, second %d: %s, strolling %s, jobs %s" % [d, t0, game.keeper.position, game.keeper.strolling, game.jobs])
					was.clear()
		for k in far:
			if far[k] < 1.0 and not k in ["bellguard", "heron"] and int(d) >= load("res://scripts/game/day_life.gd").FROM_DAY:
				_bad("never moves", k, far[k], "day %s" % d)
		# the lamps are lit while everybody is out
		game.girl.stroll(game.road_route(game.girl.position, game.DOCK + Vector3(2.2, 0, 0.1)), 6.0)
		game.seal.stroll(game.road_route(game.seal.position, game.DOCK + Vector3(1.4, 0, 0.4)), 6.0)
		for i in 60 * 3:
			await get_tree().physics_frame
		game.begin_night()
		for i in 60 * 9:
			await get_tree().physics_frame
		for q in [["girl", game.girl, game.GIRL_HOME], ["seal", game.seal, game.GIRL_HOME + game.SEAL_OFF], ["keeper", game.keeper, game.KEEPER_HOME]]:
			if q[1].position.distance_to(q[2]) > 1.6:
				_bad("not home at dusk", q[0], q[1].position.distance_to(q[2]), "day %s" % d)
		if game.seal.pup.cur_anim != "sleep":
			_bad("not asleep", "seal", 1.0, "day %s: %s" % [d, game.seal.pup.cur_anim])
		game.dir.end_night()
		game.dir.clear_enemies()
		game.world.set_daylight(0.0, 0.0)
		for i in 30:
			await get_tree().physics_frame
		print("DAY %s: walked %s; stood still %s; seen %s; called away %d times" % [d, ", ".join(far.keys().map(func(k): return "%s %d m" % [k, far[k]])), ", ".join(stood.keys().map(func(k): return "%s %d%%" % [k, stood[k] / 108.0])), ", ".join(did.keys()), called])
	_say()

func _say() -> void:
	var l := found.keys()
	l.sort()
	for k in l:
		print("WALK %-26s %4d times, at worst %.2f (%s)" % [k.replace("|", " "), found[k].n, found[k].worst, found[k].at])
	print("WALK ", "ALL GOOD" if found.is_empty() else "%d KINDS OF TROUBLE" % found.size())
	get_tree().quit()

# every single step, after everything has moved. With TL_WHY=1 it says what was going on with whatever jumped
func _physics_process(delta: float) -> void:
	if watching and game.dir.phase == "night":
		secs += delta
		_look(game.dir, delta, "day %d, second %d" % [int(G.state.day), int(secs)])

func _walk(d: int, towers: Array) -> void:
	seed(d)
	G.state.day = d
	var dir: Director = game.dir
	for p in game.world.pads:
		if p.tower:
			dir.remove_tower(p)
	await get_tree().process_frame
	for t in towers:
		if G.zone_open(int(game.world.pads[int(t.pad)].zone)):
			dir.place_tower(game.world.pads[int(t.pad)], str(t.kind), int(t.level), str(t.get("master", "")))
	G.state.light = 999999
	G.state.light_max = 999999
	dir.start_night(d)
	seen.clear()
	secs = 0.0
	watching = true
	while dir.phase == "night" and secs < 420.0:
		await get_tree().process_frame
	watching = false
	dir.end_night()
	dir.clear_enemies()
	dir.phase = "day"
	await get_tree().process_frame

func _note(what: String, e: Enemy, much: float, at: String) -> void:
	if e.kind in MAY.get(what, []):
		return
	var k := "%s|%s" % [what, e.kind]
	var f: Dictionary = found.get_or_add(k, {"n": 0, "worst": 0.0, "at": at})
	f.n += 1
	if much > f.worst:
		f.worst = much
		f.at = "%s, %s at %.1f" % [at, e.lane, e.dist]
	if what.begins_with("jump") and OS.has_environment("TL_WHY"):
		# what was going on with it
		var was: Dictionary = seen[e].was
		print("LEAP %s, %s: %.2f across, height %.2f to %.2f, %s at %.1f, held %.1f stun %.1f iced %.1f fallen %.1f scared %.1f hiding %.1f shown %.1f sunk %s diving %.2f low %s flown %.2f water %.2f y %.2f to %.2f" % [at, e.kind, much, was.alt, e.pup.alt, e.lane, e.dist, e.held, e.stun, e.iced, e.fallen, e.scared, e.hide_t, e.shown, e.sunk, e.diving, e.low, e.fly_t, e.in_water, was.p.y, e.position.y])

func _look(dir: Director, dt: float, at: String) -> void:
	var walkers: Array = []
	for e: Enemy in dir.enemies:
		if not is_instance_valid(e) or e.dead or not e.visible or e.pup == null or e.swept > 0.0:
			if is_instance_valid(e):
				seen.erase(e)
			continue
		var was: Dictionary = seen.get(e, {})
		var now := {"p": e.position, "alt": e.pup.alt, "yaw": e.pup.yaw, "turned": 0.0, "still": 0.0, "back": 0.0, "said": was.get("said", {}), "gone": 0.0, "hung": e.hoist > 0.0, "t": float(was.get("t", 0.0)) + dt}
		seen[e] = now
		if was.is_empty():
			continue
		now["was"] = {"alt": was.alt, "p": was.p}
		var v: Vector3 = e.position - was.p
		var far := Vector2(v.x, v.z).length()
		# a jump: much further in one step than anything can go, by itself or carried by a wave
		if far > 0.25 and e.shoved <= 0.0 and e.rewind <= 0.0 and e.hoist <= 0.0:
			_note("jump", e, far, at)
		if absf(e.pup.alt - was.alt) > 0.25 and e.hoist <= 0.0 and not was.hung:
			_note("jumps up or down", e, absf(e.pup.alt - was.alt), at)
		var free: bool = e.stun <= 0.0 and e.held <= 0.0 and e.iced <= 0.0 and e.fallen <= 0.0 and e.hoist <= 0.0 and e.shoved <= 0.0 and e.rewind <= 0.0 and e.scared <= 0.0 and e.hide_t <= 0.0 and e.fuse <= 0.0 and e.fight <= 0.0
		# turning: all of it in the last two seconds, against how far it got
		var turn := absf(angle_difference(float(was.yaw), e.pup.yaw))
		now.turned = maxf(0.0, float(was.turned) * (1.0 - dt / 2.0) + turn)
		now.gone = float(was.gone) * (1.0 - dt / 2.0) + far
		if now.turned > 7.0 and e.rolling <= 0.0:
			_note("spins", e, now.turned, at)
			now.turned = 0.0
		if free and not e.at_door and e.still_for <= 0.0:
			now.still = float(was.still) + dt if far < 0.05 * dt else 0.0
			if now.still > LONG and now.still - dt <= LONG:
				_note("still", e, now.still, at)
		if free and not e.fly and far / dt > 0.35 and e.pup.face_moves and e.rolling <= 0.0 and not e.kind in Enemy.BOSSES:
			var off := absf(angle_difference(e.pup.yaw, e.pup._heading(atan2(v.x, v.z))))
			now.back = float(was.back) + dt if off > 1.9 else 0.0
			if now.back > 0.6 and now.back - dt <= 0.6:
				_note("back", e, off, at)
		if not e.fly and not e.ship and not e.kind in Enemy.AFLOAT and e.hoist <= 0.0 and world_y(e) != INF:
			var over: float = e.position.y + minf(e.pup.alt, 0.0) - world_y(e)
			if absf(over) > 0.45 and not e.kind in ["drillmole", "graveeel", "squid", "stalker", "strider", "firstkeeper"]:
				_note("over the ground" if over > 0.0 else "in the ground", e, absf(over), at)
		if not e.fly and free:
			walkers.append(e)
	# inside one another, for a good while
	for i in walkers.size():
		for j in range(i + 1, walkers.size()):
			var a: Enemy = walkers[i]
			var b: Enemy = walkers[j]
			if a.lane != b.lane or absf(a.dist - b.dist) > 0.25 or absf(a.lateral - b.lateral) > 0.12 or a.at_door or b.at_door:
				continue
			var key := "with %d" % b.get_instance_id()
			seen[a][key] = float(seen[a].get(key, 0.0)) + dt
			var said: Dictionary = seen[a].said
			said[key] = float(said.get(key, 0.0)) + dt
			if said[key] > 3.0 and said[key] - dt <= 3.0:
				_note("inside a %s" % b.kind, a, said[key], at)

# how high the road or the ground is where it stands, or the sea if that is higher (what swims, swims at the top)
func world_y(e: Enemy) -> float:
	var y: float = game.world.lane_point(e.lane, e.dist).pos.y
	return INF if y < 0.4 else y
