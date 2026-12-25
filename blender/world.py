import sys, os, math, json, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
import nature as N
from nature import sstep

# The home island, built on the exact ground the game plays on (blender/world.json, written by
# scripts/test/dumpworld.tscn) to the picture on the image board (art/scenes/day_base.jpg):
# broken slate crags, a broad slab road between chunky kerbs on a real arched causeway, round
# masonry terraces, waterfalls, and sea stacks all round. Godot (x, y, z) is Blender (x, -z, y).

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "world.json")))
SEA = D["seabed"]
PLATEAU = D["plateau"]
KERB_H, KERB_W = 0.42, 0.40

kit.PAL.update({
	"flag":   ((0.66, 0.51, 0.385), 0.9, 0.0, None, 0, 0.16),
	"kerb":   ((0.70, 0.605, 0.49), 0.92, 0.0, None, 0, 0.28),
	"wall":   ((0.455, 0.415, 0.365), 0.94, 0.0, None, 0, 0.5),
	"joint":  ((0.27, 0.21, 0.13), 1.0, 0.0, None, 0, 0.5),
	"inlay":  ((0.42, 0.56, 0.52), 0.8, 0.0, None, 0, 0.1),
})

# sea stacks and islets, clear of every lane: (x, z, radius, height)
STACKS = [
	(-12.0, 33.5, 2.3, 2.1), (-9.6, 36.4, 1.2, 0.9), (-14.2, 25.6, 1.5, 1.3), (-11.0, 18.6, 1.9, 1.9), (-9.4, 8.4, 1.0, 0.8),
	(11.4, 34.6, 2.5, 2.4), (14.6, 32.0, 1.2, 0.9), (11.2, 24.8, 1.3, 1.1), (12.2, 29.6, 1.0, 0.8), (9.6, 13.4, 1.3, 1.1),
	(20.4, 26.6, 0.9, 0.7), (-18.6, 30.0, 1.6, 1.2), (-19.2, 18.6, 2.2, 1.7), (-24.6, 17.4, 1.2, 1.0), (25.6, 12.4, 1.3, 1.2),
	(28.4, 9.8, 1.0, 0.8), (20.4, -8.6, 1.6, 1.4), (30.6, -7.4, 2.3, 2.0), (39.0, 29.6, 1.8, 1.4), (-28.6, 21.6, 2.6, 2.0),
	(36.6, 28.2, 2.4, 1.9), (-32.8, -4.4, 1.2, 1.0), (2.4, -12.6, 1.5, 1.4), (-6.6, -12.6, 1.8, 1.7), (15.8, -11.2, 1.7, 1.6), (21.6, -19.0, 2.6, 2.4), (24.6, -14.4, 1.4, 1.1), (-10.2, -25.6, 1.7, 1.5), (-9.6, -15.4, 1.3, 1.2), (19.4, -29.0, 2.2, 2.0), (-12.4, -30.6, 1.9, 1.6), (0.4, -16.6, 1.2, 1.0),
	(5.0, 38.6, 1.3, 0.8), (-4.6, 39.0, 1.0, 0.6), (35.6, 15.0, 1.5, 1.2), (-37.4, 7.4, 1.9, 1.6), (-20.6, -12.4, 1.5, 1.4), (-41.8, -20.4, 1.9, 1.7), (-44.6, -9.0, 1.6, 1.2), (-42.6, 1.6, 2.2, 1.8), (-25.6, -22.6, 1.4, 1.2), (-34.6, 19.4, 1.4, 1.1), (-43.4, 20.4, 1.8, 1.5),
]

# the two falls of the north that land on a ledge and run across it before they go over the next edge
FALL_E = [(-4.0, 4.7, -23.4), (-4.0, 4.5, -22.4), (-4.0, 2.9, -21.9), (-3.95, 2.62, -21.3), (-3.85, 2.60, -20.0), (-3.75, 2.62, -18.8), (-3.7, 2.35, -18.3), (-3.65, 0.9, -17.9), (-3.6, -0.4, -17.6)]
FALL_F = [(13.0, 4.7, -24.6), (13.2, 4.5, -23.6), (13.6, 3.35, -22.9), (14.1, 3.10, -22.3), (14.9, 3.08, -21.4), (15.4, 2.98, -20.6), (15.7, 2.5, -20.1), (15.85, 1.0, -19.6), (15.9, -0.4, -19.3)]
STREAM = [(q[0], q[2], 0.95, q[1]) for q in FALL_E[3:8] + FALL_F[3:8]]

# rock pools left on the flats when the tide is out: (x, z, rx, rz)
POOLS = [(6.9, 23.8, 1.15, 0.85), (4.6, 28.2, 0.75, 0.6), (-7.6, 27.4, 0.9, 0.7)]


def G(x, y, z):
	return Vector((x, -z, y))


def world_ground():
	L = D["land"]
	H = list(L["h"])
	src = [1] * len(H)
	for j in range(L["nz"]):
		for i in range(L["nx"]):
			k = j * L["nx"] + i
			x, z = L["ox"] + i * L["step"], L["oz"] + j * L["step"]
			if H[k] < -1.2:
				src[k] = 0
			elif H[k] < 0.32 and any(((x - m[0]) / m[2]) ** 2 + ((z - m[1]) / m[3]) ** 2 < 1.5 for m in D["mud"]):
				src[k] = 3
	return N.Land(H, L["nx"], L["nz"], L["ox"], L["oz"], L["step"], src)


GROUND = world_ground()
TAILS = {"road": [(0.13, 3.18, 4.30), (0.16, 3.16, 4.0), (0.16, 3.15, 3.66)], "west": [], "gale": [], "north": [(9.6, 2.25, -0.45)]}      # the last steps up to the plaza's edge
ROADS = [(N.Path([tuple(q) for q in r["pts"]] + TAILS[r["lane"]], GROUND, smooth=False), r["width"], r["lane"]) for r in D["roads"]]
LANES = {k: N.Path([tuple(q) for q in v], GROUND, smooth=False) for k, v in D["lanes"].items()}
PL = D["plaza"]


def on_plaza(x, z, pad=0.0):
	return ((x - PL["c"][0]) / (PL["r"] * PL["sx"] + pad)) ** 2 + ((z - PL["c"][1]) / (PL["r"] + pad)) ** 2 < 1.0


