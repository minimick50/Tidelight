shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// A pool of light under everything that comes out of the sea (scripts/units/marks.gd), so that it can be picked out from far away: violet for
// what has gone wrong, fire for people. INSTANCE_CUSTOM: colour, and in a how strong; what flies has it behind it instead (a + 2).
varying flat vec4 me;
varying flat float up;

void vertex() {
	me = INSTANCE_CUSTOM;
	up = step(1.5, me.a);
	me.a -= 2.0 * up;
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 flat_on = at + vec3(VERTEX.x, 0.0, -VERTEX.y) * size;
	vec3 facing = at + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y - INV_VIEW_MATRIX[2].xyz * 0.8) * size;
	vec4 p = VIEW_MATRIX * vec4(mix(flat_on, facing, up), 1.0);
	// a little nearer than it is: the road is not flat
	p.xyz *= 1.0 - 0.004 * (1.0 - up);
	POSITION = PROJECTION_MATRIX * p;
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float pool = 1.0 - smoothstep(0.15, 1.0, r);
	float rim = smoothstep(0.62, 0.80, r) * (1.0 - smoothstep(0.86, 1.0, r)) * (1.0 - up);
	ALBEDO = me.rgb * (1.0 + 0.5 * rim);
	ALPHA = clamp(pool * mix(0.52, 0.70, up) + rim * 0.34, 0.0, 1.0) * me.a;
}
