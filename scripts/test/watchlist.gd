extends Node
# The nights of the Long Watch as they will be: name, weather, what comes, how tough. Finds missing pictures and names.
#   godot --headless --path . -- "--test-watch=60"
func run(_m, n := 40) -> void:
	G.start_new()
	G.state.ally = true
	G.state.zones = [0, 1, 2, 3, 4, 8, 9, 10]
	for i in 8:
		G.state.towers.append({"pad": i, "kind": G.TOWERS.keys()[i], "level": 2, "master": "", "tune": 0})
	var bad := 0
	var shapes := {}
	for d in range(121, 121 + n):
		G.state.day = d
		var ni := Nights.info(d)
		var c := Director.preview(d)
		var tot := 0
		for k in c:
			tot += int(c[k])
			if not G.ENEMIES.has(k):
				bad += 1
				print("PROBLEM: no such creature ", k)
		for m in ni.mods:
			if not Nights.MODS.has(m):
				bad += 1
				print("PROBLEM: no such weather ", m)
		if Art.scene(Nights.image(d)) == null:
			bad += 1
			print("PROBLEM: no picture ", Nights.image(d))
		if G.is_boss(d):
			shapes[Nights.boss(d).k] = true
		print("%d %-34s %-28s %3d  x%.2f  %s%s" % [d, ni.name, ",".join(ni.mods), tot, G.hp_scale(d), "" if Nights.named(d).is_empty() else "(" + Nights.named(d).name + ") ", " ".join(c.keys().map(func(k): return "%s%d" % [k, c[k]]))])
		if G.is_boss(d):
			print("      %s  %.0f health   presents %s" % [Nights.boss(d).title, LongWatch.boss_hp(Nights.boss(d).k, d), LongWatch.three(d)])
	print("shapes seen: ", shapes.keys())
	print("WATCH ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
