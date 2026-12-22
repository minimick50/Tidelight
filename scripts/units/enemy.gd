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
var ship := false
var human := false           # a raider or one of their ships: no corruption in it, and it carries fire
var girth := 0.0             # how far its sides are from its middle: a big hull is easier to reach
var held := 0.0              # caught in a net
var tarred := false          # ...a tarred one
var drape: Node3D
var sunk := false            # a Tide Stalker still under water: nothing can aim at it
var shown := 0.0             # ...unless a bell or a flare has just shown where it is
var torches := 0
var throw_cd := 0.0
var fuse := -1.0             # a Buoy Crab about to burst
var spilled := false
var anchor_d := -1.0         # where on the channel a ship drops anchor
var volley := 0
var gun_t := 0.0
var boat_t := 0.0
var leaving := false
var cargo := "raider"        # who a landing boat puts ashore
var cargo_n := 3

const FLY_ALT := 3.6
const GIRTH := {"rowboat": 0.9, "brig": 3.0, "flagship": 4.6, "wreckback": 1.0}
const BOSSES := ["boss", "flagship", "captain"]
const VOLLEYS := 9           # a Gun-Brig fires this often, then stands out to sea again

const SPRITES := {
	"crab": {"front": "crab_front", "back": "crab_back", "side": "crab_34", "side_faces": -1, "alt": "crab_main", "alt_faces": -1},
	"urchin": {"front": "urchin_front", "back": "urchin_back", "side": "urchin_side", "side_faces": -1, "alt": "urchin_main", "alt_faces": 1},
	"bellcrab": {"front": "bellcrab_front", "back": "bellcrab_back", "side": "bellcrab_34", "side_faces": -1, "alt": "bellcrab_walk2", "alt_faces": 1},
	"moth": {"front": "moth_front", "back": "moth_back", "side": "moth_34", "side_faces": -1, "alt": "moth_f2", "alt_faces": 1},
	"boss": {"front": "boss_front", "back": "boss_back", "side": "boss_side", "side_faces": -1, "alt": "boss_a", "alt_faces": 1},
	"skipper": ALIKE, "raider": ALIKE, "rowboat": ALIKE, "buoy": ALIKE, "brig": ALIKE, "stalker": ALIKE, "wreckback": ALIKE, "flagship": ALIKE, "captain": ALIKE,
}
const ALIKE := {}             # one model from every side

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
	if k in BOSSES:
		maxhp = float(data.hp)
	maxhp *= G.boss_tough() if k in BOSSES else director.tough
	hp = maxhp
	speed = float(data.speed)
	armor = float(data.armor)
	fly = bool(data.fly)
	ship = data.has("ship")
	human = data.has("human")
	girth = float(GIRTH.get(k, 0.0))
	if k == "raider":
		torches = 2 if director.has_mod("fires") else 1
		throw_cd = randf_range(0.2, 1.0)
	elif k == "captain":
		torches = 999
		throw_cd = 5.0
	gun_t = randf_range(2.0, 3.5)
	boat_t = 9.0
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
	pup.setup(world, SPRITES[k].get("side", k), h, 0.0 if ship else (0.9 if not fly else 0.6), 0.8)
	pup.set_param("corrupt", 0.0 if human else 1.0)
	if ship:
		# the light of her own fires on the deck and the water
		for q in {"rowboat": [[0.6, 1.1, 4.0, 1.6]], "brig": [[2.4, 2.4, 7.5, 3.2]], "flagship": [[4.4, 3.4, 10.0, 4.4], [-2.6, 3.0, 8.0, 2.6]]}[k]:
			var fl := OmniLight3D.new()
			fl.light_color = Color(1.0, 0.42, 0.12)
			fl.omni_range = q[2]
			fl.light_energy = q[3]
			fl.shadow_enabled = false
			fl.position = Vector3(q[0], q[1], 0)
			pup.body.add_child(fl)
	bar = Fx.make_bar(0.9 + girth * 0.5, 0.11)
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
	if ship:
		lateral = 0.0
	if kind == "brig":
		anchor_d = lane_len() * randf_range(0.66, 0.97)
		lateral = randf_range(-0.9, 0.9)
	elif kind == "flagship":
		anchor_d = lane_len() * 0.80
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
	return global_position + Vector3(0, pup.alt + (minf(pup.metres() * 0.45, 1.6) if ship else pup.metres() * 0.45), 0)

# where it will be in so many seconds, for anything that has to be thrown ahead of it
func ahead(secs: float) -> Vector3:
	if fly or held > 0.0 or stun > secs or fuse > 0.0 or hide_t > 0.0:
		return global_position
	var going := speed * (1.0 - slow) * (2.3 if rolling > 0.0 else 1.0)
	if anchor_d >= 0.0:
		return _spot(minf(dist + going * secs, anchor_d)) if not leaving else _spot(maxf(0.0, dist - going * secs))
	return _spot(minf(dist + going * secs, lane_len()))

