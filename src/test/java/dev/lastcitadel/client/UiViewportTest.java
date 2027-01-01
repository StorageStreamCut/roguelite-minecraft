package dev.lastcitadel.client;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class UiViewportTest {
    @Test void panelsStayLocalAndPixelAlignedAtTheSupportedScales() {
        for (int h : new int[]{720, 1080}) {
            for (int scale = 1; scale <= h / 240; scale++) {
                int w = Math.ceilDiv(h * 16 / 9, scale);
                int height = Math.ceilDiv(h, scale);
                for (int[] size : new int[][]{{324,178}, {350,196}, {354,192}, {362,202}, {248,102}, {262,140}}) {
                    var screen = UiViewport.panel(w, height, size[0], size[1]);
                    int pixelScale = Math.min(scale, h / 360);
                    assertEquals(pixelScale, scale * screen.scale(), .001f);
                    assertTrue(screen.width() * screen.scale() <= w * .57f);
                    assertTrue(screen.height() * screen.scale() <= height * .57f);
                    assertTrue(screen.x(0) > 0 && screen.x(size[0]) < w);
                    assertTrue(screen.y(0) > 0 && screen.y(size[1]) < height);
                    assertEquals(size[0] * screen.scale(), screen.x(size[0]) - screen.x(0), 1f);
                    assertEquals(size[1] * screen.scale(), screen.y(size[1]) - screen.y(0), 1f);
                    assertEquals(w / 2f, screen.x(size[0] / 2), .5f);
                    assertEquals(height / 2f, screen.y(size[1] / 2), .5f);
                }
            }
        }
    }

    @Test void hudKeepsItsCentreAndAnUnobstructedOuterMarginAfterResize() {
        for (int[] size : new int[][]{{640,360}, {427,240}, {480,270}, {960,540}, {853,360}, {320,240}}) {
            var hud = UiViewport.hud(size[0], size[1]);
            assertEquals(size[0] / 2f, hud.x(hud.width() / 2), 1f);
            assertEquals(size[1] / 2f, hud.y(hud.height() / 2), 1f);
            assertTrue(hud.width() >= 640 && hud.height() >= 360);
            assertTrue(hud.x(14) > 0 && hud.x(hud.width() - 14) < size[0]);
        }
    }
}
