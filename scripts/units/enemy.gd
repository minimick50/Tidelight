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
var at_door := false         # one of the great ones has got there, and beats on it
var beat := 0.0              # how long until its next blow
var boss_spawn := 9.0
var last_pos := Vector3.ZERO
var hit_flash := 0.0
var used_to := 0.0           # under steady fire the white of each hit wears off, or it would hide the creature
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
# chapter 3
var heavy := false           # a Saltback: nothing slows it, and bells do not stop it
var misted := false          # standing in a Mist Buoy's mist: most defences cannot aim at it
var mist := 0.0              # how much mist a Mist Buoy has left
var mist_node: Node3D
var over_lane := false       # a flyer that keeps to a road
var high := FLY_ALT
var diving := 0.0            # a Stormwing on its way down (and back up)
var dive_cd := 1.2
var dives := 0
var prey = null              # what a Stormwing or an Anchor Squid has picked
var dive_from := Vector3.ZERO
var dive_alt := 0.0           # how high it was when it folded its wings
var struck := false
var shade_t := 0.0
var hold_t := 0.0            # how long an Anchor Squid goes on holding
var holds := 0
var spot := Vector3.INF      # the place in the water a squid is making for
var gaping := 0.0            # standing and staring at a moon flare: what flies has come down to look
var drop := 0.0              # how far down it has come, 0 to 1
var low := false             # the Hollow Light has come down to where everything can reach it
var dark_t := 9.0
var call_t := 14.0
# chapter 4
var tall := false            # an Arch Strider or the First Keeper: anything can aim at it, guns for flyers too
var shoved := 0.0            # how much further a wave is still carrying it back
var braced := 0.0            # it has just been carried back, and the next wave does less
var soaked := 0.0            # wet from a wave: slower
var riptide := false         # ...and hurt more
var ram_wind := 0.0          # a Ramhead rearing up
var ram_run := 0.0           # ...and running: how many metres are left of it
var ram_cd := 2.5
var rammed := {}             # the defences it has already hit
var tripped := 0.0           # caught by a bell while it was at it
var fallen := 0.0            # an Empty Suit in a heap: only light can finish it now
var falls := 0
var singed := 0.0
var mend_t := 1.0
var crusts := 0              # how much dark crystal is still on the First Keeper
var slam_t := 8.0
var slam_at := -1.0
var lamp_t := 14.0
var still_for := 0.0         # standing still to do something
var shielded := false        # beside a dark crystal
var cargo := "raider"        # who a landing boat puts ashore
# chapters 5 and 6: what each kind does is in Ways
var ways: Ways
var spurred := 0.0           # hurrying to a tune
var lace := 0.0              # wrapped in lace, which has to come off first
var strung := false          # one of the puppeteer's dancers
var lit := 0.0               # in the lighthouse beam just now
var glowing := 0.0           # burnt by a lamp just now
var barbed := 0.0
var cargo_n := 3

# what the later defences do to it (Arms)
var fight := 0.0             # a tin crab is in its way
var steady := 0.0            # it has just been stunned, and has its feet well apart: the next ring does less
var hoist := 0.0             # the crane has it in the air
var hoist_all := 1.0
var hoist_dmg := 0.0
var scalded := 0.0           # steam has softened its armour
var scald_k := 0.5           # ...to this much of what it was
var scared := 0.0            # running from a foghorn
var scare_rest := 0.0        # ...and not to be frightened again for a while
var rattled := 0.0           # ...and hurt more
var chill := 0.0             # how much northern ice it has had, 0 to 1
var iced := 0.0              # frozen solid
var ice_burst := 0.0         # what it does to the others if it breaks while it is
var thaw := 0.0
var ice_node: Node3D
var bugs := {}               # the fireflies on it: {t, dps, last, tw, tick, node}
var trail := PackedFloat32Array()      # where it was every half second, while there is a Slow Clock about
var trail_t := 0.0
var rewind := 0.0            # how much further back time is carrying it
var rewind_v := 0.0
var rewind_rest := 0.0       # and it does not work on it again for a while

const THROUGH_WATER := ["bell", "flare", "storm", "tide", "burst", "horn", "rod", "clock"]
const BRACE := 5.5           # how long it leans into the next wave after the last one
const STEADY := 0.9          # how long it stands with its feet apart after being stunned
const FLY_ALT := 3.6
const GIRTH := {"rowboat": 0.9, "brig": 3.0, "flagship": 4.6, "wreckback": 1.0, "saltback": 0.8, "ragwing": 1.4, "graveeel": 0.7, "squid": 0.8, "hollow": 3.2, "ramhead": 0.8, "strider": 1.8, "firstkeeper": 2.2,
	"sealserpent": 0.8, "pipecroc": 0.8, "treelobster": 0.9, "cloudram": 0.5, "pursebeast": 0.5, "drillmole": 0.5, "whale": 2.6, "puppeteer": 1.4, "walkingtree": 1.7, "organfish": 1.6,
	"moonammonite": 1.4, "galebird": 2.4, "lionship": 2.4, "liondeck": 2.6, "steamer": 2.4, "serpent": 2.8, "falselight": 2.2}
const BOSSES := ["boss", "flagship", "captain", "hollow", "firstkeeper", "whale", "puppeteer", "walkingtree", "organfish", "serpent", "moonammonite", "galebird", "lionship", "liondeck", "steamer", "falselight"]
const AFLOAT := ["whale", "serpent", "steamer", "liondeck"]      # bosses that stay in the water
const LIGHT := ["lamp", "prism", "beam", "serpent", "lance", "firefly", "burnglass"]      # what light does it
# ...and how far off it stands, so that nobody is inside the wall
const DOOR_ROOM := {"boss": 2.4, "hollow": 5.0, "firstkeeper": 1.8, "puppeteer": 1.5, "walkingtree": 2.6, "organfish": 2.4, "moonammonite": 2.2, "galebird": 4.4, "falselight": 3.4}
const DOOR_BEAT := 3.4       # one of the great ones, at the door: seconds from one blow to the next
const DIVE := 1.5            # seconds from a Stormwing's stoop to its strike, and as long again to climb away
const HOLD := 14.0           # an Anchor Squid lets go after this long and tries another
const MIST := 3.4            # how long lamps have to burn on a Mist Buoy to be rid of its mist
const VOLLEYS := 9           # a Gun-Brig fires this often, then stands out to sea again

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
		maxhp = LongWatch.boss_hp(k, day) * G.boss_kit(day)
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
	elif k == "saltback":
		heavy = true
	elif k == "ragwing":
		over_lane = true
		high = 4.4
	elif k == "hollow":
		over_lane = true
		high = 6.4
	elif k == "strider":
		tall = true
	elif k == "firstkeeper":
		tall = true
		crusts = 3
	ways = Ways.of(k, self, director)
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
	pup = Puppet.new()
	add_child(pup)
	pup.setup(world, k, h, 0.0 if ship or k == "squid" or k in AFLOAT else (0.9 if not fly else 0.6))
	pup.ride.add_child(aura)
	# the creatures of the last chapters are painted with their own darkness: they need only a little of the common kind
	pup.set_param("corrupt", 0.0 if human or kind == "falselight" else (0.22 if ways else 1.0))
	if ways:
		paint(BRIGHT)
	if k == "firstkeeper":
		# not until somebody lights his lamp for him
		_lose_part("flame")
		_lose_part("eyelight")
	if LongWatch.on(day) and k in BOSSES:
		_only_a_shape()
	if ways:
		_late_lights()
	elif ship:
		# the light of her own fires on the deck and the water
		for q in {"rowboat": [[0.6, 1.1, 4.0, 1.6]], "brig": [[2.4, 2.4, 7.5, 3.2]], "flagship": [[4.4, 3.4, 10.0, 4.4], [-2.6, 3.0, 8.0, 2.6]]}[k]:
			var fl := OmniLight3D.new()
			fl.light_color = Color(1.0, 0.42, 0.12)
			fl.omni_range = q[2]
			fl.light_energy = q[3]
			fl.shadow_enabled = false
			fl.position = Vector3(q[0], q[1], 0)
			pup.body.add_child(fl)
	if k == "mistbuoy":
		mist = MIST
		mist_node = dir.fx.mist(Director.MIST_R)
		pup.ride.add_child(mist_node)
	elif k == "hollow":
		var hl := OmniLight3D.new()
		hl.light_color = Color(0.35, 0.95, 0.88)
		hl.omni_range = 11.0
		hl.light_energy = 3.0
		hl.shadow_enabled = false
		hl.position = Vector3(0, -0.6, 1.5)
		pup.body.add_child(hl)
	bar = Fx.make_bar(0.9 + girth * 0.5, 0.11)
	bar.visible = false
	pup.ride.add_child(bar)
	t = randf() * 10.0

