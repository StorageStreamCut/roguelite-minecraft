package dev.lastcitadel.client;

import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class ChoiceKeyTest {
    @Test void reviveFocusTracksRecipientAcrossChangesToPriceAndLabel() {
        var ally = UUID.randomUUID();
        var original = ChoiceKey.of(new Option(id("revive"), "A", "", EMPTY, 10, true, ally));
        assertEquals(original, ChoiceKey.of(new Option(id("revive"), "B", "", EMPTY, 12, false, ally)));
        assertNotEquals(original, ChoiceKey.of(new Option(id("revive"), "A", "", EMPTY, 10, true, UUID.randomUUID())));
        assertNotEquals(original, ChoiceKey.of(new Option(id("other"), "A", "", EMPTY, 10, true, ally)));
    }
}
