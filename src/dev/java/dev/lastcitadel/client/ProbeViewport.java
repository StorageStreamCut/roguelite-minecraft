package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Windows can shrink the client area to fit a title bar. Opt in only for local screenshot runs. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class ProbeViewport {
    private static final String SIZE = System.getProperty("lastcitadel.probeViewport", "");
    private static int ticks;

    @SubscribeEvent public static void onTick(ClientTickEvent.Post event) {
        if (ticks >= 10 || SIZE.isEmpty() || System.getProperty("lastcitadel.probe", "").isBlank()) return;
        var mc = Minecraft.getInstance();
        if (mc.player == null || mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)) return;
        var window = mc.getWindow();
        if (++ticks == 1 && !window.isFullscreen() && !SIZE.equals(window.getWidth() + "x" + window.getHeight())) {
            String[] parts = SIZE.split("x");
            GLFW.glfwSetWindowAttrib(window.getWindow(), GLFW.GLFW_DECORATED, GLFW.GLFW_FALSE);
            GLFW.glfwSetWindowSize(window.getWindow(), Integer.parseInt(parts[0]), Integer.parseInt(parts[1]));
        }
        if (ticks == 10) LastCitadel.LOG.info("LC_TEST viewport {}x{} GUI {}x{} requested={}",
                window.getWidth(), window.getHeight(), window.getGuiScaledWidth(), window.getGuiScaledHeight(), SIZE);
    }
}
