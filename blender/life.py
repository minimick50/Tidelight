import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from mathutils import Vector, Matrix, noise

# The small living things around the islands: gulls, butterflies, fish, shore crabs, dolphins...
# scripts/world3d/life.gd draws each kind with one MultiMesh and bends the mesh in a shader, so every
# creature here is ONE mesh with ONE material and no animations. What the shader has to know about a
# point (which limb it is on, where that limb hinges, where the point sits in a second pose) travels
# in the texture coordinates: eight pairs, which Godot reads as UV, UV2, CUSTOM0, CUSTOM1, CUSTOM2.
# Origin on the ground under the model, front = -Y, metres.

kit.PAL.update({
	"life":        ((1.0, 1.0, 1.0), 0.75, 0.0, None, 0, 0.0),
	"gull_white":  ((0.96, 0.96, 0.94), 0.8, 0.0, None, 0, 0.0),
	"gull_grey":   ((0.70, 0.75, 0.80), 0.8, 0.0, None, 0, 0.0),
	"gull_grey2":  ((0.78, 0.82, 0.86), 0.8, 0.0, None, 0, 0.0),
	"gull_black":  ((0.11, 0.12, 0.15), 0.8, 0.0, None, 0, 0.0),
	"gull_beak":   ((0.98, 0.70, 0.16), 0.6, 0.0, None, 0, 0.0),
	"gull_spot":   ((0.86, 0.24, 0.10), 0.6, 0.0, None, 0, 0.0),
	"gull_leg":    ((0.96, 0.58, 0.36), 0.7, 0.0, None, 0, 0.0),
	"glint":       ((1.0, 1.0, 1.0), 0.3, 0.0, None, 0, 0.0),
	"fly_wing":    ((0.98, 0.98, 0.98), 0.8, 0.0, None, 0, 0.0),
	"fly_root":    ((0.74, 0.74, 0.76), 0.8, 0.0, None, 0, 0.0),
	"fly_edge":    ((0.20, 0.17, 0.18), 0.8, 0.0, None, 0, 0.0),
	"fly_dot":     ((0.95, 0.95, 0.95), 0.8, 0.0, None, 0, 0.0),
	"dart_body":   ((0.95, 0.95, 0.95), 0.6, 0.0, None, 0, 0.0),
	"dart_band":   ((0.45, 0.47, 0.50), 0.6, 0.0, None, 0, 0.0),
	"dart_wing":   ((0.86, 0.95, 0.98), 0.6, 0.0, None, 0, 0.0),
	"dart_rib":    ((0.42, 0.55, 0.60), 0.6, 0.0, None, 0, 0.0),
	"fish_back":   ((0.16, 0.36, 0.42), 0.5, 0.0, None, 0, 0.0),
	"fish_side":   ((0.80, 0.88, 0.90), 0.5, 0.0, None, 0, 0.0),
	"fish_gold":   ((0.98, 0.70, 0.22), 0.5, 0.0, None, 0, 0.0),
	"fish_fin":    ((0.32, 0.52, 0.56), 0.5, 0.0, None, 0, 0.0),
	"crab_shell":  ((0.97, 0.50, 0.17), 0.7, 0.0, None, 0, 0.0),
	"crab_cream":  ((0.99, 0.89, 0.69), 0.7, 0.0, None, 0, 0.0),
	"crab_leg":    ((0.95, 0.60, 0.29), 0.7, 0.0, None, 0, 0.0),
	"crab_eye":    ((1.0, 0.99, 0.95), 0.5, 0.0, None, 0, 0.0),
	"dolph_back":  ((0.27, 0.41, 0.52), 0.5, 0.0, None, 0, 0.0),
	"dolph_side":  ((0.56, 0.69, 0.77), 0.5, 0.0, None, 0, 0.0),
	"dolph_belly": ((0.95, 0.96, 0.94), 0.5, 0.0, None, 0, 0.0),
	"whale_back":  ((0.17, 0.27, 0.36), 0.5, 0.0, None, 0, 0.0),
	"whale_side":  ((0.30, 0.43, 0.52), 0.5, 0.0, None, 0, 0.0),
	"whale_belly": ((0.88, 0.90, 0.88), 0.5, 0.0, None, 0, 0.0),
	"jelly":       ((1.0, 1.0, 1.0), 0.5, 0.0, None, 0, 0.0),
})


# ---------------------------------------------------------------- helpers

def mix(a, b, t):
	return a + (b - a) * t


def sm(a, b, x):
	t = max(0.0, min(1.0, (x - a) / (b - a)))
	return t * t * (3 - 2 * t)


def curve(pts, x):
	"""a smooth line through (x, value...) points; values may be numbers or tuples"""
	if x <= pts[0][0]:
		return pts[0][1:] if len(pts[0]) > 2 else pts[0][1]
	if x >= pts[-1][0]:
		return pts[-1][1:] if len(pts[-1]) > 2 else pts[-1][1]
	for i in range(len(pts) - 1):
		a, b = pts[i], pts[i + 1]
		if a[0] <= x <= b[0]:
			p0 = pts[i - 1] if i > 0 else a
			p3 = pts[i + 2] if i + 2 < len(pts) else b
			h = b[0] - a[0]
			t = (x - a[0]) / h
			out = []
			for k in range(1, len(a)):
				m0 = (b[k] - p0[k]) / max(b[0] - p0[0], 1e-6) * h
				m1 = (p3[k] - a[k]) / max(p3[0] - a[0], 1e-6) * h
				t2, t3 = t * t, t * t * t
				out.append((2 * t3 - 3 * t2 + 1) * a[k] + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * b[k] + (t3 - t2) * m1)
			return tuple(out) if len(out) > 1 else out[0]


