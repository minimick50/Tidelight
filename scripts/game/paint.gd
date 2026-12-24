class_name Paint
extends RefCounted
# Colours for the lighthouse, the roofs and the sails. Some are bought with sea glass, some are only won (Feats). They change nothing but how
# the island looks. What has been bought is G.state.paint.own, and what is on is G.state.paint.tower, .roof and .sail.
# (No red and white for the lighthouse: that is the other one, the one that does not flicker, and the Keeper will not have it.)

const PLAIN := 0
const BANDS := 1
const WOUND := 2
const MIXED := 3
const STRIPES := 4

const WHAT := {
	"tower": {"name": "The Lighthouse", "coats": {
		"tower_0": {"name": "Bare Stone", "a": Color("8f8370")},
		"tower_white": {"name": "Whitewash", "a": Color("ece6d8"), "glass": 12},
		"tower_navy": {"name": "Navy and White", "a": Color("ece6d8"), "b": Color("27405f"), "way": BANDS, "glass": 25},
		"tower_sea": {"name": "Sea Green and Cream", "a": Color("efe3c2"), "b": Color("2f8078"), "way": BANDS, "glass": 25},
		"tower_ochre": {"name": "Ochre", "a": Color("d59a3a"), "glass": 20},
		"tower_wound": {"name": "Winding Stair", "a": Color("ece6d8"), "b": Color("2c2c33"), "way": WOUND, "glass": 45},
		"tower_dusk": {"name": "Midnight and Brass", "a": Color("232c4d"), "b": Color("c9922f"), "way": WOUND, "feat": "dares"},
		"tower_gold": {"name": "Keeper's Gold", "a": Color("f3e6c4"), "b": Color("dda02c"), "way": BANDS, "feat": "nights"}}},
	"roof": {"name": "The Roofs", "coats": {
		"roof_0": {"name": "As They Were", "a": Color("4c5a60")},
		"roof_green": {"name": "Sea Green", "a": Color("2f8a7c"), "glass": 15},
		"roof_blue": {"name": "Harbour Blue", "a": Color("3f6f9e"), "glass": 15},
		"roof_clay": {"name": "Clay", "a": Color("b8603a"), "glass": 15},
		"roof_straw": {"name": "Straw", "a": Color("d0a650"), "glass": 15},
		"roof_shell": {"name": "Oyster", "a": Color("d9cfc0"), "glass": 20},
		"roof_mixed": {"name": "Odds and Ends", "a": Color("3f7f8a"), "b": Color("c98a3e"), "way": MIXED, "feat": "kinds"},
		"roof_moss": {"name": "Heron Point", "a": Color("7c9a4a"), "b": Color("4d7a56"), "way": MIXED, "feat": "asks"}}},
	"sail": {"name": "Sails and Flags", "coats": {
		"sail_0": {"name": "As They Were", "a": Color("d58f33")},
		"sail_cream": {"name": "Plain Canvas", "a": Color("ead9b2"), "glass": 10},
		"sail_sea": {"name": "Sea Green", "a": Color("2f9085"), "glass": 10},
		"sail_blue": {"name": "Deep Blue", "a": Color("345a92"), "glass": 10},
		"sail_rose": {"name": "Rose Hip", "a": Color("c9606a"), "glass": 10},
		"sail_stripe": {"name": "Deckchair", "a": Color("efe2c2"), "b": Color("35889a"), "way": STRIPES, "glass": 20},
		"sail_far": {"name": "The Far Side", "a": Color("efe2c2"), "b": Color("d8952f"), "way": STRIPES, "feat": "isles"}}},
}

static func _of(id: String) -> Dictionary:
	return WHAT[id.get_slice("_", 0)].coats[id]

static func now(what: String) -> String:
	var id := str(G.state.paint.get(what, ""))
	return id if WHAT[what].coats.has(id) else what + "_0"

static func owned(id: String) -> bool:
	var c := _of(id)
	return not c.has("glass") and not c.has("feat") or id in G.state.paint.own

# ---------- putting it on ----------
# the two materials (their numbers in data/palette.json) that each model's roof or sail is made of, which of their colours (0 all, 1 only the
# teal, 2 only the amber), and how bright they are bare
const TOWER := Vector4(1, 12, 0, 0.16)
const SLATE := Vector4(4, 49, 0, 0.045)
const PLANKS := Vector4(22, -9, 0, 0.042)
const SHINGLE := Vector4(68, -9, 0, 0.062)
const FLAG := Vector4(21, 46, 1, 0.10)
const SAIL := Vector4(21, -9, 2, 0.28)

