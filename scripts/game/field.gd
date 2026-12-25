class_name Field
extends RefCounted
# What the later defences (see Arms) leave out on the roads: slippery weed, spilt herring, lobster pots, barrels on their way
# down to the sea, tin crabs, and lines of light that go on burning. The Director ticks it, and clears it when the night is over.

var d: Director
var fx: Fx
var world: World
var slicks: Array = []           # [{pos, r, t, slip, dmg, node}]
var pots: Array = []             # [{pos, node, tw, hold, dmg, sprung, two}]
var barrels: Array = []          # [{lane, d, end, node, dmg, keep, hit, oil}]
var crabs: Array = []            # [{node, tw, lane, d, post, hp, most, ...}]
var lines: Array = []            # [{a, b, t, dps, node}]
var look := 0.0
var bite := 0.0

const ROLL := 7.5                # how fast a barrel goes, in metres a second
const TREAD := 0.62              # how close something has to come to a pot
const REACH := 0.85              # how close something has to come to a tin crab before it is in the way

func _init(dir: Director) -> void:
	d = dir
	fx = dir.fx
	world = dir.world

func tick(delta: float) -> void:
	for s in slicks.duplicate():
		s.t -= delta
		if s.t < 0.8:
			s.node.scale = Vector3.ONE * s.r * maxf(0.05, s.t / 0.8)
		if s.t <= 0.0:
			slicks.erase(s)
			s.node.queue_free()
	for b in barrels.duplicate():
		_roll(b, delta)
	for c in crabs.duplicate():
		_crab(c, delta)
	for l in lines.duplicate():
		l.t -= delta
		if l.t <= 0.0:
			lines.erase(l)
	look -= delta
	if look <= 0.0:
		look = 0.1
		_pots()
	bite -= delta
	if bite <= 0.0:
		bite = 0.3
		for s in slicks:
			if s.dmg > 0.0:
				for e in d.around(s.pos, s.r):
					if e.low_down() and not e.ship:
						e.hurt(s.dmg * 0.3, "kelp")
		for l in lines:
			for e in on_line(l.a, l.b, 0.8):
				e.hurt(l.dps * 0.3, "lance")

func clear() -> void:
	for l in [slicks, pots, barrels, crabs]:
		for q in l:
			if is_instance_valid(q.node):
				q.node.queue_free()
		l.clear()
	lines.clear()

# a defence has been sold: what it had out goes with it
func lose(tw: Tower) -> void:
	for l in [pots, crabs]:
		for q in l.duplicate():
			if q.tw == tw:
				l.erase(q)
				if is_instance_valid(q.node):
					q.node.queue_free()

# the height of whatever is on top there: the road, or the sea
func top_at(p: Vector3) -> float:
	return maxf(p.y, world.tide)

