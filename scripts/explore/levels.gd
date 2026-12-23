class_name Levels
extends RefCounted
# The places the girl and the seal sail to by day. Each one is a small island level you walk
# around: its ground (shapes stamped into a height grid), the set pieces built in Blender, and
# everything you can find there.
#
# Metres, like the home island: x east, z south (towards the camera), y up.
# Ground shapes:
#   rock   steep-sided island with a rough top (like the home island)
#   beach  gentle dome of sand that slopes into the water
#   flat   level ground at a set height (sandbars, the garden floor)
#   ramp   a path of points with heights, raised as a walkable slope
#   cut    lowers the ground (rock pools, the reflecting pool)
# Item types:
#   salvage, glass, dig, fish, gather   found again on every visit
#   chart, note, key, chest, lantern, pet, relic   found once

const DAY_LEN := 270.0          # seconds of daylight on a trip
const WADE := 0.3               # how deep the girl can wade
const STEP := 0.4               # ground grid spacing

const LIST := ["reef", "wreck", "gulls", "garden", "drowned", "heron", "cove", "kites", "stormhead", "town", "stair", "winter", "theatre", "mangrove"]

# the islands the Keeper talks about so far: the ones of chapter 2 only once it has begun
static func known() -> Array:
	return LIST.filter(func(l): return G.chapter(int(DEFS[l].from_day)) <= G.chapter(int(G.state.get("day", 1))))

static func relics_known() -> Array:
	var ch := G.chapter(int(G.state.get("day", 1)))
	return RELICS.keys().filter(func(r): return ch >= {"mirror": 2, "signals": 2, "windrose": 3, "firstlamp": 3, "tongue": 4, "keystone": 4, "flags": 5, "pearl": 5, "spyglass": 5}.get(r, 1))

