"""Landmarks of chapter 3's two islands: Kite Cliffs, where the wind never stops, and Stormhead, where a lighthouse used to be.
Built like those in pieces.py: round their own origin, front = -y, standing on pc.ground."""
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, barn, barn_patch, chain, Dome, weed
from towers import beam, bolt, lashing, around, arch_window
from buildings import ashlar, block_wall, door_arch, barrel_on, crate_on, coil
from pieces import rubble_blocks

kit.PAL.update({
	"sail":       ((0.84, 0.80, 0.70), 0.95, 0.0, None, 0, 0.0),
	"sail_kite":  ((0.780, 0.360, 0.120), 0.92, 0.0, None, 0, 0.0),
	"sail_teal":  ((0.110, 0.360, 0.350), 0.92, 0.0, None, 0, 0.0),
	"sail_gold":  ((0.820, 0.590, 0.170), 0.92, 0.0, None, 0, 0.0),
	"leaf_gold":  ((0.900, 0.600, 0.070), 0.80, 0.0, None, 0, 0.0),
	"charred":    ((0.10, 0.09, 0.08), 0.95, 0.0, None, 0, 0.0),
})
CLOTHS = ["sail_kite", "sail", "sail_teal", "sail_gold"]


def both(p, mat, a, b, c, d=None, tint=1.0):
	"""a flat bit of cloth seen from both sides"""
	q = [V(x) for x in ((a, b, c) if d is None else (a, b, c, d))]
	for order in (q, list(reversed(q))):
		bm = bmesh.new()
		bm.faces.new([bm.verts.new(x) for x in order])
		bm.normal_update()
		kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, False)


def bunting(p, a, b, n, drop=0.5, size=0.30):
	"""pennants on a slack line"""
	a, b = V(a), V(b)
	at = lambda t: a.lerp(b, t) - V(0, 0, drop * 4 * t * (1 - t))
	tube(p, "rope", [at(i / 14) for i in range(15)], 0.012, n=4)
	for k in range(n):
		t = (k + 0.5) / n
		q, r = at(t - 0.32 / n), at(t + 0.32 / n)
		both(p, CLOTHS[k % 4], q, r, (q + r) / 2 + V(0.10, -0.12, -size * rnd(0.85, 1.2)), tint=rnd(0.85, 1.1))


def pc_mill(pc):
	"""the old wind pump on the bluff: a round stone foot, a timber cap that used to turn with the wind. The sails are a model of their own (mill_sails)"""
	p = pc.name
	g = pc.ground(0, 0)
	r = lambda z: 1.75 - 0.52 * (z - g) / 4.6
	ashlar(p, 2.02, 1.94, g - 1.0, g + 0.34, [("stone", 2), ("stone_dark", 1)], row=0.34, blen=0.66, bev=0.045, jit=0.04)
	z = g + 0.34
	for h, mats in ((2.0, [("stone_pale", 3), ("stone", 2)]), (0.62, [("tile_teal", 4), ("stone", 0.6)]), (1.35, [("stone_pale", 3), ("stone", 2)])):
		ashlar(p, r(z), r(z + h), z, z + h, mats, row=0.31, blen=0.54, bev=0.030, jit=0.025)
		z += h
	door_arch(p, (0, -1.94, g + 0.02), 0.95, 1.85, wood="timber", trim="stone_pale")
	for a, zz in ((0.15, 1.5), (math.pi - 0.2, 2.2), (-math.pi / 2 + 0.55, 2.7)):
		n0 = len(P(p).chunks)
		arch_window(p, around(r(g + zz) + 0.02, a, g + zz), 0.32, 0.56, rot=a + math.pi / 2)
		bm, _, _ = P(p).chunks[n0]
		P(p).chunks[n0] = (bm, "dark_glass", 1.0)
	# the cap: a boat-shaped roof of boards, leaning into the wind, with a brass vane behind
	lathe(p, "timber_dark", [(1.10, z - 0.04), (1.42, z), (1.42, z + 0.12), (1.0, z + 0.14)], n=18, smooth=False)
	n = 12
	for k in range(n):
		a0, a1 = k / n * math.pi, (k + 1) / n * math.pi
		am = (a0 + a1) / 2
		c = V(math.cos(am) * 1.22, 0, z + 0.16 + math.sin(am) * 1.02)
		slab(p, "timber" if k % 2 else "wood_teal", [c + V(0, -1.45, -0.05), c + V(0, 0, 0.04), c + V(0, 1.25, -0.06)], (math.cos(am), 0, math.sin(am)), 0.36, 0.07, 0.03, rnd(0.8, 1.1))
	for y in (-1.38, 1.18):
		poly_prism(p, "timber_dark", [(math.cos(a) * 1.16, math.sin(a) * 0.96) for a in [k / 10 * math.pi for k in range(11)]], 0.10, (0, y, z + 0.16), (90, 0, 0))
	cyl(p, "iron", 0.13, 0.9, (0, -1.30, z + 0.62), rot=(90, 0, 0), n=10)
	tube(p, "brass_old", [(0, 1.1, z + 0.9), (0, 1.9, z + 1.1)], 0.035, n=6)
	slab(p, "sail_kite", [(0, 1.75, z + 1.05), (0, 2.15, z + 1.15), (0, 2.6, z + 1.35)], (1, 0, 0), [0.25, 0.60, 0.80], 0.02, 0)
	coil(p, (1.9, -1.3, pc.ground(1.9, -1.3)), 0.26, 3, 0.045)
	barrel_on(p, (-2.1, -1.1, pc.ground(-2.1, -1.1)), 0.85)
	crate_on(p, V(-2.35, -0.25, pc.ground(-2.35, -0.25)), 0.5, 14)
	bunting(p, (1.0, -1.1, z + 0.1), (4.6, -2.4, pc.ground(4.6, -2.4) + 2.1), 8, 0.35)
	cyl(p, "timber", 0.07, 2.7, (4.6, -2.4, pc.ground(4.6, -2.4) - 0.5), n=8)


