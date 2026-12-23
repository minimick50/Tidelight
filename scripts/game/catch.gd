class_name Catch
# What bites. Two dozen kinds of fish, some only at low water and some only at high, more of them as the story goes on.
# The game keeps the biggest of each and how many there have been; the Journal has a drawing of every one (Pets & Fish).
# So many kinds bring something for good (PRIZES).
#
# G.state.catch = {id: [how many, the biggest in cm]}. The drawings are made here, out of a few numbers for each kind.

const FISH := {
	"sprat": {"name": "Button Sprat", "from": 1, "size": [6, 12], "brass": 14, "w": 3.0, "says": "Too small to keep, and too quick to put back.",
		"look": {"l": 74, "h": 11, "tail": "fork", "back": "#4f7f86", "belly": "#d7dccb", "pat": "line"}},
	"herring": {"name": "Harbour Herring", "from": 1, "size": [18, 34], "brass": 20, "w": 3.0, "says": "Comes in a crowd, and goes out in one.",
		"look": {"l": 92, "h": 14, "tail": "fork", "back": "#2f6377", "belly": "#dfe0d2", "pat": "scales"}},
	"penny": {"name": "Pennyfish", "from": 1, "tide": "low", "size": [10, 20], "brass": 24, "w": 2.2, "says": "Round, flat and copper. I once paid my sister with one.",
		"look": {"l": 62, "h": 25, "tail": "fan", "back": "#9c4f22", "belly": "#e0a35c", "pat": "ring"}},
	"wrasse": {"name": "Lamp Wrasse", "from": 3, "size": [20, 44], "brass": 26, "w": 2.0, "says": "It follows any boat with a lantern on it. So do I.",
		"look": {"l": 88, "h": 18, "tail": "fan", "back": "#8a5a16", "belly": "#efc65f", "pat": "spots", "fin": "spiky"}},
	"dab": {"name": "Left-Handed Dab", "from": 4, "tide": "low", "size": [16, 36], "brass": 24, "w": 2.0, "says": "Both of its eyes are on the one side. You cannot creep up on it.",
		"look": {"shape": "flat", "l": 82, "h": 24, "back": "#7d6540", "belly": "#a98d5c", "pat": "spots"}},
	"gurnard": {"name": "Grumbling Gurnard", "from": 6, "tide": "high", "size": [22, 42], "brass": 28, "w": 2.0, "says": "It grumbles when you lift it out. So would anybody.",
		"look": {"l": 94, "h": 15, "tail": "fan", "back": "#9c3322", "belly": "#e7a985", "pat": "line", "fin": "spiky", "wing": true}},
	"needle": {"name": "Sailmaker's Needle", "from": 8, "size": [30, 70], "brass": 28, "w": 1.6, "says": "It will go straight through a mitten.",
		"look": {"l": 108, "h": 5, "tail": "fork", "back": "#33695a", "belly": "#cfd8bd", "pat": "line", "beak": 20}},
	"mullet": {"name": "Bishop Mullet", "from": 10, "tide": "high", "size": [30, 62], "brass": 34, "w": 1.5, "says": "Looks at you as if you had come in late.",
		"look": {"l": 98, "h": 17, "tail": "fork", "back": "#5a5470", "belly": "#d9cfd0", "pat": "lines"}},
	"lump": {"name": "Lumpsucker", "from": 13, "tide": "low", "size": [12, 28], "brass": 32, "w": 1.4, "says": "Held on to the bucket for a day and a half.",
		"look": {"l": 66, "h": 26, "tail": "fan", "back": "#3d6f5f", "belly": "#a9c08a", "pat": "lumps", "fin": "spiky"}},
	"skate": {"name": "Slate Skate", "from": 16, "tide": "low", "size": [40, 90], "brass": 42, "w": 1.2, "says": "Like landing a roof.",
		"look": {"shape": "ray", "l": 74, "h": 30, "back": "#56606a", "belly": "#8b949a", "pat": "spots"}},
	"dory": {"name": "Thumbprint Dory", "from": 20, "size": [24, 48], "brass": 44, "w": 1.2, "says": "Somebody picked it up once, by the middle, and put it back.",
		"look": {"l": 74, "h": 29, "tail": "fan", "back": "#8a7a3a", "belly": "#dcc98a", "pat": "thumb", "fin": "spiky"}},
	"cod": {"name": "Smoke Cod", "from": 22, "size": [50, 110], "brass": 48, "w": 1.2, "says": "It has tasted of bonfires since the raiders came. I do not ask.",
		"look": {"l": 104, "h": 20, "tail": "square", "back": "#6b5138", "belly": "#d8c7a4", "pat": "spots", "beard": true}},
	"mackerel": {"name": "Storm Mackerel", "from": 26, "tide": "high", "size": [26, 46], "brass": 40, "w": 1.4, "says": "The stripes are a chart of somewhere. I have tried to sail to it.",
		"look": {"l": 98, "h": 13, "tail": "fork", "back": "#1f6a78", "belly": "#dfe6da", "pat": "waves"}},
	"wolf": {"name": "Wolf Fish", "from": 30, "size": [60, 120], "brass": 58, "w": 0.9, "says": "Bit the oar in half, and then bit the half.",
		"look": {"l": 108, "h": 18, "tail": "fan", "back": "#44586b", "belly": "#9fb0b4", "pat": "bars", "teeth": true}},
	"halibut": {"name": "Barn Door Halibut", "from": 35, "tide": "low", "size": [90, 190], "brass": 84, "w": 0.6, "says": "We had to ask it to come up the steps by itself.",
		"look": {"shape": "flat", "l": 104, "h": 28, "back": "#5c5a3a", "belly": "#8e8a5c", "pat": "planks"}},
	"moon": {"name": "Moonfish", "from": 41, "tide": "high", "size": [50, 120], "brass": 72, "w": 0.8, "says": "It shines for an hour afterwards. I read a whole letter by one.",
		"look": {"l": 66, "h": 31, "tail": "moon", "back": "#6d7fa8", "belly": "#eceadb", "pat": "craters"}},
	"kite": {"name": "Kite Flounder", "from": 45, "size": [30, 60], "brass": 52, "w": 1.0, "says": "Rook tied a string to one. It worked. She had to sit down.",
		"look": {"shape": "ray", "l": 70, "h": 27, "back": "#b0561f", "belly": "#e6a659", "pat": "cross", "ribbon": true}},
	"oarfish": {"name": "Oarfish", "from": 50, "size": [180, 420], "brass": 112, "w": 0.4, "says": "I stopped measuring when I got to the end of the pier.",
		"look": {"shape": "eel", "l": 112, "h": 7, "back": "#7f97a3", "belly": "#e4e7e0", "pat": "bars", "crest": "#c2402b"}},
	"bell": {"name": "Bell Bream", "from": 62, "tide": "low", "size": [34, 64], "brass": 64, "w": 0.9, "says": "Tap it, and it rings. A green sort of note.",
		"look": {"l": 82, "h": 25, "tail": "fork", "back": "#2f7c6c", "belly": "#9fcdb0", "pat": "rivets", "fin": "spiky"}},
	"smelt": {"name": "Ice Smelt", "from": 81, "size": [14, 26], "brass": 62, "w": 0.9, "says": "You can see your thumb through it.",
		"look": {"l": 86, "h": 11, "tail": "fork", "back": "#8fc4d6", "belly": "#eef7f7", "pat": "bones"}},
	"organ": {"name": "Organ Pipefish", "from": 93, "size": [40, 90], "brass": 68, "w": 0.8, "says": "Thirteen of them in a row will give you a hymn.",
		"look": {"shape": "eel", "l": 110, "h": 5, "back": "#8d6a1e", "belly": "#e6c878", "pat": "bars", "beak": 14}},
	"squid": {"name": "Signature Squid", "from": 101, "tide": "high", "size": [30, 70], "brass": 74, "w": 0.8, "says": "It signed the bucket.",
		"look": {"shape": "squid", "l": 96, "h": 14, "back": "#7a4560", "belly": "#d9a9b4", "pat": "spots"}},
	"lion": {"name": "Lion Perch", "from": 107, "size": [40, 80], "brass": 82, "w": 0.7, "says": "It is all mane. Quite shy, once you know it.",
		"look": {"l": 84, "h": 21, "tail": "fan", "back": "#a34a1c", "belly": "#efbd6e", "pat": "bars", "mane": true, "fin": "spiky"}},
	"first": {"name": "The Old One", "from": 60, "size": [140, 220], "brass": 0, "w": 0.16, "says": "There is a hook in her lip with my father's knot on it. We put her back. Everybody always has.",
		"look": {"l": 110, "h": 23, "tail": "square", "back": "#3a4a44", "belly": "#b9b48f", "pat": "scales", "beard": true, "fin": "spiky", "hook": true}},
}
# how many kinds, and what that brings
const PRIZES := {6: "One more cast every day, for good.", 12: "The trader pays half as much again for every fish, for good.", 18: "One more cast every day, for good.", 24: "The Keeper has hung the rod over the door. The lamp holds 4 more Light, for good."}
const NEW_GLASS := 1            # sea glass, for a kind that has not been seen before
const RECORD := 12              # brass, for the biggest yet of its kind

