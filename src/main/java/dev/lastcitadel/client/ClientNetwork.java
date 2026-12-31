package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.core.net.Payloads;
import dev.lastcitadel.client.classselect.ClassScreen;
import dev.lastcitadel.gameplay.Hero;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class ClientNetwork {
    private static final KeyMapping MENU = new KeyMapping("Цитадель · вход и группа", GLFW.GLFW_KEY_G, "Last Citadel");
    private ClientNetwork() {}

    @EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
    public static final class Bindings {
        @SubscribeEvent public static void register(RegisterKeyMappingsEvent e) { e.register(MENU); }
    }

    @SubscribeEvent public static void login(ClientPlayerNetworkEvent.LoggingIn event) {
        ClientBridge.clear();
        Intent hello = Intent.sync();
        ClientBridge.install(view -> {
            if (view.requestId().equals(hello.requestId())) {
                LastCitadel.LOG.info("Last Citadel snapshot ACK protocol={} result={} partySize={}",
                        PROTOCOL, view.result(), view.party().players().size());
                if (view.party().partyId().equals(NONE))
                    hint("Последняя цитадель  ·  " + MENU.getTranslatedKeyMessage().getString());
            }
            receive(view);
        }, ClientNetwork::send);
        send(hello);
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        boolean press = false;
        while (MENU.consumeClick()) press = true;
        if (press && mc.isWindowActive()) openMenu(mc);
    }

    static void openMenu(Minecraft mc) {
        if (mc.player == null || mc.screen != null) return;
        var view = ClientBridge.current().orElse(null);
        if (view == null) return;
        if (view.party().partyId().equals(NONE)) mc.setScreen(new PartyScreen(view));
        else if (view.run().phase().lobby()) ClientBridge.send(Verb.OPEN, NONE, EMPTY, Panel.PARTY.ordinal());
        else if (view.run().phase() == Phase.ROUTE_SELECTION) ClientBridge.send(Verb.OPEN, NONE, EMPTY, Panel.ROUTE.ordinal());
        else if (view.run().phase() == Phase.NODE_CLEARED || view.run().phase() == Phase.ACTIVE_NODE)
            ClientBridge.send(Verb.OPEN, NONE, EMPTY, Panel.REWARD.ordinal());
        else send(Intent.sync());
    }

    static String menuKey() { return MENU.getTranslatedKeyMessage().getString(); }

    private static void hint(String text) {
        var player = Minecraft.getInstance().player;
        if (player != null) player.displayClientMessage(Component.literal(text).withColor(0xF6D595), true);
    }

    // The vanilla action bar lasts 60 ticks, often well into the next fight.
    @SubscribeEvent public static void menuHint(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (mc.player == null || mc.screen != null || mc.options.hideGui) return;
        var view = ClientBridge.current().orElse(null);
        if (view == null || view.panel() != Panel.NONE) return;
        var phase = view.run().phase();
        String text;
        if (phase == Phase.ROUTE_SELECTION) {
            var use = mc.options.keyUse.getTranslatedKeyMessage().getString();
            String controls = mc.player.isSpectator() ? MENU.getTranslatedKeyMessage().getString() : use + " по порталу";
            text = "Выбор маршрута  ·  " + controls;
        } else if ((phase == Phase.NODE_CLEARED || phase == Phase.ACTIVE_NODE) && !view.message().isBlank()) {
            text = MENU.getTranslatedKeyMessage().getString() + "  ·  " + view.message();
        } else if (phase == Phase.NODE_CLEARED) text = "Отряд выбирает награды";
        else return;
        var g = event.getGuiGraphics();
        text = CitadelStyle.fit(mc.font, text, g.guiWidth() - 28);
        int x = g.guiWidth() / 2, y = g.guiHeight() - 85, half = mc.font.width(text) / 2 + 8;
        g.fill(x - half, y - 4, x + half, y + 12, 0xdf110f21);
        g.drawCenteredString(mc.font, text, x, y, CitadelStyle.GOLD);
    }

    static void receive(View view) {
        var mc = Minecraft.getInstance();
        if (mc.player == null) return;
        var current = mc.screen instanceof CitadelScreen screen ? screen : null;
        if (view.panel() == Panel.NONE) {
            if (current instanceof OutcomeScreen travel && travel.awaitTerrain(view)) return;
            if (current != null && current.panel() == Panel.NONE && view.result() != Result.OK) current.update(view);
            else {
                if (current != null) mc.setScreen(null);
                if (view.result() != Result.OK) hint(Words.result(view.result()));
                else if (view.party().contacts().stream().anyMatch(Contact::invitedMe))
                    hint("Вас пригласили в группу  ·  " + MENU.getTranslatedKeyMessage().getString());
            }
            return;
        }
        if (current != null && current.panel() == view.panel()) {
            current.update(view);
            return;
        }
        mc.setScreen(switch (view.panel()) {
            case CLASS -> view.options().stream().anyMatch(o -> Hero.find(o.id()) != null)
                    ? new ClassScreen(view) : new ChoicesScreen(view);
            case PARTY, PORTAL, DIRECTORY -> new PartyScreen(view);
            case TRAINING, TAVERN -> new StationScreen(view);
            case ROUTE -> new RouteScreen(view);
            case REWARD -> new RewardScreen(view);
            case RESULT, TRAVEL -> new OutcomeScreen(view);
            default -> new ChoicesScreen(view);
        });
    }

    static void send(Intent intent) {
        PacketDistributor.sendToServer(new Payloads.Command(intent));
    }
    @SubscribeEvent public static void logout(ClientPlayerNetworkEvent.LoggingOut event) { ClientBridge.clear(); }
}
