"""The set pieces of chapter 4: the houses, the bell tower, the plinth and the well of the Drowned Town, and the crystals and the marker stones of the
Keepers' Stair. Built round their own origin, front = -y, like the rest."""
from kit import *
import kit
from critter import V, slab, bez, barn, barn_patch, Dome, leaf, weed, coral_fan, chain, rot_to, tilt
from towers import around, beam, bolt, star
from north import cluster, crystal
from north2 import CLEAR, course

kit.PAL.update({
	"plaster_old": ((0.520, 0.500, 0.420), 0.94, 0.0, None, 0, 0.35),
	"plaster_blue": ((0.300, 0.430, 0.450), 0.94, 0.0, None, 0, 0.35),
	"slate_drowned": ((0.180, 0.255, 0.290), 0.80, 0.0, None, 0, 0.45),
	"door_red":   ((0.420, 0.130, 0.090), 0.85, 0.0, None, 0, 0.15),
	"coral_rose": ((0.900, 0.420, 0.440), 0.70, 0.0, None, 0, 0.0),
	"coral_gold": ((0.960, 0.700, 0.260), 0.70, 0.0, None, 0, 0.0),
})
R3 = ("ruin", "ruin_pale", "ruin_dark")


def quoin(p, x, y, z, h, w=0.42):
	"""corner stones, long and short"""
	k = 0
	while h > 0.05:
		d = min(0.36, h)
		a, b = (w, w * 0.62) if k % 2 else (w * 0.62, w)
		box(p, "ruin_pale" if k % 3 else "ruin", (a, b, d * 0.94), (x, y, z + d / 2), (0, 0, rnd(-1.5, 1.5)), bevel=0.035)
		z += d
		h -= d
		k += 1


