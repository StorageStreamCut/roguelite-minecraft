package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Contract.*;
import dev.lastcitadel.api.Gameplay.Memento;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

final class Party {
    final UUID id = UUID.randomUUID();
    UUID leader;
    final Map<UUID, Seat> seats = new LinkedHashMap<>();
    ResourceLocation world;
    Difficulty difficulty = Difficulty.NORMAL;
    long revision = 1;
    boolean starting;
    Journey run;

    Party(Seat first, ResourceLocation world) {
        this.world = world;
        leader = first.id;
        seats.put(leader, first);
    }
    boolean ready() {
        return !seats.isEmpty() && seats.values().stream().allMatch(s -> s.ready && s.online && !s.role.equals(EMPTY));
    }
    void reset() { seats.values().forEach(s -> s.ready = false); }
    void elect() {
        Seat owner = seats.get(leader);
        if (owner != null && owner.online && owner.life == Life.ALIVE) return;
        seats.values().stream().filter(s -> s.online && s.life == Life.ALIVE).findFirst()
                .or(() -> seats.values().stream().filter(s -> s.online).findFirst())
                .or(() -> seats.values().stream().findFirst()).ifPresent(s -> leader = s.id);
    }
    void show(Panel panel) { seats.values().forEach(s -> s.panel = panel); }
    Phase phase() { return run != null ? run.phase : ready() ? Phase.READY : Phase.LOBBY; }
    Set<UUID> liveOnline() {
        Set<UUID> result = new LinkedHashSet<>();
        for (Seat s : seats.values()) if (s.alive()) result.add(s.id);
        return result;
    }

    static final class Seat {
        final UUID id;
        String name;
        ResourceLocation role = EMPTY;
        ResourceLocation challenge = EMPTY;
        boolean ready;
        boolean online = true;
        boolean expired;
        long offlineSince;
        boolean started;
        boolean pendingRestore;
        boolean challengeFailed;
        ResourceLocation attemptedChallenge = EMPTY;
        boolean challengePassed;
        Life life = Life.ALIVE;
        Panel panel = Panel.PARTY;
        Result outcome = Result.OK;
        String summary = "";
        Memento memory;
        Seat(UUID id, String name) { this.id = id; this.name = name; }
        boolean alive() { return online && !expired && life == Life.ALIVE; }
        void finish() {
            // Freeze the attempt before resetting for another run with the same selection.
            attemptedChallenge = challenge;
            challengePassed = outcome == Result.VICTORY && !challengeFailed && !challenge.equals(EMPTY);
            started = false;
            ready = false;
            expired = false;
            memory = null;
            life = Life.ALIVE;
            pendingRestore = false;
            challengeFailed = false;
            panel = Panel.RESULT;
        }
    }
}
