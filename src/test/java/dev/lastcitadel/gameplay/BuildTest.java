package dev.lastcitadel.gameplay;

import java.util.*;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Gameplay.*;
import static dev.lastcitadel.gameplay.Talent.*;
import static dev.lastcitadel.gameplay.Hero.*;
import static org.junit.jupiter.api.Assertions.*;

class BuildTest {
    @Test void boundedAndIndependent() {
        Build b = new Build();
        assertTrue(b.learn(MAGE, WILDFIRE));
        assertFalse(b.learn(MAGE, WILDFIRE));
        assertFalse(b.learn(MAGE, WAVE));
        assertFalse(b.learn(MAGE, null));
        Build snapshot = b.copy();
        for (int i = 0; i < 10; i++) {
            assertEquals(i < 3, b.learn(MAGE, FOCUS));
            assertEquals(i < 3, b.learn(MAGE, MIGHT));
        }
        assertEquals(.7, b.cooldown(), .001);
        assertEquals(1, snapshot.cooldown());
        assertEquals(13, b.outgoing(10, false), .001);
        assertEquals(10, snapshot.outgoing(10,false));
        assertThrows(IllegalArgumentException.class, () -> new Talent.Rule(1,0,1));
        assertThrows(IllegalArgumentException.class, () -> new Talent.Rule(Double.NaN,3,1));
    }

    @Test void verifiedCatalogues() {
        assertEquals(4,Gear.relics().size());
        var ids = new HashSet<>();
        for (Gear gear : Gear.values()) assertTrue(ids.add(gear.display.id()));
        for (Talent t : Talent.values()) {
            assertTrue(ids.add(t.key));
            assertNotNull(getClass().getResource("/assets/lastcitadel/" + t.definition().display().icon().getPath()));
        }
        for (Hero h : Hero.values()) {
            assertEquals(2, Gear.shop(h.key).size());
            assertEquals(Tier.UNIQUE, Gear.relics().get(h.key).tier());
            assertEquals(1, Arrays.stream(Talent.values()).filter(t -> t.hero == h).count());
            for (Tier tier : List.of(Tier.COMMON, Tier.RARE, Tier.GOLD)) {
                int available = Arrays.stream(Talent.values()).filter(t -> t.matches(h) && t.tier == tier)
                        .mapToInt(t -> t.definition().stackLimit()).sum();
                assertTrue(available >= 7, h + " " + tier);
            }
        }
    }
}
