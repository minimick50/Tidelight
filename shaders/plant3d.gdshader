shader_type spatial;
render_mode cull_disabled;
// Leaves, blades, petals, moss and sea weed. The colours are painted on the vertices (blender/plants.py).
// Works on single models and on MultiMesh: the per-instance colour multiplies COLOR before it gets here.
//
// The alpha of the vertex colour is not see-through, it is how loose the leaf is: 0 = held fast, 0.95 = a free tip.
// A model that was made without it (alpha 1) sways by its height above or below its root at y = 0 instead,
// so growing plants and hanging ones both work.

uniform float wind = 1.0;                                             // 0 = still air
uniform float sway_m = 0.11;                                          // how far the loosest tip moves, metres
uniform float speed = 1.0;                                            // under water: about 0.45, with more sway
uniform float wrap = 0.28;                                            // how far the light reaches round a clump
uniform float glow_through = 0.55;                                    // light shining through leaves from behind
uniform vec3 through_tint : source_color = vec3(1.0, 0.92, 0.45);     // light turns golden on its way through
uniform vec3 shade_tint : source_color = vec3(0.62, 0.86, 0.80);      // the cool colour of a leaf in shadow
uniform float fill = 0.03;                                            // a little light in the deepest shade
uniform vec3 night_tint : source_color = vec3(0.34, 0.80, 0.86);      // leaves at night: deep blue-green, never black
uniform float night_lift = 0.075;
global uniform float g_night;
global uniform float g_snow;
global uniform float g_wet;
global uniform vec4 g_tone;                                           // the colour everything green takes on this island

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float h = abs(VERTEX.y);
	float loose = COLOR.a < 0.985 ? COLOR.a : min(pow(h, 1.35) * 0.5, 1.0);
	float amount = loose * sway_m * wind;
	float t = TIME * speed;
	// slow gusts roll over the island from the west, one after another
	float roll = sin(t * 0.55 - dot(o.xz, vec2(0.21, 0.09)));
	float gust = 0.45 + 0.55 * roll * roll;
	// the whole plant leans and comes back
	vec3 sway = vec3(0.35 + 0.65 * sin(t * 1.5 + dot(o.xz, vec2(0.7, 0.45))), 0.0, 0.45 * sin(t * 1.15 + dot(o.xz, vec2(-0.5, 0.8))));
	// and every leaf trembles a little for itself
	vec3 quiver = vec3(sin(t * 4.3 + p.z * 11.0 + p.y * 7.0), 0.6 * sin(t * 3.7 + p.x * 9.0), sin(t * 3.9 + p.x * 12.0 - p.y * 5.0));
	vec3 move = (sway * gust + quiver * 0.22 * (0.3 + 0.7 * gust)) * amount;
	move.y -= dot(sway.xz, sway.xz) * gust * amount * 0.18 * step(0.0, VERTEX.y);
	VERTEX += inverse(mat3(MODEL_MATRIX)) * move;
}

void fragment() {
	// Godot turns the normal round on the back of a leaf. Ours point out of the whole clump, so both sides keep them.
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	vec3 c = COLOR.rgb;
	if (g_tone.a > 0.0) {
		// leaves and blades, from mustard to green; petals, bark and coral keep their own colour
		float most = max(c.r, c.g);
		float leafy = smoothstep(1.35, 2.1, (c.r + c.g) * 0.5 / max(c.b, 0.002)) * (1.0 - smoothstep(0.38, 0.62, abs(c.r - c.g) / max(most, 0.002))) * (1.0 - smoothstep(0.55, 0.80, most));
		c = mix(c, g_tone.rgb * dot(c, vec3(0.3, 0.6, 0.1)) / 0.28, g_tone.a * leafy);
	}
	if (g_snow > 0.0) {
		float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
		c = mix(c, vec3(0.84, 0.89, 0.96), smoothstep(0.35, 0.85, up) * g_snow * 0.85);
	}
	c *= 1.0 - 0.16 * g_wet;
	ALBEDO = c;
	ROUGHNESS = 1.0 - 0.45 * g_wet;
	SPECULAR = 0.30 * g_wet;
	float l = dot(c, vec3(0.30, 0.59, 0.11));
	EMISSION = mix(c, vec3(l), 0.35) * shade_tint * fill * (1.0 - g_night)
		+ (mix(c, vec3(l), 0.65) + 0.012) * night_tint * night_lift * g_night;
}

void light() {
	float d = dot(NORMAL, LIGHT);
	float front = clamp((d + wrap) / (1.0 + wrap), 0.0, 1.0);
	front *= mix(front, 1.0, 0.55);
	float back = clamp(-d * 0.8 + 0.2, 0.0, 1.0) * clamp(dot(-VIEW, LIGHT) * 0.5 + 0.5, 0.0, 1.0);
	DIFFUSE_LIGHT += (vec3(front) + through_tint * back * glow_through) * ATTENUATION * LIGHT_COLOR / PI;
}
