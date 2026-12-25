class_name Fx
extends Node3D
# Short-lived effects in the 3D world: floating numbers, harpoon bolts, cannon shells,
# shock rings on the ground, sparks, splashes, puffs and flashes of light.

var world   # the World, or an Expedition: anything with fx_root and flash_light()
var font: Font
var _flyers: Array = []
var dir                          # the Director, during a night: who else is close to where something lands

const RING_SHADER := preload("res://shaders/ring3d.gdshader")
const BAR_SHADER := preload("res://shaders/bar3d.gdshader")

class Ring:
	extends MeshInstance3D
	var radius := 1.0:
		set(v):
			radius = v
			scale = Vector3(maxf(v, 0.01) * 2.0, 1, maxf(v, 0.01) * 2.0)
	var m: ShaderMaterial
	var dashed := false
	var t := 0.0
	func queue_redraw() -> void:
		pass
	func _process(d: float) -> void:
		if dashed:
			t += d
			m.set_shader_parameter("t", t)

class Bar:
	extends MeshInstance3D
	var ratio := 1.0
	var m: ShaderMaterial
	func queue_redraw() -> void:
		m.set_shader_parameter("ratio", ratio)
	func set_alpha(a: float) -> void:
		m.set_shader_parameter("alpha", a)

static func make_bar(w: float, h: float) -> Bar:
	var b := Bar.new()
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	b.mesh = q
	b.scale = Vector3(w, h, 1)
	b.m = ShaderMaterial.new()
	b.m.shader = BAR_SHADER
	b.material_override = b.m
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.sorting_offset = 10.0
	return b

func setup(w) -> void:
	world = w
	font = load("res://fonts/AlegreyaSans-Bold.ttf")

func _make_ring(pos: Vector3, c: Color, width: float, fill: float, dashed: bool) -> Ring:
	var r := Ring.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(1, 1)
	r.mesh = pm
	r.m = ShaderMaterial.new()
	r.m.shader = RING_SHADER
	r.m.set_shader_parameter("col", c)
	r.m.set_shader_parameter("width", width)
	r.m.set_shader_parameter("fill", fill)
	r.m.set_shader_parameter("dashed", 1.0 if dashed else 0.0)
	r.material_override = r.m
	r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	r.dashed = dashed
	r.position = pos + Vector3(0, 0.08, 0)
	world.fx_root.add_child(r)
	return r

func ring(pos: Vector3, radius_m: float, c: Color, dur := 0.6) -> void:
	var r := _make_ring(pos, c, 0.05, 0.16, false)
	r.radius = 0.3
	var tw := r.create_tween()
	tw.set_parallel(true)
	tw.tween_property(r, "radius", radius_m, dur).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v): r.m.set_shader_parameter("col", Color(c.r, c.g, c.b, v)), c.a, 0.0, dur * 0.6).set_delay(dur * 0.4)
	tw.chain().tween_callback(r.queue_free)

func range_ring(pos: Vector3, radius_m: float, c: Color) -> Ring:
	var r := _make_ring(pos, c, 0.035, 0.12, true)
	r.radius = radius_m
	return r

func text(pos: Vector3, s: String, c: Color, size := 22) -> void:
	var l := Label3D.new()
	l.text = s
	l.font = font
	l.font_size = size * 3
	l.pixel_size = 0.0075
	l.modulate = c
	l.outline_modulate = Color(0.04, 0.03, 0.05, 0.95)
	l.outline_size = 18
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.fixed_size = false
	l.shaded = false
	l.position = pos
	world.fx_root.add_child(l)
	var tw := l.create_tween()
	tw.set_parallel(true)
	tw.tween_property(l, "position", pos + Vector3(randf_range(-0.3, 0.3), 1.4, 0), 1.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(l, "modulate:a", 0.0, 0.45).set_delay(0.6)
	tw.tween_property(l, "outline_modulate:a", 0.0, 0.45).set_delay(0.6)
	tw.chain().tween_callback(l.queue_free)

static var _glow_mats := {}
static func glow_mat(c: Color, e: float) -> StandardMaterial3D:
	var k := "%s%.1f" % [c.to_html(), e]
	if _glow_mats.has(k):
		return _glow_mats[k]
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = e
	_glow_mats[k] = m
	return m

# chain: how many more creatures the bolt goes on to after this one
func bolt(from: Vector3, target, dmg: float, src: String, chain := 0) -> void:
	var n := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.06, 0.06, 0.75)
	n.mesh = b
	n.material_override = glow_mat(Color(1.0, 0.82, 0.48), 2.0)
	n.position = from
	world.fx_root.add_child(n)
	_flyers.append({"n": n, "t": target, "last": target.hit_point(), "dmg": dmg, "src": src, "speed": 30.0, "shell": false, "chain": chain})
	world.flash_light(from, 3.0, 2.0, Color(1.0, 0.75, 0.4), 0.15)

# burst: how far from where it lands the shell hurts others, half as much
static var _shell_mesh: SphereMesh
func shell(from: Vector3, target, dmg: float, src: String, burst := 0.0) -> void:
	var n := MeshInstance3D.new()
	if _shell_mesh == null:
		_shell_mesh = SphereMesh.new()
		_shell_mesh.radius = 0.12
		_shell_mesh.height = 0.24
		_shell_mesh.radial_segments = 16
		_shell_mesh.rings = 8
	n.mesh = _shell_mesh
	n.material_override = glow_mat(Color(1.0, 0.86, 0.55), 4.0)
	n.position = from
	world.fx_root.add_child(n)
	_flyers.append({"n": n, "t": target, "last": target.hit_point(), "dmg": dmg, "src": src, "speed": 34.0, "shell": true, "burst": burst})
	world.flash_light(from, 3.5, 2.5, Color(1.0, 0.8, 0.5), 0.12)

