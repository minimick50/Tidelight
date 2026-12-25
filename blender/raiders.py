"""The fire-raiders, from the Pirate Captain board: the crew, the Captain, their landing boat, their gun-brig and the flagship.
Bad humans carry fire: torches, braziers, burning shot. Never a clean lamp. Front = -Y for people; ships lie along X, bow at -X."""
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, barn, barn_patch, chain, weed, Dome
from towers import beam, bolt, wave, lashing, around
from people import cloth, lock, boots, fist, pouch, buckle, walk_spec, limbs
from buildings import barrel_on, crate_on, coil
from critter import tilt
import pieces as PC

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


# ------------------------------------------------------------------ ships
def hull(p, L, W, z0, depth, rows=8, sheer=0.5, mats=None, castle=0.0):
	"""black strakes on a loft, bow at -X. Returns at(t, s, side) with t = 0 at the bow, s = 1 at the rail"""
	mats = mats or ["hull_char", "hull_char2"]
	def at(t, s, sy):
		half = W / 2 * min(1.0, math.sin(math.pi * min(1.0, 0.02 + 0.80 * t)) ** 0.62 * 1.04) * (1.0 if t > 0.02 else 0.12)
		if t > 0.80:
			half *= 1 - 0.18 * (t - 0.80) / 0.20
		a = s * math.pi / 2
		up = sheer * max(0.0, 0.30 - t) ** 1.5 * 6.0 + (castle + sheer) * max(0.0, t - 0.68) ** 1.2 * 3.2
		return V((t - 0.5) * L - 0.10 * L * (1 - t) ** 3 * s, sy * half * math.sin(a) ** 0.5, z0 + (depth + up) * s ** 1.25)
	n = 16
	for sy in (-1, 1):
		for j in range(rows):
			s0, s1 = 0.06 + 0.94 * j / rows, 0.06 + 0.94 * (j + 1) / rows
			pts, nr, ws = [], [], []
			for i in range(n + 1):
				t = i / n
				a, b = at(t, s0, sy), at(t, s1, sy)
				pts.append((a + b) / 2)
				nr.append(V(-0.5 * max(0, 0.3 - t) * 3, sy, -0.3 * (1 - s1)))
				ws.append((b - a).length * 1.12 + 0.01)
			m = "hull_blood" if j == rows - 3 else mats[(j + (sy > 0)) % len(mats)]
			slab(p, m, pts, nr, ws, 0.06, 0, rnd(0.8, 1.2))
		run = [at(i / 20, 1.0, sy) for i in range(21)]
		slab(p, "timber_dark", [q + V(0, 0, 0.03) for q in run], (0, 0, 1), 0.17, 0.09, 0.02)
		slab(p, "hull_char", [at(i / 20, 0.52, sy) + V(0, sy * 0.05, 0) for i in range(21)], (0, sy, 0), 0.11, 0.07, 0.02)
	return at


def stern(p, at, h, mats=("hull_char2", "hull_char")):
	"""the flat back of the ship, with a row of windows lit by fire"""
	for k in range(6):
		s = 0.12 + 0.16 * k
		a, b = at(1.0, s, -1), at(1.0, s, 1)
		z = (a.z + at(1.0, min(1, s + 0.16), 1).z) / 2
		box(p, mats[k % 2], (0.09, abs(b.y - a.y) + 0.08, at(1.0, min(1, s + 0.16), 1).z - a.z + 0.02), (a.x + 0.02, 0, z), bevel=0.012, tint=rnd(0.85, 1.15))


