"""The people who write the letters, on the islands where they live: H. of the Winter Station, Bertram, Miss Quill, Mr Pym, Barnaby Finch, the Astronomer, Ilse, and Pim
with her Gran. Front = -Y, feet on the ground. They stand, look about, and lift a hand when they talk."""
from kit import *
import kit
from critter import V, slab, bez, rot_to
from skin import lay, mix, shade, leaves, turned, disc
from people import boots, fist, lock, curl, walk_spec, limbs, lantern_big, buckle, pouch
import crew

kit.PAL.update({
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
	"shell_skin": ((0.40, 0.40, 0.42), 0.60, 0.0, None, 0, 0.0),
	"paint_cream": ((0.80, 0.74, 0.62), 0.8, 0.0, None, 0, 0.0),
	"blush": ((0.80, 0.42, 0.32), 0.7, 0.0, None, 0, 0.0),
	"hair_sand": ((0.62, 0.47, 0.28), 0.9, 0.0, None, 0, 0.10),
	"jam": ((0.42, 0.030, 0.035), 0.2, 0.0, None, 0, 0.0),
	"candle": ((1.0, 0.72, 0.30), 0.5, 0.0, (1.0, 0.66, 0.26), 2.6, 0.0),
	"pear_gold": ((0.74, 0.50, 0.10), 0.5, 0.0, None, 0, 0.10),
})

CREAMY = (0.70, 0.62, 0.47)
BRASSY = (0.62, 0.42, 0.13)


def robe(p, prof, paint, folds=7, deep=0.0, sx=1.0, sy=0.84, a0=0.0, a1=360.0, nu=40, c=(0, 0, 0), mat="cloth_skin", inside=None):
	"""cloth turned on a wheel: prof = [(radius, height)], painted by paint(u round, v down), with folds that grow towards the hem"""
	c = V(c)
	m = len(prof) - 1
	full = abs(a1 - a0) > 359
	n = nu if full else nu + 1
	F, K = [], []
	for j, (r, z) in enumerate(prof):
		row, col = [], []
		for i in range(n):
			u = i / nu
			a = math.radians(a0 + (a1 - a0) * u - 90)
			q = r + deep * (j / m) ** 1.4 * math.sin(u * folds * math.tau)
			row.append(c + V(math.cos(a) * q * sx, math.sin(a) * q * sy, z))
			k = paint(u, j / m)
			col.append(tuple(x * (1.0 + 0.16 * math.sin(u * folds * math.tau) * (j / m) if deep else 1.0) for x in k))
		F.append(row)
		K.append(col)
	lay(p, mat, F, K, wrap=full, out=lambda q: V(q.x - c.x, q.y - c.y, 0.05))
	if inside:
		lay(p, mat, [[V(c.x + (q.x - c.x) * 0.95, c.y + (q.y - c.y) * 0.95, q.z + 0.004) for q in row] for row in F], [[inside for _ in row] for row in F], wrap=full, out=lambda q: -V(q.x - c.x, q.y - c.y, 0.0))
	return F


def sleeve(p, pts, rs, col, cuff=None, mat="cloth_skin", n=11):
	"""a painted tube along pts"""
	pts = [V(q) for q in pts]
	rows, cols = [], []
	for i, (q, r) in enumerate(zip(pts, rs)):
		d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
		s = d.cross(V(0, 1, 0))
		s = s.normalized() if s.length > 1e-3 else V(1, 0, 0)
		u = d.cross(s)
		rows.append([q + (s * math.cos(k * math.tau / n) + u * math.sin(k * math.tau / n)) * r for k in range(n)])
		c = cuff if cuff and i >= len(pts) - 2 else col
		cols.append([tuple(x * (0.90 + 0.14 * math.sin(k * math.tau / n + 1.0)) for x in c) for k in range(n)])
	mid = sum(pts, V(0, 0, 0)) / len(pts)
	lay(p, mat, rows, cols, wrap=True, caps=True, out=lambda c: c - min(pts, key=lambda q: (q - c).length))


def face(h, hc, tint=1.0, brow="hair_nut", age=0.0, smile=1.0, eye="iris", specs=False, nose=1.0):
	sphere(h, "skin", 0.190, hc, scale=(0.96, 0.95, 1.08), seg=22, rings=15, tint=tint)
	sphere(h, "skin", 0.098, hc + V(0, -0.066, -0.130), scale=(1.05, 1.0, 0.75), seg=12, rings=8, tint=tint)
	tube(h, "skin", [hc + V(0, -0.176, 0.022), hc + V(0, -0.176 - 0.034 * nose, -0.022), hc + V(0, -0.188, -0.040)], [0.016, 0.026 * nose, 0.019], n=7, tint=tint * 0.96)
	for sx in (-1, 1):
		e = hc + V(sx * 0.068, -0.160, 0.022)
		sphere(h, "white", 0.034, e, scale=(1.0, 0.42, 0.95), rot=(0, 0, sx * 18), seg=12, rings=8)
		sphere(h, eye, 0.023, e + V(-sx * 0.002, -0.011, 0), scale=(1, 0.5, 1.05), seg=10, rings=7)
		sphere(h, "eye_dark", 0.013, e + V(-sx * 0.002, -0.018, 0), scale=(1, 0.6, 1.05), seg=8, rings=6)
		sphere(h, "white", 0.007, e + V(0.009, -0.025, 0.012), seg=6, rings=4)
		tube(h, brow, [e + V(-sx * 0.036, -0.006, 0.054), e + V(sx * 0.006, -0.014, 0.074), e + V(sx * 0.046, 0.012, 0.056)], [0.010 + 0.006 * age, 0.013 + 0.008 * age, 0.005], n=4)
		sphere(h, "skin", 0.036, hc + V(sx * 0.180, 0.005, -0.015), scale=(0.5, 0.85, 1.15), seg=8, rings=6, tint=tint * 0.92)
		sphere(h, "blush", 0.034, hc + V(sx * 0.106, -0.133, -0.042), scale=(1, 0.34, 0.72), rot=(0, 0, sx * 34), seg=10, rings=6, tint=tint)
		if specs:
			torus(h, "brass", 0.048, 0.0062, e + V(0, -0.030, 0), rot=(90, 0, sx * 10), seg=20, segr=5)
			tube(h, "brass", [e + V(sx * 0.048, -0.024, 0.004), hc + V(sx * 0.178, 0.0, 0.020)], 0.0045, n=4)
	if specs:
		tube(h, "brass", [hc + V(-0.022, -0.196, 0.030), hc + V(0, -0.206, 0.036), hc + V(0.022, -0.196, 0.030)], 0.0050, n=4)
	tube(h, "mouth", [hc + V(-0.046, -0.176, -0.082), hc + V(0, -0.190, -0.082 - 0.016 * smile), hc + V(0.050, -0.174, -0.080 + 0.004 * smile)], [0.006, 0.010, 0.006], n=5)


