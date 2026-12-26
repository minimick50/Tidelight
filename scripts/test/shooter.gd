extends Node
# Scripted camera for checking how the game looks. It runs a list of steps and only draws the frames
# it saves, so it stays quick on a machine with no graphics card.
#   godot --path . -- "--test-shoot=isle=reef;snap=reef_land;cam=0,0,58;snap=reef_all"
# Steps (separated by ";"):
#   isle=<level>[,day]   sail to an island and stand on the beach
#   home=<day>[,none]    the home island on that day, with defences built (none = no defences)
#   load=<file>[,night]   a real saved game (tools/dev/saves, or one out of a long play: $S/ck/<name>/…/saves)
#   night=<day>          the same, then light the lamps and start that night
#   cam=x,z,dist         look at a point          cam=home    the view for comparing     cam=start   what the game shows on its own
#   met   all   every creature met; everything found, befriended and woken
#   eye=x,y,z,tx,ty,tz[,fov]   a camera of its own, standing at one point and looking at another (for story pictures)
#   sky=night|dusk|day,right,up[,cover]   after eye: a sky behind it, with the moon or the sun so many degrees beside the middle and above the horizon
#   put=model,x,y,z,size,yaw   stand a model somewhere, with a warm light in it if its name starts with lighthouse
#   parts=-a,+b          hide or show named parts of the thing put down last (or of the boss)     pose=name,seconds   hold it in a pose
#   glow=x,y,z,range,colour,energy   a light of its own
#   who=model,x,z,size,yaw[,pose]   stand somebody on the ground, alive (on a trip too)
#   kneel=1              the First Keeper, wherever he has been put with spawn, goes down on one knee with his lamp lit
#   heights=x0,x1,z0,z1   write the heights of the ground there, every half metre
#   slay=1               everything out there drops, no more waves come, and the night is won
#   bars=off             no health bars
#   weather=fair|grey|rain|mist|own      from the next home=, isle= or night= on (without it every day is fair)
#   near=kind,dist       the camera over the first creature of that kind
#   find=model,dist      the camera on anybody, by the name of the model: keeper, girl, seal, trader, osk, wild_otter...
#   follow=girl|enemy|boss|none     great=dist   look at the great one that is out, from so far away
#   tday=0..1            time of day on a trip    tide=low|high
#   lit=all              light every lantern on the island
#   goto=x,z             walk the girl there on a trip
#   dusk=a,b             set the light: a night, b dusk
#   wait=seconds         let the game run on, without drawing     fast=n   game speed while waiting
#   enemies=n            wait until n creatures are out
#   spawn=kind,lane,metres_along
#   flare=x,z  strike=x,z  splash=x,z  snuff=n     fx=puff,x,y,z   one effect (away from the girl, on a trip)
#   folk=n               everybody on the islands met, with n favours done for each
#   call=method[,args]   call something on the game     exp=method[,args]   on the trip
#   door=1               everything before a door on the island is done, and she goes through it
#   scene=<id>,<page>    a cutscene, held at a page     parcel=<day>   the presents of the Long Watch
#   harbour=all          everything in the harbour is built
#   set=key,value        change the saved state (numbers, true/false or text)
#   joy=a,down,…  stick=x,y,s   the buttons and the left stick of a controller (DECK=1 tools/dev/shot.sh: as on a Steam Deck)
#   press=Text           press a button in the open page   close   close every page
#   hide=<class or name>   take something out of the picture
#   hud=on|off           size=n  scale the picture is saved at (1 = full)
#   fort=rod:3:mast@4,…   exactly these defences: kind, level, masterwork, pad
#   brief=n  dark=a+b  shell=kind,x,z   the page before the night with n dares chosen; dark lanterns by the door; a flare that has come down
#   new=1                a new game, with every card a new player is shown
#   title=1   advice=1   boot=method   the title screen, the Keeper's advice, a page of the menu (open_settings, open_howto)     between=s   a wave can be called, s seconds before it is due
#   snap=name            save a picture

var main
var shots_dir := "user://shots/"
var fast := 1.0
var last_put: Node3D
var save_scale := 1.0

const BUILD_ORDER := [[0, "harpoon"], [3, "bell"], [5, "harpoon"], [9, "harpoon"], [11, "bell"], [2, "harpoon"], [10, "harpoon"],
	[4, "lamp"], [13, "watch"], [14, "harpoon"], [1, "lamp"], [6, "bell"], [7, "harpoon"], [8, "harpoon"], [12, "watch"], [15, "harpoon"], [16, "bell"],
	[17, "mortar"], [18, "harpoon"], [19, "mortar"], [20, "net"], [21, "mortar"],
	[22, "watch"], [23, "lamp"], [24, "harpoon"], [25, "net"], [26, "mortar"],
	[27, "prism"], [28, "sing"], [29, "wave"], [30, "mortar"], [31, "harpoon"]]

