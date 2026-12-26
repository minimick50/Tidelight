shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled, specular_schlick_ggx;
// The painted sea. shore_map says, for every spot, how far away the shore is at low (r) and high (g) tide, the height
// of the sea floor (b) and whether the shore is a gentle beach (a). From that come the emerald shallows, lace at the
// foot of the rocks and the thin white lines that curl round them.

// With OpenGL (old computers) the sea would read back its own picture through these: there it goes by the map alone
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
#endif
uniform sampler2D shore_map : filter_linear, repeat_disable;
uniform sampler2D t_water : filter_linear_mipmap_anisotropic, repeat_enable;   // wavelets, foam lace, caustics, ripple height
uniform sampler2D t_fleck : filter_linear_mipmap, repeat_enable;
uniform vec2 map_origin = vec2(0.0);
uniform vec2 map_size = vec2(1.0);
uniform float has_map = 0.0;
uniform float tide_k = 0.0;

uniform vec3 deep : source_color = vec3(0.006, 0.150, 0.205);
uniform vec3 mid : source_color = vec3(0.012, 0.265, 0.310);
uniform vec3 shallow : source_color = vec3(0.030, 0.430, 0.415);
uniform vec3 bright : source_color = vec3(0.160, 0.620, 0.545);
uniform vec3 foam_col : source_color = vec3(0.93, 0.98, 0.97);
uniform float clearness = 1.0;
uniform float choppy = 1.0;

global uniform float g_night;
global uniform float g_dusk;
global uniform float g_rain;
global uniform float g_tide;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// (it falls away from the tide line and comes back to it, but never rises over it: there are beaches just above high water)
	float sw = sin(wpos.x * 0.23 + TIME * 0.8) * 0.035 + sin(wpos.z * 0.19 - TIME * 0.65) * 0.035 - 0.085;
	VERTEX.y += sw * choppy;
	wpos.y += sw * choppy;
}

void fragment() {
	vec2 p = wpos.xz;
	float t = TIME;

	// where we are: distance to the shore, depth of the water
	vec2 muv = (p - map_origin) / map_size;
	vec2 e = min(muv, 1.0 - muv);
	float in_map = has_map * smoothstep(0.0, 0.03, min(e.x, e.y));
	vec4 sm = texture(shore_map, muv);
	float dist = mix(12.0, mix(sm.r, sm.g, tide_k), in_map);
	float floor_y = mix(-6.0, sm.b, in_map);
	float beach = sm.a * in_map;
	float depth = max(0.0, g_tide - floor_y);

	vec4 fa = texture(t_fleck, p * 0.031 + vec2(t * 0.0016, -t * 0.0011));
	vec4 fb = texture(t_fleck, p * 0.115 + vec2(-t * 0.006, t * 0.004));
	vec4 w1 = texture(t_water, p * 0.125 + vec2(t * 0.012, t * 0.006));
	vec4 w2 = texture(t_water, p * 0.052 + vec2(-t * 0.006, t * 0.004) + 0.37);

	// ripples, for the light to play on
	float hx = texture(t_water, p * 0.125 + vec2(t * 0.012, t * 0.006) + vec2(0.012, 0.0)).a - w1.a;
	float hz = texture(t_water, p * 0.125 + vec2(t * 0.012, t * 0.006) + vec2(0.0, 0.012)).a - w1.a;
	vec3 nw = normalize(vec3(-hx * 1.6, 1.0, -hz * 1.6));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);

	// painted colour: deep teal, then emerald in soft patches towards the rocks
	float near = exp(-max(dist, 0.0) * 0.42);
	float sh = clamp(exp(-depth * 0.62) * 0.75 + near * 0.55 + (fa.b - 0.5) * 0.45 * (0.25 + near), 0.0, 1.0);
	float open = (fa.g - 0.5) * 0.7 + (fa.r - 0.5) * 0.3;
	vec3 col = mix(deep, mid, smoothstep(0.02, 0.36, sh + open * 0.35));
	col = mix(col, shallow, smoothstep(0.30, 0.72, sh));
	col = mix(col, bright, smoothstep(0.70, 1.05, sh + (fb.g - 0.5) * 0.35) * 0.55);
	// brush strokes of small waves
	float strokes = (w1.r - 0.5) * 0.55 + (w2.r - 0.5) * 0.75;
	float soft = (fb.a - 0.5) * 0.45 + (fa.b - 0.5) * 0.55;
	col *= 1.0 + strokes * 0.85 + soft * 0.42;
	col += mix(mid, bright, 0.45) * smoothstep(0.10, 0.34, strokes + soft * 0.12) * 0.26;

	// through clear water to the sea floor
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	float gap = mix(6.0, depth * 1.35 + 0.06, in_map);
	float look = exp(-gap * 0.62) * clearness;
	vec3 under = mix(vec3(0.13, 0.12, 0.09), vec3(0.42, 0.35, 0.24), beach) * mix(1.0, 0.25, g_night);
	vec3 fp = wpos;
