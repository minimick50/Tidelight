class_name Advice
extends RefCounted
# What the Keeper says when somebody asks him (click him by day, or press H): the few things he would see to first. Worked out from
# how the island stands this very morning and from what is really coming tonight, so it is as good on day 90 as it is on day 1.
#
# Each piece is {"w": how much it matters, "says": the words} and, where there is something to look at, "go" (a button) and "do".

const MOST := 3                 # more than this at once and nobody remembers any of it
const THIN := 6.0               # metres of a road under fire: less than this is as good as none
const HARD := 0.28              # armour from which it is worth doing something about it

# a word about some of the things a night can bring; each only when nothing has been done about it yet
const NIGHT := {
	"fog": [["lamp", "bell"], "Fog tonight. Everything reaches less far in it, except %s. I would want one of those by the road."],
	"ironshell": [["lamp", "kettle", "prism"], "They have all been at the barnacles, and their shells are like iron. Heat goes through a shell where a bolt will not: %s would do it."],
	"swarm": [["bell", "kettle", "mortar", "kelp"], "A great many small ones tonight. You want something that takes them all at once, not one after the other. Say, %s."],
	"fires": [["fixer", "wave"], "They are bringing fire pots. If a defence burns, click it, and I will run. With %s about, I could save my knees."],
	"storm": [["rod"], "There is thunder in it. If you ever wanted to see what %s can do, tonight is the night."],
	"gale": [["kites", "rod", "watch"], "A gale. What flies will be quick, and it will come on the wind. I think %s would be worth its brass."],
}

# The great ones that stay in the water lie where only a few places can reach them (Ways.POSTS): what is of use against each, on which side
# that is, and what to put there first
const SHORE := {
	"whale": {"not": ["lamp", "prism", "lance", "firefly", "burnglass", "ice"], "side": ["the west side, by the big round platform"], "want": ["harpoon", "watch", "mortar"],
		"says": "It will lie off %s tonight, and %s we have there can break ice. Bolts and anchors, not lamps. I want %s out there before anything else."},
	"serpent": {"not": [], "side": ["the west side, by the big round platform", "the Landing, in the east"], "want": ["prism", "harpoon", "watch"],
		"says": "She stays in the water: west first, and then east. By %s, %s we have can reach her. I want %s there before anything else."},
	"steamer": {"not": ["harpoon", "mortar", "net", "thunder", "tin"], "side": ["the Landing, in the east"], "want": ["prism", "lamp"],
		"says": "It stops off %s tonight, and iron sticks to it. There, %s we have is any use. I want %s in that corner before anything else."},
}
const ENOUGH := 3

# how many of ours can do it any harm where it lies (the worse of its two places, if there are two), and where that is: [n, which place]
static func on_shore(g: Game, k: String) -> Array:
	var worst := [99, 0]
	for i in Ways.POSTS[k].size():
		var n: int = g.world.pads.filter(func(p): return p.tower and _harms(p.tower.kind, k) and _in_reach(p, k, i, p.tower.range_now())).size()
		if n < int(worst[0]):
			worst = [n, i]
	return worst

# the same for the page after a lost night: -1 if that was not what was wrong
static func few_on_shore(g: Game, k: String) -> int:
	var n := int(on_shore(g, k)[0]) if SHORE.has(k) else ENOUGH
	return n if n < ENOUGH else -1

static func _harms(kind: String, k: String) -> bool:
	return not G.JOB.get(kind, "") in ["hold", "help"] and not kind in SHORE[k].not

static func _in_reach(p: Dictionary, k: String, i: int, reach: float) -> bool:
	return Tower.flat_dist(p.pos, Ways.POSTS[k][i]) - float(Enemy.GIRTH.get(k, 0.5)) <= reach

# the place nearest to where it will lie at which nothing useful stands yet: a free one if there is one
static func shore_pad(g: Game, k: String, i: int) -> int:
	var l: Array = g.world.pads.filter(func(p): return G.zone_open(int(p.zone)) and not g.pending.has(int(p.index)) and _in_reach(p, k, i, float(G.TOWERS.harpoon.range[2])) and not (p.tower and _harms(p.tower.kind, k)))
	l.sort_custom(func(a, b): return Tower.flat_dist(a.pos, Ways.POSTS[k][i]) + (4.0 if a.tower else 0.0) < Tower.flat_dist(b.pos, Ways.POSTS[k][i]) + (4.0 if b.tower else 0.0))
	return int(l[0].index) if not l.is_empty() else -1

