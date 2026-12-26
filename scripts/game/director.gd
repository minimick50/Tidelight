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
signal burned(tw)          # raiders have set a defence alight
signal unburned(tw)
signal ship_came(e)
signal lantern_relit(l)
signal grabbed(tw)           # an Anchor Squid has hold of a defence
signal hollow_comes_down(e)
signal tolled()              # the drowned bell has rung
signal shard_grew(s)         # dark crystal beside a road
signal shard_broke(s)
signal crust_gone(e)         # a piece has come off the First Keeper
signal knelt(p, yaw)         # ...and he has come to the end of it
signal sealed(tw)            # shut under wax, until the Keeper knocks it off
signal unsealed(tw)
signal coat_gone(e, left)    # a boss of the last chapters has lost a piece
signal boss_says(e, what, n) # ...or done something worth a line
signal tide_called()
signal left_us(e)            # one that is not killed: it is itself again, and goes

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
var dares: Array = []            # the dark lanterns that hang out tonight (Dares)
var box: Array = []              # what has been taken out of the glass box for tonight (GlassBox)
var sky: NightSky
var strike_t := 0.0
var sea_strike_t := 0.0
var flare_zones: Array = []     # [{pos, t, r, kind}]: the light of a flare that is still coming down
var dark: Array = []            # road lanterns snuffed by moths tonight
var lantern_epoch := 0          # bumped whenever a lantern goes out or comes back
var _snuff_turn := 0
var waiting := 0                # something is on its way that has not been put in the water yet
var voices := Voices.new(self)    # what they sound like
var tough := 1.0                # how tough tonight's creatures are (Settings: Nights)
var shutters := 0               # creatures the storm shutters will still turn away tonight

# What there is in the lamp room to fire: from which day, how far it reaches (times flare_r), how many seconds it burns
const STARLIT := 2.0             # how much harder everything hits in the light of a star shell
const STARLIT_BOSS := 1.5
const FLARES := {
	"red": {"name": "Red flare", "from": 1, "r": 1.0, "light": 6.0, "col": Color(1.0, 0.55, 0.50), "does": "burns and stuns whatever is under it"},
	"star": {"name": "Star shell", "from": 17, "r": 1.5, "light": 12.0, "col": Color(1.0, 0.92, 0.70), "does": "nothing hides in its light, and everything hits twice as hard"},
	"moon": {"name": "Moon flare", "from": 36, "r": 1.6, "light": 10.0, "col": Color(0.60, 0.86, 1.0), "does": "everything stops and stares, and what flies comes down to look"},
}
const FLARE_R := 4.5
const DARK_R := 3.6
const AFLOAT := ["skipper", "buoy", "stalker", "wreckback"]      # what comes by the Landing rather than the roads
const AT_ONCE := {"brig": 1, "wreckback": 2, "rowboat": 5, "saltback": 2, "ragwing": 1, "graveeel": 2, "squid": 1, "mistbuoy": 3, "ramhead": 2, "glassback": 3, "suit": 5, "tern": 3, "kelpwife": 2, "strider": 1,
	"sealserpent": 2, "pipecroc": 2, "bellowfish": 2, "treelobster": 1, "drillmole": 2, "waxseal": 3, "inkwell": 3, "lacemoth": 3, "cloudram": 2, "raiddiver": 3, "cook": 4, "pursebeast": 2, "spikemine": 4,
	"kingfisher": 4, "brollybat": 4, "whistlebird": 2, "jestercrab": 5, "wickrat": 5}      # no more than this many of the big ones in a wave (one more near the end)
const FLOCK := 5                 # Shard Terns come this many at a time
const SHARD_R := 4.6             # how far a dark crystal shields things
const BEAM_HOLD := 6.0           # seconds the beam can be held by hand, and how long until it can be again
const BEAM_REST := 32.0
const HELD_K := 2.6              # how much hotter it burns while somebody is holding it
const MIST_R := 3.0              # how far a Mist Buoy's mist reaches
const BOOM := 8                  # Light the Harbour Boom saves in a night
var gust_t := 0.0                # until the gale blows the next lantern out
var boom := 0
var toll_t := 0.0                # until the drowned bell rings again
var hurry := 0.0                 # ...and how much longer everything hurries because of it
var shards: Array = []           # dark crystals beside the roads: [{pos, node, t, light}]
var guard := false               # the Bell Guard has not used its strength this wave
var beam_left := 0.0             # how much longer the beam can be held
var beam_rest := 0.0
var holding := false
var noise := 0.0                 # while the organ plays, aimed shots go wide
var rush := 0.0                  # the Tide Wheel is turning: everything works faster
var wedges := 0                  # creatures the Door Wedges will still stop
var reserve := false             # the Reserve Lamp has not been needed yet
var ally_left := 0               # times the serpent will still come tonight
var ally: Puppet = null
var ally_t := 0.0
var ally_at := Vector3.ZERO
var field: Field                # what the later defences leave on the roads
var clocks := false              # there is a Slow Clock about: everything remembers where it has been
var finds := 0                   # what has fallen within reach of a crane tonight
var beach_d := 0.0              # how far along the Landing the boats run aground

func setup(w: World, f: Fx, c: Cam3D) -> void:
	world = w
	fx = f
	fx.dir = self
	field = Field.new(self)
	var bd := INF
	var lp: PackedVector3Array = world.lanes.landing.pts
	for i in lp.size():
		var dd := Tower.flat_dist(lp[i], MapData.BEACH)
		if dd < bd:
			bd = dd
			beach_d = world.lanes.landing.cum[i]
	cam = c
	sky = NightSky.new()
	world.add_child(sky)
	sky.setup(w, c, f)

func dared(k: String) -> bool:
	return k in dares

func boxed(k: String) -> bool:
	return k in box

func has_mod(m: String) -> bool:
	return m in mods

static func dusk_low(d: int) -> bool:
	return d % 2 == 1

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
	var b := 8.0 + 3.2 * (d if not LongWatch.on(d) else LongWatch.budget_day(d))
	if G.is_spring(d):
		b *= 1.25
	if d == 10:
		b *= 1.3
	b *= float(Nights.info(d).k)
	if Nights.has(d, "swarm"):
		b *= 1.15
	return b * G.night_many(d)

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
	var mix: Dictionary = Nights.info(d).get("mix", {})
	if not mix.is_empty():
		weights = mix.duplicate()
		kinds = mix.keys()
	else:
		if Nights.has(d, "swarm"):
			weights.crab = 9.0
		if Nights.has(d, "snuffers"):
			weights.moth = 2.2
		if Nights.has(d, "ironshell"):
			weights.bellcrab = 2.0
	var b := budget(d)
	var shares := waves_of(d)
	var last := shares.size() - 1
	var out: Array = []
	for w in shares.size():
		var left: float = b * shares[w]
		var star := Nights.named(d)
		if w == last and not star.is_empty():
			left = maxf(1.0, left - pts_of(d, star.k) * float(star.hp))
		var list: Array = []
		var guard := 0
		while left > 0.4 and guard < 200:
			guard += 1
			var tot := 0.0
			var opts: Array = []
			for k in kinds:
				var pts: float = pts_of(d, k)
				if AT_ONCE.has(k) and list.count(k) >= int(AT_ONCE[k]) + (1 if d >= 37 else 0):
					continue
				if pts <= left + 0.5:
					var wt: float = weights.get(k, 1.0)
					if mix.is_empty() and d >= int(G.ENEMY_UNLOCK[k]) + 3:
						wt *= 1.3
					if w == 0 and k in ["bellcrab", "wreckback", "brig", "saltback", "ragwing", "ramhead", "strider", "treelobster", "cloudram", "sealserpent", "pipecroc", "pursebeast"]:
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
		# never a night without the thing it is about
		var must: String = Nights.info(d).get("must", "")
		if must != "" and w == last and not must in list:
			list.append(must)
		if G.is_boss(d) and w == last:
			list.append(str(Nights.boss(d).k))
		out.append(list)
	return out

# how much of the night each wave is: three of them in chapter 1, then one more in each chapter
static func waves_of(d: int) -> Array:
	if d > 3 * G.CHAPTER_DAYS:
		return [0.11, 0.13, 0.15, 0.17, 0.20, 0.24]
	return [0.27, 0.33, 0.40] if d <= G.CHAPTER_DAYS else ([0.19, 0.24, 0.26, 0.31] if d <= 2 * G.CHAPTER_DAYS else [0.14, 0.17, 0.20, 0.22, 0.27])

# the wave the tide turns on: the third, or the fourth when there are six
static func flips(d: int) -> int:
	return 3 if waves_of(d).size() > 5 else 2

# the tide turns at the start of this wave: once a night, or twice under two moons
static func turns(d: int, w: int) -> bool:
	return w == flips(d) if not Nights.has(d, "twin") else w in [2, 4]

static func preview(d: int) -> Dictionary:
	var c := {}
	for w in plan(d):
		for k in w:
			c[k] = int(c.get(k, 0)) + (FLOCK if k == "tern" else 1)
	return c

func start_night(d: int) -> void:
	day = d
	phase = "night"
	waves = plan(d)
	voices.dusk()
	tough = G.night_tough(d) * float(Nights.info(d).get("tough", 1.0))
	wave = -1
	waiting = 0
	gap_t = 2.5
	spawn_list.clear()
	night_time = 0.0
	min_rem = INF
	last_came = 0.0
	patience = 1.0
	low = dusk_low(d)
	world.set_tide(World.LOW_TIDE if low else World.HIGH_TIDE)
	for tw in towers.values():
		tw.cd = randf_range(0.2, 0.8)
	mods = Nights.mods(d).duplicate()
	mods.append_array(dares.filter(func(k): return k in Nights.MODS))
	if dared("thick"):
		tough *= 1.25
	if dared("many"):
		_crowd(0.20)
	if dared("candle"):
		G.state.light = ceili(int(G.state.light) * 0.5)
		G.changed.emit()
	stats = {"spawned": 0, "kills": 0, "leaked": 0, "light_lost": 0, "dmg": {}, "flares": 0, "snuffed": 0,
		"relit": 0, "struck": 0, "brass": 0}
	finds = 0
	fell = []
	field.clear()
	if boxed("oil"):
		G.state.light = int(G.state.light) + ceili(int(G.state.light_max) * GlassBox.OIL)
		G.changed.emit()
	flares = flares_max(d) + int(boxed("flare")) if not dared("noflare") else 0
	shutters = Trader.SHUTTERS if Trader.on("shutters") else 0
	strike_t = randf_range(4.0, 7.0)
	sea_strike_t = 1.5
	gust_t = randf_range(9.0, 14.0)
	boom = BOOM if G.built("boom") else 0
	toll_t = randf_range(13.0, 18.0)
	hurry = 0.0
	beam_left = hold_max()
	beam_rest = 0.0
	holding = false
	guard = G.has_pet("bellguard")
	noise = 0.0
	rush = 0.0
	wedges = 2 if G.built("wedges") else 0
	reserve = G.built("reserve")
	ally_left = 1 + LongWatch.have("serpent") + int(boxed("call")) if bool(G.state.get("ally", false)) else 0
	_sings()
	flare_zones.clear()
	dark.clear()
	_snuff_turn = 0
	lantern_epoch += 1
	sky.begin(mods)
	if dared("blackout"):
		# the road lanterns with it: they can be lit again, one at a time
		for l in world.lanterns:
			if l.get("on", true) and not l.get("snuffed", false):
				world.set_lantern(l, false)
				dark.append(l)
				lantern_snuffed.emit(l)

