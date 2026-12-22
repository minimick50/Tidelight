import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

FRONT = -math.pi / 2      # the side facing the camera (-Y)


def arch_door(p, ang, r, z0, w=0.72, h=1.25, depth=0.3):
	"""an arched wooden door set into a round wall at angle ang"""
	c = Vector((math.cos(ang) * r, math.sin(ang) * r, 0))
	rot = math.degrees(ang) + 90
	inward = Vector((math.cos(ang), math.sin(ang), 0))
	dc = c - inward * 0.12
	box(p, "wood_dark", (w + 0.04, 0.08, h - w / 2), (dc.x, dc.y, z0 + (h - w / 2) / 2), (0, 0, rot), bevel=0.01)
	cyl(p, "wood_dark", w / 2, 0.08, (dc.x, dc.y, z0 + h - w / 2), rot=(90, 0, rot), n=14, smooth=False)
	for k in range(4):
		x = (k - 1.5) * w / 4.2
		q = dc + Vector((math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2), 0)) * x + inward * 0.05
		box(p, "wood", (w / 4.6, 0.02, h - w / 2 - 0.08), (q.x, q.y, z0 + (h - w / 2) / 2), (0, 0, rot), bevel=0.004)
	for zz in (0.35, h - w / 2 - 0.15):
		q = dc + inward * 0.065
		box(p, "iron", (w * 0.95, 0.02, 0.05), (q.x, q.y, z0 + zz), (0, 0, rot), bevel=0.003)
	q = dc + inward * 0.08 + Vector((math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2), 0)) * w * 0.28
	torus(p, "brass", 0.05, 0.012, (q.x, q.y, z0 + 0.62), rot=(90, 0, rot), seg=10, segr=4)
	# voussoirs round the arch
	nv = 9
	for k in range(nv):
		a = math.pi * k / (nv - 1)
		off = Vector((math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2), 0)) * math.cos(a) * (w / 2 + 0.11)
		q = c + off - inward * 0.02
		box(p, "stone_pale", (0.2, 0.26, 0.14), (q.x, q.y, z0 + h - w / 2 + math.sin(a) * (w / 2 + 0.11)),
			(math.degrees(a) - 90, 0, rot) if False else (0, -(math.degrees(a) - 90), rot), bevel=0.03)
	for sx in (-1, 1):
		for k in range(3):
			off = Vector((math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2), 0)) * sx * (w / 2 + 0.1)
			q = c + off - inward * 0.02
			box(p, "stone_pale", (0.24, 0.26, 0.24), (q.x, q.y, z0 + 0.14 + k * 0.28), (0, 0, rot), bevel=0.03)
	box(p, "stone_pale", (w + 0.4, 0.45, 0.1), (c.x + inward.x * 0.05, c.y + inward.y * 0.05, z0 + 0.05), (0, 0, rot), bevel=0.03)


def window(p, ang, r, z, w=0.3, h=0.42, round_top=True):
	c = Vector((math.cos(ang) * r, math.sin(ang) * r, 0))
	inward = Vector((math.cos(ang), math.sin(ang), 0))
	rot = math.degrees(ang) + 90
	q = c - inward * 0.1
	box(p, "window", (w, 0.08, h), (q.x, q.y, z), (0, 0, rot), bevel=0)
	if round_top:
		cyl(p, "window", w / 2, 0.08, (q.x, q.y, z + h / 2), rot=(90, 0, rot), n=10, smooth=False)
	q2 = c - inward * 0.02
	box(p, "wood_dark", (0.035, 0.05, h), (q2.x, q2.y, z), (0, 0, rot), bevel=0)
	box(p, "wood_dark", (w, 0.05, 0.035), (q2.x, q2.y, z + 0.02), (0, 0, rot), bevel=0)
	box(p, "stone_pale", (w + 0.16, 0.2, 0.07), (c.x, c.y, z - h / 2 - 0.035), (0, 0, rot), bevel=0.02)


