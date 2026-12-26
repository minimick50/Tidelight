class_name Pad
extends Node
# A controller, and with it the Steam Deck. It has a pointer of its own that the game draws, because the Deck hides the system's after three
# seconds and does not let a game move it. The left stick moves it and the cross takes it from one thing that can be clicked to the next, at the
# lighthouse and on every page; ashore the left stick walks. What it does it does as a mouse and keys would (Keys), so there is only one way
# that anything happens, and a new button on a page needs nothing done for it.

const DEAD := 0.20              # a stick at rest is never quite still
const OURS := 77                 # the keys and clicks it makes itself carry this
const SPEED := 1000.0           # how far the pointer goes in a second, with the stick right over
const NEAR := 34.0               # let go this close to something, and it goes the rest of the way by itself
# what the buttons are called: on a Deck, and on the controllers there are most of
const NAMES := {
	"deck": {"a": "A", "b": "B", "x": "X", "y": "Y", "lb": "L1", "rb": "R1", "lt": "L2", "rt": "R2", "l3": "L3", "r3": "R3", "menu": "Menu", "view": "View"},
	"xbox": {"a": "A", "b": "B", "x": "X", "y": "Y", "lb": "LB", "rb": "RB", "lt": "LT", "rt": "RT", "l3": "L3", "r3": "R3", "menu": "Menu", "view": "View"},
	"sony": {"a": "Cross", "b": "Circle", "x": "Square", "y": "Triangle", "lb": "L1", "rb": "R1", "lt": "L2", "rt": "R2", "l3": "L3", "r3": "R3", "menu": "Options", "view": "Share"},
	"nintendo": {"a": "B", "b": "A", "x": "Y", "y": "X", "lb": "L", "rb": "R", "lt": "ZL", "rt": "ZR", "l3": "L3", "r3": "R3", "menu": "+", "view": "-"},
}
# which button does what a key does (Keys.ACTIONS)
const DOES := {"use": "a", "lantern": "x", "map": "y", "advice": "x", "journal": "view", "speed": "y", "flare": "x", "beam": "lb", "wave": "rb", "ally": "l3"}
# what is on the Keys page
const SAYS := [["Left stick", "The pointer. Ashore, walk"], ["Right stick", "The view. On a page, up and down"], ["D-pad", "To the next button, place or person"], ["{a}", "Choose. Ashore, use"],
	["{b}", "Back, close, never mind"], ["{x}", "By day, ask the Keeper. At night, a flare. Ashore, the lantern"], ["{y}", "By day, light the lamps. At night, faster. Ashore, the map"],
	["{lb}   {rb}", "By day, the last and the next place to build. At night, the beam and the next wave. In a book, turn the page"], ["{lt}   {rt}", "Further away, closer. Ashore, the lantern"],
	["{l3}   {r3}", "Call the serpent. The view from home"], ["{menu}   {view}", "The menu. The Journal"]]

static var walk := Vector2.ZERO  # the way the girl is to go, or the view
static var lantern := false      # held up
static var last := false         # it was a controller that was used last, and not the mouse or a key: the writing names its buttons
static var on := false           # the pointer is where it put it, and not where the mouse is
static var spot := Vector2(800, 450)      # there
static var device := 0
static var kind := "xbox"
static var _deck := -1

var main
var axis := {}
var greeted := false
var heard := false               # a controller has been used since the game began
var held := {}                   # button -> what it is doing until it is let go
var pinned: Control              # the pointer stays on this, wherever it goes: put there by the cross
var hold := -1                   # and on this place to build, while the view moves
var arrow := false               # the arrow shows: the stick moved it last, not the cross
var pointing := 0.0              # ashore: how long the pointer still counts, and not the girl
var mark: Mark
var moved := 0.0                 # how far the mouse has gone since a controller was used
var touched := false             # a finger was last

