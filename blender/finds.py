"""What she finds ashore: the old lanterns and the day-mark, carved stones, chests and coffers, doors, bottles, charts, keys and the things that lie about.
Each is as big as it always was, moves the parts it always moved ("lid", "door"), and has its light in the same place: scripts/explore/expedition.gd counts on it.
Front = -Y, the ground = 0.     python finds.py -- it_lantern it_chest ...     then tools/finish.sh it_lantern ..."""
from kit import *
import kit
from mathutils import noise
import explore                                  # for its colours
from critter import V, slab, weed, chain
from buildings import coil, crate_on, barrel_on
from towers import beam, hewn, bolt, lashing, cross_lash, pennant, big_gear, ring_pull, around
from skin import lay, mix, step, fbm, curve, turned, decal, skull_sign
from heroes import laid, strip, swirl, creased, hanging_end
from wreckage import plank, barnacles as shells_on, greened, rusted, RUST, ROPE

SEAM = (0.115, 0.105, 0.098)
SANDY, GREY, WARM = (0.660, 0.585, 0.475), (0.500, 0.470, 0.425), (0.700, 0.560, 0.400)
OAK = ((0.130, 0.070, 0.036), (0.400, 0.235, 0.115), (0.610, 0.410, 0.225))
DARK_OAK = ((0.070, 0.040, 0.026), (0.225, 0.130, 0.072), (0.400, 0.260, 0.150))
PAPER, INK = (0.800, 0.690, 0.480), (0.190, 0.115, 0.070)


# ------------------------------------------------------------------ shared pieces
def tablet(p, mat, W, H, D, carve, col, at=(0, 0, 0), nx=36, nz=42, top=0.0, seed=0.0, chip=0.010, back=True, head=None, dyed=None):
	"""a dressed stone standing on at, W wide, H high, D deep, with a carved face: carve(x, z) says how far a point of it stands out (or, below nothing, is cut in).
	top = how much of its height is rounded over; head(x) = how much lower it is at x than at its highest (a broken stone);
	dyed(x, z) = the old paint that is left there, or None"""
	at = V(at)
	rows, cs = [], []
	low, high = tuple(x * 0.42 for x in col), tuple(min(1.0, x * 1.22 + 0.02) for x in col)
	for i in range(nz + 1):
		v = i / nz
		z = H * v
		k = 1.0 if v <= 1 - top or top == 0 else math.sqrt(max(0.0, 1.0 - ((v - 1 + top) / top) ** 2 * 0.80))
		soft = min(1.0, min(v, 1 - v) * H / 0.035)
		row, dy = [], []
		def put(x, y, c):
			q = V(x, y, z)
			row.append(at + q)
			if head:
				row[-1].z -= head(x) * v ** 3
			n_ = fbm(q + V(seed, 0, 0), 5.0, 2.0)
			dy.append(mix(mix(col, low, 0.10 + max(0.0, -n_) * 0.7), high, max(0.0, n_) * 0.7) if c is None else c)
		for j in range(nx + 1):
			u = j / nx * 2 - 1
			w = W / 2 * k * (1 + chip * 2.2 * noise.noise(V(math.copysign(3, u), z * 7, seed)) - (0.05 if abs(u) > 0.99 else 0.0))
			x = u * w
			rim = min(1.0, (w - abs(x)) / 0.030)
			h = carve(x, z)
			y = -D / 2 + (1 - rim * soft) * 0.030 - h * rim * soft + 0.006 * noise.noise(V(x * 9, z * 9, seed)) * soft
			worn = fbm(V(x + seed, z, 1.3), 5.0, 2.0)
			c = mix(mix(col, low, 0.10 + max(0.0, -worn) * 0.7), high, max(0.0, worn) * 0.7 + (0.35 if rim < 0.9 or h > 0.004 else 0.0))
			own = dyed(x, z) if dyed else None
			if own:
				c = mix(c, own, 0.80 * step(-0.10, 0.12, fbm(V(x * 1.7, z * 1.7, seed + 5), 6.0, 1.0) + 0.06))
			if h < -0.001:
				c = mix(c, SEAM, min(0.88, -h / 0.012))
			put(x, y, c)
		if back:
			for x, y in ((1.0, 0.0), (0.98, 0.42), (0.6, 0.5), (-0.6, 0.5), (-0.98, 0.42), (-1.0, 0.0)):
				put(x * W / 2 * k, y * D, None)
		rows.append(row)
		cs.append(dy)
	if back:                                    # the top is closed in steps, so that moss has something to lie on
		for t in (0.35, 0.70, 0.97):
			rows.append([V(q.x, at.y + (q.y - at.y) * (1 - t), q.z + 0.012 * math.sin(math.pi * t / 2) + 0.010 * noise.noise(q * 8)) for q in rows[nz]])
			cs.append(cs[nz])
	mid = at + V(0, 0, H / 2)
	lay(p, mat, rows, cs, wrap=back, caps=back, out=(lambda q: V((q.x - mid.x) / W, (q.y - mid.y) / D, max(0.0, (q.z - at.z) / H - 0.93) * 12)) if back else (lambda q: V(0, -1, 0)))


def near(q, a, b):
	"""how far a flat point is from the line a to b"""
	ax, ay = b[0] - a[0], b[1] - a[1]
	l = ax * ax + ay * ay
	t = max(0.0, min(1.0, ((q[0] - a[0]) * ax + (q[1] - a[1]) * ay) / l)) if l else 0.0
	return math.hypot(q[0] - a[0] - ax * t, q[1] - a[1] - ay * t)


def cut(lines, wide, deep):
	"""a carving: the lines [(point, point, ...)] cut wide and deep into a stone, as something for tablet()"""
	segs = [(a, b) for l in lines for a, b in zip(l, l[1:])]
	return lambda x, z: -deep * step(wide * 1.15, wide * 0.10, min(near((x, z), a, b) for a, b in segs)) if segs else 0.0


def wave_lines(cx, cz, s, turn=1):
	"""the wave of the islands as lines"""
	curl_ = [(0.34 + (0.46 - 0.043 * k) * math.cos(math.radians(150 - 34 * k)), 0.06 + (0.44 - 0.042 * k) * math.sin(math.radians(150 - 34 * k))) for k in range(9)]
	big = curve([(-1.05, -0.46), (-0.72, -0.44), (-0.36, -0.22)] + curl_, 22)
	low = curve([(-0.80, -0.70), (-0.40, -0.62), (0.05, -0.56), (0.50, -0.60), (0.95, -0.46)], 8)
	return [[(cx + x * s * turn, cz + y * s) for x, y in l] for l in (big, low)]


def writing(x0, x1, z, h, Q):
	"""a line of an old script nobody reads any more"""
	out, x = [], x0
	while x < x1 - h * 0.5:
		w = h * Q.uniform(0.45, 0.80)
		k = Q.randrange(7)
		a, b, c, d = (x, z), (x + w, z), (x, z + h), (x + w, z + h)
		m = ((x + w / 2), z + h / 2)
		out += {0: [[a, c], [c, (x + w, z + h * 0.7)], [(x + w, z + h * 0.7), (x, z + h * 0.4)]], 1: [[a, (x + w / 2, z + h), b]], 2: [[(x + w / 2, z), (x + w / 2, z + h)], [(x, z + h * 0.65), (x + w, z + h * 0.85)]],
			3: [[c, a, b]], 4: [[a, m, c], [m, (x + w, m[1])]], 5: [[(x + w / 2 + w * 0.42 * math.cos(q), m[1] + h * 0.42 * math.sin(q)) for q in [i * math.tau / 8 for i in range(9)]]], 6: [[a, c], [b, d], [(x, m[1]), (x + w, m[1])]]}[k]
		x += w + h * (0.75 if Q.random() < 0.22 else 0.34)
	return out


def turning(p, prof, c, paint, mat="shell_teal", n=24):
	"""metal turned on a lathe and painted: prof = [(radius, height)]"""
	c = V(c)
	rows = [[c + V(math.cos(j * math.tau / n) * max(r, 0.0004), math.sin(j * math.tau / n) * max(r, 0.0004), z) for j in range(n)] for r, z in prof]
	zs = [z for _, z in prof]
	m = (max(zs) + min(zs)) / 2
	lay(p, mat, rows, [[paint(q) for q in row] for row in rows], wrap=True, out=lambda q: V(q.x - c.x, q.y - c.y, (q.z - c.z - m) * 0.6))


