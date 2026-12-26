"""The fire-raiders, from the Pirate Captain board: the crew and the Captain (their ships are in fleet.py).
Bad humans carry fire: torches, braziers, burning shot. Never a clean lamp. Front = -Y."""
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, barn_patch, chain, weed, Dome
from towers import wave, around
from people import cloth, lock, boots, fist, pouch, buckle, walk_spec, limbs

kit.PAL.update({
	"coat_char":  ((0.115, 0.105, 0.105), 0.85, 0.0, None, 0, 0.15),
	"coat_ash":   ((0.24, 0.20, 0.17), 0.9, 0.0, None, 0, 0.15),
	"scarf_blood": ((0.52, 0.07, 0.04), 0.85, 0.0, None, 0, 0.1),
	"cloth_teal_old": ((0.08, 0.22, 0.23), 0.8, 0.0, None, 0, 0.15),
	"hair_ash":   ((0.60, 0.57, 0.52), 0.9, 0.0, None, 0, 0.1),
	"skin_wind":  ((0.62, 0.38, 0.25), 0.7, 0.0, None, 0, 0.0),
	"hull_char":  ((0.105, 0.085, 0.075), 0.85, 0.0, None, 0, 0.2),
	"hull_char2": ((0.17, 0.12, 0.09), 0.85, 0.0, None, 0, 0.2),
	"hull_blood": ((0.36, 0.06, 0.035), 0.75, 0.0, None, 0, 0.2),
	"sail_ash":   ((0.30, 0.245, 0.205), 0.95, 0.0, None, 0, 0.1),
	"sail_blood": ((0.42, 0.065, 0.04), 0.95, 0.0, None, 0, 0.1),
	"ember":      ((0.55, 0.18, 0.07), 0.8, 0.0, (1.0, 0.30, 0.06), 1.6, 0.0),
	"fire":       ((0.85, 0.16, 0.02), 0.6, 0.0, (1.0, 0.13, 0.005), 0.55, 0.0),
	"fire_core":  ((1.0, 0.48, 0.10), 0.6, 0.0, (1.0, 0.30, 0.02), 0.8, 0.0),
	"sail":       ((0.84, 0.80, 0.70), 0.95, 0.0, None, 0, 0.0),
	"dark_glass": ((0.16, 0.20, 0.22), 0.1, 0.4, None, 0, 0.0),
	"bone":       ((0.80, 0.74, 0.60), 0.8, 0.0, None, 0, 0.1),
	"steel":      kit.PAL.get("steel", ((0.55, 0.57, 0.60), 0.35, 0.7, None, 0, 0.0)),
})


def flame(p, c, s=1.0, n=5, along=None):
	"""tongues of fire, licking to one side. along: which way is up for whatever is burning, if it will be turned over later"""
	c = V(c)
	if along is not None:
		n0 = len(P(p).chunks)
		flame(p, (0, 0, 0), s, n)
		M = Matrix.Translation(c) @ V(0, 0, 1).rotation_difference(V(along).normalized()).to_matrix().to_4x4()
		for bm, _, _ in P(p).chunks[n0:]:
			bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
		return
	for k in range(n):
		a = k * 2 * math.pi / n + 0.4
		r = 0.075 * s
		h = (0.56 + 0.20 * math.sin(k * 2.3)) * s
		q = c + V(math.cos(a) * r, math.sin(a) * r, 0)
		pts = bez(q, q + V(math.cos(a) * 0.045 * s, math.sin(a) * 0.045 * s, h * 0.50), q + V(0.16 * s - math.cos(a) * r, 0.02 * s, h), 5)
		tube(p, "fire", pts, [0.066 * s, 0.088 * s, 0.074 * s, 0.050 * s, 0.024 * s, 0.003], n=6)
	pts = bez(c - V(0, 0, 0.03 * s), c + V(0.02 * s, 0, 0.30 * s), c + V(0.09 * s, 0, 0.58 * s), 5)
	tube(p, "fire_core", pts, [0.070 * s, 0.095 * s, 0.080 * s, 0.052 * s, 0.024 * s, 0.003], n=7)


