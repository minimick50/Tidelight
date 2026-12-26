class_name DayLife
extends Node
# What everybody at home does with the day when nobody asks them for anything. The Keeper goes round with his cloth and his oil can, the girl and
# the seal run down to the dock, chase each other round the plaza or look in on the pets, and the pets potter about, sit down, and now and then
# go along. Whatever the player asks for comes first: any other `walk` ends a stroll at once (Walker.stroll).

const NEAR := 24.0               # how far from home anybody goes, in metres of road
const FROM_DAY := 3              # on the first two mornings there is an arrow to look at, and nobody else moves

var g: Game
var wait := {}                   # who -> seconds until they think of something
var last := {}                   # who -> what they did last: not the same thing twice
var along: Puppet                # the pet that has gone with the girl

func setup(game: Game) -> void:
	g = game
	wait = {g.keeper: randf_range(5.0, 12.0), g.girl: randf_range(3.0, 9.0)}
	place()

# everybody on a spot of their own, one after another
func place() -> void:
	for b in g.pet_nodes:
		if is_instance_valid(b) and not b.get_meta("post"):
			b.position = spot(b, b.get_meta("pool"))
			b.set_meta("tgt", b.position)

func at_leisure() -> bool:
	return is_inside_tree() and g.dir.phase == "day" and not g.busy and int(G.state.day) >= FROM_DAY and not g.hud.exploring

func _process(delta: float) -> void:
	_pets(delta)
	if not at_leisure():
		return
	if not g.hud.has_dialog():
		_others(delta)
	if _idle(g.keeper) and not g.keeper_busy and g.jobs.is_empty() and not g.rowed and not is_instance_valid(g.kneeling):
		wait[g.keeper] -= delta
		if wait[g.keeper] <= 0.0:
			wait[g.keeper] = randf_range(9.0, 22.0)
			if Tower.flat_dist(g.keeper.position, g.KEEPER_HOME) > 1.5:
				g.keeper.walk(g.road_route(g.keeper.position, g.KEEPER_HOME))
			else:
				_keeper()
	if g.seal.strolling and not g.seal.walking and not g.girl.strolling:
		g.seal.halt()
	if _idle(g.girl) and _idle(g.seal) and not g.flotsam.out and g.flotsam.errands.is_empty() and g.girl.visible:
		wait[g.girl] -= delta
		if wait[g.girl] <= 0.0:
			wait[g.girl] = randf_range(9.0, 20.0)
			if Tower.flat_dist(g.girl.position, g.GIRL_HOME) > 1.5:
				_home()
			else:
				_girl()

static func _idle(w: Walker) -> bool:
	return not w.walking and not w.strolling and w.pose_t <= 0.0

func _pick(w: Walker, ways: Array) -> String:
	ways.erase(last.get(w, ""))
	last[w] = ways[randi() % ways.size()] if not ways.is_empty() else ""
	return last[w]

func _secs(s: float) -> Signal:
	return get_tree().create_timer(s, false).timeout

static func long(way: PackedVector3Array) -> float:
	var l := 0.0
	for i in way.size() - 1:
		l += way[i].distance_to(way[i + 1])
	return l

# somewhere on the road beside this place, if it is not too far to walk to
func _way(from: Vector3, p: Vector3) -> PackedVector3Array:
	var way := g.road_route(from, g.road_pts[g._nearest_road(p)])
	return way if long(way) < NEAR else PackedVector3Array()

# goes there; true if nobody has wanted anything else of them on the way
func _go(w: Walker, way: PackedVector3Array, v: float) -> bool:
	w.stroll(way, v)
	var mine := w.strolls
	while w.strolls == mine and w.walking:
		await get_tree().physics_frame
	return w.strolls == mine and at_leisure()

func _look(w: Walker, at: Vector3) -> void:
	w.pup.face_idle = false
	w.pup.yaw_target = atan2(at.x - w.position.x, at.z - w.position.z)

