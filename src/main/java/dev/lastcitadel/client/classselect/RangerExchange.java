package dev.lastcitadel.client.classselect;

import dev.lastcitadel.client.animation.ClassFigure.Layer;

/** C-R05 reserves the middle of stab for combat. A second press retraces the current handoff. */
record RangerExchange(boolean dagger, boolean drawing, long started) {
    private static final long SWAP = 1180, RECOVER = 2120;

    static RangerExchange bow() { return new RangerExchange(false, false, -SWAP); }

    RangerExchange toggle(long now) {
        long elapsed = now - started;
        if (elapsed < SWAP) return new RangerExchange(!dagger, drawing, now - (SWAP - elapsed));
        return new RangerExchange(!dagger, !dagger, now);
    }

    Layer sample(long now) {
        long elapsed = Math.max(0, now - started);
        if (elapsed >= SWAP)
            return new Layer(dagger ? "dagger_idle" : "idle", elapsed - SWAP, 1);
        long offset = dagger == drawing ? elapsed : SWAP - elapsed;
        return new Layer("stab", (drawing ? 0 : RECOVER) + offset, 1);
    }
}
