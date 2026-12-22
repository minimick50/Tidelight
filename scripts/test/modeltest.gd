extends Node3D
# res://scripts/test/modeltest.tscn -- --model-test=a,b,c[;night][;dist=N][;anim=walk][;t=0.3]
# Shows Blender models in a row from the game's camera angle and saves res://shots/model.png

var names: PackedStringArray = []
var night := false
var dist := 9.0
var anim := ""
var at := 0.3
var out := "model"
var pitch := -46.0
var frame := 0

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--model-test="):
			var parts := a.substr(13).split(";")
			names = parts[0].split(",")
			for p in parts.slice(1):
				var kv := p.split("=", true, 1)
				match kv[0]:
					"night": night = true
					"dist": dist = float(kv[1])
					"anim": anim = kv[1]
					"t": at = float(kv[1])
					"out": out = kv[1]
					"pitch": pitch = float(kv[1])
	RenderingServer.global_shader_parameter_set("g_night", 1.0 if night else 0.0)
	RenderingServer.global_shader_parameter_set("g_dusk", 0.0)
	var env := Environment.new()
	var sky := Sky.new()
	var psm := ProceduralSkyMaterial.new()
	psm.sky_top_color = Color(0.35, 0.55, 0.75) if not night else Color(0.02, 0.04, 0.08)
	psm.sky_horizon_color = Color(0.7, 0.8, 0.85) if not night else Color(0.05, 0.08, 0.14)
	psm.ground_bottom_color = psm.sky_horizon_color
	psm.ground_horizon_color = psm.sky_horizon_color
	sky.sky_material = psm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 1.0 if not night else 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.ssao_enabled = false
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -35, 0)
	sun.light_energy = 1.5 if not night else 0.25
	sun.light_color = Color(1.0, 0.95, 0.86) if not night else Color(0.5, 0.6, 0.9)
	sun.shadow_enabled = true
	add_child(sun)
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60)
	ground.mesh = pm
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.12, 0.42, 0.44)
	gm.roughness = 0.4
	ground.material_override = gm
	add_child(ground)
	var models := []
	var widths := []
	var tot := 0.0
	var hmax := 0.0
	for nm in names:
		var m := ModelLib.make(nm)
		add_child(m)
		var bb := _aabb(m)
		models.append([m, bb])
		widths.append(bb.size.x)
		tot += bb.size.x + 0.4
		hmax = maxf(hmax, bb.size.y)
		if anim != "":
			for ap in m.find_children("*", "AnimationPlayer", true, false):
				var p: AnimationPlayer = ap
				if p.has_animation(anim):
					p.play(anim)
					p.seek(at * p.get_animation(anim).length, true)
					p.pause()
	var x := -tot * 0.5
	for e in models:
		var bb: AABB = e[1]
		e[0].position = Vector3(x - bb.position.x + 0.2, 0, 0)
		x += bb.size.x + 0.4
	var cam := Camera3D.new()
	cam.fov = 34
	cam.rotation_degrees = Vector3(pitch, 0, 0)
	var tgt := Vector3(0, hmax * 0.45, 0)
	var fit := maxf(tot / 1.75, hmax * 1.1) / (2.0 * tan(deg_to_rad(17.0)))
	cam.position = tgt + cam.basis.z * (fit * 1.1 + 1.0) * dist / 9.0
	add_child(cam)
	cam.make_current()

func _aabb(n: Node) -> AABB:
	var bb := AABB()
	var first := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi
		var t: Transform3D = (n as Node3D).global_transform.affine_inverse() * m.global_transform
		var b: AABB = t * m.get_aabb()
		bb = b if first else bb.merge(b)
		first = false
	return bb

func _process(_d: float) -> void:
	frame += 1
	if frame == 8:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://shots"))
		get_viewport().get_texture().get_image().save_png("res://shots/%s.png" % out)
		get_tree().quit()
