"""What the people of the islands send to Lantern Rock when they have had a favour done: it stands there for good (scripts/game/thanks.gd says where).
Front = -Y. Metres as on the home island, where a grown-up is a little over two metres tall."""
from kit import *
import kit
from critter import V, slab, bez, rot_to
from skin import lay, hanging, turned, disc, mix
from people import lantern_big
from towers import wave
import folk
from folk import robe, CREAMY, BRASSY

kit.PAL.update({
	"boat_blue": ((0.075, 0.235, 0.420), 0.7, 0.0, None, 0, 0.12),
	"velvet": ((0.42, 0.030, 0.040), 0.9, 0.0, None, 0, 0.0),
	"lamp_warm": ((1.0, 0.72, 0.30), 0.5, 0.0, (1.0, 0.66, 0.26), 2.6, 0.0),
	"bone": ((0.80, 0.74, 0.60), 0.7, 0.0, None, 0, 0.15),
})


def stones(p, r, n, z=0.0, h=0.16, mat="stone_pale", seed=3):
	"""a ring of rough stones for something to stand in, and moss between them"""
	kit.R.seed(seed)
	for k in range(n):
		a = k * math.tau / n + rnd(-0.06, 0.06)
		box(p, mat, (r * math.tau / n * 0.92, rnd(0.20, 0.28), h + rnd(-0.02, 0.05)), (math.cos(a) * r, math.sin(a) * r, z + h / 2 - 0.02), (0, 0, math.degrees(a) + 90), bevel=0.03, tint=rnd(0.8, 1.1))
	cyl(p, mat, r * 0.98, h * 0.8, (0, 0, z + h * 0.4 - 0.02), n=18, tint=0.8)


def small_lamp(p, c, s=1.0):
	"""a lantern hung by a ring: lit, always"""
	c = V(c)
	lantern_big(p, c, s)
	sphere(p, "lamp_warm", 0.040 * s, c - V(0, 0, 0.24 * s), scale=(1, 1, 1.5), seg=8, rings=6)


def flag():
	"""Harald: the new mast, yellow flag up, with a stay to each side and a jar of jam at the foot of it"""
	reset(941)
	p = "base"
	part(p)
	stones(p, 0.46, 9)
	tube(p, "timber", [V(0, 0, 0.0), V(0.01, 0, 2.6), V(0.0, 0, 5.3)], [0.095, 0.080, 0.055], n=10)
	for z in (0.35, 0.50, 2.6, 2.72):
		torus(p, "rope", 0.098 if z < 1 else 0.084, 0.022, (0, 0, z), seg=14, segr=5)
	sphere(p, "brass", 0.105, (0, 0, 5.38), seg=12, rings=9)
	beam_z = 4.55
	tube(p, "timber", [V(-0.62, 0, beam_z), V(0.62, 0, beam_z)], [0.036, 0.036], n=7)
	for sx in (-1, 1):
		tube(p, "rope", [V(sx * 0.62, 0, beam_z), V(sx * 0.95, 0.10, 0.05)], 0.014, n=4)
		tube(p, "timber_dark" if "timber_dark" in kit.PAL else "timber", [V(sx * 0.97, 0.10, -0.1), V(sx * 0.93, 0.10, 0.22)], 0.040, n=6)
	small_lamp(p, V(0.62, 0, beam_z - 0.02), 1.25)
	part("flag", pivot=(0.06, 0, 4.95))
	f = lambda u, v: V(0.06 + 1.75 * u, 0.15 * math.sin(u * 5.2 + v * 0.8) * u ** 0.7, 5.22 - 0.98 * v - 0.12 * u + 0.05 * math.sin(u * 6.0 + 1.0) * u)
	col = lambda u, v, q: (0.80, 0.52, 0.045) if min(v, 1 - v) > 0.055 and u < 0.955 else CREAMY
	hanging("flag", "cloth_skin", f, 26, 12, col, back=(0.70, 0.45, 0.04), out=lambda c: V(0, -1, 0))
	build_objects()
	anims({"idle": (72, {"flag": lambda ph: (None, (S(ph * 2, 2.0), 0, S(ph, 13.0) + S(ph * 3, 3.0, 0.2)), (1, 1 + S(ph * 2, 0.18, 0.3), 1))})}, n=16)
	export("thanks_flag", ao_dist=0.5)


