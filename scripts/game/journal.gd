class_name Journal
extends Control
# The Keeper's Journal: a parchment book with ribbon tabs and two pages open at a time. Time stands
# still while it is open: at home, in the middle of a night and out on a trip.
#
# To add a section: one line in sections(), or Journal.add_section({...}) from any other file, and
# a function that returns its pages. A page is a Callable that is handed an empty page and fills it
# with put_title(), put_text(), put_hand(), put_pic() and the rest, inside an area TEXT wide and
# high. The book does everything else: the ribbon, the page numbers, turning, keys and the mark for
# something new.
#
# Everything here is drawn by code: the paper and leather are small shaders, the icons and pictures
# are line drawings in ART, and the handwriting is a set of pen strokes (see Pen).

const PAGE := Vector2(616, 728)
const TEXT := Vector2(532, 640)
const COVER := Vector2(24, 22)
const BOOK := Vector2(1280, 772)
const RIBBON := Vector2(168, 54)
const TURN_TIME := 0.5

const BROWN := Color(0.36, 0.22, 0.10)
const FAINT := Color(0.36, 0.24, 0.13, 0.72)
const RUST := Color(0.58, 0.20, 0.10)
const NIGHT_INK := Color(0.13, 0.17, 0.27)

# ---------- the sections ----------
# id, title and icon (a name in ART, or a texture) make the ribbon, build is handed the journal and
# returns the pages. col is the colour of the ribbon. new is optional: how many things in it have not
# been read yet, for the mark on the ribbon and on the button at home.
static var added: Array = []

static func sections() -> Array:
	return [
		{"id": "notes", "title": "Notes", "icon": "notes", "col": Color(0.70, 0.49, 0.17), "build": func(b: Journal): return b._notes(), "new": new_notes},
		{"id": "relics", "title": "Relics", "icon": "relics", "col": Color(0.16, 0.47, 0.46), "build": func(b: Journal): return b._relics()},
		{"id": "works", "title": "Defences", "icon": "harpoon", "col": Color(0.50, 0.37, 0.16), "build": func(_b: Journal): return Armoury.pages()},
		{"id": "creatures", "title": "Creatures", "icon": "beasts", "col": Color(0.35, 0.28, 0.40), "build": func(b: Journal): return b._creatures()},
		{"id": "pets", "title": "Pets & Fish", "icon": "pets", "col": Color(0.69, 0.35, 0.27), "build": func(b: Journal): return b._pets()},
		{"id": "people", "title": "People", "icon": "people", "col": Color(0.60, 0.42, 0.24), "build": func(b: Journal): return b._people()},
		{"id": "sketches", "title": "Sketches", "icon": "sketch", "col": Color(0.62, 0.38, 0.30), "build": func(b: Journal): return b._sketches()},
		{"id": "islands", "title": "Islands", "icon": "isles", "col": Color(0.25, 0.47, 0.33), "build": func(b: Journal): return b._islands()},
		{"id": "nights", "title": "Nights", "icon": "nights", "col": Color(0.21, 0.32, 0.47), "build": func(b: Journal): return b._nights()},
		{"id": "asks", "title": "Requests", "icon": "asks", "col": Color(0.52, 0.22, 0.19), "build": func(b: Journal): return b._asks()},
		{"id": "feats", "title": "Feats", "icon": "feats", "col": Color(0.58, 0.44, 0.12), "build": func(_b: Journal): return Feats.pages()},
	] + added

# ---------- opening it from outside ----------
static var last_section := ""

# Opens the book at a section, or where it was left. Returns null when there is no opening it just
# now: another page is in the way, or the morning has not got going yet.
static func open(g, section := "") -> Journal:
	if g == null or not can_open(g):
		return null
	var j := Journal.new()
	j.game = g
	j.start_at = section
	g.hud.dialog_layer.add_child(j)
	return j

# out on a trip: straight to the map of the island she is on
static var isle_now := ""
static func open_isle(g, lid: String) -> void:
	isle_now = lid
	open(g, "islands")
	isle_now = ""

static func can_open(g) -> bool:
	if g.hud.has_dialog():
		return false
	if g.hud.exploring:
		for c in g.get_children():
			if c is Expedition:
				return c.live and not c.paused()
		return false
	return not g.busy or (g.dir.phase == "day" and g.requests.settled())

# how many things in the book have not been read yet
static func unread() -> int:
	var n := 0
	for s in sections():
		if s.has("new"):
			n += int(s.new.call())
	return n

# a note from an island, or a letter from the tide
static func note_info(id: String) -> Dictionary:
	return Places.note(id) if Levels.NOTES.has(id) or Places.NOTES.has(id) else Flotsam.letter(id)

static func place_name(lid: String) -> String:
	return "Letters from the Tide" if lid == "tide" else str(Levels.DEFS[lid].name)

static func new_notes() -> int:
	var n := 0
	for id in G.state.get("journal", []):
		if not note_info(id).is_empty() and not id in G.state.get("read_notes", []):
			n += 1
	return n

# Put on the shelf once for each game. From there it hears the J key, at home and on trips, and
# keeps two tallies as the game goes on: what was sent back to the sea, by kind, and how each night
# went. A calm night needs no entry: its line in the book says all there is to say.
static func keep(g) -> void:
	var s := Shelf.new()
	s.game = g
	g.add_child(s)

class Shelf extends Node:
	var game

	func _ready() -> void:
		game.dir.killed.connect(func(e): Journal.tally(str(e.kind)))
		game.dir.night_won.connect(func(): Journal.log_night(game.dir))

	func _unhandled_input(e: InputEvent) -> void:
		if e is InputEventKey and e.pressed and not e.echo and Keys.hit(e, "journal") and (game.hud.exploring or not game.busy):
			if Journal.open(game) != null:
				get_viewport().set_input_as_handled()

static func tally(kind: String) -> void:
	var t: Dictionary = G.state.sent_back
	t[kind] = int(t.get(kind, 0)) + 1

static func log_night(dir: Director) -> void:
	var st: Dictionary = dir.stats
	var best := ""
	var dmg: Dictionary = st.get("dmg", {})
	Armoury.count(dir)
	for k in G.TOWERS.keys() + ["beam"]:
		if float(dmg.get(k, 0.0)) > float(dmg.get(best, 0.0)):
			best = k
	var log: Array = G.state.night_log
	for i in range(log.size() - 1, -1, -1):
		if int(log[i].d) >= dir.day:
			log.remove_at(i)
	log.append({"d": dir.day, "lost": int(st.get("light_lost", 0)), "past": int(st.get("leaked", 0)),
		"sent": int(st.get("kills", 0)), "best": best})

# the Journal button on the action bar: a small book, and a brass count when something is new
static func dress(b: Button) -> void:
	b.icon = art("book", 96.0)
	b.add_theme_constant_override("icon_max_width", 30)
	var n := unread()
	if n <= 0:
		return
	var m := Mark.new()
	m.text = str(n)
	m.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	m.position = Vector2(-22, -10)
	m.size = Vector2(32, 32)
	b.add_child(m)
	b.tooltip_text += "\n%s" % ("One thing in it you have not read yet." if n == 1 else "%d things in it you have not read yet." % n)

# ---------- the book itself ----------
var game
var start_at := ""
var table: Control               # what the book lies on: it is this that is made smaller when there is no room for it
var stage: Control
var left_page: Control
var right_page: Control
var under: Control
var ribbons: Array = []
var corner_l: Button
var corner_r: Button
var hint: Label
var pages: Array = []            # every page of the book: {sec, build}
var firsts := {}                 # section id -> the page it starts on
var spread := 0
var turning: Tween
var leaf: Leaf
var closing := false
var was_paused := false
var just_read: Array = []        # notes on show now, marked as read once they are turned away

static var px := 1.0             # screen pixels per unit of the layout, so drawings are sharp

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	process_mode = Node.PROCESS_MODE_ALWAYS
	was_paused = get_tree().paused
	get_tree().paused = true
	if game is Node:
		game.process_mode = Node.PROCESS_MODE_PAUSABLE
	px = clampf(get_viewport().get_screen_transform().get_scale().x, 1.0, 3.0)
	var dim := ColorRect.new()
	dim.color = Color(0.01, 0.03, 0.05, 0.62)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	table = Control.new()
	table.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(table)
	stage = Control.new()
	stage.size = BOOK
	stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	table.add_child(stage)
	_cover()
	_list_pages()
	_ribbons()
	under = _paper_edges()
	stage.add_child(under)
	corner_l = _corner_button(true)
	corner_r = _corner_button(false)
	_layout()
	resized.connect(_layout)
	var want := start_at if firsts.has(start_at) else (last_section if firsts.has(last_section) else "notes")
	spread = _spread_to_open(want)
	_show_spread()
	Audio.sfx("page")
	stage.modulate.a = 0.0
	stage.pivot_offset = BOOK * 0.5
	stage.scale = Vector2(0.94, 0.94)
	var tw := _anim().set_parallel()
	tw.tween_property(stage, "modulate:a", 1.0, 0.16)
	tw.tween_property(stage, "scale", Vector2.ONE, 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _exit_tree() -> void:
	get_tree().paused = was_paused

func close() -> void:
	if closing:
		return
	closing = true
	_mark_read()
	Audio.sfx("page", 0.7)
	var tw := _anim().set_parallel()
	tw.tween_property(self, "modulate:a", 0.0, 0.13)
	tw.tween_property(stage, "scale", Vector2(0.96, 0.96), 0.13)
	tw.chain().tween_callback(_gone)

# the night can be running at double speed underneath; the book never does
func _anim() -> Tween:
	return create_tween().set_ignore_time_scale(true)

func _gone() -> void:
	queue_free()
	# the button at home shows how much is left to read
	if game is Game and game.dir.phase == "day" and not game.hud.exploring:
		game._update_actions()

func _layout() -> void:
	# with the writing set large the screen has less room on it than the book is big
	var whole := Vector2(BOOK.x + RIBBON.x - 34.0, BOOK.y + 40.0)
	var k := minf(1.0, minf(size.x / (whole.x + 16.0), size.y / (whole.y + 16.0)))
	table.scale = Vector2(k, k)
	stage.position = ((size / k - whole) * 0.5).floor()

func _input(e: InputEvent) -> void:
	if closing:
		get_viewport().set_input_as_handled()
		return
	if e is InputEventKey and e.pressed:
		if e.keycode == KEY_ESCAPE or Keys.hit(e, "journal"):
			if not e.echo:
				close()
		elif Keys.hit(e, "right") or e.keycode in [KEY_PAGEDOWN, KEY_SPACE]:
			turn(1)
		elif Keys.hit(e, "left") or e.keycode == KEY_PAGEUP:
			turn(-1)
		elif e.keycode == KEY_HOME:
			go_to(0)
		elif e.keycode >= KEY_1 and e.keycode < KEY_1 + mini(9, ribbons.size()):
			go_to_section(str(ribbons[e.keycode - KEY_1].sec.id))
		elif e.keycode in [KEY_F11, KEY_F12]:
			return
		get_viewport().set_input_as_handled()
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			turn(1)
			get_viewport().set_input_as_handled()
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP:
			turn(-1)
			get_viewport().set_input_as_handled()
		elif e.button_index == MOUSE_BUTTON_LEFT and leaf != null:
			# the corners hide while a page is turning: a click there still turns the next one
			for c in [[corner_l, -1], [corner_r, 1]]:
				if (c[0].get_global_transform() * Rect2(Vector2.ZERO, c[0].size)).has_point(e.position):
					turn(c[1])
					get_viewport().set_input_as_handled()
					return

# ---------- pages ----------
# every section starts on a left-hand page
func _list_pages() -> void:
	pages.clear()
	firsts.clear()
	for s in sections():
		if pages.size() % 2 == 1:
			pages.append({"sec": pages[-1].sec, "build": _blank})
		firsts[s.id] = pages.size()
		for b in s.build.call(self):
			# a page is a Callable, or {build, notes} when it shows notes that count as read once seen
			var pg: Dictionary = b if b is Dictionary else {"build": b}
			pg["sec"] = s
			pages.append(pg)
	if pages.size() % 2 == 1:
		pages.append({"sec": pages[-1].sec, "build": _blank})

func _blank(_page: Control) -> void:
	pass

func _spread_to_open(section: String) -> int:
	var at: int = firsts[section] / 2
	if section == "notes":
		# straight to the first thing that has not been read
		for i in range(firsts.notes, pages.size()):
			if pages[i].sec.id != "notes":
				break
			for id in pages[i].get("notes", []):
				if id in G.state.journal and not id in G.state.read_notes:
					return i / 2
	elif section == "islands" and isle_now != "":
		return (at * 2 + 1 + Levels.known().find(isle_now) + (firsts.islands % 2)) / 2
	elif section == "nights":
		for i in range(firsts.nights, pages.size()):
			var days: Array = pages[i].get("days", [])
			if not days.is_empty() and int(G.state.day) >= int(days[0]) and int(G.state.day) <= int(days[1]):
				return i / 2
	return at

func section_now() -> String:
	return str(pages[spread * 2].sec.id)

func spreads() -> int:
	return pages.size() / 2

func turn(by: int) -> void:
	go_to(clampi(spread + by, 0, spreads() - 1))

func go_to_section(id: String) -> void:
	if firsts.has(id):
		go_to(_spread_to_open(id))

func _page(i: int) -> Control:
	var p := Control.new()
	p.size = PAGE
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var left := i % 2 == 0
	var bg := ColorRect.new()
	bg.size = PAGE
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.material = paper_mat(-1.0 if left else 1.0, float(i % 23))
	p.add_child(bg)
	var c := Control.new()
	c.name = "Text"
	c.position = Vector2(38, 40) if left else Vector2(46, 40)
	c.size = TEXT
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.set_meta("boxes", [])
	p.add_child(c)
	pages[i].build.call(c)
	var no := UI.label(str(i + 1), 17, FAINT, "Alegreya")
	no.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
	no.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	no.position = Vector2(PAGE.x * 0.5 - 40, PAGE.y - 42)
	no.size = Vector2(80, 24)
	p.add_child(no)
	return p

func _set_page(left: bool, p: Control) -> void:
	p.position = COVER + Vector2(0.0 if left else PAGE.x, 0.0)
	if p.get_parent():
		p.reparent(stage, false)
	else:
		stage.add_child(p)
	stage.move_child(p, under.get_index() + 1)
	if left:
		left_page = p
	else:
		right_page = p

func _show_spread() -> void:
	for p in [left_page, right_page]:
		if p != null and is_instance_valid(p):
			p.queue_free()
	_set_page(true, _page(spread * 2))
	_set_page(false, _page(spread * 2 + 1))
	_after_turn()

func _after_turn() -> void:
	last_section = section_now()
	just_read = []
	for i in [spread * 2, spread * 2 + 1]:
		just_read += pages[i].get("notes", [])
	for r in ribbons:
		r.active = r.sec.id == last_section
		r.fresh = int(r.sec.new.call()) if r.sec.has("new") else 0
		r.queue_redraw()
	corner_l.visible = spread > 0
	corner_r.visible = spread < spreads() - 1

func _mark_read() -> void:
	for id in just_read:
		if id in G.state.journal and not id in G.state.read_notes:
			G.state.read_notes.append(id)
	just_read = []

# The leaf that turns is drawn from pictures of its two sides, bent as it comes over. The pages
# underneath are already the right ones.
func go_to(to: int) -> void:
	if closing or to == spread:
		return
	_end_turn()
	_mark_read()
	var fwd := to > spread
	var front := right_page if fwd else _page(to * 2 + 1)
	var back := _page(to * 2) if fwd else left_page
	leaf = Leaf.new()
	leaf.position = COVER + Vector2(PAGE.x, 0)
	leaf.size = PAGE
	leaf.front = _picture_of(front)
	leaf.back = _picture_of(back)
	leaf.t = 0.0 if fwd else 1.0
	leaf.set_meta("stays", back if fwd else front)
	leaf.set_meta("fwd", fwd)
	stage.add_child(leaf)
	stage.move_child(leaf, corner_l.get_index())
	spread = to
	_set_page(not fwd, _page(to * 2 + 1) if fwd else _page(to * 2))
	corner_l.visible = false
	corner_r.visible = false
	Audio.sfx("page")
	turning = _anim()
	turning.tween_property(leaf, "t", 1.0 if fwd else 0.0, TURN_TIME).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	turning.tween_callback(_end_turn)
	for r in ribbons:
		r.active = r.sec.id == section_now()
		r.queue_redraw()

func _end_turn() -> void:
	if leaf == null:
		return
	if turning:
		turning.kill()
		turning = null
	var fwd: bool = leaf.get_meta("fwd")
	var stays: Control = leaf.get_meta("stays")
	var gone := left_page if fwd else right_page
	_set_page(fwd, stays)
	gone.queue_free()
	leaf.queue_free()
	leaf = null
	_after_turn()

# a page rendered on its own, for the leaf
func _picture_of(p: Control) -> ViewportTexture:
	var sv := SubViewport.new()
	sv.disable_3d = true
	sv.transparent_bg = true
	sv.size = Vector2i(PAGE * px)
	sv.size_2d_override = Vector2i(PAGE)
	sv.size_2d_override_stretch = true
	sv.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	leaf.add_child(sv)
	p.position = Vector2.ZERO
	if p.get_parent():
		p.reparent(sv, false)
	else:
		sv.add_child(p)
	return sv.get_texture()

# ---------- the cover, the edges of the pages, ribbons and corners ----------
func _cover() -> void:
	var sh := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.03, 0.05, 0.06)
	sb.set_corner_radius_all(16)
	sb.shadow_color = Color(0, 0, 0, 0.55)
	sb.shadow_size = 34
	sb.shadow_offset = Vector2(0, 12)
	sh.add_theme_stylebox_override("panel", sb)
	sh.size = BOOK
	sh.mouse_filter = Control.MOUSE_FILTER_STOP
	stage.add_child(sh)
	var c := ColorRect.new()
	c.size = BOOK
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = _mat("leather", LEATHER, {"size": BOOK})
	stage.add_child(c)
	for i in 4:
		var t := TextureRect.new()
		t.texture = art("corner", 104.0)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.size = Vector2(104, 104)
		t.pivot_offset = t.size * 0.5
		t.rotation = i * PI * 0.5
		t.position = [Vector2(-7, -7), Vector2(BOOK.x - 97, -7), Vector2(BOOK.x - 97, BOOK.y - 97), Vector2(-7, BOOK.y - 97)][i]
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		stage.add_child(t)
	hint = UI.label(Keys.say("Arrow keys, the wheel or a page corner turn the page.     {journal} or Esc closes the book." if not Pad.last else "{lb} and {rb} turn the page.     {b} closes the book."), 18, Color(0.93, 0.89, 0.80, 0.92))
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_stylebox_override("normal", Hud.plate())
	hint.size = hint.get_combined_minimum_size()
	hint.position = Vector2((BOOK.x - hint.size.x) * 0.5, BOOK.y + 8)
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage.add_child(hint)
	var x := Button.new()
	x.flat = true
	x.focus_mode = Control.FOCUS_NONE
	x.icon = art("shut", 46.0)
	x.expand_icon = true
	x.size = Vector2(46, 46)
	x.pivot_offset = Vector2(23, 23)
	x.position = Vector2(BOOK.x + 26, 0)
	x.tooltip_text = Keys.say("Close the journal ({journal})")
	for st in ["normal", "hover", "pressed", "focus"]:
		x.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	x.mouse_entered.connect(func(): x.scale = Vector2(1.1, 1.1); Audio.sfx("hover", 0.4))
	x.mouse_exited.connect(func(): x.scale = Vector2.ONE)
	x.pressed.connect(close)
	stage.add_child(x)

# the block of pages underneath, seen as a few edges on the outside
func _paper_edges() -> Control:
	var c := Control.new()
	c.position = COVER
	c.size = Vector2(PAGE.x * 2.0, PAGE.y)
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.draw.connect(func():
		for i in range(6, 0, -1):
			var g := float(i) * 1.5
			var r := Rect2(-g, 2.0 - g * 0.15, c.size.x + g * 2.0, c.size.y - 2.0 + g * 0.8)
			c.draw_rect(r, Color(0.47, 0.35, 0.21) if i % 2 == 0 else Color(0.80, 0.69, 0.50))
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(0.70, 0.58, 0.40)))
	return c

func _ribbons() -> void:
	var all := sections()
	var y := 74.0
	var step := minf(72.0, (BOOK.y - 74.0 - 60.0 - RIBBON.y) / maxf(1.0, all.size() - 1.0))
	for s in all:
		var r := Ribbon.new()
		r.sec = s
		r.book = self
		r.position = Vector2(BOOK.x - 40.0, y)
		r.size = RIBBON
		stage.add_child(r)
		ribbons.append(r)
		y += step

func _corner_button(left: bool) -> Button:
	var b := Button.new()
	b.flat = true
	b.focus_mode = Control.FOCUS_NONE
	b.size = Vector2(76, 76)
	b.position = COVER + (Vector2(0, PAGE.y - 76) if left else Vector2(PAGE.x * 2.0 - 76, PAGE.y - 76))
	b.tooltip_text = "Back a page" if left else "Turn the page"
	for st in ["normal", "hover", "pressed", "focus"]:
		b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	var t := TextureRect.new()
	t.texture = art("curl", 76.0)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.size = b.size
	t.flip_h = left
	t.pivot_offset = Vector2(0, 76) if left else Vector2(76, 76)
	t.scale = Vector2(0.62, 0.62)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(t)
	b.mouse_entered.connect(func(): _anim().tween_property(t, "scale", Vector2(0.86, 0.86), 0.12); Audio.sfx("hover", 0.4))
	b.mouse_exited.connect(func(): _anim().tween_property(t, "scale", Vector2(0.62, 0.62), 0.12))
	b.pressed.connect(func(): turn(-1 if left else 1))
	stage.add_child(b)
	return b

# ---------- putting things on a page ----------
# Every block of writing is noted down on the page with the space it takes, so the check can see
# that nothing overlaps and nothing runs off the paper.
static func _box(page: Control, r: Rect2, what: String) -> void:
	page.get_meta("boxes").append([r, what])

# Writing in one of the game's fonts. Returns how far down the page it reaches.
static func put_text(page: Control, text: String, at: Vector2, width: float, fs := 20, opt := {}) -> float:
	text = Keys.word(text)
	var f: Font = UI.font(opt.get("font", "Alegreya"))
	var align: int = opt.get("align", HORIZONTAL_ALIGNMENT_LEFT)
	var h := f.get_multiline_string_size(text, align, width, fs, -1, TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND).y
	var l := UI.ink(text, fs, opt.get("font", "Alegreya"))
	l.add_theme_color_override("font_color", opt.get("col", UI.INK))
	l.add_theme_constant_override("line_spacing", 0)
	if opt.has("halo"):
		l.add_theme_color_override("font_outline_color", opt.halo)
		l.add_theme_constant_override("outline_size", 9)
	l.horizontal_alignment = align
	l.position = at
	l.size = Vector2(width, h)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(l)
	var w := minf(width, f.get_multiline_string_size(text, align, width, fs, -1, TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND).x)
	var x := at.x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x += (width - w) * 0.5
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x += width - w
	_box(page, Rect2(x, at.y, w, h), text)
	return at.y + h

# The same in somebody's handwriting (see Pen.HANDS).
# the largest size, going down from fs, at which one line of text fits a width
static func one_line(text: String, font: String, fs: int, w: float) -> int:
	while fs > 12 and UI.font(font).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w:
		fs -= 1
	return fs

static func put_hand(page: Control, text: String, at: Vector2, width: float, fs := 28.0, opt := {}) -> float:
	var s := Scrawl.new()
	s.setup(text, opt.get("hand", "keeper"), fs, width, opt.get("col", UI.INK), opt.get("align", HORIZONTAL_ALIGNMENT_LEFT), opt.get("lead", 1.3))
	s.position = at
	page.add_child(s)
	var r := s.ink_rect()
	_box(page, Rect2(at + r.position, r.size), text)
	return at.y + s.size.y

static func put_pic(page: Control, tex: Texture2D, r: Rect2, opt := {}) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.position = r.position
	t.size = r.size
	t.flip_h = opt.get("flip", false)
	t.modulate = opt.get("col", Color.WHITE)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if opt.has("mat"):
		t.material = opt.mat
	if opt.has("turn"):
		t.pivot_offset = r.size * 0.5
		t.rotation = deg_to_rad(float(opt.turn))
	page.add_child(t)
	return t

# a small ink icon from ART
static func put_icon(page: Control, name: String, at: Vector2, s := 28.0, col := UI.INK) -> void:
	put_pic(page, art(name, s), Rect2(at, Vector2(s, s)), {"col": col})

# the head of a page: a title, a line in the Keeper's hand, and a flourish underneath
static func put_title(page: Control, title: String, sub := "", fs := 34) -> float:
	var y := put_text(page, title, Vector2(0, -4), TEXT.x, maxi(one_line(title, "Cinzel", fs, TEXT.x - 4.0), 22), {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.30, 0.17, 0.06)})
	if sub != "":
		y = put_hand(page, sub, Vector2(0, y + 1), TEXT.x, 25.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN})
	put_pic(page, art("flourish", 300.0), Rect2(TEXT.x * 0.5 - 150, y + 2, 300, 18), {"col": Color(BROWN, 0.8)})
	return y + 30.0

static func put_line(page: Control, y: float, x0 := 0.0, x1 := TEXT.x, a := 0.3) -> void:
	var r := ColorRect.new()
	r.color = Color(BROWN, a)
	r.position = Vector2(x0, y)
	r.size = Vector2(x1 - x0, 1.5)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(r)

# a puddle of watercolour, to sit behind a picture
static func put_wash(page: Control, r: Rect2, col: Color, seed_no := 1.0) -> void:
	var c := ColorRect.new()
	c.position = r.position
	c.size = r.size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = _mat("wash%s%s" % [col.to_html(), r.size], WASH, {"tint": col, "size": r.size, "seed": seed_no}, false)
	page.add_child(c)

# One of the game's own creature pictures as a painting on the page. sort: "clean", "corrupt" (no
# warm light left in it) or "dark" (only its shape, for what has not been met)
static func put_beast(page: Control, sprite: String, r: Rect2, sort := "clean", opt := {}) -> TextureRect:
	var o := opt.duplicate()
	o["mat"] = _mat("paint_" + sort, PAINT, {"dark": 1.0 if sort == "dark" else 0.0, "corrupt": 1.0 if sort == "corrupt" else 0.0})
	return put_pic(page, Art.sprite(sprite), r, o)

# ---------- pictures and materials ----------
static var _pics := {}
static var _shaders := {}
static var _mats := {}

# a drawing from ART, sharp at the size it is shown
static func art(name: String, show: float) -> Texture2D:
	var key := "%s|%d" % [name, roundi(show * px)]
	if _pics.has(key):
		return _pics[key]
	var a: Array = ART[name]
	var body: String = a[1]
	if a.size() > 2 and float(a[2]) > 0.0:
		# the plain icons are drawn in white, to be coloured where they are used
		body = '<g fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</g>' % [a[2], body]
	var t := svg(body, a[0], show / (a[0] as Vector2).x)
	_pics[key] = t
	return t

