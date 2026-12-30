package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.Targeting.*;
import static dev.lastcitadel.gameplay.Hero.*;

/** Bounded, tick-driven effects. Never keep a capability after handler cleanup. */
final class Fields {
    enum Type { METEOR, SANCTUARY, RIFT, FIRE }
    private record Zone(UUID owner, Type type, Vec3 center, long start, int duration) {}
    private long lastTick = Long.MIN_VALUE;
    private final List<Zone> zones = new ArrayList<>();

    void add(ServerPlayer owner, Type type, Vec3 center, int duration) {
        zones.removeIf(z -> z.owner.equals(owner.getUUID()) && z.type == type);
        zones.add(new Zone(owner.getUUID(), type, center, owner.level().getGameTime(), duration));
    }

    private record Wound(UUID owner, UUID target, long start, float damage) {}
    private final Map<UUID,Wound> wounds = new HashMap<>();

    void bleed(ServerPlayer p, net.minecraft.world.entity.Mob mob, float damage) {
        wounds.put(mob.getUUID(), new Wound(p.getUUID(), mob.getUUID(), p.level().getGameTime(), damage));
    }

    void cancel(UUID owner) {
        zones.removeIf(z -> z.owner.equals(owner));
        wounds.values().removeIf(w -> w.owner.equals(owner));
    }

    void tick(RunContext node, Heroes service) {
        var level = node.level().orElseThrow();
        long now = level.getGameTime();
        if (lastTick == now) return;
        lastTick = now;
        for (var w : List.copyOf(wounds.values())) {
            if (!node.active()) return;
            var p = node.player(w.owner).orElse(null);
            long age = now - w.start;
            if (age >= 60 || p == null || !node.alive(w.owner) || !node.owns(w.target)
                    || !(level.getEntity(w.target) instanceof net.minecraft.world.entity.Mob m) || !m.isAlive()) {
                wounds.remove(w.target);
            } else if (age > 0 && age % 15 == 0) service.strike(node,p,m,w.damage,false);
        }
        for (var z : List.copyOf(zones)) {
            if (!node.active()) return;
            ServerPlayer p = node.player(z.owner).orElse(null);
            if (p == null || !node.alive(z.owner) || p.level() != level || !zones.contains(z)) {
                zones.remove(z);
                continue;
            }
            long age = now - z.start;
            if (z.type == Type.METEOR) {
                if (age >= z.duration) {
                    zones.remove(z);
                    if (service.amount(node, z.owner, Talent.WILDFIRE) > 0) add(p, Type.FIRE, z.center, 80);
                    level.playSound(null, net.minecraft.core.BlockPos.containing(z.center),
                            net.minecraft.sounds.SoundEvents.GENERIC_EXPLODE.value(), net.minecraft.sounds.SoundSource.PLAYERS, .65f, .8f);
                    level.sendParticles(ParticleTypes.EXPLOSION, z.center.x, z.center.y, z.center.z, 2, .3, .3, .3, 0);
                    for (var mob : around(node, z.center, 3.5))
                        service.strike(node, p, mob, MAGE.value("power"), true);
                } else if (age % 3 == 0) {
                    circle(level, z.center, 3.5, ParticleTypes.FLAME);
                    trail(level, z.center.add(0, 5 * (1 - (double)age / z.duration), 0), z.center, ParticleTypes.LAVA);
                }
            } else if (age >= z.duration) zones.remove(z);
            else if (z.type == Type.FIRE) {
                if (age % 6 == 0) circle(level, z.center, 3.5, ParticleTypes.FLAME);
                if (age % 20 == 0)
                    for (var mob : around(node, z.center, 3.5))
                        service.strike(node,p,mob,service.amount(node, z.owner, Talent.WILDFIRE),false);
            } else if (z.type == Type.RIFT) {
                var pulse = Gear.SETTINGS.rift();
                if (age % 4 == 0) circle(level, z.center, pulse.radius(), ParticleTypes.PORTAL);
                if (age % Gear.SETTINGS.riftPeriod() == 0)
                    for (var mob : around(node, z.center, pulse.radius()))
                        service.strike(node, p, mob, pulse.power(), false);
            } else {
                if (age % 6 == 0) circle(level, z.center, PRIEST.value("radius"), ParticleTypes.HAPPY_VILLAGER);
                if (age % 20 == 0) {
                    heal(node, z.center, PRIEST.value("radius"), PRIEST.value("pulse"));
                    float power = service.amount(node, z.owner, Talent.CONSECRATION);
                    if (power > 0) for (var mob : around(node, z.center, PRIEST.value("radius")))
                        if (mob.getType().is(net.minecraft.tags.EntityTypeTags.UNDEAD))
                            service.strike(node,p,mob,power,false);
                }
            }
        }
    }
}
