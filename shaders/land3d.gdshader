shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// The islands' ground: slate, moss, turf, sand, mud, trodden earth and the sea floor, blended per pixel by the
// data blender/nature.py leaves in the mesh:
//   COLOR = moss allowed here, sand or mud, trodden earth, turf
//   UV    = baked shade, tint of this stone
//   UV2   = sharp edge, metres below the nearest rim

uniform sampler2D t_rock : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_rock_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_moss : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_moss_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_turf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_sand : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_earth : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_mud : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_bed : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_fleck : filter_linear_mipmap, repeat_enable;

uniform vec3 rock_tint = vec3(1.0);
uniform vec3 moss_tint = vec3(1.0);
uniform vec3 turf_tint = vec3(1.0);
uniform vec3 sand_tint = vec3(1.0);
uniform float moss_amount = 1.0;
uniform float muddy = 0.0;            // 0 the low ground is sand, 1 it is tidal mud
uniform float guano = 0.0;            // white streaks on the bird cliffs
uniform float shade_depth = 1.0;      // how dark the cracks go

global uniform float g_tide;
global uniform float g_night;
global uniform float g_under;
global uniform float g_wet;             // how wet the rain has made everything
global uniform float g_snow;            // how much snow lies on whatever faces up
global uniform vec4 g_tone;             // the colour everything green takes on this island, and how far it goes towards it

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float lum(vec3 c) {
	return dot(c, vec3(0.3, 0.6, 0.1));
}

vec3 toned(vec3 c) {
	return mix(c, g_tone.rgb * lum(c) / 0.28, g_tone.a);
}


// under the sea (g_under = 1): moving nets of sunlight on whatever faces up
float sun_net(vec2 p) {
	vec2 q = p * 0.115 + texture(t_fleck, p * 0.031 + TIME * 0.006).rg * 0.16;
	float a = texture(t_fleck, q + vec2(TIME * 0.0085, TIME * 0.0042)).r;
	float b = texture(t_fleck, q * 1.27 + vec2(-TIME * 0.0066, TIME * 0.0075) + 0.37).g;
	return pow(clamp(1.0 - abs(a - b) * 5.5, 0.0, 1.0), 4.0);
}

