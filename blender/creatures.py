import sys, os, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
import critter
from critter import *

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


def sidle(name):
	"""how far round from the way it goes this one's face is turned: the game's own number (scripts/units/puppet.gd)"""
	src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "units", "puppet.gd")).read()
	return float(dict(re.findall(r'"(\w+)": ([\d.]+)', re.search(r"const SIDLE := \{(.*?)\}", src)[1])).get(name, 0.0))


def feet(legs, body, step=0.0, lift=0.0, way=(0, -1), stand=0.55):
	"""legs in alternating pairs whose feet stay where they were put down: each is pushed straight back, away from the way it goes, and carried
	forward again through the air. body = how the body moves meanwhile, so that it can rock on feet that do not. step and lift in degrees of a
	leg's reach; without them everything stands still"""
	out_, count = {}, {-1: 0, 1: 0}
	way = Vector((way[0], way[1], 0.0)).normalized()
	for leg_ in legs:
		ln = leg_[0] if isinstance(leg_, tuple) else leg_
		ob = kit.P(ln).obj
		# with whatever is jointed on below it
		vs = [v.co.copy() for v in ob.data.vertices] + [v.co + c.location for c in ob.children if c.type == "MESH" for v in c.data.vertices]
		side = 1 if ob.location.x > 0 else -1
		off = 0.5 * ((count[side] + (side > 0)) % 2)
		count[side] += 1
		low = min(v.z for v in vs)
		tip = [v for v in vs if v.z < low + 0.05 * (max(v.z for v in vs) - low)]
		tip = sum(tip, Vector()) / len(tip)
		hip = ob.location.copy()
		out = Vector((tip.x, tip.y, 0.0)).normalized()
		tall, across = max(0.05, -tip.z), Vector((-out.y, out.x, 0.0))
		reach = max(Vector((tip.x, tip.y)).length, 0.5 * tall)
		def fn(ph, off=off, tip=tip, hip=hip, out=out, reach=reach, tall=tall, across=across):
			p = (ph + off) % 1.0
			if p < stand:
				s, up = 1.0 - 2.0 * p / stand, 0.0
			else:
				q = (p - stand) / (1.0 - stand)
				s, up = -math.cos(math.pi * q), math.sin(math.pi * q)
			d = way * s * reach * math.radians(step)
			h = up * reach * math.radians(lift) * 0.55
			turn = Matrix.Rotation(d.dot(across) / reach, 3, "Z") @ Matrix.Rotation(-d.dot(out) / tall * 0.35 - h / reach, 3, across)
			lo, ro, _sc = body(ph)
			back = Euler([math.radians(a) for a in (ro or (0, 0, 0))]).to_matrix().inverted()
			turn = back @ turn
			at = back @ (hip + tip + d + Vector((0, 0, h)) - Vector(lo or (0, 0, 0))) - turn @ tip - hip
			return (tuple(at), tuple(math.degrees(a) for a in turn.to_euler("XYZ")), None)
		out_[ln] = fn
	return out_


def gaits(name, legs, walk, body, step, lift):
	"""the walk of something with a face turned away from the way it goes needs doing twice: once for each side it can turn it to"""
	off = sidle(name)
	acts = {"walk": {**walk, **feet(legs, body, step, lift, (-math.sin(off), -math.cos(off)))}}
	if off:
		acts["walk_b"] = {**walk, **feet(legs, body, step, lift, (math.sin(off), -math.cos(off)))}
	return acts


def crab_walk_spec(name, legs, claws, body="body", bob=0.04, step=14, lift=16, extra=None):
	"""walk + idle for any crab: legs in alternating pairs, body bobbing, claws swaying and snapping"""
	walk, idle = {}, {}
	walk[body] = lambda ph: ((0, 0, abs(S(ph * 2, bob))), (S(ph * 2, 2.5), S(ph, 3), 0), None)
	idle[body] = lambda ph: ((0, 0, S(ph, bob * 0.4)), (S(ph, 1.2), 0, 0), None)
	idle.update(feet(legs, idle[body]))
	for cn, side in claws:
		walk[cn] = lambda ph, side=side: (None, (S(ph, 8, 0.25 * side), 0, S(ph, 6) * side), None)
		idle[cn] = lambda ph, side=side: (None, (S(ph, 10, 0.1 * side), 0, S(ph, 4) * side), None)
		walk[cn + "_f"] = lambda ph: (None, (max(0, S(ph * 2, 22)), 0, 0), None)
		idle[cn + "_f"] = lambda ph: (None, (max(0, S(ph * 2, 26)), 0, 0), None)
	spec = {k: (16, w) for k, w in gaits(name, legs, walk, walk[body], step, lift).items()}
	spec["idle"] = (40, idle)
	if extra:
		spec.update(extra)
	return spec


