class_name Game
extends Node3D
# One playthrough: the island by day, the defence by night.

signal quit_to_title
signal play_cutscene(id, cb)

var world: World
var rig: Cam3D
var dir: Director
var fx: Fx
var hud: Hud
var keeper: Walker
var girl: Walker
var seal: Walker
var boat: Puppet
var station_node: Puppet
var pool_node: Puppet
var road_pts := PackedVector3Array()
var road_adj: Array = []
var selected := -1
var preview_ring: Fx.Ring = null
var hovered := -1
var jobs: Array = []
var keeper_busy := false
var pending := {}
var wild: Array = []
var pet_nodes: Array = []
var speed := 1
var busy := false
var t := 0.0
var flare_aim := false
var flare_kind := "red"          # the one that was fired last, until another is picked
var aim_ring: Fx.Ring            # how far it would reach from where the mouse is
var marks: Marks                 # a pool of light under every creature, seen from far off
var hung: Array = []             # the dark lanterns chosen for tonight
var taken: Array = []            # and what is wanted out of the glass box
var relight_queue: Array = []
var relighting := false
var dark_marks := {}            # lantern pos -> Label3D "!" over a snuffed lantern
var life: Life
var requests: Requests          # the Keeper's daily request
var trader: Trader              # Old Wen's barge
var thanks: Thanks              # what the people of the islands have sent
var flotsam: Flotsam            # what the tide washed up this morning
var navigator: Puppet           # the chart-maker, from day 30
var pim: Puppet                 # the assistant keeper, from day 121
var hut: Node3D                 # ...and her hut, once it is built
var moorings := {}              # the buildings that stand in the water (see Harbour)
var nav_t := 0.0
var engineer: Puppet            # Rook, from day 41
var diver: Puppet               # Pell, from day 61
var bench: Node3D               # ...and her bench under the golden tree
var awake: Node3D               # the ring that turns over the standing stones once a relic has been woken there

var KEEPER_HOME := MapData.KEEPER_HOME
var GIRL_HOME := MapData.GIRL_HOME
var DOCK := Vector3(MapData.DOCK.x, MapData.DOCK_Y, MapData.DOCK.z)
var STATION := MapData.STATION
var POOL := MapData.POOL
const SEAL_OFF := Vector3(0.9, 0, 0.35)
# the island from the top of the lighthouse, just below the bar at the top, to the foot of the South Road, just above the one at the bottom
const HOME_VIEW := Vector3(0, 2.0, 16.4)
const HOME_DIST := 78.0

const BOAT_ZONE_NAMES := {5: "the Quiet Reef", 6: "the Wreck Shallows", 7: "Gull Rocks"}

# While the girl is ashore the home island is not in the scene, and so it does not go by itself when the game is left from there
func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and is_instance_valid(world) and world.get_parent() == null:
		world.free()

func _ready() -> void:
	world = World.new()
	add_child(world)
	if world.env:
		Gfx.watch(world.env, [world.sun, world.moon])
	world.build()
	rig = Cam3D.new()
	rig.slid.connect(_on_slid)
	add_child(rig)
	rig.make_current()
	look_home()
	rig.snap()
	marks = Marks.new()
	world.add_child(marks)
	fx = Fx.new()
	add_child(fx)
	fx.setup(world)
	dir = Director.new()
	add_child(dir)
	dir.setup(world, fx, rig)
	dir.night_won.connect(_on_night_won)
	dir.night_lost.connect(_on_night_lost)
	dir.thrown_back.connect(func():
		for b in pet_nodes:
			if b.get_meta("post"):
				b.play_once("guard"))
	dir.wave_started.connect(_on_wave)
	dir.midnight.connect(_on_midnight)
	dir.lantern_snuffed.connect(_on_snuffed)
	dir.lantern_relit.connect(_on_relit)
	dir.grabbed.connect(_on_grabbed)
	dir.hollow_comes_down.connect(_on_hollow_low)
	dir.tolled.connect(_on_toll)
	dir.shard_grew.connect(_on_shard)
	dir.shard_broke.connect(_on_shard_gone)
	dir.crust_gone.connect(_on_crust)
	dir.knelt.connect(_on_knelt)
	dir.burned.connect(_on_burned)
	dir.unburned.connect(_on_unburned)
	dir.ship_came.connect(_on_ship)
	dir.captain_came.connect(_on_captain)
	dir.sealed.connect(_on_sealed)
	dir.unsealed.connect(_on_unsealed)
	dir.coat_gone.connect(_on_coat)
	dir.boss_says.connect(_on_boss_says)
	dir.tide_called.connect(func(): hud.refresh_tide(); hud.show_banner("It Has Turned the Tide", "They will be coming the other way", Color(0.78, 0.86, 1.0), 1.8))
	dir.left_us.connect(_on_left)
	dir.named_came.connect(func(e): hud.show_banner(e.title, "Last of the last wave. It carries sea glass.", UI.VIOLET, 2.0))
	_build_road_graph()
	keeper = _walker("keeper", G.SPRITE_H.keeper, KEEPER_HOME)
	keeper.speed = 4.2
	girl = _walker("girl", G.SPRITE_H.girl, GIRL_HOME)
	seal = _walker("seal", G.SPRITE_H.seal, GIRL_HOME + SEAL_OFF)
	seal.set_pose("seal_34")
	boat = _prop("boat_sail", MOORING, G.SPRITE_H.boat_sail, 0.0)
	station_node = _prop("shed_1", STATION, G.SPRITE_H.shed_1, 0.8)
	pool_node = _prop("prop_tidepool", POOL, G.SPRITE_H.prop_tidepool, 0.0)
	hud = Hud.new()
	hud.game = self
	add_child(hud)
	requests = Requests.new()
	add_child(requests)
	requests.setup(self)
	Journal.keep(self)
	trader = Trader.new()
	world.units.add_child(trader)
	trader.setup(self)
	thanks = Thanks.new()
	world.units.add_child(thanks)
	thanks.setup(self)
	flotsam = Flotsam.new()
	world.units.add_child(flotsam)
	flotsam.setup(self)
	_restore_from_state()
	_start_life()
	day_life = DayLife.new()
	add_child(day_life)
	day_life.setup(self)
	Audio.play_music(home_music(int(G.state.get("day", 1))))
	start_day(true)

# the usual view: wider and further east once the Skerries are part of it, wider again and back to the middle with the Golden Tree
func look_home() -> void:
	var wide := G.zone_open(8)
	if G.zone_open(10):
		rig.focus(HOME_VIEW + Vector3(-6.4, 0, -3.2), 92.0)
		if G.zone_open(9):
			rig.focus(HOME_VIEW + Vector3(-3.6, 0, -6.4), 104.0)
		return
	rig.focus(HOME_VIEW + (Vector3(4.4, 0, -0.4) if wide else Vector3.ZERO), HOME_DIST + (3.0 if wide else 0.0))

func zone_name(z: int) -> String:
	if MapData.ZONES.has(z):
		return MapData.ZONES[z].name
	return BOAT_ZONE_NAMES.get(z, "")

func _walker(b: String, h: float, at: Vector3) -> Walker:
	var w := Walker.new()
	world.units.add_child(w)
	w.setup(world, b, h, at)
	return w

func _prop(spr: String, at: Vector3, h: float, shadow: float) -> Puppet:
	var p := Puppet.new()
	p.position = at
	world.units.add_child(p)
	p.setup(world, spr, h, shadow)
	return p

# ---------- state ----------
func _restore_from_state() -> void:
	world.set_zones_open(G.state.zones)
	for tw in G.state.towers:
		if int(tw.pad) >= world.pads.size():
			continue
		var p: Dictionary = world.pads[int(tw.pad)]
		dir.place_tower(p, str(tw.kind), int(tw.level), str(tw.get("master", "")))
		p.tower.tune = int(tw.get("tune", 0))
		p.tower.aims = str(tw.get("aims", "front"))
	world.set_lighthouse_level(int(G.state.lighthouse))
	_refresh_buildings()

func _sync_towers() -> void:
	var arr: Array = []
	for i in dir.towers:
		var tw: Tower = dir.towers[i]
		arr.append({"pad": i, "kind": tw.kind, "level": tw.level, "master": tw.master, "tune": tw.tune, "aims": tw.aims})
	# defences paid for but not finished yet count too, so a save never loses them
	for i in pending:
		arr.append({"pad": i, "kind": pending[i], "level": 0})
	G.state.towers = arr

func _refresh_buildings() -> void:
	_refresh_navigator()
	_refresh_engineer()
	_refresh_diver()
	_refresh_pim()
	thanks.refresh()
	Harbour.refresh(self)
	Paint.lay_all(self)
	_refresh_lying()
	station_node.visible = bool(G.state.station)
	pool_node.visible = bool(G.state.pool)
	if G.state.station:
		world.set_light("station", STATION + Vector3(0, 1.2, 0), 4.0, 1.0)
	for n in pet_nodes:
		n.queue_free()
	pet_nodes.clear()
	if not G.state.station:
		return
	for p in G.state.pets:
		if p == "seal":
			continue
		var info: Dictionary = G.PETS[p]
		var in_pool: bool = info.home == "pool"
		var home: Vector3 = POOL if in_pool else STATION + Vector3(0, 0, 1.0)
		if p == "bellguard":
			# it has a post, and it stays there
			home = MapData.DOOR + Vector3(1.55, 0, 0.35)
		elif p == "heron":
			# at the corner of the pier, where the fish are
			home = DOCK + Vector3(3.15, 0, 0.8)
		var h: float = 0.55 if in_pool else 0.85
		var b := _prop(info.sprite, home + (Vector3(randf_range(-1.4, 0.6), 0, randf_range(0, 0.5)) if not p in ["bellguard", "heron"] else Vector3.ZERO), {"bellguard": 1.1, "heron": 1.75}.get(p, h), 0.0 if in_pool else 0.5)
		b.set_meta("post", p in ["bellguard", "heron"])
		b.set_meta("home", home)
		b.set_meta("pool", in_pool)
		b.set_meta("tgt", b.position)
		b.set_meta("pet", p)
		pet_nodes.append(b)
	if day_life:
		day_life.place()

# somebody has clicked on one of them, and it is very pleased about that
func _pet(b: Puppet, p: String) -> void:
	var v: Array = Says.PETS[p]
	day_life.hop(b)
	fx.sparks(b.position + Vector3(0, b.metres(), 0), Color(1.0, 0.86, 0.5))
	fx.text(b.position + Vector3(0, b.metres() + 0.5, 0), str(v[2 + randi() % (v.size() - 2)]), Color(1.0, 0.94, 0.78), 22)
	Audio.sfx(str(v[0]), 0.55, float(v[1]))

# ---------- the Navigator ----------
const NAV_SAYS := {
	30: "There you are. I've been drawing this rock for three months and I had the chimney on the wrong side. Is that a kettle?",
	31: "The cove isn't on any chart. I went through eleven. Somebody has cut it out of every one, very neatly.",
	32: "Two brigs tonight, by the wakes. They turn to port when they drop anchor. Every time. You could set a mortar by it.",
	33: "The bottom has moved under the Landing. It wasn't sand that moved.",
	34: "I navigated here by your lamp, you know. It feels strange, a night without it. Like a word missing.",
	35: "Dead calm. I've sharpened all my pencils and now I am only waiting.",
	36: "I had a trawler marked as a wreck. I've crossed it out and drawn an arrow.",
	37: "If my hut goes up, save the charts. Then the telescope. Then me, but I'm usually near the telescope.",
	38: "Eleven lighthouses crossed through, on this coast alone. I've drawn every one of them back in. In ink.",
	39: "The whole fleet is behind the Skerries. I can hear them being quiet.",
	40: "She draws nineteen feet. The channel has twenty, at high water. She won't be able to turn round. I thought you'd like to know that.",
	41: "The wind has gone round to the west and my charts have all blown to the east side of the hut. I'm choosing to see it as filing.",
	42: "An island with a tree and nine stones. I've sailed past that cloud a hundred times. I drew it as a cloud.",
	43: "I've been timing the ones that dive. A breath and a half on the way down, and the same again to climb out. Not long, but it's always the same.",
	44: "Eleven ships left of hers, by my count. I'd stopped counting. I've started again.",
	45: "If a rock on the chart has moved, it was never a rock. I've gone through and put question marks on nine of them.",
	46: "There's deep water on the west side, right up under the ridge. I should have told you sooner. I thought it was a smudge.",
	47: "I can chart a coast in the rain, in the dark, with a cold. I can't chart mist. Burn it off for me, would you?",
	48: "A tower that splits its light four ways. In my trade that's called a fix. You always know where you are with four bearings.",
	49: "The glass has stopped falling. It's the middle of something, not the end of it.",
	50: "I drew its shadow this morning, off my own roof. It didn't fit on the page.",
	51: "Rook asked me for the bearing of Stormhead. I gave it to her twice. It had changed.",
	52: "Every crab on the coast is walking the same way: east. Away. I've put a small arrow on the chart, and then a great many small arrows.",
	53: "Two sails off the bar last night, and no hull under them. I wrote it down exactly like that. I've learned to.",
	54: "Eight fathoms on the west side, in case anybody asks you where something large could come from.",
	55: "I've lit a candle in every window of the hut. There are two windows. I know it doesn't help.",
	56: "An anchor weighs a boat down so it can't leave. Think how strong you'd have to be to pick one up and go visiting.",
	57: "My telescope only points down, at the water. I'm going to turn it round tonight.",
	58: "If you draw a line round everything that's coming, it makes a ring, and we're the dot in the middle. It's a very good dot.",
	59: "Stormhead isn't where I drew it. I've rubbed it out. I'm leaving the space.",
	60: "I've got my pencil ready. When you bring it down, tell me where, and I'll put it on the chart for good.",
	61: "The cloud in the north has an edge this morning. It never had an edge. I've drawn it, and I've put a question mark inside.",
	62: "Eleven pillars, one arch, one stair, all in the wrong place for a harbour. Unless the harbour was at the top of it. Unless the sea came up.",
	63: "Pell gives me depths in \"Pells\". One Pell is Pell with his arm up. It's surprisingly consistent.",
	64: "There's no such thing as black glass. I've looked it up. I've looked at it, too, and I've closed the book.",
	65: "It rings every twenty seconds or so. I've been timing it against my pulse, which was a mistake.",
	66: "I asked Pell how many diving suits were lost on this coast. He said none. He said they were all handed back.",
	67: "Wind west, four. Ships west, three. Rams, any direction they like. I'm running out of arrows.",
	68: "I've moved my table nearer the Singing Stone. I drew the whole north shore in one go, and it's the best thing I've done.",
	69: "They fly in fives. I drew them as one bird for a week. The chart has some very large birds on it.",
	70: "Highest water of the year at a quarter past midnight. I've put everything I own on the top shelf. It's one shelf.",
	71: "Every depth I took last month is a fathom out. The bottom is coming up, or the town is.",
	72: "The old sailing directions say, 'Do not speak to the woman on the last rock.' They don't say why. They underline it.",
	73: "No beam. I'll sit in the window with a candle again. I bought more candles this time.",
	74: "Four ships. In the spring I counted forty. I ought to be glad, and I've been trying it on all morning.",
	75: "It isn't on a road, so I've had to draw a new line. I called it the Deep Way. It comes straight at us. The deep generally does.",
	76: "A statue doesn't leave. I've spent my life on the idea that rocks stay where you put them.",
	77: "I walked out over the sand to where the chart says forty feet, and I sat on a roof, and had a sandwich.",
	78: "Five ways in, and I drew every one of them. I keep telling myself they were there before I drew them.",
	79: "I found the town on a chart from before charts. It's just a circle, with a little flame in it, and one word: Home.",
	80: "Whatever happens tonight, I know where I am. I used not to. Good luck. Mind the step by my hut.",
}
const NAV_AT := Vector3(-3.0, MapData.PLATEAU, 1.3)      # on the plaza by day; indoors at night

func _refresh_navigator() -> void:
	var here := int(G.state.day) >= 30 and dir.phase == "day"
	if here and navigator == null:
		navigator = _prop("navigator", NAV_AT, G.SPRITE_H.navigator, 0.8)
	if navigator:
		navigator.visible = here
	if bool(G.state.get("hut", false)) and hut == null:
		hut = ModelLib.make("carto_hut")
		hut.position = MapData.HUT
		hut.rotation_degrees.y = -24.0
		world.units.add_child(hut)
		ModelLib.set_all(hut, "rim", 0.45)
		for ap in hut.find_children("*", "AnimationPlayer", true, false):
			if ap.has_animation("idle"):
				ap.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
				ap.play("idle")
		world.set_light("hut", MapData.HUT + Vector3(-0.8, 1.3, 2.1), 4.5, 2.2, Color(1.0, 0.76, 0.47))

# she reads her charts, looks up, and reads them again
func _navigator_idles(delta: float) -> void:
	if navigator == null or not navigator.visible:
		return
	nav_t -= delta
	if nav_t <= 0.0 and navigator.get_meta("way", PackedVector3Array()).is_empty():
		nav_t = randf_range(5.0, 11.0)
		navigator.pose = "" if navigator.pose == "read" else "read"

# ---------- Pim, who lives in the top room once it is all over ----------
const PIM_AT := Vector3(1.9, MapData.PLATEAU, 2.2)

func _refresh_pim() -> void:
	var here := int(G.state.day) >= int(Folk.PEOPLE.pim.from) and dir.phase == "day"
	if here and pim == null:
		pim = _prop("folk_pim", PIM_AT, G.SPRITE_H.navigator * 0.76, 0.6)
	if pim:
		pim.visible = here

func _pim_talks() -> void:
	pim.pose = "talk"
	Folk.page(hud, "pim", func(loot):
		for k in loot:
			G.add(k, int(loot[k])), func(): pim.pose = "")

# ---------- the Engineer ----------
const ROOK_SAYS := {
	41: "Sorry about the cabbages. The kite pulls to the left. Everything on this island pulls to the left today, have you noticed? Is that the great lamp? Can I hold a spanner near it?",
	42: "Look at this place! Shade, a view, and nobody has ever told me not to drill holes in it. I've put my bench under the tree. Bring brass.",
	43: "I got a feather off one of those diving things. It isn't a feather. It's a slat from a rowing boat.",
	44: "Fire pots. No aim, no range, and they burn your own sails if the wind turns. The wind is ALWAYS going to turn. Amateurs.",
	45: "Your bell bounced off it. I heard it. I felt sorry for the bell.",
	46: "I'm going to swim in the swell. The Keeper says I'm not. We'll see who's asleep first.",
	47: "Mist is only water that hasn't decided. A lamp helps it decide.",
	48: "I ground those lenses nine times. The tenth time I only pretended, and it came out perfect. Don't tell the Keeper.",
	49: "No wind. No wind at all. I hate it. I've been blowing on the dial.",
	50: "It has the wing of my old school's roof on it. I recognise the repair. It's a bad repair. It's mine.",
	51: "My kite could make Stormhead from here with the wind behind it. Getting back is the part I'm still working on. Take the boat.",
	52: "I tried counting the crabs from up the tree. I got to four hundred and then one of them waved.",
	53: "Something swam under my raft and it took eleven seconds to finish going past. I counted. I had nothing else to do except scream.",
	54: "I've built a thing that puts out fires. I had to start eleven fires to be sure.",
	55: "Two panes out of the lamp room. I'd have caught them if I'd known. I'd have caught ONE.",
	56: "Whatever you do, don't let it hold your hand. I'm joking. I'm not joking.",
	57: "I'm not flying today. Let the record show that I, Rook, looked at the sky and stayed on the ground.",
	58: "I've tightened everything that turns and oiled everything that squeaks. If it still falls off, it wanted to.",
	59: "The Keeper told me about Stormhead last night. All of it. I've been hitting this bracket ever since. It's a very flat bracket now.",
	60: "If that thing has a lamp in it, it has a mounting. If it has a mounting, it has bolts. I'm bringing the big spanner.",
	61: "That's my UNCLE! He went out for a loaf when I was four! I ran at him and he said, 'You've grown,' and let me try the helmet on. I couldn't lift my head for ten minutes. I want one.",
	62: "The Tide Engine! It drinks the sea and spits it at people! It was a pump for the bilges until I gave it a face. Everything's better with a face.",
	63: "Uncle Pell says there's a street down there with a shop in it. I've given him a list. He's good with lists. Not with coming back, but good with lists.",
	64: "I hit one of those black crystals with a file and the FILE broke. That was my good file. It's personal now.",
	65: "If I'd made that bell I'd be proud, and then I'd go and hide under something.",
	66: "An empty suit that walks. I took one apart in my head all night. There's nothing in there to take out.",
	67: "Ramming things is not engineering. It's just being heavy with a plan.",
	68: "It hums an A, near enough. I tuned all my hammers to it. Now when I'm working I sound like a very slow church.",
	69: "Five little wings of old sail and not one of them is stitched straight. I could fix them. They won't hold still.",
	70: "My raft floated off by itself in the night. It'll be back. It likes me.",
	71: "I've put springs under everything that can be hit. If I've got it right they'll wobble. If I've got it wrong they'll bounce.",
	72: "She MENDS them. While we're still breaking them! It's the rudest thing I've ever seen, and I want to know how she does it.",
	73: "The Keeper let me hold the lens while he cut. I didn't breathe for a quarter of an hour. I'm told that's too long.",
	74: "I found one of their fire pots that hadn't gone off, and I've made it into a kettle. It's a bit keen.",
	75: "I've always wanted to build something with legs that long. Seeing one, I'm less sure. Where would you even put the oil?",
	76: "Pell came up white as a sheet this morning, and on Pell that's a lot of sheet. I made him tea in the kettle. He's all right now. Bit singed.",
	77: "I can see the whole street from the tree! There's my shop! It's got a sign with a spanner on it. Somebody down there was one of me.",
	78: "Everything's wound, everything's oiled, and I've painted a smile on the mortar. It's ready. I'm ready. I've been sick, but I'm ready.",
	79: "He made the first lamp, didn't he? With no book, and nobody to ask. I'd have liked to hold the spanner for him.",
	80: "Don't break him. All right? You can break everything else I ever made. Don't break him.",
}

