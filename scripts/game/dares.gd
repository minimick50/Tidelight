class_name Dares
extends RefCounted
# Dark lanterns. From day 9 there are two offered on the page before every night (not on a calm one, or when something great is coming): hang one
# out, or both, and the night is worse in that way, and pays for it if it is won. Nobody has to. What they do is in the Director
# (dared); how many have been won is G.state.dares, and some of the Feats are for that.

const FROM := 9
# weight: how much harder it makes a night, and so how well it pays: about 0.35 and 2.4 times the part of the Light it costs, over forts of day 21, 56, 101
# and 112 (--test-lab … HERE and TL_DARE). The lanterns of "blackout" can be lit again, so it counts for half; what "noflare", "candle" and "hands" cost depends
# on who is playing, and is little if they know what they are doing.
const LIST := {
	"thick": {"name": "Thick Skins", "does": "Everything can take a quarter more.", "weight": 1.1},
	"many": {"name": "A Crowd", "does": "A fifth more of them come, big and small.", "weight": 1.15},
	"quick": {"name": "In a Hurry", "does": "They all walk and fly a sixth faster.", "weight": 0.7},
	"close": {"name": "No Pause", "does": "One wave comes straight after the other.", "weight": 0.8},
	"noflare": {"name": "Empty Box", "does": "There is not one flare in the lamp room.", "weight": 0.5},
	"candle": {"name": "One Candle", "does": "The Light starts at half.", "weight": 0.5},
	"hands": {"name": "Hands in Pockets", "does": "Nothing can be built, raised or sold until dawn.", "weight": 0.35},
	"friend": {"name": "An Old Friend", "does": "Somebody with a name comes back for another try, in the last wave.", "weight": 0.65},
	"fog": {"name": "Fog Bank", "does": "Thick sea fog: most defences reach a quarter less far.", "weight": 1.1},
	"ironshell": {"name": "Iron Shells", "does": "Everything that walks has harder armour.", "weight": 0.65},
	"blackout": {"name": "Lamp Out", "does": "The great lamp is dark all night, and the road lanterns have to be lit again.", "weight": 0.9},
}
const BOTH := 1.25               # what the two together pay, on top

static func open(d: int) -> bool:
	return d >= FROM and not G.is_calm(d) and not G.is_boss(d)

# two for that night, the same ones however often it is tried
static func offers(d: int) -> Array:
	if not open(d):
		return []
	var mods := Nights.mods(d)
	# (nor one that would spoil what the Keeper has asked for today)
	var ask := str(G.state.request.get("id", "")) if int(G.state.request.get("d", 0)) == d else ""
	var l: Array = LIST.keys().filter(func(k): return not k in mods and not (k == "friend" and _old(d).is_empty()) and not (k == "blackout" and "snuffers" in mods) and not (k == "noflare" and ask in ["flare", "no_flare"]))
	var rng := RandomNumberGenerator.new()
	rng.seed = d * 977 + 5
	var out: Array = []
	while out.size() < 2:
		var k: String = l[rng.randi() % l.size()]
		l.erase(k)
		out.append(k)
	return out

# the ones with names that have been seen off lately
static func _old(d: int) -> Array:
	var out: Array = []
	for q in range(maxi(1, d - 25), d):
		var n := Nights.named(q)
		if not n.is_empty() and str(n.name) in G.state.named:
			out.append(n)
	return out

static func friend(d: int) -> Dictionary:
	var l := _old(d)
	return {} if l.is_empty() else l[(d * 7) % l.size()]

static func pays(d: int, chosen: Array) -> Dictionary:
	var w := 0.0
	for k in chosen:
		w += float(LIST[k].weight)
	w *= BOTH if chosen.size() > 1 else 1.0
	return {"brass": int(round(w * (16.0 + 2.4 * minf(d, 120.0)))), "glass": int(round(w * (1.6 + d / 28.0)))}

