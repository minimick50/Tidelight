class_name Puppet
extends Node3D
# A unit, defence or prop standing in the world: a Blender model (res://models) with its own
# animations, turned to face the way it moves. The names the game uses ("keeper_fix", "seal_float",
# "harpoon_2"...) pick the model and its pose.

const SCALE := 0.8               # sprite heights (G.SPRITE_H) to metres

const FAMILIES := ["keeper", "girl", "seal", "pup", "crab", "urchin", "bellcrab", "moth", "boss", "gull"]
const POSES := {"hide": "hide", "roll": "roll", "fix": "fix", "cheer": "cheer", "point": "point", "scope": "scope", "dig": "dig", "pick": "pick", "cast": "cast",
	"sleep": "sleep", "float": "swim"}
const DIRECT := {"shed_1": "station", "prop_tidepool": "tidepool", "boat_sail": "boat"}
# models kept at the size they were built (defences and buildings sit on fixed pads and plots)
const NATIVE := {"harpoon": 1.1, "bell": 1.1, "lamp": 1.1, "watch": 1.1, "mortar": 1.1, "net": 1.1, "prism": 1.1, "wave": 1.1, "sing": 1.1, "sling": 1.1, "kelp": 1.1, "kettle": 1.1, "crane": 1.1, "pots": 1.1, "barrel": 1.1, "fixer": 1.1, "rod": 1.1, "kites": 1.1, "horn": 1.1, "ice": 1.1, "lance": 1.1,
	"tin": 1.1, "firefly": 1.1, "burnglass": 1.1, "clock": 1.1, "thunder": 1.1, "tincrab": 1.25, "station": 1.0, "tidepool": 1.0, "boat": 1.0}
# shelled creatures scuttle sideways, turned so their faces show: how far round from the way they go
const SIDLE := {"crab": 2.3, "bellcrab": 2.25, "boss": 2.2, "urchin": 2.0, "skipper": 1.1, "buoy": 1.2, "wreckback": 0.7, "saltback": 0.9, "mistbuoy": 1.2, "glassback": 1.0, "splinter": 0.9, "jestercrab": 1.1, "waxseal": 1.0, "treelobster": 0.5}
# ships are built bow to the left
const BOW := {"rowboat": PI * 0.5, "brig": PI * 0.5, "flagship": PI * 0.5}
const ONCE := ["ring", "hide", "throw", "fire", "hop", "gulp"]      # these stay as they end
# how far a defence jumps back when it fires, in metres
const KICK := {"harpoon": 0.17, "watch": 0.13, "mortar": 0.16, "net": 0.12, "ice": 0.08, "lance": 0.12, "thunder": 0.32, "sling": 0.05}
const RUN := 1.75                # this many times faster than it walks, and it runs, if it knows how
const JUMP := 0.7                # metres: further than this in one step and it has been put somewhere, not walked there

# how fast the feet of each model go over the ground at the size it was built (tools: scripts/test/strides.tscn measures them)
static var _strides := {}
static func stride(n: String, a: String) -> float:
	if _strides.is_empty():
		_strides = JSON.parse_string(FileAccess.get_file_as_string("res://data/strides.json"))
	return float(_strides.get(n, {}).get(a, 0.0))

var body: Node3D
var model: Node3D
var anim: AnimationPlayer
var turret: Node3D
var turret_at := Vector3.ZERO    # where it sits
var aim_to := INF                # and which way it is to point
var kick := 0.0                  # it has just fired: 1, and quickly back to nothing
var heave := 0.16                # how far it lunges when it does
var peck := 0.0                  # how much longer it goes at whatever is in its way
var model_name := ""
var model_h := 1.0
var fit := 1.0
var pose := ""
var hold_pose := "":            # an animation that takes the place of walking (swimming)
	set(v):
		hold_pose = v
		fill = 0.0
