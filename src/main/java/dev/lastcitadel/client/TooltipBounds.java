package dev.lastcitadel.client;

import net.minecraft.client.gui.screens.inventory.tooltip.ClientTooltipPositioner;
import org.joml.Vector2i;

final class TooltipBounds {
    private static final int MARGIN = 5;

    private TooltipBounds() {}

    // Keep vanilla mouse and keyboard anchors unless the tooltip border would leave the screen.
    static ClientTooltipPositioner wrap(ClientTooltipPositioner anchor) {
        return (width, height, x, y, w, h) -> {
            var pos = anchor.positionTooltip(width, height, x, y, w, h);
            return new Vector2i(bound(pos.x(), width, w), bound(pos.y(), height, h));
        };
    }

    private static int bound(int start, int screen, int size) {
        return Math.max(MARGIN, Math.min(start, screen - size - MARGIN));
    }
}
