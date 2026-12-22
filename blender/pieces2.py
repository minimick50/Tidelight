"""Landmarks of chapter 2's two islands: Heron Point, where Osk's light went dark, and the raiders' camp in the cove.
Built like those in pieces.py: round their own origin, front = -y, standing on pc.ground."""
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, barn, barn_patch, chain, Dome, cracked, weed
from towers import beam, bolt, lashing, around, arch_window, hang
from buildings import ashlar, block_wall, door_arch, tile_roof, barrel_on, crate_on, coil
import pieces
from pieces import rubble_blocks, strakes
import raiders
from deep import dead_lantern


def pc_heron_light(pc):
	"""Osk's light: a stout white tower with one teal band, sound in every stone, and nothing alight in it. His house leans on its side"""
	p = pc.name
	g = pc.ground(0, 0)
	r = lambda z: 1.72 - 0.42 * (z - g) / 6.4
	ashlar(p, 2.02, 1.92, g - 0.8, g + 0.40, [("stone", 2), ("stone_dark", 1)], row=0.36, blen=0.70, bev=0.045, jit=0.04)
	z = g + 0.40
	for h, mats in ((1.55, [("stone_pale", 4), ("cream", 1.6)]), (1.10, [("tile_teal", 4), ("stone", 0.7)]), (2.35, [("stone_pale", 4), ("cream", 1.6)])):
		ashlar(p, r(z), r(z + h), z, z + h, mats, row=0.33, blen=0.56, bev=0.028, jit=0.018)
		z += h
	top = z
	# gallery: brackets, a plank floor, a rail with one length of it hanging
	for k in range(12):
		a = k * math.pi / 6
		beam(p, around(r(top) - 0.05, a, top - 0.42), around(1.72, a, top - 0.02), 0.09, 0.12, "timber_dark", up=(math.cos(a), math.sin(a), 0))
	lathe(p, "timber", [(0.9, top - 0.02), (1.82, top - 0.02), (1.84, top + 0.07), (0.9, top + 0.07)], n=26, smooth=False)
	posts = [around(1.74, k * math.pi / 6, top + 0.07) for k in range(12)]
	for k, q in enumerate(posts):
		cyl(p, "iron", 0.026, 0.56, q, n=6)
		sphere(p, "brass_old", 0.040, q + V(0, 0, 0.58), seg=7, rings=5)
		n = posts[(k + 1) % 12]
		if k == 9:
			tube(p, "iron", [q + V(0, 0, 0.54), q.lerp(n, 0.4) + V(0, 0, 0.20), q.lerp(n, 0.55) - V(0, 0, 0.25)], 0.018, n=5)
			continue
		for zz in (0.28, 0.54):
			tube(p, "iron", [q + V(0, 0, zz), n + V(0, 0, zz)], 0.017, n=5)
	# the lamp room, dark, one pane broken; a ribbed copper dome gone green
	lathe(p, "stone_pale", [(1.02, top + 0.07), (1.02, top + 0.42), (0.92, top + 0.46), (0.0, top + 0.46)], n=20, smooth=False)
	lathe(p, "dark_glass", [(0.82, top + 0.44), (0.82, top + 1.46)], n=10, smooth=False)
	for k in range(10):
		a = k * math.pi / 5
		tube(p, "brass_old", [around(0.86, a, top + 0.44), around(0.86, a, top + 1.48)], 0.030, n=5)
	for zz in (0.46, 0.96, 1.48):
		torus(p, "brass_old", 0.865, 0.028, (0, 0, top + zz), seg=20, segr=5)
	lathe(p, "verdigris", [(1.08, top + 1.44), (1.06, top + 1.54), (0.90, top + 1.86), (0.58, top + 2.12), (0.18, top + 2.24), (0.0, top + 2.25)], n=20)
	for k in range(10):
		a = k * math.pi / 5 + 0.3
		tube(p, "brass_old", [around(1.08, a, top + 1.52), around(0.92, a, top + 1.87), around(0.59, a, top + 2.14), around(0.18, a, top + 2.27)], 0.022, n=5)
	sphere(p, "brass_old", 0.13, (0, 0, top + 2.36), seg=10, rings=8)
	tube(p, "iron", [(0, 0, top + 2.42), (0, 0, top + 3.05)], [0.022, 0.006], n=5)
	# a heron in copper for a weather vane
	leaf(p, "verdigris", [V(-0.30 + 0.5 * t, 0, top + 2.78 + 0.10 * math.sin(t * 3)) for t in [k / 5 for k in range(6)]], 0.16, (0, -1, 0), 0)
	tube(p, "verdigris", [(0.16, 0, top + 2.84), (0.28, 0, top + 2.98), (0.24, 0, top + 3.10), (0.46, 0, top + 3.06)], [0.030, 0.022, 0.022, 0.004], n=5)
	for a, zz in ((-math.pi / 2 - 0.35, 2.55), (-math.pi / 2 + 0.40, 3.75), (0.1, 3.0), (math.pi - 0.2, 4.1)):
		n0 = len(P(p).chunks)
		arch_window(p, around(r(g + zz) + 0.02, a, g + zz), 0.36, 0.66, rot=a + math.pi / 2)
		bm, _, _ = P(p).chunks[n0]
		P(p).chunks[n0] = (bm, "dark_glass", 1.0)
	door_arch(p, (0, -2.16, g + 0.02), 1.12, 2.30, wood="black", trim="stone_pale")
	# the house against its east side
	x0, x1, y0, y1, hw = 1.25, 4.15, -1.15, 1.25, 1.55
	zf = min(pc.ground(x, y) for x in (x0, x1) for y in (y0, y1)) - 0.5
	zt = g + 0.12 + hw
	mats = [("stone", 3), ("stone_pale", 2), ("stone_dark", 1)]
	block_wall(p, (x0, y0), (x1, y0), zf, zt, mats, holes=[(1.0, 1.75, g + 0.55, g + 1.35)])
	block_wall(p, (x1, y0), (x1, y1), zf, zt, mats)
	block_wall(p, (x1, y1), (x0, y1), zf, zt, mats)
	box(p, "mortar", (x1 - x0 - 0.12, y1 - y0 - 0.12, zt - zf), ((x0 + x1) / 2, (y0 + y1) / 2, (zf + zt) / 2), bevel=0)
	n0 = len(P(p).chunks)
	arch_window(p, (x0 + 1.38, y0 - 0.07, g + 0.62), 0.50, 0.66)
	bm, _, _ = P(p).chunks[n0]
	P(p).chunks[n0] = (bm, "dark_glass", 1.0)
	ym, rise = (y0 + y1) / 2, 1.15
	hs = math.hypot((y1 - y0) / 2 + 0.28, rise)
	for sg in (-1, 1):
		up = V(0, sg * ((y1 - y0) / 2 + 0.28), rise).normalized()
		cor = V(x0 - 0.05, ym - sg * ((y1 - y0) / 2 + 0.28), zt - 0.16) if sg > 0 else V(x1 + 0.28, ym + ((y1 - y0) / 2 + 0.28), zt - 0.16)
		tile_roof(p, cor, (sg, 0, 0), up, V(0, -sg * rise, (y1 - y0) / 2 + 0.28), x1 - x0 + 0.33, hs, "slate", rows=7)
	beam(p, (x0 - 0.05, ym, zt + rise - 0.13), (x1 + 0.30, ym, zt + rise - 0.13), 0.16, 0.12, "timber_dark")
	poly_prism(p, "mortar", [(y0, zt), (y1, zt), (ym, zt + rise - 0.10)], 0.14, (x1 - 0.02, 0, 0), (90, 0, 90))
	ashlar(p, 0.24, 0.21, zt + 0.5, zt + rise + 0.62, [("stone", 1)], row=0.2, blen=0.26, bev=0.02)
	P(p)
	crate_on(p, V(4.75, -0.9, pc.ground(4.75, -0.9)), 0.52, 20)
	barrel_on(p, (4.7, 0.05, pc.ground(4.7, 0.05)), 0.75)
	coil(p, (2.0, -1.75, pc.ground(2.0, -1.75)), 0.24, 3, 0.04)
	for k in range(7):
		weed(p, around(r(g + 1) + 0.06, rnd(0, 6.28), g + rnd(0.5, 1.4)), 0.7, 3, (0, 0, 0), 0.12)


