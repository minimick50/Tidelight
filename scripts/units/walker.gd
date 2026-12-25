class_name Walker
extends Node3D
# A character who walks a list of points.

signal arrived

var pup: Puppet
var world: World
var base := "keeper"
var h := 1.9
var speed := 3.0
var route := PackedVector3Array()
var idx := 0
var t := 0.0
var walking := false
var pose := ""
var pose_t := 0.0
var strolling := false           # nobody has sent it: it is out for a walk, and anything else comes first
var strolls := 0                 # goes up whenever it is sent anywhere, so that whoever sent it before knows
var brisk := 3.0                 # how fast it goes when it is not strolling

func setup(w: World, b: String, height: float, start: Vector3) -> void:
	world = w
	base = b
	h = height
	position = start
	pup = Puppet.new()
	add_child(pup)
	pup.setup(w, b, h, 0.9)

func walk(points: PackedVector3Array) -> void:
	halt()
	route = points
	idx = 0
	walking = route.size() > 0
	pose = ""
	if not walking:
		arrived.emit.call_deferred()

# the same in its own time (DayLife)
func stroll(points: PackedVector3Array, v: float) -> void:
	walk(points)
	brisk = speed
	speed = v
	strolling = true

# stop where it is; a stroll is over
func halt() -> void:
	strolls += 1
	walking = false
	pup.face_idle = true
	pup.set_sprite(base)
	if strolling:
		strolling = false
		speed = brisk

func set_pose(name: String, dur := 0.0) -> void:
	pose = name
	pose_t = dur
	pup.set_sprite(name)

func _physics_process(delta: float) -> void:
	t += delta
	if pose_t > 0.0:
		pose_t -= delta
		if pose_t <= 0.0:
			pose = ""
			pup.set_sprite(base)
	if not walking:
		pup.alt = 0.0
		return
	var step := speed * delta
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
		pup.set_sprite(base)
		arrived.emit()
		return
	pup.alt = absf(sin(t * 9.0)) * 0.07
	pup.set_sprite(base)