func end_night() -> void:
	mods = []
	field.clear()
	noise = 0.0
	_ally_goes()
	let_beam_go()
	for s in shards.duplicate():
		break_shard(s, true)
	sky.end()
	flare_zones.clear()
	for l in dark:
		world.set_lantern(l, true)
	dark.clear()
	for tw in towers.values():
		if tw.burning > 0.0:
			tw.douse(false)
		if tw.sealed > 0.0:
			tw.break_seal()
		tw.inked = 0.0
	lantern_epoch += 1

static func flares_max(d: int) -> int:
	return (1 + (1 if int(G.state.lighthouse) >= 2 else 0) + (1 if Nights.has(d, "swarm") else 0) + Trader.flares() + (1 if G.has_relic("mirror") else 0)
		+ (1 if G.woken("mirror") else 0) + (1 if G.built("rocket") else 0) + (1 if G.has_pet("angler") else 0) + LongWatch.have("flare"))

static func flare_r() -> float:
	return FLARE_R * (1.5 if G.built("rocket") else 1.0)

func _next_wave() -> void:
	wave += 1
	guard = G.has_pet("bellguard")
	if turns(day, wave):
		_turn_tide()
		midnight.emit()
		if G.has_relic("moonbook") and wave == flips(day):
			G.state.light = mini(int(G.state.light_max), int(G.state.light) + (5 if G.woken("moonbook") else 2))
			G.changed.emit()
	spawn_list = waves[wave].duplicate()
	spawn_list.sort_custom(func(a, b): return G.ENEMIES[a].pts < G.ENEMIES[b].pts)
	if wave == waves.size() - 1 and not Nights.named(day).is_empty():
		spawn_list.append("named")
	if wave == waves.size() - 1 and dared("friend"):
		spawn_list.append("friend")
	if has_mod("swarm") and wave == 0:
		Audio.sfx("clatter")
	if has_mod("shards"):
		_grow_shards(2 if wave < 3 else 3)
	spawn_t = 0.0
	wave_started.emit(wave, waves.size())

# The next wave can be called before it is due, once everything in this one has come ashore: a little brass for whoever dares
func can_call() -> bool:
	return phase == "night" and spawn_list.is_empty() and wave >= 0 and wave < waves.size() - 1 and gap_t > 0.5

static func call_pay(d: int) -> int:
	return 2 + mini(G.chapter(d), 6)

func call_wave() -> int:
	if not can_call():
		return 0
	var pay := call_pay(day)
	gap_t = GAP
	_next_wave()
	G.add("brass", pay)
	stats.brass = int(stats.get("brass", 0)) + pay
	stats.called = int(stats.get("called", 0)) + 1
	return pay

func _turn_tide() -> void:
	low = not low
	world.set_tide(World.LOW_TIDE if low else World.HIGH_TIDE)
	if G.built("tidewheel"):
		rush = 20.0
	for e in enemies.duplicate():
		if is_instance_valid(e):
			e.on_tide_changed(low)

# so much more of whatever was coming, big and small alike, but no more ships and not more of the great ones
func _crowd(by: float) -> void:
	for w in waves:
		var l: Array = w.filter(func(k): return not k in Enemy.BOSSES and not G.ENEMIES[k].get("ship", false))
		if l.is_empty():
			continue
		var more: float = w.reduce(func(a, k): return a + float(G.ENEMIES[k].pts), 0.0) * by
		while more > 0.0:
			var k: String = l[randi() % l.size()]
			w.append(k)
			more -= float(G.ENEMIES[k].pts)

# How well creatures still put up with being stunned, netted, frozen, frightened and pushed about: 1 until a good while after the
# last of them has come, then less and less, so that no night can go on for ever
const GRACE := 150.0
const GAP := 9.0                 # seconds between the last of one wave and the first of the next; less when nothing is left ashore
const TIRED := 120.0
var last_came := 0.0
var patience := 1.0

func _physics_process(delta: float) -> void:
	if phase != "night":
		return
	if not spawn_list.is_empty() or wave < waves.size() - 1:
		last_came = night_time
		patience = 1.0
	else:
		patience = clampf(1.0 - (night_time - last_came - GRACE) / TIRED, 0.0, 1.0)
	noise = maxf(0.0, noise - delta)
	rush = maxf(0.0, rush - delta)
	voices.tick(delta)
	if ally:
		_ally(delta)
	night_time += delta
	stat_tick += 1
	if stat_tick % 6 == 0:
		_mists()
		_shields()
	if stat_tick % 20 == 0:
		_sings()
		for e in enemies:
			if is_instance_valid(e) and not e.fly and e.kind != "squid":
				min_rem = minf(min_rem, e.remaining())
	if spawn_list.is_empty():
		if wave >= waves.size() - 1:
			if enemies.is_empty() and waiting == 0:
				phase = "won"
				night_won.emit()
				return
		else:
			var alive := enemies.size()
			gap_t -= delta * (2.5 if alive == 0 else 1.0)
			if gap_t <= 0.0:
				gap_t = GAP if not dared("close") else 0.6
				_next_wave()
	else:
		spawn_t -= delta
		if spawn_t <= 0.0:
			var k: String = spawn_list.pop_front()
			if k == "named":
				spawn_named(Nights.named(day))
			elif k == "friend":
				spawn_named(Dares.friend(day))
			else:
				spawn(k)
			spawn_t = maxf(0.55, 1.35 - day * 0.035)
			if k == "bellcrab":
				spawn_t += 0.6
			elif k in ["rowboat", "brig", "wreckback", "flagship", "saltback", "ragwing", "squid", "ramhead", "strider", "tern", "kelpwife", "treelobster", "cloudram", "pipecroc", "sealserpent"]:
				spawn_t += 1.6
			if k == "crab" and has_mod("swarm"):
				spawn_t *= 0.5
	field.tick(delta)
	_beam(delta)
	_chapter4(delta)
	for z in flare_zones.duplicate():
		z.t -= delta
		if z.kind == "star" and stat_tick % 20 == 0:
			for e in around(z.pos, z.r):
				e.shown = maxf(e.shown, 1.0)
				e.burn_mist(0.35)
		elif z.kind == "moon":
			for e in enemies:
				if is_instance_valid(e) and not e.dead and not e.ship and not e.kind in Enemy.BOSSES and Tower.flat_dist(e.position, z.pos) < z.r:
					e.gaping = 0.25
		if z.t <= 0.0:
			flare_zones.erase(z)
	if has_mod("gale"):
		gust_t -= delta
		if gust_t <= 0.0:
			gust_t = randf_range(11.0, 17.0)
			_gust()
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
var _sea_turn := 0
var _swell_turn := 0

func _pick_lane(k: String) -> String:
	if k == "boss":
		return "road"
	if k == "brig" or k == "flagship":
		return "channel"
	if k == "rowboat" or k == "captain":
		return "landing"
	if k == "hollow":
		return "gale"
	var own: String = {"whale": "swell", "serpent": "swell", "puppeteer": "west", "walkingtree": "north", "organfish": "landing", "moonammonite": "gale", "galebird": "gale", "lionship": "channel",
		"liondeck": "channel", "steamer": "landing", "falselight": "road"}.get(k, "")
	if own != "":
		return own
	if k == "bellowfish":
		_sea_turn += 1
		return ["road", "gale", "north", "west"][_sea_turn % 4]
	if k in ["sealserpent", "pipecroc", "raiddiver", "spikemine"]:
		_sea_turn += 1
		return ["swell", "landing", "swell" if k != "raiddiver" else "landing", "sea" if not low else "landing"][_sea_turn % 4]
	if k == "cook":
		_sea_turn += 1
		return ["road", "landing", "north", "west"][_sea_turn % 4]
	if k == "treelobster":
		_sea_turn += 1
		return ["road", "swell", "west", "landing"][_sea_turn % 4]
	if k == "ragwing":
		_sea_turn += 1
		return ["gale", "road", "west"][_sea_turn % 3]
	if k in ["strider", "firstkeeper"]:
		return "wade" if world.lane_open("wade", low) or k == "firstkeeper" else "west"
	if k == "ramhead":
		_sea_turn += 1
		return ["road", "north", "west", "gale"][_sea_turn % 4]
	if k == "suit":
		_sea_turn += 1
		return ["swell", "landing", "north", "sea" if not low else "road"][_sea_turn % 4]
	if k == "graveeel":
		_sea_turn += 1
		return ["swell", "landing", "swell", "sea" if not low else "swell"][_sea_turn % 4]
	if k in ["skipper", "stalker"] and world.lane_open("swell", low):
		_swell_turn += 1
		if _swell_turn % 3 == 0:
			return "swell"
	if k in AFLOAT and G.zone_open(8):
		_sea_turn += 1
		if _sea_turn % 3 != 0:
			return "landing"
	var side: Array = []
	if tide_lane_name(low) != "":
		side.append(tide_lane_name(low))
	if G.zone_open(3):
		side.append("west")
	if G.zone_open(10):
		side.append("gale")
	if G.zone_open(9):
		side.append("north")
	if side.is_empty():
		return "road"
	_lane_turn += 1
	# about half of each wave takes the side lanes: the tide's, and the West Causeway once it is open
	return side[(_lane_turn / 2) % side.size()] if _lane_turn % 2 == 0 else "road"

# beside: how far from the middle of the road, if that matters
func spawn(k: String, at_lane := "", at_dist := -1.0, beside := INF) -> Enemy:
	if k == "tern" and at_lane != "one":
		return _flock()
	var e := Enemy.new()
	world.units.add_child(e)
	e.setup(k, self, day)
	if beside != INF:
		e.lateral = beside
	e.died.connect(_on_died)
	e.leaked.connect(_on_leaked)
	if k == "crab" and has_mod("swarm"):
		e.make_small()
	if has_mod("ironshell") and not e.fly and not e.human and k != "boss":
		e.armor = minf(0.8, e.armor + 0.15)
		e.paint(Color(0.82, 0.86, 1.0, 1.0))
	stats.spawned = int(stats.get("spawned", 0)) + 1
	if e.over_lane:
		e.start_on_lane(at_lane if at_lane != "" else _pick_lane(k), maxf(0.0, at_dist))
		e.pup.alt = e.high
	elif k == "squid":
		e.position = Vector3(-46.0 if randf() < 0.6 else 48.0, world.tide, randf_range(4.0, 22.0))
	elif e.fly:
		# lantern moths come in over the clouds from the north-west and north, and the west once it is open
		var starts := [Vector3(randf_range(-46, -34), 0, randf_range(-30, -16)), Vector3(randf_range(-12, 12), 0, -34.0), Vector3(-48.0, 0, randf_range(-4, 12))]
		var from: Vector3 = starts[randi() % (3 if G.zone_open(3) else 2)]
		from.y = MapData.PLATEAU
		var l = null
		if has_mod("snuffers") and k != "tern":
			_snuff_turn += 1
			if _snuff_turn % 2 == 1:
				l = _lantern_for(from)
		if l != null:
			# a snuffer: it goes for a road lantern first, puts it out, then heads for the lighthouse
			e.snuff_target = l
			e.start_flying(from, (l.pos as Vector3) + Vector3(0, 0.5, 0))
			e.paint(Color(0.7, 0.55, 0.9, 1.0))
		else:
			e.start_flying(from, MapData.DOOR + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.4, 0.4)))
	else:
		var ln := at_lane if at_lane != "" else _pick_lane(k)
		e.start_on_lane(ln, maxf(0.0, at_dist))
		if at_dist < 0.0 and world.tide - e.position.y > 0.1:
			fx.splash(e.position)
	enemies.append(e)
	if k in Enemy.BOSSES:
		boss_ref = e
	if e.ship and k != "rowboat":
		ship_came.emit(e)
	if not G.state.seen.has(k):
		G.state.seen[k] = true
	return e

