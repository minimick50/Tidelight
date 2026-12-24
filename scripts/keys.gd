class_name Keys
extends RefCounted
# Which key does what. Somebody can change them (Settings, Keys and controller); what they chose is kept in G.settings.keys.
# Nothing else in the game may name a key by itself: ask `hit` or `held`, and write "{flare}" in a text that goes through `say`.

# what it is for, the key it starts out on, and one more that always does the same
const ACTIONS := {
	"up": ["Up, or away", KEY_W, KEY_UP], "left": ["Left", KEY_A, KEY_LEFT], "down": ["Down, or nearer", KEY_S, KEY_DOWN], "right": ["Right", KEY_D, KEY_RIGHT],
	"advice": ["Ask the Keeper", KEY_H], "journal": ["The Journal", KEY_J],
	"speed": ["How fast time goes", KEY_SPACE], "wave": ["Call the next wave", KEY_N], "flare": ["A signal flare", KEY_F], "beam": ["Hold the beam", KEY_B], "ally": ["Call the serpent", KEY_C],
	"use": ["Use what is in front of her", KEY_E], "lantern": ["Hold up the lantern", KEY_Q], "map": ["The map", KEY_M],
}
const GROUPS := {"Moving about": ["up", "left", "down", "right"], "At the lighthouse": ["advice", "journal"], "At night": ["speed", "wave", "flare", "beam", "ally"], "Ashore": ["use", "lantern", "map"]}
# these always do what they do now
const FIXED := [KEY_ESCAPE, KEY_F11, KEY_F12, KEY_ENTER, KEY_KP_ENTER, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_CTRL, KEY_ALT, KEY_META, KEY_PRINT]

static func key(a: String) -> Key:
	return int(G.settings.keys.get(a, ACTIONS[a][1])) as Key

static func called(a: String) -> String:
	return OS.get_keycode_string(key(a))

static func hit(e: InputEventKey, a: String) -> bool:
	return e.keycode == key(a) or (ACTIONS[a].size() > 2 and e.keycode == ACTIONS[a][2])

static func held(a: String) -> bool:
	return Input.is_key_pressed(key(a)) or (ACTIONS[a].size() > 2 and Input.is_key_pressed(ACTIONS[a][2]))

# where the four keys, or a controller's stick, point: x to the right, y towards the camera, never longer than 1
static func way() -> Vector2:
	return (Vector2(float(held("right")) - float(held("left")), float(held("down")) - float(held("up"))) + Pad.walk).limit_length(1.0)

# "W A S D", or whatever they are now
static func four() -> String:
	return " ".join(GROUPS["Moving about"].map(called))

static func say(t: String) -> String:
	for a in ACTIONS:
		if t.contains("{"):
			t = t.replace("{%s}" % a, called(a))
	return t.replace("{move}", four())

# another key for something. Whatever had that key gets the old one, so that nothing is ever left without
static func give(a: String, k: Key) -> bool:
	if k in FIXED or k == KEY_NONE:
		return false
	var was := key(a)
	for o in ACTIONS:
		if o != a and key(o) == k:
			G.settings.keys[o] = int(was)
	G.settings.keys[a] = int(k)
	return true

static func start_over() -> void:
	G.settings.keys = {}
