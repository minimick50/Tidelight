class_name Flotsam
extends Node3D
# What the tide brings. Every morning a few things have washed up where the girl can walk to them: crates,
# casks, nets with glass floats, lost lanterns, and now and then a bottle with a letter in it. Click one and
# she runs to fetch it, the seal behind her. What is left lying is gone by the next morning, but a letter comes back.

# where things wash up: x, z, the part of the map, and whether it is dry only at low tide.
# "from" is where she stands to reach something that floats beside the dock.
const SPOTS := [
	{"p": Vector2(-2.9, 36.3), "zone": 1}, {"p": Vector2(3.9, 36.3), "zone": 1}, {"p": Vector2(4.3, 34.3), "zone": 1}, {"p": Vector2(-2.4, 33.9), "zone": 1},
	{"p": Vector2(2.2, 24.4), "zone": 4, "low": true}, {"p": Vector2(6.8, 24.6), "zone": 4, "low": true}, {"p": Vector2(6.5, 26.8), "zone": 4, "low": true},
	{"p": Vector2(13.3, 3.3), "zone": 2, "from": Vector2(13.2, 2.1)}, {"p": Vector2(15.4, 1.0), "zone": 2, "from": Vector2(14.1, 1.2)},
	{"p": Vector2(-33.4, 1.4), "zone": 3}, {"p": Vector2(-32.0, 5.4), "zone": 3},
]
const KINDS := ["crate", "barrel", "net", "crate", "lantern", "net", "barrel"]
const NAMES := {"crate": "a crate", "barrel": "a cask", "net": "glass floats in a net", "lantern": "a lost lantern", "bottle": "a bottle with a letter in it", "tin": "a map tin"}
const LETTER_DAYS := [2, 3, 5, 6, 8, 9, 11, 13, 14, 16, 18, 19, 22, 24, 27, 30, 33, 37, 41, 43, 46, 49, 52, 54, 57, 62, 64, 67, 69, 72, 75, 78, 81, 83, 86, 88, 89, 92, 96, 98, 101, 103, 106, 108, 111, 114, 117, 119, 121, 123, 125, 128, 131, 135, 140, 150]
const SIZE := 1.4

