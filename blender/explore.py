import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
import nature as N

# The islands the girl and the seal explore by day, built on the exact ground the game walks on
# (blender/levels.json, written by scripts/test/levelcheck.tscn), and the things she finds there.
# Godot (x, y, z) is Blender (x, -z, y). A set piece is built round its own origin (front = -y,
# towards the camera) and then turned and moved into place.

HERE = os.path.dirname(os.path.abspath(__file__))
LV = {}
if os.path.exists(os.path.join(HERE, "levels.json")):
	LV = json.load(open(os.path.join(HERE, "levels.json")))
	for q in LV.values():
		q["nx"], q["nz"] = int(q["nx"]), int(q["nz"])
		q["src"] = [int(v) for v in q["src"]]
SEA = -1.9

kit.PAL.update({
	"seaglass":    ((0.45, 0.85, 0.76), 0.15, 0.0, (0.3, 0.9, 0.8), 0.6, 0.0),
	"seaglass2":   ((0.35, 0.62, 0.85), 0.15, 0.0, (0.3, 0.6, 1.0), 0.5, 0.0),
	"water_fall":  ((0.80, 0.94, 0.96), 0.1, 0.0, (0.55, 0.85, 0.9), 0.35, 0.0),
	"foam":        ((0.95, 0.98, 0.98), 0.6, 0.0, None, 0, 0.0),
	"palm":        ((0.36, 0.56, 0.20), 0.8, 0.0, None, 0, 0.0),
	"leaf":        ((0.30, 0.45, 0.18), 0.85, 0.0, None, 0, 0.0),
	"leaf_olive":  ((0.42, 0.50, 0.30), 0.85, 0.0, None, 0, 0.0),
	"bark":        ((0.42, 0.33, 0.24), 0.9, 0.0, None, 0, 0.0),
	"bark_pale":   ((0.62, 0.55, 0.46), 0.9, 0.0, None, 0, 0.0),
	"coral_pink":  ((0.92, 0.52, 0.62), 0.7, 0.0, None, 0, 0.0),
	"coral_purple": ((0.58, 0.42, 0.75), 0.7, 0.0, None, 0, 0.0),
	"coral_yellow": ((0.95, 0.78, 0.35), 0.7, 0.0, None, 0, 0.0),
	"charred":     ((0.10, 0.09, 0.08), 0.95, 0.0, None, 0, 0.0),
	"ember":       ((0.55, 0.18, 0.07), 0.8, 0.0, (1.0, 0.35, 0.1), 0.5, 0.0),
	"clay":        ((0.70, 0.45, 0.30), 0.85, 0.0, None, 0, 0.1),
	"parchment":   ((0.90, 0.84, 0.66), 0.95, 0.0, None, 0, 0.0),
	"bottle":      ((0.25, 0.55, 0.35), 0.1, 0.2, (0.1, 0.3, 0.2), 0.25, 0.0),
	"egg":         ((0.80, 0.88, 0.86), 0.6, 0.0, None, 0, 0.0),
	"twig":        ((0.50, 0.40, 0.28), 0.95, 0.0, None, 0, 0.0),
	"violet":      ((0.30, 0.18, 0.40), 0.6, 0.0, (0.5, 0.2, 0.9), 0.7, 0.0),
	"sail":        ((0.84, 0.80, 0.70), 0.95, 0.0, None, 0, 0.0),
	"sandstone":   ((0.74, 0.62, 0.46), 0.92, 0.0, None, 0, 0.5),
	"tile":        ((0.72, 0.66, 0.55), 0.85, 0.0, None, 0, 0.4),
	"tile_teal":   ((0.30, 0.55, 0.55), 0.6, 0.0, None, 0, 0.3),
	"marble":      ((0.82, 0.80, 0.74), 0.7, 0.0, None, 0, 0.45),
	"lamp_glass":  ((0.30, 0.25, 0.18), 0.15, 0.0, (1.0, 0.65, 0.25), 3.0, 0.0),
	"dark_glass":  ((0.16, 0.20, 0.22), 0.1, 0.4, None, 0, 0.0),
	"rust":        ((0.42, 0.22, 0.12), 0.8, 0.3, None, 0, 0.0),
	"guano":       ((0.88, 0.88, 0.84), 0.9, 0.0, None, 0, 0.0),
	"dune":        ((0.62, 0.60, 0.36), 0.9, 0.0, None, 0, 0.0),
	"kelp_dark":   ((0.24, 0.34, 0.12), 0.8, 0.0, None, 0, 0.0),
})


def G(x, y, z):
	return Vector((x, -z, y))


def sstep(a, b, x):
	t = max(0.0, min(1.0, (x - a) / (b - a)))
	return t * t * (3 - 2 * t)


class Level:
	def __init__(self, lid):
		self.id = lid
		L = LV[lid]
		self.L = L
		self.nx, self.nz, self.ox, self.oz, self.st = L["nx"], L["nz"], L["ox"], L["oz"], L["step"]
		self.H = L["h"]
		self.S = L["src"]
		self.pal = L["palette"]

	def h(self, i, j):
		i = min(max(i, 0), self.nx - 1)
		j = min(max(j, 0), self.nz - 1)
		return self.H[j * self.nx + i]

	def at(self, x, z):
		fx = min(max((x - self.ox) / self.st, 0), self.nx - 1.001)
		fz = min(max((z - self.oz) / self.st, 0), self.nz - 1.001)
		i, j = int(fx), int(fz)
		tx, tz = fx - i, fz - j
		H = self.H
		k = j * self.nx + i
		a = H[k] + (H[k + 1] - H[k]) * tx
		b = H[k + self.nx] + (H[k + self.nx + 1] - H[k + self.nx]) * tx
		return a + (b - a) * tz


LVL = None


# ------------------------------------------------------------------ placing a piece
class Piece:
	"""a part built in its own frame (Blender units, front = -y) then moved to (x, z) on the ground"""
	def __init__(self, name, x, z, rot=0.0, s=1.0, y=None):
		self.name = name
		self.x, self.z, self.rot, self.s = x, z, rot, s
		self.y = LVL.at(x, z) if y is None else y
		part(name)

	def world(self, lx, ly):
		a = math.radians(self.rot)
		wx = lx * math.cos(a) - ly * math.sin(a)
		wy = lx * math.sin(a) + ly * math.cos(a)
		return self.x + wx * self.s, self.z - wy * self.s

	def ground(self, lx, ly):
		"""ground height (relative to the piece's base) under a local point"""
		wx, wz = self.world(lx, ly)
		return (LVL.at(wx, wz) - self.y) / self.s

	def done(self):
		M = Matrix.Translation(Vector((self.x, -self.z, self.y))) @ Matrix.Rotation(math.radians(self.rot), 4, 'Z') @ Matrix.Diagonal(Vector((self.s, self.s, self.s, 1.0)))
		for bm, _, _ in kit._parts[self.name].chunks:
			bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def boulder(p, x, y, z, s, mat="rock", squash=0.7, seed=None, tint=None):
	b2 = bmesh.new()
	bmesh.ops.create_icosphere(b2, subdivisions=2 if s > 0.6 else 1, radius=s)
	off = Vector((rnd(0, 50), rnd(0, 50), rnd(0, 50)))
	for v in b2.verts:
		v.co += v.co.normalized() * noise.noise(v.co * (1.6 / max(s, 0.2)) + off) * s * 0.38
		v.co.z *= squash
	bmesh.ops.rotate(b2, cent=(0, 0, 0), matrix=Matrix.Rotation(rnd(0, 6.28), 3, 'Z'), verts=b2.verts)
	bmesh.ops.translate(b2, vec=Vector((x, y, z)), verts=b2.verts)
	for f in b2.faces:
		f.smooth = False
	kit._parts[p.name if isinstance(p, Piece) else p].chunks.append((b2, mat, tint if tint else rnd(0.82, 1.12)))


# ------------------------------------------------------------------ set pieces
def pc_rocks(pc):
	n = R.randint(3, 5)
	for i in range(n):
		a = rnd(0, 6.28)
		r = rnd(0.0, 0.8) if i else 0.0
		s = rnd(0.35, 0.85) * (1.0 if i == 0 else 0.75)
		x, y = math.cos(a) * r, math.sin(a) * r
		boulder(pc, x, y, pc.ground(x, y) + s * 0.15, s)


def pc_arch(pc):
	pal = LVL.pal
	mat = "sandstone" if pal in ("tropic", "ruin") else ("stone_dark" if pal == "drowned" else "stone")
	span = 1.7
	top = 3.0
	feet = []
	for sx in (-1, 1):
		g = pc.ground(sx * span, 0)
		feet.append(g)
		z = g - 0.4
		while z < top - 0.2:
			hh = rnd(0.42, 0.6)
			w = rnd(0.78, 0.95)
			box(pc.name, mat, (w, w * rnd(0.85, 1.0), hh), (sx * span + rnd(-0.05, 0.05), rnd(-0.05, 0.05), z + hh / 2),
				(rnd(-3, 3), rnd(-3, 3), rnd(-8, 8)), bevel=0.07, seg=2)
			z += hh * 0.97
	# the curve of wedge stones over the top
	n = 9
	cz = top - 0.2
	for k in range(n):
		a0 = math.pi * k / n
		a1 = math.pi * (k + 1) / n
		am = (a0 + a1) / 2
		r_ = span
		x = math.cos(am) * r_
		z = cz + math.sin(am) * r_ * 0.75
		L = (a1 - a0) * r_ * 1.02
		box(pc.name, mat, (L, 0.85, 0.62), (x, 0, z), (0, math.degrees(am) - 90 + rnd(-3, 3), 0), bevel=0.06, seg=2)
	# a broken stone or two at the foot, and weed
	for k in range(3):
		x = rnd(-2.4, 2.4)
		y = rnd(-1.2, 1.2)
		boulder(pc, x, y, pc.ground(x, y), rnd(0.2, 0.36), mat)