def ship_lamp(p, c, s=1.0, bars=8):
	"""an old ship's lantern, green with salt: a wide foot, a glass that is dark until it is lit, bowed bars with two hoops, a hood with a chimney and a ring. 0.43 s high, the middle of its glass at 0.16 s"""
	c = V(c)
	g = greened(3.0, 7.0)
	turning(p, [(0.0, 0.0), (0.112 * s, 0.0), (0.126 * s, 0.006 * s), (0.127 * s, 0.022 * s), (0.114 * s, 0.032 * s), (0.104 * s, 0.050 * s), (0.092 * s, 0.056 * s), (0.0, 0.056 * s)], c, g)
	lathe(p, "lamp_glass", [(0.070 * s, 0.054 * s), (0.090 * s, 0.095 * s), (0.096 * s, 0.155 * s), (0.088 * s, 0.215 * s), (0.070 * s, 0.252 * s)], c, n=20, tint=1.0)
	for k in range(bars):
		m = k * math.tau / bars + 0.2
		tube(p, "brass_old", [c + V(math.cos(m) * r * s, math.sin(m) * r * s, z * s) for r, z in ((0.092, 0.044), (0.106, 0.095), (0.111, 0.155), (0.103, 0.215), (0.086, 0.258))], 0.0072 * s, n=6, tint=0.95)
	for z, r in ((0.110, 0.1080), (0.200, 0.1060)):
		torus(p, "brass_old", r * s, 0.0070 * s, c + V(0, 0, z * s), seg=26, segr=6, tint=1.0)
	turning(p, [(0.072 * s, 0.246 * s), (0.122 * s, 0.248 * s), (0.134 * s, 0.258 * s), (0.130 * s, 0.268 * s), (0.100 * s, 0.290 * s), (0.066 * s, 0.316 * s), (0.050 * s, 0.324 * s), (0.050 * s, 0.350 * s), (0.064 * s, 0.356 * s), (0.064 * s, 0.366 * s), (0.036 * s, 0.384 * s), (0.0, 0.390 * s)], c, g)
	for k in range(6):
		m = k * math.tau / 6
		box(p, "stone_dark", (0.006 * s, 0.014 * s, 0.018 * s), c + V(math.cos(m) * 0.050 * s, math.sin(m) * 0.050 * s, 0.337 * s), (0, 0, math.degrees(m)), bevel=0, tint=0.35)
	torus(p, "brass_old", 0.034 * s, 0.0075 * s, c + V(0, 0, 0.418 * s), rot=(90, 0, 14), seg=18, segr=6, tint=1.0)


def coins(p, c, rx, ry, n, Q, z=0.03):
	"""a heap of brass and sea glass, highest in the middle"""
	c = V(c)
	sphere(p, "brass_old", 1.0, c - V(0, 0, 0.035), scale=(rx * 1.02, ry * 1.02, z * 1.9), seg=22, rings=10, bump=0.10, tint=0.80)
	for k in range(n):
		a, r = Q.uniform(0, math.tau), math.sqrt(Q.random())
		q = c + V(math.cos(a) * r * rx, math.sin(a) * r * ry, z * (1 - r * r) * 2.4 + Q.uniform(0, 0.012))
		if Q.random() < 0.74:
			cyl(p, "brass" if Q.random() < 0.7 else "brass_old", Q.uniform(0.030, 0.044), 0.009, q, rot=(Q.uniform(-34, 34), Q.uniform(-34, 34), 0), n=12, smooth=False, tint=Q.uniform(0.92, 1.15))
		else:
			sphere(p, Q.choice(["seaglass", "seaglass2"]), Q.uniform(0.028, 0.042), q + V(0, 0, 0.012), scale=(1.15, 0.9, 0.7), rot=(0, 0, Q.uniform(0, 180)), seg=10, rings=7, tint=1.0)


def strap(p, pts, nrm, w=0.055, th=0.014, mat="brass_old", rivets=()):
	"""a metal band along pts, held on by rivets at the given places along it"""
	pts = [V(q) for q in pts]
	slab(p, mat, pts, nrm, w, th, 0.0, 1.0)
	nl = nrm if isinstance(nrm, list) else [nrm] * len(pts)
	for t in rivets:
		x = min(len(pts) - 1.001, t * (len(pts) - 1))
		i = int(x)
		n = V(nl[i]).lerp(V(nl[i + 1]), x - i).normalized()
		sphere(p, "brass", 0.0125, pts[i].lerp(pts[i + 1], x - i) + n * th * 0.6, seg=8, rings=5, tint=1.08)


# ------------------------------------------------------------------ lights
def it_lantern():
	"""an old lantern on a pillar of fitted stone, with the wave cut into it: she lights them wherever she goes"""
	reset(31)
	p = "it"
	part(p)
	stone_base(p, 0.50, 0.50, 0.20, "stone", (0, 0, -0.10), row=0.20, blen=0.30)
	stone_base(p, 0.38, 0.38, 0.98, "stone", (0, 0, 0.08), row=0.20, blen=0.27, taper=0.12)
	tablet(p, "stone_pale", 0.255, 0.300, 0.060, cut(wave_lines(0, 0.160, 0.080), 0.0125, 0.012), SANDY, (0, -0.196, 0.56), 28, 32, 0.30, 4.0)
	box(p, "stone_pale", (0.46, 0.46, 0.055), (0, 0, 1.075), bevel=0.016, seg=2)
	box(p, "stone_pale", (0.40, 0.40, 0.045), (0, 0, 1.122), bevel=0.014, seg=2)
	ship_lamp(p, (0, 0, 1.140), 1.82)
	shells_on(p, lambda x, y: (V(x, -0.235, y), V(0, -1, 0)), [(-0.13, 0.12, 0.036), (-0.06, 0.07, 0.026), (-0.16, 0.05, 0.022), (0.15, 0.17, 0.028)], 5)
	weed(p, V(0.215, -0.17, 0.30), 0.26, 3, (0.05, -0.05, 0), 0.075)
	export("it_lantern", ao_dist=0.25)


def it_daymark():
	"""the big one, that ships steer by: a dry-stone cairn, three poles lashed together over it, and a lantern as big as a bucket"""
	reset(32)
	p = "it"
	part(p)
	stone_ring(p, 0.98, -0.12, 0.18, "stone", r1=0.94, row=0.30, blen=0.44, depth=0.40, jitter=0.05, bevel=0.05)
	stone_ring(p, 0.80, 0.16, 0.92, "stone", r1=0.52, row=0.25, blen=0.36, depth=0.36, jitter=0.045, bevel=0.045)
	cyl(p, "stone_dark", 0.56, 0.10, (0, 0, 0.82), n=18, smooth=False, tint=0.8)
	Q = random.Random(5)
	for k in range(9):
		a = Q.uniform(0, math.tau)
		sphere(p, "stone", Q.uniform(0.11, 0.17), (math.cos(a) * 0.30 * Q.random(), math.sin(a) * 0.34 * Q.random(), 0.93), scale=(1.2, 0.95, 0.6), rot=(0, 0, Q.uniform(0, 180)), seg=11, rings=7, bump=0.28, tint=Q.uniform(0.85, 1.15))
	feet, tops = [], []
	for k in range(3):
		a = k * math.tau / 3 + math.radians(90)
		feet.append(V(math.cos(a) * 0.44, math.sin(a) * 0.44, 0.80))
		tops.append(V(math.cos(a) * 0.150, math.sin(a) * 0.150, 2.62))
		d = (tops[-1] - feet[-1]).normalized()
		tube(p, "timber", [feet[-1].lerp(tops[-1], t) + V(math.sin(t * 5 + k), math.cos(t * 4 + k), 0) * 0.012 for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)], [0.060, 0.056, 0.054, 0.052, 0.050, 0.046], n=10, tint=rnd(0.85, 1.1))
		lashing(p, feet[-1].lerp(tops[-1], 0.90), d, 0.056, 5, 0.017)
	for t, th in ((0.42, 0.036), (0.70, 0.030)):
		for k in range(3):
			a, b = feet[k].lerp(tops[k], t), feet[(k + 1) % 3].lerp(tops[(k + 1) % 3], t)
			o = (b - a).normalized() * 0.07
			tube(p, "timber_dark", [a - o, a.lerp(b, 0.5), b + o], th, n=9, tint=rnd(0.95, 1.15))
			lashing(p, a, (tops[k] - feet[k]).normalized(), 0.058, 3, 0.015)
	turning(p, [(0.0, 2.560), (0.275, 2.560), (0.300, 2.572), (0.300, 2.604), (0.270, 2.616), (0.0, 2.616)], (0, 0, 0), greened(2.0))
	for k in range(6):
		m = k * math.tau / 6 + 0.3
		bolt(p, V(math.cos(m) * 0.300, math.sin(m) * 0.300, 2.588), 0.017, "brass")
	ship_lamp(p, (0, 0, 2.612), 2.40, 10)
	tube(p, "timber_dark", [V(0.0, 0.0, 3.52), V(0.0, 0.0, 4.02)], [0.016, 0.012], n=7)
	sphere(p, "brass", 0.030, (0, 0, 4.03), seg=10, rings=7)
	pole = V(0.0, 0.0, 3.98)
	rows, cs = [], []
	teal, gold = kit.PAL["teal_cloth"][0], (0.620, 0.420, 0.130)
	for i in range(15):
		t = i / 14
		rows.append([pole + V(0.52 * t, 0.055 * math.sin(t * 6.0 + v), -0.30 * v * (1 - 0.35 * t) - 0.05 * t * t) for v in (0, 0.08, 0.35, 0.65, 0.92, 1)])
		f = math.cos(t * 6.0)
		cs.append([gold if j in (0, 5) or i == 14 else mix(mix(teal, tuple(x * 0.6 for x in teal), max(0, -f) * 0.6), tuple(min(1, x * 1.4) for x in teal), max(0, f) * 0.4) for j in range(6)])
	for sg in (-1, 1):
		lay(p, "teal_cloth", [[q + V(0, sg * 0.003, 0) for q in r_] for r_ in rows], cs, out=lambda q, sg=sg: V(0, sg, 0))
	weed(p, V(0.80, -0.42, 0.22), 0.34, 3, (0.06, -0.10, 0), 0.10)
	shells_on(p, lambda x, y: (V(math.sin(x) * 1.02, -math.cos(x) * 1.02, y), V(math.sin(x), -math.cos(x), 0)), [(-0.42, 0.05, 0.052), (-0.34, 0.11, 0.036), (-0.50, 0.13, 0.030), (0.62, 0.08, 0.044), (0.70, 0.03, 0.030)], 9)
	export("it_daymark", ao_dist=0.4)