# ------------------------------------------------------------------ lighthouse
def lighthouse(lvl):
	reset(100 + lvl)
	part("tower")
	p = "tower"
	H = 4.2 + 0.2 * (lvl - 1)
	z0 = 0.32
	# round stepped plinth
	stone_ring(p, 1.85, 0.0, z0, "stone_dark", row=z0, blen=0.6, depth=0.5)
	flagstones(p, 1.72, z0, "cobble", tile=0.46)
	r0, r1 = 1.42, 1.06
	gaps = [(FRONT, z0, z0 + 1.32, 0.95), (FRONT + 0.25, z0 + 2.0, z0 + 2.62, 0.42), (FRONT - 0.35, z0 + 3.2, z0 + 3.82, 0.42),
		(FRONT + 1.6, z0 + 2.7, z0 + 3.3, 0.42)]
	stone_ring(p, r0, z0, z0 + H, "stone", r1=r1, row=0.34, blen=0.62, depth=0.26, gaps=gaps, jitter=0.035)
	rr = lambda z: r0 + (r1 - r0) * (z - z0) / H
	arch_door(p, FRONT, rr(z0) + 0.02, z0, 0.72, 1.28)
	window(p, FRONT + 0.25, rr(z0 + 2.3), z0 + 2.3)
	window(p, FRONT - 0.35, rr(z0 + 3.5), z0 + 3.5)
	window(p, FRONT + 1.6, rr(z0 + 3.0), z0 + 3.0)
	zt = z0 + H
	# corbelled gallery
	stone_ring(p, r1, zt, zt + 0.32, "stone_pale", r1=r1 + 0.3, row=0.16, blen=0.36, depth=0.3, mortar=False)
	cyl(p, "stone_dark", r1 + 0.45, 0.14, (0, 0, zt + 0.32), n=32, smooth=False, bevel=0.03)
	zg = zt + 0.46
	for k in range(24):
		a = 2 * math.pi * k / 24
		cyl(p, "brass", 0.022, 0.48, (math.cos(a) * (r1 + 0.38), math.sin(a) * (r1 + 0.38), zg), n=6)
	for zz in (0.24, 0.48):
		torus(p, "brass", r1 + 0.38, 0.022, (0, 0, zg + zz), seg=40, segr=5)
	# lantern room
	cyl(p, "brass_old", 0.92, 0.26, (0, 0, zg), n=12, smooth=False, bevel=0.02)
	lg = 1.05
	cyl(p, "glass", 0.78, lg, (0, 0, zg + 0.26), n=12, smooth=False)
	for k in range(12):
		a = 2 * math.pi * k / 12 + math.pi / 12
		box(p, "bronze", (0.06, 0.05, lg), (math.cos(a) * 0.79, math.sin(a) * 0.79, zg + 0.26 + lg / 2), (0, 0, math.degrees(a)), bevel=0.01)
	torus(p, "bronze", 0.8, 0.03, (0, 0, zg + 0.26 + lg * 0.5), seg=24, segr=4)
	sphere(p, "flame", 0.28, (0, 0, zg + 0.26 + lg * 0.5), seg=12, rings=8)
	marker("lamp", (0, 0, zg + 0.26 + lg * 0.5))
	zd = zg + 0.26 + lg
	cyl(p, "bronze", 0.96, 0.08, (0, 0, zd), n=24, smooth=False)
	lathe(p, "bronze", [(0.94, zd + 0.08), (0.9, zd + 0.22), (0.78, zd + 0.42), (0.55, zd + 0.62), (0.3, zd + 0.74), (0.12, zd + 0.8), (0.0, zd + 0.81)], n=24)
	for k in range(12):
		a = 2 * math.pi * k / 12
		pts = [(math.cos(a) * r_, math.sin(a) * r_, z) for r_, z in [(0.95, zd + 0.1), (0.91, zd + 0.24), (0.79, zd + 0.44), (0.56, zd + 0.64), (0.31, zd + 0.76), (0.12, zd + 0.82)]]
		tube(p, "brass_old", pts, 0.018, n=4)
	cyl(p, "bronze", 0.14, 0.2, (0, 0, zd + 0.78), n=10)
	sphere(p, "brass", 0.16, (0, 0, zd + 1.06), seg=12, rings=8)
	cone(p, "brass", 0.05, 0.4, (0, 0, zd + 1.18), n=8)
	# level dressing (lighthouse_stages board)
	if lvl >= 2:
		rope(p, [(math.cos(a / 10 * 2 * math.pi) * (r1 + 0.42), math.sin(a / 10 * 2 * math.pi) * (r1 + 0.42), zg + 0.2 - 0.12 * math.sin(a * math.pi / 2.5) ** 2) for a in range(11)], 0.035)
		for k in range(3):
			torus(p, "rope", 0.32 - k * 0.07, 0.045, (1.3, -1.55, z0 + 0.05 + k * 0.07), seg=16, segr=6)
		# bell on a post
		cyl(p, "wood_dark", 0.07, 2.4, (1.75, -0.6, 0), n=8)
		tube(p, "brass", [(1.75, -0.6, 2.3), (1.75, -1.05, 2.35)], 0.025, n=5)
		lathe(p, "brass_old", [(0.0, 2.3), (0.06, 2.3), (0.09, 2.18), (0.14, 2.02), (0.0, 2.02)], (1.75, -1.05, 0), n=14)
	if lvl >= 3:
		for k in range(10):
			a = 2 * math.pi * k / 10 + 0.3
			box(p, "brass", (0.12, 0.03, 0.08), (math.cos(a) * (rr(z0 + 1.6) + 0.02), math.sin(a) * (rr(z0 + 1.6) + 0.02), z0 + 1.6), (0, 0, math.degrees(a) + 90), bevel=0.01)
		flag(p, (-1.65, -0.5, 0.0), 3.0, 0.75)
		for q, s in [((-1.35, -1.45, 0), 0.38), ((-0.95, -1.6, 0), 0.3)]:
			box(p, "wood", (s, s, s), (q[0], q[1], s / 2), (0, 0, 15), bevel=0.02)
			box(p, "brass", (s + 0.02, s + 0.02, 0.04), (q[0], q[1], s * 0.8), (0, 0, 15), bevel=0.01)
		cyl(p, "wood", 0.18, 0.5, (1.0, -1.75, 0), n=12)
		for zz in (0.08, 0.42):
			torus(p, "iron", 0.18, 0.015, (1.0, -1.75, zz), seg=14, segr=4)
	if lvl >= 4:
		flag(p, (0.0, 1.2, zg - 0.1), 2.2, 0.8)
		# winch and ladder
		cyl(p, "wood", 0.22, 0.6, (1.5, -1.3, 0.35), rot=(0, 90, 0), n=12)
		for k in range(6):
			torus(p, "rope", 0.23, 0.025, (1.25 + k * 0.09, -1.3, 0.35), rot=(0, 90, 0), seg=14, segr=4)
		gear(p, (1.9, -1.3, 0.35), 0.3, 0.05, 14, rot=(0, 90, 0))
		tube(p, "brass", [(-0.9, -0.95, zt - 0.5), (-1.6, -1.2, zt - 0.4)], 0.03, n=6)
		lantern(p, (-1.6, -1.2, zt - 0.9), 1.4)
	export("lighthouse_%d" % lvl, ao_dist=0.7)