def pc_buoy_light(pc):
	"""a stubby drowned day-beacon: faded bands, rusty gallery, broken lantern room, open door"""
	base = pc.ground(0, 0) - 0.6
	h = 4.6
	prof = [(1.45, base), (1.42, 0.0), (1.30, h * 0.5), (1.12, h)]
	bands = ["cream", "teal", "cream", "teal", "cream"]
	nb = len(bands)
	for i in range(nb):
		z0 = base + (h - base) * i / nb
		z1 = base + (h - base) * (i + 1) / nb
		r0 = 1.45 - 0.33 * (z0 - base) / (h - base)
		r1 = 1.45 - 0.33 * (z1 - base) / (h - base)
		cyl(pc.name, bands[i], r0, z1 - z0, (0, 0, z0), r2=r1, n=24, tint=rnd(0.8, 0.95))
	# the doorway, facing the lagoon
	box(pc.name, "black", (0.85, 0.3, 1.5), (0, -1.38, 0.75 + pc.ground(0, -1.4)), bevel=0.02)
	cyl(pc.name, "black", 0.43, 0.3, (0, -1.38, 1.5 + pc.ground(0, -1.4)), rot=(90, 0, 0), n=12)
	for sx in (-1, 1):
		box(pc.name, "stone_pale", (0.18, 0.36, 1.7), (sx * 0.52, -1.4, 0.85 + pc.ground(0, -1.4)), bevel=0.03)
	# gallery and rail
	cyl(pc.name, "iron", 1.5, 0.12, (0, 0, h), n=24)
	for k in range(18):
		a = k * 2 * math.pi / 18
		if 3 <= k <= 5:
			continue
		cyl(pc.name, "rust", 0.025, 0.6, (math.cos(a) * 1.42, math.sin(a) * 1.42, h + 0.1), n=5)
	torus(pc.name, "rust", 1.42, 0.03, (0, 0, h + 0.7), seg=28, segr=4, arc=0.8, rot=(0, 0, 60))
	# lantern room: frames and dark, cracked panes, one pane gone
	for k in range(8):
		a = k * 2 * math.pi / 8
		box(pc.name, "iron", (0.06, 0.06, 1.1), (math.cos(a) * 0.82, math.sin(a) * 0.82, h + 0.65), bevel=0.0)
		if k != 2:
			box(pc.name, "dark_glass", (0.6, 0.03, 0.95), (math.cos(a + 0.39) * 0.78, math.sin(a + 0.39) * 0.78, h + 0.64),
				(0, 0, math.degrees(a + 0.39) + 90), bevel=0)
	cone(pc.name, "verdigris", 1.0, 0.7, (0, 0, h + 1.2), n=16, smooth=False)
	sphere(pc.name, "verdigris", 0.14, (0, 0, h + 2.0), seg=8, rings=6)
	# barnacles, weed and stones round the foot
	for k in range(14):
		a = rnd(0, 6.28)
		barnacles(pc.name, (math.cos(a) * 1.46, math.sin(a) * 1.46, rnd(-0.3, 0.35)), 3, 0.05, 0.12)
	for k in range(6):
		a = rnd(0, 6.28)
		r_ = rnd(1.6, 2.4)
		boulder(pc, math.cos(a) * r_, math.sin(a) * r_, pc.ground(math.cos(a) * r_, math.sin(a) * r_), rnd(0.25, 0.5))


def pc_pier(pc):
	"""a wooden jetty out to where the boat ties up"""
	deck = 0.82 - pc.y
	y0, y1 = 3.2, -3.0
	y = y0
	while y > y1:
		box(pc.name, "wood", (1.7, 0.28, 0.08), (rnd(-0.03, 0.03), y, deck + rnd(-0.02, 0.02)), (rnd(-1, 1), rnd(-1, 1), rnd(-2, 2)),
			bevel=0.015, tint=rnd(0.75, 1.15))
		y -= 0.31
	for yy in (2.8, 0.6, -1.6, -2.9):
		for xx in (-0.78, 0.78):
			g = pc.ground(xx, yy)
			cyl(pc.name, "wood_dark", 0.12, deck - g + 0.75, (xx, yy, g - 0.6), r2=0.1, n=8)
			barnacles(pc.name, (xx + 0.1, yy, -pc.y + 0.1), 3, 0.03, 0.05)
	for xx in (-0.78, 0.78):
		box(pc.name, "wood_dark", (0.12, y0 - y1, 0.16), (xx, (y0 + y1) / 2, deck - 0.12), bevel=0.02)
	# a bollard with rope and a lamp post at the end
	cyl(pc.name, "wood_dark", 0.14, 0.45, (0.55, -2.8, deck), n=10)
	torus(pc.name, "rope", 0.16, 0.035, (0.55, -2.8, deck + 0.3), seg=12, segr=5)
	cyl(pc.name, "wood_dark", 0.06, 1.6, (-0.75, -2.9, deck), n=8)
	box(pc.name, "wood_dark", (0.5, 0.06, 0.06), (-0.55, -2.9, deck + 1.55), bevel=0)
	lantern(pc.name, (-0.35, -2.9, deck + 1.18), 1.0, hang=True)


def frond(p, fr, a, w, tint=1.0):
	"""a palm frond along the curve fr (pointing at angle a): leaflets either side of the midrib,
	drooping outwards, as a double-sided strip with notches between the leaflets"""
	side = Vector((-math.sin(a), math.cos(a), 0))
	n = 16
	pts = []
	for k in range(n + 1):
		t = k / n
		f = t * (len(fr) - 1)
		i = min(int(f), len(fr) - 2)
		c = fr[i].lerp(fr[i + 1], f - i)
		pts.append(c)
	for face_up in (True, False):
		bm = bmesh.new()
		rows = []
		for k, c in enumerate(pts):
			t = k / n
			# widest a third of the way out, notched every other step
			wt = w * math.sin(math.pi * min(1.0, t * 1.15 + 0.04)) ** 0.7 * (1.0 if k % 2 == 0 else 0.55)
			droop = Vector((0, 0, -0.32 * wt - 0.05))
			l = c + side * wt + droop
			r = c - side * wt + droop
			mid = c + Vector((0, 0, 0.02))
			rows.append((bm.verts.new(l), bm.verts.new(mid), bm.verts.new(r)))
		for k in range(n):
			A, B = rows[k], rows[k + 1]
			for (u, v) in ((0, 1), (1, 2)):
				q = (A[u], B[u], B[v], A[v])
				bm.faces.new(q if face_up else tuple(reversed(q)))
		kit._parts[p].chunks.append((bm, "palm", tint))


def pc_tree(pc):
	pal = LVL.pal
	if pal == "tropic":
		# a palm: a leaning, ringed trunk and a crown of fronds
		lean = rnd(-25, 25)
		pts = []
		hgt = rnd(4.6, 5.6)
		for i in range(9):
			t = i / 8
			pts.append(Vector((math.sin(math.radians(lean)) * t * t * 1.8, -t * t * 0.9, pc.ground(0, 0) - 0.2 + t * hgt)))
		tube(pc.name, "bark", pts, [0.22 - 0.08 * i / 8 for i in range(9)], n=8)
		for i in range(1, 8):
			torus(pc.name, "bark_pale", 0.2 - 0.07 * i / 8, 0.025, tuple(pts[i]), seg=10, segr=4)
		top = pts[-1]
		for k in range(9):
			a = k * 2 * math.pi / 9 + rnd(-0.2, 0.2)
			L = rnd(2.0, 2.6)
			fr = []
			for j in range(7):
				t = j / 6
				fr.append(top + Vector((math.cos(a) * L * t, math.sin(a) * L * t, 0.3 * t - 1.3 * t * t)))
			# a frond: a midrib and a folded, notched blade of leaflets either side
			tube(pc.name, "bark", fr, [0.045, 0.04, 0.035, 0.03, 0.022, 0.015, 0.008], n=4)
			frond(pc.name, fr, a, rnd(0.5, 0.62), tint=rnd(0.85, 1.12))
		for k in range(3):
			sphere(pc.name, "wood", 0.13, tuple(top + Vector((rnd(-0.2, 0.2), rnd(-0.2, 0.2), -0.25))), seg=8, rings=6)
	elif pal == "drowned":
		# a dead, bleached tree
		hgt = rnd(2.4, 3.2)
		pts = [Vector((0, 0, pc.ground(0, 0) - 0.2)), Vector((0.1, 0, 1.2)), Vector((-0.1, 0.1, hgt))]
		tube(pc.name, "bark_pale", pts, [0.22, 0.15, 0.06], n=7, tint=0.7)
		for k in range(5):
			a = rnd(0, 6.28)
			z = rnd(1.2, hgt - 0.3)
			b0 = Vector((0, 0, z))
			b1 = b0 + Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, rnd(0.2, 0.7)))
			b2 = b1 + Vector((math.cos(a + 0.5) * 0.5, math.sin(a + 0.5) * 0.5, rnd(0.2, 0.4)))
			tube(pc.name, "bark_pale", [b0, b1, b2], [0.07, 0.035, 0.01], n=5, tint=0.7)
	else:
		# a windswept tree (olive-green in the garden, darker elsewhere)
		leaf = "leaf_olive" if pal == "ruin" else "leaf"
		hgt = rnd(2.8, 3.6)
		bend = rnd(0.6, 1.0)
		pts = [Vector((0, 0, pc.ground(0, 0) - 0.2)), Vector((0.2, 0, 1.0)), Vector((0.6 * bend, 0.1, 2.0)), Vector((1.2 * bend, 0.2, hgt))]
		tube(pc.name, "bark", pts, [0.26, 0.2, 0.14, 0.08], n=8)
		for k in range(3):
			a = rnd(0, 6.28)
			b0 = pts[2]
			b1 = b0 + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.6))
			tube(pc.name, "bark", [b0, b1], [0.08, 0.04], n=5)
		for k in range(7):
			c = pts[3] + Vector((rnd(-1.1, 1.1), rnd(-0.9, 0.9), rnd(-0.5, 0.4)))
			sphere(pc.name, leaf, rnd(0.6, 0.95), tuple(c), scale=(1.2, 1.0, 0.7), seg=10, rings=7, bump=0.35, tint=rnd(0.8, 1.15))


def pc_waterfall(pc):
	"""a ribbon of water spilling over the cliff into the sea, with foam at the foot"""
	top = pc.ground(0, 1.6) + 0.05
	n = 14
	bm_pts = []
	for i in range(n + 1):
		t = i / n
		# over the lip, then down the face
		y = 1.6 - 1.2 * min(1.0, t * 3.0) - t * 0.6
		z = top - (top + 0.5) * (t ** 1.4)
		bm_pts.append((y, z))
	w = 1.3
	bm = bmesh.new()
	rows = []
	for (y, z) in bm_pts:
		row = []
		for k in range(5):
			x = (k / 4 - 0.5) * w * (1.0 + (1.6 - y) * 0.08)
			row.append(bm.verts.new((x + noise.noise(Vector((x * 2, z * 0.7, 3.0))) * 0.08, y - 0.05 * math.sin(k), z)))
		rows.append(row)
	for i in range(len(rows) - 1):
		for k in range(4):
			bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
	for f in bm.faces:
		f.smooth = True
	kit._parts[pc.name].chunks.append((bm, "water_fall", 1.0))
	# streaks of white down the face
	for k in range(5):
		x = rnd(-0.5, 0.5)
		pts = [Vector((x, by - 0.06, bz)) for (by, bz) in bm_pts[2::2]]
		tube(pc.name, "foam", pts, 0.035, n=4)
	for k in range(9):
		sphere(pc.name, "foam", rnd(0.25, 0.45), (rnd(-1.0, 1.0), rnd(-0.6, 0.3), -0.35), scale=(1, 1, 0.35), seg=8, rings=5, bump=0.3)


