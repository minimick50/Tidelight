class_name Models
extends RefCounted
# Buildings and props for the home island. The shapes come from Blender; what the game has to light up or stretch is made here.

static var _ntex: Texture2D
static func noise_tex() -> Texture2D:
	if _ntex == null:
		_ntex = Art.tex("stage/noise")
	return _ntex

static var _rope: StandardMaterial3D
static func rope_mat() -> StandardMaterial3D:
	if _rope == null:
		_rope = StandardMaterial3D.new()
		_rope.albedo_color = Color(0.62, 0.50, 0.33)
		_rope.roughness = 0.95
	return _rope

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

# ---------- the lighthouse ----------
static func lighthouse(level: int) -> Dictionary:
	# made in Blender from the lighthouse_stages board (blender/buildings.py)
	var n := ModelLib.make("lighthouse_%d" % clampi(level, 1, 4))
	var lamp: Node3D = n.find_child("lamp", true, false)
	return {"node": n, "lamp_y": lamp.position.y if lamp else 6.0}

# ---------- small props ----------
static func lantern_post(stone := true) -> Dictionary:
	var n := ModelLib.make("lamppost" if stone else "lamppost_wood")
	var l: Node3D = n.find_child("light", true, false)
	return {"node": n, "light_y": l.position.y if l else 0.8}

static func ropes(list: Array) -> MeshInstance3D:
	var st := SurfaceTool.new()
	var c := cyl(0.035, 0.035, 1.0, 6)
	for r in list:
		var mid: Vector3 = (r[0] + r[1]) * 0.5 + Vector3(0, -0.14, 0)
		for seg in [[r[0], mid], [mid, r[1]]]:
			var v: Vector3 = seg[1] - seg[0]
			var up := v.normalized()
			var side := up.cross(Vector3.UP if absf(up.y) < 0.95 else Vector3.RIGHT).normalized()
			st.append_from(c, 0, Transform3D(Basis(side, up * v.length(), side.cross(up)), (seg[0] + seg[1]) * 0.5))
	return mi(st.commit(), rope_mat())

static func crate(s := 0.6) -> Node3D:
	var n := ModelLib.make("crate")
	n.scale = Vector3.ONE * (s / 0.6)
	return n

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
	ring.rings = 48
	# a line of gold four centimetres wide: eight sides are as round as anybody can see
	ring.ring_segments = 8
	var rm := StandardMaterial3D.new()
	rm.albedo_color = Color(0.95, 0.75, 0.40)
	rm.metallic = 0.8
	rm.roughness = 0.35
	rm.emission_enabled = true
	rm.emission = Color(1.0, 0.72, 0.35)
	rm.emission_energy_multiplier = 0.0
	var rn := mi(ring, rm, Vector3(0, h - 0.13, 0), root)
	rn.scale = Vector3(1, 0.3, 1)
	rn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return {"node": root, "ring": rn, "ring_mat": rm, "top": h - 0.14}

