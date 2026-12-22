class_name Geo
extends RefCounted
# Mesh builders for the island world: rocky islands, stone roads with walls, stairs, rocks.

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
# flat tidal mud. Returns the mesh plus the height grid so the world can ask "how high is the ground here".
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
	return {"mesh": _height_mesh(hts, nx, nz, step, rect.position), "h": hts, "nx": nx, "nz": nz,
		"origin": rect.position, "step": step}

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

static func _height_mesh(hts: PackedFloat32Array, nx: int, nz: int, step: float, origin: Vector2) -> ArrayMesh:
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var uvs := PackedVector2Array()
	verts.resize(nx * nz)
	norms.resize(nx * nz)
	uvs.resize(nx * nz)
	for j in nz:
		for i in nx:
			var k := j * nx + i
			var x := origin.x + i * step
			var z := origin.y + j * step
			verts[k] = Vector3(x, hts[k], z)
			uvs[k] = Vector2(x, z)
			var hl := hts[k - 1] if i > 0 else hts[k]
			var hr := hts[k + 1] if i < nx - 1 else hts[k]
			var hd := hts[k - nx] if j > 0 else hts[k]
			var hu := hts[k + nx] if j < nz - 1 else hts[k]
			norms[k] = Vector3(hl - hr, 2.0 * step, hd - hu).normalized()
	var idx := PackedInt32Array()
	for j in nz - 1:
		for i in nx - 1:
			var a := j * nx + i
			var b := a + 1
			var cc := a + nx
			var d := cc + 1
			if maxf(maxf(hts[a], hts[b]), maxf(hts[cc], hts[d])) <= SEABED + 0.01:
				continue
			idx.append_array([a, b, cc, b, d, cc])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_TEX_UV] = uvs
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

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
# A paved road along a path of points (with their own heights): cobbled top, low walls each side,
# and stone sides that go down into the water or rock below.
static func road(pts: PackedVector3Array, width: float, wall_h: float, bottoms: PackedFloat32Array) -> Dictionary:
	var top := SurfaceTool.new()
	top.begin(Mesh.PRIMITIVE_TRIANGLES)
	var side := SurfaceTool.new()
	side.begin(Mesh.PRIMITIVE_TRIANGLES)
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
	var ww := 0.32
	for i in n - 1:
		_quad(top, lefts[i], rights[i], rights[i + 1], lefts[i + 1], Vector2(0, dist[i]), Vector2(width, dist[i + 1]), true)
		for sgn in [-1.0, 1.0]:
			var e0: Vector3 = lefts[i] if sgn < 0 else rights[i]
			var e1: Vector3 = lefts[i + 1] if sgn < 0 else rights[i + 1]
			var o0: Vector3 = e0 + (e0 - pts[i]).normalized() * ww
			var o1: Vector3 = e1 + (e1 - pts[i + 1]).normalized() * ww
			var up := Vector3(0, wall_h, 0)
			# inner face of the wall, its top, its outer face down to the base
			_quad(side, e0, e1, e1 + up, e0 + up, Vector2(dist[i], 0), Vector2(dist[i + 1], wall_h), sgn < 0)
			_quad(side, e0 + up, e1 + up, o1 + up, o0 + up, Vector2(dist[i], wall_h), Vector2(dist[i + 1], wall_h + ww), sgn < 0)
			var b0 := Vector3(o0.x, bottoms[i], o0.z)
			var b1 := Vector3(o1.x, bottoms[i + 1], o1.z)
			_quad(side, o0 + up, o1 + up, b1, b0, Vector2(dist[i], wall_h + ww), Vector2(dist[i + 1], wall_h + ww + (o0.y + wall_h - bottoms[i])), sgn < 0)
	top.generate_normals()
	side.generate_normals()
	return {"top": top.commit(), "side": side.commit(), "left": lefts, "right": rights, "dist": dist}

static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, uv0: Vector2, uv1: Vector2, flip := false) -> void:
	var ua := Vector2(uv0.x, uv0.y)
	var ub := Vector2(uv1.x, uv0.y)
	var uc := Vector2(uv1.x, uv1.y)
	var ud := Vector2(uv0.x, uv1.y)
	var tri := [[a, ua], [b, ub], [c, uc], [a, ua], [c, uc], [d, ud]]
	if flip:
		tri = [[a, ua], [c, uc], [b, ub], [a, ua], [d, ud], [c, uc]]
	for t in tri:
		st.set_uv(t[1])
		st.add_vertex(t[0])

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

# ---------- loose rocks ----------
static func rock(size: Vector3, sd: int) -> ArrayMesh:
	var sm := SphereMesh.new()
	sm.radial_segments = 14
	sm.rings = 9
	var arr := sm.get_mesh_arrays()
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var n := noise()
	for i in v.size():
		var p := v[i]
		var k := 1.0 + n.get_noise_3d(p.x * 6.0 + sd * 11.0, p.y * 6.0, p.z * 6.0) * 0.45
		p = p * k
		p.y = maxf(p.y, -0.35)
		# flatten into facets
		p = (p * 3.0).floor() / 3.0 * 0.35 + p * 0.65
		v[i] = p * size * 2.0
	arr[Mesh.ARRAY_VERTEX] = v
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	for i in idx:
		st.set_uv(Vector2(v[i].x, v[i].z))
		st.add_vertex(v[i])
	st.generate_normals()
	return st.commit()

# a disc of paving (plazas, platforms)
static func disc(radius: float, y: float, segs := 40) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in segs:
		var a0 := TAU * i / segs
		var a1 := TAU * (i + 1) / segs
		var p0 := Vector3(cos(a0) * radius, y, sin(a0) * radius)
		var p1 := Vector3(cos(a1) * radius, y, sin(a1) * radius)
		for p in [Vector3(0, y, 0), p0, p1]:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(p.x, p.z))
			st.add_vertex(p)
	return st.commit()

# a round wall ring (platform edges), block UVs in metres
static func ring_wall(r_in: float, r_out: float, y0: float, y1: float, segs := 40) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var circ := TAU * r_out
	for i in segs:
		var a0 := TAU * i / segs
		var a1 := TAU * (i + 1) / segs
		var u0 := circ * i / segs
		var u1 := circ * (i + 1) / segs
		var o0 := Vector3(cos(a0), 0, sin(a0))
		var o1 := Vector3(cos(a1), 0, sin(a1))
		# outer face
		_quad(st, o0 * r_out + Vector3(0, y1, 0), o1 * r_out + Vector3(0, y1, 0), o1 * r_out + Vector3(0, y0, 0), o0 * r_out + Vector3(0, y0, 0), Vector2(u0, 0), Vector2(u1, y1 - y0), true)
		# top
		_quad(st, o0 * r_in + Vector3(0, y1, 0), o1 * r_in + Vector3(0, y1, 0), o1 * r_out + Vector3(0, y1, 0), o0 * r_out + Vector3(0, y1, 0), Vector2(u0, 0), Vector2(u1, r_out - r_in), true)
	st.generate_normals()
	return st.commit()
