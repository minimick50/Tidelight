"""Makes the sounds of Old Wen, the creatures with names, coins, the seal, and the guns, fire, nets and ships of chapter 2, the wind and wings of chapter 3, the bell, water and glass of chapter 4, and the voices of the creatures: python3 tools/sounds.py  -> audio/sfx_*.ogg (needs numpy and ffmpeg)"""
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

# ---------- voices: what the creatures of all six chapters sound like between one blow and the next (Voices in the game)
def put(out, at, x, k=1.0):
	i = int(at * SR); e = min(len(out), i + len(x))
	if e > i: out[i:e] += x[:e - i] * k

# claws on stone: dry clicks in twos and threes
def claws():
	out = np.zeros(int(SR * 0.62))
	for at in (0.0, 0.055, 0.17, 0.215, 0.26, 0.41, 0.46):
		q = T(0.05); f = R.uniform(1500, 2600)
		put(out, at + R.uniform(0, 0.012), (np.sin(2 * np.pi * f * q) + 0.6 * np.sin(2 * np.pi * f * 1.73 * q) + 0.5 * R.normal(size=len(q))) * np.exp(-q * 120), R.uniform(0.5, 1.0))
	save("claws", room(out, 0.18, 0.12), 0.5)

# big soft wings, four beats
def flap():
	out = np.zeros(int(SR * 0.95))
	for k in range(4):
		q = T(0.20); n = R.normal(size=len(q))
		put(out, 0.02 + 0.205 * k, low(n, 260 + 900 * np.sin(np.pi * q / q[-1]), 2) * np.sin(np.pi * q / q[-1]) ** 1.5, 1.0 - 0.14 * k)
	save("flap", out, 0.5)

# something large with water in its throat
def growl():
	d = 1.25; t = T(d)
	f = 62 + 26 * np.sin(np.pi * t / d) + 5 * np.sin(2 * np.pi * 9 * t)
	x = tone(f, t, [1, .8, .7, .55, .45, .3, .22, .15]) * (0.55 + 0.45 * np.sin(2 * np.pi * 23 * t) ** 2)
	x = low(x + 0.5 * R.normal(size=len(t)), 420 + 500 * np.sin(np.pi * t / d), 1) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.8
	save("growl", room(x, 0.4, 0.25), 0.55)

# pan pipes: a small tune that makes the feet go by themselves
def pipes():
	out = np.zeros(int(SR * 1.75))
	for at, d, f in ((0.0, 0.17, 659.3), (0.18, 0.17, 784.0), (0.36, 0.17, 880.0), (0.54, 0.30, 987.8), (0.86, 0.17, 880.0), (1.04, 0.17, 784.0), (1.22, 0.42, 659.3)):
		t = T(d + 0.06)
		x = tone(f * (1 - 0.03 * np.exp(-t * 40)), t, [1, .10, .20, .03, .06], 0.004, 5.5)
		air = R.normal(size=len(t)); air = air - low(air, 1500, 1)
		put(out, at, (x + 0.16 * air * (0.5 + 2.2 * np.exp(-t * 30))) * np.clip(t / 0.018, 0, 1) * np.clip((d + 0.06 - t) / 0.05, 0, 1))
	save("pipes", room(out, 0.7, 0.30), 0.55)

# a rank of organ pipes with a bad conscience
def pipeorgan():
	d = 2.1; t = T(d); x = np.zeros(len(t))
	for f, a in ((73.4, 1.0), (110.0, .7), (146.8, .8), (174.6, .75), (220.0, .6), (233.1, .28)):
		for dt in (0.997, 1.0, 1.004):
			x += a * tone(f * dt, t, [.6, .5, .2, .35, .05, .15, .02, .12]) / 3
	x *= np.clip(t / 0.09, 0, 1) * np.clip((d - t) / 0.35, 0, 1) * (1 + 0.05 * np.sin(2 * np.pi * 5.4 * t))
	save("pipeorgan", room(x, 1.5, 0.5), 0.65)

