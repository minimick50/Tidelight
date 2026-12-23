class_name Thanks
extends Node3D
# What the people of the islands have sent to Lantern Rock: with the first favour done for somebody (Folk), theirs is
# standing there the next morning, and stays. Ilse's post boat ties up below the plaza by day and is off again at dusk.
# Models: blender/gifts.py. The places are on rocks nothing else uses; shooter `tops=` reads how high a rock is.

const PLACES := {
	"harald": {"model": "thanks_flag", "at": Vector3(-13.0, 5.02, -8.2), "yaw": 0.0, "h": 5.4, "lamp": Vector3(0.6, 4.3, 0.2)},
	"quill": {"model": "thanks_fork", "at": Vector3(-11.2, 4.30, -8.5), "yaw": 8.0, "h": 2.7},
	"astronomer": {"model": "thanks_almanac", "at": Vector3(-10.2, 3.06, -7.1), "yaw": 14.0, "h": 2.45, "lamp": Vector3(0.0, 2.0, 0.4)},
	"bertram": {"model": "thanks_glass", "at": Vector3(0.75, 2.98, -9.2), "yaw": -150.0, "h": 2.15, "lamp": Vector3(0.4, 1.5, 0.3)},
	"finch": {"model": "thanks_plank", "at": Vector3(-8.75, 3.08, -3.9), "yaw": 12.0, "h": 1.45},
	"pym": {"model": "thanks_booth", "at": Vector3(6.05, 2.16, 3.15), "yaw": -8.0, "h": 2.7, "lamp": Vector3(0.0, 1.5, 0.9)},
	"ilse": {"model": "thanks_postboat", "at": Vector3(5.2, 0.0, 8.0), "yaw": -24.0, "h": 2.35, "afloat": true, "day": true},
}

var g: Game
var up := {}
var t := 0.0

func setup(game: Game) -> void:
	g = game

# the post does not wait for the dark
func dusk() -> void:
	if up.has("ilse") and up.ilse.visible:
		var m: Node3D = up.ilse
		var tw := m.create_tween()
		tw.tween_property(m, "position", PLACES.ilse.at + Vector3(9.0, 0, 9.0), 5.0).set_ease(Tween.EASE_IN)
		tw.tween_callback(func(): m.visible = false)

# every morning
func refresh() -> void:
	for id in PLACES:
		var q: Dictionary = PLACES[id]
		var here: bool = Folk.done(id) > 0
		if here and not up.has(id):
			_stand(id, q)
		if up.has(id):
			up[id].visible = here and (not q.get("day", false) or g.dir.phase == "day")
			up[id].position = q.at

func _stand(id: String, q: Dictionary) -> void:
	var m := ModelLib.make(str(q.model))
	add_child(m)
	m.scale = Vector3.ONE * float(q.h) / maxf(Puppet._aabb(m).size.y, 0.1)
	m.position = q.at
	m.rotation_degrees.y = float(q.yaw)
	ModelLib.set_all(m, "rim", 0.45)
	for ap in m.find_children("*", "AnimationPlayer", true, false):
		if ap.has_animation("idle"):
			ap.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
			ap.play("idle")
	up[id] = m
	if q.has("lamp"):
		g.world.set_light("tw_thanks_" + id, q.at + q.lamp, 3.6, 1.6, Color(1.0, 0.76, 0.47))

func _process(delta: float) -> void:
	if not up.has("ilse") or not up.ilse.visible:
		return
	t += delta
	var m: Node3D = up.ilse
	m.position.y = g.world.tide + 0.02 + 0.05 * sin(t * 1.3)
	m.rotation.x = 0.03 * sin(t * 1.1)
	m.rotation.z = 0.02 * sin(t * 0.9 + 1.0)
