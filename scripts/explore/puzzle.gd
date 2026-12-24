class_name Puzzle
extends RefCounted
# The puzzles in the hidden places. One of these runs whatever is written under "puzzle" in Places.WHAT:
#   tune    keys play a note each (pitch); play them in the order given. hear = something that plays it to her. lit = they are candles and stay lit
#   face    keys are turned a step at a time (turns to the full circle), until they are the way it says in want. drum = wheels with pictures on
#   pump    each key is worked once, for a while; water goes down in the room, or the chest comes up out of the floor (lift)
#   post    two plates: the seal on one, she on the other. gate = what goes up
#   bring   things are carried to keys, one at a time; what a thing fits is the key of the place it goes to
#   lever   keys are on or off; want says which
#   weigh   things with a weight (w) go into one pan until it comes to want
# Positions are from the middle of the room, except those of things that do not say "room": those lie about outside.

const TURN := {"pz_lever": ["x", -38.0, 38.0], "pz_valve": ["z", 0.0, 90.0]}

var ex
var q: Dictionary
var id := ""
var solved := false
var keys: Array = []            # items she can use
var things: Array = []          # items she can carry
var at := 0                     # how far along a tune is
var wrongs := 0
var playing := false
var plate_t := 0.0
var told := 0.0
var sheet: MeshInstance3D       # the water that is pumped out
var gate: Node3D
var pan: Array = []             # what is in the scales
var spin: Array = []
var rays: Array = []

func _init(expedition, def: Dictionary) -> void:
	ex = expedition
	q = def
	id = str(q.id)

func spot(p: Vector2) -> Vector2:
	return Places.ROOM + p

func build() -> void:
	solved = id in ex.st.get("done", [])
	var n := 0
	for k in q["keys"]:
		var e: Dictionary = k.duplicate()
		e["t"] = "part"
		e["p"] = spot(k.p)
		e["room"] = true
		e["role"] = "key"
		e["n"] = n
		e["verb"] = q.get("verb", "Use")
		if k.has("up"):
			e["y"] = Places.FLOOR + float(k.up)
		if q.k == "bring" or q.k == "weigh":
			e["have"] = 0
		keys.append(e)
		ex._spawn(e)
		_stand(e)
		n += 1
	if q.has("hear"):
		var h: Dictionary = q.hear.duplicate()
		h["t"] = "part"
		h["p"] = spot(q.hear.p)
		h["room"] = true
		h["role"] = "hear"
		h["n"] = -1
		if h.has("up"):
			h["y"] = Places.FLOOR + float(h.up)
		ex._spawn(h)
		_stand(h)
		keys.append(h)
	for k in q.get("things", []):
		var e: Dictionary = k.duplicate()
		e["t"] = "part"
		e["p"] = spot(k.p) if k.get("room", false) else k.p
		e["role"] = "thing"
		e["n"] = things.size()
		e["verb"] = "Pick up the " + str(q.name) + (" (%d)" % int(k.w) if k.has("w") else "")
		things.append(e)
		if not solved:
			ex._spawn(e)
			_stand(e)
	if q.has("water"):
		sheet = _water(float(q.water))
	if q.has("gate"):
		gate = ModelLib.make(str(q.gate.model))
		var gp := spot(q.gate.p)
		gate.position = Vector3(gp.x, Places.FLOOR, gp.y)
		ex.add_child(gate)
	if Places.WHAT[ex.id].get("room", {}).has("wet"):
		var film := _water(float(Places.WHAT[ex.id].room.wet))
		((film.get_child(0) as MeshInstance3D).material_override as StandardMaterial3D).albedo_color = Color(0.06, 0.42, 0.44, 0.42)
	_rays()
	if q.has("lift") and not solved and _box() != null:
		_box().node.position.y = Places.FLOOR - float(q.lift)
	if solved:
		_as_solved()