static func _shore(g: Game, k: String) -> Dictionary:
	var had := on_shore(g, k)
	var q: Dictionary = SHORE[k]
	var pad := shore_pad(g, k, int(had[1]))
	if int(had[0]) >= ENOUGH or pad < 0:
		return {}
	var kind: String = q.want[0]
	return {"w": 98, "says": q.says % [q.side[int(had[1])], ["nothing", "only one thing", "only two things"][int(had[0])], one(kind)], "go": "Show me", "do": func():
		BuildPanel.last = kind
		_show_pad(g, pad)}

# ---------- what the brass and glass there is could still do for the defences ----------
# those that are as good as they get and are no masterworks yet, the one that sees the most of the roads first
static func _plain(g: Game) -> Array:
	var l: Array = g.world.pads.filter(func(p): return p.tower and p.tower.master == "" and p.tower.level >= mini(G.MAX_LEVEL_CH1, G.TOWERS[p.tower.kind].cost.size() - 1)) if int(G.state.day) >= G.MASTER_DAY else []
	var sees := func(p) -> int: return _road_by(g, p, "") - (1000 if G.JOB.get(p.tower.kind, "") in ["hold", "help"] else 0)
	l.sort_custom(func(a, b): return sees.call(a) > sees.call(b))
	return l

static func _masters(g: Game, brass: int, glass: int) -> int:
	return mini(_plain(g).size(), mini(brass / int(G.MASTER_COST.brass), glass / int(G.MASTER_COST.glass)))

# for the page after a lost night, with what there was in the tin that morning. Nothing if it was all spent
static func unspent(g: Game, brass: int, glass: int) -> String:
	var l: Array = []
	var free: Array = g.world.pads.filter(func(p): return p.tower == null and G.zone_open(int(p.zone)))
	var cheap: int = G.TOWERS.keys().filter(func(k): return G.tower_unlocked(k)).map(func(k): return int(G.TOWERS[k].cost[0])).min()
	var more := mini(free.size(), brass / cheap)
	if more > 0:
		l.append("fill %s" % ("the place that is still empty" if free.size() == 1 else "%s of the places that are still empty" % _count(more).to_lower()))
	var up := 0
	var left := brass
	for p in g.world.pads:
		if p.tower and p.tower.level < mini(g.MAX_LEVEL(), G.TOWERS[p.tower.kind].cost.size() - 1):
			left -= G.raise_cost(p.tower.kind, p.tower.level + 1)
			up += int(left >= 0)
	if up > 0:
		l.append("raise %s to the next level" % ("a defence" if up == 1 else _count(up).to_lower() + " defences"))
	var n := _masters(g, brass, glass)
	if n > 0:
		l.append("make %s of them %s, and nothing does more for a defence than that" % [_count(n).to_lower(), "a masterwork" if n == 1 else "masterworks"])
	if l.is_empty():
		return ""
	return "This morning there were %d brass and %d sea glass in the tin. That is enough to %s." % [brass, glass, " or to ".join(l)]

static func open(g: Game) -> void:
	if g.busy or g.dir.phase != "day" or g.hud.has_dialog():
		return
	if g.keeper.strolling:
		g.keeper.halt()
	g.keeper.set_pose("keeper_point", 2.0)
	var v := g.hud.dialog("The Keeper Thinks It Over", 760)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	v.add_child(h)
	h.add_child(UI.sprite_rect("keeper_front", Vector2(120, 200)))
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	col.add_theme_constant_override("separation", 14)
	h.add_child(col)
	for q in list(g):
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		var l := UI.ink("\"%s\"" % q.says, 20)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		if q.has("go"):
			var act: Callable = q.do
			var b := UI.button(q.go, func(): g.hud.close(v); act.call(), false, 130)
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			row.add_child(b)
		col.add_child(row)
	g.hud.button_row(v, [UI.button("Close", func(): g.hud.close(v), true, 160)])

