class_name Nights
extends RefCounted
# Every night of the game, designed: a name, what the Keeper says at dusk, and what makes it
# different. The waves themselves still come from Director.plan (enemy mix by day), scaled here.
#
# Conditions:
#   fog       sea fog: defences reach 15% less (the Beacon Lamp and the lighthouse beam cut through)
#   storm     wind and rain: harpoons and watchtowers reload 15% slower, Fog Bells carry 10% further,
#             and lightning strikes creatures on the island
#   swarm     a crab run: many more Driftwood Crabs, smaller, quicker and weaker
#   spring    a spring tide: a bigger night (the tide flips to its extremes)
#   snuffers  some lantern moths go for the road lanterns first and put them out. Creatures near a
#             dark lantern move faster and defences beside it lose their lantern bonus. Click a dark
#             lantern to send the girl to relight it.
#   ironshell the shells are hard tonight: +15% armour for everything that walks
#   raiders   a ship with burning sails passes on the horizon. It does not land. Yet.
#   calm      nothing comes
#   boss      the One-Clawed Wreck, the Cinder Queen, the Hollow Light, or the First Keeper
#   fires     (chapter 2) every raider carries two fire pots, and fires burn longer
#   blackout  (chapter 2) no lighthouse beam. Lit road lanterns are worth more to the defences beside them
#   gale      (chapter 3) wind from the west: flyers are faster, walkers slower, and it blows road lanterns out
#   toll      (chapter 4) the bell of the drowned town rings now and then, and everything hurries for a few seconds
#   snow      (chapter 5) what is not beside a lit lantern reloads slower, and walkers are slower too
#   twin      (chapter 6) the tide turns twice
#   (from day 121 the nights are made up as they come: scripts/game/long_watch.gd)
#   and one for each boss, named after it: see BOSS
#   shards    (chapter 4) dark crystals grow beside the roads in every wave, and shield what is near them until they are broken
# From chapter 2 on, nights choose their own mixture of creatures: "mix" is how often each one is picked, "must" is
# one that is always there. "tough" makes everything on that night harder to stop, instead of more of it.

const MODS := {
	"fog": {"name": "Sea Fog", "icon": "tide", "desc": "Defences reach 15% less. Beacon Lamps, Fog Bells and the lighthouse beam are not held back."},
	"storm": {"name": "Storm", "icon": "moon", "desc": "Harpoons and watchtowers reload 15% slower in the rain, Fog Bells carry further, and lightning strikes creatures on the island."},
	"swarm": {"name": "Crab Run", "icon": "enemy", "desc": "Far more Driftwood Crabs than usual: smaller, quicker and weaker. Fog Bells and the flare are at their best."},
	"spring": {"name": "Spring Tide", "icon": "tide", "desc": "The month's strongest pull brings more creatures than usual."},
	"snuffers": {"name": "Snuffer Moths", "icon": "light", "desc": "Some moths put out road lanterns first. Creatures near a dark lantern move faster. Click a dark lantern to send the girl to relight it."},
	"ironshell": {"name": "Ironshells", "icon": "enemy", "desc": "Every creature that walks has harder armour tonight (+15%). Beacon Lamps and the beam burn through armour."},
	"raiders": {"name": "Sails on Fire", "icon": "light", "desc": "A ship with burning sails passes on the horizon. It does not land tonight."},
	"calm": {"name": "Calm Sea", "icon": "tide", "desc": "Nothing comes tonight."},
	"boss": {"name": "The Deep Rises", "icon": "enemy", "desc": "The One-Clawed Wreck comes ashore by the South Road in the last wave."},
	"fires": {"name": "Fire Night", "icon": "light", "desc": "Every raider carries two fire pots, and fires burn longer. Click a burning defence to send the Keeper to put it out. It stays too wet to burn for a while."},
	"blackout": {"name": "Blackout", "icon": "moon", "desc": "The great lamp is dark: no beam tonight. Defences beside a lit road lantern reach 10% further than usual."},
	"queen": {"name": "The Cinder Queen", "icon": "enemy", "desc": "The raiders' flagship comes up the Skerries Channel in the last wave. Sink her, and the Captain will come ashore himself."},
	"gale": {"name": "Gale", "icon": "tide", "desc": "Wind from the west. Whatever flies is 20% faster, whatever walks is a little slower, and now and then it blows a road lantern out. Click a dark lantern to send the girl to it."},
	"hollow": {"name": "The Hollow Light", "icon": "enemy", "desc": "It flies in along the Gale Road in the last wave, too high for most things. Watchtowers, Fighting Kites, Storm Rods, Beacon Lamps and Prism Towers can reach it, so have plenty of those. When it is half beaten it comes down low, and everything can reach it."},
	"toll": {"name": "The Drowned Bell", "icon": "tide", "desc": "A bell is ringing under the sea. Every time it tolls, whatever walks or flies hurries for a few seconds."},
	"shards": {"name": "Dark Glass", "icon": "glass", "desc": "Dark crystals grow beside the roads in every wave, and what stands near one is hurt a lot less. Click one to send the Keeper with his hammer. A flare or an Anchor Mortar will break it too."},
	"keeper": {"name": "The First Keeper", "icon": "enemy", "desc": "He wades in from the north by the Deep Way in the last wave, and climbs onto the West Causeway. The dark crystal on him turns light aside: break it off him with bolts and anchors, and the lamps will do the rest."},
	"snow": {"name": "Snow", "icon": "tide", "desc": "It is cold enough to stiffen a winch. Defences that are not beside a lit road lantern reload 12% slower. Whatever walks is slower too."},
	"twin": {"name": "Two Moons", "icon": "moon", "desc": "There are two moons up, and the sea believes both of them. The tide turns twice tonight."},
	"whale": {"name": "The Chained Whale", "icon": "enemy", "desc": "She comes up the Swell on the west side in the last wave, stops, and beats on the rock. Light only shines on the ice she carries: break it off her with Harpoons, Watchtowers, Anchor Mortars and Tide Engines, and the lamps will do the rest."},
	"puppeteer": {"name": "The Puppeteer", "icon": "enemy", "desc": "He walks in by the West Causeway with crabs on his strings. While they are dancing nothing can touch him. Stop the dance first, every time."},
	"walkingtree": {"name": "The Tree That Walked", "icon": "enemy", "desc": "It comes down the North Road, and it cannot be hurried and it cannot be stopped. But it will not step over a net."},
	"organfish": {"name": "The Pipe Organ", "icon": "enemy", "desc": "While it plays, Harpoons, Watchtowers, Mortars and nets go wide more often than not. Lamps do not mind. When it stops for breath, everything hurts it more."},
	"serpent": {"name": "The Lighthouse Serpent", "icon": "light", "desc": "She stays in the water: first on the west side, then on the east. She puts out lanterns and she beats on the rock. She does not want to. Break the net off her."},
	"moonammonite": {"name": "The Moon Shell", "icon": "moon", "desc": "It comes over the golden tree with four moons on its back, and while one of them is showing it can turn the tide whenever it likes. Each moon you put out makes it softer."},
	"galebird": {"name": "The Weather Bird", "icon": "tide", "desc": "It flies in along the Gale Road, blowing. It cannot bear a bell: a Fog Bell in reach brings it down low, where everything can hit it, and stops the wind."},
	"lionship": {"name": "The Lion of the Air", "icon": "light", "desc": "The raiders have a balloon. Only what can shoot upwards will reach it. When it bursts the ship comes down in the channel, guns and all, and then everything can."},
	"steamer": {"name": "The Magnet Steamer", "icon": "brass", "desc": "It pulls defences off their feet, and iron shot sticks to it. When it drops its load the crew all look up, and for six seconds everything hurts it more."},
	"falselight": {"name": "The False Light", "icon": "light", "desc": "It comes up the South Road, lit. Light goes into its lamp and stays there: shoot the lamp off first. Then only light can get into the cracks in the tower. Then break the shell. Then it is only a crab."},
}