# little bells and a laugh that is not at anything funny
def giggle():
	out = np.zeros(int(SR * 1.25))
	for k in range(7):
		q = T(0.12); f = 920 * 0.93 ** k * (1 + 0.24 * np.exp(-q * 34))
		put(out, 0.03 + 0.115 * k, tone(f, q, [1, .5, .28, .12]) * np.sin(np.pi * q / q[-1]) ** 0.7, 0.8 - 0.07 * k)
	for k in range(11):
		q = T(0.25); f = R.uniform(4200, 6800)
		put(out, R.uniform(0, 0.95), np.sin(2 * np.pi * f * q) * np.exp(-q * 26), 0.20)
	save("giggle", room(out, 0.35, 0.2), 0.5)

# coins, a ratchet, a spring: a key being wound, and three notes from what it winds
def windup():
	out = np.zeros(int(SR * 1.45))
	for k in range(13):
		q = T(0.03)
		put(out, 0.045 * k, (R.normal(size=len(q)) * 0.6 + np.sin(2 * np.pi * (1900 + 60 * k) * q)) * np.exp(-q * 190), 0.7)
	for at, f in ((0.70, 1318.5), (0.84, 1568.0), (0.98, 2093.0)):
		q = T(0.42)
		put(out, at, (np.sin(2 * np.pi * f * q) + 0.35 * np.sin(2 * np.pi * f * 3.01 * q)) * np.exp(-q * 9), 0.55)
	save("windup", room(out, 0.3, 0.16), 0.5)

# a drill in stone
def drill():
	d = 1.15; t = T(d)
	f = 88 + 46 * np.clip(t / 0.35, 0, 1) + 10 * np.sin(2 * np.pi * 3.1 * t)
	x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + 0.6 * R.normal(size=len(t)) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR))
	x = low(x, 1500, 1) * np.clip(t / 0.10, 0, 1) * np.clip((d - t) / 0.22, 0, 1)
	save("drill", room(x, 0.25, 0.15), 0.45)

# a bottle of ink let go all at once
def ink():
	d = 0.75; t = T(d); n = R.normal(size=len(t))
	x = low(n, 300 + 3000 * np.exp(-t * 16), 1) * np.exp(-t * 9) + 0.8 * np.sin(2 * np.pi * (70 + 190 * np.exp(-t * 22)) * t) * np.exp(-t * 12)
	for k in range(9):
		q = T(0.06); f = R.uniform(320, 900) * (1 + q / q[-1])
		put(x, 0.16 + R.uniform(0, 0.42), np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q / q[-1]), 0.30)
	save("ink", room(x, 0.25, 0.15), 0.55)

# a rat, twice
def squeal():
	out = np.zeros(int(SR * 0.5))
	for at, d, f in ((0.0, 0.11, 2300), (0.17, 0.17, 2750)):
		q = T(d); g = f * (1 + 0.22 * np.sin(np.pi * q / d) + 0.03 * np.sin(2 * np.pi * 38 * q))
		put(out, at, tone(g, q, [1, .35, .12]) * np.sin(np.pi * q / d) ** 0.6)
	save("squeal", room(out, 0.2, 0.12), 0.4)

