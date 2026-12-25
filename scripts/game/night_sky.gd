class_name NightSky
extends Node3D
# The weather and sights of a designed night: sea fog rolling in, rain and lightning, the fire
# ship that passes on the horizon, and the Keeper's signal flares.

var world: World
var cam: Cam3D
var fx: Fx
var t := 0.0
var fog_goal := 0.0
var storm := false
var gale := false
var streaks: CPUParticles3D        # the wind made visible: long pale threads, leaves and spray going by from the west
var rain: CPUParticles3D
var ripple_t := 0.0
var flash := 0.0
var bolts: Array = []        # [{nodes, t}]
var ship: Node3D
var ship_t := -1.0
var ship_lights: Array = []
var flares: Array = []       # [{node, from, to, t, dur, cb}]
var hanging: Array = []      # [{light, pos, t}]

const SHIP_FROM := Vector3(-62, 0, -33)
const SHIP_TO := Vector3(62, 0, -30)
const SHIP_TIME := 150.0

func setup(w: World, c: Cam3D, f: Fx) -> void:
	world = w
	cam = c
	fx = f
	_make_rain()
	_make_streaks()

func begin(mods: Array) -> void:
	fog_goal = 0.0
	if "fog" in mods:
		fog_goal = 0.6
	storm = "storm" in mods
	gale = "gale" in mods
	streaks.emitting = gale
	if storm:
		fog_goal = maxf(fog_goal, 0.32)
	rain.emitting = storm
	Audio.ambient("rain", storm, 0.55)
	Audio.ambient("wind", "fog" in mods or storm or gale, 0.45 if not gale else 0.85)
	if "raiders" in mods:
		_ship_start()

func end() -> void:
	fog_goal = 0.0
	storm = false
	gale = false
	rain.emitting = false
	streaks.emitting = false
	Audio.ambient_off()
	if ship:
		var tw := create_tween()
		var s := ship
		tw.tween_property(s, "position:y", -4.0, 3.0)
		tw.tween_callback(s.queue_free)
		ship = null
		ship_lights.clear()
	for h in hanging:
		if is_instance_valid(h.light):
			h.light.queue_free()
	hanging.clear()

# ---------- rain ----------
func _make_rain() -> void:
	rain = CPUParticles3D.new()
	rain.amount = 1800
	rain.lifetime = 1.0
	rain.preprocess = 1.0
	rain.local_coords = false
	rain.emitting = false
	rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	rain.emission_box_extents = Vector3(26, 0.5, 20)
	rain.direction = Vector3(0.18, -1, 0.05)
	rain.spread = 3.0
	rain.initial_velocity_min = 20.0
	rain.initial_velocity_max = 25.0
	rain.gravity = Vector3(0, -12, 0)
	var q := QuadMesh.new()
	q.size = Vector2(0.018, 0.7)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.72, 0.84, 0.95, 0.26)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	m.billboard_keep_scale = true
	q.material = m
	rain.mesh = q
	rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(rain)

# ---------- wind ----------
func _make_streaks() -> void:
	streaks = wind_streaks(90)
	add_child(streaks)

# slow, soft snow, drifting down round wherever the camera looks
static func snowfall(n := 260) -> CPUParticles3D:
	var s := CPUParticles3D.new()
	s.amount = n
	s.lifetime = 7.0
	s.preprocess = 7.0
	s.local_coords = false
	s.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	s.emission_box_extents = Vector3(24, 1.0, 20)
	s.direction = Vector3(0.35, -1, 0.1)
	s.spread = 14.0
	s.initial_velocity_min = 1.5
	s.initial_velocity_max = 2.6
	s.gravity = Vector3.ZERO
	s.scale_amount_min = 0.5
	s.scale_amount_max = 1.25
	var q := QuadMesh.new()
	q.size = Vector2(0.17, 0.17)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = Fx.soft_tex()
	m.albedo_color = Color(0.95, 0.97, 1.0, 0.85)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.billboard_keep_scale = true
	q.material = m
	s.mesh = q
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.12, 0.8, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	s.color_ramp = g
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return s

