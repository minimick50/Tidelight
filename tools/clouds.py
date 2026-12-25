"""The clouds over the parts of the map nobody has been to (art/tex/clouds.webp): four heaps of cloud, two by two, billows upon billows. What is kept is not their
colour but their shape, so that the sun, the dusk and the moon can light them (shaders/cloudbank3d.gdshader): red and green are which way the surface faces,
blue is how deep in a crease it is, alpha how much cloud there is.
  python3 tools/clouds.py"""
import numpy as np, os, sys
from PIL import Image
from scipy import ndimage as nd
W, H, K = 640, 400, 2           # one heap, and how much finer it is worked out than kept

def noise(r, cells, w, h):
	g = r.standard_normal((cells + 3, int(cells * w / h) + 3))
	return nd.zoom(g, (h / cells, w / cells), order=3)[:h, :w]

def billows(r, cells, u, v):
	"""1 in the middle of a billow and less towards its edge, for points (u, v) in heights of the picture: how near the nearest of many scattered places is"""
	n = int(cells * 3.2) + 6; m = int(cells) + 7
	jx, jy = r.uniform(0.08, 0.92, (m, n)), r.uniform(0.08, 0.92, (m, n))
	fu, fv = u * cells + 2.5, v * cells + 2.5
	iu, iv = np.floor(fu).astype(int), np.floor(fv).astype(int)
	best = np.full(u.shape, 9.0, np.float32)
	for dy in (-1, 0, 1):
		for dx in (-1, 0, 1):
			cu, cv = np.clip(iu + dx, 0, n - 1), np.clip(iv + dy, 0, m - 1)
			d = (fu - iu - dx - jx[cv, cu]) ** 2 + (fv - iv - dy - jy[cv, cu]) ** 2
			# not quite the nearest: where two are as near as one another they run together
			best = -np.logaddexp(-best * 16.0, -d * 16.0) / 16.0
	return 1.0 - np.clip(best, 0, 1.4)

def heap(seed):
	r = np.random.default_rng(seed)
	w, h = W * K, H * K
	y, x = np.mgrid[0:h, 0:w].astype(np.float32) / h                 # 1.6 wide, 1 high; y down
	warp = [noise(r, 3, w, h) * 0.018 + noise(r, 7, w, h) * 0.006 for k in range(2)]
	u, v = x + warp[0], y + warp[1]
	# a low, wide mound, uneven along the top
	mound = np.full(x.shape, -9.0, np.float32)
	for k in range(6):
		px = 0.42 + 0.152 * k + r.uniform(-0.05, 0.05); py = 0.58 - r.uniform(0.0, 0.12) * (1.2 - abs(px - 0.8)); s = r.uniform(0.30, 0.38) * (1.15 - 0.80 * abs(px - 0.8))
		mound = np.logaddexp(mound * 7, (1 - np.hypot((x - px) * 0.92, (y - py) * 1.05) / s) * 7) / 7
	b = sum(billows(r, c, u, v) * m for c, m in ((2.5, 0.62), (5.6, 0.26), (12, 0.09), (27, 0.03)))
	thick = mound * 1.05 + (b - 0.70) * 1.75
	body = np.clip(thick, 0, None)
	body = body / (1 + body * 0.45)                                    # it does not go on rising for ever
	body = nd.gaussian_filter(body, 2.2 * K)
	gy, gx = np.gradient(body, 1.0 / h)
	n = np.stack([-gx, -gy, np.full_like(gx, 3.0)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
	crease = np.clip(0.5 + (nd.gaussian_filter(body, 20 * K) - body) * 2.4, 0, 1)
	alpha = np.clip((thick + noise(r, 26, w, h) * 0.035) / 0.30, 0, 1)
	alpha = alpha * alpha * (3 - 2 * alpha)
	alpha *= np.clip(np.minimum(np.minimum(x, 1.6 - x), np.minimum(y, 1 - y)) / 0.07, 0, 1)
	out = np.stack([n[..., 0] * 0.5 + 0.5, -n[..., 1] * 0.5 + 0.5, crease, alpha], -1)
	return out.reshape(H, K, W, K, 4).mean((1, 3))

s = [heap(k) for k in (4, 17, 29, 52)]
sheet = np.concatenate([np.concatenate(s[:2], 1), np.concatenate(s[2:], 1)], 0)
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art/tex/clouds.webp")
Image.fromarray((np.clip(sheet, 0, 1) * 255).round().astype(np.uint8), "RGBA").save(p, "WEBP", quality=94, method=6, exact=True)
open(p + ".import", "w").write('[remap]\n\nimporter="keep"\n')
print(os.path.getsize(p), "bytes", sheet.shape)
if len(sys.argv) > 1:
	q = np.array(Image.open(p)).astype(np.float32) / 255
	N = q[..., :2] * 2 - 1; z = np.sqrt(np.maximum(0, 1 - (N ** 2).sum(-1)))
	l = np.clip(N[..., 0] * -0.52 + N[..., 1] * 0.62 + z * 0.58, 0, 1) * (1.15 - 0.6 * q[..., 2])
	c = np.array([0.42, 0.50, 0.64]) * (1 - l[..., None]) + np.array([1.0, 0.98, 0.94]) * l[..., None]
	b = np.array([0.05, 0.28, 0.38])
	Image.fromarray((np.clip(b * (1 - q[..., 3:]) + c * q[..., 3:], 0, 1) * 255).astype(np.uint8)).save(sys.argv[1])