# a kettle with wings
def kettle():
	d = 1.35; t = T(d)
	f = 1050 + 820 * np.clip(t / 0.45, 0, 1) ** 0.7 + 14 * np.sin(2 * np.pi * 21 * t)
	air = R.normal(size=len(t)); air = air - low(air, 2600, 1)
	x = (tone(f, t, [1, .22, .10]) + 0.30 * air) * np.clip(t / 0.12, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
	save("kettle", room(x, 0.6, 0.28), 0.42)

# a paddle steamer's whistle, two notes together, with a chuff before it
def steam():
	d = 2.1; t = T(d); x = np.zeros(len(t))
	for k in range(3):
		q = T(0.16); put(x, 0.17 * k, low(R.normal(size=len(q)), 900, 1) * np.exp(-q * 20), 2.6)
	u = np.clip(t - 0.62, 0, None); on = np.clip(u / 0.07, 0, 1) * np.clip((d - t) / 0.35, 0, 1)
	for f, a in ((311.1, 1.0), (392.0, .85), (466.2, .45)):
		x += a * tone(f * (1 - 0.07 * np.exp(-u * 10)), t, [1, .45, .30, .14, .08]) * on * 0.5
	air = R.normal(size=len(t)); x += (air - low(air, 2200, 1)) * on * 0.30
	save("steam", room(x, 1.0, 0.35), 0.6)

# iron things beginning to lean: a hum that climbs
def magnet():
	d = 1.7; t = T(d)
	f = 55 * (1 + 1.1 * (t / d) ** 1.6)
	x = tone(f, t, [1, .7, .5, .45, .3, .3, .2, .2, .12]) * (0.72 + 0.28 * np.sin(2 * np.pi * np.cumsum(5 + 11 * t / d) / SR))
	x *= np.clip(t / 0.25, 0, 1) * np.clip((d - t) / 0.2, 0, 1)
	save("magnet", room(low(x, 1700, 1), 0.4, 0.2), 0.55)

# a very long animal, a long way down
def whalesong():
	d = 2.9; t = T(d)
	f = np.exp(np.interp(t, np.linspace(0, d, 7), np.log([146, 210, 247, 196, 165, 233, 139])))
	x = tone(f * (1 + 0.012 * np.sin(2 * np.pi * 4.3 * t)), t, [1, .40, .22, .10, .05]) * np.sin(np.pi * t / d) ** 0.9
	save("whalesong", low(room(x, 2.0, 0.65), 1500, 1), 0.6)

# a tall clock that has stopped agreeing with the moon
def ticktock():
	out = np.zeros(int(SR * 2.4))
	for k in range(4):
		q = T(0.07); f = 1250 if k % 2 == 0 else 930
		put(out, 0.36 * k, (np.sin(2 * np.pi * f * q) + 0.5 * np.sin(2 * np.pi * f * 2.6 * q) + 0.4 * R.normal(size=len(q))) * np.exp(-q * 95), 0.9)
	q = T(1.0)
	put(out, 1.40, sum(a * np.sin(2 * np.pi * 311.1 * m * q) * np.exp(-q * k) for m, a, k in ((1, 1, 2.6), (2.01, .6, 3.6), (2.98, .4, 5.0), (4.2, .2, 7.0))), 0.42)
	save("ticktock", room(out, 1.0, 0.35), 0.6)

# half a sheep and half a thunderstorm
def bleat():
	d = 1.5; t = T(d)
	f = 205 * (1 + 0.10 * np.sin(np.pi * np.clip(t / 0.8, 0, 1))) * (1 + 0.055 * np.sign(np.sin(2 * np.pi * 8.5 * t)))
	x = low(tone(f, t, [1, .9, .75, .6, .45, .32, .22, .15]), 1500, 1) * np.clip(t / 0.05, 0, 1) * np.clip((0.85 - t) / 0.2, 0, 1)
	x += 6.6 * low(R.normal(size=len(t)), 150, 2) * np.clip(t / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 0.4) * 2.2)
	save("bleat", room(x, 0.7, 0.3), 0.55)

# roots pulled out of the mud, one after another
def groan():
	d = 2.3; t = T(d)
	f = 46 + 20 * np.sin(np.pi * t / d) ** 2 + 6 * np.sin(2 * np.pi * 0.9 * t)
	x = tone(f, t, [1, .8, .6, .5, .4, .3, .25, .2, .15, .1])
	grain = (np.sin(2 * np.pi * np.cumsum(14 + 22 * np.sin(np.pi * t / d)) / SR) > 0.55) * R.normal(size=len(t))
	x = low(x + 1.3 * low(grain, 900, 1), 760, 1) * np.sin(np.pi * t / d) ** 0.7
	save("groan", room(x, 0.9, 0.35), 0.65)

# one note, dead level. A true lamp flickers
def hum():
	d = 3.0; t = T(d)
	x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((220.0, 1.0), (440.0, .35), (660.0, .20), (880.0, .16), (1320.0, .08)))
	save("hum", x * np.clip(t / 0.9, 0, 1) * np.clip((d - t) / 0.9, 0, 1), 0.4)

# ---------- the puzzles in the hidden places. Each note is made at C (523.3) and played higher or lower
def note_shell():
	d = 1.0; t = T(d)
	f = 523.3 * (1 - 0.05 * np.exp(-t * 22))
	x = tone(f, t, [1, .30, .16, .05], 0.006, 5.0)
	air = R.normal(size=len(t)); air = low(air, 1500, 1) - low(air, 380, 1)
	e = np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.45, 0, 1)
	save("note_shell", room((x + 0.9 * air) * e, 1.1, 0.40), 0.55)

