package dev.lastcitadel.core;

import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class PracticeBoundaryTest {
    @Test void theYardUsesFeetRelativeToThePlacedMarkerAndExclusiveUpperBounds() {
        var m = new Marker(MarkerType.TRAINING, new Point(815, 19, -702), "training");
        var origin = new Vec3(815, 19, -702);
        assertTrue(PracticeLoans.inside(m, origin.add(-9, -1, -6)));
        assertTrue(PracticeLoans.inside(m, origin.add(3.999, 3.999, 6.999)));
        assertFalse(PracticeLoans.inside(m, origin.add(-9.001, 0, 0)));
        assertFalse(PracticeLoans.inside(m, origin.add(0, -1.001, 0)));
        assertFalse(PracticeLoans.inside(m, origin.add(0, 0, -6.001)));
        assertFalse(PracticeLoans.inside(m, origin.add(4, 0, 0)));
        assertFalse(PracticeLoans.inside(m, origin.add(0, 4, 0)));
        assertFalse(PracticeLoans.inside(m, origin.add(0, 0, 7)));
        assertFalse(PracticeLoans.inside(m, new Vec3(-37, 83, -30)));
    }
}
