class_name Life
extends Node3D
# The small living things around an island: gulls, butterflies, fish and shore crabs, now and then
# dolphins or a whale far out, and when the light goes fireflies and jellyfish. They are only there to
# be looked at: they take no clicks, change nothing in the game and are never saved.
# Each kind is one MultiMesh, moved from here and bent by its own shader, so a whole flock is one drawing.
# The models come from blender/life.py and face along +Z.

# How many of each live where. leap and far = seconds between jumping fish, and between visits of
# dolphins or a whale; near = how close somebody may come; jelly_day = how clear jellyfish are by day.
const MIX := {
	"home": {"gulls": 6, "flies": 12, "darts": 0, "shoals": 5, "crabs": 6, "jellies": 8, "sparks": 56,
		"leap": Vector2(12, 28), "far": Vector2(40, 110), "near": 1.0, "jelly_day": 0.0},
	"reef": {"gulls": 3, "flies": 4, "darts": 0, "shoals": 7, "crabs": 11, "jellies": 3, "sparks": 20,
		"leap": Vector2(7, 17), "far": Vector2(30, 80), "near": 1.0, "jelly_day": 0.0},
	"gulls": {"gulls": 11, "flies": 4, "darts": 0, "shoals": 3, "crabs": 4, "jellies": 2, "sparks": 18,
		"leap": Vector2(12, 26), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.0},
	"garden": {"gulls": 2, "flies": 14, "darts": 6, "shoals": 4, "crabs": 2, "jellies": 12, "sparks": 40,
		"leap": Vector2(14, 30), "far": Vector2(50, 120), "near": 1.0, "jelly_day": 0.8},
	"wreck": {"gulls": 6, "flies": 0, "darts": 0, "shoals": 3, "crabs": 9, "jellies": 3, "sparks": 12,
		"leap": Vector2(12, 28), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.0},
	"drowned": {"gulls": 1, "flies": 0, "darts": 0, "shoals": 3, "crabs": 3, "jellies": 5, "sparks": 10,
		"leap": Vector2(25, 50), "far": Vector2(80, 160), "near": 1.5, "jelly_day": 0.45},
	"heron": {"gulls": 7, "flies": 5, "darts": 4, "shoals": 5, "crabs": 8, "jellies": 3, "sparks": 18,
		"leap": Vector2(10, 24), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.0},
	"cove": {"gulls": 2, "flies": 0, "darts": 0, "shoals": 3, "crabs": 5, "jellies": 3, "sparks": 8,
		"leap": Vector2(20, 45), "far": Vector2(80, 160), "near": 1.5, "jelly_day": 0.2},
	"kites": {"gulls": 10, "flies": 14, "darts": 3, "shoals": 5, "crabs": 6, "jellies": 2, "sparks": 24,
		"leap": Vector2(9, 22), "far": Vector2(35, 90), "near": 1.0, "jelly_day": 0.0},
	"stormhead": {"gulls": 2, "flies": 0, "darts": 0, "shoals": 3, "crabs": 4, "jellies": 5, "sparks": 10,
		"leap": Vector2(22, 48), "far": Vector2(60, 140), "near": 1.4, "jelly_day": 0.3},
	"stair": {"gulls": 5, "flies": 10, "darts": 4, "shoals": 5, "crabs": 5, "jellies": 6, "sparks": 40,
		"leap": Vector2(12, 28), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.5},
	"theatre": {"gulls": 6, "flies": 12, "darts": 4, "shoals": 5, "crabs": 6, "jellies": 5, "sparks": 40,
		"leap": Vector2(12, 28), "far": Vector2(35, 90), "near": 1.0, "jelly_day": 0.3},
	"mangrove": {"gulls": 3, "flies": 14, "darts": 14, "shoals": 7, "crabs": 12, "jellies": 3, "sparks": 60,
		"leap": Vector2(8, 20), "far": Vector2(60, 140), "near": 1.0, "jelly_day": 0.0},
	"bones": {"gulls": 8, "flies": 12, "darts": 3, "shoals": 5, "crabs": 6, "jellies": 5, "sparks": 40,
		"leap": Vector2(12, 28), "far": Vector2(14, 36), "near": 1.0, "jelly_day": 0.3},
	"moonwell": {"gulls": 4, "flies": 16, "darts": 6, "shoals": 5, "crabs": 5, "jellies": 9, "sparks": 60,
		"leap": Vector2(12, 28), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.6},
	"pear": {"gulls": 5, "flies": 18, "darts": 4, "shoals": 5, "crabs": 5, "jellies": 4, "sparks": 50,
		"leap": Vector2(12, 28), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.1},
	"abbey": {"gulls": 7, "flies": 12, "darts": 5, "shoals": 5, "crabs": 5, "jellies": 5, "sparks": 40,
		"leap": Vector2(12, 28), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.3},
	"yard": {"gulls": 10, "flies": 5, "darts": 2, "shoals": 4, "crabs": 10, "jellies": 3, "sparks": 20,
		"leap": Vector2(12, 28), "far": Vector2(40, 100), "near": 1.0, "jelly_day": 0.0},
	"winter": {"gulls": 5, "flies": 0, "darts": 0, "shoals": 3, "crabs": 2, "jellies": 2, "sparks": 6,
		"leap": Vector2(20, 45), "far": Vector2(18, 45), "near": 1.0, "jelly_day": 0.2},
}
const FISH_IN := Vector2i(13, 21)    # fish in a shoal
const DRY := -0.55                   # ground above this is no water for fish at low tide
const TRAIL := 0.09                  # metres between the points a shoal remembers
const DOLPHIN_WAVE := 6.4            # metres from one crest to the next
const WHALE_WAVE := 5.5

enum { SOAR, COME, STAND, FLOAT, GO, GONE }


# many copies of one mesh, drawn together
class Herd:
	var mm := MultiMesh.new()
	var node := MultiMeshInstance3D.new()
	var mat := ShaderMaterial.new()

	# order: 0 for solid things; above that, see-through ones, drawn straight after the sea in that order
	func _init(owner: Life, mesh: Mesh, shader: Shader, n: int, order := 0, casts := false) -> void:
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.use_colors = OldCards.here      # (with OpenGL what has none is black)
		mm.mesh = mesh
		mm.instance_count = n
		if mm.use_colors:
			for i in n:
				mm.set_instance_color(i, Color.WHITE)
		mm.custom_aabb = AABB(Vector3(-200, -20, -200), Vector3(400, 60, 400))
		mat.shader = shader
		if order > 0:
			mat.render_priority = owner.after_sea
			node.sorting_offset = order * 0.5
		node.multimesh = mm
		node.material_override = mat
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if casts else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		owner.add_child(node)
		for i in n:
			hide(i)

	func put(i: int, b: Basis, p: Vector3, c: Color) -> void:
		mm.set_instance_transform(i, Transform3D(b, p))
		mm.set_instance_custom_data(i, c)

	func hide(i: int) -> void:
		mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -50, 0)))


class Gull:
	var state := SOAR
	var t := 0.0                     # seconds in this state
	var wait := 0.0                  # seconds until it wants something else
	var pos := Vector3.ZERO
	var vel := Vector3.ZERO
	var yaw := 0.0
	var pitch := 0.0
	var bank := 0.0
	var turn := 0.0
	var rise := 0.0
	var pace := 5.4
	var beat := 0.0                  # where the wings are in their beat
	var rate := 2.7                  # beats a second
	var power := 0.0                 # how strongly they beat
	var power_to := 0.0
	var rhythm := 0.0                # seconds until it changes between beating and gliding
	var fold := -1.0                 # -1 flying, 0 flying with the feet down, 1 standing
	var ring := Vector3.ZERO         # the loop it flies: its middle, and
	var ring_r := 9.0
	var ring_way := 1.0
	var perch := -1
	var from := Vector3.ZERO         # the curve it follows when it lands or takes off
	var from_v := Vector3.ZERO
	var to := Vector3.ZERO
	var to_v := Vector3.ZERO
	var dur := 1.0
	var look := Vector2.ZERO         # where the head points: sideways, down
	var look_to := Vector2.ZERO
	var act := ""
	var act_t := 0.0
	var yaw_to := 0.0
	var step := 0.0
	var nerve := 0.2                 # how long it takes to be startled
	var scare := 0.0
	var size := 1.0
	var idle := 0.0


class Fly:
	var pos := Vector3.ZERO
	var vel := Vector3.ZERO
	var goal := Vector3.ZERO
	var yaw := 0.0
	var place := -1                  # the flower it is making for, or sits on
	var state := 0                   # 0 dancing, 1 settling, 2 sitting
	var t := 0.0
	var hops := 3
	var jig := Vector3.ZERO
	var jig_t := 0.0
	var beat := 0.0
	var rest := 0.0                  # 0 wings beating, 1 wings at rest
	var num := 0.0
	var tint := 0
	var size := 1.0
	var mate: Fly = null             # two that meet spiral up round each other for a moment
	var mate_t := 0.0
	var mate_way := 0.0


class Dart:
	var pos := Vector3.ZERO
	var from := Vector3.ZERO
	var to := Vector3.ZERO
	var t := 0.0
	var dur := 1.0
	var flying := false
	var yaw := 0.0
	var yaw_to := 0.0
	var num := 0.0
	var tint := 0


class Shoal:
	var pos := Vector2.ZERO
	var way := 0.0                   # direction, as an angle on the map
	var speed := 0.2
	var speed_to := 0.2
	var t := 0.0
	var goal := Vector2.ZERO
	var trail := PackedVector2Array()    # where the first fish has been, a point every TRAIL metres
	var past := 0.0                  # metres since the last of those points
	var fear := 0.0
	var first := 0
	var count := 0
	var shown := false


class Crab:
	var home := Vector3.ZERO         # its burrow
	var pos := Vector3.ZERO
	var goal := Vector3.ZERO
	var yaw := 0.0
	var state := 0                   # 0 out, 1 walking, 2 running home, 3 down the hole, 4 peeping out
	var t := 0.0
	var phase := 0.0
	var speed := 0.0                 # sideways: + towards its own left
	var claws := 0.1
	var claws_to := 0.1
	var eyes := 1.0
	var eyes_to := 1.0
	var sink := 0.0                  # 0 out, 1 out of sight
	var sink_to := 0.0
	var up := Vector3.UP
	var size := 0.75
	var idle := 0.0


class Drop:
	var pos := Vector3.ZERO
	var vel := Vector3.ZERO
	var age := 0.0
	var life := 1.0
	var kind := 0.0                  # 0 water, 1 spray, 2 sand
	var size := 0.06
	var grow := 0.0


class Ripple:
	var pos := Vector3.ZERO
	var age := 0.0
	var life := 1.0
	var size := 1.0
	var strength := 1.0
	var num := 0.0


var kind := "home"
var rect := Rect2()
var height := Callable()
var tide := Callable()
var covered := Callable()            # (x, z) -> bool: cloud hides this spot just now (may be left out)
var perches: Array[Vector3] = []
var flowers: Array[Vector3] = []
var avoid: Array[Vector3] = []
var cam: Camera3D
var rng := RandomNumberGenerator.new()
var night := 0.0
var dusk := 0.0
var calm := true
var walkers := PackedVector3Array()
var sea := 0.0                       # the tide, read once a frame
var time_s := 0.0
var view := Rect2()                  # the part of the map the camera sees, with a margin
var focus := Vector2.ZERO            # the middle of it
var sun: DirectionalLight3D
var mix: Dictionary = MIX.home
var after_sea := 1                   # drawing order of what shows through the water or lies on it

var _nx := 0
var _nz := 0
var _ground := PackedFloat32Array()  # heights, one a metre
var _shore := PackedFloat32Array()   # metres to the nearest dry land
var _cliffs: Array[Vector3] = []
var _shallows: Array[Vector2] = []
var _look_t := 0.0
var _who := Vector3.ZERO             # the walker found by the last _near()
var _wind := 0.0

var _gulls: Array[Gull] = []
var _gull_h: Herd
var _shade_h: Herd
var _taken := {}                     # perch -> gull
var _flies: Array[Fly] = []
var _fly_h: Herd
var _fly_show := 1.0
var _meet_t := 0.0
var _darts: Array[Dart] = []
var _dart_h: Herd
var _shoals: Array[Shoal] = []
var _fish_h: Herd
var _fish_show := 0.0
var _f_lag := PackedFloat32Array()
var _f_side := PackedFloat32Array()
var _f_deep := PackedFloat32Array()
var _f_num := PackedFloat32Array()
var _f_size := PackedFloat32Array()
var _f_yaw := PackedFloat32Array()
var _f_beat := PackedFloat32Array()
var _f_flash := PackedFloat32Array()
var _f_off := PackedVector2Array()
var _f_vel := PackedVector2Array()
var _f_was := PackedVector2Array()
var _crabs: Array[Crab] = []
var _crab_h: Herd
var _hole_h: Herd
var _spark_h: Herd
var _jelly_h: Herd
var _glow := 0.0
var _drops: Array[Drop] = []
var _drop_h: Herd
var _drops_on := false
var _ripples: Array[Ripple] = []
var _ripple_h: Herd
var _ripples_on := false
var _leap_h: Herd
var _leap_wait := 8.0
var _leap_t := -1.0                  # seconds since it broke the surface; -1 = not jumping
var _leap := {}
var _far_wait := 30.0
var _far := {}                       # the visit going on out at sea
var _pod_h: Herd
var _whale_h: Herd


# ---------- setting up ----------

func setup(o: Dictionary) -> void:
	clear()
	kind = str(o.get("kind", "home"))
	mix = MIX.get(kind, MIX.home)
	rect = o.get("rect", Rect2(-34, -26, 68, 52))
	height = o.height
	tide = o.tide
	covered = o.get("covered", Callable())
	cam = o.get("cam")
	rng.seed = int(o.get("seed", 1))
	perches.assign(o.get("perches", []))
	flowers.assign(o.get("flowers", []))
	avoid.assign(o.get("avoid", []))
	sea = tide.call()
	_wind = rng.randf_range(-1.1, 1.1)
	after_sea = 1
	for n in get_parent().get_children():
		if n is DirectionalLight3D and sun == null:
			sun = n
		elif n is MeshInstance3D and n.mesh is PlaneMesh and not n.mesh is QuadMesh and n.material_override is ShaderMaterial:
			# the sea goes first of all see-through things; then come shoals and rings, and clouds cover both
			n.material_override.render_priority = -2
			after_sea = -1
	_survey()
	_see()
	_add_ripples()
	_add_gulls(int(mix.gulls))
	_add_flies(int(mix.flies))
	_add_darts(int(mix.darts))
	_add_shoals(int(mix.shoals))
	_add_crabs(int(mix.crabs))
	_add_sparks(int(mix.sparks))
	_add_jellies(int(mix.jellies))
	_add_far()

