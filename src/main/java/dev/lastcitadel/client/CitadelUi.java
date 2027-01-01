package dev.lastcitadel.client;

import com.mojang.blaze3d.systems.RenderSystem;
import java.util.List;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.neoforged.neoforge.client.NeoForgeRenderTypes;
import org.joml.Quaternionf;
import static dev.lastcitadel.api.Contract.*;

/** Native design grid shared by Minecraft screens, widgets and the HUD. Text positions are line centres. */
public final class CitadelUi implements AutoCloseable {
    private static final Style BODY = Style.EMPTY.withFont(id("body")), TITLE = Style.EMPTY.withFont(id("title"));
    private static final ResourceLocation SHADE = texture("shade");

    public enum Scene {
        SKY("sky"), KEEP("citadel"), SHOP("merchant"), CLIFF("cliff"), ATLAS("atlas");
        private final ResourceLocation graphite, night;

        Scene(String name) {
            graphite = texture(UiTheme.GRAPHITE.id + "/" + name);
            night = texture(UiTheme.NIGHT.id + "/" + name);
        }

        ResourceLocation forTheme(UiTheme theme) { return theme == UiTheme.GRAPHITE ? graphite : night; }
    }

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
    private final Font font;
    private final UiViewport area;

    public CitadelUi(GuiGraphics graphics, UiViewport area) {
        this.g = graphics;
        this.area = area;
        this.font = Minecraft.getInstance().font;
        g.pose().pushPose();
        g.pose().translate(area.left(), area.top(), 0);
        g.pose().scale(area.scale(), area.scale(), 1);
    }

    @Override public void close() {
        g.pose().popPose();
        RenderSystem.disableBlend();
    }

    public static ResourceLocation texture(String name) { return id("textures/gui/themes/" + name + ".png"); }

    public void image(ResourceLocation path, int x, int y, int w, int h) {
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.blit(path, x, y, w, h, 0, 0, 1, 1, 1, 1);
    }

    public void background(Scene scene) {
        // Extend beyond the letterbox without stretching the image under the weapon or controls.
        int padX = (int)Math.ceil(area.left() / area.scale());
        int padY = (int)Math.ceil(area.top() / area.scale());
        g.fill(-padX, -padY, 1600 + padX, 900 + padY, theme.base);
        image(scene.forTheme(theme), 0, 0, 1600, 900);
    }

    public void art(Art symbol, int x, int y, int size) { art(symbol, x, y, size, 1); }

    public void art(Art symbol, int x, int y, int size, float opacity) {
        if (symbol == null || opacity <= 0) return;
        int cell = symbol.ordinal();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        if (opacity < 1) g.setColor(1, 1, 1, opacity);
        try {
            g.blit(Scene.ATLAS.forTheme(theme), x - size / 2, y - size / 2, size, size,
                    cell % 8 * 192f, cell / 8 * 192f, 192, 192, 1536, 1536);
        } finally {
            if (opacity < 1) g.setColor(1, 1, 1, 1);
        }
    }

    /** Local feathered contrast, measured by centre and radii on the same grid as the text. */
    public void shade(int cx, int cy, int rx, int ry, float alpha) {
        feather(cx, cy, rx, ry, theme.base, alpha);
    }

    /** In-world lobby prompts use the same local contrast and client palette as the combat HUD. */
    public static void lobbyHint(GuiGraphics g, int y, String heading, String detail) {
        try (var ui = new CitadelUi(g, UiViewport.fit(g.guiWidth(), g.guiHeight()))) {
            int width = Math.min(960, Math.max(ui.labelWidth(heading, 22), ui.labelWidth(detail, 23)));
            int gap = detail.isEmpty() ? 0 : 17;
            ui.shade(800, y, width * 3 / 4 + 30, 43 + gap * 2, .58f);
            ui.center(heading, 800, y - gap, 22, 960, ui.theme.key);
            ui.center(detail, 800, y + gap, 23, 960, ui.theme.paper);
        }
    }

