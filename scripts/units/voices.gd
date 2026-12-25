class_name Voices
extends RefCounted
# What the creatures sound like between one blow and the next. Every couple of seconds somebody on the screen says something; the
# first of its kind to come up the road is heard as soon as it is seen. The sounds are made in tools/sounds.py.
#   kind: [sound, how loud, how high (1 = as it was made)]
const SAY := {
	"crab": ["claws", 0.30, 1.0], "urchin": ["claws", 0.20, 1.35], "bellcrab": ["bell", 0.16, 0.78], "moth": ["flap", 0.26, 1.15], "boss": ["roar", 0.65, 0.95],
	"skipper": ["claws", 0.26, 1.2], "raider": ["fuse", 0.18, 1.0], "rowboat": ["creak", 0.26, 1.1], "buoy": ["bell", 0.18, 1.12], "brig": ["creak", 0.40, 0.85], "stalker": ["growl", 0.28, 1.1],
	"wreckback": ["creak", 0.45, 0.72], "flagship": ["creak", 0.60, 0.62], "captain": ["fire", 0.35, 0.9],
	"stormwing": ["screech", 0.20, 1.1], "saltback": ["growl", 0.34, 0.9], "mistbuoy": ["horn", 0.20, 1.25], "ragwing": ["flap", 0.34, 0.78], "graveeel": ["growl", 0.30, 1.25], "squid": ["ink", 0.26, 0.85], "hollow": ["groan", 0.50, 0.9],
	"ramhead": ["growl", 0.38, 0.8], "glassback": ["shard", 0.18, 0.8], "splinter": ["shard", 0.13, 1.25], "suit": ["bubbles", 0.36, 0.85], "tern": ["screech", 0.18, 1.35], "kelpwife": ["growl", 0.26, 1.2], "strider": ["groan", 0.32, 1.25], "firstkeeper": ["toll", 0.45, 0.85],
	"sealserpent": ["growl", 0.34, 1.15], "spikemine": ["creak", 0.26, 1.25], "jestercrab": ["giggle", 0.36, 1.1], "pursebeast": ["coins", 0.42, 0.85], "pipecroc": ["growl", 0.30, 0.95], "kingfisher": ["windup", 0.38, 1.0], "bellowfish": ["pipeorgan", 0.18, 1.5],
	"treelobster": ["clatter", 0.28, 1.0], "drillmole": ["drill", 0.32, 1.0], "waxseal": ["claws", 0.30, 0.78], "inkwell": ["ink", 0.34, 1.1], "lacemoth": ["flap", 0.28, 1.25], "wickrat": ["squeal", 0.34, 1.0], "brollybat": ["flap", 0.38, 0.88],
	"whistlebird": ["kettle", 0.24, 1.15], "cloudram": ["bleat", 0.42, 1.0], "cook": ["fire", 0.30, 1.1], "raiddiver": ["bubbles", 0.38, 1.1],
	"whale": ["whalesong", 0.75, 1.0], "puppeteer": ["giggle", 0.55, 0.72], "walkingtree": ["groan", 0.80, 0.85], "organfish": ["pipeorgan", 0.60, 1.0], "serpent": ["whalesong", 0.80, 0.80], "moonammonite": ["ticktock", 0.75, 1.0],
	"galebird": ["screech", 0.55, 0.65], "lionship": ["creak", 0.50, 0.75], "liondeck": ["roar", 0.45, 1.2], "steamer": ["steam", 0.62, 1.0], "falselight": ["hum", 0.80, 1.0],
}

var d: Director
var wait := 1.0
var heard := {}                 # the kinds that have spoken tonight, and when
var t := 0.0

func _init(director: Director) -> void:
	d = director

func dusk() -> void:
	heard.clear()
	t = 0.0
	wait = 1.5

func tick(delta: float) -> void:
	t += delta
	wait -= delta
	if wait > 0.0:
		return
	wait = 0.4
	var cam := d.get_viewport().get_camera_3d()
	if cam == null:
		return
	var fresh = null
	var some: Array = []
	for e in d.enemies:
		if not is_instance_valid(e) or e.sunk or not SAY.has(e.kind) or not cam.is_position_in_frustum(e.position):
			continue
		if not heard.has(e.kind):
			fresh = e
			break
		if t - float(heard[e.kind]) > (5.0 if not e.kind in Enemy.BOSSES else 9.0):
			some.append(e)
	var who = fresh
	if who == null and not some.is_empty():
		who = some[randi() % some.size()]
	if who == null:
		return
	var q: Array = SAY[who.kind]
	heard[who.kind] = t
	# from close by it is louder than from the usual height
	var near := clampf(44.0 / maxf(cam.global_position.distance_to(who.position), 1.0), 0.55, 1.35)
	Audio.at(who.position).sfx(str(q[0]), float(q[1]) * near * (1.35 if fresh != null else 1.0), float(q[2]) * randf_range(0.94, 1.06))
	wait = randf_range(1.6, 3.4)