func clear() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	for a in [_gulls, _flies, _darts, _shoals, _crabs, _drops, _ripples, _cliffs, _shallows]:
		a.clear()
	for a in [_f_lag, _f_side, _f_deep, _f_num, _f_size, _f_yaw, _f_beat, _f_flash, _f_off, _f_vel, _f_was]:
		a.clear()
	_taken.clear()
	_gull_h = null
	_shade_h = null
	_fly_h = null
	_dart_h = null
	_fish_h = null
	_crab_h = null
	_hole_h = null
	_spark_h = null
	_jelly_h = null
	_drop_h = null
	_ripple_h = null
	_leap_h = null
	_pod_h = null
	_whale_h = null
	_far = {}
	_leap_t = -1.0
	_drops_on = false
	_ripples_on = false
	sun = null

func set_light(n: float, d: float) -> void:
	night = n
	dusk = d

func set_walkers(points: Array) -> void:
	walkers = PackedVector3Array(points)

func set_calm(on: bool) -> void:
	calm = on


# ---------- each frame ----------

func _process(delta: float) -> void:
	if _gull_h == null:
		return
	var dt := minf(delta, 0.1)
	time_s += dt
	sea = tide.call()
	_look_t -= dt
	if _look_t <= 0.0:
		_look_t = 0.2
		_see()
	_gulls_go(dt)
	_flies_go(dt)
	_darts_go(dt)
	_shoals_go(dt)
	_crabs_go(dt)
	_lights_go(dt)
	_leap_go(dt)
	_far_go(dt)
	_drops_go(dt)
	_ripples_go(dt)

# a value drawn towards another, quickly at first and then gently, the same at any frame rate
func _to(a: float, b: float, rate: float, dt: float) -> float:
	return lerpf(a, b, 1.0 - exp(-rate * dt))

func _any(a: float, b: float) -> float:
	return rng.randf_range(a, b)


# ---------- the lie of the land ----------

# Notes the heights once, a metre apart, and how far each spot of water is from dry land, so that
# finding the way costs almost nothing later.
func _survey() -> void:
	_nx = int(ceilf(rect.size.x)) + 1
	_nz = int(ceilf(rect.size.y)) + 1
	var n := _nx * _nz
	_ground.resize(n)
	_shore.resize(n)
	for k in n:
		var y: float = height.call(rect.position.x + k % _nx, rect.position.y + k / _nx)
		_ground[k] = y
		_shore[k] = 0.0 if y > DRY else 99.0
	# the distance spreads from square to square, once down the map and once back up
	for s in [-1, 1]:
		for q in n:
			var k: int = q if s < 0 else n - 1 - q
			var i := k % _nx
			var j := k / _nx + int(s)
			var d := _shore[k]
			if i + s >= 0 and i + s < _nx:
				d = minf(d, _shore[k + s] + 1.0)
			if j >= 0 and j < _nz:
				var m: int = k + s * _nx
				d = minf(d, _shore[m] + 1.0)
				if i > 0:
					d = minf(d, _shore[m - 1] + 1.41)
				if i < _nx - 1:
					d = minf(d, _shore[m + 1] + 1.41)
			_shore[k] = d
	for j in range(2, _nz - 2):
		for i in range(2, _nx - 2):
			var k := j * _nx + i
			var y := _ground[k]
			var at := rect.position + Vector2(i, j)
			if y > 0.8:
				var low := minf(minf(_ground[k - 2], _ground[k + 2]), minf(_ground[k - 2 * _nx], _ground[k + 2 * _nx]))
				if low < y - 1.4:
					_cliffs.append(Vector3(at.x, y, at.y))
			elif y < -0.65 and _shore[k] > 1.2 and _shore[k] < 5.5:
				_shallows.append(at)

func _cell(x: float, z: float) -> int:
	var i := roundi(x - rect.position.x)
	var j := roundi(z - rect.position.y)
	return j * _nx + i if i >= 0 and j >= 0 and i < _nx and j < _nz else -1

# the ground, to the nearest metre; off the map it is all sea
func _land(x: float, z: float) -> float:
	var k := _cell(x, z)
	return _ground[k] if k >= 0 else -9.0

func _off_shore(p: Vector2) -> float:
	var q := p - rect.position
	var i := int(floorf(q.x))
	var j := int(floorf(q.y))
	if i < 0 or j < 0 or i >= _nx - 1 or j >= _nz - 1:
		return 9.0
	var k := j * _nx + i
	var f := q - Vector2(i, j)
	return lerpf(lerpf(_shore[k], _shore[k + 1], f.x), lerpf(_shore[k + _nx], _shore[k + _nx + 1], f.x), f.y)

func _hidden(x: float, z: float) -> bool:
	return covered.is_valid() and covered.call(x, z)

func _gentle(x: float, z: float, most: float) -> bool:
	var y := _land(x, z)
	return absf(_land(x + 1, z) - y) < most and absf(_land(x - 1, z) - y) < most and absf(_land(x, z + 1) - y) < most and absf(_land(x, z - 1) - y) < most

func _clear(x: float, z: float, r: float) -> bool:
	for a in avoid:
		if (a.x - x) * (a.x - x) + (a.z - z) * (a.z - z) < r * r:
			return false
	return true

func _apart(p: Vector3, list: Array, r: float) -> bool:
	for q in list:
		if (q.x - p.x) * (q.x - p.x) + (q.z - p.z) * (q.z - p.z) < r * r:
			return false
	return true

# metres to the nearest person or pet, who is then in _who
func _near(p: Vector3) -> float:
	var best := INF
	for w in walkers:
		var d := (w.x - p.x) * (w.x - p.x) + (w.z - p.z) * (w.z - p.z)
		if d < best:
			best = d
			_who = w
	return sqrt(best) / float(mix.near)

# which part of the map is in the picture
func _see() -> void:
	focus = rect.get_center()
	view = rect.grow(12.0)
	if cam == null or not is_instance_valid(cam) or not cam.is_inside_tree():
		return
	var size := cam.get_viewport().get_visible_rect().size
	var lo := Vector2(INF, INF)
	var hi := -lo
	for c in [Vector2.ZERO, Vector2(size.x, 0), Vector2(0, size.y), size, size * 0.5]:
		var o := cam.project_ray_origin(c)
		var d := cam.project_ray_normal(c)
		var p := o + d * (o.y / maxf(-d.y, 0.1))
		focus = Vector2(p.x, p.z)
		lo = lo.min(focus)
		hi = hi.max(focus)
	view = Rect2(lo, hi - lo).grow(3.0)

func _seen(p: Vector3) -> bool:
	return view.has_point(Vector2(p.x, p.z))

# which way sunlight travels, for shadows on the water
func _sun_way() -> Vector3:
	if sun != null and is_instance_valid(sun) and sun.is_inside_tree():
		return -sun.global_basis.z
	return Vector3(0.38, -0.74, -0.55)


# ---------- gulls ----------

func _add_gulls(n: int) -> void:
	if perches.size() < n * 2:
		_find_perches(n * 3)
	_gull_h = Herd.new(self, mesh_of("life_gull"), shader_of("gull", HEAD + GULL + PAINTED), n, 0, true)
	_shade_h = Herd.new(self, _flat(), shader_of("shade", SHADE), n, 1)
	for i in n:
		var g := Gull.new()
		g.size = _any(0.92, 1.06)
		g.pace = _any(4.8, 5.8)
		g.nerve = _any(0.04, 0.4)
		g.beat = _any(0, TAU)
		_gulls.append(g)
		var p := _free_perch(Vector2(focus.x, focus.y), 30.0) if i % 2 == 0 else -1
		if _gulls_leave():
			g.state = GONE
			g.wait = _any(1, 9)
		elif p >= 0:
			g.state = STAND
			g.pos = perches[p]
			g.perch = p
			_taken[p] = g
			g.fold = 1.0
			g.t = 9.0
			g.yaw = _wind + _any(-0.6, 0.6)
			g.yaw_to = g.yaw
			g.wait = _any(8, 40)
		else:
			_new_ring(g)
			var a := _any(0, TAU)
			g.pos = g.ring + Vector3(cos(a), 0, sin(a)) * g.ring_r
			g.yaw = atan2(-sin(a) * g.ring_way, cos(a) * g.ring_way)
			g.wait = _any(3, 20)
			g.rhythm = _any(0, 4)

# rocks that stand up from what is around them, and the edges of cliffs
func _find_perches(n: int) -> void:
	for k in 600:
		if perches.size() >= n:
			return
		var p := Vector3.ZERO
		if k % 3 > 0 and not _cliffs.is_empty():
			p = _cliffs[rng.randi() % _cliffs.size()]
		else:
			p = Vector3(_any(rect.position.x + 2, rect.end.x - 2), 0, _any(rect.position.y + 2, rect.end.y - 2))
			p.y = _land(p.x, p.z)
			if p.y < 0.6 or p.y < (_land(p.x - 2, p.z) + _land(p.x + 2, p.z) + _land(p.x, p.z - 2) + _land(p.x, p.z + 2)) * 0.25 + 0.35:
				continue
		if _clear(p.x, p.z, 1.5) and _apart(p, perches, 2.5):
			p.y = height.call(p.x, p.z)
			perches.append(p)

func _free_perch(from: Vector2, reach: float) -> int:
	for k in 24:
		var i := rng.randi() % maxi(perches.size(), 1)
		if perches.is_empty():
			return -1
		var p := perches[i]
		if not _taken.has(i) and Vector2(p.x, p.z).distance_to(from) < reach and _near(p) > 6.0 and not _hidden(p.x, p.z):
			return i
	return -1

func _gulls_leave() -> bool:
	return night > 0.3 or dusk > 0.9 or not calm

func _gulls_go(dt: float) -> void:
	var leave := _gulls_leave()
	for i in _gulls.size():
		var g := _gulls[i]
		if g.state == GONE:
			g.wait -= dt
			if not leave and g.wait <= 0.0:
				_come_back(g)
			continue
		g.t += dt
		match g.state:
			SOAR:
				_soar(g, dt, leave)
			COME:
				_come(g, dt)
			STAND, FLOAT:
				# one that sits out of sight is looked after ten times a second
				g.idle += dt
				if g.idle < 0.1 and not _seen(g.pos):
					continue
				_stand(g, g.idle, leave)
				g.idle = 0.0
			GO:
				_leave(g, dt)
		if g.state == GONE:
			_gull_h.hide(i)
			_shade_h.hide(i)
		else:
			_draw_gull(i, g)

func _draw_gull(i: int, g: Gull) -> void:
	var f := smoothstep(0.0, 1.0, g.fold)
	var b := Basis.from_euler(Vector3(-g.pitch, g.yaw, -g.bank)).scaled(Vector3.ONE * g.size)
	# it tips and leans about the middle of its body, not about its feet
	var p := g.pos + Vector3(0, 0.3, 0) * g.size - b * Vector3(0, 0.3, 0)
	_gull_h.put(i, b, p, Color(lerpf(sin(g.beat) * g.power, g.look.x, f), lerpf(cos(g.beat) * g.power, g.look.y, f), g.fold, g.step))
	# on land the sun gives it a real shadow; on the water it is drawn here
	var s := _sun_way()
	var up := g.pos.y + 0.3 - sea
	var q := g.pos + s * (up / maxf(-s.y, 0.25))
	var a := (1.0 - night) * clampf(1.1 - up * 0.045, 0.0, 1.0)
	if _land(q.x, q.z) < sea - 0.15 and g.state != FLOAT and a > 0.01:
		_shade_h.put(i, Basis(Vector3.UP, g.yaw).scaled(Vector3.ONE * g.size * 1.9), Vector3(q.x, sea + 0.04, q.z), Color(g.bank, a, up, sin(g.beat) * g.power))
	else:
		_shade_h.hide(i)

# turns towards a heading, leaning into the turn; climbing costs speed and sinking gives it back
func _steer(g: Gull, dt: float, heading: float, climb: float, sharp := 0.95) -> void:
	# keep clear of towers and chimneys
	for p in perches:
		if g.pos.y < p.y + 1.2 and p.y > _land(p.x, p.z) + 2.4:
			var d := Vector2(p.x - g.pos.x, p.z - g.pos.z)
			if d.length() < 4.5:
				climb = maxf(climb, 1.4)
				var off := wrapf(atan2(d.x, d.y) - g.yaw, -PI, PI)
				if absf(off) < 1.2:
					heading = g.yaw - signf(off) * 1.2
	g.turn = _to(g.turn, clampf(wrapf(heading - g.yaw, -PI, PI) * 1.7, -sharp, sharp), 2.6, dt)
	g.yaw = wrapf(g.yaw + g.turn * dt, -PI, PI)
	g.rise = _to(g.rise, climb, 1.4, dt)
	var v := g.pace - g.rise * 0.8
	g.vel = Vector3(sin(g.yaw) * v, g.rise, cos(g.yaw) * v)
	g.pos += g.vel * dt
	g.bank = _to(g.bank, clampf(g.turn * 0.72, -0.7, 0.7), 5.0, dt)
	g.pitch = _to(g.pitch, atan2(g.rise, v) * 0.8, 4.0, dt)

# a few beats, then a long glide
func _rhythm(g: Gull, dt: float) -> void:
	g.rhythm -= dt
	if g.rhythm <= 0.0:
		if g.power_to > 0.2:
			g.power_to = 0.04
			g.rhythm = _any(2.0, 6.0)
		else:
			g.power_to = _any(0.5, 0.78)
			g.rhythm = _any(1.0, 2.6)
			g.rate = _any(2.4, 2.9)
	if g.rise > 0.7 and g.power_to < 0.2:
		g.rhythm = 0.0
	g.power = _to(g.power, g.power_to, 5.0, dt)
	g.beat = fmod(g.beat + dt * TAU * g.rate, TAU)

