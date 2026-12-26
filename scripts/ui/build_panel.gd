class_name BuildPanel
extends RefCounted
# The panel at an empty pad: every defence there is so far, as pictures in rows by what they are for. Picking one shows what it
# does, what it costs and how far it would reach from this pad; the button builds it (so does picking it twice).

const COLS := 6
const TILE := Vector2(60, 60)

static var last := "harpoon"          # what was picked the last time, so that a row of the same is quick to build

static func known() -> Array:
	var now := G.chapter(int(G.state.day))
	return G.TOWERS.keys().filter(func(k): return G.chapter(int(G.TOWERS[k].unlock)) <= now)

static func fill(g: Game, p: Dictionary, box: VBoxContainer) -> void:
	box.add_theme_constant_override("separation", 5)
	var head := HBoxContainer.new()
	head.add_child(UI.title("Build", 26))
	var zn: String = g.zone_name(int(p.zone))
	var where := UI.label(zn.capitalize() if zn.begins_with("the") else zn, 17, Color(0.75, 0.85, 0.85))
	where.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	where.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	where.size_flags_vertical = Control.SIZE_SHRINK_END
	head.add_child(where)
	box.add_child(head)
	var about := VBoxContainer.new()
	var tiles := {}
	var kinds := known()
	for job in G.JOBS:
		var these := kinds.filter(func(k): return G.JOB[k] == job)
		if these.is_empty():
			continue
		these.sort_custom(func(a, b): return int(G.TOWERS[a].unlock) < int(G.TOWERS[b].unlock))
		box.add_child(UI.label(G.JOBS[job], 15, Color(0.70, 0.80, 0.80)))
		var grid := GridContainer.new()
		grid.columns = COLS
		grid.add_theme_constant_override("h_separation", 4)
		grid.add_theme_constant_override("v_separation", 4)
		box.add_child(grid)
		for k in these:
			tiles[k] = _tile(k)
			grid.add_child(tiles[k])
	about.custom_minimum_size = Vector2(COLS * (TILE.x + 4) - 4, 126)
	about.add_theme_constant_override("separation", 3)
	box.add_child(HSeparator.new())
	box.add_child(about)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	var picked := [""]
	var build := UI.button("Build", func(): g.order_build(int(p.index), picked[0]), true, 150)
	var pick := func(k: String):
		picked[0] = k
		if G.tower_unlocked(k):
			last = k
		for q in tiles:
			_dress(tiles[q], q, q == k)
		_about(about, k, warning(g, p, k))
		build.disabled = not G.tower_unlocked(k) or taken(g, k) or not G.can_afford({"brass": G.TOWERS[k].cost[0]})
		g.show_reach(p, k)
	for k in tiles:
		# (a controller has only to stand on one to see what it is, and A builds it)
		(tiles[k] as Button).mouse_entered.connect(func(): if Pad.on and picked[0] != k: pick.call(k))
		if Pad.last:
			tiles[k].tooltip_text = ""
		(tiles[k] as Button).pressed.connect(func():
			Audio.sfx("click")
			if picked[0] == k and not build.disabled:
				g.order_build(int(p.index), k)
			else:
				pick.call(k))
	row.add_child(build)
	var close := UI.button("Close", func(): g.select_pad(-1))
	close.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(close)
	pick.call(last if last in kinds and G.tower_unlocked(last) else "harpoon")

# there is only one of it, and it is standing somewhere else already
static func taken(g: Game, k: String) -> bool:
	return G.TOWERS[k].has("one") and (k in g.pending.values() or g.world.pads.any(func(q): return q.tower and q.tower.kind == k))