const DEFS := {
	"reef": {
		"name": "The Quiet Reef", "scene": "quiet_reef", "from_day": 2, "palette": "tropic", "fog": 0.0,
		"blurb": "Clear water over sunken arches. A drowned buoy-light stands in the lagoon.",
		"arrive": "Turquoise water, white sand, and old stone arches standing in the lagoon. Something glints inside the drowned buoy-light. The sandbar to it only shows at low tide.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(7.0, 0, 20.2), "start": Vector3(4.6, 0, 16.0), "boat_yaw": 200.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(30.0, 0.0, 10.0), Vector3(52.0, 0.0, 16.0)],
		"ground": [
			{"t": "beach", "c": Vector2(1.0, 14.5), "r": Vector2(12.0, 5.2), "h": 0.75, "seed": 1},
			{"t": "beach", "c": Vector2(15.0, 6.5), "r": Vector2(6.8, 7.2), "h": 0.8, "seed": 2, "rot": 0.3},
			{"t": "flat", "c": Vector2(1.4, 6.0), "r": Vector2(2.8, 5.6), "h": 0.0, "seed": 3},
			{"t": "rock", "c": Vector2(1.0, -4.0), "r": Vector2(6.6, 5.0), "h": 1.6, "seed": 4, "flat": 0.2},
			{"t": "rock", "c": Vector2(-17.0, 2.0), "r": Vector2(7.0, 9.0), "h": 3.2, "seed": 5, "flat": 0.15},
			{"t": "rock", "c": Vector2(0.0, -22.5), "r": Vector2(32.0, 4.2), "h": 7.0, "seed": 6, "flat": 0.4},
			{"t": "rock", "c": Vector2(24.0, -12.0), "r": Vector2(5.0, 6.0), "h": 4.5, "seed": 7, "flat": 0.4},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(1.4, 0.0, 5.0), Vector3(1.2, 0.7, 2.4), Vector3(1.0, 1.58, -0.2)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-8.5, 0.45, 13.8), Vector3(-11.5, 1.3, 11.6), Vector3(-13.6, 2.3, 9.2), Vector3(-15.0, 3.18, 6.6)]},
			{"t": "ramp", "w": 3.2, "pts": [Vector3(8.0, 0.62, 14.6), Vector3(11.0, 0.5, 12.6), Vector3(13.4, 0.55, 10.4), Vector3(14.6, 0.7, 8.6)]},
			{"t": "cut", "c": Vector2(15.4, 6.6), "r": Vector2(1.9, 1.4), "h": -0.25},
			{"t": "cut", "c": Vector2(18.6, 2.2), "r": Vector2(1.5, 1.2), "h": -0.2},
			{"t": "cut", "c": Vector2(12.4, 3.0), "r": Vector2(1.3, 1.0), "h": -0.15},
		],
		"pieces": [
			{"k": "buoy_light", "p": Vector3(2.4, 0, -6.4), "rot": 15.0},
			{"k": "arch", "p": Vector3(-3.0, 0, -2.4), "rot": 18.0},
			{"k": "arch", "p": Vector3(9.4, 0, -9.0), "rot": -15.0, "s": 1.2},
			{"k": "arch", "p": Vector3(-6.0, 0, -12.0), "rot": 5.0, "s": 1.4},
			{"k": "arch", "p": Vector3(-24.0, 0, 13.0), "rot": 70.0, "s": 1.1},
			{"k": "pier", "p": Vector3(5.0, 0, 18.4), "rot": 0.0},
			{"k": "tree", "p": Vector3(-18.5, 0, -1.0), "s": 1.2},
			{"k": "tree", "p": Vector3(-20.5, 0, 5.0)},
			{"k": "tree", "p": Vector3(-6.0, 0, 16.4), "s": 0.9},
			{"k": "tree", "p": Vector3(19.5, 0, 9.5), "s": 0.85},
			{"k": "waterfall", "p": Vector3(-8.0, 0, -18.6), "s": 1.0},
			{"k": "waterfall", "p": Vector3(11.0, 0, -18.6), "s": 0.8},
			{"k": "waterfall", "p": Vector3(-17.0, 0, -6.6), "s": 0.6},
			{"k": "coral", "p": Vector3(-4.0, 0, 6.5)}, {"k": "coral", "p": Vector3(6.5, 0, 5.0)},
			{"k": "coral", "p": Vector3(-9.0, 0, 2.5)}, {"k": "coral", "p": Vector3(12.0, 0, -2.0)},
			{"k": "coral", "p": Vector3(-1.0, 0, -15.0)}, {"k": "coral", "p": Vector3(16.0, 0, -6.0)},
			{"k": "coral", "p": Vector3(-12.0, 0, -9.0)}, {"k": "coral", "p": Vector3(4.0, 0, 9.0)},
			{"k": "rocks", "p": Vector3(10.5, 0, 12.0)}, {"k": "rocks", "p": Vector3(-10.0, 0, 17.0)},
			{"k": "rocks", "p": Vector3(20.0, 0, 3.5)}, {"k": "rocks", "p": Vector3(5.0, 0, -9.5)},
		],
		"items": [
			{"id": "reef_chart", "t": "chart", "p": Vector2(3.2, -3.9), "model": "it_chart", "text": "An old chart, dry inside a brass tin in the buoy-light's doorway."},
			{"id": "reef_bottle", "t": "note", "p": Vector2(-2.0, 16.8), "model": "it_bottle", "note": "reef_bottle"},
			{"id": "reef_carving", "t": "note", "p": Vector2(-2.0, -1.0), "model": "it_carving", "note": "reef_carving"},
			{"id": "reef_l1", "t": "lantern", "p": Vector2(-18.2, 5.8)},
			{"id": "reef_l2", "t": "lantern", "p": Vector2(-1.8, -7.2)},
			{"id": "reef_l3", "t": "lantern", "p": Vector2(19.4, 5.6)},
			{"id": "reef_coffer", "t": "chest", "p": Vector2(4.2, -1.6), "model": "it_coffer", "needs_lit": ["reef_l1", "reef_l2", "reef_l3"],
				"locked": "A stone coffer, sealed tight. The carving on the arch might explain it.",
				"loot": {"brass": 40, "glass": 1}, "relic": "clapper"},
			{"id": "reef_hermit", "t": "pet", "p": Vector2(15.6, 7.8), "pet": "hermit"},
			{"t": "gather", "p": Vector2(12.6, 4.4), "model": "wild_urchin"},
			{"t": "gather", "p": Vector2(-9.5, 12.2), "model": "wild_urchin"},
			{"t": "gather", "p": Vector2(16.2, 1.6), "model": "wild_spearcrab"},
			{"t": "salvage", "p": Vector2(8.4, 13.6)}, {"t": "salvage", "p": Vector2(5.2, -2.0)},
			{"t": "salvage", "p": Vector2(-15.2, 3.4)}, {"t": "salvage", "p": Vector2(17.0, 10.0)},
			{"t": "fish", "p": Vector2(-7.0, 18.4), "face": Vector2(0, 1)},
		],
		"random": {"glass": [[1.2, 9.6], [-7.0, 15.2], [18.0, 8.2], [5.6, -6.8], [-19.0, 2.6], [12.0, 15.6], [-3.0, -6.0]], "glass_n": 3,
			"dig": [[-3.0, 12.0], [9.0, 16.0], [14.0, 11.0], [-16.0, 0.2], [0.0, -3.0]], "dig_n": 2},
	},

	"wreck": {
		"name": "The Wreck Shallows", "scene": "boat_fog", "from_day": 4, "palette": "misty", "fog": 0.55,
		"blurb": "A wreck sits in the shallows, ribs full of salvage. Wave crabs skitter in the foam.",
		"arrive": "Fog over grey water, and the broken hull of the supply ship Marigold lying on the sandbank. Its hold can only be reached when the tide is out.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(-6.0, 0, 20.0), "start": Vector3(-4.0, 0, 15.6), "boat_yaw": 160.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(28.0, 0.0, -10.0), Vector3(48.0, 0.0, -26.0)],
		"ground": [
			{"t": "beach", "c": Vector2(-1.0, 14.0), "r": Vector2(13.0, 5.0), "h": 0.6, "seed": 11},
			{"t": "beach", "c": Vector2(2.0, 5.0), "r": Vector2(4.0, 5.5), "h": 0.5, "seed": 12, "rot": -0.3},
			{"t": "flat", "c": Vector2(0.4, -3.0), "r": Vector2(7.4, 2.7), "h": -0.05, "seed": 13, "rot": -0.44},
			{"t": "beach", "c": Vector2(15.0, 2.0), "r": Vector2(6.5, 5.5), "h": 0.55, "seed": 14},
			{"t": "beach", "c": Vector2(-17.0, -5.0), "r": Vector2(6.0, 3.6), "h": 0.5, "seed": 15, "rot": 0.2},
			{"t": "rock", "c": Vector2(-22.0, 10.0), "r": Vector2(4.0, 3.0), "h": 2.0, "seed": 17},
			{"t": "rock", "c": Vector2(21.0, -14.0), "r": Vector2(5.0, 4.0), "h": 3.0, "seed": 18},
			{"t": "rock", "c": Vector2(-6.0, -20.0), "r": Vector2(6.0, 3.0), "h": 2.4, "seed": 19},
			{"t": "ramp", "w": 3.0, "pts": [Vector3(-1.0, 0.55, 12.0), Vector3(1.4, 0.5, 8.0), Vector3(2.0, 0.45, 4.0)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(2.2, 0.4, 3.0), Vector3(1.6, 0.0, 0.6), Vector3(0.8, -0.1, -1.2)]},
			{"t": "ramp", "w": 3.0, "pts": [Vector3(8.0, 0.55, 12.6), Vector3(11.0, 0.5, 9.0), Vector3(13.4, 0.5, 5.6)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-8.0, 0.5, 11.6), Vector3(-11.0, -0.1, 7.0), Vector3(-13.0, -0.15, 2.0), Vector3(-14.6, -0.1, -2.0), Vector3(-16.0, 0.4, -4.4)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-5.4, -0.1, -2.0), Vector3(-9.0, -0.15, -1.6), Vector3(-13.0, -0.15, -0.4)]},
		],
		"pieces": [
			{"k": "hull", "p": Vector3(0.4, 0, -3.0), "rot": 25.0},
			{"k": "mast", "p": Vector3(-13.6, 0, -4.0), "top": Vector2(-20.6, -6.6)},
			{"k": "pier", "p": Vector3(-7.8, 0, 18.4), "rot": 0.0},
			{"k": "rocks", "p": Vector3(-22.0, 0, 6.0)}, {"k": "rocks", "p": Vector3(19.0, 0, 7.0)},
			{"k": "rocks", "p": Vector3(9.0, 0, 15.5)}, {"k": "rocks", "p": Vector3(-14.0, 0, 16.0)},
			{"k": "driftwood", "p": Vector3(4.5, 0, 12.0), "rot": 30.0}, {"k": "driftwood", "p": Vector3(-9.0, 0, 11.5), "rot": -50.0},
			{"k": "driftwood", "p": Vector3(13.0, 0, -1.5), "rot": 80.0},
			{"k": "crates", "p": Vector3(6.4, 0, 2.6)}, {"k": "crates", "p": Vector3(-12.6, 0, -2.6)},
			{"k": "kelp", "p": Vector3(8.0, 0, -9.0)}, {"k": "kelp", "p": Vector3(-6.0, 0, -9.0)}, {"k": "kelp", "p": Vector3(10.0, 0, 8.0)},
			{"k": "kelp", "p": Vector3(-20.0, 0, 0.0)}, {"k": "kelp", "p": Vector3(22.0, 0, 0.0)},
		],
		# the hull walls (the breach on its south side is left open)
		"blocks": [[-6.0, -3.0, 1.0], [-4.4, -5.2, 1.0], [-2.2, -6.4, 1.0], [0.2, -7.4, 1.0], [2.6, -8.4, 1.0], [5.0, -8.8, 1.0],
			[6.8, -7.6, 1.0], [7.0, -5.2, 0.9], [5.8, -2.6, 0.9], [3.6, -0.4, 0.5], [-3.4, 1.2, 0.9], [-5.4, -0.6, 0.9]],
		"items": [
			{"id": "wreck_key", "t": "key", "p": Vector2(-20.6, -6.6), "model": "it_key", "text": "A brass key on a cord, still tied inside the crow's nest. It has an anchor stamped on it: the Captain's key."},
			{"id": "wreck_chest", "t": "chest", "p": Vector2(1.6, -5.0), "model": "it_chest", "needs_key": "wreck_key",
				"locked": "The Captain's chest. Locked, and the lock is stamped with an anchor.",
				"loot": {"brass": 60, "glass": 1, "charts": 1}, "relic": "compass"},
			{"id": "wreck_log1", "t": "note", "p": Vector2(-3.4, 12.6), "model": "it_barrel_note", "note": "wreck_log1"},
			{"id": "wreck_log2", "t": "note", "p": Vector2(-1.4, -2.6), "model": "it_bottle", "note": "wreck_log2"},
			{"id": "wreck_log3", "t": "note", "p": Vector2(-14.2, -4.0), "model": "it_bottle", "note": "wreck_log3"},
			{"id": "wreck_l1", "t": "lantern", "p": Vector2(14.0, 5.6)},
			{"id": "wreck_l2", "t": "lantern", "p": Vector2(-16.0, -7.4)},
			{"id": "wreck_l3", "t": "lantern", "p": Vector2(4.6, 8.6)},
			{"id": "wreck_cache", "t": "chest", "p": Vector2(17.0, -1.6), "model": "it_chest", "needs_lit": ["wreck_l1", "wreck_l2", "wreck_l3"],
				"locked": "A sea chest half buried in the sand, wrapped in fog so thick you can barely see it. Light might burn the fog off.",
				"loot": {"brass": 50, "glass": 2}},
			{"id": "wreck_wavecrab", "t": "pet", "p": Vector2(16.4, 0.6), "pet": "wavecrab"},
			{"t": "gather", "p": Vector2(12.0, 4.6), "model": "wild_spearcrab"},
			{"t": "gather", "p": Vector2(-19.0, -3.0), "model": "wild_urchin"},
			{"t": "salvage", "p": Vector2(2.2, 9.6)}, {"t": "salvage", "p": Vector2(-2.6, -4.2)},
			{"t": "salvage", "p": Vector2(4.2, -6.4)}, {"t": "salvage", "p": Vector2(-12.6, 3.4)},
			{"t": "salvage", "p": Vector2(11.4, 1.0)},
			{"t": "fish", "p": Vector2(19.6, 3.8), "face": Vector2(1, 0)},
		],
		"random": {"glass": [[-1.0, -5.6], [3.4, -2.2], [-18.0, -4.4], [15.0, 0.0], [-8.0, 15.4], [7.0, 14.0], [-11.0, 3.0]], "glass_n": 3,
			"dig": [[-5.0, 12.0], [6.0, 12.6], [14.0, 3.6], [-16.0, -5.6], [1.0, 3.0]], "dig_n": 2},
	},

	"gulls": {
		"name": "Gull Rocks", "scene": "dusk_sea", "from_day": 6, "palette": "gull", "fog": 0.0,
		"blurb": "Gulls wheel over a crown of rocks. Their nests are lined with sea glass.",
		"arrive": "Tall stacks of rock ring a grassy bowl, loud with gulls. Paths wind up to the nests at the top. An old day-mark lantern stands dark on the tallest stack.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(2.0, 0, 21.0), "start": Vector3(1.0, 0, 16.6), "boat_yaw": 190.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(22.0, 0.0, 18.0), Vector3(36.0, 0.0, 40.0)],
		"ground": [
			{"t": "beach", "c": Vector2(0.0, 15.0), "r": Vector2(10.0, 4.8), "h": 0.55, "seed": 21},
			{"t": "beach", "c": Vector2(0.0, 3.0), "r": Vector2(11.0, 7.8), "h": 0.95, "seed": 22},
			{"t": "rock", "c": Vector2(-12.0, -4.0), "r": Vector2(4.2, 4.2), "h": 5.5, "seed": 23, "flat": 0.12},
			{"t": "rock", "c": Vector2(11.0, -6.0), "r": Vector2(4.4, 4.0), "h": 7.0, "seed": 24, "flat": 0.12},
			{"t": "rock", "c": Vector2(0.0, -13.0), "r": Vector2(6.0, 3.6), "h": 4.0, "seed": 25, "flat": 0.15},
			{"t": "rock", "c": Vector2(-21.0, 8.0), "r": Vector2(3.0, 3.0), "h": 3.5, "seed": 26},
			{"t": "rock", "c": Vector2(20.0, 9.0), "r": Vector2(2.6, 2.6), "h": 4.2, "seed": 27},
			{"t": "rock", "c": Vector2(-24.0, -12.0), "r": Vector2(3.5, 3.0), "h": 5.0, "seed": 28},
			{"t": "beach", "c": Vector2(-20.0, -2.0), "r": Vector2(4.0, 3.2), "h": 0.64, "seed": 29},
			{"t": "ramp", "w": 7.0, "pts": [Vector3(0.0, 0.55, 13.4), Vector3(0.0, 0.8, 9.6), Vector3(0.0, 0.95, 6.4)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-8.6, 0.7, 6.4), Vector3(-12.4, -0.1, 5.4), Vector3(-16.0, -0.1, 3.0), Vector3(-18.6, 0.35, 0.0)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(-6.2, 0.95, 2.4), Vector3(-9.4, 2.0, 2.1), Vector3(-14.6, 3.5, 1.4), Vector3(-17.2, 4.6, -2.2), Vector3(-14.4, 5.48, -5.0)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(6.0, 0.95, 1.0), Vector3(10.6, 2.4, 0.6), Vector3(16.2, 3.9, -2.0), Vector3(16.4, 5.4, -8.2), Vector3(12.2, 6.98, -8.8)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(-3.0, 0.95, -3.0), Vector3(-5.6, 2.4, -7.0), Vector3(-3.6, 3.98, -10.6)]},
		],
		"pieces": [
			{"k": "nest", "p": Vector3(-11.0, 0, -3.0)}, {"k": "nest", "p": Vector3(-13.2, 0, -6.4)},
			{"k": "nest", "p": Vector3(9.4, 0, -4.6)}, {"k": "nest", "p": Vector3(2.4, 0, -14.0)},
			{"k": "nest", "p": Vector3(-2.4, 0, -12.6)}, {"k": "nest", "p": Vector3(-21.0, 0, 8.0)}, {"k": "nest", "p": Vector3(20.0, 0, 9.0)},
			{"k": "driftwood", "p": Vector3(6.0, 0, 15.0), "rot": 20.0}, {"k": "driftwood", "p": Vector3(-7.0, 0, 13.0), "rot": -30.0},
			{"k": "rocks", "p": Vector3(8.0, 0, 10.0)}, {"k": "rocks", "p": Vector3(-8.0, 0, 9.0)}, {"k": "rocks", "p": Vector3(4.0, 0, 6.0)},
			{"k": "grass", "p": Vector3(-3.0, 0, 5.0)}, {"k": "grass", "p": Vector3(5.0, 0, 2.0)}, {"k": "grass", "p": Vector3(-1.0, 0, -1.0)},
			{"k": "grass", "p": Vector3(-6.0, 0, 7.0)}, {"k": "grass", "p": Vector3(7.0, 0, 6.0)},
			{"k": "pier", "p": Vector3(0.2, 0, 19.2), "rot": 0.0},
		],
		"items": [
			{"id": "gulls_chart", "t": "chart", "p": Vector2(9.8, -5.6), "model": "it_chart", "text": "Rolled up and woven into a gull's nest: a chart of the waters to the north-west."},
			{"id": "gulls_bottle", "t": "note", "p": Vector2(-4.0, 16.4), "model": "it_bottle", "note": "gull_bottle"},
			{"id": "gulls_mark", "t": "note", "p": Vector2(1.6, -11.8), "model": "it_carving", "note": "gull_mark"},
			{"id": "gulls_l1", "t": "lantern", "p": Vector2(11.6, -8.0), "big": true},
			{"id": "gulls_cove", "t": "chest", "p": Vector2(-20.6, -2.6), "model": "it_chest", "needs_lit": ["gulls_l1"],
				"locked": "A chest wedged in the rocks of a hidden cove. It will not budge in the dark of the cliff's shadow. Maybe the old day-mark lantern lit it once.",
				"loot": {"brass": 45, "glass": 2}, "relic": "feather"},
			{"id": "gulls_gull", "t": "pet", "p": Vector2(9.0, -7.4), "pet": "gull"},
			{"id": "gulls_puffin", "t": "pet", "p": Vector2(-1.6, -14.2), "pet": "puffin"},
			{"t": "gather", "p": Vector2(-12.6, -4.6), "model": "it_nest_glass", "what": "nest"},
			{"t": "gather", "p": Vector2(-3.0, -12.4), "model": "it_nest_glass", "what": "nest"},
			{"t": "gather", "p": Vector2(5.0, 12.0), "model": "wild_urchin"},
			{"t": "gather", "p": Vector2(-19.6, -1.4), "model": "wild_spearcrab"},
			{"t": "salvage", "p": Vector2(7.0, 14.4)}, {"t": "salvage", "p": Vector2(-8.0, 12.4)},
			{"t": "salvage", "p": Vector2(3.0, 1.0)}, {"t": "salvage", "p": Vector2(-21.6, -0.6)},
			{"t": "fish", "p": Vector2(-8.8, 17.2), "face": Vector2(0, 1)},
		],
		"random": {"glass": [[-11.6, -2.6], [10.2, -6.6], [0.0, -13.6], [-6.0, 4.0], [6.0, 5.0], [-20.0, -3.6], [-15.6, 4.0]], "glass_n": 3,
			"dig": [[-3.0, 14.0], [4.0, 15.5], [-2.0, 4.0], [3.0, 8.0], [-19.0, -2.4]], "dig_n": 2},
	},

	"garden": {
		"name": "The Sunken Garden", "scene": "sunken_garden", "from_day": 11, "palette": "ruin", "fog": 0.15, "danger": true,
		"blurb": "Ruins with rare finds, but corrupted crabs roam it even by day.",
		"arrive": "A drowned temple garden of tiles, columns and arches. A stone lady holds an empty lamp. Corrupted crabs scuttle between the ruins, even in daylight. Hold up the lantern (Q or right mouse) to drive them back.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(0.0, 0, 21.0), "start": Vector3(-1.0, 0, 16.4), "boat_yaw": 180.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(30.0, 0.0, -14.0), Vector3(44.0, 0.0, -30.0)],
		"ground": [
			{"t": "beach", "c": Vector2(0.0, 15.5), "r": Vector2(9.0, 4.4), "h": 0.5, "seed": 31},
			{"t": "flat", "c": Vector2(0.0, -0.5), "r": Vector2(14.0, 10.0), "h": 0.62, "seed": 32},
			{"t": "flat", "c": Vector2(0.0, 9.6), "r": Vector2(3.0, 3.2), "h": 0.55, "seed": 33},
			{"t": "cut", "c": Vector2(0.0, 1.4), "r": Vector2(4.2, 2.8), "h": 0.1},
			{"t": "rock", "c": Vector2(0.0, -15.0), "r": Vector2(16.0, 4.6), "h": 3.0, "seed": 34, "flat": 0.2},
			{"t": "rock", "c": Vector2(-20.0, -6.0), "r": Vector2(5.0, 6.0), "h": 2.6, "seed": 35},
			{"t": "rock", "c": Vector2(21.0, -5.0), "r": Vector2(5.0, 6.0), "h": 2.4, "seed": 36},
			{"t": "rock", "c": Vector2(-22.0, 12.0), "r": Vector2(4.0, 3.0), "h": 1.8, "seed": 37},
		],
		"pieces": [
			{"k": "floor", "p": Vector3(0.0, 0.62, -0.5), "r": Vector2(13.2, 9.2)},
			{"k": "statue", "p": Vector3(0.0, 0, -7.4)},
			{"k": "vault", "p": Vector3(0.0, 0, -10.6)},
			{"k": "column", "p": Vector3(-6.0, 0, -6.0)}, {"k": "column", "p": Vector3(6.0, 0, -6.0)},
			{"k": "column", "p": Vector3(-6.0, 0, 6.0), "broken": true}, {"k": "column", "p": Vector3(6.0, 0, 6.0)},
			{"k": "column", "p": Vector3(-11.0, 0, 0.0), "broken": true}, {"k": "column", "p": Vector3(11.0, 0, 0.0)},
			{"k": "column", "p": Vector3(-3.0, 0, -9.0), "broken": true}, {"k": "column", "p": Vector3(3.0, 0, -9.0), "broken": true},
			{"k": "arch", "p": Vector3(0.0, 0, 7.6), "rot": 0.0, "s": 1.15},
			{"k": "arch", "p": Vector3(-11.6, 0, -6.0), "rot": 90.0},
			{"k": "arch", "p": Vector3(11.6, 0, -6.0), "rot": 90.0},
			{"k": "ruin_wall", "p": Vector3(-8.5, 0, 8.4), "rot": 0.0, "len": 6.0},
			{"k": "ruin_wall", "p": Vector3(8.5, 0, 8.4), "rot": 0.0, "len": 6.0},
			{"k": "ruin_wall", "p": Vector3(-13.4, 0, 4.0), "rot": 90.0, "len": 6.0},
			{"k": "ruin_wall", "p": Vector3(13.4, 0, 4.0), "rot": 90.0, "len": 6.0},
			{"k": "ruin_wall", "p": Vector3(-8.0, 0, -9.8), "rot": 0.0, "len": 7.0},
			{"k": "ruin_wall", "p": Vector3(8.0, 0, -9.8), "rot": 0.0, "len": 7.0},
			{"k": "tree", "p": Vector3(-19.0, 0, -6.0), "s": 1.2}, {"k": "tree", "p": Vector3(20.0, 0, -5.0), "s": 1.1},
			{"k": "tree", "p": Vector3(-8.0, 0, 15.0), "s": 0.8},
			{"k": "coral", "p": Vector3(-16.0, 0, 9.0)}, {"k": "coral", "p": Vector3(16.0, 0, 10.0)},
			{"k": "kelp", "p": Vector3(-1.5, 0, 1.0)}, {"k": "kelp", "p": Vector3(1.8, 0, 2.0)},
			{"k": "waterfall", "p": Vector3(-9.0, 0, -11.2), "s": 0.7}, {"k": "waterfall", "p": Vector3(10.0, 0, -11.2), "s": 0.7},
			{"k": "pier", "p": Vector3(-1.8, 0, 19.2), "rot": 0.0},
		],
		"blocks": [[0.0, -7.4, 1.4], [0.0, -10.6, 1.6]],
		"items": [
			{"id": "garden_n1", "t": "note", "p": Vector2(-4.4, 4.0), "model": "it_carving", "note": "garden_1"},
			{"id": "garden_n2", "t": "note", "p": Vector2(4.4, 4.0), "model": "it_carving", "note": "garden_2"},
			{"id": "garden_n3", "t": "note", "p": Vector2(-1.6, -5.6), "model": "it_carving", "note": "garden_3"},
			{"id": "garden_l1", "t": "lantern", "p": Vector2(-10.0, -4.6)},
			{"id": "garden_l2", "t": "lantern", "p": Vector2(10.0, -4.6)},
			{"id": "garden_l3", "t": "lantern", "p": Vector2(-9.4, 6.0)},
			{"id": "garden_l4", "t": "lantern", "p": Vector2(9.4, 6.0)},
			{"id": "garden_statue", "t": "lantern", "p": Vector2(0.0, -5.6), "statue": true, "light_at": Vector3(0.0, 3.05, -0.95), "needs_lit": ["garden_l1", "garden_l2", "garden_l3", "garden_l4"],
				"locked": "The stone lady's lamp is cold. It will not catch while any of the four garden lamps around her is dark."},
			{"id": "garden_vault", "t": "chest", "p": Vector2(0.0, -9.0), "model": "it_vault", "needs_lit": ["garden_statue"],
				"locked": "A sealed stone door behind the statue, carved with a lamp.",
				"loot": {"brass": 70, "glass": 3, "charts": 1}, "relic": "wick"},
			{"id": "garden_heron", "t": "pet", "p": Vector2(3.6, 1.2), "pet": "heron"},
			{"t": "salvage", "p": Vector2(-7.6, -2.0), "model": "it_urn"}, {"t": "salvage", "p": Vector2(7.6, -2.0), "model": "it_urn"},
			{"t": "salvage", "p": Vector2(-11.0, 7.0), "model": "it_urn"}, {"t": "salvage", "p": Vector2(11.0, 7.0), "model": "it_urn"},
			{"t": "salvage", "p": Vector2(5.0, 14.0)},
			{"t": "fish", "p": Vector2(-3.6, 2.8), "face": Vector2(1, -0.3)},
		],
		"hazards": [
			{"k": "crab", "pts": [Vector2(-9.0, -2.0), Vector2(-4.0, -4.0), Vector2(-8.0, 3.0)]},
			{"k": "crab", "pts": [Vector2(9.0, -2.0), Vector2(5.0, -3.5), Vector2(8.0, 3.5)]},
			{"k": "crab", "pts": [Vector2(-5.0, 7.0), Vector2(5.0, 7.0)]},
			{"k": "urchin", "pts": [Vector2(-3.0, -8.0), Vector2(3.0, -8.0)]},
		],
		"random": {"glass": [[-12.0, -2.0], [12.0, -2.0], [0.0, 4.8], [-6.0, 0.0], [6.0, 0.0], [-3.0, 12.0], [3.0, -4.0], [8.0, -8.0]], "glass_n": 4,
			"dig": [[-4.0, 13.0], [5.0, 16.0], [-12.0, 5.0], [12.0, 5.0]], "dig_n": 2},
	},

	"drowned": {
		"name": "The Drowned Light", "scene": "night_one", "from_day": 17, "palette": "drowned", "fog": 0.35, "danger": true,
		"blurb": "Another lighthouse, broken and dark. Something huge left tracks here.",
		"arrive": "A broken lighthouse on a spit of black rock, its lamp room torn open. Huge claw marks score the stone. Corrupted creatures guard the path. Its keeper's lens may still be inside.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(-6.0, 0, 21.0), "start": Vector3(-4.6, 0, 16.6), "boat_yaw": 170.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(32.0, 0.0, 20.0), Vector3(50.0, 0.0, 34.0)],
		"ground": [
			{"t": "beach", "c": Vector2(-2.0, 15.6), "r": Vector2(9.0, 4.4), "h": 0.5, "seed": 41},
			{"t": "rock", "c": Vector2(0.0, 2.0), "r": Vector2(4.6, 8.4), "h": 1.4, "seed": 42, "flat": 0.25},
			{"t": "rock", "c": Vector2(1.0, -11.0), "r": Vector2(6.0, 5.0), "h": 2.6, "seed": 43, "flat": 0.2},
			{"t": "beach", "c": Vector2(14.0, 6.0), "r": Vector2(5.6, 4.2), "h": 0.64, "seed": 44},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(3.0, 0.45, 14.0), Vector3(6.6, -0.1, 11.6), Vector3(10.0, -0.1, 9.6), Vector3(12.0, 0.4, 7.8)]},
			{"t": "rock", "c": Vector2(-15.0, -4.0), "r": Vector2(4.0, 5.0), "h": 2.0, "seed": 46},
			{"t": "rock", "c": Vector2(-22.0, 10.0), "r": Vector2(3.0, 2.6), "h": 1.6, "seed": 47},
			{"t": "rock", "c": Vector2(18.0, -12.0), "r": Vector2(4.0, 3.4), "h": 3.0, "seed": 48},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-1.0, 0.45, 12.6), Vector3(-0.6, 0.9, 11.0), Vector3(-0.2, 1.38, 9.2)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(0.4, 1.38, -4.6), Vector3(0.6, 2.0, -5.6), Vector3(0.8, 2.58, -6.8)]},
		],
		"pieces": [
			{"k": "broken_light", "p": Vector3(1.4, 0, -11.6)},
			{"k": "claw_shell", "p": Vector3(-3.0, 0, 3.6), "rot": 30.0},
			{"k": "claw_shell", "p": Vector3(13.0, 0, 3.0), "rot": -60.0, "s": 0.8},
			{"k": "claw_marks", "p": Vector3(1.0, 0, -1.0), "rot": 10.0},
			{"k": "claw_marks", "p": Vector3(-1.0, 0, 15.0), "rot": -20.0},
			{"k": "burnt_boat", "p": Vector3(15.6, 0, 8.0), "rot": 40.0},
			{"k": "rocks", "p": Vector3(-8.0, 0, 13.0)}, {"k": "rocks", "p": Vector3(4.6, 0, -2.0)},
			{"k": "rocks", "p": Vector3(-4.0, 0, -8.0)}, {"k": "rocks", "p": Vector3(17.0, 0, 3.0)},
			{"k": "driftwood", "p": Vector3(3.0, 0, 16.0), "rot": 70.0}, {"k": "driftwood", "p": Vector3(11.0, 0, 9.0), "rot": 10.0},
			{"k": "kelp", "p": Vector3(-7.0, 0, 4.0)}, {"k": "kelp", "p": Vector3(7.0, 0, 0.0)}, {"k": "kelp", "p": Vector3(-6.0, 0, -12.0)},
			{"k": "pier", "p": Vector3(-7.8, 0, 19.2), "rot": 0.0},
		],
		"blocks": [[1.4, -11.6, 2.4]],
		"items": [
			{"id": "drowned_n1", "t": "note", "p": Vector2(-1.4, 6.0), "model": "it_carving", "note": "drowned_1"},
			{"id": "drowned_n2", "t": "note", "p": Vector2(3.6, -8.6), "model": "it_bottle", "note": "drowned_2"},
			{"id": "drowned_oar", "t": "note", "p": Vector2(14.0, 9.6), "model": "it_oar", "note": "drowned_boat"},
			{"id": "drowned_l1", "t": "lantern", "p": Vector2(1.8, 9.0)},
			{"id": "drowned_l2", "t": "lantern", "p": Vector2(-1.8, 0.0)},
			{"id": "drowned_l3", "t": "lantern", "p": Vector2(2.2, -5.2)},
			{"id": "drowned_door", "t": "chest", "p": Vector2(1.4, -8.6), "model": "it_tower_door", "needs_lit": ["drowned_l1", "drowned_l2", "drowned_l3"],
				"locked": "The tower door is jammed. Inside it is pitch black, and something skitters on the stairs. Light the path lanterns first.",
				"loot": {"brass": 80, "glass": 3, "charts": 1}, "relic": "lens", "open_text": "The girl climbs the broken stairs with the seal behind her. At the top, wrapped in an oilcloth, is the old keeper's lens. It still catches the light."},
			{"id": "drowned_spear", "t": "pet", "p": Vector2(16.4, 4.4), "pet": "spearcrab"},
			{"t": "salvage", "p": Vector2(-5.0, 14.0)}, {"t": "salvage", "p": Vector2(2.4, 3.0)},
			{"t": "salvage", "p": Vector2(12.6, 6.6), "model": "it_burnt"}, {"t": "salvage", "p": Vector2(-2.6, -12.6)},
			{"t": "gather", "p": Vector2(1.4, 16.6), "model": "wild_urchin"},
			{"t": "fish", "p": Vector2(-10.0, 17.0), "face": Vector2(-0.3, 1)},
		],
		"hazards": [
			{"k": "crab", "pts": [Vector2(-1.0, 7.0), Vector2(1.6, 2.0)]},
			{"k": "crab", "pts": [Vector2(-1.4, -3.0), Vector2(1.0, -4.6), Vector2(3.0, -2.0)]},
			{"k": "urchin", "pts": [Vector2(12.0, 4.6), Vector2(15.6, 5.6)]},
			{"k": "crab", "pts": [Vector2(-1.0, -9.6), Vector2(4.0, -10.0)]},
		],
		"random": {"glass": [[-3.0, 2.0], [3.0, 6.0], [-2.0, -10.0], [4.0, -12.0], [12.0, 8.0], [-8.0, 16.0]], "glass_n": 3,
			"dig": [[-6.0, 15.0], [2.0, 15.0], [14.0, 4.0], [-1.0, 12.0]], "dig_n": 2},
	},
	"heron": {
		"name": "Heron Point", "scene": "heron_point", "from_day": 23, "palette": "misty", "fog": 0.28,
		"blurb": "Osk's light, dark since the moths came. The marsh in front of it only dries at low tide.",
		"arrive": "Grey water, wet grass, and a white lighthouse with one teal band. Not a stone of it is broken. The lamp is out, that's all. Old mooring posts stand in the marsh with herons' nests on them.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(8.4, 0, 20.6), "start": Vector3(6.0, 0, 16.2), "boat_yaw": 200.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(30.0, 0.0, -6.0), Vector3(52.0, 0.0, -12.0)],
		"ground": [
			{"t": "beach", "c": Vector2(3.0, 14.6), "r": Vector2(11.0, 4.8), "h": 0.65, "seed": 61},
			{"t": "rock", "c": Vector2(2.0, 1.5), "r": Vector2(8.5, 7.2), "h": 1.7, "seed": 62, "flat": 0.2},
			{"t": "rock", "c": Vector2(-3.0, -13.0), "r": Vector2(8.5, 5.6), "h": 3.6, "seed": 63, "flat": 0.15},
			{"t": "rock", "c": Vector2(17.0, -5.0), "r": Vector2(5.6, 6.4), "h": 2.6, "seed": 64, "flat": 0.2},
			{"t": "flat", "c": Vector2(-16.5, 6.5), "r": Vector2(7.5, 5.5), "h": -0.02, "seed": 65},
			{"t": "beach", "c": Vector2(-24.5, -1.5), "r": Vector2(4.8, 5.2), "h": 0.75, "seed": 66},
			{"t": "rock", "c": Vector2(-27.5, -13.0), "r": Vector2(4.0, 3.6), "h": 2.4, "seed": 67},
			{"t": "rock", "c": Vector2(27.5, 10.0), "r": Vector2(4.0, 3.0), "h": 1.9, "seed": 68},
			{"t": "rock", "c": Vector2(10.5, -20.0), "r": Vector2(5.0, 3.6), "h": 4.6, "seed": 69, "flat": 0.3},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(2.5, 0.55, 12.6), Vector3(2.2, 1.0, 10.6), Vector3(2.0, 1.66, 8.2)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-1.0, 1.66, -4.4), Vector3(-1.6, 2.5, -6.4), Vector3(-2.2, 3.52, -8.8)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(8.4, 1.66, -0.6), Vector3(11.0, 2.0, -1.6), Vector3(13.6, 2.54, -2.8)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-5.6, 0.5, 13.8), Vector3(-8.6, 0.16, 12.0), Vector3(-11.4, -0.02, 9.8)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-20.6, -0.02, 4.2), Vector3(-22.4, 0.3, 2.2), Vector3(-23.6, 0.66, 0.4)]},
			{"t": "cut", "c": Vector2(10.2, 12.4), "r": Vector2(1.5, 1.1), "h": -0.2},
		],
		"pieces": [
			{"k": "heron_light", "p": Vector3(-4.0, 0, -14.0)},
			{"k": "heron_post", "p": Vector3(-13.6, 0, 4.2)}, {"k": "heron_post", "p": Vector3(-19.4, 0, 8.4)},
			{"k": "heron_post", "p": Vector3(-14.4, 0, 11.0)}, {"k": "heron_post", "p": Vector3(-10.0, 0, 5.6)},
			{"k": "upturned", "p": Vector3(-25.4, 0, -1.6), "rot": 24.0},
			{"k": "jetty_stubs", "p": Vector3(-28.4, 0, 1.6), "rot": 70.0},
			{"k": "crates", "p": Vector3(-22.2, 0, -4.0)},
			{"k": "pier", "p": Vector3(6.4, 0, 18.8), "rot": 0.0},
			{"k": "tree", "p": Vector3(6.6, 0, -2.6), "s": 1.1}, {"k": "tree", "p": Vector3(-3.4, 0, 3.4)},
			{"k": "tree", "p": Vector3(20.0, 0, -8.0), "s": 0.9}, {"k": "tree", "p": Vector3(2.4, 0, -15.6), "s": 0.9},
			{"k": "ruin_wall", "p": Vector3(15.0, 0, -9.0), "rot": 12.0, "len": 4.4},
			{"k": "rocks", "p": Vector3(8.4, 0, 5.4)}, {"k": "rocks", "p": Vector3(-5.4, 0, -0.6)},
			{"k": "rocks", "p": Vector3(12.8, 0, 14.6)}, {"k": "rocks", "p": Vector3(-9.6, 0, -9.6)},
			{"k": "driftwood", "p": Vector3(-1.6, 0, 16.2), "rot": 20.0}, {"k": "driftwood", "p": Vector3(-23.0, 0, 1.8), "rot": 80.0},
			{"k": "kelp", "p": Vector3(-7.4, 0, 6.6)}, {"k": "kelp", "p": Vector3(-24.0, 0, 9.0)}, {"k": "kelp", "p": Vector3(14.0, 0, 7.0)},
			{"k": "grass", "p": Vector3(-1.0, 0, 13.4)}, {"k": "grass", "p": Vector3(-26.0, 0, -4.2)},
		],
		"items": [
			{"id": "heron_n1", "t": "note", "p": Vector2(-1.2, -10.4), "model": "it_carving", "note": "heron_1"},
			{"id": "heron_n2", "t": "note", "p": Vector2(17.6, -7.4), "model": "it_bottle", "note": "heron_2"},
			{"id": "heron_n3", "t": "note", "p": Vector2(-22.6, -2.2), "model": "it_barrel_note", "note": "heron_3"},
			{"id": "heron_l1", "t": "lantern", "p": Vector2(0.4, 4.6)},
			{"id": "heron_l2", "t": "lantern", "p": Vector2(19.0, -3.2), "big": true},
			{"id": "heron_l3", "t": "lantern", "p": Vector2(-26.4, 0.8)},
			{"id": "heron_key", "t": "key", "p": Vector2(-24.0, -4.6), "text": "The key to Osk's door, on a nail under the upturned boat, exactly where he said it would be."},
			{"id": "heron_door", "t": "chest", "p": Vector2(-4.0, -11.2), "model": "it_tower_door", "needs_key": "heron_key", "needs_lit": ["heron_l1", "heron_l2", "heron_l3"],
				"locked": "Osk's door. It needs its key, and by the look of the scratches round the lock something else has already tried. The girl wants every lantern on the Point lit before she climbs up there in the dark.",
				"loot": {"brass": 90, "glass": 3}, "relic": "mirror", "open_text": "She climbs all sixty-one steps with the seal grumbling behind her, trims the wick, and lights it. The mirror turns. Far out over the grey water, Heron Point is a light again."},
			{"t": "gather", "p": Vector2(-15.6, 7.4), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(-18.6, 5.0), "model": "wild_spearcrab"},
			{"t": "salvage", "p": Vector2(9.0, 15.0)}, {"t": "salvage", "p": Vector2(5.4, 1.6)}, {"t": "salvage", "p": Vector2(-22.0, -0.4)},
			{"t": "salvage", "p": Vector2(14.6, -4.8)}, {"t": "salvage", "p": Vector2(-7.4, -11.4)},
			{"t": "fish", "p": Vector2(0.6, 17.4), "face": Vector2(0, 1)},
		],
		"random": {"glass": [[0.0, 14.8], [4.8, 4.8], [-1.6, -1.4], [15.8, -1.6], [-12.4, 7.6], [-6.8, -9.8], [-24.4, 2.0]], "glass_n": 3,
			"dig": [[7.6, 14.2], [-2.4, 14.0], [3.6, -1.6], [-17.0, 6.4], [19.6, -5.6]], "dig_n": 2},
	},

	"cove": {
		"name": "Raiders' Cove", "scene": "raiders_cove", "from_day": 31, "palette": "drowned", "fog": 0.30, "danger": true,
		"blurb": "Smoke by day and fire by night. This is where the sails come from.",
		"arrive": "A cove the charts leave blank. There is smoke behind the rocks, a fence of sharpened logs, and a brig lying at anchor with her sails down. They have put out every lantern on the path. Something small is whistling in a cage.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(-22.4, 0, 20.0), "start": Vector3(-20.0, 0, 15.6), "boat_yaw": 160.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(34.0, 0.0, 16.0), Vector3(52.0, 0.0, 30.0)],
		"ground": [
			{"t": "beach", "c": Vector2(-18.0, 13.6), "r": Vector2(8.0, 4.6), "h": 0.6, "seed": 71},
			{"t": "rock", "c": Vector2(-20.0, 1.0), "r": Vector2(6.5, 7.4), "h": 2.4, "seed": 72, "flat": 0.2},
			{"t": "beach", "c": Vector2(3.0, 3.0), "r": Vector2(13.6, 9.0), "h": 1.15, "seed": 73},
			{"t": "rock", "c": Vector2(3.0, -14.5), "r": Vector2(15.0, 4.8), "h": 5.4, "seed": 74, "flat": 0.35},
			{"t": "rock", "c": Vector2(21.0, -4.0), "r": Vector2(5.8, 7.0), "h": 2.2, "seed": 75, "flat": 0.2},
			{"t": "beach", "c": Vector2(16.0, 12.0), "r": Vector2(6.2, 4.2), "h": 0.66, "seed": 76},
			{"t": "rock", "c": Vector2(29.0, 7.0), "r": Vector2(3.4, 3.4), "h": 3.4, "seed": 77},
			{"t": "rock", "c": Vector2(-30.0, 9.0), "r": Vector2(3.2, 3.0), "h": 2.6, "seed": 78},
			{"t": "rock", "c": Vector2(-15.5, -15.0), "r": Vector2(4.6, 3.6), "h": 3.6, "seed": 79, "flat": 0.3},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-17.5, 0.5, 11.2), Vector3(-18.4, 1.3, 9.2), Vector3(-19.0, 2.34, 6.8)]},
			{"t": "ramp", "w": 2.8, "pts": [Vector3(-12.4, 0.62, 12.6), Vector3(-9.0, 0.66, 10.8), Vector3(-4.6, 0.9, 7.4)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(-15.2, 2.34, 0.4), Vector3(-12.2, 1.6, 0.9), Vector3(-7.6, 0.95, 2.0)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(11.8, 0.85, 1.8), Vector3(14.8, 1.35, 0.4), Vector3(19.4, 2.2, -1.8)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(9.4, 0.66, 8.8), Vector3(12.0, 0.62, 10.4), Vector3(14.2, 0.64, 11.4)]},
		],
		"pieces": [
			{"k": "skull_gate", "p": Vector3(-7.6, 0, 9.8), "rot": -56.0},
			{"k": "palisade", "p": Vector3(-5.4, 0, 13.2), "rot": -56.0, "len": 4.2}, {"k": "palisade", "p": Vector3(-10.2, 0, 5.9), "rot": -56.0, "len": 4.4},
			{"k": "tent", "p": Vector3(-1.6, 0, -2.2), "rot": 14.0}, {"k": "tent", "p": Vector3(4.6, 0, -3.8), "rot": -8.0}, {"k": "tent", "p": Vector3(10.6, 0, -1.8), "rot": -34.0},
			{"k": "fire_pit", "p": Vector3(3.6, 0, 3.4)},
			{"k": "firepots", "p": Vector3(-4.6, 0, 3.0), "rot": 10.0},
			{"k": "crates", "p": Vector3(8.6, 0, 6.2)}, {"k": "crates", "p": Vector3(1.4, 0, -5.4)}, {"k": "crates", "p": Vector3(13.6, 0, 4.4)},
			{"k": "lamp_rack", "p": Vector3(22.2, 0, -7.6)},
			{"k": "burnt_boat", "p": Vector3(18.4, 0, 12.4), "rot": 30.0},
			{"k": "jetty_stubs", "p": Vector3(-24.6, 0, 16.6), "rot": 20.0},
			{"k": "tree", "p": Vector3(-22.6, 0, 3.8)}, {"k": "tree", "p": Vector3(24.4, 0, -1.4), "s": 0.9}, {"k": "tree", "p": Vector3(-23.4, 0, 12.6), "s": 0.9},
			{"k": "rocks", "p": Vector3(-13.0, 0, 15.2)}, {"k": "rocks", "p": Vector3(-17.0, 0, -3.8)}, {"k": "rocks", "p": Vector3(12.4, 0, 13.4)},
			{"k": "rocks", "p": Vector3(-1.4, 0, 10.4)}, {"k": "rocks", "p": Vector3(17.6, 0, -8.2)},
			{"k": "driftwood", "p": Vector3(-20.6, 0, 12.0), "rot": 15.0}, {"k": "driftwood", "p": Vector3(4.6, 0, 9.4), "rot": 160.0},
			{"k": "kelp", "p": Vector3(-12.0, 0, 5.0)}, {"k": "kelp", "p": Vector3(24.0, 0, 9.0)},
		],
		"props": [
			{"model": "brig", "p": Vector3(4.0, 0, 20.6), "yaw": 5.0, "h": 7.5, "afloat": true},
			{"model": "rowboat", "p": Vector3(8.0, 0.10, 11.0), "yaw": 115.0, "h": 1.6},
		],
		"fires": [[3.6, 3.4, 1.3, 9.0], [-8.4, 9.0, 2.2, 5.5], [-6.6, 10.8, 2.2, 5.5]],
		"items": [
			{"id": "cove_n1", "t": "note", "p": Vector2(1.0, 6.6), "model": "it_barrel_note", "note": "cove_1"},
			{"id": "cove_n2", "t": "note", "p": Vector2(20.2, -6.4), "model": "it_barrel_note", "note": "cove_2"},
			{"id": "cove_n3", "t": "note", "p": Vector2(15.6, 12.8), "model": "it_oar", "note": "cove_3"},
			{"id": "cove_l1", "t": "lantern", "p": Vector2(-17.4, 4.0)},
			{"id": "cove_l2", "t": "lantern", "p": Vector2(-5.0, 5.6)},
			{"id": "cove_l3", "t": "lantern", "p": Vector2(12.2, 2.6)},
			{"id": "cove_key", "t": "key", "p": Vector2(-22.4, -2.0), "text": "The lookout's stool, a cold pipe, and a heavy iron key on a string. Whoever sits here is not very good at it."},
			{"id": "cove_otter", "t": "pet", "p": Vector2(19.6, -0.6), "pet": "otter", "cage": true, "needs_key": "cove_key",
				"locked": "An otter in a teal scarf looks out between the bars and whistles, once, as if to say: well?\n\nThe lock is iron. The key must be somewhere in the camp."},
			{"id": "cove_book", "t": "chest", "p": Vector2(7.4, -1.4), "model": "it_chest", "needs_lit": ["cove_l1", "cove_l2", "cove_l3"],
				"locked": "The quartermaster's chest, between the tents, with raiders walking past it. They will not come near clean light. Light the path lanterns first.",
				"loot": {"brass": 110, "glass": 4}, "relic": "signals", "open_text": "Under the brass is a book of flags: every signal the raiders' ships use, and where the thin places are in every hull they have."},
			{"t": "salvage", "p": Vector2(-15.4, 14.0)}, {"t": "salvage", "p": Vector2(-1.8, 2.6)}, {"t": "salvage", "p": Vector2(6.6, 7.4)},
			{"t": "salvage", "p": Vector2(14.0, 9.8), "model": "it_burnt"}, {"t": "salvage", "p": Vector2(23.8, -4.4)}, {"t": "salvage", "p": Vector2(-20.4, -4.4)}, {"t": "salvage", "p": Vector2(9.4, 1.0)},
			{"t": "gather", "p": Vector2(-22.4, 14.4), "model": "wild_urchin"},
			{"t": "fish", "p": Vector2(-16.0, 17.0), "face": Vector2(0, 1)},
		],
		"hazards": [
			{"k": "raider", "pts": [Vector2(-3.0, 7.0), Vector2(1.6, 7.2), Vector2(0.4, 4.6)]},
			{"k": "raider", "pts": [Vector2(-2.4, 1.0), Vector2(5.6, 0.0)]},
			{"k": "raider", "pts": [Vector2(9.6, 4.2), Vector2(11.6, 6.8)]},
			{"k": "raider", "pts": [Vector2(18.8, -4.6), Vector2(22.6, -3.0)]},
		],
		"random": {"glass": [[-18.6, 14.8], [-20.2, 0.6], [-6.6, 2.0], [6.0, 5.6], [17.6, 11.0], [21.8, -1.6], [0.0, 0.2]], "glass_n": 4,
			"dig": [[-14.6, 12.6], [-1.0, 5.2], [10.4, 7.8], [16.2, 10.6]], "dig_n": 2},
	},
	"kites": {
		"name": "Kite Cliffs", "scene": "kite_cliffs", "from_day": 43, "palette": "windy", "fog": 0.0,
		"blurb": "High gold grass and a wind that never stops. Somebody used to fly from here.",
		"arrive": "Gold grass, white cliffs, and a windmill on the skyline going round and round. The wind is so steady you could lean on it. Rook says she learned to fly here. She also says not to stand up straight on the top when it gusts.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(12.4, 0, 21.0), "start": Vector3(10.6, 0, 17.0), "boat_yaw": 195.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(28.0, 0.0, -12.0), Vector3(50.0, 0.0, -20.0)],
		"gusts": 3.6,
		"ground": [
			{"t": "beach", "c": Vector2(9.0, 15.6), "r": Vector2(10.4, 4.8), "h": 0.7, "seed": 81},
			{"t": "rock", "c": Vector2(4.0, 3.6), "r": Vector2(13.4, 7.8), "h": 2.4, "seed": 82, "flat": 0.12},
			{"t": "rock", "c": Vector2(-3.0, -11.0), "r": Vector2(12.6, 7.0), "h": 4.6, "seed": 83, "flat": 0.12},
			{"t": "rock", "c": Vector2(-20.5, -6.5), "r": Vector2(6.8, 6.6), "h": 6.4, "seed": 84, "flat": 0.14},
			{"t": "rock", "c": Vector2(22.5, -5.0), "r": Vector2(6.0, 6.0), "h": 3.7, "seed": 85, "flat": 0.14},
			{"t": "flat", "c": Vector2(-11.6, 13.6), "r": Vector2(6.0, 3.6), "h": -0.02, "seed": 86},
			{"t": "beach", "c": Vector2(-23.0, 12.4), "r": Vector2(5.6, 4.6), "h": 0.8, "seed": 87},
			{"t": "rock", "c": Vector2(12.0, -20.5), "r": Vector2(4.6, 3.4), "h": 5.6, "seed": 88, "flat": 0.3},
			{"t": "rock", "c": Vector2(29.0, 10.0), "r": Vector2(3.0, 2.6), "h": 3.0, "seed": 89},
			{"t": "rock", "c": Vector2(-30.6, 4.6), "r": Vector2(2.6, 2.6), "h": 3.6, "seed": 90},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(8.4, 0.58, 15.0), Vector3(7.6, 1.3, 13.0), Vector3(6.8, 2.36, 10.2)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-2.6, 2.36, 0.9), Vector3(-3.2, 3.3, -1.5), Vector3(-3.6, 4.54, -4.6)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-9.2, 4.54, -8.7), Vector3(-11.8, 5.4, -8.1), Vector3(-14.8, 6.34, -7.4)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(13.6, 2.36, 1.8), Vector3(16.0, 2.95, 0.4), Vector3(18.9, 3.64, -1.5)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(1.4, 0.5, 15.0), Vector3(-3.0, 0.18, 14.6), Vector3(-7.4, -0.02, 14.0)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-15.8, -0.02, 13.4), Vector3(-18.0, 0.24, 13.0), Vector3(-20.4, 0.66, 12.6)]},
		],
		"pieces": [
			{"k": "mill", "p": Vector3(1.8, 0, -12.6), "rot": -8.0},
			{"k": "kite_shed", "p": Vector3(9.6, 0, 1.4), "rot": -10.0},
			{"k": "glider", "p": Vector3(4.2, 0, 4.6), "rot": 16.0},
			{"k": "wind_harp", "p": Vector3(-21.6, 0, -9.0), "rot": 14.0},
			{"k": "cairn", "p": Vector3(-24.6, 0, -4.0)}, {"k": "cairn", "p": Vector3(24.8, 0, -8.0)}, {"k": "cairn", "p": Vector3(-9.6, 0, -14.4)},
			{"k": "flag_line", "p": Vector3(-4.2, 0, 6.8), "rot": 12.0}, {"k": "flag_line", "p": Vector3(-7.6, 0, -11.6), "rot": -14.0}, {"k": "flag_line", "p": Vector3(20.0, 0, -7.4), "rot": 24.0},
			{"k": "ruin_wall", "p": Vector3(-6.8, 0, -7.6), "rot": 84.0, "len": 2.8}, {"k": "ruin_wall", "p": Vector3(-20.8, 0, -4.2), "rot": 78.0, "len": 2.6},
			{"k": "ruin_wall", "p": Vector3(4.6, 0, -8.0), "rot": 88.0, "len": 2.6},
			{"k": "pier", "p": Vector3(10.6, 0, 19.2), "rot": 0.0},
			{"k": "tree", "p": Vector3(-5.6, 0, 3.4), "s": 1.1}, {"k": "tree", "p": Vector3(13.4, 0, 5.8)}, {"k": "tree", "p": Vector3(-1.2, 0, -7.6), "s": 0.8},
			{"k": "tree", "p": Vector3(25.4, 0, -3.2), "s": 0.9}, {"k": "tree", "p": Vector3(-25.0, 0, 13.4), "s": 0.9},
			{"k": "rocks", "p": Vector3(15.6, 0, 14.8)}, {"k": "rocks", "p": Vector3(1.0, 0, 7.6)}, {"k": "rocks", "p": Vector3(-10.4, 0, -5.4)}, {"k": "rocks", "p": Vector3(-20.6, 0, 15.0)},
			{"k": "driftwood", "p": Vector3(4.4, 0, 16.6), "rot": 14.0}, {"k": "driftwood", "p": Vector3(-24.0, 0, 9.8), "rot": 60.0},
			{"k": "crates", "p": Vector3(13.6, 0, 1.0)}, {"k": "grass", "p": Vector3(16.0, 0, 16.6)}, {"k": "grass", "p": Vector3(-1.0, 0, 13.8)},
			{"k": "kelp", "p": Vector3(-13.0, 0, 15.6)}, {"k": "kelp", "p": Vector3(19.0, 0, 9.0)},
		],
		"props": [{"model": "mill_sails", "p": Vector3(2.02, 9.86, -11.08), "yaw": -8.0, "h": 5.4, "free": true}],
		"items": [
			{"id": "kites_n1", "t": "note", "p": Vector2(8.6, 3.6), "model": "it_barrel_note", "note": "kites_1"},
			{"id": "kites_n2", "t": "note", "p": Vector2(-23.6, -5.4), "model": "it_carving", "note": "kites_2"},
			{"id": "kites_n3", "t": "note", "p": Vector2(23.6, -6.4), "model": "it_bottle", "note": "kites_3"},
			{"id": "kites_chart", "t": "chart", "p": Vector2(4.4, -10.4), "model": "it_chart", "text": "A chart pinned under a stone by the mill door, with every wind on this coast drawn on it in a different coloured pencil."},
			{"id": "kites_k1", "t": "lantern", "p": Vector2(-1.8, 4.2), "kite": true},
			{"id": "kites_k2", "t": "lantern", "p": Vector2(21.6, -3.6), "kite": true},
			{"id": "kites_k3", "t": "lantern", "p": Vector2(-22.6, 11.6), "kite": true},
			{"id": "kites_box", "t": "chest", "p": Vector2(-20.4, -7.4), "model": "it_coffer", "needs_lit": ["kites_k1", "kites_k2", "kites_k3"],
				"locked": "A brass-bound box at the foot of the wind harp. There is no keyhole. Three little kites are drawn on the lid, each with a lamp on its line, and the harp is humming one note short of a tune.",
				"loot": {"brass": 130, "glass": 4}, "relic": "windrose", "open_text": "Three lamps are up in the wind. The harp finds its tune, and the lid lifts by itself. Inside, on blue cloth, is a compass rose cut from one piece of brass. Whichever way she turns it, the wind goes with it."},
			{"t": "gather", "p": Vector2(12.6, 13.4), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(-12.4, 12.6), "model": "wild_spearcrab"}, {"t": "gather", "p": Vector2(-20.4, 11.0), "model": "wild_urchin"},
			{"t": "salvage", "p": Vector2(6.0, 15.0)}, {"t": "salvage", "p": Vector2(12.2, 3.6)}, {"t": "salvage", "p": Vector2(-8.4, -13.0)}, {"t": "salvage", "p": Vector2(-1.4, -14.2)},
			{"t": "salvage", "p": Vector2(24.6, -5.8)}, {"t": "salvage", "p": Vector2(-24.8, 11.4)}, {"t": "salvage", "p": Vector2(0.6, 1.0)},
			{"t": "fish", "p": Vector2(13.6, 18.4), "face": Vector2(0, 1)},
		],
		"random": {"glass": [[3.0, 14.6], [14.6, 13.0], [-6.8, 5.8], [11.8, 6.6], [-5.6, -10.2], [6.8, -11.8], [-19.0, -10.6], [22.4, -8.4]], "glass_n": 4,
			"dig": [[8.8, 15.8], [-3.6, 2.0], [-10.2, -10.6], [-22.4, 13.4], [15.8, 3.2]], "dig_n": 2},
	},

	"stormhead": {
		"name": "Stormhead", "scene": "stormhead", "from_day": 51, "palette": "storm", "fog": 0.34, "danger": true,
		"blurb": "The Keeper learned the work here. There used to be a lighthouse on it.",
		"arrive": "Black rock, rain in the air, and at the top a ring of torn stone where a lighthouse stood. Not fallen. Taken. The Keeper would not come. He gave the girl his old coat, told her where the strongroom is, and asked her to bring back whatever is in it.",
		"rect": Rect2(-34, -26, 68, 52), "boat": Vector3(-16.4, 0, 21.0), "start": Vector3(-14.6, 0, 16.8), "boat_yaw": 165.0,
		"route": [Vector3(16.0, 0.0, -1.0), Vector3(28.0, 0.0, -12.0), Vector3(50.0, 0.0, -26.0)],
		"ground": [
			{"t": "beach", "c": Vector2(-13.0, 15.0), "r": Vector2(9.0, 4.6), "h": 0.62, "seed": 91},
			{"t": "rock", "c": Vector2(-6.0, 3.6), "r": Vector2(12.4, 7.6), "h": 2.2, "seed": 92, "flat": 0.16},
			{"t": "rock", "c": Vector2(3.0, -10.4), "r": Vector2(12.6, 7.4), "h": 5.0, "seed": 93, "flat": 0.12},
			{"t": "rock", "c": Vector2(18.4, 2.6), "r": Vector2(7.4, 6.4), "h": 3.0, "seed": 94, "flat": 0.16},
			{"t": "beach", "c": Vector2(14.6, 14.4), "r": Vector2(7.0, 4.2), "h": 0.62, "seed": 95},
			{"t": "rock", "c": Vector2(-24.0, -7.0), "r": Vector2(4.6, 4.6), "h": 4.4, "seed": 96, "flat": 0.3},
			{"t": "rock", "c": Vector2(-14.6, -18.0), "r": Vector2(4.0, 3.0), "h": 6.0, "seed": 97, "flat": 0.4},
			{"t": "rock", "c": Vector2(25.0, -14.0), "r": Vector2(4.6, 3.8), "h": 5.2, "seed": 98, "flat": 0.3},
			{"t": "rock", "c": Vector2(29.0, 12.0), "r": Vector2(3.0, 2.8), "h": 2.6, "seed": 99},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-12.6, 0.52, 13.2), Vector3(-11.6, 1.2, 11.4), Vector3(-10.6, 2.16, 8.6)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-3.6, 2.16, 1.3), Vector3(-3.0, 3.4, -1.2), Vector3(-2.4, 4.94, -4.4)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(4.6, 2.16, 3.8), Vector3(8.4, 2.55, 3.4), Vector3(12.4, 2.96, 3.0)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(16.8, 2.96, 6.6), Vector3(16.2, 1.8, 9.4), Vector3(15.4, 0.56, 12.2)]},
			{"t": "cut", "c": Vector2(-16.6, 13.6), "r": Vector2(1.4, 1.0), "h": -0.2},
			{"t": "cut", "c": Vector2(11.4, 15.0), "r": Vector2(1.3, 1.0), "h": -0.2},
		],
		"pieces": [
			{"k": "stump", "p": Vector3(3.6, 0, -11.6)},
			{"k": "lost_house", "p": Vector3(-10.0, 0, 2.6), "rot": 8.0},
			{"k": "band", "p": Vector3(9.8, 0, -7.4), "rot": -30.0}, {"k": "band", "p": Vector3(2.4, 0, 1.2), "rot": 24.0}, {"k": "band", "p": Vector3(22.2, 0, 5.4), "rot": 60.0},
			{"k": "band", "p": Vector3(-4.4, 0, -13.4), "rot": 100.0},
			{"k": "bell_frame", "p": Vector3(20.6, 0, -0.6), "rot": -14.0},
			{"k": "claw_marks", "p": Vector3(0.4, 0, -6.6)}, {"k": "claw_marks", "p": Vector3(14.0, 0, 0.2)},
			{"k": "ruin_wall", "p": Vector3(-3.4, 0, 6.8), "rot": -8.0, "len": 4.6}, {"k": "ruin_wall", "p": Vector3(-15.0, 0, 4.6), "rot": 80.0, "len": 3.4},
			{"k": "jetty_stubs", "p": Vector3(-20.4, 0, 17.4), "rot": 18.0}, {"k": "upturned", "p": Vector3(17.8, 0, 14.6), "rot": -18.0},
			{"k": "tree", "p": Vector3(-14.4, 0, -0.4)}, {"k": "tree", "p": Vector3(11.8, 0, -12.0), "s": 0.9}, {"k": "tree", "p": Vector3(23.4, 0, 1.8), "s": 0.9},
			{"k": "rocks", "p": Vector3(-8.6, 0, 15.4)}, {"k": "rocks", "p": Vector3(-6.6, 0, -8.8)}, {"k": "rocks", "p": Vector3(14.8, 0, 5.8)}, {"k": "rocks", "p": Vector3(9.8, 0, 13.0)},
			{"k": "driftwood", "p": Vector3(-11.0, 0, 16.6), "rot": 12.0}, {"k": "driftwood", "p": Vector3(13.0, 0, 16.4), "rot": 150.0},
			{"k": "crates", "p": Vector3(-5.6, 0, 1.6)}, {"k": "kelp", "p": Vector3(-21.0, 0, 8.0)}, {"k": "kelp", "p": Vector3(5.6, 0, 12.6)},
		],
		"items": [
			{"id": "storm_n1", "t": "note", "p": Vector2(-10.0, 5.4), "model": "it_carving", "note": "storm_1"},
			{"id": "storm_n2", "t": "note", "p": Vector2(17.8, -1.8), "model": "it_barrel_note", "note": "storm_2"},
			{"id": "storm_n3", "t": "note", "p": Vector2(-7.4, -11.4), "model": "it_bottle", "note": "storm_3"},
			{"id": "storm_n4", "t": "note", "p": Vector2(10.6, -10.0), "model": "it_oar", "note": "storm_4"},
			{"id": "storm_l1", "t": "lantern", "p": Vector2(-6.4, 4.6)},
			{"id": "storm_l2", "t": "lantern", "p": Vector2(19.8, 3.0), "big": true},
			{"id": "storm_l3", "t": "lantern", "p": Vector2(-0.6, -9.6)},
			{"id": "storm_key", "t": "key", "p": Vector2(15.6, 15.8), "text": "A strongroom key on a cork float, washed up under the old boat. Somebody threw this into the sea a long time ago. The sea has thought about it and brought it back."},
			{"id": "storm_crab", "t": "pet", "p": Vector2(12.6, 14.0), "pet": "helmcrab"},
			{"id": "storm_room", "t": "chest", "p": Vector2(3.6, -7.0), "model": "it_hatch", "needs_key": "storm_key", "needs_lit": ["storm_l1", "storm_l2", "storm_l3"],
				"locked": "The strongroom is under the doorstep, just where the Keeper said. It wants its key, and the girl wants every lantern on the rock lit before she turns her back on what is walking about up here.",
				"loot": {"brass": 160, "glass": 6}, "relic": "firstlamp", "open_text": "Oilcloth, then straw, then a small plain lamp with a dent in it, polished every day for years by somebody who loved it. Two sets of initials are scratched on the base. She lights it. It has no business burning as brightly as it does."},
			{"t": "salvage", "p": Vector2(-17.6, 15.6)}, {"t": "salvage", "p": Vector2(-12.6, 7.0)}, {"t": "salvage", "p": Vector2(3.6, 5.0)}, {"t": "salvage", "p": Vector2(7.6, -9.6), "model": "it_salvage"},
			{"t": "salvage", "p": Vector2(22.6, -1.0)}, {"t": "salvage", "p": Vector2(17.4, 13.0)}, {"t": "salvage", "p": Vector2(-3.4, -11.2)},
			{"t": "gather", "p": Vector2(-14.8, 14.0), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(18.8, 16.0), "model": "wild_urchin"},
			{"t": "fish", "p": Vector2(-9.6, 17.8), "face": Vector2(0, 1)},
		],
		"hazards": [
			{"k": "crab", "pts": [Vector2(-1.4, 4.4), Vector2(2.8, 3.2), Vector2(-2.0, 1.8)]},
			{"k": "crab", "pts": [Vector2(-3.4, -8.0), Vector2(-7.8, -10.4)]},
			{"k": "urchin", "pts": [Vector2(6.6, -6.4), Vector2(1.6, -5.8)]},
			{"k": "crab", "pts": [Vector2(16.4, 0.6), Vector2(21.8, 3.4), Vector2(18.0, 5.0)]},
			{"k": "urchin", "pts": [Vector2(12.0, -9.0), Vector2(9.4, -13.0)]},
		],
		"random": {"glass": [[-10.0, 14.2], [-13.4, 5.6], [0.4, 3.6], [-5.2, -7.0], [8.6, -12.6], [20.8, 5.0], [16.6, 3.8], [13.6, 12.6]], "glass_n": 5,
			"dig": [[-15.4, 16.2], [-7.0, 8.2], [10.8, 13.6], [19.0, 13.8], [-4.8, 4.0]], "dig_n": 3},
	},
	"town": {
		"name": "The Drowned Town", "scene": "drowned_town", "from_day": 63, "palette": "sunken", "danger": true, "under": true, "sunny": [[0.0, -2.6, 11.0], [3.4, -15.6, 9.0], [-15.6, 2.0, 9.0], [17.2, -5.0, 9.0], [0.6, 14.6, 8.0]],
		"blurb": "Pell has a spare helmet. There is a street down there, and a square with somebody standing in it.",
		"arrive": "The bell bumps down on the sand and Pell raps on the brass: go on, then. It is very quiet and very blue. A street runs up between houses with their doors open. The lamps along it are crystal, and dark. At the end of it, tall and patient, somebody in a long coat is holding up a lamp.",
		"rect": Rect2(-36, -28, 72, 54), "boat": Vector3(0.6, 0, 20.4), "start": Vector3(0.4, 0, 17.4), "boat_yaw": 0.0,
		"route": [Vector3(17.6, 0.0, -1.0), Vector3(22.0, 0.0, -9.0), Vector3(24.0, 0.0, -20.0)],
		"ground": [
			{"t": "flat", "c": Vector2(0.0, 3.0), "r": Vector2(26.0, 20.0), "h": 0.62, "seed": 111},
			{"t": "rock", "c": Vector2(0.0, -26.0), "r": Vector2(36.0, 5.0), "h": 7.5, "seed": 112, "flat": 0.4},
			{"t": "rock", "c": Vector2(-33.0, 0.0), "r": Vector2(6.0, 24.0), "h": 6.0, "seed": 113, "flat": 0.4},
			{"t": "rock", "c": Vector2(33.0, -2.0), "r": Vector2(6.0, 24.0), "h": 6.6, "seed": 114, "flat": 0.4},
			{"t": "rock", "c": Vector2(-17.4, 1.0), "r": Vector2(8.6, 8.6), "h": 2.4, "seed": 115, "flat": 0.1},
			{"t": "rock", "c": Vector2(17.6, -3.4), "r": Vector2(8.6, 8.4), "h": 3.0, "seed": 116, "flat": 0.1},
			{"t": "rock", "c": Vector2(0.0, -16.6), "r": Vector2(9.6, 5.4), "h": 2.0, "seed": 117, "flat": 0.1},
			{"t": "ramp", "w": 3.0, "pts": [Vector3(0.4, 0.64, 15.2), Vector3(0.9, 0.64, 11.0), Vector3(0.6, 0.64, 7.0), Vector3(0.0, 0.64, 3.6)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(0.0, 0.64, -7.6), Vector3(0.0, 1.2, -9.6), Vector3(0.0, 1.98, -12.2)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-5.6, 0.64, 4.4), Vector3(-7.8, 1.2, 4.0), Vector3(-10.8, 2.36, 3.4)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(5.8, 0.64, -1.6), Vector3(8.0, 1.5, -2.2), Vector3(11.0, 2.96, -3.0)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(17.6, 2.96, 3.2), Vector3(17.2, 2.0, 5.8), Vector3(16.8, 0.66, 9.0)]},
		],
		"pieces": [
			{"k": "plinth", "p": Vector3(0.0, 0, -2.6)},
			{"k": "town_tower", "p": Vector3(3.6, 0, -17.2)},
			{"k": "town_house", "p": Vector3(-4.8, 0, 11.6), "rot": 84.0}, {"k": "town_house", "p": Vector3(6.0, 0, 12.4), "rot": -86.0},
			{"k": "town_house", "p": Vector3(-6.0, 0, -5.8), "rot": 38.0}, {"k": "town_house", "p": Vector3(6.4, 0, 5.4), "rot": -78.0, "sign": true},
			{"k": "town_house", "p": Vector3(-17.6, 0, -2.6), "rot": 6.0}, {"k": "town_house", "p": Vector3(-21.2, 0, 4.2), "rot": 74.0, "s": 0.9},
			{"k": "town_house", "p": Vector3(17.4, 0, -7.6), "rot": -4.0}, {"k": "town_house", "p": Vector3(22.0, 0, -1.2), "rot": -70.0, "s": 0.92},
			{"k": "well", "p": Vector3(-13.6, 0, 1.2)},
			{"k": "ruin_wall", "p": Vector3(-3.6, 0, -13.4), "rot": 10.0, "len": 3.6}, {"k": "ruin_wall", "p": Vector3(-14.4, 0, 6.6), "rot": -12.0, "len": 3.8}, {"k": "ruin_wall", "p": Vector3(13.6, 0, 0.8), "rot": 74.0, "len": 3.0},
			{"k": "arch", "p": Vector3(0.6, 0, 15.6), "rot": 0.0, "s": 1.15},
			{"k": "upturned", "p": Vector3(-13.0, 0, 14.2), "rot": 34.0}, {"k": "crates", "p": Vector3(11.0, 0, 14.4)},
			{"k": "rocks", "p": Vector3(-8.6, 0, 16.6)}, {"k": "rocks", "p": Vector3(14.0, 0, 11.4)}, {"k": "rocks", "p": Vector3(-22.6, 0, 12.4), "s": 1.3}, {"k": "rocks", "p": Vector3(22.4, 0, 9.0), "s": 1.3}, {"k": "rocks", "p": Vector3(-10.6, 0, -9.8)},
			{"k": "coral", "p": Vector3(-7.4, 0, 14.6)}, {"k": "coral", "p": Vector3(9.4, 0, 9.2)}, {"k": "coral", "p": Vector3(-10.0, 0, 8.6)}, {"k": "coral", "p": Vector3(10.8, 0, -8.4)}, {"k": "coral", "p": Vector3(-22.0, 0, -4.4)}, {"k": "coral", "p": Vector3(21.6, 0, 4.4)},
			{"k": "kelp", "p": Vector3(-9.8, 0, 12.0)}, {"k": "kelp", "p": Vector3(12.4, 0, 6.8)}, {"k": "kelp", "p": Vector3(-9.0, 0, -8.6)}, {"k": "kelp", "p": Vector3(10.0, 0, -11.6)}, {"k": "kelp", "p": Vector3(-24.0, 0, 9.4)}, {"k": "kelp", "p": Vector3(24.0, 0, 5.8)},
		],
		"props": [
			{"model": "firstkeeper", "p": Vector3(0.0, 1.62, -2.6), "h": 5.0, "yaw": 0.0, "hide": ["crust1", "crust2", "crust3", "flame", "eyelight"], "dim": true, "act": "look", "still": true, "until": 76, "free": true},
		],
		"items": [
			{"id": "town_n1", "t": "note", "p": Vector2(-3.0, 9.0), "model": "it_carving", "note": "town_1"},
			{"id": "town_n2", "t": "note", "p": Vector2(0.4, -15.4), "model": "it_carving", "note": "town_2"},
			{"id": "town_n3", "t": "note", "p": Vector2(0.0, -0.2), "model": "it_carving", "note": "town_3"},
			{"id": "town_n4", "t": "note", "p": Vector2(-17.4, 0.8), "model": "it_bottle", "note": "town_4"},
			{"id": "town_l1", "t": "lantern", "p": Vector2(-1.6, 12.8), "crystal": true},
			{"id": "town_l2", "t": "lantern", "p": Vector2(3.6, 0.6), "crystal": true},
			{"id": "town_l3", "t": "lantern", "p": Vector2(-12.4, 3.8), "crystal": true},
			{"id": "town_l4", "t": "lantern", "p": Vector2(14.4, -4.0), "crystal": true},
			{"id": "town_guard", "t": "pet", "p": Vector2(-3.4, -16.0), "pet": "bellguard"},
			{"id": "town_bell", "t": "chest", "p": Vector2(3.6, -14.2), "model": "it_bell_door", "needs_lit": ["town_l1", "town_l2", "town_l3", "town_l4"],
				"locked": "The door of the bell tower. There are four small crystals set in it, one for each street lamp in the town, and all four are dark. Somebody wanted the streets lit before anybody rang that bell.",
				"loot": {"brass": 220, "glass": 10}, "relic": "tongue", "open_text": "The rope has gone. The bell has not. She can feel it in her teeth, going on and on, with nobody there. She climbs up inside and unhooks the tongue, which is very heavy and shaped like a fish, and for the first time in a very long while the town is quiet."},
			{"t": "salvage", "p": Vector2(4.6, 15.4)}, {"t": "salvage", "p": Vector2(-10.6, 15.8)}, {"t": "salvage", "p": Vector2(9.6, 2.2)}, {"t": "salvage", "p": Vector2(-15.0, -4.8)}, {"t": "salvage", "p": Vector2(-19.4, 1.4)},
			{"t": "salvage", "p": Vector2(20.0, -4.6)}, {"t": "salvage", "p": Vector2(14.0, -8.6)}, {"t": "salvage", "p": Vector2(-6.0, -15.0)}, {"t": "salvage", "p": Vector2(19.6, 11.4)},
			{"t": "gather", "p": Vector2(-18.6, 11.8), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(12.6, 16.0), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(8.0, -13.6), "model": "wild_urchin"},
		],
		"hazards": [
			{"k": "suit", "pts": [Vector2(1.2, 9.6), Vector2(0.4, 5.0), Vector2(-3.4, 3.6)]},
			{"k": "suit", "pts": [Vector2(12.6, -5.8), Vector2(18.8, -4.6), Vector2(19.0, -0.8)]},
			{"k": "crab", "pts": [Vector2(-16.0, 3.6), Vector2(-19.0, 1.6)]},
			{"k": "urchin", "pts": [Vector2(-5.0, 0.0), Vector2(-8.6, -2.6)]},
			{"k": "crab", "pts": [Vector2(5.6, -6.6), Vector2(-2.2, -7.8)]},
		],
		"random": {"glass": [[8.6, 16.0], [-6.6, 7.4], [3.4, -6.0], [-20.6, -1.8], [20.4, 1.6], [-13.0, 9.6], [11.6, 10.4], [-7.6, -12.0], [15.4, 1.4]], "glass_n": 6,
			"dig": [[-4.6, 16.4], [8.0, 9.6], [-15.4, 12.4], [18.0, 13.4], [-9.6, 5.8]], "dig_n": 3},
	},
	"stair": {
		"name": "The Keepers' Stair", "scene": "keepers_stair", "from_day": 71, "palette": "north", "fog": 0.0, "danger": true,
		"blurb": "The First Keepers' school, further north. They taught with light and mirrors.",
		"arrive": "Steps go up out of the sea and do not stop: terrace over terrace, pillars, and crystals growing wherever there is a crack. A beam of light as thin as a string goes out of one of them and ends at a wall. There is a crystal on a turntable beside it. The girl puts one hand on it, and it moves as if it had been oiled this morning.",
		"rect": Rect2(-34, -28, 68, 54), "boat": Vector3(-12.6, 0, 21.4), "start": Vector3(-11.0, 0, 17.4), "boat_yaw": 175.0,
		"route": [Vector3(17.6, 0.0, -1.0), Vector3(26.0, 0.0, -14.0), Vector3(38.0, 0.0, -34.0)],
		"ground": [
			{"t": "beach", "c": Vector2(-9.4, 15.8), "r": Vector2(9.6, 4.6), "h": 0.70, "seed": 121},
			{"t": "rock", "c": Vector2(-3.0, 4.6), "r": Vector2(15.4, 7.6), "h": 2.4, "seed": 122, "flat": 0.06},
			{"t": "rock", "c": Vector2(4.0, -9.0), "r": Vector2(15.0, 7.4), "h": 4.8, "seed": 123, "flat": 0.06},
			{"t": "rock", "c": Vector2(-2.0, -20.0), "r": Vector2(9.6, 5.0), "h": 7.0, "seed": 124, "flat": 0.06},
			{"t": "rock", "c": Vector2(19.6, 7.4), "r": Vector2(6.0, 5.4), "h": 1.7, "seed": 125, "flat": 0.14},
			{"t": "rock", "c": Vector2(-24.4, -4.0), "r": Vector2(4.6, 5.6), "h": 4.4, "seed": 126, "flat": 0.3},
			{"t": "rock", "c": Vector2(25.6, -12.0), "r": Vector2(4.6, 4.6), "h": 6.0, "seed": 127, "flat": 0.4},
			{"t": "rock", "c": Vector2(-18.6, -16.4), "r": Vector2(4.0, 3.6), "h": 5.4, "seed": 128, "flat": 0.4},
			{"t": "ramp", "w": 2.8, "pts": [Vector3(-9.8, 0.64, 15.8), Vector3(-9.5, 1.5, 13.5), Vector3(-9.1, 2.38, 11.3), Vector3(-8.6, 2.42, 9.6)]},
			{"t": "ramp", "w": 2.8, "pts": [Vector3(6.4, 2.42, 3.8), Vector3(6.4, 3.5, 0.8), Vector3(6.4, 4.80, -2.2), Vector3(6.4, 4.82, -4.4)]},
			{"t": "ramp", "w": 2.8, "pts": [Vector3(-2.0, 4.82, -10.2), Vector3(-2.0, 5.9, -12.8), Vector3(-2.0, 7.0, -15.4), Vector3(-2.0, 7.02, -17.2)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(11.0, 2.36, 6.2), Vector3(13.4, 2.1, 6.6), Vector3(16.2, 1.68, 7.0)]},
			{"t": "cut", "c": Vector2(20.6, 9.0), "r": Vector2(2.0, 1.5), "h": 0.75},
			{"t": "cut", "c": Vector2(-13.8, 14.8), "r": Vector2(1.4, 1.0), "h": -0.2},
		],
		"pieces": [
			{"k": "column", "p": Vector3(-12.6, 0, 7.4)}, {"k": "column", "p": Vector3(-12.8, 0, 1.4), "broken": true}, {"k": "column", "p": Vector3(-1.6, 0, 9.4)}, {"k": "column", "p": Vector3(4.0, 0, 9.2), "broken": true},
			{"k": "column", "p": Vector3(-7.2, 0, -7.4)}, {"k": "column", "p": Vector3(-7.4, 0, -11.4)}, {"k": "column", "p": Vector3(13.6, 0, -5.0)}, {"k": "column", "p": Vector3(14.4, 0, -9.4)}, {"k": "column", "p": Vector3(11.4, 0, -13.6), "broken": true},
			{"k": "column", "p": Vector3(-6.6, 0, -19.0)}, {"k": "column", "p": Vector3(2.6, 0, -19.0)}, {"k": "column", "p": Vector3(-6.4, 0, -22.4)}, {"k": "column", "p": Vector3(2.4, 0, -22.6)},
			{"k": "obelisk", "p": Vector3(-3.4, 0, 6.0)}, {"k": "obelisk", "p": Vector3(4.6, 0, -9.4)},
			{"k": "ruin_wall", "p": Vector3(8.8, 0, 8.6), "rot": 26.0, "len": 3.6}, {"k": "ruin_wall", "p": Vector3(-14.8, 0, 4.4), "rot": 86.0, "len": 3.4}, {"k": "ruin_wall", "p": Vector3(-1.0, 0, -5.4), "rot": -4.0, "len": 3.4},
			{"k": "crystals", "p": Vector3(-10.6, 0, -1.0)}, {"k": "crystals", "p": Vector3(16.4, 0, -11.6), "s": 1.1}, {"k": "crystals", "p": Vector3(22.8, 0, 5.0), "s": 0.8}, {"k": "crystals", "p": Vector3(-7.4, 0, -16.8), "s": 0.7}, {"k": "crystals", "p": Vector3(-17.4, 0, 12.6), "s": 0.6},
			{"k": "tree", "p": Vector3(9.6, 0, 3.6)}, {"k": "tree", "p": Vector3(-7.6, 0, -4.4), "s": 0.9}, {"k": "tree", "p": Vector3(18.0, 0, 10.6), "s": 0.8},
			{"k": "rocks", "p": Vector3(-5.0, 0, 17.4)}, {"k": "rocks", "p": Vector3(15.4, 0, 9.6)}, {"k": "driftwood", "p": Vector3(-15.8, 0, 17.0), "rot": 20.0},
			{"k": "jetty_stubs", "p": Vector3(-15.0, 0, 19.4), "rot": -10.0}, {"k": "kelp", "p": Vector3(-20.0, 0, 9.0)}, {"k": "coral", "p": Vector3(-3.0, 0, 15.4)},
		],
		"props": [{"model": "north_gate", "p": Vector3(-2.0, 6.9, -21.6), "h": 6.4, "yaw": 0.0, "free": true}],
		"blocks": [[-4.55, -21.6, 0.95], [0.55, -21.6, 0.95]],
		"beams": [{"p": Vector2(-13.6, 3.6), "dir": 0}, {"p": Vector2(12.6, -7.2), "dir": 4}],
		"items": [
			{"id": "stair_m1", "t": "turn", "p": Vector2(-6.4, 3.6), "dir": 0},
			{"id": "stair_m2", "t": "turn", "p": Vector2(-6.4, 8.2), "dir": 3},
			{"id": "stair_m3", "t": "turn", "p": Vector2(1.6, 8.2), "dir": 5},
			{"id": "stair_m4", "t": "turn", "p": Vector2(8.4, -7.2), "dir": 1},
			{"id": "stair_m5", "t": "turn", "p": Vector2(8.4, -11.6), "dir": 7},
			{"id": "stair_m6", "t": "turn", "p": Vector2(0.6, -11.6), "dir": 5},
			{"id": "stair_m7", "t": "turn", "p": Vector2(-5.0, -6.0), "dir": 1},
			{"id": "stair_r1", "t": "lantern", "p": Vector2(1.6, 1.0), "crystal": true, "receiver": true},
			{"id": "stair_r2", "t": "lantern", "p": Vector2(-5.0, -9.8), "crystal": true, "receiver": true},
			{"id": "stair_n1", "t": "note", "p": Vector2(-10.4, 5.8), "model": "it_carving", "note": "stair_1"},
			{"id": "stair_n2", "t": "note", "p": Vector2(4.6, 4.0), "model": "it_carving", "note": "stair_2"},
			{"id": "stair_n3", "t": "note", "p": Vector2(11.6, -10.6), "model": "it_carving", "note": "stair_3"},
			{"id": "stair_n4", "t": "note", "p": Vector2(-4.4, -18.6), "model": "it_carving", "note": "stair_4"},
			{"id": "stair_angler", "t": "pet", "p": Vector2(19.0, 7.2), "pet": "angler"},
			{"id": "stair_top", "t": "chest", "p": Vector2(-2.0, -19.4), "model": "it_vault", "needs_lit": ["stair_r1", "stair_r2"],
				"locked": "A stone box under the arch, with no lid and no lock, and two dark crystals let into the front of it. Two crystals on the terraces below are dark as well. It is not a very hard riddle, and it is a long way down.",
				"loot": {"brass": 260, "glass": 12}, "relic": "keystone", "open_text": "The front folds away like paper. Inside is a wedge of clear crystal as long as her arm: the keystone of the first lamp room anybody ever built. Held up to the sun, it throws a small round lighthouse on the wall."},
			{"t": "salvage", "p": Vector2(-6.4, 15.0)}, {"t": "salvage", "p": Vector2(-14.0, 16.8)}, {"t": "salvage", "p": Vector2(-9.4, 1.0)}, {"t": "salvage", "p": Vector2(8.8, 6.0)}, {"t": "salvage", "p": Vector2(17.2, 5.0)},
			{"t": "salvage", "p": Vector2(-4.6, -9.4)}, {"t": "salvage", "p": Vector2(12.0, -3.4)}, {"t": "salvage", "p": Vector2(3.4, -14.0)}, {"t": "salvage", "p": Vector2(0.6, -21.0)},
			{"t": "gather", "p": Vector2(22.4, 8.4), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(-3.4, 16.8), "model": "wild_urchin"},
			{"t": "fish", "p": Vector2(-7.4, 18.6), "face": Vector2(0, 1)},
		],
		"hazards": [
			{"k": "splinter", "pts": [Vector2(-1.0, 3.0), Vector2(3.4, 6.4), Vector2(6.0, 3.4)]},
			{"k": "splinter", "pts": [Vector2(2.6, -7.6), Vector2(5.8, -12.4), Vector2(10.4, -9.0)]},
			{"k": "crab", "pts": [Vector2(-9.0, 7.0), Vector2(-4.0, 1.4)]},
			{"k": "glassback", "pts": [Vector2(1.6, -8.6), Vector2(-3.6, -8.0)]},
			{"k": "crab", "pts": [Vector2(16.8, 8.4), Vector2(20.6, 5.6)]},
		],
		"random": {"glass": [[-16.0, 15.0], [-7.4, 6.4], [2.6, 3.4], [6.0, 7.0], [21.4, 6.6], [9.8, -5.8], [-0.4, -8.8], [6.6, -13.2], [-4.0, -20.6], [-11.4, 3.2]], "glass_n": 7,
			"dig": [[-11.8, 15.6], [-5.6, 17.0], [18.6, 9.4], [7.2, 4.6]], "dig_n": 3},
	},
	"winter": {
		"name": "The Winter Station", "scene": "winter_station", "from_day": 81, "palette": "ice", "danger": true, "snow": 1.0,
		"blurb": "A red cabin at the edge of the ice. Somebody has left three flags up and not come back.",
		"arrive": "The boat bumps through ice as thin as window glass. There is a red cabin with snow up to its elbows, three flags on a mast, and a sledge packed for a journey nobody went on. In a blue cave beside the door a grey seal opens one eye. The seal beside her opens both.",
		"rect": Rect2(-34, -28, 68, 54), "boat": Vector3(3.9, 0, 20.4), "start": Vector3(0.5, 0, 14.8), "boat_yaw": 190.0,
		"route": [Vector3(17.6, 0.0, -1.0), Vector3(28.0, 0.0, -16.0), Vector3(36.0, 0.0, -36.0)],
		"ground": [
			{"t": "beach", "c": Vector2(0.0, 15.0), "r": Vector2(11.0, 4.6), "h": 0.72, "seed": 131},
			{"t": "rock", "c": Vector2(-1.0, 1.6), "r": Vector2(14.6, 9.0), "h": 2.2, "seed": 132, "flat": 0.05},
			{"t": "rock", "c": Vector2(-17.0, -7.0), "r": Vector2(8.0, 7.0), "h": 4.6, "seed": 133, "flat": 0.10},
			{"t": "rock", "c": Vector2(4.4, -15.0), "r": Vector2(13.0, 6.2), "h": 5.2, "seed": 134, "flat": 0.08},
			{"t": "rock", "c": Vector2(19.6, 4.4), "r": Vector2(6.4, 6.0), "h": 1.6, "seed": 135, "flat": 0.12},
			{"t": "rock", "c": Vector2(-6.0, -23.6), "r": Vector2(9.0, 3.6), "h": 8.4, "seed": 136, "flat": 0.4},
			{"t": "rock", "c": Vector2(-22.4, 8.6), "r": Vector2(4.4, 4.0), "h": 2.4, "seed": 137, "flat": 0.4},
			{"t": "rock", "c": Vector2(26.0, -8.0), "r": Vector2(4.4, 4.6), "h": 5.2, "seed": 138, "flat": 0.4},
			{"t": "ramp", "w": 3.0, "pts": [Vector3(0.5, 0.68, 14.6), Vector3(0.5, 1.5, 12.7), Vector3(0.4, 2.18, 10.9), Vector3(0.2, 2.22, 9.0)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-8.4, 2.22, 3.4), Vector3(-9.8, 3.0, 1.9), Vector3(-11.6, 4.5, -0.6), Vector3(-13.4, 4.62, -3.0)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(8.6, 2.22, -4.0), Vector3(8.8, 3.6, -7.0), Vector3(8.6, 5.18, -10.4), Vector3(8.0, 5.22, -12.2)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(11.4, 2.18, 4.0), Vector3(13.8, 1.9, 4.2), Vector3(16.4, 1.58, 4.4)]},
			{"t": "cut", "c": Vector2(20.6, 6.0), "r": Vector2(1.9, 1.4), "h": 0.95},
			{"t": "cut", "c": Vector2(-7.4, 15.6), "r": Vector2(1.4, 1.0), "h": -0.2},
		],
		"pieces": [
			{"k": "winter_cabin", "p": Vector3(3.0, 0, -0.6), "rot": -30.0},
			{"k": "ice_cave", "p": Vector3(-5.6, 0, -2.2), "rot": 14.0},
			{"k": "dock", "p": Vector3(0.5, 0, 18.8)},
			{"k": "sledge", "p": Vector3(-5.0, 0, 5.0), "rot": 62.0},
			{"k": "sextant", "p": Vector3(8.6, 0, 3.0), "rot": -12.0},
			{"k": "signal_mast", "p": Vector3(9.0, 0, -0.6)},
			{"k": "crates", "p": Vector3(-2.2, 0, 2.6)},
			{"k": "rope_fence", "p": Vector3(4.6, 0, 9.2), "rot": 6.0, "len": 4.6}, {"k": "rope_fence", "p": Vector3(-4.0, 0, 9.4), "rot": -4.0, "len": 4.4}, {"k": "rope_fence", "p": Vector3(11.0, 0, 6.2), "rot": 52.0, "len": 2.8},
			{"k": "redberry", "p": Vector3(-8.6, 0, 6.2)}, {"k": "redberry", "p": Vector3(-2.6, 0, 7.6), "s": 0.9}, {"k": "redberry", "p": Vector3(12.0, 0, -0.6)}, {"k": "redberry", "p": Vector3(-1.4, 0, -4.6)}, {"k": "redberry", "p": Vector3(-18.6, 0, -4.0)}, {"k": "redberry", "p": Vector3(1.6, 0, -13.0)}, {"k": "redberry", "p": Vector3(17.4, 0, 7.4), "s": 0.9},
			{"k": "crystals_ice", "p": Vector3(-21.0, 0, -9.6), "s": 1.2}, {"k": "crystals_ice", "p": Vector3(13.4, 0, -16.4), "s": 1.3}, {"k": "crystals_ice", "p": Vector3(-1.6, 0, -17.6)}, {"k": "crystals_ice", "p": Vector3(22.8, 0, 2.4), "s": 0.9}, {"k": "crystals_ice", "p": Vector3(-10.6, 0, 14.8), "s": 0.8},
			{"k": "rocks", "p": Vector3(5.8, 0, 15.8)}, {"k": "rocks", "p": Vector3(-13.6, 0, -9.6)}, {"k": "cairn", "p": Vector3(4.6, 0, -16.6)},
			{"k": "driftwood", "p": Vector3(-5.6, 0, 17.0), "rot": 16.0},
		],
		"props": [{"model": "greyseal", "p": Vector3(-5.35, 2.62, -0.98), "h": 0.74, "yaw": 34.0, "free": true, "alive": true}],
		"items": [
			{"id": "winter_n1", "t": "note", "p": Vector2(6.6, 5.0), "model": "it_carving", "note": "winter_1"},
			{"id": "winter_n2", "t": "note", "p": Vector2(-17.4, -9.0), "model": "it_barrel_note", "note": "winter_2"},
			{"id": "winter_n3", "t": "note", "p": Vector2(7.6, -14.8), "model": "it_bottle", "note": "winter_3"},
			{"id": "winter_n4", "t": "note", "p": Vector2(18.4, 2.2), "model": "it_carving", "note": "winter_4"},
			{"id": "winter_l1", "t": "lantern", "p": Vector2(-10.8, 4.6)},
			{"id": "winter_l2", "t": "lantern", "p": Vector2(-15.4, -7.4)},
			{"id": "winter_l3", "t": "lantern", "p": Vector2(4.4, -12.4)},
			{"id": "winter_fish", "t": "pet", "p": Vector2(20.4, 6.5), "pet": "jumperfish"},
			{"id": "winter_box", "t": "chest", "p": Vector2(0.6, -15.4), "model": "it_icebox", "needs_lit": ["winter_l1", "winter_l2", "winter_l3"],
				"locked": "There is a sea chest in there, and about two feet of ice round it. She breathes on it. Nothing happens. It would take something warm, and a good deal of it: every lamp on the station, for a start.",
				"loot": {"brass": 280, "glass": 12}, "relic": "flags", "open_text": "With all three lamps burning the ice lets go with a sigh. Inside is a set of signal flags, folded very small, and a card that says which means what. The last one has been added in pencil. It is yellow, and it means: we have jam."},
			{"t": "salvage", "p": Vector2(-3.6, 14.4)}, {"t": "salvage", "p": Vector2(-8.4, 7.4)}, {"t": "salvage", "p": Vector2(7.0, 7.0)}, {"t": "salvage", "p": Vector2(-20.4, -5.6)}, {"t": "salvage", "p": Vector2(-14.4, -10.6)},
			{"t": "salvage", "p": Vector2(10.6, -13.0)}, {"t": "salvage", "p": Vector2(-3.6, -14.6)}, {"t": "salvage", "p": Vector2(22.6, 7.6)}, {"t": "salvage", "p": Vector2(5.6, -5.4)},
			{"t": "gather", "p": Vector2(-8.4, 13.6), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(17.0, 9.0), "model": "wild_urchin"},
			{"t": "fish", "p": Vector2(-2.6, 18.0), "face": Vector2(0, 1)},
		],
		"hazards": [
			{"k": "splinter", "pts": [Vector2(-9.0, 5.4), Vector2(-6.6, 7.8), Vector2(-7.6, 3.6)]},
			{"k": "crab", "pts": [Vector2(-16.8, -3.6), Vector2(-19.0, -8.2)]},
			{"k": "splinter", "pts": [Vector2(6.4, -16.6), Vector2(11.4, -15.0), Vector2(6.0, -12.6)]},
			{"k": "crab", "pts": [Vector2(16.6, 6.0), Vector2(20.4, 3.0)]},
		],
		"random": {"glass": [[-1.6, 13.8], [3.6, 13.6], [-12.4, 5.4], [10.0, 5.2], [-19.6, -9.0], [-12.8, -6.6], [2.2, -17.0], [11.6, -11.4], [16.4, 2.0], [23.4, 5.0]], "glass_n": 7,
			"dig": [[-6.0, 15.4], [2.4, 7.2], [-7.6, 8.4], [-16.6, -11.4], [8.8, -16.8]], "dig_n": 3},
	},
	"theatre": {
		"name": "The Pearl Theatre", "scene": "pearl_theatre", "from_day": 85, "palette": "ruin", "danger": true,
		"blurb": "A stage under a shell as big as a house. The curtains are open. Nobody has come.",
		"arrive": "Somebody once built a theatre here, for sailors, with a shell to throw the sound out to sea. The seats are swept. The curtains are tied back. It has the feeling of a room in which everybody has just stopped talking.",
		"rect": Rect2(-34, -28, 68, 54), "boat": Vector3(2.4, 0, 20.4), "start": Vector3(-1.0, 0, 14.8), "boat_yaw": 190.0,
		"route": [Vector3(15.6, 0.0, -4.0), Vector3(26.0, 0.0, 4.0), Vector3(44.0, 0.0, -8.0)],
		"ground": [
			{"t": "beach", "c": Vector2(-1.0, 15.4), "r": Vector2(11.0, 4.6), "h": 0.72, "seed": 141},
			{"t": "rock", "c": Vector2(0.0, -1.4), "r": Vector2(16.4, 11.8), "h": 2.0, "seed": 142, "flat": 0.04},
			{"t": "rock", "c": Vector2(-23.0, -4.0), "r": Vector2(6.6, 6.8), "h": 3.4, "seed": 143, "flat": 0.10},
			{"t": "rock", "c": Vector2(22.8, -2.6), "r": Vector2(6.6, 6.6), "h": 3.0, "seed": 144, "flat": 0.10},
			{"t": "rock", "c": Vector2(0.0, -21.6), "r": Vector2(15.0, 4.0), "h": 6.4, "seed": 145, "flat": 0.4},
			{"t": "rock", "c": Vector2(-24.0, 11.4), "r": Vector2(4.0, 3.6), "h": 2.4, "seed": 146, "flat": 0.4},
			{"t": "ramp", "w": 3.2, "pts": [Vector3(-1.0, 0.68, 14.6), Vector3(-1.0, 1.4, 12.8), Vector3(-0.8, 1.98, 11.0), Vector3(-0.4, 2.02, 8.6)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(-12.0, 2.02, 2.2), Vector3(-14.0, 2.7, 1.2), Vector3(-16.4, 3.42, -0.4), Vector3(-19.0, 3.44, -1.8)]},
			{"t": "ramp", "w": 2.6, "pts": [Vector3(12.0, 2.02, 1.4), Vector3(14.0, 2.5, 0.8), Vector3(16.2, 3.02, 0.0), Vector3(18.6, 3.04, -0.8)]},
			{"t": "cut", "c": Vector2(6.8, 15.6), "r": Vector2(1.4, 1.0), "h": -0.2},
		],
		"pieces": [
			{"k": "shell_stage", "p": Vector3(0.0, 0, -5.0)},
			{"k": "wave_banner", "p": Vector3(-7.8, 0, 1.4)}, {"k": "wave_banner", "p": Vector3(7.4, 0, 1.4)},
			{"k": "dock", "p": Vector3(-1.0, 0, 18.8)},
			{"k": "stage_props", "p": Vector3(-23.2, 0, -5.4), "rot": 8.0},
			{"k": "crates", "p": Vector3(24.6, 0, -1.0)}, {"k": "stage_props", "p": Vector3(23.4, 0, -6.0), "rot": -10.0, "s": 0.9},
			{"k": "rope_fence", "p": Vector3(4.6, 0, 9.0), "rot": 8.0, "len": 5.0}, {"k": "rope_fence", "p": Vector3(-6.4, 0, 9.2), "rot": -6.0, "len": 5.0},
			{"k": "tree", "p": Vector3(-11.8, 0, -7.0)}, {"k": "tree", "p": Vector3(12.0, 0, -7.4)}, {"k": "tree", "p": Vector3(-19.6, 0, -8.0), "s": 0.9}, {"k": "tree", "p": Vector3(19.4, 0, -6.8), "s": 0.9}, {"k": "tree", "p": Vector3(11.6, 0, 6.6), "s": 0.8},
			{"k": "column", "p": Vector3(-10.6, 0, 5.4)}, {"k": "column", "p": Vector3(9.8, 0, 5.2), "broken": true}, {"k": "column", "p": Vector3(-27.0, 0, -2.0), "broken": true},
			{"k": "rocks", "p": Vector3(4.4, 0, 16.6)}, {"k": "driftwood", "p": Vector3(-7.0, 0, 17.0), "rot": 14.0}, {"k": "coral", "p": Vector3(9.0, 0, 13.6)}, {"k": "kelp", "p": Vector3(-14.0, 0, 13.0)},
		],
		"items": [
			{"id": "theatre_n1", "t": "note", "p": Vector2(3.0, 7.8), "model": "it_carving", "note": "theatre_1"},
			{"id": "theatre_n2", "t": "note", "p": Vector2(-25.8, -5.6), "model": "it_barrel_note", "note": "theatre_2"},
			{"id": "theatre_n3", "t": "note", "p": Vector2(26.0, -4.4), "model": "it_bottle", "note": "theatre_3"},
			{"id": "theatre_n4", "t": "note", "p": Vector2(5.6, -10.6), "model": "it_carving", "note": "theatre_4"},
			{"id": "theatre_l1", "t": "lantern", "p": Vector2(-9.2, -3.4)},
			{"id": "theatre_l2", "t": "lantern", "p": Vector2(9.2, -3.4)},
			{"id": "theatre_l3", "t": "lantern", "p": Vector2(-20.6, -1.8)},
			{"id": "theatre_l4", "t": "lantern", "p": Vector2(20.4, -1.4)},
			{"id": "theatre_trap", "t": "chest", "p": Vector2(0.0, -0.9), "model": "it_hatch", "needs_lit": ["theatre_l1", "theatre_l2", "theatre_l3", "theatre_l4"],
				"locked": "A trapdoor in front of the stage. There is a notice nailed to it: NOT UNTIL ALL FOUR LIGHTS ARE UP. It is not signed, but it has the look of a man who has been disappointed before.",
				"loot": {"brass": 300, "glass": 12}, "relic": "pearl", "open_text": "Under the stage there is a sheet of tin for thunder, a box of moustaches, and a pearl the size of an egg, wrapped in the last page of a play. On the page the lamp comes back on. Somebody has crossed that out. Somebody else has written it in again, larger."},
			{"t": "salvage", "p": Vector2(-5.4, 14.0)}, {"t": "salvage", "p": Vector2(4.0, 13.6)}, {"t": "salvage", "p": Vector2(-12.6, 5.4)}, {"t": "salvage", "p": Vector2(-7.6, -9.4)}, {"t": "salvage", "p": Vector2(12.4, 3.6)},
			{"t": "salvage", "p": Vector2(-22.0, -8.4)}, {"t": "salvage", "p": Vector2(21.4, 1.4)}, {"t": "salvage", "p": Vector2(9.6, -9.6)}, {"t": "salvage", "p": Vector2(7.4, 6.8)},
			{"t": "gather", "p": Vector2(-8.4, 15.8), "model": "wild_urchin"}, {"t": "gather", "p": Vector2(26.2, 0.8), "model": "wild_urchin"},
			{"t": "fish", "p": Vector2(-4.4, 18.0), "face": Vector2(0, 1)},
		],
		"hazards": [
			{"k": "jestercrab", "pts": [Vector2(-3.0, 3.4), Vector2(3.4, 3.6), Vector2(0.4, 6.4)]},
			{"k": "jestercrab", "pts": [Vector2(-10.4, 1.6), Vector2(-12.6, -3.4)]},
			{"k": "jestercrab", "pts": [Vector2(20.0, 0.4), Vector2(25.6, -2.4)]},
			{"k": "crab", "pts": [Vector2(-24.0, -2.0), Vector2(-20.6, -6.0)]},
		],
		"random": {"glass": [[-3.6, 13.6], [2.6, 15.8], [-9.0, 7.6], [6.4, 3.8], [-13.6, -1.4], [13.6, -3.4], [-3.8, -11.4], [-26.4, -3.6], [23.6, 1.8], [10.6, 1.0]], "glass_n": 7,
			"dig": [[-6.6, 15.8], [6.0, 14.0], [-5.6, 6.4], [13.4, -0.8], [-21.0, -4.4]], "dig_n": 3},
	},
	"mangrove": {
		"name": "The Mangrove Lookout", "scene": "mangrove_lookout", "from_day": 89, "palette": "swamp", "danger": true, "fog": 0.12,
		"blurb": "Trees on stilts, boardwalks, and a telescope somebody has left pointing at us.",
		"arrive": "There is no island here, only mud and roots, and a great many planks. The trees stand up out of the water on their fingertips. In the middle is a hut with a straw hat of a roof, and a telescope in it. It is pointing at the lighthouse.",
		"rect": Rect2(-34, -28, 68, 54), "boat": Vector3(3.4, 0, 21.0), "start": Vector3(0.0, 0, 14.6), "boat_yaw": 190.0,
		"route": [Vector3(15.6, 0.0, -4.0), Vector3(28.0, 0.0, -2.0), Vector3(46.0, 0.0, 10.0)],
		"ground": [
			{"t": "beach", "c": Vector2(0.0, 15.0), "r": Vector2(9.0, 4.4), "h": 0.86, "seed": 151},
			{"t": "beach", "c": Vector2(0.0, 2.0), "r": Vector2(11.0, 7.4), "h": 1.0, "seed": 152},
			{"t": "rock", "c": Vector2(1.5, -5.2), "r": Vector2(7.0, 5.6), "h": 2.3, "seed": 153, "flat": 0.05},
			{"t": "beach", "c": Vector2(-19.0, 4.0), "r": Vector2(8.0, 7.0), "h": 0.96, "seed": 154},
			{"t": "beach", "c": Vector2(19.0, 3.0), "r": Vector2(8.0, 7.0), "h": 0.96, "seed": 155},
			{"t": "beach", "c": Vector2(-15.0, -14.0), "r": Vector2(8.6, 6.0), "h": 1.0, "seed": 156},
			{"t": "beach", "c": Vector2(16.0, -14.0), "r": Vector2(8.6, 6.0), "h": 1.0, "seed": 157},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(0.0, 0.92, 12.2), Vector3(-0.6, 1.0, 10.4), Vector3(0.4, 1.05, 8.4), Vector3(0.0, 1.02, 6.2)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(-7.0, 1.02, 2.6), Vector3(-9.4, 1.1, 3.8), Vector3(-12.0, 1.1, 3.4), Vector3(-14.6, 1.0, 4.2)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(7.0, 1.02, 2.4), Vector3(9.4, 1.1, 1.4), Vector3(12.0, 1.1, 2.6), Vector3(14.6, 1.0, 2.8)]},
			{"t": "ramp", "w": 2.4, "pts": [Vector3(1.5, 1.04, 3.8), Vector3(1.5, 1.6, 2.0), Vector3(1.5, 2.34, 0.2), Vector3(1.5, 2.36, -1.2)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(-18.4, 1.0, -0.4), Vector3(-19.4, 1.1, -3.4), Vector3(-17.6, 1.1, -6.4), Vector3(-16.6, 1.02, -10.0)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(18.4, 1.0, -1.2), Vector3(19.6, 1.1, -4.0), Vector3(18.0, 1.1, -6.8), Vector3(17.2, 1.02, -10.0)]},
			{"t": "ramp", "w": 2.2, "pts": [Vector3(-9.4, 1.02, -14.4), Vector3(-5.0, 1.12, -15.4), Vector3(0.4, 1.12, -14.4), Vector3(5.6, 1.12, -15.4), Vector3(10.2, 1.02, -14.4)]},
		],
		"pieces": [
			{"k": "lookout", "p": Vector3(1.5, 0, -5.0)},
			{"k": "mangrove", "p": Vector3(-5.6, 0, -4.6), "s": 1.15}, {"k": "mangrove", "p": Vector3(8.4, 0, -6.0), "s": 1.05}, {"k": "mangrove", "p": Vector3(-24.0, 0, 1.4)}, {"k": "mangrove", "p": Vector3(24.4, 0, 0.4), "s": 1.05},
			{"k": "mangrove", "p": Vector3(-20.6, 0, -16.6), "s": 1.1}, {"k": "mangrove", "p": Vector3(21.6, 0, -16.4), "s": 1.1}, {"k": "mangrove", "p": Vector3(-8.0, 0, 14.6), "s": 0.85}, {"k": "mangrove", "p": Vector3(9.4, 0, 15.4), "s": 0.9}, {"k": "mangrove", "p": Vector3(0.6, 0, -21.4), "s": 1.2},
			{"k": "dock", "p": Vector3(0.0, 0, 18.8)},
			{"k": "reeds", "p": Vector3(-5.0, 0, 6.4)}, {"k": "reeds", "p": Vector3(5.4, 0, 6.6)}, {"k": "reeds", "p": Vector3(-22.0, 0, 8.6)}, {"k": "reeds", "p": Vector3(21.0, 0, 8.4)}, {"k": "reeds", "p": Vector3(-10.0, 0, -11.2)}, {"k": "reeds", "p": Vector3(11.4, 0, -11.6)},
			{"k": "reeds", "p": Vector3(-14.6, 0, 8.6)}, {"k": "reeds", "p": Vector3(14.4, 0, 7.4)}, {"k": "reeds", "p": Vector3(5.4, 0, 13.0)}, {"k": "reeds", "p": Vector3(-20.6, 0, -11.4)},
			{"k": "crates", "p": Vector3(23.0, 0, 5.4)}, {"k": "upturned", "p": Vector3(-20.4, 0, 6.2), "rot": 24.0}, {"k": "driftwood", "p": Vector3(4.6, 0, 16.6), "rot": 20.0},
		],
		"items": [
			{"id": "mangrove_glass", "t": "look", "p": Vector2(1.5, -1.9), "model": "it_none"},
			{"id": "mangrove_n1", "t": "note", "p": Vector2(-2.6, 3.4), "model": "it_carving", "note": "mangrove_1"},
			{"id": "mangrove_n2", "t": "note", "p": Vector2(-22.0, 4.6), "model": "it_barrel_note", "note": "mangrove_2"},
			{"id": "mangrove_n3", "t": "note", "p": Vector2(20.8, 0.8), "model": "it_bottle", "note": "mangrove_3"},
			{"id": "mangrove_n4", "t": "note", "p": Vector2(0.4, -15.6), "model": "it_carving", "note": "mangrove_4"},
			{"id": "mangrove_l1", "t": "lantern", "p": Vector2(-5.6, 0.4)},
			{"id": "mangrove_l2", "t": "lantern", "p": Vector2(-16.8, 6.8)},
			{"id": "mangrove_l3", "t": "lantern", "p": Vector2(17.4, 5.8)},
			{"id": "mangrove_nest", "t": "chest", "p": Vector2(14.4, -16.4), "model": "it_nestbox", "needs_lit": ["mangrove_l1", "mangrove_l2", "mangrove_l3"],
				"locked": "A nest as big as a bath, up on four sticks, with one blue egg in it and something underneath that is not an egg. Every time she reaches out, a heron clears its throat somewhere behind her. It does not care for being visited in the dark.",
				"loot": {"brass": 300, "glass": 12}, "relic": "spyglass", "open_text": "With the lamps lit the heron can see who it is, and that seems to be all it wanted. It stands up, very politely, and steps to one side. Under the egg is the other half of the telescope."},
			{"t": "salvage", "p": Vector2(-3.6, 14.4)}, {"t": "salvage", "p": Vector2(3.6, 14.0)}, {"t": "salvage", "p": Vector2(-8.0, 0.4)}, {"t": "salvage", "p": Vector2(6.0, 4.6)}, {"t": "salvage", "p": Vector2(-17.6, 1.6)},
			{"t": "salvage", "p": Vector2(22.6, 3.0)}, {"t": "salvage", "p": Vector2(-13.0, -16.6)}, {"t": "salvage", "p": Vector2(18.6, -12.6)}, {"t": "salvage", "p": Vector2(-17.6, -13.0)},
			{"t": "gather", "p": Vector2(-23.0, 6.8), "model": "wild_spearcrab"}, {"t": "gather", "p": Vector2(12.4, -17.0), "model": "wild_spearcrab"},
			{"t": "fish", "p": Vector2(-2.6, 17.4), "face": Vector2(0, 1)},
		],
		"hazards": [
			{"k": "crab", "pts": [Vector2(-5.0, 3.0), Vector2(-1.6, 5.4), Vector2(4.6, 3.6)]},
			{"k": "pipecroc", "pts": [Vector2(-16.0, 2.6), Vector2(-19.6, 6.0)]},
			{"k": "crab", "pts": [Vector2(16.4, 1.0), Vector2(20.0, 5.4)]},
			{"k": "pipecroc", "pts": [Vector2(-18.0, -14.4), Vector2(-12.4, -14.0)]},
		],
		"random": {"glass": [[-1.6, 13.4], [5.6, 14.8], [-7.6, 4.2], [8.0, 4.0], [-21.4, 2.0], [19.0, 7.0], [-15.0, -11.6], [17.6, -16.6], [-11.6, -16.4], [20.6, -13.4]], "glass_n": 7,
			"dig": [[-5.6, 15.6], [2.8, 6.0], [-16.6, 5.0], [16.0, 4.4], [-14.0, -12.4], [15.0, -12.6]], "dig_n": 4},
	},
}