static func wind_streaks(n: int) -> CPUParticles3D:
	var s := CPUParticles3D.new()
	s.amount = n
	s.lifetime = 1.7
	s.preprocess = 1.7
	s.local_coords = false
	s.emitting = false
	s.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	s.emission_box_extents = Vector3(24, 3.5, 22)
	s.direction = Vector3(1, -0.02, 0.22)
	s.spread = 4.0
	s.initial_velocity_min = 15.0
	s.initial_velocity_max = 24.0
	s.gravity = Vector3.ZERO
	var q := QuadMesh.new()
	q.size = Vector2(3.4, 0.035)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = Fx.soft_tex()
	m.albedo_color = Color(0.80, 0.90, 1.0, 0.42)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	q.material = m
	q.orientation = PlaneMesh.FACE_Y
	s.mesh = q
	s.rotation.y = -0.216
	s.direction = Vector3(1, -0.02, 0)
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.3, 0.7, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0.8), Color(1, 1, 1, 0)])
	s.color_ramp = g
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return s

# one great breath of it
func gust() -> void:
	cam.shake = maxf(cam.shake, 0.2)
	Audio.sfx("gust", 0.8)
	streaks.speed_scale = 1.8
	get_tree().create_timer(1.6, false).timeout.connect(func(): streaks.speed_scale = 1.0)

# ---------- lightning ----------
func strike(pos: Vector3, near := true) -> void:
	var top := pos + Vector3(randf_range(-6, 6), 34.0, randf_range(-6, 6))
	var nodes: Array = []
	_bolt_line(top, pos, 12, 0.12, nodes)
	# one or two forks
	for k in randi_range(1, 2):
		var f := 0.3 + randf() * 0.35
		var a := top.lerp(pos, f) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1))
		var b := a + Vector3(randf_range(-5, 5), -randf_range(5, 9), randf_range(-4, 4))
		_bolt_line(a, b, 5, 0.06, nodes)
	bolts.append({"nodes": nodes, "t": 0.0})
	flash = 1.0 if near else 0.55
	world.flash_light(pos + Vector3(0, 2.5, 0), 22.0 if near else 30.0, 9.0, Color(0.75, 0.85, 1.0), 0.45)
	if near:
		fx.ring(pos, 3.0, Color(0.8, 0.9, 1.0, 1.0), 0.4)
		fx.puff(pos + Vector3(0, 0.3, 0), Color(0.75, 0.8, 0.9, 0.8), 10, 0.8)
		fx.sparks(pos + Vector3(0, 0.4, 0), Color(0.8, 0.9, 1.0))
		cam.shake = maxf(cam.shake, 0.5)
	var delay := 0.15 if near else randf_range(0.6, 1.4)
	get_tree().create_timer(delay).timeout.connect(func(): Audio.sfx("thunder", 1.0 if near else 0.55))

func _bolt_line(a: Vector3, b: Vector3, segs: int, r: float, nodes: Array) -> void:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.85, 0.92, 1.0)
	m.emission_enabled = true
	m.emission = Color(0.7, 0.85, 1.0)
	m.emission_energy_multiplier = 6.0
	var prev := a
	for i in range(1, segs + 1):
		var f := float(i) / segs
		var p := a.lerp(b, f)
		if i < segs:
			p += Vector3(randf_range(-1, 1), randf_range(-0.3, 0.3), randf_range(-1, 1)) * 1.4 * (1.0 - f * 0.6)
		var c := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		var l := prev.distance_to(p)
		cm.top_radius = r
		cm.bottom_radius = r * 0.8
		cm.height = l
		cm.radial_segments = 4
		cm.rings = 1
		c.mesh = cm
		c.material_override = m
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(c)
		var mid := (prev + p) * 0.5
		var dir := (p - prev).normalized()
		var side := dir.cross(Vector3.FORWARD if absf(dir.z) < 0.9 else Vector3.RIGHT).normalized()
		c.global_transform = Transform3D(Basis(side, dir, side.cross(dir)), mid)
		nodes.append(c)
		prev = p

