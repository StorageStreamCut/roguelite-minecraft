package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.core.net.Payloads;
import dev.lastcitadel.client.classselect.ClassScreen;
import dev.lastcitadel.gameplay.Hero;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class ClientNetwork {
    static final KeyMapping MENU = new KeyMapping("key.lastcitadel.menu", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_TAB, "Last Citadel");
    private static final MenuPress PRESS = new MenuPress();
    static final KeyMapping THEME = new KeyMapping("key.lastcitadel.theme", GLFW.GLFW_KEY_F8, "Last Citadel");
    private static boolean themeDown;
    private static String combatHint = "";
    private static int hintTicks;
    private static int hintColor;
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
        MenuMotion.clear();
        REWARDS.clear();
        PRESS.reset();
        themeDown = false;
        hintTicks = 0;
        Intent hello = Intent.sync();
        ClientBridge.install(view -> {
            if (view.requestId().equals(hello.requestId())) {
                LastCitadel.LOG.info("Last Citadel snapshot ACK protocol={} result={} partySize={}",
                        PROTOCOL, view.result(), view.party().players().size());
                if (view.party().partyId().equals(NONE))
                    hint(menuKey() + " · Последняя цитадель" + (sharedListKey(Minecraft.getInstance())
                            ? "   /   Удерживайте для списка игроков" : ""));
            }
            receive(view);
        }, ClientNetwork::send);
        send(hello);
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (mc.screen == null && !mc.isPaused()) {
            REWARDS.tick();
            if (hintTicks > 0) hintTicks--;
        }
        boolean press = false;
        while (MENU.consumeClick()) press = true;
        if (PRESS.update(press, MENU.isDown(), sharedListKey(mc), canOpen(mc), Util.getMillis()))
            openMenu(mc);
        boolean toggle = false;
        while (THEME.consumeClick()) toggle = true;
        if (toggle && !themeDown && mc.screen == null && mc.isWindowActive() && !mc.isPaused()
                && ClientBridge.current().filter(v -> !NONE.equals(v.party().partyId())).isPresent())
            ThemeSettings.toggle();
        themeDown = THEME.isDown();
    }

    private static boolean sharedListKey(Minecraft mc) {
        var list = mc.options.keyPlayerList;
        return !MENU.isUnbound() && MENU.getKey().equals(list.getKey())
                && MENU.getKeyModifier() == list.getKeyModifier();
    }

    private static boolean canOpen(Minecraft mc) {
        if (mc.player == null || mc.screen != null || mc.getOverlay() != null || !mc.isWindowActive()
                || mc.isPaused() || MENU.isUnbound()) return false;
        View view = ClientBridge.current().orElse(null);
        return view != null && menuPanel(view) != null;
    }

    /** Never rewrite the user's vanilla binding. No interception outside an actionable Citadel snapshot. */
    @SubscribeEvent public static void playerList(RenderGuiLayerEvent.Pre event) {
        if (!VanillaGuiLayers.TAB_LIST.equals(event.getName())) return;
        var mc = Minecraft.getInstance();
        if (sharedListKey(mc) && MENU.isDown() && canOpen(mc) && PRESS.waiting(Util.getMillis()))
            event.setCanceled(true);
    }

    private static Panel menuPanel(View view) {
        if (view.party().partyId().equals(NONE)) return Panel.NONE;
        var phase = view.run().phase();
        if (phase.lobby()) return Panel.PARTY;
        if (phase == Phase.ROUTE_SELECTION) return Panel.ROUTE;
        if ((phase == Phase.NODE_CLEARED || phase == Phase.ACTIVE_NODE) && !view.message().isBlank())
            return Panel.REWARD;
        return null;
    }

    static void openMenu(Minecraft mc) {
        if (mc.player == null || mc.screen != null) return;
        var view = ClientBridge.current().orElse(null);
        if (view == null) return;
        var panel = menuPanel(view);
        if (panel == Panel.NONE) mc.setScreen(new PartyScreen(view));
        else if (panel != null) ClientBridge.send(Verb.OPEN, NONE, EMPTY, panel.ordinal());
    }

    public static String menuKey() { return MENU.getTranslatedKeyMessage().getString(); }

    /** Feedback shares one position, including late denials after a successful reward. */
    public static void rewardNotice(CitadelUi ui) {
        int cx = ui.width / 2, cy = ui.height - 70;
        if (hintTicks > 0) {
            ui.center(combatHint, cx, cy, 296, hintColor);
        } else if (REWARDS.visible()) {
            var item = REWARDS.granted();
            String text = item != null ? "Получено · " + item.name() : "Время выбора истекло";
            if (item != null) MenuArt.option(ui, item, cx - Math.min(115, ui.measure(text) / 2) - 13, cy, 18);
            ui.center(text, cx, cy, 230, ui.theme.paper);
        }
    }

    static void tradeNotice(String text, boolean success) {
        combatHint = text;
        hintColor = success ? UiTheme.SUCCESS : UiTheme.DANGER;
        hintTicks = 55;
    }

    private static void hint(String text) {
        var player = Minecraft.getInstance().player;
        if (ClientBridge.current().filter(v -> !NONE.equals(v.run().runId())).isPresent()) {
            tradeNotice(text, false);
        } else if (player != null) {
            player.displayClientMessage(Component.literal(text).withColor(ThemeSettings.current().key & 0xffffff), true);
        }
    }

    static void receive(View view) {
        var mc = Minecraft.getInstance();
        if (mc.player == null) return;
        REWARDS.receive(view);
        if (view.run().phase().lobby()) hintTicks = 0;
        var current = mc.screen instanceof CitadelScreen screen ? screen : null;
        // Acknowledge older v1 snapshots without opening a station modal.
        if (view.panel() == Panel.TAVERN || view.panel() == Panel.TRAINING || view.panel() == Panel.PORTAL) {
            if (current != null) mc.setScreen(null);
            if (view.result() == Result.OK) send(view.intent(Verb.CLOSE, NONE, EMPTY, 0));
            else hint(Words.result(view.result()));
            return;
        }
        if (current instanceof OutcomeScreen travel && travel.awaitTerrain(view)) return;
        // The server publishes a personal shelf on approach. Only the reticle can open a card.
        if (view.panel() == Panel.SHOP) {
            if (current instanceof MerchantScreen card) card.update(view);
            else {
                if (current != null) mc.setScreen(null);
                if (view.result() != Result.OK) hint(Words.result(view.result()));
            }
            return;
        }
        if (view.panel() == Panel.NONE) {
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
            case PARTY, DIRECTORY -> new PartyScreen(view);
            case ARMORY, RELICS -> new GalleryScreen(view);
            case TAILOR -> new TailorScreen(view);
            case CHALLENGES -> new ChallengeScreen(view);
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
        PRESS.reset();
        REWARDS.clear();
        ClientBridge.clear();
        MenuMotion.clear();
    }
}
