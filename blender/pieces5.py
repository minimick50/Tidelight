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
GREENS = [(0.225, 0.390, 0.050), (0.330, 0.500, 0.075), (0.165, 0.310, 0.050), (0.440, 0.580, 0.105)]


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


# ------------------------------------------------------------------ The Whale House
def books(p, c, n, w, h, rows=3):
	"""a bookcase seen from the front: shelves, and what is on them"""
	c, n = V(c), V(n).normalized()
	s = V(-n.y, n.x, 0)
	yaw = math.degrees(math.atan2(s.y, s.x))
	box(p, "timber_dark", (w, 0.06, h), c - n * 0.12, (0, 0, yaw), bevel=0.0)
	for k in range(rows + 1):
		box(p, "timber", (w, 0.30, 0.055), c + V(0, 0, -h / 2 + h * k / rows), (0, 0, yaw), bevel=0.008)
	for sx in (-1, 1):
		box(p, "timber", (0.07, 0.32, h + 0.06), c + s * sx * w / 2, (0, 0, yaw), bevel=0.01)
	for k in range(rows):
		x = -w / 2 + 0.07
		zb = -h / 2 + h * k / rows + 0.03
		while x < w / 2 - 0.09:
			bw, bh = rnd(0.035, 0.075), h / rows * rnd(0.55, 0.82)
			if rnd(0, 1) < 0.12:
				for m in range(3):
					tube(p, "scroll", [c + s * (x + 0.07) - n * 0.10 + V(0, 0, zb + 0.045 + 0.07 * m), c + s * (x + 0.09) + n * 0.10 + V(0, 0, zb + 0.045 + 0.07 * m)], 0.038, n=6)
				x += 0.17
				continue
			box(p, ("book_a", "book_b", "book_c", "leather")[int(rnd(0, 3.99))], (bw, 0.19, bh), c + s * (x + bw / 2) + V(0, 0, zb + bh / 2), (0, rnd(-3, 3), yaw), bevel=0.004, tint=rnd(0.7, 1.3))
			x += bw + 0.008


