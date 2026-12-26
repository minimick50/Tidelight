"""What the puzzles in the hidden places are made of, what is carried about in them, and the ways in. Front = -Y.
Parts with a name are moved by scripts/explore/puzzle.gd: arm, drum, flame, top, beam, pan_l, pan_r."""
from rooms import *
from pieces5 import flat_wedge


def start(seed):
	reset(seed)
	part("it")
	return "it"


def out(name, ao=0.3, moss=0.0):
	build_objects()
	export(name, ao_dist=ao, moss_k=moss)


ITEMS = {}
def item(*names):
	def f(fn):
		for n in names:
			ITEMS[n] = (fn, n)
		return fn
	return f


# ------------------------------------------------------------------ things that sound
def spiralshell(p, s, body, lip, mouth, turn=0.0):
	"""a whelk standing on its point, with a wide mouth to the front"""
	prof = [(0.0, 0.92), (0.05, 0.90), (0.10, 0.80), (0.12, 0.78), (0.19, 0.68), (0.21, 0.66), (0.29, 0.54), (0.32, 0.51), (0.37, 0.38), (0.33, 0.22), (0.22, 0.08), (0.10, 0.0), (0.0, 0.0)]
	n = 26
	g = []
	for r, z in prof:
		row = []
		for j in range(n):
			a = j * math.tau / n
			k = 1 + 0.07 * math.sin(a * 7 + z * 16) + (0.20 if -2.2 < a - math.tau * 0.75 < 0.4 and z < 0.55 else 0)
			row.append(V(math.cos(a + z * 5.5) * r * k, math.sin(a + z * 5.5) * r * k * 0.92, z) * s)
		g.append(row)
	lay(p, "shell_skin", g, [[body(q / s) for q in row] for row in g], wrap=True, out=lambda q: V(q.x, q.y, 0.05))
	# the mouth
	m = [V(0.02, -0.36, 0.52), V(0.17, -0.41, 0.42), V(0.20, -0.42, 0.26), V(0.12, -0.36, 0.10), V(-0.02, -0.33, 0.08), V(-0.12, -0.36, 0.22), V(-0.10, -0.38, 0.40)]
	m = [V(*q) * s for q in curve([tuple(q) for q in m] + [tuple(m[0])], 20)][:-1]
	c = sum(m, V(0, 0, 0)) / len(m)
	lay(p, "shell_skin", [[c + V(0, 0.10 * s, 0)] * len(m), [c + (q - c) * 0.80 + V(0, 0.03 * s, 0) for q in m]], [[mouth] * len(m), [lip] * len(m)], wrap=True, out=lambda q: V(0, -1, 0))
	for i in range(len(m)):
		a, b = m[i], m[(i + 1) % len(m)]
		tube(p, "shell_lip", [a, b], 0.034 * s, n=6)
	for k in range(5):
		a = 3.4 + k * 0.62
		z = 0.60 - 0.02 * k
		cone(p, "shell_lip", 0.035 * s, 0.10 * s, V(math.cos(a) * 0.30, math.sin(a) * 0.28, z) * s, n=6, rot=rot_to(V(math.cos(a), math.sin(a), 0.5)))


@item("pz_shell")
def pz_shell():
	p = start(3)
	spiralshell(p, 0.95, lambda q: mix((0.74, 0.44, 0.30), (0.84, 0.70, 0.52), step(0.0, 0.5, 0.5 + 0.5 * math.sin(q.z * 26 + math.atan2(q.y, q.x) * 2))), (0.88, 0.62, 0.52), (0.55, 0.22, 0.20))
	out("pz_shell")


@item("pz_conch")
def pz_conch():
	p = start(4)
	at(p, 0, 0, 0.02, 0, lambda: spiralshell(p, 1.05, lambda q: mix((0.10, 0.34, 0.38), (0.42, 0.62, 0.56), step(0.0, 0.5, 0.5 + 0.5 * math.sin(q.z * 24 + math.atan2(q.y, q.x) * 2))), (0.70, 0.78, 0.66), (0.10, 0.22, 0.26)))
	for k in range(6):
		a = k * 1.05
		sphere(p, "eel_glow", 0.030, V(math.cos(a) * 0.30, math.sin(a) * 0.28, 0.72 - 0.05 * k), seg=7, rings=5)
	out("pz_conch")


@item("pz_chime1", "pz_chime2", "pz_chime3", "pz_chime4")
def chime(name):
	i = int(name[-1]) - 1
	p = start(5)
	L, r = (1.45, 1.22, 1.00, 0.80)[i], (0.105, 0.092, 0.080, 0.070)[i]
	z1 = 2.10
	for sx in (-1, 1):
		tube(p, "rope", [V(sx * 0.03, 0, 2.52), V(sx * r * 0.8, 0, z1 - 0.02)], 0.012, n=4)
	lathe(p, "brass", [(r * 0.80, 0.0), (r, 0.0), (r, L), (r * 0.80, L)], (0, 0, z1 - L), n=18, smooth=False)
	for z in (0.10, L - 0.12):
		torus(p, "brass_old", r * 1.03, 0.014, (0, 0, z1 - L + z), seg=18, segr=5)
	tube(p, "rope", [V(0, 0, z1 - L + 0.05), V(0, 0, z1 - L - 0.18)], 0.010, n=4)
	c = V(0, 0, z1 - L - 0.30)
	sphere(p, "timber", 0.075, c + V(0, 0, 0.08), seg=10, rings=7)
	for sx in (-1, 1):
		lay(p, "cloth_skin", [[c + V(-0.10 * (1 - t), 0.005 * sx, -0.34 * t), c + V(0.10 * (1 - t), 0.005 * sx, -0.34 * t)] for t in (0.0, 0.33, 0.66, 1.0)], crisp=lambda a, b: ((0.10, 0.33, 0.33), (0.60, 0.15, 0.09), (0.72, 0.48, 0.14), (0.14, 0.19, 0.30))[i], out=lambda q, sx=sx: V(0, sx, 0))
	out(name)


