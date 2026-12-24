class_name Expedition
extends Node3D
# A day trip: the girl and the seal ashore on one of the islands in Levels. You walk her around
# (WASD or click), search and dig, read what was left behind, relight old lanterns, open chests,
# turn crystals that send a beam of light on, befriend creatures and fish, while the sun crosses the sky and the tide turns. There is a hidden
# place on every island with a puzzle in it (Places, Puzzle), sights to draw, and spots that the maps from other islands lead to. When the light
# goes, or you choose to, they sail home with the bag.

signal finished(result)

const SPEED := 4.2
const PROMPT_R := 1.9
const PICK_PX := 46.0

# how close she has to stand to a thing to use it: further off when it is big
static func reach(it: Dictionary) -> float:
	return float(it.get("reach", PROMPT_R))

const SEA_COLOURS := {
	"tropic": {"deep": Color(0.02, 0.30, 0.36), "mid": Color(0.04, 0.47, 0.49), "shallow": Color(0.09, 0.64, 0.58), "bright": Color(0.36, 0.84, 0.72)},
	"windy": {"deep": Color(0.02, 0.26, 0.36), "mid": Color(0.03, 0.42, 0.50), "shallow": Color(0.08, 0.62, 0.62), "bright": Color(0.38, 0.84, 0.76)},
	"storm": {"deep": Color(0.02, 0.09, 0.15), "mid": Color(0.04, 0.17, 0.25), "shallow": Color(0.08, 0.29, 0.36), "bright": Color(0.20, 0.44, 0.48), "clearness": 0.7},
	"misty": {"deep": Color(0.03, 0.17, 0.21), "mid": Color(0.06, 0.28, 0.32), "shallow": Color(0.13, 0.42, 0.43), "bright": Color(0.30, 0.58, 0.55), "clearness": 0.8},
	"ruin": {"deep": Color(0.02, 0.24, 0.29), "mid": Color(0.03, 0.38, 0.40), "shallow": Color(0.08, 0.56, 0.52), "bright": Color(0.30, 0.76, 0.66)},
	"north": {"deep": Color(0.02, 0.22, 0.32), "mid": Color(0.03, 0.38, 0.46), "shallow": Color(0.08, 0.58, 0.60), "bright": Color(0.36, 0.84, 0.80)},
	"swamp": {"deep": Color(0.03, 0.15, 0.14), "mid": Color(0.06, 0.26, 0.22), "shallow": Color(0.16, 0.42, 0.32), "bright": Color(0.42, 0.64, 0.42), "clearness": 0.75},
	"ice": {"deep": Color(0.03, 0.20, 0.32), "mid": Color(0.07, 0.36, 0.48), "shallow": Color(0.22, 0.60, 0.68), "bright": Color(0.62, 0.88, 0.92)},
	"drowned": {"deep": Color(0.02, 0.10, 0.14), "mid": Color(0.04, 0.18, 0.23), "shallow": Color(0.08, 0.30, 0.33), "bright": Color(0.18, 0.44, 0.44), "clearness": 0.7},
}

var game
var hud: Hud
var id := ""
var def: Dictionary
var st: Dictionary
var sky: Dictionary
var sea: Sea
var flora: Flora
var fx_root: Node3D
var fx: Fx
var cam: Cam3D
var ui: ExpUI
var ground: Dictionary
var nx := 0
var nz := 0
var org := Vector2.ZERO
var static_ok := PackedByteArray()
var cur_ok := PackedByteArray()
var grid: AStarGrid2D
var grid_tide := INF
var grid_tick := 0.0
var tide := 0.0
var tide_a := 0.0
var tide_b := 0.0
var tday := 0.0
var day_len := Levels.DAY_LEN
var girl: Puppet
var seal: Puppet
var boat: Puppet
var lamp: Node3D
var lamp_light: OmniLight3D
var items: Array = []
var hazards: Array = []
var blocks: Array = []
var bag := {"brass": 0, "glass": 0, "charts": 0}
var got: Array = []
var path := PackedVector3Array()
var path_i := 0
var target_item = null
var action := {}
var bar: Fx.Bar
var busy := false
var ended := false
var oil := 100.0
var oil_out := false          # burnt dry: it has to fill up again before it can be raised
var raising := false
var invuln := 0.0
var knock := Vector3.ZERO
var gust_t := 8.0               # until the next gust, on an island that has them
var gusting := 0.0
var streaks: CPUParticles3D
var snowfall: CPUParticles3D
var drift: CPUParticles3D       # petals, leaves, embers: whatever is in the air here
var t := 0.0
var warned := 0
var rng := RandomNumberGenerator.new()
var prompt_item = null
var ambient: Array = []
var life                        # Life, or Deep in a place under the sea
var under := false              # on the sea bed, in a helmet: no tide, no boat, and air instead of daylight
var beams: Beams
var boots := false
var happening: Happening
var puzzle: Puzzle
var carrying = null             # what she has in her arms: one of the things of a puzzle
var seal_post = null            # where the seal has been told to stay
var seal_job := {}              # the seal on its way to something under the water: {"it", "step", "t"}
var room_nodes: Array = []      # the hidden place, only drawn while she is in it
var seal_tip := 0.0
var tide_warned := false
var lit_cache: Array = []
var live := false
var home_cell := Vector2i.ZERO
var strand_t := 0.0
var stranded := false

# ---------- set up ----------
func start(g, level_id: String) -> void:
	game = g
	hud = g.hud
	id = level_id
	def = Places.def(id)
	under = def.has("under")
	if not G.state.has("levels"):
		G.state.levels = {}
	if not G.state.levels.has(id):
		G.state.levels[id] = {"done": [], "visits": 0}
	st = G.state.levels[id]
	st.visits = int(st.get("visits", 0)) + 1
	rng.seed = int(G.state.day) * 977 + id.hash()
	if G.has_relic("compass"):
		day_len += 90.0 if G.woken("compass") else 45.0
	var dl := Director.dusk_low(int(G.state.day))
	tide_b = World.LOW_TIDE if dl else World.HIGH_TIDE
	tide_a = World.HIGH_TIDE if dl else World.LOW_TIDE
	if G.has_pet("ray"):
		day_len += 60.0
	boots = Places.kit("boots")
	if Places.kit("sundial"):
		day_len += 40.0
	if under:
		tide_a = -30.0
		tide_b = -30.0
	tide = tide_a
	fx_root = Node3D.new()
	add_child(fx_root)
	fx = Fx.new()
	add_child(fx)
	fx.setup(self)
	_environment()
	_ground()
	_decks()
	_grid()
	_people()
	_items()
	if def.has("puzzle"):
		puzzle = Puzzle.new(self, def.puzzle)
		puzzle.build()
	if not under:
		_sunk()
	_hazards()
	if def.has("beams"):
		beams = Beams.new()
		add_child(beams)
		beams.setup(self)
	_ambient_life()
	ui = ExpUI.new()
	ui.ex = self
	add_child(ui)
	_daylight()
	_apply_tide()
	_update_grid(true)
	home_cell = cell_of(Vector3(def.start.x, 0, def.start.z))
	ui.say(def.name, 3.5)
	live = true
	if Places.kit("glasses"):
		_point_out()
	Folk.settle(self, id)
	var hk := Happening.choose(id, st)
	if hk != "":
		happening = Happening.new()
		add_child(happening)
		happening.setup(self, hk)

func _exit_tree() -> void:
	if is_queued_for_deletion():
		RenderingServer.global_shader_parameter_set("g_under", 0.0)
		RenderingServer.global_shader_parameter_set("g_snow", 0.0)
		Looks.dress_home()

func paused() -> bool:
	return busy or ended or hud.has_dialog() or get_tree().paused

func _environment() -> void:
	sky = World.make_sky(self)
	RenderingServer.global_shader_parameter_set("g_under", 1.0 if under else 0.0)
	RenderingServer.global_shader_parameter_set("g_snow", float(def.get("snow", 0.0)))
	Looks.dress(id, str(def.palette))
	if under:
		return
	if def.has("snow"):
		snowfall = NightSky.snowfall()
		add_child(snowfall)
	drift = Looks.drift(id)
	if drift:
		add_child(drift)
	sea = Sea.new()
	add_child(sea)
	sea.setup("lvl_" + id, Looks.sea(id, SEA_COLOURS.get(def.palette, {})))
	# cloud all round the edge of the world, and fog banks on misty days
	var rng2 := RandomNumberGenerator.new()
	rng2.seed = id.hash()
	var cm := preload("res://shaders/cloud3d.gdshader")
	var r: Rect2 = def.get("view", def.rect)
	var c := r.get_center()
	for k in 90:
		var a := TAU * k / 90.0 + rng2.randf() * 0.05
		var p := Vector3(c.x + cos(a) * rng2.randf_range(r.size.x * 0.62, r.size.x * 0.8), rng2.randf_range(2.5, 8.0), c.y + sin(a) * rng2.randf_range(r.size.y * 0.62, r.size.y * 0.82))
		_cloud(p, rng2.randf_range(16.0, 26.0), cm, rng2)

func _cloud(p: Vector3, size: float, sh: Shader, r: RandomNumberGenerator) -> void:
	var q := QuadMesh.new()
	q.size = Vector2(size, size * 0.62)
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("noise_tex", Models.noise_tex())
	m.set_shader_parameter("seed", r.randf() * 10.0)
	m.set_shader_parameter("alpha", 1.0)
	m.set_shader_parameter("night", Looks.night(id))
	m.set_shader_parameter("dusk", Looks.low(id, 0.0) * 0.6)
	m.render_priority = 20
	var mi := Models.mi(q, m, p, self)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ambient.append({"cloud": mi})

# the landing stage is walked on, not the sand under it (blender/pieces5.py, pc_dock)
func _decks() -> void:
	var h: PackedFloat32Array = ground.h
	for pc in def.pieces:
		if str(pc.k) == "dock":
			for j in nz:
				for i in nx:
					if absf(org.x + i * Levels.STEP - pc.p.x) < 1.25 and absf(org.y + j * Levels.STEP - pc.p.z) < 3.05:
						h[j * nx + i] = maxf(h[j * nx + i], 0.845)
	ground.h = h