# ------------------------------------------------------------------ cottage
def cottage():
	reset(200)
	part("house")
	p = "house"
	w, d, h = 3.0, 2.6, 2.0
	box(p, "stone_dark", (w + 0.25, d + 0.25, 0.2), (0, 0, 0.1), bevel=0.04)
	stone_wall(p, (-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), 0.2, h, "stone", row=0.3, blen=0.45, depth=0.28, mortar=False)
	stone_wall(p, (w / 2, d / 2, 0), (-w / 2, d / 2, 0), 0.2, h, "stone", row=0.3, blen=0.45, depth=0.28, mortar=False)
	stone_wall(p, (w / 2, -d / 2, 0), (w / 2, d / 2, 0), 0.2, h, "stone", row=0.3, blen=0.45, depth=0.28, mortar=False)
	stone_wall(p, (-w / 2, d / 2, 0), (-w / 2, -d / 2, 0), 0.2, h, "stone", row=0.3, blen=0.45, depth=0.28, mortar=False)
	box(p, "mortar", (w - 0.1, d - 0.1, h - 0.2), (0, 0, 0.2 + (h - 0.2) / 2), bevel=0)
	# gable walls up into the roof
	for sx in (-1, 1):
		poly_prism(p, "stone", [(-d / 2 - 0.05, 0), (d / 2 + 0.05, 0), (0, 1.35)], 0.28, (sx * w / 2 - 0.14, 0, h), (90, 0, 90), bevel=0.03)
	# slate roof: overlapping rows of slates
	rl = math.hypot(d / 2 + 0.35, 1.45)
	ang = math.degrees(math.atan2(1.45, d / 2 + 0.35))
	for sy in (-1, 1):
		rows = 8
		for i in range(rows):
			t = (i + 0.5) / rows
			y = sy * (d / 2 + 0.35) * (1 - t)
			z = h - 0.05 + 1.45 * t
			for k in range(int((w + 0.5) / 0.3)):
				x = -(w + 0.5) / 2 + 0.3 * (k + 0.5) + (i % 2) * 0.15 - 0.075
				if abs(x) > (w + 0.5) / 2:
					continue
				box(p, "slate", (0.29, rl / rows * 1.35, 0.05), (x, y, z), (sy * -ang if sy < 0 else ang, 0, 0) if False else (-sy * ang, 0, 0), bevel=0.01)
	box(p, "stone_dark", (w + 0.55, 0.2, 0.16), (0, 0, h + 1.43), bevel=0.04)
	# chimney
	stone_base(p, 0.5, 0.5, 1.7, "stone", (w * 0.3, 0.45, h), row=0.25, blen=0.25)
	box(p, "stone_dark", (0.62, 0.62, 0.1), (w * 0.3, 0.45, h + 1.75), bevel=0.02)
	cyl(p, "black", 0.12, 0.12, (w * 0.3, 0.45, h + 1.76), n=8)
	# door and windows (front = -Y)
	box(p, "wood_dark", (0.66, 0.1, 1.25), (-0.75, -d / 2 - 0.12, 0.2 + 0.62), bevel=0.01)
	for k in range(3):
		box(p, "wood", (0.19, 0.03, 1.15), (-0.97 + k * 0.22, -d / 2 - 0.18, 0.82), bevel=0.004)
	box(p, "stone_pale", (0.9, 0.3, 0.16), (-0.75, -d / 2 - 0.14, 1.52), bevel=0.03)
	torus(p, "brass", 0.05, 0.012, (-0.57, -d / 2 - 0.2, 0.85), rot=(90, 0, 0), seg=10, segr=4)
	for x in (0.35, 1.05):
		box(p, "window", (0.44, 0.08, 0.52), (x, -d / 2 - 0.1, 1.25), bevel=0)
		box(p, "wood_dark", (0.04, 0.06, 0.52), (x, -d / 2 - 0.15, 1.25), bevel=0)
		box(p, "wood_dark", (0.44, 0.06, 0.04), (x, -d / 2 - 0.15, 1.25), bevel=0)
		box(p, "wood_dark", (0.56, 0.18, 0.07), (x, -d / 2 - 0.17, 0.96), bevel=0.01)
	box(p, "window", (0.08, 0.44, 0.52), (w / 2 + 0.1, 0.3, 1.25), bevel=0)
	box(p, "wood_dark", (0.06, 0.04, 0.52), (w / 2 + 0.15, 0.3, 1.25), bevel=0)
	lantern(p, (-1.3, -d / 2 - 0.25, 1.35), 1.2)
	tube(p, "brass", [(-1.3, -d / 2 - 0.1, 1.85), (-1.3, -d / 2 - 0.25, 1.85), (-1.3, -d / 2 - 0.25, 1.75)], 0.015, n=4)
	cyl(p, "wood", 0.2, 0.55, (1.2, -d / 2 - 0.4, 0.2), n=12)
	torus(p, "iron", 0.2, 0.013, (1.2, -d / 2 - 0.4, 0.3), seg=14, segr=4)
	torus(p, "iron", 0.2, 0.013, (1.2, -d / 2 - 0.4, 0.62), seg=14, segr=4)
	export("cottage", ao_dist=0.6)


