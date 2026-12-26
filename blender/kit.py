import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
from contextlib import contextmanager

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "glb")
os.makedirs(OUT, exist_ok=True)

# name: base colour, roughness, metallic, emission colour, emission strength, moss amount
PAL = {
	"stone":     ((0.55, 0.49, 0.43), 0.92, 0.0, None, 0, 0.55),
	"stone_pale": ((0.76, 0.68, 0.57), 0.92, 0.0, None, 0, 0.35),
	"stone_dark": ((0.41, 0.39, 0.385), 0.92, 0.0, None, 0, 0.6),
	"cobble":     ((0.56, 0.52, 0.47), 0.9, 0.0, None, 0, 0.25),
	"mortar":     ((0.16, 0.15, 0.14), 1.0, 0.0, None, 0, 0.3),
	"rock":       ((0.42, 0.42, 0.43), 0.95, 0.0, None, 0, 0.7),
	"brass":     ((0.90, 0.63, 0.27), 0.36, 0.45, None, 0, 0.0),
	"brass_old": ((0.68, 0.47, 0.22), 0.48, 0.40, None, 0, 0.0),
	"bronze":    ((0.44, 0.30, 0.18), 0.44, 0.40, None, 0, 0.0),
	"verdigris": ((0.31, 0.55, 0.50), 0.60, 0.15, None, 0, 0.0),
	"iron":      ((0.25, 0.26, 0.28), 0.50, 0.40, None, 0, 0.0),
	"steel":     ((0.68, 0.70, 0.72), 0.32, 0.50, None, 0, 0.0),
	"teal":      ((0.20, 0.47, 0.46), 0.70, 0.0, None, 0, 0.0),
	"teal_cloth": ((0.13, 0.42, 0.42), 0.90, 0.0, None, 0, 0.0),
	"cream":      ((0.86, 0.80, 0.66), 0.9, 0.0, None, 0, 0.0),
	"white":      ((0.92, 0.92, 0.90), 0.8, 0.0, None, 0, 0.0),
	"wood":      ((0.52, 0.335, 0.185), 0.85, 0.0, None, 0, 0.15),
	"wood_dark": ((0.35, 0.215, 0.125), 0.90, 0.0, None, 0, 0.1),
	"wood_pale": ((0.66, 0.50, 0.33), 0.90, 0.0, None, 0, 0.1),
	"slate":     ((0.33, 0.35, 0.37), 0.80, 0.0, None, 0, 0.35),
	"roof_red":  ((0.58, 0.26, 0.20), 0.75, 0.0, None, 0, 0.2),
	"rope":       ((0.74, 0.58, 0.35), 1.0, 0.0, None, 0, 0.0),
	"kelp":       ((0.40, 0.48, 0.12), 0.8, 0.0, None, 0, 0.0),
	"barnacle":   ((0.70, 0.63, 0.51), 0.9, 0.0, None, 0, 0.0),
	"coral":      ((0.86, 0.42, 0.30), 0.8, 0.0, None, 0, 0.0),
	"glass":      ((0.95, 0.50, 0.12), 0.15, 0.0, (1.0, 0.43, 0.075), 1.35, 0.0),
	"window":     ((0.95, 0.52, 0.16), 0.50, 0.0, (1.0, 0.41, 0.075), 1.2, 0.0),
	"flame":      ((1.00, 0.80, 0.42), 0.50, 0.0, (1.0, 0.66, 0.26), 2.6, 0.0),
	"gold_line":  ((1.00, 0.80, 0.40), 0.4, 0.6, (1.0, 0.7, 0.3), 0.8, 0.0),
	# creatures
	"shell_rust": ((0.55, 0.235, 0.115), 0.6, 0.0, None, 0, 0.0),
	"shell_tip":  ((0.76, 0.59, 0.38), 0.5, 0.0, None, 0, 0.0),
	"shell_teal": ((0.205, 0.415, 0.385), 0.6, 0.05, None, 0, 0.0),
	"driftwood":  ((0.55, 0.42, 0.28), 0.9, 0.0, None, 0, 0.0),
	"flesh_red":  ((0.40, 0.15, 0.10), 0.6, 0.0, None, 0, 0.0),
	"eye":        ((0.70, 0.90, 0.55), 0.1, 0.0, (0.5, 0.25, 0.9), 2.5, 0.0),
	"eye_dark":   ((0.04, 0.04, 0.05), 0.15, 0.0, None, 0, 0.0),
	"urchin":     ((0.20, 0.40, 0.40), 0.6, 0.2, None, 0, 0.0),
	"spike":      ((0.74, 0.58, 0.38), 0.5, 0.0, None, 0, 0.0),
	"scarf_teal": ((0.155, 0.340, 0.325), 0.92, 0.0, None, 0, 0.0),
	"lh_cream":   ((0.66, 0.590, 0.490), 0.90, 0.0, None, 0, 0.16),
	"lh_warm":    ((0.62, 0.520, 0.430), 0.90, 0.0, None, 0, 0.16),
	"lh_grey":    ((0.53, 0.505, 0.470), 0.90, 0.0, None, 0, 0.22),
	"lh_base":    ((0.42, 0.395, 0.375), 0.92, 0.0, None, 0, 0.55),
	"lamp_glass": ((1.0, 0.62, 0.22), 0.12, 0.0, (1.0, 0.50, 0.13), 2.5, 0.0),
	"slate_blue": ((0.205, 0.225, 0.260), 0.80, 0.0, None, 0, 0.30),
	"shingle":    ((0.395, 0.345, 0.270), 0.92, 0.0, None, 0, 0.55),
	"sail_amber": ((0.76, 0.470, 0.140), 0.90, 0.0, None, 0, 0.0),
	"canvas_teal": ((0.120, 0.300, 0.285), 0.92, 0.0, None, 0, 0.0),
	"petal_red":  ((0.75, 0.16, 0.10), 0.8, 0.0, None, 0, 0.0),
	"leaf_green": ((0.20, 0.33, 0.08), 0.8, 0.0, None, 0, 0.0),
	"coal":       ((0.07, 0.055, 0.05), 0.9, 0.0, None, 0, 0.0),
	"still":      ((0.05, 0.40, 0.40), 0.10, 0.0, None, 0, 0.0),
	"coat_navy":  ((0.110, 0.175, 0.265), 0.88, 0.0, None, 0, 0.0),
	"cloth_trim": ((0.60, 0.42, 0.17), 0.85, 0.0, None, 0, 0.0),
	"knit_cream": ((0.80, 0.70, 0.54), 0.95, 0.0, None, 0, 0.0),
	"cap_cloth":  ((0.125, 0.145, 0.185), 0.90, 0.0, None, 0, 0.0),
	"lining":     ((0.27, 0.185, 0.125), 0.90, 0.0, None, 0, 0.0),
	"yellow_pale": ((0.80, 0.60, 0.26), 0.85, 0.0, None, 0, 0.0),
	"hair_light": ((0.335, 0.165, 0.080), 0.80, 0.0, None, 0, 0.0),
	"iris":       ((0.30, 0.15, 0.06), 0.2, 0.0, None, 0, 0.0),
	"mouth":      ((0.35, 0.09, 0.07), 0.6, 0.0, None, 0, 0.0),
	"wood_teal":  ((0.215, 0.390, 0.350), 0.85, 0.0, None, 0, 0.0),
	"wood_orange": ((0.560, 0.245, 0.120), 0.85, 0.0, None, 0, 0.0),
	"wood_grey":  ((0.330, 0.285, 0.250), 0.90, 0.0, None, 0, 0.0),
	"shell_purple": ((0.200, 0.105, 0.150), 0.6, 0.0, None, 0, 0.0),
	"spine_purple": ((0.185, 0.085, 0.150), 0.5, 0.0, None, 0, 0.0),
	"spine_tip":  ((0.720, 0.420, 0.130), 0.4, 0.0, None, 0, 0.0),
	"puff_blue":  ((0.330, 0.560, 0.640), 0.18, 0.0, (0.16, 0.36, 0.42), 0.35, 0.0),
	"puff_pale":  ((0.640, 0.780, 0.700), 0.20, 0.0, (0.40, 0.48, 0.34), 0.30, 0.0),
	"eel_glow":   ((0.300, 0.760, 0.600), 0.15, 0.0, (0.16, 0.75, 0.52), 0.9, 0.0),
	"kelp_gold":  ((0.520, 0.470, 0.110), 0.6, 0.0, None, 0, 0.0),
	"feather_dark": ((0.090, 0.095, 0.125), 0.8, 0.0, None, 0, 0.0),
	"seal_spot":  ((0.20, 0.19, 0.205), 0.55, 0.0, None, 0, 0.0),
	"timber":     ((0.47, 0.285, 0.160), 0.85, 0.0, None, 0, 0.10),
	"timber_dark": ((0.33, 0.200, 0.120), 0.88, 0.0, None, 0, 0.10),
	"plank_teal": ((0.150, 0.330, 0.315), 0.80, 0.0, None, 0, 0.10),
	"bell_green": ((0.300, 0.400, 0.290), 0.42, 0.35, None, 0, 0.0),
	"roof_tile":  ((0.46, 0.170, 0.125), 0.75, 0.0, None, 0, 0.15),
	"lens_hot":   ((1.0, 0.72, 0.30), 0.10, 0.0, (1.0, 0.56, 0.16), 3.4, 0.0),
	"horn":       ((0.46, 0.30, 0.18), 0.6, 0.0, None, 0, 0.0),
	"barnacle_in": ((0.20, 0.15, 0.12), 1.0, 0.0, None, 0, 0.0),
	"coral_pink": ((0.78, 0.36, 0.46), 0.8, 0.0, None, 0, 0.0),
	"shell_dark": ((0.30, 0.16, 0.10), 0.7, 0.0, None, 0, 0.0),
	"brass_dull": ((0.66, 0.47, 0.20), 0.50, 0.30, None, 0, 0.0),
	"bell_in":    ((0.56, 0.34, 0.12), 0.45, 0.35, None, 0, 0.0),
	"float_red":  ((0.80, 0.30, 0.14), 0.6, 0.0, None, 0, 0.0),
	"fire_eye":   ((1.0, 0.45, 0.06), 0.1, 0.0, (1.0, 0.30, 0.03), 2.6, 0.0),
	"silver":     ((0.72, 0.78, 0.80), 0.35, 0.4, None, 0, 0.0),
	"wing":       ((0.90, 0.85, 0.72), 0.9, 0.0, None, 0, 0.0),
	"wing_mark":  ((0.40, 0.66, 0.66), 0.9, 0.0, None, 0, 0.0),
	"ghost":      ((0.66, 0.86, 0.88), 0.4, 0.0, (0.35, 0.62, 0.72), 0.45, 0.0),
	# people and animals
	"skin":       ((0.93, 0.72, 0.58), 0.7, 0.0, None, 0, 0.0),
	"beard":      ((0.90, 0.88, 0.84), 0.95, 0.0, None, 0, 0.0),
	"navy":       ((0.15, 0.20, 0.30), 0.85, 0.0, None, 0, 0.0),
	"leather":    ((0.38, 0.22, 0.12), 0.7, 0.0, None, 0, 0.0),
	"boot":       ((0.32, 0.20, 0.12), 0.7, 0.0, None, 0, 0.0),
	"yellow":     ((0.80, 0.49, 0.085), 0.75, 0.0, None, 0, 0.0),
	"hair":       ((0.245, 0.120, 0.062), 0.9, 0.0, None, 0, 0.0),
	"grey_cloth": ((0.30, 0.30, 0.32), 0.9, 0.0, None, 0, 0.0),
	"sock":       ((0.88, 0.84, 0.76), 0.95, 0.0, None, 0, 0.0),
	"seal":       ((0.50, 0.46, 0.43), 0.55, 0.0, None, 0, 0.0),
	"seal_belly": ((0.70, 0.64, 0.58), 0.6, 0.0, None, 0, 0.0),
	"lens":       ((0.55, 0.75, 0.75), 0.1, 0.3, None, 0, 0.0),
	"knit_red":   ((0.50, 0.185, 0.120), 0.95, 0.0, None, 0, 0.0),
	"black":      ((0.06, 0.06, 0.07), 0.6, 0.0, None, 0, 0.0),
	"orange":     ((0.95, 0.52, 0.18), 0.6, 0.0, None, 0, 0.0),
	"feather":    ((0.78, 0.70, 0.56), 0.9, 0.0, None, 0, 0.0),
	"puffer":     ((0.62, 0.86, 0.82), 0.3, 0.0, (0.9, 0.7, 0.3), 0.6, 0.0),
	"eel":        ((0.20, 0.50, 0.42), 0.4, 0.0, (0.2, 0.8, 0.6), 0.4, 0.0),
	# ground
	"grass":      ((0.33, 0.42, 0.18), 1.0, 0.0, None, 0, 0.0),
	"mud":        ((0.50, 0.42, 0.32), 0.85, 0.0, None, 0, 0.0),
	"sand":       ((0.76, 0.68, 0.52), 0.95, 0.0, None, 0, 0.0),
}