# a new loop to fly: round the edge of a cliff not far from the middle of the picture, clear of towers
func _new_ring(g: Gull) -> void:
	var score := -INF
	for k in 10:
		var c := Vector3(_any(view.position.x, view.end.x), 0, _any(view.position.y, view.end.y))
		if not _cliffs.is_empty():
			c = _cliffs[rng.randi() % _cliffs.size()] + Vector3(_any(-3, 3), 0, _any(-3, 3))
		var r := _any(6.0, 10.5)
		var s := -absf(Vector2(c.x, c.z).distance_to(focus) - 8.0) - _any(0, 9)
		if _hidden(c.x, c.z):
			s -= 30.0
		var top := sea + 2.6
		for m in 12:
			var a := TAU * m / 12.0
			top = maxf(top, _land(c.x + cos(a) * r, c.z + sin(a) * r))
		for p in perches:
			if p.y > top and absf(Vector2(p.x - c.x, p.z - c.z).length() - r) < 3.0:
				s -= (p.y - top) * 4.0
		if s > score:
			score = s
			g.ring = Vector3(c.x, top + _any(1.8, 4.2), c.z)
			g.ring_r = r
	# round it goes whichever way it is already heading
	var way := Vector2(sin(g.yaw), cos(g.yaw)).cross(Vector2(g.ring.x - g.pos.x, g.ring.z - g.pos.z))
	g.ring_way = 1.0 if way > 0.0 else -1.0

func _soar(g: Gull, dt: float, leave: bool) -> void:
	g.fold = _to(g.fold, -1.0, 3.0, dt)
	g.step = 0.0
	var at := Vector2(g.pos.x, g.pos.z)
	if leave:
		# home to the cliffs for the night, out of the picture
		var out := at - focus
		_steer(g, dt, atan2(out.x, out.y), 0.8 if g.pos.y < 11.0 else 0.0, 1.6)
		g.power_to = 0.75
		g.rhythm = 1.0
		_rhythm(g, dt)
		if not view.grow(7.0).has_point(at):
			g.state = GONE
			g.wait = _any(1.5, 12)
		return
	var c := Vector2(g.ring.x, g.ring.z)
	var aim := c + Vector2.from_angle((at - c).angle() + g.ring_way * 0.6) * g.ring_r
	_steer(g, dt, atan2(aim.x - at.x, aim.y - at.y), clampf((g.ring.y - g.pos.y) * 0.45, -1.0, 1.5) + sin(time_s * 0.7 + g.nerve * 40.0) * 0.22)
	_rhythm(g, dt)
	g.wait -= dt
	if g.wait <= 0.0:
		g.wait = 0.4
		if rng.randf() < 0.05:
			_new_ring(g)
			g.wait = _any(6, 14)
		else:
			_go_down(g)

func _come_back(g: Gull) -> void:
	var a := _any(0, TAU)
	_new_ring(g)
	var far := Vector2(view.size.x * 0.5 + 6.0, view.size.y * 0.5 + 6.0)
	g.pos = Vector3(focus.x + cos(a) * far.x, g.ring.y + 2.0, focus.y + sin(a) * far.y)
	g.yaw = atan2(-cos(a), -sin(a))
	g.state = SOAR
	g.t = 0.0
	g.fold = -1.0
	g.rise = 0.0
	g.turn = 0.0
	g.wait = _any(5, 16)

# picks somewhere to land that lies ahead, is free, and has nobody near it
func _go_down(g: Gull) -> void:
	var ahead := Vector2(sin(g.yaw), cos(g.yaw))
	var at := Vector2(g.pos.x, g.pos.z)
	var best := -1
	var score := -INF
	for k in 12:
		if perches.is_empty():
			break
		var i := rng.randi() % perches.size()
		var p := perches[i]
		var d := Vector2(p.x, p.z) - at
		var l := d.length()
		if _taken.has(i) or l < 7.0 or l > 24.0 or ahead.dot(d) < l * 0.35 or g.pos.y < p.y + 0.6 or _near(p) < 6.5 or _hidden(p.x, p.z):
			continue
		var s := (4.0 if _seen(p) else 0.0) - l * 0.12 + _any(0, 3)
		if s > score:
			score = s
			best = i
	var spot := Vector3.ZERO
	if best >= 0:
		spot = perches[best]
	else:
		if rng.randf() > 0.06:
			return
		var q := at + ahead.rotated(_any(-0.5, 0.5)) * _any(10, 15)
		if _land(q.x, q.y) > -0.9 or _off_shore(q) < 1.5 or not _clear(q.x, q.y, 3.0) or _hidden(q.x, q.y):
			return
		spot = Vector3(q.x, sea - 0.17, q.y)
	g.from = g.pos
	g.from_v = g.vel
	g.to = spot
	var d2 := Vector2(spot.x, spot.z) - at
	var f := d2.normalized().rotated(_any(-0.35, 0.35))
	g.to_v = Vector3(f.x * 0.9, 0.5, f.y * 0.9)
	g.dur = d2.length() * 1.08 / 3.5
	for k in 7:
		var p := _on_curve(g, 0.12 + k * 0.12)
		if p.y < _land(p.x, p.z) + 0.35 and p.distance_to(spot) > 1.5:
			return
	g.state = COME
	g.t = 0.0
	g.perch = best
	if best >= 0:
		_taken[best] = g

func _on_curve(g: Gull, u: float) -> Vector3:
	var a := u * u
	var c := a * u
	return g.from * (2 * c - 3 * a + 1) + g.from_v * g.dur * (c - 2 * a + u) + g.to * (3 * a - 2 * c) + g.to_v * g.dur * (c - a)

func _curve_v(g: Gull, u: float) -> Vector3:
	var a := u * u
	return (g.from - g.to) * (6 * a - 6 * u) / g.dur + g.from_v * (3 * a - 4 * u + 1) + g.to_v * (3 * a - 2 * u)

func _follow(g: Gull, dt: float, u: float, keen: float) -> void:
	g.pos = _on_curve(g, u)
	g.vel = _curve_v(g, u)
	var was := g.yaw
	if Vector2(g.vel.x, g.vel.z).length() > 0.4:
		g.yaw = lerp_angle(g.yaw, atan2(g.vel.x, g.vel.z), 1.0 - exp(-keen * dt))
	g.turn = _to(g.turn, wrapf(g.yaw - was, -PI, PI) / maxf(dt, 0.001), 5.0, dt)
	g.bank = _to(g.bank, clampf(g.turn * 0.6, -0.7, 0.7), 5.0, dt)

func _come(g: Gull, dt: float) -> void:
	# somebody has walked up to the spot: carry on round instead
	if g.t < g.dur * 0.75 and _near(g.to) < 4.0:
		_taken.erase(g.perch)
		g.perch = -1
		_new_ring(g)
		g.state = SOAR
		g.wait = _any(3, 8)
		g.rise = g.vel.y
		return
	var u := clampf(g.t / g.dur, 0.0, 1.0)
	_follow(g, dt, u, 9.0)
	# the last of it is a flare: body up, feet down, wings beating back
	var flare := smoothstep(0.62, 0.92, u)
	g.pitch = _to(g.pitch, atan2(g.vel.y, Vector2(g.vel.x, g.vel.z).length()) * 0.6 * (1.0 - flare) + flare * 0.72, 7.0, dt)
	g.fold = _to(g.fold, 0.0 if u > 0.5 else -1.0, 5.0, dt)
	g.power_to = 0.85 if u > 0.68 else 0.05
	g.rate = 4.0 if u > 0.68 else 2.6
	g.power = _to(g.power, g.power_to, 8.0, dt)
	g.beat = fmod(g.beat + dt * TAU * g.rate, TAU)
	if u >= 1.0:
		g.t = 0.0
		g.act = "settle"
		g.act_t = _any(0.7, 1.5)
		g.look = Vector2.ZERO
		g.look_to = Vector2.ZERO
		g.yaw_to = g.yaw
		g.scare = 0.0
		g.wait = _any(14, 45)
		g.state = STAND if g.perch >= 0 else FLOAT
		if g.state == FLOAT:
			_ripple(Vector3(g.pos.x, sea, g.pos.z), 1.0, 0.8, 1.6)
			_splash(Vector3(g.pos.x, sea, g.pos.z), 0.25)

func _stand(g: Gull, dt: float, leave: bool) -> void:
	g.power = _to(g.power, 0.0, 9.0, dt)
	g.pitch = _to(g.pitch, 0.0, 8.0, dt)
	g.bank = _to(g.bank, 0.0, 8.0, dt)
	g.turn = 0.0
	if g.state == FLOAT:
		var way := Vector3(sin(g.yaw), 0, cos(g.yaw))
		g.pos += way * dt * 0.16
		g.pos.y = sea - 0.17 + sin(time_s * 1.7 + g.nerve * 30.0) * 0.02
		g.pitch += sin(time_s * 1.7 + g.nerve * 30.0 + 1.0) * 0.004
		if _off_shore(Vector2(g.pos.x, g.pos.z) + Vector2(way.x, way.z)) < 0.8:
			g.yaw_to = g.yaw + dt * 3.0
	# wings stay up for a moment after landing, then shut, with a second little shuffle to settle them
	var shut := 1.0
	if g.t < 0.14:
		shut = 0.0
	elif g.act == "settle" and g.act_t < 0.42 and g.act_t > 0.24:
		shut = 0.78
	elif g.act == "stretch":
		shut = 0.30 if g.act_t > 0.35 else 1.0
	g.fold = move_toward(g.fold, shut, dt * 3.2)
	var d := _near(g.pos)
	g.wait -= dt
	if leave:
		g.wait = minf(g.wait, g.nerve * 3.0)
	if d < 3.4:
		g.scare += dt
		if g.scare > g.nerve:
			_startle(g)
			return
	else:
		g.scare = maxf(0.0, g.scare - dt)
		if g.wait <= 0.0 and g.act != "preen":
			_take_off(g, Vector3.INF)
			return
	g.act_t -= dt
	if d < 7.0:
		# it has seen somebody: neck up, one eye on them
		if g.act != "watch":
			g.act = "watch"
			g.act_t = 0.1
		if g.act_t <= 0.0:
			g.act_t = _any(0.5, 1.4)
			g.look_to = Vector2(clampf(wrapf(atan2(_who.x - g.pos.x, _who.z - g.pos.z) - g.yaw, -PI, PI) + _any(-0.25, 0.25), -1.6, 1.6), -0.28)
	elif g.act_t <= 0.0:
		_next_act(g)
	# the head moves in quick turns and holds still in between; the body turns with little steps
	var look := g.look_to
	if g.act == "preen":
		look += Vector2(sin(g.act_t * 5.0) * 0.12, absf(sin(g.act_t * 17.0)) * 0.12)
	elif g.act == "peck":
		look.y = 1.15 * maxf(0.0, sin(g.act_t * 5.2))
	g.look = g.look.lerp(look, 1.0 - exp(-13.0 * dt))
	var left := wrapf(g.yaw_to - g.yaw, -PI, PI)
	if absf(left) > 0.02:
		g.yaw = wrapf(g.yaw + clampf(left * 5.0, -2.4, 2.4) * dt, -PI, PI)
		g.step = sin(time_s * 15.0) * clampf(absf(left) * 5.0, 0.0, 1.0)
	else:
		g.step = _to(g.step, 0.0, 10.0, dt)

func _next_act(g: Gull) -> void:
	var r := rng.randf()
	if r < 0.55:
		g.act = "look"
		g.act_t = _any(0.4, 2.4)
		g.look_to = Vector2(_any(-1.25, 1.25), _any(-0.2, 0.3))
	elif r < 0.70:
		g.act = "preen"
		g.act_t = _any(1.8, 4.2)
		g.look_to = Vector2(2.15 * (1.0 if rng.randf() < 0.5 else -1.0), 0.62)
	elif r < 0.84:
		# round to face the wind again, more or less
		g.act = "turn"
		g.act_t = _any(1.0, 2.0)
		g.yaw_to = _wind + _any(-1.0, 1.0)
		g.look_to = Vector2(_any(-0.3, 0.3), 0.0)
	elif r < 0.92:
		g.act = "stretch"
		g.act_t = 0.9
		g.look_to = Vector2(0, -0.3)
	else:
		g.act = "peck"
		g.act_t = _any(1.2, 2.4)
		g.look_to = Vector2.ZERO

# one goes up, and those near it follow
func _startle(g: Gull) -> void:
	var at := g.pos
	_take_off(g, _who)
	for o in _gulls:
		if o != g and (o.state == STAND or o.state == FLOAT) and o.pos.distance_to(at) < 5.0:
			o.wait = minf(o.wait, _any(0.1, 0.7))
			if o.act == "preen":
				o.act_t = 0.0
				o.act = "look"

func _take_off(g: Gull, from: Vector3) -> void:
	var best := Vector3.FORWARD
	var score := -INF
	for k in 12:
		var a := TAU * k / 12.0 + _any(-0.2, 0.2)
		var d := Vector3(sin(a), 0, cos(a))
		var s := _any(0, 0.5) + 0.5 * d.dot(Vector3(sin(g.yaw), 0, cos(g.yaw)))
		if from != Vector3.INF:
			s += 1.7 * d.dot((Vector3(g.pos.x - from.x, 0, g.pos.z - from.z)).normalized())
		for r in [2.5, 5.0, 8.0]:
			s -= maxf(0.0, _land(g.pos.x + d.x * r, g.pos.z + d.z * r) + 0.8 - g.pos.y - r * 0.3) * 2.0
		for p in perches:
			if p.y > g.pos.y + 0.6 and Vector2(p.x - g.pos.x - d.x * 3.5, p.z - g.pos.z - d.z * 3.5).length() < 2.6:
				s -= 1.5
		if s > score:
			score = s
			best = d
	if g.state == FLOAT:
		_ripple(Vector3(g.pos.x, sea, g.pos.z), 1.2, 1.0, 1.4)
		_splash(Vector3(g.pos.x, sea, g.pos.z), 0.3)
	_taken.erase(g.perch)
	g.perch = -1
	g.state = GO
	g.t = -0.13
	g.from = g.pos
	g.from_v = best * 1.4 + Vector3(0, 2.3, 0)
	g.to = g.pos + best * 8.4 + Vector3(0, 2.7, 0)
	g.to_v = best * g.pace + Vector3(0, 0.8, 0)
	g.dur = _any(1.75, 2.05)
	g.beat = PI * 0.5
	g.look_to = Vector2.ZERO
	g.act = ""