    public void feather(int cx, int cy, int rx, int ry, int rgb, float alpha) {
        g.setColor((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f, alpha);
        try {
            image(SHADE, cx - rx, cy - ry, rx * 2, ry * 2);
        } finally { g.setColor(1, 1, 1, 1); }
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
        int dash = dashed ? 7 : length;
        for (int i = 0; i < length; i += 2 * dash)
            g.fill(i, -thickness / 2, Math.min(i + dash, length), (thickness + 1) / 2, color);
        g.pose().popPose();
    }

    public void focus(int x, int y) { art(Art.RIGHT, x, y, 27); }

    public int titleWidth(String s, int px) {
        return (int)Math.ceil(font.width(Component.literal(s).setStyle(TITLE)) * px / 40f);
    }

    public int labelWidth(String s, int px) {
        return (int)Math.ceil(font.width(Component.literal(s).setStyle(BODY)) * px / 40f);
    }

    public void label(String s, int x, int y, int px, int max, int color) {
        text(s, x, y, px, max, color, BODY, 0);
    }
    public void right(String s, int x, int y, int px, int max, int color) {
        text(s, x, y, px, max, color, BODY, 1);
    }
    public void center(String s, int x, int y, int px, int max, int color) {
        text(s, x, y, px, max, color, BODY, .5f);
    }
    public void title(String s, int x, int y, int px, int max, int color) {
        text(s, x, y, px, max, color, TITLE, 0);
    }
    public void rightTitle(String s, int x, int y, int px, int max, int color) {
        text(s, x, y, px, max, color, TITLE, 1);
    }
    public void heading(String s, int x, int y, int px, int max, int color) {
        text(s, x, y, px, max, color, TITLE, .5f);
    }
    public void eyebrow(String s, int x, int y, int max) {
        label(s.toUpperCase(Locale.ROOT), x, y, 18, max, theme.key);
    }

    private void text(String s, int x, int y, int px, int max, int color, Style style, float anchor) {
        if (s.isEmpty() || max <= 0) return;
        var line = Component.literal(s).setStyle(style).getVisualOrderText();
        int w = font.width(line);
        float scale = Math.min(px / 40f, max / (float)Math.max(1, w));
        draw(line, x - anchor * w * scale, y, scale, color);
    }

    private void draw(FormattedCharSequence line, float x, float y, float scale, int color) {
        // Only filter our downscaled TTF glyphs. Vanilla and other mods keep their chosen setting.
        boolean previous = NeoForgeRenderTypes.enableTextTextureLinearFiltering;
        g.pose().pushPose();
        try {
            NeoForgeRenderTypes.enableTextTextureLinearFiltering = true;
            g.pose().translate(x, y + 6 * scale, 0); // FreeType baseline in MC is y + 7, our em is 40.
            g.pose().scale(scale, scale, 1);
            g.drawString(font, line, 0, 0, color, false);
        } finally {
            NeoForgeRenderTypes.enableTextTextureLinearFiltering = previous;
            g.pose().popPose();
        }
    }

    public List<FormattedCharSequence> wrap(String s, int pixels, int width) {
        return font.split(Component.literal(s).setStyle(BODY), width * 40 / pixels);
    }

    public void lines(List<FormattedCharSequence> lines, int x, int y, int px, int gap, boolean centered, int color) {
        for (var line : lines) {
            draw(line, centered ? x - font.width(line) * px / 80f : x, y, px / 40f, color);
            y += gap;
        }
    }

    public static String clock(int seconds) {
        int m = seconds / 60, s = seconds % 60;
        return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
    }

    public void key(String s, int x, int y, int width) {
        center(s, x + width / 2, y, 19, width, theme.key);
    }

    public void wallet(int coins) {
        String balance = String.valueOf(coins);
        int start = 1518 - Math.min(179, titleWidth(balance, 34));
        right("Общий кошелёк", start - 53, 105, 18, 220, theme.label);
        art(Art.COIN, start - 27, 105, 32);
        rightTitle(balance, 1518, 104, 34, 179, theme.paper);
    }

    public void header(Art art, String world, String title) {
        art(art, 117, 91, 73);
        eyebrow(world, 183, 54, 700);
        title(title, 180, 103, 58, 875, theme.paper);
    }

    public void banner(String context, String title) {
        center(context.toUpperCase(Locale.ROOT), 800, 44, 18, 770, theme.key);
        heading(title, 800, 91, 56, 642, theme.paper);
    }

    public void footer(String tab, String esc, String note) {
        key("Tab", 76, 856, 47);
        label(tab, 133, 856, 19, 269, theme.label);
        key("Esc", 418, 856, 49);
        label(esc, 477, 856, 19, 274, theme.label);
        right(note, 1517, 856, 18, 728, theme.label);
    }
}
