# squeeze.py <out folder> <file>...   the same resource files, packed tighter.
# Godot compresses its binary resources in blocks of 4 KB, which leaves a lot on the table. The format allows any block size, so this
# unpacks each file and packs it again as one block at the strongest setting. The game reads them as before, with nothing changed inside.
import os, struct, sys
from concurrent.futures import ProcessPoolExecutor
import zstandard


def unpack(d):
	mode, block, total = struct.unpack("<III", d[4:16])
	n = total // block + 1
	sizes = struct.unpack("<%dI" % n, d[16:16 + 4 * n])
	out, at = [], 16 + 4 * n
	z = zstandard.ZstdDecompressor()
	for i, s in enumerate(sizes):
		want = block if i < n - 1 else total % block
		if want:
			out.append(z.decompress(d[at:at + s], max_output_size=want))
		at += s
	raw = b"".join(out)
	assert len(raw) == total and mode == 2, "not what was expected"
	return raw


def squeeze(job):
	src, dst = job
	d = open(src, "rb").read()
	if d[:4] == b"RSCC":
		raw = unpack(d)
	elif d[:4] == b"RSRC":
		raw = d
	else:
		open(dst, "wb").write(d)
		return len(d), len(d)
	best = zstandard.ZstdCompressor(level=22, compression_params=zstandard.ZstdCompressionParameters.from_level(22, source_size=len(raw), window_log=27, enable_ldm=False)).compress(raw)
	new = b"RSCC" + struct.pack("<IIII", 2, len(raw) + 1, len(raw), len(best)) + best + b"RSCC"
	open(dst, "wb").write(new)
	return len(d), len(new)


if __name__ == "__main__":
	out = sys.argv[1]
	os.makedirs(out, exist_ok=True)
	files = sorted(sys.argv[2:], key=lambda f: -os.path.getsize(f))
	with ProcessPoolExecutor(4) as ex:
		r = list(ex.map(squeeze, [(f, os.path.join(out, os.path.basename(f))) for f in files]))
	print("squeezed %d files: %.1f -> %.1f MB" % (len(r), sum(a for a, _b in r) / 1e6, sum(b for _a, b in r) / 1e6))
