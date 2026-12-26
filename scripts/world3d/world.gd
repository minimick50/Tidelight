class_name World
extends Node3D
# The island world in 3D: sea, islands, roads, the lighthouse and its buildings, lamps,
# build pads, the clouds over unexplored water, day/dusk/night light and the tide.

const LOW_TIDE := -0.35
const HIGH_TIDE := 0.45

var env: Environment
var sky_mat: ProceduralSkyMaterial
var porch: OmniLight3D
var sun: DirectionalLight3D
var moon: DirectionalLight3D
var sea: Sea
var flora: Flora
var lanes := {}                 # name -> {pts: PackedVector3Array, cum, len, rule, zone, name, sea}
var pads: Array = []            # {index, pos, zone, platform, node, ring_mat, top, tower}
var zone_open := {}
var zone_nodes := {}            # zone -> Array of nodes shown when the zone opens
var clouds: Clouds
var stones: Node3D
var lanterns: Array = []        # {light, pos, zone, node}
var lighthouse: Dictionary
var cottage: Node3D
var workshop: Node3D
var flags: Array = []
var lh_level := 1
var lamp_light: OmniLight3D
var beam: MeshInstance3D
var beam_mat: ShaderMaterial
var beam_spot: SpotLight3D
var beam_angle := 0.0
var beam_to := Vector3.INF       # where somebody is pointing it by hand
var units: Node3D
var fx_root: Node3D
var land: Dictionary              # the terrain heightfield (Geo.terrain result)
var tide := LOW_TIDE
var tide_target := LOW_TIDE
var night := 0.0
var dusk := 0.0
var t := 0.0
var lights := {}                # id -> OmniLight3D (towers, flashes)
var fog := 0.0                  # sea fog on fog nights
var fog_low := 0.0             # 1 = it lies on the water and leaves the land clear (a misty morning), 0 = it is everywhere (the sea fog of a night)

func build() -> void:
	_environment()
	_sea()
	_lanes()
	_land()
	_roads()
	_plaza()
	_buildings()
	_dock()
	_west_platform()
	_golden_isle()
	_north_isle()
	_pads()
	# shore boulders are part of the Blender island
	_clouds()
	units = Node3D.new()
	add_child(units)
	fx_root = Node3D.new()
	add_child(fx_root)
	for z in MapData.ZONES:
		zone_open[z] = false
	set_tide(LOW_TIDE, true)

# ---------- environment ----------
func _environment() -> void:
	RenderingServer.global_shader_parameter_set("g_night", 0.0)
	RenderingServer.global_shader_parameter_set("g_dusk", 0.0)
	RenderingServer.global_shader_parameter_set("g_tide", LOW_TIDE)
	var s := make_sky(self)
	env = s.env
	sky_mat = s.sky
	sun = s.sun
	moon = s.moon

# how much of the sky is shut by day (Weather): the sun goes in, the light comes from everywhere and is colder
static var grey := 0.0

# the sky, sun, moon and light shared by the home island and the places the girl explores
static func make_sky(parent: Node) -> Dictionary:
	var e := Environment.new()
	var sm := ProceduralSkyMaterial.new()
	var sky := Sky.new()
	sky.sky_material = sm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_sky_contribution = 0.5
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = 0.78
	e.tonemap_white = 6.0
	e.glow_enabled = true
	e.glow_intensity = 0.7
	e.glow_bloom = 0.08
	e.glow_hdr_threshold = 1.1
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	e.ssao_enabled = true
	e.ssao_radius = 1.2
	e.ssao_intensity = 2.4
	e.fog_enabled = true
	e.fog_density = 0.0004
	e.fog_sky_affect = 0.3
	e.adjustment_enabled = true
	e.adjustment_saturation = 1.12
	e.adjustment_contrast = 1.0
	var we := WorldEnvironment.new()
	we.environment = e
	parent.add_child(we)
	var su := DirectionalLight3D.new()
	su.shadow_enabled = true
	# no hard sun disc in the sky: the water would mirror it as a pale oval
	su.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	su.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	su.directional_shadow_max_distance = 120.0
	su.rotation_degrees = Vector3(-48, -35, 0)
	parent.add_child(su)
	var mo := DirectionalLight3D.new()
	mo.shadow_enabled = true
	mo.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	mo.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	mo.directional_shadow_max_distance = 120.0
	mo.rotation_degrees = Vector3(-55, 150, 0)
	mo.light_color = Color(0.60, 0.78, 0.96)
	parent.add_child(mo)
	Gfx.watch(e, [su, mo])
	return {"env": e, "sky": sm, "sun": su, "moon": mo}

