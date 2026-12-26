extends Node
# Plays the game like a person, with nothing but mouse clicks and keys, from New Game on: builds, trades, fetches,
# fishes, sails, walks the islands and fights the nights. Says so whenever something does not answer.
#   godot --headless --path . -- "--test-play=<days>[,<seed>[,<nights>[,<first day, or load>[,<brass>]]]]"
var main
var ck
var rng := RandomNumberGenerator.new()
var bad := 0
var favours := 0               # done for the people of the islands
var met: Array = []
var dared := 0
var boxed := 0
const WANT := ["Leave them", "Thank you", "Good day", "Not today", "Understood", "Keep the light", "Take this one", "Go ashore", "A new day", "Good", "I'll look", "Thank you, Osk", "Light the lamps", "Light them", "Rest", "Sail home", "Continue", "Next", "Close", "Goodbye, Wen", "Try again from this morning"]

func problem(t: String) -> void:
	bad += 1
	var g = main.game
	print("PROBLEM: ", t, "  | day ", G.state.get("day", 0), " ", g.dir.phase if g and is_instance_valid(g) else "-", " busy ", g.busy if g and is_instance_valid(g) else "-", "  paused ", get_tree().paused, "  under the mouse: ", _under())

func _under() -> String:
	var c := get_viewport().gui_get_hovered_control()
	return "nothing of ours" if c == null else "%s %s, stops the mouse: %s" % [c.get_path(), c.get_global_rect(), c.mouse_filter == Control.MOUSE_FILTER_STOP]

func wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func buttons(root: Node) -> Array:
	var l: Array = []
	ck._buttons(root, l)
	return l.filter(func(b): return not b.disabled)

func hit(b: Button) -> void:
	# a row that has just been made again is only laid out in the next frame
	for i in 2:
		await get_tree().process_frame
	if not is_instance_valid(b) or not b.is_visible_in_tree():
		return
	# scroll to it first, as anybody would
	var up := b.get_parent()
	while up and not up is ScrollContainer:
		up = up.get_parent()
	if up:
		(up as ScrollContainer).ensure_control_visible(b)
		await get_tree().process_frame
		await get_tree().process_frame
	await ck.click(b.get_global_transform() * (b.size * 0.5))
	await wait(0.05)

func press(txt: String) -> bool:
	for b in buttons(main):
		if b.text == txt or (txt.ends_with("*") and b.text.begins_with(txt.trim_suffix("*"))):
			await hit(b)
			return true
	return false

# TL_READ=1: a line for every page a player is shown, with the words on it
var read_last := 0
func _read(page: Node) -> void:
	if OS.get_environment("TL_READ") == "" or page.get_instance_id() == read_last:
		return
	read_last = page.get_instance_id()
	var said: Array = page.find_children("*", "Label", true, false).filter(func(q): return q.is_visible_in_tree() and q.text != "").map(func(q): return q.text)
	var words := 0
	for s in said:
		words += s.split(" ", false).size()
	print("PAGE day %d %s: %d words: %s" % [G.state.day, main.game.dir.phase, words, " / ".join(said.slice(0, 2)).left(90).replace("\n", " ")])

# answers every page until the game is waiting for the player
func settle(limit := 90.0) -> bool:
	var t0 := Time.get_ticks_msec()
	var g = main.game
	while Time.get_ticks_msec() - t0 < limit * 1000.0:
		g = main.game
		for c in main.ui_layer.get_children():
			if c is Cutscene and not c.finished:
				var e := InputEventKey.new()
				e.keycode = KEY_SPACE
				e.pressed = true
				get_viewport().push_input(e, true)
		if g == null or not is_instance_valid(g) or g.hud == null:
			await wait(0.1)
			continue
		var mg = null
		for m in g.hud.dialog_layer.find_children("*", "", true, false):
			if m is Minigame and m.running:
				mg = m
		if mg:
			# a fair player: watches the needle and clicks when it is in the band
			if mg.pause_t <= 0.0 and absf(mg.pos - mg.center) < mg.band * 0.35:
				await ck.click(mg.get_global_transform() * (mg.size * 0.5))
			else:
				await get_tree().process_frame
			continue
		if g.hud.has_dialog():
			var top: Node = g.hud.dialog_layer.get_child(-1)
			_read(top)
			var l := buttons(top)
			var done := false
			# a favour for somebody, when there is brass to spare
			for b in l:
				if not done and b.text.begins_with("Give ") and int(G.state.brass) >= 2500 and int(G.state.glass) >= 150:
					done = true
					favours += 1
					await hit(b)
			# TL_DARE=1 or 2: so many dark lanterns every night that has them
			for b in l:
				if is_instance_valid(b) and b.has_meta("dare") and g.hung.size() < int(OS.get_environment("TL_DARE")) and not b.get_meta("dare") in g.hung:
					await hit(b)
					dared += 1
			# out of the glass box, when there is plenty: two things a night
			for b in l:
				if is_instance_valid(b) and b.text.begins_with("Glass box") and not "taken" in b.text and int(G.state.glass) > 120:
					await hit(b)
					await wait(0.1)
					for i in 2:
						var takes := buttons(g.hud.dialog_layer.get_child(-1)).filter(func(q): return q.text == "Take it")
						if not takes.is_empty():
							await hit(takes.pick_random())
							boxed += 1
					await press("Done")
					await wait(0.1)
					l = buttons(g.hud.dialog_layer.get_child(-1))
					break
			for w in WANT:
				for b in l:
					if not done and is_instance_valid(b) and b.text == w:
						done = true
						await hit(b)
			await wait(0.08)
			continue
		if not g.busy or g.hud.exploring:
			return true
		await wait(0.08)
	problem("nothing to click and nothing happens for %d seconds" % int(limit))
	# which page is it, and what is on it?
	if g and is_instance_valid(g) and g.hud and g.hud.has_dialog():
		var page: Node = g.hud.dialog_layer.get_child(-1)
		print("   clicked just before: ", ck.last)
		print("   the page: ", page.find_children("*", "Label", true, false).slice(0, 4).map(func(q): return q.text.left(60)), " buttons ", page.find_children("*", "Button", true, false).map(func(q): return "%s%s" % [q.text, " (off)" if q.disabled else ""]))
	return false

