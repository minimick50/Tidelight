extends Node
# Plays the opening like a person: real mouse events at the place each button is drawn, from the title on.
#   godot --headless --path . -- "--test-clicks"
var main

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _buttons(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Button and c.is_visible_in_tree():
			out.append(c)
		_buttons(c, out)

var last: Array = []            # the last few clicks, and what was under them
func click(at: Vector2) -> void:
	var m := InputEventMouseMotion.new()
	m.position = at
	m.global_position = at
	get_viewport().push_input(m, true)
	await get_tree().process_frame
	var under := get_viewport().gui_get_hovered_control()
	last.append("%s %s" % [at.round(), (under.text if under is Button else under.name) if under else "the island"])
	if last.size() > 5:
		last.pop_front()
	for down in [true, false]:
		var b := InputEventMouseButton.new()
		b.button_index = MOUSE_BUTTON_LEFT
		b.pressed = down
		b.position = at
		b.global_position = at
		get_viewport().push_input(b, true)
		await get_tree().process_frame

func press(txt: String) -> bool:
	var l: Array = []
	_buttons(main, l)
	for b in l:
		if b.text == txt:
			var hit := [false]
			var cb := func(): hit[0] = true
			b.pressed.connect(cb, CONNECT_ONE_SHOT)
			var sc := _scroller(b)
			if sc:
				sc.ensure_control_visible(b)
				await get_tree().process_frame
				await get_tree().process_frame
			var r: Rect2 = b.get_global_transform() * Rect2(Vector2.ZERO, b.size)
			if not get_viewport().get_visible_rect().encloses(r):
				print("PROBLEM: '", txt, "' is off the screen at ", r)
				return false
			await click(r.get_center())
			var h := get_viewport().gui_get_hovered_control()
			print("click '", txt, "' at ", r.get_center().round(), " disabled ", b.disabled if is_instance_valid(b) else "-", " worked ", hit[0], "  under the mouse: ", h)
			return true
	print("NO BUTTON '", txt, "'; there are: ", l.map(func(b): return b.text))
	return false

func say(t: String) -> void:
	var g = main.game
	if g:
		print(t, ": busy ", g.busy, " phase ", g.dir.phase, " day ", G.state.day, " pending ", g.pending, " towers ", g.dir.towers.size(), " paused ", get_tree().paused, " dialog ", g.hud.has_dialog())
	else:
		print(t, ": no game yet")

func run(m) -> void:
	main = m
	get_window().size = Vector2i(1600, 900)
	main.show_title()
	await _wait(2.0)
	print("window ", get_viewport().get_visible_rect().size)
	await press("New Game")
	await _wait(1.0)
	if G.latest_save() != "":
		await press("Start")
	await _wait(2.0)
	for i in 60:
		for c in main.ui_layer.get_children():
			if c is Cutscene and not c.finished:
				c._end()
		if main.game and main.game.hud and main.game.hud.has_dialog():
			break
		await _wait(0.5)
	say("after intro")
	var l: Array = []
	_buttons(main.game.hud.dialog_layer, l)
	print("first card: ", l.map(func(b): return b.text))
	if not l.is_empty():
		await press(l[-1].text)
	await _wait(1.0)
	say("card closed")
	for k in 2:
		var pad: Dictionary = main.game.world.pads[[0, 3][k]]
		await click(main.game.rig.unproject_position(pad.pos))
		await _wait(0.4)
		l = []
		_buttons(main.game.hud.ctx_box, l)
		print("pad menu: ", l.map(func(b): return [b.text, b.disabled]))
		for b in l:
			if not b.disabled:
				await click(b.get_global_transform() * (b.size * 0.5))
				break
		await _wait(0.3)
		say("after ordering")
	await press("Light the Lamps")
	say("lamps, straight away")
	for i in 30:
		if main.game.pending.is_empty():
			break
		await _wait(0.5)
	say("keeper done")
	await press("Light the Lamps")
	await _wait(1.0)
	say("lamps")
	l = []
	_buttons(main.game.hud.dialog_layer, l)
	print("evening page: ", l.map(func(b): return b.text))
	await press("Light the lamps")
	await _wait(6.0)
	say("night")
	print("creatures ", main.game.dir.enemies.size())
	await _pages()

# every page of the game: buttons on the screen, no text squeezed into a column of letters
func check(name: String) -> void:
	await _wait(0.45)
	var g = main.game
	var n := 0
	for root in [g.hud.dialog_layer, main.ui_layer]:
		n += _look(root, name)
	n += _writing(name)
	var smallest := 1.0
	for h in g.hud.dialog_layer.get_children() + main.ui_layer.get_children():
		if h.get_child_count() > 1 and h.get_child(1) is Control:
			smallest = minf(smallest, h.get_child(1).scale.x)
	print("page ", name, ": ", "ok" if n == 0 else "PROBLEMS %d" % n, "  shown at ", snappedf(smallest, 0.01), "" if g.hud.has_dialog() or main.ui_layer.get_child_count() > 0 else "  (NOT OPEN)")
	for h in main.ui_layer.get_children():
		h.queue_free()
	get_tree().paused = false
	g.hud.close_dialogs()
	await _wait(0.1)

# nothing written runs into anything else that is written, or out of the panel it is in
func _writing(name: String) -> int:
	var bad := 0
	for root in [main.game.hud.dialog_layer, main.ui_layer]:
		var all: Array = []
		for l: Label in root.find_children("*", "Label", true, false):
			if not l.is_visible_in_tree() or l.text.strip_edges() == "" or l.modulate.a < 0.1 or l.is_queued_for_deletion():
				continue
			var at := l.get_global_transform()
			var f := l.get_theme_font("font")
			var fs := l.get_theme_font_size("font_size")
			# where the writing itself is, and not the box it stands in
			var need := f.get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, l.size.x if l.autowrap_mode != TextServer.AUTOWRAP_OFF else -1.0, fs)
			var r := Rect2(Vector2(0, 0), Vector2(minf(need.x, l.size.x) if l.autowrap_mode != TextServer.AUTOWRAP_OFF else need.x, minf(need.y, l.size.y)))
			match l.horizontal_alignment:
				HORIZONTAL_ALIGNMENT_CENTER: r.position.x = (l.size.x - r.size.x) * 0.5
				HORIZONTAL_ALIGNMENT_RIGHT: r.position.x = l.size.x - r.size.x
			match l.vertical_alignment:
				VERTICAL_ALIGNMENT_CENTER: r.position.y = (l.size.y - r.size.y) * 0.5
				VERTICAL_ALIGNMENT_BOTTOM: r.position.y = l.size.y - r.size.y
			if need.y > l.size.y + 3.0 and l.clip_text or l.get_line_count() > l.get_visible_line_count():
				bad += 1
				print("  ", name, ": cut off: '", l.text.left(50), "'")
			var box := at * r
			var sc := _scroller(l)
			if sc:
				box = box.intersection(sc.get_global_rect())
				if box.size.y < 4.0:
					continue
			var p := l.get_parent()
			while p and not p is PanelContainer:
				p = p.get_parent()
			if p and not (p as Control).get_global_rect().grow(5.0).encloses(box):
				bad += 1
				print("  ", name, ": out of its panel: '", l.text.left(50), "' ", box, " in ", (p as Control).get_global_rect())
			all.append([box, l])
		for i in all.size():
			for j in range(i + 1, all.size()):
				var both: Rect2 = (all[i][0] as Rect2).intersection(all[j][0])
				if both.size.x > 5.0 and both.size.y > 6.0 and bad < 12:
					bad += 1
					print("  ", name, ": '", all[i][1].text.left(40), "' runs into '", all[j][1].text.left(40), "' by ", both.size)
	return bad