def beard(h, hc, col, col2, L=0.16, wide=1.0, n=22, tash=True):
	for k in range(n):
		a = math.radians(-78 + 156 * k / (n - 1))
		d = V(math.sin(a), -math.cos(a), 0)
		for row in range(2):
			r0 = hc + V(d.x * 0.165 * wide, d.y * 0.158, -0.070 - 0.045 * row)
			lock(h, col if (k + row) % 3 else col2, bez(r0, r0 + V(d.x * 0.05, d.y * 0.05, -L * 0.5), r0 + V(d.x * 0.015, d.y * 0.035, -L * (1.15 - 0.55 * abs(math.sin(a)) + 0.12 * (k % 2))), 6), 0.030, 5)
	if tash:
		for sx in (-1, 1):
			for k in range(3):
				a = hc + V(sx * 0.010, -0.196, -0.048 - 0.008 * k)
				lock(h, col if k % 2 else col2, bez(a, a + V(sx * 0.055, -0.022, 0.006), a + V(sx * (0.115 - 0.012 * k), 0.030, -0.040 - 0.012 * k), 6), 0.024, 5)


def thatch(h, hc, col, col2, n=24, L=0.10, front=0.4):
	"""short hair all round, open at the face"""
	sphere(h, col, 0.198, hc + V(0, 0.024, 0.026), scale=(1.0, 0.98, 1.0), seg=16, rings=11, tint=0.72)
	g = math.pi * (3 - math.sqrt(5))
	for k in range(n * 3):
		zz = 1 - (k + 0.5) / (n * 3) * 1.25
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = V(math.cos(g * k) * rr, math.sin(g * k) * rr, zz)
		if d.y < -front and d.z < 0.62:
			continue
		q = hc + V(d.x * 0.190, d.y * 0.186 + 0.022, d.z * 0.194 + 0.024)
		lock(h, col if k % 3 else col2, [q, q + d * 0.022 + V(d.x * 0.02, d.y * 0.02, -L * 0.42), q + d * 0.012 + V(d.x * 0.02, d.y * 0.02, -L)], 0.030, 5)


def legs(col, stance=0.115, boot="boot", s=1.0, tall=0.66, bare=None):
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * stance
		part("leg_" + nm, "root", (x, 0, tall))
		sleeve("leg_" + nm, [(x, 0, tall + 0.05), (x * 1.05, -0.004, tall - 0.15), (x * 1.02, 0, 0.36)], [0.108 * s, 0.106 * s, 0.092 * s], col)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.38))
		if bare:
			tube("shin_" + nm, "skin", [(x, 0, 0.42), (x, 0.004, 0.30), (x, 0.012, 0.20)], [0.066, 0.070, 0.056], n=9, tint=bare)
			sleeve("shin_" + nm, [(x, 0.008, 0.31), (x, 0.012, 0.18)], [0.074, 0.072], (0.42, 0.44, 0.36))
		else:
			sleeve("shin_" + nm, [(x, 0, 0.43), (x, 0.004, 0.31), (x, 0.012, 0.19)], [0.092 * s, 0.094 * s, 0.092 * s], tuple(q * 0.94 for q in col))
		boots("shin_" + nm, x, 1.02, mat=boot)


def arms(col, cuff, shoulder=0.255, z=1.140, hand="skin", tint=1.0, s=1.0, bend=((0.0, -0.030), (0.0, -0.030))):
	"""both arms, hanging a little forward; returns where the hands are"""
	out = {}
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * shoulder, 0.0, z)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.070, 0.008, -0.225)
		hd = el + V(sd * 0.020, -0.040, -0.225)
		sleeve("arm_" + nm, [sh + V(-sd * 0.03, 0, 0.040), sh.lerp(el, 0.5) + V(sd * 0.012, 0, 0), el], [0.088 * s, 0.092 * s, 0.084 * s], col)
		part("fore_" + nm, "arm_" + nm, el)
		sleeve("fore_" + nm, [el + V(0, 0, 0.020), el.lerp(hd, 0.40), el.lerp(hd, 0.66), el.lerp(hd, 0.80)], [0.082 * s, 0.084 * s, 0.092 * s, 0.090 * s], col, cuff)
		fist("fore_" + nm, hd + V(0, -0.004, -0.012), 0.92, hand, hand, sd)
		out[nm] = hd
	return out


def poses(name, hold_l=0.0, hold_r=0.0, lively=1.0, skips=False):
	"""idle, and talk: one hand up, head going. hold = how far that arm is always lifted, for whatever it carries"""
	build_objects()
	extra = {}
	if hold_l:
		extra["arm_L"] = lambda ph: (None, (hold_l * 0.45, S(ph, 1.5), 4), None)
		extra["fore_L"] = lambda ph: (None, (hold_l, 0, 6), None)
	if hold_r:
		extra["arm_R"] = lambda ph: (None, (hold_r * 0.45, -S(ph, 1.5), -4), None)
		extra["fore_R"] = lambda ph: (None, (hold_r, 0, -6), None)
	walk, idle = walk_spec(24, 34, 18, 18, 0.030, 4.0, extra_walk=extra, extra_idle=extra)
	talk = dict(idle)
	free = "R" if not hold_r else "L"
	sg = -1 if free == "R" else 1
	if not (hold_l and hold_r):
		talk["arm_" + free] = lambda ph: (None, (34 + S(ph, 9), 0, sg * 10), None)
		talk["fore_" + free] = lambda ph: (None, (62 + S(ph * 2, 15 * lively, 0.1), 0, 0), None)
	talk["head"] = lambda ph: (None, (S(ph * 2, 4.0 * lively), 0, S(ph, 8.0)), None)
	talk["body"] = lambda ph: ((0, 0, abs(S(ph * 2, 0.008 * lively))), (0, S(ph, 1.4), S(ph, 3.0)), None)
	acts = {"idle": (72, idle), "talk": (40, talk)}
	if skips:
		# nobody of eight walks anywhere: up on every other step, and the head goes with it
		acts["walk"] = (18, {**walk, "body": lambda ph: ((0, 0, abs(S(ph, 0.075, 0.25)) - 0.012), (-5, S(ph, 3.0), S(ph, 6.0)), None), "head": lambda ph: (None, (4 + S(ph * 2, 5.0, 0.1), 0, -S(ph, 7.0)), None)})
	anims(limbs(acts), n=14)
	export(name, ao_dist=0.20, ao_k=0.55)


