@tool
extends EditorScenePostImport
# Runs while tools/finish.sh has Godot read the models that came out of Blender. It puts in the meshes that
# blender/slim.py prepared, together with their simpler versions for far away, in place of the ones Godot made.

const COMP := {5123: 2, 5125: 4, 5126: 4, 5121: 1}

func _post_import(scene: Node) -> Object:
	var bytes := FileAccess.get_file_as_bytes(get_source_file())
	var n := bytes.decode_u32(12)
	var j: Dictionary = JSON.parse_string(bytes.slice(20, 20 + n).get_string_from_utf8())
	if not j.asset.get("extras", {}).has("slim"):
		return scene
	var at := 20 + n + 8
	var raw := func(i: int) -> PackedByteArray:
		var a: Dictionary = j.accessors[i]
		var v: Dictionary = j.bufferViews[int(a.bufferView)]
		var o := at + int(v.byteOffset)
		return bytes.slice(o, o + int(v.byteLength))
	var by_name := {}
	for m in j.meshes:
		by_name[str(m.name)] = m
	var model := get_source_file().get_file().get_basename()
	for mi in scene.find_children("*", "MeshInstance3D", true, false) + ([scene] if scene is MeshInstance3D else []):
		var nm := str(mi.mesh.resource_name).trim_prefix(model + "_")
		if not by_name.has(nm):
			push_error("%s: no mesh called %s" % [model, nm])
			continue
		var out := ArrayMesh.new()
		out.resource_name = nm
		for p in by_name[nm].primitives:
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			var t: Dictionary = p.attributes
			arr[Mesh.ARRAY_VERTEX] = raw.call(int(t.POSITION)).to_vector3_array()
			arr[Mesh.ARRAY_NORMAL] = raw.call(int(t.NORMAL)).to_vector3_array()
			if t.has("TEXCOORD_0"):
				arr[Mesh.ARRAY_TEX_UV] = raw.call(int(t.TEXCOORD_0)).to_vector2_array()
			if t.has("TEXCOORD_1"):
				arr[Mesh.ARRAY_TEX_UV2] = raw.call(int(t.TEXCOORD_1)).to_vector2_array()
			if t.has("COLOR_0"):
				var c: PackedByteArray = raw.call(int(t.COLOR_0))
				var img := Image.create_from_data(c.size() / 4, 1, false, Image.FORMAT_RGBA8, c) if c.size() / 4 <= 16384 else _tall(c)
				img.convert(Image.FORMAT_RGBAF)
				# a hair brighter, so that the engine rounds each one back down to the number it was
				img.adjust_bcs(1.0008, 1.0, 1.0)
				arr[Mesh.ARRAY_COLOR] = img.get_data().slice(0, c.size() * 4).to_color_array()
			arr[Mesh.ARRAY_INDEX] = _turned(raw.call(int(p.indices)).to_int32_array())
			var lods := {}
			for l in p.get("extras", {}).get("lods", []):
				lods[float(l[0])] = _turned(raw.call(int(l[1])).to_int32_array())
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], lods, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
			var mat := StandardMaterial3D.new()
			mat.resource_name = str(j.materials[int(p.material)].name)
			out.surface_set_material(out.get_surface_count() - 1, mat)
		mi.mesh = out
	return scene

func _tall(c: PackedByteArray) -> Image:
	var full := c.duplicate()
	var rows := ceili(c.size() / 4.0 / 4096.0)
	full.resize(rows * 4096 * 4)
	return Image.create_from_data(4096, rows, false, Image.FORMAT_RGBA8, full)

# glTF goes round a face the other way
func _turned(ix: PackedInt32Array) -> PackedInt32Array:
	for i in range(0, ix.size(), 3):
		var k := ix[i + 1]
		ix[i + 1] = ix[i + 2]
		ix[i + 2] = k
	return ix