# a flyer brought down in a net is within reach of everything
func low_down() -> bool:
	return not fly or held > 0.0

func net(secs: float, tar: bool) -> void:
	if dead:
		return
	if ship or kind in BOSSES:
		slow = maxf(slow, 0.45)
		return
	if held <= 0.0 and drape == null:
		drape = ModelLib.make("net_drape")
		add_child(drape)
		var m := pup.metres()
		var w: float = m * {"skipper": 1.05, "crab": 0.95, "raider": 0.42, "moth": 0.8, "stalker": 1.5, "wreckback": 0.75}.get(kind, 0.85)
		drape.scale = Vector3(w, m * 1.06, w)
	held = maxf(held, secs * (0.5 if title != "" or kind == "wreckback" else 1.0))
	tarred = tar
	shown = maxf(shown, held)

func stagger(secs: float) -> void:
	if ship:
		return
	stun = maxf(stun, secs)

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
	if sunk and src != "bell" and src != "flare" and src != "storm" and src != "tide" and src != "burst":
		return
	if src in ["bell", "flare", "storm"]:
		shown = 4.0
	var a := armor
	if src == "lamp" or src == "tide" or src == "beam":
		a *= 0.25
	var dmg := amount * (1.0 - a)
	if ship and G.has_relic("signals"):
		dmg *= 1.15
	if rolling > 0.0:
		dmg *= 0.6
	if tarred and held > 0.0:
		dmg *= 1.4
	dir.note_dmg(src, minf(dmg, maxf(hp, 0.0)))
	last_src = src
	hp -= dmg
	# the lamps and the beam burn all the time, so they only warm it a little
	hit_flash = maxf(hit_flash, 0.03) if src == "lamp" or src == "beam" else 0.12
	if kind == "urchin" and not rolled and hp < maxhp * 0.6:
		rolled = true
		rolling = 2.6
	if kind == "bellcrab" and hide_cd <= 0.0 and dmg > 12.0 and randf() < 0.35:
		hide_t = 1.4
		hide_cd = 5.0
	if kind == "wreckback" and not spilled and hp < maxhp * 0.5 and hp > 0.0:
		spilled = true
		dir.spill(self)
	bar.visible = not kind in BOSSES and title == ""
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
	if ship:
		return maxf(0.0, (anchor_d if anchor_d >= 0.0 else dir.beach_d) - dist) + 14.0
	return maxf(0.0, lane_len() - dist)

func _place() -> void:
	position = _spot(dist)

func _spot(d: float) -> Vector3:
	var lp := world.lane_point(lane, d)
	var fwd: Vector3 = lp.dir
	var side := Vector3(-fwd.z, 0, fwd.x).normalized()
	var p: Vector3 = lp.pos + side * lateral
	if ship:
		p.y = world.tide
	elif p.y < 0.4 and world.lanes[lane].rule == "boats":
		# swimming in: at whatever height the sea is, until the ground comes up to meet it
		p.y = maxf(p.y if p.y > 0.05 else -9.0, world.tide - 0.24)
	return p

func _physics_process(delta: float) -> void:
	if dead:
		return
	t += delta
	hit_flash = maxf(0.0, hit_flash - delta)
	hide_cd -= delta
	shown = maxf(0.0, shown - delta)
	pup.set_param("flash", hit_flash * (4.0 if not ship else 1.2))
	if bar.visible:
		bar_t -= delta
		bar.set_alpha(clampf(bar_t / 0.6, 0.0, 1.0))
		if bar_t <= 0.0:
			bar.visible = false
	var ar := pup.metres() * (1.1 if kind != "boss" else 0.8)
	aura.scale = Vector3(ar, 1, ar * 0.7)
	aura.position = Vector3(0, 0.05, 0)
	aura.visible = pup.alt < 1.0 and not human and not sunk
	bar.position = Vector3(0, pup.alt + minf(pup.metres(), 4.6) + 0.25, 0)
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
	if held > 0.0:
		held -= delta
		if fly:
			lift = maxf(0.0, lift - delta * 3.0)
			pup.alt = move_toward(pup.alt, 0.1, delta * 9.0)
		if drape:
			drape.position.y = pup.alt - 0.05
			drape.rotation.y += sin(t * 14.0) * delta * 0.9
		if held <= 0.0:
			tarred = false
			if drape:
				drape.queue_free()
				drape = null
		return
	if fuse > 0.0:
		fuse -= delta
		pup.set_param("flash", 0.35 + 0.35 * sin(t * (14.0 + 16.0 * (1.6 - fuse))))
		if fuse <= 0.0:
			fuse = -1.0
			hp = 0.0
			dead = true
			dir.went_off(self)
			queue_free()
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
	elif ship:
		_sail(sp, delta)
		return
	elif torches > 0 and _torch(delta):
		return
	elif kind == "buoy" and _reaches_defence():
		return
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
		if kind == "skipper":
			pup.hold_pose = "swim" if in_water > 0.1 else ""
			if in_water > 0.1:
				dist += sp * delta * 0.35
		elif kind == "stalker":
			var under := in_water > 0.12 and shown <= 0.0
			if sunk and not under:
				dir.fx.splash(position)
			sunk = under
			pup.alt = move_toward(alt_was, -0.62 if sunk else bob, delta * 2.6)
			alt_was = pup.alt
		if pup.shadow:
			pup.shadow.visible = in_water < 0.1
		aura.visible = in_water < 0.1 and not human and not sunk
		if in_water > 0.15 and randf() < delta * 2.0:
			dir.fx.ring(Vector3(position.x, world.tide, position.z), 0.7, Color(0.75, 0.95, 1.0, 0.7), 0.6)
	_face()

