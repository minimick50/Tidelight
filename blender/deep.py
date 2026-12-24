"""The creatures of chapter 2, from the design sheets: the Foam Skipper, the Buoy Crab, the Tide Stalker and the Wreckback.
Their lanterns are dead: only the corruption in them glows. Front = -Y, feet on the ground."""
from kit import *
import kit
import critter
from critter import *
from creatures import crab_walk_spec, lens_eye
from towers import beam, bolt, wave, lashing, around, star
from people import lantern_big
from critter import tilt

kit.PAL.update({
	"sail":       ((0.84, 0.80, 0.70), 0.95, 0.0, None, 0, 0.0),
	"shell_slate": ((0.150, 0.175, 0.205), 0.55, 0.0, None, 0, 0.25),
	"shell_slate2": ((0.110, 0.200, 0.215), 0.55, 0.0, None, 0, 0.2),
	"shell_cream": ((0.80, 0.70, 0.56), 0.6, 0.0, None, 0, 0.0),
	"shell_gold":  ((0.62, 0.42, 0.16), 0.45, 0.3, None, 0, 0.0),
	"shell_red":   ((0.60, 0.15, 0.08), 0.5, 0.0, None, 0, 0.0),
	"shell_orange": ((0.72, 0.30, 0.10), 0.5, 0.0, None, 0, 0.0),
	"lamp_dead":   ((0.10, 0.10, 0.13), 0.15, 0.2, None, 0, 0.0),
	"fuse":        ((0.42, 0.14, 0.62), 0.3, 0.0, (0.62, 0.18, 1.0), 3.2, 0.0),
	"foam_blob":   ((0.88, 0.96, 0.96), 0.5, 0.0, None, 0, 0.0),
	"orb_teal":    ((0.10, 0.36, 0.38), 0.12, 0.1, None, 0, 0.0),
	"float_red":   ((0.70, 0.13, 0.08), 0.5, 0.0, None, 0, 0.0),
})


def dead_lantern(p, top, s=1.0, glass="lamp_dead"):
	"""a brass hand lantern with nothing alight in it"""
	n0 = len(P(p).chunks)
	c = lantern_big(p, top, s)
	for i in range(n0, len(P(p).chunks)):
		bm, m, t = P(p).chunks[i]
		if m == "glass":
			P(p).chunks[i] = (bm, glass, t)
	return c


def buoy_ball(p, c, r, bands=("float_red", "white", "float_red"), rot=(0, 0, 0)):
	"""a round float painted in bands"""
	c = V(c)
	M = Euler(tuple(math.radians(a) for a in rot)).to_matrix()
	n = len(bands)
	for k in range(n):
		a0, a1 = -math.pi / 2 + math.pi * k / n, -math.pi / 2 + math.pi * (k + 1) / n
		prof = [(math.cos(a0 + (a1 - a0) * i / 5) * r, math.sin(a0 + (a1 - a0) * i / 5) * r) for i in range(6)]
		lathe(p, bands[k], prof, c, n=22, rot=M, tint=rnd(0.88, 1.05))


def net_orb(p, c, r, mat="orb_teal"):
	c = V(c)
	sphere(p, mat, r, c, seg=14, rings=10)
	for k in range(3):
		tube(p, "rope", [c + around((r + 0.008) * math.cos(q), k * math.pi / 3 + 0.2, (r + 0.008) * math.sin(q)) for q in [i / 12 * 2 * math.pi for i in range(13)]], r * 0.085, n=4)
	torus(p, "rope", r * 1.02, r * 0.085, c, seg=16, segr=4)


def stalk(p, base, top, r, eye_r, mat="shell_orange"):
	base, top = V(base), V(top)
	tube(p, mat, [base, base.lerp(top, 0.5) + V(0, -0.02, 0.02), top], [r * 1.1, r * 0.9, r * 1.1], n=7)
	torus(p, "brass_old", eye_r * 0.80, eye_r * 0.20, top + V(0, 0.0, eye_r * 0.25), rot=(20, 0, 0), seg=14, segr=5)
	e = top + V(0, -0.01, eye_r * 0.75)
	sphere(p, "eye", eye_r, e, seg=14, rings=10)
	sphere(p, "eye_dark", eye_r * 0.42, e + V(0, -eye_r * 0.72, eye_r * 0.24), scale=(1, 0.6, 1), seg=8, rings=6)


