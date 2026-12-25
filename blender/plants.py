import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import kit
from mathutils import Vector, Quaternion, noise
from mathutils.bvhtree import BVHTree

# The plant kit: every plant of the islands, one small mesh each, meant to be scattered by the thousand.
#   python plants.py -- all        or the names without "pl_":  grass_a bush_b drape_c ...
#
# How a plant is painted. Nothing has a texture. Each vertex gets a "tone" from 0 (deep inside, at the root) to 1 (a tip
# in the sun) and the tone is looked up in a colour ramp that runs from cool near-black green to warm gold, like the
# paintings. Rays are cast through the finished plant to find what is buried, and buried parts slide down the ramp.
# Normals point out of the clump, not out of each leaf, so a clump takes the light as one soft body.
# The alpha of the vertex colour says how far the wind may move that vertex (0 = held fast, 0.9 = a loose tip).
# Blender is Z up; fronts and hanging sides face -Y.

HERE = os.path.dirname(os.path.abspath(__file__))
UP = Vector((0, 0, 1))
GOLDEN = math.pi * (3 - math.sqrt(5))

# Colour ramps, written as they should look on screen in the sun; unlight() turns them into the paint underneath.
RAMPS = {
	"moss":   [(0.00, (0.06, 0.09, 0.04)), (0.15, (0.13, 0.15, 0.04)), (0.35, (0.27, 0.26, 0.05)), (0.55, (0.47, 0.42, 0.07)),
				(0.75, (0.67, 0.58, 0.12)), (0.90, (0.81, 0.70, 0.22)), (1.00, (0.93, 0.84, 0.44))],
	"olive":  [(0.00, (0.05, 0.08, 0.04)), (0.15, (0.12, 0.14, 0.04)), (0.35, (0.23, 0.24, 0.06)), (0.55, (0.40, 0.39, 0.09)),
				(0.75, (0.60, 0.55, 0.14)), (0.90, (0.77, 0.69, 0.23)), (1.00, (0.91, 0.84, 0.42))],
	"gold":   [(0.00, (0.07, 0.09, 0.04)), (0.15, (0.16, 0.16, 0.04)), (0.35, (0.35, 0.30, 0.06)), (0.55, (0.57, 0.47, 0.09)),
				(0.75, (0.76, 0.61, 0.13)), (0.90, (0.88, 0.74, 0.22)), (1.00, (0.97, 0.87, 0.42))],
	"lemon":  [(0.00, (0.05, 0.09, 0.04)), (0.15, (0.14, 0.17, 0.05)), (0.35, (0.32, 0.32, 0.07)), (0.55, (0.56, 0.51, 0.10)),
				(0.75, (0.79, 0.69, 0.15)), (0.90, (0.92, 0.81, 0.27)), (1.00, (0.98, 0.92, 0.52))],
	"fresh":  [(0.00, (0.04, 0.09, 0.05)), (0.15, (0.09, 0.15, 0.07)), (0.35, (0.18, 0.27, 0.09)), (0.55, (0.33, 0.42, 0.13)),
				(0.75, (0.55, 0.60, 0.18)), (0.90, (0.76, 0.76, 0.28)), (1.00, (0.91, 0.89, 0.46))],
	"deep":   [(0.00, (0.03, 0.08, 0.06)), (0.15, (0.07, 0.13, 0.08)), (0.35, (0.13, 0.22, 0.10)), (0.55, (0.23, 0.33, 0.13)),
				(0.75, (0.38, 0.47, 0.18)), (0.90, (0.57, 0.61, 0.26)), (1.00, (0.75, 0.76, 0.42))],
	"straw":  [(0.00, (0.13, 0.11, 0.05)), (0.15, (0.26, 0.20, 0.07)), (0.35, (0.48, 0.36, 0.11)), (0.55, (0.68, 0.52, 0.17)),
				(0.75, (0.84, 0.68, 0.27)), (0.90, (0.93, 0.80, 0.42)), (1.00, (0.98, 0.90, 0.62))],
	"white":  [(0.00, (0.35, 0.40, 0.42)), (0.35, (0.66, 0.70, 0.72)), (0.65, (0.90, 0.89, 0.86)), (1.00, (1.00, 0.98, 0.93))],
	"yellow": [(0.00, (0.42, 0.26, 0.04)), (0.35, (0.78, 0.53, 0.06)), (0.65, (0.95, 0.76, 0.13)), (1.00, (1.00, 0.91, 0.38))],
	"blue":   [(0.00, (0.24, 0.32, 0.46)), (0.35, (0.46, 0.58, 0.76)), (0.65, (0.68, 0.79, 0.92)), (1.00, (0.93, 0.96, 1.00))],
	"pink":   [(0.00, (0.45, 0.18, 0.26)), (0.35, (0.80, 0.40, 0.50)), (0.65, (0.95, 0.62, 0.68)), (1.00, (1.00, 0.86, 0.87))],
	"middle": [(0.00, (0.45, 0.22, 0.02)), (0.50, (0.88, 0.55, 0.05)), (1.00, (1.00, 0.82, 0.22))],
	"violet": [(0.00, (0.10, 0.07, 0.20)), (0.20, (0.22, 0.16, 0.39)), (0.45, (0.41, 0.30, 0.60)), (0.70, (0.62, 0.46, 0.76)),
				(0.88, (0.81, 0.65, 0.89)), (1.00, (0.95, 0.84, 0.98))],
	"lilac":  [(0.00, (0.17, 0.09, 0.22)), (0.20, (0.34, 0.20, 0.42)), (0.45, (0.58, 0.38, 0.65)), (0.70, (0.78, 0.55, 0.80)),
				(0.88, (0.90, 0.73, 0.90)), (1.00, (0.99, 0.89, 0.97))],
	"crown":  [(0.00, (0.11, 0.07, 0.03)), (0.15, (0.23, 0.15, 0.04)), (0.35, (0.46, 0.30, 0.07)), (0.55, (0.71, 0.48, 0.10)),
				(0.75, (0.89, 0.67, 0.16)), (0.90, (0.97, 0.82, 0.29)), (1.00, (1.00, 0.93, 0.50))],
	"bark":   [(0.00, (0.07, 0.06, 0.05)), (0.25, (0.17, 0.13, 0.10)), (0.50, (0.32, 0.24, 0.17)), (0.75, (0.52, 0.40, 0.27)),
				(1.00, (0.76, 0.62, 0.44))],
	"rush":   [(0.00, (0.06, 0.09, 0.05)), (0.25, (0.17, 0.21, 0.08)), (0.50, (0.33, 0.37, 0.12)), (0.75, (0.56, 0.55, 0.19)),
				(1.00, (0.83, 0.77, 0.36))],
	"cattail": [(0.00, (0.10, 0.06, 0.04)), (0.50, (0.33, 0.19, 0.10)), (1.00, (0.60, 0.40, 0.22))],
	"coral":  [(0.00, (0.23, 0.08, 0.11)), (0.20, (0.44, 0.16, 0.18)), (0.45, (0.72, 0.29, 0.27)), (0.70, (0.90, 0.45, 0.39)),
				(0.88, (0.97, 0.67, 0.60)), (1.00, (1.00, 0.90, 0.86))],
	"rose":   [(0.00, (0.22, 0.08, 0.16)), (0.20, (0.44, 0.17, 0.27)), (0.45, (0.71, 0.30, 0.40)), (0.70, (0.88, 0.47, 0.54)),
				(0.88, (0.96, 0.69, 0.72)), (1.00, (1.00, 0.91, 0.91))],
	"fan":    [(0.00, (0.17, 0.08, 0.22)), (0.25, (0.38, 0.17, 0.42)), (0.50, (0.63, 0.31, 0.61)), (0.75, (0.83, 0.50, 0.75)),
				(1.00, (0.98, 0.80, 0.93))],
	"sponge": [(0.00, (0.17, 0.10, 0.05)), (0.25, (0.45, 0.29, 0.08)), (0.50, (0.74, 0.54, 0.14)), (0.75, (0.92, 0.76, 0.28)),
				(1.00, (1.00, 0.92, 0.58))],
	"plate":  [(0.00, (0.03, 0.14, 0.17)), (0.25, (0.06, 0.32, 0.34)), (0.50, (0.13, 0.54, 0.52)), (0.75, (0.38, 0.75, 0.68)),
				(1.00, (0.80, 0.93, 0.83))],
	"cream":  [(0.00, (0.28, 0.22, 0.18)), (0.35, (0.62, 0.52, 0.42)), (0.70, (0.88, 0.79, 0.65)), (1.00, (1.00, 0.95, 0.84))],
	"kelp":   [(0.00, (0.09, 0.08, 0.03)), (0.25, (0.27, 0.21, 0.05)), (0.50, (0.50, 0.40, 0.08)), (0.75, (0.72, 0.61, 0.13)),
				(1.00, (0.92, 0.84, 0.35))],
	"weed":   [(0.00, (0.02, 0.09, 0.08)), (0.25, (0.06, 0.20, 0.13)), (0.50, (0.13, 0.34, 0.17)), (0.75, (0.29, 0.51, 0.22)),
				(1.00, (0.58, 0.72, 0.34))],
}

# what a surface facing the noon sun of the game looks like on screen, for a given paint value
_PAINT = [0.0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00]
_SEEN = [0.0, 0.055, 0.102, 0.218, 0.348, 0.474, 0.600, 0.692, 0.771, 0.833, 0.886, 0.925]

# leaves, blades, petals: the wind shader. Wood, coral and sponge keep still.
kit.PAL["leaf"] = ((0.40, 0.42, 0.14), 0.85, 0.0, None, 0, 0.0)
kit.PAL["bark"] = ((0.32, 0.24, 0.17), 0.92, 0.0, None, 0, 0.0)
kit.PAL["reef"] = ((0.80, 0.42, 0.38), 0.62, 0.0, None, 0, 0.0)


def unlight(x):
	if x >= _SEEN[-1]:
		return 1.0
	for i in range(len(_SEEN) - 1):
		if x <= _SEEN[i + 1]:
			k = (x - _SEEN[i]) / (_SEEN[i + 1] - _SEEN[i])
			return _PAINT[i] + (_PAINT[i + 1] - _PAINT[i]) * k
	return 1.0


def paint_for(c):
	"""the paint that shows as colour c in the sun: undoes the game's extra saturation, then its light curve"""
	m = sum(c) / 3
	return [unlight(clamp(m + (x - m) / 1.12)) for x in c]


def ramp(name, t):
	st = RAMPS[name]
	t = max(0.0, min(1.0, t))
	for i in range(len(st) - 1):
		if t <= st[i + 1][0]:
			k = (t - st[i][0]) / (st[i + 1][0] - st[i][0])
			a, b = st[i][1], st[i + 1][1]
			return [a[j] + (b[j] - a[j]) * k for j in range(3)]
	return list(st[-1][1])


def mix(a, b, k):
	return a + (b - a) * k


def clamp(x, a=0.0, b=1.0):
	return max(a, min(b, x))


def smooth(a, b, x):
	t = clamp((x - a) / (b - a))
	return t * t * (3 - 2 * t)


def unit(v, other=None):
	v = Vector(v)
	return v.normalized() if v.length > 1e-6 else Vector(other or UP)


def around(axis, ang, tilt):
	"""a direction leaning `tilt` radians away from an axis, at angle `ang` round it"""
	axis = unit(axis)
	ref = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0))
	a = axis.cross(ref).normalized()
	b = axis.cross(a)
	return (axis * math.cos(tilt) + (a * math.cos(ang) + b * math.sin(ang)) * math.sin(tilt)).normalized()