# ---------- by day ----------
func build(d: int) -> void:
	var g = main.game
	var plan: Array = [3, 5, 4, 7, 0, 1, 2, 6, 8, 9, 10, 13, 12, 11, 14, 15, 16]
	if G.zone_open(8):
		plan = [19, 17, 21, 20, 18] + plan
	if G.zone_open(10):
		plan = [24, 23, 22, 25, 26] + plan
	if G.zone_open(9):
		plan = [27, 28, 29, 30, 31] + plan
	var spare := 60 if d in [2, 3] else 20
	for rounds in 4:
		var tw := 0
		while (g.keeper_busy or not g.pending.is_empty()) and tw < 900 and rounds > 1:
			await wait(0.05)
			tw += 1
		for i in plan:
			if int(G.state.brass) < 70 + spare:
				return
			if not G.zone_open(int(MapData.PADS[i][1])):
				continue
			var pad: Dictionary = g.world.pads[i]
			# (the click beside a pad may have met somebody who is out for a walk)
			if g.hud.has_dialog():
				await settle()
			var up: bool = pad.tower != null
			var top_level: bool = up and pad.tower.level >= mini(g.MAX_LEVEL(), G.TOWERS[pad.tower.kind].cost.size() - 1)
			var gild: bool = top_level and d >= G.MASTER_DAY and pad.tower.master == "" and G.can_afford(G.MASTER_COST)
			var tuning: bool = up and pad.tower.master != "" and d >= G.TUNE_DAY and pad.tower.tune < G.tune_most() and G.can_afford(G.tune_price(pad.tower.tune)) and int(G.state.brass) >= G.tune_cost(pad.tower.tune) + 200
			if up and (rounds == 0 or (top_level and not gild and not tuning)):
				continue
			g.rig.focus(pad.pos + Vector3(0, 0, 1.5), 42.0)
			g.rig.snap()
			await get_tree().process_frame
			await get_tree().process_frame
			await ck.click(g.rig.unproject_position(pad.pos + Vector3(0, 0.2, 0)))
			await wait(0.1)
			if g.selected != i:
				problem("clicking pad %d chose %d" % [i, g.selected])
				continue
			if up != (pad.tower != null):
				# the Keeper has just finished it
				await press("Close")
				continue
			if not up and not g.pending.has(i):
				await _pick(wish(d))
			var l := buttons(g.hud.ctx_box).filter(func(b): return b.text == ("Tune" if tuning else ("Choose" if gild else ("Upgrade" if up else "Build"))))
			if l.is_empty():
				await press("Close")
				continue
			var want := rng.randi() % l.size()
			var had := int(G.state.brass)
			var b: Button = l[mini(want, l.size() - 1)]
			await hit(b)
			if int(G.state.brass) >= had:
				problem("pressing %s on pad %d cost nothing" % ["Choose" if gild else ("Upgrade" if up else "Build"), i])
			await ck.click(Vector2(900, 160))
	g.select_pad(-1)

# in the panel at an empty pad: the picture of that defence
func _pick(kind: String) -> void:
	for b in main.game.hud.ctx_box.find_children("*", "Button", true, false):
		if b.has_meta("kind") and b.get_meta("kind") == kind:
			await ck.click(b.get_global_transform() * (b.size * 0.5))
			await wait(0.05)
			return
	var g = main.game
	problem("no picture of a %s in the panel: pad %d, open %s, says %s" % [kind, g.selected, g.hud.ctx.visible, g.hud.ctx_box.find_children("*", "Label", true, false).slice(0, 5).map(func(q): return q.text.left(24))])

