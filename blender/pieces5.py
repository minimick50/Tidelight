"""Set pieces for the islands of the last two chapters, built from the pictures: things every one of them has (docks, rope fences,
boarded walls, brass corners, snow, ice), and then each island's own. Front = -Y, towards the camera."""
from kit import *
import kit
from critter import *
import critter
from skin import *
from towers import beam, bolt, wave, lashing, around
from people import lantern_big
X = None

kit.PAL.update({
	"snow_pack":  ((0.70, 0.76, 0.86), 0.92, 0.0, None, 0, 0.0),
	"timber_red": ((0.500, 0.085, 0.065), 0.85, 0.0, None, 0, 0.0),
	"gable_red":  ((0.300, 0.050, 0.045), 0.88, 0.0, None, 0, 0.0),
	"paint_cream": ((0.820, 0.740, 0.560), 0.80, 0.0, None, 0, 0.0),
	"glass_cold": ((0.150, 0.215, 0.260), 0.10, 0.4, None, 0, 0.0),
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
	"timber_gold": ((0.56, 0.365, 0.150), 0.85, 0.0, None, 0, 0.0),
	"scroll":     ((0.800, 0.690, 0.480), 0.92, 0.0, None, 0, 0.0),
})


def snow_on():
	return X is not None and X.LVL.pal == "ice"


# ------------------------------------------------------------------ things they all have
def capped_post(p, x, y, z0, h, r=0.12, rope_at=0.62, cap=True, turns=4, wet=False):
	"""a round post with rope wound about it and a brass cap"""
	cyl(p, "timber_dark" if wet else "timber", r, h, (x, y, z0), r2=r * 0.92, n=10, tint=rnd(0.80, 1.08))
	if cap:
		lathe(p, "brass", [(r * 0.98, 0.0), (r * 1.20, 0.01), (r * 1.22, r * 0.75), (r * 1.0, r * 1.05), (0.0, r * 1.25)], (x, y, z0 + h - r * 0.35), n=10, smooth=False, tint=rnd(0.9, 1.05))
	for k in range(turns):
		torus(p, "rope", r * 1.10, r * 0.21, (x, y, z0 + h * rope_at + (k - turns / 2) * r * 0.36), seg=12, segr=5, tint=rnd(0.85, 1.1))
	return V(x, y, z0 + h * rope_at)


def flat_wedge(p, mat, r0, r1, a0, a1, th, c, tint=None, bev=0.018):
	"""one paving stone of a ring, lying flat"""
	n = max(1, int((a1 - a0) * r1 / 0.35))
	pts = [(math.cos(a0 + (a1 - a0) * k / n) * r1, math.sin(a0 + (a1 - a0) * k / n) * r1) for k in range(n + 1)]
	pts += [(math.cos(a1 + (a0 - a1) * k / n) * r0, math.sin(a1 + (a0 - a1) * k / n) * r0) for k in range(n + 1)] if r0 > 0.02 else [(0, 0)]
	poly_prism(p, mat, pts, th, V(c) - V(0, 0, th), bevel=bev, tint=rnd(0.80, 1.14) if tint is None else tint)


def rope_run(p, tops, drop=0.22, r=0.028):
	for a, b in zip(tops, tops[1:]):
		rope(p, sag(a, b, drop, 8), r)


def pc_rope_fence(pc):
	"""a low fence of posts and rope along the edge of a terrace"""
	L = pc.len
	n = max(2, int(round(L / 1.5)) + 1)
	tops = []
	for i in range(n):
		x = (i / (n - 1) - 0.5) * L
		g = pc.ground(x, 0)
		tops.append(capped_post(pc.name, x, 0, g - 0.35, 1.12, 0.095, 0.74))
	rope_run(pc.name, tops, 0.26)


def pc_dock(pc):
	"""a stout landing stage on roped piles, with steps down at the end"""
	p = pc.name
	W, L = 2.5, 6.0
	z = 0.80 - pc.y
	for xx in (-0.95, 0, 0.95):
		beam(p, (xx, L / 2, z - 0.14), (xx, -L / 2, z - 0.14), 0.17, 0.18, "timber_dark")
	n = int(L / 0.27)
	for i in range(n):
		y = -L / 2 + (i + 0.5) * L / n
		box(p, "timber" if i % 3 else "wood", (W + rnd(-0.05, 0.05), L / n * 0.93, 0.085), (rnd(-0.02, 0.02), y, z + rnd(-0.01, 0.01)), (rnd(-0.8, 0.8), rnd(-0.6, 0.6), rnd(-1, 1)), bevel=0.014, tint=rnd(0.74, 1.12))
	for sx in (-1, 1):
		beam(p, (sx * W / 2, L / 2, z - 0.10), (sx * W / 2, -L / 2, z - 0.10), 0.12, 0.24, "timber", tint=0.85) if False else beam(p, (sx * W / 2, L / 2, z - 0.10), (sx * W / 2, -L / 2, z - 0.10), 0.12, 0.24, "timber")
		tops = []
		for yy in (-L / 2 + 0.15, -0.7, L / 2 - 0.35):
			g = pc.ground(sx * (W / 2 + 0.05), yy)
			tops.append(capped_post(p, sx * (W / 2 + 0.05), yy, g - 0.5, z - g + 1.35, 0.155, 1.0 - 0.42 / (z - g + 1.35), wet=False))
			for k in range(6):
				a = rnd(0, 6.28)
				barn(p, V(sx * (W / 2 + 0.05), yy, -pc.y + rnd(-0.3, 0.2)) + around(0.15, a, 0), (math.cos(a), math.sin(a), 0), rnd(0.035, 0.06), n=6)
		if sx < 0:
			rope_run(p, tops, 0.34, 0.034)
	for k in range(2):
		box(p, "timber", (W * 0.8, 0.34, 0.10), (0, -L / 2 - 0.20 - 0.30 * k, z - 0.20 * (k + 1)), bevel=0.016)
	torus(p, "rope", 0.24, 0.045, (0.75, -L / 2 + 0.95, z + 0.08), seg=18, segr=6)
	torus(p, "rope", 0.19, 0.045, (0.75, -L / 2 + 0.95, z + 0.16), seg=16, segr=6)


def brass_corner(p, c, s=(0.30, 0.30, 0.34), rot=0.0):
	"""a riveted brass box over the end of a timber"""
	c = V(c)
	box(p, "brass_old", s, c, (0, 0, rot), bevel=0.03, tint=rnd(1.05, 1.25))
	a = math.radians(rot)
	for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
		n = V(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), 0)
		sphere(p, "brass", min(s) * 0.12, c + n * ((s[0] if u else s[1]) / 2 + 0.005), seg=6, rings=4)


def board_wall(p, a, b, z0, z1, mat="timber_red", holes=(), w=0.24, th=0.10, top=None, tints=(0.78, 1.16)):
	"""upright boards from a to b (x, y), leaving out the holes [(from, to, z from, z to)] along it. top(t) = height at t instead of z1"""
	a, b = V(a[0], a[1], 0), V(b[0], b[1], 0)
	L = (b - a).length
	d = (b - a) / L
	yaw = math.degrees(math.atan2(d.y, d.x))
	n = max(2, int(round(L / w)))
	for i in range(n):
		t = (i + 0.5) * L / n
		zz = top(t) if top else z1
		bits = [(z0, zz)]
		for h0, h1, lo, hi in holes:
			if h0 - L / n * 0.3 < t < h1 + L / n * 0.3:
				bits = [q for s0, s1 in bits for q in ((s0, min(s1, lo)), (max(s0, hi), s1)) if q[1] - q[0] > 0.04]
		for s0, s1 in bits:
			c = a + d * t
			box(p, mat, (L / n * 0.965, th + rnd(-0.012, 0.012), s1 - s0), (c.x, c.y, (s0 + s1) / 2), (0, 0, yaw), bevel=0.012, tint=rnd(*tints))


def sash(p, c, n, w, h, glass="window", frame="timber_gold", bars=(1, 2), sill=True, th=0.12):
	"""a window in a wall facing n: panes, bars and a frame round them"""
	c, n = V(c), V(n).normalized()
	s = V(-n.y, n.x, 0)
	yaw = math.degrees(math.atan2(s.y, s.x))
	box(p, glass, (w, 0.03, h), c + n * 0.01, (0, 0, yaw), bevel=0.0)
	for k in range(bars[0] + 2):
		x = (k / (bars[0] + 1) - 0.5) * w
		e = k in (0, bars[0] + 1)
		box(p, frame, (0.09 if e else 0.04, th if e else 0.07, h + 0.10), c + s * x + n * 0.03, (0, 0, yaw), bevel=0.01)
	for k in range(bars[1] + 2):
		z = (k / (bars[1] + 1) - 0.5) * h
		e = k in (0, bars[1] + 1)
		box(p, frame, (w + (0.16 if e else 0.0), th if e else 0.07, 0.09 if e else 0.04), c + n * 0.03 + V(0, 0, z), (0, 0, yaw), bevel=0.01)
	if sill:
		box(p, frame, (w + 0.28, 0.24, 0.07), c + n * 0.09 + V(0, 0, -h / 2 - 0.07), (0, 0, yaw), bevel=0.014)
		if snow_on():
			drift(p, lambda u, v: (c + s * (u - 0.5) * (w + 0.24) + n * (0.02 + 0.20 * v) + V(0, 0, -h / 2 - 0.03), V(0, 0, 1)), 8, 4, 0.10)


