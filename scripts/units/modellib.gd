class_name ModelLib
extends RefCounted
# Loads the Blender models (res://models/*.scn) and gives them the game's own shaders. Everything but ground, leaves, water
# and fire shares one material: blender/slim.py numbers the materials (data/palette.json), and table() below says what each
# number looks like.

const PLANT := preload("res://shaders/plant3d.gdshader")
# the painted surface of each material, by the start of its name: [texture, strength, repeats per metre, edge lift, edge colour, moss]
const LAYERS := ["l_stone", "l_wood", "l_metal", "l_cloth"]
const STONE := ["l_stone", 0.85, 0.5, 0.30, Vector3(0.035, 0.030, 0.024), 1.0]
const WOOD := ["l_wood", 0.80, 0.5, 0.35, Vector3(0.030, 0.020, 0.012), 0.6]
const METAL := ["l_metal", 0.75, 0.8, 0.45, Vector3(0.04, 0.03, 0.015), 0.0]
const CLOTH := ["l_cloth", 0.65, 0.8, 0.0, Vector3.ZERO, 0.0]
const SURFACES := {
	"stone": STONE, "cobble": STONE, "mortar": STONE, "rock": STONE, "flag": STONE, "kerb": STONE, "wall": STONE, "joint": STONE, "inlay": STONE,
	"lh": STONE, "coal": STONE, "slate": STONE, "roof": STONE, "barnacle": STONE, "marble": STONE, "tile": STONE, "mosaic": STONE, "bone": STONE, "coral": STONE, "plaster": STONE, "ruin": STONE, "statue": STONE,
	"sandstone": STONE, "terracotta": STONE, "clay": STONE, "brick": STONE, "chalk": STONE,
	"plank": WOOD, "timber": WOOD, "thatch": WOOD, "reed": WOOD, "shingle": WOOD,
	"wood": WOOD, "mask": WOOD, "driftwood": WOOD, "bark": WOOD, "trunk": WOOD, "rope": WOOD, "wicker": WOOD, "twig": WOOD, "straw": WOOD, "cork": WOOD, "door_red": WOOD, "gable_red": WOOD,
	"metal": METAL, "brass": METAL, "bronze": METAL, "verdigris": METAL, "iron": METAL, "steel": METAL, "gold": METAL, "copper": METAL, "rust": METAL, "lead": METAL, "chain": METAL, "hull": METAL, "whale": METAL,
	"teal": CLOTH, "cream": CLOTH, "cloth": CLOTH, "navy": CLOTH, "leather": CLOTH, "boot": CLOTH, "yellow": CLOTH, "grey_cloth": CLOTH, "sock": CLOTH,
	"knit": CLOTH, "coat": CLOTH, "cap": CLOTH, "lining": CLOTH, "scarf": CLOTH, "sail": CLOTH, "canvas": CLOTH, "net": CLOTH, "ribbon": CLOTH, "wool": CLOTH, "quilt": CLOTH, "apron": CLOTH, "trouser": CLOTH, "velvet": CLOTH, "vest": CLOTH,
	"shell": STONE, "horn": WOOD, "spike": STONE, "bell": METAL, "silver": METAL, "float": WOOD, "wing": CLOTH, "urchin": STONE, "flesh": CLOTH,
}
# old paint: the colour that shows through, how strongly, and how much of it stays covered
const WEAR := {
	"shell_teal": [Vector3(0.34, 0.115, 0.035), 0.85, 0.585], "shell_rust": [Vector3(0.46, 0.24, 0.10), 0.6, 0.62], "shell_dark": [Vector3(0.34, 0.14, 0.06), 0.6, 0.58],
	"shell_tip": [Vector3(0.36, 0.15, 0.05), 0.5, 0.62], "shell_red": [Vector3(0.10, 0.26, 0.24), 0.75, 0.60], "shell_orange": [Vector3(0.62, 0.50, 0.34), 0.6, 0.60],
	"shell_slate": [Vector3(0.14, 0.27, 0.28), 0.35, 0.65], "shell_slate2": [Vector3(0.30, 0.16, 0.08), 0.35, 0.65], "shell_cream": [Vector3(0.50, 0.22, 0.10), 0.5, 0.62], "spike": [Vector3(0.36, 0.16, 0.06), 0.5, 0.62], "flesh_red": [Vector3(0.40, 0.16, 0.08), 0.5, 0.60],
	"float_red": [Vector3(0.85, 0.75, 0.60), 0.8, 0.58], "white": [Vector3(0.62, 0.34, 0.16), 0.6, 0.60], "wing": [Vector3(0.62, 0.50, 0.34), 0.5, 0.56],
	"coat_navy": [Vector3(0.30, 0.33, 0.36), 0.16, 0.62], "yellow": [Vector3(0.62, 0.36, 0.08), 0.35, 0.60],
	"wood_teal": [Vector3(0.36, 0.22, 0.12), 0.6, 0.60], "wood_orange": [Vector3(0.36, 0.22, 0.12), 0.6, 0.60],
	"plank_teal": [Vector3(0.26, 0.17, 0.10), 0.55, 0.625], "shell_whale": [Vector3(0.40, 0.42, 0.50), 0.55, 0.60], "hull_skin": [Vector3(0.52, 0.215, 0.070), 0.85, 0.57], "rust": [Vector3(0.62, 0.27, 0.08), 0.8, 0.56], "bell_green": [Vector3(0.62, 0.38, 0.12), 0.8, 0.53], "roof_tile": [Vector3(0.24, 0.10, 0.07), 0.5, 0.60],
}
static var _cache := {}
static var _mats := {}