# what the girl reads (the journal keeps every one she finds)
const NOTES := {
	"mangrove_1": {"title": "Rules of the Lookout", "text": "1. Do not lean on the rail. 2. Do not feed the crocodile. 3. If the crocodile begins to play, do not dance, it only encourages him. 4. Write down everything you see. 5. EVERYTHING, Bertram."},
	"mangrove_2": {"title": "Bertram's Notebook", "text": "Tuesday. Mud. Wednesday. Mud, and a heron. Thursday. A light out at sea where there is no rock for it to stand on. I looked at it through the glass for an hour and I could not find what was holding it up. Friday. I have not written anything for Friday. I do not remember Friday."},
	"mangrove_3": {"title": "A Letter in a Rum Bottle", "text": "The big tree on the point was the first of all of them. My grandmother tied her boat to it. When we came down this morning it had gone, and there were footprints, and they were roots. It has taken the boat. It is walking towards that light."},
	"mangrove_4": {"title": "Carved on a Plank", "text": "It is not angry. It is dreaming, and something has got into the dream. It cannot be hurried and it cannot be stopped, but it will not step over a net, and it is careful of the heron."},
	"theatre_1": {"title": "A Playbill", "text": "TONIGHT, weather permitting, THE PEARL PLAYERS present THE LAMP AT THE END OF THE WORLD, a tragedy in three acts, with a Very Large Sea Monster (Mr Pym). Bring a cushion. Bring a second cushion for act three."},
	"theatre_2": {"title": "The Prompter's Book", "text": "ACT THREE. The lamp goes out. The stage is quite dark. PYM: Who is there? (He waits. Nobody is there.) And against the line, in pencil, very small: tonight somebody answered."},
	"theatre_3": {"title": "A Letter, Not Posted", "text": "Dear Ma, we have a new patron. He sits right at the back every night and never claps. You cannot see him, only his two eyes, like lamps a long way off. He has asked Mr Pym to come and play for him in private. It is very good money. The rest of us are to go along and be the crabs."},
	"theatre_4": {"title": "Cut into the Back of the Shell", "text": "HE IS NOT CRYING. THAT IS THE MASK. Lower down, in a hurry: you cannot touch him while the crabs are dancing. Stop the dance. Then the mask comes off, and it is only old Pym."},
	"winter_1": {"title": "The Station Log, first page", "text": "Wind north, force six. Ice on everything, including the porridge. Flags up as ordered: white for KEEP OFF, blue for I SEE YOU, yellow for WE HAVE JAM. In eleven winters nobody has ever answered the yellow one."},
	"winter_2": {"title": "The Station Log, a later page", "text": "There is a light on the ice to the north that was not there last winter. It does not flicker. The whales have been going to look at it. They pass in the evening, very slowly, one behind another. They do not come back past."},
	"winter_3": {"title": "The Station Log, the last page", "text": "One came back tonight. Somebody has bolted a jaw of iron on her, and hung her with chains, and hung the chains with lamps, and every lamp is dead. She went by so close that the cups rang. I am going to find out who does that to a whale. Feed the seal. He likes jam. - H."},
	"winter_4": {"title": "Scratched on the Ice", "text": "Three lines, cut with a boat hook, and the ice has nearly healed over them. IT IS NOT HER. IT IS WHAT SHE IS CARRYING. BREAK THE ICE OFF HER BACK AND SHE WILL REMEMBER WHICH WAY IS DOWN."},
	"town_1": {"title": "Pencil Marks on a Door Frame", "text": "Nine lines, one over the other, each with a name and a date. ILSE. ILSE. TOM. ILSE. TOM. The last one is higher than the girl, and beside it in a different hand: Tom says he is taller than the lamp now. He is not. We measured."},
	"town_2": {"title": "The Bell-Ringer's Slate", "text": "I ring it for the boats, and I ring it for the hour, and I ring it when he lights the lamp, so that everybody may look up. Tonight there are two lamps. One is ours, on the hill. The other is out at sea, just the same height and just the same colour. I have rung the bell. I do not know which one they are looking at."},
	"town_3": {"title": "Round the Foot of the Statue", "text": "Two hundred and eleven names, cut very neatly. Under them: THEY ROWED TOWARDS A LIGHT AND IT WAS NOT MINE. Then a space, as if somebody had meant to go on. Then one more name, so small that she has to feel for it with her finger. It only says: Keeper."},
	"town_4": {"title": "A Letter in a Bottle, Addressed to the Sea", "text": "To the other lamp. Who are you? You were lit on the longest night, and by the morning my town was gone, and so were you. I made the first light on this coast so that nobody would be lost. If you have taken it from me, I will come and find it. If it takes until the sea dries up, I will come and find it."},
	"stair_1": {"title": "The First Lesson", "text": "Cut in the wall, in large round letters, at the height of a child: A LIGHT DOES NOT BELONG TO THE ONE WHO HOLDS IT. IT BELONGS TO THE ONE WHO SEES IT. And underneath, scratched with a nail: can we go to dinner now."},
	"stair_2": {"title": "The Second Lesson", "text": "Turn the glass, not the lamp. The light will go wherever you ask, and round any corner, so long as somebody at the corner is willing to pass it on. That is all a coast is. One of you passes it to the next."},
	"stair_3": {"title": "A List of Pupils", "text": "Thirty names, and against each one the light they were sent to keep. Gull Rocks. Heron Point. Stormhead. Twelve of the places she has only seen on the Navigator's chart, crossed out. The last line says: the rock with nothing on it. Send the stubborn one."},
	"stair_4": {"title": "The Last Lesson", "text": "It is colder than ours and it does not flicker. That is how you can tell. A true lamp flickers, because somebody is always seeing to it. If ever you meet one that burns quite still, do not row towards it, whoever is holding it, whatever they call you. I ought to have taught them that one first."},
	"reef_bottle": {"title": "A Bottle in the Sand", "text": "To whoever keeps the light after me: the reef was a garden once. We lit lamps on its rocks so the fishing boats could find the gap. When the lamps went dark, the boats stopped coming. Light them again if you can. - M."},
	"reef_carving": {"title": "Words on the Arch", "text": "Cut deep into the stone: LIGHT THE THREE AND THE SEA GIVES BACK. Under the words, three little lanterns, one on the high rock, one in the lagoon, one by the pools."},
	"wreck_log1": {"title": "The Marigold's Log, page 1", "text": "Out of the Eastern Isles with lamp oil and brass for the lighthouse on the rock. Fair wind. We should make the rock by morning and the old Keeper will have his oil for the winter."},
	"wreck_log2": {"title": "The Marigold's Log, page 2", "text": "Sails at dusk, and not one lamp lit on them. Then fire. They threw burning pots onto our deck. Our ship's lamp went over the side and the dark came in after it."},
	"wreck_log3": {"title": "The Marigold's Log, page 3", "text": "We ran onto the shallows. Something huge came up out of the water and took what was left of our lamp in one claw. Its eyes had been warm once, like a lamp. Now they burn violet. I have left the key in the crow's nest. - Captain"},
	"gull_bottle": {"title": "A Note Tied to a Feather", "text": "The gulls fly to the lighthouse before a storm. Feed them and they will carry you charts and news from the fog."},
	"gull_mark": {"title": "The Keeper's Mark", "text": "A brass plate bolted to the rock: DAY-MARK No. 3. LIGHT AT DUSK SO THE ROCKS CAN BE SEEN. Scratched underneath, in the Keeper's own hand: Forty years and still here. - K."},
	"garden_1": {"title": "The First Plinth", "text": "Here the reef people kept the clean light, in lamps of glass and brass. No flame was ever allowed inside these walls."},
	"garden_2": {"title": "The Second Plinth", "text": "When the dark tide came, the lamps were put out one by one, and the garden went under the sea."},
	"garden_3": {"title": "At the Statue's Feet", "text": "She holds the last lamp. Light the four around her, then light hers, and the dark will remember what it was."},
	"drowned_1": {"title": "Keeper's Diary, a torn page", "text": "It came at the turn of the tide. It did not want me. It wanted the lamp. It tore the lamp room open like a shell and went back into the sea with the light in its claw."},
	"drowned_2": {"title": "Keeper's Diary, the last page", "text": "If you are reading this, burn your lamp brighter than I did. The wreck is walking south along the seabed. The tiny lighthouse will be next. Take my lens. It is the only thing it did not take."},
	"drowned_boat": {"title": "A Scorched Oar", "text": "The rowboat is burnt black. On its oar someone has carved a skull holding a torch. Whoever they are, they carry fire, not light. They were here after the wreck, picking through what it left."},
	"heron_1": {"title": "Chalk on Osk's Doorstep", "text": "GONE FOR HELP. BACK BY THURSDAY. Then, under it, in smaller letters: it has been a number of Thursdays. If you are reading this and you are not a moth, the key is under the boat. - O."},
	"heron_2": {"title": "Osk's Tide Table", "text": "Low water dries the marsh from the beach to the boat spit. Do NOT stop to talk to the herons. They will tell you about their feet and then it is high water and you are living on the spit until supper."},
	"heron_3": {"title": "Osk's Lamp Book, last page", "text": "First lamp lost to moths. Second lamp lost to moths. Third lamp lost to a man in a very good hat, who said he was collecting. I said collecting for what. He said company. I did not care for his tone."},
	"cove_1": {"title": "Orders, nailed to a barrel", "text": "NO LAMPS IN CAMP. Fire only. Anyone found with a lamp hands it over for the rail. Boats go in first, guns after. The small rock with the old man on it is LAST and the Captain wants that lamp unbroken."},
	"cove_2": {"title": "The Tally of Lamps", "text": "Saint Orrin's. The Two Sisters. Pell Bar. The Drowned Light (nothing left to take). Heron Point. Seven more, crossed through. At the bottom, one line with a box drawn round it and nothing written after it: The Tiny One."},
	"cove_3": {"title": "Scratched on a Burnt Oar", "text": "He was a keeper before he was a captain. The night his own light failed nobody came. He says now that nobody will ever have to wait for a light again. He means it kindly. That is the worst of it."},
	"kites_1": {"title": "Chalked on a Barrel", "text": "FLYING RULES. 1. Do not fly. 2. If you must fly, tell somebody. 3. If you have told somebody and they said no, see rule 1. Under it, in orange chalk, in a different hand: 4. Aunt Pell is asleep between two and four."},
	"kites_2": {"title": "Cut into the Top Cairn", "text": "THREE LAMPS IN THE WIND AND THE HARP REMEMBERS THE TUNE. One on the meadow, one on the stack, one over the water at the end of the sand. We flew them on lines so the boats could see them over the fog. It was the first lighthouse on this coast, and it did not have a single stone in it."},
	"kites_3": {"title": "Rook's First Letter Home", "text": "Dear Aunt Pell, I got as far as the third wave. The left wing is too long or the right wing is too short. I have your good sheets. I am sorry about your good sheets. I am going to look for the light in the east, the small one. If it can stay up through all that, somebody there must know how things are built. - R."},
	"storm_1": {"title": "The Doorstep at Stormhead", "text": "Two sets of letters, cut deep and worn soft with standing on: K. and C., and a date forty-four years gone. Under them, KEEPERS OF THIS LIGHT. Someone has gone over the first letter with a chisel. They stopped halfway through the second."},
	"storm_2": {"title": "The Watch Book", "text": "K. took the boat to the mainland for oil. Back in two days, he said. That was nine days ago. The wind is dead against him and I know it is, and I know he is sitting on a harbour wall somewhere looking at it. The oil is down to the last can. I have started burning the chairs. - C."},
	"storm_3": {"title": "A Letter in a Bottle, never sent", "text": "The light went out at ten past four this morning. There was a ship. I shouted. I shouted until there was nobody left to shout to. Nobody will ever wait for a light again, K. If I have to take every lamp on this coast and carry it out to them myself. - C."},
	"storm_4": {"title": "The Keeper's Hand, on an Old Oar", "text": "Got back on the eleventh day. No light, no C., no house to speak of. A boat gone. I sat on the step until it was dark and then I sat there in the dark. If you are reading this, C., I came as fast as the wind would let me. I am going to find a smaller rock. I will leave the lamp on. - K."},
}

