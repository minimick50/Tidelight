extends Node
# Automated checks: screenshots of key screens, and a full 20-day simulation with a simple player.

var main
var shots_dir := "user://shots/"
var log_lines: Array = []

func run(m, mode: String) -> void:
	main = m
	DirAccess.make_dir_recursive_absolute(shots_dir)
	# any test can be run with the writing bigger: TEXT_SIZE=larger
	if OS.has_environment("TEXT_SIZE"):
		G.settings.text = OS.get_environment("TEXT_SIZE")
		main.apply_size()
	if mode.begins_with("--test-sim2="):
		var s2 = load("res://scripts/test/ch2sim.gd").new()
		add_child(s2)
		await s2.run(main, mode.substr("--test-sim2=".length()))
	elif mode.begins_with("--test-sim"):
		await _sim()
	elif mode.begins_with("--test-shots"):
		await _shots(mode)
	elif mode.begins_with("--test-boss"):
		await _boss_shot()
	elif mode.begins_with("--test-flows"):
		await _flows(mode.ends_with("=shots"))
	elif mode.begins_with("--test-last="):
		await _last_night(float(mode.substr("--test-last=".length())))
	elif mode.begins_with("--test-monkey="):
		var mk = load("res://scripts/test/monkey.gd").new()
		add_child(mk)
		await mk.run(main, mode.substr("--test-monkey=".length()))
	elif mode.begins_with("--test-whatis="):
		var wi = load("res://scripts/test/whatis.gd").new()
		add_child(wi)
		await wi.run(main, mode.substr("--test-whatis=".length()))
	elif mode.begins_with("--test-findspot="):
		var fs = load("res://scripts/test/findspot.gd").new()
		add_child(fs)
		await fs.run(main, mode.substr("--test-findspot=".length()))
	elif mode.begins_with("--test-census="):
		var cs = load("res://scripts/test/census.gd").new()
		add_child(cs)
		await cs.run(main, mode.substr("--test-census=".length()))
	elif mode.begins_with("--test-cost="):
		var ct = load("res://scripts/test/cost.gd").new()
		add_child(ct)
		await ct.run(main, mode.substr("--test-cost=".length()))
	elif mode.begins_with("--test-cpu="):
		var cp = load("res://scripts/test/cpu.gd").new()
		add_child(cp)
		await cp.run(main, mode.substr("--test-cpu=".length()))
	elif mode.begins_with("--test-sound="):
		var so = load("res://scripts/test/soundtest.gd").new()
		add_child(so)
		await so.run(main, mode.substr("--test-sound=".length()))
	elif mode.begins_with("--test-hitch"):
		var hh = load("res://scripts/test/hitch.gd").new()
		add_child(hh)
		await hh.run(main)
	elif mode.begins_with("--test-perf"):
		var pf = load("res://scripts/test/perf.gd").new()
		add_child(pf)
		await pf.run(main, mode.ends_with("=4"), mode.trim_prefix("--test-perf=").split("|") if mode.contains(",") else PackedStringArray())
	elif mode.begins_with("--test-clicks"):
		var ck = load("res://scripts/test/clicker.gd").new()
		add_child(ck)
		if mode.ends_with("=2"):
			await ck.run2(main)
		elif mode.ends_with("=3"):
			await ck.run3(main)
		elif mode.ends_with("=4"):
			await ck.run4(main)
		elif mode.ends_with("=5"):
			await ck.run5(main)
		else:
			await ck.run(main)
	elif mode.begins_with("--test-daybreak"):
		var db = load("res://scripts/test/daybreak.gd").new()
		add_child(db)
		await db.run(main, mode.get_slice("=", 1) if "=" in mode else "")
	elif mode.begins_with("--test-trader"):
		var tt = load("res://scripts/test/tradertest.gd").new()
		add_child(tt)
		var tr := mode.get_slice("=", 1).split(",") if "=" in mode else PackedStringArray(["0", "99"])
		await tt.run(main, int(tr[0]), int(tr[1]))
	elif mode.begins_with("--test-book"):
		var bk = load("res://scripts/test/booktest.gd").new()
		add_child(bk)
		await bk.run(main)
	elif mode.begins_with("--test-chapter="):
		var ch = load("res://scripts/test/chaptertest.gd").new()
		add_child(ch)
		await ch.run(main, int(mode.get_slice("=", 1)))
	elif mode.begins_with("--test-watch"):
		var wl = load("res://scripts/test/watchlist.gd").new()
		add_child(wl)
		await wl.run(main, int(mode.get_slice("=", 1)) if "=" in mode else 40)
	elif mode.begins_with("--test-named"):
		var nm = load("res://scripts/test/namedtest.gd").new()
		add_child(nm)
		var nr := mode.get_slice("=", 1).split(",") if "=" in mode else PackedStringArray(["1", "99"])
		await nm.run(main, int(nr[0]), int(nr[1]))
	elif mode.begins_with("--test-happen"):
		var hp = load("res://scripts/test/haptest.gd").new()
		add_child(hp)
		await hp.run(main, mode.substr("--test-happen=".length()))
	elif mode.begins_with("--test-folk"):
		var fk = load("res://scripts/test/folktest.gd").new()
		add_child(fk)
		await fk.run(main, mode.get_slice("=", 1) if "=" in mode else "")
	elif mode.begins_with("--test-asks"):
		var ak = load("res://scripts/test/asktest.gd").new()
		add_child(ak)
		await ak.run(main)
	elif mode.begins_with("--test-riddles="):
		var rdl = load("res://scripts/test/playtest.gd").new()
		add_child(rdl)
		await rdl.riddles_of(main, mode.get_slice("=", 1))
	elif mode.begins_with("--test-dares"):
		var da = load("res://scripts/test/darestest.gd").new()
		add_child(da)
		await da.run(main)
	elif mode.begins_with("--test-feats"):
		var ft = load("res://scripts/test/featstest.gd").new()
		add_child(ft)
		await ft.run(main)
	elif mode.begins_with("--test-deck"):
		var dk = load("res://scripts/test/decktest.gd").new()
		add_child(dk)
		await dk.run(main, mode.get_slice("=", 1) if "=" in mode else "")
	elif mode.begins_with("--test-helps"):
		var he = load("res://scripts/test/helptest.gd").new()
		add_child(he)
		await he.run(main, mode.get_slice("=", 1) if "=" in mode else "")
	elif mode.begins_with("--test-arms"):
		var at = load("res://scripts/test/armstest.gd").new()
		add_child(at)
		await at.run(main, mode.get_slice("=", 1) if "=" in mode else "")
	elif mode.begins_with("--test-walk="):
		var wt = load("res://scripts/test/walktest.gd").new()
		add_child(wt)
		await wt.run(main, mode.get_slice("=", 1))
	elif mode.begins_with("--test-lab="):
		var lab = load("res://scripts/test/lab.gd").new()
		add_child(lab)
		await lab.run(main, mode.get_slice("=", 1))
	elif mode.begins_with("--test-places"):
		var plt = load("res://scripts/test/placestest.gd").new()
		add_child(plt)
		await plt.run(main, mode.get_slice("=", 1) if mode.contains("=") else "")
	elif mode.begins_with("--test-voices"):
		var vt = load("res://scripts/test/voicetest.gd").new()
		add_child(vt)
		await vt.run(main)
	elif mode.begins_with("--test-catch"):
		var ct = load("res://scripts/test/catchtest.gd").new()
		add_child(ct)
		ct.run()
	elif mode.begins_with("--test-play"):
		var pl = load("res://scripts/test/playtest.gd").new()
		add_child(pl)
		await pl.run(main, mode.substr("--test-play=".length()))
	elif mode == "--test-weather":
		var wt = load("res://scripts/test/weathertest.gd").new()
		add_child(wt)
		await wt.run(main)
	elif mode.begins_with("--test-tide"):
		var td = load("res://scripts/test/tidetest.gd").new()
		add_child(td)
		await td.run(main, int(mode.get_slice("=", 1)) if "=" in mode else 1)
	elif mode.begins_with("--test-explore"):
		await _explore_test(mode)
	elif mode.begins_with("--test-shoot="):
		var sh = load("res://scripts/test/shooter.gd").new()
		add_child(sh)
		await sh.run(main, mode.substr("--test-shoot=".length()))
		# at the highest quality, without a graphics card, closing the game takes minutes after the last picture: there is nothing left to save
		if Gfx.level == 3 and OS.has_feature("linux"):
			OS.kill(OS.get_process_id())
	get_tree().quit()

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func _snap(name: String) -> void:
	await _frames(3)
	var img := get_viewport().get_texture().get_image()
	img.save_png(shots_dir + name + ".png")
	print("shot ", name)

