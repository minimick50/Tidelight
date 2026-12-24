class_name MapData
extends RefCounted
# The chapter 1 map, laid out from the design boards. Metres; x east, z south (towards the camera), y up.
#
#   Lantern Rock at the top: the lighthouse with the Keeper's cottage against it, the workshop, the dock.
#   The South Road (day 1): winds down a rocky ridge from the lighthouse, then crosses the tidal flats
#     on an arched stone causeway to the south islet where the creatures come ashore.
#   The tidal flats (day 3): at LOW tide the mud dries out and crabs cut straight across it.
#   The East Sea Lane (day 5): at HIGH tide sea creatures swim in from the east and climb the dock.
#   The West Causeway (day 10): a second road from the west islet, past the big round platform.
#   The air (day 14): lantern moths fly straight in from the north-west over the clouds.
#   The Skerries (day 22, chapter 2): rocks and gun pads out in the south-east, round the channel the raiders' ships use.
#   The Golden Tree (day 42, chapter 3): an island in the north-west with the old stones on it. Creatures come over it and
#     down a second causeway (the Gale Road) that meets the West Causeway.
#   The Swell (chapter 3): deep water in from the west, for the things that swim.
#   The North (day 62, chapter 4): what is left above the water of the First Keepers' town. A great arch on a high terrace, crystals
#     on the ledge below it, and the North Road: a stair, then a bridge past the Navigator's hut to the dock steps.
#   The Deep Way (chapter 4): things with long legs wade round from the north and climb onto the West Causeway.

const PLATEAU := 3.2
const LH := Vector3(-0.6, PLATEAU, -2.8)       # lighthouse centre
const COTTAGE := Vector3(2.5, PLATEAU, -2.6)
const WORKSHOP := Vector3(-4.6, PLATEAU, -4.4)
const DOOR := Vector3(-0.4, PLATEAU, 0.2)      # where creatures are headed
const WEST_PLATFORM := Vector3(-17.0, 1.9, 1.8)
const WEST_PLATFORM_R := 3.6
const TREE := Vector3(-35.4, 3.0, -17.0)       # the golden tree
const STONES := Vector3(-28.2, 3.0, -16.4)     # the ring of stones, where relics are woken
const BENCH := Vector3(-38.0, 3.0, -15.9)      # the Engineer's bench, under the tree
const ARCH := Vector3(2.5, 4.6, -26.8)         # the great arch in the north
const CRYSTALS := Vector3(11.4, 3.0, -20.4)    # the crystals on the ledge below it

