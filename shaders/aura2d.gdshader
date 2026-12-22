shader_type canvas_item;
render_mode blend_add;
// The dark creatures' violet glow on the ground beneath them.
global uniform float g_night;
uniform float strength = 1.0;
void fragment() {
	vec2 d = UV * 2.0 - 1.0;
	float r = length(d);
	float f = pow(1.0 - smoothstep(0.0, 1.0, r), 2.0);
	float pulse = 0.85 + 0.15 * sin(TIME * 3.0 + UV.x);
	COLOR = vec4(vec3(0.42, 0.12, 0.72) * f * (0.35 + 0.65 * g_night) * strength * pulse, 1.0);
}
