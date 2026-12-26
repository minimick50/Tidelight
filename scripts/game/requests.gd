class_name Requests
extends Node
# The Keeper's daily request. From day 2, except on the boss day, he asks for one small thing that
# suits the day and can really be done with what the morning started with. It is picked from the
# day number and the state of the game, so loading the morning again gives the same one.
#
# It is kept in G.state.request:
#   d      the day it is for                  id     which one, a key of LIST ("" = none today)
#   n      how many                           what   which defence, island or pet, if it needs one
#   have   how far along                      pay    the reward: {brass or glass or light: how much}
#   done   the goal is reached                paid   the reward has been handed over
#   lost   it can no longer be done           past   the last few ids, so that they do not repeat
# Finished ones are added to G.state.requests_done as {d, id, goal}.

# when: home, trip or night. cap: n is a limit that must not be passed, judged at dawn.
# In the texts {n} is how many, {what} one of them, {many} several of them, {place} an island.
const LIST := {
	"fish": {"when": "home", "goal": "Catch a fish",
		"says": "Nothing in the larder but ship's biscuit, and the biscuit is winning. Catch us a fish?",
		"thanks": "That's supper, then. The biscuit can wait."},
	"two_fish": {"when": "home", "goal": "Catch two fish",
		"says": "The seal ate my supper. Then it ate its own. Two fish ought to settle the matter.",
		"thanks": "One each. Nobody tell the seal about seconds."},
	"new_fish": {"when": "home", "goal": "Catch a kind of fish we have not had",
		"says": "I've a clean page in the Journal and nothing to draw on it. Bring me a fish that I haven't met.",
		"thanks": "Hold it still. Hold it stiller. There, now put it back before it notices."},
	"call_on": {"when": "trip", "goal": "Call on {what}",
		"says": "There's somebody home on one of those islands, and I'm told {what} makes a very good cup of tea. Go and say good morning from me.",
		"thanks": "And how did they look? Well? Good. I worry about people. It's the job."},
	"sunk": {"when": "trip", "goal": "Send the seal in for something",
		"says": "The seal's getting stout. Take him somewhere with a bit of sea round it and send him down for something.",
		"thanks": "Look at him. He's walked past the window with that four times."},
	"sketch": {"when": "trip", "goal": "Draw something new",
		"says": "I haven't been off this rock in a while. Bring me back a drawing of somewhere, would you? Doesn't have to be a good one.",
		"thanks": "Well now. I know that place. I'd forgotten the colour of it."},
	"treasure": {"when": "trip", "goal": "Dig where the map says",
		"says": "You've got a map with a cross on it in that book, and I've got an itch to know. Go and dig it up before I do it myself.",
		"thanks": "Would you look at that. And after all this time."},
	"rocks": {"when": "home", "goal": "Gather {n} things off the rocks",
		"says": "There's good shell going to waste down on the rocks. Have a look before the gulls do.",
		"thanks": "You'd be amazed what this lot fetches."},
	"build": {"when": "home", "goal": "Build a new {what}",
		"says": "I have a {what} in pieces on my workbench, and I would like my workbench back.",
		"thanks": "There. Now I have somewhere to put my tea."},
	"upgrade": {"when": "home", "goal": "Upgrade a {what}",
		"says": "One of the {many} grumbles all night in the wind. Give it an upgrade and let us both sleep.",
		"thanks": "Not a squeak out of it. Lovely."},
	"swap": {"when": "home", "goal": "Put a different defence on a used pad",
		"says": "I lay awake thinking one of those is the wrong thing in the right place. Swap it for another kind?",
		"thanks": "Better. I did the worrying, you did the work."},
	"lantern": {"when": "home", "goal": "Build beside a road lantern",
		"says": "Put something next to a road lantern. It sees further with a light beside it. So do I.",
		"thanks": "Good company, a lantern."},
	"east": {"when": "home", "goal": "Build on the East Sea side",
		"says": "I can hear them paddling about off the east side. Something solid out there would help me sleep.",
		"thanks": "Let them paddle now."},
	"station": {"when": "home", "goal": "Build the Pet Station",
		"says": "The seal is sleeping in my chair. It needs a house of its own. It is not having the chair.",
		"thanks": "A fine house. It is still in my chair."},
	"pool": {"when": "home", "goal": "Dig the Tide Pool",
		"says": "There's a fish in my wash basin. I did not ask how it got there. Dig it a pool, would you?",
		"thanks": "I have my basin back. Thank you."},
	"lamp_room": {"when": "home", "goal": "Rebuild the lamp room",
		"says": "I drew up plans for a new lamp room. That was thirty years ago. Shall we?",
		"thanks": "Thirty years. Would you look at that."},
	"explore": {"when": "trip", "goal": "Set foot on {place}",
		"says": "Nobody has set foot on {place} since my knees were good. Go and see if it's still there.",
		"says_town": "There's a whole town down there, and nobody has called on it in a very long time. It seems rude not to.",
		"says_stair": "My teacher's teacher sat on those steps and was told to pay attention. Go and sit on one for me.",
		"says_winter": "Eleven winters that station's been putting out a yellow flag, and I've seen it every time, and thought somebody ought to answer that. Go and answer that.",
		"says_theatre": "I had a ticket for that theatre once, and I gave it to my brother. Go and see if they've kept my seat.",
		"says_mangrove": "Bertram's stopped writing. He once wrote me four pages about a duck. Go up his ladder and see what's wrong.",
		"says_bones": "You must meet Margaret. She's forty feet long and she's been dead for sixty years, and she's the best company on the coast.",
		"says_pear": "There's a tree a day's row from here with letters in it. I'd go myself. I would. You go.",
		"says_moonwell": "My tables say one tide and the sea says another, and I bought the tables from a very honest man. There's a well out there that might know.",
		"says_abbey": "They'd no lamp at that abbey. They had a window. Go in the morning, and stand where the colours fall.",
		"says_yard": "Barnaby Finch owes me a hinge. Row over. Don't mention the hinge. Look at him as if you know about the hinge.",
		"thanks": "Still there, then. Good."},
	"daymark": {"when": "trip", "goal": "Light the day-mark on Gull Rocks",
		"says": "There's a day-mark on Gull Rocks. I kept it lit for forty years. I would like to see it again.",
		"thanks": "I can see it from the gallery. I may need a minute."},
	"old_lantern": {"when": "trip", "goal": "Light an old lantern on {place}",
		"says": "There are old lanterns on {place} that nobody has lit in years. Just one would cheer me up.",
		"thanks": "One less dark place in the world."},
	"glass": {"when": "trip", "goal": "Bring home {n} pieces of sea glass",
		"says": "The lamp eats glass and the sea makes it for nothing. Bring some home from your trip.",
		"thanks": "The sea does lovely work, when it's in the mood."},
	"note": {"when": "trip", "goal": "Find something written on {place}",
		"says": "People used to write things down. See if anybody left us something to read on {place}.",
		"thanks": "Put it in the journal. I'll want to read that twice."},
	"dig": {"when": "trip", "goal": "Dig up {n} buried things",
		"says": "The seal has been at my cabbages again. Take it somewhere it can dig properly.",
		"thanks": "The cabbages thank you. So do I."},
	"friend": {"when": "trip", "goal": "Befriend the {what}",
		"says": "There's a {what} on {place} and it looks lonely. Or hungry. Take a treat either way.",
		"thanks": "Welcome, small one. Mind the seal."},
	"hold": {"when": "night", "goal": "Lose no more than {n} Light tonight", "cap": true,
		"says": "I have just enough oil for tonight and not a drop over. Don't let them drink it.",
		"thanks": "Enough left for the breakfast lamp. Good."},
	"door": {"when": "night", "goal": "Let nothing reach the door tonight", "cap": true,
		"says": "I have just swept the step. I would like it to stay swept until morning.",
		"thanks": "Not a footprint on it."},
	"bend": {"when": "night", "goal": "Let nothing past the bend in the South Road", "cap": true,
		"says": "See the bend at the foot of the ridge? My father never let one past it. He told me so every single day.",
		"thanks": "He would have found something else to say, mind."},
	"no_flare": {"when": "night", "goal": "Get through the night without a flare", "cap": true,
		"says": "There are not many flares left in the box. See if you can manage without one.",
		"thanks": "Every one still in the box. I counted twice."},
	"flare": {"when": "night", "goal": "Catch {n} creatures in one flare",
		"says": "A flare on one crab is a waste of a good flare. Wait until they bunch up.",
		"thanks": "Now that is how you spend a flare."},
	"relight": {"when": "night", "goal": "Relight a lantern the moths put out",
		"says": "Those moths will have a lantern or two tonight. Send the girl out to light one again.",
		"thanks": "Dark for a minute, lit for years. That's the trade."},
	"all_lit": {"when": "night", "goal": "Every road lantern lit at dawn",
		"says": "I can't abide a gap in a row of lights. All of them burning when the sun comes up, please.",
		"thanks": "Every one of them. I walked down to check."},
	"crabs": {"when": "night", "goal": "Send {n} crabs back to the sea",
		"says": "I tried counting crabs instead of sheep. It does not help. Fewer crabs, please.",
		"thanks": "I slept like a stone."},
	"urchins": {"when": "night", "goal": "Send {n} urchins back to the sea",
		"says": "I trod on a sea urchin once. That was forty years ago. I have not forgotten.",
		"thanks": "My foot feels better already."},
	"moths": {"when": "night", "goal": "Bring down {n} lantern moths",
		"says": "They got into my jumpers last winter. Bring some of them down and we'll call it even.",
		"thanks": "Even. The jumper is past saving."},
	"with": {"when": "night", "goal": "Stop {n} creatures with {many}",
		"says": "Nobody ever thanks the {many}. Let them finish off a few tonight and I'll polish them myself.",
		"thanks": "I have the polish out. A promise is a promise."},
	# chapter 2
	"skerries": {"when": "home", "goal": "Build on the Skerries",
		"says": "I rowed five loads of stone out to the Skerries for those pads. It would be nice if something stood on them.",
		"thanks": "Worth every blister. There were nine."},
	"gallery": {"when": "home", "goal": "Build the Storm Gallery",
		"says": "The lamp can go higher. I have never told anybody that. It can go a good deal higher.",
		"thanks": "I went up and looked. Then I sat down for a while."},
	"hut": {"when": "home", "goal": "Build the Cartographer's Hut",
		"says": "The Navigator is drying her charts on my washing line. Build that woman a house.",
		"thanks": "I have my line back, and somebody to disagree with about the weather."},
	"douse": {"when": "night", "goal": "Put out {n} fires tonight",
		"says": "I've filled every bucket we own. Point me at the fires and I'll do the running.",
		"thanks": "My knees would like a word with you. Later. After tea."},
	"boats": {"when": "night", "goal": "Sink {n} boats before they land",
		"says": "Nobody ever climbed out of a boat that never arrived. Put {n} of them under for me.",
		"thanks": "Wet, cross and rowing home. That's how I like them."},
	"brig": {"when": "night", "goal": "Sink a Gun-Brig",
		"says": "Every third shot is for the lamp. I take that personally. Put one of them on the bottom.",
		"thanks": "She'll make a fine reef in a hundred years."},
	"netted": {"when": "night", "goal": "Catch {n} things in nets",
		"says": "I tied every knot in those nets myself. Let's see them full.",
		"thanks": "Not one knot slipped. I checked. Twice."},
	# chapter 3
	"golden": {"when": "home", "goal": "Build on the island of the golden tree",
		"says": "That tree has stood out there all my life and I never knew. Put something beside it that shoots straight.",
		"thanks": "I sat under it for an hour. Don't tell anybody."},
	"bench": {"when": "home", "goal": "Have Rook build an invention",
		"says": "Rook has two ideas and she is explaining both of them to me at once. Pick one, for pity's sake.",
		"thanks": "Quiet at last. She has started on the next two."},
	"wake": {"when": "home", "goal": "Wake a relic at the standing stones",
		"says": "The basin on that island hums at night, very low. I think it is hungry for glass.",
		"thanks": "I felt that in my teeth. In a good way."},
	"mists": {"when": "night", "goal": "Burn the mist off {n} buoys",
		"says": "If I can't see it I can't hit it, and I can't see my own step. Get some light into that mist.",
		"thanks": "Clear as a bell. I could see my whole step."},
	"wings": {"when": "night", "goal": "Bring down {n} Stormwings",
		"says": "One of them took my hat. It was a good hat. Bring some of them down and look for a hat.",
		"thanks": "Not my hat. But a hat."},
	"held": {"when": "night", "goal": "Kill an Anchor Squid",
		"says": "Something had hold of the dock last night. It let go when I stamped. I would like it to let go for good.",
		"thanks": "I've been up and down the dock. Nothing held on."},
	# chapter 4
	"north": {"when": "home", "goal": "Build on the north shore",
		"says": "All my life I've had my back to the north. Now it has stairs. Put something up there that keeps its eyes open.",
		"thanks": "I can turn my back on it again. That's a compliment."},
	"aims": {"when": "home", "goal": "Change what a defence aims at",
		"says": "They'll all shoot at the same crab if you let them. Have a word with one of the {many} about what to aim at.",
		"thanks": "Sensible. I've told it well done."},
	"buds": {"when": "home", "goal": "Pick {n} crystal buds in the north",
		"says": "Those little crystals up north grow back every night. If they were cabbages I'd be a rich man. Pick me some.",
		"thanks": "They taste terrible. The glass is very good, though."},
	"shards": {"when": "night", "goal": "Break {n} dark crystals",
		"says": "My arm aches, and I want it to ache more. Point me at the black ones tonight and I'll bring the big hammer.",
		"thanks": "I haven't enjoyed breaking something so much since the good teapot."},
	"trip": {"when": "night", "goal": "Trip up a Ramhead",
		"says": "My mother had a goat that did that. You make a loud noise when it's running and it forgets about its feet.",
		"thanks": "Just like the goat. She'd have been delighted."},
	"terns": {"when": "night", "goal": "Bring down {n} Shard Terns",
		"says": "They've had every pane out of the greenhouse. We don't have a greenhouse any more. Bring some of them down.",
		"thanks": "I'm thinking of building another greenhouse. A small one. Out of wood."},
	"suits": {"when": "night", "goal": "Finish an Empty Suit with light",
		"says": "It isn't right, knocking them down and having them get up again. Put a light on one while it's lying there, and let it rest.",
		"thanks": "Pell took his hat off. I didn't know it came off that fast."},
	"steer": {"when": "night", "goal": "Hold the lighthouse beam yourself",
		"says": "You've not had your hands on the lamp yet tonight. Go on. Everybody ought to, once. Mind, it's heavier than it looks.",
		"thanks": "You held it steady. I watched it on the water. My first go looked like a drunk moth."},
	# chapters 5 and 6
	"harbour": {"when": "home", "goal": "Moor something new in the harbour",
		"says": "There's an awful lot of water round this rock doing nothing. Have a look at the Buildings. I'd like something out there with a roof.",
		"thanks": "I can see it from the gallery. I've told it good morning already."},
	"flowers": {"when": "home", "goal": "Cut the day's flowers",
		"says": "Marigolds, in this weather. My wife used to say that a house with flowers on the door can't be entirely lost. Go and cut some.",
		"thanks": "There's one in my buttonhole. If anybody asks, it blew there."},
	"grind": {"when": "home", "goal": "Have the lenses ground",
		"says": "She's looking at our lamp glass and tutting. I'd give a good deal for her to stop. Have a word, and take some crystal.",
		"thanks": "She said 'better'. From her that's a brass band."},
	"dive": {"when": "trip", "goal": "Go down in the diving bell",
		"says": "Pell's polished that bell so often that there's less of it. Go down in it, would you? He's too proud to ask.",
		"thanks": "He's telling everybody it was perfectly dry. The seal is wringing itself out."},
	"jesters": {"when": "night", "goal": "Bring down {n} Jester Crabs",
		"says": "I've been hopped at. I leaned over the rail and one of them HOPPED at me. I'd like fewer of them.",
		"thanks": "Better. I may be able to look at a chequered tablecloth again."},
	"purse": {"when": "night", "goal": "Stop a Purse Beast",
		"says": "It'll have half the brass on the beach inside it by midnight. Stop one, and turn it upside down.",
		"thanks": "You'd not believe what was in there. There was a cat. The cat's fine. The cat's moved in."},
	"thief": {"when": "night", "goal": "Catch a Wick Rat",
		"says": "Something with a long tail and a paper bag has been at the lanterns. Get it before it gets round the corner.",
		"thanks": "Every wick back where it was. It does fold them very neatly, I'll say that."},
	"whistlers": {"when": "night", "goal": "Bring down {n} Whistlebirds",
		"says": "Every time that bird whistles I get up out of my chair. My knees have asked me to have a word with you.",
		"thanks": "I sat down for a whole hour. I'd forgotten what it's like."},
	"knock": {"when": "night", "goal": "Knock the wax off {n} defences",
		"says": "If one of those things with a handle gets at a defence, click it. I've a small hammer and I've been waiting for a reason.",
		"thanks": "I've kept the wax. That's a year's candles."},
	"cooks": {"when": "night", "goal": "Stop {n} Raider Cooks",
		"says": "I can smell onions burning, and I'll not have it. It isn't the fire, it's the onions. Stop a few of them.",
		"thanks": "I got a spoon off one. It's a very good spoon."},
	"drills": {"when": "night", "goal": "Stop {n} Drill Moles",
		"says": "There's something under the floor. It knocks, and I knock back, and I don't think that's helping.",
		"thanks": "Quiet as a cupboard. I do rather miss the knocking."},
}

