extends Node
# From the last night of one chapter into the next, and what the old end-of-chapter save does now.
#   godot --headless --path . -- "--test-chapter=1"    night 20 into day 21, and a save from when chapter 1 was the end
#   godot --headless --path . -- "--test-chapter=2"    night 40 into day 41, and the save from when chapter 2 was the end
#   ... 3 is night 60 into day 61, 4 is night 80 into day 81, 5 is night 100 into day 101, and 6 is night 120 into the Long Watch
var main
var bad := 0
func ok(what: String, yes: bool, extra := "") -> void:
	if not yes:
		bad += 1
	print("   ok   " if yes else "   FAIL ", what, "  ", extra)

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _win(sh) -> void:
	var g = main.game
	await sh._start_night()
	Engine.time_scale = 10.0
	var n := 0
	var came := {}
	while is_instance_valid(g) and g.dir.phase == "night" and n < 60000:
		for e in g.dir.enemies.duplicate():
			if is_instance_valid(e) and not e.dead:
				came[e.kind] = true
				if e.kind in Enemy.BOSSES + ["captain", "flagship"]:
					e.hurt(e.maxhp * 0.05, "tide")
				elif e.remaining() < 30.0:
					e.hurt(1e9, "tide")
		if n % 20 == 0:
			g.dir.gap_t = minf(g.dir.gap_t, 0.5)
		await get_tree().process_frame
		n += 1
	Engine.time_scale = 1.0
	print("came: ", came.keys(), "  phase ", g.dir.phase)

func run(m, which: int) -> void:
	main = m
	var tester = get_parent()
	var last: int = G.CHAPTER_DAYS * which
	G.delete_all_saves()
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(last, true)
	G.state.unlock_seen.erase("chapter%d" % (which + 1) if last < G.LAST_DAY else "watch")
	await sh._begin()
	await _win(sh)
	ok("night %d is won" % last, main.game.dir.phase == "won")
	var scenes := {}
	var seen_ok := true
	var n := 0
	while n < 3000 and not (main.title and is_instance_valid(main.title)) and not (int(G.state.day) == last + 1 and not main.game.busy and not main.game.hud.has_dialog()):
		for c in main.ui_layer.get_children():
			if c is Cutscene and not c.finished:
				scenes[c.slides[0].text.left(24)] = true
				# it has to be there to be seen as well: as large as the window, with a picture in it and words on it
				for k in 4:
					await get_tree().process_frame
				if not is_instance_valid(c) or c.finished:
					continue
				var all: Vector2 = get_viewport().get_visible_rect().size
				if c.size.x < all.x - 1.0 or c.size.y < all.y - 1.0 or c.front == null or c.front.size.x < all.x or c.front.texture == null or not get_viewport().get_visible_rect().encloses(c.skip_btn.get_global_rect()) or c.caption.text == "":
					seen_ok = false
					print("        a scene %s, its picture %s, in a window %s, skip at %s" % [c.size, c.front.size if c.front else "none", all, c.skip_btn.get_global_rect()])
		tester._press_dialogs(main.game)
		await get_tree().process_frame
		n += 1
	print("scenes: ", scenes.keys())
	var saves := G.list_saves()
	ok("straight on into the next chapter", int(G.state.day) == last + 1 and main.game != null and is_instance_valid(main.game) and main.game.dir.phase == "day" and not (main.title and is_instance_valid(main.title)))
	ok("and could be seen", seen_ok)
	ok("both scenes were shown", scenes.size() == 2, str(scenes.keys()))
	ok("the next chapter has its own save", saves.any(func(s): return s.file == "chapter_%03d.json" % (last + 1)), str(saves.map(func(s): return G.save_name(s))))
	ok("a full lamp again", int(G.state.light) == G.light_full())
	# the save an older copy of the game left behind, when this chapter was the end
	G.state.chapter_done = true
	G.delete_all_saves()
	G.save_point("chapter")
	main.show_title()
	await _wait(1.0)
	main._continue()
	await _wait(2.5)
	n = 0
	while n < 3000 and (main.game == null or not is_instance_valid(main.game) or main.game.busy or main.game.hud.has_dialog()):
		tester._press_dialogs(main.game)
		await get_tree().process_frame
		n += 1
	ok("the old last save goes on into the next chapter", main.game != null and is_instance_valid(main.game) and int(G.state.day) == last + 1 and not bool(G.state.chapter_done))
	print("CHAPTER %d " % which, "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