signal named_came(e)
signal thrown_back()

func spawn_named(n: Dictionary) -> Enemy:
	var e := spawn(str(n.k))
	e.make_named(n)
	boss_ref = e
	cam.shake = maxf(cam.shake, 0.4)
	Audio.at(e.position).sfx("roar", 0.8)
	named_came.emit(e)
	return e

# how much of tonight's great one is still to be done, from 1 to 0. (Two of them get up again as something else)
var fell: Array = []
func great_left() -> float:
	var k := str(Nights.boss(day).get("k", ""))
	if k == "":
		return 1.0
	var all := 0.0
	var left := 0.0
	for q: String in {"flagship": ["flagship", "captain"], "lionship": ["lionship", "liondeck"]}.get(k, [k]):
		var hp := float(G.ENEMIES[q].hp)
		all += hp
		if not q in fell:
			left += hp * (clampf(boss_ref.hp / boss_ref.maxhp, 0.0, 1.0) if is_instance_valid(boss_ref) and boss_ref.kind == q else 1.0)
	return left / all

# the great ones that had a light in them somewhere, and let go of it (the Wreck and the Hollow Light do so in Fx.great_fall)
# so many seconds after they are beaten: each has something of its own to do first, and the night waits for it
const LIT := {"captain": 1.2, "whale": 2.4, "puppeteer": 2.8, "walkingtree": 2.6, "organfish": 2.6, "serpent": 3.0, "moonammonite": 2.6, "galebird": 1.8, "liondeck": 1.8, "steamer": 1.8}
func _on_died(e: Enemy) -> void:
	enemies.erase(e)
	if e.title != "":
		var gl := e.gift
		G.add("glass", gl)
		var too: Dictionary = stats.get("named", {})
		stats.named = {"name": e.title, "glass": gl} if too.is_empty() else {"name": "%s and %s" % [too.name, e.title], "glass": int(too.glass) + gl, "both": true}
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
	if LongWatch.have("brass") > 0:
		r = int(round(r * (1.0 + 0.06 * LongWatch.have("brass"))))
	if G.has_relic("pearl"):
		r = int(round(r * (1.16 if G.woken("pearl") else 1.08)))
	var more := found(e)
	if more > 0.0 and r > 0:
		finds += 1
		r = int(round(r * (1.0 + more)))
		stats.found = int(stats.get("found", 0)) + 1
	var purse := _purse_near(e)
	if purse:
		purse.ways.full += r
		fx.text(purse.hit_point() + Vector3(0, 0.8, 0), "gulp", Color(1.0, 0.72, 0.45), 20)
		purse.pup.play_once("gulp")
		r = 0
	if e.iced > 0.0 and e.ice_burst > 0.0:
		_ice_breaks(e)
	if not e.bugs.is_empty():
		field.fly_on(e)
	G.add("brass", r)
	G.state.kills = int(G.state.kills) + 1
	stats.kills = int(stats.get("kills", 0)) + 1
	stats.brass = int(stats.get("brass", 0)) + r
	if e.last_src != "":
		var kk: Dictionary = stats.get("kills_by", {})
		kk[e.last_src] = int(kk.get(e.last_src, 0)) + 1
		stats.kills_by = kk
	if e.ship:
		fx.sink(e.pup, e.position + Vector3(0, e.pup.alt, 0), {"rowboat": 0.35, "brig": 1.0, "flagship": 1.7}.get(e.kind, 1.5))
		fx.puff(e.position + Vector3(0, 1.5, 0), Color(0.38, 0.34, 0.34, 0.75), 16, 1.6)
		Audio.at(e.position).sfx("creak")
	if e.kind == "buoy":
		_burst(e.global_position, false)
	if e.kind == "glassback":
		_shatters(e)
	elif e.kind == "firstkeeper":
		_kneels(e)
	elif e.ways and e.kind in Enemy.BOSSES and not e.ship:
		_goes(e)
	elif e.kind in ["boss", "hollow"]:
		left_us.emit(e)
		fx.great_fall(e.pup, e.position, e.fly)
	elif not e.ship and e.visible and e.iced <= 0.0 and not e.sunk:
		if e.title != "":
			fx.shafts(e.hit_point(), 5, 3.2, 0.45)
		fx.fall(e.pup, e.position, e.human, e.fallen > 0.0)
	fx.death(e.global_position, not e.human)
	if r > 0:
		fx.text(e.hit_point() + Vector3(0, 0.6, 0), "+%d" % r, Color(1.0, 0.82, 0.38))
	if G.built("conductor") and int(stats.kills) % 15 == 0:
		_lightning()
	Audio.at(e.position).sfx("pop")
	killed.emit(e)
	if e.kind in Enemy.BOSSES:
		fell.append(e.kind)
		cam.shake = 1.5
		if LIT.has(e.kind):
			var from := e.hit_point()
			fx.solemn = maxf(fx.solemn, LIT[e.kind] + 4.1)
			if e.kind in ["captain", "liondeck", "steamer"]:
				left_us.emit(e)
			get_tree().create_timer(LIT[e.kind], false).timeout.connect(func():
				if is_instance_valid(fx):
					fx.light_home(from))
	if e.kind == "flagship":
		_captain_comes()
	elif e.kind == "rowboat" and e.cargo == "captain":
		waiting += 1
		_captain_swims.call_deferred()

func _on_leaked(e: Enemy) -> void:
	enemies.erase(e)
	var dmg := 3 if e.kind in Enemy.BOSSES else int(G.ENEMIES[e.kind].dmg) * (2 if e.title != "" else 1)
	if wedges > 0 and not e.kind in Enemy.BOSSES:
		wedges -= 1
		dmg = 0
		stats.wedged = int(stats.get("wedged", 0)) + 1
	# storm shutters from Old Wen turn the first few away
	if dmg > 0 and not e.kind in Enemy.BOSSES and shutters > 0:
		shutters -= 1
		dmg = 0
		stats.shut_out = int(stats.get("shut_out", 0)) + 1
	_got_through(e)
	var c := Color(1.0, 0.45, 0.15) if e.human else Color(0.6, 0.3, 1.0)
	fx.ring(MapData.DOOR, 4.0, c, 0.7)
	world.flash_light(MapData.DOOR + Vector3(0, 1.0, 0), 7.0, 4.0, c, 0.6)
	var none := "The shutters held"
	if not e.kind in Enemy.BOSSES and dmg > 0:
		dmg = _boomed(dmg)
		none = "The boom held"
	_lose_light(dmg, none)

func _got_through(e: Enemy) -> void:
	stats.leaked = int(stats.get("leaked", 0)) + 1
	_blame(e.kind, int(G.ENEMIES[e.kind].dmg))

# what has done how much harm, for the page after a lost night. Also from the water, and with guns
func _blame(kind: String, n: int) -> void:
	var through: Dictionary = stats.get("through", {})
	through[kind] = int(through.get(kind, 0)) + n
	stats.through = through

# One of the great ones at the door. It has to beat on it four times to put out a full lamp, and all that time everything
# that reaches the door can still stop it
const BLOWS := 4
func at_the_door(e: Enemy) -> void:
	_got_through(e)
	cam.shake = 0.8
	Audio.at(e.position).sfx("creak", 1.0, 0.7)
	boss_says.emit(e, "door", 0)

func beats_on_door(e: Enemy) -> void:
	stats.beaten = int(stats.get("beaten", 0)) + 1
	fx.ring(MapData.DOOR, 5.0, Color(1.0, 0.45, 0.15) if e.human else Color(0.6, 0.3, 1.0), 0.6)
	fx.puff(MapData.DOOR + Vector3(0, 1.0, 0.6), Color(0.72, 0.66, 0.56, 0.9), 16, 1.2)
	world.flash_light(MapData.DOOR + Vector3(0, 1.0, 0), 7.0, 4.0, Color(1.0, 0.72, 0.38), 0.6)
	Audio.at(MapData.DOOR).sfx("door")
	_lose_light(ceili(float(G.light_full()) / BLOWS), "")

# how much more of its brass a Salvage Crane turns up, for something that fell within its reach. The best one counts
func found(e: Enemy) -> float:
	var best := 0.0
	for tw in towers.values():
		if tw.kind == "crane" and tw.can_work() and Tower.flat_dist(tw.position, e.global_position) <= tw.range_now():
			best = maxf(best, float(G.TOWERS.crane.find[tw.level]) * (1.0 + G.TUNE * tw.tune))
			if tw.master == "eyes" and (finds + 1) % 20 == 0:
				G.add("glass", 1)
				stats.dredged = int(stats.get("dredged", 0)) + 1
				fx.text(e.hit_point() + Vector3(0, 1.4, 0), "+1 sea glass", Color(0.55, 0.95, 0.88), 24)
	return best

# it was frozen with black ice, and it has gone to pieces
func _ice_breaks(e: Enemy) -> void:
	var at := e.global_position
	fx.ring(at, 2.4, Color(0.70, 0.93, 1.0, 1.0), 0.35)
	for i in 3:
		fx.sparks(at + Vector3(randf_range(-0.6, 0.6), 0.6, randf_range(-0.4, 0.4)), Color(0.78, 0.96, 1.0))
	Audio.at(at).sfx("shatter", 0.6, 1.3)
	for o in around(at, 2.4):
		if o != e and o.low_down():
			o.hurt(e.ice_burst, "ice")

# the Harbour Boom takes the first of it
func _boomed(dmg: int) -> int:
	var by := mini(boom, dmg)
	boom -= by
	stats.boomed = int(stats.get("boomed", 0)) + by
	return dmg - by

func _lose_light(dmg: int, none: String) -> void:
	G.state.light = maxi(0, int(G.state.light) - dmg)
	if int(G.state.light) <= 0 and reserve and phase == "night":
		reserve = false
		G.state.light = 12
		stats.reserve = 1
		fx.ring(MapData.LH, 6.0, Color(1.0, 0.82, 0.45, 1.0), 1.0)
		none = "The Reserve Lamp is lit"
		fx.text(world.lamp_pos() + Vector3(0, 0.6, 0), "The Reserve Lamp is lit", Color(1.0, 0.88, 0.55), 26)
		Audio.at(MapData.LH).sfx("light")
	stats.light_lost = int(stats.get("light_lost", 0)) + dmg
	G.changed.emit()
	fx.text(world.lamp_pos() + Vector3(0, -1.5, 0), "-%d Light" % dmg if dmg > 0 else none, Color(0.8, 0.6, 1.0) if dmg > 0 else Color(1.0, 0.85, 0.5), 30)
	cam.shake = 0.6
	Audio.sfx("hurt")
	leaked.emit(dmg)
	if int(G.state.light) <= 0 and phase == "night":
		phase = "lost"
		night_lost.emit()

