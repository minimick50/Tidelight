extends Node
# Boots the game: title screen, cutscenes, settings, and the running chapter.

var game: Game
var gfx: Gfx
var title: Control
var ui_layer: CanvasLayer
var pad: Pad
var fade: ColorRect
var test_mode := ""

func _ready() -> void:
	OldCards.mend()
	_meet_the_deck()
	process_mode = Node.PROCESS_MODE_ALWAYS
	ui_layer = CanvasLayer.new()
	ui_layer.layer = 20
	add_child(ui_layer)
	fade = ColorRect.new()
	fade.color = Color.BLACK
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fl := CanvasLayer.new()
	fl.layer = 50
	add_child(fl)
	fl.add_child(fade)
	apply_screen()
	apply_size()
	apply_sound()
	gfx = Gfx.new()
	add_child(gfx)
	pad = Pad.new()
	add_child(pad)
	pad.setup(self)
	apply_speed()
	var args := OS.get_cmdline_user_args()
	for a in args:
		if a.begins_with("--test"):
			test_mode = a
	if test_mode != "":
		# the tests are not part of the game players get; tools/release.sh puts them in a pack beside its trial copy
		if not ResourceLoader.exists("res://scripts/test/tester.gd"):
			ProjectSettings.load_resource_pack(OS.get_executable_path().get_base_dir() + "/Tidelight_tests.pck")
		var tester = load("res://scripts/test/tester.gd").new()
		add_child(tester)
		tester.run(self, test_mode)
		return
	show_title()

# the first time on a Steam Deck: the whole screen, writing that can be read on a small one, and the picture one step down to begin with.
# (It climbs again by itself if there is time to spare.) From then on it is as somebody leaves it in Settings
func _meet_the_deck() -> void:
	if not Pad.deck() or bool(G.settings.get("deck", false)):
		return
	G.settings["deck"] = true
	G.settings.fullscreen = true
	if str(G.settings.text) == "normal":
		G.settings.text = "larger"
	if not G.settings.has("graphics"):
		G.settings["graphics_auto"] = 1
	G.save_settings()

func apply_screen() -> void:
	if test_mode == "" and DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if bool(G.settings.fullscreen) else DisplayServer.WINDOW_MODE_MAXIMIZED)

func apply_size() -> void:
	get_window().content_scale_factor = SIZES[_size()][1]

func apply_sound() -> void:
	Audio.set_volumes(float(G.settings.music), float(G.settings.sfx))

func apply_speed() -> void:
	var had := get_node_or_null("speed")
	if bool(G.settings.speed) and had == null:
		had = Speed.new()
		had.name = "speed"
		add_child(had)
	elif not bool(G.settings.speed) and had:
		had.name = "gone"
		had.queue_free()

# how big the writing is, and everything it stands on
const SIZES := {"normal": ["Normal", 1.0], "large": ["Large", 1.15], "larger": ["Larger", 1.3]}
func _size() -> String:
	return str(G.settings.text) if SIZES.has(str(G.settings.text)) else "normal"

# Esc closes whatever page is open, if it has a button that does no more than that; F11 is full screen
const WAYS_OUT := ["Close", "Back", "Cancel", "Done", "Resume", "Good", "Good day", "Goodbye, Wen", "Not today", "Not yet", "Go back", "Understood", "Keep exploring", "Thank you"]
func _input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed and not e.echo):
		return
	if asking != "":
		_give_key(e.keycode)
		get_viewport().set_input_as_handled()
	elif e.keycode == KEY_F11:
		G.settings.fullscreen = not bool(G.settings.fullscreen)
		apply_screen()
		G.save_settings()
		get_viewport().set_input_as_handled()
	elif e.keycode == KEY_ESCAPE:
		var b := _way_out()
		if b:
			b.pressed.emit()
			get_viewport().set_input_as_handled()

func _way_out() -> Button:
	for l in [ui_layer, game.hud.dialog_layer if game and is_instance_valid(game) and game.hud else null]:
		if l == null:
			continue
		for i in range(l.get_child_count() - 1, -1, -1):
			var page: Node = l.get_child(i)
			if page == title or page.is_queued_for_deletion():
				continue
			for b: Button in page.find_children("*", "Button", true, false):
				if b.text in WAYS_OUT and b.is_visible_in_tree() and not b.disabled:
					return b
			return null
	return null

func _fade(to: float, dur := 0.5) -> void:
	var tw := create_tween()
	tw.tween_property(fade, "color:a", to, dur)
	await tw.finished

