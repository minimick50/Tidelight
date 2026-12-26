class_name ExpUI
extends CanvasLayer
# What you see on screen while exploring: where you are, how much daylight is left, the tide,
# the bag of finds, the lantern's oil, and the controls.

var ex
var root: Control
var place: Label
var sun_bar: ProgressBar
var sun_lbl: Label
var tide_lbl: Label
var place_box: PanelContainer
var bag_panel: PanelContainer
var bag_box: VBoxContainer
var bag_lbls := {}
var finds: VBoxContainer
var oil_box: HBoxContainer
var oil_bar: ProgressBar
var msg: Label
var msg_t := 0.0
var home_btn: Button
var kl: Label                    # which key does what
var tag: PanelContainer
var tag_key: Label
var tag_lbl: Label
var swim_btn: Button

func _ready() -> void:
	layer = 4
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = UI.theme()
	add_child(root)
	# where, daylight, tide
	var p := PanelContainer.new()
	p.position = Vector2(14, 84)
	p.custom_minimum_size.x = 290
	root.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	p.add_child(v)
	place = UI.title(ex.def.name, 24)
	v.add_child(place)
	var sh := HBoxContainer.new()
	sh.add_theme_constant_override("separation", 8)
	sh.add_child(UI.icon("sun", 26))
	sun_bar = _bar(Color(1.0, 0.8, 0.4))
	sh.add_child(sun_bar)
	v.add_child(sh)
	sun_lbl = UI.label("", 16, Color(0.85, 0.9, 0.9))
	v.add_child(sun_lbl)
	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 8)
	th.add_child(UI.icon("tide", 26))
	tide_lbl = UI.label("", 16, Color(0.75, 0.92, 0.95))
	tide_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tide_lbl.custom_minimum_size.x = 240
	th.add_child(tide_lbl)
	v.add_child(th)
	oil_box = HBoxContainer.new()
	oil_box.add_theme_constant_override("separation", 8)
	oil_box.add_child(UI.icon("light", 26))
	oil_bar = _bar(Color(1.0, 0.72, 0.32))
	oil_box.add_child(oil_bar)
	oil_box.tooltip_text = "Lantern oil. Hold up the lantern to drive corrupted creatures back."
	oil_box.mouse_filter = Control.MOUSE_FILTER_PASS
	v.add_child(oil_box)
	oil_box.visible = ex.def.get("danger", false)
	# the bag
	var bp := PanelContainer.new()
	bp.custom_minimum_size.x = 290
	root.add_child(bp)
	place_box = p
	bag_panel = bp
	bag_box = VBoxContainer.new()
	bag_box.add_theme_constant_override("separation", 4)
	bp.add_child(bag_box)
	bag_box.add_child(UI.title("The Bag", 22))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	for k in ["brass", "glass", "charts"]:
		var b := HBoxContainer.new()
		b.add_theme_constant_override("separation", 4)
		b.add_child(UI.icon(k, 26))
		var l := UI.label("0", 20, UI.PALE, "AlegreyaSans-Bold")
		bag_lbls[k] = l
		b.add_child(l)
		row.add_child(b)
	bag_box.add_child(row)
	finds = VBoxContainer.new()
	finds.add_theme_constant_override("separation", 2)
	bag_box.add_child(finds)
	# they only tell her things: a click on one is meant for whatever is behind it
	UI.see_through(p)
	UI.see_through(bp)
	oil_box.mouse_filter = Control.MOUSE_FILTER_PASS
	# controls and the way home
	var bottom := HBoxContainer.new()
	bottom.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	bottom.grow_horizontal = Control.GROW_DIRECTION_BOTH
	bottom.grow_vertical = Control.GROW_DIRECTION_BEGIN
	bottom.position.y = -16
	bottom.add_theme_constant_override("separation", 14)
	root.add_child(bottom)
	var hp := PanelContainer.new()
	bottom.add_child(hp)
	kl = UI.label("", 17, Color(0.9, 0.92, 0.9))
	kl.add_to_group("keys")
	kl.set_meta("says", "{move} or click to walk    {use} or click to use    " + ("{lantern} or right mouse: hold up the lantern    " if ex.def.get("danger", false) else "") + "{map}: map    Esc: menu")
	kl.set_meta("says_pad", "Left stick: walk    {a}: use    " + ("{x} or {rt}: hold up the lantern    " if ex.def.get("danger", false) else "") + "{y}: map    D-pad: buttons    {menu}: menu")
	kl.text = Keys.say(kl.get_meta("says_pad" if Pad.last else "says"))
	kl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hp.add_child(kl)
	swim_btn = UI.button("Swim back with the seal", func(): ex.swim_back(), false, 240)
	swim_btn.custom_minimum_size.y = 50
	swim_btn.tooltip_text = "The tide has cut her off. The seal tows her back to the landing beach (costs some daylight)."
	swim_btn.visible = false
	bottom.add_child(swim_btn)
	home_btn = UI.button("Sail Home" if not ex.under else "Go Up", func(): ex.ask_home(), true, 180)
	home_btn.custom_minimum_size.y = 50
	bottom.add_child(home_btn)
	# what can be done with the thing beside her: the key on its cap, and a word. On the screen and not on the ground, so that it can be read on
	# sand and snow as well
	tag = PanelContainer.new()
	var ts := StyleBoxFlat.new()
	ts.bg_color = Color(0.03, 0.09, 0.12, 0.90)
	ts.border_color = Color(0.72, 0.54, 0.26, 0.95)
	ts.set_border_width_all(2)
	ts.set_corner_radius_all(9)
	ts.content_margin_left = 7
	ts.content_margin_right = 12
	ts.content_margin_top = 3
	ts.content_margin_bottom = 4
	tag.add_theme_stylebox_override("panel", ts)
	var tr := HBoxContainer.new()
	tr.add_theme_constant_override("separation", 9)
	tag.add_child(tr)
	var tc := HowTo.cap("E", 0.0)
	tr.add_child(tc)
	tag_key = tc.find_children("*", "Label", true, false)[0]
	tag_lbl = UI.label("", 20, UI.GOLD, "AlegreyaSans-Bold")
	tr.add_child(tag_lbl)
	tag.visible = false
	UI.see_through(tag)
	root.add_child(tag)
	# messages
	msg = UI.label("", 22, Color(1.0, 0.95, 0.85), "AlegreyaSans-Bold")
	msg.set_anchors_preset(Control.PRESET_CENTER_TOP)
	msg.grow_horizontal = Control.GROW_DIRECTION_BOTH
	msg.position.y = 132
	msg.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	msg.add_theme_stylebox_override("normal", Hud.plate())
	msg.visible = false
	msg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(msg)
	refresh()