const ONE := {"harpoon": "harpoon", "bell": "Fog Bell", "lamp": "Beacon Lamp", "watch": "watchtower", "mortar": "Anchor Mortar", "net": "Net Caster", "prism": "Prism Tower", "wave": "Tide Engine", "sing": "Singing Stone",
	"sling": "Pebble Sling", "kelp": "Kelp Slinger", "kettle": "Big Kettle", "crane": "Salvage Crane", "pots": "set of Lobster Pots", "barrel": "Barrel Run", "fixer": "Fixing Post", "rod": "Storm Rod", "kites": "set of Fighting Kites", "horn": "Foghorn",
	"ice": "Ice House", "lance": "Crystal Lance", "tin": "Tin Crab Works", "firefly": "Firefly House", "burnglass": "Burning Glass", "clock": "Slow Clock", "thunder": "great gun"}
const MANY := {"harpoon": "harpoons", "bell": "Fog Bells", "lamp": "Beacon Lamps", "watch": "watchtowers", "mortar": "Anchor Mortars", "net": "Net Casters", "prism": "Prism Towers", "wave": "Tide Engines", "sing": "Singing Stones",
	"sling": "Pebble Slings", "kelp": "Kelp Slingers", "kettle": "Big Kettles", "crane": "Salvage Cranes", "pots": "Lobster Pots", "barrel": "Barrel Runs", "fixer": "Fixing Posts", "rod": "Storm Rods", "kites": "Fighting Kites", "horn": "Foghorns",
	"ice": "Ice Houses", "lance": "Crystal Lances", "tin": "Tin Crab Works", "firefly": "Firefly Houses", "burnglass": "Burning Glasses", "clock": "Slow Clocks", "thunder": "great guns"}
