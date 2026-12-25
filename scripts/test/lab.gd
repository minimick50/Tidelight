extends Node
# What each defence is worth:  --test-lab=<day>,<how much tougher>,<kind[:master],kind…|all>[,<seeds>]
# A fort such as a player has by that day stands on every open pad. Then the pads the most creatures pass (SWAP) are given over
# to one kind of defence after another, all at the best level there is that day, and the same night is played against each. The
# creatures are made so tough that part of them gets through. Prints how much of all their health reached the door: less is
# better, and "nothing" (those pads left empty) says how much there is to gain. No beam, no flares, nobody to put out fires.
#
# TL_DARE=thick+many (dark lanterns) TL_SAVE=<a saved game> --test-lab=<day,day…>,x1.0+x1.2…,HERE   the real fort of that game, with all it owns, against those nights at
# 1, 1.2… times what they are, bosses and beam and all. Says how much of the Light each would have cost. TL_SEEDS=3 plays each so often and
# takes the middle. TL_FLARE=red|star|moon fires all the flares there are of that kind (or TL_FLARES=8), each into the biggest bunch.
# TL_FITS=3 TL_TUNE=2 makes a middling fort out of a good one: so many sets of Wen's fittings, everything tuned so often. TL_PLAIN=1 (with TL_FITS=1) does it for
# the first forty days: no masterworks, and every other defence a level lower. TL_HOLD=1 holds the beam by hand whenever it can be. TL_BOX=hot+slow is what has been taken out of the glass box.
# TL_MANY=1.5 is half as many creatures again.

var main
var game: Game
const SWAP := [2, 4, 5, 3, 14, 10]
const FORT := {10: ["harpoon", "bell", "harpoon", "harpoon", "harpoon", "bell"], 30: ["harpoon", "lamp", "mortar", "bell", "watch", "harpoon", "net", "harpoon"],
	50: ["harpoon", "prism", "mortar", "bell", "watch", "lamp", "net", "harpoon"], 70: ["prism", "mortar", "bell", "watch", "lamp", "net", "harpoon", "wave"]}

# a fort of a bit of everything, the later ones too: "NEW" as a kind puts one of these on every pad, "OLD" the fort above. How much
# tougher the creatures have to be for NEW to let as much through as OLD says how much stronger the later defences make a player
const MIXED := {15: ["harpoon", "kettle", "lamp", "kelp", "sling", "bell", "watch", "harpoon"], 36: ["harpoon", "kettle", "mortar", "pots", "lamp", "barrel", "net", "kelp", "watch", "bell"],
	58: ["prism", "rod", "kettle", "mortar", "kites", "pots", "horn", "barrel", "lamp", "fixer", "net"], 78: ["lance", "ice", "rod", "prism", "wave", "kites", "mortar", "pots", "sing", "kettle", "horn", "fixer"],
	98: ["tin", "lance", "burnglass", "ice", "firefly", "prism", "rod", "wave", "kettle", "kites", "pots", "fixer", "sing"], 113: ["thunder", "tin", "clock", "lance", "burnglass", "ice", "firefly", "prism", "rod", "wave", "kettle", "kites", "pots", "fixer", "sing"]}

func run(m, arg: String) -> void:
	main = m
	var a := arg.split(",")
	if a[-1] == "HERE":
		await _forts(a.slice(0, a.size() - 2), a[-2].split("+"))
		return
	var day := int(a[0])
	var tough := float(a[1])
	var kinds: Array = Array(a[2].split("+"))
	var seeds := int(a[3]) if a.size() > 3 else 1
	if a[2] == "all":
		kinds = G.TOWERS.keys().filter(func(k): return int(G.TOWERS[k].unlock) <= day)
	kinds.push_front("nothing")
	await start(day)
	await _measure(kinds, day, tough, seeds)

