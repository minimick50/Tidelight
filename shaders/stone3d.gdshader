shader_type spatial;
// Fitted stone: cobbles on top of the roads and plazas, cut blocks on the walls and towers.
// Drawn procedurally so it stays crisp at any distance, coloured like the painting's warm stone.

uniform int mode = 0;               // 0 cobbles (world XZ), 1 blocks (mesh UV * uv_scale, metres), 2 blocks (world-projected)
uniform vec2 uv_scale = vec2(1.0, 1.0);
uniform vec3 stone_a : source_color = vec3(0.70, 0.60, 0.48);
uniform vec3 stone_b : source_color = vec3(0.56, 0.50, 0.44);
uniform vec3 mortar : source_color = vec3(0.30, 0.27, 0.24);
uniform vec3 moss : source_color = vec3(0.34, 0.40, 0.17);
uniform float block_w = 0.55;
uniform float block_h = 0.32;
uniform float moss_amount = 0.6;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D detail_tex : source_color, filter_linear_mipmap, repeat_enable;
global uniform float g_tide;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec2 hash2(vec2 p) {
	p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
	return fract(sin(p) * 43758.5453);
}

// voronoi cobbles: distance to edge and a per-stone id
vec3 cobble(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	float d1 = 8.0;
	float d2 = 8.0;
	vec2 id = vec2(0.0);
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 g = vec2(float(x), float(y));
			vec2 o = 0.5 + 0.38 * sin(6.2831 * hash2(i + g));
			vec2 r = g + o - f;
			float d = dot(r, r);
			if (d < d1) {
				d2 = d1;
				d1 = d;
				id = i + g;
			} else if (d < d2) {
				d2 = d;
			}
		}
	}
	return vec3(sqrt(d2) - sqrt(d1), hash2(id));
}

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 col;
	float edge;
	float sid;
	float sid2;
	if (mode == 0) {
		vec3 c = cobble(wpos.xz * 2.2);
		edge = c.x;
		sid = c.y;
		sid2 = c.z;
	} else {
		vec2 uv = UV * uv_scale;
		if (mode == 2) {
			if (abs(n.y) > 0.7) {
				uv = wpos.xz;
			} else if (abs(n.x) > abs(n.z)) {
				uv = vec2(wpos.z, -wpos.y);
			} else {
				uv = vec2(wpos.x, -wpos.y);
			}
		}
		float row = floor(uv.y / block_h);
		uv.x += mod(row, 2.0) * block_w * 0.5;
		vec2 cell = vec2(floor(uv.x / block_w), row);
		vec2 f = vec2(fract(uv.x / block_w) * block_w, fract(uv.y / block_h) * block_h);
		edge = min(min(f.x, block_w - f.x), min(f.y, block_h - f.y)) * 6.0;
		vec2 h = hash2(cell);
		sid = h.x;
		sid2 = h.y;
	}
	float nz = texture(noise_tex, wpos.xz * 0.11 + wpos.y * 0.07).r;
	vec3 det = texture(detail_tex, (mode == 0 ? wpos.xz : UV * uv_scale) * 0.6).rgb;
	col = mix(stone_a, stone_b, sid);
	col *= 0.86 + 0.28 * sid2;
	col *= 0.8 + 0.4 * dot(det, vec3(0.33));
	float gap = smoothstep(0.03, 0.14, edge);
	// rounded stones: lighter in the middle
	col *= 0.82 + 0.22 * smoothstep(0.05, 0.5, edge);
	col = mix(mortar, col, gap);
	// moss in the gaps and on top of walls
	float mz = (1.0 - gap) * smoothstep(0.45, 0.7, nz) * moss_amount;
	if (mode >= 1) {
		mz += smoothstep(0.85, 0.98, n.y) * smoothstep(0.4, 0.6, nz) * moss_amount;
	}
	col = mix(col, moss * (0.7 + 0.5 * nz), clamp(mz, 0.0, 1.0));
	float wet = 1.0 - smoothstep(g_tide + 0.05, g_tide + 0.7, wpos.y);
	col *= mix(1.0, 0.5, wet);
	ALBEDO = col;
	ROUGHNESS = mix(0.85, 0.3, wet);
	SPECULAR = 0.35;
}
