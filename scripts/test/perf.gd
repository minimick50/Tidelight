extends Node
# What a frame costs: things drawn, triangles, lights, and the time the scripts take.
#   godot --path . -- "--test-perf"        and "--test-perf=4" for chapter 4, or its own list: "--test-perf=isle=reef,20|isle=abbey,105" (steps as in shooter.gd)
var main

func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _count(n: Node, d: Dictionary) -> void:
	var c := n.get_class()
	d[c] = int(d.get(c, 0)) + 1
	if n is Light3D and n.is_visible_in_tree():
		d["lights on"] = int(d.get("lights on", 0)) + 1
		if n.shadow_enabled:
			d["lights with shadows"] = int(d.get("lights with shadows", 0)) + 1
	for k in n.get_children():
		_count(k, d)

func report(t: String) -> void:
	for i in 3:
		await RenderingServer.frame_post_draw
	var vp := get_viewport().get_viewport_rid()
	var out := []
	for ty in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]:
		for inf in [RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME]:
			out.append(RenderingServer.viewport_get_render_info(vp, ty, inf))
	print("%s: seen objects %d, triangles %.2fM, draws %d | shadows objects %d, triangles %.2fM, draws %d | textures %d MB, buffers %d MB" % ([t] + [out[0], out[1] / 1e6, out[2], out[3], out[4] / 1e6, out[5],
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576]))
	var ph := 0.0
	for i in 5:
		await get_tree().process_frame
		ph += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
	print("   scripts: nodes ", Performance.get_monitor(Performance.OBJECT_NODE_COUNT), " physics ms ", snappedf(ph * 200.0, 0.1))
	var d := {}
	_count(main, d)
	var top := d.keys()
	top.sort_custom(func(a, b): return d[a] > d[b])
	print("   ", top.slice(0, 14).map(func(k): return "%s %d" % [k, d[k]]))

func run(m, late := false, own := PackedStringArray()) -> void:
	main = m
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	sh.main = main
	for mode in Array(own) if not own.is_empty() else ["home=1,none", "night=18", "night=40;spawn=flagship,channel,28;spawn=brig,channel,14;spawn=rowboat,landing,24;spawn=wreckback,road,10;spawn=stalker,road,6;spawn=buoy,road,14;spawn=skipper,landing,20;spawn=raider,landing,42;wait=1;cam=home", "home=60", "night=60;spawn=hollow,gale,30;spawn=ragwing,west,12;spawn=saltback,gale,22;spawn=mistbuoy,gale,24;spawn=crab,gale,23;spawn=stormwing,road,0;spawn=stormwing,road,0;spawn=graveeel,swell,50;spawn=squid,sea,0", "isle=kites,45", "isle=stormhead,52"] if not late else ["home=80", "night=75;spawn=strider,wade,30;spawn=ramhead,north,20;spawn=glassback,road,20;spawn=splinter,road,18;spawn=suit,landing,60;spawn=kelpwife,road,24;spawn=tern,one,0;spawn=tern,one,0;spawn=crab,west,20",
			"night=80;spawn=firstkeeper,wade,40;spawn=glassback,north,14;spawn=suit,landing,60;spawn=crab,road,20;spawn=tern,one,0", "isle=town,64", "isle=stair,72"]:
		await sh.run(main, mode)
		get_viewport().disable_3d = false
		RenderingServer.render_loop_enabled = true
		await report(mode)
