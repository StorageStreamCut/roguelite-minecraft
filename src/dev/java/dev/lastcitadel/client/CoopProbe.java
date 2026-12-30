package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;

/** One driver per opted-in loopback client. Coordination uses the same roster and wallet as the UI. */
final class CoopProbe {
    private final int size;
    private final ProbeControls input;
    private int index, invited, retryAt, routeAt, closeAt;
    private UUID rejected = NONE;

    CoopProbe(int size, ProbeControls input) {
        this.size = size;
        this.input = input;
    }

    boolean captain() { return index == 1; }
    boolean buyer() { return index == 2; }

    private boolean leads(View view) {
        var players = view.party().players();
        return players.size() == size && players.get(index - 1).id().equals(view.party().leaderId());
    }

    // Invite in order. Only the next unready member selects a class, so a roster revision
    // cannot invalidate another client's confirmation while it is in flight.
    boolean assembled(View view, Member me, int tick) {
        if (index == 0) {
            for (int i = 1; i <= size; i++) if (me.name().equals("Citadel" + i)) index = i;
            if (index == 0) return false;
        }
        var roster = view.party().players();
        if (roster.size() == size) {
            if (view.panel() == Panel.DIRECTORY) {
                input.click("К группе");
                return false;
            }
            if (view.panel() != Panel.PARTY || !view.party().leaderId().equals(roster.getFirst().id())) return false;
            for (int i = 0; i < size; i++) {
                var member = roster.get(i);
                if (!member.connected() || !member.name().equals("Citadel" + (i + 1))) return false;
                if (i < index - 1 && !member.ready()) return false;
            }
            return true;
        }
        if (roster.size() > 1 && !captain()) return false;
        if (view.panel() == Panel.PARTY) {
            if (captain()) input.click("Игроки");
            else input.click("Есть приглашение");
        } else if (view.panel() == Panel.DIRECTORY) {
            int next = roster.size() + 1;
            if (!captain()) input.click("Принять · Citadel1");
            else if (invited != next || tick >= retryAt) {
                if (input.click("Пригласить · Citadel" + next)) {
                    invited = next;
                    retryAt = tick + 200;
                } else if (tick % 20 == 0) input.click("Обновить");
            }
        }
        return false;
    }

    boolean route(View view, String name, int tick) {
        if (leads(view)) {
            // Leave time for the other JVMs to open their own portals and verify server authority.
            if (routeAt == 0) routeAt = tick + 100;
            if (tick < routeAt || !input.click(name)) return false;
            routeAt = 0;
        } else if (rejected.equals(NONE)) {
            if (!input.disabled(name)) return false;
            var node = view.run().route().stream().filter(RouteNode::available).findFirst().orElseThrow();
            var attempt = view.intent(Verb.SELECT_NODE, NONE, EMPTY, node.id());
            rejected = attempt.requestId();
            ClientNetwork.send(attempt);
            return false;
        } else {
            if (!input.rejected(rejected, Result.FORBIDDEN)) return false;
            LastCitadel.LOG.info("LC_TEST route denied player={} node={} request={}", index, view.run().current(), rejected);
            rejected = NONE;
        }
        return true;
    }

    boolean closeMarket(View view, int tick) {
        var leave = view.options().stream().filter(o -> o.id().equals(id("leave_market"))).findFirst();
        if (leave.isEmpty() || leave.get().enabled() != leads(view)) return false;
        if (!leads(view)) return input.disabled(leave.get().name());
        if (closeAt == 0) closeAt = tick + 60;
        return tick >= closeAt && input.click(leave.get().name());
    }

    boolean canExit(View view) {
        return view.party().players().size() == index;
    }
}
