"""Makes the sounds of Old Wen, the creatures with names, coins, the seal, and the guns, fire, nets and ships of chapter 2, the wind and wings of chapter 3, and the bell, water and glass of chapter 4: python3 tools/sounds.py  -> audio/sfx_*.ogg (needs numpy and ffmpeg)"""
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

# ---------- chapter 2: guns, fire, nets and ships ----------
def boom(name, f0, d, crack, grit, tail, peak=0.85):
	"""a heavy gun: a falling thump, a crack on top and the echo off the water"""
	t = T(d)
	f = f0 * (0.38 + 0.62 * np.exp(-t * 9))
	x = tone(f, t, [1, .45, .2]) * np.exp(-t * 5.2 / d)
	n = low(R.normal(size=len(t)), 300 + 2600 * np.exp(-t * 14), 1)
	x += grit * n * np.exp(-t * 7.0 / d) * 3.0
	x += crack * R.normal(size=len(t)) * np.exp(-t * 90)
	save(name, room(np.tanh(x * 1.6), tail, 0.35), peak)

def broadside():
	out = np.zeros(int(SR * 1.5))
	for at in (0.0, 0.10, 0.23, 0.31):
		d = 0.75
		t = T(d)
		f = R.uniform(70, 95) * (0.4 + 0.6 * np.exp(-t * 9))
		x = tone(f, t, [1, .5, .22]) * np.exp(-t * 6) + 1.9 * low(R.normal(size=len(t)), 250 + 2200 * np.exp(-t * 16), 1) * np.exp(-t * 8) + 0.5 * R.normal(size=len(t)) * np.exp(-t * 100)
		i = int(at * SR); out[i:i + len(x)] += x * R.uniform(0.7, 1.0)
	save("broadside", room(np.tanh(out * 1.3), 1.4, 0.45), 0.85)

def hiss(name, d, lo, hi, a, bubbles=0, crackle=0):
	t = T(d)
	e = np.clip(t / a, 0, 1) * np.clip((d - t) / (d * 0.6), 0, 1) ** 1.4
	n = R.normal(size=len(t))
	x = (low(n, hi, 1) - low(n, lo, 1)) * e
	for k in range(bubbles):
		at = d * 0.8 * R.random(); u = T(0.05)
		b = np.sin(2 * np.pi * (R.uniform(380, 900) + 5000 * u) * u) * np.exp(-u * 60) * 0.12
		i = int(at * SR); x[i:i + len(b)] += b
	for k in range(crackle):
		at = d * 0.9 * R.random(); u = T(0.012)
		b = R.normal(size=len(u)) * np.exp(-u * 420) * R.uniform(0.2, 0.6)
		i = int(at * SR); x[i:i + len(b)] += b
	save(name, room(x, 0.35, 0.15), 0.6)

def whip():
	t = T(0.5)
	sweep = 500 + 5200 * np.exp(-((t - 0.10) / 0.06) ** 2)
	x = low(R.normal(size=len(t)), sweep, 2) * np.exp(-((t - 0.12) / 0.07) ** 2) * 3
	for k in range(5):
		u = T(0.09); at = 0.20 + 0.025 * k
		b = np.sin(2 * np.pi * R.uniform(1500, 2600) * u) * np.exp(-u * 45) * 0.22
		i = int(at * SR); x[i:i + len(b)] += b
	save("net", room(x, 0.25, 0.15), 0.6)

def toss():
	t = T(0.38)
	x = low(R.normal(size=len(t)), 350 + 1500 * np.sin(np.pi * np.clip(t / 0.38, 0, 1)), 2) * np.sin(np.pi * t / 0.38) ** 2
	save("throw", room(x, 0.15, 0.1), 0.45)

def fuse():
	d = 1.5
	t = T(d)
	n = R.normal(size=len(t))
	x = (low(n, 7000, 1) - low(n, 2200, 1)) * (0.25 + 0.75 * t / d)
	beep = np.sin(2 * np.pi * (330 + 320 * (t / d) ** 2) * t) * (np.sin(2 * np.pi * (4 + 9 * (t / d) ** 2) * t) > 0) * 0.35
	save("fuse", room(low(x + beep, 5000, 1), 0.2, 0.12), 0.55)

def burst():
	t = T(0.9)
	x = tone(150 * (0.3 + 0.7 * np.exp(-t * 8)), t, [1, .6, .3, .2]) * np.exp(-t * 6)
	x += 2.2 * low(R.normal(size=len(t)), 500 + 5000 * np.exp(-t * 10), 1) * np.exp(-t * 7)
	for k in range(9):
		u = T(0.35); f = R.uniform(1200, 3400); at = 0.03 + 0.3 * R.random()
		b = np.sin(2 * np.pi * f * u) * np.exp(-u * 16) * 0.16
		i = int(at * SR); x[i:i + len(b)] += b[:len(x) - i]
	save("burst", room(np.tanh(x), 0.9, 0.35), 0.8)

