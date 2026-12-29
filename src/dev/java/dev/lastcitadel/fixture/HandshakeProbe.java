package dev.lastcitadel.fixture;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.api.Contract;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

@EventBusSubscriber(modid = Contract.MOD_ID, value = Dist.CLIENT)
public final class HandshakeProbe {
    private static int ticks;
    private static boolean done;
    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (done || !"handshake".equals(System.getProperty("lastcitadel.probe"))) return;
        var client = Minecraft.getInstance();
        if (client.player == null || ticks++ < 25) return;
        ClientBridge.current().ifPresent(view -> {
            boolean mine = view.party().players().stream().anyMatch(m -> m.id().equals(client.player.getUUID()));
            if (mine && view.result() == Contract.Result.OK && !view.requestId().equals(Contract.NONE)) {
                done = true;
                LastCitadel.LOG.info("LC_TEST PASS client received own server snapshot");
                client.stop();
            }
        });
    }
}
