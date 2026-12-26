class_name Cutscene
extends Control
# Painted slides with slow camera moves, letterbox bars and captions.

signal done

var slides: Array = []
var idx := -1
var img_a: TextureRect
var img_b: TextureRect
var caption: Label
var sub: Label
var skip_btn: Button
var t := 0.0
var dur := 6.0
var cur: Dictionary
var front: TextureRect
var finished := false

# the scenes of each chapter: how it opens, what comes on its last night, and how it ends
const TOLD := [["The Lone Light", "intro", "boss", "chapter_end"], ["Sails in the Dark", "chapter2", "boss2", "chapter_end2"], ["West Winds", "chapter3", "boss3", "chapter_end3"],
	["The Drowned North", "chapter4", "boss4", "chapter_end4"], ["Four Tides", "chapter5", "boss5", "chapter_end5"], ["The False Light", "chapter6", "boss6", "chapter_end6"], ["The Long Watch", "watch"]]

# what has been told by the morning of a day: [chapter, its name, [[what it is, which scene], ...]]
static func told_by(day: int) -> Array:
	var out: Array = []
	for i in TOLD.size():
		if day <= i * G.CHAPTER_DAYS:
			break
		var q: Array = TOLD[i]
		var l: Array = [["The opening", q[1]]]
		if day > (i + 1) * G.CHAPTER_DAYS and q.size() > 2:
			l.append(["The last night", q[2]])
			l.append(["The ending", q[3]])
		if q[1] == "watch" and bool(G.state.get("supper", false)):
			l.append(["The long table", "table"])
		out.append([i + 1, q[0], l])
	return out