func setup(m) -> void:
	main = m
	process_mode = Node.PROCESS_MODE_ALWAYS
	var l := CanvasLayer.new()
	l.layer = 60
	add_child(l)
	mark = Mark.new()
	mark.pad = self
	mark.set_anchors_preset(Control.PRESET_FULL_RECT)
	mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(mark)
	kind = kind_of("")
	last = deck()
	if deck():
		# nobody has touched anything yet: the pointer waits on the first button all the same
		on = true
		spot = _room() * 0.5
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
	Input.joy_connection_changed.connect(_plugged)

# is this a Steam Deck? Steam says so itself, and so does the machine. ("--deck" for trying it out, or for another one like it)
static func deck() -> bool:
	if _deck < 0:
		var it := OS.get_environment("SteamDeck") == "1" or "--deck" in OS.get_cmdline_user_args()
		if not it and OS.get_name() == "Linux":
			it = FileAccess.get_file_as_string("/sys/devices/virtual/dmi/id/product_name").strip_edges() in ["Jupiter", "Galileo"] if FileAccess.file_exists("/sys/devices/virtual/dmi/id/product_name") else false
		_deck = int(it)
	return _deck == 1

static func kind_of(name: String) -> String:
	var n := name.to_lower()
	for q in [["sony", ["ps3", "ps4", "ps5", "playstation", "dualshock", "dualsense", "sony"]], ["nintendo", ["nintendo", "switch", "joy-con"]]]:
		if q[1].any(func(w): return n.contains(w)):
			return q[0]
	return "deck" if deck() else "xbox"

# what a button is called on the one in somebody's hands: button("a"), or a text with "{a}" in it
static func button(b: String) -> String:
	return NAMES[kind][b]

static func tell(t: String) -> String:
	for b in NAMES[kind]:
		t = t.replace("{%s}" % b, button(b))
	return t

# where the pointer is, whoever moved it
static func pointer(n: Node) -> Vector2:
	return spot if on else n.get_viewport().get_mouse_position()

static func rumble(weak: float, strong: float, secs: float) -> void:
	if last and bool(G.settings.get("rumble", true)):
		Input.start_joy_vibration(device, clampf(weak, 0.0, 1.0), clampf(strong, 0.0, 1.0), secs)

func _plugged(_d: int, there: bool) -> void:
	if not there:
		_let_go()
		_wait_for_them()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and main:
		_let_go()
		if deck():
			_wait_for_them()

# the controller has gone, or the Deck is showing something else: nothing goes on without them
func _wait_for_them() -> void:
	var g := _game()
	if last and g and not _page() and (g.hud.exploring or g.dir.phase == "night"):
		g.open_menu()

func _let_go() -> void:
	axis.clear()
	cross = Vector2.ZERO
	walk = Vector2.ZERO
	lantern = false
	for b in held.keys():
		_up(b)

func _game() -> Game:
	return main.game if main.game and is_instance_valid(main.game) and main.game.hud else null

# the page on top, or the title. Null: the island is what is wanted
func _top() -> Node:
	var g := _game()
	for l in [main.ui_layer, g.hud.dialog_layer if g else null]:
		if l:
			for i in range(l.get_child_count() - 1, -1, -1):
				if not l.get_child(i).is_queued_for_deletion():
					return l.get_child(i)
	return null

func _page() -> bool:
	return _game() == null or _top() != null

func _ashore() -> bool:
	return not _page() and _game().hud.exploring

# a flare, the serpent or the lamp itself is being pointed
func _aiming() -> bool:
	var g := _game()
	return g != null and not _page() and g.dir.phase == "night" and (g.flare_aim or g.ally_aim or g.dir.holding)

func _stick(x: JoyAxis, y: JoyAxis) -> Vector2:
	var v := Vector2(float(axis.get(x, 0.0)), float(axis.get(y, 0.0)))
	return Vector2.ZERO if v.length() < DEAD else v.normalized() * pow(minf((v.length() - DEAD) / (1.0 - DEAD), 1.0), 1.5)

