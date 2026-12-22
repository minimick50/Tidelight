shader_type canvas_item;
// The painted island. Grades the painting for day, dusk and night, lights the lamps,
// animates the water, draws the night sky and moon, the fog over unexplored ground,
// and up to 24 moving lights (lamps, the lighthouse beam, explosions).

uniform sampler2D light_tex : filter_linear;   // R lamp, G lamp pool, B water
uniform sampler2D mask2_tex : filter_linear;   // R halo, G sky
uniform sampler2D noise_tex : filter_linear, repeat_enable;
uniform vec2 stage_size = vec2(1536.0, 1024.0);
uniform float night = 0.0;
uniform float dusk = 0.0;
uniform float time_s = 0.0;
uniform float tide = 0.0;          // -1 low, +1 high
uniform vec2 moon = vec2(1345.0, 40.0);
uniform int zone_n = 0;
uniform vec4 zones[8];             // cx, cy, rx, ry  (stage px)
uniform float zone_open[8];
uniform int dyn_n = 0;
uniform vec4 dyn[24];              // x, y, radius, intensity (<0 darkens)
uniform vec4 dyn_col[24];
uniform float fog_alpha = 1.0;

float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float soft_ellipse(vec2 p, vec4 z) {
	vec2 d = (p - z.xy) / z.zw;
	return 1.0 - smoothstep(0.78, 1.0, length(d));
}

