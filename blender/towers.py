import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

# Every defence stands on a pad: origin = centre of the pad top, front (towards the camera) = -Y.
# The part called "turret" turns to aim; the game rotates it round its vertical axis.


def footing(w, h, lvl, d=None):
	d = d or w
	stone_base("base", w, d, h, "stone", (0, 0, 0), row=h / 2 if h < 0.6 else 0.26, blen=0.32, taper=0.12)
	box("base", "stone_dark", (w * 0.92, d * 0.92, 0.08), (0, 0, h + 0.04), bevel=0.025)
	starfish("base", (w * 0.28, -d * 0.5 - 0.02, 0.12), 0.08, 20)
	barnacles("base", (-w * 0.3, -d * 0.45, 0.02), 4, 0.035, 0.07)
	barnacles("base", (w * 0.35, d * 0.3, 0.02), 3, 0.03, 0.06)


# ------------------------------------------------------------------ harpoon
def harpoon(lvl):
	reset(10 + lvl)
	part("base")
	fw = [0.92, 1.0, 1.06][lvl - 1]
	fh = [0.42, 0.46, 0.5][lvl - 1]
	footing(fw, fh, lvl)
	if lvl >= 2:
		banner("base", (0, -fw * 0.5 - 0.02, fh - 0.05), 0.5, 0.2, wave=True)
	else:
		torus("base", "brass", 0.07, 0.016, (0, -fw * 0.5 - 0.06, fh * 0.5), rot=(90, 0, 0), seg=14, segr=5)
	z0 = fh + 0.08
	part("turret", pivot=(0, 0, z0))
	t = "turret"
	cyl(t, "brass", 0.3, 0.07, (0, 0, z0), n=20, bevel=0.015)
	# A-frame cradle: teal plates edged in brass
	for sx in (-1, 1):
		x = sx * 0.2
		poly_prism(t, "teal", [(-0.26, 0), (0.26, 0), (0.1, 0.46), (-0.1, 0.46)], 0.05, (x - 0.025, 0, z0 + 0.06), (90, 0, 90), bevel=0.01)
		tube(t, "brass", [(x + sx * 0.03, -0.26, z0 + 0.07), (x + sx * 0.03, -0.1, z0 + 0.52)], 0.018, n=5)
		tube(t, "brass", [(x + sx * 0.03, 0.26, z0 + 0.07), (x + sx * 0.03, 0.1, z0 + 0.52)], 0.018, n=5)
		for k in range(3):
			sphere(t, "brass", 0.016, (x + sx * 0.04, -0.18 + k * 0.18, z0 + 0.12 + (k % 2) * 0.2), seg=6, rings=4)
	zc = z0 + 0.6
	# the gun: a rope drum on an axle with the harpoon above it
	dl = [0.36, 0.42, 0.46][lvl - 1]
	cyl(t, "wood_dark", 0.15, dl, (0, -dl / 2 + 0.02, zc - 0.06), n=16, rot=(-90, 0, 0))
	for k in range(int(dl / 0.035)):
		torus(t, "rope", 0.155, 0.017, (0, -dl / 2 + 0.04 + k * 0.035, zc - 0.06), rot=(90, 0, 0), seg=16, segr=5)
	for sy in (-1, 1):
		cyl(t, "brass", 0.17, 0.03, (0, sy * (dl / 2 + 0.02) - 0.015 + 0.02, zc - 0.06), n=16, rot=(-90, 0, 0), bevel=0.008)
	cyl(t, "iron", 0.025, 0.5, (-0.25, 0.02, zc - 0.06), rot=(0, 90, 0), n=8)
	# stock and barrel
	box(t, "teal", (0.2, 0.9, 0.12), (0, -0.05, zc + 0.12), bevel=0.03)
	for yy in (-0.42, -0.1, 0.22, 0.38):
		box(t, "brass", (0.23, 0.05, 0.15), (0, yy, zc + 0.12), bevel=0.012)
	L = [1.5, 1.6, 1.75][lvl - 1]
	cyl(t, "wood", 0.028, L, (0, L / 2 - 0.25, zc + 0.22), rot=(90, 0, 0), n=8)
	cone(t, "steel", 0.075, 0.24, (0, -L / 2 - 0.24, zc + 0.22), rot=(90, 0, 0), n=4, smooth=False, scale=(1, 0.35, 1))
	for sx in (-1, 1):
		poly_prism(t, "steel", [(0, 0), (0.09, 0.04), (0.09, 0.14), (0, 0.06)], 0.012, (sx * 0.02, L / 2 - 0.36, zc + 0.22), (90, 0, 90 if sx > 0 else -90))
	# bow arms
	bw = [0.5, 0.58, 0.66][lvl - 1]
	tube(t, "wood_dark", [(-bw, -0.28, zc + 0.16), (-bw * 0.5, -0.4, zc + 0.2), (0, -0.44, zc + 0.22), (bw * 0.5, -0.4, zc + 0.2), (bw, -0.28, zc + 0.16)], 0.03, n=6)
	tube(t, "rope", [(-bw, -0.28, zc + 0.16), (0, 0.05, zc + 0.22), (bw, -0.28, zc + 0.16)], 0.008, n=4)
	for sx in (-1, 1):
		sphere(t, "brass", 0.035, (sx * bw, -0.28, zc + 0.16), seg=8, rings=5)
	# lantern on a little arm
	tube(t, "brass", [(-0.22, 0.1, z0 + 0.3), (-0.42, 0.1, z0 + 0.4), (-0.48, 0.1, z0 + 0.36)], 0.012, n=5)
	lantern(t, (-0.48, 0.1, z0 + 0.06), 0.9)
	if lvl >= 2:
		tube(t, "brass", [(0.22, 0.1, z0 + 0.3), (0.42, 0.1, z0 + 0.4), (0.48, 0.1, z0 + 0.36)], 0.012, n=5)
		lantern(t, (0.48, 0.1, z0 + 0.06), 0.9)
		gear(t, (-0.27, 0.12, zc + 0.05), 0.2 if lvl == 2 else 0.32, 0.045, 14 if lvl == 2 else 20, rot=(0, 90, 0))
	if lvl >= 3:
		gear(t, (0.27, 0.12, zc + 0.05), 0.24, 0.04, 16, rot=(0, 90, 0))
		torus(t, "brass", 0.62, 0.025, (0, 0.05, zc - 0.05), rot=(90, 0, 90), seg=32, segr=6, arc=0.5)
		for sx in (-1, 1):
			banner(t, (sx * 0.34, -0.2, z0 + 0.46), 0.14, 0.34, rot=0)
	export("harpoon_%d" % lvl)