func _stand(e: Dictionary) -> void:
	var m = e.get("model")
	if m is Node3D:
		(m as Node3D).rotation = Vector3.ZERO
		(m as Node3D).scale = Vector3.ONE * float(e.get("s", 1.0))
	if e.role == "key":
		var i := int(e.n)
		match str(q.k):
			"face":
				e["dir"] = int(q.start[i]) if not solved else int(q.want[0][i])
				_turn(e, true)
			"lever":
				e["on"] = bool(q.start[i]) if not solved else bool(q.want[i])
				_throw(e, true)
				if q.has("labels"):
					e["verb"] = str(q.verb) + ": " + str(q.labels[i])
			"tune":
				if q.get("lit", false):
					_flame(e, solved)

func _part(e: Dictionary, name: String) -> Node3D:
	var m = e.get("model")
	return (m as Node3D).find_child(name, true, false) as Node3D if m is Node3D else null

func _place(e: Dictionary) -> Vector3:
	return (e.node as Node3D).position

# ---------- using things ----------
func use(it: Dictionary) -> void:
	if it.role == "thing":
		_lift(it)
		return
	if solved:
		# the ones that sound can be played for as long as she likes
		if it.role == "key" and not playing:
			_sound(it)
		return
	if it.role == "hear":
		_play_it()
		return
	match str(q.k):
		"tune":
			_note(it)
		"face":
			it["dir"] = (int(it.dir) + 1) % int(q.turns)
			_turn(it, false)
			Audio.sfx(str(q.get("sound", "creak")), 0.7)
			if q.has("names"):
				ex.ui.say(str(q.show) % str(q.names[int(it.dir)]), 2.0)
			_rays()
			for w in q.want:
				var ok := true
				for e in keys:
					ok = ok and int(e.dir) == int(w[int(e.n)])
				if ok:
					solve(0.7)
					return
			if str(q.get("step", "")) != "" and int(it.dir) == int(q.want[0][int(it.n)]):
				ex.ui.say(str(q.step), 2.0)
		"lever":
			it["on"] = not bool(it.on)
			_throw(it, false)
			Audio.sfx(str(q.get("sound", "creak")), 0.7)
			ex.ui.say(str(q.on) if it.on else str(q.off), 1.6)
			for e in keys:
				if bool(e.on) != bool(q.want[int(e.n)]):
					return
			solve(0.7)
		"pump":
			if it.get("did", false):
				ex.ui.say("This one has done its bit.", 2.0)
				return
			ex._begin(it, float(q.dur), str(q.doing))
		"post":
			_post(it)
		"bring":
			_bring(it)
		"weigh":
			_weigh(it)

# the end of something that took a while
func did(it: Dictionary) -> void:
	if q.k != "pump" or solved:
		return
	it["did"] = true
	it["verb"] = "Done"
	var n := keys.filter(func(e): return e.get("did", false)).size()
	var k := float(n) / keys.size()
	if sheet:
		var low := Places.FLOOR - 0.12
		var tw: Tween = ex.create_tween()
		tw.tween_property(sheet, "position:y", lerpf(Places.FLOOR + float(q.water), low, k), 1.4).set_trans(Tween.TRANS_SINE)
		Audio.sfx("tide", 0.7)
	if q.has("lift"):
		var bx = _box()
		if bx != null:
			ex.create_tween().tween_property(bx.node, "position:y", Places.FLOOR - float(q.lift) * (1.0 - k), 1.0).set_trans(Tween.TRANS_SINE)
		Audio.sfx("clatter", 0.5)
	if n == keys.size():
		solve(1.2)
	else:
		ex.ui.say(str(q.step[n - 1]), 3.0)

func _box():
	for e in ex.items:
		if e.get("id", "") == str(ex.id) + "_hid":
			return e
	return null

# ---------- tunes ----------
func _note(it: Dictionary) -> void:
	if playing:
		return
	_sound(it)
	if q.get("lit", false):
		if it.get("lit_up", false):
			return
		_flame(it, true)
		ex.ui.say(str(it.name), 1.6)
	if int(it.n) == int(q.order[at]):
		at += 1
		if at >= (q.order as Array).size():
			solve(0.7)
		return
	wrongs += 1
	at = 1 if int(it.n) == int(q.order[0]) and not q.get("lit", false) else 0
	if at == 0:
		_wrong()