def loft(p, mat, secs, n=12, steps=0, tint=1.0, flat=0.0):
	"""a smooth body along Y: secs = (y, middle z, half width, half height); steps > 0 resamples the
	line smoothly; flat 0..1 squares the underside a little"""
	if steps > 0:
		y0, y1 = secs[0][0], secs[-1][0]
		secs = [(y0 + (y1 - y0) * i / steps,) + tuple(curve(secs, y0 + (y1 - y0) * i / steps)) for i in range(steps + 1)]
	bm = bmesh.new()
	rings = []
	for y, z, rx, rz in secs:
		ring = []
		for j in range(n):
			a = 2 * math.pi * j / n
			sz = math.sin(a)
			if sz < 0:
				sz *= 1.0 - flat * 0.35
			ring.append(bm.verts.new((math.cos(a) * rx, y, z + sz * rz)))
		rings.append(ring)
	for i in range(len(rings) - 1):
		A, B = rings[i], rings[i + 1]
		for j in range(n):
			bm.faces.new((A[j], B[j], B[(j + 1) % n], A[(j + 1) % n]))
	for ring, s, flip in ((rings[0], secs[0], False), (rings[-1], secs[-1], True)):
		c = bm.verts.new((0, s[0] + (s[2] * 0.5 if flip else -s[2] * 0.5), s[1]))
		for j in range(n):
			a, b = ring[j], ring[(j + 1) % n]
			bm.faces.new((c, b, a) if flip else (c, a, b))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	return kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, True)


def patch(p, mat, rows, tint=1.0, smooth=True):
	"""a sheet through a grid of points (rows of equal length), seen from both sides"""
	bm = bmesh.new()
	g = [[bm.verts.new(q) for q in r] for r in rows]
	for i in range(len(g) - 1):
		for j in range(len(g[0]) - 1):
			q = (g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j])
			if len({tuple(round(k, 6) for k in v.co) for v in q}) >= 3:
				bm.faces.new(q)
	bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
	up = sum((f.normal.z * f.calc_area() for f in bm.faces), 0.0) if not bm.normal_update() else 0.0
	if up < 0:
		bmesh.ops.reverse_faces(bm, faces=bm.faces)
	return kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, smooth)


def feather(p, bands, root, tip, w, ridge=0.16, bend=0.0, blunt=0.55, tint=1.0):
	"""one chunky feather lying flat: bands = [(end 0..1, material), ...] from root to tip"""
	root, tip = Vector(root), Vector(tip)
	d = tip - root
	L = d.length
	d.normalize()
	side = Vector((-d.y, d.x, 0)).normalized()
	def at(t):
		half = curve([(0.0, 0.55), (0.3, 0.95), (0.65, 1.0), (0.86, 0.86), (0.96, blunt), (1.0, 0.12)], t) * w * 0.5
		c = root + d * L * t + side * bend * L * t * t
		return [c - side * half, c + Vector((0, 0, ridge * w * (1 - t * 0.6))), c + side * half]
	t0 = 0.0
	for end, mat in bands:
		n = max(1, round((end - t0) * 5))
		ts = [t0 + (end - t0) * i / n for i in range(n + 1)]
		if end >= 1.0 and n < 3:
			ts = [t0, mix(t0, 1.0, 0.55), mix(t0, 1.0, 0.85), 1.0]
		patch(p, mat, [at(t) for t in ts], tint=tint)
		t0 = end


def ball(p, mat, r, at, scale=(1, 1, 1), seg=10, rings=7, tint=1.0, rot=(0, 0, 0)):
	return sphere(p, mat, r, at, scale=scale, seg=seg, rings=rings, tint=tint, rot=rot)


def gd(v):
	"""Blender point or direction to Godot axes"""
	return (v[0], v[2], -v[1])


def finish(name, data=None, paint=None, pose=None, pose_b=None, ao_dist=0.15, ao_k=0.5, ao=True):
	"""join every part into one mesh with one material and export it.
	paint(part, material, point, normal, colour) -> colour     repaints the baked vertex colours
	pose(part, point) -> point                                  the pose the mesh is stored in (default: as built)
	pose_b(part, point) -> point                                a second pose, stored as an offset in CUSTOM0.xyz, normal in CUSTOM1.xyz
	data(part, point) -> {slot: number}                         numbers for the shader. Slots 0..15 = UV.xy, UV2.xy,
	                                                            CUSTOM0.xyzw, CUSTOM1.xyzw, CUSTOM2.xyzw"""
	build_objects()
	colorize(ao=ao, ao_dist=ao_dist, ao_k=ao_k)
	objs = []
	used = 2
	for pn in kit._order:
		ob = kit._parts[pn].obj
		me = ob.data
		if not me.polygons:
			bpy.data.objects.remove(ob)
			continue
		objs.append(ob)
		mw = ob.matrix_world.copy()
		me.transform(mw)
		ob.parent = None
		ob.matrix_world = Matrix.Identity(4)
		built = [v.co.copy() for v in me.vertices]
		if paint:
			ca = me.color_attributes["Col"]
			for pl in me.polygons:
				mn = me.materials[pl.material_index].name
				for li in pl.loop_indices:
					v = me.vertices[me.loops[li].vertex_index]
					c = ca.data[li].color_srgb
					q = paint(pn, mn, v.co, v.normal if pl.use_smooth else pl.normal, Vector((c[0], c[1], c[2])))
					ca.data[li].color_srgb = (min(1, max(0, q[0])), min(1, max(0, q[1])), min(1, max(0, q[2])), 1.0)
		slots = [[0.0] * 16 for _ in me.vertices]
		if data:
			for v in me.vertices:
				for k, x in data(pn, built[v.index]).items():
					slots[v.index][k] = x
					used = max(used, k + 1)
		norm_b = None
		if pose_b:
			used = max(used, 12)
			b_pts = [Vector(pose_b(pn, q)) for q in built]
			for v in me.vertices:
				v.co = b_pts[v.index]
			me.update()
			norm_b = [Vector(c.vector) for c in me.corner_normals]
		if pose:
			for v in me.vertices:
				v.co = Vector(pose(pn, built[v.index]))
		elif pose_b:
			for v in me.vertices:
				v.co = built[v.index]
		me.update()
		pairs = (used + 1) // 2
		while me.uv_layers:                       # the ones for grain and moss: here all of them carry numbers for the shader
			me.uv_layers.remove(me.uv_layers[0])
		for k in range(pairs):
			uv = me.uv_layers.new(name="D%d" % k)
			for lp in me.loops:
				s = slots[lp.vertex_index]
				if pose_b:
					off = gd(b_pts[lp.vertex_index] - me.vertices[lp.vertex_index].co)
					nb = gd(norm_b[lp.index])
					s = s[:4] + list(off) + [s[7]] + list(nb) + s[11:]
				uv.data[lp.index].uv = (s[k * 2], 1.0 - s[k * 2 + 1])
		m = kit.material("life")
		me.materials.clear()
		me.materials.append(m)
		for pl in me.polygons:
			pl.material_index = 0
	# every part must carry the same number of layers before they are joined
	most = max(len(o.data.uv_layers) for o in objs)
	for o in objs:
		while len(o.data.uv_layers) < most:
			uv = o.data.uv_layers.new(name="D%d" % len(o.data.uv_layers))
			for q in uv.data:
				q.uv = (0.0, 1.0)
	bpy.ops.object.select_all(action='DESELECT')
	for o in objs:
		o.select_set(True)
	bpy.context.view_layer.objects.active = objs[0]
	if len(objs) > 1:
		bpy.ops.object.join()
	ob = bpy.context.view_layer.objects.active
	ob.name = name
	ob.data.name = name
	for o in list(bpy.data.objects):
		if o != ob:
			bpy.data.objects.remove(o)
	path = os.path.join(kit.OUT, name + ".glb")
	bpy.ops.object.select_all(action='DESELECT')
	bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True,
		export_apply=False, export_animations=False)
	tris = sum(len(pl.vertices) - 2 for pl in ob.data.polygons)
	print("EXPORTED", name, len(ob.data.vertices), "verts", tris, "tris")


