package dev.lastcitadel.client;

import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Only the last rendered view fades. The server and vanilla already own the new input state. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class MenuMotion {
    private static CitadelScreen retiring;
    private static long retiredAt;
    private static float lastOpacity;
    private static final int OPEN_MS = 220, CLOSE_MS = 156;
    private long opened = -1;

    static float ease(long elapsed, int duration) {
        float t = Math.clamp((float)elapsed / duration, 0f, 1f);
        return t * t * (3 - 2 * t);
    }

    float enter() {
        long now = Util.getMillis();
        if (opened < 0) opened = now;
        return ease(now - opened, OPEN_MS);
    }

    void retire(CitadelScreen old) {
        if (opened < 0 || Minecraft.getInstance().player == null) return;
        retiring = old;
        lastOpacity = enter();
        retiredAt = Util.getMillis();
    }

    static void clear() {
        retiring = null;
        MenuFade.release();
    }

    @SubscribeEvent public static void hand(RenderHandEvent event) {
        if (Minecraft.getInstance().screen instanceof CitadelScreen screen
                && screen.panel() != dev.lastcitadel.api.Contract.Panel.TRAVEL) event.setCanceled(true);
    }

    @SubscribeEvent public static void afterWorld(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (retiring == null) return;
        if (mc.player == null || mc.getOverlay() != null || mc.options.hideGui ||
                (mc.screen != null && !(mc.screen instanceof CitadelScreen))) {
            clear();
            return;
        }
        outgoing(event.getGuiGraphics());
    }

    private static void outgoing(GuiGraphics g) {
        long elapsed = Util.getMillis() - retiredAt;
        var current = Minecraft.getInstance().screen;
        // Incoming screens already crossfade over the previous image. Fading the old
        // menu at the same time flashes the world through both layers halfway through.
        boolean switching = current instanceof CitadelScreen;
        float alpha = switching ? lastOpacity : lastOpacity * (1 - ease(elapsed, CLOSE_MS));
        if (alpha <= .025f || retiring == current || (switching && elapsed >= OPEN_MS) ||
                retiring.width != g.guiWidth() || retiring.height != g.guiHeight()) {
            clear();
        } else {
            retiring.paint(g, -1, -1, 0, alpha);
        }
    }
}
