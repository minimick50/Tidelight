extends SceneTree
# Takes the models back out of a build:  godot --headless --path . -s res://tools/unpack.gd -- <folder>/Tidelight_models.pck      (and again for Tidelight_islands.pck and Tidelight_shores.pck)

func _init() -> void:
	var from := OS.get_cmdline_user_args()[0]
	if not ProjectSettings.load_resource_pack(from):
		printerr("cannot open ", from)
		quit(1)
		return
	var n := 0
	for f in DirAccess.get_files_at("res://models"):
		if f.ends_with(".scn"):
			var o := FileAccess.open(ProjectSettings.globalize_path("res://models/" + f), FileAccess.WRITE)
			o.store_buffer(FileAccess.get_file_as_bytes("res://models/" + f))
			n += 1
	print("unpacked ", n, " models")
	quit()