def pc_whale_house(pc):
	"""a hall with a green slate roof, a lantern dome, a whale over the door and more books than anybody has read"""
	p = pc.name
	g = min(pc.ground(x, y) for x in (-3.4, 0, 3.4) for y in (-2.6, 0, 2.2)) - 0.2
	hw, hd, H, rz = 3.35, 1.95, 2.45, 4.45
	X_SLATE[0] = "slate_teal"
	box(p, "stone", (hw * 2 + 0.3, hd * 2 + 0.3, 0.42 - g), (0, 0.2, (0.42 + g) / 2), bevel=0.05)
	# plaster between timbers, all round
	def wall(a, b, n, wins, h=H):
		a, b = V(*a, 0), V(*b, 0)
		L = (b - a).length
		d = (b - a) / L
		yaw = math.degrees(math.atan2(d.y, d.x))
		m = a.lerp(b, 0.5)
		box(p, "plaster_cream", (L, 0.20, h - 0.4), (m.x, m.y, 0.4 + (h - 0.4) / 2), (0, 0, yaw), bevel=0.0)
		k = max(2, int(round(L / 1.15)) + 1)
		for i in range(k):
			q = a.lerp(b, i / (k - 1)) + V(*n) * 0.06
			beam(p, (q.x, q.y, 0.40), (q.x, q.y, h), 0.20, 0.17, "timber", up=n)
		for z in (0.50, h - 0.10):
			beam(p, tuple(a + V(*n) * 0.07 + V(0, 0, z)), tuple(b + V(*n) * 0.07 + V(0, 0, z)), 0.17, 0.18, "timber_dark")
		for t, w, hh in wins:
			c = a.lerp(b, t) + V(*n) * 0.13 + V(0, 0, 1.42)
			sash(p, c, n, w, hh, "window", "timber", (1, 2))
			for s_ in (-1, 1):
				q = c + V(-n[1], n[0], 0) * s_ * (w / 2 + 0.08)
				box(p, "timber", (0.13, 0.14, hh + 0.30), tuple(q), (0, 0, yaw), bevel=0.014)
	y0, y1 = 0.2 - hd, 0.2 + hd
	wall((-hw, y0), (hw, y0), (0, -1, 0), [(0.10, 0.62, 0.95), (0.90, 0.62, 0.95)])
	wall((hw, y0), (hw, y1), (1, 0, 0), [(0.5, 0.80, 1.05)])
	wall((-hw, y1), (-hw, y0), (-1, 0, 0), [(0.5, 0.80, 1.05)])
	wall((-hw, y1), (hw, y1), (0, 1, 0), [])
	for sx in (-1, 1):
		for yy in (y0, y1):
			box(p, "stone", (0.60, 0.60, 0.95 - g), (sx * hw, yy, (0.95 + g) / 2), (0, 0, rnd(-3, 3)), bevel=0.05, tint=rnd(0.85, 1.05))
	M = Matrix.Translation((0, 0.2, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
	def main_roof():
		gable_roof(p, hd, hw, H, rz, 0.42, 0.40, rows=8, cols=22)
		for sy in (-1, 1):
			bm = bmesh.new()
			vs = [bm.verts.new(V(x, sy * hw + dy, z)) for dy in (-0.10, 0.10) for x, z in ((-hd, H), (hd, H), (0, rz - 0.05))]
			for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
				bm.faces.new([vs[i] for i in f])
			bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
			kit._put(p, bm, "plaster_cream", (0, 0, 0), (0, 0, 0), 1.0, False)
			for sx in (-1, 1):
				slab(p, "timber", [V(sx * (hd + 0.46), sy * (hw + 0.40), H - 0.42), V(0, sy * (hw + 0.40), rz + 0.02)], (0, sy, 0), 0.24, 0.10, 0.0, 0.95)
				brass_corner(p, (sx * (hd + 0.40), sy * (hw + 0.36), H - 0.34), (0.30, 0.26, 0.30))
			brass_corner(p, (0, sy * (hw + 0.40), rz + 0.02), (0.34, 0.26, 0.46))
	turned(p, M, main_roof)
	beam(p, (-hw - 0.4, 0.2, rz + 0.14), (hw + 0.4, 0.2, rz + 0.14), 0.22, 0.16, "timber_dark")
	# the front gable, standing out, with the whale in it
	gw, gd, gH, grz, gx, gy = 1.75, 1.05, 2.75, 4.85, 0.0, y0 - 0.75
	for sx in (-1, 1):
		box(p, "stone", (0.66, 0.66, 0.85 - g), (gx + sx * gw, gy - gd * 0.2, (0.85 + g) / 2), (0, 0, rnd(-3, 3)), bevel=0.05)
		beam(p, (gx + sx * gw, gy - 0.2, 0.75), (gx + sx * gw, gy - 0.2, gH), 0.34, 0.34, "timber", up=(0, 1, 0))
		box(p, "plaster_cream", (0.18, 1.1, gH - 0.4), (gx + sx * (gw - 0.02), gy + 0.45, 0.4 + (gH - 0.4) / 2), bevel=0.0)
		brass_corner(p, (gx + sx * gw, gy - 0.24, gH - 0.02), (0.44, 0.40, 0.36))
		# the arch over the door
		arc = [V(gx + sx * 1.18 * math.cos(math.radians(a)), gy - 0.20, 1.55 + 1.02 * math.sin(math.radians(a))) for a in range(0, 91, 10)]
		slab(p, "timber", arc, [V(q.x - gx, 0, q.z - 1.55) for q in arc], 0.30, 0.17, 0.0, 1.05)
		beam(p, (gx + sx * 1.26, gy - 0.2, 0.42), (gx + sx * 1.26, gy - 0.2, 1.60), 0.17, 0.30, "timber", up=(0, 1, 0))
		box(p, "timber_dark", (0.36, 0.16, 1.05), (gx + sx * 1.52, gy - 0.12, 2.22), bevel=0.0)
	beam(p, (gx - gw - 0.1, gy - 0.22, gH), (gx + gw + 0.1, gy - 0.22, gH), 0.24, 0.26, "timber")
	brass_corner(p, (gx, gy - 0.30, 2.64), (0.30, 0.20, 0.32))
	tri = [(-gw - 0.05, gH), (gw + 0.05, gH), (0, grz - 0.06)]
	bm = bmesh.new()
	vs = [bm.verts.new(V(gx + x, gy - 0.12 + dy, z)) for dy in (-0.06, 0.06) for x, z in tri]
	for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
		bm.faces.new([vs[i] for i in f])
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	kit._put(p, bm, "timber_dark", (0, 0, 0), (0, 0, 0), 1.0, False)
	n0 = len(P(p).chunks)
	gable_roof(p, gw, 1.55, gH, grz, 0.40, 0.42, rows=8, cols=9)
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.translate(bm, vec=(gx, gy + 1.18, 0), verts=bm.verts)
	fy = gy + 1.18 - 1.55 - 0.42
	for sx in (-1, 1):
		slab(p, "timber", [V(gx + sx * (gw + 0.46), fy, gH - 0.50), V(gx, fy, grz + 0.03)], (0, -1, 0), 0.30, 0.13, 0.0, 1.05)
		brass_corner(p, (gx + sx * (gw + 0.40), fy - 0.02, gH - 0.40), (0.36, 0.30, 0.36))
	brass_corner(p, (gx, fy - 0.03, grz + 0.02), (0.42, 0.30, 0.56))
	c = V(gx, gy - 0.60, 3.46)
	cyl(p, "timber", 0.80, 0.10, c + V(0, 0.12, 0), n=28, rot=(90, 0, 0), tint=0.8)
	torus(p, "timber_gold", 0.80, 0.075, c, rot=(90, 0, 0), seg=30, segr=7)
	wl = Skin([(c.x - 0.60, c.y, c.z + 0.12, 0.02, 0.03, 0.03), (c.x - 0.42, c.y, c.z + 0.10, 0.05, 0.06, 0.06), (c.x - 0.12, c.y, c.z + 0.13, 0.09, 0.14, 0.13), (c.x + 0.22, c.y, c.z + 0.20, 0.11, 0.17, 0.17), (c.x + 0.48, c.y, c.z + 0.26, 0.09, 0.12, 0.13), (c.x + 0.60, c.y, c.z + 0.28, 0.03, 0.05, 0.06)], fine=50)
	wl.lay(p, "bone_carved", None, 16, 12, caps=True)
	for sg in (-1, 1):
		tube(p, "bone_carved", [c + V(-0.56, -0.02, 0.12), c + V(-0.66, -0.03, 0.12 + sg * 0.10), c + V(-0.62, -0.03, 0.12 + sg * 0.21)], [0.035, 0.045, 0.008], n=6)
	tube(p, "bone_carved", [c + V(0.18, -0.09, 0.10), c + V(0.06, -0.12, -0.08), c + V(-0.10, -0.12, -0.20)], [0.055, 0.050, 0.010], n=6)
	sphere(p, "black", 0.016, c + V(0.42, -0.085, 0.24), seg=6, rings=4)
	for k, x in enumerate((-0.42, -0.08, 0.28)):
		pts = [c + V(x + 0.17 * math.cos(math.radians(a)) * (1 - i * 0.055), -0.05, -0.36 + 0.02 * k + 0.17 * math.sin(math.radians(a)) * (1 - i * 0.055)) for i, a in enumerate(range(-150, 260, 30))]
		tube(p, "bone_carved", pts, [0.035] * (len(pts) - 1) + [0.008], n=5)
	# inside the arch: shelves and a chest, in warm light
	box(p, "black", (2.4, 0.05, 2.1), (gx, gy + 1.02, 1.45), bevel=0.0)
	box(p, "flag", (2.6, 1.6, 0.08), (gx, gy + 0.25, 0.42), bevel=0.01)
	books(p, (gx - 0.62, gy + 0.50, 1.35), (0, -1, 0), 1.12, 1.75, 4)
	books(p, (gx + 0.62, gy + 0.50, 1.35), (0, -1, 0), 1.12, 1.75, 4)
	books(p, (gx - 1.14, gy + 0.10, 1.25), (1, 0, 0), 0.55, 1.55, 4)
	books(p, (gx + 1.14, gy + 0.10, 1.25), (-1, 0, 0), 0.55, 1.55, 4)
	box(p, "timber", (0.62, 0.42, 0.40), (gx - 0.78, gy - 0.02, 0.66), (0, 0, 8), bevel=0.03)
	for k in range(3):
		tube(p, "scroll", [(gx - 1.0, gy - 0.12 + 0.10 * k, 0.92), (gx - 0.55, gy - 0.06 + 0.10 * k, 0.92)], 0.05, n=7)
	lantern_big(p, V(gx, gy + 0.15, 2.35), 1.2)
	# banners either side of the door
	for sx in (-1, 1):
		q = V(gx + sx * (gw + 0.42), gy - 0.35, 2.72)
		tube(p, "brass", [q - V(0.36, 0, 0), q + V(0.36, 0, 0)], 0.045, n=8)
		for s_ in (-1, 1):
			sphere(p, "brass", 0.065, q + V(0.38 * s_, 0, 0), seg=8, rings=6)
		def f(u, v, q=q):
			return q + V((u - 0.5) * 0.52, -0.03 + 0.03 * math.sin(u * 6 + v * 3), -0.04 - 1.25 * v + (0.22 * (1 - abs(u - 0.5) * 2) if v > 0.999 else 0))
		hanging(p, "cloth_skin", f, 10, 10, lambda u, v, q_: (0.62, 0.42, 0.13) if min(u, 1 - u) < 0.08 or v < 0.04 else (0.030, 0.260, 0.265), out=lambda q_: V(0, -1, 0))
		w = q + V(0, -0.09, -0.62)
		for s_ in (-1, 1):
			slab(p, "paint_cream", [w + V(0, 0, -0.14), w + V(s_ * 0.05, 0, 0.0), w + V(s_ * 0.17, 0, 0.12)], (0, -1, 0), [0.05, 0.10, 0.02], 0.02, 0.0)
	# the dome over the crossing
	z0 = rz + 0.05
	for k in range(8):
		a = math.radians(22.5 + 45 * k)
		q = V(gx + math.cos(a) * 0.86, 0.2 + math.sin(a) * 0.86, 0)
		n = (math.cos(a), math.sin(a), 0)
		box(p, "window", (0.62, 0.05, 0.50), (q.x, q.y, z0 + 0.55), (0, 0, math.degrees(a) + 90), bevel=0.0)
		for z in (0.22, 0.86):
			box(p, "timber", (0.78, 0.18, 0.14), (q.x, q.y, z0 + z), (0, 0, math.degrees(a) + 90), bevel=0.015)
		e = V(gx + math.cos(a + math.radians(22.5)) * 0.95, 0.2 + math.sin(a + math.radians(22.5)) * 0.95, 0)
		beam(p, (e.x, e.y, z0 - 0.6), (e.x, e.y, z0 + 0.92), 0.13, 0.13, "timber", up=(math.cos(a), math.sin(a), 0))
		for m in range(1, 2):
			tube(p, "timber", [(q.x, q.y, z0 + 0.28), (q.x, q.y, z0 + 0.82)], 0.022, n=4)
		tube(p, "timber", [(q.x - n[1] * 0.30, q.y + n[0] * 0.30, z0 + 0.55), (q.x + n[1] * 0.30, q.y - n[0] * 0.30, z0 + 0.55)], 0.020, n=4)
		rib = [V(gx + math.cos(a + math.radians(22.5)) * 1.04 * math.cos(t), 0.2 + math.sin(a + math.radians(22.5)) * 1.04 * math.cos(t), z0 + 0.95 + 0.74 * math.sin(t)) for t in [i * 0.255 for i in range(7)]]
		tube(p, "timber_dark", rib, 0.045, n=5)
	lathe(p, "slate_teal", [(1.03, 0), (1.0, 0.13), (0.90, 0.36), (0.68, 0.56), (0.38, 0.69), (0.10, 0.74), (0.0, 0.74)], (gx, 0.2, z0 + 0.94), n=8, smooth=False, rot=(0, 0, 0))
	box(p, "timber_dark", (0.1, 0.1, 0.1), (gx, 0.2, z0 + 1.7), bevel=0.0)
	lathe(p, "brass", [(0.20, 0), (0.21, 0.06), (0.10, 0.12), (0.06, 0.28), (0.10, 0.34), (0.05, 0.40)], (gx, 0.2, z0 + 1.66), n=12, smooth=False)
	gc = V(gx, 0.2, z0 + 2.34)
	torus(p, "brass", 0.30, 0.030, gc, rot=(90, 0, 20), seg=22, segr=6)
	torus(p, "brass", 0.40, 0.030, gc, rot=(22, 14, 0), seg=24, segr=6)
	lathe(p, "brass", [(0.05, -0.32), (0.10, -0.16), (0.13, 0.02), (0.08, 0.16), (0.05, 0.22), (0.08, 0.29), (0.0, 0.40)], gc, n=12)
	# a stone chimney
	for k in range(7):
		box(p, "stone" if k % 2 else "lh_warm", (0.64, 0.60, 0.29), (2.35, 0.75, 3.05 + 0.30 * k), (0, 0, rnd(-3, 3)), bevel=0.04, tint=rnd(0.7, 0.95))
	box(p, "stone", (0.78, 0.74, 0.14), (2.35, 0.75, 5.10), bevel=0.04, tint=0.8)
	box(p, "stone", (2.3, 0.8, 0.22), (gx, gy - 0.75, 0.26), bevel=0.04)
	box(p, "stone", (2.7, 0.8, 0.18), (gx, gy - 1.15, 0.10), bevel=0.04)


def pc_whale_ribs(pc):
	"""the ribs of a whale, stood up in a row to be walked under"""
	p = pc.name
	n = 7
	for k in range(n):
		y = -4.2 + 1.40 * k
		h = 3.35 * (1.0 - 0.030 * abs(k - 2.5) ** 1.6) * (0.98 + 0.03 * math.sin(k * 2.1))
		w = 2.05 * (1.0 - 0.028 * abs(k - 2.5) ** 1.6)
		for sx in (-1, 1):
			gz = pc.ground(sx * w, y)
			r_ = []
			for i in range(8):
				t = math.radians(90 * i / 7)
				x = sx * w * math.cos(t) ** 0.78
				r_.append((x, y + 0.30 * math.sin(t) - 0.12, gz + 0.30 + (h - 0.30) * math.sin(t) ** 0.92, 0.0 + 0.225 - 0.085 * (i / 7) + 0.05 * (i == 0)))
			sk = Skin([(*q[:3], q[3], q[3] * 0.72, q[3] * 0.72) for q in r_], up=(0, 1, 0), bump=lambda u, a, q: 0.018 * noise.noise(q * 3.2), fine=60)
			sk.lay(p, "bone_skin", lambda q, u, a, nn: mix(mix((0.68, 0.58, 0.41), (0.82, 0.74, 0.57), 0.5 + fbm(q, 2.0) * 1.2), (0.36, 0.34, 0.10), step(0.12, 0.40, fbm(q, 1.3, 7.0) + (0.12 if u < 0.25 else 0)) * 0.7), 18, 12, caps=True)
			box(p, "stone", (0.72, 0.62, 0.52), (sx * (w + 0.02), y - 0.12, gz + 0.10), (0, 0, rnd(-6, 6)), bevel=0.05, tint=rnd(0.85, 1.08))
		# a vertebra to hold each pair together
		z = h + pc.ground(0, y) + 0.05
		lathe(p, "bone_skin", [(0.0, -0.40), (0.27, -0.40), (0.30, -0.34), (0.20, -0.10), (0.20, 0.10), (0.30, 0.34), (0.27, 0.40), (0.0, 0.40)], (0, y + 0.18, z), n=11, rot=(90, 0, 0), smooth=False, tint=1.75)
		for a in (-58, 0, 58):
			d = V(math.sin(math.radians(a)), 0.28, math.cos(math.radians(a)))
			slab(p, "bone_skin", [V(0, y + 0.18, z) + d * 0.14, V(0, y + 0.18, z) + d * 0.36, V(0, y + 0.18, z) + d * 0.52], (0, -1, 0.2), [0.20, 0.17, 0.10], 0.10, 0.01, 1.7)


def pc_fossil_table(pc):
	"""two ammonites on a sloping stone, in a timber frame"""
	p = pc.name
	T = Matrix.Translation((0, 0, 0.78)) @ Matrix.Rotation(math.radians(24), 4, 'X')
	def top():
		box(p, "tile_sand", (1.75, 0.95, 0.12), (0, 0, 0), bevel=0.02)
		for a, b in (((-0.93, -0.53), (0.93, -0.53)), ((-0.93, 0.53), (0.93, 0.53)), ((-0.93, -0.53), (-0.93, 0.53)), ((0.93, -0.53), (0.93, 0.53))):
			beam(p, (*a, 0.02), (*b, 0.02), 0.13, 0.20, "timber")
		for sx in (-1, 1):
			for sy in (-1, 1):
				brass_corner(p, (sx * 0.93, sy * 0.53, 0.03), (0.22, 0.22, 0.24))
		for cx in (-0.42, 0.42):
			pts = []
			for i in range(46):
				t = i / 45
				a = t * 2.6 * math.tau
				r = 0.32 * (1 - t) ** 0.85 + 0.02
				pts.append((V(cx + math.cos(a) * r, math.sin(a) * r * 0.95, 0.08), 0.085 * (1 - t) ** 0.8 + 0.012))
			tube(p, "bone_carved", [q for q, _ in pts], [r_ * (1.10 if i % 2 else 0.86) for i, (_, r_) in enumerate(pts)], n=7, smooth=False, tint=0.72)
	turned(p, T, top)
	for sx in (-1, 1):
		for sy in (-1, 1):
			beam(p, (sx * 0.78, sy * 0.40, -0.1), (sx * 0.78, sy * 0.40, 0.74 + sy * 0.16), 0.15, 0.15, "timber_dark", up=(0, 1, 0))
			box(p, "brass_old", (0.19, 0.19, 0.12), (sx * 0.78, sy * 0.40, 0.05), bevel=0.012)
		beam(p, (sx * 0.78, -0.4, 0.32), (sx * 0.78, 0.4, 0.32), 0.09, 0.10, "timber_dark")


def pc_vertebra(pc):
	"""one bone of the back, on a plinth with a brass plate"""
	p = pc.name
	g = pc.ground(0, 0)
	box(p, "stone", (1.05, 0.95, 0.60), (0, 0, g + 0.18), bevel=0.05)
	box(p, "kerb", (1.18, 1.06, 0.12), (0, 0, g + 0.50), bevel=0.03)
	box(p, "brass_old", (0.42, 0.03, 0.18), (0, -0.49, g + 0.24), bevel=0.01)
	c = V(0, 0, g + 0.98)
	torus(p, "bone_skin", 0.27, 0.115, c, rot=(82, 0, 0), seg=16, segr=8, tint=1.8)
	cyl(p, "black", 0.18, 0.04, c + V(0, 0.02, 0), n=14, rot=(82, 0, 0))
	for a in (0, 72, 135, 225, 288):
		d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
		tube(p, "bone_skin", [c + d * 0.24, c + d * 0.42, c + d * 0.60], [0.15, 0.10, 0.075], n=7, smooth=False, tint=1.75)


# ------------------------------------------------------------------ The Moon Well, and the library under it
NIGHT, NIGHT2 = (0.042, 0.070, 0.215), (0.075, 0.115, 0.310)
GILT = (0.66, 0.46, 0.15)


def gilt_ring(p, c, r, w=0.030, z=0.0, seg=60):
	torus(p, "brass", r, w, V(c) + V(0, 0, z), seg=seg, segr=4, smooth=False)


def flat_star(p, c, r, n=8, mat="brass", h=0.03, turn=0.0):
	pts = [(math.cos(turn + k * math.pi / n) * (r if k % 2 == 0 else r * 0.36), math.sin(turn + k * math.pi / n) * (r if k % 2 == 0 else r * 0.36)) for k in range(2 * n)]
	poly_prism(p, mat, pts, h, c, bevel=0.0)


def flat_moon(p, c, r, phase, h=0.03, field=True, turn=0.0):
	"""a gilt moon let into a floor or a rim, in a blue field with a brass edge"""
	c = V(c)
	if field:
		cyl(p, "tile_night", r * 1.28, h, c, n=26)
		torus(p, "brass", r * 1.30, r * 0.09, c + V(0, 0, h), seg=28, segr=5)
	pts = []
	for k in range(17):
		a = math.radians(-90 + 180 * k / 16)
		pts.append((math.cos(a) * r, math.sin(a) * r))
	for k in range(1, 16):
		a = math.radians(90 - 180 * k / 16)
		pts.append((math.cos(a) * r * (1 - 2 * phase), math.sin(a) * r))
	if phase > 0.01:
		q = [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)) for x, y in pts]
		poly_prism(p, "paint_moon", q, h * 1.4, c, bevel=0.0)


