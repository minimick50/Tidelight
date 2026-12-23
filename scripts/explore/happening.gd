class_name Happening
extends Node3D
# Something going on ashore, on every visit after the first. One of:
#   trail    the seal has a scent: dig where it points, three times, and there is a buried coffer at the end
#   thief    a crab is running about with a net of sea glass: chase it until it tires
#   pup      a seal pup is stranded high up the beach: carry it down to the sea
#   lights   three old lanterns that the wind keeps blowing out: get all three burning together
#   osk      Osk of Heron Point, once his light has gone out (after his last letter), camped on Gull Rocks
# Everything stands where it can be reached from the landing at any tide.

const KINDS := ["trail", "thief", "pup", "lights"]
const HELLO := {
	"trail": ["The Seal Has a Scent", "Its nose is up. Follow the glints and dig where they stop."],
	"thief": ["Stop, Thief!", "A crab is off with somebody's sea glass. Run it down: it tires quickly."],
	"pup": ["A Small, Cross Noise", "A seal pup is stranded up the beach. Pick it up and carry it to the water."],
	"lights": ["The Wind Is Up", "Three old lanterns, and they keep blowing out. Get all three burning together."],
	"osk": ["Smoke on the Rocks", "Somebody is camped here."],
}
static var force := ""          # for the tests

var ex
var kind := ""
var over := false
var spots: Array = []
var glints: Array = []
var t := 0.0
# trail
var steps := 0
# thief
var crab: Puppet
var way: Array = []
var puff := 3.2                 # how much run it has left
var rest := 0.0
var sack: Node3D
# pup
var pup: Puppet
var pup_item = null
var carried := false
var cry := 5.0
# lights
var lamps: Array = []
var hold := 40.0

static func choose(lid: String, st: Dictionary) -> String:
	if force != "":
		return force
	if int(st.get("visits", 1)) < 2:
		return ""
	if lid == "gulls" and int(G.state.day) >= 17 and "tide_10" in G.state.get("journal", []) and not "gulls_osk" in st.get("done", []):
		return "osk"
	var l := kinds_for(lid)
	return l[(int(st.visits) + Levels.LIST.find(lid) * 3) % l.size()]

# nothing gets stranded on the sea bed, and there is no wind down there
static func kinds_for(lid: String) -> Array:
	return ["trail", "thief"] if Levels.DEFS[lid].has("under") else KINDS

func setup(e, k: String) -> void:
	ex = e
	kind = k
	_find_spots()
	if spots.size() < 4:
		kind = ""
		return
	match kind:
		"trail": _trail()
		"thief": _thief()
		"pup": _pup()
		"lights": _lights()
		"osk": _osk()

func hello() -> void:
	if kind != "":
		ex.hud.show_banner(HELLO[kind][0], HELLO[kind][1], UI.TEAL, 3.2)
		ex.ui.add_find(HELLO[kind][0], UI.TEAL)
		if kind in ["trail", "pup"]:
			Audio.sfx("seal" if kind == "trail" else "pup", 0.7)

# ---------- where ----------
func _find_spots() -> void:
	ex._cut_off_at_high()
	var all: Array = []
	var rnd: Dictionary = ex.def.get("random", {})
	for k in ["glass", "dig"]:
		for s in rnd.get(k, []):
			all.append(Vector2(s[0], s[1]))
	for it in ex.def.items:
		if it.t == "salvage":
			all.append(it.p)
	var r: RandomNumberGenerator = ex.rng
	for i in range(all.size() - 1, 0, -1):
		var j := r.randi_range(0, i)
		var q = all[i]
		all[i] = all[j]
		all[j] = q
	for p in all:
		for off in [Vector2(1.3, 0.8), Vector2(-1.4, 0.7), Vector2(0.3, 1.6), Vector2(-0.4, -1.5), Vector2(2.2, 0.2), Vector2(-2.2, -0.3), Vector2.ZERO]:
			if _spot(Vector3(p.x + off.x, 0, p.y + off.y)):
				break
	# where a place is full of things there may not be enough of those: any bit of open ground will do then
	if spots.size() < 7:
		var cells: Array = ex._high_ok.keys()
		for i in 400:
			if spots.size() >= 7 or cells.is_empty():
				break
			_spot(ex.cell_pos(cells[r.randi() % cells.size()]))

