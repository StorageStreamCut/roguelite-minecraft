package dev.lastcitadel.gameplay;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.api.WorldContentManifest.PlacedRoom;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.MinecraftPlatform;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.instance.RoomLease;
import dev.lastcitadel.core.run.Platform.Status;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.api.Contract.*;

/** Dev only. Separate disposable singleplayer sessions, no keyboard input or image overlays. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class MapCamera {
    private static final String MODE = System.getProperty("lastcitadel.probe", "");
    private static final List<Shot> shots = new ArrayList<>();
    private static Path root;
    private static boolean backupRequested, started, submitted, finished;
    private static volatile boolean ready, surveyReady;
    private static volatile Exception failure;
    private static int ticks, frames, view, step, next;
    private record Shot(String name, double x, double y, double z, float yaw, float pitch, int fov) {}

    private static void island() {
        shots.add(new Shot("arrival", .5, 83, -23.5, 180, -9, 70));
        shots.add(new Shot("north", .5, 83, -49.5, 180, -18, 72));
        shots.add(new Shot("portal", .5, 88, -97.3, 180, -19, 76));
        shots.add(new Shot("pier", .5, 83, -45, 0, -3, 77));
        shots.add(new Shot("island", 93, 147, 61, 138, 24, 57));
        shots.add(new Shot("harbour", -91, 124, 30, -126, 16, 55));
        shots.add(new Shot("inner", 12, 113, -8, 166, 25, 56));
    }

    private static void snap(Minecraft mc, String name) throws IOException {
        System.out.println("QAB01 PHOTO " + name + " " + mc.level.dimension().location()
                + " " + mc.player.position() + " yaw=" + mc.player.getYRot() + " pitch=" + mc.player.getXRot()
                + " fov=" + mc.options.fov().get() + " HUD=" + !mc.options.hideGui);
        try (var image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
            image.writeToFile(root.resolve(name + ".png"));
        }
    }

    private static void finish(Minecraft mc) {
        finished = true;
        System.out.println("QAB01 PHOTO END " + MODE);
        mc.stop();
    }

    private static void move(ServerPlayer player, Shot shot) {
        var server = player.getServer();
        var level = server.getLevel(MODE.equals("Survey") ? MinecraftPlatform.DIMENSION : Level.OVERWORLD);
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
        player.teleportTo(level, shot.x, shot.y, shot.z, shot.yaw, shot.pitch);
        player.connection.resetPosition();
        ready = true;
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (finished || !List.of("Tidewatch", "Survey", "Run").contains(MODE)) return;
        var mc = Minecraft.getInstance();
        try {
            if (failure != null) throw failure;
            if (++ticks % 400 == 0) System.out.println("QAB01 WAIT " + ticks + " " + mc.screen + " step=" + step);
            if (ticks > 8000 || (!started && ticks > 1200)) throw new IOException("Timeout " + mc.screen);
            if (!started) {
                if (mc.getOverlay() != null || !(mc.screen instanceof TitleScreen) || !mc.isGameLoadFinished()) return;
                root = mc.gameDirectory.toPath().toRealPath();
                if (!root.getFileName().toString().startsWith("view-" + MODE)
                        || !root.getParent().endsWith("QA-B01-view")) throw new IOException("Use a disposable copy");
                started = true;
                if (MODE.equals("Tidewatch")) island();
                mc.createWorldOpenFlows().openWorld(MODE, () -> failure = new IOException("Could not load " + MODE));
                return;
            }
            // Make Minecraft's normal backup of this disposable copy on the first modded load.
            if (!backupRequested && mc.screen instanceof net.minecraft.client.gui.screens.BackupConfirmScreen prompt
                    && prompt.getTitle().getString().equals(net.minecraft.network.chat.Component
                            .translatable("selectWorld.backupQuestion.experimental").getString())) {
                String label = net.minecraft.network.chat.Component.translatable("selectWorld.backupJoinConfirmButton").getString();
                for (var widget : prompt.children()) {
                    if (widget instanceof net.minecraft.client.gui.components.Button button
                            && label.equals(button.getMessage().getString())) {
                        backupRequested = true;
                        button.onPress();
                        return;
                    }
                }
            }
            var server = mc.getSingleplayerServer();
            if (server == null || mc.level == null || mc.player == null) return;
            if (!server.getWorldData().getLevelName().equals(MODE)) throw new IOException("Wrong world");
            if (MODE.equals("Run")) { run(mc); return; }
            if (MODE.equals("Survey") && !surveyReady) return;
            if (done) {
                if (released) finish(mc);
                return;
            }
            Shot shot = shots.get(view);
            if (!submitted) {
                submitted = true;
                var id = mc.player.getUUID();
                server.execute(() -> {
                    try { move(server.getPlayerList().getPlayer(id), shot); }
                    catch (Exception ex) { failure = ex; }
                });
            }
            if (!ready || mc.screen != null || mc.getOverlay() != null) return;
            if (mc.player.distanceToSqr(shot.x, shot.y, shot.z) > 1) {
                if (++frames > 120) throw new IOException("Bad camera " + shot + " " + mc.player.position());
                return;
            }
            mc.options.hideGui = true;
            mc.options.fov().set(shot.fov);
            mc.player.setYRot(shot.yaw);
            mc.player.setXRot(shot.pitch);
            if (++frames < (view == 0 ? 100 : 32) || (!mc.levelRenderer.hasRenderedAllSections() && frames < 130)) return;
            snap(mc, shot.name);
            ready = submitted = false;
            frames = 0;
            if (++view == shots.size()) {
                if (MODE.equals("Survey")) done = true;
                else finish(mc);
            }
        } catch (Exception ex) {
            ex.printStackTrace();
            finish(mc);
        }
    }

    private static void send(Verb verb) {
        ClientBridge.send(verb, NONE, verb == Verb.SELECT_CLASS ? id("warrior") : EMPTY,
                verb == Verb.READY ? 1 : 0);
        System.out.println("QAB01 ACTION " + verb);
        next = ticks + 20;
        step++;
    }

    private static String block(Minecraft mc, int x, int y, int z) {
        var state = mc.level.getBlockState(new BlockPos(x, y, z));
        return BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString();
    }

    private static void run(Minecraft mc) throws IOException {
        var v = ClientBridge.current().orElse(null);
        if (v == null || ticks < next) return;
        var state = v.run();
        if (step < 6 && ticks % 20 == 0) System.out.println("QAB01 STATE " + step + " " + v.result()
                + " " + state.phase() + " " + mc.level.dimension().location() + " " + mc.screen);
        switch (step) {
            case 0 -> {
                if (ticks % 20 == 0 && Files.readString(root.resolve("logs/latest.log"))
                        .contains("Last Citadel lobby ready")) send(Verb.ENTER);
            }
            case 1 -> {
                if (mc.level.dimension().equals(MinecraftPlatform.TIDEWATCH) && !v.party().partyId().equals(NONE))
                    send(Verb.SELECT_CLASS);
                else if (v.result() == Result.UNAVAILABLE) { step = 0; next = ticks + 60; }
            }
            case 2 -> {
                if (v.result() != Result.OK) throw new IOException("Class " + v.result());
                send(Verb.READY);
            }
            case 3 -> {
                if (state.phase() != Phase.READY) return;
                var server = mc.getSingleplayerServer();
                var uuid = mc.player.getUUID();
                server.execute(() -> {
                    var p = server.getPlayerList().getPlayer(uuid);
                    if (p.serverLevel().dimension().equals(MinecraftPlatform.TIDEWATCH)) {
                        p.teleportTo(p.serverLevel(), .5, 90, -103.5, 180, 0);
                        p.connection.resetPosition();
                    }
                });
                next = ticks + 40;
                step++;
            }
            case 4 -> {
                if (mc.player.distanceToSqr(.5, 90, -103.5) > 16) throw new IOException("Portal " + mc.player.position());
                send(Verb.START);
            }
            case 5 -> {
                if (v.result() != Result.OK && state.phase().lobby()) throw new IOException("Start " + v.result());
                if (state.phase() != Phase.ACTIVE_NODE || state.current() != 0
                        || !mc.level.dimension().equals(MinecraftPlatform.DIMENSION) || mc.screen != null) return;
                if (++frames < 55 || (!mc.levelRenderer.hasRenderedAllSections() && frames < 140)) return;
                int turn = -1;
                for (int i = 0; i < 4; i++) {
                    var cart = Plans.rotate(new Point(19,8,42), new Point(55,48,55), i);
                    var shaft = Plans.rotate(new Point(19,8,43), new Point(55,48,55), i);
                    if (block(mc,1024+cart.x(),88,cart.z()).equals("lastcitadel:ash_tumbril")
                            && block(mc,1024+shaft.x(),88,shaft.z()).equals("lastcitadel:ash_shafts")) turn = i;
                }
                if (turn < 0 || !block(mc,1051,87,27).equals("lastcitadel:knell_sett")
                        || !block(mc,1051,86,27).equals("lastcitadel:knell_stone"))
                    throw new IOException("No customs signature at slot 1");
                System.out.println("QAB01 LIVE " + state.runId() + " " + state.phase() + " node=" + state.current()
                        + " knell_customs@" + turn + " sett+stone+tumbril+shafts OK " + state.objective().id());
                snap(mc,"live-spawn");
                mc.player.setYRot(180 + 90 * turn);
                mc.player.setXRot(-12);
                next = ticks + 18;
                step++;
            }
            case 6 -> {
                if (state.phase() != Phase.ACTIVE_NODE) throw new IOException("No active run");
                snap(mc,"live-street");
                finish(mc);
            }
        }
    }

    private static final List<RoomLease> leases = new ArrayList<>();
    private static volatile boolean done, released;
    private static final NodeType[] KINDS = { NodeType.BATTLE, NodeType.CHEST_BRONZE,
            NodeType.CHEST_SILVER, NodeType.CHEST_GOLD, NodeType.MERCHANT };

    @SubscribeEvent
    public static void survey(ServerTickEvent.Post event) {
        if (!MODE.equals("Survey") || failure != null || released) return;
        var server = event.getServer();
        if (server.isDedicatedServer() || !server.getWorldData().getLevelName().equals(MODE)
                || server.getPlayerCount() != 1) return;
        try {
            if (done) {
                for (var lease : leases) {
                    if (lease.closed()) continue;
                    lease.release();
                    lease.step();
                }
                released = leases.stream().allMatch(l -> l.closed() && l.tickets() == 0);
                return;
            }
            if (surveyReady) return;
            if (!leases.isEmpty()) {
                var last = leases.getLast();
                last.step();
                if (last.status() == Status.FAILED) throw new IOException("Placement failed");
                if (last.status() != Status.READY) return;
            }
            int i = leases.size();
            if (i == KINDS.length) {
                System.out.println("QAB01 SURVEY ready " + shots.size());
                surveyReady = true;
                return;
            }
            var world = TidewatchLobby.attach(Kingdom.manifest());
            var rules = Rules.load(server.getResourceManager());
            var origin = new Point(1024 * (i + 1), 80, 0);
            long seed = i == 0 ? 15 : 11;
            var plan = i == 0 ? Plans.dungeon(world, origin, KINDS[i], seed, rules, false)
                    : Plans.approach(world, origin, KINDS[i], seed, rules);
            System.out.println("QAB01 SURVEY " + KINDS[i] + " seed=" + seed + " rooms=" + plan.rooms().size());
            var seen = new java.util.HashSet<String>();
            for (var room : plan.rooms()) {
                String key = room.template().structure().getPath().replace("kingdom/knell_", "");
                System.out.println("QAB01 ROOM " + key + "@" + room.rotation() + " " + room.min());
                if (seen.add(key)) views(key, room);
            }
            if (seen.size() != (i == 0 ? 6 : 1)) throw new IOException("Unexpected plan " + seen);
            leases.add(new RoomLease(server.getLevel(MinecraftPlatform.DIMENSION), plan, seed));
        } catch (Exception ex) { failure = ex; }
    }

    private static void local(PlacedRoom r, String name, int x, int y, int z, float yaw, float pitch, int fov) {
        var p = r.min().plus(Plans.rotate(new Point(x,y,z), r.template().size(), r.rotation()));
        shots.add(new Shot(name, p.x()+.5, p.y(), p.z()+.5, yaw+90*r.rotation(), pitch, fov));
    }

    private static void views(String key, PlacedRoom r) {
        switch (key) {
            case "customs" -> {
                local(r,key,27,8,47,180,-13,67);
                local(r,key+"-square",29,8,37,173,-18,74);
            }
            case "scales" -> {
                local(r,key,26,8,42,182,-14,70);
                local(r,key+"-square",21,8,30,197,-16,74);
            }
            case "spillway" -> {
                local(r,key,3,8,27,-87,-13,70);
                local(r,key+"-mill",13,8,14,-94,-18,74);
                local(r,key+"-rise",39,12,27,90,7,70);
            }
            case "glass" -> {
                local(r,key,12,8,27,-90,-19,70);
                local(r,key+"-square",27,8,39,180,-16,76);
            }
            case "dyers" -> {
                local(r,key,27,8,11,2,-15,69);
                local(r,key+"-square",22,8,23,-29,-17,75);
            }
            case "belfry" -> {
                local(r,key,47,8,27,90,-21,71);
                local(r,key+"-square",41,8,30,100,-23,77);
                local(r,key+"-rift",39,12,26,90,21,74);
            }
            case "mint", "assay", "regalia", "keel" -> {
                local(r,key+"-gate",27,8,47,180,-7,74);
                local(r,key,27,8,38,180,-17,76);
                local(r,key+"-stairs",23,8,22,203,-13,72);
                int y = switch (key) { case "regalia" -> 12; case "assay" -> 11; default -> 10; };
                local(r,key+"-return",27,y,14,0,-6,77);
            }
            default -> throw new IllegalArgumentException(key);
        }
        for (var d : r.template().doors()) {
            var a = d.at();
            var out = Plans.outward(d.face());
            local(r,key+"-"+d.face().name().toLowerCase(java.util.Locale.ROOT),
                    a.x()-out.x()*7,a.y(),a.z()-out.z()*7,
                    (float)Math.toDegrees(Math.atan2(-out.x(),out.z())), -6, 70);
        }
    }
}
