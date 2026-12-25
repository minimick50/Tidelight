"""The smoke and steam of every puff in the game (art/tex/smoke.webp): four little clouds in a square, two by two, lit from above on the left.
  python3 tools/smoke.py"""
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd
N = 128
def cloud(seed):
	r = np.random.default_rng(seed)
	y, x = np.mgrid[0:N * 2, 0:N * 2].astype(np.float32) / N - 1.0
	high = np.full(x.shape, -9.0, np.float32)
	thick = np.zeros(x.shape, np.float32)
	for k in range(26):
		a, d = r.uniform(0, 2 * np.pi), 0.62 * np.sqrt(r.uniform(0, 1))
		s = r.uniform(0.24, 0.44) * (1.15 - 0.55 * d / 0.62)
		q = 1 - ((x - np.cos(a) * d) ** 2 + (y - np.sin(a) * d * 0.9) ** 2) / s ** 2
		h = np.where(q > 0, np.sqrt(np.maximum(q, 0)) * s + r.uniform(0, 0.16), -9.0)
		high = np.maximum(high, h)
		thick += np.maximum(q, 0) ** 1.2 * 0.55
	f = sum(nd.zoom(r.standard_normal((n, n)), 2 * N / n, order=3)[:2 * N, :2 * N] / k for n, k in ((8, 1), (16, 2), (32, 4)))
	f = f / np.abs(f).max()
	body = np.where(high > -5, high, 0) + f * 0.05
	body = nd.gaussian_filter(body, 3.0)
	gy, gx = np.gradient(body * N)
	n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
	light = np.clip(n @ (np.array([-0.45, -0.72, 0.53]) / np.linalg.norm([-0.45, -0.72, 0.53])), 0, 1)
	shade = 0.60 + 0.40 * light ** 0.8
	alpha = np.clip(nd.gaussian_filter(np.clip(thick + f * 0.30 * (thick > 0.02), 0, 1), 2.6) * 1.12, 0, 1) ** 1.15
	alpha *= np.clip((1.0 - np.hypot(x, y)) / 0.16, 0, 1)
	out = np.stack([shade, shade, shade, alpha], -1)
	return out.reshape(N, 2, N, 2, 4).mean((1, 3))
sheet = np.concatenate([np.concatenate([cloud(5), cloud(11)], 1), np.concatenate([cloud(23), cloud(42)], 1)], 0)
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art/tex/smoke.webp")
Image.fromarray((np.clip(sheet, 0, 1) * 255).round().astype(np.uint8), "RGBA").save(p, "WEBP", quality=92, method=6)
print(os.path.getsize(p), "bytes")