# the island on that day, with nothing built, and nobody told about the end of the night
func start(day: int) -> void:
	G.settings.nights = "normal"
	G.start_new()
	G.delete_all_saves()
	G.state.day = day
	G.state.brass = 0
	for z in G.ZONE_REVEAL_DAY:
		if int(G.ZONE_REVEAL_DAY[z]) <= day and not G.zone_open(z):
			G.state.zones.append(z)
	for k in G.TOWERS:
		G.state.unlock_seen[k] = true
	for k in ["welcome", "flats", "dock", "west", "station", "pool", "lh2", "chapter2", "skerries", "master", "lh3", "fire_tip", "snuff_tip", "chapter3", "navigator", "engineer", "golden", "swell", "hold_tip", "chapter4", "diver", "north", "lh4", "deepway", "aims", "tune", "shard_tip", "toll_tip", "beam_tip", "chapter5", "chapter6", "quarters", "ally", "west_light", "seal_tip", "greenhouse", "tackleshop", "divingrig", "lensworks", "places_tip"]:
		G.state.unlock_seen[k] = true
	for k in G.ENEMY_UNLOCK:
		G.state.unlock_seen["e_" + k] = true
	main.start_game()
	await get_tree().create_timer(1.0, true, false, true).timeout
	while main.game == null or main.game.life == null:
		await get_tree().process_frame
	game = main.game
	game.dir.night_won.disconnect(game._on_night_won)

# As in the game, only without waiting for the clock: with "--fixed-fps 60" (lab.sh has it) every step is a sixtieth of a second, however long
# it takes to work out. Never do this with a high Engine.time_scale: at sixteen times the speed every step is a quarter of a second, quick
# defences miss half their shots, and a fort looks far weaker than it is. TL_SPEED=3 is the game with its speed button at 3.
func _as_fast_as_it_goes() -> void:
	if absf(get_process_delta_time() / Engine.time_scale - 1.0 / 60.0) > 0.0005:
		print("LAB: START IT WITH --fixed-fps 60 (lab.sh does), or none of this is true")
	Engine.time_scale = float(OS.get_environment("TL_SPEED")) if OS.has_environment("TL_SPEED") else 1.0

# the fort of a saved game, on nights that it has not come to yet, too
func _forts(days: PackedStringArray, by: PackedStringArray) -> void:
	await start(int(days[0]))
	var had: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TL_SAVE")))
	var towers: Array = had.towers
	for on in days:
		var d := int(on)
		var row: Array = []
		for k in by:
			var all: Array = []
			near.clear()
			for s in maxi(1, int(OS.get_environment("TL_SEEDS"))):
				all.append(await _fort_night(had, towers, d, float(k.trim_prefix("x")), 100 + s * 17))
			row.append("%s: %4d  (%s) %2d m" % [k, all.reduce(func(a, b): return a + b, 0) / all.size(), " ".join(all), int(near.min())])
		print("FORT day %3d  %-26s  Light lost of %d   %s" % [d, Nights.info(d).name, int(had.light_max), "   ".join(row)])
	print("LAB DONE")

