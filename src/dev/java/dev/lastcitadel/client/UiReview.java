package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.client.classselect.ClassScreen;
import java.util.Comparator;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.client.InputType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.world.entity.Mob;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** Small opt-in screenshot tour. No injected views, direct awards, or bypass of the native screen buttons. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class UiReview {
    private static final boolean EVENT_TOUR = "ui-event".equals(System.getProperty("lastcitadel.probe"));
    private static final boolean ENABLED = EVENT_TOUR || "ui-review".equals(System.getProperty("lastcitadel.probe"));
    private static UiReview review;
    private final Minecraft mc;
    private final ProbeControls input;
    private final Set<String> seen = new HashSet<>();
    private Screen frame;
    private int frames, tick, step, resume, shop, before, cost;
    private boolean triedAbility, bought, chose, closed;
    private boolean challengeSent, declineFocused;
    private int eventBalance = -1;
    private int stage, claimedStage, previewIndex, station, stationSince;
    private ChoiceKey folded;
    private static final String[] PREVIEWS = {"warrior", "ranger", "mage", "priest"};
    private static final Panel[] STATIONS = {Panel.ARMORY, Panel.TRAINING, Panel.TAVERN,
            Panel.CHALLENGES, Panel.TAILOR, Panel.RELICS};

    private UiReview(Minecraft mc) {
        this.mc = mc;
        input = new ProbeControls(mc);
    }

    @SubscribeEvent public static void rendered(RenderFrameEvent.Post event) {
        if (review == null) return;
        if (review.frame == review.mc.screen) review.frames++;
        else { review.frame = review.mc.screen; review.frames = 1; }
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!ENABLED) return;
        var mc = Minecraft.getInstance();
        if (mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)
                || mc.player == null || mc.level == null || mc.gameMode == null) return;
        if (review == null) review = new UiReview(mc);
        ClientBridge.current().ifPresent(review::advance);
    }

    private void advance(View view) {
        tick++;
        var r = view.run();
        if (tick % 120 == 0) LastCitadel.LOG.info("LC_UI tick={} step={} phase={} panel={} result={} screen={} stage={} shop={}",
                tick, step, r.phase(), view.panel(), view.result(), mc.screen, r.stage(), shop);
        if (tick > 4800) {
            shot("timeout");
            LastCitadel.LOG.error("LC_UI timeout step={} phase={} panel={}", step, r.phase(), view.panel());
            mc.stop();
            return;
        }
        if (tick < resume || mc.screen != frame || frames < 2) return;
        if (mc.screen instanceof OutcomeScreen && view.panel() == Panel.TRAVEL) {
            shot("travel-" + ThemeSettings.current().id);
            return;
        }
        if (view.panel() == Panel.RESULT) {
            if (!pair("result")) return;
            if (input.click("В свой мир")) { step = 11; delay(18); }
            return;
        }
        switch (step) {
            case 0 -> {
                // Wait for the offline server's vanilla chat warning to clear the theme switch.
                if (mc.screen != null || tick < 370 || !input.canOpenMenu()) return;
                input.menu();
            }
            case 1 -> {
                if (!(mc.screen instanceof PartyScreen) || !pair("title") || !input.click("Войти в цитадель")) return;
            }
            case 2 -> {
                if (view.panel() == Panel.DIRECTORY) {
                    if (pair("directory") && input.click("К группе")) delay(9);
                    return;
                }
                if (view.panel() != Panel.PARTY) return;
                if (!seen.contains("entry")) {
                    shot("entry");
                    if (input.click("Игроки")) delay(9);
                    return;
                }
                if (!input.click("Выбрать класс")) return;
            }
            case 3 -> {
                if (view.panel() != Panel.CLASS || !input.click("Воин")) return;
            }
            case 4 -> {
                // A pointer leaving the selected class across the other cards must not re-select them.
                var screen = (ClassScreen)mc.screen;
                screen.mouseMoved(screen.width * .86, screen.height * .4);
                if (previewIndex < PREVIEWS.length) {
                    if (!pair("class-" + PREVIEWS[previewIndex])) return;
                    previewIndex++;
                    key(GLFW.GLFW_KEY_RIGHT);
                    if (previewIndex == PREVIEWS.length) key(GLFW.GLFW_KEY_RIGHT);
                    delay(5);
                    return;
                }
                if (!input.click("Подтвердить")) return;
            }
            case 5 -> {
                if (view.panel() != Panel.PARTY) return;
                if (!view.party().players().getFirst().classId().equals(id("ranger")))
                    throw new IllegalStateException("Arrow did not select the ranger");
                if (!input.click("Я готов")) return;
            }
            case 6 -> {
                if (r.phase() != Phase.READY) return;
                if (!pair("party")) return;
                if (!input.click("В лобби")) return;
            }
            case 7 -> {
                if (station < STATIONS.length) { station(view); return; }
                // Choosing a challenge clears readiness. Reconfirm through the party screen.
                if (EVENT_TOUR && r.phase() != Phase.READY) {
                    if (mc.screen == null && view.panel() == Panel.NONE && input.canOpenMenu()) input.menu();
                    else if (view.panel() == Panel.PARTY) input.click("Я готов");
                    delay(9);
                    return;
                }
                if (view.panel() == Panel.PARTY) {
                    input.click("В лобби");
                    delay(9);
                    return;
                }
                if (!input.interact("Начать забег")) return;
            }
            case 8 -> {
                if (view.panel() != Panel.PORTAL) return;
                if (!pair("portal")) return;
                if (!input.click("Начать")) return;
            }
            case 9 -> {
                if (r.phase() != Phase.ACTIVE_NODE) return;
                input.stop();
                delay(22);
                step++;
                return;
            }
            case 10 -> { inRun(view); return; }
            case 11 -> {
                if (!view.party().partyId().equals(NONE)) return;
                step = 12;
                LastCitadel.LOG.info("LC_UI finished frames={} paid={} selected={}", seen, bought, chose);
                mc.stop();
                return;
            }
            default -> { return; }
        }
        step++;
        delay(9);
    }

    private void station(View view) {
        Panel next = STATIONS[station];
        if (stationSince == 0) stationSince = tick;
        if (view.panel() == next && mc.screen instanceof CitadelScreen) {
            input.stop();
            if (!pair(next.name().toLowerCase(java.util.Locale.ROOT))) return;
            if (EVENT_TOUR && next == Panel.CHALLENGES) {
                var goal = view.options().stream().filter(o -> o.id().equals(id("no_deaths"))).findFirst().orElseThrow();
                if (!challengeSent) {
                    if (!goal.enabled() || !input.click(goal.name())) throw new IllegalStateException("Select challenge");
                    challengeSent = true;
                    delay(10);
                    return;
                }
                if (goal.enabled() || view.run().phase() != Phase.LOBBY) return;
                if (!pair("challenge-on")) return;
                LastCitadel.LOG.info("LC_UI selected={} ready={}", goal.id(), view.party().players().getFirst().ready());
            }
            key(GLFW.GLFW_KEY_ESCAPE);
        } else if (tick - stationSince < 230) {
            if (input.interact(Words.title(next))) { input.stop(); delay(9); }
            return;
        } else {
            LastCitadel.LOG.warn("LC_UI station beyond reach {}", next);
            input.stop();
        }
        station++;
        stationSince = 0;
        delay(9);
    }

    private void inRun(View v) {
        var run = v.run();
        if (stage != run.stage()) { input.stop(); stage = run.stage(); delay(8); return; }
        if (v.panel() == Panel.ROUTE) {
            if (EVENT_TOUR && eventBalance >= 0) {
                if (run.wallet() != eventBalance || run.phase() != Phase.ROUTE_SELECTION || stage != 2)
                    throw new IllegalStateException("Unexpected state after declining the event");
                if (!pair("event-return")) return;
                LastCitadel.LOG.info("LC_UI event finished wallet={} phase={} stage={}", run.wallet(), run.phase(), stage);
                step = 12;
                mc.stop();
                return;
            }
            var next = run.route().stream().filter(RouteNode::available)
                    .min(Comparator.comparingInt(n -> priority(n.type()))).orElseThrow();
            if (EVENT_TOUR && next.type() != NodeType.EVENT) {
                LastCitadel.LOG.error("LC_UI ui-event needs EVENT at the first fork. Check the review data pack.");
                mc.stop();
                return;
            }
            var map = (RouteScreen)mc.screen;
            if (!seen.contains("route-" + stage)) {
                map.focus(next.id());
                shot("route-" + stage);
                delay(6);
                return;
            }
            if (!pair("path-" + stage)) return;
            key(GLFW.GLFW_KEY_ENTER);
            delay(10);
        } else if (v.panel() == Panel.REWARD) {
            if (!seen.contains("reward-" + stage)) {
                key(GLFW.GLFW_KEY_RIGHT);
                shot("reward-" + stage);
                delay(8);
                return;
            }
            var reward = (RewardScreen) mc.screen;
            if (reward.selected() == null) return;
            if (!closed) {
                if (!pair("pick-" + stage)) return;
                folded = ChoiceKey.of(reward.selected());
                closed = true;
                key(GLFW.GLFW_KEY_ESCAPE);
            } else {
                if (folded != null && !folded.equals(ChoiceKey.of(reward.selected())))
                    throw new IllegalStateException("Esc and G changed the preview");
                LastCitadel.LOG.info("LC_UI reward={} restored={}", reward.selected().id(), folded != null);
                folded = null;
                if (!input.click("Принять награду")) throw new IllegalStateException("Reward unavailable");
                chose = true;
                claimedStage = run.stage();
            }
            delay(10);
        } else if (v.panel() == Panel.EVENT) {
            if (EVENT_TOUR) { reviewEvent(v); return; }
            if (!pair("event-" + stage)) return;
            v.options().stream().filter(o -> o.enabled() && o.id().getPath().endsWith("_decline"))
                    .findFirst().ifPresent(o -> input.click(o.name()));
            delay(10);
        } else if (v.panel() == Panel.SHOP) {
            merchant(v);
        } else if (mc.screen == null && v.panel() == Panel.NONE) {
            if (claimedStage == stage && (run.phase() == Phase.ROUTE_SELECTION
                    || run.phase() == Phase.NODE_CLEARED && v.message().isBlank())) {
                if (!pair("received-" + stage)) return;
                claimedStage = -1;
                delay(8);
                return;
            }
            if (run.phase() == Phase.ROUTE_SELECTION) {
                if (input.interact("Выбор маршрута")) { input.stop(); delay(10); }
            } else if (run.phase() == Phase.NODE_CLEARED && !v.message().isEmpty()) {
                input.menu();
                delay(10);
            } else if (run.phase() == Phase.ACTIVE_NODE) {
                var obj = run.objective();
                if (obj.id().equals(id("approach_chest")) || obj.id().equals(id("approach_market"))) {
                    var player = mc.player;
                    mc.level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(72))
                            .stream().filter(Mob::isAlive).min(Comparator.comparingDouble(player::distanceToSqr))
                            .ifPresentOrElse(input::melee, input::explore);
                } else if (obj.id().equals(id("market"))) {
                    if (input.interact("Торговец")) { input.stop(); delay(10); }
                } else if (obj.id().getPath().startsWith("evt_")) {
                    if (input.interact("Событие")) { input.stop(); delay(10); }
                } else if (obj.id().equals(id("treasure"))) {
                    if (input.interact("Сундук")) { input.stop(); delay(10); }
                } else {
                    if (!triedAbility && stage == 1) {
                        input.key(GLFW.GLFW_KEY_Z);
                        triedAbility = true;
                        delay(14);
                        return;
                    }
                    var player = mc.player;
                    if (!mc.levelRenderer.isSectionCompiled(player.blockPosition()) || frames < 5) return;
                    boolean boss = obj.bossPhase() > 0;
                    if ((stage == 1 || boss) && !pair((boss ? "boss-" : "hud-") + stage)) return;
                    String close = "encounter-" + stage;
                    if ((stage == 1 || boss) && !seen.contains(close)) {
                        var foe = mc.level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(72))
                                .stream().filter(Mob::isAlive).min(Comparator.comparingDouble(player::distanceToSqr));
                        if (foe.isEmpty()) input.explore();
                        else {
                            if (input.approach(foe.get(), 7)) shot(close);
                            else if (boss && player.hasLineOfSight(foe.get()) && player.distanceToSqr(foe.get()) < 400)
                                shot("approach-" + stage);
                        }
                    } else input.stop();
                }
            }
        }
    }

    private void reviewEvent(View view) {
        if (eventBalance >= 0 || !pair("event")) return;
        var skip = view.options().stream().filter(o -> o.enabled() && o.id().getPath().endsWith("_decline"))
                .findFirst().orElseThrow();
        if (!declineFocused) {
            if (!input.tabAndRefresh(b -> b.getMessage().getString().equals(skip.name())))
                throw new IllegalStateException("Cannot focus the decline option");
            declineFocused = true;
            delay(24);
            return;
        }
        if (!pair("decline")) return;
        var objective = view.run().objective();
        eventBalance = view.run().wallet();
        LastCitadel.LOG.info("LC_UI event={} options={} remaining={} wallet={} decision={}",
                objective.id(), view.options().size(), objective.ticksLeft(), eventBalance, skip.id());
        key(GLFW.GLFW_KEY_ENTER);
        delay(10);
    }

    private int priority(NodeType type) {
        if (EVENT_TOUR && type == NodeType.EVENT) return -1;
        if (!bought && type == NodeType.MERCHANT) return 0;
        if (!chose && type.chest()) return 1;
        if (type == NodeType.EVENT) return 2;
        if (type == NodeType.CHEST_GOLD) return 3;
        if (type == NodeType.MINIBOSS) return 4;
        return type == NodeType.MERCHANT || type.chest() ? 9 : 5;
    }

    private void merchant(View view) {
        if (bought) {
            if (input.click("Завершить покупки")) delay(10);
            return;
        }
        if (shop == 0) {
            var item = view.options().stream().filter(o -> o.enabled() && o.target().equals(NONE))
                    .findFirst().orElseThrow();
            before = view.run().wallet();
            cost = item.price();
            if (!input.click(item.name())) return;
        } else if (shop == 1) {
            if (!pair("shop")) return;
            key(GLFW.GLFW_KEY_ENTER);
        } else if (shop == 2) {
            if (!pair("confirm")) return;
            key(GLFW.GLFW_KEY_ESCAPE);
        } else if (shop == 3) {
            if (view.run().wallet() != before || !input.click("Купить"))
                throw new IllegalStateException("Escape did not cancel purchase");
        } else if (shop == 4) {
            if (!input.click("Подтвердить")) throw new IllegalStateException("Missing payment button");
        } else {
            if (view.run().wallet() == before) return;
            if (view.run().wallet() != before - cost) throw new IllegalStateException("Wrong debit");
            if (!pair("paid")) return;
            LastCitadel.LOG.info("LC_UI confirmed balance={} cost={} left={}", before, cost, view.run().wallet());
            bought = true;
        }
        shop++;
        delay(8);
    }

    /** Capture only completed Minecraft frames. Let clocks and server updates continue between shots. */
    private boolean pair(String label) {
        if (mc.screen == null && !mc.isWindowActive()) return false;
        var theme = ThemeSettings.current();
        String id = label + "-" + theme.id;
        boolean fresh = !seen.contains(id);
        shot(id);
        if (seen.contains(label + "-" + theme.other().id)) return true;
        if (fresh) {
            if (mc.screen == null) input.key(GLFW.GLFW_KEY_F8);
            else if (label.equals("class-warrior")) {
                if (!input.click("Сменить тему")) throw new IllegalStateException("Missing theme control");
            } else key(GLFW.GLFW_KEY_F8);
            delay(4);
        }
        return false;
    }

    private void key(int code) {
        var screen = mc.screen;
        mc.setLastInputType(InputType.KEYBOARD_ARROW);
        screen.keyPressed(code, 0, 0);
        screen.keyReleased(code, 0, 0);
    }

    private void delay(int n) { resume = tick + n; frames = 0; }

    private void shot(String label) {
        if (!seen.add(label)) return;
        LastCitadel.LOG.info("LC_UI shot={} size={}x{} gui={} active={}", label, mc.getWindow().getWidth(),
                mc.getWindow().getHeight(), mc.getWindow().getGuiScale(), mc.isWindowActive());
        Screenshot.grab(mc.gameDirectory, "ar02-" + label + ".png", mc.getMainRenderTarget(), ignored -> {});
    }
}
