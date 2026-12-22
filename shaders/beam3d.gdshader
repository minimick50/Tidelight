shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never;
// The lighthouse beam: a soft cone of warm light, brightest at its source.
uniform float strength = 1.0;
varying float along;
void vertex() {
	along = 1.0 - (VERTEX.y / 22.0 + 0.5);   // 0 at the lamp (top of the cone), 1 at the far end
}
void fragment() {
	float edge = pow(abs(dot(NORMAL, VIEW)), 1.6);
	float fall = (1.0 - smoothstep(0.0, 1.0, along)) * (0.35 + 0.65 * (1.0 - along));
	ALBEDO = vec3(1.0, 0.82, 0.52) * edge * fall * strength * 0.55;
}