static func put(n: Node, id: String, on: Vector4) -> void:
	if not is_instance_valid(n):
		return
	var c := _of(id)
	var plain := id.ends_with("_0")
	ModelLib.set_all(n, "paint_on", on)
	ModelLib.set_all(n, "paint_a", Color(c.a, 0.0 if plain else 0.94))
	ModelLib.set_all(n, "paint_b", Color(c.get("b", c.a), float(c.get("way", PLAIN)) * 0.1))

# everything of one sort. id: what to show, if it is not what is on (somebody is only looking)
static func lay(g: Game, what: String, id := "") -> void:
	id = now(what) if id == "" else id
	match what:
		"tower":
			put(g.world.lighthouse.node, id, TOWER)
		"roof":
			put(g.world.cottage, id, SLATE)
			put(g.world.workshop, id, PLANKS)
			put(g.station_node, id, SHINGLE)
			put(g.hut, id, SLATE)
		"sail":
			put(g.boat, id, SAIL)
			for f in g.world.flags:
				put(f, id, FLAG)

static func lay_all(g: Game) -> void:
	for what in WHAT:
		lay(g, what)

static func title(id: String) -> String:
	return _of(id).name

# the one that says most about it, for a dab on a page
static func colour(id: String) -> Color:
	return _of(id).get("b", _of(id).a)