# its own colour, which it goes back to after anything that changes it for a while
var tint := Color.WHITE
func paint(c: Color) -> void:
	tint = c
	pup.set_param("tint", c)

# in the Long Watch what comes on the fourth nights is a memory of somebody: pale, cold and lit from inside, with nobody in it
func _only_a_shape() -> void:
	paint(Color(0.62, 0.86, 1.12))
	pup.set_param("corrupt", 0.0)
	pup.set_param("rim", 1.6)
	var l := OmniLight3D.new()
	l.light_color = Color(0.50, 0.85, 1.0)
	l.omni_range = 11.0
	l.light_energy = 4.5
	l.shadow_enabled = false
	l.position = Vector3(0, 2.4, 1.6)
	pup.body.add_child(l)

# the lights on the bosses of the last two chapters
func _late_lights() -> void:
	for q in {"whale": [[Color(0.55, 0.80, 1.0), 0.0, 3.2, 1.5, 9.0, 1.6]], "serpent": [[Color(0.55, 0.88, 1.0), 0.0, 4.6, 3.2, 13.0, 4.2], [Color(0.55, 0.40, 1.0), 0.0, 3.0, -4.4, 9.0, 2.4]], "walkingtree": [[Color(0.80, 0.86, 0.62), 0.0, 3.6, 3.0, 9.0, 2.0]], "galebird": [[Color(0.86, 0.93, 1.0), 0.0, -1.0, 1.0, 9.0, 2.2]], "puppeteer": [[Color(1.0, 0.84, 0.66), 0.0, 3.2, 2.4, 8.0, 2.2]], "lionship": [[Color(1.0, 0.50, 0.20), 0.0, 2.6, 2.6, 13.0, 5.0]], "liondeck": [[Color(1.0, 0.42, 0.12), 0.0, 3.0, 0.8, 10.0, 4.2]],
			"steamer": [[Color(1.0, 0.42, 0.12), 0.0, 2.6, 1.2, 10.0, 4.2]], "cook": [[Color(1.0, 0.45, 0.14), 0.0, 1.6, -0.3, 4.5, 2.0]], "raiddiver": [[Color(1.0, 0.45, 0.14), 0.0, 1.9, -0.2, 4.0, 1.6]],
			"falselight": [[Color(1.0, 0.72, 0.38), 0.0, 5.4, 1.4, 13.0, 4.0]], "organfish": [[Color(0.60, 0.35, 1.0), 0.0, 2.4, 2.0, 8.0, 1.8]], "moonammonite": [[Color(0.70, 0.78, 1.0), 0.0, 2.8, 1.6, 8.0, 2.4]]}.get(kind, []):
		var l := OmniLight3D.new()
		l.name = "ownlight"
		l.light_color = q[0]
		l.position = Vector3(q[1], q[2], q[3])
		l.omni_range = q[4]
		l.light_energy = q[5]
		l.shadow_enabled = false
		pup.body.add_child(l)

func make_small() -> void:
	small = true
	maxhp *= 0.5
	hp = maxhp
	speed *= 1.2
	pup.extra_scale = Vector2(0.72, 0.72)

var gift := 1                 # sea glass from somebody with a name
func make_named(n: Dictionary) -> void:
	title = str(n.name)
	gift = int(n.get("glass", 1))
	maxhp *= float(n.hp)
	hp = maxhp
	speed *= 0.85
	lateral = 0.0
	pup.extra_scale = Vector2(n.size, n.size)
	paint(n.tint)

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
	if ways:
		if kind in AFLOAT:
			lateral = 0.0
		ways.begin()
	if kind == "whale":
		pup.alt = -0.95
	_place()
	last_pos = position

var blocked_ms := 0

func start_flying(from: Vector3, to: Vector3) -> void:
	trail.clear()
	fly_t = 0.0
	fly_from = from
	fly_to = to
	fly_len = Vector2(from.x - to.x, from.z - to.z).length()
	fly_wave = randf_range(-1, 1)
	if ways and fly_len > 0.0:
		ways.begin()
	position = from
	pup.alt = FLY_ALT * lift + 0.6 + sin(t * 2.4) * 0.25

func hit_point() -> Vector3:
	return global_position + Vector3(0, pup.alt + (minf(pup.metres() * 0.45, 1.6) if ship else pup.metres() * 0.45), 0)

# where it will be in so many seconds, for anything that has to be thrown ahead of it
func ahead(secs: float) -> Vector3:
	if (fly and not over_lane) or kind == "squid" or held > 0.0 or stun > secs or fuse > 0.0 or hide_t > 0.0:
		return global_position
	var going := speed * (1.0 - slow) * (2.3 if rolling > 0.0 else 1.0)
	if anchor_d >= 0.0:
		return _spot(minf(dist + going * secs, anchor_d)) if not leaving else _spot(maxf(0.0, dist - going * secs))
	return _spot(minf(dist + going * secs, lane_len()))

# a flyer brought down in a net is within reach of everything
func low_down() -> bool:
	return not fly or held > 0.0 or diving > 0.0 or low or iced > 0.0 or gaping > 0.0

