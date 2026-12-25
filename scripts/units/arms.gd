class_name Arms
extends RefCounted
# What the later defences do (blender/towers3.py has their models, Field what they leave on the roads). A Tower whose kind is in
# KINDS has one of these and hands over to it: tick() every frame of the night that it is fit to work, rest() when it is not,
# gone() when it is taken down.

const KINDS := ["sling", "kelp", "kettle", "crane", "pots", "barrel", "fixer", "rod", "kites", "horn", "ice", "lance", "tin", "firefly", "burnglass", "clock", "thunder"]
const TO_FREEZE := 4             # this many hits with northern ice
const HOTTEST := 6.0             # how many times as hot a Burning Glass gets
const HEATS := 7.0               # ...and how many seconds that takes

var tw: Tower
var d: Director
var fx: Fx
var world: World
var f: Field
var heat := 1.0                  # Burning Glass
var on: Enemy = null
var lifted: Enemy = null         # what the crane has hold of
var cable: MeshInstance3D
var flock: Array = []            # Fighting Kites: [{node, line, a, k, prey, state, cd}]
var strikes := 0
var glow := 0.0
var spin := 0.0

static func of(t: Tower) -> Arms:
	if not t.kind in KINDS:
		return null
	var a := Arms.new()
	a.tw = t
	a.d = t.dir
	a.fx = t.dir.fx
	a.world = t.world
	a.f = t.dir.field
	return a

func num(n: String) -> float:
	return float(G.TOWERS[tw.kind][n][tw.level])

# what Rook has done to it, for the ones that are not about damage
func tuned() -> float:
	return 1.0 + G.TUNE * tw.tune

func mine() -> Array:
	return d.enemies.filter(func(e): return is_instance_valid(e) and tw._can_hit(e))

func fire() -> void:
	tw.pup.kick = 1.0
	tw.shots += 1
	tw.cd = tw.reload()
	tw.pup.play_once("fire")

func tick(delta: float) -> void:
	match tw.kind:
		"sling":
			_sling()
		"kelp":
			_kelp()
		"kettle":
			_kettle()
		"crane":
			_crane()
		"pots":
			_lay_pot()
		"barrel":
			_barrel()
		"fixer":
			_fix()
		"rod":
			_rod()
		"kites":
			_kites(delta)
		"horn":
			_horn()
		"ice":
			_ice()
		"lance":
			_lance()
		"tin":
			_tin()
		"firefly":
			_flies()
		"burnglass":
			_burn(delta)
		"clock":
			_clock()
		"thunder":
			_thunder()

func rest() -> void:
	heat = 1.0
	on = null
	if glow > 0.0:
		glow = 0.0
		world.clear_light("arm%d" % int(tw.pad.index))
	if cable:
		cable.visible = false
	if not flock.is_empty():
		_reel_in()

func gone() -> void:
	for k in flock:
		k.node.queue_free()
		k.line.queue_free()
	flock.clear()
	if cable:
		cable.queue_free()
	f.lose(tw)
	world.clear_light("arm%d" % int(tw.pad.index))

func _look(e) -> void:
	tw.aim = e
	if e:
		tw.pup.aim_at(e.global_position)

# ---------- chapter 1 ----------
func _sling() -> void:
	if tw.cd > 0.0:
		return
	_look(tw._pick())
	if tw.aim == null:
		return
	fire()
	Audio.at(tw.position).sfx("sling", 0.6)
	var from := tw._muzzle()
	var list: Array = [tw.aim]
	if tw.master == "three":
		var rest := mine()
		rest.sort_custom(func(a, b): return tw.worth(a) < tw.worth(b))
		for e in rest:
			if list.size() < 3 and not e in list:
				list.append(e)
	var hard := tw.master == "smooth" and tw.shots % 4 == 0
	for e in list:
		var dmg := tw.dmg_now() * (3.0 if hard else 1.0)
		fx.dart(from, e, "pebble", 26.0, func(at: Vector3, who):
			if who:
				who.hurt(dmg, "sling")
			fx.sparks(at, Color(1.0, 0.92, 0.75))
			if hard:
				fx.ring(Vector3(at.x, at.y - 0.3, at.z), 1.7, Color(0.65, 0.95, 0.90, 0.9), 0.3)
				for o in d.around(at, 1.7):
					if o != who:
						o.hurt(dmg * 0.6, "sling"), 1.35 if hard else 1.0)

