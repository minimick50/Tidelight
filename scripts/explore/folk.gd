class_name Folk
# The people who wrote the letters, at home on their own islands. From a day in chapter 5 or 6 each of them stands by the
# path. Talk to one and there is a small present the first time; after that they ask for something, twice, and what they
# do with it helps the lighthouse for good. On every other visit there is something to say and something for the bag.
# Pim comes to live at the lighthouse after night 120 and stands on the plaza by day (game.gd puts her there).
#
# G.state.folk = {id: {"met": day, "done": favours done, "n": times talked to}}. Saved at dawn like everything else.

const SUPPER := 6               # more Light, once they have all sat down at one table
const ORDER := ["harald", "bertram", "pym", "quill", "ilse", "astronomer", "finch", "pim"]
const PEOPLE := {
	"harald": {"name": "Harald", "of": "the Winter Station", "isle": "winter", "from": 88, "at": Vector2(0.9, 5.2), "yaw": -6.0, "h": 1.86,
		"hello": "So it is you. A small girl and a seal. I had pictured somebody taller.\n\nEleven winters I have flown the yellow flag. Then I go out for one week, to be rude to somebody, and I come home, and there are footprints on my step and my own seal has jam on his nose.\n\nI am Harald. Sit. Not there, that is the stove.",
		"gift": {"glass": 5, "brass": 80}, "treat": {"glass": 2},
		"favours": [
			{"ask": "My mast is bent. I can see your light from here, but you cannot see my flag, and what is a flag for? If I had brass for a new one I would fly it every night. Then you would know that there is somebody up. It is wonderful what a person can do when they know there is somebody up.", "cost": {"brass": 600},
				"name": "The Yellow Flag", "desc": "The lamp holds 3 more Light. For good.", "thanks": "Look at that. You could see it from the moon. From both of them."},
			{"ask": "Now I will tell you what I want, and you will laugh. I want a second stove. One is for me. The other is for anybody who comes in off the ice and thinks that they are too late.", "cost": {"brass": 2200},
				"name": "The Second Stove", "desc": "The lamp holds 3 more Light. For good.", "thanks": "You did not laugh. I lit it at noon, and by one o'clock there were four puffins and a man from the ferry."}],
		"chat": ["Here. Jam. There is always jam.", "The whales go past the other way now. I count them. I give each of them a number, and then I forget the numbers.", "Wind north, force six. That is what we call a nice day.",
			"The seal has learned to open the jar. I am not proud, I am only telling you.", "Somebody came. From the ferry! He stayed for a week and he fixed the door. I had been going to fix that door for eleven winters."]},
	"bertram": {"name": "Bertram", "of": "the Mangrove Lookout", "isle": "mangrove", "from": 90, "at": Vector2(3.4, 2.6), "yaw": -10.0, "h": 1.92,
		"hello": "Stop there, please. Hold still. Girl, one. Seal, one. Time: just now.\n\nThank you. I am Bertram. I write down everything I see. I did miss a Friday once. I would like to tell you about that Friday some day, but not up here, because you can see the west from up here.\n\nThis was in the mud. I have written it down, so you can have it.",
		"gift": {"brass": 90, "wood": 0, "glass": 4}, "treat": {"brass": 45},
		"favours": [
			{"ask": "It is the glass. It has a scratch across it, so everything that I see has a scratch across it, and I have to write that down as well. If I had a good one, I could tell you what is coming and which way it is walking. I am quite reliable. Apart from the Friday.", "cost": {"brass": 500, "glass": 30},
				"name": "Bertram's Good Glass", "desc": "Every defence reaches 3% further. For good.", "thanks": "Oh! There are leaves on it. There are leaves on EVERYTHING. I shall need another notebook."},
			{"ask": "I have been thinking about ladders. Four more rungs would be eleven more yards of sea. The heron and I have done the sum separately and we agree.", "cost": {"brass": 2000, "glass": 60},
				"name": "Four More Rungs", "desc": "Every defence reaches 3% further. For good.", "thanks": "I can see your chimney. I can see what you had for breakfast. I have written it down."}],
		"chat": ["Mud. A heron. Mud. The heron again. You. It is turning into a very full day.", "The crocodile has a new tune. It is not a good tune. I did not dance, but it was close.", "I have moved my chair so that it faces your light. It was the heron's idea. She bit me until I did it.",
			"Would you sign the book? It says NOBODY on every line for six years, and I would like the next line to say something else.", "Friday. Mud. A light, on its rock, flickering. That is all. It was a very good Friday."]},
	"pym": {"name": "Mr Pym", "of": "the Pearl Players", "isle": "theatre", "from": 91, "at": Vector2(2.2, 4.4), "yaw": -12.0, "h": 2.0,
		"hello": "Madam! You find me without my tentacles.\n\nPym. Pym of the Pearl Players. You may remember me from such performances as trying to drown your house. I have written you nine letters to say that I am sorry, and I have torn them all up because they were in verse.\n\nPlease take this. It is the takings. There was only one person in the audience, and I do not want his money.",
		"gift": {"brass": 160}, "treat": {"brass": 60},
		"favours": [
			{"ask": "We have no curtain. HE had it, for a sail. An actor without a curtain is only a man shouting. Get us a curtain, and I swear to you that whenever you hold that rock of yours from dusk to dawn and not one of them gets past you, you shall hear about it.", "cost": {"brass": 900},
				"name": "Applause", "desc": "A night when nothing reaches the lighthouse pays you twice as much for it. For good.", "thanks": "Red! It is RED! Fourteen yards of it! I am going to stand behind it for a while. Do not wait for me."},
			{"ask": "I will be brief, which I never am. I would like to put on act three again, with the ending changed. We shall need two hundred candles, and somebody has got to pay for them.", "cost": {"brass": 2600},
				"name": "The New Third Act", "desc": "A night when nothing reaches the lighthouse pays three times as much. For good.", "thanks": "They all held up a candle. All of them. I forgot my line, and nobody minded, because there wasn't one."}],
		"chat": ["The crabs are doing very well. One of them wants to direct.", "The mask is in a box, and the box is in the sea, and the sea has been told not to give it back.", "Young lady, you have presence. The seal has more, but he cannot be taught to come in on time.",
			"Mr Pell has written about the shilling. I had hoped that he had drowned. I say that with affection.", "I used to be afraid of the dark at the back of the hall. Now I leave a chair out for it, with a lamp on."]},
	"quill": {"name": "Miss Quill", "of": "the Whale House", "isle": "bones", "from": 97, "at": Vector2(-0.4, 4.6), "yaw": 4.0, "h": 1.78,
		"hello": "You are the person who brought back the seventh rib. Do not deny it, you left a wet footprint on the second-best rug.\n\nOttoline Quill. I am so very glad. Margaret is glad. You may touch the vertebra. Not that vertebra.\n\nI found these under the floor when we took it up. They are of no interest to science.",
		"gift": {"glass": 12}, "treat": {"glass": 3},
		"favours": [
			{"ask": "She hums when the wind is in the south. It is always the same note, and I have been to a great deal of trouble to find out which. If somebody were to pay for a tuning fork the height of a man, you could have your bells ring that note. I believe that anything that has ever been a whale, or known one, would stop and listen.", "cost": {"brass": 700, "glass": 40},
				"name": "Margaret's Note", "desc": "Fog Bells hold creatures 0.15 seconds longer. For good.", "thanks": "There. Did you feel that in your teeth? That is a hundred miles of sea, saying good evening."},
			{"ask": "I should like to do the thing properly and build her a hall. A round one, so that there are no corners for the note to get lost in. I have saved up nineteen pounds.", "cost": {"brass": 2400, "glass": 80},
				"name": "The Round Hall", "desc": "Fog Bells hold creatures 0.15 seconds longer. For good.", "thanks": "I opened the door on Sunday and a whale was looking in at the window. I have never in my life been so well attended."}],
		"chat": ["You may climb on the exhibit today. Just the once. I shall be looking at a wall.", "I was put back by a whale, you know. When I was six. She was very firm about it.", "Every compass in the building points at your lighthouse now. I have stopped correcting them.",
			"The organ comes past on Thursdays and plays under the window. It has improved. It takes requests, if one is polite.", "I have added a plate. It says: THIS WAY TO THE LIGHT. It is the only one with no Latin on it."]},
	"ilse": {"name": "Ilse", "of": "the Pear Tree", "isle": "pear", "from": 102, "at": Vector2(4.7, 5.6), "yaw": -16.0, "h": 1.76,
		"hello": "There you are, love. I'd know that seal anywhere, I've read all about him.\n\nI'm Ilse. No, not the one on the door frame. She was my gran's gran's gran. We all get called Ilse, and we all end up with the post.\n\nI don't read them. I just know what's in them. It's in how people fold the paper. Have a pear.",
		"gift": {"glass": 4, "brass": 90}, "treat": {"brass": 30, "glass": 1},
		"favours": [
			{"ask": "I've two hundred bottles on this tree and one rowing boat, and it's got a hole in it that I put my foot over. If I had a proper post boat I'd be round by you every morning before the kettle was on. People do put things in with their letters, you know. They can't help it.", "cost": {"brass": 800},
				"name": "The Post Boat", "desc": "3 sea glass comes with the post every morning. For good.", "thanks": "She's painted blue, and she's called the Next Of Kin. I'll see you in the morning, love. Leave the door on the latch."},
			{"ask": "It's the far ones that I think about. The lights right up the top where nobody calls. If I had a bit of sail on her I could do the lot, all hundred and two, and be back by the Thursday.", "cost": {"brass": 2300},
				"name": "The Long Round", "desc": "3 more sea glass comes with the post every morning. For good.", "thanks": "There's a man up there who hadn't had a letter in twenty years. I didn't have one for him either, so I sat down on his step and wrote it."}],
		"chat": ["She's been again. Seven pears this time, and she's getting to be neat about it.", "Your Keeper used to come and sit under this tree with somebody. I don't gossip. She had lovely handwriting.", "Take one for the seal. He'll say that he doesn't like pears. He's lying.",
			"There's a letter here for a Miss P., Top Room, The Light. She's written it to herself. I'll drop it in.", "The gold ones don't do anything special, love. They just remember being looked after."]},
	"astronomer": {"name": "The Astronomer", "of": "the Moon Well", "isle": "moonwell", "from": 105, "at": Vector2(2.7, 7.0), "yaw": -10.0, "h": 1.86,
		"hello": "Is it supper? No? Is it still Tuesday?\n\nForgive the gown. I have been asleep since the shell stopped ticking. Nineteen years of measuring, and then one night of quiet, and I went over like a tree.\n\nYou put the moons out. I watched you do it, through the wrong end of the telescope, so I took you for somebody a very long way off.",
		"gift": {"glass": 10, "brass": 60}, "treat": {"glass": 3},
		"favours": [
			{"ask": "The great lamp. May I be rude about it? It is pointed by hand. By GUESSING. I could work you out an almanac: every night of the year, the height of the tide and the thickness of the air, and precisely how to hold the glass. I would need to buy a good deal of paper.", "cost": {"brass": 600, "glass": 80},
				"name": "The Lamp Almanac", "desc": "The beam burns 15% hotter. For good.", "thanks": "Page one: the longest night. I have only written KEEP IT LIT. The rest of the book is mostly sums."},
			{"ask": "I have found a mistake in it. It is on page one, and it is mine. If I am to do the stars again from the beginning, I shall want the big lens back from the pawnbroker.", "cost": {"brass": 2000, "glass": 120},
				"name": "The Second Edition", "desc": "The beam burns 15% hotter again. For good.", "thanks": "There is one star I could never account for. Low, warm, always a little unsteady. It has just been pointed out to me that it is you."}],
		"chat": ["There is ONE moon. I checked. I get up every hour and I check.", "The tide was four minutes late. I was so happy that I had to sit down.", "Do you know, I have never looked at the sea by day? It is quite blue. Nobody told me.",
			"I went to supper! There were other people there. One of them passed me the salt.", "I have named a star after your seal. It is a small one, and it is not where I left it."]},
	"finch": {"name": "Barnaby Finch", "of": "the Salvage Yard", "isle": "yard", "from": 112, "at": Vector2(1.5, 5.6), "yaw": -14.0, "h": 1.62,
		"hello": "You've got no magnets on you? Turn out the seal's pockets.\n\nRight. Finch. This is my plank. That's what they left me, that and the kettle, so if you've come to buy something, you can have a look at the plank.\n\nHere. It fell out of their crane when they ran for it. I don't want it. It's got THEM all over it.",
		"gift": {"brass": 240}, "treat": {"brass": 80},
		"favours": [
			{"ask": "I'll say this once. I want my yard back. Give me the brass to start with, and I'll go round every wreck between here and the ice and put it all in boxes, and then anything you want for that rock of yours, you get it off me. At my price. Not at Wen's. She's a lovely woman, but have you seen what she wants for a hinge?", "cost": {"brass": 1500},
				"name": "Finch's Price", "desc": "Raising a defence costs 5% less brass. For good.", "thanks": "I had to go behind the shed for a minute. There was something in my eye. It was a rivet."},
			{"ask": "It's the crane. I can have her going again, but I need a chain that isn't one of theirs. I had a look at one of theirs. It looked at me back.", "cost": {"brass": 3000},
				"name": "Finch's Crane", "desc": "Raising a defence costs 5% less brass. For good.", "thanks": "Up she goes! Eleven ton! I put it down again after. I only wanted to see it go up."}],
		"chat": ["That's not for sale. That's not for sale either. That's a gull.", "I've labelled the plank. PLANK. You've got to start somewhere.", "Somebody brought a hinge back. After thirty-one years! I've got it in a box with a bow on.",
			"No, you can't go up the crane. All right. Once. Don't tell the plank.", "I got my front teeth back. They were in the third box. They'd been filed under B, for Barnaby."]},
	"pim": {"name": "Pim", "of": "the Top Room", "isle": "", "from": 121, "h": 1.36,
		"hello": "I'm Pim! You're YOU! You're exactly the same as the button!\n\nI have been here since six o'clock and I've been up all the stairs and I counted them, and there is one more going up than coming down. The Keeper says I can be assistant if I can sit still for a minute, and I did it, nearly.\n\nI made you this. It's soap. It's meant to be a lighthouse.",
		"gift": {"brass": 100, "glass": 6},
		"favours": [],
		"chat": ["I want to have EVERYBODY to supper. Gran says that they'll come when they haven't got jobs that want doing.", "I did the lamp last night! I did the bit where you say good evening to it.", "Gran says that the sea is just a very big puddle that went to school.", "The Keeper let me ring the bell. Then he let me stop ringing the bell.", "Did you know that your seal can do stairs? He can't do them quietly.",
			"I wrote to Bertram, and he wrote back, and it just says GIRL, ONE.", "I'm going to be the Keeper after you, and then it's the seal, and then it's whoever wants it.", "Somebody's got to wave at the boats. I've worked it out. It's four hundred waves a week.",
			"I had a bad dream that it was dark, and then I came down here and it wasn't."]},
}