func _input(e: InputEvent) -> void:
	if e is InputEventJoypadButton or e is InputEventJoypadMotion:
		if e is InputEventJoypadButton or absf(e.axis_value) > 0.6:
			_used(e.device)
		if e is InputEventJoypadMotion:
			axis[e.axis] = e.axis_value
		elif e.pressed:
			_down(e.button_index)
		else:
			_up(e.button_index)
		get_viewport().set_input_as_handled()
	elif e.device == OURS:
		return
	elif e is InputEventScreenTouch:
		touched = true
		_give_back()
	elif e is InputEventMouseMotion:
		moved += e.relative.length()
		if moved > 8.0:
			touched = touched and e.device == InputEvent.DEVICE_ID_EMULATION
			_give_back()
	elif e is InputEventMouseButton:
		_give_back()
		_names(deck())
	elif e is InputEventKey and e.pressed:
		_names(deck() and heard)
		# (Steam can make a keyboard of a Deck. The game goes along with that, but it is not how it is meant)
		if deck() and not heard and _game() and not greeted:
			greeted = true
			_game().hud.toast("Steam is playing keyboard here. For the Deck's own buttons: the controller settings of the game in Steam, and the layout Gamepad with Mouse Trackpad.")

# somebody has a controller in their hands
func _used(d: int) -> void:
	device = d
	heard = true
	touched = false
	moved = 0.0
	if kind != kind_of(Input.get_joy_name(d)):
		kind = kind_of(Input.get_joy_name(d))
		last = false
	_names(true)
	if not on:
		spot = get_viewport().get_mouse_position().clamp(Vector2.ZERO, _room())
		if spot.x < 2.0 and spot.y < 2.0:
			spot = _room() * 0.5      # (nobody has moved a mouse yet)
		on = true
		arrow = false
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
		if _page() and todo == "":
			_soon("page", 0.0)
	var g := _game()
	if not greeted and g:
		greeted = true
		g.hud.toast("There you are, with a controller. What its buttons do is in Settings, under Keys and controller.")

# the mouse has the pointer again
func _give_back() -> void:
	if on:
		on = false
		pinned = null
		hold = -1
		if not deck():
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _names(of_a_pad: bool) -> void:
	if last != of_a_pad:
		last = of_a_pad
		main._name_keys()

# ---------- the buttons ----------
func _down(b: JoyButton) -> void:
	var g := _game()
	var page := _page()
	var ashore := _ashore()
	var night: bool = g != null and g.dir.phase == "night"
	match b:
		JOY_BUTTON_A:
			if g and g.hud.dialog_layer.find_children("*", "", true, false).any(func(c): return c is Minigame and c.running):
				_press(b, KEY_SPACE)
			elif ashore and pointing <= 0.0:
				_press(b, Keys.key("use"))
			else:
				_choose(b)
		JOY_BUTTON_X:
			if ashore:
				lantern = true
				held[b] = "lantern"
			elif not page:
				_press(b, Keys.key("flare" if night else "advice"))
		JOY_BUTTON_Y:
			if ashore:
				_press(b, Keys.key("map"))
			elif not page and night:
				_press(b, Keys.key("speed"))
			elif not page:
				g.main_action()
		JOY_BUTTON_B:
			# (with nothing to close this is not the menu: that is what the menu button is for)
			if ashore:
				pointing = 0.0
				_put_down()
			elif page or g.selected >= 0 or g.flare_aim or g.ally_aim:
				_press(b, KEY_ESCAPE)
		JOY_BUTTON_START:
			_press(b, KEY_ESCAPE)
		JOY_BUTTON_BACK:
			_press(b, Keys.key("journal"))
		JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER:
			var way := -1 if b == JOY_BUTTON_LEFT_SHOULDER else 1
			if page:
				_press(b, KEY_LEFT if way < 0 else KEY_RIGHT)
			elif night:
				_press(b, Keys.key("beam" if way < 0 else "wave"))
			elif not ashore:
				_next_place(way)
		JOY_BUTTON_LEFT_STICK:
			if not page and night:
				_press(b, Keys.key("ally"))
		JOY_BUTTON_RIGHT_STICK, JOY_BUTTON_PADDLE4:
			if not page and not ashore and not g.busy:
				hold = -1
				g.look_home()
		# the buttons on the back of a Deck, where Steam lets the game see them
		JOY_BUTTON_PADDLE2, JOY_BUTTON_PADDLE1:
			if not page and not ashore:
				_next_place(-1 if b == JOY_BUTTON_PADDLE2 else 1)
		JOY_BUTTON_PADDLE3:
			if not page and night:
				_press(b, Keys.key("speed"))
		JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT:
			cross = CROSS[b]
			again = 0.38
			_jump(cross)