# where the pieces of the last two chapters are solid: [x, z, radius] for each round block, z towards the front of the piece;
# or box = half its width and half its depth
const SOLID := {
	"winter_cabin": {"box": Vector2(2.35, 2.95), "more": [[1.38, 3.75, 0.35], [-0.72, 3.75, 0.35]]},
	"ice_cave": {"more": [[-2.1, 0.7, 0.8], [2.1, 0.7, 0.8], [-1.8, -0.6, 0.9], [1.8, -0.6, 0.9], [0.0, -1.0, 1.3], [0.0, 0.4, 1.0], [0.0, 1.3, 1.0]]},
	"sledge": {"more": [[0.0, -0.7, 0.55], [0.0, 0.0, 0.55], [0.0, 0.7, 0.55]]},
	"sextant": {"more": [[-0.55, 0.0, 0.5], [0.0, 0.0, 0.5], [0.55, 0.0, 0.5]]},
	"signal_mast": {"more": [[0.0, 0.0, 0.42]]},
	"redberry": {"more": [[0.0, 0.0, 0.42]]},
	"crystals_ice": {"more": [[0.0, 0.0, 1.05]]},
	"rope_fence": {"line": 0.22},
	"mangrove": {"more": [[0.0, 0.0, 1.0]]},
	"lookout": {"more": [[0.0, -1.0, 1.7], [-1.0, 0.4, 1.7], [1.0, 0.4, 1.7], [0.0, 0.8, 1.7], [0.0, 0.0, 2.2]]},
	"reeds": {"more": [[0.0, 0.0, 0.7]]},
	"shell_stage": {"more": [[0.0, 0.0, 3.35], [-2.6, -2.2, 1.6], [2.6, -2.2, 1.6], [0.0, -2.8, 1.8]], "arcs": [[4.75, 11.0, 73.0, 0.42], [6.15, 11.0, 73.0, 0.42]]},
	"wave_banner": {"more": [[0.0, 0.0, 0.4]]},
	"stage_props": {"more": [[-1.3, 0.0, 0.4], [-0.65, 0.0, 0.4], [0.0, 0.0, 0.4], [0.65, 0.0, 0.4], [1.3, 0.0, 0.4], [0.45, 0.85, 0.6]]},
}