# what this player fancies on that pad: anything it can pay for, the newest a little sooner than the rest, and never five of the
# same. "old" plays without the later ones, to compare
var old := false
func wish(d: int) -> String:
	var g = main.game
	var have := {}
	for t in G.state.towers:
		have[t.kind] = int(have.get(t.kind, 0)) + 1
	var brass := int(G.state.brass)
	var opts: Array = []
	var sum := 0.0
	# somebody who looks at what is coming has something for what flies, and does not only hold things up
	var all := maxf(1.0, G.state.towers.size())
	var air: float = G.state.towers.filter(func(t): return bool(G.TOWERS[t.kind].air)).size() / all
	var hold: float = G.state.towers.filter(func(t): return G.JOB[t.kind] == "hold").size() / all
	for k in G.TOWERS:
		if not G.tower_unlocked(k) or int(G.TOWERS[k].cost[0]) > brass or BuildPanel.taken(g, k) or (old and k in Arms.KINDS):
			continue
		var w := 1.0 + 0.6 * float(G.TOWERS[k].unlock) / d
		if G.JOB[k] == "help":
			w *= 0.35
		elif G.JOB[k] == "hit":
			w *= 1.3
		if d > 12 and bool(G.TOWERS[k].air) and air < 0.45:
			w *= 2.0
		if G.JOB[k] == "hold" and hold > 0.30:
			w *= 0.3
		if k == "sling" and d > 12:
			w *= 0.3
		if k == "watch" and d < 14:
			w *= 0.1
		w *= pow(0.6, int(have.get(k, 0)))
		opts.append([k, w])
		sum += w
	var r := rng.randf() * sum
	for o in opts:
		r -= o[1]
		if r <= 0.0:
			return o[0]
	return "harpoon" if brass >= 70 else "sling"

# one of the kind there are most of makes room for something else, the way anybody would try things out
func refit(d: int) -> void:
	var g = main.game
	var have := {}
	for t in G.state.towers:
		have[t.kind] = int(have.get(t.kind, 0)) + 1
	var most := ""
	for k in have:
		if most == "" or int(have[k]) > int(have[most]):
			most = k
	if most == "" or int(have[most]) < 4 or int(G.state.brass) < 450:
		return
	var l: Array = g.world.pads.filter(func(p): return p.tower and p.tower.kind == most)
	var pad: Dictionary = l[rng.randi() % l.size()]
	var kind := wish(d)
	if kind == most:
		return
	for what in ["Sell*", "Build"]:
		g.rig.focus(pad.pos + Vector3(0, 0, 1.5), 42.0)
		g.rig.snap()
		await get_tree().process_frame
		await get_tree().process_frame
		await ck.click(g.rig.unproject_position(pad.pos + Vector3(0, 0.2, 0)))
		await wait(0.15)
		if what == "Build":
			await _pick(kind)
		await press(what)
		await wait(0.15)
	g.select_pad(-1)

# after a lost night: do what the page said, three harpoons (or bells) at a time
var heed := ""
func adapt() -> void:
	if heed == "":
		return
	var g = main.game
	var want: Array = ["watch", "lamp", "prism"] if G.ENEMIES[heed].fly else {"boss": ["harpoon", "bell"], "saltback": ["lamp", "prism"], "mistbuoy": ["lamp", "prism"], "graveeel": ["prism", "lamp"], "skipper": ["net", "bell"], "stalker": ["bell", "lamp"], "ramhead": ["bell", "wave"], "glassback": ["harpoon", "mortar"], "splinter": ["mortar", "net"], "suit": ["lamp", "prism"], "kelpwife": ["mortar", "wave"], "strider": ["lamp", "prism"], "jestercrab": ["bell", "lamp"], "bellowfish": ["watch", "lamp"], "brollybat": ["lamp", "prism"], "cloudram": ["lamp", "prism"], "cook": ["net", "bell"], "raiddiver": ["bell", "lamp"], "wickrat": ["net", "bell"], "drillmole": ["bell", "wave"], "sealserpent": ["lamp", "prism"]}.get(heed, ["mortar", "lamp"])
	want = want.filter(func(k): return G.tower_unlocked(k))
	var done := 0
	# what the page names, and of the later ones what it says is good for this
	if not old:
		for k in Arms.KINDS:
			var v := Armoury.verdict(heed, k)
			if not v.is_empty() and v[0] == "good" and int(v[2]) >= 2 and G.tower_unlocked(k) and not G.TOWERS[k].has("one"):
				want.push_front(k)
	# first whatever is of no use against it, then harpoons and bells
	var order: Array = [0, 9, 2, 14, 15, 4, 24, 11, 6, 1, 3, 10, 13, 5, 7].filter(func(i): return g.world.pads[i].tower != null and not g.world.pads[i].tower.kind in want)
	var idle: Array = order.filter(func(i): return G.ENEMIES[heed].fly and not bool(G.TOWERS[g.world.pads[i].tower.kind].air))
	order = idle + order.filter(func(i): return not i in idle and g.world.pads[i].tower.kind in ["harpoon", "bell"])
	# the ones that stay in the water: where the Keeper would point
	if Advice.SHORE.has(heed):
		want = Advice.SHORE[heed].want
		order = []
		for w in Ways.POSTS[heed].size():
			for p in g.world.pads:
				if p.tower and Advice._in_reach(p, heed, w, float(G.TOWERS.harpoon.range[2])) and not Advice._harms(p.tower.kind, heed):
					order.append(int(p.index))
	for i in order:
		var pad: Dictionary = g.world.pads[i]
		if done >= (4 if int(G.state.brass) > 2500 else 2):
			break
		var kind: String = want[done % want.size()]
		for what in ["Sell*", "Build"]:
			g.rig.focus(pad.pos + Vector3(0, 0, 1.5), 42.0)
			g.rig.snap()
			await get_tree().process_frame
			await get_tree().process_frame
			await ck.click(g.rig.unproject_position(pad.pos + Vector3(0, 0.2, 0)))
			await wait(0.15)
			if what == "Sell*":
				await press(what)
			else:
				await _pick(kind)
				await press("Build")
			await wait(0.15)
		done += 1
	print("   took the advice about the %s: %d defences changed" % [heed, done])
	heed = ""
	g.select_pad(-1)

