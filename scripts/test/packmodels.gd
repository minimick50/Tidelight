extends SceneTree
# Writes every model into build/split/Tidelight_models.pck. GitHub refuses files over 100 MB, so they are not in the main pack.
# The tests go in build/Tidelight_tests.pck, which is only for trying out a build and is never given to players.
#   godot --headless --path . -s res://scripts/test/packmodels.gd

func _init() -> void:
	var p := PCKPacker.new()
	p.pck_start("res://build/split/Tidelight_models.pck")
	var n := 0
	for f in DirAccess.get_files_at("res://models"):
		if f.ends_with(".scn"):
			p.add_file("res://models/" + f, "res://models/" + f)
			n += 1
	p.flush()
	print("packed ", n, " models, ", snappedf(FileAccess.open("res://build/split/Tidelight_models.pck", FileAccess.READ).get_length() / 1e6, 0.1), " MB")
	var q := PCKPacker.new()
	q.pck_start("res://build/Tidelight_tests.pck")
	for f in DirAccess.get_files_at("res://scripts/test"):
		q.add_file("res://scripts/test/" + f, "res://scripts/test/" + f)
	q.flush()
	quit()