# how much Light that night costs that fort (and how near to the door anything came)
var near: Array = []
func _fort_night(had: Dictionary, towers: Array, d: int, tougher: float, s: int) -> int:
	seed(s)
	for q in ["relics", "woken", "built", "pets", "harbour", "folk", "watch", "lenses", "lighthouse", "zones", "named", "wen", "catch", "ally"]:
		if had.has(q):
			G.state[q] = had[q]
	G.state.lighthouse = int(had.lighthouse)
	Trader.st().tonight = []
	if OS.has_environment("TL_FITS"):
		Trader.st().fits = int(OS.get_environment("TL_FITS"))
	G.state.day = d
	var dir: Director = game.dir
	for p in game.world.pads:
		if p.tower:
			dir.remove_tower(p)
	await get_tree().process_frame
	for t in towers:
		var plain := OS.has_environment("TL_PLAIN")
		var tw := dir.place_tower(game.world.pads[int(t.pad)], str(t.kind), int(t.level) - (int(t.pad) % 2 if plain and int(t.level) > 0 else 0), str(t.get("master", "")) if not plain else "")
		tw.set_tune(int(OS.get_environment("TL_TUNE")) if OS.has_environment("TL_TUNE") else int(t.get("tune", 0)))
		tw.aims = str(t.get("aims", "front"))
	G.state.light = 99999
	G.state.light_max = 99999
	dir.dares = Array(OS.get_environment("TL_DARE").split("+", false))
	dir.box = Array(OS.get_environment("TL_BOX").split("+", false))
	dir.start_night(d)
	dir.tough *= tougher
	if OS.has_environment("TL_MANY"):
		dir._crowd(float(OS.get_environment("TL_MANY")) - 1.0)
	if OS.has_environment("TL_FLARES"):
		dir.flares = int(OS.get_environment("TL_FLARES"))
	var n := 0
	var out := ""
	_as_fast_as_it_goes()
	var kind := OS.get_environment("TL_FLARE")
	while dir.phase == "night" and int(G.state.light) > 99999 - 3 * int(had.light_max) and n < 90000:
		await get_tree().process_frame
		for e in dir.enemies:
			if is_instance_valid(e) and e.kind in Enemy.BOSSES and not e.has_meta("lab"):
				e.set_meta("lab", true)
				e.maxhp *= tougher
				e.hp *= tougher
		if out == "" and 99999 - int(G.state.light) >= int(had.light_max):
			var b := dir.boss_ref
			out = "the lamp would have gone out after %d seconds" % int(dir.night_time)
			if is_instance_valid(b) and not b.dead:
				out += ", %s %d m from the door with %d%% of its health left%s" % [b.kind, int(b.remaining()), int(100.0 * b.hp / b.maxhp), ", %d pieces still on it" % b.ways.coats if b.ways and b.ways.coats > 0 else ""]
		if kind != "" and n % 6 == 0:
			_fire(dir, kind)
		if OS.has_environment("TL_HOLD"):
			_hold(dir)
		n += 1
	var lost := 99999 - int(G.state.light)
	near.append(dir.min_rem)
	print("   x%.2f: lost %d%s  %s  %d came, the nearest to %d m, %d brass" % [tougher, lost, ("; " + out) if out != "" else "", dir.stats.get("through", {}), int(dir.stats.spawned), int(dir.min_rem), int(dir.stats.brass)])
	if kind != "":
		print("   flares fired %d, the most under one %d, damage %d" % [int(dir.stats.flares), int(dir.stats.get("flare_best", 0)), int(dir.stats.dmg.get("flare", 0))])
	Engine.time_scale = 1.0
	dir.end_night()
	dir.clear_enemies()
	dir.phase = "day"
	return lost

# the great lamp held by hand, as often as it can be, on whatever is nearest the door
func _hold(dir: Director) -> void:
	var near: Enemy = null
	for e in dir.enemies:
		if is_instance_valid(e) and not e.dead and e.visible and (near == null or e.remaining() < near.remaining()):
			near = e
	if dir.holding:
		if near:
			Game.hand_at = near.global_position
		else:
			dir.let_beam_go()
	elif near and near.remaining() < 30.0 and dir.can_hold():
		Game.hand_at = near.global_position
		dir.hold_beam()

# a flare into the biggest bunch that anything can reach, once there is one worth it
func _fire(dir: Director, kind: String) -> void:
	# one at a time: not while the last is still in the air, or burning
	if dir.flares <= 0 or not dir.flare_zones.is_empty() or not dir.sky.flares.is_empty():
		return
	var most := 0
	var at := Vector3.ZERO
	for e in dir.enemies:
		if is_instance_valid(e) and not e.dead and e.visible and e.remaining() < 45.0:
			var n := dir.around(e.global_position, 5.0).size()
			if n > most:
				most = n
				at = e.global_position
	if most >= (4 if dir.wave < dir.waves.size() - 1 else 3):
		dir.fire_flare(at, kind)

