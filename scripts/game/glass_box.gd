class_name GlassBox
extends RefCounted
# The glass box: what sea glass is good for once everything else has been bought. From day 22, on the page before a night, it can be opened and
# things taken out of it for that night only. They are paid for when the lamps are lit, in sea glass and nothing else, and they get dearer
# as the story goes on, as the pile does. What they do is in the Director (boxed).

const FROM := 22
const LIST := {
	"flare": {"name": "One More Flare", "does": "One more in the lamp room tonight, of any kind.", "glass": 4, "pic": "ware_shell"},
	"wicks": {"name": "Glass Chimneys", "does": "No road lantern goes out tonight, and fires burn half as long.", "glass": 5, "pic": "ware_glass"},
	"oil": {"name": "Clear Oil", "does": "A fifth more Light tonight.", "glass": 6, "pic": "ware_oil"},
	"slow": {"name": "Glass on the Road", "does": "Whatever walks goes 7% slower tonight.", "glass": 8, "pic": "ware_cullet"},
	"hot": {"name": "Ground Glass", "does": "Everything we have hits 8% harder tonight.", "glass": 8, "pic": "lenskit"},
	"call": {"name": "A Glass Whistle", "does": "She comes once more tonight, when she is called.", "glass": 12, "pic": "ware_muffle"},
}
const OIL := 0.2
const SLOW := 0.93
const HOT := 1.08

static func open(d: int) -> bool:
	return d >= FROM and not G.is_calm(d)

static func price(k: String, d: int) -> int:
	return roundi(float(LIST[k].glass) * (1.0 + d / 45.0))

static func offers() -> Array:
	return LIST.keys().filter(func(k): return k != "call" or bool(G.state.get("ally", false)))

# what it comes to. A flare is no use when the dare is that there are none
static func sum(taken: Array, d: int) -> int:
	return taken.reduce(func(a, k): return a + price(k, d), 0)

static func wanted(taken: Array, hung: Array) -> Array:
	return taken.filter(func(k): return k != "flare" or not "noflare" in hung)

# taken is filled in as they are clicked; changed is called after every click
static func show(hud: Hud, taken: Array, hung: Array, changed: Callable) -> void:
	var d := int(G.state.day)
	var v := hud.dialog("The Glass Box", 660)
	var says := UI.ink("\"It is no good to anybody in a drawer. Take what you think we will need. It is only good for the one night.\"", 19)
	says.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(says)
	var total := UI.ink("", 20, "AlegreyaSans-Bold")
	total.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var btns := {}
	var tell := func():
		var left := int(G.state.glass) - sum(taken, d)
		total.text = "%d sea glass in the box%s" % [int(G.state.glass), "" if taken.is_empty() else ",  %d after tonight" % left]
		for k in btns:
			var b: Button = btns[k]
			b.text = "Put it back" if k in taken else "Take it"
			b.disabled = not k in taken and (price(k, d) > left or (k == "flare" and "noflare" in hung))
		changed.call()
	for k in offers():
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)
		h.add_child(UI.sprite_rect(LIST[k].pic, Vector2(64, 56)))
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.ink(LIST[k].name, 21, "AlegreyaSans-Bold"))
		c.add_child(UI.ink(LIST[k].does if not (k == "flare" and "noflare" in hung) else "Not with an empty box. That was the dare.", 17))
		h.add_child(c)
		var cost := UI.cost_row({"glass": price(k, d)}, 19, UI.INK)
		cost.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(cost)
		var b := UI.button("Take it", func():
			if k in taken:
				taken.erase(k)
			else:
				taken.append(k)
			Audio.sfx("clink" if k in taken else "click", 0.8)
			tell.call(), false, 130)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		btns[k] = b
		h.add_child(b)
		v.add_child(h)
	v.add_child(total)
	hud.button_row(v, [UI.button("Done", func(): hud.close(v), true, 160)])
	tell.call()
