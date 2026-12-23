class_name Places
# What there is on the islands besides the ground they are made of (that is Levels): on every one a hidden place to go into, with a
# puzzle, a chest and a map in it; five sights to draw; and one spot where somebody else's map says to dig.
#
#   Places.def(lid)   the level as the game plays it: Levels.DEFS with all of this put in. The island models are built from Levels alone,
#                     so nothing here needs an island building again.
#   Rooms stand by themselves at ROOM, off the edge of the map. Everything in them is written from the middle of the room, +y towards the camera.
#   room    model, size (half width, half depth), door (where outside, which model, after what), exit (where inside), lamps [x, y, z, range],
#           solid [x, z, radius], first (what she says to herself the first time), air (what is to be heard in there: sound, loudness, pitch)
#   puzzle  k = tune | face | pump | post | bring | lever | weigh   (see puzzle.gd for what each needs)
#   sights  where she stands, what she looks at, title, text; the drawings are art/sketch/<id>.webp, taken in the game by --sketches
#   box     the chest in the room: loot, and the map of the treasure of TREASURE[lid]

const ROOM := Vector2(62.0, -1.0)
const FLOOR := 2.0

const WHAT := {
	"reef": {
		"room": {"name": "The Singing Cave", "air": [["drip", 0.5, 1.0], ["drip", 0.35, 1.4], ["note_shell", 0.12, 0.5]], "size": Vector2(5.2, 4.2), "door": {"p": Vector2(-14.2, 1.2), "verb": "Go into its mouth"}, "exit": Vector2(-1.0, 3.5),
			"lamps": [[-3.6, 2.4, -2.4, 7.0], [3.2, 2.2, -2.6, 7.0], [1.6, 1.0, -0.4, 6.0, Color(0.35, 0.95, 0.90)]], "solid": [[1.7, -0.3, 1.45]],
			"first": "The stone face has its mouth open, and it always has. She ducks under the teeth. Inside it is cold and green and the walls are wet, and somewhere in here something is humming, very quietly, the same bit over and over, the way people do when they are washing up."},
		"mouth": {"p": Vector3(-14.35, 0, 0.45), "yaw": 4.0},
		"puzzle": {"id": "reef_song", "k": "tune", "sound": "note_shell", "order": [0, 2, 1, 2], "pitch": [0.75, 0.945, 1.125], "at": Vector2(3.9, 1.3),
			"keys": [{"p": Vector2(-3.5, -2.05), "up": 0.30, "model": "pz_shell", "s": 1.25, "reach": 2.2}, {"p": Vector2(-0.7, -2.85), "up": 0.34, "model": "pz_shell", "s": 1.0, "reach": 2.2}, {"p": Vector2(3.6, -2.45), "up": 0.38, "model": "pz_shell", "s": 0.78, "reach": 2.2}],
			"hear": {"p": Vector2(-3.8, 1.0), "up": 0.24, "reach": 2.1, "model": "pz_conch", "verb": "Put her ear to it"}, "verb": "Blow", "heard": "Four notes. It is the shells it is humming to.", "wrong": "The humming stops, waits, and starts again from the beginning.",
			"done": "The whole cave joins in. Something heavy says clunk."},
		"box": {"p": Vector2(3.9, 1.3), "model": "it_coffer", "loot": {"brass": 45, "glass": 2}, "locked": "It has no keyhole. It has a small brass ear where the keyhole ought to be.",
			"text": "Whoever hid this liked a tune. There is a purse in it, and a piece of paper folded into a boat. She unfolds the boat. It is a map."},
		"items": [{"t": "salvage", "p": Vector2(-3.0, 2.6)}, {"id": "reef_deep", "t": "note", "p": Vector2(1.4, 2.3), "model": "it_carving", "note": "reef_deep"}],
		"props": [{"model": "wild_hermit", "p": Vector2(2.7, 2.5), "h": 0.40, "yaw": 200.0, "alive": true}],
		"sights": [["reef_s1", Vector2(-12.4, 2.6), Vector3(-14.5, 4.4, -1.6), 9.0, "The Stone Face", "It has been smiling at the same wave for about a thousand years. It has moss for eyebrows and a wren in one ear."],
			["reef_s2", Vector2(0.4, -3.4), Vector3(2.4, 3.6, -6.4), 10.0, "The Little Striped Light", "Hardly bigger than our pantry. Somebody painted the stripes freehand, and ran out of green."],
			["reef_s3", Vector2(-0.6, 3.4), Vector3(-3.6, 2.6, -5.0), 13.0, "Doors in the Sea", "Three arches and no walls. The tide goes through them twice a day and never wipes its feet."],
			["reef_s4", Vector2(13.0, 8.6), Vector3(15.6, 0.8, 6.4), 9.0, "The Round Pool", "Eleven anemones, one shrimp and the whole sky. The shrimp thinks the sky is his."],
			["reef_s5", Vector2(-2.0, 0.8), Vector3(0.4, 0.8, -1.6), 9.5, "The Singing Cave", "If you hum, it hums. If you stop, it goes on for a bit, to be polite.", true]],
	},
	"wreck": {
		"room": {"name": "The Marigold's Hold", "air": [["creak", 0.35, 0.7], ["drip", 0.4, 0.8], ["creak", 0.25, 0.9]], "size": Vector2(5.6, 3.8), "door": {"p": Vector2(3.4, -3.4), "model": "it_hatch", "verb": "Climb down"}, "exit": Vector2(-4.2, 2.7),
			"lamps": [[-3.0, 2.3, -1.6, 7.5], [3.2, 2.3, -1.4, 7.5]], "solid": [[-1.9, -2.5, 0.85], [2.4, -2.7, 0.8], [4.9, 1.6, 0.7]],
			"first": "The ladder goes down further than she expected, and then it goes into water. The Marigold's hold is half full of the sea. There are barrels in it, and hammocks, and one shoe going slowly round and round. By the wall stand three pumps. They were made to be worked by three large sailors."},
		"puzzle": {"id": "wreck_pumps", "k": "pump", "verb": "Pump", "doing": "Pumping", "dur": 2.4, "water": 1.05, "keys": [{"p": Vector2(-4.2, -2.0), "model": "pz_pump"}, {"p": Vector2(0.3, -2.5), "model": "pz_pump"}, {"p": Vector2(4.3, -1.5), "model": "pz_pump"}],
			"step": ["It goes down with a gurgle, as far as the second rung.", "Down again. There is something square under there.", ""], "done": "The last of it goes out with a very rude noise. The seal looks impressed."},
		"box": {"p": Vector2(1.7, 0.7), "model": "it_chest", "loot": {"brass": 55, "glass": 2}, "locked": "It is right at the bottom, under a good deal of cold water. The pumps would shift it.",
			"text": "The ship's box. The pay is still in it, counted out in little bags, one for every sailor, with their names on. She reads them all. Under the bags lies a chart with a cross on it."},
		"items": [{"t": "salvage", "p": Vector2(-0.4, 1.4)}, {"id": "wreck_deep", "t": "note", "p": Vector2(-2.9, 0.4), "note": "wreck_deep"}],
		"sights": [["wreck_s1", Vector2(1.8, 2.6), Vector3(0.6, 3.0, -3.4), 15.0, "The Ribs of the Marigold", "You can see right through her, like a fish on a plate. She was the best ship on this coast."],
			["wreck_s2", Vector2(-14.6, -2.2), Vector3(-17.4, 1.4, -5.4), 10.0, "The Mast", "The sail is still tied on with good knots. Whoever tied them was expecting to untie them."],
			["wreck_s3", Vector2(12.6, 3.0), Vector3(14.4, 1.4, 1.6), 8.0, "The Anchors", "Too heavy to steal and too big to lose. So here they are."],
			["wreck_s4", Vector2(-7.0, 13.6), Vector3(-9.2, 0.8, 14.4), 6.0, "Six Old Jars", "One has an octopus in it. It has moved the other five to make a wall."],
			["wreck_s5", Vector2(-1.6, 2.2), Vector3(0.4, 0.8, -1.4), 10.0, "The Hold", "Hammocks for nine. One is much shorter than the others. I think there was somebody my size.", true]],
	},
	"gulls": {
		"room": {"name": "The Nursery", "air": [["flap", 0.18, 1.3], ["gust", 0.12, 1.2], ["drip", 0.25, 1.2]], "size": Vector2(5.0, 4.2), "door": {"p": Vector2(0.2, -0.6), "verb": "Go in"}, "exit": Vector2(0.6, 3.5),
			"lamps": [[0.4, 4.2, -1.2, 9.0, Color(0.95, 0.93, 0.80)], [-3.4, 2.0, -2.0, 6.0]], "solid": [[-1.5, -3.0, 0.8], [2.0, -3.1, 0.7]],
			"first": "It is not a cave so much as a bedroom. There is a hole in the roof, and light comes down it, and feathers. On the ledges are three very good nests, and in the middle stands a gull with her head on one side. The nests are empty. The gull looks at the girl as if she might know something about that."},
		"cave": {"p": Vector3(0.2, 0, -2.1), "yaw": 0.0},
		"puzzle": {"id": "gulls_eggs", "k": "bring", "verb": "Put the egg back", "things": [{"p": Vector2(3.2, 1.8), "model": "th_egg", "fits": "egg", "room": true}, {"p": Vector2(-6.2, 15.4), "model": "th_egg", "fits": "egg"}, {"p": Vector2(12.9, -6.6), "model": "th_egg", "fits": "egg"}],
			"keys": [{"p": Vector2(-3.3, -2.35), "up": 0.26, "reach": 2.3, "fat": 0.75, "model": "so_nest", "key": "egg"}, {"p": Vector2(0.3, -2.95), "up": 0.34, "reach": 2.3, "fat": 0.75, "model": "so_nest", "key": "egg"}, {"p": Vector2(3.5, -2.15), "up": 0.28, "reach": 2.3, "fat": 0.75, "model": "so_nest", "key": "egg"}],
			"name": "egg", "take": "It is warm, and rather heavier than it looks. Somebody will be missing this.", "empty": "An empty nest, lined with the good sort of moss. There ought to be an egg in it.", "step": ["One. The gull makes a noise like a small gate.", "Two. The gull counts them. She counts them again.", ""],
			"done": "Three. The gull sits down on all of them at once, somehow, and goes to sleep."},
		"box": {"p": Vector2(-3.7, 1.3), "model": "it_nest_glass", "loot": {"brass": 25, "glass": 4}, "verb": "Look in", "locked": "It is a nest full of shiny things. The gull puts one foot on it, quite politely. Not until the eggs are home.",
			"text": "The gull pushes the shiny nest across the floor with her beak. It is all for the girl: sea glass, a teaspoon, a brass button, and a bit of paper that turns out to be half of a very old map."},
		"items": [{"t": "gather", "p": Vector2(4.0, 0.2), "model": "it_nest_glass", "what": "nest"}, {"id": "gulls_deep", "t": "note", "p": Vector2(-1.4, 1.6), "note": "gulls_deep"}],
		"props": [{"model": "gull", "p": Vector2(0.2, -0.6), "h": 0.85, "yaw": 10.0, "alive": true}],
		"sights": [["gulls_s1", Vector2(13.4, -7.2), Vector3(11.8, 7.4, -8.4), 11.0, "Day-Mark Number Three", "Forty years of the Keeper rowing out here with an oil can. There is a dent in the rail where he leans."],
			["gulls_s2", Vector2(-11.4, -5.4), Vector3(-12.6, 4.8, -4.6), 4.6, "A Nest on the Ledge", "Three eggs, one button and a spoon. She has turned the spoon so that it shines at the sea."],
			["gulls_s3", Vector2(0.4, 1.4), Vector3(2.8, 2.4, -1.2), 9.0, "The One Who Looks Up", "The gulls have been unkind to this one. It does not seem to mind. It is looking at them, not at us."],
			["gulls_s4", Vector2(1.4, 12.6), Vector3(3.6, 1.0, 13.9), 7.0, "Somebody's Summer Camp", "A striped blanket, a kettle and a chair for one. The kettle is still warm. There is nobody here. I looked."],
			["gulls_s5", Vector2(-1.6, 1.0), Vector3(0.2, 1.0, -1.6), 10.0, "The Nursery", "The light comes down through the roof and moves over the nests, one at a time, like somebody going round with a candle.", true]],
	},
	"garden": {
		"room": {"name": "The Cistern", "air": [["drip", 0.5, 1.0], ["drip", 0.45, 1.26], ["drip", 0.4, 1.5]], "size": Vector2(5.4, 4.4), "wet": 0.045, "door": {"p": Vector2(10.6, 3.7), "verb": "Go down"}, "exit": Vector2(0.0, 3.8),
			"lamps": [[-3.8, 2.6, -2.6, 7.0], [3.8, 2.6, -2.6, 7.0], [0.0, 1.2, -0.4, 6.0, Color(0.40, 0.90, 0.95)]], "solid": [[-2.3, -1.6, 0.42], [2.3, -1.6, 0.42], [-2.3, 1.5, 0.42], [2.3, 1.5, 0.42], [0.0, -0.4, 1.15]],
			"first": "Steps, going down under the garden, each one with a fish cut in it. At the bottom is a room full of pillars standing up to their ankles in clear water. This is where the reef people kept the sea when they wanted it indoors. Four stone fish look at the walls, and in the middle there is a dry basin."},
		"steps": {"p": Vector3(10.6, 0, 2.5), "yaw": 0.0},
		"puzzle": {"id": "garden_fish", "k": "face", "turns": 4, "base": 45.0, "want": [[0, 3, 1, 2]], "start": [2, 0, 3, 0], "verb": "Turn the fish", "sound": "stone",
			"keys": [{"p": Vector2(-3.9, -2.7), "model": "pz_fish"}, {"p": Vector2(3.9, -2.7), "model": "pz_fish"}, {"p": Vector2(-3.9, 2.2), "model": "pz_fish"}, {"p": Vector2(3.9, 2.2), "model": "pz_fish"}],
			"step": "This one is looking at the basin now.", "done": "All four fish spit at once. The basin fills, and something under it floats up."},
		"box": {"p": Vector2(0.0, -2.7), "model": "it_coffer", "loot": {"brass": 70, "glass": 3}, "locked": "It is held down by a stone float in a dry pipe. If the basin in the middle had water in it, this would let go.",
			"text": "It is quite dry inside. Whoever packed it packed it for the bottom of the sea. A little bag of old brass, some glass, and a map drawn on eelskin."},
		"items": [{"t": "salvage", "p": Vector2(-4.4, 0.2)}, {"id": "garden_deep", "t": "note", "p": Vector2(4.4, 0.0), "model": "it_carving", "note": "garden_deep"}],
		"sights": [["garden_s1", Vector2(2.0, -4.0), Vector3(0.0, 2.8, -7.6), 9.0, "The Lady with the Lamp", "She has very big hands for a statue. You would need them, for a lamp like that."],
			["garden_s2", Vector2(-4.6, 0.8), Vector3(0.0, 0.5, -0.4), 9.0, "The Pool in the Middle", "It is only as deep as my knees, but it goes on being blue for much further down than that."],
			["garden_s3", Vector2(6.8, 4.2), Vector3(5.8, 2.0, 6.0), 7.0, "What Is Left of the Roof", "Four pillars, and the sky does the rest. It leaks."],
			["garden_s4", Vector2(1.6, 9.6), Vector3(0.0, 2.2, 7.4), 9.0, "The Front Door", "There are hinges, but there never was a door. I think they only wanted you to stop for a moment and then come in."],
			["garden_s5", Vector2(-1.0, 2.6), Vector3(0.0, 1.0, -1.4), 10.5, "The Cistern", "Every drop that falls in here says a different note. I stayed for eleven.", true]],
	},
	"drowned": {
		"room": {"name": "Inside the Drowned Light", "air": [["drip", 0.4, 0.8], ["creak", 0.2, 0.6], ["tide", 0.12, 0.7]], "size": Vector2(4.9, 4.4), "door": {"p": Vector2(0.2, -8.4), "verb": "Go in", "after": "drowned_door"}, "exit": Vector2(0.4, 3.7),
			"lamps": [[-3.0, 2.4, -1.8, 7.5], [2.8, 2.2, 0.4, 6.5]], "solid": [[-3.7, -2.5, 0.8], [3.5, -2.5, 1.2], [-3.9, 2.2, 0.55]],
			"first": "The bottom of the tower. A table, a coat on a hook, a stair that goes up four steps and then stops being a stair. Something with claws has been in here, and it was in a hurry. At the back there is a store cupboard with an iron grating over it. It never got that open."},
		"puzzle": {"id": "drowned_plates", "k": "post", "keys": [{"p": Vector2(-2.3, 0.4), "model": "pz_plate"}, {"p": Vector2(2.2, 0.9), "model": "pz_plate"}], "verb": "Leave the seal here", "off": "Call the seal",
			"gate": {"model": "pz_gate", "p": Vector2(0.0, -2.55), "up": 1.7}, "one": "The stone goes down under him, and behind the grating something clicks. Once. It would like another one.", "feel": "The stone she is standing on sinks a little. It would take two of them.",
			"done": "Both stones down. The grating goes up, squealing, and stays up."},
		"box": {"p": Vector2(0.0, -3.2), "model": "it_chest", "reach": 2.3, "loot": {"brass": 80, "glass": 3}, "locked": "There is a grating in the way. It wants something heavy on both of those loose stones, at the same time.",
			"text": "Stores, says the lid. Wick, putty, two tins of peaches, a tin of brass polish, a tin of brass. And under the peaches, where nobody but a keeper would look, a map."},
		"items": [{"t": "salvage", "p": Vector2(-2.6, -1.4)}, {"id": "drowned_deep", "t": "note", "p": Vector2(3.6, 2.4), "note": "drowned_deep"}],
		"sights": [["drowned_s1", Vector2(-1.4, -6.6), Vector3(1.4, 5.2, -11.6), 14.0, "The Drowned Light", "It was opened from the top, like an egg. I have drawn it with its lamp in. It looked wrong without."],
			["drowned_s2", Vector2(-1.0, 1.8), Vector3(-3.2, 1.6, 3.6), 7.0, "A Claw", "It is longer than the boat. It is only the one claw. I keep looking behind me for the rest."],
			["drowned_s3", Vector2(13.6, 5.2), Vector3(15.6, 0.8, 7.8), 7.0, "The Burnt Boat", "You can still smell it. On the seat somebody has cut a row of little notches, one for every light."],
			["drowned_s4", Vector2(0.2, -2.6), Vector3(1.0, 1.4, -0.8), 6.0, "Scratches", "Five of them, each as deep as my arm. The moss has started to fill them in. It is taking its time."],
			["drowned_s5", Vector2(-0.8, 2.0), Vector3(0.0, 1.2, -1.6), 10.0, "The Bottom of the Tower", "His cup is still on the table. I turned it the right way up.", true]],
	},
	"heron": {
		"room": {"name": "Osk's Kitchen", "air": [["fire", 0.12, 0.8], ["creak", 0.14, 1.2]], "size": Vector2(5.2, 4.0), "door": {"p": Vector2(-5.4, -10.9), "verb": "Go in", "after": "heron_door"}, "exit": Vector2(-1.8, 3.4),
			"lamps": [[-3.0, 2.4, -1.4, 7.5], [3.2, 2.4, -1.0, 7.0]], "solid": [[0.0, -3.1, 1.3], [-4.3, -1.7, 0.9], [4.2, -1.2, 1.1], [1.3, 1.1, 0.8]],
			"first": "It is one round room with everything Osk owns in it, and none of it put away. There are forty-one drawings of herons. In the middle of the back wall is the clockwork that turns the lamp, and it is not turning, because three of its wheels are missing. One of them has been used as a bread board."},
		"puzzle": {"id": "heron_gears", "k": "bring", "verb": "Fit the wheel", "things": [{"p": Vector2(3.6, 2.4), "model": "th_gear", "s": 0.78, "fits": "s", "room": true}, {"p": Vector2(-3.9, 1.4), "model": "th_gear", "s": 1.0, "fits": "m", "room": true}, {"p": Vector2(-8.4, -12.6), "model": "th_gear", "s": 1.24, "fits": "l"}],
			"keys": [{"p": Vector2(-1.7, -1.8), "model": "so_axle", "s": 1.24, "key": "l"}, {"p": Vector2(0.0, -1.5), "model": "so_axle", "s": 0.78, "key": "s"}, {"p": Vector2(1.7, -1.8), "model": "so_axle", "s": 1.0, "key": "m"}],
			"name": "wheel", "take": "A brass wheel, with crumbs on.", "empty": "A bare axle. The mark round it shows how big the wheel was.", "bad": "She tries it. It is not the right size for this one.", "step": ["It drops on with a click.", "Another click. The big weight shivers.", ""], "spin": true,
			"done": "Tick. Tick. Tick. High over their heads, the lamp begins to go round."},
		"box": {"p": Vector2(4.2, 1.0), "model": "it_chest", "loot": {"brass": 110, "glass": 4}, "locked": "It is on the same chain as the clockwork. When the wheels turn, the lid will lift. Osk does not hold with keys.",
			"text": "On top is a note: IF YOU MENDED IT YOU CAN HAVE WHAT IS IN THE BOX. - O. What is in the box is his savings, a dried fish, and a map he won at cards."},
		"items": [{"t": "salvage", "p": Vector2(-3.4, 2.7)}, {"id": "heron_deep", "t": "note", "p": Vector2(2.6, -0.2), "note": "heron_deep"}],
		"sights": [["heron_s1", Vector2(-7.4, -10.2), Vector3(-3.4, 4.6, -14.0), 13.0, "Osk's Light", "He painted it himself, and you can see where he stopped for lunch."],
			["heron_s2", Vector2(-15.6, 5.2), Vector3(-13.7, 1.8, 4.2), 6.0, "A Post for a Heron", "Osk puts these out for them, so that they can sit down. They stand next to it."],
			["heron_s3", Vector2(-24.2, 0.6), Vector3(-25.4, 1.0, -1.6), 7.0, "The Boat That Is a House", "Two mice and a crab live in it. The crab has the best end."],
			["heron_s4", Vector2(17.6, -6.0), Vector3(15.6, 5.0, -8.8), 9.0, "A Wall with a Good View", "There is no house behind it. I think somebody built the window first and was so pleased with it that he stopped."],
			["heron_s5", Vector2(-1.4, 1.4), Vector3(0.2, 1.2, -1.6), 10.0, "Osk's Kitchen", "Forty-one herons, all looking left. Osk says that is their good side.", true]],
	},
	"cove": {
		"room": {"name": "The Strongroom", "air": [["fire", 0.28, 0.9], ["creak", 0.2, 0.8]], "size": Vector2(4.9, 3.8), "door": {"p": Vector2(17.8, -4.2), "model": "pl_trap", "verb": "Lift the trapdoor"}, "exit": Vector2(-0.8, 3.2),
			"lamps": [[3.4, 1.3, 1.0, 7.0, Color(1.0, 0.48, 0.16)], [-3.4, 2.2, -1.6, 7.0]], "solid": [[-4.2, -1.8, 0.8], [3.9, 1.3, 0.6], [0.0, -3.5, 1.1], [4.2, -2.7, 0.7]],
			"first": "A ladder, and then the smell of tar. They have dug a room out of the hill and filled it with lamps. Ship's lamps, street lamps, a night light with rabbits on, all in cages, all out. In the corner a pot of fire is burning, because these are people who would rather have a fire. At the back is an iron door with three wheels in it."},
		"puzzle": {"id": "cove_lock", "k": "face", "drum": true, "turns": 4, "want": [[2, 1, 0]], "start": [0, 3, 1], "verb": "Turn the wheel", "sound": "ratchet",
			"keys": [{"p": Vector2(-1.5, -2.3), "model": "pz_wheel"}, {"p": Vector2(0.0, -2.3), "model": "pz_wheel"}, {"p": Vector2(1.5, -2.3), "model": "pz_wheel"}], "names": ["a skull", "an anchor", "a flame", "a crown"], "show": "It stops at %s.",
			"done": "All three wheels sink into the door, and the bolts go back one after another."},
		"box": {"p": Vector2(2.9, -1.0), "model": "it_chest", "loot": {"brass": 140, "glass": 5}, "locked": "It is chained to the iron door. The door has a wheel with pictures on, three times over.",
			"text": "The bit they were keeping for the Captain. Brass, mostly, and a hat, and a map with a cross on it that somebody has gone over twice so as not to forget."},
		"items": [{"t": "salvage", "p": Vector2(-3.2, 0.2)}, {"id": "cove_deep", "t": "note", "p": Vector2(-2.6, 1.9), "model": "it_burnt", "note": "cove_deep"}],
		"sights": [["cove_s1", Vector2(-10.0, 11.4), Vector3(-7.6, 2.0, 9.8), 8.0, "The Skull Gate", "It is a whale and two sheep. They have put teeth on it to make it look worse."],
			["cove_s2", Vector2(-3.2, 1.0), Vector3(-5.0, 1.2, -0.8), 6.0, "A Heap of Other People's Things", "Every box has somebody's name on it. One says FRAGILE. They have dropped that one twice."],
			["cove_s3", Vector2(22.4, -5.4), Vector3(22.0, 4.0, -7.6), 7.0, "The Rail of Lamps", "Every one of these was somebody's. I have drawn them lit. I shall know them again."],
			["cove_s4", Vector2(2.0, 7.2), Vector3(-0.4, 1.4, 9.0), 7.0, "The Boat They Never Finished", "Good ribs. Whoever began this knew what he was doing. I wonder if they ever let him build anything else."],
			["cove_s5", Vector2(-1.4, 1.4), Vector3(0.2, 1.1, -1.6), 9.5, "The Strongroom", "The night light with rabbits on is the worst. Somewhere there is somebody who cannot get to sleep.", true]],
	},
	"kites": {
		"room": {"name": "The Loft", "air": [["gust", 0.16, 1.2], ["creak", 0.22, 1.1], ["note_chime", 0.08, 0.75]], "size": Vector2(5.4, 4.0), "door": {"p": Vector2(11.4, 3.3), "verb": "Go in"}, "exit": Vector2(1.6, 3.4),
			"lamps": [[-3.2, 2.6, -1.2, 7.5], [3.4, 2.6, -1.2, 7.5]], "solid": [[4.2, 0.7, 0.9], [-4.4, -1.4, 0.7]],
			"first": "It is all kites. They hang from the roof like bats, box ones and long ones and one the shape of a cow. There is a sewing machine with half a wing in it. Along the back somebody has hung four brass pipes on strings, and there is a very small wind in here, all to itself, going round and round looking for a tune."},
		"puzzle": {"id": "kites_chimes", "k": "tune", "sound": "note_chime", "order": [0, 2, 1, 3, 2], "pitch": [0.75, 0.84, 1.0, 1.125], "at": Vector2(-3.9, 0.9),
			"keys": [{"p": Vector2(-3.0, -2.35), "model": "pz_chime1", "fat": 0.2}, {"p": Vector2(-1.0, -2.35), "model": "pz_chime2", "fat": 0.2}, {"p": Vector2(1.0, -2.35), "model": "pz_chime3", "fat": 0.2}, {"p": Vector2(3.0, -2.35), "model": "pz_chime4", "fat": 0.2}],
			"hear": {"p": Vector2(3.2, 1.7), "model": "pz_musicbox", "verb": "Wind it up"}, "verb": "Ring", "heard": "Five notes, and then it goes clunk. That is as much of it as Rook ever wrote down.", "wrong": "The small wind sighs. It knows that is not how it goes.",
			"done": "The small wind takes it up and goes round and round with it, and every kite in the roof lifts."},
		"box": {"p": Vector2(-3.9, 1.1), "model": "it_chest", "loot": {"brass": 150, "glass": 5}, "locked": "A box with a paper sail on the lid. It wants a wind, and the only one in here is busy with a tune it cannot remember.",
			"text": "The paper sail fills and the lid goes up. Aunt Pell's egg money, forty years of it, with a note saying she knows who took the last lot. Pinned inside the lid is a map with a cross."},
		"items": [{"t": "salvage", "p": Vector2(-1.6, 1.8)}, {"id": "kites_deep", "t": "note", "p": Vector2(0.4, 0.2), "note": "kites_deep"}],
		"sights": [["kites_s1", Vector2(-1.6, -10.6), Vector3(1.8, 9.0, -12.6), 14.0, "The Mill", "It grinds nothing. Rook says it is only there so that you can see how much wind there is before you go out and lose your hat."],
			["kites_s2", Vector2(-18.8, -8.8), Vector3(-21.4, 6.8, -9.0), 9.0, "The Wind Harp", "It only knows three notes. It has been doing its best with them for sixty years."],
			["kites_s3", Vector2(3.6, 7.0), Vector3(4.2, 4.8, 4.7), 8.0, "Rook's Second Glider", "The left wing is too long or the right wing is too short. I measured. It is both."],
			["kites_s4", Vector2(12.8, 4.8), Vector3(9.6, 5.0, 1.2), 10.0, "The Kite Shed", "There is a row of hooks by the door, one for each kite, with its name. The last hook says ME."],
			["kites_s5", Vector2(-0.6, 1.8), Vector3(0.2, 1.4, -1.6), 10.5, "The Loft", "The cow is called Doris. She has been up eleven times, which is more than most cows.", true]],
	},
	"stormhead": {
		"room": {"name": "The Oil Cellar", "air": [["drip", 0.45, 0.7], ["tide", 0.18, 0.6], ["groan", 0.10, 0.8]], "size": Vector2(5.2, 4.0), "door": {"p": Vector2(-1.0, -13.8), "verb": "Go down"}, "exit": Vector2(-3.6, 3.4),
			"lamps": [[-3.4, 2.3, -1.4, 7.0], [2.6, 2.3, -1.2, 7.5]], "solid": [[4.4, -1.0, 0.6], [-4.6, 0.6, 0.5]],
			"first": "The sea took the tower, but it left the cellar. Four great tanks stand along the wall with a brass valve on each, and pipes from all of them run together into one thin one that goes up through the roof to where the lamp was. There is a chair down here, or there was. There are three legs of it left."},
		"steps": {"p": Vector3(-1.0, 0, -15.0), "yaw": 0.0},
		"puzzle": {"id": "storm_valves", "k": "lever", "verb": "Turn the valve", "want": [false, true, false, true], "start": [true, true, false, false], "on": "Open.", "off": "Shut.", "sound": "ratchet",
			"keys": [{"p": Vector2(-3.6, -2.2), "model": "pz_valve"}, {"p": Vector2(-1.2, -2.2), "model": "pz_valve"}, {"p": Vector2(1.2, -2.2), "model": "pz_valve"}, {"p": Vector2(3.6, -2.2), "model": "pz_valve"}],
			"done": "The thin pipe ticks, and fills. It has been waiting forty-four years to do that. In the corner a little flame stands up by itself."},
		"box": {"p": Vector2(3.6, 1.6), "model": "it_chest", "loot": {"brass": 170, "glass": 6}, "locked": "It is bolted to the pipe, and the bolt is worked by the oil. Good oil. Somebody has written on the wall which tanks are which.",
			"text": "Two mugs, two pairs of gloves, two names. The keepers' box, from when there were two keepers. The money in it is in two halves. She takes both. There is a map as well, in the handwriting she knows."},
		"items": [{"t": "salvage", "p": Vector2(0.4, 1.8)}, {"id": "storm_deep", "t": "note", "p": Vector2(-1.8, 1.0), "model": "it_carving", "note": "storm_deep"}],
		"sights": [["storm_s1", Vector2(6.4, -6.6), Vector3(3.6, 7.0, -11.6), 14.0, "What Is Left of Stormhead", "It must have been five times as tall as ours. You can put your hand flat on the stones and feel the sea hitting the bottom of them."],
			["storm_s2", Vector2(-7.0, 6.6), Vector3(-10.0, 5.6, 2.6), 10.0, "The House with No Roof", "Two chairs on one side of the table, and none on the other. They used to sit and look out together."],
			["storm_s3", Vector2(18.8, 0.8), Vector3(20.6, 5.6, -0.7), 8.0, "The Fog Bell", "The rope is new. Everything else here is forty-four years old and the rope is new."],
			["storm_s4", Vector2(4.2, 2.6), Vector3(2.4, 2.9, 1.1), 6.0, "A Piece of the Top", "One bite of the tower wall, with the green stripe still on it. It came down whole, and landed the right way up."],
			["storm_s5", Vector2(-0.6, 1.4), Vector3(0.0, 1.2, -1.8), 10.0, "The Oil Cellar", "The Keeper has never said there was a cellar. When I showed him this he looked at it for a long time and then he put the kettle on.", true]],
	},
	"town": {
		"room": {"name": "The Schoolroom", "air": [["bubbles", 0.35, 1.0], ["bubbles", 0.25, 1.3], ["whalesong", 0.06, 0.8]], "size": Vector2(5.4, 4.2), "door": {"p": Vector2(-4.8, 9.2), "verb": "Go in"}, "exit": Vector2(0.0, 3.6),
			"lamps": [[-3.4, 2.4, -1.6, 7.5, Color(0.62, 0.95, 1.0)], [3.4, 2.4, -1.6, 7.5, Color(0.62, 0.95, 1.0)]], "solid": [[-2.6, 0.5, 0.85], [2.4, 0.5, 0.85], [-4.6, -1.4, 0.6], [-1.8, -2.95, 0.42], [0.0, -2.95, 0.42], [1.8, -2.95, 0.42]],
			"first": "Eight small desks, and a fish at each of them. The fish leave, in good order. There is writing on the slate that the sea has not quite managed to rub out: TODAY WE ARE LEARNING THE BELLS. Four handbells stand in a row on the front desk, green, all in their proper places. She thinks it was a Tuesday."},
		"puzzle": {"id": "town_bells", "k": "tune", "sound": "note_bell", "order": [3, 1, 2, 0, 1], "pitch": [0.75, 1.0, 1.125, 1.5], "at": Vector2(4.2, 1.6),
			"keys": [{"p": Vector2(-2.7, -2.9), "up": 0.66, "reach": 2.3, "model": "pz_handbell", "s": 1.25}, {"p": Vector2(-0.9, -2.9), "up": 0.66, "reach": 2.3, "model": "pz_handbell", "s": 1.1}, {"p": Vector2(0.9, -2.9), "up": 0.66, "reach": 2.3, "model": "pz_handbell", "s": 0.95}, {"p": Vector2(2.7, -2.9), "up": 0.66, "reach": 2.3, "model": "pz_handbell", "s": 0.8}],
			"hear": {"p": Vector2(4.4, -0.9), "model": "pz_bellrope", "verb": "Pull the rope"}, "verb": "Ring", "heard": "Up in the tower, five slow notes, one after another, coming down through the water.", "wrong": "No. A bubble comes out of the slate, as if somebody had sighed.",
			"done": "Lesson one, says the slate. You can almost hear them put their desks down."},
		"box": {"p": Vector2(4.2, 1.6), "model": "it_urn", "loot": {"brass": 180, "glass": 8}, "verb": "Open", "locked": "THE PRIZE, it says on the lid, FOR WHOEVER RINGS IT RIGHT.",
			"text": "The prize was never given. It is a jar of glass marbles, every colour there is, and round them somebody has wrapped a map for a treasure hunt. It would have been for the last day of term."},
		"items": [{"t": "salvage", "p": Vector2(-4.2, 1.6)}, {"id": "town_deep", "t": "note", "p": Vector2(0.0, 0.7), "note": "town_deep"}],
		"sights": [["town_s1", Vector2(3.2, -1.2), Vector3(0.0, 2.8, -2.6), 9.0, "The First Keeper", "He is holding his lamp up to look at us. There are limpets on his boots. I cleaned one eye."],
			["town_s2", Vector2(0.8, -14.6), Vector3(3.6, 5.4, -16.8), 11.0, "The Bell Tower", "A conger lives in the top. When the bell rings, he comes out and looks cross, like anybody would."],
			["town_s3", Vector2(-12.0, 2.6), Vector3(-13.8, 1.8, 1.1), 7.0, "A Well, Under the Sea", "I dropped a stone in. It fell up."],
			["town_s4", Vector2(3.4, 7.6), Vector3(6.4, 2.6, 5.4), 11.0, "Our Street", "They left the washing out. It is still going, all in the same direction."],
			["town_s5", Vector2(-1.2, 2.2), Vector3(0.0, 1.2, -1.6), 10.5, "The Schoolroom", "I sat at the smallest desk. There is a T cut in it, and under the T a very small and careful I.", true]],
	},
	"stair": {
		"room": {"name": "The Hall of Lessons", "air": [["hum", 0.16, 1.0], ["drip", 0.3, 0.9]], "size": Vector2(5.4, 4.4), "door": {"p": Vector2(-11.6, 3.2), "verb": "Go down"}, "exit": Vector2(0.0, 3.8),
			"lamps": [[-3.6, 2.8, -2.4, 7.0], [3.6, 2.8, -2.4, 7.0]], "solid": [[0.0, -0.5, 0.85]],
			"first": "Under the stair there is a long cool room. Four stone keepers stand in it, one near each corner, each with a lamp held out in front. None of them is looking at any of the others. On the wall, worn smooth by a great many shoulders, it says: ONE OF YOU PASSES IT TO THE NEXT."},
		"steps": {"p": Vector3(-11.6, 0, 2.0), "yaw": 0.0},
		"puzzle": {"id": "stair_ring", "k": "face", "turns": 4, "base": 0.0, "want": [[1, 0, 3, 2], [0, 3, 2, 1]], "start": [3, 2, 0, 0], "verb": "Turn the keeper", "sound": "stone", "rays": true,
			"keys": [{"p": Vector2(-3.2, -2.5), "up": 0.12, "model": "pz_keeper"}, {"p": Vector2(3.2, -2.5), "up": 0.12, "model": "pz_keeper"}, {"p": Vector2(3.2, 1.6), "up": 0.12, "model": "pz_keeper"}, {"p": Vector2(-3.2, 1.6), "up": 0.12, "model": "pz_keeper"}],
			"step": "", "done": "The light goes from hand to hand all the way round, and does not stop."},
		"box": {"p": Vector2(0.0, -2.8), "model": "it_coffer", "loot": {"brass": 190, "glass": 7}, "locked": "There is a lens in the lid, and nothing coming through it. The four of them ought to be handing something on.",
			"text": "It is what each of the pupils left behind on the last day: a button, a tooth, a very good marble, a little money for the next one. And a map, with a cross on it, in crayon."},
		"items": [{"t": "salvage", "p": Vector2(-4.5, -0.6)}, {"id": "stair_deep", "t": "note", "p": Vector2(4.5, -0.4), "model": "it_carving", "note": "stair_deep"}],
		"sights": [["stair_s1", Vector2(-1.0, 7.2), Vector3(-3.4, 3.7, 6.0), 8.0, "The First Marker", "It has a lens in it as big as a plate. If you put your eye to it you can see the next one, and the next one after that."],
			["stair_s2", Vector2(13.6, -12.8), Vector3(16.4, 4.6, -11.6), 8.0, "Crystals", "They are cold, and they buzz. The seal will not go near them, but he will not go away from them either."],
			["stair_s3", Vector2(-12.6, 5.6), Vector3(-14.6, 3.4, 4.4), 7.5, "The Wall You Learn From", "The bottom row is at the height of a child of six, and it has been traced so often that the letters are round."],
			["stair_s4", Vector2(-2.6, -17.4), Vector3(-2.2, 12.8, -20.6), 11.0, "The Top Step", "From here you can see every light on the coast, and you can see that ours is the smallest, and that it is on."],
			["stair_s5", Vector2(-0.8, 2.6), Vector3(0.0, 1.2, -1.4), 10.5, "The Hall of Lessons", "They all have the same face, but one of them has been given a moustache. It is quite old chalk.", true]],
	},
	"winter": {
		"room": {"name": "Harald's Cabin", "air": [["gust", 0.25, 0.8], ["creak", 0.2, 0.9]], "size": Vector2(5.0, 3.8), "door": {"p": Vector2(1.6, 3.7), "verb": "Go in"}, "exit": Vector2(0.8, 3.2),
			"lamps": [[-2.6, 2.4, -1.0, 7.0], [3.2, 2.4, -1.0, 7.0]], "solid": [[-3.5, -2.8, 1.0], [0.5, -0.7, 0.9], [4.2, 0.2, 1.0]],
			"first": "It is colder inside than out. There is ice on the ceiling, ice on the porridge, and ice right round the big box in the corner, as thick as her arm. The stove is quite empty. On the shelf over it stand nine jars of jam and one gap."},
		"puzzle": {"id": "winter_stove", "k": "bring", "verb": "Put it in the stove", "things": [{"p": Vector2(3.4, 2.2), "model": "th_log", "fits": "log", "room": true}, {"p": Vector2(11.0, 3.9), "model": "th_log", "fits": "log"}, {"p": Vector2(-2.4, 10.0), "model": "th_log", "fits": "log"}],
			"keys": [{"p": Vector2(-3.4, -1.6), "model": "it_none", "key": "log", "many": 3, "reach": 2.2}], "name": "log", "take": "A good dry log. Well, a good log.", "empty": "The stove is cold. It would take three good logs to make any difference in here.",
			"step": ["It catches. It is not much of a fire yet.", "Better. The porridge has begun to drip.", ""], "fire": Vector3(-3.4, 0.8, -2.2), "done": "Now it roars. All round the room there is a sound of dripping, and the ice on the box begins to creak."},
		"box": {"p": Vector2(3.3, -2.4), "model": "it_icebox", "loot": {"brass": 210, "glass": 8}, "locked": "Solid ice, all round. It would want a proper fire in that stove.",
			"text": "The tenth jar of jam. Harald had hidden it from himself. It is wrapped in eleven winters' pay, and the pay is wrapped in a map."},
		"items": [{"t": "salvage", "p": Vector2(-2.2, 1.8)}, {"id": "winter_deep", "t": "note", "p": Vector2(1.9, 0.9), "note": "winter_deep"}],
		"sights": [["winter_s1", Vector2(-0.4, 6.4), Vector3(3.0, 4.0, -0.6), 12.0, "The Red Cabin", "It is the only red thing for a hundred miles. That is what it is for."],
			["winter_s2", Vector2(-3.4, 1.4), Vector3(-5.7, 3.4, -2.2), 8.0, "The Blue Cave", "The ice is blue all the way in. There is a grey seal in there who has not decided about us."],
			["winter_s3", Vector2(10.6, 1.4), Vector3(9.0, 5.0, -0.6), 9.0, "Three Flags", "KEEP OFF. I SEE YOU. WE HAVE JAM. I waved back at the yellow one."],
			["winter_s4", Vector2(-3.4, 6.6), Vector3(-5.0, 3.0, 5.0), 7.0, "A Sledge, Packed", "Tent, rope, stove, tin whistle. Everything you would need to go and ask somebody a question."],
			["winter_s5", Vector2(-1.0, 1.4), Vector3(0.0, 1.2, -1.4), 9.5, "Harald's Cabin", "He has drawn a line on the wall for every day, and on some of the lines he has drawn a hat.", true]],
	},
	"theatre": {
		"room": {"name": "Under the Stage", "air": [["creak", 0.28, 1.0], ["creak", 0.2, 0.7], ["clatter", 0.08, 1.2]], "size": Vector2(5.6, 4.0), "door": {"p": Vector2(1.8, 0.9), "model": "pl_trap", "verb": "Go down", "after": "theatre_trap"}, "exit": Vector2(0.0, 3.4),
			"lamps": [[-3.4, 2.4, -1.4, 7.5], [3.4, 2.4, -1.4, 7.5]], "solid": [[-4.6, 1.0, 0.8], [2.0, 0.9, 0.6]],
			"first": "So this is how it is done. The moon is a dish with a candle in it. The sea is nine planks on a crank. There is a rack of costumes, all crabs, and along the back four big levers with labels in chalk: MOON, WAVES, CURTAIN, THUNDER. A bell board says WAITING FOR ACT THREE. It has been waiting some time."},
		"puzzle": {"id": "theatre_levers", "k": "lever", "verb": "Pull the lever", "want": [false, true, true, false], "start": [true, false, false, true], "on": "Up.", "off": "Down.", "sound": "ratchet", "labels": ["MOON", "WAVES", "CURTAIN", "THUNDER"],
			"keys": [{"p": Vector2(-3.6, -2.3), "model": "pz_lever"}, {"p": Vector2(-1.2, -2.3), "model": "pz_lever"}, {"p": Vector2(1.2, -2.3), "model": "pz_lever"}, {"p": Vector2(3.6, -2.3), "model": "pz_lever"}],
			"done": "Over their heads the planks begin to roll, and the curtain goes up on act three, with nobody there but the seal. He claps."},
		"box": {"p": Vector2(4.3, 1.4), "model": "it_chest", "loot": {"brass": 210, "glass": 8}, "locked": "PROPERTIES, says the lid. DO NOT OPEN UNTIL ACT THREE IS SET.",
			"text": "Three crowns, a rubber fish, a purse of what turns out to be real money, and the map they used in THE TREASURE OF THE SPANISH CAPTAIN. It looks a great deal too good to be only a prop."},
		"items": [{"t": "salvage", "p": Vector2(-2.0, 1.6)}, {"id": "theatre_deep", "t": "note", "p": Vector2(0.4, 0.2), "note": "theatre_deep"}],
		"sights": [["theatre_s1", Vector2(3.0, 2.8), Vector3(0.0, 4.4, -5.4), 13.0, "The Shell", "It was a real one. Whatever lived in it must have been the size of a church, and I hope it moved out on purpose."],
			["theatre_s2", Vector2(-24.4, -3.2), Vector3(-22.8, 4.4, -5.4), 7.0, "Half of the Costumes", "Eleven crabs, one queen, and the back end of a horse. The front end is on the other side of the island. They had words."],
			["theatre_s3", Vector2(5.8, 3.6), Vector3(7.4, 3.6, 1.4), 7.0, "The Green Banner", "TONIGHT, it says, on both sides, so that whichever way the wind blows it is always tonight."],
			["theatre_s4", Vector2(-4.4, 3.8), Vector3(0.0, 2.6, 0.2), 9.5, "The Best Seats", "The front row gets wet in act two. It is cut into the stone, so that nobody can say they were not told."],
			["theatre_s5", Vector2(-1.4, 1.8), Vector3(0.0, 1.3, -1.6), 10.5, "Under the Stage", "It is much more magic when you know how it works.", true]],
	},
	"mangrove": {
		"room": {"name": "Bertram's Hut", "air": [["note_frog", 0.22, 0.84], ["note_frog", 0.16, 1.26], ["creak", 0.16, 1.2]], "size": Vector2(4.9, 3.8), "door": {"p": Vector2(0.0, -1.2), "verb": "Climb up"}, "exit": Vector2(-0.4, 3.2),
			"lamps": [[-3.0, 2.3, -1.2, 7.0], [3.0, 2.3, -1.2, 7.0]], "solid": [[-4.0, 0.4, 0.9], [1.2, 0.4, 0.75], [-2.0, -2.25, 0.4], [0.0, -2.25, 0.4], [2.0, -2.25, 0.4]],
			"first": "Bertram has written down EVERYTHING. It is in books up to the ceiling: MUD, vol. 1 to 40. HERONS I HAVE KNOWN. Along the back stand four big jars with the lids off, and in each jar sits a frog, a different size of frog. They are here because they want to be. They look at her like a choir looking at somebody with a stick."},
		"puzzle": {"id": "mangrove_frogs", "k": "tune", "sound": "note_frog", "order": [0, 1, 3, 1, 2], "pitch": [0.63, 0.84, 1.0, 1.26], "at": Vector2(3.6, -0.9),
			"keys": [{"p": Vector2(-3.0, -2.25), "up": 0.46, "reach": 2.2, "model": "pz_frog", "s": 1.25}, {"p": Vector2(-1.0, -2.25), "up": 0.46, "reach": 2.2, "model": "pz_frog", "s": 1.05}, {"p": Vector2(1.0, -2.25), "up": 0.46, "reach": 2.2, "model": "pz_frog", "s": 0.9}, {"p": Vector2(3.0, -2.25), "up": 0.46, "reach": 2.2, "model": "pz_frog", "s": 0.75}],
			"hear": {"p": Vector2(3.8, 1.3), "model": "pz_pipes", "verb": "Blow the pipes"}, "verb": "Nod to it", "heard": "It is the crocodile's tune. Five notes. All four frogs sit up.", "wrong": "The frogs look at one another. The largest one shuts his eyes.",
			"done": "The frogs go straight through it twice, with a harmony, and bow."},
		"box": {"p": Vector2(-3.4, 1.9), "model": "it_nestbox", "loot": {"brass": 220, "glass": 8}, "locked": "A label says: FROG FUND. NOT TO BE OPENED EXCEPT BY VOTE OF THE FROGS.",
			"text": "The vote is carried. It is mostly pennies, and a good deal of sea glass, and a map that Bertram drew on the Friday he does not remember. It does not look like his writing."},
		"items": [{"t": "salvage", "p": Vector2(2.8, 2.2)}, {"id": "mangrove_deep", "t": "note", "p": Vector2(0.0, 0.8), "note": "mangrove_deep"}],
		"sights": [["mangrove_s1", Vector2(4.2, 1.2), Vector3(1.5, 4.8, -5.0), 13.0, "The Lookout", "It creaks when he turns a page. It has been leaning towards the interesting side for years."],
			["mangrove_s2", Vector2(-21.8, 2.4), Vector3(-24.0, 2.8, 1.4), 9.0, "A Tree on Tiptoe", "You can see all its knees. When you look away, it has not moved. I looked away several times."],
			["mangrove_s3", Vector2(-18.4, 4.0), Vector3(-20.4, 1.0, 6.2), 7.0, "Somebody Else's Boat", "It has roots through it. The tree has not taken it, exactly. It is more that they have grown fond of each other."],
			["mangrove_s4", Vector2(-3.6, -15.2), Vector3(0.6, 1.2, -15.6), 9.0, "The Long Boards", "Bertram built these so as to keep his feet dry. He has fallen off them forty-three times. It is written down."],
			["mangrove_s5", Vector2(-1.4, 1.8), Vector3(0.2, 1.2, -1.4), 9.5, "Bertram's Hut", "I asked if I was in the book. I am. WEDNESDAY, it says. A GIRL. GOOD BOOTS.", true]],
	},
	"bones": {
		"room": {"name": "The Long Room", "air": [["creak", 0.16, 1.0], ["whalesong", 0.07, 1.0]], "size": Vector2(5.8, 4.2), "door": {"p": Vector2(7.6, -0.4), "verb": "Go in"}, "exit": Vector2(0.0, 3.6),
			"lamps": [[-3.8, 2.6, -1.4, 7.5], [0.0, 2.8, -1.6, 7.5], [3.8, 2.6, -1.4, 7.5]], "solid": [[-1.8, 0.3, 0.75], [2.6, 0.2, 0.75]],
			"first": "Glass cases, polished boards, and a smell of camphor. There has been a storm in here, or a cat. Three of the best things in the house have come off their stands and rolled into corners. The stands still have their labels. Miss Quill's labels do not tell you what a thing is. She thinks you ought to be able to work it out."},
		"puzzle": {"id": "bones_stands", "k": "bring", "verb": "Put it on the stand", "things": [{"p": Vector2(-4.7, 1.9), "model": "th_tooth", "fits": "tooth", "room": true}, {"p": Vector2(4.8, 1.4), "model": "th_horn", "fits": "horn", "room": true}, {"p": Vector2(0.4, 1.7), "model": "it_earbone", "fits": "ear", "room": true}],
			"keys": [{"p": Vector2(-3.6, -2.2), "model": "so_plinth", "key": "ear", "label": "The label says: SHE COULD HEAR A SHIP SIGH IN THE NEXT OCEAN."}, {"p": Vector2(0.0, -2.4), "model": "so_plinth", "key": "horn", "label": "The label says: SAILORS SOLD THESE TO KINGS. IT WAS NEVER ANYWHERE NEAR A HORSE."}, {"p": Vector2(3.6, -2.2), "model": "so_plinth", "key": "tooth", "label": "The label says: LEFT IN A ROWING BOAT. THE BOAT DID NOT BELONG TO THE OWNER."}],
			"name": "exhibit", "take": "It is heavier than it looks, and very smooth. There is a number on it, but not on any of the stands.", "bad": "It sits there quite well. But she reads the label again, and it is not about this.", "empty": "", "step": ["That is the one. It fits its own mark in the velvet.", "And that one. The room is starting to look like itself.", ""],
			"done": "Everything is back where it lives. Somewhere in the house, very faintly, somebody claps once."},
		"box": {"p": Vector2(4.8, -0.4), "model": "it_chest", "loot": {"brass": 230, "glass": 9}, "locked": "DONATIONS. PLEASE LEAVE THE ROOM AS YOU WOULD WISH TO FIND IT. The lid agrees with the label.",
			"text": "There is a good deal in it, and a note that says it is for whoever tidies up. Round the money is a map. The cross is in red ink and beside it is written: I NEVER HAD THE TIME. O.Q."},
		"items": [{"t": "salvage", "p": Vector2(-3.4, 0.9)}, {"id": "bones_deep", "t": "note", "p": Vector2(-0.6, 0.6), "note": "bones_deep"}],
		"sights": [["bones_s1", Vector2(-2.4, 3.2), Vector3(-6.6, 4.4, -0.4), 13.0, "Margaret", "I lay down in the middle of her and looked up. It is like being in church, but friendlier."],
			["bones_s2", Vector2(2.8, 2.6), Vector3(6.0, 5.0, -4.2), 13.0, "The Whale House", "There is a gold whale over the door. It is smiling. Miss Quill says that is not scientific, but that she asked for it specially."],
			["bones_s3", Vector2(23.6, -5.6), Vector3(22.6, 4.6, -8.0), 7.0, "Things That Used to Be Alive", "A row of stones with somebody in each of them. One of them was a sort of snail. It was in the middle of a turn."],
			["bones_s4", Vector2(-22.4, -3.4), Vector3(-24.6, 4.2, -4.4), 6.0, "One Bone from a Back", "You could use it as a table. Somebody has. There are crumbs."],
			["bones_s5", Vector2(-1.2, 2.4), Vector3(0.0, 1.3, -1.6), 11.0, "The Long Room", "I found the case with the six-year-old's shoes in it. They are still wet, she says. They are not. But they look it.", true]],
	},
	"moonwell": {
		"puzzle": {"id": "moon_dials", "k": "face", "drum": true, "turns": 4, "want": [[0, 1, 2, 3]], "start": [2, 0, 3, 1], "verb": "Turn the moon", "sound": "ratchet", "names": ["new", "a crescent", "half", "full"], "show": "This one is %s now.",
			"keys": [{"p": Vector2(-3.6, 0.5), "model": "pz_moonwheel"}, {"p": Vector2(-3.0, 1.8), "model": "pz_moonwheel"}, {"p": Vector2(-1.9, 2.8), "model": "pz_moonwheel"}, {"p": Vector2(-0.5, 3.3), "model": "pz_moonwheel"}],
			"done": "The four little moons come round to their proper places, and the shelf behind the book slides back."},
		"box": {"p": Vector2(3.4, 2.4), "model": "it_coffer", "loot": {"brass": 240, "glass": 10}, "locked": "Round the lid run four moons, in order. The four on the stands are in no order at all. It says how they go on the fountain upstairs.",
			"text": "Nineteen years of bets with the moon, all of which he won, and all of which he saved. At the bottom lies a map of a place with a crane on it."},
		"items": [{"id": "moon_deep", "t": "note", "p": Vector2(0.9, 1.0), "note": "moon_deep"}],
		"sights": [["moon_s1", Vector2(3.6, -3.4), Vector3(0.0, 8.4, -8.6), 11.0, "The Sky, in Brass", "Everything in it is in the right place, he says, except us. He has us a little to the left."],
			["moon_s2", Vector2(-4.4, 6.8), Vector3(-6.8, 4.0, 5.0), 8.0, "A Pillar with Nothing on It", "There were six moons in the garden and they only needed five pillars. This is the other one."],
			["moon_s3", Vector2(22.2, 2.6), Vector3(24.0, 4.2, 1.4), 6.0, "A Bone, Far from Home", "It has walked here from the Whale House, I think. Miss Quill says things do."],
			["moon_s4", Vector2(-3.6, 12.6), Vector3(-4.6, 1.7, 10.0), 6.5, "Moonflowers", "They only open when nobody is looking. I drew them with my eyes shut and then checked."],
			["moon_s5", Vector2(0.6, 2.6), Vector3(-0.4, 1.2, -0.8), 10.0, "The Library Under the Well", "The tallest books are at the bottom, because he is not. There is a ladder, but it is full of cat.", true]],
	},
	"pear": {
		"room": {"name": "The Root Cellar", "air": [["creak", 0.18, 0.7], ["drip", 0.25, 0.9]], "size": Vector2(4.9, 4.0), "door": {"p": Vector2(-3.2, 5.0), "verb": "Go in under the roots", "after": "pear_cave"}, "exit": Vector2(-0.8, 3.4),
			"lamps": [[-3.0, 2.2, -1.4, 7.0], [3.0, 2.2, -1.2, 7.0]], "solid": [[-4.2, -2.2, 0.8], [4.4, 0.9, 0.5]],
			"first": "The roots come down all round like curtains, and Ilse has put shelves between them. Plum, says a jar. Plum. Plum. Pear, for a change. In the middle hangs a pair of scales as tall as she is, with an iron pear in one pan, and the empty pan high up in the air. Four sacks lie about. Each has a number chalked on it, and so has the iron pear. It says 7."},
		"puzzle": {"id": "pear_scales", "k": "weigh", "verb": "Put it in the pan", "off": "Take the last one out", "want": 7, "things": [{"p": Vector2(-3.4, 1.3), "model": "th_sack", "s": 0.80, "w": 2, "room": true}, {"p": Vector2(-3.0, -1.2), "model": "th_sack", "s": 0.90, "w": 3, "room": true}, {"p": Vector2(3.5, 2.2), "model": "th_sack", "s": 1.0, "w": 4, "room": true}, {"p": Vector2(2.0, 1.4), "model": "th_sack", "s": 1.18, "w": 6, "room": true}],
			"keys": [{"p": Vector2(0.4, -1.9), "model": "pz_scales", "reach": 2.2}], "name": "sack", "take": "There is a %d chalked on this one.", "empty": "The iron pear is winning. It has a 7 on it.", "light": "That makes %d. The iron pear is still heavier.", "heavy": "That makes %d. Now it is too much.",
			"done": "Seven. The two pans come level and hang there without a tremble, and at the back a shelf of plum jam swings open."},
		"box": {"p": Vector2(3.5, -1.9), "model": "it_nestbox", "loot": {"brass": 230, "glass": 9}, "locked": "It is behind the jam, on a bar, and the bar goes to the scales. It wants them level.",
			"text": "Thirty years of pear money, kept by somebody who never could think what to spend it on. There is a drawing of the serpent by a very small child, and on the back of the drawing is a map."},
		"items": [{"t": "salvage", "p": Vector2(-1.8, 2.0)}, {"id": "pear_deep", "t": "note", "p": Vector2(0.4, 0.6), "note": "pear_deep"}],
		"sights": [["pear_s1", Vector2(4.6, 1.6), Vector3(0.0, 7.4, -4.4), 15.0, "The Pear Tree", "I tried to draw every pear. I got as far as sixty and one fell off."],
			["pear_s2", Vector2(5.6, -2.2), Vector3(2.4, 5.4, -3.6), 7.0, "The Swing", "It goes out over the edge. You are supposed to shut your eyes. The seal went twice."],
			["pear_s3", Vector2(-1.8, 7.0), Vector3(-4.4, 2.6, 3.9), 7.0, "The Door in the Roots", "It has a doorbell. It is a pear on a string."],
			["pear_s4", Vector2(22.0, 3.6), Vector3(23.4, 3.1, 2.4), 3.6, "Poppies", "They are for the ones who were not brought home. There is one for each, and somebody waters them."],
			["pear_s5", Vector2(-1.4, 1.4), Vector3(0.2, 1.3, -1.6), 9.5, "The Root Cellar", "Plum, plum, plum, pear, plum. She says she likes plums. I do not think anybody likes plums that much.", true]],
	},
	"abbey": {
		"room": {"name": "The Crypt", "air": [["drip", 0.2, 0.8], ["gust", 0.08, 0.6]], "size": Vector2(5.6, 4.2), "door": {"p": Vector2(-5.0, -0.6), "verb": "Go down"}, "exit": Vector2(0.0, 3.6),
			"lamps": [[-4.0, 2.4, 0.6, 6.0], [4.0, 2.4, 0.6, 6.0]], "solid": [[-3.0, 0.6, 0.45], [3.0, 0.6, 0.45], [0.0, -3.4, 1.0]],
			"first": "It is warm down here, and dry, and very quiet. The wind that took the roof never found the stairs. Four tall candles stand before a little window with nothing behind it but rock, and yet it is the same window as the great one upstairs, piece for piece, in green, and blue, and yellow, and red."},
		"steps": {"p": Vector3(-5.0, 0, -1.8), "yaw": 0.0},
		"puzzle": {"id": "abbey_candles", "k": "tune", "sound": "note_chime", "order": [1, 3, 0, 2], "pitch": [0.75, 0.945, 1.125, 1.26], "lit": true, "at": Vector2(4.6, 1.6),
			"keys": [{"p": Vector2(-3.3, -2.3), "model": "pz_candle_green", "name": "The green one burns."}, {"p": Vector2(-1.2, -2.0), "model": "pz_candle_blue", "name": "The blue one burns."}, {"p": Vector2(1.2, -2.0), "model": "pz_candle_yellow", "name": "The yellow one burns."}, {"p": Vector2(3.3, -2.3), "model": "pz_candle_red", "name": "The red one burns."}],
			"verb": "Light", "wrong": "They all go out together, quite gently. There must be a right order. A glazier would know it.",
			"done": "Blue, and red, and green, and yellow. The window with nothing behind it fills up with morning."},
		"box": {"p": Vector2(4.6, 1.6), "model": "it_coffer", "loot": {"brass": 240, "glass": 11}, "locked": "FOR THE WINDOW FUND. IT OPENS WITH THE WINDOW. There is a small one down here, and it is dark.",
			"text": "They were saving up for a second window. There was going to be a whale in it. The drawing is here, and the money, and a map that one of the monks had been using as a bookmark."},
		"items": [{"t": "salvage", "p": Vector2(-4.4, 1.8)}, {"id": "abbey_deep", "t": "note", "p": Vector2(0.6, 1.0), "note": "abbey_deep"}],
		"sights": [["abbey_s1", Vector2(-1.8, -4.4), Vector3(0.0, 6.8, -9.6), 13.0, "The Round Window", "I waited for morning to come through it. The Keeper says that is the whole of the religion."],
			["abbey_s2", Vector2(2.0, 0.6), Vector3(-0.7, 2.4, -1.4), 9.0, "The Star on the Floor", "If you stand in the very middle and whisper, somebody whispers. It is you, but from the other end."],
			["abbey_s3", Vector2(23.8, -5.4), Vector3(22.6, 4.8, -7.4), 8.0, "Three Arches and a Bit", "This was where they walked up and down when they were cross. The stones are quite worn. They must have been cross a good deal."],
			["abbey_s4", Vector2(-1.4, 5.2), Vector3(-5.4, 4.0, 6.4), 9.0, "Ivy", "It has got in at every window and gone right up to the top, and now it does not know what to do."],
			["abbey_s5", Vector2(-1.2, 2.2), Vector3(0.0, 1.4, -1.8), 10.5, "The Crypt", "There is a stone seat with a cushion on it. The cushion is new. Nobody will tell me who.", true]],
	},
	"yard": {
		"room": {"name": "Finch's Workshop", "air": [["clatter", 0.12, 0.9], ["creak", 0.24, 0.8]], "size": Vector2(5.6, 3.8), "door": {"p": Vector2(-8.6, 0.2), "verb": "Climb into the hull"}, "exit": Vector2(0.0, 3.2),
			"lamps": [[-3.6, 2.4, -1.0, 7.5], [3.6, 2.4, -1.0, 7.5]], "solid": [[-2.7, 1.5, 0.7]],
			"first": "The front half of a ship makes a very good shed. There are eleven hundred boxes in here and every one has a label. SPOONS, SMALL. SPOONS, BENT. LEFT BOOTS. In the middle of the floor is a square hole with a chain going down it, and round the walls are four winches. One of the labels says: BEST BOX. KEEP AT BOTTOM OF HOLE."},
		"puzzle": {"id": "yard_winches", "k": "pump", "verb": "Wind", "doing": "Winding", "dur": 2.0, "lift": 1.5, "keys": [{"p": Vector2(-4.4, -1.5), "model": "pz_winch"}, {"p": Vector2(-1.7, -2.4), "model": "pz_winch"}, {"p": Vector2(1.7, -2.4), "model": "pz_winch"}, {"p": Vector2(4.4, -1.5), "model": "pz_winch"}],
			"step": ["The chain goes tight. Something down there bumps.", "It is coming. It is heavy.", "Nearly. She can see the lid.", ""], "done": "Up it comes, turning slowly, and the seal pushes the trap shut under it with his nose."},
		"box": {"p": Vector2(0.0, -0.2), "model": "it_chest", "loot": {"brass": 260, "glass": 11}, "locked": "It is at the bottom of the hole. That is what the four winches are for.",
			"text": "BEST BOX. It is full of the things people never came back for: a wedding ring, a glass eye, a very small trumpet. He has written on it: IF NOBODY COMES IN TEN YEARS GIVE IT TO SOMEBODY NICE. There is a map as well. It says ABBEY on it, underlined."},
		"items": [{"t": "salvage", "p": Vector2(3.2, 1.6)}, {"id": "yard_deep", "t": "note", "p": Vector2(-4.6, 0.8), "note": "yard_deep"}],
		"sights": [["yard_s1", Vector2(-7.6, 2.6), Vector3(-11.4, 4.6, -3.0), 11.0, "Half a Ship", "She was called the Wilful Jane. The other half is at Pell Bar. They write to each other."],
			["yard_s2", Vector2(2.4, -0.6), Vector3(5.0, 5.0, -4.4), 10.0, "The Crane", "Finch talks to it. It is called Mother. He says it is only a joke, but he said it very quietly."],
			["yard_s3", Vector2(-3.4, 4.8), Vector3(-6.0, 3.0, 3.2), 7.0, "Bins", "COGS. COGS THAT MIGHT DO. COGS THAT WILL NOT DO BUT ARE PRETTY."],
			["yard_s4", Vector2(5.8, 4.8), Vector3(7.6, 3.2, 3.0), 7.0, "A Great Many Anchors", "Every one of these is a ship that decided not to stop. I like that better than the other way of looking at it."],
			["yard_s5", Vector2(-1.2, 1.6), Vector3(0.0, 1.3, -1.4), 10.5, "Finch's Workshop", "There is a box with my name on it. It has got one mitten in it. I lost that mitten when I was four.", true]],
	},
}

