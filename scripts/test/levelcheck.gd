extends Node
# Checks every expedition level: where the girl can walk at low and high tide, and whether every
# item can be reached from where she lands. Writes a map per level to res://shots/lvl_<id>_walk.png
# and dumps the ground heights for Blender to res://blender/levels.json.
#   godot --headless --path . res://scripts/test/levelcheck.tscn [-- --only=winter,pear]
# With --places it looks at the islands as they are played, hidden places and all (Places), and writes nothing for Blender:
# where to stand to draw, what is under the crosses, the rooms, and the parts of every puzzle.

func _ready() -> void:
	G.start_new()
	var dump := {}
	var all_ok := true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://shots"))
	var only: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.substr(7).split(",")
	var played := OS.get_cmdline_user_args().has("--places")
	if not only.is_empty() and not played:
		dump = JSON.parse_string(FileAccess.get_file_as_string("res://blender/levels.json"))
	for lid in Levels.LIST:
		if not only.is_empty() and not lid in only:
			continue
		var ex := Expedition.new()
		ex.def = (Levels.DEFS[lid] if not played else Places.def(lid)).duplicate()
		if played:
			ex.def["items"] = (ex.def.items as Array) + _parts(ex.def)
		ex.id = lid
		add_child(ex)
		ex._ground()
		ex._grid()
		var res := {}
		for tide_name in ["low", "high"]:
			ex.tide = World.LOW_TIDE if tide_name == "low" else World.HIGH_TIDE
			ex._update_grid(true)
			res[tide_name] = _flood(ex)
		var sp: Vector3 = ex.def.start
		print("== ", lid, "  start cell ok low=", ex.cell_ok(ex.cell_of(sp)) if true else false)
		var img := Image.create(ex.nx, ex.nz, false, Image.FORMAT_RGB8)
		var h: PackedFloat32Array = ex.ground.h
		for j in ex.nz:
			for i in ex.nx:
				var k := j * ex.nx + i
				var y := h[k]
				var c := Color(0.05, 0.12, 0.2)
				if y > World.LOW_TIDE - 0.5:
					c = Color(0.15, 0.3, 0.4)
				if ex.static_ok[k] == 1:
					c = Color(0.35, 0.33, 0.28)
				if res.low.has(k) and res.high.has(k):
					c = Color(0.55, 0.75, 0.45)
				elif res.low.has(k):
					c = Color(0.85, 0.75, 0.4)
				elif res.high.has(k):
					c = Color(0.4, 0.6, 0.85)
				if ex.static_ok[k] == 0 and y > 0.0 and ex._blocked(ex.org.x + i * Levels.STEP, ex.org.y + j * Levels.STEP, 0.15):
					c = Color(0.6, 0.2, 0.2)
				img.set_pixel(i, j, c)
		var inside := Vector2.INF
		if played:
			ex.tide = World.LOW_TIDE
			ex._update_grid(true)
		for it in ex.def.items:
			if it.t == "door" and it.get("into", false):
				inside = it.to
		for it in ex.def.items:
			var p: Vector2 = it.p
			var reach := ""
			for tn in ["low", "high"]:
				if it.get("room", false):
					if _near(ex, _flood_from(ex, inside), p, float(it.get("reach", Expedition.PROMPT_R))):
						reach += tn + " "
				elif _near(ex, res[tn], p, float(it.get("reach", Expedition.PROMPT_R))):
					reach += tn + " "
			var tag := str(it.get("id", it.t))
			if reach == "":
				all_ok = false
				print("   UNREACHABLE ", tag, " at ", p, " ground ", snappedf(ex.height_at(p.x, p.y), 0.01))
			else:
				print("   ok ", tag.rpad(16), reach)
			var stand = ex._nearest_open(ex.cell_of(Vector3(it.to.x, 0, it.to.y))) if it.t == "door" else null
			if it.t == "door" and (stand == null or Vector2(ex.cell_pos(stand).x - it.to.x, ex.cell_pos(stand).z - it.to.y).length() > 1.7):
				all_ok = false
				print("   A DOOR PUTS HER INSIDE SOMETHING at ", it.to)
			var ci := ex.cell_of(Vector3(p.x, 0, p.y))
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var q := ci + Vector2i(dx, dy)
					if q.x >= 0 and q.y >= 0 and q.x < ex.nx and q.y < ex.nz:
						img.set_pixel(q.x, q.y, Color(1, 0.2, 1) if reach == "" else Color(1, 1, 1))
		var rnd: Dictionary = ex.def.get("random", {})
		for kind in ["glass", "dig"]:
			for sp2 in rnd.get(kind, []):
				var p2 := Vector2(sp2[0], sp2[1])
				if not _near(ex, res.low, p2) and not _near(ex, res.high, p2):
					all_ok = false
					print("   UNREACHABLE random ", kind, " at ", p2, " ground ", snappedf(ex.height_at(p2.x, p2.y), 0.01))
		for hz in ex.def.get("hazards", []):
			for pt in hz.pts:
				var ci := ex.cell_of(Vector3(pt.x, 0, pt.y))
				img.set_pixel(ci.x, ci.y, Color(0.6, 0.2, 0.9))
				for tn in ["low", "high"]:
					ex.tide = World.LOW_TIDE if tn == "low" else World.HIGH_TIDE
					ex._update_grid(true)
					if not ex.can_stand(Vector3(pt.x, ex.height_at(pt.x, pt.y), pt.y), true):
						print("   hazard point not standable at ", tn, " tide ", pt)
		var sc := ex.cell_of(sp)
		for dy in range(-2, 3):
			for dx in range(-2, 3):
				img.set_pixel(clampi(sc.x + dx, 0, ex.nx - 1), clampi(sc.y + dy, 0, ex.nz - 1), Color(1, 0.3, 0.1))
		if played:
			img.resize(ex.nx * 4, ex.nz * 4, Image.INTERPOLATE_NEAREST)
			img.save_png("res://shots/pl_%s_walk.png" % lid)
			ex.queue_free()
			continue
		img.resize(ex.nx * 4, ex.nz * 4, Image.INTERPOLATE_NEAREST)
		img.save_png("res://shots/lvl_%s_walk.png" % lid)
		var hl: Array = []
		for v in h:
			hl.append(snappedf(v, 0.001))
		var pieces: Array = []
		for pc in ex.def.pieces:
			var q := {"k": pc.k, "p": [pc.p.x, pc.p.y, pc.p.z], "rot": float(pc.get("rot", 0.0)), "s": float(pc.get("s", 1.0))}
			if pc.has("top"):
				q["top"] = [pc.top.x, pc.top.y]
			if pc.has("len"):
				q["len"] = float(pc.len)
			if pc.has("r"):
				q["r"] = [pc.r.x, pc.r.y]
			for flag in ["broken", "sign"]:
				if pc.has(flag):
					q[flag] = true
			pieces.append(q)
		var ramps: Array = []
		var cuts: Array = []
		for gr in ex.def.ground:
			if gr.t == "cut":
				cuts.append([gr.c.x, gr.c.y, gr.r.x, gr.r.y, gr.h])
			if gr.t == "ramp":
				var pts: Array = []
				for pt in gr.pts:
					pts.append([pt.x, pt.y, pt.z])
				ramps.append({"w": gr.w, "pts": pts})
		var blocks: Array = []
		for b in ex.def.get("blocks", []):
			blocks.append(b)
		var src: Array = []
		for v in ex.ground.src:
			src.append(v)
		dump[lid] = {"nx": ex.nx, "nz": ex.nz, "ox": ex.org.x, "oz": ex.org.y, "step": Levels.STEP, "h": hl, "src": src,
			"palette": ex.def.palette, "under": ex.def.has("under"), "pieces": pieces, "ramps": ramps, "blocks": blocks, "cuts": cuts, "keep": _keep_clear(ex)}
		ex.queue_free()
	if played:
		print("ALL REACHABLE" if all_ok else "SOME UNREACHABLE")
		get_tree().quit()
		return
	var f := FileAccess.open("res://blender/levels.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(dump))
	f.close()
	print("ALL REACHABLE" if all_ok else "SOME UNREACHABLE")
	get_tree().quit()

# places no plant may cover: [x, z, radius] for everything you can pick up, creatures' beats and the landing
func _keep_clear(ex) -> Array:
	var out: Array = []
	for it in ex.def.items:
		out.append([it.p.x, it.p.y, 0.8])
	var rnd: Dictionary = ex.def.get("random", {})
	for kind in ["glass", "dig"]:
		for q in rnd.get(kind, []):
			out.append([float(q[0]), float(q[1]), 0.6])
	for hz in ex.def.get("hazards", []):
		for i in hz.pts.size():
			var a: Vector2 = hz.pts[i]
			var b: Vector2 = hz.pts[(i + 1) % hz.pts.size()]
			var n := maxi(1, int(a.distance_to(b) / 0.8))
			for k in n:
				var q := a.lerp(b, float(k) / n)
				out.append([q.x, q.y, 0.45])
	out.append([ex.def.start.x, ex.def.start.z, 1.3])
	out.append([ex.def.boat.x, ex.def.boat.z, 2.6])
	return out

func _parts(d: Dictionary) -> Array:
	var out: Array = []
	if not d.has("puzzle"):
		return out
	for k in d.puzzle["keys"] + d.puzzle.get("things", []) + ([d.puzzle.hear] if d.puzzle.has("hear") else []):
		var room: bool = k in d.puzzle["keys"] or k.get("room", false) or (d.puzzle.has("hear") and k == d.puzzle.hear)
		out.append({"t": "part", "id": str(k.get("model", "part")), "p": (k.p as Vector2) + (Places.ROOM if room else Vector2.ZERO), "room": room, "reach": k.get("reach", Expedition.PROMPT_R)})
	return out

var _rooms := {}
func _flood_from(ex, p: Vector2) -> Dictionary:
	if not _rooms.has(ex.id):
		var was: Vector3 = ex.def.start
		ex.def["start"] = Vector3(p.x, 0, p.y)
		_rooms[ex.id] = _flood(ex)
		ex.def["start"] = was
	return _rooms[ex.id]

func _flood(ex) -> Dictionary:
	var seen := {}
	var sp: Vector3 = ex.def.start
	var s = ex._nearest_open(ex.cell_of(sp))
	if s == null:
		return seen
	var q: Array = [s]
	seen[s.y * ex.nx + s.x] = true
	# and wherever a door leads to
	for it in ex.def.items:
		if it.t == "door":
			var o = ex._nearest_open(ex.cell_of(Vector3(it.to.x, 0, it.to.y)))
			if o != null and not seen.has(o.y * ex.nx + o.x):
				seen[o.y * ex.nx + o.x] = true
				q.append(o)
	while not q.is_empty():
		var c: Vector2i = q.pop_back()
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + o
			if ex.cell_ok(n):
				var k: int = n.y * ex.nx + n.x
				if not seen.has(k):
					seen[k] = true
					q.append(n)
	return seen

func _near(ex, seen: Dictionary, p: Vector2, reach := Expedition.PROMPT_R) -> bool:
	var r := int(ceil(reach / Levels.STEP))
	var c: Vector2i = ex.cell_of(Vector3(p.x, 0, p.y))
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var q := c + Vector2i(dx, dy)
			if q.x < 0 or q.y < 0 or q.x >= ex.nx or q.y >= ex.nz:
				continue
			var wp: Vector3 = ex.cell_pos(q)
			if Vector2(wp.x - p.x, wp.z - p.y).length() > reach - 0.15:
				continue
			if seen.has(q.y * ex.nx + q.x):
				return true
	return false
