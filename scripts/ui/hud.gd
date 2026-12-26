class_name Hud
extends CanvasLayer
# In-game interface: resource bar, tide gauge, action bar, context panel, banners, toasts and dialogs.

var game
var root: Control
var top: PanelContainer
var day_lbl: Label
var phase_icon: TextureRect
var res_lbls := {}
var light_bar: ProgressBar
var tide_panel: PanelContainer
var tide_box: VBoxContainer
var tide_tip: Label              # which roads the tide opens: gives up its place in the same way
var actions: HBoxContainer
var main_btn: Button
var night_box: HBoxContainer
var next_btn: Button             # over the bottom row, while there is a wave to be called
var wave_lbl: Label
var flare_btn: Button
var mods_lbl: Label
var speed_btn: Button
var menu_btn: Button
var beam_btn: Button
var ally_btn: Button
var ctx: PanelContainer
var ctx_box: VBoxContainer
var preview: PanelContainer
var lanes_lbl: Label             # which ways they come tonight: gives up its place when the panels below need it
var preview_box: VBoxContainer
var banner: Label
var banner_band: TextureRect
var banner_sub: Label
var toasts: VBoxContainer
var dialog_layer: Control
var dim: ColorRect
var hint: Label
var boss_bar: ProgressBar
var boss_box: VBoxContainer
var boss_lbl: Label
var bottom_wrap: VBoxContainer
var bottom_bar: PanelContainer     # the buttons at the bottom
var exploring := false

func _ready() -> void:
	layer = 5
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = UI.theme()
	add_child(root)
	_top_bar()
	_tide_panel()
	_bottom()
	_context()
	_preview()
	_banner()
	_toasts()
	_boss_bar()
	dialog_layer = Control.new()
	dialog_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	dialog_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dialog_layer.theme = UI.theme()
	add_child(dialog_layer)
	G.changed.connect(refresh)
	G.toast.connect(toast)
	root.resized.connect(func():
		if game and is_instance_valid(game.trader) and game.dir.phase == "day":
			game._update_actions.call_deferred())

# ---------- top bar ----------
func _top_bar() -> void:
	top = PanelContainer.new()
	top.set_anchors_preset(Control.PRESET_CENTER_TOP)
	top.grow_horizontal = Control.GROW_DIRECTION_BOTH
	top.position.y = 10
	root.add_child(top)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 18)
	top.add_child(h)
	phase_icon = UI.icon("sun", 34)
	h.add_child(phase_icon)
	day_lbl = UI.title("Day 1", 26)
	day_lbl.custom_minimum_size.x = 120
	h.add_child(day_lbl)
	h.add_child(_sep())
	for k in ["brass", "glass", "charts"]:
		var b := HBoxContainer.new()
		b.add_theme_constant_override("separation", 6)
		b.add_child(UI.icon(k, 30))
		var l := UI.label("0", 22, UI.PALE, "AlegreyaSans-Bold")
		l.custom_minimum_size.x = 40 if k != "brass" else 56
		b.add_child(l)
		b.tooltip_text = {"brass": "Brass: build and upgrade defences.", "glass": "Sea Glass: buildings and the lighthouse.", "charts": "Charts: needed to explore new waters."}[k]
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		res_lbls[k] = l
		h.add_child(b)
	h.add_child(_sep())
	var lb := HBoxContainer.new()
	lb.add_theme_constant_override("separation", 6)
	lb.add_child(UI.icon("light", 32))
	light_bar = ProgressBar.new()
	light_bar.custom_minimum_size = Vector2(150, 22)
	light_bar.show_percentage = false
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.05, 0.08, 0.1)
	bg.border_color = Color(0.55, 0.4, 0.18)
	bg.set_border_width_all(2)
	bg.set_corner_radius_all(8)
	var fg := StyleBoxFlat.new()
	fg.bg_color = Color(1.0, 0.76, 0.35)
	fg.set_corner_radius_all(7)
	fg.shadow_color = Color(1.0, 0.7, 0.3, 0.5)
	fg.shadow_size = 4
	light_bar.add_theme_stylebox_override("background", bg)
	light_bar.add_theme_stylebox_override("fill", fg)
	light_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	lb.add_child(light_bar)
	var ll := UI.label("20", 20, UI.PALE, "AlegreyaSans-Bold")
	res_lbls["light"] = ll
	lb.add_child(ll)
	lb.tooltip_text = "The Light: the lighthouse's strength. Creatures that reach it drain it. If it goes out, the night is lost."
	lb.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(lb)
	h.add_child(_sep())
	var mb := UI.button("Menu", func(): game.open_menu())
	mb.custom_minimum_size = Vector2(90, 40)
	menu_btn = mb
	h.add_child(mb)