# ---------- on the page before the night ----------
# chosen is filled in as they are clicked
static func show(v: VBoxContainer, d: int, chosen: Array, changed := Callable()) -> void:
	var l := offers(d)
	if l.is_empty():
		return
	var head := UI.ink("Hang out a dark lantern? It draws them. The night is worse, and worth more.", 18)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(head)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	v.add_child(row)
	var sum := UI.ink("", 18, "AlegreyaSans-Bold")
	sum.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var say := func():
		var p := pays(d, chosen)
		sum.text = "None tonight." if chosen.is_empty() else "If the night is won: +%d brass, +%d sea glass" % [int(p.brass), int(p.glass)]
		if changed.is_valid():
			changed.call()
	for k in l:
		row.add_child(_card(k, chosen, say))
	v.add_child(sum)
	say.call()

static func _card(k: String, chosen: Array, changed: Callable) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(344, 84)
	b.set_meta("dare", k)
	var h := HBoxContainer.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 12
	h.offset_right = -12
	h.add_theme_constant_override("separation", 10)
	b.add_child(h)
	var lamp := UI.icon("light", 34)
	lamp.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(lamp)
	var c := VBoxContainer.new()
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.add_theme_constant_override("separation", -3)
	h.add_child(c)
	var n := UI.label(LIST[k].name, 20, UI.PALE, "AlegreyaSans-Bold")
	c.add_child(n)
	var t := UI.label(LIST[k].does, 17, Color(0.84, 0.82, 0.92))
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.custom_minimum_size.x = 262
	t.add_theme_constant_override("line_spacing", -3)
	c.add_child(t)
	UI.see_through(h)
	var dress := func():
		var on := k in chosen
		for state in ["normal", "hover", "pressed"]:
			var s := StyleBoxFlat.new()
			s.bg_color = Color(0.24, 0.14, 0.40, 0.97) if on else (Color(0.16, 0.15, 0.24, 0.95) if state == "hover" else Color(0.10, 0.11, 0.17, 0.92))
			s.set_corner_radius_all(9)
			s.set_border_width_all(3 if on else 1)
			s.border_color = Color(0.72, 0.50, 1.0) if on else Color(0.42, 0.38, 0.52)
			b.add_theme_stylebox_override(state, s)
		lamp.modulate = Color(0.80, 0.55, 1.0) if on else Color(0.45, 0.42, 0.52)
	dress.call()
	b.pressed.connect(func():
		if k in chosen:
			chosen.erase(k)
			Audio.sfx("snuff", 0.6)
		else:
			chosen.append(k)
			Audio.sfx("light", 0.6, 0.7)
		dress.call()
		changed.call())
	return b

# ---------- out on the island ----------
# a violet light on either side of the lighthouse door, for each of them that hangs there tonight
static func hang(world: World, chosen: Array) -> void:
	for i in 2:
		var id := "dark_%d" % i
		var was := world.get_node_or_null(id)
		if was:
			was.name = "gone"
			was.queue_free()
		world.clear_light(id)
		if i >= chosen.size():
			continue
		var at := MapData.DOOR + Vector3(1.15 if i == 0 else -1.15, 0, 0.35)
		var n := Node3D.new()
		n.name = id
		n.position = at
		world.add_child(n)
		var post := ModelLib.make("lamppost")
		ModelLib.set_all(post, "glow_boost", 0.0)
		ModelLib.set_all(post, "tint", Color(0.55, 0.50, 0.66))
		n.add_child(post)
		var l: Node3D = post.find_child("light", true, false)
		var up := l.position if l else Vector3(0, 0.8, 0)
		var s := Sprite3D.new()
		s.texture = Fx.soft_tex()
		s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		s.shaded = false
		s.pixel_size = 0.016
		s.modulate = Color(0.70, 0.40, 1.0, 0.95)
		s.position = up
		n.add_child(s)
		world.set_light(id, at + up, 5.5, 2.6, Color(0.62, 0.32, 1.0))
