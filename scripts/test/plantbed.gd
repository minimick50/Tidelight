extends Node3D
# The plant bed: the whole plant kit growing on a few mossy slate crags, planted with MultiMesh the way the islands do it,
# under the game's own sky, sun and camera angle.
#   godot --path . res://scripts/test/plantbed.tscn -- "--bed=ppm=45;snap=day45;at=-3,2,1;ppm=80;snap=day80;dusk;snap=dusk;night;snap=night"
# Steps, done in order:
#   ppm=45 (pixels per metre)  at=x,y,z (what the camera looks at)  day  dusk  night  lamps
#   only=pl_bush_a,pl_moss_a (hide the other plants)  all  fog=0 (haze density, for comparing)  wait=1.5 (seconds, to see the wind)
#   solo=pl_tree_gold,pl_fern_a (just these, side by side on mossy ground; pl_fern_a:90 turns it)  rim=1 (stand hanging plants on a wall)
#   snap=name (writes $SHOT_DIR/<name>.png, or res://shots when that is not set)

const PITCH := -46.0
const SEA := 0.0
const CELL := 0.15             # grid of the moss carpet, metres

var sky: Dictionary
var cam: Camera3D
var ppm := 45.0
var look := Vector3(0, 2.0, 0)
var lamps: Array = []
var beds := {}                 # plant name -> MultiMeshInstance3D
var cols: Array = []           # the rock columns: {c, r, top, poly, lean, tilt, bare, shade}
var rng := RandomNumberGenerator.new()
var noise := FastNoiseLite.new()
var spots := {}                # plant name -> Array of [Transform3D, Color]
var stage: Node3D              # everything of the bed, hidden while single plants are shown
var solo: Node3D

func _ready() -> void:
	rng.seed = 11
	noise.seed = 4
	noise.frequency = 0.35
	sky = World.make_sky(self)
	World.sky_light(sky, 0.0, 0.0)
	stage = Node3D.new()
	add_child(stage)
	_sea()
	_crag(Vector2(0, 0), Vector2(6.6, 4.0), 3.7, 0)
	_crag(Vector2(-11.2, 3.2), Vector2(2.9, 2.3), 2.0, 1)
	_crag(Vector2(11.0, 2.4), Vector2(3.2, 2.5), 2.4, 2)
	_crag(Vector2(5.6, 6.6), Vector2(1.2, 1.0), 0.9, 3)
	_crag(Vector2(-5.4, 7.0), Vector2(1.3, 1.0), 0.8, 4)
	_crag(Vector2(13.5, -8.0), Vector2(5.2, 3.6), 1.6, 5)
	_rock_mesh()
	_carpet()
	_plant_everything()
	for nm in spots:
		_bed(nm, spots[nm])
	for p in [Vector3(-3.3, 0, 1.9), Vector3(3.9, 0, 1.9), Vector3(11.2, 0, 2.6)]:
		_lamp(p)
	cam = Camera3D.new()
	cam.fov = 34
	cam.near = 0.2
	cam.far = 600
	cam.rotation_degrees = Vector3(PITCH, 0, 0)
	add_child(cam)
	cam.make_current()
	_aim()
	_run()

func _lamp(p: Vector3) -> void:
	var post := ModelLib.make("lamppost")
	post.position = Vector3(p.x, _ground(Vector2(p.x, p.z)) - 0.05, p.z)
	stage.add_child(post)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.66, 0.32)
	l.omni_range = 6.0
	l.omni_attenuation = 1.6
	l.light_energy = 0.0
	l.position = post.position + Vector3(0, 1.0, 0)
	stage.add_child(l)
	lamps.append(l)

func _aim() -> void:
	cam.position = look + cam.basis.z * (900.0 / (2.0 * tan(deg_to_rad(17.0)) * ppm))