func _leave(g: Gull, dt: float) -> void:
	g.look = g.look.lerp(Vector2.ZERO, 1.0 - exp(-14.0 * dt))
	if g.t < 0.0:
		# down on its legs before the jump
		g.pos = g.from - Vector3(0, 0.055 * sin((g.t + 0.13) / 0.13 * PI), 0)
		g.fold = move_toward(g.fold, 0.7, dt * 3.0)
		return
	var u := clampf(g.t / g.dur, 0.0, 1.0)
	_follow(g, dt, u, 10.0)
	g.fold = move_toward(g.fold, 0.0 if u < 0.42 else -1.0, dt * (7.0 if u < 0.2 else 2.4))
	g.step = _to(g.step, 0.0, 10.0, dt)
	g.pitch = _to(g.pitch, 0.42 * (1.0 - u) + 0.12, 8.0, dt)
	g.power = _to(g.power, 1.0, 14.0, dt)
	g.power_to = 0.8
	g.rate = lerpf(4.0, 2.9, u)
	g.beat = fmod(g.beat + dt * TAU * g.rate, TAU)
	if u >= 1.0:
		g.state = SOAR
		g.t = 0.0
		g.rise = g.vel.y
		g.rhythm = _any(0.6, 1.6)
		g.wait = _any(9, 24)
		_new_ring(g)


# ---------- butterflies ----------

func _add_flies(n: int) -> void:
	if flowers.size() < 6:
		_find_flowers(26)
	if n == 0 or flowers.is_empty():
		return
	_fly_h = Herd.new(self, mesh_of("life_butterfly"), shader_of("butterfly", HEAD + BUTTERFLY), n, 0, true)
	for i in n:
		var f := Fly.new()
		f.num = rng.randf()
		f.tint = [0, 1, 2, 0, 1][i % 5]
		f.size = _any(0.9, 1.15)
		f.beat = _any(0, TAU)
		_flies.append(f)
		_new_place(f, true)
		f.pos = flowers[f.place]
		f.yaw = _any(-PI, PI)
		if i % 3 == 0:
			f.state = 2
			f.rest = 1.0
			f.t = _any(1, 6)
		else:
			f.pos += Vector3(_any(-1, 1), _any(0.5, 1.3), _any(-1, 1))
			_hop(f)

# green or sandy ground above the tide where a flower could stand
func _find_flowers(n: int) -> void:
	for k in 500:
		if flowers.size() >= n:
			return
		var p := Vector3(_any(rect.position.x + 2, rect.end.x - 2), 0, _any(rect.position.y + 2, rect.end.y - 2))
		if flowers.size() < n * 0.7 and _hidden(p.x, p.z):
			continue
		if _land(p.x, p.z) > 0.9 and _gentle(p.x, p.z, 0.3) and _clear(p.x, p.z, 1.6) and _apart(p, flowers, 1.8) and not _built(p):
			p.y = height.call(p.x, p.z) + 0.03
			flowers.append(p)

# under a roof or against a wall: something tall that a bird could sit on stands here
func _built(p: Vector3) -> bool:
	for q in perches:
		if q.y > p.y + 1.6 and Vector2(q.x - p.x, q.z - p.z).length() < 3.0:
			return true
	return false

func _new_place(f: Fly, anywhere := false) -> void:
	var best := -1
	var score := -INF
	for k in 6:
		var i := rng.randi() % flowers.size()
		var p := flowers[i]
		var s := _any(0, 4) - (0.0 if anywhere else p.distance_to(f.pos) * 0.5)
		if _near(p) < 2.5:
			s -= 20.0
		if _seen(p):
			s += 2.0
		if s > score:
			score = s
			best = i
	f.place = best

# the next point of its wandering flight, somewhere over the flower it has in mind
func _hop(f: Fly) -> void:
	var p := flowers[f.place]
	f.goal = p + Vector3(_any(-1.6, 1.6), _any(0.35, 1.5), _any(-1.6, 1.6))
	f.t = _any(0.7, 1.8)

func _flies_go(dt: float) -> void:
	if _flies.is_empty():
		return
	_fly_show = move_toward(_fly_show, 0.0 if night > 0.2 or dusk > 0.85 or not calm or World.grey > 0.9 else 1.0, dt * 0.8)
	_fly_h.node.visible = _fly_show > 0.0
	if _fly_show <= 0.0:
		return
	_meet_t -= dt
	if _meet_t <= 0.0:
		_meet_t = 0.6
		_meet()
	var sleepy := dusk > 0.45
	for i in _flies.size():
		var f := _flies[i]
		if not _seen(f.pos):
			# out of sight: after a while it turns up at a flower just outside the picture
			f.t += dt
			if f.t > 7.0:
				f.t = 0.0
				var p := flowers[rng.randi() % flowers.size()]
				if _seen(p) and not view.grow(-3.0).has_point(Vector2(p.x, p.z)):
					f.pos = p + Vector3(0, 0.8, 0)
			continue
		if f.state == 2:
			_sit(f, dt, sleepy)
		else:
			_dance(f, dt, sleepy)
		# beating, the wings go from just below level to nearly shut; at rest they open and close slowly
		var beating := 0.42 + 0.88 * sin(f.beat)
		var resting := 1.28 - 1.08 * pow(0.5 + 0.5 * sin(time_s * 1.5 + f.num * 40.0), 1.6) * (0.0 if sleepy else 1.0)
		var b := Basis.from_euler(Vector3(-0.25 * (1.0 - f.rest), f.yaw, 0)).scaled(Vector3.ONE * f.size * _fly_show)
		_fly_h.put(i, b, f.pos + Vector3(0, cos(f.beat) * 0.035 * (1.0 - f.rest), 0), Color(lerpf(beating, resting, f.rest), 0.22 * cos(f.beat) * (1.0 - f.rest) + 0.05, 0, f.tint))

func _dance(f: Fly, dt: float, sleepy: bool) -> void:
	f.t -= dt
	f.rest = _to(f.rest, 0.0, 14.0, dt)
	f.beat = fmod(f.beat + dt * TAU * (6.4 + 1.6 * sin(time_s * 1.3 + f.num * 20.0)), TAU)
	f.jig_t -= dt
	if f.jig_t <= 0.0:
		f.jig_t = _any(0.09, 0.26)
		f.jig = Vector3(_any(-1, 1), _any(-0.7, 1.0), _any(-1, 1)) * _any(0.7, 2.0)
	var speed := 1.25
	var wild := 1.0
	var goal := f.goal
	if f.mate_t > 0.0:
		f.mate_t -= dt
		var mid := (f.pos + f.mate.pos) * 0.5
		var a := time_s * 8.0 + f.mate_way
		goal = mid + Vector3(cos(a) * 0.30, 0.16, sin(a) * 0.30)
		speed = 2.2
		wild = 0.35
	elif f.state == 1:
		goal = flowers[f.place]
		wild = clampf(f.pos.distance_to(goal) * 1.1, 0.0, 1.0)
	elif f.t <= 0.0 or f.pos.distance_to(goal) < 0.35:
		f.hops -= 1
		if f.hops <= 0 or sleepy:
			if _near(flowers[f.place]) > 2.4:
				f.state = 1
			else:
				_new_place(f)
				f.hops = 2
		_hop(f)
	var to := goal - f.pos
	var l := to.length()
	f.vel = f.vel.lerp(to / maxf(l, 0.001) * minf(speed, l * 2.2 + 0.12) + f.jig * wild, 1.0 - exp(-7.0 * dt))
	# somebody close by: up and away
	if _near(f.pos) < 1.3 and f.pos.y < _who.y + 2.2:
		var off := Vector3(f.pos.x - _who.x, 0, f.pos.z - _who.z).normalized()
		f.vel += (off * 5.0 + Vector3(0, 3.0, 0)) * dt
		if f.state == 1:
			f.state = 0
			f.hops = 3
			_new_place(f)
			_hop(f)
	f.pos += f.vel * dt
	var floor_y := maxf(_land(f.pos.x, f.pos.z), sea) + 0.12
	if f.state != 1 and f.pos.y < floor_y:
		f.pos.y = _to(f.pos.y, floor_y, 8.0, dt)
	if Vector2(f.vel.x, f.vel.z).length() > 0.25:
		f.yaw = lerp_angle(f.yaw, atan2(f.vel.x, f.vel.z), 1.0 - exp(-6.0 * dt))
	if f.state == 1 and l < 0.05:
		f.state = 2
		f.t = _any(2.0, 7.0)

func _sit(f: Fly, dt: float, sleepy: bool) -> void:
	f.t -= dt
	f.rest = _to(f.rest, 1.0, 7.0, dt)
	f.pos = f.pos.lerp(flowers[f.place], 1.0 - exp(-10.0 * dt))
	var d := _near(f.pos)
	if d < 1.7 or (f.t <= 0.0 and not sleepy):
		f.state = 0
		f.hops = rng.randi_range(3, 7)
		f.beat = PI * 0.5
		f.vel = Vector3(_any(-0.5, 0.5), 1.5, _any(-0.5, 0.5))
		if d < 1.7:
			var off := Vector3(f.pos.x - _who.x, 0, f.pos.z - _who.z).normalized()
			f.vel += off * 1.6
		_new_place(f)
		_hop(f)

func _meet() -> void:
	for i in _flies.size():
		var a := _flies[i]
		if a.state != 0 or a.mate_t > -3.0 and a.mate != null:
			a.mate_t -= 0.6 if a.mate_t <= 0.0 else 0.0
			continue
		for j in range(i + 1, _flies.size()):
			var b := _flies[j]
			if b.state == 0 and b.mate_t <= 0.0 and a.pos.distance_to(b.pos) < 1.0:
				a.mate = b
				b.mate = a
				a.mate_t = _any(1.6, 2.8)
				b.mate_t = a.mate_t
				a.mate_way = 0.0
				b.mate_way = PI
				break


# ---------- dragonflies ----------

func _add_darts(n: int) -> void:
	if n == 0 or (flowers.is_empty() and _shallows.is_empty()):
		return
	_dart_h = Herd.new(self, mesh_of("life_dragonfly"), shader_of("dragonfly", HEAD + DRAGONFLY), n, 0, true)
	for i in n:
		var d := Dart.new()
		d.num = rng.randf()
		d.tint = i % 2
		d.pos = _dart_goal(Vector3(focus.x, 1, focus.y), 14.0)
		d.from = d.pos
		d.to = d.pos
		d.t = _any(0, 1.5)
		d.yaw = _any(-PI, PI)
		d.yaw_to = d.yaw
		_darts.append(d)

# over water near the bank, or above a flower
func _dart_goal(from: Vector3, reach: float) -> Vector3:
	for k in 8:
		var p := from + Vector3(_any(-reach, reach), 0, _any(-reach, reach))
		if rng.randf() < 0.4 and not flowers.is_empty():
			p = flowers[rng.randi() % flowers.size()]
			if p.distance_to(from) > reach * 1.4:
				continue
		var y := maxf(_land(p.x, p.z), sea)
		if y < 1.6 and _near(p) > 1.8 and _off_shore(Vector2(p.x, p.z)) < 5.0:
			return Vector3(p.x, y + _any(0.55, 1.25), p.z)
	return from

func _darts_go(dt: float) -> void:
	if _darts.is_empty():
		return
	var on := night < 0.2 and calm
	_dart_h.node.visible = on or _fly_show > 0.0
	for i in _darts.size():
		var d := _darts[i]
		if not _seen(d.pos):
			d.t += dt
			if d.t > 6.0:
				d.t = 0.0
				d.flying = false
				d.pos = _dart_goal(Vector3(focus.x, 1, focus.y), view.size.x * 0.5)
				if view.grow(-3.0).has_point(Vector2(d.pos.x, d.pos.z)):
					d.pos.x = focus.x + signf(d.pos.x - focus.x) * (view.size.x * 0.5 - 1.5)
				d.to = d.pos
				d.from = d.pos
			continue
		d.t += dt
		var lean := 0.0
		var p := d.to
		if d.flying:
			# a dash: away in a blink, then a soft stop
			var u := clampf(d.t / d.dur, 0.0, 1.0)
			var e := 1.0 - pow(1.0 - u, 2.6) * (1.0 + 1.2 * u)
			p = d.from.lerp(d.to, e) + Vector3(0, sin(u * PI) * 0.12, 0)
			lean = 0.45 * (1.0 - u)
			if u >= 1.0:
				d.flying = false
				d.t = 0.0
				d.dur = _any(0.5, 2.4)
		elif d.t > d.dur or _near(d.pos) < 1.6:
			d.from = d.pos
			d.to = _dart_goal(d.pos, 3.6)
			var way := d.to - d.from
			if way.length() > 0.5:
				d.flying = true
				d.t = 0.0
				d.dur = clampf(way.length() / 5.5, 0.22, 0.8)
				d.yaw_to = atan2(way.x, way.z)
		else:
			# hovering, never quite still, and now and then a quick turn on the spot
			p += Vector3(sin(time_s * 2.3 + d.num * 30.0) * 0.05, sin(time_s * 3.1 + d.num * 50.0) * 0.04, cos(time_s * 1.9 + d.num * 70.0) * 0.05)
			if rng.randf() < dt * 0.5:
				d.yaw_to = d.yaw + _any(-1.4, 1.4)
		d.pos = d.pos.lerp(p, 1.0 - exp(-22.0 * dt))
		d.yaw = lerp_angle(d.yaw, d.yaw_to, 1.0 - exp(-14.0 * dt))
		_dart_h.put(i, Basis.from_euler(Vector3(lean, d.yaw, 0)).scaled(Vector3.ONE * _fly_show), d.pos - Vector3(0, 0.04, 0), Color(sin(time_s * 95.0 + d.num * 50.0) * 0.34, sin(time_s * 2.0 + d.num * 20.0) - lean, 0, d.tint))


# ---------- shoals ----------
# The first fish wanders along the shallows in darts and pauses. The rest follow the line it swam, each a
# little behind and to one side, so a turn runs back through the shoal like a wave.

