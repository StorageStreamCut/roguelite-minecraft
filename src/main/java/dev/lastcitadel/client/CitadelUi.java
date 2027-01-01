package dev.lastcitadel.client;

import com.mojang.blaze3d.systems.RenderSystem;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import org.joml.Quaternionf;
import static dev.lastcitadel.api.Contract.*;

/** Small local panels, Minecraft's pixel font and the existing icon atlas. Coordinates use line centres. */
public final class CitadelUi implements AutoCloseable {
    // tools/ui/export.cjs reads this order to build both texture atlases.
    public enum Art {
        WARRIOR, RANGER, MAGE, PRIEST, SWORD, BOW, STAFF, BOOK,
        RAM, BASTION, HARD, ARROWS, DASH, HUNT, METEOR, ICE,
        CHARGE, SMITE, SANCTIFY, GRACE, DAGGER, WAND, COIN, ROSE,
        BRONZE, SILVER, GOLDEN, MERCHANT, REST, EVENT, MINI, KING,
        BATTLE, BANNER, SWORD_SHIELD, BATTLE_AXE, ARBALEST, SWIFT_BOW, JUDGE, GLASS,
        GUARD, REBOUND, ORDER, CHILL, WOUND, BREATH, MIGHT, STRIDE,
        VITAL, RIFT, BLEED, GROUP, CROWN, CREST, SAND, TICK,
        WARNING, LOCK, LEFT, RIGHT, STAR, POINTER
    }

    public final GuiGraphics g;
    public final UiTheme theme = ThemeSettings.current();
    public final int width, height;
    private final Font font = Minecraft.getInstance().font;
    private final ResourceLocation atlas;

    @FunctionalInterface
    public interface Contrast {
        int luma(int x, int y, int width, int height, int span);
    }
    private final Contrast contrast;

    public CitadelUi(GuiGraphics graphics, UiViewport area) {
        this(graphics, area, null);
    }

    public CitadelUi(GuiGraphics graphics, UiViewport area, Contrast contrast) {
        this.contrast = contrast;
        g = graphics;
        width = area.width();
        height = area.height();
        atlas = id("textures/gui/themes/" + theme.id + "/atlas.png");
        g.pose().pushPose();
        g.pose().translate(area.left(), area.top(), 0);
        g.pose().scale(area.scale(), area.scale(), 1);
    }

    @Override public void close() {
        g.pose().popPose();
        RenderSystem.disableBlend();
    }

    void panel() {
        g.fill(0, 0, width, height, 0xe5000000 | theme.tint & 0x00ffffff);
    }

    public void row(int x, int y, int w, int h, boolean selected, boolean hot) {
        if (selected || hot)
            g.fill(x, y, x + w, y + h, selected ? theme.selection + (hot ? 0x20000000 : 0) : 0x38ffffff);
    }

    public void image(ResourceLocation path, int x, int y, int w, int h) {
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.blit(path, x, y, w, h, 0, 0, 1, 1, 1, 1);
    }

    public void art(Art symbol, int x, int y, int size) { art(symbol, x, y, size, 1); }

    public void art(Art symbol, int x, int y, int size, float opacity) {
        if (symbol == null || opacity <= 0) return;
        int cell = symbol.ordinal();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        boolean dark = bright(x, y, size);
        if (dark) g.setColor(.16f, .18f, .2f, opacity);
        else if (opacity < 1) g.setColor(1, 1, 1, opacity);
        try {
            g.blit(atlas, x - size / 2, y - size / 2, size, size,
                    cell % 8 * 192f, cell / 8 * 192f, 192, 192, 1536, 1536);
        } finally {
            if (dark || opacity < 1) g.setColor(1, 1, 1, 1);
        }
    }

    /** Retain the anchor passed by the lobby renderer without changing its dialogue or input. */
    public static void lobbyHint(GuiGraphics g, int y, String heading, String detail) {
        int max = Math.min(320, g.guiWidth() - 24);
        Font font = Minecraft.getInstance().font;
        int w = Math.min(max, Math.max(font.width(heading), font.width(detail))) + 12;
        int h = detail.isEmpty() ? 17 : 30;
        int top = Math.clamp(Math.round(g.guiHeight() * y / 900f) - h / 2, 4, g.guiHeight() - h - 4);
        try (var ui = new CitadelUi(g, new UiViewport(w, h, 1, (g.guiWidth() - w) / 2, top))) {
            ui.panel();
            ui.center(heading, w / 2, 8, max, ui.theme.key);
            if (!detail.isEmpty()) ui.center(detail, w / 2, 21, max, ui.theme.paper);
        }
    }