func _sep() -> Control:
	var r := ColorRect.new()
	r.color = Color(0.75, 0.58, 0.28, 0.6)
	r.custom_minimum_size = Vector2(2, 30)
	r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return r

# ---------- tide ----------
func _tide_panel() -> void:
	tide_panel = PanelContainer.new()
	tide_panel.position = Vector2(14, 84)
	tide_panel.custom_minimum_size.x = 250
	root.add_child(tide_panel)
	tide_box = VBoxContainer.new()
	tide_box.add_theme_constant_override("separation", 4)
	tide_panel.add_child(tide_box)

func refresh_tide() -> void:
	tide_tip = null
	tide_panel.tooltip_text = ""
	for c in tide_box.get_children():
		c.queue_free()
	var d := int(G.state.day)
	var h := HBoxContainer.new()
	h.add_child(UI.icon("tide", 30))
	h.add_child(UI.title("The Tide", 22))
	tide_box.add_child(h)
	var dusk_low := Director.dusk_low(d)
	var now_low: bool = game.dir.low if game.dir.phase == "night" else dusk_low
	if game.dir.phase == "night":
		var after_mid: bool = game.dir.wave >= 2
		tide_box.add_child(_tide_row("Now", now_low, true))
		if not after_mid:
			tide_box.add_child(_tide_row("Midnight", not now_low, false))
	else:
		tide_box.add_child(_tide_row("Dusk", dusk_low, true))
		tide_box.add_child(_tide_row("Midnight", not dusk_low, false))
	if game.dir.phase == "night":
		return
	var tip := ""
	var lane_low: String = game.dir.tide_lane_name(true)
	var lane_high: String = game.dir.tide_lane_name(false)
	if lane_low == "" and lane_high == "":
		tip = "Everything comes up the South Road for now."
	else:
		var parts: Array = []
		if lane_low != "":
			parts.append("LOW tide opens %s." % game.world.lanes[lane_low].title)
		if lane_high != "":
			parts.append("HIGH tide opens %s." % game.world.lanes[lane_high].title)
		tip = ("Four roads are always open: South, West, Gale and North. " if G.zone_open(9) else "The South Road, the West Causeway and the Gale Road are always open. " if G.zone_open(10) else ("The South Road and the West Causeway are always open. " if G.zone_open(3) else "The South Road is always open. ")) + " ".join(parts)
	if G.is_spring(d):
		tip += "\nSpring tide tonight: expect more creatures."
	if Weather.SAYS.has(Weather.of(d)):
		tip += "\n" + str(Weather.SAYS[Weather.of(d)])
	var l := UI.label(tip, 15, Color(0.82, 0.9, 0.9))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 250
	tide_tip = l
	tide_panel.tooltip_text = tip.replace(". ", ".\n")
	tide_box.add_child(l)

func _tide_row(when: String, low: bool, now: bool) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	var a := UI.label(when, 18, UI.GOLD if now else Color(0.7, 0.75, 0.75), "AlegreyaSans-Bold")
	a.custom_minimum_size.x = 86
	h.add_child(a)
	var b := UI.label("LOW" if low else "HIGH", 18, Color(0.95, 0.85, 0.6) if low else Color(0.5, 0.85, 1.0), "Cinzel")
	h.add_child(b)
	var bar := ColorRect.new()
	bar.color = Color(0.3, 0.75, 0.8, 0.9)
	bar.custom_minimum_size = Vector2(16 if low else 60, 8)
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(bar)
	return h

