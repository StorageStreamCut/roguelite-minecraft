package dev.lastcitadel.gameplay;

import java.util.*;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.Difficulty.*;
import static dev.lastcitadel.gameplay.Bestiary.*;
import static org.junit.jupiter.api.Assertions.*;

class BestiaryTest {
    @Test void rostersAndEliteVariants() {
        var seen = new HashSet<Spawn>();
        int early = 0, late = 0;
        for (int seed = 0; seed < 1000; seed++) {
            for (int i = 0; i < 6; i++) {
                var spawn = roll(seed,i,threat(8,NIGHTMARE,4));
                assertEquals(spawn,roll(seed,i,threat(8,NIGHTMARE,4)));
                seen.add(spawn);
                if (spawn.affix() != Affix.NONE) late++;
                if (roll(seed,i,threat(1,NORMAL,1)).affix()!=Affix.NONE) early++;
            }
        }
        assertEquals(6*Affix.values().length,seen.size());
        assertTrue(late > early && early > 0);
        for (var spawn : seen) assertTrue(spawn.kind().ordinal() <= Kind.PLAGUE.ordinal());
    }

    @Test void boundedScaling() {
        for (Kind k : Kind.values()) {
            float base = health(k,Affix.NONE,1,NORMAL,1);
            assertTrue(health(k,Affix.NONE,1,HARD,1)>base);
            assertTrue(health(k,Affix.NONE,5,NORMAL,1)>base);
            assertTrue(health(k,Affix.NONE,1,NORMAL,4)>base);
            assertTrue(health(k,Affix.HASTE,1,NORMAL,1)>base);
            assertTrue(health(k,Affix.REPULSE,50,NIGHTMARE,4)<=1000);
        }
        assertThrows(IllegalArgumentException.class, () -> new Stats(10,4,.2,3,1,0,20));
    }
}