# in the order they come ashore
const LETTERS := {
	"tide_1": {"title": "From the Next Light Along", "paper": "letter", "hand": "keeper", "text":
		"To the tiny light on the rock: I can see you! Two winters I looked that way and saw nothing. Then last night, one yellow spark. I burned my porridge staring at it. Keep it going. - Osk, Heron Point"},
	"tide_2": {"title": "To Whoever Finds This", "paper": "copy", "hand": "girl", "text":
		"My name is Pim and I am seven. Gran says bottles go wherever the sea wants. Please write back and say where the sea wanted. I put in a button so you know it is really from me."},
	"tide_3": {"title": "A Ship's Cook Complains", "paper": "damp", "hand": "captain", "text":
		"Day nine of fog. The crew say they hear bells under the water. I say it is my dumplings. We steer by nothing at all. If there is a light left on this coast, for pity's sake, turn it up."},
	"tide_4": {"title": "A Rhyme, Scratched on Slate", "paper": "stone", "hand": "carved", "text":
		"One for the lantern, two for the bell, three for the tide in the crab's old shell. Four for the wreck that walks alone, and none for the fire that is not its own."},
	"tide_5": {"title": "Pim Again", "paper": "copy", "hand": "girl", "text":
		"Nobody wrote back yet so I am trying a bigger bottle. We saw a light on the edge of the sea! Gran cried but she said it was the onions. There were no onions."},
	"tide_6": {"title": "Heron Point, in a Hurry", "paper": "letter", "hand": "keeper", "text":
		"Crabs on my steps, all shells and driftwood. They do not want me. They walk past me to the lamp every time. I think the dark in them hates a clean light. Or misses it. - Osk"},
	"tide_7": {"title": "A Page with Scorched Edges", "paper": "burnt", "hand": "diary", "text":
		"I have left them. They said the fire would keep the dark away, and it does, for an hour. Then it wants more. Ships, sheds, a whole pier. I rowed off with one oar. Do not signal ships that carry flames."},
	"tide_8": {"title": "The Cook, Much Happier", "paper": "damp", "hand": "captain", "text":
		"Saw your beam at four bells and followed it round the shoals like a dog after a sausage. All hands safe. I have named a pudding after your lighthouse. It is small, and it sticks to things."},
	"tide_9": {"title": "A Chart-Maker's Question", "paper": "log", "hand": "emm", "text":
		"There is something on the sea floor that I cannot draw, because it is never where I left it. It has moved south each month. It is as large as a church and it has one claw. Please tell me I have made a mistake."},
	"tide_10": {"title": "Osk's Last Oil", "paper": "torn", "hand": "keeper", "text":
		"The moths had my lamp out by midnight. I have oil for one more night and I will burn it pointing your way. If my light is gone in the morning, look after the coast, small one. You are doing it already."},
	"tide_11": {"title": "The One Who Left the Fire", "paper": "burnt", "hand": "diary", "text":
		"They follow the wreck and pick over what it leaves. They think that if it takes every lamp, theirs will be the only light in the world. They are waiting to see if you fall. Please do not."},
	"tide_12": {"title": "Pim, with a Drawing", "paper": "copy", "hand": "girl", "text":
		"This is your lighthouse. This is me. This is the monster and it is VERY big but look, I drew your light bigger. Gran says we can visit when it is over. I am bringing the button's brother."},
	"tide_13": {"title": "Two Harbours Over", "paper": "letter", "hand": "keeper", "text":
		"We heard the crash from here. Somebody said thunder. Somebody else said no, that is a very large crab falling down. There was dancing. There was also a ship with no lamps on it at the harbour mouth, counting ours. Nobody danced for long."},
	"tide_14": {"title": "Pim Learns to Row", "paper": "copy", "hand": "girl", "text":
		"Gran says we cannot come yet because of the fire boats. I am practising rowing in the bath. I have got as far as the taps. If the pirates come I will throw the soap."},
	"tide_15": {"title": "The Cook, Below Decks", "paper": "damp", "hand": "captain", "text":
		"Chased by a black brig two days. The bosun wanted to throw the dumplings overboard to go faster. I said to throw them AT something. Holed her at the waterline. I have been given a medal and asked never to cook them again."},
	"tide_16": {"title": "A Chart-Maker, Nearly There", "paper": "log", "hand": "emm", "text":
		"To the keeper of the small light: I draw charts, and for three months every line I have drawn has bent towards you. I am coming to see why. I will need a wall with no damp, and tea. I am sorry for the short notice. - N."},
	"tide_17": {"title": "From the One Who Left the Fire", "paper": "burnt", "hand": "diary", "text":
		"He was not always the Captain. He kept a light, like you. One winter it failed, and he burned his furniture, and then his boats, and then the house, to keep something shining. A ship came in by it. After that he could not stop."},
	"tide_18": {"title": "Osk, Being Brave", "paper": "letter", "hand": "keeper", "text":
		"Eleven lamps on her rail. I counted them through the glass. If you can see my point from where you are, look tonight at ten. I shall do a small dance in front of the window. It is not much. It is so you know somebody is up."},
	"tide_19": {"title": "Osk, After the Dance", "paper": "letter", "hand": "keeper", "text":
		"She went down at a quarter past one and I danced until two. I have done something to my hip. The wind has gone round to the west and it is singing in my keyhole, which it has never done. I have put a sock in it. - Osk"},
	"tide_20": {"title": "Pim Is Eight Now", "paper": "copy", "hand": "girl", "text":
		"I am eight. I got a compass and a cake. The cake was a lighthouse. Gran says the wind is wrong for visiting but I have packed anyway. I have packed the soap in case."},
	"tide_21": {"title": "Aunt Pell to Whom It May Concern", "paper": "log", "hand": "emm", "text":
		"If a girl of nineteen has landed on you in a kite made of bed sheets, she is mine. She eats a great deal. Do not let her near the roof. Tell her I am not cross. Tell her I am a little cross. The orange ones were my best."},
	"tide_22": {"title": "The Cook Sees Something Overhead", "paper": "damp", "hand": "captain", "text":
		"A shadow went over us at noon that took the time of a slow hymn to pass. Every lamp aboard went out, and we did not have any lit. The bosun says it was a cloud. I have never seen a cloud look down."},
	"tide_23": {"title": "From the Coast Watch, Everywhere", "paper": "letter", "hand": "keeper", "text":
		"To all lights still burning: there is a lighthouse abroad that is not one of ours. It is dark, and it moves. Do not answer it. If it signals, it signals a name. We do not know anybody called K."},
	"tide_24": {"title": "From the One Who Left the Fire", "paper": "burnt", "hand": "diary", "text":
		"I pulled him out of the water. I don't know why. He sat in the bottom of my boat and asked what day it was, and then he asked if the light at Stormhead was lit. I said there is no light at Stormhead. He cried like a man who has put down something heavy."},
	"tide_25": {"title": "One Line, No Name", "paper": "torn", "hand": "captain", "text":
		"K. It still has my key in it, and your lamp. It will come to the light it knows. Leave yours on. - C."},
	"tide_26": {"title": "Osk Turns His Chair Round", "paper": "letter", "hand": "keeper", "text":
		"Two! I looked away and I pinched myself and I looked back and there were still two. I used to look at one light with my porridge. Now I have to choose, and the porridge goes cold. I have never been so pleased about cold porridge. - Osk"},
	"tide_27": {"title": "Pim Is Nearly Packed", "paper": "copy", "hand": "girl", "text":
		"Gran says we are coming on Thursday but she has not said which one. Do you have a spare bed or shall I bring the bath? I can row it now. The button's brother says hello. He does not say much."},
	"tide_28": {"title": "Aunt Pell, Concerning Her Husband", "paper": "log", "hand": "emm", "text":
		"So he has turned up. He went out for a loaf in the year of the big herring. Tell him the table is still laid and I have moved the cat off his chair. Is he wearing the thick socks? Do not tell him I asked about the socks."},
	"tide_29": {"title": "The Cook Does Not Like a Harbour", "paper": "damp", "hand": "captain", "text":
		"Came on a harbour that is on no chart. Deep water, good steps, a big clear lamp and not a soul about. The bosun said it was perfect. Thirty years at sea and I have never seen a perfect harbour. I put the helm over. He is not speaking to me."},
	"tide_30": {"title": "From the One Who Left the Fire", "paper": "burnt", "hand": "diary", "text":
		"Nine ships saw a light in the north, and every man aboard thought it was home. Four came back. They are not coming for your lamp, they are only running. The old Captain is with me. He mends nets now, and he is careful with it. I think somebody taught him to be careful, once."},
	"tide_31": {"title": "From the Coast Watch, Counting", "paper": "letter", "hand": "keeper", "text":
		"To all lights still burning: we are thirty-one. In the spring we were nine. We do not know what you did, small one, but people keep going up their own stairs with a can of oil. Something very tall was seen walking away from Saint Orrin's. Nobody would blame you for shutting the door."},
	"tide_32": {"title": "To K., in the Same Hand as Before", "paper": "torn", "hand": "captain", "text":
		"K. I have heard who is coming down to you. We used to ask each other that, do you remember, who taught the first one? He is only a keeper that somebody took a lamp from. I know what that does. When you have stopped him, do not put him out. Give him a light. - C."},
	"tide_33": {"title": "Osk Has Snow", "paper": "letter", "hand": "keeper", "text":
		"I have not seen snow since I was as tall as my own table. I went out in it in my nightshirt. There is a row of very big fish going past my point, one behind another, all looking the same way. I waved. The last one looked round, and I went back in and put the lamp up. - Osk"},
	"tide_34": {"title": "Pim, on Her Way", "paper": "copy", "hand": "girl", "text":
		"WE HAVE SET OFF. It is Thursday. Gran is steering and I am the crew and also the cook. We had to stop because the sea was hard. I have made a snow seal on the front of the boat for luck. It looks a bit like Gran but I have not said."},
	"tide_35": {"title": "From H., Somewhere on the Ice", "paper": "log", "hand": "keeper", "text":
		"To the light that answered the yellow flag: I came home and there were footprints in my station and someone had fed my seal. I sat down on the step. Eleven winters. You are welcome to all the jam there is. I will bring it myself when I have finished being rude to whoever makes those chains."},
	"tide_36": {"title": "Pearl Players, Second Notice", "paper": "letter", "hand": "emm", "text":
		"The management regrets that THE LAMP AT THE END OF THE WORLD is closed until further notice, as the company has come to its senses and is very embarrassed. Mr Pym would like it known that the tentacles were his own idea. He would also like a word with Mr Pell about a shilling."},
	"tide_37": {"title": "Bertram, from the Lookout", "paper": "log", "hand": "diary", "text":
		"Saturday. I have remembered Friday. I had my boots on and I was walking down the ladder, and I was going to look at it, just to look. The heron bit me on the ear. I have written the heron a thank-you letter and I do not know where to send it. Can you do it? She is probably in your tree."},
	"tide_38": {"title": "The Cook Has Company", "paper": "damp", "hand": "captain", "text":
		"We have a stowaway. It is an old lady and a girl of eight, in a row boat, tied on behind, and neither of them will say when they tied it. The girl has been through my dumplings and says they would be better as soap. She has some soap. She has shown me. We are coming your way as far as the ice lets us."},
	"tide_39": {"title": "Miss Quill Regrets", "paper": "letter", "hand": "emm", "text":
		"I have the third pipe back. It is in Margaret, between the seventh rib and the eighth, and when the wind is in the south she hums. I do not think that I have ever been so happy. I must also report that every compass in the building is now pointing west, including two that are painted on."},
	"tide_40": {"title": "Aunt Pell, Concerning Socks", "paper": "log", "hand": "emm", "text":
		"He has written. Forty-one years, and it is two sides of paper, and one of them is a drawing of a crab. I have read it eleven times. Tell him I am not coming down to fetch him. Tell him the ferry leaves on the first of the month and that I have the good hat out for no particular reason."},
	"tide_41": {"title": "From Ilse, at the Pear Tree", "paper": "letter", "hand": "emm", "text":
		"She came! In the small hours, with her lamp lit, as long as the street and as quiet as a cat. She ate nine pears and slept under the tree. In the morning there was a lantern hanging from the lowest branch with your Keeper's initials on it. It must be thirty years old. It was still warm."},
	"tide_42": {"title": "The One Who Left the Fire, Rowing Again", "paper": "burnt", "hand": "diary", "text":
		"The old Captain cannot sleep. He says there is a light out there that knows his name, and that it said the same thing to him once before, in the winter when he was burning his chairs. He has asked me to tie him to the mast. I have done a proper knot. I am the one who is good at not answering."},
	"tide_43": {"title": "Osk Asks a Question", "paper": "letter", "hand": "keeper", "text":
		"Which one is yours? I looked out at supper and there were two small yellow lights on two small rocks, side by side. I looked for a long time. I got it in the end. One of them went dim for a second, and I thought, that is somebody opening a door. - Osk"},
	"tide_44": {"title": "Pim Is Being Sensible", "paper": "copy", "hand": "girl", "text":
		"The ship's compass has gone silly so I am doing the steering with my birthday one. It points at you. Everybody else on the boat keeps saying go left. I said no and I threw the soap at the bosun. He said thank you afterwards. He had soap in his eye and he was crying a bit."},
	"tide_45": {"title": "From Barnaby Finch, on the Back of an Invoice", "paper": "damp", "hand": "captain", "text":
		"They cleaned me out. I have one plank, one anchor and my father's kettle, and the kettle is only here because I sat on it. So put me down for a kettle. I mean it: if you are building something against that thing, I would like there to be a bit of my yard in it."},
	"tide_46": {"title": "From the Coast Watch, All Lights", "paper": "letter", "hand": "keeper", "text":
		"Sixty-eight. We have never had to use this page of the book before. All of us can see the new light in the west, and it has made no signal, not one. We have sent it the question that every light on this coast has to answer: WHO IS THERE? It sent back: WHO IS THERE. Leave yours burning."},
	"tide_47": {"title": "C., for the Last Time", "paper": "torn", "hand": "captain", "text":
		"K. That is what spoke to me. I would have followed it off the edge of the world. It has nobody in it, that is the whole of the secret; it only says back whatever you miss most. I have a boat and a net and forty years to make up, and I am coming to stand on your rock. Keep the kettle on. - C."},
	"tide_48": {"title": "From Pim, Very Close", "paper": "copy", "hand": "girl", "text":
		"I can SEE you. You are much smaller than in my drawing. You are flickering. Gran says that is how you know. She is crying and there are not any onions on this boat, I looked. We will wait behind the rocks until it is over and then I am going to knock on your door. I have the button."},
	"tide_49": {"title": "Osk Does the Count", "paper": "letter", "hand": "keeper", "text":
		"I counted them last night, up the coast and down. A hundred and two. I had to do it twice, because I lost my place at sixty, and because of my eyes. Every one of them was going up and down a little bit. I have had two breakfasts to celebrate. - Osk"},
	"tide_50": {"title": "Notice to All Staff, by Pim", "paper": "copy", "hand": "girl", "text":
		"I AM ASSISTANT KEEPER. I live in the top room and I have my own hook for my coat. Gran has the room with the bath in it. I am putting this in a bottle even though I live here now because I like getting letters. If you find it, it is from upstairs."},
	"tide_51": {"title": "Aunt Pell, Having Seen It", "paper": "log", "hand": "emm", "text":
		"I came for a fortnight and I have been a month. The girl has made me a chair that goes up and down by itself. I have not asked it to. He goes off down the ladder in the mornings with his sandwiches and I wave at the bubbles. The thick socks are holding up."},
	"tide_52": {"title": "The Pearl Players, Autumn Season", "paper": "letter", "hand": "emm", "text":
		"THE LAMP AT THE END OF THE WORLD will reopen with a new third act. The lamp goes out. The stage is quite dark. PYM: Who is there? And then, all round the theatre, everybody holds up whatever they have got. Bring a candle. Bring a second candle for the person next to you."},
	"tide_53": {"title": "H., with Jam", "paper": "log", "hand": "keeper", "text":
		"I went to see who made the chains. There was nobody there. There was only a very big heap of chain, and it had gone to rust, and there were puffins in it. I have taken the yellow flag down to wash it. If you see it up again, it means I have made more jam."},
	"tide_54": {"title": "An Invoice, Returned", "paper": "damp", "hand": "captain", "text":
		"To one kettle, lent. To one plank, ditto. PAID IN FULL, it says here, and somebody has put a hinge in with it. I have had that hinge down as missing for thirty-one years. I am not going to ask. B. Finch, Salvage, open every day, magnets considered."},
	"tide_55": {"title": "From a Net Shed", "paper": "torn", "hand": "captain", "text":
		"K. I have the shed at the end of your beach, if anybody wants a net done. I sleep all through the night. I did not know that you could. Yesterday a boy asked me what I used to be, and I said a keeper. He said what of. I said, of the light, and he said, oh, like her. - C."},
	"tide_56": {"title": "The Last Letter in the Book", "paper": "letter", "hand": "keeper", "text":
		"To whoever has the lamp after us. It sticks a bit at the top of the turn. Say something to it. It does not matter what. Fill it before you are tired, not after. You will think, one night, that nobody is looking. Somebody is always looking. Keep going. It is only ever tonight. - The Keeper, and his Mark, and a paw."},
}

