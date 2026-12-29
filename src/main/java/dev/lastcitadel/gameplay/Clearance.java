package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import net.minecraft.world.entity.monster.Husk;
import net.minecraft.network.chat.Component;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

final class Clearance implements Gameplay.ObjectiveHandler {
    private final Set<UUID> remaining = new HashSet<>();
    private RunContext node;
    private int goal;
    private boolean ended;

    @Override public void init(RunContext context) {
        if (node != null || ended || !context.active()) return;
        node = context;
        var level = node.level().orElse(null);
        if (level == null || node.type() != NodeType.BATTLE) {
            fail("Зачистка вне боевой арены");
            return;
        }
        for (var room : node.rooms()) {
            for (var marker : room.markers()) {
                if (marker.type() != MarkerType.ENEMY) continue;
                var at = marker.at();
                var guard = new Husk(net.minecraft.world.entity.EntityType.HUSK, level);
                guard.moveTo(at.x() + .5, at.y(), at.z() + .5, 0, 0);
                guard.setPersistenceRequired();
                guard.setCustomName(Component.literal("Страж руин"));
                if (!level.noCollision(guard) || !node.bind(guard) || !level.addFreshEntity(guard)) {
                    guard.discard();
                    fail("Не удалось разместить стража в " + at);
                    return;
                }
                remaining.add(guard.getUUID());
            }
        }
        goal = remaining.size();
        if (goal == 0) fail("Нет маркеров ENEMY");
    }

    private void fail(String message) {
        ended = true;
        node.fail(message);
    }

    @Override public void onDeath(UUID entity, UUID killer) {
        if (ended || node == null || !node.active() || !remaining.contains(entity) || !node.owns(entity)) return;
        remaining.remove(entity);
        node.wallet().credit(entity, Balance.ECONOMY.killCredit());
        // Resolve on the next tick so a simultaneous party wipe takes priority.
    }

    @Override public void tick() {
        if (ended || node == null || !node.active()) return;
        if (node.members().stream().noneMatch(node::alive)) {
            fail("Группа погибла");
        } else if (remaining.isEmpty()) {
            ended = true;
            node.complete();
        } else if (remaining.stream().anyMatch(id -> node.level().orElseThrow().getEntity(id) == null)) {
            fail("Обязательный страж исчез");
        }
    }

    @Override public ObjectiveSnapshot snapshot() {
        return new ObjectiveSnapshot(id("clearance"), "Зачистка", goal - remaining.size(), goal, 0, 0, 0);
    }

    @Override public void cleanup() {
        ended = true;
        if (node != null) node.level().ifPresent(level -> {
            for (var id : remaining) {
                var entity = level.getEntity(id);
                if (entity != null && node.owns(id)) entity.discard();
            }
        });
        remaining.clear();
        node = null;
        goal = 0;
    }
}