func net(secs: float, tar: bool, with := "net_drape") -> void:
	secs *= dir.patience
	if dead or secs < 0.05:
		return
	if ways and ways.netted(secs):
		return
	if ship or kind in BOSSES or kind in ["squid", "strider"]:
		slow = maxf(slow, 0.45)
		return
	if held <= 0.0 and drape == null:
		drape = ModelLib.make(with)
		pup.ride.add_child(drape)
		var m := pup.metres()
		var w: float = m * {"skipper": 1.05, "crab": 0.95, "raider": 0.42, "moth": 0.8, "stalker": 1.5, "wreckback": 0.75, "stormwing": 1.5, "ragwing": 1.5, "graveeel": 1.7, "ramhead": 1.05, "glassback": 0.95, "suit": 0.5, "tern": 1.6, "kelpwife": 0.55, "sealserpent": 1.9, "pipecroc": 1.2, "bellowfish": 1.5, "lacemoth": 1.9, "brollybat": 1.5, "whistlebird": 2.4, "kingfisher": 1.7, "treelobster": 1.0, "drillmole": 1.0, "waxseal": 1.0, "cook": 0.5, "raiddiver": 0.5, "wickrat": 0.6, "jestercrab": 1.4}.get(kind, 0.85)
		drape.scale = Vector3(w, m * 1.06, w) if with == "net_drape" else Vector3(w * 2.3, m * 2.6, w * 1.9)
	held = maxf(held, secs * (0.5 if title != "" or kind in ["wreckback", "saltback", "ragwing"] else 1.0))
	_dive_off()
	tarred = tar
	shown = maxf(shown, held)

func stagger(secs: float) -> void:
	if ways:
		ways.staggered()
	if ship or heavy or kind in ["hollow", "strider", "firstkeeper"] or kind in AFLOAT or (ways and kind in BOSSES) or fallen > 0.0:
		return
	if ram_wind > 0.0 or ram_run > 0.0:
		# caught off balance: down it goes, and everything hurts it more until it is up again
		_ram_off(6.0)
		tripped = 3.0
		secs = maxf(secs, 2.4)
		dir.stats.tripped = int(dir.stats.get("tripped", 0)) + 1
		dir.fx.text(hit_point() + Vector3(0, 1.0, 0), "tripped", Color(1.0, 0.92, 0.65), 24)
	if tripped <= 0.0:
		# the sooner after the last one, the less it does
		secs *= 1.0 - 0.65 * clampf((steady - stun) / STEADY, 0.0, 1.0)
	secs *= dir.patience
	stun = maxf(stun, secs)
	steady = maxf(steady, stun + STEADY)

# carried back along its way by a wave
func shove(metres: float, wet: float, rip: bool) -> void:
	if dead or held > 0.0 or swept > 0.0 or fuse > 0.0 or fallen > 0.0 or (fly and not over_lane) or kind == "squid":
		return
	soaked = maxf(soaked, wet)
	metres *= dir.patience
	riptide = riptide or rip
	throw_cd = maxf(throw_cd, 3.5)
	var k := 1.0
	if kind in BOSSES:
		k = 0.0
	elif heavy or kind == "strider":
		k = 0.25
	elif kind in ["wreckback", "ramhead", "ragwing", "brig", "treelobster", "cloudram", "pipecroc"]:
		k = 0.45
	if metres > 1.5 and braced > 0.0:
		# several Tide Engines side by side do not carry it out to sea for ever
		k *= 1.0 - 0.9 * sqrt(braced / BRACE)
	if k > 0.0:
		shoved = maxf(shoved, metres * k)
		if metres > 1.5:
			braced = BRACE
	if ram_run > 0.0 or ram_wind > 0.0:
		stagger(1.0)

# ---------- the later defences ----------
# can somebody with good eyes see it from the lighthouse?
func can_be_made_out() -> bool:
	return visible and not misted and swept <= 0.0 and not (sunk and shown <= 0.0) and not (ways and ways.under > 0.0)

func can_be_stopped() -> bool:
	return visible and dir.patience > 0.4 and not fly and not ship and not heavy and not tall and not sunk and fallen <= 0.0 and held <= 0.0 and hoist <= 0.0 and swept <= 0.0 and fuse <= 0.0 and in_water < 0.35 and not kind in BOSSES and kind != "squid" and not (ways and ways.under > 0.0)

func can_be_lifted() -> bool:
	return can_be_stopped() and girth < 0.6 and title == "" and iced <= 0.0 and hide_t <= 0.0 and ram_run <= 0.0

func can_be_scared() -> bool:
	return visible and scare_rest <= 0.0 and not ship and not kind in BOSSES and kind != "squid" and held <= 0.0 and iced <= 0.0 and hoist <= 0.0 and fallen <= 0.0 and fuse <= 0.0 and swept <= 0.0 and diving <= 0.0

func can_go_back() -> bool:
	return visible and dir.patience > 0.5 and trail.size() > 3 and not ship and not kind in AFLOAT and kind != "squid" and held <= 0.0 and iced <= 0.0 and hoist <= 0.0 and fallen <= 0.0 and fuse <= 0.0 and swept <= 0.0 and diving <= 0.0 and rewind <= 0.0 and rewind_rest <= 0.0 and still_for <= 0.0

func is_wet() -> bool:
	return soaked > 0.0 or sunk or (in_water > 0.05 and not fly)

func scald(secs: float, k: float) -> void:
	if scalded <= 0.0 and armor > 0.05:
		dir.fx.text(hit_point() + Vector3(0, 0.7, 0), "softened", Color(0.92, 0.97, 1.0), 18)
	scald_k = minf(scald_k, k) if scalded > 0.0 else k
	scalded = maxf(scalded, secs)

func lift_up(secs: float, dmg: float) -> void:
	hoist = secs
	hoist_all = secs
	hoist_dmg = dmg
	if ways:
		ways.staggered()

func scare(secs: float, deep: bool) -> void:
	shown = maxf(shown, 5.0)
	if ways:
		ways.staggered()
		if kind == "drillmole" and ways.under > 0.0:
			ways._up()
	if deep:
		rattled = 6.0
	if not can_be_scared():
		return
	_ram_off(3.0)
	scared = secs * dir.patience * (0.5 if heavy or tall or title != "" else 1.0)
	scare_rest = scared + 7.0
	throw_cd = maxf(throw_cd, scared + 1.0)

# one piece of northern ice has hit it. After enough of them it cannot move
func cool(bit: float, secs: float, burst: float) -> void:
	if iced > 0.0:
		return
	if ship or heavy or tall or kind in BOSSES or dir.patience < 0.5:
		chill = minf(0.55, chill + bit * 0.5)
		return
	if thaw > 0.0:
		chill = minf(0.6, chill + bit)
		return
	chill += bit
	if chill < 0.999:
		return
	chill = 0.0
	iced = secs * (0.5 if title != "" or kind in ["wreckback", "ragwing", "treelobster", "cloudram", "sealserpent"] else 1.0)
	thaw = iced + 3.0
	ice_burst = burst
	_dive_off()
	_ram_off(3.0)
	scared = 0.0
	stun = 0.0
	hide_t = 0.0
	shown = maxf(shown, iced)
	if ways:
		ways.staggered()
	dir.stats.iced = int(dir.stats.get("iced", 0)) + 1
	if ice_node == null:
		ice_node = ModelLib.make("ice_block")
		pup.ride.add_child(ice_node)
	var w := clampf(pup.metres() * 0.62 + girth * 0.8, 0.55, 3.2)
	ice_node.scale = Vector3(w, clampf(pup.metres() * 0.95, 0.6, 3.4), w)
	pup.set_param("tint", tint * Color(0.62, 0.86, 1.0, 1.0))
	Audio.at(position).sfx("chip", 0.9, 0.7)