const NIGHTS := {
	1: {"name": "The First Night", "mods": [], "k": 1.0,
		"brief": "Crabs will come up the South Road from the beach. Keep them off the lighthouse door. The beam will help, a little."},
	2: {"name": "Shell Run", "mods": ["swarm"], "k": 1.15,
		"brief": "The little ones are running tonight: lots of small, quick crabs. I've packed a second signal flare. Light one when they bunch up near the door."},
	3: {"name": "The Flats Dry Out", "mods": [], "k": 1.3,
		"brief": "The tidal flats are open. Watch the tide: at low tide they cut across the mud and climb up at the foot of the ridge."},
	4: {"name": "Bells in the Fog", "mods": ["fog"], "k": 1.25,
		"brief": "Fog's rolling in. Everything reaches less far in it, but a Fog Bell rings through fog just the same."},
	5: {"name": "The East Sea", "mods": [], "k": 1.0,
		"brief": "The East Sea is open. At high tide they swim in, climb the old dock and come up the steps. Two lanes tonight."},
	6: {"name": "Urchin Tide", "mods": [], "k": 1.0,
		"brief": "Sea urchins tonight. They curl up and roll when they're hurt, fast, so finish them quickly or stun them."},
	7: {"name": "A Calm Sea", "mods": ["calm"], "k": 0.0,
		"brief": "Nothing in the water tonight. Rest, fish, explore."},
	8: {"name": "Squall", "mods": ["storm"], "k": 1.0,
		"brief": "Storm coming. Rain slows the harpoon winches, but the bells carry, and the lightning hits whatever is out on the rocks."},
	9: {"name": "The Great Crab Run", "mods": ["swarm"], "k": 1.0,
		"brief": "Every crab on the coast is moving tonight. Stuns and the flare will do more than any single bolt."},
	10: {"name": "The Test", "mods": ["fog"], "k": 1.12,
		"brief": "The west causeway is open now, and the fog's thick. They'll test everything we've built. Spread the defences out."},
	11: {"name": "Beacon Night", "mods": ["fog"], "k": 1.0,
		"brief": "Fog again, but the new Beacon Lamp burns straight through it. Put one where the fog hurts most."},
	12: {"name": "Ironshells", "mods": ["ironshell"], "k": 1.12,
		"brief": "Armoured Bell Crabs, and every shell is harder tonight. Harpoons glance off. The lamp's fire and the beam don't."},
	13: {"name": "Thunderhead", "mods": ["storm"], "k": 1.0,
		"brief": "A real storm. The new Storm Watchtower can shoot down anything that flies, and the lightning will help us."},
	14: {"name": "Spring Tide, Moth Night", "mods": ["spring", "snuffers"], "k": 1.0,
		"brief": "Spring tide, and lantern moths. Some of them go for the road lanterns first. If one goes dark, click it and the girl will run out and relight it."},
	15: {"name": "The Long Dark", "mods": ["snuffers", "fog"], "k": 1.0,
		"brief": "Fog and moths together. Keep the road lanterns burning: the creatures run faster in the dark."},
	16: {"name": "Crab Run in the Rain", "mods": ["swarm", "storm"], "k": 1.20,
		"brief": "A crab run in a storm. The lightning is on our side tonight."},
	17: {"name": "Black Water", "mods": ["ironshell", "raiders"], "k": 1.0,
		"brief": "Hard shells again. And there's a ship out there with its sails burning. It isn't coming in. Not tonight."},
	18: {"name": "Storm and Fire", "mods": ["storm", "snuffers", "raiders"], "k": 1.15,
		"brief": "Storm, moths, and those burning sails again. Whoever they are, they carry fire, not light."},
	19: {"name": "The Last Quiet", "mods": ["fog", "snuffers"], "k": 1.0,
		"brief": "Something huge is moving under the water. Everything comes tonight. Tomorrow, it comes itself."},
	20: {"name": "The One-Clawed Wreck", "mods": ["boss"], "k": 0.88,
		"brief": "It's here. Keep the light burning, whatever happens."},

	# ---------- chapter 2: Sails in the Dark ----------
	21: {"name": "The Morning After", "mods": ["calm"], "k": 0.0,
		"brief": "Nothing in the water tonight, and I don't like it. There were three sets of burning sails off the Skerries at sunset. Three."},
	22: {"name": "Sails in the Dark", "mods": [], "k": 1.22, "mix": {"rowboat": 2.6, "skipper": 2.4, "crab": 2.0, "urchin": 1.0}, "must": "rowboat",
		"brief": "They're coming in. Small boats, up the Landing. Sink one before it touches the beach and nobody gets out. If they do land, they'll put fire to the defences. Click a burning one and I'll run and put it out."},
	23: {"name": "White Water", "mods": ["storm"], "k": 1.48, "mix": {"skipper": 5.0, "crab": 1.6, "urchin": 1.2, "bellcrab": 0.6},
		"brief": "Skippers ride in on weather like this. They're quick as anything in the water and not much slower out of it. Bells, and lots of them."},
	24: {"name": "Fire in the Fog", "mods": ["fog"], "k": 1.12, "mix": {"rowboat": 3.0, "crab": 1.8, "bellcrab": 1.4, "skipper": 1.4}, "must": "rowboat",
		"brief": "Fog, and boats in it. You'll see their torches before you see them."},
	25: {"name": "Cast the Nets", "mods": ["snuffers"], "k": 1.12, "mix": {"moth": 2.4, "skipper": 3.4, "crab": 1.6, "urchin": 1.0},
		"brief": "Fast ones and flying ones. I've finished the Net Caster. It holds the fast ones still, and it brings the flying ones down to where a harpoon can reach."},
	26: {"name": "Buoys Adrift", "mods": [], "k": 1.62, "mix": {"buoy": 2.6, "crab": 2.4, "bellcrab": 2.6, "skipper": 1.2, "urchin": 1.4}, "must": "buoy",
		"brief": "Somebody's cut the channel buoys loose, and something has moved in under them. They burst. Shoot them while they're far away from us and close to their friends. The big shells walk behind, where it's safe."},
	27: {"name": "The Long Crab Run", "mods": ["swarm"], "k": 1.55, "mix": {"crab": 7.0, "buoy": 1.0, "skipper": 1.4, "bellcrab": 1.6, "moth": 0.6}, "must": "buoy",
		"brief": "Another crab run, with a few of those buoys mixed in, and moths over the top of them. One buoy in the middle of a crowd would do half our work for us."},
	28: {"name": "The Spring Boats", "mods": ["spring", "fires"], "k": 1.02, "mix": {"rowboat": 4.0, "skipper": 1.8, "bellcrab": 1.2, "crab": 1.2}, "must": "rowboat",
		"brief": "Spring tide. The water's high enough to bring boats in anywhere, and they've brought twice the fire. I'll have the buckets ready."},
	29: {"name": "Hard Shells, Soft Mud", "mods": ["ironshell"], "k": 1.06, "mix": {"bellcrab": 3.0, "urchin": 2.0, "buoy": 1.4, "crab": 1.4},
		"brief": "No boats tonight. They're waiting for something. The shells aren't."},
	30: {"name": "The Gun-Brig", "mods": [], "k": 1.08, "mix": {"brig": 1.6, "rowboat": 1.8, "skipper": 2.0, "crab": 2.0}, "must": "brig",
		"brief": "That's what they were waiting for. A brig, with guns. She'll drop anchor in the channel and shoot at us from there. The mortar was made for this. So were the pads on the Skerries."},
	31: {"name": "Wings over Water", "mods": ["fog", "snuffers"], "k": 1.0, "mix": {"moth": 3.0, "skipper": 1.8, "bellcrab": 1.6, "buoy": 1.4},
		"brief": "Moths, more than I've ever seen, and fog for them to hide in. Something out at sea is driving them this way."},
	32: {"name": "Broadside", "mods": ["storm"], "k": 1.12, "mix": {"brig": 2.6, "rowboat": 2.0, "skipper": 1.4, "crab": 1.4}, "must": "brig",
		"brief": "Two brigs, maybe more. They shoot better than I'd like, and every third shot is for the lamp."},
	33: {"name": "What Walks Below", "mods": [], "k": 1.20, "mix": {"stalker": 3.0, "crab": 2.0, "skipper": 1.4, "urchin": 1.0}, "must": "stalker",
		"brief": "There's something coming along the bottom. You won't see it until it stands up. A bell will show you where it is, and so will a flare."},
	34: {"name": "Blackout", "mods": ["blackout", "snuffers"], "k": 0.95, "mix": {"moth": 1.9, "stalker": 1.6, "bellcrab": 1.6, "skipper": 1.6, "crab": 1.4},
		"brief": "That last broadside cracked the great lens. I need tonight to mend it. No beam. Keep the road lanterns lit and stay close to them."},
	35: {"name": "Dead Calm", "mods": ["calm"], "k": 0.0,
		"brief": "Flat as a plate. No sails, no shells, nothing. They're all somewhere, though."},
	36: {"name": "The Walking Wreck", "mods": [], "k": 1.25, "mix": {"wreckback": 1.8, "crab": 2.4, "bellcrab": 1.4, "buoy": 1.2}, "must": "wreckback",
		"brief": "That's a trawler. It has legs. When you've broken it halfway open, whatever lives inside will come out as well."},
	37: {"name": "Fire Night", "mods": ["fires", "fog"], "k": 0.95, "mix": {"rowboat": 4.0, "brig": 1.0, "skipper": 1.4, "stalker": 1.0}, "must": "brig",
		"brief": "They mean to burn us out tonight. If something's alight, click it. I can't be everywhere, but I can be quick."},
	38: {"name": "Iron and Weather", "mods": ["storm", "ironshell"], "k": 1.20, "mix": {"wreckback": 1.3, "stalker": 1.8, "bellcrab": 1.8, "buoy": 1.4, "urchin": 1.0}, "must": "wreckback",
		"brief": "Hard shells and a hard wind. The lightning doesn't care about armour. Neither does the lamp."},
	39: {"name": "The Whole Fleet", "mods": ["snuffers"], "k": 1.10, "mix": {"brig": 2.0, "rowboat": 2.4, "skipper": 1.6, "moth": 1.6, "buoy": 1.0, "stalker": 1.0}, "must": "brig",
		"brief": "All of them at once, except the big one. She's sitting out there with a lighthouse lamp hung under her bow. I know that lamp. That's Heron Point's."},
	40: {"name": "The Cinder Queen", "mods": ["queen"], "k": 0.96, "mix": {"rowboat": 2.0, "skipper": 1.8, "buoy": 1.0, "stalker": 1.0, "brig": 0.8, "bellcrab": 1.0},
		"brief": "Here she comes. She burns lighthouses down and keeps the lamps. She isn't having this one."},

	# ---------- chapter 3: West Winds ----------
	41: {"name": "West Wind", "mods": ["gale"], "k": 0.68, "mix": {"moth": 3.4, "skipper": 1.4, "crab": 2.4, "urchin": 1.0, "bellcrab": 0.8},
		"brief": "The wind went round to the west in the night and it hasn't stopped. Moths ride a wind like this. Expect a great many of them, and expect to lose a lantern or two."},
	42: {"name": "The Golden Tree", "mods": ["spring"], "k": 0.80, "mix": {"crab": 2.4, "bellcrab": 2.2, "urchin": 1.6, "buoy": 1.2, "stalker": 1.0},
		"brief": "That island has been under cloud since before my time. There's a road on it. If I can see the road, so can they. Put something out there before dark."},
	43: {"name": "Stormwings", "mods": [], "k": 0.90, "mix": {"stormwing": 2.8, "moth": 1.2, "crab": 2.0, "skipper": 1.2, "bellcrab": 1.0}, "must": "stormwing",
		"brief": "Something new in the air. They don't come for the lamp first, they come for whatever is shooting at them. When one dives, everything you've got can hit it. That's the moment."},
	44: {"name": "Sails Without a Queen", "mods": ["gale", "fires"], "k": 0.90, "mix": {"rowboat": 3.0, "brig": 1.6, "skipper": 1.4, "moth": 1.4}, "must": "brig",
		"brief": "What's left of her fleet. No captain, no orders, and the wind behind them. They've brought every fire pot they had."},
	45: {"name": "Heavy Weather", "mods": ["storm"], "k": 0.86, "mix": {"saltback": 1.6, "crab": 2.4, "bellcrab": 1.4, "stormwing": 1.0, "urchin": 1.2}, "must": "saltback",
		"brief": "That shell has a ship's anchor grown into it. A bell won't stop one of those and neither will a flare. You just have to hit it until it's done. Start early."},
	46: {"name": "The Swell", "mods": [], "k": 0.95, "mix": {"skipper": 3.4, "stalker": 2.4, "urchin": 1.4, "stormwing": 1.0, "crab": 1.4}, "must": "stalker",
		"brief": "There's a swell running in from the west now, right up to the ridge below the door. Anything that swims can use it. I'd want a bell on that side."},
	47: {"name": "What the Mist Brings", "mods": ["fog"], "k": 0.95, "mix": {"mistbuoy": 2.4, "bellcrab": 2.2, "crab": 2.4, "stalker": 1.0, "moth": 0.8}, "must": "mistbuoy",
		"brief": "Those buoys make their own weather. You can shoot the buoy, but you can't see what's walking beside it. A lamp will burn the mist away. So will the beam, and so will a flare."},
	48: {"name": "Split the Light", "mods": ["snuffers"], "k": 1.00, "mix": {"crab": 4.0, "moth": 2.0, "mistbuoy": 1.2, "stormwing": 1.2, "urchin": 1.6}, "must": "mistbuoy",
		"brief": "A crowd tonight, on the ground and over it. Rook and I have built something for crowds. One light, four ways out."},
	49: {"name": "The Eye", "mods": ["calm"], "k": 0.0,
		"brief": "The wind's stopped. Just like that. I don't trust it, but I'll take it. Sleep if you can."},
	50: {"name": "The Ragwing", "mods": [], "k": 0.86, "mix": {"ragwing": 1.5, "moth": 1.6, "stormwing": 1.2, "crab": 1.8, "saltback": 0.6}, "must": "ragwing",
		"brief": "It's as wide as the dock is long, and it flies along the roads like it's reading them. Lanterns go out underneath it. Nets will bring it down, if you've got enough of them."},
	51: {"name": "Salt and Iron", "mods": ["ironshell", "gale"], "k": 0.90, "mix": {"saltback": 1.8, "bellcrab": 2.6, "urchin": 1.4, "mistbuoy": 1.0, "stormwing": 0.8}, "must": "saltback",
		"brief": "Hard shells and a hard wind. Lamps for the shells. For the wind, keep the girl's boots by the door."},
	52: {"name": "The Longest Crab Run", "mods": ["swarm"], "k": 1.15, "mix": {"crab": 7.0, "mistbuoy": 1.2, "saltback": 0.8, "moth": 1.0, "buoy": 0.8}, "must": "mistbuoy",
		"brief": "Every crab from here to Stormhead is on the move, and I'd like to know what they're running from."},
	53: {"name": "Gravesails", "mods": [], "k": 0.88, "mix": {"graveeel": 2.6, "skipper": 1.6, "stalker": 1.4, "crab": 1.6, "stormwing": 0.8}, "must": "graveeel",
		"brief": "Sails, with nothing under them. That's what the pilots used to say before they turned round. It swims under everything we've got until a light finds it. Then it stops swimming."},
	54: {"name": "Sails and Wings", "mods": ["snuffers", "fires"], "k": 1.05, "mix": {"brig": 1.6, "rowboat": 2.0, "ragwing": 1.0, "stormwing": 1.6, "moth": 1.4}, "must": "ragwing",
		"brief": "Ships low, wings high. Don't look at one so long that you forget the other."},
	55: {"name": "Black Gale", "mods": ["gale", "blackout"], "k": 0.88, "mix": {"stormwing": 1.6, "graveeel": 1.4, "bellcrab": 1.6, "skipper": 1.6, "mistbuoy": 1.0, "crab": 1.4}, "must": "graveeel",
		"brief": "The gale has taken two panes out of the lamp room. I can mend it by morning, not before. No beam tonight."},
	56: {"name": "Anchors Up", "mods": ["spring"], "k": 0.68, "mix": {"squid": 1.0, "graveeel": 1.2, "stalker": 1.4, "crab": 1.8, "bellcrab": 1.2}, "must": "squid",
		"brief": "Spring tide, and something down there has pulled up its anchor and brought it along. It takes hold of one defence and keeps it shut. Hit it with the others until it lets go."},
	57: {"name": "Everything That Flies", "mods": ["gale", "snuffers"], "k": 1.04, "mix": {"stormwing": 2.4, "ragwing": 1.4, "moth": 2.6, "crab": 0.8}, "must": "ragwing",
		"brief": "Look up tonight. Then keep looking up."},
	58: {"name": "The Siege", "mods": ["fog", "fires"], "k": 0.96, "mix": {"brig": 1.6, "rowboat": 2.0, "saltback": 1.4, "mistbuoy": 1.6, "squid": 0.8, "bellcrab": 1.0}, "must": "squid",
		"brief": "Ships, shells, mist and fire, all at once. If the lighthouse were a harbour town, this is the night they'd write songs about."},
	59: {"name": "Before the Light", "mods": ["storm", "snuffers"], "k": 0.98, "mix": {"ragwing": 1.0, "stormwing": 1.6, "graveeel": 1.4, "saltback": 1.2, "squid": 0.8, "mistbuoy": 1.0, "crab": 1.4}, "must": "ragwing",
		"brief": "There's a light out in the west that isn't a light. It went on at Stormhead the night I left, and I've been pretending not to see it for forty years. It's coming tomorrow."},
	60: {"name": "The Hollow Light", "mods": ["hollow"], "k": 0.97, "mix": {"stormwing": 1.4, "moth": 1.6, "graveeel": 0.8, "crab": 1.8, "bellcrab": 1.2, "skipper": 1.2, "mistbuoy": 0.6},
		"brief": "That's Stormhead. That's my lighthouse. It learned to fly, and it's coming home. We are going to bring it down as gently as we can, and then I'm going to light it again."},

	# ---------- chapter 4: The Drowned North ----------
	61: {"name": "Rams", "mods": [], "k": 0.80, "mix": {"ramhead": 1.6, "crab": 2.6, "skipper": 1.2, "bellcrab": 1.2, "stormwing": 0.8}, "must": "ramhead",
		"brief": "I've seen that carving before, on the bow of a ship that never came back from the north. It lowers its head and it runs at whatever's shooting at it. Ring a bell in its face while it's running and it falls over its own feet."},
	62: {"name": "The North Road", "mods": [], "k": 0.86, "mix": {"crab": 2.6, "bellcrab": 1.4, "saltback": 0.8, "urchin": 1.2, "ramhead": 1.0, "graveeel": 0.6},
		"brief": "That bridge has gone nowhere since before my time. This morning it goes somewhere. It comes down right behind the lighthouse, where we've never had to look. We'll have to look."},
	63: {"name": "Slack Water", "mods": ["calm"], "k": 0.0,
		"brief": "Nothing tonight. Pell says the sea goes quiet like this when it's listening. I asked him what for. He said, \"Us.\""},
	64: {"name": "Glass", "mods": ["shards"], "k": 0.90, "mix": {"glassback": 2.2, "crab": 2.2, "skipper": 1.4, "mistbuoy": 0.8, "moth": 1.0}, "must": "glassback",
		"brief": "Light runs off those like rain off a roof. I've kept a lamp all my life and I've never seen a thing it couldn't touch. Use iron. And if dark crystal comes up beside the road, click it, and I'll bring the hammer."},
	65: {"name": "The Drowned Bell", "mods": ["toll"], "k": 0.88, "mix": {"crab": 3.0, "bellcrab": 2.0, "skipper": 2.0, "stalker": 1.2, "ramhead": 0.8},
		"brief": "Did you hear it in the night? Under the water. Pell says the town had one great bell, for calling the boats in. It's still calling. They walk faster when it rings."},
	66: {"name": "Nobody In It", "mods": ["fog"], "k": 0.92, "mix": {"suit": 3.0, "stalker": 1.2, "crab": 2.0, "buoy": 0.8}, "must": "suit",
		"brief": "Diving suits. Walking. Pell looked through the glass of one and came straight back up, and he hasn't said what he saw. Knock one down and it gets up again, unless a light finds it on the ground."},
	67: {"name": "Ram and Fire", "mods": ["fires", "gale"], "k": 0.88, "mix": {"brig": 1.4, "rowboat": 2.4, "ramhead": 1.6, "stormwing": 1.0}, "must": "ramhead",
		"brief": "Raiders in front, rams behind, and a wind to blow the one onto the other. If I've got one hand on a bucket and one on a hammer, don't ask me to wave."},
	68: {"name": "A Long Note", "mods": ["toll", "swarm"], "k": 1.05, "mix": {"crab": 7.0, "glassback": 1.0, "mistbuoy": 1.0, "urchin": 1.4}, "must": "glassback",
		"brief": "We've put one of those crystals up on arms, and it sings. Very low. Everything near it works in time. I've been polishing in time all day. Let's see which carries further, ours or theirs."},
	69: {"name": "Terns", "mods": ["snuffers"], "k": 0.94, "mix": {"tern": 2.4, "stormwing": 1.2, "ragwing": 0.8, "crab": 1.8}, "must": "tern",
		"brief": "You'll think it's one big bird. It's five small ones, and they don't slow down for anything. Something that bursts, or something with more than one beam. A net will do, if it's wide."},
	70: {"name": "The King Tide", "mods": ["spring", "shards"], "k": 0.82, "mix": {"graveeel": 1.6, "suit": 2.0, "squid": 0.8, "skipper": 1.6, "glassback": 1.0}, "must": "squid",
		"brief": "The highest water there'll be this year. Down there it'll be up to the rooftops, and everything that lives in the attics will be coming out of the windows."},
	71: {"name": "Hard Water", "mods": ["ironshell", "toll"], "k": 0.88, "mix": {"bellcrab": 2.4, "saltback": 1.2, "ramhead": 1.4, "glassback": 1.2}, "must": "saltback",
		"brief": "Hard shells, and the bell to hurry them. Lamps for the shells, iron for the glass. If you get those two the wrong way round we'll be here till Thursday."},
	72: {"name": "The Kelpwife", "mods": ["fog"], "k": 0.88, "mix": {"kelpwife": 1.6, "crab": 2.8, "bellcrab": 1.8, "suit": 1.2}, "must": "kelpwife",
		"brief": "There's an old woman walking in the middle of them. She isn't one. Whatever you break, she mends. I'd stop her first. Tell the harpoons to go for the toughest and they'll find her."},
	73: {"name": "The Dark Lantern", "mods": ["shards", "blackout"], "k": 0.84, "mix": {"glassback": 2.0, "tern": 1.2, "suit": 1.4, "crab": 2.2}, "must": "glassback",
		"brief": "There's a dark crystal the size of my fist grown into the lens. I can cut it out by morning, not before. No beam tonight. Funny. It's cold to touch, and I can't stop touching it."},
	74: {"name": "The Last of the Fleet", "mods": ["fires", "storm"], "k": 1.00, "mix": {"brig": 2.0, "rowboat": 2.4, "tern": 1.0, "skipper": 1.4}, "must": "brig",
		"brief": "Four sails, and that's all the sails there are. They're not attacking us, not really. They're running from what's behind them. They've only one idea of how to do it."},
	75: {"name": "Longlegs", "mods": [], "k": 0.88, "mix": {"strider": 0.9, "crab": 2.4, "suit": 1.6, "kelpwife": 0.8}, "must": "strider",
		"brief": "Look north-west, past the round platform. No, higher. That's the town gate, that is, and it's walking. It doesn't need our roads until it's nearly here. Hit it all the way in."},
	76: {"name": "The Empty Plinth", "mods": ["toll", "snuffers"], "k": 0.90, "mix": {"ragwing": 1.0, "tern": 1.4, "glassback": 1.2, "kelpwife": 0.8, "crab": 1.8}, "must": "ragwing",
		"brief": "Pell went down this morning to clean the statue. There's a plinth, he says, and two footprints on it. We're not going to talk about it at supper."},
	77: {"name": "Low Water", "mods": ["calm"], "k": 0.0,
		"brief": "The tide's gone out further than I've ever seen it. You can see chimneys. Get some sleep. I'm going to sit up with the lamp."},
	78: {"name": "All Roads", "mods": ["gale", "shards"], "k": 0.88, "mix": {"ramhead": 1.6, "strider": 0.7, "stormwing": 1.4, "saltback": 1.0, "graveeel": 1.0, "crab": 1.8}, "must": "strider",
		"brief": "South, west, north, both sides of the water, and over the top. I've drawn it on the table for the girl. She said it looks like a drawing of the sun. It does, a bit. We're the middle."},
	79: {"name": "The Night Before", "mods": ["storm", "toll"], "k": 0.92, "mix": {"strider": 0.6, "kelpwife": 1.0, "glassback": 1.2, "suit": 1.4, "ramhead": 1.2, "tern": 1.0, "squid": 0.6, "crab": 1.8}, "must": "strider",
		"brief": "I've read every word the girl brought back. He lit the first lamp on this coast. Somebody lit another one, out there, that looked just like it, and his whole town rowed towards it in the dark. He's been looking for his own light ever since. Tomorrow he'll see ours."},
	80: {"name": "The First Keeper", "mods": ["keeper"], "k": 0.87, "mix": {"crab": 2.0, "suit": 1.4, "glassback": 1.0, "tern": 1.0, "ramhead": 0.6, "kelpwife": 0.5},
		"brief": "He taught whoever taught whoever taught me. I'd like to have met him some other way. Bring him to a stop, that's all. We don't need him broken. We need him to look up."},
	81: {"name": "First Snow", "mods": ["snow"], "k": 0.86, "tough": 1.15, "mix": {"sealserpent": 1.2, "crab": 2.4, "skipper": 1.4, "glassback": 0.8}, "must": "sealserpent",
		"brief": "It's snowing on the lighthouse. It has never once snowed on the lighthouse. Something with a white back is coming in under the swell, and the water's freezing behind it. Its breath will lock a winch solid. The lamps don't freeze. Use the lamps."},
	82: {"name": "Thin Ice", "mods": ["snow", "fog"], "k": 0.96, "tough": 1.20, "mix": {"sealserpent": 1.0, "suit": 1.6, "splinter": 1.2, "crab": 2.2}, "must": "sealserpent",
		"brief": "There were footprints on the sea this morning, in a line, going past us. Seal, seal, seal, and then something that dragged. The girl followed them as far as I'd let her."},
	83: {"name": "Red and White", "mods": ["snow"], "k": 1.10, "tough": 1.44, "mix": {"spikemine": 1.8, "sealserpent": 0.8, "buoy": 1.4, "crab": 2.4, "tern": 0.8}, "must": "spikemine",
		"brief": "Somebody's old mines, broken loose. They've grown faces. Don't let one get up beside a defence: it throws the spikes when it goes. Shoot it while it's still among its friends."},
	84: {"name": "The Chained Whale", "mods": ["whale", "snow"], "k": 0.60, "mix": {"sealserpent": 0.9, "spikemine": 1.0, "crab": 2.4, "skipper": 1.4},
		"brief": "I've known her since I was a boy. She goes by every winter with a calf. Somebody has hung her with chains and frozen the locks. The log says break the ice off her back and she'll remember which way is down. So that's what we'll do. Gently, if anybody knows how to do that with an anchor."},
	85: {"name": "Curtain Up", "mods": [], "k": 1.10, "tough": 1.25, "mix": {"jestercrab": 2.4, "crab": 2.0, "moth": 1.4, "urchin": 1.2}, "must": "jestercrab",
		"brief": "They hop. I watched one through the glass: a harpoon went exactly where it had been. You can't hit a joke by aiming at it. Ring a bell at it, burn it, net it, but don't throw one big thing and expect a laugh."},
	86: {"name": "Loose Change", "mods": ["fog"], "k": 1.06, "tough": 1.20, "mix": {"pursebeast": 0.9, "jestercrab": 1.8, "crab": 2.0, "bellcrab": 1.0}, "must": "pursebeast",
		"brief": "There's a thing out there that eats money. Whatever falls near it, it swallows the brass. Stop it and you'll get every penny back and a bit over. Let it get to the door and it'll have the tin off my mantelpiece as well."},
	87: {"name": "Dress Rehearsal", "mods": ["snuffers"], "k": 1.15, "tough": 1.20, "mix": {"jestercrab": 1.8, "pursebeast": 0.7, "ragwing": 0.7, "moth": 1.6, "crab": 1.8}, "must": "pursebeast",
		"brief": "I heard clapping last night. One pair of hands, very slow, a long way out. The girl says it's a sail. I've been listening to sails for forty years."},
	88: {"name": "The Puppeteer", "mods": ["puppeteer"], "k": 0.62, "mix": {"jestercrab": 1.8, "crab": 2.2, "urchin": 1.2, "moth": 1.0},
		"brief": "He isn't crying, that's the mask. He used to do the Harbour Lights every August, voices and all, and my mother would laugh until she had to sit down on the shingle. Stop the crabs dancing, and never mind what he looks like. It's only Mr Pym."},
	89: {"name": "Mud Music", "mods": [], "k": 1.08, "tough": 1.42, "mix": {"pipecroc": 1.3, "crab": 2.6, "urchin": 1.4, "skipper": 1.4}, "must": "pipecroc",
		"brief": "If you hear pipes, don't dance. Everything near that crocodile walks to its tune, and it's a quick one. A bell puts it off its music. So does a wave in the face."},
	90: {"name": "Wound Up", "mods": ["storm"], "k": 1.12, "tough": 1.46, "mix": {"kingfisher": 2.4, "pipecroc": 0.9, "stormwing": 1.0, "crab": 2.0}, "must": "kingfisher",
		"brief": "Clockwork, with a key in its back, and very fast. It dives three times and then it's run down, and after that my hat could hit it. The trick is having something left standing after the third."},
	91: {"name": "Still Water", "mods": ["calm"], "k": 0.00, "mix": {"crab": 1},
		"brief": "Nothing tonight. The tide came in, had a look at us and went out again. I've oiled everything there is to oil, including the cat, by accident."},
	92: {"name": "The Tree That Walked", "mods": ["walkingtree"], "k": 0.74, "mix": {"pipecroc": 1.0, "kingfisher": 1.2, "crab": 2.4, "strider": 0.4},
		"brief": "My grandfather tied up to that tree. It's older than the lighthouse. It isn't angry, it's asleep, and something's got into the dream. You can't hurry it and you can't stop it. But it won't step over a net. It never would. It was always careful of the fishermen."},
	93: {"name": "First Bars", "mods": ["toll"], "k": 1.02, "tough": 1.20, "mix": {"bellowfish": 1.2, "suit": 1.8, "tern": 1.0, "crab": 2.0}, "must": "bellowfish",
		"brief": "It's all bones, and it wheezes. Every time it breathes out it blows a lantern off the road, and anything we lob near it goes where the wind sends it. Shoot it straight, or burn it."},
	94: {"name": "Ships in Bottles", "mods": ["storm"], "k": 1.15, "tough": 1.34, "mix": {"treelobster": 0.7, "bellowfish": 0.8, "crab": 2.4, "jestercrab": 1.2}, "must": "treelobster",
		"brief": "There's an orchard walking about on a lobster. The bottles in it have wrecks in them, and the wrecks have got their weather in there with them. Every bottle that breaks, the storm comes down on whatever's nearest. So break them a long way from anything we like."},
	95: {"name": "The Quiet Movement", "mods": ["fog", "snuffers"], "k": 1.10, "mix": {"bellowfish": 1.0, "mistbuoy": 1.4, "kelpwife": 0.8, "crab": 2.0}, "must": "kelpwife",
		"brief": "Miss Quill has sent a note. She's counted thirteen pipes and she'd like them back for the museum if we're finished with them. I've told her what the Navigator told me: when it plays, nothing fires straight. When it stops for breath, let it have everything."},
	96: {"name": "The Pipe Organ", "mods": ["organfish"], "k": 0.90, "mix": {"bellowfish": 0.9, "suit": 1.4, "crab": 2.4, "treelobster": 0.3},
		"brief": "It was in a church once, and the church is under the sea. I can't say I blame it for coming up. But it's playing the whale's song backwards, and they're all walking to it. Wait for it to breathe in."},
	97: {"name": "Something Underneath", "mods": [], "k": 1.10, "tough": 1.32, "mix": {"drillmole": 1.6, "ramhead": 0.8, "crab": 2.4, "urchin": 1.4}, "must": "drillmole",
		"brief": "It goes under the road and comes up under your feet. You'll see the ground moving. A bell brings it up in a temper, and it's better up than down."},
	98: {"name": "Sealed Orders", "mods": ["spring"], "k": 0.86, "mix": {"waxseal": 1.8, "drillmole": 1.0, "squid": 0.6, "crab": 2.2}, "must": "waxseal",
		"brief": "Spring tide. The one with the handle on its back stamps things shut, that's all it does, it's very thorough. If a defence goes red, click it and I'll go and knock the wax off with my hammer."},
	99: {"name": "The Night of the Letters", "mods": ["toll", "storm"], "k": 1.01, "mix": {"sealserpent": 0.8, "waxseal": 1.2, "drillmole": 1.0, "graveeel": 0.8, "crab": 2.0}, "must": "sealserpent",
		"brief": "I'll tell you something. Thirty years ago I was in a boat in a fog, on my own, and I was sure I was finished, and there was a lamp in front of me, low down, about as high as a horse. I followed it in. I never said, because who'd believe it? Tomorrow she's coming here in a net."},
	100: {"name": "The Lighthouse Serpent", "mods": ["serpent"], "k": 0.65, "mix": {"graveeel": 0.8, "sealserpent": 0.8, "skipper": 1.6, "crab": 2.2},
		"brief": "A hundred nights. She brought me home once. She's going to put out every lamp we have, and she's going to cry while she does it, and we're going to break that net off her if it takes until breakfast. Nobody is to say the word kill in this kitchen."},
	101: {"name": "Ink", "mods": [], "k": 0.95, "tough": 1.10, "mix": {"inkwell": 1.7, "squid": 0.5, "urchin": 1.4, "crab": 2.4}, "must": "inkwell",
		"brief": "She stayed the night by the dock, with her lamp lit. The seal has given her its blanket. Now then: the little ones with the pens. They spit in the sights. A defence that's been inked can't see far. A Tide Engine will wash it, or it'll dry."},
	102: {"name": "Fine Work", "mods": ["snuffers"], "k": 1.09, "mix": {"lacemoth": 1.8, "inkwell": 0.9, "glassback": 1.0, "crab": 2.2}, "must": "lacemoth",
		"brief": "My wife made lace. It takes about a year to do a tablecloth. That moth can do a crab in two seconds, and you've to burn the lace off before you can get to the crab. Lamps."},
	103: {"name": "Light Fingers", "mods": ["fog"], "k": 1.10, "tough": 1.14, "mix": {"wickrat": 2.4, "lacemoth": 1.0, "suit": 1.2, "crab": 2.0}, "must": "wickrat",
		"brief": "Somebody's had the wicks out of three lanterns and it wasn't a moth. Moths don't leave whiskers. Get it before it gets to the door and you'll have them back. It keeps them in a bundle, very neat."},
	104: {"name": "The Moon Shell", "mods": ["moonammonite", "twin"], "k": 0.90, "mix": {"inkwell": 1.0, "lacemoth": 1.0, "skipper": 1.4, "crab": 2.2},
		"brief": "It's kept the time in that bay since before there was a time. There are four moons on its back and not one of them is ours. While they're lit the tide will do what it's told. Put them out, one after another. The real one won't mind. She's seen worse."},
	105: {"name": "Slack Water", "mods": ["calm"], "k": 0.00, "mix": {"crab": 1},
		"brief": "Nothing tonight. That light was on the horizon again at supper. I turned my chair round."},
	106: {"name": "Umbrellas", "mods": ["storm"], "k": 0.90, "tough": 1.14, "mix": {"brollybat": 2.0, "whistlebird": 1.4, "tern": 0.8, "crab": 2.0}, "must": "brollybat",
		"brief": "When the umbrella's up it all runs off, and I mean harpoons. Wait till it folds, or use a light: you can't keep light off with an umbrella. And there's a bird that whistles. Everything runs when it whistles. Get the bird."},
	107: {"name": "Thunder on Legs", "mods": ["storm", "gale"], "k": 0.98, "mix": {"cloudram": 1.1, "whistlebird": 1.2, "brollybat": 1.0, "crab": 2.0}, "must": "cloudram",
		"brief": "That's a sheep. That's a sheep made of weather. Hit it with anything on a wire and it'll come straight back up the wire at you. Burn it, or be ready to lose a winch for a second or two every time."},
	108: {"name": "The Weather Bird", "mods": ["galebird", "gale"], "k": 0.75, "mix": {"brollybat": 1.2, "whistlebird": 1.0, "cloudram": 0.6, "crab": 2.2},
		"brief": "It took the abbey roof on a Monday and came back on the Tuesday for the bells. It can't bear them. That's what the old man scratched on the wall: ring everything you have. So when it opens its fans, hold on to something, and ring."},
	109: {"name": "Something Burning", "mods": ["fires"], "k": 1.15, "tough": 1.36, "mix": {"cook": 2.0, "raider": 2.2, "rowboat": 1.0, "skipper": 1.2}, "must": "cook",
		"brief": "I can smell onions. That's the Lion's cook, and he's got the whole stove on his back. He runs, and he ladles, and whatever he passes is on fire. He never stands still, so don't wait for him to."},
	110: {"name": "The Price of Brass", "mods": ["blackout"], "k": 1.12, "tough": 1.24, "mix": {"cook": 1.6, "brig": 1.0, "pursebeast": 0.8, "rowboat": 1.2, "crab": 1.4}, "must": "brig",
		"brief": "Finch from the salvage yard came by, rowing with a plank. They've had his nails, his hinges and his kettle. All of it's going west. He asked if we had any spoons left. I gave him ours. We've two."},
	111: {"name": "Red Sails, Black Sails", "mods": ["fires", "gale"], "k": 1.10, "tough": 1.36, "mix": {"cook": 1.4, "brig": 1.4, "kingfisher": 1.4, "raider": 2.0, "rowboat": 1.0}, "must": "brig",
		"brief": "There's a shape behind those clouds with a lion on it. It was there at noon and it was there at four. It hasn't got a mast. I don't like a ship that doesn't touch the water."},
	112: {"name": "The Lion of the Air", "mods": ["lionship", "spring"], "k": 0.60, "mix": {"cook": 1.4, "raider": 2.0, "tern": 0.8, "rowboat": 0.8},
		"brief": "It's a balloon with a ship under it, and a woman in a red coat on the front, pointing at my lamp. Watchtowers. Lamps. Anything that looks up. When the bag goes she'll come down in the channel with every gun run out, and then it's everybody's turn."},
	113: {"name": "Iron in the Water", "mods": [], "k": 1.10, "tough": 1.32, "mix": {"raiddiver": 1.8, "suit": 1.4, "cook": 1.0, "spikemine": 1.2, "crab": 1.6}, "must": "raiddiver",
		"brief": "Men in copper pots, walking up out of the sea with hooks. Pell is very upset. He says it's a disgrace to the helmet. They get a hook round a defence and haul, and it's no use to anyone while they're hauling. A bell shakes them off."},
	114: {"name": "Clearance", "mods": ["toll"], "k": 1.18, "tough": 1.06, "mix": {"raiddiver": 1.4, "treelobster": 0.6, "cook": 1.2, "rowboat": 1.2, "drillmole": 0.8}, "must": "treelobster",
		"brief": "They're not raiding any more. They're collecting. Every bit of brass on the coast, and all the lamp glass, sent west. Nobody's asked them what for. Rook asked one, through a hole in his hat, and he said the light told them to."},
	115: {"name": "The Load", "mods": ["fires", "fog"], "k": 1.07, "tough": 1.14, "mix": {"raiddiver": 1.4, "brig": 1.4, "cook": 1.4, "wickrat": 1.2, "buoy": 1.0}, "must": "brig",
		"brief": "You can hear it from here. Paddles, and a sort of hum. My teaspoon's standing up on its end in the sugar. Get some sleep."},
	116: {"name": "The Magnet Steamer", "mods": ["steamer"], "k": 0.78, "mix": {"raiddiver": 1.4, "cook": 1.2, "rowboat": 1.0, "spikemine": 1.0},
		"brief": "Iron sticks to it. Your bolts, your anchors, my buttons. But it can't hold on to everything for ever: when he drops the load they all look up to watch it fall, every man of them, and for about six seconds nobody's looking at us. Chalked on an anchor in Finch's yard. Bless whoever that was."},
	117: {"name": "West", "mods": ["toll", "shards"], "k": 0.97, "tough": 1.10, "mix": {"strider": 0.5, "cloudram": 0.9, "inkwell": 1.0, "pipecroc": 0.9, "cook": 1.2, "crab": 1.8}, "must": "strider",
		"brief": "I took the telescope out after supper. It's a lighthouse. It's a good one. White, two red bands, a gallery, a lamp. It looks exactly like ours, and there's no rock under it. It was closer than it was at tea."},
	118: {"name": "All of Them", "mods": ["gale", "shards"], "k": 1.19, "tough": 1.12, "mix": {"treelobster": 0.5, "ramhead": 0.8, "sealserpent": 0.8, "lacemoth": 1.0, "drillmole": 0.9, "jestercrab": 1.4, "raiddiver": 1.0, "crab": 1.6}, "must": "treelobster",
		"brief": "From every side, and raiders in between them, and nobody fighting anybody. They're all just going to look at it, and we're in the way. I've put the kettle on for everyone who's come: Wen, and Osk, and Rook, and Pell, and the Navigator. It's a small kitchen."},
	119: {"name": "The Night Before", "mods": ["calm"], "k": 0.00, "mix": {"crab": 1},
		"brief": "It's stopped. It's sitting just off the south islet with its lamp lit, and it isn't doing anything at all. The girl asked me how you'd tell a real one. I said, watch it. A real one flickers. There's somebody in there, trimming it."},
	120: {"name": "The False Light", "mods": ["falselight", "toll"], "k": 0.79, "mix": {"cloudram": 0.6, "pipecroc": 0.7, "jestercrab": 1.4, "cook": 1.2, "lacemoth": 0.8, "inkwell": 0.7, "crab": 2.0},
		"brief": "Every boat that ever went the wrong way went to that. My brother did. The First Keeper's whole town did. It only wants one thing, and that's for there not to be another one. Shoot the lamp off it, get light into the cracks, break the shell. And keep ours lit. Whatever happens, somebody out there can see us."},
}