static func book() -> Dictionary:
	if not G.state.has("catch"):
		G.state["catch"] = {}
	return G.state.catch

static func kinds() -> int:
	return book().size()

static func casts() -> int:
	return (1 if kinds() >= 6 else 0) + (1 if kinds() >= 18 else 0)

static func light() -> int:
	return 4 if kinds() >= FISH.size() else 0

# those that can be out there in this chapter, in the order they turn up
static func known() -> Array:
	var last := G.chapter(int(G.state.day)) * G.CHAPTER_DAYS
	var l: Array = FISH.keys().filter(func(k): return int(FISH[k].from) <= last or book().has(k))
	l.sort_custom(func(a, b): return int(FISH[a].from) < int(FISH[b].from))
	return l

# what the water is like while it is light
static func tide_today() -> String:
	return "low" if Director.dusk_low(int(G.state.day)) else "high"

static func bites() -> Array:
	return FISH.keys().filter(func(k): return int(FISH[k].from) <= int(G.state.day) and str(FISH[k].get("tide", tide_today())) == tide_today())

# something is on the hook. clean: she did not miss once, and then they come bigger.
# Gives back what it was: {id, cm, brass, glass, fresh, best, prize}
static func land(rng: RandomNumberGenerator, clean: bool, k := 1.0) -> Dictionary:
	var l := bites()
	var total := 0.0
	var share := func(id: String) -> float: return float(FISH[id].w) * (1.0 if book().has(id) else 1.7)
	for id in l:
		total += share.call(id)
	var at := rng.randf() * total
	var id: String = l[0]
	for q in l:
		at -= share.call(q)
		id = q
		if at <= 0.0:
			break
	var f: Dictionary = FISH[id]
	var big := (rng.randf() + rng.randf()) * 0.5
	if clean:
		big = lerpf(big, 1.0, 0.30)
	var cm := roundi(lerpf(float(f.size[0]), float(f.size[1]), big))
	var was: Array = book().get(id, [0, 0])
	var out := {"id": id, "cm": cm, "brass": 0, "glass": 0, "fresh": int(was[0]) == 0, "best": int(was[0]) > 0 and cm > int(was[1]), "prize": ""}
	out.brass = roundi(float(f.brass) * (0.7 + 0.6 * big) * k * (1.5 if kinds() >= 12 else 1.0))
	if out.best:
		out.brass += RECORD
	book()[id] = [int(was[0]) + 1, maxi(cm, int(was[1]))]
	if out.fresh:
		out.glass = NEW_GLASS
		if PRIZES.has(kinds()):
			out.prize = PRIZES[kinds()]
			G.state.light_max = G.light_full()
	return out