# ---------- the Keeper ----------
func _keeper() -> void:
	var k := g.keeper
	match _pick(k, ["polish", "polish ", "lantern", "sea"]):
		"polish", "polish ":
			# two or three defences, one after another
			var near: Array = g.dir.towers.values().filter(func(t): return int(t.pad.zone) != 8 and not _way(k.position, t.position).is_empty())
			near.shuffle()
			for tw in near.slice(0, randi_range(1, 3)):
				if not is_instance_valid(tw) or not await _go(k, _way(k.position, tw.position), 1.9):
					return
				if not is_instance_valid(tw):
					continue
				_look(k, tw.position)
				var mine := k.strolls
				k.set_pose("keeper_fix", 2.4)
				Audio.at(k.position).sfx("brush", 0.35)
				await _secs(2.0)
				if k.strolls != mine:
					return
				if is_instance_valid(tw):
					g.fx.sparks(tw.top() - Vector3(0, 0.3, 0), Color(1.0, 0.86, 0.5))
				await _secs(0.9)
				if k.strolls != mine or not at_leisure():
					return
		"lantern":
			var near: Array = g.world.lanterns.filter(func(l): return (int(l.zone) == 0 or g.world.zone_open.get(int(l.zone), false)) and not _way(k.position, l.pos).is_empty())
			if not near.is_empty():
				var l: Dictionary = near[randi() % near.size()]
				if not await _go(k, _way(k.position, l.pos), 1.9):
					return
				_look(k, l.pos)
				var mine := k.strolls
				k.set_pose("keeper_fix", 1.5)
				await _secs(1.6)
				if k.strolls != mine:
					return
				g.fx.sparks((l.pos as Vector3) + Vector3(0, 0.9, 0), Color(1.0, 0.82, 0.45))
				await _secs(0.8)
				if k.strolls != mine or not at_leisure():
					return
		"sea":
			# to the end of the dock, to see what the weather is doing
			if not await _go(k, g.road_route(k.position, g.DOCK + Vector3(2.4, 0, -0.5)), 1.9):
				return
			_look(k, k.position + Vector3(3.0, 0, -1.0))
			var mine := k.strolls
			await _secs(randf_range(5.0, 9.0))
			if k.strolls != mine or not at_leisure():
				return
	if await _go(k, g.road_route(k.position, g.KEEPER_HOME), 1.9):
		k.halt()

# ---------- the girl and the seal ----------
# the seal comes after her, and somebody else sometimes does too
func _both(way: PackedVector3Array, v: float) -> bool:
	var after := way.duplicate()
	after[0] = g.seal.position
	after[after.size() - 1] = way[way.size() - 1] + Vector3(-0.85, 0, 0.35)
	g.seal.stroll(after, v * 0.94)
	if not is_instance_valid(along) and randf() < 0.4:
		var could: Array = g.pet_nodes.filter(func(b): return is_instance_valid(b) and not b.get_meta("pool") and not b.get_meta("post", false) and str(b.get_meta("pet")) != "gull")
		if not could.is_empty():
			along = could[randi() % could.size()]
	if is_instance_valid(along):
		var third := g.road_route(along.position, way[way.size() - 1])
		third[third.size() - 1] += Vector3(-1.5, 0, 0.9)
		along.set_meta("way", third)
	return await _go(g.girl, way, v)

func _home() -> void:
	var way := g.road_route(g.girl.position, g.GIRL_HOME)
	g.seal.stroll(g.road_route(g.seal.position, g.GIRL_HOME + g.SEAL_OFF), 2.4)
	if is_instance_valid(along):
		var b: Puppet = along
		b.set_meta("way", g.road_route(b.position, b.get_meta("home")))
	along = null
	if await _go(g.girl, way, 2.5):
		g.girl.halt()

