class_name UI
extends RefCounted
# Shared look: fonts, brass/teal panels, parchment dialogs, buttons and icons.

const GOLD := Color(0.96, 0.80, 0.47)
const PALE := Color(0.95, 0.91, 0.82)
const INK := Color(0.23, 0.15, 0.08)
const TEAL := Color(0.45, 0.85, 0.82)
const VIOLET := Color(0.72, 0.55, 1.0)
const RED := Color(1.0, 0.45, 0.38)

static var _theme: Theme
static var fonts := {}

static func font(n: String) -> Font:
	if not fonts.has(n):
		var f: FontFile = load("res://fonts/%s.ttf" % n)
		fonts[n] = f
	return fonts[n]

static func sb_tex(path: String, m: int, pad := Vector4(14, 10, 14, 10)) -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	s.texture = Art.tex(path)
	s.texture_margin_left = m
	s.texture_margin_right = m
	s.texture_margin_top = m
	s.texture_margin_bottom = m
	s.content_margin_left = pad.x
	s.content_margin_top = pad.y
	s.content_margin_right = pad.z
	s.content_margin_bottom = pad.w
	return s

static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font = font("AlegreyaSans-Medium")
	t.default_font_size = 20
	t.set_color("font_color", "Label", PALE)
	t.set_color("font_shadow_color", "Label", Color(0, 0, 0, 0.55))
	t.set_constant("shadow_offset_x", "Label", 1)
	t.set_constant("shadow_offset_y", "Label", 2)
	for st in ["normal", "hover", "pressed", "disabled", "focus"]:
		var file: String = {"normal": "ui/btn_normal", "hover": "ui/btn_hover", "pressed": "ui/btn_pressed", "disabled": "ui/btn_disabled", "focus": "ui/btn_hover"}[st]
		if st == "focus":
			t.set_stylebox(st, "Button", StyleBoxEmpty.new())
		else:
			t.set_stylebox(st, "Button", sb_tex(file, 18, Vector4(18, 8, 18, 10)))
	t.set_font("font", "Button", font("AlegreyaSans-Bold"))
	t.set_font_size("font_size", "Button", 21)
	t.set_color("font_color", "Button", PALE)
	t.set_color("font_hover_color", "Button", Color(1, 0.95, 0.8))
	t.set_color("font_pressed_color", "Button", GOLD)
	t.set_color("font_disabled_color", "Button", Color(0.6, 0.6, 0.6))
	t.set_constant("h_separation", "Button", 8)
	t.set_stylebox("panel", "PanelContainer", sb_tex("ui/panel_dark", 26, Vector4(18, 14, 18, 14)))
	t.set_stylebox("panel", "Panel", sb_tex("ui/panel_dark", 26))
	var tip := sb_tex("ui/panel_dark_solid", 26, Vector4(14, 10, 14, 10))
	t.set_stylebox("panel", "TooltipPanel", tip)
	t.set_font("font", "TooltipLabel", font("AlegreyaSans-Medium"))
	t.set_font_size("font_size", "TooltipLabel", 18)
	t.set_color("font_color", "TooltipLabel", PALE)
	var grab := StyleBoxFlat.new()
	grab.bg_color = GOLD
	grab.set_corner_radius_all(6)
	var track := StyleBoxFlat.new()
	track.bg_color = Color(0.05, 0.12, 0.15)
	track.border_color = Color(0.6, 0.45, 0.2)
	track.set_border_width_all(2)
	track.set_corner_radius_all(6)
	track.content_margin_top = 4
	track.content_margin_bottom = 4
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", grab)
	t.set_stylebox("grabber_area_highlight", "HSlider", grab)
	var knob := _knob(GOLD, INK)
	t.set_icon("grabber", "HSlider", knob)
	t.set_icon("grabber_highlight", "HSlider", _knob(Color(1.0, 0.92, 0.70), INK))
	t.set_icon("grabber_disabled", "HSlider", knob)
	# a list to choose from looks like the buttons, with its arrow well inside the brass
	for st in ["normal", "hover", "pressed", "disabled", "focus"]:
		t.set_stylebox(st, "OptionButton", t.get_stylebox(st, "Button"))
	t.set_constant("arrow_margin", "OptionButton", 14)
	var sc := StyleBoxFlat.new()
	sc.bg_color = Color(0.66, 0.46, 0.17, 0.95)
	sc.border_color = Color(0.36, 0.22, 0.06, 0.9)
	sc.set_border_width_all(1)
	sc.set_corner_radius_all(6)
	# (without margins of its own a bar is no wider than nothing)
	for side in [SIDE_LEFT, SIDE_RIGHT]:
		sc.set_content_margin(side, 6)
	for side in [SIDE_TOP, SIDE_BOTTOM]:
		sc.set_content_margin(side, 14)
	var lit: StyleBoxFlat = sc.duplicate()
	lit.bg_color = Color(0.86, 0.64, 0.28, 1.0)
	t.set_stylebox("grabber", "VScrollBar", sc)
	t.set_stylebox("grabber_highlight", "VScrollBar", lit)
	t.set_stylebox("grabber_pressed", "VScrollBar", lit)
	var scb := StyleBoxFlat.new()
	scb.bg_color = Color(0.20, 0.12, 0.04, 0.22)
	scb.set_corner_radius_all(6)
	for side in [SIDE_LEFT, SIDE_RIGHT]:
		scb.set_content_margin(side, 6)
	t.set_stylebox("scroll", "VScrollBar", scb)
	_theme = t
	return t