# ---------------------------------------------------------------- gull
# Built in flight: level, wings spread, feet tucked under the tail. The second pose is standing: body
# tipped up, neck raised, wings folded along the back, feet on the ground.

GULL_MID = Vector((0, 0.02, 0.30))
GULL_BODY = [(-0.372, 0.352, 0.030, 0.030), (-0.355, 0.355, 0.055, 0.056), (-0.315, 0.358, 0.081, 0.081), (-0.265, 0.347, 0.080, 0.081),
	(-0.205, 0.325, 0.084, 0.087), (-0.120, 0.305, 0.116, 0.113), (-0.010, 0.297, 0.130, 0.120), (0.090, 0.300, 0.113, 0.100),
	(0.170, 0.308, 0.078, 0.064), (0.235, 0.314, 0.044, 0.030)]
GULL_HEAD = Vector((0, -0.31, 0.357))        # middle of the head in flight
GULL_HEAD_UP = Vector((0, -0.232, 0.505))    # and standing
WING_X = (0.085, 0.78)
WING_LEAD = [(0.0, -0.125), (0.2, -0.172), (0.42, -0.215), (0.6, -0.185), (0.8, -0.085), (1.0, 0.045)]
WING_CHORD = [(0.0, 0.28), (0.2, 0.30), (0.42, 0.30), (0.6, 0.27), (0.8, 0.18), (1.0, 0.06)]
WING_Z = [(0.0, 0.352), (0.42, 0.392), (1.0, 0.360)]


def _wing_z(x):
	return curve(WING_Z, (abs(x) - WING_X[0]) / (WING_X[1] - WING_X[0]))


def _tilt(p, deg, about):
	"""nose up by deg"""
	a = math.radians(-deg)
	q = p - about
	return about + Vector((q.x, q.y * math.cos(a) - q.z * math.sin(a), q.y * math.sin(a) + q.z * math.cos(a)))


def gull_stand(part, p):
	tip = 15.0
	if part.startswith("wing"):
		side = 1.0 if p.x > 0 else -1.0
		s = max(0.0, (abs(p.x) - WING_X[0]) / (WING_X[1] - WING_X[0]))
		c = (p.y - curve(WING_LEAD, s)) / curve(WING_CHORD, s)
		c = max(-0.1, min(1.12, c))
		t = p.z - _wing_z(p.x)
		y = mix(-0.165, 0.445, s ** 0.88)
		z, rx, rz = curve(GULL_BODY, y)
		k = sm(0.17, 0.40, y)          # behind the body the shut wings close over the tail
		rx = mix(rx * 1.05 + 0.006, 0.030, k)
		rz = mix(rz * 1.05 + 0.006, 0.030, k)
		z = mix(z, 0.322, k)
		a = math.radians(mix(mix(-34, 86, c), mix(-10, 80, c), k))
		out = 1.0 + (0.004 + t * 0.9) / max(rx, 0.03)
		q = Vector((side * rx * math.cos(a) * out, y, z + rz * math.sin(a) * out))
		return _tilt(q, tip, GULL_MID)
	if part == "leg_L" or part == "leg_R":
		return p
	b = _tilt(p, tip, GULL_MID)
	if part == "tail":
		q = Vector((p.x * mix(1.0, 0.5, sm(0.2, 0.4, p.y)), p.y, p.z))
		return _tilt(q, tip, GULL_MID)
	w = sm(-0.135, -0.265, p.y)
	h = GULL_HEAD_UP + (_tilt(p, -5.0, GULL_HEAD) - GULL_HEAD) * 1.06
	return b.lerp(h, w)


def gull_fly(part, p):
	"""legs are built standing: in flight they trail back under the tail"""
	if part == "leg_L" or part == "leg_R":
		hip = Vector((0.052 if p.x > 0 else -0.052, 0.045, 0.205))
		q = p - hip
		a = math.radians(97)
		return hip + Vector((q.x * 0.6, q.y * math.cos(a) - q.z * math.sin(a), (q.y * math.sin(a) + q.z * math.cos(a)) * 0.8)) + Vector((0, 0, 0.018))
	return p