def glass():
	"""Bertram: the old telescope with the scratch, on three legs, a stool to stand on and every notebook up to last Friday"""
	reset(942)
	p = "base"
	part(p)
	for k in range(3):
		a = math.radians(90 + 120 * k)
		tube(p, "timber", [V(math.cos(a) * 0.62, math.sin(a) * 0.62, 0), V(math.cos(a) * 0.09, math.sin(a) * 0.09, 1.55)], [0.040, 0.050], n=7)
		sphere(p, "brass_old", 0.052, (math.cos(a) * 0.62, math.sin(a) * 0.62, 0.02), seg=8, rings=6)
	lathe(p, "brass_old", [(0.0, 1.50), (0.13, 1.50), (0.14, 1.58), (0.06, 1.66), (0.05, 1.78), (0.0, 1.78)], n=14)
	def tube_():
		for r0, r1, y0, y1, m in ((0.090, 0.092, 0.55, 0.05, "leather"), (0.112, 0.114, 0.08, -0.50, "leather"), (0.136, 0.140, -0.46, -1.05, "leather")):
			lathe(p, m, [(0.0, 0.0), (r0, 0.0), (r1, abs(y1 - y0)), (0.0, abs(y1 - y0))], (0, y0, 0), n=16, rot=(90, 0, 0))
		for y, r in ((0.56, 0.100), (0.06, 0.122), (-0.48, 0.148), (-1.05, 0.156)):
			torus(p, "brass", r, 0.024, (0, y, 0), rot=(90, 0, 0), seg=20, segr=6)
		lathe(p, "brass", [(0.0, 0.0), (0.050, 0.0), (0.070, 0.12), (0.0, 0.12)], (0, 0.68, 0), n=12, rot=(90, 0, 0))
		sphere(p, "lens", 1.0, (0, -1.045, 0), scale=(0.132, 0.03, 0.132), seg=16, rings=8)
	turned(p, Matrix.Translation(V(0, 0, 1.88)) @ Matrix.Rotation(math.radians(8), 4, "X"), tube_)
	# the stool, the books, and one open with a pencil in it
	lathe(p, "wood", [(0.0, 0.36), (0.21, 0.36), (0.22, 0.30), (0.0, 0.29)], (0.62, 0.52, 0), n=14)
	for k in range(3):
		a = k * 2.09
		tube(p, "wood", [V(0.62 + math.cos(a) * 0.19, 0.52 + math.sin(a) * 0.19, 0), V(0.62 + math.cos(a) * 0.12, 0.52 + math.sin(a) * 0.12, 0.31)], 0.026, n=6)
	z = 0.0
	for k, m in enumerate(("leather", "canvas_teal" if "canvas_teal" in kit.PAL else "scarf_teal", "velvet", "leather", "boat_blue", "leather")):
		h = 0.075 + 0.012 * (k % 3)
		box(p, m, (0.40, 0.29, h), (-0.70, 0.30, z + h / 2), (0, 0, rnd(-14, 14)), bevel=0.012)
		box(p, "paint_cream", (0.385, 0.27, h * 0.62), (-0.70, 0.288, z + h / 2), (0, 0, rnd(-10, 10)), bevel=0.004)
		z += h
	for sx in (-1, 1):
		box(p, "paint_cream", (0.20, 0.27, 0.014), (-0.70 + sx * 0.10, 0.30, z + 0.028), (0, sx * -10, 0), bevel=0.003)
	tube(p, "float_red", [V(-0.78, 0.22, z + 0.055), V(-0.60, 0.36, z + 0.060)], 0.011, n=5)
	tube(p, "timber", [V(-0.70, 0.62, 0.0), V(-0.70, 0.62, 1.55), V(-0.52, 0.55, 1.68)], [0.036, 0.030, 0.022], n=6)
	small_lamp(p, V(-0.50, 0.545, 1.67), 1.15)
	export("thanks_glass", ao_dist=0.5)