R = random.Random(7)
_parts = {}
_order = []
_markers = []
_used = {}


def reset(seed=7):
	global R, _parts, _order
	R = random.Random(seed)
	_mats.clear()
	_markers.clear()
	_used.clear()
	_parts = {}
	_order = []
	bpy.ops.wm.read_factory_settings(use_empty=True)


def rnd(a, b):
	return R.uniform(a, b)


class Part:
	def __init__(self, name, parent=None, pivot=(0, 0, 0), smooth=False):
		self.name = name
		self.parent = parent
		self.pivot = Vector(pivot)
		self.chunks = []      # (bmesh, material name, tint)
		self.obj = None
		self.smooth = smooth
		_parts[name] = self
		_order.append(name)


def part(name, parent=None, pivot=(0, 0, 0)):
	if name in _parts:
		return _parts[name]
	return Part(name, parent, pivot)


def P(p):
	return _parts[p] if isinstance(p, str) else p


def _mat_from(rot):
	if isinstance(rot, Matrix):
		return rot.to_4x4()
	return Euler([math.radians(a) for a in rot], 'XYZ').to_matrix().to_4x4()


def bevel_edges(bm, edges, width, seg=1):
	"""bevel, remembering the new faces as worn edges (the game shows them paler, or shinier on metal)"""
	el = bm.faces.layers.int.get("edge") or bm.faces.layers.int.new("edge")
	res = bmesh.ops.bevel(bm, geom=edges, offset=width, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
	for f in res["faces"]:
		f[el] = 1


def _put(p, bm, mat, loc, rot, tint, smooth, bevel=0.0, seg=1, scale=None):
	p = P(p)
	if bevel > 0.0:
		bevel_edges(bm, list(bm.edges), bevel, seg)
	M = Matrix.Translation(Vector(loc)) @ _mat_from(rot)
	if scale is not None:
		M = M @ Matrix.Diagonal(Vector(scale).to_4d())
	bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	for f in bm.faces:
		f.smooth = smooth
	if tint is None:
		tint = rnd(0.78, 1.12) if mat.startswith("stone") or mat in ("cobble", "rock") else rnd(0.92, 1.06)
	p.chunks.append((bm, mat, tint))
	return bm


def box(p, mat, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.02, seg=1, tint=None, smooth=False, base=False):
	bm = bmesh.new()
	bmesh.ops.create_cube(bm, size=1.0)
	bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
	if base:
		bmesh.ops.translate(bm, vec=Vector((0, 0, size[2] / 2)), verts=bm.verts)
	return _put(p, bm, mat, loc, rot, tint, smooth, min(bevel, min(size) * 0.45), seg)


def cyl(p, mat, r, h, loc=(0, 0, 0), r2=None, n=16, rot=(0, 0, 0), bevel=0.0, seg=1, tint=None,
		smooth=True, caps=True, scale=None):
	bm = bmesh.new()
	bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=n, radius1=r,
		radius2=r if r2 is None else r2, depth=h)
	bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2)), verts=bm.verts)
	if bevel > 0.0:
		edges = [e for e in bm.edges if len(e.link_faces) == 2 and
			abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.5]
		bevel_edges(bm, edges, bevel, seg)
	bm.normal_update()
	ends = [f for f in bm.faces if caps and len(f.verts) > 4 and abs(f.normal.z) > 0.9]      # flat, whichever way the thing is turned afterwards
	for f in list(ends):
		wide = min(v.co.xy.length for v in f.verts)
		rings = int(wide / 0.11) if wide > 0.25 and PAL[mat][5] > 0 and f.normal.z > 0 else 0      # moss and shade need points to lie on
		for _ in range(rings):
			ends += bmesh.ops.inset_region(bm, faces=[f], thickness=wide / (rings + 1), use_even_offset=True)["faces"]
	_put(p, bm, mat, loc, rot, tint, smooth or n >= 14, 0.0, 1, scale)
	for f in ends:
		f.smooth = False
	return bm