def note_chime():
	t = T(1.9)
	x = sum(a * np.sin(2 * np.pi * 523.3 * m * t) * np.exp(-t * k) for m, a, k in ((1, 1, 2.2), (2.76, .55, 3.6), (5.40, .28, 6.0), (8.93, .12, 10.0)))
	save("note_chime", room(x * np.clip(t / 0.002, 0, 1), 0.9, 0.30), 0.5)

def note_bell():
	t = T(1.7)
	x = sum(a * np.sin(2 * np.pi * 523.3 * m * t + m) * np.exp(-t * k) for m, a, k in ((0.5, .4, 2.0), (1, 1, 2.4), (1.19, .35, 3.0), (2.0, .55, 3.4), (3.01, .25, 5.0), (4.1, .12, 8.0)))
	save("note_bell", room(x * np.clip(t / 0.003, 0, 1), 0.9, 0.30), 0.55)

def note_frog():
	d = 0.42; t = T(d)
	f = 261.6 * (1 + 0.16 * np.clip(t / 0.12, 0, 1))
	buzz = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 46 * t))
	x = tone(f, t, [1, .85, .9, .5, .45, .25, .2, .1]) * buzz
	x = low(x, 1500, 1) - 0.5 * low(x, 240, 1)
	save("note_frog", room(x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.5, 0.35, 0.22), 0.55)

# one heavy stone turning on another
def stone():
	d = 0.62; t = T(d)
	n = R.normal(size=len(t))
	grit = low(n, 520 + 380 * np.sin(2 * np.pi * 13 * t) ** 2, 1) - low(n, 110, 1)
	x = grit * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * t)) * np.sin(np.pi * t / d) ** 0.6
	q = T(0.14)
	put(x, 0.46, np.sin(2 * np.pi * (70 + 60 * np.exp(-q * 40)) * q) * np.exp(-q * 30), 0.9 * np.abs(x).max())
	save("stone", room(x, 0.35, 0.2), 0.6)

# one drop into still water, in a room with stone walls
def drip():
	d = 0.30; t = T(d)
	f = 900 + 1500 * np.clip(t / 0.05, 0, 1) ** 1.5
	x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * np.clip(t / 0.002, 0, 1)
	x += 0.5 * np.sin(2 * np.pi * 620 * t) * np.exp(-t * 40)
	save("drip", room(x, 1.4, 0.55), 0.45)

# brass teeth going over a pawl
def ratchet():
	out = np.zeros(int(SR * 0.5))
	for k in range(6):
		q = T(0.045)
		put(out, 0.02 + 0.062 * k, (np.sin(2 * np.pi * (1500 + 90 * k) * q) + 0.7 * np.sin(2 * np.pi * 3300 * q) + 0.8 * R.normal(size=len(q))) * np.exp(-q * 150), 0.8)
	q = T(0.12)
	put(out, 0.38, (np.sin(2 * np.pi * 310 * q) + 0.5 * np.sin(2 * np.pi * 870 * q)) * np.exp(-q * 38), 1.0)
	save("ratchet", room(out, 0.25, 0.14), 0.5)

# ---------- the later defences (scripts/units/arms.gd)
# two strips of old boot let go at once
def sling():
	d = 0.34; t = T(d)
	f = 190 + 150 * np.exp(-t * 26)
	x = tone(f, t, [1, .55, .40, .22, .12], 0.05, 34) * np.exp(-t * 15)
	x += 0.9 * low(R.normal(size=len(t)), 2400 * np.exp(-t * 12) + 300, 1) * np.exp(-t * 30)
	save("sling", room(x * np.clip(t / 0.002, 0, 1), 0.25, 0.14), 0.5)

# a great deal of wet weed coming down flat
def splat():
	d = 0.5; t = T(d)
	x = low(R.normal(size=len(t)), 1900 * np.exp(-t * 16) + 160, 1) * np.exp(-t * 13)
	for k in range(7):
		q = T(0.05)
		put(x, 0.05 + 0.055 * k + R.uniform(0, 0.02), np.sin(2 * np.pi * np.cumsum(R.uniform(220, 520) + 900 * q / 0.05) / SR) * np.exp(-q * 70), 0.35 * np.abs(x).max())
	save("splat", room(x, 0.3, 0.15), 0.5)

