package dev.lastcitadel.client;

import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class PartyHintTest {
    private Member player(boolean selected, boolean ready) {
        return new Member(NONE, "Player", selected ? id("warrior") : EMPTY,
                ready, true, Life.ALIVE, CombatSnapshot.EMPTY_COMBAT);
    }

    @Test void personalStepsComeBeforeTheGroupGate() {
        assertTrue(Words.partyHint(player(false, false), Phase.LOBBY, true, Panel.PARTY).contains("класс"));
        assertTrue(Words.partyHint(player(true, false), Phase.LOBBY, false, Panel.PARTY).contains("Я готов"));
        assertTrue(Words.partyHint(player(true, true), Phase.LOBBY, true, Panel.PORTAL).contains("остальных"));
    }

    @Test void onlyAReadyLeaderAtTheGateIsPromptedToStart() {
        var me = player(true, true);
        assertTrue(Words.partyHint(me, Phase.READY, true, Panel.PARTY).contains("ПКМ"));
        assertTrue(Words.partyHint(me, Phase.READY, true, Panel.PORTAL).contains("Начать"));
        assertTrue(Words.partyHint(me, Phase.READY, false, Panel.PORTAL).contains("лидера"));
    }
}