# ---------- bottom ----------
func _bottom() -> void:
	var wrap := VBoxContainer.new()
	wrap.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	wrap.grow_horizontal = Control.GROW_DIRECTION_BOTH
	wrap.grow_vertical = Control.GROW_DIRECTION_BEGIN
	wrap.position.y = -16
	wrap.alignment = BoxContainer.ALIGNMENT_END
	wrap.add_theme_constant_override("separation", 8)
	root.add_child(wrap)
	bottom_wrap = wrap
	hint = UI.label("", 21, Color(1, 0.95, 0.85))
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	hint.visible = false
	hint.add_theme_stylebox_override("normal", plate())
	hint.add_to_group("keys")
	hint.set_meta("says", "")
	wrap.add_child(hint)
	next_btn = UI.button("", func(): game.call_wave(), false, 330)
	next_btn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	next_btn.tooltip_text = "Do not wait for them: bring the next wave on now, and there is a little brass in it."
	next_btn.visible = false
	wrap.add_child(next_btn)
	bottom_bar = PanelContainer.new()
	bottom_bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	wrap.add_child(bottom_bar)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	bottom_bar.add_child(h)
	actions = HBoxContainer.new()
	actions.add_theme_constant_override("separation", 8)
	h.add_child(actions)
	night_box = HBoxContainer.new()
	night_box.add_theme_constant_override("separation", 12)
	night_box.visible = false
	h.add_child(night_box)
	night_box.add_child(UI.icon("moon", 30))
	wave_lbl = UI.title("Wave 1 / 3", 22)
	night_box.add_child(wave_lbl)
	mods_lbl = UI.label("", 17, Color(0.75, 0.88, 0.92), "AlegreyaSans-Bold")
	night_box.add_child(mods_lbl)
	flare_btn = UI.button("", func(): game.toggle_flare())
	flare_btn.custom_minimum_size.x = 150
	flare_btn.icon = Art.tex("ui/icon_sun")
	flare_btn.add_theme_constant_override("icon_max_width", 24)
	flare_btn.tooltip_text = Keys.say("Fire a flare from the lamp room. Red burns and stuns whatever is under it. Later there are star shells, in whose light\nnothing can hide and everything hits twice as hard, and moon flares, which stop them in their tracks. {flare} again: another kind.")
	night_box.add_child(flare_btn)
	beam_btn = UI.button("", func(): game.toggle_beam())
	beam_btn.custom_minimum_size.x = 138
	beam_btn.icon = Art.tex("ui/icon_light")
	beam_btn.add_theme_constant_override("icon_max_width", 24)
	beam_btn.tooltip_text = "Take hold of the lighthouse beam and point it with the mouse for a few seconds.\nIt burns much hotter while somebody is holding it. Then it needs a while to recover."
	beam_btn.visible = false
	night_box.add_child(beam_btn)
	ally_btn = UI.button("", func(): game.toggle_ally())
	ally_btn.custom_minimum_size.x = 138
	ally_btn.icon = Art.tex("ui/icon_tide")
	ally_btn.add_theme_constant_override("icon_max_width", 24)
	ally_btn.tooltip_text = "Call the serpent, once every night. Click where she should turn her light:\nshe comes up on the nearer side of the island and burns whatever is there."
	ally_btn.visible = false
	night_box.add_child(ally_btn)
	speed_btn = UI.button("Speed x1", func(): game.toggle_speed())
	speed_btn.custom_minimum_size.x = 120
	night_box.add_child(speed_btn)
	main_btn = UI.button("Light the Lamps", func(): game.main_action(), true, 230)
	main_btn.custom_minimum_size.y = 54
	main_btn.add_theme_font_size_override("font_size", 24)
	main_btn.add_theme_font_override("font", UI.font("Cinzel"))
	h.add_child(main_btn)

# what is behind a line of writing that stands over the island, so that it can be read on sand and snow as well
static func plate() -> StyleBoxFlat:
	var p := StyleBoxFlat.new()
	p.bg_color = Color(0.03, 0.09, 0.12, 0.82)
	p.set_corner_radius_all(9)
	p.content_margin_left = 18
	p.content_margin_right = 18
	p.content_margin_top = 4
	p.content_margin_bottom = 6
	return p