# in the Journal, after the Feats: every pot there is, and which are hers
static func page(p: Control) -> void:
	var y := Journal.put_title(p, "Pots of Paint", "They live in the shed. Buildings, then Colours.")
	for what in WHAT:
		Journal.put_text(p, WHAT[what].name, Vector2(0, y), Journal.TEXT.x, 21, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Journal.BROWN})
		y += 29.0
		var i := 0
		for id in WHAT[what].coats:
			var at := Vector2(Journal.TEXT.x * 0.25 * (i % 4), y + 73.0 * (i / 4))
			var b := Pot.new()
			b.id = id
			b.flat = true
			b.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.focus_mode = Control.FOCUS_NONE
			b.position = at + Vector2(28, 0)
			b.size = Vector2(77, 48)
			p.add_child(b)
			var n: String = WHAT[what].coats[id].name
			Journal.put_text(p, n, at + Vector2(0, 47), Journal.TEXT.x * 0.25, Journal.one_line(n, "AlegreyaSans-Medium", 16, Journal.TEXT.x * 0.25 - 6.0), {"font": "AlegreyaSans-Medium", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": UI.INK if owned(id) else Color(UI.INK, 0.6)})
			i += 1
		y += 73.0 * 2 + 5.0

# ---------- choosing ----------
# A shelf of pots along the bottom of the screen, with the island above it. What is clicked is on the island at once, to look at.
class Pot extends Button:
	var id := ""
	var on := false
	func _draw() -> void:
		var c := Paint._of(id)
		var r := Rect2(Vector2(5, 5), size - Vector2(10, 10))
		var way := int(c.get("way", Paint.PLAIN))
		var mine := Paint.owned(id)
		draw_rect(r, c.a)
		if way != Paint.PLAIN:
			for i in 3:
				var band := Rect2(r.position + Vector2(0, r.size.y * (i * 2 + 1) / 6.0), Vector2(r.size.x, r.size.y / 6.0))
				if way == Paint.STRIPES:
					band = Rect2(r.position + Vector2(r.size.x * (i * 2 + 1) / 6.0, 0), Vector2(r.size.x / 6.0, r.size.y))
				elif way == Paint.WOUND:
					var y := r.position.y + r.size.y * (i * 2 + 1) / 6.0
					var k := r.size.y / 6.0
					draw_colored_polygon([Vector2(r.position.x, y), Vector2(r.end.x, y - k), Vector2(r.end.x, y), Vector2(r.position.x, y + k)], c.b)
					continue
				elif way == Paint.MIXED:
					for j in 2:
						draw_rect(Rect2(r.position + Vector2(r.size.x * (0.5 * j + (0.25 if i % 2 else 0.0)), r.size.y * i / 3.0), Vector2(r.size.x * 0.25, r.size.y / 3.0)), c.b)
					continue
				draw_rect(band, c.b)
		if not mine:
			draw_rect(r, Color(0.05, 0.08, 0.12, 0.45))
		draw_rect(r, Color(1.0, 0.82, 0.42) if on else (Color(1, 1, 1, 0.8) if is_hovered() else Color(0.75, 0.62, 0.38, 0.7)), false, 4.0 if on else 1.5)
		if Paint.now(id.get_slice("_", 0)) == id:
			draw_circle(r.end - Vector2(9, 9), 6.5, Color(0.06, 0.12, 0.14))
			draw_circle(r.end - Vector2(9, 9), 4.5, Color(1.0, 0.84, 0.45))
		if not mine:
			var f := UI.font("AlegreyaSans-Bold")
			var t := str(int(c.glass)) if c.has("glass") else "?"
			var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
			draw_string(f, r.get_center() + Vector2(-w * 0.5, 7), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(1, 1, 1))

const VIEW := {"tower": Vector3(0.6, 6.4, 0.4), "roof": Vector3(1.6, 6.0, 0.8), "sail": Vector3(9.5, 3.0, 4.2)}

static func open(g: Game) -> void:
	var holder := Control.new()
	holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.mouse_filter = Control.MOUSE_FILTER_STOP
	g.hud.dialog_layer.add_child(holder)
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	row.offset_bottom = -14
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(row)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UI.sb_tex("ui/panel_dark_solid", 26, Vector4(24, 18, 24, 16)))
	row.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	p.add_child(v)
	var shelf := HBoxContainer.new()
	shelf.add_theme_constant_override("separation", 34)
	v.add_child(shelf)
	var foot := HBoxContainer.new()
	foot.alignment = BoxContainer.ALIGNMENT_CENTER
	foot.add_theme_constant_override("separation", 16)
	v.add_child(foot)
	var says := UI.label("Click a colour to see it on the island.", 20)
	foot.add_child(says)
	var buy := UI.button("Buy it", func(): pass, true)
	buy.visible = false
	foot.add_child(buy)
	var was := g.rig.target_goal
	var far := g.rig.dist_target
	var looking := {"id": ""}
	var pots: Array = []
	var show := func():
		for q in pots:
			q.on = q.id == looking.id
			q.queue_redraw()
		var id: String = looking.id
		buy.visible = id != "" and not owned(id) and _of(id).has("glass")
		if id == "":
			return
		var c := _of(id)
		if owned(id):
			says.text = c.name + "."
		elif c.has("glass"):
			says.text = "%s:  %d sea glass  (you have %d)" % [c.name, int(c.glass), int(G.state.glass)]
			buy.disabled = int(G.state.glass) < int(c.glass)
		else:
			var step: int = Feats.LIST[c.feat].paint.keys()[0]
			says.text = "%s is not for sale.  %s  (%d so far)" % [c.name, Feats.goal(c.feat, step), Feats.have(c.feat)]
	for what in WHAT:
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", 4)
		shelf.add_child(col)
		var head := UI.title(WHAT[what].name, 20)
		head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(head)
		var grid := GridContainer.new()
		grid.columns = 4
		grid.add_theme_constant_override("h_separation", 2)
		grid.add_theme_constant_override("v_separation", 2)
		col.add_child(grid)
		for id in WHAT[what].coats:
			var b := Pot.new()
			b.id = id
			b.flat = true
			b.focus_mode = Control.FOCUS_NONE
			b.custom_minimum_size = Vector2(76, 50)
			b.tooltip_text = WHAT[what].coats[id].name
			pots.append(b)
			grid.add_child(b)
			b.pressed.connect(func():
				for w in WHAT:
					lay(g, w)
				looking.id = id
				if owned(id):
					G.state.paint[what] = id
				lay(g, what, id)
				Audio.sfx("click", 0.8)
				g.rig.focus(VIEW[what], 27.0)
				show.call())
	buy.pressed.connect(func():
		var id: String = looking.id
		if not G.spend({"glass": int(_of(id).glass)}):
			return
		G.state.paint.own.append(id)
		G.state.paint[id.get_slice("_", 0)] = id
		Audio.sfx("coins")
		show.call())
	foot.add_child(UI.button("Done", holder.queue_free))
	g.hud.bottom_wrap.visible = false
	# however it is closed: what was only looked at comes off again
	holder.tree_exiting.connect(func():
		lay_all(g)
		g.rig.focus(was, far)
		g.hud.bottom_wrap.visible = true)
	g.rig.focus(VIEW.tower, 27.0)
	show.call()