def ribbons(p, a, n, L, back=1.0, w=0.12, spread=0.5):
	"""long kelp streaming behind"""
	a = V(a)
	for k in range(n):
		u = (k / max(1, n - 1) - 0.5) * 2 * spread
		ph = rnd(0, 6)
		pts = [a + V(u * 0.3 + u * L * t * 0.55, back * L * t, 0.16 * L * math.sin(t * 4.2 + ph) * (0.4 + t) - 0.18 * L * t * t) for t in [i / 7 for i in range(8)]]
		leaf(p, "kelp", pts, w * rnd(0.8, 1.2), (1, 0, 0), rnd(-0.6, 0.6), rnd(0.8, 1.2))


# ------------------------------------------------------------------ Foam Skipper
def skipper():
	"""a light, high-stepping crab that rides the waves in: stilt legs, teal eyes on stalks, foam still running off its back"""
	reset(350)
	part("root")
	part("body", "root", (0, 0, 0.86))
	b = "body"
	c = V(0, 0, 0.82)
	sh = Dome(c, (0.60, 0.50, 0.34))
	sphere(b, "shell_dark", 1.0, c, scale=(0.52, 0.42, 0.24), seg=18, rings=10)
	cracked(b, Dome(c - V(0, 0, 0.02), (0.50, 0.42, 0.24)), 12, [("shell_orange", 2), ("shell_cream", 2)], thick=0.06, gap=0.012, sub=2, keep=lambda d: d.z < 0.05, rough=0.015)
	for q0, q1, lift, n, a0 in ((0.56, 1.06, 0.10, 9, 10), (0.0, 0.68, 0.06, 6, 0)):
		for k in range(n):
			a = a0 + k * 360 / n
			scale_plate(b, sh, a - 190 / n, a + 190 / n, q0, q1 + rnd(-0.03, 0.04), lift, "shell_teal", "shell_gold", 0.018, 0.05, th=0.045)
	# a whelk, driftwood and barnacles riding on it, and the foam
	for i in range(6):
		t = i / 5
		torus(b, "shell_cream", 0.115 * (1 - t * 0.80), 0.070 * (1 - t * 0.74), V(-0.16 - 0.15 * t, 0.06 + 0.08 * t, 1.20 + 0.07 * t), rot=(20, 58, 25), seg=12, segr=7, tint=1.0 - 0.14 * (i % 2))
	for a, d, L in ((V(0.10, 0.16, 1.12), (0.25, 0.15, 1), 0.32), (V(0.20, 0.10, 1.10), (0.7, 0.0, 0.8), 0.28), (V(0.02, 0.26, 1.08), (-0.4, 0.4, 0.8), 0.24)):
		d = V(d).normalized()
		slab(b, "driftwood", [a - d * 0.05, a + d * L * 0.5, a + d * L], (0, -1, 0.2), 0.09, 0.07, 0.10)
	barn_patch(b, Dome(c, (0.62, 0.52, 0.38)), (0.35, -0.10, 1), 6, 0.075, 0.18)
	for k in range(16):
		a = rnd(0.2, 2.9)
		q = sh.u(V(math.cos(a), math.sin(a) * 0.9, rnd(0.2, 0.9)), 1.12)
		sphere(b, "foam_blob", rnd(0.035, 0.085), q, seg=7, rings=5, tint=rnd(0.9, 1.1))
	ribbons(b, (0, 0.42, 0.92), 6, 0.95, w=0.15)
	for sx in (-1, 1):
		weed(b, (sx * 0.48, 0.10, 0.90), 0.45, 3, (sx * 0.10, 0.1, 0), 0.11)
		stalk(b, (sx * 0.20, -0.42, 0.86), (sx * 0.27, -0.60, 1.10), 0.045, 0.105)
	slab(b, "shell_gold", [V(-0.34, -0.42, 0.86), V(0, -0.53, 0.90), V(0.34, -0.42, 0.86)], (0, -0.6, 1), [0.10, 0.15, 0.10], 0.05, 0.03)
	for i in range(4):
		slab(b, "shell_cream", [V((i - 1.5) * 0.09, -0.44, 0.80), V((i - 1.5) * 0.08, -0.47, 0.68)], (0, -1, 0.1), 0.075, 0.035)
	rope(b, [V(-0.50, 0.05, 0.96), V(-0.60, -0.02, 0.90)], 0.016)
	dead_lantern(b, V(-0.62, -0.03, 0.92), 0.95)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-40, 0.98, 0.060), (4, 1.05, 0.060), (44, 0.96, 0.056))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.36, -0.14 + i * 0.15, 0.78), side, ang, reach, r, 0.20, mats=("shell_orange", "shell_gold"), plate=True)
			legs.append((nm, side, out))
	build_objects()
	spec = crab_walk_spec("skipper", legs, [], bob=0.06, step=30, lift=30)
	skim = {"body": lambda ph: ((0, 0, 0.10 + S(ph, 0.05)), (-14 + S(ph, 4), S(ph, 5, 0.25), 0), None)}
	for ln, side, out in legs:
		skim[ln] = lambda ph, out=out, side=side: (None, (-out.y * 26 * side, out.x * 26 * side, S(ph * 2, 8)), None)
	spec["swim"] = (18, skim)
	for nm in ("walk", "walk_b"):
		spec[nm] = (11, spec[nm][1])
	anims(spec)
	export("skipper", ao_dist=0.3)


