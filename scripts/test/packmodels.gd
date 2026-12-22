extends SceneTree
# Writes every imported model into build/split/Tidelight_models.pck, for the split copy of the game.
#   godot --headless --path . -s res://scripts/test/packmodels.gd
func _init() -> void:
	var pk := PCKPacker.new()
	pk.pck_start("res://build/split/Tidelight_models.pck")
	var n := 0
	for f in DirAccess.get_files_at("res://models"):
		if not f.ends_with(".import"):
			continue
		var c := ConfigFile.new()
		c.load("res://models/" + f)
		pk.add_file("res://models/" + f, "res://models/" + f)
		for d in c.get_value("deps", "dest_files", []):
			pk.add_file(d, d)
			n += 1
	pk.flush()
	print("packed ", n)
	quit()