# how many a night is fair to ask of each. What is not here does too little by itself to be asked
const FAIR := {"harpoon": 8, "bell": 2, "lamp": 4, "watch": 3, "mortar": 5, "net": 1, "prism": 6, "wave": 2, "sling": 5, "kettle": 3, "pots": 2, "barrel": 5, "rod": 6, "kites": 4, "ice": 4, "lance": 6, "tin": 4, "firefly": 5, "burnglass": 4, "thunder": 6}

const NEAR_LANTERN := 3.6       # as in Tower.near_lantern
const BEND := 18.7              # how far the bend at the foot of the ridge is from the door, along the road
const KEEP := 5                 # how many days a request rests before it is likely to come again

var game
var morning := {}               # how things stood when the day began
var fish := 0
var ashore := {}                # what was done on the islands today: sunk, sketch, treasure
var glass := 0                  # sea glass brought home from today's trip
var sent := {}                  # creatures sent back tonight, by kind
var past_bend := 0
var night := false              # tonight has begun
var trip: Expedition = null
var dug := 0
var tick := 0.0

func setup(g) -> void:
	game = g
	name = "Requests"
	game.dir.killed.connect(func(e): sent[e.kind] = int(sent.get(e.kind, 0)) + 1)
	game.dir.night_won.connect(_on_dawn)
	_build_card()

# ---------- what is asked, in words ----------
static func fill(text: String, q: Dictionary) -> String:
	var what := str(q.get("what", ""))
	var place := ""
	if G.PETS.has(what):
		place = pet_place(what)
	elif Levels.DEFS.has(what):
		place = what
	# you set foot on a rock, but in a town
	if place in ["garden", "wreck", "cove", "town", "drowned"]:
		text = text.replace("on {place}", ("at " if place == "drowned" else "in ") + "{place}")
	elif place == "":
		text = text.replace("on {place}", "ashore")
	if str(ONE.get(what, " "))[0] in "AEIOU":
		text = text.replace(" a {what}", " an {what}")
	return text.replace("{n}", _word(int(q.get("n", 1)))) \
		.replace("{what}", ONE.get(what, str(G.PETS[what].name) if G.PETS.has(what) else (str(Folk.PEOPLE[what].name).replace("The ", "the ") if Folk.PEOPLE.has(what) else what))) \
		.replace("{many}", MANY.get(what, what)) \
		.replace("{place}", Journal.in_words(str(Levels.DEFS[place].name)) if place != "" else "the island")

static func _word(n: int) -> String:
	return ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"][n] if n <= 10 else str(n)

static func goal_of(q: Dictionary) -> String:
	return fill(str(LIST[q.id].goal), q)

# today's request, ready to be shown: {} when there is none
static func today() -> Dictionary:
	var q: Dictionary = G.state.get("request", {})
	if int(q.get("d", 0)) != int(G.state.get("day", 0)) or not LIST.has(q.get("id", "")):
		return {}
	return {"says": fill(str(LIST[q.id].get("says_" + str(q.get("what", "")), LIST[q.id].says)), q), "goal": goal_of(q), "thanks": str(LIST[q.id].thanks), "n": int(q.n), "have": int(q.have),
		"cap": LIST[q.id].has("cap"), "when": str(LIST[q.id].when), "pay": q.pay, "done": bool(q.done), "lost": bool(q.lost)}

# this morning's request has been seen to, one way or another
func settled() -> bool:
	return not morning.is_empty() and int(G.state.request.get("d", 0)) == int(G.state.day)

# the island a pet lives on
static func pet_place(pet: String) -> String:
	for lid in Levels.known():
		for it in Levels.DEFS[lid].items:
			if str(it.get("pet", "")) == pet:
				return lid
	return ""

# ---------- choosing one ----------
# Called every morning, just before the game saves itself, so the saved morning holds the request.
func new_day() -> void:
	var d := int(G.state.day)
	var q: Dictionary = G.state.request
	if int(q.get("d", 0)) != d:
		if q.get("done", false):
			_pay(q)
		G.state.request = choose(d)
	fish = 0
	ashore = {}
	glass = 0
	dug = 0
	past_bend = 0
	sent = {}
	night = false
	morning = {"kinds": Catch.kinds(), "aims": {}, "harbour": G.state.harbour.size(), "lenses": int(G.state.lenses), "buds": _buds(), "built": G.state.built.size(), "woken": G.state.woken.size(), "towers": {}, "wild": _wild_left(), "lit": _lit_on(str(G.state.request.get("what", ""))), "notes": _notes_on(str(G.state.request.get("what", "")))}
	for tw in G.state.towers:
		morning.towers[int(tw.pad)] = [str(tw.kind), int(tw.level)]
		morning.aims[int(tw.pad)] = str(tw.get("aims", "front"))
	_fresh_card()

func choose(d: int) -> Dictionary:
	var old: Dictionary = G.state.request
	var past: Array = old.get("past", []).duplicate()
	if str(old.get("id", "")) != "":
		past.append(str(old.id))
	while past.size() > KEEP:
		past.pop_front()
	var q := {"d": d, "id": "", "n": 1, "what": "", "have": 0, "pay": {}, "done": false, "paid": false, "lost": false, "past": past}
	if d < 2 or G.is_boss(d):
		return q
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("%d %d %d %d" % [d, int(G.state.brass), int(G.state.glass), int(G.state.kills)])
	var can: Array = []
	var all := 0.0
	for id in LIST:
		var o := _offer(id, d, rng)
		if o.is_empty() or (not past.is_empty() and id == past[-1]):
			continue
		var w: float = o.get("w", 1.0)
		if id in past:
			w *= 0.08
		if not past.is_empty() and LIST[id].when == LIST[past[-1]].when:
			w *= 0.45
		o["id"] = id
		o["w"] = w
		all += w
		can.append(o)
	if can.is_empty():
		return q
	var at := rng.randf() * all
	var pick: Dictionary = can[-1]
	for o in can:
		at -= o.w
		if at <= 0.0:
			pick = o
			break
	for k in ["id", "n", "what", "pay"]:
		if pick.has(k):
			q[k] = pick[k]
	# everything costs more in each chapter, so he pays more
	if d > G.CHAPTER_DAYS and q.pay.has("brass"):
		q.pay = q.pay.duplicate()
		q.pay.brass = int(q.pay.brass) * G.chapter(d)
	return q

