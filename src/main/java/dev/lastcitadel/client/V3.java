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

/** Original A-R01 artwork. Coordinates are in the design grid, text positions refer to line centres. */
public final class V3 implements AutoCloseable {
    public static final int IVORY = 0xfff6efdb, GOLD = 0xffdfbe82, PALE = 0xffffeabe,
            MUTED = 0xffc7c8c3, GREEN = 0xffb5dfbf, RED = 0xffffa698, INK = 0xff060b0e,
            DIM = 0xff9f9e96, LINE = 0x7db0986a;
    private static final Style BODY = Style.EMPTY.withFont(id("body")), TITLE = Style.EMPTY.withFont(id("title"));
    public static final ResourceLocation SKY = texture("sky"), KEEP = texture("citadel"),
            SHOP = texture("merchant"), VEIL = texture("veil");
    private static final ResourceLocation ATLAS = texture("atlas"), RULE = texture("rule"), WASH = texture("wash");

    // Same order as docs/mockups/A-R01/v3/paint.js and tools/ui/export.cjs.
    public enum Art {
        CLEAR, SIEGE, RITUAL, RIFT, BRONZE, SILVER, GOLDEN, MERCHANT,
        REST, EVENT, MINI, KING, RAM, BASTION, BATTLE, BANNER,
        WARRIOR, RANGER, MAGE, PRIEST, SWORD_SHIELD, BATTLE_AXE, COIN, HARD,
        STRENGTH, BLEED, BRASS, COMPASS, PATINA, THORNS, ARBALEST, SWIFT_BOW,
        JUDGE, GLASS, ARROWS, DASH, HUNT, METEOR, ICE, CHARGE,
        SMITE, SANCTIFY, GRACE, GUARD, REBOUND, ORDER, CHILL, WOUND,
        BREATH, MIGHT, STRIDE, VITAL, ROSE, GLOW, CROWN, GROUP,
        CREST, TICK, SAND, WARNING, LOCK
    }

    public final GuiGraphics g;
    private final Font font;
    private final UiViewport area;

    public V3(GuiGraphics graphics, UiViewport area) {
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

    private static ResourceLocation texture(String name) { return id("textures/gui/v3/" + name + ".png"); }

    public void image(ResourceLocation path, int x, int y, int w, int h) {
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.blit(path, x, y, w, h, 0, 0, 1, 1, 1, 1);
    }

    public void background(ResourceLocation path) {
        int padX = (int)Math.ceil(area.left() / area.scale());
        int padY = (int)Math.ceil(area.top() / area.scale());
        image(path, -padX, -padY, 1600 + 2 * padX, 900 + 2 * padY);
    }

    public void art(Art symbol, int x, int y, int size) {
        if (symbol == null) return;
        int cell = symbol.ordinal();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.blit(ATLAS, x - size / 2, y - size / 2, size, size, cell % 8 * 256f, cell / 8 * 256f, 256, 256, 2048, 2048);
    }

    public void medal(Art picture, Art rim, int x, int y, int size) {
        art(picture, x, y, size);
        art(rim, x, y, Math.round(size * (rim == Art.COMPASS ? 1.37f : rim == Art.BRASS ? 1.32f : 1.26f)));
    }

    public void portrait(ResourceLocation hero, int x, int y, int width, int height) {
        if (crest(hero) != null)
            image(id("textures/gui/classes/" + hero.getPath() + ".png"), x, y, width, height);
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

    public void rule(int x, int y, int width) { image(RULE, x, y, width, 2); }
    public void wash(int x, int y, int w, int h) { image(WASH, x, y, w, h); }

    public void line(int x, int y, int x2, int y2, int thickness, int color) {
        line(x, y, x2, y2, thickness, color, false);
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

    public void diamond(int x, int y, int r, int color) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().mulPose(new Quaternionf().rotateZ((float)Math.PI / 4));
        int a = Math.max(1, Math.round(r * .707f));
        g.fill(-a, -a, a, a, color);
        g.pose().popPose();
    }

    public void focus(int x, int y, int r) {
        diamond(x, y, r, GOLD);
        diamond(x, y, r - 2, INK);
        diamond(x, y, r - 5, PALE);
    }

    public void border(int x, int y, int w, int h, int color) {
        g.fill(x, y, x + w, y + 2, color);
        g.fill(x, y + h - 2, x + w, y + h, color);
        g.fill(x, y + 2, x + 2, y + h - 2, color);
        g.fill(x + w - 2, y + 2, x + w, y + h - 2, color);
    }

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
    public void heading(String s, int x, int y, int px, int max, int color) {
        text(s, x, y, px, max, color, TITLE, .5f);
    }
    public void eyebrow(String s, int x, int y, int max) {
        label(s.toUpperCase(Locale.ROOT), x, y, 18, max, GOLD);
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
        g.fill(x, y - 16, x + width, y + 16, 0x9905090b);
        border(x, y - 16, width, 32, LINE);
        center(s, x + width / 2, y, 17, width - 10, PALE);
    }

    public void wallet(int coins) {
        right("Общий кошелёк", 1420, 89, 19, 250, PALE);
        art(Art.COIN, 1455, 89, 40);
        title(String.valueOf(coins), 1481, 89, 36, 90, PALE);
    }

    public void header(Art art, String world, String title) {
        if (art == Art.ROSE) art(art, 120, 88, 85);
        else medal(art, Art.COMPASS, 120, 88, 75);
        eyebrow(world, 193, 54, 700);
        title(title, 190, 100, 58, 900, IVORY);
    }

    public void banner(String context, String title) {
        rule(300, 85, 250);
        rule(1050, 85, 250);
        center(context.toUpperCase(Locale.ROOT), 800, 40, 18, 780, GOLD);
        heading(title, 800, 85, 54, 580, IVORY);
    }

    public void footer(String tab, String esc, String note) {
        g.fill(-1, 822, 1601, 901, 0x8c030506);
        rule(0, 822, 1600);
        key("Tab", 80, 861, 47);
        label(tab, 139, 861, 19, 265, IVORY);
        key("Esc", 418, 861, 49);
        label(esc, 480, 861, 19, 275, IVORY);
        right(note, 1517, 861, 18, 730, PALE);
    }
}
