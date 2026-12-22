"""The two defences of chapter 2, from their design sheets: the Anchor Mortar and the Net Caster, three levels each.
Front = -Y. The part "turret" turns to the enemy. Clean amber lamps only."""
from towers import *
import kit
from critter import barn, barn_patch, weed, Dome
from buildings import door_arch
from critter import tilt

kit.PAL.update({
	"glass_sea":  ((0.180, 0.620, 0.520), 0.15, 0.0, (0.10, 0.60, 0.48), 0.35, 0.0),
	"glass_blue": ((0.220, 0.470, 0.700), 0.15, 0.0, (0.12, 0.38, 0.62), 0.30, 0.0),
	"glass_pale": ((0.620, 0.860, 0.780), 0.12, 0.0, (0.30, 0.55, 0.48), 0.25, 0.0),
	"cloth_pale": ((0.800, 0.690, 0.480), 0.95, 0.0, None, 0, 0.0),
	"flag_navy": ((0.085, 0.095, 0.21), 0.9, 0.0, None, 0, 0.0),
	"gun_teal":  ((0.11, 0.40, 0.36), 0.55, 0.0, None, 0, 0.0),
	"float_white": ((0.82, 0.80, 0.72), 0.6, 0.0, None, 0, 0.0),
})


def anchor(p, c, u, v, s, mat="brass", r=0.05):
	"""a ship's anchor lying against a surface"""
	c, u, v = V(c), V(u).normalized(), V(v).normalized()
	n = u.cross(v).normalized()
	rt = rot_to(n)
	tube(p, mat, [c + v * 0.36 * s, c - v * 0.42 * s], [r * s, r * 1.15 * s], n=6)
	torus(p, mat, 0.10 * s, r * 0.8 * s, c + v * 0.47 * s, rot=rt, seg=12, segr=5)
	tube(p, mat, [c + v * 0.24 * s - u * 0.24 * s, c + v * 0.24 * s + u * 0.24 * s], r * 0.9 * s, n=6)
	arc = [c - v * 0.05 * s + (u * math.sin(a) * 0.40 - v * math.cos(a) * 0.40) * s for a in [math.radians(-78 + 15.6 * k) for k in range(11)]]
	tube(p, mat, arc, [r * s * (0.6 + 0.9 * math.sin(math.pi * k / 10)) for k in range(11)], n=6)
	for sg in (-1, 1):
		e = arc[0] if sg < 0 else arc[-1]
		slab(p, mat, [e - v * 0.10 * s + u * sg * 0.02 * s, e + v * 0.03 * s + u * sg * 0.03 * s, e + v * 0.15 * s - u * sg * 0.01 * s], n, [0.04 * s, 0.17 * s, 0.02 * s], r * 1.4 * s)


def wheel(p, c, r, w=0.07, teeth=16, spokes=8):
	"""the big geared handwheel, its axle along X"""
	c = V(c)
	for k in range(teeth):
		a = k * 2 * math.pi / teeth
		box(p, "brass_old", (w * 0.9, r * 0.17, r * 0.16), c + V(0, math.cos(a) * r * 1.02, math.sin(a) * r * 1.02), (math.degrees(a), 0, 0), bevel=0.008)
	torus(p, "brass_old", r * 0.90, w * 0.55, c, rot=(0, 90, 0), seg=30, segr=6)
	torus(p, "brass", r * 0.90, w * 0.22, c + V(w * 0.50, 0, 0), rot=(0, 90, 0), seg=30, segr=5)
	for k in range(spokes):
		a = k * 2 * math.pi / spokes + 0.2
		d = V(0, math.cos(a), math.sin(a))
		beam(p, c + d * r * 0.16, c + d * r * 0.84, w * 0.8, w * 0.6, "timber", up=(1, 0, 0))
	cyl(p, "brass", r * 0.22, w * 2.0, c - V(w, 0, 0), rot=(0, 90, 0), n=14, bevel=0.01)


def hanging_flag(p, a, h, w, mat="flag_navy"):
	"""the lighthouse flag on its own little gibbet"""
	a = V(a)
	cyl(p, "timber", 0.035, h, a, n=7)
	for z in (0.10, h * 0.55, h - 0.04):
		torus(p, "brass_old", 0.040, 0.012, a + V(0, 0, z), seg=10, segr=5)
	sphere(p, "brass", 0.050, a + V(0, 0, h + 0.03), seg=9, rings=7)
	b = a + V(w + 0.10, 0, h - 0.10)
	tube(p, "brass", [a + V(0, 0, h - 0.10), b], 0.017, n=6)
	sphere(p, "brass", 0.030, b, seg=7, rings=5)
	n0 = len(P(p).chunks)
	pennant(p, a + V(0.07 + w / 2, 0, h - 0.13), w, w * 1.35, mat, 0.03, False)
	# the tiny lighthouse sewn on it
	for sy in (-1, 1):
		c = a + V(0.07 + w / 2, sy * 0.045, h - 0.13 - w * 0.60)
		poly_prism(p, "cream", [(-0.17 * w, -0.32 * w), (0.17 * w, -0.32 * w), (0.10 * w, 0.14 * w), (-0.10 * w, 0.14 * w)], 0.006, c + V(0, 0.003, 0), (90, 0, 0))
		poly_prism(p, "cream", [(-0.13 * w, 0.17 * w), (0.13 * w, 0.17 * w), (0.0, 0.36 * w)], 0.006, c + V(0, 0.003, 0), (90, 0, 0))