def gull():
	reset(700)
	part("body")
	loft("body", "gull_white", GULL_BODY, n=14, steps=15)
	for sx in (-1, 1):
		ball("body", "eye_dark", 0.0175, (sx * 0.069, -0.325, 0.374), scale=(0.6, 1, 1), seg=8, rings=6)
		ball("body", "glint", 0.0055, (sx * 0.079, -0.331, 0.381), seg=6, rings=4)
	tube("body", "gull_beak", [(0, -0.362, 0.350), (0, -0.405, 0.347), (0, -0.448, 0.341), (0, -0.478, 0.326)], [0.034, 0.030, 0.024, 0.006], n=8, tint=1.0)
	ball("body", "gull_spot", 0.0125, (0, -0.444, 0.324), scale=(1.5, 1, 0.8), seg=8, rings=5)
	part("tail")
	for k in range(5):
		a = (k - 2) * 11.0
		d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
		r = Vector((d.x * 0.16, 0.18, 0.318 - abs(k - 2) * 0.004))
		feather("tail", [(1.0, "gull_white")], r, r + d * (0.255 - abs(k - 2) * 0.012), 0.066, blunt=0.75, tint=0.97 - 0.05 * (k % 2))
	for side, wn in ((1, "wing_L"), (-1, "wing_R")):
		part(wn)
		def at(x, y, t):
			return (side * x, y, _wing_z(x) + t)
		# flight feathers of the hand: grey at the root, black towards the tip, a white dot at the end
		for i in range(7):
			t = i / 6
			rx, ry = mix(0.345, 0.500, t), mix(-0.105, -0.172, t)
			a = math.radians(mix(84, 37, t ** 0.9))
			L = mix(0.205, 0.355, t)
			tx, ty = rx + math.cos(a) * L, ry + math.sin(a) * L
			black = mix(0.80, 0.34, t)
			lay = 0.002 + 0.0022 * (6 - i)
			bands = [(black, "gull_grey"), (0.90, "gull_black"), (1.0, "gull_white")] if i > 0 else [(0.80, "gull_grey"), (1.0, "gull_white")]
			feather(wn, bands, at(rx, ry, lay), at(tx, ty, lay), 0.062, blunt=0.5, tint=0.97 + 0.05 * (i % 2))
		# feathers of the arm, with the white line along the back edge of the wing
		for i in range(7):
			t = i / 6
			rx = mix(0.095, 0.345, t)
			tx = rx + mix(-0.004, 0.028, t)
			lay = 0.012 + 0.0015 * (i % 2)
			feather(wn, [(0.76, "gull_grey"), (1.0, "gull_white")], at(rx, mix(-0.03, -0.095, t), lay), at(tx, mix(0.158, 0.105, t), lay), 0.058, blunt=0.8, tint=0.95 + 0.06 * (i % 2))
		# a second row over their roots
		for i in range(8):
			t = i / 7
			rx = mix(0.100, 0.440, t)
			feather(wn, [(1.0, "gull_grey2")], at(rx, mix(-0.075, -0.165, t), 0.020), at(rx + mix(0.0, 0.03, t), mix(0.052, -0.005, t), 0.017), 0.056, blunt=0.8, tint=0.96 + 0.06 * (i % 2))
		# the smooth front of the wing, rounded over the leading edge
		rows = []
		for i in range(9):
			s = mix(0.0, 0.70, i / 8)
			x = mix(WING_X[0] - 0.03, WING_X[1], s)
			y0 = curve(WING_LEAD, s)
			ch = curve(WING_CHORD, s) * mix(0.42, 0.16, sm(0.35, 0.70, s))
			rows.append([at(x, y0 + 0.012, -0.012), at(x, y0, 0.006), at(x, y0 + ch * 0.35, 0.034 - 0.014 * s), at(x, y0 + ch * 0.75, 0.034 - 0.014 * s), at(x, y0 + ch, 0.022 - 0.010 * s)])
		patch(wn, "gull_grey2", rows, tint=1.0)
	for side, ln in ((1, "leg_L"), (-1, "leg_R")):
		part(ln)
		x = side * 0.052
		tube(ln, "gull_leg", [(x, 0.045, 0.215), (x * 1.04, 0.055, 0.115), (x * 1.08, 0.030, 0.012)], [0.020, 0.0135, 0.0135], n=6, tint=1.0)
		f = [(x * 1.08, 0.036, 0.020), (x * 1.08 - 0.036, -0.034, 0.006), (x * 1.08, -0.046, 0.009), (x * 1.08 + 0.036, -0.034, 0.006)]
		patch(ln, "gull_leg", [[f[0], f[0], f[0]], [f[1], f[2], f[3]]], tint=0.94)

	def paint(pn, mn, p, n, c):
		if mn == "gull_white":
			if pn == "body":
				# grey back between the wings, cool shade under the belly
				zc = curve(GULL_BODY, p.y)[0]
				back = sm(0.045, 0.085, p.z - zc) * sm(-0.115, -0.065, p.y) * sm(0.165, 0.115, p.y)
				c = c.lerp(Vector((0.72, 0.77, 0.82)) * (c.x / 0.96 + 0.05), back)
			c = c.lerp(Vector((0.74, 0.81, 0.90)) * max(c.x, 0.5), sm(0.0, -0.8, n.z) * 0.45)
		k = 1.0 + noise.noise(p * 23.0) * 0.07
		return c * k

	def data(pn, p):
		s = max(0.0, (abs(p.x) - WING_X[0]) / (WING_X[1] - WING_X[0]))
		if pn.startswith("wing"):
			return {0: 1.0, 1: s, 2: 1.0 if p.x > 0 else -1.0}
		if pn.startswith("leg"):
			return {0: 2.0, 1: 1.0 - p.z / 0.21, 2: 1.0 if p.x > 0 else -1.0}
		return {0: 0.0, 1: sm(-0.135, -0.285, p.y) if pn == "body" else 0.0}

	finish("life_gull", data, paint, gull_fly, gull_stand, ao_dist=0.10, ao_k=0.45)


# ---------------------------------------------------------------- butterfly
# Wings lie flat; the shader turns them about the body. The pale parts take the colour of each butterfly.

def fan(p, root, outline, bands, dome=0.0):
	"""a flat wing: rings of points between the root and the outline, coloured in bands from the root out"""
	root = Vector(root)
	t0 = 0.0
	for end, mat in bands:
		rows = []
		for k in range(3 if end - t0 > 0.3 else 2):
			n = 2 if end - t0 > 0.3 else 1
			t = mix(t0, end, k / n)
			rows.append([root + (Vector(q) - root) * t + Vector((0, 0, dome * math.sin(math.pi * min(1.0, t)) * 0.5)) for q in outline])
		patch(p, mat, rows)
		t0 = end


