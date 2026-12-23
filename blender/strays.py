"""Creatures that belong to nobody: the lobster with a tree on its back, the clockwork kingfisher, the crab with a seal pressed into it, the
digger, the purse, the mine and the wick thief; two fish for the pool; and the lens maker's lamp and kit. Front = -Y."""
from kit import *
import kit
from critter import *
from creatures import crab_walk_spec
from skin import *
from towers import beam, bolt, lashing, around, wave
from people import fist, buckle, pouch, walk_spec, limbs
from deep import dead_lantern
from storm import band
from ice import rusty
from pieces5 import leaves

VI, VI2, VI3 = (0.140, 0.055, 0.195), (0.245, 0.110, 0.300), (0.360, 0.180, 0.390)


def violet(q, u, a, n):
	c = mix(VI, VI2, 0.5 + fbm(q, 2.4) * 1.3)
	return mix(c, (0.37, 0.215, 0.19), step(0.18, 0.42, fbm(q, 3.2, 8.0)) * 0.55)


def ship_bottle(p, top, s):
	"""a stoppered bottle with a wreck in it"""
	t = V(top)
	rope(p, [t, t - V(0, 0, 0.10)], 0.014)
	c = t - V(0, 0, 0.17)
	cyl(p, "wood", 0.055 * s, 0.09 * s, c + V(0, 0, 0.02), n=9)
	for k in range(3):
		torus(p, "rope", 0.066 * s, 0.014 * s, c - V(0, 0, 0.025 * k * s), seg=11, segr=4)
	lathe(p, "bottle_sea", [(0.058 * s, 0.02 * s), (0.062 * s, -0.08 * s), (0.150 * s, -0.17 * s), (0.215 * s, -0.31 * s), (0.215 * s, -0.42 * s), (0.150 * s, -0.55 * s), (0.0, -0.57 * s)], c, n=16)
	for sg in (-1, 1):
		m = c + V(0, sg * 0.200 * s, -0.40 * s)
		slab(p, "coal", [m + V(-0.12, 0, 0.02) * s, m + V(0, 0, -0.03) * s, m + V(0.12, 0, 0.03) * s], (0, sg, 0), 0.06 * s, 0.015 * s)
		tube(p, "coal", [m, m + V(0.03, 0, 0.17) * s], 0.008 * s, n=4)
		tube(p, "coal", [m + V(-0.05, 0, 0.09) * s, m + V(0.09, 0, 0.12) * s], 0.006 * s, n=4)
	for k in range(8):
		a = k * 0.8
		sphere(p, "barnacle", 0.030 * s, c + V(math.cos(a) * 0.165 * s, math.sin(a) * 0.165 * s, -0.50 * s), seg=6, rings=4)


def treelobster():
	reset(1030)
	part("root")
	b = "body"
	z = 0.80
	part(b, "root", (0, 0, z))
	part("tail1", b, (0, 0.95, z))
	part("tail2", "tail1", (0, 1.55, z + 0.02))
	sk = Skin([(0, -1.02, z - 0.02, 0.05, 0.08, 0.05), (0, -0.90, z - 0.02, 0.24, 0.20, 0.16), (0, -0.60, z, 0.44, 0.40, 0.28), (0, -0.10, z, 0.56, 0.55, 0.36), (0, 0.45, z, 0.54, 0.50, 0.34), (0, 0.95, z, 0.42, 0.38, 0.28), (0, 1.45, z + 0.02, 0.32, 0.28, 0.22), (0, 1.95, z + 0.04, 0.20, 0.16, 0.14)], fine=120, bump=lambda u, a, q: 0.015 * noise.noise(q * 6))
	U = sk.where
	sk.lay(b, "shell_viol", violet, 34, 30, 0, U(1.0), caps=True)
	sk.lay("tail1", "shell_viol", violet, 12, 22, U(0.88), U(1.62), caps=True)
	sk.lay("tail2", "shell_viol", violet, 8, 18, U(1.48), 1.0, caps=True)
	kit.R.seed(3)
	scales(b, sk, U(-0.75), U(0.88), 5, [math.radians(a) for a in (22, 56, 90, 124, 158)], 0.42, 0.44, lambda q, u, a, n: mix(VI2, VI3, rnd(0, 1)), "shell_skin", 0.06, False, 0.5)
	for nm, y0, y1, k in (("tail1", 1.02, 1.56, 3), ("tail2", 1.62, 1.92, 2)):
		scales(nm, sk, U(y0), U(y1), k, [math.radians(a) for a in (30, 90, 150)], 0.27, 0.34 if nm == "tail1" else 0.24, lambda q, u, a, n: VI2, "shell_skin", 0.045, False, 0.35)
	for y, h in ((-0.82, 0.22), (-0.55, 0.26), (-0.22, 0.22)):
		for sx in (-1, 0, 1):
			q = sk.at(U(y), math.pi / 2 + sx * 0.62)[0]
			tusk(b, [q - V(0, 0, 0.04), q + V(-sx * -0.05, -0.02, h * 0.5), q + V(sx * 0.07, 0.10, h)], 0.065, "shell_viol", "shell_tip", 0.65, 5)
	for a, y0, w in ((1.25, -0.72, 0.075), (2.2, -0.35, 0.09), (0.75, 0.10, 0.09), (2.6, 0.45, 0.08)):
		gash(b, sk.at, [(U(y0), a), (U(y0 + 0.14), a + 0.16), (U(y0 + 0.28), a - 0.02), (U(y0 + 0.44), a + 0.14)], w, 0.055, forks=1, seed=int(a * 10))
	# face
	for sx in (-1, 1):
		e = V(sx * 0.155, -0.945, z + 0.10)
		sphere(b, "ink", 0.060, e, seg=10, rings=7)
		sphere(b, "eye", 0.040, e + V(sx * 0.006, -0.026, 0), seg=9, rings=7)
		dye(slab(b, "shell_skin", [e + V(-sx * 0.10, -0.04, -0.01), e + V(0, -0.05, 0.05), e + V(sx * 0.12, 0.02, 0.09)], (0, -1, 0.6), [0.03, 0.08, 0.03], 0.04, 0.0), VI2)
		for k in range(4):
			q = V(sx * (0.05 + 0.065 * k), -0.96 + 0.03 * k, z - 0.10)
			tusk(b, bez(q, q + V(sx * 0.03, -0.09, -0.10), q + V(-sx * 0.01, -0.05, -0.26 + 0.03 * k), 5), 0.034, "shell_viol", "shell_tip", 0.5, 5)
		pts = [V(sx * 0.13, -0.98, z + 0.03), V(sx * 0.36, -1.28, z + 0.24), V(sx * 0.80, -1.30, z + 0.30), V(sx * 1.18, -1.00, z + 0.50), V(sx * 1.24, -0.62, z + 0.80)]
		tube(b, "feeler_red", [V(*q) for q in curve([tuple(q) for q in pts], 16)], [0.036 - 0.0019 * i for i in range(17)], n=6)
	# claws: one like a door, one like a pair of scissors
	pincer("clawL", b, (-0.42, -0.55, z), (-0.98, -1.05, z - 0.12), -1, 1.42, 6, -8, ("shell_viol", "shell_viol2"), None, 5, 10, 11, "vein_dim", "shell_viol2")
	pincer("clawR", b, (0.42, -0.55, z), (0.92, -1.02, z - 0.05), 1, 0.78, -4, -4, ("shell_viol", "shell_viol2"), None, 5, 8, 9, None, "shell_viol2")
	barn_patch("clawL", Dome((-1.05, -1.45, z - 0.05), (0.50, 0.60, 0.38)), (-0.8, 0.2, 0.8), 9, 0.085, 0.4)
	coral_fan("clawL", (-1.42, -1.20, z + 0.12), (-0.5, 0, 1), 0.36, "coral_red", 5)
	barn_patch("clawR", Dome((0.95, -1.25, z), (0.26, 0.32, 0.20)), (0.3, 0.2, 1), 5, 0.06, 0.4)
	legs = []
	for sx in (-1, 1):
		for k, (y, ang, R_) in enumerate(((-0.28, -26, 1.00), (0.08, -4, 1.10), (0.42, 20, 1.08), (0.74, 44, 0.95))):
			nm = "leg%d%s" % (k, "L" if sx < 0 else "R")
			o = leg(nm, b, (sx * 0.42, y, z - 0.12), sx, ang, R_, 0.098, 0.34, ("shell_viol", "shell_viol2"))
			legs.append((nm, sx, o))
	# the tail fan
	for k in range(5):
		a = math.radians(-58 + 29 * k)
		o = V(math.sin(a), math.cos(a), 0.10)
		blade("tail2", V(0, 1.90, z + 0.06) + o * 0.05, o, 0.56, 0.34, (0, -0.1, 1), VI3, "shell_skin", 0.08, 6, 0.04, tipcol=(0.42, 0.17, 0.22))
	# what grew on it
	part("tree", b, (0, 0.20, z + 0.50))
	t = "tree"
	kit.R.seed(9)
	trunk(t, [(0.0, 0.15, z + 0.42, 0.17), (0.04, 0.16, z + 0.80, 0.13), (0.0, 0.18, z + 1.10, 0.10)], 1.5, 4, 0.14, nv=11, moss=0.6)
	for rows in (((0.0, 0.17, z + 0.85, 0.11), (-0.40, 0.10, z + 1.15, 0.085), (-0.82, -0.02, z + 1.22, 0.06), (-1.10, -0.10, z + 1.32, 0.03)), ((0.02, 0.17, z + 0.95, 0.10), (0.45, 0.10, z + 1.12, 0.08), (0.85, -0.02, z + 1.10, 0.055), (1.12, -0.06, z + 1.18, 0.03)),
			((0.0, 0.18, z + 1.05, 0.09), (-0.15, 0.30, z + 1.45, 0.06), (-0.42, 0.35, z + 1.68, 0.03)), ((0.0, 0.18, z + 1.05, 0.08), (0.25, 0.32, z + 1.45, 0.055), (0.55, 0.36, z + 1.62, 0.03)), ((0.02, 0.10, z + 0.75, 0.08), (0.45, -0.30, z + 0.85, 0.06), (0.80, -0.48, z + 0.86, 0.03))):
		trunk(t, [tuple(q) for q in rows], 1.4, 4, 0.12, nv=8, moss=0.5)
		e = V(*rows[-1][:3])
		for c in (e, V(*rows[-2][:3]) + V(0, 0, 0.08)):
			leaves(t, tuple(c + V(0, 0, 0.04)), 0.20, 0.17, 0.09, 14, 0.15, [(0.19, 0.27, 0.045), (0.27, 0.35, 0.06)], "flesh_skin", 0.3, 1)
			for m in range(3):
				q = c + V(rnd(-0.13, 0.13), rnd(-0.13, 0.05), 0.12)
				for w in range(5):
					sphere(t, "blossom", 1.0, q + V(math.cos(w * 1.257) * 0.038, math.sin(w * 1.257) * 0.038, 0), scale=(0.032, 0.032, 0.011), seg=6, rings=4)
	jars = []
	for k, (q, s) in enumerate((((-0.98, -0.12, z + 1.24), 1.10), ((-0.38, 0.10, z + 1.55), 0.85), ((0.88, -0.05, z + 1.08), 0.95), ((0.78, -0.50, z + 0.84), 0.95))):
		nm = "jar%d" % k
		part(nm, t, q)
		ship_bottle(nm, q, s)
		jars.append(nm)
	for q in ((-0.38, 0.35, z + 0.52), (0.35, -0.12, z + 0.53)):
		coral_fan(b, q, (0.1, -0.1, 1), 0.30, "coral_red", 5)
		barn_patch(b, Dome(V(*q) - V(0, 0, 0.12), (0.25, 0.25, 0.12)), (0.3, -0.2, 1), 5, 0.06, 0.5)
	build_objects()
	sp = crab_walk_spec(legs, [("clawL", -1), ("clawR", 1)], bob=0.045, step=14, lift=16)
	for nm_, fr, k in (("walk", 24, 1.0), ("idle", 44, 0.6)):
		d = sp[nm_][1]
		d["tail1"] = lambda ph, k=k: (None, (S(ph * 2, 5 * k), 0, S(ph, 7 * k)), None)
		d["tail2"] = lambda ph, k=k: (None, (S(ph * 2, 9 * k, -0.1), 0, S(ph, 10 * k, -0.1)), None)
		d["tree"] = lambda ph, k=k: (None, (S(ph * 2, 2 * k), S(ph, 3 * k), 0), None)
		for i, j in enumerate(jars):
			d[j] = lambda ph, i=i, k=k: (None, (S(ph * 2, 10 * k, i * 0.2), S(ph * 2, 9 * k, i * 0.3), 0), None)
		sp[nm_] = (fr, d)
	anims(sp, n=14)
	export("treelobster", ao_dist=0.35)


