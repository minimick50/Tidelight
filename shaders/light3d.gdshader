shader_type spatial;
render_mode blend_add, unshaded, cull_back, depth_draw_never, shadows_disabled;
// A line of light from one place to another: a cylinder one metre tall and one metre across, stretched between them (Fx.stretch).
// Bright in the middle and gone at the edge, narrow where it leaves the lamp and wider where it lands, with a shimmer running along it.
uniform vec4 glow : source_color = vec4(1.0, 0.62, 0.25, 0.6);
uniform vec4 core : source_color = vec4(1.0, 0.92, 0.70, 1.0);
uniform float strength = 1.0;
uniform float from_w = 0.55;
uniform float to_w = 1.15;
uniform float fades = 0.0;            // 1 = it lands on nothing: weaker and weaker, and gone at the far end
varying float along;
varying float metres;
varying vec3 axis;

void vertex() {
	along = VERTEX.y + 0.5;
	VERTEX.xz *= mix(from_w, to_w, along);
	metres = length(MODEL_MATRIX[1].xyz) * along;
	axis = normalize((MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}

void fragment() {
	// how near the middle of it, looked at from the side
	vec3 v = VIEW - axis * dot(VIEW, axis);
	float mid = clamp(abs(dot(NORMAL, v)) / max(length(v), 0.05), 0.0, 1.0);
	float shimmer = 0.88 + 0.12 * sin(metres * 3.1 - TIME * 17.0) * sin(metres * 1.3 - TIME * 7.0);
	float ends = smoothstep(0.0, 0.05, along) * (1.0 - 0.45 * smoothstep(0.93, 1.0, along));
	ends *= mix(1.0, (1.0 - along) * (1.0 - along * 0.5), fades);
	float soft = pow(mid, 3.2) * glow.a;
	float hot = smoothstep(0.80, 0.995, mid) * core.a * mix(1.0, 0.72, along);
	ALBEDO = (glow.rgb * soft + core.rgb * hot) * shimmer * ends * strength;
}
