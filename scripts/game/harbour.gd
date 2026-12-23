class_name Harbour
extends RefCounted
# The four buildings of the last two chapters. Each stands in the water off Lantern Rock and is worth having for something of its own:
# the glasshouse (one bunch of flowers a day, for the door, the road or the market), the tackle shop (more fishing, and better), the diving
# platform (down to the Drowned Town once a day without the boat) and the Lens Works (three grindings, for everything that burns).

const YARDS := {
	"greenhouse": {"name": "The Glasshouse", "day": 82, "cost": {"brass": 1300, "glass": 14}, "at": Vector3(-12.8, 0, 19.6), "yaw": 14.0, "tall": 4.2,
		"desc": "Marigolds, all the year round. One bunch can be cut every day: for the door, for the road, or for market.",
		"ready": "The Glasshouse is moored. Click it, or open Harbour, to cut a bunch every day.",
		"card": "The snow has gone everywhere but one place. An old glasshouse on a barge has drifted in with its stove still warm, and Rook has got a line on it.\n\nMoor it (Buildings) and the girl can cut one bunch of marigolds every day. A wreath on the door gives more Light for the night. Garlands on the road lanterns help every defence beside one to reach further. Or they can be sold.",
		"glow": [Vector3(0.0, 2.6, 1.2), 6.5, 3.0]},
	"tackleshop": {"name": "The Tackle Shop", "day": 86, "cost": {"brass": 1000, "glass": 8}, "at": Vector3(12.8, 0, 11.0), "yaw": -12.0, "tall": 4.6,
		"desc": "Two more casts every day, a slower needle, and the fish pay twice as much.",
		"ready": "The Tackle Shop is open. Two more casts every day, and better ones.",
		"card": "A man with a white moustache would like to rent some water. He sells rods, reels, floats, worms and advice, and he has a wooden fish that looks exactly like him.\n\nLet him build (Buildings) and there will be two more casts every day, the needle will be easier to stop, and what comes up will be worth twice as much.",
		"glow": [Vector3(-0.9, 2.0, 1.7), 5.0, 2.8]},
	"divingrig": {"name": "The Diving Platform", "day": 90, "cost": {"brass": 1600, "glass": 16}, "at": Vector3(20.4, 0, -4.6), "yaw": -10.0, "tall": 4.8,
		"desc": "Pell's new bell, on a crane of its own. Once a day the girl can go down to the Drowned Town without the boat.",
		"ready": "The bell is hung. Once a day you can go down to the Drowned Town without the boat.",
		"card": "Pell has been drawing on the back of an envelope. He wants a platform with a hole in the middle, a crane, a winch, and a bell with proper windows, big enough for two and a seal.\n\nBuild it (Buildings) and once every day the girl can go down to the Drowned Town from there, without using up the boat.",
		"glow": [Vector3(-1.4, 2.8, 0.2), 5.0, 2.6]},
	"lensworks": {"name": "The Lens Works", "day": 94, "cost": {"brass": 2000, "glass": 22}, "at": Vector3(25.4, 0, -12.6), "yaw": -14.0, "tall": 5.0,
		"desc": "Grinds the crystal from the North into better lenses, three times over, for everything that burns.",
		"ready": "The Lens Works is ready. Click it, or open Harbour, to have the lenses ground.",
		"card": "The crystals on the northern ledge have been growing. The Keeper says there is enough there now to do the job properly, and he knows a woman who can: she ground the lens for Stormhead, forty years ago, and she never got to see it lit.\n\nBuild her a workshop (Buildings). She can grind the lenses three times over, and each time every Beacon Lamp, every Prism Tower and the lighthouse beam burn 8% hotter.",
		"glow": [Vector3(0.4, 2.7, 1.2), 6.0, 3.0]},
}
const GRINDS := [{"brass": 900, "glass": 14}, {"brass": 1500, "glass": 20}, {"brass": 2200, "glass": 28}]
const FLOWERS := {
	"door": {"name": "A wreath for the door", "desc": "+12 Light tonight.", "said": "There is a wreath on the lighthouse door. +12 Light tonight."},
	"road": {"name": "Garlands for the lanterns", "desc": "Every defence beside a lit road lantern reaches 6% further tonight.", "said": "There are marigolds on every road lantern."},
	"market": {"name": "A bunch for market", "desc": "", "said": "Sold, to a woman in a rowing boat who said they smelled of home."},
}
const WREATH := 12

static func market_price() -> int:
	return 60 + 2 * int(G.state.day)

