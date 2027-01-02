package dev.lastcitadel.gameplay;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

final class TideGateTest {
    private static final BlockPos MARKER = new BlockPos(0,90,-104);

    @Test void matchesTheWorkshopAndTranslatesWithIt() {
        var local = new BlockPos(72,16,39);
        assertEquals(MARKER,local.offset(-72,74,-143));
        assertEquals(new BlockPos(0,93,-107),TideGate.anchor(MARKER));
        assertEquals(new BlockPos(72,19,36),TideGate.anchor(local));
        assertEquals("kingdom", TideGate.TAG);
        assertTrue(TideGate.inside(local,new Vec3(72.5,17.62,37)));
        assertFalse(TideGate.inside(local,new Vec3(.5,91.62,-106)));
    }

    @Test void includesOpeningButNotSillRimOrBackingCorners() {
        assertTrue(TideGate.inside(MARKER,new Vec3(.5,90,-106)));
        assertFalse(TideGate.inside(MARKER,new Vec3(.5,89.999,-106)));
        assertTrue(TideGate.inside(MARKER,new Vec3(.5,96.039,-106)));
        assertFalse(TideGate.inside(MARKER,new Vec3(.5,96.041,-106)));
        for(int s : new int[]{-1,1}) {
            assertTrue(TideGate.inside(MARKER,new Vec3(.5+s*2.519,92.76,-106)));
            assertFalse(TideGate.inside(MARKER,new Vec3(.5+s*2.521,92.76,-106)));
            assertFalse(TideGate.inside(MARKER,new Vec3(.5+s*2,90.01,-106)));
        }
        assertFalse(TideGate.inside(MARKER,new Vec3(.5,91.62,-106.01)));
        assertFalse(TideGate.inside(MARKER,new Vec3(.5,91.62,-105.99)));
    }

    @Test void rejectsMissBackFaceInsideAndMismatchedCellBeforeBlockLookup() {
        var p=new Vec3(.5,93.25,-106);
        var key=TideGate.anchor(MARKER);
        // No world lookup is permitted on any of these malformed or unrelated hits.
        assertFalse(TideGate.targets(null,MARKER,BlockHitResult.miss(p,Direction.SOUTH,key)));
        assertFalse(TideGate.targets(null,MARKER,new BlockHitResult(p,Direction.NORTH,key,false)));
        assertFalse(TideGate.targets(null,MARKER,new BlockHitResult(p,Direction.SOUTH,key,true)));
        for(var direction : Direction.values())
            assertFalse(TideGate.targets(null,MARKER,new BlockHitResult(p,Direction.SOUTH,key.relative(direction),false)));
    }
}