func _add_shoals(n: int) -> void:
	if n == 0 or _shallows.is_empty():
		return
	var spots: Array = []
	for k in 300:
		if spots.size() >= n:
			break
		var q := _shallows[rng.randi() % _shallows.size()]
		# the first of them near where the picture starts, and most of them where no cloud lies
		if spots.size() < 2 and k < 60 and q.distance_to(focus) > 16.0:
			continue
		if spots.size() < n * 0.7 and _hidden(q.x, q.y):
			continue
		if _apart(Vector3(q.x, 0, q.y), spots, 7.0):
			spots.append(Vector3(q.x, 0, q.y))
	var total := 0
	for p in spots:
		var s := Shoal.new()
		s.pos = Vector2(p.x, p.z)
		s.goal = s.pos
		s.way = _any(-PI, PI)
		s.first = total
		s.count = rng.randi_range(FISH_IN.x, FISH_IN.y)
		if kind == "drowned":
			s.count = int(s.count * 0.6)
		s.trail = PackedVector2Array()
		for k in 30:
			s.trail.append(s.pos - Vector2.from_angle(s.way) * k * TRAIL)
		total += s.count
		_shoals.append(s)
	_fish_h = Herd.new(self, mesh_of("life_fish"), shader_of("fish", UNDER + FISH), total, 1)
	if kind == "drowned":
		_fish_h.mat.set_shader_parameter("dark", Color(0.50, 0.68, 0.72))
		_fish_h.mat.set_shader_parameter("bright", Color(0.93, 1.0, 1.0))
	for s in _shoals:
		for k in s.count:
			# thickest in the middle, thin at the edges
			_f_lag.append(clampf(0.85 + (rng.randf() + rng.randf() - 1.0) * 1.0, 0.0, 2.0))
			_f_side.append((rng.randf() + rng.randf() - 1.0) * 0.72)
			_f_deep.append(_any(0.10, 0.42))
			_f_num.append(rng.randf())
			_f_size.append(_any(1.05, 1.5))
			_f_yaw.append(PI * 0.5 - s.way)
			_f_beat.append(_any(0, TAU))
			_f_flash.append(0.0)
			_f_off.append(Vector2.ZERO)
			_f_vel.append(Vector2.ZERO)
			_f_was.append(s.pos)

# somewhere else in the shallows that can be reached without crossing land
func _next_water(from: Vector2, scared: bool) -> Vector2:
	var best := from
	var score := -INF
	for k in 14:
		var q := _shallows[rng.randi() % _shallows.size()]
		var l := q.distance_to(from)
		if l < 2.0 or l > 11.0:
			continue
		var ok := true
		for m in range(1, int(l) + 1):
			if _off_shore(from.lerp(q, m / l)) < 0.5:
				ok = false
				break
		if not ok:
			continue
		var s := _any(0, 5) - absf(l - 5.0) * 0.4
		var d := _near(Vector3(q.x, 0, q.y))
		s += minf(d, 8.0) * (1.2 if scared else 0.3)
		if _hidden(q.x, q.y):
			s -= 6.0
		if s > score:
			score = s
			best = q
	return best

func _shoals_go(dt: float) -> void:
	if _shoals.is_empty():
		return
	_fish_show = move_toward(_fish_show, 0.0 if night > 0.25 or not calm else 1.0, dt * 0.6)
	_fish_h.node.visible = _fish_show > 0.0
	if _fish_show <= 0.0:
		return
	_fish_h.mat.set_shader_parameter("night", dusk * 0.6)
	for s in _shoals:
		if view.has_point(s.pos):
			_shoal_go(s, dt)
			s.shown = true
		elif s.shown:
			s.shown = false
			for i in range(s.first, s.first + s.count):
				_fish_h.hide(i)

func _shoal_go(s: Shoal, dt: float) -> void:
	s.t -= dt
	s.fear = maxf(0.0, s.fear - dt)
	if s.t <= 0.0:
		if s.speed_to > 0.5:
			s.speed_to = _any(0.10, 0.28)
			s.t = _any(0.5, 1.9)
		else:
			s.speed_to = _any(0.9, 1.6)
			s.t = _any(0.5, 1.3)
			if s.pos.distance_to(s.goal) < 1.2 or rng.randf() < 0.3:
				s.goal = _next_water(s.pos, false)
	if s.pos.distance_to(s.goal) < 0.7:
		s.goal = _next_water(s.pos, s.fear > 0.0)
	# somebody at the water's edge, or in it: all of them burst apart and are gone
	var danger := _near(Vector3(s.pos.x, 0, s.pos.y))
	if danger < 2.7 and s.fear < 0.5:
		var who := Vector2(_who.x, _who.z)
		s.fear = 2.2
		s.goal = _next_water(s.pos, true)
		s.speed_to = 2.8
		s.speed = 2.0
		s.t = 1.3
		for i in range(s.first, s.first + s.count):
			var off := (_f_was[i] - who).normalized()
			_f_vel[i] = off.rotated(_any(-1.0, 1.0)) * _any(1.4, 3.4)
	s.speed = _to(s.speed, s.speed_to, 4.0, dt)
	var ahead := Vector2.from_angle(s.way)
	var want := (s.goal - s.pos).angle()
	var room := _off_shore(s.pos + ahead * 0.9)
	if room < 1.0:
		# land ahead: bend towards deeper water
		var g := Vector2(_off_shore(s.pos + Vector2(0.8, 0)) - _off_shore(s.pos - Vector2(0.8, 0)), _off_shore(s.pos + Vector2(0, 0.8)) - _off_shore(s.pos - Vector2(0, 0.8)))
		if g.length() > 0.01:
			want = ahead.lerp(g.normalized(), clampf(1.3 - room, 0.0, 1.0)).angle()
	s.way = wrapf(s.way + clampf(wrapf(want - s.way, -PI, PI) * 3.0, -2.6, 2.6) * dt * (0.5 + s.speed), -PI, PI)
	var go := Vector2.from_angle(s.way) * s.speed * dt
	s.pos += go
	s.past += go.length()
	while s.past >= TRAIL:
		s.past -= TRAIL
		s.trail.insert(0, s.pos - Vector2.from_angle(s.way) * s.past)
		s.trail.resize(30)
	var y := sea - 0.02
	for i in range(s.first, s.first + s.count):
		var num := _f_num[i]
		var lag := maxf(0.0, (_f_lag[i] + sin(time_s * 0.6 + num * 50.0) * 0.16 - s.past) / TRAIL)
		var k := mini(int(lag), 28)
		var a := s.trail[k]
		var c := s.trail[k + 1]
		var base := a.lerp(c, lag - k)
		var dir := (a - c).normalized()
		var side := _f_side[i] + sin(time_s * 0.9 + num * 90.0) * 0.08
		# knocked away by a fright, each swims back to its place in its own time
		var off := _f_off[i]
		var v := _f_vel[i]
		v += (-off * (2.2 if s.fear < 1.0 else 0.2) - v * 2.4) * dt
		off += v * dt
		_f_vel[i] = v
		_f_off[i] = off
		var p := base + Vector2(-dir.y, dir.x) * side + off
		var was := _f_was[i]
		var step := p - was
		_f_was[i] = p
		var speed := step.length() / dt
		if step.length() > 3.0:
			speed = 0.0
		var yaw := _f_yaw[i]
		var err := 0.0
		if speed > 0.06:
			err = wrapf(atan2(step.x, step.y) - yaw, -PI, PI)
			yaw += err * (1.0 - exp(-9.0 * dt))
			_f_yaw[i] = yaw
		# the side of a turning fish catches the light
		_f_flash[i] = maxf(_f_flash[i] - dt * 3.2, smoothstep(0.30, 0.75, absf(err) * (0.8 + num * 0.7)))
		_f_beat[i] = fmod(_f_beat[i] + dt * (5.0 + minf(speed, 3.0) * 13.0), TAU)
		var deep := _f_deep[i]
		_fish_h.put(i, Basis.from_euler(Vector3(0, yaw, clampf(err, -0.8, 0.8))).scaled(Vector3.ONE * _f_size[i]), Vector3(p.x, y - deep, p.y),
			Color(_f_beat[i], 0.35 + minf(speed, 2.4) * 0.35, _f_flash[i], _fish_show * (1.0 - deep * 0.9)))


# ---------- shore crabs ----------

func _add_crabs(n: int) -> void:
	if n == 0:
		return
	var spots: Array[Vector3] = []
	var lone := 0
	for k in 1500:
		if spots.size() >= n:
			break
		# in twos and threes: every other one digs near the last
		var p := Vector3(_any(rect.position.x + 2, rect.end.x - 2), 0, _any(rect.position.y + 2, rect.end.y - 2))
		if lone > 0 and not spots.is_empty():
			p = spots[-1] + Vector3(_any(-2.6, 2.6), 0, _any(-2.6, 2.6))
		var y := _land(p.x, p.z)
		if spots.size() < n * 0.7 and _hidden(p.x, p.z):
			continue
		if y < 0.52 or y > 1.7 or not _gentle(p.x, p.z, 0.5) or not _clear(p.x, p.z, 1.8) or not _apart(p, spots, 1.3) or not _by_water(p):
			lone -= 1 if rng.randf() < 0.1 else 0
			continue
		p.y = height.call(p.x, p.z)
		spots.append(p)
		lone = rng.randi_range(1, 2) if lone <= 0 else lone - 1
	if spots.is_empty():
		return
	_hole_h = Herd.new(self, _flat(), shader_of("hole", HOLE), spots.size(), 0)
	_crab_h = Herd.new(self, mesh_of("life_crab"), shader_of("crab", HEAD + CRAB + PAINTED), spots.size(), 0, true)
	for i in spots.size():
		var c := Crab.new()
		c.home = spots[i]
		c.pos = c.home
		c.size = _any(0.66, 0.86)
		c.yaw = _any(-0.8, 0.8)
		c.up = _slope(c.home)
		c.t = _any(0, 2)
		if i % 3 == 0:
			c.state = 3
			c.sink = 1.0
			c.sink_to = 1.0
		else:
			var g := _crab_goal(c)
			c.pos = g
		c.goal = c.pos
		_crabs.append(c)
		var up := c.up
		var x := up.cross(Vector3.FORWARD).normalized()
		_hole_h.put(i, Basis(x, up, x.cross(up)) * Basis(Vector3.UP, _any(0, TAU)) * Basis.from_scale(Vector3(0.36, 1, 0.26) * c.size), c.home + up * 0.012, Color(rng.randf(), 0, 0, 0))

func _by_water(p: Vector3) -> bool:
	for k in 8:
		var a := TAU * k / 8.0
		if _land(p.x + cos(a) * 3.5, p.z + sin(a) * 3.5) < 0.1:
			return true
	return false

func _slope(p: Vector3) -> Vector3:
	var x: float = float(height.call(p.x + 0.15, p.z)) - float(height.call(p.x - 0.15, p.z))
	var z: float = float(height.call(p.x, p.z + 0.15)) - float(height.call(p.x, p.z - 0.15))
	return Vector3(-x, 0.3, -z).normalized()

func _crab_goal(c: Crab) -> Vector3:
	for k in 8:
		var a := _any(0, TAU)
		var r := _any(0.5, 1.7)
		var p := c.home + Vector3(cos(a) * r, 0, sin(a) * r)
		if _land(p.x, p.z) > sea + 0.05 and _gentle(p.x, p.z, 0.6) and _clear(p.x, p.z, 1.2):
			p.y = height.call(p.x, p.z)
			return p
	return c.home

func _crabs_go(dt: float) -> void:
	if _crabs.is_empty():
		return
	var hide_all := night > 0.3 or not calm
	for i in _crabs.size():
		var c := _crabs[i]
		c.idle += dt
		if c.idle < 0.15 and (not _seen(c.home) or (c.state == 3 and c.sink > 0.99)):
			continue
		_crab_go(c, minf(c.idle, 0.15), hide_all)
		c.idle = 0.0
		if c.sink > 0.97:
			_crab_h.hide(i)
			continue
		# upright on the slope, then turned; going down the hole it tips in sideways
		var side := c.up.cross(Vector3(sin(c.yaw), 0, cos(c.yaw))).normalized()
		var b := Basis(side, c.up, side.cross(c.up))
		b = b * Basis(Vector3.BACK, -signf(c.speed + 0.001) * c.sink * 0.7 * (1.0 if c.state != 4 else 0.25))
		_crab_h.put(i, b.scaled_local(Vector3.ONE * c.size), c.pos - c.up * c.sink * 0.24 * c.size, Color(c.phase, clampf(c.speed * 1.1, -1.3, 1.3), c.claws, c.eyes))

func _crab_go(c: Crab, dt: float, hide_all: bool) -> void:
	c.t -= dt
	var d := _near(c.pos)
	var run := d < 2.5 or hide_all
	var speed_to := 0.0
	match c.state:
		0, 1:
			if run:
				c.state = 2
				c.goal = c.home
				c.claws_to = 0.7
			elif c.state == 0:
				if d < 4.2:
					# claws up: it has noticed
					c.claws_to = 0.9
				elif c.t <= 0.0:
					if rng.randf() < 0.3:
						c.claws_to = 1.9 if c.claws_to < 1.5 else 0.1
						c.t = _any(1.2, 2.6)
					else:
						c.claws_to = _any(0.0, 0.3)
						c.goal = _crab_goal(c)
						c.state = 1
			else:
				speed_to = 0.62
				if _flat_dist(c.pos, c.goal) < 0.08:
					c.state = 0
					c.t = _any(0.5, 3.2)
		2:
			speed_to = 1.9
			if _flat_dist(c.pos, c.home) < 0.10:
				c.state = 3
				c.sink_to = 1.0
				c.t = _any(1.5, 4.0)
				_puff(c.home, 5)
		3:
			c.eyes_to = 0.6
			if run:
				c.t = maxf(c.t, _any(1.0, 3.0))
			elif c.t <= 0.0:
				c.state = 4
				c.sink_to = 0.50
				c.eyes_to = 1.0
				c.claws_to = 0.0
				c.yaw = _any(-0.9, 0.9)
				c.t = _any(1.0, 2.6)
		4:
			if run or d < 3.4:
				c.state = 3
				c.sink_to = 1.0
				c.t = _any(2.0, 5.0)
			elif c.t <= 0.0:
				c.sink_to = 0.0
				if c.sink < 0.04:
					c.state = 0
					c.t = _any(0.4, 1.5)
	c.sink = move_toward(c.sink, c.sink_to, dt * (4.5 if c.sink_to > c.sink else 1.6))
	c.claws = _to(c.claws, c.claws_to, 7.0, dt)
	c.eyes = _to(c.eyes, c.eyes_to, 9.0, dt)
	var way := c.goal - c.pos
	way.y = 0.0
	var l := way.length()
	if speed_to > 0.0 and l > 0.01 and c.sink < 0.1:
		way /= l
		# it always goes sideways: turn whichever shoulder is nearer to the way it is going
		var left := Vector3(cos(c.yaw), 0, -sin(c.yaw))
		var s := 1.0 if left.dot(way) >= 0.0 else -1.0
		if absf(c.speed) > 0.2:
			s = signf(c.speed)
		var want := atan2(-way.z * s, way.x * s)
		var err := wrapf(want - c.yaw, -PI, PI)
		c.yaw = wrapf(c.yaw + clampf(err * 8.0, -7.0, 7.0) * dt, -PI, PI)
		# short scurries rather than an even walk, and slowing down to stop
		var scurry := 1.0 if c.state == 2 else clampf(1.4 * sin(time_s * 5.0 + c.home.x * 9.0) + 0.75, 0.0, 1.0)
		speed_to = s * minf(speed_to, l * 6.0 + 0.1) * scurry * clampf(1.2 - absf(err), 0.0, 1.0)
	else:
		speed_to = 0.0
	c.speed = _to(c.speed, speed_to, 14.0, dt)
	var go := Vector3(cos(c.yaw), 0, -sin(c.yaw)) * c.speed * dt
	c.pos += go
	if go.length() > 0.0005:
		c.pos.y = height.call(c.pos.x, c.pos.z)
		c.up = c.up.lerp(_slope(c.pos), 1.0 - exp(-10.0 * dt)).normalized()
	c.phase = fmod(c.phase + (absf(c.speed) * 26.0 / c.size * 0.7 + (3.2 if c.claws > 1.05 else 0.0)) * dt, TAU * 10.0)