static func solids(pc: Dictionary) -> Array:
	var q: Dictionary = SOLID.get(str(pc.k), {})
	var out: Array = []
	if q.is_empty():
		return out
	var s: float = pc.get("s", 1.0)
	var rot := deg_to_rad(float(pc.get("rot", 0.0)))
	var at := Vector2(pc.p.x, pc.p.z)
	var local: Array = q.get("more", []).duplicate()
	if q.has("box"):
		var b: Vector2 = q.box
		var nx := maxi(2, int(ceil(b.x * 2.0 / 0.85)))
		var nz := maxi(2, int(ceil(b.y * 2.0 / 0.85)))
		for i in nx:
			for j in nz:
				local.append([(float(i) / (nx - 1) - 0.5) * (b.x * 2.0 - 1.0), (float(j) / (nz - 1) - 0.5) * (b.y * 2.0 - 1.0), 0.5])
	if q.has("line"):
		var n := int(float(pc.get("len", 3.0)) / 0.5) + 1
		for i in n:
			local.append([(float(i) / maxi(1, n - 1) - 0.5) * float(pc.get("len", 3.0)), 0.0, float(q.line)])
	# arcs = [radius, from, to (degrees either side of the front), half thickness]
	for c in q.get("arcs", []):
		var m := int(deg_to_rad(float(c[2]) - float(c[1])) * float(c[0]) / 0.5) + 1
		for i in m + 1:
			var g := deg_to_rad(lerpf(float(c[1]), float(c[2]), float(i) / m))
			local.append([sin(g) * float(c[0]), cos(g) * float(c[0]), float(c[3])])
			local.append([-sin(g) * float(c[0]), cos(g) * float(c[0]), float(c[3])])
	for l in local:
		out.append([at + Vector2(l[0], l[1]).rotated(-rot) * s, float(l[2]) * s])
	return out

