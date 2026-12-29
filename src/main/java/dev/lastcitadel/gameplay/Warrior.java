package dev.lastcitadel.gameplay;

/** One immutable state per warrior. Deadlines use the same logical server clock across rooms. */
record Warrior(long ramReady, long bastionReady, long guardedUntil, boolean hardened) {
    static final Warrior START = new Warrior(0, 0, 0, false);
    static final int RAM_CD = 240, BASTION_CD = 500, GUARD = 100;

    int ramLeft(long tick) { return (int) Math.max(0, ramReady - tick); }
    int bastionLeft(long tick) { return (int) Math.max(0, bastionReady - tick); }
    boolean guarding(long tick) { return tick < guardedUntil; }

    Warrior cast(int slot, long tick) {
        if (slot == 0 && tick >= ramReady)
            return new Warrior(tick + RAM_CD, bastionReady, guardedUntil, hardened);
        if (slot == 1 && tick >= bastionReady)
            return new Warrior(ramReady, tick + BASTION_CD, tick + GUARD, hardened);
        return this;
    }

    Warrior block() { return hardened ? this : new Warrior(ramReady, bastionReady, guardedUntil, true); }
    Warrior hit() { return hardened ? new Warrior(ramReady, bastionReady, guardedUntil, false) : this; }
    float incoming(float damage, long tick) { return guarding(tick) ? damage * .5f : damage; }
    float outgoing(float damage) { return hardened ? damage * 1.5f : damage; }
}
