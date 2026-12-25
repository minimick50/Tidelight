class_name Deep
extends Node3D
# What moves in the water of a place on the sea bed: shoals of fish that part round the girl, jellies and a ray going by
# overhead, specks drifting down, shafts of light, and the bubbles from her helmet. Only there to be looked at.

const SHOAL := 13

var ex                      # the Expedition
var t := 0.0
var shoals: Array = []      # [{mm, at, dir, seed, off, col, high}]
var drifters: Array = []    # [{node, c, r, h, w, ph}]
var rays: Array = []        # [{node, mat, ph}]
var snow: CPUParticles3D
var breath: CPUParticles3D
var breath_t := 1.5
var walkers: Array = []

func setup(e) -> void:
	ex = e
	var r: Rect2 = ex.def.rect
	var rng := RandomNumberGenerator.new()
	rng.seed = ex.rng.randi()
	var mesh := _fish_mesh()
	var cols := [Color(0.95, 0.62, 0.20), Color(0.30, 0.66, 0.86), Color(0.92, 0.84, 0.42), Color(0.55, 0.78, 0.74), Color(0.90, 0.46, 0.42), Color(0.62, 0.70, 0.90)]
	for i in 6:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = mesh
		mm.instance_count = SHOAL
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.custom_aabb = AABB(Vector3(r.position.x, -3, r.position.y), Vector3(r.size.x, 14, r.size.y))
		add_child(n)
		var off: Array = []
		for k in SHOAL:
			off.append(Vector3(rng.randfn(0, 0.75), rng.randfn(0, 0.35), rng.randfn(0, 1.1)))
			mm.set_instance_color(k, (cols[i] as Color).lightened(rng.randf() * 0.25))
		shoals.append({"mm": mm, "c": Vector2(rng.randf_range(r.position.x + 12, r.end.x - 12), rng.randf_range(r.position.y + 10, r.end.y - 12)), "ph": rng.randf() * 60.0,
			"r": Vector2(rng.randf_range(5, 10), rng.randf_range(4, 8)), "high": rng.randf_range(1.2, 3.2), "off": off, "size": rng.randf_range(0.75, 1.25), "push": Vector2.ZERO, "last": Vector3.ZERO, "sp": rng.randf_range(0.085, 0.15)})
	for q in [["wild_jelly", 0.9, 3.8], ["wild_jelly", 0.75, 4.6], ["wild_jelly", 1.0, 5.2], ["wild_ray", 1.0, 5.0]]:
		var p := Puppet.new()
		add_child(p)
		p.setup(null, q[0], q[1], 0.0)
		p.hold_pose = "swim"
		drifters.append({"node": p, "c": Vector2(rng.randf_range(r.position.x + 12, r.end.x - 12), rng.randf_range(r.position.y + 8, r.end.y - 12)), "r": rng.randf_range(4, 9) * (1.6 if q[0] == "wild_ray" else 1.0),
			"h": q[2], "w": (0.05 if q[0] == "wild_jelly" else 0.13), "ph": rng.randf() * TAU})
	for i in 9:
		var m := MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = Vector2(rng.randf_range(1.6, 3.6), 15.0)
		m.mesh = qm
		var sm := ShaderMaterial.new()
		sm.shader = preload("res://shaders/godray.gdshader")
		m.material_override = sm
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3(rng.randf_range(r.position.x + 6, r.end.x - 6), 6.0, rng.randf_range(r.position.y + 6, r.end.y - 8))
		m.rotation_degrees = Vector3(-34, rng.randf_range(-10, 10), -20 + rng.randf_range(-5, 5))
		add_child(m)
		rays.append({"mat": sm, "ph": rng.randf() * TAU})
	# where the sun gets all the way down: [x, z, metres across]
	for q in ex.def.get("sunny", []):
		var sp := SpotLight3D.new()
		sp.light_color = Color(0.78, 1.0, 0.94)
		sp.light_energy = 9.0
		sp.spot_range = 24.0
		sp.spot_angle = rad_to_deg(atan(q[2] * 0.5 / 15.0))
		sp.spot_attenuation = 0.4
		sp.spot_angle_attenuation = 0.7
		sp.position = Vector3(q[0] + 4.0, ex.height_at(q[0], q[1]) + 15.0, q[1] + 3.0)
		add_child(sp)
		sp.look_at(Vector3(q[0], ex.height_at(q[0], q[1]), q[1]))
	snow = _specks(150, 9.0, Vector3(17, 5, 12), Vector3(0.12, -0.16, 0.05), 0.045, Color(0.80, 1.0, 0.95, 0.5))
	snow.emitting = true
	breath = _specks(9, 2.2, Vector3(0.08, 0.05, 0.08), Vector3(0, 1.7, 0), 0.13, Color(0.86, 1.0, 1.0, 0.75))
	breath.one_shot = true
	breath.explosiveness = 0.55
	breath.emitting = false

