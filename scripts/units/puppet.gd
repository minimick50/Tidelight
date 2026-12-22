class_name Puppet
extends Node3D
# A unit, defence or prop standing in the world: a Blender model (res://models) with its own
# animations, turned to face the way it moves. The sprite names the game uses ("crab_back",
# "keeper_fix", "harpoon_2"...) pick the model and its pose. A name with no model falls back to
# the painted sprite on a camera-facing card.

const SHADER := preload("res://shaders/unit3d.gdshader")
const SCALE := 0.8               # sprite heights (G.SPRITE_H) to metres

const FAMILIES := ["keeper", "girl", "seal", "pup", "crab", "urchin", "bellcrab", "moth", "boss", "gull"]
const POSES := {"hide": "hide", "roll": "roll", "fix": "fix", "cheer": "cheer", "point": "point", "scope": "scope", "dig": "dig", "pick": "pick", "cast": "cast",
	"sleep": "sleep", "float": "swim", "splash": "swim", "fly1": "fly", "fly2": "fly",
	"f1": "fly", "f2": "fly", "f3": "fly", "f4": "fly", "f5": "fly"}
const DIRECT := {"shed_1": "station", "prop_tidepool": "tidepool", "boat_sail": "boat", "boat_packed": "boat", "boat_profile": "boat",
	"girl_seal": "girl"}
# models kept at the size they were built (defences and buildings sit on fixed pads and plots)
const NATIVE := {"harpoon": 1.1, "bell": 1.1, "lamp": 1.1, "watch": 1.1, "mortar": 1.1, "net": 1.1, "station": 1.0, "tidepool": 1.0, "boat": 1.0}
# shelled creatures scuttle sideways, turned so their faces show: how far round from the way they go
const SIDLE := {"crab": 2.3, "bellcrab": 2.25, "boss": 2.2, "urchin": 2.0, "skipper": 1.1, "buoy": 1.2, "wreckback": 0.7}
# ships are built bow to the left
const BOW := {"rowboat": PI * 0.5, "brig": PI * 0.5, "flagship": PI * 0.5}
const ONCE := ["ring", "hide", "throw"]

var body: Node3D
var model: Node3D
var anim: AnimationPlayer
var turret: Node3D
var model_name := ""
var model_h := 1.0
var fit := 1.0
var pose := ""
var hold_pose := ""             # an animation that takes the place of walking (swimming)
var cur_anim := ""
var yaw := 0.0
var yaw_target := 0.0
var still_t := 0.0
var last_gp := Vector3.INF
var face_moves := true
var face_idle := true            # turn a little towards the camera when standing still
var walk_ref := 1.4
var sidle := 1.0 if randf() < 0.5 else -1.0

# sprite fallback
var quad: MeshInstance3D
var qmesh: QuadMesh
var mat: ShaderMaterial
var aspect := 1.0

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

func setup(w: World, sprite_name: String, h: float, shadow_k: float = 0.8, _glow: float = 0.7) -> Puppet:
	world = w
	height = h
	shadow_size = shadow_k
	body = Node3D.new()
	add_child(body)
	if shadow_k > 0.0:
		shadow = MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(1, 1)
		shadow.mesh = pm
		shadow.material_override = shadow_mat()
		shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(shadow)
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
	if h > 0.0:
		height = h
	_sprite(sprite_name)

func _load_model(n: String) -> void:
	if model:
		model.queue_free()
	if quad:
		quad.queue_free()
		quad = null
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
	walk_ref = 1.4 * fit
	anim = null
	for ap in model.find_children("*", "AnimationPlayer", true, false):
		anim = ap
		for an in anim.get_animation_list():
			var a := anim.get_animation(an)
			a.loop_mode = Animation.LOOP_NONE if an in ONCE else Animation.LOOP_LINEAR
		break
	turret = model.find_child("turret", true, false)
	if turret and fam == "harpoon":
		turret.rotation.y = PI * 0.5
	cur_anim = ""
	ModelLib.set_all(model, "rim", 0.45 if NATIVE.has(fam) else 1.0)
	for p in params:
		ModelLib.set_all(model, p, params[p])
	_layout()
	_update_anim(0.0, 0.0)