func _run() -> void:
	var steps := "ppm=45;snap=plantbed"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bed="):
			steps = a.substr(6)
	for i in 6:
		await get_tree().process_frame
	var wall := 0.0
	for st in steps.split(";", false):
		var kv := st.split("=", true, 1)
		match kv[0]:
			"ppm":
				ppm = float(kv[1])
				_aim()
			"at":
				var v := kv[1].split(",")
				look = Vector3(float(v[0]), float(v[1]), float(v[2]))
				_aim()
			"day":
				_light(0.0, 0.0)
			"dusk":
				_light(0.0, 1.0)
			"night":
				_light(1.0, 0.0)
			"lamps":
				for l in lamps:
					l.light_energy = 2.2
			"only":
				for nm in beds:
					beds[nm].visible = nm in kv[1].split(",")
			"all":
				for nm in beds:
					beds[nm].visible = true
				stage.visible = true
				if solo:
					solo.queue_free()
					solo = null
			"rim":
				wall = float(kv[1])
			"solo":
				_solo(kv[1].split(","), wall)
			"fog":
				(sky.env as Environment).fog_density = float(kv[1])
			"wait":
				await get_tree().create_timer(float(kv[1])).timeout
			"snap":
				for i in 6:
					await get_tree().process_frame
				await RenderingServer.frame_post_draw
				var dir := OS.get_environment("SHOT_DIR")
				if dir == "":
					dir = ProjectSettings.globalize_path("res://shots")
				DirAccess.make_dir_recursive_absolute(dir)
				get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, kv[1]])
				print("snap ", kv[1])
			_:
				print("unknown step ", st)
	get_tree().quit()

func _light(n: float, d: float) -> void:
	World.sky_light(sky, n, d)
	for l in lamps:
		l.light_energy = 2.2 * clampf(n + d * 0.5, 0.0, 1.0)

# single plants side by side in the middle of the picture
func _solo(names: PackedStringArray, wall: float) -> void:
	stage.visible = false
	if solo:
		solo.queue_free()
	solo = Node3D.new()
	add_child(solo)
	var x := 0.0
	var tall := 0.0
	for e in names:
		var kv := e.split(":")
		var mesh := plant_mesh(kv[0])
		if mesh == null:
			continue
		var bb := mesh.get_aabb()
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.rotation_degrees.y = float(kv[1]) if kv.size() > 1 else 0.0
		mi.position = Vector3(x - bb.position.x, wall, 0)
		x += bb.size.x + 0.25
		tall = maxf(tall, bb.end.y)
		solo.add_child(mi)
	solo.position.x = -(x - 0.25) * 0.5
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(120, 120)
	ground.mesh = pm
	ground.material_override = _paint(Color(0.36, 0.34, 0.12))
	solo.add_child(ground)
	if wall > 0.0:
		# a rock wall that leans out by ten degrees towards its foot, with its rim at the root of the plants
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var foot := wall * tan(deg_to_rad(10.0))
		var c := Color(0.17, 0.21, 0.23)
		_quad(st, Vector3(-1, 0, foot), Vector3(x + 1, 0, foot), Vector3(x + 1, wall, 0), Vector3(-1, wall, 0), c, c)
		_quad(st, Vector3(-1, wall, 0), Vector3(x + 1, wall, 0), Vector3(x + 1, wall, -1.2), Vector3(-1, wall, -1.2), c * 1.3, c * 1.3)
		st.generate_normals()
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = _paint(Color.WHITE)
		solo.add_child(mi)
	look = Vector3(0, wall * 0.5 + tall * 0.45, 0)
	_aim()

# ---------- planting ----------

# the mesh of a plant, with the game's shaders on its surfaces, ready for a MultiMesh
static func plant_mesh(nm: String) -> Mesh:
	var n := ModelLib.make(nm)
	var out: Mesh = null
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		out = (mi as MeshInstance3D).mesh.duplicate()
		for s in out.get_surface_count():
			out.surface_set_material(s, (mi as MeshInstance3D).get_surface_override_material(s))
	n.free()
	return out

func _bed(nm: String, list: Array) -> void:
	var mesh := plant_mesh(nm)
	if mesh == null:
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = list.size()
	for i in list.size():
		mm.set_instance_transform(i, list[i][0])
		mm.set_instance_color(i, list[i][1])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	stage.add_child(mi)
	beds[nm] = mi

