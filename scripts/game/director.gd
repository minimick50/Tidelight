class_name Director
extends Node
# Runs the night: waves, tide flip at midnight, enemies, towers and the lighthouse beam.

signal night_won
signal night_lost
signal wave_started(i, n)
signal midnight
signal leaked(dmg)
signal killed(e)
signal lantern_snuffed(l)
signal struck(pos)

var world: World
var fx: Fx
var enemies: Array = []
var towers := {}
var phase := "day"
var low := true
var waves: Array = []
var wave := -1
var spawn_list: Array = []
var spawn_t := 0.0
var gap_t := 0.0
var beam_tick := 0.0
var day := 1
var night_time := 0.0
var cam: Cam3D
var boss_ref: Enemy = null
var min_rem := INF
var stat_tick := 0
# designed nights (see Nights)
var mods: Array = []
var stats := {}
var flares := 0
var sky: NightSky
var strike_t := 0.0
var sea_strike_t := 0.0
var flare_zones: Array = []     # [{pos, t}]: flare light that makes creatures flinch
var dark: Array = []            # road lanterns snuffed by moths tonight
var lantern_epoch := 0          # bumped whenever a lantern goes out or comes back
var _snuff_turn := 0
var tough := 1.0                # how tough tonight's creatures are (Settings: Nights)
var shutters := 0               # creatures the storm shutters will still turn away tonight

const FLARE_LIGHT := 6.0
const FLARE_R := 4.5
const DARK_R := 3.6

func setup(w: World, f: Fx, c: Cam3D) -> void:
	world = w
	fx = f
	cam = c
	sky = NightSky.new()
	world.add_child(sky)
	sky.setup(w, c, f)

func has_mod(m: String) -> bool:
	return m in mods

func tide_low() -> bool:
	return low

static func dusk_low(d: int) -> bool:
	return d % 2 == 1

# lanes creatures can use tonight at the current tide
func open_lanes() -> Array:
	var out: Array = []
	for k in world.lanes:
		if world.lane_open(k, low):
			out.append(k)
	return out

func tide_lane_name(is_low: bool) -> String:
	for k in world.lanes:
		var l: Dictionary = world.lanes[k]
		if l.rule == ("low" if is_low else "high") and G.zone_open(int(l.zone)):
			return k
	return ""

func road_length() -> float:
	return float(world.lanes.road.len)

# ---------- waves ----------
static func budget(d: int) -> float:
	var b := 8.0 + 3.2 * d
	if G.is_spring(d):
		b *= 1.25
	if d == 10:
		b *= 1.3
	b *= float(Nights.info(d).k)
	if Nights.has(d, "swarm"):
		b *= 1.15
	return b * float(G.night_level().many)

# on a crab run every Driftwood Crab is a small, quick one worth half the points
static func pts_of(d: int, k: String) -> float:
	if k == "crab" and Nights.has(d, "swarm"):
		return 0.5
	return float(G.ENEMIES[k].pts)

