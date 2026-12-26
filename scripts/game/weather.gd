class_name Weather
extends Node3D
# What the day is like before the night comes. It is made up out of the number of the day and of what the night will bring, so nothing has to be saved:
# a storm is on its way all day long, and fog lies on the water in the morning. Between those there are grey days and wet ones. At home the game has one of
# these, and so has every trip under an open sky. The nights have weather of their own (NightSky); what is left of the day is the wet.
#   grey: how much of the sky is shut (World.grey)     wet: how wet the stones are (g_wet)     rain: how hard it is raining (g_rain)     mist: what lies on the water
const KINDS := {
	"fair": {"grey": 0.0, "wet": 0.0, "rain": 0.0, "mist": 0.0},
	"grey": {"grey": 0.75, "wet": 0.0, "rain": 0.0, "mist": 0.05},
	"rain": {"grey": 1.0, "wet": 1.0, "rain": 1.0, "mist": 0.10},
	"mist": {"grey": 0.40, "wet": 0.25, "rain": 0.0, "mist": 0.45},
	"": {"grey": 0.0, "wet": 0.0, "rain": 0.0, "mist": 0.0},      # night: what is up there then is not the day's business
}
# what the board with the tide on it says about it
const SAYS := {
	"grey": "Grey all day, and no wind in it.",
	"rain": "Rain until dusk. The fish like it: one more cast.",
	"mist": "Mist this morning. It leaves something on the shore.",
}
# and a line for the morning page
const MORNING := {
	"grey": ["A grey morning, and the lamps left burning in it.", "The sky has come down to have a look at us.", "Neither one thing nor the other out there. Good weather for walking."],
	"rain": ["It is raining. The seal is delighted.", "Rain on the roof since four. The gutters are singing.", "It is coming down in ropes, and the fish are up to look at it.", "Wet. The girl's boots are by the stove, and so is the seal."],
	"mist": ["You can hear the sea this morning, but you cannot see it.", "Mist. The end of the dock has gone again.", "There is a ship's horn in it somewhere, very far off and very polite."],
	"storm": ["The glass is falling, and it is raining already. There will be thunder in it by tonight.", "Rain, and the gulls have all gone inland. There is a storm behind this.", "It is raining sideways. The Keeper has tied down everything that has a corner."],
}
const CAST := 1                  # one more cast on a wet day
static var force := ""           # (for pictures and tests)

var rain: CPUParticles3D
var kind := "fair"
var wet := 0.0
var falls := 0.0

static func of(d: int) -> String:
	if force != "":
		return force
	if d < 3 or Game.home_snow(d) > 0.0:
		return "fair"
	if Nights.has(d, "storm"):
		return "rain"
	if Nights.has(d, "fog"):
		return "mist"
	var dice := RandomNumberGenerator.new()
	dice.seed = d * 7919 + 13
	var k := dice.randi_range(0, 99)
	return "rain" if k < 7 and not Nights.has(d - 1, "storm") else "grey" if k < 20 else "mist" if k < 25 else "fair"

# what the shaders have been told, and by whom does not matter
static var told := {"g_wet": 0.0, "g_rain": 0.0, "g_snow": 0.0}
static func tell(what: String, v: float) -> void:
	told[what] = v
	RenderingServer.global_shader_parameter_set(what, v)

static func today() -> String:
	return of(int(G.state.day))

static func says(d: int) -> String:
	var l: Array = MORNING.get("storm" if of(d) == "rain" and Nights.has(d, "storm") else of(d), [""])
	return l[d % l.size()]

static func much(what: String, k := today()) -> float:
	return float(KINDS[k][what])

# the drops themselves, as they fall at night as well
static func drops(n: int) -> CPUParticles3D:
	var r := CPUParticles3D.new()
	r.amount = n
	r.lifetime = 1.0
	r.preprocess = 1.0
	r.local_coords = false
	r.emitting = false
	r.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	r.emission_box_extents = Vector3(26, 0.5, 20)
	r.direction = Vector3(0.18, -1, 0.05)
	r.spread = 3.0
	r.initial_velocity_min = 20.0
	r.initial_velocity_max = 25.0
	r.gravity = Vector3(0, -12, 0)
	var q := QuadMesh.new()
	q.size = Vector2(0.018, 0.7)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.72, 0.84, 0.95, 0.26)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	m.billboard_keep_scale = true
	q.material = m
	r.mesh = q
	r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return r

func _ready() -> void:
	rain = drops(1500)
	add_child(rain)

# under water, on snow, back on the title page: no weather at all
static func none() -> void:
	World.grey = 0.0
	tell("g_rain", 0.0)
	tell("g_wet", 0.0)
	Audio.ambient("rain", false)

# the day begins, or she steps out of the boat: it is like this already
func begin(k: String) -> void:
	kind = k
	wet = much("wet", k)
	falls = much("rain", k)
	World.grey = much("grey", k)
	_tell()
	rain.emitting = falls > 0.0
	Audio.ambient("rain", falls > 0.0, 0.42)

# dusk: the clouds go, and the stones stay wet for a while. If the night has a storm, the rain does not stop
func over(storm: bool) -> void:
	kind = ""
	falls = 1.0 if storm else 0.0
	rain.emitting = false
	if not storm:
		Audio.ambient("rain", false)

# indoors nothing falls, and it can only just be heard
func inside(yes: bool) -> void:
	rain.visible = not yes
	if falls > 0.0:
		Audio.ambient("rain", true, 0.14 if yes else 0.42)
	tell("g_wet", 0.0 if yes else wet)
	World.grey = 0.0 if yes else much("grey", kind)

# what lies on the water at an hour of a trip: a misty morning has cleared up by the middle of the day
func mist(tday: float) -> float:
	return much("mist", kind) * (clampf(1.0 - tday * 1.7, 0.0, 1.0) if kind == "mist" else 1.0)

func follow(at: Vector3) -> void:
	rain.global_position = at + Vector3(-3.0, 15.0, 0.0)

func _process(delta: float) -> void:
	World.grey = move_toward(World.grey, much("grey", kind) if rain.visible else 0.0, delta * 0.4)
	var goal := 1.0 if falls > 0.0 else much("wet", kind)
	if absf(wet - goal) > 0.001:
		wet = move_toward(wet, goal, delta * (0.25 if goal > wet else 0.012))
		_tell()

func _tell() -> void:
	tell("g_wet", wet)
	tell("g_rain", falls)
