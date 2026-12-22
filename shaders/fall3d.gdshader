shader_type spatial;
render_mode blend_mix, depth_prepass_alpha, cull_disabled, specular_schlick_ggx, shadows_disabled;
// Waterfalls: bright streaks racing down the sheet, torn at its edges, and churned foam where it lands.
// UV = across, metres down. COLOR.r = 1 on the foam disc at the foot, COLOR.g = how far out on it.

uniform sampler2D t_fleck : filter_linear_mipmap, repeat_enable;
uniform sampler2D t_water : filter_linear_mipmap, repeat_enable;
uniform vec3 water : source_color = vec3(0.10, 0.50, 0.54);
uniform vec3 white : source_color = vec3(0.92, 0.98, 1.0);
global uniform float g_night;
global uniform float g_dusk;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (COLOR.r < 0.5) {
		VERTEX += NORMAL * sin(UV.y * 5.0 - TIME * 7.0 + UV.x * 9.0) * 0.025;
	} else {
		VERTEX.y += sin(TIME * 5.0 + UV.x * 25.0 + COLOR.g * 9.0) * 0.03 * (1.0 - COLOR.g);
	}
}

void fragment() {
	vec3 c;
	float a;
	if (COLOR.r < 0.5) {
		float fall = UV.y - TIME * 2.6;
		float s1 = texture(t_fleck, vec2(UV.x * 0.9 + 0.1, fall * 0.10)).r;
		float s2 = texture(t_fleck, vec2(UV.x * 2.1 + 0.4, fall * 0.17 - 0.3)).g;
		float s = smoothstep(0.38, 0.72, s1 * 0.6 + s2 * 0.55);
		float edge = smoothstep(0.0, 0.16, UV.x) * smoothstep(1.0, 0.84, UV.x);
		float torn = smoothstep(0.25, 0.55, edge + (s2 - 0.5) * 0.9);
		c = mix(water, white, clamp(s * 0.95 + (1.0 - edge) * 0.4 + smoothstep(1.0, 3.5, UV.y) * 0.25, 0.0, 1.0));
		a = torn * mix(0.80, 1.0, s);
	} else {
		float r = COLOR.g;
		float n = texture(t_water, wpos.xz * 0.42 + vec2(TIME * 0.05, -TIME * 0.04) - normalize(wpos.xz + 0.001) * 0.0).g;
		float m = texture(t_fleck, vec2(UV.x * 2.0, r * 0.7 - TIME * 0.35)).r;
		float f = smoothstep(r * 0.85, r * 0.85 + 0.35, n * 0.55 + m * 0.75) ;
		c = white;
		a = f * (1.0 - smoothstep(0.55, 1.0, r)) * 0.95;
	}
	c = mix(c, c * vec3(1.06, 0.88, 0.80), g_dusk * 0.5);
	c = mix(c, c * vec3(0.34, 0.50, 0.58), g_night);
	ALBEDO = c * 0.7;
	EMISSION = c * mix(0.36, 0.42, g_night);
	ROUGHNESS = 0.35;
	SPECULAR = 0.3;
	ALPHA = a;
}
