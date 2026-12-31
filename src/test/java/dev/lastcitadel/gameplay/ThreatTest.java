package dev.lastcitadel.gameplay;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ThreatTest {
    private static final Vec3 ORIGIN = new Vec3(250000.5, 65, -8192.25);
    private static final Vec3 SOUTH = new Vec3(0,0,1);

    @Test void curseLocksItsCentersAndAllowsSidestepping() {
        var centers = new ArrayList<>(List.of(ORIGIN,ORIGIN.add(9,0,0)));
        var area = Threat.circles(centers, 2.5, 100, 30);
        centers.clear();
        assertTrue(area.contains(ORIGIN.add(2.5,1,0)));
        assertFalse(area.contains(ORIGIN.add(2.51,0,0)));
        assertTrue(area.contains(ORIGIN.add(7,0,0)));
        assertFalse(area.contains(ORIGIN.add(0,3,0)));
        assertEquals(0,area.progress(90,0));
        assertEquals(.5,area.progress(115,0));
        assertEquals(1,area.progress(131,0));
        assertEquals(area,Threat.decode(area.encode()));
        assertNull(Threat.decode(new CompoundTag()));
    }

    @Test void steppingBehindSwordAndPastEdgeIsSafe() {
        var area = Threat.sweep(ORIGIN,SOUTH,3.6,.2,100,20);
        assertTrue(area.contains(ORIGIN.add(1,0,1)));
        assertFalse(area.contains(ORIGIN.add(0,0,-.2)));
        assertFalse(area.contains(ORIGIN.add(0,0,3.7)));
        assertFalse(area.contains(ORIGIN.add(2,0,.1)));
        assertEquals(area,Threat.decode(area.encode()));
    }

    @Test void movingKnightClipsOnlyTheTraversedPartOfHisLane() {
        var area = Threat.charge(ORIGIN,ORIGIN.add(0,0,8),1.25,100,28);
        assertTrue(area.contains(ORIGIN.add(1.25,0,4)));
        assertFalse(area.contains(ORIGIN.add(1.26,0,4)));
        assertFalse(area.contains(ORIGIN.add(0,0,9.3)));
        assertTrue(Threat.touches(ORIGIN,ORIGIN.add(0,0,.68),ORIGIN.add(1.24,0,.34),area.radius()));
        assertFalse(Threat.touches(ORIGIN,ORIGIN.add(0,0,.68),ORIGIN.add(0,0,4),area.radius()));
        assertEquals(area,Threat.decode(area.encode()));
    }
}