# ---------- the maps: which island each one is found on, where it leads, and what is under the cross ----------
# what: the thing; does: what it is good for, in the words of the Journal; kit is looked up with Places.kit(), light is added once, loot goes in the bag
const TREASURE := {
	"reef": {"isle": "wreck", "p": Vector2(2.8, 4.6), "clue": "Half way up the ladder of sand, between the beach and the bones.", "what": "The Boatswain's Boots", "kit": "boots", "does": "She walks a fifth faster ashore.",
		"text": "A tin trunk, and in the trunk a pair of boots, greased, stuffed with newspaper and hardly worn. BOATSWAIN, it says inside. She puts on both pairs of socks. They fit."},
	"wreck": {"isle": "gulls", "p": Vector2(-6.4, 3.2), "clue": "Where the birds walk about, on the side with the long stair.", "what": "A Tin Whistle", "kit": "whistle", "does": "The seal swims out and back in half the time, and looks harder.",
		"text": "It is a tin whistle on a string, wrapped in oilcloth. She blows it. Nothing. Then the seal, who had been asleep, is suddenly standing on her foot. It is not a whistle for people."},
	"gulls": {"isle": "reef", "p": Vector2(-12.4, -3.0), "clue": "High up, behind the big smile.", "what": "The Reef People's Spade", "kit": "spade", "does": "Digging takes half as long, and it never comes up with only shells.",
		"text": "The thing she was digging for turns out to be a spade. She sits and laughs for some time. It is made of green bronze and it goes into the ground as if the ground had been expecting it."},
	"garden": {"isle": "drowned", "p": Vector2(4.8, -12.4), "clue": "Behind the tower, where it could not see you from the sea.", "what": "The Keeper's Flask", "kit": "flask", "does": "The lantern burns its oil much more slowly.",
		"text": "A flask of the good oil, with his initials on it, buried where he could get at it if the lamp room was ever taken. He never had to be ashamed of being careful. She fills her lantern, and it burns white."},
	"drowned": {"isle": "garden", "p": Vector2(0.4, 10.4), "clue": "On the sand, before you go in at the door.", "what": "The Lady's Other Earring", "light": 3, "does": "3 more Light, for good.",
		"text": "A drop of clear glass the size of a hen's egg, with a brass hook. The stone lady has one like it in her left ear. The girl holds it up beside our own lamp at home, and there is a little more of everything."},
	"heron": {"isle": "cove", "p": Vector2(-20.2, 4.6), "clue": "On the hill over their boats, under the noses of the lot of them.", "what": "A Very Good Hat", "kit": "hat", "does": "Nothing that bumps into her ashore can knock brass out of the bag any more.",
		"text": "It is the hat of the man who took Osk's third lamp. It is a very good hat. It comes down over her ears, and there is a pocket in the lining just the size of a purse."},
	"cove": {"isle": "heron", "p": Vector2(17.4, -0.8), "clue": "Up where the wall has no house. Dig where you can see both lights.", "what": "Osk's Rainy Day", "loot": {"brass": 260, "glass": 10}, "does": "260 brass and 10 sea glass.",
		"text": "FOR A RAINY DAY, it says on the tin, and it is so heavy that she has to dig round it. It has rained on this island every day for thirty years. He must have forgotten where he put it."},
	"kites": {"isle": "stormhead", "p": Vector2(15.4, -1.8), "clue": "Not by the tower. On the point, where the bell is, and a bit this side of it.", "what": "K.'s Pocket Sundial", "kit": "sundial", "does": "Boat trips last forty seconds longer.",
		"text": "A brass sundial the size of a biscuit, with K. on the lid. On the back it says: SO YOU ARE NEVER LATE. - C. She carries it home in her sock and does not say where she found it for two whole days."},
	"stormhead": {"isle": "kites", "p": Vector2(-5.2, -14.2), "clue": "Behind the mill, on the top of everything.", "what": "Aunt Pell's Satchel", "kit": "satchel", "does": "A third more brass from everything she searches.",
		"text": "It is the bag Aunt Pell took everywhere, made of a sail, with eleven pockets. In the last pocket there is a boiled sweet. The girl is fairly sure about how old it is. She eats it anyway."},
	"town": {"isle": "stair", "p": Vector2(-5.4, 0.8), "clue": "First floor. Sit with your back to the drop and look at the first marker.", "what": "The Pupil's Prize", "light": 4, "does": "4 more Light, for good.",
		"text": "A small brass lamp with a ribbon on it. FOR THE STUBBORN ONE, says the label. Nobody ever came up to collect it, because by then he had already gone to his rock. She takes it home and gives it to him."},
	"stair": {"isle": "town", "p": Vector2(-7.0, 4.6), "clue": "In the square, nine steps from the statue towards the school.", "what": "Tom's Marbles", "loot": {"brass": 60, "glass": 34}, "does": "34 pieces of sea glass.",
		"text": "A sock full of marbles. TOM. HANDS OFF ILSE. She counts them. There are thirty-four, and every one of them has a little light in it still."},
	"winter": {"isle": "theatre", "p": Vector2(9.4, -6.2), "clue": "Round the back, stage left, where the audience never goes.", "what": "Mr Pym's Opera Glasses", "kit": "glasses", "does": "Everything worth picking up on an island shows from far off.",
		"text": "Mother of pearl, with one cracked lens. If you look through them the wrong way round everything is a very long way off, which is what he liked. If you look the right way, everything that anybody ever dropped has a little gold edge."},
	"theatre": {"isle": "mangrove", "p": Vector2(-14.6, -14.6), "clue": "At the far end of the long boards, on the left hand.", "what": "Bertram's Friday", "light": 4, "does": "4 more Light, for good.",
		"text": "It is a page out of a notebook. FRIDAY. I have been looking at that light all night and I have worked out what is wrong with it. Nobody is looking after it. I am going to bury this so that I cannot be made to forget it. Wrapped in the page is the lens of his telescope."},
	"mangrove": {"isle": "bones", "p": Vector2(-9.2, -16.8), "clue": "On the top lawn, in the corner with the tree.", "what": "Miss Quill's Lucky Penny", "kit": "penny", "does": "Now and then a piece of sea glass turns out to be two.",
		"text": "A penny with a hole through it. She was holding it when she fell in the sea at the age of six, and she was still holding it when they got her out. The hole is just the size of a shark's tooth."},
	"bones": {"isle": "winter", "p": Vector2(16.6, 0.4), "clue": "Over the ice bridge, on the flat place this side of the seal's hole.", "what": "Jam for the Seal", "kit": "jam", "does": "The seal carries more: a tenth more brass from every trip.",
		"text": "A crock of jam as big as a bucket. FOR THE SEAL, it says. THE GREY ONE IS TO SHARE. They have a spoon each. When it is gone the seal picks up the whole bag in his mouth and looks at her, as if to say: well?"},
	"pear": {"isle": "moonwell", "p": Vector2(-4.4, -12.8), "clue": "Behind the well, in the dark of the moon.", "what": "The Spare Moon", "kit": "moon", "does": "The raised lantern reaches half as far again.",
		"text": "It is a moon, about as big as a plate, made of something like milk. He made two in case. She hangs it behind her lantern, and the light goes out twice as far, and is a little blue at the edges."},
	"moonwell": {"isle": "yard", "p": Vector2(-1.8, -18.2), "clue": "Past the crane, up the steps, and as far back as you can go.", "what": "Finch's Front Teeth", "loot": {"brass": 520, "glass": 6}, "does": "520 brass. He gave them back.",
		"text": "A small box, very carefully wrapped. It is two gold teeth. He is so pleased to have them back that he opens drawer after drawer and fills up her bag, whistling, which he has not been able to do for some time."},
	"yard": {"isle": "abbey", "p": Vector2(10.8, -0.8), "clue": "Outside the wall, on the sunny side, where the bell came down.", "what": "The Littlest Bell", "light": 5, "does": "5 more Light, for good.",
		"text": "All the bells of the abbey went in one night, except this, which was the one for dinner. It fell in the long grass. She hangs it under our lamp room, and whenever it rings the flame stands up straight."},
	"abbey": {"isle": "pear", "p": Vector2(-22.4, -3.6), "clue": "Not under the tree. Across the bridge, on the evening side.", "what": "The First Pear", "light": 6, "does": "6 more Light, for good.",
		"text": "It is a pear of solid light, or that is what it looks like. It is only amber, with a pear pip in it, and the pip is older than the tree. They keep it in the lamp room. The Keeper says he can read by it."},
}