# ------------------------------------------------------------------ the clockwork kingfisher
def kingfisher():
	reset(1040)
	part("root")
	z = 1.2
	b = "body"
	part(b, "root", (0, 0, z))
	part("key", b, (0, 0.06, z + 0.27))
	G1, G2, N1 = (0.030, 0.200, 0.160), (0.075, 0.360, 0.280), (0.035, 0.060, 0.170)
	kit.R.seed(5)
	bk = Skin([(0, 0.42, z + 0.02, 0.05, 0.05, 0.05), (0, 0.24, z, 0.17, 0.17, 0.18), (0, 0.0, z - 0.01, 0.25, 0.25, 0.27), (0, -0.24, z + 0.01, 0.22, 0.23, 0.22), (0, -0.44, z + 0.03, 0.17, 0.17, 0.15), (0, -0.60, z - 0.02, 0.08, 0.09, 0.07)], fine=50)
	bk.lay(b, "tile_skin", lambda q, u, a, n: mix((0.42, 0.215, 0.085), (0.58, 0.325, 0.145), 0.5 + fbm(q, 5)), 18, 20, caps=True)
	for i in range(7):
		for j in range(8):
			a = -0.05 + (math.pi + 0.1) * (j + 0.5 * (i % 2)) / 7.5
			q, n = bk.at(0.08 + 0.135 * i, a, 0.012)
			d = (V(0, 1, 0) - n * n.y).normalized() + n * 0.16
			blade(b, q - d * 0.04, d, rnd(0.17, 0.25), rnd(0.11, 0.15), n, mix(G1, G2, rnd(0, 1)), "ice_dark", 0.05, 3, 0.2, False, rib=1.9)
	gash(b, bk.at, [(0.45, 4.2), (0.55, 4.5), (0.66, 4.25), (0.75, 4.6)], 0.030, 0.006, forks=2, seed=2)
	for y in (-0.10, 0.20):
		pts = [bk.at(bk.where(-1) if False else (0.42 - y) / 1.02, k * math.tau / 18, 0.045) for k in range(19)]
		slab(b, "brass_dull", [q for q, _ in pts], [n for _, n in pts], 0.055, 0.02, 0.0, 1.1)
	lathe(b, "brass_dull", [(0.10, 0.0), (0.11, 0.03), (0.05, 0.05)], (0, 0.06, z + 0.255), n=14, smooth=False)
	tube("key", "brass_dull", [(0, 0.06, z + 0.27), (0, 0.06, z + 0.44)], 0.030, n=8, tint=1.1)
	for sx in (-1, 1):
		torus("key", "brass_dull", 0.075, 0.026, (sx * 0.085, 0.06, z + 0.50), rot=(90, 0, 0), seg=16, segr=6, tint=1.15)
	# beak
	bp = [V(0, -0.52, z + 0.0), V(0, -0.72, z - 0.05), V(0, -1.22, z - 0.20)]
	tube(b, "ice_teal2", bp, [0.085, 0.060, 0.003], n=7, smooth=False)
	band(b, bp[1], bp[2] - bp[0], 0.066, "brass_dull", 0.05)
	band(b, bp[0], bp[2] - bp[0], 0.094, "brass_dull", 0.06)
	for sx in (-1, 1):
		e = V(sx * 0.115, -0.50, z + 0.085)
		sphere(b, "ink", 0.045, e, seg=9, rings=7)
		sphere(b, "eye", 0.030, e + V(sx * 0.018, -0.014, 0), seg=8, rings=6)
		h = V(sx * 0.11, 0.02, z - 0.22)
		ft = h + V(sx * 0.03, -0.08, -0.22)
		for k in range(2):
			tube(b, "brass_dull", [h + V(0.012 * k, 0, 0), h.lerp(ft, 0.5) + V(0.02 - 0.03 * k, 0.02, 0), ft], 0.016, n=5)
		for a in (-0.6, 0.0, 0.6, math.pi):
			o = V(math.sin(a), -math.cos(a), 0)
			tusk(b, bez(ft, ft + o * 0.12, ft + o * 0.13 - V(0, 0, 0.10), 4), 0.020, "brass_dull", "brass", 0.5, 5)
		nm = "wing_L" if sx < 0 else "wing_R"
		r0 = V(sx * 0.17, -0.12, z + 0.12)
		part(nm, b, r0)
		tip = r0 + V(sx * 0.62, -0.06, 0.10)
		tube(nm, "brass_dull", [r0, r0.lerp(tip, 0.5) + V(0, -0.03, 0.04), tip], [0.030, 0.022, 0.014], n=6)
		for lay_, (n_, L0, L1, w, col, dz) in enumerate(((9, 0.42, 0.72, 0.15, N1, 0.0), (9, 0.32, 0.46, 0.14, G1, 0.025), (7, 0.20, 0.26, 0.13, G2, 0.05))):
			for k in range(n_):
				t = k / (n_ - 1)
				a = 0.12 + 1.25 * t ** 1.3
				q = r0.lerp(tip, min(1.0, t * 1.1)) + V(0, 0.02, dz)
				blade(nm, q, V(sx * math.sin(a), math.cos(a), 0.05), L0 + (L1 - L0) * t, w, (0, 0, 1), tuple(x * rnd(0.8, 1.3) for x in col), "ice_dark", 0.03, 4, 0.18, lay_ == 0, rib=1.8)
		for t in (0.30, 0.72):
			c = r0.lerp(tip, t) + V(0, 0.13, 0.05)
			torus(nm, "brass_dull", 0.13, 0.013, c, rot=(8, 0, 0), seg=18, segr=5, tint=1.1)
		gash(nm, lambda u, v, l=0.0: (r0.lerp(tip, u) + V(0, v, 0.085 + l), V(0, 0, 1)), [(0.35, 0.02), (0.50, 0.14), (0.66, 0.24), (0.85, 0.36)], 0.032, 0.01, forks=1, seed=5 + sx)
	for k in range(5):
		a = -0.42 + 0.21 * k
		blade(b, (0, 0.34, z + 0.04), V(math.sin(a), math.cos(a), 0.05), 0.42, 0.13, (0, 0, 1), mix(N1, G1, k % 2), "ice_dark", 0.03, 4, 0.18, True, rib=1.7)
	build_objects()
	def fly(k, sp=1):
		w = lambda ph: S(ph * sp, 42 * k)
		return {b: lambda ph: ((0, 0, S(ph * sp, -0.05, 0.05)), (S(ph, 4), S(ph, 4, 0.2), 0), None), "key": lambda ph: (None, (0, 0, 360 * ph), None), "wing_L": lambda ph: (None, (0, w(ph), 0), None), "wing_R": lambda ph: (None, (0, -w(ph), 0), None)}
	dive = {b: lambda ph: ((0, 0, 0), (48, 0, 0), None), "key": lambda ph: (None, (0, 0, -720 * ph), None), "wing_L": lambda ph: (None, (0, -12, 62), None), "wing_R": lambda ph: (None, (0, 12, -62), None)}
	anims({"fly": (22, fly(1.0, 3)), "walk": (22, fly(1.0, 3)), "idle": (26, fly(0.8, 3)), "dive": (16, dive)}, n=18)
	export("kingfisher", ao_dist=0.2)