# the pieces that matter most, the weightiest first; there is always at least one
static func list(g: Game) -> Array:
	var out: Array = []
	if G.is_calm(int(G.state.day)):
		out.append({"w": 90, "says": "Nothing comes tonight. Not one of them. It is a good day to be somewhere else, if you were thinking of taking the boat."})
	else:
		_tonight(g, out)
	_today(g, out)
	if out.is_empty():
		out.append({"w": 1, "says": "You have done everything I would have done, and one or two things I would not have thought of. Light the lamps when you are ready."})
	out.sort_custom(func(a, b): return int(a.w) > int(b.w))
	return out.slice(0, MOST)

# ---------- what is coming, and whether anything here can deal with it ----------
const UNSEEN := ["stalker", "graveeel", "mistbuoy", "suit", "drillmole", "raiddiver"]

# the last three nights cost next to nothing
static func _easy() -> bool:
	var l: Array = G.state.night_log.slice(-3)
	return l.size() == 3 and l.all(func(e): return int(e.lost) <= 1)

static func _tonight(g: Game, out: Array) -> void:
	var d := int(G.state.day)
	var have: Array = g.world.pads.filter(func(p): return p.tower != null).map(func(p): return p.tower)
	have.append_array(g.pending.values())
	if have.is_empty():
		out.append({"w": 100, "says": "There is nothing out there but me and a broom. The round stone places beside the road are for building on: click one that glows, and pick something.", "go": "Show me", "do": _show_pad.bind(g, _best_pad(g, "road"))})
		return
	var kinds: Array = have.map(func(t): return t if t is String else t.kind)
	if G.losses(d) > 0:
		out.append({"w": 97, "says": "We lost the light last night. It happens. They come on a little weaker after they have won, and we know which way they came. Put something there."})
	if G.is_boss(d):
		out.append({"w": 94, "says": str(Nights.boss(d).hint)})
		if SHORE.has(str(Nights.boss(d).k)):
			out.append(_shore(g, str(Nights.boss(d).k)))
	var pv := Director.preview(d)
	var fly := 0
	var ships := 0
	var hard := 0
	for k in pv:
		var q: Dictionary = G.ENEMIES[k]
		if q.fly:
			fly += int(pv[k])
		if q.get("ship", false):
			ships += int(pv[k])
		if float(q.armor) >= HARD and not q.get("ship", false):
			hard += int(pv[k])
	var up := kinds.filter(func(k): return bool(G.TOWERS[k].air)).size()
	if fly > 0 and up == 0:
		out.append(_buy(g, 95, "%s of them can fly tonight, and nothing we have can shoot upwards. We want %%s." % _count(fly), ["watch", "lamp", "kites", "sling", "net"]))
	elif fly > up * 5:
		out.append(_buy(g, 62, "%s with wings tonight, and only %s of ours that can look up. I would add %%s." % [_count(fly), _count(up).to_lower()], ["watch", "kites", "lamp", "prism", "sling"]))
	if ships > 0 and not kinds.any(func(k): return k in ["mortar", "barrel"]):
		out.append(_buy(g, 58, "There are sails coming. An anchor through the deck is the only argument a ship listens to: %s.", ["mortar"]))
	if hard >= 3 and not kinds.any(func(k): return k in ["kettle", "lamp", "prism", "lance"]):
		out.append(_buy(g, 56, "Thick shells tonight, a good many of them. Bolts bounce. Steam and hot light do not: %s.", ["kettle", "lamp", "prism"]))
	var bare := _bare_road(g)
	if not bare.is_empty():
		out.append({"w": 92 if bare.metres < 1.0 else 60, "says": "They use %s tonight, and %s it. I do not like that at all." % [bare.title, "nothing we have built can reach" if bare.metres < 1.0 else "there is hardly anything that can reach"]})
		if bare.pad >= 0:
			out[-1]["go"] = "Show me"
			out[-1]["do"] = _show_pad.bind(g, int(bare.pad))
	if d >= int(Director.FLARES.star.from) and UNSEEN.any(func(k): return pv.has(k)):
		out.append({"w": 44, "says": Keys.say("Something is coming tonight that does not care to be seen. Nothing hides from a star shell: {flare}, and {flare} again until it says so on the button.")})
	if Dares.open(d) and _easy():
		out.append({"w": 50, "says": "Three nights, and hardly a scratch on us. There are two dark lanterns in the cellar, if you are bored. You will find them on the page before the night. I am only saying."})
	for m in Nights.mods(d):
		if NIGHT.has(m) and not kinds.any(func(k): return k in NIGHT[m][0]):
			out.append(_buy(g, 54, NIGHT[m][1], NIGHT[m][0]))
	out.assign(out.filter(func(q): return not q.is_empty()))

