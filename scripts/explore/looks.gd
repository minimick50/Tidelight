class_name Looks
# The colours and the light of each island: the grass and leaves take a tone of their own (g_tone, in the ground and
# plant shaders), the rock and sand a tint, the sea its own blues, and the sun stands where it suits the place.
#
#   tone   the colour of everything green there, and how far it goes towards it (0 = the moss of Lantern Rock)
#   land   tints for the ground shader, over those of the island's palette (Land.PAL)
#   sea    colours for the water, over those of the palette
#   sun, sky, air, mist   what the sun, the sky, the shade and the haze are tinted with
#   low    how low the sun stands at midday, 0 to 1 (1 = sunset)     night   how much of the night there is
#   turn   which way the sun comes from, in degrees, when that matters

const LOOK := {
	# a warm lagoon
	"reef": {"tone": [Color(0.13, 0.35, 0.05), 0.72], "land": {"rock_tint": Color(1.28, 1.14, 0.98), "sand_tint": Color(1.12, 1.07, 0.98)}},
	# grey sage and wet sand
	"wreck": {"tone": [Color(0.20, 0.29, 0.17), 0.75], "air": Color(0.92, 1.0, 1.06)},
	# short pale grass, bleached by salt and birds, and a hard bright sky
	"gulls": {"tone": [Color(0.30, 0.38, 0.16), 0.62], "land": {"rock_tint": Color(1.24, 1.22, 1.18), "sand_tint": Color(1.08, 1.06, 1.02)}, "sun": Color(1.0, 1.0, 1.02)},
	# somebody watered this for a very long time
	"garden": {"tone": [Color(0.09, 0.32, 0.09), 0.85], "land": {"rock_tint": Color(1.20, 1.06, 0.88)}, "sun": Color(1.0, 0.97, 0.88)},
	# nothing has been well here for years
	"drowned": {"tone": [Color(0.20, 0.21, 0.17), 0.85], "air": Color(0.88, 0.96, 1.08)},
	# a marsh, brown and olive
	"heron": {"tone": [Color(0.24, 0.27, 0.07), 0.70], "land": {"sand_tint": Color(0.82, 0.76, 0.66)}, "sun": Color(1.0, 0.95, 0.84), "low": 0.12},
	# burnt scrub, and smoke in the air
	"cove": {"tone": [Color(0.33, 0.22, 0.11), 0.80], "land": {"rock_tint": Color(0.74, 0.62, 0.58)}, "sun": Color(1.0, 0.84, 0.68), "mist": Color(1.0, 0.91, 0.84), "low": 0.30},
	# ripe barley in the wind
	"kites": {"tone": [Color(0.50, 0.29, 0.05), 0.55], "land": {"rock_tint": Color(1.24, 1.10, 0.94)}},
	# heath: brown heather on black rock
	"stormhead": {"tone": [Color(0.25, 0.19, 0.17), 0.72]},
	# blue northern grass, and a cold low sun
	"stair": {"tone": [Color(0.12, 0.31, 0.23), 0.80], "land": {"rock_tint": Color(1.06, 1.12, 1.22)}, "sun": Color(0.94, 0.98, 1.06), "low": 0.10},
	"winter": {"tone": [Color(0.24, 0.30, 0.22), 0.6], "sun": Color(1.0, 0.95, 0.90), "low": 0.22},
	# half past seven, curtain at eight
	"theatre": {"tone": [Color(0.13, 0.38, 0.17), 0.82], "land": {"rock_tint": Color(1.16, 0.92, 0.94), "sand_tint": Color(1.08, 0.94, 0.88)}, "sun": Color(1.0, 0.88, 0.84), "air": Color(1.06, 0.92, 1.06), "low": 0.56, "night": 0.14},
	# steam, and green light through leaves
	"mangrove": {"tone": [Color(0.16, 0.30, 0.08), 0.70], "sun": Color(0.98, 1.0, 0.82), "air": Color(0.94, 1.08, 0.94)},
	# chalk downs: white cliffs, pale straw, a high white sun
	"bones": {"tone": [Color(0.40, 0.37, 0.17), 0.78], "land": {"rock_tint": Color(2.3, 2.2, 2.0), "sand_tint": Color(1.18, 1.16, 1.10)}, "sun": Color(1.0, 0.99, 0.94),
		"sea": {"deep": Color(0.03, 0.30, 0.42), "mid": Color(0.05, 0.50, 0.56), "shallow": Color(0.22, 0.74, 0.70), "bright": Color(0.62, 0.92, 0.82)}},
	# October
	"pear": {"tone": [Color(0.42, 0.20, 0.06), 0.66], "land": {"rock_tint": Color(1.06, 0.92, 0.82)}, "sun": Color(1.0, 0.90, 0.72), "low": 0.36},
	# it is always a little after moonrise here
	"moonwell": {"tone": [Color(0.15, 0.27, 0.33), 0.88], "land": {"rock_tint": Color(0.70, 0.82, 1.06), "sand_tint": Color(0.70, 0.82, 1.04)}, "night": 0.66, "low": 0.5,
		"sea": {"deep": Color(0.02, 0.12, 0.26), "mid": Color(0.04, 0.24, 0.42), "shallow": Color(0.10, 0.44, 0.60), "bright": Color(0.44, 0.76, 0.90)}},
	# early, in April, with the sun coming in under the window
	"abbey": {"tone": [Color(0.20, 0.38, 0.08), 0.85], "land": {"rock_tint": Color(1.34, 1.14, 0.90), "sand_tint": Color(1.08, 1.0, 0.86)}, "sun": Color(1.0, 0.92, 0.74), "low": 0.28, "turn": 88.0},
	# oil in the ground and rust in the air
	"yard": {"tone": [Color(0.20, 0.20, 0.13), 0.82], "land": {"rock_tint": Color(1.10, 0.76, 0.62), "sand_tint": Color(1.02, 0.80, 0.64)}, "sun": Color(1.0, 0.87, 0.72), "air": Color(1.05, 0.96, 0.90), "mist": Color(1.0, 0.86, 0.74), "low": 0.22,
		"sea": {"deep": Color(0.04, 0.17, 0.20), "mid": Color(0.08, 0.29, 0.30), "shallow": Color(0.20, 0.43, 0.38), "bright": Color(0.44, 0.60, 0.48), "clearness": 0.8}},
}

