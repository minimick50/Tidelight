class_name Armoury
extends RefCounted
# The Journal's pages about the defences: one with all of them on it, then a page for each that has been built or could be.
# Also what the later ones are like against each creature, for the creature's own page (verdict).

# what the Keeper says about the ones that were there from the start
const OLDER := {
	"harpoon": "My grandfather's. The bolts are new. The swearing that goes with it is original.",
	"bell": "It was for ships, once. It says the same thing to them that it said to the ships: not here.",
	"lamp": "Every lamp is a small lighthouse. I tell them that. I think it helps.",
	"watch": "Good view. I have put a chair up there. Nobody is ever in it when I look.",
	"mortar": "Anchors are meant to stop things. It is only a question of how fast they are going.",
	"net": "I knitted the first one. The girl laughed, and then it worked, and then she stopped.",
	"prism": "Rook says it is one light with several opinions.",
	"wave": "It drinks for five seconds and spits for one. I had an uncle like that.",
	"sing": "I do not know what it sings. The harpoons do. You can see them listening."}

static func note(k: String) -> String:
	return str(G.TOWERS[k].get("note", OLDER.get(k, "")))

static func pages(b: Journal) -> Array:
	var out: Array = [_all]
	for k in BuildPanel.known():
		if G.tower_unlocked(k):
			out.append(_one.bind(k))
	return out

# how much each kind has done since the first night it was counted
static func tally(k: String) -> Dictionary:
	return G.state.get("works", {}).get(k, {})

static func count(dir: Director) -> void:
	if not G.state.has("works"):
		G.state.works = {}
	var st: Dictionary = dir.stats
	for k in G.TOWERS:
		var dmg := int(float(st.get("dmg", {}).get(k, 0.0)))
		var kills := int(st.get("kills_by", {}).get(k, 0))
		if dmg > 0 or kills > 0:
			var t: Dictionary = G.state.works.get(k, {"dmg": 0, "kills": 0})
			G.state.works[k] = {"dmg": int(t.dmg) + dmg, "kills": int(t.kills) + kills}

static func _all(page: Control) -> void:
	var kinds := BuildPanel.known()
	var open: Array = kinds.filter(func(k): return G.tower_unlocked(k))
	var y := Journal.put_title(page, "Defences", "Every pad takes any of them. Change your mind as often as you like.") + 2.0
	var cols := 5 if kinds.size() > 12 else 4
	var rows := ceili(kinds.size() / float(cols))
	var w := Journal.TEXT.x / cols
	var h := minf(132.0, (Journal.TEXT.y - y - 34.0) / rows)
	kinds.sort_custom(func(a, b): return int(G.TOWERS[a].unlock) < int(G.TOWERS[b].unlock))
	for i in kinds.size():
		var k: String = kinds[i]
		var at := Vector2(w * (i % cols), y + h * (i / cols))
		var own := k in open
		Journal.put_beast(page, k + "_1", Rect2(at + Vector2(6, 0), Vector2(w - 12, h - 24)), "clean" if own else "dark")
		var line: String = G.TOWERS[k].name if own else "Day %d" % int(G.TOWERS[k].unlock)
		Journal.put_text(page, line, at + Vector2(0, h - 23), w, Journal.one_line(line, "AlegreyaSans-Bold", 16, w - 4.0), {"font": "AlegreyaSans-Bold", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Color(0.30, 0.17, 0.06) if own else Journal.FAINT})
	var up: int = G.state.towers.size()
	Journal.put_hand(page, "%s standing tonight." % ("One is" if up == 1 else ("None are" if up == 0 else "%d are" % up)), Vector2(20, Journal.TEXT.y - 30), Journal.TEXT.x - 40, 24.0, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Journal.BROWN})