def pc_town_house(pc):
	"""a stone cottage with its door standing open and half its slates gone. What lives in it now has coral on the window sill"""
	p = pc.name
	q = getattr(pc, "sign", False)
	W, D_, H = rnd(3.9, 4.3), rnd(3.1, 3.4), rnd(2.3, 2.6)
	g = min(pc.ground(x, y) for x in (-W / 2, W / 2) for y in (-D_ / 2, D_ / 2)) - 0.25
	wall = "plaster_old" if rnd(0, 1) < 0.6 else "plaster_blue"
	hw, hd = W / 2, D_ / 2
	# footing, walls in courses showing where the plaster has come away
	for (x0, x1, y, along) in ((-hw, hw, -hd, 1), (-hw, hw, hd, 1)):
		course(p, x0 - 0.08, x1 + 0.08, y, g, 0.30 - g if g < 0 else 0.30, 0.42, R3, blen=0.6)
	for sx in (-1, 1):
		box(p, "ruin", (0.42, D_, 0.32 - g), (sx * hw, 0, (0.30 + g) / 2), bevel=0.04)
		box(p, wall, (0.30, D_ - 0.1, H - 0.25), (sx * hw, 0, 0.28 + (H - 0.25) / 2), bevel=0.02, tint=rnd(0.9, 1.08))
		for sy in (-1, 1):
			quoin(p, sx * hw, sy * hd, 0.28, H - 0.10)
	box(p, wall, (W - 0.1, 0.30, H - 0.25), (0, hd, 0.28 + (H - 0.25) / 2), bevel=0.02)
	# the front, with a door and two windows in it
	dx = -W * 0.10
	for x0, x1, z0, z1 in ((-hw, -hw + 0.55, 0.28, H), (-hw + 0.55, dx - 0.42, 0.28, 0.95), (-hw + 0.55, dx - 0.42, 1.75, H), (dx - 0.62, dx - 0.42, 0.95, 1.75), (dx + 0.42, dx + 0.75, 0.28, H), (dx - 0.42, dx + 0.42, 1.95, H),
			(dx + 0.75, hw - 0.40, 0.28, 0.95), (dx + 0.75, hw - 0.40, 1.75, H), (hw - 0.40, hw, 0.28, H)):
		if x1 - x0 > 0.05:
			box(p, wall, (x1 - x0 + 0.01, 0.30, z1 - z0 + 0.01), ((x0 + x1) / 2, -hd, (z0 + z1) / 2), bevel=0.0, tint=1.0)
	box(p, "black", (W - 0.5, D_ - 0.5, 0.04), (0, 0, 0.30), bevel=0.0)
	box(p, "black", (W - 0.45, 0.04, H - 0.4), (0, hd - 0.18, 0.28 + (H - 0.4) / 2), bevel=0.0)
	for sg in (-1, 1):
		box(p, "ruin_pale", (0.17, 0.42, 1.72), (dx + sg * 0.47, -hd - 0.02, 1.12), (0, 0, rnd(-1, 1)), bevel=0.03)
	box(p, "ruin_pale", (1.30, 0.46, 0.24), (dx, -hd - 0.02, 2.06), (0, rnd(-1.5, 1.5), 0), bevel=0.035)
	box(p, "ruin", (1.20, 0.62, 0.20), (dx, -hd - 0.24, 0.24), bevel=0.035)
	# the door, open
	a = math.radians(-rnd(58, 82))
	for k in range(5):
		x = 0.08 + 0.165 * k
		box(p, "door_red" if q else ("wood_dark" if k % 2 else "timber"), (0.155, 0.05, rnd(1.50, 1.60)), V(dx - 0.40 + math.cos(a) * x, -hd - 0.05 + math.sin(a) * x, 1.10), (0, 0, math.degrees(a)), bevel=0.008)
	for wx in ((-hw + 0.55 + dx - 0.62) / 2, (dx + 0.75 + hw - 0.40) / 2):
		wd = 0.70 if wx < dx else hw - 0.40 - dx - 0.75
		wd = min(wd, 0.95)
		box(p, "ruin_pale", (wd + 0.30, 0.46, 0.13), (wx, -hd - 0.06, 0.92), bevel=0.03)
		box(p, "ruin_pale", (wd + 0.26, 0.40, 0.16), (wx, -hd - 0.03, 1.82), (0, rnd(-1, 1), 0), bevel=0.03)
		for k in range(1, 3):
			tube(p, "timber", [(wx - wd / 2 + wd * k / 3, -hd, 0.96), (wx - wd / 2 + wd * k / 3, -hd, 1.76)], 0.028, n=4)
		tube(p, "timber", [(wx - wd / 2, -hd, 1.36), (wx + wd / 2, -hd, 1.36)], 0.028, n=4)
		for sg in (-1, 1):
			if rnd(0, 1) < 0.75:
				box(p, "plank_teal", (0.34, 0.05, 0.80), (wx + sg * (wd / 2 + 0.20), -hd - 0.20, 1.35 - (0.08 if rnd(0, 1) < 0.3 else 0)), (0, sg * rnd(0, 9), sg * rnd(-6, 10)), bevel=0.012)
		coral_fan(p, (wx + rnd(-0.2, 0.2), -hd - 0.24, 0.98), (0, -0.4, 1), rnd(0.26, 0.40), R.choice(["coral_rose", "coral_gold", "coral"]), 5)
	# gables and roof
	rz, ov = H + W * 0.30, 0.26
	for sy in (-1, 1):
		bm = bmesh.new()
		vs = [bm.verts.new(V(x, sy * hd + dy, z)) for dy in (-0.14, 0.14) for x, z in ((-hw, H), (hw, H), (0, rz - 0.06))]
		for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
			bm.faces.new([vs[i] for i in f])
		bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
		kit._put(p, bm, wall, (0, 0, 0), (0, 0, 0), rnd(0.9, 1.05), False)
	beam(p, (0, -hd - 0.12, rz), (0, hd + 0.12, rz), 0.14, 0.15, "timber_dark")
	bad = R.choice([-1, 1])
	for sx in (-1, 1):
		up = V(sx * (rz - H), 0, hw).normalized()
		for k in range(6):
			y = -hd + 0.12 + (D_ - 0.24) * k / 5
			beam(p, (sx * (hw + ov), y, H - (rz - H) * ov / hw), (0, y, rz - 0.03), 0.09, 0.10, "timber_dark", up=up)
		rows, n = 7, 9
		for r_ in range(rows):
			f0, f1 = r_ / rows, (r_ + 1.35) / rows
			for k in range(n):
				y = -hd - 0.14 + (D_ + 0.28) * (k + 0.5 + 0.5 * (r_ % 2)) / n
				if y > hd + 0.18:
					continue
				hole = (V(f0 * 3.0, (y + hd) / D_ * 3.0, 0) - V(1.7, 1.2 + bad * 0.5, 0)).length < (1.15 if sx == bad else 0.52)
				if hole or rnd(0, 1) < 0.06:
					continue
				A = V(sx * (hw + ov) * (1 - f0), y, H - (rz - H) * ov / hw + (rz - H + (rz - H) * ov / hw) * f0) + up * 0.07
				B = V(sx * (hw + ov) * (1 - min(1, f1)), y, H - (rz - H) * ov / hw + (rz - H + (rz - H) * ov / hw) * min(1, f1)) + up * 0.05
				slab(p, "slate_drowned", [A, B], up + V(0, rnd(-0.04, 0.04), 0), (D_ + 0.28) / n * 0.94, 0.045, 0.012, rnd(0.74, 1.24))
	for k in range(7):
		y = -hd - 0.1 + (D_ + 0.2) * k / 6
		if k not in (2, 3):
			box(p, "ruin_dark", (0.30, 0.50, 0.12), (0, y, rz + 0.10), (0, 0, rnd(-4, 4)), bevel=0.03)
	# a chimney with weed for smoke
	cx, cy = hw * 0.62, hd * 0.55
	for k in range(5):
		box(p, R3[k % 3], (0.56, 0.52, 0.30), (cx, cy, H + 0.15 + k * 0.30), (0, 0, rnd(-3, 3)), bevel=0.035)
	box(p, "ruin_pale", (0.72, 0.68, 0.13), (cx, cy, H + 1.68), bevel=0.03)
	for k in range(5):
		a0 = V(cx + rnd(-0.15, 0.15), cy + rnd(-0.12, 0.12), H + 1.70)
		leaf(p, "kelp_deep" if k % 2 else "kelp", [a0 + V(0.10 * math.sin(t * 4 + k), 0.06 * math.cos(t * 3 + k), 1.3 * t * rnd(0.98, 1.02)) for t in [i / 7 for i in range(8)]], 0.14, (1, 0.2, 0), 0.8, rnd(0.8, 1.3))
	if q:
		# the shop: a board with a spanner on it, still hanging straight
		beam(p, (dx + 0.62, -hd - 0.10, 2.34), (dx + 0.62, -hd - 0.98, 2.34), 0.07, 0.08, "timber")
		for y in (-hd - 0.34, -hd - 0.86):
			chain(p, [V(dx + 0.62, y, 2.30), V(dx + 0.62, y, 2.16)], 0.026, 0.008, "bronze")
		box(p, "wood_dark", (0.06, 0.66, 0.44), (dx + 0.62, -hd - 0.60, 1.92), bevel=0.012)
		for sx in (-1, 1):
			tube(p, "brass", [(dx + 0.62 + sx * 0.045, -hd - 0.40, 1.80), (dx + 0.62 + sx * 0.045, -hd - 0.74, 2.02)], 0.024, n=6)
			torus(p, "brass", 0.058, 0.022, (dx + 0.62 + sx * 0.045, -hd - 0.78, 2.045), rot=(0, 90, 0), seg=12, segr=5, arc=0.78)
	for k in range(4):
		x = rnd(-hw, hw)
		weed(p, (x, -hd - ov - 0.05 if False else -hd - 0.16, H + 0.02), rnd(0.5, 0.9), 3, (0, -0.1, 0), 0.13)
	barn_patch(p, Dome((hw * 0.7, -hd - 0.05, 0.6), (0.5, 0.12, 0.5)), (0.2, -1, 0), 9, 0.075, 0.5)
	barn_patch(p, Dome((-hw - 0.02, 0.3, 0.8), (0.12, 0.7, 0.6)), (-1, 0, 0), 9, 0.075, 0.5)