func set_actions(list: Array) -> void:
	for c in actions.get_children():
		c.visible = false
		c.queue_free()
	for a in list:
		var b := UI.button(a.text, a.cb)
		b.custom_minimum_size = Vector2(0, 50)
		if a.has("icon"):
			b.icon = Art.tex("ui/icon_" + a.icon)
			b.add_theme_constant_override("icon_max_width", 28)
		b.disabled = a.get("disabled", false)
		b.tooltip_text = a.get("tip", "")
		if a.has("look"):
			a.look.call(b)
		if a.has("pad"):
			b.set_meta("pad", a.pad)
		actions.add_child(b)
	fit_row()

# The bottom row is never wider than the screen: first everything in it is drawn a little closer together, then the plainest buttons
# keep only their picture. What they are called is still there when the mouse is on them.
const PLAIN := ["Pets", "Journal", "Stones"]
const NEXT := ["Buildings", "Old Wen", "Boat Trip"]
func fit_row() -> void:
	var room := root.size.x - 16.0
	for step in 6:
		actions.add_theme_constant_override("separation", 8 if step == 0 else 4)
		main_btn.custom_minimum_size.x = 230 if step < 2 else 200
		main_btn.add_theme_font_size_override("font_size", 24 if step < 2 else 21)
		for b in actions.get_children() + night_box.get_children():
			if not b is Button or not b.visible:
				continue
			if step > 0:
				b.add_theme_font_size_override("font_size", 18 if step < 3 else 17)
				b.add_theme_constant_override("icon_max_width", 24)
			else:
				b.remove_theme_font_size_override("font_size")
			if (step > 1 and b.text in PLAIN) or (step > 3 and b.text in NEXT) or (step > 4 and b.icon and b.text != ""):
				b.tooltip_text = b.text + "\n" + b.tooltip_text
				b.text = ""
		if step > 0:
			mods_lbl.add_theme_font_size_override("font_size", 17 - mini(step, 3))
		if bottom_bar.get_combined_minimum_size().x <= room:
			return

# out on a trip: only the top bar, banners, toasts and dialogs stay
func set_explore(on: bool) -> void:
	exploring = on
	tide_panel.visible = not on
	preview.visible = not on and night_box.visible == false
	bottom_wrap.visible = not on
	if on:
		ctx.visible = false

func refresh_night() -> void:
	var d := int(G.state.day)
	mods_lbl.text = ", ".join(([Nights.mod_names(d)] if Nights.mod_names(d) != "" else []) + game.dir.dares.map(func(k): return Dares.LIST[k].name))
	var wen := Trader.helps()
	if wen != "":
		mods_lbl.text += ("  |  " if mods_lbl.text != "" else "") + "Wen's " + wen
	mods_lbl.visible = mods_lbl.text != ""
	flare_btn.text = "%s (%s) x%d" % [Director.FLARES[game.flare_kind].name if Director.flare_kinds(d).size() > 1 else "Flare", Keys.called("flare"), game.dir.flares]
	flare_btn.disabled = game.dir.flares <= 0

# how long the beam can still be held, or how nearly it is ready again
func refresh_beam() -> void:
	var dir: Director = game.dir
	ally_btn.visible = bool(G.state.get("ally", false))
	ally_btn.disabled = dir.ally_left <= 0
	ally_btn.text = "Serpent (%s)" % Keys.called("ally")
	beam_btn.visible = int(G.state.lighthouse) >= 4
	if not beam_btn.visible:
		return
	var s := "Beam (%s)" % Keys.called("beam")
	if dir.holding:
		s = "Let go %d" % ceili(dir.beam_left)
	elif dir.beam_rest > 0.0:
		s = "Beam %d%%" % clampi(int(100.0 * (1.0 - dir.beam_rest / Director.BEAM_REST)), 0, 99)
	if beam_btn.text != s:
		beam_btn.text = s
	beam_btn.disabled = not dir.holding and dir.beam_rest > 0.0

# how long until the next wave, and what there is in it for somebody who will not wait
func refresh_next() -> void:
	var dir: Director = game.dir
	next_btn.visible = dir.can_call() and not game.busy
	if next_btn.visible:
		next_btn.text = "Next wave in %d.  Call it now (%s): +%d brass" % [ceili(dir.gap_t), Keys.called("wave"), Director.call_pay(dir.day)]