# ---------- Lantern Rock ----------
# It keeps its own moss through chapter 1. After that every chapter leans a little towards a season, and its nights towards a colour:
# red fires on the water in 2, the west wind in 3, the glacial north in 4, deep blue in 5, and in 6 a light that is not quite right.
# In the Long Watch the four seasons go round, ten days each.
#   tone as above     air, moon   what the shade and the moonlight are tinted with
const SEASONS := {
	2: {"tone": [Color(0.17, 0.33, 0.07), 0.42], "air": Color(1.06, 0.97, 0.97), "moon": Color(1.10, 0.95, 0.88)},
	3: {"tone": [Color(0.46, 0.28, 0.05), 0.42], "air": Color(0.95, 1.0, 1.05), "moon": Color(0.96, 1.0, 1.06)},
	4: {"tone": [Color(0.13, 0.30, 0.20), 0.48], "air": Color(0.88, 1.05, 1.08), "moon": Color(0.84, 1.10, 1.12)},
	5: {"tone": [Color(0.22, 0.33, 0.16), 0.46], "air": Color(0.93, 0.97, 1.14), "moon": Color(0.88, 0.96, 1.20)},
	6: {"tone": [Color(0.36, 0.24, 0.10), 0.42], "air": Color(1.04, 1.04, 0.90), "moon": Color(1.08, 1.08, 0.84)},
	"spring": {"tone": [Color(0.16, 0.37, 0.08), 0.62]},
	"summer": {"tone": [Color(0.40, 0.33, 0.07), 0.30], "moon": Color(1.06, 1.0, 0.94)},
	"autumn": {"tone": [Color(0.44, 0.20, 0.05), 0.58], "air": Color(1.03, 0.98, 0.95)},
	"winter": {"tone": [Color(0.24, 0.29, 0.25), 0.66], "air": Color(0.92, 1.0, 1.10), "moon": Color(0.88, 1.0, 1.14)},
}

static func season(d: int) -> Dictionary:
	if LongWatch.on(d):
		return SEASONS[["spring", "summer", "autumn", "winter"][(LongWatch.kept(d) / 10) % 4]]
	return SEASONS.get(G.chapter(d), {})

static func dress_home() -> void:
	var t: Array = season(int(G.state.get("day", 1))).get("tone", [Color.BLACK, 0.0])
	RenderingServer.global_shader_parameter_set("g_tone", Vector4(t[0].r, t[0].g, t[0].b, float(t[1])))

# n: how much of it is night
static func tint_home(n: float, env: Environment, moon: DirectionalLight3D) -> void:
	var q := season(int(G.state.get("day", 1)))
	env.ambient_light_color *= Color.WHITE.lerp(q.get("air", Color.WHITE), clampf(n + 0.3, 0.0, 1.0))
	if not moon.has_meta("own"):
		moon.set_meta("own", moon.light_color)
	moon.light_color = (moon.get_meta("own") as Color) * (q.get("moon", Color.WHITE) as Color)

