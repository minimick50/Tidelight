class_name Land
extends RefCounted
# The painted ground of each place: one shader (shaders/land3d.gdshader), with its own colours for every palette.

const TEX := {
	"t_rock": "l_rock", "t_rock_n": "l_rock_n", "t_moss": "l_moss", "t_moss_n": "l_moss_n", "t_turf": "l_grass",
	"t_sand": "l_sand", "t_earth": "l_earth", "t_mud": "l_mud", "t_bed": "l_bed", "t_fleck": "l_fleck",
}

const PAL := {
	"home": {},
	"tropic": {"rock_tint": Color(1.10, 1.02, 0.94), "sand_tint": Color(1.05, 1.02, 0.96), "turf_tint": Color(1.0, 1.05, 0.9)},
	"windy": {"rock_tint": Color(1.14, 1.06, 0.98), "sand_tint": Color(1.06, 1.0, 0.90), "turf_tint": Color(1.30, 1.10, 0.62)},
	"storm": {"rock_tint": Color(0.72, 0.78, 0.90), "sand_tint": Color(0.60, 0.64, 0.70), "moss_tint": Color(0.66, 0.76, 0.72), "turf_tint": Color(0.70, 0.80, 0.74), "muddy": 0.6},
	"misty": {"rock_tint": Color(0.86, 0.92, 0.98), "sand_tint": Color(0.74, 0.76, 0.78), "moss_tint": Color(0.80, 0.86, 0.80), "turf_tint": Color(0.82, 0.88, 0.86), "muddy": 0.55},
	"gull": {"rock_tint": Color(1.06, 1.02, 0.98), "guano": 1.0, "turf_tint": Color(1.02, 1.02, 0.9)},
	"ruin": {"rock_tint": Color(1.12, 0.98, 0.84), "sand_tint": Color(1.0, 0.94, 0.84), "turf_tint": Color(0.92, 1.02, 0.86)},
	"north": {"rock_tint": Color(1.02, 1.04, 1.08), "sand_tint": Color(0.94, 0.94, 0.92), "turf_tint": Color(0.98, 1.04, 0.84)},
	"swamp": {"rock_tint": Color(0.84, 0.86, 0.80), "sand_tint": Color(0.66, 0.60, 0.48), "turf_tint": Color(0.86, 1.02, 0.66), "moss_tint": Color(0.90, 0.96, 0.70), "muddy": 0.75},
	"ice": {"rock_tint": Color(0.92, 0.95, 1.04), "sand_tint": Color(0.80, 0.84, 0.90), "turf_tint": Color(0.80, 0.86, 0.74), "moss_tint": Color(1.0, 0.98, 0.80)},
	"sunken": {"rock_tint": Color(1.02, 1.14, 1.20), "sand_tint": Color(0.96, 1.02, 0.94), "moss_tint": Color(0.52, 0.72, 0.66), "turf_tint": Color(0.52, 0.72, 0.66), "moss_amount": 0.5},
	"drowned": {"rock_tint": Color(0.62, 0.64, 0.72), "sand_tint": Color(0.50, 0.50, 0.53), "moss_tint": Color(0.62, 0.66, 0.60), "turf_tint": Color(0.62, 0.68, 0.62), "muddy": 0.7},
}

static func mat(palette: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/land3d.gdshader")
	for k in TEX:
		m.set_shader_parameter(k, Art.tex("tex/" + TEX[k]))
	var p: Dictionary = PAL.get(palette, {})
	for k in p:
		var v = p[k]
		m.set_shader_parameter(k, Vector3(v.r, v.g, v.b) if v is Color else v)
	return m
