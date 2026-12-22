class_name Sea
extends Node3D
# The sea round an island. It knows the true shoreline at low and high tide (data/water/<name>.bin, made in Blender),
# so the foam, the current lines and the shallows follow the rocks whatever the camera does.

const SIZE := 320.0

var surface: MeshInstance3D
var mat: ShaderMaterial
var level := 0.0
var _img: Image
var _box := Rect2()

func setup(name: String, colours := {}) -> void:
	var pm := PlaneMesh.new()
	pm.size = Vector2(SIZE, SIZE)
	pm.subdivide_width = 160
	pm.subdivide_depth = 160
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/sea3d.gdshader")
	mat.set_shader_parameter("t_water", Art.tex("tex/l_water"))
	mat.set_shader_parameter("t_fleck", Art.tex("tex/l_fleck"))
	for k in colours:
		mat.set_shader_parameter(k, colours[k])
	surface = MeshInstance3D.new()
	surface.mesh = pm
	surface.material_override = mat
	surface.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(surface)
	var path := "res://data/water/%s.bin" % name
	if FileAccess.file_exists(path):
		var f := FileAccess.open(path, FileAccess.READ)
		var nx := int(f.get_float())
		var nz := int(f.get_float())
		var x0 := f.get_float()
		var z0 := f.get_float()
		var st := f.get_float()
		_img = Image.create_from_data(nx, nz, false, Image.FORMAT_RGBAH, f.get_buffer(nx * nz * 8))
		_box = Rect2(x0, z0, (nx - 1) * st, (nz - 1) * st)
		mat.set_shader_parameter("shore_map", ImageTexture.create_from_image(_img))
		mat.set_shader_parameter("map_origin", Vector2(x0 - st * 0.5, z0 - st * 0.5))
		mat.set_shader_parameter("map_size", Vector2(nx * st, nz * st))
		mat.set_shader_parameter("has_map", 1.0)

func set_level(y: float) -> void:
	level = y
	surface.position.y = y
	mat.set_shader_parameter("tide_k", clampf(inverse_lerp(World.LOW_TIDE, World.HIGH_TIDE, y), 0.0, 1.0))
