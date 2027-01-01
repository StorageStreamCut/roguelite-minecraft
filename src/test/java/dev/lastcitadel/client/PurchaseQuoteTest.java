package dev.lastcitadel.client;

import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class PurchaseQuoteTest {
    private final UUID run = UUID.randomUUID(), a = UUID.randomUUID(), b = UUID.randomUUID();

    private Option revive(UUID target, int price, boolean enabled) {
        return new Option(id("revive"), "Возродить", "", EMPTY, price, enabled, target);
    }

    private View shop(long revision, int coins, Option... options) {
        return new View(NONE, revision, new PartySnapshot(a, a, KINGDOM, Difficulty.NORMAL, List.of(), List.of()),
                new RunSnapshot(run, Phase.ACTIVE_NODE, 0, 6, 3, coins, ObjectiveSnapshot.IDLE, List.of()),
                Panel.SHOP, Result.OK, "", List.of(options));
    }

    @Test void quoteBindsRecipientAndBalanceEvenIfTheTwoLabelsMatch() {
        var first = revive(a, 15, true);
        var second = revive(b, 15, true);
        var quote = PurchaseQuote.of(shop(4, 36, first, second), second);
        assertTrue(quote.matches(shop(4, 36, second, first)));
        assertFalse(quote.matches(shop(4, 36, first)));
        assertFalse(quote.matches(shop(5, 36, first, second)));
        assertFalse(quote.matches(shop(4, 16, first, second)));
        assertFalse(quote.matches(shop(4, 36, revive(b, 16, true))));
        assertFalse(quote.matches(shop(4, 36, revive(b, 15, false))));
        assertFalse(PurchaseQuote.of(shop(4, 10, second), second).matches(shop(4, 10, second)));
        assertEquals(Verb.REVIVE, PurchaseQuote.verb(second, run));
        assertEquals(Verb.EVENT, PurchaseQuote.verb(revive(run, 0, true), run));
        assertEquals(Verb.BUY, PurchaseQuote.verb(revive(NONE, 13, true), run));
    }

    @Test void graphicsAndWidgetEdgesDifferByAtMostHalfAGuiPixel() {
        for (int w : new int[]{320, 427, 480, 640, 853, 1280, 1920}) for (int h : new int[]{240, 270, 360, 720, 1080}) {
            var viewport = UiViewport.panel(w, h, 262, 140);
            assertEquals(w / 2f, viewport.x(131), .5001f);
            assertEquals(h / 2f, viewport.y(70), .5001f);
            assertTrue(viewport.x(0) >= 0 && viewport.x(262) <= w);
            assertTrue(viewport.y(0) >= 0 && viewport.y(140) <= h);
        }
    }
}
