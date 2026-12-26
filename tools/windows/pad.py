"""A controller that is not there: Linux takes it for the Xbox 360 pad that Steam shows to every game on a Steam Deck. It presses what the game asks for.
  sudo python3 pad.py <file the game writes to>       (--test-deck=real writes one wish to a line: "start", "b", "right 1.0" ... and "end")
Only for a computer that is thrown away afterwards (pad.sh): it needs /dev/uinput."""
import fcntl, os, select, struct, sys, time

BUTTONS = {"a": 0x130, "b": 0x131, "x": 0x133, "y": 0x134, "lb": 0x136, "rb": 0x137, "view": 0x13a, "start": 0x13b, "l3": 0x13d, "r3": 0x13e}
AXES = {"x": 0, "y": 1, "lt": 2, "rx": 3, "ry": 4, "rt": 5, "hx": 0x10, "hy": 0x11}
STICKS = {"left": ("x", -1), "right": ("x", 1), "view_left": ("rx", -1), "view_right": ("rx", 1), "rt": ("rt", 1), "lt": ("lt", 1),
	"dpad_up": ("hy", -1), "dpad_down": ("hy", 1), "dpad_left": ("hx", -1), "dpad_right": ("hx", 1)}
EV_KEY, EV_ABS, EV_FF, FF_RUMBLE = 1, 3, 0x15, 0x50

fd = os.open("/dev/uinput", os.O_RDWR | os.O_NONBLOCK)
for ev in (EV_KEY, EV_ABS, EV_FF):
	fcntl.ioctl(fd, 0x40045564, ev)
for b in list(BUTTONS.values()) + [0x13c]:
	fcntl.ioctl(fd, 0x40045565, b)
fcntl.ioctl(fd, 0x4004556b, FF_RUMBLE)
for n, c in AXES.items():
	low, high, flat = (0, 255, 0) if n in ("lt", "rt") else ((-1, 1, 0) if n in ("hx", "hy") else (-32768, 32767, 128))
	fcntl.ioctl(fd, 0x40045567, c)
	fcntl.ioctl(fd, 0x401c5504, struct.pack("HHiiiiii", c, 0, 0, low, high, 0, flat, 0))
fcntl.ioctl(fd, 0x405c5503, struct.pack("HHHH80sI", 3, 0x045e, 0x028e, 0x0110, b"Microsoft X-Box 360 pad 0", 16))
fcntl.ioctl(fd, 0x5501)
print("the controller is plugged in", flush=True)


def send(kind, code, value):
	os.write(fd, struct.pack("llHHi", 0, 0, kind, code, value) + struct.pack("llHHi", 0, 0, 0, 0, 0))


def listen(secs):
	"""wait, and answer when the game wants it to rumble: whoever does not answer keeps the game waiting"""
	end = time.time() + secs
	while time.time() < end:
		if not select.select([fd], [], [], 0.05)[0]:
			continue
		_, _, kind, code, value = struct.unpack("llHHi", os.read(fd, 24))
		if kind == 0x0101:
			begin, over, size = (0xc06855c8, 0x406855c9, 104) if code == 1 else (0xc00c55ca, 0x400c55cb, 12)
			buf = bytearray(size)
			struct.pack_into("I", buf, 0, value)
			fcntl.ioctl(fd, begin, buf)
			struct.pack_into("i", buf, 4, 0)
			if code == 1:
				print("rumble, strong %d weak %d" % struct.unpack_from("HH", buf, 8 + 16), flush=True)
			fcntl.ioctl(fd, over, buf)
		elif kind == EV_FF:
			print("rumble %s" % ("on" if value else "off"), flush=True)


done, end = 0, time.time() + 600
while time.time() < end:
	wishes = open(sys.argv[1]).read().split("\n")[:-1] if os.path.exists(sys.argv[1]) else []
	for w in wishes[done:]:
		done += 1
		print("pressed:", w, flush=True)
		q = w.split()
		if q[0] == "end":
			sys.exit(0)
		if q[0] in STICKS:
			n, way = STICKS[q[0]]
			most = 255 if n in ("lt", "rt") else (1 if n in ("hx", "hy") else 32767)
			send(EV_ABS, AXES[n], way * most)
			listen(float(q[1]) if len(q) > 1 else 0.3)
			send(EV_ABS, AXES[n], 0)
		elif q[0] in BUTTONS:
			send(EV_KEY, BUTTONS[q[0]], 1)
			listen(0.3)
			send(EV_KEY, BUTTONS[q[0]], 0)
	listen(0.1)