func _ground() -> void:
	ground = Levels.terrain(def)
	nx = ground.nx
	nz = ground.nz
	org = ground.origin
	var nm := "lvl_" + id
	add_child(ModelLib.make(nm))
	flora = Flora.new()
	add_child(flora)
	flora.grow(nm)
	# what can't be walked through: set pieces, and the level's own list
	for pc in def.pieces:
		var p: Vector3 = pc.p
		var s: float = pc.get("s", 1.0)
		var rot := deg_to_rad(float(pc.get("rot", 0.0)))
		match str(pc.k):
			"arch":
				var ax := Vector2(cos(rot), -sin(rot)) * 1.7 * s
				blocks.append([Vector2(p.x, p.z) + ax, 0.55 * s])
				blocks.append([Vector2(p.x, p.z) - ax, 0.55 * s])
			"buoy_light":
				blocks.append([Vector2(p.x, p.z), 1.6])
			"broken_light":
				blocks.append([Vector2(p.x, p.z), 2.3])
			"heron_light":
				blocks.append([Vector2(p.x, p.z), 2.05])
				for i in 4:
					for j in 3:
						blocks.append([Vector2(p.x + 1.7 + i * 0.8, p.z - 0.9 + j * 0.9), 0.5])
			"heron_post":
				blocks.append([Vector2(p.x, p.z), 0.3])
			"upturned":
				for i in 4:
					blocks.append([Vector2(p.x, p.z) + Vector2(cos(rot), -sin(rot)) * (i - 1.5) * 0.85, 0.7])
			"skull_gate":
				for sg in [-1.0, 1.0]:
					blocks.append([Vector2(p.x, p.z) + Vector2(cos(rot), -sin(rot)) * 1.68 * sg, 0.36])
			"tent":
				for i in 3:
					for j in 3:
						blocks.append([Vector2(p.x, p.z) + Vector2((i - 1) * 1.0, (j - 1) * 0.95).rotated(-rot), 0.62])
			"fire_pit":
				blocks.append([Vector2(p.x, p.z), 1.05])
				for a3 in [0.9, 2.6, 4.2]:
					blocks.append([Vector2(p.x + cos(a3) * 1.62, p.z - sin(a3) * 1.62), 0.35])
			"firepots":
				blocks.append([Vector2(p.x, p.z), 0.75])
			"lamp_rack":
				for i in 5:
					blocks.append([Vector2(p.x, p.z) + Vector2(cos(rot), -sin(rot)) * (i - 2) * 0.8, 0.4])
			"mill":
				blocks.append([Vector2(p.x, p.z), 2.05])
			"stump":
				# a ring you can look into but not walk into
				blocks.append([Vector2(p.x, p.z), 3.4])
			"wind_harp":
				blocks.append([Vector2(p.x, p.z), 1.6])
			"kite_shed", "lost_house":
				var hw := 2.5
				var hd := 1.3 if pc.k == "kite_shed" else 1.9
				for i in 6:
					for j in 4:
						blocks.append([Vector2(p.x, p.z) + Vector2((i / 5.0 - 0.5) * hw * 2.0, (j / 3.0 - 0.5) * hd * 2.0).rotated(-rot), 0.5])
			"glider":
				for i in 5:
					blocks.append([Vector2(p.x, p.z) + Vector2(cos(rot), -sin(rot)) * (i - 2) * 1.15, 0.55])
			"flag_line":
				for sg in [-1.0, 1.0]:
					blocks.append([Vector2(p.x, p.z) + Vector2(cos(rot), -sin(rot)) * 2.6 * sg, 0.25])
			"cairn":
				blocks.append([Vector2(p.x, p.z), 0.7])
			"band":
				blocks.append([Vector2(p.x, p.z), 1.15])
			"bell_frame":
				for i in 3:
					blocks.append([Vector2(p.x, p.z) + Vector2(cos(rot), -sin(rot)) * (i - 1) * 0.8, 0.7])
			"town_house":
				for i in 5:
					for j in 4:
						blocks.append([Vector2(p.x, p.z) + Vector2((i - 2) * 0.92, (j - 1.5) * 0.92).rotated(-rot) * s, 0.55 * s])
			"town_tower":
				for i in 4:
					for j in 4:
						blocks.append([Vector2(p.x, p.z) + Vector2((i - 1.5) * 0.95, (j - 1.5) * 0.95).rotated(-rot), 0.6])
			"plinth":
				blocks.append([Vector2(p.x, p.z), 1.75])
			"well":
				blocks.append([Vector2(p.x, p.z), 1.05])
			"crystals":
				blocks.append([Vector2(p.x, p.z), 1.25 * s])
			"obelisk":
				blocks.append([Vector2(p.x, p.z), 0.75])
			"tree":
				blocks.append([Vector2(p.x, p.z), 0.45 * s])
			"column":
				blocks.append([Vector2(p.x, p.z), 0.5])
			"rocks":
				blocks.append([Vector2(p.x, p.z), 0.9 * s])
			"crates":
				blocks.append([Vector2(p.x, p.z), 0.8])
			"claw_shell":
				blocks.append([Vector2(p.x, p.z), 0.9 * s])
			"burnt_boat":
				blocks.append([Vector2(p.x, p.z), 1.2])
			"ruin_wall", "palisade":
				var ln: float = pc.get("len", 5.0)
				var dir := Vector2(cos(rot), -sin(rot))
				var n := int(ln / 0.8) + 1
				for i in n:
					var f := (float(i) / maxf(n - 1, 1) - 0.5) * ln
					blocks.append([Vector2(p.x, p.z) + dir * f, 0.45])
			"mast":
				var a2 := Vector2(p.x, p.z)
				var b2: Vector2 = pc.top
				for i in 6:
					blocks.append([a2.lerp(b2, float(i) / 7.0), 0.35])
	for pc in def.pieces:
		blocks.append_array(Levels.solids(pc))
	for b in def.get("blocks", []):
		blocks.append([Vector2(b[0], b[1]), float(b[2])])
	if def.has("under"):
		blocks.append([Vector2(def.boat.x, def.boat.z), 1.35])
	for s in def.get("beams", []):
		blocks.append([s.p, 0.62])
	_props()

# things that come from other models: ships at anchor, boats pulled up, and the light of open fires
var afloat: Array = []
var fire_lights: Array = []
var later: Array = []           # things that are only there once something else has been done
var in_room := false            # under a roof, in a room that stands by itself at the edge of the map
var room_lights: Array = []
var room_was: Array = []

func _props() -> void:
	var today := int(G.state.day)
	blocks.append_array(Folk.stands(id))
	for q in def.get("props", []):
		if today < int(q.get("from", 0)) or today >= int(q.get("until", 9999)):
			continue
		var m := ModelLib.make(str(q.model))
		for part in q.get("hide", []):
			var pn := m.find_child(part, true, false)
			if pn:
				(pn as Node3D).visible = false
		add_child(m)
		if q.get("alive", false):
			ModelLib.set_all(m, "rim", 1.0)
		if q.get("dim", false):
			# only stone, for now
			ModelLib.set_all(m, "glow_boost", 0.0)
		if q.get("whole", false):
			# built to the size it is
			m.position = q.p
			if q.get("ground", false):
				m.position.y = height_at(q.p.x, q.p.z)
		else:
			var hh := Puppet._aabb(m).size.y
			m.scale = Vector3.ONE * float(q.h) / maxf(hh, 0.1)
			m.position = q.p
		if q.get("room", false):
			m.visible = false
			room_nodes.append(m)
		m.rotation.y = deg_to_rad(float(q.get("yaw", 0.0)))
		var act: String = q.get("act", "idle")
		for ap in m.find_children("*", "AnimationPlayer", true, false):
			if ap.has_animation(act):
				ap.get_animation(act).loop_mode = Animation.LOOP_LINEAR
				ap.play(act)
				if q.get("still", false):
					ap.advance(0.1)
					ap.pause()
		if q.get("afloat", false):
			afloat.append(m)
		elif not q.get("free", false):
			blocks.append([Vector2(q.p.x, q.p.z), 1.0])
	for k in ["lamps", "room_lamps"]:
		for f in def.get(k, []):
			var w := OmniLight3D.new()
			w.light_color = f[4] if f.size() > 4 else Color(1.0, 0.74, 0.44)
			w.omni_range = f[3]
			w.light_energy = 1.1 if k == "lamps" else (2.6 if not Places.WHAT[id].has("room") else 3.3)
			w.position = Vector3(f[0], f[1], f[2])
			w.visible = k == "lamps"
			add_child(w)
			if k == "room_lamps":
				room_lights.append(w)
	for f in def.get("fires", []):
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.42, 0.12)
		l.omni_range = f[3]
		l.light_energy = 2.4
		l.position = Vector3(f[0], height_at(f[0], f[1]) + f[2], f[1])
		add_child(l)
		fire_lights.append(l)
	if "heron_door" in st.get("done", []):
		_great_lamp()

# Osk's lamp, once she has lit it
func _great_lamp() -> void:
	for pc in def.pieces:
		if str(pc.k) != "heron_light":
			continue
		var at := Vector3(pc.p.x, height_at(pc.p.x, pc.p.z) + 6.35, pc.p.z)
		var fl := MeshInstance3D.new()
		var fs := SphereMesh.new()
		fs.radius = 0.5
		fs.height = 0.95
		fl.mesh = fs
		fl.material_override = Fx.glow_mat(Color(1.0, 0.78, 0.42), 6.0)
		fl.position = at
		fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(fl)
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.76, 0.44)
		l.omni_range = 15.0
		l.light_energy = 3.2
		l.position = at + Vector3(0, 0.2, 1.6)
		add_child(l)

func height_at(x: float, z: float) -> float:
	return Geo.height_at(ground, x, z)

func cell_of(p: Vector3) -> Vector2i:
	return Vector2i(clampi(roundi((p.x - org.x) / Levels.STEP), 0, nx - 1), clampi(roundi((p.z - org.y) / Levels.STEP), 0, nz - 1))

func cell_pos(c: Vector2i) -> Vector3:
	var x := org.x + c.x * Levels.STEP
	var z := org.y + c.y * Levels.STEP
	return Vector3(x, height_at(x, z), z)

func _blocked(x: float, z: float, pad := 0.25) -> bool:
	for b in blocks:
		if Vector2(x, z).distance_to(b[0]) < float(b[1]) + pad:
			return true
	return false

func _grid() -> void:
	var h: PackedFloat32Array = ground.h
	static_ok.resize(nx * nz)
	cur_ok.resize(nx * nz)
	for j in nz:
		for i in nx:
			var k := j * nx + i
			var y := h[k]
			var steep := 0.0
			for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var ii: int = clampi(i + o.x, 0, nx - 1)
				var jj: int = clampi(j + o.y, 0, nz - 1)
				steep = maxf(steep, absf(h[jj * nx + ii] - y))
			var ok := steep / Levels.STEP < 1.15 and y > Geo.SEABED + 0.5
			if ok and _blocked(org.x + i * Levels.STEP, org.y + j * Levels.STEP, 0.25):
				ok = false
			static_ok[k] = 1 if ok else 0
			cur_ok[k] = 2
	grid = AStarGrid2D.new()
	grid.region = Rect2i(0, 0, nx, nz)
	grid.cell_size = Vector2(1, 1)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()

func _update_grid(force := false) -> void:
	if not force and absf(tide - grid_tide) < 0.03:
		return
	grid_tide = tide
	var h: PackedFloat32Array = ground.h
	for k in nx * nz:
		var ok := static_ok[k] == 1 and h[k] >= tide - Levels.WADE
		var v := 1 if ok else 0
		if cur_ok[k] != v:
			cur_ok[k] = v
			grid.set_point_solid(Vector2i(k % nx, k / nx), not ok)

func cell_ok(c: Vector2i) -> bool:
	if c.x < 0 or c.y < 0 or c.x >= nx or c.y >= nz:
		return false
	return cur_ok[c.y * nx + c.x] == 1

# can someone stand at this point? (creatures keep out of water and away from rock)
func can_stand(p: Vector3, creature := false) -> bool:
	var c := cell_of(p)
	if not cell_ok(c):
		return false
	if _blocked(p.x, p.z, 0.08 if not creature else 0.3):
		return false
	return true

