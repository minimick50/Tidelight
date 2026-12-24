class_name Tower
extends Node3D
# A defence the Keeper built on a pad. Clean light: every tower glows warm at night.

var kind := "harpoon"
var level := 0
var pad: Dictionary
var dir: Director
var world: World
var pup: Puppet
var cd := 0.5
var disabled := 0.0
var aim: Enemy = null
var aim2: Enemy = null           # the Split Lens has a second beam
var beams: Array = []            # [[glow, core], ...]
var master := ""                 # which masterwork it is, if it is one (G.MASTER)
var grabbed = null               # the Anchor Squid that has hold of it
var targets: Array = []          # who a Prism Tower's beams are on
var tune := 0                    # how many times Rook has tuned it
var aims := "front"              # what it goes for first (G.AIMS)
var sung := 0.0                  # how much faster a Singing Stone is making it
var hum_t := 0.0
var arms: Arms                   # the later kinds: what they do is in Arms
var oiled := 0.0                 # how much more damage a Fixing Post is making it do
var beam_w := 1.0                # how thick its beam is, for the kind that grows
var burning := 0.0               # set alight by raiders: does nothing until it is put out or burns out
var wet := 0.0                   # too wet to catch fire: a good while after a bucket, a moment after burning out
var flames: Node3D
var pennant: Node3D
var echo_t := -1.0
var shots := 0
var ring: Fx.Ring
var t := 0.0
var recoil := 0.0
var lamp_tick := 0.0
var alt := false

const TOWER_SCALE := 1.15

static var _beam_mats := {}

static func beam_mat(core: bool, pale := false) -> StandardMaterial3D:
	var key := [core, pale]
	if _beam_mats.has(key):
		return _beam_mats[key]
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_color = Color(1.0, 0.92, 0.7, 0.95) if core else Color(1.0, 0.62, 0.25, 0.35)
	if pale:
		m.albedo_color = Color(1.0, 0.98, 0.90, 0.9) if core else Color(0.70, 0.95, 0.80, 0.26)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_beam_mats[key] = m
	return m

func setup(k: String, lvl: int, p: Dictionary, d: Director, mw := "") -> void:
	kind = k
	level = lvl
	master = mw
	pad = p
	dir = d
	world = d.world
	position = p.pos
	arms = Arms.of(self)
	pup = Puppet.new()
	add_child(pup)
	pup.setup(world, sprite_name(), G.SPRITE_H.get(sprite_name(), 2.5) * TOWER_SCALE, 0.0)
	if kind in ["lamp", "burnglass"]:
		_add_beam()
	elif kind == "prism":
		_prism_beams()
	ring = dir.fx.range_ring(position, range_now(), Color(1.0, 0.84, 0.5, 0.85))
	ring.visible = false
	_refresh_look()

func _add_beam() -> void:
	var pair: Array = []
	for core in [false, true]:
		var m := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = (0.05 if core else 0.22) * (0.7 if kind == "prism" else 1.0)
		c.bottom_radius = c.top_radius
		c.height = 1.0
		c.radial_segments = 8
		m.mesh = c
		m.material_override = beam_mat(core, kind == "prism")
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.visible = false
		world.fx_root.add_child(m)
		pair.append(m)
	beams.append(pair)

func _prism_beams() -> void:
	while beams.size() < int(G.TOWERS.prism.beams[level]) + (2 if master == "fan" else 0):
		_add_beam()

# knocked out for a while by something that hit it
func stun(secs: float, word := "stunned") -> void:
	if word == "frozen" and G.built("pipes"):
		secs *= 0.5
	if G.has_pet("helmcrab"):
		secs *= 0.67
	if G.built("mounts"):
		secs = minf(secs, 2.0)
	if disabled <= 0.0:
		dir.fx.text(top() + Vector3(0, 0.5, 0), word, Color(0.75, 0.6, 1.0) if word == "stunned" else Color(0.72, 0.92, 1.0), 20)
	disabled = maxf(disabled, secs)

# hit by something heavy: rammed, or slammed
func knock(secs: float) -> void:
	stun(secs * (0.5 if G.built("shoring") else 1.0))

