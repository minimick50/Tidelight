class_name Nights
extends RefCounted
# Every night of chapters 1 to 3, designed: a name, what the Keeper says at dusk, and what makes it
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
#   boss      the One-Clawed Wreck, the Cinder Queen, or the Hollow Light
#   fires     (chapter 2) every raider carries two fire pots, and fires burn longer
#   blackout  (chapter 2) no lighthouse beam. Lit road lanterns are worth more to the defences beside them
#   gale      (chapter 3) wind from the west: flyers are faster, walkers slower, and it blows road lanterns out
# From chapter 2 on, nights choose their own mixture of creatures: "mix" is how often each one is picked, "must" is
# one that is always there.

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
	"hollow": {"name": "The Hollow Light", "icon": "enemy", "desc": "It flies in along the Gale Road in the last wave, too high for anything but Beacon Lamps, Prism Towers, Net Casters and Watchtowers. When it is half beaten it comes down low, and everything can reach it."},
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
	10: {"name": "The Test", "mods": ["fog"], "k": 1.0,
		"brief": "The west causeway is open now, and the fog's thick. They'll test everything we've built. Spread the defences out."},
	11: {"name": "Beacon Night", "mods": ["fog"], "k": 1.0,
		"brief": "Fog again, but the new Beacon Lamp burns straight through it. Put one where the fog hurts most."},
	12: {"name": "Ironshells", "mods": ["ironshell"], "k": 1.0,
		"brief": "Armoured Bell Crabs, and every shell is harder tonight. Harpoons glance off. The lamp's fire and the beam don't."},
	13: {"name": "Thunderhead", "mods": ["storm"], "k": 1.0,
		"brief": "A real storm. The new Storm Watchtower can shoot down anything that flies, and the lightning will help us."},
	14: {"name": "Spring Tide, Moth Night", "mods": ["spring", "snuffers"], "k": 1.0,
		"brief": "Spring tide, and lantern moths. Some of them go for the road lanterns first. If one goes dark, click it and the girl will run out and relight it."},
	15: {"name": "The Long Dark", "mods": ["snuffers", "fog"], "k": 1.0,
		"brief": "Fog and moths together. Keep the road lanterns burning: the creatures run faster in the dark."},
	16: {"name": "Crab Run in the Rain", "mods": ["swarm", "storm"], "k": 1.0,
		"brief": "A crab run in a storm. The lightning is on our side tonight."},
	17: {"name": "Black Water", "mods": ["ironshell", "raiders"], "k": 1.0,
		"brief": "Hard shells again. And there's a ship out there with its sails burning. It isn't coming in. Not tonight."},
	18: {"name": "Storm and Fire", "mods": ["storm", "snuffers", "raiders"], "k": 1.0,
		"brief": "Storm, moths, and those burning sails again. Whoever they are, they carry fire, not light."},
	19: {"name": "The Last Quiet", "mods": ["fog", "snuffers"], "k": 1.0,
		"brief": "Something huge is moving under the water. Everything comes tonight. Tomorrow, it comes itself."},
	20: {"name": "The One-Clawed Wreck", "mods": ["boss"], "k": 1.0,
		"brief": "It's here. Keep the light burning, whatever happens."},

	# ---------- chapter 2: Sails in the Dark ----------
	21: {"name": "The Morning After", "mods": ["calm"], "k": 0.0,
		"brief": "Nothing in the water tonight, and I don't like it. There were three sets of burning sails off the Skerries at sunset. Three."},
	22: {"name": "Sails in the Dark", "mods": [], "k": 0.92, "mix": {"rowboat": 2.6, "skipper": 2.4, "crab": 2.0, "urchin": 1.0}, "must": "rowboat",
		"brief": "They're coming in. Small boats, up the Landing. Sink one before it touches the beach and nobody gets out. If they do land, they'll put fire to the defences. Click a burning one and I'll run and put it out."},
	23: {"name": "White Water", "mods": ["storm"], "k": 1.18, "mix": {"skipper": 5.0, "crab": 1.6, "urchin": 1.2, "bellcrab": 0.6},
		"brief": "Skippers ride in on weather like this. They're quick as anything in the water and not much slower out of it. Bells, and lots of them."},
	24: {"name": "Fire in the Fog", "mods": ["fog"], "k": 1.00, "mix": {"rowboat": 3.0, "crab": 1.8, "bellcrab": 1.4, "skipper": 1.4}, "must": "rowboat",
		"brief": "Fog, and boats in it. You'll see their torches before you see them."},
	25: {"name": "Cast the Nets", "mods": ["snuffers"], "k": 0.95, "mix": {"moth": 2.4, "skipper": 3.4, "crab": 1.6, "urchin": 1.0},
		"brief": "Fast ones and flying ones. I've finished the Net Caster. It holds the fast ones still, and it brings the flying ones down to where a harpoon can reach."},
	26: {"name": "Buoys Adrift", "mods": [], "k": 1.62, "mix": {"buoy": 2.6, "crab": 2.4, "bellcrab": 2.6, "skipper": 1.2, "urchin": 1.4}, "must": "buoy",
		"brief": "Somebody's cut the channel buoys loose, and something has moved in under them. They burst. Shoot them while they're far away from us and close to their friends. The big shells walk behind, where it's safe."},
	27: {"name": "The Long Crab Run", "mods": ["swarm"], "k": 1.55, "mix": {"crab": 7.0, "buoy": 1.0, "skipper": 1.4, "bellcrab": 1.6, "moth": 0.6}, "must": "buoy",
		"brief": "Another crab run, with a few of those buoys mixed in, and moths over the top of them. One buoy in the middle of a crowd would do half our work for us."},
	28: {"name": "The Spring Boats", "mods": ["spring", "fires"], "k": 1.52, "mix": {"rowboat": 4.0, "skipper": 1.8, "bellcrab": 1.2, "crab": 1.2}, "must": "rowboat",
		"brief": "Spring tide. The water's high enough to bring boats in anywhere, and they've brought twice the fire. I'll have the buckets ready."},
	29: {"name": "Hard Shells, Soft Mud", "mods": ["ironshell"], "k": 1.20, "mix": {"bellcrab": 3.0, "urchin": 2.0, "buoy": 1.4, "crab": 1.4},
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
	40: {"name": "The Cinder Queen", "mods": ["queen"], "k": 1.08, "mix": {"rowboat": 2.0, "skipper": 1.8, "buoy": 1.0, "stalker": 1.0, "brig": 0.8, "bellcrab": 1.0},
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
	55: {"name": "Black Gale", "mods": ["gale", "blackout"], "k": 1.00, "mix": {"stormwing": 1.6, "graveeel": 1.4, "bellcrab": 1.6, "skipper": 1.6, "mistbuoy": 1.0, "crab": 1.4}, "must": "graveeel",
		"brief": "The gale has taken two panes out of the lamp room. I can mend it by morning, not before. No beam tonight."},
	56: {"name": "Anchors Up", "mods": ["spring"], "k": 0.82, "mix": {"squid": 1.0, "graveeel": 1.2, "stalker": 1.4, "crab": 1.8, "bellcrab": 1.2}, "must": "squid",
		"brief": "Spring tide, and something down there has pulled up its anchor and brought it along. It takes hold of one defence and keeps it shut. Hit it with the others until it lets go."},
	57: {"name": "Everything That Flies", "mods": ["gale", "snuffers"], "k": 1.10, "mix": {"stormwing": 2.4, "ragwing": 1.4, "moth": 2.6, "crab": 0.8}, "must": "ragwing",
		"brief": "Look up tonight. Then keep looking up."},
	58: {"name": "The Siege", "mods": ["fog", "fires"], "k": 1.10, "mix": {"brig": 1.6, "rowboat": 2.0, "saltback": 1.4, "mistbuoy": 1.6, "squid": 0.8, "bellcrab": 1.0}, "must": "squid",
		"brief": "Ships, shells, mist and fire, all at once. If the lighthouse were a harbour town, this is the night they'd write songs about."},
	59: {"name": "Before the Light", "mods": ["storm", "snuffers"], "k": 1.12, "mix": {"ragwing": 1.0, "stormwing": 1.6, "graveeel": 1.4, "saltback": 1.2, "squid": 0.8, "mistbuoy": 1.0, "crab": 1.4}, "must": "ragwing",
		"brief": "There's a light out in the west that isn't a light. It went on at Stormhead the night I left, and I've been pretending not to see it for forty years. It's coming tomorrow."},
	60: {"name": "The Hollow Light", "mods": ["hollow"], "k": 1.05, "mix": {"stormwing": 1.4, "moth": 1.6, "graveeel": 0.8, "crab": 1.8, "bellcrab": 1.2, "skipper": 1.2, "mistbuoy": 0.6},
		"brief": "That's Stormhead. That's my lighthouse. It learned to fly, and it's coming home. We are going to bring it down as gently as we can, and then I'm going to light it again."},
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
}

# What to say on the morning after a lost night about whatever got through the most
const LESSONS := {
	"fly": "Only Beacon Lamps, Watchtowers and Prism Towers can hit what flies, and a Net Caster pulls it down to where everything can. Put more of those near the door, or swap a Harpoon for one.",
	"crab": "They come in crowds. Fog Bells hold a crowd still, and an Anchor Mortar hits all of it at once.",
	"urchin": "They roll when they are hurt. Stun them with a Fog Bell, and hit them hard while they are held.",
	"bellcrab": "Their armour turns harpoons. Beacon Lamps burn straight through it.",
	"boss": "It is slow. Put everything you have along the South Road, and Fog Bells where it stops to slam.",
	"skipper": "They are quicker than anything you can aim. Fog Bells and Net Casters stop them.",
	"raider": "Sink their boats before they land: Anchor Mortars do double damage to them. Click a burning defence to have it put out.",
	"buoy": "Shoot them early, while they are among their friends and far from your defences.",
	"stalker": "Nothing can aim at it under the water unless a Fog Bell or a flare finds it. Put a bell by the water.",
	"wreckback": "It is very tough and very slow. Start hitting it as far out as you can: Anchor Mortars and Beacon Lamps.",
	"captain": "He walks slowly. Keep Fog Bells and Beacon Lamps near the end of the road for him.",
	"saltback": "Nothing slows it down, so start early: Beacon Lamps, Prism Towers and Anchor Mortars along its whole way.",
	"mistbuoy": "Its mist hides what walks beside it. Beacon Lamps and Prism Towers burn the mist off, and so does a flare.",
	"graveeel": "It swims in unseen. Fog Bells, Beacon Lamps and Prism Towers find it under the water: put some on the west side.",
	"squid": "It holds one defence at a time. Keep others close enough to shoot it off.",
}

static func lesson(kind: String) -> String:
	return LESSONS.get("fly" if G.ENEMIES[kind].fly else kind, "")

static func named(d: int) -> Dictionary:
	return NAMED.get(d, {})

static func info(d: int) -> Dictionary:
	return NIGHTS.get(d, {"name": "Night %d" % d, "mods": [], "k": 1.0, "brief": ""})

static func has(d: int, mod: String) -> bool:
	return mod in info(d).mods

static func mods(d: int) -> Array:
	return info(d).mods

static func mod_names(d: int) -> String:
	var out: Array = []
	for m in mods(d):
		if not m in ["calm", "boss", "queen", "hollow"]:
			out.append(MODS[m].name)
	return ", ".join(out)

# the painting shown with the Keeper's dusk briefing
static func image(d: int) -> String:
	var m: Array = mods(d)
	if d in [42, 50, 53, 57]:
		return {42: "golden_tree", 50: "west_winds", 53: "west_winds", 57: "west_winds"}[d]
	if G.is_boss(d) and d > 20:
		return "cinder_queen" if d == 40 else "hollow_light"
	for k in ["boss", "calm", "raiders", "storm", "fog", "snuffers", "spring", "swarm", "ironshell", "fires", "blackout"]:
		if k in m:
			return {"boss": "boss_night", "calm": "island_sunset", "raiders": "stranger_panels", "storm": "fort_night",
				"fog": "boat_fog", "snuffers": "defence_dusk", "spring": "tides", "swarm": "night_one", "ironshell": "fort_night",
				"fires": "stranger_panels", "blackout": "fort_night"}[k]
	if d > 2 * G.CHAPTER_DAYS:
		return "golden_tree" if d < 50 else "west_winds"
	if d > G.CHAPTER_DAYS:
		return NIGHTS[d].get("scene", "dusk_sea") if NIGHTS.has(d) else "dusk_sea"
	if d == 3:
		return "tides"
	if d == 5:
		return "dusk_sea"
	return "night_one"

const SRC_NAMES := {"harpoon": "Harpoons", "bell": "Fog Bells", "lamp": "Beacon Lamps", "watch": "Watchtowers",
	"mortar": "Anchor Mortars", "net": "Net Casters", "prism": "Prism Towers", "burst": "Bursting buoys",
	"beam": "Lighthouse beam", "flare": "Signal flares", "storm": "Lightning", "tide": "The turning tide"}