func _kelp() -> void:
	if tw.cd > 0.0:
		return
	var best: Enemy = null
	var bv := INF
	for e in mine():
		if e.ship or e.heavy:
			continue
		# where there is none yet, and more of them coming
		var v: float = e.remaining() - 2.0 * d.around(e.global_position, 2.0).size() + (40.0 if f.slippery(e.ahead(0.9), num("patch")) else 0.0)
		if v < bv:
			bv = v
			best = e
	if best == null or bv > 36.0 and f.slippery(best.ahead(0.9), num("patch")):
		return
	_look(best)
	fire()
	Audio.at(tw.position).sfx("throw", 0.7)
	var to := best.ahead(1.0)
	to.y = f.top_at(to)
	var r := num("patch")
	var secs := num("last") * tuned() * (2.0 if tw.master == "strands" else 1.0)
	var slip := num("slip")
	var dmg := tw.dmg_now()
	var sting := dmg * 1.6 if tw.master == "sting" else 0.0
	fx.lob(tw._muzzle(), to, 0.75, "kelp_ball", 1.8, func(at: Vector3):
		at = d.blown(at)
		fx.puff(at + Vector3(0, 0.2, 0), Color(0.42, 0.50, 0.20, 0.8), 10, 0.6)
		Audio.at(at).sfx("splat", 0.6)
		f.slick(at, r, secs, slip, sting)
		for e in d.around(at, r):
			if e.low_down() and not e.sunk:
				e.hurt(dmg, "kelp"), 1.2, 6.0)

func _kettle() -> void:
	if tw.cd > 0.0:
		return
	var list := mine()
	if list.is_empty():
		return
	fire()
	Audio.at(tw.position).sfx("steam", 0.8, 1.25)
	fx.steam(tw.position + Vector3(0, 1.0, 0), tw.range_now())
	var dmg := tw.dmg_now()
	for e in list:
		e.scald(num("soft"), 0.0 if tw.master == "boil" else 0.5)
		e.hurt(dmg, "kettle")

# it does not hurt much. What it is for is in Director.found()
func _crane() -> void:
	if lifted and (not is_instance_valid(lifted) or lifted.dead or lifted.hoist <= 0.0):
		lifted = null
	if cable:
		cable.visible = lifted != null
	if lifted:
		tw.pup.aim_at(lifted.global_position)
		_cable(tw._muzzle(), lifted.hit_point())
		return
	if tw.cd > 0.0:
		return
	var best: Enemy = null
	var bv := INF
	for e in mine():
		if e.can_be_lifted() and tw.worth(e) < bv:
			bv = tw.worth(e)
			best = e
	if best == null:
		return
	_look(best)
	fire()
	lifted = best
	Audio.at(tw.position).sfx("ratchet", 0.7)
	best.lift_up(1.25, tw.dmg_now())
	d.stats.lifted = int(d.stats.get("lifted", 0)) + 1

func _cable(a: Vector3, b: Vector3) -> void:
	if cable == null:
		cable = MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.022
		c.bottom_radius = 0.022
		c.height = 1.0
		c.radial_segments = 5
		cable.mesh = c
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.62, 0.48, 0.28)
		m.roughness = 1.0
		cable.material_override = m
		world.fx_root.add_child(cable)
	Fx.stretch(cable, a, b)
	cable.visible = true

# ---------- chapter 2 ----------
func _lay_pot() -> void:
	if tw.cd > 0.0 or f.pots_of(tw) >= int(num("most")):
		return
	var at := f.pot_spot(tw)
	if at == Vector3.INF:
		tw.cd = 2.0
		return
	fire()
	tw.pup.aim_at(at)
	Audio.at(tw.position).sfx("ratchet", 0.4, 1.4)
	var hold := num("hold")
	var dmg := tw.dmg_now()
	var lids := tw.master == "lids"
	var roomy := tw.master == "roomy"
	var who := tw
	fx.lob(tw._muzzle(), Vector3(at.x, f.top_at(at), at.z), 0.7, "lobster_pot", 1.0, func(p: Vector3):
		f.pot(who, p, hold, dmg, lids, roomy), 1.2, 3.0)