func _scroller(c: Node) -> ScrollContainer:
	var up := c.get_parent()
	while up and not up is ScrollContainer:
		up = up.get_parent()
	return up

func _look(n: Node, name: String) -> int:
	var bad := 0
	for c in n.get_children():
		if c is Control and c.is_visible_in_tree():
			var r: Rect2 = c.get_global_transform() * Rect2(Vector2.ZERO, c.size)
			var sc := _scroller(c)
			if sc:
				# further down a page that scrolls: the page itself has to be on the screen, and the button inside its sides
				var pr: Rect2 = sc.get_global_transform() * Rect2(Vector2.ZERO, sc.size)
				r = Rect2(r.position.x, pr.position.y, r.size.x, pr.size.y)
			if c is Button and not get_viewport().get_visible_rect().encloses(r):
				bad += 1
				print("PROBLEM ", name, ": button '", c.text, "' off the screen ", r)
			if c is Label and c.text.length() > 3 and c.get_line_count() > 1 and c.size.x < 60.0:
				bad += 1
				print("PROBLEM ", name, ": squeezed text '", c.text.left(40), "' ", c.size)
		bad += _look(c, name)
	return bad

func _pages() -> void:
	var g = main.game
	g.dir.phase = "day"
	g.dir.clear_enemies()
	for d in range(1, 21):
		G.state.day = d
		g._briefing()
		await check("evening %d" % d)
	G.state.day = 12
	G.state.station = true
	G.state.pets = ["seal"]
	g.busy = false
	for f in ["open_boat", "open_pets", "open_buildings", "open_fishing", "open_menu", "_confirm_restart", "_on_night_lost"]:
		g.busy = false
		G.state.boat_used = false
		g.call(f)
		await _wait(0.8)
		await check(f)
	g.open_saves(false)
	await check("saves")
	main.open_settings()
	await check("settings")
	main.open_howto()
	await check("how to play")
	main.open_keys()
	await check("keys")
	g.busy = false
	Advice.open(g)
	await check("advice")
	main._title_saves()
	await check("title saves")
	for k in G.TOWERS:
		g._unlock_card([k], true)
		await check("card " + k)
	for k in G.ENEMY_UNLOCK:
		g._unlock_card([k], false)
		await check("card " + k)
	for pet in G.PETS:
		if g.has_method("_catch"):
			g._catch(pet)
			await check("befriend " + pet)
	for d in [3, 9, 14, 18]:
		G.state.day = d
		g.dir.phase = "won"
		G.state.light = 12
		g._on_night_won()
		await _wait(6.0)
		await check("morning after %d" % d)

