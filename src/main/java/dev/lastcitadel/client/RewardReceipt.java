package dev.lastcitadel.client;

import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;

/** Acknowledgements survive closing the picker. Only the server can settle an offer. */
final class RewardReceipt {
    private UUID run = NONE, request = NONE;
    private int node = -1, remaining;
    private boolean timedChoice;
    private Option submitted, granted;
    private ChoiceKey folded;

    void fold(ChoiceKey selected) { folded = selected; }
    ChoiceKey reopen() {
        var selected = folded;
        folded = null;
        return selected;
    }

    void sent(View view, Intent intent) {
        if (intent.verb() != Verb.REWARD || !run.equals(intent.runId()) || node != intent.nodeId()) return;
        submitted = view.options().stream().filter(o -> o.id().equals(intent.key())).findFirst().orElse(null);
        request = intent.requestId();
    }

    void receive(View view) {
        var next = view.run();
        if (!run.equals(next.runId()) || node != next.current()) {
            clear();
            run = next.runId();
            node = next.current();
        }
        if (run.equals(NONE)) return;
        if (!request.equals(NONE) && request.equals(view.requestId())) {
            if (view.result() == Result.OK && submitted != null) {
                folded = null;
                granted = submitted;
                remaining = 70;
                timedChoice = false;
            }
            request = NONE;
            submitted = null;
        }
        if (next.phase() == Phase.NODE_CLEARED && view.panel() == Panel.REWARD) timedChoice = true;
        if (timedChoice && next.phase() == Phase.ROUTE_SELECTION) {
            // Esc only hides the picker. The server advances when the deadline has actually passed.
            folded = null;
            granted = null;
            remaining = 70;
            timedChoice = false;
        }
    }

    void tick() { if (remaining > 0) remaining--; }
    boolean visible() { return remaining > 0; }
    Option granted() { return granted; }
    void clear() {
        run = request = NONE;
        node = -1;
        remaining = 0;
        submitted = granted = null;
        folded = null;
        timedChoice = false;
    }
}