var fill := 0.0                  # how long the held pose is to take from beginning to end, if that matters
var once_t := 0.0                # how much longer something played once goes on
var cur_anim := ""
var yaw := 0.0
var yaw_target := 0.0
var still_t := 0.0
# where it was at the last two steps of the clock that moves things. The clock keeps its own time, sixty to the second, and the screen another:
# what is seen is always somewhere between those two places, or everything stutters on a fast screen
var gp0 := Vector3.INF
var gp1 := Vector3.INF
var alt0 := 0.0
var alt1 := 0.0
var going := 0.0                 # metres a second over the ground
var face_moves := true
var face_idle := true            # turn a little towards the camera when standing still
var sidle := 1.0 if randf() < 0.5 else -1.0

var ride: Node3D                 # goes where the model is seen to be, but does not turn with it: shadow, health bar, nets
var shadow: MeshInstance3D
var tex_name := ""
var height := 1.0                # sprite height units (G.SPRITE_H); metres = height * SCALE
var alt := 0.0                   # metres above the ground (flyers, bobbing)
var shadow_size := 0.8
var world: World
var flip := false
var extra_scale := Vector2.ONE
var params := {}

static var _shadow_mat: StandardMaterial3D

static func shadow_mat() -> StandardMaterial3D:
	if _shadow_mat == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
		g.colors = PackedColorArray([Color(0, 0, 0, 0.45), Color(0, 0, 0, 0.22), Color(0, 0, 0, 0)])
		var gt := GradientTexture2D.new()
		gt.gradient = g
		gt.fill = GradientTexture2D.FILL_RADIAL
		gt.fill_from = Vector2(0.5, 0.5)
		gt.fill_to = Vector2(1.0, 0.5)
		gt.width = 64
		gt.height = 64
		var m := StandardMaterial3D.new()
		m.albedo_texture = gt
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(0.02, 0.03, 0.05)
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.render_priority = -1
		_shadow_mat = m
	return _shadow_mat

static func model_for(sprite_name: String) -> Array:
	if DIRECT.has(sprite_name):
		return [DIRECT[sprite_name], ""]
	if ModelLib.has(sprite_name):
		return [sprite_name, ""]
	var us := sprite_name.find("_")
	if us > 0:
		var fam := sprite_name.substr(0, us)
		if fam in FAMILIES:
			return [fam, POSES.get(sprite_name.substr(us + 1), "")]
	return ["", ""]

func setup(w: World, sprite_name: String, h: float, shadow_k: float = 0.8) -> Puppet:
	world = w
	height = h
	shadow_size = shadow_k
	body = Node3D.new()
	add_child(body)
	ride = Node3D.new()
	add_child(ride)
	if shadow_k > 0.0:
		shadow = MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(1, 1)
		shadow.mesh = pm
		shadow.material_override = shadow_mat()
		shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ride.add_child(shadow)
	set_sprite(sprite_name)
	return self

func set_sprite(sprite_name: String, h: float = -1.0) -> void:
	if sprite_name == tex_name and h <= 0.0:
		return
	tex_name = sprite_name
	var mf := model_for(sprite_name)
	if mf[0] != "":
		if mf[0] != model_name:
			if h > 0.0:
				height = h
			_load_model(mf[0])
		pose = mf[1]
		return
	push_warning("missing model " + sprite_name)

func _load_model(n: String) -> void:
	if model:
		model.queue_free()
	model_name = n
	model = ModelLib.make(n)
	body.add_child(model)
	var bb := _aabb(model)
	model_h = maxf(bb.size.y, 0.05)
	var fam := n.get_slice("_", 0)
	if NATIVE.has(fam):
		fit = NATIVE[fam]
		face_moves = false
	else:
		fit = height * SCALE / model_h
		face_moves = true
	model.scale = Vector3.ONE * fit
	# defences stay where they are
	set_physics_process(face_moves or fam == "tincrab")
	anim = null
	for ap in model.find_children("*", "AnimationPlayer", true, false):
		anim = ap
		for an in anim.get_animation_list():
			var a := anim.get_animation(an)
			a.loop_mode = Animation.LOOP_NONE if an in ONCE else Animation.LOOP_LINEAR
		break
	turret = model.find_child("turret", true, false)
	aim_to = INF
	if turret:
		turret_at = turret.position
		if fam == "harpoon":
			turret.rotation.y = PI * 0.5
	cur_anim = ""
	ModelLib.set_all(model, "rim", 0.45 if NATIVE.has(fam) else 1.0)
	for p in params:
		ModelLib.set_all(model, p, params[p])
	_layout()
	_update_anim()

