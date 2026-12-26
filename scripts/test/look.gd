extends Node3D
# The look bench: models under the game's own sky, sun and camera angle, at a real game scale.
#   godot --path . res://scripts/test/look.tscn -- "--look=a,b,c;ppm=60;bg=moss;out=name"
# ppm = pixels per metre (the game shows 24 zoomed out, 45 on trips, 80 up close)
# fit = all in one row, as big as the picture allows
# n=5 copies of each, turned at random; cluster = scatter them all together; bg=moss|rock|sand|water|stone
# unit = people and creatures as the game lights them (with their rim of light); corrupt = an enemy at night
# night, dusk, anim=walk;t=0.3, pitch=-46, yaw=30 (turn the models), gap=0.4, up=0 (lift them), aim=0.35 (how far up them to look),
# lod=6 (the simpler versions for a distance, six times sooner than in the game, to see close up what they look like)
# The picture goes to $SHOT_DIR/<out>.png, or res://shots when that is not set.

const BG := {"moss": Color(0.33, 0.31, 0.11), "rock": Color(0.24, 0.26, 0.29), "sand": Color(0.62, 0.51, 0.36),
	"water": Color(0.03, 0.27, 0.32), "stone": Color(0.52, 0.41, 0.31)}
var o := {"ppm": 60.0, "bg": "moss", "out": "look", "n": 1, "t": 0.3, "pitch": -46.0, "yaw": 0.0, "gap": 0.4, "up": 0.0, "aim": 0.35, "lod": 0.0, "anim": ""}
var names: PackedStringArray = []
var flags: Array = []
var frame := 0

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--look="):
			var parts := a.substr(7).split(";")
			names = parts[0].split(",")
			for p in parts.slice(1):
				var kv := p.split("=", true, 1)
				if kv.size() == 1:
					flags.append(kv[0])
				elif o.has(kv[0]) and not (o[kv[0]] is String):
					o[kv[0]] = float(kv[1])
				else:
					o[kv[0]] = kv[1]
	var s := World.make_sky(self)
	World.sky_light(s, 1.0 if "night" in flags else 0.0, 1.0 if "dusk" in flags else 0.0)
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(120, 120)
	ground.mesh = pm
	var gm := StandardMaterial3D.new()
	gm.albedo_color = BG.get(o.bg, BG.moss)
	gm.roughness = 0.9
	ground.material_override = gm
	add_child(ground)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var list: Array = []
	for nm in names:
		for k in int(o.n):
			var m := ModelLib.make(nm)
			add_child(m)
			m.rotation_degrees.y = float(o.yaw) + (rng.randf() * 360.0 if int(o.n) > 1 else 0.0)
			if "unit" in flags or "corrupt" in flags:
				ModelLib.set_all(m, "rim", 1.0)
			if "corrupt" in flags:
				ModelLib.set_all(m, "corrupt", 1.0)
			if String(o.anim) != "":
				for ap in m.find_children("*", "AnimationPlayer", true, false):
					var p: AnimationPlayer = ap
					if p.has_animation(o.anim):
						p.play(o.anim)
						p.seek(float(o.t) * p.get_animation(o.anim).length, true)
						p.pause()
			list.append([m, _aabb(m)])
	if "cluster" in flags:
		var r := 0.0
		for e in list:
			r += maxf(e[1].size.x, e[1].size.z) * maxf(e[1].size.x, e[1].size.z)
		r = sqrt(r) * 0.62
		for e in list:
			var q := Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * r
			e[0].position = Vector3(q.x, float(o.up), q.y)
	else:
		# rows that fit the picture
		if "fit" in flags:
			var all := 0.0
			var tall := 0.0
			for e in list:
				all += e[1].size.x + float(o.gap)
				tall = maxf(tall, e[1].size.y * cos(deg_to_rad(float(o.pitch))) - e[1].size.z * sin(deg_to_rad(float(o.pitch))))
			o.ppm = minf(1500.0 / all, 760.0 / tall)
		var wide := INF if "fit" in flags else 1560.0 / float(o.ppm)
		var x := 0.0
		var z := 0.0
		var deep := 0.0
		var rows: Array = [[]]
		for e in list:
			var bb: AABB = e[1]
			if x > 0.0 and x + bb.size.x > wide:
				rows.append([])
				x = 0.0
			rows[-1].append(e)
			x += bb.size.x + float(o.gap)
		for row in rows:
			var w := 0.0
			var d := 0.0
			for e in row:
				w += e[1].size.x + float(o.gap)
				d = maxf(d, e[1].size.z + e[1].size.y * 0.9)
			x = -w * 0.5
			for e in row:
				var bb: AABB = e[1]
				e[0].position = Vector3(x - bb.position.x + float(o.gap) * 0.5, float(o.up), z)
				x += bb.size.x + float(o.gap)
			z += d + float(o.gap)
			deep = z
		if rows.size() > 1:
			for e in list:
				e[0].position.z -= deep * 0.5 - float(o.gap)
	var cam := Camera3D.new()
	cam.fov = 34
	cam.near = 0.2
	cam.far = 600
	cam.rotation_degrees = Vector3(float(o.pitch), 0, 0)
	add_child(cam)
	var dist := 900.0 / (2.0 * tan(deg_to_rad(17.0)) * float(o.ppm))
	var top := 0.0
	for e in list:
		top = maxf(top, e[1].size.y)
	cam.position = Vector3(0, float(o.up) + top * float(o.aim), 0) + cam.basis.z * dist
	cam.make_current()
	if o.lod > 0.0:
		get_viewport().mesh_lod_threshold = o.lod

func _aabb(n: Node) -> AABB:
	var bb := AABB()
	var first := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi
		var xf := Transform3D(m.transform)
		var p := m.get_parent()
		while p != n and p is Node3D:
			xf = (p as Node3D).transform * xf
			p = p.get_parent()
		var b: AABB = Transform3D(Basis((n as Node3D).basis), Vector3.ZERO) * (xf * m.get_aabb())
		bb = b if first else bb.merge(b)
		first = false
	return bb

func _process(_d: float) -> void:
	frame += 1
	if frame == 10:
		var dir := OS.get_environment("SHOT_DIR")
		if dir == "":
			dir = ProjectSettings.globalize_path("res://shots")
		DirAccess.make_dir_recursive_absolute(dir)
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, o.out])
		get_tree().quit()
