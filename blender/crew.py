"""Chapter 2's friends, from their sheets: the Navigator and her Cartographer's Hut, the Scout Otter and the Tide Eel.
Front = -Y, feet on the ground."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import *
from people import cloth, lock, curl, boots, fist, goggles, lantern_big, pouch, buckle, walk_spec, limbs
from pets import glow_eye
from towers import wave, star, around, beam, bolt, hang, arch_window, foot_lantern
from buildings import ashlar, door_arch, tile_roof, barrel_on, crate_on, coil

kit.PAL.update({
	"coat_teal":  ((0.075, 0.27, 0.285), 0.85, 0.0, None, 0, 0.10),
	"otter":      ((0.33, 0.215, 0.145), 0.75, 0.0, None, 0, 0.10),
	"otter_dark": ((0.215, 0.140, 0.100), 0.75, 0.0, None, 0, 0.10),
	"otter_pale": ((0.80, 0.68, 0.52), 0.8, 0.0, None, 0, 0.10),
	"tide_dark":  ((0.055, 0.115, 0.165), 0.35, 0.0, (0.02, 0.10, 0.14), 0.25, 0.0),
	"tide_glow":  ((0.25, 0.85, 0.85), 0.3, 0.0, (0.10, 0.75, 0.80), 1.0, 0.0),
	"petal_tide": ((0.13, 0.52, 0.62), 0.5, 0.0, (0.05, 0.40, 0.50), 0.5, 0.0),
	"petal_mauve": ((0.38, 0.34, 0.68), 0.5, 0.0, (0.20, 0.16, 0.50), 0.4, 0.0),
	"hair_white": ((0.86, 0.84, 0.80), 0.9, 0.0, None, 0, 0.05),
	"hair_nut":   ((0.30, 0.145, 0.075), 0.85, 0.0, None, 0, 0.10),
	"hair_nut2":  ((0.42, 0.20, 0.10), 0.85, 0.0, None, 0, 0.10),
})


# ------------------------------------------------------------------ the Navigator
def navigator():
	reset(430)
	part("root")
	hip = 0.66
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.120
		part("leg_" + nm, "root", (x, 0, hip))
		tube("leg_" + nm, "grey_cloth", [(x, 0, hip + 0.04), (x * 1.06, -0.004, hip - 0.14), (x * 1.02, 0, 0.36)], [0.112, 0.112, 0.088], n=10, tint=0.7)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.38))
		tube("shin_" + nm, "leather", [(x, 0, 0.42), (x, 0.004, 0.32), (x, 0.012, 0.18)], [0.086, 0.094, 0.082], n=10, tint=0.75)
		for z in (0.38, 0.28):
			torus("shin_" + nm, "leather", 0.092, 0.013, (x, 0.004, z), seg=12, segr=4, tint=1.2)
			box("shin_" + nm, "brass", (0.035, 0.014, 0.030), (x, -0.094, z), bevel=0.004)
		boots("shin_" + nm, x, 1.02)
	part("body", "root", (0, 0, hip))
	b = "body"
	lathe(b, "coat_teal", [(0.0, 0.64), (0.235, 0.64), (0.262, 0.76), (0.245, 0.88), (0.262, 1.00), (0.275, 1.11), (0.215, 1.215), (0.12, 1.255), (0.0, 1.26)], n=24, scale=(1.0, 0.80, 1.0))
	cloth(b, "coat_teal", [(0.262, 0.86), (0.305, 0.72), (0.365, 0.56), (0.425, 0.40)], -74, 254, 8, 0.032, 1.0, 0.88, nu=56, trim="cream", trim_r=0.013, back="lining", ragged=0.008)
	# the wave worked round the hem and on the breast
	for a in (-62, -20, 28, 90, 152, 200, 242):
		q = math.radians(a)
		c = V(math.cos(q) * 0.418, math.sin(q) * 0.370, 0.50)
		wave(b, c, (-math.sin(q), math.cos(q), 0), (0, 0, 1), 0.082, "cream", 0.012)
	# coat front: turned back edges, brass buttons, wide belt
	for sx in (-1, 1):
		slab(b, "lining", [V(sx * 0.045, -0.222, 0.98), V(sx * 0.090, -0.222, 1.10), V(sx * 0.115, -0.165, 1.20)], (sx * 0.1, -1, 0.2), [0.05, 0.095, 0.075], 0.018, 0, 1.2)
		for k in range(3):
			sphere(b, "brass", 0.019, (sx * 0.082, -0.218 + 0.002 * k, 1.02 - k * 0.065), scale=(1, 0.6, 1), seg=8, rings=5)
	lathe(b, "leather", [(0.258, 0.825), (0.276, 0.83), (0.276, 0.895), (0.258, 0.90)], n=26, scale=(1.0, 0.82, 1.0), tint=0.95)
	buckle(b, (0.020, -0.232, 0.862), 0.095, 0.085)
	pouch(b, (-0.215, -0.170, 0.785), 0.140, 0.150, 0.080, 40)
	pouch(b, (0.248, -0.060, 0.790), 0.120, 0.130, 0.075, 82)
	# her compass, swinging from the belt
	cp = V(0.112, -0.262, 0.720)
	tube(b, "brass", [(0.105, -0.232, 0.840), cp + V(0, 0.004, 0.078)], 0.007, n=4)
	lathe(b, "brass", [(0.0, 0.0), (0.066, 0.0), (0.074, 0.010), (0.074, 0.026), (0.062, 0.030), (0.058, 0.020), (0.0, 0.020)], cp, n=20, rot=(82, 0, 0), smooth=False)
	cyl(b, "cream", 0.058, 0.004, cp + V(0, -0.024, 0.002), rot=(82, 0, 0), n=18)
	for a in range(4):
		m = a * math.pi / 2
		tube(b, "knit_red" if a == 1 else "iron", [cp + V(0, -0.030, 0.003), cp + V(math.cos(m) * 0.044, -0.030, 0.003 + math.sin(m) * 0.044)], [0.009, 0.001], n=4)
	# the coil of rope over her shoulder, and the strap across
	for k in range(4):
		r_ = 0.40 + 0.022 * k
		pts = [V(math.cos(a) * 0.255 * (1 + 0.05 * k) + 0.02, math.sin(a) * (0.235 + 0.012 * k), 0.985 + math.cos(a) * -0.235 - 0.03 * k + 0.02 * math.sin(3 * a)) for a in [i / 26 * 2 * math.pi for i in range(27)]]
		tube(b, "rope", pts, 0.026, n=6, tint=[1.0, 0.88, 1.1, 0.95][k])
	tube(b, "leather", [(0.205, -0.075, 1.205), (0.115, -0.205, 1.10), (-0.05, -0.232, 0.98), (-0.20, -0.180, 0.88)], [0.022] * 4, n=5, tint=0.85)
	# jersey collar and a teal kerchief streaming behind
	lathe(b, "knit_cream", [(0.125, 1.215), (0.135, 1.245), (0.120, 1.285), (0.098, 1.300)], n=18)
	cloth(b, "coat_teal", [(0.165, 1.205), (0.225, 1.245), (0.255, 1.215), (0.245, 1.165)], -58, 238, 3, 0.012, 1.0, 0.92, nu=30, back="lining", trim="cream", trim_r=0.010)
	for sg, dz in ((-1, 0.0), (1, -0.07)):
		pts = [V(-0.10 - 0.42 * t, 0.13 + 0.34 * t, 1.235 + dz + 0.05 * math.sin(t * 6 + sg)) for t in [i / 7 for i in range(8)]]
		slab(b, "scarf_teal", pts, (0.4, 0.3, 1), [0.06, 0.075, 0.085, 0.09, 0.088, 0.08, 0.055, 0.01], 0.014, 0, 1.0 + 0.1 * sg)
	# head
	part("head", "body", (0, 0, 1.27))
	h = "head"
	hc = V(0, -0.020, 1.470)
	sphere(h, "skin", 0.196, hc, scale=(0.96, 0.95, 1.06), seg=22, rings=15, tint=0.94)
	sphere(h, "skin", 0.098, hc + V(0, -0.070, -0.128), scale=(1.05, 1.0, 0.75), seg=12, rings=8, tint=0.94)
	tube(h, "skin", [hc + V(0, -0.182, 0.022), hc + V(0, -0.208, -0.020), hc + V(0, -0.196, -0.036)], [0.016, 0.024, 0.018], n=7, tint=0.92)
	for sx in (-1, 1):
		e = hc + V(sx * 0.070, -0.166, 0.022)
		sphere(h, "white", 0.036, e, scale=(1.0, 0.42, 0.95), rot=(0, 0, sx * 18), seg=12, rings=8)
		sphere(h, "iris", 0.024, e + V(-sx * 0.002, -0.011, 0), scale=(1, 0.5, 1.05), seg=10, rings=7)
		sphere(h, "eye_dark", 0.014, e + V(-sx * 0.002, -0.018, 0), scale=(1, 0.6, 1.05), seg=8, rings=6)
		sphere(h, "white", 0.0072, e + V(0.009, -0.025, 0.012), seg=6, rings=4)
		tube(h, "hair_nut", [e + V(-sx * 0.034, -0.006, 0.030), e + V(sx * 0.004, -0.014, 0.041), e + V(sx * 0.038, 0.008, 0.026)], [0.007, 0.009, 0.004], n=4, tint=0.6)
		tube(h, "hair_nut", [e + V(-sx * 0.036, -0.006, 0.058), e + V(sx * 0.006, -0.014, 0.078), e + V(sx * 0.046, 0.012, 0.062)], [0.010, 0.013, 0.005], n=4)
		sphere(h, "knit_red", 0.028, hc + V(sx * 0.112, -0.143, -0.040), scale=(1, 0.40, 0.7), seg=8, rings=5, tint=1.3)
		sphere(h, "skin", 0.036, hc + V(sx * 0.186, 0.005, -0.015), scale=(0.5, 0.85, 1.15), seg=8, rings=6, tint=0.90)
		torus(h, "brass", 0.026, 0.0065, hc + V(sx * 0.196, -0.004, -0.076), rot=(0, 90, 20), seg=14, segr=5)
	tube(h, "mouth", [hc + V(-0.048, -0.180, -0.082), hc + V(0, -0.193, -0.098), hc + V(0.052, -0.178, -0.076)], [0.006, 0.010, 0.006], n=5)
	# hair: a big wind-blown knot of curls with a white streak over her brow
	sphere(h, "hair_nut", 0.208, hc + V(0, 0.026, 0.030), scale=(1.0, 0.98, 1.0), seg=18, rings=12, tint=0.7)
	tie = hc + V(0.02, 0.130, 0.170)
	for k in range(20):
		a = math.radians(-168 + 336 * k / 19 + 90)
		d = V(math.cos(a), math.sin(a), 0)
		lo = hc + V(d.x * 0.198, d.y * 0.192 + 0.016, 0.072 if d.y < -0.2 else -0.045 - 0.03 * (k % 2))
		mid = hc + V(d.x * 0.186, d.y * 0.17 + 0.036, 0.185)
		streak = d.y < -0.45 and -0.05 < d.x < 0.62
		lock(h, "hair_white" if streak else ("hair_nut" if k % 3 else "hair_nut2"), list(reversed(bez(lo, mid + V(d.x, d.y, 0) * 0.04, tie, 7))), 0.046, 6)
	g = math.pi * (3 - math.sqrt(5))
	for k in range(26):
		zz = 1 - (k + 0.5) / 26 * 1.5
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = V(math.cos(g * k) * rr, math.sin(g * k) * rr * 0.9 + 0.36, zz + 0.10).normalized()
		curl(h, "hair_white" if k % 7 == 3 else ("hair_nut" if k % 3 else "hair_nut2"), tie + V(0, 0.030, 0.010) + d * 0.04, d, 0.190 * rnd(0.8, 1.2), 0.042, 1.0, 0.058, 6, k * 1.7)
	for sx in (-1, 1):
		for k in range(3):
			curl(h, "hair_nut" if k % 2 else "hair_nut2", hc + V(sx * 0.180, -0.050 + 0.055 * k, 0.040), V(sx * 0.45, -0.10, -0.9), 0.190 - 0.02 * k, 0.027, 1.1, 0.038, 5, k * 2.1 + sx)
	curl(h, "hair_white", hc + V(0.075, -0.185, 0.130), V(0.75, -0.25, -0.65), 0.150, 0.026, 0.9, 0.034, 5, 1.0)
	curl(h, "hair_nut", hc + V(-0.070, -0.190, 0.130), V(-0.75, -0.25, -0.60), 0.125, 0.024, 0.9, 0.030, 5, 2.0)
	pts = [hc + V(math.cos(a) * 0.222, math.sin(a) * 0.214 + 0.010, 0.120 + 0.045 * -math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(25)]]
	tube(h, "leather", pts, 0.017, n=5)
	goggles(h, hc + V(0, -0.206, 0.190), (0, -0.78, 0.64), 0.078, 0.92)
	# arms: teal sleeves with a cream wave, thick sheepskin cuffs, gloves
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.262, 0.0, 1.145)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.085, 0.010, -0.225)
		hd = el + V(sd * 0.030, -0.035, -0.235)
		tube("arm_" + nm, "coat_teal", [sh + V(-sd * 0.02, 0, 0.035), sh.lerp(el, 0.5) + V(sd * 0.012, 0, 0), el], [0.090, 0.092, 0.084], n=10)
		wave("arm_" + nm, sh.lerp(el, 0.45) + V(sd * 0.100, -0.015, 0), (0, sd * 1.0, 0), (0, 0, 1), 0.060, "cream", 0.011)
		part("fore_" + nm, "arm_" + nm, el)
		tube("fore_" + nm, "coat_teal", [el + V(0, 0, 0.012), el.lerp(hd, 0.45)], [0.084, 0.088], n=10, tint=0.96)
		tube("fore_" + nm, "knit_cream", [el.lerp(hd, 0.40), el.lerp(hd, 0.48), el.lerp(hd, 0.66), el.lerp(hd, 0.72)], [0.085, 0.104, 0.106, 0.084], n=12)
		tube("fore_" + nm, "leather", [el.lerp(hd, 0.66), el.lerp(hd, 0.96)], [0.052, 0.048], n=8, tint=0.8)
		fist("fore_" + nm, hd + V(0, -0.004, -0.012), 0.92, "leather", "skin", sd)
	# the chart she is always looking at, held in both hands (only while reading)
	part("chart", "body", (0, -0.30, 1.0))
	bm_pts = [V(-0.24 + 0.48 * t, -0.42 - 0.03 * math.sin(t * math.pi), 0.98) for t in [i / 8 for i in range(9)]]
	slab("chart", "parchment" if "parchment" in kit.PAL else "cream", bm_pts, (0, -1, 0.55), 0.36, 0.010, 0, 1.0)
	for sx in (-1, 1):
		cyl("chart", "cream", 0.022, 0.38, (sx * 0.245, -0.40, 0.80), rot=(-28, 0, 0), n=9)
	build_objects()
	gone = lambda ph: (None, None, (0.001, 0.001, 0.001))
	here = lambda ph: (None, None, (1, 1, 1))
	hide = {"chart": gone}
	walk, idle = walk_spec(27, 38, 24, 20, 0.035, 4.5, extra_walk=hide, extra_idle=hide)
	read = dict(hide, **{"chart": here, "arm_L": lambda ph: (None, (34 + S(ph, 2), 0, 14), None), "arm_R": lambda ph: (None, (34 + S(ph, 2), 0, -14), None),
		"fore_L": lambda ph: (None, (58, 0, 12), None), "fore_R": lambda ph: (None, (58, 0, -12), None), "head": lambda ph: (None, (14 + S(ph, 2), 0, S(ph, 7)), None),
		"body": lambda ph: ((0, 0, S(ph, 0.006)), None, None)})
	point = dict(hide, **{"arm_R": lambda ph: (None, (92 + S(ph, 3), 0, -10), None), "fore_R": lambda ph: (None, (4, 0, 0), None), "head": lambda ph: (None, (-6, 0, -10), None),
		"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.010))), (0, 0, -6), None), "fore_L": lambda ph: (None, (20, 0, 0), None)})
	anims(limbs({"walk": (17, walk), "idle": (64, idle), "read": (72, read), "point": (24, point)}), n=14)
	export("navigator", ao_dist=0.20, ao_k=0.55)


# ------------------------------------------------------------------ the Cartographer's Hut
def hut():
	"""a tiny round stone house under a cone of slates: green door, lattice windows, a compass rose in the wall, a teal flag"""
	reset(260)
	p = "hut"
	part(p)
	R0, H = 1.42, 1.62
	ashlar(p, R0 + 0.24, R0 + 0.20, -0.25, 0.16, [("lh_grey", 2), ("stone", 1)], row=0.20, blen=0.50, bev=0.035, jit=0.03)
	cyl(p, "stone_dark", R0 + 0.16, 0.04, (0, 0, 0.13), n=30)
	ashlar(p, R0, R0 - 0.03, 0.16, H, [("lh_warm", 3), ("lh_grey", 2), ("stone_pale", 1.4)], row=0.235, blen=0.42, bev=0.028, jit=0.022)
	lathe(p, "timber", [(R0 + 0.02, H - 0.02), (R0 + 0.10, H), (R0 + 0.10, H + 0.10), (R0, H + 0.10)], n=30, smooth=False)
	# the slates, ring on ring
	Rr, zr, top = R0 + 0.36, H + 0.02, H + 1.10
	rows = 7
	for i in range(rows):
		t0, t1 = i / rows, (i + 1.35) / rows
		r0, r1 = Rr * (1 - t0) + 0.12 * t0, max(0.10, Rr * (1 - t1) + 0.12 * t1)
		z0, z1 = zr + (top - zr) * t0, zr + (top - zr) * min(1.0, t1)
		n = max(7, round(2 * math.pi * r0 / 0.31))
		for k in range(n):
			a = (k + (0.5 if i % 2 else 0)) / n * 2 * math.pi
			u = V(math.cos(a), math.sin(a), 0)
			slab(p, "slate", [u * (r0 + rnd(0, 0.04)) + V(0, 0, z0 + rnd(-0.01, 0.01)), u * r1 + V(0, 0, z1)], u * 0.6 + V(0, 0, 0.8), [2 * math.pi * r0 / n * 0.96, 2 * math.pi * r1 / n * 1.02], 0.045, 0.012, rnd(0.72, 1.25))
	lathe(p, "mortar", [(Rr - 0.10, zr - 0.02), (0.05, top - 0.04)], n=24)
	lathe(p, "brass_old", [(0.20, 0.0), (0.21, 0.05), (0.12, 0.12), (0.06, 0.16), (0.0, 0.16)], (0, 0, top - 0.06), n=16, smooth=False)
	sphere(p, "brass", 0.105, (0, 0, top + 0.16), seg=12, rings=8)
	tube(p, "brass", [(0, 0, top + 0.24), (0, 0, top + 0.44)], [0.030, 0.006], n=6)
	# front: the green door under a stone arch, lanterns either side
	door_arch(p, (0, -R0 - 0.06, 0.14), 0.74, 1.24, wood="wood_teal", steps=2, trim="lh_warm")
	for sx in (-1, 1):
		a = -math.pi / 2 + sx * 0.52
		q = around(R0 + 0.02, a, 1.22)
		u = V(math.cos(a), math.sin(a), 0)
		beam(p, q, q + u * 0.26 + V(0, 0, 0.06), 0.045, 0.045, "timber")
		hang(p, q + u * 0.22 + V(0, 0, 0.05), (u.x, u.y, 0), 0.05, 0.85, 0.0)
	for a in (-math.pi / 2 + 1.12, -math.pi / 2 - 1.12, math.pi / 2 + 0.9):
		arch_window(p, around(R0 + 0.01, a, 0.62), 0.42, 0.64, rot=a + math.pi / 2)
	# a teal awning over the window on her right
	a = -math.pi / 2 + 1.12
	u, v = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
	c0 = u * (R0 + 0.03) + V(0, 0, 1.52)
	slab(p, "canvas_teal", [c0, c0 + u * 0.22 - V(0, 0, 0.05), c0 + u * 0.42 - V(0, 0, 0.16), c0 + u * 0.46 - V(0, 0, 0.27)], u * 0.4 + V(0, 0, 1), [0.72, 0.76, 0.78, 0.78], 0.020, 0.02, 1.0)
	for sg in (-1, 1):
		tube(p, "rope", [c0 + v * sg * 0.38 + u * 0.44 - V(0, 0, 0.18), u * (R0 + 0.02) + v * sg * 0.52 + V(0, 0, 0.98)], 0.012, n=4)
	# the compass rose set in the back-left wall
	a = math.pi - 0.55
	u, v = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
	c = u * (R0 + 0.035) + V(0, 0, 0.98)
	rt = rot_to(u)
	torus(p, "brass_old", 0.40, 0.045, c, rot=rt, seg=30, segr=6)
	torus(p, "brass", 0.22, 0.020, c + u * 0.01, rot=rt, seg=22, segr=5)
	for k in range(8):
		m = k * math.pi / 4
		d = v * math.cos(m) + V(0, 0, math.sin(m))
		s = v * -math.sin(m) + V(0, 0, math.cos(m))
		L = 0.37 if k % 2 == 0 else 0.22
		slab(p, "brass", [c + u * 0.03, c + d * L * 0.4 + u * 0.035, c + d * L + u * 0.02], u, [0.02, 0.10 if k % 2 == 0 else 0.07, 0.004], 0.022, 0.03)
	# the flag with her star on it
	fp = around(R0 * 0.72, 0.55, H + 0.55)
	cyl(p, "timber", 0.032, 1.30, fp - V(0, 0, 0.1), n=8)
	for z in (0.1, 0.62, 1.12):
		torus(p, "brass_old", 0.038, 0.012, fp + V(0, 0, z), seg=10, segr=4)
	sphere(p, "brass", 0.055, fp + V(0, 0, 1.24), seg=10, rings=7)
	part("flag", p, fp + V(0, 0, 1.0))
	pts = [fp + V(0.03 + 0.80 * t, 0.07 * math.sin(t * 6.5) * t, 0.90 - 0.05 * t + 0.02 * math.sin(t * 5)) for t in [i / 9 for i in range(10)]]
	slab("flag", "canvas_teal", pts, (0, -1, 0), [0.46, 0.46, 0.46, 0.45, 0.45, 0.45, 0.44, 0.44, 0.42, 0.36], 0.020, 0.0, 1.05)
	for sg in (-1, 1):
		sc = pts[4]
		for k in range(8):
			m = k * math.pi / 4
			L = 0.15 if k % 2 == 0 else 0.085
			tube("flag", "gold" if "gold" in kit.PAL else "brass", [sc + V(0, sg * 0.022, 0), sc + V(math.cos(m) * L, sg * 0.024, math.sin(m) * L)], [0.018, 0.002], n=4)
	# her things about the walls: rolled charts in a barrel, a chest, a rope, a net float, her telescope on its legs
	part(p)
	barrel_on(p, (-1.42, -1.12, 0.0), 0.62)
	for k in range(5):
		a = k * 1.3
		cyl(p, "cream", 0.036, 0.62, (-1.42 + math.cos(a) * 0.10, -1.12 + math.sin(a) * 0.10, 0.30), rot=(rnd(-9, 9), rnd(-9, 9), 0), n=8, tint=rnd(0.85, 1.05))
	crate_on(p, V(1.55, -1.02, 0.0), 0.46, 24)
	coil(p, (1.10, -1.72, 0.0), 0.20, 3, 0.036)
	sphere(p, "canvas_teal", 0.17, (1.86, -0.62, 0.16), seg=14, rings=10)
	for k in range(3):
		torus(p, "rope", 0.174, 0.014, (1.86, -0.62, 0.16), rot=(60 * k, 90 * (k % 2), 30 * k), seg=18, segr=4)
	t0 = V(-1.92, -0.45, 0.92)
	for k in range(3):
		a = k * 2.1 + 0.4
		beam(p, t0, V(t0.x + math.cos(a) * 0.36, t0.y + math.sin(a) * 0.36, 0.0), 0.040, 0.040, "timber")
	d = V(-0.55, -0.45, 0.36).normalized()
	rt = rot_to(d)
	for r_, l0, l1, m in ((0.060, -0.34, -0.02, "brass_old"), (0.072, -0.02, 0.26, "brass"), (0.084, 0.26, 0.50, "brass_old")):
		cyl(p, m, r_, l1 - l0, t0 + V(0, 0, 0.09) + d * l0, rot=rt, n=14, bevel=0.006)
	torus(p, "brass", 0.086, 0.012, t0 + V(0, 0, 0.09) + d * 0.50, rot=rt, seg=16, segr=5)
	cyl(p, "lens", 0.076, 0.01, t0 + V(0, 0, 0.09) + d * 0.495, rot=rt, n=14)
	for k in range(9):
		a = math.pi * 0.5 + rnd(-1.3, 1.3)
		weed(p, around(R0 + 0.03, a, rnd(0.5, 1.3)), 0.5, 3, tuple(around(0.05, a, 0)), 0.09)
	build_objects()
	anims({"idle": (60, {"flag": lambda ph: (None, (0, 0, S(ph, 14) + S(ph * 2, 5)), None)})}, n=12)
	export("carto_hut")


# ------------------------------------------------------------------ the Scout Otter
def otter():
	reset(490)
	part("root")
	part("body", "root", (0, 0.08, 0.30))
	b = "body"
	# a long low body on four short legs, chest up
	spine = [V(0, 0.42, 0.27), V(0, 0.24, 0.315), V(0, 0.05, 0.325), V(0, -0.12, 0.37), V(0, -0.20, 0.46)]
	tube(b, "otter", spine, [0.120, 0.165, 0.160, 0.150, 0.118], n=16)
	sphere(b, "otter", 0.150, spine[0] + V(0, 0.01, 0), scale=(0.95, 0.9, 0.95), seg=14, rings=9)
	tube(b, "otter_pale", [V(0, 0.18, 0.215), V(0, 0.0, 0.235), V(0, -0.16, 0.315), V(0, -0.262, 0.44)], [0.085, 0.105, 0.112, 0.092], n=12)
	def fur(p, mat, a, d, L, w):
		tube(p, mat, [a, V(a) + V(d) * L * 0.6 + V(0, 0, 0.012), V(a) + V(d) * L], [w, w * 0.8, 0.002], n=5, tint=rnd(0.8, 1.2))
	for k in range(46):
		t = rnd(0, 1) * 3.6
		i = int(t)
		q = spine[i].lerp(spine[i + 1], t - i)
		a = rnd(-0.4, math.pi + 0.4)
		r_ = 0.150
		o = V(math.cos(a), 0, math.sin(a))
		fur(b, "otter" if k % 3 else "otter_dark", q + o * r_ * 0.92, (o.x * 0.35, 0.95, -0.25), 0.085, 0.018)
	part("tail", "body", (0, 0.50, 0.26))
	tube("tail", "otter_dark", [(0, 0.48, 0.26), (0.03, 0.66, 0.20), (0.05, 0.84, 0.13), (0.02, 1.02, 0.12), (-0.03, 1.14, 0.16)], [0.092, 0.080, 0.062, 0.040, 0.012], n=11)
	for sx, y, nm in ((-1, 0.36, "leg_BL"), (1, 0.36, "leg_BR"), (-1, -0.12, "leg_FL"), (1, -0.12, "leg_FR")):
		q = V(sx * 0.112, y, 0.24)
		part(nm, "body", q)
		tube(nm, "otter", [q + V(-sx * 0.02, 0, 0.05), q + V(sx * 0.018, 0.012, -0.09), V(q.x + sx * 0.012, y - 0.004, 0.045)], [0.082 if y > 0 else 0.066, 0.058, 0.042], n=10)
		for k in range(4):
			a = math.radians(-34 + 23 * k)
			f = V(q.x + sx * 0.012, y - 0.01, 0.030)
			tube(nm, "otter_dark", [f, f + V(math.sin(a) * 0.06, -math.cos(a) * 0.06, -0.006), f + V(math.sin(a) * 0.085, -math.cos(a) * 0.09, -0.018)], [0.028, 0.023, 0.012], n=6)
	# teal scarf with a brass lighthouse pin, ends flying
	n0 = V(0, -0.215, 0.535)
	for k, (r_, dz, th) in enumerate(((0.128, -0.045, 0.044), (0.122, 0.010, 0.042))):
		tube(b, "scarf_teal", [n0 + V(math.cos(a) * r_, math.sin(a) * r_ * 0.95, dz - 0.030 * math.sin(a) + 0.010 * math.sin(3 * a + k)) for a in [i / 20 * 2 * math.pi for i in range(21)]], [th * (1 + 0.12 * math.sin(i * 1.9 + k)) for i in range(21)], n=7, tint=[0.95, 1.12][k])
	for sg, dz in ((-1, 0.02), (1, -0.05)):
		pts = [n0 + V(sg * (0.05 + 0.05 * t), 0.09 + 0.44 * t, dz + 0.10 * t + 0.05 * math.sin(t * 6 + sg)) for t in [i / 8 for i in range(9)]]
		slab(b, "scarf_teal", pts, (sg * 0.35, -0.2, 1), [0.07, 0.085, 0.095, 0.105, 0.110, 0.108, 0.10, 0.075, 0.02], 0.014, 0, 1.0 + 0.12 * sg)
		wave(b, pts[5] + V(0, 0, 0.012), (0, 1, 0.1), (1, 0, 0), 0.052, "cream", 0.008)
	pn = V(0, -0.362, 0.470)
	torus(b, "brass", 0.040, 0.009, pn, rot=(78, 0, 0), seg=18, segr=5)
	cyl(b, "coat_teal", 0.036, 0.008, pn + V(0, 0.006, 0), rot=(78, 0, 0), n=16)
	slab(b, "cream", [pn + V(0, -0.006, -0.022), pn + V(0, -0.006, 0.012), pn + V(0, -0.006, 0.026)], (0, -1, 0), [0.022, 0.014, 0.004], 0.006)
	for sx in (-1, 1):
		tube(b, "rope", [pn + V(sx * 0.010, -0.004, -0.038), pn + V(sx * 0.020, -0.010, -0.085)], 0.007, n=4)
		leaf(b, "cream", [pn + V(sx * 0.020, -0.012, -0.085 - 0.010 * k) for k in range(4)], 0.034, (0, -1, 0), 0)
	# saddle bags
	for sx in (-1, 1):
		pouch(b, (sx * 0.178, 0.16, 0.315), 0.075, 0.140, 0.170, 0)
		star(b, (sx * 0.220, 0.16, 0.325), (sx, 0, 0.1), 0.032, 0.5) if sx < 0 else None
	tube(b, "leather", [V(math.cos(a) * 0.172, 0.16, 0.315 + math.sin(a) * 0.172) for a in [i / 16 * 2 * math.pi for i in range(17)]], 0.016, n=5)
	# head, looking up a little
	part("head", "body", (0, -0.20, 0.56))
	h = "head"
	hc = V(0, -0.262, 0.690)
	sphere(h, "otter", 1.0, hc, scale=(0.158, 0.165, 0.142), seg=20, rings=13)
	sphere(h, "otter_pale", 1.0, hc + V(0, -0.050, -0.052), scale=(0.135, 0.135, 0.092), seg=16, rings=10)
	for sx in (-1, 1):
		sphere(h, "otter_pale", 1.0, hc + V(sx * 0.044, -0.152, -0.030), scale=(0.058, 0.048, 0.044), seg=12, rings=8, tint=1.08)
		sphere(h, "otter_pale", 1.0, hc + V(sx * 0.076, -0.108, 0.026), scale=(0.046, 0.036, 0.046), seg=10, rings=7)
		e = hc + V(sx * 0.074, -0.132, 0.036)
		sphere(h, "eye_dark", 0.032, e, scale=(1, 0.7, 1.05), seg=12, rings=8)
		sphere(h, "white", 0.0100, e + V(0.008, -0.022, 0.014), seg=6, rings=4)
		sphere(h, "white", 0.0050, e + V(-0.010, -0.022, -0.010), seg=5, rings=4)
		sphere(h, "otter_dark", 0.040, hc + V(sx * 0.138, 0.030, 0.062), scale=(0.55, 0.9, 1.0), seg=9, rings=7)
		sphere(h, "otter_pale", 0.022, hc + V(sx * 0.146, 0.012, 0.060), scale=(0.5, 0.7, 1.0), seg=7, rings=5, tint=0.8)
		for k in range(3):
			a = hc + V(sx * 0.062, -0.180, -0.026 - 0.013 * k)
			tube(h, "white", [a, a + V(sx * 0.080, -0.020, 0.012 - 0.018 * k), a + V(sx * 0.150, 0.010, 0.004 - 0.034 * k)], [0.0038, 0.0030, 0.0012], n=3)
	sphere(h, "eye_dark", 1.0, hc + V(0, -0.196, -0.004), scale=(0.034, 0.022, 0.022), seg=10, rings=7)
	sphere(h, "mouth", 1.0, hc + V(0, -0.158, -0.080), scale=(0.030, 0.026, 0.018), seg=10, rings=6)
	# the little lamp it carries in its front paw: clean amber light
	part("lamp", "leg_FR", (0.13, -0.18, 0.10))
	lantern_big("lamp", (0.205, -0.200, 0.330), 0.74)
	build_objects()
	lope = {"body": lambda ph: ((0, 0, abs(S(ph, 0.055))), (S(ph, 9, 0.1), 0, S(ph, 3)), None), "head": lambda ph: (None, (-S(ph, 9, 0.1) - 4, 0, -S(ph, 3)), None),
		"tail": lambda ph: (None, (S(ph, 16, 0.35), 0, S(ph, 10)), None),
		"leg_FL": lambda ph: (None, (S(ph, 38), 0, 0), None), "leg_FR": lambda ph: (None, (S(ph, 38, 0.12), 0, 0), None),
		"leg_BL": lambda ph: (None, (-S(ph, 38, 0.05), 0, 0), None), "leg_BR": lambda ph: (None, (-S(ph, 38, 0.17), 0, 0), None)}
	idle = {"body": lambda ph: ((0, 0, S(ph, 0.006)), None, None), "head": lambda ph: (None, (-8 + S(ph, 5, 0.1), S(ph, 6), S(ph, 20, 0.2)), None), "tail": lambda ph: (None, (0, 0, S(ph, 16)), None),
		"leg_FR": lambda ph: (None, (-26 + S(ph, 4), 0, 0), None)}
	anims({"walk": (15, lope), "idle": (60, idle)}, n=14)
	export("wild_otter", ao_dist=0.12)


# ------------------------------------------------------------------ the Tide Eel
def tideeel():
	"""slate-dark with light running through it, a brass collar, and long fins like torn silk"""
	reset(475)
	part("root")
	N, SEG = 6, 5
	at = lambda t: V(math.sin(t * 5.0 + 0.3) * 0.15 * (0.4 + 0.6 * t), -0.50 + t * 1.05, 0.30 + math.sin(t * 4.4 + 0.5) * 0.09)
	rad = lambda t: 0.088 * (0.82 + 0.40 * math.sin(min(1, t * 2.4) * math.pi * 0.5)) * (1 - t) ** 0.60 + 0.006
	prev, names = "root", []
	up = V(0, 0, 1)
	for i in range(N):
		t0, t1 = i / N, (i + 1) / N
		nm = "seg%d" % i if i else "body"
		part(nm, prev, at(t0))
		ts = [t0 + (t1 - t0) * k / SEG for k in range(SEG + 1)]
		pts = [at(t) for t in ts]
		tube(nm, "tide_dark", pts, [rad(t) for t in ts], n=13)
		d = (pts[-1] - pts[0]).normalized()
		for sx in (-1, 1):
			sd = V(-d.y, d.x, 0) * sx
			tube(nm, "tide_glow", [q + sd * rad(t) * 0.90 + up * (0.02 * math.sin(t * 40)) for q, t in zip(pts, ts)], [0.006 + 0.006 * abs(math.sin(k * 1.7 + i)) for k in range(SEG + 1)], n=4)
			if i in (1, 3, 4):
				a = pts[1] + sd * rad(t0) * 0.7
				L = 0.62 if i > 1 else 0.46
				leaf(nm, "petal_tide" if sx < 0 or i == 3 else "petal_mauve", [a + sd * (0.20 * math.sin(u * 2.2)) + d * L * u + up * (0.06 * math.sin(u * 6 + i) + 0.10 * u) for u in [j / 8 for j in range(9)]], 0.074, up + sd * 0.4, sx * 0.3)
		leaf(nm, "petal_tide", [pts[0] + up * rad(t0) * 0.8 + d * 0.34 * u + up * (0.13 * math.sin(u * 2.6)) for u in [j / 6 for j in range(7)]], 0.050, V(-d.y, d.x, 0), 0.1)
		if i == N - 1:
			for k in range(4):
				o = (k - 1.5) * 0.5
				leaf(nm, "petal_mauve" if k % 2 else "petal_tide", [pts[-2] + d * 0.70 * u + V(-d.y, d.x, 0) * o * 0.32 * u + up * (0.07 * math.sin(u * 5 + k) + o * 0.05) for u in [j / 8 for j in range(9)]], 0.070, up, 0.3)
		prev = nm
		names.append(nm)
	h = "body"
	hd = at(0) + V(0, -0.03, 0.010)
	sphere(h, "tide_dark", 1.0, hd, scale=(0.092, 0.165, 0.074), seg=16, rings=10)
	tube(h, "tide_dark", [hd + V(0, -0.08, 0.0), hd + V(0, -0.20, -0.022), hd + V(0, -0.255, -0.030)], [0.066, 0.040, 0.014], n=10)
	for sx in (-1, 1):
		e = hd + V(sx * 0.066, -0.085, 0.026)
		sphere(h, "tide_glow", 1.0, e, scale=(0.016, 0.032, 0.018), rot=(0, 0, sx * 18), seg=10, rings=7)
		leaf(h, "petal_tide", [hd + V(sx * (0.05 + 0.14 * u), 0.06 + 0.26 * u, 0.045 + 0.10 * math.sin(u * 2.6)) for u in [j / 6 for j in range(7)]], 0.050, (0, 0.3, 1), sx * 0.4)
	# the brass collar somebody once put on it
	q, r_ = at(0.145), rad(0.145)
	d = (at(0.17) - at(0.12)).normalized()
	for o, w in ((-0.035, 0.012), (0.035, 0.012)):
		torus("body", "brass", r_ * 1.10, w, q + d * o, rot=rot_to(d), seg=20, segr=6)
	for k in range(4):
		m = k * math.pi / 2 + 0.6
		s = V(-d.y, d.x, 0)
		w_ = s.cross(d)
		o = s * math.cos(m) + w_ * math.sin(m)
		torus("body", "brass_old", 0.030, 0.008, q + o * r_ * 1.12, rot=rot_to(o), seg=12, segr=5)
	build_objects()
	def go(amp, up_):
		s = {"body": lambda ph: ((S(ph, 0.03), 0, S(ph, up_)), (0, 0, S(ph, amp * 0.6)), None)}
		for i, nm in enumerate(names[1:]):
			s[nm] = lambda ph, i=i: (None, (S(ph, 4, -0.12 * i), 0, S(ph, amp, -0.16 * (i + 1))), None)
		return s
	anims({"idle": (44, go(10, 0.03)), "walk": (28, go(16, 0.035)), "swim": (28, go(16, 0.035))}, n=14)
	export("wild_tideeel", ao_dist=0.08)


ALL = {"navigator": navigator, "carto_hut": hut, "wild_otter": otter, "wild_tideeel": tideeel}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