func fetch() -> void:
	var g = main.game
	for w in g.flotsam.lying.duplicate():
		g.rig.focus(w.node.position, 40.0)
		g.rig.snap()
		await get_tree().process_frame
		await get_tree().process_frame
		await ck.click(g.rig.unproject_position(w.node.position + Vector3(0, 0.3, 0)))
		if w in g.flotsam.lying and not w in g.flotsam.errands:
			problem("clicking the %s did nothing" % w.kind)
	var n := 0
	while g.flotsam.out and n < 900:
		if g.hud.has_dialog():
			await settle()
		await wait(0.05)
		n += 1
	if n >= 900:
		problem("the girl never finished fetching")

func shop() -> void:
	var g = main.game
	if not g.trader.here:
		return
	if not await press("Old Wen"):
		problem("no Old Wen button")
		return
	await wait(0.2)
	for i in 6:
		var l := buttons(g.hud.dialog_layer).filter(func(b): return b.text == "Buy")
		if l.is_empty():
			break
		await hit(l[rng.randi() % l.size()])
		await wait(0.1)
		if g.hud.dialog_layer.get_child_count() > 1:
			await press("I'll look")
			await wait(0.1)
	await press("Goodbye, Wen")
	await settle()

func fish() -> void:
	for i in 6:
		if not await press("Fishing (%d)" % int(G.state.casts)):
			return
		await settle()

func buildings() -> void:
	if not await press("Buildings"):
		return
	await wait(0.2)
	await press("Build")
	await wait(0.2)
	await settle()
	if randf() < 0.3 and await press("Buildings"):
		await wait(0.2)
		await press("Colours")
		await wait(0.3)
		var g: Game = main.game
		var pots := buttons(g.hud.dialog_layer).filter(func(b): return b is Paint.Pot)
		if pots.is_empty():
			problem("no pots of paint")
			return
		await hit(pots.pick_random())
		await press("Buy it")
		await press("Done")
		await wait(0.1)
		if g.hud.has_dialog() or not g.hud.bottom_wrap.visible:
			problem("the paint is still out")

# the harbour: flowers for the door or the market, the lenses, and now and then down in the bell
func harbour() -> void:
	if G.state.harbour.is_empty():
		return
	if G.moored("greenhouse"):
		if not await press("Harbour*"):
			problem("no Harbour button")
			return
		await wait(0.2)
		await press("Flowers")
		await wait(0.3)
		var l := buttons(main.game.hud.dialog_layer).filter(func(b): return b.text == "Cut them")
		if l.is_empty():
			problem("no flowers to cut")
		else:
			await hit(l[rng.randi() % l.size()])
			await wait(0.2)
			if str(G.state.flower) == "":
				problem("cutting the flowers did nothing")
		await settle()
	if G.moored("lensworks") and int(G.state.lenses) < Harbour.GRINDS.size() and G.can_afford(Harbour.GRINDS[int(G.state.lenses)]):
		var had := int(G.state.lenses)
		await press("Harbour*")
		await wait(0.2)
		await press("Lenses")
		await wait(0.3)
		await press("Grind the lenses")
		await wait(0.3)
		if int(G.state.lenses) != had + 1:
			problem("the lenses were not ground")
		await settle()

# Rook's bench, and a relic to wake
func invent() -> void:
	if not G.zone_open(10):
		return
	for q in [["Rook's Bench*", "Build this one", "built"], ["Stones", "Wake", "woken"]]:
		if not await press(q[0]):
			problem("no button for %s" % q[0])
			continue
		await wait(0.2)
		var had: int = G.state[q[2]].size()
		var can := buttons(main.game.hud.dialog_layer).filter(func(b): return b.text == q[1])
		if not can.is_empty():
			await hit(can[rng.randi() % can.size()])
			await wait(0.3)
			if G.state[q[2]].size() != had + 1:
				problem("pressing %s did nothing" % q[1])
		await settle()

# what is really under the mouse where a button is
func under(txt: String) -> String:
	var out := ""
	for b in buttons(main):
		if b.text.begins_with(txt):
			var at: Vector2 = b.get_global_transform() * (b.size * 0.5)
			var m := InputEventMouseMotion.new()
			m.position = at
			m.global_position = at
			get_viewport().push_input(m, true)
			await get_tree().process_frame
			var h := get_viewport().gui_get_hovered_control()
			out += "%s at %s size %s, over %s in %s; " % [b.text, at, b.size, h, h.get_parent() if h else null]
	return out

# through the door on this side
func _door(ex) -> bool:
	var was: bool = ex.in_room
	var d: Array = ex.items.filter(func(q): return q.t == "door" and bool(q.get("room", false)) == was)
	if d.is_empty():
		return false
	for i in 60:
		if not is_instance_valid(ex) or ex.ended:
			return false
		if ex.in_room != was and not ex.busy:
			await settle()
			return true
		if ex.hud.has_dialog():
			await settle()
		elif ex.path.is_empty() and not ex.busy:
			await ck.click(_toward(ex, d[0].node.position + Vector3(0, 0.6, 0)))
		await wait(0.25)
	return ex.in_room != was