const SCRIPTS := {
	"intro": [
		{"scene": "island_sunset", "text": "At the edge of every chart there is a tiny lighthouse.", "from": [1.18, -0.06, 0.04], "to": [1.05, 0.04, -0.02], "music": "title"},
		{"scene": "night_one", "text": "Every night, something in the sea goes dark and comes for the light.", "from": [1.05, 0.0, 0.0], "to": [1.2, 0.0, 0.05]},
		{"scene": "defence_dusk", "text": "The old Keeper builds, mends, and keeps the lamp burning.", "from": [1.2, 0.05, 0.0], "to": [1.06, -0.04, 0.0]},
		{"scene": "boat_fog", "text": "By day, the girl and her seal sail into the fog to find what was lost.", "from": [1.05, -0.04, 0.02], "to": [1.18, 0.05, -0.02]},
		{"scene": "tides", "text": "And the tide decides which way they come.", "sub": "Protect the light. Read the tide.", "from": [1.1, 0.0, 0.0], "to": [1.02, 0.0, 0.0]},
	],
	"boss": [
		{"scene": "boss_night", "text": "Twenty nights in, the sea sends its oldest wreck.", "from": [1.2, 0.0, 0.06], "to": [1.04, 0.0, -0.02], "music": "boss"},
		{"scene": "boss_night", "text": "The One-Clawed Wreck. Its lamp went out long ago.", "sub": "Stop it before it reaches the light.", "from": [1.5, 0.12, -0.05], "to": [1.3, -0.1, 0.0]},
	],
	"chapter_end": [
		{"scene": "fort_night", "text": "The wreck sinks back into the deep. The light still burns.", "from": [1.15, 0.0, 0.0], "to": [1.03, 0.0, 0.0], "music": "victory"},
		{"scene": "progression", "text": "The island grows. Word of the lighthouse spreads across the water.", "from": [1.04, -0.05, 0.0], "to": [1.18, 0.05, 0.0]},
		{"scene": "four_islands", "text": "But out past the fog, fires burn on the horizon.", "sub": "Something out there has seen the light, too.", "from": [1.2, 0.0, 0.0], "to": [1.05, 0.0, 0.0]},
	],
	"chapter2": [
		{"scene": "island_sunset", "text": "The morning after the wreck, the sea is flat and empty.", "from": [1.05, 0.0, 0.0], "to": [1.16, 0.03, 0.0], "music": "title"},
		{"scene": "stranger_panels", "text": "But there are people who go looking for lights in the dark. Not to be saved by them.", "from": [1.18, 0.0, 0.03], "to": [1.05, 0.0, -0.02]},
		{"scene": "skerries", "text": "They come up between the Skerries, with fire in their hands.", "sub": "Chapter 2: Sails in the Dark", "from": [1.15, 0.05, 0.0], "to": [1.04, -0.02, 0.0]},
	],
	"boss2": [
		{"scene": "cinder_queen", "text": "The Cinder Queen. Every lamp she carries was a lighthouse once.", "from": [1.25, -0.06, 0.03], "to": [1.06, 0.03, 0.0], "music": "boss"},
		{"scene": "cinder_queen", "text": "There is one hook on her rail with nothing on it yet.", "sub": "Sink her. Then stop the man who comes ashore.", "from": [1.55, 0.14, -0.04], "to": [1.4, 0.02, 0.0]},
	],
	"chapter_end2": [
		{"scene": "day_base", "text": "In the morning the channel is full of rope and sailcloth, and nothing else.", "from": [1.12, 0.0, 0.0], "to": [1.03, 0.0, 0.0], "music": "victory"},
		{"scene": "lighthouse_stages", "text": "The Keeper hangs the stolen lamp on the wall, lit, and goes to bed for a day and a half.", "from": [1.04, 0.0, 0.0], "to": [1.14, 0.02, 0.0]},
		{"scene": "four_islands", "text": "Somewhere north of the last chart, a light answers.", "sub": "End of chapter 2", "from": [1.2, 0.0, 0.0], "to": [1.05, 0.0, 0.0]},
	],
	"chapter3": [
		{"scene": "island_sunset", "text": "The morning after the Cinder Queen went down, the wind went round to the west. It has not stopped since.", "from": [1.05, 0.0, 0.0], "to": [1.16, 0.04, 0.0], "music": "title"},
		{"scene": "golden_tree", "text": "It blows the clouds off things that were better hidden, and some that were only waiting.", "from": [1.20, -0.05, 0.03], "to": [1.05, 0.03, 0.0]},
		{"scene": "west_winds", "text": "And far out, a light goes round and round that lights up nothing at all.", "sub": "Chapter 3: West Winds", "from": [1.15, 0.05, 0.0], "to": [1.04, -0.02, 0.0]},
	],
	"boss3": [
		{"scene": "hollow_light", "text": "Stormhead. Two keepers lit it, once. One of them walked away. The other let it go out.", "from": [1.25, -0.05, 0.03], "to": [1.06, 0.03, 0.0], "music": "boss2"},
		{"scene": "hollow_light", "text": "It has been looking for the first one ever since.", "sub": "Bring it down. Then light it.", "from": [1.55, 0.10, 0.10], "to": [1.36, 0.0, 0.05]},
	],
	"chapter_end3": [
		{"scene": "stormhead_lit", "text": "It came down on the rocks west of the ridge, the right way up, as if somebody had set it there.", "from": [1.16, 0.0, 0.03], "to": [1.03, 0.0, 0.0], "music": "victory"},
		{"scene": "stormhead_lit", "text": "The Keeper climbed ninety-one steps with a box of matches, and did not come down until morning.", "from": [1.30, 0.03, 0.12], "to": [1.18, 0.0, 0.06]},
		{"scene": "four_islands", "text": "Two lights on one shore. In the north, under the last of the cloud, something very old opens an eye.", "sub": "End of chapter 3", "from": [1.2, 0.0, 0.0], "to": [1.05, 0.0, 0.0]},
	],
	"chapter4": [
		{"scene": "stormhead_lit", "text": "For the first time in forty years there are two lights on this shore. They can be seen a long way off.", "from": [1.05, 0.0, 0.0], "to": [1.16, -0.03, 0.02], "music": "title"},
		{"scene": "north_arch", "text": "Behind the lighthouse there is an old bridge that has never gone anywhere. The Keeper hangs his washing on it. The cloud at the end of it is getting thin.", "from": [1.20, 0.05, 0.02], "to": [1.05, -0.02, 0.0]},
		{"scene": "north_night", "text": "Under the water beyond it something has begun to ring, and it is a bell, and nobody is pulling the rope.", "sub": "Chapter 4: The Drowned North", "from": [1.05, -0.04, 0.0], "to": [1.18, 0.03, 0.03]},
	],
	"boss4": [
		{"scene": "first_keeper", "text": "He lit the first lamp on this coast. On the longest night of the year, somebody lit another one, out at sea, that looked just like it.", "from": [1.30, 0.02, 0.05], "to": [1.08, 0.0, 0.0], "music": "boss2"},
		{"scene": "first_keeper", "text": "His whole town rowed towards the wrong one. He has been looking for his own light ever since.", "sub": "Break the dark off him. Make him look up.", "from": [1.60, 0.02, -0.12], "to": [1.42, 0.0, -0.06]},
	],
	"chapter_end4": [
		{"scene": "first_keeper_lit", "text": "He went down on one knee in the road, and looked at the lamp for a long time. Then he held out his own.", "from": [1.18, 0.0, 0.03], "to": [1.05, 0.0, 0.0], "music": "victory"},
		{"scene": "first_keeper_lit", "text": "The girl lit it. She had to stand on the seal.", "from": [1.42, 0.02, 0.10], "to": [1.28, 0.0, 0.05]},
		{"scene": "north_arch", "text": "At dawn there were three lights on the shore, and one more, far out, where there is no land at all. It did not flicker.", "sub": "End of chapter 4", "from": [1.05, 0.0, 0.0], "to": [1.20, -0.03, 0.02]},
	],
	"chapter5": [
		{"scene": "north_arch", "text": "Three lights, now, on one shore. The Keeper counts them every night before he goes to bed. He always gets to four.", "from": [1.05, 0.0, 0.0], "to": [1.16, 0.03, 0.02], "music": "title"},
		{"scene": "winter_station", "text": "It is not only the crabs that have been looking at it. From the ice, from the reefs, from the rivers and the deep water, everything that ever loved a lamp has turned round.", "from": [1.20, -0.05, 0.03], "to": [1.05, 0.02, 0.0]},
		{"scene": "serpent_netted", "text": "And somebody who used to bring ships home in the fog has not been seen for a very long time.", "sub": "Chapter 5: Four Tides", "from": [1.05, 0.04, 0.0], "to": [1.18, -0.03, 0.02]},
	],
	"boss5": [
		{"scene": "serpent_netted", "text": "She was the first lighthouse. Before there were towers there was only her, going up and down in the dark, with a lamp on her head.", "from": [1.30, 0.03, 0.04], "to": [1.08, 0.0, 0.0], "music": "serpent"},
		{"scene": "serpent_netted", "text": "Something caught her, and tied her up in every wrong turning anybody ever took.", "sub": "Break the net. Bring her home.", "from": [1.60, 0.10, -0.06], "to": [1.42, 0.02, 0.0]},
	],
	"chapter_end5": [
		{"scene": "serpent_free", "text": "When the last of it came off she lay in the water for a while, and shook, and then, one after another, all the way down her back, the crystals lit.", "from": [1.18, 0.0, 0.03], "to": [1.05, 0.0, 0.0], "music": "victory"},
		{"scene": "serpent_free", "text": "The Keeper went down to the end of the dock in his nightshirt. He said, \"You won't remember me.\" She put her chin on the planks beside him, very carefully, so as not to break them.", "from": [1.45, 0.05, 0.08], "to": [1.28, 0.0, 0.03]},
		{"scene": "false_far", "text": "In the west, the light that does not flicker went out. Then it came on again. It was nearer.", "sub": "End of chapter 5", "from": [1.05, 0.0, 0.0], "to": [1.22, 0.02, 0.02]},
	],
	"chapter6": [
		{"scene": "serpent_free", "text": "There is a serpent asleep by the dock. The post boat has asked to be told about this sort of thing in future.", "from": [1.05, 0.0, 0.0], "to": [1.16, -0.03, 0.02], "music": "title"},
		{"scene": "salvage_yard", "text": "Up and down the coast, brass is going missing. Door knobs, bells, buttons. All of it is going west, and none of the people carrying it can say why.", "from": [1.20, 0.04, 0.02], "to": [1.05, -0.02, 0.0]},
		{"scene": "false_far", "text": "Something out there is building a lighthouse. It has never seen one up close. It is only going by what it has been told.", "sub": "Chapter 6: The False Light", "from": [1.05, -0.03, 0.0], "to": [1.20, 0.03, 0.02]},
	],
	"boss6": [
		{"scene": "false_light", "text": "On the longest night of the year, a very long time ago, something small and hungry learned that if you hold up a lamp, they come to you.", "from": [1.30, 0.0, 0.05], "to": [1.08, 0.0, 0.0], "music": "boss3"},
		{"scene": "false_light", "text": "It has been copying us ever since. It has got everything right but one thing.", "sub": "Put it out. Keep ours lit.", "from": [1.60, 0.0, -0.14], "to": [1.42, 0.0, -0.08]},
	],
	"table": [
		{"scene": "long_table", "text": "Nobody sent out an invitation. They all simply turned up on the same evening, and every one of them had brought something to eat.", "from": [1.04, 0.0, 0.0], "to": [1.16, 0.03, 0.02], "music": "title"},
		{"scene": "long_table_near", "text": "There was jam. There were nine pears, and somebody had counted them. The table was a plank, on loan, and Barnaby Finch did not take his eyes off it.", "from": [1.22, -0.06, 0.04], "to": [1.06, 0.03, 0.0]},
		{"scene": "long_table_near", "text": "Mr Pym stood up to say a few words, and was asked, quite kindly, to sit down again.", "from": [1.42, 0.08, -0.02], "to": [1.30, 0.03, 0.02]},
		{"scene": "long_table", "text": "Miss Quill sat next to the Astronomer. Bertram wrote it all down. It says: EVERYBODY.", "from": [1.34, -0.08, 0.02], "to": [1.20, 0.06, 0.02]},
		{"scene": "home_lights", "text": "And when it got dark, the Keeper went up to light the lamp, as he has every night for forty years. This time, he could hear them all coming up the stairs behind him.", "sub": "The Long Table", "from": [1.05, 0.0, 0.0], "to": [1.28, 0.0, -0.05]},
	],
	"watch": [
		{"scene": "home_lights", "text": "In the morning there was a crab on the step. It was only a crab. It looked at the door for a bit, and then it went and stood in the sun.", "from": [1.20, 0.0, -0.02], "to": [1.05, 0.0, 0.0], "music": "title"},
		{"scene": "serpent_free", "text": "The dark still comes in with the tide. It always did. It was here before the False Light, and nobody had ever thought to ask it why.", "from": [1.05, 0.02, 0.0], "to": [1.18, -0.02, 0.02]},
		{"scene": "first_keeper_lit", "text": "And some nights the sea remembers somebody, and sends up the shape of them, with nobody inside.", "from": [1.20, 0.0, 0.02], "to": [1.06, 0.0, 0.0]},
		{"scene": "home_lights", "text": "The Keeper filled the kettle. \"Well,\" he said. \"It won't light itself.\"", "sub": "The Long Watch", "from": [1.05, 0.0, 0.0], "to": [1.30, 0.0, -0.05]},
	],
	"chapter_end6": [
		{"scene": "false_broken", "text": "Underneath it all there was a crab. It was not even a very big one. It looked at the lamp in the tower, the real one, and it saw it flicker.", "from": [1.16, 0.0, 0.03], "to": [1.05, 0.0, 0.0], "music": "victory"},
		{"scene": "false_broken", "text": "\"That's all it is,\" said the girl. \"There's somebody in there.\" And it went away, sideways, quite slowly, to think about it.", "from": [1.36, 0.04, 0.08], "to": [1.24, 0.0, 0.04]},
		{"scene": "home_lights", "text": "The First Keeper in the north. Stormhead in the west. The serpent, going up and down. And on a very small rock at the edge of the chart, one more.", "from": [1.05, 0.0, 0.0], "to": [1.18, 0.02, 0.0]},
		{"scene": "home_lights", "text": "Every one of them flickers.", "sub": "Thank you for keeping the light.", "from": [1.40, 0.0, -0.04], "to": [1.10, 0.0, 0.0]},
	],
}

