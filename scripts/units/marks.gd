class_name Marks
extends MultiMeshInstance3D
# From far away a crab on the road is ten dots of violet among lamps and beams. So the further off the camera is, the more of a pool of light
# there is under everything that has come out of the sea, all of them in one drawing (shaders/mark3d.gdshader). Close up there is none.
# What cannot be seen (under water or under the road, or in the mist) has none either.

const MOST := 256
const NEAR := 34.0
const FAR := 66.0
const WRONG := Color(0.40, 0.12, 1.0)
const HUMAN := Color(1.0, 0.26, 0.03)

func _init() -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(1, 1)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = quad
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0
	multimesh.custom_aabb = AABB(Vector3(-200, -20, -200), Vector3(400, 80, 400))
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/mark3d.gdshader")
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func follow(enemies: Array, far: float) -> void:
	var k := smoothstep(NEAR, FAR, far)
	RenderingServer.global_shader_parameter_set("g_far", k)
	var n := 0
	if k > 0.01:
		for e: Enemy in enemies:
			if n >= MOST:
				break
			if not is_instance_valid(e) or e.dead or not e.can_be_made_out():
				continue
			var c := HUMAN if e.human else WRONG
			var up := e.fly and not e.low_down()
			c.a = k + (2.0 if up else 0.0)
			var size := clampf(maxf(e.pup.metres() * 1.35, e.girth * 3.0), 1.9, 6.5)
			multimesh.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * size), e.hit_point() if up else e.global_position + Vector3(0, 0.10, 0)))
			multimesh.set_instance_custom_data(n, c)
			n += 1
	multimesh.visible_instance_count = n