def road_near(x, z):
	"""distance past the edge of the nearest road, and that road's height there"""
	best, y = 1e9, 0.0
	for (p, w, _) in ROADS:
		q = min(p.p, key=lambda a: (a[0] - x) ** 2 + (a[2] - z) ** 2)
		d = math.hypot(q[0] - x, q[2] - z) - w / 2
		if d < best:
			best, y = d, q[1]
	return best, y


def pad_near(x, z):
	q = min(D["pads"], key=lambda a: (a[0] - x) ** 2 + (a[2] - z) ** 2)
	return math.hypot(q[0] - x, q[2] - z), q


# ------------------------------------------------------------------ the land
def footing(rock, path, W, arches, g):
	"""slate piled against the foot of the causeway walls, leaving the arches open. Returns where plants can grow on it"""
	spots = []
	d = 0.9
	while d < path.len - 0.6:
		q, f, s = path.at(d)
		for sg in (-1, 1):
			r = g.uniform(0.42, 0.85)
			o = W / 2 + 0.28 + r * g.uniform(0.55, 0.95)
			x, z = q[0] + s[0] * sg * o, q[2] + s[1] * sg * o
			lo = max(min(GROUND.at(x + s[0] * sg * 0.6, z + s[1] * sg * 0.6), GROUND.at(x, z)), SEA)
			if g.random() < 0.16 or q[1] - lo < 1.3 or arch_at(arches, sg, d, r * 0.75 + 0.1):
				continue
			e, pq = pad_near(x, z)
			if e < (4.2 if pq[4] else 1.8) or LANES["flats"].near(x, z) < 1.5 + r or LANES["sea"].near(x, z) < 2.3 or on_plaza(x, z, 0.8):
				continue
			wet = max(lo, N.LOW)
			top = N.dry(wet + (q[1] - 0.25 - wet) * g.uniform(0.18, 0.92) ** 1.2)
			N.crag(rock, x, z, r, lo - 0.45, top, (s[0] * sg, s[1] * sg), g.uniform(0.1, 0.26), g, rim=q[1], wide=g.uniform(0.95, 1.3), moss=sstep(0.1, 0.9, top))
			if top > 0.75:
				spots.append((x, top, z, r * 0.6))
		d += g.uniform(0.5, 0.95)
	return spots


