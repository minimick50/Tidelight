shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Every model made in Blender (blender/kit.py). The mesh carries its colours, per-piece tint and shade in COLOR.rgb,
// worn edges in COLOR.a (0 on an edge), texture coordinates in metres in UV, and moss and shade in UV2.
// On top of that this paints the surface itself: tooled stone, wood grain, hammered brass, woven cloth.
// Lamps and windows glow brighter at night. Enemies flash when hit.

uniform sampler2DArray t_detail : filter_linear_mipmap_anisotropic, repeat_enable;   // stone, wood, metal, cloth
uniform sampler2D t_moss : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D t_fleck : filter_linear_mipmap, repeat_enable, hint_default_white;
// One material for every model. Each point carries the number of its material in UV2.y (blender/slim.py), and this holds
// five rows for each number (ModelLib fills it in):
//   rough, metal, detail_k, detail_scale       how strong the painted surface is, and its repeats per metre
//   layer, edge_k, mossy, is_eye               which painted surface; how much paler the worn edges are
//   edge_add, wear_at
//   wear_col, wear_k                           old paint and shell: patches where another colour shows through, with grime in the cracks
//   emit_col, emit_k
const int MOST = 200;
uniform vec4 table[1000];
global uniform float g_night;
global uniform float g_dusk;
global uniform float g_under;
global uniform float g_snow;
global uniform float g_wet;
global uniform float g_far;            // how far off the camera is, at night: creatures stand out more
instance uniform float flash = 0.0;
instance uniform vec4 tint : source_color = vec4(1.0);
instance uniform float corrupt = 0.0;
instance uniform float glow_boost = 1.0;
instance uniform float rim = 0.0;     // creatures: an outline of light so they read against the ground
// fresh paint (scripts/game/paint.gd): the two materials it goes on, which of their colours (0 all, 1 only teal, 2 only amber) and how bright
// those are without it; the colour and how well it covers; and a second colour with how that is laid on: 0 not at all, 1 in bands,
// 2 wound round, 3 a tile here and there, 4 a stripe down
instance uniform vec4 paint_on = vec4(-1.0);
instance uniform vec4 paint_a : source_color = vec4(0.0);
instance uniform vec4 paint_b : source_color = vec4(0.0);

varying flat int number;
varying flat vec4 plain;
varying vec3 spot;

void vertex() {
	float v = UV2.y + 100.0;
	number = clamp(int(floor(v)), 0, MOST - 1);
	UV2.y = clamp((v - floor(v) - 0.05) / 0.9, 0.0, 1.0);
	plain = COLOR;
	spot = VERTEX;
}

// the colour at a spot, before the grain of what is underneath
vec3 painted(vec3 at, vec3 one, vec3 two, int way, vec3 piece) {
	if (way == 1) {
		return mix(one, two, step(0.5, fract((at.y - 0.40) / 1.84)));
	}
	if (way == 2) {
		return mix(one, two, step(0.5, fract((at.y - 0.40) / 2.4 - atan(at.x, at.z) / 6.28319)));
	}
	if (way == 3) {
		return mix(one, two, step(0.52, fract(piece.r * 431.7 + piece.g * 977.3)));
	}
	if (way == 4) {
		return mix(one, two, step(0.5, fract(at.x * 1.6)));
	}
	return one;
}


// under the sea (g_under = 1): moving nets of sunlight on whatever faces up
float sun_net(vec2 p) {
	vec2 q = p * 0.115 + texture(t_fleck, p * 0.031 + TIME * 0.006).rg * 0.16;
	float a = texture(t_fleck, q + vec2(TIME * 0.0085, TIME * 0.0042)).r;
	float b = texture(t_fleck, q * 1.27 + vec2(-TIME * 0.0066, TIME * 0.0075) + 0.37).g;
	return pow(clamp(1.0 - abs(a - b) * 5.5, 0.0, 1.0), 4.0);
}