def pc_heron_post(pc):
	"""an old mooring pile standing in the marsh, with an untidy nest on it"""
	p = pc.name
	g = pc.ground(0, 0)
	h = rnd(1.9, 2.7)
	cyl(p, "timber", 0.16, h + 0.8, (0, 0, g - 0.8), r2=0.13, n=11, tint=0.85)
	for z in (0.35, h * 0.6):
		torus(p, "iron", 0.165, 0.022, (0, 0, g + z), seg=14, segr=5)
	for k in range(8):
		barn(p, V(0, 0, g + rnd(0.0, 0.5)) + around(0.15, rnd(0, 6.28), 0), around(1, rnd(0, 6.28), 0), rnd(0.03, 0.06), n=6)
	top = g + h
	lathe(p, "twig", [(0.10, top - 0.05), (0.40, top + 0.10), (0.44, top + 0.20), (0.30, top + 0.17), (0.0, top + 0.10)], n=14, tint=0.7)
	for k in range(34):
		a = rnd(0, 6.28)
		q = around(rnd(0.28, 0.42), a, top + rnd(0.04, 0.22))
		d = V(-math.sin(a), math.cos(a), rnd(-0.2, 0.25))
		tube(p, "twig", [q - d * 0.26, q + V(0, 0, 0.02), q + d * rnd(0.2, 0.36)], [0.008, 0.013, 0.005], n=4, tint=rnd(0.7, 1.2))
	for k in range(3):
		sphere(p, "egg", 0.055, around(0.10, k * 2.1, top + 0.17), scale=(1, 1, 1.25), seg=8, rings=6)