def smooth_loop(pts, n):
	"""an open smooth line through the points, n steps between each pair"""
	out = []
	for i in range(len(pts) - 1):
		p0 = Vector(pts[max(0, i - 1)]); a = Vector(pts[i]); b = Vector(pts[i + 1]); p3 = Vector(pts[min(len(pts) - 1, i + 2)])
		for k in range(n):
			t = k / n
			out.append(0.5 * ((2 * a) + (b - p0) * t + (2 * p0 - 5 * a + 4 * b - p3) * t * t + (3 * a - p0 - 3 * b + p3) * t * t * t))
	out.append(Vector(pts[-1]))
	return out


def butterfly():
	reset(710)
	part("body")
	loft("body", "eye_dark", [(-0.062, 0.030, 0.006, 0.006), (-0.052, 0.031, 0.012, 0.012), (-0.040, 0.030, 0.010, 0.010), (-0.022, 0.029, 0.014, 0.014),
		(0.004, 0.027, 0.010, 0.010), (0.050, 0.022, 0.007, 0.007), (0.066, 0.020, 0.003, 0.003)], n=7, tint=1.6)
	for side, nm in ((1, "L"), (-1, "R")):
		fore = part("fore_" + nm)
		hind = part("hind_" + nm)
		def q(x, y, z=0.032):
			return (side * x, y, z)
		o1 = smooth_loop([q(0.010, -0.034), q(0.070, -0.082), q(0.128, -0.118), q(0.158, -0.112), q(0.160, -0.072), q(0.142, -0.030), q(0.120, 0.002), q(0.066, 0.012), q(0.010, 0.004)], 2)
		fan("fore_" + nm, q(0.006, -0.014), o1, [(0.28, "fly_root"), (0.76, "fly_wing"), (1.0, "fly_edge")], 0.010)
		o2 = smooth_loop([q(0.010, -0.006, 0.027), q(0.064, 0.002, 0.027), q(0.112, 0.020, 0.027), q(0.126, 0.058, 0.027), q(0.104, 0.098, 0.027), q(0.066, 0.112, 0.027), q(0.034, 0.090, 0.027), q(0.008, 0.030, 0.027)], 2)
		fan("hind_" + nm, q(0.006, 0.008, 0.027), o2, [(0.30, "fly_root"), (0.80, "fly_wing"), (1.0, "fly_edge")], 0.008)
		ball("fore_" + nm, "fly_dot", 0.0105, q(0.131, -0.094, 0.034), scale=(1, 1, 0.3), seg=7, rings=4)

	def data(pn, p):
		side = 1.0 if p.x > 0 else -1.0
		if pn.startswith("fore"):
			return {0: 1.0, 1: side}
		if pn.startswith("hind"):
			return {0: 2.0, 1: side}
		return {0: 0.0, 1: 0.0}
	finish("life_butterfly", data, ao=False)


# ---------------------------------------------------------------- dragonfly

def dragonfly():
	reset(711)
	part("body")
	loft("body", "dart_body", [(-0.085, 0.040, 0.012, 0.010), (-0.072, 0.042, 0.026, 0.020), (-0.056, 0.041, 0.018, 0.018), (-0.036, 0.042, 0.027, 0.027),
		(0.000, 0.042, 0.026, 0.027), (0.030, 0.040, 0.013, 0.013), (0.055, 0.038, 0.012, 0.012)], n=8)
	for k in range(6):
		y = 0.055 + k * 0.034
		loft("body", "dart_body" if k % 2 else "dart_band", [(y, 0.038 - k * 0.001, 0.0125 - k * 0.0008, 0.0125 - k * 0.0008), (y + 0.034, 0.037 - k * 0.001, 0.0118 - k * 0.0008, 0.0118 - k * 0.0008)], n=7)
	for sx in (-1, 1):
		ball("body", "eye_dark", 0.016, (sx * 0.021, -0.078, 0.047), seg=7, rings=5, tint=1.4)
	for side, nm in ((1, "L"), (-1, "R")):
		for k, wn in enumerate(("fore_", "hind_")):
			part(wn + nm)
			def q(x, y, z=0.062):
				return (side * x, y, z - 0.004 * k)
			y0 = -0.030 + 0.034 * k
			w = 0.042 + 0.010 * k
			lean = -0.028 if k == 0 else 0.030
			o = smooth_loop([q(0.008, y0 - 0.008), q(0.070, y0 + lean * 0.4 - w * 0.42), q(0.140, y0 + lean * 0.8 - w * 0.50), q(0.188, y0 + lean - w * 0.35),
				q(0.196, y0 + lean + w * 0.10), q(0.170, y0 + lean * 0.9 + w * 0.55), q(0.100, y0 + lean * 0.5 + w * 0.62), q(0.040, y0 + lean * 0.2 + w * 0.36), q(0.008, y0 + 0.008)], 2)
			fan(wn + nm, q(0.006, y0), o, [(0.86, "dart_wing"), (1.0, "dart_rib")], 0.006)

	def data(pn, p):
		side = 1.0 if p.x > 0 else -1.0
		if pn.startswith("fore"):
			return {0: 1.0, 1: side}
		if pn.startswith("hind"):
			return {0: 2.0, 1: side}
		return {0: 0.0, 1: 0.0}
	finish("life_dragonfly", data, ao=False)


# ---------------------------------------------------------------- fish
# The small one is only ever seen as a dark darting shape under water, so its tail fins are spread to
# read from every side. The big one jumps clear of the water.

def fish_small():
	reset(712)
	part("body")
	loft("body", "fish_side", [(-0.130, 0.036, 0.008, 0.008), (-0.112, 0.036, 0.020, 0.024), (-0.070, 0.037, 0.029, 0.037), (-0.020, 0.037, 0.029, 0.038),
		(0.040, 0.037, 0.019, 0.026), (0.085, 0.037, 0.010, 0.014), (0.105, 0.037, 0.006, 0.012)], n=8)
	for a in (38, -38):
		c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
		def q(h, y):
			return (s * h, y, 0.037 + c * h)
		patch("body", "fish_fin", [[q(-0.008, 0.095), q(0.0, 0.092), q(0.008, 0.095)], [q(-0.045, 0.150), q(0.0, 0.128), q(0.045, 0.150)]], smooth=False)
	patch("body", "fish_fin", [[(0, -0.030, 0.070), (0, 0.000, 0.071), (0, 0.030, 0.060)], [(0, 0.000, 0.088), (0, 0.022, 0.086), (0, 0.045, 0.072)]], smooth=False)
	for sx in (-1, 1):
		patch("body", "fish_fin", [[(sx * 0.024, -0.062, 0.030), (sx * 0.026, -0.040, 0.030)], [(sx * 0.060, -0.030, 0.022), (sx * 0.052, -0.012, 0.022)]], smooth=False)

	def data(pn, p):
		return {0: sm(-0.10, 0.15, p.y), 1: p.y}
	finish("life_fish", data, ao=False)