# a column inside a dialog that scrolls once it is taller than it should be
func roll(v: VBoxContainer, most: float) -> VBoxContainer:
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 10)
	var room := MarginContainer.new()
	room.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	room.add_child(col)
	sc.add_child(room)
	v.add_child(sc)
	var bar := sc.get_v_scroll_bar()
	bar.visibility_changed.connect(func(): room.add_theme_constant_override("margin_right", 12 if bar.visible else 0))
	var fit := func(): sc.custom_minimum_size.y = minf(col.get_combined_minimum_size().y, minf(most, root.size.y - 260.0))
	col.minimum_size_changed.connect(fit)
	fit.call_deferred()
	return col

# between the last creature and the morning there is nothing to press
func night_over() -> void:
	set_night(true)
	bottom_bar.visible = false

func set_night(on: bool) -> void:
	bottom_bar.visible = true
	preview.visible = not on
	actions.visible = not on
	night_box.visible = on
	next_btn.visible = false
	main_btn.visible = not on

# ---------- context (selected pad) ----------
func _context() -> void:
	ctx = PanelContainer.new()
	ctx.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	ctx.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	ctx.grow_vertical = Control.GROW_DIRECTION_BOTH
	ctx.position.x = -14
	ctx.custom_minimum_size.x = 330
	ctx.visible = false
	ctx.minimum_size_changed.connect(_fit_ctx, CONNECT_DEFERRED)
	root.add_child(ctx)
	ctx_box = VBoxContainer.new()
	ctx_box.add_theme_constant_override("separation", 8)
	ctx.add_child(ctx_box)

func clear_ctx() -> void:
	for c in ctx_box.get_children():
		c.queue_free()

func show_ctx(on: bool) -> void:
	ctx.visible = on
	if on:
		ctx.reset_size()
		await get_tree().process_frame
		_fit_ctx()

func _fit_ctx() -> void:
	if not ctx.visible:
		return
	ctx.reset_size()
	# (with larger writing and every defence there is, it would be taller than the screen: then it is drawn a little smaller)
	var k := minf(1.0, (root.size.y - 72.0) / maxf(ctx.size.y, 1.0))
	ctx.scale = Vector2(k, k)
	var big := ctx.size * k
	var lowest := maxf(root.size.y - big.y - 104.0, minf(58.0, root.size.y - big.y - 8.0))
	ctx.position = Vector2(root.size.x - big.x - 14.0, clampf((root.size.y - big.y) * 0.5, minf(80.0, lowest), lowest))

# ---------- next night preview ----------
func _preview() -> void:
	preview = PanelContainer.new()
	preview.position = Vector2(14, 300)
	preview.custom_minimum_size.x = 250
	root.add_child(preview)
	preview_box = VBoxContainer.new()
	preview_box.add_theme_constant_override("separation", 4)
	preview.add_child(preview_box)

