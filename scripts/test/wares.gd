extends Node3D
# Takes the pictures of the trader's wares from their models, with nothing behind them:
#   godot --path . res://scripts/test/wares.tscn      (writes art/sprites/ware_*.png and deco_*.png)
#   godot --path . res://scripts/test/wares.tscn -- --chapter2      (the creatures, defences and friends of chapter 2)
#   godot --path . res://scripts/test/wares.tscn -- --chapter3      (and of chapter 3)
#   godot --path . res://scripts/test/wares.tscn -- --chapter4      (and of chapter 4)
#   godot --path . res://scripts/test/wares.tscn -- --chapter5      (and of chapters 5 and 6)
#   godot --path . res://scripts/test/wares.tscn -- --folk          (and of the people of the islands)
#   godot --path . res://scripts/test/wares.tscn -- --towers        (and of the defences that came later)
#   ... -- --only=mortar_1,net_1                                    (just these)
# A creature's picture is called <kind>_main; "corrupt" gives it the violet glow it has in the game.
const LIST := ["ware_oil", "ware_tank", "ware_shell", "ware_rack", "ware_heads", "ware_rope", "ware_glass", "ware_shutters", "ware_chart", "ware_bait", "ware_rumour", "ware_fittings",
	"deco_lanterns", "deco_flowers", "deco_bunting"]

const CH2 := {"skipper": "corrupt", "buoy": "corrupt", "stalker": "corrupt", "wreckback": "corrupt", "raider": "", "captain": "", "rowboat": "", "brig": "", "flagship": "",
	"mortar_1": "own", "mortar_2": "own", "mortar_3": "own", "net_1": "own", "net_2": "own", "net_3": "own", "navigator": "own", "carto_hut": "own", "wild_otter": "own", "wild_tideeel": "own"}
const CH3 := {"stormwing": "corrupt", "saltback": "corrupt", "mistbuoy": "corrupt", "ragwing": "corrupt", "graveeel": "corrupt", "squid": "corrupt", "hollow": "corrupt",
	"prism_1": "own", "prism_2": "own", "prism_3": "own", "engineer": "own", "helmcrab": "own", "wild_jelly": "own"}
const CH4 := {"ramhead": "corrupt", "glassback": "corrupt", "splinter": "corrupt", "suit": "corrupt", "tern": "corrupt", "kelpwife": "corrupt", "strider": "corrupt", "firstkeeper": "corrupt",
	"wave_1": "own", "wave_2": "own", "wave_3": "own", "sing_1": "own", "sing_2": "own", "sing_3": "own", "diver": "own", "bellguard": "own", "wild_ray": "own", "wild_angler": "own", "lighthouse_4": "own", "ware_grease": "own", "ware_muffle": "own"}
const CH5 := {"sealserpent": "late", "spikemine": "late", "jestercrab": "late", "pursebeast": "late", "pipecroc": "late", "kingfisher": "late", "bellowfish": "late", "treelobster": "late", "drillmole": "late", "waxseal": "late", "inkwell": "late", "lacemoth": "late", "wickrat": "late", "brollybat": "late", "whistlebird": "late", "cloudram": "late", "whale": "late", "puppeteer": "late", "walkingtree": "late", "organfish": "late", "serpent": "late", "moonammonite": "late", "galebird": "late", "falselight": "late", "cook": "", "raiddiver": "", "lionship": "", "liondeck": "", "steamer": "", "jumperfish": "own", "pearpuffer": "own", "glassray": "own", "tentfish": "own", "greenhouse": "own", "tackleshop": "own", "divingrig": "own", "lensworks": "own", "lenslamp": "own", "lenskit": "own"}
const FOLK := {"trader": "own", "osk": "own", "folk_harald": "own", "folk_bertram": "own", "folk_quill": "own", "folk_pym": "own", "folk_finch": "own", "folk_astronomer": "own", "folk_ilse": "own", "folk_pim": "own"}
const NEW := ["sling", "kelp", "kettle", "crane", "pots", "barrel", "fixer", "rod", "kites", "horn", "ice", "lance", "tin", "firefly", "burnglass", "clock", "thunder"]      # the defences of blender/towers3.py
const TURN := {"sealserpent": -34.0, "pipecroc": -34.0, "whale": -40.0, "serpent": -52.0, "organfish": -44.0, "walkingtree": -8.0, "puppeteer": -12.0, "falselight": -14.0, "lionship": -36.0, "liondeck": -38.0, "steamer": -26.0, "moonammonite": -16.0, "galebird": -20.0, "drillmole": -28.0, "pursebeast": -24.0, "treelobster": -24.0, "jumperfish": -48.0, "tentfish": -34.0, "glassray": -30.0, "pearpuffer": -26.0, "greenhouse": 14.0, "tackleshop": -12.0, "divingrig": -12.0, "lensworks": -12.0, "lenslamp": -24.0, "lenskit": -18.0,
	"ramhead": -30.0, "glassback": 24.0, "splinter": 20.0, "suit": 18.0, "tern": 30.0, "kelpwife": 16.0, "strider": 20.0, "firstkeeper": 14.0, "wave_1": 26.0, "wave_2": 26.0, "wave_3": 26.0,
	"diver": -14.0, "bellguard": 22.0, "wild_ray": 24.0, "wild_angler": 26.0, "lighthouse_4": 0.0, "stormwing": 26.0, "saltback": 24.0, "mistbuoy": 24.0, "ragwing": 24.0, "graveeel": -42.0, "squid": 16.0, "hollow": 20.0, "prism_1": 18.0, "prism_2": 18.0, "prism_3": 18.0, "engineer": 14.0, "helmcrab": 22.0,
	"brig": -28.0, "flagship": -28.0, "rowboat": -28.0, "wreckback": 32.0, "stalker": 12.0, "skipper": 24.0, "buoy": 24.0, "raider": 14.0, "captain": 14.0, "navigator": 12.0, "carto_hut": -14.0, "wild_otter": -32.0, "wild_tideeel": -50.0}