# is this a place where something can happen? Then it is kept
func _spot(at: Vector3) -> bool:
	if not ex._high_ok.has(ex.cell_of(at)) or not ex.can_stand(at, true) or _crowded(at) or _hidden(at):
		return false
	at.y = ex.height_at(at.x, at.z)
	if at.y < World.HIGH_TIDE + 0.12:
		return false
	spots.append(at)
	return true

# behind something tall, as the camera sees it
func _hidden(p: Vector3) -> bool:
	for pc in ex.def.pieces:
		if not str(pc.k) in ["tree", "column", "arch", "buoy_light", "broken_light", "statue", "beach_camp", "stone_face"]:
			continue
		var wide := 2.4 if pc.k == "tree" else 1.3
		var dz: float = pc.p.z - p.z
		if absf(pc.p.x - p.x) < wide and dz > -1.8 and dz < 4.0:
			return true
	return false

func _crowded(p: Vector3) -> bool:
	for it in ex.items:
		var q: Vector3 = it.node.position
		if Vector2(q.x - p.x, q.z - p.z).length() < 1.4:
			return true
	for s in spots:
		if s.distance_to(p) < 2.2:
			return true
	return false

func _far_from(p: Vector3, least: float) -> Vector3:
	var best := Vector3.INF
	for s in spots:
		if s.distance_to(p) >= least:
			best = s
			break
	if best == Vector3.INF:
		var bd := -1.0
		for s in spots:
			if s.distance_to(p) > bd:
				bd = s.distance_to(p)
				best = s
	spots.erase(best)
	return best

func _route(a: Vector3, b: Vector3) -> Array:
	var ca = ex._nearest_open(ex.cell_of(a))
	var cb = ex._nearest_open(ex.cell_of(b))
	if ca == null or cb == null:
		return []
	var out: Array = []
	for c in ex.grid.get_id_path(ca, cb):
		out.append(ex.cell_pos(c))
	return out

# a thing with a prompt: walk up to it, press E
func _thing(at: Vector3, model: String, verb: String, dur: float, cb: Callable, pose := "girl_dig") -> Dictionary:
	var e := {"t": "event", "p": Vector2(at.x, at.z), "model": model if model != "" else "it_none", "verb": verb, "dur": dur, "cb": cb, "pose": pose}
	ex._spawn(e)
	return e

func _pay(l: Dictionary, at: Vector3) -> void:
	ex._loot(l, at)
	ex.fx.sparks(at, Color(1.0, 0.85, 0.5))
	Audio.sfx("fanfare")

func _spark(at: Vector3, col: Color, size := 0.006) -> Sprite3D:
	var s := Sprite3D.new()
	s.texture = Fx.soft_tex()
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	s.pixel_size = size
	s.shaded = false
	s.modulate = col
	s.position = at
	add_child(s)
	return s

# ---------- the seal's scent ----------
func _trail() -> void:
	_next_step(ex.girl.position)

func _next_step(from: Vector3) -> void:
	for g in glints:
		g.queue_free()
	glints.clear()
	var to := _far_from(from, 8.0)
	var pts := _route(from, to)
	for i in range(3, pts.size() - 2, 4):
		glints.append(_spark(pts[i] + Vector3(0, 0.25, 0), Color(1.0, 0.88, 0.55, 0.7)))
	glints.append(_spark(to + Vector3(0, 0.9, 0), Color(1.0, 0.85, 0.45, 0.9), 0.011))
	steps += 1
	if steps <= 3:
		_thing(to, "it_dig", "Dig where the seal points", 1.8, _dug)
	else:
		_thing(to, "it_coffer", "Open the buried coffer", 1.0, _coffer, "girl_point")

func _dug(it: Dictionary) -> void:
	var at: Vector3 = it.node.position
	ex.fx.puff(at + Vector3(0, 0.2, 0), Color(0.85, 0.78, 0.62, 0.9), 10, 0.6)
	Audio.sfx("gather")
	ex._loot({"brass": 6}, at + Vector3(0, 1.0, 0))
	ex._remove(it)
	ex.seal.set_sprite("seal_cheer")
	Audio.sfx("seal", 0.7)
	get_tree().create_timer(1.2).timeout.connect(_seal_down)
	ex.ui.say(["", "A boot. The seal says no, further on.", "A knotted rope, pointing the way. Further on!", "Nearly. The seal is hopping up and down."][steps], 3.0)
	_next_step(at)

func _seal_down() -> void:
	if is_instance_valid(ex) and ex.seal.tex_name == "seal_cheer":
		ex.seal.set_sprite("seal_34")

