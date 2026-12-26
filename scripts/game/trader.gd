class_name Trader
extends Node3D
# Old Wen, the lamp-oil trader. On some days of each chapter her barge comes in from the east, ties up at the
# dock, and sells things for sea glass and brass. When the lamps are lit she sails away again.
#
# What she sells is of three sorts:
#   for good    a bigger oil tank, a flare rack, and pretty things that stand on Lantern Rock from then on
#   tonight     one-night helps; Director and Tower ask Trader.on("heads") and so on while the night runs
#   today       a chart, bait, a rumour
# G.state.wen holds it all. Like everything else it is saved at dawn, so going back to dawn undoes the day's shopping.

const DAYS := [6, 9, 12, 15, 17, 19, 23, 26, 29, 32, 34, 36, 38, 41, 44, 48, 51, 55, 58, 62, 65, 68, 72, 75, 79, 82, 85, 87, 90, 93, 95, 99, 102, 106, 109, 113, 115, 118]
const BERTH := Vector3(14.9, 0.0, 4.15)
const WAY_IN := [Vector3(52.0, 0.0, 4.0), Vector3(27.0, 0.0, 2.4), Vector3(20.6, 0.0, 2.3), BERTH]
const WAY_OUT := [Vector3(18.4, 0.0, 2.6), Vector3(26.0, 0.0, 2.2), Vector3(54.0, 0.0, 3.0)]
const SIZE := 0.86
const TANK := 2                # how much more Light each oil tank holds
const OIL := 4                 # Light from a can of lamp oil, for one night
const SHUTTERS := 3            # creatures the storm shutters turn away

const GOODS := {
	"tank": {"name": "Bigger Oil Tank", "pic": "ware_tank", "sort": "good", "desc": "+2 to the most Light the lamp holds. For good."},
	"rack": {"name": "Flare Rack", "pic": "ware_rack", "sort": "good", "desc": "One more signal flare every night. For good.", "cost": {"glass": 14, "brass": 150}, "from": 9},
	"fittings": {"name": "Brass Fittings", "pic": "ware_fittings", "sort": "good", "desc": "New gears and springs all round: every defence does 6% more damage. For good.", "from": 12},
	"flowers": {"name": "Tubs of Flowers", "pic": "deco_flowers", "sort": "good", "desc": "Flowers round the lighthouse door. Just because.", "cost": {"glass": 7, "brass": 60}},
	"bunting": {"name": "Signal Flags", "pic": "deco_bunting", "sort": "good", "desc": "A line of bright flags over the plaza. Just because.", "cost": {"glass": 9, "brass": 80}},
	"lights": {"name": "Sea-Glass Lights", "pic": "deco_lanterns", "sort": "good", "desc": "Coloured lights on Lantern Rock that glow all night.", "cost": {"glass": 12, "brass": 100}},
	"oil": {"name": "Can of Lamp Oil", "pic": "ware_oil", "sort": "night", "desc": "+4 Light tonight, on top of a full lamp.", "cost": {"glass": 3, "brass": 30}},
	"shell": {"name": "Flare Shell", "pic": "ware_shell", "sort": "night", "desc": "One more signal flare tonight.", "cost": {"glass": 2, "brass": 40}},
	"heads": {"name": "Harpoon Heads", "pic": "ware_heads", "sort": "night", "desc": "Harpoons do 15% more damage tonight.", "cost": {"glass": 3, "brass": 50}},
	"rope": {"name": "New Bell Ropes", "pic": "ware_rope", "sort": "night", "desc": "Fog Bells ring 20% faster tonight.", "cost": {"glass": 3, "brass": 40}},
	"proof": {"name": "Moth-Proof Glass", "pic": "ware_glass", "sort": "night", "desc": "No moth can put out a road lantern tonight.", "cost": {"glass": 3, "brass": 40}},
	"shutters": {"name": "Storm Shutters", "pic": "ware_shutters", "sort": "night", "desc": "The first 3 creatures to reach the lighthouse tonight do no harm.", "cost": {"glass": 4, "brass": 50}},
	"buckets": {"name": "Fire Buckets", "pic": "ware_buckets", "sort": "night", "desc": "Fires on your defences burn out in half the time tonight.", "cost": {"glass": 3, "brass": 60}, "from": 22},
	"anchors": {"name": "Spare Anchors", "pic": "ware_anchors", "sort": "night", "desc": "Anchor Mortars do 20% more damage tonight.", "cost": {"glass": 3, "brass": 70}, "from": 23},
	"polish": {"name": "Lens Polish", "pic": "lenskit", "sort": "night", "desc": "Beacon Lamps and Prism Towers burn 15% hotter tonight.", "cost": {"glass": 4, "brass": 90}, "from": 41},
	"grease": {"name": "Pump Grease", "pic": "ware_grease", "sort": "night", "desc": "Tide Engines throw 20% more often tonight.", "cost": {"glass": 4, "brass": 90}, "from": 62},
	"muffle": {"name": "Bell Muffler", "pic": "ware_muffle", "sort": "night", "desc": "Lowered on a long rope. Nothing hurries for the drowned bell tonight.", "cost": {"glass": 5, "brass": 120}, "from": 65},
	"chart": {"name": "A Sea Chart", "pic": "ware_chart", "sort": "day", "desc": "+1 chart, for sailing to new waters.", "cost": {"glass": 2, "brass": 70}},
	"bait": {"name": "Pot of Bait", "pic": "ware_bait", "sort": "day", "desc": "+2 fishing casts today.", "cost": {"brass": 45}},
	"cullet": {"name": "Crate of Sea Glass", "pic": "ware_cullet", "sort": "day", "desc": "+6 sea glass, washed and sorted. She has more in the hold, but each crate costs more than the last.", "cost": {"brass": 420}, "from": 26},
	"rumour": {"name": "A Rumour", "pic": "ware_rumour", "sort": "day", "desc": "Where to find something you have missed. Wen is never wrong.", "cost": {"glass": 2}},
}
const FIT_COST := [{"brass": 400, "glass": 2}, {"brass": 650, "glass": 3}, {"brass": 900, "glass": 4}, {"brass": 1100, "glass": 5}, {"brass": 1400, "glass": 6}, {"brass": 1700, "glass": 7}, {"brass": 2000, "glass": 8},
	{"brass": 2400, "glass": 9}, {"brass": 2800, "glass": 10}, {"brass": 3200, "glass": 12}]