def marble_post(p, x, y, z0, h, r=0.20, gilt=True):
	"""a marble column on a square foot, with a gilt capital"""
	box(p, "marble_warm", (r * 3.0, r * 3.0, 0.20), (x, y, z0 + 0.10), bevel=0.03)
	lathe(p, "marble_warm", [(r * 1.35, 0.20), (r * 1.40, 0.28), (r * 1.12, 0.36), (r * 1.02, 0.42), (r * 0.92, h - 0.42), (r * 0.98, h - 0.36)], (x, y, z0), n=14, tint=rnd(0.92, 1.05))
	if gilt:
		lathe(p, "brass", [(r * 1.0, h - 0.40), (r * 1.18, h - 0.36), (r * 1.02, h - 0.31), (r * 1.10, h - 0.22), (r * 1.55, h - 0.06), (r * 1.60, h)], (x, y, z0), n=12, smooth=False)
		for k in range(8):
			a = k * math.pi / 4
			tube(p, "brass", [V(x, y, z0 + h - 0.30) + around(r * 1.05, a, 0), V(x, y, z0 + h - 0.16) + around(r * 1.35, a, 0), V(x, y, z0 + h - 0.10) + around(r * 1.62, a, 0)], [r * 0.20, r * 0.26, r * 0.05], n=5)
	else:
		box(p, "marble_warm", (r * 3.0, r * 3.0, 0.18), (x, y, z0 + h - 0.09), bevel=0.03)