func _coffer(it: Dictionary) -> void:
	over = true
	for g in glints:
		g.queue_free()
	glints.clear()
	var at: Vector3 = it.node.position + Vector3(0, 1.2, 0)
	_pay({"brass": ex.rng.randi_range(32, 48), "glass": 2}, at)
	ex.got.append("The seal's nose found a buried coffer")
	ex.ui.say("Somebody hid this well. Not well enough for the seal.", 4.0)
	ex.items.erase(it)
	it.label.visible = false
	if ex.prompt_item == it:
		ex.prompt_item = null
	if it.model is Node3D:
		for a in it.model.find_children("*", "AnimationPlayer", true, false):
			if a.has_animation("open"):
				a.get_animation("open").loop_mode = Animation.LOOP_NONE
				a.play("open")

# ---------- the thief ----------
func _thief() -> void:
	crab = Puppet.new()
	crab.position = _far_from(ex.girl.position, 6.0)
	add_child(crab)
	crab.setup(null, "wild_spearcrab", 1.25, 0.7)
	sack = ModelLib.make("it_glass")
	sack.scale = Vector3.ONE * 0.85
	sack.position = Vector3(0, 0.55, 0)
	crab.add_child(sack)
	glints.append(_spark(Vector3.ZERO, Color(0.55, 1.0, 0.92, 0.9), 0.012))

func _thief_run(delta: float) -> void:
	var g: Vector3 = ex.girl.position
	var d := Vector2(crab.position.x - g.x, crab.position.z - g.z).length()
	if d < 1.05:
		over = true
		_pay({"glass": 3}, crab.position + Vector3(0, 1.2, 0))
		ex.got.append("Caught the crab that took the sea glass")
		ex.ui.say("Got it! The crab drops the lot and pretends to be a stone.", 4.0)
		sack.queue_free()
		glints[0].queue_free()
		glints.clear()
		return
	rest -= delta
	if way.is_empty() and d < 6.0 and rest < 0.9:
		# off to whichever place is furthest from her
		var best := Vector3.INF
		var bd := -1.0
		for s in spots:
			var q: float = s.distance_to(g) - 0.45 * s.distance_to(crab.position)
			if s.distance_to(crab.position) > 3.0 and q > bd:
				bd = q
				best = s
		if best != Vector3.INF:
			way = _route(crab.position, best)
			if puff > 1.0:
				ex.ui.say("There it goes!", 1.2)
	if way.is_empty():
		puff = minf(3.2, puff + delta * 0.7)
		return
	puff -= delta
	if puff <= 0.0 and rest <= 0.0:
		rest = 1.8
		ex.fx.text(crab.position + Vector3(0, 1.2, 0), "puff...", Color(0.9, 0.95, 1.0), 18)
	if rest <= 0.0 and puff < 0.0:
		puff = 2.6
	var sp := 5.0 if rest <= 0.0 else 1.1
	var step := sp * delta
	while step > 0.0 and not way.is_empty():
		var to: Vector3 = way[0]
		var v := Vector3(to.x - crab.position.x, 0, to.z - crab.position.z)
		if v.length() <= step:
			step -= v.length()
			crab.position = to
			way.pop_front()
		else:
			crab.position += v.normalized() * step
			step = 0.0
	crab.position.y = ex.height_at(crab.position.x, crab.position.z)

# ---------- the pup ----------
func _pup() -> void:
	var at := _far_from(ex.girl.position, 7.0)
	# the one that is highest above the water of those that are left
	for s in spots:
		if s.y > at.y + 0.3 and s.distance_to(ex.girl.position) > 7.0:
			at = s
	pup = Puppet.new()
	pup_item = _thing(at, "", "Pick up the seal pup", 0.6, _lift, "girl_pick")
	pup_item.node.add_child(pup)
	pup.setup(null, "pup_34", G.SPRITE_H.seal * 0.80, 0.6)
	glints.append(_spark(at + Vector3(0, 1.2, 0), Color(0.75, 0.95, 1.0, 0.8), 0.010))

func _lift(it: Dictionary) -> void:
	carried = true
	ex.items.erase(it)
	if ex.prompt_item == it:
		ex.prompt_item = null
	pup.reparent(ex.girl.body, false)
	pup.position = Vector3(0, 0.62, 0.62)
	pup.rotation = Vector3(-0.15, PI * 0.42, 0)
	pup.shadow_size = 0.0
	pup.face_moves = false
	it.node.queue_free()
	glints[0].queue_free()
	glints.clear()
	Audio.sfx("pup")
	ex.ui.say("It is heavier than it looks, and it is not grateful. Down to the water!", 4.0)

