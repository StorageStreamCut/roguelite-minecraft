package dev.lastcitadel.gameplay;

import java.util.UUID;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.gameplay.Hero.*;
import static org.junit.jupiter.api.Assertions.*;

class HeroTest {
    @Test void allAbilityIconsAndEffectLabelsArePresent() throws Exception {
        String assets = "/assets/lastcitadel/";
        for (Hero h : values()) for (int slot=1;slot<=2;slot++) {
            var key = assets+"textures/gui/"+h.key.getPath()+"_"+slot+".png";
            try (var stream=getClass().getResourceAsStream(key)) {
                assertNotNull(stream,key);
                var icon=javax.imageio.ImageIO.read(stream);
                assertEquals(16,icon.getWidth());
                assertEquals(16,icon.getHeight());
            }
        }
        for (String lang : java.util.List.of("ru_ru","en_us")) {
            try (var stream=getClass().getResourceAsStream(assets+"lang/"+lang+".json")) {
                assertNotNull(stream);
                var labels=com.google.gson.JsonParser.parseString(new String(stream.readAllBytes(),
                        java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
                for (var t : Talent.values()) assertTrue(labels.has("effect.lastcitadel."+t.key.getPath()),t.name());
                for (var id : java.util.List.of("hardened","bastion","marked","overload_1","overload_2","dodge",
                        "weakness","curse","sacrifice","mirror_first","mirror_second","tempered"))
                    assertTrue(labels.has("effect.lastcitadel."+id),id);
            }
        }
    }

    @Test void ramFollowsOnlyTheActualPathOncePerEnemy() {
        var ram = new Ram(Vec3.ZERO, new Vec3(0,0,1), 200);
        var target = UUID.randomUUID();
        assertFalse(ram.contact(target, new Vec3(0,0,4)));
        assertFalse(ram.contact(target, new Vec3(0,0,-1)));
        assertFalse(ram.contact(target, new Vec3(2,0,1)));
        assertTrue(ram.advance(new Vec3(0,0,1.25), 201));
        assertTrue(ram.contact(target, new Vec3(0,0,4)));
        assertFalse(ram.contact(target, new Vec3(0,0,4)));
        assertTrue(ram.advance(new Vec3(0,0,2.4), 202));
        assertTrue(ram.contact(UUID.randomUUID(), new Vec3(.8,0,1.4)));
        assertFalse(ram.advance(new Vec3(0,0,1), 203));
        assertFalse(ram.advance(new Vec3(0,0,9), 203));
        assertFalse(ram.advance(new Vec3(0,0,3), 206));
    }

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
        assertEquals(4, f.hunter(10));
        assertEquals(1, f.hunt(b,10));
        f.hit(b,10);
        assertEquals(1, f.hunt(a,11));
        assertEquals(1.48, copy.hunt(a,11), .001);
        assertEquals(1, f.hunt(b,90));
        assertEquals(0, f.hunter(90));
    }

    @Test void overloadEveryThirdPrimary() {
        var f = new Fighter(MAGE, null);
        for (int i = 1; i <= 30; i++) assertEquals(i % 3 == 0, f.hit(UUID.randomUUID(),i));
        assertThrows(IllegalArgumentException.class, () -> new Balance.Shot(0, 1, 1));
        assertThrows(IllegalArgumentException.class, () -> new Balance.Shot(5, Float.NaN, 20));
    }
}
