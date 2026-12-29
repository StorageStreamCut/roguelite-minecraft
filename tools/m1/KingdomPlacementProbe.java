package dev.lastcitadel.gameplay;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.instance.RoomLease;
import dev.lastcitadel.core.run.Platform.Status;
import java.io.IOException;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestServer;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.WorldContentManifest.*;
import static dev.lastcitadel.core.instance.RoomPlacement.pos;

/** Only compiled in the A+B checkout. Real NBT, real chunk tickets, no production hooks. */
@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public final class KingdomPlacementProbe {
    private record Sample(Plans.Plan plan, long seed) {}

    @GameTest(template="fixture/empty", timeoutTicks=36000)
    public static void kingdomPlacement(GameTestHelper helper) throws IOException {
        var level = helper.getLevel();
        if (!(level.getServer() instanceof GameTestServer)) throw new IllegalStateException("GameTestServer only");
        var rules = Rules.load(level.getServer().getResourceManager());
        var world = Kingdom.manifest();
        var origin = new Point(-512,128,0);
        var samples = new ArrayDeque<Sample>();
        var modes = new HashSet<Class<?>>();
        samples.add(new Sample(Plans.lobby(world, origin),539));
        for (long seed=0; seed<100; seed++) {
            var p = Plans.dungeon(world,origin,NodeType.BATTLE,seed,rules,false);
            helper.assertTrue(p.equals(Plans.dungeon(world,origin,NodeType.BATTLE,seed,rules,false)), "Unstable plan");
            modes.add(Dungeon.select(seed,p.rooms().size()).getClass());
            samples.add(new Sample(p,seed));
        }
        for (var type : NodeType.values()) {
            if (type==NodeType.BATTLE) continue;
            var seen = new HashSet<RoomTemplate>();
            for (int seed=0; seed<100; seed++) {
                var p = Plans.dungeon(world,origin,type,seed,rules,false);
                var last = p.rooms().getLast().template();
                if (type.chest()) helper.assertTrue(last.tags().contains(type.name().toLowerCase(Locale.ROOT)), "Chest tier");
                if (seen.add(last)) samples.add(new Sample(p,seed));
            }
        }
        for (var type : List.of(NodeType.BATTLE,NodeType.MERCHANT,NodeType.FINAL_BOSS,NodeType.MINIBOSS)) {
            var plan = Plans.dungeon(world,origin,type,539,rules,true);
            helper.assertTrue(plan.rooms().size()==(type.combat()?3:1), "M1 length");
            samples.add(new Sample(plan,539));
        }
        var rotations = new TreeSet<Integer>();
        var templates = new HashSet<RoomTemplate>();
        int total = samples.size();
        helper.onEachTick(new Runnable() {
            private RoomLease lease;
            private boolean releasing;
            @Override public void run() {
                if (samples.isEmpty()) {
                    helper.assertTrue(templates.containsAll(world.rooms()) && templates.contains(world.lobby()), "Room skipped");
                    helper.assertTrue(rotations.size()==4 && modes.size()==4, "Missing rotation or objective");
                    LogUtils.getLogger().info("LC_KINGDOM PASS plans={} templates={} rotations={} modes={}",
                            total,templates.size(),rotations,modes.size());
                    helper.succeed();
                    return;
                }
                Sample sample = samples.getFirst();
                if (lease==null) {
                    lease = new RoomLease(level,sample.plan(),sample.seed());
                    releasing = false;
                }
                for (int i=0;i<6;i++) lease.step();
                helper.assertFalse(lease.status()==Status.FAILED, "Placement rejected at seed " + sample.seed());
                if (lease.closed()) {
                    helper.assertTrue(lease.tickets()==0, "Tickets leaked");
                    for (var r : sample.plan().rooms()) {
                        var box = Plans.bounds(r);
                        for (var p : BlockPos.betweenClosed(pos(box.min()),pos(box.max()).offset(-1,-1,-1)))
                            if (!level.isEmptyBlock(p)) helper.fail("Block left behind " + p);
                    }
                    samples.removeFirst();
                    lease = null;
                } else if (lease.status()==Status.READY && !releasing) {
                    for (var r : sample.plan().rooms()) {
                        rotations.add(r.rotation());
                        templates.add(r.template());
                        for (var d : r.template().doors())
                            helper.assertTrue(lease.safe(pos(Plans.door(r,d).at())), "Blocked door");
                        for (var m : r.markers()) {
                            var at = pos(m.at());
                            helper.assertTrue(lease.safe(at), "Unsafe marker " + m);
                            if (m.type()==MarkerType.ENEMY || m.type()==MarkerType.SOUL || m.type()==MarkerType.OBJECTIVE)
                                helper.assertTrue(level.getBlockState(at.below()).isSolidRender(level,at.below()), "Invalid mob floor");
                        }
                    }
                    releasing = true;
                    lease.release();
                }
            }
        });
    }
}