# an empty cask setting off down a hill
def rumble():
	d = 1.5; t = T(d)
	turn = 5.5 + 5.0 * t / d
	ph = np.cumsum(turn) / SR
	knock = np.maximum(0, np.sin(2 * np.pi * ph)) ** 6
	x = low(R.normal(size=len(t)), 260, 2) * (0.35 + 1.2 * knock) + 0.35 * tone(74, t, [1, .5, .3]) * knock
	x = x / np.abs(x).max() + 0.12 * low(R.normal(size=len(t)), 1800, 1) * knock
	save("rumble", room(x * np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.6, 0, 1), 0.4, 0.2), 0.55)

# a spark as long as a street
def zap():
	d = 0.42; t = T(d)
	n = R.normal(size=len(t))
	gate = (np.sin(2 * np.pi * (120 + 260 * np.exp(-t * 10)) * t) > 0.2) * 1.0
	x = (n - low(n, 1500, 1)) * (0.4 + gate) * np.exp(-t * 14)
	x += 0.5 * tone(98 + 500 * np.exp(-t * 60), t, [1, .8, .7, .5, .4, .3]) * np.exp(-t * 18)
	save("zap", room(x, 0.7, 0.28), 0.55)

# off a liner
def foghorn():
	d = 1.9; t = T(d)
	f = 87.3 * (1 - 0.18 * np.exp(-t * 9)) * (1 - 0.05 * np.clip((t - 1.35) / 0.4, 0, 1))
	x = tone(f, t, [1, .95, .85, .70, .55, .42, .32, .24, .17, .12], 0.003, 6) + 0.6 * tone(f * 1.498, t, [1, .7, .5, .35, .2])
	x = low(x, 500 + 1100 * np.clip(t / 0.25, 0, 1), 1) * np.clip(t / 0.06, 0, 1) * np.clip((1.75 - t) / 0.28, 0, 1)
	x += 0.10 * low(R.normal(size=len(t)), 1400, 1) * np.clip(t / 0.05, 0, 1) * np.clip((1.7 - t) / 0.3, 0, 1) * np.abs(x).max()
	save("foghorn", room(x, 1.6, 0.45), 0.75)

# one block of ice knocked against another
def chip():
	t = T(0.5)
	x = sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t * k) for f, a, k in ((1870, 1, 22), (2930, .7, 28), (4410, .45, 36), (6120, .3, 50)))
	n = R.normal(size=len(t))
	x += 0.7 * (n - low(n, 2600, 1)) * np.exp(-t * 60)
	save("chip", room(x * np.clip(t / 0.001, 0, 1), 0.6, 0.25), 0.42)

# light that has been kept in too long
def lance():
	d = 1.3; t = T(d)
	x = sum(a * np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t * 14))) / SR) * np.exp(-t * k) for f, a, k in ((392.0, 1, 4.0), (587.3, .8, 4.6), (1174.7, .6, 5.5), (2349.3, .35, 7.5), (3520.0, .2, 9)))
	n = R.normal(size=len(t))
	x += 1.1 * (low(n, 5200 * np.exp(-t * 5) + 400, 1)) * np.exp(-t * 8)
	x += 0.8 * tone(62, t, [1, .5]) * np.exp(-t * 7)
	save("lance", room(x * np.clip(t / 0.003, 0, 1), 1.2, 0.38), 0.62)

# a jar of them, all setting off
def shimmer():
	out = np.zeros(int(SR * 1.1))
	for k in range(22):
		q = T(0.22)
		f = R.choice([1567.98, 1760.0, 2093.0, 2349.3, 2637.0, 3136.0]) * R.uniform(0.996, 1.004)
		put(out, 0.02 + 0.034 * k + R.uniform(0, 0.03), np.sin(2 * np.pi * f * q) * np.exp(-q * 22) * np.clip(q / 0.006, 0, 1), R.uniform(0.25, 1.0) * np.sin(np.pi * (k + 1) / 23))
	save("shimmer", room(out, 0.9, 0.35), 0.36)

# the clock strikes, and the note goes back in
def strike():
	d = 1.6; t = T(d)
	x = sum(a * np.sin(2 * np.pi * 329.6 * m * t + m) * np.exp(-t * k) for m, a, k in ((0.5, .5, 1.4), (1, 1, 1.8), (1.2, .5, 2.2), (2.0, .5, 3.0), (2.74, .3, 4.0), (4.1, .15, 6.0)))
	x *= np.clip(t / 0.003, 0, 1)
	back = np.concatenate([x[: int(SR * 0.8)][::-1], np.zeros(len(x) - int(SR * 0.8))])
	out = 0.8 * back + np.concatenate([np.zeros(int(SR * 0.8)), x[: len(x) - int(SR * 0.8)]])
	for k in range(5):
		q = T(0.03)
		put(out, 0.12 * k + 0.05, np.sin(2 * np.pi * 2300 * q) * np.exp(-q * 160), 0.25)
	save("strike", room(out, 1.2, 0.4), 0.55)

