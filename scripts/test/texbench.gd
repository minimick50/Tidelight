extends Node3D
# The texture bench: the painted surfaces (art/tex/l_*) on a few simple shapes under the game's own sky,
# sun and camera angle. Slate columns with mossy tops stand in the sea; beside them lie sand, turf, earth
# and mud, and in front of those a bit of masonry, planks, a brass drum and a canvas awning.
#   godot --path . res://scripts/test/texbench.tscn -- "--bench=ppm=45;out=bench"
# The settings are read in order and snap=<name> takes a picture with what is set so far, so one run can take many:
#   "--bench=ppm=45;snap=a;ppm=80;x=-7;snap=b;night=1;snap=c"
# ppm = pixels per metre, x, z = the spot the camera looks at, night and dusk 0..1, relief = strength of the normal maps
# The pictures go to $SHOT_DIR/<name>.png, or res://shots when that is not set.

const TEX := ["rock", "rock_n", "moss", "moss_n", "grass", "sand", "earth", "mud", "bed", "water", "fleck"]
var o := {"ppm": 45.0, "x": 0.0, "z": 0.0, "relief": 1.0, "night": 0.0, "dusk": 0.0, "bias": -0.6}
var steps: Array = []
var wait := 8
var shot := ""
var rng := RandomNumberGenerator.new()
var sky: Dictionary
var cam: Camera3D
var mats: Array[ShaderMaterial] = []

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bench="):
			for p in a.substr(8).split(";", false):
				var kv := p.split("=", true, 1)
				steps.append([kv[0], kv[1] if kv.size() > 1 else "1"])
	rng.seed = 11
	sky = World.make_sky(self)
	cam = Camera3D.new()
	cam.fov = 34
	cam.near = 0.2
	cam.far = 600
	cam.rotation_degrees = Vector3(-46, 0, 0)
	add_child(cam)
	cam.make_current()
	_rocks()
	_ground()
	_things()
	_sea()
	_apply()

func _apply() -> void:
	World.sky_light(sky, float(o.night), float(o.dusk))
	cam.position = Vector3(float(o.x), 1.0, float(o.z)) + cam.basis.z * (900.0 / (2.0 * tan(deg_to_rad(17.0)) * float(o.ppm)))
	for m in mats:
		m.set_shader_parameter("relief", float(o.relief))
		m.set_shader_parameter("bias", float(o.bias))

func _tex(name: String) -> Texture2D:
	var p := "res://art/tex/l_%s.png" % name
	return load(p) if ResourceLoader.exists(p) else null