def start(seed):
	reset(seed)
	part("root")


# ------------------------------------------------------------------ H., of the Winter Station
def harald():
	"""as wide as a door in a mustard parka with a navy yoke and a fur hood, a knitted hat, frost in a sandy beard, and a jar of jam"""
	start(910)
	OCHRE, YOKE, FUR = (0.52, 0.300, 0.060), (0.045, 0.085, 0.155), (0.40, 0.30, 0.20)
	legs((0.13, 0.15, 0.20), 0.128, s=1.12)
	part("body", "root", (0, 0, 0.66))
	b = "body"
	robe(b, [(0.10, 1.32), (0.225, 1.27), (0.300, 1.16), (0.318, 1.02), (0.322, 0.86), (0.345, 0.70), (0.372, 0.54)], lambda u, v: YOKE if v > 0.93 or v < 0.42 else (CREAMY if v < 0.52 and int(u * 30) % 2 else ((0.40, 0.06, 0.04) if v < 0.52 else OCHRE)), 6, 0.012, inside=(0.12, 0.08, 0.05), nu=60)
	robe(b, [(0.378, 0.575), (0.405, 0.54), (0.398, 0.490), (0.365, 0.485)], lambda u, v: shade(FUR, 0.8, 1.15), 26, 0.014, nu=78)
	robe(b, [(0.326, 0.885), (0.338, 0.88), (0.338, 0.82), (0.326, 0.815)], lambda u, v: (0.20, 0.11, 0.05), 1, 0)
	buckle(b, (0, -0.286, 0.850), 0.10, 0.09)
	for k in range(3):
		tube(b, "wood_pale", [(-0.045, -0.262 - 0.006 * k, 1.16 - 0.105 * k), (0.045, -0.262 - 0.006 * k, 1.16 - 0.105 * k)], 0.020, n=6)
	pouch(b, (-0.245, -0.185, 0.735), 0.15, 0.15, 0.08, 38)
	tube(b, "rope", [(0.245, -0.10, 1.24), (0.10, -0.275, 1.05), (-0.16, -0.275, 0.92), (-0.29, -0.10, 0.86)], 0.020, n=6)
	part("head", "body", (0, 0, 1.30))
	h = "head"
	hc = V(0, -0.020, 1.500)
	face(h, hc, 0.98, "hair_sand", 1.0)
	beard(h, hc, "hair_sand", "hair_white", 0.15, 1.05, 24)
	robe(h, [(0.010, 0.222), (0.100, 0.208), (0.172, 0.160), (0.200, 0.100), (0.212, 0.090), (0.212, 0.045), (0.196, 0.040)], lambda u, v: (0.42, 0.06, 0.05) if v > 0.70 else (CREAMY if 0.35 < v < 0.52 and int(u * 24) % 2 else YOKE), 14, 0.003, 1, 1, c=hc)
	# the hood: a shell round the back of the head, and a ruff of fur round its edge
	N = 26
	rows, cols = [], []
	for j in range(8):
		t = j / 7
		y = -0.085 + 0.33 * t
		r = 0.268 * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.15) / 0.86) ** 2.4)) + 0.004
		rows.append([hc + V(math.sin(k * math.tau / N) * r, y, math.cos(k * math.tau / N) * r * 1.05 + 0.005) for k in range(N)])
		cols.append([tuple(x * (0.85 + 0.2 * (k % 5 == 0)) for x in (YOKE if j > 5 else OCHRE)) for k in range(N)])
	lay(h, "cloth_skin", rows, cols, wrap=True, out=lambda c: c - (hc + V(0, 0.02, 0)))
	sphere(h, "navy", 0.060, hc + V(0, 0.236, 0.005), scale=(1, 0.4, 1), seg=12, rings=7)
	for k in range(46):
		a = k * math.tau / 46
		d = V(math.sin(a), -0.55, math.cos(a) * 1.05)
		q = hc + V(math.sin(a) * 0.258, -0.090, math.cos(a) * 0.272)
		lock(h, "hair_sand" if k % 3 else "knit_cream", [q, q + d * 0.045, q + d * 0.085 + V(0, 0.02, -0.01)], 0.032, 5)
	hands = arms(OCHRE, YOKE, 0.300, 1.150, "leather", 1.0, 1.10)
	# the jam: a glass jar with a cloth lid
	j = hands["R"] + V(0.0, -0.085, 0.0)
	f = "fore_R"
	lathe(f, "jam", [(0.0, -0.075), (0.066, -0.075), (0.072, -0.05), (0.072, 0.045), (0.058, 0.065), (0.0, 0.065)], j, n=16)
	robe(f, [(0.0, 0.088), (0.060, 0.082), (0.070, 0.066), (0.090, 0.040)], lambda u, v: (0.62, 0.08, 0.07) if int(u * 16) % 2 else CREAMY, 8, 0.010, 1, 1, c=j)
	torus(f, "rope", 0.066, 0.009, j + V(0, 0, 0.062), seg=14, segr=4)
	box(f, "paint_cream", (0.062, 0.006, 0.050), j + V(0, -0.072, -0.006), bevel=0.002)
	poses("folk_harald", 0, 58)