static func svg(body: String, box: Vector2, k := 1.0) -> Texture2D:
	var img := Image.new()
	var err := img.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s</svg>' % [box.x, box.y, box.x, box.y, body], maxf(k * px, 0.05))
	if err != OK or img.is_empty():
		push_warning("journal: a drawing could not be read")
		img = Image.create(4, 4, false, Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

static func _mat(key: String, code: String, params := {}, shared := true) -> ShaderMaterial:
	if shared and _mats.has(key):
		return _mats[key]
	var sid := code.hash()
	if not _shaders.has(sid):
		var sh := Shader.new()
		sh.code = code.replace("//NOISE", NOISE)
		_shaders[sid] = sh
	var m := ShaderMaterial.new()
	m.shader = _shaders[sid]
	for k in params:
		m.set_shader_parameter(k, params[k])
	if shared:
		_mats[key] = m
	return m

static func paper_mat(side: float, seed_no: float) -> ShaderMaterial:
	return _mat("paper%d_%d" % [side, seed_no], PAPER, {"side": side, "seed": seed_no, "size": PAGE})

# ---------- the moving parts ----------
# A cloth tab at the edge of the book. The one for the open section is pulled out further.
class Ribbon extends Control:
	var sec: Dictionary
	var book: Journal
	var active := false
	var fresh := 0
	var out := 0.0
	var over := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		tooltip_text = sec.title
		mouse_entered.connect(func(): over = true; Audio.sfx("hover", 0.4))
		mouse_exited.connect(func(): over = false)

	func _process(delta: float) -> void:
		var want := 1.0 if active else (0.55 if over else 0.0)
		if absf(out - want) > 0.004:
			out = lerpf(out, want, 1.0 - exp(-14.0 * delta))
			queue_redraw()

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			Audio.sfx("click")
			book.go_to_section(str(sec.id))

	func _draw() -> void:
		var x := -26.0 + out * 26.0
		var c: Color = sec.get("col", Color(0.45, 0.36, 0.26))
		var icon: Texture2D = sec.icon if sec.icon is Texture2D else Journal.art(sec.icon, 25.0)
		var lit := 0.80 + 0.28 * out
		draw_texture_rect(Journal.art("cloth_shadow", RIBBON.x), Rect2(Vector2(x + 2, 5), RIBBON), false, Color(0, 0, 0, 0.42))
		draw_texture_rect(Journal.art("cloth", RIBBON.x), Rect2(Vector2(x, 0), RIBBON), false, Color(c.r * lit, c.g * lit, c.b * lit))
		draw_texture_rect(Journal.art("cloth_trim", RIBBON.x), Rect2(Vector2(x, 0), RIBBON), false, Color(1, 1, 1, 0.9))
		var pale := Color(1.0, 0.94, 0.80, 0.86 + 0.14 * out)
		draw_texture_rect(icon, Rect2(x + 34, 14, 25, 25), false, pale)
		draw_string_outline(UI.font("Cinzel"), Vector2(x + 64, 33), sec.title, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 4, Color(0.05, 0.03, 0.02, 0.55))
		draw_string(UI.font("Cinzel"), Vector2(x + 64, 33), sec.title, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, pale)
		if fresh > 0:
			Journal.Mark.paint(self, Vector2(x + 34, 9), str(fresh), 11.0)

# a brass disc with a number on it: something new
class Mark extends Control:
	var text := ""

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		paint(self, size * 0.5, text, size.x * 0.40)

	static func paint(on: CanvasItem, c: Vector2, s: String, r: float) -> void:
		on.draw_circle(c + Vector2(1, 2), r + 1.5, Color(0, 0, 0, 0.4), true, -1.0, true)
		on.draw_circle(c, r + 1.5, Color(0.20, 0.10, 0.03), true, -1.0, true)
		on.draw_circle(c, r, Color(0.86, 0.60, 0.22), true, -1.0, true)
		on.draw_circle(c - Vector2(r, r) * 0.12, r * 0.80, Color(1.0, 0.84, 0.48), true, -1.0, true)
		var fs := int(r * 1.5)
		on.draw_string(UI.font("AlegreyaSans-Bold"), c + Vector2(-r, fs * 0.33), s, HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, fs, Color(0.20, 0.10, 0.03))

# The page that is turning: two pictures on a sheet that bends. x runs out from the spine, z comes
# up towards the reader; near the middle of the turn the outer edge leads.
class Leaf extends Control:
	var front: Texture2D
	var back: Texture2D
	var t := 0.0:
		set(v):
			t = v
			queue_redraw()
	const N := 26
	const EYE := 2700.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var bend := sin(t * PI) * 1.45
		var at := PackedVector2Array([Vector2.ZERO])
		var phis := PackedFloat32Array()
		var p := Vector2.ZERO
		for i in N:
			var phi := clampf(t * PI + bend * ((i + 0.5) / N - 0.5), 0.0, PI)
			phis.append(phi)
			p += Vector2(cos(phi), sin(phi)) * w / N
			at.append(p)
		var lo := 0.0
		var hi := 0.0
		var xs := PackedFloat32Array()
		var ks := PackedFloat32Array()
		for q in at:
			var k := EYE / (EYE - q.y)
			ks.append(k)
			xs.append(q.x * k)
			lo = minf(lo, q.x * k)
			hi = maxf(hi, q.x * k)
		# its shadow on the pages below
		var dark := 0.34 * sin(t * PI)
		_shade(0.0, minf(hi + 70.0 * sin(t * PI), w), dark)
		_shade(0.0, maxf(lo - 70.0 * sin(t * PI), -w), dark)
		for i in N:
			var phi := phis[i]
			var face := xs[i + 1] >= xs[i]
			var u0 := float(i) / N
			var u1 := float(i + 1) / N
			var l0 := _light(phis[maxi(i - 1, 0)] if i > 0 else phi, face)
			var l1 := _light(phi, face)
			var c0 := Color(l0, l0, l0)
			var c1 := Color(l1, l1, l1)
			var quad := PackedVector2Array([Vector2(xs[i], h * 0.5 * (1.0 - ks[i])), Vector2(xs[i + 1], h * 0.5 * (1.0 - ks[i + 1])),
				Vector2(xs[i + 1], h * 0.5 * (1.0 + ks[i + 1])), Vector2(xs[i], h * 0.5 * (1.0 + ks[i]))])
			if absf(xs[i + 1] - xs[i]) < 0.05:
				continue
			var uv := PackedVector2Array([Vector2(u0, 0), Vector2(u1, 0), Vector2(u1, 1), Vector2(u0, 1)])
			if not face:
				uv = PackedVector2Array([Vector2(1.0 - u0, 0), Vector2(1.0 - u1, 0), Vector2(1.0 - u1, 1), Vector2(1.0 - u0, 1)])
			draw_polygon(quad, PackedColorArray([c0, c1, c1, c0]), uv, front if face else back)

	func _light(phi: float, face: bool) -> float:
		# lit from the upper left: the side that tips that way stays bright
		return 1.0 - 0.42 * sin(phi) * (0.75 if face else 1.0) - (0.10 * sin(phi * 2.0) if face else -0.05 * sin(phi * 2.0))

	func _shade(x0: float, x1: float, a: float) -> void:
		if absf(x1 - x0) < 2.0:
			return
		var xm := lerpf(x0, x1, 0.75)
		for s in [[x0, xm, a, a * 0.8], [xm, x1, a * 0.8, 0.0]]:
			draw_polygon(PackedVector2Array([Vector2(s[0], 2), Vector2(s[1], 2), Vector2(s[1], size.y - 2), Vector2(s[0], size.y - 2)]),
				PackedColorArray([Color(0.1, 0.05, 0.0, s[2]), Color(0.1, 0.05, 0.0, s[3]), Color(0.1, 0.05, 0.0, s[3]), Color(0.1, 0.05, 0.0, s[2])]))

# A block of handwriting. Each letter is set down a little differently every time.
class Scrawl extends Control:
	var lines: PackedStringArray = []
	var hand := "keeper"
	var fs := 28.0
	var col := Color.BLACK
	var align := HORIZONTAL_ALIGNMENT_LEFT
	var pitch := 36.0
	var widths := PackedFloat32Array()

	func setup(text: String, h: String, font_size: float, width: float, c: Color, al: int, lead := 1.3) -> void:
		hand = h
		fs = font_size
		col = c
		align = al
		pitch = fs * lead
		lines = Pen.wrap(text, hand, fs, width)
		for l in lines:
			widths.append(Pen.width(l, hand, fs))
		size = Vector2(width, pitch * lines.size())
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func line_x(i: int) -> float:
		if align == HORIZONTAL_ALIGNMENT_CENTER:
			return (size.x - widths[i]) * 0.5
		if align == HORIZONTAL_ALIGNMENT_RIGHT:
			return size.x - widths[i]
		return 0.0

	func ink_rect() -> Rect2:
		var a := INF
		var b := 0.0
		for i in lines.size():
			a = minf(a, line_x(i))
			b = maxf(b, line_x(i) + widths[i])
		return Rect2(a if lines.size() > 0 else 0.0, 0, maxf(0.0, b - a), size.y)

	func _draw() -> void:
		var sh := Pen.sheet(hand, fs)
		var tex: Texture2D = sh.tex
		var k: float = fs / sh.em
		var shake: float = Pen.HANDS[hand].shake
		var rng := RandomNumberGenerator.new()
		rng.seed = lines.size() * 7919 + int(fs)
		for i in lines.size():
			var x := line_x(i)
			var base := pitch * i + pitch * 0.5 + fs * 0.27
			var drift := rng.randf_range(-0.5, 0.5) * shake
			for ch in lines[i]:
				var adv := Pen.advance(ch, hand) * fs / 100.0
				if ch != " ":
					var g: Dictionary = sh.map.get(ch, sh.map["?"])
					var v: Array = g.v[rng.randi() % g.v.size()]
					draw_set_transform(Vector2(x, base + drift + rng.randf_range(-0.016, 0.016) * fs * shake), rng.randf_range(-0.018, 0.018) * shake, Vector2(k, k))
					draw_texture_rect_region(tex, Rect2(-v[1], v[0].size), v[0], col)
				x += adv
		draw_set_transform(Vector2.ZERO)

# No font in the game looks handwritten, so the book has its own pen. Every letter is a few strokes
# (small letters 50 high, capitals 95, y up), inked with a nib that is thin going up and thick
# coming down. Every writer holds it differently. The letters are drawn once per writer and size
# onto a sheet, a few of them twice so that a word never looks printed.
class Pen:
	const HANDS := {
		"keeper": {"slant": 0.16, "thin": 2.8, "thick": 7.8, "wide": 1.0, "track": 2.0, "space": 32.0, "shake": 1.0},
		"captain": {"slant": 0.34, "thin": 2.0, "thick": 7.2, "wide": 0.95, "track": 1.0, "space": 34.0, "shake": 0.6},
		"emm": {"slant": 0.05, "thin": 3.2, "thick": 6.4, "wide": 1.06, "track": 4.0, "space": 34.0, "shake": 0.9},
		"diary": {"slant": 0.26, "thin": 2.4, "thick": 7.8, "wide": 0.94, "track": 1.5, "space": 34.0, "shake": 2.0},
		"carved": {"slant": 0.0, "thin": 5.0, "thick": 6.4, "wide": 1.04, "track": 5.0, "space": 36.0, "shake": 0.35},
		"girl": {"slant": 0.02, "thin": 5.4, "thick": 6.2, "wide": 1.05, "track": 4.0, "space": 36.0, "shake": 1.6},
	}
	const SWAP := {"\u2019": "'", "\u2018": "'", "\u201c": "\"", "\u201d": "\"", "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " ",
		"\u00e9": "e", "\u00e8": "e", "\u00ea": "e", "\u00e0": "a", "\u00e2": "a", "\u00f6": "o", "\u00fc": "u", "\u00e4": "a", "\u00ef": "i", "\u00e7": "c"}
	# letter, how far the pen moves on, then its strokes as points
	const LETTERS := """a 55|40,41 29,50 12,40 5,19 14,1 28,8 39,32;41,50 39,28 40,8 46,1 56,11
b 52|3,90 10,99 9,60 9,8;9,28 21,47 37,46 43,25 33,4 18,0 9,9
c 45|39,41 29,50 12,41 5,20 14,2 29,1 43,13
d 57|40,41 29,50 12,40 5,19 14,1 28,8 39,32;43,99 41,55 39,14 46,1 57,11
e 45|7,23 24,26 38,37 30,50 14,44 5,24 12,3 27,0 44,13
f 35|46,90 34,100 24,88 20,50 17,10 13,-22 4,-40;6,47 20,49 38,51
g 51|40,41 29,50 12,40 5,20 14,3 28,9 39,32;41,50 40,14 37,-22 25,-42 8,-40 3,-28 18,-14 52,8
h 55|3,90 10,99 9,50 8,0;8,24 20,46 33,49 39,34 38,10 44,1 55,11
i 25|3,39 11,50 10,20 14,2 26,11;14,69 16,71
j 24|13,50 13,8 9,-28 -4,-43 -14,-36;16,69 18,71
k 50|3,90 10,99 9,50 8,0;38,49 24,33 10,24;15,27 28,12 40,1 51,10
l 26|3,90 11,99 10,50 10,12 16,1 27,11
m 76|2,39 9,50 9,25 7,0;8,24 18,46 29,49 34,36 32,0;33,24 43,46 54,49 60,34 58,10 64,1 76,11
n 55|2,39 9,50 9,25 7,0;8,24 20,46 33,49 39,34 38,10 44,1 55,11
o 49|28,50 11,42 5,21 14,2 29,1 42,18 41,40 28,50 24,46
p 52|2,39 9,50 9,10 6,-45;8,26 20,47 36,46 43,25 33,4 18,0 8,8
q 53|40,41 29,50 12,40 5,19 14,1 28,8 39,32;41,50 39,8 36,-32 40,-45 52,-32
r 37|2,39 9,50 9,25 7,0;8,24 17,43 28,50 38,43
s 40|34,43 23,51 11,43 14,30 28,21 34,9 22,0 5,7
t 33|17,80 14,40 14,10 20,1 33,11;1,50 16,51 33,53
u 56|3,41 9,50 7,20 14,2 27,6 39,28;41,50 39,18 45,1 56,11
v 43|3,43 9,50 14,26 20,2;20,2 31,20 40,42 36,51
w 66|3,43 9,50 12,24 19,2;19,2 28,18 34,42;34,42 36,18 43,2;43,2 54,20 63,42 58,51
x 46|3,43 12,50 22,26 34,2 46,10;42,49 24,27 4,1
y 51|3,41 9,50 7,22 14,3 27,7 39,30;41,50 39,8 34,-26 20,-43 4,-38 2,-26 18,-12 51,8
z 44|5,45 20,48 37,48;37,48 21,25 4,2;4,2 20,5 42,5
A 66|2,-1 20,32 41,95;41,95 48,50 56,6 67,6;14,32 34,37 56,37
B 59|13,92 12,50 8,0;3,82 20,96 43,92 48,72 35,55 14,50;14,50 42,51 55,28 41,4 18,-1 4,8
C 60|57,80 46,95 26,92 9,64 8,28 25,1 46,3 61,20
D 71|15,92 12,45 9,0;3,84 28,97 56,84 65,48 49,11 22,-2 4,5
E 56|52,84 37,96 17,86 17,64 34,53;34,53 12,46 6,20 21,0 42,4 57,20
F 54|22,91 20,50 16,8 6,-2;3,82 22,94 42,92 60,99;8,50 26,52 44,56
G 66|58,80 46,95 26,92 9,64 8,28 23,1 43,6 56,24 58,42;36,41 56,42 68,45
H 68|13,94 11,50 8,0;56,97 54,50 54,8 60,1 70,9;3,48 30,51 62,55
I 34|19,94 17,50 14,1;4,92 18,95 36,98;1,1 14,0 30,3
J 42|33,95 32,50 28,8 15,-12 -2,-2;13,92 32,95 50,98
K 63|13,94 11,50 8,0;56,95 36,68 14,46;20,51 36,26 52,2 65,9
L 54|17,96 14,50 11,3;1,8 11,3 28,2 44,2 56,16
M 83|3,-1 11,40 18,93;18,93 28,50 40,14;40,14 54,54 69,95;69,95 70,46 73,4 84,8
N 70|5,-1 11,45 14,93;14,93 32,48 54,3;54,3 57,50 64,98
O 72|37,96 15,84 6,46 18,6 40,-1 61,18 66,56 53,88 34,97 26,90
P 56|15,92 12,45 9,0;3,82 24,97 47,92 54,70 40,49 14,45
Q 74|37,96 15,84 6,46 18,6 40,-1 61,18 66,56 53,88 34,97 26,90;38,22 54,2 74,-8
R 65|15,92 12,45 9,0;3,82 24,97 46,92 52,71 38,51 14,47;26,48 40,22 54,2 67,8
S 53|48,82 36,96 17,91 11,72 26,54 43,38 45,15 28,-1 5,10
T 54|30,94 28,50 24,0;1,84 13,95 36,93 60,99
U 71|7,94 7,42 15,6 33,0 50,18 57,48;59,97 56,42 58,6 72,9
V 58|3,90 12,93 20,50 29,2;29,2 44,48 58,97
W 86|3,88 11,92 16,46 25,2;25,2 36,42 45,80;45,80 50,40 59,2;59,2 73,48 85,97
X 62|6,90 18,88 36,42 54,2 66,10;58,96 34,52 3,0
Y 56|5,90 14,92 20,64 33,48;58,97 44,66 33,48;33,48 30,24 27,0
Z 60|6,86 24,93 55,93;55,93 30,48 3,3;3,3 28,5 60,10
0 48|25,80 9,66 5,34 16,2 34,4 44,34 40,68 25,80 20,76
1 33|7,62 22,81;22,81 20,40 18,0
2 46|7,62 18,79 34,76 37,58 23,30 5,3;5,3 24,4 46,8
3 44|8,70 22,80 36,72 33,53 17,44;17,44 37,40 41,18 26,0 5,8
4 48|31,81 19,56 5,28;5,28 24,28 48,31;34,54 32,24 29,-4
5 45|15,78 12,62 10,45;10,45 28,50 41,33 35,8 20,-1 4,7;15,78 28,79 44,83
6 45|38,80 19,64 6,34 10,6 26,0 40,14 37,34 22,42 8,28
7 45|5,74 24,78 45,80;45,80 30,44 19,-1;16,38 38,43
8 47|36,66 24,80 11,70 15,53 32,38 41,18 28,0 11,6 8,24 21,42 37,58 36,66
9 46|39,62 28,79 12,73 8,53 20,40 35,51 40,68;41,68 38,34 31,-2
. 17|6,2 8,3
, 17|8,4 9,-3 3,-14
' 11|9,99 6,82
" 22|8,99 5,82;18,99 15,82
! 21|12,97 9,50 7,26;6,2 8,3
? 38|6,78 18,95 33,88 33,66 19,48 16,27;14,2 16,3
- 34|5,29 28,31
: 17|7,2 9,3;9,38 11,39
; 17|8,4 9,-3 3,-14;9,38 11,39
( 28|24,104 10,74 7,34 18,-14
) 28|6,104 20,74 21,34 6,-14
/ 40|36,100 4,-10
& 64|52,34 38,8 18,0 6,14 14,36 32,56 36,80 24,92 15,78 26,50 44,18 62,0
+ 48|24,56 24,12;5,33 43,35
% 70|58,82 12,-2;16,80 6,66 16,54 24,68 16,80;56,28 46,14 56,0 64,14 56,28"""

	static var _glyphs := {}
	static var _sheets := {}

	static func glyphs() -> Dictionary:
		if _glyphs.is_empty():
			for ln in LETTERS.split("\n", false):
				var parts := ln.substr(2).split("|")
				var strokes: Array = []
				for s in parts[1].split(";"):
					var pts := PackedVector2Array()
					for q in s.split(" ", false):
						var xy := q.split(",")
						pts.append(Vector2(float(xy[0]), float(xy[1])))
					strokes.append(pts)
				_glyphs[ln[0]] = [float(parts[0]), strokes]
		return _glyphs

	static func clean(text: String) -> String:
		for k in SWAP:
			if text.contains(k):
				text = text.replace(k, SWAP[k])
		return text

	static func advance(ch: String, hand: String) -> float:
		var h: Dictionary = HANDS[hand]
		if ch == " ":
			return h.space
		var g: Array = glyphs().get(ch, glyphs()["?"])
		return float(g[0]) * float(h.wide) + float(h.track)

	static func width(text: String, hand: String, fs: float) -> float:
		var w := 0.0
		for ch in text:
			w += advance(ch, hand)
		return w * fs / 100.0

	static func wrap(text: String, hand: String, fs: float, room: float) -> PackedStringArray:
		var out := PackedStringArray()
		for para in clean(text).split("\n"):
			var line := ""
			for word in para.split(" ", false):
				var longer := word if line == "" else line + " " + word
				if line != "" and width(longer, hand, fs) > room:
					out.append(line)
					line = word
				else:
					line = longer
			out.append(line)
		return out

	# {tex, em, map: letter -> {v: [[place on the sheet, where the pen starts], ...]}}
	static func sheet(hand: String, fs: float) -> Dictionary:
		var em := 160
		for s in [24, 32, 40, 50, 64, 80, 104, 130]:
			if s >= fs * Journal.px - 0.5:
				em = s
				break
		var key := "%s%d" % [hand, em]
		if _sheets.has(key):
			return _sheets[key]
		var h: Dictionary = HANDS[hand]
		var k := em / 100.0
		var rng := RandomNumberGenerator.new()
		rng.seed = hand.hash()
		var wide := 1024 if em <= 64 else 2048
		var row := int(ceil(em * 1.62)) + 4
		var x := 2.0
		var y := 2.0
		var svg := PackedStringArray()
		var map := {}
		for ch in glyphs():
			var g: Array = glyphs()[ch]
			var vs: Array = []
			for v in (2 if ch >= "a" and ch <= "z" else 1):
				var outlines: Array = []
				var lo := Vector2(INF, INF)
				var hi := Vector2(-INF, -INF)
				for s in g[1]:
					var pts := PackedVector2Array()
					for q in s:
						var j := Vector2(rng.randf_range(-1.1, 1.1), rng.randf_range(-1.1, 1.1)) * float(h.shake) * (0.0 if v == 0 else 1.0)
						pts.append(Vector2(q.x * h.wide + q.y * h.slant, q.y) + j)
					var o := _ink(pts, h.thin, h.thick, clampf(260.0 / em, 2.0, 5.0))
					outlines.append(o)
					for q in o[0]:
						lo = lo.min(q)
						hi = hi.max(q)
				lo -= Vector2(3, 3)
				hi += Vector2(3, 3)
				var sz := (hi - lo) * k
				if x + sz.x + 3.0 > wide:
					x = 2.0
					y += row
				# sheet x = x0 + (gx - lo.x) * k, sheet y = y0 + (hi.y - gy) * k
				for o in outlines:
					svg.append(_path(o, Vector2(x, y), lo, hi, k))
				vs.append([Rect2(x, y, sz.x, sz.y), Vector2(-lo.x, hi.y) * k])
				x = ceilf(x + sz.x + 3.0)
			map[ch] = {"v": vs}
		var tall := int(y) + row
		var img := Image.new()
		if img.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d"><g fill="#fff">%s</g></svg>' % [wide * 10, tall * 10, wide, tall, "".join(svg)]) != OK:
			img = Image.create(wide, tall, false, Image.FORMAT_RGBA8)
		img.generate_mipmaps()
		_sheets[key] = {"tex": ImageTexture.create_from_image(img), "em": float(em), "map": map}
		return _sheets[key]

	# one stroke: a smooth line through its points, and how wide the nib leaves it at each
	static func _ink(p: PackedVector2Array, thin: float, thick: float, step: float) -> Array:
		var c := PackedVector2Array()
		if p.size() < 3:
			var n := maxi(2, int(p[0].distance_to(p[1]) / step) + 1)
			for i in n + 1:
				c.append(p[0].lerp(p[1], float(i) / n))
		else:
			for i in p.size() - 1:
				var a := p[i - 1] if i > 0 else p[0] * 2.0 - p[1]
				var d := p[i + 2] if i + 2 < p.size() else p[-1] * 2.0 - p[-2]
				var n := maxi(2, int(p[i].distance_to(p[i + 1]) / step) + 1)
				var t1 := sqrt(a.distance_to(p[i])) + 0.001
				var t2 := t1 + sqrt(p[i].distance_to(p[i + 1])) + 0.001
				var t3 := t2 + sqrt(p[i + 1].distance_to(d)) + 0.001
				for j in n:
					c.append(p[i].cubic_interpolate_in_time(p[i + 1], a, d, float(j) / n, t2 - t1, -t1, t3 - t1))
			c.append(p[-1])
		var w := PackedFloat32Array()
		var ln := PackedFloat32Array([0.0])
		for i in c.size():
			var v := c[mini(i + 1, c.size() - 1)] - c[maxi(i - 1, 0)]
			w.append(lerpf(thin, thick, pow(maxf(0.0, -v.y / maxf(v.length(), 0.001)), 1.2)))
			if i > 0:
				ln.append(ln[-1] + c[i].distance_to(c[i - 1]))
		for pass_no in 2:
			var s := w.duplicate()
			for i in range(1, w.size() - 1):
				s[i] = (w[i - 1] + 2.0 * w[i] + w[i + 1]) * 0.25
			w = s
		if ln[-1] > 12.0:
			for i in w.size():
				w[i] *= minf(1.0, 0.55 + ln[i] / 12.0 * 0.45) * minf(1.0, 0.45 + (ln[-1] - ln[i]) / 14.0 * 0.55)
		else:
			w.fill(thick * 1.15)
		return [c, w]

	static func _path(o: Array, at: Vector2, lo: Vector2, hi: Vector2, k: float) -> String:
		var c: PackedVector2Array = o[0]
		var w: PackedFloat32Array = o[1]
		var there := PackedStringArray()
		var back := PackedStringArray()
		for i in c.size():
			var v := (c[mini(i + 1, c.size() - 1)] - c[maxi(i - 1, 0)]).normalized().orthogonal() * w[i] * 0.5
			var a := c[i] + v
			var b := c[i] - v
			there.append("%d %d" % [(at.x + (a.x - lo.x) * k) * 10.0, (at.y + (hi.y - a.y) * k) * 10.0])
			back.append("%d %d" % [(at.x + (b.x - lo.x) * k) * 10.0, (at.y + (hi.y - b.y) * k) * 10.0])
		back.reverse()
		var e0 := (Vector2(c[0].x - lo.x, hi.y - c[0].y) * k + at) * 10.0
		var e1 := (Vector2(c[-1].x - lo.x, hi.y - c[-1].y) * k + at) * 10.0
		return '<path d="M%sL%sZ"/><circle cx="%d" cy="%d" r="%d"/><circle cx="%d" cy="%d" r="%d"/>' % ["L".join(there), "L".join(back),
			e0.x, e0.y, w[0] * k * 5.0, e1.x, e1.y, w[-1] * k * 5.0]

# ---------- Notes ----------
# How each note looks: the paper, whose hand it is in, and a small drawing. A note that is not
# listed is a plain letter in the Keeper's hand.
const NOTE_LOOK := {
	"reef_bottle": {"paper": "letter", "hand": "emm", "pic": "bottle"},
	"reef_carving": {"paper": "copy", "hand": "girl", "top": "rubbing"},
	"wreck_log1": {"paper": "log", "hand": "captain", "pic": "ship"},
	"wreck_log2": {"paper": "burnt", "hand": "captain", "pic": "fireboat"},
	"wreck_log3": {"paper": "damp", "hand": "captain", "pic": "claw"},
	"gull_bottle": {"paper": "letter", "hand": "emm", "pic": "plume"},
	"gull_mark": {"paper": "copy", "hand": "girl", "top": "plate"},
	"garden_1": {"paper": "stone", "hand": "carved", "pic": "plinth"},
	"garden_2": {"paper": "stone", "hand": "carved", "pic": "dousedlamp"},
	"garden_3": {"paper": "stone", "hand": "carved", "pic": "lady"},
	"drowned_1": {"paper": "torn", "hand": "diary"},
	"drowned_2": {"paper": "torn", "hand": "diary"},
	"drowned_boat": {"paper": "copy", "hand": "girl", "pic": "brand"},
	"heron_1": {"paper": "stone", "hand": "carved"},
	"heron_2": {"paper": "log", "hand": "keeper", "pic": "plume"},
	"heron_3": {"paper": "log", "hand": "keeper", "pic": "dousedlamp"},
	"cove_1": {"paper": "burnt", "hand": "captain", "pic": "fireboat"},
	"cove_2": {"paper": "log", "hand": "captain", "pic": "dousedlamp"},
	"cove_3": {"paper": "copy", "hand": "girl", "pic": "brand"},
	"kites_1": {"paper": "copy", "hand": "girl", "pic": "kite"},
	"kites_2": {"paper": "stone", "hand": "carved", "pic": "kite"},
	"kites_3": {"paper": "letter", "hand": "emm", "pic": "plume"},
	"storm_1": {"paper": "stone", "hand": "carved"},
	"storm_2": {"paper": "damp", "hand": "captain", "pic": "dousedlamp"},
	"storm_3": {"paper": "torn", "hand": "captain", "pic": "bottle"},
	"storm_4": {"paper": "log", "hand": "keeper", "pic": "dousedlamp"},
	"town_1": {"paper": "copy", "hand": "girl"},
	"town_2": {"paper": "stone", "hand": "carved", "pic": "townbell"},
	"town_3": {"paper": "copy", "hand": "girl", "pic": "plinth"},
	"town_4": {"paper": "damp", "hand": "keeper", "pic": "bottle"},
	"stair_1": {"paper": "stone", "hand": "carved"},
	"stair_2": {"paper": "stone", "hand": "carved", "pic": "turnglass"},
	"stair_3": {"paper": "log", "hand": "keeper"},
	"stair_4": {"paper": "stone", "hand": "carved", "pic": "dousedlamp"},
	"winter_1": {"paper": "log", "hand": "keeper"},
	"winter_2": {"paper": "log", "hand": "keeper"},
	"winter_3": {"paper": "log", "hand": "keeper", "pic": "dousedlamp"},
	"winter_4": {"paper": "copy", "hand": "girl", "pic": "brand"},
	"theatre_1": {"paper": "letter", "hand": "carved"},
	"theatre_2": {"paper": "log", "hand": "emm"},
	"theatre_3": {"paper": "letter", "hand": "emm", "pic": "lady"},
	"theatre_4": {"paper": "copy", "hand": "girl", "pic": "brand"},
	"mangrove_1": {"paper": "stone", "hand": "carved"},
	"mangrove_2": {"paper": "log", "hand": "diary", "pic": "dousedlamp"},
	"mangrove_3": {"paper": "damp", "hand": "emm", "pic": "bottle"},
	"mangrove_4": {"paper": "copy", "hand": "girl", "pic": "plume"},
	"bones_1": {"paper": "stone", "hand": "carved"},
	"bones_2": {"paper": "log", "hand": "emm"},
	"bones_3": {"paper": "letter", "hand": "emm"},
	"bones_4": {"paper": "torn", "hand": "carved", "pic": "brand"},
	"pear_1": {"paper": "letter", "hand": "emm", "pic": "bottle"},
	"pear_2": {"paper": "letter", "hand": "girl"},
	"pear_3": {"paper": "damp", "hand": "captain", "pic": "bottle"},
	"pear_4": {"paper": "letter", "hand": "emm", "pic": "dousedlamp"},
	"pear_5": {"paper": "letter", "hand": "keeper", "pic": "bottle"},
	"moon_1": {"paper": "stone", "hand": "carved"},
	"moon_2": {"paper": "log", "hand": "keeper"},
	"moon_3": {"paper": "torn", "hand": "keeper", "pic": "dousedlamp"},
	"moon_4": {"paper": "log", "hand": "keeper"},
	"abbey_1": {"paper": "stone", "hand": "carved"},
	"abbey_2": {"paper": "letter", "hand": "captain"},
	"abbey_3": {"paper": "torn", "hand": "keeper", "pic": "plume"},
	"abbey_4": {"paper": "copy", "hand": "girl", "pic": "townbell"},
	"yard_1": {"paper": "copy", "hand": "girl"},
	"yard_2": {"paper": "log", "hand": "captain"},
	"yard_3": {"paper": "burnt", "hand": "captain", "pic": "dousedlamp"},
	"yard_4": {"paper": "copy", "hand": "girl", "pic": "brand"},
}

# tint, ruled lines, how ragged each side is (left, top, right, bottom), burnt, damp, stone
const PAPERS := {
	"letter": {"tint": Color(0.965, 0.915, 0.790), "torn": Vector4(2, 2, 2, 2)},
	"copy": {"tint": Color(0.945, 0.915, 0.840), "torn": Vector4(1, 1, 1, 1), "tape": true},
	"log": {"tint": Color(0.935, 0.890, 0.770), "torn": Vector4(5, 1, 1, 1), "ruled": true},
	"burnt": {"tint": Color(0.915, 0.850, 0.700), "torn": Vector4(4, 1, 8, 9), "ruled": true, "burn": 1.0},
	"damp": {"tint": Color(0.900, 0.870, 0.765), "torn": Vector4(5, 1, 2, 4), "ruled": true, "damp": 1.0},
	"torn": {"tint": Color(0.915, 0.870, 0.755), "torn": Vector4(3, 9, 3, 3), "damp": 0.7},
	"stone": {"tint": Color(0.560, 0.535, 0.470), "torn": Vector4(3, 3, 3, 3), "stone": 1.0},
}

# the notes of one island, in the order they tell the story
static func notes_on(lid: String) -> Array:
	if lid == "tide":
		return Flotsam.LETTERS.keys()
	var here: Array = []
	for it in Places.def(lid).items:
		if it.has("note"):
			here.append(str(it.note))
	var out: Array = []
	for id in Levels.NOTES.keys() + Places.NOTES.keys():
		if id in here:
			out.append(id)
	return out

static func has_note(id: String) -> bool:
	return id in G.state.get("journal", [])

func _notes() -> Array:
	var out: Array = []
	for lid in Levels.known() + ["tide"]:
		var ids := notes_on(lid)
		if ids.is_empty():
			continue
		out.append({"notes": ids.slice(0, 1), "build": _note_page.bind(lid, ids.slice(0, 1), true)})
		var i := 1
		while i < ids.size():
			var two: bool = i + 1 < ids.size() and _short(ids[i]) and _short(ids[i + 1])
			var here := ids.slice(i, i + (2 if two else 1))
			out.append({"notes": here, "build": _note_page.bind(lid, here, false)})
			i += here.size()
		if out.size() % 2 == 1:
			out.append({"build": _blank})
	return out

# can this note be written large enough to read on half a page?
static func _short(id: String) -> bool:
	return not has_note(id) or float(_note_fit(id, (TEXT.y - 14.0) * 0.5)[1]) <= (TEXT.y - 14.0) * 0.5

func _note_page(page: Control, lid: String, ids: Array, head: bool) -> void:
	var y := 0.0
	if head:
		var all := notes_on(lid)
		var got := all.filter(has_note).size()
		var sub := "All %s found." % _count(all.size()) if got == all.size() else "%s of %s found." % [_count(got, true) if got > 0 else "None", _count(all.size())]
		y = put_title(page, place_name(lid), sub)
	var room := (TEXT.y - y - 14.0 * (ids.size() - 1)) / ids.size()
	for id in ids:
		var slot := Rect2(0, y, TEXT.x, room)
		if has_note(id):
			_put_note(page, id, slot)
		else:
			_put_stub(page, lid, slot, id.hash())
		y += room + 14.0

const NOTE_PAD := Vector2(30, 24)
# the largest writing with which a note fits a place this high: [size, height, line spacing, size of its picture, height of its top, height of its title]
static func _note_fit(id: String, room: float) -> Array:
	var n := note_info(id)
	var look: Dictionary = NOTE_LOOK.get(id, {"paper": n.get("paper", "letter"), "hand": n.get("hand", "keeper")})
	var inner := TEXT.x - 8.0 - NOTE_PAD.x * 2.0
	var pic: String = look.get("pic", "")
	var pic_box := Vector2.ZERO
	if pic != "":
		var a: Vector2 = ART[pic][0]
		pic_box = a * minf(150.0 / a.x, (150.0 if room > 400.0 else 124.0) / a.y)
	var top_h: float = {"": 0.0, "rubbing": 176.0, "plate": 190.0}[str(look.get("top", ""))]
	var title_h := UI.font("Cinzel").get_multiline_string_size(str(n.title), HORIZONTAL_ALIGNMENT_LEFT, inner - pic_box.x, 23).y + 8.0
	var fs := 0.0
	var h := 0.0
	for s in [36.0, 34.0, 32.0, 30.0, 29.0, 28.0, 27.0, 26.0, 25.0]:
		fs = s
		h = NOTE_PAD.y * 2.0 + top_h + title_h + _wrapped_height(str(n.text), look.hand, s, 1.28, inner, pic_box, title_h)
		if h <= room:
			break
	return [fs, maxf(h, pic_box.y + NOTE_PAD.y * 2.0), 1.28, pic_box, top_h, title_h]

# One note, on its own piece of paper, in the largest writing that fits its place.
func _put_note(page: Control, id: String, slot: Rect2) -> void:
	var n := note_info(id)
	var look: Dictionary = NOTE_LOOK.get(id, {"paper": n.get("paper", "letter"), "hand": n.get("hand", "keeper")})
	var paper: Dictionary = PAPERS[look.paper]
	var stone: bool = paper.has("stone")
	var pad := NOTE_PAD
	var wide := slot.size.x - 8.0
	var inner := wide - pad.x * 2.0
	var pic: String = look.get("pic", "")
	var top: String = look.get("top", "")
	var title_fs := 23
	var fit := _note_fit(id, slot.size.y)
	var fs: float = fit[0]
	var h: float = fit[1]
	var lead: float = fit[2]
	var pic_box: Vector2 = fit[3]
	var top_h: float = fit[4]
	var title_h: float = fit[5]
	var at := Vector2(slot.position.x + 4.0, slot.position.y + maxf(0.0, (slot.size.y - h) * 0.4))
	var hold := Control.new()
	hold.position = at
	hold.size = Vector2(wide, h)
	hold.pivot_offset = hold.size * 0.5
	hold.rotation_degrees = 0.0 if stone else (0.7 if id.hash() % 2 == 0 else -0.6)
	hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hold.set_meta("boxes", [])
	page.add_child(hold)
	_put_paper(hold, Rect2(Vector2.ZERO, hold.size), paper, float(absi(id.hash()) % 97), pad.y + top_h + title_h, fs * lead)
	if paper.get("tape", false):
		put_pic(hold, art("tape", 92.0), Rect2(-26, -8, 92, 29), {"turn": -38})
		put_pic(hold, art("tape", 92.0), Rect2(wide - 66, -8, 92, 29), {"turn": 40})
	var ink := Color(0.90, 0.86, 0.74) if stone else (NIGHT_INK if look.hand in ["captain", "emm"] else UI.INK)
	var y := pad.y
	if top != "":
		_put_plaque(hold, top, Rect2(pad.x, y, inner, top_h - 14.0))
		y += top_h
	if stone:
		# cut letters: a dark edge above and to the left, a lit one below
		put_text(hold, str(n.title), Vector2(pad.x - 1, y - 1.5), inner - pic_box.x, title_fs, {"font": "Cinzel", "col": Color(0.16, 0.14, 0.11, 0.9)})
	y = put_text(hold, str(n.title), Vector2(pad.x, y), inner - pic_box.x, title_fs, {"font": "Cinzel", "col": Color(0.93, 0.89, 0.77) if stone else BROWN}) + 8.0
	if pic != "":
		var r := Rect2(wide - pad.x - pic_box.x + 6.0, pad.y - 4.0, pic_box.x, pic_box.y)
		put_pic(hold, art(pic, pic_box.x), r, {"col": Color.WHITE if ART[pic].size() < 3 else (Color(0.93, 0.89, 0.77) if stone else Color(BROWN, 0.8))})
	for part in _parts(str(n.text), look.hand, fs, lead, inner, pic_box, title_h):
		if part[0] == "":
			continue
		if stone:
			put_hand(hold, part[0], Vector2(pad.x - 1, y - 1.6), part[1], fs, {"hand": look.hand, "lead": lead, "col": Color(0.16, 0.14, 0.11, 0.9)})
		y = put_hand(hold, part[0], Vector2(pad.x, y), part[1], fs, {"hand": look.hand, "lead": lead, "col": ink})
	for b in hold.get_meta("boxes"):
		_box(page, Rect2(b[0].position + at, b[0].size), b[1])
	if not id in G.state.read_notes:
		_put_new(hold, Vector2(wide - 82.0, h - 40.0))

# The writing runs narrow beside a picture and wide below it: [[text, width], ...]
static func _parts(text: String, hand: String, fs: float, lead: float, inner: float, pic: Vector2, title_h: float) -> Array:
	if pic == Vector2.ZERO:
		return [[text, inner]]
	var beside := int(ceil((pic.y - title_h) / (fs * lead)))
	if beside <= 0:
		return [[text, inner]]
	var narrow := Pen.wrap(text, hand, fs, inner - pic.x - 8.0)
	if narrow.size() <= beside:
		return [[text, inner - pic.x - 8.0]]
	var first := "\n".join(narrow.slice(0, beside))
	var rest := " ".join(narrow.slice(beside))
	return [[first, inner - pic.x - 8.0], [rest, inner]]

static func _wrapped_height(text: String, hand: String, fs: float, lead: float, inner: float, pic: Vector2, title_h: float) -> float:
	var h := 0.0
	for p in _parts(text, hand, fs, lead, inner, pic, title_h):
		h += Pen.wrap(p[0], hand, fs, p[1]).size() * fs * lead
	return maxf(h, pic.y - title_h)

static func _put_paper(page: Control, r: Rect2, p: Dictionary, seed_no: float, line0 := 0.0, line_h := 0.0) -> void:
	var c := ColorRect.new()
	var m := 18.0
	c.position = r.position - Vector2(m, m)
	c.size = r.size + Vector2(m, m) * 2.0
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = _mat("", NOTEPAPER, {"size": c.size, "tint": p.tint, "torn": p.torn, "seed": seed_no, "burn": p.get("burn", 0.0),
		"damp": p.get("damp", 0.0), "stone": p.get("stone", 0.0), "line0": m + line0 + line_h * 0.93, "line_h": line_h if p.has("ruled") else 0.0}, false)
	page.add_child(c)

# the words as they were found: cut into the arch, or on the brass plate
static func _put_plaque(page: Control, sort: String, r: Rect2) -> void:
	if sort == "rubbing":
		_put_paper(page, r, {"tint": Color(0.33, 0.31, 0.29), "torn": Vector4(5, 5, 5, 5), "stone": 0.55}, 5.0)
		put_text(page, "LIGHT THE THREE\nAND THE SEA GIVES BACK", r.position + Vector2(0, 16), r.size.x, 25, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.94, 0.88, 0.74)})
		put_pic(page, art("three", 300.0), Rect2(r.position + Vector2((r.size.x - 300) * 0.5, r.size.y - 74), Vector2(300, 64)))
	else:
		var w := minf(r.size.x, 392.0)
		var at := r.position + Vector2((r.size.x - w) * 0.5, 0)
		put_pic(page, art("plate", w), Rect2(at, Vector2(w, w * 150.0 / 330.0)))
		var dark := Color(0.22, 0.12, 0.03)
		var lit := Color(1.0, 0.93, 0.72, 0.7)
		for o in [[Vector2(1, 1.4), lit], [Vector2.ZERO, dark]]:
			put_text(page, "DAY-MARK No. 3", at + Vector2(0, 24) + o[0], w - 8, 27, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": o[1]})
			put_text(page, "LIGHT AT DUSK SO THE ROCKS\nCAN BE SEEN", at + Vector2(0, 62) + o[0], w - 8, 18, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": o[1]})
		put_hand(page, "Forty years and still here. - K.", at + Vector2(0, 113), w - 8, 25.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": dark})

# What is left of a page that has not been found: a torn strip, and which island to look on.
static func _put_stub(page: Control, lid: String, slot: Rect2, seed_no: int) -> void:
	var h := 148.0
	var r := Rect2(slot.position.x + 24.0, slot.position.y + (slot.size.y - h) * 0.42, slot.size.x - 48.0, h)
	_put_paper(page, r, {"tint": Color(0.880, 0.815, 0.670), "torn": Vector4(3, 2, 4, 22)}, float(absi(seed_no) % 89))
	put_pic(page, art("pin", 28.0), Rect2(r.position + Vector2(r.size.x * 0.5 - 14, -8), Vector2(28, 28)))
	var where := in_words(place_name(lid))
	var y := put_text(page, "Not found yet", r.position + Vector2(20, 24), r.size.x - 40, 22, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(BROWN, 0.85)})
	var day := int(Levels.DEFS[lid].from_day) if lid != "tide" else 2
	var line := "Something is still lying about on %s." % where
	if lid == "tide":
		line = "Look along the shore in the mornings. The sea is a slow postman."
	elif not G.explored(lid):
		line = "There may be something to read on %s." % where if int(G.state.day) >= day else "Somewhere on %s. The way there opens on day %d." % [where, day]
	put_hand(page, line, Vector2(r.position.x + 26, y + 6), r.size.x - 52, 26.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(UI.INK, 0.8)})

# a red stamp on something not read before
static func _put_new(page: Control, at: Vector2) -> void:
	var c := Control.new()
	c.position = at
	c.size = Vector2(70, 32)
	c.pivot_offset = c.size * 0.5
	c.rotation_degrees = -9.0
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func():
		var sb := StyleBoxFlat.new()
		sb.draw_center = true
		sb.bg_color = Color(0.72, 0.16, 0.10, 0.10)
		sb.border_color = Color(0.72, 0.16, 0.10, 0.85)
		sb.set_border_width_all(3)
		sb.set_corner_radius_all(6)
		c.draw_style_box(sb, Rect2(Vector2.ZERO, c.size))
		c.draw_string(UI.font("Cinzel"), Vector2(0, 23), "New", HORIZONTAL_ALIGNMENT_CENTER, 70, 20, Color(0.72, 0.16, 0.10, 0.95)))
	page.add_child(c)

# "The Quiet Reef" in the middle of a sentence
static func in_words(name: String) -> String:
	return "the " + name.substr(4) if name.begins_with("The ") else name

static func _count(n: int, big := false) -> String:
	var w: String = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"][n] if n <= 12 else str(n)
	return w.capitalize() if big else w

