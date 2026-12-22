import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

# Origin = between the feet on the ground, front (towards the camera when walking at it) = -Y.


def lens_eye(p, loc, r, look=(0, -1, 0), mat="eye", rim="brass_old"):
	"""a big glassy eye in a brass rim (the crab and urchin art)"""
	loc = Vector(loc)
	d = Vector(look).normalized()
	rot = d.to_track_quat('Z', 'Y').to_euler()
	rot = tuple(math.degrees(a) for a in rot)
	sphere(p, mat, r, loc, seg=14, rings=10)
	sphere(p, "eye_dark", r * 0.42, loc + d * r * 0.72, scale=(1, 1, 0.6), rot=rot, seg=10, rings=6)
	torus(p, rim, r * 1.02, r * 0.16, loc + d * r * 0.35, rot=rot, seg=18, segr=5)


def stalk_eye(p, base, top, r=0.05, mat="eye"):
	tube(p, "shell_rust", [base, top], [r * 0.6, r * 0.45], n=6)
	sphere(p, mat, r, top, seg=10, rings=7)
	sphere(p, "eye_dark", r * 0.45, Vector(top) + Vector((0, -r * 0.8, 0)), seg=8, rings=5)


def kelp(p, start, length=0.4, sway=0.1, w=0.035, drop=True):
	x, y, z = start
	pts = []
	for i in range(6):
		t = i / 5
		pts.append((x + math.sin(t * 4 + x * 3) * sway * t, y + math.cos(t * 3) * sway * 0.5 * t, z - length * t if drop else z + length * t))
	tube(p, "kelp", pts, [w * (1 - 0.7 * i / 5) for i in range(6)], n=4)


def crab_leg(name, parent, hip, side, ang, L, r=0.06, tip_mat="shell_tip", seg_mat="shell_rust"):
	"""a two-segment crab leg as its own part, pivoting at the hip"""
	hip = Vector(hip)
	part(name, parent, hip)
	out = Vector((side * math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0))
	knee = hip + out * L * 0.5 + Vector((0, 0, L * 0.28))
	tip = Vector((hip.x + out.x * L * 0.92, hip.y + out.y * L * 0.92, 0.0))
	mid2 = knee.lerp(tip, 0.55) + out * 0.04
	tube(name, seg_mat, [hip, hip.lerp(knee, 0.5) + Vector((0, 0, 0.02)), knee], [r, r * 1.15, r * 0.95], n=7)
	sphere(name, seg_mat, r * 1.05, knee, seg=8, rings=6)
	tube(name, seg_mat, [knee, mid2], [r * 0.95, r * 0.7], n=7)
	tube(name, tip_mat, [mid2, tip], [r * 0.7, r * 0.12], n=6)
	return out


def claw(name, parent, shoulder, side, size=1.0, mat="shell_rust", reach=(0.25, -0.45, -0.05), big=1.0):
	"""arm + pincer; the moving finger is its own part (name+'_f')"""
	sh = Vector(shoulder)
	part(name, parent, sh)
	s = size
	elbow = sh + Vector((side * reach[0] * s, reach[1] * 0.45 * s, 0.12 * s))
	wrist = sh + Vector((side * reach[0] * 0.6 * s, reach[1] * s, reach[2] * s))
	tube(name, mat, [sh, elbow], [0.07 * s, 0.085 * s], n=7)
	sphere(name, mat, 0.09 * s, elbow, seg=8, rings=6)
	tube(name, mat, [elbow, wrist], [0.085 * s, 0.09 * s], n=7)
	hb = big * s
	hand = wrist + Vector((0, -0.12 * hb, 0))
	sphere(name, mat, 0.16 * hb, hand, scale=(0.85, 1.25, 0.8), seg=12, rings=8)
	sphere(name, "shell_teal", 0.1 * hb, hand + Vector((side * 0.06 * hb, -0.02, 0.06 * hb)), scale=(0.9, 1.3, 0.5), seg=8, rings=5)
	# fixed finger (lower)
	f0 = hand + Vector((0, -0.16 * hb, -0.03 * hb))
	tube(name, "shell_tip", [f0, f0 + Vector((side * 0.03, -0.14 * hb, -0.03 * hb)), f0 + Vector((side * 0.01, -0.26 * hb, 0.05 * hb))], [0.07 * hb, 0.05 * hb, 0.008], n=7)
	# moving finger (upper)
	hinge = hand + Vector((0, -0.12 * hb, 0.06 * hb))
	fn = name + "_f"
	part(fn, name, hinge)
	tube(fn, "shell_tip", [hinge, hinge + Vector((side * 0.02, -0.15 * hb, 0.05 * hb)), hinge + Vector((0, -0.27 * hb, -0.03 * hb))], [0.065 * hb, 0.045 * hb, 0.008], n=7)
	return hand