def pc_kite_shed(pc):
	"""where somebody once built kites big enough to ride: an open-fronted shed, a bench, rolls of cloth, a rack of spars"""
	p = pc.name
	W, D = 2.4, 1.25
	g = pc.ground(0, 0)
	zt = g + 2.35
	for x in (-W, 0.0, W):
		for y, h in ((-D, 0.25), (D, -0.35)):
			gg = pc.ground(x, y)
			beam(p, (x, y, gg - 0.5), (x, y, zt + h), 0.16, 0.16, "timber")
	for y, h in ((-D, 0.25), (D, -0.35)):
		beam(p, (-W - 0.2, y, zt + h), (W + 0.2, y, zt + h), 0.16, 0.16, "timber_dark", straps=(0.1, 0.9))
	n = 13
	for k in range(n):
		x = -W - 0.25 + (2 * W + 0.5) * (k + 0.5) / n
		slab(p, "wood_teal" if k % 3 else "timber", [V(x, -D - 0.38, zt + 0.42), V(x, 0, zt + 0.08), V(x, D + 0.30, zt - 0.36)], (0, 0.25, 1), 0.41, 0.055, 0.03, rnd(0.75, 1.1))
	for k in range(9):
		x = -W + 0.12 + (2 * W - 0.24) * (k + 0.5) / 9
		slab(p, "timber", [V(x, D + 0.02, g - 0.4), V(x, D + 0.02, zt - 0.36)], (0, -1, 0), 0.50, 0.05, 0.03, rnd(0.7, 1.05))
	# inside: bench, cloth, spars, a finished kite on the wall
	slab(p, "wood", [V(-1.9, 0.62, g + 0.82), V(1.2, 0.62, g + 0.82)], (0, 0, 1), 0.62, 0.07, 0.02)
	for x in (-1.75, 1.05):
		beam(p, (x, 0.62, pc.ground(x, 0.62) - 0.1), (x, 0.62, g + 0.80), 0.10, 0.5, "timber_dark")
	for k, x in enumerate((-1.5, -1.05, -0.6)):
		cyl(p, CLOTHS[k], 0.13, 0.75, (x, 0.95, g + 0.98), rot=(80, 0, 0), n=12)
	for k in range(6):
		x = 1.55 + 0.11 * k
		tube(p, "wood_pale", [(x, 0.55 + 0.03 * k, g + 0.02), (x + 0.10, D - 0.06, g + 2.0 + 0.05 * (k % 3))], 0.022, n=5)
	c = V(0.35, D - 0.10, g + 1.55)
	both(p, "sail_kite", c + V(-0.55, 0, 0.10), c + V(0, -0.02, -0.75), c + V(0.55, 0, 0.10), c + V(0, -0.02, 0.50))
	tube(p, "wood_pale", [c + V(0, -0.05, -0.75), c + V(0, -0.05, 0.50)], 0.016, n=5)
	tube(p, "wood_pale", [c + V(-0.55, -0.05, 0.10), c + V(0.55, -0.05, 0.10)], 0.016, n=5)
	bunting(p, (-W, -D - 0.30, zt + 0.30), (W, -D - 0.30, zt + 0.30), 11, 0.22, 0.26)
	crate_on(p, V(-2.0, -0.75, pc.ground(-2.0, -0.75)), 0.52, 8)
	barrel_on(p, (2.0, -0.8, pc.ground(2.0, -0.8)), 0.85)