func _flat_dist(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


# ---------- fireflies and jellyfish ----------
# Both are placed once; their drifting, breathing and pulsing happen in the shader.

func _add_sparks(n: int) -> void:
	if n == 0 or flowers.is_empty():
		return
	var spots: Array[Vector3] = []
	for k in n * 12:
		if spots.size() >= n:
			break
		var p := flowers[rng.randi() % flowers.size()] + Vector3(_any(-2.0, 2.0), 0, _any(-2.0, 2.0))
		var y := _land(p.x, p.z)
		if y > sea + 0.3 and _clear(p.x, p.z, 4.2) and _apart(p, spots, 0.7):
			p.y = height.call(p.x, p.z)
			spots.append(p)
	if spots.is_empty():
		return
	_spark_h = Herd.new(self, _quad(), shader_of("spark", SPARK), spots.size(), 2)
	for i in spots.size():
		_spark_h.put(i, Basis.IDENTITY, spots[i], Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))

func _add_jellies(n: int) -> void:
	var spots: Array[Vector3] = []
	var more := 0
	for k in 900:
		if spots.size() >= n:
			break
		var p := Vector3(_any(rect.position.x + 2, rect.end.x - 2), 0, _any(rect.position.y + 2, rect.end.y - 2))
		if more > 0:
			p = spots[-1] + Vector3(_any(-2.4, 2.4), 0, _any(-2.4, 2.4))
		elif spots.size() < n / 2 and k < 400 and Vector2(p.x, p.z).distance_to(focus) > 20.0:
			continue
		if spots.size() < n * 0.7 and _hidden(p.x, p.z):
			continue
		var off := _off_shore(Vector2(p.x, p.z))
		if _land(p.x, p.z) > -0.95 or off < 1.7 or off > 6.5 or not _clear(p.x, p.z, 3.4) or not _apart(p, spots, 1.1):
			more -= 1 if rng.randf() < 0.1 else 0
			continue
		spots.append(p)
		more = rng.randi_range(1, 3) if more <= 0 else more - 1
	if spots.is_empty():
		return
	_jelly_h = Herd.new(self, mesh_of("life_jellyfish"), shader_of("jelly", UNDER + JELLY), spots.size(), 1)
	for i in spots.size():
		_jelly_h.put(i, Basis(Vector3.UP, _any(0, TAU)).scaled(Vector3.ONE * _any(0.75, 1.25)), spots[i], Color(_any(0.75, 1.0), _any(-1, 1), rng.randf(), _any(0.8, 1.2)))

func _lights_go(dt: float) -> void:
	# in a battle both stay, but faint
	_glow = move_toward(_glow, smoothstep(0.25, 0.9, night + dusk) * (1.0 if calm else 0.32), dt * 0.5)
	if _spark_h:
		_spark_h.node.visible = _glow > 0.01
		if _glow > 0.01:
			_spark_h.mat.set_shader_parameter("amount", _glow)
			_spark_h.mat.set_shader_parameter("time_s", time_s)
	if _jelly_h:
		var day: float = mix.jelly_day * (1.0 - night) * (1.0 if calm else 0.0)
		var show := maxf(_glow, day)
		_jelly_h.node.visible = show > 0.01
		if show > 0.01:
			_jelly_h.node.position.y = sea - 0.30
			_jelly_h.mat.set_shader_parameter("amount", show)
			_jelly_h.mat.set_shader_parameter("glow", clampf(night + dusk * 0.6, 0.0, 1.0))
			_jelly_h.mat.set_shader_parameter("time_s", time_s)


# ---------- the fish that jumps ----------

func _add_far() -> void:
	_leap_h = Herd.new(self, mesh_of("life_leaper"), shader_of("leaper", HEAD + LEAPER), 1, 0, true)
	_leap_wait = _any(5, 14)
	_pod_h = Herd.new(self, mesh_of("life_dolphin"), shader_of("roller", HEAD + ROLLER), 3, 0, true)
	_pod_h.mat.set_shader_parameter("wave", DOLPHIN_WAVE)
	_whale_h = Herd.new(self, mesh_of("life_whale"), shader_of("roller", HEAD + ROLLER), 1, 0, true)
	_whale_h.mat.set_shader_parameter("wave", WHALE_WAVE)
	_whale_h.mat.set_shader_parameter("once", 1.0)
	_pod_h.node.visible = false
	_whale_h.node.visible = false
	_far_wait = _any(15, 45)

func _open_water(p: Vector2, deep: float, room: float) -> bool:
	return _land(p.x, p.y) < deep and _off_shore(p) > room

func _leap_go(dt: float) -> void:
	if _leap_t < -0.5:
		_leap_wait -= dt
		if _leap_wait > 0.0 or night > 0.1 or not calm:
			return
		_leap_wait = 1.5
		var inner := view.grow(-5.0)
		for k in 20:
			var p := Vector2(_any(inner.position.x, inner.end.x), _any(inner.position.y, inner.end.y))
			var a := _any(-0.55, 0.55) + (PI if rng.randf() < 0.5 else 0.0)
			var d := Vector2.from_angle(a)
			if _open_water(p, -1.0, 1.2) and _open_water(p + d * 2.2, -1.0, 1.0) and _near(Vector3(p.x, 0, p.y)) > 4.0 and not _hidden(p.x, p.y):
				_leap = {"at": p, "dir": d, "out": _any(1.9, 2.6), "up": _any(3.9, 4.7), "more": 1 if rng.randf() < 0.3 else 0, "size": _any(0.95, 1.25), "roll": _any(-0.6, 0.6)}
				_leap_t = -0.16
				break
		return
	var was := _leap_t
	_leap_t += dt
	var up: float = _leap.up
	var air := up * 2.0 / 9.8
	var d2: Vector2 = _leap.dir
	var at: Vector2 = _leap.at + d2 * float(_leap.out) * _leap_t
	var h := up * _leap_t - 4.9 * _leap_t * _leap_t
	if was < 0.0 and _leap_t >= 0.0:
		var p := Vector3(_leap.at.x, sea, _leap.at.y)
		_splash(p, 0.55)
		_ripple(p, 1.5, 0.9, 2.0)
	if was < air and _leap_t >= air:
		var p := Vector3(at.x, sea, at.y)
		_splash(p, 1.0)
		_ripple(p, 2.1, 1.0, 2.6)
		if _seen(p):
			Audio.at(p).sfx("splash", 0.10)
	if _leap_t > air + 0.18:
		_leap_h.hide(0)
		if int(_leap.more) > 0:
			_leap.more = 0
			_leap.at = at + d2 * 0.8
			_leap.up = up * 0.86
			if _open_water(_leap.at + d2 * 1.8, -1.0, 0.8):
				_leap_t = -0.45
				return
		_leap_t = -1.0
		_leap_wait = _any(mix.leap.x, mix.leap.y)
		return
	if _leap_t < -0.16:
		return
	var tip := atan2(up - 9.8 * _leap_t, float(_leap.out))
	var b := Basis.from_euler(Vector3(-tip, atan2(d2.x, d2.y), float(_leap.roll) * smoothstep(0.0, air, _leap_t))).scaled(Vector3.ONE * float(_leap.size))
	_leap_h.put(0, b, Vector3(at.x, sea + h, at.y) - b * Vector3(0, 0.108, 0), Color(_leap_t * 24.0, 1.0, 0, 0))


# ---------- far out: dolphins, or a whale ----------

func _far_go(dt: float) -> void:
	if _far.is_empty():
		_far_wait -= dt
		if _far_wait <= 0.0:
			_far_wait = 6.0
			if night < 0.05 and dusk < 0.5 and calm:
				_far_start("whale" if rng.randf() < 0.35 else "pod")
		return
	_far.t += dt
	if _far.what == "pod":
		_pod_go(dt)
	else:
		_whale_go(dt)

# looks for a long clear stretch of open sea in the picture, as far up it as there is room
func _far_start(what: String) -> void:
	var half := 9.0 if what == "pod" else 5.0
	var room := 3.2 if what == "pod" else 4.5
	for k in 60:
		var p := Vector2(_any(view.position.x + 3, view.end.x - 3), view.position.y + view.size.y * (0.04 + 0.92 * pow(rng.randf(), 1.5)))
		var a := _any(-0.4, 0.4) + (PI if rng.randf() < 0.5 else 0.0)
		var d := Vector2.from_angle(a)
		var ok := true
		for m in 9:
			var q := p + d * lerpf(-half, half, m / 8.0)
			if not _open_water(q, -1.5, room) or _hidden(q.x, q.y):
				ok = false
				break
		if not ok:
			continue
		_far = {"what": what, "at": p, "dir": d, "t": 0.0, "half": half, "yaw": atan2(d.x, d.y)}
		if what == "pod":
			var n := 2 if rng.randf() < 0.45 else 3
			var list: Array = []
			for i in n:
				# the third is a young one, close beside the first
				var small := i == 2
				list.append({"back": [0.0, 2.1, 1.0][i] + _any(-0.3, 0.3), "side": [0.0, 1.5, -1.25][i] + _any(-0.2, 0.2), "size": 0.68 if small else _any(0.95, 1.08),
					"top": _any(0.38, 0.55), "leap": rng.randi_range(1, 2) if rng.randf() < 0.45 else -1, "was": 0.0, "beat": _any(0, TAU), "crest": 0.45})
			_far.pod = list
			_pod_h.node.visible = true
		else:
			_whale_h.node.visible = true
			_far.puff = 0.0
		return

func _pod_go(dt: float) -> void:
	var d: Vector2 = _far.dir
	var side := Vector2(-d.y, d.x)
	var half: float = _far.half
	var live := false
	for i in 3:
		if i >= _far.pod.size():
			_pod_h.hide(i)
			continue
		var o: Dictionary = _far.pod[i]
		var along: float = -half - 3.0 + float(_far.t) * 4.3 - float(o.back)
		if along > half + 3.5:
			_pod_h.hide(i)
			continue
		live = true
		# deep down at both ends of the visit, rolling through the surface in between
		var near_end := smoothstep(half - 1.0, half + 2.5, absf(along))
		var wave := roundi(along / DOLPHIN_WAVE + 0.5)
		var crest: float = 1.35 if wave == int(o.leap) - 1 else float(o.top)
		o.crest = _to(float(o.crest), crest, 7.0, dt)
		var top := lerpf(float(o.crest), -1.5, near_end)
		var low := lerpf(-1.15, -2.2, near_end)
		o.beat = fmod(float(o.beat) + dt * 7.0, TAU)
		var p: Vector2 = _far.at + d * along + side * float(o.side)
		var size: float = o.size
		_pod_h.put(i, Basis(Vector3.UP, float(_far.yaw)).scaled(Vector3.ONE * size), Vector3(p.x, sea, p.y), Color(along / size, top / size, low / size, float(o.beat)))
		# spray where the nose breaks out, and more where it goes back in
		if top > 0.0:
			var edge := acos(clampf(2.0 * (-low / (top - low)) - 1.0, -1.0, 1.0)) / TAU * DOLPHIN_WAVE * size
			var nose := fposmod(along + 1.0 * size, DOLPHIN_WAVE * size)
			var was: float = o.was
			var at := Vector3(p.x + d.x * size, sea, p.y + d.y * size)
			if was < DOLPHIN_WAVE * size - edge and nose >= DOLPHIN_WAVE * size - edge:
				_splash(at, 0.5)
				_ripple(at, 1.8, 0.8, 1.8)
			if was < edge and nose >= edge and nose < edge + 1.0:
				_splash(at, 1.3 if top > 0.9 else 0.7)
				_ripple(at, 2.6 if top > 0.9 else 2.0, 1.0, 2.4)
			o.was = nose
	if not live:
		_far_end(_pod_h)

func _whale_go(dt: float) -> void:
	var d: Vector2 = _far.dir
	var along: float = -8.0 + float(_far.t) * 1.35
	var p: Vector2 = _far.at + d * along
	# the back rolls by; as the tail comes up the last of the body lifts the flukes clear, then slides under
	var top := lerpf(-0.72, 0.95, smoothstep(1.2, 4.4, along))
	top = lerpf(top, -2.6, smoothstep(6.6, 9.5, along))
	top = lerpf(-3.0, top, smoothstep(-8.0, -5.5, along))
	_whale_h.put(0, Basis(Vector3.UP, float(_far.yaw)), Vector3(p.x, sea, p.y), Color(along, top, -5.0, sin(float(_far.t) * 1.1) * 0.5 + 1.5))
	var blow := Vector3(p.x + d.x * 2.95, sea + 0.65, p.y + d.y * 2.95)
	if along > -3.4 and along < -2.3:
		# the spout: a tall soft breath of mist
		_far.puff -= dt
		while _far.puff <= 0.0:
			_far.puff += 0.035
			var o := _drop(blow, Vector3(_any(-0.35, 0.35) - d.x * 0.3, _any(3.6, 5.4), _any(-0.35, 0.35) - d.y * 0.3), 1.0, _any(1.1, 1.8), _any(0.22, 0.40))
			if o:
				o.grow = 0.75
	if int(float(_far.t) * 2.2) != int((float(_far.t) - dt) * 2.2) and absf(along) < 6.0:
		var c: Vector2 = _far.at + Vector2(-d.y, d.x) * _any(-1.1, 1.1) + d * _any(-1.5, 1.5)
		_ripple(Vector3(c.x, sea, c.y), _any(2.4, 3.6), 0.7, 2.8)
	if along > 3.6 and along < 7.0 and rng.randf() < dt * 22.0:
		# water running off the flukes
		var q: Vector2 = _far.at + Vector2(-d.y, d.x) * _any(-1.4, 1.4)
		_drop(Vector3(q.x, sea + _any(0.6, 1.2), q.y), Vector3(0, _any(-0.4, 0.4), 0), 0.0, 0.9, _any(0.05, 0.09))
	if along > 10.0:
		_far_end(_whale_h)