func _put(nm: String, p: Vector3, yaw: float, s := 1.0) -> void:
	# plants stand upright and differ a little in size, brightness and warmth. Alpha stays 1: the models keep their sway in it.
	var k := rng.randf_range(0.88, 1.10)
	var c := Color(k * rng.randf_range(0.97, 1.05), k, k * rng.randf_range(0.92, 1.05))
	if not spots.has(nm):
		spots[nm] = []
	spots[nm].append([Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * s), p), c])

func _pick(w: Dictionary) -> String:
	var tot := 0.0
	for k in w:
		tot += w[k]
	var q := rng.randf() * tot
	for k in w:
		q -= w[k]
		if q <= 0.0:
			return k
	return w.keys()[0]

func _grow(what: Dictionary, q: Vector2, sink := 0.0) -> void:
	var nm := _pick(what)
	if nm != "":
		_put(nm, Vector3(q.x, _ground(q) - sink, q.y), rng.randf() * TAU, rng.randf_range(0.85, 1.15))

func _plant_everything() -> void:
	for cl in cols:
		if cl.bare:
			continue
		var c: Vector2 = cl.c
		var r: float = cl.r
		# cushions break up the carpet, thickest where the ground steps down
		for i in 7:
			var q := c + Vector2.from_angle(rng.randf() * TAU) * r * sqrt(rng.randf())
			if _mossy(q) and rng.randf() < 0.30 + 0.9 * _step(q):
				_grow({"pl_moss_a": 5.0, "pl_moss_b": 3.0, "pl_moss_c": 4.0}, q, 0.03)
		# plants stand in drifts: flowers here, grass there, bushes further on, and calm moss between them
		for i in 5:
			var q := c + Vector2.from_angle(rng.randf() * TAU) * r * 0.9 * sqrt(rng.randf())
			if not _mossy(q):
				continue
			var drift := noise.get_noise_2d(q.x * 1.5 + 60.0, q.y * 1.5)
			if drift > 0.20:
				_grow({"pl_flower_w": 6.0, "pl_flower_b": 1.6, "pl_flower_p": 0.5, "pl_moss_c": 1.5, "pl_grass_a": 1.0}, q)
			elif drift > 0.02:
				_grow({"": 6.0, "pl_grass_a": 1.6, "pl_flower_w": 0.7, "pl_fern_b": 0.6, "pl_flower_y": 0.4}, q)
			elif drift > -0.16:
				_grow({"": 5.0, "pl_grass_c": 0.8, "pl_grass_b": 0.7, "pl_fern_b": 0.8, "pl_broad_b": 0.7, "pl_bush_a": 0.5}, q)
			else:
				_grow({"": 3.0, "pl_bush_a": 1.6, "pl_bush_b": 1.1, "pl_bush_c": 0.9, "pl_fern_a": 1.0, "pl_broad_a": 0.8, "pl_grass_b": 0.6}, q)
	_drapes()
	# the bigger plants, by hand
	for e in [["pl_shrub_a", Vector2(-4.9, -0.2), 0.4], ["pl_shrub_b", Vector2(-1.9, -1.9), 2.1], ["pl_shrub_a", Vector2(1.8, 1.7), 3.6], ["pl_grass_b", Vector2(-5.6, 0.7), 1.0],
			["pl_shrub_b", Vector2(9.8, 1.7), 1.0], ["pl_tree_a", Vector2(3.4, -1.4), 0.0], ["pl_shrub_a", Vector2(-11.6, 2.8), 5.0], ["pl_tree_gold", Vector2(13.2, -8.4), 0.0]]:
		var q: Vector2 = e[1]
		_put(e[0], Vector3(q.x, _ground(q), q.y), e[2])
	# under and beside the water
	for e in [["pl_coral_a", Vector2(-8.0, 4.9)], ["pl_coral_b", Vector2(-7.4, 5.6)], ["pl_coral_b", Vector2(-8.6, 5.7)], ["pl_coral_fan", Vector2(-7.1, 4.8)],
			["pl_coral_tube", Vector2(7.4, 6.0)], ["pl_coral_plate", Vector2(8.2, 6.4)], ["pl_coral_a", Vector2(7.0, 7.0)], ["pl_kelp_a", Vector2(3.2, 6.9)],
			["pl_kelp_a", Vector2(2.6, 7.3)], ["pl_weed_a", Vector2(3.9, 7.4)], ["pl_weed_a", Vector2(1.9, 6.8)], ["pl_reed_a", Vector2(-2.0, 6.1)],
			["pl_reed_a", Vector2(-1.3, 6.4)], ["pl_reed_a", Vector2(-2.5, 6.5)]]:
		var turn := 0.0 if e[0] == "pl_coral_fan" else rng.randf() * TAU
		_put(e[0], Vector3(e[1].x, SEA, e[1].y), turn)