#else
	float dz = texture(depth_tex, SCREEN_UV).r;
	vec4 vp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
	vp.xyz /= vp.w;
	float gap = max(0.0, VERTEX.z - vp.z);            // how much water the eye looks through
	float look = exp(-gap * 0.62) * clearness;
	vec3 under = texture(screen_tex, SCREEN_UV + (nw.xz * 0.05) * (1.0 - look) * 0.35).rgb;
	vec3 fp = (INV_VIEW_MATRIX * vec4(vp.xyz, 1.0)).xyz;
#endif
	float ca = texture(t_water, fp.xz * 0.21 + vec2(t * 0.014, -t * 0.010)).b * texture(t_water, fp.xz * 0.17 - vec2(t * 0.011, t * 0.013)).b;
	under *= 1.0 + ca * 2.6 * (1.0 - g_night * 0.8) * smoothstep(0.05, 0.5, gap);
	col = mix(col, under * mix(vec3(0.95, 1.0, 0.98), vec3(0.34, 0.86, 0.80), smoothstep(0.0, 1.3, gap)) + shallow * 0.10, look * 0.78);

	// brushy white water at the foot of the rocks, thickest where the swell hits them, over a paler misty patch
	float breath = sin(t * 0.8 + fa.r * 9.0) * 0.5 + 0.5;
	float swell = smoothstep(0.30, 0.75, fb.b * 0.55 + fa.a * 0.45);
	float reach = mix(mix(0.12, 0.80, swell), 0.42, beach) + breath * 0.12;
	float close = 1.0 - clamp(dist / max(reach, 0.08), 0.0, 1.0);
	float lace = texture(t_water, p * 0.21 + vec2(t * 0.010, -t * 0.007) + fb.rg * 0.06).g;
	float dab = texture(t_fleck, p * 0.42 + vec2(-t * 0.012, t * 0.009)).a;
	float body = close * 1.15 + (dab - 0.5) * 0.75 + (lace - 0.25) * 0.35;
	// a flat beach goes under all at once, long before the map says that the shore has got there: clear water, not a sheet of foam
	float over = 1.0 - smoothstep(0.10, 0.55, -dist);
	float foam = smoothstep(0.66, 0.92, body) * step(0.001, close) * over;
	float mist = smoothstep(0.05, 0.75, close + (dab - 0.5) * 0.35) * step(0.001, close) * over;
	col = mix(col, mix(bright, foam_col, 0.42), mist * 0.42 * (1.0 - beach * 0.5));
	// a thin broken line round anything standing in the water, also things that move
	float touch = (1.0 - smoothstep(0.015, 0.05 + fb.g * 0.12, gap)) * mix(0.12, 1.0, over) * (1.0 - 0.9 * smoothstep(0.35, 0.75, beach) * (1.0 - smoothstep(0.10, 0.35, depth)));
	foam = max(foam, touch * smoothstep(0.35, 0.65, fb.r * 0.6 + dab * 0.4) * 0.85);

	// one or two white lines curling round the rocks an arm's length out, breaking into dashes as they drift away
	float wd = dist + (fa.r - 0.5) * 0.75 + (fb.b - 0.5) * 0.28;
	float drift = fract(t * 0.022 + fa.g * 0.6);
	float r1 = 0.42 + drift * 0.75;
	float r2 = r1 + 0.75;
	float w1k = 0.030 + 0.030 * fb.g;
	float l1 = 1.0 - smoothstep(w1k, w1k + 0.045, abs(wd - r1));
	float l2 = 1.0 - smoothstep(w1k * 0.7, w1k * 0.7 + 0.04, abs(wd - r2));
	float arc = smoothstep(0.44, 0.58, texture(t_fleck, p * 0.055 + vec2(0.31, t * 0.002)).r);
	float dash = smoothstep(0.30, 0.52, texture(t_fleck, p * 0.36 + vec2(t * 0.01, 0.17)).g);
	float life = smoothstep(0.0, 0.2, drift) * (1.0 - smoothstep(0.65, 1.0, drift));
	float rings = (l1 * mix(1.0, dash, 0.55) + l2 * dash * 0.6) * arc * life * mix(1.0, 0.4, beach) * in_map;
	foam = max(foam, clamp(rings, 0.0, 1.0) * 0.92);

	// long pale current lines out on the open water
	float flow = texture(t_fleck, p * 0.0135 + vec2(t * 0.0006, 0.0)).b * 4.0 + fa.r * 0.22;
	float fl = abs(fract(flow) - 0.5) * 2.0;
	float cur = (1.0 - smoothstep(0.010, 0.050, fl)) * smoothstep(0.55, 0.78, fa.g + (fb.r - 0.5) * 0.4) * smoothstep(1.2, 4.0, dist);
	col += vec3(0.20, 0.42, 0.40) * cur * mix(0.30, 0.45, g_night);
	// a few white horses, only out in choppy water
	float horse = smoothstep(0.84, 0.93, w2.r) * smoothstep(0.70, 0.88, fa.r) * smoothstep(1.6, 4.0, dist) * clamp(choppy - 0.55, 0.0, 1.0);
	foam = max(foam, horse * 0.6);
	foam = clamp(foam, 0.0, 1.0);

	// rain: rings that open and are gone, two sizes of them, and the colour goes out of the water a little
	if (g_rain > 0.0) {
		float drops = 0.0;
		for (int k = 0; k < 2; k++) {
			vec2 q = p * (1.15 + float(k) * 0.85) + float(k) * 7.31;
			vec2 cell = floor(q);
			vec2 h = fract(sin(vec2(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)))) * 43758.5453);
			float beat = t * (0.9 + 0.5 * h.x) + h.y * 11.0;
			float age = fract(beat);
			vec2 at = fract(q) - 0.5 - (fract(h * 31.7 + floor(beat) * 0.37) - 0.5) * 0.45;
			float ring = 1.0 - smoothstep(0.0, 0.055, abs(length(at) - age * 0.30));
			drops += ring * (1.0 - age) * (1.0 - age) * (k == 0 ? 1.0 : 0.75);
		}
		col = mix(col, vec3(dot(col, vec3(0.30, 0.55, 0.15))) * vec3(0.84, 1.0, 1.04), 0.30 * g_rain * (1.0 - g_night));
		col += mix(bright, foam_col, 0.55) * drops * g_rain * 0.42 * (1.0 - foam);
	}

	// dusk warms the sea, night turns it deep blue-green
	col = mix(col, col * vec3(1.05, 0.92, 0.88) + vec3(0.018, 0.010, 0.006), g_dusk * 0.6);
	vec3 nc = col * vec3(0.30, 0.62, 0.62) + vec3(0.001, 0.008, 0.010);
	nc += bright * sh * sh * 0.035;
	col = mix(col, nc, g_night);
	vec3 fc = mix(foam_col, foam_col * vec3(0.30, 0.50, 0.55), g_night);
	col = mix(col, fc, foam * 0.92);

	// half of the light is painted in, half comes from the sun, the moon and the lanterns
	ALBEDO = col * 0.62;
	EMISSION = col * mix(0.46, 0.55, g_night);
	ROUGHNESS = mix(mix(0.20, 0.42, g_night), 0.7, foam);
	METALLIC = 0.0;
	SPECULAR = mix(mix(0.36, 0.45, g_dusk), 0.30, g_night) * (1.0 - foam * 0.7);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	ALBEDO *= 0.80;
	EMISSION *= 0.80;
#else
	// where it is only a finger deep over sand or mud it fades into the ground, in tongues, and does not end in a line
	float finger = wpos.y - fp.y;
	ALPHA = 1.0 - (1.0 - smoothstep(0.004 + fb.g * 0.022, 0.050 + fb.b * 0.060, finger)) * smoothstep(0.25, 0.60, beach);
#endif
}