@item("pz_musicbox")
def pz_musicbox():
	p = start(6)
	at(p, 0, 0, 0, 0, lambda: stool(p, 0.62, 0.30))
	box(p, "timber_red", (0.52, 0.36, 0.24), (0, 0, 0.74), bevel=0.02)
	for sx in (-1, 1):
		for sy in (-1, 1):
			box(p, "brass", (0.06, 0.06, 0.26), (sx * 0.245, sy * 0.165, 0.74), bevel=0.01)
	at(p, 0, 0.17, 0.87, 0, lambda: turned(p, Matrix.Rotation(math.radians(-62), 4, 'X'), lambda: (box(p, "timber_red", (0.52, 0.03, 0.34), (0, 0, 0.17), bevel=0.01), picture(p, (0, -0.02, 0.17), (0, -1, 0), 0.42, 0.24, lambda u, v: (0.10, 0.32, 0.36) if v < 0.35 + 0.05 * math.sin(u * 20) else ((0.75, 0.50, 0.14) if (u - 0.7) ** 2 + (v - 0.72) ** 2 < 0.02 else (0.55, 0.66, 0.62))))))
	cyl(p, "brass", 0.075, 0.36, (-0.18, -0.02, 0.88), n=14, rot=(0, 90, 0))
	for k in range(26):
		a, x = rnd(0.2, 2.9), rnd(-0.15, 0.15)
		sphere(p, "brass_old", 0.009, (x, -0.02 - math.cos(a) * 0.078, 0.88 + math.sin(a) * 0.078), seg=5, rings=4)
	for k in range(9):
		box(p, "steel", (0.026, 0.13, 0.008), (-0.15 + 0.037 * k, -0.115, 0.875), bevel=0.0)
	tube(p, "brass", [V(0.26, 0, 0.76), V(0.35, 0, 0.76), V(0.35, 0, 0.90), V(0.43, 0, 0.90)], 0.014, n=6)
	sphere(p, "timber", 0.032, (0.45, 0, 0.90), seg=9, rings=7)
	out("pz_musicbox")


@item("pz_handbell")
def pz_handbell():
	p = start(7)
	lathe(p, "bell_green", [(0.0, 0.50), (0.05, 0.50), (0.10, 0.47), (0.13, 0.40), (0.155, 0.24), (0.21, 0.10), (0.27, 0.02), (0.27, 0.0), (0.23, 0.0), (0.18, 0.10), (0.0, 0.40)], (0, 0, 0.0), n=22, smooth=False)
	for z, r in ((0.09, 0.225), (0.36, 0.145)):
		torus(p, "brass_old", r, 0.012, (0, 0, z), seg=22, segr=5)
	lathe(p, "wood_teal", [(0.0, 0.0), (0.035, 0.0), (0.045, 0.06), (0.030, 0.14), (0.045, 0.24), (0.030, 0.30), (0.0, 0.31)], (0, 0, 0.49), n=12, smooth=False)
	for k in range(4):
		a = k * 1.7
		sphere(p, "barnacle", 0.025, V(math.cos(a) * 0.17, math.sin(a) * 0.17, 0.18), scale=(1, 1, 0.8), seg=7, rings=5)
	out("pz_handbell")


@item("pz_bellrope")
def pz_bellrope():
	p = start(8)
	rope(p, [(0.02 * math.sin(i), 0.02 * math.cos(i * 1.3), 3.2 - 0.20 * i) for i in range(11)], 0.035, "rope")
	torus(p, "brass", 0.12, 0.020, (0, 0, 1.05), rot=(90, 0, 0), seg=20, segr=6)
	for k in range(9):
		a = k * math.tau / 9
		tube(p, "cloth_gold", [V(math.cos(a) * 0.03, math.sin(a) * 0.03, 1.32), V(math.cos(a) * 0.07, math.sin(a) * 0.07, 1.20), V(math.cos(a) * 0.05, math.sin(a) * 0.05, 1.14)], [0.018, 0.018, 0.006], n=4)
	sphere(p, "quilt_a", 0.07, (0, 0, 1.36), scale=(1, 1, 1.2), seg=10, rings=7)
	out("pz_bellrope")


@item("pz_frog")
def pz_frog():
	"""a frog in a jar, because it likes the jar"""
	p = start(9)
	lathe(p, "glass_cold", [(0.0, 0.0), (0.30, 0.0), (0.32, 0.04), (0.32, 0.36), (0.27, 0.42), (0.29, 0.46), (0.26, 0.46), (0.24, 0.42), (0.29, 0.35), (0.29, 0.05), (0.0, 0.03)], (0, 0, 0), n=22)
	torus(p, "rope", 0.285, 0.020, (0, 0, 0.42), seg=20, segr=5)
	c = V(0, -0.02, 0.44)
	def green(q):
		d = q.z
		return mix((0.66, 0.68, 0.36), mix((0.22, 0.38, 0.10), (0.12, 0.24, 0.07), step(0.1, 0.4, fbm(q, 7))), step(-0.04, 0.05, d))
	def blob(o, sx, sy, sz):
		g = [[V(math.cos(b) * math.sin(a) * sx, math.sin(b) * math.sin(a) * sy, math.cos(a) * sz) for b in [j * math.tau / 18 for j in range(18)]] for a in [0.02 + (math.pi - 0.04) * i / 11 for i in range(12)]]
		lay(p, "shell_skin", [[o + q for q in r] for r in g], [[green(q) for q in r] for r in g], wrap=True, caps=True, out=lambda q: q - o)
	blob(c + V(0, 0.06, 0.02), 0.20, 0.22, 0.14)
	blob(c + V(0, -0.12, 0.08), 0.17, 0.14, 0.11)
	for sx in (-1, 1):
		blob(c + V(sx * 0.10, -0.13, 0.17), 0.055, 0.055, 0.055)
		sphere(p, "sail_amber", 0.040, c + V(sx * 0.115, -0.165, 0.18), seg=9, rings=7)
		sphere(p, "eye_dark", 1.0, c + V(sx * 0.122, -0.198, 0.18), scale=(0.022, 0.012, 0.014), seg=8, rings=5)
		tube(p, "leaf_green", [c + V(sx * 0.13, -0.06, 0.0), c + V(sx * 0.20, -0.18, -0.02), c + V(sx * 0.17, -0.26, -0.03)], [0.04, 0.03, 0.022], n=6, tint=0.7)
		tube(p, "leaf_green", [c + V(sx * 0.16, 0.12, 0.0), c + V(sx * 0.27, 0.02, 0.03), c + V(sx * 0.24, 0.16, -0.02)], [0.06, 0.05, 0.03], n=7, tint=0.7)
	tube(p, "timber_dark", [c + V(-0.11, -0.235, 0.055), c + V(0, -0.262, 0.045), c + V(0.11, -0.235, 0.055)], 0.007, n=4)
	sphere(p, "cream", 1.0, c + V(0, -0.20, -0.005), scale=(0.11, 0.06, 0.05), seg=10, rings=6, tint=0.95)
	out("pz_frog")


@item("pz_pipes")
def pz_pipes():
	p = start(10)
	tube(p, "wood_dark", [V(0, 0, 0), V(0.02, 0, 0.55), V(-0.01, 0, 0.98)], [0.045, 0.040, 0.035], n=8)
	for k in range(3):
		a = math.radians(90 + 120 * k)
		tube(p, "wood_dark", [V(0, 0, 0.20), V(math.cos(a) * 0.22, math.sin(a) * 0.22, 0.0)], 0.030, n=6)
	for k in range(6):
		x = -0.225 + 0.09 * k
		L = 0.52 - 0.055 * k
		tube(p, "straw_reed", [V(x, -0.03, 1.24), V(x, -0.03, 1.24 - L)], 0.042, n=9, tint=1.15)
		cyl(p, "coal", 0.030, 0.006, (x, -0.03, 1.238), n=9)
	for z in (1.12, 1.00):
		beam(p, V(-0.29, -0.075, z), V(0.29 if z > 1.05 else 0.10, -0.075, z), 0.03, 0.045, "wood")
	out("pz_pipes")


