shader_type canvas_item;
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
	vec3 hsv = rgb2hsv(c.rgb);
	float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	float warm = smoothstep(0.03, 0.08, hsv.x) * (1.0 - smoothstep(0.17, 0.22, hsv.x));
	float teal = smoothstep(0.40, 0.45, hsv.x) * (1.0 - smoothstep(0.55, 0.60, hsv.x));
	float lm = smoothstep(0.72, 0.92, hsv.z) * smoothstep(0.25, 0.5, hsv.y) * max(warm, teal);
	lm = max(lm, smoothstep(0.93, 1.0, lum) * 0.6);
	float g = dot(c.rgb, vec3(0.33));
	vec3 col = mix(c.rgb, mix(vec3(g), c.rgb, 0.55) * vec3(0.78, 0.74, 0.86), 0.6);
	col = mix(col, vec3(0.62, 0.3, 1.0) * (0.5 + lum), lm);
	COLOR = vec4(col, c.a) * COLOR;
}