def thud():
	t = T(0.5)
	x = tone(92 * (0.5 + 0.5 * np.exp(-t * 20)), t, [1, .4, .15]) * np.exp(-t * 13)
	x += 1.4 * low(R.normal(size=len(t)), 900 * np.exp(-t * 9) + 120, 1) * np.exp(-t * 15)
	for f, a in ((610, .10), (1240, .06), (1987, .03)):
		x += a * np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
	save("thud", room(x, 0.4, 0.2), 0.7)

def creak():
	d = 1.7
	t = T(d)
	f = 95 + 60 * np.sin(2 * np.pi * 0.55 * t) + 25 * np.sin(2 * np.pi * 2.1 * t)
	ph = np.cumsum(f) / SR
	saw = (ph % 1.0) ** 6
	x = low(saw - saw.mean(), 1500.0, 1) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 1.3 * t))) * np.sin(np.pi * t / d) ** 0.7
	x += 0.25 * low(R.normal(size=len(t)), 260.0, 1) * np.sin(np.pi * t / d)
	save("creak", room(x, 0.8, 0.3), 0.7)

def landing():
	d = 1.0
	t = T(d)
	n = R.normal(size=len(t))
	x = low(n, 900 + 900 * np.exp(-((t - 0.25) / 0.2) ** 2), 1) * np.exp(-((t - 0.22) / 0.20) ** 2) * 1.6
	for k in range(30):
		u = T(0.02); at = 0.12 + 0.6 * R.random()
		b = R.normal(size=len(u)) * np.exp(-u * 260) * 0.35
		i = int(at * SR); x[i:i + len(b)] += b
	k = np.maximum(0, t - 0.10)
	x += np.sin(2 * np.pi * 120 * k) * np.exp(-k * 14) * (t > 0.10) * 0.8
	save("landing", room(x, 0.4, 0.2), 0.7)

def screech():
	d = 0.85
	t = T(d)
	f = 1500 * np.exp(-t * 0.9) * (1 + 0.10 * np.sin(2 * np.pi * 31 * t)) * (0.72 + 0.28 * np.exp(-((t - 0.10) / 0.09) ** 2))
	x = tone(f, t, [1, .7, .55, .4, .22, .12]) * (0.55 + 0.45 * np.sin(2 * np.pi * 47 * t))
	x += 0.55 * (low(R.normal(size=len(t)), 5200, 1) - low(R.normal(size=len(t)), 1500, 1)) * np.exp(-t * 3)
	x = low(x, 4600 * np.exp(-t * 0.9) + 700, 1) * np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.4, 0, 1)
	save("screech", room(np.tanh(x * 1.2), 0.9, 0.45), 0.55)

def gust():
	d = 2.4
	t = T(d)
	e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
	x = low(R.normal(size=len(t)), 260 + 900 * e, 2) * e
	w = 420 + 260 * e + 40 * np.sin(2 * np.pi * 1.7 * t)
	x = x / np.abs(x).max() + 0.10 * np.sin(2 * np.pi * np.cumsum(w) / SR) * e ** 2
	save("gust", room(x, 0.6, 0.25), 0.6)

def wake():
	d = 2.6
	t = T(d)
	x = np.zeros(len(t))
	for k, (f, at) in enumerate(((392.0, 0.0), (587.3, 0.16), (783.9, 0.32), (1174.7, 0.50), (1568.0, 0.70))):
		u = np.maximum(0, t - at)
		x += (np.sin(2 * np.pi * f * u) + 0.4 * np.sin(2 * np.pi * f * 2.01 * u) + 0.16 * np.sin(2 * np.pi * f * 3.98 * u)) * np.exp(-u * (2.0 + 0.4 * k)) * np.clip(u / 0.012, 0, 1) * (0.9 - 0.12 * k)
	save("wake", room(x, 1.6, 0.6), 0.6)