# a small thing thrown at somebody, that follows them: hit(where, who) when it gets there (who is null if they are gone)
func dart(from: Vector3, target, model: String, speed: float, hit: Callable, size := 1.0) -> void:
	var n := ModelLib.make(model)
	n.scale = Vector3.ONE * size
	n.position = from
	world.fx_root.add_child(n)
	_flyers.append({"n": n, "t": target, "last": target.hit_point(), "dmg": 0.0, "src": "", "speed": speed, "shell": false, "hit": hit, "size": size})

func _process(delta: float) -> void:
	solemn = maxf(0.0, solemn - delta)
	for i in range(_flyers.size() - 1, -1, -1):
		var d: Dictionary = _flyers[i]
		var n: Node3D = d.n
		var tgt = d.t
		if is_instance_valid(tgt) and not tgt.dead:
			d.last = tgt.hit_point()
		var to: Vector3 = d.last - n.position
		var step: float = d.speed * delta
		if to.length() <= step and d.has("hit"):
			n.queue_free()
			_flyers.remove_at(i)
			if not is_instance_valid((d.hit as Callable).get_object()):
				continue
			d.hit.call(d.last, tgt if is_instance_valid(tgt) and not tgt.dead else null)
			continue
		if to.length() <= step:
			if is_instance_valid(tgt) and not tgt.dead:
				tgt.hurt(d.dmg, d.src)
			if float(d.get("burst", 0.0)) > 0.0 and dir:
				ring(Vector3(d.last.x, d.last.y - 0.3, d.last.z), d.burst, Color(1.0, 0.75, 0.4, 0.8), 0.3)
				for e in dir.around(d.last, d.burst):
					if e != tgt:
						e.hurt(d.dmg * 0.5, d.src)
			if int(d.get("chain", 0)) > 0 and dir:
				for e in dir.around(d.last, 4.0):
					if e != tgt and not e.fly:
						bolt(d.last, e, d.dmg * 0.75, d.src, int(d.chain) - 1)
						break
			if d.shell:
				puff(d.last, Color(1.0, 0.8, 0.5, 0.9), 6, 0.6)
				world.flash_light(d.last, 4.0, 2.5, Color(1.0, 0.7, 0.35), 0.2)
			else:
				sparks(d.last, Color(1.0, 0.85, 0.5))
			n.queue_free()
			_flyers.remove_at(i)
			continue
		n.position += to.normalized() * step
		if to.length() > 0.01:
			n.look_at(n.position + to, Vector3.UP if absf(to.normalized().y) < 0.98 else Vector3.RIGHT)
			if d.has("size"):
				n.scale = Vector3.ONE * float(d.size)

# something heavy thrown in an arc: a model turning over as it flies, and what happens where it comes down
func lob(from: Vector3, to: Vector3, dur: float, model: String, rise: float, landed: Callable, size := 1.0, spin := 7.0) -> void:
	var n := ModelLib.make(model)
	n.scale = Vector3.ONE * size
	n.position = from
	world.fx_root.add_child(n)
	var ax := Vector3(to.z - from.z, 0, from.x - to.x).normalized()
	if ax.length() < 0.5:
		ax = Vector3.RIGHT
	var tw := n.create_tween()
	tw.tween_method(func(k: float):
		n.position = from.lerp(to, k) + Vector3(0, rise * 4.0 * k * (1.0 - k), 0)
		n.basis = Basis(ax, k * spin).scaled(Vector3.ONE * size), 0.0, 1.0, dur)
	tw.tween_callback(func():
		n.queue_free()
		# whoever threw it may have been sold while it was in the air
		if is_instance_valid(landed.get_object()):
			landed.call(to))

