package dev.lastcitadel.gameplay.tavern;

import com.mojang.blaze3d.platform.InputConstants;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.client.combat.tavern.HoltScreen;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import net.minecraft.Util;
import net.minecraft.client.InputType;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.TimeSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.phys.EntityHitResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.tavern.Meal.*;

/** Review only. Compile into a disposable dev copy. Run on a private display, never the owner's desktop. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class HoltReview {
    private static final String MODE = System.getProperty("br06.review", "");
    private static final boolean VIDEO = MODE.equals("video");
    private static final boolean ON = (VIDEO || MODE.equals("frames"))
            && TrialCounter.PROBE.equals(System.getProperty("lastcitadel.probe"));
    private static final Path OUTPUT = Path.of("review");
    private static final List<String> LABELS = List.of("Похлёбка", "Взвар", "Пирог");
    private static final int FPS = 30;
    private static int stage, ticks, since;
    private static int frame = -15;
    private static int anchorX;
    private static volatile boolean created;
    private static volatile int interactions;
    private static volatile TrialOrders.Slot slot;
    private static volatile boolean farClosed;
    private static TimeSource.NanoTimeSource clock;
    private static volatile long now;
    private static long start;

    private static void log(String line) { System.out.println("BR06-UI " + line); }
    private static void check(boolean ok, String label) {
        if (!ok) throw new IllegalStateException("BR06-UI FAIL " + label);
        log("PASS " + label);
    }

    private static void create(Minecraft mc, TitleScreen title) throws IOException {
        Files.createDirectory(OUTPUT);
        var rules = new GameRules();
        rules.getRule(GameRules.RULE_DOMOBSPAWNING).set(false, null);
        var name = "Holt-UI-" + UUID.randomUUID().toString().substring(0, 8);
        var settings = new LevelSettings(name, GameType.SURVIVAL, false, Difficulty.NORMAL, false, rules,
                WorldDataConfiguration.DEFAULT);
        created = true;
        mc.createWorldOpenFlows().createFreshLevel(name, settings, new WorldOptions(606, false, false),
                r -> r.registryOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).createWorldDimensions(),
                title);
    }

    @SubscribeEvent public static void specific(PlayerInteractEvent.EntityInteractSpecific e) {
        if (!created || !(e.getEntity() instanceof ServerPlayer p) || !(e.getTarget() instanceof Patron target)) return;
        check(e.getHand() == InteractionHand.MAIN_HAND && target.role() == Role.HOLT
                && Role.HOLT.uuid.equals(target.getUUID()) && target.availableTo(p),
                "INTERACT_AT MAIN_HAND HOLT #" + ++interactions);
    }

    @SubscribeEvent public static void observe(ServerTickEvent.Post e) {
        if (!created) return;
        var players = e.getServer().getPlayerList().getPlayers();
        if (players.size() != 1) return;
        var p = players.getFirst();
        if (!id("tidewatch").equals(p.level().dimension().location())) return;
        var current = TrialCounter.orders(p).get(p.getUUID());
        if (!current.equals(slot)) log("server " + current);
        slot = current;
        if (p.containerMenu == p.inventoryMenu && p.serverLevel().getEntity(Role.HOLT.uuid) instanceof Patron holt
                && holt.getBoundingBox().distanceToSqr(p.getEyePosition()) > 9 && interactions >= 2)
            farClosed = true;
    }

    private static void move(Minecraft mc, boolean away) {
        var server = mc.getSingleplayerServer();
        var id = mc.player.getUUID();
        server.execute(() -> {
            var p = server.getPlayerList().getPlayer(id);
            if (away) p.teleportTo(p.serverLevel(), -1.85, 81, 31.85, 111.29f, 4f);
            else p.teleportTo(p.serverLevel(), -2.94, 81, 31.85, 118.87f, 7f);
        });
    }

    private static boolean aiming(Minecraft mc) {
        return mc.hitResult instanceof EntityHitResult ray && ray.getEntity() instanceof Patron target
                && target.role() == Role.HOLT && target.getUUID().equals(Role.HOLT.uuid)
                && target.availableTo(mc.player);
    }

    private static void use(Minecraft mc) {
        check(mc.screen == null && aiming(mc), "Use on real Holt, frame=" + frame);
        KeyMapping.click(mc.options.keyUse.getKey());
    }

    private static void step(int next) { stage = next; since = ticks; }

    @SubscribeEvent public static void tick(ClientTickEvent.Post e) throws IOException {
        if (!ON || stage == 99) return;
        var mc = Minecraft.getInstance();
        int age = ++ticks - since;
        if (age > (stage <= 2 ? 6000 : 600)) throw new IllegalStateException("BR06-UI timeout at " + stage);
        if (stage == 0) {
            if (!(mc.screen instanceof TitleScreen title) || mc.getOverlay() != null) return;
            create(mc, title);
            step(1);
            return;
        }
        if (mc.player == null || mc.level == null || mc.getSingleplayerServer() == null || mc.getConnection() == null)
            return;
        if (stage == 1) {
            var view = ClientBridge.current().orElse(null);
            if (view == null) return;
            if (view.party().partyId().equals(NONE)) {
                if (age % 45 == 15) ClientBridge.send(Verb.ENTER, NONE, EMPTY, 0);
                return;
            }
            if (!id("tidewatch").equals(mc.level.dimension().location())) return;
            ClientBridge.send(Verb.CLOSE, NONE, EMPTY, 0);
            step(2);
        } else if (stage == 2 && age >= 12 && mc.screen == null && mc.getOverlay() == null) {
            move(mc, false);
            step(3);
        } else if (stage == 3 && age >= 155 && mc.screen == null && mc.getOverlay() == null && aiming(mc)) {
            var fb = mc.getMainRenderTarget();
            log(MODE + " " + fb.width + "x" + fb.height + " scale=" + mc.getWindow().getGuiScale()
                    + " level=" + mc.level.dimension().location() + " position=" + mc.player.position());
            step(4);
        }
    }

    private static void click(HoltScreen screen, int row, int button) {
        var b = (Button)screen.children().get(row);
        double x = b.getX() + b.getWidth() / 2.0;
        double y = b.getY() + b.getHeight() / 2.0;
        check(b.getWidth() > 0 && screen.mouseClicked(x, y, button),
                "row=" + row + " button=" + button + " center=" + x + "," + y);
        screen.mouseReleased(x, y, button);
    }

    private static void state(Minecraft mc, Meal choice, boolean replaced, int revision) {
        var screen = (HoltScreen)mc.screen;
        var menu = screen.getMenu();
        check(slot.equals(new TrialOrders.Slot(revision, choice, replaced, null))
                && menu.choice() == choice && menu.replaced() == replaced
                && menu.button(null) == revision << 3, "client/server " + choice + "@" + revision);
    }

    private static void save(Minecraft mc, String name) throws IOException {
        try (var image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
            image.writeToFile(OUTPUT.resolve(name + ".png"));
        }
    }

    @SubscribeEvent public static void capture(RenderFrameEvent.Post e) throws IOException {
        if (!ON || stage != 4) return;
        var mc = Minecraft.getInstance();
        if (frame == -15) {
            // Fixed capture cadence only in this isolated integrated game. All ticks, input, server replies,
            // model sampling and transitions are still Minecraft's. Do not interpolate rendered frames.
            clock = Util.timeSource;
            now = start = Util.getNanos();
            Util.timeSource = () -> now;
        }
        if (VIDEO && frame >= 0 && frame < 240) save(mc, "%04d".formatted(frame));
        if (frame % 15 == 0) log("frame=" + frame + " gameTime=" + mc.level.getGameTime());
        var screen = mc.screen instanceof HoltScreen s ? s : null;
        switch (frame) {
            case 18 -> save(mc, "01-before");
            case 30 -> use(mc);
            case 43 -> {
                check(screen != null && interactions == 1 && screen.children().size() == 3, "direct menu");
                var names = screen.children().stream().map(b -> ((Button)b).getMessage().getString()).toList();
                check(names.equals(LABELS), "labels " + names);
                state(mc, null, false, 0);
                save(mc, "02-open");
            }
            case 68 -> click(screen, 0, 0);
            case 88 -> { state(mc, STEW, false, 1); save(mc, "03-stew"); }
            case 108 -> click(screen, 1, 0);
            case 129 -> { state(mc, BREW, true, 2); save(mc, "04-brew"); }
            case 145 -> click(screen, 1, 1);
            case 156 -> { state(mc, null, false, 3); click(screen, 2, 0); }
            case 180 -> { state(mc, PIE, false, 4); save(mc, "05-pie"); }
            case 202 -> check(screen.keyPressed(InputConstants.KEY_ESCAPE, 0, 0), "Escape");
            case 223 -> {
                check(mc.screen == null && mc.player.containerMenu == mc.player.inventoryMenu
                        && slot.choice() == PIE && slot.revision() == 4, "closed, order retained");
                save(mc, "06-closed");
            }
            case 240 -> use(mc);
            // The film ends before this point. Check anchoring, resize and order lifetime separately.
            case 255 -> {
                state(mc, PIE, false, 4);
                anchorX = ((Button)screen.children().getFirst()).getX();
                mc.player.setYRot(mc.player.getYRot() - 9);
            }
            case 264 -> {
                var row = (Button)screen.children().getFirst();
                check(row.getX() > anchorX + 10, "anchor follows the camera " + anchorX + " -> " + row.getX());
                save(mc, "07-anchor");
                mc.player.setYRot(mc.player.getYRot() + 38);
            }
            case 273 -> {
                check(screen.children().size() == 3, "menu survives loss of crosshair");
                mc.options.guiScale().set(mc.options.guiScale().get() + 1);
            }
            case 282 -> {
                var row = (Button)screen.children().getFirst();
                check(row.getX() > screen.width / 3 && row.getRight() <= screen.width && row.getWidth() > 0,
                        "opposite side after resize, scale=" + mc.getWindow().getGuiScale() + " x=" + row.getX());
                save(mc, "08-edge");
                click(screen, 2, 0);
            }
            case 290 -> {
                state(mc, PIE, false, 4);
                mc.player.setYRot(mc.player.getYRot() - 29);
                mc.options.guiScale().set(mc.options.guiScale().get() - 1);
            }
            case 297 -> check(screen.mouseClicked(1, 1, 0), "click outside");
            case 309 -> {
                check(mc.screen == null && slot.choice() == PIE, "outside close keeps PIE");
                use(mc);
            }
            case 322 -> {
                state(mc, PIE, false, 4);
                check(screen.keyPressed(InputConstants.KEY_DELETE, 0, 0), "Delete");
            }
            case 334 -> {
                state(mc, null, false, 5);
                mc.setLastInputType(InputType.KEYBOARD_TAB);
                for (int i = 0; i < 3; i++) screen.keyPressed(InputConstants.KEY_TAB, 0, 0);
                check(screen.getFocused() == screen.children().get(2)
                        && screen.keyPressed(InputConstants.KEY_RETURN, 0, 0), "Tab + Enter selects pie");
            }
            case 346 -> {
                state(mc, PIE, false, 6);
                move(mc, true);
            }
            case 365 -> {
                check(farClosed && mc.screen == null && slot.choice() == PIE && slot.revision() == 6,
                        "out of reach, closed on both sides, order retained");
                step(99);
                long offset = clock.getAsLong() - now;
                Util.timeSource = () -> clock.getAsLong() - offset;
                log("DONE interactions=" + interactions);
                mc.stop();
                return;
            }
        }
        now = start + (++frame + 15L) * 1_000_000_000L / FPS;
    }
}
