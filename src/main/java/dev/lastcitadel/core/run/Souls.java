package dev.lastcitadel.core.run;

import dev.lastcitadel.core.profile.Profiles;
import dev.lastcitadel.core.run.Party.Seat;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;

/** Bindings are local to a single run, never reused across node generations. */
final class Souls {
    private final Journey run;
    private final Map<UUID, UUID> carriers = new HashMap<>();
    private final Map<UUID, Integer> attempts = new HashMap<>();
    private final Map<UUID, Long> nextTry = new HashMap<>();
    private final java.util.Set<UUID> retired = new java.util.HashSet<>();
    private final java.util.Set<UUID> eligible = new java.util.HashSet<>();

    Souls(Journey run) { this.run = run; }
    boolean anyAlive() {
        return run.party.seats.values().stream().anyMatch(s -> s.life == Life.ALIVE && !s.expired);
    }
    boolean die(UUID id) {
        Seat dead = run.party.seats.get(id);
        if (dead == null || !dead.alive() || run.terminal()) return false;
        if (dead.started && run.context != null) dead.memory = run.game.combat().capture(run.context, id);
        dead.life = Life.SPECTATING_DEAD;
        dead.panel = Panel.NONE;
        for (Seat s : run.party.seats.values()) if (s.challenge.equals(Profiles.SURVIVOR)) s.challengeFailed = true;
        run.host.spectator(id);
        run.party.elect();
        if (!anyAlive()) run.end(false, Result.DEFEAT);
        run.changed();
        return true;
    }
    void enter() {
        clear();
        for (Seat s : run.party.seats.values()) {
            if (s.pendingRestore && s.online) restore(s);
            if (s.life == Life.SPECTATING_DEAD && !s.expired && run.type().combat()) eligible.add(s.id);
        }
    }
    void tick() {
        if (run.phase != Phase.ACTIVE_NODE || !run.type().combat()) return;
        for (UUID carrier : new ArrayList<>(carriers.keySet())) {
            if (!run.arena.present(carrier)) missing(carrier);
        }
        for (var id : eligible) {
            var seat = run.party.seats.get(id);
            if (seat.expired || seat.pendingRestore || seat.life != Life.SPECTATING_DEAD || carriers.containsValue(id)
                    || attempts.getOrDefault(id, 0) >= run.rules.carrierAttempts()
                    || nextTry.getOrDefault(id, 0L) > run.now) continue;
            attempts.merge(id, 1, Integer::sum);
            nextTry.put(id, run.now + run.rules.carrierRetryTicks());
            run.game.combat().spawnCarrier(run.context, id).ifPresent(carrier -> {
                if (!carrier.equals(NONE) && !retired.contains(carrier) && run.arena.owns(carrier)
                        && run.arena.present(carrier)) carriers.putIfAbsent(carrier, id);
            });
        }
    }
    boolean missing(UUID carrier) {
        UUID soul = carriers.remove(carrier);
        if (soul == null) return false;
        retired.add(carrier);
        nextTry.put(soul, run.now + run.rules.carrierRetryTicks());
        return true;
    }
    boolean killed(UUID entity) {
        if (run.phase != Phase.ACTIVE_NODE || !anyAlive()) return false;
        UUID soul = carriers.remove(entity);
        if (soul == null) return false;
        retired.add(entity);
        eligible.remove(soul);
        Seat s = run.party.seats.get(soul);
        if (s.expired || s.life != Life.SPECTATING_DEAD) return false;
        if (!s.online) {
            s.pendingRestore = true;
            run.changed();
            return true;
        }
        return restore(s);
    }
    boolean restore(Seat s) {
        if (!s.online || s.expired || s.memory == null || s.life != Life.SPECTATING_DEAD
                || !anyAlive() || run.terminal() || run.phase != Phase.ACTIVE_NODE) return false;
        s.life = Life.REVIVING;
        boolean restored = false;
        try {
            if (!run.arena.move(s.id, Life.REVIVING)) return false;
            restored = run.game.combat().restore(run.context, s.id, s.memory, run.rules.reviveFraction());
            if (!restored) return false;
            s.life = Life.ALIVE;
            s.memory = null;
            s.pendingRestore = false;
            s.panel = Panel.NONE;
            carriers.values().removeIf(s.id::equals);
            run.changed();
            return true;
        } finally {
            if (!restored) {
                s.life = Life.SPECTATING_DEAD;
                run.host.spectator(s.id);
            }
        }
    }
    void clear() {
        carriers.clear();
        attempts.clear();
        nextTry.clear();
        retired.clear();
        eligible.clear();
    }
}