func _barrel() -> void:
	if tw.cd > 0.0:
		return
	var best: Enemy = null
	var bv := -INF
	for e in mine():
		if e.fly or e.kind == "squid" or not world.lanes.has(e.lane):
			continue
		# down whichever road has the most of them on it
		var v: float = -e.remaining() * 0.15
		for o in d.enemies:
			if is_instance_valid(o) and o.lane == e.lane and not o.fly and o.dist <= e.dist and e.dist - o.dist < num("roll"):
				v += 1.0
		if v > bv:
			bv = v
			best = e
	if best == null:
		return
	_look(best)
	fire()
	Audio.at(tw.position).sfx("rumble", 0.6)
	var hoops := tw.master == "hoops"
	f.roll(tw, best, num("roll") * (1.35 if hoops else 1.0), tw.dmg_now(), 1.0 if hoops else 0.86, tw.master == "herring")

# whatever is wrong with the defences round it, put right. What he oils is in Director._sings
func _fix() -> void:
	if tw.cd > 0.0:
		return
	var list: Array = d.towers.values().filter(func(t): return t != tw and Tower.flat_dist(t.position, tw.position) <= tw.range_now() and trouble(t) > 0.0)
	if list.is_empty():
		return
	list.sort_custom(func(a, b): return trouble(a) > trouble(b))
	fire()
	for t in list.slice(0, 2 if tw.master == "hands" else 1):
		if t == list[0]:
			tw.pup.aim_at(t.position)
		mend(t)

static func trouble(t: Tower) -> float:
	if t.burning > 0.4:
		return 20.0 + t.burning
	if t.sealed > 0.4:
		return 18.0 + t.sealed
	if t.disabled > 0.4:
		return 10.0 + t.disabled
	return t.inked if t.inked > 1.0 else 0.0

func mend(t: Tower) -> void:
	d.stats.mended_by = int(d.stats.get("mended_by", 0)) + 1
	var at := t.position + Vector3(0, 1.0, 0)
	if t.burning > 0.0:
		var who := t
		fx.lob(tw._muzzle(), at, 0.45, "pebble", 1.2, func(_p):
			if is_instance_valid(who):
				who.douse(true), 0.01)
	if t.sealed > 0.0:
		t.break_seal()
	if t.disabled > 0.0 or t.inked > 0.0:
		t.disabled = 0.0
		t.inked = 0.0
		Audio.at(tw.position).sfx("ratchet", 0.8, 1.2)
	fx.zap(tw._muzzle(), at, Color(1.0, 0.86, 0.5, 0.9), 0.05)
	fx.sparks(at, Color(1.0, 0.85, 0.5))
	fx.text(t.top() + Vector3(0, 0.5, 0), "mended", Color(1.0, 0.9, 0.6), 20)

# ---------- chapter 3 ----------
func _rod() -> void:
	if tw.cd > 0.0:
		return
	tw.aim = tw._pick()
	if tw.aim == null:
		return
	fire()
	strikes += 1
	var big := tw.master == "jars" and strikes % 4 == 0
	var from := tw._muzzle()
	var e: Enemy = tw.aim
	var dmg := tw.dmg_now() * (2.5 if big else 1.0)
	var left := int(num("jumps")) + (2 if tw.master == "mast" else 0) + (1 if G.built("coils") else 0)
	var done := {}
	Audio.at(tw.position).sfx("zap", 0.7 if not big else 1.0, 0.8 if big else 0.0)
	world.flash_light(from, 7.0, 4.0 if not big else 8.0, Color(0.85, 0.92, 1.0), 0.22)
	while e and left >= 0:
		done[e.get_instance_id()] = true
		var at := e.hit_point()
		fx.zap(from, at, Color(0.80, 0.90, 1.0, 1.0), 0.065 if not big else 0.11)
		world.flash_light(at, 3.5, 3.0, Color(0.8, 0.9, 1.0), 0.18)
		var wet := e.is_wet()
		e.hurt(dmg * (1.5 if wet else 1.0), "rod")
		if big and is_instance_valid(e) and not e.dead:
			e.stagger(0.8)
		from = at
		dmg *= 0.8
		left -= 1
		var next: Enemy = null
		for o in d.enemies:
			if is_instance_valid(o) and not o.dead and o.visible and not done.has(o.get_instance_id()) and o.fuse <= 0.0 and o.kind != "cloudram" and Tower.flat_dist(o.global_position, at) - o.girth < 3.3:
				if next == null or Tower.flat_dist(o.global_position, at) < Tower.flat_dist(next.global_position, at):
					next = o
		e = next