# the puzzle of the place, with the mouse
func _riddle(ex) -> void:
	for i in 110:
		if not is_instance_valid(ex) or ex.ended or ex.puzzle.solved:
			break
		if ex.hud.has_dialog():
			await settle()
			continue
		if not ex.path.is_empty() or not ex.action.is_empty() or ex.busy or ex.puzzle.playing:
			await wait(0.2)
			continue
		var n = ex.puzzle.next()
		if n == null:
			break
		if n.has("stand"):
			await ck.click(_toward(ex, n.stand))
			await wait(0.8)
			continue
		if not n.get("held", false) and bool(n.get("room", false)) != ex.in_room:
			if not await _door(ex):
				break
			continue
		await ck.click(_toward(ex, n.node.position + Vector3(0, 0.6, 0)))
		await wait(0.35)
	if is_instance_valid(ex) and not ex.ended:
		await wait(1.5)
		if ex.puzzle.solved:
			riddles += 1
		else:
			problem("the puzzle on %s was not solved: she is at %s, carrying %s: %s; doing %s, going %s, busy %s, page %s, playing %s, next is %s" % [ex.id, ex.girl.position, ex.carrying != null, ex.ui.msg.text, ex.action.keys(), ex.path.size(), ex.busy, ex.hud.has_dialog(), ex.puzzle.playing, ex.puzzle.next()])
		if not ex.in_room:
			await _door(ex)

var riddles := 0

func trip(diving := false) -> String:
	var g = main.game
	if diving:
		await press("Harbour*")
		await wait(0.2)
		if not await press("Dive"):
			problem("the bell cannot be used")
			await settle()
			return "no bell"
	elif not await press("Boat Trip"):
		return "no boat"
	await wait(0.2)
	var l := buttons(g.hud.dialog_layer)
	var go: Array = l.filter(func(b): return b.text.begins_with("Explore"))
	if go.is_empty():
		go = l.filter(func(b): return b.text == "Visit")
	if go.is_empty() and not diving:
		problem("the boat's page offers nothing: %s, busy %s, boat used %s, trips %s" % [str(l.map(func(b): return b.text)), g.busy, G.state.boat_used, G.state.get("trips", 0)])
		print("   ", await under("Boat Trip"), " dialogs ", g.hud.dialog_layer.get_children(), " row ", g.hud.actions.get_children().map(func(c): return c.text))
		await press("Not today")
		return "nowhere to go"
	if not diving:
		await hit(go[rng.randi() % go.size()])
	var ex = null
	var n := 0
	while ex == null and n < 1200:
		for c in g.get_children():
			if c is Expedition and c.live:
				ex = c
		await wait(0.05)
		n += 1
	if ex == null:
		problem("the boat never arrived")
		return "lost at sea"
	await wait(1.0)
	await settle()
	var skip: Array = []
	var did := 0
	if ex.beams != null:
		await _crystals(ex)
	var last_pos := Vector3.INF
	var still := 0
	var doors := 0
	var thought := false
	while is_instance_valid(ex) and not ex.ended and ex.tday < 0.8:
		if g.hud.has_dialog():
			await settle()
			continue
		if ex.happening and ex.happening.carried:
			await ck.click(_toward(ex, ex.boat.position))
			await wait(0.2)
			still += 1
			if still > 60:
				ex.happening.carried = false
				problem("could not carry the pup to the water: she is at %s, water %.2f, boat %s" % [ex.girl.position, ex.tide, ex.boat.position])
			continue
		var it = null
		var bd := 1e9
		for q in ex.items:
			if q in skip or q.get("lit", false) or q.t in ["turn", "part", "door"] or q.get("receiver", false) or bool(q.get("room", false)) != ex.in_room:
				continue
			var d: float = q.node.position.distance_to(ex.girl.position)
			if d < bd:
				bd = d
				it = q
		if it == null and ex.in_room and not ex.puzzle.solved and not thought:
			thought = true
			await _riddle(ex)
			skip = skip.filter(func(q): return not q.has("needs_solved"))
			continue
		if it == null and doors < 2:
			# in at the door when there is nothing left out here, and out again when there is nothing left in there
			doors += 1
			if not await _door(ex):
				doors = 2
			continue
		if it == null:
			break
		var at: Vector3 = it.node.position
		var tries := 0
		var talked := false
		while is_instance_valid(ex) and not ex.ended and ex.items.has(it) and not it.get("lit", false) and tries < 26 and not talked:
			tries += 1
			if g.hud.has_dialog():
				await settle()
				talked = it.has("folk")
				continue
			if it.t == "sunk" and not ex.seal_job.is_empty():
				await wait(0.2)
				tries -= 1
				continue
			if not ex.action.is_empty() or not ex.path.is_empty():
				await wait(0.1)
				tries -= 0 if last_pos.distance_to(ex.girl.position) < 0.02 and ex.action.is_empty() else 1
				last_pos = ex.girl.position
				continue
			await ck.click(_toward(ex, at + Vector3(0, 0.6, 0)))
			await wait(0.12)
		if is_instance_valid(ex) and ex.items.has(it) and not it.get("lit", false):
			skip.append(it)
			if talked:
				did += 1
				met.append(str(it.folk))
		else:
			did += 1
	if not is_instance_valid(ex):
		return "home"
	var place: String = ex.def.name
	var r := "%s: used %d things, gave up on %s" % [place, did, str(skip.filter(func(q): return not q.get("folk", "") in met).map(func(q): return q.get("id", q.get("folk", q.t))))]
	if not met.is_empty():
		r += " (talked to %s, favours so far %d, dark lanterns %d, out of the box %d)" % [", ".join(met), favours, dared, boxed]
		met.clear()
	if did < 3:
		problem("hardly anything worked on " + place)
	n = 0
	while is_instance_valid(ex) and g.hud.exploring and n < 60:
		await press("Sail Home" if not ex.under else "Go Up")
		await wait(0.2)
		await press("Sail home" if not ex.under else "Go up")
		await wait(0.4)
		n += 1
	await settle()
	return r

