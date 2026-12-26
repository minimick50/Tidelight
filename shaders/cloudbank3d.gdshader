shader_type spatial;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
render_mode blend_mix, unshaded, depth_draw_never, cull_disabled, shadows_disabled;
#else
render_mode blend_mix, unshaded, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled;
#endif
// Heaped sea cloud over the parts of the map nobody has been to, all of it in one go (scripts/world3d/clouds.gd). The picture holds the shape of four heaps
// (tools/clouds.py): which way the surface faces, how deep in a crease it is and how much of it there is. The light is made here: the sun from the upper
// left by day, low and orange from the left at dusk, the moon at night. Drawn over the sea and falls without a depth test (they are see-through and would
// cut it); solid things in front hide it through depth_tex. (With OpenGL there is no depth_tex to be had, so there it is tested like anything else.)
uniform sampler2D heaps : filter_linear_mipmap, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
#endif
uniform float night = 0.0;
uniform float dusk = 0.0;
uniform float grey = 0.0;        // a shut sky (Weather)
varying flat float seed;
varying flat float there;
varying flat vec3 which;        // which of the four, and whether it is turned round

void vertex() {
	seed = MODEL_MATRIX[0].x - 1.0;
	there = INSTANCE_CUSTOM.x;
	float k = fract(seed * 7.31);
	which = vec3(step(0.5, fract(k * 2.0)) * 0.5, step(0.5, k) * 0.5, fract(k * 4.0) < 0.5 ? -1.0 : 1.0);
	VERTEX *= MODEL_MATRIX[1].y * step(0.002, there);
	// face the camera
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	// it goes on turning over, very slowly
	float t = TIME * 0.006;
	vec2 stir = texture(noise_tex, UV * 0.45 + vec2(seed + t, seed * 0.7 - t * 0.6)).rg - 0.5;
	vec2 uv = clamp(UV + stir * 0.055, 0.004, 0.996);
	uv.x = which.z > 0.0 ? uv.x : 1.0 - uv.x;
	vec4 h = texture(heaps, uv * 0.5 + which.xy);
	float a = h.a * clamp(1.0 + stir.x * 1.2, 0.0, 1.0);
	// soften where the cloud passes through rock or water
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	float dz = texture(depth_tex, SCREEN_UV).r;
	vec4 sp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
	sp.xyz /= sp.w;
	a *= clamp((VERTEX.z - sp.z) / 4.0, 0.0, 1.0);
#endif
	// never a wall of fog right in front of the camera
	a *= smoothstep(9.0, 24.0, -VERTEX.z);
	if (a < 0.004) discard;
	vec3 n = vec3((h.rg * 2.0 - 1.0) * vec2(which.z, 1.0), 0.0);
	n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy)));
	vec3 sun = normalize(mix(mix(vec3(-0.50, 0.62, 0.60), vec3(-0.86, 0.22, 0.46), dusk), vec3(0.42, 0.66, 0.62), night));
	float open = 1.0 - h.b;
	float lit = clamp(dot(n, sun), 0.0, 1.0) * mix(0.62, 1.12, open);
	lit = smoothstep(0.10, 1.0, lit + (0.5 - UV.y) * 0.42);
	// a thin edge lets the light through
	lit = mix(lit, 0.80, (1.0 - smoothstep(0.0, 0.8, h.a)) * 0.6);
	vec3 lo = mix(mix(vec3(0.30, 0.39, 0.52), vec3(0.40, 0.27, 0.27), dusk), vec3(0.042, 0.062, 0.105), night);
	vec3 mid = mix(mix(vec3(0.60, 0.68, 0.76), vec3(0.80, 0.52, 0.40), dusk), vec3(0.078, 0.108, 0.165), night);
	vec3 hi = mix(mix(vec3(0.90, 0.89, 0.87), vec3(1.0, 0.77, 0.50), dusk), vec3(0.150, 0.195, 0.275), night);
	mid = mix(mid, vec3(0.37, 0.43, 0.49), grey * 0.85);
	hi = mix(hi, vec3(0.52, 0.57, 0.62), grey * 0.9);
	ALBEDO = mix(mix(lo, mid, smoothstep(0.0, 0.5, lit)), hi, smoothstep(0.42, 1.0, lit));
	ALPHA = a * there * 0.96;
}