# ------------------------------------------------------------------ Bertram, of the Mangrove Lookout
def bertram():
	"""long and thin, in shorts and a mackintosh, with a straw hat, a telescope on a string and mud up to the knee"""
	start(911)
	MAC, MAC2 = (0.34, 0.33, 0.17), (0.22, 0.21, 0.10)
	legs((0.42, 0.33, 0.19), 0.095, tall=0.74, s=0.86, bare=0.92)
	part("body", "root", (0, 0, 0.74))
	b = "body"
	robe(b, [(0.085, 1.36), (0.165, 1.31), (0.205, 1.20), (0.200, 1.06), (0.205, 0.92), (0.250, 0.74), (0.300, 0.56)], lambda u, v: MAC2 if v > 0.94 or abs(u - 0.0) < 0.012 or u > 0.988 else MAC, 5, 0.016, inside=(0.40, 0.28, 0.13))
	for k in range(4):
		sphere(b, "brass", 0.017, (0.028, -0.175 - 0.008 * k, 1.20 - 0.115 * k), scale=(1, 0.6, 1), seg=8, rings=5)
	pouch(b, (0.170, -0.170, 0.80), 0.13, 0.15, 0.07, -34)
	box(b, "paint_cream", (0.085, 0.03, 0.115), (0.172, -0.198, 0.885), (6, 0, -34), bevel=0.004)      # the notebook
	robe(b, [(0.088, 1.365), (0.128, 1.350), (0.132, 1.310), (0.110, 1.290)], lambda u, v: (0.55, 0.20, 0.06) if int(u * 14) % 2 else (0.10, 0.20, 0.26), 3, 0.006)
	tube(b, "leather", [(-0.09, -0.12, 1.33), (-0.03, -0.20, 1.16), (0.0, -0.225, 1.06), (0.03, -0.20, 1.16), (0.09, -0.12, 1.33)], 0.009, n=4)
	tube(b, "brass_old", [(-0.115, -0.238, 1.05), (0.005, -0.242, 1.045)], 0.034, n=10)
	tube(b, "leather", [(0.005, -0.242, 1.045), (0.125, -0.246, 1.040)], 0.042, n=10)
	part("head", "body", (0, 0, 1.36))
	h = "head"
	hc = V(0, -0.018, 1.545)
	face(h, hc, 0.96, "hair_nut", 0.3, 1.0, nose=1.45)
	thatch(h, hc + V(0, 0, -0.02), "hair_nut", "hair_nut2", 14, 0.11, 0.25)
	for sx in (-1, 1):
		lock(h, "hair_nut", [hc + V(sx * 0.006, -0.200, -0.052), hc + V(sx * 0.050, -0.206, -0.050), hc + V(sx * 0.090, -0.178, -0.066)], 0.018, 5)
	straw = lambda u, v: tuple(x * (0.86 + 0.22 * ((int(u * 40) + int(v * 12)) % 2)) for x in (0.66, 0.48, 0.19))
	robe(h, [(0.015, 0.300), (0.110, 0.296), (0.170, 0.258), (0.196, 0.175), (0.206, 0.120), (0.300, 0.098), (0.372, 0.070), (0.380, 0.055)], straw, 5, 0.012, 1, 1, c=hc, nu=44, inside=(0.34, 0.24, 0.10))
	robe(h, [(0.200, 0.172), (0.212, 0.168), (0.214, 0.126), (0.206, 0.122)], lambda u, v: (0.10, 0.27, 0.28), 1, 0, 1, 1, c=hc)
	arms(MAC, MAC2, 0.198, 1.255, "skin", 1.0, 0.84)
	poses("folk_bertram", 0, 0, 1.3)


# ------------------------------------------------------------------ Miss Ottoline Quill, of the Whale House
def quill():
	"""very upright, in a long sea-green dress with a lace collar, silver hair in a bun with a quill through it, and a small bone she is fond of"""
	start(912)
	SEA_, SEA2 = (0.045, 0.200, 0.215), (0.028, 0.115, 0.130)
	part("body", "root", (0, 0, 0.62))
	b = "body"
	hem = lambda u, v: CREAMY if 0.90 < v < 0.945 else (SEA2 if v > 0.945 or (u * 14) % 1 < 0.10 else SEA_)
	robe(b, [(0.080, 1.300), (0.150, 1.262), (0.196, 1.165), (0.190, 1.050), (0.158, 0.940), (0.215, 0.800), (0.285, 0.560), (0.345, 0.280), (0.375, 0.060), (0.372, 0.030)], hem, 9, 0.026, nu=72, inside=(0.02, 0.06, 0.07))
	robe(b, [(0.072, 1.330), (0.092, 1.322), (0.170, 1.268), (0.212, 1.205), (0.216, 1.188)], lambda u, v: (0.80, 0.76, 0.66) if (int(u * 36) + int(v * 6)) % 3 else (0.58, 0.55, 0.48), 18, 0.012, nu=72)
	robe(b, [(0.164, 0.975), (0.172, 0.970), (0.172, 0.905), (0.164, 0.900)], lambda u, v: (0.36, 0.23, 0.08), 1, 0)
	disc(b, V(0, -0.176, 1.215), (0, -1, 0.35), 0.038, lambda r, a: BRASSY if r > 0.7 else (0.80, 0.78, 0.70), "shell_skin")
	# keys, a great many, on a ring
	for k in range(6):
		q = V(-0.150 + 0.012 * k, -0.105 - 0.006 * k, 0.905)
		tube(b, "brass_old", [q, q + V(-0.008 + 0.004 * k, -0.030, -0.110 - 0.012 * (k % 3))], 0.0075, n=4)
	torus(b, "brass", 0.036, 0.006, (-0.125, -0.122, 0.905), rot=(80, 0, 30), seg=14, segr=4)
	part("head", "body", (0, 0, 1.33))
	h = "head"
	hc = V(0, -0.020, 1.505)
	face(h, hc, 1.0, "hair_white", 0.2, 1.1, specs=True)
	sphere(h, "hair_white", 0.200, hc + V(0, 0.026, 0.030), scale=(1.0, 0.98, 1.0), seg=18, rings=12, tint=0.80)
	bun = hc + V(0, 0.110, 0.200)
	for k in range(22):
		a = math.radians(-172 + 344 * k / 21 + 90)
		d = V(math.cos(a), math.sin(a), 0)
		lo = hc + V(d.x * 0.190, d.y * 0.184 + 0.016, 0.070 if d.y < -0.2 else -0.060)
		mid = hc + V(d.x * 0.180, d.y * 0.165 + 0.034, 0.175)
		lock(h, "hair_white", list(reversed(bez(lo, mid, bun, 7))), 0.042, 6)
	for k in range(9):
		a = k * math.tau / 9
		q = bun + V(math.cos(a) * 0.058, math.sin(a) * 0.058, 0.030)
		curl(h, "hair_white", q, V(-math.sin(a), math.cos(a), 0.35), 0.13, 0.036, 1.0, 0.040, 6, k)
	sphere(h, "hair_white", 0.078, bun + V(0, 0, 0.034), seg=12, rings=9, tint=0.9)
	tube(h, "paint_cream", [bun + V(-0.15, -0.04, -0.01), bun + V(0.13, 0.02, 0.115)], [0.006, 0.008], n=5)
	slab(h, "paint_cream", [bun + V(0.06, 0.005, 0.082), bun + V(0.15, 0.025, 0.125), bun + V(0.24, 0.045, 0.172)], (0.3, -1, 0.2), [0.015, 0.060, 0.004], 0.006, 0)
	hands = arms(SEA_, CREAMY, 0.192, 1.180, "skin", 1.0, 0.80)
	f = "fore_R"
	c = hands["R"] + V(0, -0.075, 0.030)
	torus(f, "paint_cream", 0.052, 0.026, c, rot=(20, 40, 0), seg=16, segr=8)
	tube(f, "paint_cream", [c + V(0.03, -0.01, 0.03), c + V(0.06, -0.02, 0.085), c + V(0.035, -0.03, 0.125)], [0.026, 0.021, 0.010], n=7)
	poses("folk_quill", 0, 62, 0.7)