def home(fast=False):
	t0 = time.time()
	reset(500)
	g = random.Random(500)
	L = world_ground()
	# sink the ground under every road so the paving and walls sit on top of it
	sink = np_full(L)
	for (p, w, _) in ROADS:
		half = w / 2 + 0.5
		d = 0.0
		while d < p.len:
			q, f, s = p.at(d)
			u = -half
			while u <= half:
				i, j = L.cell(q[0] + s[0] * u, q[2] + s[1] * u)
				sink[j, i] = min(sink[j, i], q[1] - 0.35)
				u += L.st * 0.5
			d += L.st * 0.5
	for j in range(L.nz):
		for i in range(L.nx):
			t = step_top(L.ox + i * L.st, L.oz + j * L.st, 0.1)
			if t is not None:
				sink[j, i] = min(sink[j, i], t - 0.45)
			t = tail_ground(L.ox + i * L.st, L.oz + j * L.st)
			if t is not None:
				sink[j, i] = min(sink[j, i], t)
	arches = [(p, w, road_arches(p, w)) for (p, w, _) in ROADS]
	mouths = []                      # (x, z, reach, foot): kept clear so the arches can be seen
	for (p, w, al) in arches:
		for a in al:
			for sg in a["foot"]:
				e = -a["half"] - 0.2
				while e <= a["half"] + 0.2:
					q, f, s = p.at(a["d"] + e)
					u = w / 2 + 0.6
					while u > (-w / 2 - 0.5 if a["thru"] else 0.15):
						i, j = L.cell(q[0] + s[0] * sg * u, q[2] + s[1] * sg * u)
						sink[j, i] = min(sink[j, i], a["foot"][sg] - 0.25)
						u -= L.st * 0.5
					e += L.st * 0.5
				q, f, s = p.at(a["d"])
				mouths += [(q[0] + s[0] * sg * (w / 2 + u), q[2] + s[1] * sg * (w / 2 + u), a["half"] + 0.1, a["foot"][sg]) for u in (0.5, 1.2, 1.9)]

	def cap(x, z):
		"""rocks stay out of the road, off the pads, under the terraces and out of the arches"""
		d, y = road_near(x, z)
		lim = 1e9
		for (a, b, r, yb) in mouths:
			if (a - x) ** 2 + (b - z) ** 2 < r * r:
				lim = min(lim, yb + 0.1 if yb > N.LOW else N.LOW - 0.4)
		if d < 0.55:
			lim = y - 0.45
		elif d < 1.3:
			lim = y + 0.05
		e, q = pad_near(x, z)
		if e < (3.9 if q[4] else 1.62):
			lim = min(lim, q[1] - 0.12)
		if on_plaza(x, z, 0.5):
			lim = min(lim, PLATEAU - 0.15)
		t = step_top(x, z, 0.5)
		if t is not None:
			lim = min(lim, t - 0.4)
		t = tail_ground(x, z)
		if t is not None and tail_near(x, z) < 0.5:
			lim = min(lim, t - 0.05)
		for (a, b, r, h) in STREAM:
			if (a - x) ** 2 + (b - z) ** 2 < r * r:
				lim = min(lim, h - 0.12)
		return lim

	def free(x, z):
		if LANES["sea"].near(x, z) < 2.3 or LANES["flats"].near(x, z) < 2.4 or LANES["channel"].near(x, z) < 4.6 or LANES["landing"].near(x, z) < 2.2 or LANES["swell"].near(x, z) < 2.6 or LANES["wade"].near(x, z) < 3.4:
			return False
		if 16.0 < x < 27.0 and 17.4 < z < 24.0:
			return False      # where the ships drop anchor
		if 5.0 < x < 17.5 and abs(z - 1.4) < 3.0:
			return False      # the dock and the boat's water
		return road_near(x, z)[0] > 0.6
	rock, soil = N.Soup(), N.Soup()
	placed = N.clad(rock, L, g, free=free, cap=cap, big=1.08)
	N.rubble(rock, L, placed, g, n=0.8, keep=lambda x, z: free(x, z) and cap(x, z) > 1e8)
	spots = []
	for (x, z, r, h) in STACKS:
		spots += N.stack(rock, x, z, r, h, g)
	for (p, w, al) in arches:
		spots += footing(rock, p, w, al, g)
	for k, (x, z, rx, rz) in enumerate(POOLS):
		spots += N.rock_pool(rock, L, "pool_%d" % k, x, z, rx, rz, L.at(x, z) + 0.24, g, free=lambda a, b: LANES["flats"].near(a, b) > 1.5 and road_near(a, b)[0] > 0.7)
	# the high crag behind the west shoulder, with the falls coming down it
	crag_spots = N.stack(rock, -13.4, -8.2, 3.6, 5.2, g)
	crag_spots += N.stack(rock, -10.6, -6.4, 1.9, 3.4, g)
	crag_spots += N.stack(rock, -16.2, -6.2, 2.0, 3.0, g)
	spots += crag_spots

	def turf_at(x, z):
		h = L.at(x, z)
		i, j = L.cell(x, z)
		if int(L.S[j, i]) != 1:
			return 0.0
		n = N.n2(x, z, 0.35, 3.0) * 0.6 + N.n2(x, z, 1.1, 8.0) * 0.4
		k = sstep(0.55, 0.95, h) * (0.55 + 0.55 * sstep(0.35, 0.6, n))
		d, _ = road_near(x, z)
		k *= sstep(0.0, 0.6, d)
		e, q = pad_near(x, z)
		k *= sstep(1.3, 1.9, e - (2.4 if q[4] else 0.0))
		return max(0.0, min(1.0, k * 0.92))

	def masks(x, z, h, slope, src):
		mud = 0.0
		if src == 3:
			mud = 1.0
		elif src == 0:
			mud = sstep(-1.3, -0.5, h)
		elif h < 0.5:
			mud = 0.5 * sstep(0.55, 0.2, h) if slope < 0.8 else 0.0
		worn = 0.9 * sstep(0.5, -0.3, tail_near(x, z) + (N.n2(x, z, 0.9, 14.0) - 0.5) * 0.7) if h > 0.3 else 0.0
		return (1.0 if h > 0.5 else 0.4, mud, worn, (turf_at(x, z) if h > 0.3 else 0.0) * (1.0 - worn))
	N.ground(soil, L, masks, sink=sink)
	# everything that throws shade on the rock and stands in the water
	part("casters")
	for (p, w, lane) in ROADS:
		build_road("casters", p, w, random.Random(600 + len(lane)), lane)
	build_plaza("casters", random.Random(700))
	build_west("casters", random.Random(710))
	build_dock("casters", random.Random(720))
	for q in D["pads"]:
		if not q[4]:
			cyl("casters", "wall", 1.42, 1.0, G(q[0], q[1] - 0.7, q[2]), n=16)
	build_objects()
	co = kit._parts["casters"].obj
	kv = [v.co.copy() for v in co.data.vertices]
	kp = [list(f.vertices) for f in co.data.polygons]
	bpy.data.objects.remove(co)
	join = lambda a, b: (a[0] + b[0], [list(q) for q in a[1]] + [[len(a[0]) + i for i in q] for q in b[1]])
	rv, rp = rock.polys_blender()
	sv, sp = soil.polys_blender()
	rays = 5 if fast else 16
	N.soup_object(soil, "ground", "land_home", extra=join((rv, rp), (kv, kp)), ao_dist=1.6, ao_rays=rays)
	N.soup_object(rock, "rock", "land_home", extra=join((sv, sp), (kv, kp)), ao_dist=1.4, ao_rays=rays)
	# the falls
	N.waterfall("fall_d", [(-36.0, 3.1, -9.6), (-36.1, 2.9, -8.9), (-36.2, 1.7, -8.3), (-36.3, 0.7, -7.9), (-36.3, -0.4, -7.7)], 0.9, g)
	N.waterfall("fall_e", FALL_E, 1.3, g)
	N.waterfall("fall_f", FALL_F, 1.5, g)
	N.waterfall("fall_g", [(17.0, 2.3, -22.6), (17.2, 2.0, -21.7), (17.4, 0.8, -21.0), (17.5, -0.4, -20.7)], 1.1, g)
	N.waterfall("fall_a", [(-12.4, 4.5, -6.2), (-12.1, 4.3, -5.2), (-11.9, 2.6, -4.6), (-11.8, 1.9, -4.2), (-11.7, 0.6, -3.9), (-11.7, -0.4, -3.8)], 1.1, g)
	N.waterfall("fall_b", [(-15.8, 2.6, -5.0), (-15.7, 2.4, -4.2), (-15.6, 1.0, -3.8), (-15.6, -0.4, -3.6)], 0.8, g)
	N.waterfall("fall_c", [(-7.6, 2.2, 2.9), (-8.0, 2.05, 3.5), (-8.25, 1.0, 3.9), (-8.3, -0.4, 4.0)], 0.7, g)
	print("BUILT home %.0fs" % (time.time() - t0), "rock", len(rock.v), "ground", len(soil.v), "stone", len(kv))
	whole = BVHTree.FromPolygons(*join(join((sv, sp), (rv, rp)), (kv, kp)))
	bare = BVHTree.FromPolygons(*join((sv, sp), (rv, rp)))
	x1, z1 = L.ox + (L.nx - 1) * L.st, L.oz + (L.nz - 1) * L.st
	N.water_map("island", whole, (L.ox - 4, L.oz - 4, x1 + 4, z1 + 4), 0.5 if fast else 0.25)

	def blocked(x, z, r):
		if on_plaza(x, z, -0.35 + r * 0.4) or road_near(x, z)[0] < 0.42 + r * 0.5 or tail_near(x, z) < r * 0.4:
			return True
		if any((a - x) ** 2 + (b - z) ** 2 < (k + r * 0.4) ** 2 for (a, b, k, _) in STREAM):
			return True
		e, q = pad_near(x, z)
		if e < (3.95 if q[4] else 1.5) + r * 0.4:
			return True
		for (a, b, k) in D["keep"]:
			if (a - x) ** 2 + (b - z) ** 2 < (k + r * 0.5) ** 2:
				return True
		if LANES["flats"].near(x, z) < 1.2 or (5.0 < x < 16.5 and abs(z - 1.4) < 1.4):
			return True
		a, _, _, _ = whole.ray_cast(Vector((x, -z, 30.0)), Vector((0, 0, -1)), 60.0)
		b, _, _, _ = bare.ray_cast(Vector((x, -z, 30.0)), Vector((0, 0, -1)), 60.0)
		return a is not None and b is not None and a.z - b.z > 0.12
	F = N.Garden("island", L, bare, g, blocked)
	# bushes, ferns and flowers crowding the foot of the road's walls and the rims of the terraces, as in the picture
	low = ("pl_bush_a", "pl_bush_b", "pl_bush_c", "pl_fern_a", "pl_fern_b", "pl_broad_a", "pl_broad_b", "pl_flower_w", "pl_flower_w", "pl_flower_y")
	for (p, w, _) in ROADS:
		d = 0.3
		while d < p.len:
			q, f, s = p.at(d)
			for sg in (-1, 1):
				if g.random() < 0.7:
					o = w / 2 + g.uniform(0.75, 1.35)
					F.plant(low, q[0] + s[0] * sg * o, q[2] + s[1] * sg * o, (0.6, 1.05), room=0.24, lo=0.75)
			d += 0.32
	for q in D["pads"]:
		r = 3.95 if q[4] else 1.55
		for k in range(34 if q[4] else 20):
			a = g.uniform(0, math.tau)
			o = r + g.uniform(0.1, 0.7)
			F.plant(low, q[0] + math.cos(a) * o, q[2] + math.sin(a) * o, (0.5, 0.95), room=0.2, lo=0.7)
	N.green(F, L, placed, g, lush=1.0, turf=turf_at, vines=0.3)
	for (x, y, z, r) in spots:
		for _ in range(g.randint(2, 4)):
			F.plant(("pl_moss_a", "pl_moss_c", "pl_grass_b", "pl_bush_a", "pl_fern_a", "pl_bush_b", "pl_flower_w"), x + g.uniform(-r, r), z + g.uniform(-r, r),
				(0.6, 1.05), room=0.17)
	for (x, y, z, r) in crag_spots:
		if y > 2.6 and g.random() < 0.3:
			F.plant(("pl_shrub_a", "pl_shrub_b"), x, z, (0.9, 1.4), room=0.5)
	N.sea_garden(F, L, g, (-44, -34, 38, 40), coral=0.55, weed=0.8)
	for (x, z, rx, rz) in POOLS:
		N.pool_garden(F, x, z, rx, rz, L.at(x, z) + 0.24, g)
	F.save()
	path = os.path.join(OUT, "island.glb")
	bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_animations=False, export_texcoords=True)
	print("EXPORTED island %.0fs" % (time.time() - t0))