func _thaws() -> void:
	if ice_node:
		dir.fx.sparks(hit_point(), Color(0.75, 0.95, 1.0))
		ice_node.queue_free()
		ice_node = null
	pup.set_param("tint", tint)

func settle(tw, dps: float, last: float) -> void:
	if dead or not bugs.is_empty():
		return
	var n: CPUParticles3D = dir.fx.swarm(clampf(pup.metres() * 0.42 + girth * 0.4, 0.35, 2.2), 18 if girth < 1.0 else 30)
	pup.ride.add_child(n)
	bugs = {"t": last, "dps": dps, "last": last, "tw": tw, "tick": 0.0, "node": n}

func _bugs(delta: float) -> void:
	bugs.t -= delta
	bugs.tick -= delta
	bugs.node.position = Vector3(0, pup.alt + pup.metres() * 0.45, 0)
	if bugs.t <= 0.0:
		bugs.node.queue_free()
		bugs = {}
		return
	if bugs.tick <= 0.0:
		bugs.tick = 0.25
		hurt(bugs.dps * 0.25, "firefly")

# to where it was so many seconds ago
func go_back(secs: float) -> void:
	var half := kind in BOSSES or title != ""
	var i := maxi(0, trail.size() - 1 - roundi(secs * (0.5 if half else 1.0) * 2.0))
	var by := (fly_t if fly and not over_lane else dist) - trail[i]
	trail.clear()
	if by <= 0.0:
		return
	rewind = by
	rewind_v = by / 0.55
	rewind_rest = 11.0
	_ram_off(3.0)
	dir.fx.puff(hit_point(), Color(1.0, 0.94, 0.74, 0.55), 6, 0.6)

func _runs_back(delta: float) -> void:
	var by := minf(rewind, rewind_v * delta)
	rewind -= by
	if fly and not over_lane:
		fly_t = maxf(0.0, fly_t - by)
		_glide()
	else:
		dist = maxf(0.0, dist - by)
		pup.face_moves = false
		_place()
	last_pos = position
	if rewind <= 0.0:
		pup.face_moves = not (kind in BOSSES and kind in AFLOAT)

# running from the horn
func _flees(sp: float, delta: float) -> void:
	last_pos = position
	if fly and not over_lane:
		fly_t = maxf(0.0, fly_t - sp * delta / fly_len)
		_glide()
	else:
		dist = maxf(0.0, dist - sp * delta)
		_place()
		in_water = world.tide - position.y
		if not over_lane:
			# (what is under the water or the ground runs there, and an eel does not come down to run)
			pup.alt = alt_was if alt_was < -0.3 or kind == "graveeel" else absf(sin(t * 14.0)) * 0.14
	if randf() < delta * 1.6:
		dir.fx.text(hit_point() + Vector3(0, 0.6, 0), "!", Color(1.0, 0.92, 0.6), 26)
	_face()

func _glide() -> void:
	var p := fly_from.lerp(fly_to, fly_t)
	var v := fly_to - fly_from
	# (it weaves, but it starts from where it is and ends where it means to)
	position = p + Vector3(-v.z, 0, v.x).normalized() * sin(fly_t * 6.0 + fly_wave * 3.0) * 2.0 * (1.0 - fly_t) * minf(1.0, fly_t * 5.0) * minf(1.0, fly_len / 10.0)

func lane_len() -> float:
	return float(world.lanes[lane].len)

func door_d() -> float:
	return lane_len() - float(DOOR_ROOM.get(kind, 0.0))

