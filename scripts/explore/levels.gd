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

const LIST := ["reef", "wreck", "gulls", "garden", "drowned", "heron", "cove"]

# the islands the Keeper talks about so far: the ones of chapter 2 only once it has begun
static func known() -> Array:
	return LIST.filter(func(l): return int(DEFS[l].from_day) <= G.CHAPTER_DAYS or int(G.state.get("day", 1)) > G.CHAPTER_DAYS)

static func relics_known() -> Array:
	return RELICS.keys().filter(func(r): return not r in ["mirror", "signals"] or int(G.state.get("day", 1)) > G.CHAPTER_DAYS)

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
}

# what the girl reads (the journal keeps every one she finds)
const NOTES := {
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
}

const RELICS := {
	"clapper": {"name": "Coral Clapper", "desc": "Fog Bells stun for 0.2s longer.", "icon": "bell_2"},
	"compass": {"name": "Marigold's Compass", "desc": "Boat trips last 45 seconds longer.", "icon": "prop_gauge"},
	"feather": {"name": "Storm Feather", "desc": "+15% brass from everything found on trips.", "icon": "gull_side"},
	"wick": {"name": "Garden Wick", "desc": "The girl's lantern lasts twice as long. Road lanterns give defences near them +10% range.", "icon": "prop_lantern"},
	"lens": {"name": "Old Light Lens", "desc": "The lighthouse beam does +50% damage and reaches 3m further.", "icon": "lighthouse_3"},
	"mirror": {"name": "Osk's Mirror", "desc": "Heron Point is a light again. One more signal flare every night.", "icon": "lighthouse_2"},
	"signals": {"name": "Raiders' Signal Book", "desc": "Everything does 15% more damage to ships.", "icon": "prop_sign"},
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
