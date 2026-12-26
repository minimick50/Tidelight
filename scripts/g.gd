extends Node

signal changed
signal toast(text)

const VERSION := "1.0-chapter6"
const CHAPTER_DAYS := 20
const LAST_DAY := 120              # the last night of the story: after it comes the Long Watch (scripts/game/long_watch.gd), which has no end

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
	"sealserpent": 1.5, "spikemine": 1.9, "jestercrab": 0.98, "pursebeast": 1.6, "pipecroc": 2.0, "kingfisher": 1.05, "bellowfish": 1.65, "treelobster": 2.0, "drillmole": 1.55, "waxseal": 1.6, "inkwell": 2.2, "lacemoth": 1.0, "wickrat": 1.9, "brollybat": 1.3, "whistlebird": 0.85, "cloudram": 2.1, "cook": 2.2, "raiddiver": 2.35, "whale": 5.25, "puppeteer": 4.7, "walkingtree": 6.7, "organfish": 4.5, "serpent": 9.4, "moonammonite": 5.0, "galebird": 2.75, "lionship": 9.5, "liondeck": 4.7, "steamer": 7.3, "falselight": 7.7,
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
	"sing": {"name": "Singing Stone", "short": "Makes its neighbours faster", "desc": "Harmless by itself. Every defence it can reach works faster and wakes sooner.", "cost": [200, 240, 340], "range": [8.6, 9.6, 10.8],
		"dmg": [0.0, 0.0, 0.0], "rate": [0.0, 0.0, 0.0], "air": false, "ground": false, "unlock": 68, "boost": [0.14, 0.19, 0.25]},
	# the ones that came later (scripts/units/arms.gd says what they do, blender/towers3.py has their models). "note" is what the Keeper has to say about each
	"sling": {"name": "Pebble Sling", "short": "Cheap and quick. Air and ground", "desc": "Throws pebbles one after another at anything that walks or flies. Armour turns most of them.", "cost": [45, 60, 95], "range": [5.8, 6.3, 6.9],
		"dmg": [10.0, 17.0, 28.0], "rate": [0.55, 0.50, 0.45], "air": true, "ground": true, "unlock": 2,
		"note": "I made one of these when I was nine. My mother took it off me. This one is bigger."},
	"kelp": {"name": "Kelp Slinger", "short": "Makes the road slippery", "desc": "Throws wet kelp on the road. Whatever walks over it slips and slows down, and it lies there for a while. Ground only.", "cost": [60, 80, 130], "range": [6.6, 7.1, 7.7],
		"dmg": [6.0, 10.0, 16.0], "rate": [3.6, 3.3, 3.0], "air": false, "ground": true, "unlock": 7, "patch": [1.7, 1.95, 2.25], "last": [6.0, 7.5, 9.0], "slip": [0.40, 0.50, 0.60],
		"note": "I have fallen over on that road every morning for forty years. It might as well be some use."},
	"kettle": {"name": "Big Kettle", "short": "Steam all round. Softens armour", "desc": "Lets off steam at everything close to it, on the ground and in the air. Steam goes straight through armour, and leaves it half as strong for a while.", "cost": [95, 115, 185], "range": [3.9, 4.2, 4.6],
		"dmg": [24.0, 39.0, 62.0], "rate": [3.0, 2.8, 2.6], "air": true, "ground": true, "unlock": 9, "soft": [4.0, 5.0, 6.0],
		"note": "Forty gallons. You will never want for a cup of tea out there, and nor will they."},
	"crane": {"name": "Salvage Crane", "short": "More brass from what falls near it", "desc": "Whatever is stopped within its reach leaves more brass behind. Every so often it picks a small one up and drops it.", "cost": [110, 140, 220], "range": [5.4, 6.0, 6.6],
		"dmg": [40.0, 66.0, 105.0], "rate": [7.0, 6.2, 5.4], "air": false, "ground": true, "unlock": 16, "find": [0.35, 0.50, 0.65],
		"note": "They have half my shed stuck to them. I would like it back, please."},
	"pots": {"name": "Lobster Pots", "short": "Traps that wait on the road", "desc": "Sets pots on the roads round it, and they wait there. The first thing to tread on one is caught in it for a while. It goes on setting them between waves. Ground only.", "cost": [130, 155, 230], "range": [6.5, 7.0, 7.6],
		"dmg": [80.0, 128.0, 200.0], "rate": [4.2, 3.6, 3.0], "air": false, "ground": true, "unlock": 27, "hold": [1.8, 2.3, 2.8], "most": [4, 5, 6],
		"note": "Easy to walk into, hard to walk out of. Mind where you put your own feet."},
	"barrel": {"name": "Barrel Run", "short": "Rolls down the road into all of them", "desc": "Rolls a barrel down the road towards the sea. It hits everything it meets on the way and knocks it back a step. Ground only.", "cost": [160, 190, 280], "range": [6.4, 6.9, 7.4],
		"dmg": [72.0, 116.0, 182.0], "rate": [4.8, 4.5, 4.2], "air": false, "ground": true, "unlock": 35, "roll": [10.0, 12.0, 14.0],
		"note": "There were herring in them once. There is still something in them. I have not looked."},
	"fixer": {"name": "Fixing Post", "short": "Mends its neighbours, and oils them", "desc": "A tin man with a bucket and a hammer. He puts out fires and frees defences that are stunned, frozen, inked or sealed. Everything he looks after does more damage.", "cost": [140, 170, 240], "range": [8.2, 9.0, 10.0],
		"dmg": [0.0, 0.0, 0.0], "rate": [5.0, 4.2, 3.5], "air": false, "ground": false, "unlock": 38, "oil": [0.10, 0.15, 0.22],
		"note": "I gave him my old cap. He has started tapping things to see if they are sound, the way I do."},
	"rod": {"name": "Storm Rod", "short": "Lightning that jumps between them", "desc": "Lightning jumps from one creature to the next. It hurts half as much again if they are wet, and it finds what is hiding under the water. In a storm it works faster.", "cost": [200, 240, 340], "range": [7.0, 7.6, 8.3],
		"dmg": [85.0, 136.0, 214.0], "rate": [2.4, 2.3, 2.2], "air": true, "ground": true, "unlock": 44, "jumps": [2, 3, 4],
		"note": "Rook drew it on a napkin. I said it would never work. I would like it written down that I said that."},
	"kites": {"name": "Fighting Kites", "short": "Hunt flyers a long way off", "desc": "Kites on long lines that dive at whatever flies. When nothing does they go for things on the ground, for half the damage. Faster in a wind.", "cost": [210, 250, 350], "range": [10.0, 11.0, 12.0],
		"dmg": [48.0, 77.0, 120.0], "rate": [1.6, 1.5, 1.4], "air": true, "ground": true, "unlock": 52, "kites": [2, 3, 4],
		"note": "The girl painted the faces. They all look cross. She says they are only concentrating."},
	"horn": {"name": "Foghorn", "short": "Frightens them back down the road", "desc": "So loud that everything near it turns round and runs, flyers and all. It blows mist away and brings up what is hiding under the water. The very big ones take no notice.", "cost": [180, 220, 310], "range": [6.4, 6.9, 7.5],
		"dmg": [16.0, 26.0, 40.0], "rate": [7.5, 7.0, 6.5], "air": true, "ground": true, "unlock": 55, "fright": [1.7, 2.1, 2.5],
		"note": "Off a liner. The liner did not need it any more. I have asked everybody to wear a hat."},
	"ice": {"name": "Ice House", "short": "Freezes them solid", "desc": "Throws northern ice. Every hit slows them, and after the fourth they are frozen solid. What is frozen is hurt more by everything, and flyers fall down.", "cost": [210, 250, 350], "range": [7.2, 7.8, 8.5],
		"dmg": [32.0, 51.0, 80.0], "rate": [0.85, 0.80, 0.75], "air": true, "ground": true, "unlock": 65, "freeze": [1.7, 2.2, 2.7],
		"note": "It came down from the arch in straw. It has not melted at all. I keep the butter in there."},
	"lance": {"name": "Crystal Lance", "short": "One line of light through all of them", "desc": "Gathers light for a while, then lets it all go in a straight line through everything in the way, on the ground and in the air. Half of any armour does not count.", "cost": [300, 360, 500], "range": [13.0, 14.5, 16.0],
		"dmg": [190.0, 305.0, 480.0], "rate": [6.5, 6.2, 5.9], "air": true, "ground": true, "unlock": 74,
		"note": "Do not stand in front of it. Do not stand behind it either, until I have worked out what the back does."},
	"tin": {"name": "Tin Crab Works", "short": "Clockwork crabs that stand in the way", "desc": "Clockwork crabs walk out onto the road and stand in the way. Nothing gets past one until it is broken, and then another comes. The very big ones step over them.", "cost": [260, 310, 430], "range": [5.5, 6.0, 6.6],
		"dmg": [26.0, 42.0, 66.0], "rate": [9.0, 8.0, 7.0], "air": false, "ground": true, "unlock": 82, "crabs": [2, 3, 4], "hp": [120.0, 190.0, 290.0],
		"note": "I only meant to make one, to see if I could. It made the second."},
	"firefly": {"name": "Firefly House", "short": "Burns them, and flies on to the next", "desc": "Fireflies settle on a creature and burn it, armour or no armour. When it falls they fly on to the next one.", "cost": [250, 300, 420], "range": [7.2, 7.8, 8.4],
		"dmg": [50.0, 81.0, 127.0], "rate": [3.0, 2.7, 2.4], "air": true, "ground": true, "unlock": 87, "stay": [6.0, 6.5, 7.0],
		"note": "They come home by themselves in the morning. I leave the little doors open and a saucer of jam."},
	"burnglass": {"name": "Burning Glass", "short": "Hotter and hotter, on one of them", "desc": "One beam on one creature, and the longer it stays there the hotter it gets, up to six times as hot. For the very tough ones.", "cost": [320, 380, 520], "range": [6.8, 7.4, 8.1],
		"dmg": [26.0, 42.0, 65.0], "rate": [0.0, 0.0, 0.0], "air": true, "ground": true, "unlock": 94,
		"note": "I read the paper through it on Sundays. You have to be quick, or there is no paper."},
	"clock": {"name": "Slow Clock", "short": "Sends them back a few seconds", "desc": "Every so often it turns time back: everything near it, walking or flying, is where it was a few seconds ago. The great ones only go back half as far.", "cost": [340, 400, 540], "range": [6.6, 7.3, 8.1],
		"dmg": [0.0, 0.0, 0.0], "rate": [14.0, 13.0, 12.0], "air": true, "ground": true, "unlock": 105, "back": [4, 5, 6],
		"note": "It was the station clock. It was always slow. It turns out that it was not a fault."},
	"thunder": {"name": "Old Thunderer", "short": "The whole island. There is only one", "desc": "One enormous ball every so often, anywhere on the island, wherever the most of them are. Twice the damage to ships. There is only one of it, so it matters where you put it.", "cost": [900, 1100, 1500], "range": [26.0, 30.0, 34.0],
		"dmg": [1100.0, 1780.0, 2800.0], "rate": [13.0, 12.5, 12.0], "air": false, "ground": true, "unlock": 111, "splash": [3.2, 3.5, 3.8], "one": true,
		"note": "It has been fired twice. The first time was by accident. Nobody has ever owned up to the second."},
}
# what each is for, the way the page to build from sets them out
const JOBS := {"hit": "One at a time", "crowd": "Many at once", "hold": "Slow them and stop them", "help": "Help the others"}
const JOB := {"sling": "hit", "harpoon": "hit", "lamp": "hit", "watch": "hit", "burnglass": "hit",
	"kettle": "crowd", "mortar": "crowd", "barrel": "crowd", "rod": "crowd", "prism": "crowd", "kites": "crowd", "lance": "crowd", "firefly": "crowd", "thunder": "crowd",
	"bell": "hold", "kelp": "hold", "net": "hold", "pots": "hold", "horn": "hold", "wave": "hold", "ice": "hold", "tin": "hold", "clock": "hold",
	"crane": "help", "fixer": "help", "sing": "help"}
# what a defence that picks one creature goes for, chosen at the pad
const AIMS := {"front": "Nearest the door", "tough": "The toughest", "weak": "The weakest"}
const AIMERS := ["harpoon", "lamp", "watch", "prism", "sling", "rod", "ice", "burnglass", "firefly", "kites"]
const AIM_DAY := 6
# A defence at its highest level can be made a masterwork, one of two ways, from day 18: by then somebody who looks round has nothing
# left to raise, and there are two days to get ready for the first of the great ones
const MASTER_DAY := 18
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
	"sing": [{"id": "choir", "name": "Choir", "desc": "Carries a third further."}, {"id": "hush", "name": "Hush", "desc": "Creatures close by walk a quarter slower."}],
	"sling": [{"id": "three", "name": "Three at Once", "desc": "Every throw is three pebbles, at three of them."}, {"id": "smooth", "name": "Lucky Stones", "desc": "Every fourth pebble hits three times as hard, and bursts."}],
	"kelp": [{"id": "strands", "name": "Long Strands", "desc": "The weed lies there twice as long."}, {"id": "sting", "name": "Stinging Weed", "desc": "It hurts to walk on."}],
	"kettle": [{"id": "spouts", "name": "Long Spouts", "desc": "The steam reaches almost a third further."}, {"id": "boil", "name": "Rolling Boil", "desc": "Scalded armour is no use at all until it cools."}],
	"crane": [{"id": "jib", "name": "Long Jib", "desc": "Reaches almost a third further."}, {"id": "eyes", "name": "Sharp Eyes", "desc": "Every twentieth thing that falls in its reach has sea glass on it."}],
	"pots": [{"id": "roomy", "name": "Roomy Pots", "desc": "Each pot catches two."}, {"id": "lids", "name": "Sprung Lids", "desc": "A pot hurts everything round it when it shuts."}],
	"barrel": [{"id": "hoops", "name": "Iron Hoops", "desc": "Rolls a third further, and hits the last as hard as the first."}, {"id": "herring", "name": "Full Barrels", "desc": "It bursts at the end, and the road is slippery with herring for a while."}],
	"fixer": [{"id": "hands", "name": "Quick Hands", "desc": "Mends two at a time, and almost twice as often."}, {"id": "oil", "name": "Good Oil", "desc": "What he looks after gets twice as much more damage."}],
	"rod": [{"id": "mast", "name": "Tall Mast", "desc": "Jumps to two more."}, {"id": "jars", "name": "Full Jars", "desc": "Every fourth stroke is two and a half times as strong, and stuns."}],
	"kites": [{"id": "tails", "name": "Long Tails", "desc": "They tangle what they hit, and slow it."}, {"id": "string", "name": "More String", "desc": "Two more kites."}],
	"horn": [{"id": "low", "name": "Lower Note", "desc": "What it has shaken takes 25% more damage for a while."}, {"id": "twin", "name": "Twin Horns", "desc": "Carries a quarter further."}],
	"ice": [{"id": "black", "name": "Black Ice", "desc": "If they break while they are frozen, the pieces hurt everything near them."}, {"id": "winter", "name": "Long Winter", "desc": "They stay frozen almost twice as long."}],
	"lance": [{"id": "full", "name": "Full Charge", "desc": "Hits 70% harder, and takes a little longer to gather."}, {"id": "after", "name": "Afterglow", "desc": "The line goes on burning for three seconds."}],
	"tin": [{"id": "lobster", "name": "Tin Lobsters", "desc": "More than twice as hard to break."}, {"id": "powder", "name": "Overwound", "desc": "When one breaks, its spring goes off in all directions."}],
	"firefly": [{"id": "queen", "name": "A Queen", "desc": "When they fly on, they fly on to two."}, {"id": "grass", "name": "Lit Up", "desc": "Whatever they are on takes 15% more damage from everything."}],
	"burnglass": [{"id": "double", "name": "Second Glass", "desc": "Gets hot twice as quickly."}, {"id": "cool", "name": "Slow to Cool", "desc": "Keeps most of its heat when it turns to the next."}],
	"clock": [{"id": "twelve", "name": "Strikes Twelve", "desc": "It also takes a tenth of the health they started with. Much less from the great ones."}, {"id": "borrow", "name": "Borrowed Time", "desc": "Every defence near it is ready again at once."}],
	"thunder": [{"id": "grape", "name": "Five More", "desc": "The ball breaks up, and the pieces come down all round."}, {"id": "fuse", "name": "The Long Fuse", "desc": "Hits half as hard again, and a little wider."}],
}
# From day 45 Rook can tune a masterwork, three times over, for brass alone. By day 97 a careful player has done that to all of them,
# so there is a fourth time in chapter 5 and a fifth in chapter 6, for sea glass as well
const TUNE_DAY := 45
const TUNE_COST := [400, 700, 1000]
const TUNE := 0.08

# in the Long Watch she never stops, and it never gets cheaper
func tune_most() -> int:
	return clampi(chapter(int(state.day)) - 1, TUNE_COST.size(), 5) if not LongWatch.on(int(state.day)) else 99

func tune_price(n: int) -> Dictionary:
	return {"brass": tune_cost(n)} if n < TUNE_COST.size() else {"brass": tune_cost(n), "glass": mini(6 + 3 * (n - TUNE_COST.size()), 24)}

func tune_cost(n: int) -> int:
	return int(TUNE_COST[n]) if n < TUNE_COST.size() else 1500 + 700 * (n - TUNE_COST.size())
const MAX_LEVEL_CH1 := 2
const LEVEL3_DAY := 8            # the third level of everything, from this day

const ENEMIES := {
	"crab": {"name": "Driftwood Crab", "hp": 100.0, "speed": 1.55, "armor": 0.0, "reward": 5, "dmg": 1, "pts": 1.0, "fly": false, "h": "crab"},
	"urchin": {"name": "Sea Urchin", "hp": 150.0, "speed": 1.25, "armor": 0.0, "reward": 7, "dmg": 1, "pts": 1.5, "fly": false, "h": "urchin"},
	"bellcrab": {"name": "Armoured Bell Crab", "hp": 380.0, "speed": 0.95, "armor": 0.4, "reward": 14, "dmg": 2, "pts": 3.0, "fly": false, "h": "bellcrab"},
	"moth": {"name": "Lantern Moth", "hp": 110.0, "speed": 2.1, "armor": 0.0, "reward": 7, "dmg": 1, "pts": 2.0, "fly": true, "h": "moth"},
	"boss": {"name": "The One-Clawed Wreck", "hp": 2800.0, "speed": 0.5, "armor": 0.3, "reward": 300, "dmg": 12, "pts": 0.0, "fly": false, "h": "boss"},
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
	"hollow": {"name": "The Hollow Light", "hp": 22000.0, "speed": 0.62, "armor": 0.2, "reward": 800, "dmg": 60, "pts": 0.0, "fly": true, "h": "hollow"},
	# chapter 4. Terns are counted by the flock
	"ramhead": {"name": "Ramhead", "hp": 1050.0, "speed": 0.95, "armor": 0.35, "reward": 38, "dmg": 6, "pts": 9.5, "fly": false, "h": "ramhead"},
	"glassback": {"name": "Glassback", "hp": 820.0, "speed": 0.9, "armor": 0.25, "reward": 26, "dmg": 4, "pts": 8.0, "fly": false, "h": "glassback"},
	"splinter": {"name": "Splinter", "hp": 120.0, "speed": 2.2, "armor": 0.0, "reward": 4, "dmg": 1, "pts": 1.3, "fly": false, "h": "splinter"},
	"suit": {"name": "Empty Suit", "hp": 480.0, "speed": 1.0, "armor": 0.2, "reward": 18, "dmg": 3, "pts": 5.4, "fly": false, "h": "suit"},
	"tern": {"name": "Shard Tern", "hp": 88.0, "speed": 2.8, "armor": 0.0, "reward": 4, "dmg": 1, "pts": 6.4, "fly": true, "h": "tern"},
	"kelpwife": {"name": "Kelpwife", "hp": 740.0, "speed": 0.85, "armor": 0.1, "reward": 34, "dmg": 4, "pts": 8.0, "fly": false, "h": "kelpwife"},
	"strider": {"name": "Arch Strider", "hp": 2400.0, "speed": 1.05, "armor": 0.3, "reward": 70, "dmg": 10, "pts": 18.0, "fly": false, "h": "strider"},
	"firstkeeper": {"name": "The First Keeper", "hp": 64000.0, "speed": 0.55, "armor": 0.2, "reward": 1200, "dmg": 80, "pts": 0.0, "fly": false, "h": "firstkeeper"},
	# chapters 5 and 6. What they do is in Ways
	"sealserpent": {"name": "Seal Serpent", "hp": 980.0, "speed": 1.15, "armor": 0.2, "reward": 34, "dmg": 5, "pts": 8.5, "fly": false, "h": "sealserpent"},
	"spikemine": {"name": "Spiked Mine", "hp": 560.0, "speed": 1.05, "armor": 0.3, "reward": 22, "dmg": 5, "pts": 6.0, "fly": false, "h": "spikemine"},
	"jestercrab": {"name": "Jester Crab", "hp": 430.0, "speed": 1.65, "armor": 0.1, "reward": 18, "dmg": 3, "pts": 4.6, "fly": false, "h": "jestercrab"},
	"pursebeast": {"name": "Purse Beast", "hp": 1150.0, "speed": 0.9, "armor": 0.35, "reward": 60, "dmg": 5, "pts": 9.5, "fly": false, "h": "pursebeast"},
	"pipecroc": {"name": "Pan-Pipe Crocodile", "hp": 940.0, "speed": 1.0, "armor": 0.25, "reward": 34, "dmg": 5, "pts": 8.8, "fly": false, "h": "pipecroc"},
	"kingfisher": {"name": "Clockwork Kingfisher", "hp": 250.0, "speed": 2.8, "armor": 0.0, "reward": 16, "dmg": 2, "pts": 3.8, "fly": true, "h": "kingfisher"},
	"bellowfish": {"name": "Bellows Fish", "hp": 640.0, "speed": 1.2, "armor": 0.1, "reward": 30, "dmg": 4, "pts": 7.6, "fly": true, "h": "bellowfish"},
	"treelobster": {"name": "Bottle-Tree Lobster", "hp": 1950.0, "speed": 0.7, "armor": 0.35, "reward": 56, "dmg": 8, "pts": 15.0, "fly": false, "h": "treelobster"},
	"drillmole": {"name": "Drill Mole", "hp": 780.0, "speed": 1.05, "armor": 0.3, "reward": 30, "dmg": 4, "pts": 7.6, "fly": false, "h": "drillmole"},
	"waxseal": {"name": "Seal-Wax Crab", "hp": 660.0, "speed": 1.2, "armor": 0.3, "reward": 28, "dmg": 4, "pts": 7.0, "fly": false, "h": "waxseal"},
	"inkwell": {"name": "Inkwell Octopus", "hp": 580.0, "speed": 1.0, "armor": 0.1, "reward": 26, "dmg": 4, "pts": 6.6, "fly": false, "h": "inkwell"},
	"lacemoth": {"name": "Lace Moth", "hp": 370.0, "speed": 1.55, "armor": 0.0, "reward": 20, "dmg": 3, "pts": 5.2, "fly": true, "h": "lacemoth"},
	"wickrat": {"name": "Wick Thief", "hp": 270.0, "speed": 2.3, "armor": 0.0, "reward": 16, "dmg": 2, "pts": 3.6, "fly": false, "h": "wickrat"},
	"brollybat": {"name": "Umbrella Bat", "hp": 340.0, "speed": 1.85, "armor": 0.0, "reward": 18, "dmg": 3, "pts": 4.8, "fly": true, "h": "brollybat"},
	"whistlebird": {"name": "Whistle Bird", "hp": 250.0, "speed": 1.9, "armor": 0.0, "reward": 18, "dmg": 2, "pts": 4.6, "fly": true, "h": "whistlebird"},
	"cloudram": {"name": "Storm Ram", "hp": 1280.0, "speed": 0.95, "armor": 0.2, "reward": 44, "dmg": 7, "pts": 11.0, "fly": false, "h": "cloudram"},
	"cook": {"name": "Fire-Pot Cook", "hp": 430.0, "speed": 2.0, "armor": 0.0, "reward": 20, "dmg": 3, "pts": 5.4, "fly": false, "h": "cook", "human": true},
	"raiddiver": {"name": "Raider Diver", "hp": 570.0, "speed": 1.25, "armor": 0.2, "reward": 26, "dmg": 4, "pts": 7.0, "fly": false, "h": "raiddiver", "human": true},
	"whale": {"name": "The Chained Whale", "hp": 30000.0, "speed": 1.5, "armor": 0.2, "reward": 600, "dmg": 0, "pts": 0.0, "fly": false, "h": "whale"},
	"puppeteer": {"name": "The Puppeteer", "hp": 42000.0, "speed": 0.5, "armor": 0.2, "reward": 620, "dmg": 60, "pts": 0.0, "fly": false, "h": "puppeteer"},
	"walkingtree": {"name": "The Tree That Walked", "hp": 54000.0, "speed": 0.46, "armor": 0.25, "reward": 640, "dmg": 60, "pts": 0.0, "fly": false, "h": "walkingtree"},
	"organfish": {"name": "The Pipe Organ", "hp": 125000.0, "speed": 0.52, "armor": 0.25, "reward": 660, "dmg": 60, "pts": 0.0, "fly": false, "h": "organfish"},
	"serpent": {"name": "The Lighthouse Serpent", "hp": 62000.0, "speed": 1.8, "armor": 0.2, "reward": 1200, "dmg": 0, "pts": 0.0, "fly": false, "h": "serpent"},
	"moonammonite": {"name": "The Moon Shell", "hp": 100000.0, "speed": 0.5, "armor": 0.25, "reward": 700, "dmg": 60, "pts": 0.0, "fly": false, "h": "moonammonite"},
	"galebird": {"name": "The Weather Bird", "hp": 70000.0, "speed": 0.55, "armor": 0.15, "reward": 720, "dmg": 60, "pts": 0.0, "fly": true, "h": "galebird"},
	"lionship": {"name": "The Lion of the Air", "hp": 36000.0, "speed": 1.5, "armor": 0.15, "reward": 400, "dmg": 0, "pts": 0.0, "fly": true, "h": "lionship", "human": true},
	"liondeck": {"name": "The Lion, Grounded", "hp": 38000.0, "speed": 1.0, "armor": 0.25, "reward": 500, "dmg": 0, "pts": 0.0, "fly": false, "h": "liondeck", "human": true, "ship": true},
	"steamer": {"name": "The Magnet Steamer", "hp": 65500.0, "speed": 1.4, "armor": 0.25, "reward": 760, "dmg": 0, "pts": 0.0, "fly": false, "h": "steamer", "human": true, "ship": true},
	"falselight": {"name": "The False Light", "hp": 88000.0, "speed": 0.5, "armor": 0.2, "reward": 2000, "dmg": 80, "pts": 0.0, "fly": false, "h": "falselight"},
}

const ENEMY_UNLOCK := {"crab": 1, "urchin": 6, "bellcrab": 12, "moth": 14, "skipper": 22, "rowboat": 22, "buoy": 26, "brig": 30, "stalker": 33, "wreckback": 36,
	"stormwing": 43, "saltback": 45, "mistbuoy": 47, "ragwing": 50, "graveeel": 53, "squid": 56,
	"ramhead": 61, "glassback": 64, "suit": 66, "tern": 69, "kelpwife": 72, "strider": 75,
	"sealserpent": 81, "spikemine": 83, "jestercrab": 85, "pursebeast": 86, "pipecroc": 89, "kingfisher": 90, "bellowfish": 93, "treelobster": 94, "drillmole": 97, "waxseal": 98, "inkwell": 101, "lacemoth": 102, "wickrat": 103, "brollybat": 106, "whistlebird": 106, "cloudram": 107, "cook": 109, "raiddiver": 113}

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
	"jelly": "Fishing, from day 44", "helmcrab": "Stormhead, from day 51", "bellguard": "the Drowned Town, from day 63", "ray": "Fishing, from day 74", "angler": "the Keepers' Stair, from day 71",
	"jumperfish": "the Winter Station, from day 81", "pearpuffer": "the Pear Tree, from day 97", "glassray": "the Abbey, from day 105", "tentfish": "Fishing, from day 105"}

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
	{"day": 60, "cost": {"brass": 1350, "glass": 17}, "two": [
		{"id": "coils", "name": "Copper Coils", "desc": "Lightning from a Storm Rod jumps to one more."},
		{"id": "reeds", "name": "Brass Reeds", "desc": "What a Foghorn frightens runs for half as long again."}]},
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
	{"day": 79, "cost": {"brass": 1900, "glass": 25}, "two": [
		{"id": "saws", "name": "Ice Saws", "desc": "Ice Houses freeze things with one hit fewer."},
		{"id": "facets", "name": "Cut Facets", "desc": "Crystal Lances gather their light a fifth faster."}]},
	{"day": 83, "cost": {"brass": 2000, "glass": 26}, "two": [
		{"id": "pipes", "name": "Hot-Water Pipes", "desc": "A defence that is frozen, inked or sealed is free again in half the time."},
		{"id": "hooks", "name": "Boat Hooks", "desc": "Nothing can hold on to a defence for more than four seconds."}]},
	{"day": 90, "cost": {"brass": 2200, "glass": 28}, "two": [
		{"id": "bellows", "name": "Lamp Bellows", "desc": "Beacon Lamps and Prism Towers reach 10% further."},
		{"id": "barbs", "name": "Barbed Bolts", "desc": "Whatever a Harpoon hits walks a quarter slower for a while."}]},
	{"day": 93, "cost": {"brass": 2300, "glass": 29}, "two": [
		{"id": "springs2", "name": "Double Springs", "desc": "Every Tin Crab Works has one more crab out at a time."},
		{"id": "honey", "name": "Honeydew", "desc": "Fireflies stay for half as long again."}]},
	{"day": 97, "cost": {"brass": 2400, "glass": 30}, "two": [
		{"id": "tidewheel", "name": "Tide Wheel", "desc": "For twenty seconds after every turn of the tide, every defence works 30% faster."},
		{"id": "meshes", "name": "Barbed Nets", "desc": "Whatever is held in a net is hurt 20% more by everything."}]},
	{"day": 103, "cost": {"brass": 2600, "glass": 32}, "two": [
		{"id": "belfry", "name": "Belfry", "desc": "Fog Bells can hit whatever flies as well."},
		{"id": "wedges", "name": "Door Wedges", "desc": "The first two creatures to reach the door every night do no harm."}]},
	{"day": 107, "cost": {"brass": 2700, "glass": 33}, "two": [
		{"id": "smoked", "name": "Smoked Glass", "desc": "Burning Glasses get hot a third faster."},
		{"id": "weight", "name": "Longer Pendulum", "desc": "Slow Clocks turn time back two seconds further."}]},
	{"day": 110, "cost": {"brass": 2800, "glass": 34}, "two": [
		{"id": "reserve", "name": "Reserve Lamp", "desc": "The first time the Light goes out in a night, it comes back with 12."},
		{"id": "conductor", "name": "Lightning Rods", "desc": "Every fifteenth creature stopped brings down a stroke of lightning on another."}]},
]

var state := {}
var settings := {"music": 0.7, "sfx": 0.8, "fullscreen": false, "nights": "normal", "shake": 1.0, "text": "normal", "speed": false, "keys": {}, "rumble": true}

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
	return (float(l.get("boss_many", l.many)) if is_boss(day) else float(l.get("many2", l.many) if day > CHAPTER_DAYS else l.many)) * word_many(day)

func _tough(day: int) -> float:
	var l: Dictionary = NIGHT_LEVELS.get(str(settings.get("nights", "normal")), NIGHT_LEVELS.normal)
	return float(l.get("boss_tough", l.tough)) if is_boss(day) else float(l.get("tough2", l.tough) if day > CHAPTER_DAYS else l.tough)

func night_tough(day: int) -> float:
	return _tough(day) * mercy(day) * word_k(day)

func boss_tough() -> float:
	return minf(_tough(CHAPTER_DAYS), 1.1) * mercy(int(state.day)) * great_k(int(state.day)) * wound(int(state.day))

# The great ones do not only go by how the nights go, but by how the last of them went: what holds a crowd and what brings down one very big thing
# are not the same, and of two forts that both hold every night one can hurt a great one three times as much as the other.
# One that goes down without having hurt anybody makes the next one tougher, and one that has won makes it weaker, 5% a step
const GREAT_STEP := 0.05
const GREAT := [-8, 10]
func great_k(day: int) -> float:
	return word_k(day) * (1.0 + GREAT_STEP * clampi(int(state.get("great", 0)), GREAT[0], GREAT[1]) if str(settings.get("nights", "normal")) != "gentle" else 1.0)

