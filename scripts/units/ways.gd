class_name Ways
extends RefCounted
# What the creatures of days 81 to 120 do besides coming for the light. Each one has a trick of its own and something that answers it.
# An Enemy asks its Ways: act() before it moves (true = it stands still), takes() before it is hurt, sail() instead of moving when it
# keeps to the water, and so on. Everything older than day 81 has none.

const KINDS := ["sealserpent", "jestercrab", "pipecroc", "kingfisher", "bellowfish", "treelobster", "drillmole", "waxseal", "inkwell", "lacemoth", "wickrat",
	"brollybat", "whistlebird", "cloudram", "cook", "raiddiver", "pursebeast", "spikemine",
	"whale", "puppeteer", "walkingtree", "organfish", "serpent", "moonammonite", "galebird", "lionship", "liondeck", "steamer", "falselight"]
# bosses that lose something as they are beaten: the parts, in the order they go
const COATS := {"whale": ["ice1", "ice2", "ice3"], "serpent": ["net1", "net2", "net3"], "moonammonite": ["lamp0", "lamp1", "lamp2", "ring_c"], "falselight": ["coat1", "coat2", "coat3"],
	"treelobster": ["jar0", "jar1", "jar2", "jar3"]}
# where the ones that stay in the water stop
const POSTS := {"whale": [Vector3(-20.0, 0, 12.0)], "serpent": [Vector3(-21.0, 0, 12.0), Vector3(19.0, 0, 16.0)], "steamer": [Vector3(18.4, 0, 16.0)]}

# poses with a beginning and an end: they take just as long as it stands there. The others go round and round
const WHOLE := ["spit", "press", "snuff", "call", "slam", "ram", "roar", "lash", "drop", "pull", "throw"]

var e: Enemy
var d: Director
var cd := 0.0                # until it does its trick again
var cd2 := 0.0
var busy := 0.0              # standing still to do it
var due := -1.0
var todo := Callable()
var coats := 0
var all_coats := 0
var full := 0                # brass a Purse Beast has swallowed
var stolen: Array = []       # lanterns a Wick Thief has the wicks of
var pace := 1.0               # how much of its own speed it is going at
var dancers: Array = []      # the crabs on the puppeteer's strings
var dances := 0
var under := 0.0             # a Drill Mole below the ground
var open := false            # an umbrella; a crew looking up at their own magnet
var flip_t := 0.0
var post := 0                # which of its places in the water it is making for
var moving := 0.0            # going down here, to come up there
var done := {}               # defences it has dealt with already
var dives := 0

static func of(k: String, en: Enemy, dr: Director) -> Ways:
	if not k in KINDS:
		return null
	var w := Ways.new()
	w.e = en
	w.d = dr
	w.cd = {"whale": 6.0, "puppeteer": 0.4, "walkingtree": 7.0, "organfish": 3.0, "serpent": 6.0, "moonammonite": 6.0, "galebird": 7.0, "lionship": 2.0, "liondeck": 3.0, "steamer": 5.0, "falselight": 8.0}.get(k, randf_range(1.5, 3.5))
	w.cd2 = {"whale": 13.0, "serpent": 11.0, "falselight": 14.0, "lionship": 9.0, "liondeck": 12.0, "steamer": 16.0, "walkingtree": 0.0}.get(k, 4.0)
	en.over_lane = en.over_lane or k in ["bellowfish", "galebird", "lionship"]
	en.high = {"lionship": 5.0, "bellowfish": 3.2, "galebird": 4.6}.get(k, en.high)
	w.coats = COATS.get(k, []).size()
	w.all_coats = w.coats
	return w

# once it is standing in the world
func begin() -> void:
	match e.kind:
		"whale", "serpent", "steamer":
			e.anchor_d = near_on_lane(POSTS[e.kind][0])
		"walkingtree":
			e.heavy = true
			e.tall = true
		"falselight", "puppeteer", "moonammonite", "organfish":
			e.tall = true
	if e.kind == "serpent":
		for n in ["amber_n", "amber_h", "amber_k", "lamplit"]:
			e._lose_part(n)

