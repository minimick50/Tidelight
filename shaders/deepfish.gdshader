shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// A fish in a shoal in the Drowned Town: it beats its tail from side to side, and its flank flashes when it turns to the light.

void vertex() {
	float k = clamp(0.35 - VERTEX.z, 0.0, 2.0);
	VERTEX.x += sin(TIME * 9.0 + float(INSTANCE_ID) * 1.7 - VERTEX.z * 5.0) * 0.10 * k;
}

void fragment() {
	vec3 c = COLOR.rgb;
	float belly = smoothstep(0.3, -0.6, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y);
	ALBEDO = mix(c, vec3(0.86, 0.95, 0.95), belly * 0.6);
	ROUGHNESS = 0.32;
	SPECULAR = 0.6;
	EMISSION = c * 0.12;
}