def fish_big():
	reset(713)
	part("body")
	B = [(-0.300, 0.105, 0.016, 0.014), (-0.285, 0.105, 0.032, 0.036), (-0.230, 0.106, 0.052, 0.068), (-0.130, 0.108, 0.064, 0.090), (-0.020, 0.108, 0.060, 0.088),
		(0.090, 0.108, 0.043, 0.062), (0.180, 0.108, 0.023, 0.034), (0.230, 0.108, 0.013, 0.028)]
	loft("body", "fish_side", B, n=12, steps=12)
	for sx in (-1, 1):
		ball("body", "crab_eye", 0.017, (sx * 0.044, -0.236, 0.118), scale=(0.5, 1, 1), seg=8, rings=6)
		ball("body", "eye_dark", 0.011, (sx * 0.051, -0.239, 0.118), scale=(0.5, 1, 1), seg=8, rings=5)
		patch("body", "fish_gold", [[(sx * 0.055, -0.150, 0.075), (sx * 0.058, -0.110, 0.070)], [(sx * 0.120, -0.085, 0.045), (sx * 0.100, -0.045, 0.045)]], smooth=False)
	patch("body", "fish_gold", [[(0, -0.120, 0.190), (0, -0.040, 0.196), (0, 0.040, 0.178)], [(0, -0.070, 0.250), (0, -0.005, 0.238), (0, 0.075, 0.198)]], smooth=False)
	patch("body", "fish_gold", [[(0, 0.040, 0.040), (0, 0.100, 0.055)], [(0, 0.085, 0.000), (0, 0.130, 0.030)]], smooth=False)
	patch("body", "fish_gold", [[(0, 0.215, 0.080), (0, 0.222, 0.108), (0, 0.215, 0.136)], [(0, 0.285, 0.020), (0, 0.262, 0.108), (0, 0.285, 0.196)], [(0, 0.340, -0.010), (0, 0.275, 0.108), (0, 0.340, 0.226)]], smooth=False)

	def paint(pn, mn, p, n, c):
		if mn == "fish_side":
			zc = curve(B, p.y)[0]
			h = curve(B, p.y)[2]
			t = (p.z - zc) / max(h, 0.01)
			# dark navy back, a golden line along the side, bright silver below: it has to stand out from the sea
			c = Vector((0.93, 0.96, 0.97)).lerp(Vector((0.10, 0.17, 0.29)), sm(0.34, 0.60, t))
			c = c.lerp(Vector((0.98, 0.74, 0.28)), sm(0.18, 0.28, t) * sm(0.46, 0.36, t) * 0.9)
			c = c * (0.95 + 0.07 * math.sin(p.y * 95.0) * sm(-0.2, -0.1, p.y))
		return c

	def data(pn, p):
		return {0: sm(-0.22, 0.32, p.y), 1: p.y}
	finish("life_leaper", data, paint, ao_dist=0.08, ao_k=0.3)


# ---------------------------------------------------------------- shore crab

def crab():
	reset(714)
	part("body")
	zc = 0.082
	ball("body", "crab_shell", 0.1, (0, 0, zc), scale=(1.22, 0.88, 0.62), seg=16, rings=10)
	ball("body", "crab_cream", 0.1, (0, -0.004, zc - 0.014), scale=(1.13, 0.84, 0.52), seg=14, rings=8)
	for x, y, r in ((0.0, 0.030, 0.021), (-0.052, 0.006, 0.017), (0.054, 0.012, 0.016), (-0.026, -0.036, 0.013), (0.030, -0.034, 0.014), (0.078, -0.022, 0.011), (-0.080, -0.018, 0.012)):
		z = zc + 0.062 * math.sqrt(max(0.0, 1 - (x / 0.122) ** 2 - (y / 0.088) ** 2))
		n = Vector((x / 0.0149, y / 0.0077, (z - zc) / 0.0038)).normalized()
		q = n.to_track_quat('Z', 'Y').to_euler()
		ball("body", "crab_cream", r, (x, y, z - 0.001), scale=(1, 1, 0.22), seg=9, rings=5, rot=(math.degrees(q.x), math.degrees(q.y), math.degrees(q.z)))
	for sx in (-1, 1):
		e = "eye_" + ("L" if sx > 0 else "R")
		part(e)
		tube(e, "crab_leg", [(sx * 0.034, -0.066, 0.100), (sx * 0.040, -0.082, 0.150)], [0.011, 0.009], n=6)
		ball(e, "crab_eye", 0.0255, (sx * 0.041, -0.084, 0.168), seg=10, rings=7)
		ball(e, "eye_dark", 0.0150, (sx * 0.042, -0.1015, 0.171), scale=(0.95, 0.6, 1.1), seg=8, rings=6)
		ball(e, "glint", 0.0050, (sx * 0.042 + 0.005, -0.1100, 0.178), seg=6, rings=4)
		c = "claw_" + ("L" if sx > 0 else "R")
		part(c)
		tube(c, "crab_leg", [(sx * 0.088, -0.052, 0.080), (sx * 0.140, -0.088, 0.074), (sx * 0.136, -0.120, 0.088)], [0.018, 0.017, 0.016], n=7)
		ball(c, "crab_cream", 0.040, (sx * 0.122, -0.146, 0.104), scale=(0.98, 1.12, 0.86), seg=12, rings=8)
		# two fingers, a little open
		tube(c, "crab_cream", [(sx * 0.132, -0.166, 0.108), (sx * 0.128, -0.204, 0.124), (sx * 0.106, -0.222, 0.122)], [0.021, 0.016, 0.005], n=7)
		tube(c, "crab_shell", [(sx * 0.106, -0.166, 0.092), (sx * 0.092, -0.198, 0.092), (sx * 0.082, -0.214, 0.100)], [0.015, 0.011, 0.004], n=6)
		for k in range(3):
			l = "leg%d_%s" % (k, "L" if sx > 0 else "R")
			part(l)
			y = -0.018 + k * 0.034
			fy = -0.030 + k * 0.062
			tube(l, "crab_leg", [(sx * 0.092, y, 0.074), (sx * 0.146, mix(y, fy, 0.55), 0.100), (sx * (0.198 - 0.012 * abs(k - 1)), fy, 0.004)], [0.0145, 0.0135, 0.005], n=6)

	def data(pn, p):
		side = 1.0 if p.x > 0 else -1.0
		if pn.startswith("leg"):
			k = int(pn[3])
			return {0: 1.0, 1: sm(0.092, 0.19, abs(p.x)), 2: side, 3: float(k)}
		if pn.startswith("claw"):
			return {0: 2.0, 1: 1.0, 2: side, 3: 0.0}
		if pn.startswith("eye"):
			return {0: 3.0, 1: sm(0.095, 0.15, p.z), 2: side, 3: 0.0}
		return {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0}

	def paint(pn, mn, p, n, c):
		return c * (1.0 + noise.noise(p * 40.0) * 0.08)
	finish("life_crab", data, paint, ao_dist=0.06, ao_k=0.45)


