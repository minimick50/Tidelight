shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled, specular_schlick_ggx;
// The sea: clear teal over the shallows, deep blue-green further out, white foam where it meets
// rock, a slow swell, and at night a soft teal glow in the water.

uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 shallow : source_color = vec3(0.08, 0.50, 0.50);
uniform vec3 deep : source_color = vec3(0.02, 0.16, 0.21);
uniform vec3 foam_col : source_color = vec3(0.92, 0.97, 0.95);
uniform float time_s = 0.0;
global uniform float g_night;
global uniform float g_dusk;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float sw = sin(wpos.x * 0.21 + time_s * 0.9) * 0.05 + sin(wpos.z * 0.17 - time_s * 0.7) * 0.05;
	VERTEX.y += sw;
	wpos.y += sw;
}

void fragment() {
	vec2 p = wpos.xz;
	vec2 n1 = texture(noise_tex, p * 0.035 + vec2(time_s * 0.010, time_s * 0.006)).rg - 0.5;
	vec2 n2 = texture(noise_tex, p * 0.11 - vec2(time_s * 0.018, -time_s * 0.012)).gb - 0.5;
	vec2 nn = n1 * 0.8 + n2 * 0.6;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(nn.x * 0.55, 1.0, nn.y * 0.55)), 0.0)).xyz);

	float dz = texture(depth_tex, SCREEN_UV).r;
	vec4 wp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
	wp.xyz /= wp.w;
	float floor_d = -wp.z;
	float surf_d = -VERTEX.z;
	float depth = max(0.0, (floor_d - surf_d) * 0.55);   // roughly metres of water below at this view angle

	float shallow_k = exp(-depth * 0.55);
	vec3 col = mix(deep, shallow, shallow_k);
	// see the seabed through the shallows
	vec2 ref = SCREEN_UV + nn * 0.012 * (1.0 - shallow_k);
	vec3 under = texture(screen_tex, ref).rgb;
	col = mix(col, under * vec3(0.5, 0.85, 0.82) + shallow * 0.2, shallow_k * 0.55);

	// foam: a broken white line hugging the rocks, and caps on the swell
	float fz = texture(noise_tex, p * 0.45 + vec2(time_s * 0.05, -time_s * 0.03)).r;
	float edge = 1.0 - smoothstep(0.0, 0.12 + fz * 0.22, depth);
	float ring = smoothstep(0.55, 0.75, sin(depth * 9.0 - time_s * 1.6) * 0.5 + 0.5) * (1.0 - smoothstep(0.15, 0.5, depth)) * 0.6;
	float foam = clamp(edge * smoothstep(0.25, 0.6, fz + 0.25) + ring * fz * 0.6, 0.0, 1.0);
	float caps = smoothstep(0.74, 0.86, texture(noise_tex, p * 0.06 + vec2(time_s * 0.02, 0.0)).b) * 0.25;
	foam = max(foam, caps * (1.0 - shallow_k));
	col = mix(col, foam_col, foam * 0.85);

	// dusk warms it, night darkens it to deep teal that glows faintly
	col = mix(col, col * vec3(1.0, 0.9, 0.85), g_dusk * 0.5);
	vec3 night_c = col * vec3(0.30, 0.55, 0.65);
	float pulse = texture(noise_tex, p * 0.02 + vec2(-time_s * 0.004, time_s * 0.006)).b;
	night_c += vec3(0.0, 0.10, 0.11) * (0.35 + pulse) * (0.4 + shallow_k);
	night_c += foam_col * foam * 0.12;
	col = mix(col, night_c, g_night);

	ALBEDO = col;
	ROUGHNESS = 0.08 + g_night * 0.14 + foam * 0.6;
	METALLIC = 0.0;
	SPECULAR = mix(mix(0.5, 0.25, g_dusk), 0.12, g_night);
	ALPHA = 1.0;
	EMISSION = (vec3(0.0, 0.07, 0.08) * (0.4 + pulse) * (0.3 + shallow_k) + foam_col * foam * 0.04) * g_night;
}
