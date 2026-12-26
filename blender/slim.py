# slim.py model ...   (or: all)      run after a model comes out of Blender; tools/finish.sh does it
# Makes a model cheaper to store and to draw without changing how it looks:
#   1. drops the faces nothing can ever see. The game's camera never turns (it looks north, 46 degrees down), and the sun and moon
#      keep to fixed paths, so on things that never turn a face is kept only if one of them can reach it. Things that do turn lose
#      only what is buried inside them.
#   2. joins the pieces of each part into one, with a number on every point that says which material it is (data/palette.json).
#      One piece is one thing to draw, where there used to be up to forty.
#   3. cuts an island into squares, so that what is off the screen is not drawn.
#   4. makes simpler versions of every piece for when it is far away. Each says how far (metres) its surface may be from the real one,
#      and the game uses it only where that is less than about a pixel (Gfx.LEVELS, "lod"). tools/bake.gd reads them at import.
# It works on the files the other scripts leave in build/glb.
import fcntl, hashlib, json, os, re, struct, sys, tempfile, time
import numpy as np
import embreex.rtcore_scene as rs
import meshopt
from embreex.mesh_construction import TriangleMesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "glb")
PALETTE = os.path.join(ROOT, "data", "palette.json")
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
CELL = 12.0

# things that stand still, and how far they are turned
FIXED = {"north_gate": 0, "north_pillars": 0, "north_crystals": 0, "island": 0, "road_road": 0, "road_west": 0, "road_gale": 0, "road_north": 0, "plaza": 0, "west_platform": 0, "dock": 0, "pad": 0, "pad_platform": 0, "lighthouse_1": 0,
	"lighthouse_2": 0, "lighthouse_3": 0, "lighthouse_4": 0, "cottage": 0, "workshop": 10, "lamppost": 0, "lamppost_wood": 0, "bollard": 0, "carto_hut": -24, "station": 0, "tidepool": 0,
	"goldtree": 0, "stones": 0, "bench": 0}
SOFT = ("leaf", "petal", "fall", "still")                          # these hide nothing and are never cut; nor do flames


def own_shader(n):
	return n.startswith(SOFT) or n.startswith("land_") or n in ("fire", "fire_core")


def read(path):
	d = open(path, "rb").read()
	k = struct.unpack("<I", d[12:16])[0]
	j = json.loads(d[20:20 + k])
	b = d[20 + k + 8:]

	def acc(i):
		a = j["accessors"][i]
		v = j["bufferViews"][a["bufferView"]]
		n, t = NC[a["type"]], CT[a["componentType"]]
		x = np.frombuffer(b, t, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0))
		if a.get("normalized"):
			x = x.astype(np.float32) / np.iinfo(t).max
		return x.reshape(-1, n) if n > 1 else x
	return j, acc


class Writer:
	def __init__(self, j):
		self.j = j
		self.buf = bytearray()
		j["bufferViews"] = []
		self.acc = []

	def add(self, x, target=None, normalized=False):
		while len(self.buf) % 4:
			self.buf.append(0)
		v = {"buffer": 0, "byteOffset": len(self.buf), "byteLength": x.nbytes}
		if target:
			v["target"] = target
		self.j["bufferViews"].append(v)
		self.buf += x.tobytes()
		n = 1 if x.ndim == 1 else x.shape[1]
		a = {"bufferView": len(self.j["bufferViews"]) - 1, "componentType": {np.dtype(v2): k for k, v2 in CT.items()}[x.dtype], "count": len(x),
			"type": {v2: k for k, v2 in NC.items()}[n]}
		if normalized:
			a["normalized"] = True
		if x.dtype == np.float32:
			a["min"] = np.atleast_1d(x.min(0)).tolist()
			a["max"] = np.atleast_1d(x.max(0)).tolist()
		self.acc.append(a)
		return len(self.acc) - 1

	def save(self, path):
		while len(self.buf) % 4:
			self.buf.append(0)
		self.j["accessors"] = self.acc
		self.j["buffers"] = [{"byteLength": len(self.buf)}]
		js = json.dumps(self.j, separators=(",", ":")).encode()
		js += b" " * (-len(js) % 4)
		open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(self.buf)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(self.buf), 0x004E4942) + bytes(self.buf))