# ------------------------------------------------------------------ workshop
def workshop():
	reset(210)
	part("shop")
	p = "shop"
	box(p, "stone_dark", (3.8, 2.6, 0.2), (0, 0, 0.1), bevel=0.04)
	for k in range(int(3.6 / 0.3)):
		box(p, "wood", (0.28, 2.4, 0.06), (-1.65 + k * 0.3, 0, 0.23), bevel=0.01)
	stone_wall(p, (-1.75, 1.15, 0), (1.75, 1.15, 0), 0.2, 1.4, "stone", row=0.28, blen=0.4, depth=0.3, cap="stone_pale")
	stone_wall(p, (-1.75, 1.15, 0), (-1.75, -0.3, 0), 0.2, 1.0, "stone", row=0.28, blen=0.4, depth=0.3, cap="stone_pale")
	for x, y in [(-1.7, -1.1), (1.7, -1.1), (-1.7, 1.1), (1.7, 1.1)]:
		box(p, "wood_dark", (0.2, 0.2, 2.4), (x, y, 1.2), bevel=0.02)
		box(p, "brass", (0.24, 0.24, 0.05), (x, y, 1.9), bevel=0.01)
	for y in (-1.1, 1.1):
		box(p, "wood_dark", (3.6, 0.18, 0.18), (0, y, 2.35), bevel=0.02)
	# teal plank roof
	for sy in (-1, 1):
		for k in range(12):
			x = -1.95 + k * 0.355
			box(p, "teal", (0.34, 1.65, 0.06), (x, sy * 0.78, 2.78 - 0.0), (sy * -27, 0, 0), bevel=0.01, tint=rnd(0.85, 1.12))
	box(p, "wood_dark", (4.3, 0.16, 0.16), (0, 0, 3.17), bevel=0.02)
	for sx in (-1, 1):
		poly_prism(p, "wood", [(-1.4, 0), (1.4, 0), (0, 0.75)], 0.08, (sx * 1.75 - 0.04, 0, 2.42), (90, 0, 90), bevel=0.01)
	# striped awning out front
	for k in range(8):
		box(p, "teal_cloth" if k % 2 == 0 else "cream", (0.42, 0.75, 0.03), (-1.55 + k * 0.44, -1.45, 2.05), (-24, 0, 0), bevel=0)
	# forge with glowing coals
	stone_base(p, 0.95, 0.8, 0.85, "stone_dark", (-0.9, 0.55, 0.2), row=0.28, blen=0.3)
	box(p, "flame", (0.6, 0.45, 0.08), (-0.9, 0.5, 1.07), bevel=0.02)
	stone_base(p, 0.5, 0.5, 1.3, "stone_dark", (-0.9, 0.75, 1.05), row=0.26, blen=0.25)
	marker("forge", (-0.9, 0.5, 1.3))
	# anvil and bench
	box(p, "iron", (0.4, 0.18, 0.14), (0.3, -0.2, 0.75), bevel=0.03)
	box(p, "iron", (0.16, 0.14, 0.42), (0.3, -0.2, 0.46), bevel=0.02)
	box(p, "wood", (1.2, 0.55, 0.08), (1.0, 0.75, 0.95), bevel=0.02)
	for x in (0.5, 1.5):
		box(p, "wood_dark", (0.08, 0.5, 0.72), (x, 0.75, 0.56), bevel=0.01)
	gear(p, (1.25, 0.8, 1.15), 0.18, 0.04, 12, rot=(90, 0, 0))
	# gear sign on the gable
	gear(p, (0, -1.25, 2.75), 0.32, 0.06, 14, rot=(90, 0, 0))
	# crane with a hanging crate
	cyl(p, "wood_dark", 0.08, 2.9, (1.95, -1.3, 0.2), n=8)
	tube(p, "wood_dark", [(1.95, -1.3, 3.0), (2.8, -1.3, 2.9)], 0.06, n=6)
	tube(p, "rope", [(2.75, -1.3, 2.88), (2.75, -1.3, 1.6)], 0.015, n=4)
	box(p, "wood", (0.42, 0.42, 0.38), (2.75, -1.3, 1.38), bevel=0.02)
	for q, s in [((1.2, -0.7, 0.2), 0.5), ((1.3, -0.65, 0.7), 0.38)]:
		box(p, "wood", (s, s, s), (q[0], q[1], q[2] + s / 2), (0, 0, 12), bevel=0.02)
	lantern(p, (-1.7, -1.25, 1.55), 1.2)
	export("workshop", ao_dist=0.6)


