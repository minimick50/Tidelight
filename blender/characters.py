import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from creatures import lens_eye, stalk_eye, kelp, crab_leg, claw, crab_walk_spec

# Chibi people from the character sheets: big heads, chunky boots. Front = -Y, feet on the ground.


def face(p, c, r, eye_gap=0.09, eye_z=0.02, eye_r=0.035, smile=True, brows="hair"):
	c = Vector(c)
	for sx in (-1, 1):
		e = c + Vector((sx * eye_gap, -r * 0.9, eye_z))
		sphere(p, "black", eye_r, e, scale=(0.85, 0.5, 1.15), seg=10, rings=7)
		sphere(p, "white", eye_r * 0.32, e + Vector((sx * 0.008, -eye_r * 0.35, eye_r * 0.4)), seg=6, rings=4)
		if brows:
			tube(p, brows, [e + Vector((-0.035, 0.005, 0.06)), e + Vector((0.0, -0.006, 0.07)), e + Vector((0.035, 0.005, 0.06))], 0.011, n=4)
	sphere(p, "skin", r * 0.17, c + Vector((0, -r * 1.0, -0.035)), seg=8, rings=6, tint=0.94)
	for sx in (-1, 1):
		sphere(p, "knit_red", r * 0.13, c + Vector((sx * eye_gap * 1.45, -r * 0.82, -0.06)), scale=(1, 0.4, 0.7), seg=8, rings=5, tint=0.75)
	if smile:
		tube(p, "flesh_red", [c + Vector((-0.045, -r * 0.92, -0.1)), c + Vector((0, -r * 0.96, -0.12)), c + Vector((0.045, -r * 0.92, -0.1))], 0.012, n=4)


def boot(p, at, s=1.0):
	x, y, z = at
	sphere(p, "boot", 0.11 * s, (x, y - 0.04 * s, z + 0.07 * s), scale=(0.95, 1.45, 0.75), seg=12, rings=8)
	cyl(p, "boot", 0.085 * s, 0.16 * s, (x, y, z + 0.05 * s), n=10)
	torus(p, "boot", 0.088 * s, 0.018 * s, (x, y, z + 0.2 * s), seg=12, segr=4, tint=0.8)
	box(p, "black", (0.17 * s, 0.26 * s, 0.03 * s), (x, y - 0.04 * s, z + 0.015), bevel=0.012)


def limb_walk(legs, arms, body, head=None, step=24, swing=20, bob=0.03):
	walk = {}
	walk[legs[0]] = lambda ph: (None, (S(ph, step), 0, 0), None)
	walk[legs[1]] = lambda ph: (None, (-S(ph, step), 0, 0), None)
	walk[arms[0]] = lambda ph: (None, (-S(ph, swing), 0, 0), None)
	walk[arms[1]] = lambda ph: (None, (S(ph, swing), 0, 0), None)
	walk[body] = lambda ph: ((0, 0, abs(S(ph, bob))), (0, 0, S(ph, 4)), None)
	if head:
		walk[head] = lambda ph: (None, (S(ph * 2, 2), 0, -S(ph, 3)), None)
	idle = {body: lambda ph: ((0, 0, S(ph, 0.008)), None, (1, 1, 1 + S(ph, 0.012))),
		arms[0]: lambda ph: (None, (0, S(ph, 2), 0), None), arms[1]: lambda ph: (None, (0, -S(ph, 2), 0), None)}
	if head:
		idle[head] = lambda ph: (None, (S(ph, 2), 0, S(ph, 4, 0.25)), None)
	return walk, idle