func _bar(c: Color) -> ProgressBar:
	var b := ProgressBar.new()
	b.custom_minimum_size = Vector2(220, 18)
	b.show_percentage = false
	b.max_value = 1.0
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.05, 0.08, 0.1)
	bg.border_color = Color(0.55, 0.4, 0.18)
	bg.set_border_width_all(2)
	bg.set_corner_radius_all(7)
	var fg := StyleBoxFlat.new()
	fg.bg_color = c
	fg.set_corner_radius_all(6)
	b.add_theme_stylebox_override("background", bg)
	b.add_theme_stylebox_override("fill", fg)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return b

func say(text: String, hold := 3.0) -> void:
	msg.text = text
	msg.visible = text != ""
	msg.reset_size()
	msg_t = hold
	msg.modulate.a = 1.0

func add_find(text: String, col := UI.PALE) -> void:
	var l := UI.label(text, 16, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 270
	finds.add_child(l)
	for i in finds.get_child_count() - 8:
		finds.get_child(i).queue_free()

func set_stranded(on: bool) -> void:
	swim_btn.visible = on

func refresh() -> void:
	for k in bag_lbls:
		bag_lbls[k].text = str(int(ex.bag.get(k, 0)))

func _tag() -> void:
	var what: String = ex.verb() if ex.live else ""
	tag.visible = what != ""
	if what == "":
		return
	var it: Dictionary = ex.prompt_item
	tag_lbl.text = what
	tag_key.text = Keys.called("use")
	tag.reset_size()
	var at: Vector2 = ex.cam.unproject_position((it.node as Node3D).global_position + Vector3(0, float(it.tag_y), 0))
	tag.position = (at - tag.size * Vector2(0.5, 0.5)).clamp(Vector2(8, 84), root.size - tag.size - Vector2(8, 90)).round()

func _process(delta: float) -> void:
	_tag()
	if ex == null:
		return
	place_box.reset_size()
	bag_panel.position = Vector2(14, place_box.position.y + place_box.size.y + 12)
	sun_bar.value = 1.0 - ex.tday
	var left: float = maxf(0.0, (1.0 - ex.tday) * ex.day_len)
	var when := "Morning" if ex.tday < 0.3 else ("Midday" if ex.tday < 0.6 else ("Afternoon" if ex.tday < 0.85 else "Sunset"))
	if Looks.night(ex.id) > 0.5:
		when = "A little after moonrise, as ever"
	sun_lbl.text = ("%s. About %d:%02d of daylight left." if Looks.night(ex.id) <= 0.5 else "%s. About %d:%02d left.") % [when, int(left) / 60, int(left) % 60] if not ex.under else "Air for about %d:%02d." % [int(left) / 60, int(left) % 60]
	tide_lbl.text = ex.tide_text()
	oil_bar.value = ex.oil / 100.0
	if msg_t > 0.0:
		msg_t -= delta
		if msg_t < 0.6:
			msg.modulate.a = maxf(0.0, msg_t / 0.6)
			msg.visible = msg_t > 0.0