func _rook_talks() -> void:
	var v := hud.dialog("Rook", 620)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	v.add_child(h)
	h.add_child(UI.sprite_rect("engineer", Vector2(130, 190)))
	var l := UI.ink("\"%s\"" % (Says.ROOK.get(int(G.state.day), ROOK_SAYS.get(int(G.state.day), ROOK_SAYS[58])) if not LongWatch.on(int(G.state.day)) else LongWatch.says(LongWatch.ROOK, int(G.state.day))), 21)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	var btns: Array = [UI.button("Good day", func(): hud.close(v), true, 160)]
	if G.zone_open(10):
		btns.push_front(UI.button("Her bench", func(): hud.close(v); open_bench()))
	hud.button_row(v, btns)

func _refresh_engineer() -> void:
	var d := int(G.state.day)
	var here := d >= 41 and dir.phase == "day"
	if here and engineer == null:
		engineer = _prop("engineer", Vector3.ZERO, G.SPRITE_H.engineer, 0.8)
	if engineer:
		engineer.visible = here
		var at := MapData.BENCH + Vector3(0.35, 0, 1.25) if G.zone_open(10) else Vector3(-1.4, MapData.PLATEAU, 2.2)
		at.y = world.ground_y(at.x, at.z) if G.zone_open(10) else at.y
		engineer.position = at
		engineer.pose = "work" if G.zone_open(10) else ""
	if G.zone_open(10) and bench == null:
		bench = ModelLib.make("bench")
		bench.position = Vector3(MapData.BENCH.x, world.ground_y(MapData.BENCH.x, MapData.BENCH.z), MapData.BENCH.z)
		world.units.add_child(bench)
		ModelLib.set_all(bench, "rim", 0.45)
		_keep_playing(bench)
		world.set_light("bench", bench.position + Vector3(0.7, 1.5, 0.9), 4.5, 2.2, Color(1.0, 0.76, 0.47))
	if not G.state.woken.is_empty() and awake == null:
		awake = ModelLib.make("awake")
		awake.position = world.stones.position + Vector3(0, 1.35, 0)
		world.units.add_child(awake)
		_keep_playing(awake)

func _keep_playing(n: Node3D) -> void:
	for ap in n.find_children("*", "AnimationPlayer", true, false):
		if ap.has_animation("idle"):
			ap.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
			ap.play("idle")

# ---------- Pell, the diver ----------
const PELL_SAYS := {
	61: "Morning. Pell. I walk about on the bottom of the sea. Somebody has to. I came up for a sandwich in that fog of yours last night, and there was a bridge over my head that I'd never seen before.",
	62: "There's a town under there. Streets, steps, a well, which is a funny thing to have now. I walked in through a front door and wiped my feet. You do, don't you.",
	63: "I've a spare helmet that'd fit the lass. It's heavy till you're under and then it's nothing. Send her down in the bell with me. Tell her not to run. You can't, but they always try.",
	64: "The clear ones grow where the lamps used to be. The black ones grow where they went out. I've not told anybody that before. It didn't seem to help.",
	65: "It's hung in a tower at the end of the high street. Nobody's pulling the rope. I looked. I didn't look for long.",
	66: "We'd eight suits on the old crew, and we handed back eight. I know what I saw. I'd know my own patching anywhere.",
	67: "Fire on the top of the water looks lovely from underneath. Like a sunset with legs. That letter? From the wife. No, no. Just the tide in my eyes.",
	68: "You can hear your stone from the bottom, you know. All the little fish have turned to face it.",
	69: "I don't hold with birds. Nothing should be up there. That's just my view.",
	70: "King tide. I'll be going down in the big boots. If I'm not up by supper, start without me. If I'm not up by breakfast, eat mine.",
	71: "Slow, isn't it, all this? You break them, they come back. That's the sea. She does the same to rocks, and she's winning.",
	72: "Ah. Her. I always leave her half my sandwich, on the last step by the church. It's gone when I come back. I'll not hear a word against her. But stop her first.",
	73: "Dark don't bother me. It's all dark, once you're down past the kelp. You just walk with your hands out and you're polite to whatever you touch.",
	74: "Four ships went over my head this morning, going like the clappers. It wasn't us they were looking at.",
	75: "That's the gate I go in by, that is. I'd just oiled the hinges.",
	76: "I give him a wipe down on Tuesdays. Get the weed off his face. This morning there was no face. There was no him. There were wet footprints. Everything's wet down there. These were wetter.",
	77: "First time I've ever seen it dry. It's smaller, isn't it? You could shout from one end to the other. You could shout, 'Tea's ready.'",
	78: "I've been down in worse. No, I tell a lie. But I've been down in nearly this, and I came up.",
	79: "There's names cut in the plinth, all the way round. Every soul in the town. And his at the bottom, very small, like he was sorry.",
	80: "He's got the kindest face, once the weed's off it. You tell the lass to have a flame ready. I've a feeling that's all he's ever wanted.",
}
const PELL_AT := Vector3(11.8, 1.12, 1.9)       # on the dock by day

func _refresh_diver() -> void:
	var here := int(G.state.day) >= 61 and dir.phase == "day"
	if here and diver == null:
		diver = _prop("diver", PELL_AT, G.SPRITE_H.diver, 0.8)
	if diver:
		diver.visible = here

func _pell_talks() -> void:
	diver.play_once("cheer")
	var v := hud.dialog("Pell", 620)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	v.add_child(h)
	h.add_child(UI.sprite_rect("diver", Vector2(130, 190)))
	var l := UI.ink("\"%s\"" % (Says.PELL.get(int(G.state.day), PELL_SAYS.get(int(G.state.day), PELL_SAYS[71])) if not LongWatch.on(int(G.state.day)) else LongWatch.says(LongWatch.PELL, int(G.state.day))), 21)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	hud.button_row(v, [UI.button("Good day", func(): hud.close(v), true, 160)])

func open_bench() -> void:
	Bench.open(self)

func open_stones() -> void:
	Bench.open_stones(self)

func _navigator_talks() -> void:
	var d := int(G.state.day)
	var v := hud.dialog("The Navigator", 620)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	v.add_child(h)
	h.add_child(UI.sprite_rect("navigator", Vector2(130, 190)))
	var says: String = Says.NAVIGATOR.get(d, NAV_SAYS.get(d, NAV_SAYS[35])) if not LongWatch.on(d) else LongWatch.says(LongWatch.NAVIGATOR, d)
	if not bool(G.state.get("hut", false)):
		says += "\n\nBuild me four walls and a roof on that ledge behind the dock, and I'll draw you a way through the Skerries that a boat can sail twice in a day."
	var l := UI.ink("\"%s\"" % says, 21)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	var btns: Array = [UI.button("Good day", func(): hud.close(v), true, 160)]
	if not bool(G.state.get("hut", false)):
		btns.push_front(UI.button("Buildings", func(): hud.close(v); open_buildings()))
	hud.button_row(v, btns)

# ---------- road graph for walking characters ----------
# Every dry lane point, joined along the lanes and wherever lanes meet.
func _build_road_graph() -> void:
	var idx_of := {}
	for k in world.lanes:
		var l: Dictionary = world.lanes[k]
		if l.sea or l.rule == "low":
			continue
		var prev := -1
		var pts: PackedVector3Array = l.pts
		for j in pts.size():
			var p := pts[j]
			var key := Vector2i(roundi(p.x / 0.45), roundi(p.z / 0.45))
			var i := -1
			if idx_of.has(key):
				i = idx_of[key]
			else:
				i = road_pts.size()
				road_pts.append(p)
				road_adj.append([])
				idx_of[key] = i
			if prev >= 0 and prev != i:
				road_adj[prev].append(i)
				road_adj[i].append(prev)
			prev = i
	# the plaza, the dock steps and the homes: open ground on the plateau, joined to the nearest points
	var extra := [KEEPER_HOME, STATION, POOL, MapData.DOOR, Vector3(4.6, MapData.PLATEAU, 1.4),
		Vector3(5.1, MapData.PLATEAU, 1.4), Vector3(7.4, 2.22, 1.45), Vector3(9.0, 2.22, 1.45), Vector3(10.35, 1.12, 1.4), DOCK, GIRL_HOME]
	var chain := -1
	for e in extra:
		var i := road_pts.size()
		road_pts.append(e)
		road_adj.append([])
		if chain >= 4 and e != GIRL_HOME:
			road_adj[chain].append(i)
			road_adj[i].append(chain)
		chain = i
	# she waits on the ledge, between the two flights of steps
	for back in [4, 5]:
		road_adj[road_pts.size() - 1].append(road_pts.size() - back)
		road_adj[road_pts.size() - back].append(road_pts.size() - 1)
	for a in road_pts.size():
		for b in range(a + 1, road_pts.size()):
			var pa := road_pts[a]
			var pb := road_pts[b]
			var near := 0.9
			if pa.y >= MapData.PLATEAU - 0.05 and pb.y >= MapData.PLATEAU - 0.05:
				near = 3.2
			if pa.distance_to(pb) < near and not b in road_adj[a]:
				road_adj[a].append(b)
				road_adj[b].append(a)

func _nearest_road(p: Vector3) -> int:
	var best := 0
	var bd := INF
	for i in road_pts.size():
		var d := road_pts[i].distance_squared_to(p)
		if d < bd:
			bd = d
			best = i
	return best

func road_route(a: Vector3, b: Vector3) -> PackedVector3Array:
	var s := _nearest_road(a)
	var g := _nearest_road(b)
	var prev := {s: -1}
	var q := [s]
	while not q.is_empty():
		var u: int = q.pop_front()
		if u == g:
			break
		for v in road_adj[u]:
			if not prev.has(v):
				prev[v] = u
				q.append(v)
	var out := PackedVector3Array()
	out.append(a)
	var chain: Array = []
	var c := g
	while c != -1 and prev.has(c):
		chain.push_front(c)
		c = prev[c]
	for i in chain:
		out.append(road_pts[i])
	out.append(b)
	return out

# ---------- day ----------
var steps: FirstSteps            # the first two days only
func start_day(fresh: bool) -> void:
	busy = false
	dir.phase = "day"
	hud.set_night(false)
	_weather()
	world.set_daylight(0.0, 0.0)
	var d := int(G.state.day)
	world.set_tide(World.LOW_TIDE if Director.dusk_low(d) else World.HIGH_TIDE, true)
	_snow(home_snow())
	_refresh_lying()
	G.state.light = int(G.state.light_max) + (Harbour.WREATH if str(G.state.get("flower", "")) == "door" else 0)
	_spawn_wild()
	_refresh_navigator()
	_refresh_engineer()
	_refresh_diver()
	_refresh_pim()
	thanks.refresh()
	trader.dawn()
	flotsam.dawn()
	_update_actions()
	hud.refresh()
	hud.refresh_tide()
	hud.refresh_preview()
	_update_pads()
	if fresh:
		await _day_events()
		if Folk.news(d) != "":
			hud.toast(Folk.news(d))
	# a game begun when the story scenes could not be seen: say where they are, once
	if not G.state.unlock_seen.has("told_tip"):
		G.state.unlock_seen["told_tip"] = true
		if d > 1:
			hud.toast("The story scenes can be seen now. To see the ones you missed: Menu, The Story So Far.")
			hud.toast("There is a page for every fish you catch now, too. Journal, Pets & Fish.")
	if not G.state.unlock_seen.has("places_tip"):
		G.state.unlock_seen["places_tip"] = true
		if d > 2:
			hud.toast("Every island has a hidden place now, sights to draw, and things only the seal can reach. The islands you know have them too.")
	dir.lantern_epoch += 1
	if FirstSteps.wanted():
		if steps == null or not is_instance_valid(steps):
			steps = FirstSteps.new()
			add_child(steps)
			steps.setup(self)
		steps.said = ""
	if G.is_boss(d):
		hud.set_hint(str(Nights.boss(d).hint))
	else:
		hud.set_hint("")

# the first days of chapter 5: it snows on the lighthouse, for the first time anybody can remember
var snowfall: CPUParticles3D
static func home_snow(d := int(G.state.day)) -> float:
	if LongWatch.on(d):
		return 0.58 if Nights.has(d, "snow") else 0.0
	return {81: 0.50, 82: 0.62, 83: 0.62, 84: 0.55}.get(d, 0.0)

# the mornings take turns: two tunes in chapter 1, and one more with every chapter until there are five
static func home_music(d: int) -> String:
	var k := (d - 1) % mini(G.chapter(d) + 1, 5)
	return "day" if k == 0 else "day%d" % (k + 1)

# chapter 2 has music of its own for the night, after that every two chapters have, and so has the serpent
static func night_music(d: int) -> String:
	if d == 100:
		return "serpent"
	if LongWatch.on(d):
		return "boss" + ["3", "2", ""][(d / 4) % 3] if G.is_boss(d) else "night" + ["3", "2", "4", ""][d % 4]
	return ("boss" if G.is_boss(d) else "night") + ("3" if d > 80 else "2" if d > 40 else "4" if d > 20 and not G.is_boss(d) else "")

# fair, grey, wet or misty: how the day is until dusk
func _weather() -> void:
	dir.sky.day(Weather.today())

func _snow(k: float) -> void:
	Looks.dress_home()
	Weather.tell("g_snow", k)
	if k > 0.0 and snowfall == null:
		snowfall = NightSky.snowfall(420)
		snowfall.emission_box_extents = Vector3(34, 1.0, 26)
		world.add_child(snowfall)
	elif k <= 0.0 and snowfall:
		snowfall.queue_free()
		snowfall = null

const BOX_CARD := ["The Glass Box", "I keep a box of things that are made of sea glass, and they only last a night. Chimneys for the road lanterns. Clear oil. A powder that goes in with the shot.\n\nYou will find it on the page before the night begins. Take what we need out of it and it is paid for in sea glass when the lamps are lit. It is no good to anybody in a drawer.", "keeper_point"]
const WORD_CARD := ["Word Gets About", "They talk, down there. Last night cost us next to nothing, and now there are more of them, and they are coming better prepared. It will go on like that for as long as it is easy, a little tougher every time.\n\nThey leave better salvage behind, too. And as soon as a night hurts, they stop bothering. What tonight's lot have heard is on the page before the night.", "keeper_point"]
const DARES_CARD := ["Dark Lanterns", "There are two old lanterns in the cellar that burn violet, and I have never liked them. Hang one out by the door before a night, and more trouble comes. But it brings its sea glass with it.\n\nYou will find two of them on the page before the night begins, each with a dare of its own. Take one, or both, or neither. Nobody will think the less of you. I would not.", "keeper_point"]
const FLARE_CARDS := {
	"star": ["The Star Shell", "There was a second box behind the first. Star shells. They come down slowly on a little parachute, and light up half the road for twelve seconds.\n\nNothing can hide in that light, mist burns off in it, and everything you have hits twice as hard there. (Half as hard again on the great ones.) They come out of the same stock as the red ones. Press {flare} for a flare, and {flare} again to change what is in it.", "keeper_point"],
	"moon": ["The Moon Flare", "The Navigator has found a tin of something pale in the bottom of her boat, and will not say whose it was. It burns cold and blue, and whatever sees it stops where it is, with its mouth open, for ten seconds. What flies comes down to have a look. The great ones only slow down.\n\nIt does them no harm at all. What you do with the ten seconds is up to you. Press {flare} until it is the one you want.", "navigator"],
}
# the same in a line each, for somebody who comes back with an older save and would have to close a card for every one of them:
# [the day it came, picture, name, what it is]
const SINCE := {
	"dares": [9, "keeper_point", "Dark Lanterns", "Two on the page before most nights, each with a dare. The night is harder, and pays for it."],
	"flare_star": [17, "ware_shell", "Star Shells", "Press {flare} until it says so. Nothing can hide in their light, and everything you have hits twice as hard there."],
	"glass_box": [23, "ware_glass", "The Glass Box", "On the page before the night: things made of sea glass that are only good for that night."],
	"flare_moon": [36, "ware_shell", "Moon Flares", "Press {flare} until it says so. Whatever sees one stands still for ten seconds, and what flies comes down to look."],
	"tune_fourth": [81, "engineer", "Another Turn", "Every masterwork can be tuned once more, for brass and a little sea glass."],
	"tune_fifth": [101, "engineer", "And Another", "And once more again. Click a masterwork, or go to Rook's bench."],
}
func _since() -> void:
	var late: Array = SINCE.keys().filter(func(k): return int(G.state.day) > int(SINCE[k][0]) and not G.state.unlock_seen.has(k))
	if late.size() < 2:
		return
	var v := hud.dialog("While You Were Away", 760)
	for k in late:
		G.state.unlock_seen[k] = true
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 16)
		h.add_child(UI.sprite_rect(SINCE[k][1], Vector2(76, 66)))
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.ink(SINCE[k][2], 21, "AlegreyaSans-Bold"))
		c.add_child(UI.ink(Keys.say(SINCE[k][3]), 18))
		h.add_child(c)
		v.add_child(h)
	var done := [false]
	hud.button_row(v, [UI.button("Good", func(): hud.close(v); done[0] = true, true, 160)])
	while not done[0]:
		await get_tree().process_frame

