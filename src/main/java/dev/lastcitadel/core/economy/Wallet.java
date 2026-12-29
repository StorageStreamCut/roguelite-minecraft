package dev.lastcitadel.core.economy;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import java.util.function.BooleanSupplier;

/** One instance per run. All calls are serialized by the owning logical server thread. */
public final class Wallet {
    private final int limit;
    private final Set<UUID> settled = new HashSet<>();
    private boolean busy;
    private int coins;

    public Wallet(int limit) {
        if (limit <= 0) throw new IllegalArgumentException("Invalid cap");
        this.limit = limit;
    }
    public int balance() { return coins; }
    public boolean credit(UUID source, int amount) {
        if (busy || source == null || amount <= 0 || amount > limit - coins || !settled.add(source)) return false;
        coins += amount;
        return true;
    }
    public boolean purchase(UUID source, int price, BooleanSupplier grant) {
        if (busy || source == null || price < 0 || price > coins || settled.contains(source)) return false;
        busy = true;
        try {
            if (!grant.getAsBoolean()) return false;
            coins -= price;
            settled.add(source);
            return true;
        } finally {
            busy = false;
        }
    }
}