# flames that go on burning until the node is freed
func blaze(size: float) -> Node3D:
	var root := Node3D.new()
	for k in 2:
		# two rings of tongues, one round its foot and one further up, leaping one after the other
		var f := ModelLib.make("flames")
		f.scale = Vector3.ONE * size * (0.74 if k == 0 else 0.42)
		f.position.y = 0.0 if k == 0 else 0.55 * size
		f.rotation.y = 0.45 * k
		root.add_child(f)
		var up := f.scale.y
		var tw := f.create_tween().set_loops()
		for v in [1.12, 0.86, 1.04, 0.92] if k == 0 else [0.80, 1.16, 0.90, 1.08]:
			tw.tween_property(f, "scale:y", up * v, 0.17 + 0.05 * k).set_trans(Tween.TRANS_SINE)
	for k in 2:
		var p := CPUParticles3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(0.50, 0.78) * size if k == 0 else Vector2(1.1, 1.1) * size
		if k == 0:
			var m := StandardMaterial3D.new()
			m.albedo_texture = soft_tex()
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			m.billboard_keep_scale = true
			m.vertex_color_use_as_albedo = true
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
			q.material = m
			p.sorting_offset = 1.5          # the flames in front of their smoke
		else:
			q.material = smoke_mat()
			q.size *= 1.4
			_billow(p)
		p.mesh = q
		p.amount = 34 if k == 0 else 12
		p.lifetime = 0.75 if k == 0 else 1.9
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		p.emission_box_extents = Vector3(0.55, 0.25, 0.45) * size
		p.direction = Vector3.UP
		p.spread = 14.0
		p.initial_velocity_min = 1.0 * size
		p.initial_velocity_max = 2.3 * size
		p.gravity = Vector3(0, 0.8, 0)
		var g := Gradient.new()
		if k == 0:
			g.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
			g.colors = PackedColorArray([Color(1.0, 0.40, 0.07, 0.62), Color(0.95, 0.17, 0.015, 0.50), Color(0.40, 0.03, 0.0, 0.0)])
		else:
			g.offsets = PackedFloat32Array([0.0, 0.3, 1.0])
			g.colors = PackedColorArray([Color(0.34, 0.20, 0.15, 0.0), Color(0.24, 0.20, 0.20, 0.62), Color(0.26, 0.25, 0.28, 0.0)])
			p.position.y = 1.5 * size
		p.color_ramp = g
		var c := Curve.new()
		c.add_point(Vector2(0, 0.7 if k == 0 else 0.5))
		c.add_point(Vector2(1, 0.25 if k == 0 else 1.9))
		p.scale_amount_curve = c
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(p)
	return root

# a ship going down: she settles by the stern, rolls and is gone
func sink(p: Puppet, at: Vector3, big: float) -> void:
	p.get_parent().remove_child(p)
	world.fx_root.add_child(p)
	p.alone()
	p.position = at
	p.face_moves = false
	p.hold_pose = "idle"
	var tw := p.create_tween()
	tw.set_parallel(true)
	tw.tween_property(p, "rotation", Vector3(0.28, 0, 0.42 if randf() < 0.5 else -0.42), 3.6 * big).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(p, "position:y", at.y - 3.2 - 5.0 * big, 5.2 * big).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	for i in int(5 * big) + 2:
		tw.tween_callback(func():
			splash(at + Vector3(randf_range(-2.0, 2.0) * big, 0, randf_range(-1.0, 1.0) * big))).set_delay(0.6 * i)
	tw.chain().tween_callback(p.queue_free)

