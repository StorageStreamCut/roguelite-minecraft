package dev.lastcitadel.core.instance;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.gameplay.TideGate;
import dev.lastcitadel.api.WorldContentManifest.PlacedRoom;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.core.instance.Plans.Plan;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;

/** Incremental, server-thread placement in already ticketed chunks. No entities come from a template. */
public final class RoomPlacement {
    private static final int BLOCKS_PER_STEP = 1024;
    private static final int VISITS_PER_STEP = 256;
    static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;
    private static final Point ZERO = new Point(0, 0, 0);
    private final ServerLevel level;
    private final Plan plan;
    private final long seed;
    private final List<Plans.Box> boxes;
    private int index;
    private Slice slice;
    private CompletableFuture<CompoundTag> island;
    private boolean inspectIsland;
    private boolean verifyGate;
    private final Set<BlockPos> required = new HashSet<>();
    private final Set<BlockPos> reached = new HashSet<>();
    private final ArrayDeque<BlockPos> queue = new ArrayDeque<>();

    public RoomPlacement(ServerLevel level, Plan plan, long seed) {
        this.level = level;
        this.plan = plan;
        this.seed = seed;
        boxes = plan.rooms().stream().map(Plans::bounds).toList();
        var first = plan.rooms().getFirst();
        if (TidewatchLobby.STRUCTURE.equals(first.template().structure())) {
            if (plan.rooms().size() != 1 || first.rotation() != 0 || !first.min().equals(TidewatchLobby.origin())
                    || !level.dimension().equals(MinecraftPlatform.TIDEWATCH))
                throw new IllegalArgumentException("Invalid B-R01 destination");
            inspectIsland = true;
        }
        for (PlacedRoom room : plan.rooms()) {
            room.markers().forEach(m -> required.add(pos(m.at())));
            room.template().doors().forEach(d -> required.add(pos(Plans.door(room, d).at())));
        }
    }

    // Decode the large, single-palette export once on a fresh dimension. Only the
    // immutable resource is read off-thread. Register, place and inspect blocks on the server.
    private static CompletableFuture<CompoundTag> readIsland(ServerLevel level) {
        var path = TidewatchLobby.STRUCTURE.withPrefix("structure/").withSuffix(".nbt");
        var resource = level.getServer().getResourceManager().getResource(path);
        if (resource.isEmpty()) return CompletableFuture.failedFuture(new IllegalArgumentException("Missing " + path));
        return CompletableFuture.supplyAsync(() -> {
            try (var stream = resource.get().open()) {
                var tag = NbtIo.readCompressed(stream, NbtAccounter.create(192L << 20));
                var size = tag.getList("size", Tag.TAG_INT);
                if (tag.getInt("DataVersion") != 3955 || size.size() != 3
                        || !new Point(size.getInt(0), size.getInt(1), size.getInt(2)).equals(TidewatchLobby.SIZE)
                        || tag.getList("blocks", Tag.TAG_COMPOUND).size() != 220877
                        || tag.getList("palette", Tag.TAG_COMPOUND).size() != 1165 || tag.contains("palettes"))
                    throw new IllegalArgumentException("Unexpected B-R01 export " + path);
                TidewatchGate.prepareSeed(tag);
                return tag;
            } catch (IOException error) {
                throw new UncheckedIOException("Cannot read " + path, error);
            }
        }, Util.backgroundExecutor());
    }

    /** Returns true only after a real, walkable route to every marker and socket has been found. */
    public boolean step() {
        if (!level.getServer().isSameThread()) throw new IllegalStateException("Off-thread placement");
        if (inspectIsland) {
            // RoomLease has loaded all chunks. Never overlay authored regions, including on restart.
            inspectIsland = false;
            verifyGate = true;
            boolean external = TidewatchLobby.external(level.getServer().getWorldPath(LevelResource.ROOT));
            if (external || !level.isEmptyBlock(TideGate.anchor(TidewatchGate.marker()))
                    || !level.isEmptyBlock(pos(plan.spawn()).below())) {
                index = plan.rooms().size();
            } else {
                island = readIsland(level);
            }
        }
        if (index < plan.rooms().size()) {
            if (slice == null) {
                if (island != null && !island.isDone()) return false;
                slice = new Slice(plan.rooms().get(index), seed + index, island == null ? null : island.join());
                island = null;
            }
            if (slice.place()) {
                slice = null;
                index++;
            }
            return false;
        }
        if (verifyGate) {
            TidewatchGate.verify(level);
            verifyGate = false;
        }
        if (required.isEmpty()) return true;
        if (reached.isEmpty()) {
            var start = pos(plan.spawn());
            if (!safe(start)) throw new IllegalArgumentException("Unsafe spawn " + start);
            reached.add(start);
            queue.add(start);
        }
        for (int i = 0; i < VISITS_PER_STEP && !required.isEmpty(); i++) {
            var feet = queue.poll();
            if (feet == null) throw new IllegalArgumentException("Unreachable marker or door " + required.iterator().next());
            if (required.remove(feet) && !safe(feet))
                throw new IllegalArgumentException("Unsafe marker or door " + feet);
            for (var dir : Direction.Plane.HORIZONTAL) {
                var next = feet.relative(dir);
                if (reached.contains(next)) continue;
                if (walkable(next)) visit(next);
                else if (walkable(next.above()) && free(feet.above(2))) visit(next.above());
                else if (walkable(next.below()) && free(next.above())) visit(next.below());
            }
        }
        if (!required.isEmpty()) return false;
        reached.clear();
        queue.clear();
        return true;
    }