# how far along its lane the nearest point to a place is
func near_on_lane(at: Vector3) -> float:
	var l: Dictionary = e.world.lanes[e.lane]
	var best := INF
	var where := 0.0
	for i in l.pts.size():
		var far := Tower.flat_dist(l.pts[i], at)
		if far < best:
			best = far
			where = l.cum[i]
	return where

func _nearest(r: float, test := Callable(), from := Vector3.INF) -> Tower:
	var at := e.position if from == Vector3.INF else from
	var best: Tower = null
	var bd := r
	for tw in d.towers.values():
		var far := Tower.flat_dist(tw.position, at)
		if far < bd and not tw.is_queued_for_deletion() and (not test.is_valid() or test.call(tw)):
			bd = far
			best = tw
	return best

func _some(r: float, n: int) -> Array:
	var list: Array = d.towers.values().filter(func(tw): return not tw.is_queued_for_deletion() and Tower.flat_dist(tw.position, e.position) < r)
	list.sort_custom(func(a, b): return Tower.flat_dist(a.position, e.position) < Tower.flat_dist(b.position, e.position))
	return list.slice(0, n)

func _stand(pose: String, secs: float, when: float, then: Callable) -> void:
	busy = secs
	due = when
	todo = then
	if pose in WHOLE:
		e.pup.act(pose, secs)
	else:
		e.pup.hold_pose = pose

func _standing(delta: float) -> bool:
	if busy <= 0.0:
		return false
	busy -= delta
	if due > 0.0:
		due -= delta
		if due <= 0.0 and todo.is_valid():
			todo.call()
	if busy <= 0.0:
		e.pup.hold_pose = ""
		todo = Callable()
	return true

# a bell or a wave has caught it while it was at something
func staggered() -> void:
	if busy > 0.0 and e.kind in ["pipecroc", "inkwell", "waxseal", "sealserpent", "wickrat"]:
		busy = 0.0
		due = -1.0
		todo = Callable()
		e.pup.hold_pose = ""
		cd = maxf(cd, 3.0)
	if e.kind == "raiddiver":
		e.let_go()
	if e.kind == "drillmole" and under > 0.0:
		_up()

# caught in a net. True if that is all the net does to it
func netted(secs: float) -> bool:
	if e.kind == "walkingtree":
		# it will not step over one
		if flip_t <= 0.0:
			flip_t = 8.0
			e.still_for = minf(2.4, 0.6 + secs)
			d.fx.text(e.hit_point() + Vector3(0, 1.4, 0), "it will not step over a net", Color(0.86, 0.94, 0.72), 22)
		return true
	if e.kind == "raiddiver":
		e.let_go()
	return false

func say(s: String, c := Color(0.8, 0.8, 0.9), size := 18) -> void:
	d.fx.text(e.hit_point() + Vector3(0, 0.8, 0), s, c, size)

var said_ms := 0
func say_now_and_then(s: String, c := Color(0.8, 0.8, 0.9)) -> void:
	if Time.get_ticks_msec() < said_ms:
		return
	said_ms = Time.get_ticks_msec() + 1300
	say(s, c)

