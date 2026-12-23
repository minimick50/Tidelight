extends Node
# Plays every happening on every island through the real trip: a bot walks to what it is shown and presses E.
#   godot --headless --path . -- "--test-happen"      or --test-happen=<island>[:<kind>]
var main
var bad := 0

func ok(what: String, yes: bool, extra := "") -> void:
	if not yes:
		bad += 1
	print("   ok   " if yes else "   FAIL ", what, "  ", extra)

func _walk(ex, p: Vector3, near := 1.6) -> bool:
	var n := 0
	var last := Vector3.INF
	while Vector2(ex.girl.position.x - p.x, ex.girl.position.z - p.z).length() > near and n < 4000 and is_instance_valid(ex):
		if n % 40 == 0:
			if ex.path.is_empty() or ex.girl.position.distance_to(last) < 0.05:
				ex.go_to(p)
			last = ex.girl.position
		for b in main.game.hud.dialog_layer.find_children("*", "Button", true, false):
			b.pressed.emit()
		await get_tree().process_frame
		n += 1
	return n < 4000

func run(m, only: String) -> void:
	main = m
	var just := only.get_slice(":", 1) if ":" in only else ""
	only = only.get_slice(":", 0)
	for lid in Levels.LIST if only == "" else [only]:
		for k in Happening.kinds_for(lid) + (["osk"] if lid == "gulls" else []):
			if just != "" and k != just:
				continue
			var sh = load("res://scripts/test/shooter.gd").new()
			sh.main = main
			add_child(sh)
			sh._state(maxi(int(Levels.DEFS[lid].from_day), 3) + 1, true)
			if not lid in G.state.explored:
				G.state.explored.append(lid)
			G.state.levels[lid] = {"done": [], "visits": 1}
			await sh._begin()
			var g = main.game
			Happening.force = k
			Engine.time_scale = 6.0
			g._boat_trip(lid, false)
			var ex = null
			var n := 0
			while ex == null and n < 6000:
				for c in g.get_children():
					if c is Expedition and c.live:
						ex = c
				await get_tree().process_frame
				n += 1
			Engine.time_scale = 3.0
			ex.hazards.clear()
			for c in ex.get_children():
				if c is ExpHazard:
					c.queue_free()
			var h: Happening = ex.happening
			var name := "%s %s" % [lid, k]
			# a place may have no room for one of them: then there is a scent to follow instead
			ok(name + " starts", h != null and h.kind in [k, "trail"], "%d spots" % h.spots.size() + ("" if h.kind == k else " NO ROOM, " + h.kind))
			k = h.kind
			var most := int(G.state.light_max)
			match k:
				"thief":
					n = 0
					while not h.over and n < 9000:
						if n % 10 == 0:
							ex.go_to(h.crab.position)
						await get_tree().process_frame
						n += 1
				"pup":
					await _walk(ex, h.pup_item.node.position)
					ex.interact(h.pup_item)
					n = 0
					while not h.carried and n < 600:
						await get_tree().process_frame
						n += 1
					ok("  picked up", h.carried)
					# to the boat, then on into the water
					await _walk(ex, ex.boat.position, 1.0)
					n = 0
					while not h.over and n < 2400:
						Input.action_press("ui_down")
						ex._step(Vector3(0, 0, 0.05))
						await get_tree().process_frame
						n += 1
					Input.action_release("ui_down")
					await get_tree().create_timer(2.5).timeout
				"choir":
					n = 0
					while not h.over and n < 60 and h.kind == "choir":
						n += 1
						await _walk(ex, h.singers[1][0].node.position + Vector3(0, 0, 1.2), 1.2)
						var w := 0
						while not is_equal_approx(h.singing, -0.4) and w < 900:
							await get_tree().process_frame
							w += 1
						# one mistake, to see that they forgive it
						var wrong := n == 2
						var it = h.singers[h.tune[h.said] if not wrong else (h.tune[h.said] + 1) % 3][0]
						ok("  can sing to it", await _walk(ex, it.node.position, 1.4))
						ex.interact(it)
						await get_tree().process_frame
				"dash":
					n = 0
					while not h.over and n < 9000:
						if n % 8 == 0 and not h.line.is_empty():
							var near = h.line[0]
							for q in h.line:
								if q[0].position.distance_to(ex.girl.position) < near[0].position.distance_to(ex.girl.position):
									near = q
							ex.go_to(near[0].position)
						await get_tree().process_frame
						n += 1
					ok("  got them all", h.line.is_empty() and int(ex.bag.glass) >= 3, "%.1f of %.1f seconds left, %d pieces" % [h.left, h.hold, h.laid])
				"parade":
					n = 0
					while not h.over and n < 12000:
						if n % 10 == 0:
							ex.go_to(h.gull.position if h.gull else h.crabs[0].position)
						await get_tree().process_frame
						n += 1
				_:
					n = 0
					while not h.over and n < 40:
						n += 1
						var it = null
						for q in ex.items:
							if q.t == "event" and not q.has("folk"):
								it = q
								break
						if it == null:
							break
						ok("  can get to it", await _walk(ex, it.node.position), str(it.verb))
						ex.interact(it)
						var w := 0
						while ex.items.has(it) and w < 900:
							await get_tree().process_frame
							w += 1
			await get_tree().process_frame
			ok(name + " done", h.over, "day used %.2f" % ex.tday)
			ok("  worth it", (int(ex.bag.glass) >= 2 if k != "osk" else int(G.state.light_max) == most + 3), str(ex.bag))
			Engine.time_scale = 1.0
			Happening.force = ""
			sh.queue_free()
	print("HAPPENINGS ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
