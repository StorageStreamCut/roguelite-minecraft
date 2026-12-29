package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.MarkerType.*;
import static org.junit.jupiter.api.Assertions.*;

class CourtTest {
    @Test void onlyAnUnambiguousCourtCanAnchorDecorations() {
        var offset = new BlockPos(-1024, 80, 119);
        var stations = new HashSet<BlockPos>();
        for (var m : Kingdom.manifest().lobby().markers())
            if (m.type() != SPAWN && m.type() != NPC) stations.add(Court.pos(m.at()).offset(offset));
        assertEquals(9, stations.size());
        assertEquals(Optional.of(offset), Court.locate(stations));
        stations.remove(Court.marker(EXIT).offset(offset));
        stations.add(new BlockPos(55, 85, 200));
        assertEquals(Optional.of(offset), Court.locate(stations));
        for (var p : List.copyOf(stations)) stations.add(p.east(60));
        assertTrue(Court.locate(stations).isEmpty());
        assertTrue(Court.locate(Set.of(BlockPos.ZERO)).isEmpty());
        assertTrue(Court.locate(Set.of(BlockPos.ZERO, BlockPos.ZERO.east(), BlockPos.ZERO.east(2),
                BlockPos.ZERO.east(3))).isEmpty());
    }

    @Test void onlyTheThreeRealTargetsFaceThePracticeArea() throws Exception {
        var actual = new HashSet<BlockPos>();
        var occupied = new HashSet<BlockPos>();
        try (var in = getClass().getResourceAsStream("/data/lastcitadel/structure/kingdom/court.nbt")) {
            var root = NbtIo.readCompressed(Objects.requireNonNull(in), NbtAccounter.unlimitedHeap());
            var palette = root.getList("palette", Tag.TAG_COMPOUND);
            for (var entry : root.getList("blocks", Tag.TAG_COMPOUND)) {
                var block = (CompoundTag) entry;
                var point = block.getList("pos", Tag.TAG_INT);
                var pos = new BlockPos(point.getInt(0), point.getInt(1), point.getInt(2));
                occupied.add(pos);
                if (palette.getCompound(block.getInt("state")).getString("Name").equals("minecraft:target"))
                    actual.add(pos);
            }
        }
        assertEquals(3, actual.size());
        assertEquals(Set.copyOf(Court.TARGETS), actual);
        for (var pos : actual) {
            assertFalse(occupied.contains(pos.above()));
            assertTrue(occupied.contains(pos.below()));
            for (int i = 1; i <= 4; i++) {
                assertFalse(occupied.contains(pos.east(i)));
                assertFalse(occupied.contains(pos.east(i).below()));
            }
        }
    }

    @Test void patrolsStayOnClearGroundAndLeaveEveryStationFree() throws Exception {
        var occupied = new HashSet<BlockPos>();
        try (var in = getClass().getResourceAsStream("/data/lastcitadel/structure/kingdom/court.nbt")) {
            var root = NbtIo.readCompressed(Objects.requireNonNull(in), NbtAccounter.unlimitedHeap());
            var palette = root.getList("palette", Tag.TAG_COMPOUND);
            for (var entry : root.getList("blocks", Tag.TAG_COMPOUND)) {
                var block = (CompoundTag) entry;
                var point = block.getList("pos", Tag.TAG_INT);
                var pos = new BlockPos(point.getInt(0), point.getInt(1), point.getInt(2));
                occupied.add(pos);
                if (pos.equals(Court.TROPHY.below()))
                    assertEquals("minecraft:raw_gold_block", palette.getCompound(block.getInt("state")).getString("Name"));
            }
        }
        assertTrue(occupied.contains(Court.TROPHY.below()));
        assertFalse(occupied.contains(Court.TROPHY));
        assertEquals(7, Court.PEOPLE.size());
        var tags = Set.of("herald", "smith", "keeper", "tailor", "innkeeper", "guard_w", "guard_e");
        assertEquals(tags, Court.PEOPLE.stream().map(m -> m.tag()).collect(java.util.stream.Collectors.toSet()));
        var stations = Kingdom.manifest().lobby().markers().stream().filter(m -> m.type() != NPC)
                .map(m -> Court.pos(m.at())).toList();
        var reserved = new HashSet<>(stations);
        for (var resident : Court.PEOPLE) {
            var path = new HashSet<BlockPos>();
            for (int tick = 0; tick <= 480; tick++) {
                var pt = Court.feet(resident, tick, 0);
                assertTrue(pt.distanceTo(Court.feet(resident, tick + 1, 0)) <= .10001);
                assertEquals(pt, Court.feet(resident, tick + 480, 0));
                var feet = BlockPos.containing(pt);
                path.add(feet);
                assertTrue(occupied.contains(feet.below()));
                assertFalse(occupied.contains(feet) || occupied.contains(feet.above()));
            }
            for (var feet : path) assertTrue(reserved.add(feet), feet::toString);
            assertEquals(resident.tag().startsWith("guard_") ? 23 : 1, path.size());
        }
    }

    @Test void onlyAnUnlockedRoyalWeaponInTheKeepersListRevealsTheCirclet() {
        assertFalse(Court.trophy(List.of()));
        assertFalse(Court.trophy(List.of(new Option(id("unknown"), "", "", EMPTY, 0, false, NONE))));
        for (var g : Gear.values()) {
            var o = new Option(g.display.id(), "", "", EMPTY, 0, false, NONE);
            assertEquals(g.tier == dev.lastcitadel.api.Gameplay.Tier.UNIQUE, Court.trophy(List.of(o)));
        }
    }

    @Test void hitRingsUseTheFaceNotTheDepth() {
        assertEquals(3, Training.accuracy(new Vec3(.5, -.125, .125)));
        assertEquals(2, Training.accuracy(new Vec3(.5, .126, 0)));
        assertEquals(2, Training.accuracy(new Vec3(.5, 0, -.3125)));
        assertEquals(1, Training.accuracy(new Vec3(.5, .32, .03)));
        assertEquals(1, Training.accuracy(new Vec3(.5, 0, -.49)));
    }
}