def pc_coral(pc):
	g = pc.ground(0, 0)
	mats = ["coral", "coral_pink", "coral_purple", "coral_yellow"]
	for k in range(R.randint(3, 6)):
		a = rnd(0, 6.28)
		r_ = rnd(0, 1.2)
		x, y = math.cos(a) * r_, math.sin(a) * r_
		z = pc.ground(x, y)
		kind = R.randint(0, 2)
		m = R.choice(mats)
		if kind == 0:
			# branching coral
			for b in range(R.randint(4, 7)):
				aa = rnd(0, 6.28)
				p0 = Vector((x, y, z))
				p1 = p0 + Vector((math.cos(aa) * 0.15, math.sin(aa) * 0.15, rnd(0.25, 0.45)))
				p2 = p1 + Vector((math.cos(aa) * rnd(0.1, 0.25), math.sin(aa) * rnd(0.1, 0.25), rnd(0.15, 0.35)))
				tube(pc.name, m, [p0, p1, p2], [0.06, 0.045, 0.03], n=5)
				sphere(pc.name, m, 0.045, tuple(p2), seg=6, rings=4)
		elif kind == 1:
			sphere(pc.name, m, rnd(0.25, 0.4), (x, y, z + 0.1), scale=(1, 1, 0.7), seg=12, rings=8, bump=0.25)
		else:
			# a fan
			pts = [(0, 0)]
			for j in range(8):
				t = j / 7
				aa = math.pi * (0.15 + 0.7 * t)
				pts.append((math.cos(aa) * 0.55, math.sin(aa) * 0.6))
			sheet(pc.name, m, pts, (x, y, z), (0, 0, rnd(0, 180)), thick=0.03)


def pc_kelp(pc):
	for k in range(R.randint(5, 8)):
		x, y = rnd(-0.8, 0.8), rnd(-0.8, 0.8)
		z0 = pc.ground(x, y)
		top = min(0.3 - pc.y, z0 + rnd(1.0, 2.2))
		n = 6
		pts = []
		for i in range(n + 1):
			t = i / n
			pts.append(Vector((x + math.sin(t * 3 + k) * 0.15, y + math.cos(t * 2.5 + k) * 0.12, z0 + (top - z0) * t)))
		tube(pc.name, R.choice(["kelp", "kelp_dark"]), pts, [0.05, 0.05, 0.045, 0.04, 0.035, 0.03, 0.02], n=4)
		for i in range(2, n, 2):
			sheet(pc.name, "kelp", [(0, 0), (0.25, 0.08), (0.35, 0.25), (0.1, 0.18)], tuple(pts[i]), (0, 0, rnd(0, 360)), thick=0.01)


def pc_driftwood(pc):
	L = rnd(2.0, 3.0)
	pts = []
	for i in range(6):
		t = i / 5
		x = (t - 0.5) * L
		pts.append(Vector((x, math.sin(t * 3) * 0.15, pc.ground(x, 0) + 0.12)))
	tube(pc.name, "driftwood", pts, [0.17, 0.2, 0.18, 0.15, 0.12, 0.08], n=7, tint=rnd(0.9, 1.1))
	for k in range(2):
		t = rnd(0.2, 0.8)
		b0 = pts[int(t * 5)]
		tube(pc.name, "driftwood", [b0, b0 + Vector((rnd(-0.3, 0.3), rnd(0.4, 0.7), rnd(0.1, 0.3)))], [0.07, 0.03], n=5)
	boulder(pc, L * 0.45, 0.3, pc.ground(L * 0.45, 0.3), 0.22)


def pc_crates(pc):
	for k in range(R.randint(2, 3)):
		s = rnd(0.55, 0.75)
		x, y = rnd(-0.6, 0.6), rnd(-0.5, 0.5)
		z = pc.ground(x, y) - 0.05
		rot = rnd(0, 90)
		box(pc.name, "wood", (s, s, s), (x, y, z + s / 2), (rnd(-6, 6), rnd(-6, 6), rot), bevel=0.03, tint=rnd(0.8, 1.1))
		for sx in (-1, 1):
			box(pc.name, "wood_dark", (s + 0.02, 0.06, s * 0.98), (x + sx * 0.0, y, z + s / 2), (0, 0, rot + 90 * (sx > 0)), bevel=0.0)
	x, y = 0.9, 0.2
	z = pc.ground(x, y)
	lathe(pc.name, "wood", [(0.0, 0), (0.26, 0), (0.32, 0.35), (0.26, 0.7), (0.0, 0.7)], (x, y, z - 0.05), rot=(rnd(-8, 8), 70, 0), n=14)
	for zz in (0.15, 0.55):
		torus(pc.name, "iron", 0.3, 0.02, (x - 0.35 + zz, y, z + 0.25), rot=(0, 70, 0), seg=14, segr=4)


def pc_nest(pc):
	z = pc.ground(0, 0)
	for k in range(26):
		a = k * 2 * math.pi / 26 + rnd(-0.1, 0.1)
		r_ = rnd(0.32, 0.45)
		p0 = Vector((math.cos(a) * r_, math.sin(a) * r_, z + rnd(0.0, 0.15)))
		p1 = Vector((math.cos(a + 0.9) * r_, math.sin(a + 0.9) * r_, z + rnd(0.05, 0.2)))
		tube(pc.name, "twig", [p0, (p0 + p1) / 2 + Vector((0, 0, 0.06)), p1], 0.018, n=4)
	cyl(pc.name, "twig", 0.36, 0.08, (0, 0, z), n=12, tint=0.7)
	for k in range(R.randint(1, 3)):
		sphere(pc.name, "egg", 0.07, (rnd(-0.12, 0.12), rnd(-0.12, 0.12), z + 0.13), scale=(1, 1, 1.3), seg=8, rings=6)
	# white streaks on the rock round about
	for k in range(5):
		a = rnd(0, 6.28)
		r_ = rnd(0.6, 1.3)
		x, y = math.cos(a) * r_, math.sin(a) * r_
		sphere(pc.name, "guano", rnd(0.12, 0.25), (x, y, pc.ground(x, y)), scale=(1.4, 0.7, 0.12), seg=8, rings=4)
	for k in range(3):
		x, y = rnd(-0.6, 0.6), rnd(-0.6, 0.6)
		sheet(pc.name, "wing", [(0, 0), (0.18, 0.02), (0.2, 0.05), (0.02, 0.03)], (x, y, pc.ground(x, y) + 0.02), (90, 0, rnd(0, 360)), thick=0.005)


def pc_grass(pc):
	mat = "dune" if LVL.pal in ("misty", "tropic", "drowned") else "grass"
	for k in range(R.randint(14, 24)):
		x, y = rnd(-0.9, 0.9), rnd(-0.9, 0.9)
		z = pc.ground(x, y)
		hh = rnd(0.35, 0.8)
		a = rnd(0, 6.28)
		lean = rnd(0.05, 0.25)
		tube(pc.name, mat, [Vector((x, y, z - 0.05)), Vector((x + math.cos(a) * lean * 0.4, y + math.sin(a) * lean * 0.4, z + hh * 0.6)),
			Vector((x + math.cos(a) * lean, y + math.sin(a) * lean, z + hh))], [0.025, 0.015, 0.003], n=3, tint=rnd(0.8, 1.2))


def pc_floor(pc, r=(13.2, 9.2)):
	"""the drowned garden's tiled floor: worn pale tiles with a teal border, some lifted or missing"""
	rx, rz = r
	tile = 0.62
	n = int(max(rx, rz) / tile) + 2
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			x = i * tile
			y = j * tile
			if (x / rx) ** 2 + (y / rz) ** 2 > 0.86:
				continue
			wx, wz = pc.world(x, y)
			g = LVL.at(wx, wz)
			if g < 0.5 or g > 0.75:
				continue
			if R.random() < 0.06:
				continue
			edge = (x / rx) ** 2 + (y / rz) ** 2 > 0.7
			m = "tile_teal" if edge or ((i + j) % 7 == 0) else ("marble" if (i * 3 + j) % 5 == 0 else "tile")
			lift = rnd(0, 6) if R.random() < 0.08 else 0
			box(pc.name, m, (tile * 0.94, tile * 0.94, 0.08), (x, y, g - pc.y - 0.02 + lift * 0.01), (lift, rnd(-1, 1), rnd(-1.5, 1.5)),
				bevel=0.02, tint=rnd(0.8, 1.08))


def pc_statue(pc):
	"""the stone lady of the garden, holding out an empty lamp"""
	g = pc.ground(0, 0)
	stone_base(pc.name, 1.5, 1.5, 0.9, "marble", (0, 0, g - 0.1), row=0.3, cap_mat="marble")
	z0 = g + 0.85
	# robe
	lathe(pc.name, "marble", [(0.0, 0), (0.62, 0), (0.6, 0.15), (0.5, 0.7), (0.4, 1.2), (0.33, 1.55), (0.3, 1.7), (0.0, 1.7)], (0, 0, z0), n=18)
	for k in range(10):
		a = k * 2 * math.pi / 10
		tube(pc.name, "marble", [Vector((math.cos(a) * 0.58, math.sin(a) * 0.58, z0 + 0.05)), Vector((math.cos(a) * 0.36, math.sin(a) * 0.36, z0 + 1.3))],
			0.05, n=4)
	# shoulders, head under a hood
	sphere(pc.name, "marble", 0.36, (0, 0, z0 + 1.8), scale=(1.15, 0.8, 0.55), seg=14, rings=8)
	sphere(pc.name, "marble", 0.2, (0, -0.02, z0 + 2.12), scale=(0.9, 1.0, 1.1), seg=12, rings=8)
	sphere(pc.name, "marble", 0.27, (0, 0.04, z0 + 2.18), scale=(1.0, 1.0, 1.08), seg=12, rings=8, tint=0.92)
	# arms held out forward with the lamp
	lamp = Vector((0, -0.95, g + 3.05 - 0.1))
	for sx in (-1, 1):
		sh = Vector((sx * 0.34, -0.05, z0 + 1.82))
		el = Vector((sx * 0.3, -0.5, z0 + 1.95))
		hd = lamp + Vector((sx * 0.14, 0.05, -0.22))
		tube(pc.name, "marble", [sh, el, hd], [0.1, 0.085, 0.07], n=7)
		sphere(pc.name, "marble", 0.07, tuple(hd), seg=8, rings=6)
	# the lamp itself: a bronze cage, empty and dark until it is lit
	cyl(pc.name, "bronze", 0.17, 0.05, tuple(lamp + Vector((0, 0, -0.22))), n=10)
	for k in range(6):
		a = k * 2 * math.pi / 6
		box(pc.name, "bronze", (0.025, 0.025, 0.36), tuple(lamp + Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, -0.02))), bevel=0)
	cone(pc.name, "bronze", 0.2, 0.14, tuple(lamp + Vector((0, 0, 0.16))), n=10, smooth=False)
	torus(pc.name, "bronze", 0.05, 0.012, tuple(lamp + Vector((0, 0, 0.34))), rot=(90, 0, 0), seg=10, segr=4)
	# a carved lamp sign on the plinth and broken flowers of stone
	box(pc.name, "stone_dark", (0.5, 0.04, 0.4), (0, -0.77, g + 0.45), bevel=0.01)