# hanging plants: along every edge with a real drop in front of it, turned so that they hang on the outside
func _drapes() -> void:
	var done: Array[Vector3] = []
	for cl in cols:
		if cl.bare:
			continue
		for e in _edges(cl):
			var drop: float = e.drop
			if drop < 0.45 or e.out.z < -0.35:
				continue
			var close := false
			for d in done:
				if d.distance_to(e.mid) < 0.75:
					close = true
			if close or rng.randf() < 0.10:
				continue
			done.append(e.mid)
			var what := "pl_drape_b"
			if drop > 1.0:
				what = _pick({"pl_drape_a": 3.0, "pl_drape_b": 2.0, "pl_drape_c": 2.0, "pl_vine_a": 0.4})
			_put(what, e.mid - e.out * 0.05 + Vector3(0, 0.02, 0), e.yaw, rng.randf_range(0.9, 1.1) * (0.75 if drop < 0.8 else 1.0))
	for q in [[Vector2(-5.4, 3.2), "pl_wisteria_a"], [Vector2(-4.4, 3.6), "pl_wisteria_b"], [Vector2(5.2, 3.2), "pl_vine_b"], [Vector2(9.2, 4.6), "pl_wisteria_a"]]:
		var best := {}
		var bd := 1e9
		for cl in cols:
			for e in _edges(cl):
				var d := Vector2(e.mid.x, e.mid.z).distance_to(q[0])
				if e.drop > 1.1 and e.out.z > 0.4 and d < bd:
					bd = d
					best = e
		if not best.is_empty():
			_put(q[1], best.mid, best.yaw)

# the edges of a column top: middle point, outward direction, turn, and how far it is down on the other side
func _edges(cl: Dictionary) -> Array:
	var out := []
	var poly: PackedVector3Array = cl.poly
	for i in poly.size():
		var a := poly[i]
		var b := poly[(i + 1) % poly.size()]
		var m := (a + b) * 0.5
		var side := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
		var o := Vector3(side.z, 0, -side.x)
		if o.dot(Vector3(m.x - cl.c.x, 0, m.z - cl.c.y)) < 0.0:
			o = -o
		out.append({"mid": m, "out": o, "yaw": atan2(o.x, o.z), "drop": m.y - _top_at(Vector2(m.x, m.z) + Vector2(o.x, o.z) * 0.35)})
	return out

# ---------- the crags: leaning columns of dark slate under a carpet of moss ----------

func _crag(c: Vector2, r: Vector2, h: float, sd: int) -> void:
	var step := 1.02
	var nx := int(r.x / step) + 1
	var nz := int(r.y / step) + 1
	for j in range(-nz, nz + 1):
		for i in range(-nx, nx + 1):
			var p := Vector2((i + 0.5 * (j & 1)) * step, j * step * 0.88) + Vector2(rng.randf_range(-0.20, 0.20), rng.randf_range(-0.20, 0.20))
			var d := (p / r).length() + noise.get_noise_2d(p.x * 0.7 + sd * 19.0, p.y * 0.7) * 0.25
			if d > 1.0:
				continue
			# a nearly level top that breaks down in steps towards the edge
			var y := h * (1.0 - 0.60 * smoothstep(0.66, 1.0, d)) + noise.get_noise_2d(p.x * 0.55 + sd * 7.0, p.y * 0.55 + 40.0) * 0.55
			y -= clampf(p.y / r.y, 0.0, 1.0) * h * 0.14
			var bare := rng.randf() < 0.05 + 0.42 * smoothstep(0.70, 1.0, d)
			_column(c + p, rng.randf_range(0.58, 0.72), y + rng.randf_range(-0.08, 0.08), p / r * 0.9, bare)

