package dev.lastcitadel.gameplay;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.api.WorldContentManifest.*;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.instance.RoomLease;
import dev.lastcitadel.core.instance.RoomPlacement;
import dev.lastcitadel.core.run.Platform.Status;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.List;
import java.util.Set;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/** Dev-only, isolated in a fresh GameTest world. No player or campaign simulation. */
@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public final class MapExportTests {
    private static final Point ORIGIN = new Point(1024, 80, 0);
    private record Case(int seed, Plans.Plan plan) {}
    private record Court(NodeType kind, String name, int guards) {}
    private static final List<Court> COURTS = List.of(
            new Court(NodeType.CHEST_BRONZE, "mint", 4), new Court(NodeType.CHEST_SILVER, "assay", 6),
            new Court(NodeType.CHEST_GOLD, "regalia", 8), new Court(NodeType.MERCHANT, "keel", 5));

    private static String key(PlacedRoom room) {
        return room.template().structure().getPath().substring("kingdom/".length());
    }

    private static boolean authored(PlacedRoom room) {
        return key(room).startsWith("knell_");
    }

    private static List<String> turns(Plans.Plan plan) {
        return plan.rooms().stream().map(r -> key(r) + "@" + r.rotation()).toList();
    }

    private static void require(boolean ok, String why) {
        if (!ok) throw new IllegalStateException(why);
    }

    private static boolean joins(PlacedRoom a, PlacedRoom b) {
        for (Door first : a.template().doors()) for (Door second : b.template().doors()) {
            Door exit = Plans.door(a, first);
            Door entry = Plans.door(b, second);
            if ((exit.face().ordinal() + 2) % 4 == entry.face().ordinal()
                    && exit.socket().equals(entry.socket())
                    && exit.at().plus(Plans.outward(exit.face())).equals(entry.at())) return true;
        }
        return false;
    }

    private static List<Case> cases(WorldContentManifest world, Rules rules) {
        Plans.validate(world);
        require(world.rooms().size() == 19 && rules.minRooms() == 4 && rules.maxRooms() == 7, "Wrong release");
        var selected = new ArrayList<Case>();
        var seen = new HashSet<String>();
        var lengths = new HashSet<Integer>();
        var slopes = new HashSet<Integer>();
        int joins = 0;
        for (int seed = 0; seed < 2048; seed++) {
            var plan = Plans.dungeon(world, ORIGIN, NodeType.BATTLE, seed, rules, false);
            var rooms = plan.rooms();
            boolean extra = lengths.add(rooms.size());
            require(key(rooms.getFirst()).equals("knell_customs") && key(rooms.getLast()).equals("knell_belfry"), "Wrong ends");
            for (int i = 0; i < rooms.size(); i++) {
                var r = rooms.get(i);
                require(r.template().structure().toString().startsWith("lastcitadel:kingdom/knell_"), "Legacy room");
                require(r.template().size().equals(new Point(55, 48, 55)), "Wrong size");
                for (int j = 0; j < i; j++)
                    require(!Plans.bounds(rooms.get(j)).overlaps(Plans.bounds(r)), "Overlapping plan");
                if (i == 0) continue;
                var prev = rooms.get(i - 1);
                require(joins(prev, r), "Socket mismatch seed " + seed);
                joins++;
                extra |= slopes.add(r.min().y() - prev.min().y());
            }
            if (seen.addAll(turns(plan)) || extra) {
                require(plan.equals(Plans.dungeon(world, ORIGIN, NodeType.BATTLE, seed, rules, false)), "Seed drift");
                selected.add(new Case(seed, plan));
            }
        }
        require(seen.size() == 24 && slopes.equals(Set.of(-4, 0, 4))
                && lengths.equals(Set.of(4, 5, 6, 7)), "Incomplete procedural coverage " + seen);
        System.out.println("QAB01 PLANS seeds=2048 joins=" + joins + " turns=" + seen.size()
                + " slopes=" + slopes + " lengths=" + lengths + " samples=" + selected.size());
        for (var c : COURTS) {
            var rotations = new HashSet<Integer>();
            for (int seed = 0; seed < 100 && rotations.size() < 4; seed++) {
                var plan = Plans.approach(world, ORIGIN, c.kind(), seed, rules);
                var room = plan.rooms().getFirst();
                require(plan.rooms().size() == 1 && key(room).equals("knell_" + c.name()), "Wrong approach " + c.name());
                require(room.markers().stream().filter(m -> m.type() == MarkerType.ENEMY
                        && !m.tag().equals("reserve")).count() == c.guards(), "Guard drift");
                if (rotations.add(room.rotation())) selected.add(new Case(seed, plan));
            }
            require(rotations.size() == 4, "Missing approach turn");
        }
        // Old end rooms still join the new streets in MINIBOSS and FINAL_BOSS.
        // The socket plane is world Y, despite different local floor heights.
        var remaining = Map.of(NodeType.MINIBOSS, Set.of("lists", "rampart"),
                NodeType.FINAL_BOSS, Set.of("throne", "coronation"), NodeType.REST, Set.of("spring", "hearth"),
                NodeType.EVENT, Set.of("tribunal", "archive", "eclipse"));
        int mixed = 0;
        for (var kind : List.of(NodeType.MINIBOSS, NodeType.FINAL_BOSS, NodeType.REST, NodeType.EVENT)) {
            var ends = new HashSet<String>();
            for (int seed = 0; seed < 512; seed++) {
                var plan = Plans.dungeon(world, ORIGIN, kind, seed, rules, false);
                var rooms = plan.rooms();
                var end = rooms.getLast();
                require(remaining.get(kind).contains(key(end)), "Unexpected end " + key(end));
                if (kind.combat()) {
                    require(rooms.size() >= 4 && rooms.size() <= 7 && key(rooms.getFirst()).equals("knell_customs"),
                            "Unexpected boss approach");
                    for (int i = 1; i < rooms.size(); i++) {
                        require(authored(rooms.get(i - 1)) && joins(rooms.get(i - 1), rooms.get(i)),
                                "Mixed plan gap " + kind + " seed " + seed);
                        for (int j = 0; j < i; j++)
                            require(!Plans.bounds(rooms.get(j)).overlaps(Plans.bounds(rooms.get(i))), "Overlap");
                    }
                    mixed++;
                } else require(rooms.size() == 1, "Expected single scene " + kind);
                if (ends.add(key(end) + "@" + end.rotation())) selected.add(new Case(seed, plan));
            }
            require(ends.size() == 4 * remaining.get(kind).size(), "Missing rotation " + kind);
        }
        System.out.println("QAB01 COMPAT mixed=" + mixed + " single=1024 totalSamples=" + selected.size());
        return selected;
    }

    private record Sample(Point at, BlockState state) {}

    private static List<Sample> samples(ServerLevel level, RoomTemplate template) {
        String path = "/data/lastcitadel/structure/" + template.structure().getPath() + ".nbt";
        try (var stream = MapExportTests.class.getResourceAsStream(path)) {
            var raw = NbtIo.readCompressed(java.util.Objects.requireNonNull(stream, path),
                    NbtAccounter.create(32L << 20));
            var palette = raw.getList("palette", Tag.TAG_COMPOUND);
            var custom = new HashMap<Integer, BlockState>();
            var lookup = level.registryAccess().lookupOrThrow(Registries.BLOCK);
            for (int i = 0; i < palette.size(); i++) {
                var tag = palette.getCompound(i);
                if (!tag.getString("Name").startsWith("lastcitadel:")) continue;
                var state = NbtUtils.readBlockState(lookup, tag);
                require(!state.isAir(), "Unregistered " + tag.getString("Name"));
                custom.put(i, state);
            }
            var result = new ArrayList<Sample>();
            var blocks = raw.getList("blocks", Tag.TAG_COMPOUND);
            for (int i = 0; i < blocks.size(); i++) {
                var b = blocks.getCompound(i);
                var state = custom.get(b.getInt("state"));
                if (state == null) continue;
                var pos = b.getList("pos", Tag.TAG_INT);
                result.add(new Sample(new Point(pos.getInt(0), pos.getInt(1), pos.getInt(2)), state));
            }
            require(!result.isEmpty(), "Missing decoration " + path);
            return result;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static int checkDecor(ServerLevel level, PlacedRoom room, List<Sample> samples) {
        Rotation rotation = Rotation.values()[room.rotation()];
        var facing = BlockStateProperties.HORIZONTAL_FACING;
        for (var sample : samples) {
            var point = room.min().plus(Plans.rotate(sample.at(), room.template().size(), room.rotation()));
            var actual = level.getBlockState(RoomPlacement.pos(point));
            var expected = sample.state().rotate(rotation);
            if (actual != expected) throw new IllegalStateException(key(room) + " at " + point
                    + ": expected " + expected + ", got " + actual);
            if (sample.state().hasProperty(facing) && actual.getValue(facing)
                    != rotation.rotate(sample.state().getValue(facing))) {
                throw new IllegalStateException("Facing did not follow turn at " + point);
            }
        }
        return samples.size();
    }

    @GameTest(template = "fixture/empty", timeoutTicks = 100000)
    public static void approvedRoutes(GameTestHelper helper) {
        var level = helper.getLevel();
        require(level.getServer() instanceof GameTestServer, "Dedicated GameTest only");
        var world = TidewatchLobby.attach(Kingdom.manifest());
        final Rules rules;
        try { rules = Rules.load(level.getServer().getResourceManager()); }
        catch (IOException e) { throw new UncheckedIOException(e); }
        var tests = cases(world, rules);
        helper.onEachTick(new Runnable() {
            private int index, markers, doors, narrow, blocks;
            private final Map<RoomTemplate, List<Sample>> decor = new HashMap<>();
            private RoomLease lease;
            private boolean releasing;
            private final Set<String> ready = new HashSet<>();

            @Override public void run() {
                if (index == tests.size()) {
                    require(ready.size() == 76 && narrow == 16, "Only " + ready.size() + " loaded room/rotation pairs");
                    System.out.println("QAB01 PASS leases=" + index + " loaded=" + ready.size()
                            + " markers=" + markers + " doors=" + doors + " narrow=" + narrow + " blocks=" + blocks);
                    helper.succeed();
                    return;
                }
                var item = tests.get(index);
                var plan = item.plan();
                if (lease == null) {
                    lease = new RoomLease(level, plan, item.seed());
                    releasing = false;
                }
                if (!releasing) {
                    // GameTestServer sprints while chunks load asynchronously. Measure
                    // the actual tick deadline on a dedicated server in MapTiming.
                    lease.step();
                    helper.assertFalse(lease.status() == Status.FAILED, "Placement rejected " + turns(plan));
                    if (lease.status() != Status.READY) return;
                    for (var marker : plan.markers()) {
                        require(lease.safe(RoomPlacement.pos(marker.at())), "Unsafe " + marker);
                        markers++;
                    }
                    for (var room : plan.rooms()) for (var socket : room.template().doors()) {
                        var door = Plans.door(room, socket);
                        var feet = RoomPlacement.pos(door.at());
                        int radius = authored(room) ? 3 : 1;
                        for (int i = -radius; i <= radius; i++) {
                            var at = switch (door.face()) {
                                case NORTH, SOUTH -> feet.offset(i, 0, 0);
                                case EAST, WEST -> feet.offset(0, 0, i);
                            };
                            // 7 x 4 streets. The four earlier boss doors require heights 3/4/3.
                            require(lease.safe(at) && level.isEmptyBlock(at.above(2))
                                    && (radius == 1 && i != 0 || level.isEmptyBlock(at.above(3))),
                                    "Blocked hall " + door);
                        }
                        if (radius == 1) narrow++;
                        doors++;
                    }
                    for (var room : plan.rooms()) {
                        if (ready.add(key(room) + "@" + room.rotation()) && authored(room)) {
                            var list = decor.computeIfAbsent(room.template(), t -> samples(level, t));
                            blocks += checkDecor(level, room, list);
                        }
                    }
                    System.out.println("QAB01 READY seed=" + item.seed() + " spawn=" + plan.spawn()
                            + " chunks=" + lease.tickets() + " " + turns(plan));
                    lease.release();
                    releasing = true;
                }
                // Speed up only teardown of the test world, never the readiness measurement.
                for (int i = 0; i < 8 && !lease.closed(); i++) lease.step();
                if (lease.closed()) {
                    require(lease.tickets() == 0, "Tickets retained");
                    lease = null;
                    index++;
                }
            }
        });
    }
}
