class_name Speed
extends CanvasLayer
# How fast the game runs, in a corner of the screen, for anybody who wants to know or has been asked (Settings, Speed counter). It is only
# shown: nothing is kept and nothing is sent anywhere.

const EVERY := 0.5
const LOOK_BACK := 5.0           # the slowest moment is of the last so many seconds
var said := Label.new()
var due := 0.0
var times: Array = []            # [when, how long that frame took]
var now := 0.0

func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	said.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	said.grow_vertical = Control.GROW_DIRECTION_BEGIN
	said.offset_left = 10
	said.offset_bottom = -6
	said.mouse_filter = Control.MOUSE_FILTER_IGNORE
	said.add_theme_font_override("font", UI.font("AlegreyaSans-Bold"))
	said.add_theme_font_size_override("font_size", 17)
	said.add_theme_color_override("font_color", Color(0.80, 1.0, 0.86))
	said.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	said.add_theme_constant_override("outline_size", 6)
	add_child(said)

func _process(_delta: float) -> void:
	# by the clock on the wall: the game's own time runs faster when the player says so
	var t := Time.get_ticks_usec() / 1e6
	if now > 0.0:
		times.append([t, t - now])
	now = t
	while not times.is_empty() and times[0][0] < t - LOOK_BACK:
		times.pop_front()
	due -= times[-1][1] if not times.is_empty() else 0.0
	if due > 0.0 or times.is_empty():
		return
	due = EVERY
	var last: Array = times.filter(func(q): return q[0] > t - 1.0)
	var secs: float = last.reduce(func(a, q): return a + q[1], 0.0)
	var worst: float = times.reduce(func(a, q): return maxf(a, q[1]), 0.0)
	var win := get_window().size
	said.text = "%d frames a second    slowest moment %d    %s    %d x %d" % [roundi(last.size() / maxf(secs, 0.001)), roundi(1.0 / maxf(worst, 0.001)), Gfx.NAMES[str(Gfx.level)], win.x, win.y]