func refresh_preview() -> void:
	for c in preview_box.get_children():
		c.queue_free()
	lanes_lbl = null
	var d := int(G.state.day)
	var h := HBoxContainer.new()
	h.add_child(UI.icon("enemy", 28))
	if G.is_calm(d):
		h.add_child(UI.title("Tonight: A Calm Sea", 22))
		preview_box.add_child(h)
		var l := UI.label("A calm sea. Nothing comes tonight.", 17, Color(0.82, 0.9, 0.9))
		preview_box.add_child(l)
		return
	h.add_child(UI.title("Tonight", 22))
	preview_box.add_child(h)
	var ni := Nights.info(d)
	var nl := UI.label(ni.name, 19, Color(1.0, 0.88, 0.6), "AlegreyaSans-Bold")
	preview_box.add_child(nl)
	for m in ni.mods:
		if m in ["boss", "queen", "hollow", "keeper"]:
			continue
		var ml := UI.label("- " + Nights.MODS[m].name, 16, Color(0.75, 0.9, 0.95), "AlegreyaSans-Bold")
		ml.tooltip_text = Nights.MODS[m].desc
		ml.mouse_filter = Control.MOUSE_FILTER_PASS
		preview_box.add_child(ml)
	var star := Nights.named(d)
	if not star.is_empty():
		var sl := UI.label("! " + str(star.name), 16, Color(0.80, 0.66, 1.0), "AlegreyaSans-Bold")
		sl.tooltip_text = str(star.says)
		sl.mouse_filter = Control.MOUSE_FILTER_PASS
		preview_box.add_child(sl)
	var pv := Director.preview(d)
	var row := HFlowContainer.new()
	row.add_theme_constant_override("h_separation", 10)
	for k in pv:
		var b := VBoxContainer.new()
		b.add_theme_constant_override("separation", 0)
		var r := UI.sprite_rect(k + "_main", Vector2(44, 36))
		b.add_child(r)
		var l := UI.label("x%d" % pv[k], 17, UI.PALE, "AlegreyaSans-Bold")
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_child(l)
		b.tooltip_text = G.ENEMIES[k].name + (" (flies)" if G.ENEMIES[k].fly else "")
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		row.add_child(b)
	preview_box.add_child(row)
	if G.word_out(d):
		var gl := UI.label("- Word gets about: " + G.word_says(d), 16, Color(0.95, 0.72, 0.60), "AlegreyaSans-Bold")
		gl.tooltip_text = "Nights that cost next to nothing make the next ones tougher. As soon as one hurts, it goes back again."
		gl.mouse_filter = Control.MOUSE_FILTER_PASS
		preview_box.add_child(gl)
	for k in Trader.st().tonight:
		var wl := UI.label("+ " + str(Trader.GOODS[k].name), 16, Color(1.0, 0.84, 0.5), "AlegreyaSans-Bold")
		wl.tooltip_text = str(Trader.GOODS[k].desc)
		wl.mouse_filter = Control.MOUSE_FILTER_PASS
		preview_box.add_child(wl)
	var lanes_txt := "the South Road"
	if G.zone_open(10):
		lanes_txt += ", the West Causeway, the Gale Road" + (", the North Road" if G.zone_open(9) else "") + (", the Deep Way" if pv.has("strider") or pv.has("firstkeeper") else "") + (", the Swell" if d >= int(MapData.LANES.swell.from_day) else "")
	elif G.zone_open(3):
		lanes_txt += " and the West Causeway"
	var tl1: String = game.dir.tide_lane_name(Director.dusk_low(d))
	var tl2: String = game.dir.tide_lane_name(not Director.dusk_low(d))
	if tl1 != "":
		lanes_txt += ", %s until midnight" % game.world.lanes[tl1].title
	if tl2 != "":
		lanes_txt += ", %s after" % game.world.lanes[tl2].title
	if G.zone_open(8):
		lanes_txt += (", and by" if pv.has("brig") or pv.has("flagship") else ", and by the Landing") + (" the Landing and the Skerries Channel" if pv.has("brig") or pv.has("flagship") else "")
	var l2 := UI.label("They come by %s." % lanes_txt, 15, Color(0.8, 0.86, 0.86))
	l2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l2.custom_minimum_size.x = 250
	lanes_lbl = l2
	preview.tooltip_text = "They come by %s." % lanes_txt.replace(", ", ",\n")
	preview_box.add_child(l2)

# ---------- boss bar ----------
func _boss_bar() -> void:
	boss_box = VBoxContainer.new()
	boss_box.set_anchors_preset(Control.PRESET_CENTER_TOP)
	boss_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	boss_box.position.y = 84
	boss_box.custom_minimum_size.x = 520
	boss_box.visible = false
	root.add_child(boss_box)
	var l := UI.title("The One-Clawed Wreck", 24, UI.VIOLET)
	boss_lbl = l
	l.add_theme_font_override("font", UI.font("AlegreyaSans-Bold"))
	l.add_theme_color_override("font_outline_color", Color(0.04, 0.02, 0.08, 0.95))
	l.add_theme_constant_override("outline_size", 7)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	boss_box.add_child(l)
	boss_bar = ProgressBar.new()
	boss_bar.custom_minimum_size = Vector2(520, 18)
	boss_bar.show_percentage = false
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.05, 0.03, 0.08)
	bg.border_color = Color(0.6, 0.45, 0.2)
	bg.set_border_width_all(2)
	bg.set_corner_radius_all(6)
	var fg := StyleBoxFlat.new()
	fg.bg_color = Color(0.55, 0.25, 0.85)
	fg.set_corner_radius_all(5)
	boss_bar.add_theme_stylebox_override("background", bg)
	boss_bar.add_theme_stylebox_override("fill", fg)
	boss_box.add_child(boss_bar)

