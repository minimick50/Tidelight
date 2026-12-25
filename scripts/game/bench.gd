class_name Bench
extends RefCounted
# Two pages of chapter 3: the Engineer's bench (one invention of two, every few days) and the standing stones, where
# a relic can be woken with sea glass and does more from then on.

static func open(g: Game) -> void:
	if g.busy or g.dir.phase != "day":
		return
	var v0 := g.hud.dialog("Rook's Bench", 1040)
	var v := g.hud.roll(v0, 620.0)
	v.add_child(UI.ink("Two ideas at a time, and only enough brass for one. What she builds works every night from then on.", 19))
	var day := int(G.state.day)
	var made: Array = []
	var next := 0
	var shown := 0
	var waiting := 0
	for i in G.INVENT.size():
		var step: Dictionary = G.INVENT[i]
		if G.invented(i) != "":
			for o in step.two:
				if G.built(o.id):
					made.append(o)
		elif day >= int(step.day):
			# more than three pairs at once is more than the page can hold
			if shown < 3:
				_choice(g, v0, v, step)
				shown += 1
			else:
				waiting += 1
		elif next == 0:
			next = int(step.day)
	if waiting > 0:
		v.add_child(UI.ink("%s waiting for you to choose from these first." % ("One more pair is" if waiting == 1 else "%d more pairs are" % waiting), 17, "Alegreya"))
	if next > 0:
		v.add_child(UI.ink("She will have two more ideas on day %d." % next, 17, "Alegreya"))
	if not made.is_empty():
		v.add_child(UI.title("Built", 22, Color(0.35, 0.2, 0.06)))
		var grid := GridContainer.new()
		grid.columns = 1 if made.size() < 5 else 2
		grid.add_theme_constant_override("h_separation", 26)
		grid.add_theme_constant_override("v_separation", 6)
		v.add_child(grid)
		for o in made:
			var h: BoxContainer = HBoxContainer.new() if grid.columns == 1 else VBoxContainer.new()
			h.add_theme_constant_override("separation", 10 if grid.columns == 1 else -2)
			h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			h.custom_minimum_size.x = 460.0
			var n := UI.ink(o.name, 19, "AlegreyaSans-Bold")
			n.custom_minimum_size.x = 210
			n.autowrap_mode = TextServer.AUTOWRAP_OFF
			h.add_child(n)
			var d := UI.ink(o.desc, 17)
			d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			h.add_child(d)
			grid.add_child(h)
	var btns: Array = [UI.button("Close", func(): g.hud.close(v0), true, 160)]
	var round_: Array = rounds(g)
	if not round_.is_empty():
		v.add_child(UI.ink("She can go round with her spanner, too: one tuning for %s, the cheapest first." % ("a masterwork" if round_[0] == 1 else "%d masterworks" % round_[0]), 19))
		var rb := UI.button("Do the rounds (%d brass%s)" % [round_[1], ", %d glass" % round_[2] if round_[2] > 0 else ""], func():
			g.hud.close(v0)
			do_rounds(g), false, 240)
		btns.push_front(rb)
	g.hud.button_row(v0, btns)

# ---------- the rounds: every masterwork tuned once, as far as the brass goes ----------
static func _to_tune(g: Game) -> Array:
	var l: Array = []
	if int(G.state.day) < G.TUNE_DAY:
		return l
	for p in g.world.pads:
		if p.tower and p.tower.master != "" and p.tower.tune < G.tune_most():
			l.append(p.tower)
	l.sort_custom(func(a, b): return a.tune < b.tune)
	var left := [int(G.state.brass), int(G.state.glass)]
	var out: Array = []
	for tw in l:
		var c := G.tune_price(tw.tune)
		if int(c.brass) > left[0] or int(c.get("glass", 0)) > left[1]:
			break
		left = [left[0] - int(c.brass), left[1] - int(c.get("glass", 0))]
		out.append(tw)
	return out

# how many that is, and what it comes to in brass and in sea glass; nothing when there is nothing to do
static func rounds(g: Game) -> Array:
	var l := _to_tune(g)
	if l.is_empty():
		return []
	var sum := [l.size(), 0, 0]
	for tw in l:
		var c := G.tune_price(tw.tune)
		sum[1] += int(c.brass)
		sum[2] += int(c.get("glass", 0))
	return sum