def pc_town_tower(pc):
	"""the bell tower: square, twice as tall as anything near it, and open at the top where the great bell hangs"""
	p = pc.name
	g = -0.5
	S_ = 3.3
	h = 0
	for j in range(15):
		z = g + j * 0.46
		s = S_ - 0.018 * j
		for sy in (-1, 1):
			if sy < 0 and 1 <= j <= 5:
				# the doorway side leaves room for the door
				for sg in (-1, 1):
					course(p, min(sg * 0.62, sg * s / 2), max(sg * 0.62, sg * s / 2), sy * s / 2, z, 0.46, 0.44, R3, blen=0.66)
			elif not (sy < 0 and j in (9, 10)):
				course(p, -s / 2, s / 2, sy * s / 2, z, 0.46, 0.44, R3, blen=0.74)
			else:
				for sg in (-1, 1):
					course(p, min(sg * 0.24, sg * s / 2), max(sg * 0.24, sg * s / 2), sy * s / 2, z, 0.46, 0.44, R3, blen=0.66)
		for sx in (-1, 1):
			y = -s / 2 + 0.22
			while y < s / 2 - 0.3:
				L = min(rnd(0.6, 0.95), s / 2 - 0.22 - y)
				box(p, R3[0] if rnd(0, 1) < 0.6 else R3[1 + int(rnd(0, 1.99))], (0.44, L - 0.03, 0.43), (sx * s / 2, y + L / 2, z + 0.23), (0, 0, rnd(-0.8, 0.8)), bevel=0.05, tint=rnd(0.84, 1.14))
				y += L
	z1 = g + 15 * 0.46
	box(p, "black", (S_ - 0.5, S_ - 0.5, 0.05), (0, 0, z1 - 0.1), bevel=0.0)
	# string course and the open belfry: four piers, arches between them
	for k, (w, d) in enumerate(((S_ + 0.35, 0.20), (S_ + 0.10, 0.16))):
		for sy in (-1, 1):
			course(p, -w / 2, w / 2, sy * (w / 2 - 0.25), z1 + k * 0.18, d, 0.5, R3, blen=0.8)
		for sx in (-1, 1):
			box(p, "ruin_pale", (0.5, w - 0.9, d - 0.02), (sx * (w / 2 - 0.25), 0, z1 + k * 0.18 + d / 2), bevel=0.04)
	z2 = z1 + 0.34
	bh = 2.05
	for sx in (-1, 1):
		for sy in (-1, 1):
			for j in range(5):
				box(p, R3[j % 3], (0.62, 0.62, 0.39), (sx * (S_ / 2 - 0.30), sy * (S_ / 2 - 0.30), z2 + 0.2 + j * 0.40), (0, 0, rnd(-2, 2)), bevel=0.045)
	for sy in (-1, 1):
		for k in range(7):
			a = math.pi * (k + 0.5) / 7
			r = S_ / 2 - 0.46
			box(p, "ruin_pale" if k == 3 else R3[k % 2], (0.36, 0.52, 0.50), (math.cos(a) * r, sy * (S_ / 2 - 0.30), z2 + 1.50 + math.sin(a) * 0.72), (0, 90 - math.degrees(a), 0), bevel=0.035)
	z3 = z2 + bh + 0.42
	for sy in (-1, 1):
		course(p, -S_ / 2, S_ / 2, sy * (S_ / 2 - 0.30), z3 - 0.16, 0.34, 0.62, R3, blen=0.8)
	for sx in (-1, 1):
		box(p, "ruin", (0.62, S_ - 1.2, 0.32), (sx * (S_ / 2 - 0.30), 0, z3), bevel=0.045)
	# half a spire
	for k in range(4):
		a = math.radians(45 + 90 * k)
		e = V(math.cos(a), math.sin(a), 0) * (S_ * 0.66)
		beam(p, e + V(0, 0, z3 + 0.10), V(0, 0, z3 + 2.5), 0.14, 0.14, "timber_dark", up=(0, 0, 1))
	for k in range(4):
		a0, a1 = math.radians(-135 + 90 * k), math.radians(-45 + 90 * k)
		rows = 7
		n_ = V(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0.62).normalized()
		for r_ in range(rows - (4 if k == 0 else (1 if k == 3 else 0))):
			f = r_ / rows
			A0, A1 = V(math.cos(a0), math.sin(a0), 0) * S_ * 0.70 * (1 - f), V(math.cos(a1), math.sin(a1), 0) * S_ * 0.70 * (1 - f)
			m = max(1, int(7 * (1 - f)))
			for i in range(m):
				c = A0.lerp(A1, (i + 0.5) / m)
				if rnd(0, 1) < 0.12 or (k == 3 and r_ in (2, 3) and i in (1, 2)):
					continue
				z = z3 + 0.16 + 2.35 * f
				slab(p, "slate_drowned", [c + V(0, 0, z), c * ((1 - f - 1.3 / rows) / (1 - f)) + V(0, 0, z + 2.35 * 1.3 / rows)], n_, (A1 - A0).length / m * 0.95, 0.05, 0.015, rnd(0.76, 1.22))
	# the bell
	beam(p, (-S_ / 2 + 0.4, 0, z2 + 1.95), (S_ / 2 - 0.4, 0, z2 + 1.95), 0.20, 0.22, "timber", straps=(0.3, 0.7))
	lathe(p, "bronze", [(0.0, 0.0), (0.16, -0.01), (0.34, -0.10), (0.42, -0.30), (0.47, -0.70), (0.58, -1.02), (0.74, -1.20), (0.76, -1.28), (0.66, -1.26), (0.0, -0.8)], (0, 0, z2 + 1.86), n=26)
	for z_, r in ((-0.36, 0.445), (-1.08, 0.64)):
		torus(p, "shell_teal", r, 0.024, (0, 0, z2 + 1.86 + z_), seg=28, segr=5)
	# doorway stones
	for sg in (-1, 1):
		box(p, "ruin_pale", (0.24, 0.56, 1.95), (sg * 0.66, -S_ / 2 - 0.03, 0.95), bevel=0.04)
	for k in range(7):
		a = math.pi * (k + 0.5) / 7
		box(p, "ruin_pale" if k == 3 else "ruin", (0.30, 0.58, 0.34), (math.cos(a) * 0.70, -S_ / 2 - 0.03, 1.90 + math.sin(a) * 0.62), (0, 90 - math.degrees(a), 0), bevel=0.03)
	box(p, "ruin", (1.7, 0.8, 0.22), (0, -S_ / 2 - 0.42, 0.02), bevel=0.04)
	for k in range(9):
		x, y = R.choice([(-S_ / 2 - 0.12, rnd(-1.4, 1.4)), (S_ / 2 + 0.12, rnd(-1.4, 1.4)), (rnd(-1.4, 1.4), -S_ / 2 - 0.16)])
		weed(p, (x, y, rnd(2.0, z1)), rnd(0.7, 1.3), 4, (x * 0.05, y * 0.05 - 0.05, 0), 0.16)
	for d_, z_ in (((1, 0, 0), 1.2), ((-1, 0, 0), 2.6), ((0.4, -1, 0), 4.0)):
		barn_patch(p, Dome((V(d_).x * S_ / 2 * 0.95, V(d_).y * S_ / 2 * 0.95, z_), (0.5, 0.5, 0.7)), d_, 10, 0.085, 0.4)
	for q, m in ((V(-S_ / 2 - 0.05, -1.0, 0.4), "coral_rose"), (V(1.2, -S_ / 2 - 0.2, 0.3), "coral_gold"), (V(S_ / 2 + 0.1, 0.6, 0.4), "coral")):
		coral_fan(p, q, (q.x * 0.3, q.y * 0.3, 1), 0.75, m, 7)