func _carry() -> void:
	var g: Vector3 = ex.girl.position
	# a step from the water's edge is near enough
	var fwd := Vector3.INF
	var deep := 0.12
	for i in 12:
		var o := Vector3(cos(TAU * i / 12.0), 0, sin(TAU * i / 12.0))
		var w: float = ex.tide - ex.height_at(g.x + o.x * 1.4, g.z + o.z * 1.4)
		if w > deep and not ex._blocked(g.x + o.x * 1.4, g.z + o.z * 1.4, 0.2):
			deep = w
			fwd = o
	if fwd == Vector3.INF or ex.tide - g.y < -0.9:
		return
	over = true
	carried = false
	pup.reparent(self, false)
	pup.position = Vector3(g.x + fwd.x * 1.4, ex.tide - 0.18, g.z + fwd.z * 1.4)
	pup.rotation = Vector3.ZERO
	pup.face_moves = true
	pup.set_sprite("pup_float")
	ex.fx.splash(pup.position)
	Audio.sfx("splash")
	Audio.sfx("pup", 0.6)
	# out along the shore's fall, wherever the water is deepest
	var out := fwd
	var low := 1e9
	for i in 16:
		var a := TAU * i / 16.0
		var q := g + Vector3(cos(a), 0, sin(a)) * 6.0
		var h: float = ex.height_at(q.x, q.z)
		if h < low:
			low = h
			out = Vector3(cos(a), 0, sin(a))
	var tw := create_tween()
	tw.tween_property(pup, "position", pup.position + out * 3.0, 1.6)
	tw.tween_callback(func():
		_pay({"glass": 2, "brass": 10}, ex.girl.position + Vector3(0, 1.4, 0))
		ex.got.append("Carried a seal pup back to the sea")
		ex.ui.say("It dives, comes up with a mouthful of sea glass, and drops it at her feet.", 4.0))
	tw.tween_interval(1.2)
	tw.tween_property(pup, "position", pup.position + out * 12.0 - Vector3(0, 0.7, 0), 4.0)
	tw.tween_callback(pup.queue_free)

# ---------- the lights ----------
func _lights() -> void:
	var from: Vector3 = ex.girl.position
	var far := 0.0
	for i in 3:
		var at := _far_from(from, 6.0) if i == 0 else _near(from)
		if i > 0:
			far += _route(from, at).size() * Levels.STEP
		from = at
		var it := _thing(at, "it_lantern", "Light the lantern", 0.9, _lit, "girl_point")
		var ol := OmniLight3D.new()
		ol.light_color = Color(1.0, 0.72, 0.4)
		ol.omni_range = 6.5
		ol.light_energy = 0.0
		ol.position.y = 1.55
		it.node.add_child(ol)
		it["lamp"] = ol
		it["left"] = 0.0
		ModelLib.set_all(it.model, "glow_boost", 0.0)
		glints.append(_spark(at + Vector3(0, 2.1, 0), Color(1.0, 0.85, 0.5, 0.6), 0.009))
		lamps.append(it)
	hold = 9.0 + far / Expedition.SPEED * 1.5

func _near(p: Vector3) -> Vector3:
	var best := Vector3.INF
	var bd := 1e9
	for s in spots:
		var d: float = absf(s.distance_to(p) - 8.0)
		if d < bd:
			bd = d
			best = s
	spots.erase(best)
	return best

func _lit(it: Dictionary) -> void:
	it.left = hold
	ex.items.erase(it)
	it.label.visible = false
	if ex.prompt_item == it:
		ex.prompt_item = null
	it.lamp.light_energy = 2.2
	ModelLib.set_all(it.model, "glow_boost", 1.6)
	ex.fx.sparks(it.node.position + Vector3(0, 1.6, 0), Color(1.0, 0.85, 0.5))
	Audio.sfx("light")
	var n := lamps.filter(func(l): return l.left > 0.0).size()
	if n < 3:
		ex.ui.say("%d of 3. Quick, before the wind has it!" % n, 2.5)
		return
	over = true
	for l in lamps:
		l.lamp.light_energy = 2.6
	for g in glints:
		g.queue_free()
	glints.clear()
	_pay({"brass": 45, "glass": 2}, it.node.position + Vector3(0, 1.4, 0))
	ex.got.append("Lit three wind-blown lanterns at once")
	ex.ui.say("All three together, and now they hold. Something was tucked under the last one.", 4.0)

