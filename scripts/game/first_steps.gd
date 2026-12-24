class_name FirstSteps
extends Node3D
# The first two days: one thing at a time. An arrow stands over the place that is meant, and the line above the buttons says what to do
# there; both move on with what has been done, and nothing here ever has to be done. Gone from the third morning on.

var g: Game
var arrow: MeshInstance3D
var t := 0.0
var said := ""
var told := {}                  # what has been said tonight already, and since when

func setup(game: Game) -> void:
	g = game
	arrow = MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.85
	c.bottom_radius = 0.0
	c.height = 2.2
	c.radial_segments = 4
	arrow.mesh = c
	arrow.material_override = Fx.glow_mat(Color(1.0, 0.48, 0.05), 0.45)
	arrow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	arrow.visible = false
	add_child(arrow)

static func wanted() -> bool:
	return int(G.state.day) <= 2

func _process(delta: float) -> void:
	if not wanted():
		queue_free()
		return
	t += delta
	arrow.visible = false
	g.hud.main_btn.self_modulate = Color.WHITE
	if g.busy or g.hud.has_dialog() or g.hud.exploring:
		return
	if g.dir.phase == "day":
		_say(_first_day() if int(G.state.day) == 1 else _second_day())
	elif g.dir.phase == "night" and int(G.state.day) == 1 and not g.flare_aim:
		_say(_first_night(delta))

func _say(what: String) -> void:
	if what != said:
		said = what
		g.hud.set_hint(Keys.say(what))

func _first_day() -> String:
	var up: int = g.dir.towers.size() + g.pending.size()
	var more: bool = int(G.state.brass) >= int(G.TOWERS.harpoon.cost[0])
	if g.selected >= 0 and g.world.pads[g.selected].tower == null and not g.pending.has(g.selected):
		return "Pick a defence and press Build. The ring on the map shows how far it would reach."
	if up < 2 and more:
		var i := Advice._best_pad(g, "road")
		if i >= 0:
			_point(g.world.pads[i].pos)
		for p in g.world.pads:
			if p.tower == null and G.zone_open(int(p.zone)) and not int(p.index) in [g.selected, g.hovered] and not g.pending.has(int(p.index)):
				g.world.pad_state(int(p.index), 1.3 + 0.9 * sin(t * 3.0), 0.0)
		return "Click the stone circle under the arrow. That is a good place for a defence." if up == 0 else "There is brass for one more. Two that can reach the same road are better than one."
	if not g.pending.is_empty():
		return "The Keeper walks out and builds it."
	g.hud.main_btn.self_modulate = Color.WHITE.lerp(Color(1.45, 1.35, 1.10), 0.5 + 0.5 * sin(t * 4.0))
	return "That will do for tonight. Light the lamps when you are ready. To ask the Keeper what he thinks, press {advice}."

func _second_day() -> String:
	if not bool(G.state.boat_used):
		return "The fog has lifted off the first island. Press Boat Trip and have a look at it."
	return "What you brought home builds more defences. They come again tonight."

# each of these once, and long enough to be read
func _first_night(delta: float) -> String:
	var near: bool = g.dir.enemies.filter(func(e): return is_instance_valid(e) and not e.dead and e.remaining() < 24.0).size() >= 2
	for q in [["come", true, "They come up the road from the beach. You can still build while they do."],
			["flare", near and g.dir.flares > 0, "Press {flare}, and then click the road where they are: a flare burns and stuns whatever is under it."],
			["fast", g.dir.can_call(), "{speed} makes time go faster, and {wave} calls the next wave early for a little brass."]]:
		if told.has(q[0]):
			if float(told[q[0]]) > 0.0:
				told[q[0]] -= delta / maxf(Engine.time_scale, 0.1)
				return q[2]
		elif q[1]:
			told[q[0]] = 7.0
			return q[2]
	return ""

func _point(p: Vector3) -> void:
	arrow.visible = true
	arrow.position = p + Vector3(0, 2.9 + 0.35 * sin(t * 4.0), 0)
	arrow.rotation.y = t * 1.2