func _press(b: JoyButton, k: Key) -> void:
	held[b] = k
	_key(k, true)

# whatever it was doing when it went down, and not what it would do now: a page may have opened in between
func _up(b: JoyButton) -> void:
	if CROSS.has(b):
		if cross == CROSS[b]:
			cross = Vector2.ZERO
		return
	var was = held.get(b)
	held.erase(b)
	if was is int:
		_key(was, false)
	elif was is String and was == "lantern":
		lantern = false
	elif was is String and was == "click":
		_click(false)

# A, on whatever is under the pointer
func _choose(b: JoyButton) -> void:
	var q := _thing_at(spot)
	var c = q[1] if not q.is_empty() else null
	if c is Slider:
		return
	if c is OptionButton:
		_turn(c, 1)
		return
	held[b] = "click"
	_click(true)

# a list to choose from goes on to the next, and round again: a list that drops down is nothing for a controller
func _turn(o: OptionButton, way: int) -> void:
	if o.item_count > 0:
		var i := posmod(o.selected + way, o.item_count)
		o.select(i)
		o.item_selected.emit(i)
		Audio.sfx("click")

func _expedition() -> Expedition:
	var g := _game()
	if g:
		for c in g.get_children():
			if c is Expedition and not c.is_queued_for_deletion():
				return c
	return null

func _put_down() -> void:
	var ex := _expedition()
	if ex and ex.carrying != null and not ex.paused():
		ex.puzzle.put_down()

# from one place to build to the next, from left to right, and the view goes there. With the panel of one open, the next one's opens
func _next_place(way: int) -> void:
	var g := _game()
	if g == null or g.busy:
		return
	var all: Array = g.world.pads.filter(func(p): return G.zone_open(int(p.zone)))
	if all.is_empty():
		return
	all.sort_custom(func(p, q): return p.pos.x < q.pos.x)
	var now := hold if hold >= 0 else g.selected
	var i := -1
	for k in all.size():
		if int(all[k].index) == now:
			i = k
	if i < 0:
		# the first time: the one the pointer is nearest to
		var least := INF
		for k in all.size():
			var d := g.rig.unproject_position(all[k].pos).distance_to(spot)
			if d < least:
				least = d
				i = k
		way = 0
	var p: Dictionary = all[posmod(i + way, all.size())]
	g.rig.focus(p.pos)
	pinned = null
	arrow = false
	hold = int(p.index)
	if g.selected >= 0:
		g.select_pad(hold)

# ---------- the cross: from one thing that can be clicked to the next ----------
const CROSS := {JOY_BUTTON_DPAD_UP: Vector2.UP, JOY_BUTTON_DPAD_DOWN: Vector2.DOWN, JOY_BUTTON_DPAD_LEFT: Vector2.LEFT, JOY_BUTTON_DPAD_RIGHT: Vector2.RIGHT}
var cross := Vector2.ZERO        # held down
var again := 0.0                 # until it goes on by itself
var _seen: Array = []            # _things, and how long they hold
var _seen_for := 0.0

func _room() -> Vector2:
	return get_viewport().get_visible_rect().size - Vector2.ONE

