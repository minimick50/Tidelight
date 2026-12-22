class_name Cam3D
extends Camera3D
# The locked camera: always looking north over the island at the same angle, like the design boards.
# Pan with right/middle drag or WASD, zoom with the wheel.

const PITCH := -46.0
var target := Vector3(0, 2.0, 14.6)
var dist := 74.0
var dist_target := 74.0
var target_goal := Vector3(0, 2.0, 14.6)
const MIN_D := 18.0
const MAX_D := 92.0
const FAR_D := 102.0            # once the north is open
var active := true
var follow: Node3D = null
var dragging := false
var shake := 0.0
var bounds := Rect2(-42, -24, 98, 70)
var keys_pan := true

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
	var sh := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * shake * 0.3
	position = target + back + sh
	Gfx.fit_shadows(dist)

func _unhandled_input(e: InputEvent) -> void:
	if not active:
		return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed:
			dist_target = clampf(dist_target * 0.9, MIN_D, MAX_D)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed:
			dist_target = clampf(dist_target * 1.1, MIN_D, FAR_D if G.zone_open(9) else MAX_D)
		elif e.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			dragging = e.pressed
	elif e is InputEventMouseMotion and dragging:
		var k := dist * 0.0016
		target_goal += Vector3(-e.relative.x * k, 0, -e.relative.y * k * 1.3)

func _process(delta: float) -> void:
	if active and keys_pan:
		var mv := Vector3.ZERO
		if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
			mv.x -= 1
		if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
			mv.x += 1
		if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
			mv.z -= 1
		if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
			mv.z += 1
		target_goal += mv * delta * dist * 0.7
	if follow and is_instance_valid(follow):
		target_goal = follow.global_position
	target_goal.x = clampf(target_goal.x, bounds.position.x, bounds.end.x)
	target_goal.z = clampf(target_goal.z, bounds.position.y, bounds.end.y)
	target = target.lerp(target_goal, 1.0 - exp(-delta * 8.0))
	dist = lerpf(dist, dist_target, 1.0 - exp(-delta * 8.0))
	shake = maxf(0.0, shake - delta * 2.0)
	_place()

# where the mouse points on a horizontal plane at height y
func ground_at(screen: Vector2, y := 0.0) -> Vector3:
	var o := project_ray_origin(screen)
	var d := project_ray_normal(screen)
	if absf(d.y) < 0.0001:
		return o
	var k := (y - o.y) / d.y
	return o + d * k