# every kite has a line of its own, and a mind of its own
func _kites(delta: float) -> void:
	var want := int(num("kites")) + (2 if tw.master == "string" else 0)
	while flock.size() < want:
		var i := flock.size()
		var n := ModelLib.make("fight_kite_" + ["a", "b", "c"][i % 3])
		n.scale = Vector3.ONE * 1.15
		world.fx_root.add_child(n)
		n.position = tw._muzzle()
		for ap in n.find_children("*", "AnimationPlayer", true, false):
			ap.get_animation("fly").loop_mode = Animation.LOOP_LINEAR
			ap.play("fly")
			ap.seek(randf() * 0.8)
		var l := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.010
		c.bottom_radius = 0.010
		c.height = 1.0
		c.radial_segments = 4
		l.mesh = c
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.86, 0.80, 0.66)
		l.material_override = m
		l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		world.fx_root.add_child(l)
		flock.append({"node": n, "line": l, "a": TAU * i / 4.0, "prey": null, "state": "up", "k": 0.0, "from": n.position, "cd": 0.4 * i})
	spin += delta * 0.7
	var top := tw._muzzle()
	for i in flock.size():
		var k: Dictionary = flock[i]
		var home := top + Vector3(cos(spin + k.a) * 2.3, 1.7 + 0.5 * sin(spin * 1.7 + i * 2.0), sin(spin + k.a) * 1.7)
		var n: Node3D = k.node
		var was := n.position
		k.cd -= delta
		match str(k.state):
			"up":
				n.position = n.position.lerp(home, 1.0 - exp(-3.0 * delta))
				if k.cd <= 0.0:
					var prey := _prey()
					if prey:
						k.prey = prey
						k.state = "down"
						k.k = 0.0
						k.from = n.position
			"down":
				if not is_instance_valid(k.prey) or k.prey.dead:
					k.state = "up"
					k.cd = 0.15
				else:
					k.k += delta / 0.38
					var e: Enemy = k.prey
					n.position = (k.from as Vector3).lerp(e.hit_point() + Vector3(0, 0.15, 0), minf(1.0, k.k * k.k))
					if k.k >= 1.0:
						e.hurt(tw.dmg_now() * (1.0 if e.fly else 0.5), "kites")
						fx.sparks(n.position, Color(1.0, 0.85, 0.5))
						if tw.master == "tails" and is_instance_valid(e) and not e.dead:
							e.slow = maxf(e.slow, 0.5)
						if i == 0 or randf() < 0.4:
							Audio.at(tw.position).sfx("flap", 0.5, 1.4)
						k.state = "up"
						k.cd = tw.reload() - 0.38
		n.visible = true
		var v := (n.position - was) / maxf(delta, 0.001)
		var yaw := atan2(v.x, v.z) if Vector2(v.x, v.z).length() > 0.4 else n.rotation.y
		n.rotation = Vector3(clampf(-v.y * 0.05, -0.7, 0.9), lerp_angle(n.rotation.y, yaw, 1.0 - exp(-7.0 * delta)), sin(spin * 5.0 + i) * 0.16)
		Fx.stretch(k.line, top, n.position)
		k.line.visible = true

# whatever flies first of all, and not all of them at the same one
func _prey() -> Enemy:
	var best: Enemy = null
	var bv := INF
	for e in mine():
		var v: float = tw.worth(e) - (1000.0 if e.fly else 0.0)
		for k in flock:
			if k.state == "down" and is_instance_valid(k.prey) and k.prey == e:
				v += 30.0
		if v < bv:
			bv = v
			best = e
	return best

func _reel_in() -> void:
	var top := tw._muzzle()
	for k in flock:
		k.state = "up"
		k.prey = null
		k.node.position = (k.node.position as Vector3).lerp(top, 0.08)
		if k.node.position.distance_to(top) < 0.5:
			k.node.visible = false
			k.line.visible = false
		elif k.node.visible:
			Fx.stretch(k.line, top, k.node.position)