func on_tide_changed(_low: bool) -> void:
	if fly or dead or swept > 0.0 or kind == "squid" or kind in AFLOAT:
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
	if dead or dir.turned_back(self):
		return
	if kind in BOSSES and not kind in AFLOAT:
		dist = door_d()
		if not at_door:
			at_door = true
			beat = DOOR_BEAT * 0.6
			dir.at_the_door(self)
		return
	dead = true
	if ways:
		ways.leaks()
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
	if ways:
		amount = ways.takes(amount, src)
		if amount <= 0.0 or dead:
			return
	if dir.boxed("hot") and src != "tide":
		amount *= GlassBox.HOT
	if not dir.flare_zones.is_empty() and dir.starlit(position):
		amount *= Director.STARLIT if not kind in BOSSES else Director.STARLIT_BOSS
	if dir.noise > 0.0 and src in ["harpoon", "watch", "mortar", "net", "sling", "ice", "thunder"] and randf() < 0.72:
		if randf() < 0.25:
			dir.fx.text(hit_point() + Vector3(0, 0.6, 0), "wide", Color(0.95, 0.88, 0.65), 17)
		return
	if kind == "graveeel" and src in ["lamp", "prism", "beam"]:
		# their light goes down through the water and finds it
		shown = maxf(shown, 1.6)
	elif sunk and not src in THROUGH_WATER:
		return
	if src in ["bell", "flare", "storm", "horn", "rod"]:
		shown = 60.0 if src == "bell" and G.built("deepbell") else 4.0
	if mist > 0.0 and (src in LIGHT or src == "flare"):
		burn_mist(amount / 45.0 if src != "flare" else MIST)
	if src in LIGHT:
		if kind == "glassback" or kind == "splinter":
			amount *= 0.2 if kind == "glassback" else 0.5
			if kind == "glassback" and randf() < 0.05:
				dir.fx.sparks(hit_point(), Color(0.72, 0.55, 1.0))
		elif crusts > 0:
			amount *= 1.0 - 0.25 * crusts
	if fallen > 0.0:
		# in a heap on the ground: light gets into it, nothing else does
		if src in LIGHT or src in ["flare", "storm"]:
			singed += amount
			if singed > maxhp * 0.06:
				dir.stats.finished = int(dir.stats.get("finished", 0)) + 1
				dir.note_dmg(src, singed)
				last_src = src
				hp = 0.0
				dead = true
				died.emit(self)
				queue_free()
		return
	if tripped > 0.0:
		amount *= 1.5
	if src == "beam":
		lit = 0.8
	elif src in ["lamp", "prism"]:
		glowing = 0.8
	if iced > 0.0:
		amount *= 1.25
	if rattled > 0.0:
		amount *= 1.25
	if not bugs.is_empty() and is_instance_valid(bugs.tw) and bugs.tw.master == "grass":
		amount *= 1.15
	if lit > 0.0 and G.has_relic("songbone"):
		amount *= 1.16 if G.woken("songbone") else 1.08
	if glowing > 0.0 and G.has_pet("glassray"):
		amount *= 1.06
	if fly and G.has_pet("tentfish"):
		amount *= 1.08
	if held > 0.0 and G.built("meshes"):
		amount *= 1.2
	if src == "harpoon" and G.built("barbs"):
		barbed = 2.5
	if lace > 0.0 and src != "tide":
		lace -= amount * (4.0 if src in LIGHT or src == "flare" else 1.0)
		if lace <= 0.0:
			lace = 0.0
			paint(BRIGHT if ways else Color.WHITE)
			dir.fx.puff(hit_point(), Color(0.95, 0.93, 1.0, 0.8), 8, 0.6)
		return
	if soaked > 0.0 and riptide:
		amount *= 1.2
	if shielded and src != "tide":
		amount *= 0.55
	var a := armor
	if src == "lamp" or src == "tide" or src == "beam":
		a *= 0.25
	elif src in ["kettle", "clock"]:
		a = 0.0
	elif src in ["firefly", "burnglass"]:
		a *= 0.25
	elif src in ["prism", "lance", "rod", "thunder"]:
		a *= 0.5
	elif src == "sling":
		a = minf(0.9, a * 1.25)
	if scalded > 0.0:
		a *= scald_k
	var dmg := amount * (1.0 - a)
	if ship and G.has_relic("signals"):
		dmg *= 1.3 if G.woken("signals") else 1.15
	if rolling > 0.0:
		dmg *= 0.6
	if tarred and held > 0.0:
		dmg *= 1.4
	dir.note_dmg(src, minf(dmg, maxf(hp, 0.0)))
	last_src = src
	hp -= dmg
	# the lamps and the beam burn all the time, so they only warm it a little
	hit_flash = maxf(hit_flash, 0.03) if src in ["lamp", "beam", "prism", "firefly", "burnglass"] else 0.12
	if kind == "urchin" and not rolled and hp < maxhp * 0.6:
		rolled = true
		rolling = 2.6
	if kind == "bellcrab" and hide_cd <= 0.0 and dmg > 12.0 and randf() < 0.35:
		hide_t = 1.4
		hide_cd = 5.0
	if kind in ["wreckback", "strider"] and not spilled and hp < maxhp * 0.5 and hp > 0.0:
		spilled = true
		dir.spill(self)
		if kind == "strider":
			_lose_part("net")
	if ways:
		ways.hurt_now()
	if crusts > 0 and hp < maxhp * 0.25 * crusts:
		crusts -= 1
		_lose_part("crust%d" % (3 - crusts))
		still_for = maxf(still_for, 1.6)
		dir.crust_breaks(self)
	if kind == "suit" and hp <= 0.0 and falls == 0 and not src in LIGHT and not src in ["flare", "storm"]:
		falls = 1
		fallen = FALLEN
		singed = 0.0
		hp = maxhp * 0.5
		stun = 0.0
		pup.pose = "down"
		dir.fx.puff(global_position + Vector3(0, 0.8, 0), Color(0.45, 0.42, 0.36, 0.8), 12, 0.9)
		dir.fx.splash(position)
		Audio.at(position).sfx("clatter", 0.8)
	bar.visible = not kind in BOSSES and title == ""
	bar_t = 2.2
	bar.set_alpha(1.0)
	bar.ratio = clampf(hp / maxhp, 0.0, 1.0)
	bar.queue_redraw()
	if hp <= 0.0:
		dead = true
		if kind == "squid" or ways:
			let_go()
		if ways:
			ways.dies()
		died.emit(self)
		queue_free()

const FALLEN := 4.0          # an Empty Suit lies there this long before it gets up

# a piece of the model comes off for good
func _lose_part(n: String) -> void:
	var m := pup.model.find_child(n, true, false) if pup.model else null
	if m:
		(m as Node3D).visible = false

func _show_part(n: String) -> void:
	var m := pup.model.find_child(n, true, false) if pup.model else null
	if m:
		(m as Node3D).visible = true

const BRIGHT := Color(1.16, 1.16, 1.18, 1.0)      # the same creatures by night: dark shells, a little lifted off the dark road

func paint_lace() -> void:
	pup.set_param("tint", Color(1.35, 1.32, 1.45, 1.0))

func remaining() -> float:
	if kind == "squid":
		return 30.0
	if kind in AFLOAT:
		return maxf(0.0, anchor_d - dist) + 12.0
	if fly and not over_lane:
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
	if ship or kind in AFLOAT:
		p.y = world.tide
	elif p.y < 0.4 and world.lanes[lane].rule == "boats":
		# swimming in: at whatever height the sea is, until the ground comes up to meet it
		p.y = maxf(p.y if p.y > 0.05 else -9.0, world.tide - 0.24)
	return p

# (after it has moved, whichever way it flies)
func _come_down() -> void:
	pup.alt = minf(pup.alt, lerpf(6.0, 0.9, smoothstep(0.0, 1.0, drop)))