func play(id: String) -> void:
	slides = SCRIPTS[id]
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	theme = UI.theme()
	var bg := ColorRect.new()
	bg.color = Color.BLACK
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	img_a = _img()
	img_b = _img()
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	var gr := Gradient.new()
	gr.set_color(0, Color(0, 0, 0, 0))
	gr.set_color(1, Color(0, 0, 0, 0.75))
	gr.add_point(0.6, Color(0, 0, 0, 0.0))
	g.gradient = gr
	g.fill_from = Vector2(0, 0)
	g.fill_to = Vector2(0, 1)
	shade.texture = g
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	for top in [true, false]:
		var bar := ColorRect.new()
		bar.color = Color(0.0, 0.0, 0.0)
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if top:
			bar.set_anchors_preset(Control.PRESET_TOP_WIDE)
		else:
			bar.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
			bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
		bar.custom_minimum_size.y = 70
		add_child(bar)
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	v.grow_vertical = Control.GROW_DIRECTION_BEGIN
	v.offset_left = 170
	v.offset_right = -170
	v.offset_top = -92
	v.offset_bottom = -92
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(v)
	caption = UI.label("", 34, Color(0.98, 0.94, 0.85), "Alegreya")
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	caption.add_theme_constant_override("outline_size", 10)
	caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(caption)
	sub = UI.title("", 30)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(sub)
	skip_btn = UI.button("Skip", func(): _end())
	skip_btn.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	skip_btn.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	skip_btn.grow_vertical = Control.GROW_DIRECTION_BEGIN
	skip_btn.offset_left = -26
	skip_btn.offset_right = -26
	skip_btn.offset_top = -14
	skip_btn.offset_bottom = -14
	add_child(skip_btn)
	var hint := UI.label("Click to continue" if not Pad.last else Keys.say("{a} to go on     {b} to skip it"), 16, Color(0.7, 0.7, 0.7))
	hint.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	hint.grow_vertical = Control.GROW_DIRECTION_BEGIN
	hint.offset_left = 26
	hint.offset_top = -22
	hint.offset_bottom = -22
	add_child(hint)
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.6)
	_next()

