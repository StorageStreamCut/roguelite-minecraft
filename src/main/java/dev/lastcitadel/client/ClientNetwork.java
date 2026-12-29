package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.core.net.Payloads;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import static dev.lastcitadel.api.Contract.*;

@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class ClientNetwork {
    private ClientNetwork() {}

    @SubscribeEvent
    public static void login(ClientPlayerNetworkEvent.LoggingIn event) {
        Intent hello = Intent.sync();
        ClientBridge.install(view -> {
            if (view.requestId().equals(hello.requestId())) {
                LastCitadel.LOG.info("Last Citadel snapshot ACK protocol={} result={} partySize={}",
                        PROTOCOL, view.result(), view.party().players().size());
            }
        }, ClientNetwork::send);
        send(hello);
    }
    private static void send(Intent intent) {
        PacketDistributor.sendToServer(new Payloads.Command(intent));
    }
    @SubscribeEvent
    public static void logout(ClientPlayerNetworkEvent.LoggingOut event) { ClientBridge.clear(); }
}
