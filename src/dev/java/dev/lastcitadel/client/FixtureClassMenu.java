package dev.lastcitadel.client;

import dev.lastcitadel.api.ClientBridge;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import static dev.lastcitadel.api.Contract.*;

/** Lets a development server with FixtureGameplay use the ordinary choice list without B's class screen. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class FixtureClassMenu {
    private FixtureClassMenu() {}
    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (mc.player == null || mc.screen != null) return;
        ClientBridge.current().filter(v -> v.panel() == Panel.CLASS && v.options().size() == 1
                && "DEV".equals(v.options().getFirst().description())).ifPresent(v -> mc.setScreen(new ChoicesScreen(v)));
    }
}
