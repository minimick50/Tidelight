shader_type spatial;
render_mode unshaded, shadows_disabled;
// Raiders' fire: red at the edges, orange, then yellow in the middle, licking about. Never the clean amber of a lamp.
uniform float heart = 0.0;            // 1 = the inner tongue of the flame
instance uniform float flash = 0.0;
varying float lick;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float a = sin(TIME * 9.0 + w.x * 5.0 + w.y * 7.0) + 0.6 * sin(TIME * 15.0 + w.z * 9.0 - w.y * 11.0);
	VERTEX += NORMAL * a * 0.012;
	VERTEX.x += a * 0.010;
	lick = a;
}

void fragment() {
	float f = clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
	float k = clamp(smoothstep(0.15, 1.0, f) + lick * 0.09 + heart * 0.35, 0.0, 1.3);
	vec3 c = mix(vec3(0.62, 0.035, 0.004), vec3(1.0, 0.20, 0.012), smoothstep(0.0, 0.55, k));
	c = mix(c, vec3(1.15, 0.52, 0.06), smoothstep(0.55, 1.2, k));
	ALBEDO = c + vec3(flash * 0.4);
}