# ---------- before it moves ----------
func act(delta: float) -> bool:
	if e.still_for > 0.0:
		e.still_for -= delta
		return true
	if _standing(delta):
		return true
	cd -= delta
	cd2 -= delta
	flip_t = maxf(0.0, flip_t - delta)
	match e.kind:
		"sealserpent":
			# breath like the inside of an ice house
			if cd <= 0.0 and e.in_water < 0.12:
				var tw := _nearest(4.6, func(q): return q.disabled <= 0.0 and q.burning <= 0.0)
				cd = 0.4
				if tw:
					cd = 7.5
					_face(tw.position)
					_stand("bite", 1.3, 0.7, func(): _freeze(tw, 3.6))
		"jestercrab":
			if flip_t > 0.0 and absf(e.lateral) < 1.3:
				e.lateral = clampf(e.lateral + dives * delta * 3.2, -1.3, 1.3)
		"pipecroc":
			if cd <= 0.0 and e.in_water < 0.12:
				cd = 9.0
				_stand("play", 2.4, 0.5, _tune)
		"inkwell":
			if cd <= 0.0:
				var tw := _nearest(7.0, func(q): return q.inked <= 0.0 and q.disabled <= 0.0)
				cd = 0.4
				if tw:
					cd = 6.0
					_face(tw.position)
					_stand("spit", 1.1, 0.55, func(): _ink(tw))
		"waxseal":
			if cd <= 0.0 and dives < 3:
				var tw := _nearest(3.1, func(q): return q.sealed <= 0.0 and not done.has(int(q.pad.index)))
				cd = 0.3
				if tw:
					cd = 5.0
					dives += 1
					done[int(tw.pad.index)] = true
					_face(tw.position)
					_stand("press", 1.15, 0.78, func(): if is_instance_valid(tw): tw.seal(14.0); d.stats.sealed = int(d.stats.get("sealed", 0)) + 1; d.sealed.emit(tw); d.fx.ring(tw.position, 2.0, Color(0.75, 0.10, 0.16, 1.0), 0.4); Audio.at(e.position).sfx("thud", 0.7))
		"wickrat":
			if stolen.size() < 5:
				for l in e.world.lanterns:
					if l.get("on", true) and not l.get("snuffed", false) and int(l.zone) != 0 and Tower.flat_dist(l.pos, e.position) < 1.9:
						stolen.append(l)
						_stand("snuff", 0.55, 0.30, func(): d.snuff_lantern(l))
						return true
		"cook":
			if cd <= 0.0:
				var tw := _nearest(3.4, func(q): return q.can_burn())
				cd = 0.25
				if tw:
					cd = 2.8
					_face(tw.position)
					_stand("throw", 0.8, 0.44, func(): if is_instance_valid(tw): d.throw_fire(e, tw))
		"raiddiver":
			return _hook(delta)
		"drillmole":
			_dig(delta)
		"kingfisher":
			if e.low and e.pup.hold_pose != "fly":
				e.pup.hold_pose = "fly"
		"bellowfish":
			if cd <= 0.0:
				cd = 6.5
				e.pup.play_once("hum")
				_puffs()
		"lacemoth":
			if cd <= 0.0:
				cd = 4.6
				_lace()
		"brollybat":
			if cd <= 0.0:
				open = not open
				cd = 3.4 if open else 2.0
				e.pup.hold_pose = "idle" if open else "fly"
		"whistlebird":
			if cd <= 0.0:
				cd = 8.5
				_stand("blow", 1.4, 0.5, _whistle)
		"cloudram":
			pass
		"spikemine":
			if e._reaches_defence():
				return true
		"puppeteer":
			return _puppets()
		"walkingtree":
			return _tree()
		"organfish":
			return _organ()
		"moonammonite":
			if cd <= 0.0 and coats > 0:
				cd = 13.0
				_stand("pull", 2.2, 1.3, func(): d.call_tide(e))
				return true
		"falselight":
			return _false_light()
	return busy > 0.0

func _face(at: Vector3) -> void:
	var v := at - e.position
	var way := atan2(v.x, v.z)
	if e.kind in Enemy.AFLOAT or e.kind == "lionship":
		# side on at the least: they are too good to be looked at from behind
		way = clampf(wrapf(way, -PI, PI), -1.45, 1.45)
	e.pup.yaw_target = way
	e.pup.still_t = 0.0