# ---------- chapter 5: ink, wax and hooks ----------
var inked := 0.0             # an octopus has spat on its sights: it does not reach as far
var sealed := 0.0            # shut under a wax seal, until somebody breaks it off
func ink(secs: float) -> void:
	if wet > 4.0:
		return
	inked = maxf(inked, secs * (0.5 if G.built("pipes") else 1.0))
	dir.fx.text(top() + Vector3(0, 0.5, 0), "inked", Color(0.66, 0.55, 0.95), 20)
	dir.fx.puff(position + Vector3(0, 1.0, 0), Color(0.10, 0.06, 0.18, 0.95), 14, 0.9)
	Audio.sfx("pop", 0.7)

func seal(secs: float) -> void:
	sealed = maxf(sealed, secs * (0.5 if G.built("pipes") else 1.0))
	dir.fx.text(top() + Vector3(0, 0.5, 0), "sealed", Color(1.0, 0.45, 0.45), 20)

func break_seal() -> void:
	sealed = 0.0
	dir.fx.sparks(top(), Color(1.0, 0.35, 0.3))
	dir.fx.puff(position + Vector3(0, 1.0, 0), Color(0.55, 0.05, 0.09, 0.9), 10, 0.7)
	dir.unsealed.emit(self)

func _exit_tree() -> void:
	# the whole island leaves the tree during a boat trip and comes back: only clean up when really removed
	if not is_queued_for_deletion():
		return
	if arms:
		arms.gone()
	if ring:
		ring.queue_free()
	for b in beams:
		b[0].queue_free()
		b[1].queue_free()
	world.clear_light("tw%d" % int(pad.index))
	world.clear_light("fire%d" % int(pad.index))
	for i in 2:
		world.clear_light("lampbeam%d_%d" % [int(pad.index), i])

func sprite_name() -> String:
	return "%s_%d" % [kind, level + 1]

func stat(n: String) -> float:
	return float(G.TOWERS[kind][n][level])

# reach tonight: fog cuts it, a storm carries the bells, a lit road lantern beside it helps
func range_now() -> float:
	return stat("range") * dir.range_k(self) * (1.25 if master == "long" or master == "deep" else 1.0) * (1.2 if kind == "bell" and G.built("deepbell") else 1.0) * (1.12 if kind in ["harpoon", "watch"] and G.built("glasses") else 1.0) * {"choir": 1.33, "jib": 1.3, "spouts": 1.3, "twin": 1.25}.get(master, 1.0) * (0.6 if inked > 0.0 else 1.0) * (1.1 if kind in ["lamp", "prism"] and G.built("bellows") else 1.0) * Folk.reach_k()

var _lan_epoch := -1
var _lan_near := false

func near_lantern() -> bool:
	if _lan_epoch != dir.lantern_epoch:
		_lan_epoch = dir.lantern_epoch
		_lan_near = false
		for l in world.lanterns:
			if l.get("on", true) and not l.get("snuffed", false) and flat_dist(position, l.pos) < 3.6:
				_lan_near = true
				break
	return _lan_near

func dmg_now() -> float:
	var d := stat("dmg") * Trader.dmg_k() * (1.0 + G.TUNE * tune) * LongWatch.dmg_k(kind)
	if kind == "harpoon" and G.has_pet("spearcrab"):
		d *= 1.1
	if kind == "harpoon" and Trader.on("heads"):
		d *= 1.15
	if kind == "mortar" and Trader.on("anchors"):
		d *= 1.2
	if kind in ["mortar", "watch"] and G.built("rifled"):
		d *= 1.18
	if kind in ["lamp", "prism"]:
		if Trader.on("polish"):
			d *= 1.15
		if G.built("silver"):
			d *= 1.15
		if G.has_pet("jelly"):
			d *= 1.08
		if G.has_relic("firstlamp"):
			d *= 1.24 if G.woken("firstlamp") else 1.12
		d *= 1.0 + G.LENS_K * int(G.state.get("lenses", 0))
	if kind == "prism" and G.has_relic("roseglass"):
		d *= 1.3 if G.woken("roseglass") else 1.15
	if kind in ["lamp", "prism", "burnglass"]:
		d *= 1.0 + sung
	d *= 1.0 + oiled
	if master == "breaker":
		d *= 3.0
	if kind == "bell" and G.has_relic("tongue"):
		d *= 1.8 if G.woken("tongue") else 1.4
	if master == "long":
		d *= 1.15
	elif master == "white":
		d *= 1.35
	elif master == "full":
		d *= 1.7
	elif master == "fuse":
		d *= 1.5
	return d