# what somebody should know before they put it just here: nothing comes near enough for it to be any use
static func warning(g: Game, p: Dictionary, k: String) -> String:
	if k in ["sing", "fixer"]:
		var near: bool = g.world.pads.any(func(q): return q != p and G.zone_open(int(q.zone)) and Tower.flat_dist(q.pos, p.pos) <= float(G.TOWERS[k].range[0]))
		return "" if near else "There is no other pad within its reach from here."
	var best := INF
	for l in g.world.lanes:
		var lane: Dictionary = g.world.lanes[l]
		if not G.zone_open(int(lane.zone)):
			continue
		# tin crabs do not swim, and nothing lies still in the ships' channel
		if (k == "tin" and lane.rule == "boats") or (k in ["tin", "kelp", "pots", "barrel", "crane"] and lane.get("ship", false)):
			continue
		for q in lane.pts:
			if k != "tin" or q.y > 0.7:
				best = minf(best, Tower.flat_dist(q, p.pos))
	return "" if best <= float(G.TOWERS[k].range[0]) else ("There is no dry road within its reach from here." if k == "tin" else "No road comes within its reach from here.")

static func _tile(k: String) -> Button:
	var info: Dictionary = G.TOWERS[k]
	var open := G.tower_unlocked(k)
	var b := Button.new()
	b.custom_minimum_size = TILE
	b.focus_mode = Control.FOCUS_NONE
	b.set_meta("kind", k)
	b.tooltip_text = "%s. %s" % [info.name, info.short] if open else "Unlocks on day %d" % int(info.unlock)
	b.mouse_entered.connect(func(): Audio.sfx("hover", 0.3))
	var r := UI.sprite_rect(k + "_1", Vector2.ZERO)
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.offset_left = 3
	r.offset_right = -3
	r.offset_top = 2
	r.offset_bottom = -15
	if not open:
		r.modulate = Color(0.16, 0.20, 0.26)
	b.add_child(r)
	var can := G.can_afford({"brass": info.cost[0]})
	var l := UI.label(str(int(info.cost[0])) if open else "day %d" % int(info.unlock), 14, (UI.GOLD if can else Color(0.86, 0.52, 0.42)) if open else Color(0.55, 0.60, 0.62), "AlegreyaSans-Bold")
	l.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	l.offset_top = -19
	l.offset_bottom = -1
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(l)
	return b

static func _dress(b: Button, k: String, on: bool) -> void:
	var open := G.tower_unlocked(k)
	for state in ["normal", "hover", "pressed"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color(0.20, 0.30, 0.31, 0.95) if on else (Color(0.13, 0.22, 0.25, 0.95) if state == "hover" else Color(0.05, 0.11, 0.14, 0.75))
		s.set_corner_radius_all(6)
		s.set_border_width_all(2 if on else 1)
		s.border_color = UI.GOLD if on else (Color(0.62, 0.48, 0.26) if open else Color(0.24, 0.30, 0.33))
		b.add_theme_stylebox_override(state, s)

static func _about(v: VBoxContainer, k: String, warn := "") -> void:
	for c in v.get_children():
		v.remove_child(c)
		c.queue_free()
	var info: Dictionary = G.TOWERS[k]
	var open := G.tower_unlocked(k)
	var top := HBoxContainer.new()
	var nm := UI.label(info.name, 21, UI.GOLD if open else Color(0.62, 0.66, 0.68), "AlegreyaSans-Bold")
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(nm)
	if open:
		top.add_child(UI.cost_row({"brass": info.cost[0]}, 18))
	v.add_child(top)
	if not open:
		v.add_child(UI.label("Unlocks on day %d." % int(info.unlock), 16, Color(0.75, 0.82, 0.82)))
	var d := UI.label(info.desc, 16, Color(0.84, 0.90, 0.90) if open else Color(0.62, 0.68, 0.70))
	d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	d.custom_minimum_size.x = COLS * (TILE.x + 4) - 4
	d.add_theme_constant_override("line_spacing", -2)
	v.add_child(d)
	if open:
		var s := UI.label(Game.stat_line(k, 0), 15, Color(0.72, 0.90, 0.80))
		s.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		s.custom_minimum_size.x = COLS * (TILE.x + 4) - 4
		v.add_child(s)
		if warn != "":
			v.add_child(UI.label(warn, 15, Color(1.0, 0.66, 0.48), "AlegreyaSans-Bold"))