def ragged_sail(p, m0, W, z0, z1, yaw, mat="sail_ash", emblem=False, bulge=0.5, seed=3, burn=True):
	"""a square sail on a braced yard, torn and burnt along the foot"""
	R2 = random.Random(seed)
	m0 = V(m0)
	u = V(math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0)
	n = V(-u.y, u.x, 0)
	nu, nv = 14, 9
	def at(i, j):
		a, b = i / nu, j / nv
		w = W * (0.90 + 0.10 * b)
		q = m0 + u * (a - 0.5) * w + V(0, 0, z1 - (z1 - z0) * b)
		return q + n * bulge * math.sin(math.pi * a) * math.sin(math.pi * min(1, 0.15 + b * 0.8))
	keep = {}
	for i in range(nu):
		foot = nv - (R2.randint(0, 3) if burn else 0)
		for j in range(nv):
			keep[(i, j)] = j < foot and not (j > 1 and R2.random() < 0.055)
	for flip in (False, True):
		bm = bmesh.new()
		g = [[bm.verts.new(at(i, j) + n * (0.012 if flip else 0)) for j in range(nv + 1)] for i in range(nu + 1)]
		for (i, j), ok in keep.items():
			f = [g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]]
			if not ok:
				# torn cells leave a ragged corner behind
				c_ = (i * 7 + j * 13 + seed) % 5
				if c_ > 2 or (j > 0 and not keep.get((i, j - 1), True)):
					continue
				f = [f[0], f[1], f[3]] if c_ == 0 else ([f[0], f[2], f[3]] if c_ == 1 else [f[3], f[0], f[1]])
			bm.faces.new(tuple(reversed(f)) if flip else tuple(f))
		bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
		kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, True)
	for z, w in ((z1 + 0.06, W * 1.08), (z0 - 0.02, W * 1.12)):
		tube(p, "timber_dark", [m0 - u * w / 2 + V(0, 0, z), m0 + V(0, 0, z + 0.03), m0 + u * w / 2 + V(0, 0, z)], [0.045, 0.085, 0.045], n=7)
	for i in range(0, nu + 1, 2):
		torus(p, "rope", 0.085, 0.016, at(i, 0) + V(0, 0, 0.05), rot=rot_to(u), seg=9, segr=4)
	if burn:
		for i in range(1, nu, 2):
			js = [j for j in range(nv) if keep.get((i, j))]
			if js and R2.random() < 0.75:
				q = at(i + 0.5, max(js) + 1)
				sphere(p, "ember", R2.uniform(0.035, 0.07), q, seg=6, rings=4)
				if R2.random() < 0.35:
					flame(p, q, R2.uniform(0.45, 0.75), 4)
	if emblem:
		q = at(nu / 2, nv * 0.42)
		skull_torch(p, q - n * -0.03 * -1 + n * -0.05, u, V(0, 0, 1), (z1 - z0) * 0.62)
		skull_torch(p, q + n * 0.06, -u, V(0, 0, 1), (z1 - z0) * 0.62)


def gun(p, c, sy, s=1.0):
	"""a fire-pot cannon run out through the side, its muzzle glowing"""
	c = V(c)
	box(p, "hull_blood", (0.42 * s, 0.05, 0.40 * s), c, bevel=0.02)
	box(p, "coal", (0.34 * s, 0.07, 0.32 * s), c + V(0, sy * 0.01, 0), bevel=0.0)
	lathe(p, "iron", [(0.10 * s, 0.0), (0.105 * s, 0.20 * s), (0.095 * s, 0.34 * s), (0.125 * s, 0.38 * s), (0.125 * s, 0.44 * s), (0.075 * s, 0.44 * s), (0.07 * s, 0.30 * s)], c, n=12, rot=(-90 * sy, 0, 0))
	sphere(p, "ember", 0.075 * s, c + V(0, sy * 0.38 * s, 0), seg=8, rings=6)
	slab(p, "hull_char2", [c + V(-0.21 * s, sy * 0.10, 0.24 * s), c + V(0.21 * s, sy * 0.10, 0.24 * s)], (0, sy * 0.5, 1), 0.24 * s, 0.035)


def rails(p, at, ts, h=0.30, inset=0.06):
	for sy in (-1, 1):
		pts = [at(t, 1.0, sy) + V(0, -sy * inset, 0.04) for t in ts]
		for q in pts:
			beam(p, q, q + V(0, 0, h), 0.055, 0.055, "timber_dark")
		slab(p, "hull_char2", [q + V(0, 0, h + 0.02) for q in pts], (0, 0, 1), 0.08, 0.05, 0.02)


def deck(p, at, s, t0, t1, n=14):
	for k in range(n):
		t = t0 + (t1 - t0) * (k + 0.5) / n
		a, b = at(t, s, -1), at(t, s, 1)
		dx = (at(t1, s, 1).x - at(t0, s, 1).x) / n
		z = at(0.45, s, 1).z if t < 0.70 else a.z
		slab(p, "hull_char2" if k % 3 else "driftwood", [V(a.x, a.y * 0.97, z), V(a.x, 0, z + 0.02), V(a.x, b.y * 0.97, z)], (0, 0, 1), abs(dx) * 0.96, 0.05, 0.01, rnd(0.8, 1.2))