func _physics_process(delta: float) -> void:
	if dead:
		return
	t += delta
	hit_flash = maxf(0.0, hit_flash - delta)
	used_to = lerpf(used_to, hit_flash, 1.0 - exp(-1.8 * delta))
	hide_cd -= delta
	shown = maxf(0.0, shown - delta)
	if gaping > 0.0 or drop > 0.0:
		gaping = maxf(0.0, gaping - delta)
		drop = move_toward(drop, 1.0 if gaping > 0.0 else 0.0, delta * 1.8)
		if fly:
			_come_down.call_deferred()
	if ways or spurred > 0.0 or lit > 0.0 or glowing > 0.0 or barbed > 0.0:
		spurred = maxf(0.0, spurred - delta)
		lit = maxf(0.0, lit - delta)
		glowing = maxf(0.0, glowing - delta)
		barbed = maxf(0.0, barbed - delta)
	pup.set_param("flash", maxf(0.0, hit_flash - used_to * 0.9) * (4.0 if girth < 1.2 and not kind in BOSSES else (1.2 if not ways else 0.10)))
	if bar.visible:
		bar_t -= delta
		bar.set_alpha(clampf(bar_t / 0.6, 0.0, 1.0))
		if bar_t <= 0.0:
			bar.visible = false
	var ar := pup.metres() * (1.1 if not kind in ["boss", "hollow"] else 0.8)
	aura.scale = Vector3(ar, 1, ar * 0.7)
	aura.position = Vector3(0, 0.05, 0)
	aura.visible = pup.alt < 1.0 and not human and not sunk
	bar.position = Vector3(0, pup.alt + minf(pup.metres(), 4.6) + 0.25, 0)
	if not bugs.is_empty():
		_bugs(delta)
		if dead:
			return
	if scalded > 0.0 or scare_rest > 0.0 or rattled > 0.0 or thaw > 0.0 or chill > 0.0:
		scalded = maxf(0.0, scalded - delta)
		scare_rest = maxf(0.0, scare_rest - delta)
		rattled = maxf(0.0, rattled - delta)
		thaw = maxf(0.0, thaw - delta)
		chill = maxf(0.0, chill - delta * 0.10)
	steady = maxf(0.0, steady - delta)
	if swept > 0.0:
		swept -= delta
		if swept <= 0.0:
			lane = "road"
			dist = 0.0
			alt_was = 0.0
			pup.alt = 0.0
			trail.clear()
			visible = true
			_place()
		return
	if iced > 0.0:
		iced -= delta
		if fly:
			lift = maxf(0.0, lift - delta * 3.0)
			pup.alt = move_toward(pup.alt, 0.1, delta * 9.0)
		if iced <= 0.0:
			_thaws()
		return
	if hoist > 0.0:
		hoist -= delta
		var hk := clampf(1.0 - hoist / hoist_all, 0.0, 1.0)
		# (from where it was: a diver is pulled up from under the water, and sinks again from the top of it)
		pup.alt = lerpf(minf(alt_was, 0.0), 2.6, smoothstep(0.0, 0.55, hk)) if hk < 0.86 else 2.6 * (1.0 - pow((hk - 0.86) / 0.14, 2.0))
		pup.body.rotation.z = sin(t * 9.0) * 0.22 * (1.0 if hk < 0.86 else 0.0)
		if hoist <= 0.0:
			pup.body.rotation.z = 0.0
			pup.alt = 0.0
			alt_was = 0.0
			dir.fx.puff(global_position, Color(0.75, 0.68, 0.55, 0.8), 10, 0.7)
			Audio.at(position).sfx("thud", 0.5, 1.2)
			hurt(hoist_dmg, "crane")
			if not dead:
				stagger(0.6)
		return
	if rewind > 0.0:
		_runs_back(delta)
		return
	if dir.clocks:
		rewind_rest = maxf(0.0, rewind_rest - delta)
		trail_t -= delta
		if trail_t <= 0.0:
			trail_t = 0.5
			trail.append(fly_t if fly and not over_lane else dist)
			if trail.size() > 24:
				trail.remove_at(0)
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
	braced = maxf(0.0, braced - delta)
	tripped = maxf(0.0, tripped - delta)
	if soaked > 0.0:
		soaked -= delta
		if soaked <= 0.0:
			riptide = false
	if fallen > 0.0:
		fallen -= delta
		if fallen < 1.0:
			pup.set_param("flash", 0.10 + 0.10 * sin(t * 26.0))
		if fallen <= 0.0:
			pup.pose = ""
			dir.stats.rose = int(dir.stats.get("rose", 0)) + 1
			dir.fx.ring(global_position, 1.8, Color(0.6, 0.35, 1.0, 0.9), 0.5)
			Audio.at(position).sfx("creak", 0.7)
		return
	if shoved > 0.0:
		# feet scrabbling, still facing the way it was going
		var back := minf(shoved, delta * 8.5)
		shoved -= back
		dist = maxf(0.0, dist - back)
		pup.face_moves = false
		_place()
		last_pos = position
		if shoved <= 0.0:
			pup.face_moves = true
		if randf() < delta * 8.0:
			dir.fx.splash(position)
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
	var sp := speed * (1.0 if heavy else 1.0 - slow) * dir.speed_k(self) * (0.68 if soaked > 0.0 and not heavy else 1.0) * (0.75 if barbed > 0.0 and not heavy else 1.0) * (ways.pace if ways else 1.0)
	if chill > 0.0:
		sp *= 1.0 - chill * (0.45 if not heavy and not kind in BOSSES else 0.30)
	if scared > 0.0:
		scared -= delta
		_flees(sp * 1.35, delta)
		return
	slow = maxf(0.0, slow - delta * 0.5)
	if rolling > 0.0:
		rolling -= delta
		sp *= 2.3
	last_pos = position
	if at_door and dist >= door_d():
		_beats(delta)
		return
	if kind == "boss":
		_boss(delta)
	elif kind in AFLOAT:
		ways.sail(sp, delta)
		return
	elif ship:
		_sail(sp, delta)
		return
	elif ways and ways.act(delta):
		if over_lane or fly:
			pup.alt = move_toward(pup.alt, (2.0 if low else (high if over_lane else FLY_ALT)) + 0.4 + sin(t * 1.4) * 0.2, delta * 2.4)
		_face()
		return
	elif torches > 0 and _torch(delta):
		return
	elif kind == "buoy" and _reaches_defence():
		return
	elif kind == "squid":
		_squid(sp, delta)
		return
	elif kind in ["stormwing", "kingfisher"] and _stoop(delta):
		return
	elif kind == "ramhead":
		if _ram(delta):
			return
		if ram_run > 0.0:
			sp *= 3.4
			ram_run -= sp * delta
			if ram_run <= 0.0:
				_ram_off(6.0)
	elif kind == "kelpwife":
		_mend(delta)
	elif kind == "firstkeeper" and _keeper_acts(delta):
		return
	if over_lane:
		if ways and ways.hover():
			pup.alt = move_toward(pup.alt, (1.9 if low else high) + 0.4 + sin(t * 1.1) * 0.22, delta * 2.6)
			_face()
			return
		_soar(sp, delta)
		_face()
		return
	if fly:
		fly_t += sp * delta / fly_len
		_glide()
		lift = minf(1.0, lift + delta * 0.8)
		# (towards it and not at once: what has hung in the air to whistle is higher than this near the door)
		pup.alt = move_toward(pup.alt, (FLY_ALT if not low else 0.9) * minf(1.0, (1.0 - fly_t) * 4.0) * lift + 0.6 + sin(t * 2.4) * 0.25, delta * 9.0)
		if fly_t >= 1.0:
			if snuff_target != null:
				var l = snuff_target
				snuff_target = null
				dir.snuff_lantern(l)
				paint(Color.WHITE)
				var from := position
				start_flying(from, MapData.DOOR + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.4, 0.4)))
				lift = 0.0
				pup.alt = 0.6
				stun = 0.7
				return
			_reach()
			return
	else:
		if fight > 0.0:
			fight -= delta
			sp = 0.0
			if pup.peck <= 0.0 and not pup.can("bite"):
				pup.peck = 0.7
			if ram_run > 0.0:
				_ram_off(5.0)
		dist += sp * delta
		if dist >= door_d():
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
		elif kind == "drillmole":
			pup.alt = move_toward(alt_was, -1.25 if ways.under > 0.0 else bob, delta * 4.0)
			alt_was = pup.alt
			if ways.under > 0.0:
				dist += sp * delta * 0.45
		elif kind == "pipecroc":
			pup.hold_pose = "swim" if in_water > 0.12 else ""
		elif kind == "spikemine":
			pup.hold_pose = "swim"
			pup.alt = 0.05 + absf(sin(t * 2.2)) * 0.16
		elif kind in ["stalker", "graveeel", "suit", "raiddiver", "sealserpent"]:
			var under := in_water > 0.12 and shown <= 0.0
			if sunk and not under:
				dir.fx.splash(position)
			sunk = under
			var eel := kind == "graveeel"
			if eel:
				# a sail showing above the water, then out of it and gliding along just over the ground
				pup.hold_pose = "swim" if in_water > 0.12 else "fly"
				bob = 0.0 if in_water > 0.12 else 0.75 + sin(t * 3.0) * 0.12
			elif kind in ["raiddiver", "sealserpent"]:
				pup.hold_pose = "swim" if in_water > 0.12 else ""
			pup.alt = move_toward(alt_was, (-1.0 if eel or kind in ["sealserpent", "raiddiver"] else (-0.62 if kind == "stalker" else -1.35)) if sunk else bob, delta * (2.6 if sunk else 6.0))
			alt_was = pup.alt
		if pup.shadow:
			pup.shadow.visible = in_water < 0.1
		aura.visible = in_water < 0.1 and not human and not sunk
		if fight > 0.0 and pup.can("bite"):
			pup.hold_pose = "bite"
		elif pup.hold_pose == "bite":
			pup.hold_pose = ""
		if in_water > 0.15 and randf() < delta * 2.0:
			dir.fx.ring(Vector3(position.x, world.tide, position.z), 0.7, Color(0.75, 0.95, 1.0, 0.7), 0.6)
	_face()