# ------------------------------------------------------------------ driftwood crab
def crab():
	"""wrecked planks and teal scraps lashed over a rust-red crab, one eye glowing under the brow"""
	reset(300)
	part("root")
	part("body", "root", (0, 0, 0.60))
	b = "body"
	c = V(0, 0, 0.58)
	shell = Dome(c, (0.66, 0.56, 0.44))
	# the body under the wreckage
	sphere(b, "shell_dark", 1.0, (0, 0.0, 0.60), scale=(0.56, 0.48, 0.36), seg=18, rings=10)
	cracked(b, Dome((0, -0.02, 0.56), (0.52, 0.47, 0.30)), 14, [("shell_rust", 3), ("shell_dark", 1)], thick=0.08, gap=0.014, sub=2, keep=lambda d: d.z < 0.15 and d.z > -0.8, rough=0.02)
	# layered planks: broad ones first, then the ones lying across them
	for x, y, ang, L, w, lift, m in [
			(0.0, 0.40, 4, 0.80, 0.20, 0.00, "driftwood"), (0.0, 0.26, -5, 1.12, 0.21, 0.015, "wood_dark"), (0.02, 0.10, 3, 1.26, 0.21, 0.03, "driftwood"),
			(-0.02, -0.06, -4, 1.30, 0.21, 0.045, "shell_teal"), (0.0, -0.21, 5, 1.22, 0.20, 0.06, "driftwood"), (0.0, -0.36, -7, 1.12, 0.19, 0.085, "wood_dark"),
			(0.16, 0.16, 62, 0.92, 0.17, 0.10, "wood_dark"), (-0.26, 0.06, 104, 0.86, 0.16, 0.10, "shell_teal"), (0.30, -0.12, 24, 0.66, 0.15, 0.14, "driftwood")]:
		dome_plank(b, shell, m, x, y, ang, L, w, 0.075, lift, 0.06)
	# the heavy brow over the eye
	slab(b, "driftwood", [V(-0.64, -0.40, 0.92), V(-0.25, -0.50, 1.02), V(0.18, -0.50, 1.06), V(0.68, -0.38, 1.08)], (0, -0.45, 1), [0.15, 0.21, 0.22, 0.15], 0.085, 0.07, 1.12)
	big_eye(b, (0.0, -0.53, 0.76), 0.165, (0, -1, 0.55), lids=True)
	# posts of the wreck sticking up
	for a, d, L, w in [((0.20, 0.08, 0.98), (0.42, 0.10, 1), 0.62, 0.13), ((0.34, 0.02, 0.96), (0.62, -0.05, 1), 0.46, 0.11), ((0.06, 0.22, 0.98), (0.10, 0.35, 1), 0.36, 0.10)]:
		a, d = V(a), V(d).normalized()
		slab(b, "wood_dark" if w < 0.12 else "driftwood", [a - d * 0.1, a + d * L * 0.5, a + d * L], (0, -1, 0.2), w, w * 0.8, 0.09)
	barn_patch(b, Dome(c, (0.68, 0.58, 0.55)), (-0.32, -0.02, 1), 7, 0.115, 0.30)
	barn_patch(b, Dome(c, (0.70, 0.60, 0.50)), (0.55, -0.42, 0.6), 4, 0.07, 0.16)
	# lashings
	for x0 in (-0.42, 0.10):
		pts = []
		for i in range(11):
			t = i / 10
			q, nn = shell.top(x0 + 0.10 * math.sin(t * 3), -0.60 + 1.18 * t, 0.155)
			pts.append(q)
		rope(b, pts, 0.034)
	pts = [shell.top(-0.66 + 1.32 * i / 12, 0.18 + 0.05 * math.sin(i), 0.17)[0] for i in range(13)]
	rope(b, pts, 0.034)
	rope(b, [V(math.cos(a) * 0.60, math.sin(a) * 0.52, 0.53) for a in [math.pi * (0.0 + i / 12) for i in range(13)]], 0.036)
	for sx, y in ((-1, -0.25), (-1, 0.15), (1, -0.18), (1, 0.22)):
		weed(b, (sx * 0.62, y, 0.80), 0.50, 3, (sx * 0.12, 0, 0), 0.13)
	weed(b, (0.05, 0.56, 0.78), 0.5, 3, (0, 0.10, 0), 0.13)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-12, 0.66, 0.088), (18, 0.70, 0.085), (46, 0.66, 0.078))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.38, -0.10 + i * 0.16, 0.50), side, ang, reach, r, 0.24)
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		pincer(cn, "body", (side * 0.32, -0.34, 0.48), (side * 0.42, -0.66, 0.30), side, 0.36, yaw=side * -6, tilt=-6, teeth=2, armour=6, seg=8)
		claws.append((cn, side))
	build_objects()
	anims(crab_walk_spec("crab", legs, claws, step=18, lift=20), n=16)
	export("crab", ao_dist=0.35)