# ------------------------------------------------------------------ stone
def it_carving():
	"""a standing stone with something to read on it: the wave, and lines of an old script, half of it gone"""
	reset(38)
	p = "it"
	part(p)
	Q = random.Random(12)
	lines = []
	for k in range(4):
		w = (0.31, 0.29, 0.31, 0.19)[k]
		lines += writing(-w, w, 0.430 - k * 0.098, 0.056, Q)
	frame = [[(-0.350, 0.50), (0.350, 0.50)], [(-0.350, 0.035), (0.350, 0.035)]]
	a, b, c = cut(lines, 0.0125, 0.014), cut(wave_lines(-0.02, 0.690, 0.158), 0.022, 0.018), cut(frame, 0.010, 0.010)
	broken = lambda x: 0.030 + 0.16 * step(0.10, 0.36, x) + 0.05 * step(-0.20, -0.40, x) + 0.035 * noise.noise(V(x * 7, 0, 4))
	M = Matrix.Rotation(math.radians(6), 4, 'X')
	n0 = len(P(p).chunks)
	tablet(p, "stone_pale", 0.80, 0.965, 0.20, lambda x, z: min(a(x, z), b(x, z), c(x, z)), SANDY, (0, 0, -0.04), 58, 66, 0.05, 1.0, 0.020, head=broken)
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	box(p, "stone", (1.02, 0.46, 0.16), (0, 0.0, -0.01), bevel=0.040, seg=2)
	for k, (x, y, r) in enumerate(((-0.52, -0.16, 0.10), (0.50, -0.20, 0.12), (0.56, 0.10, 0.08), (-0.50, 0.14, 0.09))):
		sphere(p, "stone", r, (x, y, 0.03), scale=(1.2, 1.0, 0.62), rot=(0, 0, 40 * k), seg=11, rings=7, bump=0.30, tint=0.8 + 0.1 * k)
	shells_on(p, lambda x, y: (V(x, -0.232, y), V(0, -1, 0)), [(-0.38, 0.03, 0.032), (-0.32, 0.055, 0.022), (0.30, 0.02, 0.028)], 3)
	export("it_carving", ao_dist=0.25)


def it_coffer():
	"""a stone coffer: three waves on the front, a sea star let into its lid, which slides off"""
	reset(41)
	p = "it"
	part(p)
	W, D, H = 1.04, 0.72, 0.50
	fr = [(-0.47, 0.06), (0.47, 0.06), (0.47, 0.44), (-0.47, 0.44), (-0.47, 0.06)]
	a = cut([l for k in range(3) for l in wave_lines((k - 1) * 0.295, 0.262, 0.118)], 0.0165, 0.017)
	b = cut([fr], 0.012, 0.012)
	tablet(p, "stone_pale", W, H, 0.12, lambda x, z: min(a(x, z), b(x, z)), SANDY, (0, -D / 2 + 0.06, -0.03), 72, 32, 0.0, 2.0, dyed=lambda x, z: (0.130, 0.350, 0.340) if abs(x) < 0.46 and 0.07 < z < 0.43 else None)
	for sx in (-1, 1):
		box(p, "stone_pale", (0.13, D - 0.10, H - 0.01), (sx * (W / 2 - 0.066), 0.04, H / 2 - 0.03), bevel=0.018, seg=2, tint=0.95)
		box(p, "stone", (0.17, 0.17, H + 0.02), (sx * (W / 2 - 0.045), -D / 2 + 0.060, H / 2 - 0.035), bevel=0.022, seg=2, tint=1.08)
		box(p, "stone", (0.17, 0.17, H + 0.02), (sx * (W / 2 - 0.045), D / 2 - 0.060, H / 2 - 0.035), bevel=0.022, seg=2, tint=1.0)
	box(p, "stone_pale", (W - 0.1, 0.12, H - 0.01), (0, D / 2 - 0.06, H / 2 - 0.03), bevel=0.018, seg=2, tint=0.9)
	box(p, "stone", (W + 0.12, D + 0.12, 0.09), (0, 0, -0.01), bevel=0.025, seg=2, tint=0.92)
	box(p, "stone_dark", (W - 0.2, D - 0.2, 0.06), (0, 0, 0.33), bevel=0, tint=0.5)
	coins(p, (0, 0, 0.375), 0.35, 0.21, 90, random.Random(3), 0.030)
	lid = part("lid", p, pivot=(0, 0, 0.5))
	z0 = 0.470
	for w, d, h, z, t in ((W + 0.07, D + 0.07, 0.060, 0.030, 1.0), (W - 0.02, D - 0.02, 0.050, 0.080, 1.08), (W - 0.22, D - 0.22, 0.034, 0.118, 0.96)):
		box("lid", "stone_pale", (w, d, h), (0, 0, z0 + z), bevel=0.016, seg=2, tint=t)
	rows, cs = [], []
	for i in range(5):                          # the star, in coral, with a raised ridge down every arm
		r = i / 4
		rows.append([V(math.cos(m) * k, math.sin(m) * k, z0 + 0.134 + h) for m, k, h in [(j * math.tau / 20 + math.pi / 2, (0.005 + 0.150 * r) * (1.0 if j % 4 == 0 else 0.66 if j % 2 else 0.42), 0.030 * (1 - r) * (1.0 if j % 4 == 0 else 0.6 if j % 2 else 0.35)) for j in range(20)]])
		cs.append([mix((0.700, 0.260, 0.150), (0.860, 0.450, 0.300), (0.7 if j % 4 == 0 else 0.2) + 0.3 * noise.noise(V(j, i, 0))) for j in range(20)])
	lay("lid", "chalk_skin", rows, cs, wrap=True, out=lambda q: V(0, 0, 1))
	build_objects()
	anims({"open": (24, {"lid": lambda ph: ((0.7 * explore.sstep(0, 0.7, ph), 0, -0.25 * explore.sstep(0.5, 1, ph)), (0, 25 * explore.sstep(0.55, 1, ph), 0), None)})}, n=12)
	export("it_coffer", ao_dist=0.25)


def it_vault():
	"""the slab that closes the stone doorway, set back in its frame: a sun with a face over the sea. It sinks into the ground when it is opened"""
	reset(42)
	part("it")
	part("door", "it", pivot=(0, 0.6, 0))
	W, H, cz = 2.6, 2.7, 1.56
	face = [[(cx + 0.040 * math.cos(t), cz + 0.075 + 0.030 * math.sin(t)) for t in [i * math.tau / 10 for i in range(11)]] for cx in (-0.115, 0.115)]
	face += [[(-0.13, cz - 0.110), (-0.06, cz - 0.155), (0.06, cz - 0.155), (0.13, cz - 0.110)], [(0.0, cz + 0.05), (-0.022, cz - 0.05), (0.022, cz - 0.05)]]
	frame = [[(-1.17, 0.12), (-1.17, 2.56), (1.17, 2.56), (1.17, 0.12), (-1.17, 0.12)], [(-1.09, 0.20), (-1.09, 2.48), (1.09, 2.48), (1.09, 0.20), (-1.09, 0.20)]]
	sea = [l for k in range(4) for l in wave_lines((k - 1.5) * 0.52, 0.52, 0.215)]
	a, b, c = cut(face, 0.020, 0.018), cut(frame, 0.017, 0.016), cut(sea, 0.030, 0.024)
	def carve(x, z):
		dx, dz = x, z - cz
		r, m = math.hypot(dx, dz), math.atan2(dz, dx)
		h = 0.0
		if r < 0.34:
			h = 0.052 * math.sqrt(max(0.0, 1 - (r / 0.34) ** 2 * 0.55)) + a(x, z)
		elif r < 0.385:
			h = -0.013 * math.sin(math.pi * (r - 0.34) / 0.045)
		elif r < 0.80:
			k = round(m / (math.tau / 14))                       # long rays and short ones, each a ridge that runs out to a point
			off = abs(m - k * math.tau / 14) * r
			L = 0.80 if k % 2 == 0 else 0.62
			if r < L:
				w = 0.066 * (1 - (r - 0.385) / (L - 0.385)) ** 0.8 + 0.004
				h = 0.034 * max(0.0, 1 - off / w)
		return h if h > 0.002 or r < 0.385 else min(b(x, z), c(x, z))
	def paint(x, z):
		r = math.hypot(x, z - cz)
		if r < 0.80 and (r < 0.34 or carve(x, z) > 0.006):
			return (0.760, 0.440, 0.120)
		return (0.110, 0.330, 0.330) if abs(x) < 1.06 and 0.23 < z < 0.40 + 0.10 * math.sin(x * 12) else None
	tablet("door", "sandstone", W, H, 0.35, carve, WARM, (0, 0.6, -0.05), 116, 120, 0.0, 6.0, 0.004, dyed=paint)
	build_objects()
	anims({"open": (36, {"door": lambda ph: ((0, 0, -2.75 * explore.sstep(0, 1, ph)), None, None)})}, n=12)
	export("it_vault", ao_dist=0.25)