# ------------------------------------------------------------------ the Keeper
def keeper():
	reset(400)
	part("root")
	hip = 0.5
	for side, nm in ((-1, "leg_L"), (1, "leg_R")):
		part(nm, "root", (side * 0.13, 0, hip))
		tube(nm, "grey_cloth", [(side * 0.13, 0, hip), (side * 0.13, 0, 0.18)], [0.1, 0.085], n=8)
		boot(nm, (side * 0.13, 0, 0.0), 1.15)
	part("body", "root", (0, 0, hip))
	b = "body"
	lathe(b, "navy", [(0.0, 0.28), (0.45, 0.28), (0.46, 0.33), (0.42, 0.6), (0.4, 0.8), (0.42, 1.02), (0.36, 1.18), (0.2, 1.26), (0.0, 1.27)], n=24, scale=(1.0, 0.82, 1.0))
	# open coat front, buttons, belt, pouches, rope coil
	box(b, "grey_cloth", (0.2, 0.05, 0.5), (0, -0.34, 0.85), bevel=0.02)
	for sx in (-1, 1):
		tube(b, "navy", [(sx * 0.1, -0.36, 1.12), (sx * 0.17, -0.37, 0.95), (sx * 0.14, -0.38, 0.78)], 0.035, n=5, tint=0.8)
		for k in range(3):
			sphere(b, "brass", 0.025, (sx * 0.15, -0.38, 0.92 - k * 0.13), seg=8, rings=5)
	torus(b, "leather", 0.4, 0.04, (0, 0, 0.72), seg=24, segr=5, rot=(0, 0, 0))
	box(b, "brass", (0.12, 0.04, 0.1), (0, -0.37, 0.72), bevel=0.01)
	for x in (-0.27, 0.2):
		box(b, "leather", (0.16, 0.1, 0.16), (x, -0.29, 0.6), bevel=0.03)
		box(b, "brass", (0.04, 0.02, 0.04), (x, -0.345, 0.64), bevel=0.005)
	tube(b, "leather", [(-0.3, -0.25, 1.15), (0.0, -0.36, 0.95), (0.33, -0.25, 0.72)], 0.03, n=5)
	for k in range(4):
		torus(b, "rope", 0.24 - k * 0.012, 0.04, (-0.3 + k * 0.02, -0.02, 1.02 - k * 0.05), rot=(70, 0, 25), seg=18, segr=6)
	tube(b, "cream", [(0.12, -0.36, 1.05), (0.2, -0.37, 1.09), (0.28, -0.35, 1.04)], 0.015, n=4)
	torus(b, "beard", 0.3, 0.07, (0, -0.02, 1.2), seg=18, segr=6, tint=0.95)
	for sx in (-1, 1):
		box(b, "navy", (0.22, 0.12, 0.3), (sx * 0.28, -0.25, 0.42), (0, 0, sx * 15), bevel=0.04, tint=0.9)
	# head
	part("head", "body", (0, 0, 1.25))
	h = "head"
	hc = Vector((0, -0.04, 1.52))
	sphere(h, "skin", 0.27, hc, seg=18, rings=12)
	face(h, hc + Vector((0, 0, 0.06)), 0.27, 0.1, 0.0, 0.032, smile=False, brows="beard")
	sphere(h, "beard", 0.25, hc + Vector((0, -0.12, -0.17)), scale=(1.1, 0.85, 1.0), seg=14, rings=9, bump=0.12)
	sphere(h, "beard", 0.2, hc + Vector((0, -0.02, -0.06)), scale=(1.35, 1.0, 0.8), seg=12, rings=8, bump=0.1)
	for sx in (-1, 1):
		sphere(h, "beard", 0.07, hc + Vector((sx * 0.06, -0.26, -0.02)), scale=(1.4, 0.7, 0.6), rot=(0, sx * 20, 0), seg=8, rings=6)
		sphere(h, "beard", 0.1, hc + Vector((sx * 0.24, 0.0, 0.0)), seg=8, rings=6, bump=0.15)
	# cap with goggles
	cyl(h, "navy", 0.29, 0.16, hc + Vector((0, 0.02, 0.12)), r2=0.3, n=20)
	sphere(h, "navy", 0.3, hc + Vector((0, 0.02, 0.26)), scale=(1, 1, 0.45), seg=16, rings=8)
	box(h, "black", (0.36, 0.16, 0.03), hc + Vector((0, -0.28, 0.14)), rot=(-10, 0, 0), bevel=0.01)
	torus(h, "leather", 0.295, 0.03, hc + Vector((0, 0.02, 0.2)), seg=20, segr=4)
	for sx in (-1, 1):
		cyl(h, "brass", 0.075, 0.05, hc + Vector((sx * 0.09, -0.26, 0.24)), rot=(80, 0, 0), n=12)
		cyl(h, "lens", 0.055, 0.052, hc + Vector((sx * 0.09, -0.262, 0.24)), rot=(80, 0, 0), n=12)
	# arms
	for side, nm in ((-1, "arm_L"), (1, "arm_R")):
		sh = Vector((side * 0.4, 0, 1.12))
		part(nm, "body", sh)
		hand = sh + Vector((side * 0.08, -0.04, -0.5))
		tube(nm, "navy", [sh, sh + Vector((side * 0.06, -0.02, -0.25)), hand + Vector((0, 0, 0.1))], [0.1, 0.095, 0.09], n=8)
		torus(nm, "beard", 0.09, 0.035, hand + Vector((0, 0, 0.1)), seg=12, segr=5, tint=0.9)
		sphere(nm, "leather", 0.085, hand, seg=10, rings=7)
	lantern("arm_R", (0.48, -0.06, 0.92 - 0.3), 1.6)
	tube("arm_R", "brass", [(0.48, -0.04, 0.62 + 0.52), (0.48, -0.04, 0.62 + 0.42)], 0.01, n=4)
	marker("lamp", (0.48, -0.06, 0.72 + 0.12), "arm_R")
	build_objects()
	walk, idle = limb_walk(("leg_L", "leg_R"), ("arm_L", "arm_R"), "body", "head")
	fix = {"body": lambda ph: ((0, 0, -0.22), (12, 0, 0), None), "leg_L": lambda ph: (None, (-70, 0, 0), None),
		"leg_R": lambda ph: (None, (30, 0, 0), None), "arm_R": lambda ph: (None, (-60 - S(ph * 2, 40), 0, 0), None),
		"arm_L": lambda ph: (None, (-40, 0, 0), None), "head": lambda ph: (None, (14, 0, 0), None)}
	cheer = {"arm_L": lambda ph: (None, (0, 140 + S(ph * 2, 10), 0), None), "arm_R": lambda ph: (None, (0, -140 - S(ph * 2, 10), 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.1))), None, None), "head": lambda ph: (None, (-10, 0, 0), None)}
	point = {"arm_R": lambda ph: (None, (-95, 0, 0), None), "head": lambda ph: (None, (0, 0, -10), None)}
	anims({"walk": (16, walk), "idle": (48, idle), "fix": (14, fix), "cheer": (16, cheer), "point": (24, point)})
	export("keeper", ao_dist=0.25, ao_k=0.5)