# ------------------------------------------------------------------ sea urchin
def urchin():
	"""a cracked ball of rust and teal plate bristling with stepped horns, one huge eye"""
	reset(310)
	part("root")
	part("body", "root", (0, 0, 0.70))
	b = "body"
	c = V(0, 0, 0.70)
	ball = Dome(c, (0.53, 0.53, 0.50))
	sphere(b, "shell_dark", 0.47, c, seg=18, rings=12)
	look = V(0.0, -1, 0.38).normalized()
	cracked(b, ball, 30, [("shell_teal", 2.0), ("shell_rust", 1.6), ("shell_dark", 0.8)], thick=0.09, gap=0.016, sub=3, rough=0.03,
		keep=lambda d: d.dot(look) < 0.90)
	big_eye(b, c + look * 0.36, 0.235, look, "shell_teal")
	n = 40
	g = math.pi * (3 - math.sqrt(5))
	for i in range(n):
		zz = 1 - (i + 0.5) / n * 1.78
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = V(math.cos(g * i) * rr, math.sin(g * i) * rr, zz).normalized()
		if d.dot(look) > 0.80:
			continue
		L = rnd(0.32, 0.47) * (0.72 if d.z < -0.3 else 1.0) * (0.8 if d.dot(look) > 0.6 else 1.0)
		horn(b, ball.u(d, 0.95), d, L, rnd(0.066, 0.088), n=6)
	barn_patch(b, Dome(c, (0.56, 0.56, 0.54)), (-0.35, -0.25, 1), 6, 0.11, 0.26)
	# the mooring rope and ring it once hung from
	pts = [ball.u(V(math.cos(a), math.sin(a) - 0.15, 0.62 + 0.18 * math.sin(a * 2)), 1.10) for a in [i / 26 * 2 * math.pi for i in range(27)]]
	rope(b, pts, 0.036)
	torus(b, "shell_rust", 0.13, 0.036, c + V(0.30, -0.10, 0.66), rot=(78, 0, 30), seg=16, segr=7)
	cyl(b, "shell_rust", 0.055, 0.14, c + V(0.28, -0.08, 0.46), n=7)
	for sx in (-1, 1):
		slab(b, "shell_rust", [c + V(sx * 0.33, -0.46, 0.33), c + V(sx * 0.40, -0.52, 0.12), c + V(sx * 0.38, -0.50, -0.10)], (sx * 0.5, -1, 0.1), [0.17, 0.20, 0.10], 0.035, 0.05, 1.25)
	weed(b, c + V(-0.44, -0.24, 0.28), 0.6, 4, (-0.2, -0.05, 0), 0.14)
	weed(b, c + V(0.46, -0.14, 0.26), 0.5, 3, (0.18, 0, 0), 0.13)
	weed(b, c + V(0.05, 0.50, 0.24), 0.5, 3, (0, 0.18, 0), 0.13)
	legs = []
	for k in range(6):
		a = k * math.pi / 3 + 0.3
		nm = "foot%d" % k
		hp = V(math.cos(a) * 0.27, math.sin(a) * 0.27, 0.32)
		part(nm, "body", hp)
		tusk(nm, bez(hp, hp + V(math.cos(a) * 0.16, math.sin(a) * 0.16, -0.06), V(math.cos(a) * 0.40, math.sin(a) * 0.40, 0.0), 4), 0.075, "horn", "spike", 0.5, 6)
		legs.append((nm, a))
	build_objects()
	walk = {"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.06))), (S(ph * 2, 7), S(ph, 5), S(ph, 6)), None)}
	on = [nm for nm, a in legs]
	idle = {"body": lambda ph: ((0, 0, S(ph, 0.02)), (S(ph, 2), 0, S(ph, 5)), None)}
	roll = {"body": lambda ph: ((0, 0, 0.02), (360 * ph, 0, 0), None)}
	for nm, a in legs:
		roll[nm] = lambda ph: (None, None, (0.6, 0.6, 0.6))
	idle.update(feet(on, idle["body"]))
	anims({**{k: (16, w) for k, w in gaits("urchin", on, walk, walk["body"], 34, 30).items()}, "idle": (40, idle), "roll": (14, roll)}, n=16)
	export("urchin", ao_dist=0.3)


# ------------------------------------------------------------------ armoured bell crab
def bellcrab():
	"""a ship's bell gone green, worn like a shell by a stout orange crab"""
	reset(320)
	part("root")
	part("body", "root", (0, 0, 0.5))
	piv = V(0, 0.62, 0.42)
	part("bell", "body", piv)
	bl = "bell"
	X = Matrix.Translation((0, 0.30, 0.52)) @ Euler((math.radians(-20), 0, 0)).to_matrix().to_4x4()
	def bp(r_, z, a):
		return X @ V(math.cos(a) * r_, math.sin(a) * r_, z)
	def rad(z):
		pr = [(0.0, 0.80), (0.12, 0.74), (0.30, 0.65), (0.55, 0.55), (0.80, 0.42), (0.95, 0.26), (1.0, 0.18)]
		for (z0, r0), (z1, r1) in zip(pr, pr[1:]):
			if z <= z1:
				return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
		return 0.18
	prof = [(rad(z / 16.0), z / 16.0) for z in range(0, 17)]
	bm = lathe(bl, "shell_teal", prof, (0, 0, 0), n=40, tint=1.0)
	bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	# golden inside, thick lip, rivets
	inner = [(0.70, 0.02), (0.60, 0.20), (0.50, 0.45), (0.36, 0.70), (0.0, 0.82)]
	bm = lathe(bl, "bell_in", list(reversed(inner)), (0, 0, 0), n=28)
	bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	mid = bm.faces[:][0] if False else None
	bm.faces.ensure_lookup_table()
	f0 = bm.faces[len(bm.faces) // 2]
	if f0.normal.dot(X @ V(0, 0, 0.3) - f0.calc_center_median()) < 0:
		bmesh.ops.reverse_faces(bm, faces=bm.faces)
	bm = lathe(bl, "brass_dull", [(0.70, 0.02), (0.72, -0.05), (0.84, -0.05), (0.87, 0.0), (0.84, 0.08), (0.78, 0.10)], (0, 0, 0), n=40, smooth=False)
	bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	for i in range(20):
		sphere(bl, "brass_old", 0.026, bp(0.865, 0.035, i / 20 * 2 * math.pi), seg=6, rings=4)
	for z in (0.56, 0.60, 0.90):
		tube(bl, "brass_dull", [bp(rad(z) + 0.012, z, i / 30 * 2 * math.pi) for i in range(31)], 0.020, n=5)
	# the raised wave going round it
	for k in range(6):
		a0 = k / 6 * 2 * math.pi - math.pi / 2
		sw = []
		for i in range(6):
			sw.append((a0 - 0.62 + 0.62 * i / 6, 0.20 + 0.03 * math.sin(i / 6 * 3.1)))
		for i in range(20):
			t = i / 19
			th = -math.pi / 2 + t * 2 * math.pi * 1.35
			r_ = 0.135 * (1 - t * 0.74)
			sw.append((a0 + math.cos(th) * r_ / 0.62, 0.335 + math.sin(th) * r_))
		tube(bl, "brass_dull", [bp(rad(z) + 0.020, z, a) for a, z in sw], [0.016 + 0.003 * min(i, 5) for i in range(len(sw))], n=5)
	# crown, great ring and the broken chain over its shoulder
	bm = lathe(bl, "brass_dull", [(0.24, 0.92), (0.25, 1.0), (0.17, 1.03), (0.15, 1.10), (0.10, 1.13), (0.0, 1.13)], (0, 0, 0), n=18, smooth=False)
	bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	torus(bl, "brass_old", 0.17, 0.05, bp(0, 1.28, 0), rot=(66, 0, 0), seg=20, segr=8)
	chain(bl, [bp(0.05, 1.32, 0.0), bp(0.34, 1.05, 0.3), bp(0.60, 0.70, 0.45), bp(0.82, 0.30, 0.55), bp(0.94, 0.02, 0.6)], 0.075, 0.022, "bronze")
	bd = Dome(X @ V(0, 0, 0.10), (0.80, 0.80, 0.80))
	for d, m, s, sp in (((-0.75, -0.45, 0.45), 7, 0.10, 0.24), ((0.75, -0.15, 0.55), 5, 0.09, 0.2), ((-0.2, 0.9, 0.5), 6, 0.10, 0.24)):
		a = math.atan2(d[1], d[0])
		for i in range(m):
			aa, zz = a + rnd(-sp, sp) * 1.3, 0.22 + rnd(-0.10, 0.12)
			q = bp(rad(zz), zz, aa)
			barn(bl, q, q - (X @ V(0, 0, zz)), s * rnd(0.6, 1.15))
	coral_fan(bl, bp(rad(0.66), 0.66, math.pi * 1.0), (-0.65, -0.1, 0.9), 0.36, "coral")
	coral_fan(bl, bp(rad(0.55), 0.55, math.pi * 0.35), (0.35, 0.4, 0.9), 0.30, "coral_pink")
	for a in (math.pi * 1.10, math.pi * 1.85, math.pi * 0.62):
		weed(bl, bp(0.80, 0.12, a), 0.62, 4, (math.cos(a) * 0.12, math.sin(a) * 0.12, 0), 0.15)
	# clapper
	chain(bl, [bp(0, 0.80, 0), bp(0, 0.50, 0)], 0.045, 0.014, "brass_old")
	sphere(bl, "brass", 0.135, bp(0, -0.36 + 0.72, -1.57) + V(0, -0.06, -0.02), seg=14, rings=10)
	sphere(bl, "glass", 0.05, bp(0, 0.24, 0) + V(0, -0.06, 0), seg=8, rings=6)
	# the crab
	b = "body"
	bod = Dome((0, -0.12, 0.42), (0.47, 0.40, 0.26))
	sphere(b, "shell_dark", 1.0, (0, -0.12, 0.42), scale=(0.44, 0.37, 0.23), seg=16, rings=9)
	cracked(b, bod, 14, [("shell_rust", 4), ("shell_teal", 0.5)], thick=0.06, gap=0.012, sub=2, rough=0.015)
	for i in range(4):
		slab(b, "shell_tip", [V((i - 1.5) * 0.085, -0.50, 0.42), V((i - 1.5) * 0.08, -0.54, 0.31)], (0, -1, 0.1), 0.075, 0.04, 0.0, 1.0)
	for sx in (-1, 1):
		tube(b, "shell_rust", [V(sx * 0.13, -0.42, 0.55), V(sx * 0.16, -0.52, 0.70)], [0.05, 0.045], n=7)
		sphere(b, "eye", 0.092, (sx * 0.175, -0.58, 0.74), seg=12, rings=8)
		sphere(b, "eye_dark", 0.030, (sx * 0.18, -0.655, 0.775), seg=8, rings=5)
		slab(b, "shell_rust", [V(sx * 0.06, -0.55, 0.80), V(sx * 0.17, -0.54, 0.86), V(sx * 0.29, -0.52, 0.84)], (0, -0.4, 1), 0.10, 0.03, 0.0, 0.9)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-6, 0.74, 0.088), (24, 0.72, 0.085), (52, 0.66, 0.08))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.36, -0.12 + i * 0.13, 0.38), side, ang, reach, r, 0.20)
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		pincer(cn, "body", (side * 0.34, -0.36, 0.40), (side * 0.52, -0.70, 0.28), side, 0.50, yaw=side * -16, tilt=-4, mats=("shell_rust", "shell_rust"), teeth=3, armour=8)
		claws.append((cn, side))
	build_objects()
	k4 = lambda ph: min(1.0, ph * 5)
	hide = {"bell": lambda ph: ((0, -0.10 * k4(ph), -0.38 * k4(ph)), (24 * k4(ph) + S(ph * 3, 1.5), 0, 0), None)}
	for ln, side, out in legs:
		hide[ln] = lambda ph: ((0, 0, 0.12 * k4(ph)), None, (1 - 0.6 * k4(ph),) * 3)
	for cn, side in claws:
		hide[cn] = lambda ph, side=side: ((0, 0.30 * k4(ph), 0.05), None, (1 - 0.6 * k4(ph),) * 3)
	hide["body"] = lambda ph: ((0, 0, -0.10 * k4(ph)), None, None)
	anims(crab_walk_spec("bellcrab", legs, claws, bob=0.03, step=16, lift=18, extra={"hide": (24, hide)}), n=16)
	export("bellcrab", ao_dist=0.4)