# ---------- before it is hurt ----------
func takes(amount: float, src: String) -> float:
	var light := src in Enemy.LIGHT
	match e.kind:
		"sealserpent":
			if light or src in ["flare", "kettle"]:
				return amount * 1.45
			if src == "ice":
				say_now_and_then("it likes that", Color(0.75, 0.92, 1.0))
				return amount * 0.3
		"jestercrab":
			if src in ["harpoon", "mortar", "watch", "sling", "ice", "thunder", "barrel"] and cd2 <= 0.0 and e.stun <= 0.0 and e.held <= 0.0:
				cd2 = 1.7
				flip_t = 0.35
				dives = 1 if e.lateral < 0.0 else -1
				e.pup.play_once("hop")
				say("hop", Color(1.0, 0.86, 0.62))
				return 0.0
		"brollybat":
			if open and not light and not src in ["bell", "flare", "storm", "burst", "kettle", "rod", "horn", "clock", "crane"]:
				say_now_and_then("runs off it")
				return amount * 0.2
		"cloudram":
			if src in ["storm", "rod"]:
				e.hp = minf(e.maxhp, e.hp + e.maxhp * 0.10)
				say("thunder suits it", Color(0.75, 0.85, 1.0))
				return 0.0
			if not light and src in ["harpoon", "bell", "watch", "mortar", "net", "wave", "crane", "kites"] and cd <= 0.0:
				var tw := _nearest(15.0, func(q): return q.kind == src and q.disabled <= 0.0)
				if tw:
					cd = 3.6
					e.pup.play_once("butt")
					d.fx.ray(e.hit_point() + Vector3(0, 0.6, 0), tw.top(), Color(0.72, 0.80, 1.0, 0.9), 0.35)
					e.world.flash_light(e.hit_point(), 8.0, 6.0, Color(0.7, 0.8, 1.0), 0.25)
					tw.stun(1.7)
					d.stats.shocked = int(d.stats.get("shocked", 0)) + 1
					Audio.at(e.position).sfx("shatter", 0.6)
		"drillmole":
			if under > 0.0 and src in ["bell", "flare", "horn"]:
				_up()
		"whale":
			if coats > 0 and light:
				say_now_and_then("only shines on the ice", Color(0.75, 0.92, 1.0))
				return amount * 0.35
			if coats > 0 and src == "ice":
				return amount * 0.25
			if coats > 0 and src == "kettle":
				return amount * 2.0
		"puppeteer":
			if _dancing():
				say_now_and_then("not while they dance", Color(0.92, 0.80, 1.0))
				return amount * 0.04
		"walkingtree":
			if src == "bell":
				return amount * 0.5
		"organfish":
			if open:
				return amount * 1.6
		"galebird":
			if src == "bell":
				_hears_bell()
				return amount * 3.0
		"moonammonite":
			return amount * (1.0 - 0.11 * coats)
		"steamer":
			if open:
				return amount * 1.6
			if src in ["harpoon", "mortar", "net", "thunder", "tin"]:
				say_now_and_then("sticks to the magnet", Color(1.0, 0.75, 0.55))
				return amount * 0.55
		"serpent":
			if moving > 0.0:
				return 0.0
		"falselight":
			if coats == 3 and light:
				say_now_and_then("the light goes in and stays in", Color(1.0, 0.86, 0.55))
				return amount * 0.12
			if coats == 2 and not light:
				say_now_and_then("only light gets into the cracks", Color(0.85, 0.75, 1.0))
				return amount * 0.30
			if coats == 1:
				return amount * 0.75
			if coats == 0:
				return amount * 1.35
	return amount

# after it has been hurt: pieces come off
func hurt_now() -> void:
	if coats > 0 and e.hp > 0.0:
		var step := 1.0 / float(all_coats + 1)
		if e.hp < e.maxhp * step * coats:
			var n: String = COATS[e.kind][all_coats - coats]
			coats -= 1
			e._lose_part(n)
			if e.kind == "treelobster":
				_bottle()
			else:
				d.coat_off(e, coats)
				if e.kind == "whale" and coats == 0:
					e._lose_part("chains")
				if e.kind == "serpent":
					var dark: String = ["night_k", "night_h", "night_n"][2 - coats]
					e._lose_part(dark)
					e._show_part(["amber_k", "amber_h", "amber_n"][2 - coats])
					if coats == 0:
						e._lose_part("muzzle")
	if e.kind == "walkingtree" and dives == 0 and e.hp < e.maxhp * 0.5 and e.hp > 0.0:
		dives = 1
		e._lose_part("heron")
		e.speed *= 1.35
		d.heron_goes(e)

