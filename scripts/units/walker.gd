class_name Walker
extends Node3D
# A character who walks a list of points, picking front, back or side art from where they head.

signal arrived

var pup: Puppet
var world: World
var base := "keeper"
var h := 1.9
var side_faces := 1
var speed := 3.0
var route := PackedVector3Array()
var idx := 0
var t := 0.0
var walking := false
var pose := ""
var pose_t := 0.0
var has_back := true
var has_side := true

func setup(w: World, b: String, height: float, faces: int, start: Vector3) -> void:
	world = w
	base = b
	h = height
	side_faces = faces
	position = start
	has_side = Art.sprite(b + "_side") != null
	pup = Puppet.new()
	add_child(pup)
	pup.setup(w, b + "_front", h, 0.9, 0.6)

func walk(points: PackedVector3Array) -> void:
	route = points
	idx = 0
	walking = route.size() > 0
	pose = ""
	if not walking:
		arrived.emit.call_deferred()

# poses drawn kneeling or with an arm up are scaled so the body stays the same size as standing
const POSE_H := {"keeper_fix": 0.8, "keeper_cheer": 1.08, "girl_point": 1.0, "girl_scope": 0.97}

func set_pose(name: String, dur := 0.0) -> void:
	pose = name
	pose_t = dur
	pup.set_sprite(name, h * float(POSE_H.get(name, 1.0)))
	pup.set_flip(false)

func _physics_process(delta: float) -> void:
	t += delta
	if pose_t > 0.0:
		pose_t -= delta
		if pose_t <= 0.0:
			pose = ""
			pup.set_sprite(base + "_front", h)
	if not walking:
		pup.alt = 0.0
		return
	var step := speed * delta
	var last := position
	while step > 0.0 and idx < route.size():
		var tgt := route[idx]
		var d := position.distance_to(tgt)
		if d <= step:
			position = tgt
			step -= d
			idx += 1
		else:
			position += (tgt - position) * (step / d)
			step = 0.0
	if idx >= route.size():
		walking = false
		pup.set_sprite(base + "_front", h)
		pup.set_flip(false)
		arrived.emit()
		return
	pup.alt = absf(sin(t * 9.0)) * 0.07
	var v := position - last
	if (absf(v.z) > absf(v.x) * 1.0 or not has_side) and has_back:
		pup.set_sprite(base + ("_front" if v.z > 0 else "_back"), h)
		pup.set_flip(false)
	else:
		pup.set_sprite(base + "_side", h)
		pup.set_flip((v.x > 0) != (side_faces > 0))
