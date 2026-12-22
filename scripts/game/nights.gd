class_name Nights
extends RefCounted
# Every night of chapter 1, designed: a name, what the Keeper says at dusk, and what makes it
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
#   boss      the One-Clawed Wreck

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
}

const NIGHTS := {
	1: {"name": "The First Night", "mods": [], "k": 1.0,
		"brief": "Crabs will come up the South Road from the beach. Keep them off the lighthouse door. The beam will help, a little."},
	2: {"name": "Shell Run", "mods": ["swarm"], "k": 0.9,
		"brief": "The little ones are running tonight: lots of small, quick crabs. I've packed a second signal flare. Light one when they bunch up near the door."},
	3: {"name": "The Flats Dry Out", "mods": [], "k": 1.0,
		"brief": "The tidal flats are open. Watch the tide: at low tide they cut across the mud and climb up at the foot of the ridge."},
	4: {"name": "Bells in the Fog", "mods": ["fog"], "k": 0.95,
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
}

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
		if m != "calm" and m != "boss":
			out.append(MODS[m].name)
	return ", ".join(out)

# the painting shown with the Keeper's dusk briefing
static func image(d: int) -> String:
	var m: Array = mods(d)
	for k in ["boss", "calm", "raiders", "storm", "fog", "snuffers", "spring", "swarm", "ironshell"]:
		if k in m:
			return {"boss": "boss_night", "calm": "island_sunset", "raiders": "stranger_panels", "storm": "fort_night",
				"fog": "boat_fog", "snuffers": "defence_dusk", "spring": "tides", "swarm": "night_one", "ironshell": "fort_night"}[k]
	if d == 3:
		return "tides"
	if d == 5:
		return "dusk_sea"
	return "night_one"

const SRC_NAMES := {"harpoon": "Harpoons", "bell": "Fog Bells", "lamp": "Beacon Lamps", "watch": "Watchtowers",
	"beam": "Lighthouse beam", "flare": "Signal flares", "storm": "Lightning", "tide": "The turning tide"}
