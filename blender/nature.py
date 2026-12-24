"""The natural ground of every island: broken slate columns over the cliffs, moss and turf, sand, paved
paths with kerbs and steps, sea stacks and boulders, waterfalls, the map the sea is drawn from, and where
every plant grows. Used by world.py (home) and explore.py (the trip islands).

Everything here works in the game's own coordinates: x east, y up, z towards the camera. It is turned to
Blender's (x, -z, y) only when the mesh is made.

The land mesh carries data for shaders/land3d.gdshader instead of colours:
  COLOR = moss allowed here, sand or mud, trodden earth, turf
  UV    = baked shade, tint of this stone
  UV2   = sharp edge (chipped and pale), metres below the nearest rim
"""
import bpy, math, random, os, json, struct, zlib
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SEABED = -1.9
LOW, HIGH = -0.35, 0.45


def sstep(a, b, x):
	t = max(0.0, min(1.0, (x - a) / (b - a)))
	return t * t * (3 - 2 * t)


def n2(x, z, f, o=0.0):
	"""smooth noise 0..1"""
	return noise.noise(Vector((x * f, z * f, o))) * 0.5 + 0.5


# ------------------------------------------------------------------ a mesh being built
class Soup:
	def __init__(self):
		self.v, self.f, self.sm = [], [], []
		self.mask, self.uv0, self.uv1 = [], [], []

	def add(self, verts, faces, mask=(1, 0, 0, 0), tint=0.5, edge=0.0, below=0.0, smooth=False):
		"""mask, tint, edge and below are one value for all or a list per vertex"""
		b = len(self.v)
		n = len(verts)
		self.v += [tuple(p) for p in verts]
		self.f += [tuple(b + i for i in q) for q in faces]
		self.sm += [smooth] * len(faces)
		self.mask += list(mask) if isinstance(mask, list) else [mask] * n
		tl = tint if isinstance(tint, list) else [tint] * n
		el = edge if isinstance(edge, list) else [edge] * n
		bl = below if isinstance(below, list) else [below] * n
		self.uv0 += [(1.0, t) for t in tl]
		self.uv1 += list(zip(el, bl))

	def polys_blender(self):
		return [Vector((x, -z, y)) for x, y, z in self.v], self.f


def ao_dirs(n):
	g = math.pi * (3 - math.sqrt(5))
	out = []
	for i in range(n):
		zz = 1 - (i + 0.5) / n
		rr = math.sqrt(1 - zz * zz)
		out.append(Vector((math.cos(g * i) * rr, math.sin(g * i) * rr, zz)))
	return out


def soup_object(soup, name, material, extra=None, ao_dist=1.5, ao_rays=14, ao_k=0.95):
	"""make the Blender mesh. extra = (verts, polys) of other things that cast baked shade on it"""
	co, faces = soup.polys_blender()
	me = bpy.data.meshes.new(name)
	me.from_pydata(co, [], faces)
	me.polygons.foreach_set("use_smooth", soup.sm)
	me.update()
	verts = [v.copy() for v in co]
	polys = [list(f) for f in faces]
	if extra:
		b = len(verts)
		verts += extra[0]
		polys += [[b + i for i in p] for p in extra[1]]
	bvh = BVHTree.FromPolygons(verts, polys)
	dirs = ao_dirs(ao_rays)
	nrm = [Vector(x.vector) for x in me.vertex_normals]
	ao = np.ones(len(co))
	for i, p in enumerate(co):
		n = nrm[i]
		if n.length < 0.5:
			continue
		t = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
		b = n.cross(t)
		hit = 0.0
		o = p + n * 0.02
		for d in dirs:
			_, _, _, dist = bvh.ray_cast(o, t * d.x + b * d.y + n * d.z, ao_dist)
			if dist is not None:
				hit += 1.0 - 0.55 * dist / ao_dist
		ao[i] = max(0.0, 1.0 - ao_k * hit / ao_rays)
	loops = np.empty(len(me.loops), dtype=np.int32)
	me.loops.foreach_get("vertex_index", loops)
	mask = np.clip(np.array(soup.mask, dtype=np.float32), 0, 1)
	uv0 = np.array(soup.uv0, dtype=np.float32)
	uv0[:, 0] = ao
	uv1 = np.array(soup.uv1, dtype=np.float32)
	ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
	ca.data.foreach_set("color", mask[loops].ravel())
	me.color_attributes.active_color = ca
	# the exporter writes 1 - v
	for nm, arr in (("UV0", uv0), ("UV1", uv1)):
		a = arr.copy()
		a[:, 1] = 1.0 - a[:, 1]
		lay = me.uv_layers.new(name=nm)
		lay.data.foreach_set("uv", a[loops].ravel())
	me.materials.append(land_material(material))
	ob = bpy.data.objects.new(name, me)
	bpy.context.scene.collection.objects.link(ob)
	return ob, bvh


_mats = {}


