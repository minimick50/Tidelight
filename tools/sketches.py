"""The drawings in the sketchbook (art/sketch): each is a picture taken in the game, drawn over in ink and wash.
  python3 tools/sketches.py steps reef [id ...]          what the shooter has to do to take the pictures of an island (they go to <pictures>/raw_<id>.png)
  python3 tools/sketches.py draw <pictures> [id ...]     from those to art/sketch/<id>.webp
The views come from the sights in scripts/explore/places.gd: what she looks at, and from how far."""
import re, sys, os, glob, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOM = (62.0, 2.0, -1.0)
W, H = 420, 280
# from which side, where the usual one (a little to the right, above, in front) has something in the way
SIDE = {"garden_s2": (0.9, 0.62, 0.45), "stair_s1": (-0.45, 0.42, 1.0), "stair_s2": (0.62, 0.36, 0.8), "stair_s3": (1.0, 0.42, 0.35), "theatre_s4": (-0.9, 0.5, 0.7), "moon_s4": (0.1, 0.34, 1.0)}


def sights():
	s = open(os.path.join(ROOT, "scripts/explore/places.gd")).read()
	n = r"(-?[\d.]+)"
	out = {}
	for m in re.finditer(r'\["(\w+)", Vector2\(%s, %s\), Vector3\(%s, %s, %s\), %s, "([^"]+)", "([^"]*)"(, true)?\]' % ((n,) * 6), s):
		g = m.groups()
		out[g[0]] = {"look": [float(x) for x in g[3:6]], "far": float(g[6]), "title": g[7], "room": bool(g[9])}
	return out


def steps(isle, only=()):
	level = open(os.path.join(ROOT, "scripts/explore/levels.gd")).read()
	day = int(re.search(r'\n\t"%s": \{.*?"from_day": (\d+)' % isle, level, re.S).group(1)) + 2
	key = {"moonwell": "moon", "stormhead": "storm"}.get(isle, isle)
	S = {k: v for k, v in sights().items() if k.startswith(key + "_s") and (not only or k in only)}
	o = "size=0.75;isle=%s,%d;bars=off;hud=off;hide=ExpHazard;follow=none;tday=0.5;lit=all;bare;wait=0.6" % (isle, day)
	for k, v in S.items():
		if v["room"]:
			o += ";door;shut;bars=off;hud=off;bare;wait=0.5"
		x, y, z = [a + (b if v["room"] else 0) for a, b in zip(v["look"], ROOM)]
		d = (0.30, 0.46, 1.0) if not v["room"] else (0.10, 0.62, 1.0)
		d = SIDE.get(k, d)
		L = math.sqrt(sum(q * q for q in d))
		e = [c + q / L * v["far"] for c, q in zip((x, y, z), d)]
		o += ";eye=%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,46;wait=0.2;snap=raw_%s" % (*e, x, y, z, k)
	return o


def draw(src, dst, seed):
	import numpy as np
	from PIL import Image, ImageFilter
	from scipy import ndimage as nd
	r = np.random.default_rng(seed)
	im = Image.open(src).convert("RGB")
	w, h = im.size
	cw = min(w, int(h * W / H))
	im = im.crop(((w - cw) // 2, (h - int(cw * H / W)) // 2, (w + cw) // 2, (h + int(cw * H / W)) // 2)).resize((W * 2, H * 2), Image.LANCZOS)
	a = np.asarray(im).astype(np.float32) / 255
	hh, ww = a.shape[:2]
	def field(size, amp=1.0):
		f = nd.gaussian_filter(r.standard_normal((hh // 4 + 1, ww // 4 + 1)), size / 4)
		f = nd.zoom(f, 4, order=1)[:hh, :ww]
		return f / (np.abs(f).max() + 1e-6) * amp
	# an unsteady hand
	yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
	dx, dy = field(26, 2.6), field(26, 2.6)
	a = np.stack([nd.map_coordinates(a[..., c], [yy + dy, xx + dx], order=1, mode="nearest") for c in range(3)], -1)
	g = a @ np.array([0.30, 0.59, 0.11], np.float32)
	g = np.clip(g / max(0.25, np.percentile(g, 97)), 0, 1) ** 0.75
	# ink: where light meets dark
	fine = nd.gaussian_filter(g, 1.0) - 0.98 * nd.gaussian_filter(g, 2.1)
	line = 1 / (1 + np.exp((fine + 0.004) * 260))
	wide = nd.gaussian_filter(g, 2.2) - 0.98 * nd.gaussian_filter(g, 4.6)
	line = np.maximum(line * 0.95, 1 / (1 + np.exp((wide + 0.020) * 150)) * 0.80)
	line *= 0.72 + 0.28 * (field(2.2) > -0.35)
	# hatching in the shade
	s = nd.gaussian_filter(g, 5)
	h1 = (np.sin((xx + yy * 0.85 + field(40, 5)) * 1.05) > 0.45) & (s < 0.34)
	h2 = (np.sin((xx - yy * 0.70 + field(40, 5)) * 1.05) > 0.55) & (s < 0.17)
	hatch = nd.gaussian_filter((h1 * 0.42 + h2 * 0.34).astype(np.float32), 0.6)
	# wash: few colours, thin, and running a little over the lines
	c = nd.median_filter(a, size=(9, 9, 1))
	c = nd.gaussian_filter(c, (3.0, 3.0, 0))
	m = c.mean(-1, keepdims=True)
	c = m + (c - m) * 1.25
	c = np.clip(c / max(0.3, np.percentile(c, 98)), 0, 1) ** 0.62
	c = np.round(c * 7) / 7 * 0.5 + c * 0.5
	paper = np.array([0.955, 0.915, 0.815], np.float32) + field(1.2, 0.018)[..., None] + field(30, 0.018)[..., None]
	k = 0.70 + field(18, 0.16)
	edge = np.minimum(np.minimum(xx, ww - xx), np.minimum(yy, hh - yy)) + field(16, 26)
	k = np.clip(k, 0.35, 0.92) * np.clip((edge - 16) / 14, 0, 1)
	rim = np.exp(-((edge - 27) / 4.0) ** 2) * 0.10
	wash = 1 - (1 - c) * np.array([1.0, 0.97, 0.90], np.float32)
	out = paper * (1 - k[..., None]) + paper * wash * k[..., None]
	out *= 1 - rim[..., None] * (k[..., None] > 0.02)
	inkmask = np.clip((edge - 8) / 16, 0, 1)
	i = np.clip(np.maximum(line, hatch) * inkmask, 0, 0.94)[..., None]
	ink = np.array([0.17, 0.115, 0.075], np.float32)
	out = out * (1 - i) + ink * i
	Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.0, 60, 2)).save(dst, "WEBP", quality=74, method=6)


if __name__ == "__main__":
	if sys.argv[1] == "steps":
		print(steps(sys.argv[2], sys.argv[3:]))
	else:
		os.makedirs(os.path.join(ROOT, "art/sketch"), exist_ok=True)
		want = sys.argv[3:] or [os.path.basename(f)[4:-4] for f in sorted(glob.glob(os.path.join(sys.argv[2], "raw_*.png")))]
		from multiprocessing import Pool
		jobs = [(os.path.join(sys.argv[2], "raw_%s.png" % k), os.path.join(ROOT, "art/sketch/%s.webp" % k), sum(map(ord, k))) for k in want]
		with Pool(4) as p:
			p.starmap(draw, jobs)
		for _, f, _ in jobs:
			open(f + ".import", "w").write('[remap]\n\nimporter="keep"\n')
		print(len(jobs), "drawn,", sum(os.path.getsize(f) for _, f, _ in jobs) // 1024, "KB")
