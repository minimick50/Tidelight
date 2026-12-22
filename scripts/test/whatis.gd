extends Node
# Lists what is drawn near a spot: "--test-whatis=<shooter step>;x;z;radius"
func run(main, arg: String) -> void:
	var a := arg.split(";")
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	await sh.run(main, a[0])
	var at := Vector2(float(a[1]), float(a[2]))
	var r := float(a[3])
	for n in main.find_children("*", "GeometryInstance3D", true, false):
		if not n.is_visible_in_tree():
			continue
		if n is MultiMeshInstance3D and n.multimesh:
			for i in n.multimesh.instance_count:
				var t: Transform3D = n.global_transform * n.multimesh.get_instance_transform(i)
				if Vector2(t.origin.x, t.origin.z).distance_to(at) < r and t.basis.x.length() > 0.02:
					print("multi ", n.get_path(), " #", i, " at ", t.origin.snappedf(0.1), " scale ", t.basis.get_scale().snappedf(0.01), " mat ", n.material_override.shader.resource_path if n.material_override is ShaderMaterial else "-", " mesh ", n.multimesh.mesh)
		else:
			var b: AABB = n.global_transform * n.get_aabb()
			var c := b.get_center()
			if Vector2(c.x, c.z).distance_to(at) < r or b.grow(-0.01).has_point(Vector3(at.x, clampf(0.0, b.position.y, b.end.y), at.y)) and b.size.x < 60.0:
				print("mesh ", n.get_path(), " centre ", c.snappedf(0.1), " size ", b.size.snappedf(0.1))