static func _one(page: Control, k: String) -> void:
	var info: Dictionary = G.TOWERS[k]
	var y := Journal.put_title(page, str(info.name), str(info.short) + ".")
	# its levels side by side, with what each costs
	var n: int = info.cost.size()
	var w := Journal.TEXT.x / n
	Journal.put_wash(page, Rect2(20, y + 2, Journal.TEXT.x - 40, 150), Color(0.52, 0.60, 0.50, 0.42), 3.0 + float(absi(k.hash()) % 60))
	for l in n:
		Journal.put_beast(page, "%s_%d" % [k, l + 1], Rect2(w * l + 8, y + 2 + (14 if l == 0 else (6 if l == 1 else 0)), w - 16, 140 - (14 if l == 0 else (6 if l == 1 else 0))), "clean")
		Journal.put_text(page, "%d brass" % int(info.cost[l]), Vector2(w * l, y + 146), w, 17, {"font": "AlegreyaSans-Bold", "align": HORIZONTAL_ALIGNMENT_CENTER, "col": Journal.BROWN})
	y += 174.0
	y = Journal.put_text(page, str(info.desc), Vector2(4, y), Journal.TEXT.x - 8, 20) + 6.0
	for l in n:
		var s := Game.stat_line(k, l).strip_edges()
		y = Journal.put_text(page, "%d.  %s" % [l + 1, s], Vector2(12, y), Journal.TEXT.x - 20, Journal.one_line("%d.  %s" % [l + 1, s], "AlegreyaSans-Medium", 17, Journal.TEXT.x - 24.0), {"font": "AlegreyaSans-Medium", "col": Journal.BROWN})
	y += 6.0
	Journal.put_line(page, y, 40.0, Journal.TEXT.x - 40.0, 0.22)
	y += 8.0
	# the two masterworks, once anybody has heard of them
	if int(G.state.day) >= G.MASTER_DAY:
		var half := Journal.TEXT.x * 0.5
		var low := y
		for i in 2:
			var m: Dictionary = G.MASTER[k][i]
			var x := 4.0 + half * i
			var yy := Journal.put_text(page, str(m.name), Vector2(x, y), half - 16.0, Journal.one_line(str(m.name), "Cinzel", 19, half - 18.0), {"font": "Cinzel", "col": Color(0.30, 0.17, 0.06)}) + 1.0
			low = maxf(low, Journal.put_text(page, str(m.desc), Vector2(x, yy), half - 18.0, 17))
		y = low + 14.0
	else:
		y = Journal.put_text(page, "It can be made a masterwork from day %d." % G.MASTER_DAY, Vector2(4, y), Journal.TEXT.x - 8, 17, {"col": Journal.FAINT}) + 8.0
	var t := tally(k)
	var foot := Journal.TEXT.y - 26.0
	var here: int = G.state.towers.filter(func(q): return q.kind == k).size()
	var bits: Array = []
	if here > 0:
		bits.append("%s standing" % ("One" if here == 1 else str(here)))
	if int(t.get("kills", 0)) > 0:
		bits.append("%d sent home" % int(t.kills))
	if int(t.get("dmg", 0)) > 0:
		bits.append("%d damage in all" % int(t.dmg))
	Journal.put_text(page, ", ".join(bits) if not bits.is_empty() else "Not built yet.", Vector2(0, foot), Journal.TEXT.x, 17, {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Journal.BROWN})
	var says := note(k)
	if says != "" and foot - y > 40.0:
		Journal.put_hand(page, says, Vector2(16, y), Journal.TEXT.x - 32, Journal._fit(says, "keeper", Journal.TEXT.x - 32, foot - y - 6.0, 27.0, 1.2, 17.0), {"align": HORIZONTAL_ALIGNMENT_CENTER, "col": Journal.NIGHT_INK, "lead": 1.2})

# ---------- what is good against what ----------
const SWIM := ["skipper", "stalker", "graveeel", "suit", "raiddiver", "sealserpent", "whale", "serpent", "pipecroc", "spikemine", "buoy"]
const BIG := ["saltback", "strider", "walkingtree", "firstkeeper"]
const SMALL := ["crab", "splinter", "tern", "skipper", "moth", "jestercrab", "wickrat", "raider"]