# ------------------------------------------------------------------ Buoy Crab
def buoy(name="buoy", bands=("wood_dark", "white", "float_red", "white", "float_red")):
	"""a crab under a channel buoy that has gone bad: whatever is in the lamp on top wants to get out"""
	reset(351)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	c = V(0, 0.02, 0.62)
	sh = Dome(c, (0.68, 0.56, 0.36))
	sphere(b, "shell_dark", 1.0, c, scale=(0.60, 0.48, 0.28), seg=18, rings=10)
	cracked(b, Dome(c - V(0, 0, 0.03), (0.58, 0.48, 0.28)), 14, [("shell_orange", 3), ("shell_dark", 1)], thick=0.07, gap=0.013, sub=2, keep=lambda d: d.z < 0.1, rough=0.02)
	for q0, q1, lift, n, a0 in ((0.54, 1.05, 0.11, 8, 0), (0.0, 0.66, 0.06, 5, 20)):
		for k in range(n):
			a = a0 + k * 360 / n
			scale_plate(b, sh, a - 190 / n, a + 190 / n, q0, q1 + rnd(-0.03, 0.04), lift, "shell_teal" if k % 4 else "shell_orange", "shell_gold", 0.020, 0.05, th=0.05)
	# the buoy, listing backwards, wrapped in its own mooring rope
	part("buoy", "body", (0, 0.10, 0.95))
	u = "buoy"
	n0 = len(P(u).chunks)
	buoy_ball(u, (0, 0, 0.42), 0.46, bands)
	lathe(u, "brass_old", [(0.24, 0.80), (0.27, 0.82), (0.25, 0.90), (0.18, 0.94), (0.0, 0.94)], n=16, smooth=False)
	dead_lantern(u, V(0, 0, 1.46), 1.45, "fuse")
	for k in range(5):
		a = k * 2 * math.pi / 5
		beam(u, around(0.46, a, 0.10), around(0.34, a, 0.72), 0.075, 0.05, "driftwood", up=around(1, a, 0.3))
	for z, r in ((0.16, 0.44), (0.30, 0.475), (0.62, 0.43)):
		torus(u, "rope", r, 0.036, (0, 0, z), rot=(rnd(-9, 9), rnd(-9, 9), 0), seg=26, segr=5)
	# cracks with the violet showing
	for k in range(5):
		a = k * 1.3 + 0.5
		pts = [around(0.468 * math.cos(q), a + 0.12 * math.sin(i * 2.3), 0.42 + 0.468 * math.sin(q)) for i, q in enumerate([-0.5 + 0.22 * j for j in range(6)])]
		tube(u, "fuse", pts, [0.004, 0.014, 0.018, 0.015, 0.010, 0.003], n=4)
	tilt(u, n0, (0, 0.10, 0.80), (-14, 7, 0))
	loop = [V(-0.45, 0.30, 0.95), V(-0.80, 0.35, 1.30), V(-0.62, 0.20, 1.70), V(-0.30, 0.0, 1.60), V(-0.42, -0.20, 1.18), V(-0.66, 0.0, 0.92)]
	rope(b, loop, 0.034)
	rope(b, [V(0.52, 0.30, 0.95), V(0.80, 0.20, 1.24), V(0.56, 0.05, 1.42), V(0.40, -0.10, 1.05)], 0.034)
	rope(b, [sh.u(V(-1 + 2 * i / 12, -0.35 - 0.15 * math.sin(i), 0.75), 1.24) for i in range(13)], 0.030)
	for q, r in ((V(-0.62, 0.10, 1.14), 0.17), (V(-0.52, 0.42, 1.00), 0.15), (V(0.60, 0.30, 1.05), 0.16)):
		net_orb(b, q, r)
	for q, r in ((V(-0.86, 0.02, 0.66), 0.11), (V(0.80, 0.16, 0.70), 0.10)):
		rope(b, [q + V(0.04, 0.04, 0.36), q + V(0, 0, 0.12)], 0.013)
		buoy_ball(b, q, r)
	barn_patch(b, Dome(c, (0.70, 0.58, 0.44)), (0.45, -0.55, 0.9), 6, 0.085, 0.2)
	weed(b, (-0.50, -0.34, 0.80), 0.5, 4, (-0.06, -0.10, 0), 0.13)
	weed(b, (0.58, 0.20, 0.82), 0.5, 3, (0.12, 0, 0), 0.13)
	for sx in (-1, 1):
		stalk(b, (sx * 0.20, -0.46, 0.66), (sx * 0.27, -0.62, 0.86), 0.050, 0.105)
	for i in range(6):
		slab(b, "shell_cream", [V((i - 2.5) * 0.085, -0.50 + 0.04 * abs(i - 2.5), 0.58), V((i - 2.5) * 0.075, -0.52, 0.42)], (0, -1, 0.1), 0.08, 0.05)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-6, 0.80, 0.095), (24, 0.80, 0.092), (52, 0.74, 0.085))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.44, -0.12 + i * 0.16, 0.52), side, ang, reach, r, 0.24, mats=("shell_orange", "shell_teal"))
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		pincer(cn, "body", (side * 0.36, -0.36, 0.52), (side * 0.52, -0.74, 0.34), side, 0.48, yaw=side * -10, tilt=-6, mats=("shell_orange", "shell_teal"), teeth=3, armour=8)
		claws.append((cn, side))
	build_objects()
	sp = crab_walk_spec(name, legs, claws, bob=0.04, step=16, lift=18)
	for nm in ("walk", "walk_b", "idle"):
		sp[nm][1]["buoy"] = lambda ph: (None, (S(ph, 4, 0.1), S(ph, 6), 0), None)
	hide = {"buoy": lambda ph: ((0, 0, 0.02), (S(ph * 6, 6), C(ph * 5, 6), 0), (1 + 0.10 * abs(S(ph * 3)),) * 3), "body": lambda ph: ((0, 0, -0.10), None, None)}
	sp["hide"] = (24, hide)
	anims(sp)
	export(name, ao_dist=0.35)