const CRATE_UP := 210          # how much more each further crate of glass costs on the same visit
const FIT := 0.06              # what each set of brass fittings adds to every defence's damage
const TANK_COST := [{"glass": 8, "brass": 60}, {"glass": 10, "brass": 90}, {"glass": 12, "brass": 120}, {"glass": 14, "brass": 160}, {"glass": 16, "brass": 200}, {"glass": 18, "brass": 260}, {"glass": 20, "brass": 320},
	{"glass": 22, "brass": 400}, {"glass": 24, "brass": 500}, {"glass": 26, "brass": 600}]
# she buys low and sells high, once each a visit, so trading back and forth only ever loses
const SWAPS := {
	"sell": {"give": {"glass": 3}, "get": {"brass": 60}},
	"buy": {"give": {"brass": 100}, "get": {"glass": 2}},
}
const HELLO := {
	6: "So the old light has a keeper again! I saw it from three islands off. I'm Wen. Oil, rope, glass, gossip: if it floats, I've sold it. Sea glass is what I like best.",
	9: "Every crab on the coast is on the move tonight, love. I'd not sleep near a beach. Now then, what are you short of?",
	12: "I heard shells grinding under my keel all the way here. Hard ones. You'll want something with an edge.",
	15: "Moths in my lanterns, moths in my tea. Three lights went out along the coast this week. Not yours, though.",
	17: "Did you see her? The ship with the burning sails. I put out every lamp I had and drifted till she'd passed. Buy something. It'll steady my hands.",
	19: "I'll not lie to you, I'm sailing south until this is over. Whatever took the Drowned Light is coming here next. Take what you need.",
	23: "South was no good. South is on fire. So I turned round, love, and here you still are, lit up like a birthday. I could have cried. I did cry. Now, what do you need?",
	26: "I counted nine buoys on the way in and there are only meant to be five. Two of them waved.",
	29: "They stopped me at the Skerries. Took my lamps, every one. Left me my tea, which I thought was odd. The big one had a list with him.",
	32: "I've a new rule. If it has masts and it's in a hurry, I'm a rock. I sat very still and was a rock for four hours.",
	34: "You've gone dark. The whole coast can see you've gone dark. Quick, tell me what's broken, I might have one.",
	36: "I passed a trawler this morning, walking. I said good morning to it. You do, don't you? It's the shock.",
	38: "There's a lamp for you hanging on the front of that ship, and I'd like to see it hung on your wall instead. Anything on the counter, love. I mean it. Well. Nearly anything.",
	41: "You sank her. YOU sank her. I've told everybody from here to Pell Bar and I've only made it a little bit bigger. Now what's this wind? I've had to tie the kettle down.",
	44: "Eleven little ships with nobody telling them what to do. That's worse, love. One bully has a plan. Eleven have ideas.",
	48: "I've polish for your lamps, the good sort, comes in a tin with a swan on. Don't let the seal have the tin.",
	51: "I went past Stormhead. I didn't stop. There's a doorstep up there with no door. I took my hat off to it, I couldn't tell you why.",
	55: "I put my lamps out tonight before I'd even seen anything. Forty years at sea and I put my lamps out. You'll leave yours on, won't you? Good.",
	58: "They've asked me to carry word to the other lights. I'm to say: watch the small one. If it's still lit on the sixty-first morning, light everything. No pressure, love.",
	62: "Sixty-one mornings! I rang my bell the whole way here. Then something underneath rang back, so I stopped. Who's the large gentleman in the brass hat?",
	65: "I've a thing here like a very big tea cosy. It's for a bell. I don't know whose bell, I bought it off a man who was in a hurry to stop hearing it.",
	68: "Your new stone put every kettle on my boat in tune. I've had it going since Tuesday's island. I cried twice and sold eleven kettles.",
	72: "An old lady waved me in to a beach this morning. Lovely smile. My grandmother told me about that smile. I've not been so rude to anybody in years.",
	75: "I sailed between its legs, love. I thought it was a bridge. I said to myself, that's new, and then it took a step.",
	79: "There's thirty-one lamps lit from here to the point, and every one of them is watching yours. I've told them it'll be there in the morning. I've never told a lie to thirty-one people at once, so don't you start me now.",
	82: "I've ice on my anchor, love. ICE. I had to go at it with the good ladle. I've brought you oil, rope and a hot potato. The potato's not for sale, I'm holding it.",
	85: "I had front row seats last night and I hadn't bought a ticket. Six crabs and a very big gentleman in a curtain. The bit with the ladder was good. Then I noticed they were all watching ME.",
	87: "There's somebody sits out there in the dark of an evening, all on his own. I held up a kettle, to be friendly. You know when you wish you hadn't held up a kettle?",
	90: "A little brass bird's had the clasp off my purse. Didn't touch the purse. Just the clasp. I'd like to know what it's for, and then I think about it, and I'd rather not.",
	93: "I sold Miss Quill a drum of whale oil once and she made me apologise to Margaret. I did, too. It's a very hard skeleton to look in the eye.",
	95: "It's on a loop, that tune. Four bars, and a rest, and four bars. I've caught my kettles doing it. I've had to separate the kettles.",
	99: "I went by the tree with the bottles and I hung one up. No, I'm not telling you what's in it, love. She'll read it herself, if you do this right.",
	102: "I came in alongside her and she moved over. A hundred foot of serpent, and she MOVED OVER for me, and lit me in. I've had harbour masters with worse manners. I've had husbands.",
	106: "I've umbrellas! I bought four gross for the wet season and something came down in the night and took the lot. If you see a bat with my label on, that's two brass a go.",
	109: "I can smell frying. That's never a good sign at sea. The last time I smelled frying at sea, it was my boat.",
	113: "Mr Finch has shut the yard. BARNABY FINCH has shut the yard. He's sat on the gate with a plank, and he says over his dead body, and I said that's just what they'll do with it.",
	115: "I've brought it in tins, wood and string, love, everything that's brass is wrapped in three blankets at the bottom of the hold. I can hear it knocking to get out.",
	118: "There's a very nice light out west. I've known it since I was a girl, I could walk to it with my eyes shut. And then I thought, Wen, you daft old woman, you have never been west in your life. I'm mooring here tonight. If that's all right.",
}