func run(m, spec: String) -> void:
	main = m
	var od := OS.get_environment("SHOT_DIR")
	if od != "":
		shots_dir = od.trim_suffix("/") + "/"
	DirAccess.make_dir_recursive_absolute(shots_dir)
	Weather.force = "fair"           # so that pictures of different days can be laid side by side
	RenderingServer.render_loop_enabled = false
	get_viewport().disable_3d = true
	for raw in spec.split(";", false):
		var s := raw.strip_edges()
		var key := s
		var val := ""
		var eq := s.find("=")
		if eq >= 0:
			key = s.substr(0, eq)
			val = s.substr(eq + 1)
		var t0 := Time.get_ticks_msec()
		await _step(key, val)
		print("step %s=%s  %.1fs" % [key, val, (Time.get_ticks_msec() - t0) * 0.001])
	RenderingServer.render_loop_enabled = true

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func _run_for(s: float) -> void:
	var left := s
	Engine.time_scale = fast
	while left > 0.0:
		await get_tree().process_frame
		left -= get_process_delta_time()
	Engine.time_scale = 1.0

func _ex():
	if main.game == null:
		return null
	for c in main.game.get_children():
		if c is Expedition:
			return c
	return null

func _cam() -> Cam3D:
	var ex = _ex()
	return ex.cam if ex else main.game.rig

var owns: Array = []
var extra := {}

func _parse(s: String):
	if s.is_valid_int():
		return int(s)
	if s.is_valid_float():
		return float(s)
	if s == "true":
		return true
	if s == "false":
		return false
	return s