void fragment() {
	vec3 n = normalize(wnrm);
	float ao = clamp(UV.x, 0.0, 1.0);
	float tint = clamp(UV.y, 0.0, 1.0);
	float edge = clamp(UV2.x, 0.0, 1.0);
	float below = UV2.y;
	vec4 m = COLOR;
	vec3 p = wpos;

	vec4 fl = texture(t_fleck, p.xz * 0.21 + vec2(p.y * 0.13, p.y * 0.07));
	vec4 fl2 = texture(t_fleck, vec2(p.x + p.z * 0.6, p.y * 0.8) * 0.37);

	// ---- rock, seen from the side it faces; every column takes its own part of the picture
	// (in steps: on the ground the tint changes little by little, and the picture would be dragged along with it like the grain in wood)
	float part = floor(tint * 9.0) / 9.0;
	vec2 off = vec2(fract(part * 17.13), fract(part * 41.71));
	vec3 w = pow(abs(n), vec3(5.0));
	w /= (w.x + w.y + w.z);
	vec2 ux = vec2(p.z * sign(n.x), -p.y) * 0.25 + off;
	vec2 uy = p.xz * 0.25 + off;
	vec2 uz = vec2(-p.x * sign(n.z), -p.y) * 0.25 + off;
	vec4 rx = texture(t_rock, ux);
	vec4 ry = texture(t_rock, uy);
	vec4 rz = texture(t_rock, uz);
	vec4 rock = rx * w.x + ry * w.y + rz * w.z;
	vec3 nx = texture(t_rock_n, ux).xyz * 2.0 - 1.0;
	vec3 ny = texture(t_rock_n, uy).xyz * 2.0 - 1.0;
	vec3 nz = texture(t_rock_n, uz).xyz * 2.0 - 1.0;
	vec3 bump = vec3(0.0, nx.y, nx.x * sign(n.x)) * w.x + vec3(ny.x, 0.0, -ny.y) * w.y + vec3(-nz.x * sign(n.z), nz.y, 0.0) * w.z;
	vec3 nr = normalize(n + bump * 0.9);
	vec3 c = rock.rgb * rock_tint;
	c *= 0.74 + 0.56 * tint;
	c = mix(c, c * vec3(1.10, 1.0, 0.90), smoothstep(0.55, 0.9, fract(tint * 7.7)) * 0.7);
	// chipped, sunlit edges
	float chip = edge * smoothstep(0.18, 0.55, fl2.r * 0.6 + rock.a * 0.6);
	c = mix(c, c * 1.75 + vec3(0.055, 0.052, 0.048), chip * 0.75);
	// colder and darker down towards the sea
	c *= mix(1.0, 0.72, smoothstep(0.4, 4.5, below));
	if (guano > 0.0) {
		// where the birds sit: white runs down the rock from every rim, thinning out as it goes
		vec2 along = vec2(p.x + p.z * 0.7, p.y * 0.07) + off * 0.3;
		float run = texture(t_fleck, along * 0.62).g * 0.6 + texture(t_fleck, along * vec2(1.9, 1.3) + 0.4).r * 0.4;
		float far = smoothstep(0.0, 3.4, below + (fl.b - 0.5) * 1.6);
		c = mix(c, vec3(0.60, 0.60, 0.55), guano * smoothstep(0.50 + far * 0.24, 0.66 + far * 0.24, run) * (1.0 - far * 0.75) * (0.55 + 0.45 * rock.a) * smoothstep(0.95, 0.5, n.y));
	}

	// ---- moss over the tops and down the cracks from the rim
	vec2 mu = w.y > max(w.x, w.z) ? p.xz * 0.25 : (w.x > w.z ? ux : uz);
	vec4 moss = texture(t_moss, mu);
	vec3 mn = texture(t_moss_n, mu).xyz * 2.0 - 1.0;
	float up = smoothstep(0.45, 0.88, n.y);
	float crack = (1.0 - smoothstep(0.35, 0.85, ao)) * (1.0 - smoothstep(0.3, 2.6, below));
	float spill = (1.0 - smoothstep(0.0, 1.2, below)) * (1.0 - n.y) * smoothstep(0.35, 0.75, fl2.b);
	float dry_land = smoothstep(0.55, 1.15, p.y);
	float want = m.r * moss_amount * dry_land * (up * 0.62 + crack * 0.6 + spill * 0.7);
	float mk = smoothstep(0.42, 0.60, want + (fl.r - 0.5) * 0.55 + (moss.a - 0.5) * 0.35);
	vec3 mc = toned(moss.rgb * moss_tint);

	// ---- turf: moss near the edges, greener grass further in
	vec4 turf = texture(t_turf, mu);
	float gk = m.a;
	float green = smoothstep(0.35, 0.65, fl.b * 0.7 + fl.g * 0.3 + (turf.a - moss.a) * 0.35);
	vec3 tc = mix(mc, toned(turf.rgb * turf_tint), green * 0.8);
	mc = mix(mc, tc, smoothstep(0.4, 0.7, gk));
	mk = max(mk, smoothstep(0.35, 0.62, gk + (moss.a - 0.5) * 0.5 + (fl.r - 0.5) * 0.35) * smoothstep(0.60, 0.82, n.y));
	c = mix(c, mc, mk);
	nr = normalize(mix(nr, normalize(n + vec3(mn.x, 0.0, -mn.y) * 0.9), mk));

	// ---- trodden earth
	vec4 earth = texture(t_earth, p.xz * 0.25);
	float ek = smoothstep(0.40, 0.62, m.b + (earth.a - 0.5) * 0.5 + (fl.g - 0.5) * 0.4);
	c = mix(c, earth.rgb * vec3(0.92, 0.94, 0.92), ek * 0.85);

	// ---- sand and mud
	vec4 sand = texture(t_sand, p.xz * 0.25);
	vec4 mud = texture(t_mud, p.xz * 0.25);
	float sk = smoothstep(0.36, 0.64, m.g + (sand.a - 0.5) * 0.35 + (fl.r - 0.5) * 0.4) * smoothstep(0.35, 0.7, n.y);
	vec3 sc = mix(sand.rgb * sand_tint, mud.rgb, muddy);
	float damp = 1.0 - smoothstep(g_tide + 0.02, g_tide + 0.34 + fl.g * 0.12, p.y);
	sc *= mix(vec3(1.0), vec3(0.60, 0.56, 0.54), damp);
	// the shape of the ripples
	sc *= 0.80 + 0.40 * mix(sand.a, mud.a, muddy);
	float pool = muddy * (1.0 - smoothstep(0.20, 0.34, mud.a + (fl.b - 0.5) * 0.5)) * sk;
	sc = mix(sc, vec3(0.10, 0.20, 0.20), pool * 0.85);
	c = mix(c, sc, sk);
	nr = normalize(mix(nr, n, max(sk, ek) * 0.8));

	// ---- under the sea fine silt settles on whatever is flat, in drifts
	if (g_under > 0.0) {
		float silt = smoothstep(0.80, 0.94, n.y) * smoothstep(0.30, 0.52, fl.r * 0.45 + fl.b * 0.35 + texture(t_fleck, p.xz * 0.055 + 0.3).g * 0.45) * (1.0 - mk) * g_under;
		c = mix(c, sand.rgb * sand_tint * (0.62 + 0.30 * sand.a), silt * 0.78);
		nr = normalize(mix(nr, n, silt * 0.8));
	}

	// ---- the sea floor
	vec4 bed = texture(t_bed, p.xz * 0.125);
	float bk = smoothstep(-0.45, -1.15, p.y + (fl.g - 0.5) * 0.5) * smoothstep(0.3, 0.7, n.y);
	c = mix(c, bed.rgb, bk);

	// ---- wet rock at the waterline, with a dark band of weed
	float wet = (1.0 - smoothstep(g_tide + 0.05, g_tide + 0.75, p.y + (fl2.a - 0.5) * 0.5)) * (1.0 - sk) * (1.0 - bk);
	c = mix(c, c * vec3(0.52, 0.60, 0.62), wet * 0.85);
	c = mix(c, vec3(0.055, 0.075, 0.035), wet * smoothstep(0.55, 0.8, fl2.g) * 0.5);

	// ---- snow on the tops, hanging a little way over every rim, thin where feet have been
	if (g_snow > 0.0) {
		float rag = (fl.g - 0.5) * 0.62 + (fl2.b - 0.5) * 0.40;
		float lies = smoothstep(0.30, 0.52, n.y + rag * 0.45);
		float over = (1.0 - smoothstep(0.10, 0.46, below + rag * 0.7)) * smoothstep(-0.30, 0.10, n.y) * step(0.001, below);
		float k = max(lies, over * 0.95) * smoothstep(g_tide + 0.22, g_tide + 0.52, p.y + rag * 0.4);
		k *= 1.0 - 0.80 * smoothstep(0.35, 0.60, m.b + rag * 0.5);
		k = smoothstep(1.0 - g_snow, 1.0 - g_snow + 0.30, k * (0.72 + 0.5 * fl.r));
		// drifts: long soft waves of it, blue in the hollows, with a fine crust
		vec4 dr = texture(t_fleck, p.xz * vec2(0.034, 0.061) + 0.17);
		vec4 dr2 = texture(t_fleck, p.xz * vec2(0.11, 0.19) + dr.rg * 0.10);
		float wavey = dr.g * 0.55 + dr2.b * 0.45;
		vec3 sn = mix(vec3(0.43, 0.54, 0.72), vec3(0.76, 0.81, 0.88), smoothstep(0.30, 0.68, wavey * 0.8 + 0.2 * n.y));
		sn *= 0.93 + 0.14 * fl2.r;
		c = mix(c, sn, k);
		nr = normalize(mix(nr, n, k * 0.85));
		wet *= 1.0 - k;
	}

	// ---- rain: dark and shining wherever it can lie, with puddles where the ground is flat
	if (g_wet > 0.0) {
		float up = smoothstep(0.05, 0.75, n.y);
		float w = g_wet * mix(0.45, 1.0, up) * (1.0 - bk);
		c *= mix(vec3(1.0), vec3(0.66, 0.70, 0.73), w);
		wet = max(wet, w * 0.92);
		pool = max(pool, g_wet * smoothstep(0.955, 0.985, n.y) * smoothstep(0.56, 0.66, fl2.r * 0.5 + fl.b * 0.5) * (1.0 - bk) * step(g_tide, p.y) * 0.85);
	}

	// ---- shade between the stones, cool and deep
	float s = clamp(mix(1.0, ao, shade_depth), 0.0, 1.0);
	c *= mix(vec3(0.16, 0.22, 0.28), vec3(1.0), smoothstep(0.10, 0.92, s));
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(nr, 0.0)).xyz);
	ROUGHNESS = mix(mix(0.92, 0.38, wet), 0.10, pool);
	SPECULAR = mix(0.22, 0.45, wet);
	AO = mix(1.0, s, 0.85);
	AO_LIGHT_AFFECT = 0.25;
	// moonlight picks out the edges so the cliffs never turn into black holes
	EMISSION = (c * vec3(0.30, 0.52, 0.66) * 0.10 + vec3(0.05, 0.10, 0.13) * chip * 0.25) * g_night * s;
	if (g_under > 0.0) {
		EMISSION += c * vec3(0.72, 1.05, 1.0) * sun_net(p.xz + p.y * 0.4) * smoothstep(0.15, 0.8, n.y) * s * 1.15 * g_under;
	}
}
