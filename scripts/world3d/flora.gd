class_name Flora
extends Node3D
# Every plant on an island, drawn in batches. Where they grow was decided in Blender (blender/nature.py, Garden)
# and written to data/flora/<name>.bin: a list of kinds, then ten numbers for each plant. <name>_wild.bin has the trees
# and the drifts of flowers (blender/wild.py).

const CELL := 24.0
const FEW := 9000                 # all of a kind together have no more triangles than this: not worth splitting up
const TALL := ["pl_shrub", "pl_pine", "pl_oak", "pl_palm", "pl_bare", "lm_"]      # these would stick out of a cloud
const SMALL := ["pl_grass_a", "pl_grass_b", "pl_grass_c", "pl_moss_a", "pl_moss_c", "pl_weed_a", "lm_pebbles", "lm_shells", "lm_wrack"]

var flowers: Array[Vector3] = []
var count := 0
var under := {}                   # parts of the map that are still closed (a list of zones) -> what is tall there, not drawn until they are open

# parts: for a place on the map, the zones whose clouds lie over it
func grow(name: String, parts := Callable()) -> void:
	var all := {}
	for file in [name, name + "_wild"]:
		var f := Gfx.unpack("res://data/flora/%s.bin" % file)
		if f == null:
			continue
		var head: Dictionary = JSON.parse_string((f.get_data(f.get_32())[1] as PackedByteArray).get_string_from_utf8())
		var kinds := head.keys()
		kinds.sort()
		for k in kinds:
			var a := (f.get_data(int(head[k]) * 40)[1] as PackedByteArray).to_float32_array()
			if all.has(k):
				a.append_array(all[k])
			all[k] = a
	for k in all:
		var n: int = all[k].size() / 10
		_batch(k, all[k], n, parts if TALL.any(func(t): return k.begins_with(t)) else Callable())
		count += n

# what is tall shows only where the clouds have gone
func uncover(open: Dictionary) -> void:
	for zones in under:
		for m in under[zones]:
			m.visible = zones.all(func(z): return open.get(z, false))

func _batch(kind: String, a: PackedFloat32Array, n: int, parts: Callable) -> void:
	var src := _mesh_of(kind)
	if src.is_empty():
		return
	# split into squares so whatever is off the screen is not drawn
	var tris: int = 0
	for s in src.mesh.get_surface_count():
		tris += (src.mesh as ArrayMesh).surface_get_array_index_len(s) / 3
	var side := CELL if n * tris > FEW else 1000.0
	var cells := {}
	for i in n:
		var c := [Vector2i(roundi(a[i * 10] / side), roundi(a[i * 10 + 2] / side)), [] if parts.is_null() else parts.call(a[i * 10], a[i * 10 + 2])]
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
		if not c[1].is_empty():
			under.get_or_add(c[1], []).append(mi)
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
			out = {"mesh": (l[0] as MeshInstance3D).mesh}
		m.free()
	_cache[kind] = out
	return out