def candlestand(name, mat, tint):
	p = start(11)
	lathe(p, "iron", [(0.0, 0.0), (0.26, 0.0), (0.26, 0.04), (0.08, 0.10), (0.05, 0.16), (0.045, 0.70), (0.09, 0.76), (0.045, 0.82), (0.045, 1.02), (0.17, 1.08), (0.18, 1.14), (0.0, 1.12)], (0, 0, 0), n=16, smooth=False, tint=1.7)
	cyl(p, mat, 0.085, 0.46, (0, 0, 1.12), n=14, tint=tint)
	for k in range(6):
		a = k * 1.13
		tube(p, mat, [V(math.cos(a) * 0.082, math.sin(a) * 0.082, 1.57), V(math.cos(a) * 0.10, math.sin(a) * 0.10, 1.42 - 0.05 * (k % 3)), V(math.cos(a) * 0.09, math.sin(a) * 0.09, 1.32 - 0.05 * (k % 3))], [0.020, 0.022, 0.026], n=5, tint=tint)
	tube(p, "coal", [V(0, 0, 1.57), V(0.005, 0, 1.63)], 0.008, n=4)
	part("flame", "it", (0, 0, 1.62))
	lathe("flame", "flame", [(0.0, 0.0), (0.040, 0.035), (0.050, 0.08), (0.030, 0.16), (0.0, 0.24)], (0, 0, 1.61), n=10)
	out(name)


@item("pz_candle_green", "pz_candle_blue", "pz_candle_yellow", "pz_candle_red")
def candles(name):
	k = name.split("_")[-1]
	candlestand(name, {"green": "leaf_green", "blue": "quilt_b", "yellow": "sail_amber", "red": "quilt_a"}[k], {"green": 1.7, "blue": 2.2, "yellow": 1.25, "red": 1.7}[k])


# ------------------------------------------------------------------ things that turn
@item("pz_fish")
def pz_fish():
	"""a stone fish standing on its tail, spitting forward"""
	p = start(12)
	lathe(p, "marble_warm", [(0.0, 0.0), (0.46, 0.0), (0.46, 0.12), (0.36, 0.18), (0.34, 0.50), (0.42, 0.56), (0.42, 0.66), (0.0, 0.66)], (0, 0, 0), n=18, smooth=False)
	line = [(0.0, 0.10, 0.70), (0.0, 0.26, 0.92), (0.0, 0.22, 1.20), (0.0, 0.05, 1.42), (0.0, -0.20, 1.48), (0.0, -0.36, 1.42)]
	sk = Skin([(x, y, z, w, w * 0.9, w) for (x, y, z), w in zip(line, (0.10, 0.20, 0.27, 0.27, 0.21, 0.12))], up=(1, 0, 0))
	sk.lay(p, "shell_skin", lambda q, u, a, *r: mix((0.60, 0.55, 0.46), (0.30, 0.42, 0.40), step(0.35, 0.65, 0.5 + 0.5 * math.sin(u * 40) * math.sin(a * 8))), 34, 20, caps=True)
	for sx in (-1, 1):
		slab(p, "marble_warm", [V(sx * 0.12, 0.18, 0.74), V(sx * 0.30, 0.30, 0.70), V(sx * 0.42, 0.42, 0.80)], (0, -0.4, 1), [0.10, 0.22, 0.06], 0.05, 0.0, 0.9)
		slab(p, "marble_warm", [V(sx * 0.22, 0.06, 1.22), V(sx * 0.42, 0.12, 1.12), V(sx * 0.52, 0.22, 1.02)], (0, -1, 0.3), [0.16, 0.22, 0.05], 0.04, 0.0, 0.95)
		sphere(p, "sail_amber", 0.050, (sx * 0.17, -0.22, 1.56), seg=10, rings=7)
		sphere(p, "eye_dark", 0.024, (sx * 0.205, -0.245, 1.57), seg=7, rings=5)
	slab(p, "marble_warm", [V(0, 0.36, 1.10), V(0, 0.32, 1.44), V(0, 0.08, 1.74), V(0, -0.10, 1.76)], (1, 0, 0), [0.10, 0.24, 0.22, 0.05], 0.05, 0.0, 0.95)
	torus(p, "marble_warm", 0.085, 0.040, (0, -0.42, 1.40), rot=(80, 0, 0), seg=16, segr=7)
	cyl(p, "coal", 0.06, 0.01, (0, -0.43, 1.40), n=12, rot=(80, 0, 0))
	out("pz_fish", 0.4)


@item("pz_keeper")
def pz_keeper():
	"""a stone keeper holding a lamp out in front of him"""
	p = start(13)
	cyl(p, "ruin_pale", 0.46, 0.16, (0, 0, 0), n=16, bevel=0.03, tint=0.9)
	stone = lambda q: mix((0.50, 0.45, 0.37), (0.36, 0.33, 0.29), step(-0.2, 0.3, fbm(q, 3.0)))
	robe(p, [(0.44, 0.14), (0.40, 0.40), (0.34, 0.80), (0.31, 1.10), (0.33, 1.32), (0.20, 1.46), (0.0, 1.50)], lambda u, v: stone(V(u * 4, v * 3, 1.0)), 9, 0.035, 1.0, 0.86, nu=44)
	sphere(p, "ruin_pale", 0.17, (0, -0.05, 1.60), seg=14, rings=10)
	lathe(p, "ruin_pale", [(0.27, 0.0), (0.28, 0.03), (0.17, 0.06), (0.155, 0.17), (0.0, 0.20)], (0, -0.04, 1.66), n=18, smooth=False, tint=0.92)
	robe(p, [(0.15, 1.56), (0.19, 1.44), (0.13, 1.26), (0.03, 1.12)], lambda u, v: (0.62, 0.57, 0.48), 5, 0.02, 0.95, 0.75, c=(0, -0.14, 0), nu=24)
	sphere(p, "ruin_pale", 0.035, (0, -0.225, 1.60), scale=(0.9, 1.2, 1.1), seg=8, rings=6)
	for sx in (-1, 1):
		tube(p, "ruin_pale", [V(sx * 0.27, -0.02, 1.32), V(sx * 0.33, -0.22, 1.16), V(sx * 0.14, -0.50, 1.24), V(sx * 0.05, -0.58, 1.28)], [0.105, 0.095, 0.075, 0.055], n=9, tint=0.95)
		sphere(p, "coal", 0.014, (sx * 0.06, -0.205, 1.64), seg=6, rings=4)
	c = lantern_big(p, V(0, -0.60, 1.42), 1.55)
	out("pz_keeper", 0.4)