# ---------- the girl, the seal, the boat ----------
func _people() -> void:
	var bp: Vector3 = def.boat
	bp.y = tide
	boat = Puppet.new()
	boat.position = bp
	add_child(boat)
	if under:
		boat.position.y = height_at(bp.x, bp.z)
		boat.setup(null, "copper_bell" if G.moored("divingrig") else "diving_bell", 4.4, 0.8)
		boat.face_moves = false
	else:
		boat.setup(null, "boat_sail", 3.0, 0.0)
	boat.rotation_degrees.y = float(def.get("boat_yaw", 180.0))
	var sp: Vector3 = def.start
	sp.y = height_at(sp.x, sp.z)
	girl = Puppet.new()
	girl.position = sp
	add_child(girl)
	girl.setup(null, "girl", G.SPRITE_H.girl, 0.9)
	if under:
		# Pell's spare helmet, over everything
		var hd := girl.model.find_child("head", true, false)
		if hd:
			hd.add_child(ModelLib.make("girl_helmet"))
	seal = Puppet.new()
	seal.position = sp + Vector3(1.0, 0, 0.6)
	seal.position.y = height_at(seal.position.x, seal.position.z)
	add_child(seal)
	seal.setup(null, "seal_34", G.SPRITE_H.seal, 0.8)
	# the girl's lantern
	lamp = Node3D.new()
	girl.body.add_child(lamp)
	var glow := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.09
	sm.height = 0.18
	glow.mesh = sm
	glow.material_override = Fx.glow_mat(Color(1.0, 0.75, 0.4), 4.0)
	glow.position = Vector3(0.3, 1.25, 0.25)
	lamp.add_child(glow)
	lamp_light = OmniLight3D.new()
	lamp_light.light_color = Color(1.0, 0.75, 0.45)
	lamp_light.omni_range = 4.0
	lamp_light.light_energy = 0.6
	lamp_light.position = Vector3(0.3, 1.4, 0.3)
	lamp.add_child(lamp_light)
	lamp.visible = def.get("danger", false)
	bar = Fx.make_bar(0.9, 0.11)
	bar.visible = false
	fx_root.add_child(bar)
	cam = Cam3D.new()
	add_child(cam)
	cam.keys_pan = false
	cam.follow = girl
	cam.bounds = def.get("view", def.rect)
	cam.dist_target = 27.0
	cam.focus(sp, 27.0)
	cam.snap()
	cam.make_current()

# ---------- things to find ----------
func _items() -> void:
	var done: Array = st.get("done", [])
	var d := int(G.state.day)
	for it in def.items:
		var e: Dictionary = it.duplicate()
		if e.has("after") and not str(e.after) in done:
			later.append(e)
			continue
		var iid: String = e.get("id", "")
		if iid != "" and iid in done:
			if e.t == "lantern":
				e["lit"] = true
				_spawn(e)
			continue
		if e.t == "pet":
			var pk: String = e.pet
			if G.has_pet(pk) or d < int(G.PETS[pk].get("from", 1)):
				continue
		if e.t == "xmark" and not Places.has_map(str(e.from)):
			continue
		_spawn(e)
	var rnd: Dictionary = def.get("random", {})
	for kind in ["glass", "dig"]:
		var spots: Array = rnd.get(kind, []).duplicate()
		var n: int = rnd.get(kind + "_n", 2)
		if kind == "glass" and int(st.visits) > 1:
			n = maxi(1, n - 1)
		for i in n:
			if spots.is_empty():
				break
			var s: Array = spots.pop_at(rng.randi() % spots.size())
			_spawn({"t": kind, "p": Vector2(s[0], s[1])})

const MODELS := {"salvage": "it_salvage", "glass": "it_glass", "dig": "it_dig", "chart": "it_chart", "note": "it_bottle",
	"key": "it_key", "chest": "it_chest", "lantern": "it_lantern", "gather": "wild_urchin", "turn": "it_turntable"}
const VERBS := {"salvage": "Search", "glass": "Pick up", "dig": "Dig", "fish": "Fish", "chart": "Take", "note": "Read",
	"key": "Take", "chest": "Open", "lantern": "Light", "pet": "Befriend", "gather": "Gather", "turn": "Turn", "look": "Look through", "door": "Go in", "sight": "Draw", "xmark": "Dig here", "sunk": "Send the seal"}

func _spawn(e: Dictionary) -> void:
	var p2: Vector2 = e.p
	var n := Node3D.new()
	n.position = Vector3(p2.x, float(e.get("y", height_at(p2.x, p2.y))), p2.y)
	add_child(n)
	e["node"] = n
	var mname: String = e.get("model", MODELS.get(e.t, ""))
	if e.t == "pet":
		mname = str(G.PETS[e.pet].get("model", G.PETS[e.pet].sprite))
	if e.t == "lantern" and e.get("big", false):
		mname = "it_daymark"
	if e.t == "lantern" and e.get("statue", false):
		mname = "it_none"
	if e.t == "lantern" and e.get("receiver", false):
		mname = "it_receiver"
		e["light_at"] = Vector3(0, 1.5, 0)
	elif e.t == "lantern" and e.get("crystal", false):
		mname = "it_crystal_lamp"
		e["light_at"] = Vector3(0, 2.05, 0)
	if e.get("kite", false):
		mname = "it_kitepost"
		e["light_at"] = Vector3(1.5, 4.7, -0.4)
	var pup: Puppet = null
	if mname != "" and mname != "it_none":
		if e.t in ["pet", "gather"] and not mname.begins_with("it_"):
			pup = Puppet.new()
			n.add_child(pup)
			var hh := {"wild_hermit": 0.85, "wavecrab": 0.9, "gull": 1.1, "pet_pebble_puffin": 0.8, "wild_heron": 1.4, "wild_spearcrab": 0.9, "wild_urchin": 0.8, "wild_otter": 0.95, "helmcrab": 0.95, "bellguard": 1.05, "wild_angler": 0.8}
			pup.setup(null, mname, float(hh.get(mname, 0.9)) * (1.15 if e.t == "pet" else 1.0), 0.6)
			pup.rotation.y = rng.randf_range(-0.6, 0.6)
			e["pup"] = pup
			if e.get("cage", false):
				var cg := ModelLib.make("it_cage")
				n.add_child(cg)
				e["model"] = cg
				pup.position = Vector3(0, 0.12, 0)
		elif ModelLib.has(mname):
			var m := ModelLib.make(mname)
			m.rotation.y = rng.randf_range(-0.5, 0.5) if not e.t in ["chest", "part", "xmark", "door"] else 0.0
			n.add_child(m)
			e["model"] = m
		else:
			var mi := MeshInstance3D.new()
			var bx := BoxMesh.new()
			bx.size = Vector3(0.5, 0.4, 0.5)
			mi.mesh = bx
			mi.position.y = 0.2
			n.add_child(mi)
			e["model"] = mi
	if e.t == "lantern":
		var ol := OmniLight3D.new()
		ol.light_color = Color(1.0, 0.72, 0.4)
		ol.omni_range = 7.5 if not e.get("statue", false) else 12.0
		ol.light_energy = 0.0
		var ly := 1.55
		if e.get("big", false):
			ly = 3.0
		ol.position.y = ly
		if e.has("light_at"):
			ol.position = e.light_at
			ly = ol.position.y
		n.add_child(ol)
		e["light"] = ol
		var fl := MeshInstance3D.new()
		var fs := SphereMesh.new()
		fs.radius = 0.13 if not (e.get("big", false) or e.get("statue", false)) else 0.22
		fs.height = fs.radius * 2.4
		fl.mesh = fs
		fl.material_override = Fx.glow_mat(Color(1.0, 0.78, 0.42) if not e.get("crystal", false) else Color(0.80, 0.98, 1.0), 6.0 if not e.get("crystal", false) else 3.0)
		if e.get("crystal", false):
			ol.light_color = Color(1.0, 0.90, 0.70) if under else Color(0.72, 0.95, 1.0)
			ol.omni_range = 11.0
		fl.position = ol.position - Vector3(0, 0.1, 0)
		fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(fl)
		e["flame"] = fl
		_set_lit(e, e.get("lit", false), true)
	if e.t == "sight":
		_pencil(e)
	if e.t in ["glass", "chart", "key", "note", "xmark"] or e.get("way", false):
		var spark := Sprite3D.new()
		spark.texture = Fx.soft_tex()
		spark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		spark.modulate = Color(0.6, 1.0, 0.95, 0.8) if e.t == "glass" else Color(1.0, 0.86, 0.5, 0.8)
		spark.pixel_size = 0.007
		spark.shaded = false
		spark.position = Vector3(0, 0.7 if not e.get("way", false) else 1.1, 0)
		n.add_child(spark)
		e["spark"] = spark
	var lb := Label3D.new()
	lb.font = UI.font("AlegreyaSans-Bold")
	lb.font_size = 54
	lb.pixel_size = 0.006
	lb.outline_size = 14
	lb.outline_modulate = Color(0.03, 0.03, 0.05, 0.9)
	lb.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lb.no_depth_test = true
	lb.shaded = false
	lb.modulate = UI.GOLD
	lb.position.y = (2.0 if e.t != "part" else 1.75) if e.t != "lantern" else (3.6 if e.get("big", false) or e.get("statue", false) else 2.3)
	lb.visible = false
	n.add_child(lb)
	e["label"] = lb
	items.append(e)

func _set_lit(e: Dictionary, on: bool, instant := false) -> void:
	e["lit"] = on
	var ol: OmniLight3D = e.light
	var energy := (2.2 if not e.get("statue", false) else 3.5) * (2.0 if e.get("crystal", false) else 1.0)
	(e.flame as MeshInstance3D).visible = on and not e.get("kite", false)
	if e.get("kite", false) and on:
		_fly_kite(e, instant)
	if instant:
		ol.light_energy = energy if on else 0.0
	else:
		var tw := create_tween()
		tw.tween_property(ol, "light_energy", energy if on else 0.0, 0.8)
	if e.has("model") and e.model is Node3D:
		ModelLib.set_all(e.model, "glow_boost", 1.6 if on else 0.0)
	lit_cache.clear()

