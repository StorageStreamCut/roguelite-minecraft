package dev.lastcitadel.client;

/** Only a shared binding needs disambiguation. A short press belongs to the menu, a hold to the list. */
final class MenuPress {
    static final long HOLD_MS = 250;
    private long started = -1;
    private boolean down;

    boolean update(boolean clicked, boolean held, boolean shared, boolean available, long now) {
        boolean edge = clicked && !down;
        down = held;
        if (!available) {
            started = -1;
            return false;
        }
        if (!shared) {
            started = -1;
            return edge;
        }
        if (edge) started = now;
        if (held || started < 0) return false;
        boolean tapped = now - started < HOLD_MS;
        started = -1;
        return tapped;
    }

    boolean waiting(long now) {
        // Hide the initial frame before the first tick. A hold that began outside this context
        // must stay with vanilla, even when a party or a route becomes available under it.
        return started < 0 ? !down : now - started < HOLD_MS;
    }

    void reset() {
        started = -1;
        down = false;
    }
}