func _far_end(h: Herd) -> void:
	h.node.visible = false
	_far = {}
	_far_wait = _any(mix.far.x, mix.far.y)


# ---------- drops, spray, sand and rings ----------

func _add_ripples() -> void:
	_ripple_h = Herd.new(self, _flat(), shader_of("ripple", UNDER + RIPPLE), 28, 2)
	_drop_h = Herd.new(self, _quad(), shader_of("drop", DROP), 110, 3)
	for i in 28:
		var r := Ripple.new()
		r.age = 9.0
		_ripples.append(r)
	for i in 110:
		var d := Drop.new()
		d.age = 9.0
		_drops.append(d)

func _drop(p: Vector3, v: Vector3, what: float, life: float, size: float) -> Drop:
	for d in _drops:
		if d.age >= d.life:
			d.pos = p
			d.vel = v
			d.kind = what
			d.life = life
			d.size = size
			d.grow = 0.0
			d.age = 0.0
			_drops_on = true
			return d
	return null

# a crown of drops, with a breath of spray in the middle of it
func _splash(p: Vector3, k: float) -> void:
	var n := int(9 + 13 * k)
	for i in n:
		var a := TAU * i / n + _any(-0.3, 0.3)
		var out := _any(0.5, 1.15) * sqrt(k)
		_drop(p + Vector3(cos(a), 0, sin(a)) * 0.12, Vector3(cos(a) * out, _any(1.4, 3.3) * sqrt(k), sin(a) * out), 0.0, 1.4, _any(0.022, 0.055))
	for i in int(2 + 3 * k):
		var a := _any(0, TAU)
		var o := _drop(p + Vector3(cos(a) * 0.10, 0.05, sin(a) * 0.10), Vector3(cos(a) * 0.4, _any(0.8, 1.6), sin(a) * 0.4), 1.0, _any(0.25, 0.45), _any(0.07, 0.12) * sqrt(k))
		if o:
			o.grow = 0.22

func _puff(p: Vector3, n: int) -> void:
	for i in n:
		var a := _any(0, TAU)
		var o := _drop(p + Vector3(cos(a) * 0.08, 0.03, sin(a) * 0.08), Vector3(cos(a) * _any(0.3, 0.8), _any(0.3, 0.8), sin(a) * _any(0.3, 0.8)), 2.0, _any(0.4, 0.7), _any(0.10, 0.17))
		if o:
			o.grow = 0.25

func _drops_go(dt: float) -> void:
	if not _drops_on:
		return
	_drops_on = false
	for i in _drops.size():
		var d := _drops[i]
		if d.age >= d.life:
			continue
		d.age += dt
		if d.kind < 0.5:
			d.vel.y -= 9.8 * dt
		else:
			d.vel *= exp(-2.6 * dt)
		d.pos += d.vel * dt
		if d.kind < 0.5 and d.pos.y < sea - 0.02 and d.vel.y < 0.0:
			d.age = d.life
		if d.age >= d.life:
			_drop_h.hide(i)
			continue
		_drops_on = true
		var u := d.age / d.life
		var s := d.size + d.grow * (1.0 - (1.0 - u) * (1.0 - u))
		_drop_h.put(i, Basis.from_scale(Vector3.ONE * s), d.pos, Color(d.kind, 1.0 if d.kind < 0.5 else (1.0 - u) * smoothstep(0.0, 0.12, u), 0, 0))

func _ripple(p: Vector3, size: float, strength: float, life: float) -> void:
	for r in _ripples:
		if r.age >= r.life:
			r.pos = p
			r.size = size
			r.strength = strength
			r.life = life
			r.age = 0.0
			r.num = rng.randf()
			_ripples_on = true
			return

func _ripples_go(dt: float) -> void:
	if not _ripples_on:
		return
	_ripples_on = false
	for i in _ripples.size():
		var r := _ripples[i]
		if r.age >= r.life:
			continue
		r.age += dt
		if r.age >= r.life:
			_ripple_h.hide(i)
			continue
		_ripples_on = true
		_ripple_h.put(i, Basis.from_scale(Vector3.ONE * r.size), Vector3(r.pos.x, sea + 0.05, r.pos.z), Color(r.age / r.life, r.strength, r.num, 0))


# ---------- meshes ----------

static var _meshes := {}
static var _shaders := {}

# the mesh of a Blender model as one plain surface, without the simpler versions made for far away
static func mesh_of(name: String) -> ArrayMesh:
	if _meshes.has(name):
		return _meshes[name]
	var out := ArrayMesh.new()
	var root: Node = (load("res://models/%s.scn" % name) as PackedScene).instantiate()
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var a := (mi as MeshInstance3D).mesh.surface_get_arrays(0)
		var flags := 0
		for i in 3:
			if a[Mesh.ARRAY_CUSTOM0 + i] != null:
				flags |= Mesh.ARRAY_CUSTOM_RGBA_FLOAT << (Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT + i * Mesh.ARRAY_FORMAT_CUSTOM_BITS)
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, flags)
		break
	root.free()
	_meshes[name] = out
	return out