# Creatures with names. One comes last in the last wave of these nights, in place of ordinary ones worth the same,
# so the night is no harder overall. hp and size are times an ordinary one; it drops sea glass.
const NAMED := {
	6: {"k": "urchin", "name": "Old Spinner", "hp": 4.0, "size": 1.55, "glass": 1, "tint": Color(1.0, 0.80, 0.72),
		"says": "Old Spinner is out tonight. Twice the size of the rest, and once it rolls it does not like to stop."},
	10: {"k": "crab", "name": "The Doorknocker", "hp": 6.0, "size": 1.65, "glass": 2, "tint": Color(1.0, 0.78, 0.60),
		"says": "There's one crab I know by name. The Doorknocker. It took my last door. I liked that door."},
	13: {"k": "bellcrab", "name": "The Iron Bell", "hp": 2.6, "size": 1.35, "glass": 2, "tint": Color(0.78, 0.88, 1.0),
		"says": "If you hear a bell and it isn't one of ours, that's the Iron Bell. Wait until it comes out of its shell."},
	15: {"k": "moth", "name": "The Lamp Drinker", "hp": 4.0, "size": 1.6, "glass": 2, "tint": Color(0.92, 0.74, 1.0),
		"says": "The big one is called the Lamp Drinker. Osk at Heron Point lost three lamps to it. Keep something that shoots up near the door."},
	17: {"k": "bellcrab", "name": "The Wreck's Herald", "hp": 3.0, "size": 1.42, "glass": 3, "tint": Color(1.0, 0.70, 0.82),
		"says": "One of them walks ahead of the wreck and rings for it. If the Herald is here, the rest isn't far behind."},
	19: {"k": "urchin", "name": "Grandfather Spines", "hp": 6.0, "size": 1.8, "glass": 3, "tint": Color(0.86, 0.80, 1.0),
		"says": "Grandfather Spines has been down there longer than I've been up here. Forty years. Send it home gently, if you can. If you can't, just send it home."},
	23: {"k": "skipper", "name": "Quicksilver", "hp": 5.0, "size": 1.5, "glass": 2, "tint": Color(0.80, 0.92, 1.0),
		"says": "One of them has outrun every net on this coast. Quicksilver. If you get a bell on it, don't waste the second."},
	26: {"k": "buoy", "name": "The Harbour Mine", "hp": 3.4, "size": 1.35, "glass": 2, "tint": Color(1.0, 0.78, 0.72),
		"says": "The biggest buoy used to mark the harbour mouth. Everybody steered by it. Nobody should go near it now."},
	29: {"k": "bellcrab", "name": "The Drowned Bell", "hp": 4.0, "size": 1.5, "glass": 3, "tint": Color(0.72, 0.94, 0.90),
		"says": "That's the bell from the Drowned Light. I'd know the note anywhere. I'd like it back."},
	31: {"k": "moth", "name": "The Pale Queen", "hp": 6.0, "size": 1.8, "glass": 3, "tint": Color(1.0, 0.94, 0.86),
		"says": "They follow a white one. The Pale Queen. Bring her down and the rest won't know where to go."},
	33: {"k": "stalker", "name": "Long Patience", "hp": 3.4, "size": 1.35, "glass": 3, "tint": Color(0.82, 0.78, 1.0),
		"says": "One of them has been under the Landing for eleven days. I've been dropping stones on it. It hasn't moved. Long Patience, I call it."},
	36: {"k": "wreckback", "name": "The Old Marigold", "hp": 2.0, "size": 1.2, "glass": 4, "tint": Color(1.0, 0.86, 0.66),
		"says": "I know that hull. The Marigold. My brother fished off her. He got out. She didn't."},
	38: {"k": "stalker", "name": "The Reaper of the Bar", "hp": 4.4, "size": 1.5, "glass": 4, "tint": Color(0.72, 0.82, 1.0),
		"says": "The pilots used to leave a coin on the bar for this one. It never took the coins."},
	43: {"k": "stormwing", "name": "The Weathercock", "hp": 3.6, "size": 1.35, "glass": 4, "tint": Color(1.0, 0.86, 0.62),
		"says": "It sat on the chimney of the Drowned Light for a year, turning round with the wind. People set their boats by it. That was a mistake."},
	45: {"k": "saltback", "name": "Old Harbour Wall", "hp": 1.8, "size": 1.2, "glass": 4, "tint": Color(0.84, 0.90, 1.0),
		"says": "They built a harbour on that one once. Nobody noticed until the harbour left."},
	47: {"k": "mistbuoy", "name": "Nobody's Mark", "hp": 3.4, "size": 1.35, "glass": 4, "tint": Color(0.80, 1.0, 0.94),
		"says": "A buoy that isn't on any chart, and never in the same place twice. The Navigator would like a word with it."},
	50: {"k": "ragwing", "name": "The Quiet Sail", "hp": 1.8, "size": 1.2, "glass": 5, "tint": Color(0.80, 0.86, 1.0),
		"says": "You don't hear it. That's how you know. Everything else goes quiet first."},
	52: {"k": "crab", "name": "The Doorknocker's Brother", "hp": 16.0, "size": 2.1, "glass": 5, "tint": Color(1.0, 0.72, 0.56),
		"says": "The Doorknocker had a brother. He's bigger, and I've just finished painting the door."},
	53: {"k": "graveeel", "name": "The Undertaker", "hp": 2.4, "size": 1.25, "glass": 5, "tint": Color(0.86, 0.80, 1.0),
		"says": "It follows ships. Not the ones that are sinking. The ones that are going to."},
	56: {"k": "squid", "name": "What It Holds It Keeps", "hp": 2.0, "size": 1.25, "glass": 5, "tint": Color(1.0, 0.80, 0.86),
		"says": "The anchor it carries is from the Marigold's sister. She's still attached, for all I know."},
	58: {"k": "saltback", "name": "The Breakwater", "hp": 2.6, "size": 1.3, "glass": 6, "tint": Color(1.0, 0.84, 0.70),
		"says": "Waves stop when they get to it. So do most things."},
	59: {"k": "ragwing", "name": "The Long Shadow", "hp": 2.6, "size": 1.3, "glass": 6, "tint": Color(0.94, 0.76, 1.0),
		"says": "It flies ahead of Stormhead, the way a pilot boat does. If we're quick it'll have nothing to report."},
	61: {"k": "ramhead", "name": "The Figurehead", "hp": 1.8, "size": 1.15, "glass": 5, "tint": Color(1.0, 0.90, 0.74),
		"says": "One of them still has its gilding. Somebody loved that ship."},
	64: {"k": "glassback", "name": "The Chandelier", "hp": 2.4, "size": 1.30, "glass": 6, "tint": Color(0.86, 0.94, 1.0),
		"says": "It tinkles. That's how you'll know it. It used to hang in the town hall, Pell says, before it learned to walk."},
	65: {"k": "bellcrab", "name": "The Sexton", "hp": 6.0, "size": 1.55, "glass": 6, "tint": Color(0.80, 0.90, 0.86),
		"says": "There's one that walks in time to the bell. Pell calls it the Sexton. It locks up after the others."},
	66: {"k": "suit", "name": "Number Nine", "hp": 4.0, "size": 1.35, "glass": 6, "tint": Color(1.0, 0.86, 0.72),
		"says": "Pell's old crew had eight suits, numbered on the collar. This one has a nine on it."},
	70: {"k": "squid", "name": "The Harbour Master", "hp": 2.4, "size": 1.30, "glass": 7, "tint": Color(0.84, 0.86, 1.0),
		"says": "It decides who may leave. It has never once decided that anybody may."},
	72: {"k": "kelpwife", "name": "Grandmother Wrack", "hp": 2.2, "size": 1.20, "glass": 7, "tint": Color(0.88, 1.0, 0.84),
		"says": "The oldest of them. The boats used to leave her a loaf on the last rock. I'd leave her one now if I thought she'd stop for it."},
	73: {"k": "glassback", "name": "The Black Mirror", "hp": 3.0, "size": 1.40, "glass": 7, "tint": Color(0.72, 0.68, 0.92),
		"says": "Don't look into that one. You see yourself, and you're holding a lamp, and it's out."},
	75: {"k": "strider", "name": "The Town Gate", "hp": 1.5, "size": 1.10, "glass": 8, "tint": Color(1.0, 0.94, 0.80),
		"says": "There's writing over the arch it carries. Pell can read it. \"All boats home.\""},
	76: {"k": "ragwing", "name": "Evensong", "hp": 2.4, "size": 1.25, "glass": 7, "tint": Color(0.90, 0.82, 1.0),
		"says": "It comes over when the bell stops, and for as long as it's overhead you can't hear anything at all."},
	78: {"k": "ramhead", "name": "The Perseverance", "hp": 3.0, "size": 1.30, "glass": 8, "tint": Color(0.96, 0.84, 1.0),
		"says": "That's the whole bow of the Perseverance. Sixty men. I used to signal her in."},
	79: {"k": "strider", "name": "The Steeple", "hp": 1.8, "size": 1.18, "glass": 8, "tint": Color(0.86, 0.92, 1.0),
		"says": "It has the church on its back. If the bell's in it, that explains a good deal."},
	81: {"k": "sealserpent", "name": "White Margaret", "hp": 2.0, "size": 1.20, "glass": 8, "tint": Color(1.0, 1.0, 1.0),
		"says": "The harpooners called that one White Margaret. She's older than the station. She used to let the children slide down her."},
	83: {"k": "spikemine", "name": "The Compass Rose", "hp": 3.2, "size": 1.35, "glass": 8, "tint": Color(1.0, 0.86, 0.80),
		"says": "The big one has a compass set in it, and it points at us. I've moved about the island to check."},
	86: {"k": "pursebeast", "name": "The Collection Plate", "hp": 2.0, "size": 1.25, "glass": 9, "tint": Color(1.0, 0.92, 0.72),
		"says": "It used to sit by the door of the church at Low Wick with its mouth open. Everybody put a penny in. Nobody counted the pennies."},
	90: {"k": "kingfisher", "name": "The Three O'Clock", "hp": 4.0, "size": 1.50, "glass": 9, "tint": Color(0.80, 1.0, 0.95),
		"says": "It came out of the town clock. Three o'clock, on the dot, and everybody would look up."},
	94: {"k": "treelobster", "name": "The Orchard", "hp": 1.6, "size": 1.18, "glass": 9, "tint": Color(0.92, 0.86, 1.0),
		"says": "If you see the Marigold in one of those bottles, tell me. Don't break that one."},
	97: {"k": "drillmole", "name": "Old Shaft", "hp": 3.0, "size": 1.35, "glass": 9, "tint": Color(0.86, 0.86, 1.0),
		"says": "They dug tin under this bay in my grandfather's day. They always said there was one more digging than there were men."},
	99: {"k": "graveeel", "name": "The Pilot's Shroud", "hp": 3.4, "size": 1.35, "glass": 10, "tint": Color(0.80, 0.90, 1.0),
		"says": "It wears a pilot's flag. It took it off him. He'd want it back."},
	102: {"k": "lacemoth", "name": "The Trousseau", "hp": 4.6, "size": 1.60, "glass": 10, "tint": Color(1.0, 0.96, 0.98),
		"says": "That's a wedding veil, if you look. I'm not asking."},
	103: {"k": "wickrat", "name": "Nib", "hp": 7.0, "size": 1.60, "glass": 10, "tint": Color(0.92, 0.84, 1.0),
		"says": "There's a head thief. He's called Nib. He leaves a note. The note says: thank you."},
	107: {"k": "cloudram", "name": "The Fifth of November", "hp": 2.0, "size": 1.25, "glass": 10, "tint": Color(0.84, 0.90, 1.0),
		"says": "There was a storm on the fifth of November the year I was married. I know its face."},
	110: {"k": "pursebeast", "name": "The Lion's Share", "hp": 2.6, "size": 1.35, "glass": 11, "tint": Color(1.0, 0.84, 0.60),
		"says": "That one works for the raiders. It has a ribbon on."},
	113: {"k": "raiddiver", "name": "Copper Tom", "hp": 4.6, "size": 1.30, "glass": 11, "tint": Color(1.0, 0.86, 0.70),
		"says": "Pell knows him. They trained together. Pell says he always did hold his breath to make a point."},
	114: {"k": "treelobster", "name": "The Off Licence", "hp": 2.0, "size": 1.25, "glass": 11, "tint": Color(1.0, 0.92, 0.80),
		"says": "Every bottle on that one is out of a real pub. The storms in it are only half the trouble."},
	117: {"k": "strider", "name": "The Lychgate", "hp": 2.2, "size": 1.22, "glass": 12, "tint": Color(0.90, 0.90, 1.0),
		"says": "It has the roof from over the churchyard gate. We used to shelter under that, waiting for the rain to stop."},
	118: {"k": "ramhead", "name": "All Hands", "hp": 4.0, "size": 1.35, "glass": 12, "tint": Color(1.0, 0.90, 0.82),
		"says": "Read the name on it if you can. It isn't one ship. It's a bit of all of them."},
}