    private void visit(BlockPos p) {
        if (reached.add(p)) queue.add(p);
    }

    public boolean contains(BlockPos p) {
        var at = new Point(p.getX(), p.getY(), p.getZ());
        for (var box : boxes) if (box.contains(at)) return true;
        return false;
    }

    private boolean free(BlockPos p) {
        if (!contains(p)) return false;
        var state = level.getBlockState(p);
        return state.getFluidState().isEmpty() && state.getCollisionShape(level, p).isEmpty();
    }

    public boolean safe(BlockPos feet) { return standable(feet, false); }

    // Stairs can connect two landings, but never relax the spawn, portal or station test.
    private boolean walkable(BlockPos feet) { return standable(feet, true); }

    private boolean standable(BlockPos feet, boolean walking) {
        var floor = feet.below();
        if (!contains(floor) || !free(feet) || !free(feet.above())) return false;
        var state = level.getBlockState(floor);
        if (state.isFaceSturdy(level, floor, Direction.UP)) return true;
        return walking && state.getBlock() instanceof StairBlock && state.getValue(StairBlock.HALF) == Half.BOTTOM
                && state.getFluidState().isEmpty();
    }

    public static BlockPos pos(Point p) { return new BlockPos(p.x(), p.y(), p.z()); }

    private final class Slice {
        private final CompoundTag data;
        private final ListTag blocks;
        private final BlockPos origin;
        private final StructurePlaceSettings settings;
        private final long randomSeed;
        private int cursor;

        Slice(PlacedRoom room, long seed, CompoundTag authored) {
            var id = room.template().structure();
            var size = room.template().size();
            var box = Plans.bounds(room);
            var min = pos(box.min());
            var max = pos(box.max()).offset(-1, -1, -1);
            if (!level.getWorldBorder().isWithinBounds(min) || !level.getWorldBorder().isWithinBounds(max)
                    || level.isOutsideBuildHeight(min) || level.isOutsideBuildHeight(max))
                throw new IllegalArgumentException("Outside arena world " + id);
            // Minecraft rotates around local zero. Plans gives the minimum *after* rotation.
            origin = min.offset(pos(Plans.rotate(ZERO, size, room.rotation())));
            settings = new StructurePlaceSettings().setRotation(Rotation.values()[room.rotation()])
                    .setBoundingBox(BoundingBox.fromCorners(min, max)).setIgnoreEntities(true).setKnownShape(true);
            randomSeed = seed;
            if (authored != null) {
                // Preserve the artist's waterlogged states over the native three-layer sea.
                settings.setLiquidSettings(LiquidSettings.IGNORE_WATERLOGGING);
                data = authored;
            } else {
                var template = level.getStructureManager().get(id)
                        .orElseThrow(() -> new IllegalArgumentException("Missing structure " + id));
                if (!pos(size).equals(template.getSize())) throw new IllegalArgumentException("Wrong structure size " + id);
                data = template.save(new CompoundTag());
            }
            blocks = data.getList("blocks", Tag.TAG_COMPOUND);
            if (blocks.isEmpty() || blocks.size() > size.x() * size.y() * size.z()
                    || !data.getList("entities", Tag.TAG_COMPOUND).isEmpty())
                throw new IllegalArgumentException("Invalid block count or embedded entities in " + id);
        }

        boolean place() {
            var batch = new ListTag();
            int end = Math.min(blocks.size(), cursor + BLOCKS_PER_STEP);
            while (cursor < end) {
                var block = blocks.getCompound(cursor++);
                if (block.contains("nbt")) {
                    var tag = block.getCompound("nbt");
                    if (tag.contains("LootTable") || tag.contains("Command") || !tag.getList("Items", Tag.TAG_COMPOUND).isEmpty())
                        throw new IllegalArgumentException("Templates cannot grant items or execute commands");
                }
                batch.add(block);
            }
            data.put("blocks", batch);
            var part = new StructureTemplate();
            part.load(level.registryAccess().lookupOrThrow(Registries.BLOCK), data);
            // Restart the palette RNG for each slice so a room always uses one coherent palette.
            settings.setRandom(RandomSource.create(randomSeed));
            if (!part.placeInWorld(level, origin, origin, settings, RandomSource.create(randomSeed + cursor), FLAGS))
                throw new IllegalArgumentException("Empty structure slice at " + origin);
            return cursor == blocks.size();
        }
    }
}
