package dev.lastcitadel.client;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class MenuPressTest {
    private final MenuPress input = new MenuPress();

    @Test void shortSharedPressOpensOnlyOnceOnReleaseIncludingWithinOneTick() {
        assertFalse(input.update(true, true, true, true, 0));
        assertTrue(input.waiting(80));
        assertTrue(input.update(false, false, true, true, 80));
        assertFalse(input.update(false, false, true, true, 90));
        assertTrue(input.update(true, false, true, true, 110));
    }

    @Test void longSharedPressKeepsTheListEvenOnAutoRepeat() {
        assertFalse(input.update(true, true, true, true, 0));
        assertFalse(input.waiting(MenuPress.HOLD_MS));
        assertFalse(input.update(true, true, true, true, 350));
        assertFalse(input.waiting(360));
        assertFalse(input.update(false, false, true, true, 380));
    }

    @Test void holdingBeforeTheMenuBecomesAvailableNeverHidesTheListOrOpensAMenu() {
        assertTrue(input.waiting(0)); // Key event before the first tick.
        assertFalse(input.update(true, true, true, false, 1));
        assertFalse(input.update(false, true, true, true, 55));
        assertFalse(input.waiting(60));
        assertFalse(input.update(true, true, true, true, 350));
        assertFalse(input.waiting(380));
        assertFalse(input.update(false, false, true, true, 400));
        assertTrue(input.update(true, false, true, true, 440));
    }

    @Test void aReboundKeyOpensImmediatelyAndAnInterruptedPressIsDiscarded() {
        assertTrue(input.update(true, true, false, true, 0));
        assertFalse(input.update(true, true, false, true, 40));
        input.reset();
        assertFalse(input.update(true, true, true, true, 100));
        assertFalse(input.update(true, true, true, false, 130));
        assertFalse(input.update(false, false, true, true, 140));
        assertFalse(input.update(true, false, false, false, 200));
        assertFalse(input.update(false, false, false, true, 230));
    }
}