# a strike far out to sea, for the look of the storm
func sea_strike() -> void:
	var a := randf() * TAU
	var r := randf_range(40, 70)
	var p := Vector3(cos(a) * r, World.HIGH_TIDE, -absf(sin(a)) * r - 10.0)
	strike(p, false)

# ---------- the fire ship ----------
func _ship_start() -> void:
	if ship:
		return
	ship = ModelLib.make("raider_ship")
	ship.scale = Vector3.ONE * 1.7
	add_child(ship)
	ship_t = 0.0
	ship_lights.clear()
	for mk in ship.find_children("fire*", "", true, false):
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.5, 0.18)
		l.omni_range = 9.0
		l.light_energy = 3.0
		l.shadow_enabled = false
		(mk as Node3D).add_child(l)
		ship_lights.append(l)
	for ap in ship.find_children("*", "AnimationPlayer", true, false):
		var p: AnimationPlayer = ap
		if p.has_animation("sail"):
			p.get_animation("sail").loop_mode = Animation.LOOP_LINEAR
			p.play("sail")
	_place_ship()

func _place_ship() -> void:
	var f := clampf(ship_t / SHIP_TIME, 0.0, 1.0)
	var p := SHIP_FROM.lerp(SHIP_TO, f)
	p.y = World.HIGH_TIDE - 0.9 + sin(t * 0.9) * 0.15
	ship.position = p
	var d := SHIP_TO - SHIP_FROM
	ship.rotation = Vector3(sin(t * 0.7) * 0.03, atan2(-d.z, d.x), sin(t * 0.9 + 1.0) * 0.05)

# ---------- signal flares ----------
func launch_flare(from: Vector3, to: Vector3, kind: String, cb: Callable) -> void:
	var n := ModelLib.make("flare")
	n.scale = Vector3.ONE * 1.6
	add_child(n)
	n.position = from
	var l := OmniLight3D.new()
	l.light_color = Director.FLARES[kind].col
	l.omni_range = 7.0
	l.light_energy = 3.0
	l.shadow_enabled = false
	n.add_child(l)
	var dur := clampf(from.distance_to(to) / 18.0, 0.7, 1.6)
	flares.append({"node": n, "from": from, "to": to, "t": 0.0, "dur": dur, "cb": cb, "kind": kind})
	Audio.sfx({"star": "flare_star", "moon": "flare_moon"}.get(kind, "flare"))

func _flare_burst(to: Vector3, kind: String) -> void:
	var q: Dictionary = Director.FLARES[kind]
	var c: Color = q.col
	var pale := c.lerp(Color.WHITE, 0.45)
	var r: float = Director.flare_r() * float(q.r)
	fx.ring(to, r, c, 0.5)
	fx.puff(to + Vector3(0, 0.5, 0), Color(pale, 0.85), 18, 1.1)
	for k in 3:
		fx.sparks(to + Vector3(randf_range(-1, 1), 0.6, randf_range(-1, 1)), pale)
	world.flash_light(to + Vector3(0, 2.0, 0), 14.0, 10.0, pale, 0.6)
	cam.shake = maxf(cam.shake, 0.35 if kind == "red" else 0.1)
	# a parachute light that hangs over the spot and drifts down
	var h := OmniLight3D.new()
	h.light_color = pale
	h.omni_range = maxf(11.0, r * 2.4)
	h.shadow_enabled = false
	add_child(h)
	var glow := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.22
	sm.height = 0.44
	glow.mesh = sm
	var gm := StandardMaterial3D.new()
	gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gm.albedo_color = pale
	gm.emission_enabled = true
	gm.emission = c
	gm.emission_energy_multiplier = 8.0
	glow.material_override = gm
	h.add_child(glow)
	hanging.append({"light": h, "pos": to, "t": 0.0, "burns": float(q.light), "strong": 5.0 if kind == "red" else 11.0, "high": 6.0 if kind == "red" else 8.0})
	if kind != "red":
		# how far it reaches can be seen for as long as it burns
		var ring := fx.range_ring(to, r, Color(c, 0.75))
		var tw := ring.create_tween()
		tw.tween_interval(float(q.light))
		tw.tween_callback(ring.queue_free)

