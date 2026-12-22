class_name Beams
extends Node3D
# Light sent from crystal to crystal on the Keepers' Stair. A source catches the sun and throws a beam one way. A crystal on a
# turntable sends whatever reaches it on again, the way it is turned (eight ways; the girl turns it). A beam goes on until it
# meets another crystal, a stone or rising ground. When one reaches a crystal that has been dark, that one wakes, for good.
#
# In a level: "beams": [{"p": Vector2, "dir": n}] are the sources, items of the type "turn" are the turntables, and lanterns
# with "receiver" are what has to be reached. dir counts eighths of a turn clockwise from east, seen from above.

const HIGH := 1.45              # how high above the ground the light travels
const FAR := 40.0

var ex                          # the Expedition
var from: Array = []            # [{p, y, dir}]
var lines: Array = []           # the beams that are drawn, [glow, core]
var t := 0.0

static func way(dir: int) -> Vector2:
	return Vector2(1, 0).rotated(dir * TAU / 8.0)

func setup(e) -> void:
	ex = e
	if not ex.st.has("turn"):
		ex.st["turn"] = {}
	for s in ex.def.beams:
		var p: Vector2 = s.p
		var m := ModelLib.make("it_source")
		m.position = Vector3(p.x, ex.height_at(p.x, p.y), p.y)
		m.rotation.y = -int(s.dir) * TAU / 8.0 + PI * 0.5
		add_child(m)
		ModelLib.set_all(m, "glow_boost", 1.8)
		var l := OmniLight3D.new()
		l.light_color = Color(0.72, 0.95, 1.0)
		l.omni_range = 5.0
		l.light_energy = 1.8
		l.position = m.position + Vector3(0, HIGH, 0)
		add_child(l)
		from.append({"p": p, "y": m.position.y + HIGH, "dir": int(s.dir)})
	for it in ex.items:
		if it.t == "turn":
			it["dir"] = int(ex.st.turn.get(it.id, it.get("dir", 0)))
			(it.model as Node3D).rotation.y = _yaw(it.dir)
	trace.call_deferred()

# the model points towards the camera (+z) when it is not turned
static func _yaw(dir: int) -> float:
	return -dir * TAU / 8.0 + PI * 0.5

func turn(it: Dictionary) -> void:
	it.dir = (int(it.dir) + 1) % 8
	ex.st.turn[it.id] = it.dir
	Audio.sfx("creak", 0.6)
	var m: Node3D = it.model
	var to := _yaw(it.dir)
	var tw := m.create_tween()
	tw.tween_property(m, "rotation:y", m.rotation.y + angle_difference(m.rotation.y, to), 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_callback(trace)

# follow every beam as far as it goes
func trace() -> void:
	var n := 0
	for s in from:
		var p: Vector2 = s.p
		var y: float = s.y
		var d := way(s.dir)
		var last = null
		for hop in 12:
			var hit := _run(p, y, d, last)
			_line(n, Vector3(p.x, y, p.y) + Vector3(d.x, 0, d.y) * 0.45, hit.at)
			n += 1
			if hit.it == null:
				break
			last = hit.it
			if hit.it.t != "turn":
				if not hit.it.get("lit", false):
					ex._light(hit.it)
				break
			p = hit.it.p
			y = hit.at.y
			d = way(hit.it.dir)
	while lines.size() > n:
		for m in lines.pop_back():
			m.queue_free()

func _run(p: Vector2, y: float, d: Vector2, but) -> Dictionary:
	var s := 0.7
	while s < FAR:
		var q := p + d * s
		for it in ex.items:
			if (it.t == "turn" or it.get("receiver", false)) and (but == null or not is_same(it, but)) and (it.p as Vector2).distance_to(q) < 0.5:
				var h: float = ex.height_at(it.p.x, it.p.y) + HIGH
				if absf(h - y) < 1.6:
					return {"it": it, "at": Vector3(it.p.x, h, it.p.y)}
		if ex.height_at(q.x, q.y) > y - 0.15 or (s > 1.0 and ex._blocked(q.x, q.y, -0.05)):
			return {"it": null, "at": Vector3(q.x, y, q.y)}
		s += 0.25
	return {"it": null, "at": Vector3(p.x + d.x * FAR, y, p.y + d.y * FAR)}

static var _mats := {}
static func _mat(core: bool) -> StandardMaterial3D:
	if not _mats.has(core):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.albedo_color = Color(0.92, 1.0, 1.0, 0.9) if core else Color(0.32, 0.80, 0.98, 0.34)
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		_mats[core] = m
	return _mats[core]

func _line(i: int, a: Vector3, b: Vector3) -> void:
	if i >= lines.size():
		var pair: Array = []
		for core in [false, true]:
			var m := MeshInstance3D.new()
			var c := CylinderMesh.new()
			c.top_radius = 0.045 if core else 0.17
			c.bottom_radius = c.top_radius
			c.height = 1.0
			c.radial_segments = 8
			m.mesh = c
			m.material_override = _mat(core)
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(m)
			pair.append(m)
		lines.append(pair)
	var v := b - a
	for m in lines[i]:
		m.visible = v.length() > 0.05
		if m.visible:
			var up := v.normalized()
			var side := up.cross(Vector3.UP if absf(up.y) < 0.9 else Vector3.RIGHT).normalized()
			m.transform = Transform3D(Basis(side, up * v.length(), side.cross(up)), (a + b) * 0.5)

func _process(delta: float) -> void:
	t += delta
	for i in lines.size():
		var k := 1.0 + 0.12 * sin(t * 5.0 + i)
		for m in lines[i]:
			(m.mesh as CylinderMesh).top_radius = (0.045 if m == lines[i][1] else 0.17) * k
			(m.mesh as CylinderMesh).bottom_radius = (m.mesh as CylinderMesh).top_radius