# the pages of chapter 2:  --test-clicks=2
func run2(m) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(33, true)
	G.state.glass = 40
	await sh._begin()
	var g = main.game
	g.dir.phase = "day"
	for d in range(21, 41):
		G.state.day = d
		g._briefing()
		await check("evening %d" % d)
	G.state.day = 33
	G.state.towers[0].level = 2
	for hut in [false, true]:
		G.state.hut = hut
		g._refresh_buildings()
		for f in ["open_boat", "open_pets", "open_buildings", "open_fishing", "open_menu", "_navigator_talks"]:
			g.busy = false
			G.state.boat_used = false
			g.call(f)
			await _wait(0.6)
			await check(f + (" with the hut" if hut else ""))
	# the Navigator, with the mouse, near and from the usual view
	for d in [30.0, 0.0]:
		g.busy = false
		if d > 0.0:
			g.rig.focus(g.navigator.position, d)
		else:
			g.look_home()
		g.rig.snap()
		await _wait(0.3)
		await click(g.rig.unproject_position(g.navigator.global_position + Vector3(0, 0.8, 0)))
		await _wait(0.4)
		print("page click the Navigator: ", "ok" if g.hud.has_dialog() else "PROBLEMS nothing opened")
		g.hud.close_dialogs()
		await _wait(0.2)
	# the panel at a pad: something to build, something to upgrade, and the two masterworks
	var seen := {}
	for p in g.world.pads:
		if not G.zone_open(int(p.zone)):
			continue
		if int(p.index) == 21:
			g.dir.remove_tower(p)
			g._sync_towers()
		elif p.tower and p.tower.level < 2 and int(p.index) % 2 == 0:
			p.tower.set_level(2)
		g.select_pad(int(p.index))
		await _wait(0.25)
		var r: Rect2 = g.hud.ctx.get_global_rect()
		var l: Array = []
		_buttons(g.hud.ctx_box, l)
		var on: bool = get_viewport().get_visible_rect().encloses(r)
		var words := ", ".join(l.map(func(b): return b.text))
		if not on or not seen.has(words):
			seen[words] = true
			print("page pad %d: " % int(p.index), "ok" if on else "PROBLEMS off the screen %s" % r, "  [", words, "]")
	# choosing a masterwork with the mouse
	for p in g.world.pads:
		if p.tower and p.tower.level == 2 and p.tower.master == "" and int(G.TOWERS[p.tower.kind].cost.size()) == 3:
			G.state.brass = 500
			G.state.glass = 6
			g.rig.focus(p.pos, 40.0)
			g.rig.snap()
			g.select_pad(-1)
			await _wait(0.2)
			await click(g.rig.unproject_position(p.pos + Vector3(0, 0.2, 0)))
			await _wait(0.3)
			await press("Choose")
			await _wait(0.3)
			print("page masterwork: ", "ok" if p.tower.master != "" and int(G.state.brass) == 50 and int(G.state.glass) == 0 else "PROBLEMS nothing happened", "  ", p.tower.kind, " ", p.tower.master)
			break
	g.select_pad(-1)
	for d in [30, 37, 39]:
		G.state.day = d
		g.dir.phase = "won"
		G.state.light = 12
		g.dir.stats = {"spawned": 90, "kills": 70, "leaked": 6, "light_lost": 9, "flares": 2, "snuffed": 3, "relit": 2, "fires": 24, "doused": 9, "landed": 5, "shelled": 6, "away": 1, "netted": 44, "shut_out": 3, "proofed": 2, "struck": 6,
			"dmg": {"harpoon": 20000.0, "mortar": 15000.0, "net": 900.0, "bell": 2000.0, "lamp": 3000.0, "watch": 4000.0, "burst": 2500.0, "flare": 2000.0}, "named": {"name": "The Reaper of the Bar", "glass": 4}}
		g._on_night_won()
		await _wait(6.0)
		await check("morning after %d" % d)
	print("PAGES 2 DONE")

