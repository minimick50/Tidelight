class_name Clouds
extends MultiMeshInstance3D
# All the cloud there is, drawn in one go instead of one by one (shaders/cloudbank3d.gdshader; the heaps themselves are made by tools/clouds.py). The camera never turns, so the order from
# the furthest to the nearest is always the same: it is worked out once, in done(). In each one's matrix are its own pattern and its
# size, and beside it how much of it there is (0 = not there at all).

var puffs: Array = []           # {p, size, seed, zone, there}
var stuff: ShaderMaterial

func add(p: Vector3, size: float, pattern: float, zone := -1) -> void:
	puffs.append({"p": p, "size": size, "seed": pattern, "zone": zone, "there": 1.0})

func done() -> void:
	var look := Vector3(0, sin(deg_to_rad(Cam3D.PITCH)), -cos(deg_to_rad(Cam3D.PITCH)))
	puffs.sort_custom(func(a, b): return look.dot(a.p) > look.dot(b.p))
	stuff = ShaderMaterial.new()
	stuff.shader = preload("res://shaders/cloudbank3d.gdshader")
	stuff.set_shader_parameter("noise_tex", Models.noise_tex())
	stuff.set_shader_parameter("heaps", Art.tex("tex/clouds"))
	# over the sea and the waterfalls, which are see-through too
	stuff.render_priority = 20
	var one := QuadMesh.new()
	one.size = Vector2(1.0, 0.62)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = one
	multimesh.instance_count = puffs.size()
	var all := AABB(puffs[0].p, Vector3.ZERO)
	for i in puffs.size():
		var c: Dictionary = puffs[i]
		multimesh.set_instance_transform(i, Transform3D(Basis(Vector3(1.0 + c.seed, 0, 0), Vector3(0, c.size, 0), Vector3(0, 0, 1)), c.p))
		multimesh.set_instance_custom_data(i, Color(c.there, 0, 0, 0))
		all = all.merge(AABB(c.p - Vector3.ONE * c.size, Vector3.ONE * c.size * 2.0))
	custom_aabb = all
	material_override = stuff
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func light(night: float, dusk: float) -> void:
	stuff.set_shader_parameter("night", night)
	stuff.set_shader_parameter("dusk", dusk)
	stuff.set_shader_parameter("grey", World.grey * (1.0 - night))

func _much(i: int, there: float) -> void:
	puffs[i].there = there
	multimesh.set_instance_custom_data(i, Color(there, 0, 0, 0))

func show_zone(z: int, on: bool) -> void:
	for i in puffs.size():
		if int(puffs[i].zone) == z:
			_much(i, 1.0 if on else 0.0)

# they drift apart, not all at the same moment
func lift(z: int) -> void:
	for i in puffs.size():
		if int(puffs[i].zone) == z:
			var tw := create_tween()
			tw.tween_method(func(v): _much(i, v), 1.0, 0.0, 2.5).set_delay(randf() * 0.8)
