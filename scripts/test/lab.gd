extends Node
# What each defence is worth:  --test-lab=<day>,<how much tougher>,<kind[:master],kind…|all>[,<seeds>]
# A fort such as a player has by that day stands on every open pad. Then the pads the most creatures pass (SWAP) are given over
# to one kind of defence after another, all at the best level there is that day, and the same night is played against each. The
# creatures are made so tough that part of them gets through. Prints how much of all their health reached the door: less is
# better, and "nothing" (those pads left empty) says how much there is to gain. No beam, no flares, nobody to put out fires.
#
# TL_DARE=thick+many (dark lanterns) TL_SAVE=<a saved game> --test-lab=<day,day…>,x1.0+x1.2…,HERE   the real fort of that game, with all it owns, against those nights at
# 1, 1.2… times what they are, bosses and beam and all. Says how much of the Light each would have cost.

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

# the fort of a saved game, on nights that it has not come to yet, too
func _forts(days: PackedStringArray, by: PackedStringArray) -> void:
	await start(int(days[0]))
	var had: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TL_SAVE")))
	var towers: Array = had.towers
	for on in days:
		var d := int(on)
		var row: Array = []
		for k in by:
			seed(100)
			for q in ["relics", "woken", "built", "pets", "harbour", "folk", "watch", "lenses", "lighthouse", "zones"]:
				if had.has(q):
					G.state[q] = had[q]
			G.state.lighthouse = int(had.lighthouse)
			G.state.day = d
			var dir: Director = game.dir
			for p in game.world.pads:
				if p.tower:
					dir.remove_tower(p)
			await get_tree().process_frame
			for t in towers:
				var tw := dir.place_tower(game.world.pads[int(t.pad)], str(t.kind), int(t.level), str(t.get("master", "")))
				tw.set_tune(int(OS.get_environment("TL_TUNE")) if OS.has_environment("TL_TUNE") else int(t.get("tune", 0)))
				tw.aims = str(t.get("aims", "front"))
			G.state.light = 99999
			G.state.light_max = 99999
			dir.dares = Array(OS.get_environment("TL_DARE").split("+", false))
			dir.start_night(d)
			dir.tough *= float(k.trim_prefix("x"))
			var n := 0
			Engine.time_scale = 16.0
			Engine.max_physics_steps_per_frame = 24
			while dir.phase == "night" and int(G.state.light) > 90000 and n < 60000:
				await get_tree().process_frame
				n += 1
			row.append("%s: %4d" % [k, 99999 - int(G.state.light)])
			Engine.time_scale = 1.0
			dir.end_night()
			dir.clear_enemies()
			dir.phase = "day"
		print("FORT day %3d  %-26s  Light lost of %d   %s" % [d, Nights.info(d).name, int(had.light_max), "   ".join(row)])
	print("LAB DONE")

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
	Engine.time_scale = 16.0
	Engine.max_physics_steps_per_frame = 24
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