# ------------------------------------------------------------------ Tide Stalker
def scythe(name, parent, shoulder, wrist, side, s, yaw, tilt_=0.0):
	"""an arm that ends in a long slate blade banded with brass, and a shorter jaw behind it"""
	sh, wr = V(shoulder), V(wrist)
	part(name, parent, sh)
	el = sh.lerp(wr, 0.5) + V(side * 0.42 * (wr - sh).length, 0, 0.45 * (wr - sh).length)
	cuff(name, "shell_slate2", sh, el, s * 0.15, s * 0.19)
	cuff(name, "shell_slate", el, wr, s * 0.20, s * 0.24)
	M = Euler((math.radians(tilt_), 0, math.radians(yaw))).to_matrix()
	def L(x, y, z):
		return wr + M @ (V(side * x, y, z) * s)
	hand = Dome((0, 0, 0), (0.32 * s, 0.42 * s, 0.25 * s))
	hc = L(0.0, -0.22, 0.0)
	n0 = len(P(name).chunks)
	sphere(name, "shell_dark", 1.0, (0, 0, 0), scale=(0.29 * s, 0.39 * s, 0.22 * s), seg=12, rings=8)
	cracked(name, hand, 9, [("shell_slate", 3), ("shell_slate2", 1.4)], thick=0.06 * s, gap=0.012 * s, sub=2, rough=0.014 * s)
	X4 = Matrix.Translation(hc) @ M.to_4x4()
	for bm, _, _ in P(name).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=X4, verts=bm.verts)
	for y in (-0.02, -0.40):
		ring = [L(math.cos(a) * 0.36, y, math.sin(a) * 0.29) for a in [i / 18 * 2 * math.pi for i in range(19)]]
		tube(name, "shell_gold", ring, 0.045 * s, n=6)
		for a in (0.6, 1.57, 2.5):
			sphere(name, "brass", 0.045 * s, L(math.cos(a) * 0.40, y, math.sin(a) * 0.33), seg=7, rings=5)
	bl = bez(L(0.10, -0.44, 0.02), L(0.40, -1.25, 0.12), L(-0.10, -2.05, -0.22), 10)
	tube(name, "shell_slate", bl[:6], [0.26 * s, 0.27 * s, 0.255 * s, 0.23 * s, 0.20 * s, 0.165 * s], n=9)
	tube(name, "shell_cream", bl[5:], [0.167 * s, 0.13 * s, 0.095 * s, 0.060 * s, 0.030 * s, 0.006 * s], n=9)
	inn = M @ V(-side, 0, 0)
	for i in range(5):
		q = bl[3 + i]
		cone(name, "shell_cream", 0.055 * s, 0.13 * s, q + inn * (0.21 - 0.025 * i) * s, n=5, rot=rot_to(inn + M @ V(0, -0.5, 0)), smooth=False)
	slab(name, "shell_slate2", [q + V(0, 0, 0.17 * s * (1 - i * 0.12)) for i, q in enumerate(bl[1:7])], (0, 0, 1), [0.10 * s, 0.24 * s, 0.24 * s, 0.20 * s, 0.14 * s, 0.05 * s], 0.05 * s, 0.03)
	fn = name + "_f"
	hinge = L(-0.18, -0.46, 0.0)
	part(fn, name, hinge)
	sm = bez(L(-0.18, -0.42, 0.0), L(-0.42, -0.90, 0.0), L(-0.14, -1.28, -0.06), 7)
	tube(fn, "shell_slate2", sm[:4], [0.15 * s, 0.155 * s, 0.14 * s, 0.12 * s], n=8)
	tube(fn, "shell_cream", sm[3:], [0.122 * s, 0.09 * s, 0.06 * s, 0.03 * s, 0.006 * s], n=8)


