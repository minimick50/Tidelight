class_name Cam3D
extends Camera3D
# The locked camera: always looking north over the island at the same angle, like the design boards.
# Pan with right/middle drag or WASD, zoom with the wheel. Taking hold of the island and pulling it along works too, with a finger as well,
# and two fingers bring it closer.

signal slid

const PITCH := -46.0
var target := Game.HOME_VIEW
var dist := Game.HOME_DIST
var dist_target := Game.HOME_DIST
var target_goal := Game.HOME_VIEW
const MIN_D := 18.0
const MAX_D := 92.0
const FAR_D := 108.0            # once the north is open
var active := true
var follow: Node3D = null
var dragging := false
var sliding := false            # pulled along by the left button or a finger
var pressed_at := Vector2.INF
var fingers := {}
var shake := 0.0
var bounds := Rect2(-42, -24, 98, 70)
var keys_pan := true
var felt := 0.0                 # the last shake that a controller has passed on

func _ready() -> void:
	fov = 34.0
	near = 0.3
	far = 400.0
	rotation_degrees = Vector3(PITCH, 0, 0)
	_place()

func focus(p: Vector3, d := -1.0) -> void:
	target_goal = p
	if d > 0.0:
		dist_target = d

func snap() -> void:
	target = target_goal
	dist = dist_target
	_place()

func _place() -> void:
	var back := Vector3(0, sin(deg_to_rad(-PITCH)), cos(deg_to_rad(-PITCH))) * dist
	var sh := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * shake * 0.3 * float(G.settings.shake)
	position = target + back + sh
	Gfx.fit_shadows(dist)

# over 1 is further away
func zoom(k: float) -> void:
	dist_target = clampf(dist_target * k, MIN_D, FAR_D if G.zone_open(9) else MAX_D)

func _unhandled_input(e: InputEvent) -> void:
	if not active:
		return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed:
			zoom(0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed:
			zoom(1.1)
		elif e.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			dragging = e.pressed
		elif e.button_index == MOUSE_BUTTON_LEFT and e.device != Pad.OURS:
			pressed_at = e.position if e.pressed else Vector2.INF
			sliding = false
	elif e is InputEventMagnifyGesture:
		zoom(1.0 / maxf(e.factor, 0.01))
	elif e is InputEventScreenTouch:
		if e.pressed:
			fingers[e.index] = e.position
		else:
			fingers.erase(e.index)
	elif e is InputEventScreenDrag and fingers.size() == 2 and fingers.has(e.index):
		var other: Vector2 = fingers[fingers.keys().filter(func(i): return i != e.index)[0]]
		zoom(clampf(fingers[e.index].distance_to(other) / maxf(e.position.distance_to(other), 20.0), 0.8, 1.25))
		fingers[e.index] = e.position
	elif e is InputEventMouseMotion and e.device != Pad.OURS and (dragging or _slides(e)):
		# (what is under a finger stays under it)
		var k := dist * (0.0016 if not sliding else 2.0 * tan(deg_to_rad(fov * 0.5)) / get_viewport().get_visible_rect().size.y)
		target_goal += Vector3(-e.relative.x * k, 0, -e.relative.y * k * (1.3 if not sliding else 1.0 / sin(deg_to_rad(-PITCH))))

# the left button is down and has gone some way: more than a hand that clicks
func _slides(e: InputEventMouseMotion) -> bool:
	if not (e.button_mask & MOUSE_BUTTON_MASK_LEFT) or fingers.size() > 1:
		sliding = false
		pressed_at = Vector2.INF
	elif not sliding and pressed_at != Vector2.INF and e.position.distance_to(pressed_at) > 22.0:
		sliding = true
		slid.emit()
	return sliding

func _process(delta: float) -> void:
	if shake > felt + 0.08:
		Pad.rumble(shake * 0.45, shake * 0.65, 0.10 + 0.16 * minf(shake, 1.5))
	felt = shake
	if active and keys_pan:
		var mv := Keys.way()
		target_goal += Vector3(mv.x, 0, mv.y) * delta * dist * 0.7
	if follow and is_instance_valid(follow):
		target_goal = follow.seen() if follow is Puppet else follow.global_position
	target_goal.x = clampf(target_goal.x, bounds.position.x, bounds.end.x)
	target_goal.z = clampf(target_goal.z, bounds.position.y, bounds.end.y)
	target = target.lerp(target_goal, 1.0 - exp(-delta * 8.0))
	dist = lerpf(dist, dist_target, 1.0 - exp(-delta * 8.0))
	shake = maxf(0.0, shake - delta * 2.0)
	_place()