# What a request would be today: how many, of what, the reward, and how well it suits the day (w).
# Empty when it cannot be done today.
func _offer(id: String, d: int, rng: RandomNumberGenerator) -> Dictionary:
	var brass := int(G.state.brass)
	var calm := G.is_calm(d)
	if LIST[id].when == "night" and calm:
		return {}
	var coming := Director.preview(d)
	match id:
		"fish":
			return {"pay": {"brass": 25}} if int(G.state.casts) >= 1 else {}
		"two_fish":
			return {"n": 2, "pay": {"brass": 45}, "w": 1.6 if calm else 0.8} if int(G.state.casts) >= 3 else {}
		"new_fish":
			var fresh := Catch.bites().filter(func(k): return not Catch.book().has(k)).size()
			return {"pay": {"brass": 45}, "w": 1.3 + 0.2 * fresh} if fresh >= 2 and int(G.state.casts) >= 3 else {}
		"sunk":
			return {"pay": {"brass": 35}, "w": 0.9} if _isles(d).any(func(l): return not Levels.DEFS[l].has("under")) else {}
		"sketch":
			return {"pay": {"brass": 45}, "w": 1.1} if _isles(d).any(func(l): return Places.sights(l).any(func(s): return not Places.has_drawn(l, s[0]))) else {}
		"treasure":
			return {"pay": {"brass": 55, "glass": 1}, "w": 1.6} if Places.maps().any(func(m): return not Places.dug(m) and G.explored(Places.TREASURE[m].isle)) else {}
		"call_on":
			var home := Folk.ORDER.filter(func(k): return Folk.PEOPLE[k].isle != "" and int(Folk.PEOPLE[k].from) <= d and G.explored(Folk.PEOPLE[k].isle))
			if home.is_empty():
				return {}
			var strange := home.filter(func(k): return not Folk.met(k))
			var who: String = (home if strange.is_empty() else strange)[rng.randi() % (home if strange.is_empty() else strange).size()]
			return {"what": who, "pay": {"brass": 40}, "w": 2.4 if not strange.is_empty() else 0.7}
		"rocks":
			var n := mini(3, _wild_left())
			return {"n": n, "pay": {"brass": 25}, "w": 0.8} if n >= 2 else {}
		"build":
			var kinds := _can_buy(brass)
			if kinds.is_empty() or _free_pads().is_empty():
				return {}
			var kind := _wanted(kinds, d, coming, rng)
			return {"what": kind, "pay": {"brass": 40 if int(G.TOWERS[kind].cost[0]) > 85 else 30}, "w": 4.0 if int(G.TOWERS[kind].unlock) == d else 1.0}
		"upgrade":
			var kinds: Array = []
			for tw in G.state.towers:
				var cost: Array = G.TOWERS[str(tw.kind)].cost
				if int(tw.level) < mini(game.MAX_LEVEL(), cost.size() - 1) and brass >= int(cost[int(tw.level) + 1]) and not str(tw.kind) in kinds:
					kinds.append(str(tw.kind))
			return {"what": kinds[rng.randi() % kinds.size()], "pay": {"brass": 35}} if not kinds.is_empty() else {}
		"swap":
			for tw in G.state.towers:
				var back := int(int(G.TOWERS[str(tw.kind)].cost[0]) * 0.9)
				for k in _can_buy(brass + back):
					if k != str(tw.kind) and G.state.towers.size() >= 3:
						return {"pay": {"brass": 40}, "w": 0.7}
			return {}
		"lantern":
			if _can_buy(brass).is_empty() or _free_pads().filter(_by_lantern).is_empty():
				return {}
			return {"pay": {"brass": 30}, "w": 0.8}
		"east":
			var free := _free_pads().filter(func(p): return int(p.zone) == 2)
			if _can_buy(brass).is_empty() or free.is_empty():
				return {}
			return {"pay": {"brass": 35}, "w": 3.0 if free.size() == 3 else 0.6}
		"station":
			return {"pay": {"brass": 40}, "w": 5.0} if d >= 3 and not G.state.station and G.can_afford({"brass": 120, "glass": 2}) else {}
		"pool":
			return {"pay": {"brass": 35}, "w": 4.0} if d >= 8 and G.state.station and not G.state.pool and G.can_afford({"brass": 80, "glass": 1}) else {}
		"lamp_room":
			return {"pay": {"brass": 70}, "w": 5.0} if d >= 15 and int(G.state.lighthouse) < 2 and G.can_afford({"brass": 250, "glass": 4}) else {}
		"explore":
			var new_ones := _isles(d).filter(func(l): return not G.explored(l))
			if new_ones.is_empty():
				return {}
			var lid: String = new_ones[rng.randi() % new_ones.size()]
			return {"what": lid, "pay": {"brass": 60 if Levels.DEFS[lid].get("danger", false) else 45}, "w": 3.0 if int(Levels.DEFS[lid].from_day) == d else 1.2}
		"daymark":
			return {"pay": {"light": 2}, "w": 1.6} if "gulls" in _isles(d) and not _is_done("gulls", "gulls_l1") else {}
		"old_lantern":
			var dark := _isles(d).filter(func(l): return l != "gulls" and _lit_on(l) < _lanterns(l))
			return {"what": dark[rng.randi() % dark.size()], "pay": {"brass": 35}} if not dark.is_empty() else {}
		"glass":
			return {"n": 2, "pay": {"brass": 40}} if not _isles(d).is_empty() else {}
		"note":
			var unread := _isles(d).filter(func(l): return _notes_on(l) < Journal.notes_on(l).size())
			return {"what": unread[rng.randi() % unread.size()], "pay": {"glass": 1}} if not unread.is_empty() else {}
		"dig":
			return {"n": 2, "pay": {"brass": 35}, "w": 0.9} if not _isles(d).is_empty() else {}
		"friend":
			if not G.state.station:
				return {}
			var near := G.PETS.keys().filter(func(p): return not G.has_pet(p) and G.PETS[p].has("catch") and d >= int(G.PETS[p].get("from", 1)) and pet_place(p) in _isles(d))
			return {"what": near[rng.randi() % near.size()], "pay": {"glass": 1}, "w": 1.4} if not near.is_empty() else {}
		"hold":
			return {"n": 2 if d < 10 else (3 if d < 15 else 4), "pay": {"brass": 45 if d < 10 else 60}}
		"door":
			return {"n": 0, "pay": {"glass": 1}, "w": 0.8}
		"bend":
			return {"n": 0, "pay": {"brass": 50 if d < 5 else 70}, "w": 1.0 if d < 10 else 0.4}
		"no_flare":
			return {"n": 0, "pay": {"brass": 30}, "w": 0.7 if d >= 3 and not Nights.has(d, "swarm") else 0.0} if d >= 3 else {}
		"flare":
			var swarm := Nights.has(d, "swarm")
			return {"n": 5 if swarm else 3, "pay": {"brass": 40}, "w": 3.0 if swarm else 0.9}
		"relight":
			return {"pay": {"brass": 45}, "w": 3.0} if Nights.has(d, "snuffers") else {}
		"all_lit":
			return {"pay": {"glass": 1}, "w": 2.5} if Nights.has(d, "snuffers") else {}
		"crabs":
			var n := int(int(coming.get("crab", 0)) * 0.7)
			return {"n": mini(n, 25), "pay": {"brass": 30 if n < 18 else 40}, "w": 0.8} if n >= 8 else {}
		"urchins":
			var n := int(int(coming.get("urchin", 0)) * 0.6)
			return {"n": mini(n, 8), "pay": {"brass": 35}, "w": 2.5 if d == int(G.ENEMY_UNLOCK.urchin) else 0.7} if n >= 4 else {}
		"moths":
			var n := int(int(coming.get("moth", 0)) * 0.5)
			var can_hit: bool = G.state.towers.any(func(t): return bool(G.TOWERS[str(t.kind)].air)) or (not _free_pads().is_empty() and brass >= int(G.TOWERS.watch.cost[0]))
			return {"n": mini(n, 5), "pay": {"brass": 45}, "w": 1.3} if n >= 2 and can_hit else {}
		"with":
			var kinds: Array = []
			for tw in G.state.towers:
				if not str(tw.kind) in kinds and FAIR.has(str(tw.kind)):
					kinds.append(str(tw.kind))
			if kinds.is_empty():
				return {}
			var kind: String = kinds[rng.randi() % kinds.size()]
			return {"what": kind, "n": FAIR[kind], "pay": {"brass": 40}, "w": 0.9}
		"skerries":
			var out := _free_pads().filter(func(p): return int(p.zone) == 8)
			return {"pay": {"brass": 40}, "w": 3.0} if G.zone_open(8) and not out.is_empty() and brass >= 70 else {}
		"gallery":
			return {"pay": {"glass": 2}, "w": 3.0} if d >= 28 and int(G.state.lighthouse) == 2 and G.can_afford({"brass": 520, "glass": 9}) else {}
		"hut":
			return {"pay": {"glass": 2}, "w": 4.0} if d >= 30 and not bool(G.state.get("hut", false)) and G.can_afford({"brass": 260, "glass": 6}) else {}
		"douse":
			return {"n": 3 if not Nights.has(d, "fires") else 5, "pay": {"brass": 40}, "w": 2.0} if int(coming.get("rowboat", 0)) + int(coming.get("brig", 0)) >= 3 else {}
		"boats":
			var n := int(int(coming.get("rowboat", 0)) * 0.4)
			return {"n": mini(n, 4), "pay": {"brass": 45}, "w": 2.0} if n >= 1 else {}
		"brig":
			return {"pay": {"glass": 1}, "w": 2.2} if coming.has("brig") else {}
		"netted":
			return {"n": 10, "pay": {"brass": 35}, "w": 1.4} if G.state.towers.any(func(t): return str(t.kind) == "net") else {}
		"golden":
			var out := _free_pads().filter(func(p): return int(p.zone) == 10)
			return {"pay": {"brass": 40}, "w": 3.0} if G.zone_open(10) and not out.is_empty() and brass >= 70 else {}
		"bench":
			var ready := range(G.INVENT.size()).any(func(i): return d >= int(G.INVENT[i].day) and G.invented(i) == "" and G.can_afford(G.INVENT[i].cost))
			return {"pay": {"glass": 2}, "w": 4.0} if G.zone_open(10) and ready else {}
		"wake":
			var asleep: bool = G.state.relics.any(func(r): return not G.woken(r))
			return {"pay": {"brass": 45}, "w": 2.5} if G.zone_open(10) and asleep and G.can_afford(G.wake_cost()) else {}
		"mists":
			return {"n": mini(3, int(coming.mistbuoy)), "pay": {"brass": 40}, "w": 2.2} if coming.has("mistbuoy") else {}
		"wings":
			var n := int(int(coming.get("stormwing", 0)) * 0.6)
			return {"n": mini(n, 8), "pay": {"brass": 45}, "w": 1.8} if n >= 2 else {}
		"held":
			return {"pay": {"glass": 1}, "w": 2.4} if coming.has("squid") else {}
		"north":
			var out := _free_pads().filter(func(p): return int(p.zone) == 9)
			return {"pay": {"brass": 40}, "w": 3.0} if G.zone_open(9) and not out.is_empty() and brass >= 70 else {}
		"aims":
			var kinds: Array = []
			for tw in G.state.towers:
				if str(tw.kind) in G.AIMERS and not str(tw.kind) in kinds:
					kinds.append(str(tw.kind))
			return {"what": kinds[rng.randi() % kinds.size()], "pay": {"brass": 25}, "w": 0.7} if d > G.AIM_DAY and not kinds.is_empty() else {}
		"buds":
			var n := _buds()
			return {"n": n, "pay": {"brass": 30}, "w": 1.2} if G.zone_open(9) and n >= 2 else {}
		"shards":
			return {"n": 3, "pay": {"brass": 45}, "w": 2.6} if Nights.has(d, "shards") and not G.built("hammer") else {}
		"trip":
			var loud: bool = G.state.towers.any(func(t): return str(t.kind) in ["bell", "wave", "horn"])
			return {"pay": {"glass": 1}, "w": 2.0} if int(coming.get("ramhead", 0)) >= 2 and loud else {}
		"terns":
			var n := int(int(coming.get("tern", 0)) * 0.5)
			return {"n": mini(n, 10), "pay": {"brass": 45}, "w": 1.8} if n >= 4 else {}
		"suits":
			var lit: bool = G.state.towers.any(func(t): return str(t.kind) in ["lamp", "prism", "lance", "firefly", "burnglass"])
			return {"pay": {"glass": 1}, "w": 2.2} if int(coming.get("suit", 0)) >= 2 and lit else {}
		"steer":
			return {"pay": {"brass": 35}, "w": 1.4} if int(G.state.lighthouse) >= 4 and not Nights.has(d, "blackout") else {}
		"harbour":
			var ready := Harbour.YARDS.keys().any(func(k): return d >= int(Harbour.YARDS[k].day) and not G.moored(k) and G.can_afford(Harbour.YARDS[k].cost))
			return {"pay": {"glass": 3}, "w": 5.0} if ready else {}
		"flowers":
			return {"pay": {"brass": 20}, "w": 1.0} if G.moored("greenhouse") else {}
		"grind":
			var n := int(G.state.lenses)
			return {"pay": {"glass": 3}, "w": 3.5} if G.moored("lensworks") and n < Harbour.GRINDS.size() and G.can_afford(Harbour.GRINDS[n]) else {}
		"dive":
			return {"pay": {"brass": 40}, "w": 1.4} if G.moored("divingrig") and G.explored("town") else {}
		"jesters":
			var n := int(int(coming.get("jestercrab", 0)) * 0.6)
			return {"n": mini(n, 10), "pay": {"brass": 40}, "w": 1.8} if n >= 3 else {}
		"purse":
			return {"pay": {"glass": 2}, "w": 2.4} if coming.has("pursebeast") else {}
		"thief":
			return {"pay": {"glass": 2}, "w": 2.4} if coming.has("wickrat") else {}
		"whistlers":
			var n := int(int(coming.get("whistlebird", 0)) * 0.6)
			return {"n": mini(n, 6), "pay": {"brass": 45}, "w": 2.0} if n >= 2 else {}
		"knock":
			return {"n": 2, "pay": {"brass": 45}, "w": 2.2} if int(coming.get("waxseal", 0)) >= 3 else {}
		"cooks":
			var n := int(int(coming.get("cook", 0)) * 0.6)
			return {"n": mini(n, 8), "pay": {"brass": 40}, "w": 1.8} if n >= 3 else {}
		"drills":
			var n := int(int(coming.get("drillmole", 0)) * 0.6)
			return {"n": mini(n, 6), "pay": {"brass": 40}, "w": 1.8} if n >= 2 else {}
	return {}

