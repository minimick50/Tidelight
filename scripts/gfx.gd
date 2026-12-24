class_name Gfx
extends Node
# Picture quality. "auto" starts at a sensible level for the window and steps down by itself when the
# game cannot keep up, so it stays smooth on slower computers. Kept in G.settings.graphics.

# scale = how sharp the 3D picture is drawn, tall = most lines it is ever drawn at
const LEVELS := [
	{"scale": 0.60, "tall": 620.0, "msaa": Viewport.MSAA_DISABLED, "fxaa": true, "ssao": false, "shadow": 2048, "soft": 0, "lod": 1.2},
	{"scale": 0.75, "tall": 800.0, "msaa": Viewport.MSAA_DISABLED, "fxaa": true, "ssao": false, "shadow": 2048, "soft": 1, "lod": 0.8},
	{"scale": 1.00, "tall": 1000.0, "msaa": Viewport.MSAA_DISABLED, "fxaa": true, "ssao": true, "shadow": 4096, "soft": 1, "lod": 0.5},
	{"scale": 1.00, "tall": 1440.0, "msaa": Viewport.MSAA_4X, "fxaa": false, "ssao": true, "shadow": 4096, "soft": 2, "lod": 0.35},
]
const NAMES := {"auto": "Automatic", "0": "Fastest", "1": "Fast", "2": "Balanced", "3": "Best looking"}

static var level := 2
static var env: Environment
var frames := 0
var secs := 0.0
var settle := 4.0
var slow_runs := 0
var easy_runs := 0
var climbed := false             # it has tried a better picture already since the game was started

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	choose()
	get_window().size_changed.connect(apply)

func choose() -> void:
	var g := str(G.settings.get("graphics", "auto"))
	level = clampi(int(G.settings.get("graphics_auto", 2)), 0, 3) if g == "auto" else clampi(int(g), 0, 3)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gfx="):
			level = clampi(int(a.trim_prefix("--gfx=")), 0, 3)
	settle = 4.0
	apply()

static var suns: Array = []

static func watch(e: Environment, lights: Array) -> void:
	env = e
	suns = lights
	e.ssao_enabled = LEVELS[level].ssao

# shadows only reach as far as the camera can see, so they are sharper close up
static func fit_shadows(cam_dist: float) -> void:
	var reach := 130.0
	for r in [36.0, 50.0, 70.0, 100.0]:
		if cam_dist * 1.55 + 5.0 <= r:
			reach = r
			break
	for l in suns:
		if is_instance_valid(l) and l.directional_shadow_max_distance != reach:
			l.directional_shadow_max_distance = reach

# the numbers the Blender scripts leave in data/: a length, then the bytes packed
static func unpack(path: String) -> StreamPeerBuffer:
	if not FileAccess.file_exists(path):
		return null
	var b := FileAccess.get_file_as_bytes(path)
	var f := StreamPeerBuffer.new()
	f.data_array = b.slice(4).decompress(b.decode_u32(0), FileAccess.COMPRESSION_DEFLATE)
	return f

func apply() -> void:
	var q: Dictionary = LEVELS[level]
	var vp := get_viewport()
	var h := maxf(1.0, float(get_window().size.y))
	vp.scaling_3d_scale = clampf(minf(q.scale, q.tall / h), 0.35, 1.0)
	vp.msaa_3d = q.msaa
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if q.fxaa else Viewport.SCREEN_SPACE_AA_DISABLED
	vp.mesh_lod_threshold = q.lod
	RenderingServer.directional_shadow_atlas_set_size(q.shadow, false)
	RenderingServer.directional_soft_shadow_filter_set_quality(q.soft)
	if env:
		env.ssao_enabled = q.ssao

func _process(delta: float) -> void:
	if str(G.settings.get("graphics", "auto")) != "auto" or DisplayServer.get_name() == "headless" or not get_window().has_focus():
		return
	var real := delta / maxf(Engine.time_scale, 0.01)
	if settle > 0.0:
		# loading and opening scenes always stutter a little: do not judge those
		settle -= minf(real, 0.25)
		frames = 0
		secs = 0.0
		return
	if real > 0.4:
		return
	frames += 1
	secs += real
	if secs < 2.5:
		return
	var fps := frames / secs
	frames = 0
	secs = 0.0
	slow_runs = slow_runs + 1 if fps < 48.0 else 0
	# with a great deal of time to spare for a good while, one step up again: something else may have been keeping the computer busy that day
	var gpu := RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
	easy_runs = easy_runs + 1 if gpu > 0.05 and gpu < 5.5 and fps > 55.0 else 0
	if easy_runs >= 10 and level < 2 and not climbed:
		climbed = true
		easy_runs = 0
		_go(level + 1)
	if slow_runs >= 2 and level > 0:
		_go(level - 1)

func _go(l: int) -> void:
	slow_runs = 0
	settle = 1.5
	level = l
	G.settings["graphics_auto"] = level
	G.save_settings()
	apply()