const NOTES := {
	"reef_deep": {"title": "Scratched by the Cave Mouth", "text": "FOUR NOTES. THE BIG ONE, THE SMALL ONE, THE MIDDLE ONE, AND THE SMALL ONE AGAIN. IF YOU HAVE FORGOTTEN, ASK THE CONCH. IT NEVER STOPS. - M."},
	"wreck_deep": {"title": "A List on a Beam", "text": "PUMPS. Mon: Jory. Tue: Jory. Wed: Jory (for singing). Thu: everybody. And very small at the bottom, not in the same hand: Please may I have a go. - Jem, cabin."},
	"gulls_deep": {"title": "A Page of the Bird Book", "text": "Gull No. 7 has laid again. She cannot count above three, but she can count to three very well. Do not try to take one and put a stone there instead. I tried it. I still have the mark. - K."},
	"garden_deep": {"title": "Cut Round the Basin", "text": "WHEN THEY LOOK AT ONE ANOTHER THEY REMEMBER WHAT THEY ARE FOR. Between the letters somebody has cut a very small whale, for no reason."},
	"drowned_deep": {"title": "The Store Book", "text": "Grating sticks. It wants two. I have asked for a mate for eleven years and what I have is a sack of coal called Mister Harding, who stands on the left. He is no conversation, but he has never once been late."},
	"heron_deep": {"title": "Osk's Note to Himself", "text": "Wheels. Big one on the LEFT. Little one in the MIDDLE. Other one on the RIGHT. Then underneath: do NOT cut bread on it. Then underneath: it is a very good size for bread."},
	"cove_deep": {"title": "A Rhyme on a Barrel Lid", "text": "First comes what we carry in our hand. Next comes what we drop to stay at land. Last comes what we leave when we are through. Turn them right, or Captain turns on you."},
	"kites_deep": {"title": "Rook, Aged Nine", "text": "I am trying to teach the wind a tune. It is not very bright but it is keen. It gets the first bit and then it goes out to look at something."},
	"storm_deep": {"title": "On the Cellar Wall, in Chalk", "text": "TANK 1: sea got in. TANK 2: good. TANK 3: K.'s, dry. TANK 4: good. Keep the bad ones SHUT or it all goes to soup. And lower down, wild and slanting: there is some left. there was some left. I never came down to look."},
	"town_deep": {"title": "The Register", "text": "Anna, here. Bo, here. Ilse, here. Jon, a cold. Mari, here. Pieter, here. Tom, here, but only just. The page for the next day has been ruled, with a ruler, very straight. There is nothing on it."},
	"stair_deep": {"title": "The Lesson Nobody Finished", "text": "Look at the one beside you. Hold it out to him. That is all. If every one of you does that, there is not a dark place left. If one of you looks at the floor"},
	"winter_deep": {"title": "Harald's Rules for the Stove", "text": "One log is a smell. Two logs is a fire. Three logs is a home. I have chopped forty, and the wind has had thirty-seven. The others are where I dropped them."},
	"theatre_deep": {"title": "Act Three, as Mr Pym Likes It", "text": "Moon DOWN. Waves UP. Curtain UP. No thunder. I repeat, NO THUNDER. He says it is not in the play. He is frightened of it, poor love, so we say it is not in the play."},
	"mangrove_deep": {"title": "Frogs, vol. 9", "text": "They come in when it rains and they do not go out when it stops. I number them from the left. No. 1 is a bass. He begins everything. If you want them to do it, you must play them the tune first. They are not mind readers. (See Newts, vol. 2.)"},
	"bones_deep": {"title": "To the New Girl, on Labels", "text": "Never write what a thing is. Write what it was like to be there. They will look at it twice as long, and they will be right about it for ever after. - O.Q."},
	"moon_deep": {"title": "Inside the Cover of an Almanac", "text": "People ask me why the moon goes. She does not go. She turns her back for a day or two, like anybody. If you find my little moons out of order, please put them right. I cannot sleep when they are wrong."},
	"pear_deep": {"title": "Ilse's Sum", "text": "7 = 7. That is all I want. Is it so much to ask? The two is no good to anybody. The six is a bully. Try the ones in between."},
	"abbey_deep": {"title": "A Bookmark", "text": "Brother Anselm says that the small window was made from the pieces that were left over, by the same man, in the evenings, for himself. He used to light it in the order that he was never paid in."},
	"yard_deep": {"title": "A Label with No Box", "text": "THINGS I AM NOT SELLING. The list is very long. Near the end it says: the sound the chain makes. The smell in here when it rains. The box at the bottom. This label."},
}