static func book() -> Dictionary:
	if not G.state.has("folk"):
		G.state["folk"] = {}
	return G.state.folk

static func met(id: String) -> bool:
	return book().has(id)

static func done(id: String) -> int:
	return int(book().get(id, {}).get("done", 0))

# who is at home on this island today
static func at_home(isle: String) -> String:
	for id in ORDER:
		if PEOPLE[id].isle == isle and int(G.state.day) >= int(PEOPLE[id].from):
			return id
	return ""

# every favour done: then they all come to supper (game.gd plays it on the next morning of the Long Watch, and there is a present in it)
static func everybody() -> bool:
	return ORDER.all(func(id): return done(id) >= PEOPLE[id].favours.size())

# what the chart says under an island where somebody lives
static func word(isle: String) -> String:
	var id := at_home(isle)
	if id == "":
		return ""
	if not met(id):
		return "Somebody is home."
	return "%s has a favour to ask." % PEOPLE[id].name if asks(id) else "%s is at home." % PEOPLE[id].name

# is there a favour they would like done today? The second comes a while after the first
static func asks(id: String) -> bool:
	var n := done(id)
	return met(id) and n < PEOPLE[id].favours.size() and (n == 0 or int(G.state.day) >= int(book()[id].get("last", 0)) + 6)