static func sky_light(s: Dictionary, n: float, d: float, fog_k := 0.0, fog_low := 0.0) -> void:
	RenderingServer.global_shader_parameter_set("g_night", n)
	RenderingServer.global_shader_parameter_set("g_dusk", d)
	var sm: ProceduralSkyMaterial = s.sky
	var e: Environment = s.env
	var su: DirectionalLight3D = s.sun
	var mo: DirectionalLight3D = s.moon
	var day_sky := Color(0.36, 0.62, 0.90).lerp(Color(0.6, 0.68, 0.74), fog_k)
	var dusk_sky := Color(0.86, 0.58, 0.46)
	var night_sky := Color(0.04, 0.07, 0.14)
	sm.sky_top_color = day_sky.lerp(Color(0.26, 0.32, 0.52), d).lerp(night_sky, n)
	sm.sky_horizon_color = Color(0.75, 0.86, 0.92).lerp(Color(0.8, 0.84, 0.86), fog_k).lerp(dusk_sky, d).lerp(Color(0.08, 0.16, 0.22), n)
	sm.ground_horizon_color = sm.sky_horizon_color
	sm.ground_bottom_color = Color(0.05, 0.2, 0.25).lerp(Color(0.02, 0.05, 0.08), n)
	su.light_energy = lerpf(lerpf(2.2, 1.9, d), 0.0, n) * (1.0 - fog_k * 0.45)
	su.light_color = Color(1.0, 0.94, 0.84).lerp(Color(1.0, 0.74, 0.52), d)
	su.rotation_degrees = Vector3(lerpf(-48.0, -24.0, d), -35.0 + d * 40.0, 0)
	su.visible = su.light_energy > 0.01
	mo.light_energy = 0.95 * n
	mo.visible = n > 0.01
	e.ambient_light_color = Color(0.62, 0.74, 0.86).lerp(Color(0.62, 0.60, 0.78), d).lerp(Color(0.30, 0.50, 0.62), n)
	e.ambient_light_energy = lerpf(lerpf(0.42, 0.46, d), 0.72, n) * (1.0 + fog_k * 0.4)
	e.fog_light_color = Color(0.70, 0.80, 0.88).lerp(Color(0.82, 0.86, 0.88), fog_k).lerp(Color(0.78, 0.62, 0.56), d).lerp(Color(0.08, 0.14, 0.2), n)
	# mist lies on the water and thins out above it, so what stands on the land keeps its colour
	e.fog_density = lerpf(lerpf(0.0004, 0.0012, d), 0.0022, n) + fog_k * lerpf(0.018, 0.0022, fog_low)
	e.fog_height = 1.3
	e.fog_height_density = fog_k * 0.42 * fog_low
	e.adjustment_brightness = lerpf(1.0, 1.08, n)
	var g := grey * (1.0 - n)
	e.adjustment_saturation = 1.12 - 0.17 * g
	if g > 0.0:
		var low := Color(0.50, 0.58, 0.64).lerp(Color(0.56, 0.52, 0.54), d)
		sm.sky_top_color = sm.sky_top_color.lerp(low * 0.86, g * 0.9)
		sm.sky_horizon_color = sm.sky_horizon_color.lerp(low * 1.18, g * 0.85)
		sm.ground_horizon_color = sm.sky_horizon_color
		su.light_energy *= 1.0 - 0.62 * g
		su.light_color = su.light_color.lerp(Color(0.88, 0.94, 1.0), g * 0.8)
		e.ambient_light_color = e.ambient_light_color.lerp(Color(0.66, 0.74, 0.80), g * 0.7)
		e.ambient_light_energy *= 1.0 + 0.75 * g
		e.fog_light_color = e.fog_light_color.lerp(low * 1.1, g * 0.7)