# a lamp goes up on a kite's line
func _fly_kite(e: Dictionary, instant: bool) -> void:
	var k := ModelLib.make("kite")
	k.position = Vector3(0, 1.0, 0)
	(e.node as Node3D).add_child(k)
	ModelLib.set_all(k, "glow_boost", 1.8)
	for ap in k.find_children("*", "AnimationPlayer", true, false):
		ap.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
		ap.play("idle")
	if not instant:
		k.scale = Vector3(0.2, 0.05, 0.2)
		create_tween().tween_property(k, "scale", Vector3.ONE, 2.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		Audio.sfx("gust", 0.5)

func lit_spots() -> Array:
	if lit_cache.is_empty():
		for e in items:
			if e.t == "lantern" and e.get("lit", false):
				lit_cache.append((e.node as Node3D).position)
		if lit_cache.is_empty():
			lit_cache.append(Vector3(1e6, 0, 1e6))
	return lit_cache

func _hazards() -> void:
	var statue_lit: bool = "garden_statue" in st.get("done", [])
	if statue_lit:
		return
	for hz in def.get("hazards", []):
		if Folk.keeps_off(id, hz.pts):
			continue
		var h := ExpHazard.new()
		add_child(h)
		h.setup(self, str(hz.k), hz.pts)
		hazards.append(h)

# gulls, crabs, fish and the rest: only there to be looked at
func _ambient_life() -> void:
	var spots := []
	for pc in def.pieces:
		if str(pc.k) in ["rocks", "column", "crates", "mast", "claw_shell", "buoy_light", "broken_light", "burnt_boat", "heron_post", "heron_light", "upturned", "cairn", "band", "stump", "mill", "bell_frame"]:
			spots.append([pc.p.x, pc.p.z, 0.8 * float(pc.get("s", 1.0))])
	var keep_off: Array[Vector3] = [Vector3(def.boat.x, 0, def.boat.z)]
	for it in items:
		keep_off.append((it.node as Node3D).position)
	for b in blocks:
		keep_off.append(Vector3(b[0].x, 0, b[0].y))
	if under:
		life = Deep.new()
		add_child(life)
		life.setup(self)
		return
	life = Life.new()
	add_child(life)
	life.setup({"kind": id, "rect": def.get("view", def.rect), "height": height_at, "tide": func(): return tide, "perches": Life.tops(self, spots),
		"flowers": [], "avoid": keep_off, "cam": cam, "seed": rng.randi()})

# ---------- time, light and tide ----------
func _daylight() -> void:
	if in_room:
		_room_light()
		return
	# a little warm in the morning, clear at midday, golden late on
	var d := 0.0
	if tday < 0.15:
		d = (0.15 - tday) / 0.15 * 0.35
	elif tday > 0.7:
		d = clampf((tday - 0.7) / 0.3, 0.0, 1.0) * 0.75
	if under:
		_deep_light()
		return
	d = Looks.low(id, d)
	var n := Looks.night(id)
	World.sky_light(sky, n, d, float(def.get("fog", 0.0)) * 0.45 * (1.0 - tday * 0.4), true)
	Looks.tint(id, sky)
	life.set_light(n, d)

# everything is blue down here, bluer the further off it is, and black where the ground falls away
func _deep_light() -> void:
	World.sky_light(sky, 0.0, 0.0)
	var e: Environment = sky.env
	var su: DirectionalLight3D = sky.sun
	su.light_color = Color(0.62, 0.95, 0.98)
	su.light_energy = 1.7
	su.rotation_degrees = Vector3(-62, -28, 0)
	e.ambient_light_color = Color(0.20, 0.56, 0.66)
	e.ambient_light_energy = 1.35
	e.ambient_light_sky_contribution = 0.0
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.015, 0.10, 0.15)
	e.fog_light_color = Color(0.035, 0.24, 0.31)
	e.fog_density = 0.0125
	e.fog_height = -0.4
	e.fog_height_density = 0.55
	e.fog_sky_affect = 1.0

func _apply_tide() -> void:
	RenderingServer.global_shader_parameter_set("g_tide", tide)
	if under:
		return
	sea.set_level(tide)
	boat.position.y = tide + 0.05 + sin(t * 1.6) * 0.05
	for m in afloat:
		m.position.y = tide + sin(t * 0.9) * 0.05
		m.rotation.z = sin(t * 0.7) * 0.015
	for i in fire_lights.size():
		fire_lights[i].light_energy = 2.4 + sin(t * 11.0 + i * 2.0) * 0.35 + sin(t * 17.0 + i) * 0.25

func tide_text() -> String:
	if under:
		return "Under forty feet of sea. The tide makes no difference down here."
	var low_now := tide < (World.LOW_TIDE + World.HIGH_TIDE) * 0.5
	var turning := tday > 0.3 and tday < 0.7
	var after := "LOW" if tide_b < 0.0 else "HIGH"
	if turning:
		return "The tide is turning. It will be %s by the afternoon." % after
	if tday <= 0.3:
		return "%s tide. It turns around midday." % ("LOW" if low_now else "HIGH")
	return "%s tide until dusk." % ("LOW" if low_now else "HIGH")

# ---------- input ----------
func _unhandled_input(e: InputEvent) -> void:
	if paused():
		return
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		var it = _item_at(e.position)
		if it != null:
			if girl.position.distance_to((it.node as Node3D).position) < reach(it):
				interact(it)
			else:
				go_to((it.node as Node3D).position, it)
			return
		var p = _ground_at(e.position)
		if p != null:
			go_to(p)
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_E or e.keycode == KEY_SPACE or e.keycode == KEY_ENTER:
			if prompt_item != null:
				interact(prompt_item)
			elif carrying != null:
				puzzle.put_down()
		elif e.keycode == KEY_M:
			Journal.open_isle(game, id)
		elif e.keycode == KEY_ESCAPE:
			game.open_menu()

func _item_at(screen: Vector2):
	var best = null
	var bd := PICK_PX
	for it in items:
		var n: Node3D = it.node
		if not is_instance_valid(n) or not n.visible or it.get("held", false):
			continue
		var hp := n.position + Vector3(0, 0.6, 0)
		if cam.is_position_behind(hp):
			continue
		var d := cam.unproject_position(hp).distance_to(screen)
		if d < bd:
			bd = d
			best = it
	return best

func _ground_at(screen: Vector2):
	var o := cam.project_ray_origin(screen)
	var dir := cam.project_ray_normal(screen)
	var tt := 0.0
	while tt < 200.0:
		var p := o + dir * tt
		var gy := maxf(height_at(p.x, p.z), tide)
		if p.y <= gy:
			return Vector3(p.x, height_at(p.x, p.z), p.z)
		tt += 0.4
	return null

func _nearest_open(c: Vector2i, far := 10):
	if cell_ok(c):
		return c
	for r in range(1, far):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if absi(dx) != r and absi(dy) != r:
					continue
				var q := c + Vector2i(dx, dy)
				if cell_ok(q):
					return q
	return null

var dest := Vector3.ZERO
var repathed := false

func go_to(p: Vector3, it = null, again := false) -> void:
	_cancel_action()
	dest = p
	repathed = again
	var a = _nearest_open(cell_of(girl.position))
	var b = _nearest_open(cell_of(p))
	if a == null or b == null:
		ui.say("She can't get there.", 1.5)
		return
	var ids := grid.get_id_path(a, b, true)
	if ids.is_empty():
		ui.say("She can't get there right now.", 1.5)
		return
	var raw: Array = []
	for c in ids:
		raw.append(cell_pos(c))
	if it == null and b == cell_of(p) and can_stand(p):
		raw.append(p)
	path = _smooth(raw)
	path_i = 0
	target_item = it
	if Vector2i(ids[ids.size() - 1]) != Vector2i(b):
		ui.say("That's as close as she can get.", 1.5)

func _clear_line(a: Vector3, b: Vector3) -> bool:
	var d := a.distance_to(b)
	var n := int(d / 0.25) + 1
	for i in range(1, n + 1):
		var p := a.lerp(b, float(i) / n)
		if not cell_ok(cell_of(p)) or _blocked(p.x, p.z, 0.2):
			return false
	return true

func _smooth(raw: Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	if raw.is_empty():
		return out
	var cur: Vector3 = girl.position
	var i := 0
	while i < raw.size():
		var far := i
		for j in range(raw.size() - 1, i - 1, -1):
			if j - i > 40:
				continue
			if _clear_line(cur, raw[j]):
				far = j
				break
		out.append(raw[far])
		cur = raw[far]
		i = far + 1
	return out

# ---------- interacting ----------
func interact(it: Dictionary) -> void:
	if paused() or not items.has(it) or it.get("lit", false):
		return
	path.clear()
	target_item = null
	_face(it.node.position)
	match str(it.t):
		"salvage":
			_begin(it, 1.6, "Searching")
		"dig":
			_begin(it, 2.4, "Digging")
		"gather":
			_begin(it, 1.0, "Gathering")
		"lantern":
			if it.get("receiver", false):
				ui.say("It is waiting for light from somewhere else.", 2.5)
				return
			if not _requirements(it):
				return
			_begin(it, 1.3, "Lighting")
		"glass":
			_take_glass(it)
		"chart", "key", "note":
			_take_once(it)
		"chest":
			if not _requirements(it):
				return
			_begin(it, 0.9, "Opening")
		"fish":
			_fish(it)
		"pet":
			if not _requirements(it):
				return
			if it.get("cage", false) and not it.get("opened", false):
				it["opened"] = true
				Audio.sfx("light")
				for ap in (it.model as Node3D).find_children("*", "AnimationPlayer", true, false):
					if ap.has_animation("open"):
						ap.get_animation("open").loop_mode = Animation.LOOP_NONE
						ap.play("open")
			_befriend(it)
		"sight":
			_begin(it, 1.9, "Drawing")
		"xmark":
			_begin(it, 3.2, "Digging")
		"sunk":
			_send_seal(it)
		"part":
			puzzle.use(it)
		"turn":
			beams.turn(it)
		"look":
			_look_through(it)
		"door":
			_through(it)
		"event":
			if float(it.dur) > 0.0:
				_begin(it, float(it.dur), "")
			else:
				it.cb.call(it)

# a door: she comes out somewhere else on the map, and the light changes with her
func _through(it: Dictionary) -> void:
	if busy:
		return
	busy = true
	path.clear()
	target_item = null
	Audio.sfx("page")
	await game.get_parent()._fade(1.0, 0.35)
	in_room = bool(it.get("into", false))
	seal_post = null
	seal_job = {}
	if in_room and stranded:
		# nobody has to be towed out of a room: it is looked at again when she comes out
		stranded = false
		ui.set_stranded(false)
	for rn in room_nodes:
		rn.visible = in_room
	var env: Environment = sky.env
	if in_room:
		room_was = [env.background_mode, env.ambient_light_source]
	elif not room_was.is_empty():
		env.background_mode = room_was[0]
		env.ambient_light_source = room_was[1]
	var to: Vector2 = it.to
	girl.position = Vector3(to.x, height_at(to.x, to.y), to.y)
	if not can_stand(girl.position):
		# the water may have come up while she was in there
		var free = _nearest_open(cell_of(girl.position), 30)
		if free != null:
			girl.position = cell_pos(free)
	seal.position = Vector3(to.x + 0.9, height_at(to.x + 0.9, to.y + 0.7), to.y + 0.7)
	for l in room_lights:
		l.visible = in_room
	if sea:
		sea.visible = not in_room
	RenderingServer.global_shader_parameter_set("g_snow", float(def.get("snow", 0.0)) if not in_room else 0.0)
	for fall in [snowfall, drift, streaks]:
		if fall:
			fall.visible = not in_room
	boat.visible = not in_room
	life.visible = not in_room
	for a in ambient:
		if a.has("cloud"):
			(a.cloud as Node3D).visible = not in_room
	cam.bounds = def.room if in_room else def.get("view", def.rect)
	cam.dist_target = 16.4 if in_room else 27.0
	cam.focus(girl.position, cam.dist_target)
	cam.snap()
	_daylight()
	ui.place.text = str(Places.WHAT.get(id, {}).get("room", {}).get("name", "The Library")) if in_room else str(def.name)
	if carrying != null:
		carrying["room"] = in_room
	await game.get_parent()._fade(0.0, 0.35)
	busy = false
	if in_room and it.has("first") and not "in_" + id in st.done:
		st.done.append("in_" + id)
		ui.add_find(str(it.place), UI.GOLD)
		_note_dialog(str(it.place), str(it.first))

# now and then a drip, a creak, a frog
var air_t := 2.0
func _air(delta: float) -> void:
	air_t -= delta
	if air_t > 0.0:
		return
	air_t = randf_range(2.2, 6.0)
	var what: Array = Places.WHAT.get(id, {}).get("room", {}).get("air", [])
	if not what.is_empty():
		var a: Array = what[randi() % what.size()]
		Audio.sfx(str(a[0]), float(a[1]), float(a[2]) * randf_range(0.94, 1.06))

# no sky in here, only the lamps
func _room_light() -> void:
	World.sky_light(sky, 1.0, 0.0)
	var e: Environment = sky.env
	var su: DirectionalLight3D = sky.sun
	su.light_color = Color(0.78, 0.80, 1.0)
	su.light_energy = 0.35 if room_nodes.is_empty() else 0.62
	su.visible = true
	(sky.moon as DirectionalLight3D).visible = false
	su.rotation_degrees = Vector3(-70, -20, 0)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.62, 0.56, 0.60)
	e.ambient_light_energy = 0.55 if room_nodes.is_empty() else 0.95
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.004, 0.005, 0.012)
	e.fog_density = 0.0

