extends Node
# How loud the game really gets: listens to everything it plays through a scene, before and after the last effect on the way out.
#   godot --headless --path . -- "--test-sound=night=39;wait=20"     (steps as in shooter.gd)
# Anything over 1.00 at the end is cut off flat by the sound card and crackles.
var main

func _tap(at: int) -> AudioEffectCapture:
	var c := AudioEffectCapture.new()
	c.buffer_length = 2.0
	AudioServer.add_bus_effect(0, c, at)
	return c

var taps: Array = []
var peak := [0.0, 0.0]
var over := [0, 0]
var sum := [0.0, 0.0]
var n := [0, 0]
var most := 0

func run(m, spec: String) -> void:
	main = m
	taps = [_tap(0), _tap(-1)]
	var sh = load("res://scripts/test/shooter.gd").new()
	add_child(sh)
	await sh.run(main, spec)
	for i in 2:
		print("SOUND %s: highest %.2f  cut off %d of %d samples (%.3f%%)  average %.1f dB" % [["before the last effect", "as it leaves the game"][i], peak[i], over[i], n[i], 100.0 * over[i] / maxi(n[i], 1), 20.0 * log(sqrt(sum[i] / maxi(n[i], 1)) + 1e-9) / log(10.0)])
	print("SOUND most at once: %d, music: %s" % [most, Audio.current])

func _process(_d: float) -> void:
	var on := 0
	for p in Audio.pool:
		on += int(p.playing)
	most = maxi(most, on)
	for i in taps.size():
		var c: AudioEffectCapture = taps[i]
		for f in c.get_buffer(c.get_frames_available()):
			var v := maxf(absf(f.x), absf(f.y))
			peak[i] = maxf(peak[i], v)
			over[i] += int(v > 1.0)
			sum[i] += v * v
			n[i] += 1
