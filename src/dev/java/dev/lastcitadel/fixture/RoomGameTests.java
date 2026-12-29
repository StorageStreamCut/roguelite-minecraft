package dev.lastcitadel.fixture;

import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.instance.RoomLease;
import dev.lastcitadel.core.instance.RoomPlacement;
import dev.lastcitadel.core.run.Platform.Status;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.WorldContentManifest.*;

@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public final class RoomGameTests {
    private RoomGameTests() {}

    private static Rules rules(ServerLevel level) {
        if (!(level.getServer() instanceof GameTestServer))
            throw new IllegalStateException("Use an isolated runGameTestServer for placement tests");
        try { return Rules.load(level.getServer().getResourceManager()); }
        catch (IOException e) { throw new IllegalStateException(e); }
    }

    @GameTest(template = "fixture/empty", timeoutTicks = 12000)
    public static void hundredPhysicalDungeons(GameTestHelper helper) {
        var level = helper.getLevel();
        var config = rules(level);
        var world = Fixtures.manifest();
        var lobby = Plans.lobby(world, new Point(192, 100, 0));
        var neighbor = new RoomLease(level, lobby, 539);
        var origin = new Point(432, 100, 0);
        helper.onEachTick(new Runnable() {
            private int seed;
            private Plans.Plan plan;
            private RoomLease lease;
            private boolean cleanup;

            @Override public void run() {
                neighbor.step();
                helper.assertFalse(neighbor.status() == Status.FAILED, "Invalid lobby");
                if (seed == 100) {
                    neighbor.release();
                    if (neighbor.closed()) {
                        helper.assertTrue(neighbor.tickets() == 0, "Lobby tickets retained");
                        helper.succeed();
                    }
                    return;
                }
                if (neighbor.status() != Status.READY) return;
                helper.assertTrue(neighbor.safe(RoomPlacement.pos(lobby.spawn())), "Neighbor was touched");
                if (lease == null) {
                    plan = Plans.dungeon(world, origin, Contract.NodeType.BATTLE, seed, config, false);
                    lease = new RoomLease(level, plan, seed);
                    cleanup = false;
                }
                for (int batch = 0; batch < 4; batch++) lease.step();
                helper.assertFalse(lease.status() == Status.FAILED, "Placement failed for " + seed);
                if (lease.closed()) {
                    helper.assertTrue(lease.tickets() == 0, "Retained tickets for " + seed);
                    for (var room : plan.rooms()) {
                        var box = Plans.bounds(room);
                        for (var p : BlockPos.betweenClosed(RoomPlacement.pos(box.min()),
                                RoomPlacement.pos(box.max()).offset(-1, -1, -1)))
                            helper.assertTrue(level.isEmptyBlock(p), "Block leaked from " + seed);
                    }
                    lease = null;
                    seed++;
                } else if (lease.status() == Status.READY && !cleanup) {
                    helper.assertTrue(lease.tickets() > 0 && !lease.contains(RoomPlacement.pos(lobby.spawn())),
                            "No ticket or wrong owner");
                    for (var room : plan.rooms()) {
                        for (var d : room.template().doors())
                            helper.assertTrue(lease.safe(RoomPlacement.pos(Plans.door(room, d).at())), "Socket blocked");
                        for (var m : room.markers())
                            helper.assertTrue(lease.safe(RoomPlacement.pos(m.at())), "Marker blocked");
                    }
                    cleanup = true;
                    lease.release();
                    lease.release();
                }
            }
        });
    }

    @GameTest(template = "fixture/empty", timeoutTicks = 12000)
    public static void rejectEmbeddedSpawnAndReleasePartialPlacement(GameTestHelper helper) {
        var level = helper.getLevel();
        var config = rules(level);
        var world = Fixtures.manifest();
        var original = Fixtures.room(Role.START);
        var invalid = new RoomTemplate(original.structure(), Role.START, original.size(), original.doors(),
                List.of(new Marker(MarkerType.SPAWN, new Point(1, 1, 0), "")), original.tags());
        var rooms = new ArrayList<>(world.rooms());
        rooms.removeIf(r -> r.role() == Role.START);
        rooms.add(invalid);
        var bad = new WorldContentManifest(Contract.SCHEMA, Contract.KINGDOM, world.lobby(), rooms);
        var plan = Plans.dungeon(bad, new Point(640, 100, 0), Contract.NodeType.BATTLE, 42, config, true);
        var lease = new RoomLease(level, plan, 42);
        helper.onEachTick(() -> {
            lease.step();
            helper.assertFalse(lease.status() == Status.READY, "Spawn in wall accepted");
            if (lease.status() == Status.FAILED) lease.release();
            if (lease.closed()) {
                helper.assertTrue(lease.tickets() == 0 && level.isEmptyBlock(RoomPlacement.pos(plan.spawn())),
                        "Failed lease was not cleaned");
                helper.succeed();
            }
        });
    }
}