# ------------------------------------------------------------------ Mr Pym, of the Pearl Players
def pym():
	"""a very tall man in a plum tailcoat with a ruff, a moustache with points on it and a hat to be taken off to people"""
	start(913)
	PLUM, PLUM2, GOLD_ = (0.235, 0.040, 0.130), (0.135, 0.022, 0.080), (0.64, 0.43, 0.12)
	legs((0.10, 0.10, 0.12), 0.098, tall=0.78, s=0.86)
	part("body", "root", (0, 0, 0.78))
	b = "body"
	robe(b, [(0.085, 1.42), (0.175, 1.37), (0.225, 1.25), (0.205, 1.10), (0.180, 0.97), (0.205, 0.86)], lambda u, v: GOLD_ if v > 0.93 else (PLUM2 if (u * 10) % 1 < 0.08 else PLUM), 4, 0.004)
	# waistcoat, two rows of buttons, and the tails
	slab(b, "yellow", [V(0, -0.176, 0.92), V(0, -0.178, 1.08), V(0, -0.196, 1.24)], (0, -1, 0), [0.135, 0.150, 0.110], 0.020, 0)
	for sx in (-1, 1):
		for k in range(4):
			sphere(b, "brass", 0.015, (sx * 0.035, -0.196 - 0.003 * k, 1.20 - 0.075 * k), scale=(1, 0.6, 1), seg=7, rings=5)
		tail = lambda u, v, sx=sx: V(sx * (0.020 + 0.150 * u * (1 - 0.35 * v)), 0.165 + 0.085 * v + 0.02 * math.sin(u * 5), 0.90 - 0.56 * v)
		rows = [[tail(i / 6, j / 9) for i in range(7)] for j in range(10)]
		lay(b, "cloth_skin", rows, [[GOLD_ if i in (0, 6) or j == 9 else PLUM for i in range(7)] for j in range(10)], out=lambda c: V(0, 1, 0))
		lay(b, "cloth_skin", [[q + V(0, -0.012, 0) for q in r] for r in rows], [[(0.40, 0.05, 0.05) for i in range(7)] for j in range(10)], out=lambda c: V(0, -1, 0))
		tube(b, "brass_old", [(sx * 0.060, -0.140, 1.375), (sx * 0.095, -0.200, 1.22), (sx * 0.055, -0.196, 1.12)], 0.008, n=4)
	for k, (r, z) in enumerate(((0.170, 1.402), (0.182, 1.424), (0.172, 1.446))):
		N = 84
		lay(b, "cloth_skin", [[V(math.cos(i * math.tau / N) * q, math.sin(i * math.tau / N) * q * 0.94, z + (0.020 * math.sin(i * math.tau / 7) if q > 0.12 else 0)) for i in range(N)] for q in (0.080, r * 0.8, r)], [[(0.82, 0.78, 0.68) if i % 7 < 5 else (0.60, 0.57, 0.50) for i in range(N)] for _ in range(3)], wrap=True, out=lambda c: V(0, 0, 1))
		lay(b, "cloth_skin", [[V(math.cos(i * math.tau / N) * q, math.sin(i * math.tau / N) * q * 0.94, z - 0.006 + (0.020 * math.sin(i * math.tau / 7) if q > 0.12 else 0)) for i in range(N)] for q in (0.080, r * 0.8, r)], [[(0.55, 0.52, 0.46) for i in range(N)] for _ in range(3)], wrap=True, out=lambda c: V(0, 0, -1))
	part("head", "body", (0, 0, 1.45))
	h = "head"
	hc = V(0, -0.018, 1.635)
	face(h, hc, 0.98, "coal", 0.6, 1.4, nose=1.25)
	thatch(h, hc, "coal", "coal", 20, 0.10, 0.30)
	for sx in (-1, 1):
		a = hc + V(sx * 0.008, -0.200, -0.050)
		lock(h, "coal", bez(a, a + V(sx * 0.080, -0.030, -0.030), a + V(sx * 0.150, 0.010, 0.060), 8), 0.018, 5)
	lock(h, "coal", [hc + V(0, -0.176, -0.130), hc + V(0, -0.190, -0.165), hc + V(0, -0.176, -0.215)], 0.024, 5)
	hands = arms(PLUM, GOLD_, 0.218, 1.300, "skin", 1.0, 0.84)
	# the hat, held at his chest
	f = "fore_L"
	c = hands["L"] + V(0.02, -0.10, 0.02)
	def hat():
		robe(f, [(0.0, 0.190), (0.122, 0.188), (0.128, 0.170), (0.108, 0.040), (0.112, 0.004), (0.188, 0.016), (0.192, 0.004), (0.110, -0.006)], lambda u, v: (0.46, 0.06, 0.06) if 0.44 < v < 0.60 else (0.075, 0.060, 0.080), 2, 0.004, 1, 1)
		lock(f, "hair_white", bez(V(0.11, 0, 0.06), V(0.20, 0, 0.20), V(0.10, 0.03, 0.31), 8), 0.040, 6)
	turned(f, Matrix.Translation(c) @ Matrix.Rotation(math.radians(64), 4, "X") @ Matrix.Rotation(math.radians(20), 4, "Y"), hat)
	poses("folk_pym", 66, 0, 1.7)


