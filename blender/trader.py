"""Old Wen the lamp-oil trader, her barge, the things she sells, and what they look like once they stand on the island."""
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, barn, chain, Dome
from towers import beam, bolt, wave, lashing, star, around, pennant, harpoon_head, foot_lantern
from buildings import barrel_on, crate_on, coil, mooring
from people import cloth, lock, boots, fist, lantern_big, pouch, buckle, walk_spec, limbs
import explore as X
import pieces as PC

kit.PAL.update({
	"coat_green":   ((0.17, 0.33, 0.24), 0.55, 0.0, None, 0, 0.15),
	"hair_silver":  ((0.72, 0.70, 0.66), 0.85, 0.0, None, 0, 0.1),
	"glass_green":  ((0.30, 0.75, 0.55), 0.12, 0.0, (0.25, 0.95, 0.60), 1.1, 0.0),
	"glass_blue":   ((0.30, 0.60, 0.85), 0.12, 0.0, (0.25, 0.65, 1.0), 1.1, 0.0),
	"glass_rose":   ((0.90, 0.50, 0.55), 0.12, 0.0, (1.0, 0.45, 0.45), 1.0, 0.0),
	"petal_red":    ((0.85, 0.25, 0.20), 0.8, 0.0, None, 0, 0.1),
	"petal_gold":   ((0.95, 0.72, 0.22), 0.8, 0.0, None, 0, 0.1),
	"petal_white":  ((0.95, 0.92, 0.86), 0.8, 0.0, None, 0, 0.1),
	"soil":         ((0.20, 0.14, 0.09), 0.95, 0.0, None, 0, 0.2),
	"gold":         ((0.95, 0.72, 0.25), 0.3, 0.8, None, 0, 0.0),
	"flesh":        ((0.80, 0.45, 0.40), 0.5, 0.0, None, 0, 0.1),
	"paper":        ((0.88, 0.80, 0.60), 0.95, 0.0, None, 0, 0.1),
	"flare_red":    ((0.75, 0.16, 0.10), 0.6, 0.0, None, 0, 0.15),
})


