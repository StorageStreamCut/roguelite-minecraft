package dev.lastcitadel.client;

import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class RewardReceiptTest {
    private final UUID run = UUID.randomUUID(), owner = UUID.randomUUID();
    private final Option gift = new Option(id("might"), "Сила", "", EMPTY, 0, true, NONE);
    private final RewardReceipt receipt = new RewardReceipt();

    private View snapshot(UUID request, Panel panel, Phase phase, int node, Result result) {
        return new View(request, 8, new PartySnapshot(owner, owner, KINGDOM, Difficulty.NORMAL, List.of(), List.of()),
                new RunSnapshot(run, phase, 0, node, 2, 36, ObjectiveSnapshot.IDLE, List.of()), panel, result,
                "", panel == Panel.REWARD ? List.of(gift) : List.of());
    }

    @Test void collapseKeepsTheChoiceInTheSameRoomOnly() {
        var offer = snapshot(NONE, Panel.REWARD, Phase.NODE_CLEARED, 3, Result.OK);
        var selected = ChoiceKey.of(gift);
        receipt.receive(offer);
        receipt.fold(selected);
        receipt.receive(snapshot(UUID.randomUUID(), Panel.NONE, Phase.NODE_CLEARED, 3, Result.OK));
        receipt.receive(offer);
        assertEquals(selected, receipt.reopen());
        assertNull(receipt.reopen());
        receipt.fold(selected);
        receipt.receive(snapshot(NONE, Panel.REWARD, Phase.NODE_CLEARED, 4, Result.OK));
        assertNull(receipt.reopen());
    }

    @Test void onlyTheServerReplyToTheSelectedCardMayShowTheGrant() {
        var offer = snapshot(NONE, Panel.REWARD, Phase.NODE_CLEARED, 3, Result.OK);
        receipt.receive(offer);
        var claim = offer.intent(Verb.REWARD, NONE, gift.id(), 0);
        receipt.sent(offer, claim);
        receipt.receive(offer);
        assertFalse(receipt.visible());
        receipt.receive(snapshot(claim.requestId(), Panel.NONE, Phase.NODE_CLEARED, 3, Result.OK));
        receipt.receive(snapshot(NONE, Panel.NONE, Phase.ROUTE_SELECTION, 3, Result.OK));
        assertEquals(gift, receipt.granted());
        assertTrue(receipt.visible());
        for (int i = 0; i < 70; i++) receipt.tick();
        assertFalse(receipt.visible());
    }

    @Test void rejectionAndEscapeAreNotExpiryAndFeedbackDoesNotFollowToTheNextRoom() {
        var offer = snapshot(NONE, Panel.REWARD, Phase.NODE_CLEARED, 3, Result.OK);
        receipt.receive(offer);
        var claim = offer.intent(Verb.REWARD, NONE, gift.id(), 0);
        receipt.sent(offer, claim);
        receipt.receive(snapshot(claim.requestId(), Panel.REWARD, Phase.NODE_CLEARED, 3, Result.UNAVAILABLE));
        receipt.receive(snapshot(UUID.randomUUID(), Panel.NONE, Phase.NODE_CLEARED, 3, Result.OK));
        assertFalse(receipt.visible());
        receipt.receive(snapshot(NONE, Panel.NONE, Phase.ROUTE_SELECTION, 3, Result.OK));
        assertTrue(receipt.visible());
        assertNull(receipt.granted());
        receipt.receive(snapshot(NONE, Panel.NONE, Phase.ACTIVE_NODE, 4, Result.OK));
        assertFalse(receipt.visible());
    }
}