static func size_word(cm: int) -> String:
	return "%d cm" % cm if cm < 100 else "%.1f metres" % (cm / 100.0)

# one line about it, for a sign over her head on a trip
static func line(c: Dictionary) -> String:
	var f: Dictionary = FISH[c.id]
	if c.id == "first":
		return "The Old One! She looks at it, and it looks at her. She puts it back."
	return "%s, %s%s" % [_a(str(f.name)), size_word(c.cm), ". One she has never seen before!" if c.fresh else (". The biggest yet!" if c.best else ".")]

static func _a(n: String) -> String:
	return ("An " if n[0] in "AEIOU" else "A ") + n

# ---------- the page that says what it is ----------
static func show(v: VBoxContainer, c: Dictionary) -> void:
	var f: Dictionary = FISH[c.id]
	var pic := TextureRect.new()
	pic.texture = drawing(str(c.id), 380.0)
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.custom_minimum_size = Vector2(0, 190)
	v.add_child(pic)
	var h := UI.ink("%s, %s" % [f.name, size_word(c.cm)], 23, "AlegreyaSans-Bold")
	h.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(h)
	v.add_child(UI.ink("\"%s\"" % f.says, 20))
	var bits: Array = []
	if c.fresh:
		bits.append("A new kind for the Journal: %d of %d. +%d sea glass" % [kinds(), FISH.size(), c.glass])
	elif c.best:
		bits.append("The biggest you have caught!")
	if c.brass > 0:
		bits.append("The trader pays %d brass." % c.brass)
	if c.prize != "":
		bits.append("%d kinds of fish. %s" % [kinds(), c.prize])
	for b in bits:
		v.add_child(UI.ink(b, 19, "AlegreyaSans-Bold"))

# ---------- the drawings: ink and a little colour ----------
const BOX := Vector2(128, 80)
const INK := "#33210f"

static func drawing(id: String, show_w: float) -> Texture2D:
	var key := "catch_%s|%d" % [id, roundi(show_w * Journal.px)]
	if not Journal._pics.has(key):
		Journal._pics[key] = Journal.svg(draw(FISH[id].look, id.hash()), BOX, show_w / BOX.x)
	return Journal._pics[key]