func _step(key: String, val: String) -> void:
	var a := val.split(",", false)
	var game: Game = main.game
	match key:
		"title":
			main.show_title()
			await _run_for(1.5)
		"isle":
			await _isle(a[0], int(a[1]) if a.size() > 1 else 0)
		"new":
			# a new game on its first morning, with nothing seen or closed yet
			G.start_new()
			G.state.day = int(val)
			main.start_game()
			await _run_for(2.5)
			game = main.game
		"home", "night":
			await _home(int(a[0]), not (a.size() > 1 and a[1] == "none"))
			if key == "night":
				await _start_night()
		"load":
			# a real saved game, on its own morning; load=<file>,night starts the night as well
			DirAccess.make_dir_recursive_absolute(G.SAVE_DIR)
			DirAccess.copy_absolute(a[0], G.SAVE_DIR + a[0].get_file())
			if not G.load_save(a[0].get_file()):
				print("ERROR no such save ", a[0])
				return
			await _begin()
			if a.size() > 1 and a[1] == "night":
				await _start_night()
		"cam":
			var c := _cam()
			c.follow = null
			if val == "home":
				c.focus(Vector3(0, 2.0, 14.6), 74.0)      # (as it was when the pictures to compare with were first taken)
			elif val == "start":
				game.look_home()
			else:
				c.focus(Vector3(float(a[0]), 1.5, float(a[1])), float(a[2]))
			c.snap()
		"bars":
			for e in game.dir.enemies:
				e.bar.scale = Vector3.ZERO
		"put":
			var m := ModelLib.make(a[0])
			(_ex() if _ex() else game.world).add_child(m)
			last_put = m
			m.position = Vector3(float(a[1]), float(a[2]), float(a[3]))
			m.scale = Vector3.ONE * float(a[4])
			m.rotation_degrees.y = float(a[5])
			if a[0].begins_with("lighthouse"):
				var l := OmniLight3D.new()
				l.light_color = Color(1.0, 0.78, 0.45)
				l.omni_range = 16.0
				l.light_energy = 6.0
				l.position = m.position + Vector3(0.0, 7.4 * float(a[4]), 0.0)
				game.world.add_child(l)
		"parts":
			# take pieces off the thing put down last (or the boss, if nothing was), or show them again
			var on = last_put if is_instance_valid(last_put) else game.dir.boss_ref.pup.model
			for q in a:
				var pc: Node = on.find_child(q.substr(1), true, false)
				if pc:
					(pc as Node3D).visible = q.begins_with("+")
		"pose":
			for ap in last_put.find_children("*", "AnimationPlayer", true, false):
				ap.play(a[0])
				ap.seek(float(a[1]) if a.size() > 1 else 0.0, true)
				ap.speed_scale = 0.0
		"glow":
			var gl := OmniLight3D.new()
			gl.light_color = Color(a[4])
			gl.omni_range = float(a[3])
			gl.light_energy = float(a[5]) if a.size() > 5 else 4.0
			gl.position = Vector3(float(a[0]), float(a[1]), float(a[2]))
			(_ex() if _ex() else game.world).add_child(gl)
		"weather":
			# from the next day or trip on: fair, grey, rain, mist, or own (what the day has)
			Weather.force = "" if val == "own" else val
		"near":
			# the camera over the first one of a kind that is out: near=brig,16
			for e in game.dir.enemies:
				if is_instance_valid(e) and e.kind == a[0]:
					var cn := _cam()
					cn.follow = null
					cn.focus(e.position + Vector3(0, 1.0 + e.pup.alt, 0), float(a[1]))
					cn.snap()
					break
		"find":
			# the camera on whoever or whatever is played by a model: find=keeper,8
			for p in main.find_children("*", "Puppet", true, false) + main.find_children("*", "Node3D", true, false).filter(func(n): return n is Puppet):
				if p.model_name == a[0] and p.is_visible_in_tree():
					var cf := _cam()
					cf.follow = null
					cf.focus(p.global_position + Vector3(0, 0.5, 0), float(a[1]))
					cf.snap()
					print("found ", a[0], " at ", p.global_position.snapped(Vector3.ONE * 0.1))
					break
		"who":
			var there = _ex() if _ex() else game.world
			var p := Puppet.new()
			p.position = Vector3(float(a[1]), there.height_at(float(a[1]), float(a[2])) if _ex() else there.ground_y(float(a[1]), float(a[2])), float(a[2]))
			there.add_child(p)
			p.setup(null, a[0], float(a[3]), 0.7)
			p.face_moves = false
			p.body.rotation_degrees.y = float(a[4])
			if a.size() > 5:
				p.pose = a[5]
		"tops":
			# what a stone dropped from the sky would land on, counting the scenery that is only there to be looked at: tops=x0,x1,z0,z1
			var tris: Array = []
			for mi in game.world.find_children("*", "MeshInstance3D", true, false):
				var bb: AABB = mi.global_transform * mi.get_aabb()
				if mi.mesh is ArrayMesh and bb.position.x < float(a[1]) and bb.end.x > float(a[0]) and bb.position.z < float(a[3]) and bb.end.z > float(a[2]) and bb.size.y > 0.4 and bb.size.x > 4.0:
					var tm: TriangleMesh = mi.mesh.generate_triangle_mesh()
					if tm:
						tris.append([mi.global_transform.affine_inverse(), tm, mi.global_transform])
			for z in range(int(float(a[2]) * 2), int(float(a[3]) * 2) + 1):
				var line := "%6.1f |" % (z * 0.5)
				for x in range(int(float(a[0]) * 2), int(float(a[1]) * 2) + 1):
					var top := -9.0
					for q in tris:
						var hit: Dictionary = q[1].intersect_ray(q[0] * Vector3(x * 0.5, 30.0, z * 0.5), (q[0].basis * Vector3.DOWN).normalized())
						if not hit.is_empty():
							top = maxf(top, (q[2] * hit.position).y)
					line += "%6.2f" % top if top > -8.0 else "     ."
				print(line)
		"stroll":
			# stroll=girl,12.0,1.12,1.4 : somebody walks there by the road, as they would in the game
			var who: Node3D = game.get(a[0])
			var there := Vector3(float(a[1]), float(a[2]), float(a[3]))
			who.walk(game.road_route(who.position, there))
		"heights":
			for z in range(int(float(a[2]) * 2), int(float(a[3]) * 2) + 1):
				var row := "%6.1f |" % (z * 0.5)
				for x in range(int(float(a[0]) * 2), int(float(a[1]) * 2) + 1):
					row += "%6.2f" % (_ex().height_at(x * 0.5, z * 0.5) if _ex() else game.world.ground_y(x * 0.5, z * 0.5))
				print(row)
		"slay":
			game.dir.spawn_list.clear()
			game.dir.wave = game.dir.waves.size() - 1
			# a great one goes last
			var order := game.dir.enemies.duplicate()
			order.sort_custom(func(x, y): return int(x.kind in Enemy.BOSSES) < int(y.kind in Enemy.BOSSES))
			for e in order:
				if is_instance_valid(e) and not e.dead:
					e.hide_t = 0.0
					e.falls = 1
					e.hurt(1e9, "tide")
			for e in game.dir.enemies.duplicate():
				if is_instance_valid(e) and not e.dead:
					e.hurt(1e9, "tide")
		"kneel":
			for e in game.dir.enemies.duplicate():
				if e.kind == "firstkeeper":
					e.pup.body.rotation_degrees.y = float(a[1]) if a.size() > 1 else e.pup.body.rotation_degrees.y
					game.dir._kneels(e)
					game.light_his_lamp(game.kneeling)
					e.visible = false
		"eye":
			var e := Camera3D.new()
			e.fov = float(a[6]) if a.size() > 6 else 40.0
			e.far = 400.0
			add_child(e)
			e.global_position = Vector3(float(a[0]), float(a[1]), float(a[2]))
			e.look_at(Vector3(float(a[3]), float(a[4]), float(a[5])))
			e.make_current()
			Gfx.fit_shadows(e.global_position.distance_to(Vector3(float(a[3]), float(a[4]), float(a[5]))) + 10.0)
		"sky":
			# after eye=: sky=night|dusk|day,<degrees to the right>,<degrees up>[,cover[,moon size[,shift]]]
			var cam := get_viewport().get_camera_3d()
			var fwd := -cam.global_basis.z
			var yaw := atan2(fwd.x, -fwd.z) + deg_to_rad(float(a[1]) if a.size() > 1 else 0.0)
			var high := deg_to_rad(float(a[2]) if a.size() > 2 else 20.0)
			var ball := MeshInstance3D.new()
			var sm := SphereMesh.new()
			sm.radius = 380.0
			sm.height = 760.0
			ball.mesh = sm
			var mat := ShaderMaterial.new()
			mat.shader = load("res://scripts/test/sky.gdshader")
			mat.set_shader_parameter("night", 1.0 if a[0] == "night" else 0.0)
			mat.set_shader_parameter("dusk", 1.0 if a[0] == "dusk" else 0.0)
			mat.set_shader_parameter("lamp", Vector3(sin(yaw) * cos(high), sin(high), -cos(yaw) * cos(high)))
			for i in [["cover", 3], ["moon_size", 4], ["shift", 5]]:
				if a.size() > i[1]:
					mat.set_shader_parameter(i[0], float(a[i[1]]))
			ball.material_override = mat
			ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			cam.add_child(ball)
			ball.global_basis = Basis()
			cam.far = 800.0
		"great":
			for e in main.game.dir.enemies:
				if e.kind in Enemy.BOSSES:
					main.game.rig.focus(e.position + Vector3(0, 2.0 + e.pup.alt, 0), float(val))
					main.game.rig.snap()
		"follow":
			var c := _cam()
			c.follow = null
			match val:
				"girl": c.follow = _ex().girl if _ex() else game.girl
				"event":
					var hh: Happening = _ex().happening
					var at: Vector3 = hh.crab.position if hh.crab else (hh.crabs[0].position if not hh.crabs.is_empty() else (hh.line[0][0].position if not hh.line.is_empty() else Vector3.ZERO))
					for q in _ex().items:
						if q.t == "event" and not q.has("folk"):
							at = q.node.position
							break
					_ex().girl.position = at + Vector3(-1.3, 0, 0.9)
					_ex().girl.position.y = _ex().height_at(_ex().girl.position.x, _ex().girl.position.z)
					c.follow = _ex().girl
				"enemy": c.follow = game.dir.enemies[0] if game.dir.enemies.size() > 0 else null
				"boss":
					for e in game.dir.enemies:
						if e.kind == "boss":
							c.follow = e
			await _frames(2)
			c.snap()
		"tday":
			var ex = _ex()
			ex.tday = float(val)
			await _run_for(0.4)
		"tide":
			var ex = _ex()
			if ex:
				var v := World.LOW_TIDE if val == "low" else World.HIGH_TIDE
				ex.tide_a = v
				ex.tide_b = v
				ex.tide = v
				ex._apply_tide()
			else:
				game.world.set_tide(World.LOW_TIDE if val == "low" else World.HIGH_TIDE, true)
			await _run_for(0.2)
		"do":
			# what comes of using something, straight away: do=reef_s1 draws it, do=reef_hid opens it, do=x_reef digs
			var exd = _ex()
			for it in exd.items.duplicate():
				if str(it.get("id", "")) == val:
					exd.girl.position = (it.node as Node3D).position + Vector3(0, 0, 0.8)
					exd.cam.snap()
					match str(it.t):
						"sight":
							exd._draw_it(it)
						"xmark":
							exd._dig_up(it)
						"chest":
							exd._open(it)
			await _frames(4)
		"solve":
			# the next so many steps of the puzzle of the place, one after another: solve=3, or solve=99 for all of it
			var pz: Puzzle = _ex().puzzle
			for i in int(val):
				var it = pz.next()
				if it == null:
					break
				if it.has("stand"):
					_ex().girl.position = it.stand
				elif pz.q.k == "pump":
					pz.did(it)
				else:
					it["room"] = true
					pz.use(it)
				await _run_for(0.7)
		"send":
			# the seal goes for the nearest thing in the water; send=1.5 stops the clock that long after
			var exs = _ex()
			var near = null
			for it in exs.items:
				if it.t == "sunk" and (near == null or it.node.position.distance_to(exs.girl.position) < near.node.position.distance_to(exs.girl.position)):
					near = it
			if near != null:
				var by = exs._nearest_open(exs.cell_of(near.node.position))
				if by != null:
					exs.girl.position = exs.cell_pos(by)
				exs.cam.snap()
				exs._send_seal(near)
				await _run_for(float(val))
		"where":
			# which parts of the puzzle she can walk to from where she stands
			var exw = _ex()
			for it in exw.puzzle.keys:
				var c0 = exw._nearest_open(exw.cell_of(exw.girl.position))
				var c1 = exw._nearest_open(exw.cell_of(it.node.position))
				var way = exw.grid.get_id_path(c0, c1, true) if c0 != null and c1 != null else []
				print("where: from %s to key %d at %s: %d steps, ends %.1f m off" % [exw.girl.position, int(it.n), it.node.position, way.size(), exw.cell_pos(way[-1]).distance_to(it.node.position) if not way.is_empty() else -1.0])
		"fired":
			# until a defence of that kind goes off, and so many seconds more: fired=rod,0.1
			var gg: Game = main.game
			var ks := val.split(",")
			var tk: Tower = null
			for q in gg.dir.towers.values():
				if q.kind == ks[0]:
					tk = q
			var had := tk.shots
			var gu := 0
			while is_instance_valid(tk) and tk.shots == had and gu < 1500:
				await _frames(1)
				gu += 1
			await _run_for(float(ks[1]) if ks.size() > 1 else 0.05)
		"lose":
			# the page after a lost night: lose=crab
			main.game.dir.stats["through"] = {val: 9}
			main.game._on_night_lost()
			await _run_for(1.2)
		"offer":
			# the page to build from at a pad, with one picked: offer=tin,12
			var of := val.split(",")
			main.game.select_pad(-1)
			BuildPanel.last = of[0]
			main.game.select_pad(int(of[1]))
			await _run_for(0.4)
		"late":
			# the page somebody sees who comes back with an older save
			for k in Arms.KINDS:
				G.state.unlock_seen.erase(k)
			for k in Game.SINCE:
				G.state.unlock_seen.erase(k)
			if val == "since":
				main.game._since()
			else:
				main.game._catch_up()
			await _run_for(0.4)
		"fort":
			# exactly these defences: fort=rod:3:mast@4,kelp:1@3 (kind, level 1 to 3, masterwork, pad)
			var gf: Game = main.game
			for pf in gf.world.pads:
				if pf.tower:
					gf.dir.remove_tower(pf)
			await _frames(3)
			for one in val.split(",", false):
				var q := one.split("@")
				var w := q[0].split(":")
				var tf: Tower = gf.dir.place_tower(gf.world.pads[int(q[1])], w[0], int(w[1]) - 1 if w.size() > 1 else 2, w[2] if w.size() > 2 else "")
				tf.cd = 0.3
			gf.dir._sings()
			await _run_for(0.2)
		"drawn":
			# as if she had been all over these islands: drawn=reef,wreck; dug=reef digs up what the map from there leads to
			for lid in (Levels.known() if val == "all" else Array(a)):
				if not G.state.levels.has(lid):
					G.state.levels[lid] = {"done": [], "visits": 1}
				for it in Places.def(lid).items:
					if it.has("id") and it.t != "xmark" and not it.id in G.state.levels[lid].done:
						G.state.levels[lid].done.append(it.id)
		"owns":
			# the maps she has when she goes ashore next: owns=gulls puts the cross on the Quiet Reef
			owns = Array(a)
		"dug":
			for src in a:
				var on := str(Places.TREASURE[src].isle)
				if not G.state.levels.has(on):
					G.state.levels[on] = {"done": [], "visits": 1}
				G.state.levels[on].done.append("x_" + src)
		"bare":
			# nobody there, and nothing in the air to say what can be done: for the pictures in the sketchbook
			var ex = _ex()
			for e in ex.items:
				for c in (e.node as Node3D).get_children():
					if c is Sprite3D or c is Label3D:
						c.visible = false
			for who in [ex.girl, ex.seal]:
				who.body.visible = false
				who.shadow.visible = false
			ex.lamp.visible = false
		"lit":
			var ex = _ex()
			for it in ex.items:
				if it.t == "lantern" and not it.get("lit", false):
					ex._mark(it)
					ex._set_lit(it, true, true)
		"goto":
			var ex = _ex()
			ex.go_to(Vector3(float(a[0]), 0, float(a[1])))
			var g := 0
			Engine.time_scale = 6.0
			while not ex.path.is_empty() and g < 4000:
				await get_tree().process_frame
				g += 1
			Engine.time_scale = 1.0
		"dusk":
			game.world.set_daylight(float(a[0]), float(a[1]))
		"wait":
			await _run_for(float(val))
		"fast":
			fast = float(val)
		"enemies":
			var g := 0
			Engine.time_scale = 4.0
			while game.dir.enemies.size() < int(val) and g < 60000 and game.dir.phase == "night":
				await get_tree().process_frame
				g += 1
			Engine.time_scale = 1.0
		"spawn":
			# (a number below nothing is so many metres short of the door)
			var es := game.dir.spawn(a[0], a[1] if a.size() > 1 else "road", maxf(0.0, float(a[2])) if a.size() > 2 else 0.0)
			if a.size() > 2 and float(a[2]) < 0.0:
				es.dist = es.lane_len() + float(a[2])
		"named":
			game.dir.spawn_named(Nights.named(int(G.state.day)))
			if val != "1":
				game.dir.boss_ref.dist = float(val)
		"flare":
			game.dir.fire_flare(Vector3(float(a[0]), maxf(game.world.ground_y(float(a[0]), float(a[1])), game.world.tide), float(a[1])))
		"splash":
			game.fx.splash(Vector3(float(a[0]), game.world.tide, float(a[1])))
		"fx":
			# splash, death, build_dust, sparks or puff, so far from the girl or at a place at home
			var f: Fx = _ex().fx if _ex() else game.fx
			var o: Vector3 = Vector3(float(a[1]), float(a[2]), float(a[3])) + (_ex().girl.position if _ex() else Vector3.ZERO)
			match a[0]:
				"puff": f.puff(o, Color(0.85, 0.78, 0.62, 0.9), 16, 0.8)
				"sparks": f.sparks(o, Color(1.0, 0.85, 0.5))
				_: f.call(a[0], o)
		"strike":
			var p := Vector3(float(a[0]), game.world.ground_y(float(a[0]), float(a[1])), float(a[1]))
			game.dir.sky.strike(p, true)
			await _frames(2)
		"snuff":
			for i in int(val):
				var l = game.dir._lantern_for(game.world.lanterns[i].pos) if game.dir.has_method("_lantern_for") else null
				game.dir.snuff_lantern(game.world.lanterns[(i * 5 + 2) % game.world.lanterns.size()] if l == null else l)
		"between":
			# the last of one wave is ashore, and the next is not due yet
			game.dir.wave = maxi(0, game.dir.wave)
			game.dir.spawn_list = []
			game.dir.gap_t = float(val)
		"advice":
			Advice.open(game)
		"brief":
			game._briefing()
			await _frames(4)
			for b in game.hud.dialog_layer.find_children("*", "Button", true, false).filter(func(q): return q.has_meta("dare")).slice(0, int(val)):
				b.pressed.emit()
		"fill":
			# fill=file.json   what is in the book of a saved game (not its towers)
			var had: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(val))
			G.state.feats = {}
			for k in ["levels", "named", "night_log", "catch", "kills", "nights_won", "requests_done", "works", "folk", "relics", "woken", "explored", "journal", "pets", "sent_back"]:
				if had.has(k):
					G.state[k] = had[k]
		"glassbox":
			# glassbox=n   the box over the page before the night, with n things taken out
			game._briefing()
			await _frames(3)
			GlassBox.show(game.hud, game.taken, game.hung, func(): pass)
			await _frames(3)
			for b in game.hud.dialog_layer.get_child(-1).find_children("*", "Button", true, false).filter(func(q): return q.text == "Take it").slice(0, int(val)):
				b.pressed.emit()
		"card":
			# (new creatures, all that come on one morning: card=skipper+rowboat)
			# card=star   the page that comes with something new to fire; card=dares
			if G.ENEMIES.has(val.get_slice("+", 0)):
				game._unlock_card(Array(val.split("+")), false)
			elif val == "dares":
				game._info_card(Game.DARES_CARD[0], Game.DARES_CARD[1], Game.DARES_CARD[2])
			elif val in ["box", "word"]:
				var cd: Array = Game.BOX_CARD if val == "box" else Game.WORD_CARD
				game._info_card(cd[0], cd[1], cd[2])
			else:
				game._info_card(Game.FLARE_CARDS[val][0], Keys.say(Game.FLARE_CARDS[val][1]), Game.FLARE_CARDS[val][2])
		"pieces":
			# what is drawn with which shader, and does it have settings of its own?
			var by := {}
			for mi in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
				var ms: Array = [mi.material_override]
				if mi is MeshInstance3D and mi.mesh:
					for s in mi.mesh.get_surface_count():
						ms.append(mi.get_active_material(s))
				elif mi is MultiMeshInstance3D and mi.multimesh and mi.multimesh.mesh:
					for s in mi.multimesh.mesh.get_surface_count():
						ms.append(mi.multimesh.mesh.surface_get_material(s))
				for q in ms.filter(func(z): return z != null):
					var what: String = q.get_class() if not q is ShaderMaterial else q.shader.resource_path.get_file() + (" OWN" if "instance uniform" in q.shader.code else "")
					by[what] = int(by.get(what, 0)) + 1
			print("pieces ", by)
		"counter":
			G.settings.speed = true
			main.apply_speed()
		"pots":
			# pots=id   the shelf of colours, with that one clicked
			Paint.open(game)
			await _frames(3)
			for b in game.hud.dialog_layer.find_children("*", "Button", true, false):
				if b is Paint.Pot and b.id == val:
					b.pressed.emit()
		"paint":
			for id in a:
				Paint.lay(game, id.get_slice("_", 0), id)
		"dark":
			game.hung = Array(val.split("+", false))
			Dares.hang(game.world, game.hung)
		"aim":
			# aim=2,800,500   the flare key pressed so many times, with the mouse there
			for i in int(a[0]):
				game.toggle_flare()
			get_viewport().warp_mouse(Vector2(float(a[1]), float(a[2])))
		"shell":
			# shell=kind,x,z   a flare of that kind has just come down there
			var sp := Vector3(float(a[1]), 0, float(a[2]))
			sp.y = maxf(game.world.ground_y(sp.x, sp.z), game.world.tide)
			game.dir.sky._flare_burst(sp, a[0])
			game.dir._flare_land(sp, a[0])
		"boot":
			main.call(val)
		"call", "exp":
			var tgt = game if key == "call" else _ex()
			var args: Array = []
			for i in range(1, a.size()):
				args.append(_parse(a[i]))
			tgt.callv(a[0], args)
			await _frames(6)
		"door":
			var ex2 = _ex()
			for e in ex2.later.duplicate():
				ex2._mark({"id": str(e.after)})
			for it in ex2.items:
				if it.t == "door" and bool(it.get("into", false)):
					ex2._through(it)
					break
			await _frames(90)
		"set":
			G.state[a[0]] = _parse(a[1])
			G.changed.emit()
		"scene":
			# a cutscene at one of its pages: scene=watch,2
			game.play_cutscene.emit(a[0], func(): pass)
			await _frames(6)
			for cs in main.ui_layer.get_children():
				if cs is Cutscene:
					for i in int(a[1]) if a.size() > 1 else 0:
						cs._next()
					cs.t = 5.0
		"parcel":
			# the page with the three presents of the Long Watch
			LongWatch.offer(game, int(val))
		"harbour":
			# everything moored: harbour=all
			for k in Harbour.YARDS:
				Harbour._raise(game, k)
		"net":
			# throw a net over everything out there
			for e in game.dir.enemies:
				if not e.ship:
					e.net(6.0, false)
		"alight":
			game.dir.towers[int(val)].ignite(20.0)
		"met":
			# every creature met and counted
			for k in G.ENEMIES:
				G.state.seen[k] = true
				G.state.sent_back[k] = 3 + absi(k.hash()) % 60
			G.state.kills = 900
		"all":
			# everything found, met, befriended and woken
			G.state.explored = Levels.LIST.duplicate()
			G.state.relics = Levels.RELICS.keys()
			G.state.woken = Levels.RELICS.keys().slice(0, 4)
			G.state.pets = G.PETS.keys()
			G.state.journal = Levels.NOTES.keys() + Flotsam.LETTERS.keys()
			for lid in Levels.LIST:
				G.state.levels[lid] = {"done": Levels.DEFS[lid].items.filter(func(it): return it.has("id")).map(func(it): return it.id), "visits": 3}
			G.state.named = Nights.NAMED.values().map(func(n): return n.name)
		"shut":
			for c in game.hud.dialog_layer.get_children():
				if c is Journal:
					c.queue_free()
		"book":
			# the Journal at a page: book=creatures,3
			for c in game.hud.dialog_layer.get_children():
				c.queue_free()
			await _frames(3)
			var jb: Journal = Journal.open(game, a[0])
			if a.size() > 1:
				jb.spread += int(a[1])
				jb._show_spread()
		"zoom":
			_cam().dist_target = float(val)
			_cam().snap()
		"use":
			# press E on the thing beside her
			_ex().interact(_ex().prompt_item)
		"happen":
			# the next island trip has this going on: happen=thief
			Happening.force = val
		"washed":
			# all the letters read, and something on every spot the tide can reach today
			G.state.journal = Flotsam.LETTERS.keys()
			game.flotsam.clear()
			var rt := RandomNumberGenerator.new()
			var ks: Array = Flotsam.NAMES.keys()
			var si := 0
			for sp in game.flotsam.open_spots():
				game.flotsam._put(ks[si % ks.size()], sp, rt)
				si += 1
		"wen":
			# put things from the trader on the island: wen=flowers,bunting,lights
			Trader.st().deco = Array(a)
			game.trader.dress()
			game.world.set_daylight(game.world.night, game.world.dusk)
		"away":
			# these stay out of the picture: away=navigator,pim,keeper
			for n in a:
				if game.get(n) is Node3D:
					(game.get(n) as Node3D).position.y = -50.0
		"pads":
			# no rings where a defence could go: pads=off
			for pd in game.world.pads:
				game.world.pad_state(int(pd.index), 0.0, 0.0)
		"catch":
			# so many kinds of fish are in the book: catch=9
			for k in Catch.FISH.keys().slice(0, int(val)):
				Catch.book()[k] = [1 + k.length() % 7, roundi(lerpf(float(Catch.FISH[k].size[0]), float(Catch.FISH[k].size[1]), 0.62))]
		"land":
			# this one has just been caught: land=dory
			var lv := game.hud.dialog("A Bite!", 520)
			Catch.show(lv, {"id": val, "cm": int(Catch.FISH[val].size[1]) - 3, "brass": 46, "glass": 1, "fresh": true, "best": false, "prize": Catch.PRIZES[6]})
			game.hud.button_row(lv, [UI.button("Good", func(): game.hud.close(lv), true)])
		"folk":
			var fb := Folk.book()
			for id in Folk.ORDER:
				fb[id] = {"met": 90, "done": mini(int(val), Folk.PEOPLE[id].favours.size()), "n": 0}
		"joy":
			# buttons of a controller, one after the other: a b x y lb rb l3 r3 menu view up down left right
			var names := {"a": 0, "b": 1, "x": 2, "y": 3, "view": 4, "menu": 6, "l3": 7, "r3": 8, "lb": 9, "rb": 10, "up": 11, "down": 12, "left": 13, "right": 14}
			for b in a:
				for down in [true, false]:
					var e := InputEventJoypadButton.new()
					e.button_index = names[b]
					e.pressed = down
					Input.parse_input_event(e)
					await _frames(2)
				await _run_for(0.5)
		"stick":
			# its left stick, for so many seconds
			for v in [Vector2(float(a[0]), float(a[1])), Vector2.ZERO]:
				for k in 2:
					var e := InputEventJoypadMotion.new()
					e.axis = k as JoyAxis
					e.axis_value = v[k]
					Input.parse_input_event(e)
				await _run_for(float(a[2]) if v != Vector2.ZERO else 0.3)
		"press":
			_press(val)
			await _frames(6)
		"close":
			game.hud.close_dialogs()
			await _frames(4)
		"hide":
			for n in main.find_children("*", val, true, false) + main.find_children(val, "", true, false):
				n.visible = false
		"hud":
			for c in game.get_children():
				if c is CanvasLayer:
					c.visible = val != "off"
			var ex = _ex()
			if ex:
				for c in ex.get_children():
					if c is CanvasLayer:
						c.visible = val != "off"
		"size":
			save_scale = float(val)
		"snap":
			await _snap(val)
		_:
			print("unknown step ", key)

