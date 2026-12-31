package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.WorldContentManifest.*;
import java.util.*;
import net.minecraft.nbt.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class KingdomTest {
    @Test void finalRoomAloneHasSpaceForAllThreeSouls() {
        for (var room : Kingdom.manifest().rooms()) {
            if (room.role()!=Role.OBJECTIVE && room.role()!=Role.MINIBOSS && room.role()!=Role.FINAL_BOSS) continue;
            var souls = room.markers().stream().filter(m -> m.type()==MarkerType.SOUL)
                    .map(Marker::at).distinct().count();
            assertTrue(souls >= 3, room.structure().toString());
        }
    }

    @Test void allMarkersFitAndDoorsAreClear() throws Exception {
        var manifest = Kingdom.manifest();
        var rooms = new ArrayList<>(manifest.rooms());
        rooms.add(manifest.lobby());
        assertEquals(30, rooms.size());
        for (var room : rooms) {
            String resource = "/data/lastcitadel/structure/" + room.structure().getPath() + ".nbt";
            try (var stream = getClass().getResourceAsStream(resource)) {
                assertNotNull(stream, resource);
                var root = NbtIo.readCompressed(stream,NbtAccounter.unlimitedHeap());
                var size = root.getList("size",Tag.TAG_INT);
                assertEquals(room.size(),new Point(size.getInt(0),size.getInt(1),size.getInt(2)));
                assertTrue(root.getList("entities",Tag.TAG_COMPOUND).isEmpty());
                var palette = root.getList("palette", Tag.TAG_COMPOUND);
                var cells = new HashSet<Point>();
                for (var entry : root.getList("blocks",Tag.TAG_COMPOUND)) {
                    var block = (CompoundTag)entry;
                    assertFalse(block.contains("nbt"), resource);
                    var point = block.getList("pos",Tag.TAG_INT);
                    var p = new Point(point.getInt(0),point.getInt(1),point.getInt(2));
                    assertTrue(p.x() >= 0 && p.x() < room.size().x() && p.y() >= 0 && p.y() < room.size().y()
                            && p.z() >= 0 && p.z() < room.size().z(), resource);
                    assertTrue(block.getInt("state") > 0 && block.getInt("state") < palette.size(), resource);
                    assertTrue(cells.add(p), resource);
                }
                var positions = new HashSet<Point>();
                for (var door : room.doors()) assertTrue(positions.add(door.at()), resource);
                for (var marker : room.markers()) assertTrue(positions.add(marker.at()), resource);
                var queue = new ArrayDeque<Point>();
                queue.add(room.markers().stream().filter(m -> m.type()==MarkerType.SPAWN).findFirst().orElseThrow().at());
                var seen = new HashSet<Point>();
                while (!queue.isEmpty()) {
                    var at = queue.removeFirst();
                    if (!seen.add(at) || !cells.contains(at.plus(new Point(0,-1,0))) || cells.contains(at)
                            || cells.contains(at.plus(new Point(0,1,0)))) continue;
                    positions.remove(at);
                    queue.add(at.plus(new Point(-1,0,0)));
                    queue.add(at.plus(new Point(1,0,0)));
                    queue.add(at.plus(new Point(0,0,-1)));
                    queue.add(at.plus(new Point(0,0,1)));
                }
                assertTrue(positions.isEmpty(), () -> resource + " unreachable " + positions);
            }
        }
    }

    @Test void onlySocketsOpenOntoOtherRooms() throws Exception {
        var manifest = Kingdom.manifest();
        var rooms = new ArrayList<>(manifest.rooms());
        rooms.add(manifest.lobby());
        for (var room : rooms) {
            var id = room.structure().getPath();
            var openings = new HashSet<Point>();
            for (var door : room.doors()) {
                assertEquals("hall",door.socket());
                for (int d=-1; d<=1; d++) openings.add(door.at().plus(switch (door.face()) {
                    case NORTH, SOUTH -> new Point(d,0,0);
                    case EAST, WEST -> new Point(0,0,d);
                }));
            }
            try (var in = getClass().getResourceAsStream("/data/lastcitadel/structure/" + id + ".nbt")) {
                var walls = new HashSet<Point>();
                for (var tag : NbtIo.readCompressed(in,NbtAccounter.unlimitedHeap()).getList("blocks",Tag.TAG_COMPOUND)) {
                    var at = ((CompoundTag)tag).getList("pos",Tag.TAG_INT);
                    if (at.getInt(1)==1) walls.add(new Point(at.getInt(0),1,at.getInt(2)));
                }
                for (int x=0; x<room.size().x(); x++) for (int z=0; z<room.size().z(); z++) {
                    if (x==0 || z==0 || x==room.size().x()-1 || z==room.size().z()-1) {
                        var p = new Point(x,1,z);
                        assertEquals(openings.contains(p), !walls.contains(p), id + " " + p);
                    }
                }
            }
        }
    }
}