def rowboat():
	"""six raiders' worth of trouble: an open landing boat with a brazier in the bow and torches going"""
	reset(370)
	p = "boat"
	part(p)
	at = PC.strakes(p, 3.5, 1.50, -0.28, ["hull_char", "hull_char2", "hull_blood", "hull_char"], 5, None, 0.72, 1.0, 0.0)
	for sy in (-1, 1):
		slab(p, "timber_dark", [at(i / 12, 1.0, sy) for i in range(13)], (0, 0, 1), 0.11, 0.06, 0.02)
	for e, sg in ((0.0, -1), (1.0, 1)):
		slab(p, "timber_dark", [at(e, 0.1, 1), at(e, 0.7, 1) + V(sg * 0.04, 0, 0), at(e, 1.0, 1) + V(sg * 0.10, 0, 0.28)], (sg, 0, 0), [0.12, 0.15, 0.10], 0.12, 0.02)
	for k in range(5):
		box(p, "hull_char2", (2.3 - abs(k - 2) * 0.25, 0.19, 0.04), (0, -0.40 + 0.20 * k, -0.02), bevel=0.01, tint=rnd(0.8, 1.2))
	for x in (-0.55, 0.15, 0.85):
		box(p, "driftwood", (0.22, 1.15, 0.05), (x, 0, 0.26), bevel=0.01)
	brazier(p, (-1.22, 0, 0.16), 0.80)
	skull_torch(p, at(0.30, 0.68, -1) + V(0, -0.045, 0), (1, 0, 0), (0, 0.2, 1), 0.36)
	skull_torch(p, at(0.30, 0.68, 1) + V(0, 0.045, 0), (-1, 0, 0), (0, -0.2, 1), 0.36)
	# oars, and the crew bent over them: hoods, backs and torches are all you see
	for i, x in enumerate((-0.40, 0.30, 0.98)):
		for sy in (-1, 1):
			nm = "oar_%d%s" % (i, "L" if sy < 0 else "R")
			piv = V(x + 0.10, sy * 0.66, 0.48)
			part(nm, p, piv)
			beam(nm, V(x + 0.24, sy * 0.10, 0.62), V(x - 0.05, sy * 1.75, -0.02), 0.040, 0.040, "timber")
			beam(nm, V(x - 0.02, sy * 1.55, 0.05), V(x - 0.08, sy * 1.95, -0.10), 0.13, 0.025, "timber")
		cw = "crew_%d" % i
		part(cw, p, (x + 0.05, 0, 0.28))
		c = V(x + 0.05, 0, 0.28)
		lathe(cw, "coat_char" if i != 1 else "coat_ash", [(0.0, 0.0), (0.26, 0.0), (0.28, 0.18), (0.24, 0.38), (0.13, 0.50), (0.0, 0.52)], c, n=16, scale=(0.85, 1.15, 1))
		sphere(cw, "skin_wind", 0.150, c + V(-0.05, 0, 0.62), seg=14, rings=10)
		sphere(cw, "scarf_blood" if i != 1 else "coat_char", 0.165, c + V(-0.03, 0, 0.655), seg=14, rings=9)
		for sy in (-1, 1):
			tube(cw, "coat_char" if i != 1 else "coat_ash", [c + V(0, sy * 0.24, 0.40), c + V(-0.08, sy * 0.30, 0.28), c + V(0.12, sy * 0.18, 0.30)], [0.085, 0.080, 0.060], n=8)
	torch(p, V(1.40, 0.10, 0.35), (0.15, 0.1, 1), 0.85, 1.2)
	marker("lamp", (-1.22, 0, 0.75), p)
	build_objects()
	row = {}
	for i in range(3):
		for sy, q in ((-1, "L"), (1, "R")):
			row["oar_%d%s" % (i, q)] = lambda ph, sy=sy: (None, (S(ph, 9, 0.25) * sy, 0, C(ph, 20) * sy), None)
		row["crew_%d" % i] = lambda ph: (None, (0, C(ph, 13), 0), None)
	anims({"walk": (26, row), "idle": (60, {"boat": lambda ph: (None, (S(ph, 1.5), 0, 0), None)})}, n=14)
	export("rowboat", ao_dist=0.35)


