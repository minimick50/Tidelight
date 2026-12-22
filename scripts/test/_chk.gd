extends SceneTree
func _init():
	for n in ["crab","urchin","bellcrab","moth","boss"]:
		var s = load("res://models/%s.glb" % n).instantiate()
		for a in s.find_children("*", "AnimationPlayer", true, false):
			print(n, " ", a.get_animation_list())
	quit()