# ------------------------------------------------------------------ the girl
def girl():
	reset(410)
	part("root")
	hip = 0.48
	for side, nm in ((-1, "leg_L"), (1, "leg_R")):
		part(nm, "root", (side * 0.11, 0, hip))
		tube(nm, "skin", [(side * 0.11, 0, hip - 0.05), (side * 0.11, 0, 0.25)], [0.065, 0.055], n=8)
		cyl(nm, "sock", 0.07, 0.1, (side * 0.11, 0, 0.18), n=10)
		torus(nm, "sock", 0.07, 0.025, (side * 0.11, 0, 0.27), seg=10, segr=4)
		boot(nm, (side * 0.11, 0, 0.0), 1.0)
	part("body", "root", (0, 0, hip))
	b = "body"
	box(b, "grey_cloth", (0.3, 0.2, 0.12), (0, 0, 0.48), bevel=0.04)
	lathe(b, "yellow", [(0.0, 0.42), (0.33, 0.42), (0.34, 0.46), (0.3, 0.7), (0.28, 0.9), (0.27, 1.0), (0.2, 1.06), (0.0, 1.07)], n=22, scale=(1.0, 0.85, 1.0))
	for k in range(4):
		sphere(b, "brass", 0.02, (0.05, -0.27, 0.95 - k * 0.12), seg=6, rings=4)
	for sx in (-1, 1):
		tube(b, "teal", [(sx * 0.14, -0.27, 0.65), (sx * 0.2, -0.27, 0.72), (sx * 0.26, -0.25, 0.68)], 0.014, n=4)
		box(b, "yellow", (0.14, 0.08, 0.1), (sx * 0.2, -0.24, 0.58), bevel=0.03, tint=0.9)
	torus(b, "leather", 0.31, 0.025, (0, 0, 0.62), seg=22, segr=4)
	tube(b, "leather", [(-0.24, -0.2, 1.02), (0.0, -0.28, 0.82), (0.26, -0.18, 0.58)], 0.022, n=4)
	box(b, "leather", (0.18, 0.08, 0.15), (0.27, -0.1, 0.58), (0, 0, 20), bevel=0.03)
	cyl(b, "brass", 0.035, 0.2, (-0.28, -0.12, 0.52), n=8, rot=(0, 15, 0))
	sphere(b, "glass", 0.04, (-0.28, -0.12, 0.72), seg=8, rings=6, tint=0.9)
	# scarf
	torus(b, "teal_cloth", 0.18, 0.07, (0, -0.02, 1.06), seg=16, segr=6)
	tube(b, "teal_cloth", [(0.08, -0.17, 1.03), (0.12, -0.24, 0.9), (0.1, -0.27, 0.78)], [0.06, 0.055, 0.05], n=5)
	# hood lying on the back
	sphere(b, "yellow", 0.2, (0, 0.2, 1.06), scale=(1.1, 0.7, 0.6), seg=12, rings=8, tint=0.95)
	part("head", "body", (0, 0, 1.08))
	h = "head"
	hc = Vector((0, -0.02, 1.32))
	sphere(h, "skin", 0.25, hc, seg=18, rings=12)
	face(h, hc + Vector((0, 0, 0.0)), 0.25, 0.09, 0.0, 0.04)
	# curly hair: clusters of curls, a big bun, goggles
	for k in range(26):
		th = rnd(0, 2 * math.pi)
		zz = rnd(-0.1, 1.0)
		d = Vector((math.cos(th) * math.sqrt(1 - zz * zz), math.sin(th) * math.sqrt(1 - zz * zz), zz))
		if d.y < -0.35 and zz < 0.55:
			continue
		sphere(h, "hair", rnd(0.08, 0.11), hc + d * 0.25, seg=8, rings=6, bump=0.1, tint=rnd(0.85, 1.1))
	for k in range(7):
		sphere(h, "hair", rnd(0.07, 0.1), hc + Vector((rnd(-0.1, 0.1), 0.15 + rnd(-0.05, 0.05), 0.3 + rnd(-0.05, 0.08))), seg=8, rings=6, bump=0.1)
	for sx in (-1, 1):
		tube(h, "hair", [hc + Vector((sx * 0.25, -0.05, 0.0)), hc + Vector((sx * 0.29, -0.06, -0.12)), hc + Vector((sx * 0.26, -0.05, -0.22))], [0.05, 0.045, 0.03], n=5)
	torus(h, "leather", 0.255, 0.025, hc + Vector((0, 0, 0.13)), rot=(-15, 0, 0), seg=20, segr=4)
	for sx in (-1, 1):
		cyl(h, "brass", 0.07, 0.05, hc + Vector((sx * 0.085, -0.22, 0.2)), rot=(70, 0, 0), n=12)
		cyl(h, "lens", 0.05, 0.052, hc + Vector((sx * 0.085, -0.222, 0.2)), rot=(70, 0, 0), n=12)
	for side, nm in ((-1, "arm_L"), (1, "arm_R")):
		sh = Vector((side * 0.29, 0, 0.98))
		part(nm, "body", sh)
		hand = sh + Vector((side * 0.06, -0.03, -0.42))
		tube(nm, "yellow", [sh, sh + Vector((side * 0.04, -0.02, -0.2)), hand + Vector((0, 0, 0.08))], [0.08, 0.075, 0.075], n=8)
		sphere(nm, "leather", 0.06, hand, seg=8, rings=6)
	# telescope in the right hand (shown when scoping)
	part("scope", "arm_R", (0.35, -0.03, 0.56))
	cyl("scope", "brass", 0.035, 0.32, (0.35, -0.03, 0.4), n=10)
	cyl("scope", "brass_old", 0.045, 0.1, (0.35, -0.03, 0.36), n=10)
	build_objects()
	walk, idle = limb_walk(("leg_L", "leg_R"), ("arm_L", "arm_R"), "body", "head", step=28, swing=26)
	hidden = lambda ph: (None, None, (0.001, 0.001, 0.001))
	for d in (walk, idle):
		d["scope"] = hidden
	point = {"arm_R": lambda ph: (None, (-100 + S(ph, 4), 0, -20), None), "head": lambda ph: (None, (-6, 0, -12), None), "scope": hidden,
		"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.02))), None, None)}
	scope = {"arm_R": lambda ph: (None, (-150, 0, 20), None), "arm_L": lambda ph: (None, (-120, 0, -30), None),
		"head": lambda ph: (None, (-12, 0, S(ph, 8)), None), "scope": lambda ph: (None, (0, 0, 0), None)}
	cheer = {"arm_L": lambda ph: (None, (0, 140 + S(ph * 2, 12), 0), None), "arm_R": lambda ph: (None, (0, -140 - S(ph * 2, 12), 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.12))), None, None), "scope": hidden}
	anims({"walk": (14, walk), "idle": (44, idle), "point": (24, point), "scope": (40, scope), "cheer": (16, cheer)})
	export("girl", ao_dist=0.25, ao_k=0.5)


