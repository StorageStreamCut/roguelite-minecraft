package dev.lastcitadel.client;

import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.inventory.tooltip.BelowOrAboveWidgetTooltipPositioner;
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

    @Test void rewardTooltipLeavesCloseButtonClearForKeyboardAndMouse() {
        for (int height : new int[]{720, 1080}) {
            for (int scale = 1; scale <= height / 240; scale++) {
                int sw = Math.ceilDiv(height * 16 / 9, scale), sh = Math.ceilDiv(height, scale);
                int tall = Math.min(250, sh - 14), top = (sh - tall) / 2;
                var close = new ScreenRectangle(sw / 2 - 60, top + tall - 50, 120, 19);
                int span = Math.min(486, sw - 18);
                for (int count = 1; count <= 3; count++) {
                    int slot = (span - 27) / count;
                    for (int i = 0; i < count; i++) {
                        var card = new ScreenRectangle((sw - span) / 2 + 16 + i * slot,
                                top + 53, slot - 5, tall - 115);
                        for (var anchor : java.util.List.of(new BelowOrAboveWidgetTooltipPositioner(card),
                                new MenuTooltipPositioner(card))) {
                            var positioner = TooltipBounds.wrap(anchor, card.top(), close);
                            for (int h : new int[]{20, 40, 60, 120}) {
                                for (int y : new int[]{card.top(), card.top() + 40, card.bottom() - 1}) {
                                    var p = positioner.positionTooltip(sw, sh, card.left() + 5, y, 170, h);
                                    assertTrue(p.x() >= 5 && p.x() + 175 <= sw && p.y() >= 5 && p.y() + h + 5 <= sh);
                                    if (h + 10 <= close.top() - card.top()) {
                                        assertTrue(p.y() - 5 >= card.top() && p.y() + h + 5 <= close.top(),
                                                "Header or footer obscured at " + sw + "x" + sh);
                                    }
                                    assertTrue(p.x() + 175 <= close.left() || p.x() - 5 >= close.right()
                                            || p.y() + h + 5 <= close.top() || p.y() - 5 >= close.bottom(),
                                            "Close button obscured at " + sw + "x" + sh);
                                }
                            }
                        }
                    }
                }
            }
        }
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