func _img() -> TextureRect:
	var r := TextureRect.new()
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.modulate.a = 0.0
	add_child(r)
	return r

# the whole of what is written first, and then the next picture
func _on() -> void:
	if caption.visible_ratio < 1.0:
		t = maxf(t, caption.text.length() * 0.035 + 0.01)
	else:
		_next()

func _next() -> void:
	if finished:
		return
	idx += 1
	if idx >= slides.size():
		_end()
		return
	cur = slides[idx]
	if cur.has("music"):
		Audio.play_music(cur.music)
	var back := img_a if front == img_b else img_b
	back.texture = Art.scene(cur.scene)
	back.modulate.a = 0.0
	move_child(back, 2)
	var tw := create_tween()
	tw.tween_property(back, "modulate:a", 1.0, 1.0)
	if front:
		tw.parallel().tween_property(front, "modulate:a", 0.0, 1.0)
	front = back
	t = 0.0
	dur = 6.5 if not cur.has("sub") else 8.0
	caption.text = cur.text
	caption.visible_ratio = 0.0
	sub.text = cur.get("sub", "")
	sub.modulate.a = 0.0
	Audio.sfx("page", 0.6)

func _process(delta: float) -> void:
	if finished or front == null:
		return
	t += delta
	var k := clampf(t / dur, 0.0, 1.0)
	var e: float = k * k * (3.0 - 2.0 * k)
	var a: Array = cur.from
	var b: Array = cur.to
	var sc: float = lerpf(a[0], b[0], e)
	var ox: float = lerpf(a[1], b[1], e)
	var oy: float = lerpf(a[2], b[2], e)
	var sz := size
	front.size = sz * sc
	front.position = (sz - front.size) * 0.5 + Vector2(ox * sz.x, oy * sz.y)
	caption.visible_ratio = minf(1.0, t / maxf(1.2, caption.text.length() * 0.035))
	if t > 1.8 and sub.text != "":
		sub.modulate.a = minf(1.0, (t - 1.8) / 0.8)
	if t >= dur:
		_next()

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_on()

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_ESCAPE:
			_end()
		elif e.keycode == KEY_SPACE or e.keycode == KEY_ENTER:
			_on()

func _end() -> void:
	if finished:
		return
	finished = true
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 0.0, 0.6)
	await tw.finished
	done.emit()
	queue_free()