# day 0..1 night, dusk 0..1
func set_daylight(n: float, d: float) -> void:
	night = n
	dusk = d
	sky_light({"env": env, "sky": sky_mat, "sun": sun, "moon": moon}, n, d, fog, fog_low)
	Looks.tint_home(n, env, moon)
	# (on a grey day somebody has lit them early)
	var lit := clampf(n + maxf(d * 0.5, grey * 0.34 * (1.0 - n)), 0.0, 1.0)
	for l in lanterns:
		(l.light as OmniLight3D).light_energy = 2.8 * lit
		(l.light as OmniLight3D).visible = lit > 0.02 and l.get("on", true) and not l.get("snuffed", false)
	lamp_light.light_energy = 1.0 + lit * 5.0
	porch.light_energy = 2.6 * lit
	porch.visible = lit > 0.02
	for id in lights:
		if lights[id].has_meta("full"):
			lights[id].light_energy = float(lights[id].get_meta("full")) * lit
			lights[id].visible = lit > 0.01 and zone_open.get(int(lights[id].get_meta("zone", 0)), false)
	clouds.light(n, d)

# ---------- sea ----------
func _sea() -> void:
	sea = Sea.new()
	add_child(sea)
	sea.setup("island")

func set_tide(level: float, instant := false) -> void:
	tide_target = level
	if instant:
		tide = level
		_apply_tide()

func _apply_tide() -> void:
	sea.set_level(tide)
	RenderingServer.global_shader_parameter_set("g_tide", tide)

# ---------- land ----------
func _land() -> void:
	var blobs: Array = MapData.LAND.duplicate()
	# a rocky ridge under the stretches of road that run on land
	for k in MapData.RIDGE:
		var rg: Array = MapData.RIDGE[k]
		var ctrl: Array = MapData.LANES[k].pts.slice(rg[0], rg[1] + 1)
		var pts := Geo.spline(ctrl, 1.2)
		var i := 0
		for p in pts:
			blobs.append({"c": Vector2(p.x, p.z), "r": Vector2(2.4, 2.4), "h": p.y - 0.12, "seed": 40 + i, "flat": 0.3})
			i += 1
	# a rock under every pad that is not on the plateau or the west platform
	var i := 0
	for pd in MapData.PADS:
		var pos: Vector3 = pd[0]
		if pd.size() < 3 and pos.y < MapData.PLATEAU - 0.05:
			blobs.append({"c": Vector2(pos.x, pos.z), "r": Vector2(1.9, 1.7), "h": pos.y - 0.18, "seed": 70 + i, "flat": 0.2, "rot": i * 0.7})
		i += 1
	land = Geo.terrain(blobs, MapData.MUD, MapData.MUD_Y, Rect2(-50, -42, 96, 86), 0.4)
	# the heights stay here for the game; the island you see was built in Blender on the same heights
	var m := ModelLib.make("island")
	m.name = "Land"
	add_child(m)
	flora = Flora.new()
	add_child(flora)
	flora.grow("island", _clouds_over)

func ground_y(x: float, z: float) -> float:
	return Geo.height_at(land, x, z)

# ---------- lanes ----------
func _lanes() -> void:
	for k in MapData.LANES:
		var l: Dictionary = MapData.LANES[k]
		var pts := Geo.spline(l.pts, 0.25)
		if l.has("join"):
			# carry on along the lane it joins, from the nearest point
			var other: PackedVector3Array = Geo.spline(MapData.LANES[l.join].pts, 0.25)
			var best := 0
			var bd := 1e9
			for i in other.size():
				var dd := other[i].distance_to(pts[pts.size() - 1])
				if dd < bd:
					bd = dd
					best = i
			for i in range(best + 1, other.size()):
				pts.append(other[i])
		var cum := PackedFloat32Array([0.0])
		for i in range(1, pts.size()):
			cum.append(cum[i - 1] + pts[i].distance_to(pts[i - 1]))
		# how far along the lane it is still in the water (creatures caught there by the turning tide are swept away)
		var wet := 0.0
		for i in pts.size():
			if pts[i].y < 0.5 and cum[i] < cum[cum.size() - 1] * 0.8:
				wet = cum[i]
		# which way it goes at each point, taken over a stretch of it: whoever walks beside the middle goes round a corner instead of skipping across it
		var way := PackedVector3Array()
		for i in pts.size():
			var a := i
			var b := i
			while a > 0 and cum[i] - cum[a] < BEND:
				a -= 1
			while b < pts.size() - 1 and cum[b] - cum[i] < BEND:
				b += 1
			way.append((pts[b] - pts[a]).normalized())
		lanes[k] = {"way": way, "pts": pts, "cum": cum, "len": cum[cum.size() - 1], "rule": l.rule, "zone": int(l.zone),
			"name": l.name, "title": l.name, "sea": l.get("sea", false), "ship": l.get("ship", false), "from_day": int(l.from_day), "wet": wet}