def brig():
	"""the gun-brig: black, narrow, two burnt sails, fire-pots run out on both sides"""
	reset(371)
	p = "ship"
	part(p)
	at = hull(p, 8.2, 2.35, -0.65, 1.55, 8, 0.42)
	stern(p, at, 1)
	deck(p, at, 0.80, 0.10, 0.70)
	deck(p, at, 0.93, 0.70, 0.99, 7)
	rails(p, at, (0.06, 0.13, 0.20, 0.27), 0.28)
	rails(p, at, (0.72, 0.79, 0.86, 0.93, 0.99), 0.30)
	for sy in (-1, 1):
		for t in (0.34, 0.47, 0.60):
			gun(p, at(t, 0.70, sy) + V(0, sy * 0.05, 0), sy, 1.0)
		skull_torch(p, at(0.20, 0.72, sy) + V(0, sy * 0.06, 0), (-sy, 0, 0), (0, 0, 1), 0.55)
	tube(p, "timber_dark", [at(0.0, 0.9, 1) + V(0.3, 0, 0.1), at(0.0, 1.0, 1) + V(-1.7, 0, 0.75)], [0.10, 0.045], n=8)
	for x, h_, w, sd in ((-1.35, 5.6, 3.1, 5), (1.05, 6.4, 3.5, 8)):
		z = 0.60
		cyl(p, "timber_dark", 0.13, h_, (x, 0, z), r2=0.075, n=9)
		nm = "sail_%d" % sd
		part(nm, p, (x, 0, z + h_ * 0.9))
		ragged_sail(nm, V(x - 0.10, 0, 0), w, z + h_ * 0.30, z + h_ * 0.80, 58, "sail_ash" if sd == 5 else "sail_blood", sd == 8, 0.42, sd)
		brazier(p, (x, 0, z + h_ - 0.02), 0.55)
		for sy in (-1, 1):
			for k in range(3):
				rope(p, [V(x, 0, z + h_ * 0.88), at(0.5 + (x + (k - 1) * 0.45) / 8.2, 1.0, sy)], 0.018)
	rope(p, [V(-1.35, 0, 6.0), at(0.0, 1.0, 1) + V(-1.5, 0, 0.70)], 0.018)
	brazier(p, at(0.90, 0.95, 1) * 1.0 - V(0, at(0.90, 0.95, 1).y, -0.05), 0.85)
	barrel_on(p, at(0.44, 0.80, 1) - V(0, 0.45, 0), 0.75)
	crate_on(p, at(0.30, 0.80, 1) - V(0, 0.55, 0), 0.42, 12)
	marker("lamp", tuple(at(0.90, 0.95, 1) - V(0, at(0.90, 0.95, 1).y, -0.6)), p)
	build_objects()
	anims({"idle": (64, {"sail_5": lambda ph: (None, (0, S(ph) * 2.4, 0), None), "sail_8": lambda ph: (None, (0, S(ph, 1, 0.3) * 2.8, 0), None)})}, n=12)
	export("brig", ao_dist=0.6)