var game
var boat: Node3D
var wen: Node3D
var anim: AnimationPlayer
var spark: Sprite3D
var here := false              # her barge is at the dock or on its way in, and the shop is open
var route: Array = []
var pace := 0.0
var head := 0.0
var t := 0.0
var shut := 0                  # shutters still up tonight
var pretty := {}
var page: VBoxContainer = null

# ---------- what is on ----------
static func fresh() -> Dictionary:
	return {"tanks": 0, "fits": 0, "rack": false, "deco": [], "tonight": [], "bought": [], "heard": []}

static func st() -> Dictionary:
	if not G.state.has("wen"):
		G.state.wen = fresh()
	return G.state.wen

static func on(what: String) -> bool:
	return what in st().tonight

static func flares() -> int:
	return (1 if st().rack else 0) + (1 if on("shell") else 0)

static func dmg_k() -> float:
	return 1.0 + FIT * int(st().get("fits", 0))

static func light_max() -> int:
	return int(st().tanks) * TANK

# one line for the night bar and the Tonight panel
static func helps() -> String:
	return ", ".join(st().tonight.map(func(k): return GOODS[k].name))

# ---------- her day ----------
func setup(g) -> void:
	game = g
	boat = ModelLib.make("trader_boat")
	boat.scale = Vector3.ONE * SIZE
	add_child(boat)
	ModelLib.set_all(boat, "rim", 0.45)
	wen = ModelLib.make("trader")
	wen.position = Vector3(-1.45, 0.45, 0.25)
	wen.scale = Vector3.ONE * 1.08
	boat.add_child(wen)
	ModelLib.set_all(wen, "rim", 1.0)
	for ap in wen.find_children("*", "AnimationPlayer", true, false):
		anim = ap
		for a in anim.get_animation_list():
			anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	spark = Sprite3D.new()
	spark.texture = Fx.soft_tex()
	spark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	spark.pixel_size = 0.012
	spark.shaded = false
	spark.no_depth_test = true
	add_child(spark)
	visible = false
	dress()