func _fish_mesh() -> Mesh:
	var n: Node3D = (load("res://models/life_fish.scn") as PackedScene).instantiate()
	var mesh: Mesh = null
	for mi in n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else []):
		mesh = (mi as MeshInstance3D).mesh.duplicate()
		break
	n.free()
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/deepfish.gdshader")
	for s in mesh.get_surface_count():
		mesh.surface_set_material(s, m)
	return mesh

func _specks(n: int, life: float, box: Vector3, vel: Vector3, size: float, c: Color) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = n
	p.lifetime = life
	p.preprocess = life
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = box
	p.direction = vel.normalized()
	p.spread = 24.0
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = vel.length() * 0.6
	p.initial_velocity_max = vel.length() * 1.3
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.5
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.albedo_texture = Fx.soft_tex()
	m.albedo_color = c
	q.material = m
	p.mesh = q
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p

# the same questions Life gets asked
func set_walkers(list: Array) -> void:
	walkers = list

func set_light(_n: float, _d: float) -> void:
	pass

func _process(delta: float) -> void:
	if ex == null or not ex.live:
		return
	t += delta
	snow.position = ex.cam.target + Vector3(0, 3.0, 4.0)
	breath_t -= delta
	if breath_t <= 0.0:
		breath_t = randf_range(3.0, 4.6)
		breath.position = ex.girl.position + Vector3(0, 1.9, 0)
		breath.restart()
		Audio.sfx("bubbles", 0.28)
	for r in rays:
		r.mat.set_shader_parameter("strength", 0.055 + 0.045 * sin(t * 0.32 + r.ph))
	for d in drifters:
		var a: float = t * d.w + d.ph
		var n: Puppet = d.node
		n.position = Vector3(d.c.x + cos(a) * d.r, d.h + sin(t * 0.5 + d.ph) * 0.5, d.c.y + sin(a) * d.r * 0.7)
	for s in shoals:
		_swim(s, delta)

func _swim(s: Dictionary, delta: float) -> void:
	var a: float = t * s.sp + s.ph
	var p := Vector2(s.c.x + sin(a) * s.r.x + sin(a * 2.3) * 1.6, s.c.y + cos(a * 1.3) * s.r.y)
	# round anybody who walks through them
	var away := Vector2.ZERO
	for w in walkers:
		var v: Vector2 = p + (s.push as Vector2) - Vector2(w.x, w.z)
		if v.length() < 3.6:
			away += v.normalized() * (3.6 - v.length())
	s.push = (s.push as Vector2).lerp(away * 1.6, 1.0 - exp(-2.6 * delta))
	p += s.push
	var y: float = ex.height_at(p.x, p.y) + s.high + sin(a * 3.0) * 0.4
	var at := Vector3(p.x, y, p.y)
	if s.last == Vector3.ZERO:
		s.last = at + Vector3(0, 0, 0.1)
	var v3: Vector3 = at - s.last
	var way: Vector3 = s.get("way", Vector3(0, 0, 1))
	if v3.length() > 0.0005:
		way = way.lerp(v3.normalized(), 1.0 - exp(-3.0 * delta)).normalized()
	s["way"] = way
	s.last = at
	var b := Basis.looking_at(-way, Vector3.UP) if absf(way.y) < 0.98 else Basis.IDENTITY
	var mm: MultiMesh = s.mm
	for k in SHOAL:
		var o: Vector3 = s.off[k]
		var wob := Vector3(sin(t * 1.3 + k), 0.6 * sin(t * 1.7 + k * 2.1), sin(t * 0.9 + k * 1.4)) * 0.16
		mm.set_instance_transform(k, Transform3D(b.scaled(Vector3.ONE * s.size), at + b * (o + wob)))