func _ready() -> void:
	var list: Array = LIST
	if "--chapter2" in OS.get_cmdline_user_args():
		list = CH2.keys()
	elif "--chapter3" in OS.get_cmdline_user_args():
		list = CH3.keys()
	elif "--chapter4" in OS.get_cmdline_user_args():
		list = CH4.keys()
	elif "--chapter5" in OS.get_cmdline_user_args():
		list = CH5.keys()
	elif "--folk" in OS.get_cmdline_user_args():
		list = FOLK.keys()
	var kinds := CH2.merged(CH3).merged(CH4).merged(CH5).merged(FOLK)
	if "--towers" in OS.get_cmdline_user_args():
		list = []
		for k in NEW:
			for l in 3:
				list.append("%s_%d" % [k, l + 1])
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			list = a.substr(7).split(",")
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		print("ERROR: these pictures need Vulkan: export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json")
		get_tree().quit(1)
		return
	var sv := SubViewport.new()
	sv.size = Vector2i(512, 512)
	sv.transparent_bg = true
	sv.own_world_3d = true
	sv.msaa_3d = Viewport.MSAA_8X
	sv.mesh_lod_threshold = 0.0
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(sv)
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.80, 0.84, 0.90)
	e.ambient_light_energy = 0.7
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_white = 6.0
	we.environment = e
	sv.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-46, -34, 0)
	sun.light_energy = 1.6
	sun.light_color = Color(1.0, 0.94, 0.84)
	sun.shadow_enabled = true
	sv.add_child(sun)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	sv.add_child(cam)
	for n in list:
		var m := ModelLib.make(n)
		m.rotation_degrees.y = -22.0 if n in ["ware_tank", "ware_rack", "ware_shell"] else float(TURN.get(n, -20.0 if kinds.has(n) else (28.0 if n.get_slice("_", 0) in NEW else 0.0)))
		sv.add_child(m)
		if kinds.get(n, "") == "corrupt":
			ModelLib.set_all(m, "corrupt", 1.0)
		elif kinds.get(n, "") == "late":
			ModelLib.set_all(m, "corrupt", 0.15)
			for hide in ["amber_n", "amber_h", "amber_k", "lamplit"]:
				var part := m.find_child(hide, true, false)
				if part:
					(part as Node3D).visible = false
		for ap in m.find_children("*", "AnimationPlayer", true, false):
			var act := "fly" if n in ["stormwing", "ragwing", "hollow", "tern", "galebird", "brollybat", "whistlebird", "lacemoth", "kingfisher", "bellowfish"] else "idle"
			if ap.has_animation(act):
				ap.play(act)
				ap.advance(0.3)
				ap.pause()
		await get_tree().process_frame
		var bb := AABB()
		var first := true
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			var b: AABB = mi.global_transform * mi.get_aabb()
			bb = b if first else bb.merge(b)
			first = false
		var c := bb.get_center()
		cam.size = bb.size.length() * 1.1
		cam.look_at_from_position(c + Vector3(0, 2.4, 5.0), c)
		for i in 4:
			await RenderingServer.frame_post_draw
		var img := sv.get_texture().get_image()
		var used := img.get_used_rect()
		img = img.get_region(used)
		var k := (300.0 if kinds.has(n) or n.get_slice("_", 0) in NEW else 230.0) / maxf(used.size.x, used.size.y)
		img.resize(int(used.size.x * k), int(used.size.y * k), Image.INTERPOLATE_LANCZOS)
		img.save_png("res://art/sprites/%s.png" % (n + "_main" if kinds.get(n, "own") != "own" else n))
		m.queue_free()
		await get_tree().process_frame
	get_tree().quit()