# ---------- Relics ----------
# what each relic really does, where it was, and a hint for whoever has not found it
const RELIC_PAGE := {
	"clapper": {"does": "Fog Bells stun creatures for a fifth of a second longer.",
		"from": "From the stone coffer on the Quiet Reef.",
		"hint": "On the Quiet Reef, a stone coffer that opens for nobody. The words cut into the arch say what it is waiting for."},
	"compass": {"does": "The girl can stay out 45 seconds longer on every boat trip.",
		"from": "From the Captain's chest in the wreck of the Marigold.",
		"hint": "In the Wreck Shallows, in the Captain's own chest. He left the key up in the crow's nest, and the mast came down with it."},
	"feather": {"does": "15% more brass from everything found on trips.",
		"from": "From the hidden cove on Gull Rocks.",
		"hint": "On Gull Rocks, in a cove the cliff keeps dark. The old day-mark on the tallest stack used to shine right into it."},
	"wick": {"does": "The girl's lantern burns twice as long, and a lit road lantern helps the defences beside it twice as much.",
		"from": "From the vault behind the stone lady.",
		"hint": "In the Sunken Garden, behind the stone lady. She will not light her lamp before the four around her are lit."},
	"mirror": {"does": "One more signal flare every night. Osk fires it for us, from Heron Point.",
		"from": "From the lamp room at Heron Point, once it was lit again.",
		"hint": "At Heron Point, behind Osk's front door. The key is under the boat, and every lantern has to be lit first."},
	"signals": {"does": "Everything does 15% more damage to ships.",
		"from": "From the quartermaster's chest in Raiders' Cove.",
		"hint": "In Raiders' Cove, in the chest between the tents. They will not walk where clean light falls."},
	"windrose": {"does": "Everything that flies is a tenth slower. The wind will not carry it.",
		"from": "From the box under the wind harp on Kite Cliffs.",
		"hint": "On Kite Cliffs, in a box with no keyhole under the wind harp. Three lamps have to be up in the wind before it opens."},
	"firstlamp": {"does": "Beacon Lamps and Prism Towers burn 12% hotter, lit from the oldest flame we have.",
		"from": "From the strongroom at Stormhead. The dent in it was me.",
		"hint": "At Stormhead, under the doorstep. The key went into the sea, and the sea gives things back. Light the rock first."},
	"tongue": {"does": "Fog Bells hit two fifths harder, and the drowned bell hurries things for only half as long.",
		"from": "From inside the great bell of the Drowned Town. Pell carried it. Then Pell sat down.",
		"hint": "In the Drowned Town, in the bell tower. The door has four small crystals in it, and there are four dark lamps along the street."},
	"keystone": {"does": "The lamp holds 5 more Light.",
		"from": "From the first lamp room there ever was, at the top of the Keepers' Stair.",
		"hint": "At the top of the Keepers' Stair. Both of the great crystals have to be awake, and the light has to be sent to them."},
	"flags": {"does": "Every defence reaches a twentieth further.",
		"from": "From the locker behind the Winter Station. The yellow one has been answered.",
		"hint": "At the Winter Station, in a locker that has frozen shut. It wants every lamp there lit before it will think about it."},
	"pearl": {"does": "Creatures and raiders pay 8% more brass.",
		"from": "From the prompter's box at the Pearl Theatre.",
		"hint": "At the Pearl Theatre, in the little box under the stage where the words are kept. It opens when the house lights are up."},
	"spyglass": {"does": "Storm Watchtowers reach 12% further.",
		"from": "From under a heron's egg, at the Lookout. We asked first.",
		"hint": "At the Lookout, under an egg. The heron will not get up for a stranger in the dark."},
	"songbone": {"does": "Whatever the lighthouse beam is on takes 8% more damage from everything.",
		"from": "From the case in the Whale House, once the other three were back in it.",
		"hint": "At the Whale House, in a case with three gaps in it. The three small bones are somewhere about the island."},
	"goldpear": {"does": "Raising a defence a level costs 6% less brass.",
		"from": "From the shelf in the cave under the Pear Tree. There is a bite out of it.",
		"hint": "Under the Pear Tree, in the cave with somebody breathing in it. It feels better about visitors when there are lamps lit."},
	"moonbook": {"does": "Two Light come back at every midnight.",
		"from": "From the library under the Moon Well. It took both of them to carry it.",
		"hint": "Under the Moon Well there is a library. Light the four moons round the rim and see what the water does."},
	"roseglass": {"does": "Prism Towers burn 15% hotter.",
		"from": "From the stone chest under the round window. They were the spares.",
		"hint": "At the Abbey, under the window. Four lamps, and four coloured stars on the lid."},
	"magnet": {"does": "Anchor Mortars and Net Casters are ready a tenth sooner.",
		"from": "From the strongbox in Finch's yard. It has not let go of the seal since.",
		"hint": "At the Salvage Yard, in a strongbox marked AFTER DARK. All the lamps, or not at all."},
	"lens": {"does": "The lighthouse beam hits half as hard again and reaches 3 metres further.",
		"from": "From the top of the Drowned Light, wrapped in oilcloth.",
		"hint": "At the top of the Drowned Light. The door is stuck and the stairs are dark, so light the three lanterns on the path first."},
}

func _relics() -> Array:
	var out: Array = [_relic_page.bind(["clapper", "compass"], true), _relic_page.bind(["feather", "wick", "lens"], false)]
	if Levels.relics_known().size() > 5:
		out.append(_relic_page.bind(["mirror", "signals"] + (["windrose"] if Levels.relics_known().size() > 7 else []), false))
	if Levels.relics_known().size() > 7:
		out.append(_relic_page.bind(["firstlamp"] + (["tongue", "keystone"] if Levels.relics_known().size() > 9 else []), false))
	var late: Array = Levels.relics_known().filter(func(r): return r in ["flags", "pearl", "spyglass", "songbone", "goldpear", "moonbook", "roseglass", "magnet"])
	for i in range(0, late.size(), 3):
		out.append(_relic_page.bind(late.slice(i, i + 3), false))
	if not G.state.get("gifts", {}).is_empty():
		out.append(_post_page)
	return out

# the presents of the Long Watch, and how many of each
func _post_page(page: Control) -> void:
	var y := put_title(page, "In the Post", "People do not forget. It turns out they were only shy.") + 6.0
	var got: Array = LongWatch.GIFTS.keys().filter(func(k): return LongWatch.have(k) > 0)
	var step := minf(62.0, (TEXT.y - y) / got.size())
	for k in got:
		var q: Dictionary = LongWatch.GIFTS[k]
		put_beast(page, str(q.pic), Rect2(6, y, 74, step - 8.0), "clean")
		put_text(page, str(q.name), Vector2(96, y), TEXT.x - 170, one_line(str(q.name), "Cinzel", 20, TEXT.x - 176.0), {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)})
		put_text(page, str(q.desc), Vector2(96, y + 24), TEXT.x - 170, one_line(str(q.desc), "Alegreya", 17, TEXT.x - 176.0), {"col": BROWN})
		put_text(page, "x%d" % LongWatch.have(k), Vector2(TEXT.x - 64, y + 6), 60, 28, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_RIGHT, "col": Color(0.30, 0.17, 0.06)})
		y += step

func _relic_page(page: Control, ids: Array, head: bool) -> void:
	var y := 0.0
	var got: int = Levels.relics_known().filter(func(r): return G.has_relic(r)).size()
	if head:
		y = put_title(page, "Relics", "Old things that still have some light in them.") + 8.0
	for id in ids:
		_put_relic(page, id, y)
		y += 206.0
		if id != ids[-1] or head:
			put_line(page, y - 9.0, 60.0, TEXT.x - 60.0, 0.22)
	if head:
		var n: int = Levels.relics_known().size()
		var line := "All %s are home. My father would not believe it." % _count(n)
		if got < n:
			line = "%s of %s found." % [_count(got, true) if got > 0 else "None", _count(n)]
			line += " The islands still have the rest." if got > 0 else " The islands have them all."
		put_hand(page, line, Vector2(20, y + 18.0), TEXT.x - 40.0, 29.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN})

func _put_relic(page: Control, id: String, y: float) -> void:
	var own := G.has_relic(id)
	var look: Dictionary = RELIC_PAGE.get(id, {"does": Levels.RELICS[id].desc, "from": "", "hint": "Somewhere on the islands."})
	var pic := "r_" + id if ART.has("r_" + id) else "relics"
	put_wash(page, Rect2(-6, y - 6, 184, 192), Color(0.42, 0.63, 0.60, 0.55) if own else Color(0.45, 0.38, 0.30, 0.34), 1.0 + float(absi(id.hash()) % 40))
	if own:
		put_pic(page, art(pic, 150.0) if id != "lens" else Art.sprite("lenslamp"), Rect2(12, y + 14, 150, 150))
	else:
		put_pic(page, art(pic, 150.0) if id != "lens" else Art.sprite("lenslamp"), Rect2(12, y + 14, 150, 150), {"mat": _mat("shape", SHAPE), "col": Color(0.24, 0.16, 0.10, 0.62)})
		put_text(page, "?", Vector2(12, y + 46), 150, 64, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.93, 0.87, 0.74, 0.92)})
	var x := 194.0
	var w := TEXT.x - x
	if own:
		var yy := put_text(page, str(Levels.RELICS[id].name), Vector2(x, y + 8), w, 26, {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)}) + 4.0
		yy = put_text(page, str(look.does) if not G.woken(id) else "Awake. " + str(Levels.RELICS[id].woken), Vector2(x, yy), w, 21) + 6.0
		put_hand(page, str(look.from), Vector2(x, yy), w, _fit(str(look.from), "keeper", w, y + 187.0 - yy, 25.0), {"col": BROWN, "lead": 1.2})
	else:
		var yy := put_text(page, "Not found yet", Vector2(x, y + 8), w, 24, {"font": "Cinzel", "col": Color(BROWN, 0.85)}) + 4.0
		put_hand(page, str(look.hint), Vector2(x, yy), w, _fit(str(look.hint), "keeper", w, y + 187.0 - yy, 26.0), {"lead": 1.2})

# ---------- Pets and fish ----------
func _pets() -> Array:
	var land: Array = G.pets_known().filter(func(p): return G.PETS[p].home != "pool")
	var pool: Array = G.pets_known().filter(func(p): return G.PETS[p].home == "pool")
	var out: Array = [_pet_page.bind(land.slice(0, 4), "Pets", [])]
	var rest: Array = land.slice(4)
	if rest.size() <= 3:
		out.append(_pet_page.bind(rest, "", pool))
		return out + _catch()
	# as many pages as leave none empty at the end
	var deep := ceili(pool.size() / 5.0)
	var n := ceili(rest.size() / 6.0)
	n += (1 + n + deep) % 2
	var per := ceili(rest.size() / float(n))
	for i in range(0, rest.size(), per):
		out.append(_pet_page.bind(rest.slice(i, i + per), "", []))
	for i in deep:
		out.append(_pet_page.bind([], "", pool.slice(i * 5, i * 5 + 5)))
	return out + _catch()

# what has come up on the line, always an even number of pages
func _catch() -> Array:
	var ids := Catch.known()
	var n := 2 * ceili(ids.size() / 12.0)
	var per := ceili(ids.size() / float(n))
	var out: Array = []
	for i in n:
		out.append(_catch_page.bind(ids.slice(i * per, i * per + per), i == 0))
	return out

func _catch_page(page: Control, ids: Array, head: bool) -> void:
	var y := 0.0
	if head:
		var got := Catch.kinds()
		y = put_title(page, "The Catch", ("%s kinds of fish so far." % _count(got, true) if got != 1 else "One kind of fish so far.") if got > 0 else "Nothing yet. They can hear the seal coming.") + 6.0
	var step := minf(118.0, (TEXT.y - y) / ids.size())
	for id in ids:
		_put_fish(page, id, y, step)
		y += step

func _put_fish(page: Control, id: String, y: float, high: float) -> void:
	var f: Dictionary = Catch.FISH[id]
	var had: Array = Catch.book().get(id, [0, 0])
	var own := int(had[0]) > 0
	var wide := minf(170.0, (high - 8.0) * Catch.BOX.x / Catch.BOX.y)
	var r := Rect2(4 + (170.0 - wide) * 0.5, y + 2, wide, wide * Catch.BOX.y / Catch.BOX.x)
	put_wash(page, Rect2(0, y + 2, 178, high - 12.0), Color(0.36, 0.62, 0.62, 0.42) if own else Color(0.45, 0.38, 0.30, 0.24), 1.0 + float(absi(id.hash()) % 60))
	put_pic(page, Catch.drawing(id, 170.0), r, {} if own else {"mat": _mat("shape", SHAPE), "col": Color(0.24, 0.16, 0.10, 0.50)})
	var x := 194.0
	var w := TEXT.x - x
	if not own:
		var yn := put_text(page, "Not caught yet", Vector2(x, y + 4), w, 20, {"font": "Cinzel", "col": Color(BROWN, 0.85)}) + 1.0
		var hint := {"low": "At low water, I think", "high": "At high water, I think", "": "It will bite when it likes"}[str(f.get("tide", ""))] as String
		put_hand(page, hint + ("." if int(f.from) <= int(G.state.day) else ", from day %d." % int(f.from)), Vector2(x, yn), w, 24.0, {"lead": 1.15})
		return
	var count := "%d, best %s" % [int(had[0]), Catch.size_word(int(had[1]))]
	put_text(page, count, Vector2(TEXT.x - 118.0, y + 7), 118.0, one_line(count, "Alegreya", 16, 116.0), {"col": BROWN, "align": HORIZONTAL_ALIGNMENT_RIGHT})
	var yy := put_text(page, str(f.name), Vector2(x, y + 2), w - 120.0, one_line(str(f.name), "Cinzel", 21, w - 124.0), {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)}) - 1.0
	put_hand(page, str(f.says), Vector2(x, yy), w, _fit(str(f.says), "keeper", w, y + high - 6.0 - yy, 23.0), {"lead": 1.12})

func _pet_page(page: Control, ids: Array, title: String, pool: Array) -> void:
	var y := 0.0
	if title != "":
		var got: int = G.pets_known().filter(func(p): return G.has_pet(p)).size()
		var sub := "All %s have come home with us." % _count(G.pets_known().size()) if got == G.pets_known().size() else "%s of %s so far. The seal was here first, and says so." % [_count(got, true), _count(G.pets_known().size())]
		y = put_title(page, title, sub) + 6.0
	for id in ids:
		_put_pet(page, id, y)
		y += 134.0 if title != "" else (126.0 if ids.size() < 6 else 107.0)
	if not pool.is_empty():
		y += 2.0
		y = put_text(page, "In the tide pool", Vector2(0, y), TEXT.x, 25, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.30, 0.17, 0.06)}) - 2.0
		put_pic(page, art("flourish", 300.0), Rect2(TEXT.x * 0.5 - 130, y + 4, 260, 15), {"col": Color(BROWN, 0.7)})
		y += 22.0
		for id in pool:
			_put_pet(page, id, y)
			y += minf(126.0, (TEXT.y - 62.0) / pool.size())

func _put_pet(page: Control, id: String, y: float) -> void:
	var p: Dictionary = G.PETS[id]
	var own := G.has_pet(id)
	var tint := Color(0.36, 0.62, 0.62, 0.50) if p.home == "pool" else Color(0.70, 0.62, 0.34, 0.46)
	put_wash(page, Rect2(0, y - 4, 138, 116), tint if own else Color(0.45, 0.38, 0.30, 0.30), 1.0 + float(absi(id.hash()) % 60))
	put_beast(page, str(p.sprite), Rect2(16, y + 6, 106, 92), "clean" if own else "dark", {"col": Color(1, 1, 1, 1.0 if own else 0.62)})
	var x := 156.0
	var w := TEXT.x - x
	if own:
		var yy := put_text(page, str(p.name), Vector2(x, y + 4), w, 23, {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)}) + 2.0
		put_text(page, str(p.desc), Vector2(x, yy), w, 20 if str(p.desc).length() < 92 else 18)
	else:
		put_text(page, "?", Vector2(16, y + 18), 106, 48, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.95, 0.90, 0.78, 0.92)})
		var yy := put_text(page, "Not met yet", Vector2(x, y + 8), w, 21, {"font": "Cinzel", "col": Color(BROWN, 0.85)}) + 2.0
		put_hand(page, pet_hint(id), Vector2(x, yy), w, 26.0, {"lead": 1.2})

static func pet_hint(id: String) -> String:
	var where := str(G.PET_WHERE.get(id, "somewhere out there"))
	where = where[0].to_upper() + where.substr(1)
	# say from which day, unless the place already does
	var from := int(G.PETS[id].get("from", 1))
	if from > int(G.state.day) and not where.contains("day "):
		where += ", from day %d" % from
	return where + "."

# ---------- People ----------
# everybody who has come to the lighthouse, and then the ones who wrote the letters (Folk)
const WHO := {
	"wen": {"name": "Old Wen", "of": "the oil barge", "pic": "trader", "from": 6, "says": "Oil for sea glass, on the days that suit her. She has overcharged me for rope for thirty years. I would not know what to do with a fair price."},
	"osk": {"name": "Osk", "of": "Heron Point", "pic": "osk", "says": "He burned the last of his oil pointing my way. There is a chair for him by the stove. He says that it is too comfortable, and sits in it."},
	"navigator": {"name": "The Navigator", "of": "the hut on the ledge", "pic": "navigator", "from": 30, "says": "Came ashore with a wet chart and dry opinions. She has drawn this rock eleven times, and it is never quite where she left it."},
	"rook": {"name": "Rook", "of": "the bench under the tree", "pic": "engineer", "from": 41, "says": "Landed in the cabbages. Everything that I own now has a handle on it. So do the cabbages."},
	"pell": {"name": "Pell", "of": "the deep water", "pic": "diver", "from": 61, "says": "Goes down in the morning and comes up with other people's teapots. I ask him how deep it is, and he holds his arm up."},
	"harald": {"says": "Eleven winters with the yellow flag up, and all that time I thought it was only me out here."},
	"bertram": {"says": "He writes down everything he sees. He sent me the page with me on it. It says KEEPER, ONE. I have pinned it up."},
	"pym": {"says": "He took his hat off to me, and there was another hat under it."},
	"quill": {"says": "She wrote to correct the way I spell WHALE. I had spelled it right. She only wanted somebody to write to."},
	"ilse": {"says": "She has polished my old lantern, and she never asked whose initials those are, next to mine."},
	"astronomer": {"says": "He asked me what day it was. When I told him, he thanked me as if I had made it myself."},
	"finch": {"says": "He sold me my own hinge. I let him."},
	"pim": {"says": "She says good evening to the lamp before she lights it. I have done that for forty years, and I never told anybody."},
}

func _people() -> Array:
	var ids: Array = ["wen", "osk", "navigator", "rook", "pell"].filter(func(k): return int(G.state.day) >= int(WHO[k].from) if WHO[k].has("from") else bool(G.state.get("osk", false)))
	ids.append_array(Folk.known())
	var out: Array = [_people_page.bind(ids.slice(0, 3), true)]
	for i in range(3, ids.size(), 4):
		out.append(_people_page.bind(ids.slice(i, i + 4), false))
	if out.size() % 2 == 1:
		out.append(func(page: Control):
			put_hand(page, "I have left this side empty, in case somebody comes.", Vector2(40, TEXT.y * 0.42), TEXT.x - 80.0, 29.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN}))
	return out

func _people_page(page: Control, ids: Array, head: bool) -> void:
	var y := 0.0
	if head:
		y = put_title(page, "People", "There are more of us than I thought." if G.state.day > 30 else ("Only one so far, and she charges for it." if not ids.is_empty() else "Only us, so far. Somebody will come. There is a light on.")) + 8.0
	var step := (TEXT.y - y) / (3.0 if head else 4.0)
	for id in ids:
		_put_person(page, id, y, step)
		y += step

func _put_person(page: Control, id: String, y: float, high: float) -> void:
	var q: Dictionary = Folk.PEOPLE.get(id, WHO[id])
	var own: bool = not Folk.PEOPLE.has(id) or Folk.met(id)
	var x := 146.0
	var w := TEXT.x - x
	put_wash(page, Rect2(0, y, 128, high - 12.0), Color(0.74, 0.58, 0.34, 0.46) if own else Color(0.45, 0.38, 0.30, 0.30), 1.0 + float(absi(id.hash()) % 60))
	put_beast(page, str(WHO[id].get("pic", "folk_" + id)), Rect2(8, y + 2, 112, high - 14.0), "clean" if own else "dark", {"col": Color(1, 1, 1, 1.0 if own else 0.62)})
	if not own:
		put_text(page, "?", Vector2(12, y + high * 0.24), 104, 48, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.95, 0.90, 0.78, 0.92)})
		var yn := put_text(page, "Not met yet", Vector2(x, y + 4), w, 21, {"font": "Cinzel", "col": Color(BROWN, 0.85)}) + 2.0
		put_hand(page, "Somebody has come home to %s. There is smoke." % q.of, Vector2(x, yn), w, 25.0, {"lead": 1.2})
		return
	var yy := put_text(page, str(q.name), Vector2(x, y + 2), w, 23, {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)}) - 2.0
	yy = put_text(page, "of " + str(q.of), Vector2(x, yy), w, 17, {"col": BROWN}) + 2.0
	var gave: Array = q.get("favours", []).slice(0, Folk.done(id)).map(func(f): return str(f.name))
	var room := y + high - 14.0 - yy - (22.0 if not gave.is_empty() else 0.0)
	put_hand(page, str(WHO[id].says), Vector2(x, yy), w, _fit(str(WHO[id].says), "keeper", w, room, 24.0), {"lead": 1.15})
	if not gave.is_empty():
		var line := "Gave us: " + ", ".join(gave)
		put_text(page, line, Vector2(x, y + high - 34.0), w, one_line(line, "Alegreya", 17, w), {"col": Color(0.12, 0.36, 0.35)})

