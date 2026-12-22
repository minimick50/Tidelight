extends Node
# Which part of the picture costs what: the same frame with one thing left out at a time, timed on the graphics driver.
# With no graphics card the driver is software, so the milliseconds are large; compare them with each other.
#   godot --path . -- "--test-cost=night=18"      (steps as in shooter.gd)
# WARM is how long to wait first, in milliseconds. Comparing two versions on a machine with no graphics card needs WARM=150000 for both:
# until every shader is built the numbers mean nothing. BRIEF=1 stops after the first number.
var main

# the quickest of a few frames: the slower ones had something else going on
func _time(frames := 4) -> float:
	var vp := get_viewport().get_viewport_rid()
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var best := 1e9
	for i in frames:
		await RenderingServer.frame_post_draw
		best = minf(best, RenderingServer.viewport_get_measured_render_time_gpu(vp))
	return best

func _all(cls: String, want := func(_n): return true) -> Array:
	return main.find_children("*", cls, true, false).filter(func(n): return (n.visible if n is CanvasLayer else n.is_visible_in_tree()) and want.call(n))

func _is_land(n: Node) -> bool:
	return str(n.name).begins_with("rock") or str(n.name).begins_with("ground")

func run(m, spec: String) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	await sh.run(main, spec)
	get_viewport().disable_3d = false
	RenderingServer.render_loop_enabled = true
	get_tree().paused = true
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	# the first frames use slower stand-in shaders while the real ones are built
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(OS.get_environment("WARM") if OS.get_environment("WARM") != "" else "25000"):
		await RenderingServer.frame_post_draw
	var env: Environment = Gfx.env
	var suns := _all("DirectionalLight3D")
	var hide := {
		"everything": [],
		"plants": _all("MultiMeshInstance3D"), "clouds": _all("MeshInstance3D", func(n): return n.material_override is ShaderMaterial and n.material_override.shader.resource_path.ends_with("cloud3d.gdshader")),
		"sea": _all("Sea"), "small lights": _all("OmniLight3D"), "land": _all("MeshInstance3D", _is_land), "pages": _all("CanvasLayer"),
		"other models": _all("MeshInstance3D", func(n): return n.mesh and ".scn" in n.mesh.resource_path and not _is_land(n)),
	}
	var base := await _time(6)
	print("COST %s: everything  %.0f ms" % [spec, base])
	if OS.get_environment("BRIEF") != "":
		return
	for k in hide:
		for n in hide[k]:
			n.visible = false
		var q := await _time()
		for n in hide[k]:
			n.visible = true
		print("   without %-14s %4d things  saves %4.0f ms" % [k, hide[k].size(), base - q])
	for l in suns:
		l.shadow_enabled = false
	print("   without shadows                     saves %4.0f ms" % (base - await _time(6)))
	for l in suns:
		l.shadow_enabled = true
	print("   everything again   %.0f ms" % await _time())
