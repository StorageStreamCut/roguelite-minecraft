package dev.lastcitadel.client.combat.night;

import org.joml.Vector3f;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The lightmap is a 16 by 16 table before the game applies gamma and status effects. */
class TideNightTest {
    private static Vector3f sample(int block, int sky, float flicker) {
        var c = new Vector3f();
        TideNight.Palette.SILVER.light(block, sky, flicker, c);
        return c;
    }

    @Test void neutralMoonAndLegibleUnlitInteriors() {
        var interior = sample(0, 0, 1.5f);
        var moon = sample(0, 15, 1.5f);
        assertTrue(interior.x > .035f && interior.z < .05f);
        assertTrue(moon.x > .14f && moon.z < .17f);
        for (int sky = 0; sky <= 15; sky++) {
            var c = sample(0, sky, 1.5f);
            assertTrue(c.x < c.y && c.y < c.z && c.z - c.x < .021f);
            assertEquals(c, sample(0, sky, 1.2f));
        }
    }

    @Test void warmLightFollowsTheLocalBlockLevel() {
        for (int sky = 0; sky <= 15; sky++) {
            for (float flicker : new float[]{1.2f, 1.5f, 1.8f}) {
                var shade = sample(0, sky, flicker);
                var prev = shade;
                for (int level = 1; level < 15; level++) {
                    var c = sample(level, sky, flicker);
                    assertTrue(c.isFinite() && c.x > prev.x && c.y > prev.y && c.z > prev.z);
                    float red = c.x - shade.x;
                    assertEquals(.86f * red, c.y - shade.y, .00001f);
                    assertEquals(.70f * red, c.z - shade.z, .00001f);
                    prev = c;
                }
            }
        }
        assertTrue(sample(11, 0, 1.5f).x > 2 * sample(5, 0, 1.5f).x);
    }

    @Test void fullBrightColumnStaysWithTheGame() {
        for (int sky = 0; sky <= 15; sky++) {
            var original = new Vector3f(1.17f, .97f, .81f);
            var lit = new Vector3f(original);
            TideNight.Palette.SILVER.light(15, sky, 1.5f, lit);
            assertEquals(original, lit);
        }
    }
}
