extends Node
# Sails to everybody who lives on an island, walks up to them, and goes through every page they have: the first meeting, both favours,
# not enough brass for one, a chat with something for the bag. Then Pim, at home, and the Journal's pages about them.
#   godot --headless --path . -- "--test-folk"            (or --test-folk=harald,pym)
var main
var bad := 0

func ok(yes: bool, what: String) -> void:
	print("   ", "ok   " if yes else "FAIL ", what)
	if not yes:
		bad += 1

func _pages(game) -> Array:
	return game.hud.dialog_layer.get_children().filter(func(c): return not c.is_queued_for_deletion())

func _words(n: Node) -> String:
	var out := ""
	if n is Label or n is Button:
		out += n.text + " | "
	for c in n.get_children():
		out += _words(c)
	return out

func _press(game, word: String) -> bool:
	var btns: Array = []
	get_parent()._collect(game.hud.dialog_layer, btns)
	for b in btns:
		if b.text.begins_with(word) and not b.disabled:
			b.pressed.emit()
			for i in 3:
				await get_tree().process_frame
			return true
	print("      no button '%s' on: %s" % [word, _words(game.hud.dialog_layer).left(200)])
	return false

func run(m, only := "") -> void:
	main = m
	var t = get_parent()
	var ids: Array = Folk.ORDER if only == "" else Array(only.split(","))
	for id in ids:
		var q: Dictionary = Folk.PEOPLE[id]
		print("== ", q.name)
		G.delete_all_saves()
		G.start_new()
		G.state.day = maxi(int(q.from), 1) + 1
		if q.isle != "":
			G.state.day = maxi(int(G.state.day), int(Levels.DEFS[q.isle].from_day))
		G.state.brass = 100
		G.state.glass = 0
		G.state.charts = 2
		for z in G.ZONE_REVEAL_DAY:
			if int(G.ZONE_REVEAL_DAY[z]) <= int(G.state.day) and not G.zone_open(z):
				G.state.zones.append(z)
		for k in G.TOWERS:
			G.state.unlock_seen[k] = true
		for k in G.ENEMY_UNLOCK:
			G.state.unlock_seen["e_" + k] = true
		main.start_game(false)
		await t._wait(1.0)
		while main.game == null or main.game.life == null:
			await get_tree().process_frame
		var game = main.game
		await t._settle(game, false)
		game.hud.close_dialogs()
		await t._frames(3)
		if q.isle == "":
			await _at_home(game)
			continue
		game._boat_trip(q.isle, true)
		var ex = await t._wait_expedition(game)
		if ex == null:
			ok(false, "she got there")
			continue
		# the page about the island comes up a moment after she lands
		for i in 3:
			await t._wait(0.7)
			while game.hud.has_dialog():
				t._press_dialogs(game)
				await t._frames(2)
		var it = null
		for i in ex.items:
			if i.has("folk"):
				it = i
		ok(it != null and it.folk == id, "%s is at home on %s" % [q.name, q.isle])
		if it == null:
			continue
		Engine.time_scale = 4.0
		ex.go_to(it.node.position, it)
		var n := 0
		while not game.hud.has_dialog() and n < 1500:
			await get_tree().process_frame
			n += 1
		Engine.time_scale = 1.0
		ok(game.hud.has_dialog(), "she walked up and they talked")
		if not game.hud.has_dialog():
			print("      she is at %s, they are at %s" % [ex.girl.position, it.node.position])
			continue
		ok(_words(game.hud.dialog_layer).contains(str(q.hello).left(20)), "it is the first meeting")
		ok(int(ex.bag.get("brass", 0)) == int(q.gift.get("brass", 0)) and int(ex.bag.get("glass", 0)) == int(q.gift.get("glass", 0)), "the present is in the bag")
		await _press(game, "Thank you")
		ok(not game.hud.has_dialog(), "and the page closes")
		var was := [G.light_full(), Folk.reach_k(), Folk.clean_k(), Folk.stun(), Folk.beam_k(), Folk.price_k(), Folk.post()]
		for k in q.favours.size():
			var f: Dictionary = q.favours[k]
			G.state.brass = 5
			it.cb.call(it)
			await t._frames(3)
			ok(_words(game.hud.dialog_layer).contains(str(f.name)), "they ask for %s" % f.name)
			await _press(game, "Give")
			ok(Folk.done(id) == k and game.hud.has_dialog(), "without the brass nothing happens")
			G.state.brass = 9000
			G.state.glass = 500
			await _press(game, "Give")
			ok(Folk.done(id) == k + 1 and int(G.state.brass) == 9000 - int(f.cost.get("brass", 0)) and int(G.state.glass) == 500 - int(f.cost.get("glass", 0)), "paid for, and done")
			ok(_words(game.hud.dialog_layer).contains(str(f.thanks).left(18)), "they say thank you")
			await _press(game, "Good day")
			var now := [G.light_full(), Folk.reach_k(), Folk.clean_k(), Folk.stun(), Folk.beam_k(), Folk.price_k(), Folk.post()]
			var changed := 0
			for i in was.size():
				changed += int(was[i] != now[i])
			ok(changed == 1, "exactly one thing is better for it")
			was = now
			G.state.day = int(G.state.day) + 7
		for k in q.chat.size():
			G.state.day = int(G.state.day) + 1
			it.cb.call(it)
			await t._frames(3)
			ok(_words(game.hud.dialog_layer).contains(str(q.chat[k]).left(24)), "says: %s" % str(q.chat[k]).left(50))
			await _press(game, "Good day")
		ok(not game.hud.has_dialog() and not ex.busy, "she can walk on")
	print("FOLK ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)

func _at_home(game) -> void:
	var t = get_parent()
	ok(game.pim != null and game.pim.visible, "Pim is on the plaza")
	var brass := int(G.state.brass)
	game._pim_talks()
	await t._frames(3)
	ok(_words(game.hud.dialog_layer).contains("I'm Pim!"), "she says who she is")
	ok(int(G.state.brass) == brass + 100, "and gives a present")
	await _press(game, "Thank you")
	game._pim_talks()
	await t._frames(3)
	await _press(game, "Good day")
	ok(not game.hud.has_dialog(), "and goes on with her work")
	ok(Folk.known().size() >= 1, "she has a place in the Journal")
	# every favour done: the next morning they all come to supper
	for id in Folk.ORDER:
		Folk.book()[id] = {"met": 90, "done": Folk.PEOPLE[id].favours.size(), "n": 0}
	var most := G.light_full()
	G.state.day = int(G.state.day) + 1
	var seen := false
	game.start_day(true)
	for i in 1500:
		for c in main.ui_layer.get_children():
			if c is Cutscene and not c.finished:
				seen = seen or (c.size.x > 600.0 and c.slides[0].scene == "long_table")
				c._end()
		t._press_dialogs(game)
		if not game.busy and seen:
			break
		await get_tree().process_frame
	ok(seen, "they all come to supper")
	ok(bool(G.state.get("supper", false)) and G.light_full() == most + Folk.SUPPER, "and the lamp holds more for it")
	ok(game.thanks.up.size() == 7 and game.thanks.up.ilse.visible, "and what they sent stands on Lantern Rock: %d" % game.thanks.up.size())
	game.thanks.dusk()
	await t._wait(6.0)
	ok(not game.thanks.up.ilse.visible and game.thanks.up.harald.visible, "the post boat is off before dark, the flag stays up")
	ok(Cutscene.told_by(int(G.state.day))[-1][2].any(func(q): return q[1] == "table"), "which can be seen again from the menu")