const BEND := 0.8                # metres
func lane_point(k: String, d: float) -> Dictionary:
	var l: Dictionary = lanes[k]
	var cum: PackedFloat32Array = l.cum
	var pts: PackedVector3Array = l.pts
	d = clampf(d, 0.0, l.len)
	var lo := 0
	var hi := cum.size() - 1
	while hi - lo > 1:
		var mid := (lo + hi) >> 1
		if cum[mid] < d:
			lo = mid
		else:
			hi = mid
	var seg := maxf(cum[hi] - cum[lo], 0.0001)
	var f := (d - cum[lo]) / seg
	var p := pts[lo].lerp(pts[hi], f)
	return {"pos": p, "dir": l.way[lo].lerp(l.way[hi], f).normalized()}

func lane_open(k: String, low: bool) -> bool:
	var l: Dictionary = lanes[k]
	if not zone_open.get(int(l.zone), false):
		return false
	match l.rule:
		"low":
			return low
		"high":
			return not low
		"swell":
			return dir_day() >= int(l.from_day)
	return true

func dir_day() -> int:
	return int(G.state.day)

# ---------- roads ----------
func _roads() -> void:
	for r in MapData.ROADS:
		var ctrl: Array = MapData.LANES[r.lane].pts.slice(r.from, r.to + 1)
		var pts := Geo.spline(ctrl, 0.35)
		var rd := Geo.road(pts, r.width)
		# cobbles, walls and the arched causeway were laid in Blender along this same path
		var rm := ModelLib.make("road_" + str(r.lane))
		add_child(rm)
		# the old bridge to the north has always been there: it runs off into the cloud
		if r.lane != "north":
			_zone_add(int(r.zone), rm)
		var dist: PackedFloat32Array = rd.dist
		# lanterns along the walls, rope between short posts
		var left: PackedVector3Array = rd.left
		var right: PackedVector3Array = rd.right
		var next_lamp := 2.5
		var side_k := 0
		var last_post := {}
		var posts: Array = []
		var ropes: Array = []
		for i in pts.size():
			if dist[i] >= next_lamp and i < pts.size() - 4:
				# on alternate walls; where a terrace opens onto the road there is no wall, so try the other side
				for turn in 2:
					var e: PackedVector3Array = left if (side_k + turn) % 2 == 0 else right
					var o := (e[i] - pts[i]).normalized()
					var p := e[i] + o * 0.16 + Vector3(0, 0.42, 0)
					if _has_wall(p, r.lane):
						_lantern(p, int(r.zone))
						next_lamp = dist[i] + 5.5
						side_k += 1 + turn
						break
			if i % 7 == 0 and i > 0 and i < pts.size() - 3:
				for sgn in [-1, 1]:
					var e2: PackedVector3Array = left if sgn < 0 else right
					var o2 := (e2[i] - pts[i]).normalized()
					var bp := e2[i] + o2 * 0.16 + Vector3(0, 0.42, 0)
					if not _has_wall(bp, r.lane):
						last_post.erase(sgn)
						continue
					posts.append(Transform3D(Basis.IDENTITY, bp))
					if last_post.has(sgn):
						ropes.append([last_post[sgn] + Vector3(0, 0.45, 0), bp + Vector3(0, 0.45, 0)])
					last_post[sgn] = bp
		# all the posts of a road are one drawing, and all its rope is another
		for n in [ModelLib.many("bollard", posts), Models.ropes(ropes)]:
			add_child(n)
			_zone_add(int(r.zone), n)

# is there a kerb wall at this place beside a road? Not where the plaza, the west platform or a gun platform joins it,
# and not right beside another lantern
func _has_wall(p: Vector3, lane: String) -> bool:
	var q := Vector2(p.x, p.z)
	for r in MapData.ROADS:
		if r.lane != lane:
			for w in lanes[r.lane].pts:
				if q.distance_to(Vector2(w.x, w.z)) < r.width * 0.5 + 0.3:
					return false
	if (Vector2((q.x + 0.2) / 1.4, q.y + 1.2)).length() < 5.15:
		return false
	if q.distance_to(Vector2(MapData.WEST_PLATFORM.x, MapData.WEST_PLATFORM.z)) < MapData.WEST_PLATFORM_R + 0.3:
		return false
	for pd in MapData.PADS:
		if q.distance_to(Vector2(pd[0].x, pd[0].z)) < 1.5:
			return false
	for l in lanterns:
		if q.distance_to(Vector2(l.pos.x, l.pos.z)) < 2.4:
			return false
	return true