def swag(p, a, b, sag_=0.10, mat="canvas_teal"):
	"""a drape of teal cloth hung between two points, with tassels"""
	a, b = V(a), V(b)
	n = (b - a).cross(V(0, 0, 1)).normalized()
	if n.y > 0.1 and abs(n.x) < 0.5:
		n = -n
	for k in range(4):
		pts = [a.lerp(b, t) + V(0, 0, -(0.02 + sag_ * (0.35 + 0.45 * k)) * math.sin(math.pi * t)) + n * (0.018 + 0.012 * k) for t in [i / 8 for i in range(9)]]
		tube(p, mat, pts, [0.012 + 0.020 * math.sin(math.pi * i / 8) for i in range(9)], n=6, tint=1.15 - 0.12 * k)
	for q in (a, b):
		tube(p, "brass", [q + n * 0.03, q + n * 0.03 - V(0, 0, 0.10)], [0.012, 0.022], n=6)


def rope_rail(p, pts, h=0.17):
	pts = [V(q) for q in pts]
	for q in pts:
		cyl(p, "timber", 0.026, h, q, n=7)
		for z in (0.02, h - 0.02):
			torus(p, "brass_old", 0.030, 0.011, q + V(0, 0, z), seg=9, segr=5)
		sphere(p, "brass", 0.036, q + V(0, 0, h + 0.02), seg=8, rings=6)
	for a, b in zip(pts, pts[1:]):
		rope(p, sag(a + V(0, 0, h - 0.02), b + V(0, 0, h - 0.02), 0.045, 6), 0.013)


