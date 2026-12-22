extends Node
# Where the scripts' time goes: calls every node's _process and _physics_process by hand for a second or so of game time and adds
# up the time by script.
#   godot --headless --path . -- "--test-cpu=night=39;wait=20"      (steps as in shooter.gd)
var main

func run(m, spec: String) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	await sh.run(main, spec)
	var sums := {}
	var frames := 60
	for i in frames:
		for n in main.find_children("*", "Node", true, false):
			var s: Script = n.get_script()
			if s == null or n == self or not is_instance_valid(n):
				continue
			var nm := s.resource_path.get_file() if s.resource_path != "" else "(inner) " + str(s.get_base_script())
			for f in ["_process", "_physics_process"]:
				if n.has_method(f) and n.can_process() and (n.is_processing() if f == "_process" else n.is_physics_processing()):
					var t0 := Time.get_ticks_usec()
					n.call(f, 1.0 / 60.0)
					var key := "%-16s %s" % [nm, f]
					var e: Array = sums.get(key, [0, 0])
					e[0] += Time.get_ticks_usec() - t0
					e[1] += 1
					sums[key] = e
		await get_tree().process_frame
	var ks := sums.keys()
	ks.sort_custom(func(a, b): return sums[a][0] > sums[b][0])
	var tot := 0
	for k in ks:
		tot += sums[k][0]
	print("CPU %s: %.2f ms a frame in scripts" % [spec, tot / 1000.0 / frames])
	for k in ks.slice(0, 16):
		print("   %-36s %6.3f ms   %d nodes" % [k, sums[k][0] / 1000.0 / frames, sums[k][1] / frames])