# ---------- chapter 2: ships, fire and what the new defences throw ----------
# everything near a spot, nearest first
func around(at: Vector3, r: float) -> Array:
	var out: Array = []
	for e in enemies:
		if is_instance_valid(e) and not e.dead and e.visible and Tower.flat_dist(e.global_position, at) - e.girth < r:
			out.append(e)
	out.sort_custom(func(a, b): return Tower.flat_dist(a.global_position, at) < Tower.flat_dist(b.global_position, at))
	return out

# breath from a Bellows Fish carries what is thrown off to one side
func blown(at: Vector3) -> Vector3:
	for e in enemies:
		if is_instance_valid(e) and e.kind == "bellowfish" and not e.dead and e.held <= 0.0 and Tower.flat_dist(e.position, at) < 3.4:
			fx.text(at + Vector3(0, 1.2, 0), "blown aside", Color(0.92, 0.90, 0.78), 18)
			stats.blown_off = int(stats.get("blown_off", 0)) + 1
			return at + Vector3(randf_range(2.2, 3.0) * (1.0 if randf() < 0.5 else -1.0), 0, randf_range(-1.6, 1.6))
	return at

# a Purse Beast close enough to swallow what this one was carrying
func _purse_near(e: Enemy) -> Enemy:
	for o in enemies:
		if o != e and is_instance_valid(o) and o.kind == "pursebeast" and not o.dead and Tower.flat_dist(o.position, e.position) < 6.5:
			return o
	return null

func anchor_lands(at: Vector3, r: float, dmg: float, stuns: bool) -> void:
	at = blown(at)
	var wet := world.tide > at.y - 0.25
	if wet:
		fx.splash(at)
	else:
		fx.puff(at, Color(0.75, 0.68, 0.55, 0.8), 16, 1.0)
		fx.sparks(at + Vector3(0, 0.3, 0), Color(1.0, 0.85, 0.5))
	fx.ring(at, r, Color(1.0, 0.86, 0.55, 0.9), 0.35)
	cam.shake = maxf(cam.shake, 0.12)
	Audio.at(at).sfx("thud")
	for s in shards.duplicate():
		if Tower.flat_dist(s.pos, at) < r + 0.6:
			break_shard(s)
	for e in around(at, r):
		if not e.low_down() or e.sunk:
			continue
		var off := clampf((Tower.flat_dist(e.global_position, at) - e.girth) / r, 0.0, 1.0)
		e.hurt(dmg * (1.0 - 0.45 * off) * (2.0 if e.ship else 1.0), "mortar")
		if stuns and is_instance_valid(e) and not e.dead:
			e.stagger(0.8)

func net_lands(at: Vector3, n: int, secs: float, dmg: float, tar: bool, meant) -> void:
	var got: Array = []
	var off := blown(at)
	if off != at:
		at = off
		meant = null
	if is_instance_valid(meant) and not meant.dead and Tower.flat_dist(meant.global_position, at) < 2.0:
		got.append(meant)
	for e in around(at, 2.6):
		if got.size() >= n:
			break
		if not e in got and not e.sunk:
			got.append(e)
	for e in got:
		e.hurt(dmg, "net")
		if is_instance_valid(e) and not e.dead:
			e.net(secs, tar)
			stats.netted = int(stats.get("netted", 0)) + 1

# half way through, whatever was living in the Wreckback's hull climbs out, or the Strider's net gives way
func spill(b: Enemy) -> void:
	for i in 4:
		var e := spawn("crab", b.lane, maxf(0.0, b.dist + randf_range(-1.4, 1.0)), randf_range(-0.9, 0.9))
		if not e.small:
			e.make_small()
	fx.puff(b.hit_point(), Color(0.45, 0.36, 0.28, 0.9), 16, 1.0)
	Audio.at(b.position).sfx("creak")

const BURST_R := 3.0
func _burst(at: Vector3, on_purpose: bool) -> void:
	fx.ring(at, BURST_R, Color(0.75, 0.35, 1.0, 1.0), 0.4)
	fx.ring(at, BURST_R * 0.6, Color(1.0, 0.8, 1.0, 1.0), 0.3)
	fx.puff(at + Vector3(0, 0.8, 0), Color(0.5, 0.25, 0.75, 0.9), 22, 1.4)
	fx.sparks(at + Vector3(0, 0.8, 0), Color(0.9, 0.6, 1.0))
	world.flash_light(at + Vector3(0, 1.0, 0), 8.0, 6.0, Color(0.75, 0.4, 1.0), 0.45)
	cam.shake = maxf(cam.shake, 0.45)
	Audio.at(at).sfx("burst")
	stats.bursts = int(stats.get("bursts", 0)) + 1
	for tw in towers.values():
		if Tower.flat_dist(tw.position, at) < BURST_R + 0.3:
			tw.stun(6.0 if on_purpose else 3.5)
	# whatever is beside it is caught too, and another buoy goes off in its turn
	await get_tree().create_timer(0.12, false).timeout
	for e in around(at, BURST_R):
		if not e.dead:
			e.hurt(e.maxhp * (0.5 if not e.kind in Enemy.BOSSES and e.title == "" else 0.08) / maxf(0.2, 1.0 - e.armor), "burst")

# it got to a defence and burst beside it: no reward for that
func went_off(e: Enemy) -> void:
	enemies.erase(e)
	stats.kills = int(stats.get("kills", 0)) + 1
	if e.kind == "spikemine":
		spikes(e.global_position, true)
	_burst(e.global_position, true)

func throw_fire(e: Enemy, tw: Tower) -> void:
	var from := e.hit_point() + Vector3(0, 0.5, 0)
	fx.lob(from, tw.position + Vector3(0, tw.pup.metres() * 0.5, 0), 0.6, "firepot", 1.4, func(_at: Vector3): _set_alight(tw, 12.0), 1.0, 6.0)
	Audio.at(e.position).sfx("throw")

func _set_alight(tw, secs: float) -> void:
	if phase != "night" or not is_instance_valid(tw) or tw.is_queued_for_deletion():
		return
	if tw.can_burn():
		stats.fires = int(stats.get("fires", 0)) + 1
	tw.ignite(secs * (1.4 if has_mod("fires") else 1.0) * (0.6 if G.has_pet("otter") else 1.0) * (0.5 if Trader.on("buckets") or boxed("wicks") else 1.0))

# a ship's guns. Most go at the nearest defence that is not burning already; every third at the lighthouse
func broadside(e: Enemy, n: int) -> void:
	var big := e.kind in ["flagship", "lionship", "liondeck"]
	var side := (world.lamp_pos() - e.position)
	side.y = 0.0
	side = side.normalized()
	var along := Vector3(-side.z, 0, side.x)
	var from := e.position + Vector3(0, (1.3 if not big else 1.9) + (e.pup.alt if e.fly else 0.0), 0) + side * 1.2
	for i in 3 if not big else 5:
		var m := from + along * (i - (1 if not big else 2)) * 1.3
		fx.puff(m, Color(0.82, 0.80, 0.78, 0.85), 7, 1.0)
		fx.sparks(m, Color(1.0, 0.6, 0.25))
	world.flash_light(from + side, 9.0, 6.0, Color(1.0, 0.5, 0.18), 0.3)
	cam.shake = maxf(cam.shake, 0.25 if not big else 0.5)
	Audio.at(from).sfx("broadside")
	if n % 3 == 0:
		var at := MapData.LH + Vector3(0.6, 3.4, 1.6)
		var by := e.kind
		fx.lob(from, at, 1.5, "firepot", 5.0, func(p: Vector3):
			fx.puff(p, Color(0.42, 0.34, 0.31, 0.75), 11, 1.2)
			fx.sparks(p, Color(1.0, 0.6, 0.2))
			world.flash_light(p, 7.0, 5.0, Color(1.0, 0.45, 0.15), 0.4)
			if phase == "night":
				stats.shelled = int(stats.get("shelled", 0)) + 1
				_blame(by, 2 if big else 1)
				_lose_light(_boomed(2 if big else 1), "The boom held"), 1.3, 9.0)
		return
	var list: Array = towers.values().filter(func(tw): return tw.can_burn() and Tower.flat_dist(tw.position, e.position) < (19.0 if big else 14.0))
	list.sort_custom(func(a, b): return Tower.flat_dist(a.position, e.position) < Tower.flat_dist(b.position, e.position))
	for i in mini(2 if big else 1, list.size()):
		var tw: Tower = list[0 if i == 0 else randi_range(1, list.size() - 1)]
		fx.lob(from, tw.position + Vector3(0, 0.8, 0), 1.1, "firepot", 3.0, func(_p: Vector3): _set_alight(tw, 8.0), 1.2, 9.0)

func put_ashore(b: Enemy) -> void:
	enemies.erase(b)
	stats.landed = int(stats.get("landed", 0)) + 1
	stats.spawned = int(stats.get("spawned", 0)) - 1      # its crew are counted instead
	fx.splash(b.position)
	Audio.at(b.position).sfx("landing")
	var spot := b.position
	# the empty boat stays on the shingle for a while, then the tide has it
	var p: Puppet = b.pup
	b.remove_child(p)
	world.fx_root.add_child(p)
	p.alone()
	p.position = spot
	p.hold_pose = "idle"
	p.face_moves = false
	var tw := p.create_tween()
	tw.tween_interval(5.0)
	tw.tween_property(p, "position:y", spot.y - 1.6, 3.0)
	tw.tween_callback(p.queue_free)
	if b.cargo == "captain":
		_land_captain(1.0)
	for i in b.cargo_n:
		spawn("raider", "landing", beach_d + 0.4 + 0.55 * i, (i - 1) * 0.6)

func sailed_away(e: Enemy) -> void:
	enemies.erase(e)
	stats.away = int(stats.get("away", 0)) + 1

func lower_boat(_from: Enemy) -> void:
	if enemies.filter(func(x): return is_instance_valid(x) and x.kind == "rowboat").size() >= 3:
		return
	spawn("rowboat", "landing", world.lanes.landing.len * 0.16)
	Audio.sfx("creak", 0.6)

signal captain_came(e, ashore)

func _captain_comes() -> void:
	waiting += 1
	await get_tree().create_timer(3.0, false).timeout
	waiting -= 1
	if phase != "night":
		return
	var b := spawn("rowboat", "landing", world.lanes.landing.len * 0.16)
	b.cargo = "captain"
	b.cargo_n = 2
	b.pup.extra_scale = Vector2(1.15, 1.15)
	captain_came.emit(b, false)

func _land_captain(k: float) -> void:
	var c := spawn("captain", "landing", beach_d + 0.3, 0.0)
	c.hp *= k
	captain_came.emit(c, true)

func _captain_swims() -> void:
	waiting -= 1
	_land_captain(0.75)

func _beam(delta: float) -> void:
	if has_mod("blackout") and not holding:
		return
	beam_tick -= delta
	if beam_tick > 0.0:
		return
	beam_tick = 0.1
	var fwd := world.beam_dir()
	var lvl := int(G.state.lighthouse)
	var dps := 6.0 + 6.0 * (lvl - 1)
	var reach := 17.0 + 3.0 * (lvl - 1)
	if G.has_relic("lens"):
		dps *= 2.0 if G.woken("lens") else 1.5
		reach += 6.0 if G.woken("lens") else 3.0
	if G.built("battery"):
		dps *= 2.0
	dps *= (1.0 + G.LENS_K * int(G.state.get("lenses", 0))) * LongWatch.dmg_k("beam") * Folk.beam_k()
	if holding:
		dps *= HELD_K
		reach += 14.0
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
	Audio.at(pos).sfx("slam")
	for tw in towers.values():
		if Tower.flat_dist(tw.position, pos) < 7.5:
			tw.stun(2.5)