# the telescope: it shows where everything worth digging for on this island is
func _look_through(it: Dictionary) -> void:
	var n := 0
	for e in items:
		if e.t in ["dig", "salvage", "glass"] and not e.has("spotted"):
			e["spotted"] = true
			var s := Sprite3D.new()
			s.texture = Fx.soft_tex()
			s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			s.modulate = Color(1.0, 0.86, 0.5, 0.9)
			s.pixel_size = 0.011
			s.no_depth_test = true
			s.shaded = false
			s.position = Vector3(0, 1.1, 0)
			(e.node as Node3D).add_child(s)
			n += 1
	if it.has("id") and not str(it.id) in st.done:
		st.done.append(str(it.id))
	Audio.sfx("page")
	fx.sparks((it.node as Node3D).position + Vector3(0, 1.4, 0), Color(1.0, 0.86, 0.5))
	if n > 0:
		ui.say("She looks all round, slowly. There are %d things out there somebody has dropped. She puts a finger on each of them." % n, 4.0)
	else:
		ui.say("Mud. A heron. A crocodile, pretending to be mud. And a long way out, one light that does not flicker.", 4.0)

func _face(p: Vector3) -> void:
	var d := p - girl.position
	if Vector2(d.x, d.z).length() > 0.05:
		girl.yaw_target = atan2(d.x, d.z)

func _requirements(it: Dictionary) -> bool:
	var done: Array = st.done
	if it.has("needs_key") and not str(it.needs_key) in done:
		_note_dialog("Locked", it.get("locked", "It's locked."))
		return false
	if it.has("needs_solved") and not str(it.needs_solved) in done:
		_note_dialog("Not Yet", str(it.locked))
		return false
	if it.has("needs_all"):
		var short := 0
		for k in it.needs_all:
			if not str(k) in done:
				short += 1
		if short > 0:
			_note_dialog("Not yet", it.get("locked", "Something is missing.") + "\n\n(%d still to find.)" % short)
			return false
	if it.has("needs_lit"):
		var missing := 0
		for l in it.needs_lit:
			if not str(l) in done:
				missing += 1
		if missing > 0:
			var txt: String = it.get("locked", "It won't open.")
			if it.needs_lit.size() > 1:
				txt += ("\n\n(%d of %d kites still on the ground.)" if def.has("gusts") else ("\n\n(%d of %d crystals still dark.)" if under or def.has("beams") else "\n\n(%d of %d lanterns still dark.)")) % [missing, it.needs_lit.size()]
			_note_dialog("Not Yet", txt)
			return false
	return true

func _begin(it: Dictionary, dur: float, verb: String) -> void:
	if not action.is_empty() and is_same(action.it, it):
		return
	var near_seal := seal.position.distance_to(it.node.position) < 3.0
	if it.t == "dig" and near_seal:
		dur *= 0.55
	if it.t == "salvage" and near_seal:
		dur *= 0.75
	if it.t in ["dig", "xmark"] and Places.kit("spade"):
		dur *= 0.5
	action = {"it": it, "t": 0.0, "dur": dur, "verb": verb}
	girl.face_idle = false
	bar.visible = true
	bar.ratio = 0.0
	bar.queue_redraw()
	girl.set_sprite(it.get("pose", {"lantern": "girl_point", "chest": "girl_point", "gather": "girl_pick", "sight": "girl_point", "part": "girl_dig"}.get(str(it.t), "girl_dig")))
	if verb != "":
		ui.say(verb + "...", dur)
	if it.t == "dig" and near_seal:
		seal.set_sprite("seal_cheer")

func _cancel_action() -> void:
	if action.is_empty():
		return
	action = {}
	girl.face_idle = true
	bar.visible = false
	girl.set_sprite("girl")
	seal.set_sprite("seal_34")

func _finish_action() -> void:
	var it: Dictionary = action.it
	action = {}
	girl.face_idle = true
	bar.visible = false
	girl.set_sprite("girl")
	seal.set_sprite("seal_34")
	var at: Vector3 = (it.node as Node3D).position + Vector3(0, 1.0, 0)
	match str(it.t):
		"salvage":
			var b := roundi(rng.randi_range(10, 18) * (1.33 if Places.kit("satchel") else 1.0))
			_loot({"brass": b}, at)
			if rng.randf() < 0.14:
				_loot({"glass": 1}, at + Vector3(0, 0.4, 0))
			Audio.sfx("gather")
			_remove(it)
		"dig":
			var r := rng.randf()
			if r < 0.5:
				_loot({"brass": rng.randi_range(12, 24)}, at)
				ui.say("Buried coins, green with age.")
			elif r < 0.72:
				_loot({"glass": 1}, at)
				ui.say("A lump of sea glass in the sand.")
			elif r < 0.84:
				_loot({"brass": 38}, at)
				ui.say("An old brass coin pouch!")
			elif Places.kit("spade"):
				_loot({"brass": rng.randi_range(10, 18)}, at)
				ui.say("The green spade brings up a handful of old brass buttons.")
			else:
				fx.text(at, "just shells", Color(0.85, 0.85, 0.8), 18)
				ui.say("Only shells. The seal looks disappointed.")
			Audio.sfx("gather")
			fx.puff(it.node.position + Vector3(0, 0.2, 0), Color(0.85, 0.78, 0.62, 0.9), 10, 0.6)
			_remove(it)
		"gather":
			_gather(it, at)
		"lantern":
			_light(it)
		"chest":
			_open(it)
		"sight":
			_draw_it(it)
		"xmark":
			_dig_up(it)
		"part":
			puzzle.did(it)
		"event":
			it.cb.call(it)

func _gather(it: Dictionary, at: Vector3) -> void:
	var what: String = it.get("what", str(it.get("model", "")))
	match what:
		"wild_urchin":
			if rng.randf() < 0.35:
				_loot({"glass": 1}, at)
			else:
				_loot({"brass": 7}, at)
			ui.say("Spines shed by a sea urchin.")
		"wild_spearcrab":
			_loot({"brass": rng.randi_range(8, 14)}, at)
			ui.say("An old moulted shell. The trader pays for those.")
		"pear":
			_loot({"brass": rng.randi_range(12, 18)}, at)
			ui.say("A golden pear. The seal has one as well.")
		"nest":
			if rng.randf() < 0.65:
				_loot({"glass": 1}, at)
				ui.say("The nest is lined with sea glass.")
			else:
				_loot({"brass": 10}, at)
				ui.say("Bits of brass woven into the nest.")
		_:
			_loot({"brass": 6}, at)
	Audio.sfx("gather")
	_remove(it)

func _take_glass(it: Dictionary) -> void:
	var two := Places.kit("penny") and rng.randf() < 0.35
	_loot({"glass": 2 if two else 1}, (it.node as Node3D).position + Vector3(0, 0.8, 0))
	ui.say("Sea glass!" if not two else "Sea glass! And another piece, underneath.")
	Audio.sfx("gather")
	_remove(it)

func _take_once(it: Dictionary) -> void:
	_mark(it)
	Audio.sfx("page")
	match str(it.t):
		"chart":
			bag.charts = int(bag.charts) + 1
			got.append("A new chart")
			ui.add_find("A chart", UI.GOLD)
			ui.refresh()
			_remove(it)
			_note_dialog("A Chart", str(it.text) + "\n\n+1 Chart. Charts let the boat explore new waters.")
		"key":
			var kn := "The Captain's key" if id == "wreck" else "A key"
			got.append(kn)
			ui.add_find(kn, UI.GOLD)
			_remove(it)
			_note_dialog("A Key", str(it.text))
		"note":
			_keep_note(str(it.note))
			var info: Dictionary = Places.note(str(it.note))
			_remove(it)
			_note_dialog(str(info.title), str(info.text) + "\n\n(Kept in the Journal.)")

func _keep_note(nid: String) -> void:
	if not G.state.has("journal"):
		G.state.journal = []
	if not nid in G.state.journal:
		G.state.journal.append(nid)
	ui.add_find("Note: " + str(Places.note(nid).title), Color(0.85, 0.9, 1.0))

func _light(it: Dictionary) -> void:
	_mark(it)
	_set_lit(it, true)
	Audio.sfx("reveal")
	var p: Vector3 = (it.node as Node3D).position
	var lp: Vector3 = p + (it.light as OmniLight3D).position
	fx.sparks(lp, Color(1.0, 0.85, 0.5))
	flash_light(lp, 9.0, 5.0, Color(1.0, 0.8, 0.5), 0.9)
	for h in hazards:
		if is_instance_valid(h) and h.position.distance_to(p) < 5.0:
			h.scare(p)
	if it.get("statue", false):
		got.append("The stone lady's lamp is lit")
		ui.add_find("The statue's lamp is lit", UI.GOLD)
		for h in hazards:
			if is_instance_valid(h):
				h.cleanse()
		Audio.sfx("fanfare")
		_note_dialog("The Garden Remembers", "Warm light pours from the stone lady's lamp across the whole garden. The corrupted crabs shudder, their violet glow flickers out, and they crumble into ordinary shells.\n\nBehind the statue, something heavy grinds open.")
		return
	# how many of a set are lit now
	var sets := 0
	var total := 0
	for e in items:
		if e.t == "chest" and e.has("needs_lit") and str(it.get("id", "")) in e.needs_lit:
			total = e.needs_lit.size()
			for l in e.needs_lit:
				if str(l) in st.done:
					sets += 1
	if total > 1:
		ui.say(("A lamp is up in the wind. (%d of %d)" if it.get("kite", false) else ("The crystal wakes. Something further up hums. (%d of %d)" if it.get("receiver", false) else "The lamp wakes, and the street with it. (%d of %d)" if it.get("crystal", false) else "A lantern burns again. (%d of %d)")) % [sets, total], 3.0)
	else:
		ui.say("The old lantern burns again.", 3.0)
	ui.add_find("Flew a kite lamp" if it.get("kite", false) else ("Woke a crystal" if it.get("receiver", false) else "Woke a street lamp" if it.get("crystal", false) else "Lit an old lantern"), Color(1.0, 0.85, 0.55))