const RELICS := {
	"clapper": {"name": "Coral Clapper", "desc": "Fog Bells stun for 0.2s longer.", "woken": "Fog Bells stun for 0.4s longer.", "icon": "bell_2"},
	"compass": {"name": "Marigold's Compass", "desc": "Boat trips last 45 seconds longer.", "woken": "Boat trips last 90 seconds longer.", "icon": "prop_gauge"},
	"feather": {"name": "Storm Feather", "desc": "+15% brass from everything found on trips.", "woken": "+40% brass from everything found on trips.", "icon": "gull_side"},
	"wick": {"name": "Garden Wick", "desc": "The girl's lantern lasts twice as long. Road lanterns give defences near them +8% more range.", "woken": "The girl's lantern lasts twice as long. Road lanterns give defences near them +16% more range.", "icon": "prop_lantern"},
	"lens": {"name": "Old Light Lens", "desc": "The lighthouse beam does +50% damage and reaches 3m further.", "woken": "The lighthouse beam does double damage and reaches 6m further.", "icon": "lighthouse_3"},
	"mirror": {"name": "Osk's Mirror", "desc": "Heron Point is a light again. One more signal flare every night.", "woken": "Heron Point is a light again. Two more signal flares every night.", "icon": "lighthouse_2"},
	"signals": {"name": "Raiders' Signal Book", "desc": "Everything does 15% more damage to ships.", "woken": "Everything does 30% more damage to ships.", "icon": "prop_sign"},
	"windrose": {"name": "Wind Rose", "desc": "Everything that flies is 10% slower.", "woken": "Everything that flies is 20% slower.", "icon": "prop_gauge"},
	"firstlamp": {"name": "The First Lamp", "desc": "Beacon Lamps and Prism Towers burn 12% hotter.", "woken": "Beacon Lamps and Prism Towers burn 24% hotter.", "icon": "prop_lantern"},
	"tongue": {"name": "The Bell's Tongue", "desc": "Fog Bells hit 40% harder, and the drowned bell hurries things for only half as long.", "woken": "Fog Bells hit 80% harder, and nothing hurries for the drowned bell any more.", "icon": "bell_3"},
	"pearl": {"name": "The Prompter's Pearl", "desc": "Creatures and raiders pay 8% more brass.", "woken": "Creatures and raiders pay 16% more brass.", "icon": "it_glass"},
	"spyglass": {"name": "The Other Half", "desc": "Storm Watchtowers reach 12% further.", "woken": "Storm Watchtowers reach 25% further.", "icon": "prop_gauge"},
	"flags": {"name": "The Station Flags", "desc": "Everybody sees trouble coming: all defences reach 5% further.", "woken": "Everybody sees trouble coming: all defences reach 10% further.", "icon": "prop_sign"},
	"keystone": {"name": "The Keystone", "desc": "The lighthouse has 5 more Light.", "woken": "The lighthouse has 10 more Light.", "icon": "lighthouse_4"},
}