func _column(c: Vector2, r: float, top: float, lean: Vector2, bare: bool) -> void:
	var n := 5 + rng.randi() % 3
	var poly := PackedVector3Array()
	var a0 := rng.randf() * TAU
	var tilt := Vector2(rng.randf_range(-0.10, 0.10), rng.randf_range(-0.02, 0.14))
	for i in n:
		var a := a0 + TAU * (i + rng.randf_range(-0.28, 0.28)) / n
		var q := Vector2(cos(a), sin(a)) * r * rng.randf_range(0.88, 1.10)
		poly.append(Vector3(c.x + q.x, top - q.dot(tilt), c.y + q.y))
	cols.append({"c": c, "r": r, "top": top, "poly": poly, "lean": lean, "bare": bare, "tilt": tilt, "shade": rng.randf_range(0.80, 1.20)})

# the column under a point, or an empty dictionary over the sea
func _col_at(p: Vector2) -> Dictionary:
	var best := {}
	var y := -INF
	for cl in cols:
		if (cl.c as Vector2).distance_to(p) < cl.r * 0.93:
			var t: float = cl.top - (p - cl.c).dot(cl.tilt)
			if t > y:
				y = t
				best = cl
	return best

func _top_at(p: Vector2) -> float:
	var cl := _col_at(p)
	return SEA if cl.is_empty() else float(cl.top) - (p - cl.c).dot(cl.tilt)

func _mossy(p: Vector2) -> bool:
	var cl := _col_at(p)
	return not cl.is_empty() and not cl.bare

# 0..1: how much the ground falls away close by
func _step(p: Vector2) -> float:
	var y := _top_at(p)
	var fall := 0.0
	for i in 6:
		fall = maxf(fall, y - _top_at(p + Vector2.from_angle(i * TAU / 6.0) * 0.45))
	return smoothstep(0.12, 0.6, fall)

# the surface plants stand on: the carpet where there is one, else the rock
func _ground(p: Vector2) -> float:
	return _top_at(p) + (0.05 if _mossy(p) else 0.0)

func _rock_mesh() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for cl in cols:
		var poly: PackedVector3Array = cl.poly
		var mid := Vector3(cl.c.x, cl.top, cl.c.y)
		var n := poly.size()
		var lit := Color(0.225, 0.265, 0.29) * float(cl.shade)
		var low := Color(0.075, 0.105, 0.12) * float(cl.shade)
		var top := Color(0.30, 0.32, 0.335) * float(cl.shade)
		var edge := top.lerp(Color(0.50, 0.49, 0.45), 0.55)
		var foot := PackedVector3Array()
		var rim := PackedVector3Array()
		var inner := PackedVector3Array()
		for i in n:
			var o := poly[i] - mid
			o.y = 0.0
			var out := o.normalized() + Vector3(cl.lean.x, 0, cl.lean.y) * 0.9
			foot.append(Vector3(poly[i].x, SEA - 0.8, poly[i].z) + out * (cl.top + 0.8) * 0.18)
			rim.append(poly[i] + Vector3(0, -0.05, 0) + o.normalized() * 0.02)
			inner.append(poly[i] - o.normalized() * 0.045)
		for i in n:
			var k := (i + 1) % n
			var f := rng.randf_range(0.82, 1.18)
			_tri(st, inner[i], inner[k], mid, top, top, top)
			_quad(st, rim[i], rim[k], inner[k], inner[i], edge, edge)
			# a break part of the way down, so the faces are not one flat plane
			var t := rng.randf_range(0.25, 0.6)
			var ma := rim[i].lerp(foot[i], t) + Vector3(rng.randf_range(-0.05, 0.05), 0, rng.randf_range(0.0, 0.08))
			var mb := rim[k].lerp(foot[k], t + rng.randf_range(-0.08, 0.08)) + Vector3(rng.randf_range(-0.05, 0.05), 0, rng.randf_range(0.0, 0.08))
			_quad(st, ma, mb, rim[k], rim[i], lit.lerp(low, t * 0.7) * f, lit * f)
			_quad(st, foot[i], foot[k], mb, ma, low * f, lit.lerp(low, t * 0.7) * f * 0.92)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _paint(Color.WHITE)
	stage.add_child(mi)