def fork():
	"""Miss Quill: a tuning fork the height of a man, in a cradle of whalebone. It hums"""
	reset(943)
	p = "base"
	part(p)
	stones(p, 0.62, 11, h=0.20)
	for sx in (-1, 1):
		rib = bez(V(sx * 0.62, 0.0, 0.10), V(sx * 0.95, 0, 1.0), V(sx * 0.20, 0, 1.52), 10)
		tube(p, "bone", rib, [0.105 - 0.0065 * i for i in range(11)], n=9)
		sphere(p, "bone", 0.125, (sx * 0.62, 0, 0.14), seg=10, rings=8)
	torus(p, "rope", 0.120, 0.035, (0, 0, 1.36), rot=(0, 0, 0), seg=14, segr=6)
	box(p, "timber", (0.56, 0.34, 0.12), (0, 0, 0.24), bevel=0.02)
	disc(p, V(0, -0.655, 0.22), (0, -1, 0.25), 0.15, lambda x, y: BRASSY if x * x + y * y > 0.62 or abs(y) < 0.10 else (0.40, 0.27, 0.09), "shell_skin")
	part("fork", pivot=(0, 0, 0.30))
	f = "fork"
	tube(f, "brass", [V(0, 0, 0.28), V(0, 0, 1.30)], [0.066, 0.060], n=12)
	sphere(f, "brass", 0.090, (0, 0, 1.30), seg=12, rings=8)
	u = [V(0.235 * math.cos(math.pi + math.pi * i / 12), 0, 1.56 + 0.24 * math.sin(math.pi + math.pi * i / 12)) for i in range(13)]
	for ang in (0,):
		pts = [V(-0.235, 0, 2.95)] + [V(-0.235, 0, 2.2)] + u + [V(0.235, 0, 2.2), V(0.235, 0, 2.95)]
		tube(f, "brass", pts, 0.062, n=12)
	for sx in (-1, 1):
		sphere(f, "brass", 0.066, (sx * 0.235, 0, 2.95), seg=10, rings=7)
		torus(f, "brass_old", 0.066, 0.012, (sx * 0.235, 0, 2.05), seg=14, segr=5)
	build_objects()
	anims({"idle": (40, {"fork": lambda ph: (None, (0, S(ph * 6, 0.7) * max(0.0, C(ph)), 0), (1 + 0.018 * S(ph * 8, 1.0) * max(0.0, C(ph)), 1, 1))})}, n=40)
	export("thanks_fork", ao_dist=0.5)