func _lantern(p: Vector3, zone: int, stone := true) -> void:
	var lp := Models.lantern_post(stone)
	var n: Node3D = lp.node
	n.position = p
	add_child(n)
	_zone_add(zone, n)
	var ol := OmniLight3D.new()
	ol.light_color = Color(1.0, 0.66, 0.32)
	ol.omni_range = 7.5
	ol.omni_attenuation = 1.5
	ol.shadow_enabled = false
	ol.position = Vector3(0, lp.light_y, 0)
	n.add_child(ol)
	lanterns.append({"light": ol, "pos": p, "zone": zone, "node": n})

# a moth puts a road lantern out, or the girl lights it again
func set_lantern(l: Dictionary, lit: bool) -> void:
	l.snuffed = not lit
	ModelLib.set_all(l.node, "glow_boost", 1.0 if lit else 0.05)
	set_daylight(night, dusk)

# ---------- Lantern Rock ----------
func _plaza() -> void:
	# paved top around the lighthouse, with a low wall round the edge
	add_child(ModelLib.make("plaza"))

func _buildings() -> void:
	lighthouse = Models.lighthouse(1)
	var lh: Node3D = lighthouse.node
	lh.position = MapData.LH
	add_child(lh)
	lamp_light = OmniLight3D.new()
	lamp_light.light_color = Color(1.0, 0.75, 0.42)
	lamp_light.omni_range = 16.0
	lamp_light.omni_attenuation = 1.3
	lamp_light.position = MapData.LH + Vector3(0, lighthouse.lamp_y, 0)
	add_child(lamp_light)
	# the lanterns by its door light the front of the tower
	porch = OmniLight3D.new()
	porch.light_color = Color(1.0, 0.76, 0.47)
	porch.omni_range = 7.5
	porch.omni_attenuation = 1.1
	porch.position = MapData.LH + Vector3(0.7, 2.6, 3.4)
	add_child(porch)
	_beam()
	cottage = ModelLib.make("cottage")
	cottage.position = MapData.COTTAGE
	add_child(cottage)
	workshop = ModelLib.make("workshop")
	workshop.position = MapData.WORKSHOP
	workshop.rotation_degrees.y = 10
	add_child(workshop)
	var fl := OmniLight3D.new()
	fl.light_color = Color(1.0, 0.5, 0.2)
	fl.light_energy = 2.0
	fl.omni_range = 4.5
	fl.position = workshop.position + Vector3(-0.8, 1.2, -0.2)
	add_child(fl)
	for f in [Vector3(-2.8, MapData.PLATEAU, -1.4), Vector3(4.4, MapData.PLATEAU, -1.6)]:
		var fg := ModelLib.make("flagpole")
		fg.position = f
		add_child(fg)
		flags.append(fg)
	for p in [Vector3(-1.9, MapData.PLATEAU, 3.6), Vector3(1.5, MapData.PLATEAU, 3.6), Vector3(-7.4, MapData.PLATEAU, -2.4), Vector3(6.4, MapData.PLATEAU, 1.6)]:
		_lantern(p, 0)
	for c in [[Vector3(-2.6, MapData.PLATEAU, -5.6), 0.6], [Vector3(-2.0, MapData.PLATEAU, -6.0), 0.45], [Vector3(3.4, MapData.PLATEAU, -5.4), 0.5]]:
		var cr := Models.crate(c[1])
		cr.position = c[0]
		add_child(cr)
	for b in [Vector3(-3.2, MapData.PLATEAU, -0.6), Vector3(3.6, MapData.PLATEAU, -0.9)]:
		var br := ModelLib.make("barrel")
		br.position = b
		add_child(br)

