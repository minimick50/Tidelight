extends Node
# Every day, night and island has its music, every creature has a voice, every voice is a sound that is there, and on a real night they are heard, but not all at once.
#   godot --headless --path . -- --test-voices=9,37
var main
func run(m) -> void:
	main = m
	var bad := 0
	for k in G.ENEMIES:
		if not Voices.SAY.has(k):
			print("   FAIL no voice for ", k)
			bad += 1
	for k in Voices.SAY:
		if not G.ENEMIES.has(k) or Audio._load("sfx_%s.ogg" % Voices.SAY[k][0]) == null:
			print("   FAIL ", k, " ", Voices.SAY[k])
			bad += 1
	var tunes := {}
	for d in range(1, 200):
		for tune in [Game.home_music(d), Game.night_music(d)]:
			tunes[tune] = true
	for lid in Levels.DEFS:
		tunes[Looks.tune(lid)] = true
	for tune in tunes:
		if Audio._load("music_%s.ogg" % tune) == null:
			print("   FAIL no music ", tune)
			bad += 1
	print("   music: ", tunes.keys())
	print("   mornings: ", range(1, 24).map(func(d): return Game.home_music(d)))
	var sh = load("res://scripts/test/shooter.gd").new()
	sh.main = main
	add_child(sh)
	var nights: Array = [9, 37, 58, 88, 93, 105]
	for arg in OS.get_cmdline_user_args():
		if str(arg).begins_with("--test-voices="):
			nights = Array(str(arg).substr(14).split(",")).map(func(x): return int(x))
	for d in nights:
		await sh._home(d, true)
		await sh._start_night()
		var g = main.game
		var v: Voices = g.dir.voices
		Engine.time_scale = 6.0
		var n := 0
		var told := {}
		while v.t < 60.0 and n < 6000:
			await get_tree().process_frame
			n += 1
			for k in v.heard:
				told[k] = true
		Engine.time_scale = 1.0
		print("   night %d: %.0f seconds, heard %s" % [d, v.t, told.keys()])
		if told.is_empty():
			bad += 1
			print("   FAIL nobody made a sound")
	print("VOICES ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