func _face() -> void:
	var v := position - last_pos
	if Vector2(v.x, v.z).length() < 0.0005:
		return
	pup.set_sprite("urchin_roll" if rolling > 0.0 else kind)
	pup.set_flip(v.x > 0.0)

var alt_was := 0.0

# ---------- chapter 3: Stormwings, mantas, mist, squids and the Hollow Light ----------
# a Stormwing picks a defence near its way, folds its wings and drops on it. True while it is at it
func _stoop(delta: float) -> bool:
	if diving > 0.0:
		diving -= delta
		var down := diving > DIVE
		var k := clampf((DIVE * 2.0 - diving) / DIVE, 0.0, 1.0) if down else clampf(diving / DIVE, 0.0, 1.0)
		k = k * k * (3.0 - 2.0 * k)
		pup.hold_pose = "dive" if down else ""
		if is_instance_valid(prey):
			var over: Vector3 = prey.position + (dive_from - prey.position).normalized() * 0.5
			position = dive_from.lerp(over, k) if down else over.lerp(dive_from, 1.0 - k)
			position.y = MapData.PLATEAU
			var land: float = prey.position.y + 1.3 - MapData.PLATEAU
			pup.alt = lerpf(dive_alt if down else FLY_ALT + 0.6, land, k)
		if diving <= DIVE and not struck:
			struck = true
			if is_instance_valid(prey) and prey.disabled <= 0.0:
				prey.stun(4.0 if kind == "stormwing" else 2.6)
				dir.stats.stooped = int(dir.stats.get("stooped", 0)) + 1
			dir.fx.puff(global_position + Vector3(0, pup.alt, 0), Color(0.45, 0.35, 0.6, 0.8), 12, 0.9)
			Audio.at(position).sfx("throw", 0.8)
		if diving <= 0.0:
			var up := pup.alt
			prey = null
			pup.hold_pose = ""
			start_flying(position, fly_to)
			pup.alt = up
			lift = maxf(lift, minf(1.0, (up - 0.6) / FLY_ALT))
			dive_cd = 5.5 if kind == "stormwing" else 2.6
		_face()
		return true
	dive_cd -= delta
	if dives >= 3 and kind == "kingfisher" and not low:
		# the key has run down: everything can reach it now
		low = true
		speed *= 0.6
		dir.fx.text(hit_point() + Vector3(0, 0.6, 0), "running down", Color(1.0, 0.9, 0.6), 20)
	if dive_cd > 0.0 or dives >= 3 or held > 0.0:
		return false
	dive_cd = 0.3
	var best := 6.5
	for tw in dir.towers.values():
		if tw.disabled <= 0.0 and tw.burning <= 0.0 and Tower.flat_dist(tw.position, position) < best:
			best = Tower.flat_dist(tw.position, position)
			prey = tw
	if prey == null:
		return false
	dives += 1
	diving = DIVE * 2.0
	struck = false
	dive_from = position
	dive_alt = pup.alt
	Audio.at(position).sfx("screech", 0.7)
	return true

# brought down half way through a dive: it goes on from where it is now
func _dive_off() -> void:
	if diving <= 0.0:
		return
	diving = 0.0
	prey = null
	pup.hold_pose = ""
	dive_cd = 4.0
	var alt := pup.alt
	start_flying(position, fly_to)
	pup.alt = alt

# a big flyer that follows a road from above, with its shadow running along under it
func _soar(sp: float, delta: float) -> void:
	dist += sp * delta
	if dist >= door_d():
		_reach()
		return
	_place()
	var near_end := clampf((lane_len() - dist) / 7.0, 0.0, 1.0)
	lift = minf(1.0, lift + delta * 0.5)
	var up := (1.7 if low else high * (0.4 + 0.6 * near_end)) * lift + 0.4
	pup.alt = move_toward(pup.alt, up + sin(t * 1.1) * 0.22, delta * 2.4)
	pup.hold_pose = "low" if low else "fly"
	shade_t -= delta
	if shade_t <= 0.0 and held <= 0.0:
		# one lantern in two or three along its way
		shade_t = 3.0 if dir.shade(global_position, 2.6 if kind == "ragwing" else 4.6) else 0.3
	if kind == "hollow":
		_hollow(delta)

func burn_mist(amount: float) -> void:
	if mist <= 0.0:
		return
	mist -= amount
	if mist_node:
		dir.fx.mist_left(mist_node, clampf(mist / MIST, 0.0, 1.0))
	if mist <= 0.0:
		dir.stats.mists = int(dir.stats.get("mists", 0)) + 1
		dir.fx.text(hit_point() + Vector3(0, 0.9, 0), "the mist burns off", Color(1.0, 0.9, 0.7), 20)
		if mist_node:
			mist_node.queue_free()
			mist_node = null

# an Anchor Squid: under the water to a defence near the edge, up beside it, and it holds on
func _squid(sp: float, delta: float) -> void:
	if spot == Vector3.INF:
		var pick := dir.squid_picks(position)
		if pick.is_empty() or holds >= 2:
			# nothing to hold on to: up the dock steps, then
			lane = "sea"
			dist = lane_len() * 0.55
			_reach()
			return
		prey = pick.tower
		spot = pick.at
	if hold_t <= 0.0:
		var to := spot - position
		to.y = 0.0
		sunk = true
		pup.alt = move_toward(pup.alt, -3.4, delta * 3.0)
		visible = pup.alt > -3.3
		if to.length() > sp * delta:
			position += to.normalized() * sp * delta
			position.y = world.tide
			if randf() < delta * 3.0:
				dir.fx.ring(Vector3(position.x, world.tide + 0.02, position.z), 1.3, Color(0.55, 0.45, 0.8, 0.6), 0.8)
			return
		position = Vector3(spot.x, world.tide, spot.z)
		if not is_instance_valid(prey) or prey.is_queued_for_deletion() or prey.grabbed != null:
			spot = Vector3.INF
			return
		hold_t = HOLD
		holds += 1
		prey.grabbed = self
		visible = true
		sunk = false
		dir.fx.splash(position)
		dir.squid_holds(self, prey)
		return
	hold_t -= delta
	pup.alt = move_toward(pup.alt, -0.35 + sin(t * 1.4) * 0.05, delta * 5.0)
	pup.hold_pose = "hold"
	position.y = world.tide
	if is_instance_valid(prey):
		var d: Vector3 = prey.position - position
		pup.yaw_target = atan2(d.x, d.z)
		pup.still_t = 0.0
	if hold_t <= 0.0 or not is_instance_valid(prey) or prey.is_queued_for_deletion():
		let_go()
		dir.fx.splash(position)
		hold_t = 0.0
		spot = Vector3.INF

