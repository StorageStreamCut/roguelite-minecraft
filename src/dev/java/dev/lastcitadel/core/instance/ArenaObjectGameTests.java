package dev.lastcitadel.core.instance;

import dev.lastcitadel.StationFocus;
import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.run.Platform.Status;
import dev.lastcitadel.fixture.Fixtures;
import io.netty.channel.embedded.EmbeddedChannel;
import java.io.IOException;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundPlayerPositionPacket;
import net.minecraft.network.protocol.game.ServerboundAcceptTeleportationPacket;
import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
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

    @GameTest(template = "fixture/empty")
    @SuppressWarnings("removal")
    public static void firstStepInNewArenaBeforeNextTick(GameTestHelper helper) {
        var p = helper.makeMockServerPlayerInLevel();
        try {
            var listener = p.connection;
            listener.tick(); // Establish the movement baseline at the old location.
            var point = Vec3.atBottomCenterOf(helper.absolutePos(new BlockPos(1, 32, 1)));
            helper.assertTrue(p.distanceToSqr(point) > 100, "Need a long transfer");
            helper.assertTrue(MinecraftPlatform.teleport(p, helper.getLevel(), point, 0), "Transfer failed");
            var channel = (EmbeddedChannel) listener.getConnection().channel();
            channel.runPendingTasks();
            var teleport = channel.outboundMessages().stream().filter(ClientboundPlayerPositionPacket.class::isInstance)
                    .map(ClientboundPlayerPositionPacket.class::cast).reduce((a, b) -> b).orElseThrow();
            listener.handleAcceptTeleportPacket(new ServerboundAcceptTeleportationPacket(teleport.getId()));
            // The acknowledgement and a normal first step may arrive before the next connection tick.
            var step = point.add(.08, 0, 0);
            listener.handleMovePlayer(new ServerboundMovePlayerPacket.Pos(step.x, step.y, step.z, false));
            helper.assertTrue(p.position().distanceToSqr(step) < .000001, "First step was rubber-banded");
        } finally {
            p.server.getPlayerList().remove(p);
        }
        helper.succeed();
    }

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
                var ally = helper.makeMockServerPlayerInLevel();
                try {
                    var spawn = Vec3.atBottomCenterOf(pos(plan.spawn()));
                    p.teleportTo(spawn.x, spawn.y, spawn.z);
                    var box = new AABB(pos(plan.spawn())).inflate(12);
                    objects.open(plan.markers());
                    var merchant = level.getEntitiesOfClass(Interaction.class, box).getFirst();
                    helper.assertTrue(StationFocus.MERCHANT.matches(merchant),
                            "Merchant cannot be located without a floating sign");
                    helper.assertTrue(level.getEntitiesOfClass(net.minecraft.world.entity.Display.TextDisplay.class,
                            merchant.getBoundingBox().inflate(.2, 1, .2)).isEmpty(), "Duplicate merchant label");
                    helper.assertTrue(objects.clicked(p, merchant).orElseThrow().type() == MarkerType.MERCHANT,
                            "Incorrect marker or missing physical interaction");
                    var counter = merchant.blockPosition();
                    var side = net.minecraft.core.Direction.Plane.HORIZONTAL.stream()
                            .filter(d -> lease.safe(counter.relative(d)) && lease.safe(counter.relative(d, 2))
                                    && lease.safe(counter.relative(d, 3))).findFirst().orElseThrow();
                    var stand = Vec3.atBottomCenterOf(counter.relative(side, 3));
                    p.teleportTo(stand.x, stand.y, stand.z);
                    helper.assertTrue(objects.near(p, MarkerType.MERCHANT), "Clear counter hidden");
                    var screen = counter.relative(side).above();
                    var air = level.getBlockState(screen);
                    try {
                        level.setBlockAndUpdate(screen, net.minecraft.world.level.block.Blocks.STONE.defaultBlockState());
                        helper.assertFalse(objects.near(p, MarkerType.MERCHANT) || objects.clicked(p, merchant).isPresent(),
                                "A gap at floor level should not allow a trade through stone");
                    } finally {
                        level.setBlockAndUpdate(screen, air);
                    }
                    helper.assertTrue(objects.near(p, MarkerType.MERCHANT), "Counter did not reopen");
                    p.teleportTo(spawn.x, spawn.y, spawn.z);
                    helper.assertFalse(objects.near(p, MarkerType.PORTAL), "Activated template exit before completion");
                    objects.marketExit(pos(plan.spawn()));
                    var exit = level.getEntitiesOfClass(Interaction.class, box,
                            StationFocus.ROUTE::matches).getFirst();
                    helper.assertTrue(level.getEntitiesOfClass(net.minecraft.world.entity.Display.TextDisplay.class,
                            box).isEmpty(), "Market or route label obscures a model");
                    helper.assertTrue(exit.distanceToSqr(merchant) >= 1 && objects.clicked(p, merchant).isPresent()
                            && objects.clicked(p, exit).orElseThrow().type() == MarkerType.PORTAL,
                            "Counter and route require independent, reachable targets");
                    helper.assertTrue(next.clicked(p, exit).isEmpty(), "Other generation accepted the route gate");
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
                    objects.beginRouting();
                    helper.assertTrue(merchant.isRemoved() && !pig.isRemoved() && !exit.isRemoved(),
                            "Route handover removed the active gate or a gameplay object");
                    objects.clearStations();
                    helper.assertTrue(exit.isRemoved(), "Merchant exit survived cleanup");
                    objects.portal(p);
                    objects.portal(p);
                    var gates = level.getEntitiesOfClass(Interaction.class, box);
                    helper.assertTrue(gates.size() == 1 && objects.near(p, MarkerType.PORTAL), "Duplicate/missing portal");
                    var gate = gates.getFirst();
                    helper.assertTrue(objects.clicked(p, gate).orElseThrow().type() == MarkerType.PORTAL, "Portal click");
                    helper.assertTrue(StationFocus.ROUTE.matches(gate)
                            && level.getEntitiesOfClass(net.minecraft.world.entity.Display.TextDisplay.class, box).isEmpty(),
                            "Ordinary route needs a marked target without a sign");
                    // The last enemy can die while knockback still holds the player in the air.
                    objects.clearStations();
                    p.teleportTo(spawn.x, spawn.y + 2.25, spawn.z);
                    objects.portal(p);
                    var airborneGate = level.getEntitiesOfClass(Interaction.class, box).getFirst();
                    helper.assertTrue(lease.safe(airborneGate.blockPosition()) && objects.near(p, MarkerType.PORTAL),
                            "No visible gate under airborne player");
                    p.teleportTo(spawn.x, spawn.y, spawn.z);
                    helper.assertTrue(objects.clicked(p, airborneGate).isPresent(), "Gate unusable after landing");
                    ally.teleportTo(spawn.x, spawn.y, spawn.z);
                    helper.assertTrue(objects.portal(ally) && objects.clicked(ally, airborneGate).isPresent(),
                            "Nearby players could not share a gate");
                    // No floor within reach. Reuse the partner's gate after returning to the entry.
                    p.teleportTo(spawn.x, spawn.y + 16, spawn.z);
                    p.setDeltaMovement(0, -1, 0);
                    p.fallDistance = 14;
                    helper.assertFalse(objects.portal(p), "Unexpected landing far above the room");
                    helper.assertFalse(objects.ensurePortal(p, () -> false), "Ignored failed transfer");
                    helper.assertTrue(objects.ensurePortal(p, () -> MinecraftPlatform.teleport(p, level, spawn, 0)),
                            "No gate after emergency return");
                    helper.assertTrue(p.position().distanceToSqr(spawn) < .01 && p.fallDistance == 0
                            && p.getDeltaMovement().equals(Vec3.ZERO), "Unsafe landing at entry");
                    helper.assertTrue(objects.clicked(p, airborneGate).isPresent()
                            && objects.clicked(ally, airborneGate).isPresent()
                            && level.getEntitiesOfClass(Interaction.class, box).size() == 1, "Lost shared entry gate");
                    var origin = pos(plan.spawn());
                    var far = BlockPos.betweenClosedStream(origin.offset(-8, 0, -8), origin.offset(8, 0, 8))
                            .filter(lease::safe).filter(b -> airborneGate.distanceToSqr(Vec3.atBottomCenterOf(b)) > 21)
                            .map(BlockPos::immutable).findFirst().orElseThrow();
                    p.teleportTo(far.getX() + .5, far.getY(), far.getZ() + .5);
                    helper.assertTrue(objects.portal(p) && objects.near(p, MarkerType.PORTAL), "No gate after rejoin");
                    helper.assertTrue(objects.clicked(ally, airborneGate).isPresent()
                            && level.getEntitiesOfClass(Interaction.class, box).size() == 2, "Lost the partner's gate");
                    ally.teleportTo(p.getX(), p.getY(), p.getZ());
                    helper.assertTrue(objects.portal(ally), "Could not regroup");
                    helper.assertTrue(airborneGate.isRemoved() && level.getEntitiesOfClass(Interaction.class, box).size() == 1,
                            "Old gate accumulated after rejoin");
                    var current = level.getEntitiesOfClass(Interaction.class, box).getFirst();
                    p.teleportTo(spawn.x + 15, spawn.y, spawn.z);
                    helper.assertTrue(objects.clicked(p, current).isEmpty(), "Remote click");
                    next.open(plan.markers());
                    objects.close();
                    objects.close();
                    helper.assertTrue(gate.isRemoved() && current.isRemoved() && pig.isRemoved() && !objects.owns(current),
                            "Stale portal or mob");
                    helper.assertTrue(level.getEntitiesOfClass(Interaction.class, box).size() == 1,
                            "Cleanup removed another generation");
                } finally {
                    next.close();
                    objects.close();
                    p.server.getPlayerList().remove(p);
                    ally.server.getPlayerList().remove(ally);
                    lease.release();
                }
            }
        });
    }
}
