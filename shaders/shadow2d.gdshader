shader_type canvas_item;
uniform float strength = 0.45;
void fragment() {
	vec2 d = UV * 2.0 - 1.0;
	float f = 1.0 - smoothstep(0.2, 1.0, length(d));
	COLOR = vec4(0.02, 0.03, 0.06, f * strength);
}