# ------------------------------------------------------------------ the seal
def seal():
	reset(420)
	part("root")
	part("body", "root", (0, 0, 0.0))
	b = "body"
	lathe(b, "seal", [(0.0, 0.0), (0.3, 0.0), (0.42, 0.12), (0.44, 0.3), (0.38, 0.5), (0.3, 0.64), (0.0, 0.7)], (0, 0.04, 0), n=22, scale=(1.0, 0.92, 1.0))
	lathe(b, "seal_belly", [(0.0, 0.03), (0.26, 0.03), (0.34, 0.15), (0.35, 0.32), (0.29, 0.5), (0.0, 0.56)], (0, -0.08, 0), n=20, scale=(0.95, 0.75, 1.0))
	for k in range(30):
		th = rnd(0, 2 * math.pi)
		zz = rnd(0.08, 0.62)
		rr = 0.44 if zz < 0.4 else 0.44 - (zz - 0.4) * 0.6
		d = Vector((math.cos(th), math.sin(th), 0))
		if d.y < -0.4:
			continue
		sphere(b, "grey_cloth", 0.028, (d.x * rr, 0.04 + d.y * rr * 0.92, zz), scale=(1, 1, 0.6), seg=6, rings=4, tint=0.55)
	# tail flippers
	for sx in (-1, 1):
		sphere(b, "grey_cloth", 0.1, (sx * 0.12, 0.45, 0.04), scale=(1.2, 1.4, 0.3), rot=(0, 0, sx * 30), seg=8, rings=6)
	part("head", "body", (0, 0, 0.62))
	h = "head"
	hc = Vector((0, -0.06, 0.8))
	sphere(h, "seal", 0.27, hc, scale=(1.05, 0.95, 0.92), seg=18, rings=12)
	for k in range(10):
		th = rnd(0.5, 2.6)
		zz = rnd(0.1, 0.9)
		d = Vector((math.cos(th) * math.sqrt(1 - zz * zz), math.sin(th) * math.sqrt(1 - zz * zz), zz))
		sphere(h, "grey_cloth", 0.02, hc + d * 0.26, scale=(1, 1, 0.5), seg=6, rings=4, tint=0.6)
	sphere(h, "seal_belly", 0.13, hc + Vector((0, -0.2, -0.07)), scale=(1.3, 0.8, 0.8), seg=12, rings=8)
	sphere(h, "black", 0.035, hc + Vector((0, -0.3, -0.03)), scale=(1.3, 0.8, 0.8), seg=8, rings=6)
	for sx in (-1, 1):
		e = hc + Vector((sx * 0.11, -0.22, 0.06))
		sphere(h, "black", 0.055, e, scale=(1, 0.7, 1.1), seg=12, rings=8)
		sphere(h, "white", 0.016, e + Vector((sx * 0.01, -0.04, 0.025)), seg=6, rings=4)
		for k in range(3):
			sphere(h, "grey_cloth", 0.007, hc + Vector((sx * (0.05 + k * 0.02), -0.27, -0.08 + k * 0.01)), seg=4, rings=3)
	# knitted scarf with an anchor medallion
	for k in range(18):
		a = 2 * math.pi * k / 18
		sphere(b, "knit_red", 0.075, (math.cos(a) * 0.29, 0.02 + math.sin(a) * 0.25, 0.62 + 0.02 * math.sin(a * 3)), scale=(1.1, 1.1, 0.9), seg=8, rings=6, tint=rnd(0.85, 1.1))
	cyl(b, "brass", 0.07, 0.025, (0, -0.27, 0.5), rot=(80, 0, 0), n=14)
	tube(b, "brass_old", [(0, -0.29, 0.54), (0, -0.29, 0.45)], 0.01, n=4)
	tube(b, "brass_old", [(-0.03, -0.29, 0.47), (0, -0.29, 0.44), (0.03, -0.29, 0.47)], 0.008, n=4)
	for side, nm in ((-1, "fl_L"), (1, "fl_R")):
		sh = Vector((side * 0.3, -0.05, 0.4))
		part(nm, "body", sh)
		sphere(nm, "grey_cloth", 0.1, sh + Vector((side * 0.06, -0.06, -0.2)), scale=(0.7, 1.4, 0.35), rot=(30, side * 30, 0), seg=10, rings=6, tint=0.85)
	build_objects()
	walk = {"body": lambda ph: ((0, 0, abs(S(ph, 0.09))), (S(ph, 6), 0, S(ph, 8)), (1, 1, 1 - abs(S(ph, 0.06)))),
		"fl_L": lambda ph: (None, (S(ph, 20), 0, 0), None), "fl_R": lambda ph: (None, (-S(ph, 20), 0, 0), None),
		"head": lambda ph: (None, (S(ph * 2, 4), 0, 0), None)}
	idle = {"body": lambda ph: (None, None, (1, 1, 1 + S(ph, 0.02))), "head": lambda ph: (None, (S(ph, 4), 0, S(ph, 10, 0.25)), None)}
	cheer = {"fl_L": lambda ph: (None, (0, 60 + S(ph * 2, 30), 0), None), "fl_R": lambda ph: (None, (0, -60 - S(ph * 2, 30), 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.12))), None, None), "head": lambda ph: (None, (-15, 0, 0), None)}
	sleep = {"body": lambda ph: ((0, 0.0, 0.0), (-70, 0, 0), (1, 1, 1 + S(ph, 0.03))), "head": lambda ph: (None, (40, 0, 0), None),
		"fl_L": lambda ph: (None, (0, 10, 0), None), "fl_R": lambda ph: (None, (0, -10, 0), None)}
	swim = {"body": lambda ph: ((0, 0, -0.25 + S(ph, 0.05)), (-60, 0, S(ph, 8)), None), "head": lambda ph: (None, (55, 0, 0), None),
		"fl_L": lambda ph: (None, (S(ph, 30), 0, 0), None), "fl_R": lambda ph: (None, (-S(ph, 30), 0, 0), None)}
	anims({"walk": (14, walk), "idle": (40, idle), "cheer": (14, cheer), "sleep": (60, sleep), "swim": (24, swim)})
	export("seal", ao_dist=0.25, ao_k=0.5)