func _beam() -> void:
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.35
	cyl.bottom_radius = 3.2
	cyl.height = 22.0
	cyl.radial_segments = 20
	cyl.cap_top = false
	cyl.cap_bottom = false
	beam_mat = ShaderMaterial.new()
	beam_mat.shader = preload("res://shaders/beam3d.gdshader")
	beam_mat.set_shader_parameter("noise_tex", Models.noise_tex())
	var pivot := Node3D.new()
	pivot.position = MapData.LH + Vector3(0, lighthouse.lamp_y, 0)
	add_child(pivot)
	beam = Models.mi(cyl, beam_mat, Vector3(0, 0, -11.0), pivot)
	beam.rotation_degrees.x = 90 - 0.0
	beam_spot = SpotLight3D.new()
	beam_spot.light_color = Color(1.0, 0.88, 0.62)
	beam_spot.spot_range = 34.0
	beam_spot.spot_angle = 9.0
	beam_spot.light_energy = 0.0
	beam_spot.shadow_enabled = false
	pivot.add_child(beam_spot)
	beam_spot.rotation_degrees.x = -11.0
	beam.rotation_degrees.x = 90 - 11.0
	beam.position = Vector3(0, -2.1, -10.8)

func set_lighthouse_level(l: int) -> void:
	if l == lh_level and lighthouse.has("node"):
		return
	lh_level = l
	var old: Node3D = lighthouse.node
	lighthouse = Models.lighthouse(l)
	var lh: Node3D = lighthouse.node
	lh.position = MapData.LH
	add_child(lh)
	old.queue_free()
	lamp_light.position = MapData.LH + Vector3(0, lighthouse.lamp_y, 0)
	beam.get_parent().position = lamp_light.position
	set_daylight(night, dusk)

func lamp_pos() -> Vector3:
	return MapData.LH + Vector3(0, lighthouse.lamp_y, 0)

# which way the lighthouse beam points, on the ground plane (x, z)
func beam_dir() -> Vector2:
	return Vector2(-sin(beam_angle), -cos(beam_angle))

# ---------- the dock ----------
# On the east side of Lantern Rock: a plank jetty out into deep water, steps up to the plateau.
func _dock() -> void:
	var y := MapData.DOCK_Y
	var root := Node3D.new()
	add_child(root)
	_zone_add(0, root)
	var z := 1.4
	root.add_child(ModelLib.make("dock"))
	for x in [10.4, 14.4]:
		for zz in [z - 1.15, z + 1.15]:
			var b := ModelLib.make("bollard")
			b.position = Vector3(x, y + 0.05, zz)
			root.add_child(b)
	_lantern(Vector3(15.9, y + 0.05, z - 1.15), 0, false)
	# where the girl and the seal wait out the night: a lamp of their own. It is not one of the road's, so nothing comes to put it out
	var post := Models.lantern_post(false)
	var at := MapData.GIRL_HOME + Vector3(-0.95, 0, 0.55)
	post.node.position = Vector3(at.x, ground_y(at.x, at.z), at.z)
	root.add_child(post.node)
	set_light("tw_girl", post.node.position + Vector3(0.25, float(post.light_y) + 0.45, 0.35), 4.6, 2.4, Color(1.0, 0.76, 0.47))

func _west_platform() -> void:
	var p := MapData.WEST_PLATFORM
	var root := Node3D.new()
	root.position = p
	add_child(root)
	_zone_add(3, root)
	var r := MapData.WEST_PLATFORM_R
	var wm := ModelLib.make("west_platform")
	wm.position = -p
	root.add_child(wm)
	# lanterns on its wall, but not in the gap where the causeway joins it
	for k in 8:
		var a := TAU * k / 8.0 + 0.3
		var q := p + Vector3(cos(a) * (r + 0.15), 0.42, sin(a) * (r + 0.15))
		var line: PackedVector3Array = lanes.west.pts
		var near := 1e9
		for w in line:
			near = minf(near, Vector2(w.x - q.x, w.z - q.z).length())
		if near > 1.9:
			_lantern(q, 3)

# the island of the golden tree: the old tree and the ring of stones
func _golden_isle() -> void:
	var tree := ModelLib.make("goldtree")
	tree.position = Vector3(MapData.TREE.x, ground_y(MapData.TREE.x, MapData.TREE.z), MapData.TREE.z)
	add_child(tree)
	_zone_add(10, tree)
	stones = ModelLib.make("stones")
	stones.position = Vector3(MapData.STONES.x, ground_y(MapData.STONES.x, MapData.STONES.z), MapData.STONES.z)
	add_child(stones)
	_zone_add(10, stones)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.72, 0.36)
	l.omni_range = 7.0
	l.omni_attenuation = 1.2
	l.shadow_enabled = false
	l.position = stones.position + Vector3(0, 1.3, 0)
	add_child(l)
	l.set_meta("full", 3.4)
	l.set_meta("zone", 10)
	lights["stones"] = l

