class_name Feats
extends RefCounted
# Things to be proud of, three steps to each, on their own pages in the Journal. They are counted from what is already kept in the save, so an
# old save has the ones it has earned. Every step pays a little sea glass; some of them a colour for the island as well (Paint).
# G.state.feats = {id: steps paid}; G.state.did = the few counts that nothing else keeps.

const PAY := [2, 4, 8]
const LIST := {
	# the nights
	"nights": {"page": 0, "icon": "nights", "name": "Still Burning", "goal": "Keep the lamp lit for %d nights", "at": [10, 60, 120], "paint": {1: "tower_gold"}},
	"clean": {"page": 0, "icon": "tick", "name": "Not One", "goal": "%d nights when nothing got to the door", "at": [3, 15, 40]},
	"sent": {"page": 0, "icon": "swarm", "name": "Sent Home", "goal": "Send %d back to the sea", "at": [300, 1500, 5000]},
	"named": {"page": 0, "icon": "cross", "name": "By Name", "goal": "See off %d who have a name of their own", "at": [3, 10, 25]},
	"great": {"page": 0, "icon": "boss", "name": "The Great Ones", "goal": "See off %d of the great ones", "one": "See off one of the great ones", "at": [1, 4, 12]},
	"dares": {"page": 0, "icon": "lamp", "name": "Dark Lanterns", "goal": "Win with %d dark lanterns hung out", "one": "Win a night with a dark lantern hung out", "at": [1, 8, 25], "paint": {1: "tower_dusk"}},
	"early": {"page": 0, "icon": "spring", "name": "No Time to Waste", "goal": "Call the next wave early, %d times", "at": [5, 40, 150]},
	"same": {"page": 0, "icon": "bell", "name": "All of a Kind", "goal": "Win %d nights with eight defences or more, all the same", "one": "Win a night with eight defences or more, all the same", "at": [1, 3, 10]},
	"few": {"page": 0, "icon": "watch", "name": "Small Hands", "goal": "Win %d nights after day 20 with ten defences or fewer", "one": "Win a night after day 20 with ten defences or fewer", "at": [1, 5, 15]},
	# the island
	"stand": {"page": 1, "icon": "harpoon", "name": "A Full House", "goal": "%d defences standing at once", "at": [10, 20, 30]},
	"kinds": {"page": 1, "icon": "prism", "name": "Odds and Ends", "goal": "%d different kinds standing at once", "at": [5, 10, 16], "paint": {1: "roof_mixed"}},
	"masters": {"page": 1, "icon": "relics", "name": "Masterworks", "goal": "%d masterworks standing at once", "one": "Make one masterwork", "at": [1, 8, 20]},
	"worth": {"page": 1, "icon": "mortar", "name": "Worth Its Brass", "goal": "One kind of defence has sent %d home", "at": [100, 500, 1500]},
	"asks": {"page": 1, "icon": "asks", "name": "Small Things", "goal": "Do %d requests for the Keeper", "at": [10, 40, 100], "paint": {1: "roof_moss"}},
	"pets": {"page": 1, "icon": "pets", "name": "Good Company", "goal": "%d pets on the island", "at": [5, 12, 20]},
	"wake": {"page": 1, "icon": "relics", "name": "Awake", "goal": "Wake %d relics at the standing stones", "one": "Wake a relic at the standing stones", "at": [1, 6, 12]},
	"fish": {"page": 1, "icon": "drop", "name": "One of Each", "goal": "Catch %d kinds of fish", "at": [6, 14, 24]},
	"patience": {"page": 1, "icon": "fog", "name": "Patience", "goal": "Catch %d fish", "at": [20, 100, 300]},
	# out there
	"isles": {"page": 2, "icon": "isles", "name": "Far and Wide", "goal": "Set foot on %d islands", "at": [3, 9, 18], "paint": {1: "sail_far"}},
	"rooms": {"page": 2, "icon": "people", "name": "Behind the Wall", "goal": "Find %d hidden places", "at": [2, 8, 17]},
	"drawn": {"page": 2, "icon": "sketch", "name": "A Good Likeness", "goal": "Draw %d of the sights", "at": [10, 40, 90]},
	"dug": {"page": 2, "icon": "cross", "name": "X", "goal": "Dig up %d treasures from the maps", "one": "Dig up a treasure from a map", "at": [1, 6, 14]},
	"relics": {"page": 2, "icon": "relics", "name": "Old and Strange", "goal": "Bring home %d relics", "at": [3, 8, 14]},
	"letters": {"page": 2, "icon": "notes", "name": "Read by Lamplight", "goal": "Find %d letters, logs and scraps", "at": [15, 50, 110]},
	"folk": {"page": 2, "icon": "people", "name": "Neighbours", "goal": "Do %d favours for the people out there", "at": [2, 8, 16]},
}

static func have(id: String) -> int:
	var s := G.state
	var did: Dictionary = s.did
	match id:
		"nights": return int(s.nights_won)
		"clean": return s.night_log.filter(func(e): return int(e.get("past", 1)) == 0 and int(e.get("sent", 0)) > 0).size()
		"sent": return int(s.kills)
		"named": return s.named.size()
		"great": return range(1, int(s.day)).filter(func(d): return G.is_boss(d)).size()
		"dares": return int(s.dares)
		"early", "same", "few": return int(did.get(id, 0))
		"stand": return s.towers.size()
		"kinds": return kinds()
		"masters": return s.towers.filter(func(t): return str(t.get("master", "")) != "").size()
		"worth": return s.get("works", {}).values().reduce(func(a, w): return maxi(a, int(w.kills)), 0)
		"asks": return s.requests_done.size()
		"pets": return s.pets.size()
		"wake": return s.woken.size()
		"fish": return Catch.kinds()
		"patience": return Catch.book().values().reduce(func(a, c): return a + int(c[0]), 0)
		"isles": return s.explored.size()
		"rooms": return Places.WHAT.keys().filter(func(l): return "in_" + l in Places.done_on(l)).size()
		"drawn": return Places.drawn()
		"dug": return Places.TREASURE.keys().filter(Places.dug).size()
		"relics": return s.relics.size()
		"letters": return s.journal.size()
		"folk": return Folk.book().keys().reduce(func(a, k): return a + Folk.done(k), 0)
	return 0