class Plant:
	def __init__(self, name, seed):
		self.name = name
		self.R = random.Random(seed)
		self.pos, self.nrm, self.tone, self.ramp, self.sway, self.group = [], [], [], [], [], []
		self.tris = []
		self.mats = []
		self.groups = 0
		self.shade = 0.75       # how strongly buried parts darken
		self.reach = 0.3        # how far away something still casts shade, metres
		self.keep = {}          # group -> how much of the shade it takes (1 = all)
		self.hue = {}           # group -> a shift towards red (+) or green (-)
		self.motley = 0.05      # how much that varies from leaf to leaf

	def rnd(self, a, b):
		return self.R.uniform(a, b)

	def new_group(self, keep=1.0):
		self.groups += 1
		self.keep[self.groups] = keep
		self.hue[self.groups] = self.rnd(-self.motley, self.motley)
		return self.groups

	def vert(self, p, n, tone, ramp_, sway, group):
		self.pos.append(Vector(p))
		self.nrm.append(unit(n))
		self.tone.append(tone)
		self.ramp.append(ramp_)
		self.sway.append(sway)
		self.group.append(group)
		return len(self.pos) - 1

	def tri(self, a, b, c, mat="leaf"):
		if mat not in self.mats:
			self.mats.append(mat)
		self.tris.append((a, b, c, self.mats.index(mat)))

	# ------------------------------------------------------------ leaves

	def leaf(self, root, d, length, width, ramp_, tone, n, up=UP, droop=0.2, fold=0.3, widest=0.42, sway=(0.0, 0.0), side=0.07,
			own=0.25, tris=2, keep=1.0):
		"""one leaf folded along its middle, 2 or 4 triangles. d = where it points, n = the clump's normal here, tone = (root, tip),
		droop = how far it hangs over its length, side = how different the two halves are painted, own = how much of its own facing it keeps."""
		d = unit(d)
		s = d.cross(Vector(up))
		s = s.normalized() if s.length > 0.05 else d.cross(Vector((1, 0, 0))).normalized()
		u = s.cross(d).normalized()
		root = Vector(root)

		def rib(t):
			return root + d * (length * t) - UP * (droop * length * t * t)

		m = rib(widest)
		tip = rib(1.0)
		L = m - s * (width / 2) + u * (fold * width / 2)
		R = m + s * (width / 2) + u * (fold * width / 2)
		g = self.new_group(keep)
		w0, w1 = sway
		t0, t1 = tone
		tm = mix(t0, t1, 0.6)
		flip = 1 if self.R.random() < 0.5 else -1
		for sg, E in ((-1, L), (1, R)):
			fn = (E - root).cross(tip - root) * sg
			if fn.dot(u) < 0:
				fn = -fn
			nn = unit(Vector(n) * (1 - own) + unit(fn) * own)
			dt = side * sg * flip
			a = self.vert(root, nn, t0 + dt * 0.4, ramp_, w0, g)
			e = self.vert(E, nn, tm + dt, ramp_, mix(w0, w1, 0.5), g)
			b = self.vert(tip, nn, t1 + dt * 0.7, ramp_, w1, g)
			if tris >= 4:
				c = self.vert(m, nn, tm - 0.05 + dt * 0.5, ramp_, mix(w0, w1, 0.45), g)
				if sg > 0:
					self.tri(a, e, c)
					self.tri(c, e, b)
				else:
					self.tri(a, c, e)
					self.tri(c, b, e)
			elif sg > 0:
				self.tri(a, e, b)
			else:
				self.tri(a, b, e)
		return tip

	def big_leaf(self, root, d, length, width, ramp_, tone, n, droop=0.35, fold=0.35, sway=(0.05, 0.3), rib=0.16, wave=0.05, own=0.4, curl=0.0):
		"""a broad leaf with a pale middle rib and a lighter rim, 10 triangles"""
		d = unit(d)
		s = unit(d.cross(UP), (1, 0, 0))
		u = s.cross(d).normalized()
		root = Vector(root)
		pt = lambda t: root + d * (length * t) - UP * (droop * length * t * t) + UP * (curl * length * t * (1 - t))
		stops = [(0.0, 0.10), (0.28, 0.86), (0.60, 1.0), (1.0, 0.0)]
		t0, t1 = tone
		g = self.new_group()
		flip = 1 if self.R.random() < 0.5 else -1
		for sg in (-1, 1):
			prev = None
			for i, (t, w) in enumerate(stops):
				p = pt(t)
				k = mix(t0, t1, t ** 0.8)
				sw = mix(sway[0], sway[1], t * t)
				e = p + s * (sg * width / 2 * w) + u * (fold * width / 2 * w) + UP * self.rnd(-wave, wave) * width
				fn = unit(Vector(n) * (1 - own) + unit(u - s * sg * fold) * own)
				dt = 0.06 * sg * flip
				a = self.vert(p, fn, k + rib * (1 - t * 0.6), ramp_, sw, g)
				if i == len(stops) - 1:
					self.tri(*((prev[0], prev[1], a) if sg > 0 else (prev[0], a, prev[1])))
					break
				b = self.vert(e, fn, k + dt + 0.10 * t, ramp_, sw, g)
				if prev:
					q = [prev[0], prev[1], b, a]
					if sg < 0:
						q.reverse()
						self.tri(q[0], q[1], q[2])
						self.tri(q[0], q[2], q[3])
					else:
						self.tri(q[0], q[1], q[2])
						self.tri(q[0], q[2], q[3])
				prev = (a, b)

	def tuft(self, c, axis, r, n, ramp_, tone, normal, dome=0.45, ragged=0.28, sway=(0.02, 0.08), keep=1.0, round_=0.6, drop=0.15):
		"""a soft dab: a little ragged umbrella of n triangles, palest on its crown. Overlapping by the dozen they make moss
		and the clouds of a tree. tone = (crown, rim)"""
		axis = unit(axis)
		c = Vector(c)
		normal = unit(normal)
		g = self.new_group(keep)
		ph = self.rnd(0, 6.28)
		top = self.vert(c + axis * r * dome, normal, tone[0], ramp_, mix(sway[0], sway[1], 0.5), g)
		ring = []
		for i in range(n):
			d = around(axis, ph + 2 * math.pi * (i + self.rnd(-0.22, 0.22)) / n, math.pi / 2)
			k = 1 + (ragged if i % 2 else -ragged) * self.rnd(0.5, 1.3)
			ring.append(self.vert(c + d * r * k - axis * r * drop * k, normal + d * round_, tone[1] + self.rnd(-0.05, 0.05), ramp_, sway[1], g))
		for i in range(n):
			self.tri(top, ring[i], ring[(i + 1) % n])

	def star(self, c, axis, r, ramp_, tone, normal, count=5, sway=(0.03, 0.09)):
		"""a small spray of pointed leaves lying open on the moss"""
		self.rosette(c, axis, count, r, r * 0.46, ramp_, tone, lambda q: normal, spread=(56, 84), droop=0.10, sway=sway, jitter=0.04, off=0.0, side=0.05, own=0.1)

	def strand(self, root, d, length, width, ramp_, tone, n, tip_n=None, sway=(0.0, 0.0), lift=0.0, keep=1.0, up=None):
		"""a lock of moss: one triangle, wide at the root so that it melts into what it grows on"""
		d = unit(d)
		n = unit(n)
		s = unit(d.cross(Vector(up) if up is not None else n), (1, 0, 0))
		root = Vector(root)
		g = self.new_group(keep)
		dt = self.rnd(-0.06, 0.06)
		a = self.vert(root - s * width / 2, n - s * 0.25, tone[0] - dt, ramp_, sway[0], g)
		b = self.vert(root + s * width / 2, n + s * 0.25, tone[0] + dt, ramp_, sway[0], g)
		c = self.vert(root + d * length + n * lift, tip_n if tip_n is not None else n, tone[1], ramp_, sway[1], g)
		self.tri(a, b, c)

	def blade(self, root, d, length, width, ramp_, tone, n, segs=3, droop=0.5, sway=(0.0, 0.6), twist=0.0, crease=0.0, side=0.07,
			keep=1.0, belly=0.3, out=0.35, swing=0.0):
		"""a curved, tapering ribbon: grass, rushes, sea weed. The curve falls away with the square of the way along. With a crease
		the blade is folded along its middle and the two halves are painted light and dark."""
		d = unit(d)
		o = Vector((d.x, d.y, 0))
		if o.length < 0.02:
			a = self.rnd(0, 6.28)
			o = Vector((math.cos(a), math.sin(a), 0))
		o.normalize()
		s = UP.cross(o).normalized()
		root = Vector(root)
		g = self.new_group(keep)
		dt = side * (1 if self.R.random() < 0.5 else -1)
		phase = self.rnd(0, 6.28)
		prev = None
		p = root
		for i in range(segs + 1):
			t = i / segs
			p = root + d * (length * t) + (o * out - UP) * (droop * length * t * t) + s * (swing * length * t * math.sin(phase + t * 5))
			w = width * 0.5 * mix(0.62, 1.0, smooth(0.0, belly, t)) * (1 - t ** 2.0)
			q = Quaternion(d, twist * t)
			sd = q @ s
			face = unit(sd.cross(d))
			if face.z < 0:
				face = -face
			tn = mix(tone[0], tone[1], t ** 0.75)
			sw = mix(sway[0], sway[1], t ** 1.4)
			if crease <= 0:
				if i == segs:
					self.tri(prev[0], prev[1], self.vert(p, n, tn, ramp_, sw, g))
				else:
					a = self.vert(p - sd * w, n, tn - dt, ramp_, sw, g)
					b = self.vert(p + sd * w, n, tn + dt, ramp_, sw, g)
					if prev:
						self.tri(prev[0], prev[1], b)
						self.tri(prev[0], b, a)
					prev = (a, b)
			else:
				ring = []
				for sg in (-1, 1):
					nn = unit(Vector(n) - sd * sg * 0.35)
					if i == segs:
						ring.append(self.vert(p, nn, tn + dt * sg, ramp_, sw, g))
					else:
						ring.append(self.vert(p + sd * sg * w + face * (crease * w), nn, tn + dt * sg + 0.04, ramp_, sw, g))
						ring.append(self.vert(p, nn, tn + dt * sg - 0.05, ramp_, sw, g))
				if prev:
					if i == segs:
						self.tri(prev[0], prev[1], ring[0])
						self.tri(prev[3], prev[2], ring[1])
					else:
						self.tri(prev[0], prev[1], ring[1])
						self.tri(prev[0], ring[1], ring[0])
						self.tri(prev[3], prev[2], ring[2])
						self.tri(prev[3], ring[2], ring[3])
				prev = ring
		return p

	def rosette(self, c, axis, count, length, width, ramp_, tone, normal, spread=(15, 80), droop=0.25, sway=(0.1, 0.2), fold=0.3,
			tris=2, jitter=0.10, off=0.02, side=0.07, own=0.25, widest=0.42, phase=None, keep=1.0):
		"""leaves round an axis: inner leaves stand up, outer ones lie flat. normal(p) gives the clump's normal"""
		ph = self.rnd(0, 6.28) if phase is None else phase
		c = Vector(c)
		for i in range(count):
			k = (i + 0.5) / count
			tilt = math.radians(mix(spread[0], spread[1], k ** 0.8) + self.rnd(-8, 8))
			d = around(axis, ph + i * GOLDEN + self.rnd(-0.15, 0.15), tilt)
			ln = length * self.rnd(0.82, 1.15) * mix(0.78, 1.05, k)
			root = c + d * off
			j = self.rnd(-jitter, jitter)
			self.leaf(root, d, ln, width * self.rnd(0.88, 1.12), ramp_, (tone[0] + j * 0.5, tone[1] + j), normal(root + d * ln * 0.6),
				up=axis, droop=droop, fold=fold, sway=sway, tris=tris, side=side, own=own, widest=widest, keep=keep)

	def spray(self, root, d, length, pairs, leaf, width, ramp_, tone, normal, droop=0.35, sway=(0.05, 0.3), up=UP, open_=(68, 30), roof=0.25,
			side=0.07, first=0.10, jitter=0.05, own=0.3, taper=0.45, tip=1.0, keep=1.0):
		"""a leafy twig or a fern frond: pairs of leaves along a curve and one at the end, sloping down like a roof on both sides"""
		d = unit(d)
		s = unit(d.cross(Vector(up)), (1, 0, 0))
		root = Vector(root)
		pt = lambda t: root + d * (length * t) - UP * (droop * length * t * t)
		j0 = self.rnd(-jitter, jitter)
		for i in range(pairs + 1):
			t = first + (1 - first) * (i / pairs) * 0.86 if pairs else 0.5
			p = pt(t)
			f = unit(pt(min(1.0, t + 0.05)) - pt(max(0.0, t - 0.05)))
			u = unit(s.cross(f))
			sw = mix(sway[0], sway[1], t * t)
			tn = mix(tone[0], tone[1], t ** 0.8) + j0
			size = leaf * mix(0.72, 1.0, smooth(0.0, 0.35, t)) * mix(1.0, taper, smooth(0.45, 1.0, t))
			if i == pairs:
				q = p + f * leaf * 0.5
				self.leaf(p, f - u * 0.15, leaf * 0.85 * tip, width, ramp_, (tn, tn + 0.16), normal(q), up=u, droop=0.1, sway=(sw, sw + 0.04), side=side, own=own, keep=keep)
				break
			for sg in (-1, 1):
				a = math.radians(mix(open_[0], open_[1], t) + self.rnd(-6, 6))
				ld = unit(f * math.cos(a) + s * sg * math.sin(a) - u * roof)
				j = self.rnd(-jitter, jitter)
				self.leaf(p, ld, size * self.rnd(0.9, 1.1), width * mix(1.0, 0.8, t), ramp_, (tn - 0.10 + j, tn + 0.12 + j), normal(p + ld * size * 0.6),
					up=u, droop=0.15, sway=(sw, sw + 0.05), side=side, own=own, keep=keep)
		return pt(1.0)

	# ------------------------------------------------------------ solid parts

	def tube(self, pts, radii, n=6, ramp_="bark", tone=(0.3, 0.6), mat="bark", sway=(0.0, 0.0), cap=True, ridge=0.0, lit=0.35, keep=1.0,
			round_=0.0, twist=0.0, furrow=0.10):
		"""a stem along points. Its top side is painted lighter by `lit`. ridge gives it bark: every second edge stands out and is
		painted paler, the ones between are dark furrows, and twist winds them round the stem (radians from end to end)."""
		pts = [Vector(p) for p in pts]
		g = self.new_group(keep)
		rings = []
		a = None
		m = len(pts)
		for i, p in enumerate(pts):
			t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)])
			t = unit(t)
			if a is None:
				ref = UP if abs(t.dot(UP)) < 0.9 else Vector((1, 0, 0))
				a = t.cross(ref).normalized()
			a = unit(a - t * a.dot(t), (1, 0, 0))
			b = t.cross(a)
			k = i / (m - 1)
			ring = []
			for j in range(n):
				ang = 2 * math.pi * j / n + twist * k
				o = a * math.cos(ang) + b * math.sin(ang)
				r = radii[i] * (1 + (ridge if j % 2 else -ridge))
				tn = mix(tone[0], tone[1], k) + lit * (o.z * 0.5) + ((furrow if j % 2 else -furrow) if ridge else 0.0)
				ring.append(self.vert(p + o * r, o, tn, ramp_, mix(sway[0], sway[1], k), g))
			rings.append(ring)
		for i in range(m - 1):
			A, B = rings[i], rings[i + 1]
			for j in range(n):
				j2 = (j + 1) % n
				self.tri(A[j], A[j2], B[j2], mat)
				self.tri(A[j], B[j2], B[j], mat)
		if cap:
			t = unit(pts[-1] - pts[-2])
			c = self.vert(pts[-1] + t * radii[-1] * (0.4 + round_), t, tone[1] + lit * t.z * 0.5 + 0.06, ramp_, sway[1], g)
			for j in range(n):
				self.tri(rings[-1][j], rings[-1][(j + 1) % n], c, mat)
		return pts[-1]

	def blob(self, c, r, ramp_, tone, seg=8, rings=3, sway=0.05, bump=0.12, low=-0.2, keep=0.6, mat="leaf"):
		"""the dark heart of a clump: a lumpy half ball that stops you seeing the ground through the leaves"""
		c = Vector(c)
		r = Vector(r)
		g = self.new_group(keep)
		top = self.vert(c + Vector((0, 0, r.z)), UP, tone[1], ramp_, sway, g)
		prev = None
		for i in range(1, rings + 1):
			el = mix(math.pi / 2, math.asin(low), i / rings)
			ring = []
			for j in range(seg):
				a = 2 * math.pi * (j + 0.5 * (i % 2)) / seg
				d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
				k = 1 + self.rnd(-bump, bump)
				ring.append(self.vert(c + Vector((d.x * r.x, d.y * r.y, d.z * r.z)) * k, unit(d + UP * 0.3), mix(tone[0], tone[1], clamp(math.sin(el))), ramp_, sway, g))
			for j in range(seg):
				j2 = (j + 1) % seg
				if prev is None:
					self.tri(top, ring[j], ring[j2], mat)
				else:
					self.tri(prev[j], ring[j], ring[j2], mat)
					self.tri(prev[j], ring[j2], prev[j2], mat)
			prev = ring

	# ------------------------------------------------------------ painting and export

	def paint(self, rays=20):
		"""shade: how much of the sky each leaf sees through the rest of the plant"""
		bvh = BVHTree.FromPolygons(self.pos, [t[:3] for t in self.tris])
		dirs = []
		for i in range(rays):
			z = 1 - (i + 0.5) / rays * 1.15
			r = math.sqrt(max(0.0, 1 - z * z))
			dirs.append(Vector((math.cos(GOLDEN * i) * r, math.sin(GOLDEN * i) * r, z)))
		seen = []
		for p, n in zip(self.pos, self.nrm):
			# mostly the open sky, partly the clump's own outward side
			ax = unit(n + UP * 0.6)
			q = UP.rotation_difference(ax)
			hit = 0.0
			for d in dirs:
				w = q @ d
				loc, _, _, dist = bvh.ray_cast(p + ax * 0.012, w, self.reach)
				if loc is not None:
					hit += 1.0 - 0.7 * dist / self.reach
			seen.append(1.0 - hit / rays)
		mean, cnt = {}, {}
		for g, s in zip(self.group, seen):
			mean[g] = mean.get(g, 0.0) + s
			cnt[g] = cnt.get(g, 0) + 1
		cols = []
		for i in range(len(self.pos)):
			g = self.group[i]
			s = 0.45 * seen[i] + 0.55 * mean[g] / cnt[g]
			k = self.shade * self.keep[g]
			t = self.tone[i] * (1 - k * (1 - s)) - 0.06 * k * (1 - s)
			c = ramp(self.ramp[i], t)
			c[0] *= 1 + self.hue[g]
			c[1] *= 1 - self.hue[g] * 0.35
			cols.append((*paint_for(c), clamp(self.sway[i], 0.0, 0.95)))
		return cols

	def finish(self, hang=False):
		cols = self.paint()
		me = bpy.data.meshes.new(self.name)
		me.from_pydata(self.pos, [], [t[:3] for t in self.tris])
		for m in self.mats:
			me.materials.append(kit.material(m))
		me.polygons.foreach_set("material_index", [t[3] for t in self.tris])
		me.polygons.foreach_set("use_smooth", [True] * len(self.tris))
		ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
		me.color_attributes.active_color = ca
		for li, lp in enumerate(me.loops):
			ca.data[li].color_srgb = cols[lp.vertex_index]
		me.normals_split_custom_set_from_vertices([tuple(n) for n in self.nrm])
		ob = bpy.data.objects.new(self.name, me)
		bpy.context.scene.collection.objects.link(ob)
		path = os.path.join(kit.OUT, self.name + ".glb")
		bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True,
			export_apply=False, export_animations=False, export_texcoords=False)
		hs = [p.z for p in self.pos]
		if hang:
			h = -min(hs)
			r = max(abs(p.x) for p in self.pos)
		else:
			h = max(hs)
			r = sorted(math.hypot(p.x, p.y) for p in self.pos)[int(len(self.pos) * 0.97)]
		return {"h": round(h, 2), "r": round(r, 2), "tris": len(self.tris), "hang": hang}