# ------------------------------------------------------------------ lantern moth
def moth():
	"""sailcloth wings on brass-jointed bones, an amber heart, a silver mask and long ghostly tails"""
	reset(330)
	part("root")
	part("body", "root", (0, 0, 1.0))
	b = "body"
	z = 1.0
	# feathered body: rings of scales down the back
	for i in range(5):
		t = i / 4
		y = -0.20 + t * 0.62
		r_ = 0.17 * math.sin(math.pi * (0.30 + 0.62 * t)) + 0.035
		lathe(b, "shell_teal", [(r_ * 1.25, 0.16), (r_ * 1.15, 0.05), (r_ * 0.7, -0.02), (0.0, -0.04)], (0, y, z - 0.03 * i), n=10, rot=(-98, 0, 0), smooth=False, tint=1.15 - 0.10 * i)
	# the glowing heart in its cage: it hangs under the chest and shows from above between the wings
	hd = Dome((0, -0.20, z + 0.09), (0.185, 0.25, 0.165))
	sphere(b, "glass", 1.0, hd.c, scale=tuple(hd.r), seg=16, rings=11)
	for a in range(0, 180, 36):
		m = math.radians(a)
		tube(b, "brass", [hd.u(V(math.cos(m) * math.sin(q), math.cos(q), math.sin(m) * math.sin(q)), 1.05) for q in [0.25 + i / 8 * (math.pi - 0.5) for i in range(9)]], 0.017, n=5)
	for y in (-0.10, 0.12):
		rr = math.sqrt(1 - (y / 0.25) ** 2)
		torus(b, "brass", 0.185 * rr * 1.04, 0.018, hd.c + V(0, y, 0), rot=(90, 0, 0), seg=18, segr=5)
	for y, r_ in ((-0.27, 0.085), (0.25, 0.10)):
		cyl(b, "brass", r_, 0.06, hd.c + V(0, y, 0), rot=(90, 0, 0), n=10, smooth=False)
	marker("glow", (0, -0.2, z + 0.1), "body")
	# silver mask
	h = V(0, -0.53, z + 0.12)
	sphere(b, "silver", 1.0, h, scale=(0.115, 0.15, 0.10), seg=14, rings=9)
	for sx in (-1, 1):
		slab(b, "silver", [h + V(sx * 0.02, 0.10, 0.10), h + V(sx * 0.07, -0.02, 0.115), h + V(sx * 0.03, -0.17, 0.03)], (sx * 0.5, -0.2, 1), [0.07, 0.11, 0.03], 0.025, 0.0, 1.1)
		sphere(b, "eye", 0.048, h + V(sx * 0.072, -0.085, 0.045), seg=10, rings=7)
		leaf(b, "ghost", [h + V(sx * (0.05 + 0.34 * t), -0.02 - 0.42 * t + 0.10 * t * t, 0.10 + 0.24 * t - 0.12 * t * t) for t in [i / 6 for i in range(7)]], 0.12, (0.3, 1, 0), sx * 0.4)
	# tails
	for k in range(5):
		x = (k - 2) * 0.075
		L = 1.45 - 0.22 * abs(k - 2)
		ph = k * 1.7
		pts = [V(x * (1 + t * 2.0) + math.sin(t * 7 + ph) * 0.07, 0.42 + t * L, z - 0.10 - t * 0.42 + math.sin(t * 5 + ph) * 0.05) for t in [i / 11 for i in range(12)]]
		leaf(b, "ghost", pts, 0.17 if k == 2 else 0.12, (1, 0, 0.15), 0.5 * (k - 2))
	# wings
	for side in (-1, 1):
		wn = "wing_" + ("L" if side < 0 else "R")
		hinge = V(side * 0.12, -0.14, z + 0.10)
		part(wn, "body", hinge)
		def W(x, y, zz, side=side):
			return V(side * x, y, z + zz)
		sh, wrist = W(0.12, -0.14, 0.10), W(0.78, -0.56, 0.30)
		tips = [W(1.62, -0.62, 0.20), W(1.66, -0.12, 0.14), W(1.36, 0.36, 0.06), W(0.90, 0.60, 0.02), W(0.44, 0.58, 0.0)]
		tail = W(0.10, 0.26, 0.04)
		off = V(rnd(0, 9), rnd(0, 9), side)
		def panel(h0, e0, h1, e1, holes):
			"""cloth between two ribs h->e, sagging, with a hollow ragged hem"""
			nu, nv = 9, 6
			for mat in ("wing", "wing_mark"):
				bm = bmesh.new()
				grid = {}
				def at(i, j):
					if (i, j) not in grid:
						u, v = i / nu, j / nv
						bow = math.sin(math.pi * v)
						u2 = u * (1 - 0.20 * bow) + (0.02 * noise.noise(V(v * 9, u * 3, off.x)) if i == nu else 0)
						q = h0.lerp(e0, u2).lerp(h1.lerp(e1, u2), v)
						grid[(i, j)] = bm.verts.new(q - V(0, 0, 0.10 * bow * math.sin(math.pi * min(1, u * 1.1))))
					return grid[(i, j)]
				fs = []
				for i in range(nu):
					for j in range(nv):
						u, v = (i + 0.5) / nu, (j + 0.5) / nv
						q = h0.lerp(e0, u).lerp(h1.lerp(e1, u), v)
						if any((u - hu) ** 2 / 0.012 + (v - hv) ** 2 / 0.05 < 1 for hu, hv in holes):
							continue
						w = math.sin(q.length * 15 + 2.2 * noise.noise(q * 2.4 + off) * 3)
						mark = 0.30 < u < 0.86 and w > 0.45
						if mark == (mat == "wing_mark"):
							fs.append(bm.faces.new((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))))
				if not fs:
					bm.free()
					continue
				dup = bmesh.ops.duplicate(bm, geom=fs + list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}))
				bmesh.ops.reverse_faces(bm, faces=[g_ for g_ in dup["geom"] if isinstance(g_, bmesh.types.BMFace)])
				critter.kit._put(wn, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.94, 1.04), True)
		ribs = [(wrist, t) for t in tips[:3]] + [(sh.lerp(wrist, 0.45), tips[3]), (sh, tips[4]), (sh, tail)]
		hol = [[(0.62, 0.5)], [], [(0.5, 0.35)], [(0.75, 0.6)], []]
		for i in range(5):
			panel(ribs[i][0], ribs[i][1], ribs[i + 1][0], ribs[i + 1][1], hol[i])
		up = V(0, 0, 0.03)
		tube(wn, "brass_old", [sh + up, sh.lerp(wrist, 0.5) + V(0, 0, 0.10), wrist + up], [0.050, 0.042, 0.050], n=6)
		sphere(wn, "brass", 0.075, wrist + up, seg=8, rings=6)
		tusk(wn, [wrist + up, wrist + W(0.06, -0.12, 0.10) - V(0, 0, z), wrist + W(0.0, -0.24, 0.08) - V(0, 0, z)], 0.04, "brass_old", "shell_tip", 0.4, 6)
		for i, (h_, t) in enumerate(ribs[:5]):
			m = h_.lerp(t, 0.55) + V(0, 0, 0.05)
			tube(wn, "brass_old", [h_ + up, h_.lerp(t, 0.28) + V(0, 0, 0.05), m, t], [0.034, 0.028, 0.026, 0.016], n=5)
			sphere(wn, "brass", 0.042, m, seg=7, rings=5)
			e = t
			d = (t - h_).normalized()
			tusk(wn, [e, e + d * 0.07 - V(0, 0, 0.02), e + d * 0.12 - V(0, 0, 0.06)], 0.028, "brass_old", "shell_tip", 0.4, 5)
			if i in (0, 1, 2, 4):
				tube(wn, "brass", [e, e - V(0, 0, 0.12)], 0.010, n=4)
				lantern(wn, tuple(e - V(0, 0, 0.40)), 0.85)
	build_objects()
	fly = {
		"wing_L": lambda ph: (None, (S(ph, 5, 0.2), S(ph, 26) - 2, 0), None),
		"wing_R": lambda ph: (None, (S(ph, 5, 0.2), -S(ph, 26) + 2, 0), None),
		"body": lambda ph: ((0, 0, C(ph, 0.07)), (S(ph, 5), 0, 0), None),
	}
	anims({"fly": (14, fly), "walk": (14, fly), "idle": (18, fly)})
	export("moth", ao_dist=0.25)


