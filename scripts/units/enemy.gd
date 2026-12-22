class_name Enemy
extends Node3D
# A creature from the sea. Walks (or swims) its lane toward the lighthouse; flyers come
# straight in over the clouds.

signal died(e)
signal leaked(e)

var kind := "crab"
var data: Dictionary
var hp := 10.0
var maxhp := 10.0
var speed := 1.0
var armor := 0.0
var fly := false
var dir: Director
var world: World
var pup: Puppet
var aura: MeshInstance3D
var bar: Fx.Bar
var bar_t := 0.0
var lane := "road"
var dist := 0.0
var lateral := 0.0
var stun := 0.0
var slow := 0.0
var t := 0.0
var dead := false
var rolled := false
var rolling := 0.0
var hide_t := 0.0
var hide_cd := 3.0
var swept := 0.0
var fly_from := Vector3.ZERO
var fly_to := Vector3.ZERO
var fly_t := 0.0
var fly_len := 1.0
var fly_wave := 0.0
var boss_slam := 6.0
var boss_spawn := 9.0
var last_pos := Vector3.ZERO
var hit_flash := 0.0
var h := 1.0
var in_water := 0.0
var small := false          # a crab-run crab
var title := ""              # one of the creatures with names (Nights.NAMED)
var snuff_target = null     # a snuffer moth's road lantern
var lift := 1.0
var last_src := ""

const FLY_ALT := 3.6

const SPRITES := {
	"crab": {"front": "crab_front", "back": "crab_back", "side": "crab_34", "side_faces": -1, "alt": "crab_main", "alt_faces": -1},
	"urchin": {"front": "urchin_front", "back": "urchin_back", "side": "urchin_side", "side_faces": -1, "alt": "urchin_main", "alt_faces": 1},
	"bellcrab": {"front": "bellcrab_front", "back": "bellcrab_back", "side": "bellcrab_34", "side_faces": -1, "alt": "bellcrab_walk2", "alt_faces": 1},
	"moth": {"front": "moth_front", "back": "moth_back", "side": "moth_34", "side_faces": -1, "alt": "moth_f2", "alt_faces": 1},
	"boss": {"front": "boss_front", "back": "boss_back", "side": "boss_side", "side_faces": -1, "alt": "boss_a", "alt_faces": 1},
}

static var _aura_mat: StandardMaterial3D

static func aura_mat() -> StandardMaterial3D:
	# the dark aura every corrupted creature carries: a violet-black pool on the ground
	if _aura_mat == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
		g.colors = PackedColorArray([Color(0.30, 0.08, 0.45, 0.55), Color(0.22, 0.05, 0.35, 0.3), Color(0.1, 0.0, 0.2, 0.0)])
		var gt := GradientTexture2D.new()
		gt.gradient = g
		gt.fill = GradientTexture2D.FILL_RADIAL
		gt.fill_from = Vector2(0.5, 0.5)
		gt.fill_to = Vector2(1.0, 0.5)
		var m := StandardMaterial3D.new()
		m.albedo_texture = gt
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.emission_enabled = true
		m.emission = Color(0.35, 0.1, 0.6)
		m.emission_energy_multiplier = 0.6
		m.emission_texture = gt
		_aura_mat = m
	return _aura_mat

func setup(k: String, director: Director, day: int) -> void:
	kind = k
	dir = director
	world = director.world
	data = G.ENEMIES[k]
	maxhp = float(data.hp) * G.hp_scale(day)
	if k == "boss":
		maxhp = float(data.hp)
	maxhp *= G.boss_tough() if k == "boss" else director.tough
	hp = maxhp
	speed = float(data.speed)
	armor = float(data.armor)
	fly = bool(data.fly)
	lateral = randf_range(-0.55, 0.55)
	h = G.SPRITE_H.get(data.h, 1.0)
	aura = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(1, 1)
	aura.mesh = pm
	aura.material_override = aura_mat()
	aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(aura)
	pup = Puppet.new()
	add_child(pup)
	pup.setup(world, SPRITES[k].side, h, 0.9 if not fly else 0.6, 0.8)
	pup.set_param("corrupt", 1.0)
	bar = Fx.make_bar(0.9, 0.11)
	bar.visible = false
	add_child(bar)
	t = randf() * 10.0