# ---------------------------------------------------------------- moss

def nz(*p):
	return noise.noise(Vector(p + (0.0,) * (3 - len(p))) if len(p) < 3 else Vector(p))


def scatter(P, count, pick, ok=None, tries=14):
	"""evenly spread random points: each new one is the best of a few tries, the one furthest from the others"""
	pts = []
	for i in range(count):
		best, bd = None, -1.0
		for _ in range(tries):
			q = pick()
			if ok and not ok(q):
				continue
			d = min(((q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2 for r in pts), default=1e9)
			if d > bd:
				best, bd = q, d
		if best:
			pts.append(best)
	return pts


def moss(name, seed, w, h, locks, stars, ramp_="moss", seg=12, rings=(0.34, 0.64, 0.86, 1.0), size=0.068):
	"""a cushion: a low lumpy body under short combed locks, gold on its humps and olive in its hollows, with a ragged edge"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.42, 0.09
	P.motley = 0.035
	o = seed * 3.7
	big = max(w, 0.6)
	edge = lambda a: w * 0.43 * (1 + 0.34 * nz(math.cos(a) * 1.3 + o, math.sin(a) * 1.3))
	lump = lambda x, y: nz(x * 4.6 / big + o, y * 4.6 / big, 3.0) * 0.62 + nz(x * 9.0, y * 9.0 + o, 7.0) * 0.22

	def out(x, y):
		return math.hypot(x, y) / edge(math.atan2(y, x))

	def high(x, y):
		return h * 0.72 * max(0.0, 1 - out(x, y) ** 2.4) * (1 + 1.2 * lump(x, y)) - 0.012

	def normal(x, y, k=1.3):
		e = 0.03
		return unit((-(high(x + e, y) - high(x - e, y)) / (2 * e) * k, -(high(x, y + e) - high(x, y - e)) / (2 * e) * k, 1.0))

	def tone(x, y):
		return clamp(0.70 + 0.62 * lump(x, y), 0.44, 0.90) - 0.22 * smooth(0.60, 1.05, out(x, y))

	g = P.new_group(0.7)
	mid = P.vert((0, 0, high(0, 0)), normal(0, 0), tone(0, 0) - 0.06, ramp_, 0.02, g)
	prev = None
	for i, k in enumerate(rings):
		ring = []
		for j in range(seg):
			a = 2 * math.pi * (j + (0.5 if i % 2 else 0)) / seg
			r = edge(a) * k * (1 + P.rnd(-0.03, 0.03))
			x, y = math.cos(a) * r, math.sin(a) * r
			ring.append(P.vert((x, y, high(x, y) if k < 1 else -0.03), normal(x * 0.97, y * 0.97), tone(x, y) - (0.20 if k == 1 else 0.06), ramp_, 0.02, g))
		for j in range(seg):
			j2 = (j + 1) % seg
			if prev is None:
				P.tri(mid, ring[j], ring[j2])
			else:
				P.tri(prev[j], ring[j], ring[j2])
				P.tri(prev[j], ring[j2], prev[j2])
		prev = ring

	def spot(far):
		a = P.rnd(0, 2 * math.pi)
		r = edge(a) * math.sqrt(P.rnd(far[0], far[1]))
		return (math.cos(a) * r, math.sin(a) * r)

	# short locks combed downhill, hardly lighter than the body they grow from: together they are velvet. Only the ragged
	# edge stands out from the ground.
	for x, y in sorted(scatter(P, locks, lambda: spot((0.0, 1.02))), key=lambda q: -out(*q)):
		n = normal(x, y)
		k = out(x, y)
		rim = smooth(0.62, 0.95, k)
		away = unit((x, y, 0), (1, 0, 0))
		comb = Vector((n.x, n.y, 0)) * 1.4 + away * (0.35 + 0.8 * k) + Vector((P.rnd(-1, 1), P.rnd(-1, 1), 0)) * 0.42
		t = tone(x, y) + P.rnd(-0.05, 0.05)
		P.strand((x, y, max(high(x, y), -0.004) - 0.004), unit(unit(comb) + n * mix(0.42, 0.22, rim)), size * P.rnd(0.95, 1.35), size * P.rnd(0.75, 0.98), ramp_, (t - 0.03, t + P.rnd(0.02, 0.12) + 0.03 * rim), n,
			unit(n + UP * 0.4), sway=(0.02, 0.10))
	# a few golden stars on the humps
	for x, y in scatter(P, stars, lambda: spot((0.0, 0.66))):
		n = normal(x, y)
		t = tone(x, y)
		P.star((x, y, high(x, y) + 0.010), unit(n + Vector((P.rnd(-1, 1), P.rnd(-1, 1), 0)) * 0.3), size * P.rnd(1.05, 1.5), ramp_, (t + 0.02, t + 0.20), n)
	return P.finish()


# ---------------------------------------------------------------- drapes

def drape(name, seed, w, tongues, short, locks, stars, ramp_="moss", cols=14, rows=(0.12, 0.34, 0.62, 0.86, 1.0), hem=0.20):
	"""moss spilling over a rim. The rim is the line y = 0, z = 0; the rock face falls away in front of it, 10 degrees outwards.
	One thick mat runs from the cushion on top over the lip and down in tongues of even width with ragged ends:
	(middle, width, length, how far it wanders sideways). hem = how far the mat hangs between the tongues."""
	P = Plant(name, seed)
	P.shade, P.reach = 0.50, 0.12
	P.motley = 0.035
	slope = math.tan(math.radians(10))
	o = seed * 1.9
	half = w / 2

	def tongue(x):
		"""how long the mat hangs here, how near the middle of a tongue we are, and how far that tongue wanders"""
		best, k, wander = hem * (1 + 0.9 * nz(x * 5 + o, 0.3)), 0.0, 0.0
		for xm, tw, ln, side in tongues:
			u = abs(x - xm) / (tw / 2)
			if u < 1:
				q = (1 - u ** 3.2) * (1 + 0.16 * nz(x * 13 + o, 4.4))
				if ln * q > best:
					best, wander = ln * q, side
				k = max(k, 1 - u ** 2)
		return best * mix(0.35, 1.0, smooth(1.0, 0.84, abs(x) / half)), k, wander

	def top(x):
		return (0.112 + 0.06 * nz(x * 4.0 + o, 1.7)) * mix(0.25, 1.0, smooth(1.0, 0.72, abs(x) / half))

	def back(x):
		return (0.26 + 0.12 * nz(x * 3.0 + o, 5.1)) * mix(0.35, 1.0, smooth(1.0, 0.7, abs(x) / half))

	def at(x, v):
		"""v 0..1 = from the back edge over the cushion to the lip, 1..2 = down the face to the end of the tongue"""
		L, k, wander = tongue(x)
		if v <= 1:
			y = mix(back(x), -0.095, v ** 0.9)
			return Vector((x, y, top(x) * math.sin(math.pi * 1.06 * v ** 0.85) - 0.012 * (1 - v)))
		d = (v - 1) * L
		# thick at the lip, thinner below, with bulges where one shelf of moss hangs over the next
		off = mix(0.095, 0.025 + 0.060 * k, smooth(0.0, 0.30, d)) * (1 + 0.35 * nz(x * 5 + o, d * 4.5)) * mix(1.0, 0.5, smooth(1.6, 2.0, v))
		return Vector((x + (wander * d + 0.045 * nz(d * 2.4 + o, x * 1.2)) * smooth(0.05, 0.6, d), -d * slope - off, -0.022 - d))

	def normal(x, v):
		e = 0.025
		a = at(min(x + e, half), v) - at(max(x - e, -half), v)
		b = at(x, min(v + 0.04, 2.0)) - at(x, max(v - 0.04, 0.0))
		n = b.cross(a)
		if n.length < 1e-7:
			return unit((0, -1, 0.6))
		n.normalize()
		if v > 0.9:
			if n.y > 0:
				n = -n
			# rounder than it is, so that every tongue has a lit side and a dark side
			n = unit(n + Vector(((tongue(x)[1] - tongue(min(x + 0.04, half))[1]) * 3.0, 0, 0)) + UP * 0.35)
		elif n.z < 0:
			n = -n
		return n

	def tone(x, v):
		L, k, _ = tongue(x)
		spot = nz(x * 6 + o, v * 2.6) * 0.22 + nz(x * 15, v * 5 + o) * 0.07
		if v <= 1:
			return mix(0.48, 0.82, smooth(0.1, 0.68, v)) + spot * 0.7
		d = (v - 1) * L
		return mix(0.82, 0.44, smooth(0.0, 0.42, d)) - 0.12 * smooth(0.45, 1.2, d) + 0.07 * (1 - k) * smooth(0.1, 0.3, d) + spot * mix(0.7, 1.1, smooth(0.0, 0.3, d))

	g = P.new_group(0.8)
	vs = [0.0, 0.34, 0.70] + [1 + r for r in rows]
	xs = [-half + w * i / (cols - 1) for i in range(cols)]
	grid = []
	for v in vs:
		grid.append([P.vert(at(x, v), normal(x, v), tone(x, v) - mix(0.06, 0.14, smooth(1.0, 1.4, v)) - (0.12 if v == 0 else 0), ramp_, 0.02 if v < 1 else mix(0.02, 0.08, v - 1), g) for x in xs])
	for i in range(len(vs) - 1):
		for j in range(cols - 1):
			a, b, c, d = grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]
			if (P.pos[a] - P.pos[c]).length < (P.pos[b] - P.pos[d]).length:
				P.tri(a, b, c)
				P.tri(a, c, d)
			else:
				P.tri(a, b, d)
				P.tri(b, c, d)

	# short locks over the cushion, combed towards the lip
	def crest():
		x = P.rnd(-half, half) * 0.98
		return (x, P.R.random() * mix(0.45, 1.0, smooth(1.0, 0.8, abs(x) / half)))

	for x, q in sorted(scatter(P, short, crest), key=lambda p: -p[1]):
		v = mix(0.03, 1.06, q)
		n = normal(x, v)
		down = unit(at(x, min(v + 0.05, 2.0)) - at(x, max(v - 0.05, 0.0)), (0, -1, 0)) * (-1 if v < 0.22 else 1)
		t = tone(x, v) + P.rnd(-0.05, 0.05)
		P.strand(at(x, v) - n * 0.004, unit(down + Vector((P.rnd(-0.5, 0.5) + nz(x * 5 + o, 2.2) * 0.6, 0, 0)) + n * P.rnd(0.18, 0.42)), P.rnd(0.070, 0.105), P.rnd(0.052, 0.070), ramp_, (t - 0.03, t + P.rnd(0.02, 0.13)), n,
			unit(n + UP * 0.4), sway=(0.02, 0.10))
	for x, q in scatter(P, stars, crest):
		v = mix(0.45, 1.05, q)
		n = normal(x, v)
		t = tone(x, v)
		P.star(at(x, v) + n * 0.010, unit(n + Vector((P.rnd(-0.3, 0.3), -0.3, 0))), P.rnd(0.075, 0.105), ramp_, (t + 0.02, t + 0.20), n)

	# locks hanging from the lip down, laid from the bottom up so that each row covers the roots of the one below
	cells = []
	for i in range(240):
		x = -half + w * (i + 0.5) / 240
		cells.append((x, tongue(x)[0]))
	tot = sum(c[1] for c in cells)

	def pick():
		q = P.R.random() * tot
		for x, m in cells:
			if q < m:
				return (x + P.rnd(-0.003, 0.003) * w, q)
			q -= m
		return (0, 0)

	for x, m in sorted(scatter(P, locks, pick, tries=10), key=lambda p: -p[1]):
		L = max(tongue(x)[0], 0.02)
		v = 1 + m / L
		p = at(x, v)
		n = normal(x, v)
		down = unit(at(x, min(v + 0.05, 2.0)) - at(x, max(v - 0.05, 0.0)), (0, -1, 0))
		lat = nz(x * 6 + o, m * 3.0, 2.0) * 0.45 + P.rnd(-0.14, 0.14)
		t = tone(x, v)
		ln = P.rnd(0.13, 0.22) * mix(1.0, 0.85, m / L)
		hi = P.rnd(0.0, 0.11) + (0.14 if P.R.random() < 0.14 else 0.0)
		P.strand(p + n * 0.004, unit(down + Vector((lat, 0, 0)) + n * P.rnd(0.02, 0.20)), ln, P.rnd(0.052, 0.074) * mix(1.0, 0.75, smooth(1.6, 2.0, v)), ramp_, (t - 0.07, t + hi), n,
			unit(n + UP * 0.5), sway=(0.03, 0.14))
	return P.finish(hang=True)


# ---------------------------------------------------------------- grass and rushes

def grass(name, seed, wide, thin, h, spread, ramp_, width=0.052, segs=3, droop=(0.15, 0.5), lean=(5, 50), tone=(0.12, 0.88), thin_width=0.030, belly=0.3,
		stiff=0.0):
	"""wide = blades with a crease, thin = plain narrow blades between them, stiff = the share of inner blades that need one joint less"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.65, 0.18
	total = wide + thin
	for i in range(total):
		k = (i + 0.5) / total
		a = i * GOLDEN + P.rnd(-0.25, 0.25)
		tilt = math.radians(mix(lean[0], lean[1], k) + P.rnd(-6, 6))
		root = Vector((math.cos(a), math.sin(a), 0)) * spread * 0.13 * math.sqrt(k) + Vector((0, 0, -0.03))
		d = unit((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
		dr = mix(droop[0], droop[1], k) * P.rnd(0.8, 1.2)
		L = h * P.rnd(0.80, 1.15) * mix(1.0, 1.12, k) / max(0.5, math.cos(tilt) - dr * 0.45 + 0.12)
		n = unit((math.cos(a) * mix(0.3, 0.9, k), math.sin(a) * mix(0.3, 0.9, k), 0.9))
		t1 = tone[1] + P.rnd(-0.12, 0.12)
		thick = (i * wide) % total < wide
		P.blade(root, d, L if thick else L * 1.08, (width if thick else thin_width) * P.rnd(0.88, 1.12), ramp_, (tone[0], t1), n, segs=segs - (1 if k < stiff else 0), droop=dr,
			sway=(0.0, 0.62), twist=P.rnd(-0.5, 0.5), crease=0.35 if thick else 0.0, belly=belly)
	return P.finish()


def reed(name, seed):
	P = Plant(name, seed)
	P.shade, P.reach = 0.65, 0.18
	for i in range(17):
		k = (i + 0.5) / 17
		a = i * GOLDEN + P.rnd(-0.3, 0.3)
		tilt = math.radians(mix(2, 20, k) + P.rnd(-3, 3))
		root = Vector((math.cos(a), math.sin(a), 0)) * 0.13 * math.sqrt(k) + Vector((0, 0, -0.04))
		d = unit((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
		n = unit((math.cos(a) * 0.7, math.sin(a) * 0.7, 0.7))
		P.blade(root, d, P.rnd(0.72, 0.98), P.rnd(0.030, 0.042), "rush", (0.10, 0.86 + P.rnd(-0.12, 0.1)), n, segs=3, droop=mix(0.04, 0.24, k), sway=(0.0, 0.7),
			twist=P.rnd(-0.6, 0.6), belly=0.45)
	for a, r, h in ((0.5, 0.05, 0.86), (2.8, 0.08, 0.74), (4.7, 0.10, 0.80)):
		x, y = math.cos(a) * r, math.sin(a) * r
		lx, ly = math.cos(a) * 0.10, math.sin(a) * 0.10
		g = P.new_group(0.5)
		s = Vector((-math.sin(a), math.cos(a), 0)) * 0.009
		b = Vector((x, y, 0.0))
		t = Vector((x + lx * h, y + ly * h, h - 0.06))
		P.tri(P.vert(b - s, UP, 0.2, "rush", 0.0, g), P.vert(b + s, UP, 0.2, "rush", 0.0, g), P.vert(t, UP, 0.6, "rush", 0.5, g))
		ax = unit((lx * h, ly * h, h))
		P.tube([t - ax * 0.07, t - ax * 0.05, t + ax * 0.07, t + ax * 0.085], [0.010, 0.024, 0.023, 0.008], n=4, ramp_="cattail", tone=(0.35, 0.62), mat="leaf", sway=(0.48, 0.56), lit=0.3, cap=False)
	return P.finish()


# ---------------------------------------------------------------- ferns and broad leaves

def fern(name, seed, fronds, length, h, pairs, leaf, width, ramp_, tone=(0.16, 0.80)):
	P = Plant(name, seed)
	P.shade, P.reach = 0.75, 0.2
	mid = Vector((0, 0, -length * 0.35))
	normal = lambda q: unit(unit(q - mid) + UP * 0.45)
	for i in range(fronds):
		k = (i + 0.5) / fronds
		a = i * GOLDEN * 1.0 + P.rnd(-0.2, 0.2)
		tilt = math.radians(mix(6, 60, k ** 0.8) + P.rnd(-5, 5))
		d = unit((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
		root = Vector((math.cos(a) * 0.015, math.sin(a) * 0.015, 0.0))
		L = length * mix(0.70, 1.10, k) * P.rnd(0.92, 1.08)
		P.spray(root, d, L, pairs, leaf * mix(0.85, 1.05, k), width, ramp_, (tone[0], tone[1] + P.rnd(-0.08, 0.08)), normal, droop=mix(0.36, 0.52, k), sway=(0.0, 0.42),
			open_=(74, 44), roof=0.2, first=0.10, taper=0.40)
	return P.finish()


def broad(name, seed, count, length, width, ramp_, h, tone=(0.20, 0.72), lean=(18, 74)):
	P = Plant(name, seed)
	P.shade, P.reach = 0.75, 0.2
	for i in range(count):
		k = (i + 0.5) / count
		a = i * GOLDEN + P.rnd(-0.12, 0.12)
		tilt = math.radians(mix(lean[0], lean[1], k) + P.rnd(-5, 5))
		d = unit((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
		root = Vector((math.cos(a) * 0.025, math.sin(a) * 0.025, 0.0))
		n = unit((d.x * 0.8, d.y * 0.8, 0.9))
		L = length * mix(0.66, 1.08, k) * P.rnd(0.92, 1.08)
		P.big_leaf(root, d, L, width * mix(0.72, 1.08, k), ramp_, (tone[0], mix(tone[1] + 0.12, tone[1], k) + P.rnd(-0.07, 0.07)), n, droop=mix(0.2, 0.48, k), sway=(0.0, 0.36), curl=0.3)
	return P.finish()


# ---------------------------------------------------------------- bushes

def spray_bush(name, seed, h, reach, tiers, ramp_, leaf=0.150, width=0.078, pairs=4, tone=(0.20, 0.76)):
	"""a bush of arching leafy twigs in tiers: (how many, lean from upright in degrees, length, height of the root)"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.85, 0.26
	mid = Vector((0, 0, h * 0.10))
	P.blob((0, 0, h * 0.10), (reach * 0.24, reach * 0.24, h * 0.36), ramp_, (0.02, 0.16), seg=7, rings=2, low=-0.3, keep=0.4)
	turn = P.rnd(0, 6)
	for count, lean, ln, z in tiers:
		turn += 0.7
		for i in range(count):
			a = turn + 2 * math.pi * i / count + P.rnd(-0.22, 0.22)
			tilt = math.radians(lean + P.rnd(-9, 9))
			d = unit((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
			root = Vector((math.cos(a) * reach * 0.12, math.sin(a) * reach * 0.12, z * h))
			own = root + d * ln * 0.55
			normal = lambda q, own=own: unit(unit(q - mid) * 0.75 + unit(q - own + UP * 0.08) * 0.45 + UP * 0.35)
			L = ln * P.rnd(0.88, 1.14)
			hi = smooth(80, 15, lean) * 0.12
			P.spray(root, d, L, pairs, leaf * P.rnd(0.92, 1.1), width, ramp_, (tone[0] + hi, tone[1] + hi + P.rnd(-0.08, 0.08)), normal, droop=mix(0.18, 0.42, lean / 90), sway=(0.04, 0.34),
				first=0.24, taper=0.62, roof=0.32)
	return P.finish()


def lobe_bush(name, seed, h, lobes, ramp_, count, leaves=8, length=0.16, width=0.082, tone=(0.12, 0.86), spread=(12, 88), droop=0.32, tris=2):
	"""a bush of leaf rosettes over the outside of a few lobes: (x, y, z, r)"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.85, 0.26
	mid = Vector((0, 0, h * 0.20))
	for x, y, z, r in lobes:
		P.blob((x, y, z), (r * 0.62, r * 0.62, r * 0.60), ramp_, (0.02, 0.18), seg=6, rings=2, low=-0.5, keep=0.4)
	total = sum(l[3] ** 2 for l in lobes)

	def pick():
		q = P.R.random() * total
		l = lobes[-1]
		for m in lobes:
			q -= m[3] ** 2
			if q <= 0:
				l = m
				break
		v = Vector((P.R.gauss(0, 1), P.R.gauss(0, 1), P.R.gauss(0, 1))).normalized()
		p = Vector(l[:3]) + v * l[3] * 0.80
		if v.z < -0.15 or p.z < 0.04 or any((p - Vector(m[:3])).length < m[3] * 0.72 for m in lobes if m is not l):
			return None
		return (p, v, l)

	spots = []
	for i in range(count):
		best, bd = None, -1
		for _ in range(40):
			q = pick()
			if q:
				d = min(((q[0] - s[0]).length for s in spots), default=9)
				if d > bd:
					best, bd = q, d
		if best:
			spots.append(best)
	for p, v, l in spots:
		lc = Vector(l[:3])
		normal = lambda q, lc=lc: unit(unit(q - lc) * 0.7 + unit(q - mid) * 0.5 + UP * 0.30)
		high = clamp((p.z + v.z * 0.10) / h)
		t1 = mix(tone[0] + 0.36, tone[1], smooth(0.1, 0.95, high)) + P.rnd(-0.07, 0.07)
		sw = mix(0.06, 0.26, high)
		P.rosette(p, unit(v + UP * 0.40), leaves, length * P.rnd(0.9, 1.12), width, ramp_, (tone[0] + 0.14 * high, t1), normal, spread=spread, droop=droop, sway=(sw * 0.7, sw + 0.10), tris=tris, side=0.10, own=0.35)
	return P.finish()


# ---------------------------------------------------------------- flowers

def daisy(P, c, axis, r, petals, ramp_, middle="middle", sway=0.35, tone=0.96, fat=0.74, eye=0.34):
	"""a flower head: broad petals with gaps between them, tips a little lower than the raised yellow middle"""
	axis = unit(axis)
	c = Vector(c)
	ph = P.rnd(0, 6.28)
	n = unit(axis + UP * 0.5)
	for i in range(petals):
		a = ph + i * 2 * math.pi / petals + P.rnd(-0.08, 0.08)
		d = around(axis, a, math.radians(90 - P.rnd(4, 14)))
		g = P.new_group(0.2)
		s = d.cross(axis).normalized()
		L = r * P.rnd(0.90, 1.08)
		w = r * 2 * math.pi / petals * fat
		t = tone + P.rnd(-0.10, 0.04)
		p0 = P.vert(c + d * r * 0.16, n, t - 0.45, ramp_, sway, g)
		p1 = P.vert(c + d * L * 0.70 - s * w / 2, n, t, ramp_, sway + 0.03, g)
		p2 = P.vert(c + d * L * 0.70 + s * w / 2, n, t - 0.13, ramp_, sway + 0.03, g)
		p3 = P.vert(c + d * L - axis * r * 0.10, n, t, ramp_, sway + 0.05, g)
		P.tri(p0, p1, p3)
		P.tri(p0, p3, p2)
	g = P.new_group(0.1)
	top = P.vert(c + axis * r * 0.24, n, 1.0, middle, sway, g)
	ring = []
	for i in range(5):
		d = around(axis, ph + i * 2 * math.pi / 5, math.pi / 2)
		ring.append(P.vert(c + d * r * eye + axis * r * 0.06, unit(axis + d * 0.7), 0.42, middle, sway, g))
	for i in range(5):
		P.tri(top, ring[i], ring[(i + 1) % 5])


def flower(name, seed, ramp_, heads, r, petals, leaf_ramp="fresh", h=0.28, w=0.5, leaves=54, second=None, tone=(0.12, 0.66), buds=3, fat=0.74):
	P = Plant(name, seed)
	P.shade, P.reach = 0.8, 0.2
	mid = Vector((0, 0, -0.06))
	normal = lambda q: unit(unit(q - mid) + UP * 0.4)
	P.blob((0, 0, 0.0), (w * 0.24, w * 0.24, h * 0.40), leaf_ramp, (0.02, 0.12), seg=6, rings=2, low=0.0, keep=0.4)
	for i in range(leaves):
		k = (i + 0.5) / leaves
		a = i * GOLDEN + P.rnd(-0.15, 0.15)
		tilt = math.radians(mix(14, 90, k ** 0.75) + P.rnd(-8, 8))
		d = unit((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
		root = Vector((d.x * w * 0.15, d.y * w * 0.15, 0.015 + d.z * h * 0.40))
		t1 = mix(tone[1] + 0.10, tone[1] - 0.10, k) + P.rnd(-0.13, 0.13)
		P.leaf(root, unit(d + UP * 0.18), P.rnd(0.12, 0.17), P.rnd(0.055, 0.070), leaf_ramp, (tone[0] + 0.06, t1), normal(root + d * 0.1), droop=0.35, sway=(0.10, 0.30))
	spots = []
	for i in range(heads):
		k = (i + 0.5) / heads
		a = i * GOLDEN + 0.6 + P.rnd(-0.25, 0.25)
		rr = w * 0.42 * math.sqrt(k) * P.rnd(0.88, 1.1)
		z = h * mix(1.02, 0.55, k ** 1.6) * P.rnd(0.90, 1.06)
		spots.append((k, a, Vector((math.cos(a) * rr, math.sin(a) * rr, z))))
	for i, (k, a, c) in enumerate(spots):
		ax = unit((math.cos(a) * mix(0.15, 0.85, k), math.sin(a) * mix(0.15, 0.85, k), 1.0))
		root = Vector((c.x * 0.35, c.y * 0.35, h * 0.2))
		g = P.new_group(0.8)
		s = unit((-math.sin(a), math.cos(a), 0)) * 0.012
		P.tri(P.vert(root - s, UP, 0.2, leaf_ramp, 0.1, g), P.vert(root + s, UP, 0.2, leaf_ramp, 0.1, g), P.vert(c, UP, 0.55, leaf_ramp, 0.35, g))
		col = second if second and i % 3 == 2 else ramp_
		daisy(P, c, ax, r * (P.rnd(0.92, 1.12) if i % 3 else P.rnd(0.74, 0.88)), petals, col, fat=fat)
	for i in range(buds):
		a = i * 2.2 + 1.7
		c = Vector((math.cos(a) * w * 0.30, math.sin(a) * w * 0.30, h * P.rnd(0.72, 0.95)))
		for j in range(2):
			P.leaf(c, (P.rnd(-0.4, 0.4), P.rnd(-0.4, 0.4), 1), 0.045, 0.032, ramp_, (0.5, 0.95), UP, up=(math.cos(a), math.sin(a), 0.2), droop=0, sway=(0.3, 0.34), keep=0.2)
	return P.finish()


# ---------------------------------------------------------------- hanging plants

SLOPE = math.tan(math.radians(10))       # the rock faces lean outwards by this much towards the bottom


def vine(name, seed, strands, ramp_="olive", leaf=0.105, width=0.060, step=0.115, rim=10):
	"""strands of leaves that hang from a rim: (x, length, sideways drift). The leaves stand in loose bunches, so that a strand
	is thick in one place and thin in the next."""
	P = Plant(name, seed)
	P.shade, P.reach = 0.65, 0.14
	for i in range(rim):
		x = strands[i % len(strands)][0] + P.rnd(-0.12, 0.12)
		P.leaf((x, P.rnd(-0.02, 0.14), 0.01), (P.rnd(-0.9, 0.9), P.rnd(-1.0, 0.4), P.rnd(0.15, 0.7)), P.rnd(0.10, 0.14), 0.066, ramp_, (0.34, P.rnd(0.74, 0.98)), (0, -0.4, 1), sway=(0.02, 0.10), side=0.09)
	for x0, ln, drift in strands:
		ph = P.rnd(0, 6.28)
		at = lambda d: Vector((x0 + drift * d / ln + 0.045 * math.sin(d * 3.6 + ph), -d * SLOPE - 0.035 - 0.02 * math.sin(d * 5 + ph), 0.02 - d))
		g = P.new_group(0.5)
		n = max(3, round(ln / 0.30))
		prev = None
		for i in range(n + 1):
			d = ln * i / n
			p = at(d)
			sw = 0.02 + 0.17 * d
			w = mix(0.012, 0.005, i / n)
			q = (P.vert(p - Vector((w, 0, 0)), (-0.3, -1, 0.4), 0.22, "bark", sw, g), P.vert(p + Vector((w, 0, 0)), (0.3, -1, 0.4), 0.34, "bark", sw, g))
			if prev:
				P.tri(prev[0], q[0], q[1])
				P.tri(prev[0], q[1], prev[1])
			prev = q
		d = step * 0.4
		sg = 1
		while d < ln:
			k = d / ln
			p = at(d)
			thick = clamp(0.62 + 1.1 * nz(d * 2.6 + ph, seed * 1.3)) * mix(1.0, 0.55, k ** 2)
			sw = 0.03 + 0.17 * d
			size = leaf * mix(1.10, 0.70, k ** 1.4)
			for j in range(1 + round(2.2 * thick)):
				sg = -sg
				turn = P.rnd(-0.9, 0.7)
				dr = unit((sg * math.cos(turn), P.rnd(-0.55, -0.15), -0.35 + math.sin(turn) * 0.8))
				t = mix(0.86, 0.58, smooth(0, 1.1, d)) + 0.16 * smooth(0.55, 0.2, abs(turn)) - 0.08 + P.rnd(-0.12, 0.14)
				P.leaf(p + Vector((0, 0, P.rnd(-0.03, 0.03))), dr, size * P.rnd(0.80, 1.18), width * mix(1.0, 0.8, k), ramp_, (t * 0.45, t), (sg * 0.45, -1, 0.8), up=(0, -1, 0.6), droop=0.18, sway=(sw, sw + 0.05), side=0.10, own=0.35)
			d += step * P.rnd(0.78, 1.18)
		P.leaf(at(ln), (P.rnd(-0.2, 0.2), -0.2, -1), leaf * 0.8, width * 0.7, ramp_, (0.35, 0.84), (0, -1, 0.7), up=(0, -1, 0.3), droop=0, sway=(0.03 + 0.17 * ln, 0.08 + 0.17 * ln))
	return P.finish(hang=True)


def wisteria(name, seed, bunches, leaves, w, florets=66):
	"""hanging flower clusters under a cap of leaves: (x, y, length, thickness, ramp). Each is a dark cone, broad at the top and
	drawn out to a thread, covered with rows of small petals that overlap downwards."""
	P = Plant(name, seed)
	P.shade, P.reach = 0.50, 0.08
	P.motley = 0.04
	for x0, y0, ln, thick, ramp_ in bunches:
		ph = P.rnd(0, 6.28)
		at = lambda d: Vector((x0 + 0.03 * math.sin(d * 3.4 + ph), y0 - 0.06 - d * SLOPE - thick * 0.55, 0.02 - d))
		fat = lambda k: thick * (0.45 + 0.55 * smooth(0.0, 0.20, k)) * (1 - 0.90 * smooth(0.20, 1.0, k) ** 0.85)
		g = P.new_group(0.3)
		rows = []
		for k in (0.0, 0.22, 0.62):
			c = at(ln * k)
			rows.append([P.vert(c + Vector((math.cos(a), math.sin(a), 0)) * fat(k) * 0.72, (math.cos(a), math.sin(a), 0.3), mix(0.30, 0.20, k), ramp_, 0.04 + 0.26 * k * ln, g) for a in (i * 2 * math.pi / 5 for i in range(5))])
		end = P.vert(at(ln * 0.96), (0, -1, 0.2), 0.24, ramp_, 0.04 + 0.26 * ln, g)
		for j in range(5):
			j2 = (j + 1) % 5
			for A, B in zip(rows[:-1], rows[1:]):
				P.tri(A[j], B[j], B[j2])
				P.tri(A[j], B[j2], A[j2])
			P.tri(rows[-1][j], end, rows[-1][j2])
		n = round(florets * ln * (thick / 0.10))
		for i in range(n):
			k = 1 - ((i + 0.5) / n) ** 0.62          # more of them where it is thick, laid from the bottom up
			d = 0.02 + (ln - 0.05) * k
			a = i * GOLDEN + P.rnd(-0.25, 0.25)
			# the rock is behind: keep the florets on the front and the sides
			o = unit((math.cos(a), min(math.sin(a) * 0.95 - 0.30, 0.25), 0))
			c = at(d) + o * fat(k) * 0.92
			t = mix(0.80, 0.52, k ** 0.8) + P.rnd(-0.13, 0.13) + (0.18 if P.R.random() < 0.16 else 0.0)
			sw = 0.05 + 0.27 * d
			s = mix(0.074, 0.044, smooth(0.25, 1.0, k)) * P.rnd(0.86, 1.16)
			P.leaf(c + UP * s * 0.5 - o * 0.012, unit(o * 0.62 + Vector((P.rnd(-0.25, 0.25), -0.08, -0.80))), s * 1.25, s * 1.15, ramp_, (t - 0.12, t + 0.14), unit(o + Vector((0, -0.3, 0.7))), up=unit(o + UP * 0.4), droop=0.0,
				fold=-0.28, sway=(sw, sw + 0.03), side=0.07, widest=0.58, own=0.2, keep=0.7)
	mid = Vector((0, 0.10, -0.25))
	normal = lambda q: unit(unit(q - mid) + UP * 0.35)
	for i in range(leaves):
		k = (i + 0.5) / leaves
		x = ((i * 0.618) % 1.0 - 0.5) * w * 0.98
		y = mix(0.24, -0.13, k ** 0.8) + P.rnd(-0.03, 0.03)
		z = 0.015 + 0.10 * (1 - (abs(x) / (w * 0.5)) ** 2) * clamp(1 - abs(y - 0.05) * 3.2) + P.rnd(0, 0.02)
		front = smooth(0.06, -0.10, y)
		d = unit((P.rnd(-0.9, 0.9), -1.0 * front + P.rnd(-0.6, 0.5), P.rnd(0.10, 0.55) - 0.85 * front))
		t = 0.70 + P.rnd(-0.18, 0.26)
		P.leaf((x, y, z), d, P.rnd(0.12, 0.17), P.rnd(0.056, 0.074), "olive" if P.R.random() < 0.6 else "fresh", (0.20, t), normal(Vector((x, y, z)) + d * 0.08), droop=0.3, sway=(0.03, 0.12), side=0.09)
	return P.finish(hang=True)


# ---------------------------------------------------------------- shrubs and trees

def curve(a, b, bend, n=5):
	"""a bent path from a to b"""
	a, b, bend = Vector(a), Vector(b), Vector(bend)
	return [a.lerp(b, i / (n - 1)) + bend * math.sin(math.pi * i / (n - 1)) for i in range(n)]


# the leaves of one umbrella head, from the hanging skirt up to the crown:
# (how many, lean from upright, length and width as shares of the radius, ramp, tone at the root, tone at the tip)
HEAD = [(8, 108, 1.10, 0.40, "deep", 0.12, 0.60), (9, 88, 1.02, 0.42, "fresh", 0.16, 0.74), (8, 66, 0.86, 0.44, "lemon", 0.26, 0.82), (6, 42, 0.64, 0.46, "lemon", 0.42, 0.95), (3, 14, 0.42, 0.44, "lemon", 0.55, 1.00)]


def umbrella(P, c, axis, r, layers, mid, sway=(0.10, 0.22)):
	"""a head of leaves on the end of a branch: dark green leaves hang round the edge, bright ones stand on top"""
	c = Vector(c)
	axis = unit(axis)
	low = c - axis * r * 0.45
	normal = lambda q: unit(unit(q - low) * 0.9 + unit(q - mid) * 0.35 + UP * 0.35)
	g = P.new_group(0.4)
	tip = P.vert(c - axis * r * 0.28, -axis + UP * 0.2, 0.06, "deep", sway[0], g)
	ring = [P.vert(c + around(axis, i * math.pi / 3 + 0.3, math.radians(84)) * r * 0.46, axis, 0.16, "deep", sway[0], g) for i in range(6)]
	for i in range(6):
		P.tri(tip, ring[(i + 1) % 6], ring[i])
	turn = P.rnd(0, 6.28)
	for count, lean, ln, wd, ramp_, t0, t1 in layers:
		turn += 0.6
		for i in range(count):
			a = turn + 2 * math.pi * i / count + P.rnd(-0.16, 0.16)
			d = around(axis, a, math.radians(lean + P.rnd(-8, 8)))
			L = r * ln * P.rnd(0.84, 1.14)
			root = c + d * r * 0.08
			j = P.rnd(-0.10, 0.10)
			P.leaf(root, d, L, r * wd * P.rnd(0.9, 1.1), ramp_, (t0 + j * 0.5, t1 + j), normal(root + d * L * 0.6), up=axis, droop=mix(0.08, 0.46, lean / 100), sway=sway, side=0.10, own=0.35, widest=0.50)


def shrub(name, seed, h, heads, trunk, r0=0.055, sides=5, layers=HEAD):
	"""an umbrella shrub: a dark forked stem and a head of leaves on every branch. heads = (x, y, z, r, fork number)"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.70, 0.24
	mid = Vector((0, 0, h * 0.35))
	forks = [Vector(q) for q in trunk]
	P.tube([(0, 0, -0.06), (0.0, 0.0, 0.03)] + curve((0.01, 0, 0.06), forks[0], (0.03, 0.02, 0), 4)[1:], [r0 * 1.8, r0 * 1.2, r0, r0 * 0.95, r0 * 0.92], n=6, tone=(0.16, 0.42), ridge=0.10, cap=False, twist=0.8, furrow=0.06)
	for i in range(1, len(forks)):
		P.tube(curve(forks[0], forks[i], (P.rnd(-0.03, 0.03), P.rnd(-0.03, 0.03), 0.02), 3), [r0 * 0.86, r0 * 0.70, r0 * 0.62], n=sides, tone=(0.32, 0.40), cap=False)
	for x, y, z, r, f in heads:
		e = Vector((x, y, z))
		a = forks[f]
		o = Vector((x - a.x, y - a.y, 0))
		out = unit(o, (1, 0, 0))
		P.tube(curve(a, e - UP * r * 0.15, out * 0.05 - UP * 0.03, 3), [r0 * 0.62, r0 * 0.46, r0 * 0.30], n=sides, tone=(0.36, 0.34), cap=False)
		umbrella(P, e, unit(out * min(0.42, o.length * 0.9) + UP), r, layers, mid)
	return P.finish()


def cloud(P, c, r, ramp_, mid, size, tufts, fringe, tone=(0.40, 0.90), leaf=(0.20, 0.10), sway=(0.08, 0.20), wind=(0, 0, 0), lift=0.0, sides=6):
	"""one flat cloud of a tree's crown: a dark body, overlapped from the edge to the top by soft tufts that are pale on the
	crest and deep below, and a fringe of single leaves that breaks the outline"""
	c = Vector(c)
	r = Vector(r)
	wind = Vector(wind)
	turn = UP.rotation_difference(unit(UP + Vector((c.x - mid.x, c.y - mid.y, 0)) * 0.07))
	ph = P.rnd(0, 6.28)

	def at(a, q):
		"""a point on the top: q 0 = the crest, 1 = the edge, a little over 1 = curling under"""
		wob = 1 + 0.16 * math.sin(a * 3 + ph) + 0.10 * math.sin(a * 5 - ph)
		up = 1 - 1.15 * q ** 2.6
		lump = 0.16 * nz(math.cos(a) * q * 2.4 + ph, math.sin(a) * q * 2.4, ph)
		return c + turn @ Vector((math.cos(a) * r.x * q * wob, math.sin(a) * r.y * q * wob, r.z * (up * 0.62 + lump)))

	low = c - UP * r.z * 0.9

	def normal(q):
		k = Vector(((q.x - c.x) / r.x, (q.y - c.y) / r.y, (q.z - low.z) / (r.z * 1.5)))
		return unit(unit(k) + unit(q - mid) * 0.25 + UP * 0.35)

	g = P.new_group(0.4)
	n = 8
	peak = P.vert(at(0, 0) - UP * r.z * 0.10, UP, mix(tone[0], tone[1], 0.35), ramp_, sway[0], g)
	rows = []
	for q, t in ((0.55, 0.22), (0.92, 0.0)):
		rows.append([P.vert(at(j * 2 * math.pi / n, q) - UP * r.z * 0.10, normal(at(j * 2 * math.pi / n, q)), mix(tone[0], tone[1], t) - 0.10, ramp_, sway[0], g) for j in range(n)])
	under = P.vert(c - UP * r.z * 0.30, -UP + Vector((0, -0.5, 0.4)), 0.10, ramp_, sway[0], g)
	for j in range(n):
		j2 = (j + 1) % n
		P.tri(peak, rows[0][j], rows[0][j2])
		P.tri(rows[0][j], rows[1][j], rows[1][j2])
		P.tri(rows[0][j], rows[1][j2], rows[0][j2])
		P.tri(under, rows[1][j2], rows[1][j])
	for i in range(tufts):
		q = math.sqrt((tufts - i - 0.5) / tufts) * 1.04          # from the edge up
		a = i * GOLDEN + P.rnd(-0.2, 0.2)
		p = at(a, q)
		nn = normal(p)
		t = mix(tone[1], tone[0], smooth(0.35, 1.05, q)) + 0.5 * nz(p.x * 2.2, p.y * 2.2, p.z * 2.2 + ph) * 0.4 + P.rnd(-0.07, 0.07) + lift
		s = size * P.rnd(0.78, 1.24)
		ax = unit(nn + wind * 0.3 + Vector((P.rnd(-1, 1), P.rnd(-1, 1), P.rnd(-0.4, 0.4))) * 0.28)
		P.tuft(p, ax, s, sides, ramp_, (t + 0.10, t - 0.14), nn, dome=0.50, ragged=0.30, round_=0.55, drop=0.12, sway=sway)
	for i in range(fringe):
		k = i / fringe
		a = k * 2 * math.pi + P.rnd(-0.15, 0.15)
		q = P.rnd(0.80, 1.02) if i % 3 else P.rnd(0.2, 0.8)
		p = at(a, q)
		nn = normal(p)
		o = Vector((math.cos(a) * r.x, math.sin(a) * r.y, 0))
		d = unit(unit(o) + wind + Vector((P.rnd(-0.4, 0.4), P.rnd(-0.4, 0.4), mix(0.7, -0.15, smooth(0.4, 1.0, q)))))
		t = mix(tone[1], tone[0], smooth(0.35, 1.05, q)) + lift
		P.leaf(p + o * 0.02, d, leaf[0] * P.rnd(0.82, 1.25), leaf[1] * P.rnd(0.9, 1.1), ramp_, (t - 0.06, t + 0.14 + P.rnd(-0.08, 0.08)), nn, up=UP, droop=0.22, sway=sway, side=0.08, own=0.3, widest=0.5)


# ---------------------------------------------------------------- trees
def tree(name, seed, trunk, crowns, r0, ramp_, size=0.150, tone=(0.30, 0.92), wind=(0, 0, 0), roots=5, leaf=(0.150, 0.074), full=3.6):
	"""a whole tree: a trunk that has had weather on it, a limb to every cloud of the crown, and the clouds themselves.
	trunk = points from the ground up; crowns = (x, y, z, across, deep, high, tufts, where on the trunk its limb starts 0..1)"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.62, 0.55
	pts = [Vector(q) for q in trunk]
	path = [Vector((0, 0, -0.35))]
	for i in range(len(pts) - 1):
		for k in range(3):
			path.append(pts[i].lerp(pts[i + 1], k / 3) + Vector((P.rnd(-1, 1), P.rnd(-1, 1), 0)) * r0 * 0.22)
	path.append(pts[-1])
	n = len(path)
	P.tube(path, [r0 * (1.75 if i == 0 else 1.45 if i == 1 else mix(1.12, 0.46, i / (n - 1))) for i in range(n)], n=7, tone=(0.20, 0.52), ridge=0.12, cap=False, twist=0.9, furrow=0.10)
	for i in range(roots):
		a = i * 2 * math.pi / roots + P.rnd(-0.3, 0.3)
		o = Vector((math.cos(a), math.sin(a), 0))
		P.tube([Vector((0, 0, r0 * 1.9)) + o * r0 * 0.5, o * r0 * 2.0 + UP * r0 * 0.6, o * r0 * 3.6 - UP * r0 * 0.5], [r0 * 0.62, r0 * 0.42, r0 * 0.16], n=5, tone=(0.24, 0.40), cap=False)
	mid = Vector((0, 0, 0))
	for c in crowns:
		mid += Vector(c[:3]) / len(crowns)
	mid.z -= 0.5
	for x, y, z, rx, ry, rz, tufts, at_ in crowns:
		c = Vector((x, y, z))
		i = min(n - 2, int(at_ * (n - 1)))
		a = path[i].lerp(path[i + 1], at_ * (n - 1) - i)
		out = Vector((c.x - a.x, c.y - a.y, 0))
		P.tube(curve(a, c - UP * rz * 0.35, out * 0.10 - UP * 0.10, 4), [r0 * 0.46, r0 * 0.36, r0 * 0.27, r0 * 0.16], n=5, tone=(0.28, 0.44), cap=False)
		cloud(P, c, (rx, ry, rz), ramp_, mid, size, int(tufts * full), int(tufts * full * 1.5), tone=tone, leaf=leaf, sway=(0.05, 0.14), wind=wind, sides=5)
	return P.finish()


def palm(name, seed, h, lean, fronds, length):
	"""a leaning palm: rings up the trunk, green fronds that arch over, and the old ones hanging dry beneath them"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.60, 0.40
	path = [Vector((0, 0, -0.35))] + [Vector((lean * (i / 9) ** 1.7, -0.22 * math.sin(i / 9 * 3), h * i / 9)) for i in range(10)]
	r = [0.21, 0.185] + [mix(0.150, 0.095, i / 8) * (1.10 if i % 2 else 0.96) for i in range(9)]
	P.tube(path, r, n=7, tone=(0.40, 0.74), ridge=0.0, cap=False, twist=0.2, furrow=0.04)
	top = path[-1]
	for k in range(fronds + 4):
		dry = k >= fronds
		a = k * GOLDEN + P.rnd(-0.12, 0.12)
		o = Vector((math.cos(a), math.sin(a), 0))
		up = -0.55 if dry else mix(1.05, -0.05, k / fronds)
		L = length * (0.62 if dry else P.rnd(0.86, 1.10))
		rib = [top + o * L * t * (0.55 if dry else mix(1.0, 0.86, t)) + UP * L * (up * t - (0.55 if dry else 0.80) * t * t) for t in [j / 6 for j in range(7)]]
		ramp_ = "straw" if dry else "fresh"
		base = 0.30 if dry else mix(0.86, 0.42, k / fronds)
		g = 0.10 if not dry else 0.06
		P.tube(rib, [0.030, 0.026, 0.021, 0.017, 0.013, 0.009, 0.004], n=3, tone=(0.40, 0.60), cap=False)
		for j in range(1, 13):
			t = j / 12.5
			i = min(5, int(t * 6))
			q = rib[i].lerp(rib[i + 1], t * 6 - i)
			d = unit(rib[i + 1] - rib[i])
			s = unit(d.cross(UP), (1, 0, 0))
			w = length * 0.30 * math.sin(math.pi * min(1.0, t * 0.84 + 0.14)) ** 0.7 + 0.05
			for sg in (-1, 1):
				P.leaf(q, unit(s * sg + d * 0.62 - UP * 0.18), w * P.rnd(0.9, 1.1), 0.085, ramp_, (base - 0.16, base + 0.10 + P.rnd(-0.06, 0.06)), unit(UP + s * sg * 0.35), up=UP, droop=0.36, sway=(g, g + 0.16), side=0.05, own=0.35, widest=0.42)
	return P.finish()


def bare(name, seed, h, limbs):
	"""a dead tree, bleached by salt: nothing on it but its own bones"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.50, 0.40
	path = [Vector((0, 0, -0.3))] + [Vector((0.16 * math.sin(i * 0.9 + seed), 0.12 * math.sin(i * 0.7), h * i / 7)) + Vector((0.45 * (i / 7) ** 2, 0, 0)) for i in range(8)]
	r = [0.24, 0.20, 0.155, 0.135, 0.115, 0.09, 0.065, 0.040, 0.012]
	P.tube(path, r, n=7, tone=(0.62, 0.98), ridge=0.14, cap=False, twist=1.4, furrow=0.10)
	for i in range(5):
		a = i * 1.26 + 0.4
		o = Vector((math.cos(a), math.sin(a), 0))
		P.tube([o * 0.10 + UP * 0.34, o * 0.32 + UP * 0.08, o * 0.66 - UP * 0.10], [0.11, 0.075, 0.03], n=5, tone=(0.52, 0.80), cap=False)
	for k in range(limbs):
		q = path[3 + k % 5]
		a = k * GOLDEN + P.rnd(-0.3, 0.3)
		o = Vector((math.cos(a), math.sin(a), 0))
		L = P.rnd(0.55, 1.05) * (1 - 0.07 * (k % 5))
		e = q + o * L + UP * L * P.rnd(0.35, 0.9)
		arm = curve(q, e, -UP * 0.10 + o.cross(UP) * P.rnd(-0.12, 0.12), 5)
		P.tube(arm, [0.062, 0.048, 0.036, 0.024, 0.006], n=5, tone=(0.66, 0.98), cap=False)
		for m in range(2):
			b = arm[2 + m]
			P.tube([b, b + unit(o + Vector((P.rnd(-1, 1), P.rnd(-1, 1), P.rnd(0.2, 1.2)))) * P.rnd(0.22, 0.42)], [0.022, 0.003], n=4, tone=(0.70, 1.0), cap=False)
	return P.finish()


# ---------------------------------------------------------------- under water

def coral(name, seed, arms, ramp_, h, r0, fingers=(2, 3), foot=0.0, spread=0.62):
	"""branching coral: stout arms that fork twice into short fingers with pale, rounded ends. arms = (lean, direction, length, forks)"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.72, 0.15
	P.motley = 0.04
	n = 5
	if foot:
		P.blob((0, 0, -0.02), (foot, foot * 0.9, foot * 0.42), "plate", (0.10, 0.30), seg=8, rings=2, low=0.0, bump=0.20, keep=0.6, mat="reef", sway=0.0)

	def up(p):
		return clamp(p.z / h)

	def finger(p, d, ln, r):
		e = p + d * ln
		t = 0.40 + 0.34 * up(p)
		P.tube([p, e], [r * 0.92, r * 1.12], n=n, ramp_=ramp_, tone=(t, t + 0.20), mat="reef", lit=0.12, cap=False)
		g = P.groups
		ring = list(range(len(P.pos) - n, len(P.pos)))
		tip = P.vert(e + d * r * 0.95, unit(d + UP * 0.2), 0.99 + P.rnd(-0.06, 0.0), ramp_, 0.0, g)
		for j in ring:
			P.nrm[j] = unit(P.nrm[j] + d * 0.7)
		for j in range(n):
			P.tri(ring[j], ring[(j + 1) % n], tip, "reef")

	def arm(p, d, ln, r, level):
		e = p + d * ln
		t0, t1 = 0.20 + 0.40 * up(p), 0.30 + 0.42 * up(e)
		P.tube([p, e], [r, r * 0.88], n=n, ramp_=ramp_, tone=(t0, t1), mat="reef", lit=0.14, cap=False)
		kids = level if level > 1 else P.R.randint(*fingers)
		ph = P.rnd(0, 6.28)
		for i in range(kids):
			q = around(d, ph + i * 2 * math.pi / kids + P.rnd(-0.3, 0.3), spread * P.rnd(0.75, 1.25))
			q = unit(q + UP * 0.28)
			s = e - d * r * 0.5
			if level > 1:
				arm(s, q, ln * P.rnd(0.62, 0.82), r * 0.82, 1)
			else:
				finger(s, q, ln * P.rnd(0.55, 0.85), r * 0.84)

	for lean, ang, ln, forks in arms:
		d = unit((math.cos(ang) * math.sin(lean), math.sin(ang) * math.sin(lean), math.cos(lean)))
		o = Vector((math.cos(ang), math.sin(ang), 0)) * 0.05 * min(1.0, lean * 2)
		arm(o - UP * 0.04, d, ln, r0 * P.rnd(0.92, 1.08), forks)
	return P.finish()


def coral_fan(name, seed, w=0.7, h=0.6):
	"""a sea fan: thick ribs that fork in one gently bowed plane over a dark web with a ragged, holed edge"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.35, 0.10
	bow = lambda x, z: 0.10 * math.cos(x * 3.0) * (z / h) - 0.03 + 0.03 * math.sin(x * 9 + z * 5)
	spot = lambda x, z, off=0.0: Vector((x, bow(x, z) + off, z))
	g = P.new_group(0.6)
	rays = 13
	rows = []
	for j in range(rays):
		a = mix(-1.30, 1.30, j / (rays - 1))
		reach = (0.50 + 0.08 * math.cos(a * 1.4) + (0.045 if j % 2 else -0.045)) * (h / 0.6)
		rows.append([P.vert(spot(math.sin(a) * reach * k, 0.05 + math.cos(a) * reach * k * 0.98, 0.012), (math.sin(a) * 0.3, -1, 0.7), t, "fan", 0.0, g) for k, t in ((0.12, 0.10), (0.52, 0.26), (0.88, 0.42))])
	for j in range(rays - 1):
		A, B = rows[j], rows[j + 1]
		P.tri(A[0], A[1], B[1], "reef")
		P.tri(A[0], B[1], B[0], "reef")
		if j % 4 != 2:
			P.tri(A[1], A[2], B[1], "reef")
		if j % 4 != 0:
			P.tri(A[2], B[2], B[1], "reef")

	def rib(p, ang, ln, r, level):
		q = p
		pts, rs = [spot(*p)], [r]
		a = ang
		for i in range(2 if level > 0 else 1):
			a += P.rnd(-0.10, 0.10) - 0.05 * a
			step = ln * (0.5 if level > 0 else 0.8)
			q = (q[0] + math.sin(a) * step, q[1] + math.cos(a) * step)
			pts.append(spot(*q))
			rs.append(r * (0.86 if i == 0 else 0.72))
		t0, t1 = 0.34 + 0.42 * clamp(p[1] / h), 0.40 + 0.52 * clamp(q[1] / h)
		P.tube(pts, rs, n=3, ramp_="fan", tone=(t0, t1), mat="reef", lit=0.25, cap=level == 0, round_=0.8)
		if level > 0:
			for sg in (-1, 1):
				rib(q, a + sg * P.rnd(0.24, 0.40), ln * P.rnd(0.68, 0.86), r * 0.78, level - 1)

	P.tube([(0, 0.0, -0.05), (0, -0.02, 0.08)], [0.060, 0.040], n=5, ramp_="fan", tone=(0.14, 0.34), mat="reef", cap=False)
	for ang in (-1.05, -0.52, 0.0, 0.50, 1.02):
		rib((0.0, 0.05), ang, 0.20 * (h / 0.6), 0.024, 2)
	return P.finish()


def coral_tube(name, seed):
	"""a cluster of yellow tube sponges with dark, open mouths"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.65, 0.2
	n = 7
	tubes = [(0.02, 0.03, 0.47, 0.068, 0.05, 0.4), (0.13, -0.04, 0.35, 0.060, 0.26, -0.4), (-0.12, -0.02, 0.38, 0.062, 0.24, 3.4), (0.05, 0.15, 0.42, 0.058, 0.20, 1.5), (-0.05, -0.15, 0.25, 0.056, 0.34, 4.3),
		(0.10, -0.17, 0.18, 0.048, 0.42, 5.2), (-0.17, 0.11, 0.27, 0.050, 0.38, 2.6), (0.19, 0.08, 0.24, 0.048, 0.45, 0.3)]
	for x, y, h, r, lean, ang in tubes:
		ax = unit((math.cos(ang) * math.sin(lean), math.sin(ang) * math.sin(lean), math.cos(lean)))
		a = unit(ax.cross(Vector((0, 1, 0))))
		b = ax.cross(a)
		g = P.new_group()
		rows = [(-0.04, 0.78, 0.14, 1), (0.42, 1.04, 0.46, 1), (0.93, 1.18, 0.74, 1), (1.0, 0.98, 1.00, 0.4), (0.70, 0.62, 0.08, -1)]
		prev = None
		wob = [P.rnd(0.90, 1.10) for _ in range(n)]
		for t, k, tn, facing in rows:
			ring = []
			for j in range(n):
				q = 2 * math.pi * j / n
				o = a * math.cos(q) + b * math.sin(q)
				ring.append(P.vert(Vector((x, y, 0)) + ax * h * t + o * r * k * wob[j], unit(o * facing + UP * (0.35 if facing > 0 else 0.5)), tn + 0.10 * o.z + (0.05 if j % 2 else -0.04), "sponge", 0.0, g))
			if prev:
				for j in range(n):
					j2 = (j + 1) % n
					P.tri(prev[j], prev[j2], ring[j2], "reef")
					P.tri(prev[j], ring[j2], ring[j], "reef")
			prev = ring
	return P.finish()


def coral_plate(name, seed):
	"""table coral: ruffled teal plates with cream rims, one above the other"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.80, 0.24
	n = 15
	plates = [(-0.21, -0.02, 0.14, 0.27), (0.22, -0.10, 0.10, 0.25), (0.11, 0.17, 0.23, 0.27), (-0.06, 0.04, 0.34, 0.23), (0.01, -0.27, 0.06, 0.19)]
	for x, y, z, r in plates:
		c = Vector((x, y, z))
		foot = Vector((x * 0.55, y * 0.55, -0.05))
		P.tube([foot, c - UP * 0.01], [0.05, 0.075], n=5, ramp_="cream", tone=(0.10, 0.30), mat="reef", cap=False, lit=0.1)
		g = P.new_group(0.7)
		ph = P.rnd(0, 6.28)
		wav = [1 + 0.10 * math.sin(2 * math.pi * j / n * 3 + ph) + P.rnd(-0.06, 0.06) for j in range(n)]
		dip = [0.018 * math.sin(2 * math.pi * j / n * 4 + ph) + P.rnd(-0.006, 0.006) for j in range(n)]
		mid = P.vert(c - UP * 0.004, UP, 0.20, "plate", 0.0, g)
		rows = []
		for k, dz, tone, ramp_, nn in ((0.46, 0.006, 0.36, "plate", 0.15), (0.84, 0.034, 0.56, "plate", 0.3), (1.0, 0.060, 0.90, "cream", 0.5), (0.95, 0.024, 0.40, "cream", 1.0)):
			ring = []
			for j in range(n):
				a = 2 * math.pi * j / n
				o = Vector((math.cos(a), math.sin(a), 0))
				rib = (0.10 if j % 2 else -0.10) * (0.35 if ramp_ == "cream" else 1.0)
				ring.append(P.vert(c + o * r * k * wav[j] + UP * (dz + dip[j] * k + (0.006 if j % 2 else -0.006)), unit(o * nn + UP * (1 - nn * 0.6)), tone + rib + P.rnd(-0.04, 0.04), ramp_, 0.0, g))
			rows.append(ring)
		for j in range(n):
			P.tri(mid, rows[0][j], rows[0][(j + 1) % n], "reef")
		for A, B in zip(rows[:-1], rows[1:]):
			for j in range(n):
				j2 = (j + 1) % n
				P.tri(A[j], B[j], B[j2], "reef")
				P.tri(A[j], B[j2], A[j2], "reef")
	return P.finish()


def kelp(name, seed):
	"""tall ribbons of brown-gold kelp, waved along their length"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.6, 0.2
	count = 11
	for i in range(count):
		k = (i + 0.5) / count
		a = i * GOLDEN + P.rnd(-0.3, 0.3)
		o = Vector((math.cos(a), math.sin(a), 0))
		s = Vector((-o.y, o.x, 0))
		root = o * 0.12 * math.sqrt(k) - UP * 0.04
		L = mix(1.70, 1.05, k) * P.rnd(0.9, 1.06)
		w = P.rnd(0.075, 0.110)
		ph = P.rnd(0, 6.28)
		lean = mix(0.04, 0.42, k)
		g = P.new_group()
		segs = 7
		prev = None
		t1 = 0.86 + P.rnd(-0.14, 0.12)
		for j in range(segs + 1):
			t = j / segs
			p = root + UP * L * t * (1 - lean * 0.35 * t) + o * L * lean * t * t + s * 0.085 * math.sin(t * 8 + ph) * (0.3 + t) + o * 0.06 * math.cos(t * 7 + ph)
			ww = w * 0.5 * (0.35 + 0.65 * smooth(0, 0.22, t)) * (1 - t ** 3.2) * (1.12 if j % 2 else 0.86)
			q = s * math.cos(0.9 * math.sin(t * 5 + ph)) + o * math.sin(0.9 * math.sin(t * 5 + ph))
			tn = mix(0.12, t1, t ** 0.7) + 0.13 * math.sin(t * 15 + ph)
			sw = 0.9 * t ** 1.2
			n = unit(o * 0.8 + UP * 0.6)
			if j == segs:
				P.tri(prev[0], prev[1], P.vert(p, n, tn, "kelp", sw, g))
			else:
				A = P.vert(p - q * ww, n - q * 0.3, tn - 0.10, "kelp", sw, g)
				B = P.vert(p + q * ww, n + q * 0.3, tn + 0.10, "kelp", sw, g)
				if prev:
					P.tri(prev[0], prev[1], B)
					P.tri(prev[0], B, A)
				prev = (A, B)
	for i in range(9):
		a = i * GOLDEN
		o = Vector((math.cos(a), math.sin(a), 0))
		P.blade(o * 0.05 - UP * 0.03, unit(o + UP * 0.9), P.rnd(0.26, 0.42), 0.070, "kelp", (0.12, 0.66), unit(o + UP), segs=3, droop=0.35, sway=(0.0, 0.40), swing=0.10)
	return P.finish()


def weed(name, seed):
	"""low dark green sea weed: a mop of wavy straps"""
	P = Plant(name, seed)
	P.shade, P.reach = 0.7, 0.18
	count = 34
	for i in range(count):
		k = (i + 0.5) / count
		a = i * GOLDEN + P.rnd(-0.2, 0.2)
		tilt = math.radians(mix(4, 62, k) + P.rnd(-6, 6))
		o = Vector((math.cos(a), math.sin(a), 0))
		d = unit(o * math.sin(tilt) + UP * math.cos(tilt))
		P.blade(o * 0.07 * math.sqrt(k) - UP * 0.03, d, mix(0.34, 0.42, k) * P.rnd(0.85, 1.15), P.rnd(0.060, 0.088), "weed", (0.08, 0.80 + P.rnd(-0.16, 0.20)), unit(o * mix(0.3, 0.9, k) + UP * 0.8), segs=4, droop=mix(0.10, 0.44, k),
			sway=(0.0, 0.62), twist=P.rnd(-1.1, 1.1), swing=0.16, belly=0.45, side=0.10)
	return P.finish()


# ---------------------------------------------------------------- the list

BUSH_B = [(0.0, 0.02, 0.32, 0.27), (0.26, -0.10, 0.20, 0.22), (-0.27, 0.04, 0.23, 0.23), (-0.05, -0.25, 0.17, 0.20), (0.10, 0.25, 0.22, 0.20)]
BUSH_C = [(0.0, 0.0, 0.28, 0.25), (0.23, 0.12, 0.18, 0.21), (-0.21, 0.10, 0.20, 0.21), (0.10, -0.22, 0.16, 0.20), (-0.18, -0.18, 0.14, 0.18)]

SHRUB_A = [(-0.36, -0.12, 0.78, 0.25, 1), (0.02, 0.06, 1.04, 0.27, 0), (0.38, -0.04, 0.84, 0.25, 2), (0.10, -0.36, 0.68, 0.22, 0), (-0.20, 0.32, 0.86, 0.23, 1), (0.28, 0.32, 0.76, 0.22, 2), (0.03, -0.02, 0.60, 0.14, 0)]
SHRUB_B = [(-0.64, -0.12, 1.12, 0.32, 1), (-0.30, 0.18, 1.48, 0.33, 1), (0.12, -0.08, 1.64, 0.34, 2), (0.54, 0.14, 1.42, 0.33, 2), (0.74, -0.28, 1.08, 0.30, 3), (-0.22, -0.48, 1.06, 0.29, 1), (0.22, 0.52, 1.22, 0.30, 2), (0.30, -0.58, 0.98, 0.26, 3), (0.06, 0.02, 0.96, 0.17, 0)]



PLANTS = {
	"grass_a": lambda: grass("pl_grass_a", 1, 20, 0, 0.29, 0.5, "olive", width=0.070, lean=(4, 50), droop=(0.06, 0.30), tone=(0.10, 1.00), stiff=0.55),
	"grass_b": lambda: grass("pl_grass_b", 2, 9, 5, 0.62, 0.7, "fresh", width=0.066, segs=4, droop=(0.20, 0.55), lean=(3, 32), tone=(0.10, 0.98), thin_width=0.038, stiff=0.3),
	"grass_c": lambda: grass("pl_grass_c", 3, 5, 24, 0.42, 0.5, "straw", width=0.046, droop=(0.08, 0.36), lean=(3, 36), tone=(0.12, 0.90), thin_width=0.032, stiff=0.5),
	"dune_a": lambda: grass("pl_dune_a", 91, 12, 30, 0.66, 0.62, "straw", width=0.040, segs=4, droop=(0.16, 0.62), lean=(4, 46), tone=(0.16, 0.94), thin_width=0.026, stiff=0.4),
	"dune_b": lambda: grass("pl_dune_b", 92, 10, 22, 0.50, 0.46, "rush", width=0.042, segs=4, droop=(0.14, 0.50), lean=(4, 52), tone=(0.18, 0.98), thin_width=0.028, stiff=0.4),
	"reed_a": lambda: reed("pl_reed_a", 4),
	"fern_a": lambda: fern("pl_fern_a", 5, 12, 0.56, 0.45, 8, 0.135, 0.054, "gold"),
	"fern_b": lambda: fern("pl_fern_b", 6, 12, 0.38, 0.30, 6, 0.110, 0.050, "fresh"),
	"broad_a": lambda: broad("pl_broad_a", 7, 17, 0.38, 0.150, "fresh", 0.35),
	"broad_b": lambda: broad("pl_broad_b", 8, 20, 0.36, 0.100, "deep", 0.35, tone=(0.18, 0.80), lean=(12, 70)),
	"bush_a": lambda: spray_bush("pl_bush_a", 11, 0.55, 0.9, [(9, 82, 0.40, 0.12), (8, 58, 0.42, 0.20), (6, 34, 0.40, 0.26), (4, 14, 0.36, 0.30)], "gold"),
	"bush_b": lambda: lobe_bush("pl_bush_b", 12, 0.62, BUSH_B, "fresh", 34),
	"bush_c": lambda: lobe_bush("pl_bush_c", 13, 0.56, BUSH_C, "deep", 30, leaves=8, length=0.175, width=0.092, tone=(0.12, 0.92)),
	"flower_w": lambda: flower("pl_flower_w", 21, "white", 9, 0.066, 7),
	"flower_y": lambda: flower("pl_flower_y", 22, "yellow", 9, 0.060, 6, leaf_ramp="olive"),
	"flower_b": lambda: flower("pl_flower_b", 23, "blue", 10, 0.056, 5, leaf_ramp="deep", second="white", fat=0.70),
	"flower_p": lambda: flower("pl_flower_p", 24, "pink", 9, 0.060, 6),
	"moss_a": lambda: moss("pl_moss_a", 31, 0.70, 0.12, 190, 9),
	"moss_c": lambda: moss("pl_moss_c", 33, 0.45, 0.10, 110, 6, seg=9, rings=(0.45, 0.80, 1.0), size=0.060),
	"drape_a": lambda: drape("pl_drape_a", 41, 1.25, [(-0.34, 0.34, 0.72, -0.05), (0.08, 0.46, 1.32, 0.04), (0.46, 0.26, 0.55, 0.06)], 118, 262, 6),
	"drape_b": lambda: drape("pl_drape_b", 42, 1.0, [(-0.22, 0.38, 0.86, 0.02), (0.24, 0.30, 0.50, 0.05)], 110, 262, 6, cols=12),
	"drape_c": lambda: drape("pl_drape_c", 43, 1.5, [(-0.54, 0.30, 0.95, -0.04), (-0.12, 0.42, 0.55, 0.0), (0.34, 0.40, 1.50, 0.03), (0.64, 0.20, 0.45, 0.05)], 122, 236, 7, cols=16),
	"vine_a": lambda: vine("pl_vine_a", 51, [(-0.17, 1.40, -0.05), (0.10, 1.05, 0.06), (0.30, 0.62, 0.05)], step=0.10),
	"vine_b": lambda: vine("pl_vine_b", 52, [(-0.10, 2.40, 0.10), (0.18, 1.45, 0.06)], leaf=0.115, width=0.066, step=0.115),
	"wisteria_a": lambda: wisteria("pl_wisteria_a", 53, [(-0.36, 0.02, 0.66, 0.100, "violet"), (-0.08, -0.02, 0.98, 0.122, "lilac"), (0.22, 0.0, 0.78, 0.108, "violet"), (0.42, 0.02, 0.52, 0.085, "lilac")], 50, 1.05),
	"wisteria_b": lambda: wisteria("pl_wisteria_b", 54, [(-0.50, 0.0, 0.70, 0.098, "violet"), (-0.22, -0.02, 1.16, 0.122, "violet"), (0.10, -0.03, 1.46, 0.128, "lilac"), (0.40, 0.0, 0.86, 0.108, "violet")], 52, 1.30, florets=52),
	"shrub_a": lambda: shrub("pl_shrub_a", 61, 1.1, SHRUB_A, [(0.02, 0.0, 0.38), (-0.14, 0.06, 0.55), (0.20, 0.08, 0.53)]),
	"shrub_b": lambda: shrub("pl_shrub_b", 62, 1.7, SHRUB_B, [(0.02, 0.0, 0.54), (-0.20, -0.02, 0.82), (0.16, 0.08, 0.94), (0.34, -0.16, 0.72)], r0=0.075),
	"pine_a": lambda: tree("pl_pine_a", 81, [(0, 0, 0), (0.10, 0, 0.9), (0.42, 0.05, 1.8), (0.95, 0.0, 2.7), (1.30, 0.0, 3.35)],
		[(1.45, 0.05, 3.55, 1.05, 0.86, 0.42, 30, 1.0), (0.35, 0.35, 2.95, 0.86, 0.72, 0.36, 24, 0.66), (1.95, -0.30, 2.80, 0.80, 0.66, 0.32, 22, 0.78), (-0.45, -0.25, 2.25, 0.70, 0.60, 0.30, 18, 0.46), (0.95, -0.55, 2.35, 0.62, 0.52, 0.28, 16, 0.55)],
		0.145, "deep", tone=(0.34, 1.0), wind=(0.35, 0, 0)),
	"pine_b": lambda: tree("pl_pine_b", 82, [(0, 0, 0), (-0.12, 0, 0.8), (0.10, 0, 1.7), (-0.10, 0, 2.5)],
		[(-0.10, 0.0, 2.75, 0.82, 0.74, 0.40, 26, 1.0), (0.62, 0.10, 2.15, 0.66, 0.56, 0.30, 18, 0.70), (-0.78, -0.10, 1.90, 0.64, 0.54, 0.30, 18, 0.56), (0.15, -0.50, 1.62, 0.50, 0.42, 0.24, 12, 0.48)],
		0.120, "olive", tone=(0.32, 0.96)),
	"oak_a": lambda: tree("pl_oak_a", 83, [(0, 0, 0), (0.08, 0, 0.6), (-0.06, 0, 1.25), (0.05, 0, 1.75)],
		[(0.0, 0.0, 2.45, 1.05, 0.95, 0.72, 34, 1.0), (0.85, 0.10, 1.95, 0.80, 0.70, 0.52, 24, 0.80), (-0.88, 0.05, 1.98, 0.82, 0.72, 0.54, 24, 0.76), (0.18, -0.72, 1.85, 0.74, 0.62, 0.48, 20, 0.80), (-0.10, 0.62, 2.05, 0.74, 0.60, 0.50, 16, 0.84)],
		0.165, "fresh", size=0.165, tone=(0.24, 0.90), leaf=(0.155, 0.082)),
	"palm_a": lambda: palm("pl_palm_a", 84, 3.7, 0.9, 13, 1.75),
	"palm_b": lambda: palm("pl_palm_b", 85, 2.7, -0.6, 12, 1.55),
	"bare_a": lambda: bare("pl_bare_a", 86, 2.9, 9),
	"coral_a": lambda: coral("pl_coral_a", 71, [(0.10, 0.5, 0.24, 2), (0.62, 0.2, 0.24, 2), (0.66, 1.5, 0.22, 1), (0.60, 2.7, 0.24, 2), (0.70, 3.7, 0.22, 1), (0.62, 4.8, 0.22, 2)], "coral", 0.62, 0.056, foot=0.15),
	"coral_b": lambda: coral("pl_coral_b", 72, [(0.10, 1.0, 0.17, 2), (0.66, 0.0, 0.16, 1), (0.62, 1.3, 0.16, 1), (0.66, 2.5, 0.16, 2), (0.62, 3.9, 0.15, 1), (0.66, 5.0, 0.16, 1)], "rose", 0.42, 0.044, foot=0.11),
	"coral_fan": lambda: coral_fan("pl_coral_fan", 73),
	"coral_tube": lambda: coral_tube("pl_coral_tube", 74),
	"coral_plate": lambda: coral_plate("pl_coral_plate", 75),
	"kelp_a": lambda: kelp("pl_kelp_a", 76),
	"weed_a": lambda: weed("pl_weed_a", 77),
}


def main():
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	path = os.path.join(HERE, "plants.json")
	table = json.load(open(path)) if os.path.exists(path) else {}
	for name, fn in PLANTS.items():
		if "all" in which or name in which:
			kit.reset(1)
			table["pl_" + name] = fn()
			print("PLANT pl_%s %s" % (name, table["pl_" + name]))
	known = {"pl_" + n for n in PLANTS}
	with open(path, "w") as f:
		f.write("{\n" + ",\n".join('\t"%s": %s' % (k, json.dumps(table[k])) for k in sorted(table) if k in known) + "\n}\n")


if __name__ == "__main__":
	main()