func _day_events() -> void:
	var d := int(G.state.day)
	busy = true
	var opening := "chapter%d" % G.chapter(d) if not LongWatch.on(d) else "watch"
	if d > 1 and (d % G.CHAPTER_DAYS == 1 or d == LongWatch.FROM) and not G.state.unlock_seen.has(opening):
		G.state.unlock_seen[opening] = true
		var told := [false]
		play_cutscene.emit(opening, func(): told[0] = true)
		while not told[0]:
			await get_tree().process_frame
	if LongWatch.on(d) and Folk.everybody() and not bool(G.state.get("supper", false)):
		var sat := [false]
		play_cutscene.emit("table", func(): sat[0] = true)
		while not sat[0]:
			await get_tree().process_frame
		G.state.supper = true
		G.state.light_max = G.light_full()
		G.state.light = int(G.state.light_max)
		G.changed.emit()
		await _scene_card("The Long Table", "long_table", "They have all gone home, and each of them has left a lamp in the window on the stairs.\n\nThe light holds %d more Light, for good. It is not brighter. There is only more of it." % Folk.SUPPER)
	for z in G.ZONE_REVEAL_DAY:
		if int(G.ZONE_REVEAL_DAY[z]) == d and not G.zone_open(z):
			await reveal(z)
	await get_tree().create_timer(0.3).timeout
	for k in G.TOWERS:
		if int(G.TOWERS[k].unlock) == d and d > 1 and not G.state.unlock_seen.has(k):
			G.state.unlock_seen[k] = true
			await _unlock_card([k], true)
	await _catch_up()
	await _since()
	var foes: Array = G.ENEMY_UNLOCK.keys().filter(func(k): return int(G.ENEMY_UNLOCK[k]) == d and d > 1 and not G.is_calm(d) and not G.state.unlock_seen.has("e_" + k))
	if not foes.is_empty():
		for k in foes:
			G.state.unlock_seen["e_" + k] = true
		await _unlock_card(foes, false)
	if d == 1 and not G.state.unlock_seen.has("welcome"):
		G.state.unlock_seen["welcome"] = true
		await _info_card("The Lighthouse", "The Keeper builds the defences. Click a glowing pad to choose one, and he will walk out and build it. Check the gold ring: it shows how far a defence on that pad would reach. Put your first ones where they cover the road.\n\nWhen you are ready, press Light the Lamps. Creatures will come up the road at night. Each one that reaches the lighthouse drains its Light.", "keeper_point")
	if d == 3 and not G.state.unlock_seen.has("flats"):
		G.state.unlock_seen["flats"] = true
		await _scene_card("Read the Tide", "tides", "The Tidal Flats are open. At LOW tide the mud beside the causeway dries out, and crabs cut straight across it and climb onto the road at the foot of the ridge.\n\nThe tide turns at midnight, before the last wave. Check The Tide panel and build where the next tide will send them.")
	if d == 5 and not G.state.unlock_seen.has("dock"):
		G.state.unlock_seen["dock"] = true
		await _scene_card("The East Sea", "dusk_sea", "The East Sea is open. At HIGH tide creatures swim in from the east, climb the dock and come up the steps to the lighthouse door.\n\nSo now every night has two lanes: the South Road, and whichever side the tide opens. At midnight the tide turns and the side lane swaps.")
	if d == 10 and not G.state.unlock_seen.has("west"):
		G.state.unlock_seen["west"] = true
		await _scene_card("The West Causeway", "progression", "The fog has lifted from the west. A second road runs in from the west islet, past the great round platform, to the lighthouse. It is open every night from now on.\n\nThe round platform takes any defence. From day 14, lantern moths fly in over the clouds from the north-west.")
	if d == 22 and not G.state.unlock_seen.has("skerries"):
		G.state.unlock_seen["skerries"] = true
		await _scene_card("The Skerries", "skerries", "The rocks to the south-east are clear of fog, and the Keeper has built five new pads on them.\n\nThe raiders come this way. Landing boats row in to the beach below the South Road and put raiders ashore. Bigger ships will come up the channel between the rocks, drop anchor and fire on the island. They never land, so only what stands near the water can reach them.")
	if d == 41 and not G.state.unlock_seen.has("engineer"):
		G.state.unlock_seen["engineer"] = true
		await _info_card("The Engineer", "Something orange came down in the Keeper's cabbages at first light: a kite, with a young woman under it. Her name is Rook. She builds things, she says, and mostly they work, and she has never seen a lighthouse this close.\n\nShe means to stay. Click her to hear what she thinks of tonight. Once she has somewhere to put a bench, she can build you inventions.", "engineer")
	if d == 42 and not G.state.unlock_seen.has("golden"):
		G.state.unlock_seen["golden"] = true
		await _scene_card("The Golden Tree", "golden_tree", "The west wind has blown the cloud off an island nobody knew was there: a golden tree, a ring of old stones, and a road down to the West Causeway. Creatures will come over it every night from now on. There are five new places to build.\n\nRook has set up her bench under the tree. Every few days she has two ideas for an invention, and you can afford one of them. At the standing stones, a relic can be woken with sea glass, and does more from then on.")
	if d == 46 and not G.state.unlock_seen.has("swell"):
		G.state.unlock_seen["swell"] = true
		await _scene_card("The Swell", "tides", "The wind has pushed deep water up the west side of the island. Things that swim can come in that way now, under the West Causeway's south side, and climb the ridge below the lighthouse. It is open at every tide.\n\nThe pad out in the water there was made for watching it.")
	if d == 61 and not G.state.unlock_seen.has("diver"):
		G.state.unlock_seen["diver"] = true
		await _info_card("The Diver", "A brass helmet came up beside the dock this morning with a large man inside it. He took it off, said good morning, and asked if there was any chance of a cup of tea.\n\nHis name is Pell. He is married to an aunt of Rook's, as it turns out, and he has been meaning to write. He has walked along the bottom of every bay on this coast, and he has found something to the north that he would like somebody else to look at. Click him to hear what he thinks of tonight.", "diver")
	if d == 62 and not G.state.unlock_seen.has("north"):
		G.state.unlock_seen["north"] = true
		await _scene_card("The North", "north_arch", "The last of the cloud has lifted, and the old bridge goes somewhere after all: up a stair to a broken arch, with crystals growing out of the rock beside it. It is all that is left above the water of a town nobody remembers.\n\nCreatures will come down the North Road every night from now on, and it ends right behind the lighthouse. There are five new places to build. The small crystals can be picked every day for sea glass.")
	if d == 66 and not G.state.unlock_seen.has("lh4"):
		G.state.unlock_seen["lh4"] = true
		await _info_card("The Keepers' Lamp", Keys.say("The Keeper has ground a new lens out of clear northern crystal. It is the kind they used to make here, and it turns as lightly as a door.\n\nBuild it (Buildings) for a stronger beam and more Light. And from then on you can take hold of the beam yourself at night, for a few seconds at a time, and point it wherever you like. Press {beam}, or the Beam button."), "lighthouse_4")
	if d == 75 and not G.state.unlock_seen.has("deepway"):
		G.state.unlock_seen["deepway"] = true
		await _scene_card("The Deep Way", "north_night", "Some of what lived in the town has legs long enough to walk on the bottom with its back in the air. It wades round from the north by the west side, and climbs onto the West Causeway beside the great round platform.\n\nEverything that can reach that water will be needed. A Watchtower can hit something that tall as if it were flying.")
	if not Dares.offers(d).is_empty() and not G.state.unlock_seen.has("dares"):
		G.state.unlock_seen["dares"] = true
		await _info_card(DARES_CARD[0], DARES_CARD[1], DARES_CARD[2])
	for k in FLARE_CARDS:
		if d >= int(Director.FLARES[k].from) and not G.state.unlock_seen.has("flare_" + k):
			G.state.unlock_seen["flare_" + k] = true
			await _info_card(FLARE_CARDS[k][0], Keys.say(FLARE_CARDS[k][1]), FLARE_CARDS[k][2])
	if GlassBox.open(d) and not G.state.unlock_seen.has("glass_box"):
		G.state.unlock_seen["glass_box"] = true
		await _info_card(BOX_CARD[0], BOX_CARD[1], BOX_CARD[2])
	if G.word(d) > 0 and not G.is_calm(d) and not G.state.unlock_seen.has("word"):
		G.state.unlock_seen["word"] = true
		await _info_card(WORD_CARD[0], WORD_CARD[1], WORD_CARD[2])
	if d == G.AIM_DAY and not G.state.unlock_seen.has("aims"):
		G.state.unlock_seen["aims"] = true
		await _info_card("Taking Aim", "The Keeper will tell each defence what to go for, if you ask him. Click a Harpoon, a Beacon Lamp or a Watchtower and press \"Aims at\" to change it: whatever is nearest the door, the toughest, or the weakest.\n\nNearest the door is safe. The toughest is for when one of them worries you.", "keeper_point")
	if d == G.TUNE_DAY and not G.state.unlock_seen.has("tune"):
		G.state.unlock_seen["tune"] = true
		await _info_card("Rook's Spanner", "Rook has been up every defence on the island with a spanner between her teeth. She says she can make a masterwork hit harder: 8% each time, three times over, and all it costs is brass.\n\nClick a masterwork and choose Tune.", "engineer")
	var turn := {4: "fourth", 5: "fifth"}.get(G.tune_most(), "") as String
	if turn != "" and not G.state.unlock_seen.has("tune_" + turn):
		G.state.unlock_seen["tune_" + turn] = true
		await _info_card("Another Turn", "Rook has found one more turn in every masterwork. They can be tuned a %s time now, for brass and a little sea glass.\n\nClick a masterwork, or go to her bench and let her do the rounds." % turn, "engineer")
	if d >= G.MASTER_DAY and not G.state.unlock_seen.has("master"):
		G.state.unlock_seen["master"] = true
		await _info_card("Masterworks", "The Keeper has not been to bed. Something big is on its way, he says, and he has been through all his old drawings.\n\nA defence at its highest level can now be made a masterwork. There are two ways to do it for each kind, and you choose one. It costs brass and sea glass.\n\nClick a finished defence to see its two choices.", "harpoon_3")
	if d == 3 and not G.state.unlock_seen.has("station"):
		G.state.unlock_seen["station"] = true
		await _info_card("Pet Station", "The girl says the wild creatures of the outer rocks could be befriended. Build a Pet Station by the lighthouse to give them a home.", "shed_1")
	if d == 8 and not G.state.unlock_seen.has("pool"):
		G.state.unlock_seen["pool"] = true
		await _info_card("Tide Pool", "Glowing fish have been seen off the pier. Dig a Tide Pool and anything you hook can live there.", "prop_tidepool")
	if d == 15 and not G.state.unlock_seen.has("lh2"):
		G.state.unlock_seen["lh2"] = true
		await _info_card("A Brighter Lamp", "The Keeper has worked out how to rebuild the lamp room. Upgrade the lighthouse for a stronger, longer beam and more Light.", "lighthouse_2")
	if d == 30 and not G.state.unlock_seen.has("navigator"):
		G.state.unlock_seen["navigator"] = true
		await _info_card("The Navigator", "A woman in a teal coat has rowed in with the dawn, with a coil of rope over one shoulder and a tube of charts under her arm. She says every line she draws has been bending towards this rock, and she would like to know why.\n\nBuild her a hut (Buildings) and the boat can go out twice a day. Click her to hear what she thinks of tonight.", "navigator")
	if d == 28 and not G.state.unlock_seen.has("lh3"):
		G.state.unlock_seen["lh3"] = true
		await _info_card("The Storm Gallery", "There is enough brass and glass about to build the lighthouse up again: a gallery round the lamp, and a second set of lenses behind the first. A stronger, longer beam, and more Light.", "lighthouse_3")
	for k in Harbour.YARDS:
		if d == int(Harbour.YARDS[k].day) and not G.state.unlock_seen.has(k):
			G.state.unlock_seen[k] = true
			await _scene_card(Harbour.YARDS[k].name, {"greenhouse": "glasshouse", "tackleshop": "tackle_shop", "divingrig": "diving_platform", "lensworks": "lens_works"}[k], Harbour.YARDS[k].card)
	if d == 81 and not G.state.unlock_seen.has("quarters"):
		G.state.unlock_seen["quarters"] = true
		await _scene_card("Four Quarters", "winter_station", "The First Keeper's lamp has shown the island something it had not seen before: there are places out past the edge of every chart, and something has been to all of them already.\n\nFrom now on there is somebody important in the water every fourth night. The Navigator says each of them came from one of the new islands, and that the people who lived there may have written down what to do.")
	if d == 101 and bool(G.state.get("ally", false)) and not G.state.unlock_seen.has("ally"):
		G.state.unlock_seen["ally"] = true
		await _scene_card("She Stayed", "serpent_free", Keys.say("She was still there in the morning, beside the dock, with her lamp lit and the seal asleep on her nose.\n\nOnce every night, from now on, you can call her. Press {ally}, or the Serpent button, and click where she is needed. She will come up on the nearer side of the island and turn her light on whatever is there."))
	if d == 117 and not G.state.unlock_seen.has("west_light"):
		G.state.unlock_seen["west_light"] = true
		await _scene_card("The Light That Does Not Flicker", "false_far", "You can see it from the kitchen now. White, with two red bands, and a gallery, and a lamp. There is no rock under it.\n\nThe Keeper has been round the house and turned all the pictures of lighthouses to the wall.")
	if G.is_calm(d):
		hud.show_banner("A Calm Sea", "Nothing will come tonight. Rest, explore and prepare.", UI.TEAL)
	requests.new_day()
	G.save_point("dawn")
	busy = false
	_update_pads()

func reveal(z: int) -> void:
	G.state.zones.append(z)
	var zname := zone_name(z)
	var old := rig.target_goal
	var old_z := rig.dist_target
	rig.focus(world.zone_center(z), 46.0)
	await get_tree().create_timer(0.9).timeout
	world.reveal_zone(z)
	# what stands on the new ground, and the buttons that go with it
	_refresh_engineer()
	_update_actions()
	Audio.sfx("reveal")
	hud.show_banner(zname.capitalize() if zname.begins_with("the") else zname, "New ground revealed", UI.TEAL, 1.8)
	await get_tree().create_timer(2.8).timeout
	rig.focus(old, old_z)
	_update_pads()
	G.changed.emit()

# a game from before the later defences: all that should have been on the workbench by now, on one page
func _catch_up() -> void:
	var late: Array = Arms.KINDS.filter(func(k): return int(G.TOWERS[k].unlock) < int(G.state.day) and not G.state.unlock_seen.has(k))
	if late.is_empty():
		return
	for k in late:
		G.state.unlock_seen[k] = true
	var v := hud.dialog("The Keeper Has Been Busy", 760)
	v.add_child(UI.ink("There has been hammering in the workshop for a week. This morning he opened both doors and stood beside them with his hands behind his back.", 20))
	var grid := GridContainer.new()
	grid.columns = mini(6, late.size())
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 6)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(grid)
	for k in late:
		var c := VBoxContainer.new()
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.sprite_rect(k + "_1", Vector2(106, 86)))
		var l := UI.label(G.TOWERS[k].name, 16, UI.INK, "AlegreyaSans-Bold")
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(l)
		grid.add_child(c)
	v.add_child(UI.ink("Any of them can go on any pad. Sell what stands there and choose again: by day you get nearly all your brass back. The Journal has a page about each of them, under Defences.", 20))
	var done := [false]
	hud.button_row(v, [UI.button("Good", func(): hud.close(v); done[0] = true, true, 160)])
	while not done[0]:
		await get_tree().process_frame

# what there is to say about each kind on the morning it is first seen
const FOE_SAYS := {
	"sealserpent": "Swims in under the water. On land it stops beside a defence and freezes it. Lamps hurt it half as much again.",
	"spikemine": "A buoy with a temper. If it gets up beside a defence it bursts, and throws its spikes at the three nearest. Shoot it among its friends.",
	"jestercrab": "Hops out of the way of single shots: harpoons, shells and anchors. Bells, lamps and nets catch it every time.",
	"pursebeast": "Swallows the brass from anything that falls near it. Stop it and it gives all of it back, and more. If it gets to the door it takes some of yours.",
	"pipecroc": "Plays, and everything near it hurries. A Fog Bell or a Tide Engine puts it off its music.",
	"kingfisher": "Clockwork, and very fast. It dives at defences and stuns them. After the third dive it has run down, and anything can hit it.",
	"bellowfish": "Flies low over the road, blowing lanterns out. Anchors and nets thrown near it are blown aside. Shoot it straight, or burn it.",
	"treelobster": "Slow and very tough, with four storms in bottles on its back. When a bottle breaks, lightning strikes the nearest defence. Break them where there is nothing to hit.",
	"drillmole": "Goes under the ground, where nothing can aim at it, and knocks out what it comes up beside. A Fog Bell or a flare brings it up.",
	"waxseal": "Stamps defences shut. A sealed defence does nothing until the seal wears off, or until you click it and the Keeper knocks it off with his hammer.",
	"inkwell": "Spits ink on a defence from a long way off, and it cannot see as far until it dries. A Tide Engine washes it clean.",
	"lacemoth": "Wraps the wounded in lace, which has to come off before they can be hurt again. Lamps burn it off in no time.",
	"wickrat": "Runs up the road putting out every lantern it passes, and keeps the wicks. Stop it, and they all light again.",
	"brollybat": "While its umbrella is up, shots run off it. Lamps and bells do not mind umbrellas, and it cannot keep it up for ever.",
	"whistlebird": "When it whistles, everything runs. Bring it down first.",
	"cloudram": "A sheep made of thunder. Any defence that hits it with something on a wire gets a shock. Lamps and flares do not.",
	"cook": "Never stands still, and sets fire to every defence he passes. Nets and bells stop him.",
	"raiddiver": "Walks in along the bottom, comes up on the beach and gets a hook round a defence. It is no use while he is hauling on it. A bell shakes him off.",
	"stormwing": "Flies high, and dives at your defences. The one it hits is stunned. While it is down low, everything you have can hit it.",
	"saltback": "Very slow, very tough, and nothing stops it: not a bell, not a flare, not a lamp. A net holds it for half the usual time.",
	"mistbuoy": "Carries its own mist. Whatever walks in the mist cannot be aimed at, except by Beacon Lamps, Prism Towers and Fog Bells. Lamps, the lighthouse beam and flares burn the mist away.",
	"ragwing": "Huge and slow. It follows a road from above, and lanterns go out in its shadow. A net brings it down, for a moment.",
	"graveeel": "Swims in under the water, where nothing can aim at it. A bell, a flare or any lamp will find it. On land it glides along just above the ground.",
	"squid": "Comes up beside a defence near the water and holds it shut. The others can shoot it. After a while it lets go and tries another.",
	"urchin": "Rolls into a fast spiked ball when hurt. Hit it early.",
	"bellcrab": "Armoured. Hides in its bell to shrug off big hits. Lamps and the tide burn through armour.",
	"moth": "Flies straight over the sea to the lighthouse. Harpoons and Fog Bells cannot reach it: Beacon Lamps, Storm Watchtowers, Pebble Slings and Big Kettles can.",
	"crab": "Scuttles along the road.",
	"skipper": "Very fast, and faster still in the water. Stun it or net it.",
	"rowboat": "Rows to the beach and puts three raiders ashore. Sink it first and nobody lands. Raiders throw fire at the defences: a burning defence does nothing until it is put out. Click one to send the Keeper: what he puts out stays too wet to burn for a while.",
	"buoy": "Bursts when it dies and hurts everything near it, its friends included. If it reaches a defence it bursts there, and that defence is stunned.",
	"brig": "Drops anchor in the channel and fires on your defences. Every third shot is for the lighthouse. Anchor Mortars do double damage to ships.",
	"ramhead": "Rears up, then runs at a defence and knocks it out. A Fog Bell or a Tide Engine catches it off balance: it falls over, and everything hurts it half as much again until it is up.",
	"glassback": "Lamps and the lighthouse beam slide off it. Use harpoons and mortars. When it breaks, three splinters get up and run on.",
	"suit": "Comes in under the water. The first time it is knocked down it lies there for a few seconds and then gets up again, unless a lamp, a flare or the beam finds it on the ground.",
	"tern": "Small and very fast, and they come five at a time. Flak, Prism Towers and wide nets are the answer.",
	"kelpwife": "Mends everything round her. Send her home first: set your Harpoons to go for the toughest.",
	"strider": "As tall as the lighthouse door is wide, three times over. It wades in by the Deep Way, too big for bells and nets to stop. Every defence can hit it. When it is half beaten, the net under it gives way and four crabs fall out.",
	"stalker": "Walks along the bottom of the sea. Nothing can aim at it until it climbs out, unless a Fog Bell or a flare shows where it is.",
	"wreckback": "Slow and very tough. When it is half broken, four small crabs climb out of the hull."
}

# a new defence, or the creatures that are new this morning: all of them on one page
func _unlock_card(of: Array, tower: bool) -> void:
	var v := hud.dialog("New Defence" if tower else ("A New Enemy" if of.size() == 1 else "New Enemies"), 620 if of.size() == 1 else 700)
	for k: String in of:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 20)
		v.add_child(h)
		var r := UI.sprite_rect(k + ("_1" if tower else "_main"), Vector2(200, 200) if of.size() == 1 else Vector2(150, 140))
		if not tower and not G.ENEMIES[k].has("human"):
			r.material = _corrupt_mat()
		h.add_child(r)
		var tv := VBoxContainer.new()
		tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(tv)
		tv.add_child(UI.ink(G.TOWERS[k].name if tower else G.ENEMIES[k].name, 30 if of.size() == 1 else 26, "Cinzel"))
		tv.add_child(UI.ink(G.TOWERS[k].desc if tower else FOE_SAYS[k], 21 if of.size() == 1 else 20))
		if tower and G.TOWERS[k].has("note"):
			var says := UI.ink("“%s”" % G.TOWERS[k].note, 20)
			says.add_theme_color_override("font_color", Color(0.20, 0.26, 0.40))
			tv.add_child(says)
	var done := [false]
	hud.button_row(v, [UI.button("Understood", func(): hud.close(v); done[0] = true, true, 200)])
	while not done[0]:
		await get_tree().process_frame

func _info_card(title: String, text: String, spr: String) -> void:
	var v := hud.dialog(title, 620)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	v.add_child(h)
	h.add_child(UI.sprite_rect(spr, Vector2(170, 170)))
	var l := UI.ink(text, 21)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	var done := [false]
	hud.button_row(v, [UI.button("Good", func(): hud.close(v); done[0] = true, true, 160)])
	while not done[0]:
		await get_tree().process_frame

func _scene_card(title: String, scene: String, text: String) -> void:
	var v := hud.dialog(title, 720)
	v.add_child(hud.scene_image(scene, 260))
	v.add_child(UI.ink(text, 20))
	var done := [false]
	hud.button_row(v, [UI.button("Understood", func(): hud.close(v); done[0] = true, true, 200)])
	while not done[0]:
		await get_tree().process_frame

func _corrupt_mat() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/ui_corrupt.gdshader")
	return m

func _update_actions() -> void:
	var d := int(G.state.day)
	var list: Array = []
	list.append({"text": "Boat Trip", "icon": "chart", "cb": open_boat, "disabled": bool(G.state.boat_used) or d < 2, "tip": "The fog is too thick to take the boat out. It lifts off the first island tomorrow." if d < 2 else "The girl and the seal sail out to explore or salvage. " + ["Once a day.", "Twice a day, with the Navigator's charts.", "Three times a day, now that she knows the way."][G.trips_per_day() - 1]})
	list.append({"text": "Fishing (%d)" % int(G.state.get("casts", 3)), "icon": "tide", "cb": open_fishing, "disabled": int(G.state.get("casts", 3)) <= 0, "tip": "Cast a line off the pier for brass, sea glass and pets."})
	list.append({"text": "Pets", "icon": "paw", "cb": open_pets, "tip": "Your pets and what they do."})
	list.append({"text": "Journal", "cb": func(): Journal.open(self), "tip": Keys.say("Everything found and learned so far. ({journal})"), "look": Journal.dress, "pad": "view"})
	if trader and trader.here:
		list.append({"text": "Old Wen", "icon": "glass", "cb": trader.open, "tip": "The trader's barge is at the dock today. She sells for sea glass and brass."})
	if G.zone_open(10):
		var w := G.inventions_waiting()
		list.append({"text": "Rook's Bench" + (" (%d)" % w if w > 0 else ""), "icon": "brass", "cb": open_bench, "tip": "The Engineer's inventions: one of two, every few days."})
		list.append({"text": "Stones", "icon": "glass", "cb": open_stones, "tip": "The standing stones: wake a relic with sea glass, and it does more."})
	list.append_array(Harbour.actions(self))
	if d >= 3 or G.state.station:
		list.append({"text": "Buildings", "icon": "brass", "cb": open_buildings, "tip": "Pet Station, Tide Pool and the lighthouse."})
	hud.set_actions(list)
	if G.is_calm(d):
		hud.main_btn.text = "Rest until Morning"
	elif G.is_boss(d):
		hud.main_btn.text = str(Nights.boss(d).button)
	else:
		hud.main_btn.text = "Light the Lamps"

func _update_pads() -> void:
	for p in world.pads:
		var open := G.zone_open(int(p.zone))
		p.node.visible = open
		var free: bool = p.tower == null and not pending.has(int(p.index))
		world.pad_state(int(p.index), 0.9 if open and free and dir.phase != "night" else 0.0,
			1.0 if int(p.index) == selected else (0.55 if int(p.index) == hovered else 0.0))

