extends Node
# The hidden places, the maps, the seal and the sketchbook (Places, Puzzle).
#   godot --headless --path . -- --test-places            what is written down: does all of it exist?
#   godot --headless --path . -- --test-places=reef,wreck   goes back to these islands with the puzzle solved and a map in her pocket: digs up the
#   treasure with the same clicks a player has, sends the seal in, draws, opens the map, saves and loads
var main
var sh
var bad := 0

func _no(why: String) -> void:
	bad += 1
	print("   FAIL ", why)

func run(m, only: String) -> void:
	main = m
	if only == "":
		_written_down()
	else:
		sh = load("res://scripts/test/shooter.gd").new()
		sh.main = main
		add_child(sh)
		for lid in only.split(","):
			await _again(lid)
	print("PLACES ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)

func _written_down() -> void:
	var led := {}
	var ids := {}
	for lid in Levels.LIST:
		if not Places.WHAT.has(lid):
			_no("nothing hidden on " + lid)
			continue
		var w: Dictionary = Places.WHAT[lid]
		var d := Places.def(lid)
		if w.has("room") and not ModelLib.has("room_" + lid):
			_no("no room for " + lid)
		if (w.sights as Array).size() != 5:
			_no("%s has %d sights" % [lid, w.sights.size()])
		for s in w.sights:
			if ids.has(s[0]):
				_no("two sights called " + s[0])
			ids[s[0]] = true
			var t := Places.sketch(s[0])
			if t == null or t.get_width() < 200:
				_no("no drawing of " + s[0])
			if str(s[5]).length() > 175:
				_no("%s does not fit on its page (%d letters)" % [s[0], str(s[5]).length()])
		var names := {str(w.puzzle.id): true}
		for it in d.items:
			if it.has("id"):
				if names.has(it.id):
					_no("two things on %s are called %s" % [lid, it.id])
				names[it.id] = true
		var q: Dictionary = w.puzzle
		for k in q["keys"] + q.get("things", []) + ([q.hear] if q.has("hear") else []) + ([q.gate] if q.has("gate") else []) + [w.box] + w.get("props", []):
			var mn := str(k.get("model", "it_bottle"))
			if mn != "it_none" and not ModelLib.has(mn):
				_no("no model %s on %s" % [mn, lid])
		for a in w.get("room", {}).get("air", []):
			if Audio._load("sfx_%s.ogg" % a[0]) == null:
				_no("no sound %s on %s" % [a[0], lid])
		if q.has("sound") and Audio._load("sfx_%s.ogg" % q.sound) == null:
			_no("no sound %s on %s" % [q.sound, lid])
		for it in d.items:
			if it.has("note") and Journal.note_info(str(it.note)).is_empty():
				_no("no such note: " + str(it.note))
		if not Places.TREASURE.has(lid):
			_no("the map on %s leads nowhere" % lid)
			continue
		var tr: Dictionary = Places.TREASURE[lid]
		if led.has(tr.isle):
			_no("two crosses on " + str(tr.isle))
		led[tr.isle] = lid
		if tr.isle == lid:
			_no("the map on %s leads to itself" % lid)
		if not (tr.has("kit") or tr.has("light") or tr.has("loot")):
			_no("what is it good for? " + str(tr.what))
	var last := 0
	for p in Places.PRIZES:
		if int(p.n) <= last or int(p.n) > Places.all_sights():
			_no("a present for %d drawings" % int(p.n))
		last = int(p.n)
	print("   %d islands, %d sights, %d maps" % [Places.WHAT.size(), Places.all_sights(), led.size()])
	# the presents, counted out one drawing at a time
	G.start_new()
	var all: Array = []
	for lid in Levels.LIST:
		for s in Places.sights(lid):
			all.append([lid, s[0]])
	var trips := G.trips_per_day()
	for i in all.size():
		if not G.state.levels.has(all[i][0]):
			G.state.levels[all[i][0]] = {"done": [], "visits": 1}
		G.state.levels[all[i][0]].done.append(all[i][1])
		if Places.drawn() != i + 1:
			_no("%d drawings counted as %d" % [i + 1, Places.drawn()])
			break
		if i + 1 == 34 and G.trips_per_day() != trips or i + 1 == 35 and G.trips_per_day() != trips + 1:
			_no("the third trip does not come with drawing 35")

func _again(lid: String) -> void:
	var src := ""
	for s in Places.TREASURE:
		if Places.TREASURE[s].isle == lid:
			src = s
	sh.owns = [src]
	sh.extra = {lid: {"done": [str(Places.WHAT[lid].puzzle.id), lid + "_hid", "in_" + lid], "visits": 2}}
	await sh._isle(lid, 0)
	var ex = sh._ex()
	if ex == null:
		_no("no trip to " + lid)
		return
	# this is not about who walks about there
	for h in ex.hazards:
		h.queue_free()
	ex.hazards.clear()
	Engine.time_scale = 6.0
	if not ex.puzzle.solved:
		_no("the puzzle on %s has not stayed solved" % lid)
	if ex.items.any(func(q): return q.get("id", "") == lid + "_hid"):
		_no("the chest on %s is there again" % lid)
	# the cross
	var x: Array = ex.items.filter(func(q): return q.t == "xmark")
	if x.size() != 1:
		_no("%d crosses on %s" % [x.size(), lid])
	else:
		var before := [int(G.state.light_max), int(ex.bag.brass)]
		await _use(ex, x[0])
		if not Places.dug(src):
			ex.tday = 0.7
			await get_tree().create_timer(2.0).timeout
			await _use(ex, x[0])
		var t: Dictionary = Places.TREASURE[src]
		if not Places.dug(src):
			_no("could not dig up %s on %s, she is at %s: %s" % [t.what, lid, ex.girl.position, ex.ui.msg.text])
		elif t.has("kit") and not Places.kit(t.kit) or t.has("light") and int(G.state.light_max) != before[0] + int(t.light) or t.has("loot") and int(ex.bag.brass) < before[1] + int(t.loot.brass):
			_no("%s does nothing" % t.what)
	# the seal
	var sunk: Array = ex.items.filter(func(q): return q.t == "sunk")
	if sunk.is_empty() and not ex.under:
		print("   nothing for the seal to fetch on ", lid)
	elif not ex.under:
		await _use(ex, sunk[0])
		var g := 0
		while not ex.seal_job.is_empty() and g < 4000:
			await get_tree().physics_frame
			g += 1
		if ex.items.has(sunk[0]):
			_no("the seal did not bring anything on %s: it lies at %s, she is at %s, tide %.2f: %s" % [lid, sunk[0].node.position, ex.girl.position, ex.tide, ex.ui.msg.text])
		if not ex.seal.visible:
			_no("the seal is still under water on " + lid)
	# a drawing
	var sight: Array = ex.items.filter(func(q): return q.t == "sight" and not q.get("room", false))
	var n := Places.drawn()
	await _use(ex, sight[0])
	if Places.drawn() != n + 1:
		_no("could not draw %s: she is at %s" % [sight[0].id, ex.girl.position])
	# in, and out again
	var door: Array = ex.items.filter(func(q): return q.t == "door" and q.get("into", false))
	if door.is_empty():
		if not Places.WHAT[lid].get("room", {}).get("door", {"after": 1}).has("after"):
			_no("no way in on " + lid)
	else:
		await _use(ex, door[0])
		if not ex.in_room:
			# it may be under water at this time of day
			ex.tday = 0.05 if ex.tide_a < ex.tide_b else 0.75
			await get_tree().create_timer(3.0).timeout
			await _use(ex, door[0])
		if not ex.in_room:
			_no("could not go in on %s: door at %s, she is at %s, tide %.2f: %s" % [lid, door[0].node.position, ex.girl.position, ex.tide, ex.ui.msg.text])
		else:
			if ex.room_nodes.is_empty() == Places.WHAT[lid].has("room") or not ex.room_nodes.is_empty() and not ex.room_nodes[0].visible:
				_no("the room on %s cannot be seen" % lid)
			await _use(ex, ex.items.filter(func(q): return q.t == "door" and not q.get("into", false))[0])
			if ex.in_room:
				_no("could not come out on " + lid)
	# the map she holds
	Journal.open_isle(ex.game, lid)
	await sh._frames(4)
	var books: Array = ex.hud.dialog_layer.get_children().filter(func(c): return c is Journal)
	if books.is_empty():
		_no("M does not open the map on " + lid)
	else:
		var b: Journal = books[0]
		if not (_says(b, str(Levels.DEFS[lid].name))):
			_no("M opens the wrong page on " + lid)
		b.free()
		get_tree().paused = false
	# and it is all still so after saving
	G.save_point("dawn")
	var was := [Places.drawn(), Places.maps().size(), Places.dug(src)]
	G.load_save(G.latest_save())
	if was != [Places.drawn(), Places.maps().size(), Places.dug(src)]:
		_no("saving %s lost something: %s" % [lid, was])
	Engine.time_scale = 1.0
	print("   ", lid, " ok" if bad == 0 else " (see above)")

func _says(n: Node, what: String) -> bool:
	for l in n.find_children("*", "Label", true, false):
		if (l as Label).text == what:
			return true
	return false

func _use(ex, it: Dictionary) -> void:
	ex.hud.close_dialogs()
	var p: Vector3 = (it.node as Node3D).position
	if Vector2(p.x - ex.girl.position.x, p.z - ex.girl.position.z).length() < Expedition.reach(it):
		ex.interact(it)
	else:
		ex.go_to(p, it)
	var g := 0
	while g < 2400 and (g < 5 or not ex.path.is_empty() or not ex.action.is_empty() or ex.busy):
		await get_tree().physics_frame
		g += 1
	await sh._frames(3)
	ex.hud.close_dialogs()
	await sh._frames(2)
