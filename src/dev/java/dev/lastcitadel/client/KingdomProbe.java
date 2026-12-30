package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.core.instance.MinecraftPlatform;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** -Pprobe=kingdom in a joint A+B checkout, using the normal server, screens and combat packets. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class KingdomProbe {
    private static final String MODE = System.getProperty("lastcitadel.probe", "");
    private static final int GROUP = switch (MODE) {
        case "rejoin" -> 2;
        case "rescue" -> 3;
        default -> MODE.matches("coop[2-4]") ? MODE.charAt(4) - '0' : 1;
    };
    private static final Set<String> RELICS = Set.of("fallen_crown", "last_order", "rift", "redemption");
    private static KingdomProbe probe;

    private enum Step {
        HOME, ENTER, PARTY, CLASS, CONFIRM, READY, CLOSE, GATE, START, BATTLE, CLEAR, PORTAL, MARKET,
        SHOP, BUY, LEAVE, SECOND_PORTAL, FINAL, BOSS, KING, RESULT, RETURN, KEEPER, COLLECTION, BACK, EXIT, CHECK
    }

    private final Minecraft mc;
    private final ProbeControls input;
    private final CoopProbe coop;
    private final RejoinProbe rejoin;
    private final RescueProbe rescue;
    private Step step = Step.HOME;
    private UUID party, run;
    private final Set<Integer> phases = new LinkedHashSet<>();
    private final Set<Integer> rendered = new LinkedHashSet<>();
    private final Set<Integer> explored = new LinkedHashSet<>();
    private int ticks, next, coins, price, phaseAt, homeTicks, shownPhase;
    private Screen shown;
    private boolean done, cast;
    private String reward;

    private KingdomProbe(Minecraft mc) {
        this.mc = mc;
        input = new ProbeControls(mc);
        coop = GROUP == 1 ? null : new CoopProbe(GROUP, input);
        rejoin = MODE.equals("rejoin") ? new RejoinProbe(mc, input) : null;
        rescue = MODE.equals("rescue") ? new RescueProbe(mc, input) : null;
    }

    // At low frame rates several ticks can run before one frame. Do not click a new
    // screen or label a phase screenshot while the framebuffer still shows the old one.
    @SubscribeEvent public static void frame(RenderFrameEvent.Post event) {
        if (probe == null || probe.done) return;
        probe.shown = probe.mc.screen;
        probe.shownPhase = ClientBridge.current().map(v -> v.run().objective().bossPhase()).orElse(0);
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!MODE.equals("kingdom") && !MODE.equals("collection") && GROUP == 1) return;
        var mc = Minecraft.getInstance();
        if (probe != null && probe.rejoin != null && probe.rejoin.reconnecting()) return;
        if (mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)) return;
        if (probe == null) probe = new KingdomProbe(mc);
        if (probe.done || mc.player == null || mc.level == null || mc.gameMode == null) return;
        var view = ClientBridge.current().orElse(null);
        if (mc.player.isDeadOrDying()) probe.finish(false, "vanilla death", view);
        else if (++probe.ticks > (GROUP == 1 ? 3600 : 9600)) probe.finish(false, "timeout", view);
        else if (view != null) {
            if (view.run().phase() == Phase.ACTIVE_NODE && mc.screen == null
                    && probe.rendered.add(view.run().current())) {
                var at = mc.player.blockPosition();
                if (!mc.level.isLoaded(at) || !mc.levelRenderer.isSectionCompiled(at)) {
                    probe.finish(false, "terrain still loading", view);
                    return;
                }
                LastCitadel.LOG.info("LC_TEST arena rendered node={} tick={} pos={}", view.run().current(), probe.ticks, at);
            }
            if (probe.ticks >= probe.next && (mc.screen == null || mc.screen == probe.shown)) probe.advance(view);
        }
    }

    private void advance(View v) {
        var p = mc.player;
        var r = v.run();
        var me = v.party().players().stream().filter(m -> m.id().equals(p.getUUID())).findFirst().orElseThrow();
        boolean home = mc.level.dimension().equals(Level.OVERWORLD) && mc.gameMode.getPlayerMode() == GameType.SURVIVAL
                && p.getInventory().countItem(Items.DIAMOND) == 7 && p.experienceLevel == 9 && mc.screen == null;
        if (ticks % 100 == 0) log(v);
        if (v.panel() == Panel.RESULT && v.result() != Result.VICTORY) {
            finish(false, "unexpected outcome " + v.result(), v);
            return;
        }
        if (run != null && !r.runId().equals(NONE) && !run.equals(r.runId())) {
            finish(false, "run changed", v);
            return;
        }
        switch (step) {
            case HOME -> {
                if (!home || !v.party().partyId().equals(NONE) || !mc.isWindowActive()) return;
                input.key(GLFW.GLFW_KEY_G);
            }
            case ENTER -> { if (!input.click("Войти в цитадель")) return; }
            case PARTY -> {
                if (!mc.level.dimension().equals(MinecraftPlatform.DIMENSION)
                        || v.party().partyId().equals(NONE) || mc.gameMode.getPlayerMode() != GameType.ADVENTURE
                        || !p.getInventory().isEmpty() || p.experienceLevel != 0 || r.wallet() != 0) return;
                if (coop != null && !coop.assembled(v, me, ticks)) return;
                if (v.panel() != Panel.PARTY) return;
                party = v.party().partyId();
                if (MODE.equals("collection")) {
                    if (input.click("В лобби")) go(Step.KEEPER, v);
                    return;
                }
                if (!input.click("Выбрать класс")) return;
            }
            case CLASS -> { if (v.panel() != Panel.CLASS || !input.click("Воин")) return; }
            case CONFIRM -> { if (!input.click("Подтвердить")) return; }
            case READY -> {
                if (v.panel() != Panel.PARTY || !me.classId().equals(id("warrior")) || !input.click("Я готов")) return;
            }
            case CLOSE -> { if (r.phase() != Phase.READY || !input.click("В лобби")) return; }
            case GATE -> {
                if (coop != null && !coop.captain()) { go(Step.BATTLE, v); return; }
                if (!input.interact("Начать забег")) return;
            }
            case START -> { if (v.panel() != Panel.PORTAL || !input.click("Начать")) return; }
            case BATTLE -> {
                if (!active(r, 0, "clearance") || r.wallet() != 0 || r.objective().goal() <= 0
                        || !me.combat().weaponId().equals(id("sword_shield"))
                        || !BuiltInRegistries.ITEM.getKey(p.getOffhandItem().getItem()).equals(id("citadel_shield")) || p.getInventory().countItem(Items.DIAMOND) != 0) return;
                run = r.runId();
            }
            case CLEAR -> {
                if (rescue != null) {
                    if (!rescue.start(v, me, ticks)) return;
                    cast = true;
                }
                if (r.phase() != Phase.ROUTE_SELECTION) { fight(v, me); return; }
                if (!cast) { finish(false, "missing warrior cooldown", v); return; }
                if (r.wallet() <= 0) { finish(false, "missing income", v); return; }
                coins = r.wallet();
            }
            case PORTAL, SECOND_PORTAL -> {
                if (r.phase() != Phase.ROUTE_SELECTION || !r.route().isEmpty() || mc.screen != null) return;
                if (p.isSpectator()) input.key(GLFW.GLFW_KEY_G);
                else if (!input.interact("Выбор маршрута")) return;
            }
            case MARKET, FINAL -> {
                if (v.panel() != Panel.ROUTE || r.route().size() != 3
                        || r.route().stream().filter(RouteNode::available).count() != 1) return;
                String name = step == Step.MARKET ? "Торговец" : "Финальный босс";
                if (coop == null ? !input.click(name) : !coop.route(v, name, ticks)) return;
            }
            case SHOP -> {
                if (rescue != null) {
                    if (!active(r, 1, "market") || !rescue.shop(v, me, ticks, coins)) return;
                    price = 15;
                    go(Step.SECOND_PORTAL, v);
                    return;
                }
                // A faster buyer can spend while another client is still rendering the room.
                // All clients independently verify the exact debit and both loadouts in LEAVE.
                if (!active(r, 1, "market") || (coop == null || coop.buyer()) && r.wallet() != coins
                        || !input.interact("Торговец")) return;
            }
            case BUY -> {
                if (v.panel() != Panel.SHOP) return;
                var axe = v.options().stream().filter(o -> o.id().equals(id("battle_axe"))).findFirst().orElse(null);
                if (axe == null) { finish(false, "missing axe offer", v); return; }
                price = axe.price();
                if (price <= 0 || (coop == null || coop.buyer()) && !input.click(axe.name())) return;
            }
            case LEAVE -> {
                if (rejoin != null && !rejoin.ready(v, me, ticks, coop.buyer(), coins - price)) return;
                if (r.wallet() != coins - price || !equipment(v)) return;
                boolean offered = v.options().stream().anyMatch(o -> o.id().equals(id("battle_axe")));
                if (offered == (coop == null || coop.buyer())) return;
                if (coop == null ? !input.click("Завершить покупки") : !coop.closeMarket(v, ticks)) return;
            }
            case BOSS -> {
                if (!active(r, 2, "king") || r.wallet() != coins - price) return;
                if (rescue == null ? !equipment(v) : !rescue.carrier(v, me, ticks)) return;
            }
            case KING -> {
                if (v.panel() != Panel.RESULT) { fight(v, me); return; }
                if (!phases.equals(Set.of(1, 2, 3))) { finish(false, "missed king phase", v); return; }
                if (!rendered.equals(Set.of(0, 1, 2))) { finish(false, "missed arena", v); return; }
            }
            case RESULT -> {
                if (v.result() != Result.VICTORY || v.message().isBlank() || !v.party().partyId().equals(party)
                        || !r.runId().equals(NONE) || !r.phase().lobby() || r.wallet() != 0 || !p.getInventory().isEmpty()
                        || !input.click("К группе")) return;
                reward = v.message();
            }
            case RETURN -> { if (v.panel() != Panel.PARTY || !input.click("В лобби")) return; }
            case KEEPER -> { if (!input.interact("Хранитель реликвий")) return; }
            case COLLECTION -> {
                if (v.panel() != Panel.RELICS) return;
                var found = v.options().stream().filter(o -> RELICS.contains(o.id().getPath())).toList();
                if (found.size() != 1 || found.getFirst().enabled() || !p.getInventory().isEmpty()
                        || reward != null && !reward.equals(found.getFirst().name())) {
                    finish(false, "unexpected relic catalog " + found, v);
                    return;
                }
                reward = found.getFirst().name();
                if (!input.click("Закрыть")) return;
            }
            case BACK -> {
                if (mc.screen != null || v.panel() != Panel.NONE) return;
                // A teammate leaving changes the roster revision. Open the party menu only
                // after their exit is visible here, otherwise the server may reject OPEN as stale.
                if (coop != null && !coop.canExit(v)) return;
                input.key(GLFW.GLFW_KEY_G);
            }
            case EXIT -> {
                if (v.panel() != Panel.PARTY || coop != null && !coop.canExit(v) || !input.click("В свой мир")) return;
            }
            case CHECK -> {
                // A death in the overworld can arrive a few packets after the inventory.
                homeTicks = home && v.party().partyId().equals(NONE) ? homeTicks + 1 : 0;
                if (homeTicks < 40) return;
                finish(true, "returned", v);
                return;
            }
        }
        go(Step.values()[step.ordinal() + 1], v);
    }

    private boolean equipment(View view) {
        if (view.party().players().size() != GROUP) return false;
        for (var member : view.party().players()) {
            boolean buyer = coop == null || member.name().equals("Citadel2");
            if (!member.combat().weaponId().equals(id(buyer ? "battle_axe" : "sword_shield"))) return false;
        }
        return true;
    }

    private static boolean active(RunSnapshot run, int node, String objective) {
        return !run.runId().equals(NONE) && run.phase() == Phase.ACTIVE_NODE && run.current() == node
                && run.objective().id().equals(id(objective));
    }

    private void fight(View v, Member me) {
        int phase = v.run().objective().bossPhase();
        if (phase > 0 && phases.add(phase)) {
            phaseAt = ticks;
            log(v);
        }
        if (me.life() != Life.ALIVE) { input.stop(); return; }
        if (!cast && me.combat().secondCooldown() > 0) {
            cast = true;
            LastCitadel.LOG.info("LC_TEST ability confirmed player={} cooldown={}", me.name(), me.combat().secondCooldown());
        }
        // Bastion is self-targeted. Teammates may kill the last enemy before a slower
        // client reaches melee range, so confirm the cast as soon as the arena is visible.
        if (coop != null && !cast && phase == 0 && mc.screen == null && ticks % 10 == 0)
            input.key(GLFW.GLFW_KEY_X);
        var p = mc.player;
        // Keep the rejoin scenario reproducible even on a server with a long tracking range.
        var target = mc.level.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(rejoin == null ? 64 : 18),
                        m -> m.isAlive() && BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).equals(id("revenant")))
                .stream().min(Comparator.comparing((Mob m) -> phase > 0 && !m.getName().getString().contains("король"))
                        .thenComparingDouble(p::distanceToSqr)).orElse(null);
        if (target == null) {
            if (mc.screen == null && explored.add(v.run().current()))
                LastCitadel.LOG.info("LC_TEST exploring node={} pos={}", v.run().current(), p.blockPosition());
            input.explore();
            return;
        }
        input.melee(target);
        if (phase > 0 && shownPhase == phase && phaseAt > 0 && ticks - phaseAt >= 4 && p.distanceToSqr(target) < 36) {
            shot("phase-" + phase);
            phaseAt = 0;
        }
        if ((coop == null || cast || phase > 0) && target.distanceToSqr(p) < 25
                && me.combat().secondCooldown() == 0 && ticks % 5 == 0)
            input.key(GLFW.GLFW_KEY_X);
    }

    private void go(Step target, View v) {
        input.stop();
        log(v);
        shot(step.name());
        step = target;
        next = ticks + 8;
    }

    private void log(View v) {
        LastCitadel.LOG.info("LC_TEST {} step={} tick={} run={} node={} panel={} phase={} coins={} hp={} pos={} screen={}",
                MODE, step, ticks, v.run().runId(), v.run().current(), v.panel(), v.run().phase(), v.run().wallet(),
                mc.player.getHealth(), mc.player.blockPosition(), mc.screen == null ? "-" : mc.screen.getClass().getSimpleName());
    }

    private void shot(String label) {
        Screenshot.grab(mc.gameDirectory, MODE + "-" + label + ".png", mc.getMainRenderTarget(), ignored -> {});
    }

    private void finish(boolean ok, String reason, View view) {
        input.stop();
        done = true;
        if (ok) LastCitadel.LOG.info("LC_TEST PASS {} party={} run={} phases={} wallet={} cost={} reward={} diamonds=7 xp=9 ticks={}",
                MODE, party, run, phases, coins, price, reward, ticks);
        else {
            LastCitadel.LOG.error("LC_TEST FAIL {} reason={} step={} view={} pos={}", MODE, reason, step, view, mc.player.position());
            shot("failure");
        }
        mc.stop();
    }
}