def pc_plinth(pc):
	"""three round steps and a drum with names cut all the way round it"""
	p = pc.name
	for k, (r, z, h_) in enumerate(((2.05, -0.4, 0.62), (1.66, 0.20, 0.26), (1.36, 0.44, 0.24))):
		stone_ring(p, r, z, z + h_, "ruin", row=h_, blen=0.62, depth=0.44, bevel=0.045, jitter=0.02, mortar=False)
		cyl(p, "ruin_dark", r - 0.38, h_ - 0.03, (0, 0, z), n=24, smooth=False)
	cyl(p, "ruin_pale", 1.02, 0.86, (0, 0, 0.66), n=20, smooth=False, bevel=0.03)
	lathe(p, "ruin", [(1.02, 0.0), (1.12, 0.03), (1.13, 0.10), (1.02, 0.14)], (0, 0, 0.66), n=20, smooth=False)
	lathe(p, "ruin", [(1.02, 0.0), (1.14, 0.05), (1.15, 0.13), (0.0, 0.14)], (0, 0, 1.44), n=20, smooth=False)
	for j in range(4):
		for k in range(38):
			a = k * 6.283 / 38 + 0.02 * (j % 2)
			if (k * 7 + j * 3) % 9 == 0:
				continue
			box(p, "ruin_dark", (rnd(0.06, 0.13), 0.012, 0.035), around(1.022, a, 0.90 + j * 0.115), (0, 0, math.degrees(a) + 90), bevel=0.0)
	for a in (0.6, 2.4, 4.0, 5.6):
		coral_fan(p, around(1.75, a, 0.28), around(0.4, a, 1), rnd(0.35, 0.55), R.choice(["coral_rose", "coral_gold", "coral"]), 6)
	barn_patch(p, Dome((0, 0, 0.3), (2.1, 2.1, 0.5)), (0.7, -0.7, 0.1), 10, 0.08, 0.5)


