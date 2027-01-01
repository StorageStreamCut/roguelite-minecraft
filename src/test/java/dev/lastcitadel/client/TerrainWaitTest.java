package dev.lastcitadel.client;

import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class TerrainWaitTest {
    private final UUID run = UUID.randomUUID();
    private final TerrainWait wait = new TerrainWait();

    private RunSnapshot snapshot(Phase phase, int node) {
        return new RunSnapshot(run, phase, 0, node, node + 1, 0, ObjectiveSnapshot.IDLE, List.of());
    }

    @Test void travelTimeAndRepeatedSnapshotsDoNotConsumeOrRenewTheArrivalWindow() {
        var loading = snapshot(Phase.STARTING, -1);
        var battle = snapshot(Phase.ACTIVE_NODE, 0);
        assertFalse(wait.active());
        assertFalse(wait.timedOut(60_000));
        assertTrue(wait.arrive(loading, battle, 60_000));
        assertTrue(wait.active());
        for (int i = 1; i <= 80; i++) assertTrue(wait.arrive(loading, battle, 60_000 + i * 30));
        assertFalse(wait.timedOut(63_000));
        assertFalse(wait.timedOut(69_999));
        assertTrue(wait.timedOut(70_000));
    }

    @Test void aFasterLeaderCanStartAnotherTransitionDuringRendering() {
        var loading = snapshot(Phase.TRANSITION, 1);
        assertTrue(wait.arrive(loading, snapshot(Phase.ROUTE_SELECTION, 4), 200));
        wait.depart();
        assertFalse(wait.active());
        assertFalse(wait.timedOut(10_300));
        assertTrue(wait.arrive(snapshot(Phase.TRANSITION, 4), snapshot(Phase.ACTIVE_NODE, 8), 11_000));
        assertFalse(wait.timedOut(20_999));
        assertTrue(wait.timedOut(21_000));
    }

    @Test void anInstantRestStillNeedsTheNewSectionWhileThePortalsOpen() {
        var loading = snapshot(Phase.TRANSITION, 1);
        assertTrue(wait.arrive(loading, snapshot(Phase.NODE_CLEARED, 4), 200));
        assertTrue(wait.arrive(loading, snapshot(Phase.ROUTE_SELECTION, 4), 800));
        assertTrue(wait.timedOut(10_200));
        assertTrue(new TerrainWait().arrive(loading, snapshot(Phase.ROUTE_SELECTION, 4), 800));
    }

    @Test void aStationInANewRoomOnTheSameStarWaitsForTerrainOnce() {
        var loading = snapshot(Phase.TRANSITION, 1);
        for (String name : List.of("market", "treasure")) {
            var station = new RunSnapshot(run, Phase.ACTIVE_NODE, 0, 1, 2, 20,
                    new ObjectiveSnapshot(id(name), "", 0, 0, 0, 0, 0), List.of());
            assertTrue(wait.arrive(loading, station, 100));
            assertTrue(wait.arrive(loading, snapshot(Phase.ROUTE_SELECTION, 1), 200));
            assertTrue(wait.timedOut(10_100));
            wait.depart();
        }
    }

    @Test void oldRoomsOtherRunsAndTerminalStatesDoNotStartAWait() {
        var loading = snapshot(Phase.TRANSITION, 1);
        assertFalse(wait.arrive(loading, snapshot(Phase.ACTIVE_NODE, 1), 0));
        assertFalse(wait.arrive(loading, RunSnapshot.LOBBY, 1));
        assertFalse(wait.arrive(loading, snapshot(Phase.RETURNING, 4), 2));
        var other = new RunSnapshot(UUID.randomUUID(), Phase.ACTIVE_NODE, 0, 4, 3, 0, ObjectiveSnapshot.IDLE, List.of());
        assertFalse(wait.arrive(loading, other, 3));
        assertFalse(wait.arrive(snapshot(Phase.RETURNING, 1), snapshot(Phase.ACTIVE_NODE, 4), 4));
        assertFalse(wait.active());
    }
}