def crab_walk_spec(legs, claws, body="body", bob=0.04, step=14, lift=16, extra=None):
	"""walk + idle for any crab: legs in alternating pairs, body bobbing, claws swaying and snapping"""
	walk, idle = {}, {}
	for i, (ln, side, out) in enumerate(legs):
		ph0 = 0.5 * ((i + (1 if side > 0 else 0)) % 2)
		ax = Vector((-out.y, out.x, 0))
		def wf(ph, ph0=ph0, ax=ax, side=side):
			up = max(0.0, S(ph, 1.0, ph0)) * lift
			sw = C(ph, step * 0.6, ph0)
			return (None, (ax.x * up * side, ax.y * up * side, sw), None)
		def idf(ph, ph0=ph0, ax=ax, side=side):
			return (None, (0, 0, S(ph, 2.0, ph0)), None)
		walk[ln] = wf
		idle[ln] = idf
	walk[body] = lambda ph: ((0, 0, abs(S(ph * 2, bob))), (S(ph * 2, 2.5), S(ph, 3), 0), None)
	idle[body] = lambda ph: ((0, 0, S(ph, bob * 0.4)), (S(ph, 1.2), 0, 0), None)
	for cn, side in claws:
		walk[cn] = lambda ph, side=side: (None, (S(ph, 8, 0.25 * side), 0, S(ph, 6) * side), None)
		idle[cn] = lambda ph, side=side: (None, (S(ph, 10, 0.1 * side), 0, S(ph, 4) * side), None)
		walk[cn + "_f"] = lambda ph: (None, (max(0, S(ph * 2, 22)), 0, 0), None)
		idle[cn + "_f"] = lambda ph: (None, (max(0, S(ph * 2, 26)), 0, 0), None)
	spec = {"walk": (16, walk), "idle": (40, idle)}
	if extra:
		spec.update(extra)
	return spec


