package dev.lastcitadel.client;

import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;

/** A push can follow a reply in the same frame. Keep the failure tied to the original request. */
record ScreenNotice(UUID request, Result result, String message, int until) {
    static final ScreenNotice CLEAR = new ScreenNotice(NONE, Result.OK, "", 0);

    ScreenNotice receive(UUID id, Result outcome, int tick) {
        if (outcome == Result.OK) return id.equals(NONE) ? this : CLEAR;
        return new ScreenNotice(id, outcome, Words.result(outcome), tick + 80);
    }

    static ScreenNotice timeout(UUID request, int tick) {
        return new ScreenNotice(request, Result.TIMEOUT, "Нет ответа. Запрошено обновление.", tick + 80);
    }

    String visible(int tick) { return tick < until ? message : ""; }
}