func dawn() -> void:
	here = int(G.state.day) in DAYS or LongWatch.trader_comes(int(G.state.day))
	visible = here
	if not here:
		route = []
		return
	position = WAY_IN[0]
	head = 0.0
	boat.rotation.y = 0.0
	route = WAY_IN.slice(1)
	pace = 7.5
	_play("wave")
	G.toast.emit("Old Wen's barge is coming in from the east.")
	Audio.sfx("horn", 0.6)

func dusk() -> void:
	shut = SHUTTERS if on("shutters") else 0
	if on("oil"):
		G.state.light = int(G.state.light) + OIL
		G.changed.emit()
	if here:
		here = false
		route = WAY_OUT.duplicate()
		pace = 9.0
		_play("wave")
		Audio.sfx("horn", 0.45)

# the night is over: its helps are used up. Called before the dawn save.
static func morning() -> void:
	st().tonight = []
	st().bought = []

func _play(a: String) -> void:
	if anim and anim.current_animation != a:
		anim.play(a, 0.3)

func _process(delta: float) -> void:
	if not visible:
		return
	t += delta
	if not route.is_empty():
		var to: Vector3 = route[0]
		var d := to - position
		d.y = 0.0
		var v := pace
		if route.size() == 1 and here:
			v = minf(pace, 0.7 + d.length() * 0.9)
		if d.length() > 0.3 and not (here and route.size() == 1 and d.length() < 5.5):
			head = lerp_angle(head, atan2(d.z, -d.x), 1.0 - exp(-1.6 * delta))
		elif here:
			head = lerp_angle(head, 0.0, 1.0 - exp(-1.8 * delta))
		var step := v * delta
		if d.length() <= step + 0.04:
			position.x = to.x
			position.z = to.z
			route.pop_front()
			if route.is_empty():
				if here:
					_play("idle")
				else:
					visible = false
		else:
			var go := d.normalized() * step
			position.x += go.x
			position.z += go.z
	elif here:
		head = lerp_angle(head, 0.0, 1.0 - exp(-1.8 * delta))
	boat.rotation.y = head
	boat.position.y = game.world.tide + 0.02 + sin(t * 1.3) * 0.045
	boat.rotation.x = sin(t * 0.9) * 0.018
	boat.rotation.z = sin(t * 1.1 + 1.0) * 0.012
	var k := 0.5 + 0.5 * sin(t * 3.0)
	spark.visible = here and route.is_empty() and st().bought.is_empty()
	spark.position = Vector3(-1.25, boat.position.y + 3.0 + 0.12 * k, 0.2)
	spark.modulate = Color(1.0, 0.85, 0.45, 0.45 + 0.45 * k)