func boss_spawn(b: Enemy) -> void:
	for i in 3:
		spawn("crab", b.lane, maxf(0.0, b.dist - randf_range(0.2, 1.2)), randf_range(-0.9, 0.9))
	fx.puff(b.hit_point(), Color(0.55, 0.3, 0.8, 0.8), 14, 1.0)

func clear_enemies() -> void:
	field.clear()
	for e in enemies:
		if is_instance_valid(e):
			e.queue_free()
	enemies.clear()

func place_tower(pad: Dictionary, kind: String, level := 0, master := "") -> Tower:
	var tw := Tower.new()
	world.units.add_child(tw)
	tw.setup(kind, level, pad, self, master)
	towers[int(pad.index)] = tw
	pad.tower = tw
	# a defence stands on it (the big platform has one round the outside)
	pad.ring.visible = pad.platform
	return tw

func remove_tower(pad: Dictionary) -> void:
	var tw: Tower = towers.get(int(pad.index))
	if tw:
		tw.queue_free()
	towers.erase(int(pad.index))
	pad.tower = null
	pad.ring.visible = true

# ---------- damage book-keeping for the night report ----------
func note_dmg(src: String, amount: float) -> void:
	if phase != "night" or src == "":
		return
	var d: Dictionary = stats.get("dmg", {})
	d[src] = float(d.get(src, 0.0)) + amount
	stats.dmg = d

# ---------- what slows or speeds a creature tonight ----------
func speed_k(e: Enemy) -> float:
	var k := 1.0 if not dared("quick") else 1.17
	if hurry > 0.0 and not e.ship and not e.kind in Enemy.BOSSES:
		k *= 1.6
	elif e.spurred > 0.0 and not e.ship:
		k *= 1.4
	if not e.fly and G.has_pet("jumperfish"):
		k *= 0.94
	if has_mod("snow") and not e.fly and not e.kind in Enemy.BOSSES:
		k *= 0.92
	for tw in hushers:
		if is_instance_valid(tw) and tw.can_work() and not e.fly and Tower.flat_dist(tw.position, e.position) < tw.range_now() * HUSHED:
			k *= 0.75
			break
	if e.fly and G.has_relic("windrose"):
		k *= 0.8 if G.woken("windrose") else 0.9
	if boxed("slow") and not e.fly and not e.ship:
		k *= GlassBox.SLOW
	if has_mod("gale"):
		k *= 1.2 if e.fly else 0.93
	if not dark.is_empty() and not e.fly:
		for l in dark:
			if Tower.flat_dist(e.position, l.pos) < DARK_R:
				k *= 1.25
				break
	for z in flare_zones:
		if z.kind != "star" and Tower.flat_dist(e.position, z.pos) < z.r + (1.5 if z.kind == "red" else 0.0):
			k *= 0.65 if z.kind == "red" else (0.06 if not e.ship and not e.kind in Enemy.BOSSES else 0.5)
			break
	if not e.fly and not e.ship and not field.slicks.is_empty():
		k *= field.grip(e)
	return k

# how far each defence reaches tonight
func range_k(tw: Tower) -> float:
	var k := 1.0
	if has_mod("fog") and not tw.kind in ["lamp", "bell", "prism", "kettle", "horn", "firefly", "burnglass", "lance", "clock", "crane", "fixer"]:
		k *= 0.85 if not dared("fog") else 0.76
	if has_mod("storm") and tw.kind == "bell":
		k *= 1.1
	if G.has_relic("flags"):
		k *= 1.1 if G.woken("flags") else 1.05
	if tw.kind == "watch" and G.has_relic("spyglass"):
		k *= 1.25 if G.woken("spyglass") else 1.12
	if tw.near_lantern():
		k *= (1.06 if str(G.state.get("flower", "")) == "road" else 1.0) * ((1.24 if G.woken("wick") else 1.16) if G.has_relic("wick") else 1.08) + (0.10 if has_mod("blackout") else 0.0)
	return k

func rate_k(tw: Tower) -> float:
	var k := 1.0
	if has_mod("storm") and (tw.kind == "harpoon" or tw.kind == "watch"):
		k = 1.15
	if tw.kind == "rod" and has_mod("storm"):
		k = 0.7
	if tw.kind == "kites" and (has_mod("gale") or has_mod("storm")):
		k = 0.8
	if tw.kind == "wave" and Trader.on("grease"):
		k *= 0.8
	if tw.kind == "bell" and Trader.on("rope"):
		k = 0.8
	if G.built("cups") and (has_mod("storm") or has_mod("gale")):
		k *= 0.85
	if has_mod("snow") and not tw.near_lantern():
		k *= 1.12
	if rush > 0.0:
		k *= 0.77
	return k

# ---------- the signal flare ----------
static func flare_kinds(d: int) -> Array:
	return FLARES.keys().filter(func(k): return d >= int(FLARES[k].from))

# in the light of a star shell
func starlit(at: Vector3) -> bool:
	return flare_zones.any(func(z): return z.kind == "star" and Tower.flat_dist(at, z.pos) < z.r)

func fire_flare(at: Vector3, kind := "red") -> bool:
	if flares <= 0 or phase != "night":
		return false
	flares -= 1
	stats.flares = int(stats.get("flares", 0)) + 1
	sky.launch_flare(world.lamp_pos() + Vector3(0, 0.6, 0), at, kind, _flare_land.bind(kind))
	return true

func _flare_land(at: Vector3, kind: String) -> void:
	var dmg := 60.0 + 9.0 * day
	var caught := 0
	var r := flare_r() * float(FLARES[kind].r)
	for e in enemies.duplicate():
		if not is_instance_valid(e) or e.dead or not e.visible:
			continue
		if Tower.flat_dist(e.global_position, at) < r:
			caught += 1
			if kind != "red":
				continue
			e.hurt(dmg, "flare")
			if is_instance_valid(e) and not e.dead and not e.fly:
				e.stagger(1.2)
	stats.flare_best = maxi(int(stats.get("flare_best", 0)), caught)
	for s in shards.duplicate():
		if kind != "moon" and Tower.flat_dist(s.pos, at) < r:
			break_shard(s)
	flare_zones.append({"pos": at, "t": float(FLARES[kind].light), "r": r, "kind": kind})
	Audio.at(at).sfx({"star": "star_land", "moon": "moon_land"}.get(kind, "burst"), 0.8)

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
				e.stagger(0.8)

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
	if Trader.on("proof") or boxed("wicks"):
		# moth-proof glass: it beats its wings on it and gives up
		stats.proofed = int(stats.get("proofed", 0)) + 1
		fx.sparks((l.pos as Vector3) + Vector3(0, 0.9, 0), Color(0.7, 0.95, 1.0))
		Audio.at(l.pos).sfx("pop", 0.5)
		return
	world.set_lantern(l, false)
	dark.append(l)
	lantern_epoch += 1
	stats.snuffed = int(stats.get("snuffed", 0)) + 1
	fx.puff((l.pos as Vector3) + Vector3(0, 0.8, 0), Color(0.3, 0.2, 0.4, 0.8), 10, 0.6)
	Audio.at(l.pos).sfx("snuff")
	lantern_snuffed.emit(l)
	if G.built("wicks"):
		get_tree().create_timer(15.0, false).timeout.connect(func():
			if phase == "night":
				relight_lantern(l))

func relight_lantern(l: Dictionary) -> void:
	if not l.get("snuffed", false):
		return
	world.set_lantern(l, true)
	dark.erase(l)
	lantern_epoch += 1
	stats.relit = int(stats.get("relit", 0)) + 1
	fx.ring(l.pos, 2.5, Color(1.0, 0.8, 0.45, 1.0), 0.5)
	fx.sparks((l.pos as Vector3) + Vector3(0, 0.8, 0), Color(1.0, 0.8, 0.4))
	lantern_relit.emit(l)
	Audio.at(l.pos).sfx("light")

# ---------- chapter 3: wind, mist, shadows, squids and the Hollow Light ----------
# the gale takes a road lantern (unless it has moth-proof glass)
func _gust() -> void:
	var lit := world.lanterns.filter(func(l): return l.get("on", true) and not l.get("snuffed", false) and int(l.zone) != 0)
	sky.gust()
	if lit.is_empty():
		return
	stats.blown = int(stats.get("blown", 0)) + 1
	snuff_lantern(lit[randi() % lit.size()])

# who is standing in a Mist Buoy's mist
func _mists() -> void:
	var from: Array = enemies.filter(func(e): return is_instance_valid(e) and not e.dead and e.mist > 0.0)
	for e in enemies:
		if not is_instance_valid(e):
			continue
		var was: bool = e.misted
		e.misted = false
		if not from.is_empty() and not e.fly and not e.ship and e.kind != "squid":
			for m in from:
				if m != e and Tower.flat_dist(m.position, e.position) < MIST_R:
					e.misted = true
					break
		if e.misted != was and not e.kind in Enemy.BOSSES:
			e.pup.set_param("tint", e.tint * Color(0.62, 0.70, 0.86, 1.0) if e.misted else e.tint)

# the shadow of something big overhead puts a lantern out
func shade(at: Vector3, r: float) -> bool:
	for l in world.lanterns:
		if l.get("on", true) and not l.get("snuffed", false) and int(l.zone) != 0 and Tower.flat_dist(l.pos, at) < r:
			stats.shaded = int(stats.get("shaded", 0)) + 1
			snuff_lantern(l)
			return true
	return false

# a defence with water beside it for a squid to come up in, not far from where it is now
var _wet := {}
func squid_picks(from: Vector3) -> Dictionary:
	var list: Array = []
	for i in towers:
		var tw: Tower = towers[i]
		if tw.grabbed != null or tw.is_queued_for_deletion():
			continue
		if not _wet.has(i):
			_wet[i] = _wet_side(tw.position)
		if _wet[i] != Vector3.INF:
			list.append({"tower": tw, "at": _wet[i]})
	if list.is_empty():
		return {}
	list.sort_custom(func(a, b): return Tower.flat_dist(a.at, from) < Tower.flat_dist(b.at, from))
	return list[randi() % mini(6, list.size())]

func _wet_side(p: Vector3) -> Vector3:
	for r in [2.7, 3.2]:
		for k in 16:
			# the side towards the camera first
			var a := PI * 0.5 + (1 if k % 2 == 0 else -1) * PI * ((k + 1) / 2) / 8.0
			var q := p + Vector3(cos(a) * r, 0, sin(a) * r)
			var deep := true
			for o in [Vector2.ZERO, Vector2(0.9, 0), Vector2(-0.9, 0), Vector2(0, 0.9), Vector2(0, -0.6)]:
				if world.ground_y(q.x + o.x, q.z + o.y) > -0.35:
					deep = false
					break
			if deep:
				return q
	return Vector3.INF