# ---------------------------------------------------------------- far out at sea
# Both are built straight; the shader lays the body along the path it swims, so it rolls through the surface.

def dolphin():
	reset(715)
	part("body")
	B = [(-1.150, -0.030, 0.030, 0.026), (-1.120, -0.028, 0.052, 0.044), (-0.990, -0.015, 0.066, 0.056), (-0.930, 0.010, 0.110, 0.105), (-0.840, 0.035, 0.160, 0.165), (-0.640, 0.040, 0.215, 0.225),
		(-0.300, 0.040, 0.255, 0.265), (0.050, 0.040, 0.240, 0.250), (0.400, 0.040, 0.170, 0.190), (0.700, 0.035, 0.095, 0.120), (0.920, 0.025, 0.048, 0.068), (1.020, 0.020, 0.030, 0.035)]
	loft("body", "dolph_side", B, n=14, steps=22)
	for sx in (-1, 1):
		ball("body", "eye_dark", 0.026, (sx * 0.170, -0.800, 0.030), scale=(0.5, 1.2, 1), seg=8, rings=6)
		patch("body", "dolph_back", [[(sx * 0.205, -0.560, -0.085), (sx * 0.215, -0.470, -0.095), (sx * 0.21, -0.380, -0.090)], [(sx * 0.33, -0.44, -0.200), (sx * 0.33, -0.36, -0.205), (sx * 0.31, -0.29, -0.195)],
			[(sx * 0.42, -0.27, -0.290), (sx * 0.41, -0.22, -0.292), (sx * 0.40, -0.20, -0.290)]])
		patch("body", "dolph_back", [[(0, 0.900, 0.030), (0, 0.980, 0.032), (0, 1.060, 0.026)], [(sx * 0.17, 1.020, 0.030), (sx * 0.17, 1.090, 0.034), (sx * 0.17, 1.150, 0.026)],
			[(sx * 0.36, 1.180, 0.020), (sx * 0.36, 1.210, 0.022), (sx * 0.355, 1.235, 0.020)]])
	fin = [[(0, -0.120, 0.285), (0, 0.030, 0.290), (0, 0.200, 0.262)], [(0, 0.030, 0.410), (0, 0.120, 0.400), (0, 0.215, 0.360)], [(0, 0.170, 0.510), (0, 0.205, 0.500), (0, 0.245, 0.470)]]
	for t in (-0.018, 0.018):
		patch("body", "dolph_back", [[(q[0] + t * (1 - i * 0.4), q[1], q[2]) for q in r] for i, r in enumerate(fin)])

	def paint(pn, mn, p, n, c):
		if mn == "dolph_side":
			z0, rx, rz = curve(B, p.y)
			t = (p.z - z0) / max(rz, 0.02)
			c = Vector((0.55, 0.69, 0.78)).lerp(Vector((0.25, 0.40, 0.52)), sm(0.12, 0.55, t + 0.10 * math.sin(p.y * 4.0)))
			c = c.lerp(Vector((0.96, 0.96, 0.93)), sm(-0.12, -0.50, t))
		return c * (1.0 + noise.noise(p * 6.0) * 0.05)

	def data(pn, p):
		return {0: p.y, 1: sm(0.2, 1.1, p.y)}
	finish("life_dolphin", data, paint, ao_dist=0.25, ao_k=0.3)


