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
            if (close != null && left - MARGIN < close.right() && left + w + MARGIN > close.left()
                    && top - MARGIN < close.bottom() && top + h + MARGIN > close.top()) {
                // Both vanilla anchors can put a tall card's description over the only exit.
                // Keep it near the anchor if it fits beside the button, otherwise above the cards.
                if (left < close.left() && w + 2 * MARGIN <= close.left()) {
                    left = close.left() - w - MARGIN;
                } else if (left + w > close.right() && close.right() + w + 2 * MARGIN <= width) {
                    left = close.right() + MARGIN;
                } else {
                    top = Math.max(MARGIN, cardTop - h - MARGIN);
                }
            }
            return new Vector2i(left, top);
        };
    }

    private static int bound(int start, int screen, int size) {
        return Math.max(MARGIN, Math.min(start, screen - size - MARGIN));
    }
}
