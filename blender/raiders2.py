"""The raiders of the last chapter: the Lion's airship and what is left of it, the cook who carries the fire, the diver, and the steamer with the
magnet. Fire is theirs, never a clean lamp. Front = -Y for all of them, ships too."""
from kit import *
import kit
from critter import *
from raiders import flame, brazier
from skin import *
from towers import beam, bolt, lashing, around
from towers2 import anchor
from people import boots, fist, pouch, buckle, walk_spec, limbs, lock, curl
from storm import band
from buildings import barrel_on, crate_on, coil

CRIM, CRIM2, SOOT, SOOT2 = (0.200, 0.012, 0.022), (0.400, 0.040, 0.050), (0.040, 0.036, 0.042), (0.105, 0.095, 0.105)
GILT = (0.66, 0.42, 0.10)


# ------------------------------------------------------------------ the Lion
def lion_head(p, c, s):
	"""the gilded figurehead: a lion roaring, its mane blown back along the bow"""
	c = V(c)
	n0 = len(P(p).chunks)
	g = lambda q, u, a, n: mix((0.50, 0.30, 0.065), (0.74, 0.49, 0.14), 0.5 + fbm(q, 3) * 1.2)
	sk = Skin([(0, 0.35, 0.10, 0.42, 0.44, 0.40), (0, 0.05, 0.12, 0.40, 0.42, 0.36), (0, -0.22, 0.14, 0.32, 0.30, 0.16), (0, -0.46, 0.10, 0.22, 0.17, 0.10), (0, -0.66, 0.07, 0.17, 0.13, 0.09), (0, -0.74, 0.05, 0.08, 0.07, 0.06)], fine=60)
	sk.lay(p, "hull_gold", g, 16, 16, caps=True)
	jw = Skin([(0, -0.05, -0.22, 0.24, 0.05, 0.14), (0, -0.32, -0.34, 0.18, 0.05, 0.12), (0, -0.55, -0.40, 0.11, 0.04, 0.09), (0, -0.62, -0.40, 0.03, 0.02, 0.03)], fine=40)
	jw.lay(p, "hull_gold", g, 9, 12, caps=True)
	sphere(p, "coat_red", 1.0, (0, -0.28, -0.12), scale=(0.19, 0.30, 0.13), seg=10, rings=7)
	sphere(p, "coal", 1.0, (0, -0.735, 0.115), scale=(0.075, 0.05, 0.05), seg=9, rings=6)
	for sx in (-1, 1):
		for y, L, z, d in ((-0.62, 0.17, 0.0, -1), (-0.50, 0.08, 0.0, -1), (-0.40, 0.08, 0.02, -1), (-0.52, 0.14, -0.34, 1), (-0.40, 0.07, -0.31, 1)):
			tusk(p, [V(sx * 0.11, y, z), V(sx * 0.112, y - 0.01, z + d * L * 0.6), V(sx * 0.105, y, z + d * L)], 0.032, "ivory", "ivory", 0.5, 5)
		sphere(p, "ember", 0.045, (sx * 0.185, -0.36, 0.30), seg=8, rings=6)
		dye(slab(p, "hull_gold", [V(sx * 0.06, -0.52, 0.27), V(sx * 0.18, -0.38, 0.38), V(sx * 0.34, -0.14, 0.46)], (sx * 0.3, -0.4, 1), [0.05, 0.12, 0.05], 0.05, 0.0), (0.72, 0.47, 0.13))
		tusk(p, [V(sx * 0.26, 0.02, 0.46), V(sx * 0.32, 0.03, 0.60), V(sx * 0.33, 0.10, 0.70)], 0.10, "brass", "brass", 0.6, 6)
	kit.R.seed(5)
	for ring, (n, r, L, y, w) in enumerate(((13, 0.40, 0.44, 0.02, 0.22), (15, 0.46, 0.66, 0.18, 0.26), (15, 0.46, 0.80, 0.38, 0.28))):
		for k in range(n):
			a = math.radians(-215 + 250 * (k + 0.5 * (ring % 2)) / (n - 1))
			o = V(math.cos(a), 0, math.sin(a))
			q = V(0, y, 0.08) + o * r * 0.85
			d = (o * 0.72 + V(0, 0.80, -0.10)).normalized()
			pts = [q, q + d * L * 0.45 + o * 0.10, q + d * L * 0.80 + o * 0.03, q + d * L + V(0, 0, -0.10)]
			dye(slab(p, "hull_gold", pts, o + V(0, -0.35, 0), [w * 0.7, w, w * 0.7, 0.02], 0.075, 0.0), tuple(x * rnd(0.80, 1.15) for x in (0.60, 0.375, 0.095)))
	M = Matrix.Translation(c) @ Matrix.Diagonal((s, s, s, 1))
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def lion_flag(p, a, w, L, sway=0.0, tatter=0.25, lean=(0, 0, 0), n=V(0, -1, 0), size=0.40, seed=1):
	"""a red banner with the sign on it, hung from its top edge at a"""
	a, n = V(a), V(n).normalized()
	s = V(0, 0, 1).cross(n).normalized()
	def f(u, v):
		rag = tatter * (0.5 + noise.noise(V(u * 5.0, seed, 2))) * (1 if v > 0.999 else 0) + (tatter * 0.6 * (int(u * 10) % 2) if v > 0.999 else 0)
		return a + s * (u - 0.5) * w * (1 + 0.10 * v) + V(lean) * v + n * (0.05 * math.sin(u * 5 + seed) * v + sway * v * v) - V(0, 0, L * v - rag * L)
	hanging(p, "cloth_skin", f, 14, 10, lambda u, v, q: mix(CRIM, CRIM2, 0.45 + 0.55 * math.sin(u * 9 + v * 3 + seed)), out=lambda q: n)
	decal(p, [([(x * size * w, y * size * w) for x, y in pts], c) for pts, c in lion_sign()], lambda x, y: f(0.5 + x / w, min(0.98, 0.42 - y / L)) + n * 0.03, cuts=1)


def pennon(p, a, d, L, w, seed=0.0):
	"""a long black rag with a red stripe"""
	streamer(p, a, d, L, w, (SOOT, SOOT2), 12, 0.07, seed, "cloth_skin", None, True, 0.18)
	streamer(p, V(a) + V(0, 0, 0.014), d, L * 0.96, w * 0.30, (CRIM, CRIM2), 12, 0.07, seed, "cloth_skin", None, False, 0.18)


def ship_line(L, W, z0, depth, sheer=0.35, castle=0.62):
	def at(t, s, sy):
		half = W / 2 * (0.16 + 0.84 * min(1.0, max(0.0, t) / 0.30) ** 0.62) * (1.0 - 0.16 * max(0.0, (t - 0.80) / 0.20))
		up = sheer * max(0.0, 0.28 - t) ** 1.4 * 6.0 + castle * step(0.585, 0.665, t)
		return V(sy * half * (0.30 + 0.70 * s ** 0.55), (t - 0.5) * L + 0.42 * (1 - s) * max(0.0, 0.35 - t), z0 + (depth + up) * s ** 1.12)
	return at