static func has(name: String) -> bool:
	return ResourceLoader.exists("res://models/%s.scn" % name)

static func make(name: String) -> Node3D:
	var ps: PackedScene = _cache.get(name)
	if ps == null:
		var path := "res://models/%s.scn" % name
		if not ResourceLoader.exists(path):
			push_warning("missing model " + name)
			return Node3D.new()
		ps = load(path)
		_cache[name] = ps
		# the meshes are shared by every copy, so their materials are set once
		var first := ps.instantiate()
		for mi in first.find_children("*", "MeshInstance3D", true, false) + ([first] if first is MeshInstance3D else []):
			var mesh: Mesh = (mi as MeshInstance3D).mesh
			for s in mesh.get_surface_count():
				mesh.surface_set_material(s, _mat(mesh.surface_get_material(s).resource_name))
		first.free()
	return ps.instantiate()

# many copies of a model that has only one piece, drawn in one go
static func many(name: String, at: Array) -> MultiMeshInstance3D:
	var one := make(name)
	var piece: MeshInstance3D = one if one is MeshInstance3D else one.find_children("*", "MeshInstance3D", true, false)[0]
	var inner := piece.transform
	var p := piece.get_parent()
	while p is Node3D and piece != one:
		inner = (p as Node3D).transform * inner
		p = p.get_parent()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = piece.mesh
	mm.instance_count = at.size()
	for i in at.size():
		mm.set_instance_transform(i, at[i] * inner)
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	one.free()
	return n

static func _mat(name: String) -> ShaderMaterial:
	if _mats.has(name):
		return _mats[name]
	var m := ShaderMaterial.new()
	if name == "all":
		m = painted()
	elif name.begins_with("land_"):
		m = Land.mat(name.trim_prefix("land_"))
	elif name == "fire" or name == "fire_core":
		m.shader = preload("res://shaders/fire3d.gdshader")
		m.set_shader_parameter("heart", 1.0 if name == "fire_core" else 0.0)
	elif name == "fall" or name == "still":
		# falling water, and still water in rock pools and basins: a flat sheet at the water's height
		m.shader = preload("res://shaders/fall3d.gdshader") if name == "fall" else preload("res://shaders/pool3d.gdshader")
		m.set_shader_parameter("t_fleck", Art.tex("tex/l_fleck"))
		m.set_shader_parameter("t_water", Art.tex("tex/l_water"))
	elif name.begins_with("leaf") or name.begins_with("petal"):
		# these move in the wind and let light through
		m.shader = PLANT
	else:
		push_warning("a model with a material of its own: %s (run blender/slim.py on it)" % name)
	_mats[name] = m
	return m