func _face() -> void:
	var v := position - last_pos
	if Vector2(v.x, v.z).length() < 0.0005:
		return
	var s: Dictionary = SPRITES[kind]
	if s.is_empty():
		return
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

var alt_was := 0.0

# ---------- raiders ----------
# stops beside a defence and throws fire at it. True while it stands still to throw
func _torch(delta: float) -> bool:
	throw_cd -= delta
	if throw_cd > 0.0:
		return throw_cd < THROW_AFTER and aiming
	if aiming:
		aiming = false
		throw_cd = 7.0 if kind == "captain" else 2.5
		if is_instance_valid(mark):
			torches -= 1
			dir.throw_fire(self, mark)
		return false
	mark = null
	var best := 3.6 if kind == "raider" else 6.5
	for tw in dir.towers.values():
		if tw.can_burn() and Tower.flat_dist(tw.position, position) < best:
			best = Tower.flat_dist(tw.position, position)
			mark = tw
	if mark == null:
		throw_cd = 0.25
		return false
	aiming = true
	throw_cd = 0.75
	pup.play_once("throw")
	return true

const THROW_AFTER := 0.8
var aiming := false
var mark = null

# ---------- the Buoy Crab ----------
func _reaches_defence() -> bool:
	if Engine.get_physics_frames() % 6 != 0:
		return false
	for tw in dir.towers.values():
		if tw.disabled <= 0.0 and Tower.flat_dist(tw.position, position) < 2.3:
			fuse = 1.6
			pup.play_once("hide")
			Audio.sfx("fuse")
			return true
	return false

# ---------- ships ----------
func _sail(sp: float, delta: float) -> void:
	pup.alt = sin(t * 1.3) * 0.05
	pup.rotation.z = sin(t * 0.9) * (0.02 if kind != "rowboat" else 0.05)
	if kind == "rowboat":
		dist += sp * delta
		_place()
		if randf() < delta * 2.0:
			dir.fx.ring(position, 1.0, Color(0.75, 0.95, 1.0, 0.6), 0.7)
		if dist >= dir.beach_d:
			dead = true
			dir.put_ashore(self)
			queue_free()
		return
	if leaving:
		dist -= sp * delta
		_place()
		if dist <= 0.5:
			dead = true
			dir.sailed_away(self)
			queue_free()
		return
	if dist < anchor_d:
		dist += sp * delta * clampf((anchor_d - dist) / 5.0, 0.18, 1.0)
		if dist >= anchor_d:
			dist = anchor_d
		_place()
		if randf() < delta * 1.5:
			dir.fx.ring(position, 3.0, Color(0.75, 0.95, 1.0, 0.5), 1.0)
	else:
		_place()
	if dist < anchor_d - 9.0:
		return
	gun_t -= delta
	if gun_t <= 0.0:
		volley += 1
		gun_t = 7.0 if kind == "brig" else 6.5
		dir.broadside(self, volley)
		if kind == "brig" and volley >= VOLLEYS:
			leaving = true
	if kind == "flagship":
		boat_t -= delta
		if boat_t <= 0.0:
			boat_t = 17.0
			dir.lower_boat(self)

func _boss(delta: float) -> void:
	boss_slam -= delta
	boss_spawn -= delta
	if boss_slam <= 0.0:
		boss_slam = 8.0
		dir.boss_slam(position)
	if boss_spawn <= 0.0:
		boss_spawn = 11.0
		dir.boss_spawn(self)