def lionship(kind):
	air = kind == "air"
	reset(990 if air else 991)
	p = "ship"
	part(p)
	L, W = 5.6, 2.10
	at = ship_line(L, W, 0.35, 1.35)
	wood = ("hull_dark", "hull_dark2")
	rows, n = 9, 22
	kit.R.seed(6)
	for sy in (-1, 1):
		for j in range(rows):
			s0, s1 = 0.02 + 0.98 * j / rows, 0.02 + 0.98 * (j + 1) / rows
			pts, nr, ws = [], [], []
			for i in range(n + 1):
				a, b = at(i / n, s0, sy), at(i / n, s1, sy)
				pts.append((a + b) / 2)
				nr.append(V(sy, -1.1 * max(0, 0.32 - i / n) * 3, -0.35 * (1 - s1)))
				ws.append((b - a).length * 1.10 + 0.012)
			slab(p, wood[(j + (sy > 0)) % 2], pts, nr, ws, 0.055, 0, rnd(0.82, 1.18))
		for s_, w, m in ((1.0, 0.15, "brass_dull"), (0.80, 0.075, "brass_dull"), (0.36, 0.07, "timber_dark")):
			pts = [at(i / 30, s_, sy) + V(sy * 0.05, 0, 0.02 if s_ == 1.0 else 0) for i in range(31)]
			slab(p, m, pts, (0, 0, 1) if s_ == 1.0 else [V(sy, -1.1 * max(0, 0.32 - i / 30) * 3, 0) for i in range(31)], w, 0.055, 0.0, 1.1)
		# gilded ribs up the bow and the quarter
		for t in (0.07, 0.17, 0.60, 0.80, 0.97):
			pts = [at(t, s_, sy) + V(sy * 0.045, 0, 0) for s_ in (0.10, 0.35, 0.6, 0.8, 1.0)]
			slab(p, "brass_dull", pts, [V(sy, -1.1 * max(0, 0.32 - t) * 3, 0)] * 5, 0.10, 0.05, 0.0, 1.05)
		# rails
		for t0, t1, m in ((0.03, 0.20, 5), (0.40, 0.57, 5), (0.66, 0.985, 8)):
			tops = []
			for k in range(m):
				q = at(t0 + (t1 - t0) * k / (m - 1), 1.0, sy) - V(sy * 0.03, 0, 0)
				beam(p, q, q + V(0, 0, 0.27), 0.055, 0.055, "timber", up=(0, 1, 0))
				tops.append(q + V(0, 0, 0.30))
			slab(p, "brass_dull" if t0 < 0.1 else "timber", tops, (0, 0, 1), 0.10, 0.05, 0.0, 1.1)
			for q in (tops[0], tops[-1]):
				box(p, "brass_dull", (0.15, 0.15, 0.18), q, bevel=0.02, tint=1.1)
		# the guns: short in the air, run right out when she fights from the ground
		for k, t in enumerate((0.27, 0.40, 0.53, 0.70)):
			c = at(t, 0.70 if t < 0.6 else 0.60, sy) + V(sy * 0.05, 0, 0)
			box(p, "brass_dull", (0.06, 0.50, 0.47), c, bevel=0.012, tint=1.05)
			box(p, "black", (0.08, 0.37, 0.34), c, bevel=0.0)
			dye(slab(p, "hull_skin", [c + V(sy * 0.03, 0, 0.25), c + V(sy * 0.24, 0, 0.17)], (sy * 0.3, 0, 1), 0.46, 0.035, 0.0), (0.36, 0.030, 0.035))
			G_ = 0.34 if air else 0.80
			lathe(p, "iron", [(0.095, 0.0), (0.115, 0.05), (0.095, 0.10), (0.090, G_ * 0.55), (0.105, G_ * 0.60), (0.085, G_ * 0.66), (0.082, G_ - 0.08), (0.115, G_ - 0.06), (0.115, G_), (0.062, G_), (0.055, G_ - 0.12)], c, n=13, rot=(0, 90 * sy, 0), smooth=False)
			band(p, c + V(sy * (G_ - 0.03), 0, 0), V(sy, 0, 0), 0.118, "brass_dull", 0.05)
			sphere(p, "coal", 0.055, c + V(sy * (G_ - 0.08), 0, 0), seg=7, rings=5)
		lion_flag(p, at(0.205, 0.86, sy) + V(sy * 0.10, 0, 0.0), 0.44, 0.95, 0.05, 0.22, n=V(sy, -0.35, 0), seed=1 + sy)
		lion_flag(p, at(0.83, 0.80, sy) + V(sy * 0.10, 0, 0.0), 0.60, 1.05, 0.05, 0.24, n=V(sy, 0, 0), seed=3 + sy)
	# stern, decks, bulkhead with a door
	for k in range(8):
		a, b = at(1.0, 0.06 + 0.118 * k, -1), at(1.0, 0.06 + 0.118 * k, 1)
		z1 = at(1.0, min(1, 0.06 + 0.118 * (k + 1)), 1).z
		box(p, wood[k % 2], (b.x - a.x + 0.06, 0.08, z1 - a.z + 0.02), (0, a.y, (a.z + z1) / 2), bevel=0.01, tint=rnd(0.8, 1.2))
	zd, zc = at(0.45, 0.86, 1).z, at(0.8, 0.90, 1).z
	for t0, t1, z, m in ((0.03, 0.66, zd, 19), (0.62, 0.99, zc, 12)):
		for k in range(m):
			t = t0 + (t1 - t0) * (k + 0.5) / m
			w = at(t, 0.88, 1).x * 2 * 0.98
			box(p, "driftwood" if k % 3 == 0 else "timber_dark", (w, L * (t1 - t0) / m * 0.95, 0.05), (0, (t - 0.5) * L, z + 0.045 * (t < 0.12)), bevel=0.008, tint=rnd(0.75, 1.15))
	yb = (0.625 - 0.5) * L
	w = at(0.63, 0.88, 1).x * 2
	for k in range(9):
		box(p, wood[k % 2], (w / 9 * 0.97, 0.07, zc - zd), ((k - 4) * w / 9, yb, (zd + zc) / 2), bevel=0.01, tint=rnd(0.8, 1.2))
	box(p, "black", (0.40, 0.05, 0.50), (0.32, yb - 0.03, zd + 0.28), bevel=0.0)
	for x in (0.10, 0.54):
		beam(p, (x, yb - 0.05, zd), (x, yb - 0.05, zd + 0.56), 0.07, 0.07, "timber", up=(0, 1, 0))
	beam(p, (-w / 2, yb - 0.04, zc + 0.02), (w / 2, yb - 0.04, zc + 0.02), 0.10, 0.12, "timber")
	for k in range(6):
		beam(p, ((k - 2.5) * w / 6.2, yb, zc), ((k - 2.5) * w / 6.2, yb, zc + 0.27), 0.05, 0.05, "timber", up=(0, 1, 0))
	beam(p, (-w / 2, yb, zc + 0.30), (w / 2, yb, zc + 0.30), 0.09, 0.07, "timber")
	box(p, "timber", (0.40, 0.40, 0.03), (-0.1, -0.2, zd + 0.035), bevel=0.005)
	for k in range(4):
		box(p, "black", (0.045, 0.34, 0.035), (-0.235 + 0.09 * k, -0.2, zd + 0.040), bevel=0.0)
	# the organ on the poop
	yo = 0.415 * L
	box(p, "timber", (1.30, 0.34, 0.42), (0, yo, zc + 0.20), bevel=0.03)
	box(p, "timber_dark", (0.42, 0.05, 0.34), (0, yo - 0.17, zc + 0.20), bevel=0.02)
	tube(p, "brass_dull", [V(math.cos(math.radians(a)) * 0.30, yo - 0.19, zc + 0.20 + math.sin(math.radians(a)) * 0.26) for a in range(0, 181, 18)], 0.035, n=6)
	for sx in (-1, 1):
		beam(p, (sx * 0.66, yo, zc), (sx * 0.66, yo, zc + 0.66), 0.14, 0.14, "timber", up=(0, 1, 0))
	for k, h in enumerate((0.50, 0.66, 0.84, 1.10, 0.84, 0.66, 0.50)):
		pipe(p, (-0.51 + 0.17 * k, yo, zc + 0.40), (0, 0.02, 1), h, 0.080, lambda q, h_, a: mix((0.42, 0.26, 0.07), (0.66, 0.44, 0.13), 0.5 + 0.5 * math.sin(a * 2 + 1)), n=12, rag=0.0, mat="hull_gold", mouth=0.22, inside=(0.08, 0.05, 0.02), wall=0.14, rings=3)
	# keel timbers, a lion at the bow
	for t in (0.35, 0.55, 0.78):
		box(p, "timber_dark", (W * 0.36, 0.16, 0.16), (0, (t - 0.5) * L, 0.33), bevel=0.02)
	pts = [V(0, at(0.0, s_, 1).y - 0.06, at(0.0, s_, 1).z) for s_ in (0.0, 0.25, 0.5, 0.75)]
	slab(p, "brass_dull", pts, (0, -1, 0), 0.17, 0.13, 0.0, 1.05)
	lion_head(p, (0, at(0.0, 0.8, 1).y - 0.02, at(0.0, 0.72, 1).z), 0.80)
	# the crew
	ybow = at(0.085, 1, 1).y
	mate(p, (0.02, ybow + 0.10, zd + 0.09), 8, 0.70, ((-0.02, -0.46, 1.30), (-0.42, -0.10, 0.95)), kind=3, lean=0.05, stride=0.18, hold={0: ("blade", (0.10, -0.45, 1.0))})
	mate(p, (0.42, -0.95, zd + 0.03), 40, 0.62, ((0.42, -0.24, 1.25), (-0.36, -0.22, 0.95)), kind=0, stride=0.16, hold={0: ("blade", (0.5, -0.3, 0.8))})
	mate(p, (-0.45, 0.10, zd + 0.03), -50, 0.62, ((0.40, -0.30, 1.0), (-0.40, -0.20, 1.05)), kind=0, stride=0.16, hold={0: ("blade", (0.6, -0.5, 0.35))})
	mate(p, (0.70, 0.02, zd + 0.03), 65, 0.60, ((0.22, -0.32, 1.02), (-0.22, -0.32, 1.02)), kind=0, stride=0.05)
	mate(p, (-0.05, yb + 0.62, zc + 0.03), 0, 0.64, ((0.26, -0.40, 1.02), (-0.26, -0.40, 1.02)), kind=0, stride=0.08)
	mate(p, (0.62, yb + 0.55, zc + 0.03), 25, 0.60, ((0.34, -0.26, 0.95), (-0.32, -0.24, 0.90)), kind=0, stride=0.12)
	c = V(-0.05, yb + 0.22, zc + 0.46)
	torus(p, "timber", 0.27, 0.032, c, rot=(90, 0, 0), seg=22, segr=6)
	torus(p, "timber", 0.13, 0.022, c, rot=(90, 0, 0), seg=16, segr=5)
	for k in range(8):
		a = k * math.pi / 4
		tube(p, "timber", [c, c + V(math.cos(a) * 0.37, 0, math.sin(a) * 0.37)], 0.017, n=5)
	beam(p, c - V(0, -0.05, 0.46), c + V(0, 0.05, 0.02), 0.11, 0.11, "timber_dark", up=(0, 1, 0))
	barrel_on(p, V(0.60, -0.45, zd + 0.03), 0.55)
	barrel_on(p, V(-0.66, 0.42, zd + 0.03), 0.55)
	crate_on(p, V(-0.40, -1.25, zd + 0.03), 0.26, 20)
	if not air:
		for q in ((0.05, -1.02), (-0.15, 0.28)):
			brazier(p, (q[0], q[1], zd + 0.05), 0.92)
		# the balloon, or what is left of it, over the stern
		def drape(u, v):
			a = -0.4 + 1.9 * u
			x = -0.95 + 2.25 * u + 0.10 * math.sin(v * 7)
			y = yo + 0.05 + 0.62 * v - 0.9 * max(0, u - 0.55) * (1 - v) * 1.4
			over = 1.35 - 0.55 * abs(u - 0.42) * 2
			z = zc + over - (2.05 if u > 0.55 else 1.5) * v ** 1.5 - 0.95 * max(0, u - 0.62) + 0.07 * math.sin(u * 16 + v * 3)
			rag = 0.45 * noise.noise(V(u * 9, 2, 1)) + (0.22 if int(u * 26) % 2 else 0)
			return V(x + 0.55 * max(0, u - 0.6), y, z + (rag if v > 0.999 else 0))
		hanging(p, "cloth_skin", drape, 30, 16, lambda u, v, q: mix(CRIM, CRIM2, 0.5 + 0.5 * math.sin(u * 16 + v * 3)) if not 0.18 < u < 0.34 else mix(SOOT, SOOT2, v), out=lambda q: V(0.35, 0.6, 0.7))
		def drape2(u, v):
			q0 = V(0.92, yo - 0.62, zc + 0.30)
			return q0 + V(0.12 + 0.22 * v + 0.05 * math.sin(u * 9), (u - 0.5) * 1.35, 0.12 - 1.75 * v + 0.16 * abs(u - 0.5) + ((0.3 * noise.noise(V(u * 8, 5, 1)) + (0.2 if int(u * 20) % 2 else 0)) if v > 0.999 else 0))
		hanging(p, "cloth_skin", drape2, 24, 12, lambda u, v, q: mix(CRIM, CRIM2, 0.5 + 0.5 * math.sin(u * 14 + v * 2)), out=lambda q: V(1, 0, 0.1))
		decal(p, [([(x * 0.50, y * 0.50) for x, y in pts], cc) for pts, cc in lion_sign()], lambda x, y: drape2(0.5 + x / 1.35, 0.40 - y / 1.75) + V(0.03, 0, 0), cuts=1)
	else:
		# the balloon
		part("balloon", p, (0, 0, 2.0))
		b = "balloon"
		bc, R_ = V(0, -0.05, 4.55), 1.80
		prof = [(-1.02, 0.18), (-0.93, 0.40), (-0.78, 0.63), (-0.55, 0.83), (-0.25, 0.965), (0.05, 1.0), (0.35, 0.95), (0.62, 0.79), (0.82, 0.55), (0.93, 0.32), (0.97, 0.18)]
		pc_ = curve(prof, 28)
		G2 = 14
		def bal(a, v, l=0.0):
			"""a: angle, 0 = front; v: 0 bottom, 1 top"""
			k = max(0.0, min(1.0, v)) * 28
			i = min(27, int(k))
			z = pc_[i][0] + (pc_[i + 1][0] - pc_[i][0]) * (k - i)
			r = pc_[i][1] + (pc_[i + 1][1] - pc_[i][1]) * (k - i)
			r *= 1.0 + 0.030 * abs(math.sin(a * G2 / 2)) * math.sin(math.pi * v)
			return bc + V(math.sin(a) * (r * R_ + l), -math.cos(a) * (r * R_ + l), z * R_ * 1.04)
		N = G2 * 5
		off = math.pi / G2
		grid = [[bal(j * math.tau / N - off, i / 26) for j in range(N)] for i in range(27)]
		def gore(i, j):
			g_ = (j // 5) % 2
			k = 0.5 + 0.5 * math.sin((j % 5 + 0.5) / 5 * math.pi)
			c = mix(CRIM, CRIM2, k) if g_ == 0 else mix(SOOT, SOOT2, k)
			w_ = noise.noise(V(i * 0.35, j * 0.35, 2))
			return tuple(x * (1 + 0.25 * w_) for x in c)
		lay(b, "cloth_skin", grid, [[gore(i, j) for j in range(N)] for i in range(27)], wrap=True, caps=True, out=lambda q: q - bc, crisp=lambda i, j: gore(i, j))
		decal(b, [([(x * 0.92, y * 0.92) for x, y in pts], cc) for pts, cc in lion_sign()], lambda x, y: bal(x / R_, 0.545 + y * 0.30, 0.035), cuts=3)
		for k in range(8):
			a = (k + 0.5) * math.tau / 8
			rope(b, [bal(a, v, 0.03) for v in [i / 16 for i in range(1, 17)]], 0.034)
			for v in (0.30, 0.52, 0.80):
				sphere(b, "rope", 0.075, bal(a, v, 0.03), seg=8, rings=6)
			q = bal(a, 0.04, 0.03)
			sx = 1 if math.sin(a) > 0 else -1
			tgt = at((0.16, 0.36, 0.64, 0.93)[min(3, int((1 - math.cos(a)) / 2 * 4))], 1.0, sx)
			rope(b, [q, q.lerp(tgt, 0.5) + V(0, 0, -0.03), tgt], 0.030)
			sphere(b, "brass_dull", 0.05, q.lerp(tgt, 0.72), seg=7, rings=5)
		for v, r in ((0.30, 0.036), (0.52, 0.034), (0.06, 0.030)):
			rope(b, [bal(i * math.tau / 48, v + (0.025 * math.cos(i * math.tau / 48 * 8) if v > 0.1 else 0), 0.03) for i in range(49)], r)
		for k in range(8):
			a = k * math.tau / 8
			for s_ in (-1, 1):
				pts = [bal(a + s_ * 0.03, 0.44, 0.04), bal(a + s_ * 0.14, 0.49, 0.05), bal(a + s_ * 0.26, 0.47, 0.05), bal(a + s_ * 0.31, 0.54, 0.04)]
				tube(b, "brass_dull", pts, [0.050, 0.046, 0.034, 0.006], n=5, tint=1.1)
		for i, (a, v) in enumerate(((0.95, 0.66), (-1.05, 0.70), (-0.95, 0.27), (2.2, 0.6))):
			pg = [[bal(a + (x - 0.5) * 0.24, v + (y - 0.5) * 0.12, 0.022) for x in (0, 0.5, 1)] for y in (0, 0.5, 1)]
			lay(b, "cloth_skin", pg, [[(0.13, 0.085, 0.065)] * 3] * 3, out=lambda q: q - bc)
			for k in range(4):
				for e in (0.0, 1.0):
					tube(b, "rope", [bal(a + ((k + 0.5) / 4 - 0.5) * 0.24, v + (e - 0.5) * 0.12 - 0.014, 0.03), bal(a + ((k + 0.5) / 4 - 0.5) * 0.24, v + (e - 0.5) * 0.12 + 0.014, 0.03)], 0.008, n=3)
		top = bc + V(0, 0, 0.90 * R_ * 1.04)
		lathe(b, "brass_dull", [(0.74, -0.10), (0.78, -0.06), (0.70, 0.0), (0.42, 0.10), (0.40, 0.16), (0.22, 0.24), (0.12, 0.34), (0.07, 0.42), (0.11, 0.48), (0.06, 0.54), (0.10, 0.60), (0.05, 0.66), (0.08, 0.72), (0.0, 0.92)], top, n=18, smooth=False, tint=1.1)
		pennon(b, top + V(0.06, 0, 0.58), (1, 0.35, 0.05), 1.7, 0.30, 0.6)
		# baskets of fire on pipes round its waist
		for k, a in enumerate((0.0, 1.62, -1.62)):
			o = V(math.sin(a), -math.cos(a), 0)
			c = bc + o * (R_ + 0.32) + V(0, 0, -0.62 * R_)
			rm = "fire%d" % k
			part(rm, b, c + V(0, 0, 0.9))
			for m in range(9):
				t = m * math.tau / 9
				q = V(math.cos(t), math.sin(t), 0)
				slab(rm, "iron", [c + q * 0.20, c + q * 0.31 + V(0, 0, 0.16), c + q * 0.33 + V(0, 0, 0.34)], q, 0.075, 0.022, 0.0)
			for z, r in ((0.0, 0.215), (0.34, 0.345), (0.17, 0.325)):
				torus(rm, "brass_dull", r, 0.024, c + V(0, 0, z), seg=18, segr=5)
			lathe(rm, "brass_dull", [(0.0, -0.16), (0.07, -0.10), (0.05, -0.05), (0.20, 0.0)], c, n=12, smooth=False)
			for m in range(6):
				sphere(rm, "ember", 0.085, c + around(0.14, m * 1.1, 0.24), seg=7, rings=5)
			flame(rm, c + V(0, 0, 0.26), 1.25, 6)
			h = c + V(0, 0, 0.95) - o * 0.05
			for m in range(4):
				t = m * math.pi / 2 + 0.78
				rope(rm, [c + around(0.34, t, 0.34), h], 0.016)
			sphere(rm, "brass_dull", 0.06, h, seg=8, rings=6)
			rope(b, [h, bal(a, 0.52, 0.05)], 0.028)
			if a:
				pts = curve([tuple(c + V(0, 0, 0.02) - o * 0.30), tuple(c - o * 0.42 + V(0, -0.1, -0.20)), (o.x * 1.25, -0.45, c.z - 0.24), (o.x * 0.75, -0.95, c.z - 0.32), (o.x * 0.32, -1.35, c.z - 0.22)], 18)
				tube(b, "copper_old", [V(*q) for q in pts], 0.060, n=8)
				for i in (3, 8, 13):
					band(b, V(*pts[i]), V(*pts[i + 1]) - V(*pts[i]), 0.070, "brass_dull", 0.05)
				q = bal(a * 0.96, 0.70, 0.12)
				tube(b, "brass_dull", [bal(a * 0.96, 0.70, 0), q, q + V(o.x * 0.26, 0, -0.10)], 0.035, n=6)
				pennon(b, q + V(o.x * 0.24, 0.0, -0.12), (o.x * 0.75, 0.5, -0.45), 1.15, 0.36, 1.0 + a)
		q = V(0.94, 0.46 * L, zc + 0.25)
		beam(p, q, q + V(0, 0, 0.95), 0.10, 0.10, "brass_dull", up=(0, 1, 0))
		pennon(p, q + V(0.05, 0, 0.90), (0.85, 0.5, -0.12), 1.15, 0.42, 3.0)
	marker("lamp", (0, -0.9, zd + 0.8), p)
	build_objects()
	if air:
		def go(k):
			d = {p: lambda ph: ((0, 0, S(ph, 0.09 * k)), (S(ph, 1.6 * k, 0.2), S(ph, 2.4 * k), 0), None), "balloon": lambda ph: (None, (S(ph, 1.6 * k, 0.4), -S(ph, 2.2 * k, 0.1), 0), None)}
			for i in range(3):
				d["fire%d" % i] = lambda ph, i=i: (None, (S(ph, 5 * k, i * 0.3), S(ph, 5 * k, i * 0.2 + 0.1), 0), None)
			return d
		anims({"fly": (70, go(1.0)), "walk": (70, go(1.0)), "idle": (90, go(0.8)), "fire": (24, {p: lambda ph: (None, (0, 7 * math.sin(math.pi * 2 * ph) * (1 - ph), 0), None)})}, n=14)
	else:
		anims({"walk": (40, {p: lambda ph: ((0, 0, 0.03 * abs(S(ph))), (S(ph, 1.2), S(ph, 2.0, 0.2), 0), None)}), "idle": (70, {p: lambda ph: (None, (S(ph, 0.5), S(ph, 0.8, 0.2), 0), None)}),
			"fire": (24, {p: lambda ph: ((0.10 * math.sin(math.pi * 2 * ph) * (1 - ph), 0, 0), (0, 8 * math.sin(math.pi * 2 * ph) * (1 - ph), 0), None)})}, n=14)
	export("lionship" if air else "liondeck", ao_dist=0.5)


# ------------------------------------------------------------------ the cook
def face(p, hc, s=1.0, brow="coat_char", grin=True):
	"""a weathered face with something to say"""
	sphere(p, "skin_wind", 0.195 * s, hc, scale=(0.94, 0.98, 1.10), seg=18, rings=13)
	sphere(p, "skin_wind", 1.0, hc + V(0, -0.09 * s, -0.13 * s), scale=(0.115 * s, 0.10 * s, 0.085 * s), seg=11, rings=8)
	sphere(p, "skin_wind", 1.0, hc + V(0, -0.215 * s, -0.012 * s), scale=(0.042 * s, 0.060 * s, 0.055 * s), seg=9, rings=7, tint=0.88)
	for sx in (-1, 1):
		e = hc + V(sx * 0.076 * s, -0.168 * s, 0.045 * s)
		sphere(p, "white", 0.034 * s, e, scale=(1.1, 0.6, 0.80), seg=9, rings=7)
		sphere(p, "eye_dark", 0.016 * s, e + V(-sx * 0.004, -0.018, -0.002) * s, seg=7, rings=5)
		slab(p, brow, [e + V(-sx * 0.055, -0.026, 0.012) * s, e + V(sx * 0.010, -0.034, 0.050) * s, e + V(sx * 0.070, -0.004, 0.056) * s], (0, -1, 0.3), [0.030 * s, 0.042 * s, 0.018 * s], 0.024 * s)
		sphere(p, "skin_wind", 1.0, hc + V(sx * 0.188, 0.01, -0.010) * s, scale=(0.022 * s, 0.040 * s, 0.050 * s), seg=8, rings=6, tint=0.9)
	if grin:
		sphere(p, "mouth", 1.0, hc + V(0, -0.168, -0.115) * s, scale=(0.092 * s, 0.032 * s, 0.040 * s), seg=11, rings=7)
		slab(p, "ivory", [hc + V(-0.075, -0.180, -0.095) * s, hc + V(0, -0.204, -0.104) * s, hc + V(0.075, -0.180, -0.095) * s], (0, -1, 0), 0.026 * s, 0.012 * s, 0.0, 1.15)
		slab(p, "ivory", [hc + V(-0.060, -0.180, -0.128) * s, hc + V(0, -0.198, -0.136) * s, hc + V(0.060, -0.180, -0.128) * s], (0, -1, 0), 0.020 * s, 0.012 * s, 0.0, 1.05)


def patch(p, c, n, w, h, mat, turn=0.0):
	"""a square of other cloth, sewn on"""
	c, n = V(c), V(n).normalized()
	s = V(0, 0, 1).cross(n).normalized()
	u = n.cross(s)
	a = math.radians(turn)
	s, u = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)
	slab(p, mat, [c - u * h / 2, c + u * h / 2], n, w, 0.016, 0.0)
	for k in range(3):
		t = (k - 1) / 3
		for e in (-1, 1):
			tube(p, "rope", [c + s * w * t + u * e * h * 0.40 + n * 0.018, c + s * w * t + u * e * h * 0.62 + n * 0.008], 0.007, n=3)
			tube(p, "rope", [c + u * h * t + s * e * w * 0.40 + n * 0.018, c + u * h * t + s * e * w * 0.62 + n * 0.008], 0.007, n=3)