def pc_well(pc):
	"""a well, which is a funny thing to have now"""
	p = pc.name
	stone_ring(p, 0.98, -0.4, 0.78, "ruin", row=0.30, blen=0.46, depth=0.30, bevel=0.04, jitter=0.02)
	stone_ring(p, 1.04, 0.78, 0.94, "ruin_pale", row=0.16, blen=0.50, depth=0.36, bevel=0.035, mortar=False)
	cyl(p, "black", 0.70, 0.02, (0, 0, 0.70), n=20, smooth=False)
	for sx in (-1, 1):
		beam(p, (sx * 0.86, 0, 0.85), (sx * 0.86, 0, 2.35), 0.14, 0.14, "timber", up=(0, 1, 0), straps=(0.1, 0.9))
	beam(p, (-1.05, 0, 2.36), (1.05, 0, 2.36), 0.13, 0.13, "timber")
	cyl(p, "wood", 0.10, 1.5, (-0.75, 0, 1.75), rot=(0, 90, 0), n=10)
	for k in range(8):
		torus(p, "rope", 0.12, 0.026, (-0.22 + 0.055 * k, 0, 1.75), rot=(0, 90, 0), seg=12, segr=4)
	tube(p, "rope", [(0.05, -0.12, 1.75), (0.05, -0.13, 1.15)], 0.022, n=5)
	lathe(p, "wood_dark", [(0.0, 0.0), (0.15, 0.0), (0.19, 0.28), (0.16, 0.28), (0.0, 0.06)], (0.05, -0.13, 0.86), n=12, smooth=False)
	for sy in (-1, 1):
		for k in range(6):
			if sy > 0 and k in (1, 2):
				continue
			x = -0.98 + 0.39 * k
			slab(p, "slate_drowned", [V(x, sy * 0.86, 2.20), V(x, sy * 0.02, 2.74)], (0, sy * 0.6, 1), 0.37, 0.05, 0.03, rnd(0.76, 1.2))
	coral_fan(p, (0.9, -0.62, 0.5), (0.5, -0.6, 1), 0.45, "coral_rose", 6)
	weed(p, (-1.0, -0.3, 0.92), 0.5, 4, (-0.1, -0.1, 0), 0.12)


def pc_crystals(pc):
	p = pc.name
	cluster(p, (0, 0, -0.2), (0.05, -0.05, 1), 2.5, 7, 0.6, CLEAR, 0.155)
	cluster(p, (0.85, 0.15, -0.15), (0.4, 0.1, 1), 1.4, 5, 0.65, CLEAR, 0.165)
	cluster(p, (-0.80, -0.15, -0.15), (-0.4, -0.1, 1), 1.2, 5, 0.65, CLEAR, 0.165)
	for k in range(8):
		a = k * 0.785 + rnd(-0.2, 0.2)
		r = rnd(1.1, 1.6)
		x, y = math.cos(a) * r, math.sin(a) * r * 0.8
		box(p, "ruin_dark", (rnd(0.2, 0.42), rnd(0.2, 0.4), rnd(0.18, 0.32)), (x, y, pc.ground(x, y) + 0.05), (rnd(-15, 15), rnd(-15, 15), rnd(0, 90)), bevel=0.045)


def pc_obelisk(pc):
	"""a marker stone with the lamp and rays of the First Keepers on its face"""
	p = pc.name
	box(p, "ruin_dark", (1.25, 1.25, 0.34), (0, 0, 0.0), bevel=0.05)
	box(p, "ruin", (1.0, 1.0, 0.26), (0, 0, 0.28), bevel=0.045)
	z = 0.41
	for k in range(4):
		s0, s1 = 0.74 - 0.075 * k, 0.74 - 0.075 * (k + 1)
		lathe(p, R3[(k + 1) % 2], [(0.0, 0.0), (s0 * 0.707, 0.0), (s1 * 0.707 + 0.012, 0.70), (0.0, 0.70)], (0, 0, z), n=4, rot=(0, 0, 45), smooth=False)
		z += 0.71
	lathe(p, "ruin_pale", [(0.0, 0.0), (0.40, 0.0), (0.36, 0.10), (0.0, 0.46)], (0, 0, z), n=4, rot=(0, 0, 45), smooth=False)
	for k in range(7):
		a = math.radians(20 + 140 * k / 6)
		slab(p, "brass_old", [V(math.cos(a) * r_, -0.345, 1.48 + math.sin(a) * r_) for r_ in (0.10, 0.24)], (0, -1, 0.1), [0.035, 0.012], 0.02, 0.0)
	lathe(p, "brass_old", [(0.0, 0.03), (0.06, 0.025), (0.07, 0.0)], (0, -0.345, 1.46), n=12, rot=(84, 0, 0))
	for k in range(3):
		weed(p, (rnd(-0.3, 0.3), -0.40, rnd(0.4, 1.0)), 0.4, 3, (0, -0.05, 0), 0.09)
	sphere(p, "ruin_moss", 1.0, (0.2, 0.0, 0.42), scale=(0.42, 0.45, 0.07), seg=9, rings=5, bump=0.03)


