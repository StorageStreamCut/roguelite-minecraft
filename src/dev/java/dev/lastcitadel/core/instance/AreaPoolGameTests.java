package dev.lastcitadel.core.instance;

import dev.lastcitadel.api.Contract;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.run.Platform.Status;
import dev.lastcitadel.fixture.Fixtures;
import java.io.IOException;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.nbt.CompoundTag;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.NodeType.*;

@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public final class AreaPoolGameTests {
    private AreaPoolGameTests() {}

    @GameTest(template = "fixture/empty", timeoutTicks = 12000)
    public static void recoverOnlyInterruptedRooms(GameTestHelper helper) throws IOException {
        var level = helper.getLevel();
        if (!(level.getServer() instanceof GameTestServer)) throw new IllegalStateException("Use runGameTestServer");
        var rules = Rules.load(level.getServer().getResourceManager());
        var world = Fixtures.manifest();
        var original = new AreaLedger();
        var first = new AreaPool(level, rules, original);
        var a = first.dungeon(world, BATTLE, 42, true).orElseThrow();
        var b = first.dungeon(world, MERCHANT, 539, true).orElseThrow();
        var spawnA = RoomPlacement.pos(a.plan().spawn());
        var spawnB = RoomPlacement.pos(b.plan().spawn());
        helper.onEachTick(new Runnable() {
            private AreaPool restarted;
            private AreaLedger loaded;
            private AreaPool.Area replacement;

            @Override public void run() {
                if (restarted == null) {
                    first.tick();
                    if (a.lease().status() != Status.READY || b.lease().status() != Status.READY) return;
                    helper.assertTrue(a.lease().safe(spawnA) && b.lease().safe(spawnB), "Missing initial areas");
                    first.stop();
                    helper.assertTrue(a.lease().tickets() + b.lease().tickets() == 0, "Tickets survived stop");
                    loaded = AreaLedger.decode(original.save(new CompoundTag(), null));
                    restarted = new AreaPool(level, rules, loaded);
                    replacement = restarted.dungeon(world, FINAL_BOSS, 47, true).orElseThrow();
                    helper.assertTrue(replacement.slot() != a.slot() && replacement.slot() != b.slot(),
                            "Reused a slot before cleanup");
                    return;
                }
                restarted.tick();
                if (loaded.entries().containsKey(a.slot()) || loaded.entries().containsKey(b.slot())) return;
                if (replacement.lease().status() != Status.READY) return;
                if (loaded.entries().isEmpty()) {
                    helper.assertTrue(replacement.lease().closed(), "Unfinished cleanup lost from ledger");
                    restarted.stop();
                    helper.succeed();
                    return;
                }
                if (!replacement.lease().working()) {
                    helper.assertTrue(level.isEmptyBlock(spawnA.below()) && level.isEmptyBlock(spawnB.below()),
                            "Unclaimed blocks after recovery");
                    helper.assertTrue(replacement.lease().safe(RoomPlacement.pos(replacement.plan().spawn())),
                            "Recovery affected new area");
                    restarted.release(replacement);
                }
            }
        });
    }
}
