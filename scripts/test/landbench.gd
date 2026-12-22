extends Node3D
# The land bench: just an island's ground, sea, plants and set pieces under the game's sky, for quick looks.
#   godot --path . res://scripts/test/landbench.tscn -- "--land=reef;tide=low;cam=-15,5,24;snap=name;night;snap=name2"
# Steps: tide=low|high|<metres>  day  dusk  night  cam=x,z,dist  noflora  nosea  lights=n (lanterns round the middle)  snap=name
# Pictures go to $SHOT_DIR.

var cam: Camera3D
var sky: Dictionary
var sea: Sea
var home: World
var steps: PackedStringArray = []

func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	var spec := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--land="):
			spec = a.substr(7)
	steps = spec.split(";", false)
	var id := steps[0]
	steps.remove_at(0)
	if id == "home":
		# the whole home world, with every zone open, but no people, towers or menus
		home = World.new()
		add_child(home)
		home.build()
		home.set_zones_open([0, 1, 2, 3, 4], true)
		home.set_daylight(0.0, 0.0)
		sea = home.sea
	else:
		sky = World.make_sky(self)
		World.sky_light(sky, 0.0, 0.0)
		add_child(ModelLib.make("lvl_" + id))
		if not "nosea" in steps:
			sea = Sea.new()
			add_child(sea)
			sea.setup("lvl_" + id, Expedition.SEA_COLOURS.get(Levels.DEFS[id].palette, {}))
		if not "noflora" in steps:
			var fl := Flora.new()
			add_child(fl)
			fl.grow("lvl_" + id)
	cam = Camera3D.new()
	cam.fov = 34.0
	cam.near = 0.3
	cam.far = 400.0
	cam.rotation_degrees = Vector3(Cam3D.PITCH, 0, 0)
	add_child(cam)
	cam.current = true
	_tide(World.LOW_TIDE)
	_look(0, 0, 50)
	_run()

func _light(n: float, d: float) -> void:
	if home:
		home.set_daylight(n, d)
	else:
		World.sky_light(sky, n, d)

func _tide(y: float) -> void:
	if home:
		home.set_tide(y, true)
		return
	RenderingServer.global_shader_parameter_set("g_tide", y)
	if sea:
		sea.set_level(y)

func _look(x: float, z: float, d: float) -> void:
	cam.position = Vector3(x, 1.0, z) + Vector3(0, sin(deg_to_rad(-Cam3D.PITCH)), cos(deg_to_rad(-Cam3D.PITCH))) * d

func _run() -> void:
	var out := OS.get_environment("SHOT_DIR").trim_suffix("/") + "/"
	for s in steps:
		var kv := s.split("=", true, 1)
		var v := kv[1] if kv.size() > 1 else ""
		match kv[0]:
			"tide":
				_tide(World.LOW_TIDE if v == "low" else (World.HIGH_TIDE if v == "high" else float(v)))
			"day":
				_light(0.0, 0.0)
			"dusk":
				_light(0.0, 1.0)
			"night":
				_light(1.0, 0.0)
			"cam":
				var c := v.split_floats(",")
				_look(c[0], c[1], c[2])
			"lights":
				for k in int(v):
					var l := OmniLight3D.new()
					l.light_color = Color(1.0, 0.72, 0.42)
					l.light_energy = 2.2
					l.omni_range = 7.0
					l.position = Vector3(cos(TAU * k / int(v)) * 7.0, 3.0, sin(TAU * k / int(v)) * 5.0)
					add_child(l)
			"set":
				# set=sun:2.0,amb:0.5,tone:aces,white:6,exp:1,fog:0.001,sat:1.1,con:1.1,ssao:2,skyk:0.5
				for q in v.split(","):
					_tune(q.get_slice(":", 0), q.get_slice(":", 1))
			"seaset":
				# seaset=deep:0.01/0.2/0.3,mid:...
				for q in v.split(","):
					var a := q.get_slice(":", 1).split_floats("/")
					sea.mat.set_shader_parameter(q.get_slice(":", 0), Color(a[0], a[1], a[2]) if a.size() == 3 else a[0])
			"snap":
				await get_tree().process_frame
				await get_tree().process_frame
				RenderingServer.force_draw(false)
				RenderingServer.force_draw(false)
				get_viewport().get_texture().get_image().save_png(out + v + ".png")
				print("snap ", v, " ", Time.get_ticks_msec() * 0.001)
	get_tree().quit()

func _tune(k: String, v: String) -> void:
	var e: Environment = home.env if home else sky.env
	var su: DirectionalLight3D = home.sun if home else sky.sun
	var mo: DirectionalLight3D = home.moon if home else sky.moon
	match k:
		"sun": su.light_energy = float(v)
		"moon": mo.light_energy = float(v)
		"sunpitch": su.rotation_degrees.x = float(v)
		"sunyaw": su.rotation_degrees.y = float(v)
		"suncol":
			var a := v.split_floats("/")
			su.light_color = Color(a[0], a[1], a[2])
		"amb": e.ambient_light_energy = float(v)
		"ambcol":
			var a := v.split_floats("/")
			e.ambient_light_color = Color(a[0], a[1], a[2])
		"skyk": e.ambient_light_sky_contribution = float(v)
		"tone": e.tonemap_mode = {"linear": 0, "reinhard": 1, "filmic": 2, "aces": 3, "agx": 4}[v]
		"white": e.tonemap_white = float(v)
		"exp": e.tonemap_exposure = float(v)
		"fog": e.fog_density = float(v)
		"sat": e.adjustment_saturation = float(v)
		"con": e.adjustment_contrast = float(v)
		"bri": e.adjustment_brightness = float(v)
		"ssao": e.ssao_intensity = float(v)
		"ssaor": e.ssao_radius = float(v)
		"glow": e.glow_intensity = float(v)