# ------------------------------------------------------------------ Anchor Mortar
def mortar(lvl):
	"""a teal-painted mortar on an oak bed, that throws anchors"""
	reset(50 + lvl)
	b = "base"
	part(b)
	w, d = [(1.42, 1.34), (1.50, 1.40), (1.60, 1.46)][lvl - 1]
	h = [0.40, 0.52, 0.56][lvl - 1]
	stone_base(b, w + 0.22, d + 0.20, 0.12, "stone", (0, 0, 0), row=0.12, blen=0.34)
	stone_base(b, w, d, h, "stone_pale" if lvl == 3 else "stone", (0, 0, 0.08), row=h / (3 if lvl == 1 else 4), blen=0.30)
	top = 0.08 + h
	box(b, "stone_dark", (w - 0.10, d - 0.10, 0.03), (0, 0, top), bevel=0.01)
	# a flight of steps, lit windows, a mooring ring
	n = 4
	for k in range(n):
		z = top * (k + 0.5) / n
		box(b, "stone", (0.36, 0.085 * (n - k), top / n), (-w * 0.26, -d / 2 - 0.085 * (n - k) / 2 + 0.02, z), bevel=0.018, tint=rnd(0.9, 1.1))
	for sx in (-1, 1):
		box(b, "stone_pale", (0.10, 0.36, top * 0.55), (-w * 0.26 + sx * 0.23, -d / 2 - 0.15, top * 0.28), (-14, 0, 0), bevel=0.025)
	wins = [(w * 0.18,)] if lvl == 1 else [(w * 0.10,), (w * 0.34,)]
	for (x,) in wins:
		arch_window(b, (x, -d / 2 - 0.005, 0.12 + h * 0.18), 0.17, h * 0.55, 0.0)
	arch_window(b, (w / 2 + 0.005, 0.12, 0.12 + h * 0.18), 0.17, h * 0.55, math.pi / 2)
	arch_window(b, (-w / 2 - 0.005, 0.12, 0.12 + h * 0.18), 0.17, h * 0.55, -math.pi / 2)
	if lvl == 1:
		ring_pull(b, V(w * 0.40, -d / 2 - 0.02, top - 0.12), 0.075)
	if lvl >= 2:
		for x0, x1 in ((-w * 0.02, w * 0.48),):
			swag(b, (x0, -d / 2 - 0.02, top + 0.02), (x1, -d / 2 - 0.02, top + 0.02), 0.13)
		for sx in (-1, 1):
			swag(b, (sx * (w / 2 + 0.02), -d * 0.42, top + 0.02), (sx * (w / 2 + 0.02), d * 0.10, top + 0.02), 0.13)
			beam(b, (sx * w * 0.48, -d / 2 - 0.02, top + 0.03), (sx * w * 0.48, d / 2, top + 0.03), 0.07, 0.07, "timber", straps=(0.04, 0.5, 0.96))
		cyl(b, "brass", 0.075, 0.03, (w * 0.23, -d / 2 - 0.02, top + 0.02), rot=(90, 0, 0), n=16, bevel=0.006)
		anchor(b, (w * 0.23, -d / 2 - 0.058, top + 0.02), (1, 0, 0), (0, 0, 1), 0.10, "gun_teal", 0.10)
		star(b, (w * 0.05, -d / 2 - 0.10, 0.14), (0, -0.5, 1), 0.075, 0.4)
	if lvl == 3:
		for sx in (-1, 1):
			for sy in (-1, 1):
				q = V(sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), 0.04)
				lathe(b, "stone_pale", [(0.19, 0.0), (0.17, 0.10), (0.125, h + 0.02), (0.14, h + 0.06), (0.0, h + 0.06)], q, n=4, rot=(0, 0, 45), smooth=False)
				for z in (0.05, h * 0.92):
					lathe(b, "brass_old", [(0.20 - 0.075 * z / h, z), (0.205 - 0.075 * z / h, z + 0.06), (0.18 - 0.075 * z / h, z + 0.065)], q, n=4, rot=(0, 0, 45), smooth=False)
				if sy < 0:
					foot_lantern(b, q + V(0, 0, h + 0.05), 1.30)
				else:
					sphere(b, "brass", 0.06, q + V(0, 0, h + 0.10), seg=9, rings=7)
	m = 0.07
	x0, x1, y0, y1 = -w / 2 + m, w / 2 - m, -d / 2 + m, d / 2 - m
	rope_rail(b, [(-w * 0.04, y0, top), (w * 0.18, y0, top), (x1, y0, top), (x1, y0 + (y1 - y0) * 0.33, top), (x1, y1 * 0.6, top)])
	rope_rail(b, [(-w * 0.46, y0, top), (x0, y0 + (y1 - y0) * 0.35, top), (x0, y1 * 0.6, top)])
	barn_patch(b, Dome((-0.02, -d / 2 - 0.08, 0.10), (0.12, 0.06, 0.07)), (0, -0.4, 1), 5, 0.055, 0.4)
	# the lamp on its iron arm, and the flag
	a = V(-w / 2 + 0.10, d * 0.10, top)
	beam(b, a, a + V(0, 0, 0.62), 0.065, 0.065, "timber", up=(0, 1, 0), straps=(0.08, 0.9))
	beam(b, a + V(0.03, 0, 0.60), a + V(-0.22, -0.02, 0.62), 0.05, 0.055, "brass_old")
	hang(b, a + V(-0.12, -0.02, 0.60), (-1, 0, 0), 0.07, 1.15, 0.02)
	hanging_flag(b, V(w / 2 - 0.16, d / 2 - 0.14, top), [1.00, 1.08, 1.16][lvl - 1], [0.30, 0.32, 0.36][lvl - 1])
	# what turns: the bed, the barrel, the gear and its crank
	t = "turret"
	part(t, pivot=(0, 0, top))
	s = [0.92, 1.0, 1.10][lvl - 1]
	n0 = len(P(t).chunks)
	cyl(t, "timber_dark", 0.50, 0.07, (0, 0.02, 0.02), n=18, smooth=False)
	torus(t, "brass_old", 0.50, 0.022, (0, 0.02, 0.06), seg=26, segr=5)
	for sx in (-1, 1):
		beam(t, (sx * 0.33, -0.40, 0.08), (sx * 0.31, 0.02, 0.56), 0.11, 0.12, "timber", up=(1, 0, 0), straps=(0.10, 0.9))
		beam(t, (sx * 0.33, 0.46, 0.08), (sx * 0.31, 0.06, 0.58), 0.11, 0.12, "timber", up=(1, 0, 0), straps=(0.10, 0.9))
		beam(t, (sx * 0.34, -0.46, 0.10), (sx * 0.34, 0.50, 0.10), 0.12, 0.10, "timber", straps=(0.05, 0.5, 0.95))
		torus(t, "brass_old", 0.10, 0.040, (sx * 0.33, 0.04, 0.63), rot=(0, 90, 0), seg=16, segr=6)
	for y in (-0.36, 0.42):
		beam(t, (-0.36, y, 0.20), (0.36, y, 0.20), 0.09, 0.09, "timber_dark")
	cyl(t, "brass", 0.058, 0.92, (-0.44, 0.04, 0.63), rot=(0, 90, 0), n=12)
	# the barrel, leaning towards the enemy
	n1 = len(P(t).chunks)
	lathe(t, "gun_teal", [(0.0, -0.36), (0.15, -0.35), (0.235, -0.28), (0.270, -0.14), (0.272, 0.10), (0.285, 0.38), (0.300, 0.46)], n=28)
	lathe(t, "brass_dull" if "brass_dull" in kit.PAL else "brass", [(0.300, 0.42), (0.350, 0.45), (0.365, 0.52), (0.350, 0.585), (0.300, 0.60), (0.248, 0.575), (0.235, 0.50)], n=30, smooth=False)
	lathe(t, "bronze", [(0.240, 0.56), (0.215, 0.20), (0.195, 0.02), (0.0, 0.0)], n=24)
	for z, r in ((-0.24, 0.255), (0.02, 0.284), (0.33, 0.294)):
		lathe(t, "brass_old", [(r - 0.01, z - 0.030), (r + 0.016, z - 0.024), (r + 0.016, z + 0.024), (r - 0.01, z + 0.030)], n=28, smooth=False)
		for k in range(12):
			sphere(t, "brass", 0.015, around(r + 0.018, k * math.pi / 6 + z, z), seg=6, rings=4)
	for k in range(14):
		sphere(t, "brass_old", 0.017, around(0.362, k * 2 * math.pi / 14, 0.52), seg=6, rings=4)
	# anchors on its sides, its own anchor ready in the mouth
	for a_ in (math.pi * 0.5 + 0.0, -math.pi * 0.5):
		q = around(0.302, a_, 0.18)
		anchor(t, q, (-math.sin(a_), math.cos(a_), 0), (0, 0, 1), 0.25, "brass", 0.06)
	anchor(t, (0, 0, 0.44), (1, 0, 0), (0, 0, -1), 0.42, "iron" if lvl == 1 else "steel", 0.085)
	Mb = Matrix.Translation(V(0, 0.04, 0.66)) @ Euler((math.radians(38), 0, 0)).to_matrix().to_4x4()
	for bm, _, _ in P(t).chunks[n1:]:
		bmesh.ops.transform(bm, matrix=Mb, verts=bm.verts)
	wheel(t, (0.50, 0.12, 0.50), 0.30, 0.065, 16, 8)
	beam(t, (0.58, 0.12, 0.50), (0.60, 0.02, 0.24), 0.045, 0.045, "iron", up=(1, 0, 0))
	tube(t, "brass", [(0.60, 0.02, 0.24), (0.78, 0.02, 0.24)], 0.030, n=8)
	for sx in (0.42, 0.60):
		beam(t, (sx, 0.12, 0.03), (sx, 0.12, 0.44), 0.06, 0.08, "timber", up=(1, 0, 0))
	# the rope drum behind, with the hoist line
	cyl(t, "rope", 0.105, 0.34, (-0.17, 0.44, 0.40), rot=(0, 90, 0), n=16)
	for k in range(7):
		torus(t, "rope", 0.108, 0.022, (-0.15 + 0.05 * k, 0.44, 0.40), rot=(0, 90, 0), seg=16, segr=5, tint=rnd(0.85, 1.12))
	for x in (-0.20, 0.20):
		cyl(t, "brass_old", 0.150, 0.03, (x - 0.015, 0.44, 0.40), rot=(0, 90, 0), n=18, bevel=0.006)
	tilt(t, n0, (0, 0, top), (0, 0, 0))
	for bm, _, _ in P(t).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Matrix.Translation(V(0, 0, top)) @ Matrix.Scale(s, 4) @ Matrix.Translation(V(0, 0, -top)), verts=bm.verts)
	marker("muzzle", (0, -0.36 * s, top + 1.14 * s), t)
	export("mortar_%d" % lvl)