def np_full(L):
	import numpy as np
	return np.full((L.nz, L.nx), np.inf)


def export_raw(name):
	path = os.path.join(OUT, name + ".glb")
	bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_animations=False)
	print("EXPORTED", name, sum(len(p.obj.data.vertices) for p in kit._parts.values()), "verts")


# ------------------------------------------------------------------ roads
def strip(p_, mat, rows, tint=1.0, up=False):
	"""a ribbon of quads through rows of points. up: it is something to walk on, so it is to be seen from above"""
	bm = bmesh.new()
	prev = None
	for r in rows:
		cur = [bm.verts.new(G(*q)) for q in r]
		if prev:
			for k in range(len(cur) - 1):
				bm.faces.new((prev[k], prev[k + 1], cur[k + 1], cur[k]))
		prev = cur
	if up:
		bm.normal_update()
		for f in bm.faces:
			if f.normal.z < 0:
				f.normal_flip()
	kit._parts[p_].chunks.append((bm, mat, tint))


ARCH = 1.05                                   # half the width of an arch at its widest


def road_arches(path, W):
	"""where the causeway stands clear of the ground it gets arches: metres along the road, the foot of the opening on each
	side that has one, and whether it goes right through. Those that go through are placed first, then the near side"""
	cand = []
	d = 1.6
	while d < path.len - 1.6:
		q, f, s = path.at(d)
		at = lambda a, u: max(GROUND.at(q[0] + f[0] * a + s[0] * u, q[2] + f[1] * a + s[1] * u), SEA)
		foot = {}
		for sg in (1, -1):
			g_ = max(at(a, sg * (W / 2 + e)) for a in (-0.8, 0.0, 0.8) for e in (0.4, 0.8))
			x, z = q[0] + s[0] * sg * (W / 2 + 0.6), q[2] + s[1] * sg * (W / 2 + 0.6)
			e, pq = pad_near(x, z)
			if q[1] - g_ > 1.22 and e > (4.6 if pq[4] else 2.3) and not on_plaza(x, z, 1.4):
				foot[sg] = max(g_ - 0.12, -1.1)
		if foot:
			thru = len(foot) == 2 and abs(foot[1] - foot[-1]) < 0.7 and max(at(a, u) for a in (-0.8, 0.0, 0.8) for u in (-W / 4, 0.0, W / 4)) < max(foot.values()) + 0.35
			cand.append((d, q[1], foot, thru))
		d += 0.15
	out = []

	def take(d, y, foot, thru):
		if any(abs(d - a["d"]) < 3.2 and (thru or a["thru"] or set(foot) & set(a["foot"])) for a in out):
			return
		crown = y - 0.60
		tall = crown - max(max(foot.values()), N.LOW)
		out.append(dict(d=d, foot=foot, thru=thru, crown=crown, half=min(ARCH, 0.62 + 0.32 * tall)))
	for (d, y, foot, thru) in cand:
		if thru:
			take(d, y, foot, True)
	for sg in (1, -1):
		for (d, y, foot, thru) in cand:
			if sg in foot:
				take(d, y, {sg: foot[sg]}, False)
	return sorted(out, key=lambda a: a["d"])


def arch_at(arches, sg, m, pad=0.0):
	"""the arch whose mouth on this side holds the place m metres along the road"""
	for a in arches:
		if sg in a["foot"] and abs(m - a["d"]) < a["half"] + pad:
			return a
	return None


