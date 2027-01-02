package dev.lastcitadel.gameplay.tavern;

import java.util.List;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.gameplay.tavern.Meal.*;
import static org.junit.jupiter.api.Assertions.*;

final class MealTest {
    private static final String HOLT = Role.HOLT.npcId();
    private final UUID first = new UUID(6, 1), second = new UUID(6, 2), run = new UUID(6, 3);
    private final TrialOrders orders = new TrialOrders();

    @Test void menuIsClosedAndOnlyTheInnkeeperOffersIt() {
        assertEquals("lastcitadel:npc/copper_star/innkeeper", HOLT);
        assertEquals(List.of(STEW, BREW, PIE), Meal.offers(HOLT));
        assertEquals(3, Set.of(STEW.offerId, BREW.offerId, PIE.offerId).size());
        assertEquals(3, Set.of(STEW.effect, BREW.effect, PIE.effect).size());
        assertThrows(UnsupportedOperationException.class, () -> Meal.offers(HOLT).clear());
        for (Role role : Role.values()) {
            if (role != Role.HOLT) assertTrue(Meal.offers(role.npcId()).isEmpty());
        }
        for (Meal item : Meal.values()) {
            assertSame(item, Meal.find(HOLT, item.offerId).orElseThrow());
            assertTrue(item.durationTicks > 0 && item.durationTicks <= 600);
            assertTrue(item.amount > 0 && item.amount <= 10);
            assertFalse(item.description().isBlank());
        }
        assertFalse(orders.select(first, 0, Role.FEB.npcId(), STEW.offerId));
        assertFalse(orders.select(first, 0, HOLT, "lastcitadel:copper_star/free"));
        assertTrue(Meal.find(null, null).isEmpty());
    }

    @Test void twoGuestsReserveReplaceAndConsumeOnlyOnce() {
        assertTrue(orders.select(first, 0, HOLT, STEW.offerId));
        assertTrue(orders.select(second, 0, HOLT, PIE.offerId));
        assertFalse(orders.select(first, 1, HOLT, STEW.offerId));
        assertFalse(orders.select(first, 0, HOLT, BREW.offerId));
        assertTrue(orders.select(first, 1, HOLT, BREW.offerId));
        assertFalse(orders.select(first, 2, HOLT, PIE.offerId));
        assertSame(PIE, orders.get(second).choice());
        assertTrue(orders.consume(first, new UUID(0, 0)).isEmpty());
        assertSame(BREW, orders.consume(first, run).orElseThrow());
        assertNull(orders.get(first).choice());
        assertFalse(orders.select(first, 3, HOLT, STEW.offerId));
        assertTrue(orders.consume(first, run).isEmpty());
        assertTrue(orders.consume(first, new UUID(6, 4)).isEmpty());
        assertSame(PIE, orders.consume(second, run).orElseThrow());
        assertTrue(orders.consume(second, run).isEmpty());
    }

    @Test void cancellationExitAndReturnDoNotCarryABonus() {
        assertTrue(orders.select(first, 0, HOLT, PIE.offerId));
        assertFalse(orders.cancel(first, 0));
        assertTrue(orders.cancel(first, 1));
        assertFalse(orders.select(first, 0, HOLT, PIE.offerId));
        assertTrue(orders.consume(first, run).isEmpty());
        orders.clear(first);
        assertTrue(orders.select(first, 0, HOLT, BREW.offerId));
        orders.clear(first);
        assertTrue(orders.consume(first, run).isEmpty());
    }
}