# ------------------------------------------------------------------ pet shed (station)
def station():
	reset(220)
	p = "shed"
	part(p)
	w, d = 2.2, 1.7
	stone_base(p, w + 0.2, d + 0.2, 0.42, "stone", (0, 0, 0), row=0.21, blen=0.36)
	for x in (-w / 2, w / 2):
		for y in (-d / 2, d / 2):
			box(p, "wood_dark", (0.14, 0.14, 1.3), (x, y, 0.42 + 0.65), bevel=0.02)
	for k in range(int(w / 0.18)):
		box(p, "teal", (0.17, 0.06, 1.2), (-w / 2 + 0.09 + k * 0.18, -d / 2, 1.02), bevel=0.01, tint=rnd(0.85, 1.1))
		box(p, "teal", (0.17, 0.06, 1.2), (-w / 2 + 0.09 + k * 0.18, d / 2, 1.02), bevel=0.01, tint=rnd(0.85, 1.1))
	for k in range(int(d / 0.18)):
		for sx in (-1, 1):
			box(p, "teal", (0.06, 0.17, 1.2), (sx * w / 2, -d / 2 + 0.09 + k * 0.18, 1.02), bevel=0.01, tint=rnd(0.85, 1.1))
	for zz in (0.5, 1.6):
		box(p, "wood_dark", (w + 0.1, d + 0.1, 0.1), (0, 0, zz), bevel=0.02)
		box(p, "brass", (0.2, 0.2, 0.12), (w / 2, -d / 2, zz), bevel=0.01)
		box(p, "brass", (0.2, 0.2, 0.12), (-w / 2, -d / 2, zz), bevel=0.01)
	for sy in (-1, 1):
		for k in range(8):
			box(p, "teal", (0.3, 1.25, 0.05), (-1.2 + k * 0.33 + 0.08, sy * 0.55, 1.95), (-sy * 33, 0, 0), bevel=0.01, tint=rnd(0.8, 1.05))
	box(p, "brass", (2.75, 0.12, 0.12), (0, 0, 2.3), bevel=0.02)
	for sx in (-1, 1):
		poly_prism(p, "teal", [(-1.0, 0), (1.0, 0), (0, 0.68)], 0.06, (sx * (w / 2 + 0.05) - 0.03, 0, 1.62), (90, 0, 90))
	window(p, -math.pi / 2, d / 2 + 0.05, 1.15, 0.36, 0.38) if False else None
	box(p, "window", (0.4, 0.06, 0.36), (0.45, -d / 2 - 0.03, 1.15), bevel=0)
	torus(p, "brass", 0.21, 0.025, (0.45, -d / 2 - 0.06, 1.15), rot=(90, 0, 0), seg=16, segr=4)
	box(p, "wood_dark", (0.6, 0.08, 0.9), (-0.45, -d / 2 - 0.04, 0.92), bevel=0.01)
	lantern(p, (-1.0, -d / 2 - 0.15, 1.55), 1.0)
	marker("door", (-0.45, -d / 2 - 0.5, 0.42))
	export("station", ao_dist=0.5)