# the pages of chapter 3:  --test-clicks=3
func run3(m) -> void:
	main = m
	get_window().size = Vector2i(1600, 900)
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(52, true)
	G.state.glass = 60
	G.state.brass = 4000
	G.state.relics = Levels.RELICS.keys()
	await sh._begin()
	var g = main.game
	g.dir.phase = "day"
	for d in range(41, 61):
		G.state.day = d
		g._briefing()
		await check("evening %d" % d)
	G.state.day = 58
	for f in ["open_boat", "open_pets", "open_buildings", "_navigator_talks", "_rook_talks", "open_bench", "open_stones"]:
		g.busy = false
		G.state.boat_used = false
		g.call(f)
		await _wait(0.6)
		await check(f)
	for k in G.INVENT.size():
		G.state.built.append(G.INVENT[k].two[k % 2].id)
	G.state.woken = Levels.RELICS.keys()
	for f in ["open_bench", "open_stones"]:
		g.call(f)
		await _wait(0.6)
		await check(f + " with everything done")
	G.state.built = []
	G.state.woken = []
	# Rook, her bench and the stones, with the mouse, near and from the usual view
	for near in [true, false]:
		for q in [["Rook", g.engineer.global_position + Vector3(0, 0.8, 0)], ["the bench", g.bench.global_position + Vector3(-0.6, 0.9, 0)], ["the stones", g.world.stones.global_position + Vector3(0, 0.3, 0.4)]]:
			g.busy = false
			if near:
				g.rig.focus(q[1], 30.0)
			else:
				g.look_home()
			g.rig.snap()
			await _wait(0.3)
			await click(g.rig.unproject_position(q[1]))
			await _wait(0.4)
			print("page click %s: " % q[0], "ok" if g.hud.has_dialog() else "PROBLEMS nothing opened at %s of %s, over %s, camera %s" % [g.rig.unproject_position(q[1]), get_viewport().get_visible_rect().size, get_viewport().gui_get_hovered_control(), g.rig.dist])
			g.hud.close_dialogs()
			await _wait(0.2)
	# building an invention and waking a relic with the mouse
	for q in [["open_bench", "Build this one", "built"], ["open_stones", "Wake", "woken"]]:
		g.call(q[0])
		await _wait(0.5)
		await press(q[1])
		await _wait(0.5)
		print("page %s: " % q[1], "ok" if G.state[q[2]].size() == 1 else "PROBLEMS nothing happened")
		g.hud.close_dialogs()
		await _wait(0.2)
	# tuning a masterwork with the mouse, three times, and what it does
	for p in g.world.pads:
		if p.tower and p.tower.master != "":
			var was: float = p.tower.dmg_now()
			G.state.brass = 2100
			g.rig.focus(p.pos, 40.0)
			g.rig.snap()
			g.select_pad(-1)
			await _wait(0.2)
			await click(g.rig.unproject_position(p.pos + Vector3(0, 0.2, 0)))
			await _wait(0.3)
			for i in 3:
				await press("Tune")
				await _wait(0.3)
			var saved: Array = G.state.towers.filter(func(t): return int(t.pad) == int(p.index))
			print("page tune: ", "ok" if p.tower.tune == 3 and int(G.state.brass) == 0 and absf(p.tower.dmg_now() / was - 1.24) < 0.001 and int(saved[0].tune) == 3 else "PROBLEMS tuned %d, brass %d" % [p.tower.tune, int(G.state.brass)])
			break
	g.select_pad(-1)
	g._update_actions()
	await _wait(0.3)
	var row: Rect2 = g.hud.main_btn.get_parent().get_global_rect()
	print("page the buttons at the bottom: ", "ok" if get_viewport().get_visible_rect().encloses(row) else "PROBLEMS off the screen %s" % row)
	for p in g.world.pads:
		if int(p.index) < 22:
			continue
		g.select_pad(int(p.index))
		await _wait(0.25)
		var r: Rect2 = g.hud.ctx.get_global_rect()
		print("page pad %d: " % int(p.index), "ok" if get_viewport().get_visible_rect().encloses(r) else "PROBLEMS off the screen %s" % r)
	g.select_pad(-1)
	for d in [44, 56, 58]:
		G.state.day = d
		g.dir.phase = "won"
		G.state.light = 12
		g.dir.stats = {"spawned": 90, "kills": 70, "leaked": 6, "light_lost": 9, "flares": 2, "snuffed": 13, "relit": 9, "fires": 24, "doused": 9, "landed": 5, "shelled": 6, "away": 1, "netted": 44, "shut_out": 3, "proofed": 2, "struck": 6,
			"stooped": 14, "mists": 5, "squids": 6, "boomed": 8, "dmg": {"harpoon": 20000.0, "mortar": 15000.0, "net": 900.0, "bell": 2000.0, "lamp": 3000.0, "watch": 4000.0, "prism": 42500.0, "flare": 2000.0}, "named": {"name": "What It Holds It Keeps", "glass": 5}}
		g._on_night_won()
		await _wait(6.0)
		await check("morning after %d" % d)
	print("PAGES 3 DONE")