void fragment() {
	vec4 a0 = table[number * 5];
	vec4 a1 = table[number * 5 + 1];
	vec4 a2 = table[number * 5 + 2];
	vec4 a3 = table[number * 5 + 3];
	vec4 a4 = table[number * 5 + 4];
	float rough = a0.x;
	float metal = a0.y;
	float detail_k = a0.z;
	float mossy = a1.z;
	float is_eye = a1.w;
	float wear_at = a2.w;
	float wear_k = a3.w;
	vec3 emit_col = a4.rgb;
	float emit_k = a4.w;
	// edges are smoothed by shading a little outside the face. On a face thinner than a pixel that overshoots, and shows as a white
	// dot: such a face gets the plain colour of one of its corners
	vec4 step4 = fwidth(COLOR);
	vec4 col = clamp(mix(COLOR, plain, smoothstep(0.12, 0.30, max(step4.r, max(step4.g, step4.b)))), vec4(0.0), vec4(1.0));
	vec3 c = col.rgb * tint.rgb;
	float edge = 1.0 - col.a;
	float shade = clamp(1.0 - UV2.y, 0.0, 1.0);
	float gloss = rough;
	if (detail_k > 0.0) {
		vec3 d = texture(t_detail, vec3(UV * a0.w, a1.x)).rgb;
		c *= mix(vec3(1.0), d * 2.0, detail_k);
		gloss = clamp(rough + (0.5 - d.g) * 0.5 * detail_k, 0.08, 1.0);
		float chip = edge * smoothstep(0.25, 0.60, d.g);
		c = mix(c, c * (1.0 + a1.y) + a2.rgb * shade, chip);
	}
	bool take = paint_a.a > 0.0 && any(lessThan(abs(paint_on.xy - vec2(float(number))), vec2(0.5)));
	take = take && (paint_on.z < 0.5 || (paint_on.z < 1.5 ? plain.g > plain.r * 1.3 : plain.b < plain.r * 0.2));
	if (take && (spot.y > 0.36 || a1.x > 0.5)) {
		float l = dot(c, vec3(0.35, 0.5, 0.15)) / paint_on.w;
		float old = texture(t_fleck, UV * 0.42).g * 0.62 + texture(t_fleck, UV * 1.55 + 0.31).r * 0.38;
		// old paint flakes off stone and wood; cloth has been dyed
		float cover = paint_a.a * (a1.x > 2.5 ? 1.0 : (1.0 - 0.85 * smoothstep(0.585, 0.64, old)) * (1.0 - 0.45 * edge));
		c = mix(c, painted(spot, paint_a.rgb, paint_b.rgb, int(paint_b.a * 10.0 + 0.5), plain.rgb) * clamp(0.30 + 0.46 * l, 0.20, 0.95), cover);
	}
	if (wear_k > 0.0) {
		vec4 f1 = texture(t_fleck, UV * 0.42);
		vec4 f2 = texture(t_fleck, UV * 1.55 + 0.31);
		float w = f1.g * 0.62 + f2.r * 0.38;
		float patch_k = smoothstep(wear_at, wear_at + 0.045, w);
		float lip = smoothstep(wear_at - 0.05, wear_at, w) * (1.0 - patch_k);
		float l = dot(c, vec3(0.35, 0.5, 0.15));
		c *= mix(0.74, 1.16, f2.b);
		c = mix(c, c * 1.35 + 0.02, lip * 0.7 * wear_k);
		c = mix(c, a3.rgb * (0.45 + 1.5 * l), patch_k * wear_k);
		gloss = mix(gloss, 0.9, patch_k * wear_k);
	}
	if (mossy > 0.0) {
		vec4 m = texture(t_moss, UV * 0.5);
		float f = texture(t_fleck, UV * 0.45).r;
		float k = smoothstep(0.30, 0.62, UV2.x * 1.15 + (m.a - 0.5) * 0.45 + (f - 0.5) * 0.5) * step(0.02, UV2.x);
		c = mix(c, m.rgb * mix(0.35, 1.0, shade) * tint.rgb, k * mossy);
		gloss = mix(gloss, 0.95, k);
	}
	if (g_snow > 0.0 && rim < 0.5 && emit_k < 0.01 && rough > 0.2) {
		// snow on things that stand still. People and creatures shake it off
		vec3 sp = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float sup = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
		vec4 sf = texture(t_fleck, sp.xz * 0.33 + sp.y * 0.11);
		float thin = texture(t_fleck, sp.xz * 0.075 + 0.4).b;
		float k = smoothstep(0.52, 0.76, sup + (sf.g - 0.5) * 0.9 - 0.62 * smoothstep(0.42, 0.62, thin)) * smoothstep(0.16, 0.44, shade + (sf.b - 0.5) * 0.3);
		k = smoothstep(1.0 - g_snow, 1.0 - g_snow + 0.35, k);
		c = mix(c, mix(vec3(0.46, 0.56, 0.74), vec3(0.76, 0.81, 0.88), 0.35 + 0.65 * sf.r), k);
		gloss = mix(gloss, 0.92, k);
		metal *= 1.0 - k;
	}
	if (g_wet > 0.0 && emit_k < 0.01) {
		// rain runs off people and creatures, but it leaves stone and wood dark, and shining on top
		float up = smoothstep(-0.10, 0.80, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y);
		float w = g_wet * mix(0.35, 1.0, up) * (rim < 0.5 ? 1.0 : 0.35);
		c *= mix(1.0, 0.72, w * smoothstep(0.35, 0.75, rough));
		gloss = mix(gloss, gloss * 0.42, w);
	}
	c = mix(c, vec3(1.0, 0.96, 0.9), flash);
	ALBEDO = c;
	ROUGHNESS = gloss;
	METALLIC = metal;
	SPECULAR = 0.35;
	AO = mix(1.0, shade, 0.7);
	AO_LIGHT_AFFECT = 0.15;
	// lamps and windows: a creamy hot middle that falls away to deep amber at the edges of the glass
	float core = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	// (a cold light, the violet of what has gone wrong or the green of the deep, keeps its own colour)
	float warm = step(emit_col.b * 1.5, emit_col.r);
	vec3 hot = mix(emit_col * mix(vec3(0.62), vec3(0.80, 0.48, 0.30), warm), mix(emit_col, vec3(1.0, 0.66, 0.24), mix(0.15, 0.45, g_night) * warm), core) * mix(0.50, 1.05, core);
	vec3 e = hot * emit_k * mix(0.46, 1.7, max(g_night, g_dusk * 0.7)) * glow_boost;
	if (emit_k > 0.0 && metal < 0.01 && is_eye < 0.5) {
		ALBEDO *= 0.45;
	}
	if (is_eye > 0.5) {
		// a glassy eye: deep teal round the edge, lime and amber in the middle; violet when the sea has got into it
		float q = core * core;
		vec3 clean = mix(vec3(0.0, 0.10, 0.10), mix(vec3(0.02, 0.42, 0.34), vec3(0.95, 0.90, 0.28), smoothstep(0.45, 0.95, q)), smoothstep(0.05, 0.5, q));
		vec3 sick = mix(vec3(0.16, 0.02, 0.42), mix(vec3(0.55, 0.16, 1.0) * 1.5, vec3(1.0, 0.72, 1.0) * 2.4, smoothstep(0.55, 0.98, q)), smoothstep(0.05, 0.55, q));
		e = mix(clean * 0.85, sick, corrupt) * glow_boost;
		ALBEDO = vec3(0.03, 0.08, 0.08);
		ROUGHNESS = 0.06;
	}
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), mix(2.5, 3.6, corrupt));
	vec3 rc = mix(vec3(1.0, 0.86, 0.62) * 0.35, vec3(0.42, 0.62, 0.95) * 0.55, g_night);
	rc = mix(rc, vec3(0.50, 0.24, 1.0) * 0.55, corrupt);
	// moonlight fills the shadows a little so nothing turns into a black hole; people and creatures get more of it
	vec3 fill = c * mix(vec3(0.42, 0.62, 0.74), vec3(0.72, 0.66, 0.86), corrupt) * mix(0.10, mix(0.26, 0.42, corrupt), rim) * g_night;
	EMISSION = e + fill + vec3(1.0, 0.9, 0.8) * flash * 0.6 + rc * fr * rim * (1.0 + 1.2 * g_far) + rc * 0.35 * g_far * max(0.0, rim - 1.0);
	if (g_under > 0.0) {
		vec3 wp = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
		EMISSION += c * vec3(0.72, 1.05, 1.0) * sun_net(wp.xz + wp.y * 0.4) * smoothstep(0.10, 0.8, up) * shade * 1.0 * g_under;
	}
}