def porthole(p, c, n, r, glass="window"):
	"""a round window in a riveted brass ring"""
	c, n = V(c), V(n).normalized()
	rot = rot_to(n)
	cyl(p, glass, r * 0.84, 0.03, c - n * 0.0, n=20, rot=rot)
	torus(p, "brass", r, r * 0.17, c + n * 0.03, rot=rot, seg=24, segr=6, smooth=False)
	s = n.cross(V(0, 0, 1)).normalized()
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		sphere(p, "brass_old", r * 0.075, c + n * (0.03 + r * 0.17) + (s * math.cos(a) + V(0, 0, 1) * math.sin(a)) * r, seg=6, rings=4)
	tube(p, "brass", [c - s * r * 0.9 + n * 0.04, c + s * r * 0.9 + n * 0.04], r * 0.06, n=5)
	tube(p, "brass", [c - V(0, 0, r * 0.9) + n * 0.04, c + V(0, 0, r * 0.9) + n * 0.04], r * 0.06, n=5)


def drift(p, f, nu, nv, thick, seed=None, mat="snow_pack", edge=0.16, droop=0.0):
	"""a pillow of snow over a surface: f(u, v) gives a point of it and which way is up there"""
	off = V(rnd(0, 40), rnd(0, 40), 0)
	grid, col = [], []
	for i in range(-1, nu + 2):
		row, cr = [], []
		for j in range(-1, nv + 2):
			u, v = min(1, max(0, i / nu)), min(1, max(0, j / nv))
			q, n = f(u, v)
			q, n = V(q), V(n).normalized()
			b = min(u, 1 - u, v * nv / nu * 1.0 + 0.0, (1 - v) * nv / nu)
			k = min(1.0, max(0.0, min(min(u, 1 - u) * nu, min(v, 1 - v) * nv) / 1.6 + 0.28)) ** 0.55
			h = thick * k * (0.80 + 0.55 * noise.noise(q * 1.3 + off) + 0.25 * noise.noise(q * 3.7 + off))
			if i < 0 or j < 0 or i > nu or j > nv:
				h = -0.05
			row.append(q + n * h)
			cr.append(mix((0.45, 0.55, 0.73), (0.78, 0.83, 0.90), 0.25 + 0.75 * min(1, max(0, h / thick))))
		grid.append(row)
		col.append(cr)
	mid = f(0.5, 0.5)[1]
	lay(p, mat, grid, col, out=lambda c: V(mid))


def drip(p, a, L, r, d=(0, 0, -1)):
	"""a hanging icicle"""
	a, d = V(a), V(d).normalized()
	tube(p, "ice", [a - d * 0.03, a + d * L * 0.30, a + d * L * 0.70, a + d * L], [r, r * 0.72, r * 0.34, r * 0.04], n=5, smooth=False, tint=rnd(1.0, 1.35))


def drips(p, a, b, n, L, r=0.045):
	a, b = V(a), V(b)
	for k in range(n):
		drip(p, a.lerp(b, (k + rnd(0.1, 0.9)) / n), L * rnd(0.35, 1.15), r * rnd(0.7, 1.2))


def gable_roof(p, hw, hd, z0, rz, ov=0.38, end=0.42, planks="timber_dark", kind="slate", thick=0.10, tones=(0.72, 1.22), rows=8, cols=11):
	"""a roof with its ridge along y. kind = slate, snow, or thatch. Returns f(side): (u along, v up) -> point, normal"""
	rise = rz - z0
	def face(sx, up=0.0):
		n = V(sx * rise, 0, hw).normalized()
		def f(u, v):
			x = sx * (hw + ov) * (1 - v)
			z = z0 - rise * ov / hw + (rise + rise * ov / hw) * v
			return V(x, -hd - end + (2 * hd + 2 * end) * u, z) + n * (thick + up), n
		return f
	for sx in (-1, 1):
		f = face(sx)
		n = f(0, 0)[1]
		a, b, c, d = (f(u, v)[0] - n * thick for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)))
		bm = bmesh.new()
		vs = [bm.verts.new(q) for q in (a, b, c, d, a + n * thick * 0.9, b + n * thick * 0.9, c + n * thick * 0.9, d + n * thick * 0.9)]
		for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
			bm.faces.new([vs[i] for i in q])
		bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
		kit._put(p, bm, planks, (0, 0, 0), (0, 0, 0), 0.9, False)
		if kind == "slate":
			w = (2 * hd + 2 * end) / cols
			for r_ in range(rows):
				for k in range(cols + (r_ % 2)):
					u = (k + 0.5 - 0.5 * (r_ % 2)) / cols
					u0, u1 = max(0.0, u - 0.5 / cols), min(1.0, u + 0.5 / cols)
					if u1 - u0 < 0.2 / cols:
						continue
					um = (u0 + u1) / 2
					q0, q1 = f(um, r_ / rows - 0.012)[0], f(um, min(1.0, (r_ + 1.28) / rows))[0]
					slab(p, X_SLATE[0], [q0 + n * 0.035, q1 - n * 0.005], n + V(0, rnd(-0.03, 0.03), 0), (u1 - u0) * cols * w * 0.955, 0.045, 0.010, rnd(*tones))
	return face


X_SLATE = ["slate_blue"]