# ------------------------------------------------------------------ fog bell
def bell(lvl):
	reset(20 + lvl)
	part("base")
	W = [1.2, 1.3, 1.4][lvl - 1]
	fh = [0.3, 0.32, 0.38][lvl - 1]
	stone_base("base", W, 0.75, fh, "stone", (0, 0, 0), row=fh / 2, blen=0.3, taper=0.05)
	starfish("base", (W * 0.3, -0.4, 0.1), 0.08, 10)
	barnacles("base", (-W * 0.3, -0.36, 0.02), 4, 0.035, 0.06)
	z0 = fh + 0.02
	H = [1.25, 1.35, 1.45][lvl - 1]
	px = W * 0.38
	if lvl == 3:
		for sx in (-1, 1):
			stone_base("base", 0.36, 0.42, 0.36, "stone", (sx * px, 0, z0), row=0.18, blen=0.2)
			box("base", "window", (0.12, 0.02, 0.14), (sx * px, -0.22, z0 + 0.17), bevel=0.0)
			box("base", "stone_dark", (0.16, 0.03, 0.04), (sx * px, -0.225, z0 + 0.25), bevel=0.005)
		zp = z0 + 0.36
	else:
		zp = z0
	for sx in (-1, 1):
		x = sx * px
		mat = "teal" if lvl < 3 else "teal"
		box("base", mat, (0.13, 0.13, H - (zp - z0)), (x, 0, zp + (H - (zp - z0)) / 2), bevel=0.02)
		box("base", "wood_dark", (0.17, 0.17, 0.1), (x, 0, zp + 0.05), bevel=0.02)
		for k in range(3 if lvl > 1 else 2):
			box("base", "brass", (0.15, 0.15, 0.03), (x, 0, zp + 0.25 + k * 0.32), bevel=0.008)
		# braces
		tube("base", "wood_dark", [(x, 0, zp + 0.15), (x - sx * 0.22, 0, zp + 0.55)], 0.03, n=5) if lvl > 1 else None
		if lvl == 3:
			banner("base", (x + sx * 0.18, -0.02, z0 + H - 0.1), 0.16, 0.5, rot=0)
			sphere("base", "brass", 0.06, (x, 0, z0 + H + 0.18), seg=8, rings=6)
			cyl("base", "brass", 0.06, 0.1, (x, 0, z0 + H + 0.06), n=8)
	# beam
	bwid = W * 0.95 + (0.2 if lvl > 1 else 0.1)
	box("base", "wood", (bwid, 0.18, 0.16), (0, 0, z0 + H + 0.06), bevel=0.03)
	for sx in (-1, 1):
		box("base", "wood", (0.24, 0.22, 0.2), (sx * px, 0, z0 + H + 0.06), bevel=0.03)
		for k in range(2):
			rope("base", [(sx * px - 0.13, -0.12, z0 + H - 0.03 + k * 0.1), (sx * px + 0.13, -0.12, z0 + H + 0.12 - k * 0.1)], 0.02)
	for k in range(5):
		torus("base", "rope", 0.11, 0.022, (-0.12 + k * 0.06, 0, z0 + H + 0.06), rot=(0, 90, 0), seg=12, segr=5)
	if lvl >= 2:
		for sx in (-1, 1):
			box("base", "brass", (0.1, 0.24, 0.24), (sx * (bwid / 2 - 0.05), 0, z0 + H + 0.06), bevel=0.02)
	if lvl == 3:
		torus("base", "brass", 0.17, 0.03, (0, -0.1, z0 + H + 0.15), rot=(90, 0, 0), seg=24, segr=6)
		cyl("base", "teal", 0.15, 0.03, (0, -0.1, z0 + H + 0.15), rot=(90, 0, 0), n=20)
	# lantern on the left post, gear on the right at level 2
	tube("base", "brass", [(-px - 0.06, 0, z0 + H * 0.7), (-px - 0.26, 0, z0 + H * 0.75)], 0.014, n=5)
	lantern("base", (-px - 0.26, 0, z0 + H * 0.75 - 0.42), 1.0)
	if lvl == 2:
		gear("base", (px + 0.1, 0, z0 + H * 0.82), 0.14, 0.035, 12, rot=(0, 90, 0))
		rope("base", [(px + 0.1, 0.06, z0 + H * 0.8), (px + 0.12, 0.06, z0 + 0.2)], 0.012, twist=False)
	# the bell swings
	pz = z0 + H - 0.02
	part("bell", pivot=(0, 0, pz))
	bs = [1.0, 1.06, 1.12][lvl - 1]
	prof = [(0.0, 0.0), (0.12, 0.0), (0.18, -0.06), (0.2, -0.2), (0.22, -0.36), (0.3, -0.5), (0.34, -0.55), (0.33, -0.58),
		(0.29, -0.55), (0.2, -0.45), (0.17, -0.3), (0.15, -0.15), (0.1, -0.05), (0.0, -0.05)]
	lathe("bell", "brass_old", [(r_ * bs, pz - 0.06 + z * bs) for r_, z in prof], n=28)
	torus("bell", "verdigris", 0.205 * bs, 0.012, (0, 0, pz - 0.34 * bs), seg=28, segr=4)
	pts = []
	for i in range(13):
		a = math.radians(-60 + i * 10)
		pts.append((math.sin(a) * 0.235 * bs, -math.cos(a) * 0.235 * bs, pz - 0.4 * bs + math.sin(i * 1.2) * 0.04))
	tube("bell", "verdigris", pts, 0.018, n=4)
	torus("bell", "brass", 0.05, 0.015, (0, 0, pz - 0.02), rot=(90, 0, 0), seg=10, segr=4)
	tube("bell", "iron", [(0, 0, pz - 0.1), (0, 0, pz - 0.58 * bs)], 0.012, n=4)
	sphere("bell", "brass", 0.06, (0, 0, pz - 0.62 * bs), seg=10, rings=7)
	build_objects()
	a = new_action("ring")
	keys(a, "bell", cycle(8, lambda ph: (None, (math.sin(ph * 2 * math.pi) * 18 * (1 - ph), 0, 0), None), 24))
	export("bell_%d" % lvl)