# A great one that has put the light out did not get away whole. It comes back with what it has left and a quarter of what it had lost, so that
# every try is worth something and nobody is stuck at one for good (26 December 2026: a fort out of a play from New Game could do less than half of what the Puppeteer
# took, and a night that has been lost only came back 8% weaker). Not in the Long Watch
const HEALS := 0.25
func wound(day: int) -> float:
	return float((state.get("tries", {}) as Dictionary).get("w", 1.0)) if losses(day) > 0 else 1.0

# Word gets about. No list of nights can be right for everybody by day 80: one player has thirty-two tuned masterworks with ten sets of
# fittings on them, and another has half of that, and it takes nights almost twice as tough to trouble the first as the second (--test-lab, TL_FITS, TL_TUNE).
# So a night that cost next to nothing makes the ones after it tougher, a step at a time, and as soon as they hurt it goes back again.
# It begins on day 4: somebody who looks round every island has a defence on every pad by day 5, and until 25 December 2026, when it began on day 12, nothing got
# past the middle of the road in the first nine nights. How far it can go grows with the days: three steps on day 4, twelve by day 10, all by day 36.
# In the first chapter more of them come as well (WORD_MANY), and it goes by how near to the door they got: somebody with a small fort never hears of it for long.
# It is written on the page before the night, and there is salvage in it. Never on Gentle; it does not grow in the Long Watch, which does so by itself.
const WORD_FROM := 4
const WORD_STEP := 0.05
const WORD_MANY := 0.06
const WORD_MOST := 20
const WORD_LOST := 5             # how many steps back when a night is lost (for a great one: only for that night)