def cone(p, mat, r, h, loc=(0, 0, 0), n=12, rot=(0, 0, 0), tint=None, smooth=True, r2=0.0, scale=None):
	return cyl(p, mat, r, h, loc, r2=r2, n=n, rot=rot, tint=tint, smooth=smooth, scale=scale)


def sphere(p, mat, r, loc=(0, 0, 0), scale=(1, 1, 1), seg=14, rings=9, rot=(0, 0, 0), tint=None, smooth=True, bump=0.0):
	bm = bmesh.new()
	bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
	if bump > 0.0:
		off = Vector((rnd(0, 50), rnd(0, 50), rnd(0, 50)))
		for v in bm.verts:
			v.co += v.co.normalized() * noise.noise(v.co * (2.5 / r) + off) * bump * r
	bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
	return _put(p, bm, mat, loc, rot, tint, smooth)


def torus(p, mat, R_, r, loc=(0, 0, 0), rot=(0, 0, 0), seg=24, segr=8, tint=None, arc=1.0, smooth=True):
	bm = bmesh.new()
	rings = []
	steps = seg if arc >= 1.0 else seg + 1
	for i in range(steps):
		a = 2 * math.pi * arc * i / seg
		c = Vector((math.cos(a) * R_, math.sin(a) * R_, 0))
		ring = []
		for j in range(segr):
			b = 2 * math.pi * j / segr
			d = Vector((math.cos(a), math.sin(a), 0)) * math.cos(b) * r + Vector((0, 0, math.sin(b) * r))
			ring.append(bm.verts.new(c + d))
		rings.append(ring)
	for i in range(len(rings) if arc >= 1.0 else len(rings) - 1):
		A = rings[i]
		B = rings[(i + 1) % len(rings)]
		for j in range(segr):
			bm.faces.new((A[j], B[j], B[(j + 1) % segr], A[(j + 1) % segr]))
	return _put(p, bm, mat, loc, rot, tint, smooth)