def drum(name, faces):
	"""a wheel on its side between two posts, with a picture on each quarter of it"""
	p = start(14)
	box(p, "timber_dark", (0.92, 0.52, 0.12), (0, 0, 0.06), bevel=0.02)
	for sx in (-1, 1):
		box(p, "timber", (0.10, 0.34, 1.02), (sx * 0.38, 0, 0.60), bevel=0.02)
		cyl(p, "brass", 0.085, 0.06, (sx * 0.43 - 0.03, 0, 0.92), n=14, rot=(0, 90, 0))
	part("drum", "it", (0, 0, 0.92))
	c = V(0, 0, 0.92)
	for k in range(4):
		# the picture that counts looks straight up at the camera; a quarter turn brings the next one round
		M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(46 - 90 * k), 4, 'X')
		def face(k=k):
			box("drum", "timber", (0.60, 0.50, 0.05), (0, 0, 0.245), bevel=0.015, tint=0.9)
			box("drum", "slate_board" if name == "pz_moonwheel" else "paint_cream", (0.50, 0.42, 0.02), (0, 0, 0.275), bevel=0.0)
			faces[k]("drum")
			for sx in (-1, 1):
				for sy in (-1, 1):
					sphere("drum", "brass", 0.024, (sx * 0.265, sy * 0.215, 0.272), seg=7, rings=5)
		turned("drum", M, face)
	for sx in (-1, 1):
		cyl("drum", "brass_old", 0.33, 0.03, c + V(sx * 0.31 - 0.015, 0, 0), n=20, rot=(0, 90, 0))
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		tube("drum", "brass", [c + V(0.30, math.cos(a) * 0.30, math.sin(a) * 0.30), c + V(0.30, math.cos(a) * 0.42, math.sin(a) * 0.42)], 0.020, n=6)
	out(name)


@item("pz_wheel")
def pz_wheel():
	z = 0.295
	def skull_(p):
		sphere(p, "timber_dark", 1.0, (0, 0.03, z), scale=(0.12, 0.11, 0.030), seg=14, rings=7)
		box(p, "timber_dark", (0.11, 0.08, 0.035), (0, -0.09, z), bevel=0.01)
		for sx in (-1, 1):
			sphere(p, "paint_cream", 1.0, (sx * 0.048, 0.025, z + 0.024), scale=(0.030, 0.034, 0.010), seg=9, rings=5)
	def anchor_(p):
		tube(p, "quilt_b", [V(0, 0.12, z), V(0, -0.13, z)], 0.018, n=6)
		torus(p, "quilt_b", 0.035, 0.012, (0, 0.15, z), seg=12, segr=5)
		tube(p, "quilt_b", [V(-0.08, 0.07, z), V(0.08, 0.07, z)], 0.015, n=6)
		tube(p, "quilt_b", [V(math.sin(a) * 0.13, -0.01 - math.cos(a) * 0.12, z) for a in [math.radians(-80 + 16 * i) for i in range(11)]], 0.018, n=6)
		for sx in (-1, 1):
			cone(p, "quilt_b", 0.035, 0.07, (sx * 0.128, -0.045, z), n=5, rot=(-90, 0, 0))
	def flame_(p):
		poly_prism(p, "roof_red", [(0.0, 0.17), (0.05, 0.07), (0.10, 0.04), (0.11, -0.06), (0.06, -0.14), (-0.06, -0.14), (-0.11, -0.05), (-0.08, 0.05), (-0.05, 0.02)], 0.025, (0, 0, z - 0.012), bevel=0.0)
		poly_prism(p, "sail_amber", [(0.0, 0.05), (0.05, -0.04), (0.03, -0.12), (-0.03, -0.12), (-0.05, -0.03)], 0.034, (0, 0, z - 0.012), bevel=0.0)
	def crown_(p):
		poly_prism(p, "brass", [(-0.13, -0.10), (0.13, -0.10), (0.16, 0.09), (0.07, 0.00), (0.0, 0.13), (-0.07, 0.00), (-0.16, 0.09)], 0.03, (0, 0, z - 0.012), bevel=0.0)
		for x, y in ((-0.16, 0.10), (0, 0.14), (0.16, 0.10)):
			sphere(p, "quilt_a", 0.022, (x, y, z), seg=7, rings=5)
	drum("pz_wheel", [skull_, anchor_, flame_, crown_])


@item("pz_moonwheel")
def pz_moonwheel():
	def moon_(ph):
		def f(p):
			torus(p, "brass", 0.165, 0.012, (0, 0, 0.29), seg=26, segr=5)
			if ph > 0:
				flat_moon(p, (0, 0, 0.286), 0.145, ph, 0.012, False)
			for a, r in ((0.5, 0.205), (2.4, 0.21), (3.9, 0.20), (5.6, 0.21)):
				sphere(p, "brass", 0.010, (math.cos(a) * r * 1.05, math.sin(a) * r * 0.92, 0.288), seg=5, rings=4)
		return f
	drum("pz_moonwheel", [moon_(0.0), moon_(0.24), moon_(0.5), moon_(1.0)])


# ------------------------------------------------------------------ things that are worked
@item("pz_pump")
def pz_pump():
	p = start(15)
	at(p, 0, 0, 0, 0, lambda: barrel_on(p, (0, 0, 0), 0.95))
	lathe(p, "iron", [(0.13, 0.66), (0.13, 1.10), (0.17, 1.14), (0.17, 1.20), (0.0, 1.20)], (0, 0, 0), n=14, smooth=False, tint=1.8)
	tube(p, "iron", [V(0, -0.08, 0.98), V(0, -0.30, 0.96), V(0, -0.38, 0.84)], [0.07, 0.06, 0.065], n=9, tint=1.8)
	box(p, "timber", (0.09, 0.14, 0.42), (0, 0.17, 1.24), bevel=0.015)
	part("arm", "it", (0, 0.17, 1.38))
	tube("arm", "timber", [V(0, 0.92, 1.30), V(0, 0.17, 1.38), V(0, -0.10, 1.40)], [0.030, 0.040, 0.030], n=8)
	tube("arm", "steel", [V(0, 0.0, 1.40), V(0, 0.0, 1.16)], 0.018, n=6)
	tube("arm", "timber_red", [V(-0.26, 0.90, 1.30), V(0.26, 0.90, 1.30)], 0.035, n=8)
	cyl("arm", "brass", 0.05, 0.14, (-0.07, 0.17, 1.38), n=12, rot=(0, 90, 0))
	out("pz_pump")