def pc_upturned(pc):
	"""a rowing boat laid up for the winter, keel to the sky on two trestles, a long time ago"""
	p = pc.name
	g = pc.ground(0, 0)
	n0 = len(P(p).chunks)
	at = strakes(p, 3.5, 1.40, 0.0, ["wood_teal", "wood", "wood_teal"], 5, None, 0.62, 0.95)
	slab(p, "timber_dark", [at(0.02, 0.10, 1), V(0, 0, -0.02), at(0.98, 0.10, 1)], (0, 0, 1), 0.10, 0.10, 0.02)
	for t in (0.25, 0.5, 0.75):
		for sy in (-1, 1):
			tube(p, "timber", [at(t, s, sy) + V(0, -sy * 0.05, 0.02) for s in (0.15, 0.5, 1.0)], 0.03, n=5)
	M = Matrix.Translation(V(0, 0, g + 1.12)) @ Euler((math.pi, 0, 0)).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	for x in (-0.95, 0.95):
		beam(p, (x, -0.62, g + 0.46), (x, 0.62, g + 0.46), 0.10, 0.10, "timber")
		for sy in (-1, 1):
			beam(p, (x - 0.22, sy * 0.52, g - 0.1), (x, sy * 0.46, g + 0.46), 0.08, 0.08, "timber")
			beam(p, (x + 0.22, sy * 0.52, g - 0.1), (x, sy * 0.46, g + 0.46), 0.08, 0.08, "timber")
	coil(p, (1.6, -0.75, pc.ground(1.6, -0.75)), 0.22, 3, 0.04)
	for y in (-0.95, -1.08):
		tube(p, "timber", [(-1.3, y, g + 0.05), (1.1, y + 0.1, g + 0.09)], 0.028, n=6)
		slab(p, "timber", [(1.05, y + 0.1, g + 0.09), (1.55, y + 0.12, g + 0.10)], (0, 0, 1), 0.15, 0.03, 0.03)


def pc_jetty_stubs(pc):
	"""what is left of a landing stage: two rows of posts and a few planks"""
	p = pc.name
	for k in range(5):
		for sx in (-1, 1):
			y = -1.8 + k * 0.95
			g = pc.ground(sx * 0.75, y)
			h = rnd(0.5, 1.5) - 0.12 * k
			cyl(p, "timber_dark", 0.12, h + 0.9, (sx * 0.75, y, g - 0.6), r2=0.10, n=9, rot=(rnd(-6, 6), rnd(-6, 6), 0), tint=rnd(0.7, 1.0))
			barn_patch(p, Dome((sx * 0.75, y, g + 0.2), (0.12, 0.12, 0.3)), (0, -1, 0.2), 4, 0.05, 0.4)
	for k in range(4):
		y = -1.7 + k * 0.42
		box(p, "timber", (1.75, 0.24, 0.06), (rnd(-0.05, 0.05), y, 0.62 - pc.y + rnd(-0.04, 0.02)), (rnd(-4, 4), rnd(-5, 5), rnd(-5, 5)), bevel=0.012, tint=rnd(0.7, 1.05))