# ---------- chapter 4
# the bell of the drowned town: a very big bell a long way down, with the water round it
def toll():
	d = 4.2
	t = T(d)
	f = 73.4
	x = np.zeros_like(t)
	for m, a, k in ((0.5, .55, 0.55), (1.0, 1.0, 0.75), (1.19, .62, 0.95), (1.5, .40, 1.2), (2.0, .55, 1.4), (2.51, .22, 2.0), (3.01, .18, 2.6), (4.1, .10, 3.6)):
		x += a * np.sin(2 * np.pi * f * m * t * (1 + 0.0009 * np.sin(2 * np.pi * 0.9 * t)) + m) * np.exp(-t * k)
	x += 0.35 * low(R.normal(size=len(t)), 260, 2) * np.exp(-t * 9)
	x *= 1 + 0.16 * np.sin(2 * np.pi * 1.35 * t)
	x = low(x, 520 + 1500 * np.exp(-t * 7), 2) * np.clip(t / 0.012, 0, 1)
	save("toll", room(x, 1.6, 0.55), 0.85)

# a Tide Engine letting go: a gulp, then a wave going away over stones
def wave_():
	d = 1.5
	t = T(d)
	gulp = np.sin(2 * np.pi * (95 + 130 * np.exp(-t * 14)) * t) * np.exp(-t * 11) * 0.9
	n = R.normal(size=len(t))
	body = low(n, 420 + 2600 * np.exp(-((t - 0.28) / 0.22) ** 2), 1) - low(n, 130, 1)
	body *= np.clip(t / 0.16, 0, 1) * np.exp(-np.maximum(0, t - 0.25) * 3.4)
	fizz = (n - low(n, 3800, 1)) * 0.20 * np.clip((t - 0.2) / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 0.4) * 4.2)
	save("wave", room(gulp + body * 1.5 + fizz, 0.5, 0.25), 0.62)

# glass: growing out of the ground, and breaking
def shard():
	out = np.zeros(int(SR * 1.0))
	for k in range(16):
		at = 0.03 * k + R.uniform(0, 0.02)
		t = T(0.35)
		f = 700 * 1.105 ** k * R.uniform(0.97, 1.03)
		x = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 16)
		i = int(at * SR); out[i:i + len(x)] += x[:len(out) - i] * (0.3 + 0.045 * k)
	t = T(1.0)
	out += 0.5 * low(R.normal(size=len(t)), 340, 2) * np.clip(t / 0.05, 0, 1) * np.exp(-t * 5)
	save("shard", room(out, 0.8, 0.4), 0.5)

def shatter():
	d = 1.0
	t = T(d)
	out = np.zeros(len(t))
	out += (R.normal(size=len(t)) - low(R.normal(size=len(t)), 1800, 1)) * np.exp(-t * 26) * 0.8
	for k in range(30):
		at = R.exponential(0.12) if k > 5 else R.uniform(0, 0.02)
		if at > 0.7:
			continue
		q = T(0.28)
		f = R.uniform(2100, 6400)
		x = sum(a * np.sin(2 * np.pi * f * m * q + R.uniform(0, 6)) * np.exp(-q * dd) for m, a, dd in ((1, 1, 24), (1.63, .6, 34), (2.41, .3, 46)))
		i = int(at * SR); e = min(len(out), i + len(x)); out[i:e] += x[:e - i] * R.uniform(0.15, 0.6)
	save("shatter", room(out, 0.4, 0.22), 0.6)

# under water: a breath let go, bubbles going up past the ears
def bubbles():
	out = np.zeros(int(SR * 1.8))
	for k in range(26):
		at = 0.02 + 1.35 * (k / 26) ** 1.3 + R.uniform(0, 0.05)
		q = T(R.uniform(0.05, 0.13))
		f = R.uniform(260, 780) * (1 + 1.4 * q / q[-1])
		x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q / q[-1]) ** 0.8
		i = int(at * SR); out[i:i + len(x)] += x * R.uniform(0.25, 0.9) * (1 - 0.5 * k / 26)
	save("bubbles", low(room(out, 0.5, 0.35), 1900, 1), 0.5)

ALL = {"horn": horn, "coins": coins, "roar": roar, "seal": lambda: bark("seal", 205, 3), "pup": lambda: bark("pup", 395, 2), "cork": cork,
	"mortar": lambda: boom("mortar", 120, 0.7, 0.35, 0.8, 0.8), "broadside": broadside, "fire": lambda: hiss("fire", 1.1, 120, 1500, 0.08, 0, 40),
	"douse": lambda: hiss("douse", 1.2, 900, 6500, 0.03, 22), "net": whip, "throw": toss, "fuse": fuse, "burst": burst, "thud": thud, "creak": creak, "landing": landing, "screech": screech, "gust": gust, "wake": wake,
	"toll": toll, "wave": wave_, "shard": shard, "shatter": shatter, "bubbles": bubbles}
if __name__ == "__main__":
	for k in sys.argv[1:] or ALL:
		ALL[k]()