def arch_stones(p, a, b, z, rise, w=0.42, d=0.46, mat="marble_warm", n=9):
	"""a round arch of cut stones between the tops of two posts"""
	a, b = V(*a), V(*b)
	m, half = (a + b) * 0.5, (b - a).length / 2
	s = (b - a).normalized()
	yaw = math.degrees(math.atan2(s.y, s.x))
	for k in range(n):
		t = math.pi * (k + 0.5) / n
		q = m + s * (-math.cos(t) * half) + V(0, 0, z + math.sin(t) * rise)
		box(p, mat, (math.pi * (half + rise) / 2 / n * 1.04, d, w), q, (0, math.degrees(t) - 90 if False else -(90 - math.degrees(t)), yaw) if False else (0, 0, 0), bevel=0.03) if False else None
		up = V(0, 0, math.sin(t) * half) + s * (-math.cos(t) * rise)
		up = up.normalized()
		al = (s * (math.sin(t) * half) + V(0, 0, math.cos(t) * rise)).normalized()
		L = math.pi * (half + rise) / 2 / n * 0.53
		slab(p, mat, [q - al * L - up * w * 0.5, q + al * L - up * w * 0.5], up, d, w, 0.0, rnd(0.88, 1.10))
	return m + V(0, 0, z + rise)