def tube(p, mat, pts, r, n=6, tint=None, smooth=True, caps=True):
	"""sweep a circle along points; r is a float or a list per point"""
	pts = [Vector(q) for q in pts]
	rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
	bm = bmesh.new()
	rings = []
	up = Vector((0, 0, 1))
	for i, q in enumerate(pts):
		if i == 0:
			t = pts[1] - pts[0]
		elif i == len(pts) - 1:
			t = pts[-1] - pts[-2]
		else:
			t = pts[i + 1] - pts[i - 1]
		t.normalize()
		if i == 0:
			ref = up if abs(t.dot(up)) < 0.95 else Vector((1, 0, 0))
			a = t.cross(ref).normalized()
		else:
			# carry the ring along without twisting it
			a = (a - t * a.dot(t)).normalized()
		b = t.cross(a).normalized()
		ring = []
		for j in range(n):
			ang = 2 * math.pi * j / n
			ring.append(bm.verts.new(q + (a * math.cos(ang) + b * math.sin(ang)) * rs[i]))
		rings.append(ring)
	for i in range(len(rings) - 1):
		A, B = rings[i], rings[i + 1]
		for j in range(n):
			bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
	if caps:
		bm.faces.new(list(reversed(rings[0])))
		bm.faces.new(rings[-1])
	return _put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, smooth)


@contextmanager
def aside(n):
	"""work on one thing with random numbers of its own. Whatever is made afterwards finds the stream as if exactly n numbers had been taken from it,
	so that a better barnacle does not move every stone on the island"""
	seed = R.random() if n else 0.5
	for _ in range(n - 1):
		R.random()
	was = R.getstate()
	R.seed(seed)
	yield
	R.setstate(was)


def rope(p, pts, r=0.035, mat="rope", n=6, twist=True):
	"""a rope: three strands laid round each other (twist=False: a plain line)"""
	import skin
	with aside(1):
		pts = [Vector(q) for q in pts]
		fine = []
		for i in range(len(pts) - 1):
			seg = max(2, int((pts[i + 1] - pts[i]).length / (r * 1.45)))
			fine += [pts[i].lerp(pts[i + 1], k / seg) for k in range(seg)]
		fine.append(pts[-1])
		if not twist:
			return tube(p, mat, fine, r, n=n, tint=rnd(0.92, 1.06))
		m, n = len(fine) - 1, 9 if r > 0.032 else 6
		col, k0 = PAL[mat][0], rnd(0.92, 1.06)
		rows, cs, s_, run = [], [], None, 0.0
		for i, q in enumerate(fine):
			f = (fine[min(m, i + 1)] - fine[max(0, i - 1)]).normalized()
			if s_ is None:
				s_ = f.cross(Vector((0, 0, 1)) if abs(f.z) < 0.9 else Vector((0, 1, 0)))
			s_ = (s_ - f * s_.dot(f)).normalized()
			u_ = f.cross(s_).normalized()                 # this way round its faces look outwards of their own accord
			run += (q - fine[i - 1]).length if i else 0.0
			row, dy = [], []
			for j in range(n):
				a = j * math.tau / n
				k = abs(math.cos(1.5 * a - run / (r * 5.4) * math.tau * 0.5))
				row.append(q + (s_ * math.cos(a) + u_ * math.sin(a)) * r * (0.80 + 0.32 * k))
				dy.append(tuple(x * k0 * (0.56 + 0.52 * k) for x in col))
			rows.append(row)
			cs.append(dy)
		return skin.lay(p, mat, rows, cs, wrap=True, caps=True)


def sag(a, b, drop, n=8):
	a, b = Vector(a), Vector(b)
	return [a.lerp(b, i / n) - Vector((0, 0, drop * math.sin(math.pi * i / n))) for i in range(n + 1)]


def poly_prism(p, mat, pts2d, h, loc=(0, 0, 0), rot=(0, 0, 0), tint=None, bevel=0.0, smooth=False):
	bm = bmesh.new()
	bot = [bm.verts.new((x, y, 0)) for x, y in pts2d]
	top = [bm.verts.new((x, y, h)) for x, y in pts2d]
	bm.faces.new(list(reversed(bot)))
	bm.faces.new(top)
	n = len(pts2d)
	for i in range(n):
		bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	if bevel > 0:
		bevel_edges(bm, list(bm.edges), bevel)
	return _put(p, bm, mat, loc, rot, tint, smooth)


def sheet(p, mat, pts, loc=(0, 0, 0), rot=(0, 0, 0), thick=0.02, tint=None, smooth=False):
	"""flat shape in the XZ plane (x, z points) with a little thickness along Y"""
	bm = bmesh.new()
	f = [bm.verts.new((x, -thick / 2, z)) for x, z in pts]
	b = [bm.verts.new((x, thick / 2, z)) for x, z in pts]
	bm.faces.new(f)
	bm.faces.new(list(reversed(b)))
	n = len(pts)
	for i in range(n):
		bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	return _put(p, bm, mat, loc, rot, tint, smooth)


def lathe(p, mat, prof, loc=(0, 0, 0), n=20, rot=(0, 0, 0), tint=None, smooth=True, scale=None):
	"""revolve (r, z) profile points round Z. smooth=False: turned work, round with a crisp edge wherever the profile bends (or, with fewer than 10 sides, plain flat sides)"""
	bm = bmesh.new()
	turned = not smooth and n >= 10
	if turned:
		n = max(n, 18)
	rings = []
	if PAL[mat][5] > 0:
		full = [prof[0]]
		for (a, za), (b, zb) in zip(prof, prof[1:]):
			m = max(1, int(abs(b - a) / 0.12)) if abs(b - a) > 0.24 and abs(zb - za) < 0.3 * abs(b - a) else 1
			full += [(a + (b - a) * k / m, za + (zb - za) * k / m) for k in range(1, m + 1)]
		prof = full
	for r_, z in prof:
		ring = []
		for j in range(n):
			a = 2 * math.pi * j / n
			ring.append(bm.verts.new((math.cos(a) * r_, math.sin(a) * r_, z)))
		rings.append(ring)
	for i in range(len(rings) - 1):
		A, B = rings[i], rings[i + 1]
		for j in range(n):
			try:
				bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
			except ValueError:
				pass
	bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	if turned:
		bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.45])
	return _put(p, bm, mat, loc, rot, tint, smooth or turned, scale=scale)


# ---------------------------------------------------------------- masonry