# ------------------------------------------------------------------ The Winter Station
def pc_winter_cabin(pc):
	"""a red boarded cabin under a foot of snow"""
	p = pc.name
	hw, hd, H, rz = 2.15, 2.75, 2.75, 5.00
	g = min(pc.ground(x, y) for x in (-hw, 0, hw) for y in (-hd, 0, hd)) - 0.2
	box(p, "stone_dark" if "stone_dark" in kit.PAL else "stone", (hw * 2 + 0.24, hd * 2 + 0.24, 0.34 - g), (0, 0, (0.34 + g) / 2), bevel=0.04)
	for sx in (-1, 1):
		for sy in (-1, 1):
			box(p, "stone", (0.62, 0.62, 0.72 - g), (sx * hw, sy * hd, (0.72 + g) / 2), (0, 0, rnd(-3, 3)), bevel=0.05, tint=rnd(0.85, 1.05))
	slope = (rz - H) / hw
	doorway = (hw - 1.02, hw + 0.02, 0.0, 2.02)       # along the front, from the left
	doorway = (1.62, 2.66, 0.0, 2.02)
	board_wall(p, (-hw, -hd), (hw, -hd), 0.30, H, holes=[doorway], top=lambda t: H + slope * (hw - abs(t - hw)) - 0.10)
	board_wall(p, (-hw, hd), (hw, hd), 0.30, H, top=lambda t: H + slope * (hw - abs(t - hw)) - 0.10)
	wins = [(2.10, 2.75, 1.05, 1.95), (3.65, 4.30, 1.05, 1.95)]
	board_wall(p, (hw, -hd), (hw, hd), 0.30, H, holes=wins)
	board_wall(p, (-hw, -hd), (-hw, hd), 0.30, H)
	for a, b, _, _ in wins:
		sash(p, (hw + 0.02, -hd + (a + b) / 2, 1.50), (1, 0, 0), 0.66, 0.90, frame="paint_cream")
	for sx in (-1, 1):
		for sy in (-1, 1):
			beam(p, (sx * (hw + 0.02), sy * (hd + 0.02), 0.62), (sx * (hw + 0.02), sy * (hd + 0.02), H), 0.24, 0.24, "timber", up=(0, 1, 0))
		beam(p, (sx * (hw + 0.03), -hd - 0.1, H - 0.02), (sx * (hw + 0.03), hd + 0.1, H - 0.02), 0.16, 0.22, "timber_dark")
	beam(p, (-hw, -hd - 0.06, H - 0.02), (hw, -hd - 0.06, H - 0.02), 0.12, 0.20, "timber")
	face = gable_roof(p, hw, hd, H, rz, 0.42, 0.55, kind="snow", thick=0.12)
	for sx in (-1, 1):
		beam(p, (sx * (hw + 0.44), -hd - 0.52, H - slope * 0.44), (0, -hd - 0.52, rz + 0.02), 0.16, 0.26, "timber_dark", up=(0, 1, 0)) if False else None
		a, b = V(sx * (hw + 0.46), -hd - 0.50, H - slope * 0.46 - 0.02), V(0, -hd - 0.50, rz - 0.02)
		slab(p, "timber_dark", [a, b], (0, -1, 0), 0.26, 0.10, 0.0, 0.95)
		slab(p, "timber_dark", [V(a.x, hd + 0.50, a.z), V(0, hd + 0.50, b.z)], (0, 1, 0), 0.26, 0.10, 0.0, 0.95)
		slab(p, "timber_red", [a + V(0, 0.42, -0.22), b + V(0, 0.42, -0.26)], (0, -1, 0), 0.16, 0.06, 0.0, 1.15)
		f = face(sx)
		drift(p, lambda u, v, f=f: f(-0.02 + 1.04 * u, -0.06 + 1.05 * v), 24, 12, 0.30)
		e0, e1 = f(0.02, -0.05)[0], f(0.98, -0.05)[0]
		drips(p, e0 + V(0, 0, 0.02), e1 + V(0, 0, 0.02), 13, 0.55, 0.055)
		brass_corner(p, (sx * (hw + 0.06), -hd - 0.10, H + 0.02), (0.36, 0.34, 0.36))
	drift(p, lambda u, v: (V((v - 0.5) * 0.7, -hd - 0.5 + (2 * hd + 1.0) * u, rz + 0.16 - abs(v - 0.5) * 0.5), V(0, 0, 1)), 22, 4, 0.26)
	brass_corner(p, (0, -hd - 0.52, rz - 0.10), (0.40, 0.30, 0.62))
	# round window, door and porch
	porthole(p, (0, -hd - 0.09, 3.55), (0, -1, 0), 0.52, "glass_cold")
	dx = -hw + (doorway[0] + doorway[1]) / 2
	for k in range(5):
		box(p, "timber_red", (0.195, 0.08, 1.66), (dx - 0.40 + 0.20 * k, -hd - 0.04, 1.15), bevel=0.012, tint=rnd(0.9, 1.25))
	for z in (0.72, 1.60):
		slab(p, "brass_old", [V(dx - 0.46, -hd - 0.08, z), V(dx + 0.34, -hd - 0.08, z)], (0, -1, 0), 0.10, 0.03, 0.0, 1.1)
		for k in range(3):
			bolt(p, (dx - 0.38 + 0.30 * k, -hd - 0.12, z), 0.022, "brass")
	torus(p, "brass", 0.085, 0.018, (dx + 0.30, -hd - 0.12, 1.12), rot=(90, 0, 0), seg=12, segr=5)
	for sx in (-1, 1):
		q = dx + sx * 0.78
		box(p, "stone", (0.42, 0.42, 0.62 - g), (q, -hd - 0.95, (0.62 + g) / 2), (0, 0, rnd(-4, 4)), bevel=0.05)
		beam(p, (q, -hd - 0.95, 0.58), (q, -hd - 0.95, 2.12), 0.20, 0.20, "timber_gold", up=(0, 1, 0))
		beam(p, (q, -hd - 0.95, 1.62), (q - sx * 0.42, -hd - 0.95, 2.06), 0.10, 0.11, "timber_gold", up=(0, 1, 0))
		beam(p, (q, -hd - 1.15, 2.14), (q, -hd + 0.05, 2.52), 0.15, 0.15, "timber_gold")
		brass_corner(p, (q, -hd - 1.18, 2.14), (0.24, 0.22, 0.24))
	bm_f = lambda u, v: (V(dx - 1.06 + 2.12 * u, -hd - 1.30 + 1.34 * v, 2.22 + 0.42 * v), V(0, -0.30, 1))
	box(p, "timber_dark", (2.12, 1.40, 0.09), (dx, -hd - 0.62, 2.42), (17.4, 0, 0), bevel=0.01)
	drift(p, bm_f, 14, 9, 0.26)
	drips(p, (dx - 1.0, -hd - 1.30, 2.24), (dx + 1.0, -hd - 1.30, 2.24), 6, 0.30, 0.04)
	lantern_big(p, V(dx - 0.98, -hd - 1.30, 2.02), 1.35)
	box(p, "stone", (1.5, 0.7, 0.20), (dx, -hd - 0.42, 0.24), bevel=0.04)
	# dormer on the long side
	f = face(1)
	dq, _ = f(0.50, 0.40)
	w2, dz = 0.72, 1.25
	z0 = dq.z - 0.20
	board_wall(p, (dq.x + 0.45, dq.y - w2), (dq.x + 0.45, dq.y + w2), z0 - 0.15, z0 + dz * 0.75, holes=[(0.42, 1.02, z0 + 0.22, z0 + 0.82)], w=0.2, top=lambda t: z0 + dz * 0.72 + 0.62 * (w2 - abs(t - w2)))
	sash(p, (dq.x + 0.46, dq.y, z0 + 0.52), (1, 0, 0), 0.58, 0.58, frame="paint_cream", bars=(1, 1))
	for sy in (-1, 1):
		board_wall(p, (dq.x - 0.9, dq.y + sy * w2), (dq.x + 0.45, dq.y + sy * w2), z0 - 0.1, z0 + dz * 0.72, w=0.24)
		ff = lambda u, v, sy=sy: (V(dq.x - 1.25 + 1.95 * u, dq.y + sy * (w2 + 0.24) * (1 - v), z0 + dz * 0.72 - 0.15 + 0.54 * v + 0.05), V(0, sy * 0.54, w2 + 0.2))
		a, b, c, d = (ff(u, v)[0] for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)))
		slab(p, "timber_dark", [a.lerp(d, 0.5), b.lerp(c, 0.5)], ff(0, 0)[1], (a - d).length, 0.06, 0.0)
		drift(p, lambda u, v, ff=ff: (ff(u, v)[0] + V(0, 0, 0.05), ff(u, v)[1]), 10, 6, 0.26)
	drips(p, (dq.x + 0.72, dq.y - w2 - 0.15, z0 + 0.60), (dq.x + 0.72, dq.y + w2 + 0.15, z0 + 0.95), 4, 0.30, 0.04)
	# chimneys: one with snow on it, one with the wind balls
	for cx, cy, h in ((-0.75, -0.35, 5.45), (0.62, 1.55, 5.35)):
		for k in range(6):
			zz = h - 1.5 + 0.27 * k
			box(p, "stone" if k % 2 else "lh_warm", (0.60, 0.56, 0.26), (cx, cy, zz), (0, 0, rnd(-3, 3)), bevel=0.035, tint=rnd(0.7, 0.95))
		box(p, "timber", (0.80, 0.76, 0.14), (cx, cy, h + 0.05), bevel=0.03)
		if cx < 0:
			drift(p, lambda u, v: (V(cx + (u - 0.5) * 0.8, cy + (v - 0.5) * 0.76, h + 0.12), V(0, 0, 1)), 7, 7, 0.34)
		else:
			lathe(p, "brass", [(0.20, 0.0), (0.21, 0.05), (0.10, 0.12), (0.07, 0.22), (0.12, 0.27), (0.05, 0.33)], (cx, cy, h + 0.12), n=12, smooth=False)
			tube(p, "brass", [(cx, cy, h + 0.4), (cx, cy, h + 1.15)], 0.04, n=6)
			tube(p, "brass", [(cx - 0.42, cy, h + 0.86), (cx + 0.42, cy, h + 0.86)], 0.034, n=6)
			tube(p, "brass", [(cx, cy - 0.42, h + 0.86), (cx, cy + 0.42, h + 0.86)], 0.034, n=6)
			for q in ((-0.46, 0, 0.86), (0.46, 0, 0.86), (0, -0.46, 0.86), (0, 0.46, 0.86), (0, 0, 1.24)):
				sphere(p, "brass", 0.125, (cx + q[0], cy + q[1], h + q[2]), seg=10, rings=7)


def ice_col(z, dark=0.0):
	c = mix((0.26, 0.60, 0.74), (0.72, 0.89, 0.94), z)
	return mix(c, (0.030, 0.165, 0.235), dark)


def pc_ice_cave(pc):
	"""a hollow in blue ice, big enough to lie down in"""
	p = pc.name
	R0, D_ = 2.35, 2.7
	nu, nv = 6, 13
	def out(i, j):
		t, a = i / nu, math.pi * (j / nv)
		r = R0 * (1.0 - 0.30 * t ** 1.8)
		q = V(-math.cos(a) * r * 1.08, -D_ * 0.42 + D_ * t, math.sin(a) ** 0.85 * r * 1.22 - 0.15)
		return q + noise.noise_vector(q * 1.1 + V(4, 1, 7)) * 0.34
	def inn(i, j):
		t, a = i / nu, math.pi * (j / nv)
		r = (R0 - 0.42) * (1.0 - 0.72 * t ** 2.2)
		q = V(-math.cos(a) * r, -D_ * 0.42 + 0.10 + D_ * 0.80 * t, math.sin(a) ** 0.9 * r * 1.18 - 0.15)
		return q + noise.noise_vector(q * 1.4 + V(2, 9, 3)) * 0.20
	O = [[out(i, j) for j in range(nv + 1)] for i in range(nu + 1)]
	I = [[inn(i, j) for j in range(nv + 1)] for i in range(nu + 1)]
	g = [rnd(0.80, 1.22) for _ in range(400)]
	lay(p, "ice", O, smooth=False, out=lambda c: c - V(0, c.y, 0), crisp=lambda i, j: tuple(min(1, x * g[(i * 17 + j * 5) % 400]) for x in ice_col(min(1, max(0, O[i][j].z / 2.3)))))
	lay(p, "ice", I, smooth=False, out=lambda c: V(0, c.y, 0.3) - c, crisp=lambda i, j: tuple(min(1, x * g[(i * 11 + j * 7 + 3) % 400]) for x in ice_col(0.45, min(1, 0.15 + 1.1 * i / nu))))
	lay(p, "ice", [O[0], I[0]], smooth=False, out=lambda c: V(0, -1, 0), crisp=lambda i, j: tuple(min(1, x * g[j * 3]) for x in ice_col(0.9)))
	lay(p, "ice", [O[nu], [V(0, D_ * 0.60, 0.4)] * (nv + 1)], smooth=False, out=lambda c: V(0, 1, 0), crisp=lambda i, j: ice_col(0.3))
	# icicles across the mouth, longest at the sides
	for j in range(1, nv):
		a = I[0][j]
		k = abs(j / nv - 0.5) * 2
		for m in range(2):
			q = a.lerp(I[0][min(nv, j + 1)], 0.5 * m) + V(0, rnd(-0.12, 0.10), 0.08)
			if q.z > 0.6:
				drip(p, q, rnd(0.25, 0.45) + 0.42 * k * rnd(0.3, 1.0), rnd(0.055, 0.105))
	# the shelf inside, and broken ice about its feet
	for k in range(9):
		a0, a1 = math.pi * 2 * k / 9, math.pi * 2 * (k + 1) / 9
		rr = 1.02
		pts = [V(math.cos(a) * rr * 1.15, -1.25 + math.sin(a) * rr * 0.80, z) for a, z in ((a0, -0.25), (a1, -0.25), (a1, 0.40), (a0, 0.40))]
		c = (pts[0] + pts[1]) * 0.5
		lay(p, "ice", [[pts[3], pts[2]], [pts[0], pts[1]]], [[(0.70, 0.90, 0.94)] * 2, [(0.10, 0.42, 0.52)] * 2], smooth=False, out=lambda q: q - V(0, -1.25, q.z))
	lay(p, "ice", [[V(math.cos(k * math.tau / 9) * 1.17, -1.25 + math.sin(k * math.tau / 9) * 0.82, 0.40) for k in range(10)], [V(0, -1.25, 0.46)] * 10], smooth=False, out=lambda c: V(0, 0, 1), crisp=lambda i, j: tuple(x * g[j] for x in (0.62, 0.82, 0.88)))
	for k in range(16):
		sx = -1 if k % 2 else 1
		x, y = sx * rnd(1.65, 2.75), rnd(-1.7, 0.4)
		z = pc.ground(x, y)
		icicle(p, V(x, y, z - 0.08), V(rnd(-0.3, 0.3), rnd(-0.3, 0.1), 1), rnd(0.35, 0.95), rnd(0.18, 0.34), 5)
	drift(p, lambda u, v: (lambda a, t: (V(-math.cos(a) * 1.5 * (1 - 0.25 * t), -D_ * 0.42 + D_ * 0.92 * t, math.sin(a) ** 0.85 * R0 * 1.22 * (1 - 0.28 * t ** 1.8) - 0.12), V(-math.cos(a) * 0.7, 0, 1)))(math.radians(38 + 104 * v), u), 10, 12, 0.34)