# ---------- banner + toasts ----------
func _banner() -> void:
	# a soft dark band, so that it can be read over sunlit paving and snow as well as over the sea at night
	banner_band = TextureRect.new()
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.35, 0.65, 1.0])
	g.colors = PackedColorArray([Color(0.03, 0.05, 0.08, 0.62), Color(0.03, 0.05, 0.08, 0.52), Color(0.03, 0.05, 0.08, 0.26), Color(0.03, 0.05, 0.08, 0.0)])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	gt.width = 256
	gt.height = 128
	banner_band.texture = gt
	banner_band.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	banner_band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	banner_band.modulate.a = 0.0
	root.add_child(banner_band)
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_CENTER)
	v.grow_horizontal = Control.GROW_DIRECTION_BOTH
	v.grow_vertical = Control.GROW_DIRECTION_BOTH
	v.position.y = -150
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(v)
	banner = UI.title("", 64)
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.add_theme_constant_override("outline_size", 12)
	banner.add_theme_font_override("font", UI.font("CinzelDecorative-Bold"))
	v.add_child(banner)
	banner_sub = UI.label("", 26, UI.PALE, "Alegreya")
	banner_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_sub.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	banner_sub.add_theme_constant_override("outline_size", 8)
	v.add_child(banner_sub)
	banner.modulate.a = 0.0
	banner_sub.modulate.a = 0.0

var _banner_tw: Tween
func show_banner(text: String, sub := "", col := UI.GOLD, hold := 2.2) -> void:
	sub = Keys.word(sub)
	banner.text = text
	banner_sub.text = sub
	banner.add_theme_color_override("font_color", col)
	# between the panels at the sides, however long it is and however big the writing
	var free := root.size.x - maxf(560.0, 2.0 * (toasts.size.x + 30.0) if toasts.get_child_count() > 0 else 0.0)
	var wide := UI.font("CinzelDecorative-Bold").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x
	banner.add_theme_font_size_override("font_size", mini(64, int(64.0 * free / maxf(wide, 1.0))))
	var full: int = banner_sub.get_meta("fs", banner_sub.get_theme_font_size("font_size"))
	banner_sub.set_meta("fs", full)
	wide = banner_sub.get_theme_font("font").get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, full).x
	banner_sub.add_theme_font_size_override("font_size", mini(full, int(full * free / maxf(wide, 1.0))))
	if _banner_tw:
		_banner_tw.kill()
	_banner_tw = create_tween()
	banner.scale = Vector2.ONE
	_band_round.call_deferred()
	_banner_tw.tween_property(banner, "modulate:a", 1.0, 0.45)
	_banner_tw.parallel().tween_property(banner_band, "modulate:a", 1.0, 0.45)
	_banner_tw.parallel().tween_property(banner_sub, "modulate:a", 1.0, 0.6)
	_banner_tw.tween_interval(hold)
	_banner_tw.tween_property(banner, "modulate:a", 0.0, 0.8)
	_banner_tw.parallel().tween_property(banner_sub, "modulate:a", 0.0, 0.8)
	_banner_tw.parallel().tween_property(banner_band, "modulate:a", 0.0, 0.8)

func _band_round() -> void:
	var box: Control = banner.get_parent()
	var many := box.get_combined_minimum_size()
	banner_band.size = Vector2(many.x * 1.45 + 120.0, many.y * 1.9)
	banner_band.global_position = box.get_global_rect().get_center() - banner_band.size * 0.5

func _toasts() -> void:
	toasts = VBoxContainer.new()
	toasts.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	toasts.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	toasts.position = Vector2(-14, 84)
	toasts.add_theme_constant_override("separation", 6)
	toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(toasts)

func toast(text: String) -> void:
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := UI.label(text, 18)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 300
	p.add_child(l)
	toasts.add_child(p)
	p.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.25)
	tw.tween_interval(3.6)
	tw.tween_property(p, "modulate:a", 0.0, 0.6)
	tw.tween_callback(p.queue_free)
	for i in toasts.get_child_count() - 5:
		toasts.get_child(i).queue_free()

func set_hint(t: String) -> void:
	hint.set_meta("says", t)
	hint.text = Keys.say(t)
	hint.visible = t != ""