def stone_ring(p, r0, z0, z1, mat="stone", r1=None, row=0.32, blen=0.55, depth=0.22, gaps=(), jitter=0.03,
		mortar=True, bevel=0.04, cx=0.0, cy=0.0, top_cap=False):
	"""a round wall of fitted, chunky stone blocks (the look of the lighthouse art)"""
	r1 = r0 if r1 is None else r1
	h = z1 - z0
	rows = max(1, round(h / row))
	rh = h / rows
	for i in range(rows):
		za = z0 + i * rh
		rr = r0 + (r1 - r0) * ((i + 0.5) / rows)
		circ = 2 * math.pi * rr
		nb = max(5, round(circ / blen))
		off = (i % 2) * 0.5 + rnd(-0.1, 0.1)
		for k in range(nb):
			a0 = (k + off) / nb * 2 * math.pi
			a1 = (k + 1 + off) / nb * 2 * math.pi
			am = (a0 + a1) / 2
			skip = False
			for g in gaps:
				ga, gz0, gz1, gw = g
				da = math.atan2(math.sin(am - ga), math.cos(am - ga))
				if abs(da) * rr < gw / 2 and za + rh > gz0 and za < gz1:
					skip = True
			if skip:
				continue
			w = (a1 - a0) * rr * rnd(0.9, 0.98)
			d = depth * rnd(0.9, 1.15)
			hh = rh * rnd(0.86, 0.96)
			out = rnd(-jitter, jitter)
			pos = (cx + math.cos(am) * (rr + out - d / 2 + depth / 2), cy + math.sin(am) * (rr + out - d / 2 + depth / 2), za + rh / 2)
			box(p, mat, (d, w, hh), pos, (rnd(-2, 2), rnd(-2, 2), math.degrees(am) + rnd(-2, 2)), bevel=bevel, seg=2)
	if mortar:
		cyl(p, "mortar", min(r0, r1) - depth * 0.5, h * 0.999, (cx, cy, z0), r2=None, n=24, smooth=True, caps=top_cap)


def stone_wall(p, a, b, z0, z1, mat="stone", row=0.3, blen=0.5, depth=0.3, bevel=0.035, mortar=True, cap=None):
	a, b = Vector(a), Vector(b)
	d = b - a
	L = d.length
	ang = math.degrees(math.atan2(d.y, d.x))
	h = z1 - z0
	rows = max(1, round(h / row))
	rh = h / rows
	for i in range(rows):
		off = (i % 2) * 0.5
		nb = max(1, round(L / blen))
		x = -off * L / nb
		while x < L - 0.01:
			w = L / nb * rnd(0.75, 1.25)
			xa = max(0.0, x)
			xb = min(L, x + w)
			if xb - xa > 0.08:
				m = (xa + xb) / 2
				c = a + d.normalized() * m
				box(p, mat, ((xb - xa) * 0.95, depth * rnd(0.9, 1.1), rh * 0.92), (c.x, c.y, z0 + i * rh + rh / 2),
					(rnd(-2, 2), rnd(-2, 2), ang + rnd(-1.5, 1.5)), bevel=bevel, seg=2)
			x += w
	if mortar:
		c = (a + b) / 2
		box(p, "mortar", (L * 0.98, depth * 0.6, h * 0.98), (c.x, c.y, z0 + h / 2), (0, 0, ang), bevel=0)
	if cap:
		c = (a + b) / 2
		box(p, cap, (L + 0.06, depth + 0.1, 0.12), (c.x, c.y, z1 + 0.06), (0, 0, ang), bevel=0.03)


def stone_base(p, w, d, h, mat="stone", loc=(0, 0, 0), row=0.28, blen=0.45, cap_mat=None, taper=0.0):
	"""a rectangular plinth of fitted blocks"""
	x, y, z = loc
	rows = max(1, round(h / row))
	rh = h / rows
	for i in range(rows):
		k = 1.0 - taper * (i / rows)
		ww, dd = w * k, d * k
		za = z + i * rh
		c = [(x - ww / 2, y - dd / 2), (x + ww / 2, y - dd / 2), (x + ww / 2, y + dd / 2), (x - ww / 2, y + dd / 2)]
		for s in range(4):
			a = Vector(c[s] + (0,))
			b = Vector(c[(s + 1) % 4] + (0,))
			dv = b - a
			L = dv.length
			nb = max(1, round(L / blen))
			off = ((i + s) % 2) * 0.5
			ang = math.degrees(math.atan2(dv.y, dv.x))
			nrm = Vector((dv.y, -dv.x, 0)).normalized()
			for j in range(nb):
				t0 = max(0.0, (j - off) / nb)
				t1 = min(1.0, (j + 1 - off) / nb)
				if t1 - t0 < 0.05:
					continue
				m = a + dv * ((t0 + t1) / 2) - nrm * 0.11
				box(p, mat, (L * (t1 - t0) * 0.96, 0.24 * rnd(0.9, 1.1), rh * 0.92), (m.x, m.y, za + rh / 2),
					(rnd(-2, 2), rnd(-2, 2), ang + rnd(-2, 2)), bevel=0.045, seg=2)
		box(p, "mortar", (ww - 0.16, dd - 0.16, rh), (x, y, za + rh / 2), bevel=0)
	if cap_mat:
		box(p, cap_mat, (w * (1 - taper) + 0.06, d * (1 - taper) + 0.06, 0.1), (x, y, z + h + 0.05), bevel=0.03)


def flagstones(p, r, z, mat="cobble", tile=0.42, loc=(0, 0), thick=0.08, sx=1.0, sy=1.0):
	"""round paved floor of irregular flat stones"""
	cx, cy = loc
	n = int(r / tile) + 1
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			x = (i + (j % 2) * 0.5) * tile + rnd(-0.04, 0.04)
			y = j * tile * 0.9 + rnd(-0.04, 0.04)
			if (x / sx) ** 2 + (y / sy) ** 2 > (r - tile * 0.35) ** 2:
				continue
			box(p, mat, (tile * rnd(0.82, 0.95), tile * 0.9 * rnd(0.82, 0.95), thick), (cx + x, cy + y, z - thick / 2 + rnd(-0.01, 0.01)),
				(rnd(-1.5, 1.5), rnd(-1.5, 1.5), rnd(-8, 8)), bevel=0.025)
	cyl(p, "mortar", r, thick * 0.8, (cx, cy, z - thick), n=32, smooth=False, scale=(sx, sy, 1))


