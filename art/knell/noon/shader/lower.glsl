// Grey Noon. Vapour collects in the sluice, leaving the first few metres clear.
// Work in blocks so that changing the client's render distance does not move the fog.
#if !defined NETHER && !defined THE_END && !defined UNKNOWN_DIM && V_CLOUDS > 0
    if (depth < .999999 && isEyeInWater == 0 && blindness < .01) {
        vec4 viewHit = gbufferProjectionInverse * vec4(vec3(texcoord, depth) * 2.0 - 1.0, 1.0);
        vec3 delta = mat3(gbufferModelViewInverse) * (viewHit.xyz / viewHit.w);
        vec3 hit = cameraPosition + delta;
        float rangeToEdge = max(0.0, length(delta) - 5.0);
        float trough = 1.0 - smoothstep(77.0, 95.0, cameraPosition.y + .58 * delta.y);
        vec2 moist = hit.xz * .007 + vec2(.00042, .00007) * frameTimeCounter;
        float drift = texture2D(gaux2, moist).r;
        float loss = 1.0 - exp(-rangeToEdge * (.0060 + .0085 * trough * drift) * KNELL_MIST);
        float nearFloor = 1.0 - smoothstep(0.0, 2.9, hit.y - (cameraPosition.y - 1.62));
        vec3 lightAsh = mix(vec3(.25, .294, .343), vec3(.33, .38, .397), nearFloor);
        blockColor.rgb = mix(blockColor.rgb, lightAsh, clamp(loss, 0.0, .86));
    }
#endif