def pc_vault(pc):
	"""a sealed stone doorway cut into the cliff behind the statue (the door slab is an item)"""
	g = pc.ground(0, 1.0)
	for sx in (-1, 1):
		stone_base(pc.name, 0.7, 0.8, 3.0, "sandstone", (sx * 1.65, 0.6, g - 0.3), row=0.42)
	box(pc.name, "sandstone", (4.2, 1.0, 0.6), (0, 0.6, g + 2.95), bevel=0.06, seg=2)
	box(pc.name, "sandstone", (3.4, 0.9, 0.4), (0, 0.6, g + 3.45), bevel=0.05, seg=2)
	# the carved lamp over the lintel
	cyl(pc.name, "stone_pale", 0.26, 0.06, (0, 0.06, g + 2.95), rot=(90, 0, 0), n=16)
	for k in range(5):
		a = math.pi * (0.1 + 0.8 * k / 4)
		box(pc.name, "stone_pale", (0.05, 0.05, 0.42), (math.cos(a) * 0.45, 0.06, g + 2.95 + math.sin(a) * 0.45), (0, math.degrees(-a) + 90, 0), bevel=0)
	box(pc.name, "black", (2.7, 0.6, 2.75), (0, 1.0, g + 1.3), bevel=0)


def pc_column(pc, broken=False):
	g = pc.ground(0, 0)
	stone_base(pc.name, 1.0, 1.0, 0.4, "marble", (0, 0, g - 0.15), row=0.2)
	h = rnd(1.0, 1.8) if broken else 3.2
	n = 16
	cyl(pc.name, "marble", 0.38, h, (0, 0, g + 0.25), r2=0.34, n=n, tint=rnd(0.85, 1.0))
	for k in range(8):
		a = k * 2 * math.pi / 8
		box(pc.name, "stone_pale", (0.05, 0.05, h * 0.96), (math.cos(a) * 0.36, math.sin(a) * 0.36, g + 0.25 + h * 0.48), (0, 0, math.degrees(a)), bevel=0)
	if broken:
		# a jagged top and the fallen drums lying beside it
		for k in range(5):
			a = rnd(0, 6.28)
			cone(pc.name, "marble", 0.14, rnd(0.15, 0.35), (math.cos(a) * 0.2, math.sin(a) * 0.2, g + 0.25 + h), n=5, smooth=False)
		a = rnd(0, 6.28)
		for k in range(2):
			d = 1.1 + k * 0.85
			x, y = math.cos(a) * d, math.sin(a) * d
			cyl(pc.name, "marble", 0.36, 0.8, (x, y, pc.ground(x, y) + 0.3), rot=(90, 0, math.degrees(a) + 90 + rnd(-10, 10)), n=n)
	else:
		box(pc.name, "marble", (0.95, 0.95, 0.25), (0, 0, g + 0.25 + h + 0.12), bevel=0.04)
		box(pc.name, "marble", (0.8, 0.8, 0.15), (0, 0, g + 0.25 + h - 0.02), bevel=0.03)


def pc_ruin_wall(pc, L=5.0):
	segs = int(L / 0.9)
	for k in range(segs):
		x0 = -L / 2 + k * L / segs
		x1 = x0 + L / segs
		top = rnd(0.7, 2.2) if R.random() > 0.15 else 0.3
		g = min(pc.ground(x0, 0), pc.ground(x1, 0))
		stone_wall(pc.name, (x0, 0, 0), (x1, 0, 0), g - 0.3, g + top, mat="sandstone", row=0.32, blen=0.55, depth=0.5, mortar=True)
	for k in range(4):
		x = rnd(-L / 2, L / 2)
		y = rnd(-1.0, 1.0)
		box(pc.name, "sandstone", (rnd(0.3, 0.55), rnd(0.25, 0.4), rnd(0.2, 0.3)), (x, y, pc.ground(x, y) + 0.08), (rnd(-15, 15), rnd(-15, 15), rnd(0, 90)), bevel=0.04)


def pc_hull(pc, ring):
	"""the wreck of the Marigold: ribs and broken planking round the walls the game uses, open on its south side"""
	n = len(ring)
	gap = 9    # no planks between ring[9] and ring[10]: the breach
	c = Vector((sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n))
	hmax = 2.6
	for i in range(n):
		x, z = ring[i][0], ring[i][1]
		g = LVL.at(x, z) - pc.y
		out = (Vector((x, z)) - c).normalized()
		# a curved rib, leaning out
		b0 = Vector((x, -z, g - 0.3))
		b1 = Vector((x + out.x * 0.25, -(z + out.y * 0.25), g + 1.2))
		b2 = Vector((x + out.x * 0.45, -(z + out.y * 0.45), g + hmax + (0.6 if i < 2 or i == n - 1 else 0.0) - (0.9 if i in (gap, gap + 1) else 0.0)))
		tube(pc.name, "wood_dark", [b0, b1, b2], [0.16, 0.14, 0.11], n=6)
	for i in range(n):
		if i == gap:
			continue
		a = ring[i]
		b = ring[(i + 1) % n]
		near_gap = i in (gap - 1, gap + 1)
		for k in range(8):
			fz = 0.2 + k * 0.32
			if near_gap and fz > 1.2 and R.random() < 0.6:
				continue
			if R.random() < 0.08:
				continue
			oa = (Vector(a) - c).normalized() * (fz / hmax) * 0.45
			ob = (Vector(b) - c).normalized() * (fz / hmax) * 0.45
			pa = Vector((a[0] + oa.x, -(a[1] + oa.y), LVL.at(a[0], a[1]) - pc.y + fz))
			pb = Vector((b[0] + ob.x, -(b[1] + ob.y), LVL.at(b[0], b[1]) - pc.y + fz))
			d = pb - pa
			L = d.length
			m = (pa + pb) / 2
			yaw = math.degrees(math.atan2(d.y, d.x))
			box(pc.name, "wood", (L * rnd(0.98, 1.06), 0.09, 0.3), tuple(m), (rnd(-2, 2), rnd(-2, 2), yaw), bevel=0.02, tint=rnd(0.65, 1.0))
	# the gunwale along the top on the north side, deck beams across, a bowsprit and the stern post
	for i in range(0, 8):
		a = ring[i]
		b = ring[i + 1]
		oa = (Vector(a) - c).normalized() * 0.45
		ob = (Vector(b) - c).normalized() * 0.45
		pa = Vector((a[0] + oa.x, -(a[1] + oa.y), LVL.at(a[0], a[1]) - pc.y + hmax))
		pb = Vector((b[0] + ob.x, -(b[1] + ob.y), LVL.at(b[0], b[1]) - pc.y + hmax))
		tube(pc.name, "wood_dark", [pa, pb], 0.08, n=5)
	for (i, j) in ((1, 11), (3, 10), (5, 8)):
		a, b = ring[i], ring[j]
		pa = Vector((a[0], -a[1], LVL.at(a[0], a[1]) - pc.y + 2.3))
		pb = Vector((b[0], -b[1], LVL.at(b[0], b[1]) - pc.y + 2.0))
		if j == 10:
			pb = pa.lerp(pb, 0.55)
		box(pc.name, "wood_dark", ((pb - pa).length, 0.2, 0.18), tuple((pa + pb) / 2), (0, 0, math.degrees(math.atan2((pb - pa).y, (pb - pa).x))), bevel=0.02)
	bow = ring[6]
	tube(pc.name, "wood_dark", [Vector((bow[0] - 0.3, -bow[1], 1.6)), Vector((bow[0] + 2.6, -(bow[1] - 0.6), 2.6))], [0.12, 0.06], n=6)
	st = ring[0]
	box(pc.name, "wood_dark", (0.4, 1.8, 3.4), (st[0] - 0.4, -st[1], 1.3), (0, -8, 20), bevel=0.04)
	box(pc.name, "cream", (0.06, 1.3, 0.28), (st[0] - 0.62, -st[1], 2.4), (0, -8, 20), bevel=0.01)
	# spilled cargo and barnacles
	for k in range(5):
		x, z = c.x + rnd(-3, 3), c.y + rnd(-1.5, 1.5)
		box(pc.name, "wood", (0.5, 0.5, 0.5), (x, -z, LVL.at(x, z) - pc.y + 0.2), (rnd(-10, 10), rnd(-10, 10), rnd(0, 90)), bevel=0.03, tint=rnd(0.7, 1.0))
	for i in range(n):
		barnacles(pc.name, (ring[i][0], -ring[i][1], LVL.at(ring[i][0], ring[i][1]) - pc.y + 0.3), 4, 0.04, 0.2)


