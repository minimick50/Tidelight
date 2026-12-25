extends SceneTree
# Writes the models into build/split: the islands that can be visited in Tidelight_islands.pck, everything else and a few of the islands in
# Tidelight_models.pck, so that the two come out about the same size. The paintings and the drawings of the sketchbook go in Tidelight_pictures.pck.
# GitHub refuses files over 100 MB, so none of them is in the main pack (export_presets.cfg leaves them out).
# The tests go in build/Tidelight_tests.pck, which is only for trying out a build and is never given to players.
#   godot --headless --path . -s res://scripts/test/packmodels.gd

func _init() -> void:
	var size := {}
	for f in DirAccess.get_files_at("res://models"):
		if f.ends_with(".scn"):
			size[f] = FileAccess.open("res://models/" + f, FileAccess.READ).get_length()
	var all := 0
	for f in size:
		all += size[f]
	var first: Array = size.keys().filter(func(f): return not f.begins_with("lvl_"))
	var second: Array = size.keys().filter(func(f): return f.begins_with("lvl_"))
	var so_far := 0
	for f in first:
		so_far += size[f]
	while not second.is_empty() and so_far + size[second[0]] < all / 2:
		so_far += size[second[0]]
		first.append(second.pop_front())
	for q in [["Tidelight_models", first], ["Tidelight_islands", second]]:
		var p := PCKPacker.new()
		p.pck_start("res://build/split/%s.pck" % q[0])
		for f in q[1]:
			p.add_file("res://models/" + f, "res://models/" + f)
		p.flush()
		print("packed ", q[1].size(), " models, ", snappedf(FileAccess.open("res://build/split/%s.pck" % q[0], FileAccess.READ).get_length() / 1e6, 0.1), " MB")
	var a := PCKPacker.new()
	var n := 0
	a.pck_start("res://build/split/Tidelight_pictures.pck")
	for dir in ["res://art/scenes/", "res://art/sketch/"]:
		for f in DirAccess.get_files_at(dir):
			if f.get_extension() in ["jpg", "webp"]:
				a.add_file(dir + f, dir + f)
				n += 1
	a.flush()
	print("packed ", n, " pictures, ", snappedf(FileAccess.open("res://build/split/Tidelight_pictures.pck", FileAccess.READ).get_length() / 1e6, 0.1), " MB")
	var t := PCKPacker.new()
	t.pck_start("res://build/Tidelight_tests.pck")
	for f in DirAccess.get_files_at("res://scripts/test"):
		t.add_file("res://scripts/test/" + f, "res://scripts/test/" + f)
	t.flush()
	quit()