def stalker():
	"""low, wide and slate-black, with two reaping claws. It comes along the bottom and you do not see it until it stands up"""
	reset(352)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	c = V(0, 0.05, 0.60)
	sh = Dome(c, (0.98, 0.72, 0.36))
	sphere(b, "shell_dark", 1.0, c, scale=(0.86, 0.60, 0.26), seg=20, rings=10)
	cracked(b, Dome(c - V(0, 0, 0.04), (0.86, 0.62, 0.26)), 16, [("shell_slate2", 2), ("shell_dark", 1)], thick=0.07, gap=0.013, sub=2, keep=lambda d: d.z < 0.1, rough=0.02)
	for q0, q1, lift, n, a0 in ((0.62, 1.10, 0.13, 11, 8), (0.34, 0.78, 0.10, 9, 26), (0.0, 0.48, 0.07, 5, 18)):
		for k in range(n):
			a = a0 + k * 360 / n
			scale_plate(b, sh, a - 200 / n, a + 200 / n, q0, q1 + rnd(-0.04, 0.08), lift, "shell_slate" if rnd(0, 1) > 0.25 else "shell_slate2", None, 0.02, 0.10, th=0.06)
	# the ridge over the eyes, like a beak
	slab(b, "shell_slate", [V(0, 0.10, 1.05), V(0, -0.35, 1.00), V(0, -0.78, 0.74)], (0, -0.3, 1), [0.34, 0.42, 0.10], 0.10, 0.02, 1.15)
	for sx in (-1, 1):
		slab(b, "shell_slate", [V(sx * 0.02, -0.76, 0.84), V(sx * 0.30, -0.66, 0.95), V(sx * 0.62, -0.46, 0.92)], (0, -0.6, 1), [0.10, 0.20, 0.14], 0.09, 0.03, 1.0)
		sphere(b, "shell_dark", 1.0, (sx * 0.24, -0.62, 0.66), scale=(0.20, 0.14, 0.11), seg=10, rings=7, tint=0.5)
		sphere(b, "eye", 1.0, (sx * 0.27, -0.745, 0.765), scale=(0.150, 0.075, 0.080), rot=(0, sx * -16, 0), seg=12, rings=8)
	for i in range(7):
		slab(b, "shell_slate2", [V((i - 3) * 0.10, -0.66 + 0.02 * abs(i - 3), 0.58), V((i - 3) * 0.085, -0.68, 0.44)], (0, -1, 0.1), 0.095, 0.05, 0.02)
	torus(b, "brass_dull", 0.15, 0.040, (0, 0.16, 1.16), rot=(80, 0, 12), seg=18, segr=7)
	lathe(b, "brass_old", [(0.15, 0.0), (0.16, 0.03), (0.10, 0.07), (0.0, 0.08)], (0, 0.16, 0.98), n=14, smooth=False)
	barn_patch(b, Dome(c, (1.0, 0.74, 0.44)), (-0.35, 0.02, 1), 9, 0.12, 0.28)
	barn_patch(b, Dome(c, (1.0, 0.74, 0.44)), (0.75, 0.10, 0.8), 5, 0.09, 0.2)
	ribbons(b, (0, 0.42, 0.98), 9, 1.25, w=0.17, spread=0.9)
	for k in range(11):
		a = math.pi * (0.02 + 0.96 * k / 10) + math.pi
		weed(b, (math.cos(a) * 0.90, 0.05 - math.sin(a) * -0.60, 0.66), 0.34, 3, (math.cos(a) * 0.06, math.sin(a) * 0.05, 0), 0.10)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((2, 0.98, 0.098), (26, 0.98, 0.095), (50, 0.90, 0.088))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.66, 0.0 + i * 0.16, 0.55), side, ang, reach, r, 0.26, mats=("shell_slate", "shell_slate2"))
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		scythe(cn, "body", (side * 0.60, -0.34, 0.60), (side * 1.02, -0.66, 0.52), side, 0.66, side * -20, -6)
		claws.append((cn, side))
	build_objects()
	sp = crab_walk_spec("stalker", legs, claws, bob=0.03, step=18, lift=16)
	anims(sp)
	export("stalker", ao_dist=0.45)