void fragment() {
	vec2 uv = UV;
	vec2 px = uv * stage_size;
	vec4 L = texture(light_tex, uv);
	float water = L.b;
	// water ripple: small refraction wobble on water only
	vec2 n1 = texture(noise_tex, px / 380.0 + vec2(time_s * 0.012, time_s * 0.007)).rg - 0.5;
	vec2 n2 = texture(noise_tex, px / 150.0 - vec2(time_s * 0.02, -time_s * 0.013)).rg - 0.5;
	vec2 wob = (n1 * 0.7 + n2 * 0.5) * water * 1.6 / stage_size;
	vec3 im = texture(TEXTURE, uv + wob).rgb;
	vec4 M = texture(mask2_tex, uv);
	float sky = M.g;
	float halo = M.r;
	float lamp = L.r;
	float pool = L.g;
	float lum = luma(im);

	// ----- day: lift the saturation a touch, sparkle on the water -----
	vec3 day = im;
	float glint = smoothstep(0.80, 0.98, texture(noise_tex, px / 90.0 + vec2(time_s * 0.05, time_s * 0.03)).r) * water;
	day += glint * vec3(0.20, 0.26, 0.24) * smoothstep(0.35, 0.7, lum);

	// ----- dusk: warm amber light, long shadows -----
	vec3 du = im * vec3(1.06, 0.80, 0.66);
	du = mix(du, du * vec3(0.62, 0.62, 0.86), smoothstep(0.55, 0.2, lum) * 0.6);
	du += im * vec3(1.0, 0.62, 0.30) * pool * 0.55 + im * lamp * 0.6;
	du = mix(du, vec3(0.95, 0.56, 0.34) * (0.55 + lum * 0.7), sky * 0.75);

	// ----- night -----
	vec3 base = vec3(lum * 0.22 + im.r * 0.12, lum * 0.30 + im.g * 0.10, lum * 0.50 + im.b * 0.18);
	base *= 0.78 + 0.35 * smoothstep(0.15, 0.8, lum);
	vec3 wcol = vec3(im.g * 0.03 + 0.005, im.g * 0.40 + im.b * 0.06, im.g * 0.36 + im.b * 0.30) * 1.3;
	float foam = clamp((lum - 0.75) / 0.2, 0.0, 1.0) * water;
	vec3 nb = mix(base, wcol, water) + foam * vec3(0.25, 0.55, 0.6);
	// glowing teal water, slow pulse
	float pulse = texture(noise_tex, px / 260.0 + vec2(-time_s * 0.01, time_s * 0.015)).b;
	nb += water * vec3(0.0, 0.10, 0.11) * (0.4 + pulse);
	float flick = 0.93 + 0.07 * sin(time_s * 7.0 + px.x * 0.05) * sin(time_s * 3.1 + px.y * 0.03);
	vec3 warmc = vec3(1.0, 0.64, 0.30);
	// lamp-lit ground takes the lamp's own colour instead of sitting on top of the blue night
	float pk = clamp(pool * 1.15, 0.0, 1.0) * (1.0 - water * 0.6);
	vec3 lampground = im * vec3(1.0, 0.70, 0.40) * (0.42 + pool * 1.05) * flick;
	vec3 ni = mix(nb, lampground, pk);
	ni += water * im * warmc * pool * 0.9 * flick;
	ni += im * lamp * 1.6 + halo * warmc * 1.25 * flick;
	ni += warmc * pool * pool * 0.08 * flick;
	// night sky: deep blue gradient, stars, moonlit cloud edges
	float hy = clamp(px.y / 100.0, 0.0, 1.0);
	vec3 skyc = mix(vec3(0.02, 0.04, 0.10), vec3(0.06, 0.15, 0.22), hy);
	skyc += vec3(0.20, 0.28, 0.36) * smoothstep(0.62, 0.95, lum) * 0.6;
	vec2 sg = floor(px / 3.0);
	float star = step(0.9975, hash(sg)) * (0.6 + 0.4 * sin(time_s * 2.0 + hash(sg + 3.0) * 20.0));
	skyc += star * vec3(0.9, 0.95, 1.0) * (1.0 - hy * 0.7);
	float md = length(px - moon);
	float disc = 1.0 - smoothstep(19.0, 21.5, md);
	float crater = texture(noise_tex, (px - moon) / 40.0 + 0.3).r;
	skyc = mix(skyc, vec3(0.93, 0.95, 0.88) * (0.85 + crater * 0.2), disc);
	skyc += vec3(0.45, 0.6, 0.7) * exp(-md / 60.0) * 0.55 * (1.0 - disc);
	ni = mix(ni, skyc, sky);
	// moon path on the water
	float mp = exp(-abs(px.x - moon.x - (px.y - 100.0) * 0.05) / (18.0 + px.y * 0.05)) * smoothstep(100.0, 160.0, px.y) * (1.0 - smoothstep(300.0, 700.0, px.y));
	float mglint = smoothstep(0.55, 0.9, texture(noise_tex, px / vec2(60.0, 14.0) + vec2(time_s * 0.03, 0.0)).g);
	ni += water * mp * mglint * vec3(0.55, 0.75, 0.8);
	// night fog wisps over the sea
	float wisp = texture(noise_tex, px / vec2(700.0, 260.0) + vec2(time_s * 0.006, 0.0)).r;
	ni += water * smoothstep(0.6, 0.9, wisp) * vec3(0.05, 0.09, 0.11);
	// vignette
	vec2 vc = uv - 0.5;
	ni *= 1.0 - 0.6 * dot(vc, vc) * 2.0;

	vec3 col = mix(day, du, dusk);
	col = mix(col, ni, night);

	// ----- moving lights -----
	for (int i = 0; i < dyn_n; i++) {
		vec4 d = dyn[i];
		vec2 dv = (px - d.xy) / vec2(1.0, 0.62);
		float f = 1.0 - smoothstep(0.0, d.z, length(dv));
		f *= f;
		if (d.w >= 0.0) {
			vec3 c = dyn_col[i].rgb;
			float k = d.w * mix(0.35, 1.0, night);
			vec3 lit_c = im * c * (0.5 + k * 1.1);
			col = mix(col, max(col, lit_c), clamp(f * k * 1.2, 0.0, 1.0) * night);
			col += im * c * f * k * mix(1.4, 0.45, night) + c * f * f * k * 0.12;
		} else {
			float g = luma(col);
			float fr = sqrt(f);
			col = mix(col, vec3(g * 0.62, g * 0.48, g * 0.40), fr * -d.w * 0.85);
		}
	}

	// ----- fog over ground not yet explored -----
	float seen = 0.0;
	for (int i = 0; i < zone_n; i++) {
		seen = max(seen, soft_ellipse(px, zones[i]) * zone_open[i]);
	}
	float fogn = texture(noise_tex, px / 520.0 + vec2(time_s * 0.008, time_s * 0.003)).r * 0.6
		+ texture(noise_tex, px / 170.0 - vec2(time_s * 0.015, 0.0)).g * 0.4;
	float hidden = 1.0 - seen;
	// a sea mist: thick in its billows, thinner between, the ground faintly showing through
	float thick = smoothstep(0.30, 0.72, fogn) * 0.45 + 0.5;
	float fog = hidden * thick * fog_alpha;
	vec3 fogc = mix(vec3(0.84, 0.89, 0.90), vec3(0.26, 0.35, 0.42), night);
	fogc = mix(fogc, vec3(0.90, 0.70, 0.58), dusk * (1.0 - night));
	fogc *= 0.86 + fogn * 0.3;
	// light from the edge of the explored ground catches the mist
	fogc += vec3(0.10, 0.16, 0.18) * night * smoothstep(0.0, 0.5, seen) * 2.0;
	vec3 under = mix(col, vec3(luma(col)), 0.5) * mix(0.75, 0.5, night);
	col = mix(col, mix(under, fogc, 0.9), clamp(fog * (1.0 - sky), 0.0, 1.0));
	COLOR = vec4(col, 1.0);
}
