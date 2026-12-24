"""The creatures of chapter 3, from the design sheets: the Stormwing, the Saltback, the Mist Buoy, the Ragwing Manta, the Gravesail Eel, the
Anchor Squid, and the Hollow Light, the manta that carries a dead lighthouse. No lamp on any of them is lit: what glows is what is wrong with them.
Front = -Y, feet on the ground; flyers hang at the height they are modelled at."""
from kit import *
import kit
import critter
from critter import *
from creatures import crab_walk_spec
from towers import beam, bolt, wave, lashing, around, star
from towers2 import anchor
from deep import dead_lantern, ribbons, buoy_ball, stalk, net_orb

kit.PAL.update({
	"driftwood_grey": ((0.300, 0.245, 0.195), 0.92, 0.0, None, 0, 0.0),
	"smoke":      ((0.062, 0.066, 0.125), 0.95, 0.0, (0.10, 0.06, 0.20), 0.22, 0.0),
	"smoke_pale": ((0.120, 0.120, 0.200), 0.95, 0.0, (0.12, 0.08, 0.22), 0.25, 0.0),
	"wisp":       ((0.420, 0.230, 0.700), 0.60, 0.0, (0.46, 0.18, 1.00), 1.15, 0.0),
	"vein":       ((0.550, 0.220, 0.900), 0.30, 0.0, (0.58, 0.15, 1.00), 2.60, 0.0),
	"shell_salt": ((0.150, 0.118, 0.172), 0.60, 0.0, None, 0, 0.0),
	"shell_plum": ((0.215, 0.120, 0.235), 0.60, 0.0, None, 0, 0.0),
	"shell_bone": ((0.520, 0.440, 0.360), 0.60, 0.0, None, 0, 0.0),
	"coral_violet": ((0.300, 0.105, 0.400), 0.70, 0.0, None, 0, 0.0),
	"bone_grey":  ((0.400, 0.345, 0.285), 0.85, 0.0, None, 0, 0.0),
	"sail_rag":   ((0.078, 0.066, 0.092), 0.95, 0.0, None, 0, 0.0),
	"sail_torn":  ((0.560, 0.500, 0.400), 0.95, 0.0, None, 0, 0.0),
	"hide":       ((0.120, 0.140, 0.200), 0.45, 0.0, None, 0, 0.0),
	"hide_pale":  ((0.200, 0.235, 0.300), 0.45, 0.0, None, 0, 0.0),
	"gloam":      ((0.130, 0.560, 0.530), 0.35, 0.0, (0.06, 0.74, 0.66), 0.80, 0.0),
	"gloam_dim":  ((0.110, 0.400, 0.400), 0.30, 0.0, (0.04, 0.42, 0.40), 0.38, 0.0),
	"gloam_eye":  ((0.600, 1.000, 0.950), 0.10, 0.0, (0.30, 1.00, 0.90), 1.70, 0.0),
	"eel_deep":   ((0.045, 0.130, 0.150), 0.30, 0.0, (0.02, 0.20, 0.21), 0.35, 0.0),
	"ink":        ((0.062, 0.045, 0.100), 0.72, 0.0, None, 0, 0.0),
	"ink_pale":   ((0.150, 0.095, 0.205), 0.85, 0.0, None, 0, 0.0),
	"sucker":     ((0.560, 0.430, 0.480), 0.50, 0.0, None, 0, 0.0),
	"glass_dead": ((0.300, 0.370, 0.380), 0.15, 0.2, None, 0, 0.0),
})


def membrane(pn, h0, e0, h1, e1, mats=("wing", "wing_mark"), holes=(), sag_=0.10, hollow=0.20, ragged=0.03, nu=9, nv=6, seed=0.0, mark=(0.30, 0.86, 0.45, 15)):
	"""cloth between two ribs h->e, sagging, with a hollow ragged hem and holes torn in it. Both sides are real faces"""
	h0, e0, h1, e1 = V(h0), V(e0), V(h1), V(e1)
	off = V(seed * 3.1, seed * 1.7, seed)
	for mat in mats:
		bm = bmesh.new()
		grid = {}

		def at(i, j):
			if (i, j) not in grid:
				u, v = i / nu, j / nv
				bow = math.sin(math.pi * v)
				u2 = u * (1 - hollow * bow) + (ragged * noise.noise(V(v * 11, u * 3, off.x)) * 1.6 if i >= nu - 1 else 0)
				q = h0.lerp(e0, u2).lerp(h1.lerp(e1, u2), v)
				grid[(i, j)] = bm.verts.new(q - V(0, 0, sag_ * bow * math.sin(math.pi * min(1, u * 1.1))) + noise.noise_vector(q * 5 + off) * 0.012)
			return grid[(i, j)]
		fs = []
		for i in range(nu):
			for j in range(nv):
				u, v = (i + 0.5) / nu, (j + 0.5) / nv
				q = h0.lerp(e0, u).lerp(h1.lerp(e1, u), v)
				if any((u - hu) ** 2 / 0.010 + (v - hv) ** 2 / 0.045 < 1 for hu, hv in holes):
					continue
				if len(mats) > 1:
					w = math.sin(q.length * mark[3] + 2.2 * noise.noise(q * 2.4 + off) * 3)
					if (mark[0] < u < mark[1] and w > mark[2]) != (mat == mats[1]):
						continue
				fs.append(bm.faces.new((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))))
		if not fs:
			bm.free()
			continue
		dup = bmesh.ops.duplicate(bm, geom=fs + list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}))
		bmesh.ops.reverse_faces(bm, faces=[g_ for g_ in dup["geom"] if isinstance(g_, bmesh.types.BMFace)])
		kit._put(pn, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.92, 1.05), True)


def shard(p, a, b, w, th=0.05, mat="driftwood_grey", up=(0, 0, 1), jag=0.06, point=0.25):
	"""a splintered plank, broad at one end and sharp at the other"""
	a, b = V(a), V(b)
	slab(p, mat, [a, a.lerp(b, 0.35), a.lerp(b, 0.7), b], up, [w * 0.85, w, w * 0.72, w * point], th, jag, rnd(0.75, 1.15))


def band(p, c, d, r, mat="brass_dull", w=0.045):
	"""a riveted brass hoop round an arm at c, across the direction d"""
	c, d = V(c), V(d).normalized()
	M = d.to_track_quat('Z', 'Y').to_matrix()
	lathe(p, mat, [(r, -w), (r + 0.022, -w), (r + 0.026, 0.0), (r + 0.022, w), (r, w)], c, n=12, rot=M, smooth=False)
	for k in range(4):
		a = k * math.pi / 2 + 0.4
		sphere(p, "brass", 0.016, c + M @ V(math.cos(a) * (r + 0.03), math.sin(a) * (r + 0.03), 0), seg=5, rings=4)


def wisps(p, a, n, L, back=(0, 1, 0.1), w=0.07, mat="wisp", spread=0.3):
	"""curls of violet streaming off something"""
	a, back = V(a), V(back).normalized()
	for k in range(n):
		s = V(rnd(-1, 1), rnd(-0.3, 0.3), rnd(-0.6, 1)) * spread
		ph, q = rnd(0, 6), rnd(0.7, 1.25)
		pts = [a + s * (0.4 + t) + back * L * q * t + V(math.sin(t * 5 + ph) * 0.10, 0, math.cos(t * 4.3 + ph) * 0.10) * (0.3 + t) for t in [i / 8 for i in range(9)]]
		leaf(p, mat, pts, w * rnd(0.7, 1.3), (1, 0, 0.3), rnd(-1, 1), rnd(0.8, 1.2))


def billow(p, c, r, puff=0.09, size=0.16, mat="smoke", seed=0.0, sub=4):
	"""storm cloud in the shape of an egg: one skin, rolling in and out in puffs about "size" across"""
	c, r = V(c), V(r)
	bm = bmesh.new()
	bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
	off = V(seed * 7.3, seed * 3.1, seed)
	for v in bm.verts:
		q = V(v.co.x * r.x, v.co.y * r.y, v.co.z * r.z)
		w = q / size + off + noise.noise_vector(q / size * 0.6 + off) * 0.5
		k = (1 - abs(noise.noise(w)) * 2.4) * 0.75 + (1 - abs(noise.noise(w * 2.1)) * 2.4) * 0.30
		v.co = c + q + v.co.normalized() * (k - 0.45) * puff
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, True)


def talon(p, a, d, L, r, mat="bone_grey"):
	a, d = V(a), V(d)
	tusk(p, bez(a, a + d * L * 0.6 + V(0, 0, L * 0.16), a + d * L - V(0, 0, L * 0.42), 5), r, mat, "shell_bone", 0.45, 6)


