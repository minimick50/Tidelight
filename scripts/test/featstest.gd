extends Node
# Feats, paint and the speed counter:   --test-feats[=a saved game]
# Is every feat paid for once, can each be reached at all, does paint stay on when it is bought and come off when it was only looked at,
# and does all of it get through a save and a load?

var main
var bad := 0

func ok(what: String, yes: bool, more := "") -> void:
	if not yes:
		bad += 1
	print("   ", "ok  " if yes else "FAIL", " ", what, "  ", more)

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func run(m) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(12, true)
	await sh._begin()
	var g: Game = main.game
	while g.busy or g.hud.has_dialog():
		g.hud.close_dialogs()
		await _wait(0.2)
	_count()
	_most()
	await _paint(g)
	await _keeps(g)
	await _counter()
	print("FEATS ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)

func _count() -> void:
	print("feats")
	G.start_new()
	ok("nothing to be proud of on day 1", Feats.check().is_empty(), str(Feats.LIST.keys().filter(func(id): return Feats.have(id) > 0)))
	for id in Feats.LIST:
		var q: Dictionary = Feats.LIST[id]
		for s in 3:
			var t := Feats.goal(id, s)
			if "%" in t or t.length() < 8 or q.at.size() != 3 or (s > 0 and q.at[s] <= q.at[s - 1]):
				ok(id, false, t)
		if not Journal.ART.has(q.icon):
			ok(id + " has a picture", false, q.icon)
	G.state.dares = 9
	var l := Feats.check()
	ok("two steps at once are both paid", l == [["dares", 0], ["dares", 1]] and int(G.state.glass) == Feats.PAY[0] + Feats.PAY[1], str(l))
	ok("with a colour", Paint.owned("tower_dusk") and not Paint.owned("tower_gold"), str(Feats.told(l)))
	ok("and only once", Feats.check().is_empty() and int(G.state.glass) == Feats.PAY[0] + Feats.PAY[1])

# is there enough of everything in the game to get to the third step?
func _most() -> void:
	var most := {"rooms": Places.WHAT.size(), "drawn": Places.all_sights(), "dug": Places.TREASURE.size(), "relics": Levels.RELICS.size(), "wake": Levels.RELICS.size(), "isles": Levels.LIST.size(),
		"letters": Levels.NOTES.size() + Flotsam.LETTERS.size(), "pets": G.PETS.size(), "fish": Catch.FISH.size(), "kinds": G.TOWERS.size(), "stand": MapData.PADS.size(), "masters": MapData.PADS.size(),
		"named": Nights.NAMED.size(), "great": range(1, 121).filter(func(d): return G.is_boss(d)).size()}
	for id in most:
		if int(most[id]) < int(Feats.LIST[id].at[2]):
			ok(id + " can be done", false, "%d of %d" % [most[id], Feats.LIST[id].at[2]])
	ok("there is enough of everything", true, str(most))

func _tower(g: Game) -> Color:
	var mi: MeshInstance3D = g.world.lighthouse.node.find_children("*", "MeshInstance3D", true, false)[0]
	return mi.get_instance_shader_parameter("paint_a")

func _press(g: Game, what) -> bool:
	for b in g.hud.dialog_layer.find_children("*", "Button", true, false):
		if not b.is_queued_for_deletion() and b.is_visible_in_tree() and not b.disabled and (b.text == str(what) or (b is Paint.Pot and b.id == str(what))):
			b.pressed.emit()
			return true
	return false

func _paint(g: Game) -> void:
	print("paint")
	G.start_new()
	G.state.glass = 30
	for what in Paint.WHAT:
		for id in Paint.WHAT[what].coats:
			var c: Dictionary = Paint.WHAT[what].coats[id]
			if c.has("feat") and not Feats.LIST[c.feat].get("paint", {}).values().has(id):
				ok(id + " can be won", false)
			Paint.lay(g, what, id)
	Paint.lay_all(g)
	ok("bare to begin with", _tower(g).a == 0.0)
	Paint.open(g)
	await _wait(0.1)
	_press(g, "tower_navy")
	ok("it can be looked at", _tower(g).a > 0.9 and Paint.now("tower") == "tower_0")
	_press(g, "tower_wound")
	ok("what is too dear cannot be bought", not _press(g, "Buy it"))
	_press(g, "tower_gold")
	ok("nor what is only won", not _press(g, "Buy it"))
	_press(g, "tower_navy")
	_press(g, "Done")
	await _wait(0.1)
	ok("only looked at: bare again", _tower(g).a == 0.0 and not g.hud.has_dialog() and int(G.state.glass) == 30)
	Paint.open(g)
	await _wait(0.1)
	_press(g, "tower_navy")
	ok("bought", _press(g, "Buy it") and int(G.state.glass) == 5 and Paint.now("tower") == "tower_navy")
	_press(g, "sail_rose")
	var e := InputEventKey.new()
	e.keycode = KEY_ESCAPE
	e.pressed = true
	Input.parse_input_event(e)
	await _wait(0.2)
	ok("Esc is Done", not g.hud.has_dialog() and _tower(g).a > 0.9 and Paint.now("sail") == "sail_0")
	g._raise_lighthouse(2)
	ok("a new lamp room keeps the colour", _tower(g).a > 0.9)

func _keeps(g: Game) -> void:
	print("saving")
	G.state.did.early = 7
	Feats.check()
	var feats := str(G.state.feats.keys())
	G.save_point("featstest")
	var file: String = ""
	for s in G.list_saves():
		if "featstest" in str(s.file) or str(s.kind) == "featstest":
			file = s.file
	ok("a save is there", file != "")
	G.start_new()
	ok("it loads", G.load_save(file) and Paint.now("tower") == "tower_navy" and Paint.owned("tower_navy") and str(G.state.feats.keys()) == feats and Feats.check().is_empty())
	DirAccess.remove_absolute(ProjectSettings.globalize_path(G.SAVE_DIR + file))
	# one from before any of this
	var old: Dictionary = G.state.duplicate(true)
	for k in ["paint", "feats", "did", "dares"]:
		old.erase(k)
	old.kills = 700.0
	var f := FileAccess.open(G.SAVE_DIR + "old_feats.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(old))
	f.close()
	ok("so does an older one", G.load_save("old_feats.json") and Paint.now("tower") == "tower_0" and int(G.state.dares) == 0)
	ok("  and it gets what it has earned", ["sent", 0] in Feats.check())
	DirAccess.remove_absolute(ProjectSettings.globalize_path(G.SAVE_DIR + "old_feats.json"))
	Paint.lay_all(g)

func _counter() -> void:
	print("the speed counter")
	var was: bool = G.settings.speed
	G.settings.speed = true
	main.apply_speed()
	await _wait(0.8)
	var s: Speed = main.get_node("speed")
	ok("it counts", s.said.text.contains("frames a second") and not s.said.text.begins_with("0 "), s.said.text)
	G.settings.speed = false
	main.apply_speed()
	await _wait(0.1)
	ok("and goes away", not main.has_node("speed") and not is_instance_valid(s))
	G.settings.speed = was