def pc_sledge(pc):
	"""a red sledge, packed for somewhere"""
	p = pc.name
	for sx in (-1, 1):
		x = sx * 0.36
		run = [V(x, 0.98, 0.30), V(x, 0.86, 0.10), V(x, 0.55, 0.05), V(x, -0.55, 0.05), V(x, -0.92, 0.10), V(x, -1.16, 0.28), V(x, -1.16, 0.50), V(x, -0.98, 0.56), V(x, -0.88, 0.46)]
		slab(p, "timber_red", run, [V(sx, 0, 0)] * 9, 0.085, 0.07, 0.0, 1.25)
		slab(p, "timber_red", [V(x, 1.10, 0.86), V(x, 0.80, 0.56), V(x, 0.3, 0.42), V(x, -0.80, 0.40)], [V(sx, 0, 0)] * 4, 0.10, 0.07, 0.0, 1.2)
		for y in (0.62, 0.15, -0.35, -0.75):
			tube(p, "timber_red", [V(x, y, 0.08), V(x, y, 0.40 + (0.12 if y > 0.5 else 0))], 0.030, n=6, tint=1.1)
			lashing(p, V(x, y, 0.38), (0, 0, 1), 0.045, 3, 0.012)
	for k in range(5):
		box(p, "timber_red", (0.86, 0.17, 0.045), (0, -0.72 + 0.32 * k, 0.45 + (0.05 if k == 4 else 0)), bevel=0.01, tint=rnd(0.95, 1.25))
	for k, (y, z) in enumerate(((0.52, 0.62), (0.16, 0.60), (0.34, 0.86))):
		cyl(p, "scroll", 0.17, 0.78, (-0.39, y, z), n=12, rot=(0, 90, 0), tint=rnd(0.9, 1.1))
		for sx in (-1, 1):
			torus(p, "leather", 0.175, 0.020, (sx * 0.2, y, z), rot=(0, 90, 0), seg=14, segr=5)
			for r_ in (0.05, 0.10):
				torus(p, "lining", r_, 0.008, (sx * 0.392, y, z), rot=(0, 90, 0), seg=12, segr=4)
	box(p, "canvas_teal", (0.60, 0.42, 0.30), (0, -0.42, 0.63), bevel=0.03, tint=1.3)
	slab(p, "leather", [V(0, -0.65, 0.50), V(0, -0.64, 0.79), V(0, -0.20, 0.79)], [V(0, -1, 0), V(0, -0.7, 0.7), V(0, 0, 1)], 0.08, 0.015, 0.0)
	rope(p, [V(-0.36, -1.0, 0.56), V(-0.1, -1.35, 0.20), V(0.1, -1.4, 0.10), V(0.36, -1.0, 0.56)], 0.018)


def pc_sextant(pc):
	"""a bench with the station's sextant on it, and charts"""
	p = pc.name
	box(p, "timber", (1.70, 0.86, 0.11), (0, 0, 0.80), bevel=0.02)
	for k in range(4):
		box(p, "wood", (1.70, 0.20, 0.03), (0, -0.32 + 0.213 * k, 0.86), bevel=0.008, tint=rnd(0.85, 1.1))
	for sx in (-1, 1):
		for sy in (-1, 1):
			beam(p, (sx * 0.72, sy * 0.33, -0.05), (sx * 0.72, sy * 0.33, 0.78), 0.13, 0.13, "timber", up=(0, 1, 0))
		beam(p, (sx * 0.72, -0.3, 0.28), (sx * 0.72, 0.3, 0.28), 0.08, 0.10, "timber_dark")
	beam(p, (-0.7, 0, 0.28), (0.7, 0, 0.28), 0.08, 0.10, "timber_dark")
	lathe(p, "brass_old", [(0.20, 0.0), (0.21, 0.05), (0.13, 0.08), (0.07, 0.14), (0.06, 0.24)], (-0.32, 0, 0.87), n=14, smooth=False)
	c = V(-0.32, 0, 1.72)
	pts = [c + V(math.sin(math.radians(a)) * 0.62, 0, -math.cos(math.radians(a)) * 0.62) for a in range(-34, 35, 8)]
	slab(p, "brass", pts, (0, -1, 0), 0.13, 0.05, 0.0, 1.1)
	for a in (-34, 34, -6):
		q = c + V(math.sin(math.radians(a)) * 0.60, 0, -math.cos(math.radians(a)) * 0.60)
		slab(p, "brass", [c, q], (0, -1, 0), 0.055, 0.045, 0.0, 1.05)
	cyl(p, "brass", 0.10, 0.10, c + V(0, 0.04, 0), n=14, rot=(90, 0, 0))
	tube(p, "brass_old", [c + V(-0.30, -0.10, -0.22), c + V(0.14, -0.10, -0.16)], [0.055, 0.040], n=10)
	tube(p, "brass_old", [V(-0.32, 0, 1.08), V(-0.32, 0, 1.16)], 0.05, n=8)
	for k in range(3):
		y = -0.16 + 0.15 * k
		tube(p, "scroll", [V(0.18, y - 0.10, 0.93), V(0.78, y + 0.08, 0.93)], 0.055, n=9, tint=rnd(0.9, 1.1))
	tube(p, "scroll", [V(0.22, -0.02, 1.02), V(0.80, 0.02, 1.02)], 0.055, n=9)


def pennant(p, a, L, h, field, ring, mid, wind=0.10, seed=0.0):
	"""a long three-cornered signal flag with a diamond on it, flying from the mast at a towards +x"""
	a = V(a)
	nu, nv = 22, 11
	grid = [[a + V(L * i / nu, wind * math.sin(i * 0.42 + seed) * (0.2 + i / nu), (j / nv - 0.5) * h * (1 - 0.92 * (i / nu) ** 1.25) + 0.03 * math.sin(i * 0.5 + seed)) for j in range(nv + 1)] for i in range(nu + 1)]
	def crisp(i, j):
		u, v = (i + 0.5) / nu, (j + 0.5) / nv
		d = abs(u - 0.27) / 0.20 + abs(v - 0.5) / 0.36
		c = mid if d < 0.55 else (ring if d < 1.0 else field)
		k = 0.90 + 0.16 * math.sin(i * 0.42 + seed)
		return tuple(x * k for x in c)
	lay(p, "cloth_skin", grid, smooth=False, out=lambda c: V(0, -1, 0), crisp=crisp)
	lay(p, "cloth_skin", [[q + V(0, 0.012, 0) for q in row] for row in grid], smooth=False, out=lambda c: V(0, 1, 0), crisp=crisp)


def pc_signal_mast(pc):
	"""the station's mast, with three flags up"""
	p = pc.name
	H = 5.6
	cyl(p, "timber", 0.13, H + 0.4, (0, 0, -0.4), r2=0.085, n=12)
	sphere(p, "brass", 0.20, (0, 0, H + 0.20), seg=14, rings=10)
	lathe(p, "brass", [(0.10, 0), (0.15, 0.03), (0.15, 0.12), (0.08, 0.16)], (0, 0, H - 0.08), n=12, smooth=False)
	for z in (1.0, 2.5, 3.5, 4.5):
		lathe(p, "brass", [(0.12, 0), (0.17, 0.02), (0.17, 0.12), (0.12, 0.14)], (0, 0, z), n=12, smooth=False)
	rope(p, [V(0.32, 0, 4.98), V(0.36, 0, 3.8), V(0.34, 0, 2.6), V(0.18, 0, 1.0)], 0.024)
	rope(p, [V(0.05, 0, 4.98), V(0.32, 0, 4.98)], 0.024)
	pennant(p, (0.36, 0, 4.62), 1.75, 0.78, (0.78, 0.70, 0.54), (0.55, 0.07, 0.06), (0.78, 0.70, 0.54), seed=0.3)
	pennant(p, (0.38, 0, 3.72), 1.75, 0.78, (0.060, 0.130, 0.300), (0.80, 0.76, 0.66), (0.060, 0.130, 0.300), seed=1.6)
	pennant(p, (0.37, 0, 2.82), 1.75, 0.78, (0.76, 0.500, 0.075), (0.060, 0.150, 0.330), (0.76, 0.500, 0.075), seed=2.9)
	for k in range(3):
		box(p, "stone", (0.5, 0.42, 0.34), around(0.36, k * 2.1 + 0.4, 0.05), (0, 0, k * 120), bevel=0.05)


def pc_redberry(pc):
	"""a leafless bush with red berries, very pleased with itself in the snow"""
	p = pc.name
	for k in range(11):
		a = k * 2.4 + rnd(-0.3, 0.3)
		L = rnd(0.55, 0.95)
		o = V(math.cos(a), math.sin(a), 0)
		pts = [V(0, 0, -0.1), o * 0.16 * L + V(0, 0, 0.36 * L), o * 0.42 * L + V(0, 0, 0.78 * L), o * 0.55 * L + V(0, 0, 1.0 * L)]
		tube(p, "twig_dark", pts, [0.026, 0.020, 0.013, 0.006], n=4)
		for m in range(8):
			t = 0.35 + 0.65 * m / 7
			q = pts[1].lerp(pts[3], t)
			d = V(rnd(-1, 1), rnd(-1, 1), rnd(0.1, 1)).normalized()
			tube(p, "twig_dark", [q, q + d * 0.12], 0.007, n=3)
			sphere(p, "berry", rnd(0.036, 0.052), q + d * 0.14, seg=6, rings=4, tint=rnd(0.8, 1.25))


