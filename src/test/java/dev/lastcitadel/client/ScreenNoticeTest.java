package dev.lastcitadel.client;

import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class ScreenNoticeTest {
    @Test void walletRefreshInTheSameTickKeepsTheOriginalFailureAndItsDeadline() {
        var id = UUID.randomUUID();
        var notice = ScreenNotice.CLEAR.receive(id, Result.NOT_FOUND, 10)
                .receive(NONE, Result.OK, 10).receive(NONE, Result.OK, 75);
        assertEquals(id, notice.request());
        assertEquals(Result.NOT_FOUND, notice.result());
        assertEquals(Words.result(Result.NOT_FOUND), notice.visible(89));
        assertEquals("", notice.visible(90));
    }

    @Test void laterReplyReplacesAnErrorAndSuccessDismissesIt() {
        var retry = UUID.randomUUID();
        var error = ScreenNotice.timeout(UUID.randomUUID(), 8).receive(retry, Result.STALE, 10);
        assertEquals(retry, error.request());
        assertEquals(Words.result(Result.STALE), error.visible(11));
        assertSame(ScreenNotice.CLEAR, error.receive(UUID.randomUUID(), Result.OK, 12));
    }
}
