extends Node3D
# Renders the 3D world for visual checks: --world-test=day|dusk|night[,all][,zN] e.g. night,all

var w: World
var cam: Cam3D
var frames := 0
var mode := "day"
var opts := []

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--world-test="):
			opts = a.split("=", true, 1)[1].split(",")
			mode = opts[0]
	G.start_new()
	w = World.new()
	add_child(w)
	w.build()
	w.set_zones_open([0, 1, 2, 3] if "all" in opts else [0, 1])
	cam = Cam3D.new()
	add_child(cam)
	cam.make_current()
	for o in opts:
		if o.begins_with("dist="):
			cam.dist_target = float(o.substr(5))
		if o.begins_with("x="):
			cam.target_goal.x = float(o.substr(2))
		if o.begins_with("z="):
			cam.target_goal.z = float(o.substr(2))
	cam.snap()
	match mode:
		"night":
			w.set_daylight(1.0, 0.0)
		"dusk":
			w.set_daylight(0.0, 1.0)
		_:
			w.set_daylight(0.0, 0.0)
	if "high" in opts:
		w.set_tide(World.HIGH_TIDE, true)

func _process(_d: float) -> void:
	frames += 1
	if frames == 12:
		var img := get_viewport().get_texture().get_image()
		DirAccess.make_dir_recursive_absolute("res://shots")
		img.save_png("res://shots/world_%s.png" % "_".join(opts))
		get_tree().quit()