func make_small() -> void:
	small = true
	maxhp *= 0.5
	hp = maxhp
	speed *= 1.2
	pup.extra_scale = Vector2(0.72, 0.72)

func make_named(n: Dictionary) -> void:
	title = str(n.name)
	maxhp *= float(n.hp)
	hp = maxhp
	speed *= 0.85
	lateral = 0.0
	pup.extra_scale = Vector2(n.size, n.size)
	pup.set_param("tint", n.tint)

func start_on_lane(l: String, d0 := 0.0) -> void:
	lane = l
	dist = d0
	_place()
	last_pos = position

var blocked_ms := 0

func start_flying(from: Vector3, to: Vector3) -> void:
	fly_t = 0.0
	fly_from = from
	fly_to = to
	fly_len = Vector2(from.x - to.x, from.z - to.z).length()
	fly_wave = randf_range(-1, 1)
	position = from
	pup.alt = FLY_ALT

func hit_point() -> Vector3:
	return global_position + Vector3(0, pup.alt + pup.metres() * 0.45, 0)

func lane_len() -> float:
	return float(world.lanes[lane].len)

func on_tide_changed(_low: bool) -> void:
	if fly or dead or swept > 0.0:
		return
	if world.lane_open(lane, dir.low):
		return
	# caught out by the turning tide: dragged back out to sea, they come again by the road
	if dist < float(world.lanes[lane].get("wet", 0.0)) + 1.0:
		hurt(maxhp * 0.35, "tide")
		if dead:
			return
		dir.fx.splash(position)
		swept = 2.0
		visible = false

func _reach() -> void:
	if dead:
		return
	dead = true
	leaked.emit(self)
	queue_free()

func hurt(amount: float, src: String = "") -> void:
	if dead:
		return
	if hide_t > 0.0 and src != "tide":
		if Time.get_ticks_msec() < blocked_ms:
			return
		blocked_ms = Time.get_ticks_msec() + 900
		dir.fx.text(hit_point() + Vector3(0, 0.6, 0), "blocked", Color(0.8, 0.8, 0.9), 18)
		return
	var a := armor
	if src == "lamp" or src == "tide" or src == "beam":
		a *= 0.25
	var dmg := amount * (1.0 - a)
	if rolling > 0.0:
		dmg *= 0.6
	dir.note_dmg(src, minf(dmg, maxf(hp, 0.0)))
	last_src = src
	hp -= dmg
	hit_flash = 0.12
	if kind == "urchin" and not rolled and hp < maxhp * 0.6:
		rolled = true
		rolling = 2.6
	if kind == "bellcrab" and hide_cd <= 0.0 and dmg > 12.0 and randf() < 0.35:
		hide_t = 1.4
		hide_cd = 5.0
	bar.visible = kind != "boss" and title == ""
	bar_t = 2.2
	bar.set_alpha(1.0)
	bar.ratio = clampf(hp / maxhp, 0.0, 1.0)
	bar.queue_redraw()
	if hp <= 0.0:
		dead = true
		died.emit(self)
		queue_free()

func remaining() -> float:
	if fly:
		return fly_len * (1.0 - fly_t) * 0.8
	return maxf(0.0, lane_len() - dist)

func _place() -> void:
	var lp := world.lane_point(lane, dist)
	var fwd: Vector3 = lp.dir
	var side := Vector3(-fwd.z, 0, fwd.x).normalized()
	position = lp.pos + side * lateral