    public static Art crest(ResourceLocation role) {
        if (!role.getNamespace().equals(MOD_ID)) return null;
        return switch (role.getPath()) {
            case "warrior" -> Art.WARRIOR;
            case "ranger" -> Art.RANGER;
            case "mage" -> Art.MAGE;
            case "priest" -> Art.PRIEST;
            default -> null;
        };
    }

    void line(int x, int y, int x2, int y2, int thickness, int color, boolean dashed) {
        if (x == x2 && y == y2) return;
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().mulPose(new Quaternionf().rotateZ((float)Math.atan2(y2 - y, x2 - x)));
        int length = (int)Math.round(Math.hypot(x2 - x, y2 - y));
        int dash = dashed ? 2 : length;
        for (int i = 0; i < length; i += 2 * dash)
            g.fill(i, -thickness / 2, Math.min(i + dash, length), (thickness + 1) / 2, color);
        g.pose().popPose();
    }

    public int measure(String s) { return font.width(s); }

    public void label(String s, int x, int y, int max, int color) { text(s, x, y, max, color, 0); }
    public void right(String s, int x, int y, int max, int color) { text(s, x, y, max, color, 2); }
    public void center(String s, int x, int y, int max, int color) { text(s, x, y, max, color, 1); }

    private void text(String s, int x, int y, int max, int color, int anchor) {
        if (s.isEmpty() || max <= 0) return;
        if (font.width(s) > max) s = font.plainSubstrByWidth(s, Math.max(0, max - font.width("…"))) + "…";
        int span = font.width(s);
        int left = x - span * anchor / 2;
        if (contrast == null) g.drawString(font, s, left, y - 4, color, false);
        else drawLine(Component.literal(s).getVisualOrderText(), left, y, span, color);
    }

    /** Where a label crosses a bright object, switch the ink of just those glyphs.
     * Midtones follow the line so small texture changes do not alternate colours. */
    private void drawLine(FormattedCharSequence text, int x, int y, int span, int color) {
        if (contrast == null) {
            g.drawString(font, text, x, y - 4, color, false);
            return;
        }
        int threshold = bright(x + span / 2, y, span) ? 112 : 130;
        var dark = Style.EMPTY.withColor(darkInk(color) & 0x00ffffff);
        FormattedCharSequence adaptive = sink -> {
            int[] cursor = {x};
            return text.accept((index, style, code) -> {
                int advance = font.width(FormattedCharSequence.codepoint(code, style));
                int center = cursor[0] + advance / 2;
                cursor[0] += advance;
                boolean useDark = contrast.luma(center, y, width, height, advance) > threshold;
                return sink.accept(index, useDark ? dark : style, code);
            });
        };
        g.drawString(font, adaptive, x, y - 4, color, false);
    }

    public boolean bright(int x, int y, int span) {
        return contrast != null && contrast.luma(x, y, width, height, span) > 120;
    }

    public int ink(int x, int y, int span, int color) {
        return bright(x, y, span) ? darkInk(color) : color;
    }

    private static int darkInk(int color) {
        if (color == UiTheme.DANGER) return 0xff480505;
        if (color == UiTheme.SUCCESS) return 0xff002a16;
        return 0xff080b0f;
    }

    public List<FormattedCharSequence> wrap(String s, int max) {
        return font.split(Component.literal(s), max);
    }

    public void lines(List<FormattedCharSequence> lines, int x, int y, boolean centered, int color) {
        for (var line : lines) {
            int span = font.width(line);
            int left = centered ? x - span / 2 : x;
            drawLine(line, left, y, span, color);
            y += 11;
        }
    }

    public void rightLines(List<FormattedCharSequence> lines, int x, int y, int color) {
        for (var line : lines) {
            int span = font.width(line);
            drawLine(line, x - span, y, span, color);
            y += 11;
        }
    }

    public static String clock(int seconds) {
        int m = seconds / 60, s = seconds % 60;
        return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
    }

    public void header(String text) {
        label(text, 10, 13, width - 123, theme.paper);
    }

    void wallet(int coins) {
        String balance = Integer.toString(coins);
        int x = width - 10;
        art(Art.COIN, x - measure(balance) - 9, 32, 13);
        right(balance, x, 32, 70, theme.paper);
    }
}
