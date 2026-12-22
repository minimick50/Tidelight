shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// A ring painted flat on the ground: range circles (dashed, slowly turning) and shock waves.
uniform vec4 col : source_color = vec4(1.0, 0.8, 0.4, 1.0);
uniform float width = 0.06;       // as a fraction of the radius
uniform float fill = 0.12;
uniform float dashed = 0.0;
uniform float t = 0.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float aa = fwidth(r) * 1.5;
	float ring = smoothstep(1.0 - width - aa, 1.0 - width, r) * (1.0 - smoothstep(1.0 - aa, 1.0, r));
	float inner = smoothstep(1.0 - width * 3.2 - aa, 1.0 - width * 3.2, r) * (1.0 - smoothstep(1.0 - width * 2.2 - aa, 1.0 - width * 2.2, r));
	float a = 0.0;
	if (dashed > 0.5) {
		float ang = atan(p.y, p.x) / 6.2831853 + 0.5;
		float dash = step(0.5, fract(ang * 48.0 + t * 0.15 * 7.6));
		float dark = smoothstep(1.0 - width * 2.0 - aa, 1.0 - width * 2.0, r) * (1.0 - smoothstep(1.0 + width * 0.6 - aa, 1.0 + width * 0.6, r));
		ALBEDO = mix(vec3(0.04, 0.03, 0.02), col.rgb, dash * ring);
		a = max(dark * 0.5, ring * dash) + inner * 0.25;
		ALBEDO = mix(ALBEDO, vec3(1.0, 0.95, 0.8), inner * (1.0 - ring));
	} else {
		ALBEDO = col.rgb;
		a = ring + inner * 0.35;
	}
	a = max(a, fill * (1.0 - smoothstep(1.0 - aa, 1.0, r)));
	ALPHA = a * col.a;
}