# ---------- what can be seen ----------
def rot(ax, deg):
	a = np.radians(deg)
	c, s = np.cos(a), np.sin(a)
	return np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) if ax == "x" else np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def directions(turned):
	if turned is None:
		# seen from all round, from a little below its own level to straight above
		out = [[0, 1, 0]]
		for e, n in ((-14, 14), (4, 14), (22, 14), (40, 12), (58, 8), (76, 4)):
			for i in range(n):
				a = 2 * np.pi * (i + e * 0.013) / n
				out.append([np.cos(np.radians(e)) * np.sin(a), np.sin(np.radians(e)), np.cos(np.radians(e)) * np.cos(a)])
		return np.array(out)
	out = []
	t = np.tan(np.radians(17.5))
	for x in np.linspace(-t * 3.6, t * 3.6, 11):          # as wide as the widest screens (32:9)
		for y in np.linspace(-t, t, 5):
			d = rot("x", -46) @ np.array([x, y, -1.0])
			out.append(-d / np.linalg.norm(d))
	for k in np.linspace(0, 1, 5):                       # the sun from noon to dusk, then the moon (World.sky_light)
		out.append(rot("y", -35 + 40 * k) @ rot("x", -48 + 24 * k) @ np.array([0, 0, 1.0]))
	out.append(rot("y", 150) @ rot("x", -55) @ np.array([0, 0, 1.0]))
	return np.array(out) @ rot("y", -turned).T


def under():
	# a lid is seen from below too, once it is open
	return np.array([[np.cos(np.radians(e)) * np.sin(a), np.sin(np.radians(e)), np.cos(np.radians(e)) * np.cos(a)] for e, n in ((-90, 1), (-66, 6), (-42, 9), (-24, 11)) for a in [2 * np.pi * i / n for i in range(n)]])


def ring(tri, vis, whole=False):
	# the faces beside the seen ones: sharing an edge with one, or (whole) just a corner
	_u, pid = np.unique(np.round(tri.reshape(-1, 3) * 2000).astype(np.int64), axis=0, return_inverse=True)
	t = pid.reshape(-1, 3)
	n = int(pid.max()) + 1
	if whole:
		hit = np.zeros(n, bool)
		hit[t[vis].ravel()] = True
		return hit[t].any(1)
	e = [np.minimum(t[:, a], t[:, b]) * n + np.maximum(t[:, a], t[:, b]) for a, b in ((0, 1), (1, 2), (2, 0))]
	s = np.unique(np.concatenate([x[vis] for x in e]))
	return np.isin(e[0], s) | np.isin(e[1], s) | np.isin(e[2], s)


def look(tri, n, mine, pts, scene, dirs, vis, eps):
	a, b, c = tri[mine, 0], tri[mine, 1], tri[mine, 2]
	nm = n[mine]
	face = nm @ dirs.T > 0.0
	for u, v in pts:
		p = (a * (1 - u - v) + b * u + c * v + nm * eps).astype(np.float32)
		for k in range(len(dirs)):
			q = np.nonzero(~vis[mine] & face[:, k])[0]
			if len(q):
				d = dirs[k].astype(np.float32)
				h = scene.run(p[q] + d * eps, np.repeat(d[None], len(q), 0), query="INTERSECT")
				vis[mine[q[h < 0]]] = True