def pc_moon_well(pc):
	"""the open well: a blue and gilt rim with the moon on it four times, a stair winding down, and arches round it"""
	p = pc.name
	rin, rout, hr = 1.52, 2.42, 0.40
	gap = math.radians(34)
	n = 30
	for k in range(n):
		a0, a1 = -math.pi / 2 + gap + (math.tau - 2 * gap) * k / n, -math.pi / 2 + gap + (math.tau - 2 * gap) * (k + 1) / n
		flat_wedge(p, "marble_warm", rin, rin + 0.24, a0 + 0.004, a1 - 0.004, hr + 0.2, (0, 0, hr), bev=0.02)
		flat_wedge(p, "marble_warm", rout - 0.20, rout, a0 + 0.003, a1 - 0.003, hr + 0.2, (0, 0, hr), bev=0.02)
		flat_wedge(p, "tile_night", rin + 0.24, rout - 0.20, a0, a1, 0.12, (0, 0, hr - 0.015), bev=0.0, tint=rnd(0.85, 1.2))
	arcp = lambda r, z: [around(r, -math.pi / 2 + gap + (math.tau - 2 * gap) * i / 50, z) for i in range(51)]
	for r in (rin + 0.25, rout - 0.21, (rin + rout) / 2 + 0.02):
		tube(p, "brass", arcp(r, hr - 0.005), 0.018 if r != (rin + rout) / 2 + 0.02 else 0.008, n=4)
	mid = (rin + rout) / 2 + 0.02
	for a, ph, tn in ((90, 1.0, 0), (0, 0.22, 0), (180, 0.22, math.pi)):
		flat_moon(p, around(mid, math.radians(a), hr), 0.27, ph, 0.03, True, tn)
	for a in (28, 62, 118, 152, 208, 332):
		flat_star(p, around(mid, math.radians(a), hr - 0.01), 0.15, 6, h=0.02, turn=a)
	# down inside: stone courses, gilt hoops, a stair, and stars at the bottom
	deep = pc.ground(0, 0) + 0.10
	for k in range(9):
		z1 = hr - 0.02 - (hr - deep) * k / 9
		z0 = hr - 0.02 - (hr - deep) * (k + 1) / 9
		m = 22
		for j in range(m):
			a = (j + 0.5 * (k % 2)) * math.tau / m
			if k == 0 and abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < gap:
				continue
			q = around(rin + 0.10, a, (z0 + z1) / 2)
			box(p, "marble_warm", (math.tau * rin / m * 1.04, 0.22, (z1 - z0) * 0.97), tuple(q), (0, 0, math.degrees(a) + 90), bevel=0.02, tint=rnd(0.62, 0.86) * (1 - 0.045 * k))
	for z in (-0.55, -1.35, -2.15, -2.90):
		if z > deep:
			torus(p, "brass", rin - 0.01, 0.022, (0, 0, z), seg=44, segr=4)
	cyl(p, "tile_night", rin, 0.06, (0, 0, deep - 0.02), n=30)
	flat_star(p, (0, 0, deep + 0.04), 0.52, 8, h=0.02)
	steps = 18
	for k in range(steps):
		a0 = -math.pi / 2 + gap * 0.9 + k * math.radians(23)
		z = 0.02 - (0.02 - deep - 0.10) * (k + 0.5) / steps
		flat_wedge(p, "marble_warm", 0.34, rin - 0.02, a0, a0 + math.radians(24.5), 0.20, (0, 0, z), tint=rnd(0.80, 1.0) * (1 - 0.018 * k))
		if k > 2:
			q = around(0.40, a0 + 0.2, 0)
			box(p, "marble_warm", (0.16, 0.16, 0.46), (q.x, q.y, z + 0.20), (0, 0, math.degrees(a0)), bevel=0.02, tint=0.85)
	# the threshold, with a star, and a lamp either side of it
	for r0, r1, m in ((rin, rout, 5),):
		for k in range(m):
			a0 = -math.pi / 2 - gap + 2 * gap * k / m
			flat_wedge(p, "marble_warm", r0 - 0.02, r1, a0 + 0.004, a0 + 2 * gap / m - 0.004, 0.14, (0, 0, 0.07), tint=rnd(0.95, 1.1))
	flat_star(p, (0, -mid, 0.075), 0.30, 8, h=0.02)
	for r in (rin + 0.10, rout - 0.10):
		tube(p, "brass", [around(r, -math.pi / 2 - gap + 0.05 + (2 * gap - 0.1) * i / 12, 0.08) for i in range(13)], 0.016, n=4)
	for sx in (-1, 1):
		q = around((rin + rout) / 2, -math.pi / 2 + sx * (gap + 0.10), 0)
		box(p, "marble_warm", (0.74, 0.74, 0.98), (q.x, q.y, 0.40), (0, 0, sx * 38), bevel=0.04)
		box(p, "marble_warm", (0.90, 0.90, 0.13), (q.x, q.y, 0.95), (0, 0, sx * 38), bevel=0.03)
		f = around(1, -math.pi / 2 + sx * 0.66, 0)
		cyl(p, "paint_moon", 0.17, 0.03, V(q.x, q.y, 0.48) + V(math.sin(math.radians(sx * 38)), -math.cos(math.radians(sx * 38)), 0) * 0.37, n=16, rot=(90, 0, sx * 38))
		torus(p, "brass", 0.19, 0.022, V(q.x, q.y, 0.48) + V(math.sin(math.radians(sx * 38)), -math.cos(math.radians(sx * 38)), 0) * 0.385, rot=(90, 0, sx * 38), seg=18, segr=5)
		lathe(p, "brass", [(0.20, 0), (0.21, 0.05), (0.14, 0.08), (0.15, 0.12)], (q.x, q.y, 1.02), n=14, smooth=False)
		lathe(p, "lamp_glass", [(0.13, 0.12), (0.175, 0.24), (0.175, 0.40), (0.13, 0.52)], (q.x, q.y, 1.02), n=12)
		for k in range(6):
			a = k * math.pi / 3
			tube(p, "brass", [V(q.x, q.y, 1.02) + around(0.135, a, 0.12), V(q.x, q.y, 1.02) + around(0.185, a, 0.32), V(q.x, q.y, 1.02) + around(0.135, a, 0.52)], 0.015, n=4)
		lathe(p, "brass", [(0.19, 0.50), (0.19, 0.55), (0.12, 0.66), (0.05, 0.70), (0.07, 0.76), (0.0, 0.84)], (q.x, q.y, 1.02), n=14, smooth=False)
	# four arches, two each side, holding the heavens up between them
	for sx in (-1, 1):
		for y, tw in ((-1.55, -1), (1.90, 1)):
			A, B = (sx * 3.30, y - 0.85 * 0.4, 0), (sx * 4.35, y + 0.85 * 0.4 * tw * -1 + 0.6, 0)
			A, B = (sx * 3.15, y - 0.35, 0), (sx * 4.55, y + 0.35, 0)
			for q in (A, B):
				marble_post(p, q[0], q[1], pc.ground(q[0], q[1]), 3.05, 0.205)
			top = arch_stones(p, A, B, 3.02 + pc.ground(A[0], A[1]) * 0, 0.85, 0.40, 0.52)
			c = (V(*A) + V(*B)) * 0.5 + V(0, 0, 3.02 + 0.80)
			f = V(sx * 0.35, -1, 0).normalized() if False else V(-0.24 * sx * -1, -1, 0).normalized()
			cyl(p, "tile_night", 0.17, 0.05, c + V(0, -0.27, 0), n=16, rot=(90, 0, 0))
			torus(p, "brass", 0.18, 0.028, c + V(0, -0.30, 0), rot=(90, 0, 0), seg=18, segr=5)
		for y in (-1.45, 1.85):
			pts = curve([(sx * 3.80, y, 3.80), (sx * 3.05, y * 0.72, 3.98), (sx * 2.45, y * 0.36, 4.42), (sx * 2.06, 0, 4.78)], 10)
			tube(p, "marble_warm", [V(*q) for q in pts], [0.24, 0.225, 0.205, 0.19, 0.175, 0.165, 0.155, 0.15, 0.145, 0.14, 0.14], n=8)
		cyl(p, "brass", 0.22, 0.40, (sx * 1.98, 0, 4.78), n=14, rot=(0, sx * -90, 0), bevel=0.02)
		torus(p, "brass_old", 0.23, 0.05, (sx * 1.86, 0, 4.78), rot=(0, 90, 0), seg=18, segr=6)
	# vines up the posts
	for sx in (-1, 1):
		for y in (-1.90, 2.25):
			q = V(sx * (3.15 if y < 0 else 4.55), y if y < 0 else 2.25, 0)
			pts = [q + around(0.24, 1.2 * i + sx, 0.25 + 0.36 * i) for i in range(9)]
			tube(p, "bark", [V(*w) for w in curve([tuple(w) for w in pts], 30)], [0.055 - 0.0011 * i for i in range(31)], n=5)