# ------------------------------------------------------------------ driftwood crab
def crab():
	reset(300)
	part("root")
	part("body", "root", (0, 0, 0.55))
	b = "body"
	z = 0.6
	sphere(b, "shell_rust", 0.5, (0, 0, z), scale=(1.0, 0.82, 0.5), seg=18, rings=10, bump=0.05)
	sphere(b, "flesh_red", 0.36, (0, -0.24, z - 0.12), scale=(1.1, 0.7, 0.55), seg=14, rings=8)
	# driftwood planks lashed on the back
	for k, (x, y, ang, L) in enumerate([(-0.15, -0.3, 6, 0.85), (-0.2, -0.12, 12, 1.0), (0.08, 0.0, -8, 1.05), (0.25, 0.18, 20, 0.8),
			(-0.05, 0.3, -3, 0.9), (0.0, -0.2, 70, 0.7), (0.3, -0.1, -15, 0.5)]):
		box(b, "driftwood", (L, 0.2, 0.08), (x, y, z + 0.22 + k * 0.03), (rnd(-8, 8), rnd(-10, 10), ang), bevel=0.03, tint=rnd(0.8, 1.15))
	for x, y, h_, lean in [(0.18, 0.12, 0.5, 14), (0.3, 0.1, 0.38, -8)]:
		box(b, "driftwood", (0.09, 0.08, h_), (x, y, z + 0.28 + h_ / 2), (lean, rnd(-10, 10), 25), bevel=0.02)
	barnacles(b, (-0.15, 0.0, z + 0.33), 5, 0.05, 0.13)
	barnacles(b, (0.3, -0.12, z + 0.3), 3, 0.045, 0.06)
	for yy in (-0.1, 0.12):
		rope(b, [(-0.52, yy, z - 0.02), (-0.3, yy, z + 0.3), (0.0, yy + 0.02, z + 0.35), (0.3, yy, z + 0.3), (0.52, yy, z - 0.02)], 0.028)
	rope(b, [(0.0, -0.42, z), (0.02, -0.2, z + 0.32), (0.0, 0.25, z + 0.33), (0.0, 0.42, z + 0.05)], 0.028)
	for sx in (-1, 1):
		kelp(b, (sx * 0.48, -0.1, z + 0.08), 0.35, 0.08)
		kelp(b, (sx * 0.4, 0.15, z + 0.15), 0.3, 0.06)
	lens_eye(b, (0.18, -0.38, z + 0.1), 0.11)
	stalk_eye(b, (-0.12, -0.33, z + 0.12), (-0.18, -0.4, z + 0.24), 0.045)
	legs = []
	for side in (-1, 1):
		for i, ang in enumerate((-25, 5, 35)):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = crab_leg(nm, "body", (side * 0.38, 0.08 - i * 0.04 + (0.1 if i == 2 else 0), z - 0.06), side, ang, 0.62, 0.055)
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		claw(cn, "body", (side * 0.3, -0.3, z - 0.05), side, 1.0, reach=(0.28, -0.38, -0.12))
		claws.append((cn, side))
	build_objects()
	anims(crab_walk_spec(legs, claws))
	export("crab", ao_dist=0.35)