# words about something to build: "%s" becomes the first of these that there is, with whether it can be paid for. Nothing if none is known yet
static func _buy(g: Game, w: int, says: String, of: Array) -> Dictionary:
	for k in of:
		if not G.tower_unlocked(k):
			continue
		var cost := int(G.TOWERS[k].cost[0])
		var q := {"w": w, "says": says % one(k)}
		var pad := _best_pad(g)
		if int(G.state.brass) < cost:
			q.says += " It is %d brass, though, and we have %d." % [cost, int(G.state.brass)]
		elif pad >= 0:
			q["go"] = "Show me"
			q["do"] = func():
				BuildPanel.last = k
				_show_pad(g, pad)
		return q
	return {}

# the road of tonight that is under fire for the shortest way: {title, metres, pad}, or nothing if they are all looked after
static func _bare_road(g: Game) -> Dictionary:
	var worst := {}
	for l in g.world.lanes:
		var lane: Dictionary = g.world.lanes[l]
		if lane.rule in ["boats", "swell"] or not (g.world.lane_open(l, true) or g.world.lane_open(l, false)):
			continue
		var metres := 0.0
		for at in range(0, int(lane.len)):
			var p: Vector3 = g.world.lane_point(l, float(at)).pos
			if g.world.pads.any(func(q): return Tower.flat_dist(q.pos, p) <= _reach(g, q)):
				metres += 1.0
		if metres < THIN and (worst.is_empty() or metres < worst.metres):
			worst = {"title": lane.get("title", lane.name), "metres": metres, "pad": _best_pad(g, l)}
	return worst

# how far along the ground whatever stands at a pad, or is on its way there, can do any harm
static func _reach(g: Game, p: Dictionary) -> float:
	var k: String = p.tower.kind if p.tower else str(g.pending.get(int(p.index), ""))
	if k == "" or not G.TOWERS[k].ground:
		return -1.0
	return p.tower.range_now() if p.tower else float(G.TOWERS[k].range[0])

# the free pad with the most of that road (or of any) close by; -1 if there is none
static func _best_pad(g: Game, lane := "") -> int:
	var best := -1
	var most := 0
	for p in g.world.pads:
		if p.tower != null or g.pending.has(int(p.index)) or not G.zone_open(int(p.zone)):
			continue
		var n := _road_by(g, p, lane)
		if n > most:
			most = n
			best = int(p.index)
	return best

# how much of that road (or of all there are) lies close by a pad
static func _road_by(g: Game, p: Dictionary, lane: String) -> int:
	var n := 0
	for l in g.world.lanes:
		if (lane == "" or l == lane) and not g.world.lanes[l].get("ship", false) and G.zone_open(int(g.world.lanes[l].zone)):
			for q in g.world.lanes[l].pts:
				n += int(Tower.flat_dist(q, p.pos) < 6.5)
	return n

static func _show_pad(g: Game, i: int) -> void:
	if i < 0:
		return
	g.rig.focus(g.world.pads[i].pos, 34.0)
	g.select_pad(i)

