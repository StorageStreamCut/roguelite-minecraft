package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.gameplay.SpellMark.Kind;
import java.util.*;
import java.util.function.Predicate;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.Targeting.*;
import static dev.lastcitadel.gameplay.Hero.*;

/** Bounded, tick-driven effects. Never keep a capability after handler cleanup. */
final class Fields {
    // The effect can be created before or after this tick's update, including from another zone.
    // Apply each time window once, starting at the first available tick. Never catch up in bursts.
    private static final class Pulses {
        private long last = -1;
        boolean due(long age, int period) {
            if (age < 0 || age / period <= last) return false;
            last = age / period;
            return true;
        }
    }

    private record Zone(UUID owner, Kind type, Vec3 center, float radius, long start, int duration,
                        SpellMark mark, Pulses pulses) {}
    private long lastTick = Long.MIN_VALUE;
    private final List<Zone> zones = new ArrayList<>();

    void add(RunContext node, ServerPlayer owner, Kind type, Vec3 center) {
        if (!node.active() || !node.alive(owner.getUUID())) return;
        removeIf(z -> z.owner.equals(owner.getUUID()) && z.type == type);
        float radius = switch (type) {
            case METEOR, FIRE -> MAGE.value("impactRadius");
            case SANCTUARY -> PRIEST.value("radius");
            case RIFT -> Gear.SETTINGS.rift().radius();
        };
        int duration = switch (type) {
            case METEOR -> MAGE.ticks("delay");
            case FIRE -> MAGE.ticks("fireTicks");
            case SANCTUARY -> PRIEST.ticks("duration");
            case RIFT -> Gear.SETTINGS.riftTicks();
        };
        long start = owner.level().getGameTime();
        var mark = SpellMark.place(node, type, center, radius, start, duration);
        zones.add(new Zone(owner.getUUID(), type, center, radius, start, duration, mark, new Pulses()));
    }

    private void removeIf(Predicate<Zone> match) {
        zones.removeIf(z -> {
            if (!match.test(z)) return false;
            z.mark.discard();
            return true;
        });
    }

    void clear() {
        removeIf(z -> true);
        wounds.clear();
    }

    static final int BLEED_PULSES = 3, BLEED_PERIOD = 15;
    private record Pair(UUID owner, UUID target) {}
    private record Wound(long start, float damage) {}
    private final Map<Pair,Wound> wounds = new HashMap<>();

    void bleed(ServerPlayer p, net.minecraft.world.entity.Mob mob, float damage) {
        // Refresh this player's wound only. A second player's critical hit is independent.
        wounds.put(new Pair(p.getUUID(),mob.getUUID()), new Wound(p.level().getGameTime(),damage));
    }

    void cancel(UUID owner) {
        removeIf(z -> z.owner.equals(owner));
        wounds.keySet().removeIf(pair -> pair.owner.equals(owner));
    }

    void tick(RunContext node, Heroes service) {
        var level = node.level().orElseThrow();
        long now = level.getGameTime();
        if (lastTick == now) return;
        lastTick = now;
        for (var pair : List.copyOf(wounds.keySet())) {
            if (!node.active()) return;
            var w = wounds.get(pair);
            if (w == null) continue;
            var p = node.player(pair.owner).orElse(null);
            long age = now - w.start;
            if (age > BLEED_PERIOD * BLEED_PULSES || p == null || !node.alive(pair.owner) || !node.owns(pair.target)
                    || !(level.getEntity(pair.target) instanceof net.minecraft.world.entity.Mob m) || !m.isAlive()) {
                wounds.remove(pair);
            } else if (age > 0 && age % BLEED_PERIOD == 0) {
                if (age == BLEED_PERIOD * BLEED_PULSES) wounds.remove(pair);
                service.strike(node,p,m,w.damage,false);
            }
        }
        for (var z : List.copyOf(zones)) {
            if (!node.active()) return;
            ServerPlayer p = node.player(z.owner).orElse(null);
            if (!zones.contains(z)) continue;
            if (p == null || !p.isAlive() || p.isSpectator() || !node.alive(z.owner) || p.level() != level) {
                removeIf(zone -> zone == z);
                continue;
            }
            long age = now - z.start;
            // The edge of a room can reject a visual entity. Retain the old particle tell there.
            if (z.mark.isRemoved() && age < z.duration && age % 6 == 0) {
                circle(level, z.center, z.radius, switch (z.type) {
                    case SANCTUARY -> ParticleTypes.HAPPY_VILLAGER;
                    case RIFT -> ParticleTypes.PORTAL;
                    case FIRE, METEOR -> ParticleTypes.FLAME;
                });
            }
            if (z.type == Kind.METEOR) {
                if (age >= z.duration) {
                    removeIf(zone -> zone == z);
                    if (service.amount(node, z.owner, Talent.WILDFIRE) > 0) add(node, p, Kind.FIRE, z.center);
                    level.playSound(null, net.minecraft.core.BlockPos.containing(z.center),
                            net.minecraft.sounds.SoundEvents.GENERIC_EXPLODE.value(), net.minecraft.sounds.SoundSource.PLAYERS, .65f, .8f);
                    level.sendParticles(ParticleTypes.EXPLOSION, z.center.x, z.center.y, z.center.z, 2, .3, .3, .3, 0);
                    for (var mob : around(node, z.center, z.radius))
                        service.strike(node, p, mob, MAGE.value("power"), true);
                } else if (age % 3 == 0) {
                    trail(level, z.center.add(0, 5 * (1 - (double)age / z.duration), 0), z.center, ParticleTypes.LAVA);
                }
            } else if (age >= z.duration) {
                removeIf(zone -> zone == z);
            } else if (z.pulses.due(age,z.type.period())) {
                if (z.type == Kind.SANCTUARY) {
                    heal(node, z.center, z.radius, PRIEST.value("pulse"));
                    float power = service.amount(node, z.owner, Talent.CONSECRATION);
                    if (power > 0) for (var mob : around(node, z.center, z.radius))
                        if (mob.getType().is(net.minecraft.tags.EntityTypeTags.UNDEAD))
                            service.strike(node,p,mob,power,false);
                } else {
                    float power = z.type == Kind.RIFT ? Gear.SETTINGS.rift().power()
                            : service.amount(node,z.owner,Talent.WILDFIRE);
                    if (power > 0) for (var mob : around(node,z.center,z.radius))
                        service.strike(node,p,mob,power,false);
                }
            }
        }
    }
}