# is this point on the screen on her barge?
func hit(p: Vector2) -> bool:
	return here and visible and box().has_point(p)

# where the boat is on the screen
func box() -> Rect2:
	var rig: Cam3D = game.rig
	var r := Rect2(rig.unproject_position(position + Vector3(-2.6, 0.2, 1.0)), Vector2.ZERO)
	for q in [Vector3(2.6, 0.2, 1.0), Vector3(-2.6, 2.6, -0.8), Vector3(2.6, 2.6, -0.8)]:
		r = r.expand(rig.unproject_position(position + q))
	return r

# ---------- the pretty things, on the paving round the lighthouse, clear of the ways creatures walk ----------
const PLACES := {
	"flowers": [Vector3(1.60, 0, -0.90), Vector3(-2.40, 0, -0.70), Vector3(3.55, 0, -0.75)],
	"bunting": [Vector3(0.0, 0, 3.65)],
	"lights": [Vector3(2.05, 0, 2.05), Vector3(-2.55, 0, 2.15)],
}

func dress() -> void:
	for k in st().deco:
		if pretty.has(k) or not PLACES.has(k):
			continue
		var made: Array = []
		for p in PLACES[k]:
			var m := ModelLib.make(str(GOODS[k].pic))
			game.world.add_child(m)
			m.position = Vector3(p.x, MapData.PLATEAU, p.z)
			m.rotation.y = 0.0 if k == "bunting" else fmod(p.x * 1.7, TAU)
			ModelLib.set_all(m, "rim", 0.45)
			made.append(m)
			if k == "lights":
				game.world.set_light("tw_glass%d" % made.size(), m.position + Vector3(0.1, 1.7, 0.9), 4.2, 1.5, Color(0.55, 0.95, 0.90))
		pretty[k] = made

# ---------- the shop ----------
func cost_of(k: String) -> Dictionary:
	if k == "tank":
		return TANK_COST[mini(int(st().tanks), TANK_COST.size() - 1)]
	if k == "fittings":
		return FIT_COST[mini(int(st().get("fits", 0)), FIT_COST.size() - 1)]
	if k == "cullet":
		return {"brass": int(GOODS.cullet.cost.brass) + CRATE_UP * st().bought.count("cullet")}
	return GOODS[k].cost