# ------------------------------------------------------------------ wood
def it_chest():
	"""a sea chest: planks bound in brass, a lid with a curve to it, rope handles, a lock with a keyhole, and what is in it"""
	reset(40)
	p = "it"
	part(p)
	w, d, h = 0.90, 0.60, 0.45
	Q = random.Random(8)
	for k in range(3):
		z = 0.085 + k * 0.140
		for sy in (-1, 1):
			plank(p, (-w / 2 + 0.01, sy * (d / 2 - 0.022), z), (w / 2 - 0.01, sy * (d / 2 - 0.022), z), (0, sy, 0), 0.136, 0.040, 11 + k * 3 + sy, 0.0, 0.0, 0.004, OAK, 7)
		for sx in (-1, 1):
			plank(p, (sx * (w / 2 - 0.022), -d / 2 + 0.03, z), (sx * (w / 2 - 0.022), d / 2 - 0.03, z), (sx, 0, 0), 0.136, 0.040, 31 + k * 3 + sx, 0.0, 0.0, 0.004, OAK, 5)
	box(p, "timber_dark", (w - 0.08, d - 0.08, 0.30), (0, 0, 0.16), bevel=0, tint=0.55)
	for sx in (-1, 1):
		beam(p, (sx * 0.34, -d / 2 - 0.01, 0.012), (sx * 0.34, d / 2 + 0.01, 0.012), 0.08, 0.05, "timber_dark")
		for y in (-1, 1):
			for z in (0.055, h - 0.045):                 # corners shod in brass
				box(p, "brass_old", (0.085, 0.085, 0.085), (sx * (w / 2 - 0.036), y * (d / 2 - 0.036), z), bevel=0.012, seg=2, tint=1.0)
				bolt(p, V(sx * (w / 2 - 0.036), y * (d / 2 + 0.008), z), 0.0125, "brass")
		# a rope handle through two rings
		for y in (-0.11, 0.11):
			torus(p, "brass_old", 0.030, 0.010, (sx * (w / 2 + 0.012), y, 0.300), rot=(0, 0, 0), seg=14, segr=6)
		laid(p, [V(sx * (w / 2 + 0.014), -0.11, 0.285), V(sx * (w / 2 + 0.050), -0.085, 0.215), V(sx * (w / 2 + 0.062), 0, 0.180), V(sx * (w / 2 + 0.050), 0.085, 0.215), V(sx * (w / 2 + 0.014), 0.11, 0.285)], 0.019, ROPE, 26, 0.10, 9)
	for x in (-0.27, 0.27):
		strap(p, [V(x, -d / 2 - 0.004, 0.02), V(x, -d / 2 - 0.004, 0.23), V(x, -d / 2 - 0.004, h - 0.01)], (0, -1, 0), 0.062, 0.014, "brass_old", (0.12, 0.5, 0.88))
		strap(p, [V(x, d / 2 + 0.004, 0.02), V(x, d / 2 + 0.004, h - 0.01)], (0, 1, 0), 0.062, 0.014, "brass_old", (0.15, 0.85))
	poly = [(-0.085, 0.075), (-0.085, -0.040), (-0.050, -0.090), (0.0, -0.110), (0.050, -0.090), (0.085, -0.040), (0.085, 0.075)]
	poly_prism(p, "brass", poly, 0.022, (0, -d / 2 - 0.004, h - 0.095), (90, 0, 0), 1.0, 0.006)
	cyl(p, "stone_dark", 0.014, 0.010, (0, -d / 2 - 0.022, h - 0.088), rot=(90, 0, 0), n=10, tint=0.25)
	box(p, "stone_dark", (0.012, 0.010, 0.036), (0, -d / 2 - 0.027, h - 0.112), bevel=0, tint=0.25)
	for x in (-0.062, 0.062):
		bolt(p, V(x, -d / 2 - 0.028, h - 0.042), 0.010, "brass_old")
	coins(p, (0, 0, h - 0.115), 0.39, 0.235, 120, Q, 0.034)
	for k in range(13):                          # a string of pearls hung over the edge of it all
		t = k / 12
		sphere(p, "stone_pale", 0.016, (0.06 + 0.26 * t, -0.20 + 0.05 * math.sin(t * 9), h - 0.030 + 0.012 * math.cos(t * 7)), seg=8, rings=6, tint=1.35)
	part("lid", p, pivot=(0, d / 2, h))
	n = 7
	arc = lambda a, k=1.0: V(0, -math.cos(a) * d / 2 * k, h + 0.012 + math.sin(a) * 0.178 * k)
	for k in range(n):
		a = math.pi * (k + 0.5) / n
		q, nn = arc(a, 0.965), V(0, -math.cos(a) * 0.178, math.sin(a) * d / 2).normalized()
		plank("lid", q + V(-w / 2 + 0.005, 0, 0), q + V(w / 2 - 0.005, 0, 0), nn, 0.128, 0.034, 60 + k, 0.0, 0.0, 0.004, OAK, 7)
	for sx in (-1, 1):
		rows = [[V(sx * (w / 2 - 0.030), 0, h + 0.012) if i == 0 else V(sx * (w / 2 - 0.030), 0, 0) + arc(math.pi * j / 14, 0.96 * i / 3) for j in range(15)] for i in range(4)]
		lay("lid", "wood_skin", rows, [[mix(OAK[0], OAK[1], 0.6 + 0.5 * noise.noise(V(j * 0.3, i, sx))) for j in range(15)] for i in range(4)], out=lambda c, sx=sx: V(sx, 0, 0))
		lay("lid", "wood_skin", [[q - V(sx * 0.02, 0, 0) for q in r_] for r_ in rows], [[OAK[0]] * 15] * 4, out=lambda c, sx=sx: V(-sx, 0, 0))
	for x in (-0.27, 0.27, -w / 2 + 0.028, w / 2 - 0.028):
		ang = [math.pi * i / 12 for i in range(13)]
		strap("lid", [arc(a, 1.045) + V(x, 0, 0) for a in ang], [V(0, -math.cos(a) * 0.178, math.sin(a) * d / 2).normalized() for a in ang], 0.062 if abs(x) < 0.4 else 0.050, 0.014, "brass_old", (0.06, 0.3, 0.5, 0.7, 0.94))
	box("lid", "brass", (0.075, 0.022, 0.105), (0, -d / 2 - 0.016, h + 0.010), bevel=0.008, tint=1.05)
	build_objects()
	anims({"open": (20, {"lid": lambda ph: (None, (-105 * explore.sstep(0, 1, ph), 0, 0), None)})}, n=10)
	export("it_chest", ao_dist=0.2)


def it_tower_door():
	"""the door of a watch tower: five old boards, two iron hinges as long as an arm, a ring, a little barred window. It swings on its left side"""
	reset(43)
	part("it")
	part("door", "it", pivot=(-0.48, 0.6, 0))
	d = "door"
	for k in range(5):
		x = -0.380 + k * 0.190
		plank(d, (x, 0.6, 0.0), (x, 0.6, 2.05), (0, -1, 0), 0.187, 0.075, 80 + k, 0.0, 0.0, 0.006, DARK_OAK, 14)
	for z in (0.30, 1.05, 1.80):
		beam(d, (-0.45, 0.660, z), (0.45, 0.660, z), 0.05, 0.11, "timber_dark", up=(0, 0, 1))
	for z in (0.42, 1.62):
		pts = [V(-0.48, 0.545, z), V(-0.20, 0.545, z), V(0.10, 0.545, z), V(0.30, 0.545, z)]
		slab(d, "iron", pts, (0, -1, 0), [0.095, 0.080, 0.062, 0.040], 0.016, 0.0, 1.0)
		for sg in (-1, 1):                       # it ends in a curl to each side
			tube(d, "iron", [V(0.28 + 0.055 * math.sin(t), 0.545, z + sg * (0.052 - 0.052 * math.cos(t))) for t in [i * 4.2 / 9 for i in range(10)]], [0.013 - 0.0008 * i for i in range(10)], n=6)
		poly_prism(d, "iron", [(0.30, -0.030), (0.36, 0.0), (0.30, 0.030), (0.27, 0.0)], 0.016, (0, 0.552, z), (90, 0, 0), 1.0)
		for x in (-0.40, -0.21, -0.02, 0.17):
			sphere(d, "iron", 0.018, (x, 0.534, z), scale=(1, 0.7, 1), seg=8, rings=5, tint=1.5)
		cyl(d, "iron", 0.030, 0.150, (-0.490, 0.555, z - 0.075), n=12, tint=1.1)
	for k in range(5):
		for z in (0.12, 1.05, 1.93):
			sphere(d, "iron", 0.0125, (-0.380 + k * 0.190, 0.557, z), scale=(1, 0.6, 1), seg=7, rings=4, tint=1.35)
	box(d, "iron", (0.135, 0.018, 0.200), (0.315, 0.553, 1.02), bevel=0.012, tint=1.15)
	torus(d, "brass_old", 0.066, 0.0125, (0.315, 0.525, 1.005), rot=(80, 0, 0), seg=22, segr=8)
	sphere(d, "brass_old", 0.022, (0.315, 0.537, 1.070), seg=10, rings=6)
	cyl(d, "stone_dark", 0.013, 0.010, (0.315, 0.543, 0.945), rot=(90, 0, 0), n=10, tint=0.2)
	box(d, "stone_dark", (0.27, 0.030, 0.21), (0, 0.560, 1.36), bevel=0, tint=0.18)
	for x in (-0.09, 0.0, 0.09):
		tube(d, "iron", [V(x, 0.540, 1.25), V(x, 0.534, 1.36), V(x, 0.540, 1.47)], 0.013, n=8, tint=1.2)
	for z in (1.245, 1.475):
		box(d, "iron", (0.32, 0.030, 0.035), (0, 0.548, z), bevel=0.006, tint=1.05)
	for x in (-0.150, 0.150):
		box(d, "iron", (0.030, 0.030, 0.26), (x, 0.548, 1.36), bevel=0.006, tint=1.05)
	build_objects()
	anims({"open": (24, {"door": lambda ph: (None, (0, 0, -100 * explore.sstep(0, 1, ph)), None)})}, n=12)
	export("it_tower_door", ao_dist=0.2)