static func plan(d: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7919 * d + 13
	var kinds: Array = []
	for k in G.ENEMY_UNLOCK:
		if d >= int(G.ENEMY_UNLOCK[k]):
			kinds.append(k)
	var weights := {"crab": 3.0, "urchin": 2.0, "bellcrab": 1.2, "moth": 1.4}
	if Nights.has(d, "swarm"):
		weights.crab = 9.0
	if Nights.has(d, "snuffers"):
		weights.moth = 2.2
	if Nights.has(d, "ironshell"):
		weights.bellcrab = 2.0
	var b := budget(d)
	var shares := [0.27, 0.33, 0.40]
	var out: Array = []
	for w in 3:
		var left: float = b * shares[w]
		var star := Nights.named(d)
		if w == 2 and not star.is_empty():
			left = maxf(1.0, left - pts_of(d, star.k) * float(star.hp))
		var list: Array = []
		var guard := 0
		while left > 0.4 and guard < 200:
			guard += 1
			var tot := 0.0
			var opts: Array = []
			for k in kinds:
				var pts: float = pts_of(d, k)
				if pts <= left + 0.5:
					var wt: float = weights[k]
					if d >= int(G.ENEMY_UNLOCK[k]) + 3:
						wt *= 1.3
					if w == 0 and k == "bellcrab":
						wt *= 0.4
					opts.append([k, wt])
					tot += wt
			if opts.is_empty():
				break
			var r := rng.randf() * tot
			var pick: String = opts[0][0]
			for o in opts:
				r -= o[1]
				if r <= 0.0:
					pick = o[0]
					break
			list.append(pick)
			left -= pts_of(d, pick)
		if G.is_boss(d) and w == 2:
			list.append("boss")
		out.append(list)
	return out

static func preview(d: int) -> Dictionary:
	var c := {}
	for w in plan(d):
		for k in w:
			c[k] = int(c.get(k, 0)) + 1
	return c

func start_night(d: int) -> void:
	day = d
	phase = "night"
	waves = plan(d)
	tough = float(G.night_level().tough)
	wave = -1
	gap_t = 2.5
	spawn_list.clear()
	night_time = 0.0
	min_rem = INF
	low = dusk_low(d)
	world.set_tide(World.LOW_TIDE if low else World.HIGH_TIDE)
	for tw in towers.values():
		tw.cd = randf_range(0.2, 0.8)
	mods = Nights.mods(d).duplicate()
	stats = {"spawned": 0, "kills": 0, "leaked": 0, "light_lost": 0, "dmg": {}, "flares": 0, "snuffed": 0,
		"relit": 0, "struck": 0, "brass": 0, "light_start": int(G.state.light), "top_kill": ""}
	flares = flares_max()
	shutters = Trader.SHUTTERS if Trader.on("shutters") else 0
	strike_t = randf_range(4.0, 7.0)
	sea_strike_t = 1.5
	flare_zones.clear()
	dark.clear()
	_snuff_turn = 0
	lantern_epoch += 1
	sky.begin(mods)

func end_night() -> void:
	mods = []
	sky.end()
	flare_zones.clear()
	for l in dark:
		world.set_lantern(l, true)
	dark.clear()
	lantern_epoch += 1

func flares_max() -> int:
	return 1 + (1 if int(G.state.lighthouse) >= 2 else 0) + (1 if has_mod("swarm") else 0) + Trader.flares()

func _next_wave() -> void:
	wave += 1
	if wave == 2:
		low = not low
		world.set_tide(World.LOW_TIDE if low else World.HIGH_TIDE)
		for e in enemies.duplicate():
			if is_instance_valid(e):
				e.on_tide_changed(low)
		midnight.emit()
	spawn_list = waves[wave].duplicate()
	spawn_list.sort_custom(func(a, b): return G.ENEMIES[a].pts < G.ENEMIES[b].pts)
	if wave == waves.size() - 1 and not Nights.named(day).is_empty():
		spawn_list.append("named")
	if has_mod("swarm") and wave == 0:
		Audio.sfx("clatter")
	spawn_t = 0.0
	wave_started.emit(wave, waves.size())

func _physics_process(delta: float) -> void:
	if phase != "night":
		return
	night_time += delta
	stat_tick += 1
	if stat_tick % 6 == 0:
		for e in enemies:
			if is_instance_valid(e) and not e.fly:
				min_rem = minf(min_rem, e.remaining())
	if spawn_list.is_empty():
		if wave >= waves.size() - 1:
			if enemies.is_empty():
				phase = "won"
				night_won.emit()
				return
		else:
			var alive := enemies.size()
			gap_t -= delta * (2.5 if alive == 0 else 1.0)
			if gap_t <= 0.0:
				gap_t = 9.0
				_next_wave()
	else:
		spawn_t -= delta
		if spawn_t <= 0.0:
			var k: String = spawn_list.pop_front()
			if k == "named":
				spawn_named()
			else:
				spawn(k)
			spawn_t = maxf(0.55, 1.35 - day * 0.035)
			if k == "bellcrab":
				spawn_t += 0.6
			if k == "crab" and has_mod("swarm"):
				spawn_t *= 0.5
	_beam(delta)
	for z in flare_zones.duplicate():
		z.t -= delta
		if z.t <= 0.0:
			flare_zones.erase(z)
	if has_mod("storm"):
		strike_t -= delta
		if strike_t <= 0.0:
			strike_t = randf_range(6.0, 10.0)
			_lightning()
		sea_strike_t -= delta
		if sea_strike_t <= 0.0:
			sea_strike_t = randf_range(3.0, 7.5)
			sky.sea_strike()

var _lane_turn := 0

func _pick_lane(k: String) -> String:
	if k == "boss":
		return "road"
	var side: Array = []
	if tide_lane_name(low) != "":
		side.append(tide_lane_name(low))
	if G.zone_open(3):
		side.append("west")
	if side.is_empty():
		return "road"
	_lane_turn += 1
	# about half of each wave takes the side lanes: the tide's, and the West Causeway once it is open
	return side[(_lane_turn / 2) % side.size()] if _lane_turn % 2 == 0 else "road"

func spawn(k: String, at_lane := "", at_dist := -1.0) -> Enemy:
	var e := Enemy.new()
	world.units.add_child(e)
	e.setup(k, self, day)
	e.died.connect(_on_died)
	e.leaked.connect(_on_leaked)
	if k == "crab" and has_mod("swarm"):
		e.make_small()
	if has_mod("ironshell") and not e.fly and k != "boss":
		e.armor = minf(0.8, e.armor + 0.15)
		e.pup.set_param("tint", Color(0.82, 0.86, 1.0, 1.0))
	stats.spawned = int(stats.get("spawned", 0)) + 1
	if e.fly:
		# lantern moths come in over the clouds from the north-west and north, and the west once it is open
		var starts := [Vector3(randf_range(-46, -34), 0, randf_range(-30, -16)), Vector3(randf_range(-12, 12), 0, -34.0), Vector3(-48.0, 0, randf_range(-4, 12))]
		var from: Vector3 = starts[randi() % (3 if G.zone_open(3) else 2)]
		from.y = MapData.PLATEAU
		var l = null
		if has_mod("snuffers"):
			_snuff_turn += 1
			if _snuff_turn % 2 == 1:
				l = _lantern_for(from)
		if l != null:
			# a snuffer: it goes for a road lantern first, puts it out, then heads for the lighthouse
			e.snuff_target = l
			e.start_flying(from, (l.pos as Vector3) + Vector3(0, 0.5, 0))
			e.pup.set_param("tint", Color(0.7, 0.55, 0.9, 1.0))
		else:
			e.start_flying(from, MapData.DOOR + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.4, 0.4)))
	else:
		var ln := at_lane if at_lane != "" else _pick_lane(k)
		e.start_on_lane(ln, maxf(0.0, at_dist))
		if at_dist < 0.0 and world.tide - e.position.y > 0.1:
			fx.splash(e.position)
	enemies.append(e)
	if k == "boss":
		boss_ref = e
	if not G.state.seen.has(k):
		G.state.seen[k] = true
	return e

