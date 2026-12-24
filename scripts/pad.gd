class_name Pad
extends Node
# A controller. At the lighthouse and on every page the left stick moves the mouse pointer itself, so everything that can be clicked can be
# reached; ashore it walks. The other buttons press the keys that do the same thing (Keys), so there is only one way that anything happens.

const DEAD := 0.20              # a stick at rest is never quite still
const SPEED := 950.0            # how far the pointer goes in a second, with the stick right over
# what is on the Keys page
const SAYS := [["Left stick", "The pointer; ashore, walk"], ["Right stick", "The view; on a page, up and down"], ["A", "Click; ashore, use"], ["B", "Close, or never mind"], ["Start", "The menu"], ["Back", "The Journal"],
	["X", "By day: ask the Keeper. By night: a flare. Ashore: the lantern"], ["Y", "By night: how fast time goes. Ashore: the map"], ["LB   RB", "Hold the beam, call the next wave. In a book: turn the page"], ["Up on the cross", "Call the serpent"], ["LT   RT", "Further away, closer"]]

static var walk := Vector2.ZERO  # the way the girl is to go, or the view
static var lantern := false      # held up

var main
var axis := {}
var at := Vector2.INF            # where it has put the pointer: a mouse only knows whole pixels
var greeted := false

func setup(m) -> void:
	main = m
	process_mode = Node.PROCESS_MODE_ALWAYS
	Input.joy_connection_changed.connect(func(_d, on): if not on: _let_go())

func _let_go() -> void:
	axis.clear()
	walk = Vector2.ZERO
	lantern = false

func _game() -> Game:
	return main.game if main.game and is_instance_valid(main.game) and main.game.hud else null

# there is a page open, or the title: the pointer is what is wanted
func _page() -> bool:
	var g := _game()
	return g == null or g.hud.has_dialog() or main.ui_layer.get_child_count() > 0

func _ashore() -> bool:
	return not _page() and _game().hud.exploring

func _stick(x: JoyAxis, y: JoyAxis) -> Vector2:
	var v := Vector2(float(axis.get(x, 0.0)), float(axis.get(y, 0.0)))
	return Vector2.ZERO if v.length() < DEAD else v.normalized() * pow(minf((v.length() - DEAD) / (1.0 - DEAD), 1.0), 1.5)

func _input(e: InputEvent) -> void:
	if e is InputEventJoypadMotion:
		axis[e.axis] = e.axis_value
		if absf(e.axis_value) > 0.6:
			_hello()
	elif e is InputEventJoypadButton:
		_hello()
		_button(e.button_index, e.pressed)

func _hello() -> void:
	var g := _game()
	if not greeted and g:
		greeted = true
		g.hud.toast("There you are, with a controller. What its buttons do is in Settings, under Keys and controller.")

func _button(b: JoyButton, down: bool) -> void:
	var g := _game()
	var night: bool = g != null and g.dir.phase == "night"
	match b:
		JOY_BUTTON_A:
			var needle: bool = g != null and g.hud.dialog_layer.find_children("*", "", true, false).any(func(c): return c is Minigame and c.running)
			if needle:
				_key(KEY_SPACE, down)
			elif _ashore():
				_key(Keys.key("use"), down)
			else:
				_click(down)
		JOY_BUTTON_X:
			lantern = down and _ashore()
			if not _page() and not _ashore():
				_key(Keys.key("flare" if night else "advice"), down)
		JOY_BUTTON_Y:
			if _ashore():
				_key(Keys.key("map"), down)
			elif night:
				_key(Keys.key("speed"), down)
		JOY_BUTTON_B:
			# (with nothing to close this is not the menu: that is what Start is for)
			if _page() or g.selected >= 0 or g.flare_aim or g.ally_aim:
				_key(KEY_ESCAPE, down)
		JOY_BUTTON_START:
			_key(KEY_ESCAPE, down)
		JOY_BUTTON_BACK:
			_key(Keys.key("journal"), down)
		JOY_BUTTON_LEFT_SHOULDER:
			_key(KEY_LEFT if _page() else Keys.key("beam"), down)
		JOY_BUTTON_RIGHT_SHOULDER:
			_key(KEY_RIGHT if _page() else Keys.key("wave"), down)
		JOY_BUTTON_DPAD_UP:
			_key(Keys.key("ally"), down)

func _key(k: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = down
	Input.parse_input_event(e)

func _pointer() -> Vector2:
	return get_viewport().get_mouse_position()

func _mouse(e: InputEventMouse) -> void:
	e.position = get_viewport().get_final_transform() * _pointer()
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

var _roll := 0.0
func _process(delta: float) -> void:
	if axis.is_empty():
		return
	var dt := minf(delta / maxf(Engine.time_scale, 0.01), 0.1)
	var l := _stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y)
	var r := _stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y)
	var ashore := _ashore()
	var page := _page()
	walk = l if ashore else (Vector2.ZERO if page else r)
	_move(r if ashore else l, dt)
	if page:
		_roll += r.y * dt * 14.0
		if absf(_roll) >= 1.0:
			_wheel(_roll < 0.0)
			_roll = 0.0
	elif not ashore:
		var z := float(axis.get(JOY_AXIS_TRIGGER_LEFT, 0.0)) - float(axis.get(JOY_AXIS_TRIGGER_RIGHT, 0.0))
		if absf(z) > 0.1:
			_game().rig.zoom(exp(z * dt * 1.4))

func _move(v: Vector2, dt: float) -> void:
	if v == Vector2.ZERO:
		return
	# (somebody may have moved the mouse in between. In a small window one of its pixels is several of ours)
	if at == Vector2.INF or at.distance_to(_pointer()) > 3.0 / minf(1.0, get_viewport().get_final_transform().get_scale().x):
		at = _pointer()
	at = (at + v * SPEED * dt).clamp(Vector2.ZERO, get_viewport().get_visible_rect().size - Vector2.ONE)
	get_viewport().warp_mouse(at)
