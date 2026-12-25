shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// Lightning (Fx.zap): one ribbon laid along a crooked way and all its arms, always turned to the camera. Two points for every corner:
// NORMAL is the way it runs there, UV.x which side (-1 or 1), UV.y how far along, UV2.x half how wide.
uniform vec4 col : source_color = vec4(0.78, 0.89, 1.0, 1.0);
uniform float strength = 1.0;
varying float side;
varying float along;

void vertex() {
	vec3 at = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 run = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 out_ = cross(run, normalize(at));
	at += out_ / max(length(out_), 0.05) * UV.x * UV2.x;
	POSITION = PROJECTION_MATRIX * vec4(at, 1.0);
	side = UV.x;
	along = UV.y;
}

void fragment() {
	float d = abs(side);
	float hot = 1.0 - smoothstep(0.10, 0.24, d);
	float soft = pow(clamp(1.0 - d, 0.0, 1.0), 2.6);
	ALBEDO = (mix(col.rgb, vec3(1.0), 0.75) * hot * 1.6 + col.rgb * soft * 0.55) * col.a * strength * (1.0 - 0.55 * along);
}