func _girl() -> void:
	var gi := g.girl
	var s := g.seal
	var could := ["dock", "round", "over the wall", "nap"]
	if g.pet_nodes.any(func(b): return is_instance_valid(b) and not b.get_meta("pool")):
		could.append("pets")
	match _pick(gi, could):
		"dock":
			# down to the water with the telescope
			if not await _both(g.road_route(gi.position, g.DOCK + Vector3(2.2, 0, 0.1)), 3.6):
				return
			if not await _scope(gi.position + Vector3(4.0, 0, 1.2)):
				return
		"over the wall":
			# to the first bend of the South Road, to see if anybody is coming
			var at: Vector3 = g.road_pts[g._nearest_road(Vector3(-0.6, 2.5, 10.0))]
			if not await _both(g.road_route(gi.position, at), 3.4):
				return
			if not await _scope(gi.position + Vector3(0.8, 0, 5.0)):
				return
		"round":
			# twice round the plaza, and the seal nearly has her
			var ring := PackedVector3Array()
			for i in 23:
				var a := 0.2 + i * TAU / 11.0
				ring.append(Vector3(-0.35 + cos(a) * 1.55, g.KEEPER_HOME.y, 2.85 + sin(a) * 1.25))
			var way := g.road_route(gi.position, ring[0])
			way.append_array(ring)
			if not await _both(way, 3.7):
				return
			var mine := gi.strolls
			gi.set_pose("girl_cheer", 1.3)
			s.set_pose("seal_cheer", 1.6)
			Audio.at(s.position).sfx("seal", 0.35)
			await _secs(1.8)
			if gi.strolls != mine or not at_leisure():
				return
		"pets":
			if not await _both(g.road_route(gi.position, g.STATION + Vector3(-1.5, 0, 2.0)), 2.6):
				return
			_look(gi, g.STATION + Vector3(0, 0, 1.2))
			var mine := gi.strolls
			gi.set_pose("girl_pick", 1.0)
			await _secs(0.9)
			if gi.strolls != mine:
				return
			for b in g.pet_nodes:
				if is_instance_valid(b) and not b.get_meta("pool") and not b.get_meta("post", false) and Tower.flat_dist(b.position, gi.position) < 3.2:
					hop(b)
			gi.set_pose("girl_cheer", 1.2)
			await _secs(2.6)
			if gi.strolls != mine or not at_leisure():
				return
		"nap":
			# it is a warm step, and there is nothing on
			s.set_pose("seal_sleep", randf_range(9.0, 16.0))
			return
		_:
			return
	await _home()

func _scope(at: Vector3) -> bool:
	var gi := g.girl
	_look(gi, at)
	_look(g.seal, at)
	var mine := gi.strolls
	await _secs(0.4)
	if gi.strolls != mine:
		return false
	gi.set_pose("girl_scope", 4.6)
	await _secs(2.4)
	if gi.strolls != mine:
		return false
	if randf() < 0.5:
		g.seal.set_pose("seal_cheer", 1.4)
	await _secs(2.6)
	return gi.strolls == mine and at_leisure()

# ---------- the others ----------
# The Navigator has a look at things from here and there, with her charts, Pell walks up and down his dock, and Pim is everywhere
func _others(delta: float) -> void:
	_potter(g.navigator, [g.NAV_AT, Vector3(0.8, g.KEEPER_HOME.y, 4.0), MapData.DOOR + Vector3(-1.9, 0, 0.9), MapData.STATION + Vector3(-1.9, 0, 2.6)], delta, false)
	if g.pim and g.pim.pose == "":
		_potter(g.pim, [g.PIM_AT, Vector3(-2.4, g.KEEPER_HOME.y, 2.6), g.DOCK + Vector3(0.6, 0, 0.7), MapData.STATION + Vector3(-1.4, 0, 1.9), MapData.DOOR + Vector3(0.9, 0, 1.0), g.GIRL_HOME + Vector3(-0.9, 0, -0.3)], delta, false, 2.5, 7.0)
	_potter(g.diver, [g.PELL_AT, g.PELL_AT + Vector3(-0.5, 0, -1.2), g.PELL_AT + Vector3(1.3, 0, -1.3)], delta, true)