# ------------------------------------------------------------------ beacon lamp
def lamp(lvl):
	reset(30 + lvl)
	part("base")
	w = [0.9, 0.95, 1.15][lvl - 1]
	h = [0.75, 0.8, 0.8][lvl - 1]
	stone_base("base", w, w, h, "stone", (0, 0, 0), row=0.2, blen=0.25, taper=0.2)
	# arched lit window
	box("base", "window", (0.18, 0.04, 0.2), (0, -w * 0.42 + 0.02, h * 0.42), bevel=0.0)
	torus("base", "stone_pale", 0.1, 0.03, (0, -w * 0.44, h * 0.5), rot=(90, 0, 0), seg=12, segr=4, arc=0.5)
	for k in range(2):
		box("base", "wood_dark", (0.015, 0.05, 0.2), (0, -w * 0.43, h * 0.42), bevel=0)
	if lvl == 3:
		for sx in (-1, 1):
			box("base", "window", (0.1, 0.04, 0.14), (sx * w * 0.3, -w * 0.43, h * 0.22), bevel=0)
		starfish("base", (w * 0.2, -w * 0.47, 0.1), 0.07, 0)
	barnacles("base", (w * 0.25, -w * 0.4, 0.02), 4, 0.03, 0.06)
	z = h
	# teal-and-brass collar
	cw = w * 0.72
	box("base", "teal", (cw, cw, 0.22), (0, 0, z + 0.11), bevel=0.02)
	for sx in (-1, 1):
		box("base", "brass", (0.04, cw + 0.02, 0.24), (sx * cw / 2, 0, z + 0.11), bevel=0.01)
		box("base", "brass", (cw + 0.02, 0.04, 0.24), (0, sx * cw / 2, z + 0.11), bevel=0.01)
	tube("base", "cream", [(-0.18, -cw / 2 - 0.012, z + 0.1), (-0.06, -cw / 2 - 0.012, z + 0.15), (0.06, -cw / 2 - 0.012, z + 0.07), (0.18, -cw / 2 - 0.012, z + 0.12)], 0.012, n=4)
	z += 0.22
	gw = cw + 0.24 + (0.1 if lvl == 3 else 0)
	box("base", "brass_old", (gw, gw, 0.07), (0, 0, z + 0.035), bevel=0.02)
	z += 0.07
	# rail
	for i in range(4):
		a, b = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i], [(1, -1), (1, 1), (-1, 1), (-1, -1)][i]
		pa = Vector((a[0] * gw / 2 * 0.95, a[1] * gw / 2 * 0.95, z + 0.2))
		pb = Vector((b[0] * gw / 2 * 0.95, b[1] * gw / 2 * 0.95, z + 0.2))
		tube("base", "brass", [pa, pb], 0.014, n=5)
		for k in range(5):
			q = pa.lerp(pb, k / 4)
			cyl("base", "brass", 0.012, 0.2, (q.x, q.y, z), n=5)
	if lvl >= 2:
		rope("base", sag((-gw / 2, -gw / 2 * 0.95, z + 0.17), (gw / 2, -gw / 2 * 0.95, z + 0.17), 0.08, 8), 0.018)
	if lvl == 3:
		for sx in (-1, 1):
			for sy in (-1, 1):
				cyl("base", "brass", 0.03, 0.42, (sx * gw / 2 * 0.95, sy * gw / 2 * 0.95, z), n=8)
				sphere("base", "brass", 0.05, (sx * gw / 2 * 0.95, sy * gw / 2 * 0.95, z + 0.46), seg=8, rings=6)
	# lantern room: glass with a brass frame and a big lens
	gr = [0.26, 0.28, 0.34][lvl - 1]
	gh = [0.42, 0.44, 0.5][lvl - 1]
	cyl("base", "glass", gr, gh, (0, 0, z), n=8, smooth=False)
	for k in range(8):
		a = k * math.pi / 4 + math.pi / 8
		box("base", "brass", (0.025, 0.025, gh), (math.cos(a) * gr * 0.98, math.sin(a) * gr * 0.98, z + gh / 2), (0, 0, math.degrees(a)), bevel=0)
	for k in range(3):
		torus("base", "brass_old", gr * 0.55 - k * 0.05, 0.008, (0, -gr * 0.93, z + gh * 0.5), rot=(90, 0, 0), seg=16, segr=4)
	cyl("base", "brass", gr + 0.04, 0.04, (0, 0, z - 0.01), n=8, smooth=False)
	z += gh
	cyl("base", "brass", gr + 0.06, 0.04, (0, 0, z), n=8, smooth=False)
	# red pagoda roof
	rr = gr + 0.18
	cone("base", "roof_red", rr, 0.32, (0, 0, z + 0.04), n=8, smooth=False, r2=0.06)
	for k in range(8):
		a = k * math.pi / 4 + math.pi / 8
		tube("base", "brass", [(math.cos(a) * rr, math.sin(a) * rr, z + 0.04), (math.cos(a) * 0.06, math.sin(a) * 0.06, z + 0.36)], 0.012, n=4)
	cyl("base", "brass", 0.04, 0.12, (0, 0, z + 0.36), n=8)
	sphere("base", "brass", 0.05, (0, 0, z + 0.5), seg=8, rings=6)
	# whale weathervane
	tube("base", "brass", [(0, 0, z + 0.5), (0, 0, z + 0.66)], 0.008, n=4)
	sphere("base", "brass", 0.05, (0, 0, z + 0.7), scale=(2.4, 0.8, 1.0), seg=10, rings=6)
	poly_prism("base", "brass", [(0, 0), (0.08, 0.05), (0.08, -0.05)], 0.01, (0.1, 0.005, z + 0.72), (90, 0, 0))
	export("lamp_%d" % lvl)