# ------------------------------------------------------------------ gull
def gull():
	reset(430)
	part("root")
	part("body", "root", (0, 0, 0.35))
	b = "body"
	sphere(b, "feather", 0.2, (0, 0, 0.4), scale=(0.75, 1.5, 0.75), seg=14, rings=9, tint=1.0)
	sphere(b, "white", 0.14, (0, -0.22, 0.52), seg=12, rings=8)
	cone(b, "brass", 0.05, 0.2, (0, -0.33, 0.5), rot=(90, 0, 0), n=8)
	for sx in (-1, 1):
		sphere(b, "black", 0.02, (sx * 0.08, -0.3, 0.56), seg=6, rings=4)
	for k in range(5):
		box(b, "driftwood", (0.05, 0.3, 0.02), ((k - 2) * 0.045, 0.38, 0.4), (10, 0, (k - 2) * 8), bevel=0.01)
	for sx in (-1, 1):
		tube(b, "orange", [(sx * 0.06, 0.02, 0.3), (sx * 0.06, 0.02, 0.05)], 0.015, n=4)
		sphere(b, "orange", 0.04, (sx * 0.06, -0.02, 0.03), scale=(1, 1.3, 0.3), seg=6, rings=4)
	for side in (-1, 1):
		wn = "wing_" + ("L" if side < 0 else "R")
		hinge = Vector((side * 0.12, -0.05, 0.46))
		part(wn, "body", hinge)
		for k in range(6):
			L = 0.55 - abs(k - 2) * 0.06
			box(wn, "feather" if k % 2 else "driftwood", (L, 0.1, 0.02), (hinge.x + side * L / 2, hinge.y + (k - 2.5) * 0.06, hinge.z + 0.005 * k), (0, side * -6, side * (k - 2.5) * -6), bevel=0.01, tint=rnd(0.85, 1.1))
		tube(wn, "brass_old", [hinge, hinge + Vector((side * 0.5, -0.05, 0.02))], 0.012, n=4)
	build_objects()
	fly = {"wing_L": lambda ph: (None, (0, S(ph, 40) - 5, 0), None), "wing_R": lambda ph: (None, (0, -S(ph, 40) + 5, 0), None),
		"body": lambda ph: ((0, 0, C(ph, 0.05)), None, None)}
	idle = {"wing_L": lambda ph: (None, (0, 10, -80), None), "wing_R": lambda ph: (None, (0, -10, 80), None),
		"body": lambda ph: (None, (S(ph, 4), 0, S(ph, 10)), None)}
	anims({"fly": (10, fly), "idle": (40, idle), "walk": (10, fly)})
	export("gull", ao_dist=0.2)