# ------------------------------------------------------------------ Net Caster
def net(lvl):
	"""a long gun that throws a weighted net, on a timber-legged platform with its own lamp room"""
	reset(60 + lvl)
	b = "base"
	part(b)
	R0 = [0.84, 0.88, 0.94][lvl - 1]
	stone_ring(b, R0, 0, 0.20, "stone", r1=R0 - 0.03, row=0.20, blen=0.36, depth=0.26, jitter=0.02, bevel=0.035, top_cap=True)
	stone_ring(b, R0 - 0.16, 0.18, 0.32, "stone", r1=R0 - 0.20, row=0.14, blen=0.30, depth=0.30, jitter=0.02, bevel=0.03, top_cap=True)
	n = 6 if lvl < 3 else 8
	for k in range(4 if lvl == 1 else n):
		a = k * 2 * math.pi / (4 if lvl == 1 else n) - math.pi / 2 + 0.38
		n0 = len(P(b).chunks)
		box(b, "brass_old", (0.13, 0.10, 0.22), (0, 0, 0.12), bevel=0.018)
		box(b, "brass_old", (0.13, 0.16, 0.05), (0, 0.05, 0.225), bevel=0.014)
		sphere(b, "brass", 0.030, (0, -0.055, 0.12), seg=8, rings=6)
		M = Matrix.Translation(around(R0 + 0.005, a, 0)) @ Euler((0, 0, a + math.pi / 2)).to_matrix().to_4x4()
		for bm, _, _ in P(b).chunks[n0:]:
			bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	H = [0.60, 0.70, 0.78][lvl - 1]
	stone_ring(b, R0 - 0.36, 0.30, 0.30 + H, "stone_pale" if lvl == 3 else "stone", r1=R0 - 0.42, row=0.15, blen=0.26, depth=0.20, jitter=0.015, bevel=0.025, top_cap=True)
	z = 0.30 + H
	dr = [0.72, 0.76, 0.82][lvl - 1]
	for k in range(6):
		a = k * math.pi / 3 - math.pi / 2 + math.pi / 6
		beam(b, around(R0 - 0.18, a, 0.28), around(dr - 0.14, a, z + 0.02), 0.145, 0.145, "timber", up=(math.cos(a), math.sin(a), 0), straps=(0.28, 0.72) if lvl > 1 else (0.5,))
	pennant(b, V(0, -(R0 - 0.30), z - 0.02), 0.26, 0.50)
	if lvl >= 2:
		for a in (math.pi * 0.16, math.pi * 0.84):
			pennant(b, around(R0 - 0.31, a, z - 0.02), 0.22, 0.42, rot=a + math.pi / 2)
	z = deck(b, dr, z, 8, 0.11, "plank_teal" if lvl > 1 else "timber")
	posts = [around(dr - 0.05, i * math.pi / 4 + math.pi / 8, z) for i in range(8)]
	rope_rail(b, posts + [posts[0]], 0.19)
	# a net of floats slung underneath, kelp and barnacles
	c = around(R0 - 0.22, -math.pi / 2 + 0.95, z - 0.36)
	for k, (dx, dz, r) in enumerate(((-0.06, 0.02, 0.085), (0.07, 0.0, 0.090), (0.0, 0.13, 0.075))):
		q = c + V(dx, 0, dz)
		lathe(b, "float_white", [(0.0, -r), (r * 0.7, -r * 0.7), (r, 0.0), (r * 0.7, r * 0.7), (0.0, r)], q, n=14)
		torus(b, "canvas_teal", r * 0.99, r * 0.22, q, rot=(20 + 30 * k, 20, 0), seg=16, segr=5)
	for k in range(7):
		a = k * 2 * math.pi / 7
		tube(b, "rope", [c + V(math.cos(a) * 0.05, math.sin(a) * 0.05, 0.36), c + around(0.15, a, 0.12), c + around(0.14, a, -0.04), c + V(0, 0, -0.12)], 0.010, n=4)
	for zz in (0.16, 0.04, -0.05):
		torus(b, "rope", 0.155 if zz > 0 else 0.13, 0.010, c + V(0, 0, zz), seg=14, segr=4)
	weed(b, around(R0 - 0.26, math.pi * 1.12, z - 0.10), 0.45, 4, (-0.05, -0.05, 0), 0.10)
	barn_patch(b, Dome(around(R0 - 0.08, -2.2, 0.24), (0.12, 0.12, 0.08)), (0, -0.3, 1), 6, 0.06, 0.4)
	if lvl == 3:
		for a in (-math.pi / 2 - 0.55, -math.pi / 2 + 0.55):
			foot_lantern(b, around(R0 - 0.10, a, 0.20), 1.15)
	# everything on the deck turns together
	t = "turret"
	part(t, pivot=(0, 0, z))
	s = [0.92, 1.0, 1.08][lvl - 1]
	n0 = len(P(t).chunks)
	cyl(t, "timber_dark", 0.55, 0.045, (0, 0, 0.0), n=18, smooth=False)
	torus(t, "brass_old", 0.55, 0.018, (0, 0, 0.035), seg=26, segr=5)
	# lamp room at the back
	L0 = V(0, 0.30, 0.03)
	for k in range(4):
		a = k * math.pi / 2 + math.pi / 4
		beam(t, L0 + around(0.27, a, 0), L0 + around(0.20, a, 0.46), 0.085, 0.085, "timber", up=(math.cos(a), math.sin(a), 0))
	lathe(t, "stone", [(0.21, 0.0), (0.17, 0.46)], L0, n=8, rot=(0, 0, 22.5), smooth=False)
	lathe(t, "brass_old", [(0.17, 0.44), (0.255, 0.45), (0.260, 0.53), (0.20, 0.55), (0.0, 0.55)], L0, n=20, smooth=False)
	lathe(t, "glass", [(0.185, 0.54), (0.185, 0.80)], L0, n=12, smooth=False)
	sphere(t, "lens_hot", 0.10, L0 + V(0, 0, 0.67), seg=10, rings=8)
	for k in range(8):
		a = k * math.pi / 4
		tube(t, "brass", [L0 + around(0.196, a, 0.54), L0 + around(0.196, a, 0.81)], 0.014, n=5)
	for zz in (0.61, 0.73):
		torus(t, "brass", 0.197, 0.010, L0 + V(0, 0, zz), seg=18, segr=4)
	lathe(t, "gun_teal", [(0.300, 0.80), (0.285, 0.83), (0.19, 0.91), (0.10, 0.96)], L0, n=10, smooth=False)
	for k in range(10):
		a = k * math.pi / 5 + math.pi / 10
		tube(t, "brass_old", [L0 + around(0.302, a, 0.80), L0 + around(0.20, a, 0.92), L0 + around(0.10, a, 0.975)], 0.016, n=5)
	lathe(t, "brass", [(0.115, 0.95), (0.12, 0.98), (0.09, 1.02), (0.03, 1.05), (0.0, 1.05)], L0, n=14, smooth=False)
	torus(t, "brass", 0.050, 0.016, L0 + V(0, 0, 1.10), rot=(90, 0, 0), seg=14, segr=6)
	# winch
	w0 = V(-0.20, -0.16, 0.20)
	cyl(t, "rope", 0.10, 0.28, w0 - V(0.14, 0, 0), rot=(0, 90, 0), n=16)
	for k in range(6):
		torus(t, "rope", 0.104, 0.024, w0 + V(-0.115 + 0.046 * k, 0, 0), rot=(0, 90, 0), seg=16, segr=5, tint=rnd(0.85, 1.12))
	for x in (-0.165, 0.165):
		cyl(t, "brass_old", 0.145, 0.03, w0 + V(x - 0.015, 0, 0), rot=(0, 90, 0), n=18, bevel=0.006)
		beam(t, w0 + V(x, 0.10, -0.17), w0 + V(x, 0, 0), 0.04, 0.05, "brass", up=(1, 0, 0))
		beam(t, w0 + V(x, -0.10, -0.17), w0 + V(x, 0, 0), 0.04, 0.05, "brass", up=(1, 0, 0))
	# the gun: a long timber stock on a brass fork, its bell mouth full of net
	g0, d = V(0.10, 0.02, 0.62), V(0, -1, 0.42).normalized()
	for sx in (-1, 1):
		beam(t, (0.10 + sx * 0.11, -0.10, 0.02), (0.10 + sx * 0.09, -0.10, 0.60), 0.07, 0.10, "timber", up=(1, 0, 0), straps=(0.85,))
		cyl(t, "brass", 0.055, 0.05, (0.10 + sx * 0.125 - 0.025, -0.10, 0.655), rot=(0, 90, 0), n=12, bevel=0.008)
	beam(t, g0 - d * 0.30, g0 + d * 0.52, 0.13, 0.14, "timber", straps=(0.05, 0.42, 0.95))
	rt = rot_to(d)
	m = g0 + d * 0.48
	lathe(t, "gun_teal", [(0.095, 0.0), (0.115, 0.06), (0.150, 0.26), (0.175, 0.36)], m, n=18, rot=rt)
	lathe(t, "brass_old", [(0.10, 0.02), (0.128, 0.03), (0.128, 0.08), (0.11, 0.09)], m, n=18, rot=rt, smooth=False)
	lathe(t, "brass", [(0.165, 0.32), (0.200, 0.335), (0.206, 0.40), (0.185, 0.415), (0.150, 0.41), (0.12, 0.20), (0.0, 0.18)], m, n=20, rot=rt, smooth=False)
	Mx = Euler(tuple(math.radians(q) for q in rt)).to_matrix() if not isinstance(rt, Matrix) else rt
	mouth = m + d * 0.42
	sd = V(1, 0, 0)
	up = sd.cross(d).normalized()
	if up.z < 0:
		up = -up
	for k in range(8):
		a = k * math.pi / 4
		o = sd * math.cos(a) + up * math.sin(a)
		tube(t, "rope", [mouth + o * 0.185, mouth + o * 0.12 + d * 0.05, mouth + d * 0.075], 0.011, n=4)
	for r, q in ((0.13, 0.045), (0.07, 0.066)):
		tube(t, "rope", [mouth + d * q + (sd * math.cos(a) + up * math.sin(a)) * r for a in [i * math.pi / 8 for i in range(17)]], 0.010, n=4)
	for k in range(3 if lvl < 3 else 5):
		a = -math.pi / 2 + (k - (1 if lvl < 3 else 2)) * 0.8
		q = mouth + (sd * math.cos(a) + up * math.sin(a)) * 0.20
		rope(t, [q, q - V(0, 0, 0.11)], 0.010)
		sphere(t, "brass", 0.036, q - V(0, 0, 0.14), seg=8, rings=6)
	rope(t, sag(w0 + V(0.05, -0.02, 0.10), g0 + d * 0.10 - V(0, 0, 0.07), 0.05, 6), 0.013)
	tilt(t, n0, (0, 0, z), (0, 0, 0))
	for bm, _, _ in P(t).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Matrix.Translation(V(0, 0, z)) @ Matrix.Scale(s, 4) @ Matrix.Translation(V(0, 0, -z)), verts=bm.verts)
	marker("muzzle", tuple(V(0, 0, z) + (mouth + d * 0.1) * s), t)
	export("net_%d" % lvl)