# ------------------------------------------------------------------ tide pool
def tidepool():
	reset(230)
	p = "pool"
	part(p)
	stone_ring(p, 1.25, 0.0, 0.32, "stone", r1=1.2, row=0.16, blen=0.38, depth=0.3, mortar=False)
	cyl(p, "teal", 1.05, 0.18, (0, 0, 0.0), n=24, smooth=False)
	barnacles(p, (0.8, -0.8, 0.3), 3, 0.04, 0.05)
	starfish(p, (-0.9, -0.75, 0.33), 0.08, 30)
	for k in range(3):
		a = k * 2.1 + 0.4
		tube(p, "kelp", [(math.cos(a) * 0.7, math.sin(a) * 0.7, 0.1), (math.cos(a) * 0.72, math.sin(a) * 0.68, 0.35), (math.cos(a) * 0.78, math.sin(a) * 0.74, 0.55)], [0.04, 0.03, 0.01], n=4)
	marker("water", (0, 0, 0.2))
	export("tidepool", ao_dist=0.5)


# ------------------------------------------------------------------ small props
def lamppost(stone=True):
	reset(250 + stone)
	p = "post"
	part(p)
	if stone:
		stone_base(p, 0.34, 0.34, 0.6, "stone_dark", (0, 0, 0), row=0.2, blen=0.34)
		y = 0.6
	else:
		cyl(p, "wood_dark", 0.07, 0.9, (0, 0, 0), r2=0.06, n=8)
		y = 0.9
	box(p, "brass", (0.34, 0.34, 0.05), (0, 0, y + 0.025), bevel=0.01)
	lantern(p, (0, 0, y + 0.05), 1.6)
	marker("light", (0, 0, y + 0.22))
	export("lamppost" if stone else "lamppost_wood", ao_dist=0.3)