# ------------------------------------------------------------------ Barnaby Finch, of the Salvage Yard
def finch():
	"""short, square and cross, in patched dungarees, with a flat cap, half his teeth and a plank he will not put down"""
	start(914)
	BLUE_, SHIRT = (0.115, 0.165, 0.235), (0.50, 0.34, 0.19)
	legs(BLUE_, 0.130, tall=0.58, s=1.16)
	part("body", "root", (0, 0, 0.58))
	b = "body"
	robe(b, [(0.090, 1.150), (0.210, 1.110), (0.285, 1.010), (0.310, 0.880), (0.312, 0.740), (0.290, 0.610), (0.262, 0.540)], lambda u, v: SHIRT if v < 0.40 else BLUE_, 5, 0.004)
	slab(b, "coat_navy", [V(0, -0.256, 0.74), V(0, -0.262, 0.87), V(0, -0.236, 0.99)], (0, -1, 0.1), [0.32, 0.30, 0.25], 0.024, 0, 1.6)
	for sx in (-1, 1):
		tube(b, "leather", [(sx * 0.105, -0.240, 1.000), (sx * 0.150, -0.110, 1.110), (sx * 0.130, 0.120, 1.090), (sx * 0.060, 0.245, 0.88)], 0.020, n=5)
		sphere(b, "brass", 0.022, (sx * 0.105, -0.256, 0.985), scale=(1, 0.5, 1), seg=8, rings=5)
	for x, z, w, col, r in ((-0.17, 0.665, 0.12, "knit_red", 8), (0.12, 0.615, 0.10, "yellow", -12)):
		box(b, col, (w, 0.02, w * 0.9), (x, -0.262 + abs(x) * 0.22, z), (0, 0, x * 90), bevel=0.004)
	for k, m in enumerate(("steel", "brass", "wood")):
		tube(b, m, [(-0.055 + 0.050 * k, -0.292, 0.90), (-0.055 + 0.052 * k, -0.296, 1.00)], 0.011, n=5)
	robe(b, [(0.098, 1.165), (0.142, 1.158), (0.150, 1.115), (0.118, 1.090)], lambda u, v: (0.52, 0.07, 0.05) if int(u * 22) % 2 else CREAMY, 4, 0.010)
	part("head", "body", (0, 0, 1.14))
	h = "head"
	hc = V(0, -0.024, 1.330)
	face(h, hc, 0.93, "hair_nut2", 1.0, -0.3, nose=1.5)
	thatch(h, hc + V(0, 0, -0.03), "hair_nut2", "hair_nut", 12, 0.09, 0.20)
	for k in range(16):
		a = math.radians(-70 + 140 * k / 15)
		q = hc + V(math.sin(a) * 0.170, -math.cos(a) * 0.170, -0.105)
		lock(h, "hair_white" if k % 4 == 1 else "hair_nut2", [q, q + V(math.sin(a) * 0.02, -math.cos(a) * 0.02, -0.03), q + V(0, 0, -0.055)], 0.020, 4)
	for sx in (-1, 1):
		for k in range(4):
			a = hc + V(sx * 0.010, -0.198, -0.050 - 0.006 * k)
			lock(h, "hair_nut2" if k % 2 else "hair_nut", bez(a, a + V(sx * 0.06, -0.03, -0.01), a + V(sx * (0.12 - 0.01 * k), 0.02, -0.07 - 0.012 * k), 6), 0.027, 5)
	cap = lambda u, v: tuple(x * (0.8 + 0.35 * ((int(u * 26) + int(v * 9)) % 2)) for x in (0.20, 0.17, 0.12))
	robe(h, [(0.010, 0.262), (0.130, 0.252), (0.218, 0.200), (0.226, 0.150), (0.196, 0.112)], cap, 3, 0.006, 1, 1.04, c=hc + V(0, 0.010, 0))
	slab(h, "leather", [hc + V(0, -0.175, 0.128), hc + V(0, -0.255, 0.108), hc + V(0, -0.300, 0.080)], (0, -0.25, 1), [0.28, 0.27, 0.16], 0.020, 0, 0.8)
	hands = arms(SHIRT, (0.42, 0.28, 0.15), 0.290, 1.010, "skin", 1.0, 1.06)
	f = "fore_R"
	c = hands["R"] + V(0.02, -0.02, 0.0)
	def plank():
		box(f, "driftwood", (0.150, 0.045, 1.55), (0, 0, 0.32), bevel=0.010)
		for z in (-0.30, 0.95):
			sphere(f, "rust", 0.018, (0.02, -0.026, z), seg=6, rings=4)
	turned(f, Matrix.Translation(c) @ Matrix.Rotation(math.radians(-12), 4, "Y"), plank)
	poses("folk_finch", 0, 6, 1.4)