# ---------- when it is over ----------
func dies() -> void:
	match e.kind:
		"wickrat":
			for l in stolen:
				d.relight_lantern(l)
		"pursebeast":
			if full > 0:
				G.add("brass", full)
				d.fx.text(e.hit_point() + Vector3(0, 1.2, 0), "gives back %d brass" % full, Color(1.0, 0.86, 0.42), 24)
				d.stats.purse = int(d.stats.get("purse", 0)) + full
		"spikemine":
			d.spikes(e.global_position, false)
		"puppeteer":
			for c in dancers:
				if is_instance_valid(c) and not c.dead:
					c.hurt(c.maxhp * 20.0, "burst")

func leaks() -> void:
	if e.kind == "pursebeast":
		var takes_too := mini(60, int(G.state.brass))
		G.add("brass", -takes_too)
		d.stats.robbed = int(d.stats.get("robbed", 0)) + takes_too + full

# ---------- the smaller ones ----------
func _freeze(tw: Tower, secs: float) -> void:
	if not is_instance_valid(tw):
		return
	tw.stun(secs, "frozen")
	d.stats.frozen = int(d.stats.get("frozen", 0)) + 1
	d.fx.ray(e.hit_point(), tw.position + Vector3(0, 1.0, 0), Color(0.78, 0.94, 1.0, 0.7), 0.5)
	d.fx.puff(tw.position + Vector3(0, 1.0, 0), Color(0.88, 0.96, 1.0, 0.9), 16, 1.1)
	d.fx.ring(tw.position, 2.0, Color(0.75, 0.93, 1.0, 1.0), 0.5)
	Audio.at(e.position).sfx("shard", 0.7)

func _tune() -> void:
	d.fx.ring(e.position, 7.5, Color(0.95, 0.80, 0.45, 0.9), 0.9)
	d.fx.ring(e.position, 4.5, Color(0.95, 0.80, 0.45, 0.8), 0.7)
	Audio.at(e.position).sfx("pipes", 0.75, 1.0)
	var n := 0
	for o in d.around(e.position, 7.5):
		if o != e and not o.ship and not o.kind in Enemy.BOSSES:
			o.spurred = 5.0
			n += 1
	if n > 0:
		say("they hurry to it", Color(1.0, 0.88, 0.6))
	d.stats.tunes = int(d.stats.get("tunes", 0)) + 1

func _ink(tw: Tower) -> void:
	if not is_instance_valid(tw):
		return
	d.fx.lob(e.hit_point() + Vector3(0, 0.5, 0), tw.position + Vector3(0, 0.9, 0), 0.55, "ink_blob", 1.6, func(_p: Vector3):
		if is_instance_valid(tw) and d.phase == "night":
			tw.ink(9.0)
			d.stats.inked = int(d.stats.get("inked", 0)) + 1, 1.0, 5.0)
	Audio.at(e.position).sfx("ink", 0.8)

# breath that blows shots aside, and any lantern out
func _puffs() -> void:
	d.fx.ring(e.position, 4.2, Color(0.90, 0.88, 0.74, 0.9), 0.6)
	Audio.at(e.position).sfx("gust", 0.6)
	d.shade(e.position, 4.2)

func _lace() -> void:
	var n := 0
	for o in d.around(e.position, 6.0):
		if n >= 2:
			break
		if o == e or o.ship or o.human or o.lace > 0.0 or o.kind in Enemy.BOSSES or o.kind == "lacemoth":
			continue
		o.lace = o.maxhp * 0.24
		o.paint_lace()
		d.fx.ray(e.hit_point(), o.hit_point(), Color(0.95, 0.93, 1.0, 0.5), 0.5)
		n += 1
	d.stats.laced = int(d.stats.get("laced", 0)) + n

func _whistle() -> void:
	d.hurry = maxf(d.hurry, 2.6)
	d.fx.ring(e.position, 9.0, Color(1.0, 0.78, 0.45, 0.8), 0.7)
	Audio.at(e.position).sfx("kettle", 0.75, 1.0)
	say("!", Color(1.0, 0.7, 0.4), 30)
	d.stats.whistles = int(d.stats.get("whistles", 0)) + 1

