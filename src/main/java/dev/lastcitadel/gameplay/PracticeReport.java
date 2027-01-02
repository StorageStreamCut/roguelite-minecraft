package dev.lastcitadel.gameplay;

/** Server-side, personal result. No player, party, world or mutable collections escape the session. */
public record PracticeReport(
        double dps, double total, long hits,
        double weapon, double first, double second, double passive,
        long criticalHits, double criticalDamage,
        long firstCasts, long secondCasts, long procs,
        long blocks, double blocked, double healed, double graceHealing,
        long controls, long dodges, int firstLeft, int secondLeft,
        String effect) {
    public static final int WINDOW_TICKS = 100;
}