# ---------- ground ----------
static func terrain(def: Dictionary) -> Dictionary:
	var rect: Rect2 = def.rect
	var nx := int(rect.size.x / STEP) + 1
	var nz := int(rect.size.y / STEP) + 1
	var hts := PackedFloat32Array()
	hts.resize(nx * nz)
	hts.fill(Geo.SEABED)
	var src := PackedByteArray()
	src.resize(nx * nz)
	var n := Geo.noise()
	var o := rect.position
	for g in def.ground:
		match str(g.t):
			"rock":
				_stamp_max(hts, src, 1, nx, nz, o, g, func(wp: Vector2) -> float: return Geo._blob_h(g, wp, n))
			"beach":
				_stamp_max(hts, src, 2, nx, nz, o, g, func(wp: Vector2) -> float: return _beach_h(g, wp, n))
			"flat":
				_stamp_max(hts, src, 3, nx, nz, o, g, func(wp: Vector2) -> float: return _flat_h(g, wp, n))
	for g in def.ground:
		if str(g.t) == "ramp":
			_ramp(hts, src, nx, nz, o, g)
	for g in def.ground:
		if str(g.t) == "cut":
			_cut(hts, nx, nz, o, g, n)
	return {"h": hts, "src": src, "nx": nx, "nz": nz, "origin": o, "step": STEP}