TABLE = {"town_house": pc_town_house, "town_tower": pc_town_tower, "plinth": pc_plinth, "well": pc_well, "crystals": pc_crystals, "obelisk": pc_obelisk}


# ------------------------------------------------------------------ things found, and what brings her there
def diving_bell():
	"""Pell's bell: riveted copper, a bench inside, a lamp under the rim and forty fathoms of chain"""
	reset(700)
	part("root")
	p = "root"
	bell = [(0.0, 2.95), (0.34, 2.93), (0.72, 2.80), (1.00, 2.52), (1.16, 2.10), (1.24, 1.50), (1.32, 0.95), (1.46, 0.62), (1.50, 0.52), (1.44, 0.48), (1.30, 0.60)]
	lathe(p, "copper", bell, n=34)
	lathe(p, "black", [(1.30, 0.60), (1.10, 1.2), (0.9, 2.3), (0.0, 2.6)], n=20)
	for z_, r in ((0.60, 1.475), (1.05, 1.335), (1.95, 1.215), (2.56, 1.01)):
		torus(p, "brass", r, 0.050, (0, 0, z_), seg=36, segr=6)
		for k in range(22):
			sphere(p, "brass_old", 0.030, around(r + 0.045, k * 6.283 / 22, z_), seg=6, rings=4)
	for k in range(6):
		a = k * 1.0472 + 0.52
		slab(p, "copper_old", [around(r_ + 0.02, a, z_) for r_, z_ in ((1.34, 0.95), (1.25, 1.50), (1.17, 2.08), (1.01, 2.52), (0.72, 2.81))], [around(1, a, 0.1), around(1, a, 0.1), around(1, a, 0.3), around(1, a, 0.7), around(0.5, a, 1)], 0.13, 0.035, 0.0)
	for k, a in enumerate((-math.pi / 2, -math.pi / 2 + 1.05, -math.pi / 2 - 1.05, math.pi / 2)):
		d = around(1, a, 0.04).normalized()
		q = around(1.225, a, 1.52)
		rt = rot_to(d)
		lathe(p, "brass", [(0.24, -0.03), (0.31, -0.03), (0.32, 0.05), (0.26, 0.08), (0.24, 0.04)], q, n=22, rot=rt, smooth=False)
		sphere(p, "window", 1.0, q + d * 0.015, scale=(0.25, 0.25, 0.03), rot=rt, seg=18, rings=7)
		u = d.cross(V(0, 0, 1)).normalized()
		for m in (-0.09, 0.09):
			tube(p, "brass_old", [q + d * 0.07 + u * m - V(0, 0, 0.24), q + d * 0.07 + u * m + V(0, 0, 0.24)], 0.014, n=5)
	torus(p, "iron", 0.19, 0.055, (0, 0, 3.12), rot=(90, 0, 0), seg=20, segr=7)
	lathe(p, "iron", [(0.0, 0.10), (0.20, 0.10), (0.26, 0.0), (0.0, 0.0)], (0, 0, 2.93), n=14, smooth=False)
	chain(p, [V(0, 0, 3.24), V(0.05, 0.02, 5.2), V(0.02, 0.0, 7.4)], 0.115, 0.034, "iron")
	tube(p, "rubber", [V(0.42, 0.30, 2.84), V(0.50, 0.36, 3.6), V(0.30, 0.2, 5.0), V(0.40, 0.25, 7.4)], 0.052, n=8)
	for k in range(8):
		a = k * 0.785 + 0.39
		tube(p, "bronze", [around(1.42, a, 0.52), around(1.50, a, 0.30)], 0.030, n=6)
		box(p, "lead", (0.36, 0.20, 0.26), around(1.52, a, 0.20), (0, 0, math.degrees(a) + 90), bevel=0.03)
	from towers import foot_lantern
	for sx in (-1, 1):
		q = V(sx * 1.10, -1.18, 0.78)
		tube(p, "brass_old", [V(sx * 0.98, -1.02, 0.86), q + V(0, 0, 0.12)], 0.024, n=5)
		foot_lantern(p, q - V(0, 0, 0.16), 1.25)
	export("diving_bell", ao_dist=0.4)