# Land, as blobs: c centre, r radii, h top height, seed, flat = top roughness, rot.
# Every pad also gets a small rock under it automatically (see World), and the ridge under the
# upper road is made from blobs along the road itself.
const LAND := [
	# Lantern Rock
	{"c": Vector2(0.0, -1.8), "r": Vector2(8.4, 6.6), "h": PLATEAU, "seed": 1, "flat": 0.08, "zone": 0},
	{"c": Vector2(6.5, 1.6), "r": Vector2(3.4, 2.6), "h": 2.2, "seed": 2, "flat": 0.3, "zone": 0, "rot": 0.5},
	{"c": Vector2(-6.8, 1.4), "r": Vector2(3.0, 2.4), "h": 2.4, "seed": 3, "flat": 0.3, "zone": 0, "rot": -0.4},
	# the south islet where the road comes ashore
	{"c": Vector2(0.4, 35.0), "r": Vector2(5.2, 3.6), "h": 1.15, "seed": 4, "flat": 0.2, "zone": 1},
	# rocks on the flats
	{"c": Vector2(-7.0, 21.0), "r": Vector2(2.2, 1.8), "h": 0.9, "seed": 5, "zone": 1},
	{"c": Vector2(8.5, 27.0), "r": Vector2(2.0, 1.6), "h": 0.8, "seed": 6, "zone": 1},
	# east
	{"c": Vector2(14.0, -5.5), "r": Vector2(2.8, 2.2), "h": 1.6, "seed": 9, "zone": 2},
	{"c": Vector2(19.5, 6.5), "r": Vector2(2.6, 2.0), "h": 1.2, "seed": 10, "zone": 2, "rot": 0.5},
	{"c": Vector2(26.0, -2.0), "r": Vector2(2.0, 1.6), "h": 1.0, "seed": 11, "zone": 2},
	# west: the round platform's cliff, and the west islet
	{"c": Vector2(-17.0, 1.8), "r": Vector2(5.4, 4.6), "h": 1.75, "seed": 12, "zone": 3, "flat": 0.15},
	{"c": Vector2(-31.5, 3.0), "r": Vector2(4.6, 3.6), "h": 1.4, "seed": 13, "zone": 3, "flat": 0.2},
	{"c": Vector2(-23.5, -6.0), "r": Vector2(2.6, 2.0), "h": 1.3, "seed": 14, "zone": 3},
	# a ledge behind the dock, for the Navigator's hut (chapter 2)
	{"c": Vector2(8.7, -4.3), "r": Vector2(2.7, 2.3), "h": PLATEAU, "seed": 19, "flat": 0.08, "zone": 0},
	# the Skerries (chapter 2): the rocks round the ship channel. The pads bring their own
	{"c": Vector2(35.5, 11.0), "r": Vector2(3.2, 2.4), "h": 2.0, "seed": 31, "zone": 8, "rot": 0.4},
	{"c": Vector2(20.5, 32.0), "r": Vector2(3.0, 2.2), "h": 1.6, "seed": 32, "zone": 8},
	{"c": Vector2(33.0, 32.5), "r": Vector2(3.4, 2.4), "h": 2.2, "seed": 33, "zone": 8, "rot": -0.4},
	{"c": Vector2(26.5, 8.0), "r": Vector2(1.7, 1.4), "h": 1.0, "seed": 34, "zone": 8},
	# the Golden Tree (chapter 3)
	{"c": Vector2(-31.6, -14.6), "r": Vector2(8.6, 6.4), "h": 3.0, "seed": 51, "flat": 0.06, "zone": 10},
	{"c": Vector2(-38.4, -13.0), "r": Vector2(3.6, 3.0), "h": 2.0, "seed": 52, "flat": 0.2, "zone": 10, "rot": 0.3},
	{"c": Vector2(-27.8, -7.0), "r": Vector2(2.4, 2.4), "h": 1.6, "seed": 53, "flat": 0.3, "zone": 10},
	{"c": Vector2(-37.6, -5.0), "r": Vector2(2.4, 1.8), "h": 1.3, "seed": 54, "zone": 10},
	# the North (chapter 4): the high terrace, the ledge with the crystals, the ledge on the west side, and rocks of its own
	{"c": Vector2(2.6, -26.6), "r": Vector2(11.6, 5.0), "h": 4.6, "seed": 15, "flat": 0.06, "zone": 9},
	{"c": Vector2(10.8, -20.2), "r": Vector2(5.4, 3.4), "h": 3.0, "seed": 17, "flat": 0.08, "zone": 9, "rot": -0.15},
	{"c": Vector2(-5.4, -20.8), "r": Vector2(3.8, 2.6), "h": 2.5, "seed": 18, "flat": 0.2, "zone": 9, "rot": 0.2},
	{"c": Vector2(17.6, -24.2), "r": Vector2(3.4, 2.6), "h": 2.2, "seed": 20, "zone": 9},
	{"c": Vector2(-13.4, -19.0), "r": Vector2(2.6, 2.2), "h": 1.7, "seed": 16, "flat": 0.2, "zone": 9},
]

# Tidal mud: flat, just above low water, covered at high tide.
const MUD := [
	{"c": Vector2(2.0, 24.0), "r": Vector2(9.5, 8.5), "seed": 21},
	{"c": Vector2(-3.0, 30.0), "r": Vector2(6.0, 4.0), "seed": 22},
]
const MUD_Y := 0.05

