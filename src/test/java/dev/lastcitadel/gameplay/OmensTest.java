package dev.lastcitadel.gameplay;

import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static dev.lastcitadel.gameplay.Omens.*;

class OmensTest {
    @Test void onlyApprovedScenes() {
        var seen = new TreeSet<String>();
        for (long seed=0; seed<1000; seed++) {
            var event = select(seed);
            assertEquals(event,select(seed));
            assertEquals(event==TRIAL || event==MIMIC,event.skip().leaderOnly());
            assertEquals(0,event.skip().cost());
            assertNotEquals(event.accept,event.decline);
            seen.add(event.key().getPath());
        }
        assertEquals(Set.of("evt_01","evt_02","evt_03","evt_04","evt_05","evt_08","evt_10","evt_11","evt_12"),seen);
        for (var event : values()) assertNotNull(getClass().getResource("/assets/lastcitadel/"+
                event.definition.display().icon().getPath()));
    }

    @Test void independentCopiesAndCaps() {
        var b = new Build();
        b.sacrificed = b.cursed = b.weakened = true;
        b.tempered.add(Gear.BOW);
        b.reflected.set(1);
        var copy = b.copy();
        b.reflected.clear();
        b.tempered.clear();
        assertTrue(copy.weapon(Gear.BOW,4)>4);
        assertEquals(4,copy.weapon(Gear.DAGGER,4));
        assertEquals(4,b.weapon(Gear.BOW,4));
        assertTrue(copy.cooldown(1)<copy.cooldown(0));
        assertTrue(copy.incoming(4)>4);
        assertTrue(copy.outgoing(4,false)<4*(1+RULES.altarPower()));
        for (int i=0; i<10; i++) copy.learn(Hero.MAGE,Talent.FOCUS);
        assertTrue(copy.cooldown(1)>=.5);
    }
}
