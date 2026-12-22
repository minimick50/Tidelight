shader_type canvas_item;
render_mode blend_add;
uniform vec4 col : source_color = vec4(1.0, 0.7, 0.35, 1.0);
uniform float soft = 1.0;
void fragment() {
	vec2 d = UV * 2.0 - 1.0;
	float f = 1.0 - smoothstep(0.0, 1.0, length(d));
	f = pow(f, 1.0 + soft);
	COLOR = vec4(col.rgb * f * col.a, 1.0);
}
