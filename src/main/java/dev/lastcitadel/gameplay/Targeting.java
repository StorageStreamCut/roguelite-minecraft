package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import java.util.*;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.*;

/** Coordinates and aim always come from the server. No projectile survives a node. */
final class Targeting {
    private Targeting() {}

    static List<Mob> around(RunContext node, Vec3 point, double radius) {
        var level = node.level().orElseThrow();
        return level.getEntitiesOfClass(Mob.class, new AABB(point, point).inflate(radius),
                m -> m.isAlive() && node.owns(m.getUUID()) && m.distanceToSqr(point) <= radius * radius);
    }

    static Vec3 end(ServerPlayer p, Vec3 direction, double range) {
        var eye = p.getEyePosition();
        return p.level().clip(new ClipContext(eye, eye.add(direction.scale(range)), ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, p)).getLocation();
    }

    record Hit(Mob mob, Vec3 point) {}

    static List<Hit> line(RunContext node, ServerPlayer p, Vec3 end) {
        var eye = p.getEyePosition();
        List<Hit> hits = new ArrayList<>();
        for (var m : p.level().getEntitiesOfClass(Mob.class, new AABB(eye, end).inflate(.2))) {
            if (!node.owns(m.getUUID()) || !m.isAlive() || !p.hasLineOfSight(m)) continue;
            var box = m.getBoundingBox().inflate(.12);
            if (box.contains(eye)) hits.add(new Hit(m, eye));
            else box.clip(eye, end).ifPresent(pos -> hits.add(new Hit(m, pos)));
        }
        hits.sort(Comparator.comparingDouble((Hit h) -> eye.distanceToSqr(h.point)).thenComparing(h -> h.mob.getUUID()));
        return hits;
    }

    static void trail(ServerLevel level, Vec3 start, Vec3 end, ParticleOptions dust) {
        int n = Math.min(20, 1 + (int)(end.distanceTo(start) * 1.6));
        for (int i = 1; i <= n; i++) {
            Vec3 at = start.lerp(end, (double)i / n);
            level.sendParticles(dust, at.x, at.y, at.z, 1, 0, 0, 0, 0);
        }
    }

    static void circle(ServerLevel level, Vec3 at, double radius, ParticleOptions dust) {
        for (int i = 0; i < 24; i++) {
            double a = i * Math.PI / 12;
            level.sendParticles(dust, at.x + Math.cos(a) * radius, at.y + .2,
                    at.z + Math.sin(a) * radius, 1, 0, 0, 0, 0);
        }
    }

    static void restoreHealth(ServerPlayer player, float amount) {
        float hp = player.getHealth();
        player.heal(amount);
        if (player.getHealth() > hp) CombatCues.healed(player);
    }

    static void heal(RunContext run, Vec3 point, double radius, float amount) {
        for (UUID id : run.members()) {
            if (!run.active() || !run.alive(id)) continue;
            run.player(id).filter(p -> p.isAlive() && !p.isSpectator() && p.level() == run.level().orElse(null)
                    && p.distanceToSqr(point) <= radius * radius).ifPresent(p -> restoreHealth(p, amount));
        }
    }
}