# ------------------------------------------------------------------ the Astronomer, of the Moon Well
def astronomer():
	"""a night gown sewn with stars, a sleeping cap, a white beard to the waist, and he has only just woken up"""
	start(915)
	NIGHT_, NIGHT2 = (0.040, 0.055, 0.160), (0.022, 0.030, 0.095)
	part("body", "root", (0, 0, 0.62))
	b = "body"
	robe(b, [(0.085, 1.300), (0.180, 1.255), (0.235, 1.150), (0.250, 1.000), (0.262, 0.840), (0.290, 0.600), (0.335, 0.300), (0.370, 0.070), (0.366, 0.040)], lambda u, v: BRASSY if v > 0.95 else (NIGHT2 if (u * 9) % 1 < 0.12 else NIGHT_), 8, 0.022, nu=64, inside=(0.30, 0.22, 0.10))
	kit.R.seed(4)
	for k in range(38):
		a, z = rnd(-2.4, 2.4), rnd(0.14, 1.12)
		r = 0.250 + 0.120 * max(0.0, (0.85 - z) / 0.8) + 0.018
		n_ = V(math.sin(a), -math.cos(a) * 0.84, 0.12).normalized()
		c = V(math.sin(a) * r, -math.cos(a) * r * 0.84, z)
		s = n_.cross(V(0, 0, 1)).normalized()
		u_ = s.cross(n_)
		w = rnd(0.014, 0.034)
		pts = [c + n_ * 0.010 + (s * math.sin(i * math.pi / 5) + u_ * math.cos(i * math.pi / 5)) * w * (1.0 if i % 2 == 0 else 0.42) for i in range(10)]
		lay(b, "cloth_skin", [[c + n_ * 0.012] * 10, pts], [[(0.86, 0.74, 0.42)] * 10] * 2, wrap=True, smooth=False, out=lambda q, n_=n_: n_)
	tube(b, "rope", [(0.02, -0.226, 0.93), (-0.03, -0.262, 0.80), (-0.02, -0.285, 0.62)], 0.017, n=6)
	robe(b, [(0.262, 0.955), (0.272, 0.950), (0.272, 0.915), (0.262, 0.910)], lambda u, v: (0.58, 0.42, 0.18), 1, 0)
	part("head", "body", (0, 0, 1.31))
	h = "head"
	hc = V(0, -0.020, 1.490)
	face(h, hc, 0.99, "hair_white", 1.2, 0.8, specs=True, nose=1.2)
	beard(h, hc, "hair_white", "hair_white", 0.44, 0.92, 22)
	for sx in (-1, 1):
		for k in range(4):
			curl(h, "hair_white", hc + V(sx * 0.172, 0.02 + 0.045 * k, 0.02), V(sx * 0.5, 0.1, -0.85), 0.17, 0.028, 1.0, 0.040, 5, k)
	robe(h, [(0.206, 0.075), (0.214, 0.085), (0.214, 0.130), (0.202, 0.140)], lambda u, v: CREAMY, 1, 0, 1, 1, c=hc + V(0, 0.012, 0))
	# the cap: a long cone that falls over to one side, with a bobble
	pts = bez(hc + V(0, 0.015, 0.125), hc + V(0.02, 0.06, 0.46), hc + V(0.34, 0.12, 0.20), 12)
	sleeve(h, pts, [0.200 * (1 - (i / 12) ** 1.15) + 0.012 for i in range(13)], NIGHT_, n=18)
	for i in range(2, 11, 2):
		q, d = pts[i], (pts[i + 1] - pts[i - 1]).normalized()
		torus(h, "yellow", 0.200 * (1 - (i / 12) ** 1.15) + 0.014, 0.006, q, rot=rot_to(d), seg=20, segr=4)
	sphere(h, "hair_white", 0.050, pts[-1], seg=10, rings=8)
	hands = arms(NIGHT_, BRASSY, 0.232, 1.165, "skin", 1.0, 0.98)
	f = "fore_L"
	c = hands["L"] + V(0, -0.06, 0.03)
	lathe(f, "brass_old", [(0.0, 0.0), (0.070, 0.0), (0.075, 0.015), (0.022, 0.025), (0.020, 0.05), (0.0, 0.05)], c - V(0, 0, 0.02), n=14)
	cyl(f, "paint_cream", 0.020, 0.11, c + V(0, 0, 0.03), n=9)
	tube(f, "candle", [c + V(0, 0, 0.140), c + V(0.004, 0, 0.170), c + V(0, 0, 0.215)], [0.012, 0.017, 0.002], n=7)
	poses("folk_astronomer", 60, 0, 0.8)


# ------------------------------------------------------------------ Ilse, of the Pear Tree
def ilse():
	"""a postwoman's bag, a kerchief, an apron with pears in it, and the kind of face that knows what is in your letter"""
	start(916)
	RUST_, APR = (0.44, 0.165, 0.060), (0.66, 0.60, 0.46)
	part("body", "root", (0, 0, 0.62))
	b = "body"
	robe(b, [(0.085, 1.250), (0.170, 1.210), (0.232, 1.110), (0.232, 1.000), (0.215, 0.900), (0.262, 0.760), (0.320, 0.540), (0.362, 0.300), (0.380, 0.140), (0.376, 0.110)], lambda u, v: (0.62, 0.40, 0.12) if 0.90 < v < 0.96 else ((0.32, 0.11, 0.04) if (u * 12) % 1 < 0.10 else RUST_), 8, 0.024, nu=64, inside=(0.14, 0.06, 0.03))
	robe(b, [(0.226, 0.905), (0.275, 0.750), (0.334, 0.540), (0.376, 0.330)], lambda u, v: APR if v < 0.92 else (0.50, 0.12, 0.08), 3, 0.010, a0=-58, a1=58, nu=20)
	for sd in (-1, 1):
		x = sd * 0.10
		boots(b, x, 0.92)
	# pears, in the lap of the apron
	for x, y, z in ((-0.06, -0.300, 0.690), (0.055, -0.308, 0.680), (0.0, -0.316, 0.730)):
		lathe(b, "pear_gold", [(0.0, 0.068), (0.020, 0.062), (0.028, 0.030), (0.050, -0.010), (0.052, -0.035), (0.0, -0.058)], (x, y, z), n=11)
		tube(b, "wood", [(x, y, z + 0.062), (x + 0.010, y, z + 0.095)], 0.005, n=4)
	# the bag, and the letters in it
	tube(b, "leather", [(-0.165, -0.10, 1.205), (0.02, -0.226, 1.05), (0.205, -0.180, 0.88)], 0.018, n=5)
	box(b, "leather", (0.26, 0.10, 0.22), (0.285, -0.100, 0.770), (0, 0, -62), bevel=0.024)
	for k in range(4):
		box(b, "paint_cream", (0.15, 0.010, 0.10), (0.262 + 0.018 * k, -0.110 + 0.012 * k, 0.900 + 0.010 * (k % 2)), (rnd(-8, 8), rnd(-10, 10), -62), bevel=0.002, tint=rnd(0.85, 1.05))
	part("head", "body", (0, 0, 1.26))
	h = "head"
	hc = V(0, -0.020, 1.435)
	face(h, hc, 0.86, "hair_nut", 0.2, 1.5)
	sphere(h, "hair_nut", 0.197, hc + V(0, 0.024, 0.022), scale=(1.0, 0.98, 1.0), seg=16, rings=11, tint=0.7)
	for k in range(9):
		a = math.radians(-46 + 92 * k / 8)
		q = hc + V(math.sin(a) * 0.150, -math.cos(a) * 0.150, 0.125)
		lock(h, "hair_nut" if k % 2 else "hair_nut2", [q, q + V(math.sin(a) * 0.045, -math.cos(a) * 0.040, 0.0), q + V(math.sin(a) * 0.075 + 0.02, -math.cos(a) * 0.028, -0.055)], 0.030, 5)
	ker = lambda u, v: (0.72, 0.52, 0.16) if (int(u * 24) + int(v * 7)) % 4 == 0 else (0.060, 0.260, 0.250)
	robe(h, [(0.010, 0.236), (0.110, 0.222), (0.185, 0.160), (0.212, 0.075), (0.214, -0.020), (0.196, -0.110)], ker, 3, 0.004, 1, 1, a0=52, a1=308, c=hc + V(0, 0.022, 0), nu=34)
	robe(h, [(0.010, 0.237), (0.110, 0.223), (0.186, 0.160)], ker, 3, 0.0, 1, 1, c=hc + V(0, 0.022, 0), nu=34)
	for sx in (-1, 1):
		curl(h, "hair_nut", hc + V(sx * 0.165, -0.06, -0.06), V(sx * 0.3, -0.2, -0.95), 0.26, 0.034, 1.4, 0.036, 6, sx)
	hands = arms((0.66, 0.60, 0.46), (0.50, 0.12, 0.08), 0.228, 1.120, "skin", 0.86, 0.92)
	f = "fore_R"
	c = hands["R"] + V(0, -0.07, 0.02)
	box(f, "paint_cream", (0.150, 0.008, 0.100), c + V(-0.02, -0.02, 0.03), (-20, 0, 10), bevel=0.002)
	sphere(f, "float_red", 0.015, c + V(-0.02, -0.030, 0.026), scale=(1, 0.4, 1), seg=8, rings=5)
	poses("folk_ilse", 0, 60, 1.2)