# ---------- title ----------
func show_title() -> void:
	Audio.ambient_off()
	if game:
		game.queue_free()
		game = null
	Engine.time_scale = 1.0
	get_tree().paused = false
	for c in ui_layer.get_children():
		c.queue_free()
	title = Control.new()
	title.set_anchors_preset(Control.PRESET_FULL_RECT)
	title.theme = UI.theme()
	ui_layer.add_child(title)
	var bg := TextureRect.new()
	bg.texture = Art.scene("island_sunset")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	title.add_child(bg)
	bg.set_meta("pan", true)
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	var gr := Gradient.new()
	gr.set_color(0, Color(0.02, 0.05, 0.08, 0.75))
	gr.set_color(1, Color(0.02, 0.05, 0.08, 0.0))
	g.gradient = gr
	g.fill_from = Vector2(0, 0)
	g.fill_to = Vector2(0.62, 0)
	shade.texture = g
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	title.add_child(shade)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	col.position.x = 90
	col.custom_minimum_size.x = 520
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 14)
	title.add_child(col)
	var logo := TextureRect.new()
	logo.texture = Art.tex("ui/logo")
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	logo.custom_minimum_size = Vector2(520, 250)
	col.add_child(logo)
	var tag := UI.label("Protect a tiny lighthouse from the sea.", 24, Color(0.95, 0.9, 0.8), "Alegreya")
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(tag)
	var sp := Control.new()
	sp.custom_minimum_size.y = 20
	col.add_child(sp)
	var has_save := G.latest_save() != ""
	var mk := func(text: String, cb: Callable, gold := false):
		var b := UI.button(text, cb, gold)
		b.custom_minimum_size = Vector2(340, 54)
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		b.add_theme_font_size_override("font_size", 23)
		col.add_child(b)
		return b
	if has_save:
		mk.call("Continue", func(): _continue(), true)
	mk.call("New Game", func(): _new_game(has_save), not has_save)
	if has_save:
		mk.call("Save Points", func(): _title_saves())
	mk.call("How to Play", func(): open_howto())
	mk.call("Settings", func(): open_settings())
	mk.call("Quit", func(): get_tree().quit())
	var ver := UI.label("Six chapters, %d days, and the Long Watch" % G.LAST_DAY, 16, Color(0.8, 0.8, 0.8))
	ver.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	ver.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	ver.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ver.offset_left = -22
	ver.offset_right = -22
	ver.offset_top = -12
	ver.offset_bottom = -12
	title.add_child(ver)
	# a low window, or big writing: everything in the column is a little smaller
	var fit := func():
		var k := clampf(title.size.y / 830.0, 0.55, 1.0)
		col.add_theme_constant_override("separation", int(14 * k))
		logo.custom_minimum_size.y = 250 * k
		sp.custom_minimum_size.y = 20 * k
		for b in col.get_children():
			if b is Button:
				b.custom_minimum_size.y = 54 * k
	title.resized.connect(fit)
	fit.call_deferred()
	Audio.play_music("title")
	await _fade(0.0, 1.0)
	if not G.packs_missing.is_empty():
		var v := _title_dialog("Part of the Game Is Missing", 620)
		v.add_child(UI.ink("There should be five .pck files in the folder with %s, and this one is not there, or is damaged: %s.\n\nUnzip the whole folder again, somewhere new, and start the game from there. Your saved games are kept somewhere else and are safe." % [OS.get_executable_path().get_file(), ", ".join(G.packs_missing)], 20))

func _process(_delta: float) -> void:
	if title and is_instance_valid(title):
		for c in title.get_children():
			if c.has_meta("pan"):
				var tt := Time.get_ticks_msec() * 0.001
				var sc := 1.08 + sin(tt * 0.05) * 0.03
				c.size = title.size * sc
				c.position = (title.size - c.size) * 0.5 + Vector2(sin(tt * 0.07) * 18.0, cos(tt * 0.05) * 10.0)

func _continue() -> void:
	var f := G.latest_save()
	if f != "" and G.load_save(f):
		start_game()

func _new_game(confirm: bool) -> void:
	if confirm:
		var v := _title_dialog("New Game", 520)
		v.add_child(UI.ink("Start a new game from day 1? Your old mornings stay on the Save Points list until the new game makes its own.", 20))
		var h := HBoxContainer.new()
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_theme_constant_override("separation", 14)
		h.add_child(UI.button("Cancel", func(): v.get_meta("holder").queue_free()))
		h.add_child(UI.button("Start", func(): v.get_meta("holder").queue_free(); _begin_new(), true))
		v.add_child(h)
	else:
		_begin_new()

func _begin_new() -> void:
	G.start_new()
	await _fade(1.0, 0.6)
	for c in ui_layer.get_children():
		c.queue_free()
	title = null
	fade.color.a = 0.0
	var cs := Cutscene.new()
	ui_layer.add_child(cs)
	cs.play("intro")
	await cs.done
	G.save_point("chapter")
	start_game()

