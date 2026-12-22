class_name Geo
extends RefCounted
# The shape of the land and the roads, as heights and lines. The Blender scripts build what you see on the same numbers.

static var _noise: FastNoiseLite

static func noise() -> FastNoiseLite:
	if _noise == null:
		_noise = FastNoiseLite.new()
		_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		_noise.frequency = 0.08
		_noise.fractal_octaves = 4
		_noise.seed = 7
	return _noise

# ---------- land ----------
# All the land in one heightfield: rocky blobs with steep ledged cliffs and rough mossy tops, and
# flat tidal mud. Returns the height grid, so the world can ask "how high is the ground here".
const SEABED := -1.9

static func terrain(blobs: Array, muds: Array, mud_y: float, rect: Rect2, step: float) -> Dictionary:
	var nx := int(rect.size.x / step) + 1
	var nz := int(rect.size.y / step) + 1
	var hts := PackedFloat32Array()
	hts.resize(nx * nz)
	hts.fill(SEABED)
	var n := noise()
	for m in muds:
		_stamp(hts, nx, nz, rect.position, step, m, func(sh: Dictionary, wp: Vector2) -> float:
			var q := (wp - (sh.c as Vector2)) / (sh.r as Vector2)
			var e := n.get_noise_2d(wp.x * 1.3 + 50.0, wp.y * 1.3) * 0.25
			var d := q.length() + e
			var k := 1.0 - smoothstep(0.75, 1.15, d)
			if k <= 0.0:
				return SEABED - 1.0
			return lerpf(SEABED + 0.4, mud_y + n.get_noise_2d(wp.x * 4.0, wp.y * 4.0) * 0.06, k), 1.3)
	for b in blobs:
		_stamp(hts, nx, nz, rect.position, step, b, func(sh: Dictionary, wp: Vector2) -> float:
			return _blob_h(sh, wp, n), 1.25)
	return {"h": hts, "nx": nx, "nz": nz, "origin": rect.position, "step": step}

static func _stamp(hts: PackedFloat32Array, nx: int, nz: int, origin: Vector2, step: float, sh: Dictionary, f: Callable, reach: float) -> void:
	var c: Vector2 = sh.c
	var r: Vector2 = sh.r
	var rr := maxf(r.x, r.y) * reach + 1.0
	var i0 := maxi(0, int((c.x - rr - origin.x) / step))
	var i1 := mini(nx - 1, int((c.x + rr - origin.x) / step) + 1)
	var j0 := maxi(0, int((c.y - rr - origin.y) / step))
	var j1 := mini(nz - 1, int((c.y + rr - origin.y) / step) + 1)
	for j in range(j0, j1 + 1):
		for i in range(i0, i1 + 1):
			var wp := origin + Vector2(i * step, j * step)
			var y: float = f.call(sh, wp)
			var k := j * nx + i
			if y > hts[k]:
				hts[k] = y

static func _blob_h(sh: Dictionary, wp: Vector2, n: FastNoiseLite) -> float:
	var c: Vector2 = sh.c
	var r: Vector2 = sh.r
	var h: float = sh.h
	var rot: float = sh.get("rot", 0.0)
	var sd: int = sh.get("seed", 1)
	var flat: float = sh.get("flat", 0.35)
	var p := wp - c
	var cr := cos(-rot)
	var sr := sin(-rot)
	var q := Vector2(p.x * cr - p.y * sr, p.x * sr + p.y * cr) / r
	var ang := atan2(q.y, q.x)
	var edge_n := n.get_noise_2d(cos(ang) * 9.0 + sd * 31.0, sin(ang) * 9.0 + sd * 17.0)
	var d := q.length() * (1.0 + edge_n * 0.2)
	var rough := n.get_noise_2d(wp.x * 2.0 + sd * 13.0, wp.y * 2.0) * 0.5 + n.get_noise_2d(wp.x * 6.0, wp.y * 6.0 + sd * 7.0) * 0.18
	if d < 0.86:
		return h + rough * flat * (0.4 + d * 0.8)
	# the cliff: steep, broken into ledges, down to the seabed
	var k := 1.0 - smoothstep(0.86, 1.08, d)
	var top := h + rough * 0.6
	var y := lerpf(SEABED - 0.2, top, k)
	var ledge: float = floor(y / 0.65) * 0.65
	y = lerpf(y, ledge, 0.5 * k * (1.0 - k) * 4.0)
	return y

# height of the ground at a world point, from a terrain() result
static func height_at(t: Dictionary, x: float, z: float) -> float:
	var o: Vector2 = t.origin
	var step: float = t.step
	var nx: int = t.nx
	var nz: int = t.nz
	var hts: PackedFloat32Array = t.h
	var fx := clampf((x - o.x) / step, 0.0, nx - 1.001)
	var fz := clampf((z - o.y) / step, 0.0, nz - 1.001)
	var i := int(fx)
	var j := int(fz)
	var tx := fx - i
	var tz := fz - j
	var k := j * nx + i
	var a := lerpf(hts[k], hts[k + 1], tx)
	var b := lerpf(hts[k + nx], hts[k + nx + 1], tx)
	return lerpf(a, b, tz)

# ---------- roads ----------
# The two edges of a road along a path of points, and how far along it each point is
static func road(pts: PackedVector3Array, width: float) -> Dictionary:
	var n := pts.size()
	var lefts := PackedVector3Array()
	var rights := PackedVector3Array()
	var dist := PackedFloat32Array()
	var acc := 0.0
	for i in n:
		var a := pts[maxi(i - 1, 0)]
		var b := pts[mini(i + 1, n - 1)]
		var f := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
		var s := Vector3(-f.z, 0, f.x)
		lefts.append(pts[i] - s * width * 0.5)
		rights.append(pts[i] + s * width * 0.5)
		if i > 0:
			acc += pts[i].distance_to(pts[i - 1])
		dist.append(acc)
	return {"left": lefts, "right": rights, "dist": dist}

# smooth a list of control points into a dense path
static func spline(ctrl: Array, step := 0.4) -> PackedVector3Array:
	var cv := Curve3D.new()
	for i in ctrl.size():
		var p: Vector3 = ctrl[i]
		var prev: Vector3 = ctrl[maxi(i - 1, 0)]
		var nxt: Vector3 = ctrl[mini(i + 1, ctrl.size() - 1)]
		var tan := (nxt - prev) * 0.25
		if i == 0 or i == ctrl.size() - 1:
			tan = Vector3.ZERO
		cv.add_point(p, -tan, tan)
	cv.bake_interval = step
	return cv.get_baked_points()