def pc_mast(pc, top):
	"""the fallen main mast, its torn sail, and the crow's nest lying at the far end"""
	a = Vector((0, 0))
	b = Vector((top[0] - pc.x, top[1] - pc.z))
	d = b - a
	L = d.length
	dirb = Vector((d.x, -d.y, 0)).normalized()
	side = Vector((-dirb.y, dirb.x, 0))
	pts = []
	for i in range(7):
		t = i / 6 * 0.86
		x, z = d.x * t, d.y * t
		pts.append(Vector((x, -z, LVL.at(pc.x + x, pc.z + z) - pc.y + 0.28)))
	tube(pc.name, "wood", pts, [0.3, 0.28, 0.26, 0.24, 0.22, 0.2, 0.18], n=10)
	for i in (1, 3, 5):
		torus(pc.name, "iron", 0.3 - i * 0.02, 0.025, tuple(pts[i]), rot=(0, 90, math.degrees(math.atan2(dirb.y, dirb.x))), seg=12, segr=4)
	# the yard, lying across, with the sail torn and draped over the sand
	mid = pts[3]
	y0 = mid - side * 2.2
	y1 = mid + side * 2.2
	tube(pc.name, "wood", [y0, y1], 0.12, n=7)
	sail = []
	for k in range(6):
		t = k / 5
		p0 = y0.lerp(y1, t)
		p1 = p0 - dirb * rnd(1.4, 2.4)
		sail.append((p0, p1))
	bm = bmesh.new()
	rows = []
	for (p0, p1) in sail:
		row = []
		for j in range(4):
			q = p0.lerp(p1, j / 3)
			gx, gz = pc.x + q.x, pc.z - q.y
			q.z = max(LVL.at(gx, gz) - pc.y + 0.05, q.z - j * 0.1)
			row.append(bm.verts.new(q + Vector((0, 0, math.sin(j * 1.7 + k) * 0.08))))
		rows.append(row)
	for k in range(len(rows) - 1):
		for j in range(3):
			if R.random() < 0.15:
				continue
			bm.faces.new((rows[k][j], rows[k + 1][j], rows[k + 1][j + 1], rows[k][j + 1]))
	kit._parts[pc.name].chunks.append((bm, "sail", 0.95))
	# the crow's nest: a barrel-sided platform on its side, where the key was tied
	nest = Vector((b.x, -b.y, LVL.at(top[0], top[1]) - pc.y))
	ang = math.degrees(math.atan2(dirb.y, dirb.x))
	cyl(pc.name, "wood", 0.75, 0.9, tuple(nest + Vector((0, 0, 0.05))), n=14, caps=False, rot=(rnd(-10, 10), 75, ang + 90))
	torus(pc.name, "iron", 0.76, 0.03, tuple(nest + Vector((0, 0, 0.5))), rot=(0, 75, ang + 90), seg=16, segr=4)
	for k in range(4):
		rope(pc.name, [pts[2] + side * (k - 1.5) * 0.3, pts[2] + side * (k - 1.5) * 0.7 + Vector((0, 0, -0.2)) - dirb * 1.2], 0.025)