def girl_helmet():
	"""Pell's spare, a size too big. It sits over the girl's hood; origin = her head's own pivot"""
	reset(701)
	part("root")
	p = "root"
	c = V(0, 0.0, 0.215)
	sphere(p, "copper", 1.0, c, scale=(0.330, 0.330, 0.335), seg=26, rings=16)
	lathe(p, "brass", [(0.225, -0.10), (0.335, -0.09), (0.350, -0.055), (0.290, -0.015), (0.250, 0.0)], (0, 0, 0), n=26, smooth=False)
	for k in range(8):
		sphere(p, "brass_old", 0.022, around(0.335, k * 0.785 + 0.39, -0.055), seg=6, rings=4)
	for yaw, r in ((0, 0.185), (82, 0.100), (-82, 0.100)):
		a = math.radians(-90 + yaw)
		d = V(math.cos(a), math.sin(a), 0.12 if yaw == 0 else 0.05).normalized()
		q = c + d * 0.285
		rt = rot_to(d)
		lathe(p, "brass", [(r * 0.90, -0.02), (r * 1.14, -0.02), (r * 1.16, 0.045), (r * 0.94, 0.062)], q, n=24, rot=rt, smooth=False)
		sphere(p, "window" if yaw == 0 else "lens", 1.0, q + d * 0.012, scale=(r * 0.92, r * 0.92, 0.040), rot=rt, seg=18, rings=8)
		if yaw == 0:
			# her face, close to the glass
			for sx in (-1, 1):
				sphere(p, "eye_dark", 1.0, q + d * 0.052 + V(sx * 0.055, 0, 0.012), scale=(0.018, 0.010, 0.026), seg=8, rings=6)
			tube(p, "eye_dark", [q + d * 0.050 + V(-0.038, 0, -0.050), q + d * 0.053 + V(0, 0, -0.064), q + d * 0.050 + V(0.038, 0, -0.050)], 0.007, n=4)
		else:
			u = d.cross(V(0, 0, 1)).normalized()
			for m in (-0.4, 0.4):
				tube(p, "brass_old", [q + d * 0.060 + u * m * r - V(0, 0, r * 0.85), q + d * 0.060 + u * m * r + V(0, 0, r * 0.85)], 0.010, n=4)
	torus(p, "brass", 0.050, 0.014, c + V(0, 0, 0.365), rot=(90, 0, 0), seg=14, segr=5)
	cyl(p, "brass_old", 0.045, 0.07, c + V(0.11, 0.26, 0.12), rot=(-62, 18, 0), n=10)
	tube(p, "rubber", [c + V(0.12, 0.30, 0.15), c + V(0.16, 0.52, 0.10), c + V(0.14, 0.66, -0.10), c + V(0.10, 0.58, -0.32)], 0.034, n=7)
	export("girl_helmet", ao_dist=0.15)


def crystal_lamp():
	"""a street lamp of the drowned town: a crystal in a stone cup, dark until somebody shows it a flame"""
	reset(702)
	part("root")
	p = "root"
	box(p, "ruin_dark", (0.62, 0.62, 0.22), (0, 0, 0.0), bevel=0.04)
	lathe(p, "ruin", [(0.0, 0.0), (0.24, 0.0), (0.25, 0.06), (0.17, 0.14), (0.125, 0.30), (0.11, 1.20), (0.13, 1.40), (0.20, 1.50), (0.0, 1.50)], (0, 0, 0.18), n=12, smooth=False)
	for z_ in (0.62, 1.12):
		torus(p, "brass_old", 0.135, 0.020, (0, 0, z_ + 0.1), seg=14, segr=5)
	for k in range(4):
		a = k * math.pi / 2 + 0.785
		slab(p, "brass_dull", bez(around(0.16, a, 1.62), around(0.36, a, 1.86), around(0.10, a, 2.46), 6), [around(1, a, 0.1)] * 5 + [around(0.6, a, 1)] * 2, [0.05, 0.055, 0.055, 0.05, 0.045, 0.035, 0.02], 0.022, 0.0)
	crystal(p, (0, 0, 1.66), (0, 0, 1), 0.72, 0.135, CLEAR, core=False, seed=0.4)
	for k in range(3):
		a = k * 2.09 + 0.3
		crystal(p, around(0.07, a, 1.66), around(0.55, a, 1), 0.34, 0.060, CLEAR, core=False)
	barn_patch(p, Dome((0, 0, 0.4), (0.20, 0.20, 0.4)), (0.7, -0.7, 0), 5, 0.05, 0.4)
	export("it_crystal_lamp", ao_dist=0.2)


def source():
	"""it stands in the sun all day and throws what it catches one way (front)"""
	reset(703)
	part("root")
	p = "root"
	stone_ring(p, 0.56, 0.0, 0.42, "ruin", row=0.21, blen=0.36, depth=0.24, bevel=0.03, jitter=0.012)
	cyl(p, "ruin_pale", 0.52, 0.10, (0, 0, 0.40), n=18, smooth=False, bevel=0.02)
	for k in range(4):
		a = k * math.pi / 2 + 0.785
		slab(p, "brass", bez(around(0.42, a, 0.48), around(0.62, a, 1.15), around(0.16, a, 1.98), 8), [around(1, a, 0.1)] * 7 + [around(0.5, a, 1)] * 2, [0.09, 0.09, 0.085, 0.08, 0.07, 0.06, 0.05, 0.04, 0.02], 0.035, 0.0)
	crystal(p, (0, 0, 1.40), (0, 0, 1), 0.78, 0.26, CLEAR, core=False, seed=0.2)
	crystal(p, (0, 0, 1.50), (0, 0, -1), 0.80, 0.26, CLEAR, core=False, seed=0.72)
	sphere(p, "sea_glass_core", 0.12, (0, 0, 1.45), seg=10, rings=7)
	lathe(p, "brass", [(0.10, 0.0), (0.17, 0.0), (0.18, 0.06), (0.11, 0.09)], (0, -0.24, 1.45), n=16, rot=(90, 0, 0), smooth=False)
	export("it_source", ao_dist=0.25)