# What to say on the morning after a lost night about whatever got through the most
const LESSONS := {
	"fly": "Harpoons, Fog Bells and anything thrown in an arc go under what flies. Beacon Lamps, Watchtowers and Prism Towers reach it, and a Net Caster pulls it down to where everything can. Put more of those near the door, or swap a Harpoon for one.",
	"crab": "They come in crowds. Fog Bells hold a crowd still, and an Anchor Mortar hits all of it at once.",
	"urchin": "They roll when they are hurt. Stun them with a Fog Bell, and hit them hard while they are held.",
	"bellcrab": "Their armour turns harpoons. Beacon Lamps burn straight through it.",
	"boss": "It is slow. Put everything you have along the South Road, and Fog Bells where it stops to slam.",
	"skipper": "They are quicker than anything you can aim. Fog Bells and Net Casters stop them.",
	"raider": "Sink their boats before they land: Anchor Mortars do double damage to them. Click a burning defence to have it put out.",
	"buoy": "Shoot them early, while they are among their friends and far from your defences.",
	"stalker": "Nothing can aim at it under the water unless a Fog Bell or a flare finds it. Put a bell by the water.",
	"wreckback": "It is very tough and very slow. Start hitting it as far out as you can: Anchor Mortars and Beacon Lamps.",
	"brig": "She stands off in the channel and fires from there. Anchor Mortars do double damage to ships: put them on the Skerries, in the south-east.",
	"flagship": "She never comes ashore. Anchor Mortars and Beacon Lamps on the Skerries, in the south-east, all round the channel.",
	"captain": "He walks slowly. Keep Fog Bells and Beacon Lamps near the end of the road for him.",
	"saltback": "Nothing slows it down, so start early: Beacon Lamps, Prism Towers and Anchor Mortars along its whole way.",
	"mistbuoy": "Its mist hides what walks beside it. Beacon Lamps and Prism Towers burn the mist off, and so does a flare.",
	"graveeel": "It swims in unseen. Fog Bells, Beacon Lamps and Prism Towers find it under the water: put some on the west side.",
	"ramhead": "It rears up before it runs. A Fog Bell or a Tide Engine catches it off balance, and while it is down everything hurts it more.",
	"glassback": "Light runs off it. Harpoons and Anchor Mortars break it, and a mortar catches the splinters as well.",
	"splinter": "They come out of the Glassbacks. Break those further out, and keep a Fog Bell or an Anchor Mortar near the door for what is left.",
	"suit": "It gets up again unless a light finishes it on the ground. Put a Beacon Lamp or a Prism Tower wherever your Harpoons knock them down.",
	"kelpwife": "She mends everything round her. Click your Harpoons and set them to go for the toughest, so that she goes first.",
	"strider": "It wades in from the north-west and climbs onto the West Causeway. Anything can hit it, Watchtowers too: put what you have round the great round platform.",
	"firstkeeper": "Break the crystal off him with Harpoons and Anchor Mortars, then let the lamps burn. Everything along the West Causeway counts, and holding the lighthouse beam on him counts most.",
	"squid": "It holds one defence at a time. Keep others close enough to shoot it off.",
	"sealserpent": "Its breath freezes whatever stands beside its way. Lamps hurt it half as much again: put a Beacon Lamp or a Prism Tower where it comes ashore.",
	"spikemine": "Shoot it early, a long way from your defences. Harpoons and Anchor Mortars.",
	"jestercrab": "It hops out of the way of single shots. Fog Bells, Beacon Lamps, Prism Towers and nets catch it every time.",
	"pursebeast": "Slow, tough and armoured. Beacon Lamps and Prism Towers, and set your Harpoons to go for the toughest.",
	"pipecroc": "Everything near it hurries. A Fog Bell or a Tide Engine stops the tune: put one half way along the road.",
	"treelobster": "Break its bottles far out, where there is nothing for the storms to hit: Anchor Mortars and long Harpoons.",
	"drillmole": "Nothing can aim at it under the ground. A Fog Bell or a flare brings it up.",
	"waxseal": "Click a sealed defence to send the Keeper with his hammer. Better still, stop it before it gets there: it is slow when a net has it.",
	"inkwell": "It outranges what stands close to the road. Tide Engines wash the ink off, and Harpoons reach it first.",
	"wickrat": "Very quick. Fog Bells, nets, and a Prism Tower near the door.",
	"cook": "He never stops running. Nets and Fog Bells stop him, and a Tide Engine puts out what he lights.",
	"raiddiver": "He comes up out of the water and hooks a defence. A Fog Bell shakes him off. Keep one near the beach.",
	"cloudram": "Light does it no good at all. Lamps and Prism Towers. What is on a wire gets a shock.",
	"whale": "Break the ice first: Harpoons, Watchtowers and Anchor Mortars on the west side, near the round platform. Then the lamps.",
	"puppeteer": "Nothing hurts him while his crabs dance. Fog Bells and lamps along the West Causeway, for the crabs.",
	"walkingtree": "A Net Caster makes it stop. Put two on the North Road, and burn it from the Skerries inwards.",
	"organfish": "Lamps, bells and Prism Towers do not mind the music. Save the flares for when it stops for breath.",
	"serpent": "She stays in the water, west and then east. Everything near the shore counts, and so does the lighthouse beam.",
	"moonammonite": "Every moon you put out makes it softer. Watch which way the tide sends the others.",
	"galebird": "Ring at it. A Fog Bell in reach of the Gale Road brings it down to where everything can hit it.",
	"lionship": "Watchtowers, Beacon Lamps and Prism Towers on the Skerries, for the balloon. Then Anchor Mortars for the ship.",
	"liondeck": "Anchor Mortars do double damage to ships. Put them on the Skerries.",
	"steamer": "Iron sticks to it. Lamps, bells and Prism Towers near the beach, and hold your flares until it drops its load.",
	"falselight": "Shot for the lamp, light for the tower, everything for the shell. You need all of it along the South Road.",
}

