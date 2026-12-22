class_name Models
extends RefCounted
# Buildings and props for the island, built from simple shapes and the island's own materials.

static var mats := {}

static func mat(name: String) -> Material:
	if mats.has(name):
		return mats[name]
	var m: Material
	match name:
		"blocks":
			m = _stone(1, Color(0.74, 0.68, 0.58), Color(0.60, 0.56, 0.50))
		"blocks_w":
			m = _stone(2, Color(0.74, 0.68, 0.58), Color(0.60, 0.56, 0.50))
		"blocks_dark":
			m = _stone(1, Color(0.52, 0.52, 0.54), Color(0.42, 0.43, 0.46))
		"cobble":
			m = _stone(0, Color(0.74, 0.63, 0.50), Color(0.58, 0.52, 0.46))
		"lh_stone":
			m = _stone(1, Color(0.86, 0.82, 0.74), Color(0.74, 0.70, 0.64))
			(m as ShaderMaterial).set_shader_parameter("moss_amount", 0.25)
		"rock":
			var r := ShaderMaterial.new()
			r.shader = preload("res://shaders/rock3d.gdshader")
			r.set_shader_parameter("rock_tex", Art.tex("tex/rock"))
			r.set_shader_parameter("noise_tex", noise_tex())
			r.set_shader_parameter("moss_amount", 0.7)
			m = r
		"wood":
			m = _std(Art.tex("tex/wood"), Color(0.75, 0.62, 0.50), 0.85, 0.0, Vector3(1, 1, 1))
		"wood_dark":
			m = _std(Art.tex("tex/wood"), Color(0.42, 0.33, 0.27), 0.85, 0.0, Vector3(1, 1, 1))
		"brass":
			m = _std(Art.tex("tex/brass"), Color(1.0, 0.82, 0.55), 0.38, 0.85, Vector3(2, 2, 2))
		"copper":
			m = _std(null, Color(0.30, 0.22, 0.15), 0.45, 0.7, Vector3.ONE)
		"slate":
			m = _std(null, Color(0.27, 0.30, 0.36), 0.75, 0.0, Vector3.ONE)
		"teal_cloth":
			var c := _std(null, Color(0.16, 0.45, 0.45), 0.9, 0.0, Vector3.ONE)
			c.cull_mode = BaseMaterial3D.CULL_DISABLED
			m = c
		"rope":
			m = _std(null, Color(0.62, 0.50, 0.33), 0.95, 0.0, Vector3.ONE)
		"glass":
			var g := StandardMaterial3D.new()
			g.albedo_color = Color(1.0, 0.78, 0.42)
			g.emission_enabled = true
			g.emission = Color(1.0, 0.68, 0.30)
			g.emission_energy_multiplier = 0.4
			g.roughness = 0.2
			m = g
		"window":
			var w := StandardMaterial3D.new()
			w.albedo_color = Color(0.25, 0.2, 0.14)
			w.emission_enabled = true
			w.emission = Color(1.0, 0.62, 0.28)
			w.emission_energy_multiplier = 0.15
			m = w
		"dark":
			m = _std(null, Color(0.10, 0.09, 0.08), 0.9, 0.0, Vector3.ONE)
		"forge":
			var f := StandardMaterial3D.new()
			f.albedo_color = Color(1.0, 0.5, 0.2)
			f.emission_enabled = true
			f.emission = Color(1.0, 0.45, 0.15)
			f.emission_energy_multiplier = 3.0
			m = f
		"sand":
			m = _std(null, Color(0.72, 0.64, 0.48), 0.95, 0.0, Vector3.ONE)
	mats[name] = m
	return m

static func _stone(mode: int, a: Color, b: Color) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/stone3d.gdshader")
	m.set_shader_parameter("mode", mode)
	m.set_shader_parameter("stone_a", a)
	m.set_shader_parameter("stone_b", b)
	m.set_shader_parameter("noise_tex", noise_tex())
	m.set_shader_parameter("detail_tex", Art.tex("tex/stonewall"))
	return m

static func _std(tex: Texture2D, col: Color, rough: float, metal: float, uv: Vector3) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	if tex:
		m.albedo_texture = tex
		m.uv1_triplanar = true
		m.uv1_scale = uv * 0.5
	m.roughness = rough
	m.metallic = metal
	return m