def big_key(p, c, L, yaw=0.0, tilt=0.0):
	"""a brass key as long as a hand: a bow with the wave in it, a collared shank, a bit with teeth. It lies flat, c is its middle"""
	n0 = len(P(p).chunks)
	r = L * 0.20
	torus(p, "brass", r, r * 0.17, (-L / 2 + r, 0, 0), seg=30, segr=9, tint=1.05)
	for k in range(3):
		m = math.tau * k / 3 + math.pi
		sphere(p, "brass", r * 0.24, (-L / 2 + r + math.cos(m) * r * 1.13, math.sin(m) * r * 1.13, 0), seg=11, rings=7, tint=1.1)
	line = wave_lines(-L / 2 + r, 0.10 * r, r * 0.72)[0]
	tube(p, "brass", [V(x, y, 0) for x, y in line], [r * 0.10] * len(line), n=6, tint=1.0)
	x0 = -L / 2 + 2 * r
	lathe(p, "brass", [(r * 0.20, 0.0), (r * 0.34, r * 0.06), (r * 0.34, r * 0.20), (r * 0.20, r * 0.28), (r * 0.28, r * 0.40), (r * 0.28, r * 0.50), (r * 0.17, r * 0.58), (r * 0.165, L / 2 - x0 - r * 0.2), (r * 0.12, L / 2 - x0), (0.0, L / 2 - x0)], (x0, 0, 0), rot=(0, 90, 0), n=16, smooth=False, tint=1.0)
	b = r * 0.62
	bit = [(0, 0), (b * 1.3, 0), (b * 1.3, -b * 1.35), (b * 0.98, -b * 1.35), (b * 0.98, -b * 0.80), (b * 0.78, -b * 0.80), (b * 0.78, -b * 1.50), (b * 0.44, -b * 1.50), (b * 0.44, -b * 0.95), (b * 0.26, -b * 0.95), (b * 0.26, -b * 1.35), (0, -b * 1.35)]
	poly_prism(p, "brass", bit, r * 0.17, (L / 2 - b * 1.55, -r * 0.10, -r * 0.085), (0, 0, 0), 1.0, r * 0.02)
	M = Matrix.Translation(V(c)) @ Euler((math.radians(tilt), 0, math.radians(yaw))).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def it_key():
	"""a big brass key on a cord, lying on a box where somebody left it"""
	reset(39)
	p = "it"
	part(p)
	crate_on(p, V(0, 0, -0.03), 0.44, 10)
	big_key(p, (0.01, -0.03, 0.440), 0.40, 14, 3)
	laid(p, [V(-0.13, -0.075, 0.428), V(-0.21, -0.16, 0.428), V(-0.245, -0.235, 0.400), V(-0.240, -0.262, 0.290), V(-0.215, -0.268, 0.175), V(-0.160, -0.272, 0.110)], 0.0115, ROPE, 34, 0.07, 8)
	laid(p, [V(-0.13, -0.075, 0.432), V(-0.17, 0.02, 0.428), V(-0.10, 0.12, 0.426), V(0.04, 0.14, 0.426), V(0.12, 0.10, 0.426)], 0.0115, ROPE, 30, 0.07, 8)
	sphere(p, "rope", 0.022, (-0.160, -0.272, 0.108), seg=9, rings=6)
	for k in range(5):
		m = k * math.tau / 5
		tube(p, "rope", [V(-0.160, -0.272, 0.100), V(-0.160 + math.cos(m) * 0.014, -0.272 + math.sin(m) * 0.010, 0.045)], [0.007, 0.004], n=4)
	export("it_key", ao_dist=0.2)


def it_oar():
	"""a raider's oar, burnt, stuck in the sand to mark a place: their skull on the blade"""
	reset(47)
	p = "it"
	part(p)
	n0 = len(P(p).chunks)
	soot = ((0.040, 0.034, 0.032), (0.125, 0.092, 0.075), (0.300, 0.190, 0.120))
	tube(p, "charred", [V(0, 0, -0.25), V(0.006, 0, 0.30), V(-0.005, 0, 0.75), V(0, 0, 1.12)], [0.040, 0.037, 0.034, 0.032], n=12, tint=1.5)
	rows, cs = [], []
	outline = [(1.02, 0.034), (1.10, 0.060), (1.20, 0.105), (1.35, 0.125), (1.52, 0.128), (1.66, 0.118), (1.74, 0.090)]
	for i, (z, w) in enumerate(outline):
		row, dy = [], []
		for j in range(9):
			u = j / 4 - 1
			jag = 0.035 * noise.noise(V(u * 4, 3, 1)) if i == len(outline) - 1 else 0
			row.append(V(u * w, -0.020 * (1 - 0.75 * u * u), z + jag))
			k = 0.5 + 0.9 * noise.noise(V(u * 5, z * 4, 2)) + (0.5 if i > 4 else 0)
			dy.append(mix(soot[2], soot[0], min(1.0, max(0.0, k))))
		rows.append(row + [V(q.x, -q.y, q.z) for q in row[::-1][1:-1]])
		cs.append(dy + dy[::-1][1:-1])
	lay(p, "wood_skin", rows, cs, wrap=True, caps=True, out=lambda q: V(q.x * 0.3, q.y, 0))
	decal(p, [([(x * 0.112, y * 0.112) for x, y in pts], c) for pts, c in skull_sign((0.720, 0.640, 0.500), (0.060, 0.020, 0.020))], lambda x, y: V(x, -0.0235 + 0.015 * (x / 0.128) ** 2, 1.415 + y), cuts=1)
	lashing(p, (0, 0, 0.92), (0, 0, 1), 0.036, 6, 0.014)
	lashing(p, (0, 0, 0.44), (0, 0, 1), 0.039, 4, 0.014)
	hanging_end(p, [V(0.030, -0.030, 0.94), V(0.070, -0.055, 0.84), V(0.085, -0.050, 0.70), V(0.110, -0.050, 0.60)], (0.3, -1, 0), [0.045, 0.070, 0.085, 0.080], 0.012, (0.360, 0.040, 0.045), "cloth_skin", 1.4, 0, 0.06)
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.radians(12), 4, 'X') @ Matrix.Rotation(math.radians(4), 4, 'Y'), verts=bm.verts)
	mound(p, (0, 0, -0.03), 0.34, 0.28, 0.09)
	export("it_oar", ao_dist=0.2)


# ------------------------------------------------------------------ things that lie about
def mound(p, c, rx, ry, h, mat="sand", seed=0.0):
	"""a heap of sand, running out to nothing at its edge, with the wind's ripples on it"""
	c = V(c)
	rows = []
	for i in range(8):
		r = i / 7
		rows.append([c + V(math.cos(m) * rx * r * (1 + 0.10 * noise.noise(V(math.cos(m) * 2, math.sin(m) * 2, seed))), math.sin(m) * ry * r * (1 + 0.10 * noise.noise(V(math.cos(m) * 2, math.sin(m) * 2, seed + 3))),
			h * (1 - r * r) ** 1.3 - 0.045 * r ** 4 + 0.010 * math.sin((math.cos(m) * r * 3 + math.sin(m) * r) * 6 + seed) * (1 - r)) for m in [j * math.tau / 26 for j in range(26)]])
	base = kit.PAL[mat][0]
	lay(p, mat, rows, [[tuple(x * (0.92 + 0.14 * noise.noise(q * 12)) for x in base) for q in row] for row in rows], wrap=True, out=lambda q: V(0, 0, 1))


def paper_roll(p, a, b, r, seal=True, turns=1.7):
	"""a rolled sheet from a to b, its outer edge coming loose, tied with a ribbon"""
	a, b = V(a), V(b)
	d = (b - a).normalized()
	s_ = d.cross(V(0, 0, 1)).normalized()
	u_ = s_.cross(d)
	m = 34
	rows, cs = [], []
	for i in range(m + 1):
		t = i / m
		ang = t * turns * math.tau
		k = r * (0.62 + 0.38 * t) + (r * 0.55 * max(0.0, t - 0.90) / 0.10)
		o = s_ * math.cos(ang) * k + u_ * math.sin(ang) * k
		rows.append([a + o + (b - a) * v + d * 0.010 * math.sin(ang * 1.3) * (1 if v == 1 else -1 if v == 0 else 0) for v in (0, 0.05, 0.35, 0.65, 0.95, 1)])
		cs.append([tuple(x * (0.72 if j in (0, 5) else 0.98 + 0.12 * noise.noise(V(i * 0.3, j, 0))) for x in PAPER) for j in range(6)])
	for sg in (1, -1):
		lay(p, "cloth_skin", rows if sg > 0 else [[q - (q - a - d * (q - a).dot(d)).normalized() * 0.0016 for q in row] for row in rows], cs if sg > 0 else [[tuple(x * 0.7 for x in c) for c in row] for row in cs],
			out=lambda q, sg=sg: (q - a - d * (q - a).dot(d)) * sg)
	if seal:
		c = a.lerp(b, 0.5)
		for k in (-1, 1):
			torus(p, "knit_red", r * 1.03, 0.006, c + d * 0.008 * k, rot=Matrix((s_, u_, d)).transposed(), seg=20, segr=5)
		sphere(p, "knit_red", 0.024, c + u_ * r * 1.05, scale=(1, 1, 0.45), seg=12, rings=7, tint=1.1)