# something has been beaten: over it goes, and the light takes it. Raiders are not hurt, they are gone in a cloud of dust
func fall(p: Puppet, at: Vector3, human: bool, down: bool) -> void:
	p.get_parent().remove_child(p)
	world.fx_root.add_child(p)
	p.alone()
	p.position = at
	p.face_moves = false
	p.hold_pose = ""
	p.set_param("flash", 0.0)
	var tw := p.create_tween()
	if human:
		tw.tween_property(p, "alt", p.alt + 0.7, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	else:
		var drop := 0.30 + 0.10 * p.alt
		tw.set_parallel(true)
		if not down:
			tw.tween_property(p, "rotation:z", 1.25 if randf() < 0.5 else -1.25, drop + 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		if p.alt > 0.5:
			tw.tween_property(p, "rotation:y", 2.5, drop)
		tw.tween_property(p, "alt", 0.05, drop).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.set_parallel(false)
		tw.tween_interval(0.10)
	tw.tween_property(p, "scale", Vector3.ONE * 0.03, 0.26).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(p.queue_free)

# light breaks out of something the dark has had hold of: shaft after shaft, faster and faster, and then all of them go out together
func shafts(mid: Vector3, n: int, reach: float, secs: float) -> void:
	var root := Node3D.new()
	world.fx_root.add_child(root)
	root.position = mid
	var tw := root.create_tween()
	var turn := randf() * TAU
	var gaps := 0.0
	for i in n:
		gaps += 1.0 / (i + 2.0)
	for i in n:
		var a := turn + i * 2.4
		var d := Vector3(cos(a), randf_range(0.15, 1.1), sin(a) * 0.8 + 0.25).normalized()
		var m := light_mat(Color(1.0, 0.60, 0.22, 0.60), Color(1.0, 0.90, 0.66, 0.80), 0.20, 1.5)
		m.set_shader_parameter("fades", 1.0)
		m.set_shader_parameter("strength", 0.0)
		tw.tween_callback(func():
			var l := light(m)
			root.add_child(l)
			stretch(l, mid, mid + d * reach * randf_range(0.8, 1.2), reach * 0.10)
			sparks(mid + d * reach * 0.2, Color(1.0, 0.85, 0.5))
			var on := l.create_tween()
			on.tween_property(m, "shader_parameter/strength", 1.0, 0.12)
			on.tween_property(m, "shader_parameter/strength", 0.75, 0.2))
		tw.tween_interval(secs / (i + 2.0) / gaps)
	tw.tween_callback(func():
		for l in root.get_children():
			l.create_tween().tween_property(l.material_override, "shader_parameter/strength", 0.0, 0.35))
	tw.tween_interval(0.4)
	tw.tween_callback(root.queue_free)

# One of the great ones is beaten. The light it had swallowed breaks out of it and the dark goes out of it as smoke. A wreck comes
# apart; a lighthouse that has learned to fly goes back where it came from, with its lamp lit
const BREAKS := 1.9
const BITS := ["bit_plank", "bit_plate", "bit_plank", "bit_mast", "bit_plate", "bit_plank", "bit_plate", "bit_plank", "bit_mast", "bit_plate", "bit_plank"]
func great_fall(p: Puppet, at: Vector3, flies: bool) -> void:
	p.get_parent().remove_child(p)
	world.fx_root.add_child(p)
	p.alone()
	p.position = at
	p.face_moves = false
	p.hold_pose = "idle"
	p.set_param("flash", 0.0)
	var mid := at + Vector3(0, p.alt + p.metres() * 0.42, 0)
	var big := p.metres()
	solemn = maxf(solemn, BREAKS + 2.6)
	shafts(mid, 9, big * 1.7, BREAKS)
	var tw := p.create_tween()
	tw.set_parallel(true)
	tw.tween_method(func(v): p.set_param("corrupt", v), 1.0, 0.0, BREAKS)
	for i in 8:
		var t := BREAKS * (1.0 - pow(1.0 - i / 8.0, 1.6))
		tw.tween_property(p, "rotation:z", (0.035 + 0.012 * i) * (1 if i % 2 == 0 else -1), 0.07).set_delay(t)
		tw.tween_callback(func():
			puff(mid + Vector3(randf_range(-0.3, 0.3), randf_range(-0.1, 0.35), randf_range(-0.2, 0.3)) * big, Color(0.45, 0.30, 0.75, 0.8), 9, big * 0.22)
			Audio.at(mid).sfx("chip", 0.9)).set_delay(t)
	tw.set_parallel(false)
	tw.tween_callback(func():
		world.flash_light(mid, 24.0, 9.0, Color(1.0, 0.76, 0.42), 1.1)
		ring(Vector3(at.x, maxf(at.y, world.tide), at.z), big * 1.7, Color(1.0, 0.80, 0.45, 1.0), 0.9)
		_glare(mid, big * 1.9, 0.7)
		light_home(mid)
		Audio.at(mid).sfx("burst"))
	if flies:
		p.hold_pose = "fly"
		tw.tween_property(p, "rotation:z", 0.0, 0.5).set_trans(Tween.TRANS_SINE)
		tw.tween_property(p, "position", at + Vector3(-34.0, 0, -6.0), 6.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(p, "alt", p.alt + 3.0, 6.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	else:
		tw.tween_callback(func():
			Audio.at(mid).sfx("shatter")
			puff(mid, Color(0.72, 0.66, 0.56, 0.9), 20, big * 0.34)
			for i in BITS.size():
				var a := i * 2.4 + randf()
				var to := at + Vector3(cos(a), 0, sin(a)) * randf_range(1.1, 2.0) * big
				var dry: float = world.ground_y(to.x, to.z)
				to.y = maxf(dry, world.tide)
				lob(mid + Vector3(cos(a), 0.3, sin(a)) * big * 0.2, to, randf_range(0.8, 1.15), BITS[i], randf_range(1.6, 3.0), func(q: Vector3):
					if dry > world.tide:
						puff(q + Vector3(0, 0.2, 0), Color(0.75, 0.68, 0.55, 0.7), 6, 0.7)
						Audio.at(q).sfx("clatter", 0.4)
					else:
						splash(q), randf_range(1.0, 1.5), randf_range(6.0, 11.0)))
		tw.tween_property(p, "scale", Vector3.ONE * 0.03, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(p.queue_free)

# for a moment there is nothing but light there
func _glare(at: Vector3, size: float, secs: float) -> void:
	var n := shine(Color(1.0, 0.80, 0.50, 1.0), size)
	n.position = at
	world.fx_root.add_child(n)
	var tw := n.create_tween()
	tw.tween_property(n, "scale", Vector3.ONE * 1.5, secs * 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(n, "scale", Vector3.ONE * 0.05, secs * 0.75).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)

# A light that was taken from somebody goes back to a lamp: up, over the water, and in at the top of the lighthouse
var solemn := 0.0                # so many seconds yet that the night should not end in
func light_home(from: Vector3) -> void:
	var to: Vector3 = world.lamp_pos()
	var fly := clampf(from.distance_to(to) / 14.0, 1.2, 2.4)
	solemn = maxf(solemn, 0.7 + fly + 1.0)
	var n := Node3D.new()
	n.position = from
	world.fx_root.add_child(n)
	n.add_child(shine(Color(1.0, 0.70, 0.34, 0.75), 3.0))
	n.add_child(shine(Color(1.0, 0.93, 0.76, 1.0), 1.1))
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.76, 0.42)
	l.omni_range = 8.0
	l.light_energy = 3.5
	n.add_child(l)
	# what it leaves behind it on the way
	var p := swarm(0.18, 40)
	p.local_coords = false
	p.lifetime = 1.1
	p.gravity = Vector3(0, -0.5, 0)
	n.add_child(p)
	var up := from + Vector3(0, 1.8, 0)
	var top := (up + to) * 0.5 + Vector3(0, 3.0 + from.distance_to(to) * 0.10, 0)
	var tw := n.create_tween()
	tw.tween_property(n, "position", up, 0.7).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(k: float): n.position = up.lerp(top, k).lerp(top.lerp(to, k), k), 0.0, 1.0, fly).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(func():
		world.flash_light(to, 30.0, 9.0, Color(1.0, 0.78, 0.45), 1.4)
		_glare(to, 7.0, 1.0)
		sparks(to, Color(1.0, 0.86, 0.5))
		Audio.at(to).sfx("light")
		n.queue_free())

# the mist that hangs round a Mist Buoy
func mist(r: float) -> Node3D:
	var root := Node3D.new()
	for k in 5:
		var q := QuadMesh.new()
		var s := r * randf_range(1.5, 1.9)
		q.size = Vector2(s, s * 0.62)
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/cloud3d.gdshader")
		m.set_shader_parameter("noise_tex", Models.noise_tex())
		m.set_shader_parameter("seed", randf() * 10.0)
		m.set_shader_parameter("alpha", 0.62)
		m.set_shader_parameter("night", 0.55)
		m.render_priority = 15
		var mi := MeshInstance3D.new()
		mi.mesh = q
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := TAU * k / 5.0
		mi.position = Vector3(cos(a) * r * 0.5, 0.9 + 0.35 * (k % 2), sin(a) * r * 0.42)
		root.add_child(mi)
	return root

func mist_left(n: Node3D, k: float) -> void:
	for c in n.get_children():
		(c.material_override as ShaderMaterial).set_shader_parameter("alpha", 0.62 * k)

# a shaft of light from one place to another, there and gone
func ray(a: Vector3, b: Vector3, c: Color, dur: float) -> void:
	var m := light_mat(c, Color(c.lerp(Color.WHITE, 0.45), c.a * 0.55), 0.35, 1.2)
	var n := light(m)
	world.fx_root.add_child(n)
	stretch(n, a, b, 0.52)
	var tw := n.create_tween()
	tw.tween_property(m, "shader_parameter/strength", 0.0, dur)
	tw.tween_callback(n.queue_free)

# a line of light (shaders/light3d.gdshader): soft, with a hot middle. stretch() lays it from one place to another
static var _light_mesh: CylinderMesh
static func light(m: Material) -> MeshInstance3D:
	if _light_mesh == null:
		_light_mesh = CylinderMesh.new()
		_light_mesh.top_radius = 1.0
		_light_mesh.bottom_radius = 1.0
		_light_mesh.height = 1.0
		_light_mesh.radial_segments = 16
		_light_mesh.rings = 1
		_light_mesh.cap_top = false
		_light_mesh.cap_bottom = false
	var n := MeshInstance3D.new()
	n.mesh = _light_mesh
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

static func light_mat(glow: Color, core: Color, from_w := 0.55, to_w := 1.15) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/light3d.gdshader")
	m.set_shader_parameter("glow", glow)
	m.set_shader_parameter("core", core)
	m.set_shader_parameter("from_w", from_w)
	m.set_shader_parameter("to_w", to_w)
	m.set_shader_parameter("strength", 1.0)
	return m

# the soft round shine where a light lands, or where it comes from
static var _shine := {}
static func shine(c: Color, size: float) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE * size
	n.mesh = q
	if not _shine.has(c):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		m.billboard_keep_scale = true
		m.albedo_texture = soft_tex()
		m.albedo_color = c
		m.no_depth_test = true
		_shine[c] = m
	n.material_override = _shine[c]
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

# a rod or a rope laid from one place to another: the mesh is one metre tall
static func stretch(n: Node3D, a: Vector3, b: Vector3, wide := 1.0) -> void:
	var v := b - a
	var up := v.normalized() if v.length() > 0.01 else Vector3.UP
	var side := up.cross(Vector3.FORWARD if absf(up.z) < 0.9 else Vector3.RIGHT).normalized()
	n.global_transform = Transform3D(Basis(side * wide, up * maxf(v.length(), 0.01), side.cross(up) * wide), (a + b) * 0.5)

static func _light_mat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = c
	return m

# lightning from one place to another: there at once, it flickers, and is gone. Thin arms come off it on the way, and all of it is one ribbon
func zap(a: Vector3, b: Vector3, c: Color, r: float, secs := 0.32) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var way := _jag(a, b)
	var n := _ribbon(st, way, r * 4.5, 0.0, 0)
	var far := a.distance_to(b)
	for k in clampi(int(far / 3.5), 1, 7):
		var from: Vector3 = way[randi_range(1, maxi(1, way.size() * 3 / 4))]
		var off := (b - a) * randf_range(0.10, 0.24) + Vector3(randf_range(-1, 1), randf_range(-0.6, 0.4), randf_range(-1, 1)) * far * 0.15
		n = _ribbon(st, _jag(from, from + off), r * 2.6, 1.0, n)
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/bolt3d.gdshader")
	m.set_shader_parameter("col", c)
	m.set_shader_parameter("strength", 1.0)
	var q := MeshInstance3D.new()
	q.mesh = st.commit()
	q.material_override = m
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.fx_root.add_child(q)
	var tw := q.create_tween()
	tw.tween_property(m, "shader_parameter/strength", 0.30, secs * 0.18).set_delay(secs * 0.16)
	tw.tween_property(m, "shader_parameter/strength", 1.15, secs * 0.10)
	tw.tween_property(m, "shader_parameter/strength", 0.0, secs * 0.56).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(q.queue_free)

# a crooked way from one place to another: halved again and again, each new corner pushed a little to the side
static func _jag(a: Vector3, b: Vector3) -> Array:
	var l := [a, b]
	while l.size() < 65 and l[0].distance_to(l[1]) > 0.34:
		var n := [l[0]]
		for i in l.size() - 1:
			var p: Vector3 = l[i]
			var q: Vector3 = l[i + 1]
			n.append((p + q) * 0.5 + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * minf(1.8, p.distance_to(q) * 0.14))
			n.append(q)
		l = n
	return l

# one arm of it, for shaders/bolt3d.gdshader. thin: 1 = it narrows to a point. Gives back how many corners there are now
static func _ribbon(st: SurfaceTool, way: Array, wide: float, thin: float, first: int) -> int:
	for i in way.size():
		var k := float(i) / (way.size() - 1)
		var run: Vector3 = way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)]
		for s in [-1.0, 1.0]:
			st.set_normal(run.normalized())
			st.set_uv(Vector2(s, k * thin))
			st.set_uv2(Vector2(wide * (1.0 - 0.85 * k * thin), 0.0))
			st.add_vertex(way[i])
		if i > 0:
			var v := first + i * 2
			for x in [v - 2, v - 1, v, v - 1, v + 1, v]:
				st.add_index(x)
	return first + way.size() * 2

# a straight line of light, as thick as it is strong
func beam(a: Vector3, b: Vector3, c: Color, r: float, dur: float) -> void:
	var m := light_mat(Color(c, c.a * 0.75), Color(c.lerp(Color.WHITE, 0.6), c.a), 0.9, 1.0)
	var n := light(m)
	world.fx_root.add_child(n)
	stretch(n, a, b, r * 1.7)
	var tw := n.create_tween()
	tw.tween_property(m, "shader_parameter/strength", 0.0, dur).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)