def lantern(p, loc, s=1.0, hang=False, rot=0.0):
	"""a little brass ship's lantern with a lit glass and flame (art: hanging lanterns everywhere)"""
	x, y, z = loc
	cyl(p, "brass", 0.11 * s, 0.04 * s, (x, y, z), n=8, smooth=False)
	cyl(p, "glass", 0.085 * s, 0.17 * s, (x, y, z + 0.04 * s), n=8, smooth=False)
	for k in range(4):
		a = k * math.pi / 2 + math.pi / 4 + math.radians(rot)
		box(p, "brass", (0.018 * s, 0.018 * s, 0.17 * s), (x + math.cos(a) * 0.09 * s, y + math.sin(a) * 0.09 * s, z + 0.125 * s), bevel=0)
	cone(p, "brass", 0.12 * s, 0.08 * s, (x, y, z + 0.21 * s), n=8, smooth=False)
	torus(p, "brass", 0.035 * s, 0.009 * s, (x, y, z + 0.32 * s), rot=(90, 0, rot), seg=10, segr=4)


def banner(p, loc, w=0.32, h=0.42, mat="teal_cloth", rot=0.0, wave=True, pole=False):
	"""teal cloth panel with a white wave mark"""
	x, y, z = loc
	pts = [(-w / 2, 0), (w / 2, 0), (w / 2, -h * 0.82), (0, -h), (-w / 2, -h * 0.82)]
	sheet(p, mat, pts, (x, y, z), (0, 0, rot), thick=0.02)
	if wave:
		a = math.radians(rot)
		fwd = Vector((math.sin(a), -math.cos(a), 0)) * 0.013
		pts2 = []
		for i in range(9):
			t = i / 8
			pts2.append((x + (t - 0.5) * w * 0.7 * math.cos(a) + fwd.x, y + (t - 0.5) * w * 0.7 * math.sin(a) + fwd.y,
				z - h * 0.45 + math.sin(t * 6.3) * h * 0.08))
		tube(p, "cream", pts2, 0.013, n=4)
	box(p, "brass", (w + 0.06, 0.04, 0.04), (x, y, z), (0, 0, rot), bevel=0.01)


def flag(p, loc, h=1.3, w=0.5, rot=0.0):
	x, y, z = loc
	cyl(p, "brass", 0.025, h, (x, y, z), n=6)
	sphere(p, "brass", 0.045, (x, y, z + h + 0.03), seg=8, rings=5)
	pts = []
	for i in range(9):
		t = i / 8
		pts.append((t * w, math.sin(t * 5) * 0.04 * t))
	shape = [(q[0], 0) for q in pts] + [(w, -0.12), (w * 0.82, -0.18), (w, -0.3)] + [(q[0], -0.3) for q in reversed(pts)]
	poly = [(q[0], q[1]) for q in shape]
	sheet(p, "teal_cloth", [(0, 0), (w, 0.02), (w * 0.82, -0.14), (w, -0.3), (0, -0.3)], (x, y, z + h - 0.02), (0, 0, rot), thick=0.015)


def starfish(p, loc, s=0.1, rot=0):
	x, y, z = loc
	for k in range(5):
		a = math.radians(rot) + k * 2 * math.pi / 5
		tube(p, "coral", [(x, y, z + 0.01), (x + math.cos(a) * s, y + math.sin(a) * s, z + 0.005)], [s * 0.28, s * 0.08], n=5)


def barnacles(p, loc, n=4, s=0.05, spread=0.12):
	"""a few small ones on level ground"""
	x, y, z = loc
	for _ in range(n):
		with aside(4):
			c = Vector((x + rnd(-spread, spread), y + rnd(-spread, spread), z))
			r, h, a0, t = s * rnd(0.7, 1.1), s * 1.05, rnd(0, 6), rnd(0.90, 1.08)
			fluted(p, "barnacle", c, (0, 0, 1), r, h, 6, a0, t, ((-0.05, 1.0, 0.09), (0.55, 0.80, 0.11), (1.0, 0.56, 0.09), (0.86, 0.40, 0.0)))
			fluted(p, "barnacle", c, (0, 0, 1), r, h, 3, a0, 0.30, ((0.88, 0.41, 0.0), (0.45, 0.02, 0.0)))


def fluted(p, mat, c, d, r, h, ribs, a0, tint, prof):
	"""a ribbed cup standing at c along d: prof = [(how high 0..1, how wide 0..1, how deep its flutes)]"""
	c, d = Vector(c), Vector(d).normalized()
	s_ = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
	u_ = d.cross(s_)
	bm = bmesh.new()
	rows = [[bm.verts.new(c + d * z * h + (s_ * math.cos(a) + u_ * math.sin(a)) * r * k * (1 + (fl if j % 2 else -fl))) for j, a in enumerate([a0 + i * math.pi / ribs for i in range(ribs * 2)])] for z, k, fl in prof]
	m = ribs * 2
	for a, b in zip(rows, rows[1:]):
		for j in range(m):
			bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
	return _put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, True)


def gear(p, loc, r, w=0.05, teeth=12, mat="brass", rot=(90, 0, 0), spokes=6):
	x, y, z = loc
	torus(p, mat, r, w * 0.5, loc, rot=rot, seg=28, segr=6)
	M = _mat_from(rot)
	for k in range(teeth):
		a = 2 * math.pi * k / teeth
		d = M @ Vector((math.cos(a), math.sin(a), 0))
		box(p, mat, (w * 1.1, w * 1.1, w * 0.9), Vector(loc) + d * (r + w * 0.5), (0, 0, 0), bevel=0.005)
	for k in range(spokes):
		a = 2 * math.pi * k / spokes
		d = M @ Vector((math.cos(a), math.sin(a), 0))
		tube(p, mat, [Vector(loc), Vector(loc) + d * r], w * 0.35, n=5)
	sphere(p, mat, w * 0.9, loc, seg=8, rings=6)


# ---------------------------------------------------------------- finishing