func _blow(delta: float) -> void:
	for l in lamps:
		if l.left <= 0.0:
			continue
		l.left -= delta
		l.lamp.light_energy = 2.2 * clampf(l.left / 5.0, 0.25, 1.0) * (1.0 - 0.25 * absf(sin(t * 11.0)) * clampf(1.0 - l.left / 6.0, 0.0, 1.0))
		if l.left <= 0.0:
			l.lamp.light_energy = 0.0
			ModelLib.set_all(l.model, "glow_boost", 0.0)
			ex.items.append(l)
			Audio.sfx("snuff")
			ex.fx.puff(l.node.position + Vector3(0, 1.6, 0), Color(0.6, 0.6, 0.65, 0.7), 6, 0.5)
			ex.ui.say("The wind has blown one out!", 2.0)

# ---------- Osk ----------
func _osk() -> void:
	# on flat ground, as near the landing as there is
	var at: Vector3 = spots[0]
	var bd := 1e9
	for s in spots:
		var lean := 0.0
		for o in [Vector2(0.8, 0), Vector2(-0.8, 0), Vector2(0, 0.8), Vector2(0, -0.8)]:
			lean = maxf(lean, absf(ex.height_at(s.x + o.x, s.z + o.y) - s.y))
		var d: float = s.distance_to(ex.girl.position) + lean * 40.0
		if d < bd:
			bd = d
			at = s
	var it := _thing(at, "osk", "Talk to him", 0.0, _talk, "girl")
	for a in it.model.find_children("*", "AnimationPlayer", true, false):
		a.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
		a.play("idle")
	ModelLib.set_all(it.model, "rim", 1.0)
	it.model.rotation.y = 0.2
	var fire := OmniLight3D.new()
	fire.light_color = Color(1.0, 0.66, 0.32)
	fire.omni_range = 5.0
	fire.light_energy = 1.4
	fire.position = Vector3(0.9, 0.6, 0.6)
	it.node.add_child(fire)
	var lamp := ModelLib.make("flot_lantern")
	lamp.position = Vector3(0.95, 0, 0.5)
	it.node.add_child(lamp)

func _talk(it: Dictionary) -> void:
	over = true
	ex.items.erase(it)
	it.label.visible = false
	if ex.prompt_item == it:
		ex.prompt_item = null
	if not "gulls_osk" in ex.st.done:
		ex.st.done.append("gulls_osk")
	var v: VBoxContainer = ex.hud.dialog("Osk, of Heron Point", 640)
	v.add_child(UI.ink("\"You're the tiny light! You're a child. And that's a seal. Well, it explains the handwriting.\n\nMine's gone out. I burned the last of the oil pointing your way, then I got in the boat and rowed at yours. Never lost sight of it once.\n\nI'm too old for another winter on that point. But I kept this out of the wreck of my lamp room. It should be on a rock with a light on it.\"", 20))
	v.add_child(UI.ink("Osk's Reflector: +3 to the most Light the lamp holds, for good.", 19, "AlegreyaSans-Bold"))
	ex.hud.button_row(v, [UI.button("Thank you, Osk", func(): ex.hud.close(v), true, 220)])
	G.state.osk = true
	G.state.light_max = int(G.state.light_max) + 3
	G.state.light = int(G.state.light) + 3
	G.changed.emit()
	ex.got.append("Met Osk of Heron Point: +3 to the most Light")
	Audio.sfx("fanfare")

static func osk_light() -> int:
	return 3 if G.state.get("osk", false) else 0

# ---------- every frame ----------
func _process(delta: float) -> void:
	if kind == "" or ex == null or ex.paused():
		return
	t += delta
	for i in glints.size():
		var g: Sprite3D = glints[i]
		g.modulate.a = 0.25 + 0.6 * (0.5 + 0.5 * sin(t * 4.0 - i * 0.7))
		if kind == "thief" and is_instance_valid(crab):
			g.position = crab.position + Vector3(0, 1.3, 0)

func _physics_process(delta: float) -> void:
	if over or kind == "" or ex == null or ex.paused() or not ex.live:
		return
	match kind:
		"thief": _thief_run(delta)
		"pup":
			if carried:
				_carry()
			cry -= delta
			if cry <= 0.0:
				cry = ex.rng.randf_range(6.0, 11.0)
				# louder the nearer she is
				var d: float = 0.0 if carried else pup.global_position.distance_to(ex.girl.position)
				Audio.sfx("pup", clampf(0.65 - d * 0.02, 0.08, 0.5))
		"lights": _blow(delta)