def trader():
	"""stout and weather-beaten: a green oilskin with a cape, a yellow sou'wester, silver plaits, and a pack hung with lanterns"""
	reset(470)
	part("root")
	hip = 0.50
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.165
		part("leg_" + nm, "root", (x, 0, hip))
		tube("leg_" + nm, "grey_cloth", [(x, 0, hip + 0.04), (x, -0.010, hip - 0.10), (x, 0, 0.27)], [0.150, 0.150, 0.125], n=10)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.30))
		tube("shin_" + nm, "grey_cloth", [(x, 0, 0.32), (x, 0.01, 0.20)], [0.125, 0.110], n=10)
		boots("shin_" + nm, x, 1.24)
	b = "body"
	part(b, "root", (0, 0, hip))
	lathe(b, "coat_green", [(0.0, 0.46), (0.38, 0.46), (0.46, 0.58), (0.485, 0.72), (0.465, 0.88), (0.43, 1.02), (0.35, 1.13), (0.22, 1.20), (0.0, 1.21)], n=28, scale=(1.0, 0.84, 1.0))
	cloth(b, "coat_green", [(0.475, 0.74), (0.51, 0.60), (0.56, 0.44), (0.62, 0.29)], -80, 260, 10, 0.034, 1.0, 0.86, nu=66, trim="cloth_trim", trim_r=0.016, back="lining", ragged=0.012)
	for sx in (-1, 1):
		tube(b, "cloth_trim", [V(sx * 0.055, -0.418, 1.00 - 0.10 * k) + V(0, -0.012 * k, 0) for k in range(4)], 0.012, n=5)
	for k in range(4):
		z = 1.00 - k * 0.088
		y = -0.385 - 0.012 * k
		tube(b, "rope", [(-0.085, y, z), (0.085, y, z)], 0.012, n=5)
		tube(b, "horn", [(0.050, y - 0.018, z - 0.022), (0.075, y - 0.020, z + 0.022)], 0.016, n=6)
	lathe(b, "leather", [(0.485, 0.665), (0.505, 0.67), (0.505, 0.745), (0.485, 0.75)], n=30, scale=(1.0, 0.85, 1.0), tint=1.05)
	buckle(b, (0.0, -0.442, 0.707), 0.135, 0.115)
	pouch(b, (-0.300, -0.360, 0.61), 0.200, 0.190, 0.11, 34)
	# an oil can and her account book at the belt
	c = V(0.375, -0.265, 0.545)
	lathe(b, "brass", [(0.0, 0.0), (0.082, 0.0), (0.088, 0.02), (0.080, 0.12), (0.045, 0.165), (0.020, 0.185), (0.0, 0.19)], c, n=16)
	tube(b, "brass", [c + V(0.02, -0.05, 0.10), c + V(0.06, -0.12, 0.16), c + V(0.07, -0.15, 0.22)], [0.018, 0.012, 0.007], n=6)
	torus(b, "brass_old", 0.045, 0.009, c + V(0, 0, 0.20), rot=(90, 0, 40), seg=12, segr=5)
	box(b, "leather", (0.15, 0.050, 0.19), (0.150, -0.478, 0.575), (8, 0, 16), bevel=0.010, tint=1.3)
	box(b, "paper", (0.135, 0.040, 0.175), (0.157, -0.482, 0.575), (8, 0, 16), bevel=0.004)
	# cape, thick knitted scarf
	cloth(b, "coat_green", [(0.21, 1.235), (0.34, 1.185), (0.465, 1.09), (0.545, 0.97), (0.590, 0.865)], -56, 236, 8, 0.024, 1.0, 0.82, nu=58, trim="cloth_trim", trim_r=0.016, back="lining", ragged=0.010)
	for k, (r_, z, th) in enumerate(((0.185, 1.170, 0.062), (0.195, 1.220, 0.060), (0.165, 1.262, 0.052))):
		pts = [V(math.cos(a) * r_, math.sin(a) * r_ * 0.92 - 0.015, z + 0.016 * math.sin(a * 2 + k * 2)) for a in [i / 20 * 2 * math.pi for i in range(21)]]
		tube(b, "knit_red" if k != 1 else "knit_cream", pts, [th * (1 + 0.10 * math.sin(i * 2.6 + k)) for i in range(21)], n=8)
	slab(b, "knit_red", [(0.10, -0.235, 1.15), (0.135, -0.385, 1.02), (0.130, -0.430, 0.84)], (0.1, -1, 0.1), [0.10, 0.125, 0.13], 0.032, 0, 0.95)
	for k in range(5):
		tube(b, "knit_cream", [(0.080 + 0.025 * k, -0.438, 0.845), (0.078 + 0.026 * k, -0.445, 0.785)], [0.010, 0.007], n=4)
	# the pack: an ash frame, a canvas roll, lanterns and a kettle hung all over it
	for sx in (-1, 1):
		beam(b, (sx * 0.27, 0.50, 0.55), (sx * 0.30, 0.46, 1.86), 0.055, 0.055, "timber", up=(0, 1, 0))
	for z in (0.70, 1.15, 1.62):
		beam(b, (-0.36, 0.49 - 0.02 * z, z), (0.36, 0.49 - 0.02 * z, z), 0.045, 0.045, "timber")
	box(b, "leather", (0.50, 0.27, 0.58), (0, 0.40, 0.94), bevel=0.06, seg=2)
	for x in (-0.13, 0.13):
		box(b, "leather", (0.05, 0.29, 0.60), (x, 0.40, 0.94), bevel=0.01, tint=0.65)
		box(b, "brass", (0.07, 0.02, 0.05), (x, 0.55, 0.98), bevel=0.005)
	tube(b, "canvas_teal", [(-0.40, 0.42, 1.36), (0.40, 0.42, 1.36)], 0.115, n=14)
	for x in (-0.24, 0.24):
		torus(b, "leather", 0.118, 0.018, (x, 0.42, 1.36), rot=(0, 90, 0), seg=16, segr=5)
	for (lx, lz, s_) in ((-0.42, 1.66, 0.92), (0.42, 1.66, 0.92), (-0.47, 1.18, 0.80), (0.47, 1.18, 0.80), (0.0, 1.98, 1.0)):
		tube(b, "timber", [(lx * 0.75, 0.47, lz + 0.02), (lx * 1.10, 0.48, lz + 0.03)], 0.018, n=5) if lx else beam(b, (0, 0.46, 1.60), (0, 0.46, 2.0), 0.04, 0.04, "timber", up=(0, 1, 0))
		lantern_big(b, V(lx * 1.10, 0.48 if lx else 0.52, lz + 0.05), s_)
	for sx in (-1, 1):
		slab(b, "leather", [(sx * 0.235, -0.335, 0.80), (sx * 0.250, -0.375, 0.98), (sx * 0.245, -0.205, 1.17), (sx * 0.22, 0.15, 1.16)], (0, -0.7, 0.5), 0.070, 0.022, 0, 0.9)
	part("head", "body", (0, 0, 1.22))
	h = "head"
	hc = V(0, -0.045, 1.475)
	sphere(h, "skin", 0.225, hc, scale=(1.04, 0.95, 0.99), seg=22, rings=15)
	sphere(h, "skin", 0.13, hc + V(0, -0.075, -0.125), scale=(1.25, 0.95, 0.75), seg=12, rings=8)
	sphere(h, "skin", 0.050, hc + V(0, -0.222, -0.020), scale=(1.05, 0.95, 0.90), seg=10, rings=7, tint=0.92)
	for sx in (-1, 1):
		e = hc + V(sx * 0.084, -0.188, 0.038)
		sphere(h, "white", 0.034, e, scale=(1.05, 0.5, 0.75), seg=10, rings=7)
		sphere(h, "eye_dark", 0.019, e + V(0, -0.014, 0), seg=8, rings=6)
		sphere(h, "white", 0.007, e + V(0.008, -0.031, 0.009), seg=5, rings=4)
		torus(h, "brass", 0.056, 0.0085, e + V(0, -0.028, -0.004), rot=(84, 0, sx * 12), seg=18, segr=5)
		tube(h, "brass", [e + V(sx * 0.054, -0.018, 0.0), hc + V(sx * 0.215, -0.02, 0.040)], 0.006, n=4)
		lock(h, "hair_silver", bez(e + V(-sx * 0.040, -0.018, 0.055), e + V(sx * 0.005, -0.030, 0.082), e + V(sx * 0.058, 0.004, 0.050), 4), 0.018, 5, 1.0)
		sphere(h, "knit_red", 0.040, hc + V(sx * 0.132, -0.158, -0.052), scale=(1, 0.45, 0.8), seg=8, rings=5, tint=1.25)
		sphere(h, "skin", 0.046, hc + V(sx * 0.222, 0.0, -0.005), scale=(0.5, 0.85, 1.1), seg=8, rings=6, tint=0.92)
		torus(h, "gold", 0.024, 0.006, hc + V(sx * 0.236, -0.005, -0.068), rot=(0, 90, 0), seg=10, segr=4)
		for k in range(4):
			a = math.radians(-60 + 18 * k)
			q = hc + V(sx * math.cos(a) * 0.215, math.sin(a) * 0.205, 0.105)
			lock(h, "hair_silver", bez(q, q + V(sx * 0.045, -0.02, -0.055), hc + V(sx * 0.232, 0.02, -0.075), 5), 0.036, 6)
		# a thick plait over each shoulder
		p0 = hc + V(sx * 0.215, 0.015, -0.075)
		for k in range(8):
			t = k / 7
			q = p0 + V(sx * 0.050 * math.sin(t * 2.6), -0.205 * t ** 0.7, -0.40 * t)
			sphere(h, "hair_silver", 1.0, q, scale=(0.052 * (1 - 0.35 * t), 0.050 * (1 - 0.35 * t), 0.040), rot=(20, 28 * (1 if k % 2 else -1), 0), seg=9, rings=6, tint=0.9 + 0.12 * (k % 2))
		q = p0 + V(sx * 0.050 * math.sin(2.75), -0.21, -0.43)
		torus(h, "knit_red", 0.030, 0.012, q, seg=10, segr=5)
		for k in range(4):
			lock(h, "hair_silver", [q, q + V(0.012 * (k - 1.5), -0.005, -0.040), q + V(0.018 * (k - 1.5), 0, -0.085)], 0.017, 4)
	tube(h, "brass", [hc + V(-0.032, -0.224, 0.040), hc + V(0, -0.232, 0.050), hc + V(0.032, -0.224, 0.040)], 0.007, n=4)
	tube(h, "mouth", [hc + V(-0.062, -0.200, -0.080), hc + V(-0.020, -0.222, -0.104), hc + V(0.030, -0.220, -0.102), hc + V(0.074, -0.194, -0.070)], [0.006, 0.013, 0.013, 0.006], n=6)
	# the sou'wester: a stitched crown, brim turned up in front and long behind
	lathe(h, "yellow", [(0.236, 0.070), (0.246, 0.110), (0.238, 0.190), (0.195, 0.265), (0.110, 0.312), (0.0, 0.325)], hc, n=24, scale=(1.0, 1.02, 1.0))
	for k in range(6):
		a = k * math.pi / 3 + 0.5
		tube(h, "leather", [hc + V(math.cos(a) * r_, math.sin(a) * r_ * 1.02, z) for r_, z in ((0.250, 0.110), (0.243, 0.190), (0.200, 0.267), (0.113, 0.316), (0.02, 0.330))], 0.006, n=4)
	nu = 36
	for flip in (False, True):
		bm = bmesh.new()
		rows = []
		for j in range(5):
			t = j / 4
			row = []
			for i in range(nu):
				a = i / nu * 2 * math.pi
				back = max(0.0, math.sin(a))
				fr = max(0.0, -math.sin(a))
				r_ = 0.232 + t * (0.145 + 0.185 * back ** 1.5)
				z = 0.090 - t * (0.055 + 0.170 * back ** 1.4) + 0.110 * fr ** 2 * t ** 1.6 + 0.008 * math.sin(a * 5) * t
				row.append(bm.verts.new(hc + V(math.cos(a) * r_, math.sin(a) * r_ * 1.02, z - (0.016 if flip else 0))))
			rows.append(row)
		for j in range(4):
			for i in range(nu):
				f = (rows[j][i], rows[j + 1][i], rows[j + 1][(i + 1) % nu], rows[j][(i + 1) % nu])
				bm.faces.new(tuple(reversed(f)) if flip else f)
		if not flip:
			edge = [v.co.copy() for v in rows[4]]
		kit._put(h, bm, "yellow", (0, 0, 0), (0, 0, 0), 0.8 if flip else 1.0, True)
	tube(h, "leather", edge + [edge[0]], 0.013, n=5)
	lathe(h, "leather", [(0.247, 0.085), (0.257, 0.09), (0.257, 0.135), (0.247, 0.14)], hc, n=26, scale=(1.0, 1.02, 1.0))
	star(h, hc + V(0, -0.268, 0.118), (0, -1, 0.1), 0.042)
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.445, 0.0, 1.05)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.105, 0.010, -0.235)
		hd = el + V(sd * 0.030, -0.050, -0.245)
		tube("arm_" + nm, "coat_green", [sh + V(-sd * 0.03, 0, 0.05), sh.lerp(el, 0.5) + V(sd * 0.02, 0, 0), el], [0.135, 0.138, 0.125], n=10)
		part("fore_" + nm, "arm_" + nm, el)
		tube("fore_" + nm, "coat_green", [el + V(0, 0, 0.02), el.lerp(hd, 0.45), el.lerp(hd, 0.60)], [0.125, 0.125, 0.132], n=10, tint=0.95)
		torus("fore_" + nm, "cloth_trim", 0.124, 0.018, el.lerp(hd, 0.60), rot=rot_to(hd - el), seg=16, segr=5)
		tube("fore_" + nm, "knit_cream", [el.lerp(hd, 0.58), el.lerp(hd, 0.84)], [0.092, 0.075], n=10)
		fist("fore_" + nm, hd, 1.20, "leather", "skin", sd)
		if nm == "R":
			# the pole she leans on, a lantern swinging from its crook
			q = hd + V(-0.01, -0.02, -0.055)
			tube("fore_R", "timber", [V(q.x, q.y, 0.03), V(q.x, q.y, 1.0), V(q.x + 0.01, q.y, 2.02), V(q.x + 0.10, q.y, 2.17), V(q.x + 0.23, q.y, 2.18), V(q.x + 0.29, q.y, 2.10)], [0.030, 0.032, 0.029, 0.027, 0.025, 0.022], n=8)
			lathe("fore_R", "brass_old", [(0.030, 0.0), (0.040, 0.01), (0.040, 0.10), (0.030, 0.11)], (q.x, q.y, 0.0), n=10)
			for k in range(5):
				torus("fore_R", "rope", 0.036, 0.010, (q.x, q.y, 1.02 + k * 0.022), seg=10, segr=4)
			lp = lantern_big("fore_R", V(q.x + 0.29, q.y, 2.13), 1.30)
			marker("lamp", tuple(lp), "fore_R")
	build_objects()
	still = {"arm_R": lambda ph: (None, (0, 0, 0), None), "fore_R": lambda ph: (None, (0, 0, 0), None)}
	walk, idle = walk_spec(18, 22, 14, 10, 0.026, 5.0, extra_walk=still, extra_idle=still)
	wave_ = dict(still)
	wave_.update({"arm_L": lambda ph: (None, (0, 122 + S(ph, 5), 0), None), "fore_L": lambda ph: (None, (0, 18 + S(ph * 2, 24), 0), None),
		"head": lambda ph: (None, (-4, 0, S(ph, 6)), None), "body": lambda ph: ((0, 0, abs(S(ph, 0.02))), (0, S(ph, 2), 0), None)})
	anims(limbs({"walk": (22, walk), "idle": (72, idle), "wave": (24, wave_)}), n=16)
	export("trader", ao_dist=0.22, ao_k=0.55)