# ------------------------------------------------------------------ the crab with a seal pressed into it
def waxseal():
	reset(1050)
	part("root")
	b = "body"
	z = 0.44
	part(b, "root", (0, 0, z))
	part("stamp", b, (0, 0.05, z + 0.32))
	N = 44
	kit.R.seed(6)
	def rim(a):
		front = max(0.0, -math.sin(a))
		sp = abs(math.sin(a * 5.5 + 0.4)) ** 3
		return (0.98 + 0.13 * sp) * (1.0 - 0.10 * front)
	prof = ((1.0, -0.02), (1.02, 0.03), (0.86, 0.16), (0.66, 0.27), (0.45, 0.345), (0.22, 0.375), (0.0, 0.38))
	at = lambda a, i: V(math.cos(a) * rim(a) * 0.98 * prof[i][0], 0.02 + math.sin(a) * rim(a) * 0.80 * prof[i][0], z + prof[i][1] + 0.022 * abs(math.sin(a * 5.5 + 0.4)) * (i in (2, 3)))
	g = [[at(j * math.tau / N, i) for j in range(N)] for i in range(6)]
	sh = [[rnd(0.78, 1.2) for _ in range(N // 2 + 1)] for _ in range(6)]
	lay(b, "shell_skin", g, wrap=True, caps=True, smooth=False, out=lambda q: q - V(0, 0, z - 0.3), crisp=lambda i, j: tuple(x * sh[i][j // 2] for x in (mix(VI2, VI3, 0.8) if i == 0 else mix(VI2, VI3, 0.15 * i))))
	lay(b, "shell_skin", [[at(j * math.tau / N, 0) for j in range(N)], [V(math.cos(j * math.tau / N) * 0.55, math.sin(j * math.tau / N) * 0.45, z - 0.18) for j in range(N)]], wrap=True, caps=False, out=lambda q: V(q.x, q.y, -2), crisp=lambda i, j: VI)
	surf = lambda u, a, l=0.0: (lambda i, f: (at(a, i).lerp(at(a, i + 1), f) + V(math.cos(a) * 0.4, math.sin(a) * 0.4, 1).normalized() * l, V(math.cos(a) * 0.4, math.sin(a) * 0.4, 1).normalized()))(min(5, int(u * 6)), u * 6 - min(5, int(u * 6)))
	for a in (0.35, 2.75, 4.05, 5.45, 1.6):
		gash(b, surf, [(0.22, a), (0.34, a + 0.10), (0.46, a - 0.03), (0.60, a + 0.08)], 0.060, 0.010, forks=1, seed=int(a * 10))
	# the face under the front edge
	sphere(b, "ink", 1.0, (0, -0.60, z - 0.08), scale=(0.40, 0.22, 0.15), seg=14, rings=8)
	for sx in (-1, 1):
		e = V(sx * 0.19, -0.80, z + 0.02)
		sphere(b, "eye", 0.034, e, seg=9, rings=7)
		dye(slab(b, "shell_skin", [e + V(-sx * 0.12, -0.02, 0.0), e + V(0, -0.03, 0.045), e + V(sx * 0.14, 0.04, 0.075)], (0, -1, 0.5), [0.03, 0.06, 0.03], 0.04, 0.0), VI2)
		for k in range(4):
			q = V(sx * (0.035 + 0.075 * k), -0.80 + 0.02 * k, z - 0.05)
			tusk(b, [q, q + V(0, -0.01, -0.05), q + V(0, 0.0, -0.10)], 0.024, "ivory", "ivory", 0.5, 5)
		q = V(sx * 0.30, -0.70, z - 0.12)
		tusk(b, bez(q, q + V(sx * 0.06, -0.20, -0.02), q + V(-sx * 0.10, -0.30, -0.16), 6), 0.075, "shell_viol", "shell_tip", 0.5, 6)
	# wax, and what was pressed into it
	c = V(0, 0.05, z)
	ring = []
	for j in range(40):
		a = j * math.tau / 40
		r = 0.47 + 0.055 * math.sin(a * 5) + 0.04 * math.sin(a * 8 + 1)
		ring.append((a, r))
	gw = [[c + V(math.cos(a) * r * k, math.sin(a) * r * k * 0.88, h) for a, r in ring] for k, h in ((1.04, 0.26), (1.03, 0.335), (0.90, 0.40), (0.55, 0.43))]
	lay(b, "wax", gw, wrap=True, caps=True, out=lambda q: q - V(0, 0.05, z - 0.2))
	for a, L in ((-1.2, 0.34), (-1.75, 0.46), (-0.55, 0.36), (-2.5, 0.34), (0.3, 0.25), (3.3, 0.25), (-2.05, 0.26)):
		q0 = c + V(math.cos(a) * 0.46, math.sin(a) * 0.41, 0.345)
		pts = [q0]
		for k in range(1, 5):
			t = k / 4
			r = 0.46 + L * t
			q = V(math.cos(a) * r, 0.05 + math.sin(a) * r * 0.88, z + 0.345 - 0.50 * (r - 0.46) ** 1.15)
			pts.append(q)
		slab(b, "wax", [q - V(0, 0, 0.02) for q in pts], [V(math.cos(a) * 0.5, math.sin(a) * 0.5, 1)] * 5, [0.24, 0.15, 0.115, 0.125, 0.08], 0.05, 0.0)
		sphere(b, "wax", 1.0, pts[-1], scale=(0.075, 0.075, 0.045), seg=10, rings=6)
	lathe("stamp", "brass_dull", [(0.36, 0.36), (0.375, 0.38), (0.375, 0.48), (0.34, 0.51), (0.24, 0.52), (0.22, 0.54), (0.20, 0.56), (0.21, 0.62), (0.17, 0.65), (0.19, 0.70), (0.15, 0.73)], c, n=22, smooth=False, tint=1.1)
	for k in range(8):
		sphere("stamp", "brass", 0.024, c + around(0.30, k * math.pi / 4, 0.515), seg=7, rings=5)
	lathe("stamp", "wood_polish", [(0.135, 0.72), (0.145, 0.76), (0.135, 0.84), (0.165, 0.94), (0.235, 1.08), (0.255, 1.20), (0.225, 1.31), (0.14, 1.385), (0.0, 1.41)], c, n=20)
	# legs and a barbed tail
	legs = []
	for sx in (-1, 1):
		for k, (y, ang, R_) in enumerate(((-0.38, -42, 0.88), (-0.12, -16, 0.98), (0.16, 8, 0.98), (0.40, 32, 0.90))):
			nm = "leg%d%s" % (k, "L" if sx < 0 else "R")
			o = leg(nm, b, (sx * 0.52, y, z - 0.08), sx, ang, R_ * 0.78, 0.070, 0.16, ("shell_viol", "shell_viol2"), None, False)
			legs.append((nm, sx, o))
	tl = curve([(0, 0.72, z + 0.10, 0.16), (0.02, 1.05, z + 0.20, 0.125), (0.05, 1.36, z + 0.42, 0.10), (0.06, 1.55, z + 0.78, 0.075), (0.02, 1.52, z + 1.14, 0.055), (-0.08, 1.34, z + 1.38, 0.040)], 30)
	names = []
	par = b
	for s_ in range(3):
		nm = "tail%d" % s_
		i0, i1 = s_ * 10, min(30, (s_ + 1) * 10 + 1)
		part(nm, par, V(*tl[i0][:3]))
		par = nm
		names.append(nm)
		for i in range(i0, i1, 2):
			q0, q1 = V(*tl[i][:3]), V(*tl[min(30, i + 3)][:3])
			r = tl[i][3]
			cuff(nm, "shell_viol2" if (i // 2) % 2 else "shell_viol", q0, q1, r * 0.92, r * 1.12, 8)
			d = (q1 - q0).normalized()
			up = V(1, 0, 0).cross(d) * -1
			tusk(nm, [q1 - up * 0.0 + up * r * 0.8, q1 + up * r * 1.7 - d * 0.02, q1 + up * r * 2.4 + d * 0.05], 0.028, "shell_viol", "shell_tip", 0.5, 4)
	e = V(*tl[30][:3])
	for sx in (-1, 1):
		f = Fin([e, e + V(sx * 0.14, -0.20, 0.12), e + V(sx * 0.42, -0.50, 0.05)], [e + V(0, -0.10, -0.03), e + V(sx * 0.08, -0.30, -0.02), e + V(sx * 0.38, -0.52, 0.03)], 0.04, up=(0, 0, 1), ragged=0.35, seed=sx + 3)
		f.lay("tail2", "shell_skin", lambda q, u, v, s: mix((0.20, 0.030, 0.13), (0.34, 0.07, 0.20), v), 14, 8)
	build_objects()
	sp = crab_walk_spec(legs, [], bob=0.035, step=16, lift=18)
	for nm_, fr, k in (("walk", 18, 1.0), ("idle", 40, 0.6)):
		d = sp[nm_][1]
		for i, nt in enumerate(names):
			d[nt] = lambda ph, i=i, k=k: (None, (S(ph, 6 * k, i * 0.12), 0, S(ph, 10 * k, 0.2 + i * 0.12)), None)
		sp[nm_] = (fr, d)
	ss = lambda x: max(0.0, min(1.0, x)) ** 2 * (3 - 2 * max(0.0, min(1.0, x)))
	press = {b: lambda ph: ((0, 0, 0.30 * ss(ph * 2.4) * (1 - ss(ph * 4 - 1.9)) - 0.12 * ss(ph * 4 - 1.9) * (1 - ss(ph * 3 - 2))), (0, 0, 0), None), "stamp": lambda ph: ((0, 0, 0.18 * ss(ph * 2.4) * (1 - ss(ph * 5 - 2.3))), (0, 0, 40 * ss(ph * 2)), None)}
	sp["press"] = (24, press)
	anims(sp, n=14)
	export("waxseal", ao_dist=0.25)


# ------------------------------------------------------------------ the digger
def drillmole():
	reset(1060)
	part("root")
	b = "body"
	z = 0.62
	part(b, "root", (0, 0, z))
	kit.R.seed(4)
	HB = lambda q, u, a, n: mix(mix((0.070, 0.070, 0.135), (0.130, 0.120, 0.215), 0.5 + fbm(q, 2.4) * 1.2), (0.44, 0.38, 0.36), step(-0.05, -0.55, math.sin(a) + 0.25 * fbm(q, 3)))
	sk = Skin([(0, -0.82, z - 0.02, 0.28, 0.24, 0.26), (0, -0.66, z, 0.46, 0.38, 0.40), (0, -0.30, z + 0.02, 0.58, 0.50, 0.50), (0, 0.15, z + 0.02, 0.60, 0.54, 0.50), (0, 0.60, z, 0.48, 0.44, 0.40), (0, 0.98, z - 0.06, 0.28, 0.28, 0.26), (0, 1.25, z - 0.14, 0.09, 0.10, 0.09)], fine=90, bump=lambda u, a, q: 0.016 * noise.noise(q * 5) + 0.012 * math.sin(q.y * 26) * step(0.4, -0.2, math.sin(a)))
	sk.lay(b, "shell_skin", HB, 34, 34, caps=True)
	U = sk.where
	dapple(b, "shell_skin", sk.at, scatter(sk.at, 90, 0.016, 0.046, 0.18, 0.95, keep=lambda q, u, a: math.sin(a) > -0.1), (0.36, 0.30, 0.30), 0.004, 7)
	for a, y0 in ((0.55, -0.15), (2.4, 0.0), (1.2, 0.55), (0.15, 0.30), (2.95, 0.40)):
		gash(b, sk.at, [(U(y0), a), (U(y0 + 0.14), a + 0.14), (U(y0 + 0.28), a - 0.04), (U(y0 + 0.42), a + 0.12)], 0.085, 0.008, forks=2, seed=int(a * 10))
	# helmet with a broken lamp
	hc = V(0, -0.34, z + 0.42)
	rcol = lambda q: mix(mix((0.30, 0.165, 0.070), (0.44, 0.270, 0.120), 0.5 + fbm(q, 4) * 1.3), (0.130, 0.230, 0.205), step(0.12, 0.38, fbm(q, 3, 4)) * 0.7)
	gh = [[hc + V(math.cos(j * math.tau / 26) * 0.38 * math.cos(e), math.sin(j * math.tau / 26) * 0.36 * math.cos(e), 0.30 * math.sin(e)) for j in range(26)] for e in (0.0, 0.3, 0.62, 0.95, 1.25, 1.52)]
	hole = {(2, 3), (2, 4), (3, 4), (1, 15), (2, 15), (3, 20)}
	lay(b, "hull_copper", gh, [[rcol(q) for q in r_] for r_ in gh], wrap=True, caps=True, out=lambda q: q - hc, crisp=lambda i, j: (0.03, 0.025, 0.03) if (i, j) in hole else None)
	brm = [[hc + V(math.cos(j * math.tau / 26) * r * 1.05, math.sin(j * math.tau / 26) * r - 0.02, h - 0.05 * max(0, -math.sin(j * math.tau / 26)) * (r > 0.45)) for j in range(26)] for r, h in ((0.36, 0.02), (0.50, -0.02), (0.505, -0.045), (0.36, -0.03))]
	lay(b, "hull_copper", brm, [[rcol(q) for q in r_] for r_ in brm], wrap=True, out=lambda q: V(0, 0, q.z - hc.z + 0.012))
	for a in (90, 30, 150):
		o = V(math.cos(math.radians(a)), 0, 0)
		slab(b, "rust", [hc + V(o.x * 0.385 * math.cos(e), -0.36 * math.cos(e) * (1 if a == 90 else 0.6), 0.312 * math.sin(e)) for e in (0.1, 0.5, 0.9, 1.3, 1.57)], [V(o.x, -0.5, 0.8)] * 5, 0.065, 0.02, 0.0, 1.1)
	lp = hc + V(0, -0.38, 0.115)
	cyl(b, "rust", 0.135, 0.12, lp + V(0, 0.06, 0), n=18, rot=(100, 0, 0), bevel=0.012)
	cyl(b, "coal", 0.105, 0.02, lp + V(0, -0.055, 0.010), n=16, rot=(100, 0, 0))
	for k in range(6):
		a = k * 1.05
		sheet_ = [lp + V(math.cos(w) * 0.10, -0.070, math.sin(w) * 0.10 + 0.008) for w in (a, a + 0.55)] + [lp + V(math.cos(a + 0.3) * rnd(0.02, 0.06), -0.070, math.sin(a + 0.3) * rnd(0.02, 0.06) + 0.008)]
		bm = bmesh.new()
		bm.faces.new([bm.verts.new(q) for q in sheet_])
		bm.faces.ensure_lookup_table()
		bm.faces[0].normal_update()
		if bm.faces[0].normal.y > 0:
			bm.faces[0].normal_flip()
		kit._put(b, bm, "glass_dead", (0, 0, 0), (0, 0, 0), 1.6, False)
	# face
	for sx in (-1, 1):
		e = V(sx * 0.27, -0.72, z + 0.18)
		sphere(b, "ink", 0.105, e + V(0, 0.02, 0), seg=11, rings=8)
		sphere(b, "eye", 0.070, e + V(sx * 0.012, -0.040, 0), seg=11, rings=8)
		dye(slab(b, "shell_skin", [e + V(-sx * 0.12, -0.07, 0.015), e + V(0, -0.075, 0.085), e + V(sx * 0.13, 0.0, 0.12)], (0, -1, 0.6), [0.05, 0.10, 0.05], 0.05, 0.0), (0.16, 0.14, 0.24))
		m = V(sx * 0.27, -0.745, z - 0.12)
		sphere(b, "ink", 1.0, m, scale=(0.13, 0.05, 0.085), rot=(0, sx * 24, sx * 24), seg=11, rings=7)
		for k in range(4):
			q = m + V(sx * (-0.08 + 0.055 * k), -0.035 + 0.02 * k, -0.055 + 0.02 * k)
			tusk(b, [q, q + V(0, -0.01, 0.045), q + V(0, 0, 0.085 if k % 2 else 0.055)], 0.020, "ivory", "ivory", 0.5, 5)
	part("drill", b, (0, -0.70, z + 0.02))
	dc = V(0, -0.70, z + 0.02)
	pr = []
	for k in range(6):
		r0 = 0.300 - 0.046 * k
		y = 0.160 * k
		pr += [(r0 * 1.12, y), (r0 * 1.16, y + 0.035), (r0 * 0.84, y + 0.055), (r0 * 0.80, y + 0.13)]
	pr += [(0.050, 0.99), (0.0, 1.24)]
	gd = [[dc + V(math.cos(j * math.tau / 18) * r, -y - 0.045 * ((j / 18) if i < len(pr) - 2 else 0.5), math.sin(j * math.tau / 18) * r) for j in range(18)] for i, (r, y) in enumerate(pr)]
	lay("drill", "hull_skin", gd, [[mix((0.30, 0.13, 0.055), (0.46, 0.235, 0.105), 0.5 + fbm(q, 5) * 1.2 + (0.4 if i % 4 < 2 else -0.2)) for q in r_] for i, r_ in enumerate(gd)], wrap=True, caps=True, smooth=False, out=lambda q: V(q.x, -0.02, q.z - dc.z))
	# arms ending in buckets
	for sx in (-1, 1):
		nm = "armL" if sx < 0 else "armR"
		sh = V(sx * 0.46, -0.30, z + 0.02)
		part(nm, b, sh)
		el, wr = sh + V(sx * 0.30, -0.16, -0.06), sh + V(sx * 0.42, -0.46, -0.22)
		am = Skin([(*(sh - V(sx * 0.1, 0, 0)), 0.23, 0.23, 0.23), (*el, 0.20, 0.20, 0.20), (*wr, 0.145, 0.145, 0.145)], up=(0, 0, 1), fine=30, bump=lambda u, a, q: 0.012 * math.sin(u * 40))
		am.lay(nm, "shell_skin", lambda q, u, a, n: mix((0.080, 0.078, 0.150), (0.140, 0.130, 0.230), 0.5 + fbm(q, 3)), 14, 14, caps=True)
		gash(nm, am.at, [(0.25, 1.4), (0.42, 1.7), (0.58, 1.4), (0.74, 1.7)], 0.07, 0.006, forks=1, seed=7)
		barn_patch(nm, Dome(el, (0.21, 0.21, 0.21)), (sx * 0.4, 0.2, 1), 4, 0.075, 0.5)
		d = (wr - el).normalized()
		cyl(nm, "rust", 0.19, 0.14, wr - d * 0.05, n=14, rot=rot_to(d), bevel=0.015)
		for k in range(7):
			a = k * 0.9
			s_ = d.orthogonal().normalized()
			sphere(nm, "rust", 0.022, wr + d * 0.02 + (s_ * math.cos(a) + d.cross(s_) * math.sin(a)) * 0.195, seg=6, rings=4, tint=1.4)
		c = wr + V(sx * 0.02, -0.12, -0.04)
		def bucket(u, v, c=c, sx=sx):
			x = (u - 0.5) * (0.42 + 0.14 * v)
			dip = 0.10 * (1 - (2 * u - 1) ** 2)
			return c + V(x, -0.36 * v, 0.10 - 0.28 * v ** 0.8 - dip * (0.4 + 0.6 * math.sin(math.pi * v)))
		for off, sg in ((0.0, 1), (-0.035, -1)):
			g = [[bucket(i / 8, j / 6) + V(0, 0, off) for i in range(9)] for j in range(7)]
			lay(nm, "hull_skin", g, [[rcol(q) for q in r_] for r_ in g], smooth=False, out=lambda q, sg=sg: V(0, -0.3 * sg, sg))
		for u in (0.0, 1.0):
			slab(nm, "rust", [bucket(u, t) + V(0, 0, 0.04) for t in (0, 0.35, 0.7, 1.0)], V(1 if u else -1, 0, 0), [0.17, 0.15, 0.11, 0.05], 0.03, 0.0, 1.0)
		for k in range(4):
			q = bucket(0.10 + 0.265 * k, 1.0)
			slab(nm, "rust", [q + V(0, 0.05, 0.015), q + V(0, -0.08, -0.03), q + V(0, -0.17, -0.065)], (0, -0.35, 1), [0.095, 0.085, 0.04], 0.035, 0.0, 1.2)
		lg = "legL" if sx < 0 else "legR"
		q = V(sx * 0.36, 0.55, z - 0.30)
		part(lg, b, q)
		dye(tube(lg, "shell_skin", [q + V(0, 0, 0.12), q + V(sx * 0.10, -0.02, -0.08), q + V(sx * 0.12, -0.06, -0.26)], [0.17, 0.13, 0.09], n=9), (0.12, 0.11, 0.20))
		for a in (-0.6, 0, 0.6):
			o = V(math.sin(a), -math.cos(a), 0)
			w = V(q.x + sx * 0.12, q.y - 0.08, 0.05)
			tusk(lg, [w, w + o * 0.10, w + o * 0.17 - V(0, 0, 0.04)], 0.038, "shell_tip", "ivory", 0.5, 5)
		pts = [sk.at(U(y), a if sx > 0 else math.pi - a, 0.02) for y, a in ((-0.52, 1.0), (-0.45, 0.45), (-0.42, -0.05), (-0.45, -0.5))]
		slab(b, "leather", [q for q, _ in pts], [n for _, n in pts], 0.075, 0.022, 0.0, 0.8)
	f = Fin([(0, 0.20, z + 0.50), (0, 0.42, z + 0.80), (0, 0.80, z + 0.98)], [(0, 0.80, z + 0.36), (0, 0.92, z + 0.55), (0, 1.02, z + 0.80)], 0.05, up=(1, 0, 0), ragged=0.25, seed=2.0)
	f.lay(b, "shell_skin", lambda q, u, v, s: mix((0.20, 0.09, 0.115), (0.34, 0.17, 0.15), 0.5 + 0.5 * math.sin(v * 24)), 12, 12)
	barn_patch(b, Dome((-0.22, -0.40, z + 0.60), (0.2, 0.2, 0.08)), (-0.4, 0, 1), 4, 0.08, 0.5)
	barn_patch(b, Dome((0.30, 0.20, z + 0.36), (0.22, 0.22, 0.14)), (0.6, 0, 1), 4, 0.08, 0.5)
	build_objects()
	def go(k, dig=0.0):
		return {b: lambda ph: ((0, 0, 0.05 * k * abs(S(ph))), (S(ph * 2, 2 * k) + 12 * dig, S(ph, 4 * k), S(ph, 5 * k)), None), "drill": lambda ph: (None, (0, 720 * ph if k > 0.7 else 360 * ph, 0), None),
			"armL": lambda ph: (None, (S(ph, 24 * k + 26 * dig), 0, S(ph, 14 * k, 0.25)), None), "armR": lambda ph: (None, (S(ph, 24 * k + 26 * dig, 0.5), 0, S(ph, 14 * k, 0.75)), None), "legL": lambda ph: (None, (S(ph, 20 * k, 0.5), 0, 0), None), "legR": lambda ph: (None, (S(ph, 20 * k), 0, 0), None)}
	anims({"walk": (26, go(1.0)), "idle": (52, go(0.4)), "dig": (16, go(0.9, 1.0))}, n=16)
	export("drillmole", ao_dist=0.3)


# ------------------------------------------------------------------ the purse
def pursebeast():
	reset(1070)
	part("root")
	b = "body"
	z = 0.62
	part(b, "root", (0, 0, z))
	kit.R.seed(8)
	OR, OR2, BR, BR2 = (0.330, 0.115, 0.060), (0.500, 0.200, 0.110), (0.170, 0.125, 0.060), (0.330, 0.250, 0.115)
	sk = Skin([(0, -0.74, z - 0.02, 0.34, 0.30, 0.34), (0, -0.60, z, 0.52, 0.42, 0.46), (0, -0.20, z + 0.02, 0.60, 0.48, 0.48), (0, 0.25, z + 0.02, 0.54, 0.45, 0.42), (0, 0.62, z + 0.02, 0.36, 0.32, 0.30), (0, 0.88, z + 0.08, 0.17, 0.16, 0.15), (0, 1.05, z + 0.20, 0.10, 0.10, 0.10)], boxy=0.85, fine=90)
	sk.lay(b, "shell_skin", lambda q, u, a, n: mix(OR, BR, 0.4), 26, 28, caps=True)
	U = sk.where
	def coin(q, n, d, r, col, sign=False):
		n = (n + d * 0.42).normalized()
		s = n.cross(d).normalized()
		u_ = s.cross(n)
		c = q + n * 0.028
		m = 11
		g = [[c + (s * math.cos(w) + u_ * math.sin(w)) * r * k + n * h for w in [i * math.tau / m for i in range(m)]] for k, h in ((1.0, -0.010), (1.0, 0.012), (0.86, 0.018), (0.80, 0.008))]
		rim = tuple(min(1, x * 1.5) for x in col)
		lay(b, "hull_skin" if col[0] < 0.36 else "shell_skin", g, [[rim] * m, [rim] * m, [rim] * m, [col] * m], wrap=True, caps=True, smooth=False, out=lambda w: n + (w - c) * 0.4)
		if sign:
			wave(b, tuple(c + n * 0.022), tuple(s), tuple(u_), r * 0.42, "brass_dull", r * 0.075)
	for i in range(9):
		y = -0.50 + 0.165 * i
		na = 13 if i < 6 else 9
		for j in range(na):
			a = -0.62 + (math.pi + 1.24) * (j + 0.5 * (i % 2)) / (na - 0.5)
			q, n = sk.at(U(y), a, 0.0)
			d = (V(0, 1, 0) - n * n.y).normalized()
			gold = (i * 3 + j * 5) % 7 < 3 or abs(math.sin(a)) < 0.25
			c = tuple(x * rnd(0.8, 1.2) for x in (mix(BR, BR2, rnd(0, 1)) if gold else mix(OR, OR2, rnd(0, 1))))
			coin(q, n, d, 0.128 * (1.0 - 0.045 * i), c, gold and (i + j) % 5 == 0 and i < 5)
	# the mouth
	for sx in (-1, 1):
		for x, zz in ((0.44, -0.02), (0.46, -0.16), (0.40, -0.30), (0.27, -0.38), (0.12, -0.41), (0.50, 0.10)):
			coin(V(sx * x, -0.80 + 0.35 * max(0, x - 0.30), z + zz), V(sx * x * 0.9, -1, -0.25).normalized(), V(sx * 0.2, 0, -1), 0.115, tuple(w * rnd(0.85, 1.2) for w in mix(BR, BR2, rnd(0.3, 1))), x > 0.42 and zz < 0)
	mc = V(0, -0.80, z - 0.04)
	sphere(b, "mouth_dark", 1.0, mc + V(0, 0.12, 0), scale=(0.36, 0.22, 0.26), seg=16, rings=10)
	gash(b, lambda u, a, l=0.0: (V((u - 0.5) * 0.5, -0.905 - l + 0.5 * (u - 0.5) ** 2, z - 0.03 + a), V(0, -1, 0)), [(0.2, 0.10), (0.4, 0.02), (0.6, 0.08), (0.8, -0.04)], 0.035, 0.006, forks=1, seed=3)
	lip = [mc + V(math.cos(math.radians(a)) * 0.385, 0.02 - 0.07 * abs(math.sin(math.radians(a))), math.sin(math.radians(a)) * 0.275) for a in range(0, 361, 15)]
	tube(b, "flesh_orange", lip, [0.055 if a % 180 < 90 else 0.060 for a in range(0, 361, 15)], n=7)
	for sx in (-1, 1):
		tusk(b, bez(mc + V(sx * 0.27, -0.05, 0.215), mc + V(sx * 0.315, -0.15, 0.02), mc + V(sx * 0.235, -0.13, -0.10), 6), 0.066, "ivory", "ivory", 0.5, 7)
		tusk(b, bez(mc + V(sx * 0.29, -0.05, -0.20), mc + V(sx * 0.335, -0.14, -0.02), mc + V(sx * 0.27, -0.12, 0.07), 6), 0.060, "ivory", "ivory", 0.5, 7)
		for x in (0.05, 0.14):
			tusk(b, [mc + V(sx * x, -0.05, 0.25), mc + V(sx * x, -0.075, 0.20), mc + V(sx * x, -0.07, 0.145)], 0.030, "ivory", "ivory", 0.5, 5)
			tusk(b, [mc + V(sx * x, -0.05, -0.26), mc + V(sx * x, -0.085, -0.21), mc + V(sx * x, -0.08, -0.16)], 0.030, "ivory", "ivory", 0.5, 5)
		# folds for a brow, and the eyes far back under the clasp
		for k in range(3):
			dye(tube(b, "shell_skin", [V(sx * 0.02, -0.88 + 0.03 * k, z + 0.28 + 0.055 * k), V(sx * 0.17, -0.87 + 0.03 * k, z + 0.265 + 0.055 * k), V(sx * 0.36, -0.74 + 0.03 * k, z + 0.23 + 0.05 * k)], [0.035, 0.055, 0.030], n=7), mix(OR, OR2, 0.3 * k))
		sphere(b, "eye", 0.036, V(sx * 0.22, -0.865, z + 0.325), seg=8, rings=6)
		tube(b, "flesh_orange", [V(sx * 0.02, -0.93, z + 0.24), V(sx * 0.10, -0.95, z + 0.235)], [0.045, 0.030], n=7)
	# the clasp
	cl = [V(math.cos(math.radians(a)) * 0.60, -0.58 - 0.17 * math.sin(math.radians(a)), z + 0.10 + math.sin(math.radians(a)) * 0.46) for a in range(-8, 189, 14)]
	for dy, w in ((0.0, 0.13), (0.12, 0.12)):
		slab(b, "brass_dull", [q + V(0, dy, -0.01 * dy) for q in cl], [q - V(0, -0.5, z + 0.05) for q in cl], w * 0.85, 0.075, 0.0, 1.05)
	for sx in (-1, 1):
		q = V(sx * 0.085, -0.68 + 0.05 * sx, z + 0.62)
		tube(b, "brass_dull", [q + V(sx * 0.03, 0, -0.08), q + V(-sx * 0.02, 0, 0.03), q + V(-sx * 0.045, 0, 0.10)], 0.042, n=8, tint=1.1)
		sphere(b, "brass", 0.115, q + V(-sx * 0.015, 0, 0.19), seg=14, rings=10)
		hb = V(sx * 0.615, -0.56, z + 0.06)
		cyl(b, "brass_dull", 0.055, 0.20, hb - V(0, 0.10, 0), n=10, rot=(-90, 0, 0))
		nm = "lamp_L" if sx < 0 else "lamp_R"
		part(nm, b, hb)
		chain(nm, [hb, hb + V(sx * 0.07, -0.05, -0.16)], 0.045, 0.014, "brass_dull")
		rusty(nm, hb + V(sx * 0.07, -0.05, -0.15), 1.35)
	# frog's legs
	legs = []
	for k, (sx, y, s_) in enumerate(((-1, -0.46, 1.25), (1, -0.46, 1.25), (-1, 0.42, 1.1), (1, 0.42, 1.1))):
		nm = "leg%d" % k
		h = V(sx * 0.46, y, z - 0.10)
		part(nm, b, h)
		el, ft = h + V(sx * 0.30, -0.10, 0.03), h + V(sx * 0.40, -0.30, -0.40)
		gl_ = lambda q, u, a, n: mix((0.115, 0.095, 0.055), (0.235, 0.185, 0.090), 0.5 + fbm(q, 4) * 1.3)
		Skin([(*(h - V(sx * 0.08, 0, 0)), 0.17 * s_, 0.17 * s_, 0.17 * s_), (*el, 0.155 * s_, 0.155 * s_, 0.155 * s_), (*(el.lerp(ft, 0.55)), 0.105, 0.105, 0.105), (*ft, 0.085, 0.085, 0.085)], up=(0, 0.4, 1), fine=30).lay(nm, "shell_skin", gl_, 13, 12, caps=True)
		for m in range(3):
			q = el + V(sx * 0.06, -0.06 + 0.07 * m, 0.10 - 0.03 * m)
			dye(slab(nm, "shell_skin", [q - V(0, 0.09, -0.02), q, q + V(0, 0.10, -0.04)], (sx * 0.7, 0, 0.8), [0.08, 0.17, 0.10], 0.025, 0.0), mix(OR, OR2, 0.3 * m))
		w = V(ft.x, ft.y, 0.065)
		tips = []
		for a in (-0.95, -0.32, 0.32, 0.95):
			o = V(math.sin(a + sx * 0.25), -math.cos(a + sx * 0.25), 0)
			tp = w + o * 0.36
			tips.append(tp)
			dye(tube(nm, "shell_skin", [w + V(0, 0, 0.03), w + o * 0.14, tp], [0.055, 0.035, 0.030], n=7), (0.19, 0.15, 0.075))
			dye(sphere(nm, "shell_skin", 0.052, tp, scale=(1, 1, 0.8), seg=8, rings=6), (0.26, 0.205, 0.10))
		for a_, c_ in zip(tips, tips[1:]):
			m_ = (a_ + c_) * 0.5 + (w - (a_ + c_) * 0.5) * 0.35
			lay(nm, "shell_skin", [[w + V(0, 0, 0.02)] * 2, [a_ + V(0, 0, -0.005), m_], [c_ + V(0, 0, -0.005), m_]] if False else [[w + V(0, 0, 0.02)] * 3, [a_, m_, c_]], [[(0.15, 0.115, 0.06)] * 3, [(0.22, 0.17, 0.085)] * 3], out=lambda q: V(0, 0, 1))
		legs.append(nm)
	# a fish's tail
	part("tail", b, (0, 0.90, z + 0.10))
	band("tail", V(0, 1.02, z + 0.20), V(0, 0.8, 0.6), 0.125, "brass_dull", 0.07)
	dye(tube("tail", "shell_skin", [V(0, 0.98, z + 0.16), V(0, 1.14, z + 0.30), V(0, 1.20, z + 0.46)], [0.11, 0.085, 0.05], n=9), OR2)
	for sx in (-1, 1):
		e = V(0, 1.19, z + 0.42)
		f = Fin([e, e + V(sx * 0.12, 0.02, 0.16), e + V(sx * 0.34, 0.02, 0.24)], [e + V(0, 0, 0.10), e + V(sx * 0.08, 0.0, 0.24), e + V(sx * 0.32, 0.02, 0.33)], 0.035, up=(0, -1, 0.2), ragged=0.06, seed=sx)
		f.lay("tail", "shell_skin", lambda q, u, v, s: mix(BR2, OR2, 0.5 + 0.5 * math.sin(v * 16)), 10, 8)
	build_objects()
	def go(k, st):
		d = {b: lambda ph: ((0, 0, 0.09 * st * abs(S(ph * 2))), (S(ph * 2, 4 * k), 0, S(ph, 4 * k)), (1 + 0.02 * S(ph * 2), 1, 1 - 0.03 * S(ph * 2))), "tail": lambda ph: (None, (S(ph * 2, 8 * k), 0, S(ph, 18 * k)), None), "lamp_L": lambda ph: (None, (S(ph * 2, 14 * k), 0, 0), None), "lamp_R": lambda ph: (None, (S(ph * 2, 14 * k, 0.3), 0, 0), None)}
		for i, nm in enumerate(legs):
			ph0 = (0, 0.5, 0.5, 0)[i]
			d[nm] = lambda ph, ph0=ph0: (None, (S(ph, 24 * st, ph0), 0, 0), None)
		return d
	gulp = go(0.4, 0)
	e_ = lambda ph: math.sin(math.pi * ph)
	gulp[b] = lambda ph: ((0, -0.12 * e_(ph), 0.06 * e_(ph)), (-18 * e_(ph), 0, 0), (1 + 0.10 * e_(ph), 1, 1 + 0.12 * e_(ph)))
	anims({"walk": (22, go(1.0, 1.0)), "idle": (48, go(0.6, 0.0)), "gulp": (22, gulp)}, n=14)
	export("pursebeast", ao_dist=0.25)


# ------------------------------------------------------------------ the mine
def spikemine():
	reset(1080)
	part("root")
	b = "body"
	z = 1.05
	part(b, "root", (0, 0, z))
	kit.R.seed(7)
	R_ = 0.62
	c = V(0, 0, z)
	at = lambda u, a, l=0.0: (lambda n: (c + n * (R_ + l), n))(V(math.cos(a) * math.sin(u * math.pi), math.sin(a) * math.sin(u * math.pi), math.cos(u * math.pi)))
	sphere(b, "gash_deep", R_ * 0.985, c, seg=24, rings=16)
	plates(b, at, 0.02, 0.98, 8, 15, lambda q, u, a, n: mix((0.085, 0.070, 0.105), (0.185, 0.135, 0.175), 0.5 + fbm(q, 3) * 1.3), th=0.035, gap=0.075, jit=0.26)
	g = math.pi * (3 - math.sqrt(5))
	for k in range(52):
		zz = 1 - (k + 0.5) / 52 * 2
		r = math.sqrt(1 - zz * zz)
		a = g * k
		n = V(math.cos(a) * r, math.sin(a) * r, zz)
		if n.dot(V(0, -0.93, -0.18).normalized()) > 0.80 or n.dot(V(0, -0.42, 0.90).normalized()) > 0.92:
			continue
		q = c + n * (R_ + 0.02)
		L = rnd(0.28, 0.46)
		cyl(b, "brass_dull", 0.050, 0.05, q, n=8, rot=rot_to(n))
		s = n.orthogonal().normalized()
		t = n.cross(s)
		rr = 0.040
		rows = [[q + n * h + (s * math.cos(i * math.pi / 2) + t * math.sin(i * math.pi / 2)) * w for i in range(4)] for h, w in ((0.03, rr * 0.8), (L * 0.48, rr * 1.0), (L * 0.55, rr * 1.35), (L, 0.002))]
		red = k % 2 == 0
		lay(b, "hull_skin", rows, wrap=True, smooth=False, out=lambda w, q=q, n=n: w - (q + n * (w - q).dot(n)), crisp=lambda i, j: tuple(x * (1.15 if j % 2 else 0.85) for x in ((0.44, 0.050, 0.045) if (i == 2) == red else (0.62, 0.56, 0.46))))
	# the face in the porthole
	n = V(0, -0.96, -0.20).normalized()
	f = c + n * (R_ + 0.035)
	cyl(b, "ink", 0.225, 0.02, f - n * 0.03, n=22, rot=rot_to(n))
	torus(b, "brass_dull", 0.245, 0.055, f, rot=rot_to(n), seg=26, segr=7, tint=1.05)
	s = V(1, 0, 0)
	u_ = n.cross(s) * -1
	if u_.z < 0:
		u_ = -u_
	fk = Skin([(*(f - n * 0.03 + u_ * 0.17), 0.10, 0.03, 0.05), (*(f + n * 0.0 + u_ * 0.09), 0.165, 0.045, 0.05), (*(f + n * 0.01 - u_ * 0.03), 0.175, 0.045, 0.05), (*(f - n * 0.01 - u_ * 0.16), 0.11, 0.03, 0.05)], up=tuple(n), fine=30)
	fk.lay(b, "shell_skin", lambda q, u, a, w: mix((0.20, 0.13, 0.215), (0.31, 0.215, 0.30), 0.5 + fbm(q, 8)), 12, 14, caps=True)
	for sx in (-1, 1):
		e = f + s * sx * 0.080 + u_ * 0.045 + n * 0.040
		sphere(b, "eye", 0.028, e, seg=8, rings=6)
		dye(slab(b, "shell_skin", [e - s * sx * 0.07 - u_ * 0.010 + n * 0.018, e + u_ * 0.030 + n * 0.022, e + s * sx * 0.075 + u_ * 0.055 + n * 0.0], n, [0.020, 0.040, 0.020], 0.022, 0.0), (0.26, 0.17, 0.27))
		for k in range(3):
			q = f + s * sx * (0.018 + 0.038 * k) - u_ * (0.075 - 0.008 * k) + n * 0.045
			tusk(b, [q, q - u_ * 0.022, q - u_ * 0.045], 0.011, "ivory", "ivory", 0.5, 4)
	for k in range(8):
		a = k * math.pi / 4
		o = s * math.cos(a) + u_ * math.sin(a)
		if k % 2 == 0:
			tube(b, "brass", [f + o * 0.25 + n * 0.05, f + o * 0.40 + n * 0.0], [0.040, 0.002], n=4, smooth=False)
		else:
			sphere(b, "brass", 0.024, f + o * 0.245 + n * 0.055, seg=7, rings=5)
	n2 = V(0, -0.42, 0.90).normalized()
	f2 = c + n2 * (R_ + 0.045)
	torus(b, "brass_dull", 0.165, 0.026, f2, rot=rot_to(n2), seg=22, segr=6)
	for k in range(8):
		a = k * math.pi / 4
		s2 = V(1, 0, 0)
		u2 = n2.cross(s2)
		o = s2 * math.cos(a) + u2 * math.sin(a)
		tube(b, "brass", [f2 + n2 * 0.02, f2 + o * (0.165 if k % 2 == 0 else 0.09)], [0.030, 0.002], n=4, smooth=False)
	for k, (q, s_) in enumerate(((c + V(0.52, -0.25, 0.48), 1.15), (c + V(0.62, -0.20, -0.22), 1.05))):
		nm = "lamp%d" % k
		part(nm, b, q)
		tube(b, "brass_dull", [q - V(0.10, -0.05, 0.10), q + V(0.03, 0, 0.03), q], 0.018, n=5)
		chain(nm, [q, q - V(0, 0, 0.09)], 0.036, 0.011, "brass_dull")
		rusty(nm, q - V(0, 0, 0.08), s_)
	an = c + V(-0.66, -0.22, 0.10)
	rope(b, [an, an - V(0.02, 0, 0.16)], 0.018)
	tube(b, "iron", [an - V(0.02, 0, 0.14), an - V(0.02, 0, 0.40)], 0.018, n=6)
	tube(b, "iron", [an - V(0.13, 0, 0.30), an - V(0.08, 0, 0.40), an - V(0.02, 0, 0.42), an - V(-0.04, 0, 0.40), an - V(-0.09, 0, 0.30)], [0.006, 0.018, 0.022, 0.018, 0.006], n=6)
	for k in range(5):
		a = k * math.tau / 5 + 0.3
		d = V(math.cos(a) * 0.42, math.sin(a) * 0.42, -0.90).normalized()
		pipe(b, c + d * (R_ - 0.02), d, 0.17, 0.075, lambda q, h, w: mix((0.24, 0.14, 0.07), (0.40, 0.25, 0.12), h), n=11, rag=0.0, flare=0.25, mat="hull_copper", rings=3)
	for d in ((-0.7, -0.4, 0.5), (0.4, -0.75, 0.35), (-0.45, -0.7, -0.4)):
		barn_patch(b, Dome(c, (R_ + 0.03,) * 3), d, 4, 0.062, 0.14)
	for d in ((-0.35, -0.2, 0.9), (0.75, -0.3, 0.05), (0.1, -0.5, -0.8)):
		q = c + V(*d).normalized() * (R_ + 0.02)
		weed(b, q, 0.26, 3, (d[0] * 0.2, d[1] * 0.2, 0), 0.06)
	build_objects()
	def go(k):
		return {b: lambda ph: ((0, 0, S(ph, 0.07 * k)), (S(ph, 7 * k, 0.1), S(ph, 6 * k, 0.35), S(ph, 14 * k)), None), "lamp0": lambda ph: (None, (S(ph * 2, 14 * k), S(ph, 10 * k), 0), None), "lamp1": lambda ph: (None, (S(ph * 2, 14 * k, 0.3), S(ph, 10 * k, 0.3), 0), None)}
	fuse = go(0.3)
	fuse[b] = lambda ph: ((0.02 * S(ph * 9), 0, 0), (0, 0, 0), (1 + 0.07 * abs(S(ph * 3)),) * 3)
	anims({"walk": (44, go(1.0)), "swim": (44, go(1.0)), "idle": (56, go(0.8)), "fuse": (24, fuse)}, n=16)
	export("spikemine", ao_dist=0.25)


# ------------------------------------------------------------------ the wick thief
def wickrat():
	reset(1090)
	part("root")
	part("hips", "root", (0, 0.05, 0.62))
	F1, F2 = (0.105, 0.100, 0.110), (0.225, 0.215, 0.225)
	fc = lambda q, n: mix(F1, F2, rnd(0, 1))
	kit.R.seed(6)
	RAG, RAG2, PINK = (0.045, 0.043, 0.052), (0.115, 0.105, 0.110), (0.44, 0.24, 0.23)
	def furry(p, sk, nu, na, L, w):
		sk.lay(p, "flesh_skin", lambda q, u, a, n: F1, 10, 11, caps=True)
		fur(p, sk.at, [((i + rnd(0, 1)) / nu * 0.9 + 0.05, j * math.tau / na + rnd(-0.2, 0.2), 1.0) for i in range(nu) for j in range(na)], L, w, fc, (0, 0.2, -1), 0.35)
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.125
		part("leg_" + nm, "hips", (x, 0.05, 0.62))
		def pant(u, v, x=x):
			a = u * math.tau
			r = 0.115 + 0.035 * v + 0.012 * math.sin(u * 5 * math.tau) * v
			return V(x + math.cos(a) * r, 0.04 + math.sin(a) * r - 0.03 * v, 0.70 - 0.32 * v + (0.05 * noise.noise(V(u * 9, x * 9, 1)) + (0.04 if int(u * 18) % 2 else 0) if v > 0.999 else 0))
		hanging("leg_" + nm, "cloth_skin", pant, 18, 6, lambda u, v, q: mix(RAG, RAG2, 0.5 + 0.5 * math.sin(u * 5 * math.tau)), out=lambda q, x=x: V(q.x - x, q.y - 0.03, 0.1))
		part("shin_" + nm, "leg_" + nm, (x, 0.0, 0.38))
		furry("shin_" + nm, Skin([(x, 0.0, 0.46, 0.085, 0.085, 0.085), (x, -0.01, 0.34, 0.078, 0.078, 0.078), (x, 0.04, 0.20, 0.048, 0.048, 0.048), (x, 0.05, 0.10, 0.036, 0.036, 0.036)], up=(0, -1, 0), fine=20), 5, 7, 0.075, 0.045)
		for a in (-0.42, 0.0, 0.42):
			o = V(math.sin(a), -math.cos(a), 0)
			q = V(x, 0.03, 0.055)
			tube("shin_" + nm, "flesh_pink", [q + V(0, 0, 0.05), q + o * 0.12, q + o * 0.20 - V(0, 0, 0.02)], [0.045, 0.034, 0.024], n=6)
			tusk("shin_" + nm, [q + o * 0.19, q + o * 0.25, q + o * 0.28 - V(0, 0, 0.045)], 0.020, "ivory", "ivory", 0.5, 5)
	b = "body"
	part(b, "hips", (0, 0.03, 0.70))
	tk = Skin([(0, 0.04, 0.62, 0.165, 0.145, 0.145), (0, 0.03, 0.78, 0.175, 0.155, 0.155), (0, -0.02, 0.96, 0.21, 0.17, 0.17), (0, -0.08, 1.10, 0.19, 0.15, 0.15)], up=(0, -1, 0), fine=30)
	furry(b, tk, 7, 11, 0.095, 0.055)
	gash(b, tk.at, [(0.62, 1.4), (0.52, 1.6), (0.42, 1.4)], 0.045, 0.04, forks=2, seed=2)
	lathe(b, "leather", [(0.176, 0.655), (0.196, 0.66), (0.196, 0.725), (0.176, 0.73)], (0, 0.03, 0), n=18, scale=(1.0, 0.9, 1.0), tint=0.7)
	buckle(b, (0.02, -0.155, 0.692), 0.11, 0.09)
	def skirt(u, v):
		a = math.radians(-60 + 300 * u)
		r = 0.19 + 0.07 * v + 0.014 * math.sin(u * 7 * math.tau) * v
		return V(math.cos(a) * r, 0.03 + math.sin(a) * r * 0.9, 0.68 - 0.22 * v + (0.08 * noise.noise(V(u * 11, 3, 1)) + (0.05 if int(u * 30) % 2 else 0) if v > 0.999 else 0))
	hanging(b, "cloth_skin", skirt, 30, 5, lambda u, v, q: mix(RAG, (0.15, 0.09, 0.065), 0.5 + 0.5 * math.sin(u * 7 * math.tau)), out=lambda q: V(q.x, q.y - 0.03, 0))
	part("lamp", b, (-0.20, -0.06, 0.66))
	dead_lantern("lamp", V(-0.22, -0.08, 0.68), 1.05, "glass_dead")
	for q, L_ in (((0.08, -0.17, 0.70), 0.20),):
		slab(b, "sail", [V(*q), V(*q) - V(0.01, 0.02, L_ * 0.5), V(*q) - V(-0.02, 0, L_)], (0, -1, 0), [0.05, 0.075, 0.02], 0.012, 0.02)
	# cape and hood
	def cape(u, v):
		a = math.radians(-20 + 220 * u)
		r = 0.13 + 0.20 * v ** 0.7 + 0.02 * math.sin(u * 6 * math.tau) * v
		return V(math.cos(a) * r * 1.12, -0.07 + math.sin(a) * r, 1.16 - 0.46 * v ** 1.3 + (0.12 * noise.noise(V(u * 9, 7, 1)) + (0.08 if int(u * 26) % 2 else 0) if v > 0.999 else 0))
	hanging(b, "cloth_skin", cape, 26, 7, lambda u, v, q: mix(RAG, RAG2, 0.5 + 0.5 * math.sin(u * 6 * math.tau)), out=lambda q: V(q.x, q.y + 0.07, 0.2))
	h = "head"
	part(h, b, (0, -0.12, 1.12))
	hc = V(0, -0.25, 1.20)
	hd = Skin([(0, -0.10, 1.18, 0.10, 0.10, 0.10), (0, -0.22, 1.21, 0.125, 0.12, 0.11), (0, -0.34, 1.19, 0.095, 0.085, 0.05), (0, -0.46, 1.155, 0.058, 0.050, 0.03), (0, -0.55, 1.13, 0.028, 0.028, 0.022)], fine=30)
	hd.lay(h, "flesh_skin", lambda q, u, a, n: mix(F2, (0.34, 0.31, 0.31), step(0.4, 0.8, u)), 14, 14, caps=True)
	fur(h, hd.at, [(rnd(0.05, 0.55), rnd(0, 6.28), 1.0) for _ in range(46)], 0.075, 0.042, fc, (0, 1, -0.2), 0.35)
	Skin([(0, -0.24, 1.12, 0.075, 0.02, 0.035), (0, -0.36, 1.085, 0.05, 0.015, 0.028), (0, -0.46, 1.075, 0.018, 0.01, 0.015)], fine=20).lay(h, "flesh_skin", lambda q, u, a, n: (0.25, 0.09, 0.085) if math.sin(a) > 0.4 else F2, 8, 10, caps=True)
	sphere(h, "mouth", 1.0, (0, -0.34, 1.115), scale=(0.055, 0.10, 0.03), seg=9, rings=6)
	sphere(h, "flesh_pink", 0.034, (0, -0.565, 1.135), seg=9, rings=7)
	for sx in (-1, 1):
		e = V(sx * 0.075, -0.335, 1.245)
		sphere(h, "ink", 0.028, e, seg=8, rings=6)
		sphere(h, "eye", 0.019, e + V(sx * 0.006, -0.014, 0), seg=7, rings=5)
		for k in range(4):
			tusk(h, [V(sx * (0.045 - 0.007 * k), -0.36 - 0.045 * k, 1.140), V(sx * (0.045 - 0.007 * k), -0.365 - 0.045 * k, 1.115), V(sx * (0.044 - 0.007 * k), -0.36 - 0.045 * k, 1.085)], 0.011, "ivory", "ivory", 0.5, 4)
			q = V(sx * 0.045, -0.47, 1.145)
			tube(h, "white", [q, q + V(sx * 0.13, 0.0, 0.05 - 0.035 * k), q + V(sx * 0.25, 0.04, 0.03 - 0.055 * k)], [0.0035, 0.003, 0.001], n=3)
		er = Fin([(sx * 0.105, -0.17, 1.29), (sx * 0.20, -0.19, 1.40), (sx * 0.31, -0.17, 1.42)], [(sx * 0.135, -0.14, 1.20), (sx * 0.25, -0.15, 1.21), (sx * 0.34, -0.15, 1.33)], 0.03, up=(-sx * 0.2, -1, 0), ragged=0.22 if sx > 0 else 0.05, seed=sx + 5, cup=-0.05)
		er.lay(h, "flesh_skin", lambda q, u, v, s: PINK if s > 0 and 0.12 < v < 0.9 else F2, 9, 8)
	def hood(u, v):
		a = math.radians(-62 + 304 * u)
		k = math.sin(math.pi * v * 0.5)
		r = 0.165 * (1 - v) ** 0.55 + 0.012 * math.sin(u * 5 * math.tau) * (1 - v)
		return V(math.cos(a) * r * 1.02, -0.18 + math.sin(a) * r + 0.13 * v, 1.12 + 0.44 * v ** 0.9)
	hanging(h, "cloth_skin", lambda u, v: hood(u, 1 - v), 24, 9, lambda u, v, q: mix(RAG, RAG2, 0.5 + 0.5 * math.sin(u * 5 * math.tau)), out=lambda q: V(q.x, q.y + 0.15, 0.3))
	slab(h, "leather", [V(0.055, -0.27, 1.40), V(0.07, -0.21, 1.46)], (0.5, -0.8, 0.6), 0.10, 0.012, 0.0, 1.3)
	for k in range(6):
		tube(h, "rope", [V(-0.02, -0.325 + 0.045 * k, 1.325 + 0.040 * k), V(0.02, -0.325 + 0.045 * k, 1.325 + 0.040 * k)], 0.007, n=3)
	# arms, the bundle and the snuffers
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.215, -0.06, 1.07)
		part("arm_" + nm, b, sh)
		el = sh + V(sd * 0.07, 0.03, -0.21)
		hnd = el + V(sd * 0.02, -0.05, -0.20)
		furry("arm_" + nm, Skin([(*(sh - V(sd * 0.04, 0, 0)), 0.080, 0.080, 0.080), (*el, 0.062, 0.062, 0.062)], up=(0, -1, 0), fine=16), 4, 7, 0.085, 0.045)
		part("fore_" + nm, "arm_" + nm, el)
		furry("fore_" + nm, Skin([(*el, 0.064, 0.064, 0.064), (*el.lerp(hnd, 0.55), 0.055, 0.055, 0.055), (*hnd, 0.032, 0.032, 0.032)], up=(0, -1, 0), fine=16), 5, 7, 0.085, 0.045)
		fist("fore_" + nm, hnd, 0.85, "flesh_pink", None, sd)
	hnd = V(0.305, -0.08, 0.64)
	sg = "fore_R"
	c = hnd + V(0.0, -0.16, -0.03)
	for sx in (-1, 1):
		torus(sg, "brass_dull", 0.060, 0.018, hnd + V(sx * 0.060, -0.02, -0.02), rot=(90, 0, 0), seg=14, segr=5, tint=1.1)
		tube(sg, "brass_dull", [hnd + V(sx * 0.045, -0.06, -0.05), c + V(0, 0, 0), c + V(-sx * 0.10, -0.16, -0.10), c + V(-sx * 0.155, -0.20, -0.17)], [0.022, 0.026, 0.024, 0.024], n=6, tint=1.1)
		q = c + V(-sx * 0.165, -0.205, -0.17)
		lathe(sg, "brass_dull", [(0.030, 0.02), (0.055, 0.0), (0.075, -0.05), (0.095, -0.14), (0.135, -0.21), (0.150, -0.225), (0.150, -0.245), (0.120, -0.23), (0.075, -0.12), (0.0, -0.05)], q, n=16, rot=(0, sx * 10, 0), tint=1.05)
		torus(sg, "bell_green", 0.108, 0.012, q - V(-sx * 0.02, 0, 0.165), rot=(0, sx * 10, 0), seg=18, segr=4)
	cyl(sg, "brass_dull", 0.034, 0.06, c + V(0, 0.03, 0), n=10, rot=(90, 0, 0))
	bc = V(-0.20, 0.10, 1.24)
	d = V(-0.30, 0.45, 0.85).normalized()
	s = d.orthogonal().normalized()
	t = d.cross(s)
	part("bundle", b, bc - d * 0.10)
	for k in range(24):
		a, r = k * 2.4, 0.115 * math.sqrt((k + 0.5) / 24)
		o = (s * math.cos(a) + t * math.sin(a)) * r
		L_ = rnd(0.20, 0.30)
		tube("bundle", "wick", [bc + o * 1.35 - d * 0.20, bc + o, bc + o * 1.7 + d * L_], [0.023, 0.026, 0.024], n=6, tint=rnd(0.8, 1.15))
		q = bc + o * 1.7 + d * L_
		tube("bundle", "wick", [q, q + d * 0.03 + o * 0.15], [0.030, 0.012], n=5, tint=1.1)
	for k in range(2):
		torus("bundle", "rope", 0.135, 0.018, bc + d * (0.02 * k), rot=rot_to(d), seg=16, segr=5)
	rope(b, [bc, V(-0.08, -0.20, 1.06), V(0.05, -0.19, 0.92), V(0.16, -0.05, 0.80)], 0.017)
	# tail
	pts = [(0.0, 0.17, 0.66), (0.0, 0.38, 0.52), (0.02, 0.62, 0.46), (0.05, 0.84, 0.58), (0.07, 0.94, 0.82), (0.05, 0.86, 1.02), (0.02, 0.74, 1.05)]
	ns, on = tentacle("tail", "hips", pts, 0.075, lambda q, u, a, n: mix((0.36, 0.17, 0.165), (0.50, 0.28, 0.26), 0.5 + 0.5 * math.sin(u * 60)), 3, tip=0.12, nv=9)
	build_objects()
	tl = {ns[0]: lambda ph: (None, (S(ph * 2, 5), 0, S(ph, 12)), None), ns[1]: lambda ph: (None, (S(ph * 2, 7, 0.1), 0, S(ph, 16, -0.12)), None), ns[2]: lambda ph: (None, (S(ph * 2, 9, 0.2), 0, S(ph, 20, -0.24)), None), "lamp": lambda ph: (None, (S(ph * 2, 14), 0, 0), None), "bundle": lambda ph: (None, (S(ph * 2, 3), S(ph, 4), 0), None)}
	w, i = walk_spec(34, 48, 20, 24, 0.05, 7.0, extra_walk={**tl, "body": lambda ph: (None, (24, S(ph, 4), S(ph, 7)), None), "head": lambda ph: (None, (-14 + S(ph * 2, 3), 0, S(ph, 10, 0.3)), None), "arm_L": lambda ph: (None, (74 + S(ph, 5), 0, 0), None), "fore_L": lambda ph: (None, (112, 0, 0), None), "arm_R": lambda ph: (None, (20 + S(ph, 14), 0, 8), None), "fore_R": lambda ph: (None, (14 + S(ph, 8), 0, 0), None)},
		extra_idle={**tl, "body": lambda ph: (None, (16 + S(ph, 2), 0, 0), None), "arm_L": lambda ph: (None, (74, 0, 0), None), "fore_L": lambda ph: (None, (112, 0, 0), None), "arm_R": lambda ph: (None, (14 + S(ph, 6), 0, 8), None)})
	sn = dict(i)
	e_ = lambda ph: math.sin(math.pi * ph)
	sn["arm_R"] = lambda ph: (None, (20 + 105 * e_(ph), 0, 0), None)
	sn["fore_R"] = lambda ph: (None, (14 - 8 * e_(ph), 0, 0), None)
	anims(limbs({"walk": (17, w), "idle": (44, i), "snuff": (26, sn)}), n=14)
	export("wickrat", ao_dist=0.2)


# ------------------------------------------------------------------ two for the pool
def pearpuffer():
	reset(1100)
	part("root")
	b = "body"
	z = 0.45
	part(b, "root", (0, 0, z))
	c = V(0, 0, z)
	Rx, Ry, Rz = 0.36, 0.38, 0.34
	at = lambda u, a, l=0.0: (lambda d: (c + V(d.x * Rx, d.y * Ry, d.z * Rz) + d * l, d))(V(math.cos(a) * math.sin(u * math.pi), math.sin(a) * math.sin(u * math.pi), math.cos(u * math.pi)))
	kit.R.seed(3)
	CK = [V(sx * 0.62, -0.72, -0.16).normalized() for sx in (-1, 1)]
	def paint(u, a):
		d = at(u, a)[1]
		col = mix((0.80, 0.70, 0.52), (0.80, 0.50, 0.070), step(-0.55, 0.15, d.z))
		col = mix(col, (0.66, 0.36, 0.045), step(0.55, 1.0, d.z) * 0.6)
		bl = max(step(0.86, 0.99, d.dot(k)) for k in CK)
		return mix(col, (0.80, 0.27, 0.20), bl * 0.75)
	g = [[at(i / 22, j * math.tau / 34)[0] for j in range(34)] for i in range(23)]
	lay(b, "pear_skin", g, [[paint(i / 22, j * math.tau / 34) for j in range(34)] for i in range(23)], wrap=True, out=lambda q: q - c)
	gd = math.pi * (3 - math.sqrt(5))
	for k in range(74):
		zz = 1 - (k + 0.5) / 74 * 2
		r = math.sqrt(1 - zz * zz)
		d = V(math.cos(gd * k) * r, math.sin(gd * k) * r, zz)
		if d.y < -0.62 and abs(zz) < 0.55 or zz > 0.90:
			continue
		q = c + V(d.x * Rx, d.y * Ry, d.z * Rz)
		cone(b, "ivory", 0.026, 0.062, q - d * 0.006, n=7, rot=rot_to(d))
	for sx in (-1, 1):
		d = V(sx * 0.40, -0.86, 0.20).normalized()
		e = c + V(d.x * Rx, d.y * Ry, d.z * Rz)
		rt = rot_to(d)
		sphere(b, "white", 1.0, e - d * 0.012, scale=(0.078, 0.092, 0.034), rot=rt, seg=16, rings=9)
		sphere(b, "iris_green", 1.0, e + d * 0.010 + V(-sx * 0.006, 0, 0), scale=(0.060, 0.074, 0.026), rot=rt, seg=15, rings=8)
		sphere(b, "eye_dark", 1.0, e + d * 0.022 + V(-sx * 0.008, 0, 0), scale=(0.036, 0.046, 0.020), rot=rt, seg=13, rings=7)
		sphere(b, "white", 0.013, e + d * 0.040 + V(-sx * 0.004, 0, 0.028), seg=7, rings=5)
		tube(b, "pear_gold", [e + V(-sx * 0.050, -0.004, 0.112), e + V(0, -0.010, 0.128), e + V(sx * 0.055, 0.014, 0.104)], [0.006, 0.011, 0.005], n=6, tint=0.8)
		kd = CK[0 if sx < 0 else 1]
		k0 = c + V(kd.x * Rx, kd.y * Ry, kd.z * Rz)
		s = kd.cross(V(0, 0, 1)).normalized()
		t = s.cross(kd)
		for x, y, r_ in ((0.0, 0.0, 0.034), (-0.065, -0.050, 0.028), (0.070, 0.055, 0.020)):
			q = k0 + s * x * sx + t * y + kd * 0.010
			for m in range(5):
				a = m * 1.257 + 0.3
				sphere(b, "blossom", 1.0, q + (s * math.cos(a) + t * math.sin(a)) * r_, scale=(r_ * 0.62, r_ * 0.62, r_ * 0.22), rot=rot_to(kd), seg=8, rings=5)
			sphere(b, "yellow", r_ * 0.28, q + kd * 0.006, seg=6, rings=4)
		tube(b, "leaf_twig", [k0 + s * sx * -0.09 - t * 0.075 + kd * 0.006, k0 + kd * 0.012, k0 + s * sx * 0.09 + t * 0.10 + kd * 0.004], 0.005, n=4)
		nm = "fin_L" if sx < 0 else "fin_R"
		r0 = V(sx * 0.33, 0.02, z + 0.0)
		part(nm, b, r0)
		LF = lambda q, u, v, s_: mix((0.115, 0.235, 0.040), (0.42, 0.52, 0.14), step(0.1, 1.0, u) * 0.8 + 0.25 * abs(math.sin(v * 12)))
		f = Fin([r0 + V(-sx * 0.03, 0.0, 0.05), r0 + V(sx * 0.14, 0.0, 0.18), r0 + V(sx * 0.31, 0.03, 0.17)], [r0 + V(-sx * 0.03, 0.0, -0.05), r0 + V(sx * 0.14, 0.02, -0.12), r0 + V(sx * 0.33, 0.05, -0.02)], 0.028, up=(0, -1, 0.5), ragged=0.04, seed=1.0)
		f.lay(nm, "flesh_skin", LF, 10, 9)
		Fin([V(sx * 0.10, -0.06, z - 0.31), V(sx * 0.13, -0.05, z - 0.38), V(sx * 0.17, 0.0, z - 0.42)], [V(sx * 0.10, 0.05, z - 0.31), V(sx * 0.13, 0.08, z - 0.37), V(sx * 0.17, 0.04, z - 0.42)], 0.02, up=(sx, 0, 0.2)).lay(b, "flesh_skin", LF, 6, 5)
	torus(b, "lips", 0.028, 0.017, c + V(0, -Ry - 0.004, -0.045), rot=(90, 0, 0), seg=14, segr=6, scale=None) if False else torus(b, "lips", 0.028, 0.017, c + V(0, -Ry - 0.004, -0.045), rot=(90, 0, 0), seg=14, segr=6)
	part("tail", b, (0, 0.36, z + 0.02))
	for sg in (-1, 1):
		f = Fin([(0, 0.35, z + 0.02 + sg * 0.05), (0.05, 0.50, z + 0.04 + sg * 0.24), (0.14, 0.68, z + 0.06 + sg * 0.34)], [(0, 0.36, z + 0.02), (0.07, 0.58, z + 0.04 + sg * 0.01), (0.18, 0.76, z + 0.05 + sg * 0.09)], 0.03, up=(1, -0.3, 0), ragged=0.06, seed=3.0 + sg)
		f.lay("tail", "flesh_skin", lambda q, u, v, s_: mix((0.115, 0.235, 0.040), (0.44, 0.53, 0.15), step(0.1, 1.0, u) * 0.85 + 0.25 * abs(math.sin(v * 14))), 12, 9)
	top = c + V(0, 0.02, Rz - 0.01)
	for k in range(6):
		a = k * math.tau / 6
		o = V(math.cos(a), math.sin(a), 0)
		blade(b, top + o * 0.02 + V(0, 0, 0.02), o + V(0, 0, -0.12), 0.155, 0.085, (0, 0, 1), (0.185, 0.300, 0.055), "flesh_skin", 0.32, 5, 0.06)
	st = curve([tuple(top), tuple(top + V(0, 0, 0.10)), tuple(top + V(0.03, 0, 0.19)), tuple(top + V(0.10, 0, 0.21)), tuple(top + V(0.135, 0, 0.16)), tuple(top + V(0.10, 0, 0.125)), tuple(top + V(0.075, 0, 0.155))], 20)
	tube(b, "leaf_twig", [V(*q) for q in st], [0.036 - 0.0013 * i for i in range(21)], n=8)
	build_objects()
	def go(k):
		return {b: lambda ph: ((0, 0, S(ph, 0.04 * k)), (0, S(ph, 5 * k), S(ph, 6 * k)), (1 + 0.025 * S(ph * 2),) * 3), "fin_L": lambda ph: (None, (0, S(ph * 3, 24 * k), S(ph * 3, 14 * k)), None), "fin_R": lambda ph: (None, (0, -S(ph * 3, 24 * k), -S(ph * 3, 14 * k)), None), "tail": lambda ph: (None, (0, 0, S(ph * 2, 26 * k)), None)}
	happy = go(1.2)
	happy[b] = lambda ph: ((0, 0, 0.12 * abs(S(ph * 2))), (0, 0, 360 * ph), (1 + 0.12 * abs(S(ph * 2)),) * 3)
	anims({"swim": (40, go(1.0)), "walk": (32, go(1.0)), "idle": (56, go(0.8)), "fly": (32, go(1.0)), "happy": (28, happy)}, n=18)
	export("pearpuffer", ao_dist=0.12)


def glassray():
	reset(1110)
	part("root")
	b = "body"
	z = 0.40
	part(b, "root", (0, 0, z))
	NV, NV2 = (0.026, 0.036, 0.090), (0.055, 0.072, 0.155)
	W, L = 0.95, 0.80
	def edge(x):
		"""front and back of it, x across from the middle"""
		a = abs(x) / W
		f = -0.40 + 0.18 * a + 0.32 * a ** 2.6 - 0.16 * math.exp(-(a / 0.10) ** 2)
		k = 0.40 - 0.28 * a ** 0.8 + 0.30 * a ** 4 + 0.05 * math.sin(a * 6)
		return f, max(k, f + 0.01)
	def top(x, y, up=1.0):
		f, k = edge(x)
		t = max(0.0, min(1.0, (y - f) / max(1e-4, k - f)))
		a = abs(x) / W
		h = (0.105 * max(0.0, 1 - a * 1.5) ** 1.2 + 0.018) * math.sin(math.pi * t ** 0.75) ** 0.7
		return V(x, y, z + h * (1.0 if up > 0 else -0.55) + 0.10 * a ** 2)
	nu, nv = 14, 44
	for up in (1.0, -1.0):
		g, cc = [], []
		for i in range(nu + 1):
			row, cr = [], []
			for j in range(nv + 1):
				x = (j / nv * 2 - 1) * W * 0.999
				f, k = edge(x)
				q = top(x, f + (k - f) * i / nu, up)
				row.append(q)
				cr.append(mix(NV, NV2, 0.5 + fbm(q, 6)) if up > 0 else (0.62, 0.57, 0.50))
			g.append(row)
			cc.append(cr)
		lay(b, "shell_skin", g, cc, out=lambda q, up=up: V(0, 0, up))
	rim = [top(x, edge(x)[0]) for x in [(-1 + 2 * i / 40) * W for i in range(41)]] + [top(x, edge(x)[1]) for x in [(1 - 2 * i / 40) * W for i in range(41)]]
	tube(b, "leading", rim + rim[:1], 0.0085, n=5)
	kit.R.seed(11)
	C = {"b": (0.030, 0.110, 0.560), "r": (0.520, 0.030, 0.040), "g": (0.045, 0.310, 0.120), "y": (0.720, 0.420, 0.040)}
	cy = 0.02
	inside = lambda x, y, m: abs(x) < W * 0.94 and edge(x)[0] + m < y < edge(x)[1] - m
	for ring, (n, r0, r1, w, cols, off) in enumerate(((8, 0.03, 0.29, 0.175, "bb", 0.0), (10, 0.15, 0.43, 0.170, "gryr", 0.31), (18, 0.29, 0.57, 0.155, "yrgy", 0.0), (26, 0.43, 0.71, 0.135, "grybr", 0.12), (34, 0.57, 0.85, 0.125, "byrgb", 0.0), (40, 0.71, 0.95, 0.115, "bgbr", 0.08))):
		for k in range(n):
			a = off + k * math.tau / n
			d = (math.cos(a), math.sin(a) * 0.72)
			p0, p1 = (d[0] * r0, cy + d[1] * r0), (d[0] * r1, cy + d[1] * r1)
			m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
			if not inside(*m, 0.038) or not inside(p1[0], p1[1], 0.034) or not inside(p0[0], p0[1], 0.0):
				continue
			if abs(m[0]) < 0.09 and m[1] < -0.10:
				continue
			def petal(wd):
				dx, dy = p1[0] - p0[0], p1[1] - p0[1]
				l = math.hypot(dx, dy)
				nx, ny = -dy / l, dx / l
				o = []
				for s in (1, -1):
					for t in ((0.0, 0.10, 0.3, 0.55, 0.8) if s > 0 else (1.0, 0.8, 0.55, 0.3, 0.10)):
						h = wd * 0.5 * math.sin(math.pi * min(1, 0.06 + 0.94 * t)) ** 0.75 if 0 < t < 1 else 0
						o.append((p0[0] + dx * t + nx * h * s, p0[1] + dy * t + ny * h * s))
				return o
			col = C[cols[k % len(cols)]]
			decal(b, [(petal(w * 1.16), (0.30, 0.19, 0.06))], lambda x, y: top(x, y) + V(0, 0, 0.0045), "leading", 0)
			decal(b, [(petal(w * 0.92), tuple(min(1.0, x * rnd(1.1, 1.9)) for x in col))], lambda x, y: top(x, y) + V(0, 0, 0.0085), "glass_ray", 0)
	for k in range(7):
		a = k * math.tau / 7
		sphere(b, "ivory", 0.014, top(math.cos(a) * 0.030, cy + math.sin(a) * 0.026) + V(0, 0, 0.012), seg=6, rings=4)
	for i in range(60):
		s = -1 if i % 2 else 1
		t = (i // 2) / 29
		x = s * W * (0.05 + 0.90 * t)
		for y in (edge(x)[0] + 0.024, edge(x)[1] - 0.024):
			if edge(x)[1] - edge(x)[0] > 0.07:
				q = top(x, y)
				sphere(b, "ivory", 1.0, q + V(0, 0, 0.002), scale=(0.0095, 0.0095, 0.004), seg=6, rings=4)
	# head
	hs = Skin([(0, -0.70, z - 0.035, 0.018, 0.012, 0.012), (0, -0.62, z - 0.01, 0.060, 0.035, 0.030), (0, -0.48, z + 0.02, 0.085, 0.065, 0.050), (0, -0.30, z + 0.03, 0.095, 0.075, 0.055), (0, -0.05, z + 0.04, 0.070, 0.060, 0.03), (0, 0.10, z + 0.03, 0.03, 0.03, 0.02)], fine=50)
	hs.lay(b, "shell_skin", lambda q, u, a, n: mix((0.62, 0.57, 0.50), mix(NV, NV2, 0.6), step(-0.25, 0.10, math.sin(a))), 22, 16, caps=True)
	dapple(b, "shell_skin", hs.at, scatter(hs.at, 40, 0.005, 0.010, 0.1, 0.95, 0.3, 2.85, 1.7), (0.72, 0.66, 0.54), 0.003, 6)
	for sx in (-1, 1):
		e = V(sx * 0.080, -0.485, z + 0.030)
		sphere(b, "eye_dark", 0.026, e, seg=10, rings=7)
		torus(b, "eye_fish", 0.021, 0.008, e + V(sx * 0.017, -0.008, 0.004), rot=(0, 78 * sx, 0), seg=13, segr=5)
		sphere(b, "white", 0.005, e + V(sx * 0.024, -0.010, 0.011), seg=5, rings=4)
	fin = Fin([(0, 0.32, z + 0.05), (0, 0.38, z + 0.13), (0, 0.46, z + 0.16)], [(0, 0.44, z + 0.03), (0, 0.47, z + 0.07), (0, 0.48, z + 0.14)], 0.02, up=(1, 0, 0))
	fin.lay(b, "shell_skin", lambda q, u, v, s: NV2, 6, 5)
	ns, on = tentacle("tail", b, [(0, 0.36, z + 0.02), (0, 0.62, z + 0.05), (0.03, 0.92, z + 0.10), (0.02, 1.25, z + 0.12), (-0.04, 1.60, z + 0.10)], 0.032, lambda q, u, a, n: NV2, 3, tip=0.08, nv=8)
	build_objects()
	# the wings bend by the whole body rolling and pitching; the tail follows
	def go(k):
		return {b: lambda ph: ((0, 0, S(ph, 0.05 * k)), (S(ph, 6 * k, 0.2), S(ph, 9 * k), S(ph, 4 * k)), (1, 1, 1 + 0.25 * S(ph, 1, 0.1))), ns[0]: lambda ph: (None, (S(ph, 8 * k, 0.3), 0, S(ph, 10 * k)), None), ns[1]: lambda ph: (None, (S(ph, 10 * k, 0.15), 0, S(ph, 14 * k, -0.12)), None), ns[2]: lambda ph: (None, (S(ph, 12 * k), 0, S(ph, 18 * k, -0.25)), None)}
	anims({"swim": (44, go(1.0)), "walk": (36, go(1.0)), "idle": (60, go(0.7)), "fly": (36, go(1.0)), "happy": (28, go(1.8))}, n=16)
	export("glassray", ao_dist=0.12)


# ------------------------------------------------------------------ the lens maker's things
def lenslamp():
	"""a hand lamp in brass, with a ringed green lens and the wave on it"""
	reset(1120)
	p = "it"
	part(p)
	c = V(0, 0, 0.62)
	cyl(p, "brass_dull", 0.44, 0.24, c + V(0, 0.20, 0), n=34, rot=(90, 0, 0), bevel=0.02)
	cyl(p, "bronze", 0.40, 0.05, c + V(0, 0.24, 0), n=30, rot=(90, 0, 0))
	torus(p, "brass_dull", 0.425, 0.055, c + V(0, -0.05, 0), rot=(90, 0, 0), seg=38, segr=7, tint=1.15)
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		sphere(p, "brass", 0.032, c + V(math.cos(a) * 0.425, -0.105, math.sin(a) * 0.425), scale=(1, 0.6, 1), seg=9, rings=6)
	rows = [(0.02, 0.000), (0.075, -0.018), (0.080, 0.012), (0.145, -0.012), (0.150, 0.018), (0.215, -0.008), (0.220, 0.022), (0.285, -0.004), (0.290, 0.026), (0.345, 0.004), (0.350, 0.03), (0.395, 0.012)]
	g = [[c + V(math.cos(j * math.tau / 36) * r, -0.055 + y, math.sin(j * math.tau / 36) * r) for j in range(36)] for r, y in rows]
	gl = lambda i, j: mix((0.030, 0.230, 0.130), (0.36, 0.72, 0.50), max(0.0, math.cos(j * math.tau / 36 * 2 - 1.2)) ** 2 * 0.8 + 0.12 * (i % 2))
	lay(p, "glass_lens", g, [[gl(i, j) for j in range(36)] for i in range(12)], wrap=True, out=lambda q: V(0, -1, 0))
	sphere(p, "lens_heart", 0.075, c + V(0, -0.050, 0), scale=(1, 0.5, 1), seg=14, rings=8)
	pl = [(math.cos(math.radians(a)) * 0.41, math.sin(math.radians(a)) * 0.41) for a in range(-134, -45, 8)] + [(0.20, -0.255), (0.08, -0.205), (-0.02, -0.185), (-0.12, -0.215), (-0.21, -0.26)]
	poly_prism(p, "teal_enamel", pl, 0.035, c + V(0, -0.062, 0), rot=(90, 0, 0))
	tube(p, "brass", [c + V(x, -0.105, y) for x, y in pl + pl[:1]], 0.014, n=5)
	wave(p, tuple(c + V(0.0, -0.11, -0.315)), (1, 0, 0), (0, 0, 1), 0.17, "paint_cream", 0.020)
	for sx in (-1, 1):
		box(p, "brass_dull", (0.08, 0.30, 0.15), c + V(sx * 0.46, 0.05, -0.02), bevel=0.018, tint=1.1)
		box(p, "brass_dull", (0.14, 0.05, 0.15), c + V(sx * 0.42, -0.105, -0.02), bevel=0.015, tint=1.15)
		sphere(p, "brass", 0.030, c + V(sx * 0.41, -0.135, -0.02), seg=8, rings=6)
		box(p, "brass_dull", (0.06, 0.12, 0.13), c + V(sx * 0.13, 0.06, 0.48), bevel=0.012)
	cyl(p, "brass", 0.045, 0.26, c + V(-0.13, 0.06, 0.515), n=12, rot=(0, 90, 0))
	tube(p, "brass_dull", [V(*q) for q in curve([tuple(c + V(x, 0.06, h)) for x, h in ((-0.18, 0.52), (-0.18, 0.66), (0, 0.76), (0.18, 0.66), (0.18, 0.52))], 14)], 0.034, n=8, tint=1.1)
	build_objects()
	export("lenslamp", ao_dist=0.15)


def lenskit():
	"""a small case lined in green: callipers, polishing powder, a cloth, and three pieces of good glass"""
	reset(1121)
	p = "it"
	part(p)
	W, D_, H = 0.95, 0.60, 0.24
	for y in (-D_ / 2, D_ / 2):
		box(p, "timber", (W, 0.06, H), (0, y, H / 2), bevel=0.015)
	for sx in (-1, 1):
		box(p, "timber", (0.06, D_, H), (sx * W / 2, 0, H / 2), bevel=0.015)
	box(p, "timber_dark", (W, D_, 0.03), (0, 0, 0.02), bevel=0.0)
	for a, b_ in (((-0.12, -0.27), (-0.12, 0.27)), ((-0.12, -0.02), (0.45, -0.02))):
		beam(p, (*a, 0.12), (*b_, 0.12), 0.025, 0.18, "timber_dark")
	for x in (0.075, 0.265):
		beam(p, (x, -0.27, 0.12), (x, -0.02, 0.12), 0.02, 0.18, "timber_dark")
	for sx in (-1, 1):
		for sy in (-1, 1):
			box(p, "brass_dull", (0.12, 0.12, 0.27), (sx * W / 2, sy * D_ / 2, H / 2), bevel=0.018, tint=1.1)
	for k, c in enumerate(((0.16, 0.50, 0.33), (0.045, 0.34, 0.19), (0.020, 0.20, 0.12))):
		dye(box(p, "glass_lens", (0.145, 0.185, 0.11), (-0.02 + 0.19 * k, -0.145, 0.125), bevel=0.025), c)
	lathe(p, "teal_enamel", [(0.125, 0.0), (0.13, 0.02), (0.13, 0.13), (0.125, 0.15)], (-0.30, -0.05, 0.05), n=20)
	for z in (0.055, 0.195):
		torus(p, "brass", 0.128, 0.013, (-0.30, -0.05, z), seg=22, segr=5)
	lathe(p, "polish", [(0.115, 0.14), (0.08, 0.175), (0.03, 0.215), (0.0, 0.22)], (-0.30, -0.05, 0.05), n=16)
	cyl(p, "brass", 0.13, 0.035, (-0.31, 0.14, 0.27), n=20, rot=(38, 0, 0), bevel=0.01)
	tube(p, "teal_fold", [(-0.04, 0.14, 0.17), (0.40, 0.14, 0.17)], 0.085, n=12)
	torus(p, "leather", 0.088, 0.016, (0.17, 0.14, 0.17), rot=(0, 90, 0), seg=16, segr=5)
	def lid():
		box(p, "timber", (W, 0.06, 0.52), (0, 0, 0.26), bevel=0.015)
		box(p, "teal_fold", (W - 0.13, 0.02, 0.39), (0, -0.035, 0.26), bevel=0.008)
		for sx in (-1, 1):
			for z in (0.02, 0.50):
				box(p, "brass_dull", (0.12, 0.09, 0.11), (sx * W / 2, 0, z), bevel=0.015, tint=1.1)
		for sg in (-1, 1):
			tube(p, "brass", [(0.26, -0.065, 0.26), (0.05, -0.065, 0.26 + sg * 0.035), (-0.14, -0.065, 0.26 + sg * 0.085), (-0.30, -0.065, 0.26 + sg * 0.035)], [0.018, 0.017, 0.015, 0.004], n=6)
		cyl(p, "brass", 0.045, 0.05, (0.27, -0.05, 0.26), n=12, rot=(90, 0, 0))
		for x in (-0.08, 0.13):
			slab(p, "leather", [(x, -0.085, 0.14), (x, -0.10, 0.26), (x, -0.085, 0.38)], (0, -1, 0), 0.05, 0.012)
	turned(p, Matrix.Translation((0, D_ / 2 + 0.03, H + 0.01)) @ Matrix.Rotation(math.radians(-22), 4, "X"), lid)
	box(p, "brass", (0.17, 0.04, 0.09), (0, -D_ / 2 - 0.035, 0.16), bevel=0.012)
	torus(p, "brass", 0.045, 0.012, (0, -D_ / 2 - 0.065, 0.10), rot=(80, 0, 0), seg=14, segr=5)
	build_objects()
	export("lenskit", ao_dist=0.12)


def inkblob():
	reset(1130)
	part("it")
	kit.R.seed(3)
	sphere("it", "ink", 0.17, (0, 0, 0), seg=12, rings=9, bump=0.03)
	for k in range(7):
		d = V(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalized()
		sphere("it", "ink", 0.07, d * 0.15, seg=8, rings=6)
		if k < 4:
			sphere("it", "shell_viol2", 0.022, d * 0.19 + V(0, -0.02, 0.03), seg=6, rings=4)
	build_objects()
	export("ink_blob", ao=False)


def scraplump():
	reset(1131)
	part("it")
	kit.R.seed(6)
	sphere("it", "coal", 0.20, (0, 0, 0), seg=9, rings=7)
	for k in range(10):
		d = V(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalized()
		t = d.orthogonal().normalized()
		if k % 3 == 0:
			gear("it", d * 0.18, rnd(0.10, 0.15), 0.04, 10, "brass_dull", tuple(rnd(0, 180) for _ in range(3)))
		elif k % 3 == 1:
			slab("it", "rust", [d * 0.18 - t * 0.16, d * 0.18 + t * 0.16], d, 0.15, 0.03, 0.02)
		else:
			tube("it", "iron", [d * 0.16 - t * 0.20, d * 0.16 + t * 0.20], 0.035, n=7)
	build_objects()
	export("scrap_lump", ao=False)


kit.PAL.update({
	"shell_viol": ((0.190, 0.080, 0.245), 0.60, 0.0, None, 0, 0.0), "shell_viol2": ((0.285, 0.135, 0.330), 0.60, 0.0, None, 0, 0.0), "vein_dim": ((0.30, 0.11, 0.52), 0.40, 0.0, (0.48, 0.16, 0.98), 0.95, 0.0),
	"feeler_red": ((0.46, 0.085, 0.060), 0.60, 0.0, None, 0, 0.0), "coral_red": ((0.60, 0.085, 0.045), 0.80, 0.0, None, 0, 0.0), "blossom": ((0.82, 0.50, 0.48), 0.80, 0.0, None, 0, 0.0),
	"bottle_sea": ((0.075, 0.400, 0.380), 0.12, 0.20, None, 0, 0.0), "ink": ((0.035, 0.022, 0.045), 0.60, 0.0, None, 0, 0.0),
	"ice_dark": ((0.095, 0.080, 0.125), 0.22, 0.20, None, 0, 0.0), "ice_teal2": ((0.040, 0.250, 0.190), 0.22, 0.20, None, 0, 0.0),
	"wax": ((0.300, 0.010, 0.020), 0.15, 0.0, None, 0, 0.0), "wood_polish": ((0.215, 0.085, 0.040), 0.50, 0.0, None, 0, 0.0),
	"mouth_dark": ((0.160, 0.035, 0.060), 0.60, 0.0, None, 0, 0.0), "flesh_orange": ((0.46, 0.185, 0.115), 0.70, 0.0, None, 0, 0.0),
	"flesh_pink": ((0.52, 0.30, 0.29), 0.70, 0.0, None, 0, 0.0), "wick": ((0.66, 0.58, 0.44), 0.95, 0.0, None, 0, 0.0),
	"gash_deep": ((0.09, 0.03, 0.16), 0.55, 0.0, (0.20, 0.06, 0.42), 0.35, 0.0),
	"hull_copper": ((0.46, 0.22, 0.10), 0.62, 0.25, None, 0, 0.0), "tile_skin": ((0.5, 0.4, 0.3), 0.92, 0.0, None, 0, 0.0),
	"pear_gold": ((0.780, 0.500, 0.065), 0.35, 0.0, None, 0, 0.0),
	"pear_skin": ((0.80, 0.52, 0.08), 0.45, 0.0, None, 0, 0.0), "iris_green": ((0.20, 0.26, 0.030), 0.15, 0.0, None, 0, 0.0), "lips": ((0.72, 0.18, 0.13), 0.45, 0.0, None, 0, 0.0), "leaf_twig": ((0.34, 0.20, 0.060), 0.8, 0.0, None, 0, 0.0),
	"leading": ((0.34, 0.215, 0.070), 0.50, 0.30, None, 0, 0.0), "glass_ray": ((0.3, 0.3, 0.3), 0.10, 0.0, (0.10, 0.10, 0.13), 0.30, 0.0), "eye_fish": ((0.62, 0.36, 0.07), 0.15, 0.0, None, 0, 0.0),
	"glass_lens": ((0.20, 0.50, 0.32), 0.10, 0.10, None, 0, 0.0), "lens_heart": ((1.0, 0.86, 0.55), 0.40, 0.0, (1.0, 0.74, 0.36), 0.9, 0.0), "teal_enamel": ((0.020, 0.215, 0.215), 0.45, 0.0, None, 0, 0.0),
	"teal_fold": ((0.045, 0.265, 0.250), 0.92, 0.0, None, 0, 0.0), "polish": ((0.80, 0.74, 0.78), 0.80, 0.0, None, 0, 0.0), "paint_cream": ((0.820, 0.740, 0.560), 0.80, 0.0, None, 0, 0.0),
})
ALL = {"treelobster": treelobster, "kingfisher": kingfisher, "waxseal": waxseal, "drillmole": drillmole, "pursebeast": pursebeast, "spikemine": spikemine, "wickrat": wickrat, "pearpuffer": pearpuffer, "glassray": glassray, "lenslamp": lenslamp, "lenskit": lenskit, "ink_blob": inkblob, "scrap_lump": scraplump}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