# said in the morning, on the day somebody comes home to an island she knows
static func news(d: int) -> String:
	for id in ORDER:
		if int(PEOPLE[id].from) == d and PEOPLE[id].isle != "" and G.explored(PEOPLE[id].isle):
			return "There is smoke over %s. Somebody has come home." % PEOPLE[id].of
	return ""

# those the Journal can have a page about
static func known() -> Array:
	return ORDER.filter(func(id): return int(G.state.day) >= int(PEOPLE[id].from) and (PEOPLE[id].isle == "" or G.state.get("levels", {}).has(PEOPLE[id].isle) or met(id)))

# ---------- what their favours do ----------
static func light() -> int:
	return 3 * done("harald") + (SUPPER if bool(G.state.get("supper", false)) else 0)

static func reach_k() -> float:
	return 1.0 + 0.03 * done("bertram")

static func clean_k() -> int:
	return 1 + done("pym")

static func stun() -> float:
	return 0.15 * done("quill")

static func beam_k() -> float:
	return 1.0 + 0.15 * done("astronomer")

static func price_k() -> float:
	return 1.0 - 0.05 * done("finch")

static func post() -> int:
	return 3 * done("ilse")

# ---------- ashore ----------
# where that is, so that she walks round them and not through
static func stands(isle: String) -> Array:
	var id := at_home(isle)
	return [] if id == "" else [[PEOPLE[id].at, 0.42]]

