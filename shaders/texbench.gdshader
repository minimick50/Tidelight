shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// For the texture bench only: the painted surfaces laid on by world position, the way the islands use them.
// mode 0 rock with moss on top, 1 ground patches, 2 a base colour with a multiplier texture, 3 the sea

uniform int mode = 0;
uniform sampler2D rock_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D earth_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bed_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D water_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fleck_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mult_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 base : source_color = vec3(0.7, 0.6, 0.5);
uniform float metal = 0.0;
uniform float rough = 0.85;
uniform float relief = 1.0;
uniform float bias = -0.6;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

// upright faces are read with "down" in the picture = down in the world, so the painted light comes from above
vec2 uv_x(vec3 p, vec3 n) { return vec2(p.z * -sign(n.x) + 1.7, -p.y); }
vec2 uv_y(vec3 p) { return p.xz; }
vec2 uv_z(vec3 p) { return vec2(p.x, -p.y); }

vec3 weights(vec3 n) {
	vec3 w = pow(abs(n), vec3(6.0));
	return w / (w.x + w.y + w.z);
}

vec4 tri(sampler2D t, vec3 p, vec3 n, vec3 w, float s) {
	return texture(t, uv_x(p, n) * s, bias) * w.x + texture(t, uv_y(p) * s, bias) * w.y + texture(t, uv_z(p) * s, bias) * w.z;
}

// a normal map laid on the same way
vec3 tri_n(sampler2D t, vec3 p, vec3 n, vec3 w, float s, float k) {
	vec3 a = texture(t, uv_x(p, n) * s, bias).xyz * 2.0 - 1.0;
	vec3 b = texture(t, uv_y(p) * s, bias).xyz * 2.0 - 1.0;
	vec3 c = texture(t, uv_z(p) * s, bias).xyz * 2.0 - 1.0;
	a.xy *= k;
	b.xy *= k;
	c.xy *= k;
	vec3 r = vec3(a.z * n.x, a.y + n.y, -sign(n.x) * a.x + n.z) * w.x;
	r += vec3(b.x + n.x, b.z * n.y, -b.y + n.z) * w.y;
	r += vec3(c.x + n.x, c.y + n.y, c.z * n.z) * w.z;
	return normalize(r);
}

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 w = weights(n);
	vec3 p = wpos;
	vec3 c = vec3(0.5);
	vec3 nn = n;
	float ro = rough;
	if (mode == 0) {
		vec4 r = tri(rock_tex, p, n, w, 0.25);
		vec4 m = tri(moss_tex, p, n, w, 0.25);
		vec4 f = tri(fleck_tex, p, n, w, 0.11);
		// COLOR.r = metres below the rim, COLOR.g = how mossy this column is, COLOR.b = shade between the columns
		float up = smoothstep(0.55, 0.8, n.y);
		float hang = (COLOR.g * 1.1 - COLOR.r * 2.6 / (0.10 + f.g * f.r * 2.2)) * (1.0 - up);
		float lie = up * (COLOR.g * 2.0 - 0.45);
		float k = lie + hang - 0.35 + (f.b - 0.5) * 0.9 + (m.a - 0.5) * 0.55 - (r.a - 0.5) * 0.7;
		float mk = smoothstep(-0.03, 0.10, k);
		vec3 rn = tri_n(rock_n, p, n, w, 0.25, relief);
		vec3 mn = tri_n(moss_n, p, n, w, 0.25, relief);
		vec3 rc = r.rgb;
		// a soft shadow just under the moss
		rc *= 1.0 - 0.5 * smoothstep(-0.35, 0.0, k) * (1.0 - mk);
		c = mix(rc, m.rgb, mk);
		nn = normalize(mix(rn, mn, mk));
		float shade = mix(0.32, 1.0, COLOR.b);
		c *= shade;
		c = mix(c, c * vec3(0.75, 0.95, 1.1), (1.0 - COLOR.b) * 0.6);
		ro = mix(0.72, 0.95, mk);
	} else if (mode == 1) {
		vec4 g = texture(grass_tex, p.xz * 0.25, bias);
		vec4 s = texture(sand_tex, p.xz * 0.25, bias);
		vec4 e = texture(earth_tex, p.xz * 0.25, bias);
		vec4 u = texture(mud_tex, p.xz * 0.25, bias);
		vec4 f = texture(fleck_tex, p.xz * 0.11);
		// four fields side by side, their borders broken up by the height of what lies there
		float a = COLOR.r + (f.g - 0.5) * 0.28;
		float hs = s.a * 0.35 + (1.0 - smoothstep(0.0, 0.33, a));
		float hg = g.a * 0.5 + smoothstep(0.0, 0.33, a) * (1.0 - smoothstep(0.33, 0.60, a)) * 1.1;
		float he = e.a * 0.35 + smoothstep(0.33, 0.60, a) * (1.0 - smoothstep(0.66, 0.9, a)) * 1.05;
		float hu = u.a * 0.35 + smoothstep(0.66, 0.9, a);
		float top = max(max(hs, hg), max(he, hu)) - 0.12;
		vec4 b = max(vec4(hs, hg, he, hu) - top, 0.0);
		b /= b.x + b.y + b.z + b.w;
		c = s.rgb * b.x + g.rgb * b.y + e.rgb * b.z + u.rgb * b.w;
		float pool = b.w * (1.0 - smoothstep(0.10, 0.24, u.a));
		c = mix(c, c * 0.75 + vec3(0.02, 0.04, 0.05), pool);
		ro = mix(0.92, 0.12, pool);
	} else if (mode == 2) {
		vec2 uv = UV;
		vec3 k = texture(mult_tex, uv, bias).rgb;
		c = base * k * 2.0;
	} else {
		vec4 wt = texture(water_tex, p.xz * 0.25, bias);
		vec4 wb = texture(water_tex, p.xz * 0.11 + vec2(0.37, 0.61), bias);
		vec4 bd = texture(bed_tex, p.xz * 0.25 + (wt.a - 0.5) * 0.02, bias);
		float d = COLOR.r;                      // 0 at the rocks, 1 out at sea
		vec3 deep = vec3(0.0015, 0.050, 0.078);
		vec3 mid = vec3(0.003, 0.110, 0.130);
		vec3 shal = vec3(0.006, 0.250, 0.235);
		c = mix(shal, mid, smoothstep(0.05, 0.45, d));
		c = mix(c, deep, smoothstep(0.4, 1.0, d));
		c = mix(c, bd.rgb * vec3(0.30, 0.85, 0.75) * 0.75 + vec3(0.0, 0.05, 0.05), (1.0 - smoothstep(0.02, 0.4, d)) * 0.7);
		c += vec3(0.05, 0.22, 0.19) * wt.b * (1.0 - smoothstep(0.0, 0.5, d)) * 0.9;
		float wave = (wt.r - 0.5) * 1.3 + (wb.r - 0.5) * 1.2;
		c *= 1.0 + clamp(wave, -0.5, 1.5) * 1.1;
		c += vec3(0.01, 0.055, 0.06) * max(wave, 0.0);
		float lace = smoothstep(0.0, 1.0, wt.g * 1.2 - smoothstep(0.02, 0.20, d) * 1.25 + 0.12);
		c = mix(c, vec3(0.80, 0.92, 0.92), lace);
		nn = normalize(vec3((wt.a - 0.5) * 0.25, 1.0, (wb.a - 0.5) * 0.25));
		ro = mix(0.25, 0.9, lace);
	}
	ALBEDO = c;
	ROUGHNESS = ro;
	METALLIC = metal;
	SPECULAR = mode == 3 ? 0.3 : 0.15;
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz);
}
