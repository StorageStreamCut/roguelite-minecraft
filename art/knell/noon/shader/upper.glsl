// Grey Noon, LastCitadel B, 2027-01-01. LGPL-3.0-or-later.
// A fixed eclipse high above scud that crosses the sightline and the towers.
vec3 knellSky(vec3 ray, vec3 bank) {
    vec2 uv = vec2(0.5 + atan(ray.x, -ray.z) * 0.15915494,
                   0.9 - asin(clamp(ray.y, -1.0, 1.0)) * 0.5729578);
    vec3 plate = texture2D(gaux4, vec2(uv.x, clamp(uv.y, .002, .997))).rgb;
    float rim = smoothstep(.63, .99, plate.r);
    vec3 noon = plate * (.68 + rim * .77);
    vec2 wind = vec2(.00068, -.00012) * frameTimeCounter;
    vec2 lower = ray.xz * (.036 / max(ray.y + .064, .05)) + .00092 * cameraPosition.xz;
    float ash = texture2D(gaux2, lower + wind).r;
    float lace = texture2D(gaux2, lower.yx * 3.13 - wind * 1.5).r;
    float depth = smoothstep(.38, .68, ash * .78 + lace * .22);
    float horizon = smoothstep(-.02, .13, ray.y);
    float dark = depth * horizon * (1.0 - rim * .65);
    vec3 lowCloud = vec3(.083, .105, .121) + .09 * bank + vec3(.10) * (1.0 - depth);
    return mix(noon, lowCloud, .62 * dark);
}