# chapter 4: its evenings, Pell, the north, what to aim at, dark crystals and the beam by hand
func run4(m) -> void:
	main = m
	get_window().size = Vector2i(1600, 900)
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(73, true)
	G.state.glass = 90
	G.state.brass = 9000
	G.state.relics = Levels.RELICS.keys()
	G.state.lighthouse = 4
	await sh._begin()
	var g = main.game
	g.dir.phase = "day"
	for d in range(61, 81):
		G.state.day = d
		g._briefing()
		await check("evening %d" % d)
	G.state.day = 78
	for f in ["open_boat", "open_pets", "open_buildings", "_navigator_talks", "_rook_talks", "_pell_talks", "open_bench", "open_stones"]:
		g.busy = false
		G.state.boat_used = false
		g.call(f)
		await _wait(0.6)
		await check(f)
	for k in G.INVENT.size():
		G.state.built.append(G.INVENT[k].two[k % 2].id)
	G.state.woken = Levels.RELICS.keys()
	for f in ["open_bench", "open_stones"]:
		g.call(f)
		await _wait(0.6)
		await check(f + " with everything done")
	G.state.built = []
	G.state.woken = []
	# Pell with the mouse, near and from the usual view
	for near in [true, false]:
		g.busy = false
		if near:
			g.rig.focus(g.diver.global_position, 30.0)
		else:
			g.look_home()
		g.rig.snap()
		await _wait(0.3)
		await click(g.rig.unproject_position(g.diver.global_position + Vector3(0, 0.9, 0)))
		await _wait(0.4)
		print("page click Pell: ", "ok" if g.hud.has_dialog() else "PROBLEMS nothing opened")
		g.hud.close_dialogs()
		await _wait(0.2)
	# a crystal bud
	var buds: Array = g.wild.filter(func(w): return w.kind == "crystal_bud")
	var had := int(G.state.glass)
	if not buds.is_empty():
		g.rig.focus(buds[0].pos, 34.0)
		g.rig.snap()
		await _wait(0.2)
		await click(g.rig.unproject_position(buds[0].node.global_position + Vector3(0, 0.3, 0)))
		await _wait(0.6)
	print("page click a crystal bud: ", "ok" if int(G.state.glass) == had + 2 else "PROBLEMS glass %d -> %d of %d buds" % [had, int(G.state.glass), buds.size()])
	# what a defence aims at, with the mouse
	for p in g.world.pads:
		if p.tower and p.tower.kind == "harpoon":
			g.rig.focus(p.pos, 40.0)
			g.rig.snap()
			g.select_pad(-1)
			await _wait(0.2)
			await click(g.rig.unproject_position(p.pos + Vector3(0, 0.2, 0)))
			await _wait(0.3)
			await press("Aims at: nearest the door")
			await _wait(0.3)
			var saved: Array = G.state.towers.filter(func(t): return int(t.pad) == int(p.index))
			print("page aims: ", "ok" if p.tower.aims == "tough" and str(saved[0].aims) == "tough" else "PROBLEMS aims at %s, saved %s" % [p.tower.aims, saved[0].get("aims", "?")])
			break
	for p in g.world.pads:
		if int(p.index) < 27:
			continue
		g.select_pad(int(p.index))
		await _wait(0.25)
		var r: Rect2 = g.hud.ctx.get_global_rect()
		print("page pad %d: " % int(p.index), "ok" if get_viewport().get_visible_rect().encloses(r) else "PROBLEMS off the screen %s" % r)
	g.select_pad(-1)
	g._update_actions()
	await _wait(0.3)
	var row: Rect2 = g.hud.main_btn.get_parent().get_global_rect()
	print("page the buttons at the bottom: ", "ok" if get_viewport().get_visible_rect().encloses(row) else "PROBLEMS off the screen %s" % row)
	for d in [65, 73, 79]:
		G.state.day = d
		g.dir.phase = "won"
		G.state.light = 12
		g.dir.stats = {"spawned": 190, "kills": 170, "leaked": 6, "light_lost": 19, "flares": 2, "snuffed": 13, "relit": 9, "fires": 24, "doused": 9, "netted": 44, "washed": 120, "hosed": 4, "rammed": 9, "tripped": 5,
			"tolls": 9, "shards": 8, "shards_broken": 6, "finished": 7, "mended": 4000.0, "guarded": 5, "held_beam": 4, "stooped": 14, "mists": 5, "squids": 6, "boomed": 8,
			"dmg": {"harpoon": 20000.0, "mortar": 15000.0, "net": 900.0, "bell": 2000.0, "lamp": 3000.0, "watch": 4000.0, "prism": 42500.0, "flare": 2000.0, "wave": 9000.0, "beam": 12000.0}}
		g._on_night_won()
		await _wait(6.0)
		await check("morning after %d" % d)
	# a real night: dark crystal broken by a click, and the beam held by the button
	sh.queue_free()
	var s2 = load("res://scripts/test/shooter.gd").new()
	s2.main = main
	add_child(s2)
	s2._state(73, true)
	G.state.lighthouse = 4
	await s2._begin()
	g = main.game
	await s2._start_night()
	g.dir._grow_shards(3)
	await _wait(1.2)
	print("page dark crystals: ", "ok" if g.dir.shards.size() >= 1 else "PROBLEMS none grew")
	if not g.dir.shards.is_empty():
		var s: Dictionary = g.dir.shards[0]
		g.rig.focus(s.pos, 40.0)
		g.rig.snap()
		await _wait(0.2)
		await click(g.rig.unproject_position(s.pos + Vector3(0, 0.6, 0)))
		Engine.time_scale = 6.0
		var n := 0
		while s in g.dir.shards and n < 3000 and g.dir.phase == "night":
			await get_tree().process_frame
			n += 1
		Engine.time_scale = 1.0
		print("page the Keeper breaks it: ", "ok" if not s in g.dir.shards and int(g.dir.stats.get("shards_broken", 0)) == 1 else "PROBLEMS still there after %d frames" % n)
	g.dir.mods.erase("blackout")
	g.hud.refresh_beam()
	await _wait(0.3)
	print("page the beam button: ", "ok" if g.hud.beam_btn.visible and not g.hud.beam_btn.disabled else "PROBLEMS visible %s" % g.hud.beam_btn.visible)
	await press(g.hud.beam_btn.text)
	await _wait(0.4)
	print("page the beam is held: ", "ok" if int(g.dir.stats.get("held_beam", 0)) == 1 else "PROBLEMS it is not")
	print("PAGES 4 DONE")