# ------------------------------------------------------------------ Stormwing
def stormwing():
	"""a bird of driftwood and torn sails with a storm for a body: it circles, then it dives"""
	reset(400)
	part("root")
	part("body", "root", (0, 0, 1.0))
	b = "body"
	z = 1.0
	# the storm that holds it together
	billow(b, (0, -0.06, z - 0.01), (0.25, 0.50, 0.23), 0.12, 0.17)
	billow(b, (0, -0.50, z + 0.14), (0.17, 0.24, 0.16), 0.08, 0.13, seed=2.0, sub=3)
	billow(b, (0, 0.34, z + 0.00), (0.15, 0.24, 0.12), 0.09, 0.13, "smoke_pale", 3.0, 3)
	wisps(b, (0, -0.25, z + 0.20), 5, 0.80, (0, 1, 0.10), 0.042, spread=0.20)
	wisps(b, (0, 0.10, z - 0.06), 4, 0.70, (0, 1, -0.15), 0.045, spread=0.22)
	# keel, ribs and breast plates
	slab(b, "driftwood_grey", [V(0, -0.40, z + 0.20), V(0, -0.05, z + 0.24), V(0, 0.38, z + 0.14)], (0, 0, 1), [0.13, 0.17, 0.09], 0.055, 0.04, 0.95)
	for k in range(5):
		y = -0.30 + 0.14 * k
		for sx in (-1, 1):
			slab(b, "plank_teal" if k % 2 else "driftwood_grey", bez(V(sx * 0.06, y, z + 0.23), V(sx * 0.31, y + 0.02, z + 0.12), V(sx * 0.17, y + 0.05, z - 0.16), 4), (sx, 0, 0.5), [0.10, 0.12, 0.11, 0.09, 0.05], 0.03, 0.03)
	for k in range(3):
		slab(b, "shell_teal", [V((k - 1) * 0.13, -0.42, z + 0.02), V((k - 1) * 0.12, -0.46, z - 0.10), V((k - 1) * 0.09, -0.36, z - 0.22)], (0, -1, 0), [0.13, 0.13, 0.05], 0.035, 0.02)
	barn_patch(b, Dome((0, 0.2, z), (0.26, 0.4, 0.26)), (0.6, 0.4, 0.7), 5, 0.055, 0.12)
	# neck and the driftwood skull
	h = V(0, -0.80, z + 0.20)
	for k in range(5):
		a = (k - 2) * 0.62
		shard(b, V(math.sin(a) * 0.09, -0.50, z + 0.14 + math.cos(a) * 0.10), h + V(math.sin(a) * 0.10, 0.02, math.cos(a) * 0.085), 0.10, 0.04, "driftwood_grey", (math.sin(a), 0, math.cos(a)))
	sphere(b, "smoke", 0.115, h + V(0, 0.02, 0), scale=(0.95, 1.15, 0.9), seg=12, rings=8)
	for sx in (-1, 1):
		slab(b, "driftwood_grey", [h + V(sx * 0.035, 0.22, 0.13), h + V(sx * 0.065, 0.02, 0.135), h + V(sx * 0.050, -0.17, 0.085), h + V(sx * 0.018, -0.36, 0.03)], (sx * 0.35, -0.2, 1), [0.09, 0.13, 0.10, 0.045], 0.045, 0.03, 1.05)
		slab(b, "driftwood_grey", [h + V(sx * 0.115, 0.10, 0.02), h + V(sx * 0.105, -0.06, -0.035), h + V(sx * 0.055, -0.24, -0.02)], (sx, -0.2, 0.1), [0.07, 0.085, 0.045], 0.035, 0.02, 0.9)
		sphere(b, "eye", 1.0, h + V(sx * 0.098, -0.075, 0.045), scale=(0.040, 0.062, 0.044), seg=10, rings=7)
		slab(b, "driftwood_grey", [h + V(sx * 0.10, 0.02, 0.105), h + V(sx * 0.125, -0.09, 0.090), h + V(sx * 0.075, -0.19, 0.055)], (sx * 0.8, 0, 1), [0.03, 0.05, 0.02], 0.028, 0.01, 0.8)
	for k in range(5):
		a = h + V((k - 2) * 0.045, 0.06, 0.12)
		shard(b, a, a + V((k - 2) * 0.10, 0.42 + 0.10 * (k % 2), 0.20 + 0.07 * (2 - abs(k - 2))), 0.075, 0.032, "driftwood_grey", (0, -0.4, 1), 0.03, 0.10)
	tube(b, "bone_grey", [h + V(0, -0.20, 0.055), h + V(0, -0.36, 0.045), h + V(0, -0.47, -0.02), h + V(0, -0.495, -0.115), h + V(0, -0.47, -0.17)], [0.062, 0.050, 0.038, 0.020, 0.003], n=8)
	tube(b, "bone_grey", [h + V(0, -0.14, -0.055), h + V(0, -0.30, -0.055), h + V(0, -0.385, -0.085)], [0.040, 0.026, 0.004], n=7, tint=0.8)
	wisps(b, h + V(0.11, -0.05, 0.05), 2, 0.55, (0.2, 1, 0.25), 0.040, spread=0.05)
	wisps(b, h + V(-0.11, -0.05, 0.05), 2, 0.55, (-0.2, 1, 0.25), 0.040, spread=0.05)
	# brass collar and the lantern with nothing in it
	torus(b, "brass_dull", 0.185, 0.030, (0, -0.47, z + 0.10), rot=(66, 0, 0), seg=22, segr=6)
	for k in range(7):
		a = -math.pi / 2 + (k - 3) * 0.33
		slab(b, "shell_teal" if k % 2 else "brass_old", [V(math.cos(a) * 0.18, -0.50, z + 0.08 + math.sin(a) * 0.17), V(math.cos(a) * 0.25, -0.50, z + 0.07 + math.sin(a) * 0.27)], (0, -1, 0), [0.07, 0.03], 0.022, 0.0)
	chain(b, [V(0.02, -0.55, z - 0.06), V(0.03, -0.57, z - 0.20)], 0.028, 0.009, "brass_old")
	dead_lantern(b, V(0.03, -0.57, z - 0.17), 1.05, "glass_dead")
	# tail: three rags on driftwood spines
	for k in range(3):
		x = (k - 1)
		a, e = V(x * 0.08, 0.30, z + 0.05), V(x * 0.34, 1.12 - 0.12 * abs(x), z - 0.10)
		shard(b, a, a.lerp(e, 0.75), 0.075, 0.035, "driftwood_grey", (0, 0, 1), 0.03, 0.2)
		membrane(b, a, e, a + V(0.12 * (1 if x >= 0 else -1), 0.06, 0), e + V(0.24 * (1 if x >= 0 else -1), 0.10, -0.05), holes=((0.7, 0.5),), sag_=0.04, nu=8, nv=4, seed=k + 1)
		leaf(b, "wing", [e.lerp(a, 0.3) + V(x * 0.05 * t, 0.62 * t, -0.18 * t * t) for t in [i / 6 for i in range(7)]], 0.10, (1, 0, 0.1), 0.5)
	leaf(b, "kelp", [V(0.16 + 0.03 * math.sin(t * 6), 0.12 + 0.55 * t, z + 0.02 - 0.35 * t) for t in [i / 7 for i in range(8)]], 0.075, (1, 0, 0), 0.8)
	leaf(b, "plank_teal", [V(-0.18 - 0.05 * t, 0.10 + 0.70 * t, z - 0.02 - 0.16 * t + 0.05 * math.sin(t * 7)) for t in [i / 7 for i in range(8)]], 0.075, (1, 0, 0.2), 0.9)
	# legs, held back in flight and thrown forward in the dive
	for side in (-1, 1):
		ln = "leg_" + ("L" if side < 0 else "R")
		hip = V(side * 0.13, 0.04, z - 0.15)
		part(ln, "body", hip)
		kn, an = hip + V(side * 0.05, 0.10, -0.17), hip + V(side * 0.06, 0.02, -0.40)
		tube(ln, "driftwood_grey", [hip + V(0, 0, 0.06), kn, an], [0.075, 0.056, 0.042], n=7)
		shard(ln, hip + V(side * 0.03, -0.03, 0.05), kn + V(side * 0.03, 0.02, -0.03), 0.09, 0.035, "driftwood_grey", (side, -0.4, 0))
		band(ln, kn.lerp(an, 0.35), an - kn, 0.052, w=0.028)
		for j in range(3):
			torus(ln, "rope", 0.050, 0.013, kn.lerp(an, 0.68 + 0.09 * j), rot=(8, 6, 0), seg=10, segr=4)
		for a in (-0.65, 0.0, 0.65, math.pi):
			talon(ln, an, V(math.sin(a), -math.cos(a), 0.05), 0.24 if a < 3 else 0.17, 0.033)
	# wings: bundles of broken spars with a sail lashed under them
	for side in (-1, 1):
		wn, tn = ("wing_L", "tip_L") if side < 0 else ("wing_R", "tip_R")
		sh = V(side * 0.15, -0.26, z + 0.16)
		part(wn, "body", sh)
		def W(x, y, zz, side=side):
			return V(side * x, y, z + zz)
		el, wr = W(0.62, -0.40, 0.38), W(1.02, -0.56, 0.30)
		part(tn, wn, el)
		tips = [W(1.92, -0.46, 0.08), W(1.84, -0.10, 0.02), W(1.60, 0.34, -0.06), W(1.16, 0.62, -0.08)]
		root = [(W(0.62, -0.38, 0.35), W(0.80, 0.70, -0.06)), (W(0.34, -0.32, 0.26), W(0.36, 0.52, -0.02))]
		for dx, m, k in ((0.0, "driftwood_grey", 1.0), (0.05, "plank_teal", 0.8), (-0.05, "driftwood_grey", 0.75)):
			o = V(0, dx, 0.03 * k)
			slab(wn, m, [sh + o, sh.lerp(el, 0.5) + o + V(0, 0, 0.05), el + o], (0, dx * 6, 1), [0.10 * k, 0.12 * k, 0.09 * k], 0.055, 0.05)
			slab(tn, m, [el + o - (wr - el) * 0.15, wr + o, wr.lerp(tips[0], 0.55) + o], (0, dx * 6, 1), [0.10 * k, 0.11 * k, 0.06 * k], 0.05, 0.06)
		for q, d in ((sh.lerp(el, 0.25), el - sh), (sh.lerp(el, 0.82), el - sh)):
			band(wn, q + V(0, 0, 0.05), d, 0.075)
		for q, d in ((wr, tips[0] - el), (wr.lerp(tips[0], 0.40), tips[0] - wr)):
			band(tn, q + V(0, 0, 0.04), d, 0.068)
		# splinters standing out at the wrist
		for j, (dx, dy, dz) in enumerate(((0.34, -0.26, 0.20), (0.20, -0.30, 0.08), (0.46, -0.10, 0.24))):
			shard(tn, wr + V(0, 0, 0.03), wr + V(side * dx, dy, dz), 0.085, 0.04, "driftwood_grey", (0, 0, 1), 0.03, 0.08)
		for j, q in enumerate(tips):
			a = wr if j < 3 else el
			tube(tn, "driftwood_grey", [a + V(0, 0, 0.02), a.lerp(q, 0.5) + V(0, 0, 0.05), q], [0.042, 0.032, 0.010], n=5, tint=rnd(0.8, 1.1))
			if j in (1, 3):
				band(tn, a.lerp(q, 0.55) + V(0, 0, 0.05), q - a, 0.036, w=0.02)
		ribs = [(wr, tips[0]), (wr, tips[1]), (wr, tips[2]), (el, tips[3]), root[0], root[1]]
		hol = [((0.66, 0.5),), ((0.80, 0.3),), ((0.52, 0.62), (0.80, 0.2)), (), ((0.60, 0.45),)]
		for i in range(5):
			pn = tn if i < 3 else wn
			membrane(pn, ribs[i][0], ribs[i][1], ribs[i + 1][0], ribs[i + 1][1], holes=hol[i], sag_=0.10, hollow=0.24, ragged=0.05, seed=i + side * 7)
		tube(wn, "driftwood_grey", [root[0][0], root[0][0].lerp(root[0][1], 0.5) + V(0, 0, 0.04), root[0][1]], [0.040, 0.030, 0.010], n=5)
		tube(wn, "rope", [root[1][0], root[1][0].lerp(root[1][1], 0.5) + V(0, 0, -0.03), root[1][1]], [0.016] * 3, n=4)
		# rags and rope hanging from it
		for q, o in ((tips[1], tips[2]), (tips[2], tips[3]), (tips[3], root[0][1])):
			q = q.lerp(o, 0.35).lerp(el, 0.16)
			leaf(tn, "wing", [q + V(side * 0.03 * math.sin(t * 5), 0.42 * t, -0.16 * t) for t in [i / 6 for i in range(7)]], 0.065, (1, 0.2, 0), 0.9, 0.85)
		rope(wn, sag(sh.lerp(el, 0.30) + V(0, 0.05, 0.0), root[0][0].lerp(root[0][1], 0.35), 0.10), 0.014)
		rope(tn, sag(wr + V(0, 0.04, 0.02), wr.lerp(tips[2], 0.45), 0.10), 0.014)
		rope(tn, sag(wr.lerp(tips[2], 0.45), el.lerp(tips[3], 0.40), 0.08), 0.014)
		barn_patch(wn, Dome(sh.lerp(el, 0.62), (0.09, 0.09, 0.09)), (0, -0.2, 1), 4, 0.045, 0.10)
		wisps(wn, sh.lerp(el, 0.4) - V(0, 0, 0.04), 2, 0.55, (side * 0.3, 1, -0.05), 0.040, spread=0.12)
	build_objects()
	def flap(k, base=0.0, bend_=1.0):
		return {
			"wing_L": lambda ph: (None, (S(ph, 5, 0.2), S(ph, k) - base, 0), None), "wing_R": lambda ph: (None, (S(ph, 5, 0.2), -S(ph, k) + base, 0), None),
			"tip_L": lambda ph: (None, (0, S(ph, k * 0.6 * bend_, -0.14), 0), None), "tip_R": lambda ph: (None, (0, -S(ph, k * 0.6 * bend_, -0.14), 0), None),
			"body": lambda ph: ((0, 0, C(ph, 0.07 * k / 26)), (S(ph, 4), 0, 0), None),
			"leg_L": lambda ph: (None, (52 + S(ph, 4), 0, 0), None), "leg_R": lambda ph: (None, (52 + S(ph, 4, 0.1), 0, 0), None),
		}
	dive = {
		"wing_L": lambda ph: (None, (-6, 20 + S(ph * 3, 3), 34), None), "wing_R": lambda ph: (None, (-6, -20 - S(ph * 3, 3), -34), None),
		"tip_L": lambda ph: (None, (0, 6, 30), None), "tip_R": lambda ph: (None, (0, -6, -30), None),
		"body": lambda ph: (None, (34 + S(ph * 2, 2), 0, 0), None),
		"leg_L": lambda ph: (None, (-58 + S(ph * 3, 6), 0, 0), None), "leg_R": lambda ph: (None, (-58 - S(ph * 3, 6), 0, 0), None),
	}
	anims({"fly": (16, flap(27, 2)), "walk": (16, flap(27, 2)), "idle": (20, flap(24, 2)), "dive": (12, dive)})
	export("stormwing", ao_dist=0.25)