# ---------- what could be done with the day ----------
static func _today(g: Game, out: Array) -> void:
	var d := int(G.state.day)
	var brass := int(G.state.brass)
	for l in Game.FLOORS:
		if int(G.state.lighthouse) == l - 1 and d >= int(Game.FLOORS[l].day) and G.can_afford(Game.FLOORS[l].cost):
			out.append({"w": 66, "says": "We can pay for the next floor of the lighthouse. More light, and a beam that means it. I would not wait.", "go": "Buildings", "do": g.open_buildings})
	if G.zone_open(10) and G.inventions_waiting() > 0:
		out.append({"w": 50, "says": "Rook has two ideas on her bench and only one spanner. She would like somebody to choose.", "go": "Her bench", "do": g.open_bench})
	if d >= 3 and not bool(G.state.station) and G.can_afford({"brass": 120, "glass": 2}):
		out.append({"w": 48, "says": "Creatures would stay if they had anywhere to sleep. A Pet Station is not much to build, and they do earn their keep.", "go": "Buildings", "do": g.open_buildings})
	# what is there already and could be better: the one that is furthest behind, of those there is brass for
	var low: Tower = null
	for p in g.world.pads:
		if p.tower and p.tower.level < mini(g.MAX_LEVEL(), G.TOWERS[p.tower.kind].cost.size() - 1) and brass >= G.raise_cost(p.tower.kind, p.tower.level + 1) and (low == null or p.tower.level < low.level):
			low = p.tower
	if low:
		out.append({"w": 46, "says": "There is enough in the tin to raise the %s to level %d. One good defence is worth more to me than two that are only trying." % [G.TOWERS[low.kind].name, low.level + 2], "go": "Show me", "do": _show_pad.bind(g, int(g.world.pads.filter(func(p): return p.tower == low)[0].index))})
	# masterworks: what decides the nights of the great ones from the second chapter on
	var could := _masters(g, brass, int(G.state.glass))
	if could > 0:
		var p: Dictionary = _plain(g)[0]
		var none: bool = not g.world.pads.any(func(q): return q.tower and q.tower.master != "")
		out.append({"w": 93 if G.losses(d) > 0 or G.is_boss(d) else (60 if none else 47), "says": ("That %s is as good as it gets by ordinary means. " % G.TOWERS[p.tower.kind].name)
			+ ("Make it a masterwork. Nothing we could buy does more for us." if could == 1 else "Make it a masterwork, and there is enough in the tin for %s like it. Nothing we could buy does more for us." % _count(could).to_lower()), "go": "Show me", "do": _show_pad.bind(g, int(p.index))})
	var turns: Array = g.world.pads.filter(func(q): return d >= G.TUNE_DAY and q.tower and q.tower.master != "" and q.tower.tune < G.tune_most() and G.can_afford(G.tune_price(q.tower.tune)))
	if turns.size() > 2 and G.zone_open(10):
		out.append({"w": 45, "says": "Rook has her spanner out and nobody has given her anything to do. %s of our masterworks could be tuned, and there is brass for it." % _count(turns.size()), "go": "Her bench", "do": g.open_bench})
	if G.zone_open(10) and G.can_afford(G.wake_cost()) and Levels.RELICS.keys().any(func(r): return G.has_relic(r) and not G.woken(r)):
		out.append({"w": 44, "says": "There is glass enough to wake one of those relics at the stones. They remember more than I do.", "go": "The stones", "do": g.open_stones})
	if not bool(G.state.boat_used) and d > 1:
		out.append({"w": 42, "says": "The boat has not been out today. There are lamps over there that nobody has lit for years, and people pay for what you find.", "go": "Boat trip", "do": g.open_boat})
	if g.trader and g.trader.here:
		out.append({"w": 36, "says": "Old Wen is at the dock, and she will be gone by dark. Count your change.", "go": "Old Wen", "do": g.trader.open})
	var fresh: Array = G.TOWERS.keys().filter(func(k): return G.tower_unlocked(k) and d - int(G.TOWERS[k].unlock) < 8 and not g.world.pads.any(func(p): return p.tower and p.tower.kind == k))
	if not fresh.is_empty() and d > 1:
		var k: String = fresh[-1]
		out.append({"w": 34, "says": "You have never tried %s. %s." % [one(k), G.TOWERS[k].short]})
	if int(G.state.get("casts", 3)) > 0:
		out.append({"w": 24, "says": "There are fish off the end of the pier, and you have a line and a bit of time.", "go": "Fishing", "do": g.open_fishing})
	if not g.wild.is_empty():
		out.append({"w": 20, "says": "Something is shuffling about on the rocks. Click it, and the girl will go and see what it has got."})

# a defence, as somebody would say it
static func one(k: String) -> String:
	var n: String = G.TOWERS[k].name
	return ("a set of " if k in ["pots", "kites"] else ("an " if n[0] in "AEIOU" else "a ")) + n

static func _count(n: int) -> String:
	return ["None", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"][n] if n <= 12 else str(n)
