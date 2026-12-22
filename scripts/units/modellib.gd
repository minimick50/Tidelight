class_name ModelLib
extends RefCounted
# Loads the Blender models (res://models/*.glb) and swaps their imported materials for the
# shared model shader, keeping each material's roughness, metal and glow.

const SHADER := preload("res://shaders/model3d.gdshader")
const PLANT := preload("res://shaders/plant3d.gdshader")
# the painted surface of each material, by the start of its name: [texture, strength, repeats per metre, edge lift, edge colour, moss]
const STONE := ["l_stone", 0.85, 0.5, 0.30, Vector3(0.035, 0.030, 0.024), 1.0]
const WOOD := ["l_wood", 0.80, 0.5, 0.35, Vector3(0.030, 0.020, 0.012), 0.6]
const METAL := ["l_metal", 0.75, 0.8, 0.45, Vector3(0.04, 0.03, 0.015), 0.0]
const CLOTH := ["l_cloth", 0.65, 0.8, 0.0, Vector3.ZERO, 0.0]
const SURFACES := {
	"stone": STONE, "cobble": STONE, "mortar": STONE, "rock": STONE, "flag": STONE, "kerb": STONE, "wall": STONE, "joint": STONE, "inlay": STONE,
	"lh": STONE, "coal": STONE, "slate": STONE, "roof": STONE, "barnacle": STONE, "marble": STONE, "tile": STONE, "mosaic": STONE, "bone": STONE, "coral": STONE, "plaster": STONE,
	"plank": WOOD, "timber": WOOD, "thatch": WOOD, "reed": WOOD, "shingle": WOOD,
	"wood": WOOD, "driftwood": WOOD, "bark": WOOD, "trunk": WOOD, "rope": WOOD,
	"brass": METAL, "bronze": METAL, "verdigris": METAL, "iron": METAL, "steel": METAL, "gold": METAL, "copper": METAL, "rust": METAL, "lead": METAL, "chain": METAL, "hull": METAL,
	"teal": CLOTH, "cream": CLOTH, "cloth": CLOTH, "navy": CLOTH, "leather": CLOTH, "boot": CLOTH, "yellow": CLOTH, "grey_cloth": CLOTH, "sock": CLOTH,
	"knit": CLOTH, "coat": CLOTH, "cap": CLOTH, "lining": CLOTH, "scarf": CLOTH, "sail": CLOTH, "canvas": CLOTH, "net": CLOTH, "ribbon": CLOTH,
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
	"plank_teal": [Vector3(0.26, 0.17, 0.10), 0.55, 0.625], "bell_green": [Vector3(0.62, 0.38, 0.12), 0.8, 0.53], "roof_tile": [Vector3(0.24, 0.10, 0.07), 0.5, 0.60],
}
static var _cache := {}
static var _mats := {}

static func has(name: String) -> bool:
	return ResourceLoader.exists("res://models/%s.glb" % name)

static func make(name: String) -> Node3D:
	var ps: PackedScene = _cache.get(name)
	if ps == null:
		var path := "res://models/%s.glb" % name
		if not ResourceLoader.exists(path):
			push_warning("missing model " + name)
			return Node3D.new()
		ps = load(path)
		_cache[name] = ps
	var n: Node3D = ps.instantiate()
	apply_mats(n)
	return n

static func apply_mats(root: Node) -> void:
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi
		for s in m.mesh.get_surface_count():
			var src = m.mesh.surface_get_material(s)
			if src is StandardMaterial3D:
				m.set_surface_override_material(s, shader_mat(src))

static func shader_mat(src: StandardMaterial3D) -> ShaderMaterial:
	var key := "%s|%.2f|%.2f|%s|%.2f" % [src.resource_name, src.roughness, src.metallic, src.emission, src.emission_energy_multiplier if src.emission_enabled else 0.0]
	if _mats.has(key):
		return _mats[key]
	if src.resource_name.begins_with("land_"):
		_mats[key] = Land.mat(src.resource_name.trim_prefix("land_"))
		return _mats[key]
	if src.resource_name == "fire" or src.resource_name == "fire_core":
		var ff := ShaderMaterial.new()
		ff.shader = preload("res://shaders/fire3d.gdshader")
		ff.set_shader_parameter("heart", 1.0 if src.resource_name == "fire_core" else 0.0)
		_mats[key] = ff
		return ff
	if src.resource_name == "fall":
		var fm := ShaderMaterial.new()
		fm.shader = preload("res://shaders/fall3d.gdshader")
		fm.set_shader_parameter("t_fleck", Art.tex("tex/l_fleck"))
		fm.set_shader_parameter("t_water", Art.tex("tex/l_water"))
		_mats[key] = fm
		return fm
	if src.resource_name == "still":
		# still water in rock pools and basins: a flat sheet at the water's height
		var pm := ShaderMaterial.new()
		pm.shader = preload("res://shaders/pool3d.gdshader")
		pm.set_shader_parameter("t_fleck", Art.tex("tex/l_fleck"))
		pm.set_shader_parameter("t_water", Art.tex("tex/l_water"))
		_mats[key] = pm
		return pm
	var sm := ShaderMaterial.new()
	if src.resource_name.begins_with("leaf") or src.resource_name.begins_with("petal"):
		# materials named leaf... or petal... move in the wind and let light through
		sm.shader = PLANT
		_mats[key] = sm
		return sm
	sm.shader = SHADER
	sm.set_shader_parameter("rough", src.roughness)
	sm.set_shader_parameter("metal", src.metallic)
	if src.emission_enabled:
		sm.set_shader_parameter("emit_col", src.emission)
		sm.set_shader_parameter("emit_k", src.emission_energy_multiplier)
	for k in SURFACES:
		if src.resource_name.begins_with(k):
			var q: Array = SURFACES[k]
			sm.set_shader_parameter("t_detail", Art.tex("tex/" + q[0]))
			sm.set_shader_parameter("detail_k", q[1])
			sm.set_shader_parameter("detail_scale", q[2])
			sm.set_shader_parameter("edge_k", q[3])
			sm.set_shader_parameter("edge_add", q[4])
			if q[5] > 0.0:
				sm.set_shader_parameter("t_moss", Art.tex("tex/l_moss"))
				sm.set_shader_parameter("t_fleck", Art.tex("tex/l_fleck"))
				sm.set_shader_parameter("mossy", q[5])
			break
	if WEAR.has(src.resource_name):
		var wr: Array = WEAR[src.resource_name]
		sm.set_shader_parameter("t_fleck", Art.tex("tex/l_fleck"))
		sm.set_shader_parameter("wear_col", wr[0])
		sm.set_shader_parameter("wear_k", wr[1])
		sm.set_shader_parameter("wear_at", wr[2])
	sm.set_shader_parameter("is_eye", 1.0 if src.resource_name.begins_with("eye") and src.emission_enabled else 0.0)
	_mats[key] = sm
	return sm

static func set_all(root: Node, param: String, v) -> void:
	for mi in root.find_children("*", "GeometryInstance3D", true, false):
		(mi as GeometryInstance3D).set_instance_shader_parameter(param, v)