def whale():
	reset(716)
	part("body")
	B = [(-4.60, -0.25, 0.30, 0.22), (-4.40, -0.20, 0.62, 0.42), (-3.70, -0.10, 0.98, 0.72), (-2.60, 0.00, 1.18, 1.02), (-1.20, 0.05, 1.26, 1.20), (0.20, 0.10, 1.14, 1.12), (1.60, 0.14, 0.82, 0.86),
		(2.80, 0.16, 0.46, 0.52), (3.80, 0.16, 0.24, 0.30), (4.30, 0.14, 0.14, 0.16)]
	loft("body", "whale_side", B, n=18, steps=30)
	# blow holes on a low ridge
	ball("body", "whale_back", 0.22, (0, -2.95, 0.90), scale=(0.9, 1.6, 0.55), seg=10, rings=7)
	for sx in (-1, 1):
		ball("body", "eye_dark", 0.050, (sx * 0.075, -2.98, 1.005), scale=(0.6, 1.8, 0.4), seg=8, rings=5)
		ball("body", "eye_dark", 0.085, (sx * 1.03, -3.05, -0.10), scale=(0.5, 1.2, 1), seg=8, rings=6)
		patch("body", "whale_back", [[(sx * 1.02, -2.10, -0.45), (sx * 1.08, -1.70, -0.48), (sx * 1.05, -1.30, -0.45)], [(sx * 1.75, -1.55, -0.85), (sx * 1.75, -1.20, -0.88), (sx * 1.70, -0.90, -0.85)],
			[(sx * 2.45, -0.65, -1.15), (sx * 2.42, -0.45, -1.16), (sx * 2.36, -0.32, -1.15)]])
		for t in (-0.05, 0.05):
			patch("body", "whale_back", [[(0, 3.95, 0.15 + t), (0, 4.35, 0.16 + t), (0, 4.62, 0.14 + t)], [(sx * 0.62, 4.28, 0.17 + t), (sx * 0.62, 4.62, 0.19 + t), (sx * 0.62, 4.98, 0.16 + t)],
				[(sx * 1.20, 4.72, 0.15 + t * 0.6), (sx * 1.20, 4.95, 0.16 + t * 0.6), (sx * 1.18, 5.18, 0.14 + t * 0.6)], [(sx * 1.62, 5.16, 0.12), (sx * 1.62, 5.24, 0.12), (sx * 1.60, 5.32, 0.12)]])
	fin = [[(0, 1.00, 1.02), (0, 1.45, 1.00), (0, 1.95, 0.86)], [(0, 1.42, 1.30), (0, 1.68, 1.26), (0, 1.98, 1.10)], [(0, 1.78, 1.46), (0, 1.90, 1.42), (0, 2.06, 1.32)]]
	for t in (-0.07, 0.07):
		patch("body", "whale_back", [[(q[0] + t * (1 - i * 0.4), q[1], q[2]) for q in r] for i, r in enumerate(fin)])
	# barnacles on the snout and the ridge
	for k in range(16):
		y = rnd(-4.3, -2.4)
		a = math.radians(rnd(35, 145))
		z0, rx, rz = curve(B, y)
		ball("body", "crab_cream", rnd(0.045, 0.085), (math.cos(a) * rx, y, z0 + math.sin(a) * rz), scale=(1, 1, 0.6), seg=7, rings=5, tint=0.92)

	def paint(pn, mn, p, n, c):
		if mn == "whale_side":
			z0, rx, rz = curve(B, p.y)
			t = (p.z - z0) / max(rz, 0.05)
			mott = noise.noise(p * 1.4) * 0.5 + noise.noise(p * 4.0) * 0.3
			c = Vector((0.33, 0.47, 0.56)).lerp(Vector((0.15, 0.25, 0.34)), sm(0.0, 0.6, t + mott * 0.35))
			c = c.lerp(Vector((0.90, 0.92, 0.89)), sm(-0.15, -0.5, t + mott * 0.12))
			if t < -0.2 and p.y < -0.5:
				c = c * (0.86 + 0.14 * math.sin(math.atan2(p.x, -(p.z - z0)) * 26.0))
			c = c * (1.0 + mott * 0.22)
		return c

	def data(pn, p):
		return {0: p.y, 1: sm(1.0, 4.6, p.y)}
	finish("life_whale", data, paint, ao_dist=0.6, ao_k=0.35)


# ---------------------------------------------------------------- jellyfish
# Drawn as light, not as a solid: the red of the colour says how bright a point is, the shader adds the rest.

def jellyfish():
	reset(717)
	part("bell")
	N = 24
	prof = [(0.000, 0.165), (0.060, 0.160), (0.115, 0.138), (0.160, 0.100), (0.188, 0.050), (0.196, 0.005)]
	rows = []
	for i, (r, z) in enumerate(prof):
		row = []
		for j in range(N + 1):
			a = 2 * math.pi * j / N
			k = 1.0 + (0.055 * math.cos(a * 8.0) * sm(0.10, 0.196, r))
			row.append((math.cos(a) * r * k, math.sin(a) * r * k, z - (0.012 * math.cos(a * 8.0) if i == len(prof) - 1 else 0.0)))
		rows.append(row)
	patch("bell", "jelly", rows)
	# the frill round the rim
	frill = []
	for (r, z, wav) in ((0.194, 0.006, 0.2), (0.212, -0.030, 1.0)):
		frill.append([(math.cos(2 * math.pi * j / 32) * (r + 0.012 * wav * math.cos(j * math.pi)), math.sin(2 * math.pi * j / 32) * (r + 0.012 * wav * math.cos(j * math.pi)), z) for j in range(33)])
	part("frill")
	patch("frill", "jelly", frill, tint=0.9)
	# the four bright rings inside
	part("heart")
	for k in range(4):
		a = math.radians(45 + 90 * k)
		ball("heart", "jelly", 0.036, (math.cos(a) * 0.052, math.sin(a) * 0.052, 0.092), scale=(1, 1, 0.55), seg=8, rings=5)
	part("arms")
	for k in range(4):
		a = math.radians(90 * k)
		d = Vector((math.cos(a), math.sin(a), 0))
		sd = Vector((-d.y, d.x, 0))
		rows = []
		for i in range(9):
			t = i / 8
			w = 0.034 * (1 - t * 0.75) * (1.0 if i % 2 else 0.62)
			c = d * (0.030 + 0.030 * math.sin(t * 5.0)) + Vector((0, 0, 0.075 - 0.40 * t))
			rows.append([c - sd * w, c + d * 0.012, c + sd * w])
		patch("arms", "jelly", rows)
	part("threads")
	for k in range(10):
		a = 2 * math.pi * (k + 0.5) / 10
		d = Vector((math.cos(a), math.sin(a), 0))
		sd = Vector((-d.y, d.x, 0))
		rows = []
		L = 0.40 + 0.14 * math.sin(k * 2.4)
		for i in range(9):
			t = i / 8
			w = mix(0.0085, 0.0045, t)
			c = d * (0.186 - 0.02 * math.sin(t * math.pi)) + Vector((0, 0, 0.002 - L * t))
			rows.append([c - sd * w, c + sd * w])
		patch("threads", "jelly", rows)

	def data(pn, p):
		kind = {"bell": 0.0, "frill": 1.0, "heart": 2.0, "arms": 3.0, "threads": 4.0}[pn]
		along = {"bell": math.hypot(p.x, p.y) / 0.196, "frill": 1.0, "heart": 0.0}.get(pn, max(0.0, (0.075 - p.z) / 0.48))
		return {0: kind, 1: along, 2: math.atan2(p.y, p.x), 3: 0.0}
	finish("life_jellyfish", data, ao=False)


ALL = [("gull", gull), ("butterfly", butterfly), ("dragonfly", dragonfly), ("fish", fish_small), ("leaper", fish_big), ("crab", crab),
	("dolphin", dolphin), ("whale", whale), ("jellyfish", jellyfish)]

if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for name, fn in ALL:
		if "all" in which or name in which:
			fn()