static func _aabb(n: Node3D) -> AABB:
	var bb := AABB()
	var first := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi
		var t: Transform3D = n.global_transform.affine_inverse() * m.global_transform if n.is_inside_tree() else _rel(n, m)
		var b: AABB = t * m.get_aabb()
		bb = b if first else bb.merge(b)
		first = false
	return bb

static func _rel(root: Node3D, n: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var c: Node = n
	while c and c != root:
		if c is Node3D:
			t = (c as Node3D).transform * t
		c = c.get_parent()
	return t

func metres() -> float:
	if model:
		return model_h * fit * extra_scale.y
	return height * SCALE * extra_scale.y

# how far from where it stands it is to be seen just now
func _slip() -> Vector3:
	if gp0 == gp1 and alt0 == alt1 or gp1 == Vector3.INF:
		return Vector3.ZERO
	var at := global_position
	if at.distance_to(gp1) > JUMP:
		return Vector3.ZERO
	var k := Engine.get_physics_interpolation_fraction()
	var by := global_basis.inverse() * (gp0.lerp(gp1, k) - at)
	return by + Vector3(0, lerpf(alt0, alt1, k) - alt, 0)

# sitting in or on something that moves: it goes exactly where that goes
func carried(on: bool) -> void:
	gp0 = Vector3.INF
	gp1 = Vector3.INF
	going = 0.0
	set_physics_process(not on)

# where it is seen to be standing
func seen() -> Vector3:
	return ride.global_position

func _layout() -> void:
	var slip := _slip()
	ride.position = Vector3(slip.x, 0, slip.z)
	body.position = Vector3(slip.x, alt + slip.y, slip.z)
	var w := 1.0
	if peck > 0.0:
		body.position += Vector3(sin(yaw), 0, cos(yaw)) * absf(sin(peck * 9.0)) * heave
	if model:
		model.scale = Vector3(fit * extra_scale.x * (1.0 + kick * 0.03), fit * extra_scale.y * (1.0 - kick * 0.04), fit * extra_scale.x * (1.0 + kick * 0.03))
		w = metres() * 0.8
	if shadow:
		var sw := w * shadow_size * 0.9
		shadow.scale = Vector3(sw, 1, sw * 0.75)
		shadow.position = Vector3(0, 0.04, 0)
		shadow.visible = alt < 2.0
		var k := clampf(1.0 - alt / 2.0, 0.2, 1.0)
		shadow.transparency = 1.0 - k * 0.6

func set_flip(f: bool) -> void:
	flip = f

func set_param(p: String, v) -> void:
	if params.get(p) == v:
		return
	params[p] = v
	if model:
		ModelLib.set_all(model, p, v)

# how brightly everything in it that shines does so, but for the parts named
func dim(v: float, but := []) -> void:
	for mi in model.find_children("*", "GeometryInstance3D", true, false) if model else []:
		if not str(mi.name) in but:
			ModelLib.set_one(mi, "glow_boost", v)

func can(a: String) -> bool:
	return anim != null and anim.has_animation(a)

func play_once(a: String) -> void:
	if can(a):
		anim.speed_scale = 1.0
		anim.play(a, 0.08)
		anim.seek(0.0)
		cur_anim = a
		once_t = anim.get_animation(a).length

# only the model from here on: its health bar and whatever hung on it go
func alone() -> void:
	for c in ride.get_children():
		if c != shadow:
			c.queue_free()

# holds a pose that has a beginning and an end, and is to last just so long
func act(a: String, secs: float) -> void:
	hold_pose = a
	fill = secs

# turn the defence's turret towards a point in the world
func aim_at(p: Vector3) -> void:
	if turret == null:
		return
	var d := p - global_position
	aim_to = atan2(d.x, d.z) - body.rotation.y

func _turrets(delta: float) -> void:
	if aim_to != INF:
		turret.rotation.y = lerp_angle(turret.rotation.y, aim_to, 1.0 - exp(-26.0 * delta))
	var back := kick * kick * float(KICK.get(model_name.get_slice("_", 0), 0.0))
	if back > 0.0 or turret.position != turret_at:
		turret.position = turret_at - Vector3(sin(turret.rotation.y), 0, cos(turret.rotation.y)) * back
		turret.rotation.x = -back * 0.5

func top_point() -> Vector3:
	return global_position + Vector3(0, alt + metres() * 0.72, 0)

func _update_anim() -> void:
	if anim == null or once_t > 0.0:
		return
	var want := ""
	if pose != "" and can(pose):
		want = pose
	elif hold_pose != "" and can(hold_pose):
		want = hold_pose
	elif going > 0.12 and can("walk"):
		want = "walk"
		if can("run") and going > _pace("walk") * RUN * (0.85 if cur_anim == "run" else 1.0):
			want = "run"
	elif can("idle"):
		want = "idle"
	elif can("fly"):
		want = "fly"
	if want == "":
		return
	if want == "walk" and sidle < 0.0 and can("walk_b"):
		want = "walk_b"
	if want != cur_anim:
		anim.play(want, 0.15)
		cur_anim = want
	# feet go as fast as the ground does
	var k := 1.0
	if fill > 0.0 and want == hold_pose:
		k = anim.get_animation(want).length / fill
	elif want in ["walk", "walk_b", "run", "charge"] and going > 0.12:
		k = clampf(going / _pace(want), 0.3, 3.2)
	anim.speed_scale = k

# how fast it goes when an animation runs at its own speed
func _pace(a: String) -> float:
	var v := stride(model_name, a)
	return (v if v > 0.0 else 1.4) * fit * extra_scale.x

# which way to face when moving that way (0 = towards the camera)
func _heading(way: float) -> float:
	if BOW.has(model_name):
		return way + float(BOW[model_name])
	if not SIDLE.has(model_name) or pose == "roll":
		return way
	var off: float = SIDLE[model_name]
	var a := absf(angle_difference(0.0, way + off * sidle))
	var b := absf(angle_difference(0.0, way - off * sidle))
	if b < a - 0.5:
		sidle = -sidle
	return way + off * sidle

func _physics_process(delta: float) -> void:
	gp0 = gp1
	alt0 = alt1
	gp1 = global_position
	alt1 = alt
	if gp0 == Vector3.INF or gp0.distance_to(gp1) > JUMP:
		gp0 = gp1
		alt0 = alt1
	var v := gp1 - gp0
	v.y = 0.0
	going = v.length() / delta
	if going > 0.12:
		if face_moves:
			yaw_target = _heading(atan2(v.x, v.z))
		still_t = 0.0

func _process(delta: float) -> void:
	once_t -= delta
	kick = maxf(0.0, kick - delta * 4.0)
	peck = maxf(0.0, peck - delta)
	if turret:
		_turrets(delta)
	_layout()
	if going <= 0.12:
		still_t += delta
		if face_moves and face_idle and still_t > 0.8 and not BOW.has(model_name) and pose != "swim" and pose != "sleep":
			yaw_target = 0.35 if flip else -0.35
			if model_name in ["keeper", "girl", "seal"]:
				yaw_target *= 0.4
	if face_moves:
		yaw = lerp_angle(yaw, yaw_target, 1.0 - exp(-10.0 * delta))
		body.rotation.y = yaw
	_update_anim()