# ------------------------------------------------------------------ Saltback
def saltback():
	"""a crab as heavy as the anchor that is rusted into its back: nothing slows it down"""
	reset(401)
	part("root")
	part("body", "root", (0, 0, 0.98))
	b = "body"
	c = V(0, 0.05, 0.96)
	# light in the cracks: a glowing core under plates that do not quite meet
	sphere(b, "vein", 1.0, c, scale=(1.015, 0.815, 0.455), seg=26, rings=14)
	sh = Dome(c, (1.12, 0.90, 0.54))
	cracked(b, sh, 22, [("shell_salt", 3), ("shell_plum", 1.4)], thick=0.10, gap=0.026, sub=3, rough=0.035, warp=0.45)
	for q0, q1, lift, n, a0, mats in ((0.70, 1.10, 0.12, 13, 6, ("shell_teal", "shell_salt")), (0.36, 0.76, 0.08, 8, 20, ("shell_salt", "shell_plum"))):
		for k in range(n):
			if n == 13 and k in (9, 10):
				continue
			a = a0 + k * 360 / n
			scale_plate(b, sh, a - 175 / n, a + 175 / n, q0, q1 + rnd(-0.03, 0.09), lift, mats[k % 2], "shell_bone" if n == 13 else None, 0.022, 0.09, th=0.07)
	# the face: dark behind everything, a brow, the eyes under it and a mouth like a stone wall
	sphere(b, "shell_dark", 1.0, (0, -0.60, 0.94), scale=(0.72, 0.36, 0.34), seg=16, rings=10, tint=0.4)
	slab(b, "shell_salt", [V(0, -0.35, 1.52), V(0, -0.72, 1.36), V(0, -1.00, 1.10)], (0, -0.5, 1), [0.50, 0.46, 0.14], 0.11, 0.04)
	for sx in (-1, 1):
		slab(b, "shell_plum", [V(sx * 0.10, -0.93, 1.22), V(sx * 0.42, -0.86, 1.32), V(sx * 0.80, -0.58, 1.24)], (0, -0.7, 1), [0.14, 0.26, 0.16], 0.10, 0.03)
		sphere(b, "shell_dark", 1.0, (sx * 0.36, -0.80, 1.06), scale=(0.24, 0.15, 0.14), seg=12, rings=8, tint=0.35)
		sphere(b, "eye", 1.0, (sx * 0.36, -0.915, 1.085), scale=(0.150, 0.055, 0.080), rot=(0, sx * -20, 0), seg=12, rings=8)
	for i in range(8):
		x = (i - 3.5) * 0.115
		slab(b, "shell_bone", [V(x, -0.90 + 0.09 * abs(x), 0.94), V(x * 0.98, -0.99 + 0.10 * abs(x), 0.82), V(x * 0.86, -0.92, 0.66)], (0, -1, 0.1), [0.12, 0.125, 0.07], 0.09, 0.02)
	# the anchor, driven in from behind and lashed down
	n0 = len(P(b).chunks)
	oc = [V(math.cos(k * math.pi / 4 + 0.39), math.sin(k * math.pi / 4 + 0.39), 0) for k in range(8)]
	poly_prism(b, "shell_teal", [(q.x * 0.155, q.y * 0.155) for q in oc], 2.05, (0, 0, -0.10), bevel=0.02)
	for z_, r in ((0.55, 0.175), (1.55, 0.185), (1.90, 0.20)):
		lathe(b, "brass_dull", [(r - 0.02, -0.05), (r, -0.05), (r + 0.015, 0), (r, 0.05), (r - 0.02, 0.05)], (0, 0, z_), n=8, rot=(0, 0, 22.5), smooth=False)
	torus(b, "shell_teal", 0.29, 0.085, (0, 0, 2.22), rot=(90, 0, 0), seg=22, segr=8)
	torus(b, "brass_dull", 0.29, 0.030, (0, -0.075, 2.22), rot=(90, 0, 0), seg=22, segr=5)
	for sx in (-1, 1):
		arm = bez(V(0, 0, -0.10), V(sx * 0.62, 0, -0.16), V(sx * 0.98, 0, 0.52), 8)
		tube(b, "shell_teal", arm, [0.20, 0.19, 0.18, 0.165, 0.15, 0.135, 0.12, 0.10, 0.07], n=8, smooth=False)
		poly_prism(b, "shell_teal", [(-0.30, -0.10), (0.05, -0.18), (0.30, 0.0), (0.05, 0.18), (-0.30, 0.10)], 0.07, V(sx * 0.93, -0.035, 0.44), rot=(90, 0, 0) if sx > 0 else (90, 0, 180), bevel=0.015)
		tusk(b, [V(sx * 0.94, 0, 0.42), V(sx * 1.05, 0, 0.66), V(sx * 1.02, 0, 0.94)], 0.13, "shell_teal", "shell_bone", 0.3, 6)
	tilt(b, n0, (-0.34, 0.30, 1.22), (-34, 38, -18))
	# lashings from the shank down over the shell
	M = Euler((math.radians(-34), math.radians(38), math.radians(-18))).to_matrix()
	at = lambda z_: V(-0.34, 0.30, 1.22) + M @ V(0, 0, z_)
	for z_, n in ((0.32, 4), (1.10, 3), (1.75, 3)):
		lashing(b, at(z_), M @ V(0, 0, 1), 0.19, n, 0.036)
	for z_, ends in ((0.34, ((0.72, -0.44), (-0.90, -0.10))), (1.12, ((0.86, 0.10), (0.42, 0.62)))):
		for ex, ey in ends:
			q, _ = sh.top(ex * 0.92, ey * 0.92, 0.10)
			rope(b, bez(at(z_), (at(z_) + q) / 2 + V(0, 0, 0.26), q, 8), 0.034)
	tip = at(2.22)
	chain(b, [tip + V(0.10, -0.05, -0.25), tip + V(0.26, -0.10, -0.50), tip + V(0.30, -0.12, -0.72)], 0.050, 0.016, "bronze")
	dead_lantern(b, tip + V(0.30, -0.12, -0.66), 1.75, "glass_dead")
	weed(b, tip + V(0.30, -0.12, -1.28), 0.35, 3, (0, 0, 0), 0.09)
	# what has grown on it
	for q, s in ((V(-0.72, -0.30, 1.30), 0.40), (V(0.70, 0.35, 1.28), 0.42), (V(-0.10, 0.72, 1.26), 0.36), (V(0.36, -0.10, 1.52), 0.30)):
		coral_fan(b, q, (q.x * 0.6, q.y * 0.5, 1), s, "coral_violet", 6)
	barn_patch(b, Dome(c, (1.14, 0.92, 0.60)), (-0.50, -0.42, 1), 9, 0.125, 0.26)
	barn_patch(b, Dome(c, (1.14, 0.92, 0.60)), (0.55, 0.30, 1), 6, 0.10, 0.2)
	star(b, sh.u((-0.62, -0.78, 0.42), 1.20), (-0.62, -0.78, 0.42), 0.19, 0.3)
	star(b, sh.u((-0.95, -0.35, 0.32), 1.20), (-0.95, -0.35, 0.32), 0.12, 0.9)
	for sx in (-1, 1):
		weed(b, (sx * 0.78, -0.52, 1.10), 0.62, 4, (sx * 0.12, -0.12, 0), 0.15)
		weed(b, (sx * 0.95, 0.30, 1.05), 0.55, 3, (sx * 0.16, 0.06, 0), 0.14)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((0, 1.22, 0.175), (27, 1.24, 0.17), (54, 1.14, 0.155))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.76, -0.12 + i * 0.30, 0.90), side, ang, reach, r, 0.42, mats=("shell_plum", "shell_teal"), rim="shell_bone")
			legs.append((nm, side, out))
	claws = []
	for side, s in ((-1, 1.22), (1, 1.02)):
		cn = "claw_" + ("L" if side < 0 else "R")
		pincer(cn, "body", (side * 0.72, -0.60, 0.92), (side * 0.98, -1.14, 0.68), side, s, yaw=side * -10, tilt=-4, mats=("shell_plum", "shell_teal"), rim="shell_bone", teeth=5, armour=20, seg=12, core="vein")
		claws.append((cn, side))
	build_objects()
	anims(crab_walk_spec("saltback", legs, claws, bob=0.05, step=12, lift=13), n=16)
	export("saltback", ao_dist=0.5)


