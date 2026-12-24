class_name OldCards
extends RefCounted
# On a computer with neither Vulkan nor DirectX 12 the game is drawn with OpenGL, and Godot does two things differently there:
#   - it takes the colours that come out of a shader to be as they are on the screen, and hands over pictures and colours the same way. The
#     shaders here reckon with light. Without this everything is far too dark.
#   - it has room for the settings of 256 pieces that have some of their own ("instance uniform"), and there can be a thousand
#     (what is done about that is in ModelLib.set_one).
# So there, and only there, every shader is put right once, before anything is drawn. (Looking through the water does not work there
# either: sea3d, pool3d and cloud3d see to that themselves.)

static var here := RenderingServer.get_current_rendering_method() == "gl_compatibility"

const SUMS := """
vec3 to_light(vec3 c) { return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }
vec4 to_light4(vec4 c) { return vec4(to_light(c.rgb), c.a); }
vec3 to_screen(vec3 c) { return max(vec3(1.055) * pow(max(c, vec3(0.0)), vec3(0.416666667)) - vec3(0.055), vec3(0.0)); }
"""

static func mend() -> void:
	if not here:
		return
	for f in ResourceLoader.list_directory("res://shaders"):
		if f.ends_with(".gdshader"):
			var s: Shader = load("res://shaders/" + f)
			s.code = put_right(s.code)

static func put_right(code: String) -> String:
	if not here or not "shader_type spatial;" in code or "to_screen(" in code:
		return code
	code = code.replace("instance uniform", "uniform")
	var decl := RegEx.create_from_string("uniform\\s+(vec3|vec4|sampler2D|sampler2DArray)\\s+(\\w+)\\s*:\\s*[^=;]*source_color")
	var pics: Array = []
	var cols := {}
	for m in decl.search_all(code):
		if m.get_string(1).begins_with("sampler"):
			pics.append(m.get_string(2))
		else:
			cols[m.get_string(2)] = m.get_string(1)
	for n in pics:
		code = _wrap_calls(code, n)
	var lines := code.split("\n")
	for i in lines.size():
		if "uniform " in lines[i]:
			continue
		for n in cols:
			lines[i] = RegEx.create_from_string("\\b%s\\b" % n).sub(lines[i], ("to_light(%s)" if cols[n] == "vec3" else "to_light4(%s)") % n, true)
	code = "\n".join(lines)
	# at the very end of fragment()
	var at := code.find("{", code.find("void fragment()"))
	var deep := 0
	while at < code.length():
		deep += 1 if code[at] == "{" else (-1 if code[at] == "}" else 0)
		if deep == 0:
			break
		at += 1
	var last := "\tALBEDO = to_screen(ALBEDO);\n"
	if not RegEx.create_from_string("render_mode[^;]*unshaded").search(code):
		last += "\tEMISSION = to_screen(EMISSION);\n"
	code = code.insert(at, last)
	return code.replace("shader_type spatial;", "shader_type spatial;" + SUMS)

static func _wrap_calls(code: String, pic: String) -> String:
	var call := RegEx.create_from_string("texture(Lod|Grad)?\\(\\s*%s\\b" % pic)
	var from := 0
	while true:
		var m := call.search(code, from)
		if m == null:
			return code
		var at := code.find("(", m.get_start())
		var deep := 0
		while at < code.length():
			deep += 1 if code[at] == "(" else (-1 if code[at] == ")" else 0)
			if deep == 0:
				break
			at += 1
		code = code.insert(at + 1, ")").insert(m.get_start(), "to_light4(")
		from = m.get_end() + 10
	return code