# nothing nasty walks about on somebody's own doorstep once they are home
static func keeps_off(isle: String, pts: Array) -> bool:
	var id := at_home(isle)
	return id != "" and pts.any(func(p): return (p as Vector2).distance_to(PEOPLE[id].at) < 5.5)

# puts whoever lives here by the path; ex is the expedition
static func settle(ex, isle: String) -> void:
	var id := at_home(isle)
	if id == "":
		return
	var q: Dictionary = PEOPLE[id]
	var it := {"t": "event", "p": q.at, "model": "folk_" + id, "verb": "Talk to %s" % q.name, "dur": 0.0, "pose": "girl", "folk": id}
	it["cb"] = func(_i): talk(ex, it)
	ex._spawn(it)
	var m: Node3D = it.model
	m.scale = Vector3.ONE * float(q.h) / maxf(Puppet._aabb(m).size.y, 0.1)
	m.rotation.y = deg_to_rad(float(q.yaw))
	ModelLib.set_all(m, "rim", 1.0)
	_play(m, "idle")

static func _play(m: Node3D, a: String) -> void:
	for ap in m.find_children("*", "AnimationPlayer", true, false):
		if ap.has_animation(a):
			ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
			ap.play(a, 0.3)

static func talk(ex, it: Dictionary) -> void:
	var m: Node3D = it.model
	var d: Vector3 = ex.girl.position - (it.node as Node3D).position
	m.create_tween().tween_property(m, "rotation:y", lerp_angle(m.rotation.y, atan2(d.x, d.z), 0.8), 0.3)
	_play(m, "talk")
	page(ex.hud, str(it.folk), func(loot): ex._loot(loot, (it.node as Node3D).position + Vector3(0, 1.6, 0)), func():
		if is_instance_valid(m):
			_play(m, "idle"))

