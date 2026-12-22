extends Node
# Which node draws the odd thing at a screen spot? Halves the scene until one is left: "--test-findspot=<steps>|sx|sy"
var main
func _pix(p: Vector2i) -> Color:
	for i in 2:
		await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	var c := Color(0, 0, 0)
	for dx in range(-2, 3):
		for dy in range(-2, 3):
			c += im.get_pixel(p.x + dx, p.y + dy)
	return c / 25.0

func run(m, arg: String) -> void:
	main = m
	var a := arg.split("|")
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	await sh.run(main, a[0])
	get_viewport().disable_3d = false
	RenderingServer.render_loop_enabled = true
	get_tree().paused = true
	var p := Vector2i(int(a[1]), int(a[2]))
	var base := await _pix(p)
	var list: Array = main.find_children("*", "VisualInstance3D", true, false).filter(func(n): return n.is_visible_in_tree())
	print("base ", base, " nodes ", list.size())
	for n in list:
		n.visible = false
	print("all hidden ", await _pix(p))
	get_viewport().get_texture().get_image().save_png("/tmp/claude-0/s/398655380597/scratchpad/shots/hid.png")
	for n in list:
		n.visible = true
	# one kind of thing at a time first, then one by one inside the kind that matters
	var kinds := {}
	for n in list:
		var k: String = n.get_class() + "|" + (n.material_override.shader.resource_path + n.material_override.shader.code.left(0) if n is GeometryInstance3D and n.material_override is ShaderMaterial else "-") + "|" + str(n.get_parent().name).left(12)
		if not kinds.has(k):
			kinds[k] = []
		kinds[k].append(n)
	for k in kinds:
		for n in kinds[k]:
			n.visible = false
		var c := await _pix(p)
		for n in kinds[k]:
			n.visible = true
		var d := absf(c.r - base.r) + absf(c.g - base.g) + absf(c.b - base.b)
		if d > 0.08:
			print("KIND ", k, " x", kinds[k].size(), " change ", snappedf(d, 0.01), " now ", c)