func _sprite(sprite_name: String) -> void:
	var t := Art.sprite(sprite_name)
	if t == null:
		push_warning("missing sprite " + sprite_name)
		return
	if model:
		model.queue_free()
		model = null
		model_name = ""
		anim = null
		turret = null
	if quad == null:
		quad = MeshInstance3D.new()
		qmesh = QuadMesh.new()
		quad.mesh = qmesh
		mat = ShaderMaterial.new()
		mat.shader = SHADER
		mat.set_shader_parameter("glow_power", 0.7)
		quad.material_override = mat
		body.add_child(quad)
		for p in params:
			mat.set_shader_parameter(p, params[p])
	mat.set_shader_parameter("tex", t)
	var sz := t.get_size()
	aspect = sz.x / maxf(sz.y, 1.0)
	_layout()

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

func _layout() -> void:
	body.position.y = alt
	var w := 1.0
	if model:
		model.scale = Vector3(fit * extra_scale.x, fit * extra_scale.y, fit * extra_scale.x)
		w = metres() * 0.8
	elif quad:
		var hm := height * SCALE
		w = hm * aspect
		qmesh.size = Vector2(w * extra_scale.x, hm * extra_scale.y)
		qmesh.center_offset = Vector3(0, hm * extra_scale.y * 0.5, 0)
	if shadow:
		var sw := w * shadow_size * 0.9
		shadow.scale = Vector3(sw, 1, sw * 0.75)
		shadow.position = Vector3(0, 0.04, 0)
		shadow.visible = alt < 2.0
		var k := clampf(1.0 - alt / 2.0, 0.2, 1.0)
		shadow.transparency = 1.0 - k * (0.6 if model else 1.0)

func set_flip(f: bool) -> void:
	if f != flip:
		flip = f
		if quad:
			mat.set_shader_parameter("flip", 1.0 if f else 0.0)

func set_param(p: String, v) -> void:
	if p == "glow_power":
		return
	params[p] = v
	if model:
		ModelLib.set_all(model, p, v)
	elif mat:
		mat.set_shader_parameter(p, v)

func play_once(a: String) -> void:
	if anim and anim.has_animation(a):
		anim.stop()
		anim.play(a)
		cur_anim = a

# turn the defence's turret towards a point in the world
func aim_at(p: Vector3) -> void:
	if turret == null:
		return
	var d := p - global_position
	var target := atan2(d.x, d.z) - body.rotation.y
	turret.rotation.y = lerp_angle(turret.rotation.y, target, 0.35)

func px_height() -> float:
	return metres()

func top_point() -> Vector3:
	return global_position + Vector3(0, alt + metres() * 0.72, 0)

func _update_anim(speed: float, delta: float) -> void:
	if anim == null:
		return
	var want := ""
	if pose != "" and anim.has_animation(pose):
		want = pose
	elif hold_pose != "" and anim.has_animation(hold_pose):
		want = hold_pose
	elif speed > 0.12 and anim.has_animation("walk"):
		want = "walk"
	elif anim.has_animation("idle"):
		want = "idle"
	elif anim.has_animation("fly"):
		want = "fly"
	if want == "" or (cur_anim in ONCE and anim.is_playing()):
		return
	if want != cur_anim:
		anim.play(want, 0.15)
		cur_anim = want
	if want == "walk":
		anim.speed_scale = clampf(speed / walk_ref, 0.5, 2.6)
	else:
		anim.speed_scale = 1.0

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

func _process(delta: float) -> void:
	_layout()
	if quad:
		return
	var gp := global_position
	var speed := 0.0
	if last_gp != Vector3.INF and delta > 0.0:
		var v := gp - last_gp
		v.y = 0.0
		speed = v.length() / delta
		if face_moves and speed > 0.12:
			yaw_target = _heading(atan2(v.x, v.z))
			still_t = 0.0
	last_gp = gp
	if speed <= 0.12:
		still_t += delta
		if face_moves and face_idle and still_t > 0.8 and not BOW.has(model_name) and pose != "swim" and pose != "sleep":
			yaw_target = 0.35 if flip else -0.35
			if model_name in ["keeper", "girl", "seal"]:
				yaw_target *= 0.4
	if face_moves:
		yaw = lerp_angle(yaw, yaw_target, 1.0 - exp(-10.0 * delta))
		body.rotation.y = yaw
	_update_anim(speed, delta)