# the defence that would help most tonight, out of the ones that can be paid for
func _wanted(kinds: Array, d: int, coming: Dictionary, rng: RandomNumberGenerator) -> String:
	for k in kinds:
		if int(G.TOWERS[k].unlock) == d:
			return k
	var have: Array = G.state.towers.map(func(t): return str(t.kind))
	if coming.has("moth") and "watch" in kinds and not "watch" in have:
		return "watch"
	if (coming.has("bellcrab") or Nights.has(d, "fog")) and "lamp" in kinds and not "lamp" in have:
		return "lamp"
	if Nights.has(d, "swarm") and "bell" in kinds:
		return "bell"
	return kinds[rng.randi() % kinds.size()]

func _can_buy(brass: int) -> Array:
	return G.TOWERS.keys().filter(func(k): return G.tower_unlocked(k) and not BuildPanel.taken(game, k) and brass >= int(G.TOWERS[k].cost[0]))

func _free_pads() -> Array:
	var used: Array = G.state.towers.map(func(t): return int(t.pad))
	return game.world.pads.filter(func(p): return G.zone_open(int(p.zone)) and not int(p.index) in used)

func _by_lantern(p: Dictionary) -> bool:
	for l in game.world.lanterns:
		if G.zone_open(int(l.zone)) and Tower.flat_dist(p.pos, l.pos) < NEAR_LANTERN:
			return true
	return false

# islands the boat can be sent to today
func _isles(d: int) -> Array:
	if G.state.boat_used:
		return []
	return Levels.known().filter(func(l): return G.explored(l) or (d >= int(Levels.DEFS[l].from_day) and int(G.state.charts) >= 1))

func _wild_left() -> int:
	return game.wild.filter(func(w): return w.kind in ["wild_urchin", "wild_spearcrab"]).size()

func _buds() -> int:
	return game.wild.filter(func(w): return w.kind == "crystal_bud").size()

static func _is_done(lid: String, item: String) -> bool:
	return item in G.state.levels.get(lid, {}).get("done", [])

static func _lanterns(lid: String) -> int:
	return Levels.DEFS[lid].items.filter(func(it): return it.t == "lantern" and not it.get("statue", false)).size() if Levels.DEFS.has(lid) else 0

static func _lit_on(lid: String) -> int:
	return Levels.DEFS[lid].items.filter(func(it): return it.t == "lantern" and not it.get("statue", false) and _is_done(lid, str(it.id))).size() if Levels.DEFS.has(lid) else 0

static func _notes_on(lid: String) -> int:
	return Journal.notes_on(lid).filter(Journal.has_note).size() if Levels.DEFS.has(lid) else 0

# ---------- keeping an eye on it ----------
# something that leaves no trace in the state: today only a fish landed
func note(what: String) -> void:
	if what == "fish":
		fish += 1
	else:
		ashore[what] = int(ashore.get(what, 0)) + 1