def pc_moon_library(pc):
	"""a round room under the ground: curved shelves, a table of moons, one very large book, and the stair back up"""
	p = pc.name
	R, H = 4.7, 3.3
	# the floor: night-blue stone in rings, a gilt moon and a scatter of stars
	for r0, r1, n in ((0.0, 0.9, 8), (0.9, 1.8, 14), (1.8, 2.7, 20), (2.7, 3.6, 26), (3.6, 4.75, 32)):
		for k in range(n):
			flat_wedge(p, "tile_night", r0 + 0.010 * (r0 > 0), r1 - 0.010, (k + 0.012) * math.tau / n, (k + 0.988) * math.tau / n, 0.14, (0, 0, 0.055 + rnd(-0.004, 0.004)), bev=0.0, tint=rnd(0.80, 1.25))
	for r in (2.35, 3.15, 3.95):
		tube(p, "brass", [around(r, i * math.tau / 60, 0.060) for i in range(61)], 0.022 if r != 3.15 else 0.030, n=4)
	flat_moon(p, (-0.35, -1.55, 0.05), 1.05, 0.22, 0.02, False, math.radians(-118))
	for a, r, s_ in ((-160, 2.75, 0.20), (-140, 2.75, 0.16), (-122, 2.75, 0.20), (-103, 2.75, 0.17), (-85, 2.75, 0.24), (-66, 2.75, 0.17), (-47, 2.75, 0.20), (160, 2.75, 0.17), (-20, 2.75, 0.17)):
		flat_star(p, around(r, math.radians(a), 0.055), s_, 8, h=0.016)
	# the wall: high behind, coming down in steps to an open front
	def top(a):
		d = abs((math.degrees(a) - 90 + 180) % 360 - 180)
		return H if d < 78 else (2.45 if d < 100 else (1.55 if d < 122 else (0.80 if d < 152 else 0.0)))
	n = 44
	for k in range(n):
		a = (k + 0.5) * math.tau / n
		h = top(a)
		if h < 0.1:
			continue
		rows = max(1, int(round((h + 0.9) / 0.42)))
		for j in range(rows):
			z = -0.9 + (h + 0.9) * (j + 0.5) / rows
			q = around(R + 0.36, a + (0.5 * math.tau / n if j % 2 else 0), z)
			box(p, "marble_warm", (math.tau * (R + 0.36) / n * 1.02, 0.52, (h + 0.9) / rows * 0.985), tuple(q), (0, 0, math.degrees(a + (0.5 * math.tau / n if j % 2 else 0)) + 90), bevel=0.03, tint=rnd(0.80, 1.06))
		q = around(R + 0.36, a, h + 0.10)
		box(p, "marble_warm", (math.tau * (R + 0.36) / n * 0.985, 0.72, 0.22), tuple(q), (0, 0, math.degrees(a) + 90 + rnd(-1, 1)), bevel=0.04, tint=rnd(0.95, 1.15))
	# bays with shelves between marble posts
	posts = (18, 50, 78, 112, 142, 172)
	for a in posts:
		q = around(R - 0.28, math.radians(a), 0)
		marble_post(p, q.x, q.y, 0.05, 2.35 if 30 < a < 150 else 1.95, 0.17)
	for a0, a1, kind in ((50, 78, "books"), (78, 112, "books"), (18, 50, "books"), (142, 172, "books"), (112, 142, "stair")):
		A, B = around(R - 0.25, math.radians(a0), 0), around(R - 0.25, math.radians(a1), 0)
		hh = 2.35 if a0 >= 50 and a1 <= 142 else 1.95
		if a0 == 142 or a0 == 18:
			hh = 2.0
		top_ = arch_stones(p, tuple(A), tuple(B), hh + 0.02, 0.62, 0.30, 0.42, n=9)
		m = around(R - 0.52, math.radians((a0 + a1) / 2), hh + 0.70 + 0.02)
		nn = around(-1, math.radians((a0 + a1) / 2), 0)
		if kind == "books":
			c = around(R - 0.02, math.radians((a0 + a1) / 2), 0)
			w = (B - A).length - 0.32
			books(p, (c.x, c.y, 0.08 + (hh + 0.30) / 2), nn, w, hh + 0.30, 4)
		cyl(p, "tile_night", 0.23, 0.05, m, n=18, rot=rot_to(nn))
		torus(p, "brass", 0.24, 0.032, m + nn * 0.03, rot=rot_to(nn), seg=20, segr=5)
		s = V(0, 0, 1).cross(nn).normalized()
		cr = [m + nn * 0.06 + (s * math.cos(t) + V(0, 0, 1) * math.sin(t)) * 0.13 for t in [math.radians(60 + 30 * i) for i in range(9)]]
		tube(p, "paint_moon", cr, [0.004, 0.022, 0.034, 0.042, 0.045, 0.042, 0.034, 0.022, 0.004], n=6)
	# the stair, going round and up into the dark
	for k in range(9):
		a = math.radians(136 - 3.2 * k)
		q = around(R - 0.95 + 0.16 * k, math.radians(127) - 0.035 * (k - 4), 0.10 + 0.235 * k)
		box(p, "marble_warm", (1.35 - 0.03 * k, 0.40, 0.235), tuple(q), (0, 0, 127 - 90 - 3 * k), bevel=0.025, tint=rnd(0.86, 1.05) * (1 - 0.05 * k))
	# lamps on the wall
	for a in (8, 178):
		c = around(R - 0.02, math.radians(a), 1.55)
		nn = around(-1, math.radians(a), 0)
		slab(p, "brass", [c + V(0, 0, -0.30), c + V(0, 0, 0.30)], nn, 0.18, 0.05, 0.0, 1.1)
		lantern_big(p, c + nn * 0.30 + V(0, 0, 0.55), 1.9)
		tube(p, "brass", [c + V(0, 0, 0.18), c + nn * 0.20 + V(0, 0, 0.62), c + nn * 0.30 + V(0, 0, 0.56)], 0.03, n=6)
	# the table of moons
	c = V(-0.55, 0.95, 0.05)
	cyl(p, "tile_night", 1.10, 0.05, c + V(0, 0, 0.98), n=36)
	torus(p, "brass", 1.14, 0.085, c + V(0, 0, 0.98), seg=40, segr=7)
	for r in (0.35, 0.62, 0.98):
		torus(p, "brass", r, 0.010, c + V(0, 0, 1.032), seg=36, segr=4)
	for k in range(12):
		a = k * math.tau / 12
		ph = abs(((k / 12) * 2) % 2 - 1)
		flat_moon(p, c + around(0.80, a, 1.03), 0.105, ph, 0.012, False, 0 if k < 6 else math.pi)
		tube(p, "brass", [c + around(0.35, a, 1.033), c + around(0.62, a, 1.033)], 0.006, n=3)
	for k in range(4):
		a = math.radians(45 + 90 * k)
		pts = [c + around(0.98, a, 0.92), c + around(1.02, a, 0.62), c + around(0.72, a, 0.38), c + around(0.80, a, 0.12), c + around(0.98, a, 0.03)]
		tube(p, "brass", [V(*q) for q in curve([tuple(q) for q in pts], 14)], [0.095 - 0.003 * i for i in range(15)], n=7)
		sphere(p, "brass", 0.085, c + around(1.0, a, 0.08), seg=9, rings=6)
	gear(p, c + V(0, 0, 0.36), 0.46, 0.07, 18, rot=(0, 0, 0))
	lathe(p, "brass", [(0.20, 0.05), (0.12, 0.12), (0.09, 0.40), (0.12, 0.86), (0.24, 0.94)], c, n=12, smooth=False)
	gl = c + V(0, 0, 1.45)
	lathe(p, "brass", [(0.17, 0), (0.17, 0.03), (0.06, 0.07), (0.04, 0.16)], c + V(0, 0, 1.03), n=12, smooth=False)
	bm = sphere(p, "shell_moon", 0.20, gl, seg=16, rings=11)
	torus(p, "brass", 0.31, 0.022, gl, rot=(90, 0, 12), seg=26, segr=5)
	torus(p, "brass", 0.27, 0.018, gl, rot=(28, 10, 0), seg=26, segr=5)
	tube(p, "brass", [gl + V(0, 0, 0.30), gl + V(0, 0, 0.42)], [0.030, 0.006], n=6)
	# nothing at all outside the walls
	lathe(p, "void", [(R + 0.70, 0.0), (R + 1.3, 0.12), (22.0, 0.12)], (0, 0, 0.02), n=40, smooth=False)
	# rope and bollards at the threshold
	for sx in (-1, 1):
		lathe(p, "brass_old", [(0.19, 0), (0.19, 0.08), (0.11, 0.12), (0.11, 0.30), (0.21, 0.36), (0.22, 0.44), (0.12, 0.50), (0.0, 0.51)], (sx * 0.95, -5.0, 0.06), n=14, smooth=False)
		q = around(R + 0.36, math.radians(-90 + sx * 31), 0.95)
		rope(p, sag((sx * 0.95, -5.0, 0.42), tuple(q), 0.30, 9), 0.045, "cloth_gold")
		for k in range(4):
			a = math.radians(-90 + sx * (4 + 7 * k))
			flat_wedge(p, "marble_warm", R - 0.05, R + 1.15, a - math.radians(3.45), a + math.radians(3.45), 0.9, (0, 0, 0.055), tint=rnd(0.86, 1.08))