# ------------------------------------------------------------------ wild creatures and pets
def hermit():
	reset(440)
	part("root")
	part("body", "root", (0, 0, 0.2))
	b = "body"
	# a ship's lantern for a shell
	cyl(b, "brass_old", 0.26, 0.05, (0, 0.05, 0.18), rot=(-70, 0, 0), n=12)
	cyl(b, "glass", 0.24, 0.42, (0, 0.05, 0.18), rot=(-70, 0, 0), n=8, smooth=False)
	for k in range(8):
		a = k * math.pi / 4
		tube(b, "brass_old", [(math.cos(a) * 0.245, 0.05 + math.sin(a) * 0.245 * 0.34, 0.18 + math.sin(a) * 0.245 * 0.94), (math.cos(a) * 0.245, 0.05 + 0.42 * 0.94 + math.sin(a) * 0.245 * 0.34, 0.18 + 0.42 * 0.34 + math.sin(a) * 0.245 * 0.94)], 0.016, n=4)
	cone(b, "bronze", 0.28, 0.2, (0, 0.45, 0.33), rot=(-70, 0, 0), n=8, r2=0.05)
	torus(b, "brass_old", 0.08, 0.02, (0, 0.62, 0.42), rot=(0, 90, 0), seg=12, segr=4)
	kelp(b, (0.2, 0.2, 0.4), 0.3, 0.06)
	for k in range(3):
		tube(b, "coral", [(-0.15, 0.3, 0.38), (-0.2 + k * 0.05, 0.32, 0.55), (-0.25 + k * 0.08, 0.35, 0.65)], [0.02, 0.012, 0.004], n=4)
	sphere(b, "flesh_red", 0.14, (0, -0.15, 0.12), scale=(1.1, 0.8, 0.7), seg=10, rings=7)
	for sx in (-1, 1):
		tube(b, "shell_rust", [(sx * 0.04, -0.22, 0.15), (sx * 0.06, -0.26, 0.26)], 0.015, n=4)
		sphere(b, "puffer", 0.03, (sx * 0.06, -0.26, 0.28), seg=8, rings=5)
		for k in range(2):
			tube(b, "shell_rust", [(sx * 0.1, -0.12 + k * 0.08, 0.1), (sx * 0.22, -0.16 + k * 0.08, 0.08), (sx * 0.28, -0.18 + k * 0.08, 0.0)], [0.02, 0.016, 0.006], n=4)
		sphere(b, "shell_rust", 0.06, (sx * 0.12, -0.27, 0.08), scale=(0.9, 1.3, 0.7), seg=8, rings=6)
	build_objects()
	anims({"idle": (40, {"body": lambda ph: ((0, 0, S(ph, 0.01)), (0, 0, S(ph, 6)), None)}),
		"walk": (14, {"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.02))), (0, 0, S(ph, 8)), None)})})
	export("wild_hermit", ao_dist=0.2)


def small_crab(name, shell="shell_teal", lantern_on_back=True, long_legs=True, seed=450, spear=False):
	reset(seed)
	part("root")
	part("body", "root", (0, 0, 0.2))
	b = "body"
	z = 0.28 if long_legs else 0.18
	sphere(b, shell, 0.22, (0, 0, z), scale=(1.2, 1.0, 0.42), seg=16, rings=9, bump=0.04)
	torus(b, "brass_old", 0.24, 0.015, (0, 0, z + 0.01), seg=20, segr=4)
	if spear:
		tube(b, "brass_old", [(0.0, 0.45, z + 0.05), (0.0, -0.55, z + 0.02)], 0.018, n=5)
		cone(b, "steel", 0.04, 0.15, (0, -0.55, z + 0.02), rot=(90, 0, 0), n=4, smooth=False)
		sphere(b, shell, 0.3, (0, 0.02, z + 0.02), scale=(1.15, 1.0, 0.3), seg=16, rings=8)
		for k in range(4):
			a = k * math.pi / 2 + 0.3
			tube(b, "brass", [(0, 0, z + 0.1), (math.cos(a) * 0.3, math.sin(a) * 0.26, z + 0.03)], 0.012, n=4)
		starfish(b, (0.12, 0.05, z + 0.1), 0.05, 0)
	if lantern_on_back:
		lantern(b, (0.05, 0.05, z + 0.06), 0.8)
	for sx in (-1, 1):
		stalk_eye(b, (sx * 0.07, -0.18, z), (sx * 0.1, -0.24, z + 0.12), 0.03, "puffer")
	barnacles(b, (-0.08, 0.05, z + 0.08), 3, 0.025, 0.05)
	kelp(b, (0.2, 0.0, z + 0.05), 0.2, 0.04, 0.02)
	legs = []
	for side in (-1, 1):
		for i, ang in enumerate((-20, 15, 45)):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = crab_leg(nm, "body", (side * 0.2, 0.02 - i * 0.04 + (0.08 if i == 2 else 0), z - 0.02), side, ang, 0.45 if long_legs else 0.3, 0.025)
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		claw(cn, "body", (side * 0.14, -0.15, z - 0.02), side, 0.45, reach=(0.25, -0.35, -0.1))
		claws.append((cn, side))
	build_objects()
	anims(crab_walk_spec(legs, claws, bob=0.015))
	export(name, ao_dist=0.15)


def heron():
	reset(460)
	part("root")
	part("body", "root", (0, 0, 0.6))
	b = "body"
	sphere(b, "driftwood", 0.2, (0, 0.05, 0.75), scale=(0.8, 1.6, 0.8), seg=14, rings=9)
	for k in range(6):
		box(b, "feather", (0.06, 0.35, 0.02), (-0.1 + k * 0.04, 0.3, 0.78), (15, 0, (k - 2.5) * 6), bevel=0.01, tint=rnd(0.8, 1.1))
	tube(b, "driftwood", [(0, -0.2, 0.8), (0, -0.28, 1.0), (0, -0.25, 1.2), (0, -0.3, 1.3)], [0.06, 0.05, 0.05, 0.06], n=6)
	sphere(b, "driftwood", 0.08, (0, -0.32, 1.33), seg=10, rings=7)
	cone(b, "brass", 0.03, 0.28, (0, -0.38, 1.33), rot=(90, 0, 0), n=6)
	for sx in (-1, 1):
		lens_eye(b, (sx * 0.05, -0.36, 1.36), 0.022, (sx, -0.3, 0), "puffer")
		tube(b, "brass_old", [(sx * 0.06, 0.05, 0.62), (sx * 0.07, 0.0, 0.35), (sx * 0.06, 0.02, 0.02)], 0.014, n=4)
		for a in (-30, 0, 30):
			tube(b, "brass_old", [(sx * 0.06, 0.02, 0.02), (sx * 0.06 + math.sin(math.radians(a)) * 0.1, 0.02 - math.cos(math.radians(a)) * 0.1, 0.0)], 0.008, n=4)
		wn = "wing_" + ("L" if sx < 0 else "R")
		part(wn, "body", (sx * 0.14, 0.0, 0.85))
		for k in range(5):
			box(wn, "feather" if k % 2 else "driftwood", (0.04, 0.5 - k * 0.05, 0.02), (sx * (0.15 + k * 0.03), 0.1, 0.85 - k * 0.02), (10, sx * 70, 0), bevel=0.01)
	kelp(b, (0.1, 0.1, 0.7), 0.3, 0.05)
	build_objects()
	anims({"idle": (60, {"body": lambda ph: (None, (S(ph, 3), 0, S(ph, 12)), None)}),
		"walk": (20, {"body": lambda ph: ((0, 0, abs(S(ph, 0.02))), (S(ph * 2, 4), 0, 0), None)})})
	export("wild_heron", ao_dist=0.2)


def kelpeel():
	reset(470)
	part("root")
	part("body", "root", (0, 0, 0.25))
	b = "body"
	pts = [(math.sin(t * 6.0) * 0.22, -0.45 + t * 0.95, 0.25 + math.sin(t * 3) * 0.08) for t in [i / 16 for i in range(17)]]
	tube(b, "eel", pts, [0.07 * math.sin(math.pi * min(1, (i + 2) / 17)) + 0.01 for i in range(17)], n=8)
	for i in range(2, 15, 2):
		q = Vector(pts[i])
		kelp(b, (q.x, q.y, q.z + 0.05), 0.2, 0.08, 0.025, drop=False)
	for sx in (-1, 1):
		sphere(b, "puffer", 0.02, (pts[0][0] + sx * 0.04, pts[0][1] - 0.02, pts[0][2] + 0.04), seg=6, rings=4)
	build_objects()
	anims({"idle": (30, {"body": lambda ph: ((S(ph, 0.04), 0, S(ph, 0.03)), (0, 0, S(ph, 10)), None)}),
		"walk": (20, {"body": lambda ph: ((S(ph, 0.06), 0, S(ph, 0.04)), (0, 0, S(ph, 15)), None)}),
		"swim": (20, {"body": lambda ph: ((S(ph, 0.06), 0, S(ph, 0.04)), (0, 0, S(ph, 15)), None)})})
	export("wild_kelpeel", ao_dist=0.1)


def puffer():
	reset(480)
	part("root")
	part("body", "root", (0, 0, 0.3))
	b = "body"
	sphere(b, "puffer", 0.28, (0, 0, 0.32), seg=18, rings=12)
	sphere(b, "flame", 0.12, (0.0, 0.02, 0.3), seg=10, rings=7)
	for i in range(30):
		zz = 1 - (i + 0.5) / 30 * 2
		rr = math.sqrt(1 - zz * zz)
		d = Vector((math.cos(i * 2.4) * rr, math.sin(i * 2.4) * rr, zz))
		tube(b, "puffer", [Vector((0, 0, 0.32)) + d * 0.27, Vector((0, 0, 0.32)) + d * 0.38], [0.025, 0.003], n=4)
	for sx in (-1, 1):
		lens_eye(b, (sx * 0.12, -0.22, 0.4), 0.06, (sx * 0.4, -1, 0), "white", "brass_old")
		sheet(b, "puffer", [(0, 0), (0.12, 0.08), (0.14, -0.06)], (sx * 0.26, 0.0, 0.3), (0, 0, 90 if sx > 0 else -90), thick=0.01)
	sheet(b, "puffer", [(0, 0), (0.12, 0.14), (0.16, 0), (0.12, -0.14)], (0, 0.3, 0.32), (0, 0, 90), thick=0.01)
	build_objects()
	anims({"idle": (30, {"body": lambda ph: ((0, 0, S(ph, 0.03)), (0, 0, S(ph, 8)), (1 + S(ph, 0.05),) * 3)}),
		"walk": (20, {"body": lambda ph: ((0, 0, S(ph, 0.03)), (0, 0, S(ph, 8)), None)}),
		"swim": (20, {"body": lambda ph: ((0, 0, S(ph, 0.03)), (0, 0, S(ph, 8)), None)})})
	export("wild_puffer", ao_dist=0.1)


def puffin():
	reset(490)
	part("root")
	part("body", "root", (0, 0, 0.12))
	b = "body"
	sphere(b, "black", 0.22, (0, 0.03, 0.36), scale=(0.95, 0.9, 1.15), seg=16, rings=10)
	sphere(b, "white", 0.19, (0, -0.07, 0.32), scale=(0.85, 0.6, 1.05), seg=14, rings=9)
	sphere(b, "white", 0.16, (0, -0.06, 0.62), scale=(1.05, 0.95, 0.95), seg=14, rings=9)
	sphere(b, "black", 0.165, (0, 0.03, 0.66), scale=(1.05, 0.95, 0.9), seg=14, rings=9)
	cone(b, "orange", 0.07, 0.14, (0, -0.18, 0.6), rot=(95, 0, 0), n=8)
	for sx in (-1, 1):
		sphere(b, "black", 0.025, (sx * 0.07, -0.18, 0.68), seg=8, rings=5)
		sphere(b, "orange", 0.05, (sx * 0.08, -0.06, 0.03), scale=(1.2, 1.5, 0.35), seg=8, rings=5)
	torus(b, "teal_cloth", 0.15, 0.045, (0, -0.01, 0.5), seg=16, segr=5)
	tube(b, "teal_cloth", [(0.08, -0.12, 0.48), (0.18, -0.08, 0.38), (0.24, 0.0, 0.3)], [0.04, 0.035, 0.03], n=4)
	tube(b, "leather", [(-0.15, -0.12, 0.55), (0.0, -0.16, 0.38), (0.15, -0.12, 0.22)], 0.012, n=4)
	box(b, "leather", (0.14, 0.06, 0.12), (0.15, -0.12, 0.22), bevel=0.02)
	for sx, nm in ((-1, "wing_L"), (1, "wing_R")):
		part(nm, "body", (sx * 0.2, 0.0, 0.45))
		sphere(nm, "black", 0.1, (sx * 0.22, 0.0, 0.32), scale=(0.35, 0.8, 1.3), seg=8, rings=6)
	lantern("wing_R", (0.3, -0.05, 0.08), 0.8)
	build_objects()
	walk, idle = {"body": lambda ph: ((0, 0, abs(S(ph, 0.03))), (0, 0, S(ph, 10)), None)}, {"body": lambda ph: (None, (0, 0, S(ph, 5)), None)}
	walk["wing_L"] = lambda ph: (None, (0, S(ph, 10), 0), None)
	walk["wing_R"] = lambda ph: (None, (0, -S(ph, 10), 0), None)
	anims({"walk": (14, walk), "idle": (40, idle)})
	export("pet_pebble_puffin", ao_dist=0.15)


def wild_urchin():
	reset(495)
	part("root")
	part("body", "root", (0, 0, 0.2))
	b = "body"
	c = Vector((0, 0, 0.28))
	sphere(b, "urchin", 0.24, c, seg=16, rings=11, bump=0.08, tint=0.8)
	for i in range(40):
		zz = 1 - (i + 0.5) / 40 * 1.6
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = Vector((math.cos(i * 2.4) * rr, math.sin(i * 2.4) * rr, zz))
		tube(b, "spike", [c + d * 0.22, c + d * rnd(0.36, 0.45)], [0.025, 0.003], n=4, tint=rnd(0.7, 1.0))
	sphere(b, "puffer", 0.05, c + Vector((0, -0.22, 0.05)), seg=8, rings=5)
	build_objects()
	anims({"idle": (40, {"body": lambda ph: (None, (0, 0, S(ph, 5)), (1, 1, 1 + S(ph, 0.04)))}),
		"walk": (20, {"body": lambda ph: ((0, 0, abs(S(ph, 0.02))), (0, 0, S(ph, 8)), None)})})
	export("wild_urchin", ao_dist=0.1)

# ------------------------------------------------------------------ Old Wen, the lamp-oil trader
def trader():
	"""a stout trader in a green oilskin and a wide sou'wester, a frame of clean lanterns on her back"""
	reset(470)
	PAL.update({
		"oilskin": ((0.24, 0.40, 0.30), 0.45, 0.0, None, 0, 0.0),
		"oilskin_dk": ((0.16, 0.28, 0.21), 0.5, 0.0, None, 0, 0.0),
		"wool_cream": ((0.86, 0.80, 0.68), 0.95, 0.0, None, 0, 0.0),
		"hair_grey": ((0.72, 0.70, 0.68), 0.9, 0.0, None, 0, 0.0),
	})
	part("root")
	hip = 0.42
	for side, nm in ((-1, "leg_L"), (1, "leg_R")):
		part(nm, "root", (side * 0.14, 0, hip))
		tube(nm, "grey_cloth", [(side * 0.14, 0, hip), (side * 0.14, 0, 0.18)], [0.11, 0.09], n=8)
		boot(nm, (side * 0.14, 0, 0.0), 1.2)
	part("body", "root", (0, 0, hip))
	b = "body"
	# a long, flared oilskin coat over a cream jumper
	lathe(b, "oilskin", [(0.0, 0.2), (0.5, 0.2), (0.52, 0.26), (0.47, 0.5), (0.44, 0.75), (0.45, 0.95), (0.38, 1.1), (0.2, 1.17), (0.0, 1.18)], n=24, scale=(1.0, 0.85, 1.0))
	box(b, "wool_cream", (0.22, 0.05, 0.42), (0, -0.37, 0.86), bevel=0.02)
	torus(b, "wool_cream", 0.22, 0.07, (0, -0.02, 1.13), seg=16, segr=6)
	for sx in (-1, 1):
		tube(b, "oilskin_dk", [(sx * 0.1, -0.38, 1.06), (sx * 0.16, -0.39, 0.86), (sx * 0.15, -0.4, 0.5)], 0.03, n=5)
		for k in range(4):
			box(b, "brass", (0.05, 0.02, 0.02), (sx * 0.15, -0.4, 0.98 - k * 0.14), bevel=0.005)
		box(b, "oilskin_dk", (0.18, 0.08, 0.16), (sx * 0.27, -0.33, 0.52), bevel=0.03)
	torus(b, "leather", 0.45, 0.035, (0, 0, 0.66), seg=24, segr=5)
	box(b, "brass", (0.12, 0.04, 0.1), (0, -0.42, 0.66), bevel=0.01)
	# purse of coins and an oil can on the belt
	sphere(b, "leather", 0.1, (-0.36, -0.22, 0.56), scale=(0.8, 0.7, 1.0), seg=10, rings=7)
	cyl(b, "brass_old", 0.08, 0.2, (0.38, -0.16, 0.46), n=10)
	cone(b, "brass_old", 0.08, 0.08, (0.38, -0.16, 0.66), n=10)
	tube(b, "brass_old", [(0.38, -0.16, 0.72), (0.38, -0.28, 0.8)], 0.01, n=4)
	# the pack: a wooden frame with little clean lanterns hung all over it
	box(b, "wood_dark", (0.06, 0.06, 1.1), (-0.3, 0.42, 1.05), bevel=0.01)
	box(b, "wood_dark", (0.06, 0.06, 1.1), (0.3, 0.42, 1.05), bevel=0.01)
	for z in (0.65, 1.05, 1.45):
		box(b, "wood_dark", (0.7, 0.06, 0.05), (0, 0.42, z), bevel=0.01)
	box(b, "leather", (0.56, 0.3, 0.5), (0, 0.32, 0.88), bevel=0.06)
	for (lx, lz) in ((-0.36, 1.32), (0.36, 1.32), (-0.36, 0.92), (0.36, 0.92), (0.0, 1.62)):
		lantern(b, (lx, 0.5, lz - 0.18), 0.75)
	for sx in (-1, 1):
		tube(b, "leather", [(sx * 0.2, -0.2, 1.12), (sx * 0.24, 0.2, 1.1), (sx * 0.24, 0.3, 0.7)], 0.03, n=5)
	part("head", "body", (0, 0, 1.15))
	h = "head"
	hc = Vector((0, -0.04, 1.42))
	sphere(h, "skin", 0.26, hc, seg=18, rings=12)
	face(h, hc, 0.26, 0.095, 0.0, 0.034, brows="hair_grey")
	for sx in (-1, 1):
		tube(h, "hair_grey", [hc + Vector((sx * 0.22, -0.08, 0.05)), hc + Vector((sx * 0.27, -0.06, -0.1)), hc + Vector((sx * 0.22, -0.04, -0.24))], [0.07, 0.065, 0.04], n=6)
	# the sou'wester: a wide brim, longer at the back
	lathe(h, "yellow", [(0.0, 0.3), (0.27, 0.26), (0.3, 0.12), (0.31, 0.06)], loc=tuple(hc), n=22)
	lathe(h, "yellow", [(0.28, 0.07), (0.44, 0.02), (0.46, 0.0), (0.42, 0.0), (0.28, 0.05)], loc=tuple(hc + Vector((0, 0.03, 0.0))), n=24, scale=(1.0, 1.12, 1.0))
	tube(h, "leather", [hc + Vector((-0.24, -0.05, 0.04)), hc + Vector((0, -0.2, -0.22)), hc + Vector((0.24, -0.05, 0.04))], 0.012, n=4)
	for side, nm in ((-1, "arm_L"), (1, "arm_R")):
		sh = Vector((side * 0.42, 0, 1.0))
		part(nm, "body", sh)
		hand = sh + Vector((side * 0.1, -0.05, -0.46))
		tube(nm, "oilskin", [sh, sh + Vector((side * 0.07, -0.02, -0.22)), hand + Vector((0, 0, 0.1))], [0.11, 0.1, 0.1], n=8)
		torus(nm, "oilskin_dk", 0.1, 0.03, hand + Vector((0, 0, 0.12)), seg=12, segr=4)
		sphere(nm, "skin", 0.08, hand, seg=10, rings=7)
	# she leans on a pole with a lantern hung from the top
	part("pole", "arm_R", (0.52, -0.05, 0.54))
	cyl("pole", "wood_dark", 0.03, 1.9, (0.52, -0.08, -0.1), n=6)
	tube("pole", "wood_dark", [(0.52, -0.08, 1.8), (0.66, -0.08, 1.86), (0.76, -0.08, 1.78)], 0.025, n=5)
	lantern("pole", (0.76, -0.08, 1.48), 1.1)
	marker("lamp", (0.76, -0.08, 1.58), "pole")
	build_objects()
	walk, idle = limb_walk(("leg_L", "leg_R"), ("arm_L", "arm_R"), "body", "head", step=20, swing=14)
	wave = {"arm_L": lambda ph: (None, (0, 120 + S(ph * 2, 25), 0), None), "head": lambda ph: (None, (S(ph, 4), 0, 8), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.02))), None, None)}
	anims({"walk": (18, walk), "idle": (52, idle), "wave": (24, wave)})
	export("trader", ao_dist=0.25, ao_k=0.5)


if __name__ == "__main__":  # people.py and pets.py build everyone but the trader now
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	todo = [("keeper", keeper), ("girl", girl), ("seal", seal), ("gull", gull), ("hermit", hermit),
		("wavecrab", lambda: small_crab("wavecrab", "shell_teal", True, True, 450)),
		("spearcrab", lambda: small_crab("wild_spearcrab", "verdigris", False, False, 451, spear=True)),
		("heron", heron), ("kelpeel", kelpeel), ("puffer", puffer), ("puffin", puffin), ("wild_urchin", wild_urchin), ("trader", trader)]
	for name, fn in todo:
		if "all" in which or name in which:
			fn()