# ------------------------------------------------------------------ the raiders' camp
def stake(p, q, h, r=0.105, lean=(0, 0)):
	q = V(q)
	tube(p, "charred" if rnd(0, 1) < 0.4 else "timber_dark", [q - V(0, 0, 0.5), q + V(lean[0] * 0.5, lean[1] * 0.5, h * 0.6), q + V(lean[0], lean[1], h)], [r, r * 0.96, r * 0.90], n=8, tint=rnd(0.7, 1.1))
	cone(p, "timber", r * 0.92, r * 2.6, q + V(lean[0], lean[1], h - 0.01), n=8, smooth=False, tint=rnd(0.85, 1.2))


def pc_palisade(pc, L=5.0):
	"""a fence of sharpened logs lashed to a rail"""
	p = pc.name
	n = int(L / 0.235)
	tops = []
	for i in range(n):
		x = (i / (n - 1) - 0.5) * L
		g = pc.ground(x, 0)
		h = rnd(1.55, 2.05)
		stake(p, (x, rnd(-0.03, 0.03), g), h, rnd(0.09, 0.12), (rnd(-0.04, 0.04), rnd(-0.06, 0.04)))
		tops.append(V(x, 0.13, g + 1.10))
	for a, b in zip(tops[::4], tops[4::4] + [tops[-1]]):
		if (b - a).length > 0.05:
			tube(p, "timber", [a, b], 0.055, n=6)
			lashing(p, a, (1, 0, 0), 0.075)
	for x in (-L / 2 + 0.3, L / 2 - 0.3):
		g = pc.ground(x, 0.9)
		beam(p, (x, 0.9, g - 0.1), (x, 0.14, pc.ground(x, 0) + 1.15), 0.10, 0.10, "timber_dark", up=(1, 0, 0))


def skull(p, c, s=1.0, look=(0, -1, 0)):
	c, d = V(c), V(look).normalized()
	u = d.cross(V(0, 0, 1)).normalized()
	sphere(p, "bone", 1.0, c, scale=(0.17 * s, 0.17 * s, 0.165 * s), seg=14, rings=10)
	box(p, "bone", (0.17 * s, 0.12 * s, 0.10 * s), c + d * 0.07 * s - V(0, 0, 0.145 * s), rot_to(V(0, 0, 1)), bevel=0.02 * s)
	for sg in (-1, 1):
		sphere(p, "black", 0.048 * s, c + d * 0.135 * s + u * sg * 0.065 * s - V(0, 0, 0.012 * s), seg=9, rings=6)
	sphere(p, "black", 0.022 * s, c + d * 0.165 * s - V(0, 0, 0.075 * s), seg=6, rings=4)
	for k in range(4):
		box(p, "black", (0.010 * s, 0.012 * s, 0.05 * s), c + d * 0.135 * s + u * (k - 1.5) * 0.035 * s - V(0, 0, 0.17 * s), bevel=0)


def pc_skull_gate(pc):
	"""the way into the camp: two charred posts, a yard across the top, a skull, and fire on both sides"""
	p = pc.name
	h = 3.1
	for sx in (-1, 1):
		g = pc.ground(sx * 1.55, 0)
		stake(p, (sx * 1.55, 0, g), h, 0.17)
		stake(p, (sx * 1.86, 0.12, pc.ground(sx * 1.86, 0.12)), h * 0.72, 0.13)
		raiders.torch(p, V(sx * 1.55, -0.22, g + 1.55), (sx * 0.25, -0.35, 1))
		lashing(p, (sx * 1.55, 0, g + 1.62), (0, 0, 1), 0.19)
	g = pc.ground(0, 0)
	beam(p, (-2.25, 0, g + h - 0.35), (2.25, 0, g + h - 0.15), 0.20, 0.20, "timber_dark")
	skull(p, (0, -0.20, g + h + 0.02), 1.7)
	for a in (-1, 1):
		tube(p, "iron", [(a * 0.75, -0.16, g + h - 0.55), (-a * 0.70, -0.16, g + h + 0.60)], [0.035, 0.028], n=6)
	for x, L in ((-1.05, 1.0), (1.05, 1.25)):
		pts = [V(x + 0.04 * math.sin(t * 9), -0.12 + 0.05 * math.sin(t * 6), g + h - 0.32 - L * t) for t in [k / 6 for k in range(7)]]
		slab(p, "sail_blood", pts, (0, -1, 0), [0.62, 0.62, 0.60, 0.56, 0.50, 0.36, 0.14], 0.016, 0, 0.9)
	chain(p, [(-0.6, 0, g + h - 0.30), (-0.2, -0.05, g + h - 0.62), (0.2, -0.05, g + h - 0.62), (0.6, 0, g + h - 0.24)], 0.030)