# the music there; the places where a light has gone out keep the dark piece, and the plain beaches their dance
const TUNE := {"garden": "chapel", "drowned": "dark", "cove": "dark", "heron": "orchard", "stormhead": "north", "town": "under", "stair": "north", "winter": "north", "theatre": "fair",
	"mangrove": "marsh", "bones": "chapel", "pear": "orchard", "moonwell": "moon", "abbey": "chapel", "yard": "fair"}

static func tune(lid: String) -> String:
	return str(TUNE.get(lid, "isle"))

static func of(lid: String) -> Dictionary:
	return LOOK.get(lid, {})

# ---------- what is in the air ----------
# shape: petal, leaf, seed or speck. up: how fast it rises, metres a second (falling is less than nothing). size in metres
const DRIFT := {
	"garden": {"shape": "petal", "n": 60, "size": 0.26, "up": -0.55, "cols": [Color(1.0, 0.93, 0.90), Color(1.0, 0.66, 0.70), Color(1.0, 0.97, 0.94)]},
	"heron": {"shape": "seed", "n": 46, "size": 0.34, "up": 0.10, "cols": [Color(1.0, 0.97, 0.88, 0.9)]},
	"cove": {"shape": "speck", "n": 90, "size": 0.20, "up": 1.1, "cols": [Color(1.0, 0.30, 0.04), Color(1.0, 0.46, 0.08), Color(0.90, 0.16, 0.02)], "glow": 1.5},
	"kites": {"shape": "leaf", "n": 60, "size": 0.36, "up": -0.35, "wind": 2.6, "cols": [Color(0.92, 0.50, 0.08), Color(0.80, 0.34, 0.06), Color(0.98, 0.70, 0.20)]},
	"stair": {"shape": "speck", "n": 90, "size": 0.13, "up": -0.30, "cols": [Color(0.50, 0.86, 1.0), Color(0.86, 0.97, 1.0)], "glow": 1.0},
	"theatre": {"shape": "petal", "n": 110, "size": 0.30, "up": -0.60, "cols": [Color(1.0, 0.50, 0.62), Color(1.0, 0.76, 0.82), Color(0.94, 0.36, 0.50)]},
	"mangrove": {"shape": "speck", "n": 80, "size": 0.15, "up": 0.22, "cols": [Color(0.66, 1.0, 0.24, 0.9), Color(1.0, 0.92, 0.40, 0.8)], "glow": 0.9},
	"bones": {"shape": "seed", "n": 46, "size": 0.32, "up": 0.08, "cols": [Color(1, 1, 1, 0.95)]},
	"pear": {"shape": "leaf", "n": 130, "size": 0.38, "up": -0.75, "wind": 1.1, "cols": [Color(0.82, 0.20, 0.03), Color(0.95, 0.44, 0.05), Color(0.64, 0.12, 0.03), Color(0.96, 0.66, 0.14)]},
	"moonwell": {"shape": "speck", "n": 120, "size": 0.19, "up": 0.24, "cols": [Color(0.30, 0.74, 1.0), Color(0.62, 0.92, 1.0), Color(1.0, 0.74, 0.30)], "glow": 1.4},
	"abbey": {"shape": "petal", "n": 60, "size": 0.24, "up": -0.40, "cols": [Color(1, 1, 1), Color(1.0, 0.95, 0.80)]},
	"yard": {"shape": "speck", "n": 80, "size": 0.14, "up": 0.10, "wind": 0.9, "cols": [Color(0.92, 0.56, 0.26, 0.7), Color(0.76, 0.42, 0.20, 0.6)]},
}
const SHAPES := {
	"petal": '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".72" stop-color="#f3dfe0"/><stop offset="1" stop-color="#d9b48e"/></linearGradient><path d="M34 5 C50 8 59 27 47 46 C42 56 35 55 31 46 C28 55 19 56 14 45 C6 26 16 8 34 5 Z" fill="url(#g)"/><path d="M34 5 C24 18 24 34 31 46 C28 55 19 56 14 45 C6 26 16 8 34 5 Z" fill="#7a3b46" fill-opacity=".16"/><path d="M31 46 C31 32 32 20 34 8 M30 44 C24 34 21 26 21 17 M32 44 C40 35 44 27 45 18" fill="none" stroke="#7a3b46" stroke-opacity=".22" stroke-width="1"/>',
	"leaf": '<path d="M32 3 C36 9 41 10 43 15 C47 18 48 24 47 29 C49 35 44 44 34 52 C34 56 35 60 37 63 L34.4 63 C32.4 60 31.6 56 31.4 52 C20 45 15 36 17 29 C16 23 18 18 21 15 C23 10 28 9 32 3 Z" fill="#fff"/><path d="M32 3 C28 9 23 10 21 15 C18 18 16 23 17 29 C15 36 20 45 31.4 52 C32.6 36 33 20 32 3 Z" fill="#200800" fill-opacity=".26"/><path d="M32 6 C33 22 32.8 38 32 53 M32.6 17 L40 12 M32.7 26 L45 20 M32.6 35 L45.6 31 M32.4 43 L42 41 M32.4 17 L25 12 M32.5 26 L19 20 M32.4 35 L18.6 31 M32.2 43 L22 41" fill="none" stroke="#200800" stroke-opacity=".34" stroke-width="1.2"/>',
	"seed": '<radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><ellipse cx="32" cy="19" rx="26" ry="19" fill="url(#g)"/><g fill="none" stroke="#fff" stroke-linecap="round"><path d="M32 29 Q22.3 25.7 14.3 27.0 M32 29 Q22.3 24.0 14.4 23.8 M32 29 Q22.0 22.6 13.9 21.1 M32 29 Q22.4 19.8 14.5 15.4 M32 29 Q24.5 19.7 18.4 14.9 M32 29 Q25.5 18.8 20.2 12.9 M32 29 Q26.8 18.7 22.6 12.2 M32 29 Q27.6 16.1 24.0 6.9 M32 29 Q30.4 16.2 29.1 6.2 M32 29 Q32.3 18.0 32.6 9.0 M32 29 Q33.7 16.7 35.1 7.1 M32 29 Q36.3 16.3 39.8 7.2 M32 29 Q37.2 18.7 41.5 12.3 M32 29 Q39.3 18.1 45.2 11.5 M32 29 Q39.6 20.0 45.8 15.5 M32 29 Q40.3 21.3 47.2 18.2 M32 29 Q43.1 22.2 52.1 20.2 M32 29 Q42.0 23.9 50.2 23.5 M32 29 Q42.9 25.8 51.8 27.1" stroke-width=".62" stroke-opacity=".8"/><path d="M14.3 27.0 l-3.1 1.3 M14.3 27.0 l-3.4 -0.4 M14.3 27.0 l-2.8 -2.0 M14.4 23.8 l-3.3 0.7 M14.4 23.8 l-3.3 -1.0 M14.4 23.8 l-2.4 -2.4 M13.9 21.1 l-3.4 0.3 M13.9 21.1 l-3.1 -1.4 M13.9 21.1 l-2.1 -2.7 M14.5 15.4 l-3.4 -0.5 M14.5 15.4 l-2.7 -2.1 M14.5 15.4 l-1.4 -3.1 M18.4 14.9 l-3.2 -1.0 M18.4 14.9 l-2.4 -2.4 M18.4 14.9 l-0.9 -3.3 M20.2 12.9 l-3.1 -1.4 M20.2 12.9 l-2.0 -2.7 M20.2 12.9 l-0.4 -3.4 M22.6 12.2 l-2.9 -1.8 M22.6 12.2 l-1.7 -3.0 M22.6 12.2 l-0.0 -3.4 M24.0 6.9 l-2.5 -2.2 M24.0 6.9 l-1.2 -3.2 M24.0 6.9 l0.5 -3.4 M29.1 6.2 l-2.0 -2.8 M29.1 6.2 l-0.4 -3.4 M29.1 6.2 l1.2 -3.2 M32.6 9.0 l-1.5 -3.0 M32.6 9.0 l0.1 -3.4 M32.6 9.0 l1.7 -2.9 M35.1 7.1 l-1.2 -3.2 M35.1 7.1 l0.5 -3.4 M35.1 7.1 l2.0 -2.7 M39.8 7.2 l-0.5 -3.4 M39.8 7.2 l1.1 -3.2 M39.8 7.2 l2.5 -2.3 M41.5 12.3 l0.1 -3.4 M41.5 12.3 l1.7 -3.0 M41.5 12.3 l2.9 -1.8 M45.2 11.5 l0.5 -3.4 M45.2 11.5 l2.0 -2.7 M45.2 11.5 l3.1 -1.4 M45.8 15.5 l1.0 -3.3 M45.8 15.5 l2.4 -2.4 M45.8 15.5 l3.3 -0.9 M47.2 18.2 l1.5 -3.1 M47.2 18.2 l2.8 -2.0 M47.2 18.2 l3.4 -0.4 M52.1 20.2 l2.1 -2.7 M52.1 20.2 l3.1 -1.4 M52.1 20.2 l3.4 0.3 M50.2 23.5 l2.4 -2.4 M50.2 23.5 l3.3 -1.0 M50.2 23.5 l3.3 0.7 M51.8 27.1 l2.8 -1.9 M51.8 27.1 l3.4 -0.3 M51.8 27.1 l3.1 1.3" stroke-width=".42" stroke-opacity=".7"/><path d="M32 29 C32.6 37 31 44 32.4 53" stroke-width=".9" stroke="#efe6cf"/></g><circle cx="32" cy="29" r="1.3" fill="#fff"/><path d="M32.4 52 C34.6 55 34.4 59.5 32.8 63 C30.8 60 30.4 55 32.4 52 Z" fill="#7d6238"/>',
}
static var _shape_tex := {}

