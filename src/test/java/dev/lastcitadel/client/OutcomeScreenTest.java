package dev.lastcitadel.client;

import java.util.List;
import java.util.UUID;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class OutcomeScreenTest {
    @ParameterizedTest
    @EnumSource(value = Result.class, names = {"VICTORY", "DEFEAT", "DISCONNECTED", "INVALID_ROOM"})
    void delayedCommandDoesNotReplacePersonalOutcome(Result result) {
        UUID hero = UUID.randomUUID();
        var party = new PartySnapshot(UUID.randomUUID(), hero, KINGDOM, Difficulty.NORMAL,
                List.of(new Member(hero, "Citadel", id("warrior"), false, true, Life.ALIVE, CombatSnapshot.EMPTY_COMBAT)),
                List.of());
        String reward = result == Result.VICTORY ? "Клинок павшей короны" : "";
        var end = new View(NONE, 45, party, RunSnapshot.LOBBY, Panel.RESULT, result, reward, List.of());
        var screen = new OutcomeScreen(end);
        UUID late = UUID.randomUUID();
        screen.update(new View(late, 45, party, RunSnapshot.LOBBY, Panel.RESULT, Result.STALE, reward, List.of()));
        assertEquals(result, screen.view.result());
        assertEquals(reward, screen.view.message());
        assertEquals(late, screen.notice.request());
        assertEquals(Words.result(Result.STALE), screen.notice.visible(0));
        screen.update(end);
        assertEquals(result, screen.view.result());
        assertEquals(Words.result(Result.STALE), screen.notice.visible(79));
        assertEquals("", screen.notice.visible(80));

        UUID duplicate = UUID.randomUUID();
        screen.update(new View(duplicate, 45, party, RunSnapshot.LOBBY, Panel.RESULT, Result.DUPLICATE, reward, List.of()));
        assertEquals(result, screen.view.result());
        assertEquals(duplicate, screen.view.requestId());
        assertEquals(Words.result(Result.DUPLICATE), screen.notice.visible(0));
        screen.update(new View(UUID.randomUUID(), 45, party, RunSnapshot.LOBBY, Panel.RESULT, result, reward, List.of()));
        assertEquals(result, screen.view.result());
        assertEquals(ScreenNotice.CLEAR, screen.notice);
    }
}
