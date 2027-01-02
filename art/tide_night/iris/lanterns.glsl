// Tidewatch 1.0, LastCitadel B, 2027-01-02. LGPL-3.0-or-later.
// Sample the same 16 x 16 client lightmap as the non-Iris scene. Grey Noon normally
// reads just its sky column and computes a second orange torch term on top of it.
vec2 tideUV = clamp(lmcoord * (248.0 / 256.0), vec2(0.03125), vec2(0.96875));
vec3 tideShade = texture2D(lightmap, vec2(0.03125, tideUV.y)).rgb;
vec3 tideLit = texture2D(lightmap, tideUV).rgb;
float tideOpen = clamp((tideUV.y - 0.03125) / 0.9375, 0.0, 1.0);
vec3 tideNormal = mat3(gbufferModelViewInverse) * normal;
float tideFace = max(0.0, dot(tideNormal, vec3(-0.416, 0.515, -0.750)));
float tideUp = max(0.0, tideNormal.y);
omniLight = tideShade * (0.74 + 0.10 * tideUp);
directLightColor = vec3(0.145, 0.154, 0.158) * tideOpen * tideOpen;
directLightStrength = tideFace;
candleColor = max(tideLit - tideShade, vec3(0.0)) * (0.87 + 0.09 * tideUp);
// Preserve the native FULL_BRIGHT sentinel even when a translucent-emissive
// RenderType has deliberately disabled its lightmap (the Tidegate corona and spray).
#if defined GBUFFER_BLOCK || defined GBUFFER_ENTITIES || defined GBUFFER_TEXTURED
    if (min(lmcoord.x, lmcoord.y) > 0.96) {
        directLightStrength = 0.0;
        omniLight = vec3(0.0);
        candleColor = vec3(1.48);
    }
#else
    candleColor *= 1.0 + 0.36 * smoothstep(0.72, 0.99, lmcoord.x);
#endif
#ifdef DYN_HAND_LIGHT
    if (heldItemId == 11001 || heldItemId2 == 11001 || heldItemId == 11002 || heldItemId2 == 11002) {
        float reach = clamp(1.0 - gl_FogFragCoord / 12.0, 0.0, 1.0);
        candleColor = max(candleColor, vec3(0.64, 0.52, 0.40) * reach * reach);
    }
#endif