# put up whatever has been built
static func refresh(g: Game) -> void:
	for k in YARDS:
		if not G.moored(k) or g.moorings.has(k):
			continue
		var y: Dictionary = YARDS[k]
		var n := ModelLib.make(k)
		n.position = y.at
		n.rotation_degrees.y = y.yaw
		g.world.units.add_child(n)
		ModelLib.set_all(n, "rim", 0.45)
		g._keep_playing(n)
		g.moorings[k] = n
		var glow: Array = y.glow
		g.world.set_light(k, y.at + (glow[0] as Vector3).rotated(Vector3.UP, deg_to_rad(y.yaw)), glow[1], glow[2], Color(1.0, 0.76, 0.47))

static func rows(add_row: Callable, g: Game) -> void:
	var d := int(G.state.day)
	for k in YARDS:
		var y: Dictionary = YARDS[k]
		if d <= 4 * G.CHAPTER_DAYS and not G.moored(k):
			continue
		add_row.call(k, y.name, y.desc, y.cost, G.moored(k), d >= int(y.day), "Day %d" % int(y.day), func(): _raise(g, k))

static func _raise(g: Game, k: String) -> void:
	if G.moored(k):
		return
	G.state.harbour.append(k)
	refresh(g)
	var n: Node3D = g.moorings[k]
	g.fx.build_dust(n.position + Vector3(0, 1.0, 0))
	for i in 3:
		g.fx.splash(n.position + Vector3(randf_range(-2, 2), 0, randf_range(1, 2)))
	Audio.sfx("build")
	if k == "tackleshop":
		G.state.casts = int(G.state.casts) + 2
	G.toast.emit(YARDS[k].ready)
	g._update_actions()

# the buttons that go with them
static func actions(g: Game) -> Array:
	var out: Array = []
	if not G.state.harbour.is_empty():
		var n := waiting()
		out.append({"text": "Harbour" + (" (%d)" % n if n > 0 else ""), "icon": "tide", "cb": open_harbour.bind(g), "tip": "What the buildings in the water can do for you today."})
	return out

# how many of them have something to offer that has not been taken today
static func waiting() -> int:
	return things(null).filter(func(t): return not t.off).size()

static func things(g: Game) -> Array:
	var out: Array = []
	for k in ["greenhouse", "tackleshop", "divingrig", "lensworks"]:
		if not G.moored(k):
			continue
		match k:
			"greenhouse":
				var cut_today := str(G.state.flower) != ""
				out.append({"k": k, "off": cut_today, "do": "Flowers", "cb": open_glass.bind(g), "says": "Today's bunch is cut: %s." % str(FLOWERS[G.state.flower].name).to_lower() if cut_today else "One bunch of marigolds is in bloom."})
			"tackleshop":
				var left := int(G.state.casts)
				out.append({"k": k, "off": left <= 0, "do": "Fish", "cb": g.open_fishing if g else Callable(), "says": "Nothing left to cast today." if left <= 0 else ("One cast left today." if left == 1 else "%d casts left today." % left)})
			"divingrig":
				var found := G.explored("town")
				out.append({"k": k, "off": bool(G.state.dived) or not found, "do": "Dive", "cb": dive.bind(g), "says": "Pell wants the Drowned Town found by boat first." if not found else ("The bell has been down once today." if bool(G.state.dived) else "Down to the Drowned Town, and the boat stays free.")})
			"lensworks":
				var n := int(G.state.lenses)
				var full := n >= GRINDS.size()
				out.append({"k": k, "off": full or not G.can_afford(GRINDS[mini(n, GRINDS.size() - 1)]), "do": "Lenses", "cb": open_lens.bind(g),
					"says": "That is as good as glass gets. Everything that burns, burns %d%% hotter." % roundi(G.LENS_K * n * 100.0) if full else "%d of %d grindings done. The next costs %d brass and %d sea glass." % [n, GRINDS.size(), GRINDS[n].brass, GRINDS[n].glass]})
	return out

static func open_harbour(g: Game) -> void:
	if g.busy or g.dir.phase != "day" or g.hud.has_dialog():
		return
	var v := g.hud.dialog("The Harbour", 760)
	for t in things(g):
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 16)
		h.add_child(UI.sprite_rect(t.k, Vector2(112, 92)))
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.alignment = BoxContainer.ALIGNMENT_CENTER
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.ink(YARDS[t.k].name, 22, "AlegreyaSans-Bold"))
		c.add_child(UI.ink(t.says, 18))
		h.add_child(c)
		var go: Callable = t.cb
		# the next page only opens once this one has gone
		var b := UI.button(t.do, func(): g.hud.close(v); g.get_tree().process_frame.connect(go, CONNECT_ONE_SHOT), not t.off, 140)
		b.disabled = t.off and t.k != "lensworks"
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(b)
		v.add_child(h)
	g.hud.button_row(v, [UI.button("Close", func(): g.hud.close(v))])

