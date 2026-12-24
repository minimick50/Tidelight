class_name ExpHazard
extends Node3D
# A corrupted creature roaming a ruin by day. It walks its patrol, comes for the girl when she is
# close, keeps out of the light of lanterns she has lit, and runs from her raised lantern.

var ex                      # the Expedition
var kind := "crab"
var pup: Puppet
var aura: MeshInstance3D
var pts: Array = []         # patrol points (Vector2, x z)
var pi := 0
var mode := "patrol"        # patrol, chase, flee, gone
var flee_t := 0.0
var cool := 0.0
var speed := 1.3
var t := 0.0
var human := false          # a raider: the same habits, but no corruption in it

const SEE := 5.5
const LOSE := 9.0
const TOUCH := 0.95
const SAFE := 4.2

func setup(e, k: String, patrol: Array) -> void:
	ex = e
	kind = k
	pts = patrol
	var p: Vector2 = pts[0]
	position = Vector3(p.x, ex.height_at(p.x, p.y), p.y)
	aura = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(1, 1)
	aura.mesh = pm
	aura.material_override = Enemy.aura_mat()
	aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	aura.scale = Vector3(1.5, 1, 1.1)
	aura.position.y = 0.05
	human = kind == "raider"
	aura.visible = not human
	pup = Puppet.new()
	add_child(pup)
	pup.setup(null, kind, float({"raider": 2.1, "crab": 1.35, "suit": 2.4, "glassback": 2.0, "splinter": 1.15, "jestercrab": 1.35, "pipecroc": 1.9, "inkwell": 1.6}.get(kind, 1.2)), 0.8)
	pup.ride.add_child(aura)
	pup.set_param("corrupt", 0.0 if human else 1.0)
	t = randf() * 5.0

func _in_light(p: Vector3) -> bool:
	for l in ex.lit_spots():
		if Vector2(p.x - l.x, p.z - l.z).length() < SAFE:
			return true
	return false

func scare(from: Vector3) -> void:
	if mode == "gone":
		return
	mode = "flee"
	flee_t = 2.2
	ex.fx.sparks(position + Vector3(0, 0.6, 0), Color(1.0, 0.85, 0.5))
	var away := position - from
	away.y = 0
	_set_goal(position + away.normalized() * 3.0)

func cleanse() -> void:
	if mode == "gone":
		return
	mode = "gone"
	ex.fx.death(position, not human)
	var tw := create_tween()
	tw.tween_property(self, "scale", Vector3(0.05, 0.05, 0.05), 0.6)
	tw.tween_callback(queue_free)

var _goal := Vector3.ZERO

func _set_goal(p: Vector3) -> void:
	_goal = p

func _physics_process(delta: float) -> void:
	if mode == "gone" or not ex.live or ex.paused():
		return
	t += delta
	cool = maxf(0.0, cool - delta)
	var girl: Vector3 = ex.girl.global_position
	var dg := Vector2(girl.x - position.x, girl.z - position.z).length()
	match mode:
		"patrol":
			var p: Vector2 = pts[pi]
			_goal = Vector3(p.x, 0, p.y)
			speed = 1.2
			if Vector2(position.x - p.x, position.z - p.y).length() < 0.4:
				pi = (pi + 1) % pts.size()
			if dg < SEE and cool <= 0.0 and not _in_light(girl) and ex.invuln <= 0.0:
				mode = "chase"
		"chase":
			_goal = girl
			speed = 2.7
			if dg > LOSE or _in_light(girl):
				mode = "patrol"
			if dg < TOUCH and ex.invuln <= 0.0:
				ex.hit_by(self)
				cool = 3.0
				mode = "flee"
				flee_t = 1.6
				var away := position - girl
				away.y = 0
				_goal = position + away.normalized() * 3.0
		"flee":
			speed = 3.4
			flee_t -= delta
			if flee_t <= 0.0:
				mode = "patrol"
				cool = maxf(cool, 1.5)
	var v := _goal - position
	v.y = 0
	if v.length() > 0.05:
		var step := v.normalized() * minf(speed * delta, v.length())
		var np := position + step
		# never into a lantern's light, never into deep water or rock
		if (_in_light(np) and not _in_light(position)) or not ex.can_stand(np, true):
			if mode == "chase":
				mode = "patrol"
			elif mode == "patrol":
				pi = (pi + 1) % pts.size()
		else:
			position = np
	position.y = ex.height_at(position.x, position.z)
	aura.visible = not human and position.y > ex.tide - 0.1
