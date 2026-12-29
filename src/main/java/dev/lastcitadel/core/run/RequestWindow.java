package dev.lastcitadel.core.run;

import java.util.LinkedHashSet;
import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;

/** Small per-connection replay window. Context revision still gates commands after ID eviction. */
final class RequestWindow {
    private final LinkedHashSet<UUID> seen = new LinkedHashSet<>();
    private long refreshed;
    private int credits = 32;
    boolean warned;

    Result accept(Intent intent, long now) {
        if (now > refreshed) {
            credits = (int) Math.min(32, credits + now - refreshed);
            refreshed = now;
            warned = false;
        }
        if (credits == 0) return Result.RATE_LIMIT;
        credits--;
        if (intent.requestId().equals(NONE)) return Result.INVALID;
        if (!seen.add(intent.requestId())) return Result.DUPLICATE;
        if (seen.size() > 512) seen.removeFirst();
        return Result.OK;
    }
}