func _press_dialogs(game) -> bool:
	var pressed := false
	for c in main.ui_layer.get_children():
		if c is Cutscene and not c.finished:
			c._end()
	if game == null or game.hud == null:
		return false
	var prefer := ["Light the lamps", "Rest", "Light them", "A new day", "Understood", "Good", "Go ashore", "Sail home", "Keep the light", "Take this one", "Try again from this morning"]
	var btns: Array = []
	_collect(game.hud.dialog_layer, btns)
	prefer.append_array(["Thank you", "Good day", "Not today"])
	for want in prefer:
		for b in btns:
			if b.text == want and not b.disabled:
				b.pressed.emit()
				return true
	return pressed

func _collect(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Button:
			out.append(c)
		_collect(c, out)

# ---------- simulation ----------
func _sim() -> void:
	G.start_new()
	G.delete_all_saves()
	main.start_game()
	await _wait(1.0)
	while main.game == null or main.game.life == null:
		await _frames(2)
	var game: Game = main.game
	var result := "won"
	while int(G.state.day) <= 20:
		var d := int(G.state.day)
		var t0 := 0
		while game.busy or game.hud.has_dialog():
			_press_dialogs(game)
			await _frames(2)
			t0 += 1
			if t0 > 4000:
				break
		_ai_build(game)
		await _wait(0.3)
		while game.keeper_busy or not game.pending.is_empty():
			await _frames(2)
		var towers := game.dir.towers.size()
		var brass_before := int(G.state.brass)
		Engine.time_scale = 16.0
		game.main_action()
		var guard := 0
		while true:
			await _frames(1)
			_press_dialogs(game)
			_ai_night(game)
			guard += 1
			if game.dir.phase == "lost" or (int(G.state.day) > d) or guard > 200000:
				break
			if G.is_boss(d) and G.state.get("chapter_done", false):
				break
		Engine.time_scale = 1.0
		var line := "day %2d  towers %2d  brass %4d  light_left %2d/%d  kills %4d  closest %5.1f  path %5.1f  night %4.0fs" % [d, towers, brass_before, int(G.state.light), int(G.state.light_max), int(G.state.kills), game.dir.min_rem, game.dir.road_length(), game.dir.night_time]
		var st: Dictionary = game.dir.stats
		line += "  | %s [%s] spawned %d leaked %d flares %d snuffed %d relit %d struck %d" % [Nights.info(d).name, ",".join(Nights.mods(d)), int(st.get("spawned", 0)), int(st.get("leaked", 0)), int(st.get("flares", 0)), int(st.get("snuffed", 0)), int(st.get("relit", 0)), int(st.get("struck", 0))]
		if game.dir.phase == "lost":
			line += "  LOST"
			print(line)
			log_lines.append(line)
			result = "lost on day %d" % d
			break
		print(line)
		log_lines.append(line)
		if G.state.get("chapter_done", false):
			break
		await _wait(0.5)
		game = main.game
	print("RESULT: ", result)
	var f := FileAccess.open(shots_dir + "sim.txt", FileAccess.WRITE)
	f.store_string("\n".join(log_lines) + "\nRESULT: " + result + "\n")

# at night: fire a flare into the biggest bunch, and send the girl to any dark lantern
func _ai_night(game: Game) -> void:
	if game.dir.phase != "night" or game.busy:
		return
	for l in game.dir.dark:
		if not l in game.relight_queue:
			game._send_girl(l)
	if game.dir.flares <= 0 or Engine.get_physics_frames() % 20 != 0:
		return
	var best := Vector3.INF
	var bn := 0
	for e in game.dir.enemies:
		if not is_instance_valid(e) or e.dead or e.fly:
			continue
		var n := 0
		for o in game.dir.enemies:
			if is_instance_valid(o) and not o.dead and Tower.flat_dist(o.position, e.position) < 4.0:
				n += 1
		if n > bn:
			bn = n
			best = e.position
	if bn >= 6 or (bn >= 3 and int(G.state.light) < int(G.state.light_max) / 2):
		game.dir.fire_flare(best)
		game.hud.refresh_night()

func _ai_build(game: Game) -> void:
	var d := int(G.state.day)
	# daily activities
	if not G.state.boat_used:
		pass
	var scores: Array = []
	for p in game.world.pads:
		if not G.zone_open(int(p.zone)) or p.tower != null:
			continue
		var cover := 0.0
		for k in game.world.lanes:
			var l: Dictionary = game.world.lanes[k]
			if not G.zone_open(int(l.zone)):
				continue
			var wgt := 1.0 if l.rule == "always" else 0.5
			for q in l.pts:
				if Vector2(q.x - p.pos.x, q.z - p.pos.z).length() < 6.5:
					cover += wgt
		scores.append([cover, p])
	scores.sort_custom(func(a, b): return a[0] > b[0])
	var air := 0
	var bells := 0
	for tw in game.dir.towers.values():
		if tw.kind == "lamp" or tw.kind == "watch":
			air += 1
		if tw.kind == "bell":
			bells += 1
	for s in scores:
		var p: Dictionary = s[1]
		var kind := "harpoon"
		if d >= 14 and air < 3 and G.tower_unlocked("watch"):
			kind = "watch"
		elif d >= 11 and air < 2:
			kind = "lamp"
		elif G.tower_unlocked("bell") and bells < 2 and s[0] > 20:
			kind = "bell"
		var cost := int(G.TOWERS[kind].cost[0])
		if int(G.state.brass) >= cost:
			game.order_build(int(p.index), kind)
			if kind == "lamp" or kind == "watch":
				air += 1
			if kind == "bell":
				bells += 1
	for tw in game.dir.towers.values():
		var maxl: int = game.MAX_LEVEL()
		if tw.level < maxl:
			var c := int(G.TOWERS[tw.kind].cost[tw.level + 1])
			if int(G.state.brass) >= c + 40:
				game.order_upgrade(int(tw.pad.index))

# ---------- screenshots ----------
func _shots(mode: String) -> void:
	var day := 9
	var parts := mode.split("=")
	if parts.size() > 1:
		day = int(parts[1])
	main.show_title()
	await _wait(2.0)
	await _snap("t_title")
	G.start_new()
	G.state.day = day
	if day == 1:
		await _fresh_day1()
		return
	G.state.brass = 900
	G.state.glass = 6
	G.state.charts = 2
	for z in G.ZONE_REVEAL_DAY:
		if int(G.ZONE_REVEAL_DAY[z]) <= day and not G.zone_open(z):
			G.state.zones.append(z)
	G.state.station = true
	G.state.pets = ["seal", "hermit", "gull"]
	G.state.towers = [{"pad": 0, "kind": "harpoon", "level": 1}, {"pad": 3, "kind": "bell", "level": 0}, {"pad": 5, "kind": "harpoon", "level": 0}, {"pad": 9, "kind": "harpoon", "level": 0}, {"pad": 11, "kind": "bell", "level": 0}]
	for k in G.TOWERS:
		G.state.unlock_seen[k] = true
	for k in G.ENEMY_UNLOCK:
		G.state.unlock_seen["e_" + k] = true
	main.start_game()
	await _wait(2.5)
	while main.game == null or main.game.life == null:
		await _frames(2)
	var game: Game = main.game
	while game.hud.has_dialog() or game.busy:
		_press_dialogs(game)
		await _frames(2)
	await _wait(1.0)
	await _snap("t_day")
	game.select_pad(6)
	await _wait(0.6)
	await _snap("t_build")
	game.select_pad(0)
	await _wait(0.6)
	await _snap("t_tower")
	game.select_pad(-1)
	game.open_boat()
	await _wait(0.6)
	await _snap("t_boat")
	game.hud.close_dialogs()
	game.open_pets()
	await _wait(0.6)
	await _snap("t_pets")
	game.hud.close_dialogs()
	game.main_action()
	await _frames(10)
	while game.hud.has_dialog():
		_press_dialogs(game)
		await _frames(2)
	await _wait(1.2)
	await _snap("t_dusk")
	var guard := 0
	while game.dir.enemies.size() < 7 and guard < 3000:
		await _frames(1)
		guard += 1
	game.rig.follow = game.dir.enemies[0] if game.dir.enemies.size() > 0 else null
	game.rig.dist_target = 34.0
	guard = 0
	while guard < 120:
		await _frames(1)
		guard += 1
	await _snap("t_night1")
	guard = 0
	while guard < 200:
		await _frames(1)
		guard += 1
	await _snap("t_night2")
	game.rig.follow = null
	game.look_home()
	guard = 0
	while guard < 60:
		await _frames(1)
		guard += 1
	await _snap("t_night3")
	print("fps ", Engine.get_frames_per_second())

func _boss_shot() -> void:
	G.start_new()
	G.state.day = 20
	G.state.brass = 400
	G.state.zones = [0, 1, 4, 2, 3]
	G.state.lighthouse = 2
	G.state.towers = [{"pad": 0, "kind": "harpoon", "level": 2}, {"pad": 1, "kind": "harpoon", "level": 1}, {"pad": 3, "kind": "lamp", "level": 1}, {"pad": 4, "kind": "bell", "level": 1}, {"pad": 5, "kind": "watch", "level": 1}, {"pad": 9, "kind": "harpoon", "level": 2}]
	for k in G.TOWERS:
		G.state.unlock_seen[k] = true
	for k in G.ENEMY_UNLOCK:
		G.state.unlock_seen["e_" + k] = true
	main.start_game()
	await _wait(2.5)
	while main.game == null or main.game.life == null:
		await _frames(2)
	var game: Game = main.game
	while game.hud.has_dialog() or game.busy:
		_press_dialogs(game)
		await _frames(2)
	await game.begin_night()
	game.dir.spawn_list.clear()
	game.dir.wave = 2
	var b := game.dir.spawn("boss", "road", 14.0)
	for i in 5:
		game.dir.spawn("crab", "road", 16.0 + i * 1.5)
	game.dir.spawn("moth")
	game.dir.spawn("bellcrab", "road", 20.0)
	game.rig.focus(b.position + Vector3(0, 0, -4), 36.0)
	await _frames(90)
	await _snap("boss_night")

func _fresh_day1() -> void:
	main.start_game()
	await _wait(2.5)
	while main.game == null or main.game.life == null:
		await _frames(2)
	var game: Game = main.game
	await _snap("d1_welcome")
	while game.hud.has_dialog() or game.busy:
		_press_dialogs(game)
		await _frames(2)
	await _wait(0.8)
	await _snap("d1_day")
	game.select_pad(1)
	await _wait(0.6)
	await _snap("d1_pick")
	game.order_build(1, "harpoon")
	game.select_pad(3)
	await _wait(0.4)
	game.order_build(3, "harpoon")
	var g := 0
	while (game.keeper_busy or not game.pending.is_empty()) and g < 4000:
		await _frames(1)
		g += 1
	await _snap("d1_built")
	game.main_action()
	await _frames(10)
	while game.hud.has_dialog():
		_press_dialogs(game)
		await _frames(2)
	g = 0
	while game.dir.enemies.size() < 6 and g < 3000:
		await _frames(1)
		g += 1
	await _frames(120)
	await _snap("d1_night")

# ---------- day systems ----------
func _auto_minigames(game) -> void:
	var list: Array = []
	_collect_type(game.hud.dialog_layer, list)
	for mg in list:
		if mg.running and mg.pause_t <= 0.0 and absf(mg.pos - mg.center) < mg.band * 0.3:
			mg._stop()

func _collect_type(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Minigame:
			out.append(c)
		_collect_type(c, out)

func _settle(game, shots: bool, name := "") -> void:
	var g := 0
	while (game.busy or game.hud.has_dialog()) and g < 6000:
		_auto_minigames(game)
		if shots and name != "" and g == 30:
			await _snap(name)
		if g > 40 or not shots:
			_press_dialogs(game)
		await _frames(1)
		g += 1

func _flows(shots: bool) -> void:
	G.delete_all_saves()
	G.start_new()
	G.state.day = 3
	G.state.zones = [0, 1, 4]
	G.state.brass = 600
	G.state.glass = 5
	G.state.charts = 3
	main.start_game()
	await _wait(2.0)
	while main.game == null or main.game.life == null:
		await _frames(2)
	var game: Game = main.game
	await _settle(game, shots, "f_unlock")
	print("day ", G.state.day, " zones ", G.state.zones)
	game.open_buildings()
	await _frames(5)
	if shots:
		await _snap("f_buildings")
	var btns: Array = []
	_collect(game.hud.dialog_layer, btns)
	for b in btns:
		if b.text == "Build" and not b.disabled:
			b.pressed.emit()
			break
	await _frames(5)
	game.hud.close_dialogs()
	print("station ", G.state.station)
	game.open_boat()
	await _frames(5)
	btns.clear()
	_collect(game.hud.dialog_layer, btns)
	for b in btns:
		if b.text == "Explore (1 chart)":
			b.pressed.emit()
			break
	var ex = await _wait_expedition(game)
	if ex:
		await _explore_bot(game, ex, shots, "f_ex", 40.0)
	var g := 0
	var snapped := false
	while (game.busy or game.hud.has_dialog()) and g < 8000:
		btns.clear()
		_collect(game.hud.dialog_layer, btns)
		var acted := false
		for b in btns:
			if b.text.begins_with("Befriend") and not b.disabled:
				if shots and not snapped:
					snapped = true
					await _snap("f_zone")
				b.pressed.emit()
				acted = true
				break
		if not acted:
			_auto_minigames(game)
			if shots and g == 60 and not snapped:
				await _snap("f_sail")
			var mgs: Array = []
			_collect_type(game.hud.dialog_layer, mgs)
			if mgs.size() > 0 and shots and not has_meta("mgshot"):
				set_meta("mgshot", true)
				await _wait(0.3)
				await _snap("f_minigame")
			_press_dialogs(game)
		await _frames(1)
		g += 1
	_must("a trip brings something home", int(G.state.brass) > 480)
	print("after trip: zones ", G.state.zones, " pets ", G.state.pets, " brass ", G.state.brass, " glass ", G.state.glass, " charts ", G.state.charts)
	for i in 3:
		game.open_fishing()
		await _settle(game, false)
	_must("three casts, and then no more", int(G.state.casts) == 0)
	print("after fishing: brass ", G.state.brass, " glass ", G.state.glass, " casts ", G.state.casts)
	game.open_pets()
	await _frames(5)
	if shots:
		await _snap("f_pets")
	game.hud.close_dialogs()
	game.rig.focus(game.STATION, 26.0)
	await _wait(1.5)
	if shots:
		await _snap("f_station")
	G.save_point("dawn")
	var f := G.latest_save()
	print("saved ", f, " list ", G.list_saves().size())
	G.state.brass = 1
	print("load ok ", G.load_save(f), " brass back ", G.state.brass)
	game.open_menu()
	await _frames(5)
	if shots:
		await _snap("f_menu")
	game.hud.close_dialogs()
	get_tree().paused = false
	# lose flow
	G.state.light = 1
	G.state.towers = []
	for i in game.dir.towers.keys():
		game.dir.remove_tower(game.world.pads[i])
	Engine.time_scale = 8.0
	game.main_action()
	await _frames(10)
	_press_dialogs(game)
	g = 0
	while game.dir.phase != "lost" and g < 20000:
		await _frames(1)
		if game.dir.phase == "day" and game.hud.has_dialog():
			_press_dialogs(game)
		elif game.dir.phase == "day" and not game.busy and g % 200 == 199:
			game.main_action()
		g += 1
	Engine.time_scale = 1.0
	await _wait(1.0)
	if shots:
		await _snap("f_lost")
	print("lost flow phase ", game.dir.phase, " dialog ", game.hud.has_dialog())
	_must("a lost night says so", game.dir.phase == "lost" and game.hud.has_dialog())
	var day_was := int(G.state.day)
	btns.clear()
	_collect(game.hud.dialog_layer, btns)
	for b in btns:
		if b.text == "Try again from this morning":
			b.pressed.emit()
	await _wait(8.0)
	_must("and the morning can be had again", is_instance_valid(main.game) and not is_same(main.game, game) and main.game.dir.phase == "day" and int(G.state.day) == day_was)
	# from the beginning, too
	var second: Game = main.game
	await _settle(second, false)
	second._confirm_restart()
	await _frames(5)
	btns.clear()
	_collect(second.hud.dialog_layer, btns)
	for b in btns:
		if b.text == "Restart":
			b.pressed.emit()
	await _wait(5.0)
	_must("a full restart starts on day 1", is_instance_valid(main.game) and main.game != second and int(G.state.day) == 1)
	print("FLOWS ", "ALL GOOD" if missed == 0 else "FAILURES %d" % missed)

var missed := 0
func _must(what: String, yes: bool) -> void:
	print("   ", "ok   " if yes else "FAIL ", what)
	missed += int(not yes)

# ---------- expeditions ----------
func _wait_expedition(game):
	var g := 0
	while g < 3000:
		_press_dialogs(game)
		for c in game.get_children():
			if c is Expedition and c.live:
				return c
		await _frames(1)
		g += 1
	print("EXPEDITION DID NOT START")
	return null

# walks the girl to everything in the level, in order of distance, doing whatever each thing needs
func _explore_bot(game, ex, shots: bool, prefix: String, budget_s: float) -> Dictionary:
	var t0 := Time.get_ticks_msec()
	var done := 0
	var skipped := 0
	var tried := {}
	var shot_n := 0
	var waited := false
	var doors := 0
	var solving := {}
	if ex.beams != null:
		await _solve_beams(game, ex)
	while ex.live and not ex.ended and (Time.get_ticks_msec() - t0) * 0.001 < budget_s:
		while game.hud.has_dialog() or ex.busy:
			_auto_minigames(game)
			_press_dialogs(game)
			await _frames(1)
		var best = null
		var bd := INF
		for it in ex.items:
			if tried.get((it.node as Node3D).get_instance_id(), 0) >= 2:
				continue
			if it.t == "lantern" and (it.get("lit", false) or it.get("receiver", false)) or it.t in ["turn", "part"]:
				continue
			if it.t == "sunk" and not ex.seal_job.is_empty():
				continue
			# what is behind a door waits until she has gone through it
			if it.t == "door" or bool(it.get("room", false)) != ex.in_room:
				continue
			var d: float = (it.node as Node3D).position.distance_to(ex.girl.position)
			if d < bd:
				bd = d
				best = it
		if best == null and ex.in_room and ex.puzzle != null and not ex.puzzle.solved and not solving.has("tried"):
			solving["tried"] = true
			await _solve_puzzle(game, ex)
			tried.clear()
			continue
		if best == null and doors < 2:
			# everything on this side is done: through the door, and out again when that side is done too
			var through: Array = ex.items.filter(func(q): return q.t == "door" and bool(q.get("room", false)) == ex.in_room)
			if not through.is_empty():
				doors += 1
				var was: bool = ex.in_room
				ex.go_to((through[0].node as Node3D).position, through[0])
				var gd := 0
				while ex.in_room == was and gd < 1800 and ex.live and not ex.ended:
					if game.hud.has_dialog():
						_press_dialogs(game)
					elif ex.path.is_empty() and ex.action.is_empty() and not ex.busy and gd % 60 == 59:
						ex.interact(through[0])
					await _frames(1)
					gd += 1
				while ex.busy:
					await _frames(1)
				print("bot: through the door, " + ("inside" if ex.in_room else "outside") if ex.in_room != was else "PROBLEM: could not get through the door")
				continue
		if best == null:
			# what is left may be across the tide: skip ahead to the afternoon once and try again
			if not waited and ex.tday < 0.6:
				waited = true
				ex.tday = 0.68
				await _frames(40)
				tried.clear()
				print("bot: waiting for the tide to turn")
				continue
			break
		var bid: int = (best.node as Node3D).get_instance_id()
		tried[bid] = tried.get(bid, 0) + 1
		var n_before: int = ex.items.size()
		ex.go_to((best.node as Node3D).position, best)
		var g := 0
		while g < 900 and ex.live and not ex.ended:
			if game.hud.has_dialog():
				if shots and shot_n < 6 and g > 5:
					shot_n += 1
					await _snap("%s_dialog%d" % [prefix, shot_n])
				while game.hud.has_dialog():
					_auto_minigames(game)
					_press_dialogs(game)
					await _frames(1)
			if ex.path.is_empty() and ex.action.is_empty() and ex.seal_job.is_empty() and not ex.busy and g > 10:
				break
			await _frames(1)
			g += 1
		if ex.items.size() < n_before or (best.t == "lantern" and best.get("lit", false)) or not ex.items.has(best):
			done += 1
			# something changed: locked things may open now
			for k in tried.keys():
				if tried[k] < 2:
					continue
				tried[k] = 1
		else:
			# not taken yet: maybe it needs something first, or is on the far side of the tide
			if Vector2(best.node.position.x - ex.girl.position.x, best.node.position.z - ex.girl.position.z).length() < Expedition.reach(best):
				ex.interact(best)
				await _frames(3)
				while game.hud.has_dialog() or not ex.action.is_empty() or ex.busy:
					_auto_minigames(game)
					_press_dialogs(game)
					await _frames(1)
			if ex.items.has(best) and not (best.t == "lantern" and best.get("lit", false)):
				skipped += 1
				if OS.get_cmdline_user_args().has("--bot-verbose"):
					print("  skip ", best.get("id", best.t), " at ", best.node.position, " girl ", ex.girl.position, " tide ", snappedf(ex.tide, 0.01), " msg ", ex.ui.msg.text)
	var res := {"done": done, "skipped": skipped, "left": ex.items.size(), "bag": ex.bag.duplicate(), "tday": snappedf(ex.tday, 0.01)}
	print("bot: ", ex.id, " ", res)
	if ex.live and not ex.ended:
		ex.end_trip()
	return res

# everything the puzzle of the place wants, one thing after another, with the same clicks a player has
func _solve_puzzle(game, ex) -> void:
	var g := 0
	while not ex.puzzle.solved and g < 70 and ex.live and not ex.ended:
		g += 1
		while game.hud.has_dialog() or ex.busy or ex.puzzle.playing:
			_press_dialogs(game)
			await _frames(1)
		var it = ex.puzzle.next()
		if it == null:
			break
		if it.has("stand"):
			ex.go_to(it.stand)
			var w := 0
			while not ex.puzzle.solved and w < 900:
				await _frames(1)
				w += 1
			continue
		# out for something that lies outside, and in again with it in her arms
		if bool(it.get("room", false)) != ex.in_room and not it.get("held", false):
			var doors: Array = ex.items.filter(func(q): return q.t == "door" and bool(q.get("room", false)) == ex.in_room)
			await _go_and_use(game, ex, doors[0])
			continue
		await _go_and_use(game, ex, it)
	print("bot: puzzle ", ex.puzzle.id, " ", "solved in %d" % g if ex.puzzle.solved else "PROBLEM: not solved, stuck at %s" % str(ex.puzzle.next()))
	if ex.carrying != null:
		ex.puzzle.put_down()
	if not ex.in_room:
		var back: Array = ex.items.filter(func(q): return q.t == "door" and q.get("into", false))
		await _go_and_use(game, ex, back[0])
	await get_tree().create_timer(1.4).timeout

func _go_and_use(game, ex, it) -> void:
	var was: bool = ex.in_room
	var spot: Vector3 = (it.node as Node3D).position
	if Vector2(spot.x - ex.girl.position.x, spot.z - ex.girl.position.z).length() < Expedition.reach(it):
		ex.interact(it)
	else:
		ex.go_to(spot, it)
	var w := 0
	while w < 1500 and (not ex.path.is_empty() or not ex.action.is_empty() or ex.busy or w < 4 or it.t == "door" and ex.in_room == was):
		if game.hud.has_dialog():
			_press_dialogs(game)
		await _frames(1)
		w += 1
	await _frames(12)

# which way each crystal has to point for a beam to get from here to one that is still dark
func _beam_way(b: Beams, p: Vector2, y: float, d: Vector2, last, used: Array) -> Variant:
	var hit := b._run(p, y, d, last)
	if hit.it == null:
		return null
	if hit.it.t != "turn":
		return {}
	if hit.it.id in used:
		return null
	for k in 8:
		var r: Variant = _beam_way(b, hit.it.p, hit.at.y, Beams.way(k), hit.it, used + [hit.it.id])
		if r != null:
			r[hit.it.id] = k
			return r
	return null

func _solve_beams(game, ex) -> void:
	for s in ex.beams.from:
		var want: Variant = _beam_way(ex.beams, s.p, s.y, Beams.way(s.dir), null, [])
		print("bot: crystals ", want)
		if want == null:
			print("PROBLEM: no way to turn the crystals so that the light arrives")
			continue
		for id in want:
			var it = ex.items.filter(func(q): return q.get("id", "") == id)[0]
			ex.go_to((it.node as Node3D).position)
			var g := 0
			while not ex.path.is_empty() and g < 1500:
				await _frames(1)
				g += 1
			g = 0
			while int(it.dir) != int(want[id]) and g < 9:
				if game.hud.has_dialog():
					_press_dialogs(game)
				ex.interact(it)
				await get_tree().create_timer(0.5).timeout
				g += 1
			if int(it.dir) != int(want[id]):
				print("PROBLEM: could not turn ", id, " girl at ", ex.girl.position)
		await get_tree().create_timer(0.6).timeout
		_press_dialogs(game)
	var dark: Array = ex.items.filter(func(q): return q.get("receiver", false) and not q.get("lit", false)).map(func(q): return q.id)
	print("bot: crystals still dark ", dark)

func _explore_test(mode: String) -> void:
	var lid := "reef"
	var parts := mode.split("=")
	if parts.size() > 1:
		lid = parts[1]
	var shots := lid.ends_with("+shots")
	lid = lid.trim_suffix("+shots")
	G.delete_all_saves()
	G.start_new()
	var info: Dictionary = Levels.DEFS[lid]
	G.state.day = maxi(int(info.from_day), 3) + 1
	G.state.brass = 500
	G.state.charts = 2
	G.state.station = true
	for z in G.ZONE_REVEAL_DAY:
		if int(G.ZONE_REVEAL_DAY[z]) <= int(G.state.day) and not G.zone_open(z):
			G.state.zones.append(z)
	for k in G.TOWERS:
		G.state.unlock_seen[k] = true
	for k in G.ENEMY_UNLOCK:
		G.state.unlock_seen["e_" + k] = true
	main.start_game()
	await _wait(2.0)
	while main.game == null or main.game.life == null:
		await _frames(2)
	var game: Game = main.game
	await _settle(game, false)
	var before := [int(G.state.brass), int(G.state.glass), int(G.state.charts)]
	game.open_boat()
	await _frames(5)
	if shots:
		await _snap("x_chart")
	game.hud.close_dialogs()
	game._boat_trip(lid, true)
	var ex = await _wait_expedition(game)
	if ex == null:
		return
	await _frames(30)
	while game.hud.has_dialog():
		if shots:
			await _snap("x_%s_arrive" % lid)
		_press_dialogs(game)
		await _frames(2)
	await _wait(0.6)
	if shots:
		await _snap("x_%s_land" % lid)
		ex.cam.dist_target = 58.0
		ex.cam.focus(Vector3(0, 0, 0))
		ex.cam.follow = null
		ex.cam.snap()
		await _frames(4)
		await _snap("x_%s_overview" % lid)
		ex.cam.follow = ex.girl
		ex.cam.dist_target = 27.0
		ex.cam.snap()
	Engine.time_scale = 3.0
	await _explore_bot(game, ex, shots, "x_" + lid, 240.0)
	Engine.time_scale = 1.0
	if shots:
		await _snap("x_%s_end" % lid)
	var g := 0
	while (game.busy or game.hud.has_dialog()) and g < 6000:
		if shots and g == 40 and game.hud.has_dialog():
			await _snap("x_%s_summary" % lid)
		_auto_minigames(game)
		_press_dialogs(game)
		await _frames(1)
		g += 1
	print("explore %s: brass %d->%d glass %d->%d charts %d->%d relics %s pets %s journal %d done %s" % [lid, before[0], G.state.brass, before[1], G.state.glass, before[2], G.state.charts, G.state.relics, G.state.pets, G.state.journal.size(), G.state.levels.get(lid, {}).get("done", [])])
	var notes := Journal.notes_on(lid)
	print("found on %s: %d of %d, notes %d of %d" % [lid, Journal.found_on(lid), Journal.finds(lid).size(), notes.filter(func(n): return Journal.has_note(n)).size(), notes.size()])
	print("world back in tree ", game.world.is_inside_tree(), " busy ", game.busy)

# night 20 again from the newest saved morning, with the boss at a chosen health
func _last_night(hp: float) -> void:
	G.load_save(G.latest_save())
	G.state.day = 20
	main.start_game()
	await _wait(1.0)
	while main.game == null or main.game.life == null:
		await _frames(2)
	var game: Game = main.game
	while game.busy or game.hud.has_dialog():
		_press_dialogs(game)
		await _frames(2)
	G.state.light = 1000
	Engine.time_scale = 8.0
	game.dir.leaked.connect(func(d): print("  reached the door: -", d))
	game.begin_night()
	var best := 999.0
	var left := 0.0
	var g := 0
	while game.dir.phase != "won" and game.dir.phase != "lost" and g < 60000:
		await _frames(1)
		g += 1
		for e in game.dir.enemies:
			if is_instance_valid(e) and e.kind == "boss":
				if not e.has_meta("tuned"):
					e.set_meta("tuned", true)
					print("  boss in play has ", e.maxhp)
					e.maxhp = hp
					e.hp = hp
				best = e.remaining()
				left = e.hp
	Engine.time_scale = 1.0
	print("BOSS hp ", hp, ": ", game.dir.phase, ", last seen ", snappedf(best, 0.1), " m from the door with ", int(left), " health")