func _mat(mode: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/texbench.gdshader")
	m.set_shader_parameter("mode", mode)
	mats.append(m)
	for t in TEX:
		m.set_shader_parameter(t if t.ends_with("_n") else t + "_tex", _tex(t))
	return m

func _show(st: SurfaceTool, m: Material) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = m
	add_child(mi)

func _start() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	return st

# ---------- rock ----------
# Bundles of leaning, sharp-edged columns, wider at the foot, like the rocks in the paintings.
# Each rock is [middle, radius, height, width of a column]
const ROCKS := [
	[Vector3(-8.0, 0, -2.5), Vector2(6.2, 3.6), 6.4, 1.55],
	[Vector3(-13.4, 0, 6.6), Vector2(2.4, 1.7), 2.6, 1.15],
	[Vector3(-4.4, 0, 6.4), Vector2(1.5, 1.2), 1.7, 0.95],
	[Vector3(-0.9, 0, 3.4), Vector2(0.9, 0.8), 1.2, 0.8],
]

func _rocks() -> void:
	var st := _start()
	for r in ROCKS:
		_outcrop(st, r[0], r[1], r[2], r[3])
	_show(st, _mat(0))

func _outcrop(st: SurfaceTool, c: Vector3, r: Vector2, h: float, w: float) -> void:
	var nx := int(ceil(r.x / w)) + 1
	var nz := int(ceil(r.y / (w * 0.87))) + 1
	for j in range(-nz, nz + 1):
		for i in range(-nx, nx + 1):
			var p := Vector2((i + (0.5 if posmod(j, 2) == 1 else 0.0)) * w, j * w * 0.87)
			p += Vector2(rng.randf_range(-0.2, 0.2), rng.randf_range(-0.2, 0.2)) * w
			var d := Vector2(p.x / r.x, p.y / r.y).length()
			if d > 1.0:
				continue
			var hh := h * (1.0 - 0.10 * d) * rng.randf_range(0.86, 1.04)
			if d > 0.62 and rng.randf() < 0.42:
				hh *= rng.randf_range(0.35, 0.75)
			var lean := Vector3(-p.x * 0.20 + rng.randf_range(-0.1, 0.1), 0, -p.y * 0.26 + rng.randf_range(-0.1, 0.1)) * (hh / h)
			_column(st, c + Vector3(p.x * 1.16, -0.8, p.y * 1.16), w * rng.randf_range(0.58, 0.74), hh + 0.8, lean, clampf(1.1 - d * 0.35 + rng.randf_range(-0.35, 0.2), 0.0, 1.0))

func _column(st: SurfaceTool, c: Vector3, r: float, h: float, lean: Vector3, moss: float) -> void:
	var k := rng.randi_range(5, 6)
	var a0 := rng.randf() * TAU
	var foot: Array = []
	var knee: Array = []
	var neck: Array = []
	var head: Array = []
	var tilt := Vector2(rng.randf_range(-0.16, 0.16), rng.randf_range(-0.05, 0.28))
	var bend := rng.randf_range(0.35, 0.70)
	for i in k:
		var a := a0 + (i + rng.randf_range(-0.22, 0.22)) * TAU / k
		var q := Vector3(cos(a), 0, sin(a)) * r * rng.randf_range(0.88, 1.12)
		foot.append(c + q * 1.26)
		knee.append(c + lean * bend + Vector3(0, h * (bend + rng.randf_range(-0.08, 0.08)), 0) + q * rng.randf_range(1.08, 1.20))
		var t := c + lean + Vector3(0, h, 0) + q * 0.92
		t.y -= q.x * tilt.x + q.z * tilt.y
		neck.append(t - Vector3(0, 0.10 + rng.randf() * 0.16, 0))
		head.append(c + lean + Vector3(0, t.y - c.y, 0) + q * rng.randf_range(0.70, 0.86))
	var mid := Vector3.ZERO
	for p in head:
		mid += p / k
	# COLOR.r = depth below the rim (1 = 2.6 m), g = how mossy, b = open to the sky
	for i in k:
		var j := (i + 1) % k
		var dk := clampf(((neck[i] as Vector3).y - (knee[i] as Vector3).y) / 2.6, 0.0, 1.0)
		var foot_c := Color(1.0, moss, 0.22)
		var knee_c := Color(dk, moss, 0.80)
		var rim_c := Color(0.02, moss, 1.0)
		var top_c := Color(0.0, moss, 1.0)
		_quad(st, foot[i], foot[j], knee[j], knee[i], foot_c, knee_c)
		_quad(st, knee[i], knee[j], neck[j], neck[i], knee_c, rim_c)
		_quad(st, neck[i], neck[j], head[j], head[i], rim_c, top_c)
		_tri(st, head[i], head[j], mid, top_c, top_c, top_c)

func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, low: Color, high: Color) -> void:
	_tri(st, a, b, c, low, low, high)
	_tri(st, a, c, d, low, high, high)

func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, ca: Color, cb: Color, cc: Color) -> void:
	var n := (c - a).cross(b - a).normalized()
	for e in [[a, ca], [b, cb], [c, cc]]:
		st.set_normal(n)
		st.set_color(e[1])
		st.add_vertex(e[0])

# ---------- the ground ----------
const SHORE := Rect2(3.0, -11.0, 15.0, 13.5)

# how far a spot is from the edge of the ground, in metres: more than 0 = on land
func _inland(p: Vector2) -> float:
	var c := SHORE.get_center()
	var e := SHORE.size / 2.0
	var a := (p - c).abs() - e + Vector2(2.6, 2.6)
	var d := 2.6 - Vector2(maxf(a.x, 0.0), maxf(a.y, 0.0)).length() - minf(maxf(a.x, a.y), 0.0)
	return d + sin(p.x * 1.3 + p.y * 0.7) * 0.35 + sin(p.y * 1.7 - p.x * 0.6 + 1.0) * 0.3

