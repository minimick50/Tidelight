shader_type spatial;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
render_mode blend_mix, unshaded, depth_draw_never, cull_disabled, shadows_disabled;
#else
render_mode blend_mix, unshaded, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled;
#endif
// Billowing sea cloud over unexplored water: soft puffs facing the camera, lit warm at dusk
// and cool blue-grey at night, with the moon catching their tops. Drawn over the sea and falls without a
// depth test (they are see-through and would cut it); solid things in front hide it through depth_tex.
// (With OpenGL, on old computers, there is no depth_tex to be had, so there it is tested like anything else.)
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
#endif
uniform float seed = 0.0;
uniform float alpha = 1.0;
uniform float night = 0.0;
uniform float dusk = 0.0;
uniform bool many = false;      // drawn all in one go (scripts/world3d/clouds.gd): pattern and size are in the matrix
varying flat float own_seed;
varying flat float there;

void vertex() {
	own_seed = seed;
	there = alpha;
	if (many) {
		own_seed = MODEL_MATRIX[0].x - 1.0;
		there = INSTANCE_CUSTOM.x;
		VERTEX *= MODEL_MATRIX[1].y * step(0.002, there);
	}
	// face the camera
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	vec2 uv = UV * 2.0 - 1.0;
	float t = TIME * 0.01;
	float n1 = texture(noise_tex, UV * 0.55 + vec2(own_seed, own_seed * 0.7) + vec2(t, 0.0)).r;
	float n2 = texture(noise_tex, UV * 1.3 + vec2(own_seed * 1.3, own_seed) - vec2(t * 1.5, 0.0)).g;
	float n3 = texture(noise_tex, UV * 3.1 + vec2(own_seed * 2.1, own_seed)).b;
	// a cauliflower puff: round top, flatter bottom
	float shape = 1.0 - length(vec2(uv.x * 0.9, uv.y * (uv.y > 0.0 ? 1.4 : 1.0)));
	float d = shape + (n1 - 0.5) * 0.7 + (n2 - 0.5) * 0.35 + (n3 - 0.5) * 0.12;
	float a = smoothstep(0.0, 0.55, d) * (1.0 - smoothstep(0.6, 0.98, max(abs(uv.x), abs(uv.y))));
	// soften where the cloud passes through rock or water
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	float dz = texture(depth_tex, SCREEN_UV).r;
	vec4 sp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
	sp.xyz /= sp.w;
	a *= clamp((VERTEX.z - sp.z) / 4.0, 0.0, 1.0);
#endif
	// never a wall of fog right in front of the camera
	a *= smoothstep(9.0, 24.0, -VERTEX.z);
	// lighter tops, shaded bellies
	if (a < 0.004) discard;
	float lightk = smoothstep(0.05, 0.95, 0.46 - uv.y * 0.75 + (n2 - 0.5) * 1.1 + (n3 - 0.5) * 0.5);
	vec3 day_lo = vec3(0.34, 0.45, 0.55);
	vec3 day_hi = vec3(0.80, 0.83, 0.86);
	vec3 dusk_lo = vec3(0.50, 0.40, 0.48);
	vec3 dusk_hi = vec3(1.0, 0.78, 0.58);
	vec3 night_lo = vec3(0.07, 0.10, 0.15);
	vec3 night_hi = vec3(0.24, 0.30, 0.40);
	vec3 lo = mix(mix(day_lo, dusk_lo, dusk), night_lo, night);
	vec3 hi = mix(mix(day_hi, dusk_hi, dusk), night_hi, night);
	ALBEDO = mix(lo, hi, lightk);
	ALPHA = a * there * 0.9;
}