# ------------------------------------------------------------------ what they throw, and the masterwork's pennant
def anchor_shot():
	reset(70)
	part("base")
	anchor("base", (0, 0, 0), (1, 0, 0), (0, 0, -1), 0.95, "iron", 0.085)
	rope("base", [(0, 0, -0.50), (0.05, 0.02, -0.72), (-0.03, 0.0, -0.95), (0.04, 0.0, -1.15)], 0.028)
	export("anchor_shot")


def net_ball():
	reset(71)
	part("base")
	for k in range(6):
		torus("base", "rope", 0.17, 0.020, (0, 0, 0), rot=(30 * k, 60 * k, 20 * k), seg=14, segr=4)
	for k in range(6):
		a = k * math.pi / 3
		sphere("base", "brass", 0.045, (math.cos(a) * 0.20, math.sin(a) * 0.20, 0.08 * (-1) ** k), seg=8, rings=6)
	export("net_ball")


def net_drape():
	"""a net fallen over something about a metre across: a diamond mesh that sags between its knots, with brass weights round the hem"""
	reset(72)
	part("base")
	n = 13
	prof = [(0.03, 0.99), (0.26, 0.955), (0.46, 0.86), (0.62, 0.70), (0.72, 0.50), (0.78, 0.28), (0.88, 0.06), (0.98, 0.02)]
	ph = [rnd(0, 6.28) for _ in range(4)]
	def at(a, j):
		r, z = prof[j]
		w = 1 + 0.07 * math.sin(a * 3 + ph[0]) * j / 7 + 0.05 * math.sin(a * 5 + ph[1]) * j / 7
		return V(math.cos(a) * r * w, math.sin(a) * r * w, max(0.015, z - (0.05 * math.sin(a * 4 + ph[2]) if 2 < j < 6 else 0)))
	for k in range(n):
		for sg in (-1, 1):
			a = k * 2 * math.pi / n
			tube("base", "rope", [at(a + sg * 0.5 * j * 2 * math.pi / n, j) for j in range(8)], 0.0095, n=3)
		q = at((k + 0.5 * 7) * 2 * math.pi / n, 7)
		if k % 2 == 0:
			sphere("base", "brass", 0.045, q + V(0, 0, 0.03), seg=8, rings=6)
	tube("base", "rope", [at(i * math.pi / 20, 7) for i in range(41)], 0.014, n=4)
	export("net_drape")