# ------------------------------------------------------------------ the mantas
def ray(p, L, W, H, mats=("hide", "hide_pale", "gloam"), z=0.0, nu=20, nv=46):
	"""the body of a manta: a broad blade with a thick middle, wing tips swept back and down, and light along the front edge.
	L long, W from tip to tip, H thick. Returns at(u, v, side): a point on it, u from nose (0) to tail (1), v from -1 to 1"""
	def edge(v):
		a = abs(v)
		front = -0.40 * L * (1 - a ** 1.6) + 0.10 * L * a ** 2 - 0.05 * L * math.exp(-((a - 0.11) / 0.055) ** 2)
		back = 0.42 * L * (1 - a ** 0.62) + 0.13 * L * a
		return front, max(back, front + 0.012 * L)

	def at(u, v, up=1.0):
		f, bk = edge(v)
		a = abs(v)
		thick = H * (0.10 + 0.90 * max(0.0, 1 - a * 1.35) ** 1.3) * math.sin(math.pi * min(1.0, max(0.0, u)) ** 0.72) ** 0.8
		return V(v * W / 2, f + (bk - f) * u, z + (thick * 0.62 if up > 0 else -thick * 0.38) + 0.16 * H * math.sin(a * 2.6) - 0.62 * H * a ** 2.6)
	for up in (1.0, -1.0):
		for mat in mats:
			bm = bmesh.new()
			g = {}

			def vert(i, j):
				if (i, j) not in g:
					g[(i, j)] = bm.verts.new(at(i / nu, j / nv * 2 - 1, up))
				return g[(i, j)]
			for i in range(nu):
				for j in range(nv):
					u, v = (i + 0.5) / nu, (j + 0.5) / nv * 2 - 1
					q = at(u, v, up)
					if i < 2:
						want = mats[2]
					elif up < 0:
						want = mats[1] if math.sin(v * 46) > 0.1 or u > 0.6 else mats[2]
					else:
						want = mats[0]
					if want != mat:
						continue
					f = [vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)]
					bm.faces.new(f if up < 0 else f[::-1])
			if bm.faces:
				bmesh.ops.recalc_face_normals(bm, faces=[])
				kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.95, 1.05), True)
			else:
				bm.free()
	return at


def bone(p, pts, r, mat="bone_grey", spur=True):
	"""a limb of grey, wind-bleached driftwood that looks like bone, thinning to a point"""
	pts = [V(q) for q in pts]
	n = len(pts)
	tube(p, mat, pts, [r * (1 - 0.86 * (i / (n - 1)) ** 1.4) for i in range(n)], n=7, tint=rnd(0.88, 1.1))
	if spur:
		for i in range(1, n - 1, 2):
			d = (pts[i + 1] - pts[i - 1]).normalized()
			o = V(rnd(-0.4, 0.4), rnd(-1, -0.3), rnd(0.5, 1)).normalized()
			tusk(p, [pts[i], pts[i] + (o + d * 0.5) * r * 1.6, pts[i] + (o + d * 1.4) * r * 2.7], r * 0.42, mat, "shell_bone", 0.5, 5)