static func _p(v: Vector2) -> String:
	return "%.1f %.1f" % [v.x, v.y]

static func _poly(l: Array, shut := true) -> String:
	return "M" + " L".join(l.map(func(q): return _p(q))) + (" Z" if shut else "")

static func _curve(a: Vector2, b: Vector2, c: Vector2, d: Vector2, n := 24) -> Array:
	var out: Array = []
	for i in n + 1:
		out.append(a.bezier_interpolate(b, c, d, float(i) / n))
	return out

static func draw(q: Dictionary, seed_no: int) -> String:
	var r := RandomNumberGenerator.new()
	r.seed = seed_no
	var l := float(q.l)
	var h := float(q.h)
	var shape := str(q.get("shape", "fish"))
	var back := str(q.back)
	var belly := str(q.belly)
	var x0 := 64.0 - l * 0.5
	var y0 := 42.0
	var out := '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="0.45" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % [back, back, belly]
	var ink := 'stroke="%s" stroke-width="1.15" stroke-linejoin="round" stroke-linecap="round"' % INK
	var fine := 'fill="none" stroke="%s" stroke-width="0.7" stroke-linecap="round" stroke-opacity="0.75"' % INK
	var fin := 'fill="%s" fill-opacity="0.82" %s' % [back, ink]
	var top: Array = []
	var low: Array = []
	var root := x0 + l * 0.82           # where the tail begins
	match shape:
		"fish":
			var beak := float(q.get("beak", 0.0))
			var nose := Vector2(x0 + beak, y0)
			var th := maxf(1.8, h * 0.18)
			top = _curve(nose, nose + Vector2(l * 0.10, -h * 1.22), Vector2(x0 + l * 0.58, y0 - h * 1.18), Vector2(root, y0 - th))
			low = _curve(nose, nose + Vector2(l * 0.10, h * 1.12), Vector2(x0 + l * 0.58, y0 + h * 1.10), Vector2(root, y0 + th))
			# tail
			var e := x0 + l
			var tl := maxf(h * 0.95, 8.0)
			match str(q.get("tail", "fork")):
				"fork": out += '<path d="M%s Q%s %s Q%s %s Q%s %s Z" %s/>' % [_p(Vector2(root - 1, y0 - th)), _p(Vector2(e - 6, y0 - th)), _p(Vector2(e + 2, y0 - tl)), _p(Vector2(e - 7, y0)), _p(Vector2(e + 2, y0 + tl)), _p(Vector2(e - 6, y0 + th)), _p(Vector2(root - 1, y0 + th)), fin]
				"fan": out += '<path d="M%s L%s Q%s %s L%s Z" %s/>' % [_p(Vector2(root - 1, y0 - th)), _p(Vector2(e - 1, y0 - tl * 0.72)), _p(Vector2(e + 6, y0)), _p(Vector2(e - 1, y0 + tl * 0.72)), _p(Vector2(root - 1, y0 + th)), fin]
				"square": out += '<path d="M%s L%s L%s L%s L%s Z" %s/>' % [_p(Vector2(root - 1, y0 - th)), _p(Vector2(e, y0 - tl * 0.66)), _p(Vector2(e - 2, y0)), _p(Vector2(e, y0 + tl * 0.66)), _p(Vector2(root - 1, y0 + th)), fin]
				"moon": out += '<path d="M%s Q%s %s Q%s %s Q%s %s Z" %s/>' % [_p(Vector2(root - 1, y0 - th)), _p(Vector2(e - 2, y0 - 6)), _p(Vector2(e + 7, y0 - 24)), _p(Vector2(e - 1, y0)), _p(Vector2(e + 7, y0 + 24)), _p(Vector2(e - 2, y0 + 6)), _p(Vector2(root - 1, y0 + th)), fin]
			for i in (4 if str(q.get("tail", "fork")) != "moon" else 0):
				var yy := y0 + (i - 1.5) * th * 0.7
				out += '<path d="M%s L%s" %s/>' % [_p(Vector2(root + 2, yy)), _p(Vector2(e - 4, y0 + (i - 1.5) * tl * 0.36)), fine]
			# fins above and below
			var a := _at(top, x0 + l * 0.30)
			var b := _at(top, x0 + l * 0.68)
			var up := clampf(h * 0.52, 6.0, 10.5)
			if str(q.get("fin", "")) == "spiky":
				var pts: Array = [Vector2(x0 + l * 0.30, a + 1.5)]
				for i in 7:
					var x := x0 + l * (0.32 + 0.055 * i)
					var k := sin(PI * (0.22 + 0.62 * i / 6.0))
					pts.append(Vector2(x + 1.0, _at(top, x) - up * k))
					pts.append(Vector2(x + 3.2, _at(top, x + 3.2) - up * k * 0.52))
				pts.append(Vector2(x0 + l * 0.72, _at(top, x0 + l * 0.72) + 1.5))
				out += '<path d="%s" %s/>' % [_poly(pts), fin]
			else:
				out += '<path d="M%s Q%s %s Q%s %s Z" %s/>' % [_p(Vector2(x0 + l * 0.34, a + 1.5)), _p(Vector2(x0 + l * 0.42, a - up)), _p(Vector2(x0 + l * 0.52, a - up * 0.8)), _p(Vector2(x0 + l * 0.58, b - up * 0.15)), _p(Vector2(x0 + l * 0.68, b + 1.5)), fin]
			var c := _at(low, x0 + l * 0.56)
			out += '<path d="M%s Q%s %s Q%s %s Z" %s/>' % [_p(Vector2(x0 + l * 0.52, c - 1.5)), _p(Vector2(x0 + l * 0.60, c + up * 0.8)), _p(Vector2(x0 + l * 0.68, c + up * 0.62)), _p(Vector2(x0 + l * 0.68, c)), _p(Vector2(x0 + l * 0.72, _at(low, x0 + l * 0.72) - 1.5)), fin]
			if q.get("mane", false):
				var m := ""
				for i in 11:
					var x := x0 + l * (0.055 + 0.031 * i)
					var far := 8.0 + 3.5 * sin(PI * i / 10.0)
					for sy in [-1.0, 1.0]:
						var o := Vector2(x, _at(top if sy < 0.0 else low, x) - sy * 2.0)
						for w in [[INK, 4.6], ["#c9701f" if i % 2 else "#e09a3a", 3.0]]:
							m += '<path d="M%s Q%s %s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % [_p(o), _p(o + Vector2(0.5, sy * far * 0.7)), _p(o + Vector2(6.5, sy * far)), w[0], w[1]]
				out += m
			if beak > 0.0:
				out += '<path d="M%s L%s L%s" fill="%s" %s/>' % [_p(nose + Vector2(3, -2.4)), _p(Vector2(x0 - 1, y0 + 0.5)), _p(nose + Vector2(3, 2.2)), back, ink]
		"flat":
			# seen from above, with both its eyes on this side
			for i in 49:
				var t := TAU * i / 48.0
				var pt := Vector2(x0 + l * 0.44 - cos(t) * l * 0.44, y0 - sin(t) * h * (1.0 - 0.12 * cos(t)))
				(top if i <= 24 else low).append(pt)
			low.reverse()
			var frill: Array = []
			for i in 61:
				var t := TAU * i / 60.0
				var o := 4.6 + 1.3 * (i % 2)
				frill.append(Vector2(x0 + l * 0.44 - cos(t) * (l * 0.44 + o * 0.35), y0 - sin(t) * (h * (1.0 - 0.12 * cos(t)) + o)))
			out += '<path d="%s" %s/>' % [_poly(frill), fin]
			root = x0 + l * 0.86
			out += '<path d="M%s L%s Q%s %s L%s Z" %s/>' % [_p(Vector2(root, y0 - 3)), _p(Vector2(x0 + l, y0 - 9)), _p(Vector2(x0 + l + 5, y0)), _p(Vector2(x0 + l, y0 + 9)), _p(Vector2(root, y0 + 3)), fin]
		"ray":
			var tip := x0 + l * 0.42
			top = _curve(Vector2(x0, y0), Vector2(x0 + l * 0.14, y0 - h * 0.30), Vector2(tip - l * 0.10, y0 - h * 0.80), Vector2(tip, y0 - h), 12) + _curve(Vector2(tip, y0 - h), Vector2(tip + l * 0.08, y0 - h * 0.60), Vector2(x0 + l * 0.56, y0 - h * 0.34), Vector2(x0 + l * 0.64, y0 - 2.4), 12)
			low = top.map(func(z): return Vector2(z.x, 2.0 * y0 - z.y))
			root = x0 + l * 0.62
			var wag := '<path d="M%s Q%s %s Q%s %s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>'
			for w in [[INK, 3.6], [back, 2.0]]:
				out += wag % [_p(Vector2(root - 2, y0)), _p(Vector2(x0 + l * 0.86, y0 - 5)), _p(Vector2(x0 + l * 1.02, y0 + 2)), _p(Vector2(x0 + l * 1.16, y0 + 7)), _p(Vector2(x0 + l * 1.30, y0 - 2)), w[0], w[1]]
			if q.get("ribbon", false):
				for i in 3:
					var o := Vector2(x0 + l * (0.90 + 0.14 * i), y0 + [0.5, 3.0, 1.5][i])
					out += '<path d="M%s L%s L%s Z M%s L%s L%s Z" fill="#c2402b" %s/>' % [_p(o), _p(o + Vector2(-3, -6)), _p(o + Vector2(3.4, -5)), _p(o), _p(o + Vector2(-2.6, 6)), _p(o + Vector2(3.6, 5)), ink]
		"eel":
			var beak := float(q.get("beak", 0.0))
			var mid: Array = []
			for i in 41:
				var t := i / 40.0
				mid.append(Vector2(x0 + beak + (l - beak) * t, y0 + sin(t * TAU * 1.05 + 0.4) * 9.0 * (0.35 + 0.65 * t)))
			for i in 41:
				var t := i / 40.0
				var wd := h * (0.75 + 0.35 * sin(PI * minf(1.0, t * 1.6))) * (1.0 - 0.80 * t * t) * (1.0 if beak > 0.0 else sqrt(minf(1.0, 0.03 + t * 13.0)))
				top.append(mid[i] + Vector2(0, -wd))
				low.append(mid[i] + Vector2(0, wd))
			if q.has("crest"):
				var pts: Array = [top[2]]
				for i in range(2, 38):
					pts.append(top[i] + Vector2(0.5, -4.2 - 1.4 * (i % 2) - (9.0 if i < 5 else 0.0)))
				pts.append(top[38])
				out += '<path d="%s" fill="%s" %s/>' % [_poly(pts), q.crest, ink]
			if beak > 0.0:
				out += '<path d="M%s L%s L%s" fill="%s" %s/>' % [_p(top[1]), _p(Vector2(x0, y0 + 3.0)), _p(low[1]), back, ink]
		"squid":
			# the head is at the back of this one, and so are the arms
			top = _curve(Vector2(x0, y0), Vector2(x0 + l * 0.12, y0 - h * 1.1), Vector2(x0 + l * 0.44, y0 - h * 1.1), Vector2(x0 + l * 0.56, y0 - h * 0.66))
			low = _curve(Vector2(x0, y0), Vector2(x0 + l * 0.12, y0 + h * 1.1), Vector2(x0 + l * 0.44, y0 + h * 1.1), Vector2(x0 + l * 0.56, y0 + h * 0.66))
			for i in 8:
				var o := Vector2(x0 + l * 0.66, y0 + (i - 3.5) * 1.9)
				var e := Vector2(x0 + l * (0.96 + 0.10 * (i % 3) / 2.0), y0 + (i - 3.5) * 6.0)
				for w in [[INK, 3.4], [back, 2.0]]:
					out += '<path d="M%s Q%s %s Q%s %s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % [_p(o), _p(o + Vector2(12, (i - 3.5) * 2.6)), _p(o.lerp(e, 0.62)), _p(e + Vector2(-2, 5 * (1 if i % 2 else -1))), _p(e), w[0], w[1]]
			out += '<path d="M%s Q%s %s Q%s %s Z" %s/>' % [_p(Vector2(x0 + 4, y0 - 2)), _p(Vector2(x0 + 6, y0 - h * 1.7)), _p(Vector2(x0 + l * 0.30, y0 - h * 0.9)), _p(Vector2(x0 + l * 0.20, y0)), _p(Vector2(x0 + 4, y0 - 2)), fin]
			out += '<path d="M%s Q%s %s Q%s %s Z" %s/>' % [_p(Vector2(x0 + 4, y0 + 2)), _p(Vector2(x0 + 6, y0 + h * 1.7)), _p(Vector2(x0 + l * 0.30, y0 + h * 0.9)), _p(Vector2(x0 + l * 0.20, y0)), _p(Vector2(x0 + 4, y0 + 2)), fin]
			out += '<ellipse cx="%.1f" cy="%.1f" rx="9" ry="%.1f" fill="%s" %s/>' % [x0 + l * 0.62, y0, h * 0.72, belly, ink]
	# the body
	var rim: Array = top.duplicate()
	var under := low.duplicate()
	under.reverse()
	rim.append_array(under)
	out += '<path d="%s" fill="url(#g)" %s/>' % [_poly(rim), ink]
	out += _pattern(str(q.pat), top, low, x0, l, y0, h, r, back, belly)
	# the light along its back, the eye, the gill and the mouth
	var ex := x0 + l * (0.135 if shape != "eel" else 0.045) + float(q.get("beak", 0.0)) * 0.9
	var ey := y0 - h * 0.28
	match shape:
		"ray":
			for sy in [-1, 1]:
				out += _eye(Vector2(x0 + l * 0.20, y0 + sy * h * 0.15), 1.7)
		"flat":
			out += _eye(Vector2(x0 + l * 0.10, y0 - h * 0.10), 2.4) + _eye(Vector2(x0 + l * 0.15, y0 - h * 0.42), 2.4)
			out += '<path d="M%s Q%s %s" %s/>' % [_p(Vector2(x0 + 1.5, y0 + 4)), _p(Vector2(x0 + 6, y0 + 3)), _p(Vector2(x0 + 8, y0 + 7)), fine]
		"squid":
			out += _eye(Vector2(x0 + l * 0.63, y0 - 1.0), 3.4)
		_:
			var rad := clampf(h * 0.17, 1.5, 3.6)
			if shape == "eel":
				ey = _at(top, ex + 1.0) + h * 0.7
			out += _eye(Vector2(ex, ey), rad)
			var gx := x0 + l * 0.245 + float(q.get("beak", 0.0)) * 0.7
			if shape == "fish":
				out += '<path d="M%s Q%s %s" %s/>' % [_p(Vector2(gx, lerpf(_at(top, gx), y0, 0.35))), _p(Vector2(gx + h * 0.32, y0)), _p(Vector2(gx, lerpf(_at(low, gx), y0, 0.30))), fine]
				var wing := 1.9 if q.get("wing", false) else 1.0
				var o := Vector2(x0 + l * 0.32, y0 + h * 0.22)
				out += '<path d="M%s Q%s %s Q%s %s Z" %s/>' % [_p(o), _p(o + Vector2(7 * wing, -3 * wing)), _p(o + Vector2(13 * wing, 5 * wing)), _p(o + Vector2(6 * wing, 6 * wing)), _p(o + Vector2(0, 3)), fin]
				if wing > 1.0:
					for i in 4:
						out += '<path d="M%s L%s" %s/>' % [_p(o + Vector2(2, 1)), _p(o + Vector2(12.0 * wing - 2.0 * i, (0.6 + 1.5 * i) * wing)), fine]
				if q.get("teeth", false):
					var jaw: Array = []
					for i in 7:
						jaw.append(Vector2(x0 + 1.5 + i * 2.0, y0 + 3.4 + (1.9 if i % 2 else 0.0) + i * 0.25))
					out += '<path d="%s" fill="#f4eedb" %s/>' % [_poly(jaw), ink]
				elif float(q.get("beak", 0.0)) == 0.0:
					out += '<path d="M%s Q%s %s" %s/>' % [_p(Vector2(x0 + 0.6, y0 + 1.4)), _p(Vector2(x0 + l * 0.05, y0 + h * 0.16)), _p(Vector2(x0 + l * 0.085, y0 + h * 0.10)), fine]
				if q.get("beard", false):
					out += '<path d="M%s Q%s %s" fill="none" %s/>' % [_p(Vector2(x0 + 5, _at(low, x0 + 5) - 0.5)), _p(Vector2(x0 + 4, y0 + h * 0.9)), _p(Vector2(x0 + 8, y0 + h * 1.05)), ink]
				if q.get("hook", false):
					out += '<path d="M%s q-4 6 -8 2 q-2 -4 1.5 -5 M%s q-5 -7 -11 -9" fill="none" stroke="#8a6a22" stroke-width="1.5" stroke-linecap="round"/>' % [_p(Vector2(x0 + 4, y0 + 2.5)), _p(Vector2(x0 + 4, y0 + 2.5))]
	return out