# ---------- wildlife ----------
func _spawn_wild() -> void:
	for w in wild:
		if is_instance_valid(w.node):
			w.node.queue_free()
	wild.clear()
	# wild creatures on the rocks that can be gathered by day, by zone
	var spots := [
		["wild_spearcrab", Vector3(-4.2, 0, 34.6), 1], ["wild_urchin", Vector3(1.8, 0, 37.1), 1],
		["wild_urchin", Vector3(-7.0, 0, 21.0), 4], ["wild_spearcrab", Vector3(8.4, 0, 27.0), 4],
		["wild_heron", Vector3(-31.0, 0, 1.6), 3], ["wild_urchin", Vector3(-33.8, 0, 4.2), 3],
		["wild_urchin", Vector3(24.9, 0, -2.5), 2], ["wild_spearcrab", Vector3(26.8, 0, -1.6), 2],
		["wild_urchin", Vector3(-37.6, 0, -5.0), 10], ["wild_spearcrab", Vector3(-37.4, 0, -16.6), 10], ["wild_urchin", Vector3(-25.6, 0, -12.6), 10],
		["crystal_bud", Vector3(8.0, 0, -20.4), 9], ["crystal_bud", Vector3(13.6, 0, -18.9), 9], ["crystal_bud", Vector3(-5.8, 0, -20.6), 9],
		["wild_urchin", Vector3(17.6, 0, -24.0), 9], ["wild_spearcrab", Vector3(-6.2, 0, -26.4), 9],
	]
	var rng := RandomNumberGenerator.new()
	rng.seed = int(G.state.day) * 31
	for s in spots:
		if not G.zone_open(int(s[2])):
			continue
		if rng.randf() < 0.3 and s[0] != "crystal_bud":
			continue
		var p: Vector3 = s[1] + Vector3(rng.randf_range(-0.4, 0.4), 0, rng.randf_range(-0.3, 0.3))
		p.y = world.ground_y(p.x, p.z)
		if p.y < world.tide_target + 0.1:
			# over the edge: back to the middle of its rock
			p = s[1]
			p.y = world.ground_y(p.x, p.z)
		var b := _prop(s[0], p, G.SPRITE_H.get(s[0], 0.9), 0.7)
		b.set_flip(rng.randf() < 0.5)
		var spark := Sprite3D.new()
		spark.texture = Fx.soft_tex()
		spark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		spark.modulate = Color(1.0, 0.85, 0.45, 0.8)
		spark.pixel_size = 0.008
		spark.shaded = false
		spark.no_depth_test = true
		spark.position = Vector3(0, b.metres() + 0.35, 0)
		spark.name = "Spark"
		b.add_child(spark)
		wild.append({"node": b, "kind": s[0], "pos": p})

# gulls, butterflies, fish and the rest: only there to be looked at
var day_life: DayLife
func _start_life() -> void:
	life = Life.new()
	world.add_child(life)
	var keep_off: Array[Vector3] = []
	for k in world.lanes:
		for i in range(0, world.lanes[k].pts.size(), 8):
			keep_off.append(world.lanes[k].pts[i])
	for p in world.pads:
		keep_off.append(p.pos)
	life.setup({"kind": "home", "rect": Rect2(-50, -32, 96, 76), "height": world.ground_y, "tide": func(): return world.tide,
		"perches": _bird_spots(), "flowers": [], "avoid": keep_off, "covered": world.clouded, "cam": rig, "seed": int(G.state.day) + 40})

# roofs, flagpoles, lamp posts and the posts of the dock
func _bird_spots() -> Array[Vector3]:
	var spots := [[MapData.LH.x, MapData.LH.z, 2.0], [MapData.COTTAGE.x, MapData.COTTAGE.z, 1.6], [MapData.WORKSHOP.x, MapData.WORKSHOP.z, 1.6],
		[-2.8, -1.4, 0.3], [4.4, -1.6, 0.3], [10.4, 0.25, 0.3], [10.4, 2.55, 0.3], [14.4, 0.25, 0.3], [14.4, 2.55, 0.3]]
	for l in world.lanterns:
		if world.zone_open.get(int(l.zone), false) or int(l.zone) == 0:
			spots.append([l.pos.x, l.pos.z, 0.35])
	return Life.tops(world, spots)

func _gather(w: Dictionary) -> void:
	var r := ""
	match w.kind:
		"wild_spearcrab":
			var b := randi_range(8, 14)
			G.add("brass", b)
			r = "+%d brass (shell scrap)" % b
		"wild_urchin":
			if randf() < 0.35:
				G.add("glass", 1)
				r = "+1 sea glass"
			else:
				G.add("brass", 7)
				r = "+7 brass (spines)"
		"crystal_bud":
			G.add("glass", 2)
			r = "+2 sea glass"
		"wild_heron":
			r = "The heron flaps away, offended."
	fx.puff(w.node.position + Vector3(0, 0.4, 0), Color(1, 0.95, 0.8, 0.8), 8, 0.5)
	fx.text(w.node.position + Vector3(0, 1.4, 0), r.split(" (")[0], UI.GOLD, 20)
	Audio.at(w.node.position).sfx("gather")
	var n: Puppet = w.node
	var tw := create_tween()
	tw.tween_property(n, "scale", Vector3(0.01, 0.01, 0.01), 0.3)
	tw.tween_callback(n.queue_free)
	wild.erase(w)

# ---------- input ----------
func _unhandled_input(e: InputEvent) -> void:
	if busy or hud.has_dialog():
		return
	if e is InputEventMouseMotion and not rig.sliding:
		var h := _pick_pad(e.position)
		if h != hovered:
			hovered = h
			_update_pads()
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_RIGHT and (flare_aim or ally_aim):
		if ally_aim:
			toggle_ally()
		else:
			_flare_off()
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		had_selected = selected
		if dir.phase == "night":
			if ally_aim:
				var to := ground_pick(e.position)
				if to != Vector3.INF:
					ally_aim = false
					hud.set_hint("")
					if dir.call_ally(to):
						hud.show_banner("She Is Coming", "", Color(0.60, 0.98, 0.92), 1.4)
					hud.refresh_night()
				return
			if flare_aim:
				var at := ground_pick(e.position)
				if at != Vector3.INF:
					_flare_off()
					dir.fire_flare(at, flare_kind)
					hud.refresh_night()
				return
			var hot := _pick_pad(e.position)
			if hot >= 0 and _alight(world.pads[hot]):
				_send_keeper(hot)
				return
			if hot >= 0 and _waxed(world.pads[hot]):
				_send_seal(hot)
				return
			var l = _pick_dark_lantern(e.position)
			if l != null:
				_send_girl(l)
				return
			var sh = _pick_shard(e.position)
			if sh != null:
				_send_hammer(sh)
				return
		if dir.phase == "day":
			if trader.hit(e.position):
				trader.open()
				return
			if flotsam.pick(e.position):
				return
			if navigator and navigator.visible and _sprite_rect(navigator.global_position, navigator.metres(), 0.34).has_point(e.position):
				_navigator_talks()
				return
			if pim and pim.visible and _sprite_rect(pim.global_position, pim.metres(), 0.34).has_point(e.position):
				_pim_talks()
				return
			if engineer and engineer.visible and _sprite_rect(engineer.global_position, engineer.metres(), 0.34).has_point(e.position):
				_rook_talks()
				return
			if diver and diver.visible and _sprite_rect(diver.global_position, diver.metres(), 0.36).has_point(e.position):
				_pell_talks()
				return
			# a pad beside one of the harbour buildings comes first: that is what is wanted far more often
			if _pick_pad(e.position) < 0 and Harbour.pick(self, e.position):
				return
			if G.zone_open(10):
				if _sprite_rect(bench.global_position, 2.2, 0.5).has_point(e.position):
					open_bench()
					return
				if _sprite_rect(world.stones.global_position + Vector3(0, 0, 1.6), 2.6, 0.75).has_point(e.position):
					open_stones()
					return
			if _pick_pad(e.position) < 0:
				for b: Puppet in pet_nodes:
					if _sprite_rect(b.global_position, maxf(b.metres(), 0.5), 0.6).has_point(e.position):
						_pet(b, str(b.get_meta("pet")))
						return
				if _sprite_rect(seal.position, seal.pup.metres(), 0.5).has_point(e.position) and (seal.strolling or not seal.walking):
					if seal.walking:
						seal.halt()
					_pet(seal.pup, "seal")
					return
				if (keeper.strolling or not keeper.walking) and _sprite_rect(keeper.position, keeper.pup.metres(), 0.4).has_point(e.position):
					Advice.open(self)
					return
			for w in wild:
				if not is_instance_valid(w.node):
					continue
				var n: Puppet = w.node
				if _sprite_rect(n.global_position, n.metres(), 0.6).has_point(e.position):
					_gather(w)
					return
		var p := _pick_pad(e.position)
		select_pad(p)
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_ESCAPE:
			if ally_aim:
				toggle_ally()
			elif flare_aim:
				_flare_off()
			elif selected >= 0:
				select_pad(-1)
			else:
				open_menu()
		elif Keys.hit(e, "speed") and dir.phase == "night":
			toggle_speed()
		elif Keys.hit(e, "flare") and dir.phase == "night":
			toggle_flare()
		elif Keys.hit(e, "beam") and dir.phase == "night":
			toggle_beam()
		elif Keys.hit(e, "ally") and dir.phase == "night":
			toggle_ally()
		elif Keys.hit(e, "wave") and dir.phase == "night":
			call_wave()
		elif Keys.hit(e, "advice") and dir.phase == "day":
			Advice.open(self)

# a screen rectangle around a sprite standing at a ground point, for clicking on it
func _sprite_rect(at: Vector3, h_m: float, wk: float) -> Rect2:
	if rig.is_position_behind(at):
		return Rect2()
	var foot := rig.unproject_position(at)
	var head := rig.unproject_position(at + Vector3(0, h_m, 0))
	var hh := maxf(foot.y - head.y, 12.0)
	return Rect2(foot - Vector2(hh * wk, hh), Vector2(hh * wk * 2.0, hh + 8.0))

# everything on the map that a click does something with just now, as rectangles on the screen: a controller goes from one to the next
func spots() -> Array:
	var out: Array = []
	for p in world.pads:
		if G.zone_open(int(p.zone)):
			var sc := rig.unproject_position(p.pos)
			var m := rig.unproject_position(p.pos + Vector3(1, 0, 0)).x - sc.x
			out.append(Rect2(sc - Vector2(1.35, 1.0) * m, Vector2(2.7, 2.0) * m))
	if dir.phase == "night":
		for l in dir.dark:
			out.append(_round_about(l.pos + Vector3(0, 0.8, 0), 24.0))
		for s in dir.shards:
			out.append(_round_about(s.pos + Vector3(0, 1.4, 0), 22.0))
	elif dir.phase == "day":
		if trader.here and trader.visible:
			out.append(trader.box())
		for w in flotsam.lying:
			if is_instance_valid(w.node):
				out.append(_round_about(w.node.position + Vector3(0, 0.35, 0), 18.0))
		for n in [navigator, pim, engineer, diver]:
			if n and n.visible:
				out.append(_sprite_rect(n.global_position, n.metres(), 0.34))
		for k in moorings:
			out.append(_sprite_rect((moorings[k] as Node3D).global_position, Harbour.YARDS[k].tall, 0.52))
		if G.zone_open(10) and bench:
			out.append(_sprite_rect(bench.global_position, 2.2, 0.5))
			out.append(_sprite_rect(world.stones.global_position + Vector3(0, 0, 1.6), 2.6, 0.75))
		for b: Puppet in pet_nodes:
			out.append(_sprite_rect(b.global_position, maxf(b.metres(), 0.5), 0.6))
		if seal.strolling or not seal.walking:
			out.append(_sprite_rect(seal.position, seal.pup.metres(), 0.5))
		if keeper.strolling or not keeper.walking:
			out.append(_sprite_rect(keeper.position, keeper.pup.metres(), 0.4))
		for w in wild:
			if is_instance_valid(w.node):
				out.append(_sprite_rect(w.node.global_position, w.node.metres(), 0.6))
	return out.filter(func(r): return r.size.x > 1.0)

# and what a flare, the serpent or the lamp can be pointed at
func spots_to_aim() -> Array:
	return dir.enemies.filter(func(e): return is_instance_valid(e) and not e.dead).map(func(e): return _round_about(e.position, 20.0)).filter(func(r): return r.size.x > 1.0)

func _round_about(at: Vector3, r: float) -> Rect2:
	return Rect2() if rig.is_position_behind(at) else Rect2(rig.unproject_position(at) - Vector2(r, r), Vector2(r, r) * 2.0)

func _pick_pad(screen: Vector2) -> int:
	var best := -1
	var bd := 1.6
	for p in world.pads:
		if not G.zone_open(int(p.zone)):
			continue
		# distance on screen, converted to metres at the pad's distance
		var sc := rig.unproject_position(p.pos)
		var px_per_m := rig.unproject_position(p.pos + Vector3(1, 0, 0)).x - sc.x
		var d := sc.distance_to(screen) / maxf(px_per_m, 1.0)
		var tw = p.tower
		if tw and _sprite_rect(p.pos, tw.pup.metres(), 0.45).has_point(screen):
			d = minf(d, 0.5)
		if d < bd:
			bd = d
			best = int(p.index)
	return best

# somebody took hold of the island and pulled it along: then they did not mean what was under their finger
var had_selected := -1
func _on_slid() -> void:
	if selected != had_selected and not busy and not hud.has_dialog():
		select_pad(had_selected)

func select_pad(i: int) -> void:
	if selected >= 0 and world.pads[selected].tower:
		world.pads[selected].tower.show_range(false)
	selected = i
	if preview_ring:
		preview_ring.queue_free()
		preview_ring = null
	_update_pads()
	if i < 0:
		hud.show_ctx(false)
		return
	Audio.sfx("click")
	var p: Dictionary = world.pads[i]
	if p.tower:
		p.tower.show_range(true)
	_build_ctx(p)

# how far one of these would reach if it stood here
func show_reach(p: Dictionary, k: String) -> void:
	if preview_ring == null:
		preview_ring = fx.range_ring(p.pos, 1.0, Color(1.0, 0.84, 0.5, 0.85))
	preview_ring.radius = float(G.TOWERS[k].range[0])

func _build_ctx(p: Dictionary) -> void:
	hud.clear_ctx()
	var box := hud.ctx_box
	if dir.phase == "night" and dir.dared("hands"):
		box.add_child(UI.title("Hands in Pockets", 24))
		var l := UI.label("That was the dare. Nothing is built, raised or sold until dawn.", 18)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 290
		box.add_child(l)
		hud.show_ctx(true)
		return
	if pending.has(int(p.index)):
		box.add_child(UI.title("Building...", 24))
		box.add_child(UI.label("The Keeper is on his way.", 18))
		hud.show_ctx(true)
		return
	if p.tower == null:
		BuildPanel.fill(self, p, box)
		hud.show_ctx(true)
		return
	var tw: Tower = p.tower
	var info: Dictionary = G.TOWERS[tw.kind]
	var h := HBoxContainer.new()
	h.add_child(UI.sprite_rect(tw.sprite_name(), Vector2(90, 100)))
	var v := VBoxContainer.new()
	v.add_child(UI.title(info.name, 24))
	v.add_child(UI.label("Level %d" % (tw.level + 1) if tw.master == "" else "Masterwork: %s" % _master_info(tw).name, 18, UI.PALE if tw.master == "" else UI.GOLD, "AlegreyaSans-Bold"))
	v.add_child(UI.label(stat_line(tw.kind, tw.level), 16, Color(0.8, 0.86, 0.86)))
	h.add_child(v)
	box.add_child(h)
	var maxl := mini(MAX_LEVEL(), info.cost.size() - 1)
	if tw.level < maxl:
		var nl := tw.level + 1
		box.add_child(UI.label("Upgrade to level %d" % (nl + 1), 18, UI.GOLD, "AlegreyaSans-Bold"))
		box.add_child(UI.label(stat_line(tw.kind, nl), 16, Color(0.8, 0.95, 0.85)))
		var ub := HBoxContainer.new()
		ub.add_child(UI.cost_row({"brass": G.raise_cost(tw.kind, nl)}, 18))
		var b := UI.button("Upgrade", func(): order_upgrade(int(p.index)))
		b.disabled = not G.can_afford({"brass": G.raise_cost(tw.kind, nl)})
		ub.add_child(b)
		box.add_child(ub)
	else:
		_ctx_master(box, tw, int(p.index))
	if tw.kind in G.AIMERS and int(G.state.day) >= G.AIM_DAY:
		var ab := UI.button("Aims at: " + str(G.AIMS[tw.aims]).to_lower(), func(): next_aim(int(p.index)))
		ab.tooltip_text = "What it goes for first. Click to change it."
		box.add_child(ab)
	var refund := _refund(tw)
	var sb := UI.button("Sell (+%d brass)" % refund, func(): sell(int(p.index)))
	box.add_child(sb)
	var close := UI.button("Close", func(): select_pad(-1))
	box.add_child(close)
	hud.show_ctx(true)

# what comes after the last level: the two masterworks to choose between
func _ctx_master(box: VBoxContainer, tw: Tower, pad: int) -> void:
	var grey := Color(0.7, 0.75, 0.75)
	if tw.level < mini(G.MAX_LEVEL_CH1, G.TOWERS[tw.kind].cost.size() - 1):
		box.add_child(UI.label("Level %d unlocks on day %d." % [tw.level + 2, G.LEVEL3_DAY], 16, grey))
		return
	if tw.master != "":
		var dn := UI.label(_master_info(tw).desc, 16, Color(0.8, 0.95, 0.85))
		dn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		dn.custom_minimum_size.x = 290
		box.add_child(dn)
		if int(G.state.day) >= G.TUNE_DAY:
			_ctx_tune(box, tw, pad)
		return
	if int(G.state.day) < G.MASTER_DAY:
		box.add_child(UI.label("Masterworks from day %d." % G.MASTER_DAY, 16, grey))
		return
	box.add_child(UI.label("Make it a masterwork", 18, UI.GOLD, "AlegreyaSans-Bold"))
	for m in G.MASTER[tw.kind]:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override("separation", 0)
		v.add_child(UI.label(m.name, 18, UI.PALE, "AlegreyaSans-Bold"))
		var d := UI.label(m.desc, 15, Color(0.8, 0.86, 0.86))
		d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		d.custom_minimum_size.x = 200
		v.add_child(d)
		row.add_child(v)
		var b := UI.button("Choose", func(): order_master(pad, str(m.id)))
		b.disabled = not G.can_afford(G.MASTER_COST)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(b)
		box.add_child(row)
	box.add_child(UI.cost_row(G.MASTER_COST, 18))

# what comes after that: Rook and her spanner
func _ctx_tune(box: VBoxContainer, tw: Tower, pad: int) -> void:
	var by := roundi(G.TUNE * 100.0)
	var what := "damage"
	if tw.kind == "sing":
		what = "speed for its neighbours"
		by = roundi(G.TUNE * 50.0)
	elif tw.kind == "fixer":
		what = "damage for its neighbours"
		by = roundi(G.TUNE * 40.0)
	elif tw.kind == "crane":
		what = "brass"
	elif tw.kind == "clock":
		what = "time"
	elif tw.kind in ["kelp", "horn"]:
		what = "time and damage"
	if tw.tune > 0:
		box.add_child(UI.label("Tuned %d%s: +%d%% %s" % [tw.tune, " of %d" % G.tune_most() if G.tune_most() < 99 else (" times" if tw.tune > 1 else " time"), by * tw.tune, what], 17, UI.GOLD, "AlegreyaSans-Bold"))
	if tw.tune >= G.tune_most():
		return
	var cost := G.tune_price(tw.tune)
	var l := UI.label("Rook can tune it: %d%% more %s." % [by, what] if tw.tune == 0 else "Rook can tune it again: %d%% more." % by, 16, Color(0.8, 0.95, 0.85))
	box.add_child(l)
	var h := HBoxContainer.new()
	h.add_child(UI.cost_row(cost, 18))
	var b := UI.button("Tune", func(): order_tune(pad))
	b.disabled = not G.can_afford(cost)
	h.add_child(b)
	box.add_child(h)

func next_aim(i: int) -> void:
	var tw: Tower = world.pads[i].tower
	if tw == null:
		return
	var l: Array = G.AIMS.keys()
	tw.set_aims(l[(l.find(tw.aims) + 1) % l.size()])
	Audio.sfx("click")
	_sync_towers()
	select_pad(i)

func order_tune(i: int) -> void:
	var tw: Tower = world.pads[i].tower
	if tw == null or tw.master == "" or tw.tune >= G.tune_most() or not G.spend(G.tune_price(tw.tune)):
		return
	tw.set_tune(tw.tune + 1)
	Audio.at(tw.position).sfx("build")
	_sync_towers()
	select_pad(i)

func _master_info(tw: Tower) -> Dictionary:
	for m in G.MASTER[tw.kind]:
		if m.id == tw.master:
			return m
	return {"name": "", "desc": ""}

func order_master(i: int, m: String) -> void:
	var tw: Tower = world.pads[i].tower
	if tw == null or tw.master != "" or not G.spend(G.MASTER_COST):
		return
	tw.set_master(m)
	keeper.set_pose("keeper_fix", 0.8)
	Audio.at(tw.position).sfx("build")
	_sync_towers()
	select_pad(i)

