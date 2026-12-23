extends Node

signal changed
signal toast(text)

const VERSION := "0.9-chapter4"
const CHAPTER_DAYS := 20
const LAST_DAY := 120              # the last day there is so far

const SPRITE_H := {
	"keeper": 2.3, "girl": 2.1, "seal": 1.15,
	"crab": 1.8, "urchin": 1.7, "bellcrab": 2.3, "boss": 5.6, "moth": 2.3,
	"harpoon_1": 2.3, "harpoon_2": 2.6, "harpoon_3": 2.9,
	"bell_1": 2.4, "bell_2": 2.6, "bell_3": 2.8,
	"lamp_1": 3.1, "lamp_2": 3.4, "lamp_3": 3.7,
	"watch_1": 3.2, "watch_2": 3.6, "watch_3": 3.9, "watch_4": 4.3,
	"navigator": 2.3, "carto_hut": 3.9, "wild_otter": 0.9, "wild_tideeel": 0.9,
	"lighthouse_2": 9.6, "lighthouse_3": 9.6, "lighthouse_4": 9.6, "crystal_bud": 1.0, "shed_1": 2.5, "prop_lantern": 0.7,
	"prop_sign": 1.4, "prop_tidepool": 0.9, "prop_gauge": 1.5,
	"gull": 1.1, "wild_urchin": 0.8, "wild_hermit": 0.85, "wild_heron": 1.4, "wild_kelpeel": 0.9,
	"wild_spearcrab": 0.9, "wild_puffer": 0.8, "pet_pebble_puffin": 0.8, "wavecrab": 0.9,
	"mortar_1": 2.4, "mortar_2": 2.6, "mortar_3": 2.8, "net_1": 2.8, "net_2": 3.0, "net_3": 3.2,
	"skipper": 1.75, "raider": 2.25, "rowboat": 2.0, "buoy": 2.7, "brig": 9.4, "stalker": 1.75, "wreckback": 4.6, "flagship": 13.6, "captain": 3.0,
	"boat_sail": 3.0,
	"prism_1": 2.7, "prism_2": 3.1, "prism_3": 3.6,
	"stormwing": 2.9, "saltback": 4.0, "mistbuoy": 3.1, "ragwing": 4.4, "graveeel": 2.5, "squid": 3.6, "hollow": 8.4,
	"ramhead": 3.3, "glassback": 2.7, "splinter": 1.35, "suit": 2.5, "tern": 1.1, "kelpwife": 3.1, "strider": 7.0, "firstkeeper": 9.4,
	"wave_1": 2.4, "wave_2": 2.7, "wave_3": 3.0, "sing_1": 2.6, "sing_2": 2.9, "sing_3": 3.3, "diver": 2.35, "bellguard": 1.05, "wild_ray": 0.7, "wild_angler": 0.75,
	"engineer": 2.25, "bench": 2.4, "helmcrab": 0.95, "wild_jelly": 1.0,
}

