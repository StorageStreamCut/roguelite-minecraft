package dev.lastcitadel.gameplay;

import java.util.HashSet;
import java.util.Set;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class DungeonTest {
    @Test void fullAndShortPlans() {
        var modes = new HashSet<Class<?>>();
        for (long seed = 0; seed < 1000; seed++) {
            assertInstanceOf(Clearance.class, Dungeon.select(seed,3));
            var selected = Dungeon.select(seed,4).getClass();
            assertEquals(selected, Dungeon.select(seed,7).getClass());
            modes.add(selected);
        }
        assertEquals(Set.of(Clearance.class, Siege.class, Ritual.class, Rifts.class), modes);
        assertThrows(IllegalArgumentException.class, () -> new Dungeon.Rules(10,3,80,40,1,1,1,1,2,9000));
    }
}