static func _q(g: Dictionary, wp: Vector2) -> Vector2:
	var p := wp - (g.c as Vector2)
	var rot: float = g.get("rot", 0.0)
	var cr := cos(-rot)
	var sr := sin(-rot)
	return Vector2(p.x * cr - p.y * sr, p.x * sr + p.y * cr) / (g.r as Vector2)

static func _beach_h(g: Dictionary, wp: Vector2, n: FastNoiseLite) -> float:
	var q := _q(g, wp)
	var sd: int = g.get("seed", 1)
	var ang := atan2(q.y, q.x)
	var d := q.length() * (1.0 + n.get_noise_2d(cos(ang) * 7.0 + sd * 31.0, sin(ang) * 7.0 + sd * 17.0) * 0.16)
	var k := 1.0 - smoothstep(0.45, 1.3, d)
	var y := lerpf(Geo.SEABED + 0.2, float(g.h), k * k * (3.0 - 2.0 * k))
	return y + n.get_noise_2d(wp.x * 1.6 + sd, wp.y * 1.6) * 0.06 * k

static func _flat_h(g: Dictionary, wp: Vector2, n: FastNoiseLite) -> float:
	var q := _q(g, wp)
	var sd: int = g.get("seed", 1)
	var d := q.length() + n.get_noise_2d(wp.x * 1.1 + sd * 9.0, wp.y * 1.1) * 0.12
	var k := 1.0 - smoothstep(0.85, 1.25, d)
	if k <= 0.0:
		return Geo.SEABED - 1.0
	return lerpf(Geo.SEABED + 0.2, float(g.h) + n.get_noise_2d(wp.x * 3.0, wp.y * 3.0 + sd) * 0.03, k)

static func _stamp_max(hts: PackedFloat32Array, src: PackedByteArray, code: int, nx: int, nz: int, o: Vector2, g: Dictionary, f: Callable) -> void:
	var c: Vector2 = g.c
	var r: Vector2 = g.r
	var rr := maxf(r.x, r.y) * 1.4 + 1.5
	var i0 := maxi(0, int((c.x - rr - o.x) / STEP))
	var i1 := mini(nx - 1, int((c.x + rr - o.x) / STEP) + 1)
	var j0 := maxi(0, int((c.y - rr - o.y) / STEP))
	var j1 := mini(nz - 1, int((c.y + rr - o.y) / STEP) + 1)
	for j in range(j0, j1 + 1):
		for i in range(i0, i1 + 1):
			var y: float = f.call(o + Vector2(i * STEP, j * STEP))
			var k := j * nx + i
			if y > hts[k]:
				hts[k] = y
				src[k] = code

static func _ramp(hts: PackedFloat32Array, src: PackedByteArray, nx: int, nz: int, o: Vector2, g: Dictionary) -> void:
	var pts: Array = g.pts
	var w: float = g.w
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for p in pts:
		lo = Vector2(minf(lo.x, p.x), minf(lo.y, p.z))
		hi = Vector2(maxf(hi.x, p.x), maxf(hi.y, p.z))
	var pad := w + 2.0
	var i0 := maxi(0, int((lo.x - pad - o.x) / STEP))
	var i1 := mini(nx - 1, int((hi.x + pad - o.x) / STEP) + 1)
	var j0 := maxi(0, int((lo.y - pad - o.y) / STEP))
	var j1 := mini(nz - 1, int((hi.y + pad - o.y) / STEP) + 1)
	for j in range(j0, j1 + 1):
		for i in range(i0, i1 + 1):
			var wp := o + Vector2(i * STEP, j * STEP)
			var best := INF
			var by := 0.0
			for s in pts.size() - 1:
				var a: Vector3 = pts[s]
				var b: Vector3 = pts[s + 1]
				var a2 := Vector2(a.x, a.z)
				var b2 := Vector2(b.x, b.z)
				var ab := b2 - a2
				var tt := clampf((wp - a2).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
				var d := wp.distance_to(a2 + ab * tt)
				if d < best:
					best = d
					by = lerpf(a.y, b.y, tt)
			var half := w * 0.5
			if best > half + 1.2:
				continue
			var y := by
			if best > half:
				y = by - (best - half) * 2.2
			var k := j * nx + i
			if y > hts[k]:
				hts[k] = y
				src[k] = 4

static func _cut(hts: PackedFloat32Array, nx: int, nz: int, o: Vector2, g: Dictionary, n: FastNoiseLite) -> void:
	var c: Vector2 = g.c
	var r: Vector2 = g.r
	var rr := maxf(r.x, r.y) * 1.3 + 1.0
	var i0 := maxi(0, int((c.x - rr - o.x) / STEP))
	var i1 := mini(nx - 1, int((c.x + rr - o.x) / STEP) + 1)
	var j0 := maxi(0, int((c.y - rr - o.y) / STEP))
	var j1 := mini(nz - 1, int((c.y + rr - o.y) / STEP) + 1)
	for j in range(j0, j1 + 1):
		for i in range(i0, i1 + 1):
			var wp := o + Vector2(i * STEP, j * STEP)
			var d := _q(g, wp).length() + n.get_noise_2d(wp.x * 2.0, wp.y * 2.0) * 0.1
			var k := 1.0 - smoothstep(0.7, 1.05, d)
			if k <= 0.0:
				continue
			var idx := j * nx + i
			var y := lerpf(hts[idx], float(g.h), k)
			if y < hts[idx]:
				hts[idx] = y
