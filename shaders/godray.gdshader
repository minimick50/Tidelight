shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
// A shaft of sunlight coming down through deep water.
uniform float strength = 0.10;
uniform vec3 colour : source_color = vec3(0.62, 0.95, 0.92);

void fragment() {
	float side = 1.0 - abs(UV.x * 2.0 - 1.0);
	float along = smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.55, UV.y);
	float streak = 0.7 + 0.3 * sin(UV.x * 31.0 + TIME * 0.4) * sin(UV.x * 13.0 - TIME * 0.23);
	ALBEDO = colour;
	ALPHA = pow(max(side, 0.0), 1.6) * along * streak * strength;
}