func _ground() -> void:
	var st := _start()
	var cell := 0.5
	var r := SHORE.grow(3.0)
	for j in int(r.size.y / cell):
		for i in int(r.size.x / cell):
			var q: Array = []
			for k in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
				var p: Vector2 = r.position + (Vector2(i, j) + k) * cell
				var d := _inland(p)
				var y := smoothstep(-1.2, 1.4, d) * 0.75 - 0.42 + sin(p.x * 0.9 + 1.0) * sin(p.y * 1.1) * 0.05
				q.append([Vector3(p.x, y, p.y), Color(clampf((p.x - SHORE.position.x) / SHORE.size.x, 0.0, 1.0), 0, 0)])
			for t in [[0, 1, 2], [0, 2, 3]]:
				for v in t:
					st.set_color(q[v][1])
					st.set_smooth_group(0)
					st.add_vertex(q[v][0])
	st.generate_normals()
	_show(st, _mat(1))

# ---------- made things ----------
func _made(tex: String, base: Color, rough: float, metal := 0.0) -> ShaderMaterial:
	var m := _mat(2)
	m.set_shader_parameter("mult_tex", _tex(tex))
	m.set_shader_parameter("base", base)
	m.set_shader_parameter("rough", rough)
	m.set_shader_parameter("metal", metal)
	return m

func _things() -> void:
	# a low wall of dressed blocks with worn edges
	var st := _start()
	for row in 3:
		var x := 3.2 + (0.35 if row == 1 else 0.0)
		while x < 7.4:
			var w := rng.randf_range(0.7, 1.05)
			_block(st, Vector3(x + w / 2.0, 0.3 + row * 0.52, 7.4 + rng.randf_range(-0.03, 0.03)), Vector3(w - 0.04, 0.50, 0.95), 0.05)
			x += w
	_show(st, _made("stone", Color(0.90, 0.76, 0.60), 0.85))
	# a stretch of planks
	st = _start()
	for i in 9:
		_block(st, Vector3(9.3 + rng.randf_range(-0.06, 0.06), 0.25 + rng.randf_range(-0.01, 0.01), 5.9 + i * 0.33), Vector3(3.0, 0.10, 0.30), 0.015)
	_show(st, _made("wood", Color(0.50, 0.35, 0.22), 0.8))
	# a brass drum
	st = _start()
	var ring := [[0.62, 0.0], [0.70, 0.06], [0.70, 0.18], [0.64, 0.24], [0.64, 0.95], [0.72, 1.02], [0.72, 1.14], [0.60, 1.20], [0.42, 1.38], [0.0, 1.44]]
	var n := 28
	for k in ring.size() - 1:
		for i in n:
			var pts: Array = []
			for e in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k + 1]]:
				var a: float = TAU * e[0] / n
				pts.append([Vector3(12.6 + cos(a) * ring[e[1]][0], 0.2 + ring[e[1]][1], 7.6 + sin(a) * ring[e[1]][0]), Vector2(a * 0.65, -ring[e[1]][1] + ring[e[1]][0]) * 0.5])
			for t in [[0, 1, 2], [0, 2, 3]]:
				for v in t:
					st.set_uv(pts[v][1])
					st.set_smooth_group(0)
					st.add_vertex(pts[v][0])
	st.generate_normals()
	_show(st, _made("metal", Color(0.72, 0.50, 0.22), 0.45, 0.35))
	# a canvas awning on nothing at all: only the cloth matters here
	st = _start()
	for i in 24:
		for j in 16:
			for e in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var u: float = (i + e[0]) / 24.0
				var v: float = (j + e[1]) / 16.0
				st.set_uv(Vector2(u * 3.0, v * 2.2) * 0.5)
				st.set_smooth_group(0)
				st.add_vertex(Vector3(14.4 + u * 3.0, 1.9 - v * 1.0 - sin(u * PI) * 0.18 - absf(sin(u * PI * 3.0)) * 0.07 * v, 6.2 + v * 2.0))
	st.generate_normals()
	_show(st, _made("cloth", Color(0.84, 0.77, 0.62), 0.9))

