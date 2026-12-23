extends Node
# Chapters 2 to 6 played by a simple player, a few nights at a time, so several can run side by side:
#   --test-sim2=<first day>[,<nights>[,<brass>[,<glass>[,<gentle|normal|fierce>]]]]
# Starts with the island a player usually has when chapter 1 ends (17 defences, most of them finished) plus what the
# days since then would have paid for. Prints a line for every night.

var main
var game: Game
var tester

const PLAN3 := ["watch", "lamp", "harpoon", "net", "mortar"]
const PLAN4 := ["prism", "harpoon", "wave", "mortar", "mortar"]
const HOME := ["harpoon", "bell", "harpoon", "lamp", "harpoon", "watch", "harpoon", "bell", "harpoon", "harpoon", "lamp", "harpoon", "watch", "harpoon", "bell", "harpoon", "harpoon"]

func run(m, arg: String) -> void:
	main = m
	tester = get_parent()
	var a := arg.split(",")
	var first := int(a[0])
	var nights := int(a[1]) if a.size() > 1 else 5
	G.settings.nights = a[4] if a.size() > 4 else "normal"
	seed(first * 77)
	G.start_new()
	G.delete_all_saves()
	G.state.day = first
	G.state.brass = int(a[2]) if a.size() > 2 else 500
	G.state.glass = int(a[3]) if a.size() > 3 else 8
	G.state.lighthouse = 2 if first < 29 else 3
	G.state.station = true
	G.state.pool = true
	for z in G.ZONE_REVEAL_DAY:
		if int(G.ZONE_REVEAL_DAY[z]) <= first and not G.zone_open(z):
			G.state.zones.append(z)
	for k in G.TOWERS:
		G.state.unlock_seen[k] = true
	for k in ["welcome", "flats", "dock", "west", "station", "pool", "lh2", "chapter2", "skerries", "master", "lh3", "fire_tip", "snuff_tip", "chapter3", "navigator", "engineer", "golden", "swell", "hold_tip", "chapter4", "diver", "north", "lh4", "deepway", "aims", "tune", "shard_tip", "toll_tip", "beam_tip", "chapter5", "chapter6", "quarters", "ally", "west_light", "seal_tip", "greenhouse", "tackleshop", "divingrig", "lensworks"]:
		G.state.unlock_seen[k] = true
	for k in G.ENEMY_UNLOCK:
		G.state.unlock_seen["e_" + k] = true
	var t: Array = []
	for i in 17:
		t.append({"pad": i, "kind": HOME[i], "level": 2 if i % 3 != 2 or first > 24 else 1})
	# what a player would have added since: about 170 brass of building a night
	var n := clampi((first - 21) * 2 / 3, 0, 5)
	for i in n:
		t.append({"pad": 17 + i, "kind": ["mortar", "harpoon", "mortar", "net" if first > 25 else "bell", "mortar"][i], "level": clampi((first - 22 - i) / 2, 0, 2)})
	var masters := clampi((first - 24) / 2, 0, 9)
	if first > 40:
		# chapter 3: everything that chapter 2 builds, five more pads from day 42 and an invention every three days
		masters = 14 + first - 41
		# by now there has been plenty of warning about what flies
		for q in [[0, "lamp"], [9, "watch"], [6, "watch"]] + ([[2, "prism"], [15, "prism"], [4, "prism"]] if first > 50 else []):
			t[q[0]].kind = q[1]
			t[q[0]].level = 2
		G.state.hut = true
		G.state.relics = ["clapper", "compass", "feather", "wick", "lens", "mirror", "signals"] + (["windrose"] if first > 46 else []) + (["firstlamp"] if first > 53 else [])
		G.state.woken = G.state.relics.slice(0, (first - 41) / 3)
		G.state.pets = ["seal", "gull", "hermit", "wavecrab", "puffer", "puffin", "heron", "spearcrab", "tideeel", "otter"]
		for i in clampi((first - 42) * 2, 0, 5):
			t.append({"pad": 22 + i, "kind": PLAN3[i], "level": 2})
		if first > 60:
			# chapter 4: every defence a masterwork and most of them tuned once or twice, and the new ground from day 62
			masters = 40
			G.state.lighthouse = 3 if first < 67 else 4
			G.state.pets += ["jelly", "helmcrab"] + (["bellguard"] if first > 63 else []) + (["angler"] if first > 71 else [])
			G.state.relics += ["windrose", "firstlamp"].filter(func(r): return not r in G.state.relics) + (["tongue"] if first > 63 else []) + (["keystone"] if first > 72 else [])
			G.state.woken = G.state.relics.slice(0, 5 + (first - 60) / 3)
			if first > 61:
				for i in 5:
					t.append({"pad": 27 + i, "kind": PLAN4[i], "level": 2})
			if first > 67:
				t[14].kind = "sing"
				t[14].level = 2
			for i in t.size():
				t[i].tune = clampi((first - 52 - i % 5) / 7, 0, 3)
			if first > 80:
				# chapters 5 and 6: the four buildings as they come, the lenses ground, and most of what the new islands have
				G.state.pets += ["jumperfish"] + (["pearpuffer"] if first > 98 else []) + (["glassray", "tentfish"] if first > 107 else [])
				var own := {"flags": 81, "pearl": 86, "spyglass": 90, "songbone": 94, "goldpear": 98, "moonbook": 102, "roseglass": 106, "magnet": 114}
				G.state.relics += own.keys().filter(func(r): return int(own[r]) < first)
				G.state.woken = G.state.relics.slice(0, 11 + (first - 80) / 4)
				for k in Harbour.YARDS:
					if int(Harbour.YARDS[k].day) < first:
						G.state.harbour.append(k)
				G.state.lenses = clampi((first - 92) / 4, 0, 3)
				G.state.ally = first > 100
				G.state.wen.fits = 6
				# a present for every boss of the Long Watch
				for i in range(LongWatch.FROM, first):
					if G.is_boss(i):
						LongWatch.take(LongWatch.three(i)[0])
		for i in G.INVENT.size():
			if int(G.INVENT[i].day) < first:
				G.state.built.append(G.INVENT[i].two[randi() % 2].id)
	for i in t.size():
		if masters > 0 and int(t[i].level) == 2 and (i % 2 == 0 or first > 40):
			t[i].master = G.MASTER[t[i].kind][i / 2 % 2].id
			masters -= 1
	G.state.towers = t
	G.state.light_max = G.light_full()
	G.save_point("dawn")
	main.start_game(false)
	await _wait(1.0)
	while main.game == null or main.game.life == null:
		await _frames(2)
	game = main.game
	for _i in nights:
		if not await _night():
			break
	print("SIM2 DONE")