@item("pz_winch")
def pz_winch():
	p = start(16)
	for sx in (-1, 1):
		for sy in (-1, 1):
			beam(p, V(sx * 0.36, sy * 0.30, 0.0), V(sx * 0.36, sy * 0.06, 0.92), 0.10, 0.10, "timber", (0, 1, 0))
		beam(p, V(sx * 0.36, -0.34, 0.05), V(sx * 0.36, 0.34, 0.05), 0.12, 0.10, "timber_dark")
	beam(p, V(-0.42, 0.24, 0.16), V(0.42, 0.24, 0.16), 0.08, 0.08, "timber_dark")
	part("arm", "it", (0, 0, 0.78))
	cyl("arm", "wood", 0.15, 0.60, (-0.30, 0, 0.78), n=14, rot=(0, 90, 0))
	for k in range(9):
		torus("arm", "rope", 0.165, 0.030, (-0.24 + 0.06 * k, 0, 0.78), rot=(0, 90, 0), seg=14, segr=5)
	gear("arm", (0.31, 0, 0.78), 0.24, 0.05, 16, "brass_old", rot=(0, 90, 0))
	cyl("arm", "iron", 0.035, 1.06, (-0.53, 0, 0.78), n=8, rot=(0, 90, 0), tint=1.8)
	for sx in (-1, 1):
		tube("arm", "iron", [V(sx * 0.52, 0, 0.78), V(sx * 0.52, 0.0, 0.78 + sx * 0.32), V(sx * 0.74, 0.0, 0.78 + sx * 0.32)], 0.024, n=6, tint=1.8)
		tube("arm", "timber_red", [V(sx * 0.56, 0, 0.78 + sx * 0.32), V(sx * 0.74, 0, 0.78 + sx * 0.32)], 0.038, n=8)
	out("pz_winch")


@item("pz_plate")
def pz_plate():
	p = start(17)
	for k in range(12):
		a0, a1 = k * math.tau / 12, (k + 1) * math.tau / 12
		flat_wedge(p, "lh_warm", 0.66, 0.92, a0 + 0.02, a1 - 0.02, 0.16, (0, 0, 0.09), bev=0.02, tint=rnd(0.8, 1.05))
	part("top", "it", (0, 0, 0.1))
	cyl("top", "lh_cream", 0.63, 0.16, (0, 0, 0.0), n=26, bevel=0.025)
	torus("top", "brass", 0.46, 0.022, (0, 0, 0.165), seg=30, segr=5)
	for k in range(8):
		a = k * math.tau / 8
		box("top", "brass", (0.12, 0.030, 0.02), (math.cos(a) * 0.28, math.sin(a) * 0.28, 0.165), (0, 0, math.degrees(a)), bevel=0.0)
	out("pz_plate")


@item("pz_gate")
def pz_gate():
	p = start(18)
	for k in range(8):
		x = -0.88 + 0.251 * k
		tube(p, "iron", [V(x, 0, 0.06), V(x, 0, 1.94)], 0.032, n=7, tint=1.7)
		cone(p, "iron", 0.045, 0.14, (x, 0, 0.09), n=6, rot=(180, 0, 0), tint=1.7)
	for z in (0.36, 0.88, 1.40, 1.86):
		box(p, "iron", (1.86, 0.05, 0.075), (0, 0, z), bevel=0.01, tint=1.5)
		for k in range(8):
			sphere(p, "brass_old", 0.026, (-0.88 + 0.251 * k, -0.04, z), seg=6, rings=4)
	out("pz_gate")


@item("pz_lever")
def pz_lever():
	p = start(19)
	box(p, "timber_dark", (0.62, 0.80, 0.16), (0, 0, 0.08), bevel=0.02)
	for sx in (-1, 1):
		pts = [V(sx * 0.12, math.sin(a) * 0.40, 0.16 + math.cos(a) * 0.40) for a in [math.radians(-80 + 16 * i) for i in range(11)]]
		for i in range(10):
			beam(p, pts[i], pts[i + 1], 0.06, 0.07, "brass_old", (sx, 0, 0))
		box(p, "timber", (0.09, 0.74, 0.10), (sx * 0.22, 0, 0.20), bevel=0.015)
	box(p, "slate_board", (0.50, 0.03, 0.20), (0, -0.42, 0.24), (-20, 0, 0), bevel=0.0)
	box(p, "timber", (0.56, 0.04, 0.26), (0, -0.40, 0.235), (-20, 0, 0), bevel=0.012)
	box(p, "slate_board", (0.48, 0.02, 0.18), (0, -0.432, 0.245), (-20, 0, 0), bevel=0.0)
	for k in range(6):
		tube(p, "cream", [V(-0.17 + 0.065 * k, -0.448, 0.215), V(-0.155 + 0.065 * k, -0.450, 0.275)], 0.008, n=3)
	part("arm", "it", (0, 0, 0.20))
	tube("arm", "iron", [V(0, 0, 0.16), V(0, 0, 1.18)], [0.045, 0.030], n=8, tint=1.8)
	tube("arm", "timber_red", [V(0, 0, 1.12), V(0, 0, 1.46)], [0.045, 0.052], n=10)
	sphere("arm", "brass", 0.066, (0, 0, 1.50), seg=11, rings=8)
	cyl("arm", "brass", 0.07, 0.30, (-0.15, 0, 0.20), n=12, rot=(0, 90, 0))
	out("pz_lever")


@item("pz_valve")
def pz_valve():
	p = start(20)
	tube(p, "brass", [V(0, 0.30, 0.10), V(0, 0.10, 0.10), V(0, 0.0, 0.22), V(0, 0, 0.72)], 0.085, n=12)
	for z in (0.30, 0.62):
		torus(p, "brass_old", 0.105, 0.028, (0, 0, z), seg=16, segr=6)
	sphere(p, "brass", 0.15, (0, 0, 0.82), seg=14, rings=10)
	tube(p, "brass_old", [V(0, -0.10, 0.82), V(0, -0.28, 0.82)], 0.045, n=10)
	# a round plate behind it: green at the top for open, red at the side for shut
	cyl(p, "cream", 0.40, 0.03, (0, -0.17, 0.82), n=28, rot=(90, 0, 0))
	torus(p, "brass", 0.41, 0.022, (0, -0.19, 0.82), rot=(90, 0, 0), seg=30, segr=5)
	sphere(p, "leaf_green", 1.0, (0, -0.205, 1.13), scale=(0.075, 0.02, 0.075), seg=10, rings=6, tint=1.8)
	sphere(p, "quilt_a", 1.0, (-0.31, -0.205, 0.82), scale=(0.075, 0.02, 0.075), seg=10, rings=6, tint=1.6)
	part("arm", "it", (0, -0.28, 0.82))
	torus("arm", "timber_red", 0.20, 0.032, (0, -0.28, 0.82), rot=(90, 0, 0), seg=24, segr=7)
	for k in range(4):
		a = k * math.pi / 2 + math.pi / 4
		tube("arm", "iron", [V(0, -0.28, 0.82), V(math.cos(a) * 0.19, -0.28, 0.82 + math.sin(a) * 0.19)], 0.018, n=6, tint=1.8)
	sphere("arm", "brass", 0.05, (0, -0.30, 0.82), seg=10, rings=7)
	slab("arm", "brass", [V(0, -0.31, 0.98), V(0, -0.31, 1.22), V(0, -0.31, 1.34)], (0, -1, 0), [0.07, 0.13, 0.01], 0.035, 0.0, 1.3)
	out("pz_valve")