kit.PAL.update({"twig_dark": ((0.20, 0.125, 0.085), 0.92, 0.0, None, 0, 0.0), "berry": ((0.62, 0.060, 0.045), 0.35, 0.0, None, 0, 0.0)})


def pc_crystals_ice(pc):
	"""blue ice pushed up in a heap by the winter"""
	p = pc.name
	for k in range(9):
		a = k * 2.4
		r = 0.0 if k == 0 else rnd(0.30, 0.85)
		x, y = math.cos(a) * r, math.sin(a) * r * 0.8
		h = (1.9 if k == 0 else rnd(0.65, 1.35))
		icicle(p, V(x, y, pc.ground(x, y) - 0.12), V(x * 0.45 + rnd(-0.1, 0.1), y * 0.45 + rnd(-0.1, 0.1), 1), h, h * rnd(0.26, 0.38), 5)
	for k in range(7):
		a = k * 0.9 + rnd(-0.2, 0.2)
		x, y = math.cos(a) * rnd(1.0, 1.4), math.sin(a) * rnd(0.8, 1.1)
		icicle(p, V(x, y, pc.ground(x, y) - 0.06), V(rnd(-0.4, 0.4), rnd(-0.4, 0.4), 1), rnd(0.22, 0.45), rnd(0.12, 0.20), 4)


# ------------------------------------------------------------------ The Pearl Theatre
def pc_shell_stage(pc):
	"""a stage under a shell as big as a house, with curtains, a gilded crest and stone seats"""
	p = pc.name
	z0, R = 0.95, 3.15
	g = min(pc.ground(math.cos(a) * R, math.sin(a) * R) for a in [k * 0.6 for k in range(11)])
	# the drum of the stage, with pilasters and gilded shells
	lathe(p, "wall", [(R - 0.05, g - 0.3), (R - 0.05, z0 - 0.18), (0.0, z0 - 0.18)], (0, 0, 0), n=48, smooth=False)
	for k in range(26):
		a = math.radians(-198 + 216 * (k + 0.5) / 26)
		q = around(R + 0.02, a, z0 - 0.07)
		box(p, "flag" if k % 3 else "kerb", (0.44, 0.70, 0.17), q - around(0.18, a, 0), (0, 0, math.degrees(a) + 90), bevel=0.03, tint=rnd(0.85, 1.12))
	for k in range(9):
		a = math.radians(-190 + 200 * k / 8)
		box(p, "kerb", (0.30, 0.16, z0 - 0.15 - g), around(R + 0.02, a, (z0 - 0.15 + g) / 2), (0, 0, math.degrees(a) + 90), bevel=0.025)
		box(p, "kerb", (0.40, 0.24, 0.14), around(R + 0.05, a, max(g, 0) + 0.10), (0, 0, math.degrees(a) + 90), bevel=0.025)
	def cockle(c, n, s, mat="brass"):
		"""a gilded scallop on a face"""
		c, n = V(c), V(n).normalized()
		u = V(0, 0, 1).cross(n).normalized()
		w = n.cross(u)
		for k in range(9):
			a = math.radians(-72 + 18 * k)
			e = c + (u * math.sin(a) + w * math.cos(a)) * s * (0.62 + 0.06 * math.cos(a * 2)) - w * s * 0.25
			tube(p, mat, [c - w * s * 0.28, (c - w * s * 0.28).lerp(e, 0.55) + n * s * 0.16, e + n * s * 0.05], [s * 0.045, s * 0.085, s * 0.095], n=6)
		sphere(p, mat, s * 0.13, c - w * s * 0.32 + n * s * 0.05, seg=9, rings=6)
	for k in (2, 3, 4, 5):
		a = math.radians(-190 + 200 * (k + 0.5) / 8)
		cockle(around(R - 0.02, a, 0.42), around(1, a, 0), 0.52 if k in (3, 4) else 0.42)
	for r0, r1, n in ((0.0, 0.62, 7), (0.62, 1.30, 13), (1.30, 2.02, 20), (2.02, 2.78, 27)):
		for k in range(n):
			flat_wedge(p, "flag", r0 + 0.012 * (r0 > 0), r1 - 0.012, (k + 0.02) * math.tau / n, (k + 0.98) * math.tau / n, 0.16, (0, 0, z0 - 0.01 + rnd(-0.008, 0.008)), tint=rnd(0.80, 1.12))
	# the shell
	N, M = 108, 16
	lobes = 9
	def sh(i, j, back=0.0):
		th = math.radians(-112 + 224 * i / N)
		t = j / M
		ph = (i / N * lobes) % 1.0
		sc = math.sin(math.pi * ph) ** 0.55
		rr = 5.15 * (0.86 + 0.14 * sc * (0.3 + 0.7 * t)) * (1.0 - 0.07 * abs(math.sin(th)))
		r = 0.35 + (rr - 0.35) * t
		flute = 0.62 * (sc - 0.35) * t ** 1.2
		y = 1.75 + 1.25 * math.sin(math.pi * min(1, t * 0.72)) - 1.55 * t ** 2.6 + flute + back
		return V(math.sin(th) * r * 1.02, y + 0.55 * abs(math.sin(th)) * t, 0.75 + math.cos(th) * r * 0.98)
	def pearl(i, j, inside=True):
		ph = (i / N * lobes) % 1.0
		sc = math.sin(math.pi * ph)
		t = j / M
		q = V(i * 0.13, j * 0.22, 1)
		c = mix((0.60, 0.30, 0.34), (0.80, 0.56, 0.55), 0.25 + 0.75 * sc)
		c = mix(c, (0.62, 0.50, 0.74), step(0.05, 0.4, noise.noise(q)) * 0.55)
		c = mix(c, (0.62, 0.78, 0.82), step(0.15, 0.5, noise.noise(q * 1.7 + V(4, 4, 4))) * 0.55 * sc)
		c = mix(c, (0.86, 0.74, 0.62), step(0.86, 1.0, t))
		return c if inside else tuple(x * 0.72 for x in mix(c, (0.62, 0.52, 0.42), 0.5))
	F = [[sh(i, j) for i in range(N + 1)] for j in range(M + 1)]
	lay(p, "tile_pearl", F, [[pearl(i, j) for i in range(N + 1)] for j in range(M + 1)], out=lambda c: V(0, -1, 0.2))
	B = [[sh(i, j, 0.34) for i in range(N + 1)] for j in range(M + 1)]
	lay(p, "tile_pearl", B, [[pearl(i, j, False) for i in range(N + 1)] for j in range(M + 1)], out=lambda c: V(0, 1, 0.1))
	rim = [F[M][i].lerp(B[M][i], 0.5) + (F[M][i] - V(0, F[M][i].y, 0.75)).normalized() * 0.06 for i in range(N + 1)]
	tube(p, "shell_lip", rim, 0.255, n=9)
	for i in (0, N):
		tube(p, "shell_lip", [F[j][i].lerp(B[j][i], 0.5) for j in range(0, M + 1, 2)], 0.20, n=8)
	# the crest over the stage, and the curtains tied back under it
	top = V(0, 0.35, 4.55)
	cockle(top + V(0, -0.10, 0.10), (0, -1, 0.15), 1.35)
	rods = []
	for sx in (-1, 1):
		pts = curve([(sx * 0.35, 0.35, 4.35), (sx * 0.85, 0.35, 4.62), (sx * 1.45, 0.38, 4.30), (sx * 2.05, 0.42, 4.02), (sx * 2.62, 0.45, 4.05), (sx * 2.78, 0.45, 3.80)], 18)
		tube(p, "brass", [V(*q) for q in pts], [0.10] * 17 + [0.08, 0.05], n=8)
		for q, s_ in ((V(sx * 0.95, 0.28, 4.42), 0.20), (V(sx * 1.50, 0.30, 4.16), 0.15)):
			torus(p, "brass", s_, 0.055, q, rot=(90, 0, 0), seg=16, segr=6, arc=0.8)
		sphere(p, "brass", 0.17, (sx * 2.74, 0.42, 3.92), seg=12, rings=8)
		rope(p, [V(*q) - V(0, 0.10, 0.10) for q in pts[3:16]], 0.045, "cloth_gold")
		tassel(p, (sx * 2.78, 0.22, 3.72), 2.6)
		T = curve([(sx * 0.30, 4.40, 0.0), (sx * 0.9, 4.50, 0), (sx * 1.6, 4.18, 0), (sx * 2.70, 3.95, 0)], 40)
		def cur(u, v, sx=sx, T=T):
			a = V(T[int(round(u * 40))][0], 0, T[int(round(u * 40))][1])
			b = V(sx * (2.42 + 0.62 * u), 0, 2.36 - 0.06 * u)
			c = V(sx * (1.95 + 1.30 * u), 0, z0 + 0.03)
			mid = V(sx * (1.25 + 1.70 * u - 0.55 * (1 - u) * 0.2), 0, 3.35 - 0.10 * u)
			m2 = V(sx * (2.18 + 1.02 * u), 0, 1.55)
			q = V(*curve([tuple(a), tuple(mid), tuple(b), tuple(m2), tuple(c)], 28)[int(round(v * 28))])
			amp = 0.105 if abs(v - 0.5) > 0.14 else 0.045
			return V(q.x, 0.42 + 0.30 * u + amp * math.sin(u * 7 * math.tau) - 0.10 * math.sin(math.pi * u), q.z)
		hanging(p, "cloth_skin", cur, 56, 28, lambda u, v, q: (0.62, 0.42, 0.13) if u < 0.045 or (v > 0.955) else ((0.42, 0.18, 0.06) if u < 0.085 else mix((0.21, 0.012, 0.030), (0.44, 0.035, 0.045), 0.5 + 0.5 * math.sin(u * 7 * math.tau + 1.2))), (0.12, 0.010, 0.022), 0.0, out=lambda q: V(0, -1, 0.1))
		b = V(sx * 2.74, 0.50, 2.36)
		for k in range(3):
			torus(p, "cloth_gold", 0.36, 0.055, b + V(0, 0, (k - 1) * 0.085), rot=(0, sx * 8, 0), seg=20, segr=6)
		tassel(p, b + V(-sx * 0.22, -0.34, -0.12), 2.8)
	# the swag in the middle
	def swag(u, v):
		x = (u - 0.5) * 1.6
		return V(x, 0.30 - 0.14 * math.sin(math.pi * v) + 0.03 * math.sin(v * 5 * math.tau), 4.42 - v * (0.30 + 0.42 * math.sin(math.pi * u)))
	hanging(p, "cloth_skin", swag, 20, 14, lambda u, v, q: (0.62, 0.42, 0.13) if v > 0.90 else mix((0.21, 0.012, 0.030), (0.42, 0.035, 0.045), 0.5 + 0.5 * math.sin(v * 5 * math.tau)), (0.12, 0.010, 0.022), 0.10, out=lambda q: V(0, -1, -0.1))
	# stone seats in two curves, with an aisle between them and gilt balls at the ends
	for r, h in ((4.75, 0.42), (6.15, 0.42)):
		for sx in (-1, 1):
			n = int(r * 1.35)
			for k in range(n):
				a = math.radians(-90 + sx * (15 + 58 * (k + 0.5) / n))
				q = around(r, a, 0)
				gg = pc.ground(q.x, q.y)
				rot = math.degrees(a) + 90
				box(p, "kerb", (r * math.radians(58) / n * 0.965, 0.62, 0.15), (q.x, q.y, gg + h), (rnd(-0.6, 0.6), rnd(-0.6, 0.6), rot), bevel=0.03, tint=rnd(0.86, 1.12))
				box(p, "wall", (r * math.radians(58) / n * 0.55, 0.44, h + 0.2), (q.x, q.y, gg + (h - 0.2) / 2), (0, 0, rot), bevel=0.025, tint=rnd(0.8, 1.0))
			q = around(r, math.radians(-90 + sx * 11), 0)
			gg = pc.ground(q.x, q.y)
			box(p, "kerb", (0.54, 0.62, 0.86), (q.x, q.y, gg + 0.35), (0, 0, sx * 11), bevel=0.04)
			box(p, "kerb", (0.66, 0.74, 0.12), (q.x, q.y, gg + 0.82), (0, 0, sx * 11), bevel=0.03)
			sphere(p, "brass", 0.19, (q.x, q.y, gg + 1.04), seg=12, rings=8)


