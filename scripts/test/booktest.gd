extends Node
# Turns the Journal's pages with real clicks on the page corners, slowly and as fast as anyone can click: every click must turn one page.
#   godot --headless --path . -- "--test-book"
var main
func run(m) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	sh._state(13, true)
	G.state.journal = Flotsam.LETTERS.keys()
	await sh._begin()
	var ck = load("res://scripts/test/clicker.gd").new()
	ck.main = main
	add_child(ck)
	var bad := 0
	for gap in [0.7, 0.3, 0.12, 0.03]:
		await ck.press("Journal")
		await get_tree().create_timer(0.4, true, false, true).timeout
		var j: Journal = main.game.hud.dialog_layer.get_child(0)
		j.go_to(0)
		await get_tree().create_timer(1.0, true, false, true).timeout
		for dirn in [1, -1]:
			var n := mini(10, j.spreads() - 1)
			var was := j.spread
			var c: Control = j.corner_r if dirn > 0 else j.corner_l
			for i in n:
				await ck.click(c.get_global_transform() * (c.size * 0.5))
				await get_tree().create_timer(gap, true, false, true).timeout
			var went := j.spread - was
			if went != n * dirn:
				bad += 1
			print("gap %.2f: %d clicks turned %d pages" % [gap, n, went])
			await get_tree().create_timer(1.0, true, false, true).timeout
		j.close()
		await get_tree().create_timer(0.5, true, false, true).timeout
	print("BOOK ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
