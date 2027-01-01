package dev.lastcitadel.core.instance;

import dev.lastcitadel.TidewatchLobby;
import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.run.Platform.Entry;
import dev.lastcitadel.core.run.Platform.Status;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import net.minecraft.server.level.ServerLevel;

/** A lobby and up to two generations per concurrent run. A slot stays busy throughout teardown. */
final class AreaPool {
    record Area(int slot, Plans.Plan plan, RoomLease lease, ServerLevel level) {}

    private static final long BUDGET_NANOS = 5_000_000L;
    private final ServerLevel level;
    private final AreaLedger ledger;
    private final Rules rules;
    private final ArrayDeque<Integer> pending = new ArrayDeque<>();
    private final Map<Integer, RoomLease> busy = new HashMap<>();

    AreaPool(ServerLevel level, Rules rules, AreaLedger ledger) {
        this.level = level;
        this.rules = rules;
        this.ledger = ledger;
        ledger.entries().forEach((slot, boxes) -> {
            busy.put(slot, RoomLease.recover(level, boxes));
            pending.add(slot);
        });
    }

    Optional<Area> lobby(WorldContentManifest world, ServerLevel lobbyLevel) {
        if (busy.containsKey(0)) return Optional.empty();
        var min = TidewatchLobby.STRUCTURE.equals(world.lobby().structure())
                ? TidewatchLobby.origin() : AreaLedger.origin(0);
        return Optional.of(reserve(0, Plans.lobby(world, min), 0, lobbyLevel));
    }

    Optional<Area> dungeon(WorldContentManifest world, NodeType kind, long seed, boolean shortRun) {
        return dungeon(world, kind, seed, shortRun, Entry.NODE);
    }

    Optional<Area> dungeon(WorldContentManifest world, NodeType kind, long seed, boolean shortRun, Entry entry) {
        for (int slot = 1; slot <= rules.activeRuns() * 2; slot++) {
            if (busy.containsKey(slot)) continue;
            var origin = AreaLedger.origin(slot);
            var plan = entry == Entry.APPROACH ? Plans.approach(world, origin, kind, seed, rules)
                    : Plans.dungeon(world, origin, kind, seed, rules, shortRun);
            return Optional.of(reserve(slot, plan, seed, level));
        }
        return Optional.empty();
    }

    private Area reserve(int slot, Plans.Plan plan, long seed, ServerLevel target) {
        var lease = new RoomLease(target, plan, seed);
        // Only the empty arena dimension has erasable boxes. Recover a previous courtyard
        // there before reusing slot 0. Never record the permanent island as arena debris.
        if (target == level) ledger.claim(slot, plan);
        busy.put(slot, lease);
        pending.add(slot);
        return new Area(slot, plan, lease, target);
    }

    void release(Area area) {
        if (busy.get(area.slot()) != area.lease() || area.lease().quarantined()) return;
        area.lease().release();
        if (!pending.contains(area.slot())) pending.add(area.slot());
    }

    void tick() {
        if (pending.isEmpty()) return;
        long start = System.nanoTime();
        int remaining = pending.size();
        do {
            int slot = pending.remove();
            var lease = busy.get(slot);
            try {
                // During startup, amortize the island over the same per-tick time budget.
                // Keep the usual single step for encounters, recovery and release.
                int steps = slot == 0 && lease.permanent() ? 8 : 1;
                do {
                    lease.step();
                } while (--steps > 0 && lease.working() && System.nanoTime() - start < BUDGET_NANOS);
                if (lease.closed()) {
                    ledger.forget(slot);
                    busy.remove(slot);
                } else if (lease.working()) pending.add(slot);
            } catch (RuntimeException error) {
                // Quarantine an unsafe slot until the next recovery instead of reusing it.
                lease.quarantine();
                LogUtils.getLogger().error("Last Citadel area {} needs recovery", slot, error);
            }
        } while (--remaining > 0 && System.nanoTime() - start < BUDGET_NANOS);
    }

    void stop() {
        // Never block shutdown waiting for a chunk. The next boot reclaims outstanding areas.
        busy.values().forEach(RoomLease::closeTickets);
        busy.clear();
        pending.clear();
    }
}
