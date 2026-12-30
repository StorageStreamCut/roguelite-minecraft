package dev.lastcitadel.client;

import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.screens.inventory.tooltip.ClientTooltipPositioner;
import org.joml.Vector2i;

final class TooltipBounds {
    private static final int MARGIN = 5;

    private TooltipBounds() {}

    // Keep vanilla mouse and keyboard anchors unless the tooltip border would leave the screen.
    static ClientTooltipPositioner wrap(ClientTooltipPositioner anchor) {
        return wrap(anchor, 0, null);
    }

    static ClientTooltipPositioner wrap(ClientTooltipPositioner anchor, int cardTop, ScreenRectangle close) {
        return (width, height, x, y, w, h) -> {
            var pos = anchor.positionTooltip(width, height, x, y, w, h);
            int left = bound(pos.x(), width, w);
            int top = bound(pos.y(), height, h);
            if (close != null) {
                // Reserve the entire footer, including the hint below the button. A keyboard
                // anchor can land above the heading even without touching the button.
                int lastTop = close.top() - h - MARGIN;
                top = Math.max(MARGIN, Math.min(lastTop, Math.max(cardTop + MARGIN, top)));
            }
            return new Vector2i(left, top);
        };
    }

    private static int bound(int start, int screen, int size) {
        return Math.max(MARGIN, Math.min(start, screen - size - MARGIN));
    }
}
