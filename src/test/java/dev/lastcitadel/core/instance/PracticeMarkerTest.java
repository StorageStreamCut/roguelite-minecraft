package dev.lastcitadel.core.instance;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.fixture.Fixtures;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class PracticeMarkerTest {
    @Test void takesThePlacedMarkerWithoutRemovingItFromTheValidatedPlan() {
        var world = TidewatchLobby.attach(Fixtures.manifest());
        var plan = Plans.lobby(world, TidewatchLobby.origin());
        var stations = new ArrayList<>(plan.markers());
        var yard = MinecraftPlatform.takeTrainingMarker(stations);
        assertEquals(new Marker(MarkerType.TRAINING, new Point(-37, 83, -30), "training"), yard);
        assertTrue(stations.contains(TidewatchLobby.portal()));
        assertFalse(stations.contains(yard));
        assertTrue(plan.markers().contains(yard));
        assertEquals(plan.markers().size() - 1, stations.size());
    }

    @Test void absentDuplicateOrMistaggedTrainingYieldsNoPermissionOrStation() {
        var marker = new Marker(MarkerType.TRAINING, new Point(29, 100, -12), "training");
        var bad = new Marker(marker.type(), marker.at(), "other");
        for (var input : List.of(List.<Marker>of(), List.of(marker, marker), List.of(bad), List.of(marker, bad))) {
            var stations = new ArrayList<>(input);
            assertNull(MinecraftPlatform.takeTrainingMarker(stations));
            assertTrue(stations.isEmpty());
        }
    }
}