# the pages of chapters 5 and 6:  --test-clicks=5
func run5(m) -> void:
	main = m
	get_window().size = Vector2i(1600, 900)
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(113, true)
	G.state.glass = 90
	G.state.brass = 9000
	G.state.ally = true
	G.state.relics = Levels.RELICS.keys()
	G.state.pets = G.PETS.keys()
	G.state.explored = Levels.LIST.duplicate()
	await sh._begin()
	var g = main.game
	g.dir.phase = "day"
	for k in Harbour.YARDS:
		Harbour._raise(g, k)
	for d in range(81, G.LAST_DAY + 1):
		G.state.day = d
		g._briefing()
		await check("evening %d" % d)
	G.state.day = 113
	for f in ["open_boat", "open_pets", "open_buildings", "_navigator_talks", "_rook_talks", "_pell_talks", "open_bench", "open_stones", "open_menu", "open_story"]:
		g.busy = false
		G.state.boat_used = false
		if not g.has_method(f):
			print("page ", f, ": PROBLEMS no such page")
			continue
		g.call(f)
		await _wait(0.6)
		await check(f)
	g.busy = false
	for n in 4:
		G.state.lenses = n
		Harbour.open_lens(g)
		await _wait(0.4)
		await check("lenses %d" % n)
	for f in ["", "door"]:
		G.state.flower = f
		G.state.dived = f != ""
		Harbour.open_harbour(g)
		await _wait(0.4)
		await check("harbour " + f)
	G.state.flower = ""
	Harbour.open_glass(g)
	await _wait(0.4)
	await check("glasshouse")
	# a scene of the story told again, chosen with the mouse: it fills the window, Skip can be reached, and it comes back to the page
	g.open_story()
	await _wait(0.4)
	await press("The ending")
	await _wait(1.2)
	var films: Array = main.ui_layer.get_children().filter(func(c): return c is Cutscene)
	var all := get_viewport().get_visible_rect()
	var seen: bool = films.size() == 1 and films[0].size == all.size and films[0].front.texture != null and all.encloses(films[0].skip_btn.get_global_rect()) and films[0].caption.text != ""
	if seen:
		await click(films[0].skip_btn.get_global_rect().get_center())
		await _wait(1.0)
	print("page the story told again: ", "ok" if seen and g.hud.has_dialog() and not g.busy else "PROBLEMS seen %s, back %s, busy %s" % [seen, g.hud.has_dialog(), g.busy])
	g.hud.close_dialogs()
	await _wait(0.2)
	# every pad still answers to a click with the four buildings standing there, near and from the usual view
	var deaf: Array = []
	for near in [true, false]:
		for p in g.world.pads:
			if near:
				g.rig.focus(p.pos + Vector3(0, 0, 1.5), 42.0)
			else:
				g.look_home()
			g.rig.snap()
			await get_tree().process_frame
			await get_tree().process_frame
			var at: Vector2 = g.rig.unproject_position(p.pos + Vector3(0, 0.2, 0))
			if not Rect2(330, 120, 1240, 640).has_point(at):
				continue
			g.select_pad(-1)
			await click(at)
			await get_tree().process_frame
			if g.selected != int(p.index) or g.hud.has_dialog():
				deaf.append([int(p.index), "near" if near else "far"])
			g.hud.close_dialogs()
			await get_tree().process_frame
	g.select_pad(-1)
	print("page pads beside the harbour: ", "ok" if deaf.is_empty() else "PROBLEM %s" % str(deaf))
	# Rook goes round with her spanner: every masterwork once, and no further than the brass goes
	g.look_home()
	var masters: Array = g.world.pads.filter(func(p): return p.tower and p.tower.master != "").map(func(p): return p.tower)
	for tw in masters:
		tw.tune = 0
	for brass in [1000, 90000]:
		G.state.brass = brass
		var was: int = masters.reduce(func(t, tw): return t + tw.tune, 0)
		g.open_bench()
		await _wait(0.4)
		var rb: Array = []
		_buttons(g.hud.dialog_layer, rb)
		rb = rb.filter(func(b): return b.text.begins_with("Do the rounds"))
		if not rb.is_empty():
			await click(rb[0].get_global_rect().get_center())
		await _wait(0.4)
		var by: int = masters.reduce(func(t, tw): return t + tw.tune, 0) - was
		var paid: int = brass - int(G.state.brass)
		var good: bool = by == (2 if brass == 1000 else masters.size()) and paid >= by * 400 and int(G.state.brass) >= 0 and not g.hud.has_dialog()
		print("page the rounds with %d brass: " % brass, "ok" if good else "PROBLEM", ", %d of %d tuned for %d" % [by, masters.size(), paid])
		g.hud.close_dialogs()
	# the buttons at the bottom, with the mouse: the first and the last
	G.state.boat_used = false
	g._update_actions()
	await _wait(0.4)
	await press("Boat Trip")
	await _wait(0.5)
	await check("the boat, by its button")
	g._update_actions()
	for d in [83, 88, 100, 115]:
		G.state.day = d
		g.dir.phase = "won"
		G.state.light = 12
		g.dir.stats = {"spawned": 90, "kills": 70, "leaked": 6, "light_lost": 9, "flares": 2, "snuffed": 3, "relit": 2, "fires": 24, "doused": 9, "landed": 5, "shelled": 6, "netted": 44, "frozen": 9, "sealed": 4, "unsealed": 3, "coats": 3, "ally": 1, "robbed": 5,
			"dmg": {"harpoon": 20000.0, "mortar": 15000.0, "net": 900.0, "bell": 2000.0, "lamp": 3000.0, "watch": 4000.0, "serpent": 2500.0, "flare": 2000.0}, "named": {"name": "The Lion's Share", "glass": 11}}
		g._on_night_won()
		await _wait(6.0)
		for i in 200:
			var on := false
			for c in main.ui_layer.get_children():
				if c is Cutscene and not c.finished:
					c._end()
					on = true
			if not on and g.hud.has_dialog():
				break
			await _wait(0.1)
		await check("morning after %d" % d)
	print("PAGES 5 DONE")