# The very top of what stands at each spot, for birds to land on. Spots are [x, z, reach]. It looks at the
# models themselves, so it stays right when a model changes. Spots with nothing on them are left out.
static func tops(root: Node3D, spots: Array) -> Array[Vector3]:
	var best: Array[Vector3] = []
	var cells := {}
	for i in spots.size():
		best.append(Vector3(0, -INF, 0))
		var r: float = spots[i][2]
		for x in range(int(floorf(spots[i][0] - r)), int(floorf(spots[i][0] + r)) + 1):
			for z in range(int(floorf(spots[i][1] - r)), int(floorf(spots[i][1] + r)) + 1):
				cells.get_or_add(Vector2i(x, z), []).append(i)
	var back := root.global_transform.affine_inverse()
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi
		if m.mesh == null or not m.is_visible_in_tree() or m.mesh is PrimitiveMesh:
			continue
		var xf := back * m.global_transform
		var box := xf * m.get_aabb()
		var hit := false
		for s in spots:
			if box.grow(float(s[2])).has_point(Vector3(s[0], box.get_center().y, s[1])):
				hit = true
				break
		if not hit:
			continue
		for k in m.mesh.get_surface_count():
			for p in xf * (m.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
				var near: Array = cells.get(Vector2i(int(floorf(p.x)), int(floorf(p.z))), [])
				for i in near:
					if p.y > best[i].y and Vector2(p.x - spots[i][0], p.z - spots[i][1]).length() < spots[i][2]:
						best[i] = p
	return best.filter(func(p): return p.y > -100.0)

static func shader_of(key: String, code: String) -> Shader:
	if not _shaders.has(key):
		var s := Shader.new()
		s.code = OldCards.put_right(code)
		_shaders[key] = s
	return _shaders[key]

# a square a metre across, lying flat
static func _flat() -> Mesh:
	var m := PlaneMesh.new()
	m.size = Vector2(1, 1)
	return m

static func _quad() -> Mesh:
	var m := QuadMesh.new()
	m.size = Vector2(1, 1)
	return m


# ---------- shaders ----------

const HEAD := """
shader_type spatial;
render_mode cull_disabled;
"""

const PAINTED := """
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.8;
	SPECULAR = 0.3;
}
"""

# The gull. INSTANCE_CUSTOM: x, y = the wing beat as a point on a circle (its size is the strength of
# the beat) or, standing, where the head looks; z = posture: -1 flying, 0 flying with the feet down,
# 1 standing with the wings folded; w = the step of the feet.
const GULL := """
mat2 rot(float a) { return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))); }

void vertex() {
	float beat = INSTANCE_CUSTOM.x;
	float beat2 = INSTANCE_CUSTOM.y;
	float fold = smoothstep(0.0, 1.0, INSTANCE_CUSTOM.z);
	float legs = smoothstep(-1.0, 0.0, INSTANCE_CUSTOM.z);
	vec3 fly = VERTEX;
	vec3 fn = NORMAL;
	vec3 stand = VERTEX + CUSTOM0.xyz;
	vec3 sn = CUSTOM1.xyz;
	if (UV.x > 0.5 && UV.x < 1.5) {
		// the wing: walk out along it, bending as it goes; the hand follows the arm a little late
		float s = UV.y;
		float side = UV2.x;
		float arm = 0.20 + beat * 0.62;
		float hand = -0.22 + beat * 0.55 * 0.55 - beat2 * 0.80 * 0.62 + beat * 0.25;
		float span = 0.695;
		float t = fly.y - mix(0.352, 0.386, smoothstep(0.0, 0.45, s)) + 0.026 * smoothstep(0.45, 1.0, s);
		vec2 q = vec2(0.0);
		float a = arm;
		for (int i = 0; i < 6; i++) {
			float m = s * (float(i) + 0.5) / 6.0;
			a = mix(arm, hand, smoothstep(0.22, 0.72, m));
			q += vec2(cos(a), sin(a)) * s * span / 6.0;
		}
		a = mix(arm, hand, smoothstep(0.22, 0.72, s));
		// the wing twists as it beats: the back edge trails
		float chord = -fly.z - 0.02;
		q += vec2(-sin(a), cos(a)) * (t + chord * beat2 * 0.55 * smoothstep(0.1, 1.0, s));
		fly.x = side * (0.085 + q.x);
		fly.y = 0.352 + q.y;
		vec2 nn = rot(a) * vec2(fn.x * side, fn.y);
		fn = vec3(nn.x * side, nn.y, fn.z);
	}
	if (UV.x > 1.5) {
		stand = VERTEX + CUSTOM0.xyz;
		fly = mix(fly, stand, legs);
		fn = normalize(mix(fn, sn, legs));
		float swing = INSTANCE_CUSTOM.w * UV2.x * UV.y;
		stand.z += swing * 0.07;
		stand.y += max(swing, 0.0) * 0.035;
	}
	if (UV.x < 0.5) {
		// standing, the head turns about the neck
		float w = UV.y * fold;
		vec3 neck = vec3(0.0, 0.42, 0.175);
		vec3 h = stand - neck;
		h.yz = rot(-beat2 * w) * h.yz;
		sn.yz = rot(-beat2 * w) * sn.yz;
		h.xz = rot(-beat * w) * h.xz;
		sn.xz = rot(-beat * w) * sn.xz;
		stand = neck + h;
		fly.y -= beat * 0.03;
	}
	VERTEX = mix(fly, stand, fold);
	NORMAL = normalize(mix(fn, sn, fold) + vec3(0.0, 0.0001, 0.0));
}
"""

# The shadow of a gull on the water: x = how far it leans, y = how dark, z = its height, w = the wing beat.
const SHADE := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float pull = 0.5;
varying flat vec4 me;

void vertex() {
	me = INSTANCE_CUSTOM;
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v.xyz *= 1.0 - pull / length(v.xyz);
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	vec2 p = (UV * 2.0 - 1.0) * vec2(1.0, 1.0);
	p.x /= cos(me.x) * (1.0 - 0.10 * abs(me.w));
	float soft = 0.05 + min(me.z, 14.0) * 0.012;
	float x = abs(p.x) / 0.84;
	// a swept wing: its middle line runs forward to the wrist, then back to the tip
	float mid = 0.10 - 0.42 * x + 1.05 * x * x - 0.62 * x * x * x;
	float chord = 0.155 * sqrt(max(1.0 - x * x, 0.0)) * (1.0 - 0.35 * x);
	float wing = 1.0 - smoothstep(-soft, soft, abs(-p.y - 0.02 + mid - 0.06) - chord);
	wing *= 1.0 - smoothstep(1.0 - soft * 2.0, 1.0 + soft, x);
	float body = 1.0 - smoothstep(1.0 - soft * 3.0, 1.0 + soft * 3.0, length(vec2(p.x / 0.13, (p.y - 0.02) / 0.40)));
	ALBEDO = vec3(0.0, 0.07, 0.12);
	ALPHA = max(wing, body) * me.y * 0.42;
}
"""

# Butterflies: x = how far the wings are lifted, y = how much later the hind wings follow, w = colouring.
const BUTTERFLY := """
void vertex() {
	if (UV.x > 0.5) {
		float side = UV.y;
		float a = INSTANCE_CUSTOM.x - (UV.x > 1.5 ? INSTANCE_CUSTOM.y : 0.0);
		vec2 q = vec2(abs(VERTEX.x) - 0.006, VERTEX.y - 0.03);
		q = vec2(cos(a) * q.x - sin(a) * q.y, sin(a) * q.x + cos(a) * q.y);
		VERTEX.x = side * (0.006 + q.x);
		VERTEX.y = 0.03 + q.y;
		vec2 n = vec2(NORMAL.x * side, NORMAL.y);
		n = vec2(cos(a) * n.x - sin(a) * n.y, sin(a) * n.x + cos(a) * n.y);
		NORMAL = normalize(vec3(n.x * side, n.y + 0.35, NORMAL.z));
		vec3 tint = INSTANCE_CUSTOM.w < 0.5 ? vec3(1.0, 0.80, 0.16) : (INSTANCE_CUSTOM.w < 1.5 ? vec3(1.0, 0.99, 0.95) : vec3(0.50, 0.78, 1.0));
		COLOR.rgb *= tint;
	}
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.85;
	SPECULAR = 0.1;
	BACKLIGHT = COLOR.rgb * 0.45;
}
"""

const DRAGONFLY := """
void vertex() {
	vec3 tint = INSTANCE_CUSTOM.w < 0.5 ? vec3(0.05, 0.72, 0.78) : vec3(0.95, 0.62, 0.12);
	if (UV.x > 0.5) {
		float side = UV.y;
		float a = 0.12 + INSTANCE_CUSTOM.x * (UV.x > 1.5 ? -1.0 : 1.0);
		vec2 q = vec2(abs(VERTEX.x) - 0.006, VERTEX.y - 0.06);
		q = vec2(cos(a) * q.x - sin(a) * q.y, sin(a) * q.x + cos(a) * q.y);
		VERTEX.x = side * (0.006 + q.x);
		VERTEX.y = 0.06 + q.y;
		NORMAL = normalize(vec3(NORMAL.x, NORMAL.y + 0.5, NORMAL.z));
	} else {
		// the long tail end dips and lifts
		float k = smoothstep(0.03, 0.26, -VERTEX.z);
		VERTEX.y += INSTANCE_CUSTOM.y * k * 0.06;
		COLOR.rgb *= tint;
	}
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.5;
	SPECULAR = 0.4;
}
"""

# Shore crab: x = the walk, y = its strength (its sign is the way it goes), z = claws up (above 1 = waving),
# w = eyes: 1 up, 0 drawn in.
const CRAB := """
void vertex() {
	float ph = INSTANCE_CUSTOM.x;
	float go = INSTANCE_CUSTOM.y;
	float bob = abs(sin(ph)) * abs(go) * 0.010 - (1.0 - INSTANCE_CUSTOM.w) * 0.022;
	float side = UV2.x;
	if (UV.x > 0.5 && UV.x < 1.5) {
		float p = ph + UV2.y * 2.1 + (side > 0.0 ? 0.0 : 3.14159);
		VERTEX.x += cos(p) * go * 0.042 * UV.y;
		VERTEX.y += max(sin(p), 0.0) * abs(go) * 0.050 * UV.y + bob * (1.0 - UV.y);
	} else {
		VERTEX.y += bob;
	}
	if (UV.x > 1.5 && UV.x < 2.5) {
		// claws turn up about the elbow; when waving, the two take turns
		float up = min(INSTANCE_CUSTOM.z, 1.0);
		float wave = max(INSTANCE_CUSTOM.z - 1.0, 0.0);
		float a = up * 0.95 + wave * sin(ph * 1.0 + side * 1.3) * 0.45;
		vec3 q = VERTEX - vec3(side * 0.135, 0.078, 0.100);
		q.yz = vec2(cos(a) * q.y + sin(a) * q.z, -sin(a) * q.y + cos(a) * q.z);
		q.x += side * up * 0.012;
		VERTEX = q + vec3(side * 0.135, 0.078, 0.100);
		NORMAL.yz = vec2(cos(a) * NORMAL.y + sin(a) * NORMAL.z, -sin(a) * NORMAL.y + cos(a) * NORMAL.z);
	}
	if (UV.x > 2.5) {
		VERTEX.y -= (1.0 - INSTANCE_CUSTOM.w) * 0.062 * UV.y;
	}
}
"""

# A crab's front door: a dark hollow with a low rim of dug sand on one side.
const HOLE := """
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
varying flat float own;

void vertex() {
	own = INSTANCE_CUSTOM.x;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float a = atan(p.y, p.x);
	float r = length(p) * (1.0 + 0.10 * sin(a * 3.0 + own * 20.0) + 0.06 * sin(a * 5.0 - own * 33.0));
	float dark = 1.0 - smoothstep(0.34, 0.62, r);
	float rim = smoothstep(0.55, 0.72, r) * (1.0 - smoothstep(0.78, 1.0, r)) * (0.5 + 0.5 * sin(a + own * 6.0));
	ALBEDO = mix(vec3(0.92, 0.80, 0.60), vec3(0.035, 0.03, 0.03), dark);
	ALPHA = max(dark * 0.88, rim * 0.40);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
"""

# Everything that lives under the surface is drawn after the sea and pulled a little towards the camera,
# so it shows as a soft shape in the water whatever the sea itself looks like.
const UNDER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, blend_premul_alpha;
uniform float pull = 0.8;
vec4 through(mat4 mv, mat4 proj, vec3 p) {
	vec4 v = mv * vec4(p, 1.0);
	v.xyz *= 1.0 - pull / length(v.xyz);
	return proj * v;
}
"""

# Small fish: x = the beat of the tail, y = its strength, z = silver flash, w = how clearly it shows.
const FISH := """
uniform vec3 dark : source_color = vec3(0.02, 0.17, 0.23);
uniform vec3 bright : source_color = vec3(0.80, 0.95, 0.96);
uniform float night = 0.0;
varying flat vec2 show;

void vertex() {
	float k = UV.x;
	VERTEX.x += sin(INSTANCE_CUSTOM.x - UV.y * 15.0) * INSTANCE_CUSTOM.y * (0.006 + 0.034 * k * k);
	show = INSTANCE_CUSTOM.zw;
	POSITION = through(MODELVIEW_MATRIX, PROJECTION_MATRIX, VERTEX);
}

void fragment() {
	float side = 1.0 - clamp(abs((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y), 0.0, 1.0);
	vec3 c = mix(dark, bright, clamp(show.x * (0.55 + side), 0.0, 1.0));
	c *= mix(1.0, 0.35, night);
	float a = show.y * mix(0.62, 0.80, show.x);
	ALBEDO = c * a;
	ALPHA = a;
}
"""

# Jellyfish: x = how bright, y = which way its arms trail, z = a number of its own, w = how fast it pulses.
const JELLY := """
uniform float glow = 0.0;       // 0 by day, 1 at night
uniform float amount = 1.0;
uniform float time_s = 0.0;
varying flat float bright;
varying float along;
varying float kind;
varying float ang;

float squeeze(float p) {
	return pow(max(0.5 + 0.5 * sin(p + 0.55 * sin(p)), 0.0), 1.4);
}

void vertex() {
	kind = UV.x;
	along = clamp(UV.y, 0.0, 1.0);
	ang = UV2.x;
	bright = INSTANCE_CUSTOM.x;
	float own = INSTANCE_CUSTOM.z;
	float ph = time_s * 1.9 * INSTANCE_CUSTOM.w + own * 40.0;
	if (kind < 1.5) {
		float s = squeeze(ph - along * 0.5);
		VERTEX.xz *= mix(1.08, 1.0 - 0.24 * along, s);
		VERTEX.y *= mix(0.90, 1.16, s);
	} else if (kind < 2.5) {
		float s = squeeze(ph);
		VERTEX.xz *= mix(1.05, 0.9, s);
		VERTEX.y *= mix(0.92, 1.12, s);
	} else {
		float s = squeeze(ph - 0.7 - along * 2.2);
		VERTEX.xz *= mix(1.08, 0.78, s);
		VERTEX.y *= mix(0.96, 1.08, s);
		VERTEX.x += sin(ph * 0.5 - along * 3.6 + own * 6.0 + ang) * 0.055 * along;
		VERTEX.z += cos(ph * 0.43 - along * 3.1 + own * 9.0) * 0.055 * along;
		VERTEX.x += INSTANCE_CUSTOM.y * along * along * 0.22;
	}
	// it rises a little with every push and wanders about its place
	vec3 drift = vec3(sin(time_s * 0.13 + own * 50.0) * 0.55, -0.05 + 0.05 * squeeze(ph - 0.9), cos(time_s * 0.11 + own * 80.0) * 0.55);
	vec4 v = VIEW_MATRIX * vec4((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz + drift, 1.0);
	v.xyz *= 1.0 - pull / length(v.xyz);
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	float f = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	float a = 0.0;
	float hot = 0.0;
	if (kind < 0.5) {
		float ribs = 0.5 + 0.5 * cos(ang * 16.0);
		a = 0.20 + 0.50 * smoothstep(0.35, 1.0, f) + 0.16 * ribs * smoothstep(0.2, 0.9, along);
		hot = 0.35 * smoothstep(0.5, 1.0, f) + 0.25 * ribs * smoothstep(0.3, 1.0, along);
	} else if (kind < 1.5) {
		a = 0.45;
		hot = 0.6;
	} else if (kind < 2.5) {
		a = 0.40;
		hot = 0.8;
	} else if (kind < 3.5) {
		a = 0.60 * (1.0 - along);
		hot = 0.35 * (1.0 - along);
	} else {
		a = 0.55 * (1.0 - along);
		hot = 0.2;
	}
	vec3 day = mix(vec3(0.62, 0.86, 0.95), vec3(0.98, 1.0, 1.0), hot);
	vec3 dark = mix(vec3(0.10, 0.42, 0.62), vec3(0.75, 0.96, 1.0), hot);
	ALBEDO = mix(day, dark * 1.25, glow) * a * bright * amount;
	ALPHA = a * mix(0.85, 0.25, glow) * bright * amount;
}
"""

# The fish that jumps: x = the bend of its body, y = its strength.
const LEAPER := """
void vertex() {
	float k = UV.x;
	float s = sin(INSTANCE_CUSTOM.x - UV.y * 6.0) * INSTANCE_CUSTOM.y * (0.02 + 0.11 * k);
	VERTEX.x += s;
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.32;
	SPECULAR = 0.6;
	RIM = 0.3;
}
"""

# Dolphins and whales roll along the path they swim: x = how far along it the middle of the body is,
# y = the height of its crest, z = the depth between crests, w = beat of the tail.
const ROLLER := """
uniform float wave = 6.4;       // from crest to crest
uniform float once = 0.0;       // 1 = a single crest, for the whale
float path(float w, float top, float low) {
	float k = once > 0.5 ? exp(-(w / wave) * (w / wave)) : 0.5 + 0.5 * cos(w * 6.28318 / wave);
	return mix(low, top, k);
}

void vertex() {
	float s = VERTEX.z;
	float w = INSTANCE_CUSTOM.x + s;
	float top = INSTANCE_CUSTOM.y;
	float low = INSTANCE_CUSTOM.z;
	float h = path(w, top, low);
	float slope = (path(w + 0.05, top, low) - path(w - 0.05, top, low)) / 0.1;
	slope += cos(INSTANCE_CUSTOM.w) * 0.35 * UV.y;
	float a = atan(slope);
	h += sin(INSTANCE_CUSTOM.w) * 0.10 * UV.y;
	VERTEX = vec3(VERTEX.x, h + cos(a) * VERTEX.y, s - sin(a) * VERTEX.y);
	NORMAL = normalize(vec3(NORMAL.x, cos(a) * NORMAL.y + sin(a) * NORMAL.z, cos(a) * NORMAL.z - sin(a) * NORMAL.y));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.22;
	SPECULAR = 0.6;
}
"""

# Fireflies: four numbers of its own for each. They wander and breathe here, with no work for the script.
const SPARK := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float amount = 1.0;
uniform float time_s = 0.0;
varying flat float lit;

void vertex() {
	vec4 s = INSTANCE_CUSTOM;
	float t = time_s * (0.6 + 0.5 * s.y);
	vec3 o = MODEL_MATRIX[3].xyz;
	o.x += sin(t * 0.50 + s.x * 40.0) * 0.8 + sin(t * 1.37 + s.z * 20.0) * 0.28;
	o.z += cos(t * 0.43 + s.y * 40.0) * 0.8 + sin(t * 1.13 + s.w * 25.0) * 0.28;
	o.y += 0.75 + sin(t * 0.61 + s.z * 30.0) * 0.38 + sin(t * 1.7 + s.x * 15.0) * 0.12;
	// each lights up softly, holds its light for a moment and lets it go, in its own time
	float ph = fract(time_s / (3.4 + 2.8 * s.w) + s.x * 7.0);
	float breath = smoothstep(0.0, 0.20, ph) * (1.0 - smoothstep(0.30, 0.66, ph));
	lit = (0.10 + 0.90 * breath) * amount;
	vec4 v = VIEW_MATRIX * vec4(o, 1.0);
	v.xy += VERTEX.xy * (0.34 + 0.24 * breath);
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	float d = length(UV * 2.0 - 1.0);
	float core = exp(-d * d * 60.0);
	float halo = pow(max(1.0 - d, 0.0), 2.6);
	ALBEDO = (vec3(1.0, 0.93, 0.66) * core * 1.7 + vec3(1.0, 0.68, 0.26) * halo * 0.42) * lit;
}
"""

# Drops of water, spray and mist, or thrown sand: x = which (0, 1, 2), y = how clear. They face the camera.
const DROP := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
global uniform float g_night;
global uniform float g_dusk;
varying flat vec2 me;

void vertex() {
	me = INSTANCE_CUSTOM.xy;
	float s = length(MODEL_MATRIX[0].xyz);
	vec4 v = VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0);
	v.xy += VERTEX.xy * s * 2.0;
	v.xyz *= 1.0 - 0.3 / length(v.xyz);
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	vec3 c = vec3(0.90, 0.98, 1.0);
	float a = 1.0 - smoothstep(0.62, 0.95, d);
	if (me.x > 0.5) {
		a = pow(max(1.0 - d, 0.0), 1.5) * 0.75;
	}
	if (me.x > 1.5) {
		c = vec3(0.86, 0.74, 0.54);
	} else {
		c *= mix(0.86, 1.0, clamp(0.5 - p.y * 0.8, 0.0, 1.0));
	}
	c *= mix(vec3(1.0), vec3(1.0, 0.84, 0.70), g_dusk * 0.7);
	ALBEDO = c * mix(1.0, 0.35, g_night);
	ALPHA = a * me.y;
}
"""

# Rings going out over the water: x = age from 0 to 1, y = strength, z = a number of its own.
const RIPPLE := """
global uniform float g_night;
varying flat vec3 me;

void vertex() {
	me = INSTANCE_CUSTOM.xyz;
	POSITION = through(MODELVIEW_MATRIX, PROJECTION_MATRIX, VERTEX);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float ang = atan(p.y, p.x);
	float r = length(p) + sin(ang * 3.0 + me.z * 20.0) * 0.008 + sin(ang * 7.0 - me.z * 31.0) * 0.005;
	float out_r = mix(0.10, 0.90, 1.0 - pow(max(1.0 - me.x, 0.0), 1.9));
	float w = mix(0.060, 0.022, me.x) * (0.75 + 0.25 * sin(ang * 2.0 + me.z * 9.0));
	vec2 off = vec2((r - out_r) / w, (r - out_r * 0.60) / (w * 0.85));
	float a = exp(-off.x * off.x);
	a += 0.65 * exp(-off.y * off.y) * smoothstep(0.08, 0.25, me.x);
	a += 0.8 * (1.0 - smoothstep(0.0, 0.22, r)) * (1.0 - smoothstep(0.0, 0.3, me.x));
	a *= 0.55 + 0.30 * sin(ang * 2.0 + me.z * 50.0 + r * 5.0) + 0.15 * sin(ang * 5.0 - me.z * 17.0 - r * 11.0);
	a *= pow(max(1.0 - me.x, 0.0), 1.25) * me.y * 0.72;
	ALBEDO = vec3(0.88, 0.98, 0.97) * a * mix(1.0, 0.4, g_night);
	ALPHA = a;
}
"""