# ------------------------------------------------------------------ boss: the one-clawed wreck
def boss():
	"""a crab as big as a boat with a wrecked hull for a back, one enormous claw and one burning eye"""
	reset(340)
	part("root")
	part("body", "root", (0, 0, 1.5))
	b = "body"
	c = V(0, 0.1, 1.45)
	hull = Dome(c, (1.42, 1.15, 0.80))
	sphere(b, "shell_dark", 1.0, c, scale=(1.30, 1.05, 0.66), seg=24, rings=14)
	# belly and cheeks
	cracked(b, Dome(c - V(0, 0, 0.06), (1.30, 1.06, 0.66)), 26, [("shell_rust", 3), ("shell_dark", 1.4)], thick=0.12, gap=0.02, sub=3, keep=lambda d: -0.85 < d.z < 0.12, rough=0.03)
	# the shell: three rows of plates like the strakes of a hull, each edged with gold
	for q0, q1, lift, n, a0 in ((0.62, 1.04, 0.16, 9, 10), (0.34, 0.74, 0.12, 7, 30), (0.0, 0.46, 0.08, 5, 0)):
		for k in range(n):
			w = 360 / n
			a = a0 + k * w
			scale_plate(b, hull, a - w * 0.54, a + w * 0.54, q0, q1 + rnd(-0.02, 0.05), lift, "shell_teal" if rnd(0, 1) > 0.20 else "shell_rust", "brass_dull", 0.026, 0.05, th=0.07)
			if q0 > 0:
				m = math.radians(a)
				q = (q0 + q1) * 0.5 * math.pi / 2
				for s2 in (-0.3, 0.3):
					d = V(math.cos(m + s2 * w / 57), math.sin(m + s2 * w / 57), 1 / math.tan(q + 0.18))
					pt = hull.u(d)
					sphere(b, "brass_old", 0.045, pt + hull.n(pt) * (lift * 0.8 + 0.07), seg=6, rings=4)
	# the brow, the eye and the mouth
	look = V(0, -0.80, 0.62).normalized()
	e = V(0.0, -1.10, 1.80)
	sphere(b, "shell_dark", 1.0, e - look * 0.12, scale=(0.50, 0.30, 0.30), rot=(-38, 0, 0), seg=16, rings=10, tint=0.6)
	big_eye(b, e, 0.235, look, "shell_rust", "fire_eye", slit=True)
	for sx in (-1, 1):
		br = [e + V(sx * 0.02, 0.02, 0.17), e + V(sx * 0.30, 0.04, 0.30), e + V(sx * 0.66, 0.22, 0.34), e + V(sx * 1.00, 0.52, 0.22)]
		slab(b, "shell_teal", br, (sx * 0.1, -0.50, 1), [0.16, 0.34, 0.40, 0.22], 0.15, 0.04, 1.0)
		tube(b, "brass_dull", [q + V(0, -0.15 - 0.03 * (i == 2), 0.03) for i, q in enumerate(br)], 0.045, n=6)
		lo = [e + V(sx * 0.03, -0.20, -0.20), e + V(sx * 0.36, -0.10, -0.16), e + V(sx * 0.74, 0.16, -0.10)]
		slab(b, "shell_rust", lo, (0, -1, 0.75), [0.18, 0.24, 0.12], 0.12, 0.03, 0.9)
	for i in range(8):
		x = (i - 3.5) * 0.17
		y = -1.12 + 0.18 * abs(x) ** 1.5
		tusk(b, bez(V(x, y + 0.10, 1.28), V(x, y - 0.10, 1.20), V(x * 0.9, y - 0.02, 0.96 + 0.05 * (i % 2)), 4), 0.105, "shell_tip", "shell_tip", 0.5, 7)
	for i in range(6):
		x = (i - 2.5) * 0.20
		slab(b, "shell_rust", [V(x, -0.92 + 0.15 * abs(x), 0.92), V(x, -0.86, 0.74)], (0, -1, -0.2), 0.19, 0.07, 0.02)
	# the wreck on its back: planking, a broken mast with its yard, ribs
	top = Dome(c, (1.42, 1.15, 0.92))
	for x, y, ang, L, w in [(-0.10, 0.30, 12, 1.7, 0.24), (0.20, 0.55, -10, 1.4, 0.22), (0.15, 0.05, -22, 1.3, 0.20), (-0.45, 0.42, 66, 1.0, 0.20)]:
		dome_plank(b, top, "driftwood" if L > 1.35 else "wood_dark", x, y, ang, L, w, 0.10, 0.08, 0.12, 6)
	m0 = V(0.30, 0.30, 2.25)
	for a, d, L, w in [(m0, (0.22, 0.12, 1), 1.55, 0.24), (V(-0.12, 0.42, 2.20), (-0.30, 0.10, 1), 0.95, 0.19), (V(0.78, 0.45, 2.05), (0.55, 0.10, 1), 0.80, 0.16), (V(0.55, 0.65, 2.0), (0.15, 0.40, 1), 0.65, 0.15)]:
		d = V(d).normalized()
		slab(b, "driftwood" if w > 0.2 else "wood_dark", [a - d * 0.25, a + d * L * 0.5, a + d * L], (0, -1, 0.2), w, w * 0.85, 0.16)
	md = V(0.22, 0.12, 1).normalized()
	yard = m0 + md * 1.18
	slab(b, "wood_dark", [yard + V(-0.38, -0.12, 0.16), yard + V(0.10, -0.14, 0.02), yard + V(0.62, -0.12, -0.12)], (0, -1, 0.1), 0.14, 0.12, 0.08)
	rope(b, [yard + V(0.50, -0.14, -0.1), yard + V(0.55, -0.12, -0.6)], 0.028)
	sphere(b, "brass_old", 0.08, yard + V(0.55, -0.12, -0.64), seg=8, rings=6)
	for k in range(4):
		torus(b, "rope", 0.17, 0.035, yard + md * (k * 0.055 - 0.08), rot=rot_to(md), seg=12, segr=5)
	leaf(b, "wing", [m0 + md * 1.35 + V(0.1 + 0.75 * t, 0.05 + 0.3 * t, 0.10 * math.sin(t * 6)) for t in [i / 7 for i in range(8)]], 0.20, (0, 0.3, 1), 0.5, 0.75)
	# lashings
	for y0, bow in ((0.05, 0.10), (0.58, -0.1)):
		rope(b, [top.top(-1.25 + 2.5 * i / 14, y0 + bow * math.sin(i * 0.6), 0.16)[0] for i in range(15)], 0.055)
	rope(b, [top.top(-0.55 + 0.35 * i / 10, -0.75 + 1.7 * i / 10, 0.17)[0] for i in range(11)], 0.055)
	# the red and white float
	f = V(-0.80, 0.02, 2.36)
	for k in range(6):
		bm = bmesh.new()
		bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=0.36)
		dead = [q for q in bm.faces if int((math.atan2(q.calc_center_median().y, q.calc_center_median().x) + math.pi) / (math.pi / 3)) % 6 != k]
		bmesh.ops.delete(bm, geom=dead, context='FACES')
		critter.kit._put(b, bm, "float_red" if k % 2 else "white", f, (62, 12, 0), 0.92, True)
	torus(b, "rope", 0.372, 0.03, f, rot=(20, 60, 0), seg=22, segr=5)
	torus(b, "rope", 0.372, 0.03, f, rot=(80, 0, 20), seg=22, segr=5)
	for d, k, s, sp in (((0.42, -0.62, 1.0), 8, 0.16, 0.26), ((0.85, -0.10, 0.75), 6, 0.14, 0.24), ((-0.55, 0.85, 0.7), 7, 0.15, 0.30), ((-0.85, -0.45, 0.6), 5, 0.13, 0.2)):
		barn_patch(b, Dome(c, (1.50, 1.24, 0.94)), d, k, s, sp)
	coral_fan(b, V(1.05, 0.15, 2.02), (0.5, 0, 1), 0.62, "coral", 6)
	coral_fan(b, V(-1.12, -0.25, 1.95), (-0.5, -0.15, 1), 0.50, "coral_pink", 6)
	coral_fan(b, V(-0.40, 0.95, 1.95), (-0.2, 0.5, 1), 0.50, "coral", 5)
	# a scallop shell
	sc = V(0.62, -0.72, 2.12)
	for i in range(7):
		a = math.radians(-60 + 20 * i)
		tube(b, "shell_tip", [sc, sc + V(math.sin(a) * 0.14, -math.cos(a) * 0.10, 0.10), sc + V(math.sin(a) * 0.26, -math.cos(a) * 0.20, 0.03)], [0.02, 0.055, 0.045], n=5, tint=1.0 if i % 2 else 0.85)
	for sx, y in ((-1, -0.35), (-1, 0.25), (1, -0.25), (1, 0.35)):
		weed(b, (sx * 1.38, y, 1.72), 1.0, 5, (sx * 0.2, 0, 0), 0.24)
	weed(b, (-0.62, -0.95, 2.05), 0.75, 3, (0, -0.10, 0), 0.18)
	weed(b, (0.35, 1.12, 1.85), 1.0, 5, (0, 0.2, 0), 0.24)
	weed(b, f + V(-0.2, 0.1, 0.3), 0.8, 3, (-0.5, 0.1, 0.1), 0.2)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((4, 1.62, 0.205), (28, 1.60, 0.20), (54, 1.45, 0.185))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.92, -0.15 + i * 0.36, 1.25), side, ang, reach, r, 0.55, rim="brass_dull")
			legs.append((nm, side, out))
	# the one great claw, and the stump of the other
	claws = []
	pincer("claw_L", "body", (-0.85, -0.70, 1.30), (-1.32, -1.28, 1.02), -1, 1.42, yaw=26, tilt=2, rim="brass_dull", teeth=6, armour=18, seg=14)
	hc = P("claw_L").pivot
	hand = Dome(V(-1.45, -1.62, 1.05), (0.60, 0.66, 0.42))
	barn_patch("claw_L", hand, (-0.5, 0.3, 1), 6, 0.15, 0.32)
	barn_patch("claw_L", hand, (0.45, -0.1, 1), 4, 0.12, 0.2)
	weed("claw_L", (-1.95, -1.35, 1.25), 0.9, 4, (-0.2, 0, 0), 0.22)
	coral_fan("claw_L", V(-1.52, -1.30, 1.42), (-0.2, 0.3, 1), 0.36, "coral_pink", 5)
	claws.append(("claw_L", -1))
	sh = V(0.85, -0.70, 1.30)
	part("claw_R", "body", sh)
	el = V(1.28, -1.02, 1.30)
	cuff("claw_R", "flesh_red", sh, el, 0.18, 0.20)
	cuff("claw_R", "shell_rust", sh.lerp(el, 0.35), el, 0.22, 0.27)
	for k in range(5):
		a = k * 2 * math.pi / 5
		cone("claw_R", "shell_tip", 0.07, 0.24, el + V(math.cos(a) * 0.10, -0.02, math.sin(a) * 0.10), n=5, rot=rot_to(V(0.6 + math.cos(a) * 0.4, -0.7, math.sin(a) * 0.5)), smooth=False)
	rope("claw_R", [el.lerp(sh, 0.25) + V(math.cos(a) * 0.05 + 0.02, math.cos(a) * 0.25, math.sin(a) * 0.27) for a in [i / 14 * 2 * math.pi for i in range(15)]], 0.04)
	part("claw_R_f", "claw_R", el)
	claws.append(("claw_R", 1))
	build_objects()
	anims(crab_walk_spec("boss", legs, claws, bob=0.09, step=12, lift=14), n=16)
	export("boss", ao_dist=0.8, ao_rays=16)