# where the pointer can go: [rectangle on the screen, the button, or null for something on the map]. Only what is on the page on top, when there is one
func _things() -> Array:
	var g := _game()
	var top := _top()
	var aim := _aiming()
	var from: Array = []
	if top:
		from = [top]
	elif g and not aim:
		from = [g.hud.root]
		var ex := _expedition()
		if ex and ex.ui:
			from.append(ex.ui.root)
	var out: Array = []
	for f: Node in from:
		for c: Control in f.find_children("*", "Control", true, false):
			var b := c as BaseButton
			if (b and not b.disabled or c is Slider or c.mouse_default_cursor_shape == Control.CURSOR_POINTING_HAND) and c.is_visible_in_tree() and c.mouse_filter != Control.MOUSE_FILTER_IGNORE and c.modulate.a > 0.05:
				out.append([c.get_global_transform() * Rect2(Vector2.ZERO, c.size), c])
	if top == null and g and not g.hud.exploring and not g.busy:
		var all := get_viewport().get_visible_rect().grow(-12.0)
		var ui := out.duplicate()
		for r: Rect2 in (g.spots_to_aim() if aim else g.spots()):
			if all.has_point(r.get_center()) and not ui.any(func(q): return (q[0] as Rect2).grow(6.0).has_point(r.get_center())):
				out.append([r, null])
	return out

func _thing_at(p: Vector2) -> Array:
	var best: Array = []
	for q in _seen:
		if (q[1] == null or is_instance_valid(q[1])) and (q[0] as Rect2).has_point(p) and (best.is_empty() or (q[0] as Rect2).get_area() < (best[0] as Rect2).get_area()):
			best = q
	return best

func _look() -> void:
	_seen = _things()
	_seen_for = 0.12

func _jump(way: Vector2) -> void:
	_look()
	if _ashore():
		pointing = 5.0
	var here := _thing_at(spot)
	# (on a bar that slides, left and right slide it, and in a list they choose)
	if way.y == 0.0 and not here.is_empty():
		if here[1] is Slider:
			var bar: Slider = here[1]
			bar.value += way.x * (bar.max_value - bar.min_value) * 0.1
			return
		if here[1] is OptionButton:
			_turn(here[1], int(way.x))
			return
	var best := _next(spot, way)
	if not best.is_empty():
		_go_to(best)

# what comes next in that direction
func _next(from: Vector2, way: Vector2) -> Array:
	var here := _thing_at(from)
	var best: Array = []
	var least := INF
	var in_row: bool = way.y == 0.0 and not here.is_empty() and here[1] != null
	for q in _seen:
		var r: Rect2 = q[0]
		if is_same(q, here):
			continue
		var to := r.get_center() - from
		# how far in that direction, and how far beside it
		var ahead := to.dot(way)
		var side := maxf(0.0, absf(to.dot(way.orthogonal())) - 0.5 * absf(r.size.dot(way.orthogonal())))
		if ahead < 6.0:
			continue
		# (left and right along a row of buttons stay in the row, whatever stands on the map just above it)
		if in_row and (side > 0.0 or q[1] == null):
			if not _page():
				continue
			ahead += 2000.0
		if ahead + side * 2.5 < least:
			least = ahead + side * 2.5
			best = q
	# (on a new page the pointer may be far from everything: the nearest will do)
	return _nearest(from) if best.is_empty() and here.is_empty() else best

func _nearest(p: Vector2) -> Array:
	var best: Array = []
	var least := INF
	for q in _seen:
		var d := (q[0] as Rect2).get_center().distance_to(p)
		if d < least:
			least = d
			best = q
	return best

func _go_to(q: Array) -> void:
	var c: Control = q[1]
	arrow = false
	hold = -1
	pinned = c
	if c:
		var up := c.get_parent()
		while up and not up is ScrollContainer:
			up = up.get_parent()
		if up:
			(up as ScrollContainer).ensure_control_visible(c)
			await get_tree().process_frame
			await get_tree().process_frame
			if not is_instance_valid(c):
				return
		q[0] = c.get_global_transform() * Rect2(Vector2.ZERO, c.size)
	_put((q[0] as Rect2).get_center())