# steam going out along the ground from a Big Kettle, and up
func steam(pos: Vector3, r: float) -> void:
	var p := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2.3, 2.3)
	q.material = smoke_mat()
	_billow(p)
	p.mesh = q
	p.amount = 46
	p.one_shot = true
	p.explosiveness = 0.88
	p.lifetime = 0.95
	p.direction = Vector3(1, 0, 0)
	p.spread = 180.0
	p.flatness = 0.72
	p.initial_velocity_min = r * 0.9
	p.initial_velocity_max = r * 1.9
	p.damping_min = r * 1.1
	p.damping_max = r * 1.5
	p.gravity = Vector3(0, 1.1, 0)
	var dim := lerpf(1.0, 0.80, float(world.night) if "night" in world else 0.0)
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.25, 1.0])
	g.colors = PackedColorArray([Color(dim, dim, dim, 0.0), Color(0.96 * dim, 0.98 * dim, dim, 0.30), Color(0.95 * dim, 0.98 * dim, dim, 0.0)])
	p.color_ramp = g
	var c := Curve.new()
	c.add_point(Vector2(0, 0.45))
	c.add_point(Vector2(1, 1.5))
	p.scale_amount_curve = c
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.position = pos
	world.fx_root.add_child(p)
	p.emitting = true
	ring(pos - Vector3(0, 0.9, 0), r, Color(0.95, 0.98, 1.0, 0.7), 0.4)
	get_tree().create_timer(1.4, false).timeout.connect(p.queue_free)