# it took eleven men to bring it here
def greatgun():
	d = 2.2; t = T(d)
	x = 1.5 * tone(38 + 70 * np.exp(-t * 13), t, [1, .6, .3, .15]) * np.exp(-t * 3.2)
	n = R.normal(size=len(t))
	x += 3.2 * low(n, 3800 * np.exp(-t * 9) + 90, 1) * np.exp(-t * 4.6)
	for f, a in ((151, .30), (233, .22), (377, .12)):
		x += a * np.sin(2 * np.pi * f * t) * np.exp(-t * 3.4)
	save("greatgun", room(np.tanh(x * 1.3) * np.clip(t / 0.002, 0, 1), 1.8, 0.45), 0.85)

# a star shell going up: a whistle that climbs, with a trail of small bells behind it
def flare_star():
	d = 1.15; t = T(d)
	f = 620 + 1500 * (t / d) ** 0.7
	x = 0.55 * tone(f, t, [1, .25, .10], 0.012, 11.0) * np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.35, 0, 1)
	n = R.normal(size=len(t))
	x += 1.3 * (low(n, 5200, 1) - low(n, 1500, 1)) * np.exp(-t * 3.0) * np.clip(t / 0.02, 0, 1)
	out = np.concatenate([x, np.zeros(int(SR * 0.35))])
	for k in range(9):
		q = T(0.4)
		g = [1318.5, 1568.0, 1760.0, 2093.0, 2637.0][k % 5] * (1 if k < 5 else 1.5)
		put(out, 0.22 + 0.095 * k, (np.sin(2 * np.pi * g * q) + 0.35 * np.sin(2 * np.pi * g * 2.76 * q)) * np.exp(-q * 12) * np.clip(q / 0.003, 0, 1), 0.20 + 0.02 * k)
	save("flare_star", room(out, 0.9, 0.32), 0.55)

# ...and it opens, and comes down as a shower
def star_land():
	out = np.zeros(int(SR * 1.7))
	q = T(0.5)
	put(out, 0.0, low(R.normal(size=len(q)), 2600 * np.exp(-q * 9) + 120, 1) * np.exp(-q * 9), 3.2)
	for k in range(30):
		q = T(0.35)
		g = R.choice([1046.5, 1318.5, 1568.0, 2093.0, 2637.0, 3136.0]) * R.uniform(0.997, 1.003)
		put(out, 0.03 + 1.15 * (k / 30.0) ** 1.3, (np.sin(2 * np.pi * g * q) + 0.3 * np.sin(2 * np.pi * g * 2.4 * q)) * np.exp(-q * 14) * np.clip(q / 0.002, 0, 1), R.uniform(0.25, 0.8) * (1 - 0.75 * k / 30.0))
	save("star_land", room(out, 1.1, 0.38), 0.55)

# a moon shell going up: hardly more than a breath and one low note
def flare_moon():
	d = 1.5; t = T(d)
	e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.8
	n = R.normal(size=len(t))
	x = 1.5 * (low(n, 1300 * e + 200, 1) - low(n, 220, 1)) * e
	x += 0.55 * tone(174.6 * (1 + 0.5 * t / d), t, [1, .42, .16, .06], 0.004, 4.0) * e
	save("flare_moon", room(x, 1.2, 0.40), 0.5)

# ...and everything under it goes quiet and slow
def moon_land():
	d = 2.4; t = T(d)
	x = sum(a * np.sin(2 * np.pi * f * t + 0.6 * k) * np.exp(-t * dd) for k, (f, a, dd) in enumerate(((130.8, 1, 1.5), (261.6, .7, 1.8), (311.1, .5, 2.1), (392.0, .42, 2.3), (784.0, .16, 3.2), (1174.7, .08, 4.2))))
	x *= np.clip(t / 0.06, 0, 1) * (1 + 0.10 * np.sin(2 * np.pi * 3.1 * t))
	n = R.normal(size=len(t))
	x += 0.9 * low(n, 700 * np.exp(-t * 2) + 80, 1) * np.exp(-t * 2.4)
	save("moon_land", room(x, 1.8, 0.5), 0.6)