signal named_came(e)

func spawn_named() -> Enemy:
	var n := Nights.named(day)
	var e := spawn(str(n.k))
	e.make_named(n)
	boss_ref = e
	cam.shake = maxf(cam.shake, 0.4)
	Audio.sfx("roar", 0.8)
	named_came.emit(e)
	return e

func _on_died(e: Enemy) -> void:
	enemies.erase(e)
	if e.title != "":
		var gl := int(Nights.named(day).get("glass", 1))
		G.add("glass", gl)
		stats.named = {"name": e.title, "glass": gl}
		if not e.title in G.state.named:
			G.state.named.append(e.title)
		fx.ring(e.global_position, 4.0, Color(0.5, 0.95, 0.9, 1.0), 0.8)
		fx.text(e.hit_point() + Vector3(0, 1.5, 0), "+%d sea glass" % gl, Color(0.55, 0.95, 0.88), 28)
		cam.shake = maxf(cam.shake, 0.6)
	var r := int(G.ENEMIES[e.kind].reward)
	if e.small:
		r = 3
	if G.has_pet("puffer"):
		r = int(round(r * 1.1))
	G.add("brass", r)
	G.state.kills = int(G.state.kills) + 1
	stats.kills = int(stats.get("kills", 0)) + 1
	stats.brass = int(stats.get("brass", 0)) + r
	if e.last_src != "":
		var kk: Dictionary = stats.get("kills_by", {})
		kk[e.last_src] = int(kk.get(e.last_src, 0)) + 1
		stats.kills_by = kk
	fx.death(e.global_position, true)
	fx.text(e.hit_point() + Vector3(0, 0.6, 0), "+%d" % r, Color(1.0, 0.82, 0.38))
	Audio.sfx("pop")
	killed.emit(e)
	if e.kind == "boss":
		cam.shake = 1.5

