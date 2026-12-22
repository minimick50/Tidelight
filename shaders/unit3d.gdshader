shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Characters, creatures and defences: the painted sprites standing in the 3D world.
// They always face the locked camera (the angle the art was drawn from), take the world's
// real lights (sun, moon, lamps, lantern pools), cast real shadows, and keep the light rule:
// clean warm glow for good things, violet glow for corrupted creatures.

uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform float flip = 0.0;
uniform float corrupt = 0.0;
uniform float flash = 0.0;
uniform vec4 tint : source_color = vec4(1.0);
uniform float glow_power = 0.7;
uniform float ao = 0.3;
uniform float sat = 0.9;
global uniform float g_night;

vec3 rgb2hsv(vec3 c) {
	vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	float e = 1.0e-10;
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

void vertex() {
	// face the camera, keep the node's scale; feet stay on the node's position
	vec3 sc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * sc.x, INV_VIEW_MATRIX[1] * sc.y, INV_VIEW_MATRIX[2] * sc.z, MODEL_MATRIX[3]);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	vec2 uv = vec2(mix(UV.x, 1.0 - UV.x, flip), UV.y);
	vec4 c = texture(tex, uv);
	vec3 col = c.rgb;
	vec3 hsv = rgb2hsv(col);
	float lum = dot(col, vec3(0.299, 0.587, 0.114));
	// the art's own lights: warm brass glints and teal glass
	float warm = smoothstep(0.03, 0.08, hsv.x) * (1.0 - smoothstep(0.17, 0.22, hsv.x));
	float teal = smoothstep(0.40, 0.45, hsv.x) * (1.0 - smoothstep(0.55, 0.60, hsv.x));
	float lm = smoothstep(0.72, 0.92, hsv.z) * smoothstep(0.25, 0.5, hsv.y) * max(warm, teal);
	lm = max(lm, smoothstep(0.94, 1.0, lum) * 0.5);
	if (corrupt > 0.0) {
		// a dark creature's eyes and lures burn violet instead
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
	col *= 1.0 - ao * smoothstep(0.82, 1.0, UV.y);
	ALBEDO = col;
	vec3 gcol = corrupt > 0.0 ? vec3(0.62, 0.22, 1.0) : col;
	EMISSION = gcol * lm * glow_power * (0.1 + g_night * 1.4) + vec3(flash) + col * 0.08 * g_night;
	// light it as if it faced half towards the camera and half up, so the sun and lamps read on it
	NORMAL = normalize(mix(vec3(0.0, 0.0, 1.0), (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, 0.45));
	ROUGHNESS = 0.9;
	ALPHA = c.a * tint.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = uv * vec2(textureSize(tex, 0));
}