def crate():
	reset(260)
	part("c")
	box("c", "wood", (0.6, 0.6, 0.6), (0, 0, 0.3), bevel=0.03)
	for sx in (-1, 1):
		box("c", "wood_dark", (0.64, 0.08, 0.08), (0, sx * 0.28, 0.3), (0, 45 * sx, 0), bevel=0.01)
		box("c", "wood_dark", (0.08, 0.64, 0.08), (sx * 0.28, 0, 0.3), (45 * sx, 0, 0), bevel=0.01)
	box("c", "brass", (0.64, 0.64, 0.04), (0, 0, 0.58), bevel=0.01)
	export("crate", ao_dist=0.3)


def barrel():
	reset(261)
	part("b")
	lathe("b", "wood", [(0.0, 0.0), (0.24, 0.0), (0.29, 0.35), (0.24, 0.7), (0.0, 0.7)], n=16)
	for z, r_ in ((0.1, 0.26), (0.6, 0.26), (0.35, 0.295)):
		torus("b", "iron", r_, 0.016, (0, 0, z), seg=16, segr=4)
	export("barrel", ao_dist=0.3)


def bollard():
	reset(262)
	part("b")
	cyl("b", "wood_dark", 0.11, 0.55, (0, 0, 0), r2=0.09, n=10)
	torus("b", "iron", 0.1, 0.014, (0, 0, 0.45), seg=12, segr=4)
	torus("b", "rope", 0.13, 0.03, (0, 0, 0.3), seg=12, segr=5)
	export("bollard", ao_dist=0.2)


def flagpole():
	reset(263)
	part("f")
	cyl("f", "stone_dark", 0.2, 0.25, (0, 0, 0), n=8)
	flag("f", (0, 0, 0.25), 3.1, 1.0)
	export("flagpole", ao_dist=0.3)


