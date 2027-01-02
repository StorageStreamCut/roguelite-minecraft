package dev.lastcitadel.gameplay.tavern;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

/**
 * Test double for A's next-run slot. One instance per test server, called on its main thread.
 * No wallet, player attributes, potions, persistence, real START hooks or rewards.
 */
final class TrialOrders {
    record Slot(int revision, Meal choice, boolean replaced, UUID run) {
        static final Slot EMPTY = new Slot(0, null, false, null);
    }

    private final Map<UUID, Slot> orders = new HashMap<>();

    Slot get(UUID player) { return orders.getOrDefault(player, Slot.EMPTY); }

    boolean select(UUID player, int expected, String npcId, String offerId) {
        var before = get(player);
        var meal = Meal.find(npcId, offerId).orElse(null);
        if (meal == null || before.run != null || before.revision != expected
                || before.choice == meal || before.replaced) return false;
        orders.put(player, new Slot(expected + 1, meal, before.choice != null, null));
        return true;
    }

    boolean cancel(UUID player, int expected) {
        var before = get(player);
        if (before.run != null || before.revision != expected || before.choice == null) return false;
        orders.put(player, new Slot(expected + 1, null, false, null));
        return true;
    }

    /** Called only by the explicit test for a simulated, confirmed start. Never by a menu. */
    Optional<Meal> consume(UUID player, UUID run) {
        var before = get(player);
        if (run == null || run.equals(new UUID(0, 0)) || before.run != null) return Optional.empty();
        orders.put(player, new Slot(before.revision + 1, null, false, run));
        return Optional.ofNullable(before.choice);
    }

    void clear(UUID player) { orders.remove(player); }
}