# fireflies going round and round whatever they are on
func swarm(r: float, n := 16) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.17, 0.17)
	var m := _light_mat(Color(1, 1, 1, 1))
	m.albedo_texture = soft_tex()
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.vertex_color_use_as_albedo = true
	q.material = m
	p.mesh = q
	p.amount = n
	p.lifetime = 0.9
	p.preprocess = 0.6
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = r
	p.direction = Vector3(0, 1, 0)
	p.spread = 180.0
	p.initial_velocity_min = 0.3
	p.initial_velocity_max = 1.1
	p.tangential_accel_min = -4.0
	p.tangential_accel_max = 4.0
	p.radial_accel_min = -3.0
	p.radial_accel_max = -1.0
	p.gravity = Vector3.ZERO
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.3, 0.7, 1.0])
	g.colors = PackedColorArray([Color(1.0, 0.75, 0.25, 0.0), Color(1.0, 0.86, 0.42, 1.0), Color(1.0, 0.72, 0.25, 0.9), Color(1.0, 0.6, 0.2, 0.0)])
	p.color_ramp = g
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return p

# a cloud of them on its way to somebody. there(who) if they are still alive when it gets to them
func flies(from: Vector3, target, there: Callable) -> void:
	var p := swarm(0.28, 14)
	p.position = from
	world.fx_root.add_child(p)
	_flyers.append({"n": p, "t": target, "last": target.hit_point(), "dmg": 0.0, "src": "", "speed": 9.0, "shell": false, "hit": func(_at, who):
		if who:
			there.call(who)})

