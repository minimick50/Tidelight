shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled, specular_schlick_ggx, shadows_disabled;
// Still water: rock pools, garden basins, wells. Clear enough to see what lies on the floor, teal where it is deep,
// a pale line where it meets the stone, slow ripples and a little light playing over the bottom.

#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
#endif
uniform sampler2D t_water : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_fleck : filter_linear_mipmap, repeat_enable;
uniform vec3 deep : source_color = vec3(0.010, 0.215, 0.245);
uniform vec3 shallow : source_color = vec3(0.060, 0.520, 0.480);
uniform vec3 rim_col : source_color = vec3(0.86, 0.97, 0.94);

global uniform float g_night;
global uniform float g_dusk;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = wpos.xz;
	float t = TIME;
	vec4 w = texture(t_water, p * 0.24 + vec2(t * 0.006, -t * 0.004));
	float hx = texture(t_water, p * 0.24 + vec2(t * 0.006 + 0.012, -t * 0.004)).a - w.a;
	float hz = texture(t_water, p * 0.24 + vec2(t * 0.006, -t * 0.004 + 0.012)).a - w.a;
	vec3 nw = normalize(vec3(-hx * 0.9, 1.0, -hz * 0.9));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);

#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	// (see sea3d)
	float gap = 0.45;
	float look = exp(-gap * 1.25);
	vec3 under = vec3(0.16, 0.15, 0.11) * mix(1.0, 0.25, g_night);
	vec3 fp = p.xyy;
#else
	float dz = texture(depth_tex, SCREEN_UV).r;
	vec4 vp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
	vp.xyz /= vp.w;
	float gap = max(0.0, VERTEX.z - vp.z);
	float look = exp(-gap * 1.25);
	vec3 under = texture(screen_tex, SCREEN_UV + nw.xz * 0.05 * (1.0 - look)).rgb;
	vec3 fp = (INV_VIEW_MATRIX * vec4(vp.xyz, 1.0)).xyz;
#endif
	float ca = texture(t_water, fp.xz * 0.30 + vec2(t * 0.012, -t * 0.009)).b * texture(t_water, fp.xz * 0.23 - vec2(t * 0.010, t * 0.012)).b;
	under *= 1.0 + ca * 2.8 * (1.0 - g_night * 0.75) * smoothstep(0.03, 0.4, gap);

	vec3 body = mix(shallow, deep, smoothstep(0.25, 2.2, gap));
	body *= 1.0 + (w.r - 0.5) * 0.35;
	body = mix(body, body * vec3(1.05, 0.90, 0.84), g_dusk * 0.6);
	body = mix(body, body * vec3(0.32, 0.62, 0.64), g_night);
	vec3 col = mix(body, under * mix(vec3(0.90, 1.0, 0.97), vec3(0.40, 0.88, 0.82), smoothstep(0.0, 0.8, gap)) + body * 0.14, look * 0.80);

	float n = texture(t_fleck, p * 0.5 + vec2(t * 0.01, 0.0)).g;
	float edge = 1.0 - smoothstep(0.02, 0.05 + n * 0.10, gap);
	vec3 rc = mix(rim_col, rim_col * vec3(0.30, 0.52, 0.56), g_night);
	col = mix(col, rc, edge * smoothstep(0.3, 0.6, n) * 0.55);

	ALBEDO = col * 0.55;
	EMISSION = col * mix(0.50, 0.58, g_night);
	ROUGHNESS = 0.10;
	METALLIC = 0.0;
	SPECULAR = mix(0.5, 0.4, g_night);
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	ALPHA = 1.0;
#endif
}
