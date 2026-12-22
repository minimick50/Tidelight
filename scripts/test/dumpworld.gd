extends Node
# Writes the island's layout (heights, roads, piers, plaza, dock) to blender/world.json so the
# Blender island is built on exactly the ground the game plays on.

func _ready() -> void:
	G.start_new()
	var w := World.new()
	add_child(w)
	w.build()
	var land: Dictionary = w.land
	var h: PackedFloat32Array = land.h
	var hl := []
	for v in h:
		hl.append(snappedf(v, 0.001))
	var roads := []
	for r in MapData.ROADS:
		var ctrl: Array = MapData.LANES[r.lane].pts.slice(r.from, r.to + 1)
		var pts := Geo.spline(ctrl, 0.35)
		var pl := []
		var bl := []
		for p in pts:
			pl.append([p.x, p.y, p.z])
			var g := w.ground_y(p.x, p.z)
			bl.append(maxf(minf(g, p.y - 0.75), Geo.SEABED))
		roads.append({"lane": r.lane, "pts": pl, "bottoms": bl, "width": r.width, "zone": int(r.zone)})
	var o = land.origin
	var pads := []
	for q in MapData.PADS:
		pads.append([q[0].x, q[0].y, q[0].z, int(q[1]), q.size() > 2])
	var lanes := {}
	for k in ["flats", "sea", "channel", "landing", "swell", "wade"]:
		var ln := []
		for q in Geo.spline(MapData.LANES[k].pts, 0.6):
			ln.append([q.x, q.y, q.z])
		lanes[k] = ln
	var mud := []
	for m in MapData.MUD:
		mud.append([m.c.x, m.c.y, m.r.x, m.r.y])
	# buildings, people and anything else plants must keep clear of: [x, z, radius]
	var keep := []
	for q in [[MapData.LH, 2.6], [MapData.COTTAGE, 2.4], [MapData.WORKSHOP, 2.8], [MapData.STATION, 1.7], [MapData.POOL, 1.8], [MapData.DOOR, 1.4],
			[MapData.KEEPER_HOME, 1.0], [MapData.GIRL_HOME, 1.2], [MapData.HUT, 2.0], [MapData.TREE, 1.7], [MapData.STONES, 3.5], [MapData.BENCH + Vector3(0.1, 0, 0.7), 1.7],
			[MapData.ARCH + Vector3(-3.0, 0, 0), 1.6], [MapData.ARCH + Vector3(3.0, 0, 0), 1.6], [MapData.CRYSTALS, 2.7]]:
		keep.append([q[0].x, q[0].z, q[1]])
	var out := {"land": {"h": hl, "nx": land.nx, "nz": land.nz, "ox": o.x, "oz": o.y, "step": land.step},
		"roads": roads, "pads": pads, "lanes": lanes, "mud": mud, "keep": keep, "seabed": Geo.SEABED, "plateau": MapData.PLATEAU,
		"plaza": {"c": [-0.2, -1.2], "r": 5.0, "sx": 1.4},
		"west": {"p": [MapData.WEST_PLATFORM.x, MapData.WEST_PLATFORM.y, MapData.WEST_PLATFORM.z], "r": MapData.WEST_PLATFORM_R},
		"dock": {"y": MapData.DOCK_Y, "x1": 7.8, "x0": 16.0, "z": 1.4}}
	var f := FileAccess.open(ProjectSettings.globalize_path("res://blender/world.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(out))
	f.close()
	print("dumped ", hl.size(), " heights, ", roads.size(), " roads")
	get_tree().quit()