# ------------------------------------------------------------------ Wreckback
def wreckback():
	"""a crab the size of a cart with half a trawler on its back. Slow, and very hard to stop"""
	import pieces as PC
	reset(353)
	part("root")
	part("body", "root", (0, 0, 1.05))
	b = "body"
	c = V(0, -0.10, 1.02)
	sphere(b, "shell_dark", 1.0, c, scale=(1.00, 0.84, 0.46), seg=22, rings=12)
	cracked(b, Dome(c, (1.06, 0.90, 0.52)), 26, [("shell_red", 4), ("shell_orange", 1), ("shell_teal", 0.8)], thick=0.11, gap=0.018, sub=3, rough=0.025, keep=lambda d: d.y < 0.75)
	# the face, looking out from under the bow
	for sx in (-1, 1):
		tube(b, "shell_red", [V(sx * 0.26, -0.86, 1.18), V(sx * 0.30, -1.02, 1.34)], [0.085, 0.075], n=8)
		torus(b, "shell_orange", 0.115, 0.036, (sx * 0.31, -1.06, 1.42), rot=(35, 0, 0), seg=14, segr=6)
		sphere(b, "eye", 0.140, (sx * 0.31, -1.07, 1.46), seg=14, rings=10)
		sphere(b, "eye_dark", 0.050, (sx * 0.31, -1.18, 1.52), seg=8, rings=6)
	for i in range(8):
		x = (i - 3.5) * 0.135
		slab(b, "shell_cream", [V(x, -0.98 + 0.10 * abs(x), 1.06), V(x * 0.96, -1.03 + 0.08 * abs(x), 0.94), V(x * 0.9, -0.96, 0.78)], (0, -1, 0.1), [0.12, 0.13, 0.08], 0.08, 0.02)
	# the hull: real strakes, bow up over its face, stern dragging
	part("hull", "body", (0, 0.2, 1.4))
	h = "hull"
	n0 = len(P(h).chunks)
	at = PC.strakes(h, 4.0, 2.10, 0.0, ["plank_teal", "timber_dark", "plank_teal", "plank_teal"], 7, lambda sy, j, n: (0, n) if j != 5 or sy > 0 else (3, n), 1.05, 1.0, 0.0)
	for sy in (-1, 1):
		for s, m, w in ((1.0, "timber", 0.13), (0.66, "shell_gold", 0.075)):
			run = [at(i / 12, s, sy) + V(0, sy * 0.045, 0) for i in range(13)]
			slab(h, m, run, (0, sy, 0.3), w, 0.060, 0.02)
		for t in (0.80, 0.52, 0.27):
			q = at(t, 0.80, sy) + V(0, sy * 0.05, 0)
			torus(h, "brass_dull", 0.135, 0.040, q, rot=(90, 0, 0), seg=18, segr=6)
			cyl(h, "lamp_dead", 0.125, 0.03, q - V(0, 0.015, 0), rot=(90, 0, 0), n=14)
			for k in range(6):
				a = k * math.pi / 3
				sphere(h, "brass", 0.020, q + V(math.cos(a) * 0.138, sy * 0.035, math.sin(a) * 0.138), seg=5, rings=4)
	slab(h, "timber", [at(1.0, 0.05, 1), at(1.0, 0.45, 1) + V(0.05, 0, 0), at(1.0, 0.8, 1) + V(0.07, 0, 0), at(1.0, 1.0, 1) + V(0.10, 0, 0.26)], (1, 0, 0), [0.16, 0.20, 0.20, 0.15], 0.16, 0.02)
	sphere(h, "brass_dull", 0.10, at(1.0, 1.0, 1) + V(0.10, 0, 0.30), seg=10, rings=7)
	for k in range(11):
		x = -1.45 + 0.27 * k
		half = abs(at(0.5 + x / 4.0, 0.9, 1).y) * 0.95
		if k in (3, 7):
			continue
		slab(h, "wood" if k % 3 else "driftwood", [V(x, -half, 0.86), V(x, 0, 0.90), V(x, half, 0.86)], (0, 0, 1), 0.245, 0.05, 0.03)
	# rails, a wheelhouse frame, the broken mast with its yard, a rag of sail and a dead lamp
	for sy in (-1, 1):
		posts = [at(t, 1.0, sy) + V(0, -sy * 0.06, 0) for t in (0.94, 0.84, 0.74, 0.64, 0.30, 0.20)]
		for i, q in enumerate(posts):
			beam(h, q, q + V(rnd(-0.03, 0.03), 0, 0.30), 0.065, 0.065, "timber")
		slab(h, "timber", [q + V(0, 0, 0.31) for q in posts[:4]], (0, 0, 1), 0.09, 0.05, 0.03)
	for x in (-0.05, 0.62):
		for y in (-0.42, 0.42):
			beam(h, (x, y, 0.88), (x, y * 0.94, 1.50), 0.10, 0.10, "timber_dark")
	for k in range(4):
		slab(h, "shell_gold" if k == 9 else "plank_teal", [V(-0.20 + 0.29 * k, -0.62, 1.52), V(-0.20 + 0.29 * k, 0, 1.60 + rnd(-0.02, 0.02)), V(-0.20 + 0.29 * k, 0.62, 1.52)], (0, 0, 1), 0.27, 0.055, 0.06)
	m0, md = V(-0.75, 0.0, 0.9), V(-0.12, 0.10, 1).normalized()
	slab(h, "timber", [m0, m0 + md * 0.8, m0 + md * 1.65], (1, 0, 0), 0.20, 0.18, 0.12)
	yd = m0 + md * 1.35
	slab(h, "timber_dark", [yd + V(0.30, -0.15, -0.06), yd, yd + V(-0.85, 0.12, 0.14)], (0, 0, 1), 0.12, 0.10, 0.06)
	lashing(h, yd, md, 0.15, 5, 0.030)
	leaf(h, "sail", [yd + V(-0.12 - 0.55 * t, 0.05, -0.05 - 0.62 * t + 0.10 * math.sin(t * 7)) for t in [i / 7 for i in range(8)]], 0.55, (0.6, 0, 0.8), 0.25, 0.85)
	chain(h, [yd + V(-0.80, 0.12, 0.10), yd + V(-0.84, 0.12, -0.16)], 0.045, 0.014, "bronze")
	dead_lantern(h, yd + V(-0.84, 0.12, -0.10), 1.5)
	# net, floats and rope over the side
	for sy in (-1, 1):
		for k in range(7):
			t = 0.10 + 0.05 * k
			pts = [at(t + 0.02 * math.sin(j), 1.0 - 0.14 * j, sy) + V(0, sy * (0.07 + 0.03 * math.sin(j * 1.4)), 0) for j in range(6)]
			tube(h, "rope", pts, 0.014, n=4)
		for j in range(5):
			tube(h, "rope", [at(0.10 + 0.05 * k, 0.98 - 0.15 * j, sy) + V(0, sy * 0.10, -0.03 * math.sin(k * 1.5)) for k in range(7)], 0.014, n=4)
		rope(h, [at(0.44 + 0.09 * k, 1.0, sy) + V(0, sy * 0.08, -0.22 * math.sin(math.pi * (k % 3) / 2.0) - 0.02) for k in range(7)], 0.030)
	for t, r, sy in ((0.36, 0.17, -1), (0.18, 0.13, -1), (0.40, 0.15, 1)):
		q = at(t, 0.70, sy) + V(0, sy * (r + 0.05), 0)
		sphere(h, "float_red", r, q, seg=14, rings=10)
		torus(h, "rope", r * 1.02, 0.018, q, rot=(90, 0, 20), seg=16, segr=4)
		rope(h, [q + V(0, 0, r), at(t, 1.0, sy) + V(0, sy * 0.05, 0.03)], 0.018)
	tilt(h, n0, (0, 0.30, 1.22), (0, 0, 0))
	# turn it so the bow (its +x) looks forward (-y) and rides up
	Mh = Matrix.Translation(V(0, 0.42, 0.98)) @ Euler((math.radians(-13), 0, 0)).to_matrix().to_4x4() @ Euler((0, 0, math.radians(-90))).to_matrix().to_4x4() @ Matrix.Translation(V(0, -0.30, -1.22))
	for bm, _, _ in P(h).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Mh, verts=bm.verts)
	for sx in (-1, 1):
		for k in range(8):
			barn(b, V(sx * rnd(0.80, 1.02), rnd(-0.75, 0.1), rnd(1.28, 1.50)), (sx, -0.3, 0.6), rnd(0.10, 0.17), n=7)
		weed(b, (sx * 0.95, 0.5, 1.40), 1.0, 5, (sx * 0.18, 0.1, 0), 0.22)
		weed(b, (sx * 0.80, -0.60, 1.42), 0.6, 3, (sx * 0.10, -0.1, 0), 0.17)
	ribbons(b, (0, 1.9, 1.05), 6, 0.9, w=0.22, spread=0.8)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((0, 1.34, 0.185), (26, 1.34, 0.18), (52, 1.24, 0.165))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.78, -0.12 + i * 0.34, 0.95), side, ang, reach, r, 0.44, mats=("shell_red", "shell_teal"), rim="shell_gold")
			legs.append((nm, side, out))
	claws = []
	for side, s in ((-1, 1.12), (1, 0.94)):
		cn = "claw_" + ("L" if side < 0 else "R")
		pincer(cn, "body", (side * 0.70, -0.66, 0.98), (side * 0.98, -1.20, 0.74), side, s, yaw=side * -12, tilt=-4, mats=("shell_red", "shell_teal"), rim="shell_gold", teeth=5, armour=16, seg=12)
		claws.append((cn, side))
		barn_patch(cn, Dome(P(cn).pivot + V(side * 0.32, -0.86, -0.22), (0.46 * s, 0.50 * s, 0.34 * s)), (side * 0.4, 0.1, 1), 5, 0.12, 0.25)
	build_objects()
	sp = crab_walk_spec("wreckback", legs, claws, bob=0.06, step=12, lift=14)
	for nm in ("walk", "walk_b", "idle"):
		sp[nm][1]["hull"] = lambda ph: (None, (S(ph, 1.2, 0.1), S(ph, 2.0), 0), None)
	anims(sp)
	export("wreckback", ao_dist=0.6)


ALL = {"skipper": skipper, "buoy": buoy, "stalker": stalker, "wreckback": wreckback}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