def pc_wave_banner(pc):
	"""a teal banner with the wave sign on a brass pole"""
	p = pc.name
	g = pc.ground(0, 0)
	box(p, "kerb", (0.62, 0.62, 0.75), (0, 0, g + 0.25), bevel=0.05)
	lathe(p, "brass", [(0.19, 0), (0.19, 0.08), (0.12, 0.14), (0.09, 0.26)], (0, 0, g + 0.62), n=12, smooth=False)
	cyl(p, "brass", 0.055, 2.6, (0, 0, g + 0.7), n=9)
	sphere(p, "brass", 0.15, (0, 0, g + 3.40), seg=12, rings=8)
	tube(p, "brass", [(-0.18, 0, g + 3.05), (0.90, 0, g + 3.05)], 0.065, n=9)
	for x in (-0.18, 0.90):
		sphere(p, "brass", 0.095, (x, 0, g + 3.05), seg=9, rings=6)
	def f(u, v):
		notch = 0.26 * (1 - abs(u - 0.5) * 2) if v > 0.999 else 0
		return V(0.12 + 0.66 * u, -0.05 + 0.05 * math.sin(u * 6 + v * 3), g + 3.0 - 1.65 * v + notch)
	hanging(p, "cloth_skin", f, 10, 12, lambda u, v, q: (0.62, 0.42, 0.13) if min(u, 1 - u) < 0.06 or v < 0.04 else (0.035, 0.330, 0.320), out=lambda q: V(0, -1, 0))
	wave(p, (0.45, -0.17, g + 2.28), (1, 0, 0), (0, 0, 1), 0.30, "paint_cream", 0.045)


def pc_stage_props(pc):
	"""a painted moon and a star on strings, a rail of costumes and a trunk with its lid up"""
	p = pc.name
	g = pc.ground(0, 0)
	for x in (-1.3, 1.3):
		beam(p, (x, 0, g - 0.2), (x, 0, g + 2.5), 0.12, 0.12, "timber", up=(0, 1, 0))
		box(p, "timber_dark", (0.16, 0.9, 0.12), (x, 0, g + 0.06), bevel=0.02)
	beam(p, (-1.45, 0, g + 2.5), (1.45, 0, g + 2.5), 0.12, 0.13, "timber")
	moon = []
	for k in range(15):
		a = math.radians(-140 + 280 * k / 14)
		moon.append((math.cos(a) * 0.52, math.sin(a) * 0.52))
	for k in range(11):
		a = math.radians(118 - 236 * k / 10)
		moon.append((0.20 + math.cos(a) * 0.40, math.sin(a) * 0.40))
	poly_prism(p, "paint_moon", [(-x, y) for x, y in moon][::-1], 0.06, (-0.62, 0.03, g + 1.62), rot=(90, 0, 0), bevel=0.0)
	st = [(math.cos(math.radians(90 + 36 * k)) * (0.34 if k % 2 == 0 else 0.15), math.sin(math.radians(90 + 36 * k)) * (0.34 if k % 2 == 0 else 0.15)) for k in range(10)]
	poly_prism(p, "cloth_gold", st, 0.05, (0.55, 0.03, g + 1.75), rot=(90, 0, 0), bevel=0.0)
	for x, z in ((-0.62, 2.12), (0.55, 2.08)):
		tube(p, "rope", [(x, 0, g + z), (x, 0, g + 2.48)], 0.012, n=4)
	for k, (x, c) in enumerate(((-0.1, (0.30, 0.05, 0.16)), (0.16, (0.05, 0.16, 0.30)), (0.95, (0.42, 0.28, 0.06)))):
		hanging(p, "cloth_skin", lambda u, v, x=x: V(x + (u - 0.5) * (0.34 + 0.22 * v), 0.10 * math.sin(u * 3 * math.tau) * 0.4, g + 2.40 - 1.15 * v), 14, 6, lambda u, v, q, c=c: tuple(w * (0.8 + 0.4 * (0.5 + 0.5 * math.sin(u * 3 * math.tau))) for w in c), out=lambda q: V(0, -1, 0))
	box(p, "timber_red", (0.95, 0.60, 0.52), (0.45, -0.85, g + 0.27), (0, 0, 12), bevel=0.03)
	box(p, "timber_red", (0.95, 0.10, 0.60), (0.36, -0.44, g + 0.78), (14, 0, 12), bevel=0.02)
	for sx in (-1, 1):
		box(p, "brass_old", (0.10, 0.64, 0.56), (0.45 + sx * 0.36, -0.85 + sx * 0.075, g + 0.27), (0, 0, 12), bevel=0.02)
	for k, c in enumerate(("coral_rose" if "coral_rose" in kit.PAL else "timber_red", "canvas_teal", "yellow")):
		sphere(p, c, 0.20, (0.25 + 0.2 * k, -0.85 + 0.04 * k, g + 0.55), scale=(1.1, 1, 0.6), seg=9, rings=6)


# ------------------------------------------------------------------ The Mangrove Lookout
GREENS = [(0.150, 0.265, 0.035), (0.215, 0.345, 0.050), (0.110, 0.215, 0.040), (0.290, 0.400, 0.070)]


def pc_mangrove(pc, H=5.4, wide=1.0, clumps=11, lean=0.0):
	"""a mangrove on its stilts, broad and glossy"""
	p = pc.name
	kit.R.seed(int(abs(pc.x * 37 + pc.z * 71)) + 5)
	top = V(lean, 0.15, H * 0.62)
	hub = V(0, 0, 1.35)
	trunk(p, [(0, 0, 1.0, 0.30), (0.02, 0, 1.5, 0.34), (lean * 0.35 + 0.05, 0.05, H * 0.38, 0.29), (lean * 0.7 - 0.04, 0.1, H * 0.50, 0.25), (*top, 0.20)], 1.3, 5, 0.14, nv=16, moss=0.6)
	for k in range(13):
		a = k * math.tau / 13 + rnd(-0.2, 0.2)
		o = V(math.cos(a), math.sin(a), 0)
		R_ = rnd(1.15, 1.95) * wide
		e = o * R_
		gz = pc.ground(e.x, e.y) - 0.18
		z0 = rnd(1.05, 1.75)
		m = o * R_ * 0.55
		trunk(p, [(*(o * 0.12 + V(0, 0, z0)), 0.115), (*(m + V(0, 0, z0 * 0.93)), 0.100), (*(o * R_ * 0.86 + V(0, 0, z0 * 0.50 + gz * 0.4)), 0.082), (e.x, e.y, gz, 0.090)], 1.0, 4, 0.10, nu=8, nv=7, moss=0.5)
		if k % 2 == 0:
			f = o * R_ * 0.72 + V(0, 0, z0 * 0.76)
			sd = V(-o.y, o.x, 0) * (0.45 if k % 4 else -0.45)
			e2 = f + sd + o * 0.15
			trunk(p, [(*f, 0.075), (*(f + sd * 0.7 - V(0, 0, 0.12)), 0.065), (e2.x, e2.y, pc.ground(e2.x, e2.y) - 0.15, 0.060)], 1.0, 4, 0.10, nu=6, nv=6, moss=0.4)
	for k in range(clumps):
		a = k * 2.4 + 0.3
		r = (0.35 + 0.65 * math.sqrt((k + 0.5) / clumps)) * 2.5 * wide
		c = V(top.x + math.cos(a) * r, top.y + math.sin(a) * r * 0.85, H * (0.98 - 0.20 * (r / 2.5 / wide) ** 2) + rnd(-0.2, 0.2))
		b0 = top.lerp(V(lean * 0.6, 0.1, H * 0.46), rnd(0, 0.9))
		mid = b0.lerp(c, 0.5) + V(0, 0, rnd(-0.05, 0.25))
		trunk(p, [(*b0, 0.115), (*mid, 0.075), (*(c - V(0, 0, 0.12)), 0.035)], 1.0, 4, 0.08, nu=8, nv=7, moss=0.3)
		leaves(p, c, rnd(0.85, 1.15) * wide, rnd(0.75, 0.95) * wide, 0.42, 58, 0.30, GREENS, "leaf_mangrove", 0.35, 1, core=(0.050, 0.095, 0.018))