def _lay_uv(bm, k):
	"""texture coordinates in metres: along the piece's longest edge and across it, so grain follows every plank and each
	stone gets its own patch of the picture. Round, smooth pieces are wrapped about their long axis without a break."""
	uv = bm.loops.layers.uv.get("UV0")
	if uv:                    # a skin that has laid its own (skin.py)
		return
	uv = bm.loops.layers.uv.new("UV0")
	if not bm.faces:
		return
	ou, ov = (k * 0.6180339) % 1.0 * 2.0, (k * 0.7548776) % 1.0 * 2.0
	bm.normal_update()
	e = max(bm.edges, key=lambda q: (q.verts[0].co - q.verts[1].co).length_squared)
	L = e.verts[1].co - e.verts[0].co
	if L.length < 1e-9:
		return
	L.normalize()
	if sum(1 for f in bm.faces if f.smooth) * 2 > len(bm.faces):
		c = Vector((0, 0, 0))
		for v in bm.verts:
			c += v.co
		c /= len(bm.verts)
		A = L.orthogonal().normalized()
		B = L.cross(A)
		rad = max(0.01, sum((v.co - c - L * (v.co - c).dot(L)).length for v in bm.verts) / len(bm.verts))
		for f in bm.faces:
			m = f.calc_center_median() - c
			a0 = math.atan2(m.dot(B), m.dot(A))
			for l in f.loops:
				q = l.vert.co - c
				a = math.atan2(q.dot(B), q.dot(A))
				if a - a0 > math.pi:
					a -= math.tau
				elif a - a0 < -math.pi:
					a += math.tau
				l[uv].uv = (q.dot(L) + ou, a * rad + ov)
		return
	for f in bm.faces:
		n = f.normal
		u = L - n * L.dot(n)
		if u.length < 0.2:
			u = n.orthogonal() if n.length > 0.5 else Vector((1, 0, 0))
		u.normalize()
		v = n.cross(u)
		for l in f.loops:
			l[uv].uv = (l.vert.co.dot(u) + ou, l.vert.co.dot(v) + ov)


def _bm_join(chunks, mats):
	me = bpy.data.meshes.new("tmp")
	big = bmesh.new()
	big.faces.layers.float.new("tint")
	big.faces.layers.int.new("edge")
	big.loops.layers.uv.new("UV0")
	big.loops.layers.float_vector.new("paint")
	for k, (bm, m, t) in enumerate(chunks):
		mi = mats.index(m)
		_lay_uv(bm, k + 1)
		if bm.faces.layers.int.get("edge") is None:
			bm.faces.layers.int.new("edge")
		tl2 = bm.faces.layers.float.new("tint")
		for f in bm.faces:
			f.material_index = mi
			f[tl2] = t
		bm.to_mesh(me)
		big.from_mesh(me)
		bm.free()
	bpy.data.meshes.remove(me)
	return big


def marker(name, loc, parent=None):
	"""an empty node the game looks up by name (lamp position, muzzle, seat...)"""
	_markers.append((name, Vector(loc), parent))


def build_objects():
	objs = {}
	for name in _order:
		p = _parts[name]
		mats = []
		for _, m, _ in p.chunks:
			if m not in mats:
				mats.append(m)
		me = bpy.data.meshes.new(name)
		if p.chunks:
			big = _bm_join(p.chunks, mats)
			big.to_mesh(me)
			big.free()
		for m in mats:
			me.materials.append(material(m))
		ob = bpy.data.objects.new(name, me)
		bpy.context.scene.collection.objects.link(ob)
		p.obj = ob
		objs[name] = ob
	# pivots and parents: geometry was built in model space, so move each origin to its pivot
	for name in _order:
		p = _parts[name]
		ob = p.obj
		ob.data.transform(Matrix.Translation(-p.pivot))
		ob.location = p.pivot
	for name in _order:
		p = _parts[name]
		if p.parent:
			par = _parts[p.parent].obj
			p.obj.parent = par
			p.obj.location = p.pivot - _parts[p.parent].pivot
	for name, loc, parent in _markers:
		e = bpy.data.objects.new(name, None)
		bpy.context.scene.collection.objects.link(e)
		if parent:
			e.parent = _parts[parent].obj
			e.location = loc - _parts[parent].pivot
		else:
			e.location = loc
	bpy.context.view_layer.update()
	return objs


_mats = {}


def material(name):
	if name in _mats:
		return _mats[name]
	col, rough, metal, ecol, estr, _ = PAL[name]
	m = bpy.data.materials.new(name)
	m.use_nodes = True
	nt = m.node_tree
	b = nt.nodes["Principled BSDF"]
	vc = nt.nodes.new("ShaderNodeVertexColor")
	vc.layer_name = "Col"
	nt.links.new(vc.outputs[0], b.inputs["Base Color"])
	b.inputs["Roughness"].default_value = rough
	b.inputs["Metallic"].default_value = metal
	if ecol:
		b.inputs["Emission Color"].default_value = (*ecol, 1)
		b.inputs["Emission Strength"].default_value = estr
	_mats[name] = m
	return m


def _sstep(a, b, x):
	t = max(0.0, min(1.0, (x - a) / (b - a)))
	return t * t * (3 - 2 * t)