# ---------- Creatures ----------
# What the Keeper has worked out. Numbers that can change are read from G when the page is drawn.
# In "works" each defence is good, poor or none, with a few words why.
const BEASTS := {
	"crab": {"pic": "crab_34", "says": "Driftwood and barnacles, walking. One is no trouble. There is never one.",
		"does": "Quick on its feet, and nothing on its back to stop a bolt. On Crab Run nights they come small: half the health, a fifth faster, and only 3 brass each.",
		"works": {"mortar": ["good", "Best in a crowd"], "net": ["good", "Holds it"], "harpoon": ["good", "Hits in full"], "bell": ["good", "Stuns it"], "lamp": ["good", "Burns and slows it"], "watch": ["poor", "Half damage"], "beam": ["good", "Burns it"], "flare": ["good", "Burns and stuns it"]}},
	"urchin": {"pic": "urchin_main", "second": "urchin_roll", "says": "Hurt it and it rolls. Better to finish what you start.",
		"does": "When two fifths of its health is gone it curls up and rolls, once, for two and a half seconds. It goes more than twice as fast and takes two fifths less damage. A stun holds it still, but it finishes the roll afterwards.",
		"works": {"mortar": ["good", "Hits in full"], "net": ["good", "Holds it, even rolling"], "harpoon": ["good", "Hits in full"], "bell": ["good", "Stops it, rolling or not"], "lamp": ["good", "Burns and slows it"], "watch": ["poor", "Half damage"], "beam": ["good", "Burns it"], "flare": ["good", "Burns and stuns it"]}},
	"bellcrab": {"pic": "bellcrab_34", "second": "bellcrab_hide", "says": "Somebody lost a good harbour bell to this one.",
		"does": "The armour takes two fifths off most blows. A hard knock can send it into its shell: it stops, and nothing hurts it there but the turning tide. It is out again in a second and a half.",
		"works": {"mortar": ["poor", "Loses two fifths"], "net": ["poor", "Slow already"], "harpoon": ["poor", "Loses two fifths"], "bell": ["good", "Stuns it all the same"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less two fifths"], "beam": ["good", "Burns through armour"], "flare": ["poor", "Loses two fifths, stuns"]}},
	"moth": {"pic": "moth_main", "second": "moth_f2", "says": "It loves the light so much that it puts it out.",
		"does": "Flies in over the sea and pays no heed to roads or tides. On nights with Snuffer Moths every second one makes for a road lantern first and puts it out. Click a dark lantern and the girl will run and light it again.",
		"works": {"mortar": ["none", "Cannot reach it"], "net": ["good", "Pulls it to the ground"], "harpoon": ["none", "Not unless netted"], "bell": ["none", "Not unless netted"], "lamp": ["good", "Burns and slows it"], "watch": ["good", "Aims at flyers first"], "beam": ["good", "Burns it"], "flare": ["poor", "Burns it, no stun"]}},
	"boss": {"pic": "boss_main", "says": "It tore a light out of a tower and it is still hungry.",
		"does": "Comes up the South Road in the last wave of day 20. Every eight seconds it slams the ground and stuns the defences around it, and it drops crabs as it walks. While it is stunned it cannot slam.",
		"works": {"mortar": ["poor", "Loses three tenths"], "net": ["poor", "Too big: only slows"], "harpoon": ["poor", "Loses three tenths"], "bell": ["good", "Stun it: no slams"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less three tenths"], "beam": ["good", "Burns through armour"], "flare": ["good", "Burns and stuns it"]}},
	"skipper": {"pic": "skipper_main", "says": "It hardly touches the water. I timed one once and dropped the watch.",
		"does": "The fastest thing that comes up the Landing, and a third faster again while it is swimming. There is not much to it: one good hit slows its day down a great deal.",
		"works": {"harpoon": ["good", "If it gets the time"], "bell": ["good", "Stops it dead"], "lamp": ["good", "Burns and slows it"], "watch": ["poor", "Half damage"], "mortar": ["poor", "Often lands behind"], "net": ["good", "Made for it"], "beam": ["good", "Burns it"], "flare": ["good", "Burns and stuns it"]}},
	"raider": {"pic": "raider_main", "says": "A person. I would rather it was a crab.",
		"does": "Comes ashore three to a boat. Each one stops beside the first defence it passes and throws a pot of fire at it. A burning defence does nothing for twelve seconds. Click it and I will come with a bucket, and it will be too wet to burn again for a while.",
		"works": {"harpoon": ["good", "Hits in full"], "bell": ["good", "Stuns them"], "lamp": ["good", "Burns and slows them"], "watch": ["poor", "Half damage"], "mortar": ["good", "They walk close together"], "net": ["good", "Holds them"], "beam": ["good", "Burns them"], "flare": ["good", "Burns and stuns them"]}},
	"rowboat": {"pic": "rowboat_main", "says": "Sink it wet and nobody gets their boots dry.",
		"does": "Rows in by the Landing and puts three raiders on the beach below the South Road. It does no harm itself. If it goes down on the way in, all three go with it.",
		"works": {"harpoon": ["good", "Hits nearly in full"], "bell": ["poor", "Shakes it, no more"], "lamp": ["good", "Burns it"], "watch": ["poor", "Half damage"], "mortar": ["good", "Double damage"], "net": ["none", "Not for boats"], "beam": ["poor", "Too far out"], "flare": ["good", "Burns it"]}},
	"buoy": {"pic": "buoy_main", "says": "There is a lamp in there and it is not a kind one.",
		"does": "Bursts when it dies. Anything within three metres loses half its health, its own friends most of all, and one buoy can set off the next. Let it reach a defence and it bursts there on purpose: that defence is stunned for six seconds.",
		"works": {"harpoon": ["good", "Do it from far off"], "bell": ["good", "Holds it in the crowd"], "lamp": ["good", "Burns it"], "watch": ["poor", "Half damage"], "mortar": ["good", "Sets them all off"], "net": ["good", "Holds it in the crowd"], "beam": ["good", "Burns it"], "flare": ["good", "Burns and stuns it"]}},
	"brig": {"pic": "brig_main", "says": "Nine shots and she runs for it. I count them.",
		"does": "Comes up the Skerries Channel, drops anchor and opens fire. Two shots in three are for the nearest defence and set it alight. The third is for the lamp. After nine she puts about and leaves, and her brass goes with her.",
		"works": {"harpoon": ["poor", "Loses a fifth"], "bell": ["none", "Too far, too big"], "lamp": ["good", "Burns through the oak"], "watch": ["poor", "Half, less a fifth"], "mortar": ["good", "Double damage"], "net": ["none", "Not for ships"], "beam": ["none", "Cannot reach her"], "flare": ["good", "Fire on canvas"]}},
	"stalker": {"pic": "stalker_main", "says": "The water goes flat over it. That is all you get.",
		"does": "Walks in along the bottom. Nothing can take aim at it until it climbs out, and by then it is close. A Fog Bell or a flare shows where it is for four seconds.",
		"works": {"harpoon": ["poor", "Loses three tenths"], "bell": ["good", "Finds it under water"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less three tenths"], "mortar": ["poor", "Loses three tenths"], "net": ["good", "Holds it"], "beam": ["good", "Burns through armour"], "flare": ["good", "Finds it, stuns it"]}},
	"wreckback": {"pic": "wreckback_main", "says": "Somebody loved that boat once.",
		"does": "As tough as a dozen crabs and in no hurry at all. When half its health is gone four small crabs climb out of the hull. If it reaches the door it takes five Light with it.",
		"works": {"harpoon": ["poor", "Loses a third"], "bell": ["good", "Stuns it all the same"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less a third"], "mortar": ["good", "Gets the crabs too"], "net": ["poor", "Holds it half as long"], "beam": ["good", "Burns through armour"], "flare": ["good", "Burns and stuns it"]}},
	"flagship": {"pic": "flagship_main", "says": "Eleven lamps on her rail. I knew most of them.",
		"does": "The Cinder Queen comes up the channel in the last wave of day 40. She sets two defences alight at a time, every third broadside takes two Light, and she keeps lowering boats. She does not leave. When she goes down the Captain comes ashore.",
		"works": {"harpoon": ["poor", "Loses a quarter"], "bell": ["none", "Too far, too big"], "lamp": ["good", "Burns through the oak"], "watch": ["poor", "Half, less a quarter"], "mortar": ["good", "Double damage"], "net": ["none", "Not for ships"], "beam": ["none", "Cannot reach her"], "flare": ["good", "Fire on canvas"]}},
	"captain": {"pic": "captain_main", "says": "He was a keeper once. That is the part I cannot forgive.",
		"does": "Lands from the last boat and walks up the road, throwing fire further than any of his crew and never running out of it. If he gets to the door, every blow puts out a quarter of the lamp.",
		"works": {"harpoon": ["poor", "Loses a fifth"], "bell": ["good", "Stun him: no fire"], "lamp": ["good", "Burns and slows him"], "watch": ["poor", "Half, less a fifth"], "mortar": ["good", "He walks slowly"], "net": ["poor", "Only slows him"], "beam": ["good", "Burns him"], "flare": ["good", "Burns and stuns him"]}},
	"stormwing": {"pic": "stormwing_main", "says": "I have been dived at by gulls. This is not that.",
		"does": "Flies in high, picks a defence near its way and drops on it. The one it hits is stunned for four seconds. From the moment it folds its wings until it has climbed away again, three seconds in all, everything can hit it.",
		"works": {"harpoon": ["poor", "Only when it dives"], "bell": ["poor", "Only when it dives"], "lamp": ["good", "Burns and slows it"], "watch": ["good", "Aims at flyers first"], "mortar": ["none", "Too quick for it"], "net": ["good", "Pulls it to the ground"], "prism": ["good", "High or low"], "beam": ["good", "Burns it"], "flare": ["poor", "Burns it, no stun"]}},
	"saltback": {"pic": "saltback_main", "says": "There is an anchor in it. Nobody put it there.",
		"does": "The armour takes two fifths off most blows, and nothing slows it down: not a bell, not a flare, not a lamp. It simply keeps walking. If it reaches the door it takes five Light with it. Start hitting it early.",
		"works": {"harpoon": ["poor", "Loses two fifths"], "bell": ["none", "Does not even look up"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less two fifths"], "mortar": ["good", "Too slow to miss"], "net": ["poor", "Holds it half as long"], "prism": ["good", "Halves the armour"], "beam": ["good", "Burns through armour"], "flare": ["poor", "Burns it, no stun"]}},
	"mistbuoy": {"pic": "mistbuoy_main", "says": "It brings its own weather, and it is always the same weather.",
		"does": "Mist hangs three metres round it. Whatever walks in the mist cannot be aimed at, though the buoy itself can. A lamp, a prism or the lighthouse beam burns the mist off in three or four seconds. A flare does it at once.",
		"works": {"harpoon": ["poor", "Only the buoy itself"], "bell": ["good", "Rings through mist"], "lamp": ["good", "Burns the mist off"], "watch": ["poor", "Half damage"], "mortar": ["good", "Hits all in the mist"], "net": ["poor", "Only the buoy itself"], "prism": ["good", "Burns the mist off"], "beam": ["good", "Burns the mist off"], "flare": ["good", "Clears it at once"]}},
	"ragwing": {"pic": "ragwing_main", "says": "You do not see it come. You see the lanterns go.",
		"does": "Follows a road from high above it, slowly, and every second lantern goes out in its shadow. It takes four Light at the door. A net brings it down for a moment, and in that moment everything can reach it.",
		"works": {"harpoon": ["none", "Not unless netted"], "bell": ["none", "Not unless netted"], "lamp": ["good", "Burns and slows it"], "watch": ["good", "Aims at flyers first"], "mortar": ["none", "Not unless netted"], "net": ["good", "Brings it down"], "prism": ["good", "One beam at least"], "beam": ["good", "Burns it"], "flare": ["poor", "Burns it, no stun"]}},
	"graveeel": {"pic": "graveeel_main", "says": "Two sails and no ship. Turn round. That is what they taught us.",
		"does": "Swims in where nothing can aim at it, faster than most things walk. A bell or a flare finds it for four seconds, and any lamp that falls on it keeps it found. Out of the water it glides along just above the ground.",
		"works": {"harpoon": ["poor", "Loses a fifth"], "bell": ["good", "Finds it, stuns it"], "lamp": ["good", "Sees it under water"], "watch": ["poor", "Half, less a fifth"], "mortar": ["poor", "Often lands behind"], "net": ["good", "Holds it, once found"], "prism": ["good", "Sees it under water"], "beam": ["good", "Sees it under water"], "flare": ["good", "Finds it, stuns it"]}},
	"squid": {"pic": "squid_main", "says": "It does not want the lamp. It wants something to hold.",
		"does": "Comes up beside a defence near the water and holds it shut for fourteen seconds, or until it is killed. Then it lets go and tries one more. If it finds nothing to hold it makes for the dock and takes four Light.",
		"works": {"harpoon": ["good", "Loses very little"], "bell": ["good", "Shakes it, hurts it"], "lamp": ["good", "Burns it"], "watch": ["poor", "Half damage"], "mortar": ["good", "It is not moving"], "net": ["none", "Holding is its trade"], "prism": ["good", "Burns it"], "beam": ["poor", "Often too far out"], "flare": ["good", "Burns it"]}},
	"hollow": {"pic": "hollow_main", "says": "I know every stone of it. I scrubbed most of them.",
		"does": "Stormhead, on the back of something that flies. It comes down the Gale Road in the last wave of day 60, stunning the three nearest defences every ten seconds and calling Stormwings. When half its health is gone it comes down low, and everything can reach it.",
		"works": {"harpoon": ["poor", "Once it is low"], "bell": ["poor", "Once it is low"], "lamp": ["good", "All the way in"], "watch": ["good", "All the way in"], "mortar": ["good", "Once it is low"], "net": ["poor", "Only slows it"], "prism": ["good", "All the way in"], "beam": ["good", "All the way in"], "flare": ["good", "Burns it"]}},
	"ramhead": {"pic": "ramhead_main", "says": "Somebody carved that head to look brave. It still does.",
		"does": "Picks a defence close to the road, rears up, and runs at it. Whatever it hits is out for five seconds, and it never goes for the same one twice in a night. A bell, a wave or a flare while it is rearing or running trips it: it goes down, and for three seconds everything hits it half as hard again.",
		"works": {"harpoon": ["poor", "Loses a third"], "bell": ["good", "Trips it"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less a third"], "mortar": ["poor", "Loses a third"], "net": ["good", "Holds it still"], "prism": ["good", "Halves the armour"], "wave": ["good", "Trips it"], "beam": ["good", "Burns through armour"], "flare": ["good", "Trips it"]}},
	"glassback": {"pic": "glassback_main", "says": "I showed it my lamp. It showed me my lamp back.",
		"does": "Grown all over with dark crystal. Four fifths of any light simply runs off it: lamps, prisms, the great beam, all of it. Iron works. When it breaks, three splinters get up out of the pieces and run.",
		"works": {"harpoon": ["good", "Loses a quarter"], "bell": ["good", "It rings back"], "lamp": ["none", "Runs off it"], "watch": ["poor", "Half, less a quarter"], "mortar": ["good", "And the splinters"], "net": ["good", "Holds it"], "prism": ["none", "Runs off it"], "wave": ["good", "Sends it back"], "beam": ["none", "Runs off it"], "flare": ["good", "Burns and stuns it"]}},
	"splinter": {"pic": "splinter_main", "says": "Sweep them up. Do not use the good broom.",
		"does": "What is left of a Glassback, or of the crust on something worse. Quick, brittle and always in threes. Half of any light runs off it, but there is not much of it to burn.",
		"works": {"harpoon": ["good", "One is enough"], "bell": ["good", "All three at once"], "lamp": ["poor", "Half runs off"], "watch": ["good", "Quick enough for it"], "mortar": ["poor", "Often lands behind"], "net": ["good", "All three at once"], "prism": ["poor", "Half runs off"], "wave": ["good", "Sweeps them back"], "beam": ["poor", "Half runs off"], "flare": ["good", "All three at once"]}},
	"suit": {"pic": "suit_main", "says": "There is nobody in it. I looked. There is still nobody in it.",
		"does": "Walks in along the bottom, where nothing can aim at it. Knock it down and it lies there for four seconds, and then gets up again with half its health. If a lamp, a prism, the beam or a flare finds it while it is down, it stays down.",
		"works": {"harpoon": ["poor", "Knocks it down, once"], "bell": ["good", "Finds it, stuns it"], "lamp": ["good", "Lets it rest"], "watch": ["poor", "Half, less a fifth"], "mortar": ["poor", "Knocks it down, once"], "net": ["good", "Holds it for the lamps"], "prism": ["good", "Lets it rest"], "wave": ["good", "Carries it back"], "beam": ["good", "Lets it rest"], "flare": ["good", "Finds it, finishes it"]}},
	"tern": {"pic": "tern_main", "says": "It is not one bird. Count the beaks.",
		"does": "Small, quick, and always in a flock of five. They fly straight in from the north over everything, and a flight takes five Light if none of it is stopped. One bolt at a time is too slow. Hit several at once.",
		"works": {"harpoon": ["none", "Not unless netted"], "bell": ["none", "Not unless netted"], "lamp": ["good", "Burns and slows it"], "watch": ["good", "Aims at flyers first"], "mortar": ["none", "Too quick for it"], "net": ["good", "Several in one throw"], "prism": ["good", "A beam for each"], "wave": ["none", "Flies over it"], "beam": ["good", "Burns the whole flock"], "flare": ["good", "Burns the whole flock"]}},
	"kelpwife": {"pic": "kelpwife_main", "says": "The boats used to leave her a loaf. I think we should have kept that up.",
		"does": "Walks in the middle of a crowd and mends it. Everything within four metres of her gets a twentieth of its health back every second. She cannot mend herself, or another like her. Tell the harpoons to go for the toughest and they will find her.",
		"works": {"harpoon": ["good", "Hits nearly in full"], "bell": ["good", "Stuns her"], "lamp": ["good", "Burns and slows her"], "watch": ["poor", "Half damage"], "mortar": ["good", "And all her friends"], "net": ["good", "Leaves her behind"], "prism": ["good", "Burns her"], "wave": ["good", "Parts her from them"], "beam": ["good", "Burns her"], "flare": ["good", "Burns and stuns her"]}},
	"strider": {"pic": "strider_main", "says": "That was the town gate. My great-grandmother was married under it.",
		"does": "Wades straight in through the deep and steps over the causeway, with a net of creatures slung under the arch. At half its health the net tears and they all drop out. Nothing holds it and nothing stuns it. Hit it all the way in.",
		"works": {"harpoon": ["poor", "Loses three tenths"], "bell": ["poor", "Hurts it, no stun"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less three tenths"], "mortar": ["good", "Too big to miss"], "net": ["none", "Only slows it"], "prism": ["good", "Halves the armour"], "wave": ["poor", "Hardly moves it"], "beam": ["good", "Burns through armour"], "flare": ["poor", "Burns it, no stun"]}},
	"firstkeeper": {"pic": "firstkeeper_main", "says": "He was a keeper. He only wants to know which light is his.",
		"does": "Comes up out of the deep in the last wave of day 80. His fist knocks out every defence within eight metres. When he lifts his lamp the lanterns go out and the bell rings. Three crusts of dark crystal turn light away, until they break.",
		"works": {"harpoon": ["good", "Loses a fifth"], "bell": ["poor", "Hurts him, no stun"], "lamp": ["poor", "Better with each crust off"], "watch": ["poor", "Half, less a fifth"], "mortar": ["good", "Too big to miss"], "net": ["none", "Only slows him"], "prism": ["poor", "Better with each crust off"], "wave": ["poor", "Does not budge"], "beam": ["poor", "Better with each crust off"], "flare": ["poor", "Burns him, no stun"]}},
	"sealserpent": {"pic": "sealserpent_main", "says": "It breathed on my tea. From the beach.",
		"does": "Swims in under the water, where a bell or a lamp will not wait for it but a harpoon must. On land it stops beside a defence and breathes on it, and that defence is frozen for nearly four seconds. Anything that burns hurts it almost half as much again.",
		"works": {"harpoon": ["poor", "Loses a fifth"], "bell": ["good", "Stops the breath"], "lamp": ["good", "Hurts it more"], "watch": ["poor", "Half, less a fifth"], "mortar": ["poor", "Loses a fifth"], "net": ["good", "Holds it"], "prism": ["good", "Hurts it more"], "wave": ["good", "Sends it back out"], "beam": ["good", "Hurts it more"], "flare": ["good", "Hurts it more"]}},
	"spikemine": {"pic": "spikemine_main", "says": "They were ours. Everybody has forgotten who from.",
		"does": "Drifts in by sea and rolls up the road. Beside a defence it lights its fuse, bursts, and throws spikes at the three nearest: four seconds each, and nothing they can do about it. Hit from far off it bursts all the same, among whoever it came with.",
		"works": {"harpoon": ["good", "Do it from far off"], "bell": ["good", "Holds it in the crowd"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less a third"], "mortar": ["good", "Sets off the lot"], "net": ["good", "Holds it in the crowd"], "prism": ["good", "Halves the armour"], "wave": ["good", "Takes it elsewhere"], "beam": ["good", "Burns through armour"], "flare": ["good", "Burns and stuns it"]}},
	"jestercrab": {"pic": "jestercrab_main", "says": "I laughed. I am not proud of it.",
		"does": "Sees one thing coming and hops out of its way: a bolt, a shell, an anchor. It cannot do it twice in two seconds, and it cannot hop a thing that is everywhere, like a bell, or that never stops, like a lamp.",
		"works": {"harpoon": ["poor", "Hops the first"], "bell": ["good", "Cannot hop a bell"], "lamp": ["good", "Cannot hop a lamp"], "watch": ["poor", "Hops the first"], "mortar": ["poor", "Hops the first"], "net": ["good", "Holds it"], "prism": ["good", "Cannot hop it"], "wave": ["good", "Sends it back"], "beam": ["good", "Cannot hop it"], "flare": ["good", "Burns and stuns it"]}},
	"pursebeast": {"pic": "pursebeast_main", "says": "It has had my mantelpiece. Not the things on it. The mantelpiece.",
		"does": "Anything that falls within six metres of it falls into it, brass and all. Stop it and it gives back every penny and a good deal over. If it gets to the door it takes sixty of yours with it. Slow, heavy and plated in small change.",
		"works": {"harpoon": ["poor", "Loses a third"], "bell": ["good", "Stuns it"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less a third"], "mortar": ["poor", "Loses a third"], "net": ["good", "Holds it"], "prism": ["good", "Halves the armour"], "wave": ["good", "Sends it back"], "beam": ["good", "Burns through armour"], "flare": ["poor", "Loses a third"]}},
	"pipecroc": {"pic": "pipecroc_main", "says": "Bertram fed it. That is what started this.",
		"does": "Every nine seconds it stops, and plays, and everything within seven metres hurries for five. Catch it while it is playing with a bell or a wave and it loses its place, and the tune with it.",
		"works": {"harpoon": ["poor", "Loses a quarter"], "bell": ["good", "Stops the tune"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less a quarter"], "mortar": ["poor", "Loses a quarter"], "net": ["good", "Holds it"], "prism": ["good", "Halves the armour"], "wave": ["good", "Stops the tune"], "beam": ["good", "Burns through armour"], "flare": ["good", "Burns and stuns it"]}},
	"kingfisher": {"pic": "kingfisher_main", "says": "Rook wants the key. She has been told no.",
		"does": "As quick as anything we have seen, and it dives at defences: two and a half seconds each. It has three dives in it. Then it has run down, and it flutters along slowly at the height of a chair, where everything can reach it.",
		"works": {"harpoon": ["poor", "Once it runs down"], "bell": ["poor", "Once it runs down"], "lamp": ["good", "Burns it"], "watch": ["good", "Aims at flyers first"], "mortar": ["poor", "Once it runs down"], "net": ["good", "Down, and held"], "prism": ["good", "Several at once"], "wave": ["none", "Flies over it"], "beam": ["good", "Burns it"], "flare": ["poor", "Burns it, no stun"]}},
	"bellowfish": {"pic": "bellowfish_main", "says": "It is not even alive. It just has not noticed.",
		"does": "Follows a road from above, wheezing. Every few seconds it blows out a lantern. Anything we throw that lands near it, an anchor or a net, is blown aside. What flies straight, or burns, is not.",
		"works": {"harpoon": ["none", "Not unless netted"], "bell": ["none", "Not unless netted"], "lamp": ["good", "Burns it"], "watch": ["good", "Straight at it"], "mortar": ["none", "Blown aside"], "net": ["poor", "Often blown aside"], "prism": ["good", "Burns it"], "wave": ["none", "Flies over it"], "beam": ["good", "Burns it"], "flare": ["poor", "Burns it, no stun"]}},
	"treelobster": {"pic": "treelobster_main", "says": "There is a pear tree in Kent that looks just like that.",
		"does": "Very slow and very hard to stop, with four storms in bottles hung in its tree. As it is beaten the bottles break, one after another, and each time lightning comes down on whatever defence is within seven metres. So beat it where there is nothing within seven metres.",
		"works": {"harpoon": ["poor", "Loses a third"], "bell": ["good", "Stuns it"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less a third"], "mortar": ["good", "From a long way off"], "net": ["poor", "Slow already"], "prism": ["good", "Halves the armour"], "wave": ["poor", "Goes half as far"], "beam": ["good", "Burns through armour"], "flare": ["poor", "Loses a third"]}},
	"drillmole": {"pic": "drillmole_main", "says": "I heard it under the kitchen. I put the kettle on for something to do.",
		"does": "Goes along the road a little way, and then under it. Nothing can aim at it there. Where it comes up, every defence within three metres is knocked over. A bell or a flare brings it up early and in a temper.",
		"works": {"harpoon": ["poor", "When it is up"], "bell": ["good", "Brings it up"], "lamp": ["poor", "When it is up"], "watch": ["poor", "When it is up"], "mortar": ["poor", "When it is up"], "net": ["poor", "When it is up"], "prism": ["poor", "When it is up"], "wave": ["good", "Reaches underneath"], "beam": ["good", "Burns through armour"], "flare": ["good", "Brings it up"]}},
	"waxseal": {"pic": "waxseal_main", "says": "It is only doing its job. I just wish somebody would give it another one.",
		"does": "Stops beside a defence and stamps it, and the defence is sealed shut for fourteen seconds. It has three stamps in it. Click a sealed defence and I will come with the hammer.",
		"works": {"harpoon": ["poor", "Loses a third"], "bell": ["good", "Spoils the stamp"], "lamp": ["good", "Burns through armour"], "watch": ["poor", "Half, less a third"], "mortar": ["poor", "Loses a third"], "net": ["good", "Holds it"], "prism": ["good", "Halves the armour"], "wave": ["good", "Sends it back"], "beam": ["good", "Burns through armour"], "flare": ["good", "Burns and stuns it"]}},
	"whale": {"pic": "whale_main", "says": "I knew her when she had a calf.",
		"does": "Comes up the Swell in the last wave of day 84 and beats on the rock, three Light at a time. When she sings, the nearest three defences freeze. She has three great blocks of ice on her back and they turn two thirds of any light. Iron breaks them. She was not stopped. She was let go.",
		"works": {"harpoon": ["good", "Breaks the ice"], "bell": ["poor", "Hurts her, no stun"], "lamp": ["poor", "Once the ice is off"], "watch": ["good", "Breaks the ice"], "mortar": ["good", "Breaks the ice"], "net": ["none", "Not for a whale"], "prism": ["poor", "Once the ice is off"], "wave": ["good", "Breaks the ice"], "beam": ["poor", "Once the ice is off"], "flare": ["poor", "Burns her, no stun"]}},
	"puppeteer": {"pic": "puppeteer_main", "says": "Mr Pym. He still owes Pell a shilling.",
		"does": "Walks in by the West Causeway in the last wave of day 88. Three times he stops and lets his crabs down, and while even one of them is dancing nothing touches him at all. Take the crabs. Then take your bow.",
		"works": {"harpoon": ["good", "For him"], "bell": ["good", "For the crabs"], "lamp": ["good", "For the crabs, then him"], "watch": ["poor", "Half damage"], "mortar": ["good", "For him"], "net": ["good", "For the crabs"], "prism": ["good", "Several at once"], "wave": ["good", "For the crabs"], "beam": ["good", "For him"], "flare": ["good", "For the crabs"]}},
	"walkingtree": {"pic": "walkingtree_main", "says": "Older than the lighthouse. Older than the rock, I sometimes think.",
		"does": "Comes down the North Road in the last wave of day 92. Nothing slows it and nothing stuns it. Its boat knocks out everything within eight metres. It will not step over a net, and waits in front of one. When it is half beaten the heron leaves, and then it walks faster.",
		"works": {"harpoon": ["poor", "Loses a quarter"], "bell": ["none", "Does not hear it"], "lamp": ["good", "Burns through bark"], "watch": ["poor", "Half, less a quarter"], "mortar": ["good", "Too big to miss"], "net": ["good", "Makes it wait"], "prism": ["good", "Halves the bark"], "wave": ["poor", "Does not budge"], "beam": ["good", "Burns through bark"], "flare": ["poor", "Burns it, no stun"]}},
	"organfish": {"pic": "organfish_main", "says": "Miss Quill would like the third pipe back.",
		"does": "Comes up the Landing in the last wave of day 96. While it plays, three aimed shots in four go wide, at anything at all. Then it has to breathe, for more than four seconds, and while it does everything hurts it more than half as much again.",
		"works": {"harpoon": ["poor", "Between tunes"], "bell": ["good", "Out of tune with it"], "lamp": ["good", "Does not mind music"], "watch": ["poor", "Between tunes"], "mortar": ["poor", "Between tunes"], "net": ["none", "Only slows it"], "prism": ["good", "Does not mind music"], "wave": ["poor", "Does not budge"], "beam": ["good", "Save it for a breath"], "flare": ["good", "Save it for a breath"]}},
	"serpent": {"pic": "serpent_main", "says": "She brought me home. That is all I am going to put.",
		"does": "In the last wave of day 100 she rose on the west side, and then on the east, and put our lanterns out, and wept. The net came off in three pieces. She is not in this list because she was an enemy. She is in it because I want there to be a page about her.",
		"works": {"harpoon": ["good", "Breaks the net"], "bell": ["poor", "Hurts her, no stun"], "lamp": ["good", "Burns the net"], "watch": ["good", "Breaks the net"], "mortar": ["good", "Breaks the net"], "net": ["none", "She has had enough of nets"], "prism": ["good", "Burns the net"], "wave": ["poor", "Does not budge"], "beam": ["good", "She turned to look"], "flare": ["good", "Burns the net"]}},
	"inkwell": {"pic": "inkwell_main", "says": "Its handwriting is better than mine.",
		"does": "Stands off seven metres from a defence and spits on its sights. For nine seconds that defence reaches not much more than half as far. A Tide Engine washes the ink off anything beside it.",
		"works": {"harpoon": ["good", "Hits nearly in full"], "bell": ["good", "Spoils its aim"], "lamp": ["good", "Burns and slows it"], "watch": ["poor", "Half damage"], "mortar": ["good", "Hits nearly in full"], "net": ["good", "Holds it"], "prism": ["good", "Burns it"], "wave": ["good", "Washes the ink off"], "beam": ["good", "Burns it"], "flare": ["good", "Burns and stuns it"]}},
	"lacemoth": {"pic": "lacemoth_main", "says": "I asked it, very politely, for a pair of curtains.",
		"does": "Finds two friends at a time and wraps them. The lace is worth a quarter of their health again, and has to come off first. Fire goes through it four times as fast as iron does.",
		"works": {"harpoon": ["none", "Not unless netted"], "bell": ["none", "Not unless netted"], "lamp": ["good", "Burns lace and moth"], "watch": ["good", "Aims at flyers first"], "mortar": ["none", "Cannot reach it"], "net": ["good", "Pulls it to the ground"], "prism": ["good", "Burns lace and moth"], "wave": ["none", "Flies over it"], "beam": ["good", "Burns lace and moth"], "flare": ["good", "Burns off the lace"]}},
	"wickrat": {"pic": "wickrat_main", "says": "It left me a receipt. I have had it framed.",
		"does": "Runs. Every road lantern it passes, it stops for half a second and has the wick out, up to five of them. Stop it and they all light again at once. If it gets to the door they stay dark until somebody goes round.",
		"works": {"harpoon": ["good", "If it gets the time"], "bell": ["good", "Stops it dead"], "lamp": ["good", "Burns and slows it"], "watch": ["poor", "Half damage"], "mortar": ["poor", "Often lands behind"], "net": ["good", "Made for it"], "prism": ["good", "Cannot be outrun"], "wave": ["good", "All that way again"], "beam": ["good", "Burns it"], "flare": ["good", "Burns and stuns it"]}},
	"brollybat": {"pic": "brollybat_main", "says": "I left mine on a train in 1904. I have often wondered.",
		"does": "Three seconds up, two seconds down. While the umbrella is up, four fifths of anything we shoot runs off it. Light does not run off an umbrella, and nor does a flare.",
		"works": {"harpoon": ["none", "Not unless netted"], "bell": ["none", "Not unless netted"], "lamp": ["good", "Up or down"], "watch": ["poor", "While it is down"], "mortar": ["none", "Cannot reach it"], "net": ["good", "Pulls it to the ground"], "prism": ["good", "Up or down"], "wave": ["none", "Flies over it"], "beam": ["good", "Up or down"], "flare": ["good", "Up or down"]}},
	"whistlebird": {"pic": "whistlebird_main", "says": "It does the one my father used to call the dog with.",
		"does": "Small, and it does no harm by itself. But when it whistles everything on the island runs for nearly three seconds, and it whistles every eight. Bring it down before you look at anything else.",
		"works": {"harpoon": ["none", "Not unless netted"], "bell": ["none", "Not unless netted"], "lamp": ["good", "Burns and slows it"], "watch": ["good", "Aims at flyers first"], "mortar": ["none", "Cannot reach it"], "net": ["good", "Pulls it to the ground"], "prism": ["good", "Burns it"], "wave": ["none", "Flies over it"], "beam": ["good", "Burns it"], "flare": ["good", "Burns it"]}},
	"cloudram": {"pic": "cloudram_main", "says": "I do not mind sheep. I mind that one.",
		"does": "Hit it with anything that is wound, sprung or roped and the shock comes back up the line: that defence is stunned for nearly two seconds. Lamps and flares are on no line. Lightning makes it stronger.",
		"works": {"harpoon": ["poor", "Shocks you"], "bell": ["poor", "Shocks you"], "lamp": ["good", "No shock"], "watch": ["poor", "Shocks you"], "mortar": ["poor", "Shocks you"], "net": ["poor", "Shocks you"], "prism": ["good", "No shock"], "wave": ["poor", "Shocks you"], "beam": ["good", "No shock"], "flare": ["good", "No shock"]}},
	"cook": {"pic": "cook_main", "says": "I would have him in my kitchen. On a lead.",
		"does": "Runs, with the stove on his back, and ladles fire on to every defence he passes, as many as there are. Never stops for anything. Put out what you can and stop him with a net.",
		"works": {"harpoon": ["good", "If it gets the time"], "bell": ["good", "Stops him dead"], "lamp": ["good", "Burns and slows him"], "watch": ["poor", "Half damage"], "mortar": ["poor", "Often lands behind"], "net": ["good", "Made for him"], "prism": ["good", "Cannot be outrun"], "wave": ["good", "And puts his fires out"], "beam": ["good", "Burns him"], "flare": ["good", "Burns and stuns him"]}},
	"raiddiver": {"pic": "raiddiver_main", "says": "Pell taught half of them. It has hurt him.",
		"does": "Walks in along the bottom, where only a bell can find him. On the beach he gets a hook round the nearest defence and hauls on it for nine seconds, and it is no use to anybody while he does. Then he looks for another. A bell shakes him off.",
		"works": {"harpoon": ["poor", "Loses a fifth"], "bell": ["good", "Shakes him off"], "lamp": ["good", "Burns through copper"], "watch": ["poor", "Half, less a fifth"], "mortar": ["good", "While he is hauling"], "net": ["good", "Holds him"], "prism": ["good", "Halves the armour"], "wave": ["good", "Shakes him off"], "beam": ["good", "Burns through copper"], "flare": ["good", "Finds him, stuns him"]}},
	"moonammonite": {"pic": "moonammonite_main", "says": "It has kept time in that bay since there was any.",
		"does": "Comes over the golden tree in the last wave of day 104. While any of its four moons is lit it can turn the tide when it likes, and the low defences near it are flooded. Each moon takes a ninth off whatever hits it. They go out as it is beaten, one by one.",
		"works": {"harpoon": ["poor", "Better with each moon"], "bell": ["poor", "Hurts it, no stun"], "lamp": ["good", "Burns through shell"], "watch": ["poor", "Half, and less"], "mortar": ["good", "Too big to miss"], "net": ["none", "Only slows it"], "prism": ["good", "Halves the shell"], "wave": ["poor", "Does not budge"], "beam": ["good", "Burns through shell"], "flare": ["poor", "Burns it, no stun"]}},
	"galebird": {"pic": "galebird_main", "says": "All those years I blamed the weather.",
		"does": "Flies in along the Gale Road in the last wave of day 108. When its fans turn, four defences are blown about and two lanterns go out. Ring a bell where it can hear and it drops, for six seconds, to where everything can reach it, and cannot blow at all.",
		"works": {"harpoon": ["poor", "Once it is low"], "bell": ["good", "It cannot bear it"], "lamp": ["good", "All the way in"], "watch": ["good", "All the way in"], "mortar": ["poor", "Once it is low"], "net": ["none", "Only slows it"], "prism": ["good", "All the way in"], "wave": ["poor", "Does not budge"], "beam": ["good", "All the way in"], "flare": ["poor", "Burns it, no stun"]}},
	"lionship": {"pic": "lionship_main", "says": "A ship should be wet on one side.",
		"does": "Floats in over the Skerries in the last wave of day 112, out of reach of everything that cannot look up. It drops anchor in the air, if you please, and opens fire. When the bag bursts she comes straight down in the channel.",
		"works": {"harpoon": ["none", "Cannot reach it"], "bell": ["none", "Cannot reach it"], "lamp": ["good", "Burns the bag"], "watch": ["good", "Made for it"], "mortar": ["none", "Cannot reach it"], "net": ["none", "Only slows it"], "prism": ["good", "Burns the bag"], "wave": ["none", "Flies over it"], "beam": ["good", "If you can reach"], "flare": ["poor", "Burns it"]}},
	"liondeck": {"pic": "liondeck_main", "says": "She stood on the front of it, still pointing, up to her knees.",
		"does": "What is left of the Lion once the balloon has gone: all her guns, run right out, and boats over the side. But she is a ship like any other now, and anchors were made for ships.",
		"works": {"harpoon": ["poor", "Loses a quarter"], "bell": ["poor", "Hurts it, no more"], "lamp": ["good", "Burns through the oak"], "watch": ["poor", "Half, less a quarter"], "mortar": ["good", "Double damage"], "net": ["none", "Not for ships"], "prism": ["good", "Halves the oak"], "wave": ["poor", "Rocks her, no more"], "beam": ["good", "If you can reach"], "flare": ["good", "Fire on canvas"]}},
	"steamer": {"pic": "steamer_main", "says": "I got my kettle back. It has a dent in it. I like it better.",
		"does": "Comes up the Landing in the last wave of day 116. The magnet lifts a defence off its feet for five seconds, and then lets go of everything at once: scrap on two defences, and every other time on the lighthouse. Iron shot sticks to it. But for six seconds after a drop, every man aboard is looking up.",
		"works": {"harpoon": ["poor", "Sticks to the magnet"], "bell": ["good", "It is not iron"], "lamp": ["good", "It is not iron"], "watch": ["poor", "Half, less a quarter"], "mortar": ["poor", "Sticks to the magnet"], "net": ["none", "Sticks to the magnet"], "prism": ["good", "It is not iron"], "wave": ["poor", "Rocks her, no more"], "beam": ["good", "It is not iron"], "flare": ["good", "Just after a drop"]}},
	"falselight": {"pic": "falselight_main", "says": "There was nobody in it.",
		"does": "In the last wave of day 120. First its lamp, that drinks light: only iron will take that off. Then the tower, and nothing but light gets into the cracks. Then the shell. And then there is only a crab, and it has never seen a flame move before.",
		"works": {"harpoon": ["good", "For the lamp"], "bell": ["good", "For the lamp"], "lamp": ["good", "For the tower"], "watch": ["good", "For the lamp"], "mortar": ["good", "Too big to miss"], "net": ["none", "Only slows it"], "prism": ["good", "For the tower"], "wave": ["poor", "Does not budge"], "beam": ["good", "For the tower"], "flare": ["poor", "Burns it, no stun"]}},
}
# what the Prism Tower does to the creatures that were here before it
const PRISM := {"crab": ["good", "Several at once"], "urchin": ["good", "Rolling or not"], "bellcrab": ["good", "Halves the armour"], "moth": ["good", "Several at once"], "boss": ["good", "Halves the armour"],
	"skipper": ["good", "Cannot be outrun"], "raider": ["good", "All three at once"], "rowboat": ["good", "Burns it"], "buoy": ["good", "Sets off the lot"], "brig": ["poor", "Seldom in reach"],
	"stalker": ["good", "Once it is out"], "wreckback": ["good", "Gets the crabs too"], "flagship": ["poor", "Seldom in reach"], "captain": ["good", "Burns him"]}
# and what the Tide Engine does to everything older than it
const WAVE := {"crab": ["good", "Sends the crowd back"], "urchin": ["good", "Rolling or not"], "bellcrab": ["good", "Sends it back"], "moth": ["none", "Flies over it"], "boss": ["poor", "Does not budge"],
	"skipper": ["good", "All that way again"], "raider": ["good", "Wet, and no fire"], "rowboat": ["good", "Sends it back out"], "buoy": ["good", "Takes it elsewhere"], "brig": ["poor", "Rocks her, no more"],
	"stalker": ["good", "Reaches under water"], "wreckback": ["poor", "Goes half as far"], "flagship": ["poor", "Puts her fires out"], "captain": ["poor", "Puts his fires out"],
	"stormwing": ["none", "Flies over it"], "saltback": ["poor", "Hardly moves it"], "mistbuoy": ["good", "Mist and all"], "ragwing": ["none", "Not unless netted"], "graveeel": ["good", "Reaches under water"],
	"squid": ["poor", "Will not let go"], "hollow": ["poor", "Once it is low"]}
const WORKS_NAMES := {"wave": "Tide Engine", "prism": "Prism Tower", "mortar": "Anchor Mortar", "net": "Net Caster", "harpoon": "Harpoon", "bell": "Fog Bell", "lamp": "Beacon Lamp", "watch": "Watchtower", "beam": "Lighthouse beam", "flare": "Signal flare"}

const WORKS_ORDER := ["harpoon", "bell", "lamp", "watch", "mortar", "net", "prism", "wave", "beam", "flare", "sling", "kelp", "kettle", "pots", "barrel", "rod", "kites", "horn", "ice", "lance", "tin", "firefly", "burnglass", "clock", "thunder"]

static func works_name(k: String) -> String:
	return str(WORKS_NAMES.get(k, G.TOWERS.get(k, {}).get("name", k)))

static func met(kind: String) -> bool:
	return G.state.get("seen", {}).has(kind)

static func sent_back(kind: String) -> int:
	return int(G.state.get("sent_back", {}).get(kind, 0))

func _creatures() -> Array:
	var out: Array = []
	var now := G.chapter(int(G.state.day))
	var kinds: Array = G.ENEMIES.keys().filter(func(k): return kind_chapter(k) <= now)
	out.append(_beast_list.bind(kinds.filter(func(k): return kind_chapter(k) == 1), 0))
	for ch in range(2, now + 1):
		var these: Array = kinds.filter(func(k): return kind_chapter(k) == ch)
		for i in range(0, these.size(), 5):
			out.append(_beast_list.bind(these.slice(i, i + 5), ch * 2 - 3 + mini(i, 1) if ch < 5 else 7 + (ch - 5) * 3 + i / 5))
	for k in kinds:
		out.append(_beast_page.bind(k))
	for ch in range(1, now + 1):
		var days: Array = Nights.NAMED.keys().filter(func(d): return G.chapter(int(d)) == ch)
		var per := 9 if days.size() <= 9 else ceili(days.size() / 2.0)
		for i in range(0, days.size(), per):
			out.append(_names_page.bind(ch, days.slice(i, i + per), i > 0))
	return out

# the chapter in which a creature, or a raider, first comes
static func kind_chapter(k: String) -> int:
	return {"raider": 2, "flagship": 2, "captain": 2, "hollow": 3, "splinter": 4, "firstkeeper": 4, "whale": 5, "puppeteer": 5, "walkingtree": 5, "organfish": 5, "serpent": 5,
		"moonammonite": 6, "galebird": 6, "lionship": 6, "liondeck": 6, "steamer": 6, "falselight": 6}.get(k, G.chapter(int(G.ENEMY_UNLOCK.get(k, 1))))

static func _look(k: String) -> String:
	return "clean" if G.ENEMIES[k].has("human") else "corrupt"

# the creatures the Keeper knows by name, and which of them have been sent home
func _names_page(page: Control, chapter: int, days: Array, more: bool) -> void:
	var y := put_title(page, ["Creatures with Names", "More of Them", "And Still More", "From Under the Water", "From All Four Quarters", "On Their Way West"][chapter - 1] if not more else "And Their Neighbours",
		["The Keeper has met them before.", "The Keeper wishes he had not.", "The Keeper has stopped being surprised.", "Pell knew most of them by sight.", "Everybody here knew one of these.", "None of them could say where they were going."][chapter - 1] if not more else "The Keeper would rather have written.") + 2.0
	var step := minf(84.0, (TEXT.y - y) / maxi(days.size(), 1))
	var tall := minf(step - 1.0, 78.0)
	var got: Array = G.state.get("named", [])
	for d in days:
		var n: Dictionary = Nights.NAMED[d]
		var name := str(n.name)
		var beaten := name in got
		var heard := beaten or int(G.state.day) >= int(d)
		put_wash(page, Rect2(4, y, 108, tall), Color(0.44, 0.36, 0.56, 0.36) if heard else Color(0.45, 0.38, 0.30, 0.28), 5.0 + float(d))
		put_beast(page, _beast_pic(str(n.k)), Rect2(12, y + 2, 92, tall - 6.0), "corrupt" if heard else "dark", {"col": Color(1, 1, 1, 1.0 if heard else 0.55)})
		if heard:
			put_text(page, name, Vector2(126, y + 4), 270, one_line(name, "Cinzel", 22, 262.0), {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)})
			put_text(page, "Sent home" if beaten else "Still out there", Vector2(TEXT.x - 130, y + 8), 122, 18, {"align": HORIZONTAL_ALIGNMENT_RIGHT, "col": Color(0.20, 0.38, 0.16) if beaten else Color(0.55, 0.16, 0.10)})
			put_text(page, "Night %d. As tough as %d of its kind. Drops %d glass." % [int(d), int(round(float(n.hp))), int(n.glass)], Vector2(126, y + 34), TEXT.x - 134, 18, {"col": BROWN})
		else:
			put_hand(page, "One I have not told you about.", Vector2(126, y + 20), TEXT.x - 134, 25.0, {"col": Color(UI.INK, 0.75)})
		y += step
		put_line(page, y - 2.0, 126.0, TEXT.x - 10.0, 0.18)

# the first page: everything at a glance
func _beast_list(page: Control, kinds: Array, which: int) -> void:
	var first := which == 0
	var head: Array = [["Creatures", "What the dark tide sends up the beach."], ["Sails and Shells", "What came with the burning sails."], ["The Big Ones", "Hard to stop, and harder to forget."],
		["On the West Wind", "What the weather brought."], ["Out of the Deep", "Things that should have stayed there."],
		["From the Town", "It used to be a nice town."], ["What Walks Behind", "The tall, the patient and the sorry."],
		["Off the Ice and the Stage", "Some of them were only acting."], ["Out of the Mud", "And the bones, and the ground."], ["Somebody's Friends", "Not one of these is to be spoken ill of."],
		["After Dark", "Things that like a lamp too much."], ["Weather, and Thieves", "It is getting hard to tell them apart."], ["Going West", "And what was waiting there."]][which]
	var y := put_title(page, head[0], head[1]) + 4.0
	var all := int(G.state.get("kills", 0))
	var known := 0
	for k in G.ENEMIES:
		known += sent_back(k)
	for k in kinds:
		var on := met(k)
		put_wash(page, Rect2(4, y - 2, 116, 82), Color(0.44, 0.36, 0.56, 0.36) if on else Color(0.45, 0.38, 0.30, 0.28), 3.0 + float(absi(k.hash()) % 50))
		put_beast(page, _beast_pic(k), Rect2(14, y + 2, 96, 74), _look(k) if on else "dark", {"col": Color(1, 1, 1, 1.0 if on else 0.62)})
		if on:
			put_text(page, str(G.ENEMIES[k].name), Vector2(136, y + (12 if str(G.ENEMIES[k].name).length() < 19 else 15)), 290, 23 if str(G.ENEMIES[k].name).length() < 19 else 19, {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)})
			put_text(page, str(sent_back(k)), Vector2(TEXT.x - 120, y + 2), 108, 36, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_RIGHT, "col": Color(0.30, 0.17, 0.06)})
			put_text(page, "sent back", Vector2(TEXT.x - 120, y + 46), 108, 18, {"align": HORIZONTAL_ALIGNMENT_RIGHT, "col": BROWN})
			if G.ENEMIES[k].fly:
				put_text(page, "Flies. Takes %d Light at the door" % int(G.ENEMIES[k].dmg) if not k in Enemy.BOSSES else ("Flies. Beats on the door" if k != "lionship" else "Fires from over the channel"), Vector2(136, y + 42), 270, 19, {"col": BROWN})
			else:
				var harm := "Takes %d Light if it gets to the door" % int(G.ENEMIES[k].dmg)
				if k in ["whale", "serpent", "steamer"]:
					harm = "Beats on the rock" if k != "steamer" else "Drops scrap on the lighthouse"
				elif G.ENEMIES[k].has("ship"):
					harm = "Puts raiders ashore" if k == "rowboat" else "Fires from the channel"
				elif k in Enemy.BOSSES:
					harm = "Four blows on the door put out the light"
				put_text(page, harm, Vector2(136, y + 42), 270, 19, {"col": BROWN})
		else:
			put_text(page, "?", Vector2(14, y + 6), 96, 44, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.95, 0.90, 0.78, 0.92)})
			put_hand(page, "Not seen yet. I am in no hurry.", Vector2(136, y + 20), TEXT.x - 140, 26.0, {"col": Color(UI.INK, 0.75)})
		y += 84.0
		put_line(page, y - 1.0, 136.0, TEXT.x - 10.0, 0.18)
	if not first:
		return
	var line := "%d sent back to the sea in all." % all if all > 0 else "Not one sent back yet. The night is young."
	y = put_hand(page, line, Vector2(0, y + 8), TEXT.x, 29.0, {"align": HORIZONTAL_ALIGNMENT_CENTER})
	if all > known:
		put_text(page, "Before this journal was started nobody counted them by kind.", Vector2(0, y - 2), TEXT.x, 18, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": FAINT})

static func _beast_pic(kind: String) -> String:
	return str(BEASTS[kind].pic) if BEASTS.has(kind) else kind + "_main"

func _beast_page(page: Control, kind: String) -> void:
	var info: Dictionary = G.ENEMIES[kind]
	var b: Dictionary = BEASTS.get(kind, {"pic": kind + "_main", "says": "", "does": "", "works": {}})
	if not met(kind):
		_unmet_page(page, kind)
		return
	var y := put_title(page, str(info.name))
	# the painting, with a smaller study beside it
	put_wash(page, Rect2(-10, y - 8, 318, 222), Color(0.44, 0.36, 0.56, 0.40), 2.0 + float(absi(kind.hash()) % 70))
	put_beast(page, str(b.pic), Rect2(14, y + 4, 270 if not b.has("second") else 206, 196), _look(kind))
	if b.has("second"):
		put_beast(page, str(b.second), Rect2(206, y + 96, 96, 96), "corrupt")
	# the tally
	var n := sent_back(kind)
	var x := 322.0
	var w := TEXT.x - x
	put_text(page, str(n), Vector2(x, y - 6), w, 50, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.30, 0.17, 0.06)})
	put_text(page, "sent back to the sea", Vector2(x, y + 52), w, 19, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN})
	put_line(page, y + 82.0, x + 20.0, TEXT.x - 20.0, 0.25)
	var big := kind in Enemy.BOSSES
	var hp := (float(info.hp) * G.boss_kit(int(G.state.day)) if big else float(info.hp) * G.hp_scale(int(G.state.day))) * (G.boss_tough() if big else G.night_tough(int(G.state.day)))
	var rows := [["Health tonight", str(int(round(hp)))], ["Armour", "none" if float(info.armor) <= 0.0 else "%d%%" % int(round(float(info.armor) * 100.0))],
		["Pace", "%.1f m a second" % float(info.speed)], ["Light it takes", ("all of it" if kind in ["boss", "captain", "hollow", "firstkeeper"] else str(int(info.dmg))) if not info.has("ship") else ("none" if kind == "rowboat" else ("1 a hit" if kind == "brig" else "2 a hit"))]]
	var yy := y + 90.0
	for r in rows:
		put_text(page, r[0], Vector2(x + 4, yy), w - 8, 19, {"col": BROWN})
		put_text(page, r[1], Vector2(x + 4, yy), w - 8, 19, {"font": "AlegreyaSans-Bold", "align": HORIZONTAL_ALIGNMENT_RIGHT})
		yy += 27.0
	y += 214.0
	if str(b.says) != "":
		y = put_hand(page, str(b.says), Vector2(8, y), TEXT.x - 16, 28.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": NIGHT_INK, "lead": 1.18}) + 4.0
	var print_fs := 20
	while print_fs > 17 and y + UI.font("Alegreya").get_multiline_string_size(str(b.does), HORIZONTAL_ALIGNMENT_LEFT, TEXT.x - 8, print_fs).y > TEXT.y - 186.0:
		print_fs -= 1
	y = put_text(page, str(b.does), Vector2(4, y), TEXT.x - 8, print_fs) + 6.0
	if (b.works as Dictionary).is_empty():
		return
	# what works against it, in two columns
	var works: Dictionary = b.works.duplicate()
	if PRISM.has(kind):
		works["prism"] = PRISM[kind]
	if WAVE.has(kind):
		works["wave"] = WAVE[kind]
	works = Armoury.works(kind, works)
	# as many as there is room for: three columns once there are nine of them
	var ds: Array = Armoury.pick(works, WORKS_ORDER, 12)
	var cols := 2 if ds.size() < 9 else 3
	var rows2 := ceili(ds.size() / float(cols))
	var step := 50.0 if rows2 <= 3 else 43.0
	var top := maxf(y, TEXT.y - step * rows2 - 12.0)
	put_line(page, top - 3.0, 0.0, TEXT.x, 0.22)
	var i := 0
	for d in ds:
		var sort: String = works[d][0]
		var at := Vector2((TEXT.x / cols + 6.0) * (i / rows2), top + 6.0 + step * (i % rows2))
		var col: Color = {"good": Color(0.24, 0.38, 0.14), "poor": Color(0.55, 0.38, 0.12), "none": RUST}[sort]
		var tight := rows2 > 3
		put_icon(page, d, at + Vector2(2 if tight else 0, 3), (32.0 if tight else 36.0) if cols == 2 else 30.0, Color(col, 0.95))
		var wide := 214.0 if cols == 2 else 138.0
		var inset := 46.0 if cols == 2 else 38.0
		put_text(page, works_name(d), at + Vector2(inset, -5 if tight else -2), wide, one_line(works_name(d), "AlegreyaSans-Bold", 18 if tight else 20, wide - 10.0), {"font": "AlegreyaSans-Bold"})
		put_text(page, str(works[d][1]), at + Vector2(inset, 14 if tight else 21), wide, one_line(str(works[d][1]), "Alegreya", 17 if tight else 19, wide - 4.0), {"col": col})
		i += 1

func _unmet_page(page: Control, kind: String) -> void:
	var y := put_title(page, "?")
	put_wash(page, Rect2(76, y + 30, 380, 310), Color(0.40, 0.33, 0.28, 0.38), 2.0 + float(absi(kind.hash()) % 70))
	put_beast(page, _beast_pic(kind), Rect2(116, y + 60, 300, 250), "dark", {"col": Color(1, 1, 1, 0.80)})
	put_text(page, "?", Vector2(116, y + 118), 300, 110, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.95, 0.90, 0.78, 0.92)})
	put_hand(page, "Something out there that has not come ashore yet. When it does, I will draw it properly.", Vector2(40, y + 370), TEXT.x - 80, 30.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": NIGHT_INK})

# ---------- Islands ----------
# where each island lies on the Keeper's chart of the bay (0 to 1 across and down)
const BEARINGS := {"reef": Vector2(0.755, 0.690), "wreck": Vector2(0.790, 0.430), "gulls": Vector2(0.500, 0.880),
	"garden": Vector2(0.690, 0.150), "drowned": Vector2(0.250, 0.150)}
const HOME_AT := Vector2(0.200, 0.600)
# the same bay drawn again once there are seven islands to fit on it
const BEARINGS_2 := {"drowned": Vector2(0.200, 0.130), "garden": Vector2(0.515, 0.125), "heron": Vector2(0.515, 0.455), "gulls": Vector2(0.515, 0.820),
	"wreck": Vector2(0.835, 0.150), "reef": Vector2(0.835, 0.470), "cove": Vector2(0.835, 0.800)}

# and once more, smaller, for nine
const BEARINGS_3 := {"stormhead": Vector2(0.170, 0.095), "drowned": Vector2(0.500, 0.095), "garden": Vector2(0.830, 0.095), "kites": Vector2(0.500, 0.340), "wreck": Vector2(0.830, 0.340),
	"heron": Vector2(0.500, 0.585), "reef": Vector2(0.830, 0.585), "gulls": Vector2(0.500, 0.830), "cove": Vector2(0.830, 0.830)}

# and a last time, for eleven
const BEARINGS_4 := {"stormhead": Vector2(0.125, 0.090), "stair": Vector2(0.375, 0.090), "drowned": Vector2(0.625, 0.090), "garden": Vector2(0.875, 0.090),
	"town": Vector2(0.375, 0.335), "kites": Vector2(0.625, 0.335), "wreck": Vector2(0.875, 0.335), "heron": Vector2(0.625, 0.580), "reef": Vector2(0.875, 0.580),
	"gulls": Vector2(0.625, 0.825), "cove": Vector2(0.875, 0.825)}

# and smaller again, for everything out past the edge of the old charts
const BEARINGS_5 := {"winter": Vector2(0.100, 0.075), "stormhead": Vector2(0.300, 0.075), "stair": Vector2(0.500, 0.075), "drowned": Vector2(0.700, 0.075), "garden": Vector2(0.900, 0.075),
	"theatre": Vector2(0.100, 0.270), "town": Vector2(0.300, 0.270), "bones": Vector2(0.500, 0.270), "kites": Vector2(0.700, 0.270), "wreck": Vector2(0.900, 0.270),
	"mangrove": Vector2(0.300, 0.465), "heron": Vector2(0.500, 0.465), "reef": Vector2(0.700, 0.465), "moonwell": Vector2(0.900, 0.465),
	"pear": Vector2(0.300, 0.660), "gulls": Vector2(0.500, 0.660), "cove": Vector2(0.700, 0.660), "abbey": Vector2(0.900, 0.660), "yard": Vector2(0.700, 0.855)}
const HOME_FAR := Vector2(0.105, 0.560)

static func _bearing(lid: String) -> Vector2:
	var n := Levels.known().size()
	return BEARINGS_5[lid] if n > 11 else BEARINGS_4[lid] if n > 9 else BEARINGS_3[lid] if n > 7 else (BEARINGS_2[lid] if n > 5 else BEARINGS[lid])
# what is drawn on a chart, for each kind of set piece in Levels
const SEA_PALE := Color(0.60, 0.72, 0.66)        # the sea on the chart of the bay, for behind the names
const LANDMARKS := {"arch": 25.0, "hull": 44.0, "mast": 34.0, "nest": 22.0, "column": 22.0, "statue": 36.0, "broken_light": 46.0,
	"buoy_light": 34.0, "tree": 26.0, "pier": 26.0, "claw_shell": 30.0, "burnt_boat": 32.0, "heron_light": 46.0, "upturned": 28.0, "tent": 26.0, "fire_pit": 26.0, "skull_gate": 28.0,
	"mill": 42.0, "kite_shed": 32.0, "wind_harp": 32.0, "stump": 44.0, "lost_house": 32.0, "bell_frame": 28.0, "town_house": 24.0, "town_tower": 40.0, "well": 20.0, "crystals": 22.0, "obelisk": 20.0,
	"winter_cabin": 32.0, "ice_cave": 32.0, "shell_stage": 36.0, "lookout": 34.0, "whale_house": 36.0, "whale_ribs": 30.0, "moon_well": 34.0, "pear_tree": 44.0, "rose_window": 38.0, "ship_bow": 34.0, "yard_shed": 32.0, "yard_crane": 32.0,
	"beach_camp": 26.0, "stone_face": 28.0}
const FOUND_MARKS := {"note": "Notes", "chest": "Chests", "lantern": "Old lanterns", "pet": "Friends", "chart": "Charts", "key": "Keys", "look": "Views", "sight": "Sights drawn"}

static var _lands := {}

# an island without the hidden place that stands off the edge of it
static func flat(lid: String) -> Dictionary:
	var d: Dictionary = Levels.DEFS[lid]
	if not d.has("view"):
		return d
	d = d.duplicate()
	d["rect"] = d.view
	return d

# the heights of an island as a picture, from the same shapes the island is built from
static func land(lid: String) -> Texture2D:
	if _lands.has(lid):
		return _lands[lid]
	var g := Levels.terrain(flat(lid))
	var img := Image.create_from_data(int(g.nx), int(g.nz), false, Image.FORMAT_RF, (g.h as PackedFloat32Array).to_byte_array())
	img.convert(Image.FORMAT_RH)
	_lands[lid] = ImageTexture.create_from_image(img)
	return _lands[lid]

# things that are found once on an island, and how many of them have been
static func finds(lid: String) -> Array:
	return Places.def(lid).items.filter(func(it): return it.has("id") and not it.t in ["turn", "xmark"])

static func is_found(lid: String, it: Dictionary) -> bool:
	if it.t == "pet" and G.has_pet(str(it.pet)):
		return true
	return str(it.id) in G.state.get("levels", {}).get(lid, {}).get("done", [])

static func found_on(lid: String) -> int:
	return finds(lid).filter(func(it): return is_found(lid, it)).size()

# ---------- the sketchbook, and the maps with crosses on ----------
func _sketches() -> Array:
	var out: Array = [_maps_page]
	for lid in Levels.known():
		if not Places.sights(lid).is_empty():
			out.append(_sketch_page.bind(lid))
	return out

func _sketch_page(page: Control, lid: String) -> void:
	var all := Places.sights(lid)
	var got: int = all.filter(func(s): return Places.has_drawn(lid, s[0])).size()
	var sub := "Every bit of it." if got == all.size() else ("%s of %s so far." % [_count(got, true) if got > 0 else "None", _count(all.size())])
	var y := put_title(page, str(Levels.DEFS[lid].name), sub) + 4.0
	var step := (TEXT.y - y) / all.size()
	var ph := minf(112.0, step - 8.0)
	for s in all:
		var own := Places.has_drawn(lid, s[0])
		var r := Rect2(0, y, ph * 1.5, ph)
		_put_sketch(page, str(s[0]), r, own)
		var x := r.size.x + 18.0
		var w := TEXT.x - x
		if own:
			var yy := put_text(page, str(s[4]), Vector2(x, y), w, one_line(str(s[4]), "Cinzel", 20, w), {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)})
			put_hand(page, str(s[5]), Vector2(x, yy), w, _fit(str(s[5]), "girl", w, y + ph + 5.0 - yy, 24.0, 1.08, 16.0), {"hand": "girl", "lead": 1.08})
		else:
			put_text(page, "Not drawn yet", Vector2(x, y + 6), w, 20, {"font": "Cinzel", "col": Color(BROWN, 0.75)})
			put_hand(page, "Inside the hidden place." if s.size() > 6 else "Somewhere on the island.", Vector2(x, y + 36), w, 24.0, {"lead": 1.12, "col": Color(UI.INK, 0.7)})
		y += step

# a drawing on its own piece of paper, or the empty corners where one is going to go
func _put_sketch(page: Control, sid: String, r: Rect2, own: bool) -> void:
	if own:
		put_pic(page, Places.sketch(sid), r)
		return
	var c := Control.new()
	c.position = r.position
	c.size = r.size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func():
		var k := 16.0
		var ink := Color(0.36, 0.22, 0.10, 0.55)
		for e in [[Vector2.ZERO, 1, 1], [Vector2(r.size.x, 0), -1, 1], [Vector2(0, r.size.y), 1, -1], [r.size, -1, -1]]:
			c.draw_line(e[0], e[0] + Vector2(k * e[1], 0), ink, 2.0, true)
			c.draw_line(e[0], e[0] + Vector2(0, k * e[2]), ink, 2.0, true)
		c.draw_rect(Rect2(Vector2(4, 4), r.size - Vector2(8, 8)), Color(0.36, 0.22, 0.10, 0.06)))
	page.add_child(c)
	put_pic(page, art("m_f_sight", 34.0), Rect2(r.position + r.size * 0.5 - Vector2(17, 17), Vector2(34, 34)), {"col": Color(1, 1, 1, 0.35)})

# the map of one treasure: the island, and a cross
static func treasure_map(src: String, wide: float) -> Control:
	var t: Dictionary = Places.TREASURE[src]
	var lid := str(t.isle)
	var d := flat(lid)
	var rect: Rect2 = d.rect
	var s := Vector2(wide, wide * rect.size.y / rect.size.x)
	var c := ColorRect.new()
	c.custom_minimum_size = s
	c.size = s
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = _mat("", CHART, {"land": land(lid), "size": s, "known": 1.0, "seed": float(absi(src.hash()) % 60), "mini_map": 0.0}, false)
	for pc in d.pieces:
		var k := str(pc.k)
		if LANDMARKS.has(k):
			var z: float = LANDMARKS[k] * (0.6 + 0.4 * float(pc.get("s", 1.0))) * wide / 532.0
			var p: Vector2 = (Vector2(pc.p.x, pc.p.z) - rect.position) / rect.size * s
			var q := TextureRect.new()
			q.texture = art("m_" + k, z)
			q.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			q.position = p - Vector2(z * 0.5, z * 0.82)
			q.size = Vector2(z, z)
			q.mouse_filter = Control.MOUSE_FILTER_IGNORE
			c.add_child(q)
	var x := TextureRect.new()
	var xs := 40.0 * wide / 532.0 + 6.0
	x.texture = art("x_dug" if Places.dug(src) else "x_here", xs)
	x.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	x.position = ((t.p as Vector2) - rect.position) / rect.size * s - Vector2(xs, xs) * 0.5
	x.size = Vector2(xs, xs)
	x.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(x)
	return c

# the maps that have not led anywhere yet, and what the others led to
func _maps_page(page: Control) -> void:
	var maps := Places.maps()
	var to_dig := maps.filter(func(m): return not Places.dug(m))
	var had := maps.filter(func(m): return Places.dug(m))
	var sub := "%d of %d drawn. " % [Places.drawn(), Places.all_sights()]
	sub += "Nobody has left us a map yet." if maps.is_empty() else ("%s to dig up." % (_count(to_dig.size(), true) + (" treasure" if to_dig.size() == 1 else " treasures")) if not to_dig.is_empty() else "Every cross dug up, so far.")
	var y := put_title(page, "Drawings and Maps", sub) + 2.0
	_put_gauge(page, Rect2(0, y, TEXT.x, 16), float(Places.drawn()) / Places.all_sights())
	y += 24.0
	for p in Places.PRIZES:
		if Places.drawn() < int(p.n):
			y = put_text(page, "At %d drawings there is something to be had for it." % int(p.n), Vector2(0, y), TEXT.x, 18, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN}) + 4.0
			break
	if maps.is_empty():
		put_hand(page, "There is a hidden place on every island. That is where people leave maps.", Vector2(40, y + 90), TEXT.x - 80, 31.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(UI.INK, 0.85), "hand": "girl"})
		return
	for m in to_dig.slice(0, 2):
		var c := treasure_map(m, 224.0)
		c.position = Vector2(0, y)
		page.add_child(c)
		var x := 240.0
		var yy := put_text(page, str(Levels.DEFS[Places.TREASURE[m].isle].name), Vector2(x, y + 6), TEXT.x - x, 21, {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)}) + 2.0
		yy = put_hand(page, str(Places.TREASURE[m].clue), Vector2(x, yy), TEXT.x - x, 25.0, {"lead": 1.12}) + 2.0
		put_text(page, "From %s." % in_words(str(Levels.DEFS[m].name)), Vector2(x, yy), TEXT.x - x, 17, {"col": BROWN})
		y += 182.0
	if to_dig.size() > 2:
		y = put_text(page, "And %s more." % _count(to_dig.size() - 2), Vector2(0, y), TEXT.x, 18, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN}) + 2.0
	if had.is_empty():
		return
	put_line(page, y + 2.0)
	y += 8.0
	var step := minf(46.0, (TEXT.y - y) / ceilf(had.size() / 2.0))
	for i in had.size():
		var t: Dictionary = Places.TREASURE[had[i]]
		var at := Vector2((TEXT.x * 0.5 + 6.0) * (i % 2), y + step * (i / 2))
		var w := TEXT.x * 0.5 - 8.0
		put_text(page, str(t.what), at, w, one_line(str(t.what), "Cinzel", 17, w), {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)})
		put_text(page, str(t.does), at + Vector2(0, 20), w, one_line(str(t.does), "Alegreya", 15, w) if step < 44.0 else 15, {"col": BROWN})

func _islands() -> Array:
	var out: Array = [_bay_page]
	for lid in Levels.known():
		out.append(_island_page.bind(lid))
	return out

func _put_chart(page: Control, lid: String, r: Rect2, known: float, mini_map := false) -> void:
	var c := ColorRect.new()
	c.position = r.position
	c.size = r.size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = _mat("", CHART, {"land": land(lid), "size": r.size, "known": known, "seed": float(absi(lid.hash()) % 60), "mini_map": 1.0 if mini_map else 0.0}, false)
	page.add_child(c)

# the whole bay, with every island on it
func _bay_page(page: Control) -> void:
	var been: int = Levels.known().filter(func(l): return G.explored(l)).size()
	var sub := "Every one of them walked, end to end." if been == Levels.known().size() else ("Nobody has rowed out yet." if been == 0 else "%s of %s walked so far." % [_count(been, true), _count(Levels.known().size())])
	var y := put_title(page, "The Bay", sub)
	var sea := Rect2(0, y, TEXT.x, TEXT.y - y)
	var c := ColorRect.new()
	c.position = sea.position
	c.size = sea.size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = _mat("sea", SEA, {"size": sea.size})
	page.add_child(c)
	var at := func(p: Vector2) -> Vector2: return sea.position + p * sea.size
	var many: bool = Levels.known().size() > 11
	var home: Vector2 = at.call(HOME_FAR if many else HOME_AT)
	# the way the boat goes
	var lines := Control.new()
	lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lines.draw.connect(func():
		for lid in Levels.known():
			var to: Vector2 = at.call(_bearing(lid))
			var bend := (home + to) * 0.5 + (to - home).orthogonal() * 0.10
			var on := G.explored(lid)
			var steps := 46
			for i in range(4, steps - 5):
				if i % 2 == 0:
					var a := home.lerp(bend, float(i) / steps).lerp(bend.lerp(to, float(i) / steps), float(i) / steps)
					var j := float(i + 1) / steps
					var b := home.lerp(bend, j).lerp(bend.lerp(to, j), j)
					lines.draw_line(a, b, Color(0.55, 0.18, 0.10, 0.85 if not many else 0.40) if on else Color(0.24, 0.16, 0.10, 0.35 if not many else 0.20), 2.0 if not many else 1.6, true))
	page.add_child(lines)
	put_pic(page, art("serpent", 122.0), Rect2(at.call(Vector2(0.35, 0.335) if Levels.known().size() < 10 else (Vector2(0.275, 0.790) if not many else Vector2(0.290, 0.850))), Vector2(122, 49)))
	put_pic(page, art("rose", 96.0), Rect2(at.call(Vector2(0.045, 0.795)), Vector2(96, 96)))
	put_pic(page, art("m_home", 64.0), Rect2(home - Vector2(32, 44), Vector2(64, 64)))
	put_text(page, "Home", home + Vector2(-60, 20), 120, 20, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER})
	for lid in Levels.known():
		var p: Vector2 = at.call(_bearing(lid))
		var on := G.explored(lid)
		var from := int(Levels.DEFS[lid].from_day)
		var open := int(G.state.day) >= from
		var s := Vector2(136, 104) if Levels.known().size() < 8 else (Vector2(118, 90) if Levels.known().size() < 10 else (Vector2(108, 82) if not many else Vector2(90, 68)))
		_put_chart(page, lid, Rect2(p - s * 0.5, s), 1.0 if on else 0.0, true)
		var w := 190.0 if s.x > 120.0 else (170.0 if s.x > 110.0 else (130.0 if not many else 108.0))
		var called := str(Levels.DEFS[lid].name) if s.x > 110.0 else str(Levels.DEFS[lid].name).trim_prefix("The ").replace("Abbey of the Round Window", "Round Window")
		if many:
			called = called.trim_prefix("Mangrove ")
		var yy := put_text(page, called, p + Vector2(-w * 0.5, s.y * 0.5 - (9.0 if s.x > 120.0 else 4.0)), w, 19 if s.x > 120.0 else one_line(called, "Cinzel", 17 if not many else 15, w - (4.0 if not many else 17.0)), {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "halo": SEA_PALE, "col": UI.INK if open or on else Color(UI.INK, 0.62)})
		var done := on and found_on(lid) >= finds(lid).size()
		var note := "%d of %d found" % [found_on(lid), finds(lid).size()] if not done else "all found"
		if not on:
			note = ("Not explored yet" if not many else "Not yet") if open else "Fog, until day %d" % from
		put_text(page, note, Vector2(p.x - w * 0.5, yy - 4), w, 18 if not many else 15, {"align": HORIZONTAL_ALIGNMENT_CENTER, "halo": SEA_PALE, "col": Color(0.10, 0.34, 0.24) if done else (BROWN if on or open else Color(BROWN, 0.75))})

func _island_page(page: Control, lid: String) -> void:
	var def: Dictionary = flat(lid)
	var on := G.explored(lid)
	var open := int(G.state.day) >= int(def.from_day)
	var trips := int(G.state.get("levels", {}).get(lid, {}).get("visits", 0))
	var sub := "The way opens on day %d." % int(def.from_day)
	if open or on:
		sub = "Open since day %d. " % int(def.from_day)
		sub += "Nobody has been yet." if trips == 0 else ("Visited once." if trips == 1 else ("Visited twice." if trips == 2 else "Visited %s times." % _count(trips)))
	var y := put_title(page, str(def.name), sub) + 2.0
	var r := Rect2(0, y, TEXT.x, TEXT.x * 52.0 / 68.0)
	_put_chart(page, lid, r, 1.0 if on else 0.0)
	var rect: Rect2 = def.rect
	var spot := func(p: Vector2) -> Vector2: return r.position + (p - rect.position) / rect.size * r.size
	if on:
		for pc in def.pieces:
			var k := str(pc.k)
			if LANDMARKS.has(k):
				var s: float = LANDMARKS[k] * (0.6 + 0.4 * float(pc.get("s", 1.0)))
				var p: Vector2 = spot.call(Vector2(pc.p.x, pc.p.z))
				put_pic(page, art("m_" + k, s), Rect2(p - Vector2(s * 0.5, s * (0.5 if k == "pier" else 0.82)), Vector2(s, s)))
		for it in finds(lid):
			if is_found(lid, it):
				if it.get("room", false):
					continue
				var p: Vector2 = spot.call(it.p)
				_put_mark(page, "m_f_" + str(it.t), p)
		for src in Places.maps():
			if Places.TREASURE[src].isle == lid:
				put_pic(page, art("x_here" if not Places.dug(src) else "x_dug", 34.0), Rect2(spot.call(Places.TREASURE[src].p) - Vector2(17, 17), Vector2(34, 34)))
		if game.hud.exploring:
			for ch in game.get_children():
				if ch is Expedition and ch.id == lid and not ch.in_room:
					var gp: Vector2 = spot.call(Vector2(ch.girl.position.x, ch.girl.position.z))
					put_pic(page, art("here", 40.0), Rect2(gp - Vector2(20, 38), Vector2(40, 40)))
	else:
		var line := "Nobody has walked this one yet. The fog keeps the rest to itself." if open else "Still lost in the fog."
		put_hand(page, line, Vector2(70, r.position.y + r.size.y * 0.40), TEXT.x - 140, 31.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(UI.INK, 0.85)})
	y = r.end.y + 1.0
	# how much of it has been found
	var all := finds(lid).size()
	var got := found_on(lid)
	put_text(page, "%d of %d found" % [got, all], Vector2(0, y), 176, one_line("%d of %d found" % [got, all], "Cinzel", 23, 172.0), {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)})
	_put_gauge(page, Rect2(182, y + 8, TEXT.x - 184, 18), float(got) / maxf(1.0, all))
	y += 33.0
	var sorts := {}
	for it in finds(lid):
		var s: Array = sorts.get(it.t, [0, 0])
		s[1] += 1
		if is_found(lid, it):
			s[0] += 1
		sorts[it.t] = s
	var i := 0
	for t in ["note", "lantern", "chest", "sight", "pet", "chart", "key", "look"]:
		if not sorts.has(t):
			continue
		var at := Vector2((TEXT.x / 3.0) * (i % 3), y + 33.0 * (i / 3))
		put_pic(page, art("m_f_" + t, 30.0), Rect2(at, Vector2(29, 29)), {"col": Color(1, 1, 1, 1.0 if sorts[t][0] > 0 else 0.45)})
		put_text(page, "%s %d/%d" % [FOUND_MARKS[t], sorts[t][0], sorts[t][1]], at + Vector2(38, 2), TEXT.x / 3.0 - 40, 19, {"col": UI.INK if sorts[t][0] > 0 else Color(BROWN, 0.8)})
		i += 1
	y = minf(y + 33.0 * ceilf(i / 3.0) + 2.0, TEXT.y - 27.0)
	if on and Folk.word(lid) != "":
		put_text(page, Folk.word(lid), Vector2(0, y), TEXT.x, 18, {"font": "AlegreyaSans-Bold", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.12, 0.36, 0.35)})
	elif def.get("danger", false):
		put_text(page, Keys.say("Raiders walk about here by day. {lantern} raises the lantern, and they do not like it." if lid == "cove" else "Corrupted creatures walk here even by day. {lantern} raises the lantern."), Vector2(0, y), TEXT.x, 18, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": RUST})
	elif on and got < all:
		put_text(page, "Salvage, sea glass and buried things come back every day.", Vector2(0, y), TEXT.x, 18, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN})

static func _put_mark(page: Control, name: String, p: Vector2) -> void:
	var c := Control.new()
	c.position = p
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func():
		c.draw_circle(Vector2(1, 2), 16.0, Color(0.15, 0.08, 0.02, 0.28), true, -1.0, true)
		c.draw_circle(Vector2.ZERO, 15.0, Color(0.985, 0.945, 0.830), true, -1.0, true)
		c.draw_arc(Vector2.ZERO, 15.0, 0, TAU, 40, Color(0.36, 0.22, 0.10), 1.8, true))
	page.add_child(c)
	put_pic(page, art(name, 20.0), Rect2(p - Vector2(10, 10), Vector2(20, 20)))

# a measure drawn in ink
static func _put_gauge(page: Control, r: Rect2, k: float) -> void:
	var c := Control.new()
	c.position = r.position
	c.size = r.size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func():
		var sb := StyleBoxFlat.new()
		sb.set_corner_radius_all(int(r.size.y * 0.5))
		sb.bg_color = Color(0.36, 0.22, 0.10, 0.14)
		c.draw_style_box(sb, Rect2(Vector2.ZERO, r.size))
		if k > 0.0:
			sb.bg_color = Color(0.80, 0.55, 0.18, 0.95)
			c.draw_style_box(sb, Rect2(0, 0, maxf(r.size.y, r.size.x * k), r.size.y))
		sb.draw_center = false
		sb.border_color = Color(0.36, 0.22, 0.10, 0.95)
		sb.set_border_width_all(2)
		c.draw_style_box(sb, Rect2(Vector2.ZERO, r.size)))
	page.add_child(c)

# ---------- Nights ----------
const ROWS := 10
const WEATHER := {"fog": "fog", "storm": "storm", "swarm": "swarm", "spring": "spring", "snuffers": "snuffers", "ironshell": "ironshell",
	"raiders": "raiders", "calm": "calm", "boss": "boss", "fires": "flames", "blackout": "dark", "queen": "raiders", "gale": "gale", "hollow": "boss", "toll": "bell", "shards": "shards", "keeper": "boss", "snow": "snow", "twin": "twin",
	"whale": "boss", "puppeteer": "boss", "walkingtree": "boss", "organfish": "boss", "serpent": "boss", "moonammonite": "boss", "galebird": "boss", "lionship": "boss", "steamer": "boss", "falselight": "boss"}

static func night_entry(d: int) -> Dictionary:
	for e in G.state.get("night_log", []):
		if int(e.d) == d:
			return e
	return {}

func _nights() -> Array:
	var last := maxi(G.CHAPTER_DAYS * G.chapter(int(G.state.day)), int(G.state.day))
	var out: Array = []
	for i in range(1, last + 1, ROWS):
		out.append({"build": _night_page.bind(i), "days": [i, i + ROWS - 1]})
	return out

func _night_page(page: Control, from: int) -> void:
	var today := int(G.state.day)
	var y := 0.0
	if from == 1:
		var won := mini(today - 1, int(G.state.nights_won))
		y = put_title(page, "Nights", "The light has not gone out yet." if won == 0 else "%s kept, and the light still burning." % _count(won, true)) - 4.0
	else:
		y = put_title(page, "Nights %d to %d" % [from, from + ROWS - 1]) + 26.0
	var h := (TEXT.y - y) / ROWS
	for i in ROWS:
		_put_night(page, from + i, y, h, today)
		if i < ROWS - 1:
			put_line(page, y + h - 1.0, 54.0, TEXT.x, 0.16)
		y += h

func _put_night(page: Control, d: int, y: float, h: float, today: int) -> void:
	var tonight := d == today
	var past := d < today
	if tonight:
		var c := Control.new()
		c.position = Vector2(-10, y + 1)
		c.size = Vector2(TEXT.x + 20, h - 3)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.draw.connect(func():
			var sb := StyleBoxFlat.new()
			sb.bg_color = Color(0.93, 0.70, 0.28, 0.28)
			sb.border_color = Color(0.58, 0.34, 0.10, 0.85)
			sb.set_border_width_all(2)
			sb.set_corner_radius_all(9)
			c.draw_style_box(sb, Rect2(Vector2.ZERO, c.size)))
		page.add_child(c)
	var ink := UI.INK if past or tonight else Color(UI.INK, 0.45)
	put_text(page, str(d), Vector2(0, y + h * 0.5 - 17), 42, 25, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": ink})
	if not past and not tonight:
		put_text(page, "?", Vector2(58, y + h * 0.5 - 14), 40, 21, {"font": "Cinzel", "col": ink})
		for x in range(96, int(TEXT.x) - 8, 14):
			put_line(page, y + h * 0.5 + 6.0, x, x + 3.0, 0.40)
		return
	var ni := Nights.info(d)
	var mods: Array = ni.mods.filter(func(m): return WEATHER.has(m))
	if mods.is_empty():
		mods = ["clear"]
	var x := 54.0
	for m in mods:
		put_icon(page, WEATHER.get(m, "clear"), Vector2(x, y + h * 0.5 - 15), 30.0, Color(BROWN, 0.95))
		x += 33.0
	x = maxf(x + 6.0, 96.0) if mods.size() < 3 else x + 6.0
	var w := TEXT.x - 92.0 - x
	put_text(page, str(ni.name), Vector2(x, y + h * 0.5 - 25), w, 21, {"font": "AlegreyaSans-Bold"})
	var e := night_entry(d)
	var under := ""
	if tonight:
		under = "Tonight. " + (Nights.mod_names(d) if Nights.mod_names(d) != "" else ("Nothing in the water." if G.is_calm(d) else "A clear night."))
	elif G.is_calm(d):
		under = "Nothing came. We slept."
	elif e.is_empty():
		under = "No notes kept for this one."
	else:
		under = "%d sent back." % int(e.sent)
		if str(e.best) != "":
			under += " Best: %s." % str(Nights.SRC_NAMES.get(e.best, e.best)).to_lower().replace("fog bells", "Fog Bells").replace("beacon lamps", "Beacon Lamps")
	put_text(page, under, Vector2(x, y + h * 0.5 - 1), w, 18, {"col": BROWN})
	if past and not G.is_calm(d) and not e.is_empty():
		var lost := int(e.lost)
		put_text(page, "none" if lost == 0 else str(lost), Vector2(TEXT.x - 88, y + h * 0.5 - 24), 84, 23, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.24, 0.38, 0.14) if lost == 0 else RUST})
		put_text(page, "Light lost", Vector2(TEXT.x - 88, y + h * 0.5 + 2), 84, 17, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN})

# ---------- The Keeper's requests ----------
func _asks() -> Array:
	var done: Array = G.state.get("requests_done", [])
	var out: Array = [_ask_page]
	var first := 11
	out.append(_asked_page.bind(maxi(0, done.size() - first), done.size()))
	var left := done.size() - first
	while left > 0:
		out.append(_asked_page.bind(maxi(0, left - first), left))
		left -= first
	return out

func _ask_page(page: Control) -> void:
	var n: int = G.state.get("requests_done", []).size()
	var y := put_title(page, "Requests", "Small things. They add up.") + 4.0
	var q := Requests.today()
	put_wash(page, Rect2(-8, y, 200, 266), Color(0.72, 0.58, 0.30, 0.42), 11.0)
	put_beast(page, "keeper_cheer" if q.get("done", false) else "keeper_front", Rect2(4, y + 6, 172, 250))
	var x := 200.0
	var w := TEXT.x - x
	var note := Rect2(x - 6, y + 4, w + 10, 252)
	_put_paper(page, note, PAPERS.copy, 21.0)
	if q.is_empty():
		var why := "Nothing today. Settle in, look about. I will have something for you tomorrow." if int(G.state.day) == 1 else "Nothing small today. Today is a big day."
		put_hand(page, why, note.position + Vector2(20, 60), note.size.x - 40, 30.0)
	else:
		put_hand(page, str(q.says), note.position + Vector2(20, 14), note.size.x - 40, _fit(str(q.says), "keeper", note.size.x - 40, 128.0, 30.0), {"lead": 1.2})
		put_line(page, note.position.y + 152, note.position.x + 20, note.end.x - 20, 0.3)
		put_text(page, str(q.goal), note.position + Vector2(20, 158), note.size.x - 40, 21, {"font": "AlegreyaSans-Bold"})
		var state := "Done. Thank you." if q.done else ("Not today, then. Never mind." if q.lost else ("%d of %d so far" % [q.have, q.n] if int(q.n) > 1 else "Still to do"))
		put_text(page, state, note.position + Vector2(20, 214), note.size.x - 150, 19, {"col": Color(0.24, 0.38, 0.14) if q.done else (RUST if q.lost else BROWN)})
		_put_pay(page, q.pay, Vector2(note.end.x - 18, note.position.y + 206))
		if q.done:
			put_pic(page, art("seal", 76.0), Rect2(note.end.x - 66, note.position.y - 26, 76, 76), {"turn": 11})
	y += 288.0
	put_text(page, str(n), Vector2(0, y), TEXT.x, 66, {"font": "Cinzel", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.30, 0.17, 0.06)})
	put_text(page, "request done for the Keeper" if n == 1 else "requests done for the Keeper", Vector2(0, y + 76), TEXT.x, 21, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": BROWN})
	# a seal for each, up to a full row of ten
	var row := mini(10, n)
	for i in 10:
		var at := Vector2(TEXT.x * 0.5 - 235 + i * 47, y + 116)
		if i < row:
			put_pic(page, art("seal", 44.0), Rect2(at, Vector2(44, 44)), {"turn": (i * 37) % 24 - 12})
		else:
			var c := Control.new()
			c.position = at + Vector2(22, 22)
			c.mouse_filter = Control.MOUSE_FILTER_IGNORE
			c.draw.connect(func(): c.draw_arc(Vector2.ZERO, 17.0, 0, TAU, 40, Color(BROWN, 0.35), 1.6, true))
			page.add_child(c)
	var line := "Ask me again tomorrow." if n == 0 else ("Ten seals. I will need more wax." if n >= 10 else "A seal for each one. Fill the row and I will have to buy more wax.")
	put_hand(page, line, Vector2(10, y + 172), TEXT.x - 20, 27.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(UI.INK, 0.85)})

func _asked_page(page: Control, from: int, to: int) -> void:
	var y := put_title(page, "Done and Thanked For") + 8.0
	var done: Array = G.state.get("requests_done", [])
	if to <= from:
		put_hand(page, "Nothing here yet. It is a good clean page. Let us spoil it.", Vector2(50, y + 150), TEXT.x - 100, 31.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(UI.INK, 0.8)})
		return
	for i in range(to - 1, from - 1, -1):
		var e: Dictionary = done[i]
		put_text(page, "Day %d" % int(e.d), Vector2(0, y + 8), 76, 19, {"font": "Cinzel", "col": BROWN})
		put_hand(page, str(e.goal), Vector2(84, y + 2), TEXT.x - 130, _fit(str(e.goal), "keeper", TEXT.x - 130, 40.0, 27.0), {"lead": 1.3})
		put_icon(page, "tick", Vector2(TEXT.x - 34, y + 8), 26.0, Color(0.24, 0.38, 0.14))
		put_line(page, y + 46.0, 0.0, TEXT.x, 0.16)
		y += 50.0

# the largest size at which a piece of handwriting fits a height
static func _fit(text: String, hand: String, w: float, h: float, most: float, lead := 1.2, least := 20.0) -> float:
	var s := most
	while s > least and Pen.wrap(text, hand, s, w).size() * s * lead > h:
		s -= 1.0
	return s

static func _put_pay(page: Control, pay: Dictionary, right: Vector2) -> void:
	var x := right.x
	for k in pay:
		var t := "+%d" % int(pay[k])
		var w := UI.font("AlegreyaSans-Bold").get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x + 4.0
		x -= w
		put_text(page, t, Vector2(x, right.y), w, 24, {"font": "AlegreyaSans-Bold"})
		x -= 36.0
		put_pic(page, Art.tex("ui/icon_" + str(k)), Rect2(x, right.y - 2, 34, 34))
		x -= 10.0

# ---------- paper, leather and paint ----------
const NOISE := """
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
	float a = 0.5;
	float s = 0.0;
	for (int k = 0; k < 5; k++) {
		s += a * vn(p);
		p = p * 2.03 + 17.1;
		a *= 0.5;
	}
	return s;
}
"""

const PAPER := """
shader_type canvas_item;
uniform vec2 size = vec2(616.0, 728.0);
uniform float side = 1.0;
uniform float seed = 0.0;
//NOISE
void fragment() {
	vec2 q = UV * size;
	vec2 s = q + seed * 97.0;
	float outer = side > 0.0 ? size.x - q.x : q.x;
	float spine = side > 0.0 ? q.x : size.x - q.x;
	float e = min(outer, min(q.y, size.y - q.y));
	float rag = (fbm(s * 0.045) - 0.5) * 5.0 + (vn(s * 0.35) - 0.5) * 1.6;
	float cloud = fbm(s * 0.0065);
	float mott = fbm(s * 0.03 + 40.0);
	float fibre = vn(vec2(s.x * 0.55, s.y * 0.035)) * 0.5 + vn(vec2(s.x * 0.04, s.y * 0.6)) * 0.5;
	vec3 c = mix(vec3(0.850, 0.762, 0.598), vec3(0.930, 0.866, 0.734), smoothstep(0.28, 0.74, cloud * 0.65 + mott * 0.35));
	c *= 0.982 + 0.036 * fibre;
	// where a cup stood once, and an old damp patch
	vec2 cup = vec2(size.x * (0.25 + 0.5 * h21(vec2(seed, 3.0))), size.y * (0.2 + 0.6 * h21(vec2(seed, 7.0))));
	float ring = abs(length(q - cup) - 52.0 - (vn(s * 0.05) - 0.5) * 5.0);
	c = mix(c, vec3(0.66, 0.50, 0.30), (1.0 - smoothstep(0.0, 3.6, ring)) * 0.17 * step(0.62, h21(vec2(seed, 1.0))) * smoothstep(0.35, 0.7, fbm(s * 0.02)));
	float damp = fbm(s * 0.009 + 9.0);
	c = mix(c, c * vec3(0.93, 0.88, 0.78), smoothstep(0.60, 0.62, damp) * 0.55);
	// browned and worn at the edges
	float old = 1.0 - smoothstep(0.0, 70.0, e + rag * 5.0 + (mott - 0.5) * 46.0);
	c = mix(c, vec3(0.60, 0.44, 0.255), old * old * 0.62);
	// the page curves down into the spine
	c *= 1.0 - 0.52 * exp(-spine / 13.0) - 0.17 * exp(-spine / 60.0);
	c *= 1.0 + 0.04 * exp(-(spine - 130.0) * (spine - 130.0) / 4096.0);
	COLOR = vec4(c, smoothstep(0.2, 1.5, e - 2.2 + rag));
}
"""

const LEATHER := """
shader_type canvas_item;
uniform vec2 size = vec2(1280.0, 772.0);
//NOISE
float edge(vec2 p, float r) {
	vec2 d = abs(p - size * 0.5) - size * 0.5 + r;
	return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r;
}
void fragment() {
	vec2 q = UV * size;
	float d = -edge(q, 16.0);
	float grain = fbm(q * 0.22) * 0.6 + vn(q * 0.9) * 0.4;
	float big = fbm(q * 0.012);
	vec3 c = mix(vec3(0.050, 0.150, 0.165), vec3(0.105, 0.265, 0.275), smoothstep(0.25, 0.8, grain * 0.55 + big * 0.45));
	// light from the upper left on the rounded edge
	float lit = (1.0 - UV.y) * 0.6 + (1.0 - UV.x) * 0.4;
	float rim = 1.0 - smoothstep(0.0, 7.0, d);
	c = mix(c, c * (0.45 + 1.5 * lit), rim);
	// a pressed line with stitches
	float line = abs(d - 11.0);
	c *= 1.0 - 0.45 * (1.0 - smoothstep(0.8, 2.6, line));
	float along = (min(q.x, size.x - q.x) < min(q.y, size.y - q.y)) ? q.y : q.x;
	float st = smoothstep(0.28, 0.36, abs(fract(along / 13.0) - 0.5)) ;
	c = mix(vec3(0.80, 0.62, 0.32) * (0.7 + 0.3 * grain), c, max(st, smoothstep(0.6, 1.5, line)));
	COLOR = vec4(c, smoothstep(0.0, 1.2, d));
}
"""

const WASH := """
shader_type canvas_item;
uniform vec2 size = vec2(200.0);
uniform vec4 tint : source_color = vec4(0.5, 0.6, 0.6, 0.5);
uniform float seed = 1.0;
//NOISE
void fragment() {
	vec2 q = UV * size;
	vec2 p = (UV - 0.5) * 2.0;
	float n = fbm(q * 0.016 + seed * 31.0);
	float fine = fbm(q * 0.07 + seed * 13.0);
	float r = length(p * vec2(1.0, 1.04)) + (n - 0.5) * 0.95 + (fine - 0.5) * 0.16;
	float body = 1.0 - smoothstep(0.70, 0.745, r);
	// watercolour dries darker at its edge, and pools
	float rim = smoothstep(0.56, 0.73, r) * body;
	float pool = 0.42 + 0.42 * fbm(q * 0.022 + seed * 57.0) + 0.16 * vn(q * 0.8);
	COLOR = vec4(tint.rgb * (1.0 - 0.18 * rim), tint.a * body * clamp(pool + rim * 0.40, 0.0, 1.0));
}
"""

const PAINT := """
shader_type canvas_item;
uniform float dark = 0.0;
uniform float corrupt = 0.0;
//NOISE
vec3 to_hsv(vec3 c) {
	vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-6)), d / (q.x + 1e-6), q.x);
}
void fragment() {
	vec2 px = UV / TEXTURE_PIXEL_SIZE;
	vec4 c = texture(TEXTURE, UV);
	float a = smoothstep(0.35, 0.75, c.a);
	// an ink line round the shape
	vec2 o = max(fwidth(UV), TEXTURE_PIXEL_SIZE) * 1.5;
	float around = 0.0;
	for (int k = 0; k < 8; k++) {
		float an = float(k) * 0.7854;
		around = max(around, texture(TEXTURE, UV + vec2(cos(an), sin(an)) * o).a);
	}
	vec3 hsv = to_hsv(c.rgb);
	float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	vec3 col = c.rgb;
	// corrupted creatures hold no warm light: what glows on them glows violet
	float warm = smoothstep(0.03, 0.08, hsv.x) * (1.0 - smoothstep(0.17, 0.22, hsv.x));
	float teal = smoothstep(0.40, 0.45, hsv.x) * (1.0 - smoothstep(0.55, 0.60, hsv.x));
	float glow = smoothstep(0.72, 0.92, hsv.z) * smoothstep(0.25, 0.5, hsv.y) * max(warm, teal);
	vec3 sick = mix(mix(vec3(lum), col, 0.6) * vec3(0.84, 0.78, 0.90), vec3(0.60, 0.30, 0.95) * (0.55 + lum), glow);
	col = mix(col, sick, corrupt);
	// thin paint on paper: the lights let the page through, and the pigment gathers
	float grain = fbm(px * 0.05) * 0.7 + vn(px * 0.5) * 0.3;
	vec3 paper = vec3(0.905, 0.835, 0.690);
	col = mix(col, paper, (0.10 + 0.16 * smoothstep(0.35, 0.85, lum)) * (0.4 + grain) * (1.0 - glow * corrupt));
	col = mix(col, col * vec3(0.96, 0.90, 0.80), 0.6);
	vec3 ink = vec3(0.17, 0.10, 0.06);
	col = mix(ink, col, smoothstep(0.55, 0.98, c.a));
	vec3 shade = mix(vec3(0.20, 0.14, 0.12), vec3(0.30, 0.22, 0.18), grain);
	col = mix(col, shade, dark);
	float line = around * (1.0 - a);
	COLOR = vec4(mix(col, ink, line), max(a, smoothstep(0.35, 0.75, around) * 0.85)) * COLOR;
}
"""

const NOTEPAPER := """
shader_type canvas_item;
uniform vec2 size = vec2(300.0);
uniform vec4 tint : source_color = vec4(0.95, 0.9, 0.78, 1.0);
uniform vec4 torn = vec4(2.0);
uniform float seed = 0.0;
uniform float burn = 0.0;
uniform float damp = 0.0;
uniform float stone = 0.0;
uniform float line0 = 0.0;
uniform float line_h = 0.0;
const float M = 18.0;
//NOISE
float ragged(vec2 q, vec2 s) {
	float a = (fbm(s * 0.05) - 0.5) * 2.0 + (vn(s * 0.33) - 0.5) * 0.7;
	vec4 d = vec4(q.x - M, q.y - M, size.x - M - q.x, size.y - M - q.y);
	d += a * torn;
	return min(min(d.x, d.y), min(d.z, d.w));
}
void fragment() {
	vec2 q = UV * size;
	vec2 s = q + seed * 61.0;
	float d = ragged(q, s);
	float cloud = fbm(s * 0.012);
	float fine = vn(vec2(s.x * 0.5, s.y * 0.04)) * 0.5 + vn(s * 0.7) * 0.5;
	vec3 c = tint.rgb * (0.955 + 0.075 * cloud + 0.03 * (fine - 0.5));
	// old folds, and edges gone brown
	vec2 f = abs(q / size - vec2(0.5, 0.5)) * size;
	c *= 1.0 - (1.0 - stone) * 0.055 * (1.0 - smoothstep(0.0, 2.2, min(f.x, f.y)));
	c = mix(c, c * vec3(0.80, 0.68, 0.50), (1.0 - stone) * 0.55 * (1.0 - smoothstep(0.0, 26.0, d + (cloud - 0.5) * 30.0)));
	if (line_h > 0.0) {
		float l = abs(fract((q.y - line0) / line_h + 0.5) - 0.5) * line_h;
		c = mix(c, vec3(0.38, 0.52, 0.60), 0.30 * (1.0 - smoothstep(0.5, 1.4, l)) * step(line0 - line_h * 0.5, q.y));
		c = mix(c, vec3(0.70, 0.25, 0.20), 0.30 * (1.0 - smoothstep(0.5, 1.4, abs(q.x - M - 22.0))));
	}
	if (stone > 0.0) {
		float g = fbm(s * 0.09) * 0.6 + vn(s * 0.8) * 0.4;
		float crack = abs(fbm(s * 0.011 + 5.0) - 0.5);
		vec3 st = tint.rgb * (0.78 + 0.42 * g) * (1.0 - 0.35 * (1.0 - smoothstep(0.0, 0.006, crack)));
		// weathered face, bevelled edge lit from the upper left
		float up = smoothstep(16.0, 0.0, min(q.x - M, q.y - M)) - smoothstep(16.0, 0.0, min(size.x - M - q.x, size.y - M - q.y));
		st *= 1.0 + 0.24 * up;
		st = mix(st, vec3(0.33, 0.42, 0.36), 0.35 * smoothstep(0.56, 0.72, fbm(s * 0.02 + 31.0)));
		c = mix(c, st, stone);
	}
	if (damp > 0.0) {
		float w = fbm(s * 0.0085 + 3.0);
		float ring = 1.0 - smoothstep(0.0, 0.012, abs(w - 0.52));
		c = mix(c, c * vec3(0.86, 0.88, 0.86), damp * smoothstep(0.515, 0.525, w) * 0.65);
		c = mix(c, vec3(0.55, 0.47, 0.34), damp * ring * 0.38);
	}
	if (burn > 0.0) {
		vec2 from = vec2(size.x - M, size.y - M) - q;
		float far = min(from.x, from.y * 1.1) + (fbm(s * 0.03) - 0.5) * 44.0;
		c = mix(c, vec3(0.45, 0.27, 0.12), burn * 0.85 * (1.0 - smoothstep(6.0, 40.0, far)));
		c = mix(c, vec3(0.09, 0.055, 0.04), burn * (1.0 - smoothstep(-4.0, 13.0, far)));
		d = min(d, far + 7.0);
	}
	float a = smoothstep(0.0, 1.3, d);
	// lit upper edge, and the shadow it throws on the page
	c *= 1.0 + 0.10 * (1.0 - smoothstep(0.5, 2.5, d)) * (1.0 - stone);
	float sh = smoothstep(-9.0, 7.0, ragged(q - vec2(3.0, 5.0), s - vec2(3.0, 5.0))) * 0.34;
	COLOR = vec4(mix(vec3(0.13, 0.08, 0.03), c, a), max(a, sh));
}
"""

const SHAPE := """
shader_type canvas_item;
void fragment() { COLOR = vec4(COLOR.rgb, COLOR.a); }
"""

const SEA := """
shader_type canvas_item;
uniform vec2 size = vec2(532.0, 560.0);
//NOISE
void fragment() {
	vec2 q = UV * size;
	float d = min(min(q.x, q.y), min(size.x - q.x, size.y - q.y));
	float n = fbm(q * 0.013);
	float rag = d + (n - 0.5) * 60.0 + (vn(q * 0.09) - 0.5) * 9.0;
	float body = smoothstep(2.0, 7.0, rag);
	float rim = body * (1.0 - smoothstep(6.0, 20.0, rag));
	vec3 c = mix(vec3(0.56, 0.72, 0.66), vec3(0.30, 0.52, 0.55), smoothstep(0.30, 0.72, fbm(q * 0.008 + 11.0)));
	// little waves, here and there, as mapmakers draw them
	vec2 g = vec2(q.x / 46.0, q.y / 30.0);
	g.x += step(1.0, mod(g.y, 2.0)) * 0.5;
	vec2 id = floor(g);
	vec2 f = (fract(g) - 0.5) * vec2(46.0, 30.0);
	float w = abs(f.y - 2.2 * cos(f.x * 0.42) + 1.0);
	float wave = (1.0 - smoothstep(0.6, 1.5, w)) * step(abs(f.x), 11.0) * step(0.60, h21(id + 3.0));
	c = mix(c, vec3(0.12, 0.26, 0.29), wave * 0.55);
	COLOR = vec4(c * (1.0 - 0.14 * rim), body * (0.50 + 0.26 * fbm(q * 0.024 + 5.0) + 0.16 * rim));
}
"""

const CHART := """
shader_type canvas_item;
uniform sampler2D land : filter_linear, repeat_disable;
uniform vec2 size = vec2(532.0, 407.0);
uniform float known = 1.0;
uniform float seed = 0.0;
uniform float mini_map = 0.0;
//NOISE
float lift(vec2 uv) { return texture(land, clamp(uv, vec2(0.004), vec2(0.996))).r; }
float inked(float h, float at, float slope, float w) { return 1.0 - smoothstep(w * 0.5, w * 0.5 + 0.9, abs(h - at) / slope); }
void fragment() {
	vec2 q = UV * size;
	vec2 one = 1.0 / size;
	// an unsteady hand
	vec2 uv = UV + (vec2(vn(q * 0.07 + seed), vn(q * 0.07 + 40.0 + seed)) - 0.5) * 3.0 * one;
	float h = lift(uv);
	vec2 g = vec2(lift(uv + vec2(one.x * 1.5, 0.0)) - lift(uv - vec2(one.x * 1.5, 0.0)), lift(uv + vec2(0.0, one.y * 1.5)) - lift(uv - vec2(0.0, one.y * 1.5))) / 3.0;
	float slope = max(length(g), 0.006);
	float m = size.x / 68.0;
	float edge = min(min(q.x, q.y), min(size.x - q.x, size.y - q.y));
	float n = fbm(q * 0.016 + seed);
	float fine = fbm(q * 0.07 + seed * 3.0);
	float soft = mix(1.0, 0.45, mini_map);
	float frame = edge + (n - 0.5) * 62.0 * soft + (vn(q * 0.1 + seed) - 0.5) * 8.0 * soft;
	float body = smoothstep(2.0 * soft, 7.0 * soft, frame);
	float rim = body * (1.0 - smoothstep(6.0, 22.0, frame));
	vec3 ink = vec3(0.21, 0.13, 0.07);

	// the sea: paler over the shallows, with lines that follow the shore
	float deep = smoothstep(-0.15, -1.75, h);
	vec3 c = mix(vec3(0.60, 0.77, 0.69), vec3(0.29, 0.52, 0.55), deep);
	c = mix(c, c * 0.90, smoothstep(0.45, 0.75, fine));
	float a = body * (0.58 + 0.22 * fine + 0.18 * rim);
	float shore = max(max(inked(h, -0.42, slope, 0.6) * 0.50, inked(h, -0.85, slope, 0.5) * 0.34), inked(h, -1.35, slope, 0.4) * 0.22);
	c = mix(c, vec3(0.08, 0.24, 0.27), shore * (1.0 - mini_map * 0.5));
	a = max(a, shore * 0.7 * body);

	// the land: sand, then moss, then bare rock, shaded on the side away from the light
	float dry = smoothstep(-0.02, 0.07, h);
	float up = -(g.x + g.y) * m;
	vec3 sand = vec3(0.925, 0.810, 0.575);
	vec3 moss = vec3(0.645, 0.655, 0.360);
	vec3 rock = vec3(0.700, 0.635, 0.545);
	float steep = smoothstep(0.55, 1.5, length(g) * m);
	vec3 l = mix(sand, moss, smoothstep(0.75, 1.25, h + (n - 0.5) * 0.9));
	l = mix(l, rock, max(steep * 0.85, smoothstep(3.6, 5.5, h)));
	l *= 0.95 + 0.12 * fine;
	l = mix(l, vec3(1.0, 0.965, 0.87), clamp(up * 0.32, 0.0, 0.55));
	float dark = clamp(-up * 0.55, 0.0, 1.0);
	l *= 1.0 - 0.34 * dark;
	float hatch = 1.0 - smoothstep(0.18, 0.48, abs(fract((q.x - q.y * 0.55) / 4.2) - 0.5));
	l = mix(l, ink, hatch * smoothstep(0.25, 0.75, dark) * 0.55 * (1.0 - mini_map * 0.6));
	float step_line = inked(fract(h - 0.5), 0.5, slope, 0.4) * step(0.8, h) * (1.0 - mini_map);
	l = mix(l, ink, step_line * 0.24);
	c = mix(c, l, dry);
	a = mix(a, 0.94, dry * body);
	float coast = inked(h, 0.03, slope, mix(1.5, 1.0, mini_map));
	c = mix(c, ink, coast * 0.92);
	a = max(a, coast * body);

	// not walked yet: only a guess at it through the fog
	float veil = 1.0 - known;
	if (veil > 0.0) {
		float bank = fbm(q * 0.011 * mix(1.0, 3.0, mini_map) + seed * 2.0);
		float roll = fbm(q * 0.03 * mix(1.0, 2.4, mini_map) + vec2(bank * 3.0, seed));
		vec3 fog = mix(vec3(0.70, 0.70, 0.63), vec3(0.93, 0.89, 0.79), smoothstep(0.3, 0.7, roll * 0.6 + bank * 0.4));
		float dash = step(0.5, fract((q.x + q.y) / 11.0));
		vec3 g2 = mix(fog, ink, inked(h, 0.03, slope, 1.0) * dash * 0.30 * smoothstep(0.62, 0.38, bank));
		c = mix(c, g2, veil);
		a = mix(a, body * (0.62 + 0.30 * roll), veil);
	}
	c *= 1.0 - 0.12 * rim;
	COLOR = vec4(c, a);
}
"""

# ---------- drawings ----------
# Line drawings in SVG: size, what is drawn, and for the plain ink icons how thick the pen is. The
# icons are white here and get their colour where they are used; a 0 is a white drawing with its own pen.
const ART := {
	"feats": [Vector2(48, 48), '<path d="M15 4 L24 20 L33 4" /><circle cx="24" cy="30" r="13" fill="#fff" fill-opacity=".28"/><path d="M24 22 l2.6 5.2 5.8 .8 -4.2 4 1 5.7 -5.2 -2.7 -5.2 2.7 1 -5.7 -4.2 -4 5.8 -.8 Z"/>', 2.6],
	"notes": [Vector2(48, 48), '<path d="M10 40 Q9 24 9 9 Q20 7 31 9 L31 16"/><path d="M14 17 h11 M14 23 h9 M14 29 h6"/><path d="M42 8 C30 12 22 24 19 40 C28 38 38 28 42 8 Z M16 45 Q22 32 33 20" fill="#fff" fill-opacity=".28"/>', 3.0],
	"relics": [Vector2(48, 48), '<path d="M24 4 L28.5 19.5 L44 24 L28.5 28.5 L24 44 L19.5 28.5 L4 24 L19.5 19.5 Z" fill="#fff" fill-opacity=".28"/><circle cx="24" cy="24" r="4"/><path d="M11 11 l3 3 M37 11 l-3 3 M11 37 l3 -3 M37 37 l-3 -3"/>', 3.0],
	"beasts": [Vector2(48, 48), '<path d="M12 28 C12 19 18 16 24 16 C30 16 36 19 36 28 C36 34 30 37 24 37 C18 37 12 34 12 28 Z" fill="#fff" fill-opacity=".28"/><path d="M13 23 C6 21 4 15 7 8 C9 12 12 11 13 7 C17 12 16 18 15 21 M35 23 C42 21 44 15 41 8 C39 12 36 11 35 7 C31 12 32 18 33 21"/><path d="M12 31 L5 33 M13 34 L7 39 M36 31 L43 33 M35 34 L41 39"/><path d="M20 24 v2 M28 24 v2"/>', 3.0],
	"pets": [Vector2(48, 48), '<ellipse cx="17" cy="33" rx="9" ry="7.5" fill="#fff" fill-opacity=".28"/><ellipse cx="6.5" cy="23" rx="3" ry="4.3"/><ellipse cx="14" cy="17" rx="3.2" ry="4.6"/><ellipse cx="23" cy="19" rx="3.2" ry="4.5"/><path d="M27 12 C31 5 38 5 42 10 L46 6 L46 17 L42 13.5 C38 18 31 18 27 12 Z" fill="#fff" fill-opacity=".28"/><path d="M33 11 v.1"/>', 3.0],
	"people": [Vector2(48, 48), '<circle cx="17" cy="16" r="7" fill="#fff" fill-opacity=".28"/><path d="M4 41 C4 30 10 26 17 26 C24 26 30 30 30 41 Z" fill="#fff" fill-opacity=".28"/><circle cx="34" cy="20" r="5.5"/><path d="M34 29 C40 29 44 33 44 41"/>', 3.0],
	"isles": [Vector2(48, 48), '<path d="M5 36 C10 34 12 27 18 26 C24 22 32 24 35 29 C38 34 41 34 44 36" fill="#fff" fill-opacity=".28"/><path d="M27 25 C26 18 26 14 28 9 M28 9 C22 6 18 8 16 12 M28 9 C32 4 38 5 41 9 M28 9 C33 9 36 12 36 16 M28 9 C24 10 22 13 22 17"/><path d="M4 42 q5 -4 10 0 t10 0 t10 0 t10 0"/>', 3.0],
	"nights": [Vector2(48, 48), '<path d="M31 6 C20 8 13 16 14 26 C15 36 24 42 35 40 C28 36 24 30 24 22 C24 15 27 10 31 6 Z" fill="#fff" fill-opacity=".28"/><path d="M38 12 v6 M35 15 h6 M42 26 v4 M40 28 h4"/>', 3.0],
	"asks": [Vector2(48, 48), '<path d="M9 10 L36 7 L39 38 L12 41 Z" fill="#fff" fill-opacity=".28"/><circle cx="23" cy="9" r="3" fill="#fff"/><path d="M17 26 L22 31 L32 18"/>', 3.0],
	"clear": [Vector2(48, 48), '<path d="M31 6 C20 8 13 16 14 26 C15 36 24 42 35 40 C28 36 24 30 24 22 C24 15 27 10 31 6 Z" fill="#fff" fill-opacity=".28"/><path d="M38 12 v6 M35 15 h6 M42 26 v4 M40 28 h4"/>', 3.0],
	"fog": [Vector2(48, 48), '<path d="M6 14 q6 -5 12 0 t12 0 t12 0 M4 24 q6 -5 12 0 t12 0 t14 0 M8 34 q6 -5 12 0 t12 0 t10 0"/>', 3.0],
	"snow": [Vector2(48, 48), '<g stroke="#fff" stroke-width="3.4" stroke-linecap="round" fill="none"><path d="M24 5 V43 M7.5 14.5 L40.5 33.5 M40.5 14.5 L7.5 33.5"/><path d="M18 9 L24 15 L30 9 M18 39 L24 33 L30 39 M7 22 L15 19 L13 11 M41 26 L33 29 L35 37 M35 11 L33 19 L41 22 M13 37 L15 29 L7 26" stroke-width="2.6"/></g>'],
	"twin": [Vector2(48, 48), '<g fill="#fff"><path d="M22 6 A15 15 0 1 0 28 32 A12 12 0 0 1 22 6 Z"/><path d="M39 24 A10 10 0 1 0 43 41 A8 8 0 0 1 39 24 Z"/></g>'],
	"storm": [Vector2(48, 48), '<path d="M13 27 C5 27 5 16 13 16 C14 7 28 6 30 14 C38 12 43 18 40 24 C39 27 37 27 35 27" fill="#fff" fill-opacity=".28"/><path d="M26 20 L19 32 L26 32 L21 44"/><path d="M12 33 l-2 6 M34 33 l-2 6"/>', 3.0],
	"swarm": [Vector2(48, 48), '<path d="M7 18 a6 4.5 0 0 1 12 0 Z M29 14 a6 4.5 0 0 1 12 0 Z M18 36 a7 5.5 0 0 1 14 0 Z" fill="#fff" fill-opacity=".28"/><path d="M7 18 l-3 4 M19 18 l3 4 M29 14 l-3 4 M41 14 l3 4 M18 36 l-4 5 M32 36 l4 5 M22 37 v4 M28 37 v4 M8 12 l-3 -3 M18 12 l3 -3 M30 8 l-3 -3 M40 8 l3 -3 M19 30 l-4 -4 M31 30 l4 -4"/>', 3.0],
	"spring": [Vector2(48, 48), '<path d="M4 36 C10 36 11 30 13 24 C16 13 28 9 34 17 C38 23 34 29 29 27 C26 26 26 22 29 21 M4 42 q5 -4 10 0 t10 0 t10 0 t10 0 M29 27 C31 33 37 36 44 36" fill="none"/><path d="M42 18 v-12 M38 10 l4 -5 l4 5"/>', 3.0],
	"snuffers": [Vector2(48, 48), '<path d="M24 14 C16 4 5 6 5 14 C5 21 12 24 21 22 M24 14 C32 4 43 6 43 14 C43 21 36 24 27 22 M21 22 C14 24 11 30 14 34 C18 37 23 31 24 26 C25 31 30 37 34 34 C37 30 34 24 27 22" fill="#fff" fill-opacity=".28"/><path d="M24 13 v18 M23 12 q-2 -5 -6 -7 M25 12 q2 -5 6 -7"/><path d="M20 41 q4 -4 8 0 M17 45 h14"/>', 3.0],
	"ironshell": [Vector2(48, 48), '<path d="M6 34 C6 18 15 8 24 8 C33 8 42 18 42 34 Z" fill="#fff" fill-opacity=".28"/><path d="M24 8 v26 M15 12 C12 19 12 27 13 34 M33 12 C36 19 36 27 35 34 M3 34 h42 M10 40 h28"/>', 3.0],
	"raiders": [Vector2(48, 48), '<path d="M6 34 h36 l-6 8 h-24 Z" fill="#fff" fill-opacity=".28"/><path d="M23 34 V6"/><path d="M23 9 C31 11 36 17 34 25 C38 24 38 20 38 18 C42 25 39 30 34 31 L23 31" fill="#fff" fill-opacity=".28"/><path d="M19 14 C13 18 10 24 11 31 L19 31"/>', 3.0],
	"calm": [Vector2(48, 48), '<path d="M24 20 m-9 0 a9 9 0 1 1 18 0" fill="#fff" fill-opacity=".28"/><path d="M4 26 h40 M10 33 h28 M17 40 h14 M24 4 v3 M8 12 l2.5 2 M40 12 l-2.5 2"/>', 3.0],
	"boss": [Vector2(48, 48), '<path d="M8 40 C4 28 8 18 17 14 C14 8 18 4 25 4 C37 4 43 14 40 25 C37 22 34 20 30 22 C33 25 33 29 30 32 C25 26 20 28 18 34 C17 38 13 41 8 40 Z" fill="#fff" fill-opacity=".28"/><path d="M27 10 v.1 M33 15 v.1"/>', 3.0],
	"drop": [Vector2(48, 48), '<path d="M24 4 C32 16 36 22 36 29 A12 12 0 0 1 12 29 C12 22 16 16 24 4 Z" fill="#fff" fill-opacity=".35"/><path d="M18 30 a6 6 0 0 0 6 6"/>', 3.0],
	"cross": [Vector2(48, 48), '<path d="M12 12 L36 36 M36 12 L12 36"/>', 3.0],
	"tick": [Vector2(48, 48), '<path d="M8 25 L19 36 L40 11"/>', 3.0],
	"harpoon": [Vector2(48, 48), '<path d="M8 40 L36 12 M27 8 L42 6 L40 21 Z" fill="#fff" fill-opacity=".28"/><path d="M12 30 q-6 4 -6 12 M18 36 q-4 6 -12 6"/>', 3.0],
	"bell": [Vector2(48, 48), '<path d="M10 35 C15 31 13 13 24 11 C35 13 33 31 38 35 Z" fill="#fff" fill-opacity=".28"/><path d="M8 35 h32 M24 11 v-5 M20 40 a4 4 0 0 0 8 0"/>', 3.0],
	"lamp": [Vector2(48, 48), '<path d="M15 16 h18 l3 20 h-24 Z" fill="#fff" fill-opacity=".28"/><path d="M18 16 q6 -10 12 0 M12 41 h24 M24 21 c4 5 4 10 0 11 c-4 -1 -4 -6 0 -11"/>', 3.0],
	"watch": [Vector2(48, 48), '<path d="M15 43 L18 20 h12 l3 23 Z" fill="#fff" fill-opacity=".28"/><path d="M14 20 h20 v-7 h-20 Z M17 13 L24 5 L31 13 M34 16 h9 M20 30 h8"/>', 3.0],
	"mortar": [Vector2(48, 48), '<path d="M10 40 h28 l-4 -9 h-20 Z M14 30 L22 10 L35 15 L27 34 Z" fill="#fff" fill-opacity=".28"/><path d="M20 9 L37 15.5 M30 5 v-1 M36 8 l3 -4 M10 44 h28"/>', 3.0],
	"prism": [Vector2(48, 48), '<path d="M16 44 L19 26 H29 L32 44 Z M17 26 V15 H31 V26 Z" fill="#fff" fill-opacity=".28"/><path d="M17 15 Q24 5 31 15 M24 26 V15 M12 17 L4 12 M12 22 L3 23 M36 17 L44 12 M36 22 L45 23"/>', 3.0],
	"gale": [Vector2(48, 48), '<path d="M4 16 H28 a6 6 0 1 0 -6 -6 M4 25 H38 a6.5 6.5 0 1 1 -6.5 6.5 M8 34 H22 a5 5 0 1 1 -5 5"/>', 3.0],
	"kite": [Vector2(120, 170), '<g stroke="#2a180a" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"><path d="M62 8 L104 52 L58 104 L18 44 Z" fill="#e8d3a0"/><path d="M62 8 L18 44 L60 49 Z M58 104 L104 52 L60 49 Z" fill="#cf6a35"/><path d="M62 8 L58 104 M18 44 L104 52" fill="none"/><path d="M58 104 C78 122 40 132 60 150 C66 156 62 162 54 166" fill="none"/><path d="M66 116 l12 -5 l-2 13 Z M50 134 l-13 -5 l3 13 Z M64 152 l12 -4 l-3 12 Z" fill="#5fa39c"/></g>'],
	"net": [Vector2(48, 48), '<path d="M8 14 Q24 2 40 14 L36 38 Q24 46 12 38 Z" fill="#fff" fill-opacity=".28"/><path d="M8 14 Q24 24 40 14 M10 26 Q24 35 38 26 M18 9 L20 42 M30 9 L28 42"/>', 3.0],
	"wave": [Vector2(48, 48), '<path d="M4 36 C10 36 12 30 14 24 C17 13 27 8 36 12 C42 15 44 22 40 27 C39 21 33 19 29 22 C25 26 28 34 44 36" fill="#fff" fill-opacity=".28"/><path d="M4 42 q5 -3 10 0 t10 0 t10 0 t10 0"/>', 3.0],
	"sling": [Vector2(48, 48), '<path d="M21 44 V30 C12 28 9 18 10 8 h6 C16 17 18 23 24 24 C30 23 32 17 32 8 h6 C39 18 36 28 27 30 V44 Z" fill="#fff" fill-opacity=".28"/><path d="M13 10 Q24 21 35 10"/>', 3.0],
	"kelp": [Vector2(48, 48), '<path d="M8 40 C4 28 14 26 10 14 C18 18 16 28 14 40 M22 40 C18 26 28 20 24 6 C34 14 32 28 28 40 M36 40 C34 30 42 26 38 16 C46 22 44 32 41 40" fill="#fff" fill-opacity=".28"/><path d="M4 42 h40"/>', 3.0],
	"kettle": [Vector2(48, 48), '<path d="M14 40 C8 34 9 24 15 20 h16 C37 24 38 34 32 40 Z" fill="#fff" fill-opacity=".28"/><path d="M36 28 C41 27 40 20 45 19 M15 20 C14 8 32 8 31 20 M23 20 v-3 M42 12 q3 -3 0 -6"/>', 3.0],
	"crane": [Vector2(48, 48), '<path d="M8 44 h18 l-4 -8 h-10 Z" fill="#fff" fill-opacity=".28"/><path d="M17 36 V10 L40 6 M17 18 L34 7 M40 6 V22 a4 4 0 1 1 -5 4"/>', 3.0],
	"pots": [Vector2(48, 48), '<path d="M6 38 V28 C6 12 42 12 42 28 V38 Z" fill="#fff" fill-opacity=".28"/><path d="M4 39 h40 M15 38 V18 M24 38 V16 M33 38 V18 M7 27 h34"/>', 3.0],
	"barrel": [Vector2(48, 48), '<path d="M12 8 h24 C42 18 42 30 36 40 h-24 C6 30 6 18 12 8 Z" fill="#fff" fill-opacity=".28"/><path d="M9 16 h30 M9 32 h30 M20 8 C17 18 17 30 20 40 M28 8 C31 18 31 30 28 40"/>', 3.0],
	"fixer": [Vector2(48, 48), '<path d="M20 20 L8 38 a4 4 0 0 0 6 5 L27 26 Z" fill="#fff" fill-opacity=".28"/><path d="M18 14 L30 6 L43 19 L36 26 L30 20 L25 24 L16 18 Z"/>', 3.0],
	"rod": [Vector2(48, 48), '<path d="M27 4 L12 27 h11 L19 44 L37 19 H25 Z" fill="#fff" fill-opacity=".28"/>', 3.0],
	"kites": [Vector2(48, 48), '<path d="M30 4 L44 18 L26 32 L18 12 Z" fill="#fff" fill-opacity=".28"/><path d="M30 4 L26 32 M18 12 L44 18 M26 32 C18 34 22 40 14 40 C10 40 10 44 5 44"/>', 3.0],
	"horn": [Vector2(48, 48), '<path d="M6 20 h8 L36 8 V38 L14 28 H6 Z" fill="#fff" fill-opacity=".28"/><path d="M10 28 l3 12 h6 l-3 -11 M41 15 q5 8 0 16"/>', 3.0],
	"ice": [Vector2(48, 48), '<path d="M24 5 L40 14 V33 L24 43 L8 33 V14 Z" fill="#fff" fill-opacity=".28"/><path d="M8 14 L24 23 L40 14 M24 23 V43 M15 28 l4 2 M30 12 l3 2"/>', 3.0],
	"lance": [Vector2(48, 48), '<path d="M44 4 L24 16 L14 34 L32 24 Z" fill="#fff" fill-opacity=".28"/><path d="M14 34 L4 44 M10 26 L8 20 M22 38 L28 40 M44 4 L23 25"/>', 3.0],
	"tin": [Vector2(48, 48), '<path d="M10 28 C10 18 38 18 38 28 C38 36 10 36 10 28 Z" fill="#fff" fill-opacity=".28"/><path d="M12 34 L6 42 M20 36 L17 43 M36 34 L42 42 M28 36 L31 43 M24 20 V13 M24 9 a4 4 0 1 0 -8 0 q0 4 8 4 q8 0 8 -4 a4 4 0 1 0 -8 0"/>', 3.0],
	"firefly": [Vector2(48, 48), '<path d="M13 16 H35 L38 40 H10 Z" fill="#fff" fill-opacity=".28"/><path d="M16 16 C16 8 32 8 32 16 M24 8 V4 M10 40 h28 M18 24 v2 M29 22 v2 M24 31 v2 M33 32 v2 M16 34 v2"/>', 3.0],
	"burnglass": [Vector2(48, 48), '<circle cx="28" cy="18" r="14" fill="#fff" fill-opacity=".28"/><path d="M18 28 L6 42 M28 18 m-7 0 a7 7 0 0 1 7 -7"/>', 3.0],
	"clock": [Vector2(48, 48), '<circle cx="24" cy="25" r="17" fill="#fff" fill-opacity=".28"/><path d="M24 25 V13 M24 25 L16 30 M9 12 L5 17 L11 19 M20 5 h8"/>', 3.0],
	"thunder": [Vector2(48, 48), '<path d="M8 28 L34 10 L43 22 L17 40 Z" fill="#fff" fill-opacity=".28"/><path d="M14 40 a6 6 0 1 0 12 0 a6 6 0 1 0 -12 0 M38 7 L46 18 M8 28 l-3 4 l5 8"/>', 3.0],
	"sing": [Vector2(48, 48), '<path d="M24 14 L31 22 L24 42 L17 22 Z" fill="#fff" fill-opacity=".28"/><path d="M17 22 H31 M11 14 Q6 22 11 30 M37 14 Q42 22 37 30 M18 8 Q24 4 30 8"/>', 3.0],
	"shards": [Vector2(48, 48), '<path d="M24 5 L31 17 L28 41 H20 L17 17 Z" fill="#fff" fill-opacity=".28"/><path d="M14 22 L18 30 L17 41 H9 L8 31 Z M35 24 L40 33 L39 41 H31 L31 34 Z" fill="#fff" fill-opacity=".28"/><path d="M24 5 L24 40 M5 42 H43"/>', 3.0],
	"flames": [Vector2(48, 48), '<path d="M24 5 C28 14 38 18 37 30 C36 39 30 43 24 43 C17 43 11 38 11 30 C11 24 15 21 16 15 C20 18 21 21 21 24 C24 19 25 12 24 5 Z" fill="#fff" fill-opacity=".28"/><path d="M24 43 C19 39 20 33 24 29 C28 33 29 39 24 43"/>', 3.0],
	"dark": [Vector2(48, 48), '<path d="M19 43 L21 21 h6 l2 22 Z M20 21 v-7 h8 v7 M20 14 L24 8 L28 14" fill="#fff" fill-opacity=".28"/><path d="M6 40 L42 8"/>', 3.0],
	"beam": [Vector2(48, 48), '<path d="M19 43 L21 21 h6 l2 22 Z" fill="#fff" fill-opacity=".28"/><path d="M20 21 v-7 h8 v7 M20 14 L24 8 L28 14 M31 16 L45 10 M31 19 L45 25 M17 16 L3 10 M17 19 L3 25"/>', 3.0],
	"flare": [Vector2(48, 48), '<path d="M24 24 m-6 0 a6 6 0 1 1 12 0 a6 6 0 1 1 -12 0" fill="#fff" fill-opacity=".28"/><path d="M24 4 v9 M24 35 v9 M4 24 h9 M35 24 h9 M10 10 l6 6 M32 32 l6 6 M10 38 l6 -6 M32 16 l6 -6"/>', 3.0],
	"tide": [Vector2(48, 48), '<path d="M4 18 q5 -6 10 0 t10 0 t10 0 t10 0 M4 28 q5 -6 10 0 t10 0 t10 0 t10 0 M4 38 q5 -6 10 0 t10 0 t10 0 t10 0"/>', 3.0],
	"bolt": [Vector2(48, 48), '<path d="M28 4 L12 27 L23 27 L18 44 L36 20 L25 20 Z" fill="#fff" fill-opacity=".28"/>', 3.0],
	"book": [Vector2(96, 96), '<defs><linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbeecb"/><stop offset="1" stop-color="#d8bb84"/></linearGradient><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f7f86"/><stop offset="1" stop-color="#174b55"/></linearGradient></defs><path d="M8 26 L8 80 Q28 72 48 82 Q68 72 88 80 L88 26 Z" fill="url(#c)" stroke="#1d130a" stroke-width="4" stroke-linejoin="round"/><path d="M48 26 Q32 14 14 20 L14 71 Q32 66 48 76 Z" fill="url(#p)" stroke="#3a2510" stroke-width="3" stroke-linejoin="round"/><path d="M48 26 Q64 14 82 20 L82 71 Q64 66 48 76 Z" fill="url(#p)" stroke="#3a2510" stroke-width="3" stroke-linejoin="round"/><path d="M21 32 Q31 29 41 34 M21 42 Q31 39 41 44 M21 52 Q31 49 41 54" fill="none" stroke="#8a5f2c" stroke-width="3" stroke-linecap="round"/><path d="M55 34 Q65 29 75 32 M55 44 Q65 39 75 42" fill="none" stroke="#8a5f2c" stroke-width="3" stroke-linecap="round"/><path d="M63 50 L63 78 L68 72 L73 77 L73 48 Z" fill="#e0a63f" stroke="#3a2510" stroke-width="2.4" stroke-linejoin="round"/>'],
	"corner": [Vector2(120, 120), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe2a0"/><stop offset=".3" stop-color="#dcae55"/><stop offset=".65" stop-color="#a8742a"/><stop offset="1" stop-color="#7a4f1a"/></linearGradient><linearGradient id="d" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9a6a26"/><stop offset="1" stop-color="#e8bd68"/></linearGradient><radialGradient id="r" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#fff3cc"/><stop offset=".45" stop-color="#dcae55"/><stop offset="1" stop-color="#5f3a10"/></radialGradient></defs><path d="M3 24 Q3 3 24 3 L102 3 Q113 3 109 14 Q101 31 82 34 Q62 37 52 50 Q41 63 37 82 Q33 102 15 109 Q3 113 3 102 Z" fill="url(#b)" stroke="#24150a" stroke-width="3" stroke-linejoin="round"/><path d="M9 26 Q9 9 26 9 L98 9 Q104 9 101 14 Q94 26 79 28 Q58 31 47 45 Q35 60 31 79 Q28 95 15 101 Q9 103 9 97 Z" fill="none" stroke="url(#d)" stroke-width="2.2"/><path d="M22 44 Q22 24 40 22 Q54 21 55 32 Q55 41 46 41 Q38 40 40 33" fill="none" stroke="#5b3a12" stroke-width="4.4" stroke-linecap="round"/><path d="M22 44 Q22 24 40 22 Q54 21 55 32 Q55 41 46 41 Q38 40 40 33" fill="none" stroke="#ffe7ad" stroke-width="1.5" stroke-linecap="round" transform="translate(-.8 -1)"/><path d="M62 24 Q74 27 88 18" fill="none" stroke="#5b3a12" stroke-width="3" stroke-linecap="round"/><path d="M22 60 Q26 74 17 88" fill="none" stroke="#5b3a12" stroke-width="3" stroke-linecap="round"/><circle cx="19" cy="19" r="6" fill="url(#r)" stroke="#3a220b" stroke-width="1.6"/><circle cx="97" cy="14.5" r="4.6" fill="url(#r)" stroke="#3a220b" stroke-width="1.4"/><circle cx="14.5" cy="97" r="4.6" fill="url(#r)" stroke="#3a220b" stroke-width="1.4"/>'],
	"seal": [Vector2(120, 120), '<defs><radialGradient id="r" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#e9765a"/><stop offset=".5" stop-color="#b53a2b"/><stop offset="1" stop-color="#6b1712"/></radialGradient><radialGradient id="i" cx=".6" cy=".7" r=".8"><stop offset="0" stop-color="#c94c39"/><stop offset="1" stop-color="#8c241b"/></radialGradient></defs><path d="M60 8 C72 5 78 14 88 17 C100 20 106 30 106 41 C106 50 114 56 112 67 C110 78 101 82 97 91 C92 102 81 103 72 107 C62 112 53 108 43 105 C32 102 24 97 20 87 C17 78 8 72 10 60 C12 50 15 44 18 35 C22 24 32 21 41 16 C48 12 52 9 60 8 Z" fill="#000" opacity=".22" transform="translate(3 5)"/><path d="M60 8 C72 5 78 14 88 17 C100 20 106 30 106 41 C106 50 114 56 112 67 C110 78 101 82 97 91 C92 102 81 103 72 107 C62 112 53 108 43 105 C32 102 24 97 20 87 C17 78 8 72 10 60 C12 50 15 44 18 35 C22 24 32 21 41 16 C48 12 52 9 60 8 Z" fill="url(#r)" stroke="#4a0f0b" stroke-width="2.4"/><circle cx="60" cy="59" r="33" fill="url(#i)" stroke="#6b1712" stroke-width="2.6"/><path d="M31 47 A33 33 0 0 1 66 27" fill="none" stroke="#5a120e" stroke-width="2.5" opacity=".7"/><path d="M89 70 A33 33 0 0 1 54 91" fill="none" stroke="#f0917a" stroke-width="2" opacity=".8"/><g fill="#f3b49f" stroke="#6b1712" stroke-width="1.2" stroke-linejoin="round"><path d="M53 81 L55 54 L65 54 L67 81 Z"/><path d="M52 54 h16 v-4 h-16 Z M54 50 v-8 h12 v8 Z M52 42 L60 34 L68 42 Z"/><path d="M48 81 h24 v4 h-24 Z"/></g><path d="M50 46 L36 41 M50 47 L36 52 M70 46 L84 41 M70 47 L84 52" stroke="#f3b49f" stroke-width="2.4" stroke-linecap="round"/><path d="M26 38 Q32 24 46 19" fill="none" stroke="#ffd9cc" stroke-width="4" stroke-linecap="round" opacity=".75"/>'],
	"r_clapper": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7a4f1a"/><stop offset=".35" stop-color="#f3cf82"/><stop offset=".6" stop-color="#cf9a43"/><stop offset="1" stop-color="#6d4415"/></linearGradient><radialGradient id="c" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#ffc3a4"/><stop offset=".45" stop-color="#e2705a"/><stop offset="1" stop-color="#8c2f2c"/></radialGradient></defs><ellipse cx="82" cy="146" rx="42" ry="7" fill="#3a2410" opacity=".18"/><path d="M80 9 a13 13 0 1 1 -.1 0 Z M80 17 a5.5 5.5 0 1 0 .1 0 Z" fill="url(#b)" stroke="#2c1a0b" stroke-width="3" fill-rule="evenodd"/><path d="M73 34 L87 34 L90 88 L70 88 Z" fill="url(#b)" stroke="#2c1a0b" stroke-width="3" stroke-linejoin="round"/><path d="M66 44 h28 v9 h-28 Z M64 80 h32 v11 h-32 Z" fill="url(#b)" stroke="#2c1a0b" stroke-width="3" stroke-linejoin="round"/><g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M60 104 Q38 90 42 62 M43 82 Q28 74 22 56 M42 68 Q52 56 47 40 M30 70 Q18 70 12 78 M102 102 Q122 92 118 68 M119 84 Q132 78 136 64" stroke="#2c1a0b" stroke-width="14"/><path d="M60 104 Q38 90 42 62 M43 82 Q28 74 22 56 M42 68 Q52 56 47 40 M30 70 Q18 70 12 78 M102 102 Q122 92 118 68 M119 84 Q132 78 136 64" stroke="#e2705a" stroke-width="8"/><path d="M52 94 Q40 82 40 64 M34 73 Q26 66 23 57 M46 58 Q49 50 46 42 M110 92 Q118 84 116 70 M128 74 Q133 70 134 65" stroke="#ffc3a4" stroke-width="2.2"/></g><path d="M80 90 C104 88 118 102 116 118 C114 136 98 146 80 145 C60 145 46 135 45 118 C44 102 58 89 80 90 Z" fill="url(#c)" stroke="#2c1a0b" stroke-width="3.2"/><g fill="#7d2624" opacity=".75"><circle cx="66" cy="112" r="3"/><circle cx="79" cy="106" r="2.4"/><circle cx="93" cy="112" r="3"/><circle cx="72" cy="126" r="2.6"/><circle cx="87" cy="124" r="3"/><circle cx="100" cy="126" r="2.2"/><circle cx="79" cy="137" r="2.4"/><circle cx="58" cy="124" r="2.2"/></g><path d="M58 104 Q66 96 78 96" fill="none" stroke="#ffe3cf" stroke-width="3.4" stroke-linecap="round" opacity=".8"/>'],
	"r_compass": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe3a4"/><stop offset=".4" stop-color="#d9a850"/><stop offset="1" stop-color="#7a4d18"/></linearGradient><linearGradient id="b2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7a4d18"/><stop offset="1" stop-color="#f1cd82"/></linearGradient><radialGradient id="f" cx=".42" cy=".36" r=".75"><stop offset="0" stop-color="#fbf3dc"/><stop offset=".7" stop-color="#e6d2a4"/><stop offset="1" stop-color="#b8975a"/></radialGradient></defs><ellipse cx="82" cy="150" rx="48" ry="6" fill="#3a2410" opacity=".18"/><path d="M80 6 a11 11 0 1 1 -.1 0 Z M80 12.5 a4.6 4.6 0 1 0 .1 0 Z" fill="url(#b)" stroke="#2c1a0b" stroke-width="3" fill-rule="evenodd"/><rect x="73" y="24" width="14" height="10" fill="url(#b)" stroke="#2c1a0b" stroke-width="3"/><circle cx="80" cy="90" r="58" fill="url(#b)" stroke="#2c1a0b" stroke-width="3.4"/><circle cx="80" cy="90" r="49" fill="url(#b2)" stroke="#5b3a12" stroke-width="1.4"/><circle cx="80" cy="90" r="44" fill="url(#f)" stroke="#2c1a0b" stroke-width="2.4"/><g stroke="#4a2f14" stroke-width="2" stroke-linecap="round"><path d="M80 50 v7 M80 123 v7 M40 90 h7 M113 90 h7"/><path d="M52 62 l4 4 M104 114 l4 4 M52 118 l4 -4 M104 66 l4 -4" stroke-width="1.5"/></g><path d="M80 60 L85.5 84.5 L110 90 L85.5 95.5 L80 120 L74.5 95.5 L50 90 L74.5 84.5 Z" fill="#cdb279" stroke="#6b4a22" stroke-width="1.3" stroke-linejoin="round"/><g transform="rotate(32 80 90)"><path d="M80 54 L88 90 L72 90 Z" fill="#b8402f" stroke="#2c1a0b" stroke-width="2" stroke-linejoin="round"/><path d="M80 126 L88 90 L72 90 Z" fill="#33585f" stroke="#2c1a0b" stroke-width="2" stroke-linejoin="round"/></g><circle cx="80" cy="90" r="5" fill="url(#b)" stroke="#2c1a0b" stroke-width="2"/><path d="M52 72 Q60 56 78 52" fill="none" stroke="#fffdf4" stroke-width="5" stroke-linecap="round" opacity=".7"/><path d="M30 70 Q40 44 66 36" fill="none" stroke="#fff3cf" stroke-width="3" stroke-linecap="round" opacity=".75"/>'],
	"r_feather": [Vector2(160, 160), '<defs><linearGradient id="v" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#e9e2cf"/><stop offset=".45" stop-color="#8fb0b2"/><stop offset=".8" stop-color="#355d68"/><stop offset="1" stop-color="#16323c"/></linearGradient><linearGradient id="w" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#cfc6ae"/><stop offset=".5" stop-color="#64898f"/><stop offset="1" stop-color="#1f424d"/></linearGradient></defs><path d="M26 142 Q60 128 104 60" fill="none" stroke="#3a2410" stroke-width="10" opacity=".12" transform="translate(6 8)"/><path d="M44 121 C30 96 44 64 72 42 C98 22 128 14 146 12 C140 34 128 50 118 62 L104 62 L112 70 C104 82 96 90 88 96 L74 94 L80 103 C68 113 56 119 44 121 Z" fill="url(#v)" stroke="#1d1a16" stroke-width="3.2" stroke-linejoin="round"/><path d="M44 121 C62 92 98 48 146 12 C140 34 128 50 118 62 L104 62 L112 70 C104 82 96 90 88 96 L74 94 L80 103 C68 113 56 119 44 121 Z" fill="url(#w)" opacity=".75"/><path d="M18 148 C40 128 86 64 144 14" fill="none" stroke="#2a1a0c" stroke-width="5" stroke-linecap="round"/><path d="M18 148 C40 128 86 64 144 14" fill="none" stroke="#f0dfb6" stroke-width="2" stroke-linecap="round"/><g fill="none" stroke="#12262d" stroke-width="1.3" opacity=".6"><path d="M56 104 Q44 96 42 84 M66 92 Q54 82 52 68 M78 78 Q66 68 66 52 M92 64 Q82 54 84 40 M106 50 Q98 40 102 27 M120 37 Q114 28 120 18"/><path d="M64 98 Q74 100 84 98 M78 82 Q90 86 100 82 M92 66 Q104 70 114 66 M108 50 Q118 52 128 46"/></g><g fill="none" stroke="#ffd98a" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M122 92 l-7 12 h9 l-7 13"/></g><g fill="none" stroke="#ffd98a" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity=".9"><path d="M34 44 l-5 9 h7 l-5 9"/></g>'],
	"r_wick": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#74491a"/><stop offset=".3" stop-color="#f6d48b"/><stop offset=".62" stop-color="#c8923d"/><stop offset="1" stop-color="#5f3a11"/></linearGradient><linearGradient id="w" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a98d5c"/><stop offset=".4" stop-color="#f7ecd0"/><stop offset="1" stop-color="#9a7c4a"/></linearGradient><radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffdf8e" stop-opacity=".95"/><stop offset=".5" stop-color="#ffc55e" stop-opacity=".35"/><stop offset="1" stop-color="#ffc55e" stop-opacity="0"/></radialGradient><linearGradient id="f" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffb545"/><stop offset=".55" stop-color="#ffdc7d"/><stop offset="1" stop-color="#fff6d6"/></linearGradient></defs><ellipse cx="82" cy="150" rx="44" ry="6" fill="#3a2410" opacity=".18"/><circle cx="80" cy="42" r="42" fill="url(#g)"/><path d="M80 10 C92 28 96 38 91 50 C88 58 72 58 69 50 C64 38 70 28 80 10 Z" fill="url(#f)" stroke="#b9781f" stroke-width="2"/><path d="M80 30 C85 38 86 44 83 50 C81 53 79 53 77 50 C74 44 76 38 80 30 Z" fill="#fffbe8"/><path d="M75 50 h10 v18 h-10 Z" fill="#5b4527" stroke="#2c1a0b" stroke-width="2"/><path d="M66 66 h28 l4 14 h-36 Z" fill="url(#b)" stroke="#2c1a0b" stroke-width="3" stroke-linejoin="round"/><path d="M58 80 h44 v10 h-44 Z" fill="url(#b)" stroke="#2c1a0b" stroke-width="3" stroke-linejoin="round"/><path d="M66 90 C66 108 94 100 94 116 C94 130 60 124 52 134 C46 142 58 148 74 147 C98 146 122 142 124 126 C125 116 114 112 106 116" fill="none" stroke="#2c1a0b" stroke-width="17" stroke-linecap="round"/><path d="M66 90 C66 108 94 100 94 116 C94 130 60 124 52 134 C46 142 58 148 74 147 C98 146 122 142 124 126 C125 116 114 112 106 116" fill="none" stroke="url(#w)" stroke-width="11.5" stroke-linecap="round"/><path d="M66 90 C66 108 94 100 94 116 C94 130 60 124 52 134 C46 142 58 148 74 147 C98 146 122 142 124 126 C125 116 114 112 106 116" fill="none" stroke="#8b6c3c" stroke-width="11" stroke-dasharray="1.6 5.5" opacity=".75"/><circle cx="112" cy="85" r="7" fill="url(#b)" stroke="#2c1a0b" stroke-width="2.6"/>'],
	"r_lens": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe3a4"/><stop offset=".45" stop-color="#cf9c45"/><stop offset="1" stop-color="#6d4415"/></linearGradient><radialGradient id="l" cx=".4" cy=".34" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".3" stop-color="#d7f3ee"/><stop offset=".7" stop-color="#6fb9b8"/><stop offset="1" stop-color="#245f68"/></radialGradient><radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe29a" stop-opacity=".9"/><stop offset="1" stop-color="#ffd070" stop-opacity="0"/></radialGradient></defs><ellipse cx="82" cy="150" rx="46" ry="6" fill="#3a2410" opacity=".18"/><path d="M58 134 L102 134 L112 148 L48 148 Z" fill="url(#b)" stroke="#2c1a0b" stroke-width="3" stroke-linejoin="round"/><path d="M30 74 C20 74 20 88 30 88 M130 74 C140 74 140 88 130 88" fill="none" stroke="#2c1a0b" stroke-width="8"/><path d="M30 74 C20 74 20 88 30 88 M130 74 C140 74 140 88 130 88" fill="none" stroke="#d9a850" stroke-width="4"/><circle cx="80" cy="80" r="58" fill="url(#b)" stroke="#2c1a0b" stroke-width="3.4"/><circle cx="80" cy="80" r="48" fill="url(#l)" stroke="#2c1a0b" stroke-width="2.6"/><g fill="none" stroke="#1f5a62" stroke-width="1.8" opacity=".75"><circle cx="80" cy="80" r="40"/><circle cx="80" cy="80" r="31.5"/><circle cx="80" cy="80" r="23"/></g><g fill="none" stroke="#f4fffb" stroke-width="1.7" opacity=".9"><circle cx="79" cy="79" r="38.2"/><circle cx="79" cy="79" r="29.8"/><circle cx="79" cy="79" r="21.3"/></g><circle cx="80" cy="80" r="26" fill="url(#g)"/><circle cx="80" cy="80" r="14" fill="#fff4cf" stroke="#c9912f" stroke-width="1.6"/><path d="M48 66 Q56 46 76 41" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity=".85"/><path d="M97 118 L107 108 L104 122" fill="none" stroke="#f4fffb" stroke-width="1.6" opacity=".8"/><g fill="#5b3a12"><circle cx="80" cy="27" r="2.6"/><circle cx="80" cy="133" r="2.6"/><circle cx="27.5" cy="80" r="2.6"/><circle cx="132.5" cy="80" r="2.6"/><circle cx="42.5" cy="42.5" r="2.6"/><circle cx="117.5" cy="42.5" r="2.6"/><circle cx="42.5" cy="117.5" r="2.6"/><circle cx="117.5" cy="117.5" r="2.6"/></g>'],
	"cloth": [Vector2(168, 54), '<path d="M0 3 L160 3 L146 27 L160 51 L0 51 Z" fill="#fff"/><path d="M0 3 L160 3 L157.5 7.5 L0 7.5 Z" fill="#fff"/><path d="M0 40 H152.5 L160 51 H0 Z" fill="#000" opacity=".16"/><path d="M0 3 H160 L157 8 H0 Z" fill="#000" opacity=".10"/><path d="M0 12 H155 M0 20 H150 M0 34 H150 M0 42 H155" stroke="#000" stroke-width="1" opacity=".06"/>'],
	"cloth_shadow": [Vector2(168, 54), '<path d="M0 3 L160 3 L146 27 L160 51 L0 51 Z" fill="#fff"/>'],
	"cloth_trim": [Vector2(168, 54), '<path d="M0 8.5 H150 L139.5 27 L150 45.5 H0" fill="none" stroke="#f0cf8a" stroke-width="1.5" stroke-dasharray="6 4" stroke-linecap="round"/><path d="M0 3 L160 3 L146 27 L160 51 L0 51" fill="none" stroke="#150c06" stroke-width="1.6" stroke-linejoin="round" opacity=".75"/>'],
	"curl": [Vector2(76, 76), '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d9c08e"/><stop offset=".34" stop-color="#fff3d4"/><stop offset=".62" stop-color="#e4cb9a"/><stop offset="1" stop-color="#a98650"/></linearGradient><linearGradient id="k" x1="0" y1="0" x2="1" y2="1"><stop offset=".5" stop-color="#2a1808" stop-opacity=".55"/><stop offset="1" stop-color="#2a1808" stop-opacity="0"/></linearGradient></defs><path d="M76 0 L76 76 L0 76 Z" fill="#8d6c40"/><path d="M76 0 L76 76 L0 76 Z" fill="url(#k)"/><path d="M0 76 Q22 58 24 26 Q52 24 76 0 Q58 34 40 42 Q34 58 0 76 Z" fill="url(#g)" stroke="#6b4a22" stroke-width="1.6" stroke-linejoin="round"/>'],
	"shut": [Vector2(46, 46), '<defs><radialGradient id="b" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#ffeebb"/><stop offset=".5" stop-color="#d7a44b"/><stop offset="1" stop-color="#7a4d18"/></radialGradient></defs><circle cx="24" cy="25.5" r="20" fill="#000" opacity=".35"/><circle cx="23" cy="23" r="20" fill="url(#b)" stroke="#24150a" stroke-width="2.4"/><circle cx="23" cy="23" r="15.5" fill="#17343c" stroke="#24150a" stroke-width="1.6"/><path d="M16.5 16.5 L29.5 29.5 M29.5 16.5 L16.5 29.5" stroke="#ffe7ad" stroke-width="3.4" stroke-linecap="round"/>'],
	"flourish": [Vector2(300, 18), '<g fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"><path d="M134 9 C112 1 96 17 76 9 C66 5 58 7 56 11 C55 14 60 15 62 12 M58 9 H6"/><path d="M166 9 C188 1 204 17 224 9 C234 5 242 7 244 11 C245 14 240 15 238 12 M242 9 H294"/></g><path d="M150 1 L156 9 L150 17 L144 9 Z" fill="#fff"/><circle cx="139" cy="9" r="1.8" fill="#fff"/><circle cx="161" cy="9" r="1.8" fill="#fff"/>', 0.0],
	"tape": [Vector2(96, 30), '<path d="M3 4 L8 1 L88 3 L93 6 L90 11 L94 16 L91 21 L94 27 L10 29 L3 26 L6 20 L2 15 L5 9 Z" fill="#f4e6bd" opacity=".62"/><path d="M8 8 H88 M8 22 H88" stroke="#fffbe6" stroke-width="1.4" opacity=".5"/>'],
	"pin": [Vector2(30, 30), '<defs><radialGradient id="p" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#ffe9b0"/><stop offset=".5" stop-color="#d39b41"/><stop offset="1" stop-color="#6b4214"/></radialGradient></defs><ellipse cx="18" cy="20" rx="10" ry="7" fill="#1d1005" opacity=".35"/><circle cx="14" cy="13" r="9.5" fill="url(#p)" stroke="#2c1a0b" stroke-width="1.8"/><circle cx="11" cy="10" r="2.6" fill="#fff6d8" opacity=".9"/>'],
	"bottle": [Vector2(150, 110), '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe6da" stop-opacity=".95"/><stop offset=".5" stop-color="#7fb3a4" stop-opacity=".85"/><stop offset="1" stop-color="#2f6a63" stop-opacity=".95"/></linearGradient></defs><path d="M6 96 Q38 84 74 92 Q112 100 146 90 L146 102 Q100 112 60 104 Q30 100 6 106 Z" fill="#d9b978" stroke="#8a6636" stroke-width="1.5"/><g transform="rotate(-16 75 60)"><path d="M18 42 Q10 46 10 60 Q10 76 18 80 L88 80 Q98 80 102 70 L124 68 L124 54 L102 52 Q98 42 88 42 Z" fill="url(#g)" stroke="#1f3a36" stroke-width="3" stroke-linejoin="round"/><path d="M28 50 L80 50 Q86 60 80 72 L28 72 Q22 60 28 50 Z" fill="#f3e3b8" stroke="#7a5a2c" stroke-width="1.8"/><path d="M34 56 H74 M34 61 H70 M34 66 H75" stroke="#8a6636" stroke-width="1.5"/><path d="M54 49 V73" stroke="#b5452f" stroke-width="4"/><path d="M124 52 L138 54 L138 68 L124 70 Z" fill="#b98a4e" stroke="#4a2f14" stroke-width="2.6" stroke-linejoin="round"/><path d="M20 47 Q14 52 14 62" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".85"/><path d="M30 45.5 H84" stroke="#fff" stroke-width="2.2" stroke-linecap="round" opacity=".6"/></g><path d="M112 98 q6 -7 13 0 M22 98 q4 -5 9 0" fill="none" stroke="#8a6636" stroke-width="1.6"/>'],
	"three": [Vector2(300, 64), '<g fill="none" stroke="#efe0bb" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><g transform="translate(70 34)"><path d="M-9 -14 H9 L12 14 H-12 Z M-7 -14 Q0 -26 7 -14 M-14 18 H14" /><path d="M0 -7 C5 0 5 7 0 8 C-5 7 -5 0 0 -7 Z" fill="#efe0bb" stroke="none"/></g><g transform="translate(150 34)"><path d="M-9 -14 H9 L12 14 H-12 Z M-7 -14 Q0 -26 7 -14 M-14 18 H14" /><path d="M0 -7 C5 0 5 7 0 8 C-5 7 -5 0 0 -7 Z" fill="#efe0bb" stroke="none"/></g><g transform="translate(230 34)"><path d="M-9 -14 H9 L12 14 H-12 Z M-7 -14 Q0 -26 7 -14 M-14 18 H14" /><path d="M0 -7 C5 0 5 7 0 8 C-5 7 -5 0 0 -7 Z" fill="#efe0bb" stroke="none"/></g><path d="M96 40 q6 -5 12 0 t12 0 M178 40 q6 -5 12 0 t12 0 M18 40 q6 -5 12 0 t12 0 M256 40 q6 -5 12 0 t12 0" stroke-width="2.2" opacity=".7"/></g>', 0.0],
	"plate": [Vector2(330, 150), '<defs><linearGradient id="p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3d08a"/><stop offset=".35" stop-color="#cf9f4d"/><stop offset=".7" stop-color="#ad7b31"/><stop offset="1" stop-color="#d7ab5c"/></linearGradient><radialGradient id="s" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff0c4"/><stop offset=".6" stop-color="#b98535"/><stop offset="1" stop-color="#5a3a12"/></radialGradient></defs><rect x="8" y="10" width="316" height="136" rx="10" fill="#1d1005" opacity=".30"/><rect x="4" y="4" width="316" height="136" rx="10" fill="url(#p)" stroke="#3a220b" stroke-width="3"/><rect x="14" y="14" width="296" height="116" rx="5" fill="none" stroke="#6b4515" stroke-width="2"/><rect x="15.5" y="15.5" width="296" height="116" rx="5" fill="none" stroke="#ffe9b4" stroke-width="1" opacity=".6"/><g fill="url(#s)" stroke="#3a220b" stroke-width="1.5"><circle cx="25" cy="25" r="6"/><circle cx="299" cy="25" r="6"/><circle cx="25" cy="119" r="6"/><circle cx="299" cy="119" r="6"/></g><path d="M22 28 l6 -6 M296 22 l6 6 M22 116 l6 6 M296 122 l6 -6" stroke="#3a220b" stroke-width="1.5"/><path d="M60 128 Q110 118 180 126 M236 22 Q270 30 304 58" stroke="#7fae96" stroke-width="5" opacity=".25" fill="none" stroke-linecap="round"/>'],
	"plume": [Vector2(90, 150), '<defs><linearGradient id="v" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6f8f93"/><stop offset=".5" stop-color="#dfe3d8"/><stop offset="1" stop-color="#f7f1e0"/></linearGradient></defs><path d="M58 6 C78 30 74 78 44 112 C26 96 18 62 34 34 C40 22 48 12 58 6 Z" fill="url(#v)" stroke="#2f3b3c" stroke-width="2.4" stroke-linejoin="round"/><path d="M58 8 C56 50 46 100 26 146" fill="none" stroke="#5b4a32" stroke-width="3" stroke-linecap="round"/><path d="M54 34 L36 44 M53 50 L30 62 M50 68 L29 80 M46 86 L34 96 M57 34 L70 42 M55 52 L71 60 M52 70 L65 78" stroke="#4d6668" stroke-width="1.3" opacity=".7"/><path d="M22 116 q12 -8 22 2 q-10 10 -22 -2 M34 118 q10 8 22 6 M33 118 q4 12 -2 20" fill="none" stroke="#a8402c" stroke-width="3" stroke-linecap="round"/>'],
	"lady": [Vector2(110, 170), '<defs><linearGradient id="s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfc6ae"/><stop offset=".55" stop-color="#a59d88"/><stop offset="1" stop-color="#746f61"/></linearGradient><radialGradient id="g"><stop offset="0" stop-color="#ffdf8e" stop-opacity=".9"/><stop offset="1" stop-color="#ffcf6a" stop-opacity="0"/></radialGradient></defs><path d="M22 150 H88 L94 164 H16 Z M28 138 H82 V150 H28 Z" fill="url(#s)" stroke="#3b362b" stroke-width="2.4" stroke-linejoin="round"/><path d="M55 40 C66 44 70 54 70 66 C70 74 80 104 80 138 H30 C30 104 40 74 40 66 C40 54 44 44 55 40 Z" fill="url(#s)" stroke="#3b362b" stroke-width="2.6" stroke-linejoin="round"/><circle cx="55" cy="29" r="12" fill="url(#s)" stroke="#3b362b" stroke-width="2.6"/><path d="M43 30 Q42 14 55 14 Q68 14 67 30 Q72 44 66 50" fill="none" stroke="#3b362b" stroke-width="2.6"/><path d="M42 60 Q36 82 46 92 M68 60 Q74 82 64 92 M50 100 V136 M60 98 V136 M41 104 V136 M69 104 V136" fill="none" stroke="#5c5546" stroke-width="1.8"/><g><path d="M46 78 H64 L67 100 H43 Z" fill="#efe3bf" stroke="#3b362b" stroke-width="2.4" stroke-linejoin="round"/><path d="M49 78 Q55 68 61 78" fill="none" stroke="#3b362b" stroke-width="2.2"/></g>'],
	"plinth": [Vector2(120, 80), '<g fill="none" stroke="#fff" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"><path d="M50 14 H70 L75 52 H45 Z M53 14 Q60 2 67 14 M40 58 H80"/><path d="M60 24 C66 32 66 41 60 42 C54 41 54 32 60 24 Z"/><path d="M34 30 L18 24 M34 38 L14 38 M34 46 L18 52 M86 30 L102 24 M86 38 L106 38 M86 46 L102 52"/><path d="M24 70 q9 -7 18 0 t18 0 t18 0 t18 0"/></g>', 0.0],
	"dousedlamp": [Vector2(120, 80), '<g fill="none" stroke="#fff" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"><path d="M50 18 H70 L75 54 H45 Z M53 18 Q60 6 67 18 M40 60 H80"/><path d="M52 30 L68 46 M68 30 L52 46"/><path d="M4 24 C16 8 30 10 30 22 C30 30 20 28 21 22 M4 40 H34 M116 24 C104 8 90 10 90 22 C90 30 100 28 99 22 M116 40 H86"/><path d="M24 72 q9 -7 18 0 t18 0 t18 0 t18 0"/></g>', 0.0],
	"ship": [Vector2(190, 130), '<path d="M8 112 q12 -9 24 0 t24 0 t24 0 t24 0 t24 0 t24 0 t24 0" fill="none" stroke="#44717a" stroke-width="3" stroke-linecap="round"/><path d="M30 84 L160 84 Q158 104 142 110 L50 110 Q34 102 30 84 Z" fill="#a9713a" stroke="#2c1a0b" stroke-width="2.8" stroke-linejoin="round"/><path d="M34 92 H157 M40 100 H152" stroke="#5b3a1a" stroke-width="1.6"/><path d="M160 84 L184 74" stroke="#2c1a0b" stroke-width="3.4" stroke-linecap="round"/><path d="M30 84 L28 72 L50 72 L52 84" fill="#c08a4c" stroke="#2c1a0b" stroke-width="2.4" stroke-linejoin="round"/><path d="M72 84 V10 M116 84 V16" stroke="#2c1a0b" stroke-width="3.4" stroke-linecap="round"/><path d="M52 20 H94 Q100 34 92 48 H54 Q62 34 52 20 Z M50 52 H96 Q102 66 94 78 H52 Q60 66 50 52 Z M98 24 H136 Q142 38 134 50 H100 Q107 38 98 24 Z M97 54 H137 Q143 66 135 78 H99 Q106 66 97 54 Z" fill="#f4e8c9" stroke="#2c1a0b" stroke-width="2.4" stroke-linejoin="round"/><path d="M140 30 L178 72 L140 76 Z" fill="#f4e8c9" stroke="#2c1a0b" stroke-width="2.4" stroke-linejoin="round"/><path d="M72 10 Q84 4 92 10 Q82 14 72 17 Z" fill="#d89a2e" stroke="#2c1a0b" stroke-width="1.8"/><circle cx="73" cy="34" r="5.5" fill="#e2a63c" stroke="#8a5a18" stroke-width="1.5"/>'],
	"fireboat": [Vector2(190, 130), '<path d="M8 112 q12 -9 24 0 t24 0 t24 0 t24 0 t24 0 t24 0 t24 0" fill="none" stroke="#3b3a3c" stroke-width="3" stroke-linecap="round"/><path d="M26 86 L164 82 Q160 104 142 110 L52 110 Q34 104 26 86 Z" fill="#3b2a20" stroke="#120b06" stroke-width="2.8" stroke-linejoin="round"/><path d="M92 84 V10" stroke="#120b06" stroke-width="3.6" stroke-linecap="round"/><path d="M58 18 H128 Q136 44 126 72 H60 Q70 44 58 18 Z" fill="#4d4640" stroke="#120b06" stroke-width="2.6" stroke-linejoin="round"/><path d="M60 72 l7 -8 l6 9 l8 -10 l7 10 l8 -8 l7 8 l9 -9 l6 8" fill="#c9b184" stroke="#120b06" stroke-width="1.6"/><path d="M136 84 C128 72 138 66 136 54 C146 62 144 68 150 72 C152 66 150 62 152 58 C162 70 160 80 152 86 Z" fill="#d1481c" stroke="#5a1606" stroke-width="2"/><path d="M142 84 C138 76 144 72 144 66 C150 72 150 80 148 85 Z" fill="#f3a23a"/><path d="M40 86 C34 76 42 70 40 60 C50 68 50 78 48 86 Z" fill="#d1481c" stroke="#5a1606" stroke-width="2"/><path d="M42 85 C40 80 44 77 43 72 C47 77 47 82 46 85 Z" fill="#f3a23a"/>'],
	"claw": [Vector2(150, 130), '<defs><linearGradient id="k" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b7a78"/><stop offset=".6" stop-color="#4c4048"/><stop offset="1" stop-color="#2b2430"/></linearGradient></defs><path d="M20 126 C8 92 18 62 44 48 C36 30 48 10 72 8 C106 6 128 32 122 66 C114 56 104 50 92 54 C102 62 102 76 92 86 C80 68 64 72 56 88 C54 104 40 118 20 126 Z" fill="url(#k)" stroke="#140f16" stroke-width="3" stroke-linejoin="round"/><path d="M60 22 q8 -6 18 -5 M50 60 q-12 8 -16 22" fill="none" stroke="#b9a8a6" stroke-width="3" stroke-linecap="round" opacity=".7"/><circle cx="66" cy="34" r="4" fill="#2b2430"/><circle cx="84" cy="28" r="3" fill="#2b2430"/><circle cx="40" cy="78" r="3.5" fill="#2b2430"/><g transform="translate(108 74) rotate(14)"><path d="M-11 -8 H11 L15 26 H-15 Z" fill="#b28a47" stroke="#2c1a0b" stroke-width="2.6" stroke-linejoin="round"/><path d="M-8 -4 H8 L10 20 H-10 Z" fill="#39323a" stroke="#2c1a0b" stroke-width="1.8"/><path d="M-8 -8 Q0 -22 8 -8" fill="none" stroke="#2c1a0b" stroke-width="2.6"/><path d="M-6 0 L2 8 L-3 12 L6 19" fill="none" stroke="#b18be0" stroke-width="2.2"/></g>'],
	"brand": [Vector2(150, 170), '<defs><linearGradient id="o" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8a6038"/><stop offset=".55" stop-color="#5e3d20"/><stop offset="1" stop-color="#241710"/></linearGradient></defs><g transform="rotate(14 75 85)"><path d="M66 -14 H82 V22 C104 28 112 50 110 84 C108 118 104 138 100 152 L92 146 L86 158 L78 148 L70 160 L62 148 L54 154 C46 136 40 116 38 84 C36 50 44 28 66 22 Z" fill="url(#o)" stroke="#1c1009" stroke-width="3" stroke-linejoin="round"/><path d="M54 40 Q48 70 54 118 M94 40 Q100 74 94 122 M74 20 V34" fill="none" stroke="#1c1009" stroke-width="1.6" opacity=".55"/><g fill="none" stroke="#1a0e06" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity=".9"><path d="M50 78 C49 62 58 55 68 55 C79 55 87 62 86 78 C86 84 82 87 81 90 V99 H56 V90 C54 87 50 84 50 78 Z M90 112 L99 66 M97 60 C93 50 101 47 100 38 C107 46 106 52 106 58"/></g><g fill="none" stroke="#ecd3a0" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M50 78 C49 62 58 55 68 55 C79 55 87 62 86 78 C86 84 82 87 81 90 V99 H56 V90 C54 87 50 84 50 78 Z M90 112 L99 66 M97 60 C93 50 101 47 100 38 C107 46 106 52 106 58 M63 93 V98 M68.5 93 V98 M74 93 V98"/></g><g fill="#ecd3a0"><circle cx="61" cy="75" r="4.6"/><circle cx="76" cy="75" r="4.6"/><path d="M68.5 81 l-3 6 h6 Z"/></g></g>'],
	"m_arch": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M8 42 V20 Q8 6 24 6 Q40 6 40 20 V42 H31 V23 Q31 16 24 16 Q17 16 17 23 V42 Z"/><path d="M8 26 h7 M33 26 h7 M22 7 l1 8" fill="none" stroke-width="1.5"/></g>'],
	"m_hull": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M4 22 L16 26 L40 22 L45 16 Q44 34 34 40 L14 40 Q6 34 4 22 Z" fill="#c79a62"/><path d="M16 26 V38 M23 26 V40 M30 25 V40" fill="none" stroke-width="1.6"/><path d="M22 25 L16 5 M17 9 L30 14 M18 12 Q26 20 21 22" fill="none"/></g>'],
	"m_mast": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M10 42 L34 10 M20 18 L38 30 M30 7 L42 15 L37 21 L26 13 Z"/></g>'],
	"m_nest": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M8 28 Q24 40 40 28 L36 38 Q24 44 12 38 Z" fill="#b98f55"/><path d="M8 28 Q24 20 40 28 Q24 36 8 28 Z" fill="#7a5630"/><path d="M18 27 q3 -8 6 0 M25 28 q3 -8 6 0" fill="#e9efe0"/></g>'],
	"m_column": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M15 42 H33 M17 38 H31 V14 H17 Z M13 14 H35 V8 H13 Z"/><path d="M22 16 V37 M27 16 V37" fill="none" stroke-width="1.5"/></g>'],
	"m_statue": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M15 42 H33 V36 H15 Z M24 14 C32 18 31 28 33 36 H15 C17 28 16 18 24 14 Z"/><circle cx="24" cy="9" r="5"/><path d="M20 24 h8 v7 h-8 Z" fill="#ffd98a"/></g>'],
	"m_broken_light": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M14 43 L18 14 L23 18 L27 10 L31 16 L34 43 Z"/><path d="M17 26 H32 M16 34 H33" fill="none" stroke-width="1.5"/><path d="M10 20 L4 14 M36 12 L42 6" fill="none" stroke-width="1.8"/></g>'],
	"m_buoy_light": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M10 40 L16 20 H32 L38 40 Z" fill="#c9806a"/><path d="M17 20 V11 H31 V20 Z M15 11 L24 4 L33 11 Z"/><path d="M6 42 q4.5 -4 9 0 t9 0 t9 0 t9 0" fill="none"/></g>'],
	"m_tree": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M23 44 Q26 32 23 24" fill="none" stroke-width="3.6"/><path d="M12 26 C4 22 8 12 16 13 C16 4 32 4 32 13 C42 12 44 23 35 26 C32 31 26 28 24 26 C20 30 14 30 12 26 Z" fill="#b7b45e"/></g>'],
	"m_pier": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M18 4 H30 V40 H18 Z" fill="#c79a62"/><path d="M18 11 H30 M18 18 H30 M18 25 H30 M18 32 H30" fill="none" stroke-width="1.5"/><path d="M15 8 V14 M33 8 V14 M15 30 V38 M33 30 V38" fill="none"/></g>'],
	"m_claw_shell": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M8 40 C4 26 10 14 20 12 C20 4 38 4 40 18 C36 16 32 18 32 22 C36 24 36 30 32 34 C28 28 22 28 20 34 C18 38 14 42 8 40 Z" fill="#8d7f86"/></g>'],
	"m_heron_light": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M15 43 L18 18 H30 L33 43 Z"/><path d="M17 26 H31 L31.6 32 H16.4 Z" fill="#5fa39c"/><path d="M15 18 H33 M19 18 V11 H29 V18"/><path d="M17 11 Q24 1 31 11 Z" fill="#7fb09a"/><path d="M32 43 V33 L38 28 L44 33 V43 Z" fill="#c9b48a"/></g>'],
	"m_upturned": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 32 Q12 14 24 14 Q36 14 44 32 Z" fill="#7fa39c"/><path d="M12 32 L10 42 M36 32 L38 42 M14 24 H34 M4 32 H44" fill="none"/></g>'],
	"m_mill": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M15 44 L18 20 H30 L33 44 Z"/><path d="M16 20 Q24 9 32 20 Z" fill="#5fa39c"/><path d="M24 17 L6 8 L10 3 Z M24 17 L42 26 L38 31 Z M24 17 L33 1 L38 5 Z M24 17 L15 33 L10 29 Z" fill="#cf6a35"/></g>'],
	"m_kite_shed": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M8 42 V22 H40 V42 Z"/><path d="M4 24 L10 11 H40 L45 24 Z" fill="#5fa39c"/><path d="M14 42 V28 H34 V42" fill="#6b5546"/></g>'],
	"m_wind_harp": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M12 42 C6 22 14 8 24 5 C34 8 42 22 36 42" stroke-width="3.4"/><path d="M9 42 H39 M17 40 L21 12 M24 40 V8 M31 40 L27 12"/></g>'],
	"m_stump": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M9 43 L11 24 L16 30 L20 17 L26 26 L31 14 L37 27 L39 43 Z"/><path d="M11 35 H38" fill="none" stroke="#5fa39c" stroke-width="4"/><path d="M20 43 V37 Q24 32 28 37 V43" fill="#6b5546"/></g>'],
	"m_lost_house": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M6 42 V22 L12 26 L16 18 L22 27 L28 22 V10 H36 V24 L42 20 V42 Z"/><path d="M14 42 V33 H21 V42" fill="#6b5546"/></g>'],
	"m_bell_frame": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#7fb09a"><path d="M10 44 L15 8 M38 44 L33 8 M9 9 H39" fill="none" stroke-width="3.4"/><path d="M16 34 Q19 30 19 22 Q19 15 24 15 Q29 15 29 22 Q29 30 32 34 Z"/><path d="M24 34 L23 27" fill="none"/></g>'],
	"r_windrose": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe3a4"/><stop offset=".45" stop-color="#d09f48"/><stop offset="1" stop-color="#6d4415"/></linearGradient><linearGradient id="d" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8a5a1e"/><stop offset="1" stop-color="#4c2d0c"/></linearGradient></defs><ellipse cx="82" cy="150" rx="46" ry="5" fill="#3a2410" opacity=".18"/><g stroke="#2a180a" stroke-linejoin="round" stroke-width="3"><path fill-rule="evenodd" d="M80 22 a56 56 0 1 1 -.1 0 Z M80 33 a45 45 0 1 0 .1 0 Z" fill="url(#b)"/><path d="M80 4 L91 67 L154 78 L91 89 L80 152 L69 89 L6 78 L69 67 Z" fill="url(#b)"/><path d="M80 4 L80 78 L91 67 Z M154 78 L80 78 L91 89 Z M80 152 L80 78 L69 89 Z M6 78 L80 78 L69 67 Z" fill="url(#d)"/><path d="M112 46 L88 70 M112 110 L88 86 M48 110 L72 86 M48 46 L72 70" fill="none" stroke-width="5"/><circle cx="80" cy="78" r="10" fill="#5fa39c"/></g><path d="M44 46 Q60 30 80 30" fill="none" stroke="#fff4d0" stroke-width="3" stroke-linecap="round" opacity=".8"/>'],
	"r_flags": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#74491a"/><stop offset=".3" stop-color="#f6d48b"/><stop offset=".62" stop-color="#c8923d"/><stop offset="1" stop-color="#5f3a11"/></linearGradient></defs><ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M40 146 V16" stroke-width="7" stroke="#5a3a14"/><circle cx="40" cy="14" r="6" fill="url(#b)"/><path d="M42 24 L122 40 L42 58 Z" fill="#efe3c6"/><path d="M42 66 L112 80 L42 96 Z" fill="#2f5f86"/><path d="M42 104 L126 118 L42 134 Z" fill="#e2a93a"/><path d="M60 34 L74 41 L60 48 L52 41 Z" fill="#b53a2b"/><circle cx="62" cy="81" r="7" fill="#efe3c6"/><path d="M58 112 L74 119 L58 126 Z" fill="#5a3a14"/></g>'],
	"r_pearl": [Vector2(160, 160), '<defs><radialGradient id="p" cx=".36" cy=".30" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".4" stop-color="#f3dfe6"/><stop offset=".78" stop-color="#b9a5c4"/><stop offset="1" stop-color="#7d6f96"/></radialGradient><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4c9c0"/><stop offset="1" stop-color="#a8656a"/></linearGradient></defs><ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M18 96 Q80 60 142 96 Q132 146 80 146 Q28 146 18 96 Z" fill="url(#s)"/><path d="M80 146 V88 M52 142 L58 88 M108 142 L102 88 M32 128 L40 90 M128 128 L120 90" fill="none" stroke-width="2.2" opacity=".55"/><circle cx="80" cy="66" r="44" fill="url(#p)"/><path d="M54 54 Q62 34 82 32" fill="none" stroke="#fff" stroke-width="6" opacity=".9"/></g>'],
	"r_spyglass": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#74491a"/><stop offset=".3" stop-color="#f6d48b"/><stop offset=".62" stop-color="#c8923d"/><stop offset="1" stop-color="#5f3a11"/></linearGradient></defs><ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g transform="rotate(-28 80 80)"><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M8 62 H60 V98 H8 Z" fill="#2f6f69"/><path d="M60 58 H106 V102 H60 Z" fill="url(#b)"/><path d="M106 52 H146 V108 H106 Z" fill="url(#b)"/><path d="M4 58 H14 V102 H4 Z M56 54 H66 V106 H56 Z M140 48 H152 V112 H140 Z" fill="#e9c477"/><path d="M20 66 H52" stroke="#9fd0bd" stroke-width="4" opacity=".8"/><path d="M112 60 H136" stroke="#fff0c0" stroke-width="4" opacity=".8"/></g></g>'],
	"r_songbone": [Vector2(160, 160), '<defs><linearGradient id="i" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffaea"/><stop offset=".5" stop-color="#e4d3a8"/><stop offset="1" stop-color="#9b8252"/></linearGradient></defs><ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M34 108 C10 74 34 22 82 22 C132 22 150 70 124 106 C106 132 82 116 84 94 C86 76 106 78 106 66 C106 50 74 48 66 72 C60 92 74 112 66 128 C58 142 44 128 34 108 Z" fill="url(#i)"/><path d="M48 92 C36 68 54 38 84 38" fill="none" stroke="#fff" stroke-width="5" opacity=".85"/></g><g fill="none" stroke="#3d7f8c" stroke-width="4" stroke-linecap="round" opacity=".8"><path d="M130 42 Q148 28 146 10"/><path d="M118 32 Q130 20 128 6"/></g>'],
	"r_goldpear": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#74491a"/><stop offset=".3" stop-color="#f6d48b"/><stop offset=".62" stop-color="#c8923d"/><stop offset="1" stop-color="#5f3a11"/></linearGradient><radialGradient id="y" cx=".36" cy=".34" r=".8"><stop offset="0" stop-color="#fff3b8"/><stop offset=".4" stop-color="#f0bf45"/><stop offset="1" stop-color="#8a5510"/></radialGradient></defs><ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M80 30 Q82 14 94 6" fill="none" stroke-width="6" stroke="#5a3a14"/><path d="M92 14 Q120 2 128 26 Q104 36 92 14 Z" fill="#6f9440"/><path d="M80 28 C102 28 100 58 112 78 C132 112 114 146 80 146 C46 146 28 112 48 78 C60 58 58 28 80 28 Z" fill="url(#y)"/><path d="M124 92 q-12 2 -10 12 q-11 2 -7 13 q-6 8 6 14 Q134 118 124 92 Z" fill="#fff6d2"/><path d="M60 82 Q64 62 70 48" fill="none" stroke="#fffbe0" stroke-width="6" opacity=".85"/></g>'],
	"r_moonbook": [Vector2(160, 160), '<defs><linearGradient id="n" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34467f"/><stop offset="1" stop-color="#121a3a"/></linearGradient></defs><ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M26 26 H124 Q134 26 134 36 V140 H36 Q26 140 26 130 Z" fill="url(#n)"/><path d="M36 140 Q26 140 26 131 Q26 123 36 123 H134" fill="#ead9ac"/><path d="M96 42 A32 32 0 1 0 108 92 A26 26 0 0 1 96 42 Z" fill="#f0e2b4"/><circle cx="112" cy="48" r="3.4" fill="#f0e2b4" stroke="none"/><circle cx="120" cy="66" r="2.6" fill="#f0e2b4" stroke="none"/><circle cx="46" cy="104" r="2.6" fill="#f0e2b4" stroke="none"/></g><g fill="none" stroke="#d9b45c" stroke-width="3"><path d="M34 34 H126 V116 H34 Z"/></g>'],
	"r_roseglass": [Vector2(160, 160), '<ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><circle cx="80" cy="76" r="66" fill="#5b5046"/><g stroke-width="2.6"><path d="M80 76 C66 54 68 34 80 22 C92 34 94 54 80 76 Z" fill="#2f63d6"/><path d="M80 76 C102 62 122 64 134 76 C122 88 102 90 80 76 Z" fill="#c8323c"/><path d="M80 76 C94 98 92 118 80 130 C68 118 66 98 80 76 Z" fill="#2c9a62"/><path d="M80 76 C58 90 38 88 26 76 C38 64 58 62 80 76 Z" fill="#e8ac32"/><circle cx="112" cy="44" r="13" fill="#2c9a62"/><circle cx="112" cy="108" r="13" fill="#2f63d6"/><circle cx="48" cy="108" r="13" fill="#c8323c"/><circle cx="48" cy="44" r="13" fill="#e8ac32"/><circle cx="80" cy="76" r="9" fill="#f2d48a"/></g></g>'],
	"r_magnet": [Vector2(160, 160), '<ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M26 104 V64 A54 54 0 0 1 134 64 V104 H100 V66 A20 20 0 0 0 60 66 V104 Z" fill="#c3392f"/><path d="M26 104 H60 V130 H26 Z M100 104 H134 V130 H100 Z" fill="#cfd3d6"/><path d="M40 70 A40 40 0 0 1 72 26" fill="none" stroke="#f6a99c" stroke-width="6" opacity=".9"/></g><g fill="none" stroke="#b9822f" stroke-width="3.4" stroke-linecap="round"><path d="M70 118 l6 -9 M80 128 v-11 M90 118 l-6 -9 M66 138 l8 -5 M94 138 l-8 -5"/></g>'],
	"m_beach_camp": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M6 22 L14 10 H42 L36 22 Z" fill="#efe0bb"/><path d="M13 22 L20 10 M22 22 L28 10 M30 22 L35 10" stroke="#c3392f" stroke-width="4"/><path d="M8 22 V42 M34 22 V42 M42 10 V34"/></g>'],
	"m_stone_face": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M12 40 Q8 14 24 8 Q40 14 36 40 Z" fill="#c9bda2"/><path d="M12 18 H36" stroke-width="4"/><path d="M16 26 Q19 28 21 26 M27 26 Q30 28 32 26 M24 25 L22 32 H25 M20 37 H28"/></g>'],
	"m_winter_cabin": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M8 24 L24 9 L40 24 Z" fill="#f4f4ee"/><path d="M12 24 H36 V42 H12 Z" fill="#b5483a"/><path d="M20 42 V31 H28 V42" fill="#6b3f1c"/></g>'],
	"m_ice_cave": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M5 42 Q6 12 24 10 Q42 12 43 42 Z" fill="#bfe2ec"/><path d="M14 42 Q15 24 24 23 Q33 24 34 42 Z" fill="#2f5566"/></g>'],
	"m_shell_stage": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M24 40 C4 38 4 14 24 8 C44 14 44 38 24 40 Z" fill="#eebcb4"/><path d="M24 39 V12 M24 39 L12 17 M24 39 L36 17" fill="none"/><path d="M12 40 H36" /></g>'],
	"m_lookout": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M8 22 L24 8 L40 22 Z" fill="#d8a94a"/><path d="M13 22 V42 M35 22 V42 M13 32 H35" fill="none"/></g>'],
	"m_whale_house": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M6 24 L16 14 H40 L43 24 Z" fill="#4c7a6e"/><path d="M8 24 H41 V42 H8 Z" fill="#b98a52"/><path d="M20 42 V32 A4 4 0 0 1 28 32 V42" fill="#5a3516"/><circle cx="24" cy="10" r="4" fill="#e9c477"/></g>'],
	"m_whale_ribs": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M8 42 Q8 12 24 10 M40 42 Q40 12 24 10 M15 42 Q15 20 24 18 M33 42 Q33 20 24 18" fill="none" stroke="#6b5a34" stroke-width="3.4"/></g>'],
	"m_moon_well": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><circle cx="24" cy="15" r="9" fill="none"/><circle cx="24" cy="15" r="4" fill="#f0e2b4"/><ellipse cx="24" cy="36" rx="16" ry="7" fill="#26356b"/></g>'],
	"m_pear_tree": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M24 42 Q20 30 25 24" stroke-width="5"/><path d="M6 20 Q8 6 24 7 Q42 5 43 20 Q36 27 24 24 Q12 27 6 20 Z" fill="#6f9440"/><circle cx="14" cy="25" r="3" fill="#f0bf45"/><circle cx="34" cy="25" r="3" fill="#f0bf45"/><circle cx="25" cy="18" r="3" fill="#f0bf45"/></g>'],
	"m_rose_window": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M8 42 V20 Q24 -2 40 20 V42 Z" fill="#b8a88c"/><circle cx="24" cy="24" r="10" fill="#2f63d6"/><path d="M24 14 V34 M14 24 H34 M17 17 L31 31 M31 17 L17 31" stroke-width="1.8"/></g>'],
	"m_ship_bow": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M6 40 Q10 20 24 24 Q36 27 38 10 Q44 10 41 17 Q40 36 26 42 Z" fill="#4f8080"/><circle cx="20" cy="32" r="2.4" fill="#2a180a"/></g>'],
	"m_yard_shed": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M6 20 L14 11 H42 L40 20 Z" fill="#5d6670"/><path d="M9 20 V41 M38 20 V41 M9 41 H38" fill="none"/><circle cx="24" cy="33" r="6" fill="none"/></g>'],
	"m_yard_crane": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M24 42 V16 M16 42 L24 22 L32 42" fill="none" stroke-width="3"/><path d="M6 15 H40" stroke-width="4.5"/><path d="M10 16 V28 q0 4 4 3" fill="none"/></g>'],
	"r_firstlamp": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#74491a"/><stop offset=".3" stop-color="#f6d48b"/><stop offset=".62" stop-color="#c8923d"/><stop offset="1" stop-color="#5f3a11"/></linearGradient><radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffdf8e" stop-opacity=".95"/><stop offset=".5" stop-color="#ffc55e" stop-opacity=".35"/><stop offset="1" stop-color="#ffc55e" stop-opacity="0"/></radialGradient></defs><circle cx="80" cy="86" r="70" fill="url(#g)"/><ellipse cx="80" cy="150" rx="40" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round"><path d="M56 44 Q80 -10 104 44" fill="none" stroke-width="4"/><path d="M58 60 L66 42 H94 L102 60 Z" fill="url(#b)"/><path d="M62 60 H98 L104 122 H56 Z" fill="#fff0c0" fill-opacity=".75"/><path d="M80 74 C94 92 92 112 80 116 C68 112 66 92 80 74 Z" fill="#ffb545"/><path d="M80 90 C87 99 86 110 80 112 C74 110 73 99 80 90 Z" fill="#fff6d6" stroke-width="1.6" stroke="#e09a30"/><path d="M50 122 H110 L114 146 H46 Z" fill="url(#b)"/><path d="M68 60 L62 122 M92 60 L98 122" fill="none"/><path d="M94 130 q8 3 6 10" fill="none"/></g><path d="M60 134 l5 6 l-5 0 M70 132 v9 M70 137 l6 -5 M70 137 l6 4" fill="none" stroke="#5f3a11" stroke-width="2"/>'],
	"r_tongue": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5b3b16"/><stop offset=".32" stop-color="#e3bd74"/><stop offset=".66" stop-color="#a87632"/><stop offset="1" stop-color="#4a2d0d"/></linearGradient><linearGradient id="v" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9fd0bd"/><stop offset="1" stop-color="#3d766a"/></linearGradient></defs><ellipse cx="80" cy="152" rx="34" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#2a180a" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"><path d="M80 6 a11 11 0 1 1 -.1 0 Z M80 13 a4.5 4.5 0 1 0 .1 0 Z" fill="url(#b)" fill-rule="evenodd"/><path d="M73 27 H87 L90 48 L106 62 Q96 66 90 62 L88 62 C108 78 112 112 80 146 C48 112 52 78 72 62 L70 62 Q64 66 54 62 L70 48 Z" fill="url(#b)"/><path d="M80 146 C70 134 74 122 80 118 C86 122 90 134 80 146 Z" fill="url(#v)"/><path d="M66 82 q7 6 14 0 q7 6 14 0 M63 95 q8 6 17 0 q9 6 17 0 M64 108 q8 6 16 0 q8 6 16 0" fill="none" stroke-width="2.4"/><circle cx="73" cy="126" r="2.6" fill="#2a180a"/><circle cx="87" cy="126" r="2.6" fill="#2a180a"/></g><path d="M66 74 C58 90 60 108 68 122" fill="none" stroke="#fff0c4" stroke-width="3" stroke-linecap="round" opacity=".6"/>'],
	"r_keystone": [Vector2(160, 160), '<defs><linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3feff"/><stop offset=".45" stop-color="#93dcea"/><stop offset="1" stop-color="#2b7f9c"/></linearGradient><radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#bff4ff" stop-opacity=".85"/><stop offset="1" stop-color="#9be6f5" stop-opacity="0"/></radialGradient></defs><circle cx="80" cy="78" r="74" fill="url(#g)"/><ellipse cx="80" cy="150" rx="36" ry="5" fill="#3a2410" opacity=".2"/><g stroke="#163a49" stroke-width="3.2" stroke-linejoin="round"><path d="M38 20 H122 L104 142 H56 Z" fill="url(#c)"/><path d="M38 20 L58 38 H102 L122 20 Z" fill="#e9fcff"/><path d="M58 38 L68 142 M102 38 L92 142" fill="none" stroke-width="2.2"/><path d="M58 38 H102 L92 142 H68 Z" fill="#c9f3fb" fill-opacity=".75"/></g><g stroke="#a8742a" stroke-width="3" stroke-linejoin="round" fill="#ffe7a8"><path d="M73 108 L76 76 H84 L87 108 Z"/><path d="M74 76 Q80 62 86 76 Z"/><path d="M80 58 v-8 M66 66 l-8 -5 M94 66 l8 -5" fill="none" stroke-linecap="round"/></g><path d="M48 32 L60 122" stroke="#fff" stroke-width="3.4" stroke-linecap="round" opacity=".7"/>'],
	"townbell": [Vector2(130, 150), '<g fill="none" stroke="#fff" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round"><path d="M28 20 H102 M40 20 L34 8 M90 20 L96 8"/><path d="M58 20 V32 H72 V20"/><path d="M65 32 C44 34 44 62 40 82 C38 94 32 102 24 108 H106 C98 102 92 94 90 82 C86 62 86 34 65 32 Z"/><path d="M40 84 H90 M34 98 H96"/><path d="M58 108 C58 120 72 120 72 108"/><path d="M12 128 q8 -7 17 0 t17 0 t17 0 t17 0 t17 0 t17 0"/><path d="M14 60 Q6 74 14 88 M116 60 Q124 74 116 88"/></g>', 0.0],
	"turnglass": [Vector2(180, 100), '<g fill="none" stroke="#fff" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round"><path d="M6 66 H62"/><path d="M50 58 L62 66 L50 74"/><circle cx="86" cy="58" r="20"/><path d="M86 38 Q98 58 86 78 Q74 58 86 38 Z"/><path d="M86 78 V88 M70 92 H102"/><path d="M104 48 L160 18"/><path d="M146 18 L160 18 L154 30"/><path d="M112 74 Q124 66 122 52" stroke-dasharray="4 6"/></g>', 0.0],
	"m_town_house": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M8 42 V25 H40 V42 Z"/><path d="M4 26 L17 9 H34 L44 26 Z" fill="#5f8c96"/><path d="M20 42 V32 H28 V42" fill="#6b5546"/><path d="M22 14 h7 v6 h-8 Z" fill="#6b5546"/></g>'],
	"m_town_tower": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M14 45 L16 21 H32 L34 45 Z"/><path d="M15 21 V12 H33 V21" fill="none"/><path d="M12 12 L24 1 L36 12 Z" fill="#5f8c96"/><path d="M20 20 Q20 14 24 14 Q28 14 28 20 Z" fill="#d6a24a"/><path d="M21 45 V36 Q24 32 27 36 V45" fill="#6b5546"/></g>'],
	"m_well": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M10 42 V30 H38 V42 Z"/><path d="M14 30 V17 M34 30 V17" fill="none"/><path d="M8 19 L24 7 L40 19 Z" fill="#5f8c96"/><path d="M24 14 V27" fill="none"/></g>'],
	"m_crystals": [Vector2(48, 48), '<g stroke="#1f4b5c" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#a9e2ee"><path d="M24 4 L31 15 L28 42 H20 L17 15 Z"/><path d="M12 19 L17 27 L17 42 H8 L7 28 Z M36 21 L41 30 L39 42 H30 L31 29 Z"/><path d="M24 4 V40" fill="none" stroke-width="1.6"/></g>'],
	"m_obelisk": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M17 40 L20 11 L24 4 L28 11 L31 40 Z"/><path d="M12 44 V40 H36 V44 Z"/><path d="M24 26 v.1 M21 20 l-1 -2 M27 20 l1 -2 M24 19 v-3" fill="none"/></g>'],
	"m_tent": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 40 L24 9 L42 40 Z" fill="#6b5546"/><path d="M24 9 L20 40 L30 40 Z" fill="#2c211b"/><path d="M21 4 L27 14 M27 4 L21 14" fill="none"/></g>'],
	"m_fire_pit": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M24 6 C27 15 36 19 35 29 C34 36 29 38 24 38 C18 38 13 35 13 28 C13 22 17 20 18 14 C21 17 22 19 22 22 C24 18 25 12 24 6 Z" fill="#e2703a"/><path d="M8 42 L40 36 M8 36 L40 42" fill="none" stroke-width="3.4"/></g>'],
	"m_skull_gate": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M10 44 V12 M38 44 V12 M5 15 H43" fill="none" stroke-width="3.6"/><path d="M17 14 Q17 5 24 5 Q31 5 31 14 Q31 18 28 19 V23 H20 V19 Q17 18 17 14 Z" fill="#efe0bb"/><circle cx="21" cy="13" r="1.6" fill="#3a2410"/><circle cx="27" cy="13" r="1.6" fill="#3a2410"/></g>'],
	"r_mirror": [Vector2(160, 160), '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe3a4"/><stop offset=".45" stop-color="#cf9c45"/><stop offset="1" stop-color="#6d4415"/></linearGradient><radialGradient id="g" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="#d9ece8"/><stop offset=".75" stop-color="#8fb9b6"/><stop offset="1" stop-color="#4c7f80"/></radialGradient></defs><path d="M58 146 H102 L96 128 H64 Z" fill="url(#b)" stroke="#2a180a" stroke-width="4" stroke-linejoin="round"/><path d="M80 128 V116" stroke="#2a180a" stroke-width="10"/><circle cx="80" cy="66" r="52" fill="url(#b)" stroke="#2a180a" stroke-width="4"/><circle cx="80" cy="66" r="42" fill="url(#g)" stroke="#5a3a14" stroke-width="3"/><path d="M52 60 Q58 38 80 34" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".85"/><path d="M80 66 L132 30 M80 66 L140 66 M80 66 L132 100" stroke="#ffdf8e" stroke-width="4" stroke-linecap="round" opacity=".7"/><g fill="#6d4415"><circle cx="80" cy="19" r="3.4"/><circle cx="80" cy="113" r="3.4"/><circle cx="33" cy="66" r="3.4"/><circle cx="127" cy="66" r="3.4"/></g>'],
	"r_signals": [Vector2(160, 160), '<defs><linearGradient id="l" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6e3323"/><stop offset=".6" stop-color="#4a1f16"/><stop offset="1" stop-color="#25100b"/></linearGradient></defs><g transform="rotate(-7 80 80)"><path d="M30 24 H122 Q130 24 130 32 V136 H38 Q30 136 30 128 Z" fill="url(#l)" stroke="#1c0d07" stroke-width="4" stroke-linejoin="round"/><path d="M38 136 Q30 136 30 128 Q30 121 38 121 H130" fill="#ead9ac" stroke="#1c0d07" stroke-width="3"/><path d="M42 24 V121" stroke="#1c0d07" stroke-width="3" opacity=".6"/><g stroke="#1c0d07" stroke-width="2.6" stroke-linejoin="round"><path d="M56 40 H86 V60 H56 Z" fill="#efe0bb"/><path d="M56 40 L86 60 V40 Z" fill="#b53a2b"/><path d="M92 40 H120 V60 H92 Z" fill="#2f6f78"/><circle cx="106" cy="50" r="5.5" fill="#efe0bb"/><path d="M56 68 H86 V88 H56 Z" fill="#e2b45a"/><path d="M66 68 H76 V88 H66 Z" fill="#25323c"/><path d="M92 68 H120 V88 H92 Z" fill="#efe0bb"/><path d="M92 78 H120 V88 H92 Z" fill="#b53a2b"/></g><path d="M74 104 Q74 95 86 95 Q98 95 98 104 Q98 108 95 109 V113 H77 V109 Q74 108 74 104 Z" fill="#ead9ac" stroke="#1c0d07" stroke-width="2.4"/><circle cx="81" cy="103" r="2.2" fill="#1c0d07"/><circle cx="91" cy="103" r="2.2" fill="#1c0d07"/></g>'],
	"m_burnt_boat": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M4 24 Q24 30 44 24 Q40 38 32 40 H16 Q8 38 4 24 Z" fill="#5a4334"/><path d="M14 27 V39 M24 28 V40 M34 27 V39" fill="none" stroke-width="1.5"/><path d="M18 18 q-4 -6 1 -12 M28 18 q-4 -6 1 -12" fill="none" stroke-width="1.7" opacity=".7"/></g>'],
	"m_waterfall": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M10 6 H38 M14 8 Q16 24 12 40 M20 8 V40 M27 8 V40 M34 8 Q32 24 36 40" fill="none" stroke="#2f6f78"/></g>'],
	"m_home": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M17 42 L20 18 H28 L31 42 Z"/><path d="M18 18 H30 V14 H18 Z M20 14 V8 H28 V14 Z" fill="#ffd98a"/><path d="M19 8 L24 3 L29 8 Z" fill="#3f8f87"/><path d="M18.5 30 H29.5 V36 H18 Z" fill="#3f8f87"/><path d="M15 10 L5 6 M15 12 L5 15 M33 10 L43 6 M33 12 L43 15" fill="none" stroke="#c98f2e"/></g>'],
	"m_f_note": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M12 6 H36 V42 H12 Z"/><path d="M17 14 H31 M17 21 H31 M17 28 H27" fill="none" stroke-width="2"/></g>'],
	"m_f_chest": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M7 22 H41 V40 H7 Z M7 22 Q8 10 24 10 Q40 10 41 22 Z" fill="#c98f4a"/><path d="M20 20 H28 V29 H20 Z" fill="#ffd98a"/></g>'],
	"m_f_lantern": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M15 16 H33 L36 40 H12 Z" fill="#ffdc84"/><path d="M17 16 Q24 4 31 16 M10 41 H38" fill="none"/><path d="M24 22 C29 29 28 35 24 36 C20 35 19 29 24 22 Z" fill="#fffbe6" stroke="#c98f2e" stroke-width="1.6"/></g>'],
	"m_f_pet": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><ellipse cx="24" cy="31" rx="10" ry="8.5" fill="#8a5c34"/><ellipse cx="11" cy="21" rx="3.6" ry="5" fill="#8a5c34"/><ellipse cx="19" cy="13" rx="3.8" ry="5.3" fill="#8a5c34"/><ellipse cx="29" cy="13" rx="3.8" ry="5.3" fill="#8a5c34"/><ellipse cx="37" cy="21" rx="3.6" ry="5" fill="#8a5c34"/></g>'],
	"sketch": [Vector2(48, 48), '<path d="M7 41 H33 M7 41 V9 H29" /><path d="M41 6 L45 10 L25 31 L19 33 L21 27 Z" fill="#fff" fill-opacity=".28"/><path d="M12 32 q4 -7 8 -4 M12 16 h9"/>', 3.0],
	"m_f_sight": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"><path d="M33 5 L42 14 L18 38 L9 29 Z" fill="#e9b44c"/><path d="M33 5 L37 1 L46 10 L42 14 Z" fill="#c8553d"/><path d="M9 29 L18 38 L4 43 Z" fill="#f3dfb8"/><path d="M6 38 L4 43 L9 41 Z" fill="#3a2410"/></g>'],
	"x_here": [Vector2(48, 48), '<g fill="none" stroke-linecap="round"><path d="M10 11 C18 19 30 29 39 38 M38 9 C31 20 19 29 9 39" stroke="#5a1408" stroke-width="9" opacity=".35"/><path d="M10 11 C18 19 30 29 39 38 M38 9 C31 20 19 29 9 39" stroke="#b3261a" stroke-width="6.5"/></g>'],
	"x_dug": [Vector2(48, 48), '<g fill="none" stroke-linecap="round" opacity=".55"><path d="M10 11 C18 19 30 29 39 38 M38 9 C31 20 19 29 9 39" stroke="#6b3a22" stroke-width="5"/><circle cx="24" cy="24" r="21" stroke="#6b3a22" stroke-width="2.5"/></g>'],
	"here": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.6" stroke-linejoin="round"><path d="M24 46 C14 31 9 26 9 18 A15 15 0 0 1 39 18 C39 26 34 31 24 46 Z" fill="#e2b13c"/><circle cx="24" cy="18" r="6" fill="#8c2f1c"/></g>'],
	"m_f_look": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"><g transform="rotate(-30 24 24)"><path d="M5 19 H20 V29 H5 Z" fill="#4c7a6e"/><path d="M20 17 H32 V31 H20 Z" fill="#d8a94a"/><path d="M32 14 H43 V34 H32 Z" fill="#e9c477"/></g><path d="M24 30 L16 44 M24 30 L32 44"/></g>'],
	"m_f_chart": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><path d="M8 10 L19 14 L30 9 L40 13 V38 L30 34 L19 39 L8 35 Z"/><path d="M19 14 V39 M30 9 V34" fill="none" stroke-width="1.7"/><path d="M24 20 l5 5 M29 20 l-5 5" fill="none" stroke="#b03a26" stroke-width="2.4"/></g>'],
	"m_f_key": [Vector2(48, 48), '<g stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="#efe0bb"><circle cx="16" cy="16" r="8" fill="#e2b45a"/><path d="M22 22 L39 39 M33 33 L38 28 M37 37 L41 33" fill="none" stroke-width="4"/></g>'],
	"rose": [Vector2(120, 120), '<g stroke="#3a2410" stroke-linejoin="round"><circle cx="60" cy="60" r="42" fill="none" stroke-width="1.6"/><circle cx="60" cy="60" r="37" fill="none" stroke-width="1"/><path d="M60 60 L68 52 L60 12 Z M60 60 L68 68 L108 60 Z M60 60 L52 68 L60 108 Z M60 60 L52 52 L12 60 Z" fill="#3a2410" stroke-width="1.4"/><path d="M60 60 L52 52 L60 12 Z M60 60 L68 52 L108 60 Z M60 60 L68 68 L60 108 Z M60 60 L52 68 L12 60 Z" fill="#efe0bb" stroke-width="1.4"/><path d="M60 60 L82 38 M60 60 L82 82 M60 60 L38 82 M60 60 L38 38" stroke-width="2.4"/></g><path d="M52 8 L60 0 L68 8" fill="none" stroke="#a03a24" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'],
	"serpent": [Vector2(150, 60), '<g fill="none" stroke="#3a2410" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M10 44 Q8 20 24 14 Q36 10 38 20 L28 22 Q22 26 24 44" fill="#a9bfa0"/><path d="M46 44 Q48 22 62 22 Q76 22 78 44 L68 44 Q68 32 62 32 Q56 32 56 44 Z" fill="#a9bfa0"/><path d="M94 44 Q96 28 106 28 Q118 28 120 44 L111 44 Q111 37 106 37 Q102 37 102 44 Z" fill="#a9bfa0"/><path d="M134 44 Q134 32 144 28 Q142 36 146 40" fill="#a9bfa0"/><path d="M4 48 q8 -5 16 0 t16 0 t16 0 t16 0 t16 0 t16 0 t16 0 t16 0 t12 0"/></g><circle cx="27" cy="17" r="1.6" fill="#3a2410"/>'],
}
