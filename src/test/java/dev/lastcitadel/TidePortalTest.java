package dev.lastcitadel;

import dev.lastcitadel.gameplay.TideGate;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class TidePortalTest {
    private static final BlockPos MARKER = new BlockPos(0, 90, -104);

    @Test void markerAndOpeningUseWorldCoordinatesExactlyOnce() {
        var at = TidewatchLobby.portal().at();
        assertEquals(MARKER, new BlockPos(at.x(), at.y(), at.z()));
        assertEquals("kingdom", TidewatchLobby.portal().tag());
        var centre = TidePortal.centre(MARKER);
        assertEquals(.5, centre.x);
        assertEquals(-106, centre.z);
        assertTrue(TideGate.inside(MARKER, centre));
        assertEquals(centre.add(17, 7, -21), TidePortal.centre(MARKER.offset(17, 7, -21)));
    }

    @Test void eventCannotSubstituteTheOppositeFaceAnotherCellOrAMiss() {
        Vec3 p = TidePortal.centre(MARKER);
        var cell = BlockPos.containing(p.x, p.y, p.z - .01);
        var trace = new BlockHitResult(p, Direction.SOUTH, cell, false);
        assertTrue(TidePortal.sameFace(trace, trace));
        assertFalse(TidePortal.sameFace(BlockHitResult.miss(p, Direction.SOUTH, cell), trace));
        assertFalse(TidePortal.sameFace(trace, BlockHitResult.miss(p, Direction.SOUTH, cell)));
        assertFalse(TidePortal.sameFace(trace, new BlockHitResult(p, Direction.SOUTH, cell, true)));
        // A client point does not move the ray or decide whether the server hit the aperture.
        assertTrue(TidePortal.sameFace(new BlockHitResult(p.add(12, 0, 0), Direction.SOUTH, cell, false), trace));
        assertFalse(TidePortal.sameFace(new BlockHitResult(p, Direction.SOUTH, cell, true), trace));
        for (var dir : Direction.values()) {
            assertFalse(TidePortal.sameFace(new BlockHitResult(p, Direction.SOUTH, cell.relative(dir), false), trace));
            if (dir != Direction.SOUTH) {
                var other = new BlockHitResult(p, dir, cell, false);
                assertFalse(TidePortal.sameFace(trace, other));
                assertFalse(TidePortal.sameFace(other, trace));
            }
        }
    }
}
