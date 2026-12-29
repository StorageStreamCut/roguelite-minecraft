package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.WorldContentManifest.*;
import java.util.*;
import net.minecraft.nbt.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class KingdomTest {
    @Test void allMarkersFitAndDoorsAreClear() throws Exception {
        var manifest = Kingdom.manifest();
        var rooms = new ArrayList<>(manifest.rooms());
        rooms.add(manifest.lobby());
        var roles = EnumSet.noneOf(Role.class);
        for (var room : rooms) {
            roles.add(room.role());
            String resource = "/data/lastcitadel/structure/" + room.structure().getPath() + ".nbt";
            try (var stream = getClass().getResourceAsStream(resource)) {
                assertNotNull(stream, resource);
                var root = NbtIo.readCompressed(stream,NbtAccounter.unlimitedHeap());
                var size = root.getList("size",Tag.TAG_INT);
                assertEquals(room.size(),new Point(size.getInt(0),size.getInt(1),size.getInt(2)));
                var cells = new HashMap<Point,Integer>();
                for (var entry : root.getList("blocks",Tag.TAG_COMPOUND)) {
                    var block = (CompoundTag)entry;
                    var point = block.getList("pos",Tag.TAG_INT);
                    cells.put(new Point(point.getInt(0),point.getInt(1),point.getInt(2)),block.getInt("state"));
                }
                var positions = new HashSet<Point>();
                for (var door : room.doors()) positions.add(door.at());
                for (var marker : room.markers()) assertTrue(positions.add(marker.at()));
                for (var at : positions) {
                    assertTrue(cells.get(at.plus(new Point(0,-1,0))) > 0);
                    assertEquals(0,cells.get(at));
                    assertEquals(0,cells.get(at.plus(new Point(0,1,0))));
                }
            }
        }
        assertEquals(EnumSet.allOf(Role.class),roles);
    }
}