const TOWERS := {
	"harpoon": {"name": "Harpoon", "short": "Long reach, one at a time", "desc": "Long-range bolt at one target. Ground only.", "cost": [70, 95, 170], "range": [7.5, 8.2, 9.0],
		"dmg": [28.0, 46.0, 74.0], "rate": [1.05, 0.95, 0.85], "air": false, "ground": true, "unlock": 1},
	"bell": {"name": "Fog Bell", "short": "Stuns everything near it", "desc": "Rings a shock cone that stuns. Ground only.", "cost": [85, 105, 180], "range": [5.0, 5.4, 5.9],
		"dmg": [9.0, 15.0, 24.0], "rate": [2.6, 2.4, 2.2], "stun": [0.7, 0.9, 1.15], "air": false, "ground": true, "unlock": 4},
	"lamp": {"name": "Beacon Lamp", "short": "Burns air and ground", "desc": "Burning beam. Hits air and ground; burns corruption.", "cost": [100, 120, 200], "range": [6.6, 7.1, 7.8],
		"dmg": [17.0, 28.0, 45.0], "rate": [0.0, 0.0, 0.0], "air": true, "ground": true, "unlock": 11},
	"watch": {"name": "Storm Watchtower", "short": "Rapid. Best at flyers", "desc": "Rapid cannons for flyers. Half damage to ground.", "cost": [90, 110, 160, 220], "range": [9.0, 9.6, 10.3, 11.0],
		"dmg": [20.0, 32.0, 50.0, 78.0], "rate": [0.7, 0.62, 0.55, 0.5], "air": true, "ground": true, "unlock": 13},
	# chapter 2
	"mortar": {"name": "Anchor Mortar", "short": "Far away, and into a crowd", "desc": "Lobs an anchor a long way. Hits everything where it lands. Double damage to ships. Ground only.", "cost": [150, 180, 260], "range": [11.5, 12.5, 13.5],
		"dmg": [70.0, 112.0, 175.0], "rate": [3.6, 3.4, 3.2], "air": false, "ground": true, "unlock": 22, "splash": [2.0, 2.2, 2.5], "near": 3.5},
	"net": {"name": "Net Caster", "short": "Holds them. Brings flyers down", "desc": "Nets fast things and holds them. Pulls flyers down to where every defence can reach them.", "cost": [120, 140, 210], "range": [7.6, 8.2, 8.8],
		"dmg": [14.0, 22.0, 34.0], "rate": [3.8, 3.5, 3.1], "air": true, "ground": true, "unlock": 25, "hold": [1.7, 2.1, 2.5], "catch": [1, 2, 3]},
	# chapter 3
	"prism": {"name": "Prism Tower", "short": "Several beams at once", "desc": "Splits one light into several beams, each on a different creature. Air and ground. Burns through mist.", "cost": [190, 230, 330], "range": [7.4, 8.0, 8.8],
		"dmg": [21.0, 34.0, 54.0], "rate": [0.0, 0.0, 0.0], "air": true, "ground": true, "unlock": 48, "beams": [2, 3, 4]},
	# chapter 4
	"wave": {"name": "Tide Engine", "short": "Pushes back. Puts out fires", "desc": "Throws a wave: pushes creatures back the way they came, slows them, and puts out fires. Ground only.", "cost": [170, 210, 300], "range": [5.8, 6.3, 6.9],
		"dmg": [26.0, 42.0, 66.0], "rate": [5.4, 5.0, 4.6], "air": false, "ground": true, "unlock": 62, "push": [2.2, 2.8, 3.5]},
	"sing": {"name": "Singing Stone", "short": "Makes its neighbours faster", "desc": "Harmless by itself. Every defence it can reach works faster and wakes sooner.", "cost": [200, 240, 340], "range": [4.8, 5.3, 5.9],
		"dmg": [0.0, 0.0, 0.0], "rate": [0.0, 0.0, 0.0], "air": false, "ground": false, "unlock": 68, "boost": [0.14, 0.19, 0.25]},
}
# what a defence that picks one creature goes for, chosen at the pad
const AIMS := {"front": "Nearest the door", "tough": "The toughest", "weak": "The weakest"}
const AIMERS := ["harpoon", "lamp", "watch", "prism"]
const AIM_DAY := 6
# A defence at its highest level can be made a masterwork, one of two ways, from day 24
const MASTER_DAY := 24
const MASTER_COST := {"brass": 450, "glass": 6}
const MASTER := {
	"harpoon": [{"id": "chain", "name": "Chain Shot", "desc": "The bolt goes through and strikes a second creature behind."}, {"id": "long", "name": "Long Barrel", "desc": "Reaches a quarter further and does 15% more damage."}],
	"bell": [{"id": "deep", "name": "Deep Bell", "desc": "Carries a quarter further."}, {"id": "echo", "name": "Echo", "desc": "Rings twice: the echo is half as strong."}],
	"lamp": [{"id": "split", "name": "Split Lens", "desc": "Burns two creatures at once."}, {"id": "white", "name": "White Flame", "desc": "Burns 35% hotter."}],
	"watch": [{"id": "flak", "name": "Flak", "desc": "Shells burst and hurt everything close by."}, {"id": "rapid", "name": "Quick Hands", "desc": "Fires 30% faster."}],
	"mortar": [{"id": "heavy", "name": "Heavy Anchor", "desc": "Lands wider, and stuns what it hits."}, {"id": "pair", "name": "Second Barrel", "desc": "Every other shot throws two."}],
	"net": [{"id": "wide", "name": "Wide Net", "desc": "Catches two more at once."}, {"id": "tar", "name": "Tarred Net", "desc": "What is netted takes 40% more damage from everything."}],
	"prism": [{"id": "fan", "name": "Wide Fan", "desc": "Two more beams."}, {"id": "focus", "name": "Gathered Light", "desc": "When there are fewer creatures than beams, the spare beams all turn on the nearest one."}],
	"wave": [{"id": "breaker", "name": "Breaker", "desc": "The wave hits three times as hard."}, {"id": "riptide", "name": "Riptide", "desc": "What it soaks stays slow twice as long, and takes 20% more damage until it dries."}],
	"sing": [{"id": "choir", "name": "Choir", "desc": "Carries a third further."}, {"id": "hush", "name": "Hush", "desc": "Creatures it can reach walk a quarter slower."}],
}
# From day 45 Rook can tune a masterwork, three times over, for brass alone
const TUNE_DAY := 45
const TUNE_COST := [400, 700, 1000]
const TUNE := 0.08
const MAX_LEVEL_CH1 := 2

const ENEMIES := {
	"crab": {"name": "Driftwood Crab", "hp": 100.0, "speed": 1.55, "armor": 0.0, "reward": 5, "dmg": 1, "pts": 1.0, "fly": false, "h": "crab"},
	"urchin": {"name": "Sea Urchin", "hp": 150.0, "speed": 1.25, "armor": 0.0, "reward": 7, "dmg": 1, "pts": 1.5, "fly": false, "h": "urchin"},
	"bellcrab": {"name": "Armored Bell Crab", "hp": 380.0, "speed": 0.95, "armor": 0.4, "reward": 14, "dmg": 2, "pts": 3.0, "fly": false, "h": "bellcrab"},
	"moth": {"name": "Lantern Moth", "hp": 110.0, "speed": 2.1, "armor": 0.0, "reward": 7, "dmg": 1, "pts": 2.0, "fly": true, "h": "moth"},
	"boss": {"name": "The One-Clawed Wreck", "hp": 3600.0, "speed": 0.5, "armor": 0.3, "reward": 300, "dmg": 12, "pts": 0.0, "fly": false, "h": "boss"},
	# chapter 2
	"skipper": {"name": "Foam Skipper", "hp": 105.0, "speed": 2.7, "armor": 0.0, "reward": 7, "dmg": 1, "pts": 1.5, "fly": false, "h": "skipper"},
	"raider": {"name": "Torch Raider", "hp": 170.0, "speed": 1.5, "armor": 0.0, "reward": 7, "dmg": 1, "pts": 1.6, "fly": false, "h": "raider", "human": true},
	"rowboat": {"name": "Landing Boat", "hp": 330.0, "speed": 1.7, "armor": 0.1, "reward": 16, "dmg": 0, "pts": 4.5, "fly": false, "h": "rowboat", "ship": true, "human": true},
	"buoy": {"name": "Buoy Crab", "hp": 260.0, "speed": 1.35, "armor": 0.15, "reward": 11, "dmg": 3, "pts": 2.6, "fly": false, "h": "buoy"},
	"brig": {"name": "Gun-Brig", "hp": 900.0, "speed": 2.0, "armor": 0.2, "reward": 40, "dmg": 0, "pts": 9.0, "fly": false, "h": "brig", "ship": true, "human": true},
	"stalker": {"name": "Tide Stalker", "hp": 420.0, "speed": 1.35, "armor": 0.3, "reward": 16, "dmg": 2, "pts": 3.8, "fly": false, "h": "stalker"},
	"wreckback": {"name": "Wreckback", "hp": 1250.0, "speed": 0.72, "armor": 0.35, "reward": 34, "dmg": 5, "pts": 8.0, "fly": false, "h": "wreckback"},
	"flagship": {"name": "The Cinder Queen", "hp": 13000.0, "speed": 1.1, "armor": 0.25, "reward": 500, "dmg": 0, "pts": 0.0, "fly": false, "h": "flagship", "ship": true, "human": true},
	"captain": {"name": "The Cinder Captain", "hp": 4600.0, "speed": 0.8, "armor": 0.2, "reward": 200, "dmg": 20, "pts": 0.0, "fly": false, "h": "captain", "human": true},
	# chapter 3
	"stormwing": {"name": "Stormwing", "hp": 230.0, "speed": 2.2, "armor": 0.0, "reward": 14, "dmg": 2, "pts": 3.6, "fly": true, "h": "stormwing"},
	"saltback": {"name": "Saltback", "hp": 1380.0, "speed": 0.66, "armor": 0.4, "reward": 36, "dmg": 5, "pts": 9.0, "fly": false, "h": "saltback"},
	"mistbuoy": {"name": "Mist Buoy", "hp": 430.0, "speed": 1.05, "armor": 0.2, "reward": 17, "dmg": 2, "pts": 4.4, "fly": false, "h": "mistbuoy"},
	"ragwing": {"name": "Ragwing Manta", "hp": 900.0, "speed": 0.95, "armor": 0.1, "reward": 36, "dmg": 4, "pts": 9.0, "fly": true, "h": "ragwing"},
	"graveeel": {"name": "Gravesail Eel", "hp": 720.0, "speed": 1.75, "armor": 0.2, "reward": 26, "dmg": 4, "pts": 6.4, "fly": false, "h": "graveeel"},
	"squid": {"name": "Anchor Squid", "hp": 640.0, "speed": 3.2, "armor": 0.15, "reward": 32, "dmg": 4, "pts": 7.6, "fly": false, "h": "squid"},
	"hollow": {"name": "The Hollow Light", "hp": 26000.0, "speed": 0.62, "armor": 0.2, "reward": 800, "dmg": 60, "pts": 0.0, "fly": true, "h": "hollow"},
	# chapter 4. Terns are counted by the flock
	"ramhead": {"name": "Ramhead", "hp": 1050.0, "speed": 0.95, "armor": 0.35, "reward": 38, "dmg": 6, "pts": 9.5, "fly": false, "h": "ramhead"},
	"glassback": {"name": "Glassback", "hp": 820.0, "speed": 0.9, "armor": 0.25, "reward": 26, "dmg": 4, "pts": 8.0, "fly": false, "h": "glassback"},
	"splinter": {"name": "Splinter", "hp": 120.0, "speed": 2.2, "armor": 0.0, "reward": 4, "dmg": 1, "pts": 1.3, "fly": false, "h": "splinter"},
	"suit": {"name": "Empty Suit", "hp": 480.0, "speed": 1.0, "armor": 0.2, "reward": 18, "dmg": 3, "pts": 5.4, "fly": false, "h": "suit"},
	"tern": {"name": "Shard Tern", "hp": 88.0, "speed": 2.8, "armor": 0.0, "reward": 4, "dmg": 1, "pts": 6.4, "fly": true, "h": "tern"},
	"kelpwife": {"name": "Kelpwife", "hp": 740.0, "speed": 0.85, "armor": 0.1, "reward": 34, "dmg": 4, "pts": 8.0, "fly": false, "h": "kelpwife"},
	"strider": {"name": "Arch Strider", "hp": 2400.0, "speed": 1.05, "armor": 0.3, "reward": 70, "dmg": 10, "pts": 18.0, "fly": false, "h": "strider"},
	"firstkeeper": {"name": "The First Keeper", "hp": 64000.0, "speed": 0.55, "armor": 0.2, "reward": 1200, "dmg": 80, "pts": 0.0, "fly": false, "h": "firstkeeper"},
}

const ENEMY_UNLOCK := {"crab": 1, "urchin": 6, "bellcrab": 12, "moth": 14, "skipper": 22, "rowboat": 22, "buoy": 26, "brig": 30, "stalker": 33, "wreckback": 36,
	"stormwing": 43, "saltback": 45, "mistbuoy": 47, "ragwing": 50, "graveeel": 53, "squid": 56,
	"ramhead": 61, "glassback": 64, "suit": 66, "tern": 69, "kelpwife": 72, "strider": 75}

const ZONE_REVEAL_DAY := {1: 1, 4: 3, 2: 5, 3: 10, 8: 22, 10: 42, 9: 62}

const PETS := {
	"seal": {"name": "The Seal", "desc": "Explores with the girl. Digs faster, sniffs out buried things, +20% brass from trips.", "home": "station", "sprite": "seal_34", "model": "seal"},
	"gull": {"name": "Driftwood Gull", "desc": "Scouts the fog. +1 Chart every 3 days.", "home": "station", "sprite": "gull_side", "model": "gull", "catch": 7, "from": 3},
	"hermit": {"name": "Lantern Hermit", "desc": "Its little lamp guards the door. +2 Light.", "home": "station", "sprite": "wild_hermit", "model": "wild_hermit", "catch": 5, "from": 2},
	"wavecrab": {"name": "Wave Crab", "desc": "Finds sea glass in the surf. +1 Sea Glass every 2 days.", "home": "station", "sprite": "wavecrab", "model": "wavecrab", "catch": 6, "from": 3},
	"puffer": {"name": "Spirit Pufferfish", "desc": "Glows in the tide pool. +10% brass from kills.", "home": "pool", "sprite": "wild_puffer", "model": "wild_puffer", "fish": true, "from": 8},
	"kelpeel": {"name": "Kelp Eel", "desc": "Swims the tide pool. Fishing is easier.", "home": "pool", "sprite": "wild_kelpeel", "model": "wild_kelpeel", "fish": true, "from": 8},
	"puffin": {"name": "Pebble Puffin", "desc": "Brings a pebble of sea glass each dawn.", "home": "station", "sprite": "pet_pebble_puffin", "model": "pet_pebble_puffin", "catch": 7, "from": 16},
	"heron": {"name": "Old Grey Heron", "desc": "Stands by the pier and spots the fish. +1 fishing cast every day.", "home": "station", "sprite": "wild_heron", "model": "wild_heron", "catch": 8, "from": 11},
	"spearcrab": {"name": "Spear Crab", "desc": "Sharpens the harpoon bolts with its claws. Harpoons do +10% damage.", "home": "station", "sprite": "wild_spearcrab", "model": "wild_spearcrab", "catch": 9, "from": 17},
	"tideeel": {"name": "Tide Eel", "desc": "Lights up the tide pool. Net Casters hold for 0.4s longer.", "home": "pool", "sprite": "wild_tideeel", "model": "wild_tideeel", "fish": true, "from": 24},
	"otter": {"name": "Scout Otter", "desc": "Carries water in its bags. Fires on your defences burn out in just over half the time.", "home": "station", "sprite": "wild_otter", "model": "wild_otter", "catch": 7, "from": 31},
	"jelly": {"name": "Lantern Jelly", "desc": "Its lamp drifts over the tide pool. Beacon Lamps and Prism Towers burn 8% hotter.", "home": "pool", "sprite": "wild_jelly", "model": "wild_jelly", "fish": true, "from": 44},
	"helmcrab": {"name": "Helmet Crab", "desc": "Nothing gets through that helmet. Stunned defences wake up in two thirds of the time.", "home": "station", "sprite": "helmcrab", "model": "helmcrab", "catch": 9, "from": 51},
	"bellguard": {"name": "Bell Guard", "desc": "Stands at the door all night. Once every wave it throws whatever gets there back down the road.", "home": "station", "sprite": "bellguard", "model": "bellguard", "catch": 9, "from": 63},
	"ray": {"name": "Sea Ray", "desc": "Glides round the tide pool, and pulls at the boat's rope. Boat trips last a minute longer.", "home": "pool", "sprite": "wild_ray", "model": "wild_ray", "fish": true, "from": 74},
	"angler": {"name": "Little Angler", "desc": "Very small, very fierce, and it carries its own lamp. One more signal flare every night.", "home": "pool", "sprite": "wild_angler", "model": "wild_angler", "catch": 8, "from": 71},
	"jumperfish": {"name": "Jumper Fish", "desc": "Somebody has knitted it. Everything that comes by road is 6% slower: it shows them how cold the water is.", "home": "pool", "sprite": "jumperfish", "model": "jumperfish", "catch": 8, "from": 81},
	"pearpuffer": {"name": "Pear Puffer", "desc": "Nobody knows if it is a fruit. Every morning it leaves a golden pear on the doorstep, worth 25 brass.", "home": "pool", "sprite": "pearpuffer", "model": "pearpuffer", "catch": 8, "from": 97},
	"glassray": {"name": "Window Ray", "desc": "It swam through a stained-glass window once. Whatever a Prism Tower or a Beacon Lamp burns is lit up for all to see, and takes 6% more damage.", "home": "pool", "sprite": "glassray", "model": "glassray", "catch": 9, "from": 105},
	"tentfish": {"name": "Big Top Fish", "desc": "It flies ahead of whatever is coming and shows off. Everything that flies takes 8% more damage.", "home": "pool", "sprite": "tentfish", "model": "tentfish", "fish": true, "from": 105},
}

# where each pet is found, for the Pets list
const PET_WHERE := {"gull": "Gull Rocks, by boat", "hermit": "the Quiet Reef, by boat", "wavecrab": "the Wreck Shallows, by boat",
	"puffer": "Fishing, once the Tide Pool is dug", "kelpeel": "Fishing, once the Tide Pool is dug", "puffin": "Gull Rocks, from day 16",
	"heron": "the Sunken Garden, from day 11", "spearcrab": "the Drowned Light, from day 17", "tideeel": "Fishing, from day 24", "otter": "Raiders' Cove, from day 31",
	"jelly": "Fishing, from day 44", "helmcrab": "Stormhead, from day 51", "bellguard": "the Drowned Town, from day 63", "ray": "Fishing, from day 74", "angler": "the Keepers' Stair, from day 71"}

# What the Engineer can build at her bench: one of each pair, from the day it says
const INVENT := [
	{"day": 42, "cost": {"brass": 500, "glass": 6}, "two": [
		{"id": "wicks", "name": "Self-Lighting Wicks", "desc": "A road lantern that goes out lights itself again after 15 seconds."},
		{"id": "cups", "name": "Wind Cups", "desc": "In a storm or a gale, every defence reloads 15% faster."}]},
	{"day": 45, "cost": {"brass": 650, "glass": 8}, "two": [
		{"id": "wire", "name": "Steel Wire", "desc": "Nets hold everything half as long again."},
		{"id": "springs", "name": "Coil Springs", "desc": "Harpoons reload 18% faster."}]},
	{"day": 48, "cost": {"brass": 800, "glass": 10}, "two": [
		{"id": "rocket", "name": "Rook's Rocket", "desc": "One more signal flare every night, and every flare lands half as wide again."},
		{"id": "silver", "name": "Silvered Mirrors", "desc": "Beacon Lamps and Prism Towers burn 15% hotter."}]},
	{"day": 51, "cost": {"brass": 950, "glass": 12}, "two": [
		{"id": "mounts", "name": "Shock Mounts", "desc": "No defence stays stunned for more than two seconds."},
		{"id": "rifled", "name": "Rifled Barrels", "desc": "Anchor Mortars and Watchtowers do 18% more damage."}]},
	{"day": 54, "cost": {"brass": 1100, "glass": 14}, "two": [
		{"id": "pumps", "name": "Deck Pumps", "desc": "A burning defence puts itself out in three seconds."},
		{"id": "deepbell", "name": "Diving Bell", "desc": "Fog Bells reach 20% further, and what they find under the water stays found."}]},
	{"day": 57, "cost": {"brass": 1300, "glass": 16}, "two": [
		{"id": "battery", "name": "Storm Battery", "desc": "The lighthouse beam burns twice as hot."},
		{"id": "boom", "name": "Harbour Boom", "desc": "The first 8 Light you would lose each night is not lost."}]},
	{"day": 63, "cost": {"brass": 1400, "glass": 18}, "two": [
		{"id": "valves", "name": "Pressure Valves", "desc": "Tide Engines fill a quarter faster."},
		{"id": "shoring", "name": "Shoring", "desc": "A defence that is rammed or slammed is out for half as long."}]},
	{"day": 67, "cost": {"brass": 1500, "glass": 20}, "two": [
		{"id": "glasses", "name": "Long Glasses", "desc": "Harpoons and Watchtowers reach 12% further."},
		{"id": "grapnel", "name": "Grapnel Shot", "desc": "Anchor Mortars land a quarter wider."}]},
	{"day": 71, "cost": {"brass": 1600, "glass": 22}, "two": [
		{"id": "fork", "name": "Second Fork", "desc": "Singing Stones make everything near them another 8% faster."},
		{"id": "hammer", "name": "Clockwork Hammer", "desc": "Dark crystals beside the road break by themselves after ten seconds."}]},
	{"day": 75, "cost": {"brass": 1800, "glass": 24}, "two": [
		{"id": "crank", "name": "Beam Crank", "desc": "You can hold the lighthouse beam for twice as long."},
		{"id": "mainspring", "name": "Mainspring", "desc": "Every defence reloads 8% faster."}]},
]