# ---------- weed and herring ----------
func slick(at: Vector3, r: float, secs: float, slip: float, dmg: float, model := "kelp_patch") -> void:
	for s in slicks:
		if Tower.flat_dist(s.pos, at) < minf(s.r, r) * 0.45:
			# more on top of what is there already
			s.t = maxf(s.t, secs)
			s.slip = maxf(s.slip, slip)
			s.dmg = maxf(s.dmg, dmg)
			s.r = maxf(s.r, r)
			s.node.scale = Vector3.ONE * s.r
			return
	var n := ModelLib.make(model)
	n.position = Vector3(at.x, top_at(at) + 0.03, at.z)
	n.rotation.y = randf() * TAU
	n.scale = Vector3.ONE * 0.1
	world.fx_root.add_child(n)
	n.create_tween().tween_property(n, "scale", Vector3.ONE * r, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	slicks.append({"pos": n.position, "r": r, "t": secs, "slip": slip, "dmg": dmg, "node": n})

# how fast something can go where it is standing: 1 on dry ground
func grip(e: Enemy) -> float:
	var k := 1.0
	if d.patience < 0.5:
		return 1.0
	for s in slicks:
		if Tower.flat_dist(s.pos, e.position) < s.r + e.girth * 0.4:
			k = minf(k, 1.0 - s.slip * (0.4 if e.heavy or e.tall or e.kind in Enemy.BOSSES else 1.0))
	return k

func slippery(at: Vector3, r: float) -> bool:
	return slicks.any(func(s): return s.t > 1.2 and Tower.flat_dist(s.pos, at) < (s.r + r) * 0.55)

# ---------- lobster pots ----------
func pots_of(tw: Tower) -> int:
	return pots.filter(func(p): return p.tw == tw).size()

# somewhere on a road that is open, within reach, with no pot on it yet
func pot_spot(tw: Tower) -> Vector3:
	var best := Vector3.INF
	var bv := -INF
	for i in 18:
		var l := near_lane(tw, true)
		if l.is_empty():
			return Vector3.INF
		var p: Vector3 = world.lane_point(l.lane, l.at + randf_range(-1.0, 1.0) * tw.range_now()).pos
		if Tower.flat_dist(p, tw.position) > tw.range_now():
			continue
		var v := randf() * 2.0
		for q in pots:
			var far := Tower.flat_dist(q.pos, p)
			if far < 1.3:
				v -= 100.0
			v += minf(far, 4.0) * 0.3
		if v > bv and v > -50.0:
			bv = v
			best = p
	return best

func pot(tw, at: Vector3, hold: float, dmg: float, sprung: bool, two: bool) -> void:
	if not is_instance_valid(tw) or tw.is_queued_for_deletion() or d.phase != "night":
		return
	var n := ModelLib.make("lobster_pot")
	n.position = Vector3(at.x, top_at(at) + 0.01, at.z)
	n.rotation.y = randf() * TAU
	n.scale = Vector3.ONE * 1.2
	world.fx_root.add_child(n)
	if world.tide > at.y + 0.05:
		fx.splash(n.position)
	else:
		fx.puff(n.position, Color(0.75, 0.68, 0.55, 0.6), 6, 0.5)
	pots.append({"pos": n.position, "node": n, "tw": tw, "hold": hold, "dmg": dmg, "sprung": sprung, "two": two})

func _pots() -> void:
	for p in pots.duplicate():
		for e in d.enemies:
			if not is_instance_valid(e) or e.dead or not e.visible or not e.low_down() or e.ship or e.held > 0.0 or e.hoist > 0.0 or e.kind == "squid":
				continue
			if e.ways and e.ways.under > 0.0:
				continue
			if Tower.flat_dist(e.global_position, p.pos) < TREAD + e.girth * 0.6:
				_shut(p, e)
				break

func _shut(p: Dictionary, e: Enemy) -> void:
	pots.erase(p)
	p.node.queue_free()
	Audio.at(e.position).sfx("clatter", 0.7, 1.3)
	fx.text(p.pos + Vector3(0, 1.0, 0), "caught", Color(1.0, 0.88, 0.6), 20)
	fx.sparks(p.pos + Vector3(0, 0.3, 0), Color(1.0, 0.85, 0.5))
	d.stats.potted = int(d.stats.get("potted", 0)) + 1
	var got: Array = [e]
	if p.two:
		for o in d.around(p.pos, 2.0):
			if o != e and o.low_down() and not o.ship and o.held <= 0.0:
				got.append(o)
				break
	if p.sprung:
		fx.ring(p.pos, 2.0, Color(1.0, 0.86, 0.55, 0.9), 0.35)
		for o in d.around(p.pos, 2.0):
			if not o in got and o.low_down() and not o.sunk:
				o.hurt(p.dmg, "pots")
	for o in got:
		o.net(p.hold, false, "lobster_pot")
		o.hurt(p.dmg, "pots")

# ---------- barrels ----------
func roll(tw: Tower, e: Enemy, far: float, dmg: float, keep: float, oil: bool) -> void:
	var from := nearest_on(e.lane, tw.position)
	var n := ModelLib.make("rolling_barrel")
	world.fx_root.add_child(n)
	# it starts a little up the road from what it is meant for, wherever that is
	var start := maxf(from + 0.6, minf(e.dist + 3.0, from + tw.range_now()))
	n.position = tw._muzzle()
	n.scale = Vector3.ONE * 1.15
	barrels.append({"lane": e.lane, "d": start, "end": maxf(0.0, start - far), "node": n, "dmg": dmg, "keep": keep, "hit": {}, "oil": oil, "fly": 0.35, "from": n.position, "turn": 0.0, "side": e.lateral * 0.5})

func _roll(b: Dictionary, delta: float) -> void:
	var lp := world.lane_point(b.lane, b.d)
	var side := Vector3(-lp.dir.z, 0, lp.dir.x).normalized()
	var at: Vector3 = lp.pos + side * float(b.side)
	at.y = top_at(at) + 0.25
	b.turn += delta * ROLL / 0.28
	if b.fly > 0.0:
		b.fly -= delta
		var k := clampf(1.0 - float(b.fly) / 0.35, 0.0, 1.0)
		b.node.position = (b.from as Vector3).lerp(at, k) + Vector3(0, 0.7 * 4.0 * k * (1.0 - k), 0)
		if b.fly <= 0.0:
			Audio.at(at).sfx("thud", 0.4, 1.4)
	else:
		b.d -= delta * ROLL
		b.node.position = at + Vector3(0, absf(sin(b.turn * 0.5)) * 0.05, 0)
		if randf() < delta * 9.0:
			if world.tide > lp.pos.y + 0.05:
				fx.splash(at)
			else:
				fx.puff(at - Vector3(0, 0.2, 0), Color(0.75, 0.68, 0.55, 0.5), 3, 0.4)
		for e in d.around(at, 0.55):
			if b.hit.has(e.get_instance_id()) or not e.low_down() or e.sunk:
				continue
			b.hit[e.get_instance_id()] = true
			e.hurt(b.dmg * (1.6 if e.ship else 1.0), "barrel")
			b.dmg *= b.keep
			d.stats.bowled = int(d.stats.get("bowled", 0)) + 1
			fx.sparks(at + Vector3(0, 0.2, 0), Color(1.0, 0.85, 0.5))
			Audio.at(at).sfx("thud", 0.5, 1.6)
			if is_instance_valid(e) and not e.dead:
				e.shove(0.8, 0.0, false)
	b.node.basis = Basis(Vector3.UP, atan2(lp.dir.x, lp.dir.z)) * Basis(Vector3.RIGHT, -b.turn) * Basis.from_scale(Vector3.ONE * 1.15)
	if b.d <= b.end:
		barrels.erase(b)
		b.node.queue_free()
		Audio.at(b.node.position).sfx("clatter", 0.6)
		fx.puff(at, Color(0.60, 0.45, 0.28, 0.9), 12, 0.8)
		fx.sparks(at, Color(1.0, 0.85, 0.5))
		if b.oil:
			slick(at - Vector3(0, 0.25, 0), 2.1, 6.0, 0.45, 0.0, "herring_patch")

# ---------- tin crabs ----------
func crabs_of(tw: Tower) -> Array:
	return crabs.filter(func(c): return c.tw == tw)

# the way creatures come that passes nearest to a defence: which road, and how far along it. Of several, whichever is busiest
func near_lane(tw: Tower, any := false) -> Dictionary:
	var best := {}
	var bv := INF
	for k in world.lanes:
		if world.lanes[k].get("ship", false) or not world.lane_open(k, d.low):
			continue
		if not any and world.lanes[k].rule == "boats":
			continue
		var at := nearest_on(k, tw.position)
		var p: Vector3 = world.lane_point(k, at).pos
		var far := Tower.flat_dist(p, tw.position)
		if far > tw.range_now():
			continue
		var busy: int = d.enemies.filter(func(e): return is_instance_valid(e) and e.lane == k and not e.fly and e.dist < at + 2.0).size()
		# (rather a road that is always open than one the tide shuts)
		var v := far - mini(busy, 6) * 1.5 - (1.5 if world.lanes[k].rule == "always" else 0.0) + (randf() * 3.0 if any else 0.0)
		if v < bv:
			bv = v
			best = {"lane": k, "at": at, "busy": busy}
	return best

func nearest_on(k: String, p: Vector3) -> float:
	var l: Dictionary = world.lanes[k]
	var best := 0.0
	var bd := INF
	for i in l.pts.size():
		var far := Tower.flat_dist(l.pts[i], p)
		if far < bd:
			bd = far
			best = l.cum[i]
	return best

func tin_crab(tw: Tower, hp: float, dps: float, burst: float) -> bool:
	var l := near_lane(tw)
	if l.is_empty():
		return false
	var post: float = l.at - 0.4 - 1.5 * (crabs_of(tw).size() % 3)
	var p: Vector3 = world.lane_point(l.lane, post).pos
	if p.y < world.tide - 0.05:
		return false
	var n := Puppet.new()
	world.units.add_child(n)
	n.setup(world, "tincrab", 0.5, 0.5)
	n.face_moves = true
	n.face_idle = false
	n.position = tw.position + Vector3(0, 0.5, 0.9)
	crabs.append({"node": n, "tw": tw, "lane": l.lane, "d": post, "post": post, "hp": hp, "most": hp, "dps": dps, "burst": burst, "out": 0.0, "from": n.position, "side": randf_range(-0.35, 0.35), "hit": 0.0, "idle": 0.0})
	return true

func _crab(c: Dictionary, delta: float) -> void:
	var n: Puppet = c.node
	var lp := world.lane_point(c.lane, c.d)
	var side := Vector3(-lp.dir.z, 0, lp.dir.x).normalized()
	var at: Vector3 = lp.pos + side * float(c.side)
	if c.out < 1.0:
		# down the ramp and across to its place
		c.out = minf(1.0, c.out + delta * 1.6 / maxf(0.5, Tower.flat_dist(c.from, at)))
		var q: Vector3 = (c.from as Vector3).lerp(at, c.out)
		q.y = maxf(world.ground_y(q.x, q.z), at.y) if c.out > 0.25 else lerpf(c.from.y, maxf(world.ground_y(q.x, q.z), at.y), c.out * 4.0)
		n.position = q
		n.hold_pose = "walk"
		return
	if world.tide > at.y + 0.30:
		# the tide has come in over it
		_breaks(c)
		return
	# who is in front of it, and who has walked into it
	var foe: Enemy = null
	var best := INF
	var hurt := 0.0
	var held_up := 0
	for e in d.enemies:
		if not is_instance_valid(e) or e.dead or not e.can_be_stopped():
			continue
		var far: float = Tower.flat_dist(e.position, n.position) - e.girth * 0.5
		if far > 3.4 or e.remaining() < world.lanes[c.lane].len - float(c.d) - 1.2:
			continue
		if far < REACH and held_up < 3:
			held_up += 1
			e.fight = 0.2
			hurt += (7.0 + 7.0 * float(G.ENEMIES[e.kind].pts)) * d.tough * (3.0 if e.ram_run > 0.0 else 1.0)
		if far < best:
			best = far
			foe = e
	if foe and best > REACH * 0.8:
		# out to meet it, but never far from its post
		c.d = clampf(c.d + signf(foe.dist - c.d if foe.lane == c.lane else -1.0) * delta * 1.3, c.post - 2.2, c.post + 1.2)
	elif foe == null:
		c.d = move_toward(c.d, c.post, delta * 1.0)
		c.hp = minf(c.most, c.hp + c.most * 0.05 * delta)
		c.idle += delta
		if c.idle > 1.5 and is_instance_valid(c.tw):
			# nobody comes this way: over to the road that they are on
			c.idle = 0.0
			var l := near_lane(c.tw)
			if not l.is_empty() and l.lane != c.lane and int(l.busy) > 0 and world.lane_point(l.lane, l.at).pos.y > world.tide:
				c.lane = l.lane
				c.post = l.at - 0.4 - 1.5 * (crabs_of(c.tw).find(c) % 3)
				c.d = c.post
				c.from = n.position
				c.out = 0.0
				return
	n.position = at
	n.hold_pose = "fight" if foe and best <= REACH else ""
	if foe:
		n.yaw_target = atan2(foe.position.x - at.x, foe.position.z - at.z)
		n.yaw = lerp_angle(n.yaw, n.yaw_target, 1.0 - exp(-8.0 * delta))
	if foe and best <= REACH:
		c.hit -= delta
		if c.hit <= 0.0:
			c.hit = 0.4
			foe.hurt(c.dps * 0.4, "tin")
			fx.sparks(foe.hit_point(), Color(1.0, 0.85, 0.5))
			Audio.at(foe.position).sfx("clatter", 0.25, 1.8)
	if hurt > 0.0:
		c.hp -= hurt * delta
		n.set_param("flash", 0.10 + 0.10 * sin(d.night_time * 24.0))
		if c.hp <= 0.0:
			_breaks(c)
	else:
		n.set_param("flash", 0.0)

func _breaks(c: Dictionary) -> void:
	crabs.erase(c)
	var at: Vector3 = c.node.position
	c.node.queue_free()
	d.stats.tins = int(d.stats.get("tins", 0)) + 1
	fx.sparks(at + Vector3(0, 0.3, 0), Color(1.0, 0.8, 0.45))
	fx.puff(at + Vector3(0, 0.3, 0), Color(0.75, 0.55, 0.40, 0.8), 10, 0.6)
	Audio.at(at).sfx("clatter")
	if c.burst > 0.0:
		fx.ring(at, 2.2, Color(1.0, 0.8, 0.45, 1.0), 0.4)
		world.flash_light(at + Vector3(0, 0.6, 0), 6.0, 4.0, Color(1.0, 0.75, 0.4), 0.3)
		for e in d.around(at, 2.2):
			if e.low_down() and not e.sunk:
				e.hurt(c.burst, "tin")
				if is_instance_valid(e) and not e.dead:
					e.stagger(0.7)

# ---------- lines of light ----------
func on_line(a: Vector3, b: Vector3, wide: float) -> Array:
	var p := Vector2(a.x, a.z)
	var v := Vector2(b.x - a.x, b.z - a.z)
	var len2 := maxf(v.length_squared(), 0.01)
	var out: Array = []
	for e in d.enemies:
		if not is_instance_valid(e) or e.dead or not e.visible or e.sunk:
			continue
		var q := Vector2(e.global_position.x, e.global_position.z)
		var k := clampf((q - p).dot(v) / len2, 0.0, 1.0)
		if q.distance_to(p + v * k) < wide + e.girth * 0.6:
			out.append(e)
	return out

func line(a: Vector3, b: Vector3, secs: float, dps: float) -> void:
	lines.append({"a": a, "b": b, "t": secs, "dps": dps})
	fx.beam(a, b, Color(1.0, 0.82, 0.45, 0.55), 0.10, secs)

# ---------- fireflies ----------
# whoever they were on has fallen: on they go to the next
func fly_on(e: Enemy) -> void:
	var b: Dictionary = e.bugs
	e.bugs = {}
	if b.is_empty() or not is_instance_valid(b.tw):
		return
	var n := 2 if b.tw.master == "queen" else 1
	for o in d.around(e.global_position, 4.6):
		if n <= 0:
			break
		if o != e and o.bugs.is_empty() and o.fuse <= 0.0:
			n -= 1
			fx.flies(e.hit_point(), o, func(q): q.settle(b.tw, b.dps, b.last))
			d.stats.flown = int(d.stats.get("flown", 0)) + 1