func _horn() -> void:
	if tw.cd > 0.0:
		return
	var list := mine().filter(func(e): return e.can_be_scared())
	var close: Array = list.filter(func(e): return Tower.flat_dist(e.global_position, tw.position) < tw.range_now() * 0.85 or e.remaining() < 8.0)
	if close.is_empty():
		return
	_look(close[0])
	fire()
	Audio.at(tw.position).sfx("foghorn")
	d.cam.shake = maxf(d.cam.shake, 0.15)
	var r := tw.range_now()
	for i in 3:
		fx.ring(tw.position, r * (0.5 + 0.25 * i), Color(1.0, 0.90, 0.62, 0.85 - 0.2 * i), 0.45 + 0.18 * i)
	var secs := num("fright") * tuned() * (1.5 if G.built("reeds") else 1.0)
	var dmg := tw.dmg_now()
	for e in mine():
		if e.mist > 0.0:
			e.burn_mist(1.2)
		e.scare(secs, tw.master == "low")
		e.hurt(dmg, "horn")
		d.stats.scared = int(d.stats.get("scared", 0)) + 1

# ---------- chapter 4 ----------
func _ice() -> void:
	if tw.cd > 0.0:
		return
	# not at what is frozen already, if there is anything else
	var best: Enemy = null
	var bv := INF
	for e in mine():
		var v := tw.worth(e) + (500.0 if e.iced > 0.0 else 0.0)
		if v < bv:
			bv = v
			best = e
	_look(best)
	if best == null:
		return
	fire()
	Audio.at(tw.position).sfx("chip", 0.6)
	var dmg := tw.dmg_now()
	var secs := num("freeze") * (1.8 if tw.master == "winter" else 1.0)
	var bit := 1.0 / (TO_FREEZE - (1 if G.built("saws") else 0))
	var burst := dmg * 5.0 if tw.master == "black" else 0.0
	fx.puff(tw._muzzle(), Color(0.85, 0.96, 1.0, 0.8), 5, 0.4)
	fx.dart(tw._muzzle(), best, "ice_chip", 24.0, func(at: Vector3, who):
		fx.sparks(at, Color(0.75, 0.95, 1.0))
		if who:
			who.hurt(dmg, "ice")
			if is_instance_valid(who) and not who.dead:
				who.cool(bit, secs, burst))

# it waits until there is a line worth it
func _lance() -> void:
	var n := "arm%d" % int(tw.pad.index)
	if tw.cd > 1.6:
		glow = 0.0
		return
	glow = minf(1.0, glow + 0.02)
	world.set_light(n, tw._muzzle(), 4.0 + 3.0 * glow, 1.0 + 5.0 * glow, Color(0.80, 0.94, 1.0))
	if tw.cd > 0.0:
		return
	var list := mine()
	if list.is_empty():
		return
	var dmg := tw.dmg_now()
	var from := tw.position
	var best := Vector3.INF
	var bv := 0.0
	var who: Enemy = null
	for e in list.slice(0, 26):
		var way: Vector3 = e.global_position - from
		way.y = 0.0
		if way.length() < 0.5:
			continue
		var to := from + way.normalized() * tw.range_now()
		var v := 0.0
		for o in f.on_line(from, to, 0.7):
			v += minf(o.hp, dmg)
		if v > bv:
			bv = v
			best = to
			who = e
	if best == Vector3.INF:
		return
	_look(who)
	tw.pup.aim_at(who.global_position)
	fire()
	Audio.at(tw.position).sfx("lance")
	d.cam.shake = maxf(d.cam.shake, 0.12)
	world.clear_light(n)
	var a := tw._muzzle()
	var b := Vector3(best.x, who.hit_point().y, best.z)
	fx.beam(a, b, Color(0.70, 0.92, 1.0, 0.85), 0.34, 0.45)
	fx.beam(a, b, Color(1.0, 0.98, 0.92, 1.0), 0.12, 0.30)
	world.flash_light(a, 9.0, 8.0, Color(0.8, 0.95, 1.0), 0.3)
	for e in f.on_line(from, best, 0.7):
		if e.fallen > 0.0 or not e.dead:
			fx.sparks(e.hit_point(), Color(0.85, 0.97, 1.0))
			e.hurt(dmg, "lance")
	if tw.master == "after":
		f.line(Vector3(from.x, 0, from.z) + Vector3(0, b.y - 0.3, 0), b, 3.0, dmg * 0.22)