func _on_leaked(e: Enemy) -> void:
	enemies.erase(e)
	# nothing survives the One-Clawed Wreck reaching the door
	var dmg := int(G.state.light) if e.kind == "boss" else int(G.ENEMIES[e.kind].dmg) * (2 if e.title != "" else 1)
	# storm shutters from Old Wen turn the first few away
	if e.kind != "boss" and shutters > 0:
		shutters -= 1
		dmg = 0
		stats.shut_out = int(stats.get("shut_out", 0)) + 1
	G.state.light = maxi(0, int(G.state.light) - dmg)
	stats.leaked = int(stats.get("leaked", 0)) + 1
	stats.light_lost = int(stats.get("light_lost", 0)) + dmg
	G.changed.emit()
	fx.ring(MapData.DOOR, 4.0, Color(0.6, 0.3, 1.0, 1.0), 0.7)
	fx.text(world.lamp_pos() + Vector3(0, -1.5, 0), "-%d Light" % dmg if dmg > 0 else "The shutters held", Color(0.8, 0.6, 1.0) if dmg > 0 else Color(1.0, 0.85, 0.5), 30)
	world.flash_light(MapData.DOOR + Vector3(0, 1.0, 0), 7.0, 4.0, Color(0.6, 0.3, 1.0), 0.6)
	cam.shake = 0.6
	Audio.sfx("hurt")
	leaked.emit(dmg)
	if int(G.state.light) <= 0 and phase == "night":
		phase = "lost"
		night_lost.emit()

func _beam(delta: float) -> void:
	beam_tick -= delta
	if beam_tick > 0.0:
		return
	beam_tick = 0.1
	var fwd := world.beam_dir()
	var lvl := int(G.state.lighthouse)
	var dps := 6.0 + 6.0 * (lvl - 1)
	var reach := 17.0 + 3.0 * (lvl - 1)
	if G.has_relic("lens"):
		dps *= 1.5
		reach += 3.0
	for e in enemies.duplicate():
		if not is_instance_valid(e) or e.dead or not e.visible:
			continue
		var ep: Vector3 = e.global_position
		var v := Vector2(ep.x - MapData.LH.x, ep.z - MapData.LH.z)
		var dist := v.length()
		if dist > reach or v.length() < 4.0:
			continue
		if fwd.dot(v.normalized()) > 0.93:
			e.hurt(dps * 0.1 * 4.0, "beam")
			if randf() < 0.3:
				fx.sparks(e.hit_point(), Color(1.0, 0.9, 0.6))

func boss_slam(pos: Vector3) -> void:
	fx.ring(pos, 7.0, Color(0.6, 0.3, 1.0, 1.0), 0.8)
	fx.splash(pos)
	cam.shake = 1.0
	Audio.sfx("slam")
	for tw in towers.values():
		if Tower.flat_dist(tw.position, pos) < 7.5:
			tw.disabled = 2.5
			fx.text(tw.top() + Vector3(0, 0.5, 0), "stunned", Color(0.75, 0.6, 1.0), 20)

func boss_spawn(b: Enemy) -> void:
	for i in 3:
		var e := spawn("crab", b.lane, maxf(0.0, b.dist - randf_range(0.2, 1.2)))
		e.lateral = randf_range(-0.9, 0.9)
	fx.puff(b.hit_point(), Color(0.55, 0.3, 0.8, 0.8), 14, 1.0)

func clear_enemies() -> void:
	for e in enemies:
		if is_instance_valid(e):
			e.queue_free()
	enemies.clear()

func place_tower(pad: Dictionary, kind: String, level := 0) -> Tower:
	var tw := Tower.new()
	world.units.add_child(tw)
	tw.setup(kind, level, pad, self)
	towers[int(pad.index)] = tw
	pad.tower = tw
	return tw

func remove_tower(pad: Dictionary) -> void:
	var tw: Tower = towers.get(int(pad.index))
	if tw:
		tw.queue_free()
	towers.erase(int(pad.index))
	pad.tower = null

# ---------- damage book-keeping for the night report ----------
func note_dmg(src: String, amount: float) -> void:
	if phase != "night" or src == "":
		return
	var d: Dictionary = stats.get("dmg", {})
	d[src] = float(d.get(src, 0.0)) + amount
	stats.dmg = d

# ---------- what slows or speeds a creature tonight ----------
func speed_k(e: Enemy) -> float:
	var k := 1.0
	if not dark.is_empty() and not e.fly:
		for l in dark:
			if Tower.flat_dist(e.position, l.pos) < DARK_R:
				k *= 1.25
				break
	for z in flare_zones:
		if Tower.flat_dist(e.position, z.pos) < FLARE_R + 1.5:
			k *= 0.65
			break
	return k

