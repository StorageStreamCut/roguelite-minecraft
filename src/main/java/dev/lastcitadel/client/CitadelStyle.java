package dev.lastcitadel.client;

import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.network.chat.Component;

/** Shared drawing primitives. All dimensions use the scaled Minecraft GUI coordinate system. */
final class CitadelStyle {
    static final int TEXT = 0xfff1eef9, MUTED = 0xffb7b2d1, GOLD = 0xfff6d595, LINE = 0xff87684d;
    static final int MINT = 0xff93dfcc, RED = 0xffff908d, INK = 0xff110f21, SOFT = 0xff26223e;
    private CitadelStyle() {}

    static void field(GuiGraphics g, int w, int h, boolean full) {
        g.fillGradient(0, 0, w, h, full ? 0xff0a0920 : 0x9c080716, full ? 0xff211638 : 0xc018112b);
        var random = new java.util.Random(539);
        for (int i = 0; i < Math.min(780, w * h / 650); i++) {
            int x = random.nextInt(w), y = random.nextInt(h);
            if (i % 23 == 0) {
                g.fill(x - 1, y, x + 2, y + 1, 0x817e7ea0);
                g.fill(x, y - 2, x + 1, y + 3, 0x817e7ea0);
            }
            g.fill(x, y, x + 1, y + 1, i % 4 == 0 ? 0xd5d3c4dd : 0x76797799);
        }
    }

    static void diamond(GuiGraphics g, int x, int y, int r, int color) {
        for (int i = -r; i <= r; i++) {
            int dx = r - Math.abs(i);
            g.fill(x - dx, y + i, x + dx + 1, y + i + 1, color);
        }
    }

    static void line(GuiGraphics g, int x, int y, int endX, int endY, int color, int thick) {
        var pose = g.pose();
        pose.pushPose();
        pose.translate(x, y, 0);
        pose.mulPose(Axis.ZP.rotation((float) Math.atan2(endY - y, endX - x)));
        g.fill(0, -thick / 2, (int) Math.round(Math.hypot(endX - x, endY - y)), (thick + 1) / 2, color);
        pose.popPose();
    }

    static void rule(GuiGraphics g, int x, int y, int width) {
        g.fill(x, y, x + width, y + 1, LINE);
        diamond(g, x, y, 2, GOLD);
        diamond(g, x + width - 1, y, 2, GOLD);
    }

    static void frame(GuiGraphics g, int x, int y, int w, int h) {
        g.fill(x - 4, y - 4, x + w + 4, y + h + 4, 0x66100d18);
        g.fill(x, y, x + w, y + h, LINE);
        g.fillGradient(x + 1, y + 1, x + w - 1, y + h - 1, 0xff221c38, INK);
        g.renderOutline(x + 4, y + 4, w - 8, h - 8, 0xff4a3c4b);
        for (int a : new int[]{x + 4, x + w - 5}) for (int b : new int[]{y + 4, y + h - 5}) {
            diamond(g, a, b, 3, GOLD);
            diamond(g, a, b, 1, INK);
        }
    }

    static String fit(Font font, String text, int limit) {
        return font.width(text) <= limit ? text : font.plainSubstrByWidth(text, Math.max(0, limit - font.width("…"))) + "…";
    }

    static final class Action extends AbstractButton {
        private final Runnable command;
        private final boolean primary;
        Action(int x, int y, int width, int height, String name, boolean enabled, boolean primary,
               String tip, Runnable command) {
            super(x, y, width, height, Component.literal(name));
            active = enabled;
            this.primary = primary;
            this.command = command;
            if (!tip.isBlank()) setTooltip(Tooltip.create(Component.literal(tip)));
        }
        @Override public void onPress() { if (active) command.run(); }
        @Override protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
        }
        @Override protected void renderWidget(GuiGraphics g, int mx, int my, float delta) {
            boolean lit = active && isHoveredOrFocused();
            int x = getX(), y = getY();
            int edge = !active ? 0xff413b50 : lit ? TEXT : primary ? GOLD : 0xff696083;
            int fill = !active ? 0xff1a1729 : lit ? 0xff48365f : primary ? 0xff513627 : SOFT;
            g.fill(x, y, x + width, y + height, edge);
            g.fillGradient(x + 1, y + 1, x + width - 1, y + height - 1, fill, active ? 0xff1d192e : 0xff171526);
            if (lit) diamond(g, x + 4, y + height / 2, 1, GOLD);
            var font = Minecraft.getInstance().font;
            var text = fit(font, getMessage().getString(), width - 14);
            g.drawCenteredString(font, text, x + width / 2, y + (height - 8) / 2,
                    active ? (primary ? GOLD : TEXT) : 0xff9a94aa);
        }
    }
}