func squid_holds(e: Enemy, tw: Tower) -> void:
	if G.built("hooks"):
		e.hold_t = minf(e.hold_t, 4.0)
	stats.squids = int(stats.get("squids", 0)) + 1
	fx.ring(tw.position, 3.0, Color(0.55, 0.35, 0.9, 1.0), 0.5)
	fx.text(tw.top() + Vector3(0, 0.5, 0), "held", Color(0.75, 0.6, 1.0), 22)
	cam.shake = maxf(cam.shake, 0.3)
	Audio.at(tw.position).sfx("clatter")
	grabbed.emit(tw)

# the light it carries is a dark one: it turns it on the defences nearest to it
func hollow_dark(e: Enemy) -> void:
	var list: Array = towers.values().filter(func(tw): return Tower.flat_dist(tw.position, e.position) < 13.0 and tw.disabled <= 0.0)
	list.sort_custom(func(a, b): return Tower.flat_dist(a.position, e.position) < Tower.flat_dist(b.position, e.position))
	var from := e.global_position + Vector3(0, e.pup.alt + e.pup.metres() * 0.6, 0)
	fx.ring(e.position, 7.0, Color(0.35, 0.95, 0.88, 0.9), 0.7)
	world.flash_light(from, 16.0, 7.0, Color(0.35, 0.95, 0.88), 0.6)
	Audio.at(e.position).sfx("horn", 0.7)
	for i in mini(4 if e.low else 3, list.size()):
		var tw: Tower = list[i]
		fx.ray(from, tw.position + Vector3(0, 1.2, 0), Color(0.40, 0.95, 0.88, 0.5), 0.8)
		tw.stun(5.0)

func hollow_calls(e: Enemy) -> void:
	for i in 2:
		var w := spawn("stormwing")
		var from := e.position + Vector3(randf_range(-3.0, 3.0), 0, randf_range(-3.0, 3.0))
		from.y = MapData.PLATEAU
		w.start_flying(from, MapData.DOOR + Vector3(randf_range(-0.8, 0.8), 0, 0))
	Audio.at(e.position).sfx("screech")

# ---------- chapter 4: waves, singing stones, the drowned bell, dark crystals and the First Keeper ----------
func _chapter4(delta: float) -> void:
	hurry = maxf(0.0, hurry - delta)
	if has_mod("toll"):
		toll_t -= delta
		if toll_t <= 0.0:
			toll_t = randf_range(19.0, 25.0)
			toll()
	if G.built("hammer"):
		for s in shards.duplicate():
			s.t += delta
			if s.t > 10.0:
				break_shard(s)
	if holding:
		beam_left -= delta
		if beam_left <= 0.0:
			let_beam_go()
	elif beam_rest > 0.0:
		beam_rest -= delta
		if beam_rest <= 0.0:
			beam_left = hold_max()

static func hold_max() -> float:
	return BEAM_HOLD * (2.0 if G.built("crank") else 1.0)

# from the fourth lighthouse on, somebody can take the great lamp in their own hands for a while
func can_hold() -> bool:
	return int(G.state.lighthouse) >= 4 and phase == "night" and not holding and beam_rest <= 0.0

func hold_beam() -> void:
	if not can_hold():
		return
	holding = true
	stats.held_beam = int(stats.get("held_beam", 0)) + 1
	Audio.sfx("light")

func let_beam_go() -> void:
	if not holding:
		return
	holding = false
	world.beam_to = Vector3.INF
	# what was not used is not lost: a short turn at it takes less time to recover from
	beam_rest = BEAM_REST * clampf(1.0 - beam_left / hold_max(), 0.15, 1.0)
	beam_left = 0.0

# a flock: one of them leads, the rest spread out behind it
func _flock() -> Enemy:
	var lead: Enemy = null
	var from: Vector3 = [Vector3(randf_range(-44, -30), 0, -30.0), Vector3(randf_range(-6, 14), 0, -40.0), Vector3(-48.0, 0, randf_range(-6, 10)), Vector3(40.0, 0, randf_range(-24, -10))][randi() % 4]
	from.y = MapData.PLATEAU
	var to := MapData.DOOR
	var way := (to - from).normalized()
	var side := Vector3(-way.z, 0, way.x)
	for i in FLOCK:
		var e := spawn("tern", "one")
		var row := (i + 1) / 2
		e.start_flying(from - way * 1.25 * row + side * (1.0 if i % 2 == 0 else -1.0) * 1.15 * row, to + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.4, 0.4)))
		if lead == null:
			lead = e
		else:
			e.fly_wave = lead.fly_wave
	return lead

# the Tide Engine's wave has gone out
func wave_goes(tw: Tower, way: Vector2) -> void:
	var metres := float(G.TOWERS.wave.push[tw.level])
	var rip := tw.master == "riptide"
	var dmg := tw.dmg_now()
	var got := 0
	for e in enemies.duplicate():
		if not is_instance_valid(e) or e.dead or not e.visible or not e.low_down():
			continue
		var v := Vector2(e.global_position.x - tw.position.x, e.global_position.z - tw.position.z)
		var far: float = v.length() - e.girth
		if far > tw.range_now() or (far > 1.2 and way.dot(v.normalized()) < 0.52):
			continue
		got += 1
		e.shove(metres, 5.0 if rip else 2.5, rip)
		e.hurt(dmg, "wave")
	stats.washed = int(stats.get("washed", 0)) + got
	for other in towers.values():
		if other.burning > 0.0 and Tower.flat_dist(other.position, tw.position) < tw.range_now() + 0.5:
			other.douse(true)
			stats.hosed = int(stats.get("hosed", 0)) + 1

# which defences a Singing Stone is helping, and how much. Two stones do not add up: the better one counts
const HUSHED := 0.65      # a Hush is only heard this much of the way
var hushers: Array = []
func _sings() -> void:
	hushers.clear()
	clocks = false
	for tw in towers.values():
		tw.sung = 0.0
		tw.oiled = 0.0
		clocks = clocks or tw.kind == "clock"
	for s in towers.values():
		if s.kind == "fixer" and s.can_work():
			var oil: float = float(G.TOWERS.fixer.oil[s.level]) * (2.0 if s.master == "oil" else 1.0) + G.TUNE * 0.4 * s.tune
			for tw in towers.values():
				if tw != s and Tower.flat_dist(tw.position, s.position) <= s.range_now():
					tw.oiled = maxf(tw.oiled, oil)
	for s in towers.values():
		if s.kind != "sing" or not s.can_work():
			continue
		if s.master == "hush":
			hushers.append(s)
		var by: float = float(G.TOWERS.sing.boost[s.level]) + (0.08 if G.built("fork") else 0.0) + G.TUNE * 0.5 * s.tune
		for tw in towers.values():
			if tw != s and tw.kind != "sing" and Tower.flat_dist(tw.position, s.position) <= s.range_now():
				tw.sung = maxf(tw.sung, by)

# the bell of the drowned town, somewhere under the sea
func toll() -> void:
	stats.tolls = int(stats.get("tolls", 0)) + 1
	Audio.sfx("toll")
	cam.shake = maxf(cam.shake, 0.25)
	tolled.emit()
	if G.woken("tongue") or Trader.on("muffle"):
		return
	hurry = 2.2 if G.has_relic("tongue") else 4.4
	for e in enemies:
		if is_instance_valid(e) and not e.dead and not e.ship and not e.sunk:
			fx.ring(e.global_position, 1.1, Color(0.62, 0.36, 1.0, 0.8), 0.5)

