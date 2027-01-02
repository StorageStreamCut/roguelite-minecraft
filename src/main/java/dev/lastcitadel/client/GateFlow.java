package dev.lastcitadel.client;

/** Integrate speed instead of multiplying world time, so toggling ready never jumps a wave. */
final class GateFlow {
    private int charge;
    private double previous, seconds;

    void tick(boolean allReady) {
        charge = Math.clamp(charge + (allReady ? 1 : -1), 0, 12);
        previous = seconds;
        seconds += .05 * MenuMotion.ease(charge, 12);
    }

    double offset(float partial) {
        return previous + (seconds - previous) * Math.clamp(partial, 0, 1);
    }

    void reset() {
        charge = 0;
        previous = seconds = 0;
    }
}