kit.PAL.update({
	"void": ((0.0015, 0.0018, 0.004), 1.0, 0.0, None, 0, 0.0),
	"tile_night": ((0.075, 0.120, 0.330), 0.55, 0.0, None, 0, 0.0),
	"marble_warm": ((0.70, 0.61, 0.52), 0.72, 0.0, None, 0, 0.30),
	"shell_moon": ((0.76, 0.72, 0.64), 0.75, 0.0, (0.55, 0.50, 0.40), 0.35, 0.0),
	"plaster_cream": ((0.66, 0.58, 0.46), 0.94, 0.0, None, 0, 0.35),
	"slate_teal": ((0.105, 0.205, 0.205), 0.80, 0.0, None, 0, 0.55),
	"book_a": ((0.30, 0.055, 0.045), 0.8, 0.0, None, 0, 0.0), "book_b": ((0.055, 0.115, 0.215), 0.8, 0.0, None, 0, 0.0), "book_c": ((0.10, 0.19, 0.11), 0.8, 0.0, None, 0, 0.0),
	"bone_carved": ((0.72, 0.62, 0.46), 0.80, 0.0, None, 0, 0.0), "bone_skin": ((0.40, 0.345, 0.255), 0.80, 0.0, None, 0, 0.0),
	"tile_sand": ((0.62, 0.53, 0.40), 0.92, 0.0, None, 0, 0.0),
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


def it_moonwater():
	"""the well as it is found: full to the brim, with the front of the rim shut"""
	reset(64)
	part("it")
	part("water", "it", (0, 0, 0))
	part("gate", "it", (0, 0, 0))
	cyl("water", "moon_water", 1.56, 0.05, (0, 0, 0.20), n=40)
	for k in range(5):
		a = 0.7 + k * 1.3
		torus("water", "moon_glint", 0.25 + 0.22 * k, 0.006, (0.1 * math.cos(a), 0.1 * math.sin(a), 0.252), seg=36, segr=3, arc=0.62, rot=(0, 0, 70 * k))
	rin, rout, hr, gap = 1.52, 2.42, 0.40, math.radians(34)
	for k in range(6):
		a0, a1 = -math.pi / 2 - gap + 2 * gap * k / 6, -math.pi / 2 - gap + 2 * gap * (k + 1) / 6
		flat_wedge("gate", "marble_warm", rin, rin + 0.24, a0 + 0.004, a1 - 0.004, hr + 0.4, (0, 0, hr), bev=0.02)
		flat_wedge("gate", "marble_warm", rout - 0.20, rout, a0 + 0.003, a1 - 0.003, hr + 0.4, (0, 0, hr), bev=0.02)
		flat_wedge("gate", "tile_night", rin + 0.24, rout - 0.20, a0, a1, 0.12, (0, 0, hr - 0.015), bev=0.0)
	for r in (rin + 0.25, rout - 0.21):
		tube("gate", "brass", [around(r, -math.pi / 2 - gap + 2 * gap * i / 12, hr - 0.005) for i in range(13)], 0.018, n=4)
	flat_moon("gate", around((rin + rout) / 2 + 0.02, -math.pi / 2, hr), 0.27, 0.0, 0.03)
	build_objects()
	ss = lambda x: max(0.0, min(1.0, x)) ** 2 * (3 - 2 * max(0.0, min(1.0, x)))
	anims({"open": (80, {"water": lambda ph: ((0, 0, -3.6 * ss(ph * 1.1)), (0, 0, 80 * ph), None), "gate": lambda ph: ((0, 0, -1.1 * ss(ph * 1.8 - 0.8)), None, None)})}, n=16)
	export("it_moonwater", ao_dist=0.25)


def armillary():
	"""the heavens in brass, turning slowly round a moon with a light in it"""
	from skin import hoop
	reset(65)
	part("root")
	part("a", "root", (0, 0, 0))
	part("b", "a", (0, 0, 0))
	part("c", "b", (0, 0, 0))
	hoop("root", (0, 0, 0), (0, 1, 0), 1.72, 0.13, 0.07, "brass", 60)
	hoop("a", (0, 0, 0), (1, 0.0, 0.0), 1.55, 0.11, 0.06, "brass", 56)
	hoop("a", (0, 0, 0), (0.55, 0.2, 1.0), 1.46, 0.24, 0.05, "brass", 56, marks=24)
	hoop("b", (0, 0, 0), (0.2, 1.0, 0.45), 1.24, 0.10, 0.055, "brass", 50)
	hoop("b", (0, 0, 0), (-0.8, 0.1, 0.7), 1.14, 0.09, 0.05, "brass", 48)
	hoop("c", (0, 0, 0), (0.6, 0.7, -0.4), 0.92, 0.08, 0.045, "brass", 44)
	sphere("c", "moon_lamp", 0.46, (0, 0, 0), seg=24, rings=16)
	kit.R.seed(3)
	for k in range(9):
		d = V(rnd(-1, 1), rnd(-1, 1), rnd(-0.6, 1)).normalized()
		cyl("c", "moon_dint", rnd(0.05, 0.11), 0.008, d * 0.456, n=12, rot=rot_to(d))
	tube("root", "brass_old", [(0, 0, -1.72), (0, 0, 1.72)], 0.035, n=7)
	tube("root", "brass_old", [(-1.86, 0, 0), (1.86, 0, 0)], 0.045, n=7)
	lathe("root", "brass", [(0.10, 0), (0.24, 0.05), (0.20, 0.12), (0.09, 0.18), (0.13, 0.28), (0.05, 0.36), (0.09, 0.44), (0.0, 0.62)], (0, 0, 1.76), n=14, smooth=False)
	lathe("root", "brass", [(0.0, -0.78), (0.10, -0.62), (0.07, -0.52), (0.20, -0.44), (0.16, -0.34), (0.40, -0.26), (0.40, -0.14), (0.20, -0.08), (0.12, 0.0)], (0, 0, -1.70), n=18, smooth=False)
	gear("root", (0, 0, -1.90), 0.42, 0.06, 26, rot=(0, 0, 0))
	build_objects()
	anims({"idle": (240, {"a": lambda ph: (None, (360 * ph, 0, 0), None), "b": lambda ph: (None, (0, -360 * ph, 0), None), "c": lambda ph: (None, (0, 0, 360 * ph), None)})}, n=24)
	export("armillary", ao_dist=0.3)


def it_moonbook():
	"""a book nearly as big as the girl, open on a gilt stand"""
	reset(66)
	part("it")
	part("page", "it", (0, 0.02, 1.02))
	box("it", "brass_old", (0.80, 0.66, 0.12), (0, 0.05, 0.10), bevel=0.04)
	for sx in (-1, 1):
		for sy in (-1, 1):
			sphere("it", "brass", 0.085, (sx * 0.36, 0.05 + sy * 0.28, 0.06), seg=9, rings=6)
	lathe("it", "brass", [(0.26, 0.14), (0.24, 0.20), (0.12, 0.26), (0.10, 0.40), (0.17, 0.50), (0.11, 0.60), (0.13, 0.74), (0.24, 0.80)], (0, 0.05, 0), n=16, smooth=False)
	T = Matrix.Translation((0, 0.05, 0.90)) @ Matrix.Rotation(math.radians(24), 4, 'X')
	def desk():
		box("it", "brass_old", (1.50, 1.02, 0.07), (0, 0, 0), bevel=0.02)
		box("it", "brass", (1.50, 0.07, 0.12), (0, -0.50, 0.04), bevel=0.015)
		box("it", "book_b", (1.36, 0.90, 0.05), (0, 0.02, 0.06), bevel=0.012)
		for sx in (-1, 1):
			g = [[V(sx * 0.64 * i / 8, -0.40 + 0.84 * j / 6, 0.085 + 0.085 * math.sin(math.pi * min(1, i / 8 * 0.9 + 0.08)) ** 0.7) for j in range(7)] for i in range(9)]
			edge = lambda i, j, sx=sx: (0.80, 0.70, 0.52) if i in (0, 7) or j in (0, 5) else (0.045, 0.080, 0.235)
			lay("it", "scroll", g, smooth=False, out=lambda c: V(0, 0, 1), crisp=edge)
			lay("it", "scroll", [[V(q.x, q.y, 0.08) for q in g[8]], g[8]], smooth=False, out=lambda c, sx=sx: V(sx, 0, 0), crisp=lambda i, j: (0.70, 0.60, 0.44))
			lay("it", "scroll", [[V(r_[0].x, r_[0].y, 0.08) for r_ in g], [r_[0] for r_ in g]], smooth=False, out=lambda c: V(0, -1, 0), crisp=lambda i, j: (0.72 - 0.06 * (j % 2), 0.62, 0.46))
		c = V(0.33, 0.02, 0.19)
		cyl("it", "paint_moon", 0.22, 0.012, c, n=24, rot=(0, -4, 0))
		torus("it", "brass", 0.25, 0.010, c + V(0, 0, 0.008), rot=(0, -4, 0), seg=28, segr=4)
		for k in range(5):
			flat_moon("it", V(-0.46 + 0.075 * k, 0.17 + 0.055 * math.sin(math.pi * k / 4), 0.172), 0.034, (0.1, 0.3, 0.5, 0.75, 1.0)[k], 0.010, False)
		for r in (0.10, 0.17):
			torus("it", "brass", r, 0.005, (-0.32, -0.12, 0.178), seg=26, segr=3)
	turned("it", T, desk)
	def sheet_():
		g = [[V(0.62 * i / 6, -0.38 + 0.80 * j / 4, 0.175 + 0.05 * math.sin(math.pi * i / 6)) for j in range(5)] for i in range(7)]
		for sg in (1, -1):
			lay("page", "scroll", [[q + V(0, 0, 0.004 * sg) for q in r_] for r_ in g], smooth=False, out=lambda c, sg=sg: V(0, 0, sg), crisp=lambda i, j: (0.80, 0.70, 0.52) if i in (0, 5) or j in (0, 3) else (0.060, 0.100, 0.260))
	turned("page", T, sheet_)
	tb = [V(0.02, -0.42, 0.86), V(0.02, -0.50, 0.74), V(0.03, -0.50, 0.50)]
	slab("it", "book_b", tb, [V(0, -0.5, 1), V(0, -1, 0.2), V(0, -1, 0)], [0.10, 0.11, 0.12], 0.012, 0.0, 1.2)
	build_objects()
	anims({"open": (36, {"page": lambda ph: (None, (0, -172 * max(0.0, min(1.0, ph)), 0), None)})}, n=12)
	export("it_moonbook", ao_dist=0.25)


def it_earbone():
	"""the ear bone of a whale, curled like a shell"""
	reset(63)
	part("it")
	pts = []
	for i in range(30):
		t = i / 29
		a = t * 1.7 * math.tau
		r = 0.17 * (1 - t) ** 0.7 + 0.02
		pts.append((V(math.cos(a) * r, math.sin(a) * r * 0.7 + 0.02, 0.13 + 0.10 * t), 0.085 * (1 - t) ** 0.6 + 0.014))
	tube("it", "bone_carved", [q for q, _ in pts], [r for _, r in pts], n=9)
	sphere("it", "bone_carved", 1.0, (0.14, -0.05, 0.12), scale=(0.12, 0.09, 0.10), seg=10, rings=7, tint=0.95)
	build_objects()
	export("it_earbone", ao_dist=0.12)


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


TABLE = {"crystals_ice": pc_crystals_ice, "shell_stage": pc_shell_stage, "moon_well": pc_moon_well, "moon_library": pc_moon_library, "whale_house": pc_whale_house, "whale_ribs": pc_whale_ribs, "fossil_table": pc_fossil_table, "vertebra": pc_vertebra, "mangrove": pc_mangrove, "lookout": pc_lookout, "reeds": pc_reeds, "wave_banner": pc_wave_banner, "stage_props": pc_stage_props, "dock": pc_dock, "rope_fence": pc_rope_fence, "winter_cabin": pc_winter_cabin, "ice_cave": pc_ice_cave, "sledge": pc_sledge, "sextant": pc_sextant, "signal_mast": pc_signal_mast, "redberry": pc_redberry}

kit.PAL.update({"moon_water": ((0.030, 0.085, 0.165), 0.06, 0.25, None, 0, 0.0), "moon_glint": ((0.40, 0.56, 0.68), 0.10, 0.0, (0.30, 0.44, 0.56), 0.5, 0.0),
	"moon_lamp": ((0.94, 0.80, 0.50), 0.40, 0.0, (1.0, 0.74, 0.36), 0.9, 0.0), "moon_dint": ((0.80, 0.62, 0.34), 0.60, 0.0, (0.9, 0.56, 0.22), 0.55, 0.0)})
kit.PAL.update({"egg_blue": ((0.36, 0.60, 0.66), 0.45, 0.0, None, 0, 0.0)})
ITEMS = {"it_icebox": it_icebox, "it_nestbox": it_nestbox, "it_earbone": it_earbone, "it_moonwater": it_moonwater, "armillary": armillary, "it_moonbook": it_moonbook}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ITEMS.items():
		if "all" in which or k in which:
			fn()