static func _eye(c: Vector2, r: float) -> String:
	return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f6eccb" stroke="%s" stroke-width="0.9"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1c130a"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>' % [c.x, c.y, r, INK, c.x - r * 0.1, c.y, r * 0.58, c.x - r * 0.35, c.y - r * 0.3, r * 0.22]

# how high the edge of the body is there
static func _at(edge: Array, x: float) -> float:
	for i in range(1, edge.size()):
		var a: Vector2 = edge[i - 1]
		var b: Vector2 = edge[i]
		if (a.x <= x and b.x >= x) or (a.x >= x and b.x <= x):
			return lerpf(a.y, b.y, clampf((x - a.x) / (b.x - a.x) if absf(b.x - a.x) > 0.01 else 0.0, 0.0, 1.0))
	return edge[-1].y if x > edge[-1].x else edge[0].y

static func _pattern(pat: String, top: Array, low: Array, x0: float, l: float, y0: float, h: float, r: RandomNumberGenerator, back: String, belly: String) -> String:
	var out := ""
	var from := x0 + l * 0.30
	var to: float = x0 + l * (0.78 if top[-1].x > x0 + l * 0.70 else (top[-1].x - x0) / l - 0.10)
	var thin := 'fill="none" stroke="%s" stroke-width="0.75" stroke-linecap="round" stroke-opacity="0.6"' % INK
	match pat:
		"line", "lines", "waves":
			for k in (1 if pat == "line" else 4):
				var pts: Array = []
				for i in 21:
					var x := lerpf(from, to, i / 20.0)
					var f := 0.44 if pat == "line" else 0.16 + 0.19 * k
					pts.append(Vector2(x, lerpf(_at(top, x), _at(low, x), f) + (1.4 * sin(i * 1.5 + k) if pat == "waves" else 0.0)))
				out += '<path d="%s" %s/>' % [_poly(pts, false), thin if pat != "waves" else 'fill="none" stroke="#123f4a" stroke-width="1.7" stroke-linecap="round" stroke-opacity="0.8"']
		"scales":
			for j in 7:
				for i in 13:
					var x := from + (i + 0.5 * (j % 2)) * (to - from) / 12.5
					var a := _at(top, x)
					var b := _at(low, x)
					var y := lerpf(a, b, 0.14 + 0.12 * j)
					out += '<path d="M%.1f %.1f q2.2 1.4 0 3.2" %s/>' % [x, y - 1.6, thin]
		"spots", "lumps", "craters", "rivets":
			for i in {"spots": 26, "lumps": 24, "craters": 9, "rivets": 18}[pat]:
				var x := r.randf_range(from - l * 0.02, to)
				var y := lerpf(_at(top, x), _at(low, x), r.randf_range(0.14, 0.66 if pat == "spots" else 0.84))
				var s := r.randf_range(0.8, 1.9)
				if pat == "rivets":
					x = from + (i % 9) * (to - from) / 9.0
					y = lerpf(_at(top, x), _at(low, x), 0.26 if i < 9 else 0.66)
					s = 1.3
				if pat == "craters":
					s *= 2.0
				out += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="0.6" stroke-opacity="0.6"/>' % [x, y, s, INK if pat == "spots" else (belly if pat == "lumps" else ("#c9d2dd" if pat == "craters" else "#c99a3a")), 0.5 if pat == "spots" else 0.85, INK]
		"bars", "planks", "bones":
			var n: int = {"bars": 7, "planks": 6, "bones": 13}[pat]
			for i in n:
				var x := lerpf(from, to, (i + 0.4) / n)
				var a := _at(top, x)
				var b := _at(low, x)
				if pat == "bars":
					out += '<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-opacity="0.55"/>' % [x, lerpf(a, b, 0.07), x + 2.5, (a + b) * 0.5, x, lerpf(a, b, 0.80), INK, clampf(h * 0.14, 1.2, 3.0)]
				elif pat == "planks":
					out += '<path d="M%.1f %.1f L%.1f %.1f" %s/>' % [x, lerpf(a, b, 0.05), x, lerpf(a, b, 0.95), thin]
				else:
					out += '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f" %s/>' % [x + 2.5, lerpf(a, b, 0.20), x, (a + b) * 0.5, x + 2.5, lerpf(a, b, 0.80), thin]
			if pat == "bones":
				out += '<path d="M%.1f %.1f L%.1f %.1f" %s/>' % [from - 4, y0, to + 4, y0, thin]
			if pat == "planks":
				for i in 5:
					out += '<circle cx="%.1f" cy="%.1f" r="0.9" fill="%s"/>' % [lerpf(from, to, (i + 0.5) / 5.0), y0 - h * 0.45, INK]
				out += '<path d="M%.1f %.1f L%.1f %.1f" fill="none" stroke="%s" stroke-width="1.5" stroke-opacity="0.6"/>' % [from, y0 + h * 0.45, to, y0 - h * 0.35, INK]
		"ring":
			out += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="1.1" stroke-opacity="0.65"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="0.7" stroke-opacity="0.6" stroke-dasharray="1.4 1.8"/>' % [x0 + l * 0.50, y0, h * 0.60, INK, x0 + l * 0.50, y0, h * 0.44, INK]
		"thumb":
			for i in 5:
				out += '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="0.8" stroke-opacity="0.7"/>' % [x0 + l * 0.48, y0 - 1, 7.4 - i * 1.5, 9.0 - i * 1.8, INK, 0.28 if i == 0 else 0.0, INK]
		"cross":
			out += '<path d="M%.1f %.1f L%.1f %.1f M%.1f %.1f L%.1f %.1f" fill="none" stroke="%s" stroke-width="1.2" stroke-opacity="0.7"/>' % [x0 + 3, y0, x0 + l * 0.62, y0, x0 + l * 0.42, y0 - h * 0.94, x0 + l * 0.42, y0 + h * 0.94, INK]
	# where the light falls
	out += '<path d="%s" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-opacity="0.35"/>' % _poly(range(4, mini(16, top.size())).map(func(i): return top[i] + Vector2(0.8, clampf(h * 0.20, 1.2, 4.0))), false)
	return out
