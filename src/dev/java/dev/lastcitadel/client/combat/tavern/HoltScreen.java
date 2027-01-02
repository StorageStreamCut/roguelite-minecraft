package dev.lastcitadel.client.combat.tavern;

import com.mojang.blaze3d.platform.InputConstants;
import dev.lastcitadel.gameplay.tavern.Meal;
import dev.lastcitadel.gameplay.tavern.Patron;
import dev.lastcitadel.gameplay.tavern.Role;
import dev.lastcitadel.gameplay.tavern.TrialCounter;
import java.util.EnumMap;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.MenuAccess;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import org.joml.Vector4f;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Opt-in preview only. The container owns the order. The screen only projects, paints and sends. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class HoltScreen extends Screen implements MenuAccess<TrialCounter> {
    private static final List<Meal> OFFERS = Meal.offers(Role.HOLT.npcId());
    private static final String BONUS = "Бонус на следующий забег";
    private static final int CREAM = 0xfff1de, GOLD = 0xffc06c, LINEN = 0xe9d5b7;
    private static final int FADE_IN = 190, FADE_OUT = 150;
    private static Fade fade;

    private final TrialCounter menu;
    private final Patron holt;
    private final EnumMap<Meal, Button> rows = new EnumMap<>(Meal.class);
    private final long opened = Util.getMillis();
    private Layout layout;
    private boolean lostAnchor;
    private Meal highlight;
    private float opacity;

    @SubscribeEvent public static void register(RegisterMenuScreensEvent event) {
        if (TrialCounter.type() != null) event.register(TrialCounter.type(), HoltScreen::new);
    }

    private HoltScreen(TrialCounter menu, Inventory inv, Component ignoredGreeting) {
        super(Component.literal(BONUS));
        this.menu = menu;
        var player = inv.player;
        holt = player.level().getEntitiesOfClass(Patron.class, player.getBoundingBox().inflate(5),
                p -> p.role() == Role.HOLT && Role.HOLT.uuid.equals(p.getUUID())).stream().findFirst().orElse(null);
    }

    private static String label(Meal item) {
        return switch (item) {
            case STEW -> "Похлёбка";
            case BREW -> "Взвар";
            case PIE -> "Пирог";
        };
    }

    @Override public TrialCounter getMenu() { return menu; }
    @Override public boolean isPauseScreen() { return false; }
    @Override public void onClose() {
        if (minecraft.player != null && minecraft.player.containerMenu == menu) minecraft.player.closeContainer();
    }

    @Override protected void init() {
        fade = null;
        layout = null;
        lostAnchor = false;
        rows.clear();
        // Native input, keyboard navigation and narration, without the vanilla widget renderer.
        for (Meal item : OFFERS) {
            var row = Button.builder(Component.literal(label(item)), b -> send(item)).bounds(0, 0, 0, 0).build();
            rows.put(item, addWidget(row));
        }
    }

    @Override public void tick() {
        if (lostAnchor || holt == null || holt.isRemoved() || holt.level() != minecraft.level) onClose();
    }

    private void send(Meal item) {
        if (layout == null || minecraft.player == null || minecraft.player.containerMenu != menu) return;
        if (item == menu.choice() || item != null && menu.replaced()) return;
        minecraft.gameMode.handleInventoryButtonClick(menu.containerId, menu.button(item));
    }

    @Override public boolean mouseClicked(double x, double y, int button) {
        if (layout == null) return true;
        for (var entry : rows.entrySet()) {
            var row = entry.getValue();
            if (!row.getRectangle().containsPoint((int)x, (int)y)) continue;
            if (button == InputConstants.MOUSE_BUTTON_RIGHT && menu.choice() == entry.getKey()) send(null);
            else super.mouseClicked(x, y, button);
            return true;
        }
        if (button == InputConstants.MOUSE_BUTTON_LEFT) onClose();
        return true;
    }

    @Override public boolean keyPressed(int key, int scan, int mods) {
        if (key == InputConstants.KEY_DELETE && menu.choice() != null) {
            send(null);
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @SubscribeEvent public static void crosshair(RenderGuiLayerEvent.Pre event) {
        if (VanillaGuiLayers.CROSSHAIR.equals(event.getName()) && Minecraft.getInstance().screen instanceof HoltScreen)
            event.setCanceled(true);
    }

    @SubscribeEvent public static void project(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_LEVEL
                || !(Minecraft.getInstance().screen instanceof HoltScreen screen) || screen.holt == null) return;
        screen.layout = screen.projectHolt(event);
        screen.lostAnchor = screen.layout == null;
        if (!screen.lostAnchor) screen.positionRows();
    }

    private Layout projectHolt(RenderLevelStageEvent event) {
        // Sample the very same fractional motion as PatronRenderer, even when the crosshair moves away.
        double time = holt.level().getGameTime() + (double)event.getPartialTick().getGameTimeDeltaPartialTick(true);
        var head = holt.motion().feet(Role.HOLT, time).add(0, 1.55, 0).subtract(event.getCamera().getPosition());
        var clip = new Vector4f((float)head.x, (float)head.y, (float)head.z, 1)
                .mul(event.getModelViewMatrix()).mul(event.getProjectionMatrix());
        if (clip.w <= 0 || Math.abs(clip.x) > clip.w) return null;
        float x = (1 + clip.x / clip.w) * width / 2;
        float y = (1 - clip.y / clip.w) * height / 2;
        float unit = Math.abs(event.getProjectionMatrix().m00()) * width / (2 * clip.w);

        // Align both scales to whole framebuffer pixels, including after a GUI scale change.
        float gui = (float)minecraft.getWindow().getGuiScale();
        float size = Math.round(gui * 1.4f) / gui;
        float note = Math.round(gui * .8f) / gui;
        int stride = Math.round(12 * size);
        int caption = Math.round(14 * note);
        int block = caption + stride * rows.size();
        int longest = 0;
        for (var row : rows.values()) longest = Math.max(longest, font.width(row.getMessage()));
        int rowWidth = (int)Math.ceil(size * longest);
        int span = Math.max(rowWidth, (int)Math.ceil(note * font.width(BONUS)));
        int gap = Math.round(.53f * unit) + 8;
        int top = Math.clamp(Math.round(y - block / 2f), 6, height - block - 6);
        // Keep the text edge closest to Holt fixed. A long caption must not push the names away.
        boolean left = x - gap - span >= 6;
        int edge = Math.round(x) + (left ? -gap : gap);
        if (!left && edge + span > width - 6) {
            // Extreme zoom: use free space above or below the face, never a corner fallback.
            edge = Math.clamp(Math.round(x - span / 2f), 6, width - span - 6);
            top = Math.round(y) + gap;
            if (top + block > height - 6) top = Math.round(y) - gap - block;
            if (top < 6 || top + block > height - 6) return null;
        }
        return new Layout(edge, left, top, caption, stride, rowWidth, size, note);
    }

    private void positionRows() {
        int i = 0;
        for (var entry : rows.entrySet()) {
            var row = entry.getValue();
            row.setRectangle(layout.rowWidth + 8, layout.stride, layout.start(layout.rowWidth) - 4, layout.rowY(i++));
            row.active = menu.choice() != entry.getKey() && !menu.replaced();
        }
    }

    @Override public void render(GuiGraphics g, int mx, int my, float partial) {
        if (layout == null) return;
        opacity = ease(Util.getMillis() - opened, FADE_IN);
        highlight = menu.choice();
        for (var entry : rows.entrySet()) {
            var row = entry.getValue();
            if (row.active && (minecraft.getLastInputType().isKeyboard() ? row.isFocused() : row.isMouseOver(mx, my))) {
                highlight = entry.getKey();
                break;
            }
        }
        layout.paint(g, font, highlight, opacity);
    }

    private static float ease(long elapsed, int duration) {
        float t = Math.clamp((float)elapsed / duration, 0, 1);
        return t * t * (3 - 2 * t);
    }

    @Override public void removed() {
        // Close the container immediately, including on server rejection. Only inert text fades.
        if (layout != null) fade = new Fade(layout, highlight, opacity, Util.getMillis());
    }

    private record Fade(Layout last, Meal lit, float opacity, long start) {}

    @SubscribeEvent public static void fadeOut(RenderGuiEvent.Post event) {
        if (fade == null) return;
        var mc = Minecraft.getInstance();
        long elapsed = Util.getMillis() - fade.start;
        if (mc.screen != null || mc.getOverlay() != null || mc.options.hideGui || elapsed >= FADE_OUT) {
            fade = null;
            return;
        }
        fade.last.paint(event.getGuiGraphics(), mc.font, fade.lit, fade.opacity * (1 - ease(elapsed, FADE_OUT)));
    }

    private record Layout(int edge, boolean left, int top, int caption, int stride,
                          int rowWidth, float size, float note) {
        int start(int length) { return left ? edge - length : edge; }
        int rowY(int index) { return top + caption + index * stride; }

        void paint(GuiGraphics g, Font font, Meal lit, float opacity) {
            int alpha = Math.round(opacity * 255);
            if (alpha < 4) return; // Font treats alpha 0..3 as opaque.
            int tint = alpha << 24;
            line(g, font, BONUS, top, note, tint | LINEN);
            int i = 0;
            for (Meal item : OFFERS) {
                int y = rowY(i++) + Math.round((stride - font.lineHeight * size) / 2);
                line(g, font, label(item), y, size, tint | (lit == item ? GOLD : CREAM));
            }
        }

        private void line(GuiGraphics g, Font font, String text, int y, float scale, int color) {
            g.pose().pushPose();
            g.pose().translate(start(Math.round(font.width(text) * scale)), y, 0);
            g.pose().scale(scale, scale, 1);
            g.drawString(font, text, 0, 0, color, false);
            g.pose().popPose();
        }
    }
}