# Paths creatures walk, as control points with heights. "ridge" = how many of the last points sit on
# the rocky ridge (the rest of the road is causeway over the flats).
const LANES := {
	"road": {"name": "the South Road", "rule": "always", "zone": 1, "from_day": 1, "pts": [
		Vector3(0.4, 1.25, 35.5), Vector3(0.2, 1.35, 31.5), Vector3(-2.4, 1.45, 27.5), Vector3(-2.8, 1.55, 23.0),
		Vector3(0.4, 1.65, 19.8), Vector3(2.6, 1.85, 16.4), Vector3(2.0, 2.15, 13.0), Vector3(-1.0, 2.5, 10.4),
		Vector3(-1.6, 2.9, 7.4), Vector3(0.0, PLATEAU, 4.6), Vector3(-0.3, PLATEAU, 2.4), DOOR]},
	"flats": {"name": "the Tidal Flats", "rule": "low", "zone": 4, "from_day": 3, "join": "road", "pts": [
		Vector3(0.4, 1.25, 35.5), Vector3(3.6, MUD_Y, 31.0), Vector3(5.4, MUD_Y, 26.0), Vector3(5.2, MUD_Y, 21.0),
		Vector3(4.4, 1.0, 18.0), Vector3(2.6, 1.85, 16.4)]},
	"sea": {"name": "the East Sea Lane", "rule": "high", "zone": 2, "from_day": 5, "sea": true, "pts": [
		Vector3(44.0, 0.0, 6.0), Vector3(34.0, 0.0, 4.0), Vector3(24.0, 0.0, 3.0), Vector3(15.6, 0.0, 1.6),
		Vector3(12.4, 1.1, 1.4), Vector3(10.4, 1.12, 1.4), Vector3(9.0, 2.22, 1.45), Vector3(7.4, 2.24, 1.5), Vector3(5.0, PLATEAU, 1.4),
		Vector3(2.4, PLATEAU, 0.8), DOOR]},
	"west": {"name": "the West Causeway", "rule": "always", "zone": 3, "from_day": 10, "pts": [
		Vector3(-32.5, 1.45, 3.2), Vector3(-28.0, 1.55, 3.8), Vector3(-23.8, 1.7, 4.4), Vector3(-19.8, 1.9, 4.6),
		Vector3(-14.4, 1.9, 4.4), Vector3(-10.8, 2.3, 2.6), Vector3(-7.6, 2.8, 1.2), Vector3(-4.6, PLATEAU, 0.8),
		Vector3(-2.4, PLATEAU, 0.6), DOOR]},
	# chapter 3. Over the island of the golden tree and down to the West Causeway
	"gale": {"name": "the Gale Road", "rule": "always", "zone": 10, "from_day": 42, "join": "west", "pts": [
		Vector3(-46.0, 0.06, -15.4), Vector3(-42.0, 0.5, -14.6), Vector3(-38.8, 2.1, -13.2), Vector3(-35.0, 3.05, -11.8), Vector3(-31.4, 3.05, -11.2),
		Vector3(-28.6, 2.75, -8.8), Vector3(-27.2, 2.35, -5.4), Vector3(-27.0, 1.95, -1.6), Vector3(-26.9, 1.68, 1.4), Vector3(-26.0, 1.62, 4.1)]},
	# the deep water on the west side: what swims comes this way, and climbs the ridge below the lighthouse
	"swell": {"name": "the Swell", "rule": "swell", "zone": 10, "from_day": 46, "join": "road", "sea": true, "pts": [
		Vector3(-50.0, 0.0, 12.6), Vector3(-40.0, 0.0, 14.0), Vector3(-30.0, 0.0, 13.0), Vector3(-21.0, 0.0, 12.0), Vector3(-13.0, 0.0, 13.2),
		Vector3(-7.6, 0.2, 13.4), Vector3(-5.2, 1.2, 12.6), Vector3(-3.0, 2.1, 11.5), Vector3(-1.2, 2.5, 10.4)]},
	# chapter 4. Down from the arch, over the bridge, past the Navigator's hut and onto the dock steps
	"north": {"name": "the North Road", "rule": "always", "zone": 9, "from_day": 62, "join": "sea", "pts": [
		Vector3(2.5, 0.06, -38.6), Vector3(2.5, 1.2, -35.2), Vector3(2.5, 3.4, -32.4), Vector3(2.5, 4.62, -29.8), Vector3(2.5, 4.66, -26.8),
		Vector3(2.6, 4.62, -24.0), Vector3(3.5, 4.0, -21.6), Vector3(4.8, 3.2, -19.0), Vector3(6.6, 2.65, -16.0), Vector3(8.6, 2.4, -12.8),
		Vector3(10.4, 2.3, -9.6), Vector3(11.6, 2.25, -6.2), Vector3(11.4, 2.25, -3.2), Vector3(10.2, 2.25, -1.0), Vector3(8.6, 2.25, 0.2), Vector3(7.1, 2.35, 0.9)]},
	# along the bottom from the north, for things with legs long enough, and up onto the causeway beside the round platform
	"wade": {"name": "the Deep Way", "rule": "swell", "zone": 9, "from_day": 75, "join": "west", "sea": true, "pts": [
		Vector3(-13.0, -1.3, -41.0), Vector3(-16.6, -1.3, -33.0), Vector3(-19.0, -1.3, -25.0), Vector3(-20.4, -1.3, -17.0), Vector3(-20.6, -1.2, -10.0),
		Vector3(-20.8, -1.0, -4.0), Vector3(-21.0, 0.2, 0.4), Vector3(-20.6, 1.6, 3.2), Vector3(-19.8, 1.9, 4.6)]},
	# chapter 2. The channel: ships come up it, drop anchor at its end and open fire. They never land
	"channel": {"name": "the Skerries Channel", "rule": "boats", "zone": 8, "from_day": 22, "sea": true, "ship": true, "pts": [
		Vector3(50.0, 0.0, 27.0), Vector3(40.0, 0.0, 23.6), Vector3(32.0, 0.0, 21.6), Vector3(26.0, 0.0, 20.8), Vector3(21.6, 0.0, 20.6)]},
	# the landing: boats row in and beach on the flats, swimmers and things that walk the bottom come the same way
	"landing": {"name": "the Landing", "rule": "boats", "zone": 8, "from_day": 22, "join": "road", "sea": true, "pts": [
		Vector3(50.0, 0.0, 20.0), Vector3(38.0, 0.0, 17.6), Vector3(28.0, 0.0, 16.8), Vector3(19.0, 0.0, 16.0), Vector3(13.0, 0.0, 16.2),
		Vector3(9.8, 0.0, 17.8), Vector3(8.4, 0.06, 18.4), Vector3(6.4, 0.35, 18.5), Vector3(4.4, 1.0, 18.0), Vector3(2.6, 1.85, 16.4)]},
}
# how far along the landing the boats touch the ground
const BEACH := Vector3(9.3, 0.0, 18.0)