def pc_broken_light(pc):
	"""the Drowned Light: a tall lighthouse, its lamp room torn open from above"""
	g = pc.ground(0, 0)
	h = 8.4
	rows = 24
	for i in range(rows):
		z0 = g - 0.6 + (h + 0.6) * i / rows
		z1 = g - 0.6 + (h + 0.6) * (i + 1) / rows
		r0 = 2.3 - 0.5 * i / rows
		r1 = 2.3 - 0.5 * (i + 1) / rows
		band = (i // 4) % 2
		mat = "stone_pale" if band == 0 else "stone_dark"
		if i >= rows - 4:
			# the torn top: only some of the ring is left
			for k in range(10):
				if R.random() < 0.45 + 0.12 * (i - (rows - 4)):
					continue
				a0 = k * 2 * math.pi / 10
				box(pc.name, mat, (0.45, (r0 * 2 * math.pi / 10) * 0.95, z1 - z0), (math.cos(a0 + 0.31) * r0, math.sin(a0 + 0.31) * r0, (z0 + z1) / 2),
					(0, 0, math.degrees(a0 + 0.31)), bevel=0.03)
			continue
		cyl(pc.name, mat, r0, z1 - z0, (0, 0, z0), r2=r1, n=24, tint=rnd(0.55, 0.75))
	# the door on the south side and windows up the tower
	box(pc.name, "stone_dark", (1.4, 0.5, 2.5), (0, -2.1, g + 1.2), bevel=0.04)
	box(pc.name, "black", (1.0, 0.4, 2.1), (0, -2.2, g + 1.05), bevel=0)
	for z in (3.0, 5.2):
		a = rnd(-0.6, 0.6)
		r_ = 2.3 - 0.5 * (z / h)
		box(pc.name, "black", (0.4, 0.3, 0.7), (math.cos(a - 1.57) * r_, math.sin(a - 1.57) * r_, g + z), (0, 0, math.degrees(a)), bevel=0)
	# the lamp room's iron frame, bent and twisted
	for k in range(8):
		a = k * 2 * math.pi / 8
		p0 = Vector((math.cos(a) * 1.75, math.sin(a) * 1.75, g + h - 0.6))
		p1 = p0 + Vector((math.cos(a) * rnd(0.2, 0.9), math.sin(a) * rnd(0.2, 0.9), rnd(0.8, 1.6)))
		tube(pc.name, "rust", [p0, (p0 + p1) / 2 + Vector((rnd(-0.2, 0.2), rnd(-0.2, 0.2), 0)), p1], 0.05, n=5)
	# claw marks gouged down the side
	for k in range(3):
		a = -0.9 + k * 0.18
		pts = []
		for i in range(6):
			t = i / 5
			z = g + 6.5 - t * 4.5
			r_ = 2.3 - 0.5 * ((z - g) / h) + 0.02
			pts.append(Vector((math.cos(a + t * 0.25) * r_, math.sin(a + t * 0.25) * r_, z)))
		tube(pc.name, "violet", pts, 0.07, n=4)
	# rubble all round the foot
	for k in range(16):
		a = rnd(0, 6.28)
		r_ = rnd(2.5, 4.0)
		x, y = math.cos(a) * r_, math.sin(a) * r_
		if y < -1.8 and abs(x) < 1.6:
			continue
		box(pc.name, R.choice(["stone_pale", "stone_dark"]), (rnd(0.3, 0.6), rnd(0.25, 0.45), rnd(0.2, 0.35)), (x, y, pc.ground(x, y) + 0.1),
			(rnd(-20, 20), rnd(-20, 20), rnd(0, 90)), bevel=0.04, tint=rnd(0.5, 0.8))


def pc_claw_shell(pc):
	"""a cast-off claw as big as a rowboat, half sunk in the sand"""
	g = pc.ground(0, 0)
	sphere(pc.name, "shell_rust", 1.2, (0, 0, g + 0.2), scale=(1.5, 0.9, 0.7), seg=16, rings=10, bump=0.12, tint=0.7)
	for sgn, L in ((1, 2.6), (-1, 2.0)):
		pts = []
		for i in range(6):
			t = i / 5
			pts.append(Vector((1.4 + t * L, sgn * (0.35 + math.sin(t * 2.6) * 0.5 * (1 - t * 0.5)) * 0.8, g + 0.35 + t * 0.4 - t * t * 0.5)))
		tube(pc.name, "shell_rust", pts, [0.5, 0.48, 0.42, 0.32, 0.2, 0.05], n=10, tint=0.75)
		for i in range(1, 5):
			cone(pc.name, "shell_tip", 0.07, 0.22, tuple(pts[i] + Vector((0, -sgn * 0.3, 0.1))), rot=(sgn * 90, 0, 0), n=6)
	# a crack with a faint violet glow
	tube(pc.name, "violet", [Vector((-0.8, -0.82, g + 0.6)), Vector((-0.2, -0.86, g + 0.75)), Vector((0.5, -0.8, g + 0.5))], 0.04, n=4)


def pc_claw_marks(pc):
	for k in range(3):
		y = (k - 1) * 0.5
		pts = []
		for i in range(6):
			t = i / 5
			x = (t - 0.5) * 3.2
			pts.append(Vector((x, y + math.sin(t * 2) * 0.15, pc.ground(x, y) + 0.02)))
		tube(pc.name, "violet" if k == 1 else "charred", pts, [0.03, 0.09, 0.11, 0.1, 0.07, 0.02], n=4)


def pc_burnt_boat(pc):
	"""the fire-raiders' rowboat, scorched black"""
	g = pc.ground(0, 0)
	L, W = 3.4, 1.3
	for side in (-1, 1):
		for k in range(4):
			z = g + 0.05 + k * 0.16
			pts = []
			for i in range(7):
				t = i / 6
				x = (t - 0.5) * L * (1 - k * 0.05)
				y = side * W / 2 * math.sin(math.pi * t) ** 0.6 * (0.6 + k * 0.13)
				pts.append(Vector((x, y, z + abs(t - 0.5) * 0.3)))
			if k == 3 and side == 1:
				pts = pts[:4]
			tube(pc.name, R.choice(["charred", "wood_dark"]), pts, 0.06, n=4, tint=rnd(0.6, 1.0))
	box(pc.name, "charred", (L * 0.9, 0.12, 0.08), (0, 0, g + 0.02), bevel=0.01)
	for k in range(3):
		box(pc.name, "charred", (0.15, W * 0.8, 0.05), ((k - 1) * 0.9, 0, g + 0.4), (0, 0, rnd(-8, 8)), bevel=0.01)
	for k in range(4):
		sphere(pc.name, "ember", 0.05, (rnd(-1.2, 1.2), rnd(-0.3, 0.3), g + 0.1), seg=6, rings=4)


PIECES = {
	"rocks": pc_rocks, "arch": pc_arch, "buoy_light": pc_buoy_light, "pier": pc_pier, "tree": pc_tree,
	"waterfall": pc_waterfall, "coral": pc_coral, "kelp": pc_kelp, "driftwood": pc_driftwood, "crates": pc_crates,
	"nest": pc_nest, "grass": pc_grass, "statue": pc_statue, "vault": pc_vault, "broken_light": pc_broken_light,
	"claw_shell": pc_claw_shell, "claw_marks": pc_claw_marks, "burnt_boat": pc_burnt_boat,
}


# the landmarks themselves live in pieces.py
import pieces
pieces.X = sys.modules[__name__]
old_tree = pc_tree
PIECES.update(pieces.TABLE)
import pieces2
PIECES.update(pieces2.TABLE)
import pieces3
PIECES.update(pieces3.TABLE)
import pieces4
PIECES.update(pieces4.TABLE)
import pieces5
pieces5.X = sys.modules[__name__]
PIECES.update(pieces5.TABLE)
import pieces6
pieces6.X = sys.modules[__name__]
PIECES.update(pieces6.TABLE)
import pieces7
pieces7.X = sys.modules[__name__]
PIECES.update(pieces7.TABLE)
pc_hull, pc_mast, pc_column, pc_ruin_wall = pieces.pc_hull, pieces.pc_mast, pieces.pc_column, pieces.pc_ruin_wall


# ------------------------------------------------------------------ the land
kit.PAL.update({
	"flag":  ((0.80, 0.64, 0.49), 0.9, 0.0, None, 0, 0.22),
	"kerb":  ((0.84, 0.71, 0.55), 0.92, 0.0, None, 0, 0.35),
	"wall":  ((0.62, 0.53, 0.43), 0.94, 0.0, None, 0, 0.5),
})


class Isle:
	"""everything a place's own file (isle_<name>.py) can work with while its island is being built"""

	def __init__(self, lid, style):
		self.id, self.style = lid, style
		self.rng = random.Random(4200 + Levels_index(lid))
		L = LVL.L
		self.land = N.Land(L["h"], L["nx"], L["nz"], L["ox"], L["oz"], L["step"], L["src"])
		self.rock = N.Soup()
		self.soil = N.Soup()
		self.placed = []
		self.paths = []
		self.spots = []
		self.keep = L.get("keep", [])
		self.kit = kit
		self.garden = None
		self.paved = []
		self.pools = []

	def clear_of(self, x, z, pad=0.0):
		"""true where nothing the girl needs is in the way"""
		for (a, b, r) in self.keep:
			if (a - x) ** 2 + (b - z) ** 2 < (r + pad) ** 2:
				return False
		for (p, w) in self.paths:
			if p.near(x, z) < w / 2 + pad:
				return False
		return True


STYLE = dict(
	paths="flag",        # flag: paved with kerbs, earth: trodden earth, sand: nothing but the sand
	earth_from=0.3,      # trodden earth starts this high above the water
	lush=1.0,            # how much grows
	turf=0.85,           # how green the tops are
	beach_turf=0.66,     # height at which grass starts on the beaches
	mud=0.0,
	big=1.0,             # size of the rock columns
	skirt=1.0,           # how many lower crags stand in the water in front of the cliffs
	stacks=(),           # sea stacks: (x, z, radius, height)
	pools=1.0,           # how many stones ring the pits in the ground; 0 leaves them to the island's own dress()
	coral=0.0, weed=1.0, wisteria=0.0, vines=0.25, dry=0.0,
	flowers=("pl_flower_w", "pl_flower_w", "pl_flower_w", "pl_flower_y"),
	shrubs=("pl_shrub_a", "pl_shrub_b"),
)


def turf_at(isle, x, z):
	"""how green the ground is here, 0..1"""
	S, L = isle.style, isle.land
	i, j = L.cell(x, z)
	src, h = int(L.S[j, i]), L.at(x, z)
	n = N.n2(x, z, 0.35, 3.0) * 0.6 + N.n2(x, z, 1.1, 8.0) * 0.4
	if src == 1:
		k = S["turf"] * N.sstep(0.55, 0.95, h) * (0.62 + 0.5 * N.sstep(0.35, 0.6, n))
	elif src == 3:
		k = 0.0
	else:
		k = N.sstep(S["beach_turf"], S["beach_turf"] + 0.16, h + (n - 0.5) * 0.3) * S["turf"]
	for (p, w) in isle.paths:
		d = p.near(x, z)
		if d < w / 2 + 0.7:
			k *= N.sstep(w / 2 - 0.15, w / 2 + 0.7, d)
	return max(0.0, min(1.0, k))


def land_masks(isle):
	S, L = isle.style, isle.land
	def masks(x, z, h, slope, src):
		sand = 0.0
		if src in (2, 3) or (src == 4 and S["paths"] == "earth" and 0.4 < S["earth_from"] > h - 0.12):
			sand = 1.0
		elif src == 4 and S["paths"] != "earth":
			sand = N.sstep(1.35, 0.85, h)      # a paved way up starts on the beach. Up on the grass there is no sand under it
		elif src == 0:
			sand = N.sstep(-1.3, -0.5, h)
		elif src == 1 and h < 0.55:
			sand = 0.55 * N.sstep(0.6, 0.2, h) if slope < 0.8 else 0.0
		turf = turf_at(isle, x, z) if h > 0.3 else 0.0
		earth = 0.0
		for (p, w) in isle.paths:
			d = p.near(x, z)
			if d < w / 2 + 0.6:
				n = N.n2(x, z, 0.9, 14.0) - 0.5
				k = 1.0 if S["paths"] == "earth" else (0.75 if src == 1 else N.sstep(0.85, 1.35, h) * 0.85)
				earth = max(earth, N.sstep(w / 2 + 0.5, w / 2 - 0.2, d + n * 0.8) * N.sstep(S["earth_from"], S["earth_from"] + (0.01 if S["earth_from"] < 0.4 else 0.25), h) * k)
		return (1.0 if h > 0.5 else 0.4, max(0.0, sand * (1 - earth)), earth, turf)
	return masks


def lay_paths(isle):
	"""the ways up: paved with uneven slabs between chunky kerbs, breaking up where they reach the sand"""
	S, L, g = isle.style, isle.land, isle.rng
	part("paths")
	for r in LVL.L["ramps"]:
		p = N.Path([tuple(q) for q in r["pts"]], L)
		w = r["w"]
		isle.paths.append((p, w))
		if S["paths"] != "flag":
			continue
		# paving only on ground that stays dry
		d0, d1 = 0.0, p.len
		while d0 < d1 and p.at(d0)[0][1] < 0.42:
			d0 += 0.2
		while d1 > d0 and p.at(d1)[0][1] < 0.42:
			d1 -= 0.2
		if d1 - d0 < 1.0:
			continue
		# run on a little way at the top, the last stones thinning out into the grass
		end, before = p.p[-1], p.p[-6]
		ln = math.hypot(end[0] - before[0], end[2] - before[2]) or 1.0
		fx, fz = (end[0] - before[0]) / ln, (end[2] - before[2]) / ln
		if d1 > p.len - 0.3:
			for k in range(7):
				t = 0.35 + k * 0.42
				x, z = end[0] + fx * t - fz * g.uniform(-0.6, 0.6) * (1 - k * 0.08), end[2] + fz * t + fx * g.uniform(-0.6, 0.6) * (1 - k * 0.08)
				if L.slope_at(x, z) > 0.5:
					continue
				s_ = g.uniform(0.26, 0.4) * (1 - k * 0.05)
				a0 = g.uniform(0, 6.28)
				N.slab(kit, "paths", "flag", [(x + math.cos(a0 + i * 1.047 + g.uniform(-0.2, 0.2)) * s_, z + math.sin(a0 + i * 1.047 + g.uniform(-0.2, 0.2)) * s_ * 0.85)
					for i in range(6)], L.at(x, z) + 0.035, 0.12, g)
		wide = min(w * 0.78, 2.0)
		N.pave(kit, "paths", p, wide, g, d0=d0, d1=d1, ragged=0.06)
		N.kerb(kit, "paths", p, wide, g, d0=d0 + 0.2, d1=d1 - 0.1, h=0.2, w=0.28, blk=(0.34, 0.62), sink=0.4, gaps=0.12)
		isle.paved.append((p, wide, d0, d1))


def _all_mesh(names, leaves=True):
	"""every point and face of these parts. leaves=False: without the crowns of the trees"""
	verts, polys = [], []
	for n in names:
		o = kit._parts[n].obj
		mw = o.matrix_world
		base = len(verts)
		green = set() if leaves else {k for k, m in enumerate(o.data.materials) if m and ("leaf" in m.name or "frond" in m.name or "palm" in m.name)}
		verts += [mw @ v.co for v in o.data.vertices]
		polys += [[base + i for i in pl.vertices] for pl in o.data.polygons if pl.material_index not in green]
	return verts, polys


def place_pieces(isle, own):
	for k, q in enumerate(LVL.L["pieces"]):
		kind = q["k"]
		x, _, z = q["p"]
		if kind == "tree" and LVL.pal in ("ruin", "misty", "north"):
			continue                       # a leafy one is a plant, and grows with the rest of them (wild.py)
		name = "%s_%d" % (kind, k)
		kit.R.seed(name)                   # so that no piece changes when another one does
		fn = getattr(own, "pc_" + kind, None) if own else None
		if kind == "floor":
			pc = Piece(name, x, z, 0.0, 1.0, y=0.0)
			(fn or pc_floor)(pc, tuple(q.get("r", (13.2, 9.2))))
		elif kind == "hull":
			pc = Piece(name, 0.0, 0.0, 0.0, 1.0, y=0.0)
			(fn or pc_hull)(pc, [(b[0], b[1]) for b in LVL.L["blocks"]])
		elif kind == "mast":
			pc = Piece(name, x, z, 0.0, 1.0)
			(fn or pc_mast)(pc, q["top"])
		elif kind == "column":
			pc = Piece(name, x, z, q["rot"], 1.0)
			(fn or pc_column)(pc, q.get("broken", False))
		elif kind == "ruin_wall":
			pc = Piece(name, x, z, q["rot"], 1.0)
			(fn or pc_ruin_wall)(pc, q.get("len", 5.0))
		elif kind == "palisade":
			pc = Piece(name, x, z, q["rot"], 1.0)
			pieces2.pc_palisade(pc, q.get("len", 5.0))
		elif fn or kind in PIECES:
			pc = Piece(name, x, z, q["rot"], q["s"], y=q["p"][1] or None)
			pc.isle = isle
			pc.sign = q.get("sign", False)
			pc.len = q.get("len", 3.0)
			(fn or PIECES[kind])(pc)
		else:
			print("no piece", kind)
			continue
		pc.done()


def level(lid, fast=False):
	"""build one island: the land, its rocks, the set pieces, the sea chart and the plants.
	fast leaves out most of the baked shade, for a quick look"""
	global LVL
	import importlib, time
	t0 = time.time()
	reset(900 + Levels_index(lid))
	LVL = Level(lid)
	own = importlib.import_module("isle_" + lid) if os.path.exists(os.path.join(HERE, "isle_%s.py" % lid)) else None
	style = dict(STYLE)
	if own:
		own.X = sys.modules[__name__]
		style.update(getattr(own, "STYLE", {}))
	isle = Isle(lid, style)
	g, L = isle.rng, isle.land
	lay_paths(isle)
	keep = getattr(own, "bare", None)
	isle.placed = N.clad(isle.rock, L, g, keep=(lambda x, z: keep(isle, x, z)) if keep else None, big=style["big"], skirt=style["skirt"],
		free=lambda x, z: isle.clear_of(x, z, 1.0))
	N.rubble(isle.rock, L, isle.placed, g, keep=lambda x, z: isle.clear_of(x, z, 0.5))
	for (x, z, r, h) in style["stacks"]:
		isle.spots += N.stack(isle.rock, x, z, r, h, g)
	# pits dug into the ground are rock pools that keep their water when the tide is out
	pools = LVL.L.get("cuts", []) if style["pools"] else []
	for k, (x, z, rx, rz, h) in enumerate(pools):
		rim = min(L.at(x + math.cos(a) * rx * 1.5, z + math.sin(a) * rz * 1.5) for a in [i * 0.52 for i in range(12)])
		y = min(max(rim - 0.12, h + 0.25), N.HIGH - 0.12)
		isle.pools.append((x, z, rx, rz, y))
		isle.spots += N.rock_pool(isle.rock, L, "pool_%d" % k, x, z, rx, rz, y, g, free=lambda a, b: isle.clear_of(a, b, 0.55), stones=style["pools"])
	place_pieces(isle, own)
	if own and hasattr(own, "dress"):
		own.dress(isle)
	N.ground(isle.soil, L, land_masks(isle), sink=getattr(isle, "sink", None))
	build_objects()
	solid = [n for n in kit._order if kit._parts[n].obj.data.polygons]
	colorize(ao=True, ao_dist=0.6, ao_rays=5 if fast else 10, ao_k=0.75)
	kv, kp = _all_mesh(solid)
	rv, rp = isle.rock.polys_blender()
	sv, sp = isle.soil.polys_blender()
	join = lambda a, b: (a[0] + b[0], [list(q) for q in a[1]] + [[len(a[0]) + i for i in q] for q in b[1]])
	rays = 5 if fast else 16
	N.soup_object(isle.soil, "ground", "land_" + LVL.pal, extra=join((rv, rp), (kv, kp)), ao_dist=1.6, ao_rays=rays)
	N.soup_object(isle.rock, "rock", "land_" + LVL.pal, extra=join((sv, sp), (kv, kp)), ao_dist=1.4, ao_rays=rays)
	print("BUILT", lid, "%.0fs" % (time.time() - t0), "rock", len(isle.rock.v), "ground", len(isle.soil.v), "pieces", len(kv))
	# the sea needs the true shoreline, the plants need to know what they stand on
	av, ap = join(join((sv, sp), (rv, rp)), (kv, kp))
	whole = BVHTree.FromPolygons(av, ap)
	bare_ = BVHTree.FromPolygons(*join((sv, sp), (rv, rp)))
	x1, z1 = L.ox + (L.nx - 1) * L.st, L.oz + (L.nz - 1) * L.st
	if not LVL.L.get("under"):
		# the crown of a tree that hangs over the water is no shore
		N.water_map("lvl_" + lid, BVHTree.FromPolygons(*join(join((sv, sp), (rv, rp)), _all_mesh(solid, leaves=False))), (L.ox - 6, L.oz - 6, x1 + 6, z1 + 6), 0.5 if fast else 0.25)

	def blocked(x, z, r):
		if not isle.clear_of(x, z, r * 0.6):
			return True
		a, _, _, _ = whole.ray_cast(Vector((x, -z, 30.0)), Vector((0, 0, -1)), 60.0)
		b, _, _, _ = bare_.ray_cast(Vector((x, -z, 30.0)), Vector((0, 0, -1)), 60.0)
		return a is not None and b is not None and a.z - b.z > 0.12
	G_ = N.Garden("lvl_" + lid, L, bare_, g, blocked)
	isle.garden = G_
	if own and hasattr(own, "plant"):
		own.plant(isle, G_)
	N.green(G_, L, isle.placed, g, lush=style["lush"], turf=lambda x, z: turf_at(isle, x, z), flowers=style["flowers"], shrubs=style["shrubs"],
		wisteria=style["wisteria"], vines=style["vines"], dry=style["dry"])
	for (x, y, z, r) in isle.spots:
		for _ in range(g.randint(1, 3)):
			G_.plant(("pl_moss_a", "pl_moss_c", "pl_grass_b", "pl_bush_a", "pl_fern_a"), x + g.uniform(-r, r), z + g.uniform(-r, r), (0.6, 1.0), room=0.18)
	N.sea_garden(G_, L, g, (L.ox + 4, L.oz + 4, x1 - 4, z1 - 2), coral=style["coral"], weed=style["weed"])
	for (x, z, rx, rz, y) in isle.pools:
		N.pool_garden(G_, x, z, rx, rz, y, g)
	G_.save()
	path = os.path.join(OUT, "lvl_%s.glb" % lid)
	bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_animations=False,
		export_texcoords=True)
	print("EXPORTED lvl_" + lid, "%.0fs" % (time.time() - t0))