func _open(it: Dictionary) -> void:
	_mark(it)
	Audio.sfx("fanfare")
	var m = it.get("model")
	if m is Node3D:
		var ap: AnimationPlayer = null
		for a in (m as Node3D).find_children("*", "AnimationPlayer", true, false):
			ap = a
			break
		if ap and ap.has_animation("open"):
			ap.get_animation("open").loop_mode = Animation.LOOP_NONE
			ap.play("open")
	var p: Vector3 = (it.node as Node3D).position
	fx.sparks(p + Vector3(0, 0.8, 0), Color(1.0, 0.85, 0.5))
	flash_light(p + Vector3(0, 1.0, 0), 6.0, 4.0, Color(1.0, 0.8, 0.5), 0.8)
	if str(it.get("id", "")) == "heron_door":
		_great_lamp()
	var loot: Dictionary = it.get("loot", {})
	_loot(loot, p + Vector3(0, 1.2, 0))
	var lines: Array = []
	for k in loot:
		lines.append("+%d %s" % [int(loot[k]), {"brass": "brass", "glass": "sea glass", "charts": "chart"}.get(k, k)])
	var title := "Found!"
	var txt: String = it.get("open_text", "Inside:")
	if it.has("note"):
		_keep_note(str(it.note))
	if it.has("relic"):
		var rid: String = it.relic
		if not G.has_relic(rid):
			G.state.relics.append(rid)
		var info: Dictionary = Levels.RELICS[rid]
		title = info.name
		lines.append("\nRelic: %s\n%s" % [info.name, info.desc])
		got.append("Relic: " + str(info.name))
		ui.add_find("Relic: " + str(info.name), UI.GOLD)
	if it.has("map"):
		got.append("A map with a cross on it")
		ui.add_find("A map with a cross on it", UI.GOLD)
		_map_dialog(str(it.map), txt + "\n" + "   ".join(lines))
	else:
		_note_dialog(title, txt + "\n" + "\n".join(lines))
	if not (m is Node3D):
		_remove(it, false)
	else:
		it.label.visible = false
		items.erase(it)
		if prompt_item == it:
			prompt_item = null

func _mark(it: Dictionary) -> void:
	var iid: String = it.get("id", "")
	if iid != "" and not iid in st.done:
		st.done.append(iid)
	for e in later.duplicate():
		if str(e.after) == iid:
			later.erase(e)
			_spawn(e)

func _remove(it: Dictionary, shrink := true) -> void:
	items.erase(it)
	var n: Node3D = it.node
	if prompt_item == it:
		prompt_item = null
	if not shrink:
		n.queue_free()
		return
	var lb: Label3D = it.label
	lb.visible = false
	var tw := create_tween()
	tw.tween_property(n, "scale", Vector3(0.01, 0.01, 0.01), 0.35)
	tw.tween_callback(n.queue_free)

func _loot(l: Dictionary, at: Vector3) -> void:
	var y := 0.0
	for k in l:
		var v := int(l[k])
		if v <= 0:
			continue
		bag[k] = int(bag.get(k, 0)) + v
		var col := UI.GOLD if k == "brass" else (Color(0.55, 1.0, 0.92) if k == "glass" else Color(1.0, 0.9, 0.7))
		fx.text(at + Vector3(0, y, 0), "+%d %s" % [v, {"brass": "brass", "glass": "glass", "charts": "chart"}.get(k, k)], col, 20)
		y += 0.45
	ui.refresh()

func _note_dialog(title: String, text: String) -> void:
	var v := hud.dialog(title, 600)
	var l := UI.ink(text, 20)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(l)
	hud.button_row(v, [UI.button("Good", func(): hud.close(v), true, 160)])

func _fish(it: Dictionary) -> void:
	girl.set_sprite("girl_cast")
	var v := hud.dialog("Fishing", 640)
	v.add_child(UI.ink("The girl casts off the rocks. Stop the needle in the glowing band. Two hits out of three lands the catch. (Click or press Space.)", 19))
	var band := 0.15 + (0.05 if G.has_pet("kelpeel") else 0.0)
	var mg := Minigame.new()
	mg.setup(1.1, band)
	v.add_child(mg)
	_remove(it, false)
	var res := [0]
	mg.finished.connect(func(ok: bool): res[0] = 1 if ok else 2)
	while res[0] == 0:
		await get_tree().process_frame
	await get_tree().create_timer(0.4).timeout
	var mg_clean := mg.hits_list == [true, true]
	hud.close(v)
	girl.set_sprite("girl")
	var at := girl.position + Vector3(0, 1.4, 0)
	if res[0] == 2:
		ui.say("It got away.")
		return
	game.requests.note("fish")
	if rng.randf() < 0.18:
		_loot({"glass": 1}, at)
		ui.say("Nothing on the hook but weed, and in the weed, a piece of sea glass.")
	else:
		var c := Catch.land(rng, mg_clean)
		_loot({"brass": c.brass, "glass": c.glass}, at)
		ui.say(Catch.line(c), 4.0)
		if c.fresh:
			ui.add_find("A new fish: " + str(Catch.FISH[c.id].name), UI.TEAL)
			Audio.sfx("fanfare", 0.6)
		if c.prize != "":
			ui.add_find("%d kinds of fish. %s" % [Catch.kinds(), c.prize], UI.GOLD)
	Audio.sfx("gather")

func _befriend(it: Dictionary) -> void:
	var p: String = it.pet
	if not G.state.station:
		_note_dialog(G.PETS[p].name, "The %s seems curious about the girl and the seal. It would come home with them, but there is nowhere to keep it yet.\n\nBuild the Pet Station at home (Buildings), then come back." % G.PETS[p].name)
		return
	busy = true
	await game._catch(p)
	busy = false
	if G.has_pet(p):
		got.append("New friend: " + str(G.PETS[p].name))
		ui.add_find("Befriended: " + str(G.PETS[p].name), UI.TEAL)
		_mark(it)
		_remove(it)
	else:
		ui.say("It scuttles off a little way. Try again.")

# ---------- what only the seal can reach ----------
# a few things a day lie on the bottom, close in: you can see them glint
func _sunk() -> void:
	var spots: Array = []
	var h: PackedFloat32Array = ground.h
	home_cell = cell_of(Vector3(def.start.x, 0, def.start.z))
	_walk_high()
	for tries in 900:
		if spots.size() >= (3 if Places.kit("whistle") else 2):
			break
		var i := rng.randi_range(4, nx - 5)
		var j := rng.randi_range(4, nz - 5)
		var y := h[j * nx + i]
		var p := Vector2(org.x + i * Levels.STEP, org.y + j * Levels.STEP)
		if y > World.LOW_TIDE - 0.55 or in_view(p) == false or p.distance_to(Vector2(def.boat.x, def.boat.z)) < 3.5:
			continue
		var near := false
		for o in [Vector2i(9, 0), Vector2i(-9, 0), Vector2i(0, 9), Vector2i(0, -9), Vector2i(6, 6), Vector2i(-6, 6), Vector2i(6, -6), Vector2i(-6, -6)]:
			var c := Vector2i(clampi(i + o.x, 0, nx - 1), clampi(j + o.y, 0, nz - 1))
			if _high_ok.has(c) and h[c.y * nx + c.x] < 2.3:
				near = true
		if not near or _blocked(p.x, p.y, 0.9) or spots.any(func(q): return p.distance_to(q) < 9.0):
			continue
		spots.append(p)
		_spawn({"t": "sunk", "p": p, "y": tide, "reach": 5.4, "model": "it_none"})

func in_view(p: Vector2) -> bool:
	return (def.get("view", def.rect) as Rect2).grow(-5.0).has_point(p)

const SUNK := ["A brass tap.", "Half a cannonball. The other half is still down there, he says.", "A doorknob with a sea horse on it.", "A dinner fork, very bent.", "The number 4.", "A ship's button as big as a biscuit.",
	"One roller skate. Brass wheels.", "A key to something.", "A small bell with no clapper.", "A tin soldier who has seen things.", "The lid of somebody's best teapot.", "A trumpet, full of shrimps. He put the shrimps back."]

func _send_seal(it: Dictionary) -> void:
	if not seal_job.is_empty() or seal_post != null:
		ui.say("He is busy.", 1.6)
		return
	seal_job = {"it": it, "step": "out", "t": 0.0}
	it.label.visible = false
	girl.set_sprite("girl_point")
	get_tree().create_timer(0.9).timeout.connect(func(): if is_instance_valid(girl) and action.is_empty(): girl.set_sprite("girl"))
	Audio.sfx("seal", 0.8)
	ui.say("Off he goes.", 1.6)

func _fetch(delta: float) -> void:
	var it: Dictionary = seal_job.it
	var fast := 2.0 if Places.kit("whistle") else 1.0
	var to: Vector3 = (it.node as Node3D).position if seal_job.step != "back" else girl.position + Vector3(sin(girl.yaw), 0, cos(girl.yaw)) * 1.1
	var d := to - seal.position
	d.y = 0
	var gy := height_at(seal.position.x, seal.position.z)
	var swims := tide - gy > 0.25
	if seal_job.step == "down":
		seal_job.t = float(seal_job.t) + delta * fast
		seal.position.y = tide - 0.3 - minf(1.0, float(seal_job.t) * 2.4) * 1.5
		seal.visible = float(seal_job.t) < 0.35
		if float(seal_job.t) > 1.9:
			seal_job.step = "back"
			seal.visible = true
			Audio.sfx("splash", 0.7)
			fx.ring(Vector3(seal.position.x, tide, seal.position.z), 1.6, Color(0.9, 1.0, 1.0, 0.9), 0.8)
		return
	seal.position += d.normalized() * minf((5.4 if swims else 4.4) * fast * delta, d.length())
	seal.position.y = tide - 0.3 if swims else gy
	seal.set_sprite("seal_float" if swims else "seal_34")
	if d.length() > 0.3:
		return
	if seal_job.step == "out":
		seal_job.step = "down"
		Audio.sfx("splash", 0.8)
		fx.ring(Vector3(seal.position.x, tide, seal.position.z), 1.8, Color(0.9, 1.0, 1.0, 0.9), 0.8)
	else:
		seal_job = {}
		var at := seal.position + Vector3(0, 1.0, 0)
		var better := 1.4 if Places.kit("whistle") else 1.0
		var r := rng.randf()
		if r < 0.25 * better:
			_loot({"glass": 1}, at)
			ui.say("He puts it down very gently on her boot. Sea glass.", 3.0)
		else:
			_loot({"brass": roundi(rng.randi_range(8, 18) * better)}, at)
			ui.say(SUNK[rng.randi() % SUNK.size()] + " The seal is extremely proud.", 3.5)
		Audio.sfx("gather")
		game.requests.note("sunk")
		_remove(it)