# a click on one of them
static func pick(g: Game, screen: Vector2) -> bool:
	for k in g.moorings:
		var n: Node3D = g.moorings[k]
		if g._sprite_rect(n.global_position, YARDS[k].tall, 0.52).has_point(screen):
			match k:
				"greenhouse": open_glass(g)
				"tackleshop": g.open_fishing()
				"divingrig": dive(g)
				"lensworks": open_lens(g)
			return true
	return false

static func open_glass(g: Game) -> void:
	if g.busy or g.dir.phase != "day" or g.hud.has_dialog():
		return
	if str(G.state.flower) != "":
		G.toast.emit("Today's flowers have been cut. There will be more in the morning.")
		return
	var v := g.hud.dialog("The Glasshouse", 700)
	v.add_child(g.hud.scene_image("glasshouse", 220))
	v.add_child(UI.ink("There is enough in bloom for one good bunch today. What is it for?", 20))
	for k in FLOWERS:
		var f: Dictionary = FLOWERS[k]
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.ink(f.name, 21, "AlegreyaSans-Bold"))
		c.add_child(UI.ink(f.desc if k != "market" else "+%d brass, now." % market_price(), 17))
		h.add_child(c)
		var id: String = k
		var b := UI.button("Cut them", func(): g.hud.close(v); cut(g, id), k == "door", 140)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(b)
		v.add_child(h)
	g.hud.button_row(v, [UI.button("Leave them", func(): g.hud.close(v))])

static func cut(g: Game, k: String) -> void:
	if str(G.state.flower) != "":
		return
	G.state.flower = k
	match k:
		"door":
			G.state.light = int(G.state.light_max) + WREATH
		"market":
			G.add("brass", market_price())
	Audio.sfx("gather")
	g.fx.puff(YARDS.greenhouse.at + Vector3(0, 2.2, 1.0), Color(1.0, 0.62, 0.15, 0.9), 14, 0.9)
	G.toast.emit(FLOWERS[k].said)
	G.changed.emit()
	g._update_actions()
	g.hud.refresh()

static func open_lens(g: Game) -> void:
	if g.busy or g.dir.phase != "day" or g.hud.has_dialog():
		return
	var n := int(G.state.lenses)
	var v := g.hud.dialog("The Lens Works", 700)
	v.add_child(g.hud.scene_image("lens_works", 220))
	if n >= GRINDS.size():
		v.add_child(UI.ink("\"That's as good as glass gets,\" she says, and holds one up, and you cannot see that she is holding anything. Everything that burns, burns %d%% hotter." % roundi(G.LENS_K * n * 100.0), 21))
	else:
		v.add_child(UI.ink(["\"Crystal's like bread,\" she says. \"You can't do it all in one go.\" The first grinding takes the milk out of it.",
			"The second grinding takes a week, or it would if anybody else were doing it. She has not blinked since Tuesday.",
			"\"One more,\" she says. \"And then nobody will ever do it better, and I can have my tea.\""][n], 21))
		v.add_child(UI.ink("Beacon Lamps, Prism Towers and the lighthouse beam burn 8%% hotter for each grinding. Done so far: %d of %d." % [n, GRINDS.size()], 18))
		var h := HBoxContainer.new()
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_theme_constant_override("separation", 18)
		h.add_child(UI.cost_row(GRINDS[n], 20, UI.INK))
		var b := UI.button("Grind the lenses", func(): g.hud.close(v); grind(g), true, 200)
		b.disabled = not G.can_afford(GRINDS[n])
		h.add_child(b)
		v.add_child(h)
	g.hud.button_row(v, [UI.button("Close", func(): g.hud.close(v))])

static func grind(g: Game) -> void:
	var n := int(G.state.lenses)
	if n >= GRINDS.size() or not G.spend(GRINDS[n]):
		return
	G.state.lenses = n + 1
	Audio.sfx("wake")
	g.fx.ring(YARDS.lensworks.at + Vector3(0, 1.5, 0), 5.0, Color(0.6, 1.0, 0.9, 1.0), 0.9)
	g.fx.sparks(YARDS.lensworks.at + Vector3(0, 2.6, 1.0), Color(0.7, 1.0, 0.95))
	G.toast.emit("Everything that burns now burns %d%% hotter." % roundi(G.LENS_K * (n + 1) * 100.0))
	g._update_actions()

static func dive(g: Game) -> void:
	if g.busy or g.dir.phase != "day" or g.hud.has_dialog():
		return
	if not G.explored("town"):
		G.toast.emit("Find the Drowned Town by boat first. Pell knows the way.")
		return
	if bool(G.state.dived):
		G.toast.emit("The bell has been down once today. Pell is letting it drip.")
		return
	G.state.dived = true
	g._boat_trip("town", false, true)
