package dev.lastcitadel.gameplay;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.MinecraftPlatform;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.instance.RoomLease;
import dev.lastcitadel.core.run.Platform.Status;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Path;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/** Optional, dev-only. One lease step per real tick in a disposable, empty local server. */
@EventBusSubscriber(modid = Contract.MOD_ID)
public final class MapTiming {
    private static final int[] SEEDS = {2, 10};
    private static RoomLease lease;
    private static Rules rules;
    private static int index, firstTick;
    private static long start;
    private static boolean releasing;

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post event) {
        if (!Boolean.getBoolean("lastcitadel.mapTiming")) return;
        var server = event.getServer();
        if (!server.isDedicatedServer() || !"127.0.0.1".equals(server.getLocalIp())
                || !server.getWorldPath(LevelResource.ROOT).toAbsolutePath().normalize()
                        .equals(Path.of("QA_B01_Timing").toAbsolutePath().normalize())) return;
        if (server.getPlayerCount() != 0) throw new IllegalStateException("Expected an empty dev server");
        if (server.getTickCount() < 200) return;
        if (index == SEEDS.length) {
            System.out.println("QAB01 TIMING PASS, both leases released");
            server.halt(false);
            return;
        }
        if (lease == null) {
            if (rules == null) {
                try { rules = Rules.load(server.getResourceManager()); }
                catch (IOException e) { throw new UncheckedIOException(e); }
            }
            var world = TidewatchLobby.attach(Kingdom.manifest());
            var plan = Plans.dungeon(world, new Point(1024, 80, 0), NodeType.BATTLE, SEEDS[index], rules, false);
            var level = server.getLevel(MinecraftPlatform.DIMENSION);
            firstTick = server.getTickCount();
            start = System.nanoTime();
            lease = new RoomLease(level, plan, SEEDS[index]);
            releasing = false;
            System.out.println("QAB01 TIMING " + level.dimension().location()
                    + " seed=" + SEEDS[index] + " rooms=" + plan.rooms().size() + " spawn=" + plan.spawn());
        }
        lease.step();
        if (releasing) {
            if (lease.closed()) {
                if (lease.tickets() != 0) throw new IllegalStateException("Ticket leak");
                lease = null;
                index++;
            }
            return;
        }
        int elapsed = server.getTickCount() - firstTick + 1;
        if (lease.status() == Status.FAILED || elapsed >= rules.prepareTimeout())
            throw new IllegalStateException("Placement failed, seed=" + SEEDS[index] + ", ticks=" + elapsed);
        if (lease.status() == Status.READY) {
            System.out.println("QAB01 TIMING READY seed=" + SEEDS[index] + " ticks=" + elapsed
                    + "/" + rules.prepareTimeout() + " wallMs=" + (System.nanoTime() - start) / 1000000
                    + " chunks=" + lease.tickets());
            releasing = true;
            lease.release();
        }
    }
}
