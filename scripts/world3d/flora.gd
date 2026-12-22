class_name Flora
extends Node3D
# Every plant on an island, drawn in batches. Where they grow was decided in Blender (blender/nature.py, Garden)
# and written to data/flora/<name>.bin: a list of kinds, then ten numbers for each plant.

const CELL := 14.0
const SMALL := ["pl_grass_a", "pl_grass_b", "pl_grass_c", "pl_moss_a", "pl_moss_c", "pl_weed_a"]

var flowers: Array[Vector3] = []
var count := 0

func grow(name: String) -> void:
	var path := "res://data/flora/%s.bin" % name
	if not FileAccess.file_exists(path):
		return
	var f := FileAccess.open(path, FileAccess.READ)
	var head: Dictionary = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var kinds := head.keys()
	kinds.sort()
	for k in kinds:
		var n := int(head[k])
		var a := f.get_buffer(n * 40).to_float32_array()
		_batch(k, a, n)
		count += n

func _batch(kind: String, a: PackedFloat32Array, n: int) -> void:
	var src := _mesh_of(kind)
	if src.is_empty():
		return
	# split into squares so whatever is off the screen is not drawn
	var cells := {}
	for i in n:
		var c := Vector2i(floori(a[i * 10] / CELL), floori(a[i * 10 + 2] / CELL))
		if not cells.has(c):
			cells[c] = PackedInt32Array()
		cells[c].append(i)
		if kind.begins_with("pl_flower"):
			flowers.append(Vector3(a[i * 10], a[i * 10 + 1] + 0.3, a[i * 10 + 2]))
	for c in cells:
		var ids: PackedInt32Array = cells[c]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = src.mesh
		mm.instance_count = ids.size()
		for j in ids.size():
			var o := ids[j] * 10
			var b := Basis.from_euler(Vector3(a[o + 5], a[o + 3], a[o + 6])).scaled(Vector3.ONE * a[o + 4])
			mm.set_instance_transform(j, Transform3D(b, Vector3(a[o], a[o + 1], a[o + 2])))
			mm.set_instance_color(j, Color(a[o + 7], a[o + 8], a[o + 9]))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		if kind in SMALL:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)

static var _cache := {}
func _mesh_of(kind: String) -> Dictionary:
	if _cache.has(kind):
		return _cache[kind]
	var out := {}
	if ModelLib.has(kind):
		var m := ModelLib.make(kind)
		var l := m.find_children("*", "MeshInstance3D", true, false)
		if m is MeshInstance3D:
			l.push_front(m)
		if not l.is_empty():
			var mi: MeshInstance3D = l[0]
			var mesh: Mesh = mi.mesh.duplicate()
			for s in mesh.get_surface_count():
				mesh.surface_set_material(s, mi.get_surface_override_material(s))
			out = {"mesh": mesh}
		m.free()
	_cache[kind] = out
	return out