def trader_boat():
	"""Old Wen's barge: broad and slow, a striped awning, lamp oil and crates stacked under it, and lanterns strung from end to end"""
	reset(903)
	p = "boat"
	part(p)
	L, W = 6.2, 2.5
	def at(t, s, sy):
		half = W / 2 * min(1.0, math.sin(math.pi * min(1, max(0, 0.05 + 0.90 * t))) ** 0.36)
		a = s * math.pi / 2
		z = -0.45 + 1.15 * s ** 1.5 + 0.42 * abs(t - 0.5) ** 2.4 * 5.0 * s
		return V((t - 0.5) * L * (0.90 + 0.10 * s), sy * half * math.sin(a) ** 0.55, z)
	n, rows = 12, 7
	for sy in (-1, 1):
		for j in range(rows):
			s0, s1 = 0.10 + 0.90 * j / rows, 0.10 + 0.90 * (j + 1) / rows
			pts, nr, ws = [], [], []
			for i in range(n + 1):
				t = i / n
				a, b = at(t, s0, sy), at(t, s1, sy)
				pts.append((a + b) / 2)
				nr.append(V((t - 0.5) * 0.9, sy, -0.5 * (1 - s1)))
				ws.append((b - a).length * 1.10 + 0.01)
			slab(p, "timber" if j < 2 else ("plank_teal" if j < 6 else "cream"), pts, nr, ws, 0.050, 0, rnd(0.82, 1.15))
		run = [at(i / 14, 1.0, sy) for i in range(15)]
		slab(p, "timber", [q + V(0, sy * 0.02, 0.02) for q in run], (0, 0, 1), 0.17, 0.070, 0, 1.0)
		tube(p, "brass_old", [at(i / 14, 0.84, sy) + V(0, sy * 0.055, 0) for i in range(15)], 0.028, n=6)
		for x in (-1.5, 0.0, 1.5):
			wave(p, at(0.5 + x / L, 0.62, sy) + V(0, sy * 0.055, 0), (-sy, 0, 0), (0, 0, 1), 0.34, "cream", 0.028)
		for x in (-1.9, 0.1, 1.9):
			fd = at(0.5 + x / L, 0.80, sy) + V(0, sy * 0.17, -0.10)
			torus(p, "rope", 0.13, 0.055, fd, rot=(90, 0, 0), seg=14, segr=7)
			rope(p, [fd + V(0, 0, 0.14), at(0.5 + x / L, 1.0, sy) + V(0, sy * 0.05, 0.05)], 0.018)
	for e, sg in ((0.0, -1), (1.0, 1)):
		q0, q1 = at(e, 0.2, 1), at(e, 1.0, 1)
		w = abs(q1.y) * 2
		for k in range(4):
			s = 0.18 + 0.24 * k
			a = at(e, s, 1)
			box(p, "plank_teal" if k > 1 else "timber", (0.07, abs(a.y) * 2 + 0.06, 0.32), (a.x + sg * 0.01, 0, a.z), bevel=0.012, tint=rnd(0.85, 1.1))
		tube(p, "timber", [V(a.x, 0, -0.35), V(a.x + sg * 0.20, 0, 0.35), V(a.x + sg * 0.30, 0, 1.25)], [0.10, 0.10, 0.075], n=8)
		sphere(p, "brass", 0.11, (a.x + sg * 0.31, 0, 1.32), seg=12, rings=8)
	D = 0.42
	for k in range(14):
		y = -1.10 + (k + 0.5) * 2.2 / 14
		m = L * 0.84 - max(0, abs(y) - 0.40) * 2.7
		box(p, "wood" if k % 3 else "timber", (m, 0.150, 0.05), (0, y, D), bevel=0.010, tint=rnd(0.8, 1.15))
	# the awning on turned posts, striped cloth sagging between the bars
	x0, x1, zt = -2.05, 0.75, 2.50
	for x in (x0, (x0 + x1) / 2, x1):
		for y in (-0.98, 0.98):
			lathe(p, "timber", [(0.060, 0.0), (0.070, 0.05), (0.048, 0.12), (0.052, 0.95), (0.072, 1.02), (0.048, 1.09), (0.044, zt - D - 0.05)], (x, y, D), n=10)
		beam(p, (x, -1.10, zt - 0.05), (x, 1.10, zt - 0.05), 0.07, 0.07, "timber")
	nx, ny = 18, 14
	for flip in (False, True):
		for tone in (0, 1):
			bm = bmesh.new()
			def S_(i, j):
				u, v = i / nx, j / ny
				y = -1.32 + 2.64 * v
				z = zt + 0.34 * math.cos((v - 0.5) * math.pi) ** 0.8 - 0.05 * math.sin(u * 2 * math.pi) ** 2 - (0.02 if flip else 0)
				return V(x0 - 0.18 + (x1 - x0 + 0.36) * u, y, z)
			for i in range(nx):
				if (i // 2) % 2 != tone:
					continue
				for j in range(ny):
					f = [bm.verts.new(q) for q in (S_(i, j), S_(i + 1, j), S_(i + 1, j + 1), S_(i, j + 1))]
					bm.faces.new(tuple(reversed(f)) if flip else tuple(f))
				for j, sy in ((0, -1), (ny, 1)):
					a, b = S_(i, j), S_(i + 1, j)
					d = V(0, sy * 0.03, -0.24)
					m = (a + b) / 2 + d * (1.25 if i % 2 else 1.25)
					f = [bm.verts.new(q) for q in (a, a + d * 0.8, m, b + d * 0.8, b)]
					bm.faces.new(tuple(f) if (sy > 0) == flip else tuple(reversed(f)))
			bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
			kit._put(p, bm, "canvas_teal" if tone else "cream", (0, 0, 0), (0, 0, 0), 0.8 if flip else 1.0, True)
	# what she carries: oil casks, crates, a table of jars, coils and nets
	for k, (x, y, s) in enumerate(((-1.75, -0.55, 1.05), (-1.75, 0.10, 1.05), (-1.70, 0.72, 1.0), (-1.12, 0.68, 0.95))):
		barrel_on(p, (x, y, D + 0.03), s)
	for q in (V(-1.75, -0.22, D + 0.78),):
		barrel_on(p, q, 0.85)
	crate_on(p, V(-0.40, 0.62, D + 0.03), 0.60, 6)
	crate_on(p, V(0.25, 0.68, D + 0.03), 0.52, -9)
	crate_on(p, V(-0.33, 0.62, D + 0.64), 0.42, 20)
	crate_on(p, V(2.05, 0.55, D + 0.03), 0.48, 14)
	beam(p, (-1.05, -0.72, D + 0.62), (0.45, -0.72, D + 0.62), 0.46, 0.06, "timber")
	for x in (-0.95, 0.35):
		beam(p, (x, -0.72, D), (x, -0.72, D + 0.60), 0.08, 0.36, "timber_dark", up=(0, 1, 0))
	for k, m in enumerate(("glass_green", "glass_blue", "bottle", "glass_rose", "glass_green", "glass_blue")):
		c = V(-0.92 + 0.23 * k, -0.70 + 0.09 * (k % 2), D + 0.65)
		lathe(p, m, [(0.0, 0.0), (0.060, 0.0), (0.070, 0.03), (0.070, 0.12), (0.035, 0.17), (0.030, 0.21), (0.0, 0.215)], c, n=12)
		cyl(p, "wood", 0.028, 0.04, c + V(0, 0, 0.21), n=8)
	coil(p, (1.35, -0.62, D + 0.03), 0.26, 4, 0.050)
	coil(p, (2.15, -0.45, D + 0.03), 0.18, 3, 0.040)
	for x, y in ((1.35, 0.85), (-2.45, -0.75)):
		c = V(x, y, D + 0.03)
		lathe(p, "brass_old", [(0.0, 0.0), (0.15, 0.0), (0.16, 0.03), (0.15, 0.30), (0.07, 0.38), (0.05, 0.44), (0.0, 0.45)], c, n=16)
		torus(p, "brass", 0.075, 0.014, c + V(0, 0, 0.48), rot=(90, 0, 0), seg=12, segr=5)
	# lantern lines, bow lamp, sweep oar and a pennant
	for sy in (-1, 1):
		for k in range(5):
			lantern_big(p, V(x0 + (x1 - x0) * k / 4, sy * 1.34, zt - 0.22), 1.05)
	b = V(2.62, 0, 0.75)
	tube(p, "timber", [b, b + V(0.05, 0, 1.0), b + V(0.25, 0, 1.55), b + V(0.62, 0, 1.70), b + V(0.80, 0, 1.55)], [0.070, 0.062, 0.055, 0.048, 0.040], n=8)
	lp = lantern_big(p, b + V(0.80, 0, 1.60), 1.75)
	marker("lamp", (-lp.x, lp.y, lp.z), p)
	line = sag(V(x1, 0, zt + 0.32), b + V(0.25, 0, 1.55), 0.22, 12)
	rope(p, line, 0.020)
	for k, q in enumerate(line[2:-1:2]):
		star(p, q - V(0, 0, 0.09), (0, -1, 0), 0.075, 0.2 * k)
	beam(p, (-2.55, 0.30, 0.95), (-4.25, 0.62, 0.02), 0.075, 0.075, "timber")
	beam(p, (-3.75, 0.53, 0.30), (-4.35, 0.64, -0.03), 0.26, 0.045, "timber")
	tube(p, "timber", [(-2.45, 0, D), (-2.45, 0, 3.30)], [0.055, 0.035], n=8)
	pennant(p, V(-2.45, -0.02, 3.18), 0.46, 0.75, "canvas_teal")
	sphere(p, "brass", 0.060, (-2.45, 0, 3.33), seg=8, rings=6)
	# she comes in from the east: turn her end for end, so the shop side still faces us
	for bm, _a, _b in P(p).chunks:
		bmesh.ops.transform(bm, matrix=Matrix.Scale(-1, 4, V(1, 0, 0)), verts=bm.verts)
		bmesh.ops.reverse_faces(bm, faces=bm.faces)
	build_objects()
	export("trader_boat", ao_dist=0.5)


# ------------------------------------------------------------------ what her goods become on the island
def deco_lanterns():
	"""sea-glass lights: three coloured floats hung from a crooked post"""
	reset(910)
	p = "d"
	part(p)
	stone_base(p, 0.40, 0.40, 0.26, "lh_grey", (0, 0, 0), row=0.26, blen=0.22)
	tube(p, "timber", bez(V(0, 0, 0.2), V(-0.18, 0, 1.3), V(0.10, 0, 2.15), 7), [0.075, 0.068, 0.062, 0.058, 0.054, 0.050, 0.046, 0.042], n=9)
	arms = [(V(0.08, 0, 2.05), V(0.75, 0, 2.12), "glass_blue", 0.42), (V(0.02, 0, 1.92), V(-0.62, 0, 2.02), "glass_green", 0.60), (V(-0.02, 0, 1.72), V(0.55, -0.05, 1.70), "glass_rose", 0.36)]
	for a, b, m, L in arms:
		tube(p, "timber", bez(a, a.lerp(b, 0.5) + V(0, 0, 0.10), b, 4), [0.040, 0.034, 0.030, 0.026, 0.022], n=7)
		c = b - V(0, 0, L)
		rope(p, [b, c + V(0, 0, 0.15)], 0.013)
		sphere(p, m, 0.155, c, seg=18, rings=12)
		for k in range(4):
			t = [c + around(0.162 * math.cos(q), k * math.pi / 4 * 1.0 + 0.0, 0.162 * math.sin(q)) for q in [i / 12 * 2 * math.pi for i in range(13)]]
			tube(p, "rope", t, 0.009, n=4)
		for z in (-0.07, 0.07):
			torus(p, "rope", 0.146, 0.009, c + V(0, 0, z), seg=18, segr=4)
	lashing(p, V(0.0, 0, 1.90), (0, 0, 1), 0.055, 5, 0.016)
	marker("light", (0.1, 0, 1.6), p)
	build_objects()
	export("deco_lanterns", ao_dist=0.25)


def deco_flowers():
	"""a sawn-off cask full of flowers"""
	reset(911)
	p = "d"
	part(p)
	n = 14
	for k in range(n):
		a = k * 2 * math.pi / n
		pts = [around(r_, a, z) for r_, z in ((0.36, 0.0), (0.41, 0.18), (0.43, 0.36 + rnd(-0.01, 0.02)))]
		slab(p, "timber" if k % 3 else "wood", pts, (math.cos(a), math.sin(a), 0), [0.155, 0.178, 0.188], 0.035, 0.01, rnd(0.8, 1.15))
	for z, r_ in ((0.08, 0.402), (0.28, 0.442)):
		lathe(p, "brass_old", [(r_, z - 0.026), (r_ + 0.012, z - 0.02), (r_ + 0.012, z + 0.02), (r_, z + 0.026)], n=24, smooth=False)
	cyl(p, "soil", 0.38, 0.06, (0, 0, 0.26), n=16)
	PC.foliage(p, "leaf", (0, 0, 0.44), 0.40, 120, 0.17, 0.62)
	sphere(p, "leaf", 1.0, (0, 0, 0.42), scale=(0.33, 0.33, 0.20), seg=10, rings=7, tint=0.5)
	for k in range(22):
		a, r_ = k * 2.4, 0.40 * math.sqrt((k + 0.5) / 22)
		c = around(r_, a, 0.44 + 0.30 * math.sqrt(max(0.0, 1 - (r_ / 0.46) ** 2)) + rnd(0.0, 0.06))
		d = (c - V(0, 0, 0.30)).normalized()
		u = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.97 else V(1, 0, 0)
		w = d.cross(u)
		m = ("petal_red", "petal_gold", "petal_white")[k % 3]
		for i in range(6):
			b = i * math.pi / 3 + k
			o = u * math.cos(b) + w * math.sin(b)
			leaf(p, m, [c, c + o * 0.045 + d * 0.018, c + o * 0.085 + d * 0.006], 0.060, d.cross(o), 0, rnd(0.9, 1.15))
		sphere(p, "brass" if m != "petal_gold" else "leather", 0.018, c + d * 0.014, seg=6, rings=4)
	for k in range(6):
		PC.vine(p, around(0.40, k * 1.05 + 0.4, 0.42), rnd(0.2, 0.36), around(0.2, k * 1.05 + 0.4, 0), 0.085, "leaf")
	build_objects()
	export("deco_flowers", ao_dist=0.2)


def deco_bunting():
	"""signal flags strung between two short masts"""
	reset(912)
	p = "d"
	part(p)
	L = 3.4
	for sx in (-1, 1):
		stone_base(p, 0.34, 0.34, 0.20, "lh_grey", (sx * L / 2, 0, 0), row=0.20, blen=0.18)
		tube(p, "timber", [(sx * L / 2, 0, 0.15), (sx * (L / 2 + 0.06), 0, 2.55)], [0.058, 0.040], n=8)
		sphere(p, "brass", 0.066, (sx * (L / 2 + 0.06), 0, 2.60), seg=10, rings=7)
	line = sag(V(-L / 2 - 0.05, 0, 2.48), V(L / 2 + 0.05, 0, 2.48), 0.50, 28)
	rope(p, line, 0.016)
	cols = ["canvas_teal", "cream", "scarf_teal", "sail_amber", "knit_red"]
	for k in range(9):
		a, b = line[1 + k * 3], line[3 + k * 3]
		m = (a + b) / 2
		bm = bmesh.new()
		H_ = 0.46
		for flip in (False, True):
			g = []
			for j in range(5):
				t = j / 4
				for i in (0, 1):
					q = (a if i == 0 else b).lerp(m, t * 0.98) - V(0, 0, H_ * t)
					g.append(bm.verts.new(q + V(0, 0.06 * math.sin(t * 3 + k) * t + (0.006 if flip else 0), 0)))
			for j in range(4):
				f = (g[j * 2], g[j * 2 + 2], g[j * 2 + 3], g[j * 2 + 1])
				bm.faces.new(tuple(reversed(f)) if flip else f)
		kit._put(p, bm, cols[k % 5], (0, 0, 0), (0, 0, 0), 1.0, False)
	build_objects()
	export("deco_bunting", ao_dist=0.25)


# ------------------------------------------------------------------ her wares, for the pictures in the shop
def ware(name):
	def go(fn):
		def run():
			reset(920)
			part("w")
			fn("w")
			build_objects()
			export("ware_" + name, ao_dist=0.12)
		ALL["ware_" + name] = run
		return fn
	return go


ALL = {"trader": trader, "trader_boat": trader_boat, "deco_lanterns": deco_lanterns, "deco_flowers": deco_flowers, "deco_bunting": deco_bunting}


@ware("oil")
def _(p):
	lathe(p, "brass", [(0.0, 0.0), (0.24, 0.0), (0.26, 0.04), (0.25, 0.34), (0.17, 0.46), (0.07, 0.52), (0.06, 0.58), (0.0, 0.59)], n=24)
	for z in (0.06, 0.31):
		torus(p, "brass_old", 0.256, 0.016, (0, 0, z), seg=26, segr=6)
	tube(p, "brass", bez(V(0.20, 0, 0.20), V(0.40, 0, 0.32), V(0.50, 0, 0.60), 6), [0.050, 0.042, 0.036, 0.030, 0.026, 0.022, 0.020], n=9)
	tube(p, "timber", bez(V(-0.20, 0, 0.40), V(-0.42, 0, 0.70), V(0.04, 0, 0.66), 7), 0.026, n=8)
	wave(p, (0, -0.262, 0.18), (1, 0, 0), (0, 0, 1), 0.16, "cream", 0.016)


@ware("tank")
def _(p):
	barrel_on(p, (0, 0, 0), 1.0)
	for sz in (0.12, 0.5):
		pass
	cyl(p, "brass", 0.045, 0.16, (0, -0.28, 0.16), rot=(90, 0, 0), n=12)
	torus(p, "brass", 0.05, 0.014, (0, -0.42, 0.24), rot=(90, 0, 0), seg=12, segr=5)
	cyl(p, "brass", 0.012, 0.06, (0, -0.42, 0.16), n=6)
	lathe(p, "brass", [(0.0, 0.0), (0.10, 0.0), (0.10, 0.03), (0.05, 0.06), (0.05, 0.12), (0.12, 0.20), (0.11, 0.21), (0.0, 0.16)], (0, 0, 0.69), n=16)


def _shell(p, c, tilt=0.0, s=1.0, rot=0.0):
	M = Euler((0, math.radians(tilt), math.radians(rot))).to_matrix()
	lathe(p, "flare_red", [(0.0, 0.0), (0.085 * s, 0.0), (0.085 * s, 0.36 * s), (0.0, 0.36 * s)], c, n=16, rot=M, smooth=False)
	for z in (0.03, 0.31):
		torus(p, "brass", 0.088 * s, 0.014 * s, V(c) + M @ V(0, 0, z * s), rot=M, seg=18, segr=5)
	lathe(p, "brass", [(0.088 * s, 0.36 * s), (0.060 * s, 0.43 * s), (0.020 * s, 0.49 * s), (0.0, 0.50 * s)], c, n=16, rot=M)
	q = [V(c) + M @ V(math.cos(a) * 0.088 * s, math.sin(a) * 0.088 * s, 0.17 * s) for a in [k / 18 * 2 * math.pi for k in range(19)]]
	tube(p, "cream", q, 0.018 * s, n=5)


@ware("shell")
def _(p):
	_shell(p, (0, 0, 0), 0, 1.25)
	_shell(p, (-0.36, -0.16, 0.10), 88, 1.1, 24)


@ware("rack")
def _(p):
	for z in (0.10, 0.42):
		beam(p, (-0.44, 0.05, z), (0.44, 0.05, z), 0.24, 0.05, "timber")
	for x in (-0.44, 0.44):
		beam(p, (x, 0.05, 0.0), (x, 0.05, 0.72), 0.24, 0.05, "timber", up=(0, 1, 0), straps=(0.2, 0.8))
	for k in range(3):
		_shell(p, (-0.26 + 0.26 * k, 0.02, 0.13), 0, 1.12)
	wave(p, (0, -0.09, 0.10), (1, 0, 0), (0, 0, 1), 0.16, "cream", 0.014)


@ware("heads")
def _(p):
	for k, (x, r) in enumerate(((-0.20, -18), (0.0, 0), (0.20, 18))):
		n0 = len(P(p).chunks)
		tube(p, "timber", [(0, 0, 0.0), (0, 0, 0.42)], 0.030, n=8)
		cone(p, "brass", 0.055, 0.10, (0, 0, 0.40), r2=0.035, n=10)
		for a in range(4):
			b = a * math.pi / 2
			slab(p, "steel", [around(0.012, b, 0.86), around(0.075, b, 0.62), around(0.125, b, 0.50)], around(1, b + math.pi / 2, 0), [0.02, 0.085, 0.03], 0.022)
		cone(p, "steel", 0.040, 0.42, (0, 0, 0.48), n=8)
		lashing(p, V(0, 0, 0.36), (0, 0, 1), 0.033, 5, 0.012)
		M = Matrix.Translation(V(x * 0.4, -0.05 * k, 0)) @ Euler((0, math.radians(r), 0)).to_matrix().to_4x4()
		for bm, _a, _b in P(p).chunks[n0:]:
			bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


@ware("rope")
def _(p):
	coil(p, (0, 0, 0), 0.34, 5, 0.062)
	lathe(p, "bronze", [(0.20, 0.0), (0.21, 0.02), (0.15, 0.10), (0.12, 0.24), (0.07, 0.31), (0.0, 0.33)], (0.02, -0.02, 0.30), n=20)
	torus(p, "bronze", 0.045, 0.014, (0.02, -0.02, 0.66), rot=(90, 0, 0), seg=12, segr=5)


@ware("glass")
def _(p):
	n0 = len(P(p).chunks)
	lathe(p, "glass_blue", [(0.13, 0.0), (0.20, 0.10), (0.21, 0.24), (0.17, 0.38), (0.10, 0.46)], n=22)
	for z, r_ in ((0.0, 0.14), (0.46, 0.11)):
		torus(p, "brass", r_, 0.022, (0, 0, z + 0.01), seg=22, segr=6)
	for k in range(8):
		a = k * math.pi / 4
		tube(p, "brass", [around(r_ + 0.008, a, z) for r_, z in ((0.13, 0.0), (0.20, 0.10), (0.21, 0.24), (0.17, 0.38), (0.10, 0.46))], 0.010, n=4)
	torus(p, "brass", 0.219, 0.010, (0, 0, 0.18), seg=24, segr=4)
	torus(p, "brass", 0.205, 0.010, (0, 0, 0.30), seg=24, segr=4)


@ware("shutters")
def _(p):
	for sx in (-1, 1):
		for k in range(4):
			box(p, "plank_teal", (0.082, 0.045, 0.80), (sx * (0.065 + 0.087 * k), 0, 0.42), bevel=0.010, tint=rnd(0.85, 1.15))
		for z in (0.16, 0.66):
			beam(p, (sx * 0.03, -0.035, z), (sx * 0.37, -0.035, z), 0.085, 0.030, "brass_old", up=(0, 0, 1))
			for x in (0.08, 0.32):
				bolt(p, (sx * x, -0.058, z), 0.020, "brass")
		beam(p, (sx * 0.05, -0.034, 0.20), (sx * 0.34, -0.034, 0.62), 0.060, 0.028, "timber", up=(0, 0, 1))
	beam(p, (-0.24, -0.075, 0.41), (0.24, -0.075, 0.41), 0.095, 0.050, "timber", up=(0, 0, 1), straps=(0.2, 0.8))


@ware("chart")
def _(p):
	n0 = len(P(p).chunks)
	for flip in (False, True):
		bm = bmesh.new()
		g = [[bm.verts.new(V(-0.36 + 0.72 * i / 10, -0.27 + 0.54 * j / 6, 0.03 + 0.05 * (abs(i - 5) / 5) ** 3 - (0.006 if flip else 0))) for i in range(11)] for j in range(7)]
		for j in range(6):
			for i in range(10):
				f = (g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])
				bm.faces.new(tuple(reversed(f)) if flip else f)
		kit._put(p, bm, "paper", (0, 0, 0), (0, 0, 0), 1.0, True)
	for sx in (-1, 1):
		tube(p, "paper", [(sx * 0.37, -0.28, 0.085), (sx * 0.37, 0.28, 0.085)], 0.045, n=12)
	for c, r_ in (((-0.12, 0.06), 0.09), ((0.14, -0.05), 0.07), ((0.06, 0.15), 0.045)):
		q = [V(c[0] + math.cos(a) * r_ * (1 + 0.25 * math.sin(a * 3 + r_ * 40)), c[1] + math.sin(a) * r_ * 0.8, 0.040) for a in [k / 18 * 2 * math.pi for k in range(19)]]
		tube(p, "leather", q, 0.007, n=4)
	for k in range(6):
		a, b = V(-0.05, -0.02, 0.04).lerp(V(0.10, -0.03, 0.04), k / 6), V(-0.05, -0.02, 0.04).lerp(V(0.10, -0.03, 0.04), (k + 0.55) / 6)
		tube(p, "flare_red", [a, b], 0.006, n=4)
	star(p, V(-0.22, -0.16, 0.045), (0, 0, 1), 0.065)
	for bm, _a, _b in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Matrix.Translation(V(0, 0, 0.32)) @ Euler((math.radians(52), 0, 0)).to_matrix().to_4x4(), verts=bm.verts)