@item("pz_scales")
def pz_scales():
	p = start(21)
	lathe(p, "timber", [(0.0, 0.0), (0.42, 0.0), (0.42, 0.10), (0.20, 0.18), (0.10, 0.26), (0.085, 1.70), (0.12, 1.78), (0.07, 1.86), (0.0, 2.02)], (0, 0, 0), n=16, smooth=False)
	for z in (0.30, 1.0, 1.66):
		torus(p, "brass", 0.105, 0.020, (0, 0, z), seg=16, segr=5)
	part("beam", "it", (0, -0.02, 1.92))
	tube("beam", "brass", [V(-0.95, -0.02, 1.90), V(-0.40, -0.02, 1.97), V(0, -0.02, 2.00), V(0.40, -0.02, 1.97), V(0.95, -0.02, 1.90)], [0.026, 0.040, 0.055, 0.040, 0.026], n=9)
	sphere("beam", "brass", 0.085, (0, -0.02, 1.97), seg=12, rings=8)
	slab("beam", "brass_old", [V(0, -0.08, 1.90), V(0, -0.08, 1.45), V(0, -0.08, 1.38)], (0, -1, 0), [0.06, 0.03, 0.005], 0.02, 0.0, 1.0)
	for nm, sx in (("pan_l", -1), ("pan_r", 1)):
		part(nm, "beam", (sx * 0.95, -0.02, 1.90))
		c = V(sx * 0.95, -0.02, 0.86)
		for k in range(3):
			a = math.radians(90 + 120 * k)
			tube(nm, "brass_old", [V(sx * 0.95, -0.02, 1.90), c + V(math.cos(a) * 0.40, math.sin(a) * 0.40, 0.05)], 0.012, n=4)
		lathe(nm, "brass", [(0.0, -0.06), (0.20, -0.055), (0.36, -0.01), (0.43, 0.06), (0.41, 0.07), (0.34, 0.01), (0.19, -0.03), (0.0, -0.035)], c, n=26, smooth=False)
	c = V(-0.95, -0.02, 0.86)
	lathe("pan_l", "iron", [(0.0, -0.02), (0.14, 0.0), (0.21, 0.10), (0.20, 0.22), (0.11, 0.36), (0.07, 0.46), (0.0, 0.48)], c, n=18, tint=2.0)
	tube("pan_l", "iron", [c + V(0, 0, 0.46), c + V(0.03, 0, 0.58)], 0.016, n=5, tint=2.0)
	# a 7, in chalk
	tube("pan_l", "cream", [c + V(-0.055, -0.205, 0.215), c + V(0.055, -0.205, 0.215), c + V(-0.01, -0.222, 0.08)], 0.013, n=4)
	out("pz_scales")