func _physics_process(delta: float) -> void:
	tick -= delta
	if tick > 0.0 or morning.is_empty():
		return
	tick = 0.1
	_watch_trip()
	if game.dir.phase == "night":
		if not night:
			_dusk()
		_watch_bend()
	var q: Dictionary = G.state.request
	if not LIST.has(q.get("id", "")) or q.done or q.lost:
		return
	var had := int(q.have)
	q.have = _count(q)
	if LIST[q.id].has("cap"):
		if int(q.have) > int(q.n):
			_lose()
	elif int(q.have) >= int(q.n):
		_done()
	if int(q.have) != had:
		_show_progress()

func _count(q: Dictionary) -> int:
	var st: Dictionary = game.dir.stats if night else {}
	match str(q.id):
		"fish", "two_fish":
			return fish
		"sunk", "sketch", "treasure":
			return int(ashore.get(str(q.id), 0))
		"new_fish":
			return Catch.kinds() - int(morning.get("kinds", Catch.kinds()))
		"call_on":
			return int(Folk.book().get(str(q.what), {}).get("seen", 0) == int(G.state.day))
		"rocks":
			return int(morning.wild) - _wild_left()
		"build":
			return _new_towers().filter(func(tw): return str(tw.kind) == str(q.what)).size()
		"upgrade":
			for tw in G.state.towers:
				var was: Array = morning.towers.get(int(tw.pad), ["", 0])
				if str(tw.kind) == str(q.what) and int(tw.level) > (int(was[1]) if was[0] == str(tw.kind) else 0):
					return 1
		"swap":
			return _new_towers().filter(func(tw): return morning.towers.has(int(tw.pad))).size()
		"lantern":
			return _new_towers().filter(func(tw): return _by_lantern(game.world.pads[int(tw.pad)])).size()
		"east":
			return _new_towers().filter(func(tw): return int(game.world.pads[int(tw.pad)].zone) == 2).size()
		"station":
			return int(bool(G.state.station))
		"pool":
			return int(bool(G.state.pool))
		"lamp_room":
			return int(int(G.state.lighthouse) >= 2)
		"explore":
			return int(trip != null and trip.live and trip.id == str(q.what))
		"daymark":
			return int(_is_done("gulls", "gulls_l1"))
		"old_lantern":
			return _lit_on(str(q.what)) - int(morning.lit)
		"note":
			return _notes_on(str(q.what)) - int(morning.notes)
		"glass":
			return glass
		"dig":
			return dug
		"friend":
			return int(G.has_pet(str(q.what)))
		"hold", "door":
			return int(st.get("light_lost", 0))
		"bend":
			return past_bend
		"no_flare":
			return int(st.get("flares", 0))
		"flare":
			return int(st.get("flare_best", 0))
		"relight":
			return int(st.get("relit", 0))
		"crabs":
			return int(sent.get("crab", 0)) if night else 0
		"urchins":
			return int(sent.get("urchin", 0)) if night else 0
		"moths":
			return int(sent.get("moth", 0)) if night else 0
		"with":
			return int(st.get("kills_by", {}).get(str(q.what), 0))
		"skerries":
			return _new_towers().filter(func(tw): return int(game.world.pads[int(tw.pad)].zone) == 8).size()
		"gallery":
			return int(int(G.state.lighthouse) >= 3)
		"hut":
			return int(bool(G.state.get("hut", false)))
		"douse":
			return int(st.get("doused", 0))
		"boats":
			return int(sent.get("rowboat", 0)) if night else 0
		"brig":
			return int(sent.get("brig", 0)) if night else 0
		"netted":
			return int(st.get("netted", 0))
		"golden":
			return _new_towers().filter(func(tw): return int(game.world.pads[int(tw.pad)].zone) == 10).size()
		"bench":
			return G.state.built.size() - int(morning.built)
		"wake":
			return G.state.woken.size() - int(morning.woken)
		"mists":
			return int(st.get("mists", 0))
		"wings":
			return int(sent.get("stormwing", 0)) if night else 0
		"held":
			return int(sent.get("squid", 0)) if night else 0
		"north":
			return _new_towers().filter(func(tw): return int(game.world.pads[int(tw.pad)].zone) == 9).size()
		"aims":
			return G.state.towers.filter(func(tw): return str(tw.kind) == str(q.what) and str(tw.get("aims", "front")) != str(morning.aims.get(int(tw.pad), "front"))).size()
		"buds":
			return int(morning.buds) - _buds()
		"shards":
			return int(st.get("shards_broken", 0))
		"trip":
			return int(st.get("tripped", 0))
		"terns":
			return int(sent.get("tern", 0)) if night else 0
		"suits":
			return int(st.get("finished", 0))
		"steer":
			return int(st.get("held_beam", 0))
		"harbour":
			return G.state.harbour.size() - int(morning.harbour)
		"flowers":
			return int(str(G.state.flower) != "")
		"grind":
			return int(G.state.lenses) - int(morning.lenses)
		"dive":
			return int(bool(G.state.dived))
		"jesters":
			return int(sent.get("jestercrab", 0)) if night else 0
		"purse":
			return int(sent.get("pursebeast", 0)) if night else 0
		"thief":
			return int(sent.get("wickrat", 0)) if night else 0
		"whistlers":
			return int(sent.get("whistlebird", 0)) if night else 0
		"knock":
			return int(st.get("unsealed", 0))
		"cooks":
			return int(sent.get("cook", 0)) if night else 0
		"drills":
			return int(sent.get("drillmole", 0)) if night else 0
	return 0

# defences that were not there this morning, or are a different kind now
func _new_towers() -> Array:
	return G.state.towers.filter(func(tw): return morning.towers.get(int(tw.pad), ["", 0])[0] != str(tw.kind))

func _watch_trip() -> void:
	if is_instance_valid(trip) and not trip.is_queued_for_deletion():
		if not trip.ended:
			var left := trip.items.filter(func(it): return it.t == "dig").size()
			dug = int(trip.get_meta("digs")) - left
		return
	trip = null
	if not game.hud.exploring:
		return
	for c in game.get_children():
		if c is Expedition and c.live and not c.is_queued_for_deletion():
			trip = c
			trip.set_meta("digs", trip.items.filter(func(it): return it.t == "dig").size())
			trip.finished.connect(func(res): glass += int(res.glass))
			_place()

func _dusk() -> void:
	night = true
	sent = {}
	var q: Dictionary = G.state.request
	# extra Light earned by day is still there when the lamps are lit
	if q.get("paid", false) and q.pay.has("light"):
		G.state.light = maxi(int(G.state.light), int(G.state.light_max) + int(q.pay.light))
		G.changed.emit()
	if q.get("id", "") == "bend" and not q.done:
		_mark_bend()
	_place()

func _watch_bend() -> void:
	for e in game.dir.enemies:
		if is_instance_valid(e) and not e.fly and not e.dead and e.swept <= 0.0 and (e.lane == "road" or e.lane == "flats") and e.remaining() < BEND:
			past_bend += 1
			return

# The night is over: anything judged at dawn is settled now. The game's own work on the night is
# done by then, but the counts of the night are still there.
func _on_dawn() -> void:
	var q: Dictionary = G.state.request
	if not night or not LIST.has(q.id) or q.done or q.lost:
		return
	var st: Dictionary = game.dir.stats
	q.have = _count(q)
	if LIST[q.id].has("cap"):
		if int(q.have) <= int(q.n):
			_done()
		else:
			_lose()
	elif q.id == "all_lit":
		if int(st.get("snuffed", 0)) == int(st.get("relit", 0)):
			_done()
		else:
			_lose()
	elif q.id == "relight" and int(st.get("snuffed", 0)) == 0:
		# not one went out: nobody can ask for more than that
		_done()
	elif int(q.have) >= int(q.n):
		_done()

func _done() -> void:
	var q: Dictionary = G.state.request
	q.done = true
	if not LIST[q.id].has("cap"):
		q.have = int(q.n)
	_show_progress()

func _lose() -> void:
	G.state.request.lost = true
	_show_progress()

# hand over the reward, once
func _pay(q: Dictionary) -> void:
	if q.get("paid", false):
		return
	q.paid = true
	G.state.requests_done.append({"d": int(q.d), "id": str(q.id), "goal": goal_of(q)})
	for k in q.pay:
		G.state[k] = int(G.state[k]) + int(q.pay[k])
	G.changed.emit()

# ---------- on screen ----------
# By day a brass-edged card under the Tide and Tonight panels. At night and out on a trip only a slim
# line, and only when there is something to be done about it there.
const WIDE := 286.0
const AT_NIGHT := ["build", "upgrade", "swap", "lantern", "east", "north", "golden", "skerries", "aims"]
const ON_TRIPS := ["fish", "two_fish", "new_fish", "sunk", "sketch", "treasure"]