# a storm in a bottle, and the bottle has broken
func _bottle() -> void:
	d.stats.bottles = int(d.stats.get("bottles", 0)) + 1
	var at := e.hit_point()
	d.fx.sparks(at, Color(0.6, 1.0, 0.95))
	Audio.at(e.position).sfx("shatter", 0.8)
	var tw := _nearest(7.0, func(q): return q.disabled <= 0.0)
	if tw:
		d.sky.strike(tw.position, true)
		tw.stun(3.4)

# up out of the ground, or down into it
func _dig(delta: float) -> void:
	if e.in_water > 0.1 or e.lane_len() - e.dist < 5.0:
		if under > 0.0:
			_up()
		return
	if under > 0.0:
		under -= delta
		e.sunk = e.shown <= 0.0
		if randf() < delta * 7.0:
			d.fx.puff(e.position, Color(0.52, 0.42, 0.30, 0.8), 5, 0.6)
		if under <= 0.0:
			_up()
	elif cd <= 0.0:
		under = 4.8
		e.pup.hold_pose = "dig"
		d.fx.puff(e.position, Color(0.52, 0.42, 0.30, 0.9), 16, 1.0)
		Audio.at(e.position).sfx("drill", 0.6, 1.0)

func _up() -> void:
	under = 0.0
	e.sunk = false
	e.pup.hold_pose = ""
	cd = 5.0
	d.fx.puff(e.position, Color(0.52, 0.42, 0.30, 0.9), 20, 1.2)
	d.fx.ring(e.position, 2.8, Color(0.85, 0.75, 0.6, 0.9), 0.4)
	Audio.at(e.position).sfx("slam", 0.5)
	for tw in d.towers.values():
		if Tower.flat_dist(tw.position, e.position) < 2.9:
			tw.knock(3.0)
			d.stats.undermined = int(d.stats.get("undermined", 0)) + 1

# out of the water, and an anchor hook round the nearest defence
func _hook(delta: float) -> bool:
	if e.prey is Tower and is_instance_valid(e.prey) and e.prey.grabbed == e:
		e.hold_t -= delta
		_face(e.prey.position)
		if Engine.get_physics_frames() % 18 == 0:
			d.fx.ray(e.hit_point(), e.prey.position + Vector3(0, 1.0, 0), Color(0.72, 0.58, 0.40, 0.95), 0.32)
		if e.hold_t <= 0.0:
			e.let_go()
			cd = 6.0
			e.pup.hold_pose = ""
		return true
	if cd > 0.0 or e.in_water > 0.12 or dives >= 2:
		return false
	cd = 0.35
	var tw := _nearest(5.4, func(q): return q.grabbed == null and q.disabled <= 0.0)
	if tw == null:
		return false
	dives += 1
	_face(tw.position)
	_stand("throw", 1.0, 0.54, func():
		if is_instance_valid(tw) and not tw.is_queued_for_deletion() and tw.grabbed == null:
			e.prey = tw
			e.hold_t = 9.0
			tw.grabbed = e
			d.fx.ray(e.hit_point(), tw.position + Vector3(0, 1.0, 0), Color(0.72, 0.58, 0.40, 0.95), 0.4)
			d.squid_holds(e, tw))
	return true

# ---------- the bosses that walk or fly ----------
func _dancing() -> bool:
	dancers = dancers.filter(func(c): return is_instance_valid(c) and not c.dead)
	return not dancers.is_empty()

func busy_hands() -> bool:
	return e.kind == "puppeteer" and _dancing()

func _puppets() -> bool:
	# he has both hands full while they dance, and hardly moves
	var free := not _dancing()
	pace = 1.0 if free else 0.4
	if not free:
		if Engine.get_physics_frames() % 40 == 0:
			for c in dancers:
				d.fx.ray(e.hit_point() + Vector3(0, 0.8, 0), c.hit_point(), Color(0.95, 0.90, 0.80, 0.45), 0.7)
		return false
	var due_now := [1.01, 0.68, 0.36]
	if dances < 3 and e.hp < e.maxhp * due_now[dances]:
		dances += 1
		_stand("call", 2.4, 0.9, _dance)
		return true
	return false