var game
var lying: Array = []          # [{node, kind, stand, letter}]
var errands: Array = []
var out := false
var t := 0.0

static func letter(id: String) -> Dictionary:
	return LETTERS.get(id, {})

static func next_letter() -> String:
	for id in LETTERS:
		if not id in G.state.get("journal", []):
			return id
	return ""

func setup(g) -> void:
	game = g

# ---------- the morning ----------
func dawn() -> void:
	clear()
	var d := int(G.state.day)
	if d < 2:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = d * 7043 + 11
	var spots := open_spots()
	# the same spots in a different order each day
	for i in range(spots.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var s = spots[i]
		spots[i] = spots[j]
		spots[j] = s
	var n := 2
	var last := Nights.info(d - 1).mods as Array
	if "storm" in last or "spring" in last or "swarm" in last or "calm" in last:
		n = 3
	if Weather.of(d) == "mist":
		n += 1
	var kinds: Array = []
	# letters are caught up on: a day's delay does not lose one
	var due := LETTER_DAYS.filter(func(x): return x <= d).size()
	var have: int = LETTERS.keys().filter(func(id): return id in G.state.get("journal", [])).size()
	if have < due and next_letter() != "":
		kinds.append("bottle")
	if d >= 4 and int(G.state.charts) == 0 and Levels.known().any(func(l): return not G.explored(l) and d >= int(Levels.DEFS[l].from_day)):
		kinds.append("tin")
	for i in n:
		kinds.append(KINDS[rng.randi() % KINDS.size()])
	for i in mini(kinds.size(), spots.size()):
		_put(kinds[i], spots[i], rng)

func open_spots() -> Array:
	var low: bool = game.world.tide_target < 0.0
	return SPOTS.filter(func(s): return G.zone_open(int(s.zone)) and (low or not s.get("low", false)) \
		and not (s.has("from") and s.p.x > 10.5 and game.trader.here))

func _put(kind: String, s: Dictionary, rng: RandomNumberGenerator) -> void:
	var m := ModelLib.make("flot_" + kind)
	m.scale = Vector3.ONE * SIZE
	m.rotation.y = rng.randf_range(-0.7, 0.7)
	ModelLib.set_all(m, "rim", 0.6)
	add_child(m)
	var floats: bool = s.has("from")
	m.position = Vector3(s.p.x, game.world.tide_target if floats else game.world.ground_y(s.p.x, s.p.y), s.p.y)
	var stand := m.position
	if floats:
		stand = Vector3(s.from.x, MapData.DOCK_Y, s.from.y)
	else:
		# she stops a step short of it, on the side she comes from
		var road: Vector3 = game.road_pts[game._nearest_road(m.position)]
		var back := (road - m.position) * Vector3(1, 0, 1)
		stand += back.normalized() * 0.9
		stand.y = game.world.ground_y(stand.x, stand.z)
	var spark := Sprite3D.new()
	spark.texture = Fx.soft_tex()
	spark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	spark.pixel_size = 0.009
	spark.shaded = false
	spark.no_depth_test = true
	add_child(spark)
	lying.append({"node": m, "kind": kind, "stand": stand, "spark": spark, "floats": floats, "seed": rng.randf() * 6.0,
		"letter": next_letter() if kind == "bottle" else ""})

func clear() -> void:
	errands.clear()
	for w in lying:
		w.node.queue_free()
		w.spark.queue_free()
	lying.clear()

func _process(delta: float) -> void:
	t += delta
	for w in lying:
		if w.floats:
			w.node.position.y = game.world.tide - 0.04 + sin(t * 1.5 + w.seed) * 0.05
			w.node.rotation.z = sin(t * 1.1 + w.seed) * 0.10
		var k := 0.5 + 0.5 * sin(t * 3.0 + w.seed)
		w.spark.position = w.node.position + Vector3(0, 1.15 + 0.12 * k, 0)
		var going: bool = w in errands
		w.spark.modulate = Color(0.55, 0.95, 1.0, 0.9) if going else (Color(1.0, 0.85, 0.45, 0.35 + 0.5 * k) if w.kind != "bottle" else Color(0.6, 1.0, 0.85, 0.45 + 0.5 * k))

# ---------- fetching ----------
func pick(p: Vector2) -> bool:
	var rig: Cam3D = game.rig
	var best = null
	var bd := 1e9
	for w in lying:
		if rig.is_position_behind(w.node.position):
			continue
		var c := rig.unproject_position(w.node.position + Vector3(0, 0.35, 0))
		var r := maxf(18.0, absf(rig.unproject_position(w.node.position + Vector3(1.0, 0.35, 0)).x - c.x))
		var d := c.distance_to(p)
		if d < r and d < bd:
			bd = d
			best = w
	if best == null:
		return false
	if not best in errands:
		errands.append(best)
		Audio.sfx("click", 0.7)
		if not out:
			_run()
	return true

func _run() -> void:
	out = true
	var girl: Walker = game.girl
	var seal: Walker = game.seal
	while not errands.is_empty() and _free():
		var w: Dictionary = errands[0]
		var way: PackedVector3Array = game.road_route(girl.position, w.stand)
		girl.speed = 7.0
		seal.speed = 6.6
		girl.walk(way)
		var behind := way.duplicate()
		behind[behind.size() - 1] = way[way.size() - 2].lerp(way[way.size() - 1], 0.35) if way.size() > 1 else way[0]
		seal.walk(behind)
		while girl.walking and _free() and w in errands:
			await get_tree().process_frame
		if not _free() or not w in errands:
			break
		var d: Vector3 = w.node.position - girl.position
		girl.set_pose("girl_pick", 0.8)
		girl.pup.yaw_target = atan2(d.x, d.z)
		await get_tree().create_timer(0.55).timeout
		if not w in errands:
			break
		errands.erase(w)
		_take(w, true)
		while game.hud.has_dialog():
			await get_tree().process_frame
	girl.speed = 3.0
	seal.speed = 3.0
	out = false
	if _free():
		girl.walk(game.road_route(girl.position, game.GIRL_HOME))
		seal.walk(game.road_route(seal.position, game.GIRL_HOME + game.SEAL_OFF))

func _free() -> bool:
	return is_inside_tree() and game.dir.phase == "day" and not game.busy

# the boat is leaving or the lamps are being lit: she brings back what she was sent for, and nothing is lost
func hurry() -> void:
	for w in errands.duplicate():
		errands.erase(w)
		_take(w, false)

func _take(w: Dictionary, show: bool) -> void:
	lying.erase(w)
	var at: Vector3 = w.node.position
	var rng := RandomNumberGenerator.new()
	rng.seed = int(G.state.day) * 131 + int(at.x * 10.0)
	var says := ""
	match str(w.kind):
		"crate":
			var b := rng.randi_range(14, 24)
			G.add("brass", b)
			says = "+%d brass" % b
		"barrel":
			G.add("brass", 9)
			G.state.casts = int(G.state.get("casts", 0)) + 1
			game._update_actions()
			says = "+9 brass, +1 cast of bait"
		"net":
			var n := 2 if rng.randf() < 0.3 else 1
			G.add("glass", n)
			says = "+%d sea glass" % n
		"lantern":
			G.add("brass", 6)
			G.state.light = int(G.state.light) + 1
			G.changed.emit()
			says = "+6 brass, +1 Light tonight"
		"tin":
			G.add("charts", 1)
			says = "+1 chart"
		"bottle":
			if not w.letter in G.state.journal:
				G.state.journal.append(w.letter)
			game._update_actions()
			says = "A letter"
			if show:
				_read(w.letter)
			else:
				G.toast.emit("A letter from the tide: it is in the Journal.")
	game.fx.puff(at + Vector3(0, 0.3, 0), Color(1, 0.95, 0.8, 0.8), 8, 0.5)
	game.fx.text(at + Vector3(0, 1.4, 0), says, UI.GOLD, 20)
	Audio.sfx("cork" if w.kind == "bottle" else "gather")
	w.spark.queue_free()
	var gone: Node3D = w.node
	var tw := create_tween()
	tw.tween_property(gone, "scale", Vector3.ONE * 0.01, 0.25)
	tw.tween_callback(gone.queue_free)

func _read(id: String) -> void:
	var l := letter(id)
	var v: VBoxContainer = game.hud.dialog(str(l.title), 600)
	v.add_child(UI.ink(str(l.text), 21))
	v.add_child(UI.ink("(Kept in the Journal, under Notes.)", 16))
	game.hud.button_row(v, [UI.button("Good", func(): game.hud.close(v), true, 160)])
