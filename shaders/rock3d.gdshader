shader_type spatial;
// Island rock: grey-blue cliff stone from the island painting, moss and grass on the tops,
// wet and darker where the sea reaches it.

uniform sampler2D rock_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float tex_scale = 0.18;
uniform vec3 rock_a : source_color = vec3(0.36, 0.38, 0.42);
uniform vec3 rock_b : source_color = vec3(0.55, 0.55, 0.56);
uniform vec3 moss : source_color = vec3(0.38, 0.44, 0.17);
uniform vec3 grass : source_color = vec3(0.24, 0.33, 0.15);
uniform vec3 mud : source_color = vec3(0.52, 0.43, 0.33);
uniform float moss_amount = 1.0;
global uniform float g_tide;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec3 tri(sampler2D t, vec3 p, vec3 n, float s) {
	vec3 w = pow(abs(n), vec3(4.0));
	w /= (w.x + w.y + w.z);
	return texture(t, p.zy * s).rgb * w.x + texture(t, p.xz * s).rgb * w.y + texture(t, p.xy * s).rgb * w.z;
}

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 tx = tri(rock_tex, wpos, n, tex_scale);
	float nz = tri(noise_tex, wpos, n, 0.07).r;
	float nz2 = tri(noise_tex, wpos, n, 0.31).g;
	float lum = dot(tx, vec3(0.33));
	vec3 base = mix(rock_a, rock_b, smoothstep(0.25, 0.75, lum * 0.8 + nz2 * 0.4));
	base *= 0.78 + 0.5 * lum;
	// facets: darker strata on the steep faces
	float strata = smoothstep(0.45, 0.55, fract(wpos.y * 0.9 + nz * 1.6));
	base *= mix(1.0, 0.86, strata * (1.0 - n.y));
	// moss and grass on anything facing up
	float up = smoothstep(0.55, 0.85, n.y + (nz - 0.5) * 0.9) * smoothstep(0.25, 0.55, nz2 + nz * 0.5);
	float mz = up * moss_amount * smoothstep(0.2, 0.9, wpos.y + 0.5);
	vec3 top = mix(grass, moss, smoothstep(0.3, 0.7, nz2 + nz * 0.4));
	top *= 0.75 + 0.5 * nz;
	base = mix(base, top, mz);
	// moss streaks hanging down the faces
	float streak = smoothstep(0.62, 0.8, texture(noise_tex, vec2(wpos.x * 0.35 + wpos.z * 0.35, wpos.y * 0.06)).b) * (1.0 - n.y) * moss_amount;
	base = mix(base, moss * 0.8, streak * 0.55);
	// tidal mud on the low flats: brown, wet, with pools
	float flat_low = smoothstep(0.9, 0.97, n.y) * (1.0 - smoothstep(0.25, 0.5, wpos.y)) * step(-1.0, wpos.y);
	vec3 mudc = mud * (0.75 + 0.5 * nz2) * (0.85 + 0.3 * lum);
	base = mix(base, mudc, flat_low);
	// little pools left in the mud
	float pool = smoothstep(0.62, 0.68, texture(noise_tex, wpos.xz * 0.09).r) * flat_low;
	base = mix(base, vec3(0.20, 0.34, 0.36), pool * 0.8);
	// wet band and barnacle dark at the waterline
	float wet = 1.0 - smoothstep(g_tide + 0.1, g_tide + 0.9, wpos.y);
	base *= mix(1.0, 0.55, wet);
	base = mix(base, base * vec3(0.8, 0.95, 1.0), wet * 0.5);
	ALBEDO = base;
	ROUGHNESS = mix(mix(0.92, 0.35, wet), 0.08, pool);
	SPECULAR = 0.3;
}
