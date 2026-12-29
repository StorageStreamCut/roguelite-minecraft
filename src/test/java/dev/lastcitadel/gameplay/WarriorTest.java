package dev.lastcitadel.gameplay;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class WarriorTest {
    @Test void deadlinesAreIndependent() {
        Warrior w = Warrior.START.cast(0, 40).cast(1, 43);
        assertSame(w, w.cast(2, 900));
        assertSame(w, w.cast(-1, 900));
        assertSame(w, w.cast(0, 279));
        assertEquals(1, w.ramLeft(279));
        assertEquals(240, w.cast(0, 280).ramLeft(280));
        assertSame(w, w.cast(1, 542));
        assertEquals(500, w.cast(1, 543).bastionLeft(543));
        assertEquals(0, w.bastionLeft(600));
        assertEquals(5f, w.incoming(10, 142));
        assertEquals(10f, w.incoming(10, 143));
    }

    @Test void oneChargeOnly() {
        Warrior saved = Warrior.START.block().block().cast(1, 10);
        assertEquals(15f, saved.outgoing(10));
        assertEquals(10f, saved.hit().outgoing(10));
        assertTrue(saved.hardened());
        assertFalse(Warrior.START.hardened());
    }
}
