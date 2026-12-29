package dev.lastcitadel.gameplay;

import static dev.lastcitadel.gameplay.Hero.*;

/** Immutable deadlines, shared server clock across rooms. */
record Skills(Hero hero, long firstReady, long secondReady, long protectedUntil, boolean hardened) {
    static Skills start(Hero hero) { return new Skills(hero, 0, 0, 0, false); }

    int firstLeft(long tick) { return (int)Math.max(0, firstReady - tick); }
    int secondLeft(long tick) { return (int)Math.max(0, secondReady - tick); }
    boolean guarding(long tick) { return tick < protectedUntil; }

    Skills cast(int slot, long tick, double multiplier) {
        if (slot == 0 && tick >= firstReady)
            return new Skills(hero, tick + Math.round(hero.ticks("first") * multiplier), secondReady, protectedUntil, hardened);
        if (slot == 1 && tick >= secondReady)
            return new Skills(hero, firstReady, tick + Math.round(hero.ticks("second") * multiplier),
                    hero == WARRIOR || hero == RANGER ? tick + hero.ticks("duration") : 0, hardened);
        return this;
    }

    Skills accelerate(int ticks) {
        return new Skills(hero, Math.max(0, firstReady - ticks), Math.max(0, secondReady - ticks), protectedUntil, hardened);
    }

    Skills block() { return hardened || hero != WARRIOR ? this : charge(true); }
    Skills hit() { return hardened ? charge(false) : this; }
    private Skills charge(boolean charged) { return new Skills(hero, firstReady, secondReady, protectedUntil, charged); }
    float incoming(float damage, long tick) {
        return !guarding(tick) ? damage : hero == RANGER ? 0 : damage * WARRIOR.value("defence");
    }
    float outgoing(float damage) { return hardened ? damage * WARRIOR.value("power") : damage; }
}