def pc_glider(pc):
	"""a kite to ride on, half finished on its trestles: ribs, struts and one covered wing"""
	p = pc.name
	g = pc.ground(0, 0)
	for x in (-1.25, 1.25):
		gg = pc.ground(x, 0)
		for sg in (-1, 1):
			beam(p, (x - 0.05, sg * 0.42, gg - 0.1), (x, sg * 0.06, g + 0.92), 0.07, 0.07, "timber")
		beam(p, (x, -0.34, g + 0.35), (x, 0.34, g + 0.35), 0.06, 0.06, "timber_dark")
	z = g + 1.0
	tube(p, "wood_pale", [(0, -1.25, z + 0.10), (0, 0.3, z), (0, 1.65, z + 0.22)], [0.035, 0.05, 0.028], n=7)
	for sx in (-1, 1):
		lead = [V(sx * 2.75 * t, -0.62 + 0.52 * t * t, z + 0.06 + 0.42 * t) for t in [k / 8 for k in range(9)]]
		tube(p, "wood_pale", lead, [0.042 - 0.02 * k / 8 for k in range(9)], n=6)
		trail = [V(sx * 2.55 * t, 0.48 + 0.10 * math.sin(t * 9) - 0.10 * t, z + 0.02 + 0.42 * t) for t in [k / 8 for k in range(9)]]
		tube(p, "wood_pale", trail, 0.016, n=5)
		for k in range(1, 9):
			tube(p, "wood_pale", [lead[k], (lead[k] + trail[k]) / 2 + V(0, 0, 0.08), trail[k]], 0.016, n=5)
		for k in range(8):
			if sx > 0 and k > 2:
				continue          # this side is still bare ribs
			a, b, c, d = lead[k], lead[k + 1], trail[k + 1], trail[k]
			both(p, "sail_kite" if (k // 2) % 2 == 0 else "sail", a + V(0, 0, 0.05), b + V(0, 0, 0.05), c + V(0, 0, 0.05), d + V(0, 0, 0.05), tint=rnd(0.92, 1.06))
	t0 = V(0, 1.55, z + 0.22)
	both(p, "sail_teal", t0 + V(-0.62, 0.10, 0.10), t0 + V(0, -0.35, 0), t0 + V(0.62, 0.10, 0.10), t0 + V(0, 0.30, 0.04))
	for sx in (-1, 1):
		tube(p, "rope", [(0, -0.9, z + 0.62), V(sx * 1.7, -0.42, z + 0.34)], 0.010, n=4)
	tube(p, "wood_pale", [(0, -0.9, z), (0, -0.9, z + 0.64)], 0.022, n=5)
	coil(p, (-0.5, -0.95, pc.ground(-0.5, -0.95)), 0.22, 3, 0.035)


def pc_cairn(pc):
	"""flat stones piled by everyone who ever got to the top, with a rag on a stick"""
	p = pc.name
	g = pc.ground(0, 0)
	z = g - 0.15
	r = 0.62
	k = 0
	while r > 0.14:
		h = 0.15 + 0.07 * r
		sphere(p, "stone" if k % 2 else "stone_pale", 1.0, (rnd(-0.05, 0.05), rnd(-0.05, 0.05), z + h * 0.6), scale=(r * rnd(0.9, 1.1), r * rnd(0.8, 1.0), h * 0.72), rot=(rnd(-5, 5), rnd(-5, 5), rnd(0, 180)), seg=9, rings=6, bump=0.22, smooth=False, tint=rnd(0.85, 1.1))
		z += h
		r *= 0.80
		k += 1
	tube(p, "wood_pale", [(0.05, 0.0, z - 0.5), (0.14, 0.02, z + 0.75)], 0.018, n=5)
	c = CLOTHS[k % 4]
	both(p, c, (0.13, 0.02, z + 0.72), (0.12, 0.02, z + 0.42), (0.55, -0.06, z + 0.44), (0.62, -0.10, z + 0.62))


def pc_flag_line(pc):
	"""two poles and a line of pennants between them, so you can see the wind"""
	p = pc.name
	for sx in (-1, 1):
		g = pc.ground(sx * 2.6, 0)
		cyl(p, "timber", 0.075, 3.2, (sx * 2.6, 0, g - 0.5), r2=0.05, n=8, rot=(0, sx * 3, 0))
		sphere(p, "brass_old", 0.075, (sx * 2.76, 0, g + 2.74), seg=8, rings=6)
	bunting(p, (-2.72, 0, pc.ground(-2.6, 0) + 2.6), (2.72, 0, pc.ground(2.6, 0) + 2.6), 13, 0.42, 0.34)


def pc_wind_harp(pc):
	"""a tall frame strung with wire on the highest place there is. The wind plays it"""
	p = pc.name
	g = pc.ground(0, 0)
	ashlar(p, 1.55, 1.45, g - 0.8, g + 0.22, [("stone_pale", 2), ("stone", 2)], row=0.30, blen=0.58, bev=0.04, jit=0.03)
	cyl(p, "mortar", 1.44, 0.20, (0, 0, g), n=20)
	z = g + 0.22
	for sx in (-1, 1):
		tube(p, "timber", bez(V(sx * 1.05, 0, z - 0.1), V(sx * 1.30, 0, z + 1.8), V(sx * 0.35, 0, z + 3.7), 8), [0.17, 0.16, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10, 0.09], n=8)
		lashing(p, (sx * 1.13, 0, z + 0.65), (0, 0, 1), 0.17, 4, 0.025)
	beam(p, (-1.15, 0, z + 0.42), (1.15, 0, z + 0.42), 0.15, 0.15, "timber_dark", straps=(0.12, 0.88))
	torus(p, "brass", 0.30, 0.05, (0, 0, z + 3.62), rot=(90, 0, 0), seg=20, segr=7)
	for k in range(9):
		x = -0.92 + 0.23 * k
		t = 1 - abs(x) / 1.24
		tube(p, "brass", [(x, 0, z + 0.48), (x * 0.35, 0, z + 1.35 + 2.1 * t)], 0.011, n=4)
	for k in range(3):
		q = around(1.18, 0.5 + k * 2.1, z)
		sphere(p, "stone", 0.2, q, scale=(1, 0.8, 0.6), seg=8, rings=5, bump=0.2, smooth=False)
	both(p, "sail_gold", (0.02, 0, z + 3.9), (0.02, 0, z + 4.35), (0.85, -0.10, z + 4.15))
	tube(p, "wood_pale", [(0, 0, z + 3.85), (0, 0, z + 4.42)], 0.018, n=5)


# ------------------------------------------------------------------ Stormhead
def torn_wall(p, r0, r1, z0, tops, mats, blen=0.60, row=0.34, keep=lambda a: True):
	"""a ring of big blocks whose top edge is torn: tops(angle) says how high the wall still stands there"""
	z = z0
	k = 0
	top = max(tops(a * 0.1) for a in range(63))
	while z < top:
		r = r0 + (r1 - r0) * (z - z0) / max(0.01, top - z0)
		n = max(8, int(2 * math.pi * r / blen))
		for i in range(n):
			a = (i + (k % 2) * 0.5) / n * 2 * math.pi
			if z + row * 0.6 > tops(a) or not keep(a):
				continue
			m = mats[0] if rnd(0, 1) > 0.35 else mats[1]
			if tops(a) - z > 1.5 and 1.05 < z - z0 < 1.9:
				m = "tile_teal"
			j = 0.0 if tops(a) - z > row * 2 else rnd(-5, 5)
			box(p, m, (2 * math.pi * r / n * 0.955, 0.52, row * 0.95), around(r - 0.20 + rnd(-0.02, 0.02), a, z + row / 2), (j, j * 0.6, math.degrees(a) + 90 + j), bevel=0.045, tint=rnd(0.78, 1.1))
		z += row
		k += 1


def pc_stump(pc):
	"""what is left of Stormhead: the bottom of a lighthouse, torn off like a flower, and the first turn of its stair"""
	p = pc.name
	g = pc.ground(0, 0)
	tops = lambda a: g + 1.25 + 1.75 * max(0.0, math.sin(a - 0.35)) ** 0.8 + 0.35 * math.sin(a * 5 + 1) + (0.5 if -2.3 < (a - math.pi * 2 if a > math.pi else a) < -0.85 else 0.0)
	ashlar(p, 3.35, 3.25, g - 1.2, g + 0.30, [("stone", 2), ("stone_dark", 2)], row=0.38, blen=0.78, bev=0.05, jit=0.05)
	door = lambda a: not (abs((a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < 0.24)
	torn_wall(p, 2.95, 2.66, g + 0.30, tops, ("stone_pale", "stone"), keep=door)
	cyl(p, "stone_dark", 2.60, 0.30, (0, 0, g + 0.02), n=28)
	for k in range(20):
		a, r = rnd(0, 6.28), rnd(0.2, 2.1)
		box(p, "tile" if k % 2 else "stone_pale", (rnd(0.4, 0.7), rnd(0.4, 0.6), 0.06), around(r, a, g + 0.33), (rnd(-3, 3), rnd(-3, 3), rnd(0, 180)), bevel=0.02, tint=rnd(0.7, 1.0))
	# the stair that goes up to nothing
	for k in range(13):
		a = 0.55 + k * 0.215
		zz = g + 0.36 + k * 0.205
		if zz > tops(a) + 0.75:
			break
		wedge_ = [around(0.55, a, 0), around(2.35, a, 0), around(2.35, a + 0.25, 0), around(0.55, a + 0.25, 0)]
		poly_prism(p, "stone_pale", [(q.x, q.y) for q in wedge_], 0.20, (0, 0, zz), bevel=0.025, tint=rnd(0.82, 1.05))
		box(p, "stone", (1.7, 0.34, zz - g - 0.3), around(1.45, a + 0.12, (zz + g + 0.3) / 2), (0, 0, math.degrees(a + 0.12)), bevel=0.03, tint=0.75) if zz - g > 0.62 else None
	ashlar(p, 0.42, 0.40, g + 0.30, g + 2.5, [("stone_pale", 1), ("stone", 1)], row=0.30, blen=0.40, bev=0.03, jit=0.02)
	# iron cramps pulled straight, and the gouges where it was taken hold of
	for k in range(9):
		a = k * 0.70 + 0.2
		zz = tops(a) - 0.05
		q = around(2.72, a, zz)
		tube(p, "rust", [q - V(0, 0, 0.35), q + V(0, 0, 0.10), q + around(rnd(0.1, 0.35), a, rnd(0.35, 0.7))], [0.034, 0.030, 0.012], n=6)
	for s in (0.95, 2.25):
		for k in range(4):
			a = s + 0.13 * k
			if tops(a) - g > 1.6:
				slab(p, "charred", [around(2.99, a, g + 0.75), around(2.93, a + 0.05, g + 1.35), around(2.86, a + 0.12, g + 1.95)], around(1, a, 0), [0.03, 0.10, 0.03], 0.05, 0)
	# the doorway: its arch is still standing, and it leads outside whichever way you go
	for sx in (-1, 1):
		for k in range(4):
			box(p, "stone_pale", (0.34, 0.62, 0.42), (sx * 0.72, -2.82, g + 0.46 + 0.43 * k), (0, 0, rnd(-2, 2)), bevel=0.045, tint=rnd(0.9, 1.08))
	for k in range(7):
		a = (k + 0.5) / 7 * math.pi
		box(p, "stone_pale", (0.34, 0.62, 0.36), (math.cos(a) * 0.74, -2.82, g + 2.12 + math.sin(a) * 0.74), (0, 90 - math.degrees(a), 0), bevel=0.04, tint=rnd(0.9, 1.08))
	box(p, "stone_pale", (1.5, 0.7, 0.16), (0, -3.12, g + 0.12), bevel=0.04)
	for k in range(6):
		weed(p, around(3.0, rnd(0, 6.28), g + rnd(0.3, 0.9)), 0.6, 3, (0, 0, 0), 0.12)


def pc_band(pc):
	"""a piece of the tower where it fell: a curved lump of courses, with the teal band still painted on it"""
	p = pc.name
	g = pc.ground(0, 0)
	n0 = len(P(p).chunks)
	for row in range(4):
		n = [5, 6, 5, 3][row]
		for i in range(n):
			a = math.pi / 2 + (i - (n - 1) / 2) * 0.26
			box(p, "tile_teal" if row in (1, 2) else ("stone_pale" if (i + row) % 2 else "stone"), (0.58, 0.50, 0.33), (math.cos(a) * 2.3, math.sin(a) * 2.3 - 2.2, 0.17 + row * 0.345), (rnd(-2, 2), rnd(-2, 2), math.degrees(a) + 90), bevel=0.045, tint=rnd(0.8, 1.1))
	M = Matrix.Translation(V(0, 0, g - 0.22)) @ Euler((math.radians(rnd(18, 34)), math.radians(rnd(-14, 14)), 0)).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	rubble_blocks(pc, "stone_pale", 7, 0.9, 1.9, 0.36)


def pc_lost_house(pc):
	"""the keepers' house with its roof gone: one room, one hearth, two of everything"""
	p = pc.name
	W, D = 2.5, 1.8
	g = pc.ground(0, 0)
	zf = min(pc.ground(x, y) for x in (-W, W) for y in (-D, D)) - 0.5
	mats = [("stone", 3), ("stone_pale", 2), ("stone_dark", 1)]
	block_wall(p, (-W, -D), (-0.55, -D), zf, g + 0.95, mats)
	block_wall(p, (0.55, -D), (W, -D), zf, g + 0.70, mats)
	block_wall(p, (W, -D), (W, D), zf, g + 1.35, mats)
	block_wall(p, (W, D), (-W, D), zf, g + 2.05, mats, holes=[(1.0, 1.7, g + 0.9, g + 1.6)])
	block_wall(p, (-W, D), (-W, -D), zf, g + 1.5, mats)
	for k in range(26):
		box(p, "tile" if k % 3 else "timber", (rnd(0.5, 0.9), rnd(0.35, 0.6), 0.05), (rnd(-W + 0.4, W - 0.4), rnd(-D + 0.4, D - 0.4), g + 0.03), (0, 0, rnd(-8, 8)), bevel=0.012, tint=rnd(0.65, 0.95))
	# hearth and chimney
	ashlar_c = (1.3, D - 0.35)
	for z, w, d in ((0.0, 1.5, 0.75), (0.95, 1.7, 0.85), (1.12, 1.1, 0.65), (1.75, 0.9, 0.55), (2.35, 0.8, 0.5)):
		box(p, "stone_pale" if z == 0.95 else "stone", (w, d, 0.62 if z != 0.95 else 0.18), (ashlar_c[0], ashlar_c[1], g + z + 0.31 if z != 0.95 else g + z + 0.09), bevel=0.05, tint=rnd(0.85, 1.05))
	box(p, "charred", (0.80, 0.30, 0.60), (ashlar_c[0], ashlar_c[1] - 0.30, g + 0.33), bevel=0.02)
	# two chairs, one on its side; two cots; a table with two cups
	for x, y, rz, fall in ((0.05, 0.25, 20, 0), (-0.75, -0.55, 200, 1)):
		n0 = len(P(p).chunks)
		for sx in (-1, 1):
			for sy in (-1, 1):
				beam(p, (sx * 0.17, sy * 0.17, 0), (sx * 0.17, sy * 0.17, 0.42 if sy < 0 else 0.92), 0.045, 0.045, "wood_dark")
		slab(p, "wood", [(-0.21, 0, 0.42), (0.21, 0, 0.42)], (0, 0, 1), 0.42, 0.04, 0.02)
		for zz in (0.62, 0.82):
			slab(p, "wood", [(-0.19, 0.17, zz), (0.19, 0.17, zz)], (0, -1, 0), 0.10, 0.03, 0.02)
		M = Matrix.Translation(V(x, y, g + 0.05 + 0.2 * fall)) @ Euler((0, math.radians(90 * fall), math.radians(rz))).to_matrix().to_4x4()
		for bm, _, _ in P(p).chunks[n0:]:
			bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	slab(p, "wood", [(-0.35, 0.75, g + 0.72), (0.45, 0.75, g + 0.72)], (0, 0, 1), 0.60, 0.05, 0.02)
	for x in (-0.25, 0.35):
		for y in (0.52, 0.98):
			beam(p, (x, y, g), (x, y, g + 0.70), 0.06, 0.06, "wood_dark")
		lathe(p, "clay", [(0.0, 0.0), (0.05, 0.0), (0.06, 0.09), (0.05, 0.09), (0.0, 0.02)], (x, 0.72, g + 0.75), n=10)
	for y in (-0.95, 0.95):
		box(p, "timber", (1.5, 0.72, 0.16), (-W + 1.0, y, g + 0.26), bevel=0.02, tint=0.85)
		for x in (-W + 0.32, -W + 1.68):
			beam(p, (x, y, g), (x, y, g + 0.62), 0.74, 0.07, "timber_dark", up=(1, 0, 0))
		box(p, "knit_red" if y > 0 else "navy", (1.15, 0.62, 0.10), (-W + 1.12, y, g + 0.38), (0, 0, rnd(-4, 4)), bevel=0.04, tint=0.8)
	rubble_blocks(pc, "stone", 9, 2.6, 3.6, 0.36)


def pc_bell_frame(pc):
	"""Stormhead's fog bell, still hanging in its frame. It has a crack in it you could put a hand through"""
	p = pc.name
	g = pc.ground(0, 0)
	for sx in (-1, 1):
		for sy in (-1, 1):
			beam(p, (sx * 1.0, sy * 0.72, pc.ground(sx * 1.0, sy * 0.72) - 0.4), (sx * 0.80, sy * 0.10, g + 2.5), 0.16, 0.16, "timber")
		beam(p, (sx * 0.95, -0.52, g + 0.72), (sx * 0.95, 0.52, g + 0.72), 0.11, 0.11, "timber_dark")
		lashing(p, (sx * 0.80, 0, g + 2.42), (0, 1, 0), 0.17, 4, 0.028)
	beam(p, (-1.15, 0, g + 2.56), (1.15, 0, g + 2.56), 0.20, 0.20, "timber_dark", straps=(0.1, 0.5, 0.9))
	prof = [(0.0, 0.92), (0.16, 0.92), (0.30, 0.84), (0.36, 0.62), (0.42, 0.34), (0.54, 0.10), (0.62, 0.0), (0.56, 0.0), (0.48, 0.08), (0.36, 0.34), (0.28, 0.76)]
	lathe(p, "verdigris", prof, (0, 0, g + 1.42), n=26)
	for z, r in ((0.12, 0.555), (0.60, 0.375)):
		torus(p, "brass_old", r, 0.022, (0, 0, g + 1.42 + z), seg=26, segr=5)
	slab(p, "charred", [V(0.06, -0.62, g + 1.42), V(-0.03, -0.46, g + 1.66), V(0.04, -0.40, g + 1.98)], (0, -1, 0.2), [0.11, 0.06, 0.01], 0.03, 0)
	torus(p, "iron", 0.11, 0.028, (0, 0, g + 2.44), rot=(90, 0, 0), seg=14, segr=6)
	tube(p, "rope", [(0.02, 0, g + 1.6), (0.10, -0.06, g + 1.0), (0.05, -0.05, g + 0.35)], 0.022, n=5)
	barn_patch(p, Dome((0, 0, g + 1.6), (0.56, 0.56, 0.5)), (0.6, -0.8, 0.1), 5, 0.05, 0.16)


TABLE = {"mill": pc_mill, "kite_shed": pc_kite_shed, "glider": pc_glider, "cairn": pc_cairn, "flag_line": pc_flag_line, "wind_harp": pc_wind_harp,
	"stump": pc_stump, "band": pc_band, "lost_house": pc_lost_house, "bell_frame": pc_bell_frame}


# ------------------------------------------------------------------ models of their own: what moves
def mill_sails():
	reset(560)
	part("root")
	part("sails", "root", (0, 0, 0))
	s = "sails"
	cyl(s, "brass_old", 0.20, 0.34, (0, 0.10, 0), rot=(90, 0, 0), n=12, smooth=False)
	sphere(s, "brass", 0.17, (0, -0.26, 0), seg=12, rings=8)
	for k in range(6):
		a = k * math.pi / 3
		d, n = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
		at = lambda u, v, y=0.0: d * u + n * v + V(0, y, 0)
		tube(s, "timber", [at(0.1, 0), at(1.4, 0, -0.04), at(2.7, 0, -0.10)], [0.060, 0.048, 0.030], n=6)
		for u in (0.75, 1.35, 1.95, 2.55):
			tube(s, "wood_pale", [at(u, 0, -0.05), at(u, 0.62, 0.10)], 0.018, n=5)
		tube(s, "wood_pale", [at(0.7, 0.62, 0.08), at(2.62, 0.62, 0.06)], 0.018, n=5)
		if k != 4:             # one has blown away
			for i, (u0, u1) in enumerate(((0.78, 1.33), (1.37, 1.93), (1.97, 2.53))):
				both(s, "sail" if (k + i) % 3 else "sail_kite", at(u0, 0.04, -0.03), at(u1, 0.04, -0.06), at(u1, 0.60, 0.07), at(u0, 0.60, 0.08), tint=rnd(0.88, 1.05))
	build_objects()
	anims({"idle": (150, {"sails": lambda ph: (None, (0, ph * 360, 0), None)})}, n=36)
	export("mill_sails", ao_dist=0.3)


def kite():
	"""a kite on its line with a small lamp hung under it. Its foot (0, 0, 0) is where the line is tied"""
	reset(561)
	part("root")
	part("line", "root", (0, 0, 0))
	top = V(1.5, 0.5, 5.0)
	at = lambda t: V(0, 0, 0).lerp(top, t) + V(0.25, 0, -0.55) * 4 * t * (1 - t) * 0.5
	tube("line", "rope", [at(k / 12) for k in range(13)], 0.010, n=4)
	part("kite", "line", top)
	k_ = "kite"
	for sx in (-1, 1):
		both(k_, "sail_kite" if sx < 0 else "sail_gold", top + V(sx * 0.72, 0.05, 0.10), top + V(0, -0.08, 0.10), top + V(0, 0, 0.72))
		both(k_, "sail" if sx < 0 else "sail_kite", top + V(sx * 0.72, 0.05, 0.10), top + V(0, -0.08, 0.10), top + V(0, 0, -1.0))
	tube(k_, "wood_pale", [top + V(0, 0, -1.0), top + V(0, 0, 0.72)], 0.018, n=5)
	tube(k_, "wood_pale", [top + V(-0.72, 0.05, 0.10), top + V(0, 0.0, 0.12), top + V(0.72, 0.05, 0.10)], 0.018, n=5)
	part("tail", k_, top + V(0, 0, -1.0))
	pts = [top + V(0.12 * math.sin(t * 7), 0.25 * t, -1.0 - 1.5 * t) for t in [i / 10 for i in range(11)]]
	tube("tail", "rope", pts, 0.008, n=4)
	for i in (2, 4, 6, 8, 10):
		q = pts[i]
		both("tail", CLOTHS[i // 2 % 4], q + V(-0.16, 0, 0.06), q + V(-0.16, 0, -0.06), q, tint=1.0)
		both("tail", CLOTHS[i // 2 % 4], q + V(0.16, 0, 0.06), q + V(0.16, 0, -0.06), q, tint=1.0)
	from people import lantern_big
	lantern_big(k_, top + V(0, -0.10, -0.02), 1.0)
	build_objects()
	S_ = lambda ph, a, o=0.0: a * math.sin(2 * math.pi * (ph + o))
	anims({"idle": (120, {"line": lambda ph: (None, (S_(ph, 3), S_(ph, 6, 0.2), S_(ph, 5)), None), "kite": lambda ph: (None, (S_(ph * 2, 8), S_(ph * 3, 9), S_(ph * 2, 7, 0.3)), None),
		"tail": lambda ph: (None, (S_(ph * 4, 12), S_(ph * 3, 20, 0.2), 0), None)})}, n=30)
	export("kite", ao_dist=0.1)


def it_kitepost():
	"""the post a kite's line is tied to: a drum of line, a brake, and a lamp waiting to go up"""
	reset(562)
	part("base")
	b = "base"
	for a in (0.5, 2.6, 4.7):
		beam(b, around(0.42, a, -0.1), (0, 0, 0.66), 0.07, 0.07, "timber")
	cyl(b, "timber_dark", 0.075, 1.05, (0, 0, 0.1), n=9)
	cyl(b, "rope", 0.17, 0.34, (-0.17, 0, 0.82), rot=(0, 90, 0), n=16)
	for x in (-0.20, 0.20):
		cyl(b, "brass_old", 0.24, 0.035, (x - 0.018, 0, 0.82), rot=(0, 90, 0), n=18, smooth=False)
	tube(b, "iron", [(0.24, 0, 0.82), (0.36, 0, 0.82), (0.36, -0.12, 0.90), (0.46, -0.12, 0.90)], 0.018, n=5)
	torus(b, "brass", 0.06, 0.014, (0, 0, 1.20), rot=(90, 0, 0), seg=12, segr=5)
	export("it_kitepost", ao_dist=0.12)


def it_hatch():
	"""the strongroom under Stormhead's doorstep: an iron-bound hatch in a stone kerb"""
	reset(563)
	part("it")
	for x, y, w, d in ((0, -0.62, 1.55, 0.26), (0, 0.62, 1.55, 0.26), (-0.65, 0, 0.26, 1.0), (0.65, 0, 0.26, 1.0)):
		box("it", "stone_pale", (w, d, 0.30), (x, y, 0.06), bevel=0.04, tint=rnd(0.7, 0.85))
	box("it", "charred", (1.06, 1.0, 0.10), (0, 0, -0.02), bevel=0)
	for k in range(4):
		box("it", "stone", (1.0, 0.24, 0.10), (0, 0.36 - 0.24 * k, 0.02 - 0.0 * k), bevel=0.01, tint=0.35 - 0.06 * k)
	part("lid", "it", pivot=(0, 0.50, 0.20))
	for k in range(5):
		box("lid", "wood_dark", (0.205, 1.0, 0.09), (-0.42 + k * 0.21, 0, 0.19), bevel=0.012, tint=rnd(0.7, 1.05))
	for y in (-0.32, 0.30):
		box("lid", "iron", (1.06, 0.13, 0.05), (0, y, 0.245), bevel=0.01)
		for x in (-0.42, 0.0, 0.42):
			sphere("lid", "iron", 0.032, (x, y, 0.272), seg=7, rings=4)
	torus("lid", "brass", 0.10, 0.022, (0, -0.10, 0.27), rot=(12, 0, 0), seg=16, segr=6)
	box("lid", "brass_old", (0.20, 0.16, 0.05), (0, -0.44, 0.25), bevel=0.015)
	build_objects()
	anims({"open": (30, {"lid": lambda ph: (None, (-108 * (ph * ph * (3 - 2 * ph)), 0, 0), None)})}, n=14)
	export("it_hatch", ao_dist=0.2)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in {"mill_sails": mill_sails, "kite": kite, "it_kitepost": it_kitepost, "it_hatch": it_hatch}.items():
		if "all" in which or k in which:
			fn()
