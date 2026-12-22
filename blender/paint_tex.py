#!/usr/bin/env python3
# Paints the seamless surface textures in design/tex (l_*.png; tools/art.gd then makes the ones the game uses), stroke by stroke, from nothing but numbers.
#   python3 blender/paint_tex.py               paint them all, then the overview picture
#   python3 blender/paint_tex.py rock moss     only these
#   python3 blender/paint_tex.py preview       only the overview picture, from the files that are there
#
# How it works: like a painter. A dark under-layer, then hundreds to thousands of shaped strokes from dark to
# light, each a little different in colour, with the light coming from the top left. Everything is painted at
# double size on a canvas that wraps round at the edges, then scaled down.
# Alpha holds height. It never goes below LOW, because the game's import step repaints the colour of
# pixels that are nearly see-through, and that would wipe out the dark cracks.
import math
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import fft as sfft
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "design", "tex")
LOW = 24 / 255.0
TAU = math.tau
LIGHT = np.array([-0.64, -0.77])      # towards the light on the canvas: left and up (y runs down)


# ---------- small maths ----------
def smooth(a, b, x):
	t = np.clip((x - a) / (b - a), 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
	return a + (b - a) * t


def col(*c):
	return np.array(c, dtype=np.float32)


def lum(a):
	return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


_freq = {}


def blur(a, s, sy=None):
	# a soft blur that wraps round the edges (s and sy in pixels, across and down)
	sy = s if sy is None else sy
	h, w = a.shape[:2]
	k = (h, w)
	if k not in _freq:
		_freq[k] = (np.fft.fftfreq(h)[:, None].astype(np.float32), np.fft.rfftfreq(w)[None, :].astype(np.float32))
	fy, fx = _freq[k]
	g = np.exp(-2.0 * math.pi ** 2 * ((fx * s) ** 2 + (fy * sy) ** 2))
	if a.ndim == 3:
		return np.dstack([sfft.irfft2(sfft.rfft2(a[..., i]) * g, s=(h, w)) for i in range(a.shape[2])]).astype(np.float32)
	return sfft.irfft2(sfft.rfft2(a) * g, s=(h, w)).astype(np.float32)


def cloud(n, size, rg):
	# a smooth seamless field, about -1..1, with soft patches `size` pixels across
	a = blur(rg.standard_normal((n, n)).astype(np.float32), size * 0.42)
	return a / (a.std() * 2.2)


def rank(a):
	# spread the values evenly over 0..1
	o = np.empty(a.size, dtype=np.float32)
	o[np.argsort(a, axis=None, kind="stable")] = (np.arange(a.size, dtype=np.float32) + 0.5) / a.size
	return o.reshape(a.shape)


def spread(count, rg, rounds=14):
	# points spread evenly over the unit tile, never in a grid: every point pushes its neighbours away
	p = rg.random((count, 2))
	d = 0.95 / math.sqrt(count)
	k = min(7, count)
	if k < 2:
		return p
	for i in range(rounds):
		t = cKDTree(p, boxsize=1.0)
		dist, idx = t.query(p, k=k)
		dv = p[:, None, :] - p[idx[:, 1:]]
		dv -= np.round(dv)
		dd = np.maximum(dist[:, 1:], 1e-6)[..., None]
		push = np.clip(d - dd, 0.0, None) * dv / dd
		p = (p + push.sum(1) * 0.45) % 1.0
	return p


# ---------- bristles ----------
# long streaks that brush stamps read from, so that every stroke shows the hairs of the brush
_br = None


def bristle(u, v, rg, fine=1.0):
	# u, v in pixels along and across the stroke
	global _br
	if _br is None:
		r = np.random.default_rng(77)
		a = blur(r.standard_normal((512, 512)).astype(np.float32), 46.0, 0.9)
		b = blur(r.standard_normal((512, 512)).astype(np.float32), 90.0, 3.2)
		_br = np.clip(a / a.std() * 0.32 + b / b.std() * 0.34, -1.0, 1.0)
	ou, ov = rg.integers(0, 512, 2)
	return _br[(v * fine + ov).astype(np.int32) & 511, (u + ou).astype(np.int32) & 511]


# ---------- stamps ----------
# A stamp is one brush mark on its own little patch: a = how much paint, s = light (+) and dark (-) inside the
# mark, t = 0 at its root to 1 at its tip, h = how far it stands up (0..1).
class Stamp:
	__slots__ = ("a", "s", "t", "h", "r")

	def __init__(self, a, s, t, h, r):
		self.a, self.s, self.t, self.h, self.r = a.astype(np.float32), s.astype(np.float32), t.astype(np.float32), h.astype(np.float32), r


def _grid(L, W, th, pad=3):
	r = int(math.ceil(math.hypot(L, W) * 0.5)) + pad
	y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
	c, s = math.cos(th), math.sin(th)
	return r, x, y, x * c + y * s, -x * s + y * c


def _lit(th):
	# how much the side of a stroke with +v faces the light
	return -math.sin(th) * LIGHT[0] + math.cos(th) * LIGHT[1]


def _wobble(u, rg, amp, wave):
	# a hand-drawn edge: three slow waves of random phase
	o = 0.0
	for k in range(3):
		o = o + np.sin(u * TAU / (wave * rg.uniform(0.5, 1.6)) + rg.uniform(0, TAU)) * amp / 2.0
	return o


def _notch(u, rg, amp, wave):
	# a broken edge: straight runs between random corners, now and then a chip knocked out
	k = 64
	y = rg.uniform(-1.0, 1.0, k) * amp
	y -= (rg.random(k) < 0.22) * amp * rg.uniform(0.8, 2.2, k)
	g = u / wave + rg.uniform(0, k)
	i = np.floor(g).astype(np.int32)
	f = g - i
	return y[i % k] * (1.0 - f) + y[(i + 1) % k] * f


def dab(L, W, th, rg, bend=0.0, dry=0.5, blunt=3.0):
	# a loaded brush pressed down and pulled: round ends, bristle streaks, paint running out at the tail
	r, x, y, u, v = _grid(L * 1.1, W * (1.2 + abs(bend)), th)
	un = u / (L * 0.5)
	v = v - bend * W * (un * un - 0.35)
	half = W * 0.5 * np.clip(1.0 - np.abs(un) ** blunt, 0.0, 1.0) ** 0.6
	half = half + _wobble(u, rg, W * 0.06, L * 0.7) * (half > 0.5)
	d = half - np.abs(v)
	br = bristle(u, v, rg)
	a = np.clip(d / 1.4 + 0.3, 0.0, 1.0) * (np.abs(un) < 1.0)
	if dry > 0.0:
		run = smooth(1.0 - 1.3 * dry, 1.0, un)
		a = a * smooth(run * 1.25 - 0.25, run * 1.25 + 0.05, br * 0.5 + 0.5)
	vn = v / (W * 0.5)
	s = br * 0.65 + vn * _lit(th) * 0.5
	return Stamp(a, s, np.clip(un * 0.5 + 0.5, 0, 1), np.clip(1.0 - vn * vn, 0, 1), r)


def leaf(L, W, th, rg, bend=0.0, rib=0.25, sharp=1.0):
	# one small leaf: round at the root, pointed at the tip, one half in the light
	r, x, y, u, v = _grid(L, W * (1.3 + abs(bend) * 1.5), th)
	t = np.clip(u / L + 0.5, 0.0, 1.0)
	v = v - bend * W * ((t - 0.3) ** 2 - 0.1) * 2.0
	half = W * 0.5 * np.clip(np.sin(math.pi * np.clip(t, 0, 1) ** (0.62 if sharp >= 1.0 else 0.85)), 0, 1) ** (0.75 * sharp)
	inside = (u > -L * 0.5) & (u < L * 0.5)
	d = np.where(inside, half - np.abs(v), -2.0)
	a = np.clip(d / 1.3 + 0.35, 0.0, 1.0)
	vn = v / np.maximum(half, 1.0)
	side = np.where(vn * _lit(th) > 0, 1.0, -1.0)
	s = side * 0.45 * smooth(0.0, 0.35, np.abs(vn)) + bristle(u, v, rg, 0.8) * 0.35 - rib * np.exp(-(v / (0.10 * W + 0.6)) ** 2)
	return Stamp(a, s, t, np.clip(1.0 - vn * vn * 0.7, 0, 1), r)


def blade(L, W, th, rg, bend=0.0):
	# a blade of grass: wide at the root, bent, running out to a point
	r, x, y, u, v = _grid(L * 1.05, W + abs(bend) * L * 1.1, th)
	t = np.clip(u / L + 0.5, 0.0, 1.0)
	v = v - bend * L * (t * t - 0.33)
	half = W * 0.5 * np.clip(1.0 - t ** 1.7, 0.0, 1.0) * (0.75 + 0.25 * smooth(0.0, 0.2, t))
	d = np.where((u > -L * 0.5) & (u < L * 0.5), half - np.abs(v), -2.0)
	a = np.clip(d / 1.2 + 0.4, 0.0, 1.0)
	vn = v / np.maximum(half, 1.0)
	s = np.clip(vn * _lit(th) * 1.6, -1, 1) * 0.55 + bristle(u, v, rg, 0.8) * 0.3
	return Stamp(a, s, t, np.clip(1.0 - vn * vn * 0.6, 0, 1), r)


def _poly(L, W, th, rg, sides):
	# random flat-sided shape: outward normals and distances of its sides, in canvas directions
	c, s = math.cos(th), math.sin(th)
	an = np.sort((np.arange(sides) + rg.uniform(-0.32, 0.32, sides)) * TAU / sides + rg.uniform(0, TAU / sides))
	pts = np.stack([np.cos(an) * L * 0.5, np.sin(an) * W * 0.5], 1) * rg.uniform(0.82, 1.12, (sides, 1))
	pts = np.stack([pts[:, 0] * c - pts[:, 1] * s, pts[:, 0] * s + pts[:, 1] * c], 1)
	nx = np.roll(pts, -1, 0) - pts
	ln = np.maximum(np.hypot(nx[:, 0], nx[:, 1]), 1e-4)
	nrm = np.stack([nx[:, 1], -nx[:, 0]], 1) / ln[:, None]
	return pts, nrm, (nrm * pts).sum(1)


def knife(L, W, th, rg, sides=5, chip=0.05, bevel=3.0, soft=0.0, lost=0.0, fade=20.0):
	# paint laid down with a palette knife: a flat, sharp-cornered plane with chipped sides.
	# bevel = width of the light and dark lines along its sides; soft = one end fades out dry.
	# lost = how many of its sides (0..1) melt into what is there, over `fade` pixels, as a painter loses an edge
	r, x, y, u, v = _grid(L * 1.2, W * 1.2, th, 4)
	pts, nrm, ds = _poly(L, W, th, rg, sides)
	br = bristle(u, v, rg)
	d = np.full(x.shape, 1e9, dtype=np.float32)
	lit = np.zeros_like(d)
	a = np.ones_like(d)
	gone = rg.random(sides) < lost
	if lost > 0.0 and gone.all():
		gone[int(np.argmax(nrm @ LIGHT))] = False
	for i in range(sides):
		al = -nrm[i, 1] * x + nrm[i, 0] * y
		e = ds[i] - (nrm[i, 0] * x + nrm[i, 1] * y)
		if gone[i]:
			a = np.minimum(a, smooth(0.0, fade * rg.uniform(0.6, 1.4), e + (br - 0.4) * fade * 0.45))
			continue
		e = e + _notch(al, rg, W * chip, W * 0.42) + _notch(al, rg, W * chip * 0.4, W * 0.15)
		m = e < d
		lit = np.where(m, float(nrm[i] @ LIGHT), lit)
		d = np.where(m, e, d)
	a = np.minimum(a, np.clip(d / 1.2 + 0.3, 0.0, 1.0))
	un = u / (L * 0.5)
	if soft > 0.0:
		run = smooth(1.0 - 1.7 * soft, 0.95, un * (1 if rg.random() < 0.5 else -1))
		a = a * smooth(run * 1.3 - 0.3, run * 1.3 + 0.12, br * 0.5 + 0.5)
	edge = np.clip(1.0 - d / max(bevel, 0.5), 0.0, 1.0) * lit
	return Stamp(a, br * 0.5, edge, np.clip(d / max(bevel, 1.0), 0, 1), r)


def pebble(L, W, th, rg, sides=7, flat=0.45):
	# a stone seen from above: light on the upper left shoulder, dark on the lower right
	r, x, y, u, v = _grid(L * 1.25, W * 1.25, th, 4)
	pts, nrm, ds = _poly(L, W, th, rg, sides)
	k = 9.0 / W
	acc = np.zeros_like(x)
	for i in range(sides):
		acc += np.exp(-k * np.clip(ds[i] - (nrm[i, 0] * x + nrm[i, 1] * y), -60.0, 1e3))
	d = -np.log(np.maximum(acc, 1e-9)) / k
	a = np.clip(d / 1.3 + 0.3, 0.0, 1.0)
	h = np.clip(d / (W * flat), 0.0, 1.0)
	h = np.sqrt(np.clip(1.0 - (1.0 - h) ** 2, 0, 1))
	gy, gx = np.gradient(h * W * 0.5)
	s = -(gx * LIGHT[0] + gy * LIGHT[1])
	s = np.clip(s * 0.9, -1.0, 1.0) + bristle(u, v, rg) * 0.22
	return Stamp(a, s, np.clip(u / L + 0.5, 0, 1), h, r)


def walk(x, y, th, length, step, rg, stray=0.35, jog=0.15):
	# a crack's path: short straight runs with sudden kinks, always coming back to its own direction
	p = [(x, y)]
	run, off = 0.0, 0.0
	while run < length:
		off = off * 0.35 + rg.normal(0.0, stray)
		q = step * rg.uniform(0.4, 1.6)
		if rg.random() < jog:
			off += rg.choice([-1.0, 1.0]) * rg.uniform(0.6, 1.1)
			q *= 0.45
		x += math.cos(th + off) * q
		y += math.sin(th + off) * q
		run += q
		p.append((x, y))
	return np.array(p)


def ribbon(pts, half, pad):
	# a line of changing width along pts. Gives its corner on the canvas, d = distance inside the line (minus
	# outside), side = + towards the lower right, t = 0..1 along it
	lo = np.floor(pts.min(0) - pad).astype(int)
	hi = np.ceil(pts.max(0) + pad).astype(int)
	w, h = hi - lo + 1
	d = np.full((h, w), -1e6, dtype=np.float32)
	side = np.zeros((h, w), dtype=np.float32)
	tt = np.zeros((h, w), dtype=np.float32)
	n = len(pts) - 1
	for i in range(n):
		p, q = pts[i], pts[i + 1]
		x0, y0 = np.maximum(np.floor(np.minimum(p, q) - pad).astype(int) - lo, 0)
		x1, y1 = np.ceil(np.maximum(p, q) + pad).astype(int) - lo + 1
		yy, xx = np.mgrid[y0:min(y1, h), x0:min(x1, w)].astype(np.float32)
		xx += lo[0] - p[0]
		yy += lo[1] - p[1]
		e = q - p
		ln = max(float(np.hypot(*e)), 1e-3)
		k = np.clip((xx * e[0] + yy * e[1]) / (ln * ln), 0.0, 1.0)
		dx, dy = xx - e[0] * k, yy - e[1] * k
		v = half[i] + (half[i + 1] - half[i]) * k - np.hypot(dx, dy)
		w0 = (slice(y0, y0 + yy.shape[0]), slice(x0, x0 + yy.shape[1]))
		m = v > d[w0]
		d[w0] = np.where(m, v, d[w0])
		side[w0] = np.where(m, -(dx * LIGHT[0] + dy * LIGHT[1]), side[w0])
		tt[w0] = np.where(m, (i + k) / n, tt[w0])
	return lo, d, side, tt


# ---------- the canvas ----------
class Canvas:
	def __init__(self, n, metres, base=(0.5, 0.5, 0.5), scale=2):
		self.out = n
		self.n = n * scale
		self.ppm = self.n / metres       # pixels per metre while painting
		self.rgb = np.empty((self.n, self.n, 3), dtype=np.float32)
		self.rgb[:] = col(*base)
		self.h = np.zeros((self.n, self.n), dtype=np.float32)

	def window(self, x0, y0, shape):
		n = self.n
		x0, y0 = int(x0) % n, int(y0) % n
		h, w = shape
		if x0 + w <= n and y0 + h <= n:
			return (slice(y0, y0 + h), slice(x0, x0 + w)), True
		return np.ix_(np.arange(y0, y0 + h) % n, np.arange(x0, x0 + w) % n), False

	def lay(self, a, x0, y0, rgb=None, h=None):
		# paint (one colour or a patch of them) and height go on through the mask a, its corner at x0, y0
		w, view = self.window(x0, y0, a.shape)
		if rgb is not None:
			p = self.rgb[w]
			p += (rgb - p) * a[..., None]
			if not view:
				self.rgb[w] = p
		if h is not None:
			p = self.h[w]
			p += (h - p) * a
			if not view:
				self.h[w] = p

	def put(self, st, x, y, rgb=None, h=None, op=1.0):
		# press a stamp on the canvas with its middle at x, y
		self.lay(st.a * op if op != 1.0 else st.a, round(x) - st.r, round(y) - st.r, rgb, h)

	def look(self, st, x, y):
		# the height that is under a stamp now
		return self.h[self.window(round(x) - st.r, round(y) - st.r, st.a.shape)[0]]

	def pick(self, x, y):
		# the colour at a point, as a painter picks it up with the brush
		return self.rgb[int(y) % self.n, int(x) % self.n].copy()


def press(rgb, h, st, x, y, c, ch=None, op=1.0):
	# like Canvas.put, but on a small loose patch: what falls over its edge is lost
	r = st.r
	x0, y0 = int(round(x)) - r, int(round(y)) - r
	H, W = rgb.shape[:2]
	ax, ay, bx, by = max(x0, 0), max(y0, 0), min(x0 + 2 * r + 1, W), min(y0 + 2 * r + 1, H)
	if ax >= bx or ay >= by:
		return
	cut = (slice(ay - y0, by - y0), slice(ax - x0, bx - x0))
	a = st.a[cut] * op
	p = rgb[ay:by, ax:bx]
	p += ((c[cut] if c.ndim == 3 else c) - p) * a[..., None]
	if ch is not None:
		q = h[ay:by, ax:bx]
		q += (ch[cut] - q) * a


def tone(c, s, k, warm=0.0):
	# a colour made lighter and darker by s (a patch), lights a little warmer than darks
	f = 1.0 + s[..., None] * k
	o = c * f
	if warm:
		o = o + s[..., None] * col(warm, warm * 0.35, -warm)
	return o


# ---------- finishing ----------
def even(rgb, s, k=0.85, kc=0.6):
	# take out slow changes of brightness and colour, so that no pattern shows when the tile repeats
	l = lum(rgb)
	lo = blur(l, s)
	out = rgb * (1.0 + (lo.mean() / np.maximum(lo, 1e-3) - 1.0) * k)[..., None]
	if kc > 0:
		c = out - lum(out)[..., None]
		out = out - (blur(c, s) - c.mean((0, 1))) * kc
	return out


def shrink(a, k=2):
	# scale down by k with a sharp filter; wraps round the edges
	if k == 1:
		return a
	h, w = a.shape[:2]
	pad = 8 * k
	b = np.pad(a, ((pad, pad), (pad, pad)) + ((0, 0),) * (a.ndim - 2), mode="wrap").astype(np.float32)
	size = ((w + 2 * pad) // k, (h + 2 * pad) // k)
	chans = [b] if b.ndim == 2 else [b[..., i] for i in range(b.shape[2])]
	res = [np.asarray(Image.fromarray(c, mode="F").resize(size, Image.LANCZOS))[pad // k:-(pad // k), pad // k:-(pad // k)] for c in chans]
	return res[0] if b.ndim == 2 else np.dstack(res)


def normal_map(h, metres, relief):
	# h 0..1, relief = how many metres 1.0 stands up. Green is up, as the game expects
	n = h.shape[0]
	k = relief * n / metres
	dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * k
	dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * k
	v = np.dstack([-dx, dy, np.ones_like(h)])
	return v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5


def save(name, a):
	os.makedirs(OUT, exist_ok=True)
	b = (np.clip(a, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
	p = os.path.join(OUT, "l_%s.png" % name)
	Image.fromarray(b).save(p, optimize=True)
	return p


def level(h, lo=0.5, hi=99.7):
	# stretch height over the full 0..1
	a, b = np.percentile(h, (lo, hi))
	return np.clip((h - a) / (b - a), 0.0, 1.0)


def with_height(rgb, h):
	return np.dstack([rgb, LOW + (1.0 - LOW) * np.clip(h, 0.0, 1.0)])


# ---------- rock ----------
LEAN = -math.radians(76)      # cracks and strokes run steeply up, leaning to the right
PALE = col(0.68, 0.665, 0.635)


def facet(cv, x, y, L, W, th, rg, c, tilt, sides, chip, edge, soft, op, level, fall=0.10, pale=0.6, dark=0.45, grain=0.10, streaks=0, lost=0.0, fade=0.1):
	# one plane of broken stone: flat colour, lighter towards the light, brush streaks inside it,
	# pale and chipped on its lit sides, dark on the others
	m = cv.ppm
	st = knife(L, W, th, rg, sides=sides, chip=chip, bevel=edge * m, soft=soft, lost=lost, fade=fade * m)
	r = st.r
	yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
	g = (xx * LIGHT[0] + yy * LIGHT[1])
	rgb = tone(c * (1.0 + tilt), st.s * grain + np.clip(g / (0.5 * L), -1, 1) * fall, 1.0)
	h = level + g / m * tilt * 1.6 + st.s * 0.012
	for k in range(streaks):
		u, v = rg.uniform(-0.5, 0.5) * L, rg.uniform(-0.5, 0.5) * W
		px, py = r + u * math.cos(th) - v * math.sin(th), r + u * math.sin(th) + v * math.cos(th)
		if not (0 <= px <= 2 * r and 0 <= py <= 2 * r):
			continue
		q = rg.normal(0, 0.13)
		b = dab(m * rg.uniform(0.12, 0.40), m * rg.uniform(0.018, 0.045), th + rg.normal(0, 0.12), rg, bend=rg.uniform(-0.4, 0.4), dry=0.8)
		cc = np.clip(rgb[int(py), int(px)] * (1.0 + q) + rg.normal(0, 0.010, 3), 0, 1)
		press(rgb, h, b, px, py, tone(cc, b.s, 0.14), h[int(py), int(px)] + q * 0.12 + 0.015 * b.s, 0.7)
	lit = np.clip(st.t * 1.5, 0, 1) * np.clip(0.75 + 0.5 * st.s, 0, 1) * pale
	rgb = rgb + (PALE - rgb) * np.clip(lit, 0, 1)[..., None]
	rgb = rgb * (1.0 - dark * np.clip(-st.t, 0, 1))[..., None]
	cv.put(st, x, y, rgb, h, op)
	return st


def crack(cv, x, y, th, length, width, rg, lip=0.42, stray=0.33):
	# a dark split with a pale chipped lip on the side that faces the light. width in metres
	m = cv.ppm
	p = walk(x, y, th, length * m, 0.10 * m, rg, stray)
	t = np.linspace(0, 1, len(p))
	half = 0.5 * width * m * np.sin(math.pi * np.clip(t * 0.94 + 0.04, 0, 1)) ** 0.6 * rg.uniform(0.45, 1.25, len(p))
	lo, d, side, tt = ribbon(p, half, 0.05 * m)
	e = d + _notch(tt * length * m, rg, 0.0022 * m, 0.03 * m)
	near = smooth(-0.045 * m, 0.0, d)
	cv.lay(near * np.where(side < 0, 0.45, 0.22), lo[0], lo[1], col(0.12, 0.155, 0.175), None)
	if lip > 0:
		lw = width * m * 0.55 + 0.004 * m
		li = smooth(-lw - 1.5, -lw * 0.4, e) * (side > 0) * smooth(0.25, 0.6, 0.5 + 0.5 * bristle(tt * length * m * 0.8, d * 0.2, rg)) * lip
		cv.lay(li, lo[0], lo[1], PALE * rg.uniform(0.8, 1.0), None)
	cv.lay(np.clip(e / 1.4 + 0.4, 0, 1), lo[0], lo[1], col(0.055, 0.08, 0.095), 0.0)
	w, view = cv.window(lo[0], lo[1], d.shape)
	h = cv.h[w]
	h *= 1.0 - 0.55 * smooth(-0.022 * m, 0.0, d)
	if not view:
		cv.h[w] = h
	return p


def rock(scale=2):
	rg = np.random.default_rng(101)
	cv = Canvas(1024, 4.0, (0.24, 0.275, 0.295), scale)
	n, m = cv.n, cv.ppm
	slate = [col(0.300, 0.345, 0.375), col(0.275, 0.325, 0.370), col(0.330, 0.350, 0.385), col(0.360, 0.350, 0.350), col(0.350, 0.348, 0.355), col(0.265, 0.305, 0.325)]
	pickc = lambda: slate[rg.integers(len(slate))]
	# the under-layer: broad dark strokes
	for x, y in spread(420, rg) * n:
		st = dab(m * rg.uniform(0.4, 0.9), m * rg.uniform(0.14, 0.28), LEAN + rg.normal(0, 0.2), rg, bend=rg.uniform(-0.2, 0.2), dry=0.6)
		cv.put(st, x, y, tone(pickc() * rg.uniform(0.70, 0.90), st.s, 0.14), 0.45 + 0.05 * st.s)
	# the planes of the face: broad and calm, warmer towards the light. Most of their sides melt into each other
	for x, y in spread(46, rg) * n:
		c = mix(cv.pick(x, y), pickc(), 0.75)
		facet(cv, x, y, m * rg.uniform(1.2, 2.2), m * rg.uniform(0.52, 0.95), LEAN + rg.normal(0, 0.09), rg, c, float(np.clip(rg.normal(0.02, 0.10), -0.17, 0.19)), int(rg.integers(4, 7)), 0.022,
			0.034, 0.0, 0.93, 0.55 + rg.normal(0, 0.03), 0.17, rg.uniform(0.35, 0.95), 0.42, streaks=46, lost=0.62, fade=0.26)
	for x, y in spread(24, rg) * n:
		facet(cv, x, y, m * rg.uniform(0.34, 0.80), m * rg.uniform(0.16, 0.34), LEAN + rg.normal(0, 0.16), rg, cv.pick(x, y) * rg.uniform(0.86, 1.18),
			float(rg.normal(0, 0.08)), int(rg.integers(4, 7)), 0.035, 0.024, 0.0, 0.92, 0.55 + rg.normal(0, 0.04), 0.13, rg.uniform(0.3, 0.9), 0.42, streaks=9, lost=0.58, fade=0.13)
	# long soft streaks down the face, then a quiet mottling of small dabs
	for x, y in spread(300, rg) * n:
		q = rg.normal(0, 0.085)
		st = dab(m * rg.uniform(0.35, 1.1), m * rg.uniform(0.025, 0.075), LEAN + rg.normal(0, 0.08), rg, bend=rg.uniform(-0.25, 0.25), dry=0.95)
		c = cv.pick(x, y) * (1.0 + q) + col(0.007, 0.0, -0.008) * rg.normal(0, 1.0)
		cv.put(st, x, y, tone(c, st.s, 0.12), None, 0.5)
	for x, y in spread(2400, rg, 6) * n:
		st = dab(m * rg.uniform(0.045, 0.13), m * rg.uniform(0.018, 0.045), LEAN + rg.normal(0, 0.5), rg, bend=rg.uniform(-0.5, 0.5), dry=0.85)
		cv.put(st, x, y, tone(cv.pick(x, y) * (1.0 + rg.normal(0, 0.060)), st.s, 0.10), None, 0.55)
	# cracks: a few long ones that run right down the face and fork, and some short ones
	lines = []
	for count, l0, l1, w0, w1, stray in ((3, 2.0, 3.1, 0.017, 0.026, 0.11), (5, 0.35, 0.80, 0.010, 0.017, 0.16)):
		for x, y in spread(count, rg) * n:
			p = crack(cv, x, y, LEAN + rg.normal(0, 0.09) + (math.pi if rg.random() < 0.5 else 0), rg.uniform(l0, l1), rg.uniform(w0, w1), rg, stray=stray)
			lines.append(p)
			if l1 < 1.0:
				continue
			q = p[int(len(p) * rg.uniform(0.2, 0.8))]
			lines.append(crack(cv, q[0], q[1], LEAN + rg.choice([-1, 1]) * rg.uniform(0.35, 1.0), rg.uniform(0.25, 0.55), rg.uniform(0.008, 0.013), rg, stray=0.14))
	for x, y in spread(11, rg) * n:
		crack(cv, x, y, LEAN + rg.normal(0, 0.5), rg.uniform(0.12, 0.36), rg.uniform(0.005, 0.008), rg, lip=0.25, stray=0.2)

	def beside(far):
		q = lines[rg.integers(len(lines))]
		x, y = q[rg.integers(len(q))]
		return x + rg.normal(0, far) * m, y + rg.normal(0, far) * m

	# olive stains that bleed down from the cracks
	olive = [col(0.285, 0.290, 0.150), col(0.330, 0.310, 0.145), col(0.240, 0.265, 0.165), col(0.360, 0.320, 0.150)]
	for i, (x, y) in enumerate(spread(27, rg) * n):
		if i % 4:
			x, y = beside(0.03)
		c = olive[rg.integers(4)]
		big = rg.uniform(0.5, 1.4)
		for k in range(int(9 * big)):
			st = dab(m * rg.uniform(0.07, 0.20) * big, m * rg.uniform(0.022, 0.055), LEAN + rg.normal(0, 0.22), rg, bend=rg.uniform(-0.3, 0.3), dry=1.0)
			cv.put(st, x + rg.normal(0, 0.045) * big * m, y + rg.normal(0.04, 0.10) * big * m, tone(c * rg.uniform(0.75, 1.15), st.s, 0.2), None, rg.uniform(0.18, 0.55))
	# pale chips at the corners and along the cracks
	for i in range(46):
		x, y = beside(0.035) if i % 2 else rg.random(2) * n
		facet(cv, x, y, m * rg.uniform(0.06, 0.21), m * rg.uniform(0.03, 0.085), LEAN + rg.normal(0, 0.5), rg, mix(cv.pick(x, y), PALE, rg.uniform(0.15, 0.62)),
			0.05, int(rg.integers(3, 6)), 0.07, 0.013, 0.0, 0.90, 0.62 + rg.normal(0, 0.04), 0.12, 0.75, lost=0.25, fade=0.02)
	# scratches: thin pale lines, two or three side by side
	for x, y in spread(46, rg) * n:
		th = LEAN + rg.normal(0, 0.25) if rg.random() < 0.8 else rg.uniform(0, math.pi)
		c = mix(cv.pick(x, y), PALE if rg.random() < 0.75 else col(0.1, 0.13, 0.15), rg.uniform(0.25, 0.6))
		for k in range(rg.integers(1, 4)):
			st = dab(m * rg.uniform(0.08, 0.32), m * rg.uniform(0.007, 0.014), th + rg.normal(0, 0.05), rg, bend=rg.uniform(-1, 1), dry=0.9)
			cv.put(st, x + rg.normal(0, 0.03) * m, y + rg.normal(0, 0.03) * m, c, 0.6, 0.7)
	# lichen: ochre and olive dabs in loose groups of every size, mostly beside the cracks
	kinds = [col(0.52, 0.42, 0.13), col(0.45, 0.385, 0.14), col(0.58, 0.47, 0.16), col(0.365, 0.36, 0.15), col(0.41, 0.39, 0.17), col(0.44, 0.47, 0.40)]
	for i, (x, y) in enumerate(spread(26, rg) * n):
		if i % 3:
			x, y = beside(0.015)
		c = kinds[rg.integers(6)]
		big = rg.random() ** 2
		for k in range(int(3 + 11 * big)):
			rr = m * abs(rg.normal(0, 0.035 + 0.06 * big))
			t = rg.uniform(0, TAU)
			w = m * rg.uniform(0.012, 0.028 + 0.024 * big)
			st = dab(w * rg.uniform(1.0, 2.0), w, rg.uniform(0, TAU), rg, dry=0.7)
			cc = mix(cv.pick(x, y), c * rg.uniform(0.7, 1.15), rg.uniform(0.55, 1.0))
			cv.put(st, x + math.cos(t) * rr * 0.7, y + math.sin(t) * rr * 1.4, tone(cc, st.s, 0.22), 0.64 + 0.06 * st.h, 0.85)
	# pale specks: a few that catch the eye, many small ones for the close view
	for count, w0, w1, op in ((230, 0.007, 0.014, 0.5), (40, 0.018, 0.034, 0.95)):
		for x, y in spread(count, rg, 3) * n:
			w = m * rg.uniform(w0, w1)
			st = pebble(max(w * rg.uniform(1.0, 2.2), 2.2), max(w, 2.0), LEAN + rg.normal(0, 0.6), rg, sides=int(rg.integers(3, 6)))
			cv.put(st, x, y, tone(col(0.74, 0.755, 0.74) * rg.uniform(0.8, 1.15), st.s, 0.25), 0.72, op * rg.uniform(0.6, 1.0))
	return cv


def glaze(rgb, k, warm):
	# a last thin coat: a little more light and dark, warm in the lights and cool in the shades
	l = lum(rgb)
	d = l - l.mean()
	w = np.clip(d / (2.5 * d.std()), -1, 1)[..., None]
	return np.clip((rgb - rgb.mean((0, 1))) * k + rgb.mean((0, 1)) + w * np.where(w > 0, col(1.0, 0.1, -0.8), col(0.7, -0.1, -0.7)) * warm, 0.015, 1)


# ---------- painting over a form ----------
# Moss, turf and the like start as a soft lumpy form. Thousands of small strokes then go over it from the
# lowest to the highest: each takes its colour from the light at its place, and its direction from the slope.
class Brushes:
	# a handful of ready-made stamps for every direction, so that thousands of strokes are quick to lay
	def __init__(self, make, rg, angles=40, kinds=5):
		self.make, self.rg, self.angles, self.kinds, self.box = make, rg, angles, kinds, {}

	def get(self, th, k):
		i = int(round(th / TAU * self.angles)) % self.angles
		key = (i, k % self.kinds)
		if key not in self.box:
			self.box[key] = self.make(i * TAU / self.angles)
		return self.box[key]


def lumps(n, ppm, rg, sets, warp=0.02):
	# a cushioned form: domes of many sizes, the highest wins. sets = (how many, radius from, to, height from, to), metres
	wx, wy = cloud(n, 0.16 * ppm, rg) * warp * ppm, cloud(n, 0.16 * ppm, rg) * warp * ppm
	f = np.zeros((n, n), dtype=np.float32)
	for count, r0, r1, h0, h1 in sets:
		for x, y in spread(count, rg) * n:
			r = rg.uniform(r0, r1) * ppm
			k = int(r * 1.1 + warp * ppm * 2.2) + 2
			ix, iy = np.arange(int(x) - k, int(x) + k + 1), np.arange(int(y) - k, int(y) + k + 1)
			w = np.ix_(iy % n, ix % n)
			dx, dy = ix[None, :] - x + wx[w], iy[:, None] - y + wy[w]
			t = rg.uniform(0, math.pi)
			sq = rg.uniform(0.72, 1.0)
			u, v = dx * math.cos(t) + dy * math.sin(t), (-dx * math.sin(t) + dy * math.cos(t)) / sq
			q = np.clip(1.0 - (u * u + v * v) / (r * r), 0.0, 1.0)
			f[w] = np.maximum(f[w], np.where(q > 0, rg.uniform(h0, h1) * (0.35 + 0.65 * np.sqrt(q)), 0.0))
	return f


def grads(f):
	return (np.roll(f, -1, 1) - np.roll(f, 1, 1)) * 0.5, (np.roll(f, -1, 0) - np.roll(f, 1, 0)) * 0.5


# ---------- moss ----------
def ramp(stops, t):
	# a colour from a list of colours, t 0..1
	t = min(max(t, 0.0), 0.9999) * (len(stops) - 1)
	i = int(t)
	return mix(stops[i], stops[i + 1], t - i)


MOSS = [col(0.085, 0.092, 0.024), col(0.170, 0.162, 0.033), col(0.295, 0.262, 0.045), col(0.440, 0.372, 0.060), col(0.590, 0.482, 0.082), col(0.735, 0.598, 0.128), col(0.865, 0.735, 0.270)]
GREEN = [col(0.060, 0.086, 0.030), col(0.112, 0.142, 0.038), col(0.190, 0.220, 0.050), col(0.290, 0.312, 0.064), col(0.405, 0.412, 0.086), col(0.545, 0.530, 0.132), col(0.700, 0.670, 0.250)]


def moss(scale=2):
	rg = np.random.default_rng(202)
	cv = Canvas(1024, 4.0, (0.12, 0.13, 0.04), scale)
	n, m = cv.n, cv.ppm
	# cushions of very different sizes that grow into each other
	f = lumps(n, m, rg, ((70, 0.20, 0.36, 0.10, 0.16), (190, 0.10, 0.18, 0.08, 0.15), (260, 0.04, 0.08, 0.09, 0.15)), 0.07)
	fs = blur(f, 0.012 * m)
	gx, gy = grads(blur(f, 0.022 * m) * m)
	wide = grads(blur(f, 0.045 * m) * m)
	slope = wide[0] * LIGHT[0] + wide[1] * LIGHT[1]          # rising away from the light = facing it
	green, sun = cloud(n, 0.26 * m, rg), cloud(n, 0.32 * m, rg)
	sun -= blur(sun, 0.6 * m)
	light = rank(-slope / slope.std() * 0.80 + (fs - blur(f, 0.14 * m)) / 0.03 * 0.38 + sun / sun.std() * 0.45 + cloud(n, 0.05 * m, rg) * 0.28)
	light = 0.06 + 0.90 * light ** 0.90
	# the shaded side of the cushions is greener, the sunny side golden
	green = green * 0.7 + (0.5 - light) * 1.1
	top = f.max()

	def lay(x, y, st, q, two, op, lift):
		a, b = int(x) % n, int(y) % n
		stops = GREEN if green[b, a] + rg.normal(0, 0.35) > 0.40 else MOSS
		c0, c1 = ramp(stops, q - two), ramp(stops, q + two)
		cv.put(st, x, y, tone(c0 + (c1 - c0) * st.t[..., None], st.s, 0.14), fs[b, a] / top * 0.80 + lift * st.t + 0.04 * st.h, op)

	def way(a, b, wild):
		# moss hangs: every tuft leans downhill and a little towards the viewer
		dx, dy = -gx[b, a] * 1.1 + rg.normal(0, wild), 0.42 - gy[b, a] * 1.1 + rg.normal(0, wild)
		return math.atan2(dy, dx)

	def pts(count, rounds=6):
		p = spread(count, rg, rounds)
		ix, iy = (p[:, 0] * n).astype(int) % n, (p[:, 1] * n).astype(int) % n
		return [(p[i, 0] * n, p[i, 1] * n, ix[i], iy[i]) for i in np.argsort(fs[iy, ix] + rg.normal(0, 0.006, count))]

	# the masses first, with a broad soft brush
	broad = [Brushes(lambda th, L=L: dab(L * m, L * m * 0.42, th, rg, bend=rg.uniform(-0.5, 0.5), dry=0.8), rg, 36, 4) for L in (0.12, 0.17, 0.23)]
	for x, y, a, b in pts(3600):
		st = broad[rg.integers(3)].get(way(a, b, 0.25), int(rg.integers(4)))
		lay(x, y, st, 0.12 + 0.72 * float(light[b, a]) + rg.normal(0, 0.04), 0.05, 0.85, 0.05)
	# then thousands of small leaves, thick in some places and thin in others
	small = [Brushes(lambda th, L=L, W=W: leaf(L * m, L * m * W, th, rg, bend=rg.uniform(-0.9, 0.9), rib=0.0), rg, 40, 5) for L, W in ((0.026, 0.58), (0.034, 0.52), (0.044, 0.45), (0.056, 0.32))]
	busy = rank(cloud(n, 0.15 * m, rg))
	for x, y, a, b in pts(23000):
		if rg.random() > 0.22 + 0.72 * float(busy[b, a]):
			continue
		st = small[rg.integers(4)].get(way(a, b, 0.42), int(rg.integers(5)))
		lay(x, y, st, 0.12 + 0.74 * float(light[b, a]) + rg.normal(0, 0.065), 0.09, 0.92, 0.10)
	# hanging tufts, two to five strokes side by side: these are what shows from far away
	tufts = [Brushes(lambda th, L=L, W=W: leaf(L * m, W * m, th, rg, bend=rg.uniform(-0.8, 0.8), rib=0.0, sharp=1.3), rg, 48, 5) for L, W in ((0.066, 0.020), (0.090, 0.024), (0.120, 0.027))]
	for x, y, a, b in pts(2200):
		th = way(a, b, 0.22)
		q0 = 0.12 + 0.75 * float(light[b, a]) + rg.normal(0, 0.085)
		size = int(rg.integers(3))
		for k in range(rg.integers(2, 6)):
			off = rg.normal(0, 0.024) * m
			t = th - off / (0.024 * m) * 0.22 + rg.normal(0, 0.10)
			px, py = x - math.sin(th) * off, y + math.cos(th) * off + rg.normal(0, 0.010) * m
			lay(px, py, tufts[size].get(t, int(rg.integers(5))), q0 + rg.normal(0, 0.06), 0.12, 0.93, 0.15)
	# sunny tips along the lit shoulders, and deep little holes in the shade
	for x, y, a, b in pts(5200):
		q = float(light[b, a])
		if q > 0.70 and rg.random() < 0.55:
			st = (small[rg.integers(1, 4)] if rg.random() < 0.7 else tufts[0]).get(way(a, b, 0.4), int(rg.integers(5)))
			lay(x, y, st, 0.84 + rg.uniform(-0.07, 0.13), 0.06, 0.92, 0.16)
		elif q < 0.36 and rg.random() < 0.30:
			st = small[rg.integers(1, 4)].get(way(a, b, 0.4), int(rg.integers(5)))
			lay(x, y, st, rg.uniform(0.02, 0.10), 0.04, 0.8, 0.0)
	return cv


# ---------- turf ----------
TURF = [col(0.110, 0.150, 0.055), col(0.170, 0.215, 0.070), col(0.240, 0.290, 0.090), col(0.320, 0.365, 0.110), col(0.410, 0.440, 0.130), col(0.525, 0.520, 0.165), col(0.665, 0.620, 0.225)]
STRAW = [col(0.215, 0.180, 0.075), col(0.340, 0.290, 0.105), col(0.465, 0.395, 0.135), col(0.585, 0.505, 0.170), col(0.695, 0.605, 0.220), col(0.785, 0.695, 0.300), col(0.860, 0.785, 0.420)]


def clover(cv, x, y, size, c, rg):
	# three round leaves with a pale mark across each
	m = cv.ppm
	t0 = rg.uniform(0, TAU)
	cv.put(dab(size * m * 1.9, size * m * 1.7, 0.0, rg, dry=0.0, blunt=2.0), x + 0.35 * size * m, y + 0.45 * size * m, cv.pick(x, y) * 0.55, None, 0.55)
	for k in range(3):
		t = t0 + k * TAU / 3 + rg.normal(0, 0.12)
		px, py = x + math.cos(t) * size * m * 0.52, y + math.sin(t) * size * m * 0.52
		g = c * (1.0 + 0.16 * float(math.cos(t) * LIGHT[0] + math.sin(t) * LIGHT[1]))
		st = dab(size * m * 1.02, size * m * 0.98, t, rg, dry=0.0, blunt=2.2)
		cv.put(st, px, py, tone(g, st.s, 0.22), 0.80 + 0.05 * st.h)
		cv.put(dab(size * m * 0.62, size * m * 0.16, t + math.pi / 2, rg, bend=-0.6, dry=0.3), px, py, mix(g, col(0.72, 0.78, 0.46), 0.5), None, 0.7)


def grass(scale=2):
	rg = np.random.default_rng(303)
	cv = Canvas(1024, 4.0, (0.13, 0.17, 0.06), scale)
	n, m = cv.n, cv.ppm
	f = lumps(n, m, rg, ((90, 0.16, 0.26, 0.05, 0.08), (420, 0.07, 0.14, 0.05, 0.09), (300, 0.04, 0.08, 0.07, 0.10)), 0.045)
	fs = blur(f, 0.012 * m)
	gx, gy = grads(blur(f, 0.02 * m) * m)
	wide = grads(blur(f, 0.035 * m) * m)
	slope = wide[0] * LIGHT[0] + wide[1] * LIGHT[1]
	light = rank(-slope / slope.std() * 0.55 + (fs - blur(f, 0.12 * m)) / 0.022 * 0.55 + cloud(n, 0.30 * m, rg) * 0.40)
	dry = cloud(n, 0.26 * m, rg)
	dry -= blur(dry, 0.5 * m)
	comb = cloud(n, 0.6 * m, rg)             # which way the wind has combed it
	top = f.max()
	kits = [Brushes(lambda th, L=L: blade(L * m, L * m * 0.23, th, rg, bend=rg.uniform(-0.28, 0.28)), rg) for L in (0.060, 0.080, 0.105)]
	p = spread(23000, rg, 6)
	x, y = p[:, 0] * n, p[:, 1] * n
	ix, iy = x.astype(int) % n, y.astype(int) % n

	def way(a, b):
		return math.atan2(-gy[b, a] * 0.6 - 0.85 + rg.normal(0, 0.27), -gx[b, a] * 0.6 + comb[b, a] * 0.5 + rg.normal(0, 0.36))

	for i in np.argsort(fs[iy, ix] + rg.normal(0, 0.012, len(p))):
		a, b = ix[i], iy[i]
		st = kits[rg.integers(3)].get(way(a, b), int(rg.integers(5)))
		q = 0.17 + 0.60 * float(light[b, a]) + rg.normal(0, 0.07)
		stops = STRAW if dry[b, a] * 0.42 + rg.normal(0, 0.4) > 0.76 else TURF
		c0, c1 = ramp(stops, q - 0.13), ramp(stops, q + 0.18)
		cv.put(st, x[i], y[i], tone(c0 + (c1 - c0) * st.t[..., None], st.s, 0.20), fs[b, a] / top * 0.72 + 0.18 * st.t + 0.04 * st.h)
	# clover, in little colonies where the turf is thin
	for x0, y0 in spread(34, rg) * n:
		c = col(0.285, 0.385, 0.125) * rg.uniform(0.85, 1.25)
		for k in range(rg.integers(5, 15)):
			px, py = x0 + rg.normal(0, 0.085) * m, y0 + rg.normal(0, 0.065) * m
			clover(cv, px, py, rg.uniform(0.017, 0.027), c * rg.uniform(0.80, 1.20), rg)
		if rg.random() < 0.30:
			px, py = x0 + rg.normal(0, 0.06) * m, y0 + rg.normal(0, 0.05) * m
			for k in range(9):
				st = dab(m * 0.017, m * 0.010, rg.uniform(0, TAU), rg, dry=0.0)
				cv.put(st, px + rg.normal(0, 0.009) * m, py + rg.normal(0, 0.008) * m, tone(col(0.86, 0.84, 0.74) * rg.uniform(0.8, 1.08), st.s, 0.15), 0.95)
	# golden tips on the lit side of the tufts
	gold = [Brushes(lambda th, L=L: blade(L * m, L * m * 0.20, th, rg, bend=rg.uniform(-0.3, 0.3)), rg) for L in (0.050, 0.070, 0.090)]
	want = np.argwhere(light > 0.66)
	for y0, x0 in want[rg.choice(len(want), 1700, replace=False)]:
		st = gold[rg.integers(3)].get(way(x0, y0), int(rg.integers(5)))
		q = rg.uniform(0.62, 0.98)
		c0, c1 = ramp(TURF, q - 0.25), ramp(STRAW if rg.random() < 0.5 else TURF, q)
		cv.put(st, x0, y0, tone(c0 + (c1 - c0) * st.t[..., None], st.s, 0.18), fs[y0, x0] / top * 0.72 + 0.26 * st.t, 0.95)
	# dry stems, lying every way
	for x0, y0 in spread(130, rg) * n:
		st = dab(m * rg.uniform(0.07, 0.17), m * rg.uniform(0.006, 0.010), rg.normal(-1.2, 0.8), rg, bend=rg.uniform(-0.8, 0.8), dry=0.5)
		cv.put(st, x0, y0, tone(ramp(STRAW, rg.uniform(0.6, 1.0)), st.s, 0.2), 0.86, 0.9)
	return cv


# ---------- sand ----------
def ripples(n, ppm, rg, wave, ang, loose=0.22, fade=False):
	# seamless wind ripples that split and join as real ones do. wave = metres from crest to crest, ang = the
	# direction across them. Gives cos and sin of the place inside the wave (cos 1 = on the crest).
	# With fade the ripples come and go; without it they are equally high everywhere
	fy, fx = np.fft.fftfreq(n)[:, None] * ppm, np.fft.fftfreq(n)[None, :] * ppm
	rad, an = np.hypot(fx, fy), np.arctan2(fy, fx) - ang
	an = np.angle(np.exp(1j * an))
	g = np.exp(-0.5 * ((rad * wave - 1.0) / 0.20) ** 2 - 0.5 * (an / loose) ** 2)
	z = sfft.ifft2(sfft.fft2(rg.standard_normal((n, n))) * g)
	a = np.abs(z)
	z /= a.mean() if fade else np.maximum(a, 1e-9)
	return z.real.astype(np.float32), z.imag.astype(np.float32)


def scatter_stones(cv, rg, count, r0, r1, cols, sink=0.35, h=0.8, shadow=0.45, op=1.0, light=0.36, warm=0.012, flat=0.45, at=None):
	# small stones, each with a dark line of shadow on its lower right
	n, m = cv.n, cv.ppm
	for x, y in (spread(count, rg) * n if at is None else at):
		L = m * (r0 + (r1 - r0) * rg.random() ** 2.2)
		W = L * rg.uniform(0.62, 0.95)
		th = rg.uniform(0, math.pi)
		st = pebble(L, W, th, rg, sides=int(rg.integers(5, 9)), flat=flat)
		sh = pebble(L * 1.18, W * 1.18, th, rg, sides=8)
		cv.put(sh, x - LIGHT[0] * L * 0.13, y - LIGHT[1] * L * 0.13, cv.pick(x + L, y + L) * (1.0 - shadow), None, 0.8)
		c = cols[rg.integers(len(cols))] * rg.uniform(0.82, 1.15)
		cv.put(st, x, y, tone(c, st.s, light, warm), sink + (h - sink) * st.h, op)


def scallop(cv, x, y, size, th, c, rg):
	# half a shell: a fan of ribs, pale at the rim
	m = cv.ppm
	k = 6
	st = dab(size * m * 1.15, size * m, th, rg, dry=0.0, blunt=2.0)
	cv.put(st, x + 0.10 * size * m, y + 0.14 * size * m, cv.pick(x + size * m, y) * 0.55, None, 0.75)
	bx, by = x - math.cos(th) * size * m * 0.5, y - math.sin(th) * size * m * 0.5
	for i in range(k):
		a = th + (i - (k - 1) / 2.0) * 0.30
		L = size * m * (1.0 - 0.10 * abs(i - (k - 1) / 2.0))
		st = dab(L, size * m * 0.24, a, rg, dry=0.0, blunt=4.0)
		cv.put(st, bx + math.cos(a) * L * 0.5, by + math.sin(a) * L * 0.5, tone(c * 0.80 + (col(0.98, 0.95, 0.90) - c * 0.80) * st.t[..., None], st.s, 0.30), 0.80)


SAND = [col(0.50, 0.385, 0.27), col(0.62, 0.495, 0.35), col(0.725, 0.60, 0.435), col(0.80, 0.68, 0.51), col(0.865, 0.755, 0.585), col(0.92, 0.825, 0.665), col(0.965, 0.89, 0.75)]


def sand(scale=2):
	rg = np.random.default_rng(404)
	cv = Canvas(1024, 4.0, (0.76, 0.64, 0.47), scale)
	n, m = cv.n, cv.ppm
	co, si = ripples(n, m, rg, 0.20, math.radians(74))
	soft = 0.5 + 0.5 * smooth(-0.5, 0.6, cloud(n, 0.8 * m, rg))      # the ripples die away here and there
	f = (np.clip(co * 0.5 + 0.5 + si * 0.16, 0, 1) ** 1.3 * soft + cloud(n, 0.30 * m, rg) * 0.22 + cloud(n, 0.10 * m, rg) * 0.05) * 0.022
	gx, gy = grads(f * m)
	slope = gx * LIGHT[0] + gy * LIGHT[1]
	light = np.clip(0.52 - slope / slope.std() * 0.135 + (f - blur(f, 0.12 * m)) / 0.022 * 0.12, 0, 1)
	d = np.arctan2(gx, -gy)                                             # along the crests
	d = np.arctan2(blur(np.sin(2 * d), 0.03 * m), blur(np.cos(2 * d), 0.03 * m)) * 0.5
	kits = [Brushes(lambda th, L=L, W=W: dab(L * m, W * m, th, rg, bend=rg.uniform(-0.5, 0.5), dry=0.75), rg, 48, 4) for L, W in ((0.10, 0.026), (0.17, 0.032), (0.26, 0.040))]
	f0, f1 = f.min(), f.max()
	for count, op, jit in ((5200, 0.85, 0.07), (7600, 0.65, 0.05)):
		p = spread(count, rg, 6)
		x, y = p[:, 0] * n, p[:, 1] * n
		ix, iy = x.astype(int) % n, y.astype(int) % n
		for i in np.argsort(f[iy, ix] + rg.normal(0, 0.004, len(p))):
			a, b = ix[i], iy[i]
			th = float(d[b, a]) + rg.normal(0, 0.12) + (math.pi if rg.random() < 0.5 else 0)
			st = kits[rg.integers(3) if op > 0.7 else rg.integers(2)].get(th, int(rg.integers(4)))
			c = ramp(SAND, float(light[b, a]) + rg.normal(0, jit)) * col(1, 1, 1) + rg.normal(0, 0.010, 3).astype(np.float32)
			cv.put(st, x[i], y[i], tone(c, st.s, 0.07), 0.12 + 0.55 * (f[b, a] - f0) / (f1 - f0) + 0.02 * st.s, op)
	# grains, pebbles and bits of shell
	for x, y in spread(1500, rg, 4) * n:
		w = m * rg.uniform(0.006, 0.013)
		c = [col(0.45, 0.34, 0.24), col(0.97, 0.92, 0.82), col(0.62, 0.47, 0.35), col(0.88, 0.70, 0.55)][rg.integers(4)]
		cv.put(dab(w * 1.5, w, rg.uniform(0, math.pi), rg, dry=0.0), x, y, c, 0.62, 0.7)
	scatter_stones(cv, rg, 74, 0.022, 0.062, [col(0.60, 0.53, 0.47), col(0.72, 0.62, 0.52), col(0.50, 0.49, 0.49), col(0.80, 0.71, 0.61), col(0.66, 0.50, 0.41)])
	for x, y in spread(30, rg) * n:
		scallop(cv, x, y, rg.uniform(0.035, 0.065), rg.uniform(0, TAU), [col(0.90, 0.74, 0.66), col(0.93, 0.86, 0.75), col(0.80, 0.60, 0.52), col(0.88, 0.82, 0.78)][rg.integers(4)], rg)
	for x, y in spread(90, rg) * n:
		st = knife(m * rg.uniform(0.014, 0.034), m * rg.uniform(0.010, 0.020), rg.uniform(0, TAU), rg, sides=int(rg.integers(3, 6)), chip=0.03, bevel=m * 0.006)
		cv.put(st, x, y, tone(col(0.95, 0.90, 0.83) * rg.uniform(0.86, 1.04), st.t, 0.18), 0.7)
	return cv


# ---------- path earth and tidal mud ----------
def daub(cv, f, light, stops, rg, passes, flow=None, jit=0.05, stain=0.012, grain=0.10, along=0.35, h0=0.12, h1=0.5):
	# cover a form with dabs, low ones first. passes = (how many, length, width in metres, strength).
	# flow = the direction of the strokes; without it they follow the slopes round
	n, m = cv.n, cv.ppm
	if flow is None:
		gx, gy = grads(blur(f, 0.02 * m) * m)
		flow = np.arctan2(gx, -gy)
	lo, hi = f.min(), f.max()
	for count, L, W, op in passes:
		kits = [Brushes(lambda th, k=k: dab(L * k * m, W * k * m, th, rg, bend=rg.uniform(-0.6, 0.6), dry=0.7), rg, 40, 4) for k in (0.7, 1.0, 1.35)]
		p = spread(count, rg, 6)
		x, y = p[:, 0] * n, p[:, 1] * n
		ix, iy = x.astype(int) % n, y.astype(int) % n
		for i in np.argsort(f[iy, ix] + rg.normal(0, 0.12 * (hi - lo), len(p))):
			a, b = ix[i], iy[i]
			th = float(flow[b, a]) + rg.normal(0, along) + (math.pi if rg.random() < 0.5 else 0)
			st = kits[rg.integers(3)].get(th, int(rg.integers(4)))
			c = ramp(stops, float(light[b, a]) + rg.normal(0, jit)) + rg.normal(0, stain, 3).astype(np.float32)
			cv.put(st, x[i], y[i], tone(c, st.s, grain), h0 + (h1 - h0) * (f[b, a] - lo) / (hi - lo) + 0.02 * st.s, op)


EARTH = [col(0.225, 0.160, 0.105), col(0.315, 0.228, 0.150), col(0.405, 0.300, 0.200), col(0.485, 0.368, 0.250), col(0.560, 0.435, 0.302), col(0.635, 0.508, 0.362), col(0.715, 0.590, 0.440)]


def earth(scale=2):
	rg = np.random.default_rng(505)
	cv = Canvas(1024, 4.0, (0.33, 0.24, 0.16), scale)
	n, m = cv.n, cv.ppm
	# trodden: low humps and hollows, pressed flat on top
	f = np.tanh(cloud(n, 0.34 * m, rg) * 1.5) * 0.5 + np.tanh(cloud(n, 0.13 * m, rg) * 1.4) * 0.30 + cloud(n, 0.05 * m, rg) * 0.08
	f = f * 0.03
	gx, gy = grads(blur(f, 0.008 * m) * m)
	slope = gx * LIGHT[0] + gy * LIGHT[1]
	light = np.clip(0.50 - slope / slope.std() * 0.12 + (f - blur(f, 0.16 * m)) / 0.012 * 0.09, 0, 1)
	daub(cv, f, light, EARTH, rg, ((2600, 0.20, 0.075, 0.9), (5200, 0.12, 0.042, 0.8), (6000, 0.065, 0.024, 0.65)), None, 0.055, 0.014, 0.12, 0.6)
	# crumbs and grit
	for x, y in spread(1300, rg, 4) * n:
		w = m * rg.uniform(0.010, 0.022)
		st = pebble(w * rg.uniform(1.0, 1.5), w, rg.uniform(0, math.pi), rg, sides=5)
		cv.put(st, x, y, tone(ramp(EARTH, rg.uniform(0.35, 0.95)), st.s, 0.5), 0.55, 0.85)
	# stones trodden in, the earth drawn up round their feet
	greys = [col(0.535, 0.480, 0.415), col(0.610, 0.540, 0.455), col(0.455, 0.425, 0.390), col(0.655, 0.565, 0.460), col(0.525, 0.440, 0.350), col(0.500, 0.480, 0.455)]
	k = Brushes(lambda th: dab(0.07 * m, 0.022 * m, th, rg, bend=rg.uniform(-0.8, 0.8), dry=0.8), rg, 40, 5)
	for count, r0, r1 in ((330, 0.030, 0.070), (150, 0.065, 0.120), (34, 0.115, 0.180)):
		pts = spread(count, rg) * n
		scatter_stones(cv, rg, count, r0, r1, greys, 0.45, 0.85, 0.36, light=0.34, flat=0.26, at=pts)
		for x, y in pts:
			for q in range(rg.integers(1, 4) if r1 > 0.1 else rg.integers(0, 2)):
				t = rg.normal(math.pi * 0.25, 1.1)
				w = (r0 + r1) * 0.27 * m
				px, py = x + math.cos(t) * w, y + math.sin(t) * w
				st = k.get(t + math.pi / 2 + rg.normal(0, 0.3), int(rg.integers(5)))
				cv.put(st, px, py, tone(ramp(EARTH, float(light[int(py) % n, int(px) % n]) + rg.normal(0.0, 0.06)), st.s, 0.14), 0.5, 0.9)
	return cv


MUD = [col(0.170, 0.150, 0.118), col(0.250, 0.222, 0.176), col(0.330, 0.296, 0.238), col(0.410, 0.370, 0.300), col(0.490, 0.446, 0.368), col(0.575, 0.528, 0.442), col(0.680, 0.634, 0.545)]


def mud(scale=2):
	rg = np.random.default_rng(606)
	cv = Canvas(1024, 4.0, (0.26, 0.225, 0.195), scale)
	n, m = cv.n, cv.ppm
	co, si = ripples(n, m, rg, 0.155, math.radians(100), 0.30)
	# hollows that hold water, lying along the ripples, and ripples that fade out towards them
	hollow = np.zeros((n, n), dtype=np.float32)
	wx, wy = cloud(n, 0.14 * m, rg) * 0.05 * m, cloud(n, 0.14 * m, rg) * 0.05 * m
	for x, y in spread(30, rg) * n:
		a, b, t = rg.uniform(0.10, 0.27) * m, rg.uniform(0.045, 0.085) * m, math.radians(10) + rg.normal(0, 0.15)
		k = int(a * 1.5)
		ix, iy = np.arange(int(x) - k, int(x) + k + 1), np.arange(int(y) - k, int(y) + k + 1)
		w = np.ix_(iy % n, ix % n)
		dx, dy = ix[None, :] - x + wx[w], iy[:, None] - y + wy[w]
		u, v = (dx * math.cos(t) + dy * math.sin(t)) / a, (-dx * math.sin(t) + dy * math.cos(t)) / b
		hollow[w] = np.maximum(hollow[w], smooth(1.0, 0.62, np.hypot(u, v)))
	f = np.clip(co * 0.5 + 0.5 + si * 0.12, 0, 1) * 0.55 * (1.0 - hollow) + cloud(n, 0.2 * m, rg) * 0.18 - hollow * 1.25
	f = f * 0.02
	fs = blur(f, 0.006 * m)
	gx, gy = grads(fs * m)
	slope = gx * LIGHT[0] + gy * LIGHT[1]
	light = np.clip(0.52 - slope / slope.std() * 0.15 + (f - blur(f, 0.12 * m)) / 0.012 * 0.05 - hollow * 0.20, 0, 1)
	daub(cv, f, light, MUD, rg, ((2600, 0.20, 0.060, 0.9), (5600, 0.13, 0.034, 0.8), (5200, 0.08, 0.022, 0.6)), None, 0.045, 0.009, 0.10, 0.22, 0.05, 0.62)
	h = blur(f, 0.004 * m)
	cv.h = np.clip((h - np.percentile(h, 3)) / (np.percentile(h, 99.5) - np.percentile(h, 3)), 0, 1) * 0.62 + cv.h * 0.08
	cv.h *= 1.0 - hollow * 0.9
	# wet light lying in the hollows
	yy, xx = np.nonzero(hollow > 0.75)
	for i in rg.choice(len(yy), 130, replace=False):
		st = dab(m * rg.uniform(0.08, 0.24), m * rg.uniform(0.010, 0.026), rg.normal(0, 0.10), rg, bend=rg.uniform(-0.5, 0.5), dry=0.7)
		cv.put(st, xx[i], yy[i], tone(mix(cv.pick(xx[i], yy[i]), col(0.50, 0.55, 0.56), rg.uniform(0.2, 0.75)), st.s, 0.12), None, 0.8)
	# worm casts: a soft string of mud squeezed out in loops, one on top of the other
	dry_spots = np.argwhere(hollow < 0.05)
	for x, y in spread(64, rg) * n:
		if hollow[int(y) % n, int(x) % n] > 0.1:
			y, x = dry_spots[rg.integers(len(dry_spots))]
		r = rg.uniform(0.026, 0.046) * m
		w = r * rg.uniform(0.50, 0.62)
		cv.put(dab(r * 3.1, r * 2.5, 0.3, rg, dry=0.0, blunt=2.0), x + r * 0.35, y + r * 0.50, cv.pick(x + 3 * r, y) * 0.62, None, 0.7)
		c = ramp(MUD, rg.uniform(0.60, 0.80))
		turns = rg.uniform(1.3, 2.1)
		steps = int(turns * 15)
		a0, way = rg.uniform(0, TAU), rg.choice([-1.0, 1.0])
		for i in range(steps):
			u = i / steps
			a = a0 + way * u * turns * TAU
			q = r * (1.0 - 0.75 * u) * (1.0 + 0.15 * math.sin(a * 2.3))
			px, py = x + math.cos(a) * q, y + math.sin(a) * q * 0.82 - r * 0.35 * u
			# every bead is lit from the top left, so that the string looks round
			cv.put(dab(w * 1.15, w * 1.05, 0.0, rg, dry=0.0, blunt=2.0), px + w * 0.10, py + w * 0.14, c * (0.50 + 0.18 * u), 0.66 + 0.3 * u, 0.9)
			cv.put(dab(w * 0.92, w * 0.80, 0.0, rg, dry=0.0, blunt=2.0), px - w * 0.05, py - w * 0.07, c * (0.86 + 0.22 * u), 0.70 + 0.3 * u, 0.9)
			cv.put(dab(w * 0.55, w * 0.34, a + math.pi / 2, rg, dry=0.0, blunt=2.0), px - w * 0.15, py - w * 0.21, c * (1.08 + 0.22 * u), None, 0.45)
	# breathing holes and grit
	for x, y in spread(120, rg) * n:
		w = m * rg.uniform(0.009, 0.017)
		cv.put(dab(w * 2.3, w * 2.1, 0, rg, dry=0.0, blunt=2.0), x, y, cv.pick(x, y) * 1.22, 0.55, 0.8)
		cv.put(dab(w * 1.3, w * 1.1, 0, rg, dry=0.0, blunt=2.0), x, y, col(0.10, 0.085, 0.075), 0.1, 0.95)
	scatter_stones(cv, rg, 70, 0.020, 0.050, [col(0.42, 0.40, 0.38), col(0.52, 0.47, 0.41), col(0.33, 0.33, 0.34), col(0.60, 0.55, 0.48)], 0.5, 0.85, 0.45)
	for x, y in spread(38, rg) * n:
		st = knife(m * rg.uniform(0.02, 0.042), m * rg.uniform(0.014, 0.026), rg.uniform(0, TAU), rg, sides=int(rg.integers(3, 6)), chip=0.03, bevel=m * 0.006)
		cv.put(st, x, y, tone(col(0.84, 0.80, 0.74) * rg.uniform(0.8, 1.05), st.t, 0.22), 0.75)
	return cv


# ---------- the sea floor ----------
FLOOR = [col(0.30, 0.285, 0.205), col(0.40, 0.375, 0.270), col(0.50, 0.465, 0.335), col(0.59, 0.545, 0.395), col(0.67, 0.62, 0.455), col(0.745, 0.695, 0.525), col(0.82, 0.775, 0.61)]
WEED = [col(0.070, 0.095, 0.055), col(0.105, 0.145, 0.075), col(0.150, 0.195, 0.090), col(0.205, 0.245, 0.105), col(0.275, 0.300, 0.120), col(0.365, 0.365, 0.145), col(0.470, 0.440, 0.190)]


def bed(scale=2):
	rg = np.random.default_rng(707)
	cv = Canvas(1024, 4.0, (0.52, 0.48, 0.35), scale)
	n, m = cv.n, cv.ppm
	co, si = ripples(n, m, rg, 0.27, math.radians(68), 0.30)
	f = (np.clip(co * 0.5 + 0.5 + si * 0.14, 0, 1) * 0.6 + cloud(n, 0.35 * m, rg) * 0.4 + cloud(n, 0.12 * m, rg) * 0.12) * 0.03
	gx, gy = grads(blur(f, 0.008 * m) * m)
	slope = gx * LIGHT[0] + gy * LIGHT[1]
	light = np.clip(0.56 - slope / slope.std() * 0.12 + (f - blur(f, 0.14 * m)) / 0.012 * 0.06, 0, 1)
	daub(cv, f, light, FLOOR, rg, ((2600, 0.24, 0.075, 0.9), (4200, 0.15, 0.045, 0.8), (3200, 0.09, 0.028, 0.6)), None, 0.05, 0.012, 0.10, 0.25, 0.10, 0.42)
	# where the weed grows: ragged patches, spread evenly
	g = cloud(n, 0.27 * m, rg) + 0.55 * cloud(n, 0.12 * m, rg)
	grow = smooth(0.60, 0.88, rank(g - blur(g, 0.45 * m)))
	rocks = [col(0.46, 0.43, 0.36), col(0.41, 0.40, 0.35), col(0.53, 0.485, 0.39), col(0.38, 0.375, 0.32), col(0.49, 0.43, 0.34), col(0.44, 0.44, 0.36)]
	scatter_stones(cv, rg, 320, 0.030, 0.085, rocks, 0.45, 0.75, 0.36, light=0.32, warm=0.004, flat=0.35)
	scatter_stones(cv, rg, 110, 0.09, 0.19, rocks, 0.45, 0.88, 0.38, light=0.30, warm=0.004, flat=0.35)
	big = spread(30, rg) * n
	scatter_stones(cv, rg, 0, 0.18, 0.34, rocks, 0.45, 1.0, 0.40, light=0.28, warm=0.004, flat=0.35, at=big)
	# green film on the bigger stones
	for x, y in big:
		for k in range(9):
			px, py = x + rg.normal(0, 0.08) * m, y + rg.normal(-0.02, 0.07) * m
			st = dab(m * rg.uniform(0.04, 0.10), m * rg.uniform(0.018, 0.036), rg.uniform(0, math.pi), rg, dry=0.7)
			cv.put(st, px, py, tone(mix(cv.pick(px, py), WEED[4], rg.uniform(0.2, 0.6)), st.s, 0.2), None, 0.5)
	# weed: soft ribbons, all bent one way by the current. A thin film first, then the blades
	cur = cloud(n, 0.7 * m, rg) * 0.45 - 0.30
	lump = cloud(n, 0.10 * m, rg)
	for x, y in spread(900, rg) * n:
		k = float(grow[int(y) % n, int(x) % n])
		if k < 0.05:
			continue
		st = dab(m * rg.uniform(0.10, 0.22), m * rg.uniform(0.05, 0.10), rg.normal(-math.pi / 2, 0.5), rg, dry=0.9)
		cv.put(st, x, y, tone(ramp(WEED, rg.uniform(0.40, 0.70)), st.s, 0.15), None, 0.45 * k)
	kits = [Brushes(lambda th, L=L, W=W: leaf(L * m, W * m, th, rg, bend=rg.uniform(-0.8, 0.8), rib=0.15, sharp=1.3), rg, 40, 6) for L, W in ((0.09, 0.020), (0.14, 0.026), (0.20, 0.032))]
	p = spread(8200, rg, 4)
	x, y = p[:, 0] * n, p[:, 1] * n
	ix, iy = x.astype(int) % n, y.astype(int) % n
	for i in np.argsort(lump[iy, ix] + rg.normal(0, 0.4, len(p))):
		a, b = ix[i], iy[i]
		if rg.random() > float(grow[b, a]) * 0.85:
			continue
		st = kits[rg.integers(3)].get(-math.pi / 2 + float(cur[b, a]) * 1.8 + rg.normal(0, 0.38), int(rg.integers(6)))
		q = 0.52 + 0.14 * float(lump[b, a]) + rg.normal(0, 0.11)
		c0, c1 = ramp(WEED, q - 0.12), ramp(WEED, q + 0.24)
		cv.put(st, x[i], y[i], tone(c0 + (c1 - c0) * st.t[..., None], st.s, 0.22), 0.55 + 0.25 * st.t + 0.06 * float(lump[b, a]), 0.82)
	for x, y in spread(70, rg) * n:
		st = knife(m * rg.uniform(0.02, 0.05), m * rg.uniform(0.015, 0.03), rg.uniform(0, TAU), rg, sides=int(rg.integers(3, 6)), chip=0.03, bevel=m * 0.006)
		cv.put(st, x, y, tone(col(0.90, 0.87, 0.78) * rg.uniform(0.8, 1.05), st.t, 0.2), 0.7)
	return cv


# ---------- things that tint a base colour ----------
# These are read as plain numbers and multiplied: colour * texture * 2. Mid grey changes nothing.
WARM, COOL = col(0.030, 0.006, -0.034), col(-0.026, 0.002, 0.030)


def tinted(k, w):
	# a grey k with a touch of warm (w > 0) or cool (w < 0)
	return col(k, k, k) + (WARM * w if w > 0 else COOL * -w)


def stone(scale=2):
	rg = np.random.default_rng(808)
	cv = Canvas(512, 2.0, (0.49, 0.49, 0.49), scale)
	n, m = cv.n, cv.ppm
	# weather: big soft patches, some a breath warmer or cooler than others
	for x, y in spread(110, rg) * n:
		st = dab(m * rg.uniform(0.22, 0.50), m * rg.uniform(0.12, 0.26), rg.normal(0, 0.8), rg, bend=rg.uniform(-0.3, 0.3), dry=0.8)
		cv.put(st, x, y, tone(tinted(0.49 + rg.normal(0, 0.045), rg.normal(0, 0.45)), st.s, 0.08), 0.5, 0.6)
	# the mason's faces: broad flat cuts, most of their edges worn away
	for x, y in spread(170, rg) * n:
		L = m * rg.uniform(0.14, 0.34)
		st = knife(L, L * rg.uniform(0.45, 0.75), rg.normal(-0.3, 0.5), rg, sides=int(rg.integers(4, 6)), chip=0.03, bevel=m * 0.012, lost=0.6, fade=m * 0.06)
		c = cv.pick(x, y) + np.clip(rg.normal(0, 0.040), -0.08, 0.08)
		cv.put(st, x, y, tone(c, st.s, 0.08) + st.t[..., None] * np.where(st.t > 0, 0.15, 0.11)[..., None], 0.5, 0.8)
	for x, y in spread(700, rg) * n:
		c = cv.pick(x, y) + rg.normal(0, 0.034)
		st = dab(m * rg.uniform(0.06, 0.20), m * rg.uniform(0.014, 0.034), rg.normal(-0.3, 0.5), rg, bend=rg.uniform(-0.5, 0.5), dry=0.8)
		cv.put(st, x, y, tone(c, st.s, 0.11), 0.5, 0.6)
	# tool marks: a few long strokes of the chisel side by side
	for x, y in spread(20, rg) * n:
		th = rg.choice([-0.75, -0.55, 0.65]) + rg.normal(0, 0.12)
		gap = m * rg.uniform(0.026, 0.040)
		k = int(rg.integers(3, 7))
		L = m * rg.uniform(0.07, 0.15)
		deep = rg.uniform(0.35, 0.8)
		for i in range(k):
			off = (i - (k - 1) / 2) * gap + rg.normal(0, 0.004) * m
			sl = rg.normal(0, 0.016) * m
			px, py = x - math.sin(th) * off + math.cos(th) * sl, y + math.cos(th) * off + math.sin(th) * sl
			t, ln = th + rg.normal(0, 0.05), L * rg.uniform(0.55, 1.15)
			c = cv.pick(px + 0.02 * m, py + 0.02 * m)
			b = rg.uniform(-0.3, 0.3)
			cv.put(dab(ln, m * 0.013, t, rg, bend=b, dry=0.7), px + m * 0.006, py + m * 0.008, c + 0.11 * deep, 0.6, 0.7)
			cv.put(dab(ln, m * 0.011, t, rg, bend=b, dry=0.6), px, py, c - 0.14 * deep, 0.3, 0.8)
	# chips: fresh pale stone where a corner has gone, the hollow lit on its far side
	for x, y in spread(38, rg) * n:
		L = m * rg.uniform(0.030, 0.095)
		st = knife(L, L * rg.uniform(0.40, 0.75), rg.uniform(0, math.pi), rg, sides=int(rg.integers(3, 6)), chip=0.05, bevel=m * 0.010, lost=0.25, fade=m * 0.025)
		c = cv.pick(x, y) + rg.uniform(0.05, 0.14)
		cv.put(st, x, y, tone(c, st.s, 0.10) - st.t[..., None] * np.where(st.t > 0, 0.30, 0.20)[..., None], 0.35, 0.9)
	# pits of every size, in loose groups
	thick = cloud(n, 0.3 * m, rg)
	for x, y in spread(230, rg) * n:
		if thick[int(y) % n, int(x) % n] + rg.normal(0, 0.3) < 0.0:
			continue
		w = m * (0.005 + 0.013 * rg.random() ** 2.5)
		c = cv.pick(x + 2 * w, y)
		t, e = rg.uniform(0, math.pi), rg.uniform(1.2, 2.2)
		cv.put(dab(w * e * 1.35, w * 1.5, t, rg, dry=0.0, blunt=2.0), x + w * 0.35, y + w * 0.45, c + 0.12, None, 0.7)
		cv.put(dab(w * e, w, t, rg, dry=0.0, blunt=2.0), x, y, c * rg.uniform(0.45, 0.7), 0.1, 0.95)
	# hair cracks
	for x, y in spread(5, rg) * n:
		p = walk(x, y, rg.uniform(0, TAU), m * rg.uniform(0.14, 0.32), 0.035 * m, rg, 0.45, 0.2)
		t = np.linspace(0, 1, len(p))
		lo, d, side, tt = ribbon(p, 0.0024 * m * np.sin(math.pi * np.clip(t * 0.9 + 0.05, 0, 1)) ** 0.6, 0.02 * m)
		cv.lay(smooth(-0.010 * m, -0.003 * m, d) * (side > 0) * 0.30, lo[0], lo[1], col(0.70, 0.695, 0.68))
		cv.lay(np.clip(d / 1.6 + 0.5, 0, 1) * 0.8, lo[0], lo[1], col(0.22, 0.215, 0.21), 0.0)
	# rain stains running down, lime bloom, old scratches
	for x, y in spread(16, rg) * n:
		st = dab(m * rg.uniform(0.18, 0.45), m * rg.uniform(0.03, 0.08), math.pi / 2 + rg.normal(0, 0.06), rg, bend=rg.uniform(-0.3, 0.3), dry=0.9)
		cv.put(st, x, y, col(0.30, 0.315, 0.32) if rg.random() < 0.65 else col(0.66, 0.655, 0.635), None, 0.20)
	for x, y in spread(30, rg) * n:
		st = dab(m * rg.uniform(0.05, 0.20), m * rg.uniform(0.004, 0.008), rg.uniform(0, math.pi), rg, bend=rg.uniform(-1, 1), dry=0.9)
		cv.put(st, x, y, cv.pick(x, y) + 0.13, None, 0.65)
	return cv


def wood(scale=2):
	rg = np.random.default_rng(909)
	cv = Canvas(512, 2.0, (0.47, 0.47, 0.47), scale)
	n, m = cv.n, cv.ppm
	yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
	# the grain runs along U and bends round the knots
	flow = yy.copy() + cloud(n, 0.5 * m, rg) * 0.012 * m
	knots = [(x, y, rg.uniform(0.016, 0.030) * m) for x, y in spread(7, rg) * n]
	near = np.zeros((n, n), dtype=np.float32)
	for x, y, r in knots:
		dx, dy = (xx - x + n / 2) % n - n / 2, (yy - y + n / 2) % n - n / 2
		g = np.exp(-(dx / (4.2 * r)) ** 2 - (dy / (2.6 * r)) ** 2)
		flow -= dy * g * 0.62
		near = np.maximum(near, np.exp(-(dx / (2.6 * r)) ** 2 - (dy / (1.7 * r)) ** 2))
	fx = (np.roll(flow, -1, 1) - np.roll(flow, 1, 1)) * 0.5
	fy = (np.roll(flow, -1, 0) - np.roll(flow, 1, 0)) * 0.5
	fx, fy = np.where(np.abs(fx) > n / 4, 0, fx), np.where(np.abs(fy) > n / 4, 1, fy)
	ang = np.arctan2(-fx, fy)
	# wide bands of light and dark wood, read along the bent grain
	b = blur(rg.standard_normal((n, n)).astype(np.float32), 0.55 * m, 0.012 * m)
	c = blur(rg.standard_normal((n, n)).astype(np.float32), 0.30 * m, 0.0035 * m)
	fi = np.round(flow).astype(int) % n
	band = b[fi, xx.astype(int)] / b.std() * 0.052 + c[fi, xx.astype(int)] / c.std() * 0.040
	cv.rgb += (band - near * 0.10)[..., None]
	cv.rgb += cloud(n, 0.35 * m, rg)[..., None] * (WARM * 0.35)
	for count, L0, L1, W0, W1, amp in ((260, 0.30, 0.75, 0.014, 0.034, 0.055), (1500, 0.10, 0.42, 0.005, 0.012, 0.115)):
		for x, y in spread(count, rg) * n:
			t = float(ang[int(y) % n, int(x) % n])
			c = cv.pick(x, y) + np.clip(rg.normal(-0.012, amp), -0.26, 0.20)
			st = dab(m * rg.uniform(L0, L1) * (0.55 if abs(t) > 0.12 else 1.0), m * rg.uniform(W0, W1), t + (math.pi if rg.random() < 0.5 else 0), rg, bend=rg.uniform(-0.4, 0.4), dry=0.8)
			cv.put(st, x, y, tone(c, st.s, 0.12), 0.5, 0.75)
	# knots: rings round a dark heart
	for x, y, r in knots:
		long, ox, oy = rg.uniform(3.2, 4.6), rg.normal(0, 0.10) * r, rg.normal(0, 0.05) * r
		for k in range(6, 0, -1):
			q = r * (0.26 + 0.19 * k) * rg.uniform(0.92, 1.08)
			st = dab(q * long, q * rg.uniform(1.6, 1.9), rg.normal(0, 0.05), rg, dry=0.0, blunt=1.8)
			g = 0.30 + 0.035 * k + (rg.uniform(0.05, 0.12) if k % 2 else 0.0)
			cv.put(st, x + ox * k * 0.8, y + oy * k * 0.8, tone(tinted(g, 0.5), st.s, 0.22), 0.4, 0.8 if k < 6 else 0.5)
		cv.put(dab(r * 1.15, r * 0.50, 0.0, rg, dry=0.0, blunt=2.0), x, y, col(0.15, 0.14, 0.13), 0.1, 0.9)
	# splits, lit along their lower edge
	for x, y in spread(13, rg) * n:
		k = 9
		ln = m * rg.uniform(0.14, 0.46)
		p = [(x, y)]
		for i in range(k):
			t = float(ang[int(p[-1][1]) % n, int(p[-1][0]) % n]) + rg.normal(0, 0.05)
			p.append((p[-1][0] + math.cos(t) * ln / k, p[-1][1] + math.sin(t) * ln / k))
		t = np.linspace(0, 1, len(p))
		lo, d, side, tt = ribbon(np.array(p), rg.uniform(0.0030, 0.0060) * m * np.sin(math.pi * np.clip(t * 0.94 + 0.03, 0, 1)) ** 0.7, 0.02 * m)
		cv.lay(smooth(-0.010 * m, -0.003 * m, d) * (side > 0) * 0.6, lo[0], lo[1], col(0.76, 0.75, 0.73))
		cv.lay(np.clip(d / 1.3 + 0.5, 0, 1), lo[0], lo[1], col(0.12, 0.115, 0.11), 0.0)
	# scuffs and nicks
	for x, y in spread(46, rg) * n:
		st = dab(m * rg.uniform(0.03, 0.12), m * rg.uniform(0.006, 0.014), rg.normal(0, 0.35), rg, dry=0.9)
		cv.put(st, x, y, cv.pick(x, y) + rg.choice([0.16, 0.13, -0.17]), None, 0.75)
	return cv


def metal(scale=2):
	rg = np.random.default_rng(1010)
	cv = Canvas(512, 2.0, (0.46, 0.46, 0.46), scale)
	n, m = cv.n, cv.ppm
	# hammered: shallow dents side by side, with soft ridges where they meet
	pts = spread(430, rg)
	yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
	wx, wy = cloud(n, 0.09 * m, rg) * 0.006, cloud(n, 0.09 * m, rg) * 0.006
	q = np.stack([(xx + 0.5) / n + wx, (yy + 0.5) / n + wy], -1).reshape(-1, 2) % 1.0
	size = rg.uniform(-0.0003, 0.0003, len(pts))
	dist, idx = cKDTree(pts, boxsize=1.0).query(q, k=4)
	pw = np.argsort(dist ** 2 + size[idx], axis=1)[:, :1]
	mine = np.take_along_axis(idx, pw, 1).reshape(n, n)
	f = blur(np.take_along_axis(dist, pw, 1).reshape(n, n).astype(np.float32), 0.0035 * m) * 2.0
	gx, gy = grads(f * m)
	slope = gx * LIGHT[0] + gy * LIGHT[1]
	light = -slope / slope.std()
	each = rg.normal(0, 0.030, len(pts)).astype(np.float32)[mine]
	shade = 0.46 + 0.060 * light + 0.045 * np.clip(light, 0, None) ** 2 * 0.6 + blur(each, 0.003 * m)
	cv.rgb = np.clip(shade, 0.08, 0.95)[..., None] * col(1, 1, 1)
	flow = np.arctan2(gx, -gy)
	# rubbed with the brush along every dent: light and dark strokes picked up from the spot
	kits = [Brushes(lambda th, L=L: dab(L * m, L * m * 0.26, th, rg, bend=rg.uniform(0.2, 0.9), dry=0.8), rg, 40, 5) for L in (0.026, 0.040, 0.058)]
	p = spread(3400, rg, 6) * n
	for x, y in p:
		a, b = int(x) % n, int(y) % n
		st = kits[rg.integers(3)].get(float(flow[b, a]) + rg.normal(0, 0.2) + (math.pi if rg.random() < 0.5 else 0), int(rg.integers(5)))
		cv.put(st, x, y, tone(cv.pick(x, y) + np.clip(rg.normal(0, 0.035), -0.07, 0.07), st.s, 0.10), None, 0.6)
	# tarnish: thin brown and blue-black glazes that settle in patches and in the dents
	tar = cloud(n, 0.15 * m, rg) + 0.5 * cloud(n, 0.05 * m, rg)
	low = (f - f.min()) / (f.max() - f.min())
	for x, y in spread(1300, rg) * n:
		a, b = int(x) % n, int(y) % n
		k = float(tar[b, a]) + 0.45 - 0.9 * float(low[b, a])
		if k < 0.10:
			continue
		st = dab(m * rg.uniform(0.04, 0.12), m * rg.uniform(0.022, 0.055), rg.uniform(0, math.pi), rg, dry=0.9)
		cv.put(st, x, y, tone(tinted(0.22, rg.choice([-1.6, 1.4])), st.s, 0.15), None, min(0.32, 0.08 + 0.22 * k))
	# the ridges catch the light: short bright strokes on the side that faces it
	want = np.argwhere(light > np.percentile(light, 93))
	for y, x in want[rg.choice(len(want), 420, replace=False)]:
		w = m * rg.uniform(0.005, 0.010)
		st = dab(w * rg.uniform(2.5, 5.5), w, float(flow[y, x]) + rg.normal(0, 0.10), rg, bend=rg.uniform(-0.5, 0.5), dry=0.7)
		cv.put(st, x, y, tone(tinted(rg.uniform(0.70, 0.95), 0.8), st.s, 0.1), 0.8, rg.uniform(0.35, 0.85))
	for x, y in spread(90, rg) * n:
		w = m * rg.uniform(0.004, 0.010)
		cv.put(dab(w * 1.6, w * 1.2, 0.4, rg, dry=0.0, blunt=2.0), x, y, cv.pick(x, y) * 0.5, 0.1, 0.9)
	# scratches, alone and in pairs
	for x, y in spread(60, rg) * n:
		th = rg.choice([-0.5, 0.35, 1.2]) + rg.normal(0, 0.25)
		L = m * rg.uniform(0.05, 0.24)
		for k in range(rg.integers(1, 3)):
			st = dab(L, m * rg.uniform(0.0030, 0.0055), th + rg.normal(0, 0.03), rg, bend=rg.uniform(-2, 2), dry=0.95)
			cv.put(st, x + rg.normal(0, 0.012) * m, y + rg.normal(0, 0.012) * m, tinted(0.80, 0.6) if rg.random() < 0.72 else col(0.26, 0.255, 0.25), None, 0.6)
	return cv


def cloth(scale=2):
	rg = np.random.default_rng(1111)
	cv = Canvas(512, 2.0, (0.38, 0.38, 0.38), scale)
	n, m = cv.n, cv.ppm
	k = 80
	cell = n / k
	# canvas: every thread goes over one and under the next. Some are thicker, some paler, all along their length
	tone_u, tone_v = rg.normal(0, 0.030, k), rg.normal(0, 0.030, k)
	wide_u, wide_v = rg.uniform(0.86, 1.10, k), rg.uniform(0.86, 1.10, k)
	kits = {}
	for hv in (0, 1):
		for w in range(4):
			kits[(hv, w)] = [dab(cell * 1.34, cell * (0.84 + 0.07 * w), hv * math.pi / 2, rg, bend=rg.uniform(-0.12, 0.12), dry=0.0, blunt=3.0) for i in range(6)]
	for hv in (0, 1):
		for j in range(k):
			for i in range(k):
				if (i + j) % 2 != hv:
					continue
				q = (tone_u[j] if hv == 0 else tone_v[i]) + rg.normal(0, 0.022)
				w = wide_u[j] if hv == 0 else wide_v[i]
				st = kits[(hv, int(np.clip((w - 0.86) / 0.06, 0, 3)))][rg.integers(6)]
				g = (st.t - 0.5) * 2.0
				c = (0.535 + q + st.s * 0.10 - 0.12 * g * g)[..., None] * col(1, 1, 1)
				cv.put(st, (i + 0.5) * cell + rg.normal(0, 0.35), (j + 0.5) * cell + rg.normal(0, 0.35), c, 0.5)
	# soft folds hanging down it, and the light on them
	yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
	w = xx * 6.0 + 0.30 * np.sin(TAU * (yy + 0.2)) + 0.45 * cloud(n, 0.32 * m, rg)
	fold = (np.sin(TAU * w) + 0.5 * np.sin(TAU * (2 * w + 0.3 + 0.3 * np.sin(TAU * yy)))) * (0.55 + 0.45 * smooth(-0.7, 0.8, cloud(n, 0.25 * m, rg)))
	for x, y in spread(900, rg) * n:
		k0 = float(fold[int(y) % n, int(x) % n])
		if abs(k0) < 0.16:
			continue
		st = dab(m * rg.uniform(0.14, 0.40), m * rg.uniform(0.020, 0.052), math.pi / 2 + rg.normal(0, 0.12), rg, bend=rg.uniform(-0.5, 0.5), dry=0.8)
		cv.put(st, x, y, col(0.80, 0.78, 0.74) if k0 > 0 else col(0.20, 0.21, 0.235), None, min(abs(k0), 1.0) * 0.17)
	# wear: rubbed pale patches, a few stains, loose ends
	worn = cloud(n, 0.16 * m, rg)
	for x, y in spread(520, rg) * n:
		q = float(worn[int(y) % n, int(x) % n])
		if abs(q) < 0.45:
			continue
		st = dab(m * rg.uniform(0.025, 0.07), m * rg.uniform(0.012, 0.026), rg.uniform(0, math.pi), rg, dry=0.9)
		cv.put(st, x, y, col(0.76, 0.755, 0.74) if q > 0 else col(0.27, 0.25, 0.22), None, 0.30)
	for x, y in spread(44, rg) * n:
		st = dab(m * rg.uniform(0.03, 0.08), m * 0.0055, rg.uniform(0, math.pi), rg, bend=rg.uniform(-2, 2), dry=0.7)
		cv.put(st, x, y, col(0.83, 0.82, 0.80), None, 0.7)
	return cv


# ---------- the painted sea ----------
def wavelet(L, W, th, rg, bend):
	# a crescent: thick in the middle, running out at both ends, sharp above and melting away below
	r, x, y, u, v = _grid(L * 1.05, W * 4.2 + abs(bend) * L * 0.9, th)
	un = u / (L * 0.5)
	v = v - bend * L * (un * un - 0.33) - _wobble(u, rg, W * 0.18, L * 0.9)
	k = np.clip(1.0 - un * un, 0.0, 1.0)
	up, down = W * 0.45 * k ** 0.9, W * 1.7 * k ** 1.3
	a = np.where(v < 0, np.clip((up + v) / 1.3 + 0.4, 0, 1), 1.0 - smooth(0.0, 1.0, v / np.maximum(down, 0.5)))
	a = a * (np.abs(un) < 1.0) * np.clip(k * 6.0, 0, 1)
	br = bristle(u, v, rg)
	run = smooth(0.55, 1.0, np.abs(un))
	a = a * smooth(run * 1.2 - 0.3, run * 1.2 + 0.15, br * 0.5 + 0.5)
	return Stamp(a, br * 0.4 - np.clip(v / W, -1, 1) * 0.4, np.clip(un * 0.5 + 0.5, 0, 1), k, r)


def waves(scale):
	# short strokes lying left to right, light above and dark below, on calm mid grey
	rg = np.random.default_rng(1212)
	cv = Canvas(1024, 4.0, (0.5, 0.5, 0.5), scale)
	n, m = cv.n, cv.ppm
	W1 = col(1, 1, 1)
	for x, y in spread(210, rg) * n:
		st = dab(m * rg.uniform(0.5, 1.1), m * rg.uniform(0.07, 0.17), rg.normal(0, 0.10), rg, bend=rg.uniform(-0.5, 0.5), dry=0.8)
		cv.put(st, x, y, (0.5 + np.clip(rg.normal(0, 0.075), -0.14, 0.14) + st.s[..., None] * 0.03) * W1, None, 0.7)
	for count, L0, L1, W0, W1_, lo, hi in ((420, 0.30, 0.62, 0.026, 0.050, 0.58, 0.72), (820, 0.15, 0.36, 0.016, 0.032, 0.60, 0.80), (420, 0.06, 0.17, 0.010, 0.018, 0.72, 0.98)):
		for x, y in spread(count, rg) * n:
			L, W = m * rg.uniform(L0, L1), m * rg.uniform(W0, W1_)
			th, b = rg.normal(0, 0.13), rg.uniform(0.02, 0.13) * (1 if rg.random() < 0.8 else -1)
			q = rg.uniform(lo, hi)
			under = wavelet(L * 0.96, W * 1.25, th, rg, b)
			cv.put(under, x + 0.05 * L, y + W * 1.25, (0.5 - (q - 0.5) * 0.85) * W1, None, 0.75)
			st = wavelet(L, W, th, rg, b)
			cv.put(st, x, y, tone(q * W1, st.s, 0.10), None, 0.92)
	return cv.rgb[..., 0]


def lace(scale):
	# foam: round holes of every size packed side by side, and the torn threads that are left between them.
	# The value falls slowly from the threads to the middle of each hole, so a game can choose how much foam it
	# wants: everything above 0.15 is white water with round holes, above 0.4 a net, above 0.65 only thin threads
	rg = np.random.default_rng(1313)
	n, m = 1024 * scale, 256 * scale
	wide = 1.35      # the holes are longer from left to right
	p, r = [], []
	for lo, hi, tries, gap in ((0.40, 0.46, 12, 0.93), (0.24, 0.34, 400, 0.93), (0.13, 0.22, 1500, 0.95), (0.07, 0.12, 5000, 1.0), (0.035, 0.06, 9000, 1.05)):
		for i in range(tries):
			q, k = rg.random(2) * 4.0, rg.uniform(lo, hi)
			if p:
				d = np.array(p) - q
				d -= np.round(d / 4.0) * 4.0
				if (np.hypot(d[:, 0] / wide, d[:, 1]) < (np.array(r) + k) * gap).any():
					continue
			p.append(q)
			r.append(k)
	p, r = np.array(p), np.array(r)
	yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / m
	wx = cloud(n, 0.20 * m, rg) * 0.024 + cloud(n, 0.08 * m, rg) * 0.008
	wy = cloud(n, 0.20 * m, rg) * 0.024 + cloud(n, 0.08 * m, rg) * 0.008
	xx, yy = xx + wx, yy + wy
	near = [np.full((n, n), 1e6, dtype=np.float32) for i in range(3)]      # the three nearest holes, measured from their rims
	who = [np.zeros((n, n), dtype=np.int32) for i in range(2)]
	for i in range(len(p)):
		k = (r[i] * 1.5 + 0.16) * m
		x0, y0 = int(p[i, 0] * m), int(p[i, 1] * m)
		ix, iy = np.arange(x0 - int(k * wide), x0 + int(k * wide) + 1), np.arange(y0 - int(k), y0 + int(k) + 1)
		w = np.ix_(iy % n, ix % n)
		dx, dy = xx[w] - p[i, 0], yy[w] - p[i, 1]
		dx, dy = (dx - np.round(dx / 4.0) * 4.0) / wide, dy - np.round(dy / 4.0) * 4.0
		d = (dx * dx + dy * dy - r[i] ** 2) / (2.0 * r[i])
		a, b, c = near[0][w], near[1][w], near[2][w]
		first, second, third = d < a, (d >= a) & (d < b), (d >= b) & (d < c)
		near[2][w] = np.where(first | second, b, np.where(third, d, c))
		near[1][w] = np.where(first, a, np.where(second, d, b))
		who[1][w] = np.where(first, who[0][w], np.where(second, i, who[1][w]))
		near[0][w] = np.where(first, d, a)
		who[0][w] = np.where(first, i, who[0][w])
	# 1 on a thread, 2 where three meet: that rounds off the corners of the holes
	edge = np.exp(-np.clip(near[1] - near[0], 0, 1) / 0.022) + np.exp(-np.clip(near[2] - near[0], 0, 1) / 0.022)
	body = np.clip(edge * 0.75 + smooth(-0.05, 0.0, near[0]) * 0.35, 0, 1.3)
	force = 0.35 + 0.65 * rank(cloud(n, 0.10 * m, rg))
	cv = Canvas(1024, 4.0, (0, 0, 0), scale)
	W1 = col(1, 1, 1)
	cv.rgb = blur(body * (0.36 + 0.14 * force), 0.004 * m)[..., None] * W1
	# the bright threads: torn arcs that follow the rims of the holes, swelling and thinning as they go
	for i in rg.permutation(len(p)):
		for k in range(rg.integers(1, 3) if r[i] < 0.12 else rg.integers(2, 5)):
			span = rg.uniform(0.7, 3.4)
			t = rg.uniform(0, TAU) + np.linspace(0, span, max(5, int(span * r[i] * 90)))
			cx, cy = (p[i, 0] + np.cos(t) * r[i] * wide) * m, (p[i, 1] + np.sin(t) * r[i]) * m
			ix, iy = cx.astype(int) % n, cy.astype(int) % n
			cx, cy = cx - wx[iy, ix] * m, cy - wy[iy, ix] * m
			ix, iy = cx.astype(int) % n, cy.astype(int) % n
			u = np.linspace(0, 1, len(t))
			swell = np.interp(u, np.linspace(0, 1, 12), rg.uniform(-0.30, 1.0, 12))
			half = (0.009 + 0.016 * force[iy, ix]) * np.sin(math.pi * np.clip(u, 0.02, 0.98)) ** 0.5 * swell
			half = np.where((near[0][iy, ix] < -0.018) & (who[0][iy, ix] != i), -0.004, half) * m
			if half.max() < 1.0:
				continue
			lo, d, side, tt = ribbon(np.stack([cx, cy], 1), half, 3.0 * scale)
			cv.lay(np.clip(d / (0.9 * scale) + 0.4, 0, 1) * 0.95, lo[0], lo[1], rg.uniform(0.74, 0.98) * W1)
	# loose bubbles and drops beside the threads
	thread = near[1] - near[0]
	by = np.argwhere((thread > 0.012) & (thread < 0.10))
	for y, x in by[rg.choice(len(by), 620, replace=False)]:
		w = m * (0.006 + 0.016 * rg.random() ** 2.4)
		cv.put(dab(w * rg.uniform(1.1, 2.0), w, rg.normal(0, 0.4), rg, dry=0.0, blunt=2.0), x, y, rg.uniform(0.60, 0.95) * W1, None, 0.92)
	return cv.rgb[..., 0]


def caustics(scale):
	# light bent by a choppy surface and gathered on the floor: every ray is followed and counted
	rg = np.random.default_rng(1414)
	n = 1024 * scale
	h = np.zeros((n, n), dtype=np.float32)
	yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
	for i in range(34):
		k = rg.uniform(4.5, 11.0)
		a = rg.uniform(0, TAU)
		kx, ky = round(k * math.cos(a)), round(k * math.sin(a))
		h += np.sin(TAU * (kx * xx + ky * yy) + rg.uniform(0, TAU)) / max(math.hypot(kx, ky), 1.0) ** 1.25
	gx, gy = grads(h * n)
	s = 0.0165 / gx.std()
	out = np.zeros(n * n)
	for ox in (0.0, 1 / 3, 2 / 3):
		for oy in (0.0, 1 / 3, 2 / 3):
			x = (np.arange(n)[None, :] + ox + gx * s * n) % n
			y = (np.arange(n)[:, None] + oy + gy * s * n) % n
			out += np.bincount((y.astype(int) % n * n + x.astype(int) % n).ravel(), minlength=n * n)
	c = blur((out.reshape(n, n) / 9.0).astype(np.float32), 0.8 * scale)
	c = np.clip(c / 4.2, 0, 1) ** 0.75
	# redrawn with the brush: short strokes along the bright web, and a soft glow round it
	cv = Canvas(1024, 4.0, (0, 0, 0), scale)
	W1 = col(1, 1, 1)
	cv.rgb = (blur(c, 5 * scale) * 0.55 + c * 0.45)[..., None] * W1
	g = blur(c, 2.0 * scale)
	xx_, yx_ = grads(blur(c, 3.0 * scale))
	jxx, jyy, jxy = blur(xx_ * xx_, 5 * scale), blur(yx_ * yx_, 5 * scale), blur(xx_ * yx_, 5 * scale)
	along = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + math.pi / 2
	m = cv.ppm
	kits = [Brushes(lambda th, L=L, W=W: dab(L * m, W * m, th, rg, bend=rg.uniform(-0.4, 0.4), dry=0.25), rg, 72, 4) for L, W in ((0.05, 0.012), (0.08, 0.018), (0.12, 0.024))]
	on = np.argwhere(g > np.percentile(g, 78))
	pick = on[rg.choice(len(on), 2600, replace=False)]
	for y, x in pick[np.argsort(g[pick[:, 0], pick[:, 1]])]:
		q = float(g[y, x])
		st = kits[int(np.clip(rg.normal(q * 2.6, 0.5), 0, 2))].get(float(along[y, x]) + rg.normal(0, 0.08) + (math.pi if rg.random() < 0.5 else 0), int(rg.integers(4)))
		cv.put(st, x, y, (min(q * 1.7, 1.0) + st.s[..., None] * 0.05) * W1, None, 0.40)
	return np.clip(blur(cv.rgb[..., 0], 0.0035 * m), 0, 1)


def ripple_height(scale):
	# fine ripples: rows of small crests from several directions, mostly lying left to right
	rg = np.random.default_rng(1515)
	n, m = 1024 * scale, 256 * scale
	h = np.zeros((n, n), dtype=np.float32)
	for wave, ang, k in ((0.36, 1.45, 1.0), (0.24, 1.85, 0.8), (0.16, 1.15, 0.55), (0.11, 1.60, 0.38), (0.075, 1.9, 0.2)):
		co, si = ripples(n, m, rg, wave, ang, 0.34, True)
		# crests sharper than the troughs, steeper on one side
		h += (co + 0.28 * co * np.abs(co) + 0.22 * si * co) * k
	return h


def do_water(sc):
	r = shrink(waves(sc), sc)
	r = r - blur(r, 90) + r.mean()
	r = np.clip(0.5 + (r - r.mean()) * 1.05, 0, 1)
	g = np.clip(shrink(lace(sc), sc), 0, 1)
	b = shrink(caustics(sc), sc)
	b = np.clip(b / np.percentile(b, 99.7), 0, 1)
	h = level(shrink(ripple_height(sc), sc), 0.1, 99.9)
	save("water", np.dstack([r + 0.5 - r.mean(), g, b, LOW + (1 - LOW) * h]))


def do_fleck(sc):
	# four masks of paint dabs, from broad to small, each spread evenly from 0 to 1. Cut off at any value they give
	# ragged edges made of whole dabs, so they serve to break up the border between two surfaces
	rg = np.random.default_rng(1616)
	out = []
	for size in (88, 44, 22, 12):
		cv = Canvas(512, 512.0, (0.5, 0.5, 0.5), sc)
		n = cv.n
		for rounds, k, op, own in ((3.0, 1.0, 0.95, 1.0), (2.6, 0.62, 0.90, 0.30), (2.0, 0.36, 0.80, 0.24)):
			s = size * k * sc
			# the broad dabs come in any tone; the smaller ones stay nearer to the tone they fall on
			for x, y in spread(int(rounds * (n / s) ** 2), rg, 6) * n:
				L = s * rg.uniform(0.95, 1.7)
				st = dab(L, L * rg.uniform(0.38, 0.66), rg.uniform(0, TAU), rg, bend=rg.uniform(-0.7, 0.7), dry=0.55)
				q = rg.random() if own == 1.0 else float(np.clip(cv.pick(x, y)[0] + rg.normal(0, own), 0, 1))
				cv.put(st, x, y, (q + (st.s[..., None] * 0.10 + (st.t[..., None] - 0.5) * 0.10)) * col(1, 1, 1), None, op)
		a = blur(cv.rgb[..., 0], max(size * 0.014, 0.55) * sc)
		out.append(rank(shrink(a - blur(a, size * 1.5 * sc) * 0.9, sc)))
	out[3] = LOW + (1 - LOW) * out[3]
	save("fleck", np.dstack(out))


def do_rock(sc):
	cv = rock(sc)
	rgb, h = glaze(shrink(even(cv.rgb, 0.55 * cv.ppm, 0.75), sc) * col(1.02, 1.0, 0.975), 1.20, 0.012), shrink(cv.h, sc)
	h = level(h, 0.2, 99.8)
	save("rock", with_height(rgb, h))
	# the cracks are left almost flat here: they are painted dark, and a lit wall on each side would turn them into ribs
	save("rock_n", normal_map(blur(np.maximum(h, np.median(h) - 0.07), 1.0), 4.0, 0.075))


def do_moss(sc):
	cv = moss(sc)
	rgb, h = shrink(even(cv.rgb, 0.5 * cv.ppm, 0.8), sc), shrink(cv.h, sc)
	h = level(h, 1.0, 99.8)
	save("moss", with_height(rgb, h))
	save("moss_n", normal_map(blur(h, 1.5), 4.0, 0.055))


def do_grass(sc):
	cv = grass(sc)
	rgb, h = shrink(even(cv.rgb, 0.5 * cv.ppm, 0.8), sc), shrink(cv.h, sc)
	save("grass", with_height(rgb, level(h, 1.0, 99.8)))


def do_sand(sc):
	cv = sand(sc)
	rgb, h = shrink(even(cv.rgb, 0.5 * cv.ppm, 0.85), sc), shrink(cv.h, sc)
	save("sand", with_height(rgb, level(h, 0.3, 99.9)))


def do_earth(sc):
	cv = earth(sc)
	rgb, h = shrink(even(cv.rgb, 0.5 * cv.ppm, 0.85), sc), shrink(cv.h, sc)
	save("earth", with_height(rgb, level(h, 0.3, 99.9)))


def do_mud(sc):
	cv = mud(sc)
	rgb, h = shrink(even(cv.rgb, 0.8 * cv.ppm, 0.6), sc), shrink(cv.h, sc)
	save("mud", with_height(rgb, level(h, 0.0, 99.9)))


def do_bed(sc):
	cv = bed(sc)
	rgb, h = shrink(even(cv.rgb, 0.9 * cv.ppm, 0.5), sc), shrink(cv.h, sc)
	save("bed", with_height(rgb, level(h, 0.3, 99.9)))


def half(rgb):
	# bring every channel to an average of exactly 0.5, also after rounding to 8 bits
	out = np.empty(rgb.shape, dtype=np.uint8)
	for i in range(3):
		lo, hi = -0.5, 0.5
		for k in range(40):
			mid = (lo + hi) / 2
			b = np.floor(np.clip(rgb[..., i] + mid, 0, 1) * 255.0 + 0.5)
			lo, hi = (mid, hi) if b.mean() < 127.5 else (lo, mid)
		out[..., i] = b
		# the last few steps by hand, one pixel here and there
		gap = int(round(127.5 * b.size - b.sum()))
		at = np.random.default_rng(5).choice(b.size, abs(gap), replace=False)
		ch = out[..., i].ravel()
		ch[at] = np.clip(ch[at].astype(int) + np.sign(gap), 0, 255)
		out[..., i] = ch.reshape(b.shape)
	return out / 255.0


def do_tint(name, paint, s, k, more=1.0):
	# s, k: how wide and how strongly slow changes are taken out; more = extra contrast at the end
	def job(sc):
		cv = paint(sc)
		a = shrink(even(np.clip(cv.rgb, 0.02, 1.0), s * cv.ppm, k, 0.7), sc)
		save(name, half((a - a.mean((0, 1))) * more + 0.5))
	return job


JOBS = {"rock": do_rock, "moss": do_moss, "grass": do_grass, "sand": do_sand, "earth": do_earth, "mud": do_mud, "bed": do_bed,
	"stone": do_tint("stone", stone, 0.30, 0.85, 1.5), "wood": do_tint("wood", wood, 0.35, 0.8), "metal": do_tint("metal", metal, 0.30, 0.7),
	"cloth": do_tint("cloth", cloth, 0.45, 0.6), "water": do_water, "fleck": do_fleck}

# ---------- the overview picture ----------
def preview():
	# every texture side by side, tiled at the size the game shows it: 45 pixels per metre, and on the right
	# of each panel 80 pixels per metre, as seen from close up
	W, H, CUT = 470, 300, 300

	def read(name):
		return np.asarray(Image.open(os.path.join(OUT, "l_%s.png" % name))).astype(np.float32) / 255.0

	def tiled(a, px, w, h):
		big = Image.fromarray((np.clip(np.tile(a, (3, 3, 1)), 0, 1) * 255.0 + 0.5).astype(np.uint8))
		b = np.asarray(big.resize((px * 3, px * 3), Image.LANCZOS))[px:px * 2, px:px * 2]
		return np.tile(b, (h // px + 1, w // px + 1, 1))[:h, :w]

	def panel(a, metres):
		left, right = tiled(a, int(45 * metres), CUT, H), tiled(a, int(80 * metres), W - CUT - 3, H)
		return np.hstack([left, np.full((H, 3, 3), 20, np.uint8), right])

	def tint(name, base):
		light = np.array(base) ** 2.2 * read(name)[..., :3] * 2.0
		return np.clip(light, 0, 1) ** (1 / 2.2)

	def four(a, metres):
		w, h = W // 2 - 1, H // 2 - 1
		q = [tiled(np.repeat(a[..., i:i + 1], 3, 2), int(80 * metres), w, h) for i in range(4)]
		gap, bar = np.full((h, 2, 3), 20, np.uint8), np.full((2, W, 3), 20, np.uint8)
		return np.vstack([np.hstack([q[0], gap, q[1]]), bar, np.hstack([q[2], gap, q[3]])])

	def sea():
		# the four pictures of l_water put to use: open water on the left, foam and a bright floor on the right
		px = 320
		w = np.asarray(Image.fromarray(tiled(read("water")[..., :3], px, W, H)))
		w = w.astype(np.float32) / 255.0
		d = np.linspace(0, 1, W)[None, :, None]
		c = mix(col(0.02, 0.27, 0.32), col(0.07, 0.55, 0.53), smooth(0.2, 0.9, d))
		c = c * (1.0 + (w[..., 0:1] - 0.5) * 1.1) + w[..., 2:3] * smooth(0.35, 0.9, d) * 0.22
		k = smooth(0.0, 0.12, w[..., 1:2] - mix(0.95, 0.10, smooth(0.30, 1.0, d)))
		return (np.clip(mix(c, col(0.90, 0.96, 0.95), k), 0, 1) * 255).astype(np.uint8)

	plain = [("rock", 4.0), ("moss", 4.0), ("grass", 4.0), ("sand", 4.0), ("earth", 4.0), ("mud", 4.0), ("bed", 4.0)]
	shows = [("l_" + n, panel(read(n)[..., :3], k)) for n, k in plain]
	shows += [("l_stone on a kerb colour", panel(tint("stone", (0.90, 0.76, 0.60)), 2.0)), ("l_wood on a plank colour", panel(tint("wood", (0.52, 0.36, 0.23)), 2.0)),
		("l_metal on brass", panel(tint("metal", (0.76, 0.54, 0.24)), 2.0)), ("l_cloth on canvas", panel(tint("cloth", (0.84, 0.77, 0.62)), 2.0)),
		("l_water in use", sea()), ("l_water: waves, foam, light, height", four(read("water"), 4.0)), ("l_fleck: four sizes of dabs", four(read("fleck"), 4.0)),
		("l_rock_n and l_moss_n", np.hstack([tiled(read("rock_n"), 180, W // 2, H), tiled(read("moss_n"), 180, W - W // 2, H)]))]
	over = Image.new("RGB", (5 * (W + 10) + 10, 3 * (H + 34) + 10), (24, 26, 28))
	pen, font = ImageDraw.Draw(over), ImageFont.load_default(17)
	for i, (name, a) in enumerate(shows):
		x, y = 10 + (i % 5) * (W + 10), 10 + (i // 5) * (H + 34)
		pen.text((x + 2, y), name, fill=(226, 220, 205), font=font)
		over.paste(Image.fromarray(a), (x, y + 24))
	over.save(os.path.join(ROOT, "preview", "textures.png"), optimize=True)


if __name__ == "__main__":
	args = [a for a in sys.argv[1:] if a != "--"]
	sc = 1 if "quick" in args else 2
	names = [a for a in args if a in JOBS]
	if not names and "preview" not in args:
		names = list(JOBS)
		args.append("preview")
	for nm in names:
		t0 = time.time()
		JOBS[nm](sc)
		print("%-8s %5.1f s" % (nm, time.time() - t0), flush=True)
	if "preview" in args:
		preview()