# everything worth digging for, seen from far off
func _point_out() -> void:
	for e in items:
		if e.t in ["dig", "salvage", "glass", "sunk"] and not e.has("spotted"):
			e["spotted"] = true
			var s := Sprite3D.new()
			s.texture = Fx.soft_tex()
			s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			s.modulate = Color(1.0, 0.86, 0.5, 0.75)
			s.pixel_size = 0.009
			s.no_depth_test = true
			s.shaded = false
			s.position = Vector3(0, 1.0, 0)
			(e.node as Node3D).add_child(s)

# ---------- the sketchbook ----------
static var _pencil_tex: Texture2D

# a small pencil in the air where there is something worth drawing
func _pencil(e: Dictionary) -> void:
	if _pencil_tex == null:
		_pencil_tex = Journal.svg('<g transform="rotate(38 32 32)"><rect x="26" y="8" width="12" height="38" fill="#e9b44c" stroke="#3a2410" stroke-width="2.5"/><rect x="26" y="4" width="12" height="7" rx="2" fill="#c8553d" stroke="#3a2410" stroke-width="2.5"/><path d="M26 46 L32 60 L38 46 Z" fill="#f3dfb8" stroke="#3a2410" stroke-width="2.5" stroke-linejoin="round"/><path d="M30 55 L32 60 L34 55 Z" fill="#3a2410"/></g>', Vector2(64, 64), 1.5)
	var s := Sprite3D.new()
	s.texture = _pencil_tex
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	s.pixel_size = 0.62 / maxf(1.0, _pencil_tex.get_width())
	s.shaded = false
	s.position = Vector3(0, 1.45, 0)
	(e.node as Node3D).add_child(s)
	e["mark"] = s

func _draw_it(it: Dictionary) -> void:
	_mark(it)
	var n := Places.drawn()
	Audio.sfx("page")
	got.append("Drew: " + str(it.title))
	ui.add_find("Drew: " + str(it.title), Color(1.0, 0.93, 0.75))
	_remove(it)
	var v := hud.dialog(str(it.title), 620)
	v.add_child(_paper_pic(Places.sketch(str(it.id)), 300))
	var l := UI.ink(str(it.text), 20)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(l)
	var c := UI.ink("Sketchbook: %d of %d" % [n, Places.all_sights()], 16)
	c.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(c)
	for p in Places.PRIZES:
		if int(p.n) == n:
			var w := UI.ink(str(p.text), 19, "AlegreyaSans-Bold")
			w.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			v.add_child(w)
			if p.has("light"):
				Places.brighten(int(p.light))
			if p.has("loot"):
				_loot(p.loot, girl.position + Vector3(0, 1.6, 0))
			Audio.sfx("fanfare", 0.8)
			got.append("%d drawings in the sketchbook" % n)
	hud.button_row(v, [UI.button("Good", func(): hud.close(v), true, 160)])
	game.requests.note("sketch")

static func _paper_pic(tex: Texture2D, h: int) -> Control:
	var r := TextureRect.new()
	r.texture = tex
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = Vector2(0, h)
	return r

# ---------- maps ----------
func _map_dialog(src: String, text: String) -> void:
	var v := hud.dialog("A Map with a Cross on It", 640)
	var l := UI.ink(text, 18)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(l)
	var c := CenterContainer.new()
	c.add_child(Journal.treasure_map(src, 380.0))
	v.add_child(c)
	var t := UI.ink("%s. \"%s\"" % [str(Levels.DEFS[Places.TREASURE[src].isle].name), str(Places.TREASURE[src].clue)], 19, "AlegreyaSans-Bold")
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	hud.button_row(v, [UI.button("Good", func(): hud.close(v), true, 160)])

func _dig_up(it: Dictionary) -> void:
	var tr: Dictionary = Places.TREASURE[it.from]
	_mark(it)
	var p: Vector3 = (it.node as Node3D).position
	Audio.sfx("fanfare")
	fx.puff(p + Vector3(0, 0.2, 0), Color(0.85, 0.78, 0.62, 0.9), 16, 0.8)
	fx.sparks(p + Vector3(0, 0.9, 0), Color(1.0, 0.85, 0.5))
	flash_light(p + Vector3(0, 1.0, 0), 7.0, 4.0, Color(1.0, 0.8, 0.5), 0.9)
	_remove(it)
	boots = Places.kit("boots")
	if tr.has("light"):
		Places.brighten(int(tr.light))
	if tr.has("loot"):
		_loot(tr.loot, p + Vector3(0, 1.2, 0))
	got.append(str(tr.what))
	ui.add_find(str(tr.what), UI.GOLD)
	_note_dialog(str(tr.what), str(tr.text) + "\n\n" + str(tr.does))
	game.requests.note("treasure")

# ---------- danger ----------
func hit_by(h) -> void:
	if invuln > 0.0:
		return
	invuln = 2.2
	var away: Vector3 = girl.position - h.position
	away.y = 0
	knock = away.normalized() * 6.0
	var lost := int(ceil(int(bag.brass) * 0.25))
	if int(bag.brass) > 0 and Places.kit("hat"):
		ui.say("%s! It knocks her flat, but the hat stays on, and so does what is in it." % _called(h.kind), 3.0)
	elif int(bag.brass) > 0:
		lost = maxi(lost, mini(5, int(bag.brass)))
		bag.brass = int(bag.brass) - lost
		fx.text(girl.position + Vector3(0, 1.8, 0), "-%d brass" % lost, Color(0.85, 0.6, 1.0), 22)
		ui.say("%s! She drops %d brass in the scramble." % [_called(h.kind), lost], 3.0)
	else:
		ui.say("%s! It knocks her flat." % _called(h.kind), 3.0)
	cam.shake = 0.7
	Audio.sfx("hurt")
	fx.puff(girl.position + Vector3(0, 0.5, 0), Color(0.55, 0.3, 0.8, 0.8), 10, 0.6)
	_cancel_action()
	path.clear()
	ui.refresh()

static func _called(kind: String) -> String:
	return {"suit": "An empty diving suit", "glassback": "A Glassback", "splinter": "A splinter of dark crystal", "raider": "A raider"}.get(kind, "A corrupted " + kind)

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

# ---------- going home ----------
func ask_home() -> void:
	if paused():
		return
	var v := hud.dialog("Sail Home?" if not under else "Go Up?", 520)
	var txt := "Load the bag into the boat and sail back to the lighthouse?" if not under else "Climb into the bell, tug the line, and go home with what is in the bag?"
	if tday < 0.6:
		txt += " There is still plenty of daylight." if not under else " There is still plenty of air."
	v.add_child(UI.ink(txt, 20))
	hud.button_row(v, [UI.button("Keep exploring", func(): hud.close(v)), UI.button("Sail home" if not under else "Go up", func(): hud.close(v); end_trip(), true)])

static func feather_k() -> float:
	return (1.0 if not G.has_relic("feather") else (1.4 if G.woken("feather") else 1.15)) + (0.1 if Places.kit("jam") else 0.0)

func end_trip() -> void:
	if ended:
		return
	ended = true
	_cancel_action()
	var mult := 1.2 * feather_k()
	var brass := int(round(int(bag.brass) * mult))
	var result := {"brass": brass, "glass": int(bag.glass), "charts": int(bag.charts), "got": got,
		"raw_brass": int(bag.brass), "place": def.name}
	finished.emit(result)

# ---------- every frame ----------
func _process(delta: float) -> void:
	if not live:
		return
	t += delta
	if not under:
		boat.position.y = tide + 0.05 + sin(t * 1.6) * 0.05
	if puzzle:
		puzzle.carry()
	if Engine.get_process_frames() % 12 == 0:
		life.set_walkers([girl.position, seal.position])
	for it in items:
		if it.has("spark"):
			var sp: Sprite3D = it.spark
			var k := 0.5 + 0.5 * sin(t * 3.0 + (it.node as Node3D).position.x)
			sp.modulate.a = 0.3 + 0.55 * k
			sp.position.y = 0.6 + k * 0.15
		if it.has("mark"):
			# it bobs, and is not there from far away
			var pm: Sprite3D = it.mark
			pm.position.y = 1.45 + sin(t * 2.2 + (it.node as Node3D).position.x) * 0.07
			pm.modulate.a = 1.0 - smoothstep(9.0, 15.0, (it.node as Node3D).position.distance_to(girl.position))
		if it.t == "sunk" and t >= float(it.get("next_ring", 0.0)) and not get_tree().paused:
			it["next_ring"] = t + 1.7
			(it.node as Node3D).position.y = tide
			var gp: Vector3 = (it.node as Node3D).position
			fx.ring(Vector3(gp.x, tide + 0.02, gp.z), 0.7, Color(1.0, 0.92, 0.6, 0.85), 1.1)
			if seal_job.is_empty() or seal_job.it != it:
				fx.sparks(Vector3(gp.x, tide + 0.1, gp.z), Color(1.0, 0.92, 0.65))
		if it.t == "fish" and t >= float(it.get("next_ring", 0.0)) and not get_tree().paused:
			it["next_ring"] = t + 2.2
			var fp: Vector3 = (it.node as Node3D).position
			var face: Vector2 = it.get("face", Vector2(0, 1))
			var wp := fp + Vector3(face.x, 0, face.y).normalized() * 2.2
			fx.ring(Vector3(wp.x, tide, wp.z), 0.9, Color(0.85, 1.0, 1.0, 0.8), 1.0)

