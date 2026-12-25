extends SceneTree
# How much detail everything has, for tools/dev/quality.sh:  godot --headless --path . -s res://tools/dev/quality.gd -- <out.json>
# For every model: triangles in full, triangles of the versions used from afar (at five distances), corners, bones, movements.
const FAR := [0.01, 0.03, 0.1, 0.3, 1.0]

func _init() -> void:
	var out := {}
	for f in DirAccess.get_files_at("res://models"):
		if not f.ends_with(".scn"):
			continue
		var n: Node = (load("res://models/" + f) as PackedScene).instantiate()
		var full := 0
		var corners := 0
		var far := [0, 0, 0, 0, 0]
		var bones := 0
		var moves := {}
		for m in [n] + n.find_children("*", "", true, false):
			var mesh: Mesh = m.mesh if m is MeshInstance3D else (m.multimesh.mesh if m is MultiMeshInstance3D and m.multimesh else null)
			if m is Skeleton3D:
				bones += m.get_bone_count()
			if m is AnimationPlayer:
				for a in m.get_animation_list():
					moves[str(a)] = m.get_animation(a).get_track_count()
			if not mesh is ArrayMesh:
				continue
			for d in mesh.get("_surfaces"):
				var lods: Array = d.get("lods", [])
				var corner: int = d.vertex_count
				var wide := 2 if corner <= 65536 else 4
				var tris: int = (d.index_count if d.get("index_count", 0) > 0 else corner) / 3
				full += tris
				corners += corner
				for k in FAR.size():
					var use := tris
					var worst := -1.0
					for i in range(0, lods.size(), 2):
						if lods[i] <= FAR[k] and lods[i] > worst:
							worst = lods[i]
							use = lods[i + 1].size() / wide / 3
					far[k] += use
		out["model " + f.get_basename()] = {"triangles": full, "corners": corners, "from afar": far, "bones": bones, "movements": moves}
		n.free()
	var gfx := load("res://scripts/gfx.gd")
	for i in gfx.LEVELS.size():
		var g: Dictionary = gfx.LEVELS[i]
		out["setting %d" % i] = {"scale": g.scale, "tall": g.tall, "msaa": int(g.msaa), "ssao": int(g.ssao), "shadow": g.shadow, "soft": g.soft, "fine from afar": 1.0 / g.lod}
	var o := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	o.store_string(JSON.stringify(out))
	quit()