func _dance() -> void:
	for i in 3 + (1 if dances == 3 else 0):
		var c := d.spawn("jestercrab", e.lane, clampf(e.dist + 1.6 + 0.9 * i, 0.0, e.lane_len() - 3.0), [-0.9, 0.9, 0.0, 0.5][i])
		c.maxhp *= 1.8
		c.hp = c.maxhp
		c.speed = e.speed * 1.02
		c.strung = true
		dancers.append(c)
	d.fx.ring(e.position, 5.0, Color(0.92, 0.80, 1.0, 1.0), 0.7)
	Audio.at(e.position).sfx("giggle", 0.8, 0.8)
	d.boss_says.emit(e, "dance", dances)

func _tree() -> bool:
	if cd <= 0.0 and e.in_water < 0.6:
		cd = 10.0
		_stand("slam", 1.7, 0.95, func(): d.giant_slam(e))
		return true
	var due_now := [0.75, 0.5, 0.25]
	if dances < 3 and e.hp < e.maxhp * due_now[dances]:
		dances += 1
		d.spill(e)
	return false

func _organ() -> bool:
	if open:
		# out of breath
		if cd <= 0.0:
			open = false
			cd = 6.5
			e.pup.hold_pose = "play"
			d.boss_says.emit(e, "plays", 0)
			Audio.at(e.position).sfx("pipeorgan", 0.9, 1.0)
		else:
			return true
	else:
		d.noise = maxf(d.noise, 0.25)
		if Engine.get_physics_frames() % 30 == 0:
			d.fx.ring(e.position, 9.0, Color(0.90, 0.80, 0.50, 0.55), 0.8)
		if cd <= 0.0:
			open = true
			cd = 4.6
			e.pup.hold_pose = "idle"
			say("out of breath", Color(1.0, 0.92, 0.65), 26)
	return false

func _hears_bell() -> void:
	if e.low:
		return
	e.low = true
	flip_t = 6.0
	busy = 0.0
	due = -1.0
	todo = Callable()
	cd = maxf(cd, 6.0)
	say("it hates that", Color(1.0, 0.92, 0.65), 26)
	d.boss_says.emit(e, "bell", 0)

func _false_light() -> bool:
	if cd <= 0.0 and e.in_water < 0.6:
		cd = 9.0 if coats > 0 else 6.5
		_stand("slam", 1.7, 1.0, func(): d.giant_slam(e))
		return true
	if cd2 <= 0.0:
		cd2 = 15.0
		_stand("call", 2.4, 1.0, func(): d.false_call(e, coats))
		return true
	return false

# ---------- the bosses of the air ----------
# true if it stays where it is
func hover() -> bool:
	match e.kind:
		"kingfisher":
			return false
		"galebird":
			if e.low and flip_t <= 0.0:
				e.low = false
			if cd <= 0.0 and not e.low:
				cd = 11.0
				_stand("gust", 2.6, 1.1, func(): d.great_gust(e))
			return busy > 0.0
		"lionship":
			var stop := e.lane_len() * 0.80
			if e.dist < stop:
				return false
			_face(MapData.DOOR)
			if cd <= 0.0:
				cd = 6.0
				dives += 1
				e.pup.play_once("fire")
				d.broadside(e, dives)
			if cd2 <= 0.0:
				cd2 = 18.0
				d.lower_boat(e)
			return true
	return false