func reload() -> float:
	return (stat("rate") * dir.rate_k(self) * {"rapid": 0.7, "full": 1.2, "hands": 0.6}.get(master, 1.0) * (0.8 if kind == "lance" and G.built("facets") else 1.0) * (0.85 if kind == "harpoon" and G.built("springs") else 1.0)
		* (0.75 if kind == "wave" and G.built("valves") else 1.0) * (pow(0.9, LongWatch.have("wave")) if kind == "wave" else 1.0) * ((0.8 if G.woken("magnet") else 0.9) if kind in ["mortar", "net"] and G.has_relic("magnet") else 1.0) * (0.92 if G.built("mainspring") else 1.0) / (1.0 + sung))

func _refresh_look() -> void:
	pup.set_sprite(sprite_name(), G.SPRITE_H.get(sprite_name(), 2.5) * TOWER_SCALE)
	var lr = {"harpoon": 4.0, "bell": 4.5, "lamp": 6.5, "watch": 5.0, "mortar": 4.5, "net": 4.8, "prism": 5.6, "wave": 4.8, "sing": 5.4, "rod": 6.0, "firefly": 6.4, "burnglass": 5.6, "lance": 5.4, "kettle": 5.2, "tin": 5.4, "thunder": 5.6}.get(kind, 4.6)
	# the glow of its lanterns, held a little towards the camera so the side we see is lit
	world.set_light("tw%d" % int(pad.index), position + Vector3(0.25, pup.metres() * 0.55 + 0.55, 1.35), lr, 2.6 if not kind in ["lamp", "prism"] else 3.6, Color(1.0, 0.76, 0.47))
	if master != "" and pennant == null:
		pennant = ModelLib.make("master_flag")
		add_child(pennant)
		pennant.position = Vector3(-0.98, 0.0, 0.62)
	if master == "split" and beams.size() < 2:
		_add_beam()
	if kind == "prism":
		_prism_beams()

func set_level(l: int) -> void:
	level = l
	_refresh_look()
	ring.radius = range_now()
	dir.fx.build_dust(position)

func set_master(m: String) -> void:
	master = m
	_refresh_look()
	ring.radius = range_now()
	dir.fx.build_dust(position)
	dir.fx.ring(position, 3.0, Color(1.0, 0.85, 0.45, 1.0), 0.8)

func set_tune(n: int) -> void:
	tune = n
	dir.fx.build_dust(position)
	dir.fx.ring(position, 2.2, Color(1.0, 0.75, 0.35, 1.0), 0.6)

func set_aims(a: String) -> void:
	aims = a
	aim = null
	aim2 = null
	targets.clear()

func show_range(on: bool) -> void:
	ring.visible = on

func top() -> Vector3:
	return pup.top_point()

