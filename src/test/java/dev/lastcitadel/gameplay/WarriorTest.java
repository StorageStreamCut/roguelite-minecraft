package dev.lastcitadel.gameplay;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class WarriorTest {
    @Test void deadlinesAreIndependent() {
        Skills w = Skills.start(Hero.WARRIOR).cast(0, 40, 1).cast(1, 43, 1);
        assertSame(w, w.cast(2, 900, 1));
        assertSame(w, w.cast(-1, 900, 1));
        assertSame(w, w.cast(0, 279, 1));
        assertEquals(1, w.firstLeft(279));
        assertEquals(240, w.cast(0, 280, 1).firstLeft(280));
        assertSame(w, w.cast(1, 542, 1));
        assertEquals(500, w.cast(1, 543, 1).secondLeft(543));
        assertEquals(0, w.secondLeft(600));
        assertEquals(5f, w.incoming(10, 142));
        assertEquals(10f, w.incoming(10, 143));
    }

    @Test void oneChargeOnly() {
        Skills saved = Skills.start(Hero.WARRIOR).block().block().cast(1, 10, 1);
        assertEquals(15f, saved.outgoing(10));
        assertEquals(10f, saved.hit().outgoing(10));
        assertTrue(saved.hardened());
        assertFalse(Skills.start(Hero.WARRIOR).hardened());
    }
}