static var _soft: Texture2D
# a wave going out from a Tide Engine: a curl of water in an arc, growing until it breaks
static var _wave_mesh: ArrayMesh
static func _wave_arc() -> ArrayMesh:
	if _wave_mesh:
		return _wave_mesh
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# across the wave from behind to in front: how far out, how high, and its colour
	var rows := [[0.72, 0.02, Color(0.35, 0.80, 0.85, 0.0)], [0.86, 0.30, Color(0.28, 0.74, 0.80, 0.45)], [0.95, 0.80, Color(0.55, 0.92, 0.94, 0.80)],
		[1.01, 0.98, Color(1.0, 1.0, 1.0, 0.98)], [1.04, 0.78, Color(0.92, 1.0, 1.0, 0.90)], [1.00, 0.0, Color(0.30, 0.76, 0.82, 0.60)]]
	var n := 26
	for i in n:
		for j in rows.size() - 1:
			var q := []
			for k in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
				var u: float = float(k[0]) / n * 2.0 - 1.0
				var a := u * 0.95
				var r: Array = rows[k[1]]
				var low := 1.0 - 0.75 * absf(u) ** 3.0
				var wob := 1.0 + 0.10 * sin(k[0] * 1.9) * float(k[1] > 1)
				q.append([Vector3(sin(a) * r[0], r[1] * low * wob, cos(a) * r[0]), Color(r[2].r, r[2].g, r[2].b, r[2].a * clampf((1.0 - absf(u)) * 5.0, 0.0, 1.0))])
			for t in [0, 1, 2, 0, 2, 3]:
				st.set_color(q[t][1])
				st.add_vertex(q[t][0])
	_wave_mesh = st.commit()
	return _wave_mesh

func wave(from: Vector3, toward: Vector3, reach: float) -> void:
	var m := MeshInstance3D.new()
	m.mesh = _wave_arc()
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.vertex_color_use_as_albedo = true
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	var dim := lerpf(1.0, 0.72, float(world.night) if "night" in world else 0.0)
	sm.albedo_color = Color(dim, dim, dim, 1.0)
	m.material_override = sm
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.position = from
	m.rotation.y = atan2(toward.x - from.x, toward.z - from.z)
	m.scale = Vector3(1.2, 0.7, 1.2)
	world.fx_root.add_child(m)
	var tw := m.create_tween()
	tw.set_parallel(true)
	tw.tween_property(m, "scale", Vector3(reach, 1.25, reach), 0.62).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(sm, "albedo_color:a", 0.0, 0.26).set_delay(0.40)
	tw.tween_property(m, "position:y", from.y - 0.35, 0.3).set_delay(0.36)
	tw.chain().tween_callback(m.queue_free)

static func soft_tex() -> Texture2D:
	if _soft == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.4, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.5), Color(1, 1, 1, 0)])
		var gt := GradientTexture2D.new()
		gt.gradient = g
		gt.fill = GradientTexture2D.FILL_RADIAL
		gt.fill_from = Vector2(0.5, 0.5)
		gt.fill_to = Vector2(1.0, 0.5)
		gt.width = 64
		gt.height = 64
		_soft = gt
	return _soft

# what smoke, steam and dust are made of: one of four small clouds for every piece (tools/smoke.py), each turned a little.
# (Anything here that turns to the camera needs billboard_keep_scale: without it Godot draws every piece full size,
# those not born yet too, and those are black.)
static var _smoke: StandardMaterial3D
static func smoke_mat() -> StandardMaterial3D:
	if _smoke == null:
		_smoke = StandardMaterial3D.new()
		_smoke.albedo_texture = Art.tex("tex/smoke")
		_smoke.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_smoke.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_smoke.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		_smoke.billboard_keep_scale = true
		_smoke.particles_anim_h_frames = 2
		_smoke.particles_anim_v_frames = 2
		_smoke.particles_anim_loop = false
		_smoke.vertex_color_use_as_albedo = true
	return _smoke

static func _billow(p: CPUParticles3D) -> void:
	p.anim_offset_min = 0.0
	p.anim_offset_max = 1.0
	p.angle_min = -28.0
	p.angle_max = 28.0
	p.angular_velocity_min = -26.0
	p.angular_velocity_max = 26.0

# by night there is less light for smoke and dust to catch
func _by_night(c: Color) -> Color:
	var k := lerpf(1.0, 0.70, float(world.night) if "night" in world else 0.0)
	return Color(c.r * k, c.g * k, c.b * k, c.a)

func _particles(pos: Vector3, c: Color, n: int, spd: float, size: float, grav: float, life: float, additive := false, up := true, smoke := false) -> void:
	var p := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(size, size) * (1.55 if smoke else 1.0)
	var m := smoke_mat()
	if smoke:
		_billow(p)
		c = Color(_by_night(c), c.a * 0.82)
	else:
		m = StandardMaterial3D.new()
		m.albedo_texture = soft_tex()
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.billboard_keep_scale = true
		m.vertex_color_use_as_albedo = true
		if additive:
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	q.material = m
	p.mesh = q
	p.amount = n
	p.one_shot = true
	p.explosiveness = 0.95
	p.lifetime = life
	p.direction = Vector3(0, 1, 0) if up else Vector3(1, 0, 0)
	p.spread = 60.0 if up else 180.0
	p.initial_velocity_min = spd * 0.5
	p.initial_velocity_max = spd
	p.gravity = Vector3(0, -grav, 0)
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.2
	var g := Gradient.new()
	g.set_color(0, c)
	g.set_color(1, Color(c.r, c.g, c.b, 0.0))
	p.color_ramp = g
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0.45 if smoke else 0.6))
	curve.add_point(Vector2(1, 1.5 if smoke else 1.3))
	p.scale_amount_curve = curve
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.position = pos
	world.fx_root.add_child(p)
	p.emitting = true
	get_tree().create_timer(life + 0.3, false).timeout.connect(p.queue_free)

func sparks(pos: Vector3, c: Color) -> void:
	_particles(pos, c, 10, 5.0, 0.16, 10.0, 0.35, true)

