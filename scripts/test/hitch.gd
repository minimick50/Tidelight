extends Node
# Looks for stutter: plays a day, a night and an island and lists every frame whose scripts took too long.
#   godot --headless --path . -- "--test-hitch"
var main
var last := 0
var all: Array = []
var where := "start"
var slow: Array = []

func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	if last > 0:
		var ms := (now - last) / 1000.0
		all.append(ms)
		if ms > 34.0:
			slow.append("%s +%.0f ms" % [where, ms])
	last = now

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func part(t: String) -> void:
	if not all.is_empty():
		all.sort()
		print("%s: frames %d, middle %.1f ms, slowest one in 20 %.1f ms, worst %.0f ms, over 34 ms: %d" % [where, all.size(), all[all.size() / 2], all[int(all.size() * 0.95)], all[-1], slow.size()])
	all = []
	slow = []
	where = t
	last = 0

func run(m) -> void:
	main = m
	Engine.max_fps = 60
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	sh.main = main
	part("load home")
	await sh.run(main, "home=18")
	part("day")
	await _wait(8.0)
	part("night 18")
	await sh.run(main, "night=18")
	part("night 18 playing")
	await _wait(25.0)
	part("load island")
	await sh.run(main, "isle=garden")
	part("island")
	await _wait(6.0)
	part("end")
