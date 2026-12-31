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
    private static final boolean ENABLED = "ui-review".equals(System.getProperty("lastcitadel.probe"));
    private static UiReview review;
    private final Minecraft mc;
    private final ProbeControls input;
    private final Set<String> seen = new HashSet<>();
    private Screen frame;
    private int frames, tick, step, resume, shop, before, cost;
    private boolean triedAbility, bought, chose, closed;
    private int stage, claimedStage;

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
        if (tick > 3800) {
            shot("timeout");
            LastCitadel.LOG.error("LC_UI timeout step={} phase={} panel={}", step, r.phase(), view.panel());
            mc.stop();
            return;
        }
        if (tick < resume || mc.screen != frame || frames < 2) return;
        if (mc.screen instanceof OutcomeScreen && view.panel() == Panel.TRAVEL) { shot("travel"); return; }
        if (view.panel() == Panel.RESULT) {
            shot("result");
            if (input.click("В свой мир")) { step = 11; delay(18); }
            return;
        }
        switch (step) {
            case 0 -> { if (mc.screen != null || tick < 172 || !input.canOpenMenu()) return; input.menu(); }
            case 1 -> { if (!input.click("Войти в цитадель")) return; }
            case 2 -> {
                if (view.panel() != Panel.PARTY) return;
                shot("entry");
                if (!input.click("Выбрать класс")) return;
            }
            case 3 -> {
                if (view.panel() != Panel.CLASS || !input.click("Воин")) return;
                key(GLFW.GLFW_KEY_RIGHT);
            }
            case 4 -> {
                // A pointer leaving the selected class across the other cards must not re-select them.
                var screen = (ClassScreen)mc.screen;
                screen.mouseMoved(screen.width * .86, screen.height * .4);
                shot("class");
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
                shot("party");
                if (!input.click("В лобби")) return;
            }
            case 7 -> { if (!input.interact("Начать забег")) return; }
            case 8 -> {
                if (view.panel() != Panel.PORTAL) return;
                shot("portal");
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

    private void inRun(View v) {
        var run = v.run();
        if (stage != run.stage()) { input.stop(); stage = run.stage(); delay(8); return; }
        if (v.panel() == Panel.ROUTE) {
            var next = run.route().stream().filter(RouteNode::available)
                    .min(Comparator.comparingInt(n -> priority(n.type()))).orElseThrow();
            var map = (RouteScreen)mc.screen;
            if (!seen.contains("route-" + stage)) {
                map.focus(next.id());
                shot("route-" + stage);
                delay(6);
                return;
            }
            shot("path-" + stage);
            key(GLFW.GLFW_KEY_ENTER);
            delay(10);
        } else if (v.panel() == Panel.REWARD) {
            if (!seen.contains("reward-" + stage)) {
                key(GLFW.GLFW_KEY_RIGHT);
                shot("reward-" + stage);
                delay(8);
                return;
            }
            shot("pick-" + stage);
            if (!closed) {
                closed = true;
                key(GLFW.GLFW_KEY_ESCAPE);
            } else {
                if (!input.click("Принять награду")) throw new IllegalStateException("Reward unavailable");
                chose = true;
                claimedStage = run.stage();
            }
            delay(10);
        } else if (v.panel() == Panel.SHOP) {
            merchant(v);
        } else if (mc.screen == null && v.panel() == Panel.NONE) {
            if (claimedStage == stage && (run.phase() == Phase.ROUTE_SELECTION
                    || run.phase() == Phase.NODE_CLEARED && v.message().isBlank())) {
                shot("received-" + stage);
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
                if (obj.id().equals(id("market"))) {
                    if (input.interact("Торговец")) { input.stop(); delay(10); }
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
                    shot((boss ? "boss-" : "hud-") + stage);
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

    private int priority(NodeType type) {
        if (!bought && type == NodeType.MERCHANT) return 0;
        if (!chose && type.chest()) return 1;
        if (type == NodeType.CHEST_GOLD) return 2;
        if (type == NodeType.MINIBOSS) return 3;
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
            shot("shop");
            key(GLFW.GLFW_KEY_ENTER);
        } else if (shop == 2) {
            shot("confirm");
            key(GLFW.GLFW_KEY_ESCAPE);
        } else if (shop == 3) {
            if (view.run().wallet() != before || !input.click("Купить"))
                throw new IllegalStateException("Escape did not cancel purchase");
        } else if (shop == 4) {
            if (!input.click("Подтвердить")) throw new IllegalStateException("Missing payment button");
        } else {
            if (view.run().wallet() == before) return;
            if (view.run().wallet() != before - cost) throw new IllegalStateException("Wrong debit");
            LastCitadel.LOG.info("LC_UI confirmed balance={} cost={} left={}", before, cost, view.run().wallet());
            shot("paid");
            bought = true;
        }
        shop++;
        delay(8);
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