def it_chart():
	"""a chart in its leather tube, half out of it and half unrolled over a stone, with a cross on it"""
	reset(36)
	p = "it"
	part(p)
	for k, (x, y, r, sq) in enumerate(((0.0, 0.06, 0.32, 0.62), (0.24, 0.16, 0.18, 0.6), (-0.27, 0.10, 0.15, 0.6))):
		sphere(p, "stone", r, (x, y, 0.02), scale=(1.15, 0.95, sq), rot=(0, 0, 35 * k), seg=15, rings=10, bump=0.26, tint=0.88 + 0.08 * k)
	d = V(1, 0.24, 0.05).normalized()
	a, b = V(-0.36, 0.00, 0.265), V(-0.36, 0.00, 0.265) + d * 0.50
	n0 = len(P(p).chunks)
	lathe(p, "leather", [(0.0, 0.0), (0.066, 0.0), (0.066, 0.50), (0.056, 0.50), (0.054, 0.40), (0.0, 0.40)], (0, 0, 0), n=20)
	for z0, z1 in ((-0.012, 0.050), (0.455, 0.508)):
		lathe(p, "brass_old", [(0.0 if z0 < 0 else 0.056, z0), (0.070, z0), (0.074, z0 + 0.010), (0.074, z1 - 0.010), (0.067, z1)], (0, 0, 0), n=20, smooth=False)
	for z in (0.16, 0.34):
		torus(p, "leather", 0.067, 0.008, (0, 0, z), seg=20, segr=6, tint=0.6)
	M = Matrix.Translation(a) @ V(0, 0, 1).rotation_difference(d).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	paper_roll(p, a + d * 0.42, a + d * 0.70, 0.048, False)
	# the sheet that has come out of it, hanging over the front of the stone
	L, w = 0.50, 0.36
	path = curve([(-0.02, 0.300), (-0.12, 0.292), (-0.235, 0.245), (-0.315, 0.140), (-0.345, 0.045), (-0.400, 0.030), (-0.430, 0.075)], 22)
	def at(u, v, up=0.0):
		x = min(21.999, max(0.0, v * 22))
		i = int(x)
		q = V(0, path[i][0], path[i][1]).lerp(V(0, path[i + 1][0], path[i + 1][1]), x - i)
		n = V(0, -(path[i + 1][1] - path[i][1]), path[i + 1][0] - path[i][0]).normalized() * -1
		return q + V(0.10 + (u - 0.5) * w + 0.05 * v, 0.02 * (u - 0.5), 0.006 * math.sin(u * 9 + v * 6)) + n * up
	rows = [[at(u / 8, v / 26) for u in range(9)] for v in range(27)]
	cs = [[tuple(x * (0.96 + 0.20 * noise.noise(V(u * 0.6, v * 0.3, 1)) - (0.22 if u in (0, 8) or v in (0, 26) else 0)) for x in PAPER) for u in range(9)] for v in range(27)]
	lay(p, "cloth_skin", rows, cs, out=lambda q: V(0, -0.6, 1))
	lay(p, "cloth_skin", [[at(u / 8, v / 26, -0.004) for u in range(9)] for v in range(27)], [[tuple(x * 0.7 for x in PAPER)] * 9 for _ in range(27)], out=lambda q: V(0, 0.6, -1))
	on = lambda x, y: at(0.5 + x / w, 0.42 - y / L, 0.0035)
	def ink(line, wd, col=INK):
		line = [V(x, y, 0) for x, y in line]
		L_, R_ = [], []
		for i, q in enumerate(line):
			t = (line[min(len(line) - 1, i + 1)] - line[max(0, i - 1)]).normalized() * wd / 2
			L_.append((q.x - t.y, q.y + t.x))
			R_.append((q.x + t.y, q.y - t.x))
		strip(p, on, [L_, R_], col, "cloth_skin")
	ink([(math.cos(m) * (0.060 + 0.013 * math.sin(m * 3)) - 0.062, math.sin(m) * (0.040 + 0.010 * math.cos(m * 2)) + 0.075) for m in [i * math.tau / 22 for i in range(23)]], 0.0055)
	ink([(math.cos(m) * (0.042 + 0.010 * math.sin(m * 2)) + 0.085, math.sin(m) * 0.034 - 0.030) for m in [i * math.tau / 18 for i in range(19)]], 0.0055)
	for i in range(5):
		x, y = -0.020 + i * 0.022, 0.050 - i * 0.017
		ink([(x, y), (x + 0.011, y - 0.0085)], 0.006, (0.480, 0.060, 0.045))
	for sg in (-1, 1):
		ink([(0.085 - 0.018, -0.030 - 0.018 * sg), (0.085 + 0.018, -0.030 + 0.018 * sg)], 0.008, (0.560, 0.060, 0.045))
	export("it_chart", ao_dist=0.2)


def it_bottle():
	"""a message in a bottle, half in the sand, with weed on it"""
	reset(37)
	p = "it"
	part(p)
	mound(p, (0.02, 0.0, -0.02), 0.34, 0.26, 0.075)
	n0 = len(P(p).chunks)
	lathe(p, "bottle", [(0.0, 0.012), (0.050, 0.004), (0.088, 0.0), (0.098, 0.012), (0.100, 0.040), (0.100, 0.205), (0.096, 0.235), (0.078, 0.268), (0.052, 0.296), (0.038, 0.325), (0.036, 0.385), (0.044, 0.390), (0.046, 0.402), (0.044, 0.414), (0.034, 0.418), (0.030, 0.400)], (0, 0, 0), n=26, tint=1.0)
	for z in (0.055, 0.190):
		torus(p, "bottle", 0.1005, 0.0045, (0, 0, z), seg=26, segr=5, tint=0.8)
	paper_roll(p, V(0, 0, 0.33), V(0, 0.0001, 0.505), 0.0265, False, 1.6)
	torus(p, "knit_red", 0.0285, 0.0045, (0, 0, 0.462), seg=16, segr=5)
	M = Matrix.Translation(V(-0.17, 0.03, 0.082)) @ Euler((0, math.radians(76), math.radians(-18))).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	lathe(p, "rope", [(0.0, 0.0), (0.028, 0.0), (0.034, 0.052), (0.031, 0.057), (0.0, 0.057)], (0.20, -0.235, 0.012), rot=(72, 0, 40), n=12, tint=0.9)
	weed(p, V(-0.05, -0.03, 0.182), 0.24, 3, (0.02, -0.14, 0), 0.055)
	shells_on(p, lambda x, y: (V(x, y, 0.150), V(-0.1, -0.35, 1)), [(-0.118, 0.012, 0.018), (-0.092, -0.005, 0.013)], 4)
	kit.starfish(p, (0.20, 0.14, 0.012), 0.062, 20)
	export("it_bottle", ao_dist=0.15)


def it_salvage():
	"""what is left of somebody's cargo: a crate stove in, gears, a pulley, a length of pipe, a coil of rope"""
	reset(33)
	p = "it"
	part(p)
	n0 = len(P(p).chunks)
	crate_on(p, V(0, 0, 0), 0.40, 0)
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Matrix.Translation(V(-0.10, 0.12, -0.06)) @ Euler((math.radians(9), math.radians(-7), math.radians(24))).to_matrix().to_4x4(), verts=bm.verts)
	plank(p, (-0.46, -0.10, 0.030), (0.06, -0.26, 0.050), (0, 0, 1), 0.105, 0.030, 3, 0.35, 0.0, 0.05)
	plank(p, (0.10, 0.02, 0.24), (0.44, -0.20, 0.035), (0, 0.3, 1), 0.095, 0.028, 7, 0.0, 0.0, 0.05)
	plank(p, (-0.34, 0.30, 0.02), (0.36, 0.34, 0.05), (0, 0, 1), 0.10, 0.030, 9, 0.3, 0.0, 0.05)
	gear(p, (0.235, -0.115, 0.075), 0.105, 0.032, 12, "brass", (22, 8, 0), 5)
	gear(p, (0.340, 0.055, 0.040), 0.070, 0.028, 10, "brass_old", (4, -10, 20), 4)
	coil(p, V(-0.300, -0.170, 0.045), 0.120, 3, 0.022)
	tube(p, "copper", [V(0.02, -0.345, 0.040), V(0.20, -0.300, 0.045), V(0.30, -0.285, 0.050), V(0.355, -0.250, 0.090), V(0.365, -0.235, 0.165)], 0.028, n=14)
	for q, d in ((V(0.02, -0.345, 0.040), V(1, 0.25, 0)), (V(0.365, -0.235, 0.165), V(0, 0.1, 1))):
		torus(p, "brass_old", 0.030, 0.009, q, rot=V(0, 0, 1).rotation_difference(d.normalized()).to_matrix(), seg=16, segr=6)
	c = V(-0.060, -0.080, 0.395)                         # a ship's block lying on the lid
	for sg in (-1, 1):
		sphere(p, "timber", 0.085, c + V(0, 0, sg * 0.022), scale=(1.25, 0.85, 0.16), rot=(8, 6, 30), seg=18, rings=8, tint=1.1)
	cyl(p, "brass_old", 0.060, 0.026, c - V(0, 0, 0.013), rot=(8, 6, 30), n=20)
	sphere(p, "brass", 0.017, c + V(0, 0, 0.036), scale=(1, 1, 0.6), seg=10, rings=6)
	chain(p, [V(0.02, 0.02, 0.36), V(0.12, -0.05, 0.30), V(0.13, -0.19, 0.075), V(0.06, -0.24, 0.085)], 0.026, 0.0085, "iron")
	export("it_salvage", ao_dist=0.25)