var state := {}
var settings := {"music": 0.7, "sfx": 0.8, "fullscreen": false, "nights": "normal"}

# how hard the nights are, chosen in Settings: how many come, and how tough each one is (many2 and tough2 from chapter 2,
# whose creatures are tougher to begin with)
const NIGHT_LEVELS := {
	"gentle": {"name": "Gentle", "many": 0.8, "tough": 0.85},
	"normal": {"name": "Normal", "many": 1.0, "tough": 1.0},
	"fierce": {"name": "Fierce", "many": 1.6, "tough": 1.9, "boss_many": 1.2, "boss_tough": 1.25, "many2": 1.3, "tough2": 1.35},
}

# the crowd on the boss's night grows less, because it shields the boss
func night_many(day: int) -> float:
	var l: Dictionary = NIGHT_LEVELS.get(str(settings.get("nights", "normal")), NIGHT_LEVELS.normal)
	return float(l.get("boss_many", l.many)) if is_boss(day) else float(l.get("many2", l.many) if day > CHAPTER_DAYS else l.many)

func night_tough(day: int) -> float:
	var l: Dictionary = NIGHT_LEVELS.get(str(settings.get("nights", "normal")), NIGHT_LEVELS.normal)
	return float(l.get("boss_tough", l.tough)) if is_boss(day) else float(l.get("tough2", l.tough) if day > CHAPTER_DAYS else l.tough)