func MAX_LEVEL() -> int:
	return G.MAX_LEVEL_CH1 - 1 if int(G.state.day) < G.LEVEL3_DAY else (G.MAX_LEVEL_CH1 if int(G.state.day) <= G.CHAPTER_DAYS else 9)

static func stat_line(k: String, l: int) -> String:
	var info: Dictionary = G.TOWERS[k]
	var s := "Range %.1f   " % float(info.range[l])
	if k == "lamp":
		s += "%d dmg/sec" % int(info.dmg[l])
	elif k == "prism":
		s += "%d beams, %d dmg/sec each" % [int(info.beams[l]), int(info.dmg[l])]
	elif k == "net":
		s += "%d dmg, holds %d for %.1fs, every %.1fs" % [int(info.dmg[l]), int(info["catch"][l]), float(info.hold[l]), float(info.rate[l])]
	elif k == "wave":
		s += "%d dmg, pushes %.1fm, every %.1fs" % [int(info.dmg[l]), float(info.push[l]), float(info.rate[l])]
	elif k == "sing":
		s += "defences in reach work %d%% faster" % roundi(float(info.boost[l]) * 100.0)
	elif k in Arms.KINDS:
		s += Arms.stat_line(k, l)
	elif k == "bell":
		s += "%d dmg, stun %.1fs, every %.1fs" % [int(info.dmg[l]), float(info.stun[l]), float(info.rate[l])]
	else:
		s += "%d dmg every %.2fs" % [int(info.dmg[l]), float(info.rate[l])]
	return s

func _refund(tw: Tower) -> int:
	# at what it would cost today: with everything that makes upgrades cheaper, buying and selling again must never pay
	var spent := int(G.TOWERS[tw.kind].cost[0])
	for i in range(1, tw.level + 1):
		spent += G.raise_cost(tw.kind, i)
	if tw.master != "":
		spent += int(G.MASTER_COST.brass)
	for i in tw.tune:
		spent += G.tune_cost(i)
	return int(spent * (0.9 if dir.phase == "day" else 0.6))

func order_build(i: int, k: String) -> void:
	var cost := int(G.TOWERS[k].cost[0])
	if BuildPanel.taken(self, k) or not G.spend({"brass": cost}):
		return
	pending[i] = k
	_sync_towers()
	select_pad(-1)
	_update_pads()
	_queue_job({"type": "build", "pad": i, "kind": k})

func order_upgrade(i: int) -> void:
	var tw: Tower = world.pads[i].tower
	var cost := G.raise_cost(tw.kind, tw.level + 1)
	if not G.spend({"brass": cost}):
		return
	tw.set_level(tw.level + 1)
	keeper.set_pose("keeper_fix", 0.8)
	Audio.at(tw.position).sfx("build")
	_sync_towers()
	select_pad(i)

func sell(i: int) -> void:
	var p: Dictionary = world.pads[i]
	var tw: Tower = p.tower
	G.add("brass", _refund(tw))
	fx.build_dust(p.pos)
	dir.remove_tower(p)
	_sync_towers()
	select_pad(-1)
	Audio.at(p.pos).sfx("sell")

func _queue_job(j: Dictionary) -> void:
	jobs.append(j)
	if not keeper_busy:
		_run_jobs()

func _run_jobs() -> void:
	keeper_busy = true
	while not jobs.is_empty():
		var j: Dictionary = jobs.pop_front()
		if j.type == "smash":
			await _smash(j.shard)
			continue
		var p: Dictionary = world.pads[int(j.pad)]
		keeper.speed = 3.6 if dir.phase != "night" else 6.0
		var over_water := int(p.zone) == 8
		if j.type == "douse" and not _alight(p):
			continue
		if j.type == "unseal" and not _waxed(p):
			continue
		if over_water:
			await _row_to(p.pos)
		else:
			if rowed:
				await _row_home()
			keeper.walk(road_route(keeper.position, road_pts[_nearest_road(p.pos)]))
			await keeper.arrived
		if j.type == "douse":
			if _alight(p):
				keeper.set_pose("keeper_point", 0.7)
				p.tower.douse(true)
				dir.stats.doused = int(dir.stats.get("doused", 0)) + 1
				await get_tree().create_timer(0.35).timeout
			continue
		if j.type == "unseal":
			if _waxed(p):
				keeper.set_pose("keeper_fix", 0.6)
				await get_tree().create_timer(0.35).timeout
				if _waxed(p):
					p.tower.break_seal()
					dir.stats.unsealed = int(dir.stats.get("unsealed", 0)) + 1
			continue
		keeper.set_pose("keeper_fix", 1.0)
		Audio.sfx("build")
		await get_tree().create_timer(0.8).timeout
		pending.erase(int(j.pad))
		var tw := dir.place_tower(p, j.kind)
		fx.build_dust(p.pos)
		tw.scale = Vector3(0.6, 0.2, 0.6)
		var tween := create_tween()
		tween.tween_property(tw, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_sync_towers()
		_update_pads()
		if selected == int(j.pad):
			select_pad(int(j.pad))
	if rowed:
		await _row_home()
	keeper.speed = 3.6
	keeper.walk(road_route(keeper.position, KEEPER_HOME))
	keeper_busy = false
	if not jobs.is_empty():
		_run_jobs()

# ---------- dark crystals, and the Keeper's hammer ----------
var shard_marks := {}           # where a crystal stands -> Label3D "!" over it

func _on_shard(s: Dictionary) -> void:
	shard_marks[s.pos] = _mark(s.pos + Vector3(0, 2.1, 0), Color(0.80, 0.62, 1.0))
	if not G.state.unlock_seen.has("shard_tip"):
		G.state.unlock_seen["shard_tip"] = true
		hud.show_banner("Dark Glass", "What stands near it is hurt a lot less. Click it to send the Keeper with his hammer", UI.VIOLET, 2.8)

func _on_shard_gone(s: Dictionary) -> void:
	var m = shard_marks.get(s.pos)
	if m and is_instance_valid(m):
		m.queue_free()
	shard_marks.erase(s.pos)

func _pick_shard(screen: Vector2):
	var best = null
	var bd := 44.0
	for s in dir.shards:
		for up in [0.6, 1.4, 2.1]:
			var at: Vector3 = s.pos + Vector3(0, up, 0)
			if rig.is_position_behind(at):
				continue
			var dd := rig.unproject_position(at).distance_to(screen)
			if dd < bd:
				bd = dd
				best = s
	return best

func _send_hammer(s: Dictionary) -> void:
	if jobs.any(func(j): return j.type == "smash" and j.shard == s):
		return
	var m = shard_marks.get(s.pos)
	if m and is_instance_valid(m):
		m.modulate = Color(0.6, 0.95, 1.0)
	Audio.sfx("click")
	# after the fires, before anything that is being built
	var at := 0
	while at < jobs.size() and jobs[at].type in ["douse", "smash", "unseal"]:
		at += 1
	jobs.insert(at, {"type": "smash", "pad": -1, "shard": s})
	if not keeper_busy:
		_run_jobs()

func _smash(s: Dictionary) -> void:
	if not s in dir.shards:
		return
	if rowed:
		await _row_home()
	keeper.speed = 6.4
	keeper.walk(road_route(keeper.position, road_pts[_nearest_road(s.pos)]))
	await keeper.arrived
	if s in dir.shards:
		keeper.set_pose("keeper_fix", 0.7)
		await get_tree().create_timer(0.45).timeout
		dir.break_shard(s)
		dir.stats.smashed = int(dir.stats.get("smashed", 0)) + 1

# ---------- wax seals ----------
var seal_marks := {}            # pad -> Label3D over a sealed defence
func _waxed(p: Dictionary) -> bool:
	return p.tower != null and is_instance_valid(p.tower) and p.tower.sealed > 0.0

func _on_sealed(tw: Tower) -> void:
	var i := int(tw.pad.index)
	if not seal_marks.has(i):
		seal_marks[i] = _mark(tw.position + Vector3(0, tw.pup.metres() + 0.9, 0), Color(1.0, 0.36, 0.36))
	if not G.state.unlock_seen.has("seal_tip"):
		G.state.unlock_seen["seal_tip"] = true
		hud.show_banner("Sealed Shut", "Click a sealed defence to send the Keeper with his hammer", Color(1.0, 0.55, 0.55), 2.6)

func _on_unsealed(tw: Tower) -> void:
	var i := int(tw.pad.index)
	if seal_marks.has(i):
		if is_instance_valid(seal_marks[i]):
			seal_marks[i].queue_free()
		seal_marks.erase(i)

func _send_seal(i: int) -> void:
	if jobs.any(func(j): return j.type == "unseal" and int(j.pad) == i):
		return
	if seal_marks.has(i) and is_instance_valid(seal_marks[i]):
		seal_marks[i].modulate = Color(0.6, 0.95, 1.0)
	Audio.sfx("click")
	var at := 0
	while at < jobs.size() and jobs[at].type in ["douse", "unseal"]:
		at += 1
	jobs.insert(at, {"type": "unseal", "pad": i})
	if not keeper_busy:
		_run_jobs()

# ---------- the bosses of the last two chapters ----------
const COAT_LINES := {
	"whale": ["The Ice Is Off Her", "The lamps can reach her now", "The Ice Is Breaking", "Harpoons and anchors. Keep at it", "The Ice Is Cracking", "Harpoons and anchors. Keep at it"],
	"serpent": ["The Net Is Off Her", "She remembers. A little more", "Two Pieces Gone", "Her crystals are lighting again", "The Net Is Tearing", "Keep at it"],
	"moonammonite": ["The Last Moon Is Out", "It cannot call the tide any more", "One Moon Left", "", "Two Moons Left", "", "Three Moons Left", ""],
	"falselight": ["The Shell Is Broken", "It is only a crab", "The Tower Is Down", "Break the shell", "The Lamp Is Off It", "Now get light into the cracks"],
}
func _on_coat(e: Enemy, left: int) -> void:
	var l: Array = COAT_LINES.get(e.kind, [])
	if l.size() > left * 2:
		hud.show_banner(l[left * 2], l[left * 2 + 1], UI.GOLD, 2.0)

func _on_boss_says(e: Enemy, what: String, n: int) -> void:
	match what:
		"dance":
			hud.show_banner(["", "Curtain Up", "The Second Act", "The Last Act"][clampi(n, 0, 3)], "Stop the crabs. He cannot be touched while they dance", Color(0.92, 0.80, 1.0), 2.2)
		"heron":
			hud.show_banner("The Heron Has Gone", "There is nobody left for it to be careful of. It is walking faster", Color(0.80, 0.95, 0.60), 2.2)
		"plays":
			if n == 0 and not told_plays:
				told_plays = true
				hud.show_banner("It Is Playing", "Aimed shots go wide. Wait for it to breathe in", Color(1.0, 0.88, 0.55), 2.2)
		"bell":
			if not told_bell:
				told_bell = true
				hud.show_banner("It Heard That", "It is down low. Everything can reach it", Color(1.0, 0.92, 0.65), 2.0)
		"dives":
			hud.show_banner("She Has Gone Under", "Watch the east side", Color(0.60, 0.98, 0.92), 2.2)
		"rises":
			rig.shake = 1.0
		"door":
			hud.show_banner("It Is at the Door" if not e.human else "He Is at the Door", "Every blow puts out a quarter of the lamp. Everything you have, now", Color(1.0, 0.62, 0.40), 2.6)
		"drops":
			if not told_drops:
				told_drops = true
				hud.show_banner("They Are All Looking Up", "Six seconds. Hit it now", Color(1.0, 0.80, 0.45), 2.0)
		"falls":
			hud.show_banner("The Bag Has Gone", "She is coming down in the channel", Color(1.0, 0.6, 0.3), 2.4)

var told_plays := false
var told_bell := false
var told_drops := false

var went_to_see := false        # the view has gone to one of the great ones by itself, and has to come back by itself
func _on_left(e: Enemy) -> void:
	var l: Array = {"boss": ["It Has Let Go", "What it was carrying is going home"], "hollow": ["Its Lamp Is Lit", "And it has turned round"], "whale": ["She Remembers", "Which way is down"], "puppeteer": ["He Takes a Bow", "It is only Mr Pym"], "walkingtree": ["It Has Woken Up", "And it does not know where it is"], "organfish": ["The Music Has Stopped", ""],
		"captain": ["The Lamp Is Ours Again", "It was never his"], "liondeck": ["The Lion Is Down", "And her lamp with her"], "steamer": ["It Has Let Go of Everything", ""],
		"serpent": ["She Is Free", "Her lamp is lit"], "moonammonite": ["One Moon", "The right one"], "galebird": ["The Wind Has Dropped", ""], "falselight": ["It Has Gone Out", ""]}.get(e.kind, [])
	rig.shake = 1.0
	# if there is nothing else to look at: watch it end, and then the light come home
	var alone := dir.enemies.is_empty() and dir.spawn_list.is_empty() and dir.wave >= dir.waves.size() - 1
	went_to_see = went_to_see or alone or e.kind in ["serpent", "falselight"]
	if went_to_see:
		# (a little below the middle: the words are above it)
		rig.focus(e.position + Vector3(0, e.pup.alt, -2.4), clampf(8.0 + e.pup.metres() * 4.6, 24.0, 36.0))
	var breaks: bool = e.kind in ["boss", "hollow"]
	if l.size() == 2 and not breaks:
		hud.show_banner(l[0], l[1], Color(1.0, 0.9, 0.65), 2.2)
	if breaks or Director.LIT.has(e.kind):
		await get_tree().create_timer(Fx.BREAKS + 0.5 if breaks else Director.LIT[e.kind] + 0.9).timeout
		if alone and dir.phase != "night":
			rig.focus(MapData.LH + Vector3(0, 9.0, -1.0), 44.0)
	if l.size() == 2 and breaks:
		hud.show_banner(l[0], l[1], Color(1.0, 0.9, 0.65), 2.2)

# ---------- who lies off the island ----------
# From day 101 the serpent rests in the open water east of the dock until the lamps are lit. On the last two days the False Light
# sits off the south islet, and it stays there until it comes ashore.
const LYING := {
	"serpent": {"at": Vector3(33.0, -0.25, -3.0), "yaw": -82.0, "size": 0.92, "off": ["net1", "net2", "net3", "muzzle", "night_n", "night_h", "night_k", "lampdark"],
		"lights": [[Vector3(-4.4, 4.6, 1.2), 6.5, 3.4], [Vector3(1.0, 3.0, 2.0), 7.0, 2.2]]},
	"falselight": {"at": Vector3(-13.5, -1.0, 30.6), "yaw": 25.0, "size": 0.78, "off": [], "lights": [[Vector3(0.4, 6.2, 1.8), 7.0, 2.4]]},
}
var lying := {}
var lie_t := 0.0
func _refresh_lying() -> void:
	var d := int(G.state.day)
	var by_day: bool = dir.phase != "night"
	var here := {"serpent": by_day and bool(G.state.get("ally", false)), "falselight": d in [119, 120] and not is_instance_valid(dir.boss_ref)}
	for k in LYING:
		if here[k] == lying.has(k):
			continue
		var y: Dictionary = LYING[k]
		if not here[k]:
			lying[k].queue_free()
			lying.erase(k)
			for i in y.lights.size():
				world.clear_light("%s_%d" % [k, i])
			continue
		var n := ModelLib.make(k)
		n.scale = Vector3.ONE * float(y.size)
		n.rotation_degrees.y = y.yaw
		n.position = y.at
		world.units.add_child(n)
		for off in y.off:
			var part := n.find_child(off, true, false)
			if part:
				(part as Node3D).visible = false
		ModelLib.set_all(n, "rim", 0.85)
		_keep_playing(n)
		lying[k] = n
		for i in y.lights.size():
			var l: Array = y.lights[i]
			world.set_light("%s_%d" % [k, i], y.at + l[0], l[1], l[2], Color(1.0, 0.78, 0.44))

func _lie(delta: float) -> void:
	lie_t += delta
	for k in lying:
		(lying[k] as Node3D).position.y = world.tide + float(LYING[k].at.y) + sin(lie_t * 0.9 + float(k.length())) * 0.07
	if lying.has("falselight") and is_instance_valid(dir.boss_ref):
		fx.splash(lying.falselight.position)
		_refresh_lying()

# ---------- the serpent, when she is called ----------
var ally_aim := false
func toggle_ally() -> void:
	if dir.phase != "night" or busy or not bool(G.state.get("ally", false)):
		return
	if ally_aim:
		ally_aim = false
		hud.set_hint("")
		return
	if dir.ally_left <= 0:
		G.toast.emit("She has already come once tonight." if not is_instance_valid(dir.ally) else "She is here.")
		return
	if is_instance_valid(dir.ally):
		G.toast.emit("She is still here. Call her again when she has gone.")
		return
	flare_aim = false
	ally_aim = true
	hud.set_hint("Click where the serpent should turn her light.  Right-click or Esc to cancel.")

# ---------- the great lamp, held by hand ----------
func toggle_beam() -> void:
	if dir.phase != "night" or busy:
		return
	if dir.holding:
		dir.let_beam_go()
	elif int(G.state.lighthouse) < 4:
		return
	elif dir.can_hold():
		dir.hold_beam()
		if not G.state.unlock_seen.has("beam_tip"):
			G.state.unlock_seen["beam_tip"] = true
			hud.show_banner("The Lamp Is Yours", "Move the mouse to point it", UI.GOLD, 2.0)
	else:
		G.toast.emit("The lamp needs a moment.")
	hud.refresh_beam()

static var hand_at := Vector3.INF      # where the beam is pointed, for the tests: they have no real mouse
func _hold_beam_there() -> void:
	if not dir.holding:
		return
	if dir.phase != "night" or hud.has_dialog():
		dir.let_beam_go()
		return
	var at := ground_pick(Pad.pointer(self)) if hand_at == Vector3.INF else hand_at
	if at != Vector3.INF:
		world.beam_to = at

# ---------- the drowned bell and the First Keeper ----------
func _on_toll() -> void:
	rig.shake = maxf(rig.shake, 0.3)
	if not G.state.unlock_seen.has("toll_tip") and dir.has_mod("toll"):
		G.state.unlock_seen["toll_tip"] = true
		hud.show_banner("The Drowned Bell", "They hurry every time it rings", UI.VIOLET, 2.4)
	elif dir.has_mod("toll"):
		G.toast.emit("The drowned bell is ringing.")

func _on_crust(e: Enemy) -> void:
	hud.show_banner(["The Last of the Crystal Is Off Him", "The Crystal Is Breaking", "The Crystal Is Cracking"][clampi(e.crusts, 0, 2)],
		"The light can reach him now" if e.crusts == 0 else "The lamps burn him more", UI.GOLD, 2.0)

var kneeling: Puppet             # the First Keeper, once he has come to a stop
func _on_knelt(p: Puppet, _yaw: float) -> void:
	kneeling = p
	hud.show_banner("He Has Stopped", "", Color(1.0, 0.9, 0.65), 2.4)
	rig.shake = 1.0
	# slowly round, until his face can be seen
	var yaw := p.body.rotation.y
	p.body.create_tween().tween_property(p.body, "rotation:y", yaw + angle_difference(yaw, 0.72), 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).set_delay(0.5)

# when the last of the night has gone the girl runs out to him with a flame, and the seal goes too
func _girl_to_him() -> void:
	var p := kneeling
	if not is_instance_valid(p):
		return
	hud.root.visible = false
	rig.follow = null
	rig.focus(p.position + Vector3(1.4, 1.2, 0.6), 25.0)
	# from a little way down the nearest road, so that nobody has to wait for her
	var i := _nearest_road(p.position)
	var at: Vector3 = road_pts[i]
	var to_door := at
	var best := 1e9
	for q in road_pts:
		var off := absf(Tower.flat_dist(q, at) - 8.5) + 0.35 * Tower.flat_dist(q, MapData.DOOR)
		if off < best:
			best = off
			to_door = q
	# she stops where the road is still hers
	var way := road_route(to_door, at)
	var stand := at
	for q in way:
		stand = q
		if Tower.flat_dist(q, p.position) < 3.4:
			break
	for who in [girl, seal]:
		who.visible = true
		who.position = to_door + (Vector3.ZERO if who == girl else Vector3(-0.9, 0, 0.5))
	seal.set_pose("seal")
	girl.speed = 4.2
	girl.walk(road_route(to_door, stand))
	seal.walk(road_route(to_door, stand.lerp(to_door, 0.16)))
	var guard := 0.0
	while girl.walking and guard < 7.0:
		await get_tree().process_frame
		guard += get_process_delta_time()
	girl.speed = 3.0
	if not is_instance_valid(p):
		hud.root.visible = true
		return
	girl.set_pose("girl_point", 2.0)
	await get_tree().create_timer(0.9).timeout
	light_his_lamp(p)
	await get_tree().create_timer(4.0).timeout
	hud.root.visible = true

func light_his_lamp(p: Puppet) -> void:
	for n in ["flame", "eyelight"]:
		var f := p.model.find_child(n, true, false)
		if f:
			(f as Node3D).visible = true
	var m := p.model.find_child("lamp_at", true, false)
	var at: Vector3 = (m as Node3D).global_position if m else p.position + Vector3(0, 2, 0)
	world.set_light("firstlamp", at + Vector3(0.3, 1.3, 1.7), 15.0, 7.0, Color(1.0, 0.74, 0.40))
	# and the dark goes out of him
	create_tween().tween_method(func(v: float): if is_instance_valid(p): p.dim(v, ["flame", "eyelight"]), 1.0, 0.0, 2.2)
	fx.ring(p.position, 9.0, Color(1.0, 0.82, 0.45, 1.0), 1.4)
	fx.sparks(at, Color(1.0, 0.85, 0.5))
	Audio.sfx("light")
	Audio.sfx("wake", 0.8)

# ---------- out to the Skerries by boat ----------
var rowed := false              # the Keeper is out in the boat
const MOORING := Vector3(14.1, 0.0, -0.95)
const DOCK_END := Vector3(17.8, 0.0, -0.8)       # round the end of the dock, not through it

func _row_to(at: Vector3) -> void:
	if not rowed:
		keeper.walk(road_route(keeper.position, DOCK + Vector3(2.6, 0, 0)))
		await keeper.arrived
		rowed = true
	# round the near rocks, then alongside
	var pts: Array = [boat.position]
	if boat.position.distance_to(MOORING) < 1.0:
		pts.append(DOCK_END)
		pts.append(Vector3(18.6, 0, 3.0))
	pts.append(Vector3(at.x, 0, at.z) + (Vector3(18.6, 0, 16.0) - Vector3(at.x, 0, at.z)).normalized() * 2.4)
	await _sail(pts, 9.0, keeper)

func _row_home() -> void:
	await _sail([boat.position, Vector3(18.6, 0, 3.0), DOCK_END, MOORING], 9.0, keeper)
	boat.rotation.y = 0.0
	keeper.position = DOCK + Vector3(2.6, 0, 0)
	rowed = false

func _alight(p: Dictionary) -> bool:
	return p.tower != null and is_instance_valid(p.tower) and p.tower.burning > 0.0

# ---------- fire ----------
var fire_marks := {}            # pad -> Label3D "!" over a burning defence

func _on_burned(tw: Tower) -> void:
	var i := int(tw.pad.index)
	if not fire_marks.has(i):
		var m := _mark(tw.position + Vector3(0, tw.pup.metres() + 0.9, 0), Color(1.0, 0.45, 0.15))
		fire_marks[i] = m
	if not G.state.unlock_seen.has("fire_tip"):
		G.state.unlock_seen["fire_tip"] = true
		hud.show_banner("Fire!", "Click a burning defence to send the Keeper with a bucket", Color(1.0, 0.55, 0.25), 2.4)

func _on_unburned(tw: Tower) -> void:
	var i := int(tw.pad.index)
	if fire_marks.has(i):
		if is_instance_valid(fire_marks[i]):
			fire_marks[i].queue_free()
		fire_marks.erase(i)

func _send_keeper(i: int) -> void:
	if jobs.any(func(j): return j.type == "douse" and int(j.pad) == i):
		return
	if fire_marks.has(i) and is_instance_valid(fire_marks[i]):
		fire_marks[i].modulate = Color(0.6, 0.95, 1.0)
	Audio.sfx("click")
	# fires come before building
	var at := 0
	while at < jobs.size() and jobs[at].type == "douse":
		at += 1
	jobs.insert(at, {"type": "douse", "pad": i})
	if not keeper_busy:
		_run_jobs()

var ships_seen := 0
func _on_ship(e: Enemy) -> void:
	Audio.sfx("horn", 0.8)
	if e.kind == "flagship":
		return
	ships_seen += 1
	if ships_seen == 1 and int(G.state.day) < 33:
		hud.show_banner("Sails in the Channel", "A Gun-Brig is coming up between the Skerries", Color(1.0, 0.55, 0.25), 2.0)

func _on_captain(_e: Enemy, ashore: bool) -> void:
	if ashore:
		hud.show_banner("The Cinder Captain", "He is ashore. Do not let him reach the door", Color(1.0, 0.5, 0.2), 2.2)
		rig.shake = 0.8
	else:
		hud.show_banner("She's Going Down", "One boat got away from her, and the Captain is in it", Color(1.0, 0.85, 0.55), 2.4)

# ---------- main action / night ----------
func main_action() -> void:
	if busy or dir.phase != "day":
		return
	select_pad(-1)
	if G.is_calm(int(G.state.day)):
		if await _briefing() == 0:
			return
		await _calm_night()
		return
	if dir.towers.is_empty() and pending.is_empty():
		var v := hud.dialog("No defences", 560)
		v.add_child(UI.ink("You have not built anything yet. The creatures will walk straight to the lighthouse. Light the lamps anyway?", 21))
		var go := [0]
		hud.button_row(v, [UI.button("Go back", func(): hud.close(v); go[0] = 1), UI.button("Light them", func(): hud.close(v); go[0] = 2, true)])
		while go[0] == 0:
			await get_tree().process_frame
		if go[0] == 1:
			return
	if await _briefing() == 0:
		return
	if G.chapter_ends(int(G.state.day)):
		busy = true
		var done := [false]
		play_cutscene.emit("boss" + _boss_no(), func(): done[0] = true)
		while not done[0]:
			await get_tree().process_frame
	await begin_night()

# what the scenes of a chapter's last night are called: the first have no number
func _boss_no() -> String:
	return "" if int(G.state.day) == G.CHAPTER_DAYS else str(G.chapter(int(G.state.day)))

func begin_night() -> void:
	busy = true
	hud.set_hint("")
	for w in wild:
		if is_instance_valid(w.node):
			w.node.visible = false
	flotsam.hurry()
	flotsam.clear()
	trader.dusk()
	thanks.dusk()
	_indoors()
	dir.sky.weather.over(Nights.has(int(G.state.day), "storm") and not G.is_calm(int(G.state.day)))
	var tw := create_tween()
	tw.tween_method(func(v): world.set_daylight(0.0, v), 0.0, 1.0, 1.6)
	tw.tween_method(func(v): world.set_daylight(v, 1.0 - v), 0.0, 1.0, 2.0)
	# the west and the north have a night of their own
	Audio.play_music(night_music(int(G.state.day)))
	girl.walk(road_route(girl.position, GIRL_HOME))
	if Tower.flat_dist(seal.position, GIRL_HOME) > 2.5:
		seal.walk(road_route(seal.position, GIRL_HOME + SEAL_OFF))
		seal.arrived.connect(seal.set_pose.bind("seal_sleep"), CONNECT_ONE_SHOT)
	else:
		seal.halt()
		seal.set_pose("seal_sleep")
	if not keeper_busy:
		keeper.walk(road_route(keeper.position, KEEPER_HOME + Vector3(-0.8, 0, 0.6)))
	await tw.finished
	keeper.set_pose("keeper_point", 2.5)
	dir.dares = hung.duplicate()
	dir.box = GlassBox.wanted(taken, hung)
	if not G.spend({"glass": GlassBox.sum(dir.box, int(G.state.day))}):
		dir.box = []
	taken = []
	Dares.hang(world, hung)
	dir.start_night(int(G.state.day))
	_refresh_lying()
	hud.wave_lbl.text = "Wave 1 / %d" % dir.waves.size()
	ships_seen = 0
	hud.set_night(true)
	hud.refresh()
	hud.refresh_tide()
	var ni := Nights.info(int(G.state.day))
	var mn := Nights.mod_names(int(G.state.day))
	if not hung.is_empty():
		mn = (mn + ", " if mn != "" else "") + ", ".join(hung.map(func(k): return Dares.LIST[k].name))
	if likes > 1:
		_set_speed(likes)
	hud.show_banner("Night %d: %s" % [int(G.state.day), ni.name], mn if mn != "" else "Keep the light burning", UI.GOLD, 2.0)
	hud.refresh_night()
	_update_pads()
	busy = false

func _indoors() -> void:
	for p in [navigator, engineer, diver, pim]:
		if p:
			p.visible = false

func _calm_night() -> void:
	busy = true
	flotsam.hurry()
	flotsam.clear()
	trader.dusk()
	thanks.dusk()
	_indoors()
	dir.sky.weather.over(Nights.has(int(G.state.day), "storm") and not G.is_calm(int(G.state.day)))
	var tw := create_tween()
	tw.tween_method(func(v): world.set_daylight(0.0, v), 0.0, 1.0, 1.4)
	tw.tween_method(func(v): world.set_daylight(v, 1.0 - v), 0.0, 1.0, 1.6)
	await tw.finished
	hud.show_banner("A Quiet Night", "The sea sleeps", UI.TEAL, 1.4)
	await get_tree().create_timer(2.4).timeout
	dir.phase = "won"
	_on_night_won()

func _on_wave(i: int, n: int) -> void:
	hud.wave_lbl.text = "Wave %d / %d" % [i + 1, n]
	if i > 0 and i != Director.flips(int(G.state.day)):
		hud.show_banner("Wave %d" % (i + 1), "", UI.PALE, 1.0)
	if i == n - 1 and G.is_boss(int(G.state.day)):
		var bs := Nights.boss(int(G.state.day))
		hud.show_banner(str(bs.title), str(bs.line), bs.col, 2.6)
		rig.shake = 1.2

func _on_midnight() -> void:
	var tl := dir.tide_lane_name(dir.low)
	var sub := "The tide turns"
	if tl != "":
		sub = "The tide turns %s: they come by %s" % ["LOW" if dir.low else "HIGH", world.lanes[tl].title]
	elif G.zone_open(3) or G.zone_open(2):
		sub = "The tide turns %s" % ("LOW" if dir.low else "HIGH")
	hud.show_banner("Midnight", sub, Color(0.6, 0.9, 1.0), 1.8)
	hud.refresh_tide()
	Audio.sfx("tide")

var likes := 1                   # how fast somebody last had the night go; the next one begins like that
func toggle_speed() -> void:
	likes = 2 if speed == 1 else (3 if speed == 2 else 1)
	_set_speed(likes)

func _set_speed(n: int) -> void:
	speed = n
	Engine.time_scale = float(n)
	hud.speed_btn.text = "Speed x%d" % n

# nobody wants to stand about: bring them on now, for a little brass
func call_wave() -> void:
	if busy:
		return
	var pay := dir.call_wave()
	if pay > 0:
		Feats.add("early")
		fx.text(MapData.LH + Vector3(0, 2.4, 1.2), "+%d brass" % pay, Color(1.0, 0.86, 0.5), 26)
		Audio.sfx("coins")
		hud.refresh_next()

func _on_night_won() -> void:
	busy = true
	flare_aim = false
	ally_aim = false
	var st := dir.stats.duplicate(true)
	dir.end_night()
	_clear_dark_marks()
	_set_speed(1)
	hud.set_hint("")
	hud.night_over()
	var d := int(G.state.day)
	var income := 20 + 2 * d
	G.state.nights_won = int(G.state.nights_won) + 1
	Feats.night(d)
	await get_tree().create_timer(maxf(1.2 if not d in [100, 120] else 5.0, fx.solemn)).timeout
	if went_to_see and not is_instance_valid(kneeling):
		look_home()
	went_to_see = false
	if d == 100:
		G.state.ally = true
	if is_instance_valid(kneeling):
		Audio.play_music("")
		await _girl_to_him()
	if G.is_boss(d):
		Audio.play_music("victory")
	else:
		Audio.sfx("dawn")
	# it gets light, and it is the next day's light already
	dir.sky.day(Weather.of(d + 1))
	var tw := create_tween()
	tw.tween_method(func(v): world.set_daylight(1.0 - v, v * (1.0 - v) * 2.0), 0.0, 1.0, 2.6)
	keeper.set_pose("keeper_cheer", 2.5)
	seal.set_pose("seal_cheer", 2.5)
	hud.show_banner("Dawn", "Night %d survived" % d, Color(1.0, 0.85, 0.55), 2.0)
	await tw.finished
	world.set_daylight(0.0, 0.0)
	if G.chapter_ends(d):
		var done := [false]
		play_cutscene.emit("chapter_end" + _boss_no(), func(): done[0] = true)
		while not done[0]:
			await get_tree().process_frame
	# morning report
	var gifts: Array = []
	if not hung.is_empty():
		var won := Dares.pays(d, hung)
		G.state.brass = int(G.state.brass) + int(won.brass)
		G.state.glass = int(G.state.glass) + int(won.glass)
		G.state.dares = int(G.state.dares) + hung.size()
		gifts.append(["brass", int(won.brass), "The dark lantern was hung out, and you are still here" if hung.size() == 1 else "Two dark lanterns, and you are still here"])
		gifts.append(["glass", int(won.glass), "It was full of sea glass" if hung.size() == 1 else "They were full of sea glass"])
	hung = []
	dir.dares = []
	dir.box = []
	Dares.hang(world, [])
	if _word_pays(d) > 0:
		G.state.brass = int(G.state.brass) + _word_pays(d)
		gifts.append(["brass", _word_pays(d), "They had heard of us. Better armour, and they left it behind"])
	G.heard(d, int(st.get("light_lost", 0)), dir.min_rem)
	G.state.brass = int(G.state.brass) + income
	gifts.append(["brass", income, "The tide left salvage on the beach" if G.is_calm(d) else "Salvage from the night's wreckage"])
	if not G.is_calm(d) and int(st.get("leaked", 0)) == 0:
		var bonus := (10 + d) * Folk.clean_k()
		G.state.brass = int(G.state.brass) + bonus
		gifts.append(["brass", bonus, "Not one got through: the Keeper is proud of you"])
	G.state.day = d + 1
	var nd := d + 1
	if G.has_pet("gull") and nd % 3 == 0:
		G.state.charts = int(G.state.charts) + 1
		gifts.append(["charts", 1, "The Driftwood Gull brought back a chart"])
	if G.has_pet("puffin"):
		G.state.glass = int(G.state.glass) + 1
		gifts.append(["glass", 1, "The Pebble Puffin left you a pebble of sea glass"])
	if G.has_pet("wavecrab") and nd % 2 == 0:
		G.state.glass = int(G.state.glass) + 1
		gifts.append(["glass", 1, "The Wave Crab found sea glass in the surf"])
	if Folk.post() > 0:
		G.state.glass = int(G.state.glass) + Folk.post()
		gifts.append(["glass", Folk.post(), "Ilse came by with the post before the kettle was on"])
	if G.has_pet("pearpuffer"):
		G.state.brass = int(G.state.brass) + 25
		gifts.append(["brass", 25, "The Pear Puffer left a golden pear on the step"])
	if G.is_boss(d) and d > 4 * G.CHAPTER_DAYS:
		var gl := 8 if not G.chapter_ends(d) else 20
		G.state.glass = int(G.state.glass) + gl
		gifts.append(["glass", gl, str(BOSS_GIFTS.get(d, "It left something behind on the beach"))])
	G.state.flower = ""
	G.state.dived = false
	G.state.boat_used = false
	G.state.trips = 0
	G.state.casts = G.casts_per_day()
	G.state.light_max = G.light_full()
	Trader.morning()
	_update_actions()
	var kept := "chapter" if d % G.CHAPTER_DAYS == 0 else "dawn"
	G.save_point(kept)
	if d == G.LAST_DAY and not await _go_on():
		quit_to_title.emit()
		return
	var v := hud.dialog("Morning, Day %d" % nd, 640)
	if Weather.says(nd) != "":
		v.add_child(UI.ink(Weather.says(nd), 19, "Alegreya"))
	if not G.is_calm(d):
		_night_report(v, d, st)
		v.add_child(UI.title("This Morning", 22, Color(0.35, 0.2, 0.06)))
	for g in gifts:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 10)
		h.add_child(UI.icon(g[0], 34))
		h.add_child(UI.ink("+%d" % g[1], 24, "AlegreyaSans-Bold"))
		var l := UI.ink(g[2], 20)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		v.add_child(h)
	v.add_child(UI.ink("Progress saved.", 17, "Alegreya"))
	var done2 := [false]
	hud.button_row(v, [UI.button("A new day", func(): hud.close(v); done2[0] = true, true, 200)])
	while not done2[0]:
		await get_tree().process_frame
	if LongWatch.on(d) and G.is_boss(d):
		await LongWatch.offer(self, d)
		G.state.light = int(G.state.light_max)
		G.save_point(kept)
	Audio.play_music(home_music(int(G.state.get("day", 1))))
	start_day(true)