# ---------- refresh ----------
func refresh() -> void:
	if G.state.is_empty():
		return
	day_lbl.text = "Day %d" % int(G.state.day)
	for k in ["brass", "glass", "charts"]:
		res_lbls[k].text = str(int(G.state.get(k, 0)))
	light_bar.max_value = float(maxi(int(G.state.light_max), int(G.state.light)))
	light_bar.value = float(G.state.light)
	res_lbls.light.text = "%d" % int(G.state.light)
	phase_icon.texture = Art.tex("ui/icon_moon" if game and game.dir and game.dir.phase == "night" else "ui/icon_sun")

func _process(_d: float) -> void:
	if tide_panel and preview:
		# a panel does not shrink by itself when there is less in it than the day before
		tide_panel.reset_size()
		preview.reset_size()
		preview.position.y = tide_panel.position.y + tide_panel.size.y + 10
	# messages make room for the panel at a pad
	toasts.position.x = root.size.x - toasts.size.x - 14 - (ctx.size.x * ctx.scale.x + 10 if ctx.visible else 0.0)
	if game and game.dir and game.dir.boss_ref and is_instance_valid(game.dir.boss_ref):
		boss_box.visible = true
		boss_lbl.text = (game.dir.boss_ref.title if game.dir.boss_ref.title != "" else str(G.ENEMIES[game.dir.boss_ref.kind].name)) + ("  -  at the door" if game.dir.boss_ref.at_door else "")
		var hc := Color(1.0, 0.68, 0.38) if game.dir.boss_ref.human else Color(0.86, 0.72, 1.0)
		boss_lbl.add_theme_color_override("font_color", hc)
		(boss_bar.get_theme_stylebox("fill") as StyleBoxFlat).bg_color = Color(0.86, 0.36, 0.10) if game.dir.boss_ref.human else Color(0.55, 0.25, 0.85)
		boss_bar.max_value = game.dir.boss_ref.maxhp
		boss_bar.value = game.dir.boss_ref.hp
	else:
		boss_box.visible = false

# ---------- dialogs ----------
func has_dialog() -> bool:
	return dialog_layer.get_child_count() > 0

func close_dialogs() -> void:
	for c in dialog_layer.get_children():
		c.queue_free()

func dialog(title: String, width := 640, parch := true) -> VBoxContainer:
	var holder := Control.new()
	holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.mouse_filter = Control.MOUSE_FILTER_STOP
	# a page always answers, even if it opens while the game is paused
	holder.process_mode = Node.PROCESS_MODE_ALWAYS
	dialog_layer.add_child(holder)
	var d := ColorRect.new()
	d.color = Color(0.01, 0.03, 0.05, 0.55)
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.add_child(d)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.add_child(center)
	var p := PanelContainer.new()
	if parch:
		p.add_theme_stylebox_override("panel", UI.parchment_box())
	p.custom_minimum_size.x = width
	center.add_child(p)
	UI.keep_on_screen(holder, center, p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	p.add_child(v)
	var em := TextureRect.new()
	em.texture = Art.tex("ui/emblem_top")
	em.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	em.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	em.custom_minimum_size = Vector2(0, 46)
	v.add_child(em)
	if title != "":
		var t := UI.title(title, 32, Color(0.35, 0.2, 0.06) if parch else UI.GOLD)
		t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		if parch:
			t.add_theme_constant_override("outline_size", 0)
		v.add_child(t)
	p.scale = Vector2(0.92, 0.92)
	p.modulate.a = 0.0
	p.pivot_offset = Vector2(width * 0.5, 200)
	var tw := create_tween()
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw.tween_property(p, "modulate:a", 1.0, 0.18)
	tw.parallel().tween_property(p, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	v.set_meta("holder", holder)
	return v

func close(v: Control) -> void:
	if v and v.has_meta("holder"):
		var h: Control = v.get_meta("holder")
		if is_instance_valid(h):
			h.queue_free()

func button_row(v: VBoxContainer, btns: Array) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 14)
	for b in btns:
		h.add_child(b)
	v.add_child(h)
	return h

func scene_image(name: String, h := 300) -> TextureRect:
	var r := TextureRect.new()
	r.texture = Art.scene(name)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	r.custom_minimum_size = Vector2(0, h)
	r.clip_contents = true
	return r
