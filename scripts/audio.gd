extends Node
# Music with crossfades, and pooled sound effects. Files live in res://audio (or an "audio" folder next to the game).

var music_a: AudioStreamPlayer
var music_b: AudioStreamPlayer
var up: AudioStreamPlayer        # the one of the two that is meant to be heard
var current := ""
var music_vol := 0.7
var sfx_vol := 0.8
var pool: Array = []
var cache := {}
var last_play := {}
var place = null                 # where the next sound comes from: see at()

# from left to right: a sound that belongs somewhere on the map comes from that side
const SIDES := [-0.60, -0.42, -0.22, 0.0, 0.22, 0.42, 0.60]

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_buses()
	music_a = AudioStreamPlayer.new()
	music_b = AudioStreamPlayer.new()
	music_a.bus = "Music"
	music_b.bus = "Music"
	add_child(music_a)
	add_child(music_b)
	for i in 18:
		var p := AudioStreamPlayer.new()
		p.bus = "Sfx"
		add_child(p)
		pool.append(p)

# Music and effects each have a channel of their own. A pile of effects is pressed together a little, the music makes room for
# them while it lasts, and nothing leaves the game louder than a sound card can play.
func _buses() -> void:
	for n in ["Music", "Sfx"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, n)
		AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	var press := AudioEffectCompressor.new()
	press.threshold = -7.0
	press.ratio = 2.5
	press.attack_us = 1500.0
	press.release_ms = 140.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Sfx"), press)
	var room := AudioEffectCompressor.new()
	room.sidechain = "Sfx"
	room.threshold = -11.0
	room.ratio = 1.8
	room.attack_us = 1900.0
	room.release_ms = 400.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Music"), room)
	for i in SIDES.size():
		AudioServer.add_bus()
		var b := AudioServer.bus_count - 1
		AudioServer.set_bus_name(b, "Side%d" % i)
		AudioServer.set_bus_send(b, "Sfx")
		var pan := AudioEffectPanner.new()
		pan.pan = SIDES[i]
		AudioServer.add_bus_effect(b, pan)
	var top := AudioEffectHardLimiter.new()
	top.ceiling_db = -0.8
	top.release = 0.12
	AudioServer.add_bus_effect(0, top)

func _load(path: String) -> AudioStream:
	if cache.has(path):
		return cache[path]
	var s: AudioStream = null
	var ext_dir := OS.get_executable_path().get_base_dir() + "/audio/"
	var ext := ext_dir + path.get_file()
	if FileAccess.file_exists(ext):
		s = AudioStreamOggVorbis.load_from_file(ext)
	elif ResourceLoader.exists("res://audio/" + path):
		s = load("res://audio/" + path)
	cache[path] = s
	return s

func set_volumes(m: float, s: float) -> void:
	music_vol = m
	sfx_vol = s
	if up and up.playing:
		_slide(up, _level(), 0.05)
	for n in amb:
		if amb[n].playing and amb[n].get_meta("on"):
			_slide(amb[n], linear_to_db(maxf(0.0001, float(amb[n].get_meta("v")) * sfx_vol)), 0.05)

# a player's loudness goes one way at a time: whatever was being done to it before is dropped
func _slide(p: AudioStreamPlayer, to: float, secs: float, then_stop := false) -> void:
	if p.has_meta("tw") and p.get_meta("tw").is_valid():
		p.get_meta("tw").kill()
	var tw := create_tween()
	p.set_meta("tw", tw)
	tw.tween_property(p, "volume_db", to, secs)
	if then_stop:
		tw.tween_callback(p.stop)

# the tunes were made at different times and are not all as loud: so many decibels up or down puts them level. The quiet ones (dark, under) are meant to be
const LEVEL := {"title": -2.5, "victory": -3.0, "day": -1.0, "day5": -1.0, "day2": -0.8, "day4": -0.4, "isle": -0.6, "fair": -0.6, "night3": -0.5,
	"boss2": 2.0, "boss3": 1.5, "moon": 0.8, "serpent": 1.0, "night": 1.2, "night4": 0.4}
func _level() -> float:
	return linear_to_db(maxf(0.0001, music_vol)) + float(LEVEL.get(current, 0.0))

func play_music(n: String) -> void:
	if n == current:
		return
	current = n
	var nxt := music_b if up == music_a else music_a
	if up and up.playing:
		_slide(up, -60.0, 1.6, true)
	up = null
	if n == "":
		return
	var s := _load("music_%s.ogg" % n)
	if s == null:
		return
	if s is AudioStreamOggVorbis:
		(s as AudioStreamOggVorbis).loop = true
	nxt.stream = s
	nxt.volume_db = -50.0
	nxt.play()
	up = nxt
	_slide(nxt, _level(), 2.0)

# Audio.at(somewhere in the world).sfx(...): it is heard on that side, and a little softer when it is off the screen
func at(p: Vector3) -> Node:
	place = p
	return self

# which of the SIDES it is on, and how much softer it is
func _side(p) -> Array:
	var cam := get_viewport().get_camera_3d()
	if p == null or cam == null or not cam.is_inside_tree():
		return [SIDES.size() / 2, 1.0]
	var q := cam.global_transform.affine_inverse() * (p as Vector3)
	var x := q.x / (maxf(-q.z, 1.0) * tan(deg_to_rad(cam.fov) * 0.5) * 1.78)            # -1 and 1 are the edges of the picture
	return [clampi(roundi((clampf(x, -1.0, 1.0) + 1.0) * 0.5 * (SIDES.size() - 1)), 0, SIDES.size() - 1), 1.0 if absf(x) < 1.1 else 0.7]

# pitch: how high, for things that play a tune; left out, every sound is a little different each time
func sfx(n: String, v: float = 1.0, pitch := 0.0) -> void:
	var from = place
	place = null
	var now := Time.get_ticks_msec()
	if now - int(last_play.get(n, 0)) < 45:
		return
	last_play[n] = now
	var s := _load("sfx_%s.ogg" % n)
	if s == null:
		return
	var free: AudioStreamPlayer = null
	for p in pool:
		if not p.playing:
			free = p
			break
	if free == null:
		# all busy: whatever is nearest its end makes way
		var left := 1e9
		for p in pool:
			var l: float = p.stream.get_length() - p.get_playback_position()
			if l < left:
				left = l
				free = p
	if free:
		var side := _side(from)
		free.stream = s
		free.bus = "Side%d" % side[0]
		free.volume_db = linear_to_db(maxf(0.0001, v * sfx_vol * float(side[1])))
		free.pitch_scale = randf_range(0.95, 1.05) if pitch <= 0.0 else pitch
		free.play()

# ---------- ambient loops (rain, wind) ----------
var amb := {}

func ambient(n: String, on: bool, v := 0.6) -> void:
	var p: AudioStreamPlayer = amb.get(n)
	if on:
		if p == null:
			var s := _load("sfx_%s.ogg" % n)
			if s == null:
				return
			s = s.duplicate()
			if s is AudioStreamOggVorbis:
				(s as AudioStreamOggVorbis).loop = true
			p = AudioStreamPlayer.new()
			p.bus = "Sfx"
			p.stream = s
			add_child(p)
			amb[n] = p
		if not p.playing:
			p.volume_db = -50.0
			p.play()
		p.set_meta("on", true)
		p.set_meta("v", v)
		_slide(p, linear_to_db(maxf(0.0001, v * sfx_vol)), 2.0)
	elif p and p.playing:
		p.set_meta("on", false)
		_slide(p, -60.0, 2.0, true)

func ambient_off() -> void:
	for n in amb:
		ambient(n, false)
