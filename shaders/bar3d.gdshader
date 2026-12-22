shader_type spatial;
render_mode unshaded, blend_mix, depth_test_disabled, cull_disabled, shadows_disabled;
// A small health bar floating over a creature, always facing the camera.
uniform float ratio = 1.0;
uniform vec4 col : source_color = vec4(0.95, 0.35, 0.3, 1.0);
uniform float alpha = 1.0;

void vertex() {
	vec3 sc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), 1.0);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * sc.x, INV_VIEW_MATRIX[1] * sc.y, INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 uv = UV;
	float bx = 0.04;
	float by = 0.2;
	bool frame = uv.x < bx || uv.x > 1.0 - bx || uv.y < by || uv.y > 1.0 - by;
	float ix = (uv.x - bx) / (1.0 - 2.0 * bx);
	vec3 c = frame ? vec3(0.55, 0.42, 0.2) : (ix < ratio ? col.rgb * (uv.y < 0.45 ? 1.25 : 1.0) : vec3(0.06, 0.05, 0.07));
	ALBEDO = c;
	ALPHA = 0.95 * alpha;
}
