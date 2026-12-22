"""Makes the sounds of Old Wen, the creatures with names, coins and the seal: python3 tools/sounds.py  -> audio/sfx_*.ogg (needs numpy and ffmpeg)"""
import numpy as np, subprocess, wave, os, sys
SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio")
R = np.random.default_rng(7)
T = lambda d: np.arange(int(SR * d)) / SR

def env(n, a, d, s=0.0, curve=4.0):
	t = np.arange(n) / SR
	up = np.clip(t / max(a, 1e-4), 0, 1)
	return up * (s + (1 - s) * np.exp(-np.maximum(0, t - a) * curve / d))

def low(x, f, q=2):
	for _ in range(q):
		k = np.exp(-2 * np.pi * np.broadcast_to(f, x.shape) / SR)
		y = np.zeros_like(x); s = 0.0
		for i in range(len(x)):
			s = s * k[i] + x[i] * (1 - k[i]); y[i] = s
		x = y
	return x

def tone(f, t, harm, vib=0.0, vr=5.0):
	f = np.broadcast_to(f, t.shape) * (1 + vib * np.sin(2 * np.pi * vr * t))
	ph = 2 * np.pi * np.cumsum(f) / SR
	return sum(a * np.sin(ph * (k + 1)) for k, a in enumerate(harm))

def room(x, tail=0.5, amt=0.25):
	n = int(SR * tail)
	ir = R.normal(size=n) * np.exp(-np.arange(n) / SR * 7 / tail)
	ir = low(ir, 3200.0, 1)
	N = len(x) + n
	w = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)
	w /= max(1e-9, np.abs(w).max())
	y = np.zeros(N); y[:len(x)] = x
	return y + w * amt * np.abs(x).max()

def save(name, x, peak=0.8):
	x = x - x.mean()
	x = x / np.abs(x).max() * peak
	n = int(SR * 0.03)
	x[-n:] *= np.linspace(1, 0, n)
	x[:64] *= np.linspace(0, 1, 64)
	p = "/tmp/_%s.wav" % name
	with wave.open(p, "wb") as w:
		w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
		w.writeframes((x * 32767).astype(np.int16).tobytes())
	subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-c:a", "libvorbis", "-q:a", "4", os.path.join(OUT, "sfx_%s.ogg" % name)], check=True)
	os.remove(p)
	print(name, "%.2fs" % (len(x) / SR))

# Wen's horn: two warm notes blown through a shell, the second a fourth up
def horn():
	out = np.zeros(int(SR * 2.2))
	for at, d, f in ((0.0, 0.62, 174.6), (0.72, 1.15, 233.1)):
		t = T(d)
		glide = f * (1 - 0.10 * np.exp(-t * 16))
		x = tone(glide, t, [1, .72, .50, .34, .2, .12, .07], 0.006, 5.2)
		x += 0.05 * R.normal(size=len(t))
		e = np.clip(t / 0.07, 0, 1) * np.clip((d - t) / 0.16, 0, 1)
		x = low(x * e, 700 + 900 * e, 1)
		i = int(at * SR); out[i:i + len(x)] += x
	save("horn", room(out, 0.9, 0.32), 0.7)

# coins into a purse
def coins():
	out = np.zeros(int(SR * 0.75))
	for k in range(7):
		at = 0.02 + 0.055 * k + R.uniform(0, 0.03)
		t = T(0.30)
		f = R.uniform(3100, 5200)
		x = sum(a * np.sin(2 * np.pi * f * m * t + R.uniform(0, 6)) * np.exp(-t * dd) for m, a, dd in ((1, 1, 20), (1.51, .6, 28), (2.23, .4, 38), (3.1, .2, 50)))
		i = int(at * SR); out[i:i + len(x)] += x * R.uniform(0.4, 1.0)
	save("coins", room(out, 0.25, 0.12), 0.55)

# something with a name comes out of the sea: a low groan with rattling shell
def roar():
	t = T(2.1)
	f = 62 + 26 * np.exp(-((t - 0.55) / 0.35) ** 2) - 9 * t
	x = tone(f, t, [1, .9, .75, .6, .5, .38, .3, .22, .16, .1], 0.02, 7)
	x *= 0.72 + 0.28 * np.sign(np.sin(2 * np.pi * 23 * t + 3 * np.sin(t * 5)))
	x += low(R.normal(size=len(t)), 420.0, 1) * 2.2
	e = np.clip(t / 0.28, 0, 1) * np.clip((2.1 - t) / 1.1, 0, 1) ** 1.3
	x = low(x * e, 260 + 620 * e, 1)
	for k in range(26):
		at = 0.15 + 1.4 * R.random() ** 1.2
		n = T(0.03)
		c = R.normal(size=len(n)) * np.exp(-n * 220) * 0.16
		i = int(at * SR); x[i:i + len(c)] += c
	save("roar", room(x, 1.1, 0.35), 0.8)

# the seal, and the pup: a bark, and a small cross one
def bark(name, f0, n):
	out = np.zeros(int(SR * (0.24 * n + 0.25)))
	for k in range(n):
		t = T(0.19)
		f = f0 * (1 + 0.55 * np.exp(-((t - 0.05) / 0.035) ** 2)) * (1 + 0.06 * (k % 2))
		x = tone(f, t, [.6, 1, .85, .6, .42, .26, .15, .09], 0.03, 38)
		x += 0.35 * low(R.normal(size=len(t)), 1800.0, 1)
		e = np.clip(t / 0.015, 0, 1) * np.clip((0.19 - t) / 0.10, 0, 1)
		x = low(x * e, 600 + 1900 * e, 1)
		i = int((0.02 + 0.23 * k) * SR); out[i:i + len(x)] += x
	save(name, room(out, 0.3, 0.12), 0.6)

# a letter: a cork coming out
def cork():
	t = T(0.32)
	sq = tone(520 + 700 * t / 0.12, t, [1, .3], 0.02, 60) * np.clip(t / 0.02, 0, 1) * (t < 0.12) * 0.16
	p = np.maximum(0, t - 0.125)
	pop = np.sin(2 * np.pi * (300 + 520 * p / 0.05) * p) * np.exp(-p * 42) * (t >= 0.125)
	save("cork", room(sq + pop, 0.18, 0.12), 0.65)

ALL = {"horn": horn, "coins": coins, "roar": roar, "seal": lambda: bark("seal", 205, 3), "pup": lambda: bark("pup", 395, 2), "cork": cork}
if __name__ == "__main__":
	for k in sys.argv[1:] or ALL:
		ALL[k]()