# a person looks at where the light goes and turns the next crystal until it lands on something
func _crystals(ex) -> void:
	var g = main.game
	for s in ex.beams.from:
		var want: Variant = get_parent()._beam_way(ex.beams, s.p, s.y, Beams.way(s.dir), null, [])
		if want == null:
			continue
		for id in want:
			var it = ex.items.filter(func(q): return q.get("id", "") == id)
			if it.is_empty():
				continue
			it = it[0]
			var tries := 0
			while is_instance_valid(ex) and not ex.ended and int(it.dir) != int(want[id]) and tries < 90:
				tries += 1
				if g.hud.has_dialog():
					await settle()
					continue
				if ex.action.is_empty() and ex.path.is_empty():
					await ck.click(_toward(ex, it.node.position + Vector3(0, 0.6, 0)))
				await wait(0.15)
			if is_instance_valid(ex) and int(it.dir) != int(want[id]):
				print("   gave up on the crystal ", id)
				return

# where to click to walk to a place: on it, or as far along the way there as the screen shows (a person sees the stairs)
func _toward(ex, p: Vector3) -> Vector2:
	var s: Vector2 = ex.cam.unproject_position(p)
	var room := Rect2(340, 180, 900, 560) if not ex.in_room else Rect2(300, 120, 1000, 690)
	if room.has_point(s) and not ex.cam.is_position_behind(p):
		return s
	var best: Vector2 = ex.cam.unproject_position(ex.girl.position) + Vector2(rng.randf_range(-200, 200), rng.randf_range(-120, 120))
	var a = ex._nearest_open(ex.cell_of(ex.girl.position))
	var b = ex._nearest_open(ex.cell_of(p))
	if a == null or b == null:
		return best
	for c in ex.grid.get_id_path(a, b, true):
		var q: Vector2 = ex.cam.unproject_position(ex.cell_pos(c))
		if not room.has_point(q):
			break
		best = q
	return best