def master_flag():
	"""a gilded pennant on a brass staff: this one is a masterwork"""
	reset(73)
	p = "base"
	part(p)
	lathe(p, "brass_old", [(0.09, 0.0), (0.09, 0.04), (0.05, 0.09), (0.0, 0.09)], n=12, smooth=False)
	cyl(p, "brass", 0.026, 1.30, (0, 0, 0.05), n=8)
	star(p, (0, 0, 1.44), (0, -1, 0.1), 0.13, 0.0)
	sphere(p, "brass", 0.045, (0, 0, 1.35), seg=9, rings=7)
	part("flag", pivot=(0, 0, 1.2))
	pts = [(0.02 + 0.62 * t, 0.05 * math.sin(t * 7.0) * t, 1.20 - 0.05 * t) for t in [i / 8 for i in range(9)]]
	wd = [0.30 * (1 - 0.86 * t) + 0.02 for t in [i / 8 for i in range(9)]]
	slab("flag", "canvas_teal", pts, (0, 1, 0), wd, 0.022)
	for sg in (-1, 1):
		tube("flag", "brass", [(q[0], q[1], q[2] + sg * w / 2) for q, w in zip(pts, wd)], 0.013, n=5)
	export("master_flag")


def ware_buckets():
	"""three oak fire buckets, full, and a rope"""
	reset(75)
	p = "base"
	part(p)
	for x, y, k in ((-0.30, 0.05, 0), (0.30, 0.10, 1), (0.02, -0.28, 2)):
		lathe(p, "timber", [(0.0, 0.0), (0.155, 0.0), (0.205, 0.36), (0.185, 0.36), (0.165, 0.30), (0.0, 0.30)], (x, y, 0.0), n=14, smooth=False)
		cyl(p, "canvas_teal", 0.172, 0.01, (x, y, 0.315), n=14)
		for z, r in ((0.06, 0.168), (0.28, 0.198)):
			torus(p, "brass_old", r, 0.014, (x, y, z), seg=18, segr=4)
		tube(p, "rope", [(x - 0.195, y, 0.34), (x - 0.13, y, 0.50), (x, y, 0.55), (x + 0.13, y, 0.50), (x + 0.195, y, 0.34)], 0.016, n=5)
	for k in range(3):
		torus(p, "rope", 0.15 - 0.02 * (k % 2), 0.028, (0.48, -0.30, 0.03 + 0.045 * k), seg=16, segr=5, tint=rnd(0.85, 1.1))
	export("ware_buckets")


