package dev.lastcitadel.client;

import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.inventory.tooltip.MenuTooltipPositioner;
import org.joml.Vector2i;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class TooltipBoundsTest {
    @Test void tallCardNearTopAtMaximumGuiScale() {
        var anchor = new MenuTooltipPositioner(new ScreenRectangle(16, 48, 92, 130));
        assertTrue(anchor.positionTooltip(427, 240, 20, 50, 170, 94).y() < 0);
        var pos = TooltipBounds.wrap(anchor).positionTooltip(427, 240, 20, 50, 170, 94);
        assertEquals(5, pos.y());
        assertEquals(32, pos.x());
    }

    @Test void preserveValidAnchorsAndKeepBordersVisible() {
        var bounded = TooltipBounds.wrap((sw, sh, x, y, w, h) -> new Vector2i(x, y));
        for (int height : new int[]{720, 1080}) {
            for (int scale = 1; scale <= height / 240; scale++) {
                int sw = Math.ceilDiv(height * 16 / 9, scale), sh = Math.ceilDiv(height, scale);
                assertEquals(new Vector2i(12, 42), bounded.positionTooltip(sw, sh, 12, 42, 170, 94));
                assertEquals(new Vector2i(sw - 175, sh - 99),
                        bounded.positionTooltip(sw, sh, sw, sh, 170, 94));
                assertEquals(new Vector2i(5, 5), bounded.positionTooltip(sw, sh, -1, -24, 170, 94));
            }
        }
    }
}
