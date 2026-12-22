shader_type canvas_item;
render_mode blend_add;
// The lighthouse beam, computed from the fragment's position so the cone stays smooth.
uniform vec4 col : source_color = vec4(1.0, 0.86, 0.55, 1.0);
uniform float strength = 0.55;
uniform float time_s = 0.0;
uniform vec2 apex = vec2(0.0);
uniform vec2 dir = vec2(1.0, 0.0);
uniform float len = 400.0;
uniform float w0 = 7.0;
uniform float w1 = 95.0;
uniform sampler2D noise_tex : filter_linear, repeat_enable;
varying vec2 lp;
void vertex() {
	lp = VERTEX;
}
void fragment() {
	vec2 rel = lp - apex;
	float along = clamp(dot(rel, dir) / len, 0.0, 1.0);
	vec2 nrm = vec2(-dir.y, dir.x);
	float hw = mix(w0, w1, along);
	float across = abs(dot(rel, nrm)) / hw;
	float core = 1.0 - smoothstep(0.0, 1.0, across);
	core = core * core * (3.0 - 2.0 * core);
	float fade = smoothstep(0.0, 0.05, along) * (1.0 - smoothstep(0.6, 1.0, along));
	float dust = texture(noise_tex, lp / vec2(160.0, 90.0) + vec2(time_s * 0.02, -time_s * 0.05)).r;
	float f = core * fade * (0.7 + dust * 0.6) * strength;
	f += (1.0 - smoothstep(0.0, 0.1, along)) * core * strength * 1.6;
	COLOR = vec4(col.rgb * f, 1.0);
}