# [good, poor or none; a few words why; how much it matters that somebody knows]
static func verdict(e: String, t: String) -> Array:
	var i: Dictionary = G.ENEMIES[e]
	var fly := bool(i.fly)
	var ship := i.has("ship")
	var boss := e in Enemy.BOSSES
	var hard := float(i.armor) >= 0.25
	var big := e in BIG
	match t:
		"sling":
			if e == "jestercrab":
				return ["none", "Hops over them", 2]
			if hard:
				return ["poor", "Armour turns it", 1]
			return ["poor", "Hardly feels it", 0] if boss or float(i.hp) > 700.0 else ["good", "Quick enough for it", 2 if e in SMALL else 0]
		"kelp":
			if fly or ship:
				return ["none", "Never on the road", 0]
			return ["poor", "Slips only a little", 1] if boss or big else ["good", "Slips on it", 2 if float(i.speed) > 1.6 else 0]
		"kettle":
			if e == "whale":
				return ["good", "Gets the ice off", 3]
			if e == "sealserpent":
				return ["good", "It hates the heat", 3]
			return ["good", "Softens its armour", 3 if float(i.armor) >= 0.3 else 1] if hard else ["good", "Scalds it", 0]
		"crane":
			return ["none", "Cannot lift it", 0] if fly or ship or boss or big or float(Enemy.GIRTH.get(e, 0.0)) >= 0.6 else ["good", "Picks it up", 0]
		"pots":
			if fly or ship:
				return ["none", "Never on the road", 0]
			return ["poor", "Too big: only slows", 1] if boss or e in ["strider", "squid"] else ["good", "Holds it", 2 if float(i.speed) > 1.6 else 0]
		"barrel":
			if fly:
				return ["none", "Goes under it", 0]
			return ["none", "Hops over it", 2] if e == "jestercrab" else ["good", "Bowls it over" if e in SMALL else "Hits in full", 1 if e in SMALL else 0]
		"rod":
			if e == "cloudram":
				return ["none", "Leaves it alone", 3]
			if e in SWIM:
				return ["good", "Finds it in the water", 3]
			return ["good", "Half its armour", 1] if hard else ["good", "Jumps between them", 2 if e in SMALL else 1]
		"kites":
			return ["good", "Catch it in the air", 3] if fly else ["poor", "Half damage", 0]
		"horn":
			if boss or ship:
				return ["none", "Takes no notice", 1]
			if e == "mistbuoy":
				return ["good", "Blows its mist away", 3]
			if e in ["drillmole", "graveeel", "stalker", "suit"]:
				return ["good", "Brings it up", 3]
			return ["poor", "Only for a moment", 0] if big else ["good", "Runs from it", 2 if fly else 1]
		"ice":
			if e in ["sealserpent", "whale"]:
				return ["none", "It likes the cold", 3]
			if boss or big or ship:
				return ["poor", "Only slows it", 1]
			return ["good", "Freezes, and falls", 3] if fly else ["good", "Freezes it", 1]
		"lance":
			if e in ["glassback", "splinter"]:
				return ["poor", "Slides off it", 2]
			return ["good", "Half its armour", 1] if hard else ["good", "Straight through", 1]
		"tin":
			if fly or ship:
				return ["none", "Never in its way", 0]
			return ["none", "Steps over them", 1] if boss or big or e == "squid" else ["good", "Stand in its way", 1]
		"firefly":
			if e in ["glassback", "splinter"]:
				return ["poor", "Slide off it", 2]
			if e == "lacemoth":
				return ["good", "Burn the lace off", 3]
			return ["good", "Burn through armour", 2] if hard else ["good", "Burn it and fly on", 1]
		"burnglass":
			if e == "glassback":
				return ["poor", "Slides off it", 2]
			return ["good", "Made for it", 3] if boss or float(i.hp) >= 900.0 else (["poor", "Wasted on it", 0] if e in SMALL else ["good", "Burns through armour", 1])
		"clock":
			if ship or e in Enemy.AFLOAT or e == "squid":
				return ["none", "Keeps its own time", 1]
			return ["good", "Half as far back", 1] if boss else ["good", "Sends it back", 1]
		"thunder":
			if fly:
				return ["none", "Goes under it", 0]
			if e == "steamer":
				return ["poor", "Sticks to the magnet", 1]
			return ["good", "Twice the damage", 3] if ship else ["good", "Best in a crowd", 1]
	return []

# of the later ones that can be built by now, the two that are made for this
static func also(e: String) -> String:
	var l: Array = Arms.KINDS.filter(func(k):
		var v := verdict(e, k)
		return not v.is_empty() and G.tower_unlocked(k) and v[0] == "good" and int(v[2]) >= 2)
	l.sort_custom(func(a, b): return int(verdict(e, a)[2]) > int(verdict(e, b)[2]) or (int(verdict(e, a)[2]) == int(verdict(e, b)[2]) and int(G.TOWERS[a].unlock) > int(G.TOWERS[b].unlock)))
	if l.is_empty():
		return ""
	var many: Array = l.slice(0, 2).map(func(k): return str(Requests.MANY[k]))
	var names := " and ".join(many)
	return " %s are good for it as well." % (names.left(1).to_upper() + names.substr(1))

# everything there is to say about one creature, cut down to what fits: what matters most first, then what does not work
static func works(e: String, given: Dictionary) -> Dictionary:
	var all := {}
	for k in given:
		all[k] = [given[k][0], given[k][1], 1.5 if given[k][0] == "good" else 1.0]
	for k in Arms.KINDS:
		var v := verdict(e, k)
		if not v.is_empty():
			all[k] = v
	return all

static func pick(all: Dictionary, order: Array, most: int) -> Array:
	var ds: Array = order.filter(func(k): return all.has(k) and (not G.TOWERS.has(k) or G.chapter(int(G.TOWERS[k].unlock)) <= G.chapter(int(G.state.day))))
	if ds.size() <= most:
		return ds
	var good: Array = ds.filter(func(k): return all[k][0] == "good")
	var bad: Array = ds.filter(func(k): return all[k][0] != "good")
	var by := func(a, b): return float(all[a][2]) > float(all[b][2]) or (float(all[a][2]) == float(all[b][2]) and order.find(a) < order.find(b))
	good.sort_custom(by)
	bad.sort_custom(by)
	var room := mini(bad.size(), maxi(most / 3, most - good.size()))
	return good.slice(0, most - room) + bad.slice(0, room)