func _title_saves() -> void:
	var v := _title_dialog("Save Points", 560)
	for s in G.list_saves():
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 12)
		var l := UI.ink(G.save_name(s), 22, "AlegreyaSans-Bold")
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		h.add_child(UI.ink(s.at.replace("T", "  "), 15))
		var f: String = s.file
		h.add_child(UI.button("Load", func(): v.get_meta("holder").queue_free(); if G.load_save(f): start_game()))
		v.add_child(h)
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(UI.button("Back", func(): v.get_meta("holder").queue_free()))
	v.add_child(hb)

func _title_dialog(t: String, w: int) -> VBoxContainer:
	var holder := Control.new()
	holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.theme = UI.theme()
	ui_layer.add_child(holder)
	var d := ColorRect.new()
	d.color = Color(0, 0.02, 0.04, 0.6)
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.add_child(d)
	var c := CenterContainer.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.add_child(c)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UI.parchment_box())
	p.custom_minimum_size.x = w
	c.add_child(p)
	UI.keep_on_screen(holder, c, p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	p.add_child(v)
	var em := TextureRect.new()
	em.texture = Art.tex("ui/emblem_top")
	em.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	em.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	em.custom_minimum_size = Vector2(0, 46)
	v.add_child(em)
	var tl := UI.title(t, 32, Color(0.35, 0.2, 0.06))
	tl.add_theme_constant_override("outline_size", 0)
	tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(tl)
	v.set_meta("holder", holder)
	return v

# ---------- game ----------
var starting := false
func start_game() -> void:
	if starting:
		return      # a second click on the same button
	starting = true
	Audio.ambient_off()
	await _fade(1.0, 0.4)
	for c in ui_layer.get_children():
		c.queue_free()
	title = null
	if game:
		game.queue_free()
		game = null
		await get_tree().process_frame
	Engine.time_scale = 1.0
	get_tree().paused = false
	game = Game.new()
	game.process_mode = Node.PROCESS_MODE_PAUSABLE
	game.quit_to_title.connect(func(): await _fade(1.0, 0.6); show_title())
	game.play_cutscene.connect(_cutscene)
	add_child(game)
	await get_tree().process_frame
	starting = false
	_fade(0.0, 0.8)

func _cutscene(id: String, cb: Callable) -> void:
	var cs := Cutscene.new()
	ui_layer.add_child(cs)
	cs.play(id)
	await cs.done
	cb.call()

# ---------- settings ----------
func open_howto() -> void:
	var v := _title_dialog("How to Play", 1190)
	HowTo.fill(v)
	_done_with(v)

# ---------- keys ----------
var asking := ""                 # the thing that is being given another key just now
var key_btns := {}
func open_keys() -> void:
	var v := _title_dialog("Keys and Controller", 1060)
	asking = ""
	key_btns = {}
	v.add_child(UI.ink("Click a key, and then press the one you would like instead. If something else had that one, the two change places.", 19))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 34)
	v.add_child(h)
	var cols: Array = []
	for i in 2:
		var c := VBoxContainer.new()
		c.add_theme_constant_override("separation", 4)
		h.add_child(c)
		cols.append(c)
	for part in Keys.GROUPS:
		var c: VBoxContainer = cols[0 if part in ["Moving about", "At the lighthouse"] else 1]
		c.add_child(HowTo.head(part))
		for a in Keys.GROUPS[part]:
			var row := HBoxContainer.new()
			var l := UI.ink(Keys.ACTIONS[a][0], 19, "AlegreyaSans-Medium")
			l.custom_minimum_size.x = 176
			l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			row.add_child(l)
			var id: String = a
			key_btns[a] = UI.button("", func(): _ask_key(id), false, 112)
			row.add_child(key_btns[a])
			c.add_child(row)
	var again := UI.button("As they were at first", func(): Keys.start_over(); asking = ""; _name_keys())
	cols[0].add_child(again)
	var p := VBoxContainer.new()
	p.add_theme_constant_override("separation", 5)
	h.add_child(p)
	p.add_child(HowTo.head("A controller"))
	for q in Pad.SAYS:
		var row := HBoxContainer.new()
		row.add_child(HowTo.cap(Pad.tell(q[0]), 128.0))
		var l := UI.ink(q[1], 17, "AlegreyaSans-Medium")
		l.custom_minimum_size.x = 226
		row.add_child(l)
		p.add_child(row)
	_name_keys()
	_done_with(v)

func _ask_key(a: String) -> void:
	asking = a
	_name_keys()