static func do_rounds(g: Game) -> void:
	var l := _to_tune(g)
	for tw in l:
		if G.spend(G.tune_price(tw.tune)):
			tw.set_tune(tw.tune + 1)
	Audio.sfx("build")
	g._sync_towers()
	g._update_actions()
	g.hud.toast("Rook has been round %s." % ("one defence" if l.size() == 1 else "%d defences" % l.size()))

static func _choice(g: Game, page: VBoxContainer, v: VBoxContainer, step: Dictionary) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	for o in step.two:
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.custom_minimum_size.x = 470
		c.add_theme_constant_override("separation", 3)
		c.add_child(UI.ink(o.name, 23, "Cinzel"))
		var d := UI.ink(o.desc, 18)
		d.custom_minimum_size.y = 50
		c.add_child(d)
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)
		h.add_child(UI.cost_row(step.cost, 18, UI.INK))
		var id: String = o.id
		var b := UI.button("Build this one", func(): _build(g, page, step, id))
		b.disabled = not G.can_afford(step.cost)
		h.add_child(b)
		c.add_child(h)
		row.add_child(c)
	v.add_child(row)
	v.add_child(HSeparator.new())

static func _build(g: Game, v: VBoxContainer, step: Dictionary, id: String) -> void:
	if G.invented(G.INVENT.find(step)) != "" or not G.spend(step.cost):
		return
	G.state.built.append(id)
	Audio.sfx("build")
	if g.engineer:
		g.engineer.pose = "cheer"
		var tw := g.engineer.create_tween()
		tw.tween_interval(2.5)
		tw.tween_callback(g.engineer.set.bind("pose", "work"))
		g.fx.build_dust(g.bench.position)
	g._update_actions()
	g.hud.close(v)
	open(g)

static func open_stones(g: Game) -> void:
	if g.busy or g.dir.phase != "day":
		return
	var v := g.hud.dialog("The Standing Stones", 1080)
	var own: Array = Levels.RELICS.keys().filter(func(r): return G.has_relic(r))
	v.add_child(UI.ink("Lay a relic in the basin with enough sea glass round it, and it remembers what it was for. Each one takes more glass than the last.", 19))
	if own.is_empty():
		v.add_child(UI.ink("You have no relics yet. The islands are full of them: take the boat out and look.", 19, "AlegreyaSans-Bold"))
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 26)
	grid.add_theme_constant_override("v_separation", 12)
	(v if own.size() <= 4 else g.hud.roll(v, 600.0)).add_child(grid)
	for r in own:
		var info: Dictionary = Levels.RELICS[r]
		var up := G.woken(r)
		var h := HBoxContainer.new()
		h.custom_minimum_size.x = 495
		h.add_theme_constant_override("separation", 12)
		var pic := UI.sprite_rect("lenslamp", Vector2(72, 72))
		if r != "lens":
			pic.texture = Journal.art("r_" + r, 72.0)
		h.add_child(pic)
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.ink(info.name + (" (awake)" if up else ""), 20, "AlegreyaSans-Bold"))
		c.add_child(UI.ink(info.woken if up else "%s\nAwake: %s" % [info.desc, info.woken], 16))
		h.add_child(c)
		if not up:
			var id: String = r
			var b := UI.button("Wake", func(): _wake(g, v, id))
			b.disabled = not G.can_afford(G.wake_cost())
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(b)
		grid.add_child(h)
	if own.any(func(r): return not G.woken(r)):
		var h := HBoxContainer.new()
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_theme_constant_override("separation", 10)
		h.add_child(UI.ink("To wake the next one:", 18))
		h.get_child(0).autowrap_mode = TextServer.AUTOWRAP_OFF
		h.add_child(UI.cost_row(G.wake_cost(), 18, UI.INK))
		v.add_child(h)
	g.hud.button_row(v, [UI.button("Close", func(): g.hud.close(v), true, 160)])

static func _wake(g: Game, v: VBoxContainer, id: String) -> void:
	if G.woken(id) or not G.has_relic(id) or not G.spend(G.wake_cost()):
		return
	G.state.woken.append(id)
	Audio.sfx("wake")
	g._refresh_engineer()
	var at: Vector3 = g.world.stones.position
	g.fx.ring(at, 3.4, Color(1.0, 0.82, 0.45, 1.0), 0.9)
	g.fx.sparks(at + Vector3(0, 1.3, 0), Color(1.0, 0.85, 0.5))
	g.hud.close(v)
	open_stones(g)