# dark crystal comes up beside the roads. Nothing near it is hurt as much until it is broken
func _grow_shards(n: int) -> void:
	var open: Array = world.lanes.keys().filter(func(k): return k in ["road", "west", "gale", "north"] and world.lane_open(k, low))
	var tries := 0
	while n > 0 and shards.size() < 5 and tries < 60:
		tries += 1
		var k: String = open[randi() % open.size()]
		var lp := world.lane_point(k, world.lanes[k].len * randf_range(0.25, 0.78))
		var side := Vector3(-lp.dir.z, 0, lp.dir.x).normalized() * (0.95 if randf() < 0.5 else -0.95)
		var at: Vector3 = lp.pos + side
		if shards.any(func(s): return Tower.flat_dist(s.pos, at) < 7.0) or Tower.flat_dist(at, MapData.DOOR) < 6.5:
			continue
		if world.pads.any(func(p): return Tower.flat_dist(p.pos, at) < 1.9) or lp.pos.y < 0.8:
			continue
		n -= 1
		var m := ModelLib.make("dark_shard")
		m.position = at
		m.scale = Vector3.ONE * 0.05
		m.rotation.y = randf() * TAU
		world.units.add_child(m)
		ModelLib.set_all(m, "corrupt", 1.0)
		m.create_tween().tween_property(m, "scale", Vector3.ONE * 0.95, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var s := {"pos": at, "node": m, "t": 0.0, "ring": fx.range_ring(at, SHARD_R, Color(0.62, 0.36, 1.0, 0.55))}
		shards.append(s)
		fx.puff(at, Color(0.35, 0.22, 0.55, 0.85), 12, 0.9)
		Audio.at(at).sfx("shard", 0.7)
		stats.shards = int(stats.get("shards", 0)) + 1
		shard_grew.emit(s)

func break_shard(s: Dictionary, quietly := false) -> void:
	if not s in shards:
		return
	shards.erase(s)
	if is_instance_valid(s.ring):
		s.ring.queue_free()
	if is_instance_valid(s.node):
		s.node.queue_free()
	if quietly:
		shard_broke.emit(s)
		return
	stats.shards_broken = int(stats.get("shards_broken", 0)) + 1
	fx.sparks(s.pos + Vector3(0, 0.8, 0), Color(0.75, 0.6, 1.0))
	fx.puff(s.pos + Vector3(0, 0.6, 0), Color(0.45, 0.30, 0.75, 0.9), 14, 0.9)
	fx.ring(s.pos, 2.6, Color(0.85, 0.75, 1.0, 1.0), 0.4)
	Audio.at(s.pos).sfx("shatter")
	shard_broke.emit(s)

func _shields() -> void:
	for e in enemies:
		if is_instance_valid(e):
			e.shielded = false
			if not e.fly:
				for s in shards:
					if Tower.flat_dist(e.position, s.pos) < SHARD_R:
						e.shielded = true
						break

# a Glassback breaks, and the pieces get up
func _shatters(e: Enemy) -> void:
	Audio.at(e.position).sfx("shatter")
	fx.sparks(e.hit_point(), Color(0.75, 0.6, 1.0))
	for i in 3:
		spawn("splinter", e.lane, maxf(0.0, e.dist - 0.7 + 0.7 * i), clampf(e.lateral + (i - 1) * 0.6, -0.9, 0.9))

# the Bell Guard takes the first of each wave to get that far, and throws it back down the road
func turned_back(e: Enemy) -> bool:
	if not guard or e.fly or e.ship or e.kind in Enemy.BOSSES or e.kind == "squid" or e.title != "":
		return false
	guard = false
	stats.guarded = int(stats.get("guarded", 0)) + 1
	e.dist = maxf(0.0, e.lane_len() - 11.0)
	e._place()
	e.last_pos = e.position
	e.stagger(2.5)
	fx.ring(MapData.DOOR, 3.0, Color(1.0, 0.85, 0.5, 1.0), 0.5)
	fx.text(MapData.DOOR + Vector3(0, 2.0, 0), "The Bell Guard threw it back", Color(1.0, 0.88, 0.55), 24)
	Audio.at(MapData.DOOR).sfx("bell", 1.2)
	thrown_back.emit()
	return true

# ---------- the First Keeper ----------
func crust_breaks(e: Enemy) -> void:
	stats.crusts = int(stats.get("crusts", 0)) + 1
	cam.shake = maxf(cam.shake, 1.0)
	var at := e.global_position + Vector3(0, e.pup.metres() * 0.7, 0)
	fx.puff(at, Color(0.45, 0.30, 0.75, 0.9), 26, 1.8)
	for i in 4:
		fx.sparks(at + Vector3(randf_range(-1.2, 1.2), randf_range(-1, 1), randf_range(-0.6, 0.6)), Color(0.75, 0.6, 1.0))
	world.flash_light(at, 14.0, 6.0, Color(0.65, 0.42, 1.0), 0.6)
	Audio.at(at).sfx("shatter", 1.3)
	for i in 3:
		spawn("splinter", e.lane, maxf(0.0, e.dist + randf_range(-0.6, 2.2)), (i - 1) * 0.8)
	crust_gone.emit(e)

func giant_slam(e: Enemy) -> void:
	var ahead := e.ahead(2.2)
	fx.ring(ahead, 8.0, Color(0.85, 0.8, 0.7, 1.0), 0.7)
	fx.puff(ahead, Color(0.70, 0.66, 0.58, 0.9), 26, 1.6)
	cam.shake = 1.4
	Audio.at(ahead).sfx("slam", 1.2)
	for tw in towers.values():
		if Tower.flat_dist(tw.position, ahead) < 8.2:
			tw.knock(4.0)

# he holds his lamp up to look for the one that was stolen. Nothing else burns while he does
func dark_lamp(e: Enemy) -> void:
	var m := e.pup.model.find_child("lamp_at", true, false) if e.pup.model else null
	var at: Vector3 = (m as Node3D).global_position if m else e.hit_point()
	fx.ring(e.position, 15.0, Color(0.55, 0.32, 1.0, 1.0), 1.1)
	world.flash_light(at, 18.0, 7.0, Color(0.55, 0.32, 1.0), 1.0)
	Audio.at(e.position).sfx("horn", 0.6)
	var out := 0
	for l in world.lanterns:
		if out < 5 and l.get("on", true) and not l.get("snuffed", false) and int(l.zone) != 0 and Tower.flat_dist(l.pos, e.position) < 15.0:
			snuff_lantern(l)
			out += 1
	toll()

# it does not break. It stops, and goes down on one knee
func _kneels(e: Enemy) -> void:
	var p := Puppet.new()
	p.position = e.position
	world.units.add_child(p)
	p.setup(world, "firstkeeper", e.h, 0.9)
	p.face_moves = false
	p.body.rotation.y = e.pup.body.rotation.y
	p.pose = "kneel"
	for n in ["crust1", "crust2", "crust3", "flame", "eyelight"]:
		var m := p.model.find_child(n, true, false)
		if m:
			(m as Node3D).visible = false
	knelt.emit(p, p.body.rotation.y)

# ---------- chapters 5 and 6 ----------
# a piece has come off a boss
func coat_off(e: Enemy, left: int) -> void:
	stats.coats = int(stats.get("coats", 0)) + 1
	cam.shake = maxf(cam.shake, 0.9)
	var at := e.global_position + Vector3(0, e.pup.alt + e.pup.metres() * 0.6, 0)
	var icy := e.kind == "whale"
	fx.puff(at, Color(0.80, 0.93, 1.0, 0.95) if icy else Color(0.45, 0.30, 0.75, 0.9), 26, 1.8)
	for i in 4:
		fx.sparks(at + Vector3(randf_range(-1.4, 1.4), randf_range(-1, 1), randf_range(-0.8, 0.8)), Color(0.85, 0.96, 1.0) if icy else Color(0.75, 0.6, 1.0))
	world.flash_light(at, 14.0, 6.0, Color(0.7, 0.9, 1.0) if icy else Color(0.65, 0.42, 1.0), 0.6)
	Audio.at(at).sfx("shatter", 1.2)
	if e.kind == "falselight":
		if left == 2:
			# the lamp is off it, and for the first time it is dark
			var l := e.pup.body.find_child("ownlight", true, false)
			if l:
				(l as Node3D).visible = false
			hurry = 5.0
		for i in 3:
			spawn("splinter", e.lane, maxf(0.0, e.dist + randf_range(-0.6, 2.2)), (i - 1) * 0.8)
	coat_gone.emit(e, left)

# the Moon Shell wants the tide the other way, and gets it
func call_tide(e: Enemy) -> void:
	stats.called = int(stats.get("called", 0)) + 1
	fx.ring(e.position, 14.0, Color(0.78, 0.86, 1.0, 1.0), 1.2)
	world.flash_light(e.hit_point(), 16.0, 6.0, Color(0.75, 0.85, 1.0), 0.8)
	Audio.at(e.position).sfx("tide")
	_turn_tide()
	for tw in towers.values():
		if tw.position.y < 1.75 and Tower.flat_dist(tw.position, e.position) < 16.0:
			fx.splash(tw.position + Vector3(0, 0.6, 0))
			tw.stun(2.4, "flooded")
	tide_called.emit()

# something very big has hit the rock the lighthouse stands on
func batter(e: Enemy, light: int, r: float) -> void:
	fx.ring(e.position, r + 1.0, Color(0.80, 0.95, 1.0, 1.0), 0.7)
	for i in 3:
		fx.splash(e.position + Vector3(randf_range(-2.0, 2.0), 0, randf_range(-1.4, 1.4)))
	cam.shake = 1.2
	Audio.at(e.position).sfx("slam", 1.1)
	stats.battered = int(stats.get("battered", 0)) + 1
	for tw in towers.values():
		if Tower.flat_dist(tw.position, e.position) < r:
			tw.knock(2.2)
	_blame(e.kind, light)
	_lose_light(_boomed(light), "The boom held")

# her lamp is dark, and wherever it points lanterns go out
func dark_sweep(e: Enemy, r: float, n: int) -> void:
	var out := 0
	var near := world.lanterns.filter(func(l): return l.get("on", true) and not l.get("snuffed", false) and int(l.zone) != 0 and Tower.flat_dist(l.pos, e.position) < r)
	near.sort_custom(func(a, b): return Tower.flat_dist(a.pos, e.position) < Tower.flat_dist(b.pos, e.position))
	for l in near:
		if out >= n:
			break
		fx.ray(e.hit_point() + Vector3(0, 1.4, 0), (l.pos as Vector3) + Vector3(0, 0.8, 0), Color(0.55, 0.35, 0.95, 0.6), 0.7)
		snuff_lantern(l)
		out += 1

# both fans at once
func great_gust(e: Enemy) -> void:
	sky.gust()
	fx.ring(e.position, 13.0, Color(0.92, 0.96, 1.0, 1.0), 0.9)
	Audio.at(e.position).sfx("gust")
	cam.shake = maxf(cam.shake, 0.8)
	stats.gusts = int(stats.get("gusts", 0)) + 1
	var list: Array = towers.values().filter(func(tw): return Tower.flat_dist(tw.position, e.position) < 13.0)
	list.sort_custom(func(a, b): return Tower.flat_dist(a.position, e.position) < Tower.flat_dist(b.position, e.position))
	for tw in list.slice(0, 4):
		tw.stun(3.0, "blown about")
	for i in 2:
		_gust()
	for o in enemies:
		if is_instance_valid(o) and o != e and o.fly:
			o.spurred = 4.0

# everything the magnet has been holding, all at once
func drop_scrap(e: Enemy, n: int) -> void:
	var list: Array = towers.values().filter(func(tw): return tw.disabled <= 0.0 and Tower.flat_dist(tw.position, e.position) < 17.0)
	list.shuffle()
	var from := e.position + Vector3(0, 4.6, 0)
	Audio.at(e.position).sfx("clatter")
	for tw in list.slice(0, 2):
		fx.lob(from, tw.position + Vector3(0, 0.6, 0), 1.0, "scrap_lump", 3.0, func(p: Vector3):
			fx.puff(p, Color(0.45, 0.34, 0.26, 0.9), 16, 1.2)
			fx.sparks(p, Color(1.0, 0.8, 0.5))
			Audio.at(p).sfx("thud")
			if is_instance_valid(tw) and phase == "night":
				tw.knock(3.6), 1.4, 5.0)
	if n % 2 == 0:
		fx.lob(from, MapData.LH + Vector3(0.6, 3.0, 1.6), 1.5, "scrap_lump", 5.0, func(p: Vector3):
			fx.puff(p, Color(0.45, 0.34, 0.26, 0.9), 18, 1.3)
			cam.shake = maxf(cam.shake, 0.6)
			if phase == "night":
				stats.shelled = int(stats.get("shelled", 0)) + 1
				_blame("steamer", 3)
				_lose_light(_boomed(3), "The boom held"), 1.7, 5.0)

# spikes out of a mine, into whatever is close
func spikes(at: Vector3, on_purpose: bool) -> void:
	var list: Array = towers.values().filter(func(tw): return Tower.flat_dist(tw.position, at) < (6.0 if on_purpose else 3.4))
	list.sort_custom(func(a, b): return Tower.flat_dist(a.position, at) < Tower.flat_dist(b.position, at))
	for tw in list.slice(0, 3):
		fx.ray(at + Vector3(0, 0.8, 0), tw.position + Vector3(0, 1.0, 0), Color(1.0, 0.45, 0.40, 0.9), 0.3)
		tw.stun(4.0 if on_purpose else 2.0)
	if not on_purpose:
		fx.puff(at + Vector3(0, 0.8, 0), Color(0.30, 0.22, 0.34, 0.9), 14, 1.0)
		Audio.at(at).sfx("burst", 0.6)
		for e in around(at, 3.0):
			if e.kind != "spikemine":
				e.hurt(260.0 + 6.0 * day, "burst")

# it is somebody's lighthouse, and it calls
func false_call(e: Enemy, coats: int) -> void:
	fx.ring(e.position, 18.0, Color(1.0, 0.80, 0.45, 1.0) if coats == 3 else Color(0.62, 0.36, 1.0, 1.0), 1.3)
	Audio.at(e.position).sfx("horn", 0.9)
	stats.false_calls = int(stats.get("false_calls", 0)) + 1
	if coats == 3:
		lower_boat(e)
		for i in 2:
			spawn("jestercrab", ["west", "north"][i])
	elif coats == 2:
		dark_sweep(e, 16.0, 4)
		spawn("cloudram", "gale")
	else:
		for i in 3:
			spawn("wickrat", ["west", "north", "road"][i], world.lanes[["west", "north", "road"][i]].len * 0.35, 0.0)
		toll()

# the heron gets up off the tree, and goes and stands somewhere quieter
func heron_goes(e: Enemy) -> void:
	fx.text(e.hit_point() + Vector3(0, 2.0, 0), "the heron has had enough", Color(0.90, 0.95, 0.80), 24)
	boss_says.emit(e, "heron", 0)
	Audio.at(e.position).sfx("screech", 0.4)

# ---------- how the bosses of these chapters leave ----------
func _goes(e: Enemy) -> void:
	if e.kind == "lionship":
		_balloon_bursts(e)
		return
	var p := Puppet.new()
	p.position = e.position
	world.units.add_child(p)
	p.setup(world, e.kind, e.h, 0.0 if e.kind in Enemy.AFLOAT or e.fly else 0.9)
	p.face_moves = false
	p.body.rotation.y = e.pup.body.rotation.y
	p.yaw = p.body.rotation.y
	p.alt = e.pup.alt
	p.set_param("corrupt", 0.0)
	for n in Ways.COATS.get(e.kind, []) + {"whale": ["chains"], "serpent": ["muzzle", "night_n", "night_h", "night_k", "lampdark"], "walkingtree": ["heron"]}.get(e.kind, []):
		var m := p.model.find_child(n, true, false)
		if m:
			(m as Node3D).visible = false
	fx.ring(e.position, 7.0, Color(1.0, 0.85, 0.5, 1.0), 1.0)
	if e.kind != "falselight":
		fx.shafts(e.hit_point(), 7, clampf(e.pup.metres() * 1.2, 4.0, 9.0), 0.9)
	left_us.emit(e)
	# it is itself again, and that is to be seen
	if e.kind != "falselight":
		var glow := OmniLight3D.new()
		glow.light_color = Color(1.0, 0.86, 0.62)
		glow.omni_range = 6.0 + p.metres() * 1.2
		glow.light_energy = 0.0
		glow.position = Vector3(0, p.metres() * 0.8 + 1.0, p.metres() * 0.5 + 1.6)
		p.add_child(glow)
		glow.create_tween().tween_property(glow, "light_energy", 5.0, 0.7)
	var at := e.position
	var e_top := e.hit_point() + Vector3(0, e.pup.metres() * 0.4, 0)
	var tw := p.create_tween()
	match e.kind:
		"whale":
			# up once, to breathe, and down
			fx.splash(at)
			p.pose = "idle"
			tw.tween_property(p, "alt", 1.6, 1.1).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
			tw.tween_callback(func(): for i in 4: fx.splash(at + Vector3(randf_range(-2, 2), 0, randf_range(-1, 1))))
			tw.tween_property(p, "alt", -5.5, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
			tw.parallel().tween_property(p, "position", at + Vector3(-7.0, 0, 1.0), 2.2)
		"serpent":
			p.pose = "bow"
			world.set_light("serpent", at + Vector3(0, 6.0, 2.0), 16.0, 6.0, Color(1.0, 0.76, 0.42))
			tw.tween_interval(6.0)
			tw.tween_callback(func(): p.pose = "swim")
			tw.tween_property(p, "alt", -7.5, 3.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
			tw.tween_callback(func(): world.clear_light("serpent"))
		"puppeteer":
			p.pose = "bow"
			tw.tween_interval(3.4)
			tw.tween_property(p, "scale", Vector3(1.0, 0.02, 1.0), 0.9).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
		"walkingtree":
			# it has woken up, and this is as good a place as any. It will be gone by morning
			p.pose = "idle"
			tw.tween_property(p, "alt", -0.5, 1.6).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			tw.tween_interval(12.0)
			tw.tween_property(p, "alt", -7.0, 2.6)
		"galebird":
			p.pose = "fly"
			tw.tween_property(p, "alt", 9.0, 3.4).set_trans(Tween.TRANS_SINE)
			tw.parallel().tween_property(p, "position", at + Vector3(-34.0, 0, -16.0), 4.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		"falselight":
			p.pose = "idle"
			for i in 6:
				tw.tween_callback(func():
					fx.puff(at + Vector3(randf_range(-2, 2), randf_range(0.6, 3.0), randf_range(-1, 1)), Color(0.45, 0.30, 0.75, 0.9), 20, 1.6)
					fx.sparks(at + Vector3(randf_range(-2, 2), randf_range(1.0, 3.0), 0), Color(0.75, 0.6, 1.0))
					Audio.at(at).sfx("shatter", 0.8))
				tw.tween_interval(0.45)
			tw.tween_property(p, "alt", -5.0, 2.0)
		"organfish":
			# the last of its breath goes out of the pipes, and then it remembers the sea
			p.pose = "idle"
			for i in 3:
				tw.tween_callback(func():
					fx.puff(e_top + Vector3((i - 1) * 0.7, 0.2 * i, 0), Color(0.92, 0.94, 0.96, 0.8), 9, 1.1)
					Audio.at(at).sfx("horn", 0.9 - 0.2 * i))
				tw.tween_interval(0.42)
			_leaps(p, tw, at, 0.0)
		"moonammonite":
			# it draws itself in, and rolls
			p.pose = "idle"
			tw.tween_property(p, "scale", Vector3(1.10, 0.86, 1.10), 1.0).set_trans(Tween.TRANS_SINE)
			tw.tween_property(p, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			_leaps(p, tw, at, TAU)
		_:
			p.pose = "idle"
			tw.tween_interval(1.4)
			tw.tween_property(p, "alt", -6.0, 2.4).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(p.queue_free)

# off the road and back into the sea, in one jump: into the nearest water that is deep enough, on the near side if there is any
func _leaps(p: Puppet, tw: Tween, at: Vector3, turns_over: float) -> void:
	var to := Vector3.INF
	for r: float in [6.0, 7.5, 9.0, 11.0, 13.0]:
		for i in 12:
			var a := PI * 0.5 + (i + 1) / 2 * TAU / 12.0 * (1 if i % 2 == 0 else -1)
			var q := at + Vector3(cos(a), 0, sin(a)) * r
			if to == Vector3.INF and [Vector3.ZERO, Vector3(1.6, 0, 0), Vector3(-1.6, 0, 0), Vector3(0, 0, 1.6), Vector3(0, 0, -1.6)].all(func(s: Vector3): return world.ground_y(q.x + s.x, q.z + s.z) < world.tide - 0.5):
				to = Vector3(q.x, world.tide, q.z)
	if to == Vector3.INF:
		tw.tween_property(p, "alt", -6.0, 2.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		return
	var way := (to - at) * Vector3(1, 0, 1)
	tw.tween_property(p.body, "rotation:y", p.body.rotation.y + angle_difference(p.body.rotation.y, atan2(way.x, way.z)), 0.5).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(func(): Audio.at(at).sfx("gust"))
	tw.tween_method(func(k: float):
		p.position = at.lerp(to, k)
		p.alt = 4.0 * k * (1.0 - k) * 3.4 - 2.0 * maxf(0.0, k - 0.8) * 5.0
		p.body.rotation.x = turns_over * k if turns_over > 0.0 else lerpf(-0.55, 0.85, k), 0.0, 1.0, 1.15)
	tw.tween_callback(func():
		cam.shake = maxf(cam.shake, 0.9)
		for i in 5:
			fx.splash(to + Vector3(randf_range(-1.8, 1.8), 0, randf_range(-1.2, 1.2)))
		fx.ring(to, 6.0, Color(0.75, 0.95, 1.0, 1.0), 1.0))
	tw.tween_property(p, "alt", -7.0, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)

# the bag goes, and the ship comes down in the water with her guns still loaded
func _balloon_bursts(e: Enemy) -> void:
	waiting += 1
	var at := e.position
	var d0 := e.dist
	var from := e.pup.alt
	fx.puff(at + Vector3(0, from + 5.0, 0), Color(0.55, 0.08, 0.08, 0.95), 30, 2.4)
	fx.sparks(at + Vector3(0, from + 4.0, 0), Color(1.0, 0.6, 0.25))
	cam.shake = 1.2
	Audio.at(at).sfx("burst")
	boss_says.emit(e, "falls", 0)
	var p := Puppet.new()
	p.position = Vector3(at.x, world.tide, at.z)
	world.units.add_child(p)
	p.setup(world, "liondeck", G.SPRITE_H.liondeck, 0.0)
	p.face_moves = false
	p.body.rotation.y = e.pup.body.rotation.y
	p.alt = from
	var tw := p.create_tween()
	tw.tween_property(p, "alt", 0.0, 1.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await tw.finished
	if is_instance_valid(p):
		p.queue_free()
	waiting -= 1
	if phase != "night":
		return
	for i in 5:
		fx.splash(Vector3(at.x, world.tide, at.z) + Vector3(randf_range(-2.4, 2.4), 0, randf_range(-1.6, 1.6)))
	cam.shake = 1.4
	Audio.at(at).sfx("slam", 1.2)
	var s := spawn("liondeck", "channel", d0)
	s.anchor_d = d0
	s.pup.yaw = p.body.rotation.y if is_instance_valid(p) else 0.0

# ---------- the serpent, once she is herself again ----------
const ALLY_TIME := 9.0
const ALLY_R := 4.2
func call_ally(at: Vector3) -> bool:
	if ally_left <= 0 or phase != "night" or ally != null:
		return false
	ally_left -= 1
	stats.ally = int(stats.get("ally", 0)) + 1
	ally_at = at
	ally_t = ALLY_TIME
	# whichever side of the island is nearer
	var where: Vector3 = Ways.POSTS.serpent[0] if at.x < 0.0 else Ways.POSTS.serpent[1]
	ally = Puppet.new()
	ally.position = Vector3(where.x, world.tide, where.z)
	world.units.add_child(ally)
	ally.setup(world, "serpent", G.SPRITE_H.serpent, 0.0)
	ally.face_moves = false
	ally.pose = "idle"
	for n in ["net1", "net2", "net3", "muzzle", "night_n", "night_h", "night_k", "lampdark"]:
		var m := ally.model.find_child(n, true, false)
		if m:
			(m as Node3D).visible = false
	ally.alt = -7.0
	ally.create_tween().tween_property(ally, "alt", 0.0, 1.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	world.set_light("serpent", ally.position + Vector3(0, 6.0, 1.6), 17.0, 7.0, Color(1.0, 0.76, 0.42))
	for i in 3:
		fx.splash(ally.position + Vector3(randf_range(-1.6, 1.6), 0, randf_range(-1, 1)))
	Audio.at(ally.position).sfx("tide")
	return true

func _ally(delta: float) -> void:
	ally_t -= delta
	var v := ally_at - ally.position
	ally.body.rotation.y = lerp_angle(ally.body.rotation.y, atan2(v.x, v.z), 1.0 - exp(-3.0 * delta))
	if ally_t <= 0.0:
		_ally_goes()
		return
	if ally_t > ALLY_TIME - 1.2:
		return
	# her lamp follows the worst of the crowd round the place she was asked to look after
	var best: Enemy = null
	for e in around(ally_at, 9.0):
		if best == null or e.remaining() < best.remaining():
			best = e
	if best:
		ally_at = ally_at.move_toward(best.global_position, delta * 5.0)
	if Engine.get_physics_frames() % 6 != 0:
		return
	var lamp := ally.position + Vector3(0, ally.metres() * 0.84, 0) + v.normalized() * 1.6
	fx.ray(lamp, ally_at + Vector3(0, 0.6, 0), Color(1.0, 0.84, 0.50, 0.8), 0.16)
	if Engine.get_physics_frames() % 24 == 0:
		fx.ring(ally_at, ALLY_R, Color(1.0, 0.86, 0.52, 0.7), 0.4)
	for e in around(ally_at, ALLY_R):
		e.hurt((26.0 + 1.1 * day) * (1.0 if e.kind in Enemy.BOSSES else 1.4), "serpent")

func _ally_goes() -> void:
	if ally == null or not is_instance_valid(ally):
		ally = null
		return
	var p := ally
	ally = null
	world.clear_light("serpent")
	var tw := p.create_tween()
	tw.tween_property(p, "alt", -8.0, 1.8).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(p.queue_free)