def ware_anchors():
	"""a heap of anchors for the mortar"""
	reset(76)
	p = "base"
	part(p)
	for c, u, v in (((-0.18, 0.12, 0.10), (1, 0.2, 0), (0.1, 0.3, 0.95)), ((0.20, 0.05, 0.12), (0.9, -0.4, 0.1), (-0.25, 0.1, 0.95)), ((0.02, -0.24, 0.07), (0.8, 0.5, 0), (0.5, -0.75, 0.25))):
		u_ = V(u).normalized()
		v_ = (V(v) - u_ * V(v).dot(u_)).normalized()
		anchor(p, V(c) + v_ * 0.36, u_, v_, 0.92, "steel" if c[0] > 0 else "iron", 0.085)
	chain_pts = [(-0.55, -0.20, 0.03), (-0.30, -0.42, 0.03), (0.05, -0.50, 0.03), (0.42, -0.36, 0.03)]
	from critter import chain
	chain(p, chain_pts, 0.040, 0.013)
	export("ware_anchors")


def ware_polish():
	"""tins of lens polish, a chamois, and a lens to try it on"""
	reset(77)
	p = "base"
	part(p)
	for x, y, z, r in ((-0.26, 0.10, 0.0, 0.17), (-0.24, 0.12, 0.17, 0.17), (-0.38, -0.20, 0.0, 0.14)):
		cyl(p, "canvas_teal", r, 0.13, (x, y, z), n=22, smooth=False)
		cyl(p, "brass", r * 1.04, 0.045, (x, y, z + 0.115), n=22, smooth=False)
		torus(p, "brass", r * 1.02, 0.012, (x, y, z + 0.012), seg=22, segr=4)
	torus(p, "brass", 0.27, 0.035, (0.22, 0.10, 0.32), rot=(74, 0, 14), seg=30, segr=7)
	for k, r in enumerate((0.25, 0.19, 0.13, 0.07)):
		cyl(p, "glass_pale", r, 0.02 + 0.016 * k, (0.22 + 0.004 * k, 0.09 - 0.014 * k, 0.32 - 0.002 * k), rot=(74, 0, 14), n=26)
	box(p, "timber", (0.34, 0.16, 0.06), (0.22, 0.12, 0.03), (0, 0, 14), bevel=0.012)
	pts = [(-0.10 + 0.10 * i, -0.34 + 0.04 * math.sin(i * 2.0), 0.03 + 0.03 * math.sin(i * 1.4) ** 2) for i in range(7)]
	slab(p, "cloth_pale", pts, (0, 0, 1), 0.26, 0.022)
	export("ware_polish")