func puff(pos: Vector3, c: Color, n := 10, size := 0.7) -> void:
	_particles(pos, c, n, 1.6, size * 0.9, -0.6, 0.9, false, true, true)

# water thrown up: a crown of it that opens and drops back, a spout in the middle, drops that fall further out, and a ring running over the water
func splash(pos: Vector3) -> void:
	Audio.at(pos).sfx("splash", 0.30)
	for k in 2:
		var n := MeshInstance3D.new()
		n.mesh = _crown()
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.vertex_color_use_as_albedo = true
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.albedo_color = _by_night(Color(1, 1, 1, 1))
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.position = pos - Vector3(0, 0.05, 0)
		n.rotation.y = randf() * TAU
		n.scale = Vector3(0.35, 0.25, 0.35)
		world.fx_root.add_child(n)
		var wide := randf_range(0.95, 1.15) * (1.0 if k == 0 else 0.42)
		var high := randf_range(1.0, 1.3) * (1.0 if k == 0 else 1.75)
		var up := 0.16 if k == 0 else 0.22
		var tw := n.create_tween()
		tw.tween_property(n, "scale", Vector3(wide, high, wide), up).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(n, "scale", Vector3(wide * 1.45, 0.10, wide * 1.45), 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(m, "albedo_color:a", 0.0, 0.18).set_delay(0.16)
		tw.tween_callback(n.queue_free)
	_particles(pos + Vector3(0, 0.3, 0), _by_night(Color(0.90, 0.99, 1.0, 0.95)), 22, 7.0, 0.15, 15.0, 0.9)
	ring(pos, 1.9, _by_night(Color(0.75, 0.96, 1.0, 0.8)), 0.75)

# tongues of water in a ring, curling outwards: one metre high, for splash()
static var _crown_mesh: ArrayMesh
static func _crown() -> ArrayMesh:
	if _crown_mesh:
		return _crown_mesh
	const N := 126
	const TALL := [1.0, 0.52, 0.84, 0.44, 1.08, 0.66, 0.38, 0.94, 0.58, 0.80, 0.42, 1.02, 0.62, 0.48]
	const LEAN := [0.2, -0.5, 0.4, 0.1, -0.3, 0.6, -0.1, 0.3, -0.6, 0.0, 0.5, -0.2, -0.4, 0.35]
	# out from the middle, up, how much water there is, how white it is
	const ROWS := [[0.44, 0.0, 0.0, 0.1], [0.48, 0.12, 0.50, 0.1], [0.54, 0.34, 0.50, 0.25], [0.64, 0.60, 0.62, 0.55], [0.80, 0.84, 0.80, 0.95], [1.02, 1.0, 0.0, 1.0]]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in N + 1:
		var a := TAU * i / N
		var f := fposmod(float(i) / N * TALL.size(), 1.0)
		var which := int(float(i % N) / N * TALL.size())
		var tall: float = TALL[which]
		var tongue := pow(sin(f * PI), 1.3)                  # 0 between two of them, 1 in the middle of one
		for j in ROWS.size():
			var q: Array = ROWS[j]
			var up := float(q[1])
			var h: float = up * lerpf(1.0, lerpf(0.34, tall, tongue), smoothstep(0.05, 0.6, up))
			var r: float = lerpf(0.46, float(q[0]), lerpf(0.45, 1.0, tongue) * lerpf(0.8, 1.05, tall))
			var way := a + ((0.5 - f) * 0.35 + float(LEAN[which]) * tongue * 0.55) * TAU / TALL.size() * up     # they draw together towards the tip, and lean
			st.set_color(Color(0.26, 0.70, 0.78).lerp(Color(0.95, 1.0, 1.0), clampf(float(q[3]) + 0.35 * absf(f - 0.5), 0.0, 1.0)) * Color(1, 1, 1, float(q[2]) * lerpf(0.35, 1.0, tongue)))
			st.add_vertex(Vector3(cos(way) * r, h, sin(way) * r))
	var w := ROWS.size()
	for i in N:
		for j in w - 1:
			var v := i * w + j
			for x in [v, v + 1, v + w, v + 1, v + w + 1, v + w]:
				st.add_index(x)
	_crown_mesh = st.commit()
	return _crown_mesh

func death(pos: Vector3, corrupt := true) -> void:
	_particles(pos + Vector3(0, 0.5, 0), Color(0.62, 0.30, 0.95, 0.85) if corrupt else Color(1, 1, 1, 0.8), 14, 2.2, 0.55, -1.0, 0.95, false, true, true)
	_particles(pos + Vector3(0, 0.5, 0), Color(1.0, 0.85, 0.5, 1.0), 10, 4.0, 0.14, 7.0, 0.5, true)
	world.flash_light(pos + Vector3(0, 0.6, 0), 3.5, 2.5, Color(0.7, 0.4, 1.0), 0.35)

func build_dust(pos: Vector3) -> void:
	_particles(pos + Vector3(0, 0.2, 0), Color(0.85, 0.78, 0.65, 0.8), 18, 2.6, 0.8, -1.0, 1.0, false, true, true)
	_particles(pos + Vector3(0, 1.0, 0), Color(1.0, 0.85, 0.45, 1.0), 14, 4.5, 0.15, 5.0, 0.6, true)
	world.flash_light(pos + Vector3(0, 1.0, 0), 5.0, 3.0, Color(1.0, 0.8, 0.5), 0.6)