# the one material for wood, stone, metal, cloth, shell, skin and lamps
static func painted() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/model3d.gdshader")
	m.set_shader_parameter("table", table())
	m.set_shader_parameter("t_moss", Art.tex("tex/l_moss"))
	m.set_shader_parameter("t_fleck", Art.tex("tex/l_fleck"))
	var layers: Array[Image] = []
	for t in LAYERS:
		var img := Art.tex("tex/" + t).get_image()
		if img:
			layers.append(img)
	if layers.size() == LAYERS.size():
		var arr := Texture2DArray.new()
		if layers.any(func(l): return l.get_format() != layers[0].get_format() or l.get_size() != layers[0].get_size()):
			# someone has put a picture of their own in the art folder
			for l in layers:
				l.decompress()
				l.convert(Image.FORMAT_RGBA8)
				l.resize(512, 512)
				l.generate_mipmaps()
		arr.create_from_images(layers)
		m.set_shader_parameter("t_detail", arr)
	return m

static func table() -> PackedVector4Array:
	var out := PackedVector4Array()
	out.resize(1000)
	var rows: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for i in rows.size():
		var r: Dictionary = rows[i]
		var n: String = r.name
		var o := i * 5
		out[o] = Vector4(r.rough, r.metal, 0.0, 0.5)
		for k in SURFACES:
			if n.begins_with(k):
				var q: Array = SURFACES[k]
				out[o] = Vector4(r.rough, r.metal, q[1], q[2])
				out[o + 1] = Vector4(LAYERS.find(q[0]), q[3], q[5], 0.0)
				out[o + 2] = Vector4(q[4].x, q[4].y, q[4].z, 0.0)
				break
		if WEAR.has(n):
			var w: Array = WEAR[n]
			out[o + 2].w = w[2]
			out[o + 3] = Vector4(w[0].x, w[0].y, w[0].z, w[1])
		out[o + 4] = Vector4(r.glow[0], r.glow[1], r.glow[2], r.glow_k)
		if n.begins_with("eye") and r.glow_k > 0.0:
			out[o + 1].w = 1.0
	return out

static func set_all(root: Node, param: String, v) -> void:
	for mi in root.find_children("*", "GeometryInstance3D", true, false):
		set_one(mi, param, v, root)

# one piece alone, or (root) one of all the pieces of something. With OpenGL (OldCards) nothing has any settings to begin with, and what is
# given some gets a material of its own, one for all its pieces
static func set_one(mi: GeometryInstance3D, param: String, v, root: Node = null) -> void:
	if not OldCards.here:
		mi.set_instance_shader_parameter(param, v)
		return
	if not mi is MeshInstance3D or mi.mesh == null:
		return
	var own: ShaderMaterial = mi.get_meta("own") if mi.has_meta("own") else null
	if own == null or root == null and not mi.has_meta("alone"):
		var all := _mat("all")
		var its: Array = range(mi.mesh.get_surface_count()).filter(func(s): return mi.mesh.surface_get_material(s) == all)
		if its.is_empty():
			return
		if root == null:
			own = (own if own else all).duplicate()
			mi.set_meta("alone", true)
		else:
			if not root.has_meta("shared"):
				root.set_meta("shared", all.duplicate())
			own = root.get_meta("shared")
		mi.set_meta("own", own)
		for s in its:
			mi.set_surface_override_material(s, own)
	own.set_shader_parameter(param, v)
