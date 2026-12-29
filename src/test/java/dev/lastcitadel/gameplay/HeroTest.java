package dev.lastcitadel.gameplay;

import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.gameplay.Hero.*;
import static org.junit.jupiter.api.Assertions.*;

class HeroTest {
    @Test void allRolesHaveIndependentDeadlines() {
        int[][] expected = {{240,500},{200,160},{300,360},{200,600}};
        assertEquals(4, CATALOG.size());
        for (Hero h : values()) {
            Skills s = Skills.start(h).cast(1,10,1).cast(0,10,1);
            assertEquals(expected[h.ordinal()][0], s.firstLeft(10));
            assertEquals(expected[h.ordinal()][1], s.secondLeft(10));
            assertSame(s, s.cast(0,11,1));
            assertSame(s, s.cast(1,11,1));
            assertSame(s, s.cast(-1,72000,1));
            assertEquals(h == RANGER ? 0 : h == WARRIOR ? 4 : 8, s.incoming(8,19));
            assertFalse(s.guarding(110));
            assertEquals(h == WARRIOR, s.block().hardened());
        }
    }

    @Test void preyResetsAndCaps() {
        var f = new Fighter(RANGER, null);
        var a = UUID.randomUUID();
        var b = UUID.randomUUID();
        for (int i = 0; i < 10; i++) {
            assertEquals(1 + .12 * Math.min(i,4), f.hunt(a,i), .001);
            assertFalse(f.hit(a,i));
        }
        var copy = f.copy();
        assertEquals(1, f.hunt(b,10));
        f.hit(b,10);
        assertEquals(1, f.hunt(a,11));
        assertEquals(1.48, copy.hunt(a,11), .001);
        assertEquals(1, f.hunt(b,90));
    }

    @Test void overloadEveryThirdPrimary() {
        var f = new Fighter(MAGE, null);
        for (int i = 1; i <= 30; i++) assertEquals(i % 3 == 0, f.hit(UUID.randomUUID(),i));
        assertThrows(IllegalArgumentException.class, () -> new Balance.Shot(0, 1, 1));
        assertThrows(IllegalArgumentException.class, () -> new Balance.Shot(5, Float.NaN, 20));
    }
}
