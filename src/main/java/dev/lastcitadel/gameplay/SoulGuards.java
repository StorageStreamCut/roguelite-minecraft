package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import java.util.*;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Husk;
import static dev.lastcitadel.api.Contract.*;

/** Physical carriers only. A owns eligibility, retry deadlines, revival and payment. */
final class SoulGuards {
    private record Arena(UUID run, int node) {}
    private final Map<Arena, Map<UUID, Husk>> arenas = new HashMap<>();

    private Arena arena(RunContext node) { return new Arena(node.runId(),node.nodeId()); }

    Optional<UUID> spawn(RunContext node, UUID soul) {
        if (!node.active() || !node.type().combat() || !node.members().contains(soul) || node.alive(soul)
                || node.members().stream().noneMatch(node::alive)) return Optional.empty();
        var level = node.level().orElse(null);
        var guards = arenas.get(arena(node));
        if (level == null || guards == null) return Optional.empty();
        var current = guards.get(soul);
        if (current != null) {
            if (current.isAlive() && node.owns(current.getUUID())) return Optional.of(current.getUUID());
            if (!current.isRemoved()) return Optional.empty();
            guards.remove(soul);
        }
        for (var room : node.rooms()) for (var marker : room.markers()) {
            if (marker.type() != MarkerType.SOUL) continue;
            var at = marker.at();
            var pos = new BlockPos(at.x(),at.y(),at.z());
            var mob = new Husk(EntityType.HUSK,level);
            mob.moveTo(at.x()+.5,at.y(),at.z()+.5,0,0);
            if (!level.getBlockState(pos.below()).isSolidRender(level,pos.below())
                    || !level.noCollision(mob) || !level.getEntities(mob,mob.getBoundingBox()).isEmpty()) continue;
            mob.setPersistenceRequired();
            mob.setGlowingTag(true);
            var name = node.player(soul).map(p -> p.getGameProfile().getName()).orElse(soul.toString().substring(0,8));
            mob.setCustomName(Component.literal("Душа · " + name).withStyle(ChatFormatting.AQUA));
            mob.setCustomNameVisible(true);
            if (node.bind(mob) && level.addFreshEntity(mob)) {
                guards.put(soul,mob);
                return Optional.of(mob.getUUID());
            }
            mob.discard();
            return Optional.empty();
        }
        return Optional.empty();
    }

    Gameplay.EncounterHandler track(RunContext node, Gameplay.EncounterHandler task, Heroes heroes) {
        return new Gameplay.EncounterHandler() {
            private final Map<UUID,Husk> guards = new LinkedHashMap<>();
            private boolean started, closed;

            public void init(RunContext context) {
                if (closed || started || context != node || !node.active()) return;
                started = true;
                arenas.put(arena(node),guards);
                task.init(node);
            }

            public void tick() {
                if (closed || !started || !node.active()) return;
                for (var it = guards.entrySet().iterator(); it.hasNext();) {
                    var entry = it.next();
                    var mob = entry.getValue();
                    if (mob.isRemoved() || !node.owns(mob.getUUID())) {
                        it.remove();
                        node.revivals().carrierMissing(mob.getUUID());
                    } else if (node.alive(entry.getKey())) {
                        it.remove();
                        mob.discard();
                    } else if (mob.tickCount % 8 == 0) {
                        node.level().orElseThrow().sendParticles(ParticleTypes.SOUL_FIRE_FLAME,
                                mob.getX(),mob.getY()+1.8,mob.getZ(),4,.3,.2,.3,.01);
                    }
                }
                heroes.tick(node);
                if (node.active()) task.tick();
            }

            public void onDeath(UUID entity,UUID killer) {
                if (closed || !started || !node.active() || !node.owns(entity)) return;
                heroes.kill(node,entity,killer);
                if (guards.values().removeIf(m -> m.getUUID().equals(entity))) {
                    // RunEngine.death may already have consumed this UUID. A rejects a second notification.
                    node.revivals().carrierKilled(entity);
                } else task.onDeath(entity,killer);
            }

            public void onInteract(UUID player, Marker marker) { if (!closed) task.onInteract(player,marker); }
            public ObjectiveSnapshot snapshot() { return task.snapshot(); }
            public void expired() { if (!closed) task.expired(); }

            public void cleanup() {
                if (closed) return;
                closed = true;
                arenas.remove(arena(node),guards);
                guards.values().forEach(Entity::discard);
                guards.clear();
                heroes.leave(node);
                task.cleanup();
            }
        };
    }

    void stop() {
        arenas.values().forEach(map -> map.values().forEach(Entity::discard));
        arenas.clear();
    }
}