func _potter(n: Puppet, spots: Array, delta: float, straight: bool, v := 1.5, most := 30.0) -> void:
	if n == null or not n.visible or n.once_t > 0.0:
		return
	var way: PackedVector3Array = n.get_meta("way", PackedVector3Array())
	if not way.is_empty():
		n.pose = ""
		if _step(n, way[0], delta * v):
			way.remove_at(0)
			n.set_meta("way", way)
			n.set_meta("rest", randf_range(most * 0.4, most))
		return
	var rest: float = n.get_meta("rest", randf_range(most * 0.2, most * 0.7)) - delta
	n.set_meta("rest", rest)
	if rest <= 0.0:
		var to: Vector3 = spots.filter(func(q): return Tower.flat_dist(q, n.position) > 0.8).pick_random()
		n.set_meta("way", PackedVector3Array([to]) if straight else g.road_route(n.position, to))

# ---------- the pets ----------
# pleased to see somebody
func hop(b: Puppet) -> void:
	if b.can("happy"):
		b.play_once("happy")
	elif b.can("cheer"):
		b.play_once("cheer")
	else:
		var tw := b.create_tween()
		for h in [0.45, 0.25]:
			tw.tween_property(b, "alt", h, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw.tween_property(b, "alt", 0.0, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)

func _pets(delta: float) -> void:
	if is_instance_valid(along) and not g.girl.strolling:
		# she has been called away, and it goes home by itself
		along.set_meta("way", g.road_route(along.position, along.get_meta("home")))
		along = null
	for b in g.pet_nodes:
		if not is_instance_valid(b) or b.get_meta("post", false) or b.once_t > 0.0:
			continue
		var pool: bool = b.get_meta("pool")
		var way: PackedVector3Array = b.get_meta("way", PackedVector3Array())
		if not way.is_empty():
			# out with the girl, or on the way back
			if _step(b, way[0], delta * 2.2):
				way.remove_at(0)
				b.set_meta("way", way)
				b.set_meta("tgt", b.position)
				b.set_meta("rest", 3.0)
			continue
		if b == along:
			continue
		var rest: float = b.get_meta("rest", randf_range(0.0, 4.0)) - delta
		b.set_meta("rest", rest)
		if rest > 0.0:
			continue
		if _step(b, b.get_meta("tgt"), delta * (0.5 if pool else 0.95)):
			b.set_meta("rest", randf_range(0.4, 2.5) if pool else randf_range(2.5, 10.0))
			b.set_meta("tgt", spot(b, pool))

# somewhere to go with as much room round it as there is: away from where the others stand and where they are going
func spot(b: Puppet, pool: bool) -> Vector3:
	var home: Vector3 = b.get_meta("home")
	var enough := 0.40 if pool else 1.05
	var best := home
	var most := -1.0
	for i in 24:
		# (not further to the right than this: there the steps to the dock begin)
		var at := home + (Vector3(randf_range(-0.7, 0.7), 0, randf_range(-0.28, 0.42)) if pool else Vector3(randf_range(-3.6, 0.7), 0, randf_range(-0.55, 1.25)))
		var room := 9.0
		for o in g.pet_nodes:
			if o != b and is_instance_valid(o):
				room = minf(room, minf(Tower.flat_dist(o.position, at), Tower.flat_dist(o.get_meta("tgt"), at)))
		if not pool:
			for w in [g.keeper, g.girl, g.seal]:
				room = minf(room, Tower.flat_dist(w.position, at))
		if room > most:
			most = room
			best = at
		if most > enough:
			break
	return best

func _step(b: Puppet, to: Vector3, far: float) -> bool:
	var mv := to - b.position
	if mv.length() <= far:
		b.position = to
		return true
	b.position += mv.normalized() * far
	b.set_flip(mv.x > 0)
	return false