def booth():
	"""Mr Pym: a little theatre with a red curtain, a painted sea, and a lamp for every row"""
	reset(944)
	p = "base"
	part(p)
	W, D, H = 1.10, 0.62, 2.15
	box(p, "timber", (W * 2 + 0.20, D * 2, 0.62), (0, 0, 0.31), bevel=0.02)
	for k in range(7):
		box(p, "boat_blue" if k % 2 else "scarf_teal", (0.30, 0.03, 0.50), (-W + 0.16 + 0.315 * k, -D - 0.012, 0.31), bevel=0.01, tint=rnd(0.9, 1.1))
	box(p, "wood", (W * 2 + 0.36, D * 2 + 0.20, 0.07), (0, 0, 0.645), bevel=0.015)
	# the back: a painted night sea with a lighthouse in it
	def sky(u, v, q):
		x, y = u - 0.5, 1 - v
		if y < 0.26 + 0.025 * math.sin(u * 24):
			return (0.040, 0.150, 0.170) if int(y * 40) % 3 else (0.09, 0.27, 0.28)
		if abs(x) < 0.030 + 0.012 * (0.6 - y) and 0.26 < y < 0.62:
			return (0.72, 0.64, 0.50)
		if (x * 1.7) ** 2 + (y - 0.655) ** 2 < 0.0016:
			return (0.95, 0.66, 0.22)
		if y > 0.62 and 0.02 < x and abs((y - 0.655) - x * 0.30) < 0.02 + 0.10 * x:
			return (0.30, 0.27, 0.22)
		return (0.028, 0.045, 0.110)
	hanging(p, "cloth_skin", lambda u, v: V((u - 0.5) * W * 1.96, D * 0.72, 0.68 + (1 - v) * (H - 0.68)), 40, 30, sky, back=None, out=lambda c: V(0, -1, 0))
	box(p, "timber", (W * 2, 0.04, H - 0.64), (0, D * 0.72 + 0.03, 0.66 + (H - 0.66) / 2), bevel=0.01)
	for sx in (-1, 1):
		lathe(p, "brass_old", [(0.075, 0.68), (0.085, 0.74), (0.055, 0.80), (0.055, H - 0.10), (0.085, H - 0.04), (0.075, H + 0.02)], (sx * W, -D + 0.10, 0), n=12)
		box(p, "timber", (0.07, D * 1.6, H - 0.70), (sx * (W + 0.01), 0.10, 0.68 + (H - 0.70) / 2), bevel=0.01)
		# each half of the curtain, drawn back and tied
		def drape(u, v, sx=sx):
			wide = 0.98 * (1 - v) ** 1.3 + 0.24 + 0.10 * max(0.0, v - 0.62)
			x = sx * (W - 0.05 - u * wide * 0.98)
			return V(x, -D + 0.13 + 0.045 * math.sin(u * 26) * (0.4 + 0.6 * v), H - 0.02 - v * (H - 0.74))
		red = lambda u, v, q: tuple(c * (0.75 + 0.40 * math.sin(u * 26 + 1.2)) for c in ((0.50, 0.030, 0.035) if v < 0.955 else (0.62, 0.42, 0.12)))
		hanging(p, "cloth_skin", drape, 34, 18, red, back=(0.30, 0.02, 0.025), out=lambda c: V(0, -1, 0))
		tube(p, "rope", [V(sx * (W - 0.02), -D + 0.10, 1.20), V(sx * (W - 0.20), -D + 0.05, 1.12), V(sx * (W - 0.40), -D + 0.10, 1.17)], 0.024, n=5)
	# the valance, the board over it, and a pearl shell at the top
	val = lambda u, v: V((u - 0.5) * W * 2.06, -D + 0.02 + 0.03 * math.sin(u * 40), H + 0.06 - v * (0.24 + 0.09 * abs(math.sin(u * math.pi * 6))))
	hanging(p, "cloth_skin", val, 60, 5, lambda u, v, q: (0.62, 0.42, 0.12) if v > 0.80 else (0.40, 0.024, 0.032), back=None, out=lambda c: V(0, -1, 0))
	box(p, "wood", (W * 2 + 0.30, 0.16, 0.22), (0, -D + 0.10, H + 0.14), bevel=0.03)
	for k in range(9):
		sphere(p, "lamp_warm", 0.036, (-W + 0.02 + k * W * 2 / 9 + 0.10, -D + 0.005, H + 0.14), seg=8, rings=6)
	for k in range(11):
		a = math.radians(-78 + 15.6 * k)
		slab(p, "paint_cream" if k % 2 else "wood_orange", [V(0, -D + 0.09, H + 0.26), V(math.sin(a) * 0.24, -D + 0.05, H + 0.26 + math.cos(a) * 0.24), V(math.sin(a) * 0.44, -D + 0.09, H + 0.26 + math.cos(a) * 0.42)], (0, -1, 0.1), [0.04, 0.085, 0.10], 0.035, 0)
	sphere(p, "paint_cream", 0.075, (0, -D + 0.02, H + 0.31), seg=12, rings=9)
	# a striped roof, hipped, with a scalloped edge and a flagstaff
	def roof(u, v):
		a = u * 4
		k = int(min(3.999, a))
		w = a - k
		e = 1.0 - v
		ex, ey = (W + 0.16) * (0.12 + 0.88 * e), (D + 0.12) * (0.02 + 0.98 * e)
		c = [(-ex, -ey), (ex, -ey), (ex, ey), (-ex, ey), (-ex, -ey)]
		sag = 0.05 * math.sin(v * math.pi)
		return V(c[k][0] + (c[k + 1][0] - c[k][0]) * w, c[k][1] + (c[k + 1][1] - c[k][1]) * w, H + 0.20 + 0.52 * v - sag)
	rows = [[roof(i / 64, j / 7) for i in range(65)] for j in range(8)]
	lay(p, "cloth_skin", rows, [[(0.52, 0.035, 0.040) if (i // 4) % 2 else (0.78, 0.71, 0.57) for i in range(65)] for _ in rows], out=lambda c: V(c.x * 0.3, c.y * 0.6, 1.0), crisp=lambda j, i: (0.52, 0.035, 0.040) if (i // 4) % 2 else (0.78, 0.71, 0.57))
	tube(p, "brass", [V(0, 0, H + 0.68), V(0, 0, H + 1.10)], 0.018, n=6)
	sphere(p, "brass", 0.045, (0, 0, H + 1.12), seg=8, rings=6)
	slab(p, "velvet", [V(0.02, 0, H + 1.00), V(0.20, 0.02, H + 0.99), V(0.38, -0.01, H + 0.95)], (0, -1, 0), [0.17, 0.12, 0.01], 0.012, 0)
	# two masks and a very small crab, waiting for their cue
	for x, sm in ((-0.36, 1), (0.30, -1)):
		c = V(x, 0.02, 1.02)
		disc(p, c, (0, -1, 0.12), 0.165, lambda a, b, sm=sm: (0.06, 0.04, 0.05) if ((abs(a) - 0.38) ** 2 * 6 + (b - 0.22) ** 2 * 14 < 0.30) or (abs(b + 0.42 - sm * 0.55 * a * a) < 0.085 and abs(a) < 0.55) else ((0.80, 0.74, 0.62) if sm > 0 else (0.52, 0.60, 0.62)), "shell_skin", k=30, rows=12)
		tube(p, "timber", [V(x, 0.03, 0.68), V(x, 0.03, 0.90)], 0.018, n=5)
	sphere(p, "float_red", 1.0, (0.66, -0.22, 0.76), scale=(0.10, 0.07, 0.055), seg=12, rings=7)
	for sx in (-1, 1):
		for k in range(3):
			tube(p, "float_red", [V(0.66 + sx * 0.07, -0.22 + 0.03 * (k - 1), 0.76), V(0.66 + sx * 0.15, -0.22 + 0.05 * (k - 1), 0.79), V(0.66 + sx * 0.17, -0.22 + 0.06 * (k - 1), 0.69)], [0.014, 0.012, 0.006], n=4)
		sphere(p, "eye_dark", 0.016, (0.66 + sx * 0.03, -0.27, 0.80), seg=6, rings=5)
	export("thanks_booth", ao_dist=0.5)


def almanac():
	"""the Astronomer: a globe of brass rings on a stone, one moon on it, and the Almanac open at page one"""
	reset(945)
	p = "base"
	part(p)
	stones(p, 0.60, 11, h=0.18)
	lathe(p, "stone_pale", [(0.0, 0.14), (0.40, 0.14), (0.42, 0.26), (0.30, 0.34), (0.22, 0.52), (0.21, 0.92), (0.32, 1.04), (0.38, 1.12), (0.38, 1.20), (0.0, 1.20)], n=20)
	for k in range(8):
		a = k * math.tau / 8
		sphere(p, "brass", 0.028, (math.cos(a) * 0.385, math.sin(a) * 0.385, 1.16), seg=7, rings=5)
	lathe(p, "brass_old", [(0.15, 1.20), (0.12, 1.28), (0.05, 1.34), (0.05, 1.48), (0.0, 1.48)], n=14)
	c = V(0, 0, 2.06)
	torus(p, "brass", 0.60, 0.034, c, rot=(90, 0, 0), seg=44, segr=8)
	torus(p, "brass_old", 0.60, 0.030, c, rot=(0, 0, 0), seg=44, segr=8)
	for z, l in ((0, 0),):
		slab(p, "timber", [V(-0.52, -0.56, 0.98), V(0.52, -0.56, 0.98)], (0, -0.75, 0.65), 0.50, 0.045, 0)
	for sx in (-1, 1):
		slab(p, "paint_cream", [V(sx * 0.02, -0.605, 1.035), V(sx * 0.22, -0.615, 1.050), V(sx * 0.42, -0.600, 1.018)], (0, -0.75, 0.65), 0.38, 0.030, 0)
		for k in range(5):
			tube(p, "coal", [V(sx * 0.09, -0.665 + 0.045 * k, 0.945 + 0.052 * k + 0.045), V(sx * (0.36 - 0.05 * (k % 3)), -0.665 + 0.045 * k, 0.945 + 0.052 * k + 0.040)], 0.0055, n=4)
	part("rings", pivot=tuple(c))
	r = "rings"
	torus(r, "brass", 0.50, 0.026, c, rot=(66, 0, 0), seg=40, segr=7)
	torus(r, "brass_old", 0.42, 0.022, c, rot=(24, 40, 0), seg=36, segr=7)
	tube(r, "brass", [c - V(0, 0, 0.60), c + V(0, 0, 0.60)], 0.016, n=6)
	sphere(r, "lamp_warm", 0.135, c, seg=16, rings=11)
	for k in range(12):
		a = k * math.tau / 12
		tube(r, "brass", [c + V(math.cos(a) * 0.13, math.sin(a) * 0.13, 0), c + V(math.cos(a) * 0.20, math.sin(a) * 0.20, 0)], [0.020, 0.003], n=4)
	m = c + V(0.50, 0, 0)
	sphere(r, "paint_cream", 0.085, m, seg=14, rings=10)
	build_objects()
	anims({"idle": (240, {"rings": lambda ph: (None, (0, 0, 360 * ph), None)})}, n=24)
	export("thanks_almanac", ao_dist=0.5)


def plank():
	"""Barnaby Finch: THE plank, on a stand of its own, with a brass plate; and three boxes with labels on, one of them with a bow"""
	reset(946)
	p = "base"
	part(p)
	for sx in (-1, 1):
		tube(p, "timber", [V(sx * 0.62, -0.28, 0), V(sx * 0.62, 0.02, 0.98)], 0.045, n=7)
		tube(p, "timber", [V(sx * 0.62, 0.32, 0), V(sx * 0.62, 0.02, 0.98)], 0.045, n=7)
		tube(p, "brass", [V(sx * 0.62, -0.14, 0.98), V(sx * 0.62, -0.10, 0.90), V(sx * 0.62, 0.08, 0.90), V(sx * 0.62, 0.12, 1.02)], 0.030, n=7)
	tube(p, "timber", [V(-0.62, 0.02, 0.42), V(0.62, 0.02, 0.42)], 0.030, n=6)
	box(p, "driftwood", (2.05, 0.30, 0.075), (0, 0, 1.0), (4, 0, 1.0), bevel=0.018)
	for x, y in ((-0.86, 0.06), (0.88, -0.05), (0.78, 0.08)):
		sphere(p, "rust", 0.024, (x, y, 1.045), seg=7, rings=5)
	box(p, "brass", (0.62, 0.02, 0.18), (0, -0.165, 0.83), (-12, 0, 0), bevel=0.012)
	for k in range(4):
		box(p, "coal", (0.075, 0.012, 0.090), (-0.18 + 0.12 * k, -0.182, 0.83), (-12, 0, 0), bevel=0.006)
	for x, y, z, s, r, m in ((-1.10, 0.35, 0.0, 0.62, 8, "wood"), (-1.02, 0.36, 0.62, 0.46, -12, "timber"), (1.12, 0.38, 0.0, 0.56, -9, "timber")):
		box(p, m, (s, s * 0.8, s), (x, y, z + s / 2), (0, 0, r), bevel=0.018)
		for sz in (0.10, 0.90):
			box(p, "timber_dark" if "timber_dark" in kit.PAL else "timber", (s * 1.04, s * 0.84, s * 0.10), (x, y, z + s * sz), (0, 0, r), bevel=0.010)
		box(p, "paint_cream", (s * 0.52, 0.012, s * 0.30), (x + math.sin(math.radians(r)) * s * 0.42, y - math.cos(math.radians(r)) * s * 0.412, z + s * 0.52), (0, 0, r), bevel=0.004)
	b = V(1.12, 0.38, 0.565)
	for a in (0, 90):
		slab(p, "velvet", [b + V(math.cos(math.radians(a)) * -0.29, math.sin(math.radians(a)) * -0.24, 0.012), b + V(0, 0, 0.022), b + V(math.cos(math.radians(a)) * 0.29, math.sin(math.radians(a)) * 0.24, 0.012)], (0, 0, 1), 0.075, 0.012, 0)
	for sx in (-1, 1):
		tube(p, "velvet", [b + V(0, 0, 0.03), b + V(sx * 0.13, 0, 0.15), b + V(sx * 0.21, 0, 0.08), b + V(0, 0, 0.03)], 0.026, n=5)
	small_lamp(p, V(-1.02, 0.36, 1.50), 1.2)
	export("thanks_plank", ao_dist=0.5)


def postboat():
	"""Ilse: the Next of Kin, painted blue, sail furled, and the post in sacks"""
	reset(947)
	p = "boat"
	part(p)
	L, W = 3.7, 1.42
	def at(t, s, sy):
		half = W / 2 * min(1.0, math.sin(math.pi * min(1, max(0, 0.03 + 0.88 * t))) ** 0.55)
		a = s * math.pi / 2
		return V((t - 0.5) * L * (0.88 + 0.12 * s), sy * half * math.sin(a) ** 0.6, -0.30 + 0.78 * s ** 1.4 + 0.40 * abs(t - 0.46) ** 2.2 * 4.0 * s)
	n, rows = 12, 6
	for sy in (-1, 1):
		for j in range(rows):
			s0, s1 = 0.08 + 0.92 * j / rows, 0.08 + 0.92 * (j + 1) / rows
			pts, nr, ws = [], [], []
			for i in range(n + 1):
				a, b = at(i / n, s0, sy), at(i / n, s1, sy)
				pts.append((a + b) / 2)
				nr.append(V((i / n - 0.5) * 0.9, sy, -0.5 * (1 - s1)))
				ws.append((b - a).length * 1.10 + 0.01)
			slab(p, "timber" if j < 1 else ("paint_cream" if j == rows - 1 else "boat_blue"), pts, nr, ws, 0.036, 0, rnd(0.88, 1.12))
		run = [at(i / 14, 1.0, sy) for i in range(15)]
		slab(p, "timber", [q + V(0, sy * 0.01, 0.015) for q in run], (0, 0, 1), 0.11, 0.045, 0, 1.0)
		for x in (-0.7, 0.5):
			wave(p, at(0.5 + x / L, 0.60, sy) + V(0, sy * 0.035, 0), (-sy, 0, 0), (0, 0, 1), 0.20, "cream", 0.018)
	tube(p, "timber", [V(1.62, 0, -0.25), V(1.84, 0, 0.35), V(1.93, 0, 0.98)], [0.07, 0.065, 0.05], n=8)
	a = at(0.0, 1.0, 1)
	box(p, "boat_blue", (0.06, abs(a.y) * 2 + 0.05, 0.66), (a.x + 0.02, 0, a.z - 0.30), bevel=0.012)
	for x in (-0.95, 0.10, 0.95):
		box(p, "wood", (0.26, W * 0.90 * min(1.0, math.sin(math.pi * (0.03 + 0.88 * (x / L + 0.5))) ** 0.55), 0.05), (x, 0, 0.26), bevel=0.012)
	box(p, "timber", (L * 0.72, 0.52, 0.04), (0, 0, -0.06), bevel=0.01)
	# mast, furled sail, a lantern, and a flag with a letter on it
	tube(p, "timber", [V(0.52, 0, -0.1), V(0.52, 0, 2.55)], [0.050, 0.034], n=8)
	sphere(p, "brass", 0.050, (0.52, 0, 2.60), seg=9, rings=7)
	pts = [V(0.52 - 1.75 * t, 0.04 * math.sin(t * 9), 0.98 + 0.42 * t) for t in [i / 9 for i in range(10)]]
	tube(p, "timber", [pts[0], pts[-1] + V(-0.12, 0, 0.03)], [0.030, 0.024], n=6)
	tube(p, "paint_cream", [q + V(0, 0, 0.075) for q in pts], [0.075, 0.105, 0.115, 0.120, 0.120, 0.115, 0.110, 0.095, 0.075, 0.045], n=10)
	for k in (1, 3, 5, 7):
		torus(p, "rope", 0.124, 0.016, pts[k] + V(0, 0, 0.055), rot=(0, 76, 0), seg=14, segr=4)
	small_lamp(p, V(1.90, 0, 1.44), 1.05)
	tube(p, "brass_old", [V(1.93, 0, 0.96), V(1.94, 0, 1.40), V(1.90, 0, 1.46)], 0.018, n=5)
	flg = lambda u, v: V(0.50 - 0.70 * u, 0.06 * math.sin(u * 6) * u, 2.48 - 0.42 * v - 0.05 * u)
	def letter(u, v, q):
		x, y = (u - 0.52) / 0.32, (v - 0.5) / 0.30
		if abs(x) < 1 and abs(y) < 1:
			return (0.30, 0.10, 0.06) if abs(abs(x) - (y + 1) * 0.0 - (1 - (y + 1) * 0.55)) < 0.12 and y < 0.6 or max(abs(x), abs(y)) > 0.90 else (0.86, 0.80, 0.66)
		return (0.080, 0.27, 0.46)
	hanging(p, "cloth_skin", flg, 30, 18, letter, back=(0.080, 0.27, 0.46), out=lambda c: V(0, -1, 0))
	# the post: three sacks, a basket of bottles, pears
	for x, y, s in ((-0.52, 0.18, 1.0), (-0.42, -0.20, 0.86), (-1.28, 0.02, 0.80)):
		robe(p, [(0.0, -0.04), (0.20 * s, -0.03), (0.235 * s, 0.12 * s), (0.205 * s, 0.30 * s), (0.090 * s, 0.40 * s), (0.120 * s, 0.47 * s), (0.0, 0.44 * s)], lambda u, v: (0.50, 0.38, 0.22) if int(u * 30 + v * 9) % 5 else (0.40, 0.29, 0.16), 7, 0.010, 1, 1, c=(x, y, 0.0 if x > -1 else 0.02), nu=28)
		for k in range(4):
			box(p, "paint_cream", (0.15 * s, 0.010, 0.10 * s), (x + rnd(-0.06, 0.06), y + rnd(-0.05, 0.05), 0.46 * s), (rnd(-20, 20), rnd(-20, 20), rnd(-60, 60)), bevel=0.002)
	for k in range(5):
		sphere(p, "pear_gold", 1.0, (0.92 + rnd(-0.10, 0.10), rnd(-0.18, 0.18), 0.33), scale=(0.050, 0.050, 0.066), seg=8, rings=6)
	export("thanks_postboat", ao_dist=0.5)


ALL = {"thanks_flag": flag, "thanks_glass": glass, "thanks_fork": fork, "thanks_booth": booth, "thanks_almanac": almanac, "thanks_plank": plank, "thanks_postboat": postboat}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