func let_go() -> void:
	if is_instance_valid(prey) and prey is Tower and prey.grabbed == self:
		prey.grabbed = null
	prey = null

# the boss of chapter 3: it puts lights out, calls Stormwings, and comes down low when it is half beaten
func _hollow(delta: float) -> void:
	dark_t -= delta
	call_t -= delta
	if dark_t <= 0.0:
		dark_t = 9.5 if not low else 7.0
		dir.hollow_dark(self)
	if call_t <= 0.0:
		call_t = 16.0
		dir.hollow_calls(self)
	if not low and hp < maxhp * 0.5:
		low = true
		speed *= 0.8
		dir.hollow_comes_down.emit(self)

# ---------- chapter 4: rams, menders and the First Keeper ----------
# the charge is over, or broken off before it began
func _ram_off(rest: float) -> void:
	if ram_run <= 0.0 and ram_wind <= 0.0 and pup.hold_pose != "charge":
		return
	ram_run = 0.0
	ram_wind = 0.0
	ram_cd = rest
	prey = null
	pup.hold_pose = ""

# a Ramhead picks a defence close to its way, rears up, and runs at it. True while it rears
func _ram(delta: float) -> bool:
	if ram_run > 0.0:
		var hit = null
		if is_instance_valid(prey) and Tower.flat_dist(prey.position, position) < 2.7:
			hit = prey
		if hit != null:
			rammed[int(hit.pad.index)] = true
			hit.knock(5.0)
			dir.stats.rammed = int(dir.stats.get("rammed", 0)) + 1
			dir.fx.puff(hit.position + Vector3(0, 0.9, 0), Color(0.72, 0.66, 0.56, 0.9), 18, 1.2)
			dir.fx.ring(hit.position, 2.6, Color(1.0, 0.9, 0.7, 0.9), 0.4)
			dir.cam.shake = maxf(dir.cam.shake, 0.5)
			Audio.at(position).sfx("slam", 0.8)
			_ram_off(6.0)
			stun = 0.7
		return false
	if ram_wind > 0.0:
		ram_wind -= delta
		if ram_wind <= 0.0:
			ram_run = 9.0
			pup.hold_pose = "charge"
			dir.fx.puff(position, Color(0.75, 0.70, 0.60, 0.7), 10, 0.8)
		return true
	ram_cd -= delta
	if ram_cd > 0.0:
		return false
	ram_cd = 0.3
	var best := 7.5
	prey = null
	for tw in dir.towers.values():
		if tw.disabled > 0.0 or rammed.has(int(tw.pad.index)):
			continue
		var d := Tower.flat_dist(tw.position, position)
		# only one it is walking towards, that its way goes close by
		var on := _spot(minf(dist + d * 0.92, lane_len()))
		if d < best and d > 2.2 and Tower.flat_dist(tw.position, on) < 2.7:
			best = d
			prey = tw
	if prey == null:
		return false
	ram_wind = 1.25
	pup.act("rear", ram_wind)
	dir.fx.text(hit_point() + Vector3(0, 1.0, 0), "!", Color(1.0, 0.5, 0.3), 34)
	Audio.at(position).sfx("roar", 0.45)
	return true

# a Kelpwife knits whatever is beside her whole again
const MEND_R := 4.2
func _mend(delta: float) -> void:
	mend_t -= delta
	if mend_t > 0.0:
		return
	mend_t = 1.1
	var n := 0
	for e in dir.around(global_position, MEND_R):
		if e == self or e.hp >= e.maxhp or e.human or e.fallen > 0.0 or e.kind in BOSSES or e.kind == "kelpwife" or e.sunk:
			continue
		var by: float = e.maxhp * (0.055 if e.title == "" else 0.02)
		e.hp = minf(e.maxhp, e.hp + by)
		e.bar.ratio = clampf(e.hp / e.maxhp, 0.0, 1.0)
		e.bar.visible = true
		e.bar_t = 1.6
		e.bar.queue_redraw()
		dir.stats.mended = float(dir.stats.get("mended", 0.0)) + by
		n += 1
		if n <= 4:
			dir.fx.ray(hit_point() + Vector3(0, 0.9, 0), e.hit_point(), Color(0.62, 0.38, 0.95, 0.42), 0.5)
	pup.hold_pose = "mend" if n > 0 else ""

# the door does not give way at a touch. It stands there and beats on it, and everything that reaches it has that long to stop it
func _beats(delta: float) -> void:
	if over_lane:
		pup.alt = move_toward(pup.alt, 1.9 + sin(t * 1.1) * 0.22, delta * 3.0)
	if dir.phase != "night":
		return
	# (the Puppeteer has both hands full while his crabs dance)
	if ways and ways.busy_hands():
		beat = maxf(beat, 1.6)
		return
	var before := beat
	beat -= delta
	if before > 1.0 and beat <= 1.0:
		var how := ""
		for a in ["slam", "throw", "gust", "pull", "call"]:
			if how == "" and pup.can(a):
				how = a
		if how != "":
			pup.act(how, 1.5)
		else:
			pup.peck = 1.4
			pup.heave = 0.55
	elif before > DOOR_BEAT - 0.5 and beat <= DOOR_BEAT - 0.5:
		pup.hold_pose = "low" if low and pup.can("low") else ""
	if beat <= 0.0:
		beat = DOOR_BEAT
		dir.beats_on_door(self)

# the First Keeper stands to bring his fist down, and to hold his dark lamp up. True while he does
func _keeper_acts(delta: float) -> bool:
	slam_t -= delta
	lamp_t -= delta
	if still_for > 0.0:
		still_for -= delta
		if slam_at > 0.0:
			slam_at -= delta
			if slam_at <= 0.0:
				dir.giant_slam(self)
		if still_for <= 0.0:
			pup.hold_pose = ""
		return true
	if slam_t <= 0.0 and in_water < 0.6:
		slam_t = 9.0
		still_for = 1.85
		slam_at = 1.02
		pup.act("slam", still_for)
		return true
	if lamp_t <= 0.0:
		lamp_t = 17.0
		still_for = 2.6
		pup.act("look", still_for)
		dir.dark_lamp(self)
		return true
	return false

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
			if kind == "spikemine":
				pup.hold_pose = "fuse"
			else:
				pup.play_once("hide")
			Audio.at(position).sfx("fuse")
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
		pup.play_once("fire")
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