def shag(p, f, nu, rows, over=0.16, thick=0.10, lights=((0.62, 0.43, 0.17), (0.78, 0.58, 0.26)), mat="thatch_skin"):
	"""thatch: long shaggy courses laid one over the next, from the eaves up. f(u, v) -> point, up"""
	for r_ in range(rows):
		v1, v0 = (r_ + 1.25) / rows, r_ / rows
		grid, col = [], []
		for i in range(nu + 1):
			u = i / nu
			drop = over / rows * rnd(0.1, 1.7) * (1.4 if i % 2 else 0.5)
			row, cr = [], []
			for k, (v, lift) in enumerate(((min(1, v1), 0.0), (v0 + 0.55 / rows, thick), (v0 + 0.10 / rows, thick * 1.05), (v0 - drop, thick * 0.55), (v0 - drop, 0.0))):
				q, n = f(u, v)
				row.append(V(q) + V(n).normalized() * (lift + 0.02 * noise.noise(V(i * 0.8, r_ * 3, k))))
				c = mix(lights[0], lights[1], 0.45 + 0.55 * noise.noise(V(i * 0.65, r_ * 2.1, 1)) + 0.25 * (i % 2))
				cr.append(tuple(x * (0.66, 1.0, 1.06, 0.80, 0.34)[k] for x in c))
			grid.append(row)
			col.append(cr)
		mid = f(0.5, 0.5)[1]
		lay(p, mat, grid, col, smooth=False, out=lambda c: V(mid))


def pc_lookout(pc):
	"""a round deck on stilts under a thatched roof, with a brass telescope that has seen a good deal"""
	p = pc.name
	R, z0 = 2.75, 0.55
	n = 22
	for k in range(11):
		y = -R + (k + 0.5) * 2 * R / 11
		w = math.sqrt(max(0.05, R * R - y * y))
		box(p, "timber" if k % 3 else "wood", (2 * w, 2 * R / 11 * 0.94, 0.09), (0, y, z0), (0, 0, rnd(-0.6, 0.6)), bevel=0.014, tint=rnd(0.78, 1.12))
	for k in range(n):
		a = k * math.tau / n
		box(p, "timber_dark", (2 * math.pi * R / n * 1.02, 0.14, 0.26), around(R, a, z0 - 0.06), (0, 0, math.degrees(a) + 90), bevel=0.02, tint=rnd(0.85, 1.1))
	posts = []
	for k in range(6):
		a = math.radians(-90 + 30 + 60 * k)
		q = around(R - 0.18, a, 0)
		g = pc.ground(q.x, q.y)
		cyl(p, "timber", 0.150, 3.05 - g + 0.3, (q.x, q.y, g - 0.3), r2=0.125, n=10, tint=rnd(0.85, 1.05))
		for zz in (z0 + 0.25, 2.55):
			for m in range(4):
				torus(p, "rope", 0.165, 0.026, (q.x, q.y, zz + m * 0.05), seg=12, segr=5, tint=rnd(0.88, 1.08))
		posts.append(q)
	# a rail round the deck, open in front where the steps come up
	for k in range(6):
		a0 = math.radians(-60 + 60 * k)
		if k == 5:
			continue
		pts = [around(R - 0.12, a0 + math.radians(60) * t / 4, z0 + 0.86) for t in range(5)]
		tube(p, "timber", pts, 0.055, n=7)
		for t in range(1, 4):
			tube(p, "timber", [pts[t] - V(0, 0, 0.82), pts[t]], 0.036, n=6)
	# the roof: rafters lashed at the ends, then thatch
	hw, hd, H, rz = 2.45, 2.75, 2.75, 4.45
	for sy in (-1, 1):
		for sx in (-1, 1):
			tube(p, "timber", [(sx * (hw + 0.10), sy * (hd - 0.25), H - 0.12), (-sx * 0.38, sy * (hd - 0.25), rz + 0.38)], 0.085, n=8)
		for m in range(5):
			torus(p, "rope", 0.17, 0.034, (0, sy * (hd - 0.25), rz + 0.02 + (m - 2) * 0.045), rot=(18 * (m - 2), 0, 0), seg=12, segr=5)
		tube(p, "timber_dark", [(-hw, sy * (hd - 0.30), H), (hw, sy * (hd - 0.30), H)], 0.08, n=8)
	tube(p, "timber", [(0, -hd - 0.25, rz + 0.04), (0, hd + 0.25, rz + 0.04)], 0.105, n=8)
	for sx in (-1, 1):
		tube(p, "timber_dark", [(sx * hw * 0.98, -hd, H), (sx * hw * 0.98, hd, H)], 0.08, n=8)
		def f(u, v, sx=sx):
			x = sx * (hw + 0.42) * (1 - v)
			z = H - 0.30 + (rz + 0.12 - H + 0.30) * v - 0.12 * math.sin(math.pi * v)
			return V(x, -hd - 0.10 + (2 * hd + 0.20) * u, z), V(sx * (rz - H), 0, hw)
		shag(p, f, 46, 6, 0.9, 0.13)
		lay(p, "thatch_skin", [[f(u, v)[0] - V(0, 0, 0.02) for u in (0, 0.5, 1)] for v in (0, 0.5, 1)], [[(0.24, 0.16, 0.07)] * 3] * 3, out=lambda c: V(0, 0, -1))
	for k in range(7):
		y = -hd + 2 * hd * k / 6
		torus(p, "rope", 0.15, 0.026, (0, y, rz + 0.06), rot=(90, 0, 0), seg=12, segr=5)
	# the telescope
	c = V(0.35, -0.65, z0 + 0.05)
	for k in range(3):
		a = math.radians(90 + 120 * k)
		tube(p, "brass", [c + V(0, 0, 0.98), c + around(0.22, a, 0.55), c + around(0.42, a, 0)], [0.035, 0.030, 0.024], n=6)
		tube(p, "brass_old", [c + around(0.22, a, 0.52), c + around(0.22, a + math.tau / 3, 0.52)], 0.012, n=4)
	lathe(p, "brass", [(0.05, 0.95), (0.10, 0.98), (0.10, 1.05), (0.05, 1.10), (0.05, 1.16)], c, n=12, smooth=False)
	d = V(0.86, -0.42, 0.22).normalized()
	t0 = c + V(0, 0, 1.24)
	for a_, b_, r in ((-0.46, -0.14, 0.085), (-0.16, 0.20, 0.110), (0.18, 0.56, 0.135)):
		tube(p, "brass", [t0 + d * a_, t0 + d * b_], r, n=14)
		torus(p, "brass_old", r * 1.05, 0.018, t0 + d * b_, rot=rot_to(d), seg=16, segr=5)
	cyl(p, "lens", 0.115, 0.02, t0 + d * 0.565, n=14, rot=rot_to(d))
	# a bench, a chest and a coil of rope
	for z, w in ((0.42, 1.25),):
		box(p, "timber", (w, 0.36, 0.07), (-1.15, 1.05, z0 + z), (0, 0, 42), bevel=0.014)
		for sx in (-1, 1):
			q = V(-1.15, 1.05, 0) + V(math.cos(math.radians(42)), math.sin(math.radians(42)), 0) * sx * 0.48
			box(p, "timber_dark", (0.10, 0.30, z), (q.x, q.y, z0 + z / 2), (0, 0, 42), bevel=0.012)
	box(p, "timber", (0.72, 0.56, 0.46), (1.45, 0.75, z0 + 0.28), (0, 0, -24), bevel=0.03)
	for sx in (-1, 1):
		box(p, "brass_old", (0.09, 0.60, 0.50), V(1.45, 0.75, z0 + 0.28) + V(math.cos(math.radians(-24)), math.sin(math.radians(-24)), 0) * sx * 0.30, (0, 0, -24), bevel=0.015)
	for m in range(3):
		torus(p, "rope", 0.19 - 0.02 * m, 0.035, (1.45, 0.75, z0 + 0.55 + 0.05 * m), seg=16, segr=5)
	# steps up to it
	for k in range(4):
		zz = z0 - 0.02 - 0.16 * (k + 1) * (z0 + 0.0) / 0.55
		box(p, "timber", (1.55, 0.34, 0.075), (0, -R - 0.18 - 0.31 * k, max(zz, pc.ground(0, -R - 0.2 - 0.31 * k) + 0.03)), bevel=0.014, tint=rnd(0.85, 1.1))
	for sx in (-1, 1):
		tops = [capped_post(p, sx * 0.92, -R + 0.02, pc.ground(sx * 0.92, -R) - 0.3, 1.9, 0.10, 0.78), capped_post(p, sx * 0.92, -R - 1.25, pc.ground(sx * 0.92, -R - 1.25) - 0.4, 1.45, 0.10, 0.74)]
		rope_run(p, tops, 0.16)