# six things for today: two that last, two for tonight, two for the day, and more for tonight if there is room
func offers() -> Array:
	var s := st()
	var d := int(G.state.day)
	var out: Array = []
	var visit := maxi(0, DAYS.find(d)) if not LongWatch.on(d) else DAYS.size() + LongWatch.kept(d) / 4
	if visit > 5:
		visit -= 6
	var keep: Array = []
	# something bought today stays on the counter, marked as bought
	for k in s.bought:
		if GOODS.has(k) and GOODS[k].sort == "good":
			keep.append(k)
	if not "fittings" in keep and int(s.get("fits", 0)) < FIT_COST.size() and d >= int(GOODS.fittings.from):
		keep.append("fittings")
	if not "tank" in keep and int(s.tanks) < TANK_COST.size():
		keep.append("tank")
	if not "rack" in keep and not s.rack and d >= int(GOODS.rack.from):
		keep.append("rack")
	for k in ["flowers", "bunting", "lights"]:
		if not k in s.deco and not k in keep:
			keep.append(k)
	out.append_array(keep.slice(0, 2))
	var night: Array = []
	if not G.is_calm(d):
		if Nights.has(d, "snuffers") or Nights.has(d, "gale"):
			night.append("proof")
		var kinds := {}
		for tw in game.dir.towers.values():
			kinds[tw.kind] = true
		var turn: Array = ["shutters", "oil", "shell"]
		if kinds.has("harpoon"):
			turn.insert(1, "heads")
		if kinds.has("bell"):
			turn.insert(2, "rope")
		if kinds.has("mortar") and d >= int(GOODS.anchors.from):
			turn.insert(1, "anchors")
		if (kinds.has("lamp") or kinds.has("prism")) and d >= int(GOODS.polish.from):
			turn.insert(1, "polish")
		if kinds.has("wave") and d >= int(GOODS.grease.from):
			turn.insert(1, "grease")
		if Nights.has(d, "toll") and d >= int(GOODS.muffle.from) and not G.woken("tongue"):
			night.append("muffle")
		var mix: Dictionary = Nights.info(d).get("mix", {})
		if d >= int(GOODS.buckets.from) and (mix.has("rowboat") or mix.has("brig")):
			night.append("buckets")
		for i in turn.size():
			night.append(turn[(i + visit) % turn.size()])
	for k in s.bought:
		if GOODS.has(k) and GOODS[k].sort == "night" and k in night:
			night.erase(k)
			night.push_front(k)
	var day: Array = []
	for k in s.bought:
		if GOODS.has(k) and GOODS[k].sort == "day" and not k in day:
			day.append(k)
	var waters := 0
	for lid in Levels.known():
		if not G.explored(lid) and d + 2 >= int(Levels.DEFS[lid].from_day):
			waters += 1
	if waters > int(G.state.charts) and not "chart" in day:
		day.append("chart")
	if not rumour().is_empty() and not "rumour" in day:
		day.append("rumour")
	if d >= int(GOODS.cullet.from) and not "cullet" in day:
		day.push_front("cullet")
	if not "bait" in day:
		day.append("bait")
	var tn := maxi(2, s.bought.filter(func(k): return GOODS.has(k) and GOODS[k].sort == "night").size())
	out.append_array(night.slice(0, tn))
	out.append_array(day.slice(0, 2))
	for k in night.slice(tn) + keep.slice(2) + day.slice(2):
		if out.size() < 6:
			out.append(k)
	return out

func buy(k: String) -> bool:
	var s := st()
	if not here or (k in s.bought and k != "cullet") or not k in offers():
		return false
	var tale := {}
	if k == "rumour":
		tale = rumour()
		if tale.is_empty():
			return false
	if not G.spend(cost_of(k)):
		return false
	s.bought.append(k)
	match k:
		"tank":
			s.tanks = int(s.tanks) + 1
			G.state.light_max = int(G.state.light_max) + TANK
			G.state.light = int(G.state.light) + TANK
		"fittings":
			s.fits = int(s.get("fits", 0)) + 1
			for tw in game.dir.towers.values():
				game.fx.sparks(tw.top(), Color(1.0, 0.8, 0.4))
		"rack":
			s.rack = true
		"flowers", "bunting", "lights":
			s.deco.append(k)
			dress()
			for m in pretty.get(k, []):
				game.fx.sparks(m.position + Vector3(0, 0.8, 0), Color(1.0, 0.85, 0.45))
		"chart":
			G.state.charts = int(G.state.charts) + 1
		"cullet":
			G.state.glass = int(G.state.glass) + 6
		"bait":
			G.state.casts = int(G.state.get("casts", 0)) + 2
		"rumour":
			s.heard.append(tale.id)
			_tell(tale)
		_:
			s.tonight.append(k)
	G.changed.emit()
	game._update_actions()
	game.hud.refresh_preview()
	Audio.sfx("coins")
	if GOODS[k].sort == "good":
		Audio.sfx("build", 0.6)
	_play("wave")
	get_tree().create_timer(2.4).timeout.connect(func(): if here and route.is_empty(): _play("idle"))
	return true

func swap(k: String) -> bool:
	var s := st()
	if not here or ("swap_" + k) in s.bought or not G.spend(SWAPS[k].give):
		return false
	s.bought.append("swap_" + k)
	for r in SWAPS[k].get:
		G.add(r, int(SWAPS[k].get[r]))
	Audio.sfx("coins")
	return true

