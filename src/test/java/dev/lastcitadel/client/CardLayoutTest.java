package dev.lastcitadel.client;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CardLayoutTest {
    @Test void sixLinesFitOnTheSmallestRewardCardWithoutCoveringArtwork() {
        for (int height = 111; height <= 135; height++) {
            for (int lines = 1; lines <= 10; lines++) {
                var layout = CardLayout.choose(height, lines);
                assertTrue(layout.iconY() >= 13);
                assertTrue(layout.iconY() + 13 < layout.nameY());
                assertTrue(layout.nameY() + 9 < layout.textY());
                assertTrue(layout.step() >= 10);
                assertTrue(layout.capacity(height) >= Math.min(lines, 6));
                int last = layout.textY() + (layout.capacity(height) - 1) * layout.step();
                assertTrue(last + 9 <= height - 4);
                assertTrue(last + layout.step() + 9 > height - 4);
            }
        }
        assertEquals(11, CardLayout.choose(111, 4).step());
        assertEquals(10, CardLayout.choose(111, 6).step());
        assertEquals(11, CardLayout.choose(135, 6).step());
    }
}
