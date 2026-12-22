extends Node
# Chapter 2 played by a simple player, a few nights at a time, so several can run side by side:
#   --test-sim2=<first day>[,<nights>[,<brass>[,<glass>[,<gentle|normal|fierce>]]]]
# Starts with the island a player usually has when chapter 1 ends (17 defences, most of them finished) plus what the
# days since then would have paid for. Prints a line for every night.

var main
var game: Game
var tester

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
	for k in ["welcome", "flats", "dock", "west", "station", "pool", "lh2", "chapter2", "skerries", "master", "lh3", "fire_tip", "snuff_tip"]:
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
	for i in t.size():
		if masters > 0 and int(t[i].level) == 2 and i % 2 == 0:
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
	print("day %2d %-22s towers %2d (%d masterworks) brass %4d | came %3d stopped %3d leaked %2d | light %2d/%d | fires %d doused %d landed %d shelled %d away %d netted %d bursts %d | most at once %d | closest %.1f | %.0fs%s%s" % [d, Nights.info(d).name, game.dir.towers.size(),
		masters, brass, int(st.get("spawned", 0)), int(st.get("kills", 0)), int(st.get("leaked", 0)), int(G.state.light) if int(G.state.day) == d else int(G.state.light_max) - int(st.get("light_lost", 0)), int(G.state.light_max),
		int(st.get("fires", 0)), int(st.get("doused", 0)), int(st.get("landed", 0)), int(st.get("shelled", 0)), int(st.get("away", 0)), int(st.get("netted", 0)), int(st.get("bursts", 0)), most, game.dir.min_rem, game.dir.night_time,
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
	var plan := ["mortar", "harpoon", "mortar", "net", "mortar"]
	# the Net Caster takes the place of two of the harpoons by the road
	if d >= 25:
		for i in [8, 13]:
			if game.world.pads[i].tower and game.world.pads[i].tower.kind == "harpoon" and int(G.state.brass) >= 0:
				game.sell(i)
				game.order_build(i, "net")
	for p in game.world.pads:
		if p.tower == null and G.zone_open(int(p.zone)) and not game.pending.has(int(p.index)):
			var k: String = plan[(int(p.index) - 17) % 5] if int(p.index) >= 17 else "harpoon"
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
	game.select_pad(-1)

func _at_night() -> void:
	if game.dir.phase != "night" or game.busy:
		return
	if Engine.get_physics_frames() % 40 == 0:
		for i in game.dir.towers:
			if game.dir.towers[i].burning > 3.0 and int(game.dir.towers[i].pad.zone) != 8:
				game._send_keeper(i)
	tester._ai_night(game)

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame
