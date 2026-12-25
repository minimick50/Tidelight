"""What grows on an island after it has been built: trees along the backs of the cliffs and on the rocks out in the water,
where nobody can walk, and drifts of flowers on the green ground. It goes into data/flora/lvl_<isle>_wild.bin, beside the plants
that came with the island. Run it again after building one (tools/mki.sh does).
  python wild.py -- reef gulls ...      or: all        needs build/glb/lvl_<isle>.glb and shots/pl_<isle>_walk.png (levelcheck -- --places)
  island is home: there the trees keep clear of the roads, the ways the creatures come, and the places for defences"""
import sys, os, json, math, random, struct, zlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TREES = {"pl_pine_a": 3.9, "pl_pine_b": 3.1, "pl_oak_a": 3.0, "pl_palm_a": 4.2, "pl_palm_b": 3.2, "pl_bare_a": 2.9}
TILT = 1.05             # how steeply the camera looks down (rise over run): a tree hides what is behind it for its height divided by this

# isle: the trees (repeated = more often), how far apart, how much of the rock they stand on (0..1), and which way the wind has bent them
WILD = {
	"island": (("pl_pine_a", "pl_pine_a", "pl_pine_b"), 2.5, 0.62, 0.15),
	"reef": (("pl_palm_a", "pl_palm_a", "pl_palm_b", "pl_oak_a"), 2.7, 0.60, None),
	"wreck": (("pl_bare_a", "pl_bare_a", "pl_pine_b"), 2.6, 0.55, 0.3),
	"gulls": (("pl_pine_b", "pl_bare_a", "pl_pine_b"), 3.2, 0.30, 0.2),
	"garden": (("pl_oak_a", "pl_oak_a", "pl_pine_a", "pl_pine_b"), 2.7, 0.70, None),
	"drowned": (("pl_bare_a",), 2.3, 0.60, 0.4),
	"heron": (("pl_pine_a", "pl_pine_a", "pl_pine_b"), 2.9, 0.60, 0.1),
	"cove": (("pl_bare_a", "pl_bare_a", "pl_pine_b"), 2.6, 0.60, 0.3),
	"kites": (("pl_pine_a", "pl_pine_a", "pl_bare_a"), 3.2, 0.45, 0.0),
	"stormhead": (("pl_bare_a", "pl_pine_a", "pl_bare_a"), 2.7, 0.50, 0.0),
	"stair": (("pl_pine_b", "pl_pine_a", "pl_oak_a"), 2.8, 0.60, None),
	"winter": (("pl_pine_b", "pl_pine_a", "pl_bare_a", "pl_pine_b"), 2.6, 0.70, 0.5),
	"theatre": (("pl_oak_a", "pl_pine_b", "pl_oak_a"), 2.7, 0.70, None),
	"bones": (("pl_palm_b", "pl_oak_a", "pl_pine_b"), 3.0, 0.50, None),
	"pear": (("pl_oak_a", "pl_oak_a", "pl_pine_b"), 2.8, 0.60, None),
	"moonwell": (("pl_pine_b", "pl_pine_a", "pl_bare_a"), 2.8, 0.55, None),
	"abbey": (("pl_oak_a", "pl_oak_a", "pl_pine_b", "pl_pine_a"), 2.6, 0.75, None),
	"yard": (("pl_oak_a", "pl_pine_b", "pl_bare_a"), 2.8, 0.55, None),
	"mangrove": ((), 9.0, 0.0, None),
}

