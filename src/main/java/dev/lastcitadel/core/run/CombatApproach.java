package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.api.Contract.ObjectiveSnapshot;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.economy.Wallet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import static dev.lastcitadel.api.Contract.id;

/** One fixed guard group. A death and B's objective completion must agree before access changes. */
final class CombatApproach {
    private Set<UUID> guards = Set.of();
    private final Map<UUID, Integer> kills = new LinkedHashMap<>();

    static boolean required(NodeType type) {
        return type.chest() || type == NodeType.MERCHANT;
    }

    boolean arm(Platform.Arena arena, ObjectiveSnapshot objective) {
        var points = arena.rooms().stream().flatMap(room -> room.markers().stream())
                .filter(m -> m.type() == MarkerType.ENEMY && !m.tag().equals("reserve")).map(Marker::at).toList();
        var spawned = arena.mobs();
        if (points.isEmpty() || points.stream().distinct().count() != points.size()
                || spawned.size() != points.size() || objective.goal() != spawned.size() || objective.progress() != 0)
            return false;
        guards = Set.copyOf(spawned);
        return true;
    }

    boolean death(UUID entity) {
        return guards.contains(entity) && kills.putIfAbsent(entity, 0) == null;
    }

    // Only the confirmed death UUID may supply its configured income, once. No spendable balance here.
    boolean defer(UUID source, int amount) {
        return amount > 0 && kills.replace(source, 0, amount);
    }

    boolean cleared(Platform.Arena arena, ObjectiveSnapshot objective) {
        return !guards.isEmpty() && kills.size() == guards.size() && objective.goal() == guards.size()
                && objective.progress() == objective.goal() && guards.stream().noneMatch(arena::present);
    }

    void settle(Wallet wallet) {
        kills.forEach((source, amount) -> {
            if (amount > 0) wallet.credit(source, amount);
        });
    }

    ObjectiveSnapshot snapshot(NodeType destination, ObjectiveSnapshot task) {
        return new ObjectiveSnapshot(id(destination.chest() ? "approach_chest" : "approach_market"),
                "Зачистите область", task.progress(), task.goal(), task.ticksLeft(), 0, 0);
    }
}