# ------------------------------------------------------------------ Pim, who is eight, and her Gran
def pim():
	"""eight, in a red coat cut down from somebody else's, with two plaits and a compass"""
	start(917)
	RED_, NAVY_ = (0.50, 0.060, 0.045), (0.09, 0.12, 0.20)
	legs(NAVY_, 0.082, tall=0.50, s=0.80)
	part("body", "root", (0, 0, 0.50))
	b = "body"
	robe(b, [(0.075, 0.985), (0.145, 0.955), (0.180, 0.880), (0.182, 0.770), (0.200, 0.640), (0.245, 0.480), (0.268, 0.400)], lambda u, v: CREAMY if v > 0.95 else ((0.30, 0.03, 0.03) if abs(u) < 0.012 or u > 0.988 else RED_), 6, 0.016, inside=(0.20, 0.13, 0.08))
	for k in range(4):
		sphere(b, "yellow", 0.017, (0.020, -0.156 - 0.009 * k, 0.885 - 0.100 * k), scale=(1, 0.6, 1), seg=8, rings=5)
	robe(b, [(0.080, 1.000), (0.120, 0.992), (0.128, 0.955), (0.104, 0.935)], lambda u, v: (0.62, 0.44, 0.14) if int(u * 18) % 2 else (0.08, 0.26, 0.26), 3, 0.008)
	tube(b, "rope", [(-0.075, -0.11, 0.965), (0.0, -0.186, 0.800), (0.075, -0.11, 0.965)], 0.007, n=4)
	disc(b, V(0, -0.196, 0.785), (0, -1, 0.1), 0.046, lambda r, a: BRASSY if r > 0.75 else (0.78, 0.74, 0.62), "shell_skin")
	part("head", "body", (0, 0, 0.99))
	h = "head"
	hc = V(0, -0.018, 1.165)
	face(h, hc, 1.0, "hair_nut2", 0.0, 1.8)
	sphere(h, "hair_nut2", 0.198, hc + V(0, 0.024, 0.026), scale=(1.0, 0.98, 1.0), seg=16, rings=11, tint=0.8)
	for k in range(13):
		a = math.radians(-60 + 120 * k / 12)
		q = hc + V(math.sin(a) * 0.110, -math.cos(a) * 0.100, 0.172)
		lock(h, "hair_nut2" if k % 3 else "hair_nut", bez(q, q + V(math.sin(a) * 0.10, -math.cos(a) * 0.095, -0.01), q + V(math.sin(a) * 0.085, -math.cos(a) * 0.085, -0.095), 6), 0.034, 5)
	for sx in (-1, 1):
		a = hc + V(sx * 0.170, 0.050, -0.050)
		for k in range(6):
			q = a + V(sx * (0.030 + 0.016 * k), 0.01, -0.050 * k)
			sphere(h, "hair_nut2" if k % 2 else "hair_nut", 0.038 - 0.003 * k, q, scale=(1, 0.9, 0.85), seg=9, rings=6)
		sphere(h, "knit_red", 0.024, a + V(sx * 0.130, 0.01, -0.305), seg=8, rings=5, tint=1.4)
		lock(h, "hair_nut2", [a + V(sx * 0.130, 0.01, -0.31), a + V(sx * 0.140, 0.0, -0.345), a + V(sx * 0.150, 0.0, -0.385)], 0.024, 5)
	hat_ = lambda u, v: (0.70, 0.60, 0.44) if v > 0.78 else ((0.08, 0.26, 0.26) if int(v * 9) % 2 else (0.10, 0.34, 0.33))
	robe(h, [(0.012, 0.262), (0.095, 0.246), (0.170, 0.190), (0.204, 0.115), (0.216, 0.100), (0.216, 0.055), (0.200, 0.050)], hat_, 12, 0.003, 1, 1, c=hc + V(0, 0.016, 0))
	sphere(h, "paint_cream", 0.050, hc + V(0, 0.016, 0.285), seg=10, rings=7)
	hands = arms(RED_, CREAMY, 0.176, 0.900, "skin", 1.0, 0.74)
	f = "fore_R"
	c = hands["R"] + V(0.0, -0.06, -0.01)
	box(f, "paint_cream", (0.085, 0.045, 0.055), c, (0, 0, 12), bevel=0.016, tint=1.05)      # the soap
	poses("folk_pim", 0, 56, 2.0, skips=True)


ALL = {"folk_harald": harald, "folk_bertram": bertram, "folk_quill": quill, "folk_pym": pym, "folk_finch": finch, "folk_astronomer": astronomer, "folk_ilse": ilse, "folk_pim": pim}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
