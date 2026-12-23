extends Node
# Music with crossfades, and pooled sound effects. Files live in res://audio (or an "audio" folder next to the game).

var music_a: AudioStreamPlayer
var music_b: AudioStreamPlayer
var current := ""
var music_vol := 0.7
var sfx_vol := 0.8
var pool: Array = []
var cache := {}
var last_play := {}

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
	var cur := music_a if music_a.playing and music_a.volume_db > -40 else music_b
	if cur.playing:
		cur.volume_db = linear_to_db(maxf(0.0001, music_vol))

func play_music(n: String) -> void:
	if n == current:
		return
	current = n
	var old := music_a if music_a.playing else music_b
	var nxt := music_b if old == music_a else music_a
	if old.playing:
		var tw := create_tween()
		tw.tween_property(old, "volume_db", -60.0, 1.6)
		tw.tween_callback(old.stop)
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
	var tw2 := create_tween()
	tw2.tween_property(nxt, "volume_db", linear_to_db(maxf(0.0001, music_vol)), 2.0)

# pitch: how high, for things that play a tune; left out, every sound is a little different each time
func sfx(n: String, v: float = 1.0, pitch := 0.0) -> void:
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
		free.stream = s
		free.volume_db = linear_to_db(maxf(0.0001, v * sfx_vol))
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
		var tw := create_tween()
		tw.tween_property(p, "volume_db", linear_to_db(maxf(0.0001, v * sfx_vol)), 2.0)
	elif p and p.playing:
		var tw := create_tween()
		tw.tween_property(p, "volume_db", -60.0, 2.0)
		tw.tween_callback(p.stop)

func ambient_off() -> void:
	for n in amb:
		ambient(n, false)