def pc_tent(pc):
	"""old sailcloth over an upturned yard, patched, smoky and tied down with whatever there was"""
	p = pc.name
	W, D, H = 1.55, 1.50, 2.05
	g = pc.ground(0, 0)
	for y in (-D, D):
		for sx in (-1, 1):
			beam(p, (sx * W * 0.98, y, pc.ground(sx * W * 0.98, y) - 0.2), (-sx * 0.16, y, g + H + 0.28), 0.085, 0.085, "timber_dark", up=(0, 1, 0))
		lashing(p, (0, y, g + H + 0.02), (0, 1, 0), 0.12)
	beam(p, (0, -D - 0.35, g + H), (0, D + 0.3, g + H), 0.11, 0.11, "timber")
	n = 12
	for sx in (-1, 1):
		bm = bmesh.new()
		rows = []
		for j in range(8):
			t = j / 7
			row = []
			for i in range(n + 1):
				u = i / n
				y = -D * 1.04 + 2.08 * D * u
				sagk = math.sin(math.pi * u) * 0.10 * math.sin(math.pi * t) + 0.05 * math.sin(u * 19 + t * 5) * t
				x = sx * (0.02 + (W + 0.05) * t - sagk)
				z = g + H + 0.05 - (H - 0.02) * t ** 0.94 - sagk * 0.4
				if j == 7:
					z = max(pc.ground(x, y) + 0.02, z + rnd(-0.02, 0.16))
				row.append(bm.verts.new((x, y, z)))
			rows.append(row)
		for j in range(7):
			for i in range(n):
				if (sx > 0 and j == 4 and i == 7) or (sx < 0 and j == 5 and i == 3):
					continue      # holes burnt in it
				f = (rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1])
				bm.faces.new(f if sx > 0 else tuple(reversed(f)))
		both = bm.copy()
		bmesh.ops.reverse_faces(both, faces=both.faces)
		kit._put(p, bm, "sail_ash", (0, 0, 0), (0, 0, 0), 0.9 if sx > 0 else 1.0, True)
		kit._put(p, both, "sail_ash", (0, 0, 0), (0, 0, 0), 0.55, True)
		for k in range(2):
			y = -0.6 + 1.1 * k
			slab(p, "sail_blood", [V(sx * (0.62 + 0.1 * k), y, g + 1.36 - 0.1 * k), V(sx * (0.98 + 0.1 * k), y, g + 0.90 - 0.1 * k)], (sx, 0, 0.7), 0.44, 0.014, 0.02, 0.9)
		for y in (-D, 0.0, D):
			q = V(sx * (W + 0.62), y, pc.ground(sx * (W + 0.62), y))
			tube(p, "rope", [V(sx * W * 0.86, y, g + 0.42), q], 0.012, n=4)
			cyl(p, "timber", 0.030, 0.26, q - V(0, 0, 0.12), n=6, rot=(0, sx * -20, 0))
	# a flap pinned back, the dark inside, a bedroll
	slab(p, "sail_ash", [V(0.05, -D - 0.03, g + H - 0.12), V(0.55, -D - 0.16, g + 1.15), V(1.18, -D - 0.12, g + 0.30)], (0.2, -1, 0.1), [0.10, 0.62, 0.52], 0.016, 0, 0.95)
	cyl(p, "knit_red", 0.15, 0.95, (-0.72, -0.4, g + 0.15), rot=(90, 0, 0), n=12, tint=0.7)


def pc_fire_pit(pc):
	"""a ring of blackened stones, a tripod with a pot, and a fire nobody ever puts out"""
	p = pc.name
	g = pc.ground(0, 0)
	for k in range(11):
		a = k * 2 * math.pi / 11
		q = around(0.78, a, pc.ground(math.cos(a) * 0.78, math.sin(a) * 0.78) + 0.05)
		sphere(p, "stone_dark" if k % 3 else "coal", 0.18, q, scale=(1.15, 0.9, 0.75), rot=(0, 0, math.degrees(a)), seg=8, rings=6, bump=0.25, smooth=False)
	cyl(p, "coal", 0.70, 0.08, (0, 0, g - 0.02), n=16)
	for k in range(6):
		a = k * math.pi / 3 + 0.3
		tube(p, "charred", [around(0.62, a, g + 0.10), around(0.05, a + 0.4, g + 0.42)], [0.085, 0.060], n=7)
	raiders.flame(p, V(0, 0, g + 0.16), 1.9, 7)
	for k in range(3):
		a = k * 2.09 + 0.5
		tube(p, "iron", [around(1.0, a, g - 0.1), V(0, 0, g + 1.95)], 0.026, n=6)
	chain(p, [(0, 0, g + 1.92), (0, 0, g + 1.45)], 0.026)
	lathe(p, "iron", [(0.0, 0.0), (0.18, 0.03), (0.26, 0.16), (0.25, 0.30), (0.21, 0.35), (0.24, 0.38), (0.20, 0.38), (0.0, 0.30)], (0, 0, g + 1.02), n=16)
	for a in (0.9, 2.6, 4.2):
		q = around(1.62, a, pc.ground(math.cos(a) * 1.62, math.sin(a) * 1.62))
		tube(p, "timber", [q + V(-math.sin(a) * 0.55, math.cos(a) * 0.55, 0.16), q + V(math.sin(a) * 0.55, -math.cos(a) * 0.55, 0.16)], 0.17, n=9, tint=0.85)