# isle: the things standing on its rocks (landmarks.py), the first one where it is seen best
THINGS = {
	"island": ("lm_beacon", "lm_boat", "lm_stone", "lm_mast"),
	"reef": ("lm_beacon", "lm_boat"), "wreck": ("lm_mast", "lm_boat", "lm_shelter"), "gulls": ("lm_boat", "lm_stone"), "garden": ("lm_gate", "lm_stone", "lm_gate"),
	"drowned": ("lm_mast", "lm_beacon", "lm_boat"), "heron": ("lm_shelter", "lm_boat", "lm_stone"), "cove": ("lm_mast", "lm_shelter", "lm_boat"), "kites": ("lm_shelter", "lm_stone"),
	"stormhead": ("lm_beacon", "lm_mast", "lm_boat"), "stair": ("lm_beacon", "lm_gate"), "winter": ("lm_snowman", "lm_beacon", "lm_shelter"), "theatre": ("lm_gate", "lm_stone"),
	"bones": ("lm_stone", "lm_boat"), "pear": ("lm_stone", "lm_shelter"), "moonwell": ("lm_beacon", "lm_stone"), "abbey": ("lm_gate", "lm_stone", "lm_shelter"), "yard": ("lm_mast", "lm_boat"),
}

# isle: its flowers, and how many drifts of them
DRIFTS = {
	"reef": (("pl_flower_y", "pl_flower_w", "pl_flower_p"), 5), "wreck": (("pl_flower_w",), 3), "gulls": (("pl_flower_w", "pl_flower_y"), 7), "garden": (("pl_flower_p", "pl_flower_b"), 5),
	"heron": (("pl_flower_b", "pl_flower_w"), 8), "kites": (("pl_flower_w", "pl_flower_b"), 9), "stormhead": (("pl_flower_w",), 5), "stair": (("pl_flower_b", "pl_flower_w"), 8),
	"theatre": (("pl_flower_p", "pl_flower_w"), 10), "bones": (("pl_flower_p", "pl_flower_y"), 9), "pear": (("pl_flower_w", "pl_flower_b"), 9), "moonwell": (("pl_flower_b", "pl_flower_b", "pl_flower_w"), 9),
	"abbey": (("pl_flower_b", "pl_flower_p"), 9), "yard": (("pl_flower_y", "pl_flower_w"), 9),
}


def write(path, items):
	items = {k: v for k, v in items.items() if len(v)}
	h = json.dumps({k: len(items[k]) for k in sorted(items)}).encode()
	raw = struct.pack("<I", len(h)) + h + b"".join(np.asarray(items[k], np.float32).tobytes() for k in sorted(items))
	with open(path, "wb") as f:
		f.write(struct.pack("<I", len(raw)) + zlib.compress(raw, 9))


def name_of(lid):
	return lid if lid == "island" else "lvl_" + lid


def home():
	"""the home island in the shape of the others: its land, and where nothing may stand or be hidden"""
	D = json.load(open(os.path.join(HERE, "world.json")))
	L = dict(D["land"], pieces=[], palette="home", keep=D["keep"])
	free = np.zeros((L["nz"], L["nx"]), bool)
	Z, X = np.mgrid[0:L["nz"], 0:L["nx"]] * L["step"]
	round_ = lambda x, z, r: np.hypot(X + L["ox"] - x, Z + L["oz"] - z) < r
	for way in list(D["lanes"].values()) + [q["pts"] if isinstance(q, dict) else q for q in D["roads"]]:
		for p in way:
			free |= round_(p[0], p[2], 1.5)
	for p in D["pads"]:
		free |= round_(p[0], p[2], 4.0 if p[4] else 2.1)
	for x, z, r in D["keep"]:
		free |= round_(x, z, r + 0.8)
	free |= round_(-0.2, -1.2, 6.4)
	return L, free


def solid(lid):
	"""everything that stands on the island, as one thing to drop a line on"""
	bpy.ops.wm.read_factory_settings(use_empty=True)
	bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "build", "glb", "%s.glb" % name_of(lid)))
	land, rest = [[], []], [[], []]
	for o in bpy.data.objects:
		if o.type != "MESH" or o.name.startswith(("water", "sea", "fall")):
			continue
		v = np.empty(len(o.data.vertices) * 3, np.float32)
		o.data.vertices.foreach_get("co", v)
		M = np.array(o.matrix_world)
		v = (v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]).tolist()
		earth = [m.name.startswith("land_") for m in o.data.materials]
		for to, want in ((land, True), (rest, False)):
			n = len(to[0])
			f = [[n + i for i in p.vertices] for p in o.data.polygons if earth[p.material_index] == want]
			if f:
				to[0] += v
				to[1] += f
	return BVHTree.FromPolygons(*land), (BVHTree.FromPolygons(*rest) if rest[1] else None)