func boss_tough() -> float:
	return minf(night_tough(CHAPTER_DAYS), 1.1)

# The models are in a file of their own beside the exe: GitHub takes no file over 100 MB.
func _init() -> void:
	var models := OS.get_executable_path().get_base_dir() + "/Tidelight_models.pck"
	if FileAccess.file_exists(models):
		ProjectSettings.load_resource_pack(models)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	load_settings()

func new_state() -> Dictionary:
	return {
		"version": VERSION, "day": 1, "phase": "day", "brass": 160, "glass": 0, "charts": 1,
		"light": 20, "light_max": 20, "lighthouse": 1, "towers": [], "zones": [0, 1], "map": 3,
		"pets": ["seal"], "boat_used": false, "trips": 0, "hut": false, "kills": 0, "station": false, "pool": false,
		"seen": {}, "unlock_seen": {}, "nights_won": 0, "relics": [], "stats": {"lost": 0},
		"sent_back": {}, "night_log": [], "read_notes": [], "request": {}, "requests_done": [],
		"casts": 3, "chapter_done": false, "levels": {}, "explored": [], "built": [], "woken": [], "journal": [], "wen": Trader.fresh(), "osk": false, "named": [],
	}

func start_new() -> void:
	state = new_state()

func has_pet(p: String) -> bool:
	return p in state.get("pets", [])

# the pets the Journal knows of so far
func pets_known() -> Array:
	return PETS.keys().filter(func(p): return chapter(int(PETS[p].get("from", 1))) <= chapter(int(state.get("day", 1))) or has_pet(p))

# how many times the boat can go out in a day
func trips_per_day() -> int:
	return 2 if bool(state.get("hut", false)) else 1

func has_relic(r: String) -> bool:
	return r in state.get("relics", [])

# has a relic been woken at the standing stones? Then it does more
func woken(r: String) -> bool:
	return r in state.get("woken", [])

func wake_cost() -> Dictionary:
	return {"glass": 5 + 2 * state.get("woken", []).size()}

# one of the Engineer's inventions
func built(id: String) -> bool:
	return id in state.get("built", [])

# which of a pair of inventions has been built, if either
func invented(step: int) -> String:
	for o in INVENT[step].two:
		if built(o.id):
			return o.id
	return ""

# how many of her pairs are waiting to be chosen from
func inventions_waiting() -> int:
	var n := 0
	for i in INVENT.size():
		if int(state.get("day", 1)) >= int(INVENT[i].day) and invented(i) == "":
			n += 1
	return n

func explored(lid: String) -> bool:
	return lid in state.get("explored", [])

func casts_per_day() -> int:
	return 3 + (1 if has_pet("heron") else 0)

func zone_open(z: int) -> bool:
	return z in state.get("zones", [])

func is_calm(day: int) -> bool:
	return day % 14 == 7

func is_spring(day: int) -> bool:
	return day % 14 == 0

func is_boss(day: int) -> bool:
	return day % CHAPTER_DAYS == 0

func chapter(day: int) -> int:
	return 1 + (day - 1) / CHAPTER_DAYS

func tower_unlocked(kind: String) -> bool:
	return state.day >= TOWERS[kind].unlock

func add(res: String, n: int) -> void:
	state[res] = int(state.get(res, 0)) + n
	changed.emit()

func spend(cost: Dictionary) -> bool:
	for k in cost:
		if int(state.get(k, 0)) < int(cost[k]):
			return false
	for k in cost:
		state[k] = int(state[k]) - int(cost[k])
	changed.emit()
	return true

func can_afford(cost: Dictionary) -> bool:
	for k in cost:
		if int(state.get(k, 0)) < int(cost[k]):
			return false
	return true

# what a save point is called in the lists
func save_name(s: Dictionary) -> String:
	if s.kind == "chapter":
		return "Chapter %d complete" % chapter(LAST_DAY) if int(s.day) > LAST_DAY else "Chapter %d, Day %d" % [chapter(int(s.day)), s.day]
	return "Dawn, Day %d" % s.day

# how much Light there is each morning
func light_full() -> int:
	return 20 + (2 if has_pet("hermit") else 0) + [0, 0, 10, 20, 30][clampi(int(state.lighthouse), 1, 4)] + Trader.light_max() + Happening.osk_light() + (0 if not has_relic("keystone") else (10 if woken("keystone") else 5))

# the chapter just finished is the last there is so far
func finished() -> bool:
	return int(state.get("day", 1)) > LAST_DAY