# the north: the arch, the pillars, and the crystals with their light
func _north_isle() -> void:
	for q in [["north_gate", MapData.ARCH], ["north_pillars", MapData.ARCH], ["north_crystals", MapData.CRYSTALS]]:
		var m := ModelLib.make(q[0])
		m.position = q[1]
		add_child(m)
		_zone_add(9, m)
	var l := OmniLight3D.new()
	l.light_color = Color(0.35, 0.80, 1.0)
	l.omni_range = 9.0
	l.omni_attenuation = 1.1
	l.shadow_enabled = false
	l.position = MapData.CRYSTALS + Vector3(0, 2.0, 1.4)
	add_child(l)
	l.set_meta("full", 4.2)
	l.set_meta("zone", 9)
	lights["crystals"] = l

# ---------- build pads ----------
func _pads() -> void:
	var i := 0
	for p in MapData.PADS:
		var platform: bool = p.size() > 2
		var pd := Models.pad(platform)
		var n: Node3D = pd.node
		n.position = p[0]
		add_child(n)
		pads.append({"index": i, "pos": n.position + Vector3(0, pd.top, 0), "zone": int(p[1]), "platform": platform,
			"node": n, "ring": pd.ring, "ring_mat": pd.ring_mat, "tower": null})
		i += 1

# glow: a free pad you can build on; hover: under the mouse or selected
func pad_state(i: int, glow: float, hover: float) -> void:
	var m: StandardMaterial3D = pads[i].ring_mat
	m.emission_energy_multiplier = glow * 2.2 + hover * 3.0
	m.emission = Color(1.0, 0.72, 0.35).lerp(Color(1.0, 0.95, 0.75), hover)

# ---------- scenery ----------
func _clouds() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	clouds = Clouds.new()
	add_child(clouds)
	for z in MapData.ZONES:
		var info: Dictionary = MapData.ZONES[z]
		var c: Vector2 = info.c
		var r: Vector2 = info.r
		var n := 0 if info.get("no_cloud", false) else int(r.x * r.y / 5.0)
		var spots: Array = []
		for k in n:
			# of eight places the one furthest from the clouds that hang there already, so there are no holes to look through
			var best := Vector2.ZERO
			var far := -1.0
			for i in 8:
				var a := rng.randf() * TAU
				var q := c + Vector2(cos(a) * r.x, sin(a) * r.y) * sqrt(rng.randf())
				var gap := 1e9
				for o in spots:
					gap = minf(gap, q.distance_to(o))
				if gap > far:
					far = gap
					best = q
			spots.append(best)
			_hang(z, Vector3(best.x, rng.randf_range(3.0, 7.5), best.y), rng.randf_range(11.0, 18.0), rng)
		# and along the West Causeway, or bits of it would show long before it is open. (The roads of zones 9 and 10 are not drawn until then)
		for rd in MapData.ROADS:
			if z == 3 and rd.lane == "west":
				for q in Geo.spline(MapData.LANES[rd.lane].pts.slice(rd.from, rd.to + 1), 3.4):
					_hang(z, Vector3(q.x, 2.4, q.z + 1.4), rng.randf_range(9.0, 12.0), rng)
	# a permanent ring of cloud around the edge of the world
	for k in 120:
		var a := TAU * k / 120.0 + rng.randf() * 0.05
		var p := Vector3(cos(a) * rng.randf_range(52, 66) - 3.0, rng.randf_range(3.0, 9.0), sin(a) * rng.randf_range(43, 55) + 7.0)
		var size := rng.randf_range(16.0, 26.0)
		clouds.add(p, size, rng.randf() * 10.0)
	clouds.done()

# a cloud over ground that is still to be found. None of them hangs over Lantern Rock itself, and close to it they are small
func _hang(z: int, p: Vector3, size: float, rng: RandomNumberGenerator) -> void:
	var near := ((Vector2(p.x, p.z) - Vector2(-0.5, -1.0)) / Vector2(12.5, 9.0)).length()
	if z != 0 and near < 1.0:
		return
	clouds.add(p, minf(size, lerpf(6.0, 18.0, clampf((near - 1.0) / 0.9, 0.0, 1.0))) if z != 0 else size, rng.randf() * 10.0, z)