@ware("bait")
def _(p):
	lathe(p, "clay", [(0.0, 0.0), (0.20, 0.0), (0.26, 0.10), (0.27, 0.22), (0.21, 0.34), (0.23, 0.39), (0.19, 0.39), (0.17, 0.34), (0.0, 0.33)], n=22)
	torus(p, "rope", 0.215, 0.018, (0, 0, 0.335), seg=20, segr=5)
	wave(p, (0, -0.275, 0.18), (1, 0, 0), (0, 0, 1), 0.17, "cream", 0.016)
	for k in range(9):
		a = k * 0.7
		tube(p, "flesh", bez(around(0.10, a, 0.33), around(0.14, a + 0.5, 0.47), around(0.20, a + 0.9, 0.36), 6), [0.020, 0.024, 0.024, 0.022, 0.018, 0.014, 0.007], n=6)


@ware("rumour")
def _(p):
	box(p, "paper", (0.56, 0.02, 0.38), (0, 0, 0.30), (14, 0, -4), bevel=0.004)
	for sx in (-1, 1):
		tube(p, "leather", [(sx * 0.27, -0.062, 0.475), (0, -0.030, 0.285)], 0.006, n=4)
	lathe(p, "flare_red", [(0.0, 0.0), (0.070, 0.0), (0.078, 0.012), (0.060, 0.026), (0.0, 0.026)], (0, -0.030, 0.285), n=18, rot=(104, 0, 0))
	star(p, V(0, -0.064, 0.292), (0, -1, 0.2), 0.040)


@ware("fittings")
def _(p):
	from towers import big_gear
	n0 = len(P(p).chunks)
	big_gear(p, V(-0.10, 0, 0.30), 0.26, 12, 0.08)
	big_gear(p, V(-0.06, 0.24, 0.18), 0.15, 9, 0.07)
	for bm, _a, _b in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Euler((0, 0, math.radians(-68))).to_matrix().to_4x4(), verts=bm.verts)
	pts = [V(0.05 + 0.085 * math.cos(a), -0.16 + 0.085 * math.sin(a), 0.42 + 0.028 * a / 1.0) for a in [k * 0.5 for k in range(38)]]
	tube(p, "steel", [V(q.x + 0.22, q.y, q.z * 0.62 + 0.12) for q in pts], 0.016, n=6)
	for x, y in ((-0.34, -0.22), (-0.18, -0.26), (0.02, -0.24)):
		lathe(p, "brass", [(0.0, 0.0), (0.030, 0.0), (0.030, 0.10), (0.058, 0.10), (0.058, 0.135), (0.0, 0.15)], (x, y, 0), n=6, smooth=False)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which or (k[:4] == "ware" and "wares" in which):
			fn()