static func drift(lid: String) -> CPUParticles3D:
	if not DRIFT.has(lid):
		return null
	var q: Dictionary = DRIFT[lid]
	var s := CPUParticles3D.new()
	var up := float(q.up)
	var wind := float(q.get("wind", 0.55))
	s.amount = int(q.n)
	s.lifetime = 9.0
	s.preprocess = 9.0
	s.local_coords = false
	s.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	s.emission_box_extents = Vector3(23, 3.6, 19)
	s.direction = Vector3(wind, up, wind * 0.25).normalized()
	s.spread = 26.0
	var v := Vector3(wind, up, wind * 0.25).length()
	s.initial_velocity_min = v * 0.6
	s.initial_velocity_max = v * 1.35
	s.gravity = Vector3.ZERO
	s.tangential_accel_min = -0.16
	s.tangential_accel_max = 0.16
	s.scale_amount_min = 0.6
	s.scale_amount_max = 1.2
	var shape := str(q.shape)
	if shape != "speck":
		s.angle_min = -180.0
		s.angle_max = 180.0
		s.angular_velocity_min = -80.0 if shape != "seed" else -9.0
		s.angular_velocity_max = 80.0 if shape != "seed" else 9.0
		if not _shape_tex.has(shape):
			_shape_tex[shape] = Journal.svg(SHAPES[shape], Vector2(64, 64), 2.0)
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * float(q.size)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = Fx.soft_tex() if shape == "speck" else _shape_tex[shape]
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	if q.has("glow"):
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.albedo_color = Color(1, 1, 1) * float(q.glow)
	quad.material = m
	s.mesh = quad
	# each takes one of the colours
	var cols: Array = q.cols
	var each := Gradient.new()
	each.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	each.offsets = PackedFloat32Array(range(cols.size()).map(func(i): return float(i) / cols.size()))
	each.colors = PackedColorArray(cols)
	s.color_initial_ramp = each
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.15, 0.82, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	s.color_ramp = g
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return s