# ---------- rumours: always about something that is really still there ----------
func rumour() -> Dictionary:
	var d := int(G.state.day)
	for lid in Levels.known():
		var def: Dictionary = Levels.DEFS[lid]
		if d < int(def.from_day):
			continue
		var done: Array = G.state.levels.get(lid, {}).get("done", [])
		for it in def.items:
			if not it.has("id") or not it.t in ["chest", "pet", "key", "chart", "note"] or str(it.id) in done or str(it.id) in st().heard:
				continue
			var what := ""
			match it.t:
				"chest": what = "something locked away, and well worth opening"
				"key": what = "a key, still tied where its owner left it"
				"chart": what = "a sea chart nobody has picked up"
				"note": what = "a few words somebody left behind"
				"pet":
					if G.has_pet(str(it.pet)) or d < int(G.PETS[it.pet].get("from", 1)):
						continue
					what = "a %s that would follow anyone kind" % G.PETS[it.pet].name
			var r: Rect2 = def.rect
			var c := r.get_center()
			var ns := "north" if it.p.y < c.y - 4.0 else ("south" if it.p.y > c.y + 4.0 else "")
			var ew := "west" if it.p.x < c.x - 4.0 else ("east" if it.p.x > c.x + 4.0 else "")
			var where: String = "on the %s%s side" % [ns, ew] if ns + ew != "" else "right in the middle"
			return {"id": str(it.id), "isle": lid, "text": "There's %s at %s, %s of the island. You didn't hear it from me." % [what, _the(str(def.name)), where]}
	return {}

static func _the(n: String) -> String:
	return "the" + n.substr(3) if n.begins_with("The ") else n

func _tell(tale: Dictionary) -> void:
	var v: VBoxContainer = game.hud.dialog("Wen Leans Closer", 540)
	var l := UI.ink("\"" + str(tale.text) + "\"", 22)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	game.hud.button_row(v, [UI.button("I'll look", func(): game.hud.close(v), true, 180)])

# ---------- her page ----------
func open() -> void:
	if not here or game.busy or game.hud.has_dialog() or game.dir.phase != "day":
		return
	Audio.sfx("bell", 0.5)
	page = game.hud.dialog("Old Wen's Barge", 1080)
	_fill()

func _fill() -> void:
	if page == null or not is_instance_valid(page):
		return
	var old := page.get_node_or_null("Body")
	var pic: Control = null
	if old:
		pic = old.get_node("Left/Pic")
		pic.get_parent().remove_child(pic)
		page.remove_child(old)
		old.queue_free()
	var body := HBoxContainer.new()
	body.name = "Body"
	body.add_theme_constant_override("separation", 20)
	page.add_child(body)
	var left := VBoxContainer.new()
	left.name = "Left"
	left.custom_minimum_size.x = 280
	left.add_theme_constant_override("separation", 10)
	body.add_child(left)
	if pic == null:
		pic = _portrait(Vector2(280, 300))
	left.add_child(pic)
	var said := UI.ink("\"%s\"" % (HELLO.get(int(G.state.day), HELLO[6]) if not LongWatch.on(int(G.state.day)) else LongWatch.says(LongWatch.WEN, 121 + LongWatch.kept(int(G.state.day)) / 4)), 17)
	said.custom_minimum_size.x = 280
	left.add_child(said)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 12)
	body.add_child(right)
	var purse := HBoxContainer.new()
	purse.alignment = BoxContainer.ALIGNMENT_END
	purse.add_theme_constant_override("separation", 6)
	purse.add_child(UI.ink("You have", 18))
	for k in ["glass", "brass"]:
		purse.add_child(UI.icon(k, 26))
		purse.add_child(UI.ink(str(int(G.state[k])), 21, "AlegreyaSans-Bold"))
	right.add_child(purse)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 10)
	right.add_child(grid)
	for k in offers():
		grid.add_child(_card(k))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	right.add_child(row)
	for k in ["sell", "buy"]:
		row.add_child(_swap_button(k))
	var foot := HBoxContainer.new()
	foot.name = "Foot"
	foot.alignment = BoxContainer.ALIGNMENT_CENTER
	var v := page
	foot.add_child(UI.button("Goodbye, Wen", func(): game.hud.close(v), true, 220))
	right.add_child(foot)