# something very heavy against a very old door: the oak, the iron on it, and the empty stair behind
def door():
	d = 1.5; t = T(d)
	x = 1.7 * tone(58 + 46 * np.exp(-t * 20), t, [1, .7, .35, .16]) * np.exp(-t * 6.5)
	n = R.normal(size=len(t))
	x += 2.4 * low(n, 1700 * np.exp(-t * 22) + 110, 1) * np.exp(-t * 13)
	for f, a, k in ((173, .50, 9), (241, .34, 11), (412, .18, 14), (957, .10, 18), (1530, .07, 24)):
		x += a * np.sin(2 * np.pi * f * t) * np.exp(-t * k)
	out = np.tanh(x * 1.25) * np.clip(t / 0.002, 0, 1)
	for k in range(4):
		q = T(0.09)
		put(out, 0.13 + 0.07 * k, np.sin(2 * np.pi * (1850 - 120 * k) * q) * np.exp(-q * 55), 0.09)
	save("door", room(out, 1.5, 0.45), 0.85)

# a wide brush, there and back
def brush():
	out = np.zeros(int(SR * 0.85))
	for at, d, k in ((0.0, 0.34, 1.0), (0.38, 0.38, 0.8)):
		t = T(d)
		n = R.normal(size=len(t))
		b = low(n, 4200, 1) - low(n, 900, 1)
		put(out, at, b * np.sin(np.pi * t / d) ** 0.9 * (1 + 0.35 * np.sin(2 * np.pi * 37 * t)), k)
	save("brush", room(out, 0.25, 0.12), 0.35)

# sea glass out of the box and on to the table
def clink():
	out = np.zeros(int(SR * 0.7))
	for at, f, k in ((0.0, 2480, 1.0), (0.07, 3190, 0.6), (0.17, 2840, 0.45), (0.20, 3720, 0.25)):
		q = T(0.4)
		put(out, at, sum(a * np.sin(2 * np.pi * f * m * q) * np.exp(-q * dd) for m, a, dd in ((1, 1, 17), (1.62, .5, 24), (2.71, .3, 34))) * np.clip(q / 0.001, 0, 1), k)
	save("clink", room(out, 0.35, 0.18), 0.42)

ALL = {"horn": horn, "coins": coins, "roar": roar, "seal": lambda: bark("seal", 205, 3), "pup": lambda: bark("pup", 395, 2), "cork": cork,
	"mortar": lambda: boom("mortar", 120, 0.7, 0.35, 0.8, 0.8), "broadside": broadside, "fire": lambda: hiss("fire", 1.1, 120, 1500, 0.08, 0, 40),
	"douse": lambda: hiss("douse", 1.2, 900, 6500, 0.03, 22), "net": whip, "throw": toss, "fuse": fuse, "burst": burst, "thud": thud, "creak": creak, "landing": landing, "screech": screech, "gust": gust, "wake": wake,
	"toll": toll, "wave": wave_, "shard": shard, "shatter": shatter, "bubbles": bubbles, "claws": claws, "flap": flap, "growl": growl, "pipes": pipes, "pipeorgan": pipeorgan, "giggle": giggle,
	"windup": windup, "drill": drill, "ink": ink, "squeal": squeal, "kettle": kettle, "steam": steam, "magnet": magnet, "whalesong": whalesong, "ticktock": ticktock, "bleat": bleat, "groan": groan, "hum": hum,
	"note_shell": note_shell, "note_chime": note_chime, "note_bell": note_bell, "note_frog": note_frog, "stone": stone, "ratchet": ratchet, "drip": drip,
	"sling": sling, "splat": splat, "rumble": rumble, "zap": zap, "foghorn": foghorn, "chip": chip, "lance": lance, "shimmer": shimmer, "strike": strike, "greatgun": greatgun,
	"flare_star": flare_star, "star_land": star_land, "flare_moon": flare_moon, "moon_land": moon_land, "door": door, "brush": brush, "clink": clink}
if __name__ == "__main__":
	for k in sys.argv[1:] or ALL:
		ALL[k]()