static func kinds() -> int:
	var l := {}
	for t in G.state.towers:
		l[t.kind] = true
	return l.size()

static func steps(id: String) -> int:
	return int(G.state.feats.get(id, 0))

static func goal(id: String, step: int) -> String:
	var q: Dictionary = LIST[id]
	var n := int(q.at[mini(step, 2)])
	return str(q.one) if n == 1 else str(q.goal) % n

# what has been reached since anybody last looked, and paid for on the spot: [[id, step], ...]
static func check() -> Array:
	var out: Array = []
	for id in LIST:
		var n := have(id)
		while steps(id) < 3 and n >= int(LIST[id].at[steps(id)]):
			var s := steps(id)
			G.state.feats[id] = s + 1
			G.state.glass = int(G.state.glass) + int(PAY[s])
			var coat: String = LIST[id].get("paint", {}).get(s, "")
			if coat != "" and not coat in G.state.paint.own:
				G.state.paint.own.append(coat)
			out.append([id, s])
	if not out.is_empty():
		G.changed.emit()
	return out

# what is said when some have been
static func told(l: Array) -> Array:
	var glass: int = l.reduce(func(a, q): return a + int(PAY[q[1]]), 0)
	var coats: Array = l.map(func(q): return LIST[q[0]].get("paint", {}).get(q[1], "")).filter(func(c): return c != "")
	var also := "" if coats.is_empty() else (", and a new colour: %s" % Paint.title(coats[0]) if coats.size() == 1 else ", and %d new colours" % coats.size())
	if l.size() == 1:
		return ["Feat: " + LIST[l[0][0]].name, "%s.  +%d sea glass%s" % [goal(l[0][0], l[0][1]), glass, also]]
	return ["%d Feats" % l.size(), "The Keeper has been counting.  +%d sea glass%s" % [glass, also]]

# a night has been won with these standing
static func night(d: int) -> void:
	if G.is_calm(d):
		return
	var n: int = G.state.towers.size()
	if n >= 8 and kinds() == 1:
		add("same")
	if d > 20 and n <= 10:
		add("few")

static func add(what: String) -> void:
	G.state.did[what] = int(G.state.did.get(what, 0)) + 1

# ---------- in the Journal ----------
const HEADS := [["Feats", "I do not keep score. The girl does."], ["Feats at Home", "She has started putting seals on things."], ["Feats Out There", "Only an island, I said. She wrote it down."]]

static func pages() -> Array:
	check()
	return [_page.bind(0), _page.bind(1), _page.bind(2), Paint.page]

static func _page(page: Control, which: int) -> void:
	var y := Journal.put_title(page, HEADS[which][0], HEADS[which][1]) + 2.0
	var l: Array = LIST.keys().filter(func(id): return int(LIST[id].page) == which)
	var h := minf(66.0, (Journal.TEXT.y - y) / l.size())
	for id in l:
		_row(page, id, y, h)
		y += h
		if id != l.back():
			Journal.put_line(page, y - 2.0, 44.0, Journal.TEXT.x, 0.16)

static func _row(page: Control, id: String, y: float, h: float) -> void:
	var q: Dictionary = LIST[id]
	var s := steps(id)
	var all := s >= 3
	var mid := y + h * 0.5 - 2.0
	Journal.put_icon(page, q.icon, Vector2(2, mid - 15), 30.0, Color(Journal.BROWN, 0.95 if s > 0 else 0.55))
	var w := Journal.TEXT.x - 44.0 - 150.0
	Journal.put_text(page, q.name, Vector2(44, mid - 27), w, 21, {"font": "AlegreyaSans-Bold"})
	var g := goal(id, s)
	Journal.put_text(page, g, Vector2(44, mid - 2), w, Journal.one_line(g, "Alegreya", 17, w), {"col": Journal.BROWN})
	# a seal for every step, and how far it is to the next
	for i in 3:
		var at := Vector2(Journal.TEXT.x - 118.0 + i * 38.0, mid - 29)
		if i < s:
			Journal.put_pic(page, Journal.art("seal", 32.0), Rect2(at, Vector2(32, 32)), {"turn": (i * 41 + id.length() * 13) % 26 - 13})
		else:
			var c := Control.new()
			c.position = at + Vector2(16, 16)
			c.mouse_filter = Control.MOUSE_FILTER_IGNORE
			var paint: bool = q.get("paint", {}).has(i)
			c.draw.connect(func():
				c.draw_arc(Vector2.ZERO, 12.0, 0, TAU, 32, Color(Journal.BROWN, 0.4), 1.5, true)
				if paint:
					c.draw_circle(Vector2.ZERO, 6.5, Color(Paint.colour(q.paint[i]), 0.8)))
			page.add_child(c)
	var n := have(id)
	var state := "All three" if all else "%d of %d" % [mini(n, int(q.at[s])), int(q.at[s])]
	Journal.put_text(page, state, Vector2(Journal.TEXT.x - 130, mid + 5), 130, 16, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.24, 0.38, 0.14) if all else Journal.BROWN})
