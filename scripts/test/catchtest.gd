extends Node
# Fishes for the whole story, a few thousand times: every kind must bite some day, the prizes must come, and every drawing must be one that can be read.
#   godot --headless --path . -- "--test-catch"          with SHOT_DIR set it also leaves a sheet with all of them, catch.png
var bad := 0
func ok(yes: bool, what: String) -> void:
	print("   ", "ok   " if yes else "FAIL ", what)
	bad += 0 if yes else 1

func run() -> void:
	G.start_new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var first := {}
	var n := 0
	var earned := 0
	var prizes: Array = []
	for d in range(1, 121):
		G.state.day = d
		for i in G.casts_per_day():
			# a middling angler: two out of three come in, and one of those was clean
			if rng.randf() < 0.33:
				continue
			var c := Catch.land(rng, rng.randf() < 0.33)
			n += 1
			earned += int(c.brass)
			if c.fresh:
				first[c.id] = d
			if c.prize != "":
				prizes.append([d, Catch.kinds()])
			if int(c.cm) < int(Catch.FISH[c.id].size[0]) or int(c.cm) > int(Catch.FISH[c.id].size[1]):
				ok(false, "%s of %d cm" % [c.id, c.cm])
			if int(Catch.FISH[c.id].from) > d:
				ok(false, "%s on day %d" % [c.id, d])
	print("   %d fish in 120 days, %d brass, %d kinds: %s" % [n, earned, Catch.kinds(), first])
	print("   prizes on days ", prizes)
	ok(Catch.kinds() >= 18, "most kinds turn up without trying")
	for i in 4000:
		G.state.day = 100 + i % 21
		Catch.land(rng, false)
	ok(Catch.kinds() == Catch.FISH.size(), "every kind can be caught: %d of %d" % [Catch.kinds(), Catch.FISH.size()])
	ok(Catch.casts() == 2 and Catch.light() == 4, "and the prizes are there for good")
	var sheet := Image.create(4 * 384, 6 * 230, false, Image.FORMAT_RGBA8)
	sheet.fill(Color(0.90, 0.82, 0.65))
	var k := 0
	for id in Catch.FISH:
		var img: Image = Catch.drawing(id, 380.0).get_image()
		ok(img != null and img.get_width() > 100 and img.get_used_rect().size.x > 150, "a drawing of " + str(Catch.FISH[id].name))
		img.clear_mipmaps()
		img.convert(Image.FORMAT_RGBA8)
		sheet.blend_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i((k % 4) * 384, (k / 4) * 230))
		k += 1
	if OS.has_environment("SHOT_DIR"):
		sheet.save_png(OS.get_environment("SHOT_DIR") + "/catch.png")
	print("CATCH ", "ALL GOOD" if bad == 0 else "FAILURES %d" % bad)
