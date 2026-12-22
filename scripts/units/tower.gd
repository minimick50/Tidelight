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
var beam: MeshInstance3D
var beam_core: MeshInstance3D
var ring: Fx.Ring
var t := 0.0
var recoil := 0.0
var lamp_tick := 0.0
var alt := false

const TOWER_SCALE := 1.15

static var _beam_mats := {}

static func beam_mat(core: bool) -> StandardMaterial3D:
	if _beam_mats.has(core):
		return _beam_mats[core]
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_color = Color(1.0, 0.92, 0.7, 0.95) if core else Color(1.0, 0.62, 0.25, 0.35)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_beam_mats[core] = m
	return m

func setup(k: String, lvl: int, p: Dictionary, d: Director) -> void:
	kind = k
	level = lvl
	pad = p
	dir = d
	world = d.world
	position = p.pos
	pup = Puppet.new()
	add_child(pup)
	pup.setup(world, sprite_name(), G.SPRITE_H.get(sprite_name(), 2.5) * TOWER_SCALE, 0.0, 0.8)
	if kind == "lamp":
		for core in [false, true]:
			var m := MeshInstance3D.new()
			var c := CylinderMesh.new()
			c.top_radius = 0.05 if core else 0.22
			c.bottom_radius = c.top_radius
			c.height = 1.0
			c.radial_segments = 8
			m.mesh = c
			m.material_override = beam_mat(core)
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visible = false
			world.fx_root.add_child(m)
			if core:
				beam_core = m
			else:
				beam = m
	ring = dir.fx.range_ring(position, range_now(), Color(1.0, 0.84, 0.5, 0.85))
	ring.visible = false
	_refresh_look()

func _exit_tree() -> void:
	# the whole island leaves the tree during a boat trip and comes back: only clean up when really removed
	if not is_queued_for_deletion():
		return
	if ring:
		ring.queue_free()
	if beam:
		beam.queue_free()
		beam_core.queue_free()
	world.clear_light("tw%d" % int(pad.index))
	world.clear_light("lampbeam%d" % int(pad.index))

func sprite_name() -> String:
	return "%s_%d" % [kind, level + 1]

func stat(n: String) -> float:
	return float(G.TOWERS[kind][n][level])

# reach tonight: fog cuts it, a storm carries the bells, a lit road lantern beside it helps
func range_now() -> float:
	return stat("range") * dir.range_k(self)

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
	var d := stat("dmg") * Trader.dmg_k()
	if kind == "harpoon" and G.has_pet("spearcrab"):
		d *= 1.1
	if kind == "harpoon" and Trader.on("heads"):
		d *= 1.15
	return d

func _refresh_look() -> void:
	pup.set_sprite(sprite_name(), G.SPRITE_H.get(sprite_name(), 2.5) * TOWER_SCALE)
	var lr = {"harpoon": 4.0, "bell": 4.5, "lamp": 6.5, "watch": 5.0}[kind]
	# the glow of its lanterns, held a little towards the camera so the side we see is lit
	world.set_light("tw%d" % int(pad.index), position + Vector3(0.25, pup.metres() * 0.55 + 0.55, 1.35), lr, 2.6 if kind != "lamp" else 3.6, Color(1.0, 0.76, 0.47))

func set_level(l: int) -> void:
	level = l
	_refresh_look()
	ring.radius = range_now()
	dir.fx.build_dust(position)

func show_range(on: bool) -> void:
	ring.visible = on

func top() -> Vector3:
	return pup.top_point()

static func flat_dist(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()

func _can_hit(e: Enemy) -> bool:
	if e.dead or not e.visible:
		return false
	if e.fly and not G.TOWERS[kind].air:
		return false
	if not e.fly and not G.TOWERS[kind].ground:
		return false
	return flat_dist(position, e.global_position) <= range_now()

func _pick() -> Enemy:
	var best: Enemy = null
	var best_v := INF
	for e in dir.enemies:
		if not is_instance_valid(e) or not _can_hit(e):
			continue
		var v: float = e.remaining()
		if kind == "watch" and not e.fly:
			v += 1000.0
		if v < best_v:
			best_v = v
			best = e
	return best

func _physics_process(delta: float) -> void:
	t += delta
	recoil = maxf(0.0, recoil - delta * 4.0)
	pup.extra_scale = Vector2(1.0 + recoil * 0.03, 1.0 - recoil * 0.04)
	if disabled > 0.0:
		disabled -= delta
		pup.set_param("tint", Color(0.6, 0.6, 0.78, 1.0))
		_beam_off()
		return
	pup.set_param("tint", Color(1, 1, 1, 1))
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
		cd = stat("rate") * dir.rate_k(self)
		recoil = 1.0
		pup.play_once("ring")
		dir.fx.ring(position, range_now(), Color(0.55, 0.85, 1.0, 0.9), 0.55)
		world.flash_light(position + Vector3(0, 1.0, 0), range_now() * 1.2, 3.0, Color(0.5, 0.85, 1.0), 0.4)
		Audio.sfx("bell")
		for e in dir.enemies.duplicate():
			if is_instance_valid(e) and _can_hit(e):
				e.stun = maxf(e.stun, float(G.TOWERS.bell.stun[level]) + (0.2 if G.has_relic("clapper") else 0.0))
				e.hurt(dmg_now(), "bell")
		return
	aim = _pick()
	if aim == null:
		return
	pup.aim_at(aim.global_position)
	cd = stat("rate") * dir.rate_k(self)
	recoil = 1.0
	if kind == "harpoon":
		dir.fx.bolt(top(), aim, dmg_now(), "harpoon")
		Audio.sfx("harpoon")
	elif kind == "watch":
		var dmg := dmg_now() * (1.0 if aim.fly else 0.5)
		alt = not alt
		var off := Vector3(0.25 if alt else -0.25, 0, 0)
		dir.fx.shell(top() + off, aim, dmg, "watch")
		dir.fx.sparks(top() + off, Color(1.0, 0.85, 0.5))
		Audio.sfx("cannon")

func _lamp(delta: float) -> void:
	if aim == null or not is_instance_valid(aim) or not _can_hit(aim):
		aim = _pick()
	if aim == null:
		_beam_off()
		return
	var a := top()
	var b := aim.hit_point()
	for m in [beam, beam_core]:
		m.visible = true
		m.position = (a + b) * 0.5
		var dvec := b - a
		var up := dvec.normalized()
		var wk := 1.0 + sin(t * 30.0) * 0.15
		var basis_x := up.cross(Vector3.FORWARD if absf(up.z) < 0.9 else Vector3.RIGHT).normalized()
		var basis_z := basis_x.cross(up).normalized()
		m.basis = Basis(basis_x * wk, up * dvec.length(), basis_z * wk)
	world.set_light("lampbeam%d" % int(pad.index), b, 3.5, 2.5, Color(1.0, 0.75, 0.4))
	aim.hurt(dmg_now() * delta, "lamp")
	aim.slow = maxf(aim.slow, 0.25)
	lamp_tick -= delta
	if lamp_tick <= 0.0:
		lamp_tick = 0.18
		dir.fx.sparks(b, Color(1.0, 0.8, 0.4))

func _beam_off() -> void:
	if beam and beam.visible:
		beam.visible = false
		beam_core.visible = false
		world.clear_light("lampbeam%d" % int(pad.index))