# The bosses: k = the creature, hint = what is said on the morning, button = what lighting the lamps is called, title and line = what comes
# up when it does, sound = the colour of that
const BOSS := {
	20: {"k": "boss", "hint": "Something huge stirs off the South Road. Prepare everything.", "button": "Face the Deep", "title": "The Deep Rises", "line": "The One-Clawed Wreck comes ashore", "col": Color(0.72, 0.52, 1.0)},
	40: {"k": "flagship", "hint": "Three masts off the Skerries. Prepare everything.", "button": "Face the Queen", "title": "The Cinder Queen", "line": "She is coming up the channel", "col": Color(1.0, 0.5, 0.2)},
	60: {"k": "hollow", "hint": "A dark light in the west, and it is coming closer. Prepare everything.", "button": "Bring It Down", "title": "The Hollow Light", "line": "Stormhead has come down the Gale Road", "col": Color(0.55, 0.98, 0.90)},
	80: {"k": "firstkeeper", "hint": "Something very tall is standing in the sea to the north. Prepare everything.", "button": "Light the Way", "title": "The First Keeper", "line": "He is wading in from the north, looking for a lamp", "col": Color(0.72, 0.52, 1.0)},
	84: {"k": "whale", "hint": "A long, slow note from the west, and the clink of chains. Look to the Swell.", "button": "Break the Ice", "title": "The Chained Whale", "line": "She is coming up the Swell, hung with dead lamps", "col": Color(0.62, 0.88, 1.0)},
	88: {"k": "puppeteer", "hint": "Somebody is clapping, a long way off, very slowly. Look to the West Causeway.", "button": "Curtain Up", "title": "The Puppeteer", "line": "He has brought his crabs, and they are all dancing", "col": Color(0.92, 0.72, 1.0)},
	92: {"k": "walkingtree", "hint": "There is one tree too many on the northern terrace. Look to the North Road.", "button": "Stand Your Ground", "title": "The Tree That Walked", "line": "It is coming down the North Road, asleep", "col": Color(0.78, 0.92, 0.55)},
	96: {"k": "organfish", "hint": "Thirteen pipes, tuning up under the water. Look to the Landing.", "button": "Face the Music", "title": "The Pipe Organ", "line": "Nothing fires straight while it plays", "col": Color(1.0, 0.86, 0.50)},
	100: {"k": "serpent", "hint": "She is out there in the dark with her lamp out. Every defence near the water. Break the net.", "button": "Bring Her Home", "title": "The Lighthouse Serpent", "line": "Break the net. Do not stop until it is off her", "col": Color(0.55, 0.95, 0.92)},
	104: {"k": "moonammonite", "hint": "Two moons at breakfast, and one of them low down in the west. Look to the Golden Tree.", "button": "Put Out the Moons", "title": "The Moon Shell", "line": "It has four moons, and none of them is ours", "col": Color(0.78, 0.84, 1.0)},
	108: {"k": "galebird", "hint": "Every weathercock on the island is pointing at the sky. Ring something.", "button": "Hold On to Something", "title": "The Weather Bird", "line": "It cannot bear a bell", "col": Color(0.88, 0.94, 1.0)},
	112: {"k": "lionship", "hint": "There is a lion in the clouds over the Skerries. Point everything you can upwards.", "button": "Look Up", "title": "The Lion of the Air", "line": "The raiders have learned to fly", "col": Color(1.0, 0.5, 0.2)},
	116: {"k": "steamer", "hint": "All the cutlery is pointing east. Look to the Landing.", "button": "Hold On to Your Buttons", "title": "The Magnet Steamer", "line": "Iron sticks to it. Wait until it drops its load", "col": Color(1.0, 0.5, 0.2)},
	120: {"k": "falselight", "hint": "It is sitting off the south islet with its lamp lit. It does not flicker.", "button": "Light the Lamp", "title": "The False Light", "line": "Shoot the lamp off it", "col": Color(1.0, 0.86, 0.55)},
}
static func boss(d: int) -> Dictionary:
	return BOSS.get(d, {}) if not LongWatch.on(d) else LongWatch.boss(d)