def cook():
	reset(1000)
	part("root")
	part("hips", "root", (0, 0, 0.60))
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.150
		part("leg_" + nm, "hips", (x, 0, 0.60))
		tube("leg_" + nm, "trouser_wine", [(x * 0.9, 0, 0.70), (x * 1.1, -0.015, 0.54), (x * 1.08, -0.01, 0.38), (x, 0, 0.30)], [0.150, 0.185, 0.175, 0.130], n=12)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.36))
		torus("shin_" + nm, "trouser_wine", 0.118, 0.042, (x, 0, 0.32), rot=(6, 0, 0), seg=16, segr=6, tint=1.15)
		tube("shin_" + nm, "skin_wind", [(x, 0, 0.36), (x, 0.01, 0.16)], [0.072, 0.066], n=9)
		boots("shin_" + nm, x, 0.98)
		buckle("shin_" + nm, (x, -0.105, 0.155), 0.07, 0.055)
	patch("leg_R", (0.20, -0.180, 0.52), (0.35, -1, 0.1), 0.13, 0.13, "sail", 12)
	patch("leg_L", (-0.27, -0.135, 0.46), (-0.75, -0.8, 0), 0.11, 0.11, "coat_ash", -10)
	b = "body"
	part(b, "hips", (0, 0, 0.70))
	tk = Skin([(0, 0, 0.62, 0.215, 0.175, 0.175), (0, 0, 0.74, 0.225, 0.185, 0.185), (0, 0.0, 0.92, 0.285, 0.215, 0.215), (0, 0.01, 1.08, 0.325, 0.215, 0.215), (0, 0.02, 1.19, 0.255, 0.165, 0.165), (0, 0.02, 1.26, 0.13, 0.11, 0.11)], up=(0, -1, 0), fine=50)
	tk.lay(b, "cloth_skin", lambda q, u, a, n: mix((0.42, 0.38, 0.30), (0.66, 0.60, 0.49), 0.55 + fbm(V(q.x * 2.4, q.y, q.z), 3) * 1.4), 18, 22, caps=True)
	sphere(b, "skin_wind", 1.0, (0, -0.135, 1.13), scale=(0.105, 0.095, 0.145), seg=12, rings=9)
	for sx in (-1, 1):
		slab(b, "sail", [V(sx * 0.145, -0.125, 1.25), V(sx * 0.125, -0.225, 1.13), V(sx * 0.045, -0.235, 0.98)], (sx * 0.2, -1, 0.2), [0.07, 0.085, 0.03], 0.025, 0.0, 1.05)
		# the harness that holds the pot on
		pts = [tk.at(0.92, math.radians(90 + sx * 62), 0.025), tk.at(0.80, math.radians(90 + sx * 48), 0.025), tk.at(0.62, math.radians(90 + sx * 46), 0.025), tk.at(0.42, math.radians(90 + sx * 58), 0.025), tk.at(0.32, math.radians(90 + sx * 100), 0.025)]
		slab(b, "leather", [q for q, _ in pts], [n for _, n in pts], 0.085, 0.022, 0.0, 1.0)
		buckle(b, tuple(tk.at(0.60, math.radians(90 + sx * 46), 0.055)[0]), 0.085, 0.085)
	for k in range(3):
		tube(b, "rope", [V(-0.05, -0.232, 1.00 - 0.055 * k), V(0.05, -0.236, 0.985 - 0.055 * k)], 0.010, n=4)
	lathe(b, "scarf_blood", [(0.225, 0.68), (0.262, 0.70), (0.262, 0.80), (0.235, 0.82)], n=22, scale=(1.0, 0.84, 1.0))
	lathe(b, "leather", [(0.236, 0.66), (0.256, 0.665), (0.256, 0.715), (0.236, 0.72)], n=22, scale=(1.0, 0.84, 1.0), tint=0.7)
	buckle(b, (0, -0.225, 0.70), 0.13, 0.10)
	pouch(b, (-0.25, -0.03, 0.62), 0.13, 0.15, 0.09, 80)
	for k in range(3):
		torus(b, "rope", 0.055, 0.012, (-0.19, -0.17, 0.66 - 0.02 * k), rot=(80, 0, 20), seg=12, segr=4)
	for k in range(2):
		streamer(b, (-0.20, 0.14, 0.76), (-0.5, 0.9, -0.15 - 0.2 * k), 0.42, 0.10, ((0.20, 0.022, 0.025), (0.40, 0.055, 0.050)), 9, 0.10, 1.0 + k, "cloth_skin", None, False, 0.2)
	# head
	h = "head"
	part(h, b, (0, 0, 1.24))
	hc = V(0, -0.055, 1.445)
	tube(h, "skin_wind", [V(0, 0, 1.18), hc], [0.105, 0.105], n=10)
	face(h, hc)
	for sx in (-1, 1):
		tube(h, "coat_char", [hc + V(sx * 0.005, -0.232, -0.062), hc + V(sx * 0.075, -0.232, -0.082), hc + V(sx * 0.150, -0.180, -0.070), hc + V(sx * 0.200, -0.150, -0.030), hc + V(sx * 0.196, -0.150, 0.012), hc + V(sx * 0.165, -0.160, 0.006)], [0.022, 0.034, 0.026, 0.016, 0.010, 0.003], n=7)
		for k in range(5):
			a = math.radians(-5 + 28 * k)
			q = hc + V(sx * math.cos(a) * 0.180, math.sin(a) * 0.170, 0.01)
			tube(h, "coat_char", [q, q + V(sx * 0.035, 0.03, -0.075), q + V(sx * 0.060, 0.035, -0.135), q + V(sx * 0.085, 0.02, -0.120)], [0.042, 0.046, 0.026, 0.005], n=6)
	torus(h, "brass", 0.040, 0.010, hc + V(-0.200, -0.015, -0.088), rot=(80, 0, 80), seg=14, segr=5, tint=1.2)
	sphere(h, "scarf_blood", 0.210, hc + V(0, 0.005, 0.040), scale=(0.99, 1.0, 1.0), seg=20, rings=13)
	bm = P(h).chunks[-1][0]
	bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < hc.z + 0.078], context="VERTS")
	torus(h, "scarf_blood", 0.200, 0.020, hc + V(0, 0.004, 0.088), seg=22, segr=5)
	decal(h, [([(x * 0.085, y * 0.085) for x, y in pts], c) for pts, c in skull_sign()], lambda x, y: hc + V(0, 0.005, 0.040) + V(x, -math.sqrt(max(0.001, 0.0445 - x * x - (y + 0.115) ** 2)), y + 0.115) * 1.03, cuts=0)
	for sx in (-1, 1):
		streamer(h, hc + V(0.02 * sx, 0.20, 0.09), (0.35 * sx, 1.0, 0.45), 0.30, 0.11, ((0.22, 0.025, 0.028), (0.42, 0.060, 0.052)), 7, 0.10, 2.0 + sx, "cloth_skin", None, False, 0.4)
	# arms: shirt sleeves rolled to the elbow, one hand a fist, the other the ladle
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.305, 0.02, 1.125)
		part("arm_" + nm, b, sh)
		el = sh + V(sd * 0.085, 0.01, -0.235)
		hd = el + V(sd * 0.02, -0.035, -0.235)
		tube("arm_" + nm, "sail", [sh + V(-sd * 0.05, 0, 0.03), sh.lerp(el, 0.45) + V(sd * 0.02, 0, 0), el], [0.110, 0.130, 0.105], n=10, tint=0.72)
		torus("arm_" + nm, "sail", 0.090, 0.036, el + V(0, 0, 0.01), seg=14, segr=6, tint=0.80)
		part("fore_" + nm, "arm_" + nm, el)
		tube("fore_" + nm, "skin_wind", [el, el.lerp(hd, 0.4), el.lerp(hd, 0.92)], [0.075, 0.078, 0.052], n=9)
		tube("fore_" + nm, "leather", [el.lerp(hd, 0.60), el.lerp(hd, 0.88)], [0.070, 0.062], n=10, tint=0.7)
		fist("fore_" + nm, hd, 1.12, "skin_wind", None, sd)
	hd = V(0.41, -0.015, 0.655)
	ld = V(0.0, -1.0, 0.18).normalized()
	hd = hd + V(0, -0.02, -0.035)
	tube("fore_R", "timber", [hd - ld * 0.22, hd + ld * 0.18, hd + ld * 0.44 + V(0, 0, 0.02), hd + ld * 0.60 + V(0, 0, 0.07)], [0.030, 0.024, 0.024, 0.032], n=7)
	lc = hd + ld * 0.72 + V(0, 0, 0.11)
	lathe("fore_R", "copper_old", [(0.0, -0.10), (0.070, -0.085), (0.112, -0.03), (0.122, 0.025), (0.104, 0.025), (0.090, -0.02), (0.0, -0.055)], lc, n=16, rot=(25, 0, 0))
	torus("fore_R", "brass_dull", 0.116, 0.014, lc + V(0, 0.0, 0.022), rot=(25, 0, 0), seg=18, segr=5)
	sphere("fore_R", "ember", 0.055, lc + V(0, 0, 0.0), seg=8, rings=5)
	# the pot
	part("pot", b, (0, 0.20, 1.10))
	pc_ = V(0, 0.475, 1.02)
	cop = lambda q, h_, a=0: mix(mix((0.28, 0.150, 0.065), (0.50, 0.290, 0.120), 0.5 + fbm(q, 3) * 1.3), (0.115, 0.185, 0.190), step(0.10, 0.36, fbm(q, 2.6, 5)) * 0.7)
	pk = curve([(0.0, -0.36), (0.17, -0.345), (0.315, -0.23), (0.365, -0.05), (0.345, 0.12), (0.265, 0.245), (0.250, 0.30)], 18)
	grid = [[pc_ + V(math.cos(j * math.tau / 22) * r, math.sin(j * math.tau / 22) * r, z) for j in range(22)] for r, z in pk]
	lay("pot", "hull_copper", grid, [[cop(q, 0) for q in r_] for r_ in grid], wrap=True, out=lambda q: q - pc_)
	torus("pot", "copper_old", 0.268, 0.034, pc_ + V(0, 0, 0.305), seg=24, segr=7, tint=1.2)
	torus("pot", "copper_old", 0.350, 0.020, pc_ + V(0, 0, 0.10), seg=26, segr=5)
	torus("pot", "copper_old", 0.300, 0.022, pc_ + V(0, 0, -0.25), seg=24, segr=5)
	cyl("pot", "ember", 0.235, 0.02, pc_ + V(0, 0, 0.235), n=18)
	flame("pot", pc_ + V(-0.06, -0.02, 0.24), 0.80, 6)
	flame("pot", pc_ + V(0.09, 0.05, 0.24), 0.62, 5)
	for sx in (-1, 1):
		tube("pot", "copper_old", [pc_ + V(sx * 0.27, 0, 0.27), pc_ + V(sx * 0.42, 0, 0.30), pc_ + V(sx * 0.44, 0, 0.16), pc_ + V(sx * 0.35, 0, 0.08)], 0.026, n=7)
		sphere("pot", "copper_old", 0.052, pc_ + V(sx * 0.345, -0.10, 0.03), seg=9, rings=6)
		rope("pot", [pc_ + V(sx * 0.33, -0.12, 0.10), pc_ + V(sx * 0.30, -0.30, 0.16), V(sx * 0.18, 0.10, 1.24)], 0.026)
	for k in range(3):
		rope("pot", [pc_ + V(math.cos(t) * 0.378, math.sin(t) * 0.378, -0.10 - 0.05 * k + 0.02 * math.sin(3 * t)) for t in [i * math.tau / 20 for i in range(21)]], 0.022)
	part("lid", "pot", pc_ + V(0, 0.27, 0.32))
	def lid():
		lathe("lid", "copper_old", [(0.272, 0.0), (0.285, 0.02), (0.272, 0.05), (0.20, 0.115), (0.08, 0.150), (0.0, 0.155)], (0, 0, 0), n=20, tint=1.15)
		lathe("lid", "coal", [(0.262, 0.005), (0.19, 0.09), (0.0, 0.13)], (0, 0, 0), n=16)
		lathe("lid", "copper_old", [(0.035, 0.15), (0.035, 0.185), (0.075, 0.20), (0.075, 0.235), (0.0, 0.25)], (0, 0, 0), n=12, tint=1.25)
		for k in range(8):
			sphere("lid", "brass_dull", 0.016, around(0.262, k * math.pi / 4, 0.055), seg=6, rings=4)
	turned("lid", Matrix.Translation(pc_ + V(0, 0.27, 0.33)) @ Matrix.Rotation(math.radians(-52), 4, "X") @ Matrix.Translation((0, -0.27, 0)), lid)
	marker("lamp", tuple(pc_ + V(0, 0, 0.6)), "pot")
	build_objects()
	w, i = walk_spec(44, 62, 40, 52, 0.085, 8.0,
		extra_walk={"arm_R": lambda ph: (None, (62 + S(ph, 14, 0.5), 0, 6), None), "fore_R": lambda ph: (None, (58 + S(ph, 12, 0.2), 0, 0), None), "body": lambda ph: ((0, 0, 0), (20, S(ph, 4), S(ph, 9)), None), "head": lambda ph: (None, (-15 + S(ph * 2, 3), 0, -S(ph, 9)), None),
			"hips": lambda ph: ((0, 0, 0.09 * abs(S(ph))), None, None), "pot": lambda ph: ((0, 0, 0.025 * S(ph * 2, 1, 0.2)), (S(ph * 2, 5, 0.2), S(ph, 6), 0), None), "lid": lambda ph: (None, (-6 + S(ph * 2, 14, 0.1), 0, 0), None)},
		extra_idle={"arm_R": lambda ph: (None, (50 + S(ph, 8), 0, 0), None), "fore_R": lambda ph: (None, (70 + S(ph * 2, 10), 0, 0), None), "lid": lambda ph: (None, (S(ph * 2, 6), 0, 0), None)})
	th = dict(i)
	e_ = lambda ph: math.sin(math.pi * min(1, ph * 1.1)) ** 0.8
	th["arm_R"] = lambda ph: (None, (60 + 130 * max(0, S(ph)) - 40 * max(0, -S(ph)), 0, 0), None)
	th["fore_R"] = lambda ph: (None, (60 * (1 - max(0, -S(ph))), 0, 0), None)
	th["body"] = lambda ph: (None, (10 * S(ph, -1), 0, 16 * S(ph)), None)
	anims(limbs({"walk": (13, w), "idle": (40, i), "throw": (20, th)}), n=14)
	export("cook", ao_dist=0.2, ao_k=0.55)