def ware_cullet():
	"""a crate of sea glass, picked over and washed"""
	reset(78)
	p = "base"
	part(p)
	for sy in (-1, 1):
		for k in range(3):
			box(p, "timber", (0.92, 0.05, 0.13), (0, sy * 0.31, 0.09 + 0.15 * k), (0, rnd(-1, 1), 0), bevel=0.012, tint=rnd(0.85, 1.1))
	for sx in (-1, 1):
		for k in range(3):
			box(p, "timber", (0.05, 0.60, 0.13), (sx * 0.44, 0, 0.09 + 0.15 * k), bevel=0.012, tint=rnd(0.8, 1.05))
		for sy in (-1, 1):
			box(p, "brass_old", (0.09, 0.09, 0.50), (sx * 0.44, sy * 0.30, 0.25), bevel=0.012)
	box(p, "timber", (0.88, 0.60, 0.05), (0, 0, 0.03), bevel=0)
	box(p, "timber", (0.86, 0.58, 0.05), (0, 0, 0.30), bevel=0, tint=0.5)
	for k in range(46):
		x, y = rnd(-0.38, 0.38), rnd(-0.25, 0.25)
		z = 0.37 + 0.16 * (1 - (x / 0.42) ** 2) * (1 - (y / 0.30) ** 2) * rnd(0.4, 1.0)
		sphere(p, ["glass_pale", "glass_sea", "glass_blue"][k % 3], rnd(0.055, 0.085), (x, y, z), scale=(1.15, 0.85, 0.55), rot=(rnd(-40, 40), rnd(-40, 40), rnd(0, 180)), seg=8, rings=5, smooth=k % 2 == 0)
	export("ware_cullet")


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for fn in (anchor_shot, net_ball, net_drape, master_flag, ware_buckets, ware_anchors, ware_polish, ware_cullet):
		if "all" in which or fn.__name__ in which:
			fn()
	for name, fn in (("mortar", mortar), ("net", net)):
		for l in range(1, 4):
			if "all" in which or name in which or "%s_%d" % (name, l) in which:
				fn(l)
