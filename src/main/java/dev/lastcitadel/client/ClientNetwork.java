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
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class ClientNetwork {
    private static final KeyMapping MENU = new KeyMapping("Цитадель · вход и группа", GLFW.GLFW_KEY_G, "Last Citadel");
    static final KeyMapping THEME = new KeyMapping("key.lastcitadel.theme", GLFW.GLFW_KEY_F8, "Last Citadel");
    private static boolean menuDown, themeDown;
    private static final RewardReceipt REWARDS = new RewardReceipt();
    private ClientNetwork() {}

    @EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
    public static final class Bindings {
        @SubscribeEvent public static void register(RegisterKeyMappingsEvent e) {
            e.register(MENU);
            e.register(THEME);
        }
    }

    @SubscribeEvent public static void login(ClientPlayerNetworkEvent.LoggingIn event) {
        ClientBridge.clear();
        REWARDS.clear();
        menuDown = themeDown = false;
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
        if (mc.screen == null && !mc.isPaused()) REWARDS.tick();
        boolean press = false;
        while (MENU.consumeClick()) press = true;
        boolean repeat = menuDown && MENU.isDown();
        menuDown = MENU.isDown();
        if (press && !repeat && mc.isWindowActive() && !mc.isPaused()) openMenu(mc);
        boolean toggle = false;
        while (THEME.consumeClick()) toggle = true;
        if (toggle && !themeDown && mc.screen == null && mc.isWindowActive() && !mc.isPaused()
                && ClientBridge.current().filter(v -> !NONE.equals(v.party().partyId())).isPresent())
            ThemeSettings.toggle();
        themeDown = THEME.isDown();
    }

    static void openMenu(Minecraft mc) {
        if (mc.player == null || mc.screen != null) return;
        var view = ClientBridge.current().orElse(null);
        if (view == null) return;
        if (view.party().partyId().equals(NONE)) mc.setScreen(new PartyScreen(view));
        else if (view.run().phase().lobby()) ClientBridge.send(Verb.OPEN, NONE, EMPTY, Panel.PARTY.ordinal());
        else if (view.run().phase() == Phase.ROUTE_SELECTION) ClientBridge.send(Verb.OPEN, NONE, EMPTY, Panel.ROUTE.ordinal());
        else if ((view.run().phase() == Phase.NODE_CLEARED || view.run().phase() == Phase.ACTIVE_NODE)
                && !view.message().isBlank()) ClientBridge.send(Verb.OPEN, NONE, EMPTY, Panel.REWARD.ordinal());
    }

    public static String menuKey() { return MENU.getTranslatedKeyMessage().getString(); }

    /** Short, non-modal feedback. Don't block the next interaction with the portal. */
    public static void rewardNotice(CitadelUi ui) {
        if (!REWARDS.visible()) return;
        var item = REWARDS.granted();
        ui.shade(800, 675, 406, 85, .74f);
        if (item != null) MenuArt.option(ui, item, 571, 674, 63);
        else ui.art(CitadelUi.Art.GLASS, 571, 674, 60);
        ui.eyebrow(item != null ? "Награда получена" : "Время вышло", 625, 655, 427);
        ui.title(item != null ? item.name() : "Личная награда не выбрана", 624, 690, 32, 427, ui.theme.paper);
    }

    private static void hint(String text) {
        var player = Minecraft.getInstance().player;
        if (player != null) player.displayClientMessage(Component.literal(text).withColor(ThemeSettings.current().key & 0xffffff), true);
    }

    static void receive(View view) {
        var mc = Minecraft.getInstance();
        if (mc.player == null) return;
        REWARDS.receive(view);
        var current = mc.screen instanceof CitadelScreen screen ? screen : null;
        if (view.panel() == Panel.NONE) {
            if (current instanceof OutcomeScreen travel && travel.awaitTerrain(view)) return;
            if (current != null && current.panel() == Panel.NONE && view.result() != Result.OK) current.update(view);
            else {
                if (current != null) mc.setScreen(null);
                if (view.result() == Result.WRONG_PHASE && view.run().objective().id().equals(id("approach_chest")))
                    hint("Сундук закрыт. Зачистите область.");
                else if (view.result() == Result.WRONG_PHASE && view.run().objective().id().equals(id("approach_market")))
                    hint("Лавка закрыта. Зачистите область.");
                else if (view.result() != Result.OK) hint(Words.result(view.result()));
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
            case REWARD -> new RewardScreen(view, REWARDS);
            case RESULT, TRAVEL -> new OutcomeScreen(view);
            default -> new ChoicesScreen(view);
        });
    }

    static void send(Intent intent) {
        if (intent.verb() == Verb.REWARD) ClientBridge.current().ifPresent(v -> REWARDS.sent(v, intent));
        PacketDistributor.sendToServer(new Payloads.Command(intent));
    }
    @SubscribeEvent public static void logout(ClientPlayerNetworkEvent.LoggingOut event) {
        REWARDS.clear();
        ClientBridge.clear();
    }
}
