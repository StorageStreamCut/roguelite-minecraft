package dev.lastcitadel.client;

import static dev.lastcitadel.api.Contract.*;

/** A slow frame can consume several client ticks without compiling a single section. */
final class TerrainWait {
    private static final long TIMEOUT_MS = 10_000;
    private boolean active;
    private long started;

    // A faster leader may already be leaving a rest stop while we still render it.
    void depart() { active = false; }

    static boolean inRoom(Phase phase) {
        return phase == Phase.ACTIVE_NODE || phase == Phase.NODE_CLEARED || phase == Phase.ROUTE_SELECTION;
    }

    boolean arrive(RunSnapshot travel, RunSnapshot next, long now) {
        if ((travel.phase() != Phase.STARTING && travel.phase() != Phase.TRANSITION)
                || travel.runId().equals(NONE) || !travel.runId().equals(next.runId())
                || next.current() < 0 || next.current() == travel.current()) return false;
        // A rest can resolve before the first frame in the new room.
        if (!inRoom(next.phase())) return false;
        if (!active) {
            active = true;
            started = now;
        }
        return true;
    }

    boolean active() { return active; }
    boolean timedOut(long now) { return active && now - started >= TIMEOUT_MS; }
}
