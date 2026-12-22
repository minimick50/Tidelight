extends Node
# What the scene is made of: triangles, surfaces and vertices by kind of thing.
#   godot --headless --path . -- "--test-census=night=39"     (steps as in shooter.gd)
var main

func tris(m: Mesh) -> Vector3i:
	var t := 0
	var v := 0
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s)
		v += a[Mesh.ARRAY_VERTEX].size()
		t += (a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] else a[Mesh.ARRAY_VERTEX].size()) / 3
	return Vector3i(t, v, m.get_surface_count())

func run(m, spec: String) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	await sh.run(main, spec)
	var g := {}
	var seen := {}
	for n in main.find_children("*", "GeometryInstance3D", true, false):
		if not n.is_visible_in_tree():
			continue
		var mesh: Mesh = null
		var k := 1
		if n is MeshInstance3D:
			mesh = n.mesh
		elif n is MultiMeshInstance3D:
			mesh = n.multimesh.mesh
			k = n.multimesh.visible_instance_count if n.multimesh.visible_instance_count >= 0 else n.multimesh.instance_count
		if mesh == null:
			continue
		if not seen.has(mesh):
			seen[mesh] = tris(mesh)
		var q: Vector3i = seen[mesh]
		var path := mesh.resource_path.get_file()
		var name: String = path.get_slice(".scn", 0) if ".scn" in path else ("(made in code) " + n.get_parent().name.rstrip("0123456789@"))
		if n is MultiMeshInstance3D:
			name = "multi: " + ("plants" if path.begins_with("pl_") else name)
		elif name.begins_with("lvl_") or name == "island":
			name += "/" + str(n.name)
		var e: Array = g.get(name, [0, 0, 0, 0, false])
		e[0] += q.x * k
		e[1] += q.y
		e[2] += q.z
		e[3] += 1
		e[4] = n.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g[name] = e
	var ks := g.keys()
	ks.sort_custom(func(a, b): return g[a][0] > g[b][0])
	var tot := [0, 0, 0]
	for k in ks:
		for i in 3:
			tot[i] += g[k][[0, 2, 3][i]]
	print("CENSUS ", spec, "  triangles %.2fM  surfaces %d  things %d" % [tot[0] / 1e6, tot[1], tot[2]])
	for k in ks.slice(0, 34):
		print("   %-44s tris %7d  surfaces %4d  things %4d%s" % [k, g[k][0], g[k][2], g[k][3], "  casts" if g[k][4] else ""])
