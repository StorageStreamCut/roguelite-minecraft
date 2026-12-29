package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.ProfileStore.Profile;
import java.util.Set;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class RegaliaTest {
    @Test void boardMapsOnlySupportedChallengesToDistinctOrnaments() throws Exception {
        assertEquals(2, Regalia.CHALLENGES.size());
        assertEquals(2, Regalia.COSMETICS.size());
        assertEquals(Set.of(id("no_deaths"),id("no_merchants")),
                Regalia.CHALLENGES.stream().map(c -> c.display().id()).collect(Collectors.toSet()));
        var ids = Regalia.COSMETICS.stream().map(d -> d.id()).collect(Collectors.toSet());
        assertEquals(2, ids.size());
        assertEquals(ids, Regalia.CHALLENGES.stream().map(c -> c.cosmetic()).collect(Collectors.toSet()));
        var cards = new java.util.ArrayList<>(Regalia.COSMETICS);
        Regalia.CHALLENGES.forEach(c -> cards.add(c.display()));
        for (var card : cards) {
            assertFalse(card.name().isBlank());
            assertFalse(card.description().isBlank());
            try (var in=getClass().getResourceAsStream("/assets/lastcitadel/"+card.icon().getPath())) {
                assertNotNull(in,card.id().toString());
                var image = javax.imageio.ImageIO.read(in);
                assertEquals(16,image.getWidth());
                assertEquals(16,image.getHeight());
            }
        }
    }

    @Test void wornMustBeKnownAndOwned() {
        assertEquals(EMPTY, Regalia.selection(Profile.NEW));
        for (var ornament : Regalia.COSMETICS) {
            var key=ornament.id();
            assertEquals(key, Regalia.selection(new Profile(Set.of(),Set.of(key),Set.of(),key)));
            assertEquals(EMPTY, Regalia.selection(new Profile(Set.of(key),Set.of(),Set.of(),key)));
            assertEquals(EMPTY, Regalia.selection(new Profile(Set.of(),Set.of(key),Set.of(),EMPTY)));
        }
        var unknown=id("future");
        assertEquals(EMPTY, Regalia.selection(new Profile(Set.of(),Set.of(unknown),Set.of(),unknown)));
    }
}