def land_material(name):
	m = bpy.data.materials.get(name)
	if m:
		return m
	m = bpy.data.materials.new(name)
	m.use_nodes = True
	nt = m.node_tree
	vc = nt.nodes.new("ShaderNodeVertexColor")
	vc.layer_name = "Col"
	nt.links.new(vc.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
	return m


# ------------------------------------------------------------------ the ground the game plays on
class Land:
	def __init__(self, H, nx, nz, ox, oz, st, src=None):
		self.nx, self.nz, self.ox, self.oz, self.st = nx, nz, ox, oz, st
		self.H = np.array(H, dtype=np.float64).reshape(nz, nx)
		self.S = np.array(src if src is not None else [1] * (nx * nz), dtype=np.int32).reshape(nz, nx)
		self.update()

	def update(self):
		H, st = self.H, self.st
		gx = np.zeros_like(H)
		gz = np.zeros_like(H)
		gx[:, 1:-1] = (H[:, 2:] - H[:, :-2]) / (2 * st)
		gz[1:-1, :] = (H[2:, :] - H[:-2, :]) / (2 * st)
		self.gx, self.gz = gx, gz
		self.slope = np.hypot(gx, gz)
		step = np.zeros_like(H)
		for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
			step = np.maximum(step, np.abs(np.roll(H, sh, ax) - H))
		self.walk = (step / st < 1.15) & (H > -1.4)

	def cell(self, x, z):
		return (min(max(int(round((x - self.ox) / self.st)), 0), self.nx - 1),
			min(max(int(round((z - self.oz) / self.st)), 0), self.nz - 1))

	def _bi(self, A, x, z):
		fx = min(max((x - self.ox) / self.st, 0), self.nx - 1.001)
		fz = min(max((z - self.oz) / self.st, 0), self.nz - 1.001)
		i, j = int(fx), int(fz)
		tx, tz = fx - i, fz - j
		a = A[j, i] * (1 - tx) + A[j, i + 1] * tx
		b = A[j + 1, i] * (1 - tx) + A[j + 1, i + 1] * tx
		return float(a * (1 - tz) + b * tz)

	def at(self, x, z):
		return self._bi(self.H, x, z)

	def slope_at(self, x, z):
		return self._bi(self.slope, x, z)

	def around(self, x, z, r):
		"""lowest and highest ground within r metres"""
		i0, j0 = self.cell(x - r, z - r)
		i1, j1 = self.cell(x + r, z + r)
		w = self.H[j0:j1 + 1, i0:i1 + 1]
		return float(w.min()), float(w.max())

	def outward(self, x, z):
		gx, gz = self._bi(self.gx, x, z), self._bi(self.gz, x, z)
		l = math.hypot(gx, gz)
		return (-gx / l, -gz / l) if l > 1e-4 else (0.0, 1.0)

	def walkable(self, x, z):
		i, j = self.cell(x, z)
		return bool(self.walk[j, i])

	def src_near_rim(self, x, z, r=1.3):
		"""what the highest ground within r is made of"""
		i0, j0 = self.cell(x - r, z - r)
		i1, j1 = self.cell(x + r, z + r)
		w = self.H[j0:j1 + 1, i0:i1 + 1]
		k = int(w.argmax())
		return int(self.S[j0:j1 + 1, i0:i1 + 1].ravel()[k])


def spread(A, r_cells, fn):
	"""square min or max filter"""
	out = A.copy()
	for dj in range(-r_cells, r_cells + 1):
		for di in range(-r_cells, r_cells + 1):
			if di * di + dj * dj > r_cells * r_cells + 1:
				continue
			B = np.roll(np.roll(A, dj, 0), di, 1)
			out = fn(out, B)
	return out


# ------------------------------------------------------------------ broken rock
def dry(y):
	"""keep the tops of rocks clear of the two waterlines, so none sits exactly awash"""
	for t in (LOW, HIGH):
		if t - 0.34 < y < t + 0.12:
			return t + 0.12 if y > t - 0.12 else t - 0.36
	return y


def column(soup, x, z, r, y0, y1, out=(0.0, 1.0), lean=0.15, rng=random, tint=None, n=None, wide=1.0, moss=1.0, rim=None,
		chip=None, taper=None, shoulder=None, top=None, tilt=None, rough=0.05):
	"""one crag of broken slate: wide at the foot, narrowing upwards, its top sliced off at a slant. y0 is its foot and
	y1 its highest point. Each upright corner is cut by a narrow face that the shader paints as a pale chipped edge."""
	n = n or rng.choice((4, 5, 5, 6))
	h = max(0.05, y1 - y0)
	taper = taper if taper is not None else 1.0 + min(0.55, 0.16 * h / r) * rng.uniform(0.8, 1.2)
	shoulder = shoulder if shoulder is not None else rng.uniform(0.25, 0.6)
	top = top if top is not None else rng.uniform(0.42, 0.68)
	tilt = tilt if tilt is not None else rng.uniform(0.12, 0.5)
	tint = rng.random() if tint is None else tint
	rim = y1 if rim is None else rim
	chip = chip if chip is not None else min(0.07, r * 0.12)
	ox, oz = out
	tx, tz = -oz, ox
	a0 = rng.uniform(0, math.tau)
	base = []
	for k in range(n):
		a = a0 + math.tau * (k + rng.uniform(-0.27, 0.27)) / n
		q = r * rng.uniform(0.82, 1.14)
		base.append((math.cos(a) * q * wide, math.sin(a) * q))
	ring = []
	for k in range(n):
		p, a, b = base[k], base[k - 1], base[(k + 1) % n]
		for o in (a, b):
			d = math.hypot(o[0] - p[0], o[1] - p[1])
			t = min(0.35, chip / max(d, 1e-4))
			ring.append((p[0] + (o[0] - p[0]) * t, p[1] + (o[1] - p[1]) * t))
	sh = min(shoulder * r, h * 0.45)
	drop = [rng.uniform(0.45, 1.0) * sh for _ in range(n)]
	ta = rng.uniform(-1.1, 1.1) + (math.pi / 2 if rng.random() < 0.7 else -math.pi / 2)
	ca, sa = -math.cos(ta) * tilt, -math.sin(ta) * tilt     # most tops slope down towards the water
	cu, cv = rng.uniform(-0.22, 0.22) * r, rng.uniform(-0.3, 0.12) * r
	upper = [[(u * 0.9, y1 - drop[k // 2] + (u * ca + v * sa), v * 0.9) for k, (u, v) in enumerate(ring)],
		[(u * top + cu, y1 + ((u * top + cu) * ca + (v * top + cv) * sa), v * top + cv) for k, (u, v) in enumerate(ring)]]
	over = max(q[1] for q in upper[1]) - y1
	upper = [[(u, max(y - over, y0 + 0.05), v) for (u, y, v) in q] for q in upper]
	low = min(q[1] for q in upper[0])
	fr = (0.0, 0.32, 0.68) if h > 1.1 else (0.0, 0.5)
	rings = []
	jit = lambda: rng.uniform(-rough, rough) * min(1.0, r * 1.8)
	for q, f in enumerate(fr):
		sc = taper + (0.92 - taper) * f ** 0.85
		j = [(jit() if q else 0.0, jit() if q else 0.0) for _ in range(n)]
		rings.append([(u * sc + j[k // 2][0], y0 + (low - y0) * f, v * sc + j[k // 2][1]) for k, (u, v) in enumerate(ring)])
	rings += upper
	verts, faces, edge, below = [], [], [], []

	def P(p):
		u, y, v = p
		k = (y1 - y) * lean
		return (x + tx * u + ox * (v + k), y, z + tz * u + oz * (v + k))

	m = 2 * n
	for i in range(len(rings) - 1):
		A, B = rings[i], rings[i + 1]
		chamfer = i == len(rings) - 2
		for k in range(m):
			k2 = (k + 1) % m
			strip = k % 2 == 0
			b = len(verts)
			q = [P(A[k]), P(A[k2]), P(B[k2]), P(B[k])]
			verts += q
			if (i + k // 2) % 2:
				faces += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
			else:
				faces += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3)]
			e = 1.0 if strip else (0.5 if chamfer else 0.0)
			edge += [e] * 4
			below += [max(0.0, rim - p[1]) for p in q]
	T = rings[-1]
	b = len(verts)
	cx = sum(p[0] for p in T) / m
	cz = sum(p[2] for p in T) / m
	cy = sum(p[1] for p in T) / m + rng.uniform(-0.02, 0.05) * min(1.0, r * 2)
	verts += [P(p) for p in T] + [P((cx, cy, cz))]
	for k in range(m):
		faces.append((b + k, b + (k + 1) % m, b + m))
	edge += [0.3] * m + [0.0]
	below += [max(0.0, rim - p[1]) for p in verts[b:]]
	soup.add(verts, faces, mask=(moss, 0, 0, 0), tint=tint, edge=edge, below=below)


def crag(soup, x, z, r, y0, y1, out=(0.0, 1.0), lean=0.15, rng=random, tier=2.3, **kw):
	"""a tall column broken into blocks standing on each other, each a little proud of the one above"""
	y, cx, cz, rr = y1, x, z, r
	first = True
	while y - y0 > tier * 1.35:
		seg = rng.uniform(0.55, 1.0) * tier
		k = dict(kw)
		if not first:
			k["tilt"] = rng.uniform(0.05, 0.22)
			k["top"] = rng.uniform(0.6, 0.8)
		column(soup, cx, cz, rr, y - seg - 0.35, y, out, lean, rng, taper=rng.uniform(1.05, 1.18), **k)
		push = seg * lean + rng.uniform(0.02, 0.16)
		cx += out[0] * push
		cz += out[1] * push
		y -= seg - rng.uniform(-0.12, 0.2)
		rr *= rng.uniform(1.0, 1.14)
		first = False
	k = dict(kw)
	if not first:
		k["tilt"] = rng.uniform(0.05, 0.22)
		k["top"] = rng.uniform(0.6, 0.8)
	column(soup, cx, cz, rr, y0, y, out, lean, rng, **k)


def boulder(soup, x, y, z, r, rng=random, moss=1.0, tall=None, out=None, tint=None):
	"""a loose broken rock, its foot sunk into the ground"""
	h = r * (tall if tall is not None else rng.uniform(0.7, 1.3))
	a = rng.uniform(0, math.tau)
	column(soup, x, z, r * rng.uniform(0.9, 1.05), y - r * 0.35, dry(y + h), out or (math.cos(a), math.sin(a)), rng.uniform(0.05, 0.28), rng,
		tint=tint, wide=rng.uniform(0.85, 1.35), moss=moss, taper=rng.uniform(1.15, 1.35), shoulder=0.5, top=rng.uniform(0.35, 0.6),
		tilt=rng.uniform(0.2, 0.55), rough=0.04)


def stack(soup, x, z, r, h, rng=random, foot=SEABED - 0.3, moss=1.0, lone=False):
	"""a sea stack or islet: a huddle of crags, highest in the middle, that the waves break round.
	Returns the places on top where plants can grow: (x, y, z, radius)"""
	spots = []
	step = 0.62 + 0.13 * min(r, 3.4)
	pts = []
	m = int(r / step) + 1
	for j in range(-m, m + 1):
		for i in range(-m, m + 1):
			u = (i + (j % 2) * 0.5) * step + rng.uniform(-0.18, 0.18) * step
			v = j * step * 0.87 + rng.uniform(-0.18, 0.18) * step
			d = math.hypot(u, v) / max(r, 0.01)
			if d < 1.0:
				pts.append((d, u, v))
	pts.sort(reverse=True)
	for d, u, v in pts:
		k = 1.0 - sstep(0.35, 1.05, d + rng.uniform(-0.1, 0.1))
		y = dry(LOW + (h - LOW) * (0.08 + 0.92 * k) * rng.uniform(0.82, 1.04))
		l = math.hypot(u, v)
		o = (u / l, v / l) if l > 0.05 else (0.0, 1.0)
		cr = step * rng.uniform(0.66, 0.95)
		flat = k > 0.8 and h > 1.0
		crag(soup, x + u, z + v, cr, foot, y, o, rng.uniform(0.1, 0.26) * (0.25 + d), rng, moss=moss, rim=h, wide=rng.uniform(0.9, 1.25),
			tilt=rng.uniform(0.02, 0.14) if flat else None, top=rng.uniform(0.65, 0.8) if flat else None)
		if y > 0.75:
			spots.append((x + u, y, z + v, cr * 0.7))
	if not lone:
		for _ in range(int(2 + r * 2)):
			a = rng.uniform(0, math.tau)
			d = r * rng.uniform(1.0, 1.25) + 0.2
			s = rng.uniform(0.25, 0.6)
			column(soup, x + math.cos(a) * d, z + math.sin(a) * d, s, foot, dry(rng.uniform(LOW - 0.1, HIGH + 0.35)), (math.cos(a), math.sin(a)),
				rng.uniform(0.1, 0.3), rng, moss=0.4)
	return spots


def clad(soup, land, rng, keep=None, big=1.0, density=1.0, steep=1.05, min_drop=0.55, lean=1.0, raise_top=0.5, skirt=1.0, free=None, cap=None):
	"""cover every cliff of the heightfield with crags, and stand lower ones in the water in front of them. Where the girl can
	walk they never rise above her path. keep(x, z) -> False leaves a stretch bare (waterfalls, doors in the rock);
	free(x, z) -> False keeps the water in front of the cliff open. cap(x, z) is the highest a rock may be there."""
	L = land
	cand = []
	fine = L.st / 2.0
	for j in range(4, (L.nz - 2) * 2):
		for i in range(4, (L.nx - 2) * 2):
			ii, jj = i // 2, j // 2
			if max(L.slope[jj, ii], L.slope[jj + 1, ii + 1]) < steep * 0.7:
				continue
			x, z = L.ox + i * fine, L.oz + j * fine
			if L.slope_at(x, z) >= steep:
				cand.append((x, z))
	rng.shuffle(cand)
	placed = []
	grid = {}

	def near(x, z, r, k=0.62):
		a, b = int(math.floor(x)), int(math.floor(z))
		for q in range(b - 3, b + 4):
			for p in range(a - 3, a + 4):
				for (px, pz, pr) in grid.get((p, q), ()):
					if (px - x) ** 2 + (pz - z) ** 2 < (k * (pr + r) / density) ** 2:
						return True
		return False

	def note(x, z, r, top, o, hi, lo):
		placed.append((x, z, r, top, o, hi, lo))
		grid.setdefault((int(math.floor(x)), int(math.floor(z))), []).append((x, z, r))

	for size in (1.0, 0.6):
		for x, z in cand:
			lo, hi = L.around(x, z, 1.3)
			fall = hi - lo
			if fall < min_drop or (keep and not keep(x, z)):
				continue
			if hi < 0.85 and L.src_near_rim(x, z) != 1 and rng.random() > 0.05:
				continue      # sandbars and beaches slide into the water by themselves
			r = rng.uniform(0.55, 1.0) * size * big * (0.66 + 0.34 * sstep(0.8, 3.5, fall))
			y = L.at(x, z)
			o = L.outward(x, z)
			# stand back from level ground at the foot, so nobody walks into the rock
			f = 0.0
			while f < 1.6 and not (L.slope_at(x + o[0] * f, z + o[1] * f) < 0.75 and L.at(x + o[0] * f, z + o[1] * f) > LOW - 0.6):
				f += 0.1
			dry_foot = f < 1.6
			back = min(max(0.0, r * 1.2 - f - 0.2), 0.8) if dry_foot else 0.0
			x, z = x - o[0] * back, z - o[1] * back
			if near(x, z, r):
				continue
			# the crag fills the cliff at this place: high near the rim, lower further out
			top = y + (hi - y) * rng.uniform(0.0, raise_top) + rng.uniform(-0.12, 0.1)
			# never above ground somebody walks on
			lim = 1e9
			for a in range(8):
				for q in (0.55, 1.0):
					px = x + math.cos(a * 0.7854) * r * q
					pz = z + math.sin(a * 0.7854) * r * q
					g = L.at(px, pz)
					if g > y - 0.2 and L.walkable(px, pz):
						lim = min(lim, g + 0.03)
					if cap:
						lim = min(lim, cap(px, pz))
			if lim > 1e8 and rng.random() < 0.3:
				top = max(top, hi + rng.uniform(-0.15, 0.28))
			top = min(top, lim, hi + 0.32)
			foot = lo - 0.5
			if top - foot < 0.35:
				continue
			atrim = top > hi - 0.45
			crag(soup, x, z, r, foot, top, o, rng.uniform(0.08, 0.2) * lean * (0.35 if dry_foot else 1.0), rng, rim=hi, wide=rng.uniform(0.95, 1.35),
				moss=sstep(-0.1, 0.9, top), tilt=rng.uniform(0.03, 0.2) if atrim else None, top=rng.uniform(0.62, 0.82) if atrim else None,
				**({"taper": 1.05} if dry_foot and top - foot < 3.0 else {}))
			note(x, z, r, top, o, hi, lo)
	# the skirt: lower crags out in the water, big ones first
	rim = [q for q in placed if q[5] - q[6] > 1.4]
	rng.shuffle(rim)
	for (x, z, r, top, o, hi, lo) in rim:
		if rng.random() > 0.62 * skirt:
			continue
		a = rng.uniform(-0.5, 0.5)
		dx, dz = o[0] * math.cos(a) - o[1] * math.sin(a), o[0] * math.sin(a) + o[1] * math.cos(a)
		s = rng.uniform(0.5, 0.95) * big * (0.7 + 0.3 * sstep(1.5, 4.0, hi - lo))
		d = r + s * rng.uniform(0.35, 0.8)
		px, pz = x + dx * d, z + dz * d
		if L.around(px, pz, s + 0.5)[1] > hi + 0.2 or (free and not free(px, pz)) or near(px, pz, s, 0.5):
			continue
		# only where nobody can wade
		if any(L.slope_at(px + math.cos(k) * s, pz + math.sin(k) * s) < 0.9 and L.at(px + math.cos(k) * s, pz + math.sin(k) * s) > LOW - 0.6 for k in (0, 1.05, 2.1, 3.14, 4.2, 5.2)):
			continue
		h = dry(LOW + (hi - LOW) * rng.uniform(0.12, 0.62))
		if cap:
			h = min([h] + [cap(px + math.cos(k) * s, pz + math.sin(k) * s) for k in (0, 0.8, 1.6, 2.4, 3.14, 3.9, 4.7, 5.5)])
			if h < LOW:
				continue
		crag(soup, px, pz, s, SEABED - 0.4, h, (dx, dz), rng.uniform(0.14, 0.3) * lean, rng, rim=hi, wide=rng.uniform(0.95, 1.3), moss=sstep(0.2, 1.2, h))
		note(px, pz, s, h, (dx, dz), hi, SEABED)
	return placed


def rubble(soup, land, placed, rng, n=1.0, keep=None):
	"""broken rock lying in huddles where the cliffs meet the sea or the sand"""
	L = land
	feet = [q for q in placed if q[5] - q[6] > 0.9]
	rng.shuffle(feet)
	done = []
	want = int(len(feet) * 0.10 * n) + 2
	for (x, z, r, top, o, hi, lo) in feet:
		if len(done) >= want:
			break
		a = rng.uniform(-0.6, 0.6)
		dx, dz = o[0] * math.cos(a) - o[1] * math.sin(a), o[0] * math.sin(a) + o[1] * math.cos(a)
		d = r + rng.uniform(0.5, 1.7)
		cx, cz = x + dx * d, z + dz * d
		if any((cx - q[0]) ** 2 + (cz - q[1]) ** 2 < 2.6 ** 2 for q in done):
			continue
		if L.slope_at(cx, cz) > 1.2 or (keep and not keep(cx, cz)):
			continue
		done.append((cx, cz))
		# one good-sized rock with two to four small ones round it
		big = rng.uniform(0.42, 0.85)
		kids = [(cx, cz, big)]
		for _ in range(rng.randint(2, 4)):
			b = rng.uniform(0, math.tau)
			s = big * rng.uniform(0.28, 0.6)
			kids.append((cx + math.cos(b) * (big + s * 0.7), cz + math.sin(b) * (big + s * 0.7), s))
		for (px, pz, s) in kids:
			y = L.at(px, pz)
			if keep and not keep(px, pz) or L.slope_at(px, pz) > 1.2 or y > 0.6:
				continue
			if y < LOW - 0.6:
				t = dry(LOW + rng.uniform(0.1, 0.55) + s * 0.9)
				column(soup, px, pz, s, y - 0.4, t, (dx, dz), rng.uniform(0.1, 0.3), rng, moss=0.4, rim=t)
			else:
				boulder(soup, px, y, pz, s * 0.7, rng, moss=0.6)
	return done


# ------------------------------------------------------------------ the ground itself
def ground(soup, land, masks, sink=None, skip_below=-6.0):
	"""the heightfield, pulled back behind the columns where it is steep. masks(x, z, h, slope, src) -> (moss, sand, earth, turf)"""
	L = land
	H = L.H.copy()
	steep = L.slope > 1.0
	er = spread(L.H, 2, np.minimum)
	rim_ = spread(L.H, 3, np.maximum)
	cliff = steep & (rim_ - er > 0.8) & (rim_ > 0.85)
	H = np.where(cliff, np.minimum(H, er * 0.45 + H * 0.55), H)
	if sink is not None:
		H = np.where(np.isfinite(sink), np.minimum(H, sink), H)
	# the sea floor falls away from the land and at the edge of the map
	dist = np.where(L.H > -1.0, 0.0, 1e9)
	for _ in range(3):
		for ax in (0, 1):
			for sh in (1, -1):
				for k in range(60):
					B = np.roll(dist, sh, ax) + L.st
					new = np.minimum(dist, B)
					if np.array_equal(new, dist):
						break
					dist = new
	jj, ii = np.mgrid[0:L.nz, 0:L.nx]
	edge = np.minimum(np.minimum(ii, jj), np.minimum(L.nx - 1 - ii, L.nz - 1 - jj)) * L.st
	s = np.clip((dist - 1.0) / 6.5, 0, 1)
	e = np.clip((7.0 - edge) / 7.0, 0, 1)
	deep = np.maximum(s * s * (3 - 2 * s) * 3.2, e * e * (3 - 2 * e) * 3.6)
	H = np.where(L.H < -1.2, np.minimum(H, -1.9 - deep), H)
	verts, mask, below, tint = [], [], [], []
	rimv = spread(L.H, 3, np.maximum)
	for j in range(L.nz):
		for i in range(L.nx):
			x, z = L.ox + i * L.st, L.oz + j * L.st
			h = float(H[j, i])
			if L.H[j, i] < -1.2:
				h += (n2(x, z, 0.5, 2.0) - 0.5) * 0.5
			verts.append((x, h, z))
			mask.append(masks(x, z, float(L.H[j, i]), float(L.slope[j, i]), int(L.S[j, i])))
			below.append(float(max(0.0, rimv[j, i] - h)) if steep[j, i] else 0.0)
			tint.append(n2(x, z, 0.23, 5.0))
	faces = []
	idx = lambda i, j: j * L.nx + i
	for j in range(L.nz - 1):
		for i in range(L.nx - 1):
			a, b, c, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
			if max(verts[a][1], verts[b][1], verts[c][1], verts[d][1]) < skip_below:
				continue
			if abs(verts[a][1] - verts[c][1]) < abs(verts[b][1] - verts[d][1]):
				faces += [(a, c, b), (a, d, c)]
			else:
				faces += [(a, d, b), (b, d, c)]
	soup.add(verts, faces, mask=mask, tint=tint, below=below, smooth=True)
	return H


# ------------------------------------------------------------------ paving
class Path:
	"""a line over the ground, measured in metres along it. pts are (x, z) or (x, y, z); without y it follows the ground"""

	def __init__(self, pts, land=None, step=0.25, smooth=True):
		self.land = land
		P = [tuple(p) for p in pts]
		if smooth and len(P) > 2:
			P = self._curve(P, step)
		self.p, self.d = [], []
		acc = 0.0
		for k, q in enumerate(P):
			x, z = q[0], q[-1]
			y = q[1] if len(q) == 3 else land.at(x, z)
			if self.p:
				l = self.p[-1]
				g = math.hypot(x - l[0], z - l[2])
				if g < 1e-4:
					continue
				m = max(1, int(g / step))
				for s in range(1, m + 1):
					t = s / m
					nx_, nz_ = l[0] + (x - l[0]) * t, l[2] + (z - l[2]) * t
					ny_ = l[1] + (y - l[1]) * t if len(q) == 3 else land.at(nx_, nz_)
					acc += g / m
					self.p.append((nx_, ny_, nz_))
					self.d.append(acc)
			else:
				self.p.append((x, y, z))
				self.d.append(0.0)
		self.len = acc

	@staticmethod
	def _curve(P, step):
		out = []
		n = len(P)
		for i in range(n - 1):
			a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
			L = math.hypot(c[0] - b[0], c[-1] - b[-1])
			m = max(1, int(L / step))
			for s in range(m):
				t = s / m
				q = []
				for k in range(len(b)):
					p0, p1, p2, p3 = a[k], b[k], c[k], d[k]
					q.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
				out.append(tuple(q))
		out.append(P[-1])
		return out

	def at(self, d):
		"""point, forward, side at d metres"""
		d = min(max(d, 0.0), self.len)
		k = min(max(int(np.searchsorted(self.d, d)), 1), len(self.d) - 1)
		a, b = self.p[k - 1], self.p[k]
		t = (d - self.d[k - 1]) / max(self.d[k] - self.d[k - 1], 1e-5)
		q = tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
		a, b = self.p[max(k - 3, 0)], self.p[min(k + 2, len(self.p) - 1)]
		fx, fz = b[0] - a[0], b[2] - a[2]
		l = math.hypot(fx, fz) or 1.0
		f = (fx / l, fz / l)
		return q, f, (-f[1], f[0])

	def near(self, x, z):
		"""distance to the line"""
		return min(math.hypot(x - p[0], z - p[2]) for p in self.p)


def slab(kit, part, mat, corners, y, thick, rng, tint=None, gap=0.022, bevel=0.02, lift=0.012):
	"""one paving stone from its corner points (x, z) at height y (one value or one per corner)"""
	import bmesh
	n = len(corners)
	cx = sum(c[0] for c in corners) / n
	cz = sum(c[1] for c in corners) / n
	ys = list(y) if isinstance(y, (list, tuple)) else [y] * n
	dy = rng.uniform(-lift, lift)
	ax, az = rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012)
	bm = bmesh.new()
	top, bot = [], []
	for k, (x, z) in enumerate(corners):
		d = math.hypot(x - cx, z - cz) or 1.0
		s = max(0.3, (d - gap * 1.4) / d)
		px, pz = cx + (x - cx) * s + rng.uniform(-0.012, 0.012), cz + (z - cz) * s + rng.uniform(-0.012, 0.012)
		yy = ys[k] + dy + (px - cx) * ax + (pz - cz) * az
		top.append(bm.verts.new((px, -pz, yy)))
		bot.append(bm.verts.new((px, -pz, yy - thick)))
	bm.faces.new(top)
	bm.faces.new(list(reversed(bot)))
	for k in range(n):
		bm.faces.new((top[k], bot[k], bot[(k + 1) % n], top[(k + 1) % n]))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	edges = [e for e in bm.edges if e.verts[0] in top and e.verts[1] in top]
	kit.bevel_edges(bm, edges, bevel)
	for f in bm.faces:
		f.smooth = False
	kit._parts[part].chunks.append((bm, mat, tint if tint is not None else rng.uniform(0.84, 1.1)))


def pave(kit, part, path, width, rng, mat="flag", d0=0.0, d1=None, row=(0.5, 0.74), wide=(0.5, 0.95), thick=0.14, lift=0.02, steps=True, ragged=0.0):
	"""lay flagstones along a path in uneven courses; where it climbs they become steps"""
	d1 = path.len if d1 is None else d1
	d = d0
	while d < d1 - 0.12:
		q, f, s = path.at(d)
		q2, _, _ = path.at(min(d + 0.5, path.len))
		grade = (q2[1] - q[1]) / max(0.05, min(0.5, path.len - d)) if d < path.len - 0.05 else 0.0
		stair = steps and abs(grade) > 0.2
		run = (0.17 / abs(grade)) if stair else rng.uniform(*row)
		run = min(max(run, 0.26), 0.75)
		e = min(d + run, d1)
		if d1 - e < 0.2:
			e = d1
		A, fa, sa = path.at(d)
		B, fb, sb = path.at(e)
		ym = max(A[1], B[1])
		u = -width / 2 + (rng.uniform(-ragged, ragged) if ragged else 0.0)
		end = width / 2 + (rng.uniform(-ragged, ragged) if ragged else 0.0)
		while u < end - 0.05:
			w = rng.uniform(*wide)
			v = u + w
			if end - v < wide[0] * 0.6:
				v = end
			sk = rng.uniform(-0.05, 0.05)
			c = [(A[0] + sa[0] * u, A[2] + sa[1] * u), (A[0] + sa[0] * v, A[2] + sa[1] * v),
				(B[0] + sb[0] * (v + sk), B[2] + sb[1] * (v + sk)), (B[0] + sb[0] * (u + sk * 0.5), B[2] + sb[1] * (u + sk * 0.5))]
			if stair:
				yy = max([ym] + [path.land.at(*q) for q in c]) if path.land else ym
				slab(kit, part, mat, c, yy + 0.03, 0.34, rng, lift=0.008, bevel=0.028)
			else:
				g = path.land
				slab(kit, part, mat, c, [max(q0, g.at(*c[k]) if g else q0) + lift for k, q0 in enumerate((A[1], A[1], B[1], B[1]))], thick, rng)
			u = v
		d = e


def kerb(kit, part, path, width, rng, mat="kerb", d0=0.0, d1=None, sides=(-1, 1), h=0.34, w=0.36, blk=(0.42, 0.72), sink=0.5, gaps=0.0, foot=None):
	"""chunky pale blocks along both edges. foot(x, z) gives the ground beside the path: blocks are stacked down to it"""
	d1 = path.len if d1 is None else d1
	for sgn in sides:
		d = d0
		while d < d1 - 0.15:
			l = rng.uniform(*blk)
			if d1 - (d + l) < 0.25:
				l = d1 - d
			m = d + l / 2
			q, f, s = path.at(m)
			d += l
			if gaps and rng.random() < gaps:
				continue
			e = width / 2 + w / 2 - 0.02
			x, z = q[0] + s[0] * sgn * e, q[2] + s[1] * sgn * e
			yaw = math.degrees(math.atan2(-f[1], f[0]))
			q0, _, _ = path.at(m - l / 2)
			q1, _, _ = path.at(m + l / 2)
			pitch = math.degrees(math.atan2(q1[1] - q0[1], l))
			top = q[1] + h * rng.uniform(0.82, 1.14)
			hh = h + sink
			kit.box(part, mat, (l * 0.955, w * rng.uniform(0.92, 1.1), hh), (x, -z, top - hh / 2),
				(rng.uniform(-2, 2), -pitch + rng.uniform(-1.5, 1.5), yaw + rng.uniform(-2.5, 2.5)), bevel=0.042, seg=1, tint=rng.uniform(0.86, 1.12))
			if foot:
				y = top - hh
				g = foot(x + s[0] * sgn * 0.25, z + s[1] * sgn * 0.25)
				k = 0
				while y > g - 0.1:
					hg = min(0.36, y - g + 0.2)
					if hg < 0.08:
						break
					off = ((k % 2) * 0.5 - 0.25) * l * 0.5
					kit.box(part, "wall", (l * rng.uniform(0.9, 0.97), w * rng.uniform(0.95, 1.08), hg * 0.955),
						(x + f[0] * off, -(z + f[1] * off), y - hg / 2), (rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), yaw + rng.uniform(-2, 2)),
						bevel=0.04, tint=rng.uniform(0.8, 1.1))
					y -= hg
					k += 1


def rings(kit, part, cx, cz, r, y, rng, mat="flag", sx=1.0, r0=0.0, tile=0.62, thick=0.14, sector=None):
	"""a round floor laid in rings, like the platforms in the paintings"""
	rad = r0
	k = 0
	while rad < r - 0.12:
		w = rng.uniform(tile * 0.82, tile * 1.12)
		r1 = min(rad + w, r)
		if r - r1 < tile * 0.4:
			r1 = r
		mid = (rad + r1) / 2
		n = 1 if r1 < 0.45 and r0 == 0.0 else max(5, int(math.tau * mid * (1 + sx) / 2 / (tile * rng.uniform(1.0, 1.3))))
		if n == 1:
			slab(kit, part, mat, [(cx + math.cos(a * math.tau / 7) * r1 * sx, cz + math.sin(a * math.tau / 7) * r1) for a in range(7)], y, thick, rng)
		else:
			off = rng.random()
			cuts = [(i + off + rng.uniform(-0.16, 0.16)) / n * math.tau for i in range(n)]
			for i in range(n):
				a0, a1 = cuts[i], cuts[(i + 1) % n] + (math.tau if i == n - 1 else 0.0)
				am = (a0 + a1) / 2
				if sector and not sector(cx + math.cos(am) * mid * sx, cz + math.sin(am) * mid):
					continue
				c = [(cx + math.cos(a0) * rad * sx, cz + math.sin(a0) * rad), (cx + math.cos(a1) * rad * sx, cz + math.sin(a1) * rad),
					(cx + math.cos(a1) * r1 * sx, cz + math.sin(a1) * r1)]
				if a1 - a0 > 0.35:
					c.append((cx + math.cos(am) * r1 * sx, cz + math.sin(am) * r1))
				c.append((cx + math.cos(a0) * r1 * sx, cz + math.sin(a0) * r1))
				if rad < 0.02:
					c = c[1:]
				slab(kit, part, mat, c, y, thick, rng)
		rad = r1
		k += 1


def crazy(kit, part, inside, box, y_at, rng, mat="flag", cell=0.72, thick=0.14, lift=0.02):
	"""irregular paving over any shape: inside(x, z) -> bool, box = (x0, z0, x1, z1)"""
	x0, z0, x1, z1 = box
	nx, nz = int((x1 - x0) / cell) + 2, int((z1 - z0) / cell) + 2
	P = {}
	for j in range(-1, nz + 1):
		for i in range(-1, nx + 1):
			P[(i, j)] = (x0 + (i + 0.5 * (j % 2) + rng.uniform(-0.24, 0.24)) * cell, z0 + (j + rng.uniform(-0.24, 0.24)) * cell)
	# each stone is the set of points nearer to its own seed than to any other: clip a square by the bisectors
	for (i, j), (sx, sz) in P.items():
		if not inside(sx, sz):
			continue
		poly = [(sx - cell, sz - cell), (sx + cell, sz - cell), (sx + cell, sz + cell), (sx - cell, sz + cell)]
		for dj in range(-2, 3):
			for di in range(-2, 3):
				q = P.get((i + di, j + dj))
				if q is None or (di == 0 and dj == 0):
					continue
				mx, mz = (sx + q[0]) / 2, (sz + q[1]) / 2
				nx_, nz_ = q[0] - sx, q[1] - sz
				out = []
				for k in range(len(poly)):
					a, b = poly[k], poly[(k + 1) % len(poly)]
					da = (a[0] - mx) * nx_ + (a[1] - mz) * nz_
					db = (b[0] - mx) * nx_ + (b[1] - mz) * nz_
					if da <= 0:
						out.append(a)
					if (da < 0) != (db < 0) and abs(da - db) > 1e-9:
						t = da / (da - db)
						out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
				poly = out
				if len(poly) < 3:
					break
		if len(poly) < 3:
			continue
		slab(kit, part, mat, poly, [y_at(px, pz) + lift for px, pz in poly], thick, rng)


def waterfall(name, pts, width, rng, foot=LOW):
	"""a sheet of falling water along pts [(x, y, z), ...] from the lip to the sea, and the churned foam where it lands.
	UV = across (0..1), metres down the fall. Drawn by shaders/fall3d.gdshader."""
	P = Path._curve([tuple(p) for p in pts], 0.18)
	verts, faces, uvs, cols = [], [], [], []
	acc = 0.0
	n = 7
	for i, p in enumerate(P):
		q = P[min(i + 1, len(P) - 1)]
		o = P[max(i - 1, 0)]
		dx, dz = q[0] - o[0], q[2] - o[2]
		l = math.hypot(dx, dz)
		if l > 1e-3:
			side = (-dz / l, dx / l)
		if i:
			acc += math.dist(p, P[i - 1])
		w = width * (0.82 + 0.5 * i / len(P)) * (1.0 + 0.08 * math.sin(i * 0.9))
		for k in range(n):
			u = k / (n - 1) - 0.5
			bow = 0.10 * math.cos(u * math.pi)
			verts.append((p[0] + side[0] * u * w + (dx / l if l > 1e-3 else 0) * bow, p[1] + rng.uniform(-0.015, 0.015), p[2] + side[1] * u * w + (dz / l if l > 1e-3 else 0) * bow))
			uvs.append((k / (n - 1), acc))
			cols.append((0.0, 0.0, 0.0, 1.0))
		if i:
			b = (i - 1) * n
			for k in range(n - 1):
				faces.append((b + k, b + k + 1, b + n + k + 1, b + n + k))
	# foam: a disc of rings round the foot
	f = P[-1]
	b = len(verts)
	R_ = width * 1.05
	for r in range(6):
		for a in range(20):
			t = a / 20 * math.tau
			rr = R_ * r / 5
			verts.append((f[0] + math.cos(t) * rr * 1.25, foot + 0.05, f[2] + math.sin(t) * rr))
			uvs.append((a / 20, r / 5))
			cols.append((1.0, r / 5, 0.0, 1.0))
	for r in range(5):
		for a in range(20):
			i0, i1 = b + r * 20 + a, b + r * 20 + (a + 1) % 20
			faces.append((i0, i0 + 20, i1 + 20, i1))
	me = bpy.data.meshes.new(name)
	me.from_pydata([(x, -z, y) for x, y, z in verts], [], faces)
	me.polygons.foreach_set("use_smooth", [True] * len(faces))
	loops = np.empty(len(me.loops), dtype=np.int32)
	me.loops.foreach_get("vertex_index", loops)
	ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
	ca.data.foreach_set("color", np.array(cols, dtype=np.float32)[loops].ravel())
	me.color_attributes.active_color = ca
	a = np.array(uvs, dtype=np.float32)
	a[:, 1] = 1.0 - a[:, 1]
	me.uv_layers.new(name="UV0").data.foreach_set("uv", a[loops].ravel())
	me.materials.append(land_material("fall"))
	ob = bpy.data.objects.new(name, me)
	bpy.context.scene.collection.objects.link(ob)
	e = bpy.data.objects.new("spray_" + name, None)
	e.location = (f[0], -f[2], foot)
	bpy.context.scene.collection.objects.link(e)
	return ob


def still_water(name, outline, y):
	"""a flat sheet of still water for rock pools, basins and wells, drawn by shaders/pool3d.gdshader. outline is a list of (x, z)
	points, or (x, z, rx, rz) for an oval. Make it a little larger than the hole: the ground hides the rest"""
	if len(outline) == 4 and not isinstance(outline[0], (list, tuple)):
		x, z, rx, rz = outline
		outline = [(x + math.cos(math.tau * k / 28) * rx, z + math.sin(math.tau * k / 28) * rz) for k in range(28)]
	me = bpy.data.meshes.new(name)
	n = len(outline)
	cx, cz = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
	verts = [(cx, -cz, y)] + [(x, -z, y) for (x, z) in outline]
	faces = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]
	me.from_pydata(verts, [], faces)
	me.update()
	if me.polygons[0].normal.z < 0:
		me.flip_normals()
	me.materials.append(land_material("still"))
	ob = bpy.data.objects.new(name, me)
	bpy.context.scene.collection.objects.link(ob)
	return ob


def rock_pool(soup, land, name, x, z, rx, rz, y, rng, free=None, stones=1.0):
	"""a tide pool that keeps its water: boulders in an uneven ring, half sunk in the ground, round still water at height y.
	free(x, z) -> False leaves a gap (a way in, something standing there). Returns places for plants on the stones"""
	spots = []
	a = rng.uniform(0, 1.0)
	end = a + math.tau
	while a < end:
		r = rng.uniform(0.2, 0.5) * min(1.25, 0.6 + 0.35 * min(rx, rz))
		q = rng.uniform(1.0, 1.16)
		px, pz = x + math.cos(a) * (rx * q + r * 0.25), z + math.sin(a) * (rz * q + r * 0.25)
		a += r * rng.uniform(1.25, 2.1) / max(0.4, (rx + rz) / 2) / stones
		if free and not free(px, pz):
			continue
		g = max(land.at(px, pz), y - 0.3)
		top = g + r * rng.uniform(0.5, 1.15)
		column(soup, px, pz, r, min(g, land.at(px, pz)) - 0.35, max(top, y + 0.05), (math.cos(a), math.sin(a)), rng.uniform(-0.1, 0.12), rng, wide=rng.uniform(0.9, 1.35), moss=0.8,
			taper=1.15, shoulder=0.5, tilt=rng.uniform(0.1, 0.35))
		if r > 0.32:
			spots.append((px, max(top, y + 0.05), pz, r * 0.6))
		for _ in range(rng.randint(0, 2)):
			b = rng.uniform(0, math.tau)
			s = r * rng.uniform(0.25, 0.45)
			bx, bz = px + math.cos(b) * (r + s * 0.6), pz + math.sin(b) * (r + s * 0.6)
			if not free or free(bx, bz):
				boulder(soup, bx, land.at(bx, bz), bz, s, rng, moss=0.5, tall=rng.uniform(0.5, 0.9))
	still_water(name, (x, z, rx * 1.14, rz * 1.14), y)
	return spots


# ------------------------------------------------------------------ the sea
def water_map(name, bvh, box, st=0.25, extra=None):
	"""for every spot of the sea: how far it is from the shore at low and at high tide, how deep it is, and whether the
	shore there is a gentle beach. Written to data/water/<name>.bin for scripts/world3d/sea.gd."""
	x0, z0, x1, z1 = box
	nx, nz = int((x1 - x0) / st) + 1, int((z1 - z0) / st) + 1
	up, down = Vector((0, 0, 1)), Vector((0, 0, -1))
	land = np.zeros((2, nz, nx), dtype=bool)
	floor = np.full((nz, nx), -6.0, dtype=np.float32)
	for j in range(nz):
		for i in range(nx):
			x, z = x0 + i * st, z0 + j * st
			for t, lvl in enumerate((LOW, HIGH)):
				o = Vector((x, -z, lvl))
				loc, nr, _, _ = bvh.ray_cast(o, up, 30.0)
				if loc is not None and nr.z > 0:
					land[t, j, i] = True
					continue
				loc, nr, _, _ = bvh.ray_cast(o, down, 12.0)
				if loc is not None and nr.z < 0 and lvl - loc.z < 6.0:
					land[t, j, i] = True
				elif t == 1 and loc is not None:
					floor[j, i] = loc.z
			if land[1, j, i]:
				floor[j, i] = HIGH
	out = np.zeros((nz, nx, 4), dtype=np.float32)
	for t in range(2):
		A = land[t]
		shore = A & ~(np.roll(A, 1, 0) & np.roll(A, -1, 0) & np.roll(A, 1, 1) & np.roll(A, -1, 1))
		pts = np.argwhere(shore)
		if len(pts) == 0:
			out[:, :, t] = 12.0
			continue
		kd = KDTree(len(pts))
		for k, (j, i) in enumerate(pts):
			kd.insert((i * st, j * st, 0.0), k)
		kd.balance()
		for j in range(nz):
			for i in range(nx):
				_, _, d = kd.find((i * st, j * st, 0.0))
				out[j, i, t] = min(d, 12.0) * (-1.0 if A[j, i] else 1.0)
	out[:, :, 2] = floor
	# beach: the floor climbs gently towards the shore
	gx = np.zeros_like(floor)
	gz = np.zeros_like(floor)
	gx[:, 1:-1] = (floor[:, 2:] - floor[:, :-2]) / (2 * st)
	gz[1:-1, :] = (floor[2:, :] - floor[:-2, :]) / (2 * st)
	sl = np.hypot(gx, gz)
	b = np.where((floor > -1.3) & (sl < 0.6), 1.0, 0.0)
	for _ in range(6):
		b = (b + np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) / 5.0
	out[:, :, 3] = b
	d = os.path.join(ROOT, "data", "water")
	os.makedirs(d, exist_ok=True)
	_store(os.path.join(d, name + ".bin"), struct.pack("<5f", nx, nz, x0, z0, st) + out.astype(np.float16).tobytes())
	print("WATER", name, nx, nz, "land low %.1f%% high %.1f%%" % (land[0].mean() * 100, land[1].mean() * 100))
	return land


def _store(path, raw):
	# its length, then the bytes packed (Gfx.unpack reads it)
	with open(path, "wb") as f:
		f.write(struct.pack("<I", len(raw)) + zlib.compress(raw, 9))


# ------------------------------------------------------------------ plants
class Garden:
	"""decides where every plant grows and writes data/flora/<name>.bin for scripts/world3d/flora.gd"""

	def __init__(self, name, land, bvh, rng, blocked=None):
		self.name, self.land, self.bvh, self.rng = name, land, bvh, rng
		self.blocked = blocked or (lambda x, z, r: False)
		self.items = {}
		self.grid = {}

	def drop(self, x, z, top=30.0):
		"""the first surface under a point: (y, how level it is)"""
		loc, nr, _, _ = self.bvh.ray_cast(Vector((x, -z, top)), Vector((0, 0, -1)), 60.0)
		if loc is None:
			return None
		return loc.z, nr.z

	def free(self, x, z, r):
		a, b = int(math.floor(x)), int(math.floor(z))
		for q in range(b - 2, b + 3):
			for p in range(a - 2, a + 3):
				for (px, pz, pr) in self.grid.get((p, q), ()):
					if (px - x) ** 2 + (pz - z) ** 2 < (pr + r) ** 2:
						return False
		return True

	def take(self, x, z, r):
		self.grid.setdefault((int(math.floor(x)), int(math.floor(z))), []).append((x, z, r))

	def add(self, kind, x, y, z, yaw=None, s=1.0, tint=None, tilt=(0.0, 0.0)):
		g = self.rng
		yaw = g.uniform(0, math.tau) if yaw is None else yaw
		if tint is None:
			v = g.uniform(0.84, 1.14)
			w = g.uniform(-0.06, 0.06)
			tint = (v + w, v, v - w)
		self.items.setdefault(kind, []).append((x, y, z, yaw, s, tilt[0], tilt[1], *tint))

	def plant(self, kinds, x, z, s=(0.85, 1.2), room=0.25, level=0.7, lo=0.55, hi=30.0, sink=0.03, tint=None, yaw=None):
		"""put one of these plants here if the ground is right and there is room"""
		if self.blocked(x, z, room) or not self.free(x, z, room):
			return False
		q = self.drop(x, z)
		if q is None or q[1] < level or not (lo <= q[0] <= hi):
			return False
		k = self.rng.choice(kinds)
		self.add(k, x, q[0] - sink, z, yaw, self.rng.uniform(*s), tint, (self.rng.uniform(-0.08, 0.08), self.rng.uniform(-0.08, 0.08)))
		self.take(x, z, room)
		return True

	def save(self):
		d = os.path.join(ROOT, "data", "flora")
		os.makedirs(d, exist_ok=True)
		head = {k: len(v) for k, v in sorted(self.items.items())}
		h = json.dumps(head).encode()
		_store(os.path.join(d, self.name + ".bin"), struct.pack("<I", len(h)) + h + b"".join(np.array(self.items[k], dtype=np.float32).tobytes() for k in sorted(self.items)))
		print("FLORA", self.name, sum(head.values()), head)


def green(garden, land, placed, rng, lush=1.0, turf=lambda x, z: 1.0, flowers=("pl_flower_w", "pl_flower_w", "pl_flower_w", "pl_flower_y"),
		shrubs=("pl_shrub_a", "pl_shrub_b"), wisteria=0.0, vines=0.25, dry=0.0, min_y=0.75):
	"""dress the rock: moss and leaves over every rim, cushions on the broken tops, and clumps of bushes, ferns and
	flowers with grass between them. turf(x, z) is how green the ground is there (0..1)."""
	L, G = land, garden
	# rims: where a cliff falls away from green ground
	rims = []
	for (x, z, r, top, o, rim, foot) in placed:
		if rim < min_y or top < rim - 0.7 or rim - foot < 0.8:
			continue
		bx, bz = x - o[0] * (r + 0.25), z - o[1] * (r + 0.25)
		rims.append((x, z, r, o, rim, foot, turf(bx, bz)))
	rng.shuffle(rims)
	for (x, z, r, o, rim, foot, g) in rims:
		k = g * lush
		yaw = math.atan2(o[0], o[1])
		px, pz = x + o[0] * r * 0.35, z + o[1] * r * 0.35
		q = G.drop(px, pz)
		if q is None or q[0] < min_y - 0.2:
			continue
		if rng.random() < 0.8 * k and G.free(px, pz, 0.42):
			tall = rim - foot
			kinds = ("pl_drape_a", "pl_drape_b", "pl_drape_c")
			if wisteria and rng.random() < wisteria and tall > 2.2:
				kinds = ("pl_wisteria_a", "pl_wisteria_b")
			elif rng.random() < vines and tall > 2.4:
				kinds = ("pl_vine_a", "pl_vine_b")
			G.add(rng.choice(kinds), px, q[0] - 0.02, pz, yaw + rng.uniform(-0.3, 0.3), rng.uniform(0.7, 1.15) * min(1.0, 0.55 + tall * 0.18))
			G.take(px, pz, 0.42)
	# cushions of moss on the broken tops of the columns
	for (x, z, r, top, o, rim, foot) in placed:
		if top < min_y - 0.15 or rng.random() > 0.75 * lush:
			continue
		px, pz = x + rng.uniform(-0.3, 0.3) * r, z + rng.uniform(-0.3, 0.3) * r
		G.plant(("pl_moss_a", "pl_moss_c", "pl_moss_a"), px, pz, (0.7, 1.1), room=0.16 + r * 0.2, level=0.8, lo=min_y - 0.2)
	# clumps
	x1, z1 = L.ox + (L.nx - 1) * L.st, L.oz + (L.nz - 1) * L.st
	area = (x1 - L.ox) * (z1 - L.oz)
	low = ("pl_bush_a", "pl_bush_a", "pl_bush_b", "pl_bush_c", "pl_fern_a", "pl_fern_b", "pl_broad_a", "pl_broad_b")
	for _ in range(int(area * 0.35)):
		x, z = rng.uniform(L.ox, x1), rng.uniform(L.oz, z1)
		h = L.at(x, z)
		if h < min_y or L.slope_at(x, z) > 0.7:
			continue
		g = turf(x, z) * lush
		lo_, hi_ = L.around(x, z, 1.4)
		edge = hi_ - lo_ > 0.9
		if rng.random() > g * (0.7 if edge else 0.22):
			continue
		if edge and rng.random() < 0.16 and G.plant(shrubs, x, z, (0.8, 1.25), room=0.55, lo=min_y):
			pass
		for _k in range(rng.randint(2, 5)):
			G.plant(low, x + rng.gauss(0, 0.55), z + rng.gauss(0, 0.55), (0.65, 1.15), room=0.3, lo=min_y)
		for _k in range(rng.randint(1, 4)):
			G.plant(flowers, x + rng.gauss(0, 0.9), z + rng.gauss(0, 0.9), (0.75, 1.2), room=0.2, lo=min_y)
	# single flowers and grass everywhere else
	blades = ("pl_grass_a", "pl_grass_a", "pl_grass_b", "pl_grass_c") if dry < 0.5 else ("pl_grass_c", "pl_grass_c", "pl_grass_b")
	for _ in range(int(area * 2.6)):
		x, z = rng.uniform(L.ox, x1), rng.uniform(L.oz, z1)
		h = L.at(x, z)
		if h < min_y - 0.1 or L.slope_at(x, z) > 0.8:
			continue
		g = turf(x, z) * lush
		if rng.random() > g * (0.35 + 0.75 * sstep(0.35, 0.7, n2(x, z, 0.45, 11.0))):
			continue
		if rng.random() < 0.13:
			G.plant(flowers, x, z, (0.6, 1.0), room=0.14, lo=min_y - 0.1)
		elif rng.random() < 0.2:
			G.plant(("pl_moss_a", "pl_moss_c"), x, z, (0.7, 1.2), room=0.2, lo=min_y - 0.1)
		else:
			G.plant(blades, x, z, (0.7, 1.25), room=0.12, lo=min_y - 0.1)


def sea_garden(garden, land, rng, box, coral=1.0, weed=1.0, kinds=("pl_coral_a", "pl_coral_a", "pl_coral_b", "pl_coral_fan")):
	"""corals at the feet of the rocks and weed on the floor of the shallows"""
	G = garden
	x0, z0, x1, z1 = box
	area = (x1 - x0) * (z1 - z0)
	for _ in range(int(area * 0.5 * coral)):
		x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
		q = G.drop(x, z)
		if q is None or not (-0.95 < q[0] < -0.15) or q[1] < 0.45:
			continue
		if rng.random() > 0.35:
			continue
		for k in range(rng.randint(2, 4)):
			G.plant(kinds, x + rng.gauss(0, 0.45), z + rng.gauss(0, 0.45), (0.7, 1.35), room=0.25, level=0.35, lo=-1.1, hi=0.05, sink=0.06)
	for _ in range(int(area * 0.8 * weed)):
		x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
		q = G.drop(x, z)
		if q is None or not (-2.4 < q[0] < -0.75) or n2(x, z, 0.3, 21.0) < 0.5:
			continue
		G.plant(("pl_weed_a", "pl_weed_a", "pl_kelp_a") if q[0] < -1.5 else ("pl_weed_a",), x, z, (0.7, 1.3), room=0.22, level=0.5, lo=-2.6, hi=-0.7)


def pool_garden(garden, x, z, rx, rz, y, rng, kinds=("pl_coral_a", "pl_coral_b", "pl_coral_fan", "pl_coral_tube", "pl_coral_plate", "pl_weed_a", "pl_weed_a"), n=1.0):
	"""coral and weed on the floor of a rock pool whose water stands at height y"""
	for _ in range(int(rx * rz * 7 * n)):
		a, d = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0.05, 0.95))
		garden.plant(kinds, x + math.cos(a) * rx * d, z + math.sin(a) * rz * d, (0.35, 0.7), room=0.14, level=0.3, lo=-1.4, hi=y - 0.1, sink=0.03)