# ------------------------------------------------------------------ the sailing boat
def boat():
	reset(270)
	p = "hull"
	part(p)
	# hull: lofted from sections along X (bow at +X)
	L = 3.4
	secs = []
	n = 11
	for i in range(n):
		t = i / (n - 1)
		x = -L / 2 + L * t
		half = 0.62 * math.sin(math.pi * min(1.0, 0.12 + t * 0.95)) ** 0.7
		if t > 0.85:
			half *= (1 - t) / 0.15 * 0.9 + 0.1
		depth = 0.5 * (0.7 + 0.3 * math.sin(math.pi * t))
		sheer = 0.55 + 0.25 * max(0, t - 0.7) / 0.3 + 0.1 * max(0, 0.15 - t) / 0.15
		secs.append((x, half, depth, sheer))
	import bmesh as _b
	bm = _b.new()
	rings = []
	prof = [(-1.0, 1.0), (-0.95, 0.4), (-0.6, 0.0), (0.0, -0.08), (0.6, 0.0), (0.95, 0.4), (1.0, 1.0)]
	for x, half, depth, sheer in secs:
		ring = []
		for py, pz in prof:
			z = sheer - depth + (pz + 0.08) / 1.08 * depth if pz < 1.0 else sheer
			ring.append(bm.verts.new((x, py * half, z)))
		rings.append(ring)
	for i in range(len(rings) - 1):
		A, B = rings[i], rings[i + 1]
		for j in range(len(prof) - 1):
			bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
	bm.faces.new(list(rings[0]))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.05)
	from kit import _put
	_put(p, bm, "teal", (0, 0, 0), (0, 0, 0), 1.0, True)
	# planking stripes and gunwale
	for k in range(3):
		zz = 0.22 + k * 0.12
		pts = []
		for x, half, depth, sheer in secs:
			pts.append((x, -half * (0.82 + 0.06 * k) - 0.02, sheer - depth + depth * (0.35 + 0.25 * k)))
		tube(p, "wood_dark", pts, 0.012, n=4)
	for sy in (-1, 1):
		tube(p, "brass_old", [(x, sy * half, sheer + 0.01) for x, half, depth, sheer in secs], 0.035, n=5)
	box(p, "wood", (2.6, 0.9, 0.04), (-0.1, 0, 0.25), bevel=0.01)
	for x in (-0.6, 0.5):
		box(p, "wood", (0.22, 1.05, 0.05), (x, 0, 0.42), bevel=0.01)
	# cargo chest and lantern
	box(p, "wood", (0.5, 0.4, 0.32), (-1.0, 0.1, 0.42), bevel=0.02)
	box(p, "brass", (0.52, 0.42, 0.05), (-1.0, 0.1, 0.55), bevel=0.01)
	tube(p, "brass", [(1.35, 0, 0.7), (1.45, 0, 1.4), (1.75, 0, 1.45)], 0.022, n=5)
	lantern(p, (1.75, 0, 1.06), 1.4)
	# mast and sail with the lighthouse mark
	cyl(p, "wood_dark", 0.06, 3.0, (0.1, 0, 0.25), r2=0.045, n=8)
	tube(p, "wood_dark", [(-1.1, 0, 3.0), (1.1, 0, 3.0)], 0.04, n=6)
	tube(p, "wood_dark", [(-1.0, 0, 1.15), (1.0, 0, 1.15)], 0.035, n=6)
	pts = []
	for i in range(9):
		t = i / 8
		pts.append((-1.0 + 2.0 * t, -0.18 * math.sin(math.pi * t)))
	sail_top, sail_bot = 2.95, 1.2
	bm2 = _b.new()
	grid = []
	for i in range(9):
		col = []
		for j in range(6):
			u = j / 5
			x = -1.0 + 2.0 * (i / 8)
			bulge = -0.35 * math.sin(math.pi * i / 8) * math.sin(math.pi * u)
			col.append(bm2.verts.new((x, bulge - 0.06, sail_bot + (sail_top - sail_bot) * u)))
		grid.append(col)
	for i in range(8):
		for j in range(5):
			bm2.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
	bmesh.ops.solidify(bm2, geom=list(bm2.faces), thickness=0.02)
	_put(p, bm2, "yellow", (0, 0, 0), (0, 0, 0), 1.0, True)
	# teal lighthouse emblem on the sail
	sheet(p, "teal", [(-0.15, 0), (0.15, 0), (0.1, 0.55), (-0.1, 0.55)], (0.0, -0.42, 1.7), thick=0.01)
	sheet(p, "teal", [(-0.16, 0), (0.16, 0), (0.16, 0.18), (-0.16, 0.18)], (0.0, -0.42, 2.27), thick=0.01)
	sheet(p, "teal", [(-0.45, 0), (0.45, 0), (0.3, 0.12), (-0.3, 0.12)], (0.0, -0.4, 1.6), thick=0.01)
	rope(p, [(0.1, 0, 3.0), (1.6, 0, 0.6)], 0.012, twist=False)
	rope(p, [(0.1, 0, 3.0), (-1.6, 0, 0.6)], 0.012, twist=False)
	sphere(p, "white", 0.16, (0.2, -0.65, 0.35), scale=(1, 1, 1.4), seg=10, rings=7)
	torus(p, "teal_cloth", 0.15, 0.03, (0.2, -0.65, 0.35), rot=(0, 0, 0), seg=12, segr=4)
	marker("seat", (-0.2, 0, 0.3))
	export("boat", ao_dist=0.4)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	a = "all" in which
	if a or "lighthouse" in which:
		for l in (1, 2, 3, 4):
			lighthouse(l)
	if a or "cottage" in which:
		cottage()
	if a or "workshop" in which:
		workshop()
	if a or "station" in which:
		station()
	if a or "tidepool" in which:
		tidepool()
	if a or "props" in which:
		lamppost(True)
		lamppost(False)
		crate()
		barrel()
		bollard()
		flagpole()
	if a or "boat" in which:
		boat()