func _night() -> bool:
	var d := int(G.state.day)
	await _settle()
	_build()
	await _wait(0.2)
	Engine.time_scale = 8.0
	var g0 := 0
	while (game.keeper_busy or not game.pending.is_empty()) and g0 < 3000:
		await _frames(2)
		g0 += 1
	if g0 >= 3000:
		print("PROBLEM: the Keeper never finished building")
	Engine.time_scale = 1.0
	var masters: int = game.dir.towers.values().filter(func(t): return t.master != "").size()
	var brass := int(G.state.brass)
	Engine.time_scale = 12.0
	game.main_action()
	var guard := 0
	var most := 0
	var burn := 0.0
	while true:
		await _frames(1)
		tester._press_dialogs(game)
		_at_night()
		most = maxi(most, game.dir.enemies.size())
		guard += 1
		if game.dir.phase == "lost" or int(G.state.day) > d or guard > 60000 or G.state.get("chapter_done", false):
			break
	Engine.time_scale = 1.0
	var st: Dictionary = game.dir.stats
	print("day %2d %-22s towers %2d (%d masterworks) brass %4d | came %3d stopped %3d leaked %2d | light %2d/%d | fires %d doused %d landed %d shelled %d away %d netted %d bursts %d | %s | most at once %d | closest %.1f | %.0fs%s%s" % [d, Nights.info(d).name, game.dir.towers.size(),
		masters, brass, int(st.get("spawned", 0)), int(st.get("kills", 0)), int(st.get("leaked", 0)), int(G.state.light) if int(G.state.day) == d else int(G.state.light_max) - int(st.get("light_lost", 0)), int(G.state.light_max),
		int(st.get("fires", 0)), int(st.get("doused", 0)), int(st.get("landed", 0)), int(st.get("shelled", 0)), int(st.get("away", 0)), int(st.get("netted", 0)), int(st.get("bursts", 0)), " ".join(["stooped", "squids", "mists", "shaded", "blown", "boomed", "rammed", "tripped", "rose", "finished", "mended", "tolls", "shards_broken", "washed", "guarded", "crusts", "held_beam", "coats", "frozen", "inked", "sealed", "unsealed", "tunes", "shocked", "bottles", "blown_off", "undermined", "laced", "whistles", "battered", "called", "gusts", "false_calls", "purse", "robbed", "ally", "reserve", "wedged"].filter(func(k): return st.has(k)).map(func(k): return "%s %d" % [k, int(st[k])])), most, game.dir.min_rem, game.dir.night_time,
		"  LOST" if game.dir.phase == "lost" else "", "  STUCK" if guard > 60000 else ""])
	var dm: Dictionary = st.get("dmg", {})
	var ks: Array = dm.keys()
	ks.sort_custom(func(a, b): return float(dm[a]) > float(dm[b]))
	print("       ", ", ".join(ks.map(func(k): return "%s %d" % [k, int(dm[k])])))
	if game.dir.phase == "lost" or G.state.get("chapter_done", false):
		return false
	await _wait(0.3)
	return true

func _settle() -> void:
	var t0 := 0
	while (game.busy or game.hud.has_dialog()) and t0 < 4000:
		tester._press_dialogs(game)
		await _frames(2)
		t0 += 1