# ------------------------------------------------------------------ the diver
def raiddiver():
	reset(1010)
	part("root")
	part("hips", "root", (0, 0, 0.62))
	SUIT, SUIT2, CAN = (0.300, 0.085, 0.030), (0.480, 0.165, 0.060), (0.52, 0.45, 0.34)
	suit = lambda q, *_: mix(SUIT, SUIT2, 0.5 + fbm(V(q.x * 1.5, q.y * 1.5, q.z * 3.0), 3.2) * 1.4)
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.165
		part("leg_" + nm, "hips", (x, 0, 0.62))
		lg = Skin([(x * 0.9, 0, 0.74, 0.150, 0.150, 0.150), (x * 1.05, -0.01, 0.58, 0.168, 0.168, 0.168), (x, 0, 0.40, 0.140, 0.140, 0.140), (x, 0, 0.32, 0.120, 0.120, 0.120)], up=(0, -1, 0), bump=lambda u, a, q: 0.016 * math.sin(q.z * 55), fine=30)
		lg.lay("leg_" + nm, "cloth_skin", suit, 14, 13, caps=True)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.36))
		sn = Skin([(x, 0, 0.38, 0.128, 0.128, 0.128), (x, 0, 0.26, 0.120, 0.120, 0.120), (x, 0.01, 0.16, 0.090, 0.090, 0.090)], up=(0, -1, 0), bump=lambda u, a, q: 0.012 * math.sin(q.z * 60), fine=30)
		sn.lay("shin_" + nm, "cloth_skin", suit, 9, 13, caps=True)
		for z, m, r in ((0.175, "coat_char", 0.100), (0.135, "brass_dull", 0.106)):
			lathe("shin_" + nm, m, [(r, -0.025), (r * 1.10, -0.012), (r * 1.10, 0.012), (r, 0.025)], (x, 0.01, z), n=14, smooth=False)
		# a flipper of beaten bronze
		sphere("shin_" + nm, "copper_old", 1.0, (x, 0.0, 0.07), scale=(0.105, 0.13, 0.075), seg=12, rings=8)
		tips = [V(x + (k - 1.5) * 0.115, -0.50 + 0.03 * abs(k - 1.5), 0.035) for k in range(4)]
		r0 = V(x, -0.06, 0.085)
		for a, c in zip(tips, tips[1:]):
			m = (a + c) * 0.5 + V(0, 0.035, 0)
			for sg in (1, -1):
				lay("shin_" + nm, "hull_copper", [[r0 + V(0, 0, 0.012 * sg)] * 3, [r0.lerp(a, 0.55) + V(0, 0, 0.010 * sg), r0.lerp(m, 0.55) + V(0, 0, -0.008 + 0.010 * sg), r0.lerp(c, 0.55) + V(0, 0, 0.010 * sg)], [a, m, c]], [[(0.22, 0.125, 0.070)] * 3, [(0.30, 0.175, 0.090)] * 3, [(0.44, 0.270, 0.120)] * 3], out=lambda q, sg=sg: V(0, 0, sg))
		for t in tips:
			tube("shin_" + nm, "brass_dull", [r0 + V(0, 0, 0.01), r0.lerp(t, 0.5) + V(0, 0, 0.012), t], [0.022, 0.016, 0.008], n=5)
	b = "body"
	part(b, "hips", (0, 0, 0.72))
	tk = Skin([(0, 0, 0.62, 0.235, 0.200, 0.200), (0, 0, 0.76, 0.265, 0.225, 0.215), (0, 0, 0.94, 0.315, 0.260, 0.235), (0, 0, 1.10, 0.335, 0.255, 0.225), (0, 0, 1.22, 0.265, 0.205, 0.185), (0, 0, 1.28, 0.18, 0.15, 0.14)], up=(0, -1, 0), bump=lambda u, a, q: 0.010 * math.sin(q.z * 42), fine=50)
	def bodyc(q, u, a, n):
		c = suit(q)
		return mix(c, CAN, step(0.02, 0.06, math.sin(q.z * 21 + q.x * 6)) * (0.9 if q.x < -0.05 and q.z > 0.92 else 0.0))
	tk.lay(b, "cloth_skin", bodyc, 22, 24, caps=True)
	patch(b, tk.at(0.62, math.radians(142), 0.012)[0], tk.at(0.62, math.radians(142))[1], 0.17, 0.16, "scarf_blood", 8)
	patch(b, tk.at(0.45, math.radians(55), 0.012)[0], tk.at(0.45, math.radians(55))[1], 0.13, 0.12, "sail", -10)
	lathe(b, "leather", [(0.262, 0.67), (0.290, 0.68), (0.290, 0.76), (0.262, 0.77)], n=22, scale=(1.0, 0.86, 1.0), tint=0.75)
	buckle(b, (0, -0.255, 0.715), 0.14, 0.11)
	pouch(b, (-0.29, 0.0, 0.62), 0.15, 0.17, 0.10, 90)
	torus(b, "iron", 0.050, 0.014, (0.20, -0.21, 0.66), rot=(80, 0, 20), seg=14, segr=5)
	for sx in (-1, 1):
		pts = [tk.at(u, math.radians(90 + sx * d), 0.022) for u, d in ((0.90, 50), (0.72, 36), (0.50, 40), (0.28, 62))]
		slab(b, "leather", [q for q, _ in pts], [n for _, n in pts], 0.075, 0.022, 0.0, 0.8)
	buckle(b, tuple(tk.at(0.60, math.radians(52), 0.055)[0]), 0.085, 0.09)
	# collar and helmet
	h = "head"
	part(h, b, (0, 0, 1.26))
	lathe(b, "brass_dull", [(0.345, 1.14), (0.355, 1.17), (0.300, 1.23), (0.245, 1.275), (0.225, 1.29)], n=22, scale=(1.0, 0.86, 1.0), smooth=False)
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		sphere(b, "brass", 0.026, (math.cos(a) * 0.335, math.sin(a) * 0.288, 1.185), seg=7, rings=5)
	hc = V(0, 0.0, 1.545)
	cp = lambda q, u, a, n: mix(mix((0.34, 0.110, 0.045), (0.52, 0.215, 0.090), 0.5 + fbm(q, 3) * 1.4), (0.46, 0.29, 0.11), step(0.16, 0.38, fbm(q, 4, 3)) * 0.6)
	hs = Skin([(0, 0.275, 1.545, 0.09, 0.09, 0.09), (0, 0.24, 1.55, 0.19, 0.19, 0.19), (0, 0.12, 1.55, 0.275, 0.285, 0.265), (0, -0.03, 1.55, 0.29, 0.30, 0.28), (0, -0.17, 1.55, 0.255, 0.265, 0.255), (0, -0.225, 1.55, 0.235, 0.235, 0.235)], fine=40)
	hs.lay(h, "hull_copper", cp, 16, 26, caps=False)
	torus(h, "brass_dull", 0.228, 0.042, (0, -0.225, 1.55), rot=(90, 0, 0), seg=30, segr=7, tint=1.15)
	for k in range(12):
		a = k * math.tau / 12
		sphere(h, "brass", 0.017, (math.cos(a) * 0.232, -0.268, 1.55 + math.sin(a) * 0.232), seg=6, rings=4)
	lathe(h, "brass_dull", [(0.24, 1.275), (0.262, 1.285), (0.262, 1.325), (0.235, 1.335)], n=22, smooth=False)
	for sx in (-1, 1):
		cyl(h, "black", 0.085, 0.03, (sx * 0.272, -0.01, 1.55), n=16, rot=(0, 90 * sx, 0))
		torus(h, "brass_dull", 0.094, 0.022, (sx * 0.292, -0.01, 1.55), rot=(0, 90, 0), seg=18, segr=6, tint=1.1)
		for k in (-1, 0, 1):
			tube(h, "brass_dull", [(sx * 0.302, -0.01 + 0.042 * k, 1.47), (sx * 0.302, -0.01 + 0.042 * k, 1.63)], 0.009, n=4)
	pts = [hs.at(u, math.pi / 2, 0.010) for u in (0.30, 0.50, 0.72, 0.92)]
	slab(h, "brass_dull", [q for q, _ in pts], [n for _, n in pts], 0.13, 0.03, 0.0, 1.1)
	box(h, "brass_dull", (0.09, 0.07, 0.07), (0, -0.05, 1.875), bevel=0.015)
	patch(h, hs.at(0.55, math.radians(138), 0.006)[0], hs.at(0.55, math.radians(138))[1], 0.15, 0.13, "scarf_blood", 10)
	# who is in there
	fc = V(0, -0.03, 1.53)
	sphere(h, "black", 0.20, (0, 0.0, 1.55), seg=14, rings=9)
	face(h, fc, 0.86, "hair_red")
	for k in range(11):
		a = math.radians(-160 + 14 * k)
		q = fc + V(math.cos(a) * 0.145, -0.115, math.sin(a) * 0.125 - 0.02)
		tube(h, "hair_red", [q, q + V(math.cos(a) * 0.02, -0.055, -0.04), q + V(math.cos(a) * 0.03, -0.045, -0.095)], [0.036, 0.040, 0.008], n=6, tint=rnd(0.9, 1.4))
	for sx in (-1, 1):
		tube(h, "hair_red", [fc + V(sx * 0.004, -0.205, -0.050), fc + V(sx * 0.065, -0.208, -0.070), fc + V(sx * 0.125, -0.165, -0.050), fc + V(sx * 0.150, -0.150, -0.010)], [0.020, 0.032, 0.020, 0.004], n=6, tint=1.3)
	# arms and gloves
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.335, 0.0, 1.115)
		part("arm_" + nm, b, sh)
		el = sh + V(sd * 0.09, 0.01, -0.245)
		hd = el + V(sd * 0.02, -0.04, -0.245)
		am = Skin([(*(sh + V(-sd * 0.06, 0, 0.04)), 0.125, 0.125, 0.125), (*sh.lerp(el, 0.4), 0.140, 0.140, 0.140), (*el, 0.115, 0.115, 0.115)], up=(0, -1, 0), bump=lambda u, a, q: 0.013 * math.sin(q.z * 52), fine=24)
		am.lay("arm_" + nm, "cloth_skin", (lambda q, u, a, n: mix(suit(q), CAN, 0.85 if 0.45 < u < 0.80 else 0)) if sd < 0 else suit, 12, 13, caps=True)
		part("fore_" + nm, "arm_" + nm, el)
		fm = Skin([(*el, 0.112, 0.112, 0.112), (*el.lerp(hd, 0.35), 0.108, 0.108, 0.108), (*el.lerp(hd, 0.6), 0.080, 0.080, 0.080)], up=(0, -1, 0), bump=lambda u, a, q: 0.011 * math.sin(q.z * 60), fine=24)
		fm.lay("fore_" + nm, "cloth_skin", suit, 8, 12, caps=True)
		tube("fore_" + nm, "leather", [el.lerp(hd, 0.52), el.lerp(hd, 0.92)], [0.092, 0.082], n=11, tint=0.65)
		for k in range(2):
			torus("fore_" + nm, "rope", 0.094, 0.015, el.lerp(hd, 0.56 + 0.09 * k), rot=(8, 0, 0), seg=14, segr=4)
		fist("fore_" + nm, hd, 1.35, "leather", None, sd)
	# the hook he climbs with
	hd = V(0.445, -0.06, 0.60)
	d = V(0.05, -1, 0.10).normalized()
	tube("fore_R", "copper_old", [hd - d * 0.16, hd + d * 0.42], 0.034, n=8)
	band("fore_R", hd + d * 0.10, d, 0.042, "brass_dull", 0.05)
	tp = hd + d * 0.42
	for k in range(4):
		a = k * math.pi / 2 + 0.78
		o = V(math.cos(a), 0, math.sin(a))
		tube("fore_R", "brass_dull", [tp - d * 0.03, tp + d * 0.05 + o * 0.10, tp - d * 0.02 + o * 0.19, tp - d * 0.14 + o * 0.22], [0.032, 0.032, 0.024, 0.004], n=7, tint=1.1)
		tusk("fore_R", [tp + o * 0.18, tp + d * 0.03 + o * 0.22, tp + d * 0.04 + o * 0.28], 0.018, "brass_dull", "brass", 0.5, 5)
	rope("fore_R", sag(hd - d * 0.15, V(0.27, -0.10, 0.74), 0.22, 9), 0.018)
	# the float on his back, and the fire in its cage
	part("float", b, (0, 0.22, 1.10))
	fl = V(0, 0.42, 1.14)
	G_ = [[fl + V(math.cos(j * math.tau / 24) * math.cos(e) * 0.29, math.sin(j * math.tau / 24) * math.cos(e) * 0.25, math.sin(e) * 0.27) for j in range(24)] for e in [math.radians(-86 + 172 * i / 11) for i in range(12)]]
	lay("float", "float_skin", G_, wrap=True, caps=True, out=lambda q: q - fl, crisp=lambda i, j: tuple(x * rnd(0.88, 1.12) for x in ((0.42, 0.055, 0.045) if (j // 4) % 2 else (0.62, 0.54, 0.42))))
	rope("float", [fl + V(math.cos(t) * 0.305, math.sin(t) * 0.265, 0.02 + 0.05 * math.sin(3 * t)) for t in [i * math.tau / 22 for i in range(23)]], 0.022)
	cb = fl + V(0, 0, 0.25)
	for z, r in ((0.0, 0.165), (0.17, 0.168), (0.36, 0.135)):
		torus("float", "brass_dull", r, 0.020 if z else 0.032, cb + V(0, 0, z), seg=20, segr=6, tint=1.1)
	for k in range(8):
		a = k * math.pi / 4
		tube("float", "copper_old", [cb + around(0.150, a, 0.0), cb + around(0.172, a, 0.14), cb + around(0.150, a, 0.28), cb + around(0.132, a, 0.36)], 0.012, n=5)
	for k in range(6):
		sphere("float", "ember", 0.055, cb + around(0.08, k * 1.1, 0.05), seg=7, rings=5)
	flame("float", cb + V(0, 0, 0.06), 0.85, 6)
	for sx in (-1, 1):
		torus("float", "iron", 0.06, 0.016, (sx * 0.17, 0.20, 1.27), rot=(80, 0, 20 * sx), seg=14, segr=5)
	marker("lamp", tuple(cb + V(0, 0, 0.3)), "float")
	build_objects()
	w, i = walk_spec(24, 34, 20, 20, 0.04, 6.0, extra_walk={"arm_R": lambda ph: (None, (30 + S(ph, 8), 0, 0), None), "fore_R": lambda ph: (None, (34 + S(ph, 6), 0, 0), None), "float": lambda ph: (None, (S(ph * 2, 3), S(ph, 5), 0), None), "body": lambda ph: (None, (7, S(ph, 5), S(ph, 6)), None)})
	kick = lambda ph, o: S(ph * 2, 20, o)
	sw = {"hips": lambda ph: ((0, 0.45, -0.22 + S(ph, 0.04)), (74, S(ph, 5), 0), None), "head": lambda ph: (None, (-46 + S(ph, 4), 0, S(ph, 6)), None), "body": lambda ph: (None, (0, 0, S(ph, 5)), None),
		"leg_L": lambda ph: (None, (kick(ph, 0) - 4, 0, 0), None), "leg_R": lambda ph: (None, (kick(ph, 0.5) - 4, 0, 0), None), "shin_L": lambda ph: (None, (-14 + kick(ph, 0.15) * 0.6, 0, 0), None), "shin_R": lambda ph: (None, (-14 + kick(ph, 0.65) * 0.6, 0, 0), None),
		"arm_L": lambda ph: (None, (74 + S(ph, 46), 0, -18 - S(ph, 18, 0.25)), None), "fore_L": lambda ph: (None, (18 + S(ph, 10), 0, 0), None), "arm_R": lambda ph: (None, (150 + S(ph, 6), 0, 0), None), "fore_R": lambda ph: (None, (12, 0, 0), None), "float": lambda ph: (None, (-52 + S(ph, 4), 0, 0), None)}
	th = dict(i)
	th["arm_R"] = lambda ph: (None, (60 + 110 * max(0, S(ph)) - 20 * max(0, -S(ph)), 0, 0), None)
	th["fore_R"] = lambda ph: (None, (50 - 40 * max(0, -S(ph)), 0, 0), None)
	anims(limbs({"walk": (22, w), "idle": (50, i), "swim": (28, sw), "throw": (24, th)}), n=16)
	export("raiddiver", ao_dist=0.2, ao_k=0.55)


# ------------------------------------------------------------------ the magnet steamer
def steamer():
	reset(1020)
	p = "ship"
	part(p)
	rx, ry, zd = 1.55, 2.35, 0.95
	E = lambda a, k=1.0: V(math.cos(a) * rx * k, math.sin(a) * ry * k, 0)
	kit.R.seed(9)
	# hull: a red tub, plated and patched
	N = 44
	prof = [(0.50, -0.30), (0.74, -0.18), (0.88, 0.05), (0.97, 0.36), (1.0, 0.62), (1.02, 0.78), (1.02, 0.95)]
	G_ = [[E(j * math.tau / N, k) + V(0, 0, z) for j in range(N)] for k, z in prof]
	REDS, IRON, WOOD_ = ((0.30, 0.038, 0.032), (0.40, 0.060, 0.045)), ((0.25, 0.235, 0.230), (0.36, 0.330, 0.300)), ((0.115, 0.070, 0.045), (0.175, 0.105, 0.065))
	def plate(i, j):
		s = (WOOD_, WOOD_, REDS, REDS, REDS, IRON)[i]
		c = mix(s[0], s[1], rnd(0, 1))
		return (0.40, 0.36, 0.30) if i in (2, 3) and (j * 7 + i * 3) % 23 == 0 else c
	lay(p, "hull_skin", G_, wrap=True, caps=True, smooth=False, out=lambda q: V(q.x, q.y, -0.3), crisp=plate)
	for k, z, w, m in ((1.035, 0.86, 0.17, "rust"), (0.985, 0.38, 0.07, "rust"), (0.90, 0.07, 0.07, "rust")):
		pts = [E(j * math.tau / 44, k) + V(0, 0, z) for j in range(45)]
		slab(p, m, pts, [V(q.x, q.y * 0.5, 0) for q in pts], w, 0.045, 0.0, 0.95)
	for j in range(16):
		a = (j + 0.5) * math.tau / 16
		q = E(a, 1.07)
		sphere(p, "brass_dull", 0.026, q + V(0, 0, 0.86), seg=6, rings=4)
		slab(p, "rust", [E(a, 0.90) + V(0, 0, 0.06), E(a, 0.985) + V(0, 0, 0.38), E(a, 1.02) + V(0, 0, 0.74)], q, 0.06, 0.035, 0.0, 0.9)
	for k in range(17):
		y = -ry + (k + 0.5) * 2 * ry / 17
		w = rx * math.sqrt(max(0.02, 1 - (y / ry) ** 2)) * 2
		box(p, "timber" if k % 3 else "timber_dark", (w, 2 * ry / 17 * 0.95, 0.06), (0, y, zd), bevel=0.01, tint=rnd(0.70, 1.05))
	# rail with rope, roped bollards at the bow, tyres over the side
	tops = []
	for j in range(23):
		a = math.radians(-200 + 220 * j / 22)
		q = E(a, 0.97)
		tube(p, "brass_dull", [q + V(0, 0, zd), q + V(0, 0, zd + 0.30)], 0.026, n=6)
		sphere(p, "brass", 0.036, q + V(0, 0, zd + 0.32), seg=7, rings=5)
		tops.append(q + V(0, 0, zd + 0.27))
	for a, c in zip(tops, tops[1:]):
		rope(p, sag(a, c, 0.045, 4), 0.018)
	for a in (-128, -52, -160, -20):
		q = E(math.radians(a), 0.90)
		cyl(p, "timber", 0.105, 0.42, (q.x, q.y, zd), n=11)
		lathe(p, "brass", [(0.10, 0.38), (0.135, 0.39), (0.135, 0.46), (0.09, 0.50), (0.0, 0.51)], (q.x, q.y, zd), n=12, smooth=False)
		for k in range(3):
			torus(p, "rope", 0.118, 0.022, (q.x, q.y, zd + 0.20 + 0.042 * k), seg=13, segr=4)
	for a in (-112, -68, -145, -35):
		q = E(math.radians(a), 1.12)
		torus(p, "rubber", 0.19, 0.075, q + V(0, 0, 0.46), rot=(90, 0, a + 90), seg=18, segr=8)
		rope(p, [q + V(0, 0, 0.62), E(math.radians(a), 1.0) + V(0, 0, zd + 0.05)], 0.026)
	# paddle wheels in their boxes
	for sx in (-1, 1):
		c = V(sx * 1.72, 0.55, 0.58)
		nm = "wheel_L" if sx < 0 else "wheel_R"
		R_ = 0.88
		for x0, x1 in ((0.0, 0.42),):
			pts = [c + V(0, math.cos(math.radians(a)) * R_ * 1.12, math.sin(math.radians(a)) * R_ * 1.12) for a in range(-12, 193, 12)]
			g = [[q + V(sx * (0.44 * k - 0.06), 0, 0) for q in pts] for k in (0, 1)]
			lay(p, "hull_skin", g, smooth=False, out=lambda q: q - c, crisp=lambda i, j: (0.60, 0.52, 0.40) if j in (3, 4, 12, 13) else (0.38, 0.050, 0.042))
			rim = [q + V(sx * 0.38, 0, 0) for q in pts]
			slab(p, "brass_dull", rim, [q - c for q in pts], 0.09, 0.05, 0.0, 1.05)
			f = [(math.cos(math.radians(a)) * R_ * 1.12, math.sin(math.radians(a)) * R_ * 1.12) for a in range(0, 181, 10)] + [(-R_ * 0.98, 0.06), (R_ * 0.98, 0.06)]
			inner = [(math.cos(math.radians(a)) * R_ * 0.92, math.sin(math.radians(a)) * R_ * 0.92 + 0.0) for a in range(0, 181, 12)]
			fc = c + V(sx * 0.385, 0, 0)
			grid = [[fc + V(0, math.cos(math.radians(a)) * R_ * k, max(math.sin(math.radians(a)) * R_ * k, 0.42 if k < 0.6 else -0.1)) for a in range(0, 181, 9)] for k in (1.12, 0.96, 0.80, 0.55)]
			lay(p, "hull_skin", grid[:3], smooth=False, out=lambda q: V(sx, 0, 0), crisp=lambda i, j: (0.60, 0.52, 0.40) if j in (4, 5, 14, 15) else (0.40, 0.055, 0.045))
			decal(p, [([(x * 0.34, y * 0.34) for x, y in pt], cc) for pt, cc in skull_sign()], lambda x, y: fc + V(sx * 0.035, x * sx, 0.70 + y), "hull_skin", 0)
		part(nm, p, c)
		for k in range(12):
			a = k * math.tau / 12
			o = V(0, math.cos(a), math.sin(a))
			beam(nm, c + V(sx * 0.12, 0, 0), c + V(sx * 0.12, 0, 0) + o * R_ * 0.92, 0.07, 0.07, "timber_red", up=(1, 0, 0))
			beam(nm, c + V(sx * 0.30, 0, 0), c + V(sx * 0.30, 0, 0) + o * R_ * 0.92, 0.07, 0.07, "timber_red", up=(1, 0, 0))
			t_ = V(0, -math.sin(a), math.cos(a))
			slab(nm, "timber_red", [c + V(sx * 0.02, 0, 0) + o * R_ * 0.86, c + V(sx * 0.42, 0, 0) + o * R_ * 0.86], t_, 0.24, 0.045, 0.0, 1.1)
		for x in (0.12, 0.30):
			torus(nm, "rust", R_ * 0.66, 0.030, c + V(sx * x, 0, 0), rot=(0, 90, 0), seg=26, segr=5)
		cyl(nm, "brass_dull", 0.19, 0.44, c + V(sx * 0.0, 0, 0), n=16, rot=(0, 90 * sx, 0), bevel=0.02)
		sphere(nm, "brass", 0.10, c + V(sx * 0.45, 0, 0), seg=10, rings=7)
	# the superstructure aft
	def drum(cx, cy, r_x, r_y, z0, h, col, m=24):
		g = [[V(cx + math.cos(j * math.tau / m) * r_x, cy + math.sin(j * math.tau / m) * r_y, z) for j in range(m)] for z in (z0, z0 + h * 0.5, z0 + h)]
		lay(p, "hull_skin", g, wrap=True, caps=True, smooth=False, out=lambda q: V(q.x - cx, q.y - cy, 0.01), crisp=lambda i, j: tuple(x * rnd(0.85, 1.15) for x in col))
		for z in (z0 + 0.03, z0 + h - 0.03):
			slab(p, "rust", [V(cx + math.cos(j * math.tau / m) * r_x * 1.01, cy + math.sin(j * math.tau / m) * r_y * 1.01, z) for j in range(m + 1)], [V(math.cos(j * math.tau / m), math.sin(j * math.tau / m), 0) for j in range(m + 1)], 0.09, 0.03, 0.0, 0.9)
	STEEL_ = (0.30, 0.285, 0.275)
	drum(0.0, 1.15, 1.02, 0.95, zd, 0.95, STEEL_)
	drum(-0.62, 0.50, 0.46, 0.46, zd, 0.72, (0.50, 0.45, 0.38))
	z1 = zd + 0.95
	cyl(p, "rust", 1.16, 0.07, (0, 1.15, z1), n=28, scale=(1.0, 0.94, 1.0), tint=0.8)
	drum(0.05, 1.20, 0.62, 0.56, z1 + 0.05, 0.62, (0.42, 0.39, 0.34), 16)
	for k in range(7):
		a = math.radians(-150 + 20 * k)
		q = V(0.05 + math.cos(a) * 0.63, 1.20 + math.sin(a) * 0.57, z1 + 0.42)
		box(p, "brass_dull", (0.19, 0.05, 0.25), q, (0, 0, math.degrees(a) + 90), bevel=0.01)
		box(p, "black", (0.13, 0.07, 0.19), q, (0, 0, math.degrees(a) + 90), bevel=0.0)
	cyl(p, "rust", 0.74, 0.06, (0.05, 1.20, z1 + 0.67), n=22, scale=(1, 0.92, 1), tint=0.85)
	for cx, cy, r, z, a0, a1 in ((0, 1.15, 1.10, z1 + 0.07, -170, 170), (-0.62, 0.50, 0.44, zd + 0.72, 60, 320), (0.05, 1.20, 0.70, z1 + 0.73, -180, 180)):
		pts = [V(cx + math.cos(math.radians(a0 + (a1 - a0) * j / 18)) * r, cy + math.sin(math.radians(a0 + (a1 - a0) * j / 18)) * r * 0.93, z + 0.24) for j in range(19)]
		tube(p, "brass_dull", pts, 0.020, n=5, tint=1.1)
		for q in pts[::2]:
			tube(p, "brass_dull", [q - V(0, 0, 0.24), q], 0.018, n=4)
	# funnels
	smokes = []
	for k, (x, y, r, h) in enumerate(((-0.50, 1.55, 0.185, 1.45), (0.50, 1.72, 0.225, 1.62))):
		cols = [(0.13, 0.12, 0.12), (0.13, 0.12, 0.12), (0.40, 0.055, 0.045), (0.62, 0.54, 0.42), (0.40, 0.055, 0.045), (0.13, 0.12, 0.12)]
		pipe(p, (x, y, z1), (0, 0.03, 1), h, r, lambda q, h_, a, cols=cols: cols[min(5, int(h_ * 6))], n=16, rag=0.0, mat="hull_skin", inside=(0.02, 0.02, 0.02), wall=0.12, rings=12, rim=(0.16, 0.15, 0.15))
		for z in (0.35, 0.68, 0.98):
			torus(p, "rust", r * 1.05, 0.022, (x, y + 0.03 * h * z, z1 + h * z), seg=18, segr=5)
		nm = "smoke%d" % k
		part(nm, p, (x, y + 0.04, z1 + h))
		for m in range(6):
			puff(nm, (x - 0.05 * m * m * 0.4, y + 0.12 + 0.22 * m, z1 + h + 0.10 + 0.17 * m), 0.13 + 0.045 * m, (0.10, 0.095, 0.10), (0.30, 0.285, 0.285), lumpy=0.2, seg=9, rings=6)
		smokes.append(nm)
	# mast and flags
	mx = V(0.05, 1.30, z1 + 0.7)
	cyl(p, "iron", 0.050, 1.50, tuple(mx), n=9)
	for z in (0.35, 0.8, 1.35):
		torus(p, "brass_dull", 0.062, 0.018, mx + V(0, 0, z), seg=12, segr=5)
	sphere(p, "brass", 0.085, mx + V(0, 0, 1.56), seg=10, rings=7)
	part("flag", p, mx + V(0, 0, 1.2))
	def fl(u, v):
		rag = (0.20 * noise.noise(V(v * 7, 3, 1)) + (0.10 if int(v * 11) % 2 else 0)) if u > 0.999 else 0
		return mx + V(0.05 + 1.15 * u - rag, 0.13 * math.sin(u * 6) * u, 1.40 - 0.68 * v - 0.12 * u)
	hanging("flag", "cloth_skin", fl, 14, 10, lambda u, v, q: (0.40, 0.055, 0.045) if int(v * 4.99) % 2 == 0 else (0.62, 0.54, 0.42), out=lambda q: V(0, -1, 0))
	hanging("flag", "cloth_skin", lambda u, v: fl(u, v) + V(0, 0.02, 0), 14, 10, lambda u, v, q: (0.34, 0.045, 0.040) if int(v * 4.99) % 2 == 0 else (0.52, 0.45, 0.35), out=lambda q: V(0, 1, 0))
	for sx, x, y, z in ((-1, -1.02, 0.42, zd + 0.30), (1, 1.02, 0.75, zd + 0.30)):
		q = V(x, y, zd)
		cyl(p, "iron", 0.036, 1.55, tuple(q), n=8)
		sphere(p, "brass", 0.060, q + V(0, 0, 1.58), seg=9, rings=6)
		def f2(u, v, q=q):
			rag = (0.12 * noise.noise(V(v * 7, 5, 1)) + (0.08 if int(v * 7) % 2 else 0)) if u > 0.999 else 0
			return q + V(0.04 + 0.62 * u - rag, 0.05 * math.sin(u * 5), 1.48 - 0.46 * v - 0.06 * u)
		hanging(p, "cloth_skin", f2, 10, 7, lambda u, v, w: mix(CRIM, CRIM2, 0.5 + 0.5 * math.sin(u * 5)), out=lambda w: V(0, -1, 0))
		decal(p, [([(a * 0.17, b_ * 0.17) for a, b_ in pt], cc) for pt, cc in skull_sign()], lambda a, b_: f2(0.45 + a / 0.62, 0.50 - b_ / 0.46) + V(0, -0.03, 0), cuts=0)
	# the furnace, with a dragon over the door
	f0 = V(0.02, 0.20, zd)
	for sx in (-1, 1):
		beam(p, f0 + V(sx * 0.36, 0.02, 0), f0 + V(sx * 0.36, 0.02, 0.56), 0.13, 0.15, "brass_dull", up=(0, 1, 0))
	arc = [f0 + V(math.cos(math.radians(a)) * 0.36, 0.02, 0.56 + math.sin(math.radians(a)) * 0.30) for a in range(0, 181, 15)]
	slab(p, "brass_dull", arc, [q - (f0 + V(0, 0.02, 0.56)) for q in arc], 0.15, 0.10, 0.0, 1.1)
	box(p, "coal", (0.62, 0.10, 0.78), f0 + V(0, 0.09, 0.42), bevel=0.0)
	pts = [(math.cos(math.radians(a)) * 0.29, 0.56 + math.sin(math.radians(a)) * 0.24) for a in range(0, 181, 18)] + [(-0.29, 0.16), (0.29, 0.16)]
	poly_prism(p, "fire", [(x, z) for x, z in pts], 0.03, f0 + V(0, 0.045, 0), rot=(90, 0, 0))
	for k in range(8):
		sphere(p, "ember", 0.075, f0 + V(-0.24 + 0.07 * k, 0.0, 0.20 + 0.04 * (k % 2)), seg=7, rings=5)
	flame(p, f0 + V(-0.08, -0.02, 0.22), 0.60, 5)
	flame(p, f0 + V(0.12, -0.02, 0.22), 0.52, 5)
	box(p, "brick_red", (0.86, 0.22, 0.14), f0 + V(0, -0.02, 0.07), bevel=0.02)
	dg = f0 + V(0, -0.02, 0.98)
	gd = lambda q, u, a, n: mix((0.44, 0.28, 0.065), (0.70, 0.48, 0.14), 0.5 + fbm(q, 5))
	Skin([(dg.x, dg.y + 0.16, dg.z - 0.02, 0.20, 0.14, 0.12), (dg.x, dg.y, dg.z + 0.03, 0.21, 0.15, 0.09), (dg.x, dg.y - 0.18, dg.z - 0.01, 0.14, 0.10, 0.06), (dg.x, dg.y - 0.36, dg.z - 0.06, 0.10, 0.075, 0.05), (dg.x, dg.y - 0.44, dg.z - 0.08, 0.04, 0.03, 0.03)], fine=40).lay(p, "hull_gold", gd, 12, 14, caps=True)
	Skin([(dg.x, dg.y + 0.02, dg.z - 0.13, 0.15, 0.03, 0.05), (dg.x, dg.y - 0.18, dg.z - 0.20, 0.10, 0.03, 0.045), (dg.x, dg.y - 0.34, dg.z - 0.23, 0.05, 0.02, 0.03)], fine=30).lay(p, "hull_gold", gd, 8, 10, caps=True)
	for sx in (-1, 1):
		sphere(p, "ember", 0.028, dg + V(sx * 0.115, -0.14, 0.075), seg=7, rings=5)
		for y, L_ in ((0.02, 0.34), (0.10, 0.24)):
			q = dg + V(sx * 0.11, y, 0.11)
			tusk(p, bez(q, q + V(sx * 0.12, 0.05, 0.12), q + V(sx * (0.10 + L_ * 0.5), 0.12, 0.10 + L_ * 0.6), 5), 0.045, "brass_dull", "brass", 0.6, 6)
		for k in range(5):
			q = dg + V(sx * 0.10, -0.12 - 0.07 * k, -0.055 - 0.012 * k)
			tusk(p, [q, q + V(0, 0, -0.03), q + V(0, 0, -0.065)], 0.013, "ivory", "ivory", 0.5, 4)
		for k in range(4):
			a = math.radians(10 + 32 * k)
			q = f0 + V(sx * (0.40 + 0.03 * k), 0.06, 0.62 + 0.10 * k)
			dye(slab(p, "hull_gold", [q, q + V(sx * 0.12, 0.03, 0.05), q + V(sx * 0.17, 0.05, 0.16)], (0, -1, 0), [0.10, 0.10, 0.01], 0.03, 0.0), (0.58, 0.38, 0.10))
	# the engineer at her levers
	co = V(0.15, -0.72, zd)
	box(p, "brass_dull", (0.72, 0.36, 0.40), co + V(0, 0, 0.22), bevel=0.06, tint=1.05)
	box(p, "brass_dull", (0.86, 0.46, 0.08), co + V(0, 0, 0.05), bevel=0.02, tint=0.9)
	gear(p, co + V(0.0, -0.20, 0.24), 0.14, 0.04, 12, "brass", (90, 0, 0))
	for x, y in ((-0.22, -0.10), (0.0, 0.02), (0.22, 0.12)):
		tube(p, "iron", [co + V(x, 0, 0.42), co + V(x, y, 0.68)], 0.018, n=6)
		sphere(p, "brass", 0.042, co + V(x, y, 0.70), seg=8, rings=6)
	mate(p, co + V(0.0, 0.45, 0.03), 0, 0.72, ((0.30, -0.46, 0.98), (-0.30, -0.62, 0.98)), kind=4, lean=0.10, stride=0.10)
	mate(p, V(0.05, -1.62, zd + 0.03), 15, 0.66, ((0.20, -0.44, 1.02), (-0.44, -0.05, 0.85)), kind=1, lean=0.12, stride=0.18, hold={0: ("blade", (0.35, -0.9, 0.25))})
	mate(p, V(-0.62, 0.42, zd + 0.76), -12, 0.62, ((0.10, -0.46, 1.16), (-0.06, -0.50, 1.14)), kind=0, lean=0.06, stride=0.05, hold={0: ("gun", (0.0, -1.0, 0.02))})
	mate(p, V(1.05, -0.55, zd + 0.03), 40, 0.62, ((0.30, -0.52, 1.14), (-0.34, -0.10, 0.80)), kind=2, lean=0.04, stride=0.16)
	crate_on(p, V(-0.95, -0.55, zd + 0.03), 0.34, 12)
	for k in range(5):
		torus(p, "iron", 0.065, 0.018, V(-0.95 + rnd(-0.1, 0.1), -0.55 + rnd(-0.1, 0.1), zd + 0.42), rot=(rnd(50, 90), 0, rnd(0, 180)), seg=12, segr=5)
	coil(p, (-0.70, -1.12, zd + 0.05), 0.19, 4, 0.030)
	# the crane, and what hangs from it
	cb_ = V(0.95, 0.10, zd)
	part("crane", p, cb_)
	cyl("crane", "rust", 0.34, 0.34, tuple(cb_), n=18, bevel=0.02, tint=0.85)
	for k in range(6):
		box("crane", "brass_dull", (0.14, 0.14, 0.20), cb_ + around(0.33, k * math.pi / 3, 0.18), (0, 0, k * 60), bevel=0.02)
	a0, tip = cb_ + V(0, 0.05, 0.42), cb_ + V(0.05, -2.55, 2.55)
	d = (tip - a0).normalized()
	u = V(1, 0, 0)
	n_ = u.cross(d).normalized()
	if n_.z < 0:
		n_ = -n_
	W0, W1 = 0.21, 0.09
	for sx in (-1, 1):
		for h_ in (0, 1):
			q0 = a0 + u * sx * W0 + n_ * 0.32 * h_
			q1 = tip - d * 0.30 + u * sx * W1 + n_ * 0.15 * h_
			beam("crane", q0, q1, 0.075, 0.075, "brass_dull" if h_ == 0 else "rust", up=(1, 0, 0))
		for k in range(9):
			t0, t1 = 0.02 + k * 0.10, 0.02 + (k + 1) * 0.10
			pa = lambda t, h_: (a0 + u * sx * W0 + n_ * 0.32 * h_).lerp(tip - d * 0.30 + u * sx * W1 + n_ * 0.15 * h_, t)
			beam("crane", pa(t0, k % 2), pa(t1, 1 - k % 2), 0.05, 0.05, "rust", up=(1, 0, 0))
		slab("crane", "timber_red", [a0 + u * sx * (W0 + 0.05) - n_ * 0.10, a0 + u * sx * (W0 + 0.04) + d * 0.45 + n_ * 0.16], (sx, 0, 0), [0.50, 0.30], 0.05, 0.0, 1.2)
	for t in (0.42, 0.72, 0.93):
		c = a0.lerp(tip, t) + n_ * 0.12
		box("crane", "brass_dull", (0.46 - 0.20 * t, 0.14, 0.36 - 0.12 * t), c, (math.degrees(math.atan2(d.z, -d.y)) * -1 + 90 if False else 40, 0, 0), bevel=0.02, tint=1.05)
	cyl("crane", "brass_dull", 0.20, 0.34, tip - V(0.17, 0, 0), n=18, rot=(0, 90, 0), bevel=0.02, tint=1.1)
	for x in (-0.09, 0.0, 0.09):
		torus("crane", "iron", 0.19, 0.030, tip + V(x, 0, 0), rot=(0, 90, 0), seg=20, segr=5)
	dr = cb_ + V(-0.30, 0.20, 0.62)
	cyl("crane", "rope", 0.20, 0.44, dr + V(0.08, 0, 0), n=16, rot=(0, 90, 0))
	for x in (0.06, 0.54):
		gear("crane", dr + V(x, 0, 0), 0.28, 0.06, 14, "brass_dull", (0, 90, 0))
	for x in (-0.05, 0.05):
		rope("crane", [dr + V(0.28 + x, 0, 0.20), a0.lerp(tip, 0.5) + n_ * 0.52 + V(x, 0, 0), tip + V(x, 0.05, 0.21)], 0.018)
	mg = tip + V(0, -0.20, 0)
	part("magnet", "crane", mg)
	for sx in (-1, 1):
		chain("magnet", [mg + V(sx * 0.05, 0, 0.0), mg + V(sx * 0.16, 0, -0.42), mg + V(sx * 0.20, 0, -0.80)], 0.070, 0.020, "brass_dull")
	mc = mg + V(0, 0, -1.22)
	arc = [mc + V(-0.40, 0, -0.34)] + [mc + V(math.cos(math.radians(a)) * 0.40, 0, math.sin(math.radians(a)) * 0.40) for a in range(180, -1, -15)] + [mc + V(0.40, 0, -0.34)]
	ctr = lambda q: q - V(mc.x, q.y, min(q.z, mc.z))
	for y0, sg in ((-0.17, -1), (0.17, 1)):
		pass
	msk = Skin([(q.x, q.y, q.z, 0.155, 0.175, 0.175) for q in arc], up=(0, 1, 0), boxy=0.35, fine=60)
	msk.lay("magnet", "hull_skin", lambda q, u, a, n: (0.42, 0.050, 0.045), 26, 16, caps=True)
	for sx in (-1, 1):
		box("magnet", "steel", (0.34, 0.37, 0.24), mc + V(sx * 0.40, 0, -0.42), bevel=0.02, tint=0.9)
	part("scrap", "magnet", mc + V(0, 0, -0.6))
	sc = mc + V(0, 0, -0.98)
	kit.R.seed(17)
	for k in range(26):
		dd = V(rnd(-1, 1), rnd(-1, 1), rnd(-1, 0.6)).normalized()
		q = sc + V(dd.x * 0.42, dd.y * 0.34, dd.z * 0.34)
		t = V(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalized()
		m = k % 5
		if m == 0:
			beam("scrap", q - t * rnd(0.22, 0.40), q + t * rnd(0.22, 0.40), 0.10, 0.09, "wood_dark")
		elif m == 1:
			slab("scrap", "rust", [q - t * 0.22, q + t * 0.22], dd, rnd(0.18, 0.30), 0.03, 0.03, rnd(0.8, 1.2))
		elif m == 2:
			gear("scrap", q, rnd(0.12, 0.19), 0.05, 11, "brass_dull", tuple(rnd(0, 180) for _ in range(3)))
		elif m == 3:
			slab("scrap", "iron", [q - t * 0.18, q + t * 0.18], dd, rnd(0.16, 0.26), 0.04, 0.02, rnd(0.9, 1.3))
		else:
			tube("scrap", "rust", [q - t * 0.26, q + t * 0.26], 0.055, n=8)
	sphere("scrap", "coal", 1.0, sc, scale=(0.36, 0.30, 0.30), seg=10, rings=7)
	w = sc + V(0.20, -0.38, -0.06)
	torus("scrap", "timber", 0.20, 0.030, w, rot=(84, 0, 12), seg=20, segr=6)
	for k in range(8):
		a = k * math.pi / 4
		tube("scrap", "timber", [w, w + V(math.cos(a) * 0.28, 0.04 * math.cos(a), math.sin(a) * 0.28)], 0.016, n=5)
	sphere("scrap", "brass", 0.05, w, seg=8, rings=6)
	an = sc + V(-0.32, -0.34, 0.0)
	tube("scrap", "iron", [an + V(0.05, 0, 0.36), an + V(0, 0, -0.18)], 0.032, n=7)
	torus("scrap", "iron", 0.065, 0.020, an + V(0.055, 0, 0.42), rot=(90, 0, 0), seg=12, segr=5)
	tube("scrap", "iron", [an + V(-0.27, 0, 0.02), an + V(-0.16, 0, -0.16), an + V(0, 0, -0.22), an + V(0.16, 0, -0.14), an + V(0.25, 0, 0.05)], [0.012, 0.034, 0.042, 0.034, 0.012], n=7)
	pipe("scrap", sc + V(0.05, 0.05, -0.18), (0.45, -0.75, -0.55), 0.46, 0.10, lambda q, h_, a: (0.20, 0.19, 0.19), n=12, rag=0.0, mat="hull_skin", rings=3)
	for x in (-0.42, 0.36, -0.12):
		q = sc + V(x, -0.10, -0.12)
		chain("scrap", [q, q - V(0.02, 0, 0.42)], 0.055, 0.016, "rust")
	marker("lamp", tuple(f0 + V(0, -0.3, 0.6)), p)
	build_objects()
	def go(k):
		d = {p: lambda ph: ((0, 0, S(ph, 0.04 * k)), (S(ph, 1.2 * k, 0.2), S(ph, 1.8 * k), 0), None), "wheel_L": lambda ph: (None, (360 * ph * (2 if k > 0.8 else 1), 0, 0), None), "wheel_R": lambda ph: (None, (360 * ph * (2 if k > 0.8 else 1), 0, 0), None),
			"crane": lambda ph: (None, (0, 0, S(ph, 10 * k)), None), "magnet": lambda ph: (None, (S(ph, 7 * k, 0.15), S(ph, 9 * k, 0.1), 0), None), "flag": lambda ph: (None, (0, 0, S(ph * 2, 9)), None)}
		for i, nm in enumerate(smokes):
			d[nm] = lambda ph, i=i: ((0, 0.05 * S(ph * 2, 1, i * 0.4), 0.05 * S(ph * 2, 1, i * 0.4)), None, (1 + 0.12 * S(ph * 2, 1, i * 0.4),) * 3)
		return d
	drop = go(0.4)
	drop["crane"] = lambda ph: (None, (0, 0, S(ph, 4)), None)
	drop["scrap"] = lambda ph: ((0, 0, -3.0 * max(0.0, ph - 0.35) ** 2 * 4), None, (1, 1, 1) if ph < 0.80 else (0.02, 0.02, 0.02))
	drop["magnet"] = lambda ph: ((0, 0, 0.16 * max(0.0, math.sin(math.pi * (ph - 0.35) * 2)) if ph > 0.35 else 0), (S(ph * 3, 5), 0, 0), None)
	anims({"walk": (64, go(1.0)), "idle": (90, go(0.6)), "drop": (40, drop)}, n=16)
	export("steamer", ao_dist=0.45)


kit.PAL.update({
	"skin_wind": ((0.80, 0.53, 0.37), 0.70, 0.0, None, 0, 0.0),
	"hull_dark": ((0.120, 0.072, 0.048), 0.85, 0.0, None, 0, 0.0), "hull_dark2": ((0.180, 0.108, 0.068), 0.85, 0.0, None, 0, 0.0),
	"trouser_wine": ((0.245, 0.040, 0.050), 0.90, 0.0, None, 0, 0.0), "rubber": ((0.060, 0.058, 0.062), 0.80, 0.0, None, 0, 0.0),
	"timber_red": ((0.420, 0.070, 0.055), 0.85, 0.0, None, 0, 0.0), "brick_red": ((0.250, 0.085, 0.055), 0.90, 0.0, None, 0, 0.0),
	"copper_old": ((0.42, 0.20, 0.095), 0.62, 0.25, None, 0, 0.0), "hull_gold": ((0.52, 0.35, 0.10), 0.62, 0.25, None, 0, 0.0), "hull_copper": ((0.46, 0.22, 0.10), 0.62, 0.25, None, 0, 0.0),
	"float_skin": ((0.5, 0.3, 0.3), 0.60, 0.0, None, 0, 0.0), "smoke_skin": ((0.30, 0.28, 0.33), 0.95, 0.0, None, 0, 0.0),
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
	"coat_char": ((0.050, 0.042, 0.045), 0.90, 0.0, None, 0, 0.0), "coat_ash": ((0.165, 0.155, 0.135), 0.90, 0.0, None, 0, 0.0), "scarf_blood": ((0.36, 0.050, 0.045), 0.92, 0.0, None, 0, 0.0),
})
ALL = {"lionship": lambda: lionship("air"), "liondeck": lambda: lionship("deck"), "cook": cook, "raiddiver": raiddiver, "steamer": steamer}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