func _block(st: SurfaceTool, c: Vector3, size: Vector3, b: float) -> void:
	# a box with its edges cut off, the picture laid on every side at 2 metres a tile
	var e := size / 2.0
	var shift := Vector2(rng.randf(), rng.randf())
	for ax in 3:
		for s in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[ax] = s
			var u := Vector3.ZERO
			var v := Vector3.ZERO
			u[(ax + 1) % 3] = 1.0
			v[(ax + 2) % 3] = 1.0
			if ax == 0:
				u = Vector3(0, 0, 1)
				v = Vector3(0, 1, 0)
			elif ax == 1:
				u = Vector3(1, 0, 0)
				v = Vector3(0, 0, 1)
			else:
				u = Vector3(1, 0, 0)
				v = Vector3(0, 1, 0)
			var ring: Array = []
			for k in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				ring.append([k, c + n * e[ax] + u * k.x * (e.dot(u) - b) + v * k.y * (e.dot(v) - b)])
			_face(st, ring, n, u, v, c, shift)
			# the slanting strip along each edge, shared with the next side
			for k in 4:
				var a: Array = ring[k]
				var z: Array = ring[(k + 1) % 4]
				var out: Vector3 = (u * (a[0].x + z[0].x) + v * (a[0].y + z[0].y)) * 0.5
				if out.x + out.y + out.z < 0.0 and s < 0.0:
					continue
				var slip := (out - n) * b
				_face(st, [a, z, [z[0], z[1] + slip * 1.0], [a[0], a[1] + slip * 1.0]], (n + out).normalized(), u, v, c, shift)

	# and the eight little corners
	for k in 8:
		var q := Vector3(1.0 if k & 1 else -1.0, 1.0 if k & 2 else -1.0, 1.0 if k & 4 else -1.0)
		var a: Array = []
		for ax in 3:
			var p := c + q * (e - Vector3(b, b, b))
			p[ax] += q[ax] * b
			a.append([Vector2.ZERO, p])
		a.append(a[0])
		_face(st, a, q.normalized(), Vector3(1, 0, 0), Vector3(0, 1, 0), c, shift)

func _face(st: SurfaceTool, ring: Array, n: Vector3, u: Vector3, v: Vector3, c: Vector3, shift: Vector2) -> void:
	var flip: bool = ((ring[1][1] as Vector3) - (ring[0][1] as Vector3)).cross((ring[2][1] as Vector3) - (ring[0][1] as Vector3)).dot(n) > 0.0
	for k in ([0, 2, 1, 0, 3, 2] if flip else [0, 1, 2, 0, 2, 3]):
		var p: Vector3 = ring[k][1]
		st.set_normal(n)
		st.set_uv(Vector2((p - c).dot(u), -(p - c).dot(v)) * 0.5 + shift)
		st.add_vertex(p)

# ---------- the sea ----------
# COLOR.r = how far from the nearest rock or shore, 0 at the edge, 1 out where it is deep
func _sea() -> void:
	var st := _start()
	var cell := 0.6
	for j in range(-40, 34):
		for i in range(-52, 52):
			for e in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var p := Vector2(i + e[0], j + e[1]) * cell
				var d := -_inland(p)
				for r in ROCKS:
					var q := Vector2(p.x - r[0].x, p.y - r[0].z)
					var rr: Vector2 = r[1] * 1.16 + Vector2(r[3], r[3]) * 0.55
					d = minf(d, (Vector2(q.x / rr.x, q.y / rr.y).length() - 1.0) * minf(rr.x, rr.y))
				st.set_color(Color(clampf(d / 9.0, 0.0, 1.0), 0, 0))
				st.set_normal(Vector3.UP)
				st.add_vertex(Vector3(p.x, 0.0, p.y))
	_show(st, _mat(3))

func _process(_d: float) -> void:
	wait -= 1
	if wait > 0:
		return
	if shot != "":
		var dir := OS.get_environment("SHOT_DIR")
		if dir == "":
			dir = ProjectSettings.globalize_path("res://shots")
		DirAccess.make_dir_recursive_absolute(dir)
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, shot])
		shot = ""
	while not steps.is_empty():
		var s: Array = steps.pop_front()
		if s[0] == "snap":
			shot = s[1]
			_apply()
			wait = 4
			return
		if o.has(s[0]):
			o[s[0]] = float(s[1])
	get_tree().quit()