var card: PanelContainer
var face: Portrait
var words: Label
var goal: Label
var pips: Pips
var pay_row: HBoxContainer
var pay_note: Label
var slim: PanelContainer
var slim_goal: Label
var slim_pips: Pips
var party := false              # the happy moment is going on
var shown_for := -1             # the day the card was last filled in for
var fitted := Vector2.ZERO
var squeezed := false           # there is no room for the card by day: the slim line stands there
var bend_mark: MeshInstance3D

func _build_card() -> void:
	var hud: Hud = game.hud
	card = PanelContainer.new()
	card.custom_minimum_size.x = WIDE
	card.visible = false
	hud.root.add_child(card)
	hud.root.move_child(card, hud.preview.get_index() + 1)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	card.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	v.add_child(h)
	face = Portrait.new()
	face.custom_minimum_size = Vector2(56, 56)
	face.tooltip_text = "Ask him what he would do"
	face.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	face.gui_input.connect(func(e: InputEvent):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			Advice.open(game))
	h.add_child(face)
	var t := UI.title("The Keeper Asks", 21)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(t)
	words = UI.label("", 18, Color(0.90, 0.92, 0.88), "Alegreya")
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.custom_minimum_size.x = WIDE - 36.0
	words.add_theme_constant_override("line_spacing", -1)
	v.add_child(words)
	goal = UI.label("", 19, Color(1.0, 0.88, 0.6), "AlegreyaSans-Bold")
	goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	goal.custom_minimum_size.x = WIDE - 36.0
	v.add_child(goal)
	var low := HBoxContainer.new()
	low.add_theme_constant_override("separation", 6)
	v.add_child(low)
	pips = Pips.new()
	pips.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	low.add_child(pips)
	pay_note = UI.label("", 17, Color(0.82, 0.9, 0.9))
	low.add_child(pay_note)
	pay_row = HBoxContainer.new()
	pay_row.add_theme_constant_override("separation", 4)
	low.add_child(pay_row)
	slim = PanelContainer.new()
	slim.visible = false
	slim.add_theme_stylebox_override("panel", UI.sb_tex("ui/panel_dark", 26, Vector4(16, 9, 16, 9)))
	hud.root.add_child(slim)
	hud.root.move_child(slim, card.get_index() + 1)
	var sv := VBoxContainer.new()
	sv.add_theme_constant_override("separation", 1)
	slim.add_child(sv)
	slim_goal = UI.label("", 17, Color(1.0, 0.88, 0.6), "AlegreyaSans-Bold")
	slim_goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sv.add_child(slim_goal)
	slim_pips = Pips.new()
	sv.add_child(slim_pips)
	UI.see_through(slim)

