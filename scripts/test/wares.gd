extends Node3D
# Takes the pictures of the trader's wares from their models, with nothing behind them:
#   godot --path . res://scripts/test/wares.tscn      (writes art/sprites/ware_*.png and deco_*.png)
const LIST := ["ware_oil", "ware_tank", "ware_shell", "ware_rack", "ware_heads", "ware_rope", "ware_glass", "ware_shutters", "ware_chart", "ware_bait", "ware_rumour", "ware_fittings",
	"deco_lanterns", "deco_flowers", "deco_bunting"]

func _ready() -> void:
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		print("ERROR: these pictures need Vulkan: export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json")
		get_tree().quit(1)
		return
	var sv := SubViewport.new()
	sv.size = Vector2i(512, 512)
	sv.transparent_bg = true
	sv.own_world_3d = true
	sv.msaa_3d = Viewport.MSAA_8X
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
	for n in LIST:
		var m := ModelLib.make(n)
		m.rotation_degrees.y = -22.0 if n in ["ware_tank", "ware_rack", "ware_shell"] else 0.0
		sv.add_child(m)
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
		var k := 230.0 / maxf(used.size.x, used.size.y)
		img.resize(int(used.size.x * k), int(used.size.y * k), Image.INTERPOLATE_LANCZOS)
		img.save_png("res://art/sprites/%s.png" % n)
		m.queue_free()
		await get_tree().process_frame
	get_tree().quit()