def pc_lamp_rack(pc):
	"""what they take: lamps from other people's lighthouses, hung up in a row with nothing alight in them"""
	p = pc.name
	g = pc.ground(0, 0)
	for sx in (-1, 1):
		gg = pc.ground(sx * 1.6, 0)
		stake(p, (sx * 1.6, 0, gg), 2.35, 0.13)
		beam(p, (sx * 1.6, 0.75, gg - 0.1), (sx * 1.6, 0.05, gg + 1.5), 0.09, 0.09, "timber_dark", up=(1, 0, 0))
	beam(p, (-1.95, 0, g + 2.12), (1.95, 0, g + 2.20), 0.15, 0.15, "timber_dark")
	for k, (x, s, dz) in enumerate(((-1.05, 1.9, 0.30), (-0.20, 2.6, 0.24), (0.85, 2.1, 0.36))):
		chain(p, [(x, 0, g + 2.10), (x, 0, g + 2.10 - dz)], 0.024)
		dead_lantern(p, V(x, 0, g + 2.10 - dz), s)
	# the empty hook
	tube(p, "iron", [(1.40, 0, g + 2.12), (1.40, 0, g + 1.86), (1.46, -0.04, g + 1.74), (1.54, -0.02, g + 1.80)], 0.020, n=6)
	crate_on(p, V(-1.0, 0.55, pc.ground(-1.0, 0.55)), 0.55, 12)
	barrel_on(p, (0.35, 0.60, pc.ground(0.35, 0.60)), 0.85)


def pc_firepots(pc):
	"""a stack of fire pots under a tarpaulin, keep away"""
	p = pc.name
	for k in range(9):
		a = k * 0.7
		q = V((k % 3 - 1) * 0.36, (k // 3 - 1) * 0.36, 0) if k < 9 else V(0, 0, 0)
		g = pc.ground(q.x, q.y)
		lathe(p, "clay", [(0.0, 0.0), (0.10, 0.0), (0.17, 0.10), (0.17, 0.22), (0.08, 0.31), (0.07, 0.36), (0.10, 0.38), (0.0, 0.38)], (q.x, q.y, g), n=12, tint=rnd(0.55, 0.9))
		tube(p, "rope", [(q.x, q.y, g + 0.37), (q.x + 0.05, q.y - 0.04, g + 0.47)], 0.016, n=5)
	for k in range(4):
		q = V((k % 2 - 0.5) * 0.36, (k // 2 - 0.5) * 0.36, pc.ground(0, 0) + 0.36)
		lathe(p, "clay", [(0.0, 0.0), (0.10, 0.0), (0.17, 0.10), (0.17, 0.22), (0.08, 0.31), (0.07, 0.36), (0.10, 0.38), (0.0, 0.38)], q, n=12, tint=rnd(0.55, 0.9))
	skull(p, (0.62, -0.52, pc.ground(0.62, -0.52) + 0.62), 0.85, (0.3, -1, 0))
	tube(p, "timber", [(0.62, -0.50, pc.ground(0.62, -0.5) - 0.3), (0.62, -0.50, pc.ground(0.62, -0.5) + 0.5)], 0.035, n=6)


TABLE = {"heron_light": pc_heron_light, "heron_post": pc_heron_post, "upturned": pc_upturned, "jetty_stubs": pc_jetty_stubs,
	"skull_gate": pc_skull_gate, "tent": pc_tent, "fire_pit": pc_fire_pit, "lamp_rack": pc_lamp_rack, "firepots": pc_firepots}