func _fresh_card() -> void:
	var q := today()
	party = false
	shown_for = int(G.state.day)
	_clear_bend()
	if q.is_empty():
		card.visible = false
		return
	face.cheering = false
	card.modulate = Color.WHITE
	slim.modulate = Color.WHITE
	for c in pay_row.get_children():
		c.queue_free()
	for k in q.pay:
		pay_row.add_child(UI.icon(k, 26))
		pay_row.add_child(UI.label("+%d" % int(q.pay[k]), 19, UI.PALE, "AlegreyaSans-Bold"))
	if G.state.request.id == "bend" and not q.done and not q.lost:
		_mark_bend()
	if G.state.request.paid:
		_stamp(false)
	_show_progress()
	card.position.x = -40.0
	card.modulate.a = 0.0
	var tw := card.create_tween().set_parallel()
	tw.tween_property(card, "position:x", 14.0, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(card, "modulate:a", 1.0, 0.35)

func _show_progress() -> void:
	var q := today()
	if q.is_empty():
		return
	words.text = "\"%s\"" % (q.thanks if q.done else ("Never mind. There is always tomorrow." if q.lost else q.says))
	goal.text = q.goal
	slim_goal.text = "The Keeper: " + str(q.goal)
	for p in [pips, slim_pips]:
		p.show_for(q, night)
	pay_note.text = "" if q.done else ("" if q.lost else "for")
	pay_row.modulate.a = 0.35 if q.lost else 1.0
	if q.lost:
		_clear_bend()
	fitted = Vector2.ZERO

func _process(_delta: float) -> void:
	if card == null or morning.is_empty():
		return
	var hud: Hud = game.hud
	var q: Dictionary = G.state.request
	var on := LIST.has(q.get("id", "")) and int(q.d) == int(G.state.day) and shown_for == int(G.state.day)
	var home: bool = not hud.exploring
	var by_day: bool = on and home and game.dir.phase == "day"
	var under := 0.0
	if by_day:
		var above: Control = hud.preview if hud.preview.visible else hud.tide_panel
		above.reset_size()
		var y := above.position.y + above.size.y + 10.0
		var room := hud.root.size.y - 100.0 - y
		if fitted != Vector2(y, room):
			# his words make way when the panels above are tall, then the longer words in those, and at last most of the card
			fitted = Vector2(y, room)
			words.visible = true
			if card.get_combined_minimum_size().y > room:
				words.visible = false
			squeezed = card.get_combined_minimum_size().y > room
			for l in [hud.lanes_lbl, hud.tide_tip]:
				if squeezed and l and is_instance_valid(l) and l.visible:
					l.visible = false
					squeezed = false
		card.reset_size()
		card.position.y = y
		under = y
	card.visible = by_day and not squeezed
	var here := false
	if on and home:
		here = night and game.dir.phase != "day" and (LIST[q.id].when == "night" or (q.id in AT_NIGHT and not q.done) or party)
	elif on:
		here = is_instance_valid(trip) and not trip.ended and (LIST[q.id].when == "trip" or q.id in ON_TRIPS or party)
	slim.visible = here or (by_day and squeezed)
	if by_day and squeezed:
		slim.custom_minimum_size.x = WIDE
		slim.reset_size()
		slim.position = Vector2(14.0, under)
	elif here:
		var above: Control = hud.tide_panel if home else trip.ui.bag_box.get_parent()
		slim.custom_minimum_size.x = maxf(above.size.x, 250.0)
		slim.reset_size()
		slim.position = Vector2(14.0, above.position.y + above.size.y + 8.0)
	if q.get("done", false) and not q.paid and not party and (card.visible or slim.visible) and not hud.has_dialog() and not _dark():
		_celebrate()

func _place() -> void:
	fitted = Vector2.ZERO

# the screen is fading in or out
func _dark() -> bool:
	var main = game.get_parent()
	return main != null and "fade" in main and main.fade != null and main.fade.color.a > 0.15

# ---------- the happy moment ----------
func _celebrate() -> void:
	party = true
	var hud: Hud = game.hud
	var q: Dictionary = G.state.request
	var d := int(q.d)
	var from: Control = card if card.visible else slim
	Audio.sfx("fanfare", 0.8)
	face.cheering = true
	_clear_bend()
	if not hud.exploring:
		game.keeper.set_pose("keeper_cheer", 2.6)
	# a warm flash over the panel
	var glow := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(1.0, 0.86, 0.50, 0.55)
	sb.set_corner_radius_all(16)
	sb.shadow_color = Color(1.0, 0.76, 0.34, 0.55)
	sb.shadow_size = 26
	glow.add_theme_stylebox_override("panel", sb)
	glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	glow.position = from.position
	glow.size = from.size
	hud.root.add_child(glow)
	var gt := glow.create_tween()
	gt.tween_property(glow, "modulate:a", 0.0, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	gt.tween_callback(glow.queue_free)
	# the Keeper himself, beside it
	var him := UI.sprite_rect("keeper_cheer", Vector2(150, 200))
	him.size = Vector2(150, 200)
	him.pivot_offset = Vector2(75, 200)
	var foot := Vector2(from.position.x + from.size.x + 6.0, maxf(from.position.y + from.size.y - 200.0, 90.0))
	him.position = foot + Vector2(-70, 0)
	him.modulate.a = 0.0
	hud.root.add_child(him)
	var kt := him.create_tween()
	kt.tween_property(him, "position", foot, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	kt.parallel().tween_property(him, "modulate:a", 1.0, 0.16)
	for hop in [30.0, 18.0]:
		kt.tween_property(him, "position:y", foot.y - hop, 0.17).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		kt.tween_property(him, "position:y", foot.y, 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		kt.tween_property(him, "scale", Vector2(1.07, 0.93), 0.06)
		kt.tween_property(him, "scale", Vector2.ONE, 0.09)
	kt.tween_interval(1.5)
	kt.tween_property(him, "modulate:a", 0.0, 0.4)
	kt.tween_callback(him.queue_free)
	_stamp(true)
	_fly(from, q)
	# whatever happens to the pictures, the reward is handed over
	await get_tree().create_timer(4.2, false).timeout
	if int(G.state.request.get("d", 0)) == d:
		_pay(q)
		party = false

# the wax seal on the corner of the card
var seal: TextureRect
func _stamp(show_it: bool) -> void:
	if seal != null and is_instance_valid(seal):
		seal.queue_free()
	var on: Control = card if not (show_it and slim.visible) else slim
	seal = TextureRect.new()
	seal.texture = Journal.art("seal", 62.0)
	seal.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	seal.mouse_filter = Control.MOUSE_FILTER_IGNORE
	seal.top_level = false
	var hold := Control.new()
	hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	seal.size = Vector2(62, 62)
	seal.pivot_offset = Vector2(31, 31)
	seal.rotation_degrees = 12.0
	seal.set_meta("on", on)
	on.add_child(hold)
	hold.add_child(seal)
	if on == slim:
		# the small card is all writing at the top: there it sits at the end of the last line, which only says "Done"
		seal.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
		for q in [[SIDE_LEFT, -58.0], [SIDE_TOP, -36.0], [SIDE_RIGHT, 4.0], [SIDE_BOTTOM, 26.0]]:
			seal.set_offset(q[0], q[1])
	else:
		seal.position = Vector2(WIDE - 74.0, -26.0)
	seal.tree_exiting.connect(hold.queue_free)
	if show_it:
		seal.scale = Vector2(2.4, 2.4)
		seal.modulate.a = 0.0
		var tw := seal.create_tween()
		tw.tween_interval(0.55)
		tw.tween_property(seal, "scale", Vector2.ONE, 0.20).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(seal, "modulate:a", 1.0, 0.10)
		tw.tween_callback(func(): Audio.sfx("clatter", 0.5))
		tw.tween_property(seal, "scale", Vector2(0.92, 0.92), 0.06)
		tw.tween_property(seal, "scale", Vector2.ONE, 0.10)

# the reward, on its way from the card to the bar at the top
func _fly(from: Control, q: Dictionary) -> void:
	var hud: Hud = game.hud
	var start := from.position + Vector2(from.size.x * 0.72, from.size.y - 34.0)
	for k in q.pay:
		var n: int = {"brass": clampi(int(q.pay[k]) / 6, 4, 9), "glass": 1, "light": 2}.get(k, 1)
		var lbl: Label = hud.res_lbls[k]
		for i in n:
			var c := UI.icon(k, 34)
			c.size = Vector2(34, 34)
			c.pivot_offset = Vector2(17, 17)
			c.position = start - Vector2(17, 17)
			c.modulate.a = 0.0
			hud.root.add_child(c)
			var to := lbl.global_position + Vector2(-22, lbl.size.y * 0.5) - Vector2(17, 17)
			var a := c.position
			var mid := a.lerp(to, 0.35) + Vector2(60.0 + 26.0 * i, -150.0 + 24.0 * (i % 3))
			var tw := c.create_tween()
			tw.tween_interval(0.85 + 0.085 * i)
			tw.tween_property(c, "modulate:a", 1.0, 0.08)
			tw.tween_method(func(t: float): c.position = a.lerp(mid, t).lerp(mid.lerp(to, t), t); c.rotation = t * 5.0 if k == "brass" else 0.0; c.scale = Vector2.ONE * (1.0 + 0.35 * sin(t * PI)), 0.0, 1.0, 0.62).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
			tw.tween_callback(func():
				if int(G.state.request.get("d", 0)) == int(q.d):
					_pay(q)
				Audio.sfx("pop", 0.35)
				lbl.pivot_offset = lbl.size * 0.5
				lbl.scale = Vector2(1.35, 1.35)
				lbl.create_tween().tween_property(lbl, "scale", Vector2.ONE, 0.22)
				c.queue_free())

# ---------- the bend in the road ----------
# a soft line of lamplight across the road, so it is plain what must not be passed
func _mark_bend() -> void:
	if bend_mark != null:
		return
	var at: Dictionary = game.world.lane_point("road", float(game.world.lanes.road.len) - BEND)
	bend_mark = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(4.4, 0.8)
	bend_mark.mesh = pm
	var m := StandardMaterial3D.new()
	m.albedo_texture = Fx.soft_tex()
	m.albedo_color = Color(1.0, 0.74, 0.34, 0.95)
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	bend_mark.material_override = m
	bend_mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	game.world.add_child(bend_mark)
	var dir: Vector3 = at.dir
	bend_mark.position = (at.pos as Vector3) + Vector3(0, 0.14, 0)
	bend_mark.rotation.y = atan2(dir.x, dir.z)

func _clear_bend() -> void:
	if bend_mark != null and is_instance_valid(bend_mark):
		bend_mark.queue_free()
	bend_mark = null

# ---------- small drawn things ----------
# the Keeper's face in a brass ring
class Portrait extends Control:
	var cheering := false:
		set(v):
			cheering = v
			queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.5 - 4.0
		draw_circle(c, r + 1.0, Color(0.55, 0.40, 0.20) if cheering else Color(0.13, 0.28, 0.31))
		var tex := Art.sprite("keeper_cheer" if cheering else "keeper_front")
		var part := Rect2(94, -14, 246, 246) if cheering else Rect2(86, -14, 246, 246)
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for i in 60:
			var v := Vector2.from_angle(TAU * i / 60.0)
			var q := part.position + (v * 0.5 + Vector2(0.5, 0.5)) * part.size
			# above the picture there is only air
			var p := c + v * r
			if q.y < 1.0:
				p.y += (1.0 - q.y) / part.size.y * r * 2.0
				q.y = 1.0
			pts.append(p)
			uvs.append(q / tex.get_size())
		draw_colored_polygon(pts, Color.WHITE, uvs, tex)
		draw_arc(c, r + 1.0, 0, TAU, 72, Color(0.13, 0.07, 0.03), 5.5, true)
		draw_arc(c, r + 1.0, 0, TAU, 72, Color(0.80, 0.57, 0.25), 3.2, true)
		draw_arc(c, r + 1.0, PI * 1.02, PI * 1.62, 28, Color(1.0, 0.92, 0.68), 1.6, true)

# how far along: a brass stud for each one, or a bar when there are many
class Pips extends Control:
	var n := 1
	var have := 0
	var text := ""
	var bad := false
	var over := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func show_for(q: Dictionary, night_on: bool) -> void:
		n = int(q.n)
		have = int(q.have)
		bad = q.cap
		over = q.lost
		if q.done:
			text = "Done"
		elif q.lost:
			text = "Not tonight"
		elif q.cap and n == 0:
			text = "So far, so good" if night_on else "Tonight"
		elif q.cap:
			text = "%d/%d lost" % [have, n]
		else:
			text = "%d/%d" % [mini(have, n), n]
		if q.done:
			n = 0
		custom_minimum_size = Vector2(0, 26)
		queue_redraw()

	func _draw() -> void:
		var y := size.y * 0.5
		var x := 0.0
		if n > 0 and n <= 5 and not over:
			for i in n:
				var c := Vector2(x + 7.0, y)
				draw_circle(c, 6.5, Color(0.04, 0.08, 0.10), true, -1.0, true)
				if i < have:
					draw_circle(c, 5.0, Color(0.98, 0.55, 0.42) if bad else Color(1.0, 0.80, 0.42), true, -1.0, true)
				draw_arc(c, 6.5, 0, TAU, 32, Color(0.80, 0.57, 0.25), 1.8, true)
				x += 18.0
			x += 4.0
		elif n > 5 and not over:
			var w := 78.0
			draw_style_box(_bar(Color(0.04, 0.08, 0.10), Color(0.80, 0.57, 0.25)), Rect2(0, y - 6.5, w, 13))
			if have > 0:
				draw_style_box(_bar(Color(1.0, 0.80, 0.42), Color(0, 0, 0, 0)), Rect2(2, y - 4.5, maxf(9.0, (w - 4.0) * mini(have, n) / n), 9))
			x = w + 8.0
		var f := UI.font("AlegreyaSans-Bold")
		draw_string(f, Vector2(x + 1, y + 7.5), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Color(0, 0, 0, 0.6))
		draw_string(f, Vector2(x, y + 6.0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Color(0.98, 0.62, 0.50) if over else UI.PALE)

	static func _bar(c: Color, edge: Color) -> StyleBoxFlat:
		var sb := StyleBoxFlat.new()
		sb.bg_color = c
		sb.border_color = edge
		sb.set_border_width_all(2 if edge.a > 0.0 else 0)
		sb.set_corner_radius_all(6)
		return sb