# ---------- the drawings ----------
# what the sketchbook brings when so many are in it
const PRIZES := [
	{"n": 8, "loot": {"brass": 50, "glass": 2}, "text": "Old Wen has asked for a copy of the one with the crab. She paid for it, too."},
	{"n": 20, "light": 3, "text": "The Keeper has pinned one up in the lamp room, where he can see it while he works. 3 more Light, for good."},
	{"n": 35, "kit": "third", "text": "She knows the coast so well by now that the boat gets there almost by itself. There is time for a third trip every day."},
	{"n": 55, "light": 4, "text": "They have run out of wall in the kitchen and started on the stairs. 4 more Light, for good."},
	{"n": 75, "loot": {"brass": 500, "glass": 30}, "text": "A printer on the mainland has written to ask if it is a book. She has written back to say not yet, but he sent the money anyway."},
	{"n": 95, "light": 6, "text": "Every rock on this coast, drawn by hand, by somebody who was there. The Keeper has read it from end to end. He says there is only one thing missing, and he has drawn her in, in the last corner, with the seal. 6 more Light, for good."},
]

static var _made := {}

# the level as it is played
static func def(lid: String) -> Dictionary:
	if _made.has(lid):
		return _made[lid]
	var d: Dictionary = (Levels.DEFS[lid] as Dictionary).duplicate()
	_made[lid] = d
	if not WHAT.has(lid):
		return d
	var w: Dictionary = WHAT[lid]
	var items: Array = (d.items as Array).duplicate()
	var props: Array = (d.get("props", []) as Array).duplicate()
	var blocks: Array = (d.get("blocks", []) as Array).duplicate()
	if w.has("room"):
		var r: Dictionary = w.room
		var size: Vector2 = r.size
		var rect: Rect2 = d.rect
		d["view"] = rect
		d["rect"] = Rect2(rect.position, Vector2(ROOM.x + 12.0 - rect.position.x, rect.size.y))
		d["ground"] = (d.ground as Array) + [{"t": "rock", "c": ROOM, "r": Vector2(9.0, 9.0), "h": FLOOR, "seed": 178, "flat": 0.0}]
		d["room_lamps"] = (r.lamps as Array).map(func(l): return [ROOM.x + l[0], FLOOR + l[1], ROOM.y + l[2], l[3]] + (l.slice(4)))
		# the walls: a ring of posts just outside the floor
		var x := -size.x
		while x <= size.x + 0.01:
			blocks.append([ROOM.x + x, ROOM.y - size.y - 0.1, 0.55])
			blocks.append([ROOM.x + x, ROOM.y + size.y + 0.1, 0.55])
			x += 0.7
		var z := -size.y
		while z <= size.y + 0.01:
			blocks.append([ROOM.x - size.x - 0.1, ROOM.y + z, 0.55])
			blocks.append([ROOM.x + size.x + 0.1, ROOM.y + z, 0.55])
			z += 0.7
		for b in r.solid:
			blocks.append([ROOM.x + b[0], ROOM.y + b[1], b[2]])
		var out: Dictionary = r.door
		var inside: Vector2 = ROOM + (r.exit as Vector2)
		var door := {"t": "door", "p": out.p, "to": inside + Vector2(0, -0.9), "verb": out.verb, "into": true, "model": out.get("model", "it_none"), "way": true, "first": str(r.first), "place": str(r.name)}
		if out.has("after"):
			door["after"] = out.after
		items.append(door)
		items.append({"t": "door", "p": inside, "to": (out.p as Vector2) + Vector2(0, 0.7), "verb": "Go out", "into": false, "room": true, "model": "it_none", "way": true})
		props.append({"model": "room_" + lid, "p": Vector3(ROOM.x, FLOOR, ROOM.y), "free": true, "whole": true, "room": true})
	# where the camera may look: the whole room is always in the picture
	d["room"] = Rect2(ROOM + Vector2(-1.5, -2.7), Vector2(3.0, 2.6))
	for k in ["cave", "steps", "mouth"]:
		if w.has(k):
			var e: Dictionary = w[k]
			props.append({"model": "pl_" + k, "p": e.p, "yaw": e.yaw, "free": true, "whole": true, "ground": true})
			blocks.append([e.p.x, e.p.z, 0.95 if k != "mouth" else 0.4])
	var in_there := func(it: Dictionary) -> Dictionary:
		var q := it.duplicate()
		q["p"] = ROOM + (q.p as Vector2)
		q["room"] = true
		return q
	for it in w.get("items", []):
		items.append(in_there.call(it))
	for q in w.get("props", []):
		var c: Dictionary = q.duplicate()
		c["p"] = Vector3(ROOM.x + q.p.x, FLOOR + float(q.get("y", 0.0)), ROOM.y + q.p.y)
		c["free"] = true
		c["room"] = true
		props.append(c)
		blocks.append([c.p.x, c.p.z, 0.4])
	var bx: Dictionary = in_there.call(w.box)
	bx["id"] = lid + "_hid"
	bx["t"] = "chest"
	bx["map"] = lid
	bx["needs_solved"] = str(w.puzzle.id)
	bx["open_text"] = bx.text
	items.append(bx)
	for s in w.sights:
		var room: bool = s.size() > 6
		items.append({"id": s[0], "t": "sight", "p": (ROOM if room else Vector2.ZERO) + (s[1] as Vector2), "look": (s[2] as Vector3) + (Vector3(ROOM.x, FLOOR, ROOM.y) if room else Vector3.ZERO), "far": s[3], "title": s[4], "text": s[5], "room": room, "model": "it_none"})
	for src in TREASURE:
		if TREASURE[src].isle == lid:
			items.append({"id": "x_" + src, "t": "xmark", "p": TREASURE[src].p, "from": src, "model": "it_xmark", "verb": "Dig here"})
	# what the puzzle is made of is in the way, too
	for k in w.puzzle["keys"] + ([w.puzzle.hear] if w.puzzle.has("hear") else []):
		if str(k.model) != "it_none" and w.puzzle.k != "post":
			blocks.append([ROOM.x + k.p.x, ROOM.y + k.p.y, float(k.get("fat", {"face": 0.5, "pump": 0.42, "weigh": 0.55, "lever": 0.32}.get(str(w.puzzle.k), 0.36)))])
	d["items"] = items
	d["props"] = props
	d["blocks"] = blocks
	d["puzzle"] = w.puzzle
	return d