# ---------- by night ----------
var beam_at = null
func night() -> void:
	var g = main.game
	var d := int(G.state.day)
	if not await press({true: "Rest until Morning", false: Nights.boss(d).button if G.is_boss(d) else "Light the Lamps"}[G.is_calm(d)]):
		problem("no button to start the night")
	await wait(0.3)
	var boss := ""
	var doused := 0
	var t0 := Time.get_ticks_msec()
	while g.dir.phase == "day" and int(G.state.day) == d and Time.get_ticks_msec() - t0 < 60000:
		await settle()
		await wait(0.1)
	if G.is_calm(d):
		await settle()
		return
	if g.dir.phase != "night":
		problem("the night did not start")
		return
	await press("Speed x1")
	await press("Speed x2")
	if g.speed != 3:
		problem("speed buttons did not reach x3")
	Engine.time_scale = 3.0 if OS.has_environment("TL_EXACT") else 8.0
	while is_instance_valid(g) and g.dir.phase == "night" and Time.get_ticks_msec() - t0 < 200000:
		if g.dir.flares > 0 and g.dir.enemies.size() > 7 and not g.flare_aim:
			for q in randi_range(1, Director.flare_kinds(int(G.state.day)).size()):
				await _key(KEY_F)
			var foe = g.dir.enemies[g.dir.enemies.size() / 2]
			if is_instance_valid(foe):
				var had: int = g.dir.flares
				var sp: Vector2 = g.rig.unproject_position(foe.global_position)
				if Rect2(320, 160, 1200, 600).has_point(sp):
					await ck.click(sp)
					if g.dir.flares == had and g.dir.phase == "night":
						problem("the flare did not fire")
			if g.flare_aim:
				await _key(KEY_ESCAPE)
		var br = g.dir.boss_ref
		if br and is_instance_valid(br) and br.kind in Enemy.BOSSES:
			boss = "%s, %d of %d health, %.0f m to go" % [br.kind, br.hp, br.maxhp, br.remaining()]
		for tw in g.dir.towers.values():
			if is_instance_valid(tw) and tw.burning > 2.0 and not g.jobs.any(func(j): return j.type == "douse" and int(j.pad) == int(tw.pad.index)):
				var fp: Vector2 = g.rig.unproject_position(tw.position + Vector3(0, 0.6, 0))
				if Rect2(320, 160, 1200, 600).has_point(fp) and not (g.keeper_busy and g.jobs.size() > 2):
					await ck.click(fp)
					doused += 1
		for sh in g.dir.shards.duplicate():
			if not g.jobs.any(func(j): return j.type == "smash" and j.get("shard") == sh):
				var hp: Vector2 = g.rig.unproject_position((sh.pos as Vector3) + Vector3(0, 0.6, 0))
				if Rect2(320, 160, 1200, 600).has_point(hp) and not (g.keeper_busy and g.jobs.size() > 2):
					await ck.click(hp)
		for tw in g.dir.towers.values():
			if is_instance_valid(tw) and tw.sealed > 2.0 and not g.jobs.any(func(j): return j.type == "unseal" and int(j.pad) == int(tw.pad.index)):
				var wp: Vector2 = g.rig.unproject_position(tw.position + Vector3(0, 0.6, 0))
				if Rect2(320, 160, 1200, 600).has_point(wp) and not (g.keeper_busy and g.jobs.size() > 2):
					await ck.click(wp)
		if bool(G.state.get("ally", false)) and g.dir.ally_left > 0 and g.dir.ally == null and g.dir.wave >= g.dir.waves.size() - 1 and g.dir.enemies.size() > 7 and not g.flare_aim:
			await _key(KEY_C)
			var by = g.dir.boss_ref if is_instance_valid(g.dir.boss_ref) else g.dir.enemies[0]
			if g.ally_aim and is_instance_valid(by):
				var ap: Vector2 = g.rig.unproject_position(by.global_position)
				if Rect2(320, 160, 1200, 600).has_point(ap):
					var left: int = g.dir.ally_left
					await ck.click(ap)
					if g.dir.ally_left == left:
						problem("the serpent did not come")
			if g.ally_aim:
				await _key(KEY_ESCAPE)
		if g.dir.can_hold() and g.dir.enemies.size() > 9:
			await _key(KEY_B)
			var foes: Array = g.dir.enemies.filter(func(e): return is_instance_valid(e) and not e.dead and e.visible)
			foes.sort_custom(func(a, b): return a.maxhp > b.maxhp)
			if not foes.is_empty():
				beam_at = foes[0]
		if g.dir.holding and is_instance_valid(beam_at):
			Game.hand_at = beam_at.global_position
		for l in g.dir.dark.duplicate():
			if not l in g.relight_queue and is_instance_valid(g):
				var sp: Vector2 = g.rig.unproject_position((l.pos as Vector3) + Vector3(0, 0.8, 0))
				if Rect2(320, 160, 1200, 600).has_point(sp):
					await ck.click(sp)
		await wait(0.1)
	Engine.time_scale = 1.0
	if doused > 0:
		print("   clicked %d fires, the Keeper put out %d of %d" % [doused, int(g.dir.stats.get("doused", 0)), int(g.dir.stats.get("fires", 0))])
	if boss != "":
		print("   the boss: ", boss, "  defences ", g.dir.towers.values().map(func(tw): return "%s%d" % [tw.kind[0], tw.level + 1]))
	if g.dir.phase == "night":
		problem("the night never ended: %s" % [g.dir.enemies.filter(func(e): return is_instance_valid(e)).map(func(e): return "%s %s %.0f of %.0f, %d of %d hp, stun %.1f held %.1f iced %.1f fight %.1f scared %.1f" % [e.kind, e.lane, e.dist, e.lane_len(), e.hp, e.maxhp, e.stun, e.held, e.iced, e.fight, e.scared])])