def pc_reeds(pc):
	"""tall reeds and bulrushes standing in the mud"""
	p = pc.name
	kit.R.seed(int(abs(pc.x * 53 + pc.z * 19)) + 2)
	for k in range(46):
		a, r = rnd(0, 6.28), rnd(0, 0.85) ** 0.7
		q = V(math.cos(a) * r, math.sin(a) * r * 0.8, 0)
		q.z = pc.ground(q.x, q.y) - 0.06
		h = rnd(0.75, 1.55)
		o = V(math.cos(a + rnd(-1, 1)), math.sin(a + rnd(-1, 1)), 0)
		sd = V(-o.y, o.x, 0) * 0.038
		rows, cr = [], []
		for i in range(6):
			t = i / 5
			c = q + o * (0.42 * t * t) * h * 0.8 + V(0, 0, h * (t - 0.22 * t * t * t))
			w = (1 - t) ** 0.7 + 0.04
			rows.append([c - sd * w, c + sd * w])
			cr.append([mix((0.095, 0.170, 0.025), (0.330, 0.430, 0.085), t)] * 2)
		lay(p, "leaf_mangrove", rows, cr, smooth=False, out=lambda c: V(0, -0.6, 1))
	for k in range(5):
		a, r = rnd(0, 6.28), rnd(0.1, 0.6)
		q = V(math.cos(a) * r, math.sin(a) * r * 0.8, 0)
		q.z = pc.ground(q.x, q.y) - 0.06
		h = rnd(1.35, 1.85)
		e = q + V(rnd(-0.1, 0.1), rnd(-0.1, 0.1), h)
		tube(p, "leaf_mangrove", [q, e], 0.014, n=4)
		cyl(p, "leather", 0.052, 0.27, e - V(0, 0, 0.04), n=8, bevel=0.012, tint=rnd(0.9, 1.3))
		tube(p, "leaf_mangrove", [e + V(0, 0, 0.2), e + V(0, 0, 0.38)], [0.008, 0.002], n=3)


def boardwalk(isle, p, w):
	"""planks across a raised way, on posts with rope between them"""
	import kit
	part("walks")
	g = isle.rng
	d = 0.0
	while d < p.len:
		q, t, _ = p.at(d)
		yaw = math.degrees(math.atan2(-t[1] if len(t) == 2 else -t[2], t[0])) + 90
		box("walks", "timber" if g.random() < 0.72 else "wood", (w + g.uniform(-0.05, 0.05), 0.265, 0.075), (q[0], -q[2], q[1] + 0.07 + g.uniform(-0.012, 0.012)), (0, 0, yaw + g.uniform(-1.2, 1.2)), bevel=0.012, tint=g.uniform(0.74, 1.12))
		d += 0.285
	n = max(2, int(p.len / 2.1) + 1)
	for sx in (-1, 1):
		tops, last = [], None
		for k in range(n):
			q, t, _ = p.at(p.len * k / (n - 1))
			tx, tz = (t[0], t[1]) if len(t) == 2 else (t[0], t[2])
			ln = math.hypot(tx, tz) or 1.0
			x, z = q[0] - tz / ln * sx * (w / 2 + 0.05), q[2] + tx / ln * sx * (w / 2 + 0.05)
			gz = isle.land.at(x, z)
			tops.append(capped_post("walks", x, -z, min(gz, q[1]) - 0.6, q[1] - min(gz, q[1]) + 0.6 + 0.78, 0.095, 1.0 - 0.20 / (q[1] - min(gz, q[1]) + 1.38)))
		rope_run("walks", tops, 0.20, 0.026)


kit.PAL.update({
	"leaf_mangrove": ((0.2, 0.33, 0.06), 0.8, 0.0, None, 0, 0.0),
	"thatch_skin": ((0.70, 0.50, 0.21), 0.95, 0.0, None, 0, 0.0),
	"tile_pearl": ((0.75, 0.52, 0.54), 0.30, 0.0, None, 0, 0.0),
	"shell_lip":  ((0.760, 0.590, 0.520), 0.55, 0.0, None, 0, 0.0),
	"paint_moon": ((0.86, 0.78, 0.52), 0.8, 0.0, None, 0, 0.0),
})


# ------------------------------------------------------------------ things found on them
def it_icebox():
	"""a sea chest with two feet of ice round it, that lets go when it is warm"""
	reset(61)
	part("it")
	part("ice", "it", (0, 0, 0))
	part("lid", "it", (0, 0.36, 0.62))
	for sx in (-1, 1):
		for sy in (-1, 1):
			box("it", "brass_old", (0.12, 0.12, 0.64), (sx * 0.56, sy * 0.33, 0.32), bevel=0.02)
	for k in range(5):
		z = 0.07 + 0.122 * k
		box("it", "timber", (1.12, 0.66, 0.115), (0, 0, z), bevel=0.014, tint=rnd(0.85, 1.1))
	for k in range(6):
		a = math.radians(30 * k + 15)
		box("lid", "timber", (1.12, 0.17, 0.05), (0, -math.cos(a) * 0.32, 0.62 + math.sin(a) * 0.24), (-math.degrees(a) + 90, 0, 0), bevel=0.01, tint=rnd(0.85, 1.1))
	for x in (-0.52, 0.0, 0.52):
		slab("lid", "brass_old", [V(x, -math.cos(math.radians(t)) * 0.35, 0.62 + math.sin(math.radians(t)) * 0.27) for t in range(0, 181, 20)], [V(0, -math.cos(math.radians(t)), math.sin(math.radians(t))) for t in range(0, 181, 20)], 0.10, 0.03, 0.0, 1.1)
	box("it", "brass", (0.18, 0.05, 0.20), (0, -0.36, 0.52), bevel=0.02)
	kit.R.seed(9)
	for k in range(15):
		a = k * math.tau / 15
		r = rnd(0.92, 1.10)
		q = V(math.cos(a) * 0.86 * r, math.sin(a) * 0.62 * r, -0.05)
		icicle("ice", q, V(-q.x * 0.35, -q.y * 0.35, 1), rnd(0.70, 1.30), rnd(0.24, 0.36), 5)
	for k in range(9):
		icicle("ice", V(rnd(-0.6, 0.6), rnd(-0.4, 0.4), 0.55), V(rnd(-0.4, 0.4), rnd(-0.4, 0.4), 1), rnd(0.40, 0.80), rnd(0.20, 0.30), 5)
	build_objects()
	ss = lambda x: max(0.0, min(1.0, x)) ** 2 * (3 - 2 * max(0.0, min(1.0, x)))
	anims({"open": (44, {"ice": lambda ph: ((0, 0, -1.35 * ss(ph * 1.6)), None, (1 + 0.15 * ph, 1 + 0.15 * ph, 1)), "lid": lambda ph: (None, (-105 * ss(ph * 2 - 0.95), 0, 0), None)})}, n=12)
	export("it_icebox", ao_dist=0.3)


def it_nestbox():
	"""a nest on four sticks, with one blue egg, and something under it"""
	reset(62)
	part("it")
	part("egg", "it", (0.10, 0, 1.05))
	for k in range(4):
		a = 0.78 + k * 1.571
		tube("it", "timber_dark", [around(0.42, a, -0.1), around(0.36, a, 0.92)], 0.055, n=6)
		lashing("it", around(0.36, a, 0.86), (0, 0, 1), 0.06, 4, 0.016)
	kit.R.seed(8)
	for k in range(54):
		a = rnd(0, 6.28)
		o = V(math.cos(a), math.sin(a), 0)
		t_ = V(-o.y, o.x, 0)
		q = o * rnd(0.36, 0.52) + V(0, 0, 0.86 + rnd(-0.06, 0.18))
		tube("it", "twig_dark" if k % 3 else "wood", [q - t_ * 0.32 + V(0, 0, rnd(-0.07, 0.07)), q, q + t_ * 0.32 + V(0, 0, rnd(-0.07, 0.07))], 0.018, n=4)
	cyl("it", "twig_dark", 0.44, 0.10, (0, 0, 0.80), n=14)
	tube("it", "brass", [(-0.22, -0.10, 0.96), (0.16, 0.12, 0.99)], 0.075, n=10)
	sphere("egg", "egg_blue", 0.135, (0.10, 0, 1.06), scale=(1, 1, 1.28), seg=14, rings=10)
	build_objects()
	ss = lambda x: max(0.0, min(1.0, x)) ** 2 * (3 - 2 * max(0.0, min(1.0, x)))
	anims({"open": (30, {"egg": lambda ph: ((0.16 * ss(ph), -0.12 * ss(ph), 0.16 * math.sin(math.pi * ph)), (0, 40 * ss(ph), 0), None)})}, n=12)
	export("it_nestbox", ao_dist=0.25)


TABLE = {"crystals_ice": pc_crystals_ice, "shell_stage": pc_shell_stage, "mangrove": pc_mangrove, "lookout": pc_lookout, "reeds": pc_reeds, "wave_banner": pc_wave_banner, "stage_props": pc_stage_props, "dock": pc_dock, "rope_fence": pc_rope_fence, "winter_cabin": pc_winter_cabin, "ice_cave": pc_ice_cave, "sledge": pc_sledge, "sextant": pc_sextant, "signal_mast": pc_signal_mast, "redberry": pc_redberry}

kit.PAL.update({"egg_blue": ((0.36, 0.60, 0.66), 0.45, 0.0, None, 0, 0.0)})
ITEMS = {"it_icebox": it_icebox, "it_nestbox": it_nestbox}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ITEMS.items():
		if "all" in which or k in which:
			fn()