# the ground and everything that grows on it
static func dress(lid: String, palette: String) -> void:
	var q := of(lid)
	var t: Array = q.get("tone", [Color.BLACK, 0.0])
	RenderingServer.global_shader_parameter_set("g_tone", Vector4(t[0].r, t[0].g, t[0].b, float(t[1])))
	var m: ShaderMaterial = ModelLib._mat("land_" + palette)
	var p: Dictionary = Land.PAL.get(palette, {}).duplicate()
	p.merge(q.get("land", {}), true)
	for k in ["rock_tint", "moss_tint", "turf_tint", "sand_tint"]:
		var c: Color = p.get(k, Color(1, 1, 1))
		m.set_shader_parameter(k, Vector3(c.r, c.g, c.b))

static func sea(lid: String, base: Dictionary) -> Dictionary:
	var out := base.duplicate()
	out.merge(of(lid).get("sea", {}), true)
	return out

static func night(lid: String) -> float:
	return float(of(lid).get("night", 0.0))

# how far the day has gone here, when it has got to d by the clock
static func low(lid: String, d: float) -> float:
	var l := float(of(lid).get("low", 0.0))
	return maxf(d, l + (1.0 - l) * d * 0.6)

# after World.sky_light has set an ordinary day
static func tint(lid: String, sky: Dictionary) -> void:
	var q := of(lid)
	var e: Environment = sky.env
	var su: DirectionalLight3D = sky.sun
	if q.has("sun"):
		su.light_color *= q.sun
	if q.has("turn"):
		su.rotation_degrees.y += float(q.turn)
	if q.has("air"):
		e.ambient_light_color *= q.air
	if q.has("mist"):
		e.fog_light_color *= q.mist
	if q.has("sky"):
		(sky.sky as ProceduralSkyMaterial).sky_top_color *= q.sky
