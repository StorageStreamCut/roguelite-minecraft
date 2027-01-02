package dev.lastcitadel.gameplay;

import java.util.Arrays;
import static dev.lastcitadel.gameplay.PracticeReport.WINDOW_TICKS;

/** One instance per visit. Each bucket is valid only for the exact tick stamped on it. */
final class PracticeMeter {
    enum Source { WEAPON, FIRST, SECOND, PASSIVE }
    private final long[] ticks = new long[WINDOW_TICKS];
    private final double[] damage = new double[WINDOW_TICKS];
    private double weapon, first, second, passive, criticalDamage, blocked, healed, graceHealing;
    private long hits, crits, firstCasts, secondCasts, procs, blocks, controls, dodges;
    private String effect = "";

    PracticeMeter() { Arrays.fill(ticks, -1L); }

    /**
     * The amount is the observed HP delta after mitigation. A bonus multiplier is used only
     * to split that delta between the strike and the passive, never to inflate the total.
     */
    void hit(long tick, Source source, double actual, double multiplier, boolean critical) {
        if (tick < 0 || !Double.isFinite(actual) || actual <= 0 ||
                !Double.isFinite(multiplier) || multiplier < 1) return;
        int i = Math.floorMod(tick, WINDOW_TICKS);
        if (ticks[i] != tick) {
            ticks[i] = tick;
            damage[i] = 0;
        }
        damage[i] += actual;
        hits++;
        if (critical) {
            crits++;
            criticalDamage += actual;
        }
        double base = actual / multiplier;
        if (multiplier > 1) {
            passive += actual - base;
            procs++;
        }
        switch (source) {
            case WEAPON -> weapon += base;
            case FIRST -> first += base;
            case SECOND -> second += base;
            case PASSIVE -> passive += base;
        }
    }

    void cast(int slot) {
        if (slot == 0) firstCasts++;
        else if (slot == 1) secondCasts++;
    }

    void effect(String text) { effect = text; }
    void proc() { procs++; }
    void control() { controls++; }
    void dodge() { dodges++; }

    void block(double amount) {
        if (!Double.isFinite(amount) || amount <= 0) return;
        blocks++;
        blocked += amount;
    }

    void heal(double amount, boolean grace) {
        if (!Double.isFinite(amount) || amount <= 0) return;
        healed += amount;
        if (grace) graceHealing += amount;
    }

    PracticeReport report(long now, Skills skills) {
        double recent = 0;
        for (int i = 0; i < WINDOW_TICKS; i++) {
            if (ticks[i] >= 0 && ticks[i] <= now && now - ticks[i] < WINDOW_TICKS)
                recent += damage[i];
        }
        return new PracticeReport(recent * 20 / WINDOW_TICKS, weapon + first + second + passive, hits,
                weapon, first, second, passive, crits, criticalDamage, firstCasts, secondCasts, procs,
                blocks, blocked, healed, graceHealing, controls, dodges, skills.firstLeft(now), skills.secondLeft(now), effect);
    }
}