static func note(nid: String) -> Dictionary:
	return Levels.NOTES[nid] if Levels.NOTES.has(nid) else NOTES[nid]

static func done_on(lid: String) -> Array:
	return G.state.get("levels", {}).get(lid, {}).get("done", [])

# ---------- maps and what they lead to ----------
static func has_map(src: String) -> bool:
	return src + "_hid" in done_on(src)

static func dug(src: String) -> bool:
	return "x_" + src in done_on(str(TREASURE[src].isle))

static func maps() -> Array:
	return Levels.LIST.filter(func(l): return TREASURE.has(l) and has_map(l))

# what she carries ashore
static func kit(what: String) -> bool:
	for src in TREASURE:
		if TREASURE[src].get("kit", "") == what:
			return dug(src)
	for p in PRIZES:
		if p.get("kit", "") == what:
			return drawn() >= int(p.n)
	return false

# ---------- the sketchbook ----------
static func sights(lid: String) -> Array:
	return WHAT[lid].sights if WHAT.has(lid) else []

static func has_drawn(lid: String, sid: String) -> bool:
	return sid in done_on(lid)

static func drawn() -> int:
	var n := 0
	for lid in WHAT:
		var done := done_on(lid)
		if done.is_empty():
			continue
		for s in WHAT[lid].sights:
			if s[0] in done:
				n += 1
	return n

static func all_sights() -> int:
	var n := 0
	for lid in WHAT:
		n += (WHAT[lid].sights as Array).size()
	return n

static func sketch(sid: String) -> Texture2D:
	return Art.sketch(sid)

# more Light, once and for good
static func brighten(n: int) -> void:
	G.state.light_max = int(G.state.light_max) + n
	G.state.light = int(G.state.light) + n
	G.changed.emit()