static func flat_dist(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()

# what does not have to see a thing to hit it, or carries a light of its own
const SEES_MIST := ["lamp", "prism", "bell", "wave", "kettle", "horn", "clock", "firefly", "burnglass", "lance", "barrel"]

func _can_hit(e: Enemy) -> bool:
	if e.dead or not e.visible or e.fuse > 0.0 or e.hoist > 0.0:
		return false
	if e.fallen > 0.0 and not kind in ["lamp", "prism", "lance", "burnglass", "firefly"]:
		return false
	if e.sunk and not kind in ["bell", "wave", "horn", "rod", "clock"] and not (e.kind == "graveeel" and kind in ["lamp", "prism"]):
		return false
	if kind == "rod" and e.kind == "cloudram":
		return false      # lightning only does it good
	if e.misted and not kind in SEES_MIST:
		return false
	if not e.low_down() and not G.TOWERS[kind].air and not (kind == "bell" and (e.kind == "galebird" or G.built("belfry"))):
		return false
	if e.low_down() and not G.TOWERS[kind].ground:
		return false
	var d := flat_dist(position, e.global_position)
	if kind == "mortar" and d < float(G.TOWERS.mortar.near):
		return false
	return d - e.girth <= range_now()

func _pick(but: Enemy = null) -> Enemy:
	var best: Enemy = null
	var best_v := INF
	for e in dir.enemies:
		if e == but or not is_instance_valid(e) or not _can_hit(e):
			continue
		var v := worth(e)
		if kind == "watch" and e.low_down() and not e.tall:
			v += 100000.0
		elif kind == "mortar":
			# a ship if there is one, otherwise wherever the most of them are standing together
			v = v * 0.2 - 100.0 * dir.around(e.global_position, blast()).size() - (400.0 if e.ship else 0.0)
		elif kind == "net":
			if e.held > 0.0 or e.ship or e.kind in ["squid", "hollow"]:
				continue
			v -= 500.0 if e.fly else e.speed * 40.0
		if v < best_v:
			best_v = v
			best = e
	return best

# how little it wants this one: the least goes first
func worth(e: Enemy) -> float:
	match aims:
		"tough":
			return -e.hp
		"weak":
			return e.hp
	return e.remaining()

func blast() -> float:
	return float(G.TOWERS.mortar.splash[level]) * (1.3 if master == "heavy" else 1.0) * (1.25 if G.built("grapnel") else 1.0)

# nothing has hold of it, or has shut it up, or knocked it out
func can_work() -> bool:
	return disabled <= 0.0 and grabbed == null and burning <= 0.0 and sealed <= 0.0

# ---------- fire ----------
func can_burn() -> bool:
	return burning <= 0.0 and wet <= 0.0

func ignite(secs: float) -> void:
	if wet > 0.0:
		dir.fx.puff(position + Vector3(0, 1.4, 0), Color(0.85, 0.88, 0.9, 0.7), 8, 0.8)
		return
	burning = maxf(burning, minf(secs, 3.0) if G.built("pumps") else secs)
	if flames == null:
		flames = dir.fx.blaze(1.25)
		add_child(flames)
		flames.position = Vector3(0, pup.metres() * 0.45, 0.35)
		world.set_light("fire%d" % int(pad.index), position + Vector3(0, 1.6, 0.9), 6.0, 4.0, Color(1.0, 0.36, 0.08))
		Audio.sfx("fire")
		dir.burned.emit(self)

func douse(by_hand: bool) -> void:
	burning = 0.0
	inked = 0.0
	wet = 16.0 if by_hand else 4.0
	if flames:
		flames.queue_free()
		flames = null
	world.clear_light("fire%d" % int(pad.index))
	if by_hand:
		dir.fx.splash(position + Vector3(0, 1.0, 0))
		Audio.sfx("douse")
	dir.fx.puff(position + Vector3(0, 1.4, 0), Color(0.85, 0.88, 0.9, 0.7), 12, 1.1)
	dir.unburned.emit(self)

func _physics_process(delta: float) -> void:
	t += delta
	recoil = maxf(0.0, recoil - delta * 4.0)
	wet = maxf(0.0, wet - delta)
	pup.extra_scale = Vector2(1.0 + recoil * 0.03, 1.0 - recoil * 0.04)
	if pennant:
		pennant.rotation.y = sin(t * 1.7 + position.x) * 0.22
	if burning > 0.0:
		burning -= delta
		pup.set_param("tint", Color(0.52, 0.42, 0.40, 1.0))
		_beam_off()
		if burning <= 0.0:
			douse(false)
		return
	if inked > 0.0:
		inked = maxf(0.0, inked - delta)
	if sealed > 0.0:
		sealed -= delta
		pup.set_param("tint", Color(0.95, 0.50, 0.52, 1.0))
		_beam_off()
		if sealed <= 0.0:
			break_seal()
		return
	if disabled > 0.0 or grabbed != null:
		if grabbed != null and (not is_instance_valid(grabbed) or grabbed.dead):
			grabbed = null
		disabled = maxf(0.0, disabled - delta * (1.0 + 2.0 * sung))
		pup.set_param("tint", Color(0.6, 0.6, 0.78, 1.0))
		_beam_off()
		return
	pup.set_param("tint", Color(0.80, 0.90, 1.0, 1.0) if wet > 4.0 else (Color(0.50, 0.44, 0.66, 1.0) if inked > 0.0 else Color(1, 1, 1, 1)))
	if ring.visible:
		ring.radius = range_now()
	if dir.phase != "night":
		_beam_off()
		return
	cd -= delta
	if aim and is_instance_valid(aim) and not aim.dead:
		pup.aim_at(aim.global_position)
	if kind == "lamp":
		_lamp(delta)
		return
	if kind == "prism":
		_split(delta)
		return
	if kind == "sing":
		_hum(delta)
		return
	if arms:
		arms.tick(delta)
		return
	if echo_t > 0.0:
		echo_t -= delta
		if echo_t <= 0.0:
			_ring_out(0.5)
	if cd > 0.0:
		return
	if kind == "bell":
		var hit := false
		for e in dir.enemies:
			if is_instance_valid(e) and _can_hit(e):
				hit = true
				break
		if not hit:
			return
		cd = reload()
		if master == "echo":
			echo_t = 0.65
		_ring_out(1.0)
		return
	aim = _pick()
	if aim == null:
		return
	pup.aim_at(aim.global_position)
	cd = reload()
	recoil = 1.0
	shots += 1
	match kind:
		"harpoon":
			dir.fx.bolt(top(), aim, dmg_now(), "harpoon", 1 if master == "chain" else 0)
			Audio.sfx("harpoon")
		"watch":
			var dmg := dmg_now() * (0.5 if aim.low_down() and not aim.tall else 1.0)
			alt = not alt
			var off := Vector3(0.25 if alt else -0.25, 0, 0)
			dir.fx.shell(top() + off, aim, dmg, "watch", 1.9 if master == "flak" else 0.0)
			dir.fx.sparks(top() + off, Color(1.0, 0.85, 0.5))
			Audio.sfx("cannon")
		"mortar":
			_throw_anchor(aim, 0.0)
			if master == "pair" and shots % 2 == 0:
				var other := _pick(aim)
				_throw_anchor(other if other else aim, 0.7)
		"net":
			_throw_net(aim)
		"wave":
			_throw_wave(aim)

func _ring_out(k: float) -> void:
	recoil = 1.0
	pup.play_once("ring")
	dir.fx.ring(position, range_now(), Color(0.55, 0.85, 1.0, 0.9 * (0.4 + 0.6 * k)), 0.55)
	world.flash_light(position + Vector3(0, 1.0, 0), range_now() * 1.2, 3.0 * k, Color(0.5, 0.85, 1.0), 0.4)
	Audio.sfx("bell", 0.4 + 0.6 * k)
	for e in dir.enemies.duplicate():
		if is_instance_valid(e) and _can_hit(e):
			e.stagger((float(G.TOWERS.bell.stun[level]) + ((0.4 if G.woken("clapper") else 0.2) if G.has_relic("clapper") else 0.0) + 0.1 * LongWatch.have("bell") + Folk.stun()) * k)
			e.hurt(dmg_now() * k, "bell")

# ---------- chapter 4 ----------
# the Tide Engine: everything in an arc towards the nearest creature is carried back the way it came
func _throw_wave(e: Enemy) -> void:
	var at := e.global_position
	var way := Vector2(at.x - position.x, at.z - position.z).normalized()
	Audio.sfx("wave")
	dir.fx.puff(_muzzle(), Color(0.80, 0.95, 0.97, 0.8), 12, 0.8)
	dir.fx.wave(Vector3(position.x, minf(position.y, at.y + 0.6), position.z), at, range_now())
	dir.wave_goes(self, way)

# the Singing Stone: a ring goes out from it now and then. What it does is worked out in Director._sings
func _hum(delta: float) -> void:
	hum_t -= delta
	if hum_t <= 0.0:
		hum_t = 3.2
		dir.fx.ring(position, range_now(), Color(0.55, 0.92, 1.0, 0.45), 1.1)
		world.flash_light(top(), 5.0, 2.0, Color(0.5, 0.88, 1.0), 0.9)

func _muzzle() -> Vector3:
	var m := pup.model.find_child("muzzle", true, false) if pup.model else null
	return (m as Node3D).global_position if m else top()

const FLIGHT := 0.95
func _throw_anchor(e: Enemy, off: float) -> void:
	var from := _muzzle()
	var to := e.ahead(FLIGHT) + Vector3(randf_range(-off, off), 0.15, randf_range(-off, off))
	var dmg := dmg_now()
	var r := blast()
	var stuns := master == "heavy"
	dir.fx.puff(from, Color(0.9, 0.86, 0.78, 0.8), 10, 0.8)
	world.flash_light(from, 5.0, 3.5, Color(1.0, 0.75, 0.4), 0.2)
	Audio.sfx("mortar")
	# (not through self: this defence may have been sold by the time it lands)
	var d := dir
	dir.fx.lob(from, to, FLIGHT, "anchor_shot", 2.2 + flat_dist(from, to) * 0.18, func(at: Vector3): d.anchor_lands(at, r, dmg, stuns), 1.0, 8.0)

func _throw_net(e: Enemy) -> void:
	var from := _muzzle()
	var to := e.ahead(0.42) + Vector3(0, e.hit_point().y - e.global_position.y, 0)
	var n := int(G.TOWERS.net["catch"][level]) + (2 if master == "wide" else 0)
	var secs := float(G.TOWERS.net.hold[level]) + (0.4 if G.has_pet("tideeel") else 0.0)
	if G.built("wire"):
		secs *= 1.5
	var dmg := dmg_now()
	var tar := master == "tar"
	Audio.sfx("net")
	# it may well be gone before the net comes down
	var who: WeakRef = weakref(e)
	var d := dir
	dir.fx.lob(from, to, 0.42, "net_ball", 0.7, func(at: Vector3): d.net_lands(at, n, secs, dmg, tar, who.get_ref()), 1.3, 9.0)

func _lamp(delta: float) -> void:
	if aim == null or not is_instance_valid(aim) or not _can_hit(aim):
		aim = _pick(aim2 if is_instance_valid(aim2) else null)
	if beams.size() > 1 and (aim2 == null or not is_instance_valid(aim2) or aim2 == aim or not _can_hit(aim2)):
		aim2 = _pick(aim)
	if aim == null and aim2 != null:
		aim = aim2
		aim2 = null
	lamp_tick -= delta
	var tick := lamp_tick <= 0.0
	if tick:
		lamp_tick = 0.18
	_burn(0, aim, delta, tick)
	if beams.size() > 1:
		_burn(1, aim2, delta, tick)

# one light on as many creatures as it has beams, nearest to the door first
func _split(delta: float) -> void:
	lamp_tick -= delta
	var tick := lamp_tick <= 0.0
	if tick:
		lamp_tick = 0.18
		targets.clear()
		for e in dir.enemies:
			if is_instance_valid(e) and _can_hit(e):
				targets.append(e)
		targets.sort_custom(func(a, b): return worth(a) < worth(b))
		if targets.size() > beams.size():
			targets.resize(beams.size())
	targets = targets.filter(func(e): return is_instance_valid(e) and not e.dead)
	if pup.turret:
		pup.turret.rotation.y += delta * (1.6 if targets.is_empty() else 0.5)
	var spare := beams.size() - targets.size() if master == "focus" and not targets.is_empty() else 0
	for i in beams.size():
		_burn(i, targets[i] if i < targets.size() else null, delta * (1.0 + (spare if i == 0 else 0)), tick and i < 3)

func _burn(i: int, e, delta: float, tick: bool) -> void:
	if e == null or not is_instance_valid(e) or e.dead:
		_one_beam_off(i)
		return
	var a := top()
	var b: Vector3 = e.hit_point()
	for m in beams[i]:
		m.visible = true
		m.position = (a + b) * 0.5
		var dvec := b - a
		var up := dvec.normalized()
		var wk := (1.0 + sin(t * 30.0 + i) * 0.15) * (1.35 if master == "white" else 1.0) * beam_w
		var basis_x := up.cross(Vector3.FORWARD if absf(up.z) < 0.9 else Vector3.RIGHT).normalized()
		var basis_z := basis_x.cross(up).normalized()
		m.basis = Basis(basis_x * wk, up * dvec.length(), basis_z * wk)
	if i < 2:
		world.set_light("lampbeam%d_%d" % [int(pad.index), i], b, 3.5, 2.5, Color(1.0, 0.75, 0.4) if kind != "prism" else Color(0.95, 0.92, 0.72))
	e.hurt(dmg_now() * delta, kind)
	if kind == "lamp":
		e.slow = maxf(e.slow, 0.25)
	if tick:
		dir.fx.sparks(b, Color(1.0, 0.8, 0.4))

func _one_beam_off(i: int) -> void:
	if beams[i][0].visible:
		beams[i][0].visible = false
		beams[i][1].visible = false
		world.clear_light("lampbeam%d_%d" % [int(pad.index), i])

func _beam_off() -> void:
	if arms:
		arms.rest()
	for i in beams.size():
		_one_beam_off(i)