# ------------------------------------------------------------------ sea urchin
def urchin():
	reset(310)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	c = Vector((0, 0, 0.62))
	sphere(b, "urchin", 0.5, c, seg=20, rings=14, bump=0.05)
	# riveted plates
	for k in range(14):
		th = rnd(0, 2 * math.pi)
		ph = rnd(-0.9, 1.2)
		d = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph)))
		rot = tuple(math.degrees(a) for a in d.to_track_quat('Z', 'Y').to_euler())
		cyl(b, "shell_teal", 0.16, 0.04, c + d * 0.47, rot=rot, n=8, smooth=False, tint=rnd(0.8, 1.1))
	# spikes
	n = 34
	g = math.pi * (3 - math.sqrt(5))
	for i in range(n):
		zz = 1 - (i + 0.5) / n * 1.7
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = Vector((math.cos(g * i) * rr, math.sin(g * i) * rr, zz)).normalized()
		if d.y < -0.5 and abs(d.x) < 0.45 and abs(d.z) < 0.45:
			continue
		L = rnd(0.3, 0.5) * (0.7 if d.z < -0.3 else 1.0)
		tube(b, "spike", [c + d * 0.42, c + d * (0.42 + L * 0.5), c + d * (0.42 + L)], [0.07, 0.04, 0.005], n=6)
		cyl(b, "shell_rust", 0.08, 0.04, c + d * 0.42, rot=tuple(math.degrees(a) for a in d.to_track_quat('Z', 'Y').to_euler()), n=8)
	lens_eye(b, c + Vector((0.08, -0.42, 0.0)), 0.17)
	barnacles(b, (-0.12, -0.05, 1.05), 5, 0.05, 0.12)
	rope(b, [(-0.5, -0.1, 0.72), (-0.3, -0.38, 0.85), (0.1, -0.48, 0.92), (0.45, -0.25, 0.85)], 0.03)
	torus(b, "iron", 0.09, 0.022, (0.42, 0.05, 1.12), rot=(0, 80, 0), seg=14, segr=5, arc=0.75)
	poly_prism(b, "shell_rust", [(-0.08, 0), (0.08, 0), (0.06, 0.3), (-0.06, 0.25)], 0.03, (-0.25, -0.43, 0.5), (90, 0, 10))
	for sx in (-1, 1):
		kelp(b, (sx * 0.45, -0.05, 0.75), 0.4, 0.08)
	# little feet underneath
	legs = []
	for k in range(6):
		a = k * math.pi / 3
		nm = "foot%d" % k
		part(nm, "body", (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.25))
		tube(nm, "spike", [(math.cos(a) * 0.3, math.sin(a) * 0.3, 0.25), (math.cos(a) * 0.4, math.sin(a) * 0.4, 0.0)], [0.05, 0.015], n=5)
		legs.append(nm)
	build_objects()
	walk = {"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.07))), (S(ph * 2, 6), 0, S(ph, 5)), None)}
	for i, nm in enumerate(legs):
		walk[nm] = lambda ph, i=i: (None, (S(ph, 18, i / 6), 0, 0), None)
	idle = {"body": lambda ph: ((0, 0, S(ph, 0.02)), (0, 0, S(ph, 4)), None)}
	roll = {"body": lambda ph: ((0, 0, 0.05), (-360 * ph, 0, 0), None)}
	for nm in legs:
		roll[nm] = lambda ph: (None, None, (0.2, 0.2, 0.2))
	anims({"walk": (16, walk), "idle": (40, idle), "roll": (14, roll)}, n=16)
	export("urchin", ao_dist=0.35)


# ------------------------------------------------------------------ armoured bell crab
def bellcrab():
	reset(320)
	part("root")
	part("body", "root", (0, 0, 0.5))
	part("bell", "body", (0, 0, 0.5))
	bl = "bell"
	prof = [(0.0, 1.62), (0.16, 1.62), (0.24, 1.56), (0.3, 1.42), (0.36, 1.2), (0.46, 0.92), (0.64, 0.66), (0.78, 0.5), (0.82, 0.44),
		(0.78, 0.42), (0.6, 0.55), (0.45, 0.78), (0.38, 1.0), (0.2, 1.2), (0.0, 1.22)]
	lathe(bl, "shell_teal", [(r_, z) for r_, z in prof], (0, 0.05, 0), n=32, rot=(-18, 0, 0))
	# brass swirl and bands
	M = Euler((math.radians(-18), 0, 0)).to_matrix()
	def bp(r_, z, a):
		return Vector((0, 0.05, 0)) + M @ Vector((math.cos(a) * r_, math.sin(a) * r_, z))
	for z, r_ in ((0.5, 0.8), (1.42, 0.31)):
		tube(bl, "brass_old", [bp(r_ + 0.015, z, a / 24 * 2 * math.pi) for a in range(25)], 0.025, n=5)
	sw = []
	for i in range(30):
		t = i / 29
		a = -math.pi / 2 - 1.2 + t * 2.4
		z = 0.85 + 0.15 * math.sin(t * 9) + 0.15 * t
		r_ = 0.5 - (z - 0.85) * 0.5 + 0.035 + 0.03
		sw.append(bp(r_, z, a))
	tube(bl, "brass", sw, 0.025, n=5)
	torus(bl, "brass_old", 0.15, 0.04, bp(0, 1.74, 0), rot=(72, 0, 0), seg=18, segr=6)
	# chain over the shoulder
	for k in range(8):
		t = k / 7
		q = bp(0.0, 1.7, 0).lerp(bp(0.7, 0.55, math.pi * 0.85), t) + Vector((-0.12 * math.sin(t * math.pi), 0, 0))
		torus(bl, "iron", 0.06, 0.016, q, rot=(90 * (k % 2), 0, 30), seg=10, segr=4)
	barnacles(bl, tuple(bp(0.55, 0.75, 0.6)), 5, 0.05, 0.1)
	barnacles(bl, tuple(bp(0.35, 1.2, 2.6)), 4, 0.045, 0.08)
	for a in (0.3, 2.4):
		q = bp(0.42, 1.15, a)
		for k in range(4):
			tube(bl, "coral", [q, q + Vector((rnd(-0.1, 0.1), rnd(-0.05, 0.05), 0.15 + k * 0.03)), q + Vector((rnd(-0.18, 0.18), rnd(-0.08, 0.08), 0.3 + k * 0.04))], [0.025, 0.015, 0.005], n=4)
	for a in (math.pi * 0.95, 0.0, math.pi * 1.5 + 0.5):
		q = bp(0.74, 0.6, a)
		kelp(bl, (q.x, q.y, q.z), 0.4, 0.06)
	# little brass bell hanging inside, glowing
	tube(bl, "iron", [bp(0, 1.2, 0), bp(0, 0.95, 0)], 0.01, n=4)
	sphere(bl, "glass", 0.09, bp(0, 0.88, 0), seg=10, rings=7)
	# crab inside
	b = "body"
	sphere(b, "flesh_red", 0.38, (0, -0.15, 0.45), scale=(1.05, 0.85, 0.6), seg=14, rings=9)
	stalk_eye(b, (-0.12, -0.42, 0.55), (-0.15, -0.5, 0.72), 0.05)
	stalk_eye(b, (0.12, -0.42, 0.55), (0.15, -0.5, 0.72), 0.05)
	legs = []
	for side in (-1, 1):
		for i, ang in enumerate((-30, 0, 30)):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = crab_leg(nm, "body", (side * 0.4, 0.05 - i * 0.05 + (0.12 if i == 2 else 0), 0.4), side, ang, 0.7, 0.065)
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		claw(cn, "body", (side * 0.28, -0.42, 0.38), side, 1.1, reach=(0.25, -0.36, -0.14))
		claws.append((cn, side))
	build_objects()
	hide = {"bell": lambda ph: ((0, 0, -0.32 * min(1, ph * 4)), (min(1, ph * 4) * 14, 0, 0), None)}
	for ln, side, out in legs:
		hide[ln] = lambda ph: ((0, 0, 0.25 * min(1, ph * 4)), None, (0.35, 0.35, 0.35))
	for cn, side in claws:
		hide[cn] = lambda ph: ((0, 0.2 * min(1, ph * 4), 0.15), None, (0.5, 0.5, 0.5))
	hide["body"] = lambda ph: ((0, 0, -0.12 * min(1, ph * 4)), None, None)
	anims(crab_walk_spec(legs, claws, bob=0.03, extra={"hide": (24, hide)}))
	export("bellcrab", ao_dist=0.4)


# ------------------------------------------------------------------ lantern moth
def moth():
	reset(330)
	part("root")
	part("body", "root", (0, 0, 0.0))
	b = "body"
	z = 0.9
	# thorax, head, glowing lantern abdomen in a brass cage
	sphere(b, "shell_teal", 0.16, (0, -0.15, z + 0.05), scale=(1, 1.2, 1), seg=12, rings=8)
	sphere(b, "shell_teal", 0.12, (0, -0.36, z + 0.1), seg=12, rings=8)
	lens_eye(b, (0.06, -0.44, z + 0.13), 0.055)
	lens_eye(b, (-0.06, -0.44, z + 0.13), 0.055)
	for sx in (-1, 1):
		tube(b, "brass", [(sx * 0.05, -0.42, z + 0.2), (sx * 0.14, -0.52, z + 0.38), (sx * 0.22, -0.5, z + 0.44)], 0.01, n=4)
	sphere(b, "glass", 0.22, (0, 0.18, z - 0.02), scale=(0.95, 1.25, 0.95), seg=14, rings=10)
	for k in range(6):
		a = k * math.pi / 3
		pts = [(math.cos(a) * 0.21 * math.sin(t * math.pi), 0.18 - 0.27 + t * 0.54, z - 0.02 + math.sin(a) * 0.21 * math.sin(t * math.pi)) for t in [i / 8 for i in range(9)]]
		tube(b, "brass", pts, 0.012, n=4)
	cyl(b, "brass", 0.08, 0.08, (0, 0.46, z - 0.02), rot=(90, 0, 0), n=10)
	# ghostly tail ribbons
	for k in range(3):
		x = (k - 1) * 0.08
		pts = [(x + math.sin(t * 5 + k) * 0.08, 0.5 + t * 0.9, z - 0.05 - t * 0.55) for t in [i / 8 for i in range(9)]]
		tube(b, "ghost", pts, [0.06 * (1 - i / 9) + 0.01 for i in range(9)], n=4)
	for sx in (-1, 1):
		for k in range(3):
			tube(b, "shell_teal", [(sx * 0.1, -0.2 + k * 0.1, z - 0.05), (sx * 0.2, -0.25 + k * 0.12, z - 0.25), (sx * 0.22, -0.28 + k * 0.12, z - 0.4)], [0.02, 0.015, 0.008], n=4)
	marker("glow", (0, 0.18, z - 0.02), "body")
	# wings: canvas with brass ribs, teal wave marks, hanging lanterns
	for side in (-1, 1):
		wn = "wing_" + ("L" if side < 0 else "R")
		hinge = Vector((side * 0.12, -0.12, z + 0.12))
		part(wn, "body", hinge)
		span = 1.15
		def wpt(x, y, hinge=hinge, side=side, span=span):
			return Vector((hinge.x + side * x * span * 0.85, hinge.y + y * 1.0 - x * 0.05, hinge.z + 0.55 * x * span - 0.1 * x * x))
		tips = [(0.25, 0.05), (0.6, 0.12), (0.95, 0.02), (1.0, -0.25), (0.82, -0.45), (0.5, -0.55), (0.2, -0.38)]
		outline = [(0.0, 0.0)] + tips
		pts2 = [(side * (hinge.x * 0 + 0.0) + side * x * span, y) for x, y in outline]
		bm = bmesh.new()
		c0 = bm.verts.new((hinge.x, hinge.y, hinge.z))
		vs = [bm.verts.new(wpt(x, y)) for x, y in tips]
		for i in range(len(vs) - 1):
			bm.faces.new((c0, vs[i], vs[i + 1]) if side > 0 else (c0, vs[i + 1], vs[i]))
		bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=2, use_grid_fill=True)
		bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.015)
		from kit import _put
		_put(wn, bm, "wing", (0, 0, 0), (0, 0, 0), 1.0, True)
		for x, y in tips:
			tip = wpt(x, y)
			tube(wn, "brass_old", [hinge, hinge.lerp(tip, 0.5) + Vector((0, 0, 0.03)), tip], 0.014, n=4)
		for x, y in tips[2:6]:
			tip = wpt(x, y)
			tube(wn, "brass", [tip, tip - Vector((0, 0, 0.14))], 0.006, n=4)
			lantern(wn, tuple(tip - Vector((0, 0, 0.29))), 0.6)
		for k in range(3):
			mx, my = 0.35 + k * 0.2, -0.15 - k * 0.04
			c = wpt(mx, my) + Vector((-side * 0.01, 0, 0.02))
			tube(wn, "wing_mark", [c + Vector((side * -0.08, 0.02, 0)), c + Vector((0, -0.03, 0.005)), c + Vector((side * 0.08, 0.02, 0))], 0.022, n=4)
	build_objects()
	fly = {
		"wing_L": lambda ph: (None, (0, S(ph, 30) - 4, 0), None),
		"wing_R": lambda ph: (None, (0, -S(ph, 30) + 4, 0), None),
		"body": lambda ph: ((0, 0, C(ph, 0.06)), (S(ph, 4), 0, 0), None),
	}
	anims({"fly": (10, fly), "walk": (10, fly), "idle": (14, fly)})
	export("moth", ao_dist=0.3)


