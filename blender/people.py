import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from mathutils import noise
from critter import V, bez, rot_to

# The Keeper and his brother, from the character sheets (the girl and the seal are in heroes.py), and what everybody wears. Front = -Y, feet on the ground.
# Legs and arms bend: leg_L > shin_L, arm_L > fore_L (and the same on the right).


def cloth(p, mat, prof, a0, a1, folds=8, deep=0.03, sx=1.0, sy=1.0, c=(0, 0, 0), nu=36, trim=None, trim_r=0.012, back=None, ragged=0.0, front_trim=True, phase=0.0):
	"""hanging cloth: rings (radius, height) swept from angle a0 to a1 (degrees, -90 = front), folds growing towards the hem, dark in their hollows and worn pale on their backs. Gives back its rings"""
	import skin
	c = V(c)
	nv = len(prof) - 1
	hem = [rnd(-ragged, ragged) for _ in range(nu + 1)]
	def at(u, t, inn=0.0):
		x = max(0.0, min(0.99999, t)) * nv
		k, f = int(x), x - int(x)
		a_, b_, c_, d_ = prof[max(k - 1, 0)], prof[k], prof[k + 1], prof[min(k + 2, nv)]
		r_, z = [0.5 * (2 * b_[i] + (c_[i] - a_[i]) * f + (2 * a_[i] - 5 * b_[i] + 4 * c_[i] - d_[i]) * f * f + (3 * b_[i] - a_[i] - 3 * c_[i] + d_[i]) * f ** 3) for i in (0, 1)]
		a = math.radians(a0 + (a1 - a0) * u)
		w = math.sin(u * folds * 2 * math.pi + phase)
		s_ = (w + 0.30 * math.sin(u * folds * 3.37 * math.pi + 1.9 + phase) * (1 - abs(w) * 0.5)) * deep * t ** 1.3
		q = r_ + s_ + (0.006 * noise.noise(V(math.cos(a) * 5, math.sin(a) * 5, t * 9)) if t < 1 else 0.0) - inn
		j = u * nu
		ragg = hem[int(j)] + (hem[min(nu, int(j) + 1)] - hem[int(j)]) * (j - int(j))
		return c + V(math.cos(a) * q * sx, math.sin(a) * q * sy, z + ragg * max(0.0, t * nv - nv + 1) + s_ * 0.35 + inn * 0.2), w * t ** 0.8
	NU, NV = max(nu, int(folds * 7 * abs(a1 - a0) / 360)), nv * 3
	hard = mat.startswith(("marble", "stone", "bone"))
	base = kit.PAL[mat][0]
	low, high = tuple(x * (0.80 if hard else 0.58) for x in base), tuple(min(1.0, x * (1.10 if hard else 1.32) + (0.0 if hard else 0.012)) for x in base)
	with aside(0 if not trim else (3 if front_trim and abs(a1 - a0) < 355 else 1)):
		mid = lambda q: V((q.x - c.x) / sx, (q.y - c.y) / sy, 0)
		rows, cs = [], []
		for j in range(NV + 1):
			row, dy = [], []
			for i in range(NU + 1):
				q, w = at(i / NU, j / NV)
				k = 0.45 * skin.fbm(q, 8.0, folds)
				d = skin.mix(skin.mix(base, low, max(0.0, -w) * 0.75 + k), high, max(0.0, w) * 0.50 + max(0.0, -k) * 0.8 + (0.35 if j == NV and not hard else 0.0))
				row.append(q)
				dy.append(d)
			rows.append(row)
			cs.append(dy)
		skin.lay(p, mat, rows, cs, out=mid)
		inside = tuple(x * 0.75 for x in kit.PAL[back or mat][0])
		skin.lay(p, back or mat, [[at(i / (NU // 2), j / (NV // 2), 0.018)[0] for i in range(NU // 2 + 1)] for j in range(NV // 2 + 1)], [[inside] * (NU // 2 + 1) for _ in range(NV // 2 + 1)], out=lambda q: -mid(q))
		if trim:
			tube(p, trim, [at(i / NU, 1.0, 0.004)[0] for i in range(NU + 1)], trim_r, n=7, tint=1.0)
			tube(p, trim, [at(i / NU, 1.0 - 0.13 / nv, -0.003)[0] for i in range(NU + 1)], trim_r * 0.24, n=4, tint=0.85)
			if front_trim and abs(a1 - a0) < 355:
				for u in (0, 1):
					tube(p, trim, [at(u, j / NV, 0.004)[0] for j in range(NV + 1)], trim_r, n=7, tint=1.0)
	return [[at(i / nu, j / nv)[0] for i in range(nu + 1)] for j in range(nv + 1)]


def lock(p, mat, pts, r, n=5, tint=None):
	"""one thick lock of hair, fat near the root and curling to a point, ridged and streaked along its length"""
	with aside(1 if tint is None else 0):
		import heroes
		k = rnd(0.82, 1.18) if tint is None else tint
		c = kit.PAL[mat][0]
		heroes.locks(p, pts, r * 1.04, (tuple(x * k * 0.62 for x in c), tuple(min(1.0, x * k * 1.22) for x in c)), 8, 10, 0.72)


def curl(p, mat, a, d, L, r, turns=0.9, wide=0.05, n=5, seed=0.0):
	"""a springy lock that winds as it goes"""
	a, d = V(a), V(d).normalized()
	t = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
	b = d.cross(t)
	pts = []
	for i in range(9):
		u = i / 8
		w = wide * u ** 0.7
		m = seed + u * turns * 2 * math.pi
		pts.append(a + d * L * u * (1 - 0.18 * u) + (t * math.cos(m) + b * math.sin(m)) * w - (t * math.cos(seed) + b * math.sin(seed)) * w * 0.0 - V(0, 0, 0.35 * L * u * u))
	lock(p, mat, pts, r, n)


def boots(p, x, s=1.0, z=0.0, mat="boot"):
	"""a big laced boot with a stitched sole"""
	with aside(6):
		import heroes
		heroes.boot(p, x, s, 0, z, kit.PAL[mat][0], False)


def fist(p, c, s=1.0, mat="leather", fingers=None, side=1):
	"""a closed hand: a palm, four fingers bent over at the knuckles, a thumb across them"""
	with aside(6):
		c, fm = V(c), fingers or mat
		sphere(p, mat, 1.0, c, scale=(0.055 * s, 0.062 * s, 0.070 * s), seg=16, rings=11, tint=1.0)
		for k in range(4):
			y, L = (-0.039 + k * 0.026) * s, (0.94, 1.0, 0.98, 0.88)[k]
			pts = bez(c + V(side * 0.030 * s, y, -0.030 * s), c + V(side * 0.036 * s, y, -0.104 * s * L), c + V(-side * 0.026 * s, y, -0.078 * s * L), 4) + [c + V(-side * 0.036 * s, y, -0.046 * s)]
			tube(p, fm, pts, [0.0150 * s, 0.0172 * s, 0.0170 * s, 0.0165 * s, 0.0158 * s, 0.0110 * s], n=8, tint=0.95 + 0.04 * (k % 2))
			sphere(p, fm, 0.0112 * s, pts[-1], seg=8, rings=5, tint=0.97)
		th = bez(c + V(-side * 0.016 * s, -0.048 * s, 0.014 * s), c + V(-side * 0.046 * s, -0.078 * s, -0.016 * s), c + V(-side * 0.036 * s, -0.052 * s, -0.062 * s), 4)
		tube(p, fm, th, [0.0190 * s, 0.0205 * s, 0.0190 * s, 0.0170 * s, 0.0120 * s], n=8, tint=1.0)
		sphere(p, fm, 0.0122 * s, th[-1], seg=8, rings=5, tint=1.0)


def goggles(p, c, look, gap, s=1.0):
	"""brass goggles pushed up on a head, looking along look"""
	c, d = V(c), V(look).normalized()
	rt = rot_to(d)
	for sx in (-1, 1):
		q = c + V(sx * gap, 0, 0)
		lathe(p, "brass", [(0.060 * s, -0.030 * s), (0.078 * s, -0.020 * s), (0.078 * s, 0.020 * s), (0.066 * s, 0.030 * s), (0.055 * s, 0.018 * s)], q, n=16, rot=rt, smooth=False)
		sphere(p, "lens", 1.0, q + d * 0.008 * s, scale=(0.056 * s, 0.056 * s, 0.022 * s), rot=rt, seg=14, rings=7)
		sphere(p, "white", 0.012 * s, q + d * 0.030 * s + V(-0.018 * s, 0, 0.014 * s), seg=6, rings=4)
	tube(p, "brass_old", [c + V(-gap * 0.45, 0, 0) + d * 0.01, c + V(gap * 0.45, 0, 0) + d * 0.01], 0.016 * s, n=6)


def lantern_big(p, top, s=1.0):
	"""the hand lantern: round caged glass under a brass cap; top = where the hand holds it"""
	t = V(top)
	torus(p, "brass", 0.060 * s, 0.010 * s, t - V(0, 0, 0.055 * s), rot=(90, 0, 90), seg=16, segr=5)
	c = t - V(0, 0, 0.36 * s)
	lathe(p, "brass_old", [(0.0, 0.0), (0.085 * s, 0.0), (0.095 * s, 0.02 * s), (0.080 * s, 0.045 * s), (0.0, 0.045 * s)], c, n=14, smooth=False)
	lathe(p, "glass", [(0.060 * s, 0.045 * s), (0.095 * s, 0.085 * s), (0.100 * s, 0.13 * s), (0.085 * s, 0.185 * s), (0.055 * s, 0.205 * s)], c, n=16)
	for k in range(6):
		a = k * math.pi / 3
		tube(p, "brass", [c + V(math.cos(a) * r_ * s, math.sin(a) * r_ * s, z * s) for r_, z in ((0.075, 0.035), (0.104, 0.085), (0.109, 0.13), (0.093, 0.185), (0.06, 0.215))], 0.0085 * s, n=4)
	torus(p, "brass", 0.107 * s, 0.009 * s, c + V(0, 0, 0.12 * s), seg=18, segr=4)
	lathe(p, "brass", [(0.080 * s, 0.200 * s), (0.085 * s, 0.215 * s), (0.055 * s, 0.245 * s), (0.030 * s, 0.255 * s), (0.030 * s, 0.280 * s), (0.0, 0.285 * s)], c, n=14, smooth=False)
	return c + V(0, 0, 0.12 * s)


def pouch(p, c, w, h, d, rot=0.0, mat="leather"):
	"""a leather bag with a flap and a buckle"""
	with aside(2):
		import heroes
		a = math.radians(rot)
		heroes.satchel(p, c, (math.sin(a), -math.cos(a), 0.0), w, h, d, kit.PAL[mat][0])


def buckle(p, c, w, h, n=(0, -1, 0)):
	with aside(5):
		import heroes
		heroes.frame(p, c, n, (0, 0, 1), w, h, 0.0105)


def walk_spec(step=26, knee=34, swing=22, elbow=18, bob=0.035, sway=4.0, extra_walk=None, extra_idle=None):
	"""walk with knees and elbows, and an idle that breathes and looks about"""
	w = {}
	for nm, o in (("L", 0.0), ("R", 0.5)):
		w["leg_" + nm] = lambda ph, o=o: (None, (S(ph, step, o) + 3, 0, 0), None)
		w["shin_" + nm] = lambda ph, o=o: (None, (max(0.0, C(ph, knee, o)) * -1.0 - 3, 0, 0), None)
		w["arm_" + nm] = lambda ph, o=o: (None, (-S(ph, swing, o), 0, 0), None)
		w["fore_" + nm] = lambda ph, o=o: (None, (elbow + S(ph, elbow * 0.6, o + 0.5), 0, 0), None)
	w["body"] = lambda ph: ((0, 0, abs(S(ph, bob, 0.25)) - bob * 0.3), (-3, S(ph, 2.0), S(ph, sway)), None)
	w["head"] = lambda ph: (None, (3 + S(ph * 2, 2.0), 0, -S(ph, sway)), None)
	i = {"body": lambda ph: ((0, 0, S(ph, 0.006)), None, (1 + S(ph, 0.006), 1 + S(ph, 0.010), 1 + S(ph, 0.008))),
		"head": lambda ph: (None, (S(ph, 2.0, 0.1), 0, S(ph, 9, 0.2) + S(ph * 2, 4)), None),
		"arm_L": lambda ph: (None, (0, S(ph, 2.0), 0), None), "arm_R": lambda ph: (None, (0, -S(ph, 2.0), 0), None),
		"fore_L": lambda ph: (None, (8, 0, 0), None), "fore_R": lambda ph: (None, (8, 0, 0), None)}
	w.update(extra_walk or {})
	i.update(extra_idle or {})
	return w, i


def limbs(spec):
	"""poses above are written with + for a limb swinging forward or a knee folding back; Blender turns the other way round X"""
	out = {}
	for name, (fr, parts) in spec.items():
		q = {}
		for pn, fn in parts.items():
			if pn[:4] in ("arm_", "fore", "leg_", "shin"):
				def g(ph, fn=fn):
					lo, ro, sc = fn(ph)
					return (lo, (-ro[0], ro[1], ro[2]) if ro else None, sc)
				q[pn] = g
			else:
				q[pn] = fn
		out[name] = (fr, q)
	return out