def bits():
	"""what flies off the One-Clawed Wreck when it comes apart: a plank, a plate of its shell and the stump of its mast"""
	reset(341)
	part("f")
	slab("f", "driftwood", [V(-0.62, 0.02, 0.0), V(-0.05, 0.0, 0.04), V(0.40, -0.03, 0.01)], (0, 0, 1), [0.25, 0.27, 0.24], 0.09, 0.04)
	for y, x1 in ((0.07, 0.66), (-0.05, 0.54)):
		slab("f", "driftwood", [V(0.36, y, 0.01), V(x1, y * 1.3, 0.03)], (0, 0, 1), [0.12, 0.05], 0.06, 0.02)
	for x in (-0.48, 0.10):
		for y in (-0.06, 0.07):
			sphere("f", "brass_old", 0.028, (x, y, 0.07), seg=6, rings=4)
	barnacles("f", (-0.22, 0.03, 0.06), 6, 0.05, 0.12)
	build_objects()
	export("bit_plank", ao=False)
	reset(342)
	part("f")
	d = Dome(V(0, 0, -0.95), (1.42, 1.15, 0.95))
	scale_plate("f", d, 58, 118, 0.05, 0.50, 0.05, "shell_teal", "brass_dull", 0.03, 0.05, th=0.07)
	build_objects()
	export("bit_plate", ao=False)
	reset(343)
	part("f")
	slab("f", "wood_dark", [V(0, 0, -0.60), V(0.02, 0, 0.0), V(0.05, 0, 0.48)], (0, -1, 0.1), [0.24, 0.23, 0.20], 0.20, 0.10)
	for k in range(4):
		torus("f", "rope", 0.155, 0.035, (0.0, 0.0, -0.10 + k * 0.058), seg=12, segr=5)
	rope("f", [V(0.14, -0.05, 0.02), V(0.26, -0.10, -0.22), V(0.22, -0.16, -0.52)], 0.028)
	build_objects()
	export("bit_mast", ao=False)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for name, fn in [("crab", crab), ("urchin", urchin), ("bellcrab", bellcrab), ("moth", moth), ("boss", boss), ("bits", bits)]:
		if "all" in which or name in which:
			fn()