# the pointer goes there, and everything hears of it as if it had been the mouse
func _put(p: Vector2) -> void:
	p = p.clamp(Vector2.ZERO, _room())
	var by := p - spot
	spot = p
	on = true
	var e := InputEventMouseMotion.new()
	e.relative = by
	_mouse(e)

func _key(k: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.device = OURS
	e.keycode = k
	e.pressed = down
	Input.parse_input_event(e)

func _mouse(e: InputEventMouse) -> void:
	e.device = OURS
	e.position = get_viewport().get_final_transform() * spot
	e.global_position = e.position
	Input.parse_input_event(e)

func _click(down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	_mouse(e)

func _wheel(up: bool) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_WHEEL_UP if up else MOUSE_BUTTON_WHEEL_DOWN
		e.pressed = down
		_mouse(e)

# ---------- what opens and closes: the pointer goes along ----------
const CAREFUL := ["Restart", "Start"]      # not the button to stand on when a page opens
var todo := ""                   # page, panel, back, or place: where it is to go
var todo_in := 0.0
var top_was := 0                 # the page that was on top
var panel_was := -1              # the place whose panel was open
var aim_was := false
var before := Vector2.INF        # where it was when the first page opened

func _soon(what: String, secs: float) -> void:
	todo = what
	todo_in = secs

func _follow(dt: float) -> void:
	var g := _game()
	var top := _top()
	var id := int(top.get_instance_id()) if top else 0
	if id != top_was:
		if top_was == 0 and on:
			before = spot
		top_was = id
		pinned = null
		hold = -1
		_soon("page" if id else "back", 0.27 if id else 0.05)
	var panel: int = g.selected if g and top == null and g.hud.ctx.visible else -1
	if panel != panel_was and top == null:
		if panel >= 0:
			_soon("panel", 0.10)
		elif g and g.selected < 0 and not g.hud.exploring:
			place = panel_was
			_soon("place", 0.03)
		panel_was = panel
	var aim := _aiming()
	if aim and not aim_was:
		_soon("aim", 0.0)
	aim_was = aim
	if todo != "":
		todo_in -= dt
		if todo_in <= 0.0:
			var what := todo
			todo = ""
			if on:
				_look()
				_arrive(what, g)

var place := -1
func _arrive(what: String, g: Game) -> void:
	var best: Array = []
	match what:
		"page":
			var top := _top()
			if top == null:
				return
			if top is Cutscene or top is Journal:
				arrow = false
				_put(_room() * 0.5)
				return
			var gold := _seen.filter(func(q): return q[1] is Button and q[1].has_meta("gold") and not q[1].text in CAREFUL)
			var plain := _seen.filter(func(q): return q[1] is Button and not q[1].text in CAREFUL)
			best = gold[0] if not gold.is_empty() else (plain[0] if not plain.is_empty() else [])
		"panel":
			if g:
				var mine := _seen.filter(func(q): return q[1] is Button and g.hud.ctx.is_ancestor_of(q[1]))
				for q in mine:
					if q[1].has_meta("kind") and q[1].get_meta("kind") == BuildPanel.last:
						best = q
				if best.is_empty() and not mine.is_empty():
					best = mine[0]
		"place":
			if g and place >= 0 and spot.x > g.hud.ctx.position.x - 8.0 and todo == "":
				arrow = false
				hold = place
		"back":
			if before != Vector2.INF and g and not g.hud.exploring:
				_put(before)
				before = Vector2.INF
		"aim":
			# on the one that has come furthest
			var least := INF
			for e in g.dir.enemies:
				if is_instance_valid(e) and not e.dead and e.remaining() < least and get_viewport().get_visible_rect().grow(-40.0).has_point(g.rig.unproject_position(e.position)):
					least = e.remaining()
					best = [Rect2(g.rig.unproject_position(e.position), Vector2.ZERO), null]
			if best.is_empty():
				best = [Rect2(_room() * 0.5, Vector2.ZERO), null]
			_go_to(best)
			arrow = true
			return
	if not best.is_empty():
		_go_to(best)

# ---------- all the time ----------
var _roll := 0.0
var _slid := false               # the stick has just moved it
func _process(delta: float) -> void:
	var dt := minf(delta / maxf(Engine.time_scale, 0.01), 0.1)
	_follow(dt)
	if on:
		_seen_for -= dt
		if _seen_for <= 0.0:
			_look()
		_stay()
	if cross != Vector2.ZERO:
		again -= dt
		if again <= 0.0:
			again = 0.13
			_jump(cross)
	if axis.is_empty():
		return
	var l := _stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y)
	var r := _stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y)
	var ashore := _ashore()
	var page := _page()
	var lt := float(axis.get(JOY_AXIS_TRIGGER_LEFT, 0.0))
	var rt := float(axis.get(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	walk = l if ashore else (Vector2.ZERO if page else r)
	if walk != Vector2.ZERO and not ashore:
		hold = -1
	lantern = ashore and (JOY_BUTTON_X in held or maxf(lt, rt) > 0.4)
	pointing = 0.0 if l != Vector2.ZERO and ashore else maxf(0.0, pointing - dt)
	_move(r if ashore else l, dt)
	if page:
		_roll += r.y * dt * 14.0
		if absf(_roll) >= 1.0:
			_wheel(_roll < 0.0)
			_roll = 0.0
	elif not ashore and absf(lt - rt) > 0.1:
		_game().rig.zoom(exp((lt - rt) * dt * 1.4))

# what it stands on may move: a page that unrolls, a list that scrolls, the view on its way to the next place
func _stay() -> void:
	var to := spot
	if hold >= 0 and _game() and hold < _game().world.pads.size():
		to = _game().rig.unproject_position(_game().world.pads[hold].pos)
	elif pinned and is_instance_valid(pinned) and pinned.is_visible_in_tree():
		to = pinned.get_global_transform() * (pinned.size * 0.5)
	elif pinned != null:
		# it has gone, or the panel was drawn anew: whatever is there now
		pinned = null
		if todo == "":
			_look()
			var q := _nearest(spot)
			if not q.is_empty() and (q[0] as Rect2).get_center().distance_to(spot) < 160.0:
				_go_to(q)
			return
	if to.clamp(Vector2.ZERO, _room()).distance_to(spot) > 0.5:
		_put(to)

func _move(v: Vector2, dt: float) -> void:
	if v == Vector2.ZERO:
		if _slid:
			_slid = false
			_come_to_rest()
		return
	_slid = true
	arrow = true
	pinned = null
	hold = -1
	if _ashore():
		pointing = 5.0
	# it is slower over anything that can be chosen, so that it does not slip off again
	var k := 1.0 if _aiming() or _thing_at(spot).is_empty() else 0.62
	_put(spot + v * SPEED * k * dt)

func _come_to_rest() -> void:
	if _aiming() or not _thing_at(spot).is_empty():
		return
	_look()
	var best: Array = []
	var least := NEAR
	for q in _seen:
		var r: Rect2 = q[0]
		var d := spot.distance_to(spot.clamp(r.position, r.end))
		if d < least:
			least = d
			best = q
	if not best.is_empty():
		var r: Rect2 = best[0]
		var inside := r.grow_individual(-minf(14.0, r.size.x * 0.5), -minf(14.0, r.size.y * 0.5), -minf(14.0, r.size.x * 0.5), -minf(14.0, r.size.y * 0.5))
		_put(spot.clamp(inside.position, inside.end) if best[1] else r.get_center())

# ---------- what is seen of it ----------
# an arrow, a frame round what would be chosen, and the names of the buttons on what they do
class Mark extends Control:
	var pad: Pad
	var frame := Rect2()
	var lit := 0.0
	var box := StyleBoxFlat.new()
	var edge := StyleBoxFlat.new()       # a dark line outside the bright one, for sand and sunlit stone
	const ARROW := [Vector2(0, 0), Vector2(0, 25), Vector2(6.4, 19.2), Vector2(10.8, 29.2), Vector2(15.4, 27.2), Vector2(11.2, 17.6), Vector2(19.4, 17.2)]

	func _ready() -> void:
		box.draw_center = false
		box.set_corner_radius_all(10)
		box.set_border_width_all(3)
		box.shadow_size = 9
		edge.draw_center = false
		edge.set_corner_radius_all(12)
		edge.set_border_width_all(2)

	func _process(delta: float) -> void:
		var dt := minf(delta / maxf(Engine.time_scale, 0.01), 0.1)
		var q: Array = pad._thing_at(Pad.spot) if Pad.on and not (pad._ashore() and pad.pointing <= 0.0) else []
		if not q.is_empty():
			var to: Rect2 = q[1].get_global_transform() * Rect2(Vector2.ZERO, q[1].size) if q[1] else q[0]
			to = to.grow(5.0)
			var k := 1.0 if lit < 0.05 else 1.0 - exp(-dt * 24.0)
			frame = Rect2(frame.position.lerp(to.position, k), frame.size.lerp(to.size, k))
		lit = move_toward(lit, 0.0 if q.is_empty() else 1.0, dt * 9.0)
		queue_redraw()

	func _draw() -> void:
		var t := Time.get_ticks_msec() * 0.001
		if Pad.last:
			_buttons()
		if lit > 0.02 and Pad.on:
			box.border_color = Color(1.0, 0.80, 0.36, lit * (0.86 + 0.14 * sin(t * 5.0)))
			box.shadow_color = Color(1.0, 0.62, 0.20, lit * 0.34)
			edge.border_color = Color(0.06, 0.03, 0.01, lit * 0.62)
			draw_style_box(edge, frame.grow(2.0))
			draw_style_box(box, frame)
		var shows: bool = (Pad.on and pad.arrow and not (pad._ashore() and pad.pointing <= 0.0)) or (not Pad.on and Pad.deck() and not pad.touched)
		if shows:
			var at := Pad.pointer(self)
			var k := 1.3 if Pad.deck() else 1.0
			var pts := PackedVector2Array(ARROW.map(func(p): return at + p * k))
			draw_colored_polygon(PackedVector2Array(ARROW.map(func(p): return at + p * k + Vector2(2.5, 3.5))), Color(0, 0, 0, 0.35))
			draw_colored_polygon(pts, Color(1.0, 0.95, 0.82))
			pts.append(pts[0])
			draw_polyline(pts, Color(0.20, 0.11, 0.03), 2.4, true)

	# a small cap on the corner of what a button does by itself
	func _buttons() -> void:
		var g := pad._game()
		if g == null or pad._page():
			return
		var l: Array = [[g.hud.menu_btn, "menu"]] if Pad.button("menu") != g.hud.menu_btn.text else []
		if not g.hud.exploring:
			l.append([g.hud.main_btn, "y"])
			l.append([g.hud.speed_btn, "y"])
			for b in g.hud.actions.get_children():
				if b.has_meta("pad"):
					l.append([b, b.get_meta("pad")])
		for q in l:
			var c: Control = q[0]
			if not is_instance_valid(c) or not c.is_visible_in_tree() or (g.hud.ctx.visible and g.hud.ctx.get_global_rect().intersects(c.get_global_rect())):
				continue
			var says := Pad.button(q[1])
			var f := UI.font("AlegreyaSans-Bold")
			var wide := maxf(24.0, f.get_string_size(says, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 12.0)
			var at := c.get_global_transform() * Vector2(c.size.x, 0) - Vector2(wide * 0.72, 9.0)
			var r := Rect2(at, Vector2(wide, 24))
			var s := StyleBoxFlat.new()
			s.bg_color = Color(0.05, 0.11, 0.14)
			s.border_color = Color(0.86, 0.66, 0.32)
			s.set_border_width_all(2)
			s.set_corner_radius_all(12)
			draw_style_box(s, r)
			draw_string(f, Vector2(r.position.x, r.position.y + 17.5), says, HORIZONTAL_ALIGNMENT_CENTER, wide, 16, Color(1.0, 0.94, 0.80))