def it_glass():
	"""sea glass: a handful of it, worn smooth"""
	reset(34)
	p = "it"
	part(p)
	Q = random.Random(4)
	for k, (x, y, r) in enumerate(((0.0, 0.0, 0.080), (0.105, 0.035, 0.058), (-0.095, 0.045, 0.062), (0.030, -0.105, 0.052), (-0.080, -0.070, 0.042), (0.120, -0.070, 0.034))):
		sphere(p, ("seaglass", "seaglass2", "seaglass")[k % 3], r, (x, y, r * 0.42), scale=(1.25, 0.88, 0.52), rot=(Q.uniform(-14, 14), Q.uniform(-14, 14), Q.uniform(0, 180)), seg=16, rings=10, bump=0.16, tint=Q.uniform(0.9, 1.1))
	export("it_glass", ao=False)


def it_dig():
	"""two sticks lashed crosswise over a heap of sand: somebody has buried something"""
	reset(35)
	p = "it"
	part(p)
	mound(p, (0, 0, -0.02), 0.50, 0.42, 0.13, seed=2.0)
	for sg in (-1, 1):
		a, b = V(-0.27, -0.23 * sg, 0.105), V(0.27, 0.23 * sg, 0.135 + 0.02 * sg)
		m = [a.lerp(b, t) + V(0, 0, 0.030 * math.sin(math.pi * t)) + V(0.010 * math.sin(t * 9 + sg), 0.010 * math.cos(t * 7), 0) for t in [i / 7 for i in range(8)]]
		tube(p, "bark_pale", m, [0.022, 0.027, 0.026, 0.028, 0.026, 0.025, 0.022, 0.014], n=9, tint=1.0 + 0.1 * sg)
		tube(p, "bark_pale", [m[5], m[5] + V(0.03, 0.05 * sg, 0.06), m[5] + V(0.05, 0.10 * sg, 0.10)], [0.013, 0.010, 0.005], n=6)
	cross_lash(p, V(0, 0, 0.185), V(1, 0, 0), V(0, 1, 0), 0.050, V(0, 0, 1), 0.012)
	for k, (x, y, r) in enumerate(((0.36, -0.20, 0.050), (-0.38, -0.12, 0.042), (0.10, -0.36, 0.046), (-0.20, 0.31, 0.040), (0.33, 0.22, 0.036))):
		if k % 2:
			sphere(p, "stone_pale", r, (x, y, 0.010), scale=(1.2, 0.9, 0.55), rot=(0, 0, 50 * k), seg=10, rings=7, bump=0.2, tint=1.05)
		else:
			fluted(p, "shell_tip", V(x, y, 0.0), (0.3, -0.5, 1), r, r * 0.8, 9, k, 1.0, ((-0.1, 1.05, 0.10), (0.35, 0.95, 0.09), (0.75, 0.62, 0.06), (1.0, 0.10, 0.0)))
	export("it_dig", ao_dist=0.2)


def it_nest_glass():
	"""a gull's nest, woven, with a feather in it and sea glass where the eggs should be"""
	reset(44)
	p = "it"
	part(p)
	Q = random.Random(9)
	for k in range(58):
		m, t = Q.uniform(0, math.tau), Q.random()
		r = 0.225 + 0.105 * t + Q.uniform(-0.015, 0.015)
		z = 0.015 + 0.135 * t
		sp = Q.uniform(0.6, 1.25) * (1 if k % 3 else -1)
		pts = [V(math.cos(m + sp * u) * (r + 0.018 * math.sin(u * 6 + k)), math.sin(m + sp * u) * (r + 0.018 * math.sin(u * 6 + k)), z + 0.022 * math.sin(u * 5 + k) + 0.03 * u * (k % 2)) for u in [i / 6 for i in range(7)]]
		if k % 4 == 0:
			pts[-1] += V(math.cos(m + sp) * 0.055, math.sin(m + sp) * 0.055, 0.035)
		tube(p, "twig", pts, [0.0095, 0.012, 0.012, 0.0115, 0.011, 0.009, 0.005], n=5, tint=Q.uniform(0.65, 1.25))
	lathe(p, "twig", [(0.0, 0.030), (0.12, 0.034), (0.20, 0.060), (0.245, 0.110), (0.27, 0.06), (0.25, 0.0)], n=20, tint=0.55)
	for k in range(7):
		m = k * 2.4
		r = 0.0 if k == 0 else 0.092
		sphere(p, ("seaglass", "seaglass2")[k % 2], 0.044, (math.cos(m) * r, math.sin(m) * r, 0.072 + 0.018 * (k == 0)), scale=(1.18, 0.92, 0.82), rot=(0, 0, 60 * k), seg=14, rings=10, tint=1.0)
	rows = [[V(-0.17 + 0.27 * t, 0.11 - 0.05 * t + u * 0.026 * math.sin(math.pi * min(1, t * 1.05)), 0.125 + 0.10 * math.sin(t * 2.2) + 0.012 * abs(u)) for u in (-1, -0.5, 0, 0.5, 1)] for t in [i / 10 for i in range(11)]]
	for sg in (-1, 1):
		lay(p, "cloth_skin", [[q + V(0, 0, 0.001 * sg) for q in r_] for r_ in rows], [[(0.42, 0.44, 0.46) if i > 7 else (0.80, 0.79, 0.76)] * 5 for i in range(11)], out=lambda q, sg=sg: V(0, 0, sg))
	export("it_nest_glass", ao_dist=0.12)