# ---------- zones ----------
func _zone_add(z: int, n: Node3D) -> void:
	if not zone_nodes.has(z):
		zone_nodes[z] = []
	zone_nodes[z].append(n)

# What stands on the island of the golden tree and in the north is not even drawn while the cloud is over it
func _show_ground(z: int, on: bool) -> void:
	if z in [9, 10]:
		for n in zone_nodes.get(z, []):
			n.visible = on

func set_zones_open(list: Array, instant := true) -> void:
	for z in MapData.ZONES:
		var o: bool = z in list
		if o and not zone_open.get(z, false) and not instant:
			reveal_zone(z)
			continue
		zone_open[z] = o
		_show_ground(z, o)
		clouds.show_zone(z, not o)
	flora.uncover(zone_open)
	for l in lanterns:
		l.on = zone_open.get(int(l.zone), false) or int(l.zone) == 0
	set_daylight(night, dusk)

func reveal_zone(z: int) -> void:
	zone_open[z] = true
	_show_ground(z, true)
	clouds.lift(z)
	flora.uncover(zone_open)
	for l in lanterns:
		if int(l.zone) == z:
			l.on = true
	set_daylight(night, dusk)

# the parts of the map whose clouds lie over this spot as long as they are closed
func _clouds_over(x: float, z: float) -> Array:
	var p := Vector2(x, z + 3.0)
	return MapData.ZONES.keys().filter(func(k):
		var info: Dictionary = MapData.ZONES[k]
		return not info.get("no_cloud", false) and ((p - info.c) / (info.r + Vector2(6, 5))).length() < 1.0)

# is this spot hidden by the clouds over water that is still unexplored, or by those round the edge?
func clouded(x: float, z: float) -> bool:
	var p := Vector2(x, z + 3.0)
	return _clouds_over(x, z).any(func(k): return not zone_open[k]) or ((p - Vector2(-4, 7)) / Vector2(43, 38)).length() > 1.0

func zone_center(z: int) -> Vector3:
	var c: Vector2 = MapData.ZONES[z].c
	return Vector3(c.x, 1.5, c.y)

# ---------- lights for towers and flashes ----------
func set_light(id, pos: Vector3, radius: float, energy: float, col := Color(1.0, 0.7, 0.4)) -> void:
	var l: OmniLight3D = lights.get(id)
	if l == null:
		l = OmniLight3D.new()
		l.shadow_enabled = false
		add_child(l)
		lights[id] = l
	l.position = pos
	l.omni_range = radius
	l.light_energy = energy
	l.light_color = col
	# the defences' own lanterns only show once the day goes
	if str(id).begins_with("tw"):
		l.set_meta("full", energy)
		l.light_energy = energy * clampf(night + dusk * 0.5, 0.0, 1.0)
		l.visible = l.light_energy > 0.02

func clear_light(id) -> void:
	if lights.has(id):
		lights[id].queue_free()
		lights.erase(id)

func flash_light(pos: Vector3, radius: float, energy: float, col: Color, dur: float) -> void:
	var l := OmniLight3D.new()
	l.position = pos
	l.omni_range = radius
	l.light_energy = energy
	l.light_color = col
	add_child(l)
	var tw := l.create_tween()
	tw.tween_property(l, "light_energy", 0.0, dur)
	tw.tween_callback(l.queue_free)

func _process(delta: float) -> void:
	t += delta
	if absf(tide - tide_target) > 0.001:
		tide = move_toward(tide, tide_target, delta * 0.25)
		_apply_tide()
	var lit := clampf(night + dusk * 0.5, 0.0, 1.0)
	var beam_on := lit > 0.2
	if beam_to != Vector3.INF:
		beam_angle = lerp_angle(beam_angle, atan2(-(beam_to.x - MapData.LH.x), -(beam_to.z - MapData.LH.z)), 1.0 - exp(-9.0 * delta))
	else:
		beam_angle = fmod(beam_angle + delta * (0.5 if beam_on else 0.15), TAU)
	beam.get_parent().rotation.y = beam_angle
	beam_mat.set_shader_parameter("strength", lit * (1.0 if beam_to == Vector3.INF else 1.8))
	beam.visible = lit > 0.05
	beam_spot.light_energy = 6.0 * lit * (1.0 if beam_to == Vector3.INF else 2.2)