def on_other(path, x, z, pad=0.0):
	"""is this place on the paving of another road that meets this one?"""
	for (p, w, _) in ROADS:
		if p is not path and p.near(x, z) < w / 2 + pad:
			return True
	return False


# the corners between the Gale Road and the causeway (x, z), one stone each
MOUTH = [[(-28.151, 1.956), (-27.785, 1.956), (-27.639, 2.62), (-28.071, 2.675)],
	[(-28.071, 2.675), (-27.639, 2.62), (-27.5, 3.323), (-27.865, 3.382)],
	[(-26.44, 2.912), (-25.729, 2.586), (-25.763, 3.059), (-26.414, 3.059)],
	[(-25.729, 2.586), (-25.403, 2.336), (-24.944, 2.542), (-25.071, 3.121), (-25.763, 3.059)]]


def build_road(p_, path, W, g, lane=""):
	"""big uneven slabs between chunky pale kerbs, on walls of heavy coursed stone with an arch wherever the causeway stands clear"""
	total = path.len
	while total > 1.0 and on_other(path, path.at(total)[0][0], path.at(total)[0][2], -0.12):
		total -= 0.05
	inner = W - 0.06
	# the bed the slabs lie on
	strip(p_, "joint", [[(q[0] + s[0] * u, q[1] - 0.035, q[2] + s[1] * u) for u in (W / 2 + 0.3, 0.0, -W / 2 - 0.3)]
		for (q, f, s) in (path.at(min(d * 0.4, total)) for d in range(int(total / 0.4) + 2))], up=True)
	flat = N.Path([q for q in path.p], None, smooth=False)
	end = 0.0
	while end < total and not on_plaza(path.at(end)[0][0], path.at(end)[0][2], -0.25):
		end += 0.05
	N.pave(kit, p_, flat, inner, g, d1=min(end, total), row=(0.52, 0.8), wide=(0.55, 1.0), thick=0.1, lift=0.0, steps=lane == "north")

	if lane == "gale":
		# it comes down onto the causeway at an angle: the two corners that leaves are filled with odd stones, a hair lower than the rest
		for c in MOUTH:
			N.slab(kit, p_, "flag", c, 1.605, 0.10, g, gap=0.016, lift=0.004)
			N.slab(kit, p_, "joint", c, 1.545, 0.04, g, gap=-0.05, bevel=0.002, lift=0.0)

	def skip(x, z):
		"""no kerb where the road opens onto the plaza or a pad stands against it"""
		if on_plaza(x, z, 0.12) or on_other(path, x, z, 0.14):
			return True
		e, q = pad_near(x, z)
		return e < (3.7 if q[4] else 1.45)

	def base(x, z):
		return max(GROUND.at(x, z), SEA) - 0.25
	arches = road_arches(path, W)
	o = W / 2 + KERB_W / 2 - 0.05
	turn = lambda f: math.degrees(math.atan2(-f[1], f[0]))
	for sg in (-1, 1):
		# kerb blocks
		d = 0.0
		while d < total - 0.12:
			ln = g.uniform(0.44, 0.74)
			if total - (d + ln) < 0.3:
				ln = total - d
			m = d + ln / 2
			d += ln
			q, f, s = path.at(m)
			x, z = q[0] + s[0] * sg * (o + 0.03), q[2] + s[1] * sg * (o + 0.03)
			if skip(x, z):
				continue
			top = q[1] + KERB_H + g.uniform(-0.035, 0.03)
			hh = KERB_H + 0.22
			box(p_, "kerb", (ln * 0.95, KERB_W * g.uniform(0.95, 1.08), hh), G(x, top - hh / 2, z), (g.uniform(-1.5, 1.5), g.uniform(-1.5, 1.5), turn(f) + g.uniform(-2, 2)),
				bevel=0.05, tint=g.uniform(0.86, 1.1))
		# the wall: heavy blocks in uneven courses, cut to fit round the arches
		here = [a for a in arches if sg in a["foot"]]
		y0 = -0.2
		for row in range(12):
			rh = (0.40, 0.46, 0.36, 0.43)[(row * 5 + (sg > 0)) % 4]
			d = -g.uniform(0.0, 0.5)
			any_ = False
			while d < total:
				ln = g.uniform(0.55, 1.05)
				bits = [(max(d, 0.0), min(d + ln, total))]
				d += ln
				for a in here:
					yc = path.at(a["d"])[0][1] + y0 - rh / 2
					spring = a["foot"][sg] + (a["crown"] - a["foot"][sg]) * 0.45
					h = a["half"] + 0.12
					if yc > spring:
						k = (yc - spring) / (a["crown"] + 0.14 - spring)
						h = h * math.sqrt(1 - k * k) if k < 1 else 0.0
					if h <= 0.0:
						continue
					cut = []
					for (u, v) in bits:
						if v <= a["d"] - h or u >= a["d"] + h:
							cut.append((u, v))
						else:
							cut += [(u, a["d"] - h), (a["d"] + h, v)]
					bits = [(u, v) for (u, v) in cut if v - u > 0.14]
				for (u, v) in bits:
					m = (u + v) / 2
					q, f, s = path.at(m)
					x, z = q[0] + s[0] * sg * o, q[2] + s[1] * sg * o
					top = q[1] + y0
					if top < base(x, z) or skip(x, z):
						continue
					any_ = True
					box(p_, "wall", ((v - u) * 0.965, KERB_W * g.uniform(0.84, 1.10), rh * 0.955), G(x, top - rh / 2, z), (g.uniform(-1.2, 1.2), g.uniform(-0.8, 0.8), turn(f) + g.uniform(-1.6, 1.6)),
						bevel=0.05, tint=g.uniform(0.74, 1.14))
			if not any_ and row > 1:
				break
			y0 -= rh
		# the ring of wedge stones round each arch, and the jambs it springs from
		for a in here:
			da, A, yb = a["d"], a["half"], a["foot"][sg]
			spring = yb + (a["crown"] - yb) * 0.45
			B = a["crown"] - spring
			n = 9
			for k in range(n):
				t = math.pi * (k + 0.5) / n
				ex, ey = -math.cos(t) * (A + 0.15), spring + math.sin(t) * (B + 0.15)
				q, f, s = path.at(da + ex)
				x, z = q[0] + s[0] * sg * (o + 0.07), q[2] + s[1] * sg * (o + 0.07)
				ang = math.degrees(math.atan2(math.sin(t) / B, -math.cos(t) / A)) - 90
				ln = math.pi * math.sqrt((A * A + B * B) / 2) / n * 1.16
				M = Matrix.Rotation(math.radians(turn(f)), 3, 'Z') @ Matrix.Rotation(math.radians(-ang), 3, 'Y')
				key = k == n // 2
				box(p_, "kerb", (ln * (0.8 if key else 0.94), KERB_W + (0.2 if key else g.uniform(0.08, 0.13)), 0.56 if key else g.uniform(0.36, 0.42)), G(x, ey + (0.04 if key else 0.0), z), M,
					bevel=0.045, tint=g.uniform(0.80, 1.02))
			for sd in (-1, 1):
				y = spring
				k = 0
				while y > yb - 0.2:
					h = min(0.44, y - yb + 0.25)
					w = 0.62 if k % 2 else 0.42
					q, f, s = path.at(da + sd * (A + w / 2 - 0.03))
					x, z = q[0] + s[0] * sg * (o + 0.06), q[2] + s[1] * sg * (o + 0.06)
					box(p_, "kerb", (w, KERB_W + g.uniform(0.06, 0.12), h * 0.955), G(x, y - h / 2, z), (0, 0, turn(f)), bevel=0.05, tint=g.uniform(0.74, 0.96))
					y -= h
					k += 1
	# the dark barrel of each arch, and the wall at the back of those that do not go through
	for a in arches:
		for sg in (a["foot"] if not a["thru"] else [1]):
			yb = max(a["foot"].values()) if a["thru"] else a["foot"][sg]
			A = a["half"]
			spring = yb + (a["crown"] - yb) * 0.45
			u0, u1 = (-W / 2 - 0.2, W / 2 + 0.2) if a["thru"] else (sg * (W / 2 + 0.2), sg * 0.1)
			prof = [(-A, yb - 0.5)] + [(-math.cos(math.pi * k / 10) * A, spring + math.sin(math.pi * k / 10) * (a["crown"] - spring)) for k in range(11)] + [(A, yb - 0.5)]
			rows = []
			for (ex, ey) in prof:
				q, f, s = path.at(a["d"] + ex)
				rows.append([(q[0] + s[0] * u, ey, q[2] + s[1] * u) for u in (u0, (u0 + u1) / 2, u1)])
			strip(p_, "wall", rows, 0.55)
			if not a["thru"]:
				strip(p_, "wall", [[rows[k][2], rows[-1 - k][2]] for k in range(len(rows) // 2 + 1)], 0.4)
	if lane != "north":
		road_tail(p_, path, W, random.Random(660 + len(lane)))


def tail_near(x, z):
	"""how far a spot is from the worn way that goes on where a road has fallen to pieces"""
	best = 1e9
	for (p, w, lane) in ROADS:
		if lane == "north":
			continue
		q, f, s = p.at(0.0)
		t = max(0.0, min(3.0, -((x - q[0]) * f[0] + (z - q[2]) * f[1])))
		best = min(best, math.hypot(x - q[0] + f[0] * t, z - q[2] + f[1] * t) - (w / 2 - 0.12 * t))
	return best


def tail_ground(x, z):
	"""the ground of that worn way: never higher than the road it belongs to, with a gentle bank on either side. None away from it"""
	for (p, w, lane) in ROADS:
		if lane == "north":
			continue
		q, f, s = p.at(0.0)
		t = -((x - q[0]) * f[0] + (z - q[2]) * f[1])
		u = abs((x - q[0]) * s[0] + (z - q[2]) * s[1])
		if -0.3 < t < 4.2 and u < w / 2 + 1.5:
			return q[1] - 0.10 - max(0.0, t) * (0.34 if lane == "gale" else 0.05) + max(0.0, u - w / 2 - 0.1) * 0.9
	return None


def road_tail(p_, path, W, g):
	"""where a road comes ashore it is broken: loose slabs sinking into the grass, further and further apart, and kerb stones on their sides"""
	q, f, s = path.at(0.0)
	put = []
	for k in range(160):
		t = 0.22 + 2.9 * (k / 160.0)
		if g.random() < t / 3.6:
			continue
		u = g.uniform(-1, 1) * (W / 2 - 0.10 * t)
		a, b = g.uniform(0.46, 0.80) * (1.0 - 0.10 * t), g.uniform(0.40, 0.62) * (1.0 - 0.08 * t)
		x, z = q[0] - f[0] * t + s[0] * u, q[2] - f[1] * t + s[1] * u
		if any(math.hypot(x - i, z - j) < (a + r) * 0.52 for (i, j, r) in put):
			continue
		y = min(GROUND.at(x, z), tail_ground(x, z))
		if y < 0.2:
			continue
		put.append((x, z, a))
		top = max(y + 0.05, q[1] - 0.05 - 0.45 * t)
		box(p_, "flag", (b, a, 0.16), G(x, top - 0.08, z), (g.uniform(-5, 5), g.uniform(-5, 5), math.degrees(math.atan2(-f[1], f[0])) + g.uniform(-22, 22)), bevel=0.03, tint=g.uniform(0.80, 1.06))
	for (t, sg) in ((0.35, -1), (0.75, 1), (1.7, -1), (2.3, 1)):
		u = sg * (W / 2 + g.uniform(0.05, 0.4))
		x, z = q[0] - f[0] * t + s[0] * u, q[2] - f[1] * t + s[1] * u
		y = min(GROUND.at(x, z), tail_ground(x, z))
		if y > 0.2:
			box(p_, "kerb", (0.5, 0.36, 0.42), G(x, y + 0.10, z), (g.uniform(-30, 30), g.uniform(-16, 16), g.uniform(0, 180)), bevel=0.06, tint=g.uniform(0.78, 1.0))


def gangway(p_):
	"""the old bridge never quite reached the plaza. The Keeper has laid planks from the end of it to the terrace by the dock"""
	g = random.Random(77)
	a, b = (10.15, 2.30, -0.72), (8.05, 2.36, 0.62)
	dx, dz = b[0] - a[0], b[2] - a[2]
	L_ = math.hypot(dx, dz)
	f, s_ = (dx / L_, dz / L_), (-dz / L_, dx / L_)
	yaw = math.degrees(math.atan2(-f[1], f[0]))
	for sg in (-1, 1):
		box(p_, "wood_dark", (L_ + 0.5, 0.16, 0.17), G((a[0] + b[0]) / 2 + s_[0] * sg * 0.72, (a[1] + b[1]) / 2 - 0.16, (a[2] + b[2]) / 2 + s_[1] * sg * 0.72), (0, 0, yaw), bevel=0.02)
	n = 11
	for k in range(n):
		t = (k + 0.5) / n
		w = g.uniform(1.95, 2.25)
		o = g.uniform(-0.06, 0.06)
		box(p_, "wood", (L_ / n * 0.93, w, 0.075), G(a[0] + dx * t + s_[0] * o, a[1] + (b[1] - a[1]) * t - 0.045 + g.uniform(-0.008, 0.008), a[2] + dz * t + s_[1] * o), (g.uniform(-1.0, 1.0), g.uniform(-0.8, 0.8), yaw + g.uniform(-2.2, 2.2)), bevel=0.014, tint=g.uniform(0.80, 1.14))
	# two short posts and a rope on the side over the water
	for t in (0.08, 0.86):
		x, z = a[0] + dx * t + s_[0] * 1.02, a[2] + dz * t + s_[1] * 1.02
		y = a[1] + (b[1] - a[1]) * t
		kit.tube(p_, "wood_dark", [G(x, y - 0.25, z), G(x, y + 0.62, z)], 0.055, n=8)


def road(i):
	reset(600 + i)
	part("road")
	p, W, lane = ROADS[i]
	build_road("road", p, W, random.Random(600 + len(lane)), lane)
	if lane == "north":
		gangway("road")
	build_objects()
	colorize(ao=True, ao_dist=0.6, ao_rays=9, ao_k=0.8, moss_k=1.0)
	export_raw("road_" + lane)


# ------------------------------------------------------------------ terraces
def rim(p_, cx, cz, r, sx, y, g, low, blk=0.56, skip=None, h=KERB_H, w=KERB_W, rows=99):
	"""kerb blocks round a round terrace, on courses of stone that go down to low(x, z)"""
	n = max(8, int(math.tau * r * (1 + sx) / 2 / blk))
	row = 0
	top = y + h
	while row < rows:
		rh = h + 0.2 if row == 0 else 0.3
		off = (row % 2) * 0.5
		any_ = False
		for i in range(n):
			a = (i + off + 0.5) / n * math.tau
			da = math.tau / n
			f = lambda t, e: (cx + math.cos(t) * (r + e) * sx, cz + math.sin(t) * (r + e))
			(x0, z0), (x1, z1) = f(a - da / 2, w / 2), f(a + da / 2, w / 2)
			x, z = (x0 + x1) / 2, (z0 + z1) / 2
			if skip and skip(x, z):
				continue
			if top < low(x, z):
				continue
			any_ = True
			ln = math.hypot(x1 - x0, z1 - z0)
			yaw = math.degrees(math.atan2(-(z1 - z0), x1 - x0))
			box(p_, "kerb" if row == 0 else "wall", (ln * (0.95 if row == 0 else 0.96), w * g.uniform(0.93, 1.06) * (1.0 if row == 0 else 0.94), rh * 0.96),
				G(x, top - rh / 2 + (g.uniform(-0.03, 0.03) if row == 0 else 0), z), (g.uniform(-1.5, 1.5), g.uniform(-1.5, 1.5), yaw + g.uniform(-2, 2)),
				bevel=0.05 if row == 0 else 0.04, tint=g.uniform(0.86, 1.1) if row == 0 else g.uniform(0.76, 1.1))
		if not any_:
			break
		top -= rh
		row += 1


def bed(p_, cx, cz, r, sx, y):
	bm = bmesh.new()
	bm.faces.new([bm.verts.new(G(cx + math.cos(math.tau * k / 48) * r * sx, y, cz - math.sin(math.tau * k / 48) * r)) for k in range(48)])
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	for f in bm.faces:
		if f.normal.z < 0:
			f.normal_flip()
	kit._parts[p_].chunks.append((bm, "joint", 1.0))


def build_plaza(p_, g):
	cx, cz = PL["c"]
	y = PLATEAU + 0.03
	bed(p_, cx, cz, PL["r"], PL["sx"], y - 0.045)
	N.rings(kit, p_, cx, cz, PL["r"], y, g, sx=PL["sx"], tile=0.66, thick=0.1)

	def gap(x, z):
		d, _ = road_near(x, z)
		if d < 0.12:
			return True
		if x > 3.0 and abs(z - 1.4) < 1.15:
			return True          # the steps down to the dock
		e, _ = pad_near(x, z)
		return e < 1.5
	rim(p_, cx, cz, PL["r"], PL["sx"], PLATEAU, g, lambda x, z: max(GROUND.at(x, z), SEA) - 0.3, skip=gap)


def plaza():
	reset(700)
	part("plaza")
	build_plaza("plaza", random.Random(700))
	build_objects()
	colorize(ao=True, ao_dist=0.5, ao_rays=9, ao_k=0.75)
	export_raw("plaza")


def build_west(p_, g):
	w = D["west"]
	x, y, z = w["p"]
	bed(p_, x, z, w["r"], 1.0, y - 0.02)
	N.rings(kit, p_, x, z, w["r"], y + 0.03, g, tile=0.68, thick=0.1)
	# a ring of green stone let into the paving
	for k in range(26):
		a0, a1 = math.tau * (k + 0.06) / 26, math.tau * (k + 0.94) / 26
		N.slab(kit, p_, "inlay", [(x + math.cos(a) * q, z + math.sin(a) * q) for a, q in ((a0, 2.62), (a1, 2.62), (a1, 2.86), (a0, 2.86))], y + 0.045, 0.08, g, lift=0.004)

	def gap(px, pz):
		return road_near(px, pz)[0] < 0.1
	rim(p_, x, z, w["r"], 1.0, y, g, lambda a, b: max(GROUND.at(a, b), SEA) - 0.3, skip=gap)


def west():
	reset(710)
	part("west")
	build_west("west", random.Random(710))
	build_objects()
	colorize(ao=True, ao_dist=0.5, ao_rays=9, ao_k=0.75)
	export_raw("west_platform")


def pad(platform=False):
	"""a gun platform: a round drum of masonry, chunky kerb stones round a floor of ringed slabs. The brass ring is added by the game"""
	reset(240 + platform)
	g = random.Random(240 + platform)
	part("pad")
	if platform:
		N.rings(kit, "pad", 0, 0, 2.3, 0.21, g, tile=0.6, thick=0.12)
	else:
		top = 0.36
		bed("pad", 0, 0, 1.12, 1.0, top - 0.04)
		N.rings(kit, "pad", 0, 0, 1.1, top, g, tile=0.46, thick=0.1)
		rim("pad", 0, 0, 1.08, 1.0, top, g, lambda x, z: -0.75, blk=0.44, h=0.05, w=0.32)
	build_objects()
	colorize(ao=True, ao_dist=0.45, ao_rays=12, ao_k=0.8)
	export_raw("pad_platform" if platform else "pad")


# ------------------------------------------------------------------ the dock
# where the steps are: from (x, height) to (x, height), how many
FLIGHTS = [(10.35, 1.1, 9.0, 2.2, 5), (7.4, 2.2, 5.1, 3.2, 5)]


def step_top(x, z, pad=0.0):
	"""the height of the steps at a spot, or None where there are none"""
	if abs(z - D["dock"]["z"]) > 1.45 + pad:
		return None
	for (x0, y0, x1, y1, n) in FLIGHTS:
		if x1 - pad <= x <= x0 + pad:
			return y0 + (y1 - y0) * max(0.0, min(1.0, (x0 - x) / (x0 - x1)))
	return None


def build_dock(p_, g):
	k = D["dock"]
	y, z, x = k["y"], k["z"], k["x1"]
	while x < k["x0"]:
		w = g.uniform(0.27, 0.35)
		box(p_, "wood", (w * 0.93, g.uniform(2.25, 2.45), 0.11), G(x + w / 2, y + g.uniform(-0.02, 0.02), z + g.uniform(-0.05, 0.05)),
			(g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-1.5, 1.5)), bevel=0.022, tint=g.uniform(0.72, 1.18))
		x += w
	for xx in (8.4, 10.4, 12.4, 14.4, 15.9):
		for zz in (z - 1.2, z + 1.2):
			cyl(p_, "wood_dark", 0.17, y - SEA + 0.62, G(xx, SEA - 0.2, zz), r2=0.15, n=9, tint=g.uniform(0.85, 1.15))
			cyl(p_, "wood", 0.155, 0.04, G(xx, y + 0.42, zz), n=9)
			torus(p_, "rope", 0.18, 0.035, G(xx, y - 0.28, zz), seg=12, segr=4)
			torus(p_, "rope", 0.18, 0.035, G(xx, y - 0.2, zz), seg=12, segr=4)
			barnacles(p_, tuple(G(xx, -0.05, zz) + Vector((0.12, 0, 0))), 4, 0.035, 0.09)
	for zz in (z - 1.15, z + 1.15):
		box(p_, "wood_dark", (k["x0"] - k["x1"], 0.16, 0.2), G((k["x0"] + k["x1"]) / 2, y - 0.14, zz), bevel=0.025)
	for i in range(4):
		x0 = 8.4 + i * 2.0
		tube(p_, "wood_dark", [G(x0, y - 0.3, z + 1.2), G(x0 + 1.9, SEA + 0.9, z + 1.2)], 0.06, n=5)
	# broad stone steps, from the planks up to the Navigator's ledge and from the ledge up to the plaza
	for (x0, y0, x1, y1, steps) in FLIGHTS:
		run = (x0 - x1) / steps
		for i in range(steps):
			sy = y0 + (y1 - y0) * (i + 1) / steps
			sx = x0 - run * (i + 0.5)
			u = -1.1
			while u < 1.05:
				w = g.uniform(0.55, 0.85)
				w = 1.1 - u if 1.1 - (u + w) < 0.35 else w
				box(p_, "flag", (run + 0.05, w * 0.96, 0.26), G(sx, sy - 0.13, z + u + w / 2), (g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-1.5, 1.5)), bevel=0.035, tint=g.uniform(0.86, 1.1))
				u += w
			low = min(GROUND.at(sx, z - 1.3), GROUND.at(sx, z), GROUND.at(sx, z + 1.3), y0) - 0.5
			if sy - 0.25 - low > 0.1:
				box(p_, "wall", (run + 0.02, 2.2, sy - 0.25 - low), G(sx, (sy - 0.25 + low) / 2, z), bevel=0.02, tint=0.8)
			for sd in (-1, 1):
				if sd > 0 or sx < 8.0 or sy < 1.8:      # the gangway comes down over the last of them
					box(p_, "kerb", (run + 0.04, 0.34, 0.52), G(sx, sy + 0.06, z + sd * 1.26), (g.uniform(-2, 2), g.uniform(-2, 2), g.uniform(-2, 2)), bevel=0.05, tint=g.uniform(0.86, 1.1))
				yy = sy - 0.18
				while yy > max(GROUND.at(sx, z + sd * 1.45), SEA) - 0.2:
					box(p_, "wall", (run + 0.02, 0.34, 0.3), G(sx, yy - 0.15, z + sd * 1.25), (g.uniform(-1.5, 1.5), 0, g.uniform(-2, 2)), bevel=0.04, tint=g.uniform(0.78, 1.1))
					yy -= 0.31


def dock():
	reset(720)
	part("dock")
	build_dock("dock", random.Random(720))
	build_objects()
	colorize(ao=True, ao_dist=0.45, ao_rays=9, ao_k=0.75)
	export_raw("dock")


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	a = "all" in which or "home" in which
	if a or "road" in which:
		for i in range(len(ROADS)):
			if ROADS[i][2] in which or not any(q[2] in which for q in ROADS):
				road(i)
	if a or "plaza" in which:
		plaza()
	if a or "west" in which:
		west()
	if a or "pads" in which:
		pad(False)
		pad(True)
	if a or "dock" in which:
		dock()
	if a or "island" in which:
		home("fast" in which)