def it_urn():
	"""a pot of the islanders, sunk askew in the ground: two handles, waves painted round its belly, a piece out of its lip"""
	reset(45)
	p = "it"
	part(p)
	clay, teal, cream = (0.470, 0.285, 0.185), (0.105, 0.330, 0.330), (0.760, 0.660, 0.480)
	prof = curve([(0.10, 0.0), (0.150, 0.015), (0.215, 0.110), (0.262, 0.240), (0.265, 0.350), (0.215, 0.470), (0.140, 0.560), (0.118, 0.605), (0.150, 0.650), (0.172, 0.665)], 34)
	n = 34
	def skin_at(r, z, m, k=1.0):
		return V(math.cos(m) * r * k, math.sin(m) * r * k, z)
	rows, cs = [], []
	for i, (r, z) in enumerate(prof):
		row, dy = [], []
		for j in range(n):
			m = j * math.tau / n
			gone = 0.090 * step(0.5, 0.15, abs(math.atan2(math.sin(m + 0.9), math.cos(m + 0.9)))) if i > 29 else 0
			row.append(skin_at(r, z - gone * (i - 29) / 5, m))
			w = 0.300 + 0.030 * math.sin(m * 8) + 0.010 * math.sin(m * 16)
			c = clay
			if abs(z - w) < 0.018 or abs(z - 0.415) < 0.010 or abs(z - 0.185) < 0.010:
				c = cream
			elif 0.185 < z < w:
				c = teal
			elif z > 0.600:
				c = teal
			g = fbm(row[-1], 7.0, 3.0)
			dy.append(tuple(x * (1.0 + 0.55 * g) for x in mix(c, clay, step(0.05, 0.28, fbm(row[-1], 5.0, 8.0)))))
		rows.append(row)
		cs.append(dy)
	n0 = len(P(p).chunks)
	lay(p, "chalk_skin", rows, cs, wrap=True, caps=False, out=lambda q: V(q.x, q.y, 0))
	lay(p, "chalk_skin", [[V(q.x * 0.90, q.y * 0.90, q.z - 0.004) for q in row] for row in rows[18:]], [[tuple(x * 0.35 for x in clay)] * n for _ in rows[18:]], wrap=True, out=lambda q: -V(q.x, q.y, 0))
	lay(p, "chalk_skin", [rows[-1], [V(q.x * 0.90, q.y * 0.90, q.z - 0.004) for q in rows[-1]]], [[clay] * n] * 2, wrap=True, out=lambda q: V(0, 0, 1))
	for sg in (-1, 1):
		tube(p, "clay", [V(sg * 0.128, 0, 0.590), V(sg * 0.205, 0, 0.605), V(sg * 0.255, 0, 0.555), V(sg * 0.262, 0, 0.480), V(sg * 0.222, 0, 0.440)], [0.020, 0.018, 0.017, 0.018, 0.022], n=10, tint=0.85)
	M = Matrix.Translation(V(0, 0, -0.075)) @ Euler((math.radians(9), math.radians(-6), math.radians(24))).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	Q = random.Random(3)
	for x, y, yaw, s_ in ((0.34, -0.20, 20, 0.11), (-0.33, -0.23, 140, 0.09), (0.20, -0.36, 250, 0.07)):
		sh = [[V((u - 0.5) * s_ * 1.6 + 0.02 * noise.noise(V(u * 5, v * 5, x)), (v - 0.5) * s_ * 1.2 + 0.03 * noise.noise(V(v * 5, u * 5, y)), 0.030 * math.sin(math.pi * u)) for u in [i / 4 for i in range(5)]] for v in (0, 0.5, 1)]
		A = Matrix.Translation(V(x, y, 0.004)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
		for dz, col, sg in ((0.010, clay if s_ > 0.1 else teal, 1), (0.0, tuple(q * 0.6 for q in clay), -1)):
			lay(p, "chalk_skin", [[A @ (q + V(0, 0, dz)) for q in r_] for r_ in sh], [[col] * 5] * 3, out=lambda q, sg=sg: V(0, 0, sg))
	export("it_urn", ao_dist=0.2)


def it_burnt():
	"""what is left of a fire: charred timbers across each other, embers in the cracks, a pot on its side"""
	reset(46)
	p = "it"
	part(p)
	soot = ((0.030, 0.026, 0.025), (0.090, 0.070, 0.060), (0.260, 0.170, 0.115))
	Q = random.Random(6)
	mound(p, (0, 0, -0.03), 0.52, 0.44, 0.055, "stone_dark", 5.0)
	for k, (yaw, L, x, y, z, tip) in enumerate(((12, 0.95, 0.02, 0.05, 0.060, 0.02), (74, 0.80, -0.06, 0.00, 0.125, 0.05), (133, 0.88, 0.05, -0.04, 0.180, -0.03), (164, 0.62, -0.02, -0.18, 0.075, 0.10), (40, 0.55, 0.16, 0.10, 0.215, 0.06))):
		d = V(math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), tip).normalized()
		c = V(x, y, z)
		plank(p, c - d * L / 2, c + d * L / 2, (0.1 * (k - 2), 0, 1), 0.110 + 0.02 * (k % 2), 0.075, 40 + k, 0.0, 0.0, 0.10, soot, 9, 0.75)
	for k in range(11):
		m, r = Q.uniform(0, math.tau), Q.uniform(0.02, 0.22)
		sphere(p, "ember", Q.uniform(0.018, 0.034), (math.cos(m) * r, math.sin(m) * r, 0.050 + Q.uniform(0, 0.10)), scale=(1.3, 0.9, 0.7), rot=(0, 0, Q.uniform(0, 180)), seg=9, rings=6, bump=0.2)
	for k in range(9):
		m = k * math.tau / 9 + 0.2
		sphere(p, "stone", Q.uniform(0.070, 0.105), (math.cos(m) * 0.50, math.sin(m) * 0.44, 0.015), scale=(1.2, 0.95, 0.72), rot=(0, 0, Q.uniform(0, 180)), seg=11, rings=8, bump=0.26, tint=Q.uniform(0.55, 0.85))
	n0 = len(P(p).chunks)
	lathe(p, "iron", [(0.0, 0.0), (0.080, 0.004), (0.130, 0.050), (0.142, 0.120), (0.128, 0.180), (0.146, 0.196), (0.140, 0.206), (0.118, 0.186), (0.118, 0.110), (0.070, 0.030), (0.0, 0.020)], (0, 0, 0), n=22, tint=0.8)
	tube(p, "iron", [V(0.136 * math.cos(t), 0, 0.185 + 0.150 * math.sin(t)) for t in [i * math.pi / 10 for i in range(11)]], 0.0085, n=7)
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Matrix.Translation(V(0.40, -0.30, 0.085)) @ Euler((math.radians(74), math.radians(10), math.radians(38))).to_matrix().to_4x4(), verts=bm.verts)
	export("it_burnt", ao_dist=0.2, moss_k=0.0)


def it_barrel_note():
	"""a barrel with a notice nailed to it"""
	reset(48)
	p = "it"
	part(p)
	barrel_on(p, (0, 0, -0.05), 1.16)
	def at(x, y, lift=0.0):
		m = x / 0.372
		loose = 0.050 * step(0.06, 0.17, x) * step(0.02, -0.14, y)
		return V(math.sin(m) * (0.374 + lift + loose), -math.cos(m) * (0.374 + lift + loose), 0.395 + y)
	g = [[at((u / 8 - 0.5) * 0.30, (0.5 - v / 9) * 0.34 + 0.006 * math.sin(u * 2.1) * (v in (0, 9))) for u in range(9)] for v in range(10)]
	cs = [[tuple(x * (1.0 + 0.20 * noise.noise(V(u * 0.7, v * 0.6, 2)) - (0.20 if u in (0, 8) or v in (0, 9) else 0)) for x in PAPER) for u in range(9)] for v in range(10)]
	lay(p, "cloth_skin", g, cs, out=lambda q: V(q.x, q.y, 0))
	lay(p, "cloth_skin", [[V(q.x * 0.992, q.y * 0.992, q.z) for q in r_] for r_ in g], [[tuple(x * 0.6 for x in PAPER)] * 9] * 10, out=lambda q: -V(q.x, q.y, 0))
	for k in range(5):
		y, w = 0.070 - 0.036 * k, (0.095, 0.105, 0.088, 0.100, 0.055)[k]
		x = -0.105
		while x < -0.105 + w * 2 - 0.02:
			l = rnd(0.018, 0.045)
			strip(p, lambda a, b: at(a, b, 0.0030), [[(x, y + 0.0045), (x + l, y + 0.0055)], [(x, y - 0.0045), (x + l, y - 0.0035)]], INK, "cloth_skin")
			x += l + 0.012
	strip(p, lambda a, b: at(a, b, 0.0030), [[(-0.085, 0.132), (0.0, 0.134), (0.085, 0.132)], [(-0.085, 0.112), (0.0, 0.113), (0.085, 0.112)]], (0.480, 0.060, 0.045), "cloth_skin")
	bolt(p, at(0.0, 0.156, 0.006), 0.013, "iron")
	export("it_barrel_note", ao_dist=0.2)


def it_cage():
	"""the raiders' cage: iron bars, a plank floor, a barred door on the front that swings"""
	reset(49)
	p = "it"
	part(p)
	w, d, h = 1.35, 1.15, 1.05
	box(p, "wood_dark", (w + 0.12, d + 0.12, 0.10), (0, 0, 0.05), bevel=0.02)
	for x in (-w / 2, w / 2):
		for y in (-d / 2, d / 2):
			box(p, "iron", (0.07, 0.07, h), (x, y, 0.10 + h / 2), bevel=0.01)
	for z in (0.14, 0.62, 0.08 + h):
		for y in (-d / 2, d / 2):
			if y > 0 or z != 0.62:
				box(p, "iron", (w, 0.05, 0.05), (0, y, z), bevel=0.008)
		for x in (-w / 2, w / 2):
			box(p, "iron", (0.05, d, 0.05), (x, 0, z), bevel=0.008)
	n = 7
	for k in range(1, n):
		x = (k / n - 0.5) * w
		tube(p, "iron", [(x, d / 2, 0.1), (x, d / 2, 0.08 + h)], 0.018, n=5)
	for k in range(1, 6):
		y = (k / 6 - 0.5) * d
		for x in (-w / 2, w / 2):
			tube(p, "iron", [(x, y, 0.1), (x, y, 0.08 + h)], 0.018, n=5)
	for k in range(1, n):
		x = (k / n - 0.5) * w
		tube(p, "iron", [(x, -d / 2, 0.10 + h), (x, d / 2, 0.10 + h)], 0.018, n=5)
	box(p, "wood", (w + 0.06, 0.24, 0.045), (0, d / 2 - 0.12, 0.14 + h), (0, 0, 1), bevel=0.010, tint=0.8)
	for k in range(9):
		tube(p, "twig", [(rnd(-0.5, 0.5), rnd(-0.4, 0.4), 0.12), (rnd(-0.5, 0.5), rnd(-0.4, 0.4), 0.14)], 0.008, n=4)
	door = part("door", p, pivot=(-w / 2 + 0.04, -d / 2, 0))
	for k in range(1, n):
		x = (k / n - 0.5) * w
		tube("door", "iron", [(x, -d / 2, 0.14), (x, -d / 2, 0.06 + h)], 0.018, n=5)
	for z in (0.20, 0.62, 0.02 + h):
		box("door", "iron", (w - 0.12, 0.045, 0.045), (0, -d / 2, z), bevel=0.008)
	box("door", "brass_old", (0.14, 0.09, 0.16), (w / 2 - 0.16, -d / 2 - 0.03, 0.62), bevel=0.02)
	build_objects()
	anims({"open": (24, {"door": lambda ph: (None, (0, 0, -112 * explore.sstep(0, 1, ph)), None)})}, n=12)
	export("it_cage")


ITEMS = {f.__name__: f for f in (it_cage, it_lantern, it_daymark, it_carving, it_coffer, it_vault, it_chest, it_tower_door, it_key, it_oar, it_chart, it_bottle, it_salvage, it_glass, it_dig, it_nest_glass, it_urn, it_burnt, it_barrel_note)}

if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ITEMS.items():
		if "all" in which or k in which:
			fn()