# ---------- the page ----------
# pay is called with what they give; bye when the page has closed
static func page(hud, id: String, pay: Callable, bye := Callable()) -> void:
	var q: Dictionary = PEOPLE[id]
	var b := book()
	var v: VBoxContainer = hud.dialog("%s, of %s" % [q.name, q.of], 720)
	var says := ""
	var foot := ""
	var btns: Array = []
	var leave := func():
		hud.close(v)
		if bye.is_valid():
			bye.call()
	if not b.has(id):
		says = q.hello
		b[id] = {"met": int(G.state.day), "done": 0, "n": 0, "fed": int(G.state.day)}
		pay.call(q.gift)
		foot = "%s gives you %s." % [q.name, _what(q.gift)]
		btns = [UI.button("Thank you", leave, true, 180)]
		Audio.sfx("fanfare")
	else:
		var n: int = done(id)
		if asks(id):
			var f: Dictionary = q.favours[n]
			says = f.ask
			foot = "%s: %s" % [f.name, f.desc]
			btns = [UI.button("Not today", leave, false, 160), UI.button("Give %s" % _what(f.cost), func():
				if G.spend(f.cost):
					b[id].done = n + 1
					b[id]["last"] = int(G.state.day)
					if id == "harald":
						G.state.light_max = G.light_full()
						G.state.light = mini(int(G.state.light) + 3, int(G.state.light_max))
					G.changed.emit()
					Audio.sfx("fanfare")
					hud.close(v)
					_thanks(hud, id, f, bye)
				else:
					Audio.sfx("miss")
					hud.toast("That takes %s." % _what(f.cost)), true, 220)]
		else:
			says = q.chat[int(b[id].n) % q.chat.size()]
			b[id].n = int(b[id].n) + 1
			if q.has("treat") and int(b[id].get("fed", 0)) != int(G.state.day):
				b[id]["fed"] = int(G.state.day)
				pay.call(q.treat)
				foot = "%s gives you %s." % [q.name, _what(q.treat)]
			btns = [UI.button("Good day", leave, true, 160)]
	b[id]["seen"] = int(G.state.day)
	_write(v, id, says, foot)
	hud.button_row(v, btns)