def colorize(ao=True, ao_dist=0.5, ao_rays=12, ao_k=0.7, grime=0.0, grime_h=1.0, moss_k=1.0):
	"""what the model shader paints with: vertex colour = material colour x per-piece tint x grime x shade, alpha = 1 minus worn
	edge; second texture set = how much moss grows here, how deep the shade is"""
	objs = [_parts[n].obj for n in _order if _parts[n].obj.data.polygons and _parts[n].chunks is not None]
	bvh = None
	if ao:
		verts, polys = [], []
		for ob in objs:
			mw = ob.matrix_world
			base = len(verts)
			verts += [mw @ v.co for v in ob.data.vertices]
			polys += [[base + i for i in pl.vertices] for pl in ob.data.polygons]
		bvh = BVHTree.FromPolygons(verts, polys)
	dirs = []
	g = math.pi * (3 - math.sqrt(5))
	for i in range(ao_rays):
		zz = 1 - (i + 0.5) / ao_rays
		rr = math.sqrt(1 - zz * zz)
		dirs.append(Vector((math.cos(g * i) * rr, math.sin(g * i) * rr, zz)))
	for ob in objs:
		me = ob.data
		mw = ob.matrix_world
		nm = mw.to_3x3().inverted().transposed()
		if "Col" in me.color_attributes:
			me.color_attributes.remove(me.color_attributes["Col"])
		tint_a = me.attributes.get("tint")
		edge_a = me.attributes.get("edge")
		# a surface can bring colours of its own (skin.py): they take the place of the material's
		paint_a = me.attributes.get("paint")
		tints = [d.value for d in tint_a.data] if tint_a else [1.0] * len(me.polygons)
		edges = [d.value for d in edge_a.data] if edge_a else [0] * len(me.polygons)
		vao = [1.0] * len(me.vertices)
		buried = []
		if bvh:
			for v in me.vertices:
				wp = mw @ v.co
				n = (nm @ v.normal).normalized()
				if n.length < 0.5:
					continue
				t = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
				bb = n.cross(t)
				hit = 0
				for d in dirs:
					wd = (t * d.x + bb * d.y + n * d.z).normalized()
					loc, _, _, dist = bvh.ray_cast(wp + n * 0.004, wd, ao_dist)
					if loc is not None:
						hit += 1.0 - dist / ao_dist * 0.6
				vao[v.index] = 1.0 - ao_k * hit / len(dirs)
				if hit > 0.62 * len(dirs):
					buried.append(v.index)
			# corners tucked inside another piece are never seen: they must not darken the part that is
			if buried:
				bs = set(buried)
				near = {i: [] for i in buried}
				for e in me.edges:
					a, b = e.vertices
					if a in bs and b not in bs:
						near[a].append(vao[b])
					elif b in bs and a not in bs:
						near[b].append(vao[a])
				for i in buried:
					vao[i] = sum(near[i]) / len(near[i]) if near[i] else 1.0 - ao_k * 0.35
		nl = len(me.loops)
		cols = [1.0] * (nl * 4)
		uv2 = [1.0] * (nl * 2)
		for pl in me.polygons:
			mname = me.materials[pl.material_index].name
			col, _, _, _, _, moss = PAL[mname]
			t = tints[pl.index]
			wn = (nm @ pl.normal).normalized()
			for li in pl.loop_indices:
				vi = me.loops[li].vertex_index
				wp = mw @ me.vertices[vi].co
				c = Vector(col) * t
				if paint_a:
					own = paint_a.data[li].vector
					if own.x + own.y + own.z > 0.0:
						c = own * t
				mk = 0.0
				if moss > 0 and moss_k > 0:
					up = _sstep(0.35, 0.85, wn.z)
					nz = noise.noise(wp * 2.2) * 0.5 + 0.5
					low = _sstep(0.5, 0.0, wp.z) * 0.6
					mk = min(1.0, (up * _sstep(0.45, 0.7, nz) + low * _sstep(0.4, 0.7, nz)) * moss * moss_k)
				if grime > 0:
					c *= 1.0 - grime * _sstep(grime_h, 0.0, wp.z)
				c *= vao[vi]
				k = li * 4
				cols[k], cols[k + 1], cols[k + 2] = min(c.x, 1.0), min(c.y, 1.0), min(c.z, 1.0)
				cols[k + 3] = 1.0 - edges[pl.index]
				uv2[li * 2] = mk
				uv2[li * 2 + 1] = 1.0 - (1.0 - vao[vi])          # the exporter flips this one
		ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
		me.color_attributes.active_color = ca
		ca.data.foreach_set("color_srgb", cols)
		if "UV1" in me.uv_layers:
			me.uv_layers.remove(me.uv_layers["UV1"])
		me.uv_layers.new(name="UV1").data.foreach_set("uv", uv2)


def keys(action, part_name, frames):
	"""frames: list of (frame, loc offset or None, rot degrees or None, scale or None) relative to rest"""
	ob = _parts[part_name].obj
	if not hasattr(ob, "_rest"):
		pass
	rest_loc = ob.location.copy()
	rest_rot = ob.rotation_euler.copy()
	rest_scale = ob.scale.copy()
	if ob.animation_data is None:
		ob.animation_data_create()
	ob.animation_data.action = action
	for fr, lo, ro, sc in frames:
		ob.location = rest_loc + Vector(lo or (0, 0, 0))
		ob.rotation_euler = Euler([rest_rot[i] + math.radians((ro or (0, 0, 0))[i]) for i in range(3)])
		ob.scale = Vector(sc) if sc else rest_scale
		ob.keyframe_insert("location", frame=fr)
		ob.keyframe_insert("rotation_euler", frame=fr)
		ob.keyframe_insert("scale", frame=fr)
	ob.location, ob.rotation_euler, ob.scale = rest_loc, rest_rot, rest_scale
	_used.setdefault(ob.name, []).append((action, ob.animation_data.action_slot))


def new_action(name):
	return bpy.data.actions.new(name)


def cycle(n, fn, frames=24):
	"""keyframe list from a function of phase 0..1 -> (loc, rot, scale). It begins at frame 0: from frame 1 every loop would stand still for a moment"""
	out = []
	for i in range(n + 1):
		ph = i / n
		lo, ro, sc = fn(ph)
		out.append((round(ph * frames), lo, ro, sc))
	return out


def export(name, ao=True, **kw):
	if not any(p.obj for p in _parts.values()):
		build_objects()
	colorize(ao=ao, **kw)
	# one NLA track per action on every animated object; the exporter merges tracks of the same name
	for obn, lst in _used.items():
		ob = bpy.data.objects[obn]
		ad = ob.animation_data
		ad.action = None
		for act, slot in lst:
			tr = ad.nla_tracks.new()
			tr.name = act.name
			st = tr.strips.new(act.name, 0, act)
			try:
				st.action_slot = slot
			except Exception as e:
				print("slot", e)
	path = os.path.join(OUT, name + ".glb")
	bpy.ops.object.select_all(action='DESELECT')
	bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_animation_mode='NLA_TRACKS',
		export_vertex_color='ACTIVE', export_yup=True, export_apply=False, export_force_sampling=True,
		export_frame_range=False, export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_def_bones=False)
	nv = sum(len(p.obj.data.vertices) for p in _parts.values())
	print("EXPORTED", name, nv, "verts")


def anims(spec, n=12):
	"""spec = {action: (frames, {part: fn(phase 0..1) -> (loc, rot_deg, scale)})}
	every animated part is keyed in every action, so switching actions never leaves a part stuck"""
	allp = set()
	for _, (fr, parts) in spec.items():
		allp |= set(parts.keys())
	rest = lambda ph: (None, None, None)
	# the pose a model rests in is the last one made: let that be standing still
	for name, (fr, parts) in sorted(spec.items(), key=lambda kv: kv[0] == "idle"):
		a = new_action(name)
		for pn in sorted(allp):
			keys(a, pn, cycle(n, parts.get(pn, rest), fr))


def S(ph, k=1.0, off=0.0):
	return math.sin((ph + off) * 2 * math.pi) * k


def C(ph, k=1.0, off=0.0):
	return math.cos((ph + off) * 2 * math.pi) * k