def Levels_index(lid):
	return ["reef", "wreck", "gulls", "garden", "drowned", "heron", "cove", "kites", "stormhead", "town", "stair", "winter", "theatre", "mangrove", "bones", "abbey", "moonwell", "pear", "yard"].index(lid)


# ------------------------------------------------------------------ things to find
def iron_lantern(p, z, s=1.0, mat_glass="lamp_glass"):
	"""an old square iron lantern whose glass lights up when it is lit (glow_boost in the game)"""
	box(p, "iron", (0.36 * s, 0.36 * s, 0.05 * s), (0, 0, z), bevel=0.01)
	box(p, mat_glass, (0.26 * s, 0.26 * s, 0.34 * s), (0, 0, z + 0.2 * s), bevel=0.0)
	cyl(p, "flame", 0.035 * s, 0.1 * s, (0, 0, z + 0.12 * s), n=6)
	for sx in (-1, 1):
		for sy in (-1, 1):
			box(p, "iron", (0.035 * s, 0.035 * s, 0.38 * s), (sx * 0.14 * s, sy * 0.14 * s, z + 0.21 * s), bevel=0)
	cone(p, "iron", 0.26 * s, 0.18 * s, (0, 0, z + 0.4 * s), n=4, rot=(0, 0, 45), smooth=False)
	torus(p, "iron", 0.05 * s, 0.012 * s, (0, 0, z + 0.62 * s), rot=(90, 0, 0), seg=10, segr=4)


def it_lantern():
	reset(31)
	part("it")
	stone_base("it", 0.42, 0.42, 1.15, "stone", (0, 0, -0.1), row=0.29, blen=0.42, cap_mat="stone_pale")
	iron_lantern("it", 1.13)
	for k in range(3):
		barnacles("it", (rnd(-0.2, 0.2), -0.23, rnd(0.0, 0.3)), 2, 0.03, 0.05)
	export("it_lantern")


def it_daymark():
	reset(32)
	part("it")
	# a cairn of stones with an iron frame holding the big day-mark lamp
	for k in range(5):
		r_ = 0.95 - k * 0.17
		for j in range(max(3, int(7 - k))):
			a = j * 2 * math.pi / max(3, int(7 - k)) + k * 0.4
			boulder("it", math.cos(a) * r_ * 0.7, math.sin(a) * r_ * 0.7, k * 0.24, rnd(0.26, 0.34), "stone")
	for k in range(3):
		a = k * 2 * math.pi / 3
		tube("it", "iron", [Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 1.0)), Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, 2.7))], 0.04, n=5)
	torus("it", "iron", 0.2, 0.025, (0, 0, 2.0), seg=12, segr=4)
	iron_lantern("it", 2.72, 1.55)
	flag("it", (0.15, 0.0, 3.6), 0.6, 0.35)
	export("it_daymark")


def it_salvage():
	reset(33)
	part("it")
	box("it", "wood", (0.5, 0.4, 0.32), (0, 0, 0.12), (8, 4, 20), bevel=0.02, tint=0.85)
	box("it", "wood_dark", (0.52, 0.06, 0.34), (0, 0.0, 0.12), (8, 4, 110), bevel=0.0)
	torus("it", "rope", 0.16, 0.035, (0.32, -0.12, 0.05), seg=14, segr=5)
	torus("it", "rope", 0.12, 0.035, (0.3, -0.1, 0.11), seg=14, segr=5)
	for k in range(5):
		x, y = rnd(-0.35, 0.35), rnd(-0.35, 0.1)
		R.choice([lambda: gear("it", (x, y - 0.2, 0.06), rnd(0.06, 0.1), w=0.03, teeth=8, rot=(rnd(-20, 20), 0, 0)),
			lambda: cyl("it", "brass", rnd(0.03, 0.06), rnd(0.1, 0.25), (x, y - 0.2, 0.02), rot=(90, 0, rnd(0, 180)), n=8)])()
	torus("it", "iron", 0.22, 0.02, (-0.25, 0.1, 0.03), rot=(10, 0, 0), seg=16, segr=4)
	export("it_salvage")


def it_glass():
	reset(34)
	part("it")
	for k in range(4):
		a = rnd(0, 6.28)
		r_ = rnd(0.0, 0.12)
		sphere("it", R.choice(["seaglass", "seaglass", "seaglass2"]), rnd(0.05, 0.08), (math.cos(a) * r_, math.sin(a) * r_, 0.03),
			scale=(1.2, 0.9, 0.55), seg=8, rings=5, smooth=False)
	export("it_glass", ao=False)


def it_dig():
	reset(35)
	part("it")
	sphere("it", "sand", 0.42, (0, 0, -0.18), scale=(1.0, 0.85, 0.5), seg=14, rings=8, bump=0.15)
	for sx in (-1, 1):
		box("it", "driftwood", (0.6, 0.06, 0.05), (0, 0, 0.06), (0, 0, 45 * sx), bevel=0.01)
	for k in range(4):
		a = rnd(0, 6.28)
		sphere("it", "shell_tip", 0.05, (math.cos(a) * 0.45, math.sin(a) * 0.4, 0.0), scale=(1, 0.7, 0.4), seg=6, rings=4)
	export("it_dig")


def it_chart():
	reset(36)
	part("it")
	boulder("it", 0, 0.05, 0.0, 0.3, "stone")
	cyl("it", "brass_old", 0.08, 0.55, (-0.25, 0.0, 0.25), rot=(0, 90, 15), n=12)
	cyl("it", "parchment", 0.07, 0.25, (0.28, -0.05, 0.26), rot=(0, 90, 15), n=10)
	box("it", "knit_red", (0.04, 0.16, 0.16), (0.36, -0.03, 0.26), (0, 0, 15), bevel=0.01)
	export("it_chart")


def it_bottle():
	reset(37)
	part("it")
	lathe("it", "bottle", [(0.0, 0), (0.09, 0), (0.1, 0.02), (0.1, 0.22), (0.05, 0.3), (0.035, 0.38), (0.0, 0.38)], (0, 0, 0.05), rot=(0, 75, 20), n=12)
	cyl("it", "wood", 0.035, 0.06, (0.36, -0.13, 0.08), rot=(0, 75, 20), n=8)
	cyl("it", "parchment", 0.04, 0.16, (0.05, -0.02, 0.1), rot=(0, 75, 20), n=8)
	sphere("it", "sand", 0.18, (0.02, 0, -0.06), scale=(1.4, 1, 0.4), seg=10, rings=5)
	export("it_bottle")


def it_carving():
	reset(38)
	part("it")
	box("it", "stone_pale", (0.8, 0.22, 0.95), (0, 0, 0.42), (6, 0, 0), bevel=0.05, seg=2)
	box("it", "stone", (1.0, 0.4, 0.18), (0, 0, 0.0), bevel=0.04)
	for k in range(4):
		box("it", "stone_dark", (rnd(0.3, 0.6), 0.03, 0.04), (rnd(-0.08, 0.08), -0.12, 0.3 + k * 0.14), (6, 0, 0), bevel=0)
	cyl("it", "stone_dark", 0.1, 0.03, (0, -0.12, 0.82), rot=(96, 0, 0), n=12)
	export("it_carving")