static func _thanks(hud, id: String, f: Dictionary, bye: Callable) -> void:
	var v: VBoxContainer = hud.dialog("%s, of %s" % [PEOPLE[id].name, PEOPLE[id].of], 720)
	_write(v, id, f.thanks, "%s: %s%s" % [f.name, f.desc, "\nAnd something is on its way to Lantern Rock. Look for it tomorrow." if done(id) == 1 and Thanks.PLACES.has(id) else ""])
	hud.button_row(v, [UI.button("Good day", func():
		hud.close(v)
		if bye.is_valid():
			bye.call(), true, 160)])

static func _write(v: VBoxContainer, id: String, says: String, foot: String) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 22)
	v.add_child(h)
	h.add_child(UI.sprite_rect("folk_" + id, Vector2(150, 220)))
	var c := VBoxContainer.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.add_theme_constant_override("separation", 12)
	h.add_child(c)
	c.add_child(UI.ink("\"%s\"" % says, 20))
	if foot != "":
		c.add_child(UI.ink(foot, 19, "AlegreyaSans-Bold"))

# "80 brass and 5 sea glass"
static func _what(cost: Dictionary) -> String:
	var out: Array = []
	if int(cost.get("brass", 0)) > 0:
		out.append("%d brass" % int(cost.brass))
	if int(cost.get("glass", 0)) > 0:
		out.append("%d sea glass" % int(cost.glass))
	return " and ".join(out)