def seen(tri, scene, dirs):
	# first seven points on every face; then, round the edge of what was seen, points about 9 cm apart until nothing new turns up
	n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
	n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
	vis = np.zeros(len(tri), bool)
	eps = max(1e-4, min(8e-4, float(np.ptp(tri.reshape(-1, 3), axis=0).max()) * 2e-4))
	seven = [(1 / 3, 1 / 3), (0.05, 0.05), (0.9, 0.05), (0.05, 0.9), (0.48, 0.04), (0.04, 0.48), (0.48, 0.48)]
	look(tri, n, np.arange(len(tri)), seven, scene, dirs, vis, eps)
	size = np.sqrt(np.max(np.stack([((tri[:, a] - tri[:, b]) ** 2).sum(1) for a, b in ((0, 1), (1, 2), (2, 0))]), axis=0))
	grid = np.clip(np.ceil(size / 0.09).astype(int), 1, 7)
	tried = vis.copy()
	for _turn in range(3):
		near = ring(tri, vis, True) & ~tried
		if not near.any():
			break
		tried |= near
		for g in np.unique(grid[near]):
			if g > 1:
				w = [((i + 1 / 3) / g, (k + 1 / 3) / g) for i in range(g) for k in range(g - i)]
				look(tri, n, np.nonzero(near & (grid == g))[0], w, scene, dirs, vis, eps)
	return vis