func _process(delta: float) -> void:
	t += delta
	# fog eases in and out
	if absf(world.fog - fog_goal) > 0.002:
		world.fog = move_toward(world.fog, fog_goal, delta * 0.12)
		world.set_daylight(world.night, world.dusk)
	if streaks.emitting:
		streaks.global_position = cam.target + Vector3(-10.0, 5.0, 0.0)
	# rain follows the camera
	if rain.emitting:
		rain.global_position = cam.target + Vector3(-3.0, 15.0, 0.0)
		ripple_t -= delta
		if ripple_t <= 0.0:
			ripple_t = 0.07
			var p := cam.target + Vector3(randf_range(-22, 22), 0, randf_range(-16, 16))
			if world.ground_y(p.x, p.z) < world.tide - 0.1:
				fx.ring(Vector3(p.x, world.tide + 0.02, p.z), 0.5, Color(0.8, 0.9, 1.0, 0.45), 0.5)
	# lightning flash on the whole scene
	if flash > 0.0:
		flash = maxf(0.0, flash - delta * 3.5)
		world.env.adjustment_brightness = 1.08 + flash * float(G.settings.shake) * 0.9 * (0.6 + 0.4 * sin(t * 60.0))
		if flash <= 0.0:
			world.set_daylight(world.night, world.dusk)
	for b in bolts.duplicate():
		b.t += delta
		var vis: bool = b.t < 0.08 or (b.t > 0.12 and b.t < 0.22)
		for n in b.nodes:
			(n as Node3D).visible = vis
		if b.t > 0.26:
			for n in b.nodes:
				n.queue_free()
			bolts.erase(b)
	# the fire ship
	if ship:
		ship_t += delta
		_place_ship()
		for l in ship_lights:
			(l as OmniLight3D).light_energy = 2.6 + sin(t * 13.0 + l.get_instance_id() % 7) * 0.6 + randf() * 0.5
		if randf() < delta * 6.0:
			fx.puff(ship.position + Vector3(randf_range(-6, 6), randf_range(4, 10), randf_range(-1, 1)), Color(0.38, 0.33, 0.33, 0.5), 2, 1.4)
		if ship_t > SHIP_TIME:
			ship.queue_free()
			ship = null
			ship_lights.clear()
	# flares in flight
	for f in flares.duplicate():
		f.t += delta
		var k: float = clampf(f.t / f.dur, 0.0, 1.0)
		var p: Vector3 = (f.from as Vector3).lerp(f.to, k)
		p.y += sin(k * PI) * (4.0 + (f.from as Vector3).distance_to(f.to) * 0.25)
		var n: Node3D = f.node
		var last := n.position
		n.position = p
		if p.distance_to(last) > 0.01:
			n.look_at(p + (p - last), Vector3.UP if absf((p - last).normalized().y) < 0.95 else Vector3.RIGHT)
		if randf() < delta * 40.0:
			fx.sparks(p, Color(1.0, 0.55, 0.4))
		if k >= 1.0:
			n.queue_free()
			flares.erase(f)
			_flare_burst(f.to, f.kind)
			(f.cb as Callable).call(f.to)
	for h in hanging.duplicate():
		h.t += delta
		var l: OmniLight3D = h.light
		l.position = h.pos + Vector3(sin(h.t * 0.8) * 0.4, h.high - h.t * h.high * 0.7 / h.burns, 0)
		l.light_energy = h.strong * clampf((h.burns - h.t) / 1.5, 0.0, 1.0) * (0.9 + randf() * 0.2)
		if h.t > h.burns:
			l.queue_free()
			hanging.erase(h)
