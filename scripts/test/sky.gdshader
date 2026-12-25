shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled, ambient_light_disabled;
// A sky behind the story pictures: the game itself looks down and never sees one. Night with stars, a moon and thin cloud that it lights
// from behind, an evening with the sun just gone, or a fair day.
uniform float night = 1.0;
uniform float dusk = 0.0;
uniform vec3 lamp = vec3(0.0, 0.4, -1.0);      // where the moon is, or the sun
uniform float cover = 0.5;                     // how much cloud
uniform float moon_size = 0.042;
uniform float shift = 0.0;
varying vec3 dir;

void vertex() { dir = normalize(VERTEX); }

float h3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float h2(vec2 p) { return h3(vec3(p, 7.7)); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float a = 0.5, s = 0.0;
	for (int i = 0; i < 7; i++) { s += a * noise(p); p = mat2(vec2(1.62, 1.18), vec2(-1.18, 1.62)) * p + 3.1; a *= 0.5; }
	return s;
}
float stars(vec3 d, float n, float few, float size) {
	vec3 p = d * n, c = floor(p);
	float s = 0.0;
	float k = h3(c);
	if (k > few) {
		vec3 at = vec3(h3(c + 1.7), h3(c + 5.1), h3(c + 9.3)) * 0.6 + 0.2;
		float r = length(fract(p) - at);
		float big = pow((k - few) / (1.0 - few), 6.0);
		s = smoothstep(size * (0.6 + big), 0.0, r) * (0.35 + 1.6 * big);
	}
	return s;
}

void fragment() {
	vec3 d = normalize(dir);
	float up = max(d.y, 0.0);
	vec3 m = normalize(lamp);
	float off = acos(clamp(dot(d, m), -1.0, 1.0));
	vec3 col = mix(mix(vec3(0.62, 0.86, 1.02), vec3(0.16, 0.42, 0.80), smoothstep(0.0, 0.7, up)), vec3(0.0), 0.0);
	vec3 eve = mix(vec3(1.25, 0.60, 0.26), vec3(0.62, 0.34, 0.42), smoothstep(0.0, 0.22, up));
	eve = mix(eve, vec3(0.13, 0.17, 0.38), smoothstep(0.12, 0.75, up));
	eve += vec3(1.2, 0.55, 0.20) * exp(-off * 3.2) * 0.9;
	vec3 dark = mix(vec3(0.022, 0.080, 0.125), vec3(0.006, 0.018, 0.052), smoothstep(0.0, 0.62, up));
	vec2 plane = d.xz / (up + 0.16);
	// a paler band across the night, with the most stars in it
	float band = exp(-pow(abs(dot(d, normalize(vec3(0.55, 0.45, 0.70)))) * 3.4, 2.0) * 1.0);
	dark += vec3(0.020, 0.040, 0.075) * band * (0.35 + 0.65 * fbm(plane * 2.3 + 11.0));
	float s = stars(d, 95.0, 0.962 - 0.03 * band, 0.17) + stars(d, 210.0, 0.970 - 0.05 * band, 0.26) * 0.5;
	dark += vec3(0.86, 0.94, 1.0) * s * 1.2 * smoothstep(0.02, 0.30, up);
	// the moon, with its seas on it, and the light round it
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), m)), top = cross(m, side);
	vec2 q = vec2(dot(d, side), dot(d, top)) / moon_size;
	float disc = smoothstep(1.0, 0.93, length(q));
	float seas = 0.42 + 0.62 * smoothstep(0.28, 0.72, fbm(q * 1.5 + 4.2));
	dark = mix(dark, vec3(0.92, 0.98, 0.94) * seas * (0.78 + 0.22 * sqrt(max(0.0, 1.0 - dot(q, q)))), disc);
	dark += vec3(0.30, 0.48, 0.62) * (exp(-off * 12.0) * 0.40 + exp(-off * 3.4) * 0.15);
	// thin cloud, bright where the light is behind it
	vec2 w = plane * vec2(0.85, 1.5) + shift;
	w += 0.55 * vec2(fbm(w * 0.9 + 1.3), fbm(w * 0.9 + 8.1));
	float c = fbm(w);
	float toward = fbm(w + normalize(m.xz / (m.y + 0.16) - plane + 0.0001) * 0.10);
	float thick = smoothstep(0.62 - 0.30 * cover, 0.96 - 0.22 * cover, c) * smoothstep(0.0, 0.10, d.y + 0.02);
	float edge = clamp((c - toward) * 5.0 + 0.42, 0.0, 1.0);
	float near = exp(-off * 2.2);
	vec3 cn = mix(vec3(0.016, 0.040, 0.075), vec3(0.34, 0.46, 0.58), clamp(edge * (0.20 + 1.15 * near), 0.0, 1.0));
	vec3 ce = mix(vec3(0.34, 0.20, 0.34), vec3(1.50, 0.74, 0.36), clamp(edge * (0.45 + 0.9 * near), 0.0, 1.0));
	vec3 cd = mix(vec3(0.70, 0.79, 0.90), vec3(1.18, 1.16, 1.12), edge);
	col = mix(col, cd, thick * 0.92);
	eve = mix(eve, ce, thick * 0.85);
	dark = mix(dark, cn, thick * 0.86);
	ALBEDO = mix(mix(col, eve, dusk), dark, night);
}