def sweep(tri, scene, dirs, step):
	# the other way round: look at the whole thing from each direction, a ray every few centimetres, and note what is hit.
	# This finds the slivers that show through gaps, which points on the faces can miss
	vis = np.zeros(len(tri), bool)
	p = tri.reshape(-1, 3)
	mid, far = (p.min(0) + p.max(0)) / 2, float(np.linalg.norm(np.ptp(p, axis=0))) + 1.0
	p = p[np.unique(np.linspace(0, len(p) - 1, 200000).astype(int))] - mid
	rng = np.random.default_rng(5)
	for d in dirs:
		u = np.cross(d, [0.0, 1.0, 0.0] if abs(d[1]) < 0.9 else [1.0, 0.0, 0.0])
		u /= np.linalg.norm(u)
		v = np.cross(d, u)
		pu, pv = p @ u, p @ v
		a = np.arange(pu.min(), pu.max() + step, step) + rng.random() * step
		b = np.arange(pv.min(), pv.max() + step, step) + rng.random() * step
		rows = max(1, 400000 // len(a))
		for k in range(0, len(b), rows):
			g, h = np.meshgrid(a, b[k:k + rows])
			o = (mid + d * far + g.reshape(-1, 1) * u + h.reshape(-1, 1) * v).astype(np.float32)
			hit = scene.run(o, np.repeat((-d)[None].astype(np.float32), len(o), 0), query="INTERSECT")
			vis[hit[hit >= 0]] = True
	return vis


def remembered(tri, dirs, work):
	# looking takes a minute on an island; the answer is kept for as long as the shape is the same
	d = os.path.join(ROOT, "build", "seen")
	os.makedirs(d, exist_ok=True)
	f = os.path.join(d, hashlib.md5(tri.tobytes() + dirs.tobytes()).hexdigest() + ".npy")
	if os.path.exists(f):
		return np.unpackbits(np.load(f))[:len(tri)].astype(bool)
	vis = work()
	np.save(f, np.packbits(vis))
	return vis


def scene_of(tris):
	s = rs.EmbreeScene()
	TriangleMesh(s, np.concatenate(tris).astype(np.float32))
	return s


# ---------- simpler versions ----------
FINER = {"head": 0.5}               # parts whose simpler versions stay that much closer to the real one: a face must never lose its eyes


def simpler(kind, ix, at, close=1.0, big=False):
	if kind in ("fall", "still", "fire", "fire_core") or len(ix) < 90:
		return []
	soft = kind == "leaf"
	# what must not drift as faces are dropped, and what a full step of each is worth in metres: baked shade most of all, because one
	# dark corner stretched over a wide patch of ground shows from any distance; and on what is painted by hand, the paint: a flag stays green, a face keeps its eyes
	look, worth = [at["NORMAL"], at["COLOR_0"]], [0.08] * 3 + [0.15 if kind != "all" else 0.4 if big else 1.0] * 3 + [0.15]
	if kind.startswith("land_"):
		look += [at["TEXCOORD_0"], np.minimum(at["TEXCOORD_1"], [1.0, 4.0])]
		worth += [0.30, 0.06, 0.06, 0.03]
	elif kind == "all":
		v = at["TEXCOORD_1"][:, 1] + 100.0
		look += [at["TEXCOORD_1"][:, :1], ((v - np.floor(v) - 0.05) / 0.9)[:, None], np.floor(v)[:, None]]
		worth += [0.08, 0.20, 0.02]
	look = np.concatenate(look, 1)
	out = []
	last = len(ix)
	for e in (0.012, 0.025) if soft else (0.01, 0.02, 0.04, 0.08):
		# loose parts much smaller than this are left out; but not from the simplest one, or small things would vanish
		y = meshopt.without_crumbs(ix, at["POSITION"], e * close * 0.35) if e < 0.05 else ix
		x, got = meshopt.simplify(y, at["POSITION"], look, worth, e * close)
		if len(x) < 24 or len(x) > last * 0.8:
			continue
		out.append((max(got / close, e * 0.5), meshopt.cache_order(x, len(at["POSITION"]))))
		last = len(x)
	return out


# ---------- one model ----------
def slim(name, pal):
	t0 = time.time()
	path = os.path.join(OUT, name + ".glb")
	j, acc = read(path)
	if j["asset"].get("extras", {}).get("slim"):
		return "%-18s already done" % name
	turned = 0 if name.startswith("lvl_") else FIXED.get(name)
	big = name == "island" or name.startswith("lvl_")
	dirs = directions(turned)
	# the kinds of data every mesh has
	meshes = []
	for m in j["meshes"]:
		parts = []
		for p in m["primitives"]:
			at = {k: acc(i).astype(np.float32) for k, i in p["attributes"].items()}
			parts.append([j["materials"][p["material"]], at, acc(p["indices"]).astype(np.int64).reshape(-1, 3)])
		meshes.append([m["name"], parts])
	hard = lambda mat: mat["name"].startswith("land_") or not own_shader(mat["name"])
	was = sum(len(ix) for _n, ps in meshes for _m, _a, ix in ps)
	pieces_was = sum(len(ps) for _n, ps in meshes)
	# an island stands still, so everything on it can hide everything else; the parts of other things move, so each is taken alone
	for group in [meshes] if big else [[m] for m in meshes]:
		parts = [p for _mn, ps in group for p in ps if hard(p[0])]
		if not parts:
			continue
		tri = np.concatenate([at["POSITION"][ix] for _m, at, ix in parts])
		sc = scene_of([tri])
		look_from = np.concatenate([dirs, under()]) if [mn for mn, _ps in group] == ["lid"] else dirs
		vis = remembered(tri, look_from, lambda: seen(tri, sc, look_from) | sweep(tri, sc, look_from, 0.04 if big else max(0.006, float(np.ptp(tri.reshape(-1, 3), axis=0).max()) / 500)))
		# keep the faces beside every seen one too, and whatever the model's size is measured by
		lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
		vis |= ring(tri, vis) | _first(tri, lo, hi)
		n = 0
		for part in parts:
			k = len(part[2])
			part[2] = part[2][vis[n:n + k]]
			n += k
	for m in meshes:
		m[1] = [p for p in m[1] if len(p[2])]
	now = sum(len(ix) for _n, ps in meshes for _m, _a, ix in ps)

	# join, cut and write
	anims = _anims(j, acc)
	w = Writer(j)
	mats = []

	def put(group, name, part=""):
		# one piece from several with the same material
		keys = sorted({k for at, _i in group for k in at})
		cols, ixs, n = {k: [] for k in keys}, [], 0
		for at, ix in group:
			used, inv = np.unique(ix, return_inverse=True)
			for k in keys:
				cols[k].append(at[k][used] if k in at else np.zeros((len(used), {"TEXCOORD_0": 2, "TEXCOORD_1": 2}[k]), np.float32))
			ixs.append(inv.reshape(-1) + n)
			n += len(used)
		if name not in mats:
			mats.append(name)
		at = {k: np.concatenate(cols[k]) for k in keys}
		ix = meshopt.cache_order(np.concatenate(ixs), n)
		order, n = meshopt.fetch_remap(ix, n)
		ix = order[ix]
		back = np.zeros(n, np.int64)
		back[order[order < n]] = np.nonzero(order < n)[0]
		at = {k: v[back] for k, v in at.items()}
		out = {"attributes": {}, "material": mats.index(name)}
		for k in keys:
			out["attributes"][k] = w.add(np.floor(np.clip(at[k], 0, 1) * 255 + 1e-3).astype(np.uint8), 34962, True) if k.startswith("COLOR") else w.add(at[k].astype(np.float32), 34962)
		out["indices"] = w.add(ix.astype(np.uint32), 34963)
		lods = [[round(e, 5), w.add(x.astype(np.uint32), 34963)] for e, x in simpler(name, ix, at, FINER.get(part, 1.0), big)]
		if lods:
			out["extras"] = {"lods": lods}
		return out

	def shared(mat, at):
		# which of the game's materials it gets; the painted ones carry their number in the second set of texture coordinates
		n = mat["name"]
		if n.startswith(("leaf", "petal")):
			return "leaf", at
		if own_shader(n):
			return n, at
		at = dict(at)
		uv2 = at["TEXCOORD_1"].copy() if "TEXCOORD_1" in at else np.zeros((len(at["POSITION"]), 2), np.float32)
		uv2[:, 1] = pal.number(mat) - 100 + 0.05 + 0.9 * np.clip(uv2[:, 1], 0, 1)
		at["TEXCOORD_1"] = uv2
		return "all", at

	good = []
	if big:
		# an island: everything on it stands still, so it is cut into squares that hold all their ground, stone, wood and leaves
		for n in j["nodes"]:
			assert "mesh" not in n or not {"translation", "rotation", "scale", "matrix", "children"} & set(n), "a part of %s is not where it was modelled: %s" % (name, n)
		cells = {}
		for _mn, parts in meshes:
			for mat, at, ix in parts:
				mn, at = shared(mat, at)
				c = np.floor(at["POSITION"][ix].mean(1)[:, (0, 2)] / CELL).astype(int)
				for cell in np.unique(c, axis=0):
					cells.setdefault(tuple(cell), {}).setdefault(mn, []).append((at, ix[(c == cell).all(1)]))
		# (marks with nothing to draw, where the waterfalls land, stay as they are)
		j["nodes"] = [n for n in j["nodes"] if "mesh" not in n and "children" not in n]
		for cell in sorted(cells):
			kinds = cells[cell]
			good.append({"name": "square_%d_%d" % cell, "primitives": [put(kinds[k], k) for k in sorted(kinds)]})
			j["nodes"].append({"name": "square_%d_%d" % cell, "mesh": len(good) - 1})
		j["scenes"][0]["nodes"] = list(range(len(j["nodes"])))
	else:
		keep = {}
		for mi, (mn, parts) in enumerate(meshes):
			kinds = {}
			for mat, at, ix in parts:
				k, at = shared(mat, at)
				kinds.setdefault(k, []).append((at, ix))
			if kinds:
				keep[mi] = len(good)
				good.append({"name": mn, "primitives": [put(kinds[k], k, mn) for k in sorted(kinds)]})
		for n in j["nodes"]:
			if n.get("mesh") in keep:
				n["mesh"] = keep[n["mesh"]]
			else:
				n.pop("mesh", None)
	j["meshes"] = good
	j["materials"] = [{"name": n, "doubleSided": True} for n in mats]
	for a, sm in anims:
		a["input"] = w.add(sm[0].astype(np.float32))
		a["output"] = w.add(sm[1].astype(np.float32))
	j["asset"]["extras"] = {"slim": 1}
	j.pop("extensionsUsed", None)
	size = os.path.getsize(path)
	w.save(path)
	return "%-18s faces %7d -> %7d (%2d%%)   pieces %4d -> %4d   %6.0f -> %6.0f KB   %.0fs" % (name, was, now, 100 * now / max(was, 1), pieces_was,
		sum(len(m["primitives"]) for m in good), size / 1e3, os.path.getsize(path) / 1e3, time.time() - t0)


def _first(tri, lo, hi):
	# one face for each side of the box round the model
	out = np.zeros(len(tri), bool)
	for ax in range(3):
		out[np.argmin(tri[:, :, ax].min(1))] = True
		out[np.argmax(tri[:, :, ax].max(1))] = True
	return out


def _anims(j, acc):
	out = []
	for a in j.get("animations", []):
		for s in a["samplers"]:
			out.append((s, (acc(s["input"]).copy(), acc(s["output"]).copy())))
	return out


class Palette:
	# the list is shared by every model, and several may be made at once: a new line is added with the file locked
	def __init__(self):
		self.rows = self._read()
		lib = open(os.path.join(ROOT, "scripts", "units", "modellib.gd")).read()
		self.surfaces = re.findall(r'"(\w+)": (STONE|WOOD|METAL|CLOTH)\b', lib)
		self.wear = set(re.findall(r'"(\w+)": \[Vector3', lib))

	def look(self, n, glows):
		# materials that ModelLib treats alike share a number
		if n in self.wear or (n.startswith("eye") and glows):
			return n
		for k, c in self.surfaces:
			if n.startswith(k):
				return c.lower()
		return "plain"

	def _read(self):
		return json.load(open(PALETTE)) if os.path.exists(PALETTE) else []

	def number(self, m):
		pb = m.get("pbrMetallicRoughness", {})
		es = m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0)
		em = m.get("emissiveFactor", [0, 0, 0])
		row = {"name": self.look(m["name"], any(em)), "rough": round(pb.get("roughnessFactor", 1.0), 3), "metal": round(pb.get("metallicFactor", 1.0), 3),
			"glow": [round(x, 4) for x in em], "glow_k": round(es, 3) if any(em) else 0.0}
		if row not in self.rows and len(self.rows) >= 190:
			# the shader has room for 200: near the end, whatever is as good as the same shares a line
			for r in self.rows:
				if r["name"] == row["name"] and abs(r["rough"] - row["rough"]) <= 0.05 and abs(r["metal"] - row["metal"]) <= 0.08 and all(abs(a * r["glow_k"] - b * row["glow_k"]) <= 0.06 for a, b in zip(r["glow"], row["glow"])):
					return self.rows.index(r)
			if len(self.rows) >= 200:
				raise SystemExit("no room for another material in data/palette.json: %s %s" % (m["name"], row))
		if row not in self.rows:
			with open(os.path.join(tempfile.gettempdir(), "tidelight_palette.lock"), "w") as lk:
				fcntl.flock(lk, fcntl.LOCK_EX)
				self.rows = self._read()
				if row not in self.rows:
					self.rows.append(row)
					with open(PALETTE, "w") as f:
						f.write("[\n" + ",\n".join(json.dumps(r) for r in self.rows) + "\n]\n")
		return self.rows.index(row)


if __name__ == "__main__":
	names = [a for a in sys.argv[1:] if a != "--"]
	if names == ["all"]:
		names = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith(".glb"))
	pal = Palette()
	for n in names:
		if not n.startswith("life_"):
			print("SLIM", slim(n, pal), flush=True)