func word(day: int) -> int:
	# (a great one that has won is let off a good deal of it the next time: for that night alone, it says nothing about the others)
	var off := WORD_LOST * losses(day) if is_boss(day) else 0
	return clampi(int(state.get("word", 0)) - off, 0, word_most(day)) if day >= WORD_FROM and str(settings.get("nights", "normal")) != "gentle" else 0

func word_most(day: int) -> int:
	return clampi(maxi(mini(3 + (day - WORD_FROM) * 3 / 2, 12), 2 + day / 2), 3, WORD_MOST)

# (three quarters of it for the great ones: when one of them gets to the door, every blow is a quarter of the Light. More for the first of
# them: whoever is doing well on day 20 has five masterworks to meet it with, and it fell over ten metres from the door)
func word_k(day: int) -> float:
	return 1.0 + WORD_STEP * word(day) * (1.0 if not is_boss(day) else (1.4 if day <= CHAPTER_DAYS else 0.75))

# so many times as many of them, in the first chapter (the crowd on the boss's night shields the boss: no more of those)
func word_many(day: int) -> float:
	return 1.0 + WORD_MANY * word(day) if day <= CHAPTER_DAYS and not is_boss(day) else 1.0

func word_says(day: int) -> String:
	return ("more of them, " if word_many(day) > 1.0 else "") + "%d%% tougher" % roundi(((great_k(day) if is_boss(day) else word_k(day)) - 1.0) * 100.0)

# is there anything to say about it on the page before the night?
func word_out(day: int) -> bool:
	return word(day) > 0 if not is_boss(day) else great_k(day) > 1.02 and wound(day) == 1.0

# a night has been won, cost so much Light, and nothing came nearer to the door than so many metres
func heard(day: int, lost: int, near: float) -> void:
	if day < WORD_FROM - 1 or is_calm(day):
		return
	var part := float(lost) / maxf(1.0, float(light_full()))
	var now := int(state.word)
	# (the further it has gone, the slower it goes further)
	var step := (3 if now < 6 else (2 if now < 12 else 1)) if part <= 0.03 else (1 if part <= 0.10 else (0 if part <= 0.25 else (-2 if part <= 0.50 else -4)))
	if day <= CHAPTER_DAYS:
		step = mini(step, 3 if near > 14.0 else (2 if near > 7.0 else (1 if near > 2.5 else 0)))
	if is_boss(day) and day <= LAST_DAY:
		var on := (3 if part <= 0.03 else (2 if part <= 0.10 else (1 if part <= 0.30 else (0 if part <= 0.60 else -1)))) if losses(day) == 0 else -2 * losses(day)
		state.great = clampi(int(state.get("great", 0)) + on, GREAT[0], GREAT[1])
	# a night with one of the great ones in it says little about the others
	if day > LAST_DAY or is_boss(day) or str(settings.get("nights", "normal")) == "gentle":
		step = mini(step, 0)
	state.word = clampi(now + step, 0, word_most(day + 1))

# With twenty-six defences there are forts a night has no answer to, and nights a fort has none to. So a night that has been lost
# comes back a little weaker every time, down to a point. Not in the Long Watch: that is there to be lost in the end
const MERCY := 0.08
const MERCY_FIERCE := 0.05
const MERCY_MOST := 5
func losses(day: int) -> int:
	var t: Dictionary = state.get("tries", {})
	return int(t.get("n", 0)) if int(t.get("day", 0)) == day and day <= LAST_DAY else 0

func mercy(day: int) -> float:
	return 1.0 - (MERCY_FIERCE if str(settings.get("nights", "normal")) == "fierce" else MERCY) * mini(losses(day), MERCY_MOST)

# written into the save points of that morning, so it is remembered whichever way somebody comes back to it (left: how much of the great one there was
# still to do, from 1, not touched, to 0)
func note_loss(day: int, left := 1.0) -> void:
	var t := {"day": day, "n": losses(day) + 1, "w": maxf(0.2, wound(day) * (1.0 - (1.0 - HEALS) * (1.0 - left)))}
	state.tries = t
	if not is_boss(day):
		state.word = maxi(0, int(state.word) - WORD_LOST)
	for pre in ["dawn", "chapter"]:
		var file := SAVE_DIR + "%s_%03d.json" % [pre, day]
		if not FileAccess.file_exists(file):
			continue
		var data = JSON.parse_string(FileAccess.get_file_as_string(file))
		if typeof(data) != TYPE_DICTIONARY:
			continue
		data.tries = t
		data.word = state.word
		var f := FileAccess.open(file, FileAccess.WRITE)
		if f:
			f.store_string(JSON.stringify(data))
			f.close()