static func lesson(kind: String) -> String:
	var s: String = LESSONS.get("fly" if G.ENEMIES[kind].fly else kind, "")
	return s + Armoury.also(kind) if s != "" else ""

static func named(d: int) -> Dictionary:
	return NAMED.get(d, {}) if not LongWatch.on(d) else LongWatch.named(d)

static func info(d: int) -> Dictionary:
	if LongWatch.on(d):
		return LongWatch.info(d)
	return NIGHTS.get(d, {"name": "Night %d" % d, "mods": [], "k": 1.0, "brief": ""})

static func has(d: int, mod: String) -> bool:
	return mod in info(d).mods

static func mods(d: int) -> Array:
	return info(d).mods

static func mod_names(d: int) -> String:
	var out: Array = []
	for m in mods(d):
		if not m in ["calm", "boss", "queen", "hollow", "keeper"] and not (d > 80 and m == str(boss(d).get("k", ""))):
			out.append(MODS[m].name)
	return ", ".join(out)

# the painting shown with the Keeper's dusk briefing
static func image(d: int) -> String:
	if LongWatch.on(d):
		var k := str(boss(d).get("k", ""))
		return {"": info(d).scene, "boss": "boss_night", "hollow": "hollow_light", "whale": "late_whale", "puppeteer": "late_puppeteer", "walkingtree": "late_tree", "organfish": "late_organ", "moonammonite": "late_moon",
			"galebird": "late_bird", "lionship": "late_lion", "steamer": "late_steamer"}[k]
	var m: Array = mods(d)
	if d in [42, 50, 53, 57]:
		return {42: "golden_tree", 50: "west_winds", 53: "west_winds", 57: "west_winds"}[d]
	if d > 80:
		# the islands these chapters go to, and what came out of them
		if d in LATE_SCENES:
			return LATE_SCENES[d]
		for row in [[84, "winter_station"], [88, "pearl_theatre"], [92, "mangrove_lookout"], [96, "whale_house"], [100, "pear_tree"], [104, "moon_well"], [108, "round_window"], [112, "raiders_cove"], [116, "salvage_yard"]]:
			if d <= row[0]:
				return row[1]
		return "false_light"
	if G.is_boss(d) and d > 20:
		return {40: "cinder_queen", 60: "hollow_light"}.get(d, "first_keeper")
	if d in [64, 66, 73, 76, 79]:
		return {64: "north_night", 66: "drowned_town", 73: "north_night", 76: "drowned_town", 79: "north_night"}[d]
	for k in ["boss", "calm", "raiders", "storm", "fog", "snuffers", "spring", "swarm", "ironshell", "fires", "blackout"]:
		if k in m:
			return {"boss": "boss_night", "calm": "island_sunset", "raiders": "stranger_panels", "storm": "fort_night",
				"fog": "boat_fog", "snuffers": "defence_dusk", "spring": "tides", "swarm": "night_one", "ironshell": "fort_night",
				"fires": "stranger_panels", "blackout": "fort_night"}[k]
	if d > 3 * G.CHAPTER_DAYS:
		return "north_arch" if d < 70 else "north_night"
	if d > 2 * G.CHAPTER_DAYS:
		return "golden_tree" if d < 50 else "west_winds"
	if d > G.CHAPTER_DAYS:
		return NIGHTS[d].get("scene", "dusk_sea") if NIGHTS.has(d) else "dusk_sea"
	if d == 3:
		return "tides"
	if d == 5:
		return "dusk_sea"
	return "night_one"