def turntable():
	"""a crystal lens in a ring, on a table that turns. The light goes out of it the way the pointer points (front)"""
	reset(704)
	part("root")
	p = "root"
	lathe(p, "brass_old", [(0.0, 0.0), (0.50, 0.0), (0.52, 0.04), (0.50, 0.10), (0.0, 0.10)], (0, 0, 0.0), n=24, smooth=False)
	lathe(p, "ruin_pale", [(0.0, 0.0), (0.40, 0.0), (0.36, 0.14), (0.20, 0.34), (0.17, 0.72), (0.26, 0.84), (0.0, 0.86)], (0, 0, 0.10), n=16, smooth=False)
	for k in range(8):
		a = k * 0.785
		sphere(p, "brass", 0.028, around(0.455, a, 0.10), seg=7, rings=5)
	slab(p, "brass", [V(0, -0.36, 0.115), V(0, -0.52, 0.115), V(0, -0.74, 0.115)], (0, 0, 1), [0.16, 0.20, 0.015], 0.030, 0.0)
	# the ring and the lens
	torus(p, "brass", 0.40, 0.045, (0, 0, 1.45), rot=(90, 0, 0), seg=30, segr=7)
	for sx in (-1, 1):
		beam(p, (sx * 0.14, 0, 0.92), (sx * 0.33, 0, 1.20), 0.07, 0.07, "brass_old", up=(0, 1, 0))
		tube(p, "wood", [(sx * 0.44, 0, 1.45), (sx * 0.68, 0, 1.45)], 0.030, n=7)
		sphere(p, "brass", 0.044, (sx * 0.70, 0, 1.45), seg=8, rings=6)
	lathe(p, "sea_glass_mid", [(0.0, 0.15), (0.13, 0.135), (0.26, 0.095), (0.37, 0.02), (0.37, -0.02), (0.26, -0.095), (0.13, -0.135), (0.0, -0.15)], (0, 0, 1.45), n=12, rot=(90, 0, 0), smooth=False)
	for r in (0.14, 0.26):
		for sy in (-1, 1):
			torus(p, "sea_glass_hi", r, 0.012, (0, sy * (0.140 if r < 0.2 else 0.098), 1.45), rot=(90, 0, 0), seg=24, segr=4)
	cone(p, "brass", 0.055, 0.16, (0, 0, 1.87), n=8)
	export("it_turntable", ao_dist=0.2)


def receiver():
	"""a crystal that has been dark a long time, in a stone hand"""
	reset(705)
	part("root")
	p = "root"
	box(p, "ruin_dark", (1.10, 1.10, 0.24), (0, 0, 0.0), bevel=0.045)
	lathe(p, "ruin", [(0.0, 0.0), (0.40, 0.0), (0.42, 0.08), (0.30, 0.20), (0.22, 0.42), (0.26, 0.66), (0.40, 0.80), (0.0, 0.80)], (0, 0, 0.18), n=14, smooth=False)
	for k in range(6):
		a = k * 1.0472 + 0.2
		slab(p, "ruin_pale", bez(around(0.30, a, 0.92), around(0.56, a, 1.12), around(0.46, a, 1.52), 5), [around(1, a, 0.2)] * 6, [0.20, 0.20, 0.18, 0.15, 0.10, 0.03], 0.07, 0.0)
	crystal(p, (0, 0, 0.92), (0, 0, 1), 1.02, 0.20, CLEAR, core=False, seed=0.5)
	for k in range(5):
		a = k * 1.2566
		crystal(p, around(0.12, a, 0.94), around(0.60, a, 1), 0.52, 0.085, CLEAR, core=False)
	export("it_receiver", ao_dist=0.25)


def bell_door():
	"""the door of the bell tower, with four small crystals set in it"""
	reset(706)
	part("root")
	part("door", "root", (-0.50, 0, 0.9))
	p = "door"
	for k in range(6):
		x = -0.42 + 0.168 * k
		h_ = 1.86 + 0.34 * math.sqrt(max(0, 1 - (x / 0.52) ** 2))
		box(p, "wood_teal" if "wood_teal" in kit.PAL else "plank_teal", (0.158, 0.09, h_), (x, 0, 0.12 + h_ / 2), bevel=0.012, tint=rnd(0.85, 1.12))
	for z_ in (0.55, 1.65):
		slab(p, "brass_dull", [V(-0.48, -0.050, z_), V(0.1, -0.050, z_ + 0.01), V(0.46, -0.050, z_)], (0, -1, 0), [0.12, 0.10, 0.03], 0.03, 0.0)
	torus(p, "brass", 0.085, 0.020, (0.32, -0.085, 1.05), rot=(80, 0, 0), seg=16, segr=6)
	for k, (x, z_) in enumerate(((-0.18, 1.30), (0.18, 1.30), (-0.18, 0.92), (0.18, 0.92))):
		torus(p, "brass_old", 0.085, 0.020, (x, -0.055, z_), rot=(90, 0, 0), seg=16, segr=5)
		sphere(p, "sea_glass_mid", 1.0, (x, -0.055, z_), scale=(0.075, 0.035, 0.075), seg=8, rings=5, smooth=False)
	build_objects()
	anims({"open": (30, {"door": lambda ph: (None, (0, 0, -96 * (1 - (1 - min(1, ph * 1.2)) ** 2)), None)}), "idle": (10, {"door": lambda ph: (None, None, None)})})
	export("it_bell_door", ao_dist=0.2)


ITEMS = {"diving_bell": diving_bell, "girl_helmet": girl_helmet, "it_crystal_lamp": crystal_lamp, "it_source": source, "it_turntable": turntable, "it_receiver": receiver, "it_bell_door": bell_door}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ITEMS.items():
		if "all" in which or k in which:
			fn()