func _physics_process(delta: float) -> void:
	if dead:
		return
	t += delta
	hit_flash = maxf(0.0, hit_flash - delta)
	hide_cd -= delta
	pup.set_param("flash", hit_flash * 4.0)
	if bar.visible:
		bar_t -= delta
		bar.set_alpha(clampf(bar_t / 0.6, 0.0, 1.0))
		if bar_t <= 0.0:
			bar.visible = false
	var ar := pup.metres() * (1.1 if kind != "boss" else 0.8)
	aura.scale = Vector3(ar, 1, ar * 0.7)
	aura.position = Vector3(0, 0.05, 0)
	aura.visible = pup.alt < 1.0
	bar.position = Vector3(0, pup.alt + pup.metres() + 0.25, 0)
	if swept > 0.0:
		swept -= delta
		if swept <= 0.0:
			lane = "road"
			dist = 0.0
			visible = true
			_place()
		return
	if hide_t > 0.0:
		hide_t -= delta
		pup.set_sprite("bellcrab_hide")
		return
	if stun > 0.0:
		stun -= delta
		return
	var sp := speed * (1.0 - slow) * dir.speed_k(self)
	slow = maxf(0.0, slow - delta * 0.5)
	if rolling > 0.0:
		rolling -= delta
		sp *= 2.3
	last_pos = position
	if kind == "boss":
		_boss(delta)
	if fly:
		fly_t += sp * delta / fly_len
		var p := fly_from.lerp(fly_to, fly_t)
		var d := (fly_to - fly_from)
		var side := Vector3(-d.z, 0, d.x).normalized()
		p += side * sin(fly_t * 6.0 + fly_wave * 3.0) * 2.0 * (1.0 - fly_t)
		position = p
		lift = minf(1.0, lift + delta * 0.8)
		pup.alt = FLY_ALT * minf(1.0, (1.0 - fly_t) * 4.0) * lift + 0.6 + sin(t * 2.4) * 0.25
		if fly_t >= 1.0:
			if snuff_target != null:
				var l = snuff_target
				snuff_target = null
				dir.snuff_lantern(l)
				pup.set_param("tint", Color(1, 1, 1, 1))
				var from := position
				start_flying(from, MapData.DOOR + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.4, 0.4)))
				lift = 0.0
				pup.alt = 0.6
				stun = 0.7
				return
			_reach()
			return
	else:
		dist += sp * delta
		if dist >= lane_len():
			_reach()
			return
		_place()
		var bob := 0.0
		if kind != "urchin" or rolling <= 0.0:
			bob = absf(sin(t * 9.0)) * 0.08
		in_water = world.tide - position.y
		pup.alt = bob
		if pup.shadow:
			pup.shadow.visible = in_water < 0.1
		aura.visible = in_water < 0.1
		if in_water > 0.15 and randf() < delta * 2.0:
			dir.fx.ring(Vector3(position.x, world.tide, position.z), 0.7, Color(0.75, 0.95, 1.0, 0.7), 0.6)
	_face()

func _face() -> void:
	var v := position - last_pos
	if Vector2(v.x, v.z).length() < 0.0005:
		return
	var s: Dictionary = SPRITES[kind]
	if kind == "urchin" and rolling > 0.0:
		pup.set_sprite("urchin_roll", h)
		pup.set_flip(v.x < 0)
		return
	if kind == "moth":
		var fr := 1 + int(t * 10.0) % 5
		if absf(v.x) > absf(v.z) * 0.6:
			pup.set_sprite("moth_f%d" % fr, h * 0.8)
			pup.set_flip(v.x < 0)
		else:
			pup.set_sprite("moth_front" if v.z > 0 else "moth_back", h)
			pup.set_flip(false)
		return
	if absf(v.z) > absf(v.x) * 1.6:
		pup.set_sprite(s.front if v.z > 0 else s.back, h)
		pup.set_flip(false)
	else:
		var use_alt := int(t * 2.2) % 2 == 0 and kind == "crab"
		var nm: String = s.alt if use_alt else s.side
		var faces: int = s.alt_faces if use_alt else s.side_faces
		pup.set_sprite(nm, h)
		pup.set_flip((v.x > 0) != (faces > 0))

func _boss(delta: float) -> void:
	boss_slam -= delta
	boss_spawn -= delta
	if boss_slam <= 0.0:
		boss_slam = 8.0
		dir.boss_slam(position)
	if boss_spawn <= 0.0:
		boss_spawn = 11.0
		dir.boss_spawn(self)