def walk(lid, L):
	"""where she can stand, at low tide or at high"""
	img = bpy.data.images.load(os.path.join(ROOT, "shots", "pl_%s_walk.png" % lid))
	w, h = img.size
	a = np.empty(w * h * 4, np.float32)
	img.pixels.foreach_get(a)
	a = (a.reshape(h, w, 4)[::-1][2::4, 2::4, :3] * 255).round().astype(int)
	never = [(12, 30, 51), (38, 76, 102), (89, 84, 71), (153, 51, 51)]
	out = np.ones(a.shape[:2], bool)
	for c in never:
		out &= np.abs(a - np.array(c)).sum(2) > 8
	return out


def grow(lid):
	t0 = time.time()
	kinds, apart, much, wind = WILD[lid]
	if lid == "island":
		L, free = home()
	else:
		L = json.load(open(os.path.join(HERE, "levels.json")))[lid]
		free = walk(lid, L)
	ox, oz, st = L["ox"], L["oz"], L["step"]
	low = 1.0 if lid == "island" else 1.5
	nz, nx = free.shape
	land, rest = solid(lid)
	rng = random.Random(lid + "wild")
	drop = lambda tree, x, z: tree.ray_cast(Vector((x, -z, 40.0)), Vector((0, 0, -1)), 60.0) if tree else (None,) * 4
	spots = [tuple(q) for q in np.argwhere(free)[::7]]
	made = {}
	seed = rng.uniform(0, 90)

	def put(kind, x, y, z, s):
		yaw = rng.uniform(0, math.tau) if wind is None else wind + rng.uniform(-0.5, 0.5)
		v, w = rng.uniform(0.86, 1.12), rng.uniform(-0.05, 0.05)
		made.setdefault(kind, []).append((x, y - 0.02, z, yaw, s, rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), v + w, v, v - w))

	def hidden(x, z, top, wide):
		"""would something this tall stand where she walks, or in front of it?"""
		j0, j1 = int((z - (top - 0.8) / TILT - oz) / st), int(math.ceil((z + 1.6 - oz) / st))
		i0, i1 = int((x - wide - ox) / st), int(math.ceil((x + wide - ox) / st))
		return free[max(0, j0):max(0, j1) + 1, max(0, i0):max(0, i1) + 1].any()

	def drifts():
		"""flowers of one or two kinds growing thickly together, thinning out towards the edge, with longer grass among them"""
		if lid not in DRIFTS:
			return
		done, want = [], DRIFTS[lid][1]
		for _ in range(4000):
			if len(done) >= want:
				break
			x, z = rng.uniform(ox + 2, ox + (L["nx"] - 1) * st - 2), rng.uniform(oz + 2, oz + (L["nz"] - 1) * st - 2)
			R = rng.uniform(1.1, 2.0)
			if not lawn(x, z) or sum(lawn(x + math.cos(k * 0.79) * R * 0.8, z + math.sin(k * 0.79) * R * 0.8) for k in range(8)) < 6 or any(math.hypot(x - q[0], z - q[1]) < 5.5 for q in done):
				continue
			done.append((x, z))
			first, second = rng.choice(DRIFTS[lid][0]), rng.choice(DRIFTS[lid][0])
			near = []
			for _k in range(int(26 * R * R)):
				r, a = R * math.sqrt(rng.random()) * rng.uniform(0.6, 1.25), rng.uniform(0, math.tau)
				px, pz = x + math.cos(a) * r * 1.25, z + math.sin(a) * r * 0.85
				if any(math.hypot(px - q[0], pz - q[1]) < 0.26 for q in near) or not lawn(px, pz):
					continue
				near.append((px, pz))
				kind = "pl_grass_b" if rng.random() < 0.20 else first if rng.random() < 0.8 else second
				put(kind, px, drop(land, px, pz)[0].z, pz, rng.uniform(0.70, 1.15) * (1.15 - 0.3 * r / R))

	def shore():
		"""what lies on the sand: dried weed along the line of the high tide, clumps of long grass above it, shells and stones here and there"""
		def sand(x, z):
			a = drop(land, x, z)
			if a[0] is None or not 0.46 < a[0].z < 0.95 or a[1].z < 0.90 or any(math.hypot(x - q[0], z - q[1]) < q[2] for q in clear):
				return None
			b = drop(rest, x, z)
			return a[0].z if b[0] is None or b[0].z < a[0].z + 0.02 else None
		lies = []
		room = lambda x, z, r: all(math.hypot(x - q[0], z - q[1]) > r + q[2] for q in lies)
		for _ in range(9000):
			x, z = rng.uniform(ox + 1, ox + (L["nx"] - 1) * st - 1), rng.uniform(oz + 1, oz + (L["nz"] - 1) * st - 1)
			y = sand(x, z)
			if y is None:
				continue
			if y < 0.60 and room(x, z, 0.95):
				# along the shore, which is across the slope
				up = [(sand(x + math.cos(k * 0.39) * 0.6, z + math.sin(k * 0.39) * 0.6) or 0.0, k * 0.39) for k in range(16)]
				yaw = -max(up)[1] + math.pi / 2
				made.setdefault("lm_wrack", []).append((x, y - 0.012, z, yaw + rng.uniform(-0.12, 0.12) + math.pi * rng.randrange(2), rng.uniform(0.75, 1.1), 0.0, 0.0, 1.0, 1.0, 1.0))
				lies.append((x, z, 0.95))
			elif y > 0.62 and lid != "winter" and rng.random() < 0.20 and room(x, z, 1.5):
				lies.append((x, z, 0.8))
				for _k in range(rng.randint(4, 9)):
					px, pz = x + rng.gauss(0, 0.52), z + rng.gauss(0, 0.40)
					q = sand(px, pz)
					if q is not None:
						put(rng.choice(("pl_dune_a", "pl_dune_a", "pl_dune_b")), px, q, pz, rng.uniform(0.60, 1.10))
			elif rng.random() < 0.16 and room(x, z, 1.1):
				lies.append((x, z, 0.5))
				made.setdefault(rng.choice(("lm_pebbles", "lm_shells")), []).append((x, y - 0.006, z, rng.uniform(0, math.tau), rng.uniform(0.85, 1.25), 0.0, 0.0, 1.0, 1.0, 1.0))

	def lawn(x, z):
		a = drop(land, x, z)
		if a[0] is None or a[0].z < 0.95 or a[1].z < 0.90 or any(math.hypot(x - q[0], z - q[1]) < q[2] for q in clear):
			return False
		b = drop(rest, x, z)
		return b[0] is None or b[0].z < a[0].z + 0.02

	clear = [(q[0], q[1], (q[2] if len(q) > 2 else 0.0) + 0.55) for q in L["keep"]]
	# the trees that have a place of their own on the island: she walks round these
	stood = []
	for k, p in enumerate(p for p in L["pieces"] if p["k"] == "tree"):
		x, _, z = p["p"]
		stood.append((x, z, 2.0))
		if L["palette"] in ("ruin", "misty", "north"):
			leafy = [t for t in kinds if t != "pl_bare_a"]
			put(leafy[k % len(leafy)], x, drop(land, x, z)[0].z, z, p["s"] * 1.12)
	things = []
	for kind in THINGS.get(lid, ()):
		best, where = 0.0, None
		for _ in range(1500):
			x, z = rng.uniform(ox + 2, ox + (nx - 1) * st - 2), rng.uniform(oz + 2, oz + (nz - 1) * st - 2)
			a = drop(land, x, z)
			if a[0] is None or a[0].z < low or a[1].z < 0.85 or hidden(x, z, a[0].z + 2.6, 1.8):
				continue
			round_ = [drop(land, x + math.cos(k * 0.79) * r, z + math.sin(k * 0.79) * r)[0] for k in range(8) for r in (0.7, 1.35)]
			if any(q is None or abs(q.z - a[0].z) > (0.30 if i % 2 == 0 else 0.55) for i, q in enumerate(round_)) or any(math.hypot(x - q[0], z - q[1]) < 9 for q in things) or any(math.hypot(x - q[0], z - q[1]) < 3 for q in stood):
				continue
			if any((lambda q: q[0] is not None and q[0].z > a[0].z + 0.25)(drop(rest, x + math.cos(k * 0.79) * 1.3, z + math.sin(k * 0.79) * 1.3)) for k in range(8)):
				continue
			far = min(math.hypot(ox + i * st - x, oz + j * st - z) for j, i in spots)
			# not too far off, and not on top of a high cliff, where the camera seldom looks
			good = 1.0 / (1.0 + abs(far - 6.0) * 0.6 + max(0.0, a[0].z - 4.2) * 1.5) + 0.02 * rng.random()
			if good > best:
				best, where = good, (x, a[0].z, z)
		if where:
			things.append((where[0], where[2]))
			made.setdefault(kind, []).append((where[0], where[1] - 0.04, where[2], rng.uniform(-0.6, 0.6), rng.uniform(0.95, 1.1), 0.0, 0.0, 1.0, 1.0, 1.0))
	for _ in range(26000 if kinds else 0):
		x, z = rng.uniform(ox + 0.5, ox + (nx - 1) * st - 0.5), rng.uniform(oz + 0.5, oz + (nz - 1) * st - 0.5)
		a = drop(land, x, z)
		if a[0] is None or a[0].z < low or a[1].z < 0.70:
			continue
		y = a[0].z
		b = drop(rest, x, z)
		if b[0] is not None and b[0].z > y + 0.1:
			continue
		if any((x - q[0]) ** 2 + (z - q[1]) ** 2 < (apart * 0.5 + q[2] * 0.5) ** 2 for q in stood):
			continue
		if any(math.hypot(x - q[0], z - q[1]) < 2.7 or (abs(x - q[0]) < 2.0 and 0 < z - q[1] < 5.0) for q in things):
			continue
		# in groups, with open ground between them
		if noise.noise(Vector((x * 0.21 + seed, z * 0.21, 3.0))) * 0.5 + 0.5 > 0.18 + much * 0.75:
			continue
		around = [drop(land, x + math.cos(k * 1.05) * 0.42, z + math.sin(k * 1.05) * 0.42)[0] for k in range(6)]
		if any(q is None or abs(q.z - y) > 0.55 for q in around):
			continue
		kind = rng.choice(kinds)
		s = rng.uniform(0.62, 0.95) if lid == "island" else rng.uniform(0.82, 1.22)
		tall = TREES[kind] * s
		if rest and any((lambda q: q[0] is not None and q[0].z > y + 0.3)(drop(rest, x + math.cos(k * 1.05) * 1.1, z + math.sin(k * 1.05) * 1.1)) for k in range(6)):
			continue
		if hidden(x, z, y + tall, 1.7):
			continue
		put(kind, x, min([y] + [q.z for q in around]), z, s)
		stood.append((x, z, apart * s))
	drifts()
	if lid != "island":
		shore()
	write(os.path.join(ROOT, "data", "flora", name_of(lid) + "_wild.bin"), made)
	print("WILD", lid, {k[3:]: len(v) for k, v in made.items()}, "%.0fs" % (time.time() - t0))


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for lid in WILD:
		if "all" in which or lid in which:
			grow(lid)
