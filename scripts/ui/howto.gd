class_name HowTo
extends RefCounted
# How to Play: what there is to do by day, by night and ashore, and every key there is, on one page. From the title, the menu and Settings.

const SAYS := [
	["By day", "Click a glowing stone circle beside the road and choose a defence. Click one that stands to raise it, move its aim or sell it. Send the boat out, fish, look after your pets, and when you are ready, light the lamps. Nothing hurries you."],
	["By night", "Creatures come out of the sea and make for the lighthouse door. Each one that gets there puts out some of the Light, and when there is none left the night is lost. The tide turns at midnight, and with it the roads they use. A burning defence or a dark lantern wants a click: somebody will run to it."],
	["Ashore", "Walk about, light the old lanterns, dig, read and look behind things. Where it is dangerous, raise the lantern: corrupted creatures cannot bear clean light. Be back at the boat before the daylight is gone."],
]
const KEYS := [
	["At the lighthouse", [["Left click", "Choose, build, talk, send somebody"], ["Right drag  or  {move}", "Move the view"], ["Wheel", "Closer, further away"], ["{advice}", "Ask the Keeper what he would do"], ["{journal}", "The Journal"]]],
	["At night", [["{speed}", "Time goes faster"], ["{wave}", "Call the next wave early, for brass"], ["{flare}", "A signal flare; again, another kind"], ["{beam}", "Hold the beam, once you can"], ["{ally}", "Call the serpent, once she is a friend"]]],
	["Ashore", [["Left click  or  {move}", "Walk"], ["{use}", "Use whatever is in front of her"], ["{lantern}  or  right button", "Hold up the lantern"], ["{map}", "The map"]]],
	["Anywhere", [["Esc", "Close a page, or open the menu"], ["F11", "Full screen, on and off"], ["F12", "Keep a picture of it"]]],
]

# the same, for a controller
const PAD := [
	["At the lighthouse", [["Left stick  or  D-pad", "The pointer, or from one thing to the next"], ["{a}", "Choose, build, talk, send somebody"], ["{lb}   {rb}", "The last and the next place to build"], ["{x}", "Ask the Keeper what he would do"], ["{y}", "Light the lamps"]]],
	["At night", [["{y}", "Time goes faster"], ["{rb}", "Call the next wave early, for brass"], ["{x}", "A signal flare; again, another kind"], ["{lb}", "Hold the beam, once you can"], ["{l3}", "Call the serpent, once she is a friend"]]],
	["Ashore", [["Left stick", "Walk"], ["{a}", "Use whatever is in front of her"], ["{x}  or  {rt}", "Hold up the lantern"], ["{y}", "The map"]]],
	["Anywhere", [["Right stick  {lt}  {rt}", "The view; further away, closer"], ["{r3}", "The view from home"], ["{b}", "Close a page, or never mind"], ["{menu}   {view}", "The menu; the Journal"]]],
]

static func fill(v: VBoxContainer) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 40)
	v.add_child(h)
	var a := VBoxContainer.new()
	a.custom_minimum_size.x = 600
	a.add_theme_constant_override("separation", 4)
	h.add_child(a)
	for q in SAYS:
		a.add_child(head(q[0]))
		var l := UI.ink(q[1], 19)
		l.custom_minimum_size.x = 600
		a.add_child(l)
	var b := VBoxContainer.new()
	b.add_theme_constant_override("separation", 4)
	h.add_child(b)
	for part in (PAD if Pad.last else KEYS):
		b.add_child(head(part[0]))
		var g := GridContainer.new()
		g.columns = 2
		g.add_theme_constant_override("h_separation", 14)
		g.add_theme_constant_override("v_separation", 3)
		b.add_child(g)
		for k in part[1]:
			g.add_child(cap(Keys.say(k[0])))
			var l := UI.ink(k[1], 18, "AlegreyaSans-Medium")
			l.autowrap_mode = TextServer.AUTOWRAP_OFF
			l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			g.add_child(l)

static func head(t: String) -> Label:
	return UI.ink(t, 21, "Cinzel")

# a key, as it looks on the keyboard
static func cap(t: String, wide := 176.0) -> HBoxContainer:
	var p := PanelContainer.new()
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.36, 0.25, 0.13)
	s.border_color = Color(0.62, 0.46, 0.22)
	s.set_border_width_all(1)
	s.border_width_bottom = 3
	s.set_corner_radius_all(5)
	s.content_margin_left = 9
	s.content_margin_right = 9
	s.content_margin_top = 0
	s.content_margin_bottom = 1
	p.add_theme_stylebox_override("panel", s)
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_child(UI.label(t, 16, Color(1.0, 0.94, 0.80), "AlegreyaSans-Bold"))
	# all the keys stand in a column as wide as the widest
	var hold := HBoxContainer.new()
	hold.custom_minimum_size.x = wide
	hold.add_child(p)
	return hold