def flagship():
	"""the Cinder Queen: three masts of burning sail, two rows of guns, and a furnace where her lamp should be"""
	reset(372)
	p = "ship"
	part(p)
	L = 13.0
	at = hull(p, L, 3.7, -0.85, 2.35, 11, 0.60, castle=0.55)
	stern(p, at, 1)
	deck(p, at, 0.80, 0.08, 0.70, 20)
	deck(p, at, 0.93, 0.70, 0.99, 10)
	rails(p, at, (0.05, 0.10, 0.15, 0.20, 0.25), 0.34)
	rails(p, at, (0.71, 0.76, 0.81, 0.86, 0.91, 0.96, 0.99), 0.38)
	for sy in (-1, 1):
		for t in (0.27, 0.37, 0.47, 0.57, 0.67):
			gun(p, at(t, 0.76, sy) + V(0, sy * 0.05, 0), sy, 1.15)
		for t in (0.32, 0.42, 0.52, 0.62):
			gun(p, at(t, 0.50, sy) + V(0, sy * 0.05, 0), sy, 1.0)
		skull_torch(p, at(0.16, 0.76, sy) + V(0, sy * 0.07, 0), (-sy, 0, 0), (0, 0, 1), 0.95)
		for k in range(5):
			q = at(0.76 + 0.05 * k, 0.80, sy) + V(0, sy * 0.05, 0)
			box(p, "fire", (0.30, 0.05, 0.34), q, bevel=0.01)
			for z in (-0.19, 0.19):
				box(p, "brass_dull", (0.40, 0.09, 0.05), q + V(0, 0, z), bevel=0.01)
			for x in (-0.18, 0.0, 0.18):
				box(p, "brass_dull", (0.04, 0.09, 0.38), q + V(x, 0, 0), bevel=0.0)
	# chains and a wrecked lighthouse lamp slung under the bowsprit: the light they stole
	tube(p, "timber_dark", [at(0.0, 0.9, 1) + V(0.4, 0, 0.1), at(0.0, 1.0, 1) + V(-2.6, 0, 1.15)], [0.16, 0.06], n=9)
	c = at(0.0, 1.0, 1) + V(-1.9, 0, -0.35)
	chain(p, [c + V(0, 0, 1.15), c + V(0, 0, 0.45)], 0.07, 0.022, "bronze")
	lathe(p, "brass_dull", [(0.0, 0.0), (0.30, 0.0), (0.32, 0.05), (0.26, 0.09), (0.0, 0.09)], c - V(0, 0, 0.50), n=12, smooth=False)
	lathe(p, "dark_glass", [(0.24, 0.0), (0.26, 0.25), (0.22, 0.52)], c - V(0, 0, 0.42), n=10, smooth=False)
	for k in range(8):
		a = k * math.pi / 4
		tube(p, "brass_dull", [c + around(0.27, a, -0.42), c + around(0.28, a, -0.15), c + around(0.24, a, 0.12)], 0.022, n=5)
	lathe(p, "verdigris", [(0.30, 0.0), (0.24, 0.16), (0.10, 0.28), (0.0, 0.31)], c + V(0, 0, 0.12), n=12, smooth=False)
	for x, h_, w, sd, m in ((-3.3, 7.2, 4.1, 4, "sail_ash"), (0.0, 8.8, 5.0, 7, "sail_blood"), (3.1, 7.4, 3.9, 9, "sail_ash")):
		z = 0.95
		cyl(p, "timber_dark", 0.20, h_, (x, 0, z), r2=0.10, n=10)
		for zz in (0.8, 2.0, h_ * 0.86):
			torus(p, "iron", 0.20 - 0.09 * zz / h_, 0.03, (x, 0, z + zz), seg=12, segr=5)
		nm = "sail_%d" % sd
		part(nm, p, (x, 0, z + h_ * 0.9))
		ragged_sail(nm, V(x - 0.15, 0, 0), w, z + h_ * 0.24, z + h_ * 0.60, 60, m, sd == 7, 0.60, sd)
		ragged_sail(nm, V(x - 0.13, 0, 0), w * 0.72, z + h_ * 0.65, z + h_ * 0.88, 60, m, False, 0.36, sd + 20)
		brazier(p, (x, 0, z + h_ - 0.02), 0.80)
		for sy in (-1, 1):
			for k in range(4):
				rope(p, [V(x, 0, z + h_ * 0.62), at(0.5 + (x + (k - 1.5) * 0.45) / L, 1.0, sy)], 0.022)
	# the furnace on the poop: an iron cage with a bonfire in it
	f = at(0.88, 0.95, 1)
	f = V(f.x, 0, f.z + 0.02)
	brazier(p, f, 2.1)
	for k in range(6):
		a = k * math.pi / 3
		tube(p, "iron", [f + around(0.72, a, 0.0), f + around(0.80, a, 0.9), f + around(0.45, a, 1.8), f + around(0.08, a, 2.15)], 0.045, n=6)
	torus(p, "iron", 0.80, 0.045, f + V(0, 0, 0.9), seg=20, segr=5)
	for t, y in ((0.36, 0.7), (0.40, -0.8), (0.56, 0.75)):
		barrel_on(p, V(at(t, 0.8, 1).x, y, at(0.45, 0.80, 1).z + 0.03), 0.95)
	crate_on(p, V(at(0.24, 0.8, 1).x, 0.5, at(0.45, 0.80, 1).z + 0.03), 0.6, 15)
	part("flag", p, (0.0, 0, 9.4))
	slab("flag", "sail_blood", [V(0.05 + 0.36 * k, 0.10 * math.sin(k * 1.1), 9.15 - 0.03 * k) for k in range(6)], (0, 1, 0), [0.95, 0.95, 0.92, 0.88, 0.82, 0.70], 0.02, 0.06)
	marker("lamp", tuple(f + V(0, 0, 1.2)), p)
	build_objects()
	anims({"idle": (72, {"sail_4": lambda ph: (None, (0, S(ph) * 1.8, 0), None), "sail_7": lambda ph: (None, (0, S(ph, 1, 0.3) * 2.0, 0), None),
		"sail_9": lambda ph: (None, (0, S(ph, 1, 0.6) * 2.0, 0), None), "flag": lambda ph: (None, (0, 0, S(ph * 2, 12)), None)})}, n=12)
	export("flagship", ao_dist=0.7)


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


ALL = {"flames": flames, "raider": raider, "captain": captain, "rowboat": rowboat, "brig": brig, "flagship": flagship, "firepot": firepot}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