# how far each defence reaches tonight
func range_k(tw: Tower) -> float:
	var k := 1.0
	if has_mod("fog") and not tw.kind in ["lamp", "bell"]:
		k *= 0.85
	if has_mod("storm") and tw.kind == "bell":
		k *= 1.1
	if tw.near_lantern():
		k *= 1.16 if G.has_relic("wick") else 1.08
	return k

func rate_k(tw: Tower) -> float:
	if has_mod("storm") and (tw.kind == "harpoon" or tw.kind == "watch"):
		return 1.15
	if tw.kind == "bell" and Trader.on("rope"):
		return 0.8
	return 1.0

# ---------- the signal flare ----------
func fire_flare(at: Vector3) -> bool:
	if flares <= 0 or phase != "night":
		return false
	flares -= 1
	stats.flares = int(stats.get("flares", 0)) + 1
	sky.launch_flare(world.lamp_pos() + Vector3(0, 0.6, 0), at, _flare_land)
	return true

func _flare_land(at: Vector3) -> void:
	var dmg := 60.0 + 9.0 * day
	var caught := 0
	for e in enemies.duplicate():
		if not is_instance_valid(e) or e.dead or not e.visible:
			continue
		if Tower.flat_dist(e.global_position, at) < FLARE_R:
			caught += 1
			e.hurt(dmg, "flare")
			if is_instance_valid(e) and not e.dead and not e.fly:
				e.stun = maxf(e.stun, 1.2)
	stats.flare_best = maxi(int(stats.get("flare_best", 0)), caught)
	flare_zones.append({"pos": at, "t": FLARE_LIGHT})
	Audio.sfx("pop")

# ---------- lightning on storm nights ----------
func _lightning() -> void:
	var cands: Array = []
	for e in enemies:
		if is_instance_valid(e) and not e.dead and e.visible and not e.fly and e.in_water < 0.1:
			cands.append(e)
	if cands.is_empty():
		sky.sea_strike()
		return
	var tgt: Enemy = cands[randi() % cands.size()]
	var at := tgt.global_position
	sky.strike(at, true)
	stats.struck = int(stats.get("struck", 0)) + 1
	var dmg := 80.0 + 12.0 * day
	for e in enemies.duplicate():
		if not is_instance_valid(e) or e.dead or e.fly:
			continue
		if Tower.flat_dist(e.global_position, at) < 1.9:
			e.hurt(dmg, "storm")
			if is_instance_valid(e) and not e.dead:
				e.stun = maxf(e.stun, 0.8)
	struck.emit(at)

# ---------- road lanterns and the moths that snuff them ----------
func _lantern_for(from: Vector3):
	var lit: Array = []
	for l in world.lanterns:
		if l.get("on", true) and not l.get("snuffed", false) and int(l.zone) != 0:
			lit.append(l)
	if lit.is_empty():
		return null
	lit.sort_custom(func(a, b): return Tower.flat_dist(a.pos, from) < Tower.flat_dist(b.pos, from))
	return lit[randi() % mini(4, lit.size())]

func snuff_lantern(l: Dictionary) -> void:
	if l.get("snuffed", false):
		return
	if Trader.on("proof"):
		# moth-proof glass: it beats its wings on it and gives up
		stats.proofed = int(stats.get("proofed", 0)) + 1
		fx.sparks((l.pos as Vector3) + Vector3(0, 0.9, 0), Color(0.7, 0.95, 1.0))
		Audio.sfx("pop", 0.5)
		return
	world.set_lantern(l, false)
	dark.append(l)
	lantern_epoch += 1
	stats.snuffed = int(stats.get("snuffed", 0)) + 1
	fx.puff((l.pos as Vector3) + Vector3(0, 0.8, 0), Color(0.3, 0.2, 0.4, 0.8), 10, 0.6)
	Audio.sfx("snuff")
	lantern_snuffed.emit(l)

func relight_lantern(l: Dictionary) -> void:
	if not l.get("snuffed", false):
		return
	world.set_lantern(l, true)
	dark.erase(l)
	lantern_epoch += 1
	stats.relit = int(stats.get("relit", 0)) + 1
	fx.ring(l.pos, 2.5, Color(1.0, 0.8, 0.45, 1.0), 0.5)
	fx.sparks((l.pos as Vector3) + Vector3(0, 0.8, 0), Color(1.0, 0.8, 0.4))
	Audio.sfx("light")
