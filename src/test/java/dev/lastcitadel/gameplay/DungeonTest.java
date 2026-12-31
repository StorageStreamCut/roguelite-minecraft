package dev.lastcitadel.gameplay;

import java.util.HashSet;
import java.util.Set;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class DungeonTest {
    @Test void reservesFitFullPartyAndScaleWithoutChangingShortRuns() {
        var normal = dev.lastcitadel.api.Contract.Difficulty.NORMAL;
        var hard = dev.lastcitadel.api.Contract.Difficulty.HARD;
        assertEquals(0, Dungeon.reinforcements(1,normal,1));
        assertEquals(1, Dungeon.reinforcements(4,normal,1));
        assertEquals(4, Dungeon.reinforcements(1,hard,4));
        for (var room : Kingdom.manifest().rooms()) {
            if (room.role() != dev.lastcitadel.api.WorldContentManifest.Role.OBJECTIVE) continue;
            assertEquals(4,room.markers().stream().filter(m -> m.tag().equals("reserve")).count());
        }
    }

    @Test void fullAndShortPlans() {
        var modes = new HashSet<Class<?>>();
        for (long seed = 0; seed < 1000; seed++) {
            assertInstanceOf(Clearance.class, Dungeon.select(seed,3));
            var selected = Dungeon.select(seed,4).getClass();
            assertEquals(selected, Dungeon.select(seed,7).getClass());
            modes.add(selected);
        }
        assertEquals(Set.of(Clearance.class, Siege.class, Ritual.class, Rifts.class), modes);
        assertThrows(IllegalArgumentException.class, () -> new Dungeon.Rules(10,3,80,40,1,1,1,1,2,9000,3,2,10,2.5));
        assertThrows(IllegalArgumentException.class, () -> new Dungeon.Rules(10,3,80,40,1,40,30,1,2,9000,3,2,10,0));
    }
}
