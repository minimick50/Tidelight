shader_type canvas_item;
// Characters, creatures and defences standing on the painting.
// Takes the light at its feet so it sits in the scene's lamp pools at night.

global uniform float g_night;
global uniform float g_dusk;
uniform vec3 lit = vec3(0.0);      // light at the unit's feet (lamp pools, beam, towers)
uniform float corrupt = 0.0;       // dark creatures: violet glow instead of clean light
uniform float flash = 0.0;
uniform vec4 tint : source_color = vec4(1.0);
uniform float glow_power = 0.7;
uniform float rim = 0.0;
uniform float wade = 0.0;         // fraction of the art below the waterline
uniform float ao = 0.3;           // darkening where the art meets the ground
uniform float sat = 0.88;         // pulls the sprite's saturation toward the painting's

vec3 rgb2hsv(vec3 c) {
	vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	float e = 1.0e-10;
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 col = c.rgb;
	vec3 hsv = rgb2hsv(col);
	float lum = dot(col, vec3(0.299, 0.587, 0.114));
	float warm = smoothstep(0.03, 0.08, hsv.x) * (1.0 - smoothstep(0.17, 0.22, hsv.x));
	float teal = smoothstep(0.40, 0.45, hsv.x) * (1.0 - smoothstep(0.55, 0.60, hsv.x));
	float lm = smoothstep(0.72, 0.92, hsv.z) * smoothstep(0.25, 0.5, hsv.y) * max(warm, teal);
	lm = max(lm, smoothstep(0.94, 1.0, lum) * 0.5);
	if (corrupt > 0.0) {
		// the creatures' own glow (eyes, lures) is the "light" - in a dark creature it burns violet
		float eyeh = smoothstep(0.10, 0.14, hsv.x) * (1.0 - smoothstep(0.52, 0.58, hsv.x));
		float eye = smoothstep(0.74, 0.92, hsv.z) * smoothstep(0.30, 0.55, hsv.y) * eyeh;
		float g = dot(col, vec3(0.33));
		col = mix(col, mix(vec3(g), col, 0.85) * vec3(0.94, 0.88, 0.97), corrupt * 0.15);
		col = mix(col, vec3(0.62, 0.22, 1.0) * (0.55 + lum * 0.8), eye * corrupt);
		lm = mix(lm, eye, corrupt);
	}
	float g0 = dot(col, vec3(0.299, 0.587, 0.114));
	col = mix(vec3(g0), col, sat);
	col *= tint.rgb;
	// contact shading: the base of the art sits in the ground's shadow
	col *= 1.0 - ao * smoothstep(0.80, 1.0, UV.y);
	// dusk: warm key light; night: cool moonlight plus whatever lights the feet
	vec3 dusk_c = col * vec3(1.04, 0.82, 0.68);
	vec3 amb = vec3(0.30, 0.40, 0.56);
	float top = 1.0 - UV.y;
	vec3 night_c = col * (amb + lit * 1.25 + corrupt * vec3(0.16, 0.10, 0.22)) + col * vec3(0.10, 0.16, 0.22) * top * rim;
	vec3 o = mix(col, dusk_c, g_dusk);
	o = mix(o, night_c, g_night);
	vec3 gcol = corrupt > 0.0 ? vec3(0.62, 0.22, 1.0) : col;
	o += gcol * lm * glow_power * (0.15 + g_night * 1.1);
	o += vec3(flash);
	float a = c.a * tint.a;
	if (wade > 0.0) {
		float line = 1.0 - wade;
		float under = smoothstep(line - 0.02, line + 0.06, UV.y);
		o = mix(o, o * vec3(0.35, 0.65, 0.7) + vec3(0.0, 0.05, 0.06), smoothstep(line - 0.12, line, UV.y) * 0.6);
		a *= 1.0 - under;
	}
	COLOR = vec4(o, a);
}