def brazier(p, c, s=1.0):
	c = V(c)
	lathe(p, "iron", [(0.05 * s, 0.0), (0.24 * s, 0.10 * s), (0.31 * s, 0.26 * s), (0.33 * s, 0.30 * s), (0.27 * s, 0.30 * s), (0.20 * s, 0.14 * s), (0.0, 0.12 * s)], c, n=14, smooth=False)
	for k in range(6):
		a = k * math.pi / 3
		cone(p, "iron", 0.035 * s, 0.16 * s, c + around(0.31 * s, a, 0.28 * s), n=5, rot=rot_to(around(0.4, a, 1)))
	for k in range(5):
		sphere(p, "ember", 0.075 * s, c + around(0.12 * s, k * 1.3, 0.24 * s), seg=7, rings=5)
	flame(p, c + V(0, 0, 0.24 * s), 1.25 * s, 6)


def torch(p, a, d, L=0.62, s=1.0, along=False):
	"""a pitch torch held at a, pointing along d; returns the flame's place"""
	a, d = V(a), V(d).normalized()
	tube(p, "timber_dark", [a - d * 0.16 * s, a + d * L * 0.7 * s], [0.026 * s, 0.032 * s], n=7)
	for k in range(3):
		torus(p, "rope", 0.036 * s, 0.011 * s, a + d * (L * 0.42 + 0.03 * k) * s, rot=rot_to(d), seg=10, segr=4)
	tube(p, "coal", [a + d * L * 0.62 * s, a + d * L * 0.80 * s, a + d * L * 0.92 * s], [0.050 * s, 0.075 * s, 0.055 * s], n=8)
	torus(p, "brass_old", 0.058 * s, 0.014 * s, a + d * L * 0.62 * s, rot=rot_to(d), seg=12, segr=5)
	top = a + d * L * 0.90 * s
	flame(p, top, 0.78 * s, 5, d if along else None)
	return top + V(0.04, 0, 0.18 * s)


def skull_torch(p, c, u, v, s, mat="bone"):
	"""the raiders' mark: a skull with a torch across it, laid flat on cloth or wood"""
	c, u, v = V(c), V(u).normalized(), V(v).normalized()
	n = u.cross(v).normalized()
	R = Matrix((u, v, n)).transposed()
	e = tuple(math.degrees(q) for q in R.to_euler())
	sphere(p, mat, 1.0, c + v * 0.10 * s, scale=(0.30 * s, 0.27 * s, 0.035 * s), rot=e, seg=16, rings=8)
	sphere(p, mat, 1.0, c - v * 0.17 * s, scale=(0.17 * s, 0.14 * s, 0.035 * s), rot=e, seg=12, rings=6)
	for sx in (-1, 1):
		sphere(p, "coal", 1.0, c + u * sx * 0.115 * s + v * 0.06 * s + n * 0.022 * s, scale=(0.075 * s, 0.085 * s, 0.022 * s), rot=e, seg=10, rings=6)
	sphere(p, "coal", 1.0, c - v * 0.055 * s + n * 0.028 * s, scale=(0.030 * s, 0.045 * s, 0.015 * s), rot=e, seg=7, rings=5)
	for k in range(3):
		tube(p, "coal", [c + u * (k - 1) * 0.07 * s - v * 0.15 * s + n * 0.034 * s, c + u * (k - 1) * 0.065 * s - v * 0.27 * s + n * 0.030 * s], 0.011 * s, n=4)
	a, b = c - u * 0.42 * s - v * 0.42 * s + n * 0.03 * s, c + u * 0.36 * s + v * 0.36 * s + n * 0.045 * s
	tube(p, mat, [a, b], 0.032 * s, n=5)
	for k, (w, l) in enumerate(((0.0, 0.34), (0.35, 0.26), (-0.35, 0.26))):
		d = (u + v).normalized() + (u - v).normalized() * w
		tube(p, "scarf_blood" if mat == "bone" else mat, [b, b + d * l * 0.5 * s, b + (d + v * 0.4) * l * s], [0.055 * s, 0.05 * s, 0.004], n=5)


