package dev.lastcitadel.core.instance;

import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.run.Platform.Status;
import dev.lastcitadel.fixture.Fixtures;
import java.io.IOException;
import java.util.UUID;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.core.instance.RoomPlacement.pos;

@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public final class ArenaObjectGameTests {
    private ArenaObjectGameTests() {}

    @GameTest(template = "fixture/empty", timeoutTicks = 4000)
    @SuppressWarnings("removal")
    public static void onlyCurrentGenerationCanUseGate(GameTestHelper helper) throws IOException {
        var level = helper.getLevel();
        if (!(level.getServer() instanceof GameTestServer)) throw new IllegalStateException("Use runGameTestServer");
        var rules = Rules.load(level.getServer().getResourceManager());
        var plan = Plans.dungeon(Fixtures.manifest(), AreaLedger.origin(29),
                Contract.NodeType.MERCHANT, 539, rules, true);
        var lease = new RoomLease(level, plan, 539);
        var run = UUID.randomUUID();
        var objects = new ArenaObjects(level, lease, new ArenaObjects.Address(run, 1));
        var next = new ArenaObjects(level, lease, new ArenaObjects.Address(run, 2));
        helper.onEachTick(new Runnable() {
            private boolean tested;
            @Override public void run() {
                lease.step();
                if (lease.closed()) { helper.succeed(); return; }
                helper.assertFalse(lease.status() == Status.FAILED, "Invalid market");
                if (tested || lease.status() != Status.READY) return;
                tested = true;
                var p = helper.makeMockServerPlayerInLevel();
                try {
                    var spawn = Vec3.atBottomCenterOf(pos(plan.spawn()));
                    p.teleportTo(spawn.x, spawn.y, spawn.z);
                    var box = new AABB(pos(plan.spawn())).inflate(12);
                    objects.open(plan.markers());
                    var merchant = level.getEntitiesOfClass(Interaction.class, box).getFirst();
                    helper.assertTrue(objects.clicked(p, merchant).orElseThrow().type() == MarkerType.MERCHANT,
                            "Incorrect marker or missing physical interaction");
                    helper.assertFalse(objects.near(p, MarkerType.PORTAL), "Activated template exit before completion");
                    helper.assertFalse(objects.bind(p), "Player bound as a disposable entity");
                    var pig = EntityType.PIG.create(level);
                    pig.setPos(spawn.add(80, 0, 0));
                    helper.assertFalse(objects.bind(pig), "Bound an entity outside this arena");
                    pig.setPos(spawn);
                    helper.assertTrue(objects.bind(pig) && level.addFreshEntity(pig), "Spawn path for B");
                    helper.assertTrue(objects.present(pig.getUUID()) && ArenaObjects.tagged(pig), "Ownership lost");
                    helper.assertTrue(pig.saveWithoutId(new CompoundTag()).getCompound("NeoForgeData")
                            .contains("lastcitadel:arena_object"), "Orphan tag not saved");
                    helper.assertFalse(next.bind(pig) || next.owns(pig) || next.clicked(p, merchant).isPresent(),
                            "Object transferred between generations");
                    objects.clearStations();
                    helper.assertTrue(merchant.isRemoved() && !pig.isRemoved(), "Station cleanup affected gameplay");
                    objects.portal(p);
                    objects.portal(p);
                    var gates = level.getEntitiesOfClass(Interaction.class, box);
                    helper.assertTrue(gates.size() == 1 && objects.near(p, MarkerType.PORTAL), "Duplicate/missing portal");
                    var gate = gates.getFirst();
                    helper.assertTrue(objects.clicked(p, gate).orElseThrow().type() == MarkerType.PORTAL, "Portal click");
                    p.teleportTo(spawn.x + 15, spawn.y, spawn.z);
                    helper.assertTrue(objects.clicked(p, gate).isEmpty(), "Remote click");
                    next.open(plan.markers());
                    objects.close();
                    objects.close();
                    helper.assertTrue(gate.isRemoved() && pig.isRemoved() && !objects.owns(gate), "Stale portal or mob");
                    helper.assertTrue(level.getEntitiesOfClass(Interaction.class, box).size() == 1,
                            "Cleanup removed another generation");
                } finally {
                    next.close();
                    objects.close();
                    p.server.getPlayerList().remove(p);
                    lease.release();
                }
            }
        });
    }
}