def it_key():
	reset(39)
	part("it")
	box("it", "wood", (0.6, 0.45, 0.4), (0, 0, 0.18), (0, 0, 10), bevel=0.03, tint=0.8)
	# a big brass key lying on the crate
	torus("it", "brass", 0.07, 0.02, (-0.12, -0.02, 0.4), seg=12, segr=5)
	cyl("it", "brass", 0.018, 0.28, (-0.05, -0.02, 0.4), rot=(0, 90, 0), n=6)
	box("it", "brass", (0.05, 0.02, 0.08), (0.2, -0.02, 0.38), bevel=0)
	rope("it", [(-0.12, 0.05, 0.4), (-0.25, 0.15, 0.39), (-0.3, 0.2, 0.2)], 0.012)
	export("it_key")


def it_chest():
	reset(40)
	part("it")
	w, d, h = 0.9, 0.6, 0.45
	box("it", "wood", (w, d, h), (0, 0, h / 2), bevel=0.03)
	for x in (-0.3, 0.3):
		box("it", "brass_old", (0.06, d + 0.02, h + 0.02), (x, 0, h / 2), bevel=0.01)
	box("it", "brass", (0.12, 0.04, 0.14), (0, -d / 2 - 0.01, h - 0.08), bevel=0.01)
	for k in range(5):
		sphere("it", "brass", 0.02, (rnd(-0.4, 0.4), rnd(-0.25, 0.25), h * 0.6), seg=6, rings=4)
	lid = part("lid", "it", pivot=(0, d / 2, h))
	cyl("lid", "wood", d / 2, w, (-w / 2, 0, h), rot=(0, 90, 0), n=14, scale=(1, 1, 0.55))
	for x in (-0.3, 0.3):
		cyl("lid", "brass_old", d / 2 + 0.012, 0.06, (x - 0.03, 0, h), rot=(0, 90, 0), n=14, scale=(1, 1, 0.56))
	# gold and glass heaped inside (seen once the lid is up)
	for k in range(12):
		sphere("it", R.choice(["brass", "brass", "seaglass"]), rnd(0.04, 0.07), (rnd(-0.35, 0.35), rnd(-0.2, 0.2), h - 0.04), seg=6, rings=4)
	build_objects()
	anims({"open": (20, {"lid": lambda ph: (None, (-105 * sstep(0, 1, ph), 0, 0), None)})}, n=10)
	export("it_chest")


def it_coffer():
	reset(41)
	part("it")
	stone_base("it", 1.0, 0.7, 0.5, "stone_pale", (0, 0, -0.05), row=0.25, blen=0.35)
	for k in range(3):
		cyl("it", "stone_dark", 0.06, 0.02, ((k - 1) * 0.3, -0.36, 0.25), rot=(90, 0, 0), n=10)
	for k in range(8):
		sphere("it", R.choice(["brass", "seaglass"]), rnd(0.04, 0.06), (rnd(-0.35, 0.35), rnd(-0.2, 0.2), 0.42), seg=6, rings=4)
	lid = part("lid", "it", pivot=(0, 0, 0.5))
	box("lid", "stone_pale", (1.1, 0.8, 0.16), (0, 0, 0.53), bevel=0.04, seg=2)
	box("lid", "coral", (0.3, 0.3, 0.05), (0, 0, 0.63), (0, 0, 45), bevel=0.01)
	build_objects()
	anims({"open": (24, {"lid": lambda ph: ((0.7 * sstep(0, 0.7, ph), 0, -0.25 * sstep(0.5, 1, ph)), (0, 25 * sstep(0.55, 1, ph), 0), None)})}, n=12)
	export("it_coffer")


def it_vault():
	"""the vault door slab, set back in the frame of the stone doorway; it sinks into the ground when opened"""
	reset(42)
	part("it")
	door = part("door", "it", pivot=(0, 0.6, 0))
	box("door", "sandstone", (2.6, 0.35, 2.7), (0, 0.6, 1.3), bevel=0.05, seg=2)
	cyl("door", "stone_pale", 0.35, 0.05, (0, 0.42, 1.5), rot=(90, 0, 0), n=16)
	for k in range(7):
		a = math.pi * 2 * k / 7
		box("door", "stone_pale", (0.05, 0.04, 0.3), (math.cos(a) * 0.55, 0.42, 1.5 + math.sin(a) * 0.55), (0, -math.degrees(a) + 90, 0), bevel=0)
	build_objects()
	anims({"open": (36, {"door": lambda ph: ((0, 0, -2.75 * sstep(0, 1, ph)), None, None)})}, n=12)
	export("it_vault")


def it_tower_door():
	reset(43)
	part("it")
	door = part("door", "it", pivot=(-0.48, 0.6, 0))
	for k in range(5):
		box("door", "wood_dark", (0.19, 0.1, 2.05), (-0.38 + k * 0.19, 0.6, 1.02), bevel=0.01, tint=rnd(0.6, 0.9))
	for z in (0.4, 1.6):
		box("door", "iron", (0.95, 0.12, 0.08), (0, 0.58, z), bevel=0)
	torus("door", "iron", 0.07, 0.015, (0.3, 0.52, 1.0), rot=(90, 0, 0), seg=10, segr=4)
	build_objects()
	anims({"open": (24, {"door": lambda ph: (None, (0, 0, -100 * sstep(0, 1, ph)), None)})}, n=12)
	export("it_tower_door")


def it_nest_glass():
	reset(44)
	part("it")
	for k in range(22):
		a = k * 2 * math.pi / 22
		r_ = rnd(0.25, 0.34)
		p0 = Vector((math.cos(a) * r_, math.sin(a) * r_, rnd(0.0, 0.12)))
		p1 = Vector((math.cos(a + 1.0) * r_, math.sin(a + 1.0) * r_, rnd(0.04, 0.16)))
		tube("it", "twig", [p0, (p0 + p1) / 2 + Vector((0, 0, 0.05)), p1], 0.016, n=4)
	cyl("it", "twig", 0.26, 0.07, (0, 0, 0), n=12, tint=0.7)
	for k in range(5):
		sphere("it", R.choice(["seaglass", "seaglass2"]), 0.04, (rnd(-0.12, 0.12), rnd(-0.12, 0.12), 0.1), scale=(1.2, 0.9, 0.6), seg=6, rings=4, smooth=False)
	export("it_nest_glass")


def it_urn():
	reset(45)
	part("it")
	lathe("it", "clay", [(0.0, 0), (0.14, 0), (0.25, 0.15), (0.27, 0.35), (0.18, 0.55), (0.12, 0.62), (0.15, 0.66), (0.0, 0.66)], (0, 0, -0.08), rot=(8, 0, 0), n=16)
	torus("it", "tile_teal", 0.265, 0.02, (0, 0.03, 0.27), rot=(8, 0, 0), seg=16, segr=4)
	for k in range(3):
		box("it", "clay", (0.2, 0.15, 0.03), (rnd(-0.4, 0.4), rnd(-0.4, 0.4), 0.0), (rnd(-10, 10), rnd(-10, 10), rnd(0, 90)), bevel=0.01)
	export("it_urn")


def it_burnt():
	reset(46)
	part("it")
	for k in range(5):
		box("it", R.choice(["charred", "wood_dark"]), (rnd(0.5, 0.9), 0.12, 0.06), (rnd(-0.2, 0.2), rnd(-0.2, 0.2), 0.04 + k * 0.05),
			(rnd(-8, 8), rnd(-8, 8), rnd(0, 180)), bevel=0.01, tint=rnd(0.6, 1.0))
	for k in range(4):
		sphere("it", "ember", 0.035, (rnd(-0.2, 0.2), rnd(-0.2, 0.2), 0.08), seg=6, rings=4)
	cyl("it", "iron", 0.12, 0.25, (0.3, 0.1, 0.0), rot=(70, 0, 30), n=10, caps=False)
	export("it_burnt")


def it_oar():
	reset(47)
	part("it")
	cyl("it", "charred", 0.04, 1.5, (0, 0, -0.2), rot=(12, 0, 0), n=8)
	box("it", "charred", (0.2, 0.04, 0.6), (0, -0.33, 1.3), (12, 0, 0), bevel=0.02)
	# the raiders' mark scratched on the blade: a skull and a torch
	sphere("it", "bone" if "bone" in kit.PAL else "cream", 0.05, (0, -0.37, 1.38), scale=(1, 0.4, 1), seg=8, rings=5)
	box("it", "ember", (0.015, 0.02, 0.16), (0.05, -0.37, 1.22), (12, 0, 20), bevel=0)
	sphere("it", "sand", 0.25, (0, 0, -0.1), scale=(1.3, 1, 0.4), seg=10, rings=5)
	export("it_oar")


def it_barrel_note():
	reset(48)
	part("it")
	lathe("it", "wood", [(0.0, 0), (0.3, 0), (0.36, 0.4), (0.3, 0.8), (0.0, 0.8)], (0, 0, -0.05), n=16)
	for z in (0.1, 0.65):
		torus("it", "iron", 0.33, 0.02, (0, 0, z), seg=16, segr=4)
	box("it", "parchment", (0.25, 0.02, 0.3), (0, -0.36, 0.42), (8, 0, 4), bevel=0)
	cyl("it", "iron", 0.012, 0.06, (0, -0.37, 0.55), rot=(90, 0, 0), n=5)
	export("it_barrel_note")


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
	anims({"open": (24, {"door": lambda ph: (None, (0, 0, -112 * sstep(0, 1, ph)), None)})}, n=12)
	export("it_cage")


ITEMS = {"it_cage": it_cage, "it_lantern": it_lantern, "it_daymark": it_daymark, "it_salvage": it_salvage, "it_glass": it_glass, "it_dig": it_dig,
	"it_chart": it_chart, "it_bottle": it_bottle, "it_carving": it_carving, "it_key": it_key, "it_chest": it_chest,
	"it_coffer": it_coffer, "it_vault": it_vault, "it_tower_door": it_tower_door, "it_nest_glass": it_nest_glass,
	"it_urn": it_urn, "it_burnt": it_burnt, "it_oar": it_oar, "it_barrel_note": it_barrel_note}


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	a = "all" in which
	for k, fn in ITEMS.items():
		if a or "items" in which or k in which:
			fn()
	for lid in ["reef", "wreck", "gulls", "garden", "drowned", "heron", "cove", "kites", "stormhead", "town", "stair", "winter", "theatre", "mangrove", "bones", "abbey", "moonwell", "pear", "yard"]:
		if a or "levels" in which or lid in which:
			level(lid, "fast" in which)
