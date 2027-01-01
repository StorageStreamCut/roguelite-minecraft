// Grey Noon. Water in the worn crown of flagstones. The joint stays dark.
// This material is assigned by ID, never by distance to a specific camera.
#if defined GBUFFER_TERRAIN && !defined NETHER && !defined THE_END
    if (knellWet > .01) {
        vec3 pos = knellVertex + cameraPosition;
        vec2 tiles = pos.xz;
        float grit = texture2D(tex, texcoord).r;
        float puddle = .48 + .22 * sin(tiles.x * 2.79 + sin(tiles.y * 1.8))
                    + .18 * cos(tiles.y * 3.23 + tiles.x) + .12 * sin(tiles.x * 9.0 + tiles.y * 8.0);
        float pool = smoothstep(.27, .73, puddle) * smoothstep(.12, .42, grit);
        float sheen = pow(clamp(1.0 - abs(normalize(knellVertex).y), .0, 1.0), 2.5);
        float damp = knellWet * KNELL_WET * pool * sheen;
        blockColor.rgb += damp * (omniLight * .38 + vec3(shadowValue) * .14 + finalCandleColor * .38);
    }
#endif