# what is dragged along a slider: a round brass stud
static func _knob(c: Color, edge: Color) -> ImageTexture:
	var im := Image.create(26, 26, false, Image.FORMAT_RGBA8)
	for y in 26:
		for x in 26:
			var r := Vector2(x - 12.5, y - 12.5).length()
			var q := c.lightened(clampf((12.5 - y) * 0.03, 0.0, 0.35)).lerp(edge, clampf(r - 9.5, 0.0, 1.0))
			im.set_pixel(x, y, Color(q, clampf(12.0 - r, 0.0, 1.0)))
	return ImageTexture.create_from_image(im)

static func parchment_box() -> StyleBoxTexture:
	return sb_tex("ui/parchment", 40, Vector4(34, 30, 34, 30))

static func gold_button(b: Button) -> void:
	b.set_meta("gold", true)
	b.add_theme_stylebox_override("normal", sb_tex("ui/btn_gold", 18, Vector4(22, 8, 22, 10)))
	b.add_theme_stylebox_override("hover", sb_tex("ui/btn_gold_hover", 18, Vector4(22, 8, 22, 10)))
	b.add_theme_stylebox_override("pressed", sb_tex("ui/btn_gold_pressed", 18, Vector4(22, 8, 22, 10)))
	b.add_theme_color_override("font_color", INK)
	b.add_theme_color_override("font_hover_color", Color(0.12, 0.07, 0.02))
	b.add_theme_color_override("font_pressed_color", INK)

static func label(text: String, size := 20, col := PALE, f := "AlegreyaSans-Medium") -> Label:
	var l := Label.new()
	l.text = Keys.word(text)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	if f != "AlegreyaSans-Medium":
		l.add_theme_font_override("font", font(f))
	return l

static func title(text: String, size := 34, col := GOLD) -> Label:
	var l := label(text, size, col, "Cinzel")
	l.add_theme_color_override("font_outline_color", Color(0.08, 0.05, 0.02, 0.85))
	# (dark letters on parchment want no dark edge: it only smudges them)
	l.add_theme_constant_override("outline_size", 6 if col.get_luminance() > 0.35 else 0)
	return l

static func ink(text: String, size := 20, f := "Alegreya") -> Label:
	var l := label(text, size, INK, f)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l

# Keeps a page on the screen: text beside a picture stays on one line, and a page that is too tall
# or too wide for the window is made smaller, so its buttons can always be reached.
static func keep_on_screen(holder: Control, center: Control, page: Control) -> void:
	# held loosely: this can still be waiting for its turn when the page has gone
	var h: WeakRef = weakref(holder)
	var c: WeakRef = weakref(center)
	var p: WeakRef = weakref(page)
	var fit := func(): _fit_page(h.get_ref(), c.get_ref(), p.get_ref())
	center.set_anchors_preset(Control.PRESET_TOP_LEFT)
	holder.resized.connect(fit, CONNECT_DEFERRED)
	page.minimum_size_changed.connect(fit, CONNECT_DEFERRED)
	fit.call_deferred()

static func _fit_page(holder, center, page) -> void:
	if holder == null or center == null or page == null or not holder.is_inside_tree():
		return
	_one_line(page)
	var room: Vector2 = holder.size
	var need: Vector2 = page.get_combined_minimum_size()
	if need.x < 1.0 or need.y < 1.0 or room.x < 1.0:
		return
	var k := minf(1.0, minf((room.x - 24.0) / need.x, (room.y - 24.0) / need.y))
	center.size = (room / k).max(need)
	center.scale = Vector2(k, k)
	center.position = (room - center.size * k) * 0.5

static func _one_line(n: Node) -> void:
	for c in n.get_children():
		if c is Label and n is HBoxContainer and c.autowrap_mode != TextServer.AUTOWRAP_OFF and c.custom_minimum_size.x < 1.0 and not (c.size_flags_horizontal & Control.SIZE_EXPAND):
			c.autowrap_mode = TextServer.AUTOWRAP_OFF
		_one_line(c)

static func button(text: String, cb: Callable, gold := false, min_w := 0) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	if gold:
		gold_button(b)
	if min_w > 0:
		b.custom_minimum_size.x = min_w
	b.pressed.connect(func(): Audio.sfx("click"); cb.call())
	b.mouse_entered.connect(func(): Audio.sfx("hover", 0.4))
	return b

static func icon(name: String, size := 28) -> TextureRect:
	var r := TextureRect.new()
	r.texture = Art.tex("ui/icon_" + name)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = Vector2(size, size)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

# clicks go straight through this and everything in it
static func see_through(c: Control) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for q in c.get_children():
		if q is Control:
			see_through(q)

static func sprite_rect(name: String, size: Vector2) -> TextureRect:
	var r := TextureRect.new()
	r.texture = Art.sprite(name)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = size
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

static func cost_row(cost: Dictionary, size := 20, col := PALE) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	for k in cost:
		if int(cost[k]) <= 0:
			continue
		h.add_child(icon(k, size + 4))
		var ok := int(G.state.get(k, 0)) >= int(cost[k])
		h.add_child(label(str(cost[k]), size, col if ok else RED, "AlegreyaSans-Bold"))
		var sp := Control.new()
		sp.custom_minimum_size.x = 6
		h.add_child(sp)
	return h
