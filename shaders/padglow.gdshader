shader_type canvas_item;
render_mode blend_add;
uniform float glow = 0.0;
uniform float hover = 0.0;
uniform float time_s = 0.0;
void fragment() {
	vec2 d = UV * 2.0 - 1.0;
	float r = length(d);
	float ring = smoothstep(0.62, 0.8, r) * (1.0 - smoothstep(0.86, 1.0, r));
	float fill = (1.0 - smoothstep(0.0, 0.95, r)) * 0.35;
	float pulse = 0.75 + 0.25 * sin(TIME * 2.6);
	float a = (ring * 0.9 + fill) * glow * pulse + (ring * 1.2 + fill * 1.4) * hover;
	COLOR = vec4(vec3(1.0, 0.78, 0.42) * a, 1.0);
}