# ---------- the bosses of the water ----------
func sail(sp: float, delta: float) -> void:
	e.pup.alt = sin(e.t * 1.1) * 0.07 - (0.95 if e.kind == "whale" else 0.0)
	if e.kind in ["steamer", "liondeck"]:
		e.pup.rotation.z = sin(e.t * 0.9) * 0.02
	if moving > 0.0:
		_dive(delta)
		return
	if e.dist < e.anchor_d:
		e.dist += sp * delta * clampf((e.anchor_d - e.dist) / 5.0, 0.2, 1.0)
		if e.dist > e.anchor_d - 0.05:
			e.dist = e.anchor_d
		e._place()
		if randf() < delta * 1.6:
			d.fx.ring(e.position, 3.0, Color(0.75, 0.95, 1.0, 0.5), 1.0)
		if e.dist < e.anchor_d - 3.0:
			e._face()
			return
	else:
		e._place()
		_face(MapData.DOOR)
	if _standing(delta):
		return
	cd -= delta
	cd2 -= delta
	match e.kind:
		"whale":
			if cd2 <= 0.0:
				cd2 = 19.0
				_stand("call", 2.6, 1.2, func():
					d.fx.ring(e.position, 12.0, Color(0.70, 0.92, 1.0, 0.9), 1.2)
					Audio.at(e.position).sfx("whalesong", 0.9, 1.0)
					for tw in _some(12.0, 3):
						_freeze(tw, 3.4)
					if coats > 0:
						d.spawn("sealserpent", "swell", maxf(0.0, e.dist - 7.0)))
			elif cd <= 0.0:
				cd = 7.5
				_stand("ram", 1.8, 0.95, func(): d.batter(e, 3, 8.0))
		"serpent":
			if post == 0 and e.hp < e.maxhp * 0.5:
				post = 1
				moving = 5.2
				e.pup.hold_pose = "swim"
				d.boss_says.emit(e, "dives", 0)
				Audio.at(e.position).sfx("tide")
				d.fx.splash(e.position)
				return
			if cd2 <= 0.0:
				cd2 = 15.0
				_stand("roar", 2.6, 1.3, func(): d.hollow_dark(e); d.dark_sweep(e, 15.0, 4))
			elif cd <= 0.0:
				cd = 8.0
				_stand("lash", 1.7, 0.9, func(): d.batter(e, 3, 9.0))
		"liondeck":
			if cd2 <= 0.0:
				cd2 = 16.0
				d.lower_boat(e)
			elif cd <= 0.0:
				cd = 5.2
				dives += 1
				e.pup.play_once("fire")
				d.broadside(e, dives)
		"steamer":
			_magnet(delta)

# down here, and up over there
func _dive(delta: float) -> void:
	moving -= delta
	var down := moving > 2.6
	e.pup.alt = move_toward(e.alt_was, -7.0 if down else 0.0, delta * 3.4)
	e.alt_was = e.pup.alt
	e.visible = e.pup.alt > -6.4
	e.sunk = true
	if down and moving - delta <= 2.6:
		e.lane = "landing"
		e.anchor_d = near_on_lane(POSTS.serpent[1])
		e.dist = e.anchor_d - 1.0
		e._place()
		e.last_pos = e.position
		d.fx.splash(e.position)
		d.boss_says.emit(e, "rises", 0)
	if moving <= 0.0:
		moving = 0.0
		e.sunk = false
		e.alt_was = 0.0
		e.pup.hold_pose = ""
		cd = 2.0

# lifts a defence off its feet, then lets everything go at once
func _magnet(delta: float) -> void:
	if flip_t > 0.0:
		flip_t -= delta
		if flip_t <= 0.0:
			open = false
	if e.prey is Tower and is_instance_valid(e.prey) and e.prey.grabbed == e:
		e.hold_t -= delta
		if Engine.get_physics_frames() % 14 == 0:
			d.fx.ray(e.position + Vector3(0, 3.4, 0), e.prey.position + Vector3(0, 1.4, 0), Color(1.0, 0.45, 0.35, 0.6), 0.25)
		if e.hold_t <= 0.0:
			e.let_go()
			open = true
			flip_t = 6.0
			dives += 1
			cd = 9.0
			_stand("drop", 2.2, 0.9, func(): d.drop_scrap(e, dives))
			d.boss_says.emit(e, "drops", 0)
		return
	if cd2 <= 0.0:
		cd2 = 24.0
		d.lower_boat(e)
	if cd <= 0.0:
		var tw := _nearest(15.0, func(q): return q.grabbed == null and q.disabled <= 0.0)
		cd = 1.0
		if tw:
			e.prey = tw
			tw.grabbed = e
			e.hold_t = 5.0
			Audio.at(e.position).sfx("magnet", 0.8, 1.0)
			d.squid_holds(e, tw)