func _wrong() -> void:
	playing = true
	await ex.get_tree().create_timer(0.5).timeout
	if not is_instance_valid(ex) or solved:
		return
	Audio.sfx("snuff", 0.6)
	if q.get("lit", false):
		for e in keys:
			_flame(e, false)
	ex.ui.say(str(q.wrong), 3.0)
	playing = false
	_nudge()

func _sound(it: Dictionary, k := 1.0) -> void:
	Audio.sfx(str(q.sound), 0.9 * k, float(q.pitch[int(it.n)]))
	var p := _place(it)
	ex.fx.ring(p + Vector3(0, 0.25, 0), 1.3, Color(1.0, 0.86, 0.5, 0.9), 0.6)
	ex.flash_light(p + Vector3(0, 1.1, 0.4), 4.0, 3.0, Color(1.0, 0.82, 0.5), 0.5)
	var m = it.get("model")
	if m is Node3D:
		var s := Vector3.ONE * float(it.get("s", 1.0))
		(m as Node3D).scale = s * 1.12
		ex.create_tween().tween_property(m, "scale", s, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _play_it() -> void:
	if playing:
		return
	playing = true
	at = 0
	Audio.sfx("page", 0.5)
	await ex.get_tree().create_timer(0.35).timeout
	for i in q.order:
		if not is_instance_valid(ex) or ex.ended:
			return
		_sound(keys[int(i)], 0.85)
		await ex.get_tree().create_timer(0.62).timeout
	if is_instance_valid(ex):
		ex.ui.say(str(q.heard), 3.5)
	playing = false

func _flame(e: Dictionary, on: bool) -> void:
	e["lit_up"] = on
	var f := _part(e, "flame")
	if f:
		f.visible = on
	var l: OmniLight3D = e.get("glow")
	if l == null:
		l = OmniLight3D.new()
		l.light_color = Color(1.0, 0.74, 0.42)
		l.omni_range = 4.5
		l.position = Vector3(0, 1.7, 0.3)
		(e.node as Node3D).add_child(l)
		e["glow"] = l
	l.light_energy = 1.6 if on else 0.0

# ---------- turning and pulling ----------
func _turn(e: Dictionary, instant: bool) -> void:
	var step := TAU / float(q.turns)
	var node: Node3D = _part(e, "drum") if q.get("drum", false) else e.get("model")
	if node == null:
		return
	var axis := "rotation:x" if q.get("drum", false) else "rotation:y"
	var to := deg_to_rad(float(q.get("base", 0.0))) + step * int(e.dir)
	if instant:
		if q.get("drum", false):
			node.rotation.x = to
		else:
			node.rotation.y = to
		return
	var now: float = node.rotation.x if q.get("drum", false) else node.rotation.y
	while to < now - 0.01:
		to += TAU
	ex.create_tween().tween_property(node, axis, to, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _throw(e: Dictionary, instant: bool) -> void:
	var how: Array = TURN.get(str(q["keys"][int(e.n)].model), ["x", -38.0, 38.0])
	var arm := _part(e, "arm")
	if arm == null:
		return
	var to := deg_to_rad(float(how[1]) if e.on else float(how[2]))
	if instant:
		arm.rotation[how[0]] = to
	else:
		ex.create_tween().tween_property(arm, "rotation:" + str(how[0]), to, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

# the light that the stone keepers hold out to one another
func _rays() -> void:
	for r in rays:
		if is_instance_valid(r):
			r.queue_free()
	rays.clear()
	if not q.get("rays", false):
		return
	for e in keys:
		var a := _place(e) + Vector3(0, 1.16, 0)
		var y := TAU / float(q.turns) * int(e.dir) + deg_to_rad(float(q.base))
		var d := Vector3(sin(y), 0, cos(y))
		var far := 1.1
		for o in keys:
			if o != e:
				var v := _place(o) + Vector3(0, 1.16, 0) - a
				if v.normalized().dot(d) > 0.96:
					far = v.length()
		var m := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.028
		c.bottom_radius = 0.028
		c.height = far
		c.radial_segments = 6
		m.mesh = c
		m.material_override = Fx.glow_mat(Color(1.0, 0.82, 0.48), 2.0 if far > 1.5 else 1.0)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = a + d * far * 0.5
		m.rotation = Vector3(PI * 0.5, y, 0)
		ex.add_child(m)
		rays.append(m)

# ---------- the seal and the plates ----------
func _post(it: Dictionary) -> void:
	var p := _place(it)
	if ex.seal_post != null and (ex.seal_post as Vector3).distance_to(p) < 0.5:
		ex.seal_post = null
		for e in keys:
			e["verb"] = str(q.verb)
		ex.ui.say("Come on, then.", 1.6)
		return
	if ex.seal_post != null:
		# the seal is on the other one, so this one is hers
		ex.go_to(p)
		return
	if not ex.seal_job.is_empty():
		ex.ui.say("He is busy.", 1.6)
		return
	for e in keys:
		e["verb"] = "Stand on it"
	ex.seal_post = p
	it["verb"] = str(q.off)
	Audio.sfx("seal", 0.7)
	ex.ui.say("Stay. Good. Stay there.", 2.0)

func _plates(delta: float) -> void:
	var down := 0
	if ex.seal_post == null:
		for e in keys:
			e["verb"] = str(q.verb)
	for e in keys:
		var p := _place(e)
		var by_seal: bool = ex.seal_post != null and (ex.seal_post as Vector3).distance_to(p) < 0.5 and Vector2(ex.seal.position.x - p.x, ex.seal.position.z - p.z).length() < 0.7
		var by_girl := Vector2(ex.girl.position.x - p.x, ex.girl.position.z - p.z).length() < 0.75
		var on := by_seal or by_girl
		if on != bool(e.get("down", false)):
			e["down"] = on
			var top := _part(e, "top")
			if top:
				if not top.has_meta("up"):
					top.set_meta("up", top.position.y)
				ex.create_tween().tween_property(top, "position:y", float(top.get_meta("up")) - (0.07 if on else 0.0), 0.2)
			Audio.sfx("stone", 0.45 if on else 0.25)
			if on and by_seal and not by_girl:
				ex.ui.say(str(q.one), 3.5)
			elif on and told <= 0.0 and ex.seal_post == null:
				told = 7.0
				ex.ui.say(str(q.feel), 3.5)
		if on:
			down += 1
	plate_t = plate_t + delta if down == keys.size() else 0.0
	if plate_t > 0.45:
		solve(0.0)

# ---------- carrying ----------
func _lift(it: Dictionary) -> void:
	if ex.carrying != null:
		put_down()
	ex.carrying = it
	it["held"] = true
	(it.label as Label3D).visible = false
	Audio.sfx("gather", 0.6)
	if q.has("take"):
		ex.ui.say(str(q.take) % int(it.w) if str(q.take).contains("%d") else str(q.take), 3.0)

func put_down() -> void:
	var it = ex.carrying
	if it == null:
		return
	ex.carrying = null
	it["held"] = false
	it["room"] = ex.in_room
	var fwd := Vector3(sin(ex.girl.yaw), 0, cos(ex.girl.yaw)) * 0.7
	var p: Vector3 = ex.girl.position + fwd
	if not ex.can_stand(p):
		p = ex.girl.position
	p.y = ex.height_at(p.x, p.z)
	(it.node as Node3D).position = p
	Audio.sfx("thud", 0.3)

func _bring(it: Dictionary) -> void:
	if int(it.have) >= int(it.get("many", 1)):
		ex.ui.say("That one is back where it belongs.", 2.0)
		return
	if ex.carrying == null:
		ex.ui.say(str(it.get("label", q.empty)), 5.0 if it.has("label") else 3.5)
		return
	var c: Dictionary = ex.carrying
	if str(c.fits) != str(it.key):
		ex.ui.say(str(q.bad), 3.5)
		Audio.sfx("clatter", 0.35)
		wrongs += 1
		_nudge()
		return
	ex.carrying = null
	it["have"] = int(it.have) + 1
	_settle(c, it)
	var n := 0
	var all := 0
	for k in keys:
		n += int(k.have)
		all += int(k.get("many", 1))
	Audio.sfx("thud", 0.4)
	ex.fx.sparks(_place(it) + Vector3(0, 0.9, 0), Color(1.0, 0.85, 0.5))
	if q.has("fire"):
		_fire(float(n) / all)
	if n >= all:
		solve(0.7)
	else:
		ex.ui.say(str(q.step[n - 1]), 3.0)

# a thing in its place
func _settle(c: Dictionary, k: Dictionary) -> void:
	c["held"] = true
	c["placed"] = true
	ex.items.erase(c)
	var n: Node3D = c.node
	if str(q["keys"][int(k.n)].model) == "it_none":
		n.visible = false
		return
	var top := 0.0
	var fwd := 0.0
	match str(q["keys"][int(k.n)].model):
		"so_nest":
			top = 0.30
		"so_plinth":
			top = 0.98
		"so_axle":
			top = 1.05
			fwd = 0.16
			(c.model as Node3D).rotation = Vector3(PI * 0.5, 0, 0)
			spin.append([c.model, 1.0 / float(c.get("s", 1.0)) * (1.0 if int(k.n) % 2 == 0 else -1.0)])
	n.position = _place(k) + Vector3(0, top, fwd)

func _fire(k: float) -> void:
	var l: OmniLight3D = null
	if ex.has_node("stove"):
		l = ex.get_node("stove")
	else:
		l = OmniLight3D.new()
		l.name = "stove"
		l.light_color = Color(1.0, 0.66, 0.30)
		var f: Vector3 = q.fire
		l.position = Vector3(Places.ROOM.x + f.x, Places.FLOOR + f.y, Places.ROOM.y + f.z + 0.5)
		ex.add_child(l)
	l.omni_range = 3.0 + 6.0 * k
	l.light_energy = 3.4 * k
	# what can be seen of it through the door of the stove
	var glow: MeshInstance3D = ex.get_node_or_null("embers")
	if glow == null:
		glow = MeshInstance3D.new()
		glow.name = "embers"
		var b := SphereMesh.new()
		b.radius = 0.17
		b.height = 0.30
		glow.mesh = b
		glow.material_override = Fx.glow_mat(Color(1.0, 0.58, 0.22), 4.0)
		glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		glow.position = Vector3(Places.ROOM.x + q.fire.x + 0.03, Places.FLOOR + 0.46, Places.ROOM.y + q.fire.z - 0.13)
		ex.add_child(glow)
	glow.scale = Vector3(0.9, 0.9, 0.5) * (0.4 + 0.6 * k)

# ---------- the scales ----------
func _weigh(it: Dictionary) -> void:
	if ex.carrying == null:
		if pan.is_empty():
			ex.ui.say(str(q.empty), 3.0)
			return
		var last: Dictionary = pan.pop_back()
		last["placed"] = false
		ex.items.append(last)
		_lift(last)
	else:
		var c: Dictionary = ex.carrying
		ex.carrying = null
		c["held"] = true
		c["placed"] = true
		ex.items.erase(c)
		pan.append(c)
		Audio.sfx("thud", 0.4)
	var sum := 0
	for c in pan:
		sum += int(c.w)
	_tilt(it, sum)
	if sum == int(q.want):
		solve(1.0)
	elif not pan.is_empty() and ex.carrying == null:
		ex.ui.say((str(q.light) if sum < int(q.want) else str(q.heavy)) % sum, 3.0)
	it["verb"] = str(q.verb) if pan.is_empty() or ex.carrying != null else str(q.off)

# down on the left is the iron pear, on the right is what she puts in
func _tilt(it: Dictionary, sum: int, instant := false) -> void:
	var beam := _part(it, "beam")
	if beam == null:
		return
	var a := clampf(float(int(q.want) - sum) / float(q.want), -1.0, 1.0) * 0.30
	if instant:
		beam.rotation.z = a
	else:
		ex.create_tween().tween_property(beam, "rotation:z", a, 0.8).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)

func _hang(delta: float) -> void:
	var it: Dictionary = keys[0]
	var beam := _part(it, "beam")
	if beam == null:
		return
	for nm in ["pan_l", "pan_r"]:
		var p := _part(it, nm)
		if p:
			p.rotation.z = -beam.rotation.z
	var pr := _part(it, "pan_r")
	if pr == null:
		return
	for i in pan.size():
		var a := TAU * i / 3.0 + 0.6
		var to: Vector3 = ex.to_local(pr.global_transform * Vector3(cos(a) * 0.20 * mini(pan.size() - 1, 1), -1.02, sin(a) * 0.20 * mini(pan.size() - 1, 1)))
		var n: Node3D = pan[i].node
		n.position = n.position.lerp(to, 1.0 - exp(-14.0 * delta))

# ---------- the end of it ----------
func solve(wait: float) -> void:
	if solved:
		return
	solved = true
	if wait > 0.0:
		await ex.get_tree().create_timer(wait).timeout
		if not is_instance_valid(ex):
			return
	if ex.seal_post != null:
		ex.seal_post = null
	ex._mark({"id": id})
	Audio.sfx("reveal")
	if gate:
		Audio.sfx("clatter", 0.6)
		ex.create_tween().tween_property(gate, "position:y", Places.FLOOR + float(q.gate.up), 1.6).set_trans(Tween.TRANS_SINE)
	_rays()
	_leave_be()
	var bx = _box()
	if bx != null:
		var p := _place(bx)
		ex.fx.sparks(p + Vector3(0, 1.0, 0), Color(1.0, 0.86, 0.5))
		ex.flash_light(p + Vector3(0, 1.4, 0), 8.0, 5.0, Color(1.0, 0.8, 0.5), 1.4)
		ex.fx.ring(p + Vector3(0, 0.1, 0), 2.2, Color(1.0, 0.86, 0.5, 0.9), 1.0)
	if q.k == "tune" and not q.get("lit", false):
		_again()
	ex.ui.add_find("Worked it out", UI.GOLD)
	ex.girl.set_sprite("girl_cheer")
	ex.seal.set_sprite("seal_cheer")
	ex.get_tree().create_timer(1.6).timeout.connect(func():
		if is_instance_valid(ex) and not ex.ended:
			if ex.action.is_empty():
				ex.girl.set_sprite("girl")
			ex.seal.set_sprite("seal_34"))
	ex.ui.say(str(q.done), 5.0)

# nothing more to be done with any of it, except to play on what sounds
func _leave_be() -> void:
	if q.k == "tune" and not q.get("lit", false):
		return
	for e in keys + things:
		ex.items.erase(e)
		if e.has("label"):
			(e.label as Label3D).visible = false
		if ex.prompt_item != null and is_same(ex.prompt_item, e):
			ex.prompt_item = null

func _again() -> void:
	for i in 3:
		await ex.get_tree().create_timer(0.22).timeout
		if not is_instance_valid(ex) or ex.ended:
			return
		Audio.sfx(str(q.sound), 0.6, float(q.pitch[(i * 2) % (q.pitch as Array).size()]))

# how it looks when she comes back another day
func _as_solved() -> void:
	_leave_be()
	if sheet:
		sheet.position.y = Places.FLOOR - 0.12
	if gate:
		gate.position.y = Places.FLOOR + float(q.gate.up)
	_rays()
	if q.k == "bring":
		for t in things:
			var k = null
			for e in keys:
				if str(e.key) == str(t.fits) and int(e.have) < int(e.get("many", 1)):
					k = e
					break
			if k == null:
				continue
			k["have"] = int(k.have) + 1
			ex._spawn(t)
			_stand(t)
			_settle(t, k)
		if q.has("fire"):
			_fire(1.0)
	if q.k == "weigh":
		var left := int(q.want)
		for t in things:
			if int(t.w) == 3 or int(t.w) == 4:
				ex._spawn(t)
				_stand(t)
				ex.items.erase(t)
				t["held"] = true
				pan.append(t)
				left -= int(t.w)
		_tilt(keys[0], int(q.want) - left, true)

func _water(h: float) -> MeshInstance3D:
	# a block of it, so that it has a front where the room is cut open. m is the top of the water
	var m := MeshInstance3D.new()
	var body := MeshInstance3D.new()
	var pm := BoxMesh.new()
	var s: Vector2 = Places.WHAT[ex.id].room.size
	pm.size = Vector3(s.x * 2.0 - 0.1, maxf(h, 0.02), s.y * 2.0 - 0.1)
	body.mesh = pm
	body.position.y = -pm.size.y * 0.5
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.add_child(body)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.04, 0.24, 0.27, 0.78)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.roughness = 0.12
	mat.metallic_specular = 0.7
	mat.emission_enabled = true
	mat.emission = Color(0.02, 0.10, 0.11)
	body.material_override = mat
	m.position = Vector3(Places.ROOM.x, Places.FLOOR + h, Places.ROOM.y)
	ex.add_child(m)
	return m

# what she carries goes where she is seen to be
func carry() -> void:
	if ex.carrying != null:
		var n: Node3D = ex.carrying.node
		n.position = ex.girl.seen() + Vector3(sin(ex.girl.yaw), 0, cos(ex.girl.yaw)) * 0.42 + Vector3(0, 0.62, 0)
		n.rotation.y = ex.girl.yaw

func tick(delta: float) -> void:
	told = maxf(0.0, told - delta)
	if q.k == "pump" and not ex.action.is_empty() and ex.action.it.get("t", "") == "part":
		var arm := _part(ex.action.it, "arm")
		if arm:
			if q.has("lift"):
				arm.rotation.x = ex.action.t * 7.0
			else:
				arm.rotation.x = sin(ex.action.t * 7.5) * 0.45
	if solved and q.get("spin", false):
		for s in spin:
			(s[0] as Node3D).rotate_object_local(Vector3.UP, delta * 1.3 * float(s[1]))
	if not ex.in_room:
		return
	if q.k == "post" and not solved:
		_plates(delta)
	elif q.k == "weigh":
		_hang(delta)

# when she has got it wrong a few times, the seal has an idea
func _nudge() -> void:
	if wrongs < 3 or wrongs % 2 == 0:
		return
	var n = next()
	if n == null or n.has("stand"):
		return
	ex.fx.text(ex.seal.position + Vector3(0, 1.3, 0), "!", Color(1.0, 0.95, 0.7), 30)
	ex.fx.ring(_place(n) + Vector3(0, 0.2, 0), 1.0, Color(0.6, 1.0, 0.95, 0.9), 1.6)
	if q.k == "tune":
		ex.ui.say("The seal is looking very hard at one of them. That one first, he thinks.", 4.0)

# what has to be used next to get there: for the seal's ideas, and for the test that walks through all of them
func next():
	if solved:
		return null
	match str(q.k):
		"tune":
			return keys[int(q.order[at])]
		"face":
			for e in keys:
				if int(e.dir) != int(q.want[0][int(e.n)]):
					return e
		"lever":
			for e in keys:
				if bool(e.on) != bool(q.want[int(e.n)]):
					return e
		"pump":
			for e in keys:
				if not e.get("did", false):
					return e
		"post":
			if ex.seal_post == null:
				return keys[0]
			return {"stand": _place(keys[1] if (ex.seal_post as Vector3).distance_to(_place(keys[0])) < 0.5 else keys[0])}
		"bring":
			if ex.carrying != null:
				for e in keys:
					if str(e.key) == str(ex.carrying.fits) and int(e.have) < int(e.get("many", 1)):
						return e
			for t in things:
				if not t.get("placed", false) and bool(t.get("room", false)) == ex.in_room:
					return t
			for t in things:
				if not t.get("placed", false):
					return t
		"weigh":
			if ex.carrying != null:
				return keys[0]
			for t in things:
				if int(t.w) in [3, 4] and not t.get("placed", false):
					return t
	return null