# ---------- chapter 5 ----------
func _tin() -> void:
	if tw.cd > 0.0:
		return
	if f.crabs_of(tw).size() >= int(num("crabs")) + (1 if G.built("springs2") else 0):
		tw.cd = 1.0
		return
	var hp := num("hp") * G.hp_scale(d.day) * (2.2 if tw.master == "lobster" else 1.0) * (1.0 + G.TUNE * tw.tune)
	if f.tin_crab(tw, hp, tw.dmg_now(), tw.dmg_now() * 6.0 if tw.master == "powder" else 0.0):
		fire()
		Audio.at(tw.position).sfx("windup", 0.4, 1.3)
	else:
		tw.cd = 3.0

func _flies() -> void:
	if tw.cd > 0.0:
		return
	var best: Enemy = null
	var bv := INF
	for e in mine():
		if e.bugs.is_empty() and tw.worth(e) < bv:
			bv = tw.worth(e)
			best = e
	if best == null:
		return
	fire()
	tw.aim = best
	Audio.at(tw.position).sfx("shimmer", 0.6)
	var dps := tw.dmg_now()
	var last := num("stay") * (1.5 if G.built("honey") else 1.0)
	fx.flies(tw._muzzle(), best, func(q): q.settle(tw, dps, last))

func _burn(delta: float) -> void:
	var was := on
	if on == null or not is_instance_valid(on) or not tw._can_hit(on):
		on = tw._pick()
	if on != was:
		heat = maxf(1.0, heat * 0.6) if tw.master == "cool" else 1.0
	if on == null:
		heat = maxf(1.0, heat - delta * 3.0)
		tw._one_beam_off(0)
		return
	_look(on)
	heat = minf(HOTTEST, heat + delta * (HOTTEST - 1.0) / HEATS * (2.0 if tw.master == "double" else 1.0) * (1.33 if G.built("smoked") else 1.0))
	tw.lamp_tick -= delta
	var sparks := tw.lamp_tick <= 0.0
	if sparks:
		tw.lamp_tick = 0.16
	tw.beam_w = 0.35 + 0.17 * heat
	tw._burn(0, on, delta * heat, sparks)

# ---------- chapter 6 ----------
func _clock() -> void:
	if tw.cd > 0.0:
		return
	var list := mine().filter(func(e): return e.can_go_back())
	# worth it when there are a few of them, or one is nearly there, or it is somebody important
	if list.size() < 3 and not list.any(func(e): return e.remaining() < 9.0 or e.kind in Enemy.BOSSES or e.title != ""):
		return
	fire()
	Audio.at(tw.position).sfx("strike")
	var r := tw.range_now()
	fx.ring(tw.position, r, Color(1.0, 0.93, 0.70, 0.45), 0.9)
	fx.ring(tw.position, r * 0.6, Color(1.0, 0.93, 0.70, 0.35), 0.6)
	world.flash_light(tw._muzzle(), 9.0, 5.0, Color(1.0, 0.9, 0.65), 0.6)
	var secs := (num("back") + (2.0 if G.built("weight") else 0.0)) * tuned()
	for e in list:
		e.go_back(secs)
		d.stats.rewound = int(d.stats.get("rewound", 0)) + 1
		if tw.master == "twelve":
			e.hurt(e.maxhp * (0.10 if not e.kind in Enemy.BOSSES and e.title == "" else 0.01), "clock")
	if tw.master == "borrow":
		for t in d.towers.values():
			if t != tw and t.kind != "clock" and Tower.flat_dist(t.position, tw.position) <= r:
				t.cd = 0.0
				fx.sparks(t.top(), Color(1.0, 0.92, 0.65))

