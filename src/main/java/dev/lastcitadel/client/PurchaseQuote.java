package dev.lastcitadel.client;

import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;

/** A confirmation is valid only for the exact offer and shared balance the buyer read. */
record PurchaseQuote(UUID party, UUID run, int node, long revision, int wallet, Panel panel, Option offer) {
    static PurchaseQuote of(View view, Option offer) {
        return new PurchaseQuote(view.party().partyId(), view.run().runId(), view.run().current(),
                view.revision(), view.run().wallet(), view.panel(), offer);
    }

    boolean matches(View view) {
        return offer.enabled() && wallet >= offer.price() && view.options().contains(offer)
                && equals(of(view, offer));
    }

    static Verb verb(Option offer, UUID run) {
        if (offer.target().equals(NONE)) return Verb.BUY;
        return offer.target().equals(run) ? Verb.EVENT : Verb.REVIVE;
    }
}
