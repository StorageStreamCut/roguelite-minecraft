package dev.lastcitadel.gameplay.tavern;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.client.combat.tavern.HoltScreen;
import java.io.IOException;
import java.net.InetAddress;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.tavern.Meal.*;

/** Review-only probe. Compile separately into a disposable dev copy. Two real JVMs, no desktop input. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class HoltChecks {
    private static final String MODE = System.getProperty("br06.check", "");
    private static final boolean HOST = MODE.equals("host");
    private static final boolean ON = (HOST || MODE.equals("peer"))
            && TrialCounter.PROBE.equals(System.getProperty("lastcitadel.probe"));
    private static final UUID SIGNAL = new UUID(6, 20270102);
    private static final Path OUTPUT = Path.of("proof");
    private static final Map<UUID, Vitals> baseline = new HashMap<>();
    private static final Map<UUID, TavernVisit> visits = new HashMap<>();
    private static final Map<UUID, Integer> requests = new HashMap<>();
    private static volatile UUID local;
    private static volatile boolean created, verified;
    private static boolean listening;
    private static int stage, ticks, since, oldButton;
    private static String attempt = "near";

    private record Vitals(float hp, float shield, double speed, int hunger, float saturation, String effects) {
        static Vitals read(ServerPlayer p) {
            var food = p.getFoodData();
            return new Vitals(p.getHealth(), p.getAbsorptionAmount(), p.getAttributeValue(Attributes.MOVEMENT_SPEED),
                    food.getFoodLevel(), food.getSaturationLevel(), p.getActiveEffects().toString());
        }
    }

    private static void log(String message) { System.out.println("BR06 " + MODE + " " + message); }
    private static void check(boolean ok, String label) {
        if (!ok) throw new IllegalStateException("BR06 FAIL " + label);
        log("PASS " + label);
    }

    @SubscribeEvent public static void specific(PlayerInteractEvent.EntityInteractSpecific e) {
        if (!ON || !HOST || !created || !(e.getEntity() instanceof ServerPlayer p)
                || !(e.getTarget() instanceof Patron target)) return;
        var id = p.getUUID();
        int n = requests.merge(id, 1, Integer::sum);
        String test = id.equals(local) ? attempt : "near";
        double distance2 = target.getBoundingBox().distanceToSqr(p.getEyePosition());
        var hit = p.level().clip(new ClipContext(p.getEyePosition(), target.position().add(0, 1.45, 0),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p));
        String block = hit.getType() == HitResult.Type.MISS ? "none"
                : BuiltInRegistries.BLOCK.getKey(p.level().getBlockState(hit.getBlockPos()).getBlock()).toString();
        log("INTERACT_AT " + p.getScoreboardName() + " #" + n + " " + test + " " + target.role()
                + " " + e.getHand() + " distance2=" + distance2 + " collider=" + block);
        check(e.getHand() == InteractionHand.MAIN_HAND && target.role() == Role.HOLT, "HOLT MAIN_HAND");
        if (test.equals("far")) check(distance2 > 9 && !target.availableTo(p), "outside reach");
        if (test.equals("wall")) check(distance2 < 9 && hit.getType() == HitResult.Type.BLOCK
                && !target.availableTo(p), "obstructed inside reach");
    }

    @SubscribeEvent public static void visit(TavernVisit event) {
        if (!ON || !HOST || !created) return;
        var id = event.player().getUUID();
        check(visits.put(id, event) == null && event.npcId().equals(Role.HOLT.npcId())
                && event.offers().size() == 3, "one private visit " + event.player().getScoreboardName());
    }

    private static void place(ServerPlayer p, String point) {
        var level = p.serverLevel();
        if (p.getUUID().equals(local)) attempt = point;
        switch (point) {
            case "far" -> p.teleportTo(level, -1.85, 81, 31.85, 111.29f, 2f);
            case "wall" -> p.teleportTo(level, -5.60, 81, 28.36, -.84f, 2f);
            case "peer" -> p.teleportTo(level, -2.86, 81, 29.26, 67.19f, 2f);
            case "near" -> p.teleportTo(level, -2.94, 81, 31.85, 118.87f, 2f);
            default -> throw new IllegalArgumentException(point);
        }
    }

    private static void stations(ServerPlayer p) {
        var slot = new BlockPos(-3, 81, 30);
        int hits = 0, captions = 0, residents = 0;
        for (var entity : p.serverLevel().getAllEntities()) {
            if (entity instanceof Patron) residents++;
            if (entity instanceof Interaction) {
                if (entity.blockPosition().equals(slot)) throw new IllegalStateException("Old station target");
                hits++;
            }
            if (entity instanceof Display.TextDisplay) {
                if (entity.blockPosition().equals(slot.above())) throw new IllegalStateException("Old station caption");
                captions++;
            }
        }
        check(hits > 0 && captions > 0 && residents == 6, "station preview, old pair absent, other targets="
                + hits + " captions=" + captions + " residents=" + residents);
    }

    @SubscribeEvent public static void server(ServerTickEvent.Post e) throws IOException {
        if (!ON || !HOST || !created || local == null || verified) return;
        var server = e.getServer();
        var players = server.getPlayerList();
        if (!listening) {
            // Only the new, disposable integrated world, only on this machine.
            server.setUsesAuthentication(false);
            server.getConnection().startTcpServerListener(InetAddress.getByName("127.0.0.1"), 25641);
            listening = true;
            log("loopback ready");
        }
        for (var player : players.getPlayers()) {
            var id = player.getUUID();
            if (baseline.containsKey(id) || !id("tidewatch").equals(player.level().dimension().location())
                    || player.serverLevel().getEntity(Role.HOLT.uuid) == null) continue;
            baseline.put(id, Vitals.read(player));
            log("baseline " + player.getScoreboardName() + " " + id + " " + baseline.get(id));
            place(player, id.equals(local) ? "far" : "peer");
            stations(player);
        }
        if (baseline.size() != 2 || visits.size() != 2) return;
        var first = players.getPlayer(local);
        var second = players.getPlayers().stream().filter(p -> p != first).findFirst().orElseThrow();
        var other = second.getUUID();
        var ledger = TrialCounter.orders(first);
        if (ledger.get(local).choice() != BREW || ledger.get(other).choice() != PIE) return;
        check(!visits.get(local).valid(second) && !visits.get(other).valid(first), "cross-player visits denied");
        check(requests.get(local) == 3 && requests.get(other) == 1, "two negative attempts and two actual uses");
        check(ledger.get(local).replaced() && ledger.get(local).revision() == 2
                && !ledger.get(other).replaced() && ledger.get(other).revision() == 1, "separate slots BREW@2 PIE@1");
        var pending = ledger.get(other);
        confirm(first, BREW);
        check(pending.equals(ledger.get(other)), "second slot unchanged");
        confirm(second, PIE);
        log("PASS pair complete");
        verified = true;
    }

    private static void confirm(ServerPlayer p, Meal expected) {
        var id = p.getUUID();
        var counter = (TrialCounter) p.containerMenu;
        var ledger = TrialCounter.orders(p);
        var before = ledger.get(id);
        var visit = visits.get(id);
        String name = p.getScoreboardName();
        check(visit.valid(p) && visit.offer(p, expected.offerId).orElseThrow() == expected, "live offer " + name);
        check(!counter.clickMenuButton(p, counter.button(expected)) && !counter.clickMenuButton(p, 1)
                && !counter.clickMenuButton(p, counter.button(null) + 7) && ledger.get(id).equals(before),
                "duplicate, stale revision, unknown index denied " + name);
        if (before.replaced()) check(!counter.clickMenuButton(p, counter.button(PIE))
                && ledger.get(id).equals(before), "third choice denied");
        check(Vitals.read(p).equals(baseline.get(id)), "lobby unchanged " + name + " " + Vitals.read(p));
        check(ledger.consume(id, SIGNAL).orElseThrow() == expected && ledger.get(id).choice() == null,
                "simulated consume " + name + " " + expected + " signal=" + SIGNAL);
        check(ledger.consume(id, SIGNAL).isEmpty() && ledger.consume(id, new UUID(6, 7)).isEmpty()
                && Vitals.read(p).equals(baseline.get(id)), "no replay, no application " + name);
    }

    private static void create(Minecraft mc, TitleScreen title) {
        var rules = new GameRules();
        rules.getRule(GameRules.RULE_DOMOBSPAWNING).set(false, null);
        var name = "Holt-" + UUID.randomUUID().toString().substring(0, 8);
        var settings = new LevelSettings(name, GameType.SURVIVAL, false, Difficulty.NORMAL, false, rules,
                WorldDataConfiguration.DEFAULT);
        created = true;
        mc.createWorldOpenFlows().createFreshLevel(name, settings, new WorldOptions(606, false, false),
                r -> r.registryOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).createWorldDimensions(),
                title);
    }

    private static void next(int step) {
        stage = step;
        since = ticks;
    }

    private static void click(Minecraft mc, String prefix) {
        var button = mc.screen.children().stream().filter(Button.class::isInstance).map(Button.class::cast)
                .filter(b -> b.getMessage().getString().startsWith(prefix)).findFirst().orElseThrow();
        check(button.active && mc.screen.mouseClicked(button.getX() + 10, button.getY() + 9, 0), "menu " + prefix);
    }

    private static void frame(Minecraft mc, String name) throws IOException {
        try (var image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
            image.writeToFile(OUTPUT.resolve(name + ".png"));
        }
    }

    private static void blocked(Minecraft mc, Patron holt, String point) throws IOException {
        check(mc.screen == null && mc.hitResult.getType() != HitResult.Type.ENTITY, point + " no vanilla pick");
        frame(mc, point);
        // Negative control only. Exercise the server even though a normal click has no target.
        var fakeHit = new EntityHitResult(holt, holt.position().add(0, 1.5, 0));
        mc.gameMode.interactAt(mc.player, holt, fakeHit, InteractionHand.MAIN_HAND);
    }

    private static void verifyDenied(Minecraft mc, int n, String point, String move) {
        check(mc.screen == null, point + " no menu");
        var server = mc.getSingleplayerServer();
        server.execute(() -> {
            var p = server.getPlayerList().getPlayer(local);
            check(requests.getOrDefault(local, 0) == n && !visits.containsKey(local)
                    && p.containerMenu == p.inventoryMenu
                    && TrialCounter.orders(p).get(local).equals(TrialOrders.Slot.EMPTY), point + " denied on server");
            place(p, move);
        });
    }

    @SubscribeEvent public static void client(ClientTickEvent.Post e) throws IOException {
        if (!ON || stage == 99) return;
        var mc = Minecraft.getInstance();
        if (stage == 0) {
            if (HOST) {
                if (!(mc.screen instanceof TitleScreen title) || mc.getOverlay() != null) return;
                Files.createDirectory(OUTPUT);
                create(mc, title);
            } else {
                if (mc.player == null || mc.getSingleplayerServer() != null || mc.getCurrentServer() == null
                        || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)) return;
                Files.createDirectory(OUTPUT);
            }
            next(1);
            return;
        }
        if (mc.player == null || mc.level == null || mc.getConnection() == null) return;
        if (HOST && mc.getSingleplayerServer() == null) return;
        local = mc.player.getUUID();
        int age = ++ticks - since;
        if (age > (stage <= 2 ? 12000 : 600)) throw new IllegalStateException("BR06 timeout at " + stage);
        if (stage == 1) {
            var view = ClientBridge.current().orElse(null);
            if (view == null || mc.getConnection().getOnlinePlayers().size() != 2) return;
            if (view.party().partyId().equals(NONE)) {
                if (ticks % 45 == 15) ClientBridge.send(Verb.ENTER, NONE, EMPTY, 0);
                return;
            }
            if (!id("tidewatch").equals(mc.level.dimension().location())) return;
            log("entered " + local + " party=" + view.party().partyId() + " members=" + view.party().players().size());
            ClientBridge.send(Verb.CLOSE, NONE, EMPTY, 0);
            next(2);
            return;
        }
        if (stage == 2) {
            if (mc.screen != null || mc.getOverlay() != null || age < 20) return;
            var target = holt(mc);
            if (target == null || mc.player.distanceTo(target) > 4.5) return;
            next(HOST ? 3 : 7);
            return;
        }
        switch (stage) {
            case 3 -> {
                if (age < 18) return;
                blocked(mc, holt(mc), "far");
                next(4);
            }
            case 4 -> {
                if (age < 17) return;
                verifyDenied(mc, 1, "far", "wall");
                next(5);
            }
            case 5 -> {
                if (age < 24) return;
                blocked(mc, holt(mc), "wall");
                next(6);
            }
            case 6 -> {
                if (age < 17) return;
                verifyDenied(mc, 2, "wall", "near");
                next(7);
            }
            case 7 -> {
                if (age < 20 || mc.screen != null || !(mc.hitResult instanceof EntityHitResult ray)
                        || ray.getEntity() != holt(mc)) return;
                log("vanilla Use HOLT pick=" + ray.getLocation());
                KeyMapping.click(mc.options.keyUse.getKey());
                next(8);
            }
            case 8 -> {
                if (!(mc.screen instanceof HoltScreen screen) || age < 8) return;
                // Client ticks can precede the first AFTER_LEVEL projection. Until then the rows
                // have zero width and HoltScreen consumes clicks without sending a choice.
                if (screen.children().stream().anyMatch(row -> row instanceof Button b && b.getWidth() == 0)) {
                    log("waiting for menu layout at tick " + age);
                    return;
                }
                check(screen.children().size() == 3, "use opens the three offers directly");
                var menu = screen.getMenu();
                oldButton = menu.button(HOST ? STEW : PIE);
                click(mc, HOST ? "Похлёбка" : "Пирог");
                next(9);
            }
            case 9 -> {
                if (age < 9) return;
                var menu = ((HoltScreen) mc.screen).getMenu();
                if (menu.choice() != (HOST ? STEW : PIE)) return;
                if (!HOST) frame(mc, "peer-pie");
                mc.gameMode.handleInventoryButtonClick(menu.containerId, oldButton);
                log("replayed original button " + oldButton);
                next(10);
            }
            case 10 -> {
                if (age < 12) return;
                var menu = ((HoltScreen) mc.screen).getMenu();
                check(menu.choice() == (HOST ? STEW : PIE) && !menu.replaced(), "first choice survives repeated input");
                if (HOST) click(mc, "Взвар");
                next(11);
            }
            case 11 -> {
                if (age < 10) return;
                var menu = ((HoltScreen) mc.screen).getMenu();
                if (HOST && (!verified || menu.choice() != BREW || !menu.replaced())) return;
                if (!HOST && age < 260) return;
                check(menu.choice() == (HOST ? BREW : PIE), "client choice " + menu.choice());
                mc.screen.onClose();
                next(12);
            }
            case 12 -> {
                if (age < 10 || HOST && mc.getConnection().getOnlinePlayers().size() != 1) return;
                check(mc.screen == null, "normal close");
                next(99);
                mc.stop();
            }
            default -> throw new IllegalStateException("Unexpected stage " + stage);
        }
    }

    private static Patron holt(Minecraft mc) {
        return mc.level.getEntitiesOfClass(Patron.class, mc.player.getBoundingBox().inflate(10),
                p -> p.role() == Role.HOLT).stream().findFirst().orElse(null);
    }
}