const HP_LATE := 0.10

func hp_scale(day: int) -> float:
	# steep through chapter 1, gentler just after it because the new creatures are tougher to begin with, then steeper
	# again as every defence becomes a masterwork
	# from chapter 3 it goes up by the same amount each day: by then there are many more of them as well
	var later := float(clampi(day - 20, 0, 20))
	return HP_LATE * float(maxi(day - 40, 0)) + 1.0 + 0.12 * float(mini(day, 20) - 1) + 0.06 * later + 0.006 * later * later

# ---------- saving ----------
const SAVE_DIR := "user://saves/"

func save_point(kind: String) -> void:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)
	var data := state.duplicate(true)
	data["saved_at"] = Time.get_datetime_string_from_system(false, true)
	data["kind"] = kind
	var name := "dawn_%03d.json" % int(state.day)
	if kind == "chapter":
		name = "chapter_%03d.json" % int(state.day)
	var f := FileAccess.open(SAVE_DIR + name, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(data))
		f.close()
	_prune()

func _prune() -> void:
	var dawns: Array = []
	for s in list_saves():
		if s.file.begins_with("dawn_"):
			dawns.append(s)
	dawns.sort_custom(func(a, b): return a.at < b.at)
	while dawns.size() > 3:
		DirAccess.remove_absolute(SAVE_DIR + str(dawns.pop_front().file))

func list_saves() -> Array:
	var out: Array = []
	var d := DirAccess.open(SAVE_DIR)
	if d == null:
		return out
	for f in d.get_files():
		if not f.ends_with(".json"):
			continue
		var txt := FileAccess.get_file_as_string(SAVE_DIR + f)
		var data = JSON.parse_string(txt)
		if typeof(data) == TYPE_DICTIONARY:
			out.append({"file": f, "day": int(data.get("day", 1)), "kind": str(data.get("kind", "dawn")), "at": str(data.get("saved_at", ""))})
	out.sort_custom(func(a, b): return a.day > b.day if a.day != b.day else a.file < b.file)
	return out

func load_save(file: String) -> bool:
	var txt := FileAccess.get_file_as_string(SAVE_DIR + file)
	var data = JSON.parse_string(txt)
	if typeof(data) != TYPE_DICTIONARY:
		return false
	var old_map := int(data.get("map", 0))
	var base := new_state()
	for k in base:
		if not data.has(k):
			data[k] = base[k]
	for k in ["day", "brass", "glass", "charts", "light", "light_max", "lighthouse", "kills", "nights_won", "casts"]:
		data[k] = int(data[k])
	var zs: Array = []
	for z in data.zones:
		zs.append(int(z))
	data.zones = zs
	# boat trips used to be menus over three zones; they are islands to walk now
	var old_trips := {5: "reef", 6: "wreck", 7: "gulls"}
	for z in old_trips:
		if z in zs and not old_trips[z] in data.explored:
			data.explored.append(old_trips[z])
	if old_map != 3:
		# a save from before the 3D island: the pads are in new places, so the towers are
		# refunded in brass and the map is opened up to the day the save was made
		for tw in data.towers:
			var info: Dictionary = TOWERS.get(str(tw.kind), {})
			if info.is_empty():
				continue
			for i in int(tw.level) + 1:
				data.brass = int(data.brass) + int(info.cost[i])
		data.towers = []
		var nz: Array = [0]
		for z in ZONE_REVEAL_DAY:
			if int(ZONE_REVEAL_DAY[z]) <= int(data.day):
				nz.append(int(z))
		for z in zs:
			if z >= 5:
				nz.append(z)
		data.zones = nz
		data.map = 3
	# chapter 1 used to be the end of the game: its last save goes on into chapter 2 now
	if bool(data.get("chapter_done", false)) and int(data.day) <= LAST_DAY:
		data.chapter_done = false
	state = data
	return true

func latest_save() -> String:
	var s := list_saves()
	s.sort_custom(func(a, b): return a.at > b.at if a.at != b.at else a.day > b.day)
	return "" if s.is_empty() else str(s[0].file)

func delete_all_saves() -> void:
	for s in list_saves():
		DirAccess.remove_absolute(SAVE_DIR + s.file)

func load_settings() -> void:
	var t := FileAccess.get_file_as_string("user://settings.json")
	var d = JSON.parse_string(t) if t != "" else null
	if typeof(d) == TYPE_DICTIONARY:
		for k in d:
			settings[k] = d[k]

func save_settings() -> void:
	var f := FileAccess.open("user://settings.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(settings))
