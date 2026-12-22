shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Every model made in Blender (blender/kit.py). The mesh carries its colours, per-piece tint and shade in COLOR.rgb,
// worn edges in COLOR.a (0 on an edge), texture coordinates in metres in UV, and moss and shade in UV2.
// On top of that this paints the surface itself: tooled stone, wood grain, hammered brass, woven cloth.
// Lamps and windows glow brighter at night. Enemies flash when hit.

uniform float rough = 0.8;
uniform float metal = 0.0;
uniform vec3 emit_col : source_color = vec3(0.0);
uniform float emit_k = 0.0;
uniform float is_eye = 0.0;
uniform sampler2D t_detail : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D t_moss : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D t_fleck : filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float detail_k = 0.0;         // how strong the painted surface is
uniform float detail_scale = 0.5;     // repeats per metre
uniform float edge_k = 0.0;           // how much paler the worn edges are
uniform vec3 edge_add = vec3(0.0);
uniform float mossy = 0.0;
global uniform float g_night;
global uniform float g_dusk;
instance uniform float flash = 0.0;
instance uniform vec4 tint : source_color = vec4(1.0);
instance uniform float corrupt = 0.0;
instance uniform float glow_boost = 1.0;
instance uniform float rim = 0.0;     // creatures: an outline of light so they read against the ground

void fragment() {
	vec3 c = COLOR.rgb * tint.rgb;
	float edge = 1.0 - COLOR.a;
	float shade = 1.0 - UV2.y;
	float gloss = rough;
	if (detail_k > 0.0) {
		vec3 d = texture(t_detail, UV * detail_scale).rgb;
		c *= mix(vec3(1.0), d * 2.0, detail_k);
		gloss = clamp(rough + (0.5 - d.g) * 0.5 * detail_k, 0.08, 1.0);
		float chip = edge * smoothstep(0.25, 0.60, d.g);
		c = mix(c, c * (1.0 + edge_k) + edge_add * shade, chip);
	}
	if (mossy > 0.0) {
		vec4 m = texture(t_moss, UV * 0.5);
		float f = texture(t_fleck, UV * 0.45).r;
		float k = smoothstep(0.30, 0.62, UV2.x * 1.15 + (m.a - 0.5) * 0.45 + (f - 0.5) * 0.5) * step(0.02, UV2.x);
		c = mix(c, m.rgb * mix(0.35, 1.0, shade) * tint.rgb, k * mossy);
		gloss = mix(gloss, 0.95, k);
	}
	c = mix(c, vec3(1.0, 0.96, 0.9), flash);
	ALBEDO = c;
	ROUGHNESS = gloss;
	METALLIC = metal;
	SPECULAR = 0.35;
	AO = mix(1.0, shade, 0.7);
	AO_LIGHT_AFFECT = 0.15;
	// lamps and windows: a creamy hot middle that falls away to deep amber at the edges of the glass
	float core = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	vec3 hot = mix(emit_col * vec3(0.80, 0.48, 0.30), mix(emit_col, vec3(1.0, 0.72, 0.34), 0.45), core) * mix(0.50, 1.05, core);
	vec3 e = hot * emit_k * mix(0.62, 1.0, max(g_night, g_dusk * 0.7)) * glow_boost;
	if (emit_k > 0.0 && metal < 0.01 && is_eye < 0.5) {
		ALBEDO *= 0.45;
	}
	if (is_eye > 0.5) {
		e = mix(vec3(0.55, 0.95, 0.7) * 0.6, vec3(0.6, 0.25, 1.0) * 2.2, max(corrupt, g_night)) * glow_boost;
	}
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	vec3 rc = mix(vec3(1.0, 0.86, 0.62) * 0.35, vec3(0.42, 0.62, 0.95) * 0.55, g_night);
	rc = mix(rc, vec3(0.62, 0.34, 1.0) * 0.9, corrupt);
	// moonlight fills the shadows a little so nothing turns into a black hole; people and creatures get more of it
	vec3 fill = c * vec3(0.42, 0.62, 0.74) * mix(0.10, 0.26, rim) * g_night;
	EMISSION = e + fill + vec3(1.0, 0.9, 0.8) * flash * 0.6 + rc * fr * rim;
}