func _measure(kinds: Array, day: int, tough: float, seeds: int) -> void:
	var level := 1 if day < G.LEVEL3_DAY else 2
	for k in kinds:
		var got := 0.0
		var n := 0
		var secs := 0.0
		var brass := 0
		for s in seeds:
			seed(100 + s * 17)
			var r: Array = await _night(day, tough, k, level)
			got += r[0]
			n += r[1]
			secs += r[2]
			brass += r[3]
		var kind: String = k.get_slice("~", 0).get_slice(":", 0)
		var cost := 0
		if k != "nothing" and not k.begins_with("OLD") and not k.begins_with("NEW"):
			for l in level + 1:
				cost += int(G.TOWERS[kind].cost[l])
		print("LAB day %d  %-18s through %5.1f%%  (%d of them)  %4d brass a piece  %.0fs  earned %d" % [day, k, got / seeds * 100.0, n / seeds, cost, secs / seeds, brass / seeds])
	print("LAB DONE")

func _night(day: int, tough: float, what: String, level: int) -> Array:
	var dir: Director = game.dir
	for p in game.world.pads:
		if p.tower:
			dir.remove_tower(p)
	await get_tree().process_frame
	# "sing~prism": one of the first, and the second on the other pads
	var one := what.get_slice("~", 0) if "~" in what else ""
	what = what.get_slice("~", 1) if one != "" else what
	# "NEW-thunder": the mixed fort with harpoons where those would be
	var less := what.get_slice("-", 1) if what.begins_with("NEW-") else ""
	what = "NEW" if less != "" else what
	var kind := what.get_slice(":", 0)
	var master := what.get_slice(":", 1) if ":" in what else ""
	var fort: Array = FORT[10 if day < 22 else (30 if day < 48 else (50 if day < 68 else 70))]
	var n := 0
	for p in game.world.pads:
		if not G.zone_open(int(p.zone)):
			continue
		if what in ["OLD", "NEW"]:
			var l: Array = fort if what == "OLD" else MIXED[MIXED.keys().filter(func(q): return q <= day).max()]
			var kk: String = l[n % l.size()]
			n += 1
			if kk == less or int(G.TOWERS[kk].unlock) > day or (G.TOWERS[kk].has("one") and n > 1):
				kk = "harpoon"
			dir.place_tower(p, kk, level, G.MASTER[kk][n % 2].id if day > 30 else "")
			continue
		if int(p.index) in SWAP:
			if one != "" and int(p.index) == SWAP[1]:
				dir.place_tower(p, one.get_slice(":", 0), level, one.get_slice(":", 1) if ":" in one else "")
			elif kind != "nothing" and not (G.TOWERS[kind].has("one") and int(p.index) != SWAP[0]):
				dir.place_tower(p, kind, level, master)
			continue
		var k: String = fort[n % fort.size()]
		n += 1
		if int(G.TOWERS[k].unlock) > day:
			k = "harpoon"
		dir.place_tower(p, k, level, G.MASTER[k][n % 2].id if day > 30 else "")
	G.state.light = 99999
	G.state.brass = 0
	dir.start_night(day)
	dir.mods = dir.mods.filter(func(x): return not x in ["snuffers", "fires"]) + ["blackout"]
	dir.tough = tough
	dir.shutters = 0
	# the same creatures every time, without the bosses
	for w in dir.waves:
		for b in Enemy.BOSSES:
			w.erase(b)
	var all := {}
	var through := [0.0, 0]
	var guard := 0
	_as_fast_as_it_goes()
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	while dir.phase == "night" and guard < 40000:
		await get_tree().process_frame
		guard += 1
		for e in dir.enemies:
			if is_instance_valid(e) and not all.has(e.get_instance_id()):
				all[e.get_instance_id()] = e.maxhp
				e.leaked.connect(func(x):
					through[0] += x.hp
					through[1] += 1)
	var secs := dir.night_time
	Engine.time_scale = 1.0
	dir.end_night()
	dir.clear_enemies()
	dir.phase = "day"
	var most := 0.0
	for k in all:
		most += all[k]
	return [through[0] / maxf(1.0, most), through[1], secs, int(G.state.brass)]