const LATE_SCENES := {84: "late_whale", 88: "late_puppeteer", 92: "late_tree", 96: "late_organ", 100: "serpent_netted", 104: "late_moon", 108: "late_bird", 112: "late_lion", 116: "late_steamer", 120: "false_light", 91: "island_sunset", 105: "island_sunset"}

const SRC_NAMES := {"harpoon": "Harpoons", "bell": "Fog Bells", "lamp": "Beacon Lamps", "watch": "Watchtowers",
	"mortar": "Anchor Mortars", "net": "Net Casters", "prism": "Prism Towers", "wave": "Tide Engines", "burst": "Bursting buoys",
	"sling": "Pebble Slings", "kelp": "Stinging weed", "kettle": "Big Kettles", "crane": "Salvage Cranes", "pots": "Lobster Pots", "barrel": "Barrels", "rod": "Storm Rods", "kites": "Fighting Kites", "horn": "Foghorns",
	"ice": "Ice Houses", "lance": "Crystal Lances", "tin": "Tin crabs", "firefly": "Fireflies", "burnglass": "Burning Glasses", "clock": "Slow Clocks", "thunder": "Old Thunderer",
	"beam": "Lighthouse beam", "flare": "Signal flares", "storm": "Lightning", "tide": "The turning tide", "serpent": "The Serpent"}
