extends Node
# How fast the feet of everything that walks go over the ground, at the size it was built, so that they do not slide:
#   godot --headless --path . res://scripts/test/strides.tscn        writes data/strides.json (Puppet reads it). Run it after changing a walk
# It also says when a foot is pushed the wrong way.

const LEGS := ["leg", "foot", "shin", "paw"]
const GAITS := ["walk", "walk_b", "run", "charge"]
const STAND := 0.55              # how much of a step the foot is down for (blender/creatures.py, feet)
const N := 48

func _ready() -> void:
	var out := {}
	for f in DirAccess.get_files_at("res://models"):
		var nm := f.get_basename()
		var m := ModelLib.make(nm)
		add_child(m)
		var aps := m.find_children("*", "AnimationPlayer", true, false)
		# (what flies only has legs to hang down, and Mr Pym's arms do as they like)
		var tips := _tips(m) if not aps.is_empty() and not aps[0].has_animation("fly") and nm != "puppeteer" else {}
		if not tips.is_empty():
			var got := {}
			for a in GAITS:
				if (aps[0] as AnimationPlayer).has_animation(a):
					var v := _pace(nm, a, aps[0], tips)
					if v > 0.0:
						got[a] = snappedf(v, 0.01)
			if not got.is_empty():
				out[nm] = got
		m.free()
	var js := FileAccess.open("res://data/strides.json", FileAccess.WRITE)
	js.store_string("{\n" + ",\n".join(out.keys().map(func(k): return "\"%s\": %s" % [k, JSON.stringify(out[k])])) + "\n}\n")
	print("STRIDES %d models" % out.size())
	get_tree().quit()

# the lowest point of each leg, as it stands at rest
func _tips(m: Node3D) -> Dictionary:
	var legs := m.find_children("*", "Node3D", true, false).filter(func(n): return LEGS.any(func(l): return str(n.name).begins_with(l)))
	var tips := {}
	for n: Node3D in legs:
		if n.get_children().any(func(c): return c in legs):
			continue
		var pts := PackedVector3Array()
		for mi in [n] + n.find_children("*", "MeshInstance3D", true, false):
			if mi is MeshInstance3D:
				for s in mi.mesh.get_surface_count():
					pts.append_array(mi.global_transform * (mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array))
		if pts.is_empty():
			continue
		var low := INF
		for v in pts:
			low = minf(low, v.y)
		var sum := Vector3.ZERO
		var k := 0
		for v in pts:
			if v.y < low + 0.02:
				sum += v
				k += 1
		tips[n] = n.global_transform.affine_inverse() * (sum / k)
	return tips

func _pace(nm: String, a: String, ap: AnimationPlayer, tips: Dictionary) -> float:
	var off := float(Puppet.SIDLE.get(nm, 0.0)) * (-1.0 if a == "walk_b" else 1.0)
	var way := Vector2(sin(-off), cos(-off))
	var secs := ap.get_animation(a).length
	var at := {}
	for n in tips:
		at[n] = []
	ap.play(a)
	for i in N:
		ap.seek(secs * i / N, true)
		for n in tips:
			var p: Vector3 = n.global_transform * tips[n]
			at[n].append([Vector2(p.x, p.z).dot(way), p.y])
	var sum := 0.0
	for n in tips:
		var along: Array = at[n].map(func(q): return q[0])
		var far: float = along.max() - along.min()
		sum += far / (STAND * secs)
		# it should be lower while it goes back than while it comes forward
		var back := [0.0, 0]
		var on := [0.0, 0]
		for i in N:
			var to: Array = back if at[n][(i + 1) % N][0] < at[n][i][0] else on
			to[0] += at[n][i][1]
			to[1] += 1
		if far > 0.03 and back[1] > 0 and on[1] > 0 and back[0] / back[1] > on[0] / on[1] + 0.004:
			print("%s %s: %s is pushed the wrong way" % [nm, a, n.name])
	return sum / tips.size()
