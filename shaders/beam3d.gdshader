shader_type spatial;
render_mode blend_add, unshaded, cull_back, depth_draw_never, shadows_disabled;
// The great beam of the lighthouse: brightest at the lamp and along its heart, gone at the edges, with the damp of the sea drifting through it
// and long faint rays running down it. It thins out where it meets the ground instead of being cut off there.
// (With OpenGL there is no depth_tex to be had: there it is simply hidden by what stands in front of it.)
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
#endif
uniform float strength = 1.0;
varying float along;            // 0 at the lamp, 1 at the far end
varying float round_it;
varying vec3 spot;
varying vec3 axis;

void vertex() {
	along = 1.0 - (VERTEX.y / 22.0 + 0.5);
	round_it = atan(VERTEX.x, VERTEX.z);
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	axis = normalize((MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}

void fragment() {
	// how near the heart of it, looked at from the side
	vec3 v = VIEW - axis * dot(VIEW, axis);
	float mid = clamp(dot(NORMAL, v) / max(length(v), 0.05), 0.0, 1.0);
	float soft = pow(mid, 2.4);
	float heart = smoothstep(0.72, 1.0, mid) * (1.0 - smoothstep(0.0, 0.75, along));
	float left = clamp(1.0 - along, 0.0, 1.0);        // (at the very end it is a hair below nothing, and a power of that is no number)
	float fall = pow(left, 1.35) * smoothstep(0.0, 0.02, along) + 0.10 * (1.0 - smoothstep(0.55, 1.0, along));
	float damp = texture(noise_tex, spot.xz * 0.045 + vec2(TIME * 0.018, -TIME * 0.011)).r * 0.7 + texture(noise_tex, spot.xz * 0.13 - vec2(TIME * 0.03, 0.0)).g * 0.45;
	float rays = 0.90 + 0.10 * sin(round_it * 9.0 + 0.7) * sin(round_it * 23.0 + TIME * 0.15);
	float a = (soft * 0.85 + heart * 0.75) * fall * mix(1.0, 0.45 + damp, smoothstep(0.02, 0.35, along)) * rays * strength;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	float dz = texture(depth_tex, SCREEN_UV).r;
	vec4 sp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
	a *= clamp((VERTEX.z - sp.z / sp.w) / 1.6, 0.0, 1.0);
#else
	a *= 0.55;                  // light is added up differently there, and would glare
#endif
	ALBEDO = mix(vec3(1.0, 0.66, 0.30), vec3(1.0, 0.90, 0.66), clamp(heart + (1.0 - along) * 0.35, 0.0, 1.0)) * a * 0.85;
}