func _card(k: String) -> Control:
	var g: Dictionary = GOODS[k]
	var got: bool = k in st().bought and k != "cullet"
	var p := PanelContainer.new()
	p.name = "Card_" + k
	p.custom_minimum_size = Vector2(350, 118)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.98, 0.93, 0.80, 0.62) if not got else Color(0.72, 0.78, 0.62, 0.45)
	sb.border_color = Color(0.55, 0.38, 0.16, 0.8)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(8)
	sb.set_content_margin_all(8)
	p.add_theme_stylebox_override("panel", sb)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	p.add_child(h)
	h.add_child(UI.sprite_rect(str(g.pic), Vector2(84, 92)))
	var c := VBoxContainer.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.add_theme_constant_override("separation", 1)
	h.add_child(c)
	c.add_child(UI.ink(str(g.name), 20, "AlegreyaSans-Bold"))
	var dl := UI.ink(str(g.desc), 15)
	dl.custom_minimum_size.x = 230
	dl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.add_child(dl)
	var r := HBoxContainer.new()
	c.add_child(r)
	if got:
		var b := UI.ink("Yours" if g.sort == "good" else ("For tonight" if g.sort == "night" else "Sold"), 18, "AlegreyaSans-Bold")
		b.add_theme_color_override("font_color", Color(0.20, 0.38, 0.16))
		r.add_child(b)
		return p
	var cost := cost_of(k)
	for m in cost:
		r.add_child(UI.icon(m, 22))
		var n := UI.ink(str(cost[m]), 18, "AlegreyaSans-Bold")
		if int(G.state.get(m, 0)) < int(cost[m]):
			n.add_theme_color_override("font_color", Color(0.72, 0.12, 0.06))
		r.add_child(n)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(gap)
	var bb := UI.button("Buy", func(): if buy(k): _fill(), false, 84)
	bb.add_theme_font_size_override("font_size", 18)
	bb.disabled = not G.can_afford(cost)
	if bb.disabled:
		bb.tooltip_text = "You cannot afford this yet."
	r.add_child(bb)
	return p

func _swap_button(k: String) -> Button:
	var s: Dictionary = SWAPS[k]
	var txt := "Sell 3 sea glass for 60 brass" if k == "sell" else "Buy 2 sea glass for 100 brass"
	var b := UI.button(txt, func(): if swap(k): _fill())
	b.add_theme_font_size_override("font_size", 17)
	b.disabled = ("swap_" + k) in st().bought or not G.can_afford(s.give)
	b.tooltip_text = "Once each visit."
	return b

# Wen at her counter, live, in her own little world
func _portrait(sz: Vector2) -> Control:
	var frame := PanelContainer.new()
	frame.name = "Pic"
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.10, 0.16, 0.19)
	sb.border_color = Color(0.55, 0.38, 0.16)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(6)
	sb.set_content_margin_all(3)
	frame.add_theme_stylebox_override("panel", sb)
	var box := SubViewportContainer.new()
	box.stretch = true
	box.custom_minimum_size = sz
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(box)
	var sv := SubViewport.new()
	sv.own_world_3d = true
	sv.msaa_3d = Viewport.MSAA_4X
	box.add_child(sv)
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.16, 0.36, 0.40)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.72, 0.80, 0.86)
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = 0.85
	e.tonemap_white = 6.0
	we.environment = e
	sv.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, 32, 0)
	sun.light_energy = 1.5
	sun.light_color = Color(1.0, 0.90, 0.74)
	sun.shadow_enabled = true
	sv.add_child(sun)
	var glow := OmniLight3D.new()
	glow.position = Vector3(0.9, 1.7, 1.0)
	glow.omni_range = 4.0
	glow.light_energy = 1.0
	glow.light_color = Color(1.0, 0.72, 0.38)
	sv.add_child(glow)
	var b2 := ModelLib.make("trader_boat")
	b2.position = Vector3(-0.6, -0.42, -1.55)
	b2.rotation_degrees.y = 14.0
	sv.add_child(b2)
	var w2 := ModelLib.make("trader")
	w2.rotation_degrees.y = 8.0
	sv.add_child(w2)
	for ap in w2.find_children("*", "AnimationPlayer", true, false):
		var a: AnimationPlayer = ap
		for n in a.get_animation_list():
			a.get_animation(n).loop_mode = Animation.LOOP_LINEAR
		a.play("wave")
		var who: WeakRef = weakref(a)
		get_tree().create_timer(2.2).timeout.connect(func(): if who.get_ref(): who.get_ref().play("idle", 0.4))
	var cam := Camera3D.new()
	cam.fov = 26.0
	cam.position = Vector3(0.45, 2.05, 4.3)
	sv.add_child(cam)
	cam.look_at_from_position(cam.position, Vector3(0.06, 1.33, 0.0))
	return frame