def cutlass(p, h, d, s=1.0):
	"""a broad curved blade out of the fist at h, pointing along d"""
	h, d = V(h), V(d).normalized()
	sd = d.cross(V(0, 1, 0)).normalized()
	pts = [h + d * 0.07 * s, h + d * 0.28 * s + sd * 0.010 * s, h + d * 0.50 * s - sd * 0.005 * s, h + d * 0.70 * s - sd * 0.060 * s, h + d * 0.82 * s - sd * 0.130 * s]
	slab(p, "steel", pts, V(0, 1, 0), [0.060 * s, 0.078 * s, 0.100 * s, 0.085 * s, 0.012 * s], 0.018 * s, 0, 1.1)
	tube(p, "leather", [h - d * 0.07 * s, h + d * 0.05 * s], 0.022 * s, n=6)
	tube(p, "brass_dull", bez(h + d * 0.06 * s + sd * 0.05 * s, h + sd * 0.12 * s, h - d * 0.09 * s, 5), 0.013 * s, n=5)
	slab(p, "brass_dull", [h + d * 0.06 * s - sd * 0.06 * s, h + d * 0.06 * s + sd * 0.07 * s], V(0, 1, 0), 0.035 * s, 0.05 * s)


def person(name, captain=False, seed=360):
	reset(seed)
	part("root")
	k_ = 1.0
	hip = 0.60 if captain else 0.54
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * (0.165 if captain else 0.145)
		part("leg_" + nm, "root", (x, 0, hip))
		tube("leg_" + nm, "coat_ash", [(x, 0, hip + 0.04), (x * 1.08, -0.012, hip - 0.12), (x, 0, 0.32)], [0.135, 0.150, 0.110], n=10)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.33))
		tube("shin_" + nm, "leather", [(x, 0, 0.35), (x, 0.01, 0.20)], [0.108, 0.098], n=10, tint=0.7)
		torus("shin_" + nm, "leather", 0.112, 0.026, (x, 0.0, 0.345), rot=(8, 0, 0), seg=14, segr=5, tint=0.85)
		boots("shin_" + nm, x, 1.20)
		if captain:
			buckle("shin_" + nm, (x, -0.125, 0.20), 0.07, 0.06)
	b = "body"
	part(b, "root", (0, 0, hip))
	dz = hip - 0.54
	coat = "coat_char"
	lathe(b, "coat_ash" if not captain else "leather", [(0.0, 0.50 + dz), (0.31, 0.50 + dz), (0.335, 0.62 + dz), (0.345, 0.78 + dz), (0.37, 0.94 + dz), (0.375, 1.04 + dz), (0.32, 1.15 + dz), (0.20, 1.22 + dz), (0.0, 1.23 + dz)], n=24, scale=(1.0, 0.76, 1.0))
	# the coat, open in front and torn along the hem
	cloth(b, coat, [(0.355, 1.13 + dz), (0.40, 1.00 + dz), (0.385, 0.82 + dz), (0.40, 0.68 + dz), (0.47, 0.50 + dz), (0.55, 0.30 + dz)], -52, 232, 8, 0.036, 1.0, 0.80, nu=52, trim="brass_dull" if captain else None, trim_r=0.013, back="lining", ragged=0.055)
	if captain:
		cloth(b, "cloth_teal_old", [(0.215, 1.24 + dz), (0.34, 1.20 + dz), (0.47, 1.10 + dz), (0.555, 0.99 + dz)], -58, 238, 5, 0.022, 1.0, 0.80, nu=46, trim="brass_dull", trim_r=0.017, back="lining", ragged=0.02)
		cloth(b, "cloth_teal_old", [(0.20, 1.20 + dz), (0.25, 1.27 + dz), (0.29, 1.35 + dz)], -22, 202, 3, 0.010, 1.0, 0.86, nu=34, trim="brass_dull", trim_r=0.014, back="coat_char")
		slab(b, "cloth_teal_old", [V(0.05, -0.345, 0.70 + dz), V(0.06, -0.41, 0.52 + dz), V(0.05, -0.45, 0.30 + dz)], (0, -1, 0.1), [0.20, 0.22, 0.20], 0.022, 0.02)
		wave(b, (0.05, -0.455, 0.42 + dz), (1, 0, 0), (0, 0.15, 1), 0.16, "brass_dull", 0.016)
	# belt, sash and what hangs from them
	lathe(b, "leather", [(0.352, 0.665 + dz), (0.372, 0.67 + dz), (0.372, 0.745 + dz), (0.352, 0.75 + dz)], n=28, scale=(1.0, 0.80, 1.0))
	buckle(b, (0, -0.305, 0.707 + dz), 0.14 if captain else 0.11, 0.12 if captain else 0.09)
	lathe(b, "scarf_blood", [(0.345, 0.76 + dz), (0.368, 0.775 + dz), (0.366, 0.83 + dz), (0.345, 0.845 + dz)], n=28, scale=(1.0, 0.80, 1.0))
	for dx, L in ((0.30, 0.42), (0.36, 0.34)):
		pts = [V(dx, -0.16, 0.80 + dz), V(dx + 0.09, -0.24, 0.80 + dz - L * 0.5), V(dx + 0.15, -0.20, 0.80 + dz - L)]
		slab(b, "scarf_blood", pts, (0.6, -0.8, 0.1), [0.09, 0.11, 0.08], 0.018, 0.03)
	pouch(b, (-0.27, -0.24, 0.62 + dz), 0.13, 0.14, 0.08, 40)
	tube(b, "leather", [(-0.34, -0.05, 1.12 + dz), (-0.16, -0.29, 0.98 + dz), (0.10, -0.31, 0.84 + dz), (0.30, -0.18, 0.74 + dz)], [0.028] * 4, n=6)
	if captain:
		chain(b, [V(-0.02, -0.33, 0.68 + dz), V(-0.12, -0.40, 0.58 + dz), V(-0.24, -0.36, 0.60 + dz)], 0.028, 0.009, "brass")
		lathe(b, "brass", [(0.0, 0.0), (0.065, 0.0), (0.070, 0.012), (0.055, 0.022), (0.0, 0.022)], (-0.12, -0.415, 0.54 + dz), n=16, rot=(84, 0, 0))
		for sx in (-1, 1):
			for k in range(4):
				sphere(b, "brass", 0.026, (sx * (0.25 - 0.012 * k), -0.265 - 0.012 * k, 1.02 + dz - 0.10 * k), scale=(1, 0.6, 1), seg=8, rings=5)
		barn_patch(b, Dome((-0.40, 0.0, 1.06 + dz), (0.20, 0.20, 0.10)), (-0.2, -0.3, 1), 7, 0.055, 0.35)
		weed(b, (-0.52, -0.05, 1.04 + dz), 0.34, 3, (-0.05, -0.04, 0), 0.08)
	# head
	part("head", "body", (0, 0, 1.24 + dz))
	h = "head"
	hc = V(0, -0.035, 1.450 + dz)
	tube(h, "skin_wind", [V(0, 0, 1.18 + dz), hc], [0.095, 0.10], n=9)
	sphere(h, "skin_wind", 0.198, hc, scale=(0.96, 0.96, 1.08), seg=18, rings=13)
	sphere(h, "skin_wind", 0.045, hc + V(0, -0.205, -0.010), scale=(0.85, 1.05, 1.15), seg=9, rings=7, tint=0.9)
	for sx in (-1, 1):
		e = hc + V(sx * 0.076, -0.170, 0.040)
		sphere(h, "white", 0.030, e, scale=(1.1, 0.5, 0.62), seg=9, rings=6)
		sphere(h, "eye_dark", 0.017, e + V(-sx * 0.004, -0.013, 0.0), seg=7, rings=5)
		slab(h, "hair_ash" if captain else "coat_char", [e + V(-sx * 0.052, -0.022, 0.016), e + V(sx * 0.012, -0.030, 0.046), e + V(sx * 0.066, 0.002, 0.050)], (0, -1, 0.3), [0.026, 0.034, 0.018], 0.022)
		sphere(h, "skin_wind", 0.042, hc + V(sx * 0.192, 0.0, -0.010), scale=(0.5, 0.85, 1.1), seg=8, rings=6, tint=0.9)
	if captain:
		for k in range(9):
			u = (k / 8 - 0.5) * 2
			a = -math.pi / 2 + u * 1.35
			r0 = hc + V(math.cos(a) * 0.182, math.sin(a) * 0.182, -0.055)
			tip = hc + V(math.cos(a) * 0.110, math.sin(a) * 0.19 - 0.02, -0.055 - 0.30 * (1 - 0.45 * abs(u)))
			lock(h, "hair_ash", bez(r0, (r0 + tip) / 2 + V(math.cos(a) * 0.05, -0.05, 0.01), tip, 6), 0.044, 6)
		for sx in (-1, 1):
			for k in range(2):
				lock(h, "hair_ash", bez(hc + V(sx * 0.012, -0.212, -0.058), hc + V(sx * 0.075, -0.250, -0.070 - 0.02 * k), hc + V(sx * 0.150, -0.180, -0.130 - 0.03 * k), 5), 0.028, 5)
			for k in range(4):
				a = math.radians(20 + 26 * k)
				q = hc + V(sx * math.cos(a) * 0.19, math.sin(a) * 0.18, 0.02)
				lock(h, "hair_ash", bez(q, q + V(sx * 0.05, 0.03, -0.12), q + V(sx * 0.03, 0.02, -0.26), 5), 0.040, 5)
		# the great three-cornered hat, its brim turned up and edged with brass
		lathe(h, "scarf_blood", [(0.200, 0.075), (0.212, 0.080), (0.212, 0.135), (0.200, 0.140)], hc, n=22)
		lathe(h, "coat_char", [(0.205, 0.120), (0.215, 0.20), (0.175, 0.285), (0.08, 0.315), (0.0, 0.32)], hc, n=22)
		nu = 48
		for flip in (False, True):
			bm = bmesh.new()
			rows = []
			for j in range(5):
				t = j / 4
				row = []
				for i in range(nu):
					a = i / nu * 2 * math.pi
					up = 0.5 + 0.5 * math.cos(3 * (a + math.pi / 2))
					r_ = 0.205 + t * (0.115 + 0.145 * up)
					z = 0.130 + t ** 1.2 * (0.190 * (1 - up) + 0.02)
					row.append(bm.verts.new(hc + V(math.cos(a) * r_, math.sin(a) * r_, z - (0.018 if flip else 0))))
				rows.append(row)
			for j in range(4):
				for i in range(nu):
					f = (rows[j][i], rows[j + 1][i], rows[j + 1][(i + 1) % nu], rows[j][(i + 1) % nu])
					bm.faces.new(tuple(reversed(f)) if flip else f)
			if not flip:
				edge = [v.co.copy() for v in rows[4]]
			kit._put(h, bm, "coat_char", (0, 0, 0), (0, 0, 0), 0.75 if flip else 1.0, True)
		tube(h, "brass_dull", edge + [edge[0]], 0.017, n=5)
		skull_torch(h, hc + V(0, -0.325, 0.245), (1, 0, 0), (0, 0.25, 1), 0.24)
		barn_patch(h, Dome(hc + V(-0.20, -0.10, 0.22), (0.10, 0.10, 0.08)), (-0.4, -0.5, 1), 5, 0.045, 0.4)
		leaf(h, "scarf_blood", [hc + V(-0.19, 0.08, 0.09) + V(-0.28 * t, 0.20 * t, -0.10 * t + 0.05 * math.sin(t * 7)) for t in [i / 7 for i in range(8)]], 0.085, (0, 0.3, 1), 0.4)
	else:
		# bandana, tied behind, and a cloth over the mouth against the smoke
		sphere(h, "scarf_blood", 0.210, hc + V(0, 0.005, 0.040), scale=(0.99, 0.99, 0.98), seg=18, rings=12)
		bm = P(h).chunks[-1][0]
		bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < hc.z + 0.070], context='VERTS')
		torus(h, "scarf_blood", 0.200, 0.018, hc + V(0, 0.005, 0.082), seg=22, segr=5)
		for k in range(2):
			leaf(h, "scarf_blood", [hc + V(0.03 * k, 0.20, 0.085) + V((k - 0.5) * 0.16 * t, 0.22 * t, -0.16 * t + 0.03 * math.sin(t * 6)) for t in [i / 6 for i in range(7)]], 0.075, (1, 0, 0.2), 0.3)
		cloth(h, "coat_ash", [(0.196, -0.010), (0.222, -0.075), (0.205, -0.175)], -170, -10, 3, 0.010, 0.98, 1.02, hc, nu=20, ragged=0.02)
	# arms: a torch high in one hand, a blade low in the other
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * (0.40 if captain else 0.355), 0.0, 1.075 + dz)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.090, 0.015, -0.255)
		hd = el + V(sd * 0.030, -0.045, -0.255)
		tube("arm_" + nm, coat, [sh + V(-sd * 0.03, 0, 0.05), sh.lerp(el, 0.5), el], [0.115, 0.112, 0.105], n=9)
		part("fore_" + nm, "arm_" + nm, el)
		if captain:
			cloth("fore_" + nm, coat, [(0.10, 0.02), (0.125, -0.07), (0.165, -0.13)], 0, 360, 4, 0.012, 1.0, 1.0, el, nu=22, ragged=0.03, trim="brass_dull", trim_r=0.010)
			cloth("fore_" + nm, "sail", [(0.085, -0.10), (0.115, -0.155), (0.135, -0.19)], 0, 360, 5, 0.012, 1.0, 1.0, el, nu=22, ragged=0.03)
		else:
			tube("fore_" + nm, coat, [el + V(0, 0, 0.02), el.lerp(hd, 0.45)], [0.100, 0.108], n=9)
		tube("fore_" + nm, "skin_wind", [el.lerp(hd, 0.3), el.lerp(hd, 0.92)], [0.066, 0.056], n=8)
		tube("fore_" + nm, "leather", [el.lerp(hd, 0.62), el.lerp(hd, 0.84)], [0.070, 0.066], n=9)
		fist("fore_" + nm, hd, 1.10, "skin_wind", None, sd)
		if nm == "R":
			lp = torch("fore_R", hd + V(0, -0.02, -0.035), (0.05, -1, 0.10), 0.66 if captain else 0.58, 1.25 if captain else 1.05, True)
			marker("lamp", tuple(lp), "fore_R")
		else:
			cutlass("fore_L", hd + V(0, -0.02, -0.035), (-0.10, -0.85, -0.45), 1.15 if captain else 0.85)
	build_objects()
	hold = {"arm_R": lambda ph: (None, (50 + S(ph, 5), 0, 0), None), "fore_R": lambda ph: (None, (46 + S(ph, 6, 0.3), 0, 0), None)}
	low = {"arm_L": lambda ph: (None, (14 + S(ph, 12), 0, -4), None), "fore_L": lambda ph: (None, (18 + S(ph, 8, 0.3), 0, 0), None)}
	low.update(hold)
	walk, idle = walk_spec(30, 40, 20, 16, 0.045, 6.0, extra_walk=low, extra_idle=low)
	throw = dict(low)
	# back over the shoulder, then forward: the fire leaves the hand at three quarters (Enemy._torch)
	ss = lambda x: max(0.0, min(1.0, x)) ** 2 * (3 - 2 * max(0.0, min(1.0, x)))
	back = lambda ph: ss(ph / 0.45) * (1 - ss((ph - 0.60) / 0.16))
	over = lambda ph: ss((ph - 0.60) / 0.16) * (1 - ss((ph - 0.82) / 0.18))
	throw.update({"arm_R": lambda ph: (None, (50 + 105 * back(ph) - 14 * over(ph), 0, 0), None), "fore_R": lambda ph: (None, (46 + 24 * back(ph) - 40 * over(ph), 0, 0), None),
		"body": lambda ph: (None, (-10 * back(ph) + 16 * over(ph), 0, -18 * back(ph) + 16 * over(ph)), None)})
	anims(limbs({"walk": (16 if not captain else 22, walk), "idle": (50, idle), "throw": (24, throw)}), n=16)
	export(name, ao_dist=0.22, ao_k=0.55)


def raider():
	person("raider", False, 360)


def captain():
	person("captain", True, 361)


# ------------------------------------------------------------------ fire (their ships are in fleet.py)
def firepot():
	"""what they throw and what their guns fire: a clay pot of burning pitch"""
	reset(373)
	part("f")
	sphere("f", "coal", 0.17, (0, 0, 0), scale=(1, 1, 0.92), seg=12, rings=9)
	torus("f", "rope", 0.165, 0.018, (0, 0, 0.02), seg=14, segr=4)
	flame("f", (0, 0, 0.10), 0.85, 5)
	build_objects()
	export("firepot", ao=False)


def flames():
	"""a defence on fire: tongues of flame all round its foot, no two alike"""
	reset(377)
	part("f")
	for k in range(7):
		a = k * math.tau / 7 + rnd(-0.22, 0.22)
		r = rnd(0.80, 0.98)
		flame("f", (math.cos(a) * r, math.sin(a) * r, rnd(-0.10, 0.02)), (1.55, 0.95, 1.25, 0.8, 1.45, 1.05, 1.3)[k], 4)
	build_objects()
	export("flames", ao=False)


ALL = {"flames": flames, "raider": raider, "captain": captain, "firepot": firepot}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