func _give_key(k: Key) -> void:
	if k == KEY_ESCAPE or Keys.give(asking, k):
		asking = ""
		Audio.sfx("click")
	else:
		Audio.sfx("miss")
	_name_keys()

# everything that says which key it is
func _name_keys() -> void:
	for a in key_btns:
		if is_instance_valid(key_btns[a]):
			key_btns[a].text = "press one" if a == asking else Keys.on_board(a)
	for l in get_tree().get_nodes_in_group("keys"):
		l.text = Keys.say(l.get_meta("says_pad" if Pad.last and l.has_meta("says_pad") else "says"))
	if game and is_instance_valid(game) and game.hud and game.dir.phase == "night":
		game.hud.refresh_night()

# the button at the bottom of a page that may have been opened from the menu: the game goes on when it is closed
func _done_with(v: VBoxContainer) -> void:
	v.get_meta("holder").process_mode = Node.PROCESS_MODE_ALWAYS
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(UI.button("Done", func(): asking = ""; G.save_settings(); get_tree().paused = false; v.get_meta("holder").queue_free(), true, 160))
	v.add_child(hb)

# one line of the settings: what it is, and then whatever changes it
func _setting(v: VBoxContainer, what: String, c: Control) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	var l := UI.ink(what, 21, "AlegreyaSans-Bold")
	l.custom_minimum_size.x = 190
	h.add_child(l)
	c.custom_minimum_size.x = 250
	h.add_child(c)
	v.add_child(h)

# a list to choose from: names by key, which one it is now, and what happens when another is picked
func _choices(names: Dictionary, now: String, picked: Callable) -> OptionButton:
	var b := OptionButton.new()
	b.focus_mode = Control.FOCUS_NONE
	for k in names:
		b.add_item(names[k])
		b.set_item_metadata(b.item_count - 1, k)
		if k == now:
			b.select(b.item_count - 1)
	b.item_selected.connect(func(i): picked.call(b.get_item_metadata(i)))
	return b

func open_settings() -> void:
	var v := _title_dialog("Settings", 540)
	for k in ["music", "sfx", "shake"]:
		var s := HSlider.new()
		s.min_value = 0.0
		s.max_value = 1.0
		s.step = 0.05
		s.value = float(G.settings[k])
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var key: String = k
		s.value_changed.connect(func(val): G.settings[key] = val; apply_sound())
		if k == "shake":
			s.tooltip_text = "How much the picture shakes when something heavy lands, and how bright lightning is."
		_setting(v, {"music": "Music", "sfx": "Sound effects", "shake": "Shaking and flashes"}[k], s)
	_setting(v, "Size of the writing", _choices({"normal": SIZES.normal[0], "large": SIZES.large[0], "larger": SIZES.larger[0]}, _size(), func(k):
		G.settings.text = k
		apply_size()))
	_setting(v, "Graphics", _choices(Gfx.NAMES, str(G.settings.get("graphics", "auto")), func(k):
		G.settings["graphics"] = k
		if k == "auto":
			G.settings["graphics_auto"] = 2
		gfx.choose()))
	var levels := {}
	for k in G.NIGHT_LEVELS:
		levels[k] = G.NIGHT_LEVELS[k].name
	var nb := _choices(levels, str(G.settings.nights), func(k):
		G.settings["nights"] = k
		if game and is_instance_valid(game) and game.hud and game.dir.phase == "day":
			game.hud.refresh_preview())
	nb.tooltip_text = "Gentle: fewer and weaker creatures. Fierce: more of them, and tougher.\nCounts from the next night. You can change it whenever you like."
	_setting(v, "Nights", nb)
	_setting(v, "Controls", UI.button("Keys and controller", func(): v.get_meta("holder").queue_free(); open_keys()))
	_setting(v, "Rumble", _choices({"yes": "On", "no": "Off"}, "yes" if bool(G.settings.rumble) else "no", func(k):
		G.settings.rumble = k == "yes"
		Pad.rumble(0.5, 0.5, 0.25)))
	_setting(v, "Screen", _choices({"window": "In a window", "full": "Full screen (F11)"}, "full" if bool(G.settings.fullscreen) else "window", func(k):
		G.settings.fullscreen = k == "full"
		apply_screen()))
	var sb := _choices({"no": "Hidden", "yes": "Shown"}, "yes" if bool(G.settings.speed) else "no", func(k):
		G.settings.speed = k == "yes"
		apply_speed())
	sb.tooltip_text = "How many pictures a second the game is drawing, in the bottom left corner. Only on this screen: it is not kept or sent anywhere."
	_setting(v, "Speed counter", sb)
	_done_with(v)