# ------------------------------------------------------------------ storm watchtower
def watch(lvl):
	reset(40 + lvl)
	part("base")
	w = 1.15
	stone_base("base", w, w, 0.22, "stone", (0, 0, 0), row=0.22, blen=0.3)
	H = [1.4, 1.55, 1.7, 1.8][lvl - 1]
	z = 0.22
	# timber frame, tapered, with teal panels and brass corner plates
	bw, tw = 0.82, 0.62
	for sx in (-1, 1):
		for sy in (-1, 1):
			tube("base", "wood_dark", [(sx * bw / 2, sy * bw / 2, z), (sx * tw / 2, sy * tw / 2, z + H)], 0.045, n=6)
			for k in range(3):
				f = 0.15 + k * 0.33
				q = Vector((sx * (bw + (tw - bw) * f) / 2, sy * (bw + (tw - bw) * f) / 2, z + H * f))
				box("base", "brass", (0.11, 0.11, 0.05), q, bevel=0.01)
	for i in range(4):
		a = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i]
		b = [(1, -1), (1, 1), (-1, 1), (-1, -1)][i]
		for f in (0.05, 0.5, 0.97):
			s = (bw + (tw - bw) * f) / 2
			tube("base", "wood", [(a[0] * s, a[1] * s, z + H * f), (b[0] * s, b[1] * s, z + H * f)], 0.03, n=5)
		s0, s1 = bw / 2, tw / 2
		tube("base", "wood", [(a[0] * s0, a[1] * s0, z + 0.05 * H), (b[0] * (s0 + s1) / 2, b[1] * (s0 + s1) / 2, z + 0.5 * H)], 0.022, n=4)
		nrm = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
		mid = nrm * ((bw + tw) / 4 - 0.03)
		ang = math.degrees(math.atan2(nrm.y, nrm.x)) + 90
		box("base", "teal", ((bw + tw) / 2 * 0.62, 0.03, H * 0.42), (mid.x, mid.y, z + H * 0.3), (0, 0, ang), bevel=0.01)
		if i == 0:
			banner("base", (mid.x, mid.y - 0.03, z + H * 0.5), 0.22, 0.32)
	# ladder at the front
	for sx in (-1, 1):
		tube("base", "wood_pale", [(sx * 0.12, -bw / 2 - 0.2, 0.22), (sx * 0.12, -bw / 2 - 0.02, z + H * 0.5)], 0.018, n=4)
	for k in range(6):
		f = (k + 0.5) / 6
		y = -bw / 2 - 0.2 + 0.18 * f
		tube("base", "wood_pale", [(-0.12, y, 0.22 + (z + H * 0.5 - 0.22) * f), (0.12, y, 0.22 + (z + H * 0.5 - 0.22) * f)], 0.012, n=4)
	z += H
	# platform with brass rail
	pw = 1.0 + 0.06 * lvl
	box("base", "wood", (pw, pw, 0.08), (0, 0, z + 0.04), bevel=0.02)
	for k in range(int(pw / 0.12)):
		box("base", "wood_dark", (0.012, pw, 0.082), (-pw / 2 + 0.12 * (k + 0.5), 0, z + 0.04), bevel=0)
	z += 0.08
	for i in range(4):
		a = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i]
		b = [(1, -1), (1, 1), (-1, 1), (-1, -1)][i]
		pa = Vector((a[0] * pw / 2 * 0.95, a[1] * pw / 2 * 0.95, z + 0.18))
		pb = Vector((b[0] * pw / 2 * 0.95, b[1] * pw / 2 * 0.95, z + 0.18))
		tube("base", "brass", [pa, pb], 0.012, n=4)
		for k in range(4):
			q = pa.lerp(pb, k / 4)
			cyl("base", "brass", 0.012, 0.18, (q.x, q.y, z), n=4)
	if lvl >= 2:
		for sx in (-1, 1):
			for sy in (-1, 1):
				lantern("base", (sx * pw / 2 * 0.95, sy * pw / 2 * 0.95, z + 0.18), 0.8)
	# little lantern hut on top
	cyl("base", "wood_dark", 0.24, 0.28, (0, 0.1, z), n=8, smooth=False)
	cyl("base", "glass", 0.2, 0.26, (0, 0.1, z + 0.28), n=8, smooth=False)
	for k in range(8):
		a = k * math.pi / 4 + math.pi / 8
		box("base", "brass", (0.02, 0.02, 0.26), (math.cos(a) * 0.2, 0.1 + math.sin(a) * 0.2, z + 0.41), (0, 0, math.degrees(a)), bevel=0)
	cone("base", "bronze", 0.29, 0.24, (0, 0.1, z + 0.54), n=8, smooth=False, r2=0.03)
	sphere("base", "brass", 0.05, (0, 0.1, z + 0.82), seg=8, rings=6)
	flag("base", (-pw / 2 + 0.06, pw / 2 - 0.06, z), 0.9, 0.42, 0)
	tube("base", "brass", [(pw / 2, 0.1, z + 0.1), (pw / 2 + 0.2, 0.1, z + 0.12)], 0.012, n=4)
	# bell on the side, as in the art
	lathe("base", "brass_old", [(0.0, z - 0.02), (0.05, z - 0.02), (0.07, z - 0.12), (0.1, z - 0.22), (0.0, z - 0.22)], (pw / 2 + 0.2, 0.1, 0), n=12)
	if lvl == 4:
		for k in range(3):
			torus("base", "brass", 0.42, 0.016, (0, 0.1, z + 0.48), rot=(90, 0, k * 60), seg=28, segr=4)
	# the cannons turn
	part("turret", pivot=(0, -0.1, z + 0.12))
	nc = [1, 2, 3, 4][lvl - 1]
	slots = [(0.32, 0), (-0.32, 0), (0.3, 0.2), (-0.3, 0.2)][:nc]
	for sx, dz in slots:
		x = sx
		box("turret", "wood_dark", (0.16, 0.24, 0.1), (x, -0.1, z + 0.12 + dz), bevel=0.02)
		for k in range(2 if lvl >= 3 else 1):
			off = (k - 0.5) * 0.07 if lvl >= 3 else 0
			cyl("turret", "brass", 0.05, 0.42, (x + off, 0.02, z + 0.2 + dz), r2=0.042, rot=(90, 0, 0), n=10, bevel=0.0)
			torus("turret", "brass_old", 0.05, 0.012, (x + off, -0.38, z + 0.2 + dz), rot=(90, 0, 0), seg=10, segr=4)
			cyl("turret", "black", 0.03, 0.02, (x + off, -0.39, z + 0.2 + dz), rot=(90, 0, 0), n=8)
	export("watch_%d" % lvl)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for w in which:
		if w in ("harpoon", "all"):
			for l in (1, 2, 3):
				harpoon(l)
		if w in ("bell", "all"):
			for l in (1, 2, 3):
				bell(l)
		if w in ("lamp", "all"):
			for l in (1, 2, 3):
				lamp(l)
		if w in ("watch", "all"):
			for l in (1, 2, 3, 4):
				watch(l)