# the story is over, and the light is still there to be kept
func _go_on() -> bool:
	var v := hud.dialog("The Light Is Lit", 700)
	v.add_child(hud.scene_image("home_lights", 230))
	v.add_child(UI.ink("That is the whole of the story: a hundred and twenty nights, and the lamp has not gone out on one of them.\n\nBut it still gets dark in the evening. If you like, you can stay, and keep the light for as long as you can. That is called the Long Watch, and it has no last night. Everything you have built stays built, and Rook will go on tuning it for as long as there is brass.", 20))
	var pick := [0]
	hud.button_row(v, [UI.button("Rest a while", func(): hud.close(v); pick[0] = 1, false, 180), UI.button("Keep the light", func(): hud.close(v); pick[0] = 2, true, 200)])
	while pick[0] == 0:
		await get_tree().process_frame
	return pick[0] == 2

var eased_last := false
func _on_night_lost() -> void:
	busy = true
	flare_aim = false
	ally_aim = false
	hud.set_hint("")
	var left := dir.great_left()
	dir.end_night()
	_clear_dark_marks()
	_set_speed(1)
	await get_tree().create_timer(0.6, false).timeout
	dir.clear_enemies()
	G.state.stats.lost = int(G.state.stats.get("lost", 0)) + 1
	var was := G.mercy(int(G.state.day))
	G.note_loss(int(G.state.day), left)
	Audio.play_music("")
	Audio.sfx("lose")
	_lost_page(G.mercy(int(G.state.day)) < was)

# what is to be done about it. (Coming back to this page from another one is not a second loss)
func _lost_page(eased: bool) -> void:
	eased_last = eased
	var v := hud.dialog("The Light Went Out", 640)
	v.add_child(hud.scene_image("night_one", 220))
	v.add_child(UI.ink("The creatures reached the lamp and the light failed. You can try this night again from this morning's save point, pick an older save point, or start the whole game over.", 20))
	if eased:
		v.add_child(UI.ink("The Keeper has been up with a file and a pot of oil. Try this night again and what comes will be a little weaker than it was.", 20))
	var w := G.wound(int(G.state.day))
	if w < 0.98:
		v.add_child(UI.ink("%s did not come out of it whole either, and what was done tonight still counts: %d%% is left to do." % [str(G.ENEMIES[Nights.boss(int(G.state.day)).k].name), ceili(w * 100.0)], 20, "AlegreyaSans-Bold"))
	# what did the most harm, and what works against it
	var through: Dictionary = dir.stats.get("through", {})
	var worst := ""
	for k in through:
		if Nights.lesson(k) != "" and (worst == "" or int(through[k]) > int(through[worst])):
			worst = k
	if worst != "" and Nights.lesson(worst) != "":
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)
		h.add_child(UI.sprite_rect(worst + "_main", Vector2(84, 70)))
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.ink("Most of the harm was done by: %s" % G.ENEMIES[worst].name, 19, "AlegreyaSans-Bold"))
		var few := Advice.few_on_shore(self, worst)
		var tip := UI.ink(Nights.lesson(worst) + (" Only %d of yours could do any harm out there." % few if few in [1, 2] else (" Nothing you have could do any harm out there." if few == 0 else "")), 18)
		tip.custom_minimum_size.x = 480
		c.add_child(tip)
		h.add_child(c)
		v.add_child(h)
	# and what was left in the tin that could have gone into the defences
	var dawn = JSON.parse_string(FileAccess.get_file_as_string(G.SAVE_DIR + _this_morning())) if _this_morning() != "" else null
	var tin := Advice.unspent(self, int(dawn.brass), int(dawn.glass)) if dawn is Dictionary else ""
	if tin != "":
		v.add_child(UI.ink(tin, 19))
	hud.button_row(v, [
		UI.button("Try again from this morning", func(): hud.close(v); _retry_dawn(), true),
		UI.button("Save points", func(): hud.close(v); open_saves(true)),
		UI.button("Full restart", func(): hud.close(v); _confirm_restart()),
	])

# this morning's save point. The first morning of a chapter has two: from before its opening scenes, and from after them. The newest is the one
func _this_morning() -> String:
	var f := ""
	var at := ""
	for s in G.list_saves():
		if s.day == int(G.state.day) and (f == "" or str(s.at) >= at):
			f = s.file
			at = str(s.at)
	return f

func _retry_dawn() -> void:
	var f := _this_morning()
	if f == "":
		f = G.latest_save()
	if f != "" and G.load_save(f):
		reload()
	else:
		_confirm_restart()

func reload() -> void:
	Engine.time_scale = 1.0
	get_parent().start_game.call_deferred()

func _confirm_restart() -> void:
	var v := hud.dialog("Full Restart", 520)
	v.add_child(UI.ink("Start again from day 1? Your save points stay, but the game starts fresh.", 20))
	hud.button_row(v, [UI.button("Cancel", func(): hud.close(v); get_tree().paused = false; if dir.phase == "lost": _lost_page(eased_last)), UI.button("Restart", func(): hud.close(v); G.start_new(); get_parent().start_game.call_deferred(), true)])
	v.get_meta("holder").process_mode = Node.PROCESS_MODE_ALWAYS

# ---------- menus ----------
func open_menu() -> void:
	# not while a scene is playing: its next page would open on a paused game
	if hud.has_dialog() or (busy and not hud.exploring):
		return
	for c in get_children():
		if c is Expedition and (c.ended or c.busy or not c.live):
			return
	get_tree().paused = true
	var v := hud.dialog("Paused", 420, false)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	v.add_child(col)
	var add := func(t: String, cb: Callable, gold := false):
		var b := UI.button(t, cb, gold)
		b.custom_minimum_size = Vector2(300, 48)
		col.add_child(b)
	add.call("Resume", func(): hud.close(v); get_tree().paused = false, true)
	if dir.phase == "day" and not hud.exploring:
		add.call("The story so far", func(): hud.close(v); get_tree().paused = false; open_story())
	add.call("Save points", func(): hud.close(v); open_saves(false))
	add.call("Settings", func(): hud.close(v); get_parent().open_settings())
	add.call("How to play", func(): hud.close(v); get_parent().open_howto())
	add.call("Full restart", func(): hud.close(v); _confirm_restart())
	add.call("Quit to title", func(): hud.close(v); get_tree().paused = false; quit_to_title.emit())
	v.get_meta("holder").process_mode = Node.PROCESS_MODE_ALWAYS

# every scene there has been up to now, to watch again
func open_story() -> void:
	var v := hud.dialog("The Story So Far", 860)
	v.add_child(UI.ink("Everything that has been told up to this morning. Choose a scene to see it again.", 19))
	for q in Cutscene.told_by(int(G.state.day)):
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 12)
		var l := UI.ink("Chapter %d: %s" % [q[0], q[1]] if q[0] <= G.chapter(G.LAST_DAY) else str(q[1]), 21, "AlegreyaSans-Bold")
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		for sc in q[2]:
			var id: String = sc[1]
			h.add_child(UI.button(sc[0], func(): hud.close(v); _tell_again(id), false, 150))
		for i in 3 - q[2].size():
			var gap := Control.new()
			gap.custom_minimum_size.x = 150
			h.add_child(gap)
		v.add_child(h)
	hud.button_row(v, [UI.button("Close", func(): hud.close(v), true, 160)])

func _tell_again(id: String) -> void:
	busy = true
	var done := [false]
	play_cutscene.emit(id, func(): done[0] = true)
	while not done[0]:
		await get_tree().process_frame
	busy = false
	Audio.play_music(home_music(int(G.state.get("day", 1))))
	open_story()

func open_saves(after_loss: bool) -> void:
	var v := hud.dialog("Save Points", 560)
	v.add_child(UI.ink("The game saves itself every dawn. Load one to go back to that morning.", 19))
	var list := G.list_saves()
	if list.is_empty():
		v.add_child(UI.ink("No save points yet.", 19))
	for s in list:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 12)
		var l := UI.ink(G.save_name(s), 22, "AlegreyaSans-Bold")
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		h.add_child(UI.ink(s.at.replace("T", "  "), 15))
		var f: String = s.file
		h.add_child(UI.button("Load", func(): hud.close(v); if G.load_save(f): reload()))
		v.add_child(h)
	hud.button_row(v, [UI.button("Back", func(): hud.close(v); get_tree().paused = false; if after_loss: _lost_page(eased_last))])
	v.get_meta("holder").process_mode = Node.PROCESS_MODE_ALWAYS

func open_pets() -> void:
	var v0 := hud.dialog("Pets", 780)
	var v := hud.roll(v0, 600.0)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 18)
	grid.add_theme_constant_override("v_separation", 10)
	v.add_child(grid)
	var where := G.PET_WHERE
	for k in G.pets_known():
		var info: Dictionary = G.PETS[k]
		var own := G.has_pet(k)
		var h := HBoxContainer.new()
		h.custom_minimum_size.x = 340
		h.add_theme_constant_override("separation", 10)
		var r := UI.sprite_rect(info.sprite, Vector2(74, 64))
		if not own:
			r.modulate = Color(0.1, 0.08, 0.06, 0.6)
		h.add_child(r)
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 0)
		c.add_child(UI.ink(info.name if own else "???", 20, "AlegreyaSans-Bold"))
		c.add_child(UI.ink(info.desc if own else "Found: " + where.get(k, "?"), 16))
		h.add_child(c)
		grid.add_child(h)
	if not G.state.station:
		v.add_child(UI.ink("Caught pets need the Pet Station (Buildings).", 17, "AlegreyaSans-Bold"))
	hud.button_row(v0, [UI.button("Close", func(): hud.close(v0), true)])

const BOSS_GIFTS := {84: "A whale has left a great deal of ice on the beach, and there is glass in it", 88: "Mr Pym has paid for the damage, in sequins", 92: "Everything that was ever tied to that tree", 96: "Two of the pipes were made of glass",
	100: "She has been keeping these for thirty years. They are all lamps", 104: "Pieces of moon", 108: "Everything that was ever blown away has come back at once", 112: "The balloon came down in one very large piece", 116: "Pell has been through the wreck. Everybody has their spoons back"}

# the floors that can be put on the lighthouse; shown = the day after which there is a row for it
const FLOORS := {
	2: {"name": "Lamp Room", "desc": "A stronger, longer beam and +10 Light.", "cost": {"brass": 250, "glass": 4}, "day": 15, "shown": 0},
	3: {"name": "Storm Gallery", "desc": "A stronger, longer beam and +10 Light.", "cost": {"brass": 520, "glass": 9}, "day": 28, "shown": G.CHAPTER_DAYS},
	4: {"name": "the Keepers' Lamp", "desc": "+10 Light, a stronger beam, and at night you can hold it yourself.", "cost": {"brass": 1600, "glass": 20}, "day": 66, "shown": 3 * G.CHAPTER_DAYS},
}
func open_buildings() -> void:
	var v0 := hud.dialog("Buildings", 660)
	var v := hud.roll(v0, 560.0)
	var add_row := func(spr: String, nm: String, desc: String, cost: Dictionary, done: bool, avail: bool, note: String, cb: Callable):
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)
		h.add_child(UI.sprite_rect(spr, Vector2(90, 80)))
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_child(UI.ink(nm, 22, "AlegreyaSans-Bold"))
		c.add_child(UI.ink(desc, 16))
		if not done and avail:
			c.add_child(UI.cost_row(cost, 17, UI.INK))
		h.add_child(c)
		if done:
			h.add_child(UI.ink("Built", 18, "AlegreyaSans-Bold"))
		elif not avail:
			h.add_child(UI.ink(note, 16))
		else:
			var b := UI.button("Build", func(): if G.spend(cost): cb.call(); hud.close(v0); open_buildings())
			b.disabled = not G.can_afford(cost)
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(b)
		v.add_child(h)
	var d := int(G.state.day)
	Harbour.rows(add_row, self)
	add_row.call("shed_1", "Pet Station", "A home for the creatures you befriend. They roam around it.", {"brass": 120, "glass": 2}, bool(G.state.station), d >= 3, "Day 3", func(): G.state.station = true; _built("station"))
	add_row.call("prop_tidepool", "Tide Pool", "Fish you hook can live here.", {"brass": 80, "glass": 1}, bool(G.state.pool), d >= 8 and bool(G.state.station), "Day 8, after the Pet Station", func(): G.state.pool = true; _built("pool"))
	for l in FLOORS:
		var f: Dictionary = FLOORS[l]
		if l == 2 or (d > int(f.shown) and int(G.state.lighthouse) >= l - 1):
			add_row.call("lighthouse_%d" % l, "Lighthouse: " + f.name, f.desc, f.cost, int(G.state.lighthouse) >= l, d >= int(f.day), "Day %d" % f.day, _raise_lighthouse.bind(l))
	if d >= 30:
		add_row.call("carto_hut", "Cartographer's Hut", "A home for the Navigator. The boat can go out twice a day.", {"brass": 260, "glass": 6}, bool(G.state.get("hut", false)), true, "", func(): G.state.hut = true; G.state.boat_used = int(G.state.get("trips", 0)) >= 2; _built("hut"); _update_actions())
	var paint := UI.button("Colours", func(): hud.close(v0); Paint.open(self))
	paint.tooltip_text = "Paint for the lighthouse and the roofs, cloth for the sail."
	hud.button_row(v0, [paint, UI.button("Close", func(): hud.close(v0), true)])

func _raise_lighthouse(l: int) -> void:
	G.state.lighthouse = l
	# (added, not set: there may be a wreath on the door)
	G.state.light_max = int(G.state.light_max) + 10
	G.state.light = int(G.state.light) + 10
	world.set_lighthouse_level(l)
	Paint.lay(self, "tower")
	fx.build_dust(MapData.LH)
	G.changed.emit()

func _built(what: String) -> void:
	_refresh_buildings()
	var n: Node3D = {"station": station_node, "pool": pool_node, "hut": hut}[what]
	fx.build_dust(n.position)
	Audio.sfx("build")
	G.toast.emit({"station": "The Pet Station is ready.", "pool": "The Tide Pool is filled.", "hut": "The Navigator has moved in. The boat can go out twice a day."}[what])

# ---------- fishing ----------
func open_fishing() -> void:
	if int(G.state.get("casts", 3)) <= 0 or busy or dir.phase != "day" or hud.has_dialog():
		return
	var v := hud.dialog("Fishing off the Pier", 640)
	v.add_child(hud.scene_image("dusk_sea", 170))
	v.add_child(UI.ink("Stop the needle in the glowing band. Two hits out of three lands the catch. (Click or press Space.)", 19))
	var band := 0.15 + (0.05 if G.has_pet("kelpeel") else 0.0) + (0.04 if G.moored("tackleshop") else 0.0)
	var mg := Minigame.new()
	mg.setup(1.15, band)
	v.add_child(mg)
	mg.finished.connect(func(ok: bool): _fish_done(v, ok, mg.hits_list == [true, true]))
	G.state.casts = int(G.state.get("casts", 3)) - 1
	_update_actions()

func _fish_done(v: Control, ok: bool, clean := false) -> void:
	await get_tree().create_timer(0.5).timeout
	hud.close(v)
	var r := hud.dialog("A Bite!" if ok else "It Got Away", 520)
	if not ok:
		r.add_child(UI.ink("The line goes slack. Better luck next cast.", 20))
	else:
		requests.note("fish")
		var pet := ""
		if G.state.pool and int(G.state.day) >= 8:
			for p in ["puffer", "kelpeel", "tideeel", "jelly", "tentfish"]:
				if int(G.state.day) >= int(G.PETS[p].from) and not G.has_pet(p) and randf() < 0.45:
					pet = p
					break
		if pet != "":
			G.state.pets.append(pet)
			r.add_child(UI.sprite_rect(G.PETS[pet].sprite, Vector2(0, 150)))
			r.add_child(UI.ink("You hooked a %s! It swims happily into the Tide Pool.\n%s" % [G.PETS[pet].name, G.PETS[pet].desc], 20))
			_refresh_buildings()
			Audio.sfx("fanfare")
		elif randf() < 0.14:
			G.add("glass", 1)
			r.add_child(UI.ink("Tangled in the weed: a piece of sea glass. +1 Sea Glass", 20))
		else:
			var rng := RandomNumberGenerator.new()
			rng.randomize()
			var c := Catch.land(rng, clean, 2.0 if G.moored("tackleshop") else 1.0)
			G.add("brass", int(c.brass))
			G.add("glass", int(c.glass))
			Catch.show(r, c)
			if c.fresh:
				Audio.sfx("fanfare", 0.7)
			_update_actions()
	hud.button_row(r, [UI.button("Good", func(): hud.close(r), true)])

# ---------- boat trips ----------
# The chart: every place the boat can reach. New waters cost a chart; places already found can be
# visited again (salvage, sea glass and digging spots come back every day; chests, notes and
# relics are found once).
func open_boat() -> void:
	if G.state.boat_used or busy or dir.phase != "day":
		return
	var v := hud.dialog("The Chart", 1180)
	v.add_child(UI.ink("The girl and the seal can take the boat out %s a day. Exploring new waters costs a Chart. Places you have found can be visited again: salvage, sea glass and buried things come back every day." % ["once", "twice", "three times"][G.trips_per_day() - 1], 19))
	# one row of islands, or two once there are too many for one. From chapter 5 there are more than fit: the newest come first, and the rest are
	# further down
	var row := GridContainer.new()
	var known_isles: Array = Levels.known()
	var many := known_isles.size()
	row.columns = many if many <= 7 else (ceili(many / 2.0) if many <= 12 else 5)
	if many > 12:
		known_isles = known_isles.duplicate()
		known_isles.reverse()
	row.add_theme_constant_override("h_separation", 12)
	row.add_theme_constant_override("v_separation", 14)
	row.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	(v if many <= 12 else hud.roll(v, 600.0)).add_child(row)
	var d := int(G.state.day)
	for lid in known_isles:
		var info: Dictionary = Levels.DEFS[lid]
		var known := G.explored(lid)
		var open := d >= int(info.from_day)
		var c := VBoxContainer.new()
		c.custom_minimum_size.x = 218
		c.add_theme_constant_override("separation", 4)
		var img := hud.scene_image(str(info.scene), 120 if many <= 7 else 104)
		if not known:
			img.modulate = Color(0.5, 0.55, 0.62) if open else Color(0.22, 0.24, 0.28)
		c.add_child(img)
		var home: String = Folk.word(lid) if known else ""
		if home != "":
			var who := UI.sprite_rect("folk_" + Folk.at_home(lid), Vector2(62, 86))
			who.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
			who.offset_left = -72.0
			who.offset_top = -92.0
			who.offset_right = -8.0
			who.offset_bottom = -4.0
			if not Folk.met(Folk.at_home(lid)):
				who.modulate = Color(0.10, 0.08, 0.12, 0.85)
			img.add_child(who)
		var nm := UI.ink(str(info.name) if open or known else "???", 19, "Cinzel")
		nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		c.add_child(nm)
		var desc := ""
		if not open:
			desc = "Lost in the fog. The way opens on day %d." % int(info.from_day)
		elif known:
			desc = _trip_status(lid)
		else:
			desc = str(info.blurb)
		if info.get("danger", false) and open and not "garden_statue" in G.state.levels.get(lid, {}).get("done", []):
			desc += " Dangerous."
		var dl := UI.ink(desc, 15)
		dl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		dl.custom_minimum_size.y = 66 if many <= 7 else 58
		c.add_child(dl)
		if home != "":
			c.add_child(UI.ink(home, 16, "AlegreyaSans-Bold"))
		# the buttons of a row stand in a line, whatever is written over them
		var push := Control.new()
		push.size_flags_vertical = Control.SIZE_EXPAND_FILL
		c.add_child(push)
		var b: Button
		var id2: String = lid
		if known:
			b = UI.button("Visit", func(): hud.close(v); _boat_trip(id2, false), true)
		else:
			b = UI.button("Explore (1 chart)", func(): hud.close(v); _boat_trip(id2, true), true)
			b.disabled = int(G.state.charts) < 1 or not open
		c.add_child(b)
		row.add_child(c)
	hud.button_row(v, [UI.button("Not today", func(): hud.close(v))])

func _trip_status(lid: String) -> String:
	var left := 0
	for it in Journal.finds(lid):
		if not Journal.is_found(lid, it) and not (it.t == "pet" and int(G.state.day) < int(G.PETS[it.pet].get("from", 1))):
			left += 1
	for m in Places.maps():
		if Places.TREASURE[m].isle == lid and not Places.dug(m):
			return "There is a cross on our map of it. %d things still to find there besides." % left if left > 0 else "There is a cross on our map of it."
	if left == 0:
		return "Everything there has been found, but the salvage comes back, and something new is always going on."
	return "%d things still to find there, and something new is always going on." % left

func _boat_trip(lid: String, explore: bool, by_bell := false) -> void:
	busy = true
	flotsam.hurry()
	if not by_bell:
		G.state.trips = int(G.state.get("trips", 0)) + 1
		G.state.boat_used = int(G.state.trips) >= G.trips_per_day()
	if explore:
		G.state.charts = int(G.state.charts) - 1
		if not G.state.explored.has(lid):
			G.state.explored.append(lid)
	_update_actions()
	G.changed.emit()
	select_pad(-1)
	# wherever they have got to, they are at the boat in a moment
	for q in [[girl, Vector3(-1.0, 0, 0)], [seal, Vector3(-0.4, 0, 0.6)]]:
		var way := road_route(q[0].position, DOCK + q[1])
		q[0].walk(way)
		q[0].speed = clampf(DayLife.long(way) / 2.2, 3.0, 8.0)
	await girl.arrived
	girl.speed = 3.0
	seal.speed = 3.0
	girl.visible = false
	seal.visible = false
	var info: Dictionary = Levels.DEFS[lid]
	var pts: Array = [boat.position]
	if by_bell:
		# only as far as the platform
		pts.append_array([DOCK_END, Vector3(20.0, 0.0, -1.6)])
	else:
		pts.append_array(info.route)
	if trader.here and pts.size() > 2 and not by_bell:
		# round the trader's barge, not through it
		pts.insert(2, Vector3(24.0, 0.0, -1.0))
	var old_t := rig.target_goal
	var old_z := rig.dist_target
	rig.follow = boat
	rig.dist_target = 40.0
	Audio.sfx("sail")
	await _sail(pts)
	# ashore
	var main = get_parent()
	await main._fade(1.0, 0.5)
	rig.follow = null
	rig.active = false
	remove_child(world)
	hud.set_explore(true)
	Audio.play_music(Looks.tune(lid))
	var ex := Expedition.new()
	add_child(ex)
	ex.start(self, lid)
	if explore:
		hud.show_banner(str(info.name), "New waters", UI.TEAL, 2.0)
	else:
		hud.show_banner(str(info.name), "", UI.TEAL, 1.6)
		if ex.happening:
			get_tree().create_timer(2.6).timeout.connect(ex.happening.hello)
	main._fade(0.0, 0.6)
	if explore:
		ex.busy = true
		await get_tree().create_timer(0.7).timeout
		ex.busy = false
		var iv := hud.dialog(str(info.name), 620)
		iv.add_child(hud.scene_image(str(info.scene), 220))
		var il := UI.ink(Keys.say(str(info.arrive)), 20)
		il.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		iv.add_child(il)
		hud.button_row(iv, [UI.button("Go ashore", func(): hud.close(iv), true, 180)])
	var res: Dictionary = await ex.finished
	Audio.play_music(home_music(int(G.state.get("day", 1))))
	await main._fade(1.0, 0.6)
	# (out of the tree at once: it clears up after itself, and that must not come after home has been made ready)
	ex.queue_free()
	ex.get_parent().remove_child(ex)
	add_child(world)
	if world.env:
		Gfx.watch(world.env, [world.sun, world.moon])
	move_child(world, 0)
	rig.active = true
	rig.make_current()
	hud.set_explore(false)
	_snow(home_snow())
	_weather()
	world.set_daylight(0.0, 0.0)
	world.set_tide(world.tide_target, true)
	G.state.brass = int(G.state.brass) + int(res.brass)
	G.state.glass = int(G.state.glass) + int(res.glass)
	G.state.charts = int(G.state.charts) + int(res.charts)
	G.changed.emit()
	_refresh_buildings()
	await get_tree().process_frame
	main._fade(0.0, 0.6)
	await _trip_summary(res)
	var back := pts.duplicate()
	back.reverse()
	rig.follow = boat
	await _sail(back)
	rig.follow = null
	rig.focus(old_t, old_z)
	girl.visible = true
	seal.visible = true
	girl.walk(road_route(girl.position, GIRL_HOME))
	seal.walk(road_route(seal.position, GIRL_HOME + SEAL_OFF))
	busy = false
	_update_actions()

func _trip_summary(res: Dictionary) -> void:
	var v := hud.dialog("Home from %s" % str(res.place), 600)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 22)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	for k in ["brass", "glass", "charts"]:
		if int(res[k]) <= 0:
			continue
		var b := HBoxContainer.new()
		b.add_child(UI.icon(k, 36))
		b.add_child(UI.ink("+%d" % int(res[k]), 26, "AlegreyaSans-Bold"))
		h.add_child(b)
	if h.get_child_count() == 0:
		h.add_child(UI.ink("The bag came home empty.", 20))
	v.add_child(h)
	if int(res.raw_brass) > 0:
		var bonus := "The seal's nose for salvage adds 20%."
		if G.has_relic("feather"):
			bonus = "The seal's nose and the Storm Feather add %d%%." % roundi((1.2 * Expedition.feather_k() - 1.0) * 100.0)
		v.add_child(UI.ink(bonus, 16))
	for line in res.got:
		v.add_child(UI.ink("- " + str(line), 18))
	var done := [false]
	hud.button_row(v, [UI.button("Good", func(): hud.close(v); done[0] = true, true, 160)])
	while not done[0]:
		await get_tree().process_frame

# speed in metres a second; with: someone sitting in the boat
func _sail(pts: Array, going := 6.0, with: Walker = null) -> void:
	if with:
		with.pup.carried(true)
	for i in range(1, pts.size()):
		var a: Vector3 = pts[i - 1]
		var b: Vector3 = pts[i]
		var dur := maxf(a.distance_to(b) / going, 0.05)
		var d := b - a
		boat.rotation.y = atan2(d.x, d.z)
		var tw := create_tween()
		tw.tween_method(func(k):
			boat.position = a.lerp(b, k)
			if with:
				with.position = boat.position + Vector3(0, world.tide + 0.55, 0) + d.normalized() * 0.5, 0.0, 1.0, dur)
		await tw.finished
	if with:
		with.pup.carried(false)

func _catch(p: String) -> void:
	var pd: Dictionary = G.PETS[p]
	var v := hud.dialog("Befriend the %s" % pd.name, 640)
	var h := HBoxContainer.new()
	h.add_child(UI.sprite_rect(pd.sprite, Vector2(150, 130)))
	h.add_child(UI.ink("Hold out a treat at just the right moment. The seal helps.", 19))
	v.add_child(h)
	var mg := Minigame.new()
	mg.setup(0.8 + float(pd.get("catch", 5)) * 0.08, 0.17)
	v.add_child(mg)
	var res := [0]
	mg.finished.connect(func(ok: bool): res[0] = 1 if ok else 2)
	while res[0] == 0:
		await get_tree().process_frame
	await get_tree().create_timer(0.4).timeout
	hud.close(v)
	var r := hud.dialog("New Friend!" if res[0] == 1 else "Not This Time", 520)
	if res[0] == 1:
		G.state.pets.append(p)
		r.add_child(UI.sprite_rect(pd.sprite, Vector2(0, 150)))
		r.add_child(UI.ink("The %s comes home with you.\n%s" % [pd.name, pd.desc], 20))
		if p == "hermit":
			G.state.light_max = int(G.state.light_max) + 2
			G.state.light = int(G.state.light) + 2
		Audio.sfx("fanfare")
		if world.is_inside_tree():
			_refresh_buildings()
	else:
		r.add_child(UI.ink("It scuttles off. Try again.", 20))
	var ok2 := [false]
	hud.button_row(r, [UI.button("Good", func(): hud.close(r); ok2[0] = true, true)])
	while not ok2[0]:
		await get_tree().process_frame
	G.changed.emit()

# ---------- per frame ----------
func _process(delta: float) -> void:
	t += delta
	boat.alt = world.tide + 0.05 + sin(t * 1.6) * 0.05 - boat.position.y
	for w in wild:
		if is_instance_valid(w.node):
			var sp: Node3D = w.node.get_node_or_null("Spark")
			if sp:
				var k := 0.5 + 0.5 * sin(t * 3.0 + w.pos.x)
				sp.modulate.a = 0.35 + 0.5 * k
				sp.position.y = w.node.metres() + 0.35 + k * 0.15
	_navigator_idles(delta)
	_lie(delta)
	if snowfall:
		snowfall.position = rig.target + Vector3(-1.5, 15.0, 2.0)
	_hold_beam_there()
	if dir.phase == "day" and Engine.get_process_frames() % 90 == 0 and not busy and requests.settled() and not hud.has_dialog() and not hud.exploring:
		var l := Feats.check()
		if not l.is_empty():
			var told := Feats.told(l)
			hud.show_banner(told[0], told[1], UI.GOLD, 3.2)
			Audio.sfx("chest", 0.8)
	if aim_ring:
		if not flare_aim:
			_flare_off()
		else:
			var over := ground_pick(Pad.pointer(self))
			if over != Vector3.INF:
				aim_ring.position = over + Vector3(0, 0.12, 0)
	if dir.phase == "night" and Engine.get_process_frames() % 8 == 0:
		hud.refresh_beam()
		hud.refresh_next()
	if not hold_marks.is_empty():
		_watch_holds()
	marks.follow(dir.enemies if dir.phase == "night" else [], rig.dist if dir.phase == "night" else 0.0)
	life.set_light(world.night, world.dusk)
	life.set_calm(dir.phase != "night")
	if Engine.get_process_frames() % 12 == 0:
		life.set_walkers(([keeper, girl, seal] + pet_nodes).filter(is_instance_valid).map(func(n): return n.position))
	if Input.is_key_pressed(KEY_F12) and not _shot_lock:
		_shot_lock = true
		var img := get_viewport().get_texture().get_image()
		DirAccess.make_dir_recursive_absolute("user://screenshots")
		img.save_png("user://screenshots/tidelight_%d.png" % Time.get_unix_time_from_system())
		G.toast.emit("Screenshot saved.")
		get_tree().create_timer(0.5).timeout.connect(func(): _shot_lock = false)

var _shot_lock := false

# ---------- dusk: the Keeper's briefing for tonight ----------
func _briefing() -> int:
	var d := int(G.state.day)
	var ni := Nights.info(d)
	var calm := G.is_calm(d)
	var v := hud.dialog("Night %d: %s" % [d, ni.name], 720 if calm else 1130)
	# side by side: what the Keeper has to say, and what is coming. (One under the other it is too tall for a small screen, and
	# whoever has set the writing to Larger would get it smaller instead)
	var left: VBoxContainer = v
	var right: VBoxContainer = v
	if not calm:
		var both := HBoxContainer.new()
		both.add_theme_constant_override("separation", 26)
		v.add_child(both)
		left = VBoxContainer.new()
		right = VBoxContainer.new()
		for c in [left, right]:
			(c as VBoxContainer).add_theme_constant_override("separation", 12)
			both.add_child(c)
		left.custom_minimum_size.x = 430
		right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		right.alignment = BoxContainer.ALIGNMENT_CENTER
	var count := func(): pass
	var glass_btn := UI.button("", func(): pass)
	left.add_child(hud.scene_image(Nights.image(d), 190 if calm else 236))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	h.add_child(UI.sprite_rect("keeper_point", Vector2(78, 96)))
	var q := UI.ink("\"%s\"" % ni.brief, 20)
	q.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	q.custom_minimum_size.x = 520 if calm else 320
	h.add_child(q)
	left.add_child(h)
	for m in ni.mods:
		if m == "calm":
			continue
		var r := HBoxContainer.new()
		r.add_theme_constant_override("separation", 10)
		r.add_child(UI.icon(Nights.MODS[m].icon, 30))
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", 0)
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.add_child(UI.ink(Nights.MODS[m].name, 20, "AlegreyaSans-Bold"))
		var dl := UI.ink(Nights.MODS[m].desc, 17)
		dl.custom_minimum_size.x = 560
		col.add_child(dl)
		r.add_child(col)
		right.add_child(r)
	var star := Nights.named(d)
	if not star.is_empty():
		var sr := HBoxContainer.new()
		sr.add_theme_constant_override("separation", 10)
		sr.add_child(UI.sprite_rect(str(star.k) + "_main", Vector2(54, 46)))
		var sc := VBoxContainer.new()
		sc.add_theme_constant_override("separation", 0)
		sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sc.add_child(UI.ink(str(star.name), 20, "AlegreyaSans-Bold"))
		var sd := UI.ink("\"%s\"" % star.says, 17)
		sd.custom_minimum_size.x = 560
		sc.add_child(sd)
		sr.add_child(sc)
		right.add_child(sr)
	if not G.is_calm(d):
		var pv := Director.preview(d)
		var row := HFlowContainer.new()
		row.alignment = FlowContainer.ALIGNMENT_CENTER
		row.add_theme_constant_override("h_separation", 18)
		row.add_theme_constant_override("v_separation", 4)
		for k in pv:
			var b := HBoxContainer.new()
			b.add_child(UI.sprite_rect(k + "_main", Vector2(44, 36)))
			var nm: String = G.ENEMIES[k].name
			if k == "crab" and Nights.has(d, "swarm"):
				nm = "Small crabs"
			b.add_child(UI.ink("%s x%d" % [nm, pv[k]], 18, "AlegreyaSans-Bold"))
			row.add_child(b)
		right.add_child(row)
		var fl := UI.ink("", 16)
		fl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		left.add_child(fl)
		if G.wound(d) < 0.98 or G.word_out(d):
			var heard := UI.ink("%s is still hurt from last time: %d%% left to do." % [str(G.ENEMIES[Nights.boss(d).k].name), ceili(G.wound(d) * 100.0)] if G.wound(d) < 0.98 else "Word gets about: %s, and they leave %d brass more behind." % [G.word_says(d), _word_pays(d)], 17, "AlegreyaSans-Bold")
			heard.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			left.add_child(heard)
		count = func():
			var n := 0 if "noflare" in hung else _flares_tonight() + int("flare" in taken)
			fl.text = Keys.say("Signal flares tonight: %d  (press {flare}, then click where it should land)") % n
			var out := GlassBox.wanted(taken, hung)
			glass_btn.text = "Glass box" if out.is_empty() else "Glass box: %d taken, %d" % [out.size(), GlassBox.sum(out, d)]
	# (what was chosen stays chosen if somebody goes back to look at something first)
	hung = hung.filter(func(k): return k in Dares.offers(d))
	taken = taken.filter(func(k): return k in GlassBox.offers()) if GlassBox.open(d) else []
	Dares.show(right, d, hung, count)
	count.call()
	var go := [0]
	var lbl := "Rest" if G.is_calm(d) else "Light the lamps"
	var row2: Array = [UI.button("Not yet", func(): hud.close(v); go[0] = 1), UI.button(lbl, func(): hud.close(v); go[0] = 2, true, 220)]
	glass_btn.visible = GlassBox.open(d)
	glass_btn.icon = Art.tex("ui/icon_glass")
	glass_btn.add_theme_constant_override("icon_max_width", 24)
	glass_btn.tooltip_text = "Things for tonight only, for sea glass."
	glass_btn.pressed.connect(func(): GlassBox.show(hud, taken, hung, count))
	row2.insert(1, glass_btn)
	hud.button_row(v, row2)
	while go[0] == 0:
		await get_tree().process_frame
	return 0 if go[0] == 1 else 1

# what is left on the beach by those who have heard of us, and came better prepared
func _word_pays(d: int) -> int:
	return G.word(d) * (3 + d / 12)

func _flares_tonight() -> int:
	return Director.flares_max(int(G.state.day))

# ---------- the signal flare ----------
func toggle_flare() -> void:
	if dir.phase != "night" or busy:
		return
	var kinds := Director.flare_kinds(int(G.state.day))
	if flare_aim and kinds.size() == 1:
		_flare_off()
		return
	if dir.flares <= 0:
		G.toast.emit("No flares left tonight." if not dir.dared("noflare") else "The box is empty. That was the dare.")
		return
	if flare_aim or not flare_kind in kinds:
		flare_kind = kinds[(kinds.find(flare_kind) + 1) % kinds.size()]
		Audio.sfx("click", 0.7)
	flare_aim = true
	var q: Dictionary = Director.FLARES[flare_kind]
	hud.set_hint("%s: %s. Click where it should land.%s" % [q.name, q.does, ("  {flare}: another kind." if kinds.size() > 1 else "") + "  Right-click: never mind."])
	if aim_ring:
		aim_ring.queue_free()
	aim_ring = fx.range_ring(Vector3(0, -50, 0), Director.flare_r() * float(q.r), Color(q.col, 0.9))
	hud.refresh_night()

func _flare_off() -> void:
	flare_aim = false
	hud.set_hint("")
	if aim_ring:
		aim_ring.queue_free()
		aim_ring = null

# the ground under the mouse: step along the ray until it goes below the land or the sea
func ground_pick(screen: Vector2) -> Vector3:
	var o := rig.project_ray_origin(screen)
	var d := rig.project_ray_normal(screen)
	var p := o
	for i in 600:
		p += d * 0.25
		var g := maxf(world.ground_y(p.x, p.z), world.tide)
		if p.y <= g:
			return Vector3(p.x, g, p.z)
	return Vector3.INF

# ---------- lanterns snuffed by moths, and the girl who lights them again ----------
var _dark_said := -99.0

func _on_snuffed(l: Dictionary) -> void:
	dark_marks[l.pos] = _mark((l.pos as Vector3) + Vector3(0, 2.0, 0), Color(1.0, 0.78, 0.35))
	if not G.state.unlock_seen.has("snuff_tip"):
		G.state.unlock_seen["snuff_tip"] = true
		hud.show_banner("A Lantern Went Out", "Click the dark lantern to send the girl to relight it", UI.GOLD, 2.4)
	elif t - _dark_said > 14.0:
		# not one for every lantern: a gale or a manta takes a great many
		_dark_said = t
		G.toast.emit("A road lantern went out.")

func _on_relit(l: Dictionary) -> void:
	var m = dark_marks.get(l.pos)
	if m and is_instance_valid(m):
		m.queue_free()
	dark_marks.erase(l.pos)

# an Anchor Squid has hold of a defence: say so, and mark it until it lets go
var hold_marks := {}
func _on_grabbed(tw: Tower) -> void:
	if hold_marks.has(tw):
		return
	hold_marks[tw] = _mark(tw.position + Vector3(0, tw.pup.metres() + 0.9, 0), Color(0.80, 0.62, 1.0))
	if not G.state.unlock_seen.has("hold_tip"):
		G.state.unlock_seen["hold_tip"] = true
		hud.show_banner("Held Fast", "A defence is no use while an Anchor Squid has hold of it. The others can shoot it off", UI.VIOLET, 2.6)
	else:
		G.toast.emit("%s has hold of a %s." % [{"raiddiver": "A Raider Diver", "steamer": "The magnet"}.get(tw.grabbed.kind if is_instance_valid(tw.grabbed) else "", "An Anchor Squid"), G.TOWERS[tw.kind].name])

func _watch_holds() -> void:
	for tw in hold_marks.keys():
		if not is_instance_valid(tw) or tw.is_queued_for_deletion() or tw.grabbed == null or not is_instance_valid(tw.grabbed) or dir.phase != "night":
			if is_instance_valid(hold_marks[tw]):
				hold_marks[tw].queue_free()
			hold_marks.erase(tw)

func _on_hollow_low(_e: Enemy) -> void:
	hud.show_banner("It's Coming Down", "Everything can reach it now", Color(0.55, 0.98, 0.90), 2.2)
	rig.shake = 1.0

# an exclamation mark over something that wants a click
func _mark(at: Vector3, col: Color) -> Label3D:
	var m := Label3D.new()
	m.text = "!"
	m.font = UI.font("CinzelDecorative-Bold")
	m.font_size = 96
	m.pixel_size = 0.01
	m.modulate = col
	m.outline_modulate = Color(0.1, 0.05, 0.0, 0.9)
	m.outline_size = 18
	m.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	m.no_depth_test = true
	m.position = at
	world.add_child(m)
	return m

func _clear_dark_marks() -> void:
	for k in dark_marks:
		if is_instance_valid(dark_marks[k]):
			dark_marks[k].queue_free()
	dark_marks.clear()
	for k in seal_marks:
		if is_instance_valid(seal_marks[k]):
			seal_marks[k].queue_free()
	seal_marks.clear()
	for k in shard_marks:
		if is_instance_valid(shard_marks[k]):
			shard_marks[k].queue_free()
	shard_marks.clear()
	relight_queue.clear()
	if relighting:
		relighting = false
		girl.walk(road_route(girl.position, GIRL_HOME))

func _pick_dark_lantern(screen: Vector2):
	var best = null
	var bd := 60.0
	for l in dir.dark:
		var p: Vector3 = l.pos
		if rig.is_position_behind(p):
			continue
		var sc := rig.unproject_position(p + Vector3(0, 0.8, 0))
		var dd := sc.distance_to(screen)
		var m = dark_marks.get(p)
		if m and is_instance_valid(m):
			dd = minf(dd, rig.unproject_position(m.position).distance_to(screen))
		if dd < bd:
			bd = dd
			best = l
	return best

func _send_girl(l: Dictionary) -> void:
	if l in relight_queue:
		return
	relight_queue.append(l)
	var m = dark_marks.get(l.pos)
	if m and is_instance_valid(m):
		m.modulate = Color(0.6, 0.95, 1.0)
	if not relighting:
		_relight_run()

func _relight_run() -> void:
	relighting = true
	while not relight_queue.is_empty() and dir.phase == "night":
		var l: Dictionary = relight_queue.pop_front()
		if not l.get("snuffed", false):
			continue
		girl.walk(road_route(girl.position, (l.pos as Vector3)))
		girl.speed = 4.0
		var guard := 0.0
		while girl.walking and dir.phase == "night" and relighting:
			await get_tree().process_frame
			guard += get_process_delta_time()
			if guard > 40.0:
				break
		if dir.phase != "night" or not relighting:
			break
		girl.set_pose("girl_point", 1.0)
		await get_tree().create_timer(0.9).timeout
		if dir.phase != "night" or not relighting:
			break
		dir.relight_lantern(l)
	girl.speed = 3.0
	if relighting:
		relighting = false
		girl.walk(road_route(girl.position, GIRL_HOME))

# ---------- the night report, at the top of the morning page ----------
func _night_report(v: VBoxContainer, d: int, st: Dictionary) -> void:
	var ni := Nights.info(d)
	var head := UI.title("Night %d: %s" % [d, ni.name], 22, Color(0.35, 0.2, 0.06))
	head.add_theme_constant_override("outline_size", 0)
	v.add_child(head)
	var spawned := int(st.get("spawned", 0))
	var kills := int(st.get("kills", 0))
	var leaked := int(st.get("leaked", 0))
	var lines: Array = []
	lines.append(["enemy", "Creatures stopped: %d of %d" % [kills, spawned]])
	if leaked == 0:
		lines.append(["light", "Not one reached the lighthouse."])
	else:
		lines.append(["light", "%d reached the lighthouse (%d Light lost)." % [leaked, int(st.get("light_lost", 0))]])
	if st.has("named"):
		lines.append(["glass", "%s %s sent back to the sea: +%d sea glass" % [st.named.name, "were" if st.named.has("both") else "was", int(st.named.glass)]])
	if int(st.get("flares", 0)) > 0:
		lines.append(["sun", "Signal flares fired: %d" % int(st.flares)])
	if int(st.get("snuffed", 0)) > 0:
		lines.append(["light", "Lanterns that went out: %d. Lit again: %d." % [int(st.snuffed), int(st.get("relit", 0))]])
	if int(st.get("fires", 0)) > 0:
		lines.append(["light", "Defences set alight: %d. Put out by the Keeper: %d." % [int(st.fires), int(st.get("doused", 0))]])
	if int(st.get("landed", 0)) > 0:
		lines.append(["tide", "Boats that reached the beach: %d" % int(st.landed)])
	if int(st.get("shelled", 0)) > 0:
		lines.append(["light", "Shots that hit the lighthouse: %d" % int(st.shelled)])
	if int(st.get("away", 0)) > 0:
		lines.append(["tide", "Ships that got away: %d" % int(st.away)])
	if int(st.get("netted", 0)) > 0:
		lines.append(["enemy", "Caught in nets: %d" % int(st.netted)])
	if int(st.get("beaten", 0)) > 0:
		lines.append(["light", "Blows on the door: %d. It held." % int(st.beaten)])
	if int(st.get("shut_out", 0)) > 0:
		lines.append(["light", "Turned away by Wen's storm shutters: %d" % int(st.shut_out)])
	if int(st.get("stooped", 0)) > 0:
		lines.append(["enemy", "Defences stunned by Stormwings: %d" % int(st.stooped)])
	if int(st.get("mists", 0)) > 0:
		lines.append(["sun", "Mist burned away: %d" % int(st.mists)])
	if int(st.get("squids", 0)) > 0:
		lines.append(["enemy", "Defences an Anchor Squid took hold of: %d" % int(st.squids)])
	for q in [["frozen", "tide", "Defences frozen: %d"], ["inked", "enemy", "Defences inked: %d"], ["sealed", "enemy", "Defences sealed shut: %d"], ["undermined", "enemy", "Defences knocked over from underneath: %d"], ["shocked", "moon", "Shocks off the Storm Rams: %d"],
			["bottles", "glass", "Storms let out of bottles: %d"], ["blown_off", "tide", "Shots blown aside: %d"], ["battered", "light", "Times the rock was struck: %d"], ["called", "moon", "Times the tide was called: %d"], ["purse", "brass", "Brass got back from Purse Beasts: %d"],
			["robbed", "brass", "Brass that went out of the door in a purse: %d"], ["wedged", "light", "Stopped by the Door Wedges: %d"]]:
		if int(st.get(q[0], 0)) > 0:
			lines.append([q[1], q[2] % int(st[q[0]])])
	if int(st.get("ally", 0)) > 0:
		lines.append(["sun", "The Serpent came when she was called."])
	if int(st.get("reserve", 0)) > 0:
		lines.append(["light", "The Reserve Lamp was needed."])
	if int(st.get("boomed", 0)) > 0:
		lines.append(["light", "Light saved by the Harbour Boom: %d" % int(st.boomed)])
	if int(st.get("proofed", 0)) > 0:
		lines.append(["light", "Moths beaten by the moth-proof glass: %d" % int(st.proofed)])
	if int(st.get("struck", 0)) > 0:
		lines.append(["moon", "Lightning strikes on the island: %d" % int(st.struck)])
	if lines.size() > 9:
		lines.resize(9)
	for ln in lines:
		var r := HBoxContainer.new()
		r.add_theme_constant_override("separation", 8)
		r.add_child(UI.icon(ln[0], 24))
		r.add_child(UI.ink(ln[1], 18))
		v.add_child(r)
	# damage done, best first, as bars
	var dm: Dictionary = st.get("dmg", {})
	var keys: Array = dm.keys()
	keys.sort_custom(func(a, b): return float(dm[a]) > float(dm[b]))
	var top := 1.0
	for k in keys:
		top = maxf(top, float(dm[k]))
	var kb: Dictionary = st.get("kills_by", {})
	var shown := 0
	for k in keys:
		if float(dm[k]) < 1.0 or shown >= 6:
			continue
		shown += 1
		var r := HBoxContainer.new()
		r.add_theme_constant_override("separation", 10)
		var nm := UI.ink(String(Nights.SRC_NAMES.get(k, k)), 17, "AlegreyaSans-Bold")
		nm.custom_minimum_size.x = 150
		nm.autowrap_mode = TextServer.AUTOWRAP_OFF
		r.add_child(nm)
		var bar := ColorRect.new()
		bar.color = Color(0.55, 0.34, 0.12, 0.85) if shown == 1 else Color(0.42, 0.36, 0.28, 0.7)
		bar.custom_minimum_size = Vector2(maxf(6.0, 300.0 * float(dm[k]) / top), 16)
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.add_child(bar)
		var txt := "%s damage" % _thousands(int(dm[k]))
		if int(kb.get(k, 0)) > 0:
			txt += ", %d stopped" % int(kb[k])
		r.add_child(UI.ink(txt, 16))
		v.add_child(r)

static func _thousands(n: int) -> String:
	var s := str(n)
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return s + out