func _physics_process(delta: float) -> void:
	if ended or not live:
		return
	if paused():
		return
	# it is always a little later out there than it feels in here
	tday = minf(1.0, tday + delta * (0.3 if in_room else 1.0) / day_len)
	_daylight()
	var k := smoothstep(0.35, 0.65, tday)
	tide = lerpf(tide_a, tide_b, k)
	_apply_tide()
	grid_tick -= delta
	if grid_tick <= 0.0:
		grid_tick = 0.5
		_update_grid()
	invuln = maxf(0.0, invuln - delta)
	girl.visible = invuln <= 0.0 or fmod(invuln, 0.2) < 0.13
	# raising the lantern
	var want: bool = def.get("danger", false) and (Input.is_key_pressed(KEY_Q) or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT))
	if oil <= 0.0:
		oil_out = true
	elif oil >= 60.0:
		oil_out = false
	raising = want and not oil_out
	var burn := 22.0 * (0.5 if G.has_relic("wick") else 1.0) * (0.6 if Places.kit("flask") else 1.0)
	var arm := 5.5 * (1.5 if Places.kit("moon") else 1.0)
	if raising:
		oil = maxf(0.0, oil - burn * delta)
		for h in hazards:
			if is_instance_valid(h) and h.mode != "gone" and h.mode != "flee" and h.position.distance_to(girl.position) < arm:
				h.scare(girl.position)
	else:
		oil = minf(100.0, oil + 11.0 * delta)
	lamp_light.light_energy = lerpf(lamp_light.light_energy, 3.2 if raising else 0.6, 1.0 - exp(-10.0 * delta))
	lamp_light.omni_range = (6.5 if not Places.kit("moon") else 9.5) if raising else 4.0
	if def.has("gusts") and not in_room:
		_wind(delta)
	if drift:
		drift.position = cam.target + Vector3(-1.0, 3.4 if float(Looks.DRIFT[id].up) > 0.0 else 6.0, 1.0)
	if snowfall:
		snowfall.position = cam.target + Vector3(-1.5, 12.0, 0.0)
	# moving
	var mv := Vector3.ZERO
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		mv.x -= 1
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		mv.x += 1
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
		mv.z -= 1
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
		mv.z += 1
	var speed := SPEED * (0.84 if under else 1.0) * (1.2 if boots else 1.0) * (0.88 if carrying != null else 1.0)
	var depth := tide - girl.position.y
	if depth > 0.05:
		speed *= 0.65
	if raising:
		speed *= 0.55
	if knock.length() > 0.1:
		_step(knock * delta)
		knock = knock.lerp(Vector3.ZERO, 1.0 - exp(-6.0 * delta))
	elif mv != Vector3.ZERO:
		path.clear()
		target_item = null
		_cancel_action()
		_step(mv.normalized() * speed * delta)
	elif path_i < path.size():
		var tgt := path[path_i]
		var d := Vector2(tgt.x - girl.position.x, tgt.z - girl.position.z)
		var s := speed * delta
		if d.length() <= s:
			girl.position.x = tgt.x
			girl.position.z = tgt.z
			path_i += 1
			if path_i >= path.size():
				path.clear()
				if target_item != null and items.has(target_item):
					var it = target_item
					target_item = null
					var ip: Vector3 = (it.node as Node3D).position
					if Vector2(ip.x - girl.position.x, ip.z - girl.position.z).length() < reach(it) + 0.3:
						interact(it)
					else:
						ui.say("She can't reach it from here.", 2.0)
		else:
			_step(Vector3(d.x, 0, d.y).normalized() * s, true)
	girl.position.y = height_at(girl.position.x, girl.position.z)
	if under:
		# long slow steps, with a float in every one
		girl.alt = absf(sin(t * 3.4)) * 0.16 if path_i < path.size() or mv != Vector3.ZERO else move_toward(girl.alt, 0.0, delta * 0.5)
	# a timed action (search, dig, light...)
	if not action.is_empty():
		action.t = float(action.t) + delta
		bar.ratio = clampf(action.t / action.dur, 0.0, 1.0)
		bar.queue_redraw()
		bar.position = girl.position + Vector3(0, 2.2, 0)
		if action.t >= action.dur:
			_finish_action()
	_seal(delta)
	if puzzle:
		puzzle.tick(delta)
	if in_room:
		_air(delta)
	_prompts()
	_warnings()
	strand_t -= delta
	if strand_t <= 0.0:
		strand_t = 1.0
		_check_stranded()

# On the high ground of Kite Cliffs the wind comes in gusts from the west: first you hear it, then it pushes. A wall,
# a rock or a cairn on that side of her keeps it off
func _wind(delta: float) -> void:
	if streaks == null:
		streaks = NightSky.wind_streaks(34)
		add_child(streaks)
		streaks.emitting = true
	streaks.position = cam.target + Vector3(-8.0, 4.0, 0.0)
	gust_t -= delta
	if gust_t <= 0.0 and gusting <= 0.0:
		gusting = 2.9
		gust_t = rng.randf_range(9.0, 14.0)
		streaks.speed_scale = 1.8
		Audio.sfx("gust", 0.7)
	if gusting <= 0.0:
		return
	gusting -= delta
	if gusting <= 0.0:
		streaks.speed_scale = 1.0
	var g := girl.position
	if gusting < 2.1 and action.is_empty() and g.y > float(def.gusts) and not _blocked(g.x - 0.9, g.z, 0.35) and not _blocked(g.x - 1.6, g.z, 0.35):
		_step(Vector3(1.7, 0, 0.25) * delta * smoothstep(0.0, 0.5, gusting))
		if cam.shake < 0.12:
			cam.shake = 0.12

# cut off from the landing by the tide: the seal can tow her back across
func _check_stranded() -> void:
	if in_room:
		return
	var c := cell_of(girl.position)
	var now := not cell_ok(c)
	if not now and cell_ok(home_cell):
		now = grid.get_id_path(c, home_cell).is_empty()
	if now != stranded:
		stranded = now
		ui.set_stranded(stranded)
		if stranded:
			ui.say("The tide has cut her off! The seal can tow her back to the beach.", 4.0)

func swim_back() -> void:
	if paused() or in_room:
		return
	busy = true
	_cancel_action()
	path.clear()
	var main = game.get_parent()
	await main._fade(1.0, 0.5)
	var sp: Vector3 = def.start
	girl.position = Vector3(sp.x, height_at(sp.x, sp.z), sp.z)
	seal.position = girl.position + Vector3(1.0, 0, 0.6)
	cam.snap()
	tday = minf(0.98, tday + 25.0 / day_len)
	stranded = false
	ui.set_stranded(false)
	main._fade(0.0, 0.5)
	busy = false
	ui.say("Wet through, but back on the beach. That took a while.", 3.0)

func _step(v: Vector3, on_path := false) -> void:
	var here_ok := can_stand(girl.position)
	var np := girl.position + v
	var nc := cell_of(np)
	if can_stand(np) or (not here_ok and static_ok[nc.y * nx + nc.x] == 1 and height_at(np.x, np.z) > tide - 1.0 and not _blocked(np.x, np.z, 0.0)):
		girl.position = np
		return
	# slide along walls and shorelines
	var nx_p := girl.position + Vector3(v.x, 0, 0)
	if absf(v.x) > 0.0001 and can_stand(nx_p):
		girl.position = nx_p
		return
	var nz_p := girl.position + Vector3(0, 0, v.z)
	if absf(v.z) > 0.0001 and can_stand(nz_p):
		girl.position = nz_p
		return
	if on_path:
		var it = target_item
		path.clear()
		target_item = null
		if not repathed:
			go_to(dest, it, true)
			return
		var c := cell_of(girl.position + v.normalized() * Levels.STEP)
		if static_ok[c.y * nx + c.x] == 1 and not cell_ok(c):
			ui.say("The water is too deep there now.", 2.0)
		else:
			ui.say("Something is in the way.", 1.5)

func _seal(delta: float) -> void:
	var fwd := Vector3(sin(girl.yaw), 0, cos(girl.yaw))
	var side := Vector3(fwd.z, 0, -fwd.x)
	var want := girl.position - fwd * 1.3 + side * 0.7
	if seal_post != null:
		want = seal_post
	elif not seal_job.is_empty():
		_fetch(delta)
		return
	var d := want - seal.position
	d.y = 0
	var dist := d.length()
	if dist > (0.35 if seal_post == null else 0.05):
		var sp := clampf(dist * 2.2, 0.0, 6.0) * delta
		seal.position += d.normalized() * minf(sp, dist)
	var gy := height_at(seal.position.x, seal.position.z)
	if under:
		# in the water, where it belongs
		seal.position.y = gy + 0.9 + sin(t * 1.7) * 0.18
		if seal.tex_name != "seal_float":
			seal.set_sprite("seal_float")
	elif tide - gy > 0.25:
		seal.position.y = tide - 0.3
		if seal.tex_name != "seal_float":
			seal.set_sprite("seal_float")
	else:
		seal.position.y = gy
		if seal.tex_name == "seal_float":
			seal.set_sprite("seal_34")
	# the seal sniffs out buried things
	seal_tip -= delta
	if seal_tip <= 0.0:
		seal_tip = 6.0
		for it in items:
			if it.t == "dig" and (it.node as Node3D).position.distance_to(girl.position) < 7.0 and (it.node as Node3D).position.distance_to(girl.position) > 2.5:
				fx.text(seal.position + Vector3(0, 1.3, 0), "!", Color(1.0, 0.95, 0.7), 30)
				ui.say("The seal is sniffing at the sand nearby.", 2.5)
				break

func _prompts() -> void:
	var best = null
	var bd := PROMPT_R
	for it in items:
		var n: Node3D = it.node
		if not is_instance_valid(n):
			continue
		var d := Vector2(n.position.x - girl.position.x, n.position.z - girl.position.z).length() - (reach(it) - PROMPT_R)
		if it.t == "lantern" and it.get("lit", false) or it.get("held", false):
			continue
		if absf(n.position.y - girl.position.y) > 2.0:
			continue
		if d < bd:
			bd = d
			best = it
	if best != prompt_item:
		if prompt_item != null and items.has(prompt_item):
			(prompt_item.label as Label3D).visible = false
		prompt_item = best
		if best != null:
			var lb: Label3D = best.label
			var verb: String = best.get("verb", VERBS.get(best.t, "Use"))
			if best.t == "pet":
				verb = "Befriend the " + str(G.PETS[best.pet].name)
			lb.text = "E  " + verb
			lb.visible = true

func _warnings() -> void:
	if warned == 0 and tday > 0.75:
		warned = 1
		if under:
			hud.show_banner("The Air Is Getting Stale", "Start heading back to the bell", Color(0.6, 0.95, 1.0), 1.6)
		else:
			hud.show_banner("The Sun Is Low", "Start heading back to the boat", Color(1.0, 0.8, 0.5), 1.6)
	if warned == 1 and tday > 0.92:
		warned = 2
		ui.say("The light is nearly gone!" if not under else "The air is nearly gone!", 3.0)
	if tday >= 1.0:
		ended = true
		_cancel_action()
		var v := hud.dialog("The Light Is Going" if not under else "Up We Come", 520)
		v.add_child(UI.ink("The sun touches the sea. The girl whistles for the seal, and they row back to the boat with whatever is in the bag." if not under else "Pell tugs the line three times, which means now. The girl holds on to the seal, and the bell carries them up into the light with whatever is in the bag.", 20))
		hud.button_row(v, [UI.button("Sail home" if not under else "Up", func(): hud.close(v); ended = false; end_trip(), true)])
	# a warning when the rising tide is about to cut her off
	if not in_room and not tide_warned and tide_b > tide_a and tday > 0.33 and tday < 0.6:
		var gy := height_at(girl.position.x, girl.position.z)
		var far := _cut_off_at_high()
		if far or (gy < tide_b - Levels.WADE and gy > tide - Levels.WADE):
			tide_warned = true
			hud.show_banner("The Tide Is Turning", "Get back across before the water rises" if far else "This ground will soon be under water", UI.TEAL, 1.8)

var _high_ok := {}

# everywhere she can walk to from the landing at high tide
func _walk_high() -> void:
	if not _high_ok.is_empty():
		return
	var h: PackedFloat32Array = ground.h
	var q: Array = [home_cell]
	_high_ok[home_cell] = true
	while not q.is_empty():
		var c: Vector2i = q.pop_back()
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + o
			if n.x < 0 or n.y < 0 or n.x >= nx or n.y >= nz or _high_ok.has(n):
				continue
			var k := n.y * nx + n.x
			if static_ok[k] == 1 and h[k] >= World.HIGH_TIDE - Levels.WADE:
				_high_ok[n] = true
				q.append(n)

# would she be cut off from the landing once the tide is high?
func _cut_off_at_high() -> bool:
	_walk_high()
	return not _high_ok.has(cell_of(girl.position))
