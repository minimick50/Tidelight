extends SceneTree
# Writes every imported model into build/split/Tidelight_models.pck and Tidelight_models2.pck, for the split copy of the
# game. GitHub refuses files over 100 MB, so the home island and everything made for chapter 2 go in the second one.
#   godot --headless --path . -s res://scripts/test/packmodels.gd
const SECOND := ["island", "lvl_heron", "lvl_cove", "skipper", "buoy", "stalker", "wreckback", "raider", "captain", "rowboat", "brig", "flagship", "firepot",
	"mortar_1", "mortar_2", "mortar_3", "net_1", "net_2", "net_3", "anchor_shot", "net_ball", "net_drape", "master_flag", "ware_buckets", "ware_anchors",
	"navigator", "carto_hut", "wild_otter", "wild_tideeel", "it_cage"]

func _init() -> void:
	var packs := [PCKPacker.new(), PCKPacker.new()]
	packs[0].pck_start("res://build/split/Tidelight_models.pck")
	packs[1].pck_start("res://build/split/Tidelight_models2.pck")
	var n := [0, 0]
	for f in DirAccess.get_files_at("res://models"):
		if not f.ends_with(".import"):
			continue
		var i := 1 if f.get_slice(".", 0) in SECOND else 0
		var c := ConfigFile.new()
		c.load("res://models/" + f)
		packs[i].add_file("res://models/" + f, "res://models/" + f)
		for d in c.get_value("deps", "dest_files", []):
			packs[i].add_file(d, d)
			n[i] += 1
	for p in packs:
		p.flush()
	print("packed ", n[0], " and ", n[1])
	quit()
