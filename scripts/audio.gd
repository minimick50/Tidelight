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
	music_a = AudioStreamPlayer.new()
	music_b = AudioStreamPlayer.new()
	add_child(music_a)
	add_child(music_b)
	for i in 14:
		var p := AudioStreamPlayer.new()
		add_child(p)
		pool.append(p)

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

func sfx(n: String, v: float = 1.0) -> void:
	var now := Time.get_ticks_msec()
	if now - int(last_play.get(n, 0)) < 45:
		return
	last_play[n] = now
	var s := _load("sfx_%s.ogg" % n)
	if s == null:
		return
	for p in pool:
		if not p.playing:
			p.stream = s
			p.volume_db = linear_to_db(maxf(0.0001, v * sfx_vol))
			p.pitch_scale = randf_range(0.95, 1.05)
			p.play()
			return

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
