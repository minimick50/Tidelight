extends Node
# Boots the game: title screen, cutscenes, settings, and the running chapter.

var game: Game
var gfx: Gfx
var title: Control
var ui_layer: CanvasLayer
var fade: ColorRect
var test_mode := ""

func _ready() -> void:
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
	apply_settings()
	gfx = Gfx.new()
	add_child(gfx)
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

func apply_settings() -> void:
	var fs: bool = G.settings.get("fullscreen", false)
	if test_mode == "" and DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fs else DisplayServer.WINDOW_MODE_MAXIMIZED)
	Audio.set_volumes(float(G.settings.music), float(G.settings.sfx))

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
	mk.call("Settings", func(): open_settings(null))
	mk.call("Quit", func(): get_tree().quit())
	var ver := UI.label("Chapters 1 to %d  (days 1-%d)" % [G.chapter(G.LAST_DAY), G.LAST_DAY], 16, Color(0.8, 0.8, 0.8))
	ver.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	ver.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	ver.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ver.position = Vector2(-20, -14)
	title.add_child(ver)
	Audio.play_music("title")
	await _fade(0.0, 1.0)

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
		if G.state.get("chapter_done", false):
			_chapter_done_note()
			return
		start_game(false)

func _start_loaded() -> void:
	if G.state.get("chapter_done", false):
		_chapter_done_note()
	else:
		start_game(false)

func _chapter_done_note() -> void:
	var ch := G.chapter(G.LAST_DAY)
	var v := _title_dialog("Chapter %d Complete" % ch, 560)
	v.add_child(UI.ink("You have kept the light through all %s nights so far. Chapter %d is still to come. You can go back to any save point, or start fresh." % [["twenty", "forty", "sixty", "eighty", "a hundred", "a hundred and twenty"][ch - 1], ch + 1], 20))
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_child(UI.button("Close", func(): v.get_meta("holder").queue_free(), true))
	v.add_child(h)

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
	start_game(false)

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
		h.add_child(UI.button("Load", func(): v.get_meta("holder").queue_free(); if G.load_save(f): _start_loaded()))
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
func start_game(_fresh: bool) -> void:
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
	_fade(0.0, 0.8)

func _cutscene(id: String, cb: Callable) -> void:
	var cs := Cutscene.new()
	ui_layer.add_child(cs)
	cs.play(id)
	await cs.done
	cb.call()

# ---------- settings ----------
func open_settings(_hud) -> void:
	var v := _title_dialog("Settings", 520)
	v.get_meta("holder").process_mode = Node.PROCESS_MODE_ALWAYS
	for k in ["music", "sfx"]:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 12)
		var l := UI.ink("Music" if k == "music" else "Sound effects", 21, "AlegreyaSans-Bold")
		l.custom_minimum_size.x = 170
		h.add_child(l)
		var s := HSlider.new()
		s.min_value = 0.0
		s.max_value = 1.0
		s.step = 0.05
		s.value = float(G.settings[k])
		s.custom_minimum_size.x = 240
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var key: String = k
		s.value_changed.connect(func(val): G.settings[key] = val; apply_settings())
		h.add_child(s)
		v.add_child(h)
	var fsb := CheckButton.new()
	fsb.text = "Full screen"
	fsb.button_pressed = bool(G.settings.fullscreen)
	fsb.add_theme_font_size_override("font_size", 21)
	fsb.toggled.connect(func(on): G.settings.fullscreen = on; apply_settings())
	v.add_child(fsb)
	var gh := HBoxContainer.new()
	gh.add_theme_constant_override("separation", 12)
	var gl := UI.ink("Graphics", 21, "AlegreyaSans-Bold")
	gl.custom_minimum_size.x = 170
	gh.add_child(gl)
	var gb := OptionButton.new()
	gb.focus_mode = Control.FOCUS_NONE
	gb.custom_minimum_size.x = 240
	for k in Gfx.NAMES:
		gb.add_item(Gfx.NAMES[k])
		gb.set_item_metadata(gb.item_count - 1, k)
		if k == str(G.settings.get("graphics", "auto")):
			gb.select(gb.item_count - 1)
	gb.item_selected.connect(func(i):
		G.settings["graphics"] = gb.get_item_metadata(i)
		if i == 0:
			G.settings["graphics_auto"] = 2
		gfx.choose())
	gh.add_child(gb)
	v.add_child(gh)
	var nh := HBoxContainer.new()
	nh.add_theme_constant_override("separation", 12)
	var nl := UI.ink("Nights", 21, "AlegreyaSans-Bold")
	nl.custom_minimum_size.x = 170
	nh.add_child(nl)
	var nb := OptionButton.new()
	nb.focus_mode = Control.FOCUS_NONE
	nb.custom_minimum_size.x = 240
	nb.tooltip_text = "Gentle: fewer and weaker creatures. Fierce: more of them, and tougher.\nCounts from the next night. You can change it whenever you like."
	for k in G.NIGHT_LEVELS:
		nb.add_item(G.NIGHT_LEVELS[k].name)
		nb.set_item_metadata(nb.item_count - 1, k)
		if k == str(G.settings.get("nights", "normal")):
			nb.select(nb.item_count - 1)
	nb.item_selected.connect(func(i):
		G.settings["nights"] = nb.get_item_metadata(i)
		if game and is_instance_valid(game) and game.hud and game.dir.phase == "day":
			game.hud.refresh_preview())
	nh.add_child(nb)
	v.add_child(nh)
	v.add_child(UI.ink("Controls: left-click to select and build. Right-drag or WASD to move the camera, mouse wheel to zoom. Space changes night speed. F aims a signal flare at night. On an island: click or WASD to walk, E to use things, hold Q or the right mouse button to raise the lantern. Esc opens the menu. F12 saves a screenshot.", 17))
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(UI.button("Done", func(): G.save_settings(); get_tree().paused = false; v.get_meta("holder").queue_free(), true))
	v.add_child(hb)