# the mossy mound: one soft sheet over the column tops, golden where it swells and olive in the hollows
func _carpet() -> void:
	var lo := Vector2(INF, INF)
	var hi := -lo
	for cl in cols:
		lo = lo.min(cl.c - Vector2.ONE)
		hi = hi.max(cl.c + Vector2.ONE)
	var w := int((hi.x - lo.x) / CELL) + 1
	var d := int((hi.y - lo.y) / CELL) + 1
	var at := PackedVector3Array()
	var ink := PackedColorArray()
	var ok := PackedByteArray()
	at.resize(w * d)
	ink.resize(w * d)
	ok.resize(w * d)
	for j in d:
		for i in w:
			var p := lo + Vector2(i, j) * CELL
			var k := j * w + i
			var cl := _col_at(p)
			if cl.is_empty() or cl.bare:
				continue
			# soften the joints between the columns
			var y := 0.0
			var n := 0.0
			var here := _top_at(p)
			for o in [Vector2.ZERO, Vector2(0.14, 0), Vector2(-0.14, 0), Vector2(0, 0.14), Vector2(0, -0.14)]:
				var t := _top_at(p + o)
				if absf(t - here) < 0.6:
					y += t
					n += 1.0
			y /= n
			var hump := noise.get_noise_2d(p.x * 3.2, p.y * 3.2) * 0.5 + noise.get_noise_2d(p.x * 7.0 + 30.0, p.y * 7.0) * 0.5
			var rim := smoothstep(0.0, 1.0, n / 5.0)
			at[k] = Vector3(p.x, y + (0.05 + 0.05 * hump) * rim - 0.02, p.y)
			var g := clampf(0.55 + hump * 0.9 + (y - here) * -1.5 + rng.randf_range(-0.08, 0.08), 0.0, 1.0)
			ink[k] = Color(0.20, 0.215, 0.05).lerp(Color(0.50, 0.44, 0.10), g)
			ok[k] = 1
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	for j in d - 1:
		for i in w - 1:
			var q := [j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i]
			var high := -INF
			var deep := INF
			var all := true
			for k in q:
				all = all and ok[k] == 1
				high = maxf(high, at[k].y)
				deep = minf(deep, at[k].y)
			if not all or high - deep > 0.40:
				continue
			for k in [q[0], q[1], q[2], q[0], q[2], q[3]]:
				st.set_color(ink[k])
				st.add_vertex(at[k])
	st.index()
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _paint(Color.WHITE)
	stage.add_child(mi)

static func _paint(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.roughness = 0.9
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, ca: Color, cb: Color, cc: Color) -> void:
	for e in [[a, ca], [b, cb], [c, cc]]:
		st.set_smooth_group(-1)
		st.set_color(e[1])
		st.add_vertex(e[0])

func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, low: Color, high: Color) -> void:
	_tri(st, a, b, c, low, low, high)
	_tri(st, a, c, d, low, high, high)

func _sea() -> void:
	var pm := PlaneMesh.new()
	pm.size = Vector2(160, 160)
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	var m := _paint(Color(0.01, 0.23, 0.25))
	m.metallic_specular = 0.15
	mi.material_override = m
	mi.position.y = SEA
	stage.add_child(mi)