func _key(k: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.pressed = down
		get_viewport().push_input(e, true)
		await get_tree().process_frame

# every puzzle with the real mouse: --test-riddles=reef,wreck
func riddles_of(m, arg: String) -> void:
	main = m
	rng.seed = 5
	seed(5)
	get_window().size = Vector2i(1600, 900)
	ck = load("res://scripts/test/clicker.gd").new()
	ck.main = main
	add_child(ck)
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	for lid in arg.split(","):
		var w: Dictionary = Places.WHAT[lid]
		var after: String = w.get("room", {"door": {"after": "moon_water"}}).door.get("after", "")
		sh.extra = {lid: {"done": [after], "visits": 2}}
		await sh._isle(lid, 0)
		var ex = sh._ex()
		for h in ex.hazards:
			h.queue_free()
		ex.hazards.clear()
		await settle()
		Engine.time_scale = 3.0
		if not await _door(ex):
			# under water at this time of day
			ex.tday = 0.75 if ex.tide_a > ex.tide_b else 0.02
			await wait(2.0)
			if not await _door(ex):
				problem("could not get in on %s: she is at %s: %s" % [lid, ex.girl.position, ex.ui.msg.text])
				continue
		var had := riddles
		var t0: float = ex.t
		ex.tday = minf(ex.tday, 0.3)
		# somebody looks at what is missing something first, with nothing in her hands: there is a clue to be read
		if ex.puzzle.q.k == "bring":
			for i in ex.puzzle.keys.size():
				ex.puzzle.use(ex.puzzle.keys[i])
				var clue := str(ex.puzzle.q["keys"][i].get("label", ex.puzzle.q.empty))
				if ex.ui.msg.text != clue or "<" in clue:
					problem("on %s it says \"%s\" and not \"%s\"" % [lid, ex.ui.msg.text, clue])
		await _riddle(ex)
		if riddles == had + 1:
			# and the chest it was for
			var bx: Array = ex.items.filter(func(q): return q.get("id", "") == lid + "_hid")
			for i in 40:
				if bx.is_empty() or not ex.items.has(bx[0]):
					break
				if ex.hud.has_dialog():
					await settle()
				elif ex.path.is_empty() and ex.action.is_empty():
					await ck.click(_toward(ex, bx[0].node.position + Vector3(0, 0.6, 0)))
				await wait(0.3)
			await settle()
			if not Places.has_map(lid):
				problem("the chest on %s did not open: it is at %s, she is at %s, busy %s, page %s, says %s, under the mouse %s" % [lid, bx[0].node.position if not bx.is_empty() else null, ex.girl.position, ex.busy, ex.hud.has_dialog(), ex.ui.msg.text, ex._item_at(_toward(ex, bx[0].node.position + Vector3(0, 0.6, 0))).get("id", "?") if not bx.is_empty() and ex._item_at(_toward(ex, bx[0].node.position + Vector3(0, 0.6, 0))) != null else null])
			elif not await _door(ex):
				problem("could not get out again on %s: she is at %s" % [lid, ex.girl.position])
			else:
				print("   %s solved with the mouse in %.0f seconds" % [lid, ex.t - t0])
		Engine.time_scale = 1.0
	print("RIDDLES ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)

func run(m, arg: String) -> void:
	main = m
	var a := arg.split(",")
	var days := int(a[0]) if arg != "" else 4
	rng.seed = int(a[1]) if a.size() > 1 else 1
	old = OS.get_environment("TL_OLD") != ""
	seed(rng.seed)
	if a.size() > 2:
		G.settings.nights = a[2]
	get_window().size = Vector2i(1600, 900)
	ck = load("res://scripts/test/clicker.gd").new()
	ck.main = main
	add_child(ck)
	if a.size() > 3 and a[3] == "load":
		# go on from the newest save in this folder
		main.show_title()
		await wait(1.5)
		await press("Continue")
		await wait(1.5)
	elif a.size() > 3:
		# start later on, with the defences a player would have by then
		var sh = load("res://scripts/test/shooter.gd").new()
		sh.main = main
		add_child(sh)
		sh._state(int(a[3]), true)
		if a.size() > 4:
			G.state.brass = int(a[4])
		G.save_point("dawn")
		await sh._begin()
	else:
		main.show_title()
		await wait(1.5)
		await press("New Game")
		await wait(0.6)
		await press("Start")
		await wait(1.0)
	await settle()
	var lost := 0
	while int(G.state.day) <= days and main.game and is_instance_valid(main.game):
		var g = main.game
		var d := int(G.state.day)
		var had := [int(G.state.brass), int(G.state.glass)]
		Engine.time_scale = 4.0
		await settle()
		# TL_HOME=1: somebody who never leaves the island, does not fish and buys nothing, and lives off what the nights bring
		var stays := OS.get_environment("TL_HOME") != ""
		if not stays:
			await fetch()
			await settle()
			await shop()
			await buildings()
			await harbour()
			await invent()
			await fish()
		Engine.time_scale = 4.0
		var r := await trip() if d > 1 and not stays else "home"
		await settle()
		if d > 1 and not stays and not bool(G.state.boat_used):
			r += " + " + await trip()
			await settle()
		if G.moored("divingrig") and G.explored("town") and d % 5 == 0:
			r += " + bell: " + await trip(true)
			await settle()
		await adapt()
		if not old and d > 8:
			for i in (1 if int(G.state.brass) < 2500 else 2):
				await refit(d)
		await build(d)
		var n := 0
		while (g.keeper_busy or not g.pending.is_empty()) and n < 600:
			await wait(0.05)
			n += 1
		if n >= 600:
			problem("the Keeper never finished building")
		g.look_home()
		g.rig.snap()
		Engine.time_scale = 1.0
		var spent := [int(G.state.brass), int(G.state.glass)]
		var word := G.word(d)
		await night()
		var cost: int = int(g.dir.stats.get("light_lost", 0)) if is_instance_valid(g) else 0
		var phase: String = g.dir.phase if is_instance_valid(g) else "-"
		var near: float = g.dir.min_rem if is_instance_valid(g) else INF
		print("day %2d: %s | brass %d>%d glass %d>%d towers %d | night %s light %d/%d cost %d word %d near %d m | %s" % [d, Nights.info(d).name, had[0], spent[0], had[1], spent[1], G.state.towers.size() if not is_instance_valid(g) else g.dir.towers.size(), phase, int(G.state.light), int(G.state.light_max), cost, word, int(minf(near, 999.0)), r])
		if phase == "lost":
			lost += 1
			var th: Dictionary = g.dir.stats.get("through", {})
			for k in th:
				if heed == "" or int(th[k]) > int(th[heed]):
					heed = k
			if lost > 3:
				print("gave up after losing ", lost, " times")
				break
		if d == G.LAST_DAY and phase == "won" and days <= G.LAST_DAY:
			break
		var t0 := Time.get_ticks_msec()
		while (int(G.state.day) == d and phase != "lost") and Time.get_ticks_msec() - t0 < 60000:
			await settle()
			await wait(0.1)
		await wait(1.0)
		await settle()
	print("PLAYED to day ", G.state.day, ": ", "NO PROBLEMS" if bad == 0 else "%d PROBLEMS" % bad, ", nights lost ", lost)