# ------------------------------------------------------------------ things that are carried, and where they go
@item("th_egg")
def th_egg():
	p = start(22)
	spots_ = [V(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalized() for _ in range(38)]
	def col(q):
		d = (q - V(0, 0, 0.22)).normalized()
		return (0.24, 0.17, 0.12) if any(d.dot(s) > 0.972 + 0.02 * math.sin(i) for i, s in enumerate(spots_)) else (0.56, 0.66, 0.60)
	prof = [(0.004, 0.0), (0.10, 0.02), (0.165, 0.10), (0.18, 0.20), (0.15, 0.32), (0.09, 0.41), (0.004, 0.45)]
	pr = curve(prof, 20)
	g = [[V(math.cos(j * math.tau / 28) * r, math.sin(j * math.tau / 28) * r, z) for j in range(28)] for r, z in pr]
	lay(p, "shell_skin", g, [[col(q) for q in row] for row in g], wrap=True, caps=True, out=lambda q: V(q.x, q.y, q.z - 0.22))
	out("th_egg")


@item("th_gear")
def th_gear():
	p = start(23)
	gear(p, (0, 0, 0.05), 0.40, 0.11, 18, "brass", rot=(0, 0, 0), spokes=5)
	torus(p, "brass_old", 0.105, 0.030, (0, 0, 0.11), seg=16, segr=6)
	out("th_gear")


@item("th_log")
def th_log():
	p = start(24)
	trunk(p, [(-0.40, 0, 0.12, 0.115, 0.115, 0.115), (0.0, 0.02, 0.13, 0.125, 0.125, 0.125), (0.40, 0, 0.12, 0.110, 0.110, 0.110)], 0.4, 5, 0.10, 14, 16, 0.2)
	for sx in (-1, 1):
		cyl(p, "wood_pale", 0.100, 0.012, (sx * 0.405 - 0.006, 0, 0.12), n=16, rot=(0, 90, 0))
		for r in (0.03, 0.06):
			torus(p, "wood", r, 0.004, (sx * 0.413, 0, 0.12), rot=(0, 90, 0), seg=16, segr=3)
	tube(p, "wood_dark", [V(0.12, 0.05, 0.22), V(0.17, 0.09, 0.33)], [0.035, 0.022], n=6)
	sphere(p, "snow_pack", 1.0, (-0.10, 0, 0.225), scale=(0.24, 0.08, 0.035), seg=12, rings=6)
	out("th_log")


@item("th_tooth")
def th_tooth():
	p = start(25)
	poly_prism(p, "bone", [(0.0, 0.52), (0.09, 0.34), (0.16, 0.18), (0.25, 0.06), (0.22, 0.0), (0.08, 0.05), (-0.08, 0.05), (-0.22, 0.0), (-0.25, 0.06), (-0.17, 0.16), (-0.10, 0.32)], 0.11, (0, 0.055, 0.02), rot=(90, 0, 0), bevel=0.025)
	poly_prism(p, "timber_dark", [(0.21, 0.10), (0.25, 0.05), (0.22, -0.01), (0.08, 0.04), (-0.08, 0.04), (-0.22, -0.01), (-0.25, 0.05), (-0.20, 0.10), (-0.08, 0.13), (0.08, 0.13)], 0.13, (0, 0.065, 0.02), rot=(90, 0, 0), bevel=0.02)
	out("th_tooth")


@item("th_horn")
def th_horn():
	p = start(26)
	n = 40
	for ph in (0.0, 2.1, 4.2):
		pts = [V(-0.70 + 1.45 * i / n, math.cos(ph + i * 0.62) * 0.030 * (1 - i / n), 0.09 + math.sin(ph + i * 0.62) * 0.030 * (1 - i / n)) for i in range(n + 1)]
		tube(p, "bone", pts, [0.055 * (1 - 0.92 * i / n) for i in range(n + 1)], n=6)
	torus(p, "brass", 0.085, 0.022, (-0.66, 0, 0.09), rot=(0, 90, 0), seg=16, segr=6)
	out("th_horn")


@item("th_sack")
def th_sack():
	p = start(27)
	sack(p, 0, 0, 0.92)
	out("th_sack")


@item("so_nest")
def so_nest():
	p = start(28)
	for k in range(150):
		a = rnd(0, math.tau)
		t = rnd(0, 1)
		r = 0.30 + 0.17 * t
		z = 0.03 + 0.24 * t * t + rnd(-0.02, 0.03)
		b = a + rnd(0.45, 0.95)
		q0, q1 = V(math.cos(a) * r, math.sin(a) * r, z), V(math.cos(b) * (r + rnd(-0.05, 0.05)), math.sin(b) * r, z + rnd(-0.05, 0.06))
		m = (q0 + q1) / 2
		m = V(m.x, m.y, 0).normalized() * r * 1.02 + V(0, 0, (q0.z + q1.z) / 2)
		tube(p, "straw_reed" if k % 4 else "wood_dark", [q0, m, q1], 0.014, n=4, tint=rnd(0.6, 1.15))
	sphere(p, "leaf_green", 1.0, (0, 0, 0.10), scale=(0.32, 0.32, 0.09), seg=16, rings=7, bump=0.12, tint=0.8)
	for k in range(5):
		feather(p, rnd(-0.22, 0.22), rnd(-0.22, 0.22), rnd(0, 6.28), 0.20, 0.20)
	out("so_nest")


@item("so_axle")
def so_axle():
	p = start(29)
	box(p, "timber_dark", (0.46, 0.34, 0.08), (0, 0.10, 0.04), bevel=0.02)
	box(p, "timber", (0.15, 0.15, 1.36), (0, 0.14, 0.72), bevel=0.02)
	box(p, "brass_old", (0.18, 0.18, 0.08), (0, 0.14, 1.36), bevel=0.015)
	torus(p, "cream", 0.40, 0.010, (0, 0.055, 1.05), rot=(90, 0, 0), seg=30, segr=4)
	tube(p, "brass", [V(0, 0.08, 1.05), V(0, -0.26, 1.05)], 0.045, n=10)
	sphere(p, "brass", 0.055, (0, -0.27, 1.05), seg=10, rings=7)
	out("so_axle")


@item("so_plinth")
def so_plinth():
	p = start(30)
	box(p, "timber_gold", (0.76, 0.66, 0.12), (0, 0, 0.06), bevel=0.025)
	box(p, "timber_gold", (0.60, 0.50, 0.70), (0, 0, 0.46), bevel=0.02, tint=0.9)
	box(p, "plank_teal", (0.46, 0.02, 0.52), (0, -0.255, 0.46), bevel=0.0)
	box(p, "timber_gold", (0.74, 0.64, 0.10), (0, 0, 0.86), bevel=0.025)
	sphere(p, "quilt_a", 1.0, (0, 0, 0.92), scale=(0.31, 0.26, 0.07), seg=18, rings=8, tint=1.2)
	box(p, "brass", (0.34, 0.02, 0.12), (0, -0.275, 0.60), bevel=0.0)
	for k in range(2):
		box(p, "timber_dark", (0.26, 0.012, 0.014), (0, -0.288, 0.62 - 0.045 * k), bevel=0.0)
	for sx in (-1, 1):
		for sy in (-1, 1):
			sphere(p, "brass", 0.035, (sx * 0.33, sy * 0.28, 0.94), seg=8, rings=6)
	out("so_plinth")


# ------------------------------------------------------------------ the ways in, and the spot marked with a cross
@item("pl_cave")
def pl_cave():
	p = start(31)
	R_ = 1.05
	# a hollow that looks up towards the camera, dark inside, with a lintel of columns lying across the back of it
	gd = [[V(math.cos(math.radians(a)) * R_ * k, -0.30 + 1.05 * math.sin(math.radians(a)) ** 1.0 * 0.62 * k + 0.55 * (1 - k), max(0.02, math.sin(math.radians(a)) * 1.45 * k + 0.02)) for a in range(0, 181, 12)] for k in (1.06, 0.75, 0.4, 0.03)]
	lay(p, "coal", gd, smooth=False, out=lambda q: V(0, -1, 0.8))
	box(p, "coal", (2.0, 1.0, 0.02), (0, -0.05, 0.03), bevel=0.0)
	for k in range(15):
		a = math.radians(-6 + 192 * k / 14)
		q = V(math.cos(a) * (R_ + 0.26), -0.30 + 0.70 * max(0, math.sin(a)), max(-0.05, math.sin(a) * 1.68))
		cyl(p, "rock", rnd(0.24, 0.33), 1.0, q, n=6, rot=(66, 0, rnd(0, 60)), bevel=0.05, smooth=False, tint=rnd(0.72, 1.08))
	for x, y, z, r in ((-1.62, 0.2, 0.0, 0.46), (1.66, 0.2, 0.0, 0.50), (-1.25, 1.1, 0.9, 0.44), (1.2, 1.1, 0.95, 0.46), (0.0, 1.35, 1.25, 0.50), (-2.0, 0.5, 0.0, 0.34), (2.05, 0.5, 0.05, 0.34), (-0.6, 1.4, 0.6, 0.5), (0.7, 1.4, 0.6, 0.5)):
		sphere(p, "rock", r, (x, y, z), scale=(1.1, 0.9, 0.9), seg=9, rings=7, smooth=False, bump=0.28, tint=rnd(0.7, 1.0))
	for x in (-0.75, 0.80):
		ivy(p, (x, 0.02, 1.62), rnd(0.35, 0.6), 0.34, 22, 0.16)
	for k in range(6):
		sphere(p, "rock", rnd(0.10, 0.20), (rnd(0.9, 1.5) * (1 if k % 2 else -1), rnd(-0.85, -0.45), 0.02), scale=(1.1, 1, 0.7), seg=8, rings=6, smooth=False, bump=0.3)
	tube(p, "brass_old", [V(1.30, -0.32, 1.10), V(1.16, -0.62, 1.22), V(1.14, -0.66, 1.04)], 0.024, n=6)
	lantern_big(p, V(1.14, -0.66, 1.04), 1.35)
	out("pl_cave", 0.5, 1.0)


@item("pl_mouth")
def pl_mouth():
	"""the open mouth of the stone face on the Quiet Reef: two lips, eight teeth, and the dark"""
	p = start(35)
	gd = [[V(math.cos(math.radians(a)) * 0.80 * k, -0.42 + 0.62 * math.sin(math.radians(a)) * k + 0.3 * (1 - k), max(0.03, math.sin(math.radians(a)) * 1.02 * k + 0.03)) for a in range(0, 181, 12)] for k in (1.05, 0.75, 0.4, 0.03)]
	lay(p, "coal", gd, smooth=False, out=lambda q: V(0, -1, 0.8))
	box(p, "coal", (1.5, 0.8, 0.02), (0, -0.15, 0.03), bevel=0.0)
	pts = [V(math.cos(math.radians(a)) * 0.92, -0.42 + 0.62 * math.sin(math.radians(a)), math.sin(math.radians(a)) * 1.12) for a in range(-4, 185, 9)]
	tube(p, "ruin_pale", pts, [0.15 + 0.05 * math.sin(math.pi * i / (len(pts) - 1)) for i in range(len(pts))], n=9, tint=1.05)
	tube(p, "ruin_pale", [V(-0.95, -0.52, 0.02), V(-0.4, -0.72, 0.05), V(0.4, -0.72, 0.05), V(0.95, -0.52, 0.02)], [0.13, 0.15, 0.15, 0.13], n=9, tint=0.95)
	for k in range(5):
		a = math.radians(36 + 27 * k)
		q = V(math.cos(a) * 0.74, -0.44 + 0.62 * math.sin(a), math.sin(a) * 0.98)
		box(p, "ruin_pale", (0.20, 0.13, 0.26), q, (-28, math.degrees(a) - 90, 0), bevel=0.04, tint=1.3)
	for x in (-0.60, 0.60):
		box(p, "ruin_pale", (0.20, 0.13, 0.20), (x, -0.58, 0.14), (0, 0, 14 * (1 if x < 0 else -1)), bevel=0.04, tint=1.3)
	sphere(p, "leaf_green", 0.12, (-0.98, -0.45, 0.30), scale=(1, 1, 0.6), seg=9, rings=6, bump=0.3)
	out("pl_mouth", 0.4, 0.6)


@item("pl_steps")
def pl_steps():
	"""a way down: a kerb of old stone round a hole, with steps going into the dark"""
	p = start(32)
	W, L = 0.72, 1.05
	for sx in (-1, 1):
		for k in range(4):
			box(p, "ruin_pale", (0.32, 0.52, 0.42), (sx * (W + 0.16), 0.80 - 0.53 * k, 0.06), (0, 0, rnd(-3, 3)), bevel=0.05, tint=rnd(0.75, 1.05))
	for k in range(4):
		box(p, "ruin_pale", (0.48, 0.34, 0.46), (-0.72 + 0.48 * k, L + 0.10, 0.08), (0, 0, rnd(-3, 3)), bevel=0.05, tint=rnd(0.75, 1.05))
	box(p, "coal", (W * 2, L * 2 + 0.1, 0.02), (0, 0.0, 0.045), bevel=0.0)
	for k in range(5):
		box(p, "ruin_pale", (W * 2 - 0.02, 0.36 - 0.02 * k, 0.05), (0, -L + 0.10 + 0.36 * k, 0.115 - 0.012 * k), bevel=0.012, tint=0.95 * (1 - 0.19 * k))
	# two posts with a lintel at the far end, and a lamp under it
	for sx in (-1, 1):
		box(p, "ruin_pale", (0.28, 0.30, 1.55), (sx * (W + 0.16), L + 0.05, 0.75), (0, 0, rnd(-2, 2)), bevel=0.05, tint=rnd(0.85, 1.05))
	box(p, "ruin_pale", (W * 2 + 0.86, 0.38, 0.30), (0, L + 0.05, 1.66), (0, rnd(-1, 1), 0), bevel=0.05)
	for k in range(5):
		box(p, "slate_board", (0.09, 0.02, 0.12), (-0.34 + 0.17 * k, L - 0.145, 1.66), bevel=0.0)
	tube(p, "brass_old", [V(0, L + 0.02, 1.52), V(0, L - 0.10, 1.44)], 0.018, n=5)
	lantern_big(p, V(0, L - 0.10, 1.44), 1.3)
	ivy(p, (-0.95, L - 0.18, 1.70), 1.0, 0.5, 40, 0.17)
	ivy(p, (0.80, L - 0.16, 1.72), 0.6, 0.4, 24, 0.16)
	out("pl_steps", 0.5, 1.0)


@item("pl_trap")
def pl_trap():
	"""a trapdoor standing open"""
	p = start(33)
	box(p, "coal", (1.30, 1.30, 0.02), (0, 0, 0.05), bevel=0.0)
	for a, b in (((-0.75, -0.75), (0.75, -0.75)), ((0.75, -0.75), (0.75, 0.75)), ((0.75, 0.75), (-0.75, 0.75)), ((-0.75, 0.75), (-0.75, -0.75))):
		beam(p, V(a[0], a[1], 0.08), V(b[0], b[1], 0.08), 0.20, 0.18, "timber_dark", straps=(0.08, 0.92))
	def lid():
		for k in range(5):
			box(p, "timber", (0.265, 1.36, 0.09), (-0.54 + 0.27 * k, 0.68, 0), bevel=0.014, tint=rnd(0.8, 1.1))
		for y in (0.25, 1.12):
			box(p, "iron", (1.36, 0.10, 0.05), (0, y, 0.06), bevel=0.01, tint=1.8)
			box(p, "iron", (1.36, 0.10, 0.05), (0, y, -0.06), bevel=0.01, tint=1.8)
		torus(p, "brass", 0.10, 0.018, (0, 1.12, 0.12), rot=(70, 0, 0), seg=16, segr=5)
	turned(p, Matrix.Translation((0, 0.72, 0.18)) @ Matrix.Rotation(math.radians(68), 4, 'X'), lid)
	for k in range(3):
		box(p, "wood", (0.62, 0.12, 0.05), (0, -0.42 + 0.20 * k, 0.09 - 0.012 * k), bevel=0.01, tint=1.0 - 0.26 * k)
	for sx in (-1, 1):
		beam(p, V(sx * 0.36, -0.62, 0.40), V(sx * 0.36, 0.10, 0.06), 0.07, 0.09, "wood")
	out("pl_trap", 0.4)


@item("it_xmark")
def it_xmark():
	p = start(34)
	for sg in (-1, 1):
		for k in range(7):
			t = (k - 3) / 3
			if k == 3 and sg > 0:
				continue
			sphere(p, "stone_pale", rnd(0.12, 0.17), (t * 0.62, sg * t * 0.62, 0.05), scale=(1.15, 0.95, 0.58), rot=(0, 0, rnd(0, 90)), seg=14, rings=9, bump=0.24, tint=rnd(1.0, 1.25))
	tube(p, "timber", [V(0.02, 0.05, -0.05), V(0.035, 0.055, 0.35), V(0.03, 0.045, 0.75), V(0.05, 0.05, 1.10)], [0.030, 0.027, 0.024, 0.018], n=9)
	red, low, high = (0.500, 0.060, 0.050), (0.240, 0.022, 0.024), (0.720, 0.130, 0.095)
	for sg in (-1, 1):                          # a rag of red sailcloth, frayed at its end
		us = [i / 14 for i in range(15)]
		g = [[V(0.045 + 0.46 * u * (1 - 0.10 * (j % 2) * u ** 3), 0.05 + 0.055 * math.sin(u * 7 + v * 0.8) * (0.3 + u) + 0.003 * sg, 1.055 - 0.32 * v * (1 - 0.42 * u) - 0.06 * u * u) for j, v in enumerate([k / 8 for k in range(9)])] for u in us]
		lay(p, "cloth_skin", g, [[mix(mix(red, low, max(0.0, -math.cos(u * 7 + k / 10)) * 0.8), high, max(0.0, math.cos(u * 7 + k / 10)) * 0.45) for k in range(9)] for u in us], out=lambda q, sg=sg: V(0, sg, 0))
	for z in (0.76, 1.03):
		torus(p, "rope", 0.027, 0.008, (0.044, 0.05, z), seg=12, segr=5)
	out("it_xmark")


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, (fn, n) in ITEMS.items():
		if "all" in which or k in which:
			fn(n) if fn.__code__.co_argcount else fn()