func _thunder() -> void:
	if tw.cd > 0.0:
		return
	var r := num("splash") * (1.2 if tw.master == "fuse" else 1.0)
	var dmg := tw.dmg_now()
	var best: Enemy = null
	var bv := 0.0
	for e in mine():
		var v := 0.0
		for o in d.around(e.global_position, r):
			if o.low_down() and not o.sunk:
				v += minf(o.hp, dmg) * (2.0 if o.ship else 1.0)
		if v > bv:
			bv = v
			best = e
	if best == null:
		return
	_look(best)
	fire()
	var from := tw._muzzle()
	Audio.at(tw.position).sfx("greatgun")
	d.cam.shake = maxf(d.cam.shake, 0.55)
	fx.puff(from, Color(0.90, 0.86, 0.80, 0.95), 26, 1.8)
	fx.sparks(from, Color(1.0, 0.85, 0.5))
	world.flash_light(from, 14.0, 9.0, Color(1.0, 0.8, 0.5), 0.35)
	var to := best.ahead(1.5) + Vector3(0, 0.1, 0)
	var grape := tw.master == "grape"
	fx.lob(from, to, 1.5, "great_ball", 4.0 + Tower.flat_dist(from, to) * 0.12, func(at: Vector3):
		_great(at, r, dmg)
		if grape:
			for i in 5:
				var a := TAU * i / 5.0 + randf()
				var q := at + Vector3(cos(a), 0, sin(a)) * randf_range(2.6, 4.2)
				fx.lob(at + Vector3(0, 0.4, 0), q, 0.55, "great_ball", 1.4, func(p: Vector3): _great(p, 1.9, dmg * 0.35), 0.45, 9.0), 1.15, 5.0)

func _great(at: Vector3, r: float, dmg: float) -> void:
	if world.tide > at.y - 0.25:
		for i in 3:
			fx.splash(at + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)))
	else:
		fx.puff(at, Color(0.75, 0.68, 0.55, 0.9), 22, 1.6)
	fx.ring(at, r, Color(1.0, 0.86, 0.55, 1.0), 0.45)
	fx.sparks(at + Vector3(0, 0.4, 0), Color(1.0, 0.85, 0.5))
	world.flash_light(at + Vector3(0, 0.8, 0), r * 3.0, 6.0, Color(1.0, 0.8, 0.5), 0.3)
	d.cam.shake = maxf(d.cam.shake, 0.5)
	Audio.at(at).sfx("slam", 0.8)
	for s in d.shards.duplicate():
		if Tower.flat_dist(s.pos, at) < r + 0.6:
			d.break_shard(s)
	for e in d.around(at, r):
		if not e.low_down() or e.sunk:
			continue
		var off := clampf((Tower.flat_dist(e.global_position, at) - e.girth) / r, 0.0, 1.0)
		e.hurt(dmg * (1.0 - 0.5 * off) * (2.0 if e.ship else 1.0), "thunder")
		if is_instance_valid(e) and not e.dead:
			e.stagger(0.8)

# ---------- in words ----------
static func stat_line(k: String, l: int) -> String:
	var i: Dictionary = G.TOWERS[k]
	var dm := int(i.dmg[l])
	var every := float(i.rate[l])
	match k:
		"kelp":
			return "%d%% slower on it, for %.0fs, every %.1fs" % [roundi(float(i.slip[l]) * 100.0), float(i.last[l]), every]
		"kettle":
			return "%d dmg to everything, every %.1fs" % [dm, every]
		"crane":
			return "%d%% more brass, lifts one every %.1fs" % [roundi(float(i.find[l]) * 100.0), every]
		"pots":
			return "%d pots, %d dmg, holds for %.1fs" % [int(i.most[l]), dm, float(i.hold[l])]
		"barrel":
			return "%d dmg, rolls %dm, every %.1fs" % [dm, int(i.roll[l]), every]
		"fixer":
			return "mends one every %.1fs, %d%% more damage" % [every, roundi(float(i.oil[l]) * 100.0)]
		"rod":
			return "%d dmg, jumps to %d more, every %.1fs" % [dm, int(i.jumps[l]), every]
		"kites":
			return "%d kites, %d dmg every %.1fs each" % [int(i.kites[l]), dm, every]
		"horn":
			return "runs for %.1fs, every %.1fs" % [float(i.fright[l]), every]
		"ice":
			return "%d dmg every %.2fs, freezes for %.1fs" % [dm, every, float(i.freeze[l])]
		"tin":
			return "%d crabs, %d dmg/sec each" % [int(i.crabs[l]), dm]
		"firefly":
			return "%d dmg/sec for %.1fs, every %.1fs" % [dm, float(i.stay[l]), every]
		"burnglass":
			return "%d dmg/sec, growing to %d" % [dm, int(dm * HOTTEST)]
		"clock":
			return "back %d seconds, every %.0fs" % [int(i.back[l]), every]
	return "%d dmg every %.2fs" % [dm, every]