func _snap(name: String) -> void:
	get_viewport().disable_3d = false
	RenderingServer.render_loop_enabled = true
	await _frames(2)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	RenderingServer.render_loop_enabled = false
	get_viewport().disable_3d = true
	if save_scale < 1.0:
		img.resize(int(img.get_width() * save_scale), int(img.get_height() * save_scale), Image.INTERPOLATE_LANCZOS)
	img.save_png(shots_dir + name + ".png")
	print("shot ", name)
	# is there anything in it? How bright it is, and how much its parts differ: a window that stays black or grey has none of that
	var few := img.duplicate() as Image
	few.resize(32, 18, Image.INTERPOLATE_TRILINEAR)
	var sum := 0.0
	var sq := 0.0
	for i in 32 * 18:
		var l := few.get_pixel(i % 32, i / 32).get_luminance()
		sum += l
		sq += l * l
	var mean := sum / 576.0
	var differs := sqrt(maxf(0.0, sq / 576.0 - mean * mean))
	print("picture %s: %s, bright %.2f, differs %.3f, by %s on %s" % [name, "drawn" if differs > 0.03 else "EMPTY", mean, differs, RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_video_adapter_name()])

func _buttons(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Button:
			out.append(c)
		_buttons(c, out)

func _press(txt: String) -> bool:
	var btns: Array = []
	if main.game and is_instance_valid(main.game):
		_buttons(main.game.hud, btns)
	_buttons(main.ui_layer, btns)
	for b in btns:
		if b.text.begins_with(txt) and not b.disabled and b.is_visible_in_tree():
			b.pressed.emit()
			return true
	print("no button ", txt)
	return false

func _clear_pages() -> void:
	for c in main.ui_layer.get_children():
		if c is Cutscene and not c.finished:
			c._end()
	var btns: Array = []
	_buttons(main.game.hud.dialog_layer, btns)
	for want in ["Understood", "Good", "Go ashore", "A new day", "Light the lamps", "Light them", "Rest", "Close"]:
		for b in btns:
			if b.text == want and not b.disabled:
				b.pressed.emit()
				return

func _state(day: int, towers: bool) -> void:
	G.start_new()
	# (all paid already: nothing comes in while a test counts the glass)
	for id in Feats.LIST:
		G.state.feats[id] = 3
	G.state.day = day
	G.state.brass = 900
	G.state.glass = 6
	G.state.charts = 2
	for z in G.ZONE_REVEAL_DAY:
		if int(G.ZONE_REVEAL_DAY[z]) <= day and not G.zone_open(z):
			G.state.zones.append(z)
	G.state.station = day >= 3
	G.state.pool = day >= 8
	if day >= 4:
		G.state.pets = ["seal", "hermit"]
	if day >= 8:
		G.state.pets = ["seal", "hermit", "gull", "puffer"]
	if day >= 15:
		G.state.lighthouse = 2
		G.state.light_max = 32
		G.state.light = 32
	if day > 40:
		# what a player has by then: a bigger lamp, the relics of the first two chapters and most of the pets
		G.state.lighthouse = 3
		G.state.glass = 30
		G.state.hut = true
		G.state.pets = ["seal", "gull", "hermit", "wavecrab", "puffer", "kelpeel", "puffin", "heron", "spearcrab", "tideeel", "otter"]
		G.state.relics = ["clapper", "compass", "feather", "wick", "lens", "mirror", "signals"]
		G.state.light_max = G.light_full()
		G.state.light = G.state.light_max
	for lid in Levels.LIST:
		if int(Levels.DEFS[lid].from_day) < day:
			G.state.explored.append(lid)
	for k in G.TOWERS:
		G.state.unlock_seen[k] = true
	for k in G.ENEMY_UNLOCK:
		G.state.unlock_seen["e_" + k] = true
	for k in ["welcome", "flats", "dock", "west", "pool", "lh2"]:
		G.state.unlock_seen[k] = true
	if towers:
		var n := mini(BUILD_ORDER.size(), 2 + day)
		for i in n:
			var pad: int = BUILD_ORDER[i][0]
			var kind: String = BUILD_ORDER[i][1]
			if not G.zone_open(int(MapData.PADS[pad][1])):
				continue
			if int(G.TOWERS[kind].unlock) > day:
				kind = "harpoon"
			if day > 47 and pad in [2, 15]:
				kind = "prism"
			var full := day > 40 and pad < 22
			G.state.towers.append({"pad": pad, "kind": kind, "level": 2 if full or (day >= 14 and i % 2 == 0) else (1 if day >= 6 and i % 2 == 0 else 0),
				"master": G.MASTER[kind][i / 2 % 2].id if full and i % 3 != 0 else ""})

func _begin() -> void:
	main.start_game()
	var g := 0
	while (main.game == null or not is_instance_valid(main.game) or main.game.hud == null) and g < 600:
		await get_tree().process_frame
		g += 1
	await _run_for(1.5)
	g = 0
	while (main.game.hud.has_dialog() or main.game.busy) and g < 6000:
		_clear_pages()
		await _frames(2)
		g += 1
	await _run_for(0.5)

func _home(day: int, towers: bool) -> void:
	_state(day, towers)
	await _begin()

func _start_night() -> void:
	var game: Game = main.game
	game.main_action()
	var g := 0
	while game.dir.phase != "night" and g < 6000:
		_clear_pages()
		await _frames(1)
		g += 1
	await _run_for(0.5)

func _isle(lid: String, day: int) -> void:
	_state(day if day > 0 else maxi(int(Levels.DEFS[lid].from_day), 3) + 1, true)
	G.state.explored.erase(lid)
	for src in owns:
		G.state.levels[src] = {"done": [src + "_hid"], "visits": 1}
	for l in extra:
		G.state.levels[l] = extra[l]
	await _begin()
	var game: Game = main.game
	Engine.time_scale = 6.0
	game._boat_trip(lid, true)
	var g := 0
	while g < 8000:
		var ex = _ex()
		if ex and ex.live and game.hud.has_dialog():
			break
		await get_tree().process_frame
		g += 1
	Engine.time_scale = 1.0
	while game.hud.has_dialog():
		_clear_pages()
		await _frames(2)
	await _run_for(2.5)