# where the roads are drawn: control-point ranges of the lanes above
const ROADS := [
	{"lane": "road", "from": 0, "to": 9, "width": 2.6, "zone": 1},
	{"lane": "west", "from": 0, "to": 7, "width": 2.4, "zone": 3},
	{"lane": "gale", "from": 2, "to": 9, "width": 2.3, "zone": 10},
	{"lane": "north", "from": 3, "to": 13, "width": 2.3, "zone": 9},
]
# road points that run on top of land (ridge blobs are laid under them)
const RIDGE := {"road": [5, 9], "west": [6, 7], "gale": [2, 5], "north": [1, 7]}

# Build pads: position, zone, optional "platform" (the big round platform on the west).
const PADS := [
	[Vector3(3.8, PLATEAU, 3.0), 0], [Vector3(-4.4, PLATEAU, 3.0), 0],
	[Vector3(-4.8, 2.6, 9.8), 1], [Vector3(5.4, 2.0, 12.4), 1], [Vector3(-2.2, 2.1, 15.2), 1],
	[Vector3(3.4, 1.4, 22.0), 1], [Vector3(-6.4, 1.3, 25.8), 1], [Vector3(3.8, 1.3, 29.0), 1], [Vector3(-5.0, 1.3, 31.4), 1],
	[Vector3(-6.2, PLATEAU, -0.8), 0], [Vector3(10.2, 1.5, 5.2), 2], [Vector3(14.0, 1.6, -5.5), 2], [Vector3(19.5, 1.2, 6.5), 2],
	[Vector3(-17.0, 1.9, 1.2), 3, "platform"], [Vector3(-10.4, 2.2, -1.4), 3], [Vector3(-24.0, 1.4, 0.2), 3],
	[Vector3(-24.6, 1.4, 8.2), 3],
	[Vector3(13.4, 1.4, 21.0), 8], [Vector3(22.0, 1.5, 12.6), 8], [Vector3(30.4, 1.6, 13.4), 8], [Vector3(16.6, 1.4, 27.4), 8],
	[Vector3(26.0, 1.5, 28.2), 8],
	[Vector3(-33.4, 3.0, -8.9), 10], [Vector3(-32.2, 3.0, -13.9), 10], [Vector3(-24.6, 2.3, -7.4), 10], [Vector3(-30.2, 1.7, -2.4), 10],
	[Vector3(-15.0, 1.4, 10.4), 10],
	[Vector3(-2.2, 4.6, -24.2), 9], [Vector3(7.7, 4.6, -24.0), 9], [Vector3(5.7, 2.0, -12.0), 9], [Vector3(12.9, 2.0, -13.6), 9], [Vector3(-13.4, 1.7, -19.0), 9],
]

const ZONES := {
	0: {"name": "Lantern Rock", "c": Vector2(0, -1), "r": Vector2(12, 9)},
	1: {"name": "the South Road", "c": Vector2(-2, 24), "r": Vector2(9, 15)},
	2: {"name": "the East Sea", "c": Vector2(22, 1), "r": Vector2(14, 12)},
	3: {"name": "the West Causeway", "c": Vector2(-23, 1), "r": Vector2(13, 11)},
	4: {"name": "the Tidal Flats", "c": Vector2(5, 25), "r": Vector2(6, 8), "no_cloud": true},
	8: {"name": "the Skerries", "c": Vector2(28, 20), "r": Vector2(12, 12)},
	9: {"name": "the North", "c": Vector2(3, -22), "r": Vector2(19, 9.5)},
	10: {"name": "the Golden Tree", "c": Vector2(-34, -13), "r": Vector2(11, 7)},
}

const KEEPER_HOME := Vector3(2.0, PLATEAU, 0.4)
const GIRL_HOME := Vector3(8.2, 2.2, 2.6)
const STATION := Vector3(5.2, PLATEAU, -0.6)
const POOL := Vector3(5.4, PLATEAU, -4.0)
const HUT := Vector3(8.7, PLATEAU, -4.3)
const DOCK := Vector3(11.0, 0.0, 1.4)
const DOCK_Y := 1.1