# The models are in three files of their own beside the exe, and the paintings and drawings in a fourth: GitHub takes no file over 100 MB.
const PACKS := ["Tidelight_models.pck", "Tidelight_islands.pck", "Tidelight_shores.pck", "Tidelight_pictures.pck"]
var packs_missing: Array = []
func _init() -> void:
	for f: String in PACKS:
		var at := OS.get_executable_path().get_base_dir() + "/" + f
		if not FileAccess.file_exists(at) or not ProjectSettings.load_resource_pack(at):
			packs_missing.append(f)
	# run from the project itself, all of it is simply there (one thing out of each of them)
	if ["models/island.scn", "models/lvl_yard.scn", "art/scenes/island_sunset.jpg"].all(func(f): return FileAccess.file_exists("res://" + f)):
		packs_missing = []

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
		"harbour": [], "lenses": 0, "flower": "", "dived": false, "ally": false, "gifts": {}, "dares": 0, "paint": {"own": []}, "feats": {}, "did": {}, "word": 0, "great": 0,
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
	return (2 if bool(state.get("hut", false)) else 1) + (1 if Places.kit("third") else 0)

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
	return 3 + (1 if has_pet("heron") else 0) + (2 if moored("tackleshop") else 0) + Catch.casts() + (Weather.CAST if Weather.today() == "rain" else 0)

func zone_open(z: int) -> bool:
	return z in state.get("zones", [])

func is_calm(day: int) -> bool:
	return day % 14 == 7

func is_spring(day: int) -> bool:
	return day % 14 == 0

# the last night of every chapter, and from day 81 every fourth night as well
func is_boss(day: int) -> bool:
	return chapter_ends(day) or (day > 4 * CHAPTER_DAYS and day % 4 == 0)

func chapter_ends(day: int) -> bool:
	return day % CHAPTER_DAYS == 0 and day <= LAST_DAY

# one of the buildings that stand in the water round the island
func moored(id: String) -> bool:
	return id in state.get("harbour", [])

func chapter(day: int) -> int:
	return mini(1 + (day - 1) / CHAPTER_DAYS, LAST_DAY / CHAPTER_DAYS)

func tower_unlocked(kind: String) -> bool:
	return state.day >= TOWERS[kind].unlock

# what raising a defence to a level costs, with the Golden Pear on the shelf
func raise_cost(kind: String, level: int) -> int:
	var c := int(TOWERS[kind].cost[level])
	return int(round(c * (1.0 if not has_relic("goldpear") else (0.88 if woken("goldpear") else 0.94)) * Folk.price_k()))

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
		return "The Long Watch, Day %d" % s.day if int(s.day) > LAST_DAY else "Chapter %d, Day %d" % [chapter(int(s.day)), s.day]
	return "Dawn, Day %d" % s.day

# how much Light there is each morning
func light_full() -> int:
	return 20 + (2 if has_pet("hermit") else 0) + [0, 0, 10, 20, 30][clampi(int(state.lighthouse), 1, 4)] + Trader.light_max() + Happening.osk_light() + (0 if not has_relic("keystone") else (10 if woken("keystone") else 5)) + 6 * LongWatch.have("light") + Folk.light() + Catch.light()

const HP_LATE := 0.10
const LENS_K := 0.08             # what each grinding at the Lens Works adds to everything that burns

# How much tougher the nights have been made since the later defences came (measured with --test-lab: a fort with some of
# everything in it holds about this much more than one of the first nine kinds, a little less so that nobody has to have them all)
const KIT := [[1, 1.0], [6, 1.0], [12, 1.18], [19, 1.24], [20, 1.10], [21, 1.26], [30, 1.36], [35, 1.24], [40, 1.22], [43, 1.10], [60, 1.10], [80, 1.20], [100, 1.25], [110, 1.35], [120, 1.45]]
func kit_k(day: int) -> float:
	for i in range(1, KIT.size()):
		if day <= int(KIT[i][0]):
			return lerpf(KIT[i - 1][1], KIT[i][1], float(maxi(day, 1) - int(KIT[i - 1][0])) / float(int(KIT[i][0]) - int(KIT[i - 1][0])))
	return float(KIT[-1][1])

# (a boss is one creature: a crowd of defences for crowds is no use against it, so it has only grown half as much)
func boss_kit(day: int) -> float:
	return 1.0 + (kit_k(day) - 1.0) * 0.5

func hp_scale(day: int) -> float:
	# steep through chapter 1, gentler just after it because the new creatures are tougher to begin with, then steeper
	# again as every defence becomes a masterwork
	# from chapter 3 it goes up by the same amount each day: by then there are many more of them as well
	var later := float(clampi(day - 20, 0, 20))
	if day > LAST_DAY:
		return hp_scale(LAST_DAY) * LongWatch.tough(day)
	var late := 1.15 if day > 4 * CHAPTER_DAYS else 1.0      # chapters 5 and 6: by now every defence has been tuned as well
	return late * kit_k(day) * (HP_LATE * float(maxi(day - 40, 0)) + 1.0 + 0.12 * float(mini(day, 20) - 1) + 0.06 * later + 0.006 * later * later)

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
	for k in ["day", "brass", "glass", "charts", "light", "light_max", "lighthouse", "kills", "nights_won", "casts", "lenses", "dares", "word", "great"]:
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
	# the end of a chapter used to be the end of the game: its last save goes on into the next now, or into the Long Watch
	if bool(data.get("chapter_done", false)):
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
