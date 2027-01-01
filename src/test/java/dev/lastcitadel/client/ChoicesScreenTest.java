package dev.lastcitadel.client;

import dev.lastcitadel.core.profile.ProfileData;
import dev.lastcitadel.core.profile.Profiles;
import dev.lastcitadel.fixture.FixtureGameplay;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class ChoicesScreenTest {
    private final UUID player = new UUID(0, 7);
    private final Profiles profiles = new Profiles(new ProfileData(), new FixtureGameplay());

    @Test void wardrobeGoesFromEmptyToWearableAndBackToUnequipped() {
        var first = profiles.options(player, KINGDOM, Panel.TAILOR, EMPTY);
        assertTrue(ChoicesScreen.emptyWardrobe(Panel.TAILOR, first));
        assertFalse(ChoicesScreen.emptyWardrobe(Panel.CHALLENGES, first));

        profiles.unlock(player, id("test_relic_1"), Profiles.SURVIVOR);
        var unlocked = profiles.options(player, KINGDOM, Panel.TAILOR, EMPTY);
        assertFalse(ChoicesScreen.emptyWardrobe(Panel.TAILOR, unlocked));
        assertEquals(EMPTY, selected(Panel.TAILOR, unlocked).id());
        profiles.wear(player, id("test_cape"));
        var worn = profiles.options(player, KINGDOM, Panel.TAILOR, EMPTY);
        assertEquals(id("test_cape"), selected(Panel.TAILOR, worn).id());
        assertTrue(worn.getFirst().enabled());
        profiles.wear(player, EMPTY);
        assertEquals(unlocked, profiles.options(player, KINGDOM, Panel.TAILOR, EMPTY));
    }

    @Test void aDisabledShopOrEventOfferDoesNotMeanAlreadySelected() {
        for (var key : List.of(EMPTY, Profiles.SURVIVOR, Profiles.ASCETIC)) {
            var options = profiles.options(player, KINGDOM, Panel.CHALLENGES, key);
            var current = selected(Panel.CHALLENGES, options);
            assertEquals(key, current.id());
            assertFalse(ChoicesScreen.applied(Panel.SHOP, current));
            assertFalse(ChoicesScreen.applied(Panel.EVENT, current));
            assertFalse(ChoicesScreen.applied(Panel.RELICS, current));
        }
    }

    private Option selected(Panel panel, List<Option> options) {
        var selected = options.stream().filter(o -> ChoicesScreen.applied(panel, o)).toList();
        assertEquals(1, selected.size());
        return selected.getFirst();
    }

    @Test void decisionTimeUsesOnlyPositiveServerTicksAndRoundsUp() {
        assertEquals("", ChoicesScreen.decisionTime(0));
        assertTrue(ChoicesScreen.decisionTime(1).endsWith("00:01"));
        assertTrue(ChoicesScreen.decisionTime(20).endsWith("00:01"));
        assertTrue(ChoicesScreen.decisionTime(21).endsWith("00:02"));
        assertTrue(ChoicesScreen.decisionTime(1199).endsWith("01:00"));
    }
}