static var _ntex: Texture2D
static func noise_tex() -> Texture2D:
	if _ntex == null:
		_ntex = Art.tex("stage/noise")
	return _ntex

static func mi(mesh: Mesh, m: Material, pos := Vector3.ZERO, parent: Node = null) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.position = pos
	if parent:
		parent.add_child(n)
	return n

static func cyl(r_top: float, r_bot: float, h: float, segs := 24) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r_top
	c.bottom_radius = r_bot
	c.height = h
	c.radial_segments = segs
	c.rings = 1
	return c

static func box(size: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = size
	return b

# block-stone material scaled to a cylinder's size in metres
static func blocks_for(base: String, circ: float, h: float) -> ShaderMaterial:
	var m: ShaderMaterial = (mat(base) as ShaderMaterial).duplicate()
	m.set_shader_parameter("uv_scale", Vector2(circ, h))
	return m

# ---------- the lighthouse ----------
static func lighthouse(level: int) -> Dictionary:
	# made in Blender from the lighthouse_stages board (blender/buildings.py)
	var n := ModelLib.make("lighthouse_%d" % clampi(level, 1, 4))
	var lamp: Node3D = n.find_child("lamp", true, false)
	return {"node": n, "windows": [], "lamp_y": lamp.position.y if lamp else 6.0}

# ---------- the Keeper's cottage, built against the lighthouse ----------
static func cottage() -> Dictionary:
	return {"node": ModelLib.make("cottage"), "windows": []}

# ---------- the workshop ----------
static func workshop() -> Dictionary:
	var n := ModelLib.make("workshop")
	return {"node": n, "forge": n.find_child("forge", true, false)}

# ---------- small props ----------
static func lantern_post(stone := true) -> Dictionary:
	var n := ModelLib.make("lamppost" if stone else "lamppost_wood")
	var l: Node3D = n.find_child("light", true, false)
	return {"node": n, "glass": null, "light_y": l.position.y if l else 0.8}

static func bollard() -> Node3D:
	return ModelLib.make("bollard")

static func rope(a: Vector3, b: Vector3, parent: Node) -> void:
	var mid := (a + b) * 0.5 + Vector3(0, -0.14, 0)
	for seg in [[a, mid], [mid, b]]:
		var p: Vector3 = seg[0]
		var q: Vector3 = seg[1]
		var l := p.distance_to(q)
		var c := mi(cyl(0.035, 0.035, l, 6), mat("rope"), (p + q) * 0.5, parent)
		c.look_at_from_position((p + q) * 0.5, q, Vector3.UP if absf((q - p).normalized().y) < 0.95 else Vector3.RIGHT)
		c.rotate_object_local(Vector3.RIGHT, PI * 0.5)

static func flag(_h: float) -> Node3D:
	return ModelLib.make("flagpole")

static func crate(s := 0.6) -> Node3D:
	var n := ModelLib.make("crate")
	n.scale = Vector3.ONE * (s / 0.6)
	return n

static func barrel() -> Node3D:
	return ModelLib.make("barrel")

# ---------- a build pad: a round stone plinth with a brass ring ----------
static func pad(platform := false) -> Dictionary:
	# the stones are a Blender model; the brass ring stays here so the game can light it up
	var root := Node3D.new()
	var r := 2.4 if platform else 1.05
	var h := 0.5 if not platform else 0.35
	var stones := ModelLib.make("pad_platform" if platform else "pad")
	root.add_child(stones)
	if platform:
		stones.position.y = h - 0.14 - 0.21
	var ring := TorusMesh.new()
	ring.inner_radius = r * 0.62
	ring.outer_radius = r * 0.66
	ring.rings = 40
	var rm := StandardMaterial3D.new()
	rm.albedo_color = Color(0.95, 0.75, 0.40)
	rm.metallic = 0.8
	rm.roughness = 0.35
	rm.emission_enabled = true
	rm.emission = Color(1.0, 0.72, 0.35)
	rm.emission_energy_multiplier = 0.0
	var rn := mi(ring, rm, Vector3(0, h - 0.13, 0), root)
	rn.scale = Vector3(1, 0.3, 1)
	return {"node": root, "ring_mat": rm, "top": h - 0.14}