# spends what there is: the Skerries first, then levels, then the lighthouse, then masterworks
func _build() -> void:
	var d := int(G.state.day)
	if d >= 28 and int(G.state.lighthouse) < 3 and G.spend({"brass": 520, "glass": 9}):
		game._raise_lighthouse(3)
	if d >= 66 and int(G.state.lighthouse) < 4 and G.spend({"brass": 1600, "glass": 20}):
		game._raise_lighthouse(4)
	for k in Harbour.YARDS:
		if d >= int(Harbour.YARDS[k].day) and not G.moored(k) and G.spend(Harbour.YARDS[k].cost):
			Harbour._raise(game, k)
	if G.moored("lensworks") and int(G.state.lenses) < 3 and G.can_afford(Harbour.GRINDS[int(G.state.lenses)]):
		Harbour.grind(game)
	if G.moored("greenhouse") and str(G.state.flower) == "":
		Harbour.cut(game, "door")
	var plan := ["mortar", "harpoon", "mortar", "net", "mortar"] + PLAN3 + PLAN4
	for i in G.INVENT.size():
		if d >= int(G.INVENT[i].day) and G.invented(i) == "" and G.spend(G.INVENT[i].cost):
			G.state.built.append(G.INVENT[i].two[randi() % 2].id)
	while d >= 42 and int(G.state.glass) > 20 and G.state.woken.size() < G.state.relics.size() and G.can_afford(G.wake_cost()):
		G.spend(G.wake_cost())
		G.state.woken.append(G.state.relics.filter(func(r): return not G.woken(r))[0])
	# the Prism Tower takes the place of a harpoon on the ridge, one on the west road and one by the door
	if d >= 48:
		for i in [2, 15, 4]:
			if game.world.pads[i].tower and game.world.pads[i].tower.kind == "harpoon" and int(G.state.brass) >= 400:
				game.sell(i)
				game.order_build(i, "prism")
				break
	if d >= 68 and game.world.pads[14].tower and game.world.pads[14].tower.kind != "sing" and int(G.state.brass) >= 400:
		game.sell(14)
		game.order_build(14, "sing")
	# the Net Caster takes the place of two of the harpoons by the road
	if d >= 25:
		for i in [8, 13]:
			if game.world.pads[i].tower and game.world.pads[i].tower.kind == "harpoon" and int(G.state.brass) >= 0:
				game.sell(i)
				game.order_build(i, "net")
	for p in game.world.pads:
		if p.tower == null and G.zone_open(int(p.zone)) and not game.pending.has(int(p.index)):
			var k: String = plan[(int(p.index) - 17) % plan.size()] if int(p.index) >= 17 else "harpoon"
			if not G.tower_unlocked(k):
				k = "harpoon"
			if int(G.state.brass) >= int(G.TOWERS[k].cost[0]):
				game.order_build(int(p.index), k)
	for tw in game.dir.towers.values():
		while tw.level < mini(game.MAX_LEVEL(), G.TOWERS[tw.kind].cost.size() - 1) and int(G.state.brass) >= int(G.TOWERS[tw.kind].cost[tw.level + 1]):
			game.order_upgrade(int(tw.pad.index))
	if d >= G.MASTER_DAY:
		for tw in game.dir.towers.values():
			if tw.master == "" and tw.level >= 2 and G.can_afford(G.MASTER_COST):
				game.order_master(int(tw.pad.index), str(G.MASTER[tw.kind][randi() % 2].id))
	if d >= G.TUNE_DAY:
		for tw in game.dir.towers.values():
			if tw.master != "" and tw.tune < 3 and int(G.state.brass) > int(G.TUNE_COST[tw.tune]) + 300:
				game.order_tune(int(tw.pad.index))
	game.select_pad(-1)

func _at_night() -> void:
	if game.dir.phase != "night" or game.busy:
		return
	if Engine.get_physics_frames() % 40 == 0:
		for i in game.dir.towers:
			if game.dir.towers[i].burning > 3.0 and int(game.dir.towers[i].pad.zone) != 8:
				game._send_keeper(i)
			elif game.dir.towers[i].sealed > 3.0:
				game._send_seal(i)
		for s in game.dir.shards:
			game._send_hammer(s)
		if game.dir.ally_left > 0 and game.dir.wave >= game.dir.waves.size() - 2:
			var far: Array = game.dir.enemies.filter(func(e): return is_instance_valid(e) and not e.dead and not e.sunk and (e.kind in Enemy.BOSSES or e.hp > 4000.0))
			if not far.is_empty():
				game.dir.call_ally(far[0].global_position)
	# the beam in its own hands: on the boss, or on whatever is toughest and near enough
	if game.dir.can_hold() or game.dir.holding:
		var best: Enemy = null
		for e in game.dir.enemies:
			if is_instance_valid(e) and not e.dead and e.visible and not e.sunk and Tower.flat_dist(e.position, MapData.LH) < 34.0 and not e.kind in ["glassback", "splinter"]:
				if best == null or e.hp > best.hp:
					best = e
		if best:
			if not game.dir.holding and best.hp > 900.0:
				game.toggle_beam()
			var mm := InputEventMouseMotion.new()
			mm.position = game.rig.unproject_position(best.global_position)
			mm.global_position = mm.position
			Input.parse_input_event(mm)
	tester._ai_night(game)

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame
