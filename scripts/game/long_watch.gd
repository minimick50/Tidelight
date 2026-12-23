class_name LongWatch
extends RefCounted
# What comes after the story: the Long Watch, every night from 121 on, for as long as anybody can keep the light. The nights are not
# written down one by one. Each is made from its own number, so it is the same night however often it is tried: a theme (which creatures,
# what weather, what the Keeper says), and every fourth night the shape of somebody who has been here before, with nobody in it.
# After each of those nights a present comes, one of three, and presents add up.

const FROM := 121

static func on(d: int) -> bool:
	return d >= FROM

# how many nights of it have been kept
static func kept(d: int) -> int:
	return maxi(0, d - FROM)

static func _rng(d: int, salt := 0) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = d * 91837 + salt * 7001 + 17
	return r

# ---------- the nights ----------
const THEMES := [
	{"mix": {"crab": 2.2, "urchin": 2.0, "bellcrab": 1.8, "wreckback": 1.0, "saltback": 0.6}, "k": 0.85, "mods": ["ironshell", "swarm", "fog"], "scene": "night_one",
		"names": ["The Old Beach", "Shells", "Low Water", "The First Lot Again", "Driftwood"],
		"briefs": ["Crabs. Just crabs, and a few friends of crabs. I nearly said how nice.", "I counted the shells on the step this morning and there was one more than yesterday, and it was looking at me.", "It's like old times. I didn't like the old times, but I know where everything is."]},
	{"mix": {"cook": 1.4, "raider": 2.0, "rowboat": 1.2, "brig": 1.0, "raiddiver": 1.0}, "mods": ["fires", "blackout", "fog"], "scene": "stranger_panels",
		"names": ["No Captain", "Loose Sails", "Somebody's Cousins", "Black Paint", "A Fire on the Water"],
		"briefs": ["There's always somebody who hasn't heard it's over. Go gently. Not too gently.", "They've got a new flag and it's the old flag upside down. I don't think they've thought it through.", "I can smell onions. Good ones, this time. He's been practising."]},
	{"mix": {"moth": 1.6, "stormwing": 1.0, "ragwing": 0.5, "tern": 0.9, "brollybat": 1.0, "kingfisher": 1.2, "whistlebird": 0.7, "crab": 2.2}, "k": 0.82, "mods": ["gale", "storm", "snuffers"], "scene": "west_winds",
		"names": ["All Wings", "Look Up", "Feathers", "What the Wind Had", "A Noise on the Roof"],
		"briefs": ["Everything that's coming tonight is coming over the top. Get your hat.", "Pell won't come out of the kitchen. He says he can hear beaks.", "I've put a net over the washing. It isn't to keep the washing in."]},
	{"mix": {"stalker": 1.4, "graveeel": 0.8, "suit": 1.4, "squid": 0.4, "skipper": 1.6, "sealserpent": 0.7, "crab": 1.4}, "mods": ["toll", "fog"], "scene": "drowned_town",
		"names": ["Under the Water", "Nothing on Top", "A Flat Calm Sea", "What the Seal Saw", "Bubbles"],
		"briefs": ["The water's gone flat. I don't like it flat. Something's holding it down.", "The seal came in at noon and got under my bed, and it doesn't fit.", "You won't see them till they're on the step. Listen for the bells."]},
	{"mix": {"glassback": 1.2, "splinter": 1.0, "tern": 0.7, "ramhead": 0.8, "crab": 1.6}, "mods": ["shards", "ironshell"], "scene": "north_night",
		"names": ["Dark Glass", "Mind Your Feet", "The Black Garden", "It Grows Back", "Edges"],
		"briefs": ["It's growing by the road again. I've sharpened the hammer. You can't sharpen a hammer, but I felt better.", "Light runs off that lot. Iron doesn't. I've told the harpoons they're needed and I think they sat up.", "If you hear a noise like the good glasses, it isn't the good glasses."]},
	{"mix": {"sealserpent": 1.0, "spikemine": 1.2, "crab": 2.0, "glassback": 0.7, "skipper": 1.2}, "mods": ["snow", "fog"], "scene": "winter_station",
		"names": ["Snow Again", "A Cold Snap", "Ice on the Rope", "Frost Fair", "The Yellow Flag"],
		"briefs": ["It's snowing. H. has sent a card. There's jam on it.", "Keep the road lanterns lit. A winch will work if it's warm. So will I.", "I've knitted everything a hat. Don't laugh. The mortar suits it."]},
	{"mix": {"jestercrab": 1.8, "pursebeast": 0.7, "lacemoth": 0.8, "moth": 1.2, "crab": 1.6}, "mods": ["snuffers", "twin"], "scene": "pearl_theatre",
		"names": ["A Matinee", "By Popular Demand", "Second Night", "Noises Off", "Encore"],
		"briefs": ["Mr Pym's sent tickets, and I said we've a show of our own, thank you.", "They hop, and then they bow. I found myself clapping. I've sat on my hands.", "There's a purse out there with teeth in it. Get back what it's eaten."]},
	{"mix": {"pipecroc": 0.9, "kelpwife": 0.8, "crab": 2.4, "urchin": 1.6, "saltback": 0.4}, "mods": ["toll", "spring"], "scene": "mangrove_lookout",
		"names": ["Mud Season", "Slow Music", "Bertram's Friend", "Reeds", "Something in the Weed"],
		"briefs": ["Bertram says it's only being friendly. Bertram's never been hurried by a tune.", "Get whoever's mending them, and then get whoever's playing for them. In that order.", "If your foot starts tapping, stand on it."]},
	{"mix": {"kingfisher": 1.2, "drillmole": 1.0, "waxseal": 1.0, "buoy": 1.2, "crab": 1.6}, "mods": ["blackout", "gale"], "scene": "whale_house",
		"names": ["Clockwork", "Wound Too Tight", "Under the Floor", "Red Wax", "Tick"],
		"briefs": ["I can hear ticking and I've stopped all the clocks.", "There's one that stamps things shut. I've my hammer here. Point.", "Rook's standing at the window with a screwdriver and a look on her face. Mind out for her as well."]},
	{"mix": {"inkwell": 1.1, "lacemoth": 0.9, "wickrat": 1.1, "crab": 1.8, "suit": 0.8}, "mods": ["twin", "fog", "snuffers"], "scene": "moon_well",
		"names": ["Two Moons", "Small Hours", "Ink and Lace", "A Light-Fingered Night", "Receipts"],
		"briefs": ["It's left another receipt. It says WITH THANKS. I'm running out of frames.", "Its handwriting's still better than mine. I've been practising my Ks.", "The tide can't make its mind up. I know how it feels. I've been up since four."]},
	{"mix": {"cloudram": 0.8, "brollybat": 1.0, "whistlebird": 0.9, "stormwing": 0.9, "crab": 2.0}, "k": 0.88, "mods": ["storm", "gale"], "scene": "round_window",
		"names": ["Weather", "Umbrellas Up", "Rough", "Wool and Thunder", "The Glass Is Falling"],
		"briefs": ["The glass is falling. It's fallen off the wall, in fact.", "Leave the sheep to the lamps. Everything with a rope on it gets a shock.", "When it whistles, everything runs. I ran. I was only going to the shed."]},
	{"mix": {"strider": 0.4, "treelobster": 0.5, "wreckback": 0.8, "saltback": 0.7, "ramhead": 0.9, "crab": 1.0}, "mods": ["ironshell", "shards", "toll"], "scene": "first_keeper",
		"names": ["The Big Ones", "Heavy Feet", "The Cups Are Rattling", "Slow and Tall", "Don't Look Up"],
		"briefs": ["The cups are rattling. There won't be many. There don't need to be.", "Nothing slows that lot down. Start early and don't stop.", "I went under one once, by mistake. It said sorry. You could tell."]},
	{"mix": {}, "mods": ["fog", "gale", "toll", "shards", "twin", "storm"], "scene": "home_lights",
		"names": ["All Sorts", "Everybody", "One of Each", "A Full House", "The Whole Coast"],
		"briefs": ["I looked through the telescope and then I looked through the other end. It's better through the other end.", "There's one of everything out there. It's like that boat with the animals, but they're cross.", "Wen says it's thinning out. Wen's in the harbour with all her lamps lit, so she can say what she likes."]},
]

const CALM := ["Nothing tonight. The girl's reading to the seal. It's a book about fish, and the seal keeps turning back a page.",
	"Not a thing on the water. Pell's asleep in the bath, with his helmet on. I've put a towel over him.",
	"A night off. I got as far as sitting down, and then I went round and did all the lamps anyway."]

# whoever has been here before: the sea remembers their shape
const SHAPES := {
	"boss": {"mod": "boss", "say": "It's the Wreck. It's the shape of the Wreck. There's a claw, and there's nothing in it, and I don't suppose that'll make a lot of difference to the door."},
	"hollow": {"mod": "hollow", "say": "Stormhead's where I left it, with its lamp lit. So whatever that is up there, it isn't Stormhead. Bring it down all the same."},
	"whale": {"mod": "whale", "say": "She went by on Sunday with the calf. That isn't her. That's just the sea thinking about her, and hitting us with it."},
	"puppeteer": {"mod": "puppeteer", "say": "Mr Pym's sat in my kitchen eating toast. So who's that? Get the crabs first. You know how it goes."},
	"walkingtree": {"mod": "walkingtree", "say": "The tree's back on its point, with a boat tied up to it. This one's got no birds in. That's how you tell. Put a net in its way."},
	"organfish": {"mod": "organfish", "say": "It's playing something with no tune in it. Miss Quill would be very upset. Wait till it has to breathe."},
	"moonammonite": {"mod": "moonammonite", "say": "Four moons, and none of them the right one. I've written to the Moon Well, and they say theirs is in, and asleep."},
	"galebird": {"mod": "galebird", "say": "The abbey's got its weathercock back, and I had a postcard from it. So ring every bell you've got at whatever that is."},
	"lionship": {"mod": "lionship", "say": "She sold the balloon. She keeps goats now. I had a cheese off her last week. That thing up there didn't come with a cheese."},
	"steamer": {"mod": "steamer", "say": "Finch broke the real one up for scrap and he's still finding spoons. This is the hole it left. Wait till it drops its load."},
}

static func _cycle(d: int) -> int:
	return kept(d) / THEMES.size()

# every theme comes once before any of them comes again, in a new order each time
static func theme(d: int) -> Dictionary:
	var order := range(THEMES.size())
	var r := _rng(_cycle(d), 5)
	for i in range(order.size() - 1, 0, -1):
		var j := r.randi_range(0, i)
		var o = order[i]
		order[i] = order[j]
		order[j] = o
	return THEMES[order[kept(d) % THEMES.size()]]

static func shape(d: int) -> String:
	var all := SHAPES.keys()
	var n := kept(d) / 4
	var r := _rng(n / all.size(), 9)
	for i in range(all.size() - 1, 0, -1):
		var j := r.randi_range(0, i)
		var o = all[i]
		all[i] = all[j]
		all[j] = o
	return all[n % all.size()]

static var _made := {}
static func info(d: int) -> Dictionary:
	if _made.has(d):
		return _made[d]
	var r := _rng(d, 1)
	var t := theme(d)
	var out := {"name": "", "mods": [], "k": float(t.get("k", 1.0)), "mix": {}, "brief": "", "scene": t.scene}
	var turn := _cycle(d)
	out.name = t.names[(turn + r.randi() % 2) % t.names.size()]
	out.brief = t.briefs[turn % t.briefs.size()]
	if G.is_calm(d):
		out = {"name": "A Night Off", "mods": ["calm"], "k": 0.0, "mix": {"crab": 1}, "brief": CALM[(d / 14) % CALM.size()], "scene": "island_sunset"}
		_made[d] = out
		return out
	var mix: Dictionary = t.mix
	if mix.is_empty():
		# one of everything: eight kinds out of all there are
		var kinds: Array = G.ENEMY_UNLOCK.keys().filter(func(k): return not k in ["raider", "rowboat", "brig"])
		mix = {"crab": 1.4}
		for i in 8:
			var k: String = kinds[r.randi() % kinds.size()]
			if not mix.has(k):
				mix[k] = 0.9 if float(G.ENEMIES[k].pts) < 9.0 else 0.5
	for k in mix:
		out.mix[k] = float(mix[k]) * r.randf_range(0.75, 1.3)
	var mods: Array = t.mods.duplicate()
	if G.is_spring(d):
		out.mods.append("spring")
	if not "fires" in mods or r.randf() < 0.6:
		out.mods.append(mods[r.randi() % mods.size()])
	# two kinds of weather more and more often
	if r.randf() < 0.25 + 0.01 * kept(d) and out.mods.size() < 2:
		var more: Array = mods.filter(func(m): return not m in out.mods)
		if not more.is_empty():
			out.mods.append(more[r.randi() % more.size()])
	# a crab run on a spring tide would be nothing but crabs
	out.mods = out.mods.filter(func(m): return m != "spring" or G.is_spring(d)).filter(func(m): return m != "swarm" or not G.is_spring(d))
	if G.is_boss(d):
		var s := shape(d)
		out.mods = [SHAPES[s].mod] + out.mods.slice(0, 1)
		out.name = "The Shape of " + shape_name(s)
		out.brief = SHAPES[s].say
		out.k = 0.72
	_made[d] = out
	return out

static func shape_name(k: String) -> String:
	var n := str(G.ENEMIES[k].name)
	return "the " + n.trim_prefix("The ")

# in the same form as Nights.BOSS
static func boss(d: int) -> Dictionary:
	if not on(d) or not G.is_boss(d):
		return {}
	var k := shape(d)
	var was := {}
	for q in Nights.BOSS.values():
		if q.k == k:
			was = q
	return {"k": k, "hint": "The sea has the shape of something in it. Prepare everything.", "button": "Keep the Light", "title": "The Shape of " + shape_name(k),
		"line": "There is nobody in it", "col": Color(0.62, 0.86, 1.0) if was.is_empty() else (was.col as Color).lerp(Color(0.62, 0.86, 1.0), 0.6)}

# now and then one of the creatures with names comes back
static func named(d: int) -> Dictionary:
	if G.is_boss(d) or G.is_calm(d) or kept(d) % 3 != 1:
		return {}
	var days: Array = Nights.NAMED.keys().filter(func(q): return int(q) > 20)
	var n: Dictionary = (Nights.NAMED[days[_rng(d, 3).randi() % days.size()]] as Dictionary).duplicate()
	n["glass"] = maxi(8, int(n.glass))
	return n

# ---------- how hard ----------
# there are no more of them after a while, only tougher ones
static func budget_day(d: int) -> int:
	return mini(d, 126)

static func tough(d: int) -> float:
	return 1.0 if not on(d) else _grown(d) * (1.0 if G.is_boss(d) else 1.06)

static func _grown(d: int) -> float:
	return pow(1.019, kept(d) + 1)

# the shapes are all about as strong as each other, whatever they were in life
static func boss_hp(k: String, d: int) -> float:
	if not on(d):
		return float(G.ENEMIES[k].hp)
	var easy := {"walkingtree": 0.74, "boss": 0.76, "moonammonite": 0.9, "puppeteer": 0.34, "hollow": 0.73, "galebird": 0.66, "lionship": 0.5, "liondeck": 0.4, "organfish": 0.85, "whale": 0.8, "steamer": 0.85}
	return 90000.0 * float(easy.get(k, 1.0)) * _grown(d)

# ---------- presents ----------
# What comes on the morning after a boss: one of three. They add up.
const GIFTS := {
	"harpoon": {"name": "Whalebone Bows", "from": "from the Whale House", "desc": "Harpoons do 12% more damage.", "pic": "harpoon_3"},
	"bell": {"name": "The Abbot's Clapper", "from": "from the Round Window", "desc": "Fog Bells do 20% more damage, and stun for a tenth of a second longer.", "pic": "bell_3"},
	"lamp": {"name": "Better Wicks", "from": "from a rat, with a receipt", "desc": "Beacon Lamps burn 12% hotter.", "pic": "lamp_3"},
	"watch": {"name": "Bertram's Spare Glass", "from": "from the Lookout", "desc": "Storm Watchtowers do 12% more damage.", "pic": "watch_3"},
	"mortar": {"name": "Finch's Heaviest", "from": "from the Salvage Yard", "desc": "Anchor Mortars do 12% more damage.", "pic": "mortar_3"},
	"prism": {"name": "A Blue Pane", "from": "from the glazier", "desc": "Prism Towers burn 12% hotter.", "pic": "prism_3"},
	"wave": {"name": "A Handful of Tide", "from": "from the Moon Well", "desc": "Tide Engines throw 10% more often.", "pic": "wave_3"},
	"barrel": {"name": "Very Old Herring", "from": "from Raiders' Cove", "desc": "Barrels hit 12% harder. Nobody has opened one.", "pic": "barrel_3"},
	"rod": {"name": "A Storm in a Bottle", "from": "from the Mangrove", "desc": "Storm Rods do 12% more damage.", "pic": "rod_3"},
	"kites": {"name": "Four Good Tails", "from": "from Kite Cliffs", "desc": "Fighting Kites do 12% more damage.", "pic": "kites_3"},
	"ice": {"name": "The Bottom of the Pond", "from": "from the Winter Station", "desc": "Ice Houses do 12% more damage.", "pic": "ice_3"},
	"lance": {"name": "A Longer Splinter", "from": "from the Keepers' Stair", "desc": "Crystal Lances do 12% more damage.", "pic": "lance_3"},
	"firefly": {"name": "A Jar with Holes In", "from": "from the Sunken Garden", "desc": "Fireflies burn 12% hotter.", "pic": "firefly_3"},
	"burnglass": {"name": "Reading Glasses", "from": "from the Moon Well library", "desc": "Burning Glasses burn 12% hotter.", "pic": "burnglass_3"},
	"thunder": {"name": "Half a Church Bell", "from": "from the Drowned Town", "desc": "Old Thunderer hits 12% harder.", "pic": "thunder_3"},
	"beam": {"name": "K.'s Old Reflector", "from": "from Stormhead", "desc": "The lighthouse beam burns 15% hotter.", "pic": "lighthouse_4"},
	"light": {"name": "Eleven Winters of Jam", "from": "from H., at the Winter Station", "desc": "The lamp holds 6 more Light. Do not ask how.", "pic": "ware_tank"},
	"brass": {"name": "A Share in the Theatre", "from": "from Mr Pym", "desc": "Creatures and raiders pay 6% more brass.", "pic": "ware_fittings"},
	"flare": {"name": "Osk's Best Rocket", "from": "from Heron Point", "desc": "One more signal flare every night.", "pic": "ware_shell", "most": 2},
	"serpent": {"name": "Nine Pears", "from": "from the Pear Tree", "desc": "The serpent can be called once more every night.", "pic": "serpent_main", "most": 1},
}

static func have(k: String) -> int:
	return int(G.state.get("gifts", {}).get(k, 0))

# what a defence does more for the presents that are meant for it
static func dmg_k(kind: String) -> float:
	var n := have(kind)
	return 1.0 if n == 0 else 1.0 + n * {"bell": 0.20, "beam": 0.15}.get(kind, 0.12)

static func three(d: int) -> Array:
	var r := _rng(d, 4)
	var kinds := {}
	for t in G.state.towers:
		kinds[str(t.kind)] = true
	var can: Array = GIFTS.keys().filter(func(k): return (not G.TOWERS.has(k) or kinds.has(k)) and have(k) < int(GIFTS[k].get("most", 99)) and (k != "serpent" or bool(G.state.get("ally", false))))
	var out: Array = []
	while out.size() < 3 and not can.is_empty():
		out.append(can.pop_at(r.randi() % can.size()))
	return out

static func take(k: String) -> void:
	if not G.state.has("gifts"):
		G.state.gifts = {}
	G.state.gifts[k] = have(k) + 1
	if k == "light":
		G.state.light_max = G.light_full()

# the page on which one is chosen
static func offer(g: Game, d: int) -> void:
	var v := g.hud.dialog("Something in the Post", 860)
	v.add_child(UI.ink("The post boat has got used to the serpent, and it comes every fourth morning now. There are three parcels, and the postman is only allowed to leave one. He says it is a rule. He looks very sorry about it.", 20))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(row)
	var done := [false]
	for k in three(d):
		var q: Dictionary = GIFTS[k]
		var c := VBoxContainer.new()
		c.custom_minimum_size.x = 250
		c.add_theme_constant_override("separation", 6)
		var pic := UI.sprite_rect(q.pic, Vector2(130, 110))
		pic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		c.add_child(pic)
		for line in [[q.name, 21, "Cinzel"], [q.from, 17, "Alegreya"], [q.desc, 18, "AlegreyaSans-Medium"]]:
			var l := UI.ink(line[0], line[1], line[2])
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			l.custom_minimum_size.x = 240
			c.add_child(l)
		if have(k) > 0:
			var again := UI.ink("You have %s already." % ("one" if have(k) == 1 else str(have(k))), 16)
			again.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			c.add_child(again)
		var sp := Control.new()
		sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
		c.add_child(sp)
		var id: String = k
		var b := UI.button("Take this one", func(): take(id); g.hud.close(v); done[0] = true, true, 180)
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		c.add_child(b)
		row.add_child(c)
	while not done[0]:
		await g.get_tree().process_frame
	Audio.sfx("reveal")

# ---------- what people say ----------
const NAVIGATOR := ["I've started a new chart. It only has one line on it so far, and the line is us.",
	"Nineteen islands, and I've had tea on every one of them. I'm told there's a twentieth. I'm not ready.",
	"I finally drew the coast with no holes in it. Then I looked out of the window and there was a new rock.",
	"A hundred and two lights, last count. I ran out of yellow. I've asked Wen for more yellow.",
	"I've put the serpent on the chart. She keeps moving, so I've drawn her everywhere.",
	"It's very quiet in the west. I check it every night. I'll be checking it when I'm ninety.",
	"The Station's answered a flag with a flag. I think they're playing draughts.",
	"I had a letter from a harbour master who wants to know how we did it. I've written back: tea, and no sleep.",
	"The tides are where the tables say they'll be. I cried a bit. It's a professional matter.",
	"Somebody wrote KEEP GOING on my window in the salt. I think it was the seal. The K's backwards."]
const ROOK := ["I've got no ideas today. I've checked everywhere. Oh! No, here's one.",
	"Aunt Pell's seen the bench. She says it's very nice, and where do I sleep, and I said, where do I what?",
	"I made a thing that makes tea. It made eleven. It won't stop. Would you like a tea? Would you like nine?",
	"I took the kingfisher's key out and put it in backwards and now it sings. It's a hymn. It's quite rude.",
	"The Keeper let me hold the big spanner. THE big spanner. I've not washed my hands.",
	"I've oiled everything twice and I've oiled the seal once. It asked.",
	"Finch sent me a crate marked ODDS AND ENDS. It's all ends. I love it.",
	"What if the lighthouse could WALK. No. No, you're right. We've seen how that goes.",
	"Somebody asked me what I'm building all this for. I said, tonight. It's always for tonight.",
	"I sleep in the glasshouse now. It's warm, and the marigolds don't mind the hammering."]
const PELL := ["The wife came on the ferry. She looked at my socks. She's stopping a fortnight.",
	"It's a nice class of bottom you've got here, now it's been swept.",
	"I've started a garden down there. Kelp, mostly. A crab comes and looks at it. Sideways, but he's very civil.",
	"There was a small dark crab on the step of the town hall, looking at my lamp. Just looking. I left him the lamp.",
	"I bumped into the serpent, at depth. I said after you, and she said, well, she didn't say anything, but after me.",
	"Somebody's put new names on the plinth. No. Somebody's CLEANED the names on the plinth. I thought that was very decent.",
	"You can hear the hundred-odd lamps from down there, if you listen. It's a sort of hum. It's about a G.",
	"I had one of those shapes walk straight through me. It was like a cold draught with opinions.",
	"I told the wife about the bell, and the bird, and all that. She said, and did you wear the thick socks. I said I did.",
	"In for four, out for six. I still do it on dry land. It works on most things."]
const WEN := ["Still here, love? So am I. I thought, she'll want oil. Forty nights I've been wrong about the end of the world, and I've sold oil on every one of them.",
	"I've had the barge painted. It's called KEEP GOING now. The man who did the letters charged me by the letter, or it'd have been longer.",
	"You know that nice light in the west that nobody ever built? There's gulls nesting where it was. I went and had a look. It's only sea. It's lovely.",
	"I brought you a present and then I sold it. I'm sorry, love, it's a sickness. What do you need?",
	"They're charging a penny on Heron Point to look at you through Osk's telescope. I said, does she get any of that? And he went red.",
	"Everybody up the coast's got a little lamp in the window now. You can't sell curtains for love or money.",
	"There was a shape under my keel all the way over. Like a cloud, but wet. I sang at it. It went off. I've not a good voice.",
	"I've a cousin says nobody can keep a light for ever. I said, you've never met her. I said, she only has to do the one night. And then the next one."]

static func says(who: Array, d: int) -> String:
	return who[kept(d) % who.size()]

static func trader_comes(d: int) -> bool:
	return on(d) and kept(d) % 4 == 1