# ------------------------------------------------------------------ boss: the one-clawed wreck
def boss():
	reset(340)
	part("root")
	part("body", "root", (0, 0, 1.4))
	b = "body"
	z = 1.55
	sphere(b, "shell_rust", 1.3, (0, 0.1, z), scale=(1.0, 0.85, 0.48), seg=24, rings=12, bump=0.04)
	sphere(b, "shell_teal", 1.0, (0, 0.1, z + 0.28), scale=(1.0, 0.8, 0.38), seg=20, rings=10, bump=0.05)
	sphere(b, "flesh_red", 0.9, (0, -0.55, z - 0.25), scale=(1.1, 0.6, 0.5), seg=16, rings=9)
	# wreck on its back: deck planks, broken mast, crates, buoys, coral, barnacles
	for k in range(7):
		box(b, "driftwood", (1.6 - abs(k - 3) * 0.15, 0.2, 0.08), (rnd(-0.1, 0.1), -0.35 + k * 0.17, z + 0.62 + rnd(-0.02, 0.02)), (rnd(-4, 4), rnd(-5, 5), rnd(-6, 6)), bevel=0.03)
	box(b, "wood_dark", (0.16, 0.16, 1.4), (0.15, 0.2, z + 1.25), (8, -6, 0), bevel=0.03)
	box(b, "wood_dark", (1.0, 0.1, 0.1), (0.15, 0.22, z + 1.75), (0, -6, 0), bevel=0.02)
	box(b, "wood_dark", (0.1, 0.1, 0.8), (-0.5, 0.3, z + 0.95), (-20, 10, 0), bevel=0.02)
	box(b, "wood", (0.4, 0.4, 0.35), (-0.6, 0.15, z + 0.82), (0, 0, 20), bevel=0.03)
	for q in [(0.75, -0.25, z + 0.75), (-0.85, 0.45, z + 0.7)]:
		sphere(b, "orange", 0.16, q, seg=12, rings=8)
		torus(b, "white", 0.16, 0.03, q, seg=12, segr=4)
	barnacles(b, (0.4, -0.3, z + 0.66), 7, 0.08, 0.3)
	barnacles(b, (-0.7, 0.5, z + 0.6), 6, 0.07, 0.25)
	for q in [(0.9, 0.4, z + 0.55), (-0.2, 0.6, z + 0.65)]:
		for k in range(5):
			tube(b, "coral", [q, (q[0] + rnd(-0.2, 0.2), q[1] + rnd(-0.1, 0.1), q[2] + 0.3), (q[0] + rnd(-0.35, 0.35), q[1] + rnd(-0.15, 0.15), q[2] + 0.55)], [0.05, 0.03, 0.008], n=4)
	for yy in (-0.2, 0.3):
		rope(b, [(-1.25, yy, z), (-0.8, yy, z + 0.6), (0.0, yy, z + 0.72), (0.8, yy, z + 0.6), (1.25, yy, z)], 0.05)
	for sx in (-1, 1):
		for k in range(3):
			kelp(b, (sx * 1.2, -0.3 + k * 0.35, z + 0.1), 0.8, 0.15, 0.06)
	lens_eye(b, (0.35, -0.95, z + 0.05), 0.2)
	lens_eye(b, (-0.35, -0.95, z + 0.05), 0.2)
	legs = []
	for side in (-1, 1):
		for i, ang in enumerate((-35, -10, 15, 40)):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = crab_leg(nm, "body", (side * 1.05, -0.35 + i * 0.3, z - 0.3), side, ang, 1.45, 0.12)
			legs.append((nm, side, out))
	claws = []
	# the one huge claw (right), and a stump of the lost one
	claw("claw_R", "body", (0.85, -0.75, z - 0.2), 1, 2.4, reach=(0.25, -0.35, -0.3), big=1.15)
	claws.append(("claw_R", 1))
	part("claw_L", "body", (-0.8, -0.75, z - 0.2))
	tube("claw_L", "shell_rust", [(-0.8, -0.75, z - 0.2), (-1.05, -1.0, z - 0.1)], [0.16, 0.12], n=8)
	cone("claw_L", "shell_tip", 0.13, 0.2, (-1.05, -1.0, z - 0.1), rot=(-60, 0, 40), n=8)
	part("claw_L_f", "claw_L", (-1.05, -1.0, z - 0.1))
	build_objects()
	anims(crab_walk_spec(legs, claws, bob=0.08, step=10, lift=12))
	export("boss", ao_dist=0.8)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for name, fn in [("crab", crab), ("urchin", urchin), ("bellcrab", bellcrab), ("moth", moth), ("boss", boss)]:
		if "all" in which or name in which:
			fn()
