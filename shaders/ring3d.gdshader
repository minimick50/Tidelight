shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// A ring painted flat on the ground: range circles (dashed, slowly turning), and waves of sound running outwards.
uniform vec4 col : source_color = vec4(1.0, 0.8, 0.4, 1.0);
uniform float width = 0.06;       // of a dashed one, as a fraction of the radius
uniform float fill = 0.12;
uniform float dashed = 0.0;
uniform float t = 0.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float aa = fwidth(r) * 1.5;
	float ang = atan(p.y, p.x);
	if (dashed > 0.5) {
		float ring = smoothstep(1.0 - width - aa, 1.0 - width, r) * (1.0 - smoothstep(1.0 - aa, 1.0, r));
		float inner = smoothstep(1.0 - width * 3.2 - aa, 1.0 - width * 3.2, r) * (1.0 - smoothstep(1.0 - width * 2.2 - aa, 1.0 - width * 2.2, r));
		float dash = step(0.5, fract((ang / 6.2831853 + 0.5) * 48.0 + t * 0.15 * 7.6));
		float dark = smoothstep(1.0 - width * 2.0 - aa, 1.0 - width * 2.0, r) * (1.0 - smoothstep(1.0 + width * 0.6 - aa, 1.0 + width * 0.6, r));
		ALBEDO = mix(mix(vec3(0.04, 0.03, 0.02), col.rgb, dash * ring), vec3(1.0, 0.95, 0.8), inner * (1.0 - ring));
		float a = max(dark * 0.5, ring * dash) + inner * 0.25;
		ALPHA = max(a, fill * (1.0 - smoothstep(1.0 - aa, 1.0, r))) * col.a;
	} else {
		// a crest with a soft back, and two fainter ones after it, none of them quite round
		float q = r + 0.010 * sin(ang * 7.0 + t * 9.0) + 0.006 * sin(ang * 17.0 - t * 13.0);
		float crest = smoothstep(0.900, 0.955, q) * (1.0 - smoothstep(0.958, 0.988, q));
		float back = smoothstep(0.30, 0.955, q);
		back = back * back * back * (1.0 - smoothstep(0.955, 0.985, q));
		vec2 off = vec2((q - 0.80) / 0.022, (q - 0.655) / 0.018);
		float after = exp(-off.x * off.x) * 0.42 + exp(-off.y * off.y) * 0.22;
		float uneven = 0.80 + 0.20 * sin(ang * 5.0 + 1.3) * sin(ang * 11.0 + 0.4);
		ALBEDO = mix(col.rgb, vec3(1.0), crest * 0.35);
		ALPHA = clamp(max(crest * uneven, back * 0.40) + after * uneven, 0.0, 1.0) * col.a;
	}
}