def broken_light(p, s=1.0, lean=(0, 0, 0), foot=(0, 0, 0), tall=1.0, bands=None):
	"""a lighthouse that went dark: cracked stone, a brass gallery and a lamp room with the glass knocked in"""
	n0 = len(P(p).chunks)
	h = 0.95 * tall
	rb, rt = 0.50, 0.335
	rows = max(5, int(round(6 * tall)))
	for j in range(rows):
		f0, f1 = j / rows, (j + 1) / rows
		r0, r1 = rb + (rt - rb) * f0, rb + (rt - rb) * f1
		n = 11
		for k in range(n):
			a0 = (k + 0.5 * (j % 2)) * 2 * math.pi / n
			if (j == rows - 1 and k in (2, 3)) or (j == rows - 2 and k == 2) or (j == 1 and k == 9):
				continue                 # stones that have fallen out
			g = 0.045
			m = "stone" if bands is None else bands[(j // 2) % len(bands)]
			pts = [around(r0, a0 + g, h * f0 + 0.012), around(r1, a0 + g, h * f1 - 0.008)]
			mid = a0 + math.pi / n
			w0, w1 = 2 * math.sin(math.pi / n - g / 2) * r0, 2 * math.sin(math.pi / n - g / 2) * r1
			slab(p, m, [around(r0 - 0.10 + rnd(-0.01, 0.012), mid, h * f0 + 0.010), around(r1 - 0.10 + rnd(-0.01, 0.012), mid, h * f1 - 0.006)], around(1, mid, 0), [w0, w1], 0.105, 0.004, rnd(0.78, 1.12))
	lathe(p, "black", [(rb - 0.09, 0.0), (rt - 0.09, h)], n=12, smooth=False)
	# a door and a slit window
	slab(p, "black", [around(rb - 0.02, -math.pi / 2, 0.05), around(rb - 0.055, -math.pi / 2, 0.36)], (0, -1, 0), [0.17, 0.13], 0.03, 0.0)
	slab(p, "black", [around(rt + 0.045, -math.pi / 2 + 0.5, h * 0.62), around(rt + 0.02, -math.pi / 2 + 0.5, h * 0.80)], around(1, -math.pi / 2 + 0.5, 0), [0.10, 0.08], 0.03, 0.0)
	# gallery
	lathe(p, "brass_dull", [(rt - 0.02, h - 0.03), (rt + 0.17, h + 0.02), (rt + 0.18, h + 0.07), (rt - 0.05, h + 0.08)], n=18, smooth=False)
	for k in range(9):
		a = k * 2 * math.pi / 9
		tube(p, "brass_old", [around(rt + 0.15, a, h + 0.06), around(rt + 0.16, a + rnd(-0.05, 0.05), h + 0.27)], 0.014, n=5)
	for z_ in (0.17, 0.27):
		pts = [around(rt + 0.155 + 0.01 * math.sin(k * 1.7), k * 2 * math.pi / 20, h + z_ + 0.012 * math.sin(k * 2.1)) for k in range(19)]
		tube(p, "brass_old", pts, 0.014, n=5)
	# lamp room
	z0 = h + 0.08
	rr, gh = rt * 0.80, 0.40
	N = 8
	for k in range(N):
		a = k * 2 * math.pi / N + 0.2
		tube(p, "brass_dull", [around(rr, a, z0), around(rr, a, z0 + gh)], 0.022, n=5)
		if k in (5, 6):
			continue
		a1 = a + 2 * math.pi / N
		cut_ = (k * 7) % 3
		A, B, C_, D = around(rr - 0.01, a, z0), around(rr - 0.01, a1, z0), around(rr - 0.01, a1, z0 + gh), around(rr - 0.01, a, z0 + gh)
		tri = [(A, B, D), (B, C_, D)] if cut_ == 0 else ([(A, B, A.lerp(D, 0.55)), (D, D.lerp(C_, 0.6), D.lerp(A, 0.4))] if cut_ == 1 else [(A, B, B.lerp(C_, 0.7)), (C_, D, C_.lerp(B, 0.2))])
		for t in tri:
			bm = bmesh.new()
			vs = [bm.verts.new(q) for q in t]
			bm.faces.new(vs)
			vs2 = [bm.verts.new(q * 1.0) for q in t]
			bm.faces.new(vs2[::-1])
			kit._put(p, bm, "glass_dead", (0, 0, 0), (0, 0, 0), rnd(0.7, 1.2), False)
	cyl(p, "iron", 0.07, gh * 0.7, (0, 0, z0), n=8)
	lathe(p, "brass_dull", [(rr - 0.02, 0), (rr + 0.07, 0.0), (rr + 0.08, 0.05), (rr + 0.02, 0.07)], (0, 0, z0 + gh), n=16, smooth=False)
	lathe(p, "shell_teal", [(rr + 0.03, 0.06), (rr * 0.86, 0.17), (rr * 0.52, 0.27), (0.05, 0.32)], (0, 0, z0 + gh), n=16)
	for k in range(6):
		a = k * math.pi / 3
		tube(p, "brass_old", [around(rr + 0.045, a, z0 + gh + 0.06), around(rr * 0.89, a, z0 + gh + 0.185), around(rr * 0.54, a, z0 + gh + 0.285), around(0.04, a, z0 + gh + 0.335)], 0.014, n=4)
	lathe(p, "brass", [(0.06, 0), (0.045, 0.05), (0.07, 0.09), (0.03, 0.14), (0.0, 0.15)], (0, 0, z0 + gh + 0.32), n=10, smooth=False)
	torus(p, "brass_dull", 0.085, 0.022, (0, 0, z0 + gh + 0.545), rot=(90, 0, 0), seg=16, segr=6)
	for k in range(3):
		a = 0.8 + k * 2.1
		weed(p, around(rt + 0.17, a, h + 0.03), 0.38, 3, (math.cos(a) * 0.06, math.sin(a) * 0.06, 0), 0.10)
	barn_patch(p, Dome((0, 0, 0.12), (rb + 0.03, rb + 0.03, 0.4)), (-0.7, -0.7, 0.2), 6, 0.085, 0.16)
	barn_patch(p, Dome((0, 0, 0.12), (rb + 0.03, rb + 0.03, 0.4)), (0.9, 0.2, 0.2), 4, 0.07, 0.14)
	X = Matrix.Translation(V(foot)) @ Euler(tuple(math.radians(a) for a in lean)).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=X, verts=bm.verts)


def manta(boss=False):
	"""a ray that flies, with rag sails on bone spars and a dead light on its back. The boss carries the whole tower"""
	reset(410 if not boss else 420)
	part("root")
	part("body", "root", (0, 0, 1.0))
	b = "body"
	z = 1.0
	L, W, H = 2.5, 4.1, 0.62
	# the middle of the body is one part and the wing tips two more, so that it can beat them
	at = ray(b, L, W, H, z=z)
	# crest plates of brass and slate over the nose, and the eyes under them
	slab(b, "slate_blue", [at(0.42, 0) + V(0, 0, 0.01), at(0.16, 0) + V(0, 0, 0.03), at(0.0, 0) + V(0, -0.10, -0.05)], (0, -0.4, 1), [0.34, 0.40, 0.06], 0.06, 0.02)
	for sx in (-1, 1):
		slab(b, "slate_blue", [at(0.02, sx * 0.03) + V(0, -0.02, 0.0), at(0.10, sx * 0.13) + V(0, 0, 0.05), at(0.30, sx * 0.22) + V(0, 0, 0.03)], (sx * 0.2, -0.5, 1), [0.10, 0.22, 0.10], 0.06, 0.02, 0.9)
		slab(b, "brass_dull", [at(0.05, sx * 0.05) + V(0, -0.03, 0.055), at(0.12, sx * 0.12) + V(0, 0, 0.10), at(0.30, sx * 0.10) + V(0, 0, 0.055), at(0.46, sx * 0.03) + V(0, 0, 0.03)], (0, -0.3, 1), [0.05, 0.07, 0.07, 0.05], 0.035, 0.0)
		e = at(0.07, sx * 0.115) + V(0, -0.02, 0.012)
		sphere(b, "ink", 1.0, e, scale=(0.185, 0.115, 0.055), rot=(24, sx * 10, sx * -20), seg=12, rings=8, tint=0.4)
		sphere(b, "gloam_eye", 1.0, e + V(0, -0.020, 0.020), scale=(0.140, 0.062, 0.050), rot=(24, sx * 14, sx * -20), seg=12, rings=8)
		for t in (0.32, 0.52):
			q = at(0.10, sx * t)
			band_pts = [at(u, sx * t, 1) + V(0, 0, 0.02) for u in (0.02, 0.12, 0.3, 0.5)]
			slab(b, "brass_dull", band_pts, (0, 0, 1), 0.085, 0.03, 0.0)
			for u in (0.06, 0.25, 0.45):
				sphere(b, "brass", 0.022, at(u, sx * t, 1) + V(0, 0, 0.055), seg=6, rings=4)
	torus(b, "brass", 0.10, 0.026, at(0.24, 0) + V(0, 0, 0.09), rot=(-14, 0, 0), seg=16, segr=6)
	sphere(b, "brass_old", 0.075, at(0.24, 0) + V(0, 0, 0.09), scale=(1, 1, 0.6), seg=10, rings=6)
	# gill curtains hanging under the chin, lit from inside
	for k in range(9):
		x = (k - 4) * 0.10
		q = at(0.10, x / (W / 2), -1)
		leaf(b, "gloam" if k % 2 else "gloam_dim", [q + V(x * 0.25 * t, 0.16 * t + 0.10 * math.sin(t * 4 + k), -0.42 * t * (1.1 - 0.12 * abs(k - 4))) for t in [i / 6 for i in range(7)]], 0.10, (1, 0, 0), 0.5)
	# tail
	tail = [V(math.sin(t * 4.2) * 0.10 * t, 0.36 * L + 1.9 * t, z + 0.03 - 0.30 * t + 0.16 * math.sin(t * 5)) for t in [i / 12 for i in range(13)]]
	tube(b, "hide", tail, [0.15 * (1 - t / 13) + 0.012 for t in range(13)], n=8)
	for sg in (-1, 1):
		leaf(b, "gloam" if sg > 0 else "gloam_dim", [q + V(sg * 0.05, 0, 0.02) for q in tail[2:]] + [tail[-1] + V(sg * 0.12, 0.30, 0.10), tail[-1] + V(sg * 0.02, 0.55, 0.0)], 0.16, (1, 0, 0.3), sg * 0.7)
	for i in (3, 6):
		band(b, tail[i], tail[i + 1] - tail[i - 1], 0.13 - 0.012 * i, w=0.04)
	tusk(b, [tail[4], tail[4] + V(0.06, -0.06, 0.20), tail[4] + V(0.10, 0.10, 0.36)], 0.045, "bone_grey", "shell_bone", 0.5, 6)
	# the tower
	if boss:
		broken_light(b, 1.18, (5, -7, 14), at(0.44, 0.0) - V(0, 0, 0.10), 1.75, ("lh_cream", "plank_teal"))
		for k in range(7):
			a = k * 0.9 + 0.3
			q = at(0.44 + 0.30 * math.sin(a), 0.26 * math.cos(a)) + V(0, 0, -0.02)
			box(b, "stone", (rnd(0.16, 0.30), rnd(0.14, 0.24), rnd(0.12, 0.20)), q, (rnd(-20, 20), rnd(-20, 20), rnd(0, 90)), bevel=0.025, tint=rnd(0.7, 1.1))
	else:
		broken_light(b, 0.92, (4, -6, 20), at(0.44, 0.0) - V(0, 0, 0.08), 0.86)
	billow(b, at(0.62, 0.0) + V(0, 0.05, 0.10), (0.55 if boss else 0.42, 0.34, 0.16), 0.13, 0.20, "smoke", 5.0, 4)
	for sx in (-1, 1):
		wisps(b, at(0.55, sx * 0.16) + V(0, 0, 0.18), 3, 0.95, (sx * 0.2, 1, 0.25), 0.075, "smoke_pale", 0.18)
	# growths, holes and ropes on the back
	for v, u, n, s_ in ((-0.30, 0.34, 6, 0.085), (0.36, 0.28, 5, 0.08), (-0.12, 0.70, 4, 0.07), (0.62, 0.40, 3, 0.06)):
		for k in range(n):
			barn(b, at(u + rnd(-0.07, 0.07), v + rnd(-0.05, 0.05)), (0, 0, 1), s_ * rnd(0.7, 1.2), n=7)
	for v, u in ((-0.42, 0.62), (0.28, 0.66), (0.50, 0.55)):
		weed(b, at(u, v) + V(0, 0, 0.01), 0.45, 3, (0, 0.10, 0), 0.11)
	# rag sails on bone spars, standing over the ray's own wings
	for side in (-1, 1):
		wn = "wing_L" if side < 0 else "wing_R"
		sh = at(0.40, side * 0.17) + V(0, 0, 0.03)
		part(wn, "body", sh)
		def W_(x, y, zz, side=side):
			return sh + V(side * x, y, zz)
		k_ = 1.12 if boss else 1.0
		el, wr, tip = W_(0.72 * k_, -0.12, 0.42 * k_), W_(1.40 * k_, 0.0, 0.52 * k_), W_(2.10 * k_, 0.10, 0.34 * k_)
		bone(wn, [sh - V(side * 0.1, 0, 0.1), sh.lerp(el, 0.5) + V(0, 0, 0.06), el, el.lerp(wr, 0.5) + V(0, 0, 0.03), wr, wr.lerp(tip, 0.5) + V(0, 0, 0.02), tip], 0.105 * k_)
		fingers = [(wr, W_(2.02 * k_, 0.62, -0.02)), (wr, W_(1.62 * k_, 1.02, -0.10)), (el, W_(1.16 * k_, 1.16, -0.16)), (el, W_(0.70 * k_, 1.10, -0.18))]
		for a, q in fingers:
			bone(wn, [a, a.lerp(q, 0.35) + V(0, 0, 0.07), a.lerp(q, 0.7) + V(0, 0, 0.04), q], 0.062 * k_)
		ribs = [(wr, tip)] + fingers + [(sh, W_(0.20, 0.80, -0.04))]
		hol = [((0.7, 0.5),), ((0.62, 0.45),), ((0.75, 0.6), (0.45, 0.4)), (), ((0.7, 0.5),)]
		for i in range(5):
			membrane(wn, ribs[i][0], ribs[i][1], ribs[i + 1][0], ribs[i + 1][1], ("sail_rag",), hol[i], sag_=0.13, hollow=0.30, ragged=0.07, nu=9, nv=6, seed=i + side * 3.3)
		for i, (a, q) in enumerate(fingers[:3]):
			o = fingers[i + 1][1]
			c = q.lerp(o, 0.4).lerp(a, 0.25)
			leaf(wn, "gloam_dim" if i % 2 else "sail_rag", [c + V(side * 0.05 * math.sin(t * 6), 0.60 * t, -0.24 * t) for t in [j / 7 for j in range(8)]], 0.085, (1, 0.2, 0), 0.8)
		for q, d in ((sh.lerp(el, 0.72), el - sh), (el.lerp(wr, 0.55), wr - el), (wr.lerp(tip, 0.35), tip - wr)):
			band(wn, q + V(0, 0, 0.045), d, 0.095 * k_, w=0.05)
		rope(wn, sag(sh.lerp(el, 0.72), el.lerp(wr, 0.55), 0.22, 8), 0.024)
		rope(wn, sag(el.lerp(wr, 0.55), wr.lerp(tip, 0.35), 0.20, 8), 0.024)
		rope(wn, sag(sh.lerp(el, 0.2), el.lerp(fingers[2][1], 0.4), 0.10, 6), 0.022)
		for t in (0.25, 0.9):
			for j in range(3):
				torus(wn, "rope", 0.10 * k_ * (1.1 - t * 0.25), 0.022, sh.lerp(el, t) + V(side * 0.03 * (j - 1), 0, 0.05), rot=(0, 72, 0), seg=12, segr=4)
		if boss:
			# lamps it has taken, all of them out
			for i, q in enumerate((el.lerp(wr, 0.55), wr.lerp(tip, 0.35), el)):
				chain(wn, [q - V(0, 0, 0.06), q - V(0, 0, 0.30 + 0.10 * i)], 0.036, 0.012, "bronze")
				dead_lantern(wn, q - V(0, 0, 0.27 + 0.10 * i), 1.25, "glass_dead")
	build_objects()
	k = 17 if not boss else 12
	fly = {
		"wing_L": lambda ph: (None, (S(ph, 4, 0.2), S(ph, k), S(ph, 4, 0.1)), None), "wing_R": lambda ph: (None, (S(ph, 4, 0.2), -S(ph, k), -S(ph, 4, 0.1)), None),
		"body": lambda ph: ((0, 0, C(ph, 0.09)), (S(ph, 3, 0.15), S(ph, 2.5, 0.4), 0), None),
	}
	hurt = {
		"wing_L": lambda ph: (None, (6, -16 + S(ph * 3, 9), 0), None), "wing_R": lambda ph: (None, (6, 16 - S(ph * 2, 9), 0), None),
		"body": lambda ph: ((0, 0, S(ph * 2, 0.05)), (9 + S(ph * 2, 3), S(ph * 3, 6), 0), None),
	}
	fr = 34 if not boss else 52
	anims({"fly": (fr, fly), "walk": (fr, fly), "idle": (fr + 8, fly), "low": (20, hurt)})
	export("hollow" if boss else "ragwing", ao_dist=0.4)


# ------------------------------------------------------------------ Gravesail Eel
def graveeel():
	"""a long cold thing in rags: a jaw of rusted bronze, a body you can nearly see through and a dead lamp dragging behind"""
	reset(412)
	part("root")
	n = 8
	z = 0.62
	seg_len = 0.46
	par = "root"
	names = []
	y0 = -1.0
	rad = [0.27, 0.35, 0.36, 0.33, 0.285, 0.235, 0.175, 0.115, 0.05]
	for i in range(n):
		nm = "seg%d" % i
		part(nm, par, (0, y0 + i * seg_len, z))
		par = nm
		names.append(nm)
		ys = [y0 + i * seg_len + seg_len * j / 5 for j in range(-1, 7)]
		tube(nm, "eel_deep", [V(0, y, z) for y in ys], [(rad[i] + (rad[i + 1] - rad[i]) * max(0, min(1, j / 5))) * (0.86 if j in (-1, 6) else 1.0) for j in range(-1, 7)], n=14)
		# light running under the skin
		for k in range(5):
			a = k * 1.257 + i * 0.7
			r_ = rad[i] * 1.01
			w_ = lambda j: a + 0.30 * math.sin(j * 0.55 + k)
			q_ = lambda j: (rad[i] + (rad[i + 1] - rad[i]) * j / 10) * 1.005
			pts = [V(math.cos(w_(j)) * q_(j), y0 + (i + j / 10) * seg_len, z + math.sin(w_(j)) * q_(j)) for j in range(11)]
			tube(nm, "gloam" if k % 3 else "vein", pts, [0.004 + 0.016 * math.sin(math.pi * j / 10) for j in range(11)], n=4)
		# the ghost of a fin along the back, and streamers off the sides
		c = V(0, y0 + (i + 0.5) * seg_len, z)
		for k in range(2):
			a = c + V(0, (k - 0.5) * 0.22, rad[i] * 0.86)
			leaf(nm, "gloam_dim" if (i + k) % 2 else "gloam", [a + V(0.07 * math.sin(t * 5 + i), 0.55 * t, 0.58 * t * (1 - 0.45 * t) * (1 - i * 0.07)) for t in [j / 7 for j in range(8)]], 0.27 * (1 - i * 0.075), (0, 0.3, 1), 0.5)
		for sx in (-1, 1):
			if (i + (sx > 0)) % 2 == 0:
				leaf(nm, "gloam_dim", [c + V(sx * (rad[i] * 0.9 + 0.20 * t), 0.70 * t, -0.10 * t + 0.07 * math.sin(t * 6 + i)) for t in [j / 7 for j in range(8)]], 0.19, (sx, 0.2, 0.4), 0.8)
	# the head: plates of bronze over the dark, open jaws full of teeth
	hd = "seg0"
	h = V(0, y0, z + 0.02)
	part("jaw", hd, h + V(0, 0.02, -0.06))
	sphere(hd, "ink", 1.0, h + V(0, -0.04, 0.02), scale=(0.24, 0.32, 0.22), seg=14, rings=9)
	sphere(hd, "vein", 1.0, h + V(0, -0.14, -0.04), scale=(0.15, 0.22, 0.08), seg=12, rings=8)
	slab(hd, "shell_teal", [h + V(0, 0.26, 0.22), h + V(0, -0.06, 0.27), h + V(0, -0.40, 0.17), h + V(0, -0.66, 0.03), h + V(0, -0.72, -0.05)], (0, -0.3, 1), [0.22, 0.27, 0.22, 0.13, 0.03], 0.055, 0.02, 1.0)
	for sx in (-1, 1):
		slab(hd, "shell_teal", [h + V(sx * 0.18, 0.24, 0.13), h + V(sx * 0.22, -0.06, 0.16), h + V(sx * 0.16, -0.38, 0.09), h + V(sx * 0.05, -0.66, 0.0)], (sx, -0.2, 0.7), [0.17, 0.17, 0.14, 0.06], 0.045, 0.02, 0.9)
		slab(hd, "brass_dull", [h + V(sx * 0.10, 0.20, 0.27), h + V(sx * 0.13, -0.08, 0.29), h + V(sx * 0.08, -0.42, 0.19), h + V(sx * 0.015, -0.68, 0.04)], (sx * 0.4, -0.2, 1), [0.035, 0.05, 0.045, 0.02], 0.03, 0.0)
		sphere(hd, "eye", 1.0, h + V(sx * 0.195, -0.17, 0.135), scale=(0.050, 0.105, 0.062), rot=(-14, 0, 0), seg=10, rings=7)
		for k in range(3):
			a = h + V(sx * (0.12 + 0.03 * k), 0.10 + 0.07 * k, 0.24 - 0.05 * k)
			tusk(hd, bez(a, a + V(sx * 0.08, 0.10, 0.16), a + V(sx * 0.10, 0.32 - 0.04 * k, 0.24 - 0.05 * k), 5), 0.045, "shell_teal", "shell_bone", 0.45, 6)
		for k in range(6):
			t = k / 5
			q = h + V(sx * (0.155 - 0.10 * t), -0.24 - 0.40 * t, 0.055 - 0.05 * t)
			tusk(hd, [q, q + V(-sx * 0.006, -0.01, -0.07), q + V(-sx * 0.015, 0.0, -0.13 + 0.03 * abs(k - 3))], 0.020, "shell_bone", "shell_bone", 0.5, 5)
		slab("jaw", "shell_teal", [h + V(sx * 0.17, 0.12, -0.10), h + V(sx * 0.17, -0.20, -0.21), h + V(sx * 0.10, -0.46, -0.27), h + V(sx * 0.02, -0.66, -0.26)], (sx, 0, -0.5), [0.10, 0.13, 0.10, 0.05], 0.045, 0.02, 0.85)
		for k in range(5):
			t = k / 4
			q = h + V(sx * (0.150 - 0.10 * t), -0.22 - 0.38 * t, -0.17 - 0.06 * t)
			tusk("jaw", [q, q + V(-sx * 0.006, -0.01, 0.07), q + V(-sx * 0.012, 0.01, 0.12)], 0.018, "shell_bone", "shell_bone", 0.5, 5)
	slab("jaw", "ink", [h + V(0, 0.05, -0.13), h + V(0, -0.30, -0.23), h + V(0, -0.60, -0.27)], (0, 0, 1), [0.26, 0.24, 0.07], 0.03, 0.0)
	barn_patch(hd, Dome(h + V(0, 0.0, 0.0), (0.24, 0.30, 0.31)), (-0.35, 0.05, 1), 5, 0.055, 0.12)
	wisps(hd, h + V(0, -0.30, -0.04), 3, 0.55, (0.2, 0.3, -0.6), 0.030, "wisp", 0.08)
	# bronze hoops and the sails it wears
	for i, (w, m) in enumerate(((1, "shell_teal"), (2, "brass_dull"), (4, "shell_teal"), (6, "brass_dull"))):
		q = V(0, y0 + w * seg_len + 0.06, z)
		band(names[w], q, V(0, 1, 0), rad[w] + 0.015, m, 0.055)
	for w, sx, L_, mk in ((0, 1, 0.80, 0), (0, -1, 0.75, 1), (1, 1, 0.95, 1), (2, -1, 1.0, 0), (3, 1, 0.7, 1)):
		a = V(sx * rad[w] * 0.6, y0 + w * seg_len + 0.20, z + rad[w] * 0.75)
		t1, t2 = a + V(sx * 0.85 * L_, 0.40 * L_, 0.46 * L_), a + V(sx * 0.70 * L_, 1.20 * L_, 0.05)
		membrane(names[w], a, t1, a + V(0, 0.18, -0.05), t2, ("sail_torn", "wing_mark") if mk else ("sail_torn",), ((0.62, 0.4), (0.8, 0.75)), 0.05, 0.34, 0.07, 8, 6, seed=w * 2.2 + sx)
		tube(names[w], "driftwood", [a, a.lerp(t1, 0.5) + V(0, 0, 0.04), t1], [0.030, 0.022, 0.008], n=5)
		rope(names[w], [V(-sx * rad[w] * 0.4, a.y - 0.05, z + rad[w] * 0.96), a, a.lerp(t1, 0.30)], 0.018)
	chain(names[7], [V(0, y0 + 7.8 * seg_len, z), V(0, y0 + 8.7 * seg_len, z - 0.08)], 0.060, 0.018, "bronze")
	part("lamp", names[7], (0, y0 + 8.65 * seg_len, z - 0.06))
	n0 = len(P("lamp").chunks)
	dead_lantern("lamp", V(0, 0, 0), 1.6, "glass_dead")
	tilt("lamp", n0, (0, y0 + 8.65 * seg_len, z - 0.04), (62, 0, 0))
	weed("lamp", (0, y0 + 9.4 * seg_len, z - 0.30), 0.4, 3, (0, 0.1, 0), 0.10)
	build_objects()
	def sway(k, step, lift=0.0, jaw=14):
		d = {}
		for i, nm in enumerate(names):
			d[nm] = lambda ph, i=i: (None if i else (S(ph, 0.05 * k / 14), 0, C(ph * 2, 0.04)), (S(ph, lift, -i * 0.11) if i else S(ph, 3), 0, S(ph, k * (0.55 + 0.09 * i), -i * 0.13) * (1 if i else -0.6)), None)
		d["lamp"] = lambda ph: (None, (S(ph, 14, 0.3), 0, S(ph, 18, -1.0)), None)
		d["jaw"] = lambda ph: (None, (jaw * (0.45 + 0.55 * S(ph * 2)), 0, 0), None)
		return d
	anims({"swim": (22, sway(15, 0, 4)), "walk": (20, sway(17, 0, 6)), "idle": (40, sway(10, 0, 4, 9)), "fly": (24, sway(13, 0, 12)), "bite": (10, sway(20, 0, 10, 34))}, n=14)
	export("graveeel", ao_dist=0.3)


# ------------------------------------------------------------------ Anchor Squid
def arm(name, parent, root_, pts, r, suck=(0, 0, -1), split=(0.38, 0.70)):
	"""a tentacle in three parts, each hanging from the one before, with suckers along one side"""
	pts = [V(q) for q in pts]
	n = len(pts) - 1
	cuts = [0, int(split[0] * n), int(split[1] * n), n]
	par = parent
	out = []
	for s in range(3):
		nm = "%s_%d" % (name, s)
		i0, i1 = cuts[s], cuts[s + 1]
		part(nm, par, pts[i0])
		par = nm
		out.append(nm)
		run = pts[i0:i1 + 1]
		rs = [r * (1 - 0.90 * ((i0 + i) / n) ** 0.85) for i in range(len(run))]
		tube(nm, "ink", run, rs, n=10)
		sphere(nm, "ink", rs[0] * 1.0, run[0], seg=9, rings=6)
		for i in range(len(run) - 1):
			d = (run[i + 1] - run[i]).normalized()
			o = (V(suck) - d * V(suck).dot(d)).normalized()
			sd = d.cross(o)
			for h_ in (0.25, 0.75):
				k = i0 + i + h_
				rr = r * (1 - 0.90 * (k / n) ** 0.85)
				q = run[i].lerp(run[i + 1], h_)
				sg = 1 if h_ > 0.5 else -1
				oo = (o + sd * sg * 0.55).normalized()
				lathe(nm, "sucker", [(rr * 0.44, 0.0), (rr * 0.42, rr * 0.20), (rr * 0.28, rr * 0.22), (rr * 0.12, rr * 0.06)], q + oo * rr * 0.93, n=8, rot=V(oo).to_track_quat("Z", "Y").to_matrix())
			tube(nm, "ink_pale", [run[i] - o * rs[i] * 0.90, run[i].lerp(run[i + 1], 0.5) - o * rs[i] * 0.96, run[i + 1] - o * rs[i + 1] * 0.90], [rs[i] * 0.42, rs[i] * 0.45, rs[i + 1] * 0.42], n=5)
	return out


def squid():
	"""it comes up beside a defence with the anchor it lives on, and holds that defence shut"""
	reset(413)
	part("root")
	part("body", "root", (0, 0, 0.9))
	b = "body"
	# the anchor, standing in the water behind it
	part("anchor", "root", (0.20, 0.55, 0.1))
	a_ = "anchor"
	n0 = len(P(a_).chunks)
	oc = [(math.cos(k * math.pi / 4 + 0.39) * 0.125, math.sin(k * math.pi / 4 + 0.39) * 0.125) for k in range(8)]
	poly_prism(a_, "shell_teal", oc, 2.25, (0, 0, 0.0), bevel=0.02)
	beam(a_, (-0.70, 0, 1.82), (0.70, 0, 1.82), 0.19, 0.19, "shell_teal", straps=(0.12, 0.42, 0.58, 0.88))
	torus(a_, "shell_teal", 0.24, 0.070, (0, 0, 2.48), rot=(90, 0, 0), seg=20, segr=8)
	lathe(a_, "brass_dull", [(0.13, 0), (0.17, 0.03), (0.17, 0.14), (0.12, 0.18)], (0, 0, 2.12), n=8, rot=(0, 0, 22.5), smooth=False)
	for sx in (-1, 1):
		am = bez(V(0, 0, 0.05), V(sx * 0.70, 0, -0.02), V(sx * 1.12, 0, 0.72), 9)
		tube(a_, "shell_teal", am, [0.17, 0.165, 0.16, 0.15, 0.14, 0.13, 0.12, 0.11, 0.09, 0.06], n=8, smooth=False)
		poly_prism(a_, "shell_teal", [(-0.34, -0.04), (0.02, -0.24), (0.30, 0.02), (0.02, 0.14)], 0.10, V(sx * 1.05, -0.05, 0.62), rot=(90, 0, 0) if sx > 0 else (90, 0, 180), bevel=0.02)
		tusk(a_, [V(sx * 1.08, 0, 0.60), V(sx * 1.18, 0, 0.86), V(sx * 1.12, 0, 1.16)], 0.12, "shell_teal", "shell_bone", 0.3, 6)
		lashing(a_, am[5], am[6] - am[4], 0.14, 4, 0.024)
		leaf(a_, "kelp", [am[7] + V(sx * 0.02 * t, -0.10, -0.55 * t) for t in [i / 6 for i in range(7)]], 0.12, (1, 0, 0), 0.7)
	for z_ in (1.55, 1.30):
		lashing(a_, (0, 0, z_), (0, 0, 1), 0.15, 4, 0.028)
	for q in (V(-0.30, -0.13, 1.70), V(0.10, -0.16, 1.10), V(0.72, -0.13, 0.30)):
		# shards of dark sea glass hung on it
		tube(a_, "rope", [q, q - V(0, 0, 0.16)], 0.010, n=4)
		cone(a_, "glass_dead", 0.060, 0.13, q - V(0, 0, 0.16), n=4, rot=(180, 0, 20), smooth=False)
		cone(a_, "glass_dead", 0.060, 0.07, q - V(0, 0, 0.16), n=4, rot=(0, 0, 20), smooth=False)
	chain(a_, [V(0.56, -0.02, 1.72), V(0.58, -0.04, 1.48)], 0.050, 0.016, "bronze")
	dead_lantern(a_, V(0.58, -0.04, 1.52), 1.6, "glass_dead")
	barn_patch(a_, Dome((0, 0, 0.75), (0.17, 0.17, 0.6)), (-0.6, -1, 0.1), 8, 0.075, 0.20)
	rope(a_, [V(0.12, 0, 2.30), V(0.35, -0.1, 2.10), V(0.62, -0.1, 2.02), V(0.80, -0.08, 1.80)], 0.022)
	tilt(a_, n0, (0.22, 0.60, -0.15), (-8, 12, -14))
	# the head: a hooded mantle leaning back, torn at the edges
	c = V(-0.10, -0.05, 1.05)
	man = [c + V(0, -0.06, -0.10), c + V(-0.02, 0.04, 0.20), c + V(-0.14, 0.24, 0.55), c + V(-0.34, 0.46, 0.86), c + V(-0.58, 0.62, 1.06), c + V(-0.80, 0.70, 1.14)]
	tube(b, "ink", man, [0.30, 0.40, 0.42, 0.34, 0.20, 0.05], n=16)
	# the skin over it: long folds running back from the brow, twisting to the tip
	for k in range(11):
		a = k * 2 * math.pi / 11 + 0.2
		rr = [0.33, 0.405, 0.425, 0.345, 0.205, 0.05]
		pts, rs = [], []
		for i in range(16):
			t = i / 15 * 5
			j = min(4, int(t))
			q = man[j].lerp(man[j + 1], t - j)
			d = (man[j + 1] - man[j]).normalized()
			u = d.cross(V(1, 0, 0)).normalized()
			v = d.cross(u)
			m = a + t * 0.22
			r_ = (rr[j] + (rr[j + 1] - rr[j]) * (t - j)) * 0.985
			pts.append(q + (u * math.cos(m) + v * math.sin(m)) * r_)
			rs.append(0.012 + 0.050 * math.sin(math.pi * min(1, 0.12 + i / 15 * 0.9)) * (0.7 + 0.5 * abs(noise.noise(V(i * 0.6, k * 3.0, 1.0)))))
		tube(b, "ink_pale" if k % 3 == 0 else "ink", pts, rs, n=6, tint=rnd(0.8, 1.5))
	for sx in (-1, 1):
		# fins: long torn blades fanned back from the sides of the mantle, each with a cold edge
		for k in range(6):
			t = k / 5
			f0 = man[2].lerp(man[5], 0.10 + 0.80 * t) + V(sx * 0.30 * (1 - t * 0.8), 0, 0.02)
			d = V(sx * (1.0 - 0.45 * t), 0.35 + 0.55 * t, 0.10 + 0.45 * t).normalized()
			L_ = 0.62 * (1 - 0.35 * abs(t - 0.45) * 2)
			tip = f0 + d * L_ + V(0, 0, 0.05 * math.sin(k * 2.1))
			mid = f0.lerp(tip, 0.55) + V(0, 0, 0.07)
			slab(b, "ink_pale" if k % 2 else "ink", [f0, mid, tip], (sx * -0.25, -0.35, 0.9), [0.17, 0.20, 0.015], 0.022, 0.02, rnd(0.9, 1.3))
			w = d.cross(V(0, 0, 1)).normalized() * (-sx)
			tube(b, "gloam_dim", [f0 + w * 0.085 + V(0, 0, 0.012), mid + w * 0.100 + V(0, 0, 0.012), tip + V(0, 0, 0.006)], [0.010, 0.013, 0.003], n=4)
		# the eyes, wide and cold, under the torn edge of a hood
		n_ = V(sx * 0.34, -0.74, 0.58).normalized()
		e = c + V(sx * 0.215, -0.335, 0.265)
		sphere(b, "ink", 1.0, e, scale=(0.185, 0.150, 0.155), seg=14, rings=9, tint=0.5)
		sphere(b, "eye", 1.0, e + n_ * 0.135, scale=(0.120, 0.090, 0.045), rot=n_.to_track_quat('Z', 'Y').to_matrix(), seg=16, rings=8)
	for k in range(7):
		a = math.radians(-90 + (k - 3) * 29)
		w = 1.0 if k != 3 else 1.25
		o = V(math.cos(a), math.sin(a), 0)
		r0 = man[2] + V(0, 0, 0.06)
		pts = [r0 + o * 0.30 + V(0, 0, 0.30), r0 + o * 0.46 + V(0, 0, 0.05), c + V(o.x * 0.47, o.y * 0.44 - 0.02, 0.44 - 0.03 * (k % 2)), c + V(o.x * 0.50, o.y * 0.47 - 0.03, 0.30 - 0.09 * ((k * 2) % 3) * (k != 3))]
		slab(b, "ink_pale" if k % 2 else "ink", pts, V(o.x, o.y, 0.45), [0.13 * w, 0.21 * w, 0.17 * w, 0.02], 0.045, 0.03, rnd(1.0, 1.5))
	barn_patch(b, Dome(man[2], (0.45, 0.42, 0.44)), (0.7, -0.2, 0.7), 5, 0.070, 0.16)
	barn_patch(b, Dome(man[3], (0.37, 0.36, 0.36)), (-0.6, -0.5, 0.6), 4, 0.060, 0.13)
	for k in range(7):
		a = k * 0.9
		q = man[1].lerp(man[4], k / 7)
		tube(b, "vein", [q + V(math.cos(a + j * 0.16) * 0.40 * (1 - k * 0.07), -abs(math.sin(a + j * 0.16)) * 0.40 * (1 - k * 0.07), 0.05 * j) for j in range(4)], [0.003, 0.010, 0.010, 0.003], n=4)
	# arms: four spread over the water, two up and round the shank, two reaching forward for whatever it has come for
	arms = []
	spread = [(-150, 1.15), (-112, 1.05), (150, 1.10), (112, 1.0)]
	for i, (deg, L_) in enumerate(spread):
		a = math.radians(deg - 90)
		d = V(math.cos(a), math.sin(a), 0)
		side_ = V(-d.y, d.x, 0) * (1 if deg > 0 else -1)
		pts = [c + V(0, 0, -0.12) + d * (0.16 + L_ * t) + side_ * 0.42 * L_ * t * t + V(0, 0, -0.75 * math.sin(min(1, t * 1.5) * math.pi / 2) + 0.42 * max(0, t - 0.55) * math.sin(t * 8)) for t in [k / 14 for k in range(15)]]
		arms.append(arm("arm%d" % i, "body", None, pts, 0.185, (0, 0, -1)))
	for i, sx in enumerate((-1, 1)):
		pts = [c + V(sx * 0.16, 0.05, -0.05) + V(sx * (0.62 * math.sin(t * 2.6)), 0.12 + 0.55 * t + 0.10 * math.sin(t * 9), 0.25 * math.sin(t * 5.2) + 0.42 * t) for t in [k / 14 for k in range(15)]]
		arms.append(arm("arm%d" % (4 + i), "body", None, pts, 0.155, (sx * 0.3, 0.4, -1)))
	for i, sx in enumerate((-1, 1)):
		# out to the side, round in front, and curled at the end
		pts = [c + V(sx * 0.18, -0.18, -0.10)]
		h_ = math.radians(-90 + sx * 58)
		for k in range(16):
			t = k / 15
			h_ += -sx * (0.02 + 0.10 * t + 0.42 * max(0, t - 0.62))
			pts.append(pts[-1] + V(math.cos(h_), math.sin(h_), 0) * 0.125 * (1 - 0.30 * t) + V(0, 0, 0.115 * math.sin(math.pi * (0.35 - t * 1.25)) if t < 0.62 else 0.035))
		arms.append(arm("reach%d" % i, "body", None, pts, 0.165, (0, 0, -1)))
	build_objects()
	def pose(k, sp, grip=0.0):
		d = {"body": lambda ph: ((0, 0, S(ph, 0.05)), (S(ph, 2.5), S(ph, 2, 0.3), 0), None), "anchor": lambda ph: ((0, 0, S(ph, 0.02, 0.2)), (S(ph, 1.5), S(ph, 1.5, 0.3), 0), None)}
		for i, nms in enumerate(arms):
			for s, nm in enumerate(nms):
				reach = nm.startswith("reach")
				d[nm] = lambda ph, i=i, s=s, reach=reach: (None, (S(ph * sp, k * (0.5 + 0.5 * s), i * 0.17 - s * 0.16) + (grip * (1 if s else -0.6) if reach else 0), 0, S(ph * sp, k * (0.4 + 0.5 * s), i * 0.23 - s * 0.18)), None)
		return d
	anims({"idle": (46, pose(9, 1)), "walk": (24, pose(15, 1)), "swim": (24, pose(15, 1)), "hold": (22, pose(7, 1, 16))}, n=12)
	export("squid", ao_dist=0.35)


# ------------------------------------------------------------------ Mist Buoy
def mistbuoy():
	"""a Buoy Crab gone cold: the lamp on its back breathes out mist, and whatever walks in the mist cannot be seen to be shot at"""
	import deep
	keep = {k: kit.PAL[k] for k in ("float_red", "white", "shell_orange", "fuse", "shell_teal", "wood_dark", "shell_gold")}
	kit.PAL.update({
		"shell_orange": ((0.215, 0.250, 0.290), 0.55, 0.0, None, 0, 0.0),
		"shell_gold": ((0.330, 0.380, 0.400), 0.50, 0.2, None, 0, 0.0),
		"fuse": ((0.420, 0.600, 0.660), 0.30, 0.0, (0.30, 0.62, 0.72), 1.30, 0.0),
	})
	try:
		deep.buoy("mistbuoy", ("hide", "hide_pale", "hide", "hide_pale", "hide"))
	finally:
		kit.PAL.update(keep)


ALL = {"stormwing": stormwing, "saltback": saltback, "ragwing": manta, "hollow": lambda: manta(True), "graveeel": graveeel, "squid": squid, "mistbuoy": mistbuoy}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
